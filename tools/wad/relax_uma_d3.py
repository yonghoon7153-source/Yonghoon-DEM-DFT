#!/usr/bin/env python3
"""relax_uma_d3.py — A′ S2: 결합 기하를 UMA(omat · **default** 모드) + D3(BJ · 2체) 로 이완한다 (마스크·측방 제약 · 셀 고정).

    python3 tools/wad/relax_uma_d3.py --model_dir <S2/V3_s_outer/A> [--out <dir>] [--device cuda] [--d3 auto] [--fmax 0.02] [--steps 3000]
    python3 tools/wad/relax_uma_d3.py --model_dir <…> --preflight_only        # 마스크·sha·정책 검사만 (계산 0)
    python3 tools/wad/relax_uma_d3.py --selftest                                # EMT 로 제약 역학·기록·음성 경로
    python3 tools/wad/relax_uma_d3.py --w_from <모델> --relax_dir <이완> --out <w.json>   # SE 쌍 카드 §2: 이완본 → 끝점 10·12 Å → W_UMA+D3 · ATM · G3
    python3 tools/wad/relax_uma_d3.py --collect <run_dir> --out <collect.json>            # SE 쌍 카드 §4·§5: sha 사슬 · G1 · G2 · G3 · registry 합쳐짐 · 헤드라인

입력 = 빌더(`build_aprime_interfaces.py`)가 만든 폴더: bound.extxyz + meta.json (fixed_idx · lateral_fixed_idx · registry · sha256).
  ① 파일 sha 가 meta 와 같아야 한다 (손댄 좌표 거부) ② 시작 전 `se_sym_slab.interface_check(init, init, …)` 로 마스크가 정책 집합과 같은지 본다
  ③ FixAtoms(fixed) + FixedLine(lateral · z 방향) · 셀 고정 · FIRE (또는 BFGS) · fmax 0.02 eV/Å
  ④ 끝나면 `interface_check(init, relaxed)` → interface_check.json (깃발이 있으면 rc 2 · 파일은 남긴다)
  ⑤ relax_meta.json 에 결박값 기록: fairchem.core · torch · ase 버전 · 체크포인트 경로+sha256 · 추론 모드(default) · D3 구현·매개변수 · 스텝·벽시계 · 수렴.

GPU 공유 안전장치 (2026-10-01 · SE 쌍 UMA 카드 · gabia 에서 li2s MD 옆):
  --gpu_start_max_mib M  : GPU 합계 ≤ M 이 될 때까지 기다렸다 시작 (못 읽으면 시작 안 함 · --gpu_wait_s 넘으면 종료 4)
  --gpu_kill_total_mib K : 감시 스레드 — 합계 > K 면 **이 프로세스만** 끝낸다 (종료 3 · gpu_guard.json · 세 번 연속 못 읽어도)
  --vram_cap_mib C       : torch.cuda.set_per_process_memory_fraction — 넘으면 이 프로세스가 OOM (CUDA 컨텍스트는 상한 밖)
  --mem_probe            : 힘 한 번만 계산하고 최대 메모리를 mem_probe.json 에 (이완·에너지 기록 없음)
  ⚠ 감시는 표본(기본 2 s)이다 — 표본 간격보다 빠른 급등은 못 막는다. 남의 잡(li2s·탄성)을 멈추거나 늦추지 않는다.

W_ad Ag–C|Li U 단계 (2026-12-01 · 사전등록 wad_agc_li_interfaces_prereg_2026_12_01 §7 · 카드 도구 agc_li.py 가 부른다):
  relax_masked() · single_points() · atm_term() — **색인 마스크** 이완 (FixAtoms + FixedLine z · 셀 고정 · FIRE) 과 단일점.
  ROLES · interface_check 는 원소로 두 몸체를 가르는데 이 카드는 Li 가 양쪽에 다 있다 (LPSCl|Li · Li₂S|Li …) — 그래서 ROLES 에 ALI_* 를
  넣지 않고 빌더 meta 의 색인을 그대로 건다. 화면에는 진행 (잡 · 스텝 · 벽시계) 만 찍고 에너지 · 힘은 raw_result.json 에만 쓴다
  (결과 전 규칙 — 판독은 사용자가 부를 때 agc_li.py --readout). calc "lj" = 시험용 Lennard-Jones (물리 아님 · 모든 원소).

⛔ 못 하는 것: **이완 모드는** W 를 내지 않는다 (W 는 --w_from · 이완 에너지는 원출력 로그에만 — 결과표·W·후보 선택·게이트 조정에 쓰지 않는다 · 카드 v5 S3 전 예외 규칙) ·
  turbo 모드는 받지 않는다 (카드 결박 = default) · 3체 D3 를 켜지 않는다 · 셀을 풀지 않는다.
  UMA 결박의 패키지 보조 파일 예외 (models/uma/Jd.pt · …/quaternion/wigner_d_coefficients.pt · realpath 상대 경로 일치) 는 CPU 실제 로더
  (fairchem-core 2.21.0) 로만 확인했다 — CUDA 전용 경로 (GPU custom kernel · umas_fast_gpu) 가 다른 파일을 torch.load 하면 지금처럼 거부한다.
  보조 파일 두 개는 2.21.0 고정 sha256 과 다르면 거부하고, 설치된 fairchem-core 가 2.21.0 이 아니면 UMA 결박 자체를 거부한다
  (판 = `fairchem.core.__version__` 문자열 · 배포 메타데이터 · 휠 RECORD 는 안 본다 — 판 문자열만 2.21.0 으로 고친 다른 코드는 못 가린다).
  체크포인트 최상위가 객체면 패키지의 `units/mlip_unit/api/inference.py` 에서 온 MLIPInferenceCheckpoint 클래스 그 자체만 받는다
  (같은 이름 · 같은 칸의 다른 클래스 · 칸이 더 붙은 인스턴스는 거부) · 일반 dict 최상위는 지금까지와 같은 dict 경로로 받는다 (Jd 값 규칙 없음 ·
  결정 개정 D-2026-12-16-dem-req03-gb-theta-uma-weight-proof-rule-amend1-dict-top — 진짜 2.21.0 로더는 dict 최상위에서 결박 전에 멈춘다 ·
  이 길은 fairchem 없는 가짜 UMA 자가시험이 쓴다).
  설정 칸 (model_config · tasks_config) 은 대조하지 않는다 — 결정적 sha256 만 기록한다. fairchem 의 학습 → 추론 체크포인트 변환
  (dcp_to_torch_save) 이 남기는 OmegaConf DictConfig · ListConfig 노드는 OmegaConf.to_container(resolve=False · 보간 · '???' 글자 그대로 ·
  enum 값은 이름) 로 일반 dict · list 로 편 뒤 지문을 낸다 (편 노드 수만 기록) · Enum 키는 펴기 전에 거부한다 (이름 글자로 펴면 같은 이름
  문자열 키와 합쳐져 값 하나가 조용히 사라진다 · GL R12) · 편 뒤에도 순수 메타데이터 (None · bool · int · float · str (utf-8 로 부호화되는 것만) ·
  bytes · 일반 dict · list · tuple) 가 아니면 거부한다. Enum 값은 이름 글자로 펴므로 사용자 정의 Enum 의 이름이 부를 때마다 바뀌면
  (동적 Enum) 같은 설정이 지문 둘이 된다 — 막지 않는다 (Codex GM P3 · 공식 패키지 체크포인트에서는 못 봤다 · 다른 설정을 받게 되면 동적 Enum 을
  거부하거나 정적 이름만 받는다). 실제 uma-s-1p1 의 설정 칸은 형만 쟀다 (kgy 2026-12-16 검사용 프로브 ·
  model_config = 일반 dict 안 OmegaConf 노드 2 · tasks_config = ListConfig 노드 1 · 편 뒤 모두 순수) — 지금 코드로 실물 체크포인트를
  결박한 적은 아직 없다 (펴기 · 지문 · 결박은 그 변환 경로를 그대로 밟은 합성 체크포인트로만 확인했다 · 다른 객체가 들어 있으면 결박이 멈춘다).
  Jd 값 규칙은 backbone.Jd_0 · Jd_1 · Jd_2 세 키 · float64↔float32 · 같은 모양에만 적용한다 (Jd_3 이상 · float16 · bfloat16 은 바이트 일치 ·
  '같다' = float32 로 맞춘 바이트가 같고 맞춘 값이 다 유한하다 — −0/+0 차이는 거부 · 맞춘 값에 ±inf · NaN 이 하나라도 있으면 (float32 로
  넘치는 유한 float64 1e39 포함) '같다' 를 주지 않는다 · NaN payload 를 견주는 것이 아니라 NaN 이면 늘 아니다 · GL R13). GPU 에서 float64→float32 로 내린 값이 CPU 와 같은지는
  CPU 실제 로더로만 확인했다.
  가중치 증명의 추적 구간 (GL R11): open() · torch.load · load_predict_unit 추적은 pretrained_mlip.get_predict_unit 호출 동안만 걸린다 —
  FAIRChemCalculator 생성자 · 평가 (첫 예측의 지연 초기화 포함) 중의 추가 로드 · 반환 뒤의 파일 덮어쓰기는 못 본다 (반환 시점에 체크포인트 ·
  로드한 보조 파일을 다시 해시하고 · 구간 안에서 보조 파일을 쓰기로 열면 거부하고 · 봉인 전 verify_calc_active_weights 가 활성 가중치를 다시
  대조할 뿐이다). 체크포인트 칸의 '읽음' 기록은 접근 기록이다 (items() 뷰를 만드는 것만으로도 읽음 · dict.items(x) 로 직접 돌면 기록이 안 남는다) —
  그 값이 실제로 활성 모델로 갔는지는 지문 대조가 가린다. 보조 파일 로드가 0 개여도 결박 단계는 거부하지 않는다 — v1-judge 가 봉인의
  aux_package_loads 를 2.21.0 고정값과 다시 대조하고 (두 파일 · 각 1 회 이상 · GL R14), kgy --check 가 같은 env 의 CPU 에서 실물
  make_calc_bound 를 한 번 돌려 본다 (run_gb_theta_uma_kgy.sh · 에너지 평가 없음).
  --selftest 의 torch 갈래 (Jd 지문의 float32 맞춤) 와 진짜 OmegaConf 펴기 검사는 torch · omegaconf 가 있는
  python 에서만 돈다 — 없으면 세지 않고 끝 줄에 '미검' 을 붙인다 (그 python 의 ✅ 는 그 두 갈래를 보증하지 않는다).
"""
import argparse
import collections
import copy
import dataclasses
import enum
import glob
import hashlib
import inspect
import json
import math
import os
import struct
import subprocess
import sys
import tempfile
import threading
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import se_sym_slab as S  # noqa: E402

SlabError = S.SlabError
D3_PARAMS = {"functional": "PBE", "damping": "BJ", "s6": 1.0, "s8": 0.7875, "a1": 0.4289, "a2": 4.4407, "three_body": False}
ROLES = {"V2": (("Ag",), ("C",)), "V3": (S.SE_ELEMENTS, ("Ag",)), "V4": (S.SE_ELEMENTS, ("C", "H")), "V5": (S.SE_ELEMENTS, ("Ag",)),
         "P1": (S.SE_ELEMENTS, ("Ag",)), "P2": (S.SE_ELEMENTS, ("C",)),      # P1·P2 = SE 쌍 전체 계면 (build_full)
         "P2S": (S.SE_ELEMENTS, ("C",))}                                      # P2′ 작은 탄소 (외주 2차 카드 · build_p2small)


def _sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def _gpu_total_mib():
    """GPU 0 사용량 합계 (MiB) · 못 읽으면 None. 시험에서는 WAD_NVSMI 가 명령을 바꾼다."""
    cmd = os.environ.get("WAD_NVSMI", "nvidia-smi")
    try:
        r = subprocess.run([cmd, "--query-gpu=memory.used", "--format=csv,noheader,nounits", "-i", "0"],
                           capture_output=True, text=True, timeout=20)
        return int(r.stdout.strip().splitlines()[0].strip())
    except Exception:  # noqa: BLE001
        return None


def gpu_start_gate(start_max, wait_s, poll=None):
    """합계 ≤ start_max 가 될 때까지 기다린다 → {ok, last_MiB, waited_s, reason}. 못 읽으면 시작하지 않는다 (fail-closed)."""
    poll = float(os.environ.get("WAD_GUARD_POLL", "30")) if poll is None else poll
    t0 = time.time()
    while True:
        u = _gpu_total_mib()
        w = round(time.time() - t0, 1)
        if u is None:
            return {"ok": False, "last_MiB": None, "waited_s": w, "reason": "nvidia-smi 를 못 읽었다 — 시작하지 않는다 (fail-closed)"}
        if u <= start_max:
            return {"ok": True, "last_MiB": u, "waited_s": w, "reason": f"합계 {u} ≤ {start_max}"}
        if time.time() - t0 >= wait_s:
            return {"ok": False, "last_MiB": u, "waited_s": w, "reason": f"합계 {u} > {start_max} 가 {wait_s}s 계속 — 시작하지 않는다"}
        print(f"  대기 — GPU 합계 {u} > {start_max} MiB", flush=True)
        time.sleep(poll)


def start_gpu_watchdog(kill_total, out_dir, sample=None):
    """감시 스레드 — 합계 > kill_total 이면 **이 프로세스만** 끝낸다 (os._exit(3) · gpu_guard.json). 세 번 연속 못 읽어도 끝낸다."""
    sample = float(os.environ.get("WAD_GUARD_SAMPLE", "2")) if sample is None else sample

    def _abort(reason, u):
        try:
            os.makedirs(out_dir, exist_ok=True)
            json.dump({"killed_by": "gpu_watchdog", "reason": reason, "total_MiB": u, "kill_total_MiB": kill_total,
                       "at": time.strftime("%Y-%m-%d %H:%M:%S")}, open(os.path.join(out_dir, "gpu_guard.json"), "w", encoding="utf-8"),
                      ensure_ascii=False, indent=1)
        finally:
            print(f"⛔ GPU 감시: {reason} — 이 프로세스만 멈춘다 (종료 3)", flush=True)
            os._exit(3)

    def loop():
        miss = 0
        while True:
            u = _gpu_total_mib()
            if u is None:
                miss += 1
                if miss >= 3:
                    _abort("nvidia-smi 를 세 번 연속 못 읽었다 (fail-closed)", None)
            else:
                miss = 0
                if u > kill_total:
                    _abort(f"GPU 합계 {u} > {kill_total} MiB", u)
            time.sleep(sample)

    th = threading.Thread(target=loop, daemon=True)
    th.start()
    return th


def _peak_mem():
    try:
        import torch
        if torch.cuda.is_available():
            return {"max_reserved_MiB": round(torch.cuda.max_memory_reserved() / 2 ** 20), "max_allocated_MiB": round(torch.cuda.max_memory_allocated() / 2 ** 20)}
    except Exception:  # noqa: BLE001
        pass
    return None


def load_model(model_dir):
    from ase.io import read
    meta = json.load(open(os.path.join(model_dir, "meta.json"), encoding="utf-8"))
    bp = os.path.join(model_dir, "bound.extxyz")
    got = _sha(bp)
    want = meta.get("sha256", {}).get("bound")
    if want and got != want:
        raise SlabError(f"bound.extxyz sha256 가 meta 와 다르다 (손댄 좌표?) — {got[:16]} ≠ {want[:16]}")
    init = read(bp)
    init.set_pbc((True, True, False))
    model = meta.get("model")
    if model not in ROLES:
        raise SlabError(f"meta.model = {model!r} — {'·'.join(ROLES)} 중 하나여야 한다")
    sub_el, ads_el = ROLES[model]
    fixed = meta.get("fixed_idx")
    lateral = meta.get("lateral_fixed_idx", [])
    if fixed is None:
        raise SlabError("meta 에 fixed_idx 가 없다 — 빌더 산출물이 아니다")
    return init, meta, sub_el, ads_el, fixed, lateral, got


def preflight(init, sub_el, ads_el, fixed, lateral):
    """마스크가 정책 집합과 같고 · 흡착면·유한성 등이 초기 구조에서 성립하는지 (init↔init 는 변위 0 이라 제약 검사는 통과해야 한다)."""
    r = S.interface_check(init, init.copy(), ads_elements=ads_el, substrate_elements=sub_el, fixed_idx=fixed, lateral_fixed_idx=lateral)
    if r["flags"]:
        raise SlabError("사전 점검 실패 — " + " | ".join(r["flags"]))
    return r


_WEIGHT_STRIP_PREFIXES = ("module.", "_orig_mod.")
_CKPT_WEIGHT_CONTAINER_KEYS = ("ema_state_dict", "model_state_dict", "state_dict", "model")
_ALLOWED_TOP_LEVEL_META_KEYS = frozenset((
    "_metadata",
    "_extra_state",
    "config",
    "model_config",
    "tasks_config",
    "epoch",
    "step",
    "steps",
    "version",
    "hyper_parameters",
    "pytorch-lightning_version",
    "lr_schedulers",
    "optimizer_states",
))
_ALLOWED_CKPT_SNAP_NAMES = frozenset(list(_CKPT_WEIGHT_CONTAINER_KEYS) + ["root_state_dict"])
_PLAIN_DICT_TYPES = (dict, collections.OrderedDict)
_PURE_METADATA_SCALAR_TYPES = (type(None), bool, int, float, str, bytes)
_PURE_METADATA_KEY_TYPES = (str, int)
_ALLOWED_STATE_DICT_TARGETS = frozenset(("module.state_dict", "state_dict_attr.state_dict", "weights_dict_attr.state_dict"))
_ALLOWED_BASE_WEIGHT_RULES = frozenset((
    "exact(strip=module.,_orig_mod.)",
    "strip_ckpt_prefix(model.)+strip(module.,_orig_mod.)",
    "strip_active_prefix(model.)+strip(module.,_orig_mod.)",
))
_LIVE_RUNTIME_BUFFERS_SUFFIX = "+live_runtime_buffers"
# fairchem 패키지 보조 파일 — 모델을 지을 때 읽는 회전 상수 표 (escn_md · quaternion · custom kernel · 체크포인트 아님 · 2026-12-15 잡 412113 거부 원인).
# realpath 가 realpath(dirname(fairchem.core.__file__)) 아래 이 상대 경로와 정확히 같을 때만 보조로 센다 (이름만 같은 파일 · 다른 폴더 · 밖으로 가는 링크 = 보조 아님).
_UMA_AUX_PKG_RELPATHS = ("models/uma/Jd.pt", "models/uma/common/quaternion/wigner_d_coefficients.pt")
# D-2026-12-16-dem-req03-gb-theta-uma-weight-proof-rule (사용자 비준 12-16 · 결박 · 봉인 전 검사 둘 다에 건다):
# ① 보조 파일 둘의 바이트는 fairchem-core 2.21.0 의 sha256 으로 고정 (다르면 거부) · 판이 2.21.0 이 아니면 UMA 결박 거부
_UMA_PROVEN_FAIRCHEM_VERSION = "2.21.0"
_UMA_AUX_PKG_SHA256 = {
    "models/uma/Jd.pt": "b4059c45be246dcb6c49c545670b65c56550eb0c2e7a9c92b4b50a92d370dbe2",
    "models/uma/common/quaternion/wigner_d_coefficients.pt": "f431b4f95162bdc6f69460db46ae9c386103c9289adcc348016918921dfdacf7",
}
# ② (a) 체크포인트 겉포장 — 패키지 안 이 모듈 파일의 이 클래스 객체 하나만 (이름 · 칸만 같은 다른 클래스 거부)
_MLIP_CKPT_MODULE = "fairchem.core.units.mlip_unit.api.inference"
_MLIP_CKPT_QUALNAME = "MLIPInferenceCheckpoint"
_MLIP_CKPT_MODULE_RELPATH = "units/mlip_unit/api/inference.py"
_MLIP_CKPT_FIELDS = ("model_config", "model_state_dict", "ema_state_dict", "tasks_config")
_MLIP_CKPT_WEIGHT_FIELDS = ("model_state_dict", "ema_state_dict")      # 가중치 대조 표 = 이 두 칸뿐 (읽기 추적)
_MLIP_CKPT_CONFIG_FIELDS = ("model_config", "tasks_config")            # 대조하지 않는다 — 지문만 기록
_MLIP_CONFIG_DIGEST_METHOD = ("_canonical_pure_metadata_digest: 형 표지 부호화 (N; B0/B1; I<정수>; F<IEEE-754 big-endian 8 바이트>; "
                              "S<바이트 수>:<utf-8>; Y<바이트 수>:<바이트>; list L[..] · tuple T(..) 순서대로; OrderedDict 순서대로; "
                              "dict 키 정렬 (정수 키 먼저 · 문자열 키)) 의 sha256 · OmegaConf DictConfig/ListConfig 노드는 먼저 "
                              "OmegaConf.to_container(resolve=False, enum_to_str=True) 로 일반 dict/list 로 편다 · 편 뒤 순수 메타데이터만 (아니면 거부)")
# ③ (b) 회전 상수 버퍼 — 정확히 이 세 키만 (EMA 칸 원 키는 'module.' 접두) · float64↔float32 쌍만 낮은 정밀도 (float32) 바이트로 값 비교
_JD_VALUE_RULE_KEYS = ("backbone.Jd_0", "backbone.Jd_1", "backbone.Jd_2")
_JD_VALUE_RULE_RAW_PREFIX = {"model_state_dict": "", "ema_state_dict": "module."}
_JD_VALUE_RULE_DTYPES = ("float32", "float64")
_JD_VALUE_RULE_ENTRY_KEYS = frozenset(("key", "raw_key", "shape", "checkpoint_dtype", "checkpoint_sha256",
                                       "checkpoint_float32_sha256", "live_dtype", "compared_dtype", "equal"))


def _safe_ident(s, limit=80):
    """거부 문구용 식별자 — 영숫자 · '_' · '.' · '-' 만 남긴다 (경로 · 홈 디렉터리가 문구에 실리지 않게)."""
    out = "".join(ch for ch in str(s) if ch.isalnum() or ch in "_.-")
    return (out[:limit] + "…") if len(out) > limit else (out or "?")


def _resolve_mlip_ckpt_class(pkg_root):
    """fairchem 패키지 (pkg_root = realpath(dirname(fairchem.core.__file__))) 안 units/mlip_unit/api/inference.py 의
    MLIPInferenceCheckpoint 클래스 객체 · 못 가르면 None. 새로 import 하지 않는다 (이미 올라온 sys.modules 만 본다 —
    torch.load 가 그 클래스를 풀었다면 모듈은 이미 올라와 있다). 조건: 모듈 이름 · 클래스 이름 · dataclass 칸 넷 (순서까지) ·
    모듈 파일 realpath 가 pkg_root 아래 정확히 그 상대 경로."""
    mod = sys.modules.get(_MLIP_CKPT_MODULE)
    if mod is None or not (isinstance(pkg_root, str) and pkg_root):
        return None
    try:
        cls = vars(mod).get(_MLIP_CKPT_QUALNAME)
    except TypeError:
        return None
    if not isinstance(cls, type) or cls.__module__ != _MLIP_CKPT_MODULE or cls.__qualname__ != _MLIP_CKPT_QUALNAME:
        return None
    if not dataclasses.is_dataclass(cls) or tuple(f.name for f in dataclasses.fields(cls)) != _MLIP_CKPT_FIELDS:
        return None
    mf = getattr(mod, "__file__", None)
    if not (isinstance(mf, str) and mf) or _pkg_relpath(os.path.realpath(mf), pkg_root) != _MLIP_CKPT_MODULE_RELPATH:
        return None
    return cls


def _looks_like_mlip_ckpt(obj):
    """이름이 MLIPInferenceCheckpoint 이거나 칸 넷이 같은 dataclass 인스턴스 — 진짜 클래스가 아니면 거부 문구를 따로 단다."""
    t = type(obj)
    if getattr(t, "__name__", None) == _MLIP_CKPT_QUALNAME or str(getattr(t, "__qualname__", "")).rsplit(".", 1)[-1] == _MLIP_CKPT_QUALNAME:
        return True
    try:
        return (not isinstance(obj, type)) and dataclasses.is_dataclass(obj) and {f.name for f in dataclasses.fields(obj)} == set(_MLIP_CKPT_FIELDS)
    except Exception:  # noqa: BLE001
        return False


def _pkg_root_of(mod):
    """realpath(dirname(mod.__file__)) · __file__ 이 없으면 (가짜 모듈) None = 보조 예외 없음."""
    f = getattr(mod, "__file__", None)
    return os.path.realpath(os.path.dirname(f)) if isinstance(f, str) and f else None


def _pkg_relpath(rp, pkg_root):
    """rp (realpath) 가 pkg_root 안이면 '/' 로 이은 상대 경로 · 밖이거나 못 가르면 None."""
    if not (isinstance(rp, str) and rp and isinstance(pkg_root, str) and pkg_root):
        return None
    try:
        if os.path.commonpath([rp, pkg_root]) != pkg_root:
            return None
    except ValueError:
        return None
    return os.path.relpath(rp, pkg_root).replace(os.sep, "/")


def _norm_weight_key(key, extra_strip=()):
    s = str(key)
    prefixes = _WEIGHT_STRIP_PREFIXES + tuple(extra_strip)
    changed = True
    while changed:
        changed = False
        for pref in prefixes:
            if pref and s.startswith(pref):
                s = s[len(pref):]
                changed = True
    return s


def _tensor_spec(obj, torch_mod=None):
    """Return immutable (shape_tuple, dtype_str, contiguous_bytes_sha256) for a weight Tensor/ndarray, else None."""
    if obj is None or isinstance(obj, (bytes, bytearray, memoryview, str, int, float, bool, list, tuple, dict, set)):
        return None
    if torch_mod is not None:
        t_cls = getattr(torch_mod, "Tensor", None)
        if isinstance(t_cls, type) and isinstance(obj, t_cls):
            t = obj.detach().cpu().contiguous()
            shape = tuple(int(d) for d in t.shape)
            dt = str(t.dtype)
            if dt.startswith("torch."):
                dt = dt[6:]
            if t.numel() == 0:
                raw_b = b""
            else:
                try:
                    raw_b = t.reshape(-1).view(torch_mod.uint8).numpy().tobytes()
                except Exception:  # noqa: BLE001
                    raw_b = t.numpy().tobytes()
            return (shape, dt, hashlib.sha256(raw_b).hexdigest())
    if isinstance(obj, np.ndarray):
        if not np.issubdtype(obj.dtype, np.number):
            return None
        shape = tuple(int(d) for d in obj.shape)
        a = np.ascontiguousarray(obj)
        dt = str(a.dtype)
        return (shape, dt, hashlib.sha256(a.tobytes()).hexdigest())
    return None


def _float32_cast_sha(obj, torch_mod=None):
    """Jd 값 규칙용 — float64 · float32 텐서/배열을 float32 로 맞춘 (round-to-nearest-even) C 순서 바이트의 sha256.
    float32 는 그대로 · 다른 dtype (float16 · bfloat16 · 정수 …) 이나 다른 형이면 None (규칙 밖 → 바이트 그대로 비교).
    GL B-P2-2: float32 로 맞춘 값에 유한하지 않은 것 (±inf · NaN — 유한 float64 가 float32 로 넘친 1e39 → +inf 포함) 이 하나라도 있으면 None
    (inf 끼리 · payload 가 뭉개진 NaN 끼리 바이트가 같아져도 '같음' 으로 읽지 않는다 → 규칙 항목이 안 생기거나 '다름' · fail-closed)."""
    if torch_mod is not None:
        t_cls = getattr(torch_mod, "Tensor", None)
        if isinstance(t_cls, type) and isinstance(obj, t_cls):
            t = obj.detach().cpu()
            if t.dtype not in (getattr(torch_mod, "float32", None), getattr(torch_mod, "float64", None)):
                return None
            t = t.to(torch_mod.float32).contiguous()
            fin = getattr(torch_mod, "isfinite", None)
            if not callable(fin) or (t.numel() and not bool(fin(t).all())):
                return None
            return hashlib.sha256(t.numpy().tobytes() if t.numel() else b"").hexdigest()
    if isinstance(obj, np.ndarray) and obj.dtype in (np.dtype(np.float32), np.dtype(np.float64)):
        with np.errstate(over="ignore", invalid="ignore"):
            a32 = np.ascontiguousarray(obj.astype(np.float32))
        if a32.size and not bool(np.isfinite(a32).all()):
            return None
        return hashlib.sha256(a32.tobytes()).hexdigest()
    return None


def _jd_value_rule_compare(c_spec, c_f32, a_spec, a_f32):
    """Jd 세 키 하나의 값 비교 → (같음, 비교 dtype) · 규칙 밖 (모양이 다름 · float32/float64 가 아닌 dtype) 이면 None.
    dtype 이 같으면 그 정밀도의 원 바이트 (±0 · NaN payload 가 달라도 다름) · float64↔float32 면 둘 다 float32 로 맞춘 바이트
    (±0 이 달라도 다름 · 맞춘 값에 ±inf · NaN 이 있으면 지문이 None 이라 언제나 다름 — 넘친 1e39 와 +inf 를 같다고 하지 않는다)."""
    if tuple(c_spec[0]) != tuple(a_spec[0]) or c_spec[1] not in _JD_VALUE_RULE_DTYPES or a_spec[1] not in _JD_VALUE_RULE_DTYPES:
        return None
    if c_spec[1] == a_spec[1]:
        return c_spec[2] == a_spec[2], c_spec[1]
    return (isinstance(c_f32, str) and len(c_f32) == 64 and c_f32 == a_f32), "float32"


def _canonical_weights_digest(param_map):
    h = hashlib.sha256()
    for k in sorted(param_map):
        shp, dt, vsha = param_map[k]
        shp_s = ",".join(str(d) for d in shp)
        h.update(f"{k}\0{shp_s}\0{dt}\0{vsha}\n".encode("utf-8"))
    return h.hexdigest()


def _is_extra_state_key(k):
    """Explicit PyTorch module _extra_state key (root or dotted submodule)."""
    return isinstance(k, str) and (k == "_extra_state" or k.endswith("._extra_state"))


def _is_version_only_extra(k, v):
    """True ONLY for a plain dict {"version": <exact int>} on an explicit _extra_state key."""
    return (
        _is_extra_state_key(k)
        and type(v) in _PLAIN_DICT_TYPES
        and set(v) == {"version"}
        and type(v["version"]) is int
    )


def _is_state_dict_metadata_key(k):
    """Explicit PyTorch state_dict non-tensor metadata keys permitted ONLY when carrying strictly pure metadata."""
    return isinstance(k, str) and (k == "_metadata" or _is_extra_state_key(k))


def _is_pure_metadata_value(val, _depth=0, _seen=None):
    """Return True ONLY for strictly pure scalar/primitive metadata (None/bool/int/float/str/bytes and
    plain dict/OrderedDict(zero instance attrs)/list/tuple compositions thereof; ZERO tensors, numpy arrays,
    or custom objects)."""
    if _depth > 16:
        return False
    tv = type(val)
    if tv in _PURE_METADATA_SCALAR_TYPES:
        return tv is not str or _utf8_ok(val)          # agy B-P3-1: 짝 없는 서로게이트는 지문 (utf-8) 을 못 낸다 → 순수 아님
    if tv in (list, tuple):
        seen = set() if _seen is None else _seen
        vid = id(val)
        if vid in seen:
            return False
        seen.add(vid)
        try:
            return all(_is_pure_metadata_value(item, _depth + 1, seen) for item in val)
        finally:
            seen.remove(vid)
    if tv is collections.OrderedDict and vars(val):
        return False
    if tv in _PLAIN_DICT_TYPES:
        seen = set() if _seen is None else _seen
        vid = id(val)
        if vid in seen:
            return False
        seen.add(vid)
        try:
            for k, v in val.items():
                if type(k) not in _PURE_METADATA_KEY_TYPES or (type(k) is str and not _utf8_ok(k)):
                    return False
                if not _is_pure_metadata_value(v, _depth + 1, seen):
                    return False
            return True
        finally:
            seen.remove(vid)
    return False


def _utf8_ok(s):
    """str 이 utf-8 로 부호화되나 (짝 없는 UTF-16 서로게이트면 False)."""
    try:
        s.encode("utf-8")
        return True
    except UnicodeEncodeError:
        return False


def _canonical_pure_metadata_digest(val):
    """Deterministic type-tagged SHA-256 digest of a value already verified by _is_pure_metadata_value."""
    h = hashlib.sha256()

    def _feed(x):
        tx = type(x)
        if x is None:
            h.update(b"N;")
        elif tx is bool:
            h.update(b"B1;" if x else b"B0;")
        elif tx is int:
            h.update(f"I{x};".encode("ascii"))
        elif tx is float:
            h.update(b"F" + struct.pack(">d", x) + b";")
        elif tx is str:
            b = x.encode("utf-8")
            h.update(f"S{len(b)}:".encode("ascii") + b + b";")
        elif tx is bytes:
            h.update(f"Y{len(x)}:".encode("ascii") + x + b";")
        elif tx is list:
            h.update(f"L{len(x)}[".encode("ascii"))
            for item in x:
                _feed(item)
            h.update(b"];")
        elif tx is tuple:
            h.update(f"T{len(x)}(".encode("ascii"))
            for item in x:
                _feed(item)
            h.update(b");")
        elif tx is collections.OrderedDict:
            h.update(f"O{len(x)}{{".encode("ascii"))
            for k, v in x.items():
                _feed(k)
                _feed(v)
            h.update(b"};")
        elif tx is dict:
            h.update(f"D{len(x)}{{".encode("ascii"))
            items = sorted(x.items(), key=lambda kv: (0 if type(kv[0]) is int else 1, kv[0]))
            for k, v in items:
                _feed(k)
                _feed(v)
            h.update(b"};")
        else:
            raise TypeError(f"non-pure metadata type: {tx!r}")

    _feed(val)
    return h.hexdigest()


def _omegaconf_api():
    """이미 올라온 omegaconf 의 (DictConfig, ListConfig, OmegaConf) · 없거나 모듈 · 이름이 다르면 None.
    새로 import 하지 않는다 — 체크포인트를 풀며 OmegaConf 노드를 만들었다면 omegaconf 는 이미 sys.modules 에 있다."""
    mod = sys.modules.get("omegaconf")
    if mod is None:
        return None
    want = (("DictConfig", "omegaconf.dictconfig"), ("ListConfig", "omegaconf.listconfig"), ("OmegaConf", "omegaconf.omegaconf"))
    got = []
    for name, modname in want:
        c = getattr(mod, name, None)
        if not isinstance(c, type) or c.__module__ != modname or c.__qualname__ != name:
            return None
        got.append(c)
    return tuple(got)


class _ConfigFlattenError(ValueError):
    """_flatten_config_value 가 스스로 멈춘 까닭 — 문구는 고정 글자 (값 · 경로를 싣지 않는다) 라 거부 문구에 그대로 싣는다."""


def _has_enum_key(val, _depth=0):
    """dict · list · tuple 안 어디든 Enum 키가 있으면 True (to_container(enum_to_str=False) 의 결과를 본다 · 깊이 64 넘으면 True = 거부 쪽)."""
    if _depth > 64:
        return True
    if isinstance(val, dict):
        return any(isinstance(k, enum.Enum) for k in val) or any(_has_enum_key(v, _depth + 1) for v in val.values())
    if isinstance(val, (list, tuple)):
        return any(_has_enum_key(x, _depth + 1) for x in val)
    return False


def _flatten_config_value(val, oc_api, n_nodes, _depth=0, _seen=None):
    """설정 칸 지문용 — 값 안의 OmegaConf DictConfig · ListConfig 노드 (정확히 그 두 클래스) 를 OmegaConf.to_container
    (resolve=False · 보간 글자 그대로 · 해석기 안 부름 · enum 은 이름 글자) 로 일반 dict · list 로 편다. 펴진 노드 수를 n_nodes[0] 에 더한다.
    그 밖의 값은 그대로 둔다 (순수성은 다음 _is_pure_metadata_value 가 본다 — allow_objects 로 넣은 객체 · 텐서는 거기서 걸린다).
    원본은 바꾸지 않는다 (새 컨테이너). fairchem 2.21.0 의 학습 체크포인트 → 추론 체크포인트 변환 (dcp_to_torch_save) 은
    설정의 list 를 ListConfig 로 남긴다 (tasks_config = ListConfig · model_config 안 list 도) — 그래서 편다."""
    if _depth > 16:
        raise _ConfigFlattenError("깊이 16 넘음")
    tv = type(val)
    if oc_api is not None and tv in (oc_api[0], oc_api[1]):
        n_nodes[0] += 1
        # GL R12: Enum 키는 펴기 전에 거부 — enum_to_str 가 키도 이름 글자로 바꿔 같은 이름 문자열 키와 합쳐진다 (값 하나가 조용히 사라진다)
        raw = oc_api[2].to_container(val, resolve=False, throw_on_missing=False, enum_to_str=False)
        if _has_enum_key(raw):
            raise _ConfigFlattenError("Enum 키 (이름 글자로 펴면 같은 이름 문자열 키와 합쳐진다)")
        out = oc_api[2].to_container(val, resolve=False, throw_on_missing=False, enum_to_str=True)
        return _flatten_config_value(out, oc_api, n_nodes, _depth + 1, _seen)
    if tv in (list, tuple) or (tv in _PLAIN_DICT_TYPES and not (tv is collections.OrderedDict and vars(val))):
        seen = set() if _seen is None else _seen
        if id(val) in seen:
            raise _ConfigFlattenError("순환 참조")
        seen.add(id(val))
        try:
            if tv in _PLAIN_DICT_TYPES:
                return tv((k, _flatten_config_value(v, oc_api, n_nodes, _depth + 1, seen)) for k, v in val.items())
            return tv(_flatten_config_value(x, oc_api, n_nodes, _depth + 1, seen) for x in val)
        finally:
            seen.discard(id(val))
    return val


def _has_declared_attr(obj, attr):
    """Return True if attr is statically declared on obj (__dict__, class MRO, property/descriptor, or slot)."""
    try:
        inspect.getattr_static(obj, attr)
        return True
    except AttributeError:
        return False
    except Exception:  # noqa: BLE001
        return True


def _lookup_attr_strict(obj, attr):
    """Distinguish genuinely absent attributes from declared attributes/properties or dynamic lookups that raise
    on access (including AttributeError from a @property or descriptor), blocking __getattr__ delegation on
    statically declared attributes.
    Returns (status, value) where status is 'ok', 'absent', or 'error'."""
    if obj is None:
        return "absent", None
    declared = _has_declared_attr(obj, attr)
    try:
        return "ok", (type(obj).__getattribute__(obj, attr) if declared else getattr(obj, attr))
    except AttributeError:
        if declared:
            return "error", None
        return "absent", None
    except Exception:  # noqa: BLE001
        return "error", None


class _TrackedWeightsMixin:
    """Transparent inner weight-dict wrapper recording actual entry reads (surviving top-level copy()/dict(ck))."""

    def _record_read(self):
        self._inner_reads.add(self._snap_name)

    def __iter__(self):
        return super().__iter__()

    def keys(self):
        return super().keys()

    def _is_non_weight_meta_read(self, key, val):
        return key == "_metadata" or _is_version_only_extra(key, val)

    def __getitem__(self, key):
        val = super().__getitem__(key)
        if not self._is_non_weight_meta_read(key, val):
            self._record_read()
        return val

    def get(self, key, default=None):
        if key in self:
            val = super().__getitem__(key)
            if not self._is_non_weight_meta_read(key, val):
                self._record_read()
            return val
        return default

    def pop(self, key, *args):
        existed = key in self
        val = super().pop(key, *args)
        if existed and not self._is_non_weight_meta_read(key, val):
            self._record_read()
        return val

    def popitem(self, *args, **kwargs):
        kv = super().popitem(*args, **kwargs)
        if not self._is_non_weight_meta_read(kv[0], kv[1]):
            self._record_read()
        return kv

    def setdefault(self, key, default=None):
        existed = key in self
        val = super().setdefault(key, default)
        if existed and not self._is_non_weight_meta_read(key, val):
            self._record_read()
        return val

    def values(self):
        self._record_read()
        return super().values()

    def items(self):
        self._record_read()
        return super().items()

    def copy(self):
        self._record_read()
        base = collections.OrderedDict if isinstance(self, collections.OrderedDict) else dict
        out = base(super().items())
        if isinstance(out, collections.OrderedDict) and hasattr(self, "_metadata"):
            out._metadata = self._metadata
        return out

    def __copy__(self):
        return self.copy()

    def __deepcopy__(self, memo):
        self._record_read()
        base = collections.OrderedDict if isinstance(self, collections.OrderedDict) else dict
        out = base((copy.deepcopy(k, memo), copy.deepcopy(v, memo)) for k, v in super().items())
        if isinstance(out, collections.OrderedDict) and hasattr(self, "_metadata"):
            out._metadata = copy.deepcopy(self._metadata, memo)
        return out

    def __or__(self, other):
        if not isinstance(other, dict):
            return NotImplemented
        self._record_read()
        base = collections.OrderedDict if isinstance(self, collections.OrderedDict) else dict
        out = base(super().items())
        out.update(other)
        return out

    def __ror__(self, other):
        if not isinstance(other, dict):
            return NotImplemented
        self._record_read()
        base = collections.OrderedDict if isinstance(self, collections.OrderedDict) else dict
        out = base(other)
        out.update(super().items())
        return out


class _TrackedWeightsDict(_TrackedWeightsMixin, dict):
    def __init__(self, orig, snap_name, inner_reads):
        super().__init__(orig)
        self._snap_name = snap_name
        self._inner_reads = inner_reads


class _TrackedWeightsOrderedDict(_TrackedWeightsMixin, collections.OrderedDict):
    def __init__(self, orig, snap_name, inner_reads):
        super().__init__(orig)
        if hasattr(orig, "_metadata"):
            self._metadata = orig._metadata
        self._snap_name = snap_name
        self._inner_reads = inner_reads


_ACTIVE_DICT_TYPES = _PLAIN_DICT_TYPES + (_TrackedWeightsDict, _TrackedWeightsOrderedDict)


def _harvest_mapping_tensor_keys(mapping, torch_mod=None):
    """Collect ALL normalized tensor keys present in a plain dict/OrderedDict (even if it contains unparseable entries or collisions)."""
    keys = set()
    if type(mapping) not in _PLAIN_DICT_TYPES:
        return keys
    for k, v in mapping.items():
        if type(k) is not str or not k:
            continue
        if _tensor_spec(v, torch_mod) is not None:
            nk = _norm_weight_key(k)
            if nk:
                keys.add(nk)
                nk2 = _norm_weight_key(nk, extra_strip=("model.",))
                if nk2:
                    keys.add(nk2)
    return keys


def _snapshot_weight_mapping(mapping, torch_mod=None, collision_flag=None, allow_tracked=False, pure_extra_out=None, jd_meta_out=None):
    """jd_meta_out (dict) 을 주면 정규화 키가 _JD_VALUE_RULE_KEYS 인 텐서마다 {raw_key, f32_sha} 를 채운다 (Jd 값 규칙의 원 키 · float32 바이트 지문)."""
    allowed_types = _ACTIVE_DICT_TYPES if allow_tracked else _PLAIN_DICT_TYPES
    if type(mapping) not in allowed_types or len(mapping) == 0:
        return None
    if isinstance(mapping, collections.OrderedDict):
        allowed_attrs = (
            {"_metadata", "_snap_name", "_inner_reads"}
            if type(mapping) is _TrackedWeightsOrderedDict
            else {"_metadata"}
        )
        for ak, av in vars(mapping).items():
            if ak not in allowed_attrs:
                return None
            if ak == "_metadata":
                if not (type(av) in _PLAIN_DICT_TYPES and _is_pure_metadata_value(av)):
                    return None
    if type(mapping) is _TrackedWeightsDict:
        raw_items = dict.items(mapping)
    elif type(mapping) is _TrackedWeightsOrderedDict:
        raw_items = collections.OrderedDict.items(mapping)
    else:
        raw_items = mapping.items()
    out = {}
    seen_meta_keys = set()
    for k, v in raw_items:
        if type(k) is not str or not k:
            return None
        if k == "_metadata":
            if type(v) in _PLAIN_DICT_TYPES and _is_pure_metadata_value(v):
                if k in seen_meta_keys or k in out:
                    if collision_flag is not None:
                        collision_flag[0] = True
                    return None
                seen_meta_keys.add(k)
                continue
            return None
        spec = _tensor_spec(v, torch_mod)
        nk = _norm_weight_key(k)
        if not nk:
            if collision_flag is not None:
                collision_flag[0] = True
            return None
        if spec is None:
            if _is_extra_state_key(k) and _is_pure_metadata_value(v):
                if nk in out or nk in seen_meta_keys:
                    if collision_flag is not None:
                        collision_flag[0] = True
                    return None
                seen_meta_keys.add(nk)
                if pure_extra_out is not None:
                    pe_dig = _canonical_pure_metadata_digest(v)
                    if _is_version_only_extra(k, v):
                        pe_dig = "version_only:" + pe_dig
                    pure_extra_out[nk] = pe_dig
                continue
            return None
        if nk in out or nk in seen_meta_keys:
            if collision_flag is not None:
                collision_flag[0] = True
            return None
        out[nk] = spec
        if jd_meta_out is not None and nk in _JD_VALUE_RULE_KEYS:
            jd_meta_out[nk] = {"raw_key": k, "f32_sha": _float32_cast_sha(v, torch_mod)}
    if not out or not any(math.prod(shp) > 0 for shp, _, _ in out.values()):
        return None
    return out


class _TrackedCkptDictMixin:
    def _note(self, key):
        snap = self._key_to_snap.get(key)
        if snap is not None:
            self._accessed_set.add(snap)

    def _note_all(self):
        self._bulk_flag[0] = True
        for k, snap in self._key_to_snap.items():
            if k in self:
                self._accessed_set.add(snap)

    def __iter__(self):
        return super().__iter__()

    def keys(self):
        return super().keys()

    def __getitem__(self, key):
        val = super().__getitem__(key)
        self._note(key)
        return val

    def get(self, key, default=None):
        if key in self:
            val = super().__getitem__(key)
            self._note(key)
            return val
        return default

    def pop(self, key, *args):
        existed = key in self
        val = super().pop(key, *args)
        if existed:
            self._note(key)
        return val

    def popitem(self, *args, **kwargs):
        k, v = super().popitem(*args, **kwargs)
        self._note(k)
        return k, v

    def setdefault(self, key, default=None):
        existed = key in self
        val = super().setdefault(key, default)
        if existed:
            self._note(key)
        return val

    def values(self):
        self._note_all()
        return super().values()

    def items(self):
        self._note_all()
        return super().items()

    def copy(self):
        self._note_all()
        base = collections.OrderedDict if isinstance(self, collections.OrderedDict) else dict
        out = base(super().items())
        if isinstance(out, collections.OrderedDict) and hasattr(self, "_metadata"):
            out._metadata = self._metadata
        return out

    def __copy__(self):
        return self.copy()

    def __deepcopy__(self, memo):
        self._note_all()
        base = collections.OrderedDict if isinstance(self, collections.OrderedDict) else dict
        out = base((copy.deepcopy(k, memo), copy.deepcopy(v, memo)) for k, v in super().items())
        if isinstance(out, collections.OrderedDict) and hasattr(self, "_metadata"):
            out._metadata = copy.deepcopy(self._metadata, memo)
        return out

    def __or__(self, other):
        if not isinstance(other, dict):
            return NotImplemented
        self._note_all()
        base = collections.OrderedDict if isinstance(self, collections.OrderedDict) else dict
        out = base(super().items())
        out.update(other)
        return out

    def __ror__(self, other):
        if not isinstance(other, dict):
            return NotImplemented
        self._note_all()
        base = collections.OrderedDict if isinstance(self, collections.OrderedDict) else dict
        out = base(other)
        out.update(super().items())
        return out


class _TrackedCkptDict(_TrackedCkptDictMixin, dict):
    """Transparent dict wrapper recording which checkpoint weight containers were retrieved by the loader."""

    def __init__(self, orig, key_to_snap, accessed_set, bulk_flag=None):
        super().__init__(orig)
        self._key_to_snap = dict(key_to_snap)
        self._accessed_set = accessed_set
        self._bulk_flag = bulk_flag if bulk_flag is not None else [False]


class _TrackedCkptOrderedDict(_TrackedCkptDictMixin, collections.OrderedDict):
    """Transparent OrderedDict wrapper recording which checkpoint weight containers were retrieved by the loader."""

    def __init__(self, orig, key_to_snap, accessed_set, bulk_flag=None):
        super().__init__(orig)
        if hasattr(orig, "_metadata"):
            self._metadata = orig._metadata
        self._key_to_snap = dict(key_to_snap)
        self._accessed_set = accessed_set
        self._bulk_flag = bulk_flag if bulk_flag is not None else [False]


def _inspect_mlip_checkpoint(res, torch_mod, empty):
    """MLIPInferenceCheckpoint (호출자가 type(res) is 진짜 클래스 를 확인한 것) — D-2026-12-16 ② (a).
    - 인스턴스 속성 = dataclass 칸 넷 정확히 (더 붙거나 빠지면 거부).
    - 설정 칸 둘 (model_config · tasks_config) 은 OmegaConf 노드를 편 뒤 (_flatten_config_value) 순수 메타데이터여야 하고
      _canonical_pure_metadata_digest sha256 · 편 노드 수만 기록 (대조 안 함 · 못 펴거나 편 뒤에도 순수가 아니면 거부).
    - 가중치 칸 둘 (model_state_dict · ema_state_dict) 만 대조 표 — dict 최상위의 가중치 칸과 같은 스냅샷 규칙 (일반 dict/OrderedDict ·
      텐서 · 순수 _metadata/_extra_state 만 · 정규화 키 충돌 거부) + Jd 세 키의 원 키 · float32 바이트 지문 (jd_meta_by_snap)."""
    try:
        inst = dict(vars(res))
    except TypeError:
        return {**empty, "rejected_top_level": True, "container_reject": "MLIPInferenceCheckpoint 인스턴스 속성을 읽을 수 없음 (__dict__ 없음)"}
    if set(inst) != set(_MLIP_CKPT_FIELDS):
        diff = sorted(str(x) for x in set(inst) ^ set(_MLIP_CKPT_FIELDS))
        return {**empty, "rejected_top_level": True,
                "container_reject": "MLIPInferenceCheckpoint 인스턴스 속성이 dataclass 칸 넷과 다름 (" + ", ".join(_safe_ident(x) for x in diff) + ")"}
    oc_api = _omegaconf_api()
    cfg_plain, cfg_nodes = {}, {}
    for f in _MLIP_CKPT_CONFIG_FIELDS:
        n_ = [0]
        try:
            cfg_plain[f] = _flatten_config_value(inst[f], oc_api, n_)
        except Exception as e:  # noqa: BLE001
            why_ = str(e) if isinstance(e, _ConfigFlattenError) else type(e).__name__     # 남의 예외 문구는 싣지 않는다 (형 이름만)
            return {**empty, "rejected_top_level": True,
                    "container_reject": f"MLIPInferenceCheckpoint 설정 칸 {f} 을 일반 dict · list 로 펴지 못함 ({why_}) — 결정적 sha256 을 낼 수 없어 거부"}
        cfg_nodes[f] = n_[0]
    bad_cfg = [f for f in _MLIP_CKPT_CONFIG_FIELDS if not _is_pure_metadata_value(cfg_plain[f])]
    if bad_cfg:
        return {**empty, "rejected_top_level": True,
                "container_reject": "MLIPInferenceCheckpoint 설정 칸 " + ", ".join(bad_cfg)
                                    + " 이 (OmegaConf 노드를 편 뒤에도) 순수 메타데이터 (None · bool · int · float · str · bytes · 일반 dict · list · tuple) 가 아님"
                                    + " — 결정적 sha256 을 낼 수 없어 거부"}
    snaps, pure_extra_by_snap, raw_container_map, jd_meta_by_snap = {}, {}, {}, {}
    unparsed_containers, raw_tensor_keys = set(), set()
    collided = [False]
    for f in _MLIP_CKPT_WEIGHT_FIELDS:
        val = inst[f]
        if val is None:
            continue
        if type(val) in _PLAIN_DICT_TYPES and len(val) == 0:
            if type(val) is collections.OrderedDict and vars(val):
                unparsed_containers.add(f)
                raw_container_map[f] = f
            continue
        raw_container_map[f] = f
        if type(val) not in _PLAIN_DICT_TYPES:
            unparsed_containers.add(f)
            continue
        raw_tensor_keys.update(_harvest_mapping_tensor_keys(val, torch_mod))
        pe_map, jd_map = {}, {}
        snap = _snapshot_weight_mapping(val, torch_mod, collision_flag=collided, allow_tracked=False,
                                        pure_extra_out=pe_map, jd_meta_out=jd_map)
        if snap:
            snaps[f] = snap
            if pe_map:
                pure_extra_by_snap[f] = pe_map
            if jd_map:
                jd_meta_by_snap[f] = jd_map
        else:
            unparsed_containers.add(f)
    container = {
        "type": f"{_MLIP_CKPT_MODULE}.{_MLIP_CKPT_QUALNAME}",
        "weight_fields": sorted(snaps),
        "config_sha256": {f: _canonical_pure_metadata_digest(cfg_plain[f]) for f in _MLIP_CKPT_CONFIG_FIELDS},
        "config_digest_method": _MLIP_CONFIG_DIGEST_METHOD,
        "config_omegaconf_nodes": cfg_nodes,        # 기록만 — 편 OmegaConf 노드 수 (0 = 일반 컨테이너뿐) · 읽는 게이트 없음
    }
    if collided[0]:
        return {**empty, "raw_container_map": raw_container_map,
                "unparsed_containers": unparsed_containers | set(raw_container_map.values()),
                "raw_tensor_keys": raw_tensor_keys, "collided": True, "checkpoint_container": container}
    return {**empty, "snapshots": snaps, "pure_extra_by_snap": pure_extra_by_snap, "raw_container_map": raw_container_map,
            "unparsed_containers": unparsed_containers, "raw_tensor_keys": raw_tensor_keys,
            "checkpoint_container": container, "jd_meta_by_snap": jd_meta_by_snap}


def _inspect_checkpoint_load_result(res, torch_mod=None, mlip_ckpt_cls=None):
    """Immediately snapshot structured model weight mappings returned by torch.load (before caller mutation).
    Explicit allow-list ONLY:
    - Top-level payload MUST be a plain dict or OrderedDict (arbitrary objects / custom Mappings fail closed),
      OR exactly the class object mlip_ckpt_cls (fairchem 2.21.0 MLIPInferenceCheckpoint · resolved by the caller with
      _resolve_mlip_ckpt_class) → _inspect_mlip_checkpoint. A same-named / same-field dataclass that is not that class
      object fails closed with container_reject.
    - When top-level contains any canonical weight container key (ema_state_dict/model_state_dict/state_dict/model),
      top-level OrderedDict MUST carry zero instance attrs, every populated candidate weight container MUST be a
      plain dict or OrderedDict containing ONLY valid tensors/arrays (including direct tensor under _extra_state
      or .*._extra_state) or strictly pure primitive metadata under _metadata / _extra_state / .*._extra_state,
      and every non-container top-level key MUST be in _ALLOWED_TOP_LEVEL_META_KEYS with strictly pure metadata.
    - When top-level has NO canonical weight container key, accepts ONLY a flat root state_dict of torch.Tensor
      or numeric np.ndarray values (plus optional pure _metadata / _extra_state).
    - Any unparseable/nested/custom-Mapping container, disallowed top-level field, OrderedDict instance attr
      smuggling, or normalized key collision fails closed immediately.
    Extra keys: checkpoint_container (MLIP only · record-only: config sha256 · config_omegaconf_nodes · no gate reads it) · jd_meta_by_snap (MLIP only ·
    read by _match_weights_binding's Jd value rule) · container_reject (reason text · make_calc turns it into a conflict)."""
    empty = {
        "snapshots": {},
        "pure_extra_by_snap": {},
        "raw_container_map": {},
        "unparsed_containers": set(),
        "raw_tensor_keys": set(),
        "collided": False,
        "rejected_top_level": False,
        "checkpoint_container": None,
        "jd_meta_by_snap": {},
        "container_reject": None,
    }
    if mlip_ckpt_cls is not None and type(res) is mlip_ckpt_cls:
        return _inspect_mlip_checkpoint(res, torch_mod, empty)
    if _looks_like_mlip_ckpt(res):
        t = type(res)
        return {**empty, "rejected_top_level": True,
                "container_reject": f"최상위 형 {_safe_ident(getattr(t, '__module__', '?'))}.{_safe_ident(getattr(t, '__qualname__', '?'))} 이 "
                                    f"fairchem 패키지 ({_MLIP_CKPT_MODULE_RELPATH}) 의 {_MLIP_CKPT_QUALNAME} 클래스 자체가 아님 — 이름 · 칸만 같은 다른 클래스 거부"}
    if type(res) not in _PLAIN_DICT_TYPES:
        return {**empty, "rejected_top_level": True}
    snaps = {}
    pure_extra_by_snap = {}
    raw_container_map = {}
    unparsed_containers = set()
    raw_tensor_keys = set()
    collided = [False]
    has_any_container_key = False
    for k in _CKPT_WEIGHT_CONTAINER_KEYS:
        if k not in res:
            continue
        has_any_container_key = True
        val = res[k]
        if val is None:
            continue
        if type(val) in _PLAIN_DICT_TYPES and len(val) == 0:
            if type(val) is collections.OrderedDict and vars(val):
                unparsed_containers.add(k)
                raw_container_map[k] = k
            continue
        if type(val) in _PLAIN_DICT_TYPES:
            harvested = _harvest_mapping_tensor_keys(val, torch_mod)
            raw_tensor_keys.update(harvested)
            pe_map = {}
            snap = _snapshot_weight_mapping(
                val, torch_mod, collision_flag=collided, allow_tracked=False, pure_extra_out=pe_map
            )
            if snap:
                snaps[k] = snap
                if pe_map:
                    pure_extra_by_snap[k] = pe_map
                raw_container_map[k] = k
            else:
                unparsed_containers.add(k)
                raw_container_map[k] = k
        else:
            unparsed_containers.add(k)
            raw_container_map[k] = k
    if has_any_container_key:
        if type(res) is collections.OrderedDict and vars(res):
            return {**empty, "rejected_top_level": True}
        for name, value in res.items():
            if type(name) is not str or not name:
                return {**empty, "rejected_top_level": True}
            if name in _CKPT_WEIGHT_CONTAINER_KEYS:
                continue
            if name == "_metadata":
                if not (type(value) in _PLAIN_DICT_TYPES and _is_pure_metadata_value(value)):
                    return {**empty, "rejected_top_level": True}
            elif name in _ALLOWED_TOP_LEVEL_META_KEYS:
                if not _is_pure_metadata_value(value):
                    return {**empty, "rejected_top_level": True}
            else:
                return {**empty, "rejected_top_level": True}
    if collided[0]:
        return {
            **empty,
            "snapshots": {},
            "pure_extra_by_snap": {},
            "raw_container_map": raw_container_map,
            "unparsed_containers": unparsed_containers | set(raw_container_map.values()),
            "raw_tensor_keys": raw_tensor_keys,
            "collided": True,
            "rejected_top_level": False,
        }
    if not has_any_container_key and not snaps and not unparsed_containers:
        if len(res) > 0 and all(
            type(k) is str and k and (
                _tensor_spec(v, torch_mod) is not None
                or (k == "_metadata" and type(v) in _PLAIN_DICT_TYPES and _is_pure_metadata_value(v))
                or (_is_extra_state_key(k) and _is_pure_metadata_value(v))
            )
            for k, v in res.items()
        ):
            raw_tensor_keys.update(_harvest_mapping_tensor_keys(res, torch_mod))
            pe_root = {}
            snap = _snapshot_weight_mapping(
                res, torch_mod, collision_flag=collided, allow_tracked=False, pure_extra_out=pe_root
            )
            if snap and not collided[0]:
                snaps["root_state_dict"] = snap
                if pe_root:
                    pure_extra_by_snap["root_state_dict"] = pe_root
    return {
        **empty,
        "snapshots": snaps,
        "pure_extra_by_snap": pure_extra_by_snap,
        "raw_container_map": raw_container_map,
        "unparsed_containers": unparsed_containers,
        "raw_tensor_keys": raw_tensor_keys,
        "collided": bool(collided[0]),
        "rejected_top_level": False,
    }


def _extract_checkpoint_weight_snapshots(res, torch_mod=None):
    """Immediately snapshot structured model weight mappings returned by torch.load (before caller mutation).
    Accepts ONLY canonical model weight containers (ema_state_dict/model_state_dict/state_dict/model) or
    flat torch.Tensor/numeric ndarray root state_dict; NEVER raw bytes blobs and NEVER standalone
    tasks_config/auxiliary dicts. Rejects ANY normalized key collision (even equal tensors) across containers."""
    return _inspect_checkpoint_load_result(res, torch_mod)["snapshots"]


def _unwrap_base_calc(calc):
    if calc is not None and hasattr(calc, "mixer") and getattr(calc.mixer, "calcs", None):
        return calc.mixer.calcs[0]
    return calc


def _extract_module_param_keys(m):
    st_np, np_fn = _lookup_attr_strict(m, "named_parameters")
    if st_np != "ok" or not callable(np_fn):
        return None
    try:
        try:
            np_items = list(np_fn(remove_duplicate=False))
        except TypeError:
            np_items = list(np_fn())
        if all(isinstance(it, (tuple, list)) and len(it) == 2 and isinstance(it[0], str) and it[0] for it in np_items):
            return frozenset(_norm_weight_key(k) for k, _ in np_items)
    except Exception:  # noqa: BLE001
        return None
    return None


def _extract_active_model_weights(calc, torch_mod=None):
    """Extract live active model full state_dict (params + buffers + aliases) directly from calc.
    Inspects ALL model-owning paths (calc.predictor, calc.predict_unit, calc) without stopping at predictor.
    Distinguishes genuinely absent attributes from declared attributes/properties raising on access (failing
    closed immediately on ANY declared lookup error, including AttributeError). Deduplicates explicit model
    objects by identity:
    - >1 distinct explicit model object -> fail closed (ambiguous dual active models)
    - ==1 unique explicit model object -> inspect ONLY that exact object (ZERO fallback to predictor.state_dict)
    - ==0 explicit model objects AND 0 lookup errors -> inspect fallback state_dict/weights across all holders,
      failing closed on conflicting/multiple distinct fallback weight holders."""
    if calc is None:
        return None
    calc = _unwrap_base_calc(calc)
    st_pred, pred = _lookup_attr_strict(calc, "predictor")
    if st_pred == "error":
        return None
    st_unit, unit = _lookup_attr_strict(calc, "predict_unit")
    if st_unit == "error":
        return None

    observed_model_slots = []
    unique_models = collections.OrderedDict()
    for slot_path, owner_obj, attr in (
        ("calc.predictor.model", pred, "model"),
        ("calc.predictor.module", pred, "module"),
        ("calc.predict_unit.model", unit, "model"),
        ("calc.predict_unit.module", unit, "module"),
        ("calc.model", calc, "model"),
        ("calc.module", calc, "module"),
    ):
        if owner_obj is None:
            continue
        st, val = _lookup_attr_strict(owner_obj, attr)
        if st == "error":
            return None
        if st == "ok" and val is not None:
            observed_model_slots.append((slot_path, id(val)))
            if id(val) not in unique_models:
                unique_models[id(val)] = val

    if unique_models:
        if len(unique_models) > 1:
            return None
        m = next(iter(unique_models.values()))
        owner_path = "+".join(p for p, _ in observed_model_slots)
        st_sd, sd_fn = _lookup_attr_strict(m, "state_dict")
        if st_sd == "error" or not callable(sd_fn):
            return None
        try:
            sd = sd_fn()
        except Exception:  # noqa: BLE001
            return None
        active_pe, active_jd = {}, {}
        active_sd = _snapshot_weight_mapping(sd, torch_mod, allow_tracked=True, pure_extra_out=active_pe, jd_meta_out=active_jd)
        if not active_sd:
            return None
        return {
            "kind": "module",
            "owner_path": owner_path,
            "owner_obj": m,
            "observed_slots": tuple(observed_model_slots),
            "holder_objs": (pred, unit),
            "state_dict": active_sd,
            "pure_extra_meta": active_pe,
            "jd_meta": active_jd,
            "param_keys": _extract_module_param_keys(m),
        }

    holder_paths_by_id = collections.OrderedDict()
    holder_obj_by_id = {}
    for h_path, h_obj in (
        ("calc.predictor", pred),
        ("calc.predict_unit", unit),
        ("calc", calc),
    ):
        if h_obj is None:
            continue
        hid = id(h_obj)
        holder_obj_by_id[hid] = h_obj
        holder_paths_by_id.setdefault(hid, []).append(h_path)

    fallback_cands = []
    for hid, h_paths in holder_paths_by_id.items():
        holder = holder_obj_by_id[hid]
        holder_path = "+".join(h_paths)
        st_sd, sd_attr = _lookup_attr_strict(holder, "state_dict")
        if st_sd == "error":
            return None
        if st_sd == "ok" and sd_attr is not None:
            if callable(sd_attr):
                try:
                    sd = sd_attr()
                except Exception:  # noqa: BLE001
                    return None
                active_pe, active_jd = {}, {}
                active_sd = _snapshot_weight_mapping(sd, torch_mod, allow_tracked=True, pure_extra_out=active_pe, jd_meta_out=active_jd)
                if not active_sd:
                    return None
                fallback_cands.append({
                    "kind": "module",
                    "owner_path": f"{holder_path}.state_dict()",
                    "owner_obj": holder,
                    "observed_slots": tuple((f"{p}.state_dict()", hid) for p in h_paths),
                    "holder_objs": (pred, unit),
                    "state_dict": active_sd,
                    "pure_extra_meta": active_pe,
                    "jd_meta": active_jd,
                    "param_keys": _extract_module_param_keys(holder),
                })
            elif type(sd_attr) in _ACTIVE_DICT_TYPES:
                active_pe = {}
                active_sd = _snapshot_weight_mapping(sd_attr, torch_mod, allow_tracked=True, pure_extra_out=active_pe)
                if not active_sd:
                    return None
                fallback_cands.append({
                    "kind": "state_dict_attr",
                    "owner_path": f"{holder_path}.state_dict",
                    "owner_obj": holder,
                    "observed_slots": tuple((f"{p}.state_dict", hid) for p in h_paths),
                    "holder_objs": (pred, unit),
                    "state_dict": active_sd,
                    "pure_extra_meta": active_pe,
                    "param_keys": None,
                })
            else:
                return None
        st_w, w_attr = _lookup_attr_strict(holder, "weights")
        if st_w == "error":
            return None
        if st_w == "ok" and w_attr is not None:
            if type(w_attr) in _ACTIVE_DICT_TYPES:
                active_pe = {}
                active_sd = _snapshot_weight_mapping(w_attr, torch_mod, allow_tracked=True, pure_extra_out=active_pe)
                if not active_sd:
                    return None
                fallback_cands.append({
                    "kind": "weights_dict_attr",
                    "owner_path": f"{holder_path}.weights",
                    "owner_obj": holder,
                    "observed_slots": tuple((f"{p}.weights", hid) for p in h_paths),
                    "holder_objs": (pred, unit),
                    "state_dict": active_sd,
                    "pure_extra_meta": active_pe,
                    "param_keys": None,
                })
            else:
                w_spec = _tensor_spec(w_attr, torch_mod)
                if w_spec is not None and math.prod(w_spec[0]) > 0:
                    fallback_cands.append({
                        "kind": "single_weights_attr",
                        "owner_path": f"{holder_path}.weights",
                        "owner_obj": holder,
                        "observed_slots": tuple((f"{p}.weights", hid) for p in h_paths),
                        "holder_objs": (pred, unit),
                        "single_spec": w_spec,
                    })
                else:
                    return None

    if len(fallback_cands) != 1:
        return None
    return fallback_cands[0]


def _strip_all_prefix(pmap, pref):
    if not pmap or not all(k.startswith(pref) for k in pmap):
        return None
    out = {k[len(pref):]: v for k, v in pmap.items()}
    return out if len(out) == len(pmap) and all(out) else None


def _strip_all_prefix_set(keys, pref):
    if keys is None:
        return None
    if not keys:
        return frozenset()
    if not all(k.startswith(pref) for k in keys):
        return None
    out = frozenset(k[len(pref):] for k in keys)
    return out if len(out) == len(keys) and all(out) else None


def _state_dict_alignments(cmap, amap, param_keys=None):
    yield ("exact(strip=module.,_orig_mod.)", cmap, amap, param_keys)
    c2 = _strip_all_prefix(cmap, "model.")
    if c2 is not None and not any(k.startswith("model.") for k in amap):
        yield ("strip_ckpt_prefix(model.)+strip(module.,_orig_mod.)", c2, amap, param_keys)
    a2 = _strip_all_prefix(amap, "model.")
    if a2 is not None and not any(k.startswith("model.") for k in cmap):
        p2 = _strip_all_prefix_set(param_keys, "model.")
        yield ("strip_active_prefix(model.)+strip(module.,_orig_mod.)", cmap, a2, p2)


def _schema_match_state_dict(cmap, amap, param_keys=None, allow_runtime_buffers=False, forbidden_extra_keys=frozenset()):
    """Determine key-schema compatibility BEFORE comparing tensor values.
    Live-only extra keys are permitted ONLY when allow_runtime_buffers=True, proven non-parameter buffers,
    AND absent from EVERY candidate weight dict in the checkpoint (forbidden_extra_keys)."""
    if not cmap or not amap:
        return None
    if not allow_runtime_buffers:
        for base_rule, cm, am, _ in _state_dict_alignments(cmap, amap, param_keys):
            if cm is not None and am is not None and set(cm) == set(am):
                return base_rule, cm, am, []
        return None
    if param_keys is None:
        return None
    for base_rule, cm, am, pkeys in _state_dict_alignments(cmap, amap, param_keys):
        if cm is None or am is None or pkeys is None:
            continue
        if set(cm).issubset(am):
            extra = sorted(k for k in am if k not in cm)
            if any(_is_extra_state_key(k) for k in extra):
                continue
            if extra and all(k not in pkeys for k in extra):
                if forbidden_extra_keys and any(
                    k in forbidden_extra_keys or _norm_weight_key(k, extra_strip=("model.",)) in forbidden_extra_keys
                    for k in extra
                ):
                    continue
                return base_rule + _LIVE_RUNTIME_BUFFERS_SUFFIX, cm, {k: am[k] for k in cm}, extra
    return None


def _match_full_state_dict(cmap, amap, param_keys=None, allow_runtime_buffers=False, forbidden_extra_keys=frozenset()):
    """Compare EVERY normalized checkpoint key against live active state_dict.
    Rejects any common-key mismatch or missing checkpoint key immediately.
    Live-only extra keys are permitted ONLY when allow_runtime_buffers=True, proven non-parameter buffers,
    AND absent from every weight dict in the checkpoint."""
    sch = _schema_match_state_dict(
        cmap, amap, param_keys=param_keys, allow_runtime_buffers=allow_runtime_buffers,
        forbidden_extra_keys=forbidden_extra_keys,
    )
    if sch is None:
        return None
    rule, cm, am, extra = sch
    return (rule, cm, am, extra) if cm == am else None


def _is_hex64(val):
    return isinstance(val, str) and len(val) == 64 and all(c in "0123456789abcdef" for c in val)


def _validate_jd_value_rule(entries, snap_name):
    """loaded_checkpoint_evidence.jd_value_rule (D-2026-12-16 ③) 형식 — 봉인 전 검사가 이 항목으로 Jd 세 키를 맞추므로 문지기다.
    키는 Jd 세 키 안 · 중복 없음 · 원 키 = 그 칸의 정해진 꼴 (EMA 'module.' 접두) · dtype float32/float64 · 비교 dtype = 둘 중 낮은 정밀도 ·
    지문 64 자리 (float32 체크포인트면 두 지문이 같아야) · equal 은 True 만 (같지 않은 항목은 결박 증거가 아니다)."""
    if not isinstance(entries, list):
        return None, "jd_value_rule 형식 오류 (목록만 허용)"
    pref = _JD_VALUE_RULE_RAW_PREFIX.get(snap_name)
    out, seen = [], set()
    for e in entries:
        if not isinstance(e, dict) or set(e) != _JD_VALUE_RULE_ENTRY_KEYS:
            return None, "jd_value_rule 항목 칸 형식 오류"
        k = e["key"]
        if not isinstance(k, str) or k not in _JD_VALUE_RULE_KEYS or k in seen:
            return None, f"jd_value_rule 키가 Jd 세 키 밖이거나 중복 ({_safe_ident(k)})"
        seen.add(k)
        if pref is None or e["raw_key"] != pref + k:
            return None, f"jd_value_rule 원 키가 {_safe_ident(snap_name)} 칸의 정해진 꼴이 아님 ({_safe_ident(e['raw_key'])})"
        shp = e["shape"]
        if not isinstance(shp, list) or not all(type(d) is int and d >= 0 for d in shp):
            return None, "jd_value_rule 모양 형식 오류"
        c_dt, a_dt, cmp_dt = e["checkpoint_dtype"], e["live_dtype"], e["compared_dtype"]
        if c_dt not in _JD_VALUE_RULE_DTYPES or a_dt not in _JD_VALUE_RULE_DTYPES:
            return None, "jd_value_rule dtype 이 float32 · float64 밖"
        if cmp_dt != (c_dt if c_dt == a_dt else "float32"):
            return None, "jd_value_rule 비교 dtype 이 둘 중 낮은 정밀도가 아님"
        if not (_is_hex64(e["checkpoint_sha256"]) and _is_hex64(e["checkpoint_float32_sha256"])):
            return None, "jd_value_rule 지문 형식 오류"
        if c_dt == "float32" and e["checkpoint_float32_sha256"] != e["checkpoint_sha256"]:
            return None, "jd_value_rule float32 체크포인트의 두 지문이 다름"
        if e["equal"] is not True:
            return None, "jd_value_rule 에 같지 않은 항목 — 결박 증거가 될 수 없다"
        out.append(dict(e, shape=list(shp)))
    return out, None


def validate_weight_transform_evidence(ev_rec):
    """Strict whitelist & transform-to-count invariant validation for loaded_checkpoint_evidence.
    Rejects unregistered transforms, legacy named_parameters subsets, single_param count!=1,
    missing checkpoint keys, and undeclared/inconsistent extra_live_buffer_keys.
    jd_value_rule (absent/None = no entries) is allowed ONLY with snap model_state_dict/ema_state_dict ->
    module.state_dict:exact(...) and is validated entry by entry (_validate_jd_value_rule); parsed["jd_value_rule"]
    is what verify_calc_active_weights applies."""
    if not isinstance(ev_rec, dict):
        return None, "loaded_checkpoint_evidence 누락"
    xform = ev_rec.get("weight_transform")
    if not isinstance(xform, str) or not xform or xform != xform.strip():
        return None, "weight_transform 누락 또는 공백 형식 오류"
    w_cnt = ev_rec.get("weight_param_count")
    if isinstance(w_cnt, bool) or not isinstance(w_cnt, int) or w_cnt < 1:
        return None, f"weight_param_count 오류 ({w_cnt!r})"
    ckpt_cnt = ev_rec.get("checkpoint_weight_key_count")
    if isinstance(ckpt_cnt, bool) or not isinstance(ckpt_cnt, int) or ckpt_cnt < 1 or ckpt_cnt != w_cnt:
        return None, f"checkpoint_weight_key_count ({ckpt_cnt!r}) 누락 또는 weight_param_count ({w_cnt}) 와 불일치"
    miss_cnt = ev_rec.get("missing_checkpoint_key_count")
    if isinstance(miss_cnt, bool) or not isinstance(miss_cnt, int) or miss_cnt != 0:
        return None, f"missing_checkpoint_key_count ({miss_cnt!r}) ≠ 0 — 미입증 누락 키 거부"
    extra_bufs = ev_rec.get("extra_live_buffer_keys")
    if (
        not isinstance(extra_bufs, list)
        or not all(isinstance(k, str) and k and k == k.strip() for k in extra_bufs)
        or len(set(extra_bufs)) != len(extra_bufs)
        or extra_bufs != sorted(extra_bufs)
    ):
        return None, "extra_live_buffer_keys 형식 오류 (정렬된 고유 문자열 목록만 허용)"
    if any(_is_extra_state_key(k) for k in extra_bufs):
        return None, "extra_live_buffer_keys 에 _extra_state 키는 허용되지 않는다"
    jd_raw = ev_rec.get("jd_value_rule")
    if jd_raw is not None and not isinstance(jd_raw, list):
        return None, "jd_value_rule 형식 오류 (목록만 허용)"
    snap_name, sep, rest = xform.partition("->")
    if not sep or snap_name not in _ALLOWED_CKPT_SNAP_NAMES:
        return None, f"허용 목록 밖의 체크포인트 스냅샷 출처 ({xform!r})"
    target, sep2, rule = rest.partition(":")
    if not sep2:
        return None, f"weight_transform 구문 오류 ({xform!r})"
    if target == "predictor.weights":
        prefix = "single_param("
        if not (rule.startswith(prefix) and rule.endswith(")")):
            return None, f"predictor.weights 변환 형식 오류 ({rule!r})"
        k0 = rule[len(prefix):-1]
        if not k0 or k0 != k0.strip() or any(ch.isspace() or ch in "()\x00" for ch in k0):
            return None, f"single_param 키 이름 오류 ({k0!r})"
        if w_cnt != 1 or ckpt_cnt != 1:
            return None, f"single_param 변환은 weight_param_count==1 만 허용 ({w_cnt})"
        if extra_bufs:
            return None, "single_param 변환에서 extra_live_buffer_keys 는 비어 있어야 한다"
        if jd_raw:
            return None, "single_param 변환에서 jd_value_rule 은 비어 있어야 한다"
        return {
            "mode": "single_param",
            "snap_name": snap_name,
            "target": target,
            "key": k0,
            "strip_active_model_prefix": False,
            "allow_extra_live_buffers": False,
            "jd_value_rule": [],
        }, None
    if target in _ALLOWED_STATE_DICT_TARGETS:
        allow_extra = rule.endswith(_LIVE_RUNTIME_BUFFERS_SUFFIX)
        if allow_extra:
            if target != "module.state_dict":
                return None, f"+live_runtime_buffers 는 module.state_dict 에서만 허용 ({target!r})"
            base_rule = rule[:-len(_LIVE_RUNTIME_BUFFERS_SUFFIX)]
            if not extra_bufs:
                return None, "+live_runtime_buffers 변환에는 비어 있지 않은 extra_live_buffer_keys 기록이 필수"
        else:
            base_rule = rule
            if extra_bufs:
                return None, "extra_live_buffer_keys 존재 시 +live_runtime_buffers 변환 기록이 필수"
        if base_rule not in _ALLOWED_BASE_WEIGHT_RULES:
            return None, f"허용 목록 밖의 state_dict weight_transform 규칙 ({rule!r})"
        jd_rule = []
        if jd_raw:
            if (target != "module.state_dict" or base_rule != "exact(strip=module.,_orig_mod.)"
                    or snap_name not in _JD_VALUE_RULE_RAW_PREFIX):
                return None, "jd_value_rule 은 model_state_dict/ema_state_dict → module.state_dict:exact 결박에서만 허용"
            jd_rule, jd_why = _validate_jd_value_rule(jd_raw, snap_name)
            if jd_rule is None:
                return None, jd_why
        return {
            "mode": "state_dict",
            "snap_name": snap_name,
            "target": target,
            "base_rule": base_rule,
            "strip_active_model_prefix": (base_rule == "strip_active_prefix(model.)+strip(module.,_orig_mod.)"),
            "allow_extra_live_buffers": allow_extra,
            "jd_value_rule": jd_rule,
        }, None
    return None, f"허용 목록 밖의 weight_transform 대상/부분집합 변환 거부 ({xform!r})"


_ACTIVE_MODEL_BINDINGS = collections.OrderedDict()
_MAX_ACTIVE_BINDINGS = 128


def _record_active_binding(calc, active_info, snap_name, weight_transform, active_sha, jd_value_rule=None, expected_specs=None):
    """jd_value_rule = 결박 때 정한 Jd 항목 (verify 가 증거와 같은지 본다 · 지우거나 바꾸면 거부) ·
    expected_specs = 결박 때 지문을 낸 키별 (모양 · dtype · sha) — 거부 문구에 다른 키를 적는 데만 쓴다 (판정은 지문)."""
    base_calc = _unwrap_base_calc(calc)
    if base_calc is None or not active_info:
        return
    cid = id(base_calc)
    _ACTIVE_MODEL_BINDINGS[cid] = {
        "calc": base_calc,
        "owner_path": active_info.get("owner_path"),
        "owner_obj": active_info.get("owner_obj"),
        "observed_slots": active_info.get("observed_slots"),
        "holder_objs": active_info.get("holder_objs"),
        "kind": active_info.get("kind"),
        "snap_name": snap_name,
        "weight_transform": weight_transform,
        "active_weights_sha256": active_sha,
        "pure_extra_meta": dict(active_info.get("pure_extra_meta") or {}),
        "jd_value_rule": copy.deepcopy(list(jd_value_rule or [])),
        "expected_specs": dict(expected_specs) if expected_specs else None,
    }
    _ACTIVE_MODEL_BINDINGS.move_to_end(cid)
    while len(_ACTIVE_MODEL_BINDINGS) > _MAX_ACTIVE_BINDINGS:
        _ACTIVE_MODEL_BINDINGS.popitem(last=False)


def _get_active_binding(calc):
    base_calc = _unwrap_base_calc(calc)
    if base_calc is None:
        return None
    rec = _ACTIVE_MODEL_BINDINGS.get(id(base_calc))
    if rec is not None and rec.get("calc") is base_calc:
        return rec
    return None


def _align_pure_extra_meta(pe_map, strip_model_prefix):
    if not pe_map:
        return {}
    if not strip_model_prefix:
        return dict(pe_map)
    aligned = {}
    for k, v in pe_map.items():
        nk = k[6:] if k.startswith("model.") and len(k) > 6 else k
        if nk in aligned:
            return None
        aligned[nk] = v
    return aligned


def _match_weights_binding(
    ckpt_snapshots,
    active_info,
    accessed_snaps=None,
    inner_read_snaps=None,
    bulk_top_accessed=False,
    extra_ckpt_norm_keys=frozenset(),
    unparsed_containers=frozenset(),
    rejected_container_structure=False,
    tracking_active=False,
    ckpt_pure_extra=None,
    ckpt_jd_meta=None,
):
    """Lock authoritative checkpoint weight source BEFORE value comparison and compare 100% of its keys.
    Fails closed immediately if ANY candidate container in the checkpoint is unparseable/unsupported,
    uses inner weight-entry reads to prove exact container selection (surviving peek/copy()/dict(ck)),
    NEVER falls back to a smaller subset dict (e.g. param-only EMA), NEVER hides keys from ANY checkpoint
    dict in extra_live_buffer_keys, and refuses ambiguous or unproven container selections.
    ckpt_jd_meta (MLIPInferenceCheckpoint only · {snap: {Jd key: {raw_key, f32_sha}}}) turns on the Jd value rule
    (D-2026-12-16 ③ · _apply_jd_value_rule_bind) for the locked snap; every other key stays byte-exact."""
    empty = {
        "weights_match": False,
        "checkpoint_weights_sha256": None,
        "active_model_weights_sha256": None,
        "weight_param_count": 0,
        "checkpoint_weight_key_count": 0,
        "missing_checkpoint_key_count": 0,
        "extra_live_buffer_keys": [],
        "weight_transform": None,
        "snap_name": None,
        "ambiguous_source": False,
        "unparsed_accessed": False,
        "jd_value_rule": [],
        "jd_value_rule_failures": [],
    }
    jd_failures = []
    if not ckpt_snapshots or not active_info:
        return empty
    unparsed_set = set(unparsed_containers) if unparsed_containers else set()
    if rejected_container_structure or unparsed_set:
        return {**empty, "unparsed_accessed": True}
    inner_set = set(inner_read_snaps) if inner_read_snaps else set()
    accessed_set = set(accessed_snaps) if accessed_snaps else set()
    if any(k not in ckpt_snapshots for k in (inner_set | accessed_set)):
        return {**empty, "unparsed_accessed": True}
    if tracking_active and not inner_set:
        return {**empty, "ambiguous_source": True}
    if len(inner_set) == 1:
        locked_names = [k for k in ckpt_snapshots if k in inner_set]
        cand_snaps = {k: ckpt_snapshots[k] for k in locked_names}
    elif len(inner_set) > 1:
        return {**empty, "ambiguous_source": True}
    elif accessed_set:
        if len(accessed_set) == 1 and (not bulk_top_accessed or len(ckpt_snapshots) == 1):
            locked_names = [k for k in ckpt_snapshots if k in accessed_set]
            cand_snaps = {k: ckpt_snapshots[k] for k in locked_names}
        else:
            return {**empty, "ambiguous_source": True}
    else:
        cand_snaps = dict(ckpt_snapshots)
    extra_norm = frozenset(
        nk
        for k in (extra_ckpt_norm_keys or ())
        for nk in (k, _norm_weight_key(k, extra_strip=("model.",)))
        if nk
    )
    all_ckpt_norm_keys = frozenset(
        nk
        for smap in ckpt_snapshots.values()
        for k in smap
        for nk in (k, _norm_weight_key(k, extra_strip=("model.",)))
    ) | extra_norm
    kind = active_info["kind"]
    ambiguous = False
    if kind in ("module", "state_dict_attr", "weights_dict_attr"):
        asd = active_info.get("state_dict")
        pkeys = active_info.get("param_keys")
        if asd:
            # Lock schema-eligible source BEFORE inspecting tensor values (exact schema first; never fall through on value mismatch).
            eligible = []
            for snap_name, cmap in cand_snaps.items():
                sch = _schema_match_state_dict(
                    cmap, asd, param_keys=pkeys, allow_runtime_buffers=False,
                    forbidden_extra_keys=all_ckpt_norm_keys,
                )
                if sch is not None:
                    eligible.append((snap_name, sch))
            if not eligible and kind == "module":
                for snap_name, cmap in cand_snaps.items():
                    sch = _schema_match_state_dict(
                        cmap, asd, param_keys=pkeys, allow_runtime_buffers=True,
                        forbidden_extra_keys=all_ckpt_norm_keys,
                    )
                    if sch is not None:
                        eligible.append((snap_name, sch))
            if eligible:
                distinct_contents = {
                    (
                        _canonical_weights_digest(sch[1]),
                        tuple(sorted(sch[1])),
                        tuple(sorted(((ckpt_pure_extra or {}).get(sn) or {}).items())),
                    )
                    for sn, sch in eligible
                }
                if len(distinct_contents) > 1:
                    ambiguous = True
                else:
                    chosen_name, chosen_sch = next(
                        ((sn, sc) for sn, sc in eligible if sn == "state_dict"),
                        eligible[0],
                    )
                    xform, cm, am, extra_bufs = chosen_sch
                    base_rule = (
                        xform[:-len(_LIVE_RUNTIME_BUFFERS_SUFFIX)]
                        if xform.endswith(_LIVE_RUNTIME_BUFFERS_SUFFIX)
                        else xform
                    )
                    c_pe = _align_pure_extra_meta(
                        (ckpt_pure_extra or {}).get(chosen_name),
                        base_rule == "strip_ckpt_prefix(model.)+strip(module.,_orig_mod.)",
                    )
                    a_pe = _align_pure_extra_meta(
                        active_info.get("pure_extra_meta"),
                        base_rule == "strip_active_prefix(model.)+strip(module.,_orig_mod.)",
                    )
                    if c_pe is None or a_pe is None:
                        return empty
                    c_pe_eff = {
                        k: v for k, v in c_pe.items()
                        if k in a_pe or not v.startswith("version_only:")
                    }
                    pure_extra_ok = (c_pe_eff == a_pe)
                    jd_entries = []
                    if (ckpt_jd_meta and kind == "module" and base_rule == "exact(strip=module.,_orig_mod.)"
                            and chosen_name in _JD_VALUE_RULE_RAW_PREFIX):
                        am, jd_entries, jd_failures = _apply_jd_value_rule_bind(
                            chosen_name, cm, am, ckpt_jd_meta.get(chosen_name) or {}, active_info.get("jd_meta") or {})
                    c_dig = _canonical_weights_digest(cm)
                    a_dig = _canonical_weights_digest(am)
                    if cm == am and c_dig == a_dig and pure_extra_ok and not jd_failures:
                        return {
                            "weights_match": True,
                            "checkpoint_weights_sha256": c_dig,
                            "active_model_weights_sha256": a_dig,
                            "weight_param_count": len(am),
                            "checkpoint_weight_key_count": len(cm),
                            "missing_checkpoint_key_count": 0,
                            "extra_live_buffer_keys": list(extra_bufs),
                            "weight_transform": f"{chosen_name}->{kind}.state_dict:{xform}",
                            "snap_name": chosen_name,
                            "ambiguous_source": False,
                            "jd_value_rule": jd_entries,
                            "jd_value_rule_failures": [],
                            "_matched_specs": dict(am),
                        }
    elif kind == "single_weights_attr":
        if len(all_ckpt_norm_keys) == 1:
            eligible_single = [(sn, cmap) for sn, cmap in cand_snaps.items() if len(cmap) == 1]
            if eligible_single:
                distinct_single = {
                    _canonical_weights_digest(cmap) for _, cmap in eligible_single
                }
                if len(distinct_single) > 1:
                    ambiguous = True
                else:
                    chosen_name, cmap = next(
                        ((sn, cm) for sn, cm in eligible_single if sn == "state_dict"),
                        eligible_single[0],
                    )
                    k0, spec0 = next(iter(cmap.items()))
                    aspec = active_info["single_spec"]
                    c_dig = _canonical_weights_digest({k0: spec0})
                    a_dig = _canonical_weights_digest({k0: aspec})
                    c_pe_s = (ckpt_pure_extra or {}).get(chosen_name) or {}
                    pure_extra_single_ok = all(v.startswith("version_only:") for v in c_pe_s.values())
                    if spec0 == aspec and c_dig == a_dig and pure_extra_single_ok:
                        return {
                            "weights_match": True,
                            "checkpoint_weights_sha256": c_dig,
                            "active_model_weights_sha256": a_dig,
                            "weight_param_count": 1,
                            "checkpoint_weight_key_count": 1,
                            "missing_checkpoint_key_count": 0,
                            "extra_live_buffer_keys": [],
                            "weight_transform": f"{chosen_name}->predictor.weights:single_param({k0})",
                            "snap_name": chosen_name,
                            "ambiguous_source": False,
                            "jd_value_rule": [],
                            "jd_value_rule_failures": [],
                            "_matched_specs": {k0: aspec},
                        }
    first_snap = next(iter(cand_snaps.values()))
    c_dig = _canonical_weights_digest(first_snap)
    a_dig = None
    miss_cnt = len(first_snap)
    if kind in ("module", "state_dict_attr", "weights_dict_attr"):
        am = active_info.get("state_dict")
        if am:
            a_dig = _canonical_weights_digest(am)
            miss_cnt = min(
                sum(1 for k in cm if k not in am_)
                for _, cm, am_, _ in _state_dict_alignments(first_snap, am)
                if cm is not None and am_ is not None
            )
    elif kind == "single_weights_attr" and len(first_snap) == 1:
        k0 = next(iter(first_snap))
        a_dig = _canonical_weights_digest({k0: active_info["single_spec"]})
        miss_cnt = 0
    return {
        "weights_match": False,
        "checkpoint_weights_sha256": c_dig,
        "active_model_weights_sha256": a_dig,
        "weight_param_count": 0,
        "checkpoint_weight_key_count": len(first_snap),
        "missing_checkpoint_key_count": miss_cnt,
        "extra_live_buffer_keys": [],
        "weight_transform": None,
        "snap_name": None,
        "ambiguous_source": ambiguous,
        "jd_value_rule": [],
        "jd_value_rule_failures": list(jd_failures),
    }


def _apply_jd_value_rule_bind(snap_name, cm, am, c_meta, a_meta):
    """결박 때 Jd 값 규칙 (D-2026-12-16 ③) — 정확히 _JD_VALUE_RULE_KEYS 세 키만 · 원 키가 그 칸의 정해진 꼴 ('module.' 접두 = EMA) 이고
    활성 원 키가 같을 때만 · float64↔float32 쌍은 둘 다 float32 로 맞춘 바이트가 같으면 활성 쪽 (모양 · dtype · sha) 을 체크포인트 것으로 바꿔
    지문을 낸다 (그래서 활성 지문 = 체크포인트 지문). 나머지 키 · 다른 dtype · 원 키가 다른 Jd 는 손대지 않는다 (바이트 그대로 비교).
    → (am', 항목 목록 (증거 jd_value_rule), 같지 않은 항목 목록)."""
    am2 = dict(am)
    entries, failures = [], []
    pref = _JD_VALUE_RULE_RAW_PREFIX[snap_name]
    for nk in _JD_VALUE_RULE_KEYS:
        if nk not in cm or nk not in am2:
            continue
        c_m, a_m = c_meta.get(nk), a_meta.get(nk)
        if not (isinstance(c_m, dict) and isinstance(a_m, dict)):
            continue
        if c_m.get("raw_key") != pref + nk or a_m.get("raw_key") != c_m.get("raw_key"):
            continue
        cmp_ = _jd_value_rule_compare(cm[nk], c_m.get("f32_sha"), am2[nk], a_m.get("f32_sha"))
        if cmp_ is None or not _is_hex64(c_m.get("f32_sha")):
            continue
        equal, cmp_dt = cmp_
        entry = {"key": nk, "raw_key": c_m["raw_key"], "shape": [int(d) for d in cm[nk][0]],
                 "checkpoint_dtype": cm[nk][1], "checkpoint_sha256": cm[nk][2], "checkpoint_float32_sha256": c_m["f32_sha"],
                 "live_dtype": am2[nk][1], "compared_dtype": cmp_dt, "equal": bool(equal)}
        if equal:
            am2[nk] = cm[nk]
            entries.append(entry)
        else:
            failures.append(entry)
    return am2, entries, failures


def _jd_value_rule_live_check(entry, live_spec, live_meta):
    """봉인 전 · 다시 검사 때 Jd 항목 하나 → (ok, 거부 까닭, 맞춘 spec 또는 None, 기록 항목)."""
    nk = entry["key"]
    c_spec = (tuple(entry["shape"]), entry["checkpoint_dtype"], entry["checkpoint_sha256"])
    if live_spec is None or not isinstance(live_meta, dict):
        return False, f"Jd 값 규칙: {nk} 가 활성 state_dict 에 없다", None, None
    if live_meta.get("raw_key") != entry["raw_key"]:
        return False, f"Jd 값 규칙: {nk} 활성 원 키 ({_safe_ident(live_meta.get('raw_key'))}) ≠ 결박 ({entry['raw_key']})", None, None
    cmp_ = _jd_value_rule_compare(c_spec, entry["checkpoint_float32_sha256"], live_spec, live_meta.get("f32_sha"))
    if cmp_ is None:
        return False, (f"Jd 값 규칙: {nk} 가 규칙 밖 (체크포인트 {entry['checkpoint_dtype']} {list(c_spec[0])} · 활성 "
                       f"{_safe_ident(live_spec[1])} {list(live_spec[0])} — float64↔float32 같은 모양만)"), None, None
    equal, cmp_dt = cmp_
    if not equal:
        return False, (f"Jd 값 규칙: {nk} 이 둘 중 낮은 정밀도 ({cmp_dt}) 로 맞춰도 값이 다름 "
                       f"(체크포인트 {entry['checkpoint_dtype']} · 활성 {live_spec[1]})"), None, None
    rec = {"key": nk, "checkpoint_dtype": entry["checkpoint_dtype"], "live_dtype": live_spec[1], "compared_dtype": cmp_dt, "equal": True}
    return True, None, c_spec, rec


def _diff_key_note(got_map, want_map, limit=3):
    """거부 문구용 — 결박 때와 (모양 · dtype · sha) 가 다른 키 (최대 limit 개 · dtype 바뀜 표시) · 비교 근거가 없으면 빈 문자열."""
    if not want_map:
        return ""
    keys = sorted(k for k in set(got_map) | set(want_map) if got_map.get(k) != want_map.get(k))
    if not keys:
        return ""
    parts = []
    for k in keys[:limit]:
        g, w = got_map.get(k), want_map.get(k)
        if g is None or w is None:
            parts.append(f"{_safe_ident(k)} ({'없어짐' if g is None else '새로 생김'})")
        elif g[1] != w[1]:
            parts.append(f"{_safe_ident(k)} ({w[1]}→{g[1]})")
        else:
            parts.append(f"{_safe_ident(k)} (값)")
    more = f" 외 {len(keys) - limit} 개" if len(keys) > limit else ""
    return f" — 다른 키 {len(keys)} 개: " + ", ".join(parts) + more


def verify_calc_active_weights(calc, ev_rec):
    """Re-verify live active state_dict (all checkpoint keys, including buffers & aliases) of calc
    directly against loaded_checkpoint_evidence (pre-eval and pre-seal), enforcing identical owner object,
    lookup path, target kind, and checkpoint dict source.
    Jd value rule (D-2026-12-16 ③ · evidence jd_value_rule, which must equal the binding's): ONLY those entries
    (backbone.Jd_0..2) are compared at the lower precision of checkpoint/live (float64↔float32) and, when equal,
    stand in with the checkpoint spec before the digest — every other key stays byte-exact. On success it APPENDS
    one record (live dtypes · compared dtypes) to ev_rec["jd_value_rule_checks"] (record-only: no gate reads it ·
    decision ③ 'record both dtypes'); evidence without entries is not touched."""
    if not isinstance(ev_rec, dict):
        return False, "loaded_checkpoint_evidence 누락"
    want_sha = ev_rec.get("active_model_weights_sha256")
    if not isinstance(want_sha, str) or len(want_sha) != 64 or not all(c in "0123456789abcdef" for c in want_sha):
        return False, "active_model_weights_sha256 누락/형식 오류"
    parsed, why = validate_weight_transform_evidence(ev_rec)
    if parsed is None:
        return False, why
    want_cnt = ev_rec["weight_param_count"]
    torch_mod = sys.modules.get("torch")
    active_info = _extract_active_model_weights(calc, torch_mod)
    if active_info is None:
        return False, "활성 계산기(calc.predictor)에서 구조화된 모델 파라미터를 추출할 수 없다"
    binding = _get_active_binding(calc)
    if binding is not None:
        if ev_rec.get("weight_transform") != binding["weight_transform"] or parsed["snap_name"] != binding["snap_name"]:
            return False, "체크포인트 가중치 출처(weight_transform/snap_name)가 초기 결박과 달라졌다"
        if want_sha != binding["active_weights_sha256"]:
            return False, "기대 활성 가중치 지문이 초기 결박과 달라졌다"
        if active_info.get("owner_path") != binding["owner_path"] or active_info.get("kind") != binding["kind"]:
            return False, f"활성 모델 조회 경로({active_info.get('owner_path')})가 초기 결박({binding['owner_path']})과 달라졌다"
        if active_info.get("owner_obj") is not binding["owner_obj"]:
            return False, "활성 모델 소유 객체가 초기 결박과 달라졌다 — 교체 거부"
        if binding.get("observed_slots") is not None and active_info.get("observed_slots") != binding["observed_slots"]:
            return False, "활성 모델 슬롯 결박 상태가 초기 결박과 달라졌다 — 교체 거부"
        if binding.get("holder_objs") is not None:
            cur_holders = active_info.get("holder_objs")
            old_holders = binding["holder_objs"]
            if (
                not isinstance(cur_holders, tuple)
                or len(cur_holders) != len(old_holders)
                or any(a is not b for a, b in zip(cur_holders, old_holders))
            ):
                return False, "활성 계산기 predictor/predict_unit 소유 객체가 초기 결박과 달라졌다 — 교체 거부"
        if (
            binding.get("pure_extra_meta") is not None
            and dict(active_info.get("pure_extra_meta") or {}) != binding["pure_extra_meta"]
        ):
            return False, "활성 모델 _extra_state 메타데이터가 초기 결박과 달라졌다 — 교체 거부"
        if parsed["jd_value_rule"] != binding.get("jd_value_rule", []):
            return False, "Jd 값 규칙 기록 (jd_value_rule) 이 초기 결박과 달라졌다 — 교체 거부"
    kind = active_info["kind"]
    if parsed["mode"] == "single_param":
        if kind != "single_weights_attr":
            return False, "single_param 증거와 활성 계산기 모델 형태가 불일치"
        got_sha = _canonical_weights_digest({parsed["key"]: active_info["single_spec"]})
        if got_sha != want_sha:
            return False, "활성 계산기(calc.predictor.weights) 실시간 파라미터 지문이 봉인 증거와 불일치"
        if binding is None:
            _record_active_binding(calc, active_info, parsed["snap_name"], ev_rec["weight_transform"], want_sha,
                                   jd_value_rule=[], expected_specs={parsed["key"]: active_info["single_spec"]})
        return True, None
    if f"{kind}.state_dict" != parsed["target"]:
        return False, f"활성 계산기 모델 형태({kind}.state_dict) ≠ 증거({parsed['target']})"
    am = active_info.get("state_dict")
    pkeys = active_info.get("param_keys")
    if not am:
        return False, "활성 계산기 모델 state_dict 추출 실패"
    if parsed["strip_active_model_prefix"]:
        am = _strip_all_prefix(am, "model.")
        pkeys = _strip_all_prefix_set(pkeys, "model.")
        if not am:
            return False, "strip_active_prefix(model.) 변환 실패"
    if parsed["allow_extra_live_buffers"]:
        if pkeys is None:
            return False, "실행 시 런타임 버퍼 예외 검증용 named_parameters 추출 실패"
        allowed_extra = set(ev_rec["extra_live_buffer_keys"])
        if not allowed_extra.issubset(am):
            return False, "기록된 extra_live_buffer_keys 일부가 활성 state_dict 에 없다"
        if not allowed_extra.isdisjoint(pkeys):
            return False, "extra_live_buffer_keys 에 학습 파라미터가 포함되어 거부"
        verified_am = {k: v for k, v in am.items() if k not in allowed_extra}
    else:
        verified_am = am
    if len(verified_am) != want_cnt:
        return False, f"활성 계산기 검증 대상 텐서 수({len(verified_am)}) ≠ 증거({want_cnt})"
    jd_checks = []
    if parsed["jd_value_rule"]:
        verified_am = dict(verified_am)
        live_jd = active_info.get("jd_meta") or {}
        for e in parsed["jd_value_rule"]:
            ok_e, why_e, c_spec, rec_e = _jd_value_rule_live_check(e, verified_am.get(e["key"]), live_jd.get(e["key"]))
            if not ok_e:
                return False, why_e
            verified_am[e["key"]] = c_spec
            jd_checks.append(rec_e)
    got_sha = _canonical_weights_digest(verified_am)
    if got_sha != want_sha:
        note = _diff_key_note(verified_am, (binding or {}).get("expected_specs"))
        return False, "활성 계산기 실시간 파라미터·버퍼 지문이 체크포인트 가중치 지문과 불일치" + note
    if binding is None:
        _record_active_binding(calc, active_info, parsed["snap_name"], ev_rec["weight_transform"], want_sha,
                               jd_value_rule=parsed["jd_value_rule"], expected_specs=verified_am)
    if jd_checks:
        prev = ev_rec.get("jd_value_rule_checks")
        ev_rec["jd_value_rule_checks"] = (list(prev) if isinstance(prev, list) else []) + [jd_checks]
    return True, None


def make_calc(kind, device, d3_kind, vram_cap_mib=None):
    info = {"calc": kind, "device": device}
    if kind == "emt":
        from ase.calculators.emt import EMT
        base = EMT(); info["emt"] = "ase EMT (시험용 · 물리 아님)"
        if vram_cap_mib:
            info["vram_cap"] = "해당 없음 (EMT)"
    elif kind == "lj":
        from ase.calculators.lj import LennardJones
        base = LennardJones(sigma=2.3, epsilon=0.02, rc=6.0, smooth=True); info["lj"] = "ase LennardJones σ 2.3 · ε 0.02 · rc 6 (시험용 · 물리 아님 · 모든 원소)"
        if vram_cap_mib:
            info["vram_cap"] = "해당 없음 (LJ)"
    elif kind == "uma":
        import fairchem.core as fc
        from fairchem.core import pretrained_mlip
        from fairchem.core.calculate.ase_calculator import FAIRChemCalculator
        import torch
        if vram_cap_mib and str(device).startswith("cuda") and torch.cuda.is_available():
            tot = torch.cuda.get_device_properties(0).total_memory / 2 ** 20
            frac = min(1.0, float(vram_cap_mib) / tot)
            torch.cuda.set_per_process_memory_fraction(frac, 0)
            info["vram_cap"] = {"cap_MiB": vram_cap_mib, "device_total_MiB": round(tot), "fraction": round(frac, 4),
                                "⚠": "CUDA 컨텍스트(수백 MiB)는 이 상한 밖이다"}
        import builtins as _builtins
        import io as _io
        _CKPT_EXTS = (".pt", ".pth", ".ckpt", ".safetensors", ".bin")
        _NON_CKPT_EXTS = (".py", ".pyc", ".pyo", ".so", ".pyd", ".dll", ".json", ".yaml", ".yml",
                          ".toml", ".cfg", ".ini", ".txt", ".md", ".lock", ".metadata", ".csv", ".log")
        _SYS_PREFIXES = ("/proc/", "/sys/", "/dev/", "/etc/", "/usr/")
        _orig_io_open = _io.open
        _orig_bi_open = _builtins.open
        _in_hash = [False]
        load_unit_ok, torch_load_ok, failed_loads = [], [], []
        io_ckpt_reads, io_bin_reads, io_ckpt_writes, io_writes = [], [], [], []
        aux_loads = []                     # 패키지 보조 파일 torch.load (체크포인트 증명 · 가중치 스냅샷 밖 · 변조 검사는 같다)
        _pkg_root = _pkg_root_of(fc)

        def _is_ckpt_name(path_str):
            return path_str.lower().endswith(_CKPT_EXTS)

        def _is_hex_sha(val):
            return isinstance(val, str) and len(val) == 64 and all(c in "0123456789abcdef" for c in val)

        def _names(paths):
            """거부 문구용 이름 (홈 경로 없음): 패키지 안 = fairchem.core/<상대 경로> · 밖 = 파일 이름 (64 자리 blob 이름은 앞 12 자리)."""
            out = []
            for p in paths:
                rel = _pkg_relpath(p, _pkg_root)
                b = os.path.basename(p) if isinstance(p, str) else "?"
                out.append(f"fairchem.core/{rel}" if rel is not None else (b[:12] + "…" if _is_hex_sha(b) else b))
            return ", ".join(out)

        def _is_non_ckpt_aux(rp, sfile):
            low = sfile.lower()
            if low.endswith(_NON_CKPT_EXTS) or "/.locks/" in rp or (os.sep + ".locks" + os.sep) in rp:
                return True
            return any(rp.startswith(pref) for pref in _SYS_PREFIXES)

        def _path_of(obj):
            p = obj if isinstance(obj, (str, os.PathLike)) else getattr(obj, "name", None)
            if isinstance(p, (str, os.PathLike)) and str(p):
                return os.path.realpath(os.fspath(p))
            return None

        def _sha_direct(rp):
            _in_hash[0] = True
            try:
                h = hashlib.sha256()
                with _orig_io_open(rp, "rb") as fh:
                    while True:
                        chunk = fh.read(4 * 1024 * 1024)
                        if not chunk:
                            break
                        h.update(chunk)
                return h.hexdigest()
            finally:
                _in_hash[0] = False

        def _sha_stream(fh):
            h = hashlib.sha256()
            n_bytes = 0
            while True:
                chunk = fh.read(4 * 1024 * 1024)
                if not chunk:
                    break
                if not isinstance(chunk, (bytes, bytearray)):
                    return None, 0
                h.update(chunk)
                n_bytes += len(chunk)
            return h.hexdigest(), n_bytes


        def _make_open_wrap(orig_open):
            def _open_wrap(file, *args, **kwargs):
                if not _in_hash[0] and isinstance(file, (str, os.PathLike)):
                    sfile = os.fspath(file)
                    if isinstance(sfile, str) and sfile:
                        rp = os.path.realpath(sfile)
                        mode = args[0] if args else kwargs.get("mode", "r")
                        mode_s = mode if isinstance(mode, str) else "r"
                        if any(ch in mode_s for ch in ("w", "a", "x", "+")):
                            if rp not in io_writes:
                                io_writes.append(rp)
                            if (_is_ckpt_name(sfile) or _is_ckpt_name(rp)) and rp not in io_ckpt_writes:
                                io_ckpt_writes.append(rp)
                        elif os.path.isfile(rp):
                            if _is_ckpt_name(sfile) or _is_ckpt_name(rp):     # agy B-P3-2: 확장자 없는 링크 → .pt 도 체크포인트 읽기로
                                io_ckpt_reads.append({"path": rp, "sha256": _sha_direct(rp)})
                            elif "b" in mode_s and not _is_non_ckpt_aux(rp, sfile):
                                io_bin_reads.append({"path": rp, "sha256": _sha_direct(rp)})
                return orig_open(file, *args, **kwargs)
            return _open_wrap

        class _HashedBytesIO(_io.BytesIO):
            pass

        patched = []
        mlip_mod = None
        try:
            import importlib
            mlip_mod = importlib.import_module("fairchem.core.units.mlip_unit")
        except Exception:  # noqa: BLE001
            mlip_mod = None
        for mod, attr, bucket, kw_keys in (
            (pretrained_mlip, "load_predict_unit", load_unit_ok, ("path", "checkpoint_path")),
            (mlip_mod, "load_predict_unit", load_unit_ok, ("path", "checkpoint_path")),
            (torch, "load", torch_load_ok, ("f",)),
        ):
            orig_fn = getattr(mod, attr, None) if mod is not None else None
            if callable(orig_fn) and not any(m is mod and a == attr for m, a, _ in patched):
                def _make_wrap(fn_, bkt_, kws_, tag_):
                    def _wrap(*args, **kwargs):
                        is_kw = False
                        kw_key = None
                        if args:
                            cand = args[0]
                        else:
                            cand = None
                            for k in kws_:
                                if k in kwargs:
                                    cand = kwargs[k]
                                    is_kw = True
                                    kw_key = k
                                    break
                        rp = _path_of(cand)
                        is_stream = (cand is not None) and (not isinstance(cand, (str, os.PathLike))) and callable(getattr(cand, "read", None))
                        call_args, call_kwargs = args, kwargs
                        consumed_sha = None
                        pre_sha = None
                        st_pre = None
                        fd_stat = None
                        tampered_pre = False
                        pos0 = None
                        used_copy = False
                        if is_stream:
                            can_seek = callable(getattr(cand, "seek", None)) and callable(getattr(cand, "tell", None))
                            if can_seek and hasattr(cand, "seekable"):
                                try:
                                    can_seek = bool(cand.seekable())
                                except Exception:  # noqa: BLE001
                                    can_seek = False
                            if can_seek:
                                pos0 = cand.tell()
                                consumed_sha, _ = _sha_stream(cand)
                                cand.seek(pos0)
                                if callable(getattr(cand, "fileno", None)):
                                    try:
                                        fd_stat = os.fstat(cand.fileno())
                                    except (OSError, ValueError, _io.UnsupportedOperation):
                                        fd_stat = None
                            else:
                                raw_buf = cand.read()
                                if isinstance(raw_buf, (bytes, bytearray)):
                                    consumed_sha = hashlib.sha256(raw_buf).hexdigest()
                                    buf_stream = _HashedBytesIO(bytes(raw_buf))
                                    cname = getattr(cand, "name", None)
                                    if cname is not None:
                                        buf_stream.name = cname
                                    used_copy = True
                                    if is_kw:
                                        call_kwargs = dict(kwargs)
                                        call_kwargs[kw_key] = buf_stream
                                    elif args:
                                        call_args = (buf_stream,) + args[1:]
                            disk_pre = _sha_direct(rp) if (rp and os.path.isfile(rp)) else None
                            rp_stat = os.stat(rp) if (rp and os.path.isfile(rp)) else None
                            inode_bad = (fd_stat is not None and rp_stat is not None
                                         and (fd_stat.st_ino != rp_stat.st_ino or fd_stat.st_dev != rp_stat.st_dev))
                            tampered_pre = (
                                (consumed_sha is None)
                                or (pos0 is not None and pos0 != 0)
                                or (rp is None)
                                or (disk_pre is None)
                                or (disk_pre != consumed_sha)
                                or inode_bad
                            )
                            pre_sha = consumed_sha
                        else:
                            if rp and os.path.isfile(rp):
                                st_pre = os.stat(rp)
                                pre_sha = _sha_direct(rp)
                                consumed_sha = pre_sha
                            else:
                                tampered_pre = True
                        try:
                            res = fn_(*call_args, **call_kwargs)
                        except Exception as exc:  # noqa: BLE001
                            failed_loads.append({"kind": tag_, "path": rp, "error": type(exc).__name__})
                            raise
                        rp_after = _path_of(cand)
                        post_sha = _sha_direct(rp_after) if (rp_after and os.path.isfile(rp_after)) else None
                        st_post = os.stat(rp_after) if (rp_after and os.path.isfile(rp_after)) else None
                        stream_post_bad = False
                        if is_stream and not used_copy and pos0 is not None and not getattr(cand, "closed", False):
                            try:
                                pos1 = cand.tell()
                                cand.seek(pos0)
                                s_after, _ = _sha_stream(cand)
                                cand.seek(pos1)
                                if s_after != consumed_sha:
                                    stream_post_bad = True
                            except Exception:  # noqa: BLE001
                                stream_post_bad = True
                        inode_after_bad = (
                            (st_pre is not None and (st_post is None or st_pre.st_ino != st_post.st_ino or st_pre.st_dev != st_post.st_dev))
                            or (fd_stat is not None and (st_post is None or fd_stat.st_ino != st_post.st_ino or fd_stat.st_dev != st_post.st_dev))
                        )
                        tampered = (
                            tampered_pre
                            or stream_post_bad
                            or inode_after_bad
                            or (rp_after != rp)
                            or (consumed_sha is None)
                            or (post_sha != consumed_sha)
                        )
                        aux_rel = _pkg_relpath(rp, _pkg_root) if tag_ == "load" else None
                        if aux_rel in _UMA_AUX_PKG_RELPATHS:
                            # 허용 목록 보조 파일 = 체크포인트 아님 — 따로 기록하고 결과를 그대로 돌려준다 (검사 · 감싸기 없음)
                            aux_loads.append({"relpath": aux_rel, "consumed_sha256": consumed_sha, "tampered": bool(tampered)})
                            return res
                        mlip_cls = None
                        if tag_ == "load":
                            mlip_cls = _resolve_mlip_ckpt_class(_pkg_root)      # 이 판 패키지의 클래스 객체 (없으면 None → 겉포장 거부)
                            ckpt_info = _inspect_checkpoint_load_result(res, torch, mlip_ckpt_cls=mlip_cls)
                            weight_snaps = ckpt_info["snapshots"]
                            pure_extra_by_snap = ckpt_info.get("pure_extra_by_snap", {})
                            raw_container_map = ckpt_info["raw_container_map"]
                            unparsed_containers = ckpt_info["unparsed_containers"]
                            raw_tensor_keys = ckpt_info["raw_tensor_keys"]
                            rejected_top_level = bool(ckpt_info.get("rejected_top_level"))
                            ckpt_container = ckpt_info.get("checkpoint_container")
                            jd_meta_by_snap = ckpt_info.get("jd_meta_by_snap") or {}
                            container_reject = ckpt_info.get("container_reject")
                        else:
                            weight_snaps = {}
                            pure_extra_by_snap = {}
                            raw_container_map = {}
                            unparsed_containers = set()
                            raw_tensor_keys = set()
                            rejected_top_level = False
                            ckpt_container = None
                            jd_meta_by_snap = {}
                            container_reject = None
                        accessed_snaps = set()
                        inner_read_snaps = set()
                        bulk_top_accessed = [False]
                        ret_res = res
                        if tag_ == "load" and mlip_cls is not None and type(res) is mlip_cls and ckpt_container is not None:
                            # D-2026-12-16 ② (a): 가중치 칸 둘을 dict 와 같은 읽기 추적 사전으로 바꿔 넘긴다 (설정 칸 · 클래스는 그대로)
                            repl_ = {}
                            for f_ in _MLIP_CKPT_WEIGHT_FIELDS:
                                fv_ = getattr(res, f_)
                                if f_ in weight_snaps and type(fv_) in _PLAIN_DICT_TYPES:
                                    repl_[f_] = (_TrackedWeightsOrderedDict if type(fv_) is collections.OrderedDict
                                                 else _TrackedWeightsDict)(fv_, f_, inner_read_snaps)
                            if repl_:
                                ret_res = dataclasses.replace(res, **repl_)
                        elif tag_ == "load" and type(res) in _PLAIN_DICT_TYPES:
                            if raw_container_map:
                                wrapped_items = []
                                for rk, rv in res.items():
                                    snap_name = raw_container_map.get(rk)
                                    if snap_name is not None and snap_name in weight_snaps and type(rv) in _PLAIN_DICT_TYPES:
                                        if type(rv) is collections.OrderedDict:
                                            rv = _TrackedWeightsOrderedDict(rv, snap_name, inner_read_snaps)
                                        else:
                                            rv = _TrackedWeightsDict(rv, snap_name, inner_read_snaps)
                                    wrapped_items.append((rk, rv))
                                if type(res) is collections.OrderedDict:
                                    ret_res = _TrackedCkptOrderedDict(wrapped_items, raw_container_map, accessed_snaps, bulk_top_accessed)
                                    if hasattr(res, "_metadata"):
                                        ret_res._metadata = res._metadata
                                else:
                                    ret_res = _TrackedCkptDict(wrapped_items, raw_container_map, accessed_snaps, bulk_top_accessed)
                            elif "root_state_dict" in weight_snaps:
                                if type(res) is collections.OrderedDict:
                                    ret_res = _TrackedWeightsOrderedDict(res, "root_state_dict", inner_read_snaps)
                                else:
                                    ret_res = _TrackedWeightsDict(res, "root_state_dict", inner_read_snaps)
                        bkt_.append({
                            "path": rp,
                            "consumed_sha256": consumed_sha,
                            "sha256_before": pre_sha,
                            "sha256_after": post_sha,
                            "tampered": bool(tampered),
                            "is_stream": bool(is_stream),
                            "weight_snapshots": weight_snaps,
                            "pure_extra_by_snap": pure_extra_by_snap,
                            "accessed_snaps": accessed_snaps,
                            "inner_read_snaps": inner_read_snaps,
                            "bulk_top_accessed": bulk_top_accessed,
                            "unparsed_containers": unparsed_containers,
                            "raw_tensor_keys": raw_tensor_keys,
                            "rejected_top_level": rejected_top_level,
                            "top_type": type(res).__name__,
                            "checkpoint_container": ckpt_container,      # 기록만 (설정 칸 sha256) — 증거 checkpoint_container
                            "jd_meta_by_snap": jd_meta_by_snap,          # _match_weights_binding 의 Jd 값 규칙이 읽는다
                            "container_reject": container_reject,        # 아래 충돌 '체크포인트 겉포장 거부 — …'
                        })
                        return ret_res
                    return _wrap
                setattr(mod, attr, _make_wrap(orig_fn, bucket, kw_keys, attr))
                patched.append((mod, attr, orig_fn))
        _io.open = _make_open_wrap(_orig_io_open)
        _builtins.open = _make_open_wrap(_orig_bi_open)
        try:
            pu = pretrained_mlip.get_predict_unit("uma-s-1p1", device=device, inference_settings="default")
        finally:
            _io.open = _orig_io_open
            _builtins.open = _orig_bi_open
            for mod, attr, orig_fn in reversed(patched):
                setattr(mod, attr, orig_fn)
        base = FAIRChemCalculator(pu, task_name="omat")
        _, _base_pred = _lookup_attr_strict(base, "predictor")
        _, _base_unit = _lookup_attr_strict(base, "predict_unit")
        attr_roots = (base, _base_pred, _base_unit, pu)
        attr_paths, attr_bad = [], []
        for obj in attr_roots:
            if obj is None:
                continue
            for attr in ("checkpoint_path", "ckpt_path", "model_path", "_checkpoint_path"):
                st_p, v = _lookup_attr_strict(obj, attr)
                if st_p != "ok":
                    continue
                if isinstance(v, (str, os.PathLike)) and str(v):
                    sv = os.fspath(v)
                    rp = os.path.realpath(sv)
                    if os.path.isfile(rp):
                        if rp not in attr_paths:
                            attr_paths.append(rp)
                    elif os.sep in sv or (os.altsep and os.altsep in sv) or _is_ckpt_name(sv):
                        if sv not in attr_bad:
                            attr_bad.append(sv)
        unit_paths = list(dict.fromkeys(r["path"] for r in load_unit_ok if r.get("path")))
        torch_paths = list(dict.fromkeys(r["path"] for r in torch_load_ok if r.get("path")))
        aux_by_rel = {}                       # torch.load 로 소비된 보조 파일만 (고정 sha 대조 대상) — 아래 원시 열기 제외의 근거
        for r in aux_loads:
            a_ = aux_by_rel.setdefault(r["relpath"], {"shas": set(), "count": 0, "tampered": False})
            a_["shas"].add(r["consumed_sha256"])
            a_["count"] += 1
            a_["tampered"] = a_["tampered"] or r["tampered"]
        # GL B-P1-1: 허용 목록 이름이라도 torch.load 로 소비 · 고정값 대조되지 않은 보조 .pt 를 open() 으로만 읽으면 원시 열기 거부 그대로
        io_read_paths = list(dict.fromkeys(r["path"] for r in io_ckpt_reads if _pkg_relpath(r["path"], _pkg_root) not in aux_by_rel))
        torch_weight_ok = [
            r for r in torch_load_ok
            if r.get("weight_snapshots") and not r.get("tampered") and r.get("path") and _is_hex_sha(r.get("consumed_sha256"))
        ]
        verified_paths = list(dict.fromkeys(r["path"] for r in torch_weight_ok))
        all_proven = list(dict.fromkeys(verified_paths + unit_paths + torch_paths + attr_paths))
        conflicts = []
        fc_ver = getattr(fc, "__version__", None)
        if fc_ver != _UMA_PROVEN_FAIRCHEM_VERSION:     # D-2026-12-16 ①: 보조 고정 sha · 겉포장 클래스 · Jd 규칙은 이 판에서만 입증
            conflicts.append(f"fairchem-core 판 {_safe_ident(fc_ver)} ≠ {_UMA_PROVEN_FAIRCHEM_VERSION} — 보조 파일 고정 sha256 · "
                             f"MLIPInferenceCheckpoint 겉포장 · Jd 값 규칙은 이 판에서만 입증됨 (거부)")
        for r in torch_load_ok:
            if r.get("container_reject"):
                msg_ = "체크포인트 겉포장 거부 — " + r["container_reject"]
                if msg_ not in conflicts:
                    conflicts.append(msg_)
        if failed_loads:
            conflicts.append(f"체크포인트 로드 실패 이력 {len(failed_loads)} 건 존재 (부분 실패 · 캐시/폴백 거부 · {_names([r.get('path') for r in failed_loads])})")
        if any(r.get("tampered") for r in load_unit_ok + torch_load_ok):
            conflicts.append("모델 로딩 중 체크포인트 파일 내용이 바뀌었거나 열린 핸들과 경로가 불일치")
        if any(r.get("path") is None for r in load_unit_ok + torch_load_ok):
            conflicts.append("디스크 경로가 없는 스트림에서 체크포인트가 로드됨")
        if attr_bad:
            conflicts.append(f"계산기 속성이 실존하지 않는 체크포인트 경로를 가리킴 ({attr_bad[0]})")
        if len(unit_paths) > 1:
            conflicts.append(f"load_predict_unit 이 여러 파일 ({len(unit_paths)} 개) 을 읽음")
        if len(torch_paths) > 1:
            conflicts.append(f"torch.load 가 여러 파일 ({len(torch_paths)} 개) 을 성공 로드함 ({_names(torch_paths)})")
        if len(torch_weight_ok) == 0:
            if torch_load_ok:
                if not any(r.get("container_reject") for r in torch_load_ok):   # 겉포장 거부는 위에 까닭을 따로 적었다 (그것도 충돌이다)
                    top_types = ", ".join(sorted({str(r.get("top_type")) for r in torch_load_ok}))
                    conflicts.append("torch.load 가 모델 가중치 구조(state_dict/model_state_dict/ema_state_dict/model)를 역직렬화하지 못함 (보조 설정/원시 바이트 거부 · 최상위 형 " + top_types + ")")
            elif load_unit_ok:
                conflicts.append("load_predict_unit 호출 중 실제 torch.load 가중치 역직렬화가 0건 (인프로세스 캐시/미검증 재사용 거부)")
            else:
                conflicts.append("성공한 torch.load 가중치 역직렬화 0건 (경로 속성 단독 · 원시 읽기 거부)")
        if len(all_proven) > 1:
            conflicts.append(f"실제 읽은 체크포인트 파일과 계산기/로더 경로 속성이 서로 충돌함 ({len(all_proven)} 개)")
        in_pkg = [p for p in all_proven if _pkg_relpath(p, _pkg_root) is not None]
        if in_pkg:
            conflicts.append(f"체크포인트로 읽힌 파일이 fairchem 패키지 폴더 안에 있음 ({_names(in_pkg)}) — 보조 예외는 허용 목록 상대 경로뿐")
        for r in io_ckpt_reads:               # open() 으로 읽힌 바이트도 같은 sha 여야 한다 (읽기 시점 ≠ 소비 바이트 거부)
            rel_ = _pkg_relpath(r["path"], _pkg_root)
            if rel_ in aux_by_rel:
                aux_by_rel[rel_]["shas"].add(r["sha256"])
        aux_package_loads = []
        aux_written = sorted({r_ for r_ in (_pkg_relpath(p_, _pkg_root) for p_ in io_writes) if r_ in _UMA_AUX_PKG_RELPATHS})
        for rel_ in aux_written:              # agy B-P2-1 (R11): 추적 구간 (get_predict_unit) 안에서 보조 파일을 쓰기로 열면 거부 (로드 전 · 뒤 모두)
            conflicts.append(f"fairchem 패키지 보조 파일 {rel_} 이 모델 로딩 중 쓰기로 열림 (거부)")
        for rel_, a_ in aux_by_rel.items():
            one = next(iter(a_["shas"])) if len(a_["shas"]) == 1 else None
            pin_ = _UMA_AUX_PKG_SHA256.get(rel_)
            if a_["tampered"]:
                conflicts.append(f"fairchem 패키지 보조 파일 {rel_} 이 로딩 중 바뀌었거나 열린 핸들과 경로가 불일치")
            elif not _is_hex_sha(one):
                conflicts.append(f"fairchem 패키지 보조 파일 {rel_} 을 읽을 때마다 바이트 sha256 이 다름 ({len(a_['shas'])} 가지)")
            elif one != pin_:                 # D-2026-12-16 ①: 2.21.0 바이트로 고정
                conflicts.append(f"fairchem 패키지 보조 파일 {rel_} sha256 {one[:16]}… ≠ {_UMA_PROVEN_FAIRCHEM_VERSION} 고정값 {str(pin_)[:16]}… (거부)")
            else:                             # agy B-P2-1 (R11): 반환 시점 디스크 바이트 다시 해시 (os 수준 덮어쓰기 · open() 추적 밖 쓰기도) — 그 뒤 덮어쓰기는 못 본다
                ap_ = os.path.join(_pkg_root, *rel_.split("/"))
                now_ = _sha_direct(ap_) if os.path.isfile(ap_) else None
                if now_ != one:
                    conflicts.append(f"fairchem 패키지 보조 파일 {rel_} 의 반환 시점 디스크 바이트 sha256 이 소비 바이트와 다름 (거부)")
            aux_package_loads.append({"relpath": rel_, "sha256": one if (_is_hex_sha(one) and not a_["tampered"]) else None, "count": a_["count"]})
        merged_snaps = {}
        merged_pure_extra = {}
        merged_accessed = set()
        merged_inner_reads = set()
        merged_bulk_top = False
        merged_unparsed = set()
        merged_raw_keys = set()
        merged_rejected_top = False
        merged_jd_meta = {}
        mlip_containers = []
        snap_conflict = False
        for r in torch_load_ok:
            if r.get("accessed_snaps"):
                merged_accessed.update(r["accessed_snaps"])
            if r.get("inner_read_snaps"):
                merged_inner_reads.update(r["inner_read_snaps"])
            if r.get("bulk_top_accessed") and r["bulk_top_accessed"][0]:
                merged_bulk_top = True
            if r.get("unparsed_containers"):
                merged_unparsed.update(r["unparsed_containers"])
            if r.get("raw_tensor_keys"):
                merged_raw_keys.update(r["raw_tensor_keys"])
            if r.get("rejected_top_level"):
                merged_rejected_top = True
        frozen_accessed = frozenset(merged_accessed)
        frozen_inner_reads = frozenset(merged_inner_reads)
        for r in torch_weight_ok:
            for sk, smap in r["weight_snapshots"].items():
                if sk in merged_snaps and merged_snaps[sk] != smap:
                    snap_conflict = True
                else:
                    merged_snaps[sk] = smap
            for sk, pemap in (r.get("pure_extra_by_snap") or {}).items():
                if sk in merged_pure_extra and merged_pure_extra[sk] != pemap:
                    snap_conflict = True
                else:
                    merged_pure_extra[sk] = pemap
            for sk, jdmap in (r.get("jd_meta_by_snap") or {}).items():
                if sk in merged_jd_meta and merged_jd_meta[sk] != jdmap:
                    snap_conflict = True
                else:
                    merged_jd_meta[sk] = jdmap
            if r.get("checkpoint_container") is not None and r["checkpoint_container"] not in mlip_containers:
                mlip_containers.append(r["checkpoint_container"])
        if snap_conflict:
            conflicts.append("같은 체크포인트 로드의 여러 torch.load 가중치 스냅샷이 서로 모순됨")
        if len(mlip_containers) > 1:
            conflicts.append(f"같은 체크포인트 로드의 MLIPInferenceCheckpoint 설정 칸 지문이 서로 다름 ({len(mlip_containers)} 가지)")
        active_info = _extract_active_model_weights(base, torch)
        weight_proof = _match_weights_binding(
            merged_snaps,
            active_info,
            accessed_snaps=frozen_accessed,
            inner_read_snaps=frozen_inner_reads,
            bulk_top_accessed=merged_bulk_top,
            extra_ckpt_norm_keys=merged_raw_keys,
            unparsed_containers=merged_unparsed,
            rejected_container_structure=merged_rejected_top,
            tracking_active=True,
            ckpt_pure_extra=merged_pure_extra,
            ckpt_jd_meta=merged_jd_meta if mlip_containers else None,   # Jd 값 규칙은 MLIPInferenceCheckpoint 에서만
        )
        if active_info is None:
            conflicts.append("활성 계산기(calc.predictor/predict_unit)에서 단일 활성 모델 파라미터를 추출할 수 없다")
        elif torch_weight_ok and not weight_proof["weights_match"]:
            if weight_proof.get("unparsed_accessed"):
                conflicts.append("체크포인트에 검증 불가/비허용 가중치 컨테이너가 존재하여 봉인을 거부 (다른 사전 폴백 금지)")
            elif weight_proof.get("ambiguous_source"):
                conflicts.append("체크포인트에 서로 다른 여러 가중치 사전이 있고 로더가 적용한 출처를 확정할 수 없음 (모호한 출처 거부)")
            else:
                for e_ in weight_proof.get("jd_value_rule_failures") or []:
                    conflicts.append(f"Jd 값 규칙: {e_['key']} 이 둘 중 낮은 정밀도 ({e_['compared_dtype']}) 로 맞춰도 값이 다름 "
                                     f"(체크포인트 {e_['checkpoint_dtype']} · 활성 {e_['live_dtype']}) — 거부")
                conflicts.append("체크포인트 역직렬화 가중치 지문과 활성 계산기(calc.predictor/predict_unit) 실시간 파라미터 지문이 불일치 (폐기/복사/교체 거부)")
        disk_sha = None
        verified_kind = ("load_predict_unit+torch_load" if (torch_weight_ok and load_unit_ok) else ("torch_load" if torch_weight_ok else None))
        if len(verified_paths) == 1 and len(all_proven) == 1:
            c0 = verified_paths[0]
            if any(p != c0 for p in io_read_paths):
                conflicts.append("모델 로딩 중 다른 체크포인트 확장자 파일이 함께 열림")
            if c0 in io_writes or c0 in io_ckpt_writes:
                conflicts.append("모델 로딩 중 체크포인트 파일이 덮어씌워짐")
            if not os.path.isfile(c0):
                conflicts.append("로드한 체크포인트 파일이 반환 시점에 존재하지 않음")
            else:
                disk_sha = _sha_direct(c0)
                if any(r["consumed_sha256"] != disk_sha for r in torch_weight_ok):
                    conflicts.append("소비한 체크포인트 바이트 SHA-256 이 반환 시점 디스크 파일과 불일치")
                if any(r.get("sha256_before") != disk_sha or r.get("sha256_after") != disk_sha for r in load_unit_ok + torch_load_ok):
                    conflicts.append("실제 읽은 체크포인트 바이트 SHA-256 이 반환 시점 디스크 파일과 불일치")
                if any(r["path"] == c0 and r["sha256"] != disk_sha for r in io_ckpt_reads + io_bin_reads):
                    conflicts.append("체크포인트 파일이 읽기 시점과 반환 시점 사이에 바뀜")
        ok_proven = (
            not conflicts
            and len(verified_paths) == 1
            and len(all_proven) == 1
            and disk_sha is not None
            and weight_proof["weights_match"] is True
            and weight_proof["weight_param_count"] >= 1
            and weight_proof["checkpoint_weight_key_count"] == weight_proof["weight_param_count"]
            and weight_proof["missing_checkpoint_key_count"] == 0
        )
        if ok_proven:
            _record_active_binding(
                base, active_info, weight_proof["snap_name"],
                weight_proof["weight_transform"], weight_proof["active_model_weights_sha256"],
                jd_value_rule=weight_proof.get("jd_value_rule") or [],
                expected_specs=weight_proof.get("_matched_specs"),
            )
        proven = [verified_paths[0]] if ok_proven else []
        info.update({"fairchem.core": getattr(fc, "__version__", "?"), "torch": torch.__version__, "cuda": torch.version.cuda,
                     "model": "uma-s-1p1", "task": "omat", "inference_settings": "default",
                     "loaded_checkpoint_paths": proven if proven else all_proven,
                     "loaded_checkpoint_path": proven[0] if len(proven) == 1 else None,
                     "loaded_checkpoint_sha256": disk_sha if len(proven) == 1 else None,
                     "loaded_checkpoint_conflicts": conflicts,
                     "loaded_checkpoint_evidence": {"load_unit": unit_paths, "torch_load": torch_paths, "attr": attr_paths,
                                                    "io_ckpt_reads": io_read_paths, "failed_loads": len(failed_loads),
                                                    "aux_package_loads": aux_package_loads,
                                                    "successful_loads": len(torch_weight_ok) if ok_proven else 0,
                                                    "verified_load_kind": verified_kind if ok_proven else None,
                                                    "verified_read_sha256": disk_sha if ok_proven else None,
                                                    "checkpoint_weights_sha256": weight_proof["checkpoint_weights_sha256"] if ok_proven else None,
                                                    "active_model_weights_sha256": weight_proof["active_model_weights_sha256"] if ok_proven else None,
                                                    "weights_match": True if ok_proven else False,
                                                    "weight_param_count": weight_proof["weight_param_count"] if ok_proven else 0,
                                                    "checkpoint_weight_key_count": weight_proof["checkpoint_weight_key_count"] if ok_proven else 0,
                                                    "missing_checkpoint_key_count": weight_proof["missing_checkpoint_key_count"],
                                                    "extra_live_buffer_keys": list(weight_proof["extra_live_buffer_keys"]) if ok_proven else [],
                                                    "weight_transform": weight_proof["weight_transform"] if ok_proven else None,
                                                    # 기록 전용 (판정이 안 읽는다): 겉포장 형 · 설정 칸 결정적 sha256.
                                                    "checkpoint_container": copy.deepcopy(mlip_containers[0]) if (ok_proven and len(mlip_containers) == 1) else None,
                                                    # validate_weight_transform_evidence · verify_calc_active_weights 가 읽는다 (Jd 값 규칙).
                                                    "jd_value_rule": copy.deepcopy(list(weight_proof.get("jd_value_rule") or [])) if ok_proven else []}})
        if len(proven) == 1:
            c0 = proven[0]
            info["checkpoint"] = [{"path": c0, "sha256": disk_sha, "MB": round(os.path.getsize(c0) / 2 ** 20), "source": "loaded_calc"}]
        else:
            ck = sorted(glob.glob(os.path.expanduser("~/.cache/fairchem/models--facebook--UMA/**/uma-s-1p1.pt"), recursive=True)
                        + glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--facebook--UMA/**/uma-s-1p1.pt"), recursive=True))
            info["checkpoint"] = [{"path": os.path.realpath(c), "sha256": _sha(c), "MB": round(os.path.getsize(c) / 2 ** 20)} for c in ck] or "⚠ 체크포인트 파일을 못 찾았다 — 결박 불가"
    else:
        raise SlabError(f"모르는 계산기 {kind}")
    if d3_kind == "none":
        info["d3"] = "없음 (시험용) — UMA 본 실행에서는 허용되지 않는다"
        return base, info
    d3 = None
    tried = []
    for k in ((["dftd3", "torch_dftd", "dftd3_cli"]) if d3_kind == "auto" else [d3_kind]):
        try:
            if k == "dftd3":
                import dftd3
                from dftd3.ase import DFTD3
                d3 = DFTD3(method="PBE", damping="d3bj"); info["d3"] = {"impl": "simple-dftd3 (python)", "version": getattr(dftd3, "__version__", "?"), "method": "PBE", "damping": "d3bj (2체)"}
            elif k == "torch_dftd":
                import torch, torch_dftd
                from torch_dftd.torch_dftd3_calc import TorchDFTD3Calculator
                d3 = TorchDFTD3Calculator(xc="pbe", damping="bj", abc=False, device=device if torch.cuda.is_available() and device == "cuda" else "cpu", dtype=torch.float64)
                info["d3"] = {"impl": "torch-dftd", "version": getattr(torch_dftd, "__version__", "?"), "xc": "pbe", "damping": "bj", "abc": False}
            elif k == "dftd3_cli":
                from ase.calculators.dftd3 import DFTD3 as DFTD3CLI
                d3 = DFTD3CLI(xc="pbe", damping="bj", abc=False); info["d3"] = {"impl": "dftd3 CLI (ase.calculators.dftd3)", "xc": "pbe", "damping": "bj", "abc": False}
            break
        except Exception as e:  # noqa: BLE001
            tried.append(f"{k}: {type(e).__name__}: {e}")
            d3 = None
    if d3 is None:
        raise SlabError("D3 구현을 못 찾았다 — " + " / ".join(tried) + " — UMA 본 실행에는 D3(BJ 2체)가 필수다 (카드 결박)")
    info["d3"]["params_expected"] = D3_PARAMS
    from ase.calculators.mixing import SumCalculator
    return SumCalculator([base, d3]), info


def relax(model_dir, out, calc_kind="uma", device="cuda", d3_kind="auto", fmax=0.02, steps=3000, optimizer="fire", preflight_only=False,
          vram_cap_mib=None, gpu_kill_total_mib=None, gpu_start_max_mib=None, gpu_wait_s=3600, mem_probe=False):
    from ase.constraints import FixAtoms, FixedLine
    from ase.io import write
    import ase
    init, meta, sub_el, ads_el, fixed, lateral, init_sha = load_model(model_dir)
    pre = preflight(init, sub_el, ads_el, fixed, lateral)
    os.makedirs(out, exist_ok=True)
    rec = {"model_dir": os.path.abspath(model_dir), "model": meta.get("model"), "registry": meta.get("registry"), "term": meta.get("term"),
           "init_sha256": init_sha, "n_atoms": len(init), "fixed_n": len(fixed), "lateral_n": len(lateral), "preflight": {"flags": pre["flags"], "mask_matches_policy": pre["mask_matches_policy"]},
           "ase": ase.__version__, "fmax_target_eV_A": fmax, "max_steps": steps, "optimizer": optimizer, "cell_fixed": True}
    if preflight_only:
        rec["preflight_only"] = True
        json.dump(rec, open(os.path.join(out, "preflight.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
        return rec, 0
    if calc_kind == "uma" and d3_kind == "none":
        raise SlabError("UMA 본 실행에서 --d3 none 은 허용되지 않는다 (카드 결박: PBE+D3 대조는 UMA+D3)")
    atoms = init.copy()
    # ⛔ 2026-09-25 gabia 실측: fairchem UMA 계산기는 축마다 다른 pbc(T,T,F) 를 거부한다 (MixedPBCError).
    #   계산기에 넘기는 동안만 **3축 주기**로 둔다 — 끝점 규칙으로 z 영상 간격이 ≥ 8 Å(빌더 기본 9 Å) 라 UMA 컷오프(6 Å)를 넘고,
    #   QE 참조도 3축 주기라 D3 의 z-영상 합도 그쪽과 같은 관례다. 저장·구조 검사는 슬랩 관례(T,T,F) 그대로.
    atoms.set_pbc((True, True, True))
    cons = [FixAtoms(indices=list(fixed))]
    if lateral:
        cons.append(FixedLine(indices=list(lateral), direction=[0, 0, 1]))
    atoms.set_constraint(cons)
    guard = {"vram_cap_MiB": vram_cap_mib, "gpu_kill_total_MiB": gpu_kill_total_mib, "gpu_start_max_MiB": gpu_start_max_mib}
    if gpu_start_max_mib is not None:
        g = gpu_start_gate(gpu_start_max_mib, gpu_wait_s)
        guard["start_gate"] = g
        if not g["ok"]:
            rec["gpu_guard"] = guard
            json.dump(rec, open(os.path.join(out, "gate_refused.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
            print(f"⛔ 시작 문턱: {g['reason']}", flush=True)
            return rec, 4
    if gpu_kill_total_mib is not None:
        start_gpu_watchdog(gpu_kill_total_mib, out)
        guard["watchdog"] = f"on (합계 > {gpu_kill_total_mib} MiB 면 이 프로세스만 종료 3)"
    rec["gpu_guard"] = guard
    calc, cinfo = make_calc(calc_kind, device, d3_kind, vram_cap_mib)
    atoms.calc = calc
    rec["calculator"] = cinfo
    t0 = time.time()
    if mem_probe:
        atoms.get_forces()
        rec["mem_probe"] = {"peak": _peak_mem(), "gpu_total_after_MiB": _gpu_total_mib(), "n_atoms": len(atoms), "wall_s": round(time.time() - t0, 1),
                            "⛔": "힘 한 번 — 이완·에너지 기록 없음 (메모리만 잰다)"}
        json.dump(rec, open(os.path.join(out, "mem_probe.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
        return rec, 0
    e0 = float(atoms.get_potential_energy())
    Opt = {"fire": __import__("ase.optimize", fromlist=["FIRE"]).FIRE, "bfgs": __import__("ase.optimize", fromlist=["BFGS"]).BFGS}[optimizer]
    opt = Opt(atoms, logfile=os.path.join(out, "opt.log"), trajectory=os.path.join(out, "opt.traj"))
    converged = bool(opt.run(fmax=fmax, steps=steps))
    f = atoms.get_forces()
    free = np.ones(len(atoms), bool); free[list(fixed)] = False
    fz = f.copy()
    if lateral:
        fz[list(lateral), :2] = 0.0                      # 측방 제약 원자는 z 성분만 자유
    fmax_free = float(np.linalg.norm(fz[free], axis=1).max()) if free.any() else 0.0
    e1 = float(atoms.get_potential_energy())
    wall = time.time() - t0
    atoms.set_constraint()                               # 저장은 제약 없이 (좌표만)
    atoms.calc = None
    atoms.set_pbc((True, True, False))                   # 저장은 슬랩 관례로
    rp = os.path.join(out, "relaxed.extxyz")
    write(rp, atoms)
    chk = S.interface_check(init, atoms, ads_elements=ads_el, substrate_elements=sub_el, fixed_idx=fixed, lateral_fixed_idx=lateral)
    json.dump(chk, open(os.path.join(out, "interface_check.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    rec["peak_mem"] = _peak_mem()
    rec.update({"calculator_pbc": [True, True, True], "calculator_pbc_why": "UMA 는 균일 pbc 만 받는다 · z 영상 간격 ≥ 8 Å > UMA 컷오프 6 Å · QE 와 같은 3축 관례",
                "steps_taken": int(opt.get_number_of_steps()), "converged_fmax": converged, "fmax_free_final_eV_A": round(fmax_free, 5), "wall_s": round(wall, 1),
                "relaxed_sha256": _sha(rp), "disp_max_A": chk["disp_max_A"], "disp_rms_A": chk["disp_rms_A"], "interface_check_flags": chk["flags"],
                "energies_raw_log_only": {"E_init_eV": e0, "E_final_eV": e1, "⛔": "원출력 기록용 — 결과표·W·후보 선택·게이트 조정에 쓰지 않는다 (카드 v5 S3 전 예외 규칙)"}})
    json.dump(rec, open(os.path.join(out, "relax_meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    return rec, (0 if (converged and not chk["flags"]) else 2)


EV_A2_TO_J_M2 = 16.02176634          # eV/Å² → J/m²
D3BJ_PBE_SDFTD3 = {"s6": 1.0, "s8": 0.7875, "a1": 0.4289, "a2": 4.4407, "alp": 14.0}   # cc_graphite.D3BJ_PBE 와 같다 (ATM 열)
HARTREE_EV, BOHR_A = 27.211386245988, 0.529177210903
G3_TOL_J_M2 = 0.01                   # SE 쌍 카드 4 G3 (10 → 12 Å)


def _atm_delta(b, f):
    """같은 기하에서 E_D3(s9=1) − E_D3(s9=0) 의 끝점 차 (eV) — WAD-CC atm_column 과 같은 방법 · 없으면 None."""
    try:
        from dftd3.interface import DispersionModel, RationalDampingParam
    except ImportError:
        return None

    def e_d3(at, s9):
        mdl = DispersionModel(at.get_atomic_numbers(), at.get_positions() / BOHR_A, at.cell.array / BOHR_A, periodic=np.array([True, True, True]))
        return mdl.get_dispersion(RationalDampingParam(s9=s9, **D3BJ_PBE_SDFTD3), grad=False)["energy"] * HARTREE_EV
    return (e_d3(f, 1.0) - e_d3(f, 0.0)) - (e_d3(b, 1.0) - e_d3(b, 0.0))


def w_endpoints(model_dir, relax_dir, gaps=(10.0, 12.0), calc_kind="uma", device="cuda", d3_kind="auto", vram_cap_mib=None,
                gpu_kill_total_mib=None, gpu_start_max_mib=None, gpu_wait_s=3600, out_dir=None):
    """SE 쌍 카드 §2: 이완된 결합 기하 → make_endpoints(gap) 로 bound′·far → E = E_UMA + E_D3(2체) → W = ΔE/A (J/m²) · ATM 열 · G3.

    ① 모델 폴더의 meta·bound sha (load_model) ② relax_meta 의 init_sha256 = 이 모델 · relaxed_sha256 = 파일 (다른 모델의 이완본·손댄 좌표 거부)
    ③ 끝점은 **이완본에서** 새로 만든다 (빌더의 초기 far 를 쓰지 않는다) ④ 계산기 pbc 3축 (이완과 같은 관례).
    ⛔ 못 하는 것: DFT 가 아니다 · registry 평균·헤드라인은 --collect · 라벨 문장은 결과 기록 몫 · 이완이 미수렴이면 값을 내되 '미수렴' 을 같이 적는다 (G1 판정은 기록에서).
    """
    from ase.io import read
    init, meta, sub_el, ads_el, fixed, lateral, init_sha = load_model(model_dir)
    rp = os.path.join(relax_dir, "relaxed.extxyz"); mp = os.path.join(relax_dir, "relax_meta.json")
    if not (os.path.isfile(rp) and os.path.isfile(mp)):
        raise SlabError(f"이완 산출물이 없다 — {relax_dir} (relaxed.extxyz · relax_meta.json)")
    rm = json.load(open(mp, encoding="utf-8"))
    if rm.get("init_sha256") != init_sha:
        raise SlabError(f"relax_meta 의 init_sha256 가 이 모델과 다르다 — 다른 모델의 이완본? ({str(rm.get('init_sha256'))[:16]} ≠ {init_sha[:16]})")
    if rm.get("relaxed_sha256") != _sha(rp):
        raise SlabError("relaxed.extxyz sha256 가 relax_meta 와 다르다 (손댄 좌표?)")
    if calc_kind == "uma" and d3_kind == "none":
        raise SlabError("UMA 본 계산에서 --d3 none 은 허용되지 않는다 (카드: UMA+D3)")
    relaxed = read(rp); relaxed.set_pbc((True, True, False))
    is_ads = np.array([s in ads_el for s in relaxed.get_chemical_symbols()])
    out_dir = out_dir or relax_dir
    guard = {"vram_cap_MiB": vram_cap_mib, "gpu_kill_total_MiB": gpu_kill_total_mib, "gpu_start_max_MiB": gpu_start_max_mib}
    if gpu_start_max_mib is not None:
        g = gpu_start_gate(gpu_start_max_mib, gpu_wait_s); guard["start_gate"] = g
        if not g["ok"]:
            raise SlabError(f"시작 문턱: {g['reason']}")
    if gpu_kill_total_mib is not None:
        start_gpu_watchdog(gpu_kill_total_mib, out_dir); guard["watchdog"] = "on"
    calc, cinfo = make_calc(calc_kind, device, d3_kind, vram_cap_mib)
    A = float(np.linalg.norm(np.cross(relaxed.cell.array[0], relaxed.cell.array[1])))
    rows = {}
    for gap in gaps:
        b, f, em = __import__("build_aprime_interfaces").make_endpoints(relaxed, is_ads, float(gap))
        e = {}
        for k, at in (("bound", b), ("far", f)):
            x = at.copy(); x.set_pbc((True, True, True)); x.calc = calc
            e[k] = float(x.get_potential_energy())
        datm = _atm_delta(b.copy(), f.copy())
        rows[f"{float(gap):g}"] = {"E_bound_eV": e["bound"], "E_far_eV": e["far"], "W_2body_J_m2": (e["far"] - e["bound"]) / A * EV_A2_TO_J_M2,
                                  "dW_ATM_J_m2": None if datm is None else datm / A * EV_A2_TO_J_M2,
                                  "ATM_status": "simple-dftd3 · E(s9=1) − E(s9=0) · 3D 주기" if datm is not None else "simple-dftd3 python 없음 — ATM 미계산 (0 아님)",
                                  "endpoint": em}
    keys = list(rows)
    g3 = None
    if len(keys) >= 2:
        dW = abs(rows[keys[-1]]["W_2body_J_m2"] - rows[keys[0]]["W_2body_J_m2"])
        g3 = {"from_to_A": [keys[0], keys[-1]], "abs_dW_J_m2": dW, "tol_J_m2": G3_TOL_J_M2, "status": "PASS" if dW <= G3_TOL_J_M2 else "FAIL",
              "⚠": "카드 G3 판정 대상 = P1·P2 의 S 바깥 A — 나머지는 정보"}
    rec = {"schema": "wad_uma_w/v1", "model": meta.get("model"), "term": meta.get("term"), "registry": meta.get("registry"), "model_dir": os.path.abspath(model_dir),
           "relax_dir": os.path.abspath(relax_dir), "init_sha256": init_sha, "relaxed_sha256": rm.get("relaxed_sha256"), "n_atoms": len(relaxed),
           "n_ads": int(is_ads.sum()), "area_A2": A, "relax": {k: rm.get(k) for k in ("converged_fmax", "steps_taken", "fmax_free_final_eV_A", "interface_check_flags", "disp_max_A")},
           "gaps": rows, "G3": g3, "gpu_guard": guard, "calculator": cinfo,
           "definition": "W_sep = [E(far) − E(bound′)]/A · E = E_UMA(default · omat) + E_D3(BJ 2체) · 끝점 = 이완 결합 기하에서 make_endpoints(gap) · 계면 1 개"}
    return rec


G3_REPS = {"P1": ("s_outer", "A"), "P2": ("s_outer", "A")}      # SE 쌍 카드 §4 G3 판정 대상 (나머지는 정보)


def energies(paths, out=None, calc_kind="uma", device="cuda", vram_cap_mib=None, gpu_kill_total_mib=None, gpu_start_max_mib=None, gpu_wait_s=3600):
    """--energies 본체 → (rec, rc): 구조들의 UMA 단일점 에너지 (D3 없음 · default 모드 · 3축 pbc) · schema uma_energies/v1.
    GPU 공유 안전장치는 이완과 같은 것을 쓴다 (2026-10-15 · V5 G5 단일점을 kgy 에서 Nd DFT·cascade 옆에 돌리려고):
    시작 문턱을 못 열면 **계산 0 · 파일 0 · 종료 4** · 감시는 합계 초과면 이 프로세스만 종료 3 · torch 상한.
    안전장치를 하나도 안 주면 기록은 예전과 같다 (gpu_guard 키 없음)."""
    from ase.io import read
    # ⛔ 키는 고유해야 한다 — 2026-09-26 실측: S2 의 relaxed.extxyz 4 개(폴더만 다름)를 파일명으로 키를 잡아 셋을 덮어썼다.
    #   파일명이 겹치면 "<상위폴더>/<파일명>" 으로, 그래도 겹치면 실행을 거부한다 (조용히 덮어쓰지 않는다).
    bases = [os.path.splitext(os.path.basename(p))[0] for p in paths]
    keys = [b if bases.count(b) == 1 else f"{os.path.basename(os.path.dirname(os.path.abspath(p)))}/{b}" for p, b in zip(paths, bases)]
    if len(set(keys)) != len(keys):
        raise SystemExit(f"⛔ --energies 구조 이름이 겹친다 (상위폴더까지 같음): {keys}")
    guarded = any(x is not None for x in (vram_cap_mib, gpu_kill_total_mib, gpu_start_max_mib))
    guard = {"vram_cap_MiB": vram_cap_mib, "gpu_kill_total_MiB": gpu_kill_total_mib, "gpu_start_max_MiB": gpu_start_max_mib}
    if gpu_start_max_mib is not None:
        g = gpu_start_gate(gpu_start_max_mib, gpu_wait_s)
        guard["start_gate"] = g
        if not g["ok"]:
            print(f"⛔ 시작 문턱: {g['reason']} — 계산하지 않는다 (종료 4 · 파일 안 씀)", flush=True)
            return {"gpu_guard": guard}, 4
    if gpu_kill_total_mib is not None:
        start_gpu_watchdog(gpu_kill_total_mib, os.path.dirname(os.path.abspath(out)) if out else os.getcwd())
        guard["watchdog"] = f"on (합계 > {gpu_kill_total_mib} MiB 면 이 프로세스만 종료 3)"
    calc, info = make_calc(calc_kind, device, "none", vram_cap_mib)
    base = calc.mixer.calcs[0] if hasattr(calc, "mixer") else (calc.calcs[0] if hasattr(calc, "calcs") else calc)
    rows = {}
    for p, key in zip(paths, keys):
        at = read(p); at.set_pbc((True, True, True)); at.calc = base
        rows[key] = {"struct": os.path.abspath(p), "sha256": _sha(p), "n_atoms": len(at), "formula": at.get_chemical_formula(),
                     "E_UMA_eV": float(at.get_potential_energy()), "pbc": [True, True, True]}
    rec = {"schema": "uma_energies/v1", "what": "UMA 단일점 에너지 (D3 없음) — W_UMA 용 · D3 항은 QE 출력에서 (개정 1)", "calculator": {k: v for k, v in info.items() if k != "d3"},
           "energies": rows}
    if guarded:
        rec["gpu_guard"] = {**guard, "peak": _peak_mem(), "gpu_total_after_MiB": _gpu_total_mib()}
    return rec, 0


# ── W_ad Ag–C|Li U 단계 (2026-12-01) — 색인 마스크 이완 · 단일점 · ATM 열 ──
def _progress(out_dir, job_id, step, t0, state):
    rec = {"job": job_id, "step": int(step), "wall_s": round(time.time() - t0, 1), "state": state, "at": time.strftime("%Y-%m-%d %H:%M:%S")}
    fd = None
    fh = None
    tmp = None
    try:
        os.makedirs(out_dir, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix=".progress.json.", suffix=".tmp", dir=out_dir)
        fh = os.fdopen(fd, "w", encoding="utf-8")
        fd = None
        json.dump(rec, fh, ensure_ascii=False)
        fh.flush()
        fh.close()
        fh = None
        os.replace(tmp, os.path.join(out_dir, "progress.json"))
        tmp = None
    except OSError:
        pass
    finally:
        if fh is not None:
            try:
                fh.close()
            except OSError:
                pass
        elif fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass
        if tmp is not None:
            try:
                os.unlink(tmp)
            except OSError:
                pass
    return rec


def relax_masked(atoms, fixed, lateral, calc, out_dir, job_id="", fmax=0.02, steps=3000, optimizer="fire", progress_s=60.0, quiet=False):
    """셀 고정 · FixAtoms(fixed) + FixedLine(lateral · z 방향) · FIRE (또는 BFGS) · fmax · steps — 계산기 pbc 3축 (relax 와 같은 관례).

    파일: relaxed.extxyz (좌표만 · 에너지 없음) · raw_result.json (원자료 — 에너지 · 힘 · 수렴 · 제약 변위 · 판독기만 읽는다) ·
          progress.json (스텝 · 벽시계 · 상태만). 화면: '잡 · 스텝 · 벽시계' 줄만 (progress_s 초마다 · 끝날 때) — 에너지 · 힘 값을 찍지 않는다.
    반환 (raw dict, rc) — rc 0 = 수렴 (fmax_free ≤ fmax · steps 안) · 2 = 미수렴 (파일은 남긴다 · 판독기가 G0 로 센다).
    ⛔ 못 하는 것: 구조 무결성 (PS₄ · 가장자리) 판정 없음 (agc_li 판독기 몫) · 셀을 풀지 않는다 · 최적화 경로를 남기지 않는다 (궤적 없음 · 디스크)."""
    from ase.constraints import FixAtoms, FixedLine
    from ase.io import write
    os.makedirs(out_dir, exist_ok=True)
    init = atoms.copy(); init.set_constraint(); init.calc = None
    x0 = init.get_positions().copy()
    at = atoms.copy(); at.set_pbc((True, True, True))
    fixed = [int(i) for i in fixed]; lateral = [int(i) for i in lateral]
    if set(fixed) & set(lateral):
        raise SlabError("relax_masked: 고정 · 측방 제약 색인이 겹친다")
    if any(i < 0 or i >= len(at) for i in fixed + lateral):
        raise SlabError("relax_masked: 제약 색인 범위 밖")
    cons = []
    if fixed:
        cons.append(FixAtoms(indices=fixed))
    if lateral:
        cons.append(FixedLine(indices=lateral, direction=[0, 0, 1]))
    at.set_constraint(cons)
    at.calc = calc
    t0 = time.time()
    state = {"last": t0, "n": 0}
    Opt = {"fire": __import__("ase.optimize", fromlist=["FIRE"]).FIRE, "bfgs": __import__("ase.optimize", fromlist=["BFGS"]).BFGS}[optimizer]
    opt = Opt(at, logfile=None)

    def obs():
        state["n"] += 1
        if time.time() - state["last"] >= progress_s:
            state["last"] = time.time()
            r = _progress(out_dir, job_id, opt.get_number_of_steps(), t0, "relax")
            if not quiet:
                print(f"[{r['at']}] {job_id} · 스텝 {r['step']} · {r['wall_s']:.0f} s", flush=True)
    opt.attach(obs, interval=1)
    _progress(out_dir, job_id, 0, t0, "relax")
    converged = bool(opt.run(fmax=fmax, steps=steps))
    f = np.asarray(at.get_forces(), dtype=float)
    free = np.ones(len(at), bool); free[fixed] = False
    fz = f.copy()
    if lateral:
        fz[lateral, :2] = 0.0
    fmax_free = float(np.linalg.norm(fz[free], axis=1).max()) if free.any() else 0.0
    e1 = float(at.get_potential_energy())
    wall = time.time() - t0
    nstep = int(opt.get_number_of_steps())
    at.set_constraint(); at.calc = None; at.set_pbc((True, True, False))
    x1 = at.get_positions()
    rp = os.path.join(out_dir, "relaxed.extxyz")
    write(rp, at)
    dfix = float(np.abs(x1[fixed] - x0[fixed]).max()) if fixed else 0.0
    dlat = float(np.linalg.norm(x1[lateral, :2] - x0[lateral, :2], axis=1).max()) if lateral else 0.0
    e_ok = math.isfinite(e1)
    f_ok = bool(f.ndim == 2 and f.shape == (len(at), 3) and np.isfinite(f).all())
    fmax_ok = math.isfinite(fmax_free)
    pos_ok = bool(np.isfinite(x1).all())
    disp_ok = math.isfinite(dfix) and math.isfinite(dlat)
    finite_ok = e_ok and f_ok and fmax_ok and pos_ok and disp_ok
    conv_ok = bool(converged and finite_ok and fmax_free <= fmax + 1e-12)
    raw = {"schema": "wad_agc_li_relax_raw/v1", "job": job_id, "n_atoms": len(at), "fixed_n": len(fixed), "lateral_n": len(lateral),
           "fmax_target_eV_A": fmax, "max_steps": steps, "optimizer": optimizer, "cell_fixed": True, "calculator_pbc": [True, True, True],
           "steps_taken": nstep, "converged_fmax": conv_ok, "nonfinite": not finite_ok,
           "fmax_free_final_eV_A": fmax_free if fmax_ok else None,
           "fixed_disp_max_A": dfix if math.isfinite(dfix) else None,
           "lateral_inplane_disp_max_A": dlat if math.isfinite(dlat) else None, "wall_s": round(wall, 1),
           "relaxed_sha256": _sha(rp), "E_final_eV": e1 if e_ok else None, "forces_final_eV_A": f.tolist() if f_ok else None,
           "⛔": "원자료 — 화면 · 로그 · 노트에 옮기지 않는다 (결과 전 · 판독은 agc_li.py --readout)"}
    with open(os.path.join(out_dir, "raw_result.json"), "w", encoding="utf-8") as fh_:
        json.dump(raw, fh_, ensure_ascii=False, allow_nan=False, default=float)
    r = _progress(out_dir, job_id, nstep, t0, "done")
    if not quiet:
        print(f"[{r['at']}] {job_id} · 끝 · 스텝 {nstep} · {wall:.0f} s · 수렴 {'예' if raw['converged_fmax'] else '아니오'}", flush=True)
    return raw, (0 if raw["converged_fmax"] else 2)


def single_points(structs, calc, out_dir, job_id="", quiet=False):
    """구조 목록 → 단일점 (에너지 · 힘) 원자료 [{E_eV, forces_eV_A}] — 계산기 pbc 3축 · 화면에는 진행 줄만 (값 없음)."""
    t0 = time.time(); rows = []
    for k, s in enumerate(structs):
        x = s.copy(); x.set_constraint(); x.set_pbc((True, True, True)); x.calc = calc
        rows.append({"E_eV": float(x.get_potential_energy()), "forces_eV_A": x.get_forces().tolist()})
        r = _progress(out_dir, job_id, k + 1, t0, "single_points")
        if not quiet and (k + 1 == len(structs) or (k + 1) % 4 == 0):
            print(f"[{r['at']}] {job_id} · 단일점 {k + 1}/{len(structs)} · {r['wall_s']:.0f} s", flush=True)
    return rows


def atm_term(atoms):
    """같은 기하의 E_D3(s9=1) − E_D3(s9=0) (eV · 3D 주기 · WAD-CC atm_column · _atm_delta 와 같은 매개변수) — simple-dftd3 없으면 None (0 아님)."""
    try:
        from dftd3.interface import DispersionModel, RationalDampingParam
    except ImportError:
        return None

    def e_d3(at, s9):
        mdl = DispersionModel(at.get_atomic_numbers(), at.get_positions() / BOHR_A, at.cell.array / BOHR_A, periodic=np.array([True, True, True]))
        return mdl.get_dispersion(RationalDampingParam(s9=s9, **D3BJ_PBE_SDFTD3), grad=False)["energy"] * HARTREE_EV
    return float(e_d3(atoms, 1.0) - e_d3(atoms, 0.0))


def collect(run_dir, fmax_target=0.02, max_steps=3000):
    """SE 쌍 카드 §4·§5 집계 — run_dir/models/<계_종결>/<A|B>/ · relax/<계_종결>/<A|B>/ · w/<계_종결>_<A|B>.json 에서
    무결성 (sha 사슬: bound · meta · relax_meta · W / relaxed · relax_meta · W) · G1 (fmax ≤ 0.02 · 스텝 ≤ 3000) · G2 (깃발 0) ·
    G3 (대표 = P1·P2 S 바깥 A · 10 → 12 Å |ΔW| ≤ 0.01) · registry 합쳐짐 (이완 뒤 접촉층 거리 < 0.2 Å · build_aprime_interfaces.registry_distance) ·
    종결별 헤드라인 (유효 registry 의 평균 · [min, max] · 2체 · ATM 열 따로 · 12 Å 는 정보).
    ⛔ 못 하는 것: 라벨 문장·DEM 문구를 만들지 않는다 (결과 기록 몫) · G5 (V5 VASP 비교) 는 외주가 와야 한다 ·
      INCOMPLETE 를 다른 표본으로 바꾸지 않는다 (세고 뺀다) · 빠진 파일·끊긴 sha 는 건너뛰지 않고 거부한다.
    """
    import build_aprime_interfaces as B
    from ase.io import read
    samples = {}
    for mp in sorted(glob.glob(os.path.join(run_dir, "models", "*", "*", "meta.json"))):
        mdir = os.path.dirname(mp)
        key, reg = os.path.basename(os.path.dirname(mdir)), os.path.basename(mdir)
        meta = json.load(open(mp, encoding="utf-8"))
        kind, term = meta.get("model"), meta.get("term")
        if kind not in G3_REPS or key != f"{kind}_{term}" or reg != meta.get("registry"):
            raise SlabError(f"collect: 폴더 이름과 meta 가 다르다 — {mdir} (model {kind} · term {term} · registry {meta.get('registry')})")
        rdir = os.path.join(run_dir, "relax", key, reg)
        wp = os.path.join(run_dir, "w", f"{key}_{reg}.json")
        paths = {"bound": os.path.join(mdir, "bound.extxyz"), "relaxed": os.path.join(rdir, "relaxed.extxyz"), "relax_meta": os.path.join(rdir, "relax_meta.json"), "w": wp}
        for p in paths.values():
            if not os.path.isfile(p):
                raise SlabError(f"collect: 없다 — {p} (빠진 표본을 조용히 건너뛰지 않는다)")
        rm = json.load(open(paths["relax_meta"], encoding="utf-8"))
        w = json.load(open(wp, encoding="utf-8"))
        s_init, s_rel = _sha(paths["bound"]), _sha(paths["relaxed"])
        if not (s_init == meta["sha256"]["bound"] == rm.get("init_sha256") == w.get("init_sha256")):
            raise SlabError(f"collect: {key}/{reg} 초기 sha 사슬이 끊겼다 (bound · meta · relax_meta · W)")
        if not (s_rel == rm.get("relaxed_sha256") == w.get("relaxed_sha256")):
            raise SlabError(f"collect: {key}/{reg} 이완본 sha 사슬이 끊겼다 (relaxed · relax_meta · W)")
        f = rm.get("fmax_free_final_eV_A")               # 0.0 도 유효하다 — `or` 로 채우지 않는다
        n = rm.get("steps_taken")
        g1 = bool(rm.get("converged_fmax")) and f is not None and f <= fmax_target and n is not None and n <= max_steps
        flags = rm.get("interface_check_flags")
        g2 = flags == []                                   # None (기록 없음) 은 통과가 아니다
        g = w.get("gaps", {})
        if "10" not in g:
            raise SlabError(f"collect: {key}/{reg} W 에 10 Å 끝점이 없다 (헤드라인 간격)")
        g12 = g.get("12", {})
        samples[(kind, term, reg)] = {
            "model": kind, "term": term, "registry": reg, "G1": g1, "G2": g2, "valid": bool(g1 and g2),
            "steps": n, "fmax_final_eV_A": f, "interface_check_flags": flags,
            "W2_10_J_m2": g["10"]["W_2body_J_m2"], "dW_ATM_10_J_m2": g["10"].get("dW_ATM_J_m2"),
            "W2_12_J_m2": g12.get("W_2body_J_m2"), "dW_ATM_12_J_m2": g12.get("dW_ATM_J_m2"),
            "G3_abs_dW_J_m2": (w.get("G3") or {}).get("abs_dW_J_m2"),
            "E_bound_10_eV": g["10"].get("E_bound_eV"), "E_far_10_eV": g["10"].get("E_far_eV"), "area_A2": w.get("area_A2"),
            "n_atoms": w.get("n_atoms"), "n_ads": w.get("n_ads"), "wall_s": rm.get("wall_s"), "peak_mem": rm.get("peak_mem"),
            "sha256": {"bound": s_init, "relaxed": s_rel}, "_paths": paths, "_ads": meta.get("ads_element")}
    if not samples:
        raise SlabError(f"collect: {run_dir}/models 아래에 P1·P2 모델이 없다")
    g3 = {}
    for kind, (t, r) in G3_REPS.items():
        if not any(k[0] == kind for k in samples):
            continue
        s = samples.get((kind, t, r))
        if s is None or not s["valid"] or s["G3_abs_dW_J_m2"] is None:
            g3[kind] = {"sample": f"{kind}_{t}_{r}", "status": "INCOMPLETE", "why": "대표 표본이 없거나 G1·G2 미통과이거나 12 Å 끝점이 없다"}
        else:
            ok = s["G3_abs_dW_J_m2"] <= G3_TOL_J_M2
            g3[kind] = {"sample": f"{kind}_{t}_{r}", "abs_dW_J_m2": s["G3_abs_dW_J_m2"], "tol_J_m2": G3_TOL_J_M2, "status": "PASS" if ok else "FAIL",
                        "label": None if ok else f"끝점 미수렴 (+{s['G3_abs_dW_J_m2']:.3f} J/m² · 10 → 12 Å) — 헤드라인은 10 Å 그대로"}
    reg_out, head = {}, {}
    for kind, term in sorted({(k[0], k[1]) for k in samples}):
        a, b = samples.get((kind, term, "A")), samples.get((kind, term, "B"))
        rd = None
        if a and b:
            rd = B.registry_distance(kind, read(a["_paths"]["bound"]), read(b["_paths"]["bound"]), read(a["_paths"]["relaxed"]), read(b["_paths"]["relaxed"]), a["_ads"])
            reg_out[f"{kind}_{term}"] = rd
        val = [s for s in (a, b) if s and s["valid"]]
        inc = [s["registry"] for s in (a, b) if s and not s["valid"]]
        h = {"n_registry_valid": len(val), "INCOMPLETE": inc, "G3_label": (g3.get(kind) or {}).get("label")}
        if val:
            w10 = [s["W2_10_J_m2"] for s in val]
            atm = [s["dW_ATM_10_J_m2"] for s in val]
            w12 = [s["W2_12_J_m2"] for s in val]
            h.update({"W2_10_mean_J_m2": float(np.mean(w10)), "W2_10_min_max_J_m2": [float(min(w10)), float(max(w10))],
                      "dW_ATM_10_mean_J_m2": None if any(x is None for x in atm) else float(np.mean(atm)),
                      "W2_12_mean_J_m2_info": None if any(x is None for x in w12) else float(np.mean(w12)),
                      "by_registry_W2_10_J_m2": {s["registry"]: s["W2_10_J_m2"] for s in val}})
        merged = bool(rd and rd["merged"] and len(val) == 2)
        h["registry_merged"] = merged
        h["n_registry_distinct"] = 1 if merged else len(val)
        h["note"] = ("합쳐짐 — 이완 뒤 두 registry 가 같은 자리 (카드 §4: 하나로 보고)" if merged else
                     ("registry 하나만 유효 (INCOMPLETE " + ",".join(inc) + ")" if len(val) == 1 else
                      ("유효 표본 없음" if not val else "두 registry 따로 — 평균 · [min, max]")))
        head[f"{kind}_{term}"] = h
    out_s = []
    for k in sorted(samples):
        s = {kk: vv for kk, vv in samples[k].items() if not kk.startswith("_")}
        out_s.append(s)
    return {"schema": "wad_se_pairs_collect/v1", "run_dir": os.path.relpath(os.path.abspath(run_dir), S.REPO) if os.path.abspath(run_dir).startswith(S.REPO + os.sep) else os.path.abspath(run_dir), "n_samples": len(samples),
            "G1_pass": sum(s["G1"] for s in samples.values()), "G2_pass": sum(s["G2"] for s in samples.values()),
            "G3": g3, "registry": reg_out, "headline_by_term": head, "samples": out_s,
            "rules": {"fmax_eV_A": fmax_target, "max_steps": max_steps, "G3_tol_J_m2": G3_TOL_J_M2, "G3_reps": {k: "_".join(v) for k, v in G3_REPS.items()},
                      "merge_tol_A": B.MERGE_TOL_A, "headline": "종결별 · 유효 registry 평균 · [min, max] · 2체 D3 · 10 Å · ATM 열 따로 (카드 §1·§5)"}}


def _selftest():
    import tempfile, subprocess, enum as _enum
    sys.path.insert(0, HERE)
    import build_aprime_interfaces as B
    n_ok = n_bad = 0

    def ck(name, cond, info=""):
        nonlocal n_ok, n_bad
        if cond:
            n_ok += 1
        else:
            n_bad += 1
            print(f"  ✗ {name} {info}")
    with tempfile.TemporaryDirectory() as T:
        # d0 를 2.0 Å 로 눌러 EMT 에서 C 층에 z 힘이 생기게 한다 (3.3 Å 에서는 EMT 힘이 0 에 가까워 스텝이 안 돈다)
        man = B.write_models(os.path.join(T, "V2"), {"top_fcc": B.build_v2(d0=2.0)["top_fcc"]})
        md = os.path.join(T, "V2", "top_fcc")
        rec, rc = relax(md, os.path.join(md, "relax"), calc_kind="emt", d3_kind="none", fmax=0.05, steps=25)
        from ase.io import read
        rel = read(os.path.join(md, "relax", "relaxed.extxyz"))
        x0, x1 = read(os.path.join(md, "bound.extxyz")).get_positions(), rel.get_positions()
        meta = json.load(open(os.path.join(md, "meta.json")))
        fx, lat = meta["fixed_idx"], meta["lateral_fixed_idx"]
        ck("selftest(EMT): 고정 원자 변위 0", np.abs(x1[fx] - x0[fx]).max() < 1e-9, np.abs(x1[fx] - x0[fx]).max())
        ck("selftest(EMT): 측방 제약 원자 면내 변위 0 · z 는 움직임", np.abs(x1[lat][:, :2] - x0[lat][:, :2]).max() < 1e-9 and np.abs(x1[lat][:, 2] - x0[lat][:, 2]).max() > 1e-6, (np.abs(x1[lat][:, :2] - x0[lat][:, :2]).max(), np.abs(x1[lat][:, 2] - x0[lat][:, 2]).max()))
        ck("selftest: 계산기 pbc 는 3축 주기로 기록 · 저장은 (T,T,F)", rec.get("calculator_pbc") == [True, True, True] and list(rel.get_pbc()) == [True, True, False], (rec.get("calculator_pbc"), list(rel.get_pbc())))
        ck("selftest(EMT): 산출 파일 셋 + interface_check 깃발 0 + 기록 필드", all(os.path.isfile(os.path.join(md, "relax", f)) for f in ("relaxed.extxyz", "relax_meta.json", "interface_check.json", "opt.log"))
           and not rec["interface_check_flags"] and rec["steps_taken"] >= 1 and "energies_raw_log_only" in rec and rec["preflight"]["mask_matches_policy"], rec.get("interface_check_flags"))
        # 사전 점검만
        rec2, rc2 = relax(md, os.path.join(md, "pre"), calc_kind="emt", d3_kind="none", preflight_only=True)
        ck("preflight_only: 계산 없이 preflight.json 만", rc2 == 0 and os.path.isfile(os.path.join(md, "pre", "preflight.json")) and not os.path.exists(os.path.join(md, "pre", "relaxed.extxyz")))
        # ⛔ 음성 ① 좌표 손댐 → sha 불일치 → 거부
        bp = os.path.join(md, "bound.extxyz"); s = open(bp).read(); open(bp, "w").write(s.replace("Ag", "Ag", 1) + "\n")
        try:
            relax(md, os.path.join(md, "x"), calc_kind="emt", d3_kind="none", preflight_only=True); bad = False
        except SlabError as e:
            bad = "sha256" in str(e)
        ck("⛔음성: bound.extxyz 를 손대면 sha 불일치로 거부", bad)
        open(bp, "w").write(s)
        # ⛔ 음성 ② meta 의 측방 마스크를 부분집합으로 → 사전 점검 실패
        m2 = json.load(open(os.path.join(md, "meta.json"))); m2["lateral_fixed_idx"] = m2["lateral_fixed_idx"][1:]
        json.dump(m2, open(os.path.join(md, "meta.json"), "w"), default=float)
        try:
            relax(md, os.path.join(md, "y"), calc_kind="emt", d3_kind="none", preflight_only=True); bad = False
        except SlabError as e:
            bad = "사전 점검" in str(e) and "흡착층 전체" in str(e)
        ck("⛔음성: meta 측방 마스크 부분집합 → 사전 점검에서 거부", bad)
        json.dump(meta, open(os.path.join(md, "meta.json"), "w"), default=float)
        # ⛔ 음성 ③ 고정 마스크 빠짐 (meta 에서 fixed_idx 제거)
        m3 = dict(meta); m3.pop("fixed_idx")
        json.dump(m3, open(os.path.join(md, "meta.json"), "w"), default=float)
        try:
            relax(md, os.path.join(md, "z"), calc_kind="emt", d3_kind="none", preflight_only=True); bad = False
        except SlabError as e:
            bad = "fixed_idx" in str(e)
        ck("⛔음성: meta 에 fixed_idx 없음 → 거부", bad)
        json.dump(meta, open(os.path.join(md, "meta.json"), "w"), default=float)
        # ⛔ 음성 ④ UMA 본 실행에 --d3 none 금지 (계산기 만들기 전에 막힌다)
        try:
            relax(md, os.path.join(md, "w"), calc_kind="uma", d3_kind="none"); bad = False
        except SlabError as e:
            bad = "D3" in str(e) or "d3" in str(e)
        ck("⛔음성: UMA + --d3 none → 거부 (카드 결박)", bad)
        # ⛔ 음성 ⑤ CLI 에 turbo 없음
        r = subprocess.run([sys.executable, __file__, "--model_dir", md, "--mode", "turbo"], capture_output=True, text=True)
        ck("⛔음성: CLI --mode turbo → 인자 오류 (default 만)", r.returncode != 0)
        # ── GPU 공유 안전장치 (2026-10-01) — 가짜 nvidia-smi 가 파일의 숫자를 찍는다 ──
        gv = os.path.join(T, "gpuval"); fake = os.path.join(T, "fake-nvidia-smi")
        open(fake, "w").write(f"#!/bin/sh\ncat {gv}\n"); os.chmod(fake, 0o755)
        env0 = {k: os.environ.get(k) for k in ("WAD_NVSMI", "WAD_GUARD_POLL", "WAD_GUARD_SAMPLE")}
        os.environ.update({"WAD_NVSMI": fake, "WAD_GUARD_POLL": "0.1", "WAD_GUARD_SAMPLE": "0.1"})
        try:
            open(gv, "w").write("3000\n")
            rec, rc = relax(md, os.path.join(md, "g1"), calc_kind="emt", d3_kind="none", fmax=0.05, steps=5, gpu_start_max_mib=12000, gpu_wait_s=2)
            ck("시작 문턱: 합계 3000 ≤ 12000 → 바로 시작 (이완 산출물 있음)", rec["gpu_guard"]["start_gate"]["ok"] and os.path.isfile(os.path.join(md, "g1", "relaxed.extxyz")), rec.get("gpu_guard"))
            open(gv, "w").write("43000\n")
            rec, rc = relax(md, os.path.join(md, "g2"), calc_kind="emt", d3_kind="none", fmax=0.05, steps=5, gpu_start_max_mib=12000, gpu_wait_s=1)
            ck("⛔음성 시작 문턱: 합계 43000 > 12000 가 대기 상한 넘게 → 종료 4 · 이완 안 함", rc == 4 and os.path.isfile(os.path.join(md, "g2", "gate_refused.json"))
               and not os.path.exists(os.path.join(md, "g2", "relaxed.extxyz")), (rc, rec.get("gpu_guard")))
            os.environ["WAD_NVSMI"] = os.path.join(T, "없는-nvidia-smi")
            rec, rc = relax(md, os.path.join(md, "g3"), calc_kind="emt", d3_kind="none", fmax=0.05, steps=5, gpu_start_max_mib=12000, gpu_wait_s=1)
            ck("⛔음성 시작 문턱: nvidia-smi 를 못 읽으면 시작하지 않는다 (fail-closed · 종료 4)", rc == 4 and "못 읽었다" in rec["gpu_guard"]["start_gate"]["reason"], rec.get("gpu_guard"))
            os.environ["WAD_NVSMI"] = fake
            open(gv, "w").write("43000\n")
            import threading as _th
            _th.Timer(0.5, lambda: open(gv, "w").write("3000\n")).start()
            rec, rc = relax(md, os.path.join(md, "g4"), calc_kind="emt", d3_kind="none", fmax=0.05, steps=5, gpu_start_max_mib=12000, gpu_wait_s=10)
            ck("시작 문턱: 43000 → 0.5 s 뒤 3000 이면 기다렸다가 시작", rec["gpu_guard"]["start_gate"]["ok"] and rec["gpu_guard"]["start_gate"]["waited_s"] >= 0.3, rec["gpu_guard"]["start_gate"])
            envs = dict(os.environ)
            open(gv, "w").write("47000\n")
            r = subprocess.run([sys.executable, __file__, "--model_dir", md, "--out", os.path.join(md, "g5"), "--calc", "emt", "--d3", "none",
                                "--steps", "200000", "--fmax", "1e-9", "--gpu_kill_total_mib", "45500"], capture_output=True, text=True, env=envs, timeout=120)
            ck("⛔음성 감시: 합계 47000 > 45500 → 이 프로세스만 종료 3 · gpu_guard.json", r.returncode == 3 and os.path.isfile(os.path.join(md, "g5", "gpu_guard.json")), (r.returncode, r.stdout[-200:]))
            open(gv, "w").write("3000\n")
            r = subprocess.run([sys.executable, __file__, "--model_dir", md, "--out", os.path.join(md, "g6"), "--calc", "emt", "--d3", "none",
                                "--steps", "30", "--fmax", "0.05", "--gpu_kill_total_mib", "45500"], capture_output=True, text=True, env=envs, timeout=120)
            ck("감시: 합계 3000 이면 끝까지 돈다 (종료 3 아님 · gpu_guard.json 없음)", r.returncode in (0, 2) and not os.path.exists(os.path.join(md, "g6", "gpu_guard.json")), (r.returncode, r.stdout[-200:]))
            rec, rc = relax(md, os.path.join(md, "g7"), calc_kind="emt", d3_kind="none", mem_probe=True, vram_cap_mib=1800)
            ck("mem_probe: 힘 한 번 · mem_probe.json · 이완 산출물 없음 · EMT 는 상한 '해당 없음'", rc == 0 and os.path.isfile(os.path.join(md, "g7", "mem_probe.json"))
               and not os.path.exists(os.path.join(md, "g7", "relaxed.extxyz")) and rec["calculator"].get("vram_cap") == "해당 없음 (EMT)", rec.get("calculator"))
            # ── --energies 에도 같은 안전장치 (2026-10-15 · V5 G5 단일점을 kgy 에서 Nd DFT·cascade 옆에) ──
            from ase.build import bulk
            from ase.io import write as _w
            e1, e2 = os.path.join(T, "en_a.extxyz"), os.path.join(T, "en_b.extxyz")
            cu = bulk("Cu", "fcc", a=3.6, cubic=True); _w(e1, cu); cu2 = cu.copy(); cu2.positions[0] += 0.05; _w(e2, cu2)
            open(gv, "w").write("3000\n")
            rec, rc = energies([e1, e2], os.path.join(T, "en1.json"), calc_kind="emt", device="cpu", gpu_start_max_mib=12000, gpu_wait_s=2)
            ck("energies 시작 문턱: 합계 3000 ≤ 12000 → 두 구조 에너지 · sha · gpu_guard 기록", rc == 0 and set(rec["energies"]) == {"en_a", "en_b"}
               and all(np.isfinite(v["E_UMA_eV"]) and v["sha256"] == _sha(pp) for v, pp in zip(rec["energies"].values(), (e1, e2))) and rec["gpu_guard"]["start_gate"]["ok"], rec.get("gpu_guard"))
            rec0, rc0 = energies([e1], calc_kind="emt", device="cpu")
            ck("energies 안전장치 없음 → 기록은 예전 그대로 (gpu_guard 키 없음)", rc0 == 0 and "gpu_guard" not in rec0 and rec0["schema"] == "uma_energies/v1")
            open(gv, "w").write("43000\n")
            rec, rc = energies([e1, e2], os.path.join(T, "en2.json"), calc_kind="emt", device="cpu", gpu_start_max_mib=12000, gpu_wait_s=1)
            ck("⛔음성 energies 시작 문턱: 합계 43000 > 12000 가 대기 상한 넘게 → 종료 4 · 에너지 0", rc == 4 and "energies" not in rec, rec.get("gpu_guard"))
            out3 = os.path.join(T, "en3.json")
            r = subprocess.run([sys.executable, __file__, "--energies", e1, e2, "--calc", "emt", "--device", "cpu", "--out", out3,
                                "--gpu_start_max_mib", "12000", "--gpu_wait_s", "1"], capture_output=True, text=True, env=dict(os.environ), timeout=120)
            ck("⛔음성 energies CLI: 문턱 못 열면 종료 4 · --out 파일을 안 쓴다", r.returncode == 4 and not os.path.exists(out3), (r.returncode, r.stdout[-200:]))
            os.environ["WAD_NVSMI"] = os.path.join(T, "없는-nvidia-smi")
            rec, rc = energies([e1], calc_kind="emt", device="cpu", gpu_start_max_mib=12000, gpu_wait_s=1)
            ck("⛔음성 energies: nvidia-smi 를 못 읽으면 시작하지 않는다 (fail-closed · 종료 4)", rc == 4 and "못 읽었다" in rec["gpu_guard"]["start_gate"]["reason"])
            os.environ["WAD_NVSMI"] = fake
            d1, d2 = os.path.join(T, "q1", "a"), os.path.join(T, "q2", "a")
            os.makedirs(d1, exist_ok=True); os.makedirs(d2, exist_ok=True)
            _w(os.path.join(d1, "x.extxyz"), cu); _w(os.path.join(d2, "x.extxyz"), cu2)
            try:
                energies([os.path.join(d1, "x.extxyz"), os.path.join(d2, "x.extxyz")], calc_kind="emt", device="cpu"); bad = False
            except SystemExit as e:
                bad = "겹친다" in str(e)
            ck("⛔음성 energies: 상위폴더까지 같은 이름 둘 → 거부 (조용히 덮어쓰지 않는다)", bad)
        finally:
            for k, v in env0.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        # ── W 단계 (--w_from · SE 쌍 카드 §2) — EMT 로 흐름만 · 음성: 다른 모델의 이완본 · 손댄 이완 좌표 · UMA+d3 none ──
        wr = w_endpoints(md, os.path.join(md, "relax"), gaps=(8.0, 10.0), calc_kind="emt", d3_kind="none")
        ck("W 단계: 끝점 둘 (8·10 Å) · W 유한 · 넓이 > 0 · G3 계산됨 · far 간격 ≥ gap", set(wr["gaps"]) == {"8", "10"} and all(np.isfinite(v["W_2body_J_m2"]) for v in wr["gaps"].values())
           and wr["area_A2"] > 0 and wr["G3"] is not None and wr["gaps"]["10"]["endpoint"]["far_gap_direct_image_A"][0] >= 10 - 1e-6, {k: v["W_2body_J_m2"] for k, v in wr["gaps"].items()})
        ck("W 단계: W = (E_far − E_bound)/A × 16.0218 (부호·단위 검산)", all(abs(v["W_2body_J_m2"] - (v["E_far_eV"] - v["E_bound_eV"]) / wr["area_A2"] * 16.02176634) < 1e-9
           for v in wr["gaps"].values()))
        ck("W 단계: ATM 은 계산되거나 '미계산 (0 아님)' — 0 으로 채우지 않는다", all((v["dW_ATM_J_m2"] is not None) or ("미계산" in v["ATM_status"]) for v in wr["gaps"].values()))
        try:
            w_endpoints(md, os.path.join(md, "g6"), gaps=(8.0,), calc_kind="emt", d3_kind="none")          # g6 = 같은 모델 · 정상 이완본 (위 감시 시험)
            m_ok = True
        except SlabError:
            m_ok = False
        ck("W 단계: 같은 모델의 다른 이완 폴더(g6)도 받는다", m_ok)
        B.write_models(os.path.join(T, "V2b"), {"hollow_fcc": B.build_v2(d0=2.0)["hollow_fcc"]})
        try:
            w_endpoints(os.path.join(T, "V2b", "hollow_fcc"), os.path.join(md, "relax"), gaps=(8.0,), calc_kind="emt", d3_kind="none"); bad = False
        except SlabError as e:
            bad = "다른 모델" in str(e)
        ck("⛔음성 W 단계: 다른 모델의 이완본을 주면 거부 (init_sha256 불일치)", bad)
        rp = os.path.join(md, "relax", "relaxed.extxyz"); keep = open(rp).read(); open(rp, "w").write(keep + "\n")
        try:
            w_endpoints(md, os.path.join(md, "relax"), gaps=(8.0,), calc_kind="emt", d3_kind="none"); bad = False
        except SlabError as e:
            bad = "손댄" in str(e)
        ck("⛔음성 W 단계: 이완 좌표를 손대면 거부 (relaxed_sha256 불일치)", bad)
        open(rp, "w").write(keep)
        try:
            w_endpoints(md, os.path.join(md, "relax"), gaps=(8.0,), calc_kind="uma", d3_kind="none"); bad = False
        except SlabError as e:
            bad = "d3" in str(e).lower()
        ck("⛔음성 W 단계: UMA + --d3 none → 거부", bad)
        # ── P1 · P2 (SE 쌍 전체 계면) 도 이 도구가 받는다 — 사전 점검만 (계산 0) ──
        for kind, term in (("P1", "s_outer"), ("P2", "li_outer")):
            B.write_models(os.path.join(T, kind), {"A": B.build_full(kind, term)["A"]})
            try:
                recp, rcp = relax(os.path.join(T, kind, "A"), os.path.join(T, kind, "A", "pre"), calc_kind="emt", d3_kind="none", preflight_only=True)
                okp = rcp == 0 and recp["preflight"]["mask_matches_policy"] and not recp["preflight"]["flags"]; infop = recp.get("preflight")
            except SlabError as e:
                okp, infop = False, str(e)
            ck(f"{kind} {term}: 사전 점검 통과 (마스크 = 정책 · 깃발 0)", okp, infop)
        for term in ("s_outer", "li_outer"):
            B.write_models(os.path.join(T, "P2S", term), B.build_p2small(term))
            try:
                recp, rcp = relax(os.path.join(T, "P2S", term, "A"), os.path.join(T, "P2S", term, "A", "pre"), calc_kind="emt", d3_kind="none", preflight_only=True)
                okp = rcp == 0 and recp["model"] == "P2S" and recp["preflight"]["mask_matches_policy"] and not recp["preflight"]["flags"]; infop = recp.get("preflight")
            except SlabError as e:
                okp, infop = False, str(e)
            ck(f"P2S {term}: 사전 점검 통과 (외주 2차 작은 탄소 · 마스크 = 정책 · 깃발 0)", okp, infop)
        # ── --collect (SE 쌍 카드 §4·§5 집계) — 가짜 이완·W 로 논리만 · 음성: fmax · 깃발 · G3 · sha · 빠진 W · 합쳐짐 ──
        import shutil
        from ase.io import write as awrite
        RD = os.path.join(T, "run")
        pm = B.build_full("P2", "s_outer")
        B.write_models(os.path.join(RD, "models", "P2_s_outer"), {"A": pm["A"], "B": pm["B"]})

        def fake(reg, w10, g3v=0.005, fmx=0.015, flg=(), relaxed=None):
            md_ = os.path.join(RD, "models", "P2_s_outer", reg); rd_ = os.path.join(RD, "relax", "P2_s_outer", reg); os.makedirs(rd_, exist_ok=True)
            rp_ = os.path.join(rd_, "relaxed.extxyz")
            if relaxed is None:
                shutil.copy(os.path.join(md_, "bound.extxyz"), rp_)
            else:
                awrite(rp_, relaxed)
            si, sr = _sha(os.path.join(md_, "bound.extxyz")), _sha(rp_)
            json.dump({"init_sha256": si, "relaxed_sha256": sr, "converged_fmax": fmx <= 0.02, "steps_taken": 10, "fmax_free_final_eV_A": fmx,
                       "interface_check_flags": list(flg), "wall_s": 1.0}, open(os.path.join(rd_, "relax_meta.json"), "w"))
            os.makedirs(os.path.join(RD, "w"), exist_ok=True)
            json.dump({"init_sha256": si, "relaxed_sha256": sr, "area_A2": 300.0,
                       "gaps": {"10": {"W_2body_J_m2": w10, "dW_ATM_J_m2": -0.04, "E_bound_eV": -1.0, "E_far_eV": 0.0}, "12": {"W_2body_J_m2": w10 + g3v, "dW_ATM_J_m2": -0.041}},
                       "G3": {"abs_dW_J_m2": g3v}}, open(os.path.join(RD, "w", f"P2_s_outer_{reg}.json"), "w"))
        fake("A", 0.21); fake("B", 0.22)
        c = collect(RD); h = c["headline_by_term"]["P2_s_outer"]
        ck("collect: G1·G2 2/2 · G3 PASS · registry 따로 (1.31 Å) · 평균 0.215 · [0.21, 0.22] · ATM −0.04",
           c["G1_pass"] == 2 and c["G2_pass"] == 2 and c["G3"]["P2"]["status"] == "PASS" and not h["registry_merged"] and h["n_registry_distinct"] == 2
           and abs(h["W2_10_mean_J_m2"] - 0.215) < 1e-12 and h["W2_10_min_max_J_m2"] == [0.21, 0.22] and abs(h["dW_ATM_10_mean_J_m2"] + 0.04) < 1e-12
           and abs(c["registry"]["P2_s_outer"]["final_A"] - 1.307) < 0.01, (h, c["G3"]))
        ck("collect: P1 표본이 없으면 P1 G3 는 안 나온다 (없는 대표를 PASS 로 쓰지 않는다)", "P1" not in c["G3"], c["G3"])
        fake("B", 0.22, fmx=0.0)
        ck("collect: fmax 0.0 은 유효 (`or` 함정 아님) → G1 통과", collect(RD)["G1_pass"] == 2)
        fake("B", 0.22, fmx=0.03)
        h = collect(RD)["headline_by_term"]["P2_s_outer"]
        ck("⛔음성 collect: B fmax 0.03 → INCOMPLETE · 헤드라인 = A 하나 · 교체 없음", h["INCOMPLETE"] == ["B"] and h["n_registry_valid"] == 1 and h["W2_10_mean_J_m2"] == 0.21, h)
        fake("B", 0.22, flg=("PS4_broken",))
        h = collect(RD)["headline_by_term"]["P2_s_outer"]
        ck("⛔음성 collect: B 깃발 → INCOMPLETE (G2)", h["INCOMPLETE"] == ["B"] and h["n_registry_valid"] == 1, h)
        fake("B", 0.22); fake("A", 0.21, g3v=0.02)
        c = collect(RD); h = c["headline_by_term"]["P2_s_outer"]
        ck("⛔음성 collect: 대표 G3 0.02 > 0.01 → FAIL · 라벨 '끝점 미수렴' · 헤드라인은 10 Å 그대로",
           c["G3"]["P2"]["status"] == "FAIL" and "끝점 미수렴" in (h["G3_label"] or "") and abs(h["W2_10_mean_J_m2"] - 0.215) < 1e-12, c["G3"])
        fake("A", 0.21)
        bas = B.ads_lattice("P2", pm["A"]["bound"].cell.array); y = pm["A"]["bound"].copy(); py_ = y.get_positions()
        mk = np.array([q == "C" for q in y.get_chemical_symbols()]); py_[mk, :2] += bas[0]; y.set_positions(py_)
        fake("B", 0.21, relaxed=y)
        h = collect(RD)["headline_by_term"]["P2_s_outer"]
        ck("collect: B 이완본이 A 와 같은 자리 (격자 이동) → 합쳐짐 · 서로 다른 registry 1 개", h["registry_merged"] and h["n_registry_distinct"] == 1, h)
        fake("B", 0.22)
        rp = os.path.join(RD, "relax", "P2_s_outer", "B", "relaxed.extxyz"); keep = open(rp).read(); open(rp, "w").write(keep + "\n")
        try:
            collect(RD); bad = False
        except SlabError as e:
            bad = "sha 사슬" in str(e)
        ck("⛔음성 collect: 이완본을 손대면 거부 (sha 사슬)", bad)
        open(rp, "w").write(keep)
        wb = os.path.join(RD, "w", "P2_s_outer_B.json"); os.rename(wb, wb + ".x")
        try:
            collect(RD); bad = False
        except SlabError as e:
            bad = "없다" in str(e)
        ck("⛔음성 collect: W 기록이 빠지면 건너뛰지 않고 거부", bad)
        os.rename(wb + ".x", wb)
        ck("collect: 복구 뒤 다시 통과", collect(RD)["G1_pass"] == 2)
        # ── W_ad Ag–C|Li (2026-12-01) relax_masked · single_points — LJ · 제약 · 화면에 값 없음 ──
        import io, contextlib
        from ase import Atoms
        c0 = Atoms("Li4", positions=[[0, 0, 0], [1.6, 1.6, 0.4], [0, 1.6, 2.1], [1.6, 0, 2.6]], cell=[[3.2, 0, 0], [0, 3.2, 0], [0, 0, 20]], pbc=(True, True, False))
        lj, _ = make_calc("lj", "cpu", "none")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            raw, rcm = relax_masked(c0, [0], [3], lj, os.path.join(T, "ali"), job_id="T1", fmax=0.01, steps=400, progress_s=0.0)
        rel = read(os.path.join(T, "ali", "relaxed.extxyz"))
        ck("relax_masked: 고정 원자 변위 0 · 측방 원자 면내 0 · z 움직임", np.abs(rel.positions[0] - c0.positions[0]).max() < 1e-12
           and np.abs(rel.positions[3, :2] - c0.positions[3, :2]).max() < 1e-12 and abs(rel.positions[3, 2] - c0.positions[3, 2]) > 1e-6
           and raw["fixed_disp_max_A"] < 1e-12 and raw["lateral_inplane_disp_max_A"] < 1e-12, (raw["fixed_disp_max_A"], raw["lateral_inplane_disp_max_A"]))
        ck("relax_masked: raw_result 에 에너지 · relaxed sha · 수렴 · 셀 고정", raw["relaxed_sha256"] == _sha(os.path.join(T, "ali", "relaxed.extxyz"))
           and np.isfinite(raw["E_final_eV"]) and raw["cell_fixed"] and np.allclose(rel.cell.array, c0.cell.array) and rcm in (0, 2))
        out_txt = buf.getvalue()
        ck("⛔음성 relax_masked: 화면 출력에 에너지 값 · 'eV' 가 없다 (진행 줄만)", f"{raw['E_final_eV']:.4f}" not in out_txt and "eV" not in out_txt
           and "스텝" in out_txt and "T1" in out_txt, out_txt[-200:])
        ck("relax_masked: progress.json = 상태 done · 스텝 · 벽시계 (에너지 키 없음)", (lambda q: q["state"] == "done" and "E" not in "".join(q))(json.load(open(os.path.join(T, "ali", "progress.json")))))
        try:
            relax_masked(c0, [0, 3], [3], lj, os.path.join(T, "ali2"), job_id="T2"); bad = False
        except SlabError as e:
            bad = "겹친다" in str(e)
        ck("⛔음성 relax_masked: 고정 · 측방 색인 겹치면 거부", bad)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            sp_ = single_points([c0, c0], lj, os.path.join(T, "ali"), job_id="T3")
        ck("single_points: 두 구조 같은 에너지 · 힘 모양 · 화면에 값 없음", len(sp_) == 2 and abs(sp_[0]["E_eV"] - sp_[1]["E_eV"]) < 1e-12
           and np.array(sp_[0]["forces_eV_A"]).shape == (4, 3) and f"{sp_[0]['E_eV']:.4f}" not in buf.getvalue())
        ck("atm_term: simple-dftd3 없으면 None (0 으로 채우지 않는다) · 있으면 유한", (lambda v: v is None or np.isfinite(v))(atm_term(c0)))
        # ── FM P0-1 & P0-2: UMA 체크포인트 실제 로드 교차검증 + relax_masked 비유한 에너지/힘 처리 ──
        import types as _types
        from unittest.mock import patch as _patch
        from ase.calculators.calculator import Calculator as _Calc, all_changes as _all_ch

        class _NanCalc(_Calc):
            implemented_properties = ["energy", "forces"]
            def calculate(self, atoms=None, properties=("energy",), system_changes=_all_ch):
                super().calculate(atoms, properties, system_changes)
                self.results = {"energy": float("nan"), "forces": np.zeros_like(atoms.positions)}

        raw_nf, rcm_nf = relax_masked(c0, [], [], _NanCalc(), os.path.join(T, "ali_nf"), job_id="TNF", fmax=0.02, steps=10, quiet=True)
        raw_nf_txt = open(os.path.join(T, "ali_nf", "raw_result.json"), encoding="utf-8").read()
        ck("⛔음성 FM P0-2 relax_masked: NaN 에너지 → 미수렴(rc=2) · E_final_eV=None · JSON NaN 없음",
           rcm_nf == 2 and raw_nf["converged_fmax"] is False and raw_nf["nonfinite"] is True
           and raw_nf["E_final_eV"] is None and "NaN" not in raw_nf_txt and "Infinity" not in raw_nf_txt, raw_nf)

        def _probe_uma_loader(mode, real_pins=False):
            ld = os.path.join(T, f"uma_ld_{mode}" + ("_realpin" if real_pins else ""))
            os.makedirs(ld, exist_ok=True)
            pk = os.path.join(ld, "site", "fairchem", "core") if mode.startswith("pkg_") else None   # 412113: 가짜 패키지 폴더 + 보조 파일 둘
            aux_raw_ = (b"jd-table-EVIL" if mode == "pkg_aux_raw_jd" else b"jd-table-v1",          # R6: 디스크에서 바뀐 보조 파일 (고정값 ≠)
                        b"wigner-table-EVIL" if mode == "pkg_aux_raw_wg" else b"wigner-table-v1")
            for rel_, raw_ in ((zip(_UMA_AUX_PKG_RELPATHS, aux_raw_)) if pk else ()):
                os.makedirs(os.path.dirname(os.path.join(pk, rel_)), exist_ok=True)
                open(os.path.join(pk, rel_), "wb").write(raw_)
            if mode == "pkg_aux_symroot":                       # 링크된 경로로 import 한 패키지 (클러스터 링크 홈 꼴) — realpath 로 가른다
                os.symlink(os.path.join(ld, "site"), os.path.join(ld, "site_link"))
                pk = os.path.join(ld, "site_link", "fairchem", "core")
            fa = os.path.join(pk if mode == "pkg_ckpt_inside" else ld,
                              "content-addressed-blob" if mode in ("wrong_attr_blob", "blob_replace", "stream_state_dict") else "a.pt")
            fb = os.path.join(ld, "b.pt")
            raw_a = b"new-state-A"
            raw_b = b"old-state-B"
            open(fa, "wb").write(raw_a)
            open(fb, "wb").write(raw_b)
            stale_arr = np.frombuffer(raw_b, dtype=np.uint8).copy()
            mods = {n_: _types.ModuleType(n_) for n_ in ("fairchem", "fairchem.core", "fairchem.core.pretrained_mlip",
                                                          "fairchem.core.calculate", "fairchem.core.calculate.ase_calculator", "torch")}
            for n_ in mods:
                if "." in n_:
                    par_, ch_ = n_.rsplit(".", 1)
                    setattr(mods[par_], ch_, mods[n_])
            mods["fairchem.core"].__version__ = "2.21.0"   # D-2026-12-16: 판이 2.21.0 이 아니면 UMA 결박 거부
            if pk and mode != "pkg_nofile":
                mods["fairchem.core"].__file__ = os.path.join(pk, "__init__.py")
            mods["torch"].__version__ = "test"
            mods["torch"].version = _types.SimpleNamespace(cuda=None)
            def _tload(fp_):
                data = fp_.read() if hasattr(fp_, "read") else open(fp_, "rb").read()
                if pk and str(fp_).endswith(("Jd.pt", "wigner_d_coefficients.pt", "other.pt", "_link.pt")):
                    if mode == "pkg_aux_tamper" and str(fp_).endswith("Jd.pt"):
                        _fd = os.open(fp_, os.O_WRONLY | os.O_APPEND)   # 읽은 뒤 · 사후 해시 전에 바뀜 (os 수준 쓰기 = open() 추적 밖 · 해시로만 잡힌다)
                        os.write(_fd, b"!")
                        os.close(_fd)
                    arr_ = np.frombuffer(data, dtype=np.uint8).copy()
                    return {"C_l2_palette": arr_} if "wigner" in str(fp_) else [arr_]   # 실제 꼴: wigner = 텐서 사전 · Jd = 목록
                if mode in ("failed", "failed_fallback_attr", "unit_inner_failed"):
                    raise ValueError("load failed")
                if mode in ("config_only", "unit_inner_config_only"):
                    return {"tasks_config": {"type": "auxiliary metadata only"}}
                if mode == "numeric_task_config":
                    return {"tasks_config": {"atom_reference_scale": np.asarray([len(data)])}}
                if mode in ("raw_bytes_torch", "side_payload_not_model", "blob_replace"):
                    return data
                if mode in ("module_ema_state_dict", "module_one_param_mutated"):
                    return {"ema_state_dict": {"module.layer.weight": np.frombuffer(data, dtype=np.uint8).copy(),
                                               "module.layer.bias": np.asarray([1.0, 2.0], dtype=np.float32)}}
                if mode == "model_state_dict_prefix_with_buf":
                    return {"model_state_dict": {"model.layer.weight": np.frombuffer(data, dtype=np.uint8).copy()}}
                if mode in ("buffer_control", "stale_buffer", "aliased_parameter", "missing_ckpt_key",
                            "extra_live_param", "named_params_only_no_state_dict", "active_model_prefix_with_buf",
                            "dual_control", "dual_stale", "dual_bare_control", "dual_bare_stale",
                            "dual_param_mismatch", "full_pair_control", "full_pair_stale",
                            "dual_locked_source_mismatch", "ambiguous_dual_diff_values",
                            "unavailable_with_saved_dict", "intermittent_saved_callable",
                            "rich_root_control", "rich_root_mismatch", "rich_nested_control", "rich_nested_mismatch",
                            "rich_extra_collision", "unparseable_accessed_with_ema", "only_extra_state_no_tensors",
                            "gb_alias_control", "gb_alias_mismatch", "gb_unit_control", "gb_unit_mismatch",
                            "gb_legacy_control", "gb_legacy_mismatch", "gb_split_control", "gb_split_mismatch",
                            "gb_prop_control", "gb_prop_mismatch"):
                    arr2 = np.asarray([0.0, 3.0], dtype=np.float32)
                    is_buf = mode in ("buffer_control", "stale_buffer", "dual_control", "dual_stale",
                                      "dual_bare_control", "dual_bare_stale", "full_pair_control", "full_pair_stale",
                                      "dual_locked_source_mismatch", "ambiguous_dual_diff_values",
                                      "rich_root_control", "rich_root_mismatch", "rich_nested_control", "rich_nested_mismatch",
                                      "unparseable_accessed_with_ema")
                    k2 = "norm.running_mean" if is_buf else "head_b.weight"
                    first_ = {"head_a.weight": arr2[:1].copy(), k2: arr2[1:].copy()}
                    if mode == "only_extra_state_no_tensors":
                        return {"state_dict": {"_extra_state": {"version": 1}}}
                    if mode == "rich_extra_collision":
                        first_["_extra_state"] = {"version": 1}
                        first_["module.head_a.weight"] = arr2[:1].copy()
                        return {"state_dict": first_, "ema_state_dict": {"head_a.weight": arr2[:1].copy()}}
                    if mode in ("rich_root_control", "rich_root_mismatch"):
                        first_["_extra_state"] = {"version": 1}
                        return {"state_dict": first_, "ema_state_dict": {"head_a.weight": arr2[:1].copy()}}
                    if mode in ("rich_nested_control", "rich_nested_mismatch"):
                        first_["norm._extra_state"] = {"version": 2}
                        return {"state_dict": first_, "ema_state_dict": {"head_a.weight": arr2[:1].copy()}}
                    if mode == "unparseable_accessed_with_ema":
                        first_["custom_non_tensor"] = {"x": 1}
                        return {"state_dict": first_, "ema_state_dict": {"head_a.weight": arr2[:1].copy()}}
                    if mode in ("dual_control", "dual_stale", "dual_bare_control", "dual_bare_stale", "dual_param_mismatch"):
                        return {"state_dict": first_, "ema_state_dict": {"head_a.weight": arr2[:1].copy()}}
                    if mode in ("full_pair_control", "full_pair_stale"):
                        return {"state_dict": first_, "ema_state_dict": {k_: v_.copy() for k_, v_ in first_.items()}}
                    if mode in ("dual_locked_source_mismatch", "ambiguous_dual_diff_values"):
                        return {"state_dict": first_, "ema_state_dict": {"head_a.weight": arr2[:1].copy(), k2: arr2[:1].copy()}}
                    return {"state_dict": first_}
                if mode == "collision_equal":
                    t_ = np.frombuffer(data, dtype=np.uint8).copy()
                    return {"state_dict": {"layer.weight": t_, "module.layer.weight": t_.copy()}}
                if mode == "collision_nested":
                    t_ = np.frombuffer(data, dtype=np.uint8).copy()
                    return {"state_dict": {"layer.weight": t_, "_orig_mod.module.layer.weight": t_.copy()}}
                if mode == "collision_other_container":
                    t_ = np.frombuffer(data, dtype=np.uint8).copy()
                    return {"state_dict": {"layer.weight": t_, "module.layer.weight": t_.copy()},
                            "ema_state_dict": {"layer.weight": t_.copy()}}
                return {"state_dict": {"layer.weight": np.frombuffer(data, dtype=np.uint8).copy()}}
            mods["torch"].load = _tload
            def _lpu(p_):
                if mode == "cached_unit_no_load":
                    return _types.SimpleNamespace(checkpoint_path=str(p_), weights=stale_arr.copy())
                try:
                    obj_ = mods["torch"].load(p_)
                    w_ = obj_.get("state_dict", {}).get("layer.weight", stale_arr.copy()) if isinstance(obj_, dict) else stale_arr.copy()
                except ValueError:
                    w_ = stale_arr.copy()
                return _types.SimpleNamespace(checkpoint_path=str(p_), weights=w_)
            mods["fairchem.core.pretrained_mlip"].load_predict_unit = _lpu
            def _gpu(name, **kw):
                if pk:                                          # 모델 짓기 = Jd.pt ×2 · wigner ×1 (fairchem 2.21.0 실측 꼴) + 경우별 한 가지
                    jd_, wg_ = (os.path.join(pk, r_) for r_ in _UMA_AUX_PKG_RELPATHS)
                    oth_ = os.path.join(pk, "models", "uma", "other.pt")
                    if mode == "pkg_jd_link_out":                # 패키지 Jd.pt → 밖 파일 링크 (realpath = 밖)
                        os.replace(jd_, os.path.join(ld, "Jd_real.pt"))
                        os.symlink(os.path.join(ld, "Jd_real.pt"), jd_)
                    if mode == "pkg_aux_raw_jd":                 # R6: 보조 파일을 torch.load 없이 open() 으로만 읽음 → 원시 열기 거부 (고정값 대조 밖)
                        open(jd_, "rb").read()
                    else:
                        mods["torch"].load(jd_)
                        if mode == "pkg_aux_swap":               # 두 번 읽는 사이에 바이트가 바뀜 (각 읽기는 앞뒤 해시 일치 · os 수준 쓰기 = open() 추적 밖)
                            _fd = os.open(jd_, os.O_WRONLY | os.O_TRUNC)
                            os.write(_fd, b"jd-table-v2")
                            os.close(_fd)
                        mods["torch"].load(jd_)
                    if mode == "pkg_aux_raw_wg":
                        open(wg_, "rb").read()
                    else:
                        mods["torch"].load(wg_)
                    if mode == "pkg_aux_overwrite":              # agy B-P2-1 (R11): 로드 뒤 보조 파일을 open("wb") 로 덮어씀 (추적 구간 안)
                        open(wg_, "wb").write(b"wigner-table-EVIL")
                    if mode == "pkg_aux_overwrite_os":           # 같은 덮어쓰기를 os 수준으로 (open() 추적 밖) → 반환 시점 다시 해시로 잡는다
                        _fd = os.open(wg_, os.O_WRONLY | os.O_TRUNC)
                        os.write(_fd, b"wigner-table-EVIL")
                        os.close(_fd)
                    if mode in ("pkg_other", "pkg_link_in_other"):
                        open(oth_, "wb").write(open(wg_, "rb").read())
                    extra_ = {"pkg_jd_outside": os.path.join(ld, "Jd.pt"), "pkg_other": oth_,
                              "pkg_link_in_other": os.path.join(ld, "other_link.pt"), "pkg_link_in_jd": os.path.join(ld, "jd_link.pt")}.get(mode)
                    if mode == "pkg_jd_outside":
                        open(extra_, "wb").write(open(jd_, "rb").read())
                    elif mode in ("pkg_link_in_other", "pkg_link_in_jd"):
                        os.symlink(oth_ if mode == "pkg_link_in_other" else jd_, extra_)
                    if extra_:
                        mods["torch"].load(extra_)
                if mode in ("unit_nested_state_dict", "cached_unit_no_load", "unit_inner_failed", "unit_inner_config_only"):
                    return mods["fairchem.core.pretrained_mlip"].load_predict_unit(fa)
                if mode == "failed":
                    try:
                        mods["torch"].load(fb)
                    except ValueError:
                        pass
                    return _types.SimpleNamespace(weights=stale_arr.copy())
                if mode == "failed_fallback_attr":
                    try:
                        mods["torch"].load(fb)
                    except ValueError:
                        pass
                    return _types.SimpleNamespace(weights=stale_arr.copy(), checkpoint_path=fb)
                if mode == "attr_no_read":
                    return _types.SimpleNamespace(weights=stale_arr.copy(), checkpoint_path=fa)
                if mode == "config_only":
                    mods["torch"].load(fb)
                    return _types.SimpleNamespace(weights=stale_arr.copy())
                if mode == "numeric_task_config":
                    mods["torch"].load(fa)
                    return _types.SimpleNamespace(weights=stale_arr.copy(), checkpoint_path=fa)
                if mode == "wrong_attr_blob":
                    return _types.SimpleNamespace(weights=np.frombuffer(open(fa, "rb").read(), dtype=np.uint8).copy(), checkpoint_path=fb)
                if mode == "tracked_raw_io":
                    return _types.SimpleNamespace(weights=open(fa, "rb").read(), checkpoint_path=fa)
                if mode == "blob_replace":
                    with open(fa, "rb") as oldfd:
                        os.replace(fb, fa)
                        w_ = mods["torch"].load(oldfd)
                    return _types.SimpleNamespace(weights=w_, checkpoint_path=fa)
                if mode == "stream_state_dict":
                    with open(fa, "rb") as fd_:
                        obj_ = mods["torch"].load(fd_)
                    return _types.SimpleNamespace(weights=obj_["state_dict"]["layer.weight"], checkpoint_path=fa)
                if mode == "raw_bytes_torch":
                    w_ = mods["torch"].load(fa)
                    return _types.SimpleNamespace(weights=w_, checkpoint_path=fa)
                if mode == "side_payload_not_model":
                    blob_ = mods["torch"].load(fa)
                    return _types.SimpleNamespace(weights=stale_arr.copy(), checkpoint_path=fa, metadata_blob=blob_)
                if mode == "state_loaded_then_discarded":
                    mods["torch"].load(fa)
                    return _types.SimpleNamespace(weights=stale_arr.copy(), checkpoint_path=fa)
                if mode == "same_tensor_shape_stale_copy":
                    obj_ = mods["torch"].load(fa)
                    w_ = obj_["state_dict"]["layer.weight"]
                    w_[:] = stale_arr
                    return _types.SimpleNamespace(weights=w_, checkpoint_path=fa)
                if mode in ("module_ema_state_dict", "module_one_param_mutated"):
                    obj_ = mods["torch"].load(fa)
                    w1 = obj_["ema_state_dict"]["module.layer.weight"]
                    b1 = obj_["ema_state_dict"]["module.layer.bias"]
                    if mode == "module_one_param_mutated":
                        w1[:] = stale_arr
                    class _FakeMod:
                        def state_dict(self):
                            return {"layer.weight": w1, "layer.bias": b1}
                        def named_parameters(self):
                            return [("layer.weight", w1), ("layer.bias", b1)]
                    return _types.SimpleNamespace(model=_FakeMod(), checkpoint_path=fa)
                if mode == "model_state_dict_prefix_with_buf":
                    obj_ = mods["torch"].load(fa)
                    w1 = obj_["model_state_dict"]["model.layer.weight"]
                    class _FakeModBuf:
                        def state_dict(self):
                            return {"layer.weight": w1, "runtime_buf": np.asarray([9.0], dtype=np.float32)}
                        def named_parameters(self):
                            return [("layer.weight", w1)]
                    return _types.SimpleNamespace(model=_FakeModBuf(), checkpoint_path=fa)
                if mode in ("buffer_control", "stale_buffer", "aliased_parameter", "missing_ckpt_key",
                            "extra_live_param", "named_params_only_no_state_dict", "active_model_prefix_with_buf",
                            "dual_control", "dual_stale", "dual_bare_control", "dual_bare_stale",
                            "dual_param_mismatch", "full_pair_control", "full_pair_stale",
                            "dual_locked_source_mismatch", "ambiguous_dual_diff_values",
                            "unavailable_with_saved_dict", "intermittent_saved_callable",
                            "rich_root_control", "rich_root_mismatch", "rich_nested_control", "rich_nested_mismatch",
                            "rich_extra_collision", "unparseable_accessed_with_ema", "only_extra_state_no_tensors",
                            "gb_alias_control", "gb_alias_mismatch", "gb_unit_control", "gb_unit_mismatch",
                            "gb_legacy_control", "gb_legacy_mismatch", "gb_split_control", "gb_split_mismatch",
                            "gb_prop_control", "gb_prop_mismatch"):
                    obj_ = mods["torch"].load(fa)
                    if mode == "ambiguous_dual_diff_values":
                        _ = obj_["ema_state_dict"]["head_a.weight"]
                    sd_ = obj_["state_dict"]
                    if mode == "only_extra_state_no_tensors":
                        return _types.SimpleNamespace(state_dict=sd_, checkpoint_path=fa)
                    is_buf = mode in ("buffer_control", "stale_buffer", "dual_control", "dual_stale",
                                      "dual_bare_control", "dual_bare_stale", "full_pair_control", "full_pair_stale",
                                      "dual_locked_source_mismatch", "ambiguous_dual_diff_values",
                                      "rich_root_control", "rich_root_mismatch", "rich_nested_control", "rich_nested_mismatch",
                                      "unparseable_accessed_with_ema")
                    k2 = "norm.running_mean" if is_buf else "head_b.weight"
                    va = sd_["head_a.weight"].copy()
                    vb = sd_[k2].copy()
                    if mode in ("stale_buffer", "dual_stale", "dual_bare_stale", "dual_param_mismatch",
                                "full_pair_stale", "dual_locked_source_mismatch",
                                "rich_root_mismatch", "rich_nested_mismatch",
                                "gb_alias_mismatch", "gb_unit_mismatch", "gb_legacy_mismatch",
                                "gb_split_mismatch", "gb_prop_mismatch"):
                        vb[:] = va
                    elif mode == "aliased_parameter":
                        vb = va
                    if mode == "named_params_only_no_state_dict":
                        class _NoSD:
                            def named_parameters(self, remove_duplicate=True):
                                yield "head_a.weight", va
                                yield k2, vb
                        return _types.SimpleNamespace(model=_NoSD(), checkpoint_path=fa)
                    class _FvMod:
                        def __init__(self, a_val=None, b_val=None):
                            self.a = va if a_val is None else a_val
                            self.b = vb if b_val is None else b_val
                            self.extra = np.asarray([7.0], dtype=np.float32)
                            self.fail_now = (mode == "unavailable_with_saved_dict")
                        def state_dict(self):
                            if self.fail_now:
                                raise RuntimeError("state not materialized")
                            if mode == "missing_ckpt_key":
                                return {"head_a.weight": self.a}
                            if mode == "extra_live_param":
                                return {"head_a.weight": self.a, k2: self.b, "extra_head.weight": self.extra}
                            if mode == "active_model_prefix_with_buf":
                                return {"model.head_a.weight": self.a, f"model.{k2}": self.b, "model.runtime_buf": self.extra}
                            st_ = {"head_a.weight": self.a, k2: self.b}
                            if mode in ("buffer_control", "stale_buffer", "dual_control", "dual_stale",
                                        "full_pair_control", "full_pair_stale",
                                        "rich_root_control", "rich_root_mismatch",
                                        "rich_nested_control", "rich_nested_mismatch",
                                        "unparseable_accessed_with_ema"):
                                st_["runtime_buf"] = np.ones(1, dtype=np.float32)
                            if mode in ("rich_nested_control", "rich_nested_mismatch"):
                                st_["norm._extra_state"] = {"version": 2}
                            return st_
                        def named_parameters(self, remove_duplicate=True):
                            if mode == "active_model_prefix_with_buf":
                                yield "model.head_a.weight", self.a
                                yield f"model.{k2}", self.b
                                return
                            yield "head_a.weight", self.a
                            if not is_buf and (not remove_duplicate or self.a is not self.b):
                                yield k2, self.b
                            if mode == "extra_live_param":
                                yield "extra_head.weight", self.extra
                    unit_ = _types.SimpleNamespace(model=_FvMod(), checkpoint_path=fa)
                    if mode in ("gb_legacy_control", "gb_legacy_mismatch", "gb_split_control", "gb_split_mismatch",
                                "gb_prop_control", "gb_prop_mismatch"):
                        unit_.saved = {"head_a.weight": sd_["head_a.weight"].copy(), k2: sd_[k2].copy()}
                        unit_.shadow_cls = _FvMod
                    if mode == "unavailable_with_saved_dict":
                        unit_.state_dict = sd_
                    elif mode == "intermittent_saved_callable":
                        unit_.state_dict = lambda: {k_: v_.copy() for k_, v_ in sd_.items()}
                    return unit_
                if mode == "aux":
                    mods["torch"].load(fb)
                    return _types.SimpleNamespace(weights=np.frombuffer(open(fa, "rb").read(), dtype=np.uint8).copy())
                if mode == "raw_link_noext":                    # agy B-P3-2: 확장자 없는 링크 → 다른 .pt 를 원시로 읽음 (realpath 이름도 체크포인트 확장자로 본다)
                    lk_ = os.path.join(ld, "ckpt_link_noext")
                    if not os.path.lexists(lk_):
                        os.symlink(fb, lk_)
                    open(lk_, "rb").read()
                obj_ = mods["torch"].load(fa)
                w_ = obj_["state_dict"]["layer.weight"]
                if mode == "replaced":
                    open(fa, "wb").write(b"replaced-after-read")
                if mode == "contradict":
                    return _types.SimpleNamespace(weights=w_, checkpoint_path=fb)
                return _types.SimpleNamespace(weights=w_, checkpoint_path=fa)
            mods["fairchem.core.pretrained_mlip"].get_predict_unit = _gpu
            class _FC:
                def __init__(self, pu, **kw):
                    self.predictor = _types.SimpleNamespace(weights=stale_arr.copy(), checkpoint_path=fa) if mode == "calculator_replaces_predictor" else pu
                    if mode in ("gb_alias_control", "gb_alias_mismatch", "gb_unit_control", "gb_unit_mismatch",
                                "gb_legacy_control", "gb_legacy_mismatch", "gb_split_control", "gb_split_mismatch"):
                        self.predict_unit = pu
                        if mode in ("gb_unit_control", "gb_unit_mismatch"):
                            self.predictor = None
                        elif mode in ("gb_legacy_control", "gb_legacy_mismatch"):
                            self.predictor = _types.SimpleNamespace(state_dict=pu.saved)
                        elif mode in ("gb_split_control", "gb_split_mismatch"):
                            shadow_m = pu.shadow_cls(pu.saved["head_a.weight"].copy(), pu.saved["head_b.weight"].copy())
                            self.predictor = _types.SimpleNamespace(model=shadow_m)
                    elif mode in ("gb_prop_control", "gb_prop_mismatch"):
                        class _LazyUnit:
                            state_dict = pu.saved
                            active = pu.model
                            @property
                            def model(self):
                                raise AttributeError("active state not exposed")
                        self.predictor = _LazyUnit()
            mods["fairchem.core.calculate.ase_calculator"].FAIRChemCalculator = _FC
            # 가짜 보조 파일 바이트의 sha 로 고정값을 바꿔 끼운다 (real_pins=True 면 진짜 2.21.0 고정값 그대로 → 고정값 불일치 음성)
            pins_ = {} if real_pins else {_UMA_AUX_PKG_RELPATHS[0]: hashlib.sha256(b"jd-table-v1").hexdigest(),
                                          _UMA_AUX_PKG_RELPATHS[1]: hashlib.sha256(b"wigner-table-v1").hexdigest()}
            with _patch.dict(sys.modules, mods), _patch.dict(_UMA_AUX_PKG_SHA256, pins_):
                calc_, inf_ = make_calc("uma", "cpu", "none")
            return calc_, inf_, _sha(fa)

        for ok_m in ("state_dict_weights", "unit_nested_state_dict", "stream_state_dict", "module_ema_state_dict",
                     "model_state_dict_prefix_with_buf", "buffer_control", "active_model_prefix_with_buf"):
            calc_ok, inf_ok, sha_a = _probe_uma_loader(ok_m)
            ev_ok = inf_ok["loaded_checkpoint_evidence"]
            v_ok, v_why = verify_calc_active_weights(calc_ok, ev_ok)
            ck(f"FS P0-1 make_calc UMA ({ok_m}) 가중치↔활성모델 지문 일치 → loaded_calc · weights_match=True · 충돌 0",
               inf_ok["loaded_checkpoint_conflicts"] == [] and inf_ok["loaded_checkpoint_sha256"] == sha_a
               and ev_ok["successful_loads"] >= 1 and ev_ok["failed_loads"] == 0 and ev_ok["verified_read_sha256"] == sha_a
               and ev_ok["weights_match"] is True and ev_ok["weight_param_count"] >= 1
               and ev_ok["checkpoint_weight_key_count"] == ev_ok["weight_param_count"]
               and ev_ok["missing_checkpoint_key_count"] == 0
               and ev_ok["checkpoint_weights_sha256"] == ev_ok["active_model_weights_sha256"]
               and isinstance(ev_ok.get("weight_transform"), str) and v_ok and v_why is None
               and isinstance(inf_ok["checkpoint"], list) and inf_ok["checkpoint"][0].get("source") == "loaded_calc", (inf_ok, v_why))
        # FV P0-1: buffer_control 직후 등록 버퍼 인플레이스 변조 시 verify_calc_active_weights 즉시 실패
        calc_bc, inf_bc, _ = _probe_uma_loader("buffer_control")
        ev_bc = inf_bc["loaded_checkpoint_evidence"]
        ck("FV P0-1 buffer_control 전체 체크포인트 키 2건 + runtime_buf 명시",
           ev_bc["weight_param_count"] == 2 and ev_bc["extra_live_buffer_keys"] == ["runtime_buf"]
           and ev_bc["weight_transform"].endswith("+live_runtime_buffers"), ev_bc)
        calc_bc.predictor.model.b[:] = calc_bc.predictor.model.a
        v_mut_ok, v_mut_why = verify_calc_active_weights(calc_bc, ev_bc)
        ck("⛔음성 FV P0-1 buffer_control 평가 중 등록 버퍼 변조 → verify_calc_active_weights 실패",
           (not v_mut_ok) and bool(v_mut_why), (v_mut_ok, v_mut_why))
        for bad_ev_tag, bad_ev_mod in (
            ("legacy_named_params", {"weight_transform": "state_dict->module.named_parameters:exact(strip=module.,_orig_mod.)_all_named_parameters", "extra_live_buffer_keys": []}),
            ("unknown_transform", {"weight_transform": "not-a-real-transform", "extra_live_buffer_keys": []}),
            ("single_count_two", {"weight_transform": "state_dict->predictor.weights:single_param(layer.weight)", "weight_param_count": 2, "checkpoint_weight_key_count": 2, "extra_live_buffer_keys": []}),
            ("missing_key_nonzero", {"missing_checkpoint_key_count": 1}),
            ("ckpt_count_mismatch", {"checkpoint_weight_key_count": 3}),
            ("extra_buf_missing_flag", {"weight_transform": "state_dict->module.state_dict:exact(strip=module.,_orig_mod.)", "extra_live_buffer_keys": ["runtime_buf"]}),
            ("flag_missing_extra_buf", {"extra_live_buffer_keys": []}),
        ):
            p_res, p_why = validate_weight_transform_evidence({**ev_bc, **bad_ev_mod})
            ck(f"⛔음성 FV P0-1/P2 validate_weight_transform_evidence ({bad_ev_tag}) 거부",
               p_res is None and bool(p_why), (p_res, p_why))
        for bad_m in ("contradict", "aux", "failed", "replaced", "failed_fallback_attr", "attr_no_read", "config_only",
                      "wrong_attr_blob", "blob_replace", "raw_bytes_torch", "tracked_raw_io", "cached_unit_no_load",
                      "unit_inner_failed", "unit_inner_config_only", "numeric_task_config", "state_loaded_then_discarded",
                      "same_tensor_shape_stale_copy", "side_payload_not_model", "calculator_replaces_predictor",
                      "module_one_param_mutated", "aliased_parameter", "stale_buffer", "missing_ckpt_key",
                      "extra_live_param", "named_params_only_no_state_dict",
                      "dual_stale", "dual_bare_stale", "dual_param_mismatch", "full_pair_stale",
                      "dual_locked_source_mismatch", "ambiguous_dual_diff_values",
                      "unavailable_with_saved_dict", "collision_equal", "collision_nested", "collision_other_container"):
            _, inf_b, _ = _probe_uma_loader(bad_m)
            ev_b = inf_b["loaded_checkpoint_evidence"]
            ck(f"⛔음성 FS/FY make_calc UMA ({bad_m}) → 충돌 기록 · loaded_checkpoint_path=None · successful_loads=0 · weights_match=False",
               bool(inf_b["loaded_checkpoint_conflicts"]) and inf_b["loaded_checkpoint_path"] is None
               and ev_b["successful_loads"] == 0 and ev_b["weights_match"] is False,
               inf_b.get("loaded_checkpoint_conflicts"))
        _, inf_ln, _ = _probe_uma_loader("raw_link_noext")
        cs_ln = inf_ln["loaded_checkpoint_conflicts"]
        ck("⛔음성 agy B-P3-2 make_calc UMA (raw_link_noext · 확장자 없는 링크 → 다른 .pt 원시 읽기) → '다른 체크포인트 확장자 파일이 함께 열림' 단독 · 결박 없음",
           cs_ln == ["모델 로딩 중 다른 체크포인트 확장자 파일이 함께 열림"] and inf_ln["loaded_checkpoint_path"] is None, cs_ln)
        # 412113 (2026-12-15): fairchem 패키지 보조 파일 — realpath 가 허용 목록 상대 경로일 때만 체크포인트 증명 밖 (변조 검사는 같다)
        want_aux = [{"relpath": _UMA_AUX_PKG_RELPATHS[0], "sha256": hashlib.sha256(b"jd-table-v1").hexdigest(), "count": 2},
                    {"relpath": _UMA_AUX_PKG_RELPATHS[1], "sha256": hashlib.sha256(b"wigner-table-v1").hexdigest(), "count": 1}]
        for ok_px in ("pkg_aux_ok", "pkg_aux_symroot"):
            calc_px, inf_px, sha_px = _probe_uma_loader(ok_px)
            ev_px = inf_px["loaded_checkpoint_evidence"]
            ck(f"412113 make_calc UMA ({ok_px} · 패키지 보조 Jd.pt ×2 · wigner ×1 + 체크포인트) → 충돌 0 · 결박 · aux_package_loads = relpath · sha256 · count",
               inf_px["loaded_checkpoint_conflicts"] == [] and inf_px["loaded_checkpoint_sha256"] == sha_px and ev_px["weights_match"] is True
               and ev_px["aux_package_loads"] == want_aux and ev_px["torch_load"] == [inf_px["loaded_checkpoint_path"]]
               and ev_px["io_ckpt_reads"] == [inf_px["loaded_checkpoint_path"]], (inf_px["loaded_checkpoint_conflicts"], ev_px.get("aux_package_loads")))
        _, inf_pl, _ = _probe_uma_loader("pkg_link_in_jd")
        ck("412113 밖 링크 → 패키지 Jd.pt: realpath = 허용 파일 자체 → 보조 (count 3 · 거부 아님)",
           inf_pl["loaded_checkpoint_conflicts"] == [] and inf_pl["loaded_checkpoint_evidence"]["aux_package_loads"][0]["count"] == 3,
           (inf_pl["loaded_checkpoint_conflicts"], inf_pl["loaded_checkpoint_evidence"].get("aux_package_loads")))
        for bad_px, want_px, only_px in (
            ("pkg_nofile", "torch.load 가 여러 파일 (3 개)", False),        # __file__ 없음 = 예외 근거 없음 → 412113 거부 그대로
            ("pkg_jd_outside", "torch.load 가 여러 파일 (2 개)", False),    # 이름만 같은 밖 Jd.pt
            ("pkg_other", "fairchem 패키지 폴더 안에 있음 (fairchem.core/models/uma/other.pt)", False),
            ("pkg_link_in_other", "fairchem 패키지 폴더 안에 있음 (fairchem.core/models/uma/other.pt)", False),
            ("pkg_jd_link_out", "torch.load 가 여러 파일 (2 개)", False),   # 패키지 Jd.pt → 밖 링크 (realpath = 밖)
            ("pkg_ckpt_inside", "fairchem 패키지 폴더 안에 있음 (fairchem.core/a.pt)", True),
            ("pkg_aux_tamper", f"fairchem 패키지 보조 파일 {_UMA_AUX_PKG_RELPATHS[0]} 이 로딩 중 바뀌었거나", True),
            ("pkg_aux_swap", f"fairchem 패키지 보조 파일 {_UMA_AUX_PKG_RELPATHS[0]} 을 읽을 때마다 바이트 sha256 이 다름", True),
            ("pkg_aux_raw_wg", "모델 로딩 중 다른 체크포인트 확장자 파일이 함께 열림", True),   # R6 (GL B-P1-1): torch.load 안 된 보조 .pt 원시 읽기
            ("pkg_aux_raw_jd", "모델 로딩 중 다른 체크포인트 확장자 파일이 함께 열림", True),
            ("pkg_aux_overwrite", f"fairchem 패키지 보조 파일 {_UMA_AUX_PKG_RELPATHS[1]} 이 모델 로딩 중 쓰기로 열림", False),   # agy B-P2-1 (R11)
            ("pkg_aux_overwrite_os", f"fairchem 패키지 보조 파일 {_UMA_AUX_PKG_RELPATHS[1]} 의 반환 시점 디스크 바이트 sha256 이 소비 바이트와 다름", True),
        ):
            _, inf_bx, _ = _probe_uma_loader(bad_px)
            cs_bx = inf_bx["loaded_checkpoint_conflicts"]
            ck(f"⛔음성 412113 make_calc UMA ({bad_px}) → '{want_px[:40]}' {'(단독 충돌)' if only_px else ''} · loaded_checkpoint_path=None",
               any(want_px in c for c in cs_bx) and (len(cs_bx) == 1 or not only_px) and inf_bx["loaded_checkpoint_path"] is None
               and not any(T in c for c in cs_bx), cs_bx)                # 거부 문구에 절대 경로 없음 (패키지 상대 경로 · 파일 이름만)
        # D-2026-12-16 ① 보조 파일 고정 sha256 (진짜 2.21.0 값 그대로 → 가짜 바이트와 다름 = 거부)
        _, inf_rp, _ = _probe_uma_loader("pkg_aux_ok", real_pins=True)
        cs_rp = inf_rp["loaded_checkpoint_conflicts"]
        ck("⛔음성 D-2026-12-16 ① 보조 파일 두 개의 바이트 ≠ 2.21.0 고정 sha256 → 파일마다 거부 문구 · 결박 없음 · 문구에 절대 경로 없음",
           sum(1 for c in cs_rp if f"≠ {_UMA_PROVEN_FAIRCHEM_VERSION} 고정값" in c) == 2
           and any(f"보조 파일 {_UMA_AUX_PKG_RELPATHS[1]} sha256" in c for c in cs_rp)
           and inf_rp["loaded_checkpoint_path"] is None and inf_rp["loaded_checkpoint_evidence"]["weights_match"] is False
           and not any(T in c for c in cs_rp), cs_rp)

        _mlip_n = [0]

        def _probe_mlip_loader(mode, fc_version=_UMA_PROVEN_FAIRCHEM_VERSION):
            """D-2026-12-16 가짜 fairchem 패키지 — units/mlip_unit/api/inference.py 의 MLIPInferenceCheckpoint (dataclass 칸 넷) +
            보조 파일 둘 · 로더 꼴 = 2.21.0 load_inference_model (ema_state_dict 칸 읽기 · AveragedModel 'module.' 접두 · n_averaged ·
            load_state_dict 는 활성 버퍼 · 파라미터 dtype 을 지킨다)."""
            _mlip_n[0] += 1
            ld = os.path.join(T, f"mlip_ld_{_mlip_n[0]}_{mode}")
            pk = os.path.join(ld, "site", "fairchem", "core")
            for rel_, raw_ in zip(_UMA_AUX_PKG_RELPATHS, (b"jd-table-v1", b"wigner-table-v1")):
                os.makedirs(os.path.dirname(os.path.join(pk, rel_)), exist_ok=True)
                open(os.path.join(pk, rel_), "wb").write(raw_)
            inf_py = os.path.join(pk, *_MLIP_CKPT_MODULE_RELPATH.split("/"))
            os.makedirs(os.path.dirname(inf_py), exist_ok=True)
            open(inf_py, "w").write("# fake\n")
            fa = os.path.join(ld, "uma-s-1p1.pt")
            open(fa, "wb").write(("mlip-ckpt-" + mode).encode())
            names_ = ("fairchem", "fairchem.core", "fairchem.core.pretrained_mlip", "fairchem.core.calculate",
                      "fairchem.core.calculate.ase_calculator", "fairchem.core.units", "fairchem.core.units.mlip_unit",
                      "fairchem.core.units.mlip_unit.api", _MLIP_CKPT_MODULE, "torch")
            mods = {n_: _types.ModuleType(n_) for n_ in names_}
            for n_ in mods:
                if "." in n_:
                    par_, ch_ = n_.rsplit(".", 1)
                    setattr(mods[par_], ch_, mods[n_])
            mods["fairchem.core"].__version__ = fc_version
            mods["fairchem.core"].__file__ = os.path.join(pk, "__init__.py")
            mods["torch"].__version__ = "test"
            mods["torch"].version = _types.SimpleNamespace(cuda=None)
            if mode == "mlip_unresolved":                      # 클래스 모듈 파일이 패키지 밖 → 진짜 클래스로 못 가른다
                open(os.path.join(ld, "inference.py"), "w").write("# fake elsewhere\n")
                mods[_MLIP_CKPT_MODULE].__file__ = os.path.join(ld, "inference.py")
            else:
                mods[_MLIP_CKPT_MODULE].__file__ = inf_py

            def _mk_cls(name_, module_, fields_=_MLIP_CKPT_FIELDS):
                c_ = dataclasses.make_dataclass(name_, [(f_, object, dataclasses.field(default=None)) for f_ in fields_])
                c_.__module__ = module_
                c_.__qualname__ = name_
                return c_
            real_cls = _mk_cls(_MLIP_CKPT_QUALNAME, _MLIP_CKPT_MODULE)
            if mode == "mlip_fields5":                         # 패키지 모듈 · 이름은 맞는데 칸이 다섯 (다른 판의 클래스 꼴)
                real_cls = _mk_cls(_MLIP_CKPT_QUALNAME, _MLIP_CKPT_MODULE, _MLIP_CKPT_FIELDS + ("extra_field",))
            if mode == "mlip_rebound_attr":                    # 패키지 모듈의 이름 자리에 남의 클래스를 끼워 넣음
                real_cls = _mk_cls(_MLIP_CKPT_QUALNAME, "fake_pkg.inference")
            mods[_MLIP_CKPT_MODULE].MLIPInferenceCheckpoint = real_cls
            use_cls = {"mlip_lookalike": _mk_cls(_MLIP_CKPT_QUALNAME, "fake_pkg.inference"),
                       "mlip_samefields": _mk_cls("InferenceCkptCopy", "fake_pkg.inference")}.get(mode, real_cls)
            rng_ = np.random.default_rng(20261216)
            lmax_ = 3 if mode == "mlip_jd3" else 2
            jd_ = {f"backbone.Jd_{l_}": rng_.standard_normal((2 * l_ + 1, 2 * l_ + 1)) for l_ in range(lmax_ + 1)}   # float64 (Jd.pt 꼴)
            if mode in ("mlip_jd32", "mlip_jd_ulp_bind"):
                jd_ = {k_: v_.astype(np.float32) for k_, v_ in jd_.items()}      # float32 로 저장된 체크포인트
            if mode == "mlip_jd16":
                jd_ = {k_: v_.astype(np.float16) for k_, v_ in jd_.items()}      # 규칙 밖 dtype
            if mode == "mlip_jd_inf":                          # GL B-P2-2: 유한 float64 1e39 (float32 로 넘쳐 +inf) 를 담은 체크포인트 Jd_1
                jd_["backbone.Jd_1"].flat[0] = 1e39
            if mode == "mlip_jd_nan":                          # GL B-P2-2: NaN payload 0x7ff8000000000001 (float32 로 맞추면 payload 가 뭉개진다)
                jd_["backbone.Jd_1"].flat[0] = np.frombuffer(np.array([0x7FF8000000000001], dtype=np.uint64).tobytes(), dtype=np.float64)[0]
            msd_ = {"backbone.layer.weight": rng_.standard_normal((3, 2)).astype(np.float32),
                    "backbone.layer.bias": rng_.standard_normal(4).astype(np.float32), **jd_}
            if mode in ("mlip_nonjd64", "mlip_nonjd64_live64"):
                msd_["backbone.layer.bias"] = msd_["backbone.layer.bias"].astype(np.float64)
            esd_ = {"module." + k_: v_.copy() for k_, v_ in msd_.items()}
            if mode == "mlip_model_read_ema_applied":
                esd_["module.backbone.layer.weight"] = esd_["module.backbone.layer.weight"] + np.float32(1.0)
            if mode != "mlip_rawkey_live_bare":
                esd_["n_averaged"] = np.asarray(5, dtype=np.int64)
            cfg_ = {"backbone": {"model": "escn_md", "lmax": lmax_, "cutoff": 6.0, "dims": [64, 128]}, "pass_through_head_outputs": True}
            tasks_ = [{"name": "omat_energy", "level": "system", "datasets": ["omat"], "loss_fn": None}]
            if mode == "mlip_impure_cfg":
                cfg_["backbone"]["table"] = np.zeros(2)        # 배열 = 순수 메타데이터 아님
            oc_calls_ = []
            if mode.startswith("mlip_oc_"):
                # dcp_to_torch_save 꼴 — model_config 는 일반 dict 인데 그 안 list 가 ListConfig · tasks_config = ListConfig[DictConfig].
                # 가짜 OmegaConf.to_container 는 _d 를 가진 것이면 무엇이든 편다 (닮은꼴 클래스를 편 뒤 받아 버리는 도구를 잡으려고).
                def _mk_node(name_, module_):
                    c_ = type(name_, (), {"__init__": lambda self, d: setattr(self, "_d", d)})
                    c_.__module__, c_.__qualname__ = module_, name_
                    return c_
                DC_, LC_ = _mk_node("DictConfig", "omegaconf.dictconfig"), _mk_node("ListConfig", "omegaconf.listconfig")
                if mode == "mlip_oc_badapi":                   # sys.modules 의 omegaconf 가 남의 모듈 클래스를 내놓는다 → api 없음 → 펴지 않는다
                    DC_, LC_ = _mk_node("DictConfig", "evil.dictconfig"), _mk_node("ListConfig", "evil.listconfig")

                class _OC:
                    @staticmethod
                    def to_container(c, resolve=None, throw_on_missing=None, enum_to_str=None, structured_config_mode=None):
                        oc_calls_.append({"resolve": resolve, "enum_to_str": enum_to_str})
                        if mode == "mlip_oc_raise":
                            raise RuntimeError("to_container 실패 (가짜)")

                        def _cv(x):
                            d_ = getattr(x, "_d", None)
                            if isinstance(d_, dict):          # enum_to_str 는 Enum 키도 이름 글자로 (진짜 OmegaConf 2.3 꼴 — 같은 이름 키와 합쳐진다)
                                return {(k.name if (enum_to_str and isinstance(k, _enum.Enum)) else k): _cv(v) for k, v in d_.items()}
                            if isinstance(d_, list):
                                return [_cv(v) for v in d_]
                            return x
                        return _cv(c)
                _OC.__module__, _OC.__qualname__, _OC.__name__ = "omegaconf.omegaconf", "OmegaConf", "OmegaConf"
                if mode != "mlip_oc_noapi":                    # noapi: 노드는 있는데 omegaconf 모듈이 안 올라와 있다 → 펴지 않는다 (거부)
                    ocm_ = _types.ModuleType("omegaconf")
                    ocm_.DictConfig, ocm_.ListConfig, ocm_.OmegaConf = DC_, LC_, _OC
                    mods["omegaconf"] = ocm_
                if mode == "mlip_oc_lookalike":                # 이름 · 꼴은 같은데 omegaconf 클래스가 아님
                    DC_, LC_ = _mk_node("DictConfig", "evil.dictconfig"), _mk_node("ListConfig", "evil.listconfig")
                cfg_["backbone"]["dims"] = LC_([64, 128])
                t0_ = {"name": "omat_energy", "level": "system", "datasets": LC_(["omat"]), "loss_fn": None}
                if mode == "mlip_oc_obj":                      # allow_objects 꼴 — 편 뒤에도 배열이 남는다
                    t0_["table"] = np.zeros(2)
                if mode == "mlip_oc_enumkey":                  # GL R12: Enum 키 (배열 값) + 같은 이름 문자열 키 — 이름 글자로 펴면 합쳐져 배열이 사라진다
                    class _EK(_enum.Enum):
                        loss_fn = 1
                    t0_ = {_EK.loss_fn: np.zeros(2), **t0_}
                tasks_ = LC_([DC_(t0_)])
                if mode == "mlip_oc_cycle":                    # 순환 list (편기 · 순수성 둘 다 끝나야 한다)
                    loop_ = [1]
                    loop_.append(loop_)
                    cfg_["backbone"]["loop"] = loop_
                if mode == "mlip_oc_deep":                     # 순환은 아닌데 20 겹 list
                    deep_ = [0]
                    for _ in range(20):
                        deep_ = [deep_]
                    cfg_["backbone"]["deep"] = deep_
            n_load = [0]

            def _tload(fp_, *a_, **kw_):
                data_ = fp_.read() if hasattr(fp_, "read") else open(fp_, "rb").read()
                if str(fp_).endswith(("Jd.pt", "wigner_d_coefficients.pt")):
                    arr_ = np.frombuffer(data_, dtype=np.uint8).copy()
                    return {"C_l2_palette": arr_} if "wigner" in str(fp_) else [arr_]
                n_load[0] += 1
                cfg_x = copy.deepcopy(cfg_)
                if mode == "mlip_two_loads_cfg_differ" and n_load[0] == 2:
                    cfg_x["backbone"]["cutoff"] = 5.0
                parts_ = dict(model_config=cfg_x, model_state_dict={k_: v_.copy() for k_, v_ in msd_.items()},
                              ema_state_dict={k_: v_.copy() for k_, v_ in esd_.items()}, tasks_config=copy.deepcopy(tasks_))
                if mode == "mlip_plain_dict":
                    return parts_
                obj_ = use_cls(**parts_)
                if mode == "mlip_extra_attr":
                    obj_.smuggled_state_dict = {"backbone.layer.weight": msd_["backbone.layer.weight"].copy()}
                return obj_
            mods["torch"].load = _tload

            class _LiveMod:                                    # AveragedModel 꼴 — state_dict() = 'module.' 접두 + n_averaged
                def __init__(self, sd_):
                    self.sd = sd_

                def state_dict(self):
                    return dict(self.sd)

                def named_parameters(self, remove_duplicate=True):
                    for k_, v_ in self.sd.items():
                        if ".Jd_" not in k_ and k_ != "n_averaged":
                            yield k_, v_

            def _gpu(name, **kw):
                jd_p, wg_p = (os.path.join(pk, r_) for r_ in _UMA_AUX_PKG_RELPATHS)
                ck_ = mods["torch"].load(fa)
                if mode == "mlip_two_loads_cfg_differ":
                    mods["torch"].load(fa)
                mods["torch"].load(jd_p)
                mods["torch"].load(jd_p)
                mods["torch"].load(wg_p)
                get_ = (lambda f_: ck_[f_]) if isinstance(ck_, dict) else (lambda f_: getattr(ck_, f_))
                _ = get_("model_config").get("backbone")             # 설정 칸 읽기 (_build_overrides_from_settings 꼴)
                if mode == "mlip_read_both":
                    _ = get_("model_state_dict")["backbone.Jd_0"]
                if mode == "mlip_copy_untracked":                     # dict.items 뷰 직접 순회 — 읽기 추적이 못 본다 (dict.copy · dict(…) 는 잡힌다)
                    live_ = {k_: v_.copy() for k_, v_ in dict.items(get_("ema_state_dict"))}
                elif mode in ("mlip_model_src_ok", "mlip_model_read_ema_applied"):
                    msrc_ = get_("model_state_dict")
                    live_ = {k_: msrc_[k_].copy() for k_ in list(msrc_.keys())}          # model_state_dict 를 읽는다 (추적)
                    if mode == "mlip_model_read_ema_applied":                            # …넣는 값은 EMA (추적 밖)
                        live_ = {k_[len("module."):]: v_.copy() for k_, v_ in dict.items(get_("ema_state_dict")) if k_.startswith("module.")}
                else:
                    esrc_ = get_("ema_state_dict")
                    live_ = {k_: esrc_[k_].copy() for k_ in list(esrc_.keys())}
                    if mode == "mlip_rawkey_live_bare":                                  # 활성 원 키에 'module.' 이 없다
                        live_ = {(k_[len("module."):] if k_.startswith("module.") else k_): v_ for k_, v_ in live_.items()}
                if mode in ("mlip_jd32", "mlip_jd_ulp_bind", "mlip_jd16"):              # 활성 Jd 버퍼 = float64 (Jd.pt) / float32 (jd16)
                    for k_ in list(live_):
                        if ".Jd_" in k_:
                            live_[k_] = live_[k_].astype(np.float32 if mode == "mlip_jd16" else np.float64)
                    if mode == "mlip_jd_ulp_bind":
                        k1_ = next(k_ for k_ in live_ if k_.endswith("backbone.Jd_1"))
                        v1_ = live_[k1_].astype(np.float32)
                        v1_.flat[0] = np.nextafter(v1_.flat[0], np.float32(np.inf))
                        live_[k1_] = v1_.astype(np.float64)
                if mode == "mlip_jd64_diff_bind":                                        # 같은 dtype (float64) 한 ulp → 바이트 대조
                    k2_ = next(k_ for k_ in live_ if k_.endswith("backbone.Jd_2"))
                    v2_ = live_[k2_].copy()
                    v2_.flat[0] = np.nextafter(v2_.flat[0], np.inf)
                    live_[k2_] = v2_
                if mode == "mlip_nonjd64":                                               # 활성 파라미터 = float32 → 내려간다
                    for k_ in list(live_):
                        if k_.endswith("backbone.layer.bias"):
                            live_[k_] = live_[k_].astype(np.float32)
                return _types.SimpleNamespace(model=_LiveMod(live_), checkpoint_path=fa)
            mods["fairchem.core.pretrained_mlip"].get_predict_unit = _gpu

            class _FCm:
                def __init__(self, pu, **kw):
                    self.predictor = pu
            mods["fairchem.core.calculate.ase_calculator"].FAIRChemCalculator = _FCm
            pins_ = {_UMA_AUX_PKG_RELPATHS[0]: hashlib.sha256(b"jd-table-v1").hexdigest(),
                     _UMA_AUX_PKG_RELPATHS[1]: hashlib.sha256(b"wigner-table-v1").hexdigest()}
            with _patch.dict(sys.modules, mods), _patch.dict(_UMA_AUX_PKG_SHA256, pins_):
                calc_, inf_ = make_calc("uma", "cpu", "none")
            return calc_, inf_, {"cfg": cfg_, "tasks": tasks_, "msd": msd_, "esd": esd_, "oc_calls": oc_calls_}

        def _live_cast(calc_, pred_, dt_=np.float32):
            m_ = calc_.predictor.model
            for k_ in list(m_.sd):
                if pred_(k_):
                    m_.sd[k_] = m_.sd[k_].astype(dt_)

        def _is_jd(k_):
            return ".Jd_" in k_

        # 양성: 진짜 클래스 · EMA 칸 읽기 → 결박 (Jd float64 = float64 바이트) → 예측 뒤 꼴 (Jd float32) 로 봉인 전 검사 통과
        calc_m, inf_m, raw_m = _probe_mlip_loader("mlip_ok")
        ev_m = inf_m["loaded_checkpoint_evidence"]
        jd_m = ev_m.get("jd_value_rule") or []
        cont_m = ev_m.get("checkpoint_container") or {}
        want_cfg_sha = {"model_config": _canonical_pure_metadata_digest(raw_m["cfg"]),
                        "tasks_config": _canonical_pure_metadata_digest(raw_m["tasks"])}
        ck("D-2026-12-16 ②(a) make_calc UMA (진짜 MLIPInferenceCheckpoint · EMA 칸) → 충돌 0 · 결박 · 겉포장 기록 (설정 칸 sha256 = 정본 부호화) · Jd 항목 셋 (float64=float64)",
           inf_m["loaded_checkpoint_conflicts"] == [] and ev_m["weights_match"] is True
           and str(ev_m["weight_transform"]).startswith("ema_state_dict->module.state_dict:exact(")
           and ev_m["weight_param_count"] == len(raw_m["esd"])
           and cont_m.get("type") == f"{_MLIP_CKPT_MODULE}.{_MLIP_CKPT_QUALNAME}"
           and cont_m.get("weight_fields") == ["ema_state_dict", "model_state_dict"]
           and cont_m.get("config_sha256") == want_cfg_sha and cont_m.get("config_digest_method") == _MLIP_CONFIG_DIGEST_METHOD
           and cont_m.get("config_omegaconf_nodes") == {"model_config": 0, "tasks_config": 0}
           and [e["key"] for e in jd_m] == list(_JD_VALUE_RULE_KEYS) and all(e["raw_key"] == "module." + e["key"] for e in jd_m)
           and all(e["checkpoint_dtype"] == e["live_dtype"] == e["compared_dtype"] == "float64" and e["equal"] is True for e in jd_m)
           and ev_m["aux_package_loads"] == want_aux,
           (inf_m["loaded_checkpoint_conflicts"], ev_m.get("weight_transform"), cont_m, jd_m))
        v_m0, w_m0 = verify_calc_active_weights(calc_m, ev_m)
        _live_cast(calc_m, _is_jd)
        v_m1, w_m1 = verify_calc_active_weights(calc_m, ev_m)
        chk_m = ev_m.get("jd_value_rule_checks") or []
        ck("D-2026-12-16 ②(b)④ 봉인 전 검사: 평가 전 (Jd float64) 통과 → 예측 뒤 (Jd float32) 통과 · 검사 기록 2 회 (뒤 = 체크포인트 float64 · 활성 float32 · 비교 float32)",
           v_m0 and w_m0 is None and v_m1 and w_m1 is None and len(chk_m) == 2
           and [r["live_dtype"] for r in chk_m[0]] == ["float64"] * 3 and [r["compared_dtype"] for r in chk_m[0]] == ["float64"] * 3
           and [r["live_dtype"] for r in chk_m[1]] == ["float32"] * 3 and [r["compared_dtype"] for r in chk_m[1]] == ["float32"] * 3
           and [r["checkpoint_dtype"] for r in chk_m[1]] == ["float64"] * 3, (w_m0, w_m1, chk_m))
        p_m, w_pm = validate_weight_transform_evidence(ev_m)
        ck("D-2026-12-16 validate_weight_transform_evidence: jd_value_rule 항목 셋을 그대로 넘긴다",
           p_m is not None and p_m["jd_value_rule"] == jd_m, (p_m, w_pm))
        nk1 = "module.backbone.Jd_1"
        v1_ = calc_m.predictor.model.sd[nk1].copy()
        v1_.flat[0] = np.nextafter(v1_.flat[0], np.float32(np.inf))
        calc_m.predictor.model.sd[nk1] = v1_
        v_m2, w_m2 = verify_calc_active_weights(calc_m, ev_m)
        ck("⛔음성 D-2026-12-16 ②(b) 예측 뒤 Jd_1 한 원소 float32 한 ulp → 'Jd 값 규칙: backbone.Jd_1 … (float32) 로 맞춰도 값이 다름 (체크포인트 float64 · 활성 float32)' 거부",
           (not v_m2) and "Jd 값 규칙: backbone.Jd_1 이 둘 중 낮은 정밀도 (float32) 로 맞춰도 값이 다름 (체크포인트 float64 · 활성 float32)" in str(w_m2)
           and len(ev_m.get("jd_value_rule_checks") or []) == 2, w_m2)
        calc_f6, inf_f6, _ = _probe_mlip_loader("mlip_ok")
        k0_ = "module.backbone.Jd_0"
        v0_ = calc_f6.predictor.model.sd[k0_].copy()
        v0_.flat[0] = np.nextafter(v0_.flat[0], np.inf)                    # float64 그대로 한 ulp (예측 전)
        calc_f6.predictor.model.sd[k0_] = v0_
        v_f6, w_f6 = verify_calc_active_weights(calc_f6, inf_f6["loaded_checkpoint_evidence"])
        ck("⛔음성 D-2026-12-16 ②(b) 평가 전 Jd_0 float64 한 ulp (같은 dtype → 바이트) → 'Jd 값 규칙: backbone.Jd_0 … (float64) 로 맞춰도 값이 다름' 거부",
           inf_f6["loaded_checkpoint_conflicts"] == [] and (not v_f6)
           and "Jd 값 규칙: backbone.Jd_0 이 둘 중 낮은 정밀도 (float64) 로 맞춰도 값이 다름 (체크포인트 float64 · 활성 float64)" in str(w_f6), w_f6)
        calc_h6, inf_h6, _ = _probe_mlip_loader("mlip_ok")
        _live_cast(calc_h6, lambda k_: k_.endswith("backbone.Jd_0"), np.float16)   # 결박 뒤 활성 Jd_0 이 float16 (규칙의 dtype 밖)
        v_h6, w_h6 = verify_calc_active_weights(calc_h6, inf_h6["loaded_checkpoint_evidence"])
        ck("⛔음성 D-2026-12-16 ②(b) 결박 뒤 활성 Jd_0 이 float16 → 'Jd 값 규칙: backbone.Jd_0 가 규칙 밖 (… 활성 float16 …)' 거부 (값 비교로 넘기지 않음)",
           inf_h6["loaded_checkpoint_conflicts"] == [] and (not v_h6)
           and "Jd 값 규칙: backbone.Jd_0 가 규칙 밖 (체크포인트 float64 " in str(w_h6) and "활성 float16 " in str(w_h6)
           and "맞춰도 값이 다름" not in str(w_h6), w_h6)
        ck("⛔음성 agy B-P3-1 _is_pure_metadata_value: 짝 없는 UTF-16 서로게이트 (값 · 키) → 순수 아님 (지문 낼 때 UnicodeEncodeError 로 새지 않게) · 보통 글자는 그대로",
           _is_pure_metadata_value({"a": "\ud800"}) is False and _is_pure_metadata_value({"\udc00": 1}) is False
           and _is_pure_metadata_value(["x", ("\ud83d",)]) is False and _is_pure_metadata_value({"a": ["x", "ü", "\U0001f600"]}) is True)
        class _EKu(_enum.Enum):
            a = 1
        ck("⛔음성 GL R12 _has_enum_key: 맨 위 · dict 값 안 · list · tuple 안 dict 의 Enum 키 → True · Enum 은 값으로만 · 문자열 키만 → False",
           _has_enum_key({_EKu.a: 1}) is True and _has_enum_key({"x": {"y": {_EKu.a: 1}}}) is True
           and _has_enum_key({"x": [1, {"y": [{_EKu.a: 2}]}]}) is True and _has_enum_key([({_EKu.a: 0},)]) is True
           and _has_enum_key({"x": [_EKu.a, {"y": _EKu.a}], "a": 1}) is False and _has_enum_key([]) is False)
        # GL B-P2-2 (R13): float32 로 맞출 때 유한하지 않은 값 — float64 1e39 → +inf · NaN payload 뭉개짐 → float32 지문이 같아져도 '같음' 아님
        _nan64 = np.frombuffer(np.array([0x7FF8000000000001], dtype=np.uint64).tobytes(), dtype=np.float64)
        _nan32 = np.frombuffer(np.array([0x7FC00000], dtype=np.uint32).tobytes(), dtype=np.float32)
        _fin64 = np.array([[0.5, -0.0], [1e-40, 3.0]], dtype=np.float64)
        ck("⛔음성 GL B-P2-2 _float32_cast_sha (numpy): float64 1e39 (float32 로 넘침) · float32 +inf · NaN (float64 payload · float32) → None · "
           "_jd_value_rule_compare(1e39 float64, +inf float32) = 다름 · 유한 값은 float32 바이트 지문 그대로",
           _float32_cast_sha(np.array([[1e39]])) is None and _float32_cast_sha(np.array([[np.inf]], dtype=np.float32)) is None
           and _float32_cast_sha(_nan64) is None and _float32_cast_sha(_nan32) is None
           and _float32_cast_sha(_fin64) == hashlib.sha256(_fin64.astype(np.float32).tobytes()).hexdigest()
           and _jd_value_rule_compare(((1, 1), "float64", "x" * 64), _float32_cast_sha(np.array([[1e39]])),
                                      ((1, 1), "float32", "y" * 64), _float32_cast_sha(np.array([[np.inf]], dtype=np.float32))) == (False, "float32"),
           [_float32_cast_sha(np.array([[1e39]])), _float32_cast_sha(_nan64)])
        for jmode_ in ("mlip_jd_inf", "mlip_jd_nan"):
            calc_jn, inf_jn, _ = _probe_mlip_loader(jmode_)
            with np.errstate(over="ignore", invalid="ignore"):
                _live_cast(calc_jn, _is_jd)                                    # 예측 뒤 꼴 (활성 Jd float32 → +inf · NaN)
            v_jn, w_jn = verify_calc_active_weights(calc_jn, inf_jn["loaded_checkpoint_evidence"])
            ck(f"⛔음성 GL B-P2-2 ({jmode_}) 체크포인트 Jd_1 에 float32 로 못 맞추는 값 → 예측 뒤 봉인 전 검사 거부 (float32 지문이 +inf/NaN 으로 같아져도 통과 아님)",
               (not v_jn) and bool(w_jn), (inf_jn["loaded_checkpoint_conflicts"], w_jn))
        # 결박 뒤 증거의 Jd 항목을 바꾸면 (빼거나 다 지우면) 결박과 대조해 거부
        calc_e, inf_e, _ = _probe_mlip_loader("mlip_ok")
        ev_e = inf_e["loaded_checkpoint_evidence"]
        for tag_, jd_alt_ in (("한 항목 뺌", ev_e["jd_value_rule"][:2]), ("모두 뺌", [])):
            v_alt, w_alt = verify_calc_active_weights(calc_e, {**ev_e, "jd_value_rule": copy.deepcopy(jd_alt_)})
            ck(f"⛔음성 D-2026-12-16 ④ 결박 뒤 증거 jd_value_rule {tag_} → '초기 결박과 달라졌다' 거부",
               (not v_alt) and "Jd 값 규칙 기록 (jd_value_rule) 이 초기 결박과 달라졌다" in str(w_alt), w_alt)
        # 양성: model_state_dict 칸을 읽은 로더 (원 키 접두 없음)
        calc_ms, inf_ms, _ = _probe_mlip_loader("mlip_model_src_ok")
        ev_ms = inf_ms["loaded_checkpoint_evidence"]
        _live_cast(calc_ms, _is_jd)
        v_ms, w_ms = verify_calc_active_weights(calc_ms, ev_ms)
        ck("D-2026-12-16 ②(a)(b) model_state_dict 칸을 읽은 로더 → 결박 (Jd 원 키 접두 없음) · 예측 뒤 Jd float32 봉인 전 통과",
           inf_ms["loaded_checkpoint_conflicts"] == [] and str(ev_ms["weight_transform"]).startswith("model_state_dict->module.state_dict:exact(")
           and [e["raw_key"] for e in ev_ms["jd_value_rule"]] == list(_JD_VALUE_RULE_KEYS) and v_ms and w_ms is None,
           (inf_ms["loaded_checkpoint_conflicts"], ev_ms.get("weight_transform"), w_ms))
        # 양성: float32 로 저장된 Jd · 활성 float64 버퍼 (load_state_dict 값 복사 꼴)
        calc_32, inf_32, _ = _probe_mlip_loader("mlip_jd32")
        ev_32 = inf_32["loaded_checkpoint_evidence"]
        v_32a, w_32a = verify_calc_active_weights(calc_32, ev_32)
        _live_cast(calc_32, _is_jd)
        v_32b, w_32b = verify_calc_active_weights(calc_32, ev_32)
        ck("D-2026-12-16 ②(b) float32 로 저장된 Jd · 활성 float64 → 결박 (비교 float32 · 두 dtype 기록) · 평가 전 · 예측 뒤 둘 다 통과",
           inf_32["loaded_checkpoint_conflicts"] == [] and len(ev_32["jd_value_rule"]) == 3
           and all(e["checkpoint_dtype"] == "float32" and e["live_dtype"] == "float64" and e["compared_dtype"] == "float32"
                   and e["checkpoint_float32_sha256"] == e["checkpoint_sha256"] for e in ev_32["jd_value_rule"])
           and v_32a and v_32b, (inf_32["loaded_checkpoint_conflicts"], ev_32.get("jd_value_rule"), w_32a, w_32b))
        # 음성들
        _, inf_ub, _ = _probe_mlip_loader("mlip_jd_ulp_bind")
        cs_ub = inf_ub["loaded_checkpoint_conflicts"]
        ck("⛔음성 D-2026-12-16 ②(b) 결박 때 Jd_1 이 float32 한 ulp 다름 (체크포인트 float32 · 활성 float64) → Jd 문구 · 결박 거부",
           any("Jd 값 규칙: backbone.Jd_1 이 둘 중 낮은 정밀도 (float32) 로 맞춰도 값이 다름 (체크포인트 float32 · 활성 float64) — 거부" in c for c in cs_ub)
           and inf_ub["loaded_checkpoint_evidence"]["weights_match"] is False and inf_ub["loaded_checkpoint_path"] is None, cs_ub)
        _, inf_d64, _ = _probe_mlip_loader("mlip_jd64_diff_bind")
        cs_d64 = inf_d64["loaded_checkpoint_conflicts"]
        ck("⛔음성 D-2026-12-16 ②(b) 결박 때 Jd_2 가 float64 한 ulp 다름 (같은 dtype) → Jd 문구 (float64) · 결박 거부",
           any("Jd 값 규칙: backbone.Jd_2 이 둘 중 낮은 정밀도 (float64) 로 맞춰도 값이 다름 (체크포인트 float64 · 활성 float64) — 거부" in c for c in cs_d64)
           and inf_d64["loaded_checkpoint_evidence"]["weights_match"] is False, cs_d64)
        _, inf_16, _ = _probe_mlip_loader("mlip_jd16")
        cs_16 = inf_16["loaded_checkpoint_conflicts"]
        ck("⛔음성 D-2026-12-16 ②(b) float16 으로 저장된 Jd (규칙 밖 dtype) · 활성 float32 → 바이트 대조 · 일반 지문 불일치 거부 (Jd 문구 없음)",
           any("지문이 불일치" in c for c in cs_16) and not any("Jd 값 규칙" in c for c in cs_16)
           and inf_16["loaded_checkpoint_evidence"]["weights_match"] is False, cs_16)
        _, inf_n64, _ = _probe_mlip_loader("mlip_nonjd64")
        cs_n64 = inf_n64["loaded_checkpoint_conflicts"]
        ck("⛔음성 D-2026-12-16 ②(b) Jd 밖 float64 가중치가 활성에서 float32 로 내려감 → 일반 지문 불일치 거부 (Jd 규칙 안 탐)",
           any("지문이 불일치" in c for c in cs_n64) and not any("Jd 값 규칙" in c for c in cs_n64)
           and inf_n64["loaded_checkpoint_evidence"]["weights_match"] is False, cs_n64)
        calc_n6, inf_n6, _ = _probe_mlip_loader("mlip_nonjd64_live64")
        ev_n6 = inf_n6["loaded_checkpoint_evidence"]
        _live_cast(calc_n6, lambda k_: _is_jd(k_) or k_.endswith("backbone.layer.bias"))
        v_n6, w_n6 = verify_calc_active_weights(calc_n6, ev_n6)
        ck("⛔음성 D-2026-12-16 ②(b) 결박 뒤 Jd 밖 float64 가중치를 float32 로 내림 → 봉인 전 거부 ('다른 키 1 개: backbone.layer.bias (float64→float32)')",
           inf_n6["loaded_checkpoint_conflicts"] == [] and (not v_n6) and "다른 키 1 개: backbone.layer.bias (float64→float32)" in str(w_n6)
           and "Jd 값 규칙" not in str(w_n6), (inf_n6["loaded_checkpoint_conflicts"], w_n6))
        calc_j3, inf_j3, _ = _probe_mlip_loader("mlip_jd3")
        ev_j3 = inf_j3["loaded_checkpoint_evidence"]
        _live_cast(calc_j3, _is_jd)
        v_j3, w_j3 = verify_calc_active_weights(calc_j3, ev_j3)
        ck("⛔음성 D-2026-12-16 ②(b) backbone.Jd_3 (lmax 3) 은 규칙 밖 — 결박은 바이트 일치 · Jd 항목 셋뿐 · 예측 뒤 → 거부 ('다른 키 1 개: backbone.Jd_3 (float64→float32)')",
           inf_j3["loaded_checkpoint_conflicts"] == [] and [e["key"] for e in ev_j3["jd_value_rule"]] == list(_JD_VALUE_RULE_KEYS)
           and (not v_j3) and "다른 키 1 개: backbone.Jd_3 (float64→float32)" in str(w_j3), (inf_j3["loaded_checkpoint_conflicts"], w_j3))
        calc_rk, inf_rk, _ = _probe_mlip_loader("mlip_rawkey_live_bare")
        ev_rk = inf_rk["loaded_checkpoint_evidence"]
        _live_cast(calc_rk, _is_jd)
        v_rk, w_rk = verify_calc_active_weights(calc_rk, ev_rk)
        ck("⛔음성 D-2026-12-16 ②(b) 활성 원 키가 체크포인트 원 키 ('module.' 접두) 와 다름 → Jd 규칙 안 탐 (항목 0) · 예측 뒤 → 거부 (다른 키 3 개)",
           inf_rk["loaded_checkpoint_conflicts"] == [] and ev_rk["jd_value_rule"] == [] and (not v_rk) and "다른 키 3 개" in str(w_rk),
           (inf_rk["loaded_checkpoint_conflicts"], ev_rk.get("jd_value_rule"), w_rk))
        for bad_mm, want_mm, wrapper_mm in (
            ("mlip_lookalike", f"최상위 형 fake_pkg.inference.{_MLIP_CKPT_QUALNAME} 이 fairchem 패키지 ({_MLIP_CKPT_MODULE_RELPATH}) 의 "
                               f"{_MLIP_CKPT_QUALNAME} 클래스 자체가 아님", True),
            ("mlip_samefields", "최상위 형 fake_pkg.inference.InferenceCkptCopy 이 fairchem 패키지", True),
            ("mlip_unresolved", f"최상위 형 {_MLIP_CKPT_MODULE}.{_MLIP_CKPT_QUALNAME} 이 fairchem 패키지", True),
            ("mlip_rebound_attr", f"최상위 형 fake_pkg.inference.{_MLIP_CKPT_QUALNAME} 이 fairchem 패키지", True),
            ("mlip_fields5", f"최상위 형 {_MLIP_CKPT_MODULE}.{_MLIP_CKPT_QUALNAME} 이 fairchem 패키지", True),
            ("mlip_extra_attr", "MLIPInferenceCheckpoint 인스턴스 속성이 dataclass 칸 넷과 다름 (smuggled_state_dict)", True),
            ("mlip_impure_cfg", "MLIPInferenceCheckpoint 설정 칸 model_config 이 (OmegaConf 노드를 편 뒤에도) 순수 메타데이터", True),
            ("mlip_oc_obj", "MLIPInferenceCheckpoint 설정 칸 tasks_config 이 (OmegaConf 노드를 편 뒤에도) 순수 메타데이터", True),
            ("mlip_oc_lookalike", "MLIPInferenceCheckpoint 설정 칸 model_config, tasks_config 이 (OmegaConf 노드를 편 뒤에도) 순수 메타데이터", True),
            ("mlip_oc_noapi", "MLIPInferenceCheckpoint 설정 칸 model_config, tasks_config 이 (OmegaConf 노드를 편 뒤에도) 순수 메타데이터", True),
            ("mlip_oc_badapi", "MLIPInferenceCheckpoint 설정 칸 model_config, tasks_config 이 (OmegaConf 노드를 편 뒤에도) 순수 메타데이터", True),
            ("mlip_oc_raise", "MLIPInferenceCheckpoint 설정 칸 model_config 을 일반 dict · list 로 펴지 못함 (RuntimeError)", True),
            ("mlip_oc_cycle", "MLIPInferenceCheckpoint 설정 칸 model_config 을 일반 dict · list 로 펴지 못함 (순환 참조)", True),
            ("mlip_oc_deep", "MLIPInferenceCheckpoint 설정 칸 model_config 을 일반 dict · list 로 펴지 못함 (깊이 16 넘음)", True),
            ("mlip_oc_enumkey", "MLIPInferenceCheckpoint 설정 칸 tasks_config 을 일반 dict · list 로 펴지 못함 (Enum 키", True),   # GL R12
            ("mlip_read_both", "모호한 출처 거부", False),
            ("mlip_copy_untracked", "모호한 출처 거부", False),
            ("mlip_model_read_ema_applied", "지문이 불일치", False),
            ("mlip_two_loads_cfg_differ", "MLIPInferenceCheckpoint 설정 칸 지문이 서로 다름 (2 가지)", False),
        ):
            _, inf_mm, _ = _probe_mlip_loader(bad_mm)
            cs_mm = inf_mm["loaded_checkpoint_conflicts"]
            ck(f"⛔음성 D-2026-12-16 ②(a) make_calc UMA ({bad_mm}) → '{want_mm[:44]}' · 결박 없음 · 경로 없음",
               any(want_mm in c for c in cs_mm) and inf_mm["loaded_checkpoint_path"] is None
               and inf_mm["loaded_checkpoint_evidence"]["weights_match"] is False and not any(T in c for c in cs_mm)
               and (not wrapper_mm or (any(c.startswith("체크포인트 겉포장 거부 — ") for c in cs_mm)
                                        and not any("역직렬화하지 못함" in c for c in cs_mm))), cs_mm)
        calc_oc, inf_oc, raw_oc = _probe_mlip_loader("mlip_oc_ok")
        ev_oc = inf_oc["loaded_checkpoint_evidence"]
        cont_oc = ev_oc.get("checkpoint_container") or {}
        _live_cast(calc_oc, _is_jd)
        v_oc, w_oc = verify_calc_active_weights(calc_oc, ev_oc)
        ck("D-2026-12-16 ②(a) 설정 칸이 OmegaConf 노드 (dcp_to_torch_save 꼴 · model_config 안 ListConfig · tasks_config = ListConfig[DictConfig]) → "
           "펴서 지문 (= 같은 내용 일반 dict/list 지문) · 편 노드 수 기록 · to_container(resolve=False) · 결박 · 예측 뒤 봉인 전 통과",
           inf_oc["loaded_checkpoint_conflicts"] == [] and ev_oc["weights_match"] is True
           and cont_oc.get("config_sha256") == want_cfg_sha and cont_oc.get("config_omegaconf_nodes") == {"model_config": 1, "tasks_config": 1}
           and bool(raw_oc["oc_calls"]) and all(c_["resolve"] is False for c_ in raw_oc["oc_calls"])
           and [c_["enum_to_str"] for c_ in raw_oc["oc_calls"]] == [False, True] * (len(raw_oc["oc_calls"]) // 2)   # GL R12: Enum 키 확인 (False) → 펴기 (True)
           and v_oc and w_oc is None, (inf_oc["loaded_checkpoint_conflicts"], cont_oc, raw_oc["oc_calls"], w_oc))
        _, inf_v, _ = _probe_mlip_loader("mlip_ok", fc_version="2.20.0")
        cs_v = inf_v["loaded_checkpoint_conflicts"]
        ck("⛔음성 D-2026-12-16 ① fairchem-core 판 2.20.0 → '판 2.20.0 ≠ 2.21.0' 단독 충돌 · 결박 없음",
           len(cs_v) == 1 and cs_v[0].startswith("fairchem-core 판 2.20.0 ≠ 2.21.0") and inf_v["loaded_checkpoint_path"] is None
           and inf_v["loaded_checkpoint_evidence"]["weights_match"] is False, cs_v)
        _, inf_vp, _ = _probe_mlip_loader("mlip_ok", fc_version=os.path.join(T, "evil", "2.21.0"))
        cs_vp = inf_vp["loaded_checkpoint_conflicts"]
        ck("⛔음성 D-2026-12-16 ① 판 문자열이 경로 꼴 → 거부 · 문구에 절대 경로 없음 (식별자만)",
           len(cs_vp) == 1 and "≠ 2.21.0" in cs_vp[0] and not any(T in c for c in cs_vp) and "/" not in cs_vp[0].split(" ≠ ")[0], cs_vp)
        calc_pd, inf_pd, _ = _probe_mlip_loader("mlip_plain_dict")
        ev_pd = inf_pd["loaded_checkpoint_evidence"]
        _live_cast(calc_pd, _is_jd)
        v_pd, w_pd = verify_calc_active_weights(calc_pd, ev_pd)
        ck("D-2026-12-16 일반 dict 최상위 (같은 칸 이름) → 지금까지 dict 경로로 결박 (겉포장 기록 없음 · Jd 항목 0) · 예측 뒤 Jd float32 → 바이트 대조 거부 (다른 키 3 개)",
           inf_pd["loaded_checkpoint_conflicts"] == [] and ev_pd["weights_match"] is True and ev_pd["checkpoint_container"] is None
           and ev_pd["jd_value_rule"] == [] and (not v_pd) and "다른 키 3 개" in str(w_pd), (inf_pd["loaded_checkpoint_conflicts"], w_pd))
        _, inf_pdv, _ = _probe_mlip_loader("mlip_plain_dict", fc_version="test")
        cs_pdv = inf_pdv["loaded_checkpoint_conflicts"]
        ck("⛔음성 D-2026-12-16 ① 일반 dict 최상위도 판 ≠ 2.21.0 이면 거부 (단독 충돌)",
           len(cs_pdv) == 1 and cs_pdv[0].startswith("fairchem-core 판 test ≠ 2.21.0") and inf_pdv["loaded_checkpoint_path"] is None, cs_pdv)
        # validate_weight_transform_evidence: jd_value_rule 형식 음성 (봉인 전 검사의 문지기)
        e0 = jd_m[0]
        ev_sp_ok = _probe_uma_loader("state_dict_weights")[1]["loaded_checkpoint_evidence"]
        for tag_, ev_bad, want_bad in (
            ("Jd_3 키", {**ev_m, "jd_value_rule": [dict(e0, key="backbone.Jd_3", raw_key="module.backbone.Jd_3")]}, "Jd 세 키 밖이거나 중복"),
            ("중복 키", {**ev_m, "jd_value_rule": [e0, dict(e0)]}, "Jd 세 키 밖이거나 중복"),
            ("원 키 접두 틀림", {**ev_m, "jd_value_rule": [dict(e0, raw_key="backbone.Jd_0")]}, "칸의 정해진 꼴이 아님"),
            ("float16", {**ev_m, "jd_value_rule": [dict(e0, live_dtype="float16", compared_dtype="float16")]}, "float32 · float64 밖"),
            ("비교 dtype 이 높은 정밀도", {**ev_m, "jd_value_rule": [dict(e0, live_dtype="float32", compared_dtype="float64")]}, "낮은 정밀도가 아님"),
            ("equal False", {**ev_m, "jd_value_rule": [dict(e0, equal=False)]}, "같지 않은 항목"),
            ("칸 더 붙음", {**ev_m, "jd_value_rule": [dict(e0, note="x")]}, "항목 칸 형식 오류"),
            ("모양 bool", {**ev_m, "jd_value_rule": [dict(e0, shape=[True, 1])]}, "모양 형식 오류"),
            ("지문 형식", {**ev_m, "jd_value_rule": [dict(e0, checkpoint_sha256="Z" * 64)]}, "지문 형식 오류"),
            ("float32 체크포인트 두 지문 다름", {**ev_m, "jd_value_rule": [dict(e0, checkpoint_dtype="float32", live_dtype="float32", compared_dtype="float32")]},
             "두 지문이 다름"),
            ("목록 아님", {**ev_m, "jd_value_rule": {"backbone.Jd_0": e0}}, "목록만 허용"),
            ("state_dict 칸", {**ev_m, "weight_transform": ev_m["weight_transform"].replace("ema_state_dict->", "state_dict->", 1)},
             "model_state_dict/ema_state_dict → module.state_dict:exact 결박에서만"),
            ("strip 규칙", {**ev_m, "weight_transform": "ema_state_dict->module.state_dict:strip_ckpt_prefix(model.)+strip(module.,_orig_mod.)"},
             "model_state_dict/ema_state_dict → module.state_dict:exact 결박에서만"),
            ("single_param", {**ev_sp_ok, "jd_value_rule": [e0]}, "single_param 변환에서 jd_value_rule 은 비어 있어야 한다"),
        ):
            p_b, w_b = validate_weight_transform_evidence(ev_bad)
            ck(f"⛔음성 D-2026-12-16 validate jd_value_rule ({tag_}) → 거부", p_b is None and want_bad in str(w_b), (p_b, w_b))
        # FY P0-1 양성: dual_control · dual_bare_control · full_pair_control 모두 state_dict 2키 매칭 (norm.running_mean 제외 금지)
        for fy_ok_m, want_extra in (
            ("dual_control", ["runtime_buf"]),
            ("dual_bare_control", []),
            ("full_pair_control", ["runtime_buf"]),
        ):
            calc_fy, inf_fy, sha_fy = _probe_uma_loader(fy_ok_m)
            ev_fy = inf_fy["loaded_checkpoint_evidence"]
            v_fy_ok, v_fy_why = verify_calc_active_weights(calc_fy, ev_fy)
            ck(f"FY P0-1 make_calc UMA ({fy_ok_m}) state_dict 2키 매칭 · extra={want_extra}",
               inf_fy["loaded_checkpoint_conflicts"] == [] and inf_fy["loaded_checkpoint_sha256"] == sha_fy
               and ev_fy["weights_match"] is True and ev_fy["weight_param_count"] == 2
               and ev_fy["checkpoint_weight_key_count"] == 2 and ev_fy["extra_live_buffer_keys"] == want_extra
               and str(ev_fy["weight_transform"]).startswith("state_dict->module.state_dict:")
               and v_fy_ok and v_fy_why is None, (ev_fy, v_fy_why))
        # FY P0-1 직접 단위 검사: accessed_snaps 없어도 다른 체크포인트 사전 키(norm.running_mean)는 extra_live_buffer_keys 제외 금지
        sp_a = _tensor_spec(np.asarray([0.0], dtype=np.float32))
        sp_b = _tensor_spec(np.asarray([3.0], dtype=np.float32))
        wp_noacc = _match_weights_binding(
            {"ema_state_dict": {"head_a.weight": sp_a}, "state_dict": {"head_a.weight": sp_a, "norm.running_mean": sp_b}},
            {"kind": "module", "owner_path": "calc.predictor.model", "owner_obj": object(),
             "state_dict": {"head_a.weight": sp_a, "norm.running_mean": sp_a, "runtime_buf": sp_b},
             "param_keys": frozenset(["head_a.weight"])},
        )
        ck("⛔음성 FY P0-1 accessed_snaps 미관측 시에도 ema_state_dict 폴백으로 norm.running_mean 은닉 금지",
           wp_noacc["weights_match"] is False and wp_noacc["weight_transform"] is None, wp_noacc)
        # FY P0-2: pre-eval 성공 후 model.state_dict() 예외 발생 시 predictor.state_dict 콜러블 폴백 금지 + 소유 객체 교체/출처 변경 거부
        calc_int, inf_int, _ = _probe_uma_loader("intermittent_saved_callable")
        ev_int = inf_int["loaded_checkpoint_evidence"]
        v_pre_ok, v_pre_why = verify_calc_active_weights(calc_int, ev_int)
        calc_int.predictor.model.fail_now = True
        v_post_ok, v_post_why = verify_calc_active_weights(calc_int, ev_int)
        ck("⛔음성 FY P0-2 평가 후 활성 model.state_dict() 실패 → 백업 predictor.state_dict 콜러블 폴백 거부",
           v_pre_ok and v_pre_why is None and (not v_post_ok) and bool(v_post_why), (v_pre_ok, v_post_ok, v_post_why))
        calc_sw, inf_sw, _ = _probe_uma_loader("dual_bare_control")
        ev_sw = inf_sw["loaded_checkpoint_evidence"]
        ev_sw_alt = {**ev_sw, "weight_transform": ev_sw["weight_transform"].replace("state_dict->", "ema_state_dict->", 1)}
        v_sw_src_ok, _ = verify_calc_active_weights(calc_sw, ev_sw_alt)
        ck("⛔음성 FY P0-1 평가 전·봉인 직전 사이 체크포인트 사전 출처(weight_transform) 전환 거부", not v_sw_src_ok)
        old_m_sw = calc_sw.predictor.model
        class _CloneMod:
            def state_dict(self):
                return old_m_sw.state_dict()
            def named_parameters(self, remove_duplicate=True):
                return old_m_sw.named_parameters(remove_duplicate=remove_duplicate)
        calc_sw.predictor.model = _CloneMod()
        v_sw_obj_ok, _ = verify_calc_active_weights(calc_sw, ev_sw)
        ck("⛔음성 FY P0-2 평가 전·봉인 직전 사이 활성 모델 소유 객체 교체 거부", not v_sw_obj_ok)
        # GB P0-1 양성: 루트/중첩 _extra_state 포함 전체 state_dict + 작은 EMA → state_dict 2키 매칭 (EMA 폴백 금지)
        for gb_rich_m in ("rich_root_control", "rich_nested_control"):
            calc_r, inf_r, sha_r = _probe_uma_loader(gb_rich_m)
            ev_r = inf_r["loaded_checkpoint_evidence"]
            v_r_ok, v_r_why = verify_calc_active_weights(calc_r, ev_r)
            ck(f"GB P0-1 make_calc UMA ({gb_rich_m}) _extra_state 허용 · state_dict 2키 매칭 · extra=['runtime_buf']",
               inf_r["loaded_checkpoint_conflicts"] == [] and inf_r["loaded_checkpoint_sha256"] == sha_r
               and ev_r["weights_match"] is True and ev_r["weight_param_count"] == 2
               and ev_r["checkpoint_weight_key_count"] == 2 and ev_r["extra_live_buffer_keys"] == ["runtime_buf"]
               and str(ev_r["weight_transform"]).startswith("state_dict->module.state_dict:")
               and v_r_ok and v_r_why is None, (ev_r, v_r_why))
        # GB P0-1 음성: _extra_state 포함 버퍼 불일치 · 충돌 · 미해석 컨테이너 접근 · 텐서 없는 _extra_state 단독 모두 거부
        for gb_bad_p01 in ("rich_root_mismatch", "rich_nested_mismatch", "rich_extra_collision",
                           "unparseable_accessed_with_ema", "only_extra_state_no_tensors"):
            _, inf_gb1, _ = _probe_uma_loader(gb_bad_p01)
            ev_gb1 = inf_gb1["loaded_checkpoint_evidence"]
            ck(f"⛔음성 GB P0-1 make_calc UMA ({gb_bad_p01}) → EMA 폴백 차단 · 충돌 기록 · weights_match=False",
               bool(inf_gb1["loaded_checkpoint_conflicts"]) and inf_gb1["loaded_checkpoint_path"] is None
               and ev_gb1["successful_loads"] == 0 and ev_gb1["weights_match"] is False,
               inf_gb1.get("loaded_checkpoint_conflicts"))
        # GB P0-1 직접 단위 검사: 미해석 state_dict 의 원시 텐서 키(norm.running_mean)가 raw_tensor_keys 로 수집되어 EMA 은닉 차단
        raw_unparsed_res = {
            "state_dict": {"head_a.weight": np.asarray([0.0], dtype=np.float32),
                           "norm.running_mean": np.asarray([3.0], dtype=np.float32),
                           "unknown_blob": {"x": 1}},
            "ema_state_dict": {"head_a.weight": np.asarray([0.0], dtype=np.float32)},
        }
        insp_u = _inspect_checkpoint_load_result(raw_unparsed_res)
        wp_raw_forbid = _match_weights_binding(
            insp_u["snapshots"],
            {"kind": "module", "owner_path": "calc.predictor.model", "owner_obj": object(),
             "state_dict": {"head_a.weight": sp_a, "norm.running_mean": sp_a, "runtime_buf": sp_b},
             "param_keys": frozenset(["head_a.weight"])},
            extra_ckpt_norm_keys=insp_u["raw_tensor_keys"],
        )
        ck("⛔음성 GB P0-1 미해석 state_dict 원시 텐서 키 수집 → accessed_snaps 없어도 EMA 폴백으로 norm.running_mean 은닉 금지",
           "norm.running_mean" in insp_u["raw_tensor_keys"] and "state_dict" in insp_u["unparsed_containers"]
           and wp_raw_forbid["weights_match"] is False, (insp_u, wp_raw_forbid))
        # GB P0-2 양성: alias · unit_only · legacy(predictor.state_dict + predict_unit.model) → 단일 활성 모델 module.state_dict 매칭
        for gb_ok_p02 in ("gb_alias_control", "gb_unit_control", "gb_legacy_control"):
            calc_g2, inf_g2, sha_g2 = _probe_uma_loader(gb_ok_p02)
            ev_g2 = inf_g2["loaded_checkpoint_evidence"]
            v_g2_ok, v_g2_why = verify_calc_active_weights(calc_g2, ev_g2)
            ck(f"GB P0-2 make_calc UMA ({gb_ok_p02}) 단일 활성 모델 검증 · module.state_dict 2키 매칭",
               inf_g2["loaded_checkpoint_conflicts"] == [] and inf_g2["loaded_checkpoint_sha256"] == sha_g2
               and ev_g2["weights_match"] is True and ev_g2["weight_param_count"] == 2
               and ev_g2["weight_transform"] == "state_dict->module.state_dict:exact(strip=module.,_orig_mod.)"
               and v_g2_ok and v_g2_why is None, (ev_g2, v_g2_why))
        # GB P0-2 음성: alias/unit/legacy 불일치 · split(이중 모델 control/mismatch) · prop(선언 속성 AttributeError control/mismatch) 모두 거부
        for gb_bad_p02 in ("gb_alias_mismatch", "gb_unit_mismatch", "gb_legacy_mismatch",
                           "gb_split_control", "gb_split_mismatch", "gb_prop_control", "gb_prop_mismatch"):
            _, inf_gb2, _ = _probe_uma_loader(gb_bad_p02)
            ev_gb2 = inf_gb2["loaded_checkpoint_evidence"]
            ck(f"⛔음성 GB P0-2 make_calc UMA ({gb_bad_p02}) → 충돌 기록 · loaded_checkpoint_path=None · weights_match=False",
               bool(inf_gb2["loaded_checkpoint_conflicts"]) and inf_gb2["loaded_checkpoint_path"] is None
               and ev_gb2["successful_loads"] == 0 and ev_gb2["weights_match"] is False,
               inf_gb2.get("loaded_checkpoint_conflicts"))
        # GB P0-2 봉인 직전 변조: 평가 중 split 모델 주입 / 선언 model 속성 AttributeError 주입 / 이중 폴백 소유자 거부
        calc_u_inj, inf_u_inj, _ = _probe_uma_loader("gb_unit_control")
        ev_u_inj = inf_u_inj["loaded_checkpoint_evidence"]
        v_u_pre, _ = verify_calc_active_weights(calc_u_inj, ev_u_inj)
        class _ShadowInj:
            def state_dict(self):
                return calc_u_inj.predict_unit.model.state_dict()
            def named_parameters(self, remove_duplicate=True):
                return calc_u_inj.predict_unit.model.named_parameters(remove_duplicate=remove_duplicate)
        calc_u_inj.predictor = _types.SimpleNamespace(model=_ShadowInj())
        v_u_post, _ = verify_calc_active_weights(calc_u_inj, ev_u_inj)
        ck("⛔음성 GB P0-2 평가 후 predictor.model 별개 객체(split) 주입 → verify_calc_active_weights 거부",
           v_u_pre and (not v_u_post))
        calc_l_inj, inf_l_inj, _ = _probe_uma_loader("gb_legacy_control")
        ev_l_inj = inf_l_inj["loaded_checkpoint_evidence"]
        v_l_pre, _ = verify_calc_active_weights(calc_l_inj, ev_l_inj)
        class _LazyPost:
            state_dict = calc_l_inj.predictor.state_dict
            @property
            def model(self):
                raise AttributeError("active state not exposed after eval")
        calc_l_inj.predictor = _LazyPost()
        v_l_post, _ = verify_calc_active_weights(calc_l_inj, ev_l_inj)
        ck("⛔음성 GB P0-2 평가 후 predictor.model 선언 속성 AttributeError 주입 → verify_calc_active_weights 거부",
           v_l_pre and (not v_l_post))
        dual_fb_calc = _types.SimpleNamespace(
            predictor=_types.SimpleNamespace(state_dict={"head_a.weight": np.asarray([0.0], dtype=np.float32)}),
            predict_unit=_types.SimpleNamespace(state_dict={"head_a.weight": np.asarray([0.0], dtype=np.float32)}),
        )
        ck("⛔음성 GB P0-2 predictor/predict_unit 이중 폴백 state_dict 소유자 충돌 → _extract_active_model_weights None",
           _extract_active_model_weights(dual_fb_calc) is None)
        # GE P0-1 & P0-2 단위 자가시험 (허용 컨테이너·순수 메타데이터·읽기 수준 선택 증명·선언 속성 __getattr__ 위임 차단)
        def _probe_ge_case(ge_mode):
            import types as _gt
            from unittest.mock import patch as _gpatch
            ga = os.path.join(T, f"ge_{ge_mode}.pt")
            arr_ge = np.asarray([0.0, 3.0], dtype=np.float32)
            open(ga, "wb").write(arr_ge.tobytes())
            gmods = {n_: _gt.ModuleType(n_) for n_ in (
                "torch", "fairchem", "fairchem.core", "fairchem.core.pretrained_mlip",
                "fairchem.core.calculate", "fairchem.core.calculate.ase_calculator",
            )}
            for n_ in list(gmods):
                if "." in n_:
                    par_, ch_ = n_.rsplit(".", 1)
                    setattr(gmods[par_], ch_, gmods[n_])
            gmods["fairchem.core"].__version__ = "2.21.0"   # D-2026-12-16: 판이 2.21.0 이 아니면 UMA 결박 거부
            gmods["torch"].__version__ = "test"
            gmods["torch"].version = _gt.SimpleNamespace(cuda=None)
            g_fb = []
            def _gtload(fp_):
                raw_ = np.frombuffer(open(fp_, "rb").read(), dtype=np.float32).copy()
                a_, b_ = raw_[:1].copy(), raw_[1:].copy()
                k_a, k_b = "head_a.weight", "norm.running_mean"
                tiny_ = {k_a: a_.copy()}
                if ge_mode == "nested_model":
                    return {"model": {"state_dict": {k_a: a_, k_b: b_}}, "ema_state_dict": tiny_}
                if ge_mode == "object_model":
                    return _gt.SimpleNamespace(model={"state_dict": {k_a: a_, k_b: b_}}, ema_state_dict=tiny_)
                if ge_mode == "mapping_model":
                    return {"model": collections.UserDict({k_a: a_, k_b: b_}), "ema_state_dict": tiny_}
                if ge_mode == "flat_bad":
                    return {"model": {k_a: a_, k_b: b_, "notes": {"version": 1}}, "ema_state_dict": tiny_}
                if ge_mode in ("peek_clone_ok", "peek_clone_mismatch"):
                    return {"state_dict": {k_a: a_, k_b: b_}, "ema_state_dict": {k_a: a_.copy(), k_b: a_.copy()}}
                if ge_mode == "peek_bad":
                    return {"state_dict": {k_a: a_, k_b: b_, "unparseable": True}, "ema_state_dict": {k_a: a_.copy(), k_b: a_.copy()}}
                if ge_mode == "nested_dict":
                    return {"state_dict": {k_a: a_, "norm._extra_state": {"version": 1, "running_mean": b_}}, "ema_state_dict": tiny_}
                if ge_mode in ("root_tensor_ok", "root_tensor_mismatch"):
                    return {"state_dict": {k_a: a_, "_extra_state": b_}, "ema_state_dict": tiny_}
                if ge_mode in ("nested_tensor_ok", "nested_tensor_mismatch"):
                    return {"state_dict": {k_a: a_, "norm._extra_state": b_}, "ema_state_dict": tiny_}
                if ge_mode in ("wrapped_ok", "wrapped_mismatch"):
                    return {"state_dict": {k_a: a_, "module._orig_mod." + k_b: b_}, "ema_state_dict": tiny_}
                if ge_mode == "ordered_ok":
                    return collections.OrderedDict([
                        ("state_dict", collections.OrderedDict([
                            (k_a, a_), (k_b, b_),
                            ("_metadata", {"module": {"version": 1}}),
                            ("norm._extra_state", {"version": 1}),
                        ])),
                        ("ema_state_dict", tiny_),
                    ])
                return {"state_dict": {k_a: a_, "head_b.weight": b_}}
            gmods["torch"].load = _gtload
            def _ggpu(name, **kw):
                ck_ = gmods["torch"].load(ga)
                k_a, k_b = "head_a.weight", "norm.running_mean"
                if ge_mode == "nested_model":
                    sd_ = ck_["model"]["state_dict"]
                elif ge_mode == "object_model":
                    sd_ = ck_.model["state_dict"]
                elif ge_mode in ("mapping_model", "flat_bad"):
                    sd_ = ck_["model"]
                elif ge_mode in ("peek_clone_ok", "peek_clone_mismatch", "peek_bad"):
                    assert ck_.get("ema_state_dict") is not None
                    sd_ = dict(ck_)["state_dict"]
                else:
                    sd_ = ck_["state_dict"]
                va_ = sd_[k_a].copy()
                if ge_mode == "nested_dict":
                    vb_ = sd_["norm._extra_state"]["running_mean"].copy()
                elif ge_mode in ("root_tensor_ok", "root_tensor_mismatch"):
                    vb_ = sd_["_extra_state"].copy()
                elif ge_mode in ("nested_tensor_ok", "nested_tensor_mismatch"):
                    vb_ = sd_["norm._extra_state"].copy()
                elif ge_mode in ("wrapped_ok", "wrapped_mismatch"):
                    vb_ = sd_["module._orig_mod." + k_b].copy()
                elif ge_mode in ("prop_proxy", "state_proxy_none", "state_proxy_late", "six_ok"):
                    vb_ = sd_["head_b.weight"].copy()
                else:
                    vb_ = sd_[k_b].copy()
                if ge_mode.endswith("_mismatch") or ge_mode in ("nested_model", "object_model", "mapping_model", "flat_bad", "peek_bad", "nested_dict"):
                    vb_[:] = va_
                class _GMod:
                    def __init__(self, a0, b0):
                        self.a = a0
                        self.b = b0
                        self.fail_prop = (ge_mode == "state_proxy_none")
                    def _base_sd(self):
                        if ge_mode == "nested_dict":
                            return {k_a: self.a, "norm._extra_state": {"version": 1, "running_mean": self.b}, "runtime_buf": np.ones(1, dtype=np.float32)}
                        if ge_mode in ("root_tensor_ok", "root_tensor_mismatch"):
                            return {k_a: self.a, "_extra_state": self.b, "runtime_buf": np.ones(1, dtype=np.float32)}
                        if ge_mode in ("nested_tensor_ok", "nested_tensor_mismatch"):
                            return {k_a: self.a, "norm._extra_state": self.b, "runtime_buf": np.ones(1, dtype=np.float32)}
                        if ge_mode in ("prop_proxy", "state_proxy_none", "state_proxy_late", "six_ok"):
                            return {k_a: self.a, "head_b.weight": self.b}
                        return {k_a: self.a, k_b: self.b, "runtime_buf": np.ones(1, dtype=np.float32)}
                    def state_dict(self):
                        return self._base_sd()
                    def named_parameters(self, remove_duplicate=True):
                        yield k_a, self.a
                        if ge_mode in ("prop_proxy", "state_proxy_none", "state_proxy_late", "six_ok"):
                            yield "head_b.weight", self.b
                saved_copy_ = {k_a: va_.copy(), "head_b.weight": vb_.copy()}
                if ge_mode in ("state_proxy_none", "state_proxy_late"):
                    saved_ns_ = _gt.SimpleNamespace(state_dict=lambda: saved_copy_)
                    class _GProxyMod(_GMod):
                        @property
                        def state_dict(self):
                            if self.fail_prop:
                                raise AttributeError("live state unavailable")
                            return self._base_sd
                        def __getattr__(self, attr):
                            if attr == "state_dict":
                                g_fb.append(attr)
                            return getattr(saved_ns_, attr)
                    gm_ = _GProxyMod(va_, vb_)
                else:
                    gm_ = _GMod(va_, vb_)
                return _gt.SimpleNamespace(checkpoint_path=ga, model=gm_, saved=saved_copy_)
            gmods["fairchem.core.pretrained_mlip"].get_predict_unit = _ggpu
            class _GFC:
                def __init__(self, pu, **kw):
                    if ge_mode == "prop_proxy":
                        class _GLazyProxy:
                            state_dict = pu.saved
                            active = pu.model
                            @property
                            def model(self):
                                raise AttributeError("active state unavailable")
                            def __getattr__(self, attr):
                                if attr == "model":
                                    g_fb.append(attr)
                                    return None
                                raise AttributeError(attr)
                        self.predictor = _GLazyProxy()
                    elif ge_mode == "six_ok":
                        self.predictor = pu
                        self.predict_unit = pu
                        pu.module = self.model = self.module = pu.model
                    else:
                        self.predictor = pu
            gmods["fairchem.core.calculate.ase_calculator"].FAIRChemCalculator = _GFC
            with _gpatch.dict(sys.modules, gmods):
                gc_, ginf_ = make_calc("uma", "cpu", "none")
            return gc_, ginf_, _sha(ga), g_fb

        for ge_ok in ("peek_clone_ok", "ordered_ok", "root_tensor_ok", "nested_tensor_ok", "wrapped_ok", "six_ok"):
            gc_ok, gi_ok, gsha_ok, gfb_ok = _probe_ge_case(ge_ok)
            gev_ok = gi_ok["loaded_checkpoint_evidence"]
            gv_ok, gv_why = verify_calc_active_weights(gc_ok, gev_ok)
            ck(f"GE P0-1/P0-2 양성 ({ge_ok}) → state_dict 2키 매칭 · pre-seal 통과",
               gi_ok["loaded_checkpoint_conflicts"] == [] and gi_ok["loaded_checkpoint_sha256"] == gsha_ok
               and gev_ok["weights_match"] is True and gev_ok["weight_param_count"] == 2
               and str(gev_ok["weight_transform"]).startswith("state_dict->module.state_dict:")
               and gv_ok and gv_why is None and not gfb_ok, (gev_ok, gv_why))
        for ge_late in ("root_tensor_ok", "nested_tensor_ok", "wrapped_ok"):
            gc_l, gi_l, _, _ = _probe_ge_case(ge_late)
            gev_l = gi_l["loaded_checkpoint_evidence"]
            gc_l.predictor.model.b[:] = gc_l.predictor.model.a
            gv_l, _ = verify_calc_active_weights(gc_l, gev_l)
            ck(f"⛔음성 GE P0-1 ({ge_late}) 평가 중 변조 → verify_calc_active_weights 거부", not gv_l)
        gc_md, gi_md, _, _ = _probe_ge_case("ordered_ok")
        gev_md = gi_md["loaded_checkpoint_evidence"]
        _orig_sd_md = gc_md.predictor.model.state_dict
        gc_md.predictor.model.state_dict = lambda: {**_orig_sd_md(), "norm._extra_state": {"version": 1, "buf": np.ones(1, dtype=np.float32)}}
        gv_md, _ = verify_calc_active_weights(gc_md, gev_md)
        ck("⛔음성 GE P0-1 라이브 state_dict _extra_state 사전 내부 텐서 주입 → verify_calc_active_weights 거부", not gv_md)
        for ge_bad in ("nested_model", "object_model", "mapping_model", "flat_bad",
                       "peek_clone_mismatch", "peek_bad", "nested_dict",
                       "root_tensor_mismatch", "nested_tensor_mismatch", "wrapped_mismatch",
                       "prop_proxy", "state_proxy_none"):
            _, gi_b, _, gfb_b = _probe_ge_case(ge_bad)
            gev_b = gi_b["loaded_checkpoint_evidence"]
            ck(f"⛔음성 GE P0-1/P0-2 ({ge_bad}) → 충돌 기록 · weights_match=False · __getattr__ 폴백 0",
               bool(gi_b["loaded_checkpoint_conflicts"]) and gi_b["loaded_checkpoint_path"] is None
               and gev_b["successful_loads"] == 0 and gev_b["weights_match"] is False and not gfb_b,
               (gi_b.get("loaded_checkpoint_conflicts"), gfb_b))
        gc_sp, gi_sp, _, gfb_sp = _probe_ge_case("state_proxy_late")
        gev_sp = gi_sp["loaded_checkpoint_evidence"]
        gv_sp_pre, _ = verify_calc_active_weights(gc_sp, gev_sp)
        gc_sp.predictor.model.b[:] = gc_sp.predictor.model.a
        gc_sp.predictor.model.fail_prop = True
        gv_sp_post, _ = verify_calc_active_weights(gc_sp, gev_sp)
        ck("⛔음성 GE P0-2 state_proxy_late 선언 state_dict 프로퍼티 AttributeError → __getattr__ 위임 차단 · 거부",
           gv_sp_pre and (not gv_sp_post) and len(gfb_sp) == 0, (gv_sp_pre, gv_sp_post, gfb_sp))
        # GH P0-1 & P2: 최상위 형식·OrderedDict 속성·내부 판독 출처·_extra_state 버퍼 제외·루트 ndarray 통일
        def _probe_gh_case(gh_mode):
            import types as _ht
            from unittest.mock import patch as _hpatch
            ha = os.path.join(T, f"gh_{gh_mode}.pt")
            raw_h = np.asarray([1.25, 3.75], dtype=np.float32)
            open(ha, "wb").write(raw_h.tobytes())
            hmods = {}
            for n_ in ("fairchem", "fairchem.core", "fairchem.core.pretrained_mlip",
                       "fairchem.core.calculate", "fairchem.core.calculate.ase_calculator", "torch"):
                hmods[n_] = _ht.ModuleType(n_)
                if "." in n_:
                    par_, ch_ = n_.rsplit(".", 1)
                    setattr(hmods[par_], ch_, hmods[n_])
            hmods["fairchem.core"].__version__ = "2.21.0"   # D-2026-12-16: 판이 2.21.0 이 아니면 UMA 결박 거부
            hmods["torch"].__version__ = "test"
            hmods["torch"].version = _ht.SimpleNamespace(cuda=None)
            k_a, k_b, k_es = "head_a.weight", "norm.running_mean", "norm._extra_state"
            def _htload(fp_):
                arr_ = np.frombuffer(open(fp_, "rb").read(), dtype=np.float32).copy()
                a_, b_ = arr_[:1].copy(), arr_[1:].copy()
                first_ = {k_a: a_, k_b: b_}
                one_ = {k_a: a_}
                side_ = {"running_mean": b_}
                ema_ = {k_a: a_.copy()}
                if gh_mode in ("alt_mismatch", "alt_inner_mismatch", "alt_meta_mismatch"):
                    if gh_mode == "alt_meta_mismatch":
                        ema_["_metadata"] = {"version": 1}
                    return {"weights": first_, "ema_state_dict": ema_}
                if gh_mode == "mixed_root":
                    return {**first_, "ema_state_dict": ema_}
                if gh_mode == "mixed_alias":
                    return {"root_state_dict": first_, "ema_state_dict": ema_}
                if gh_mode == "bulk":
                    return {"state_dict": first_, "ema_state_dict": {k_a: a_.copy(), k_b: a_.copy()}}
                if gh_mode == "outer_extra":
                    return {"state_dict": one_, "_extra_state": side_}
                if gh_mode == "outer_direct":
                    return {"state_dict": one_, "_extra_state": b_}
                if gh_mode == "outer_meta":
                    return {"state_dict": one_, "_metadata": side_}
                if gh_mode == "outer_attr":
                    od_ = collections.OrderedDict(state_dict=one_)
                    od_._metadata = side_
                    return od_
                if gh_mode == "outer_unknown":
                    return {"state_dict": one_, "auxiliary": side_}
                if gh_mode == "outer_unknown_pure":
                    return {"state_dict": first_, "auxiliary": {"version": 1}}
                if gh_mode == "inner_ordered":
                    ins_ = collections.OrderedDict(version=1)
                    ins_._metadata = side_
                    return {"state_dict": {k_a: a_, "_extra_state": ins_}}
                if gh_mode == "empty_ordered_attr":
                    emp_ = collections.OrderedDict()
                    emp_._metadata = side_
                    return {"state_dict": one_, "ema_state_dict": emp_}
                if gh_mode in ("pure_none", "pure_mismatch", "lateextra_mismatch", "lateextra_late", "always_list_late"):
                    return {"state_dict": {k_a: a_, k_es: b_.tolist()}}
                if gh_mode == "config_meta_ok":
                    return {
                        "state_dict": first_,
                        "config": {"arch": "uma", "cutoff": 6.0},
                        "model_config": {"layers": 4},
                        "tasks_config": {"omat": {"active": True}},
                        "epoch": 5,
                        "step": 1000,
                        "version": 1,
                    }
                if gh_mode in ("root_array_none", "root_array_mismatch", "root_array_late"):
                    return first_
                if gh_mode == "root_ordered_pure_meta_ok":
                    od_ = collections.OrderedDict(first_)
                    od_._metadata = {"": {"version": 1}}
                    return od_
                if gh_mode == "root_ordered_bad_attr":
                    od_ = collections.OrderedDict(one_)
                    od_._metadata = side_
                    return od_
                return {"state_dict": first_}
            hmods["torch"].load = _htload
            def _hgpu(name, **kw):
                ck_ = hmods["torch"].load(ha)
                if gh_mode in ("alt_mismatch", "alt_inner_mismatch", "alt_meta_mismatch"):
                    assert ck_.get("ema_state_dict") is not None
                    if gh_mode == "alt_inner_mismatch":
                        assert ck_["ema_state_dict"][k_a].shape == (1,)
                    if gh_mode == "alt_meta_mismatch":
                        assert ck_["ema_state_dict"].get("_metadata")
                    sd_ = ck_["weights"]
                elif gh_mode == "mixed_root":
                    assert ck_.get("ema_state_dict") is not None
                    sd_ = {k_a: ck_[k_a], k_b: ck_[k_b]}
                elif gh_mode == "mixed_alias":
                    assert ck_.get("ema_state_dict") is not None
                    sd_ = ck_["root_state_dict"]
                elif gh_mode == "bulk":
                    assert ck_["ema_state_dict"][k_a].shape == (1,)
                    sd_ = ck_["state_dict"]
                elif gh_mode in ("outer_extra", "outer_direct", "outer_meta", "outer_attr", "outer_unknown",
                                 "inner_ordered", "empty_ordered_attr"):
                    main_ = ck_["state_dict"]
                    if gh_mode == "outer_extra":
                        aux_ = ck_["_extra_state"]["running_mean"]
                    elif gh_mode == "outer_direct":
                        aux_ = ck_["_extra_state"]
                    elif gh_mode == "outer_meta":
                        aux_ = ck_["_metadata"]["running_mean"]
                    elif gh_mode == "outer_attr":
                        aux_ = ck_._metadata["running_mean"]
                    elif gh_mode == "outer_unknown":
                        aux_ = ck_["auxiliary"]["running_mean"]
                    elif gh_mode == "inner_ordered":
                        aux_ = main_["_extra_state"]._metadata["running_mean"]
                    else:
                        aux_ = ck_["ema_state_dict"]._metadata["running_mean"]
                    sd_ = {k_a: main_[k_a], k_b: aux_}
                elif gh_mode in ("pure_none", "pure_mismatch", "lateextra_mismatch", "lateextra_late", "always_list_late"):
                    main_ = ck_["state_dict"]
                    sd_ = {k_a: main_[k_a], k_es: np.asarray(main_[k_es], dtype=np.float32).reshape(1)}
                elif gh_mode in ("root_array_none", "root_array_mismatch", "root_array_late",
                                 "root_ordered_pure_meta_ok"):
                    sd_ = ck_
                elif gh_mode == "root_ordered_bad_attr":
                    sd_ = {k_a: ck_[k_a], k_b: ck_._metadata["running_mean"]}
                else:
                    sd_ = ck_["state_dict"]
                va_ = sd_[k_a].copy()
                bk_ = k_es if gh_mode in ("pure_none", "pure_mismatch", "lateextra_mismatch", "lateextra_late", "always_list_late") else k_b
                vb_ = sd_[bk_].copy()
                if gh_mode.endswith("_mismatch") or gh_mode in ("mixed_root", "mixed_alias", "bulk", "outer_extra",
                                                                "outer_direct", "outer_meta", "outer_attr",
                                                                "outer_unknown", "inner_ordered", "empty_ordered_attr",
                                                                "root_ordered_bad_attr"):
                    vb_[:] = va_
                class _HMod:
                    def __init__(self, a0, b0):
                        self.a = a0
                        self.b = b0
                        self.as_list = gh_mode in ("lateextra_mismatch", "lateextra_late", "always_list_late")
                    def state_dict(self):
                        st_ = {k_a: self.a, bk_: (self.b.tolist() if self.as_list else self.b),
                               "runtime_buf": np.ones(1, dtype=np.float32)}
                        return st_
                    def named_parameters(self, remove_duplicate=True):
                        yield k_a, self.a
                return _ht.SimpleNamespace(checkpoint_path=ha, model=_HMod(va_, vb_))
            hmods["fairchem.core.pretrained_mlip"].get_predict_unit = _hgpu
            class _HFC:
                def __init__(self, pu, **kw):
                    self.predictor = pu
            hmods["fairchem.core.calculate.ase_calculator"].FAIRChemCalculator = _HFC
            with _hpatch.dict(sys.modules, hmods):
                hc_, hinf_ = make_calc("uma", "cpu", "none")
            return hc_, hinf_, _sha(ha)

        for gh_bad in ("alt_mismatch", "alt_inner_mismatch", "alt_meta_mismatch", "mixed_root", "mixed_alias", "bulk",
                       "outer_extra", "outer_direct", "outer_meta", "outer_attr", "outer_unknown", "outer_unknown_pure",
                       "inner_ordered", "empty_ordered_attr", "pure_none", "pure_mismatch", "lateextra_mismatch",
                       "root_array_mismatch", "root_ordered_bad_attr"):
            _, hi_b, _ = _probe_gh_case(gh_bad)
            hev_b = hi_b["loaded_checkpoint_evidence"]
            ck(f"⛔음성 GH P0-1/P2 ({gh_bad}) → 평가 전 충돌 기록 · weights_match=False",
               bool(hi_b["loaded_checkpoint_conflicts"]) and hi_b["loaded_checkpoint_path"] is None
               and hev_b["successful_loads"] == 0 and hev_b["weights_match"] is False,
               hi_b.get("loaded_checkpoint_conflicts"))
        for gh_late in ("lateextra_late", "always_list_late", "root_array_late"):
            hc_l, hi_l, _ = _probe_gh_case(gh_late)
            hev_l = hi_l["loaded_checkpoint_evidence"]
            hv_pre, _ = verify_calc_active_weights(hc_l, hev_l)
            hc_l.predictor.model.b[:] = hc_l.predictor.model.a
            if gh_late == "lateextra_late":
                hc_l.predictor.model.as_list = False
            hv_post, _ = verify_calc_active_weights(hc_l, hev_l)
            ck(f"⛔음성 GH P0-1/P2 ({gh_late}) 평가 중 변조 → pre-seal verify_calc_active_weights 거부",
               hv_pre and (not hv_post), (hv_pre, hv_post))
        for gh_ok, want_pref in (("config_meta_ok", "state_dict->module.state_dict:"),
                                 ("root_array_none", "root_state_dict->module.state_dict:"),
                                 ("root_ordered_pure_meta_ok", "root_state_dict->module.state_dict:")):
            hc_ok, hi_ok, hsha_ok = _probe_gh_case(gh_ok)
            hev_ok = hi_ok["loaded_checkpoint_evidence"]
            hv_ok, hv_why = verify_calc_active_weights(hc_ok, hev_ok)
            ck(f"GH P0-1/P2 양성 ({gh_ok}) → {want_pref} 2키 매칭 · pre-seal 통과",
               hi_ok["loaded_checkpoint_conflicts"] == [] and hi_ok["loaded_checkpoint_sha256"] == hsha_ok
               and hev_ok["weights_match"] is True and hev_ok["weight_param_count"] == 2
               and str(hev_ok["weight_transform"]).startswith(want_pref)
               and hev_ok["extra_live_buffer_keys"] == ["runtime_buf"]
               and hv_ok and hv_why is None, (hev_ok, hv_why))
        for bad_es_extra in (["_extra_state"], ["norm._extra_state", "runtime_buf"]):
            p_es, _ = validate_weight_transform_evidence({
                "weight_transform": "state_dict->module.state_dict:exact(strip=module.,_orig_mod.)+live_runtime_buffers",
                "weight_param_count": 1,
                "checkpoint_weight_key_count": 1,
                "missing_checkpoint_key_count": 0,
                "extra_live_buffer_keys": bad_es_extra,
            })
            ck(f"⛔음성 GH P0-1 validate_weight_transform_evidence extra_live_buffer_keys={bad_es_extra} 거부",
               p_es is None, p_es)
        # GJ P0-1 & P2-1/P2-2: pure _extra_state 1:1 key/collision guard, ndarray () vs (1,) shape, _metadata read exclusion
        def _probe_gj_unit():
            a_sc = np.array(1.25, dtype="<f4")
            a_1d = np.array([1.25], dtype="<f4")
            sp_sc = _tensor_spec(a_sc, None)
            sp_1d = _tensor_spec(a_1d, None)
            ck("GJ P2-1 ndarray () vs (1,) 원시 형상 분리 지문",
               sp_sc is not None and sp_1d is not None and sp_sc[0] == () and sp_1d[0] == (1,) and sp_sc != sp_1d,
               (sp_sc, sp_1d))
            reads_m = set()
            tw = _TrackedWeightsDict({"_metadata": {"version": 1}, "_extra_state": {"version": 1}, "w": a_1d}, "state_dict", reads_m)
            _ = tw.get("_metadata")
            _ = tw["_metadata"]
            _ = tw.get("_extra_state")
            only_meta_empty = (len(reads_m) == 0)
            _ = tw["w"]
            ck("GJ P2-2 _TrackedWeightsDict _metadata/version_only 조회 미집계 · 가중치 조회 집계",
               only_meta_empty and reads_m == {"state_dict"}, (only_meta_empty, reads_m))
            # P0-1a/b/c: collision (both orders), renamed, bufferalias, live-only, version mismatch, single_param, valid match
            w_arr = np.array([1.0], dtype="<f4")
            pe_col1, pe_col2, pe_base, pe_act_ok, pe_act_ren, pe_act_buf = {}, {}, {}, {}, {}, {}
            pe_live_only, pe_ver, pe_ver2 = {}, {}, {}
            s_col1 = _snapshot_weight_mapping(
                {"model.w": w_arr, "model.norm._extra_state": [2.0], "norm._extra_state": [1.0]},
                None, pure_extra_out=pe_col1,
            )
            s_col2 = _snapshot_weight_mapping(
                {"norm._extra_state": [1.0], "model.w": w_arr, "model.norm._extra_state": [2.0]},
                None, pure_extra_out=pe_col2,
            )
            s_base = _snapshot_weight_mapping(
                {"model.w": w_arr, "model.norm._extra_state": [2.0]},
                None, pure_extra_out=pe_base,
            )
            a_ok = _snapshot_weight_mapping({"w": w_arr, "norm._extra_state": [2.0]}, None, pure_extra_out=pe_act_ok)
            a_ren = _snapshot_weight_mapping({"w": w_arr, "other._extra_state": [2.0]}, None, pure_extra_out=pe_act_ren)
            a_buf = _snapshot_weight_mapping({"w": w_arr, "norm.running_mean": np.array([2.0], dtype="<f4")}, None, pure_extra_out=pe_act_buf)
            a_live_only = _snapshot_weight_mapping({"w": w_arr, "_extra_state": {"live_root": True}}, None, pure_extra_out=pe_live_only)
            def _mk_ai(amap, pe_m, pkeys=("w",)):
                return {"kind": "module", "state_dict": amap, "param_keys": frozenset(pkeys), "pure_extra_meta": pe_m}
            m_ok = _match_weights_binding({"state_dict": s_base}, _mk_ai(a_ok, pe_act_ok), ckpt_pure_extra={"state_dict": pe_base})
            m_col1 = _match_weights_binding({"state_dict": s_col1}, _mk_ai(a_ok, pe_act_ok), ckpt_pure_extra={"state_dict": pe_col1})
            m_col2 = _match_weights_binding({"state_dict": s_col2}, _mk_ai(a_ok, pe_act_ok), ckpt_pure_extra={"state_dict": pe_col2})
            m_ren = _match_weights_binding({"state_dict": s_base}, _mk_ai(a_ren, pe_act_ren), ckpt_pure_extra={"state_dict": pe_base})
            m_buf = _match_weights_binding({"state_dict": s_base}, _mk_ai(a_buf, pe_act_buf), ckpt_pure_extra={"state_dict": pe_base})
            s_ver = _snapshot_weight_mapping({"w": w_arr, "norm._extra_state": {"version": 1}}, None, pure_extra_out=pe_ver)
            a_ver2 = _snapshot_weight_mapping({"w": w_arr, "norm._extra_state": {"version": 2}}, None, pure_extra_out=pe_ver2)
            a_bare = _snapshot_weight_mapping({"w": w_arr}, None, pure_extra_out={})
            m_ver = _match_weights_binding({"state_dict": s_ver}, _mk_ai(a_bare, {}), ckpt_pure_extra={"state_dict": pe_ver})
            m_ver_bad = _match_weights_binding({"state_dict": s_ver}, _mk_ai(a_ver2, pe_ver2), ckpt_pure_extra={"state_dict": pe_ver})
            m_live_bad = _match_weights_binding({"state_dict": s_ver}, _mk_ai(a_live_only, pe_live_only), ckpt_pure_extra={"state_dict": pe_ver})
            m_single_bad = _match_weights_binding(
                {"state_dict": s_base},
                {"kind": "single_weights_attr", "single_spec": s_base["model.w"]},
                ckpt_pure_extra={"state_dict": pe_base},
            )
            ck("GJ P0-1 순수 _extra_state 정상 일치(model. 접두어) + version_only 예외 통과",
               m_ok["weights_match"] is True and m_ver["weights_match"] is True, (m_ok, m_ver))
            ck("⛔음성 GJ P0-1 충돌(양순서) · 이름변경 · 버퍼변환 · 버전불일치 · 활성단독 · 단일속성은닉 7건 전부 차단",
               not m_col1["weights_match"] and not m_col2["weights_match"]
               and not m_ren["weights_match"] and not m_buf["weights_match"]
               and not m_ver_bad["weights_match"] and not m_live_bad["weights_match"]
               and not m_single_bad["weights_match"],
               (m_col1["weights_match"], m_col2["weights_match"], m_ren["weights_match"],
                m_buf["weights_match"], m_ver_bad["weights_match"], m_live_bad["weights_match"],
                m_single_bad["weights_match"]))
        _probe_gj_unit()
        # FY P1-3: _progress 고유 임시 파일 (기존 .progress.json.tmp 심볼릭/하드링크 대상 보존)
        for p_kind in ("symlink", "hardlink"):
            p_dir = os.path.join(T, f"fy_prog_{p_kind}")
            os.makedirs(p_dir, exist_ok=True)
            sentinel = os.path.join(T, f"fy_sentinel_{p_kind}.txt")
            open(sentinel, "w", encoding="utf-8").write("ORIGINAL-SENTINEL\n")
            sent_sha = _sha(sentinel)
            tmp_trap = os.path.join(p_dir, ".progress.json.tmp")
            if p_kind == "symlink":
                os.symlink(sentinel, tmp_trap)
            else:
                os.link(sentinel, tmp_trap)
            _progress(p_dir, "fy_job", 1, time.time(), "single_points")
            ck(f"FY P1-3 _progress 기존 .progress.json.tmp ({p_kind}) 원본 미변경 · progress.json 생성",
               _sha(sentinel) == sent_sha and os.path.isfile(os.path.join(p_dir, "progress.json")), p_kind)
    # D-2026-12-16 ③ _float32_cast_sha 의 torch 갈래 — 진짜 torch 로 (위 가짜 torch 모듈과 안 섞이게 별도 프로세스) · torch 가 없으면 세지 않고 끝 줄에 적는다
    _tcode = (
        "import sys, json\n"
        "sys.path.insert(0, sys.argv[1])\n"
        "try:\n"
        "    import torch\n"
        "except ImportError:\n"
        "    print(json.dumps({'torch': None})); sys.exit(0)\n"
        "import numpy as np, relax_uma_d3 as R\n"
        "x = np.random.default_rng(7).standard_normal((5, 7)) * 3.0\n"
        "x[0, 0] = -0.0; x[0, 1] = 1e-40; x[0, 2] = 1.0 + 2.0 ** -24; x[0, 3] = 1.0 + 3 * 2.0 ** -24   # 부호 0 · float32 준정규 · 반올림 동점 둘\n"
        "x32 = x.astype(np.float32); y32 = x32.copy(); y32[2, 3] = np.nextafter(y32[2, 3], np.float32(np.inf))\n"
        "s = R._float32_cast_sha\n"
        "ref = s(x32)\n"
        "r = {'torch': torch.__version__, 'ref_hex': isinstance(ref, str) and len(ref) == 64,\n"
        "     'f64': s(torch.from_numpy(x), torch) == ref, 'f32': s(torch.from_numpy(x32), torch) == ref, 'np64': s(x) == ref,\n"
        "     'ulp': s(torch.from_numpy(y32), torch) not in (None, ref),\n"
        "     'noncontig': s(torch.from_numpy(x).T, torch) == s(np.ascontiguousarray(x.T)) != ref,\n"
        "     'f16': s(torch.from_numpy(x).to(torch.float16), torch) is None, 'bf16': s(torch.from_numpy(x).to(torch.bfloat16), torch) is None,\n"
        "     'i64': s(torch.arange(6), torch) is None, 'np16': s(x.astype(np.float16)) is None}\n"
        "nan64 = np.frombuffer(np.array([0x7FF8000000000001], dtype=np.uint64).tobytes(), dtype=np.float64).reshape(1, 1).copy()\n"
        "r.update({'inf64': s(torch.from_numpy(np.array([[1e39, 0.5]])), torch) is None,   # GL B-P2-2: float32 로 넘침\n"
        "          'inf32': s(torch.tensor([[float('inf'), 0.5]], dtype=torch.float32), torch) is None,\n"
        "          'nan64': s(torch.from_numpy(nan64), torch) is None, 'nan32': s(torch.tensor([[float('nan')]], dtype=torch.float32), torch) is None,\n"
        "          'empty': s(torch.zeros((0,), dtype=torch.float64), torch) == s(np.zeros((0,))) == __import__('hashlib').sha256(b'').hexdigest()})\n"
        "print(json.dumps(r))\n")
    torch_skip = ""
    try:
        _tp = subprocess.run([sys.executable, "-c", _tcode, HERE], capture_output=True, text=True, timeout=600)
        _tj = json.loads(_tp.stdout.strip().splitlines()[-1]) if _tp.returncode == 0 and _tp.stdout.strip() else {"rc": _tp.returncode, "err": _tp.stderr[-300:]}
    except Exception as e:  # noqa: BLE001
        _tj = {"err": f"{type(e).__name__}: {e}"}
    if _tj.get("torch", "") is None:
        torch_skip = " (torch 없음 — _float32_cast_sha torch 갈래 1 건 미검 · 세지 않음)"
        print(f"  ⚠{torch_skip}")
    else:
        ck("D-2026-12-16 ③ _float32_cast_sha torch 갈래 = numpy 갈래 (float64→float32 바이트 · float32 그대로 · 비연속은 C 순서) · 한 ulp 다름 · float16/bfloat16/정수 → None (규칙 밖) · "
           "GL B-P2-2 넘침 1e39 · inf · NaN (float64 payload · float32) → None · 빈 텐서 = 빈 바이트",
           "err" not in _tj and all(_tj.get(k) is True for k in ("ref_hex", "f64", "f32", "np64", "ulp", "noncontig", "f16", "bf16", "i64", "np16",
                                                                "inf64", "inf32", "nan64", "nan32", "empty")), _tj)
    # D-2026-12-16 ②(a) 설정 칸 펴기 — 진짜 omegaconf 로 (별도 프로세스) · 없으면 세지 않고 끝 줄에 적는다
    _occode = (
        "import sys, json, enum\n"
        "sys.path.insert(0, sys.argv[1])\n"
        "try:\n"
        "    from omegaconf import OmegaConf\n"
        "except ImportError:\n"
        "    print(json.dumps({'omegaconf': None})); sys.exit(0)\n"
        "import numpy as np, relax_uma_d3 as R\n"
        "api = R._omegaconf_api(); fl = R._flatten_config_value; pure = R._is_pure_metadata_value; dg = R._canonical_pure_metadata_digest\n"
        "pm = {'backbone': {'dims': [64, 128], 'nested': [{'a': 1}, {'b': [1, 2]}], 's': 'x'}, 'n': None}\n"
        "dm = {'backbone': {'dims': OmegaConf.create([64, 128]), 'nested': OmegaConf.create([{'a': 1}, {'b': [1, 2]}]), 's': 'x'}, 'n': None}\n"
        "pt = [{'name': 'omat_energy', 'datasets': ['omat'], 'refs': {'vals': [0.1, 0.2]}, 'interp': '${name}', 'miss': '???'}]\n"
        "dt = OmegaConf.create(pt)\n"
        "n1 = [0]; fm = fl(dm, api, n1); n2 = [0]; ft = fl(dt, api, n2)\n"
        "class E(enum.Enum):\n"
        "    A = 1\n"
        "fe = fl(OmegaConf.create({'e': E.A}), api, [0])\n"
        "def refused(c):\n"
        "    try:\n"
        "        fl(c, api, [0]); return False\n"
        "    except R._ConfigFlattenError as e:\n"
        "        return str(e).startswith('Enum 키')\n"
        "ek = refused(OmegaConf.create({E.A: np.zeros(2), 'A': True}, flags={'allow_objects': True}))   # GL R12: 합쳐지면 배열이 사라진다\n"
        "ek2 = refused(OmegaConf.create({'x': [{'y': {E.A: 1}}]}))\n"
        "oo = OmegaConf.create({'t': None}, flags={'allow_objects': True}); oo.t = np.zeros(2); fo = fl(oo, api, [0])\n"
        "print(json.dumps({'omegaconf': True, 'api': api is not None,\n"
        "    'm': pure(fm) and dg(fm) == dg(pm) and n1 == [2], 't': pure(ft) and dg(ft) == dg(pt) and n2 == [1],\n"
        "    'interp_missing_kept': ft[0]['interp'] == '${name}' and ft[0]['miss'] == '???', 'enum_name': fe == {'e': 'A'},\n"
        "    'enum_key_refused': ek and ek2,\n"
        "    'objects_impure': (not pure(fo)) and isinstance(fo.get('t'), np.ndarray),\n"
        "    'original_untouched': type(dm['backbone']['dims']).__name__ == 'ListConfig' and type(dt).__name__ == 'ListConfig'}))\n")
    oc_skip = ""
    try:
        _op = subprocess.run([sys.executable, "-c", _occode, HERE], capture_output=True, text=True, timeout=600)
        _oj = json.loads(_op.stdout.strip().splitlines()[-1]) if _op.returncode == 0 and _op.stdout.strip() else {"rc": _op.returncode, "err": _op.stderr[-300:]}
    except Exception as e:  # noqa: BLE001
        _oj = {"err": f"{type(e).__name__}: {e}"}
    if _oj.get("omegaconf", "") is None:
        oc_skip = " (omegaconf 없음 — 설정 칸 OmegaConf 펴기 실물 1 건 미검 · 세지 않음)"
        print(f"  ⚠{oc_skip}")
    else:
        ck("D-2026-12-16 ②(a) 진짜 OmegaConf 설정 칸 (dcp_to_torch_save 꼴) → 펴서 지문 = 같은 내용 일반 dict/list 지문 · 편 노드 수 · 보간 · '???' 글자 그대로 · "
           "enum 값은 이름 · Enum 키는 펴기 전 거부 (GL R12 · 겉 · 안쪽) · allow_objects 배열은 편 뒤에도 순수 아님 · 원본 그대로",
           "err" not in _oj and all(_oj.get(k) is True for k in ("api", "m", "t", "interp_missing_kept", "enum_name", "enum_key_refused",
                                                                "objects_impure", "original_untouched")), _oj)
    print(f"{'✅' if n_bad == 0 else '⛔'} relax_uma_d3 selftest {n_ok}/{n_ok + n_bad} 통과{torch_skip}{oc_skip}")
    return 0 if n_bad == 0 else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], allow_abbrev=False)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--model_dir")
    ap.add_argument("--out")
    ap.add_argument("--calc", choices=["uma", "emt"], default="uma")
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--mode", choices=["default"], default="default", help="UMA 추론 모드 — 카드 결박으로 default 만")
    ap.add_argument("--d3", choices=["auto", "dftd3", "torch_dftd", "dftd3_cli", "none"], default="auto")
    ap.add_argument("--fmax", type=float, default=0.02)
    ap.add_argument("--steps", type=int, default=3000)
    ap.add_argument("--optimizer", choices=["fire", "bfgs"], default="fire")
    ap.add_argument("--preflight_only", action="store_true")
    ap.add_argument("--vram_cap_mib", type=float, default=None, help="이 프로세스 GPU 메모리 상한 (torch · 컨텍스트 제외) — 이완·--energies")
    ap.add_argument("--gpu_kill_total_mib", type=int, default=None, help="GPU 합계가 이 값을 넘으면 이 프로세스만 종료 3 — 이완·--energies")
    ap.add_argument("--gpu_start_max_mib", type=int, default=None, help="GPU 합계가 이 값 이하일 때만 시작 (못 읽으면 시작 안 함) — 이완·--energies (못 열면 계산 0 · 파일 0 · 종료 4)")
    ap.add_argument("--gpu_wait_s", type=int, default=3600, help="시작 문턱 대기 상한 (넘으면 종료 4)")
    ap.add_argument("--mem_probe", action="store_true", help="힘 한 번 계산하고 최대 메모리만 기록 (이완 없음)")
    ap.add_argument("--w_from", metavar="MODEL_DIR", help="W 단계 (SE 쌍 카드 §2): 이 모델의 이완본(--relax_dir)에서 끝점을 만들어 W_UMA+D3 · ATM · G3 → --out")
    ap.add_argument("--relax_dir", help="--w_from 과 함께: relaxed.extxyz · relax_meta.json 이 있는 폴더")
    ap.add_argument("--gaps", type=float, nargs="+", default=[10.0, 12.0], help="--w_from 끝점 간격 (Å) · 기본 10 12 (G3)")
    ap.add_argument("--collect", metavar="RUN_DIR", help="SE 쌍 카드 §4·§5 집계: RUN_DIR/{models,relax,w} → sha 사슬 · G1 · G2 · G3 · registry 합쳐짐 · 종결별 헤드라인 (→ --out JSON)")
    ap.add_argument("--d3_energy", metavar="STRUCT", help="S3 전 예외 ② D3 결박 검사용: 이 구조의 외부 D3 에너지만 찍는다 (eV · Ry · 구현·버전)")
    ap.add_argument("--energies", metavar="STRUCT", nargs="+", help="S4 집계용: 구조들의 **UMA 단일점 에너지(D3 없음 · default 모드 · 3축 pbc)** 를 JSON 으로 (개정 1: D3 항은 QE 출력에서). --out 에 쓴다")
    a = ap.parse_args()
    if a.selftest:
        return _selftest()
    if a.collect:
        rec = collect(a.collect)
        if a.out:
            os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
            open(a.out, "w", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False, indent=1, default=float) + "\n")
        fmt = lambda v, d=4: "—" if v is None else f"{v:.{d}f}"
        print(f"collect: 표본 {rec['n_samples']} · G1 {rec['G1_pass']}/{rec['n_samples']} · G2 {rec['G2_pass']}/{rec['n_samples']} · G3 "
              + " · ".join(f"{k} {v['status']}" for k, v in rec["G3"].items()))
        for k, h in rec["headline_by_term"].items():
            r = rec["registry"].get(k, {})
            mm = h.get("W2_10_min_max_J_m2") or [None, None]
            print(f"  {k}: W2(10 Å) {fmt(h.get('W2_10_mean_J_m2'))} [{fmt(mm[0])}, {fmt(mm[1])}] · ATM {fmt(h.get('dW_ATM_10_mean_J_m2'))} · "
                  f"registry {r.get('init_A', '—')} → {r.get('final_A', '—')} Å ({'합쳐짐' if h['registry_merged'] else '따로'}) · 유효 {h['n_registry_valid']}"
                  + (f" · INCOMPLETE {h['INCOMPLETE']}" if h["INCOMPLETE"] else "") + (f" · {h['G3_label']}" if h.get("G3_label") else ""))
        if a.out:
            print(f"→ {a.out}")
        return 0
    if a.d3_energy:
        from ase.io import read
        at = read(a.d3_energy); at.set_pbc((True, True, True))   # QE 와 같은 3축 주기 (결박 검사는 같은 관례여야 한다)
        calc, info = make_calc("emt", a.device, a.d3)          # EMT 는 자리만 — D3 항만 따로 읽는다
        d3 = calc.mixer.calcs[1] if hasattr(calc, "mixer") else calc.calcs[1]
        at.calc = d3
        e = float(at.get_potential_energy())
        print(json.dumps({"struct": os.path.abspath(a.d3_energy), "sha256": _sha(a.d3_energy), "n_atoms": len(at), "pbc": [True, True, True], "E_D3_eV": e, "E_D3_Ry": e / 13.605693122994, "d3": info["d3"],
                          "⛔": "QE 의 'DFT-D3 Dispersion' 줄과 대조하는 용도 — 총 에너지·W 에 쓰지 않는다"}, ensure_ascii=False, indent=1, default=float))
        return 0
    if a.energies:
        rec, rc = energies(a.energies, a.out, a.calc, a.device, a.vram_cap_mib, a.gpu_kill_total_mib, a.gpu_start_max_mib, a.gpu_wait_s)
        if rc:
            return rc
        rows = rec["energies"]
        txt = json.dumps(rec, ensure_ascii=False, indent=1, default=float)
        if a.out:
            open(a.out, "w", encoding="utf-8").write(txt + "\n"); print(f"-> {a.out}")
        print(txt if not a.out else json.dumps({k: v["E_UMA_eV"] for k, v in rows.items()}, ensure_ascii=False))
        return 0
    if a.w_from:
        if not (a.relax_dir and a.out):
            ap.error("--w_from 에는 --relax_dir · --out 이 필요하다")
        rec = w_endpoints(a.w_from, a.relax_dir, a.gaps, a.calc, a.device, a.d3, a.vram_cap_mib, a.gpu_kill_total_mib, a.gpu_start_max_mib, a.gpu_wait_s,
                          out_dir=os.path.dirname(os.path.abspath(a.out)))
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        open(a.out, "w", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False, indent=1, default=float) + "\n")
        g = rec["gaps"]; k0 = next(iter(g))
        print(f"W {rec['model']} {rec['term']} {rec['registry']} · 수렴 {rec['relax']['converged_fmax']} · 깃발 {len(rec['relax']['interface_check_flags'] or [])} · "
              + " · ".join(f"{k} Å W2 {v['W_2body_J_m2']:.4f}" + ("" if v['dW_ATM_J_m2'] is None else f" ATM {v['dW_ATM_J_m2']:+.4f}") for k, v in g.items())
              + (f" · G3 |ΔW| {rec['G3']['abs_dW_J_m2']:.4f} {rec['G3']['status']}" if rec["G3"] else "") + f" → {a.out}")
        return 0
    if not a.model_dir:
        ap.error("--model_dir 이 필요하다")
    out = a.out or os.path.join(a.model_dir, "relax")
    rec, rc = relax(a.model_dir, out, a.calc, a.device, a.d3, a.fmax, a.steps, a.optimizer, a.preflight_only,
                    a.vram_cap_mib, a.gpu_kill_total_mib, a.gpu_start_max_mib, a.gpu_wait_s, a.mem_probe)
    print(json.dumps({k: rec[k] for k in rec if k not in ("calculator",)}, ensure_ascii=False, indent=1, default=float))
    if "calculator" in rec:
        print("계산기:", json.dumps(rec["calculator"], ensure_ascii=False, default=float)[:600])
    return rc


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SlabError as e:
        print(f"⛔ {e}")
        sys.exit(2)
