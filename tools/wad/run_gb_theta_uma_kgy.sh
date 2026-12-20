#!/bin/bash
# run_gb_theta_uma_kgy.sh — θ UMA 카드 V1 단독 (v1-run · UMA 단일점 15) 을 공유 기계 kgy 의 RTX 3090 한 장에서 (Slurm 없음 · tmux 안 · θ 개정 4
#   D-2026-12-15-dem-req03-gb-theta-uma-amend4-v1-kgy). 붙여넣기 블록 = kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md (§2 가 이 파일을 부른다).
#   bash tools/wad/run_gb_theta_uma_kgy.sh --check       # 검사만 (판 다섯 · 체크포인트 · 홈 경로 · GPU 문턱 · 도는 사본 · 결박 탐침) — 계산 폴더 · 기록을 안 만든다 · 0 = 다 통과 · 1 = 멈춤
#                                                        #   결박 탐침 (GL R11 · Codex B7) = 앞 검사가 다 넘으면 같은 env 의 CPU 에서 실물 make_calc_bound 1 회 (모델만 세운다 ·
#                                                        #   에너지 평가 없음 · CUDA 안 보이게 · 한도 BIND_T 초) → 체크포인트 = 원장 · fairchem 판 · 보조 두 파일 핀 · weights_match (v1-judge 와 같은 잣대)
#   bash tools/wad/run_gb_theta_uma_kgy.sh --run <ID> <PC>  # tmux gbthv1 안에서 (블록 ⑤ 가 띄운다 · ID = YYYYmmdd_HHMMSS · PC = 블록 PIN_CODE 여섯 줄의 sha256):
#                                                        #   다시 검사 → ~/work/runs/gbthv1_<ID> → 전용 코드 사본 code/ (핀 여섯 · 목록 sha256 = PC · GM P2-d) → 입력 사본 대조 →
#                                                        #   preflight → GPU 문턱 다시 (시작 직전) → 코드 사본 다시 (= PC) → v1-run (cuda · 사본 드라이버 · --ckpt_sha256 원장) → 봉인 대조
#   bash tools/wad/run_gb_theta_uma_kgy.sh --selftest    # 가짜 python · nvidia-smi · tmux · sha256sum (체크포인트만) 로 검사 · 실행 길 (음성 포함)
# 실행 길 = run_gb_theta_uma_ibb.sbatch 의 V1 길 그대로 (드라이버 인자 · 기록 이름 · 봉인 대조 · 멈춤 코드) + 공유 기계 몫 (판 대조 · GPU 문턱 · 체크포인트 원장 해시 ·
#   시각 · 종료 코드 · 우리 프로세스 GPU 메모리 · 한도 2 시간 = ibb 블록과 같은 값).
#   계산 폴더 ~/work/runs/gbthv1_<ID>: in/ (입력 사본) · out/ (드라이버 출력 · progress.txt · 봉인) · code/ (핀 여섯 + 1 단계 정본 사본 — 드라이버는 여기서 돈다) ·
#   run.log · preflight.log · node.txt · gates.txt · gpumem.csv (카드 합계 · 5 초) · gpu_ours.csv (드라이버 프로세스 · 5 초) · gpu_util.csv (제한 갈래일 때 카드 사용률 · 5 초) ·
#   chain.log · run.pid · driver.pid · done.txt (RC · 벽시계 · 시작 · 끝 · preflight · 드라이버 종료 코드) ·
#   STOPPED.txt — 감시 watch_gb_theta_uma_ibb.sh --kgy <ID> 가 이 이름으로 읽는다 · 기록에는 기계 · 계정 이름을 쓰지 않는다 (회수 블록 누출 검사).
#   uma python = $HOME/apps/miniforge3/envs/uma/bin/python (고정 · 환경 변수로 안 바꾼다) · python -I (판 탐침과 드라이버가 같은 패키지를 본다) ·
#   HF_HUB_OFFLINE=1 · OMP_NUM_THREADS=4 · 체크포인트 위치를 바꾸는 변수 (FAIRCHEM_CACHE_DIR · HF_HOME · HF_HUB_CACHE · HUGGINGFACE_HUB_CACHE · XDG_CACHE_HOME) 는
#   지운다 (검사한 그 파일을 로더가 열게).
# 문턱 — 아래 상수 (theta_v1_kgy_pins.py 가 원장 · 결정과 맞대 본다):
#   판 = D-2026-12-16-dem-req03-gb-theta-uma-weight-proof-rule ⑤ (python 3.11.15 · torch 2.8.0 · fairchem-core 2.21.0 · ase 3.29.0 · numpy 2.4.6) 정확히 —
#     torch 만 로컬 꼬리 (+cu128) 를 허용하고 그대로 기록 · CUDA 가 보여야 · 하나라도 다르면 시작하지 않는다.
#   체크포인트 = 원장 db/properties/uma_checkpoint_provenance_2026_09_13.json 기준_체크포인트 — uma-s-1p1.pt 가 ~/.cache/fairchem · ~/.cache/huggingface 에 꼭 하나 ·
#     실제 경로가 홈 안의 일반 파일 · 1,173,759,575 B · sha256 07068e9c… (relax_uma_d3 가 찾는 두 곳과 같다).
#   GPU = 보이는 장 1 · 이름에 3090 · 카드 합계 ≤ 8,000 MiB · 계산 프로세스마다 < 1,024 MiB · 계산 프로세스 줄은 다 '정수, 정수' — 메모리 모름 (N/A) · 권한 · 오류 줄이
#     하나라도 있으면 멈춤 (GL R17) · nvidia-smi 는 SMI_T 초 한도 (+ SMI_K 초 뒤 KILL · GM P3) · CUDA_VISIBLE_DEVICES 는 지운다 (nvidia-smi 가 본 그 장을 torch 가 쓰게) —
#     화면 앱은 계산 프로세스가 아니라 지나간다 (li2s 12-15 kgy 블록과 같은 값 · V1 은 156 원자 단일점이라 ≈ 2–3 GB — kgy 398 원자 UMA 탐침 최대 2,666 MiB 예약 · 남는 몫 ≥ 16 GB).
#     제한 갈래 (사용자 결정 2026-12-17 '합계와 사용률' · kgy 는 계산 프로세스 조회가 종료 1 · 'Process-level GPU information is restricted.' 한 줄): 계산 프로세스 조회가
#     종료 꼭 1 이고 출력 (stdout · stderr 합쳐 · 끝 줄바꿈을 표지로 보존 — GN P2-3) 이 바이트 그대로 그 문구 (끝 줄바꿈 0–1 개) 일 때만 — 카드 합계 ≤ 8,000 MiB 이고
#     표본 UTIL_N 개 (산술 반복 `for ((i=1; i<=UTIL_N; i++))` · UTIL_EVERY 초 간격 · 간격 sleep 실패 = 멈춤 · GN P1-2) 를 표본마다 한 조회
#     (--query-gpu=memory.used,utilization.gpu · timeout -k) 로 읽어 — 꼭 한 줄 · 칸 꼭 둘 · 칸마다 양끝 빈칸만 떼고 ^[0-9]{1,6}$ · 메모리 ≤ GPU_TOTAL_MAX · 사용률 ≤ UTIL_MAX %
#     (30 — 사용자 12-17 '30 % 로 올림': kgy 는 우리 잡이 없어도 사용률 13–20 % · 카드 3,803 MiB 라 10 % 면 늘 멈춘다 → 12-21 이 V1 한 번은 100 = 사용률 조건 뺌 ·
#     사용자 12-21 · D-2026-12-21-dem-req03-gb-theta-uma-amend6-v1-util-gate-off — 남의 잡이 사용률 57–65 % 로 18 시간 넘게 돌아서 · 메모리 여유만 본다) — 유효 표본 3 개가 다 모일 때만 '남의 계산 없음' 으로 보고
#     그 사실을 화면 · gates.txt · node.txt · chain.log 에 적는다 (감시 화면에도) · 그 밖 (다른 문구 · 다른 종료 · 빈 줄 더 · 조회 실패 · 꼴 다름 · 문턱 넘음 · 표본 모자람) 은 멈춤 ·
#     검사 (--check) · 시작 때 · 드라이버 직전 세 곳이 같은 함수 (gpu_ok) · 실행 중 프로세스 표본이 막히면 그 표본 대신 카드 사용률을 gpu_util.csv 에 적는다 ·
#     실행 중 표본 (카드 메모리 · 사용률 · 계산 프로세스) 이 실패하거나 꼴이 다르면 시각 · 실패 상태를 chain.log 에 한 줄 (멈추지 않는다 · GN P2-4).
#     nvidia-smi 출력 (검사 · 시작 때 · 드라이버 직전 세 문턱 · 실행 중 표본) 은 다 임시 파일로 먼저 받고 바이트가 인쇄 가능한 ASCII · 줄바꿈만일 때만 셸 변수로 옮긴다
#     (GP P2-3 — bash 명령 치환은 NUL 을 버려 'restr<NUL>icted.' 이 제한 문구 · '2<NUL>1' 이 21 로 읽혔다) · 아니면 문턱은 멈춤 · 실행 중 표본은 chain.log 에 실패 줄.
#     GQ P1-1: 그 파일은 판독기 하나 (smi_read — od 한 번이 열기 · 읽기 · 바이트 검사까지) 로만 읽고 성공했을 때만 내용을 쓴다 — 옛 꼴은 tr | wc 로 검사하고 cat 으로 따로 읽어
#     tr 실패를 wc 의 0 이 · cat 실패를 뒤의 printf 가 가렸다 (검사 직후 폴더가 사라지면 계산 프로세스 0 개 · 표본 31 이 3 으로 짧게 읽혀 통과) · 열기 · 읽기 · 검사 실패 = 문턱 멈춤 ·
#     실행 중 표본은 chain.log 에 '못 읽음' 실패 줄 (CSV 에 안 씀) · 정상적인 빈 프로세스 표 (빈 파일) 는 읽음.
#   무효 런 (카드 ⏩ 개정 5 · 결정 D-2026-12-18-dem-req03-gb-theta-uma-amend5-v1-void-run · 사용자 12-18) = VOID_RUNS ('<폴더 이름> <봉인 sha256>' 줄마다 ·
#     핀 생성기가 카드와 맞대 본다) — '봉인된 폴더' 검사에서 그 폴더는 봉인이 일반 파일이고 sha256 = 기록한 값일 때만 뺀다 (이름만 같고 봉인이 다르면 멈춤 · 다른 봉인이 숨지 못하게).
#   코드 (GM P2-d) = 블록이 넘긴 PC (PIN_CODE 여섯 줄 '<sha256>  <경로>' 의 sha256) — --run 은 핀 여섯 (CODE_FILES · 핀 생성기가 드라이버 닫힘과 맞대 본다) 을
#     계산 폴더 code/ 로 복사한 직후와 드라이버 바로 앞 (GPU 문턱 다음) 에 그 사본 목록의 sha256 = PC 를 본다 · 드라이버 · preflight 는 그 사본에서 돈다 ·
#     드라이버에 --ckpt_sha256 = 원장 (CK) 을 넘긴다 (드라이버가 첫 평가 전에 결박 탐침과 같은 잣대를 본다).
#   홈 · ~/work/runs 의 실제 경로 = $HOME 글자 (드라이버가 봉인 안 경로를 $HOME 글자로만 ~ 로 줄인다 · 다르면 실제 경로 셸에서 — 블록 문서 §2-1) ·
#     ~/work/runs 가 아직 없어도 readlink -m 으로 본다 (~/work 가 링크면 멈춤 · GL R19).
#   두 번째 사본 없음 — tmux gbthv1 (검사 때) · ~/work/runs/gbthv1_*/out 으로 도는 드라이버 · 다른 --run 실행기 · 봉인된 gbthv1 폴더 · done.txt 가 없거나 빈 gbthv1 폴더.
# 멈춤 (done.txt RC · STOPPED.txt): 2 = 거부 (검사 · preflight · UMA 결박 · GPU 문턱) · 3 = 입력 사본 sha256 불일치 · 4 = 드라이버 멈춤 · 봉인 누락 · 봉인 체크포인트 ≠ 원장 ·
#   5 = 같은 폴더 잠금 · 143 = 끊김 (한도 2 시간 · 신호) · 137 = 끊김 뒤 KILL_GRACE_S 초에도 안 죽어 KILL · 그 밖 = 비정상 종료. 6 은 훑기 전용 (V1 에서는 멈춤).
#   표본 · 한도 감시 하위 셸은 sleep 을 자식으로 두고 wait 한다 — 끝날 때 남는 sleep 없음 (agy C-P3-2).
# 못 하는 것: V1 을 판정하지 않는다 (v1-judge 는 회수 뒤 클라우드 — 카드 §9 ③ 봉인 sha256 을 open_items · 카드에 먼저 적은 뒤) · W · 에너지를 화면 · 기록 요약에 안 낸다 ·
#   시작 뒤 다른 사람이 GPU 를 쓰기 시작하면 막지 않는다 (5 초 표본 기록만) · 체크포인트를 받지 않는다 · tmux 를 띄우지 않는다 (블록 몫) ·
#   다른 사용자 프로세스의 이름은 모른다 (nvidia-smi 의 PID · 메모리만) · 홈이 링크면 멈춘다 · 진짜 UMA 로드 · GPU 는 selftest 가 못 본다 (가짜 python · LJ · CPU) ·
#   결박 탐침은 CPU 에서 모델을 세우는 데까지다 — GPU 로 옮긴 뒤 · 첫 평가 (지연 초기화) 중의 추가 로드는 못 본다 (그건 --run 의 드라이버 결박이 · 가중치 증명 추적 구간은 relax_uma_d3 머리) ·
#   --run 은 결박 탐침을 다시 돌리지 않는다 (드라이버가 GPU 에서 실물 결박을 하고 첫 평가 전에 같은 잣대 v1_bind_probe_report 를 본다).
#   제한 갈래의 '남의 계산 없음' 은 카드 합계 · 표본 (메모리 · 사용률 · 몇 초) 으로 미루어 본 것이다 — 표본 사이에 잠깐 도는 계산 · 메모리가 적고 사용률이 낮은 남의 프로세스는 못 가린다
#   (사용자 결정 12-17 이 받은 한계 · 시작 뒤 경합은 지금처럼 막지 않고 표본만 · 실패한 표본은 chain.log 에 남길 뿐 멈추지 않는다) · GPU 독점 증명이 아니다 ·
#   12-21 부터 (이 V1 한 번 · UTIL_MAX 100) 사용률로는 남의 계산을 안 가린다 — 메모리 합계 ≤ 8,000 MiB (남는 몫 ≥ 16 GB) 만 보고 남의 계산과 같이 돌 수 있다 (값은 같고 느려질 뿐 · 사용자 12-21) ·
#   nvidia-smi 출력의 바이트 검사는 인쇄 가능한 ASCII · 줄바꿈 밖을 다 거부한다 (탭 · CR 도 — 진짜 nvidia-smi 출력에 없다고 본 것이다 · kgy 12-17 실측은 그 꼴) ·
#   판독기 (smi_read) 는 od (coreutils · -An -v -tx1) 에 기댄다 — od 가 없거나 실패하거나 꼴이 다른 줄을 내면 '못 읽음' 으로 멈춘다 (안전한 쪽 · 거짓 멈춤일 수 있다) ·
#   무효 런 빼기는 VOID_RUNS 의 이름 + 봉인 sha256 둘 다 맞을 때만이다 — 무효 런 폴더 안의 다른 기록 (로그 · done.txt) 은 보지 않는다 (그 폴더는 회수 · 판정하지 않는다). 실행기 자신은 worktree 에서 돈다 (bash 는 스크립트를 읽어 가며 돈다) — 코드 사본 대조는
#   복사한 순간의 바이트가 핀과 같음을 보일 뿐 · 실행 중에 worktree 의 실행기를 고치면 막지 못한다.
set -u
CK=07068e9c76702ca173d13155095f2117c1b327ec228557e64cd2709c777b824a   # 원장 기준_체크포인트 sha256
CK_BYTES=1173759575                                                      # 원장 기준_체크포인트 bytes
WANT_PYTHON=3.11.15; WANT_TORCH=2.8.0; WANT_FAIRCHEM=2.21.0; WANT_ASE=3.29.0; WANT_NUMPY=2.4.6   # 결정 ⑤ 판
GPU_TOTAL_MAX=8000; GPU_PROC_MAX=1024; GPU_NAME=3090                    # θ 개정 4 GPU 문턱 (MiB)
LIMIT_S=7200                                                             # 드라이버 한도 2 시간 (ibb 블록 -t 02:00:00 과 같다)
KILL_GRACE_S=30                                                          # 한도 · 신호 뒤 TERM 을 보내고 이만큼 기다려도 드라이버가 살아 있으면 KILL (agy C-P3-2)
SMI_T=20; SMI_K=5; SMI_EVERY=5                                           # nvidia-smi 한 번의 한도 (초 · GL R17) · 그 뒤 KILL 까지 (초 · GM P3 timeout -k) · GPU 표본 간격 (초)
BIND_T=600                                                               # 결박 탐침 (CPU 실물 make_calc_bound 1 회) 한도 (초 · GL R11)
BIND_K=15                                                                # 결박 · 판 탐침이 TERM 을 받고도 안 끝나면 이만큼 뒤 KILL (초 · GM P3)
UTIL_MAX=100; UTIL_N=3; UTIL_EVERY=5                                     # 제한 갈래: 사용률 표본마다 ≤ % — 100 = 사용률 조건 뺌 (사용자 12-21 · D-2026-12-21-dem-req03-gb-theta-uma-amend6-v1-util-gate-off · 이 V1 한 번 · 남의 잡 사용률 57–65 % 가 18 시간 넘게 · 메모리 · 표본 꼴 · 셋 다는 그대로 · 전 값 30 = 사용자 12-17 '30 % 로 올림') · 표본 수 · 간격 (초)
RESTRICTED_MSG='Process-level GPU information is restricted.'            # 제한 갈래를 여는 꼭 이 한 줄 (kgy 실측 12-17 · 종료 1)
VOID_RUNS='gbthv1_20261218_091154 a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e'   # 무효 런 (카드 ⏩ 개정 5 · 사용자 12-18 · 핀 생성기가 카드와 맞댄다) — '<폴더 이름> <봉인 sha256>' 줄마다
CODE_FILES="tools/wad/run_gb_theta_uma_kgy.sh tools/wad/gb_theta_uma.py tools/wad/gb_csl_bicrystal.py tools/wad/gb_rigid_separation.py tools/wad/relax_uma_d3.py tools/wad/se_sym_slab.py"
V1REF=db/raw/dem_req03_gb_sep_010_398866                                 # 드라이버가 REPO 아래에서 대조하는 1 단계 정본 (code/ 사본에 같이 — 드라이버 상수가 지킨다)
SESSION=gbthv1
SELF=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/$(basename "${BASH_SOURCE[0]}")
REPO=$(cd "$(dirname "$SELF")/../.." && pwd)
DRV=$REPO/tools/wad/gb_theta_uma.py
SRC=$REPO/db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25
PY=$HOME/apps/miniforge3/envs/uma/bin/python
RUNS=$HOME/work/runs
unset FAIRCHEM_CACHE_DIR HF_HOME HF_HUB_CACHE HUGGINGFACE_HUB_CACHE XDG_CACHE_HOME CUDA_VISIBLE_DEVICES
export HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4
PROBE='# θV1-판-탐침 (run_gb_theta_uma_kgy.sh) — 판 다섯 · CUDA 보임만 (계산 없음)
import sys, importlib.metadata as m
import torch, ase, numpy, fairchem.core  # noqa: F401
print("python=" + sys.version.split()[0])
print("torch=" + torch.__version__)
print("fairchem-core=" + m.version("fairchem-core"))
print("ase=" + ase.__version__)
print("numpy=" + numpy.__version__)
print("cuda=" + ("1" if torch.cuda.is_available() else "0"))'
SEALCHK='# 봉인 칸 (GM P2-c) — <봉인> <원장 CK> <사본 드라이버 sha256>: 중복 키 없음 · calc 의 checkpoint_sha256 · checkpoint (sha256 · source) · loaded_checkpoint_sha256 = CK · 최상위 driver_sha256
import json, sys
def nodup(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError("중복 키")
        d[k] = v
    return d
try:
    d = json.load(open(sys.argv[1], encoding="utf-8"), object_pairs_hook=nodup)
except Exception:
    sys.exit(1)
c = d.get("calc") if isinstance(d, dict) else None
ck = c.get("checkpoint") if isinstance(c, dict) else None
ok = isinstance(ck, dict) and c.get("checkpoint_sha256") == sys.argv[2] and ck.get("sha256") == sys.argv[2] and ck.get("source") == "loaded_calc"
ok = ok and c.get("loaded_checkpoint_sha256") == sys.argv[2] and d.get("driver_sha256") == sys.argv[3]
sys.exit(0 if ok else 1)'
BINDPROBE='# θV1-결박-탐침 (run_gb_theta_uma_kgy.sh · GL R11 · Codex B7) — 같은 env 의 CPU 에서 실물 make_calc_bound 1 회 (모델만 세운다 · 에너지 평가 없음)
import contextlib, os, sys, time
t0 = time.time()
try:
    sys.path.insert(0, sys.argv[1])
    with contextlib.redirect_stdout(sys.stderr):
        import gb_theta_uma as T
        calc, info = T.make_calc_bound("uma", "cpu", want_ckpt_sha=sys.argv[2])
    ok, lines = T.v1_bind_probe_report(info, sys.argv[2])
except Exception as e:
    h = os.path.expanduser("~")
    why = " ".join((type(e).__name__ + ": " + str(e)).split())
    for a in sorted({h, os.path.realpath(h)}, key=len, reverse=True):
        why = why.replace(a, "~")
    print("bind_why=" + why[:300])
    sys.exit(3)
print("\n".join(lines))
print("bind_secs=%d" % (time.time() - t0))
sys.exit(0 if ok else 1)'
VERS_LINE=""; GPU_LINE=""; GPU_MODE=""; CK_REL=""; PC=""; SMI_D=""; APPS=""; APPS_RC=1; APPS_RD=1

say() { printf '%s\n' "$*"; }
tilde() { case $1 in "$HOME"/*) printf '~%s' "${1#"$HOME"}";; "$HOME") printf '~';; *) printf '%s' "$1";; esac; }
trim_sp() { local x=$2; x=${x#"${x%%[! ]*}"}; printf -v "$1" '%s' "${x%"${x##*[! ]}"}"; }   # trim_sp <변수> <글> — 양끝 빈칸 (스페이스) 만 뗀다 · 안쪽 빈칸 · 탭 · 줄바꿈은 그대로 (그러면 정수 꼴에서 떨어진다 · GN P2-3) · 명령 치환을 안 써서 끝 줄바꿈도 안 지운다
int6() { [[ $1 =~ ^[0-9]{1,6}$ ]]; }   # 정수 꼴: 숫자 1–6 자리만 — 부호 · 소수점 · 안쪽 빈칸 ('2 1') · 과대 정수 · 빈 칸 거부 (GN P2-3 · 그 뒤 [ -le ] 비교는 오류가 날 수 없다)
smi_dir() {  # nvidia-smi 출력을 받을 임시 폴더 (GP P2-3 — 셸 변수로 옮기기 전에 파일로 받아 바이트를 본다) · 검사 · 실행이 한 번 만든다 · 끝날 때 지운다
  [ -n "$SMI_D" ] && [ -d "$SMI_D" ] && return 0
  SMI_D=$(mktemp -d "${TMPDIR:-/tmp}/gbthv1smi.XXXXXX") || { SMI_D=""; say "⛔ nvidia-smi 출력을 받을 임시 폴더를 못 만들었다 — GPU 를 못 본다"; return 1; }
}
smi_read() {  # smi_read <변수> <파일> — GQ P1-1: nvidia-smi 출력 파일을 od 하나로 한 번 읽어 바이트 검사 (인쇄 가능한 ASCII 0x20–0x7E · 줄바꿈 0x0A 만) 까지 하고
  #   성공했을 때만 <변수> 에 그 바이트 그대로 (끝 줄바꿈도 그대로 — 명령 치환을 안 거쳐 표지가 필요 없다) · 반환 0 = 읽음 (빈 파일 = 빈 글 · 정상적인 빈 프로세스 표) ·
  #   1 = 못 읽음 (열기 · 읽기 · od 실패 — 앞 몇 바이트만 내고 실패한 짧은 읽기도) · 2 = 바이트 검사 실패 (NUL · 탭 · CR · 제어 · 비 ASCII · GP P2-3) —
  #   0 이 아니면 <변수> 는 빈 글 · 부르는 쪽은 반환 코드부터 본다 (옛 꼴: tr | wc 로 검사하고 cat 으로 따로 읽어 tr 실패를 wc 의 0 이 · cat 실패를 printf 가 가렸다)
  #   GR P1-3 (Codex 12-18 · 두 줄 그대로): od 가 성공했을 때만 끝 표지 '#' 를 붙이고, 그 표지까지 읽어야 (read -d '#') 성공 — bash 가 here-string 임시 입력을 못 만들거나
  #   (파일 크기 한도 · 5.0 호환 · fd 한도) 명령 치환이 깨지면 표지가 없어 read 가 실패 → 1 (전 판은 read 반환을 안 봐 빈 배열 → 반환 0 · 빈 글 = '계산 프로세스 0 개' 로 읽혔다)
  local _h _b _e="" IFS=$' \t\n'
  local -a _a=()
  printf -v "$1" '%s' ""
  _h=$(LC_ALL=C od -An -v -tx1 2>/dev/null < "$2" && printf '#') || return 1
  read -r -d '#' -a _a <<< "$_h" || return 1
  for _b in "${_a[@]}"; do
    case $_b in 0a|2[0-9a-f]|[3-6][0-9a-f]|7[0-9a-e]) _e+="\\x$_b";; *) return 2;; esac
  done
  printf -v "$1" '%b' "$_e"
}
smp_why() {  # smp_why <조회 종료> <smi_read 반환> — 실행 중 표본 실패 줄의 까닭 (종료 n · 못 읽음 · 꼴 다름 — GN P2-4 · GQ P1-1)
  printf '종료 %s' "$1"
  case $2 in 1) printf ' · 못 읽음';; *) [ "$1" = 0 ] && printf ' · 꼴 다름';; esac
  return 0
}
apps_q() {  # 계산 프로세스 조회 한 번 → APPS_RC (그 조회의 종료) · APPS_RD (smi_read 반환 — 0 읽음 · 1 못 읽음 · 2 바이트 검사 실패) ·
  #   APPS (stdout · stderr 합친 출력 · 끝 줄바꿈 그대로 · GN P2-3 — APPS_RD 가 0 일 때만 · 아니면 빈 글 · NUL 이 빠진 글 · 짧게 읽힌 글이 제한 문구 · 프로세스 표로 안 읽힌다)
  timeout -k "$SMI_K" "$SMI_T" nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits > "$SMI_D/a" 2>&1; APPS_RC=$?
  smi_read APPS "$SMI_D/a"; APPS_RD=$?
}
restricted() {  # 제한 갈래: 출력을 읽었다 (APPS_RD 0) · 종료 꼭 1 · 출력 = RESTRICTED_MSG 그대로 (끝 줄바꿈 0 개 또는 1 개만 — 빈 줄 더 · 빈칸 더 · 다른 줄은 아니다 · 사용자 결정 12-17 · GN P2-3)
  [ "$APPS_RD" = 0 ] && [ "$APPS_RC" = 1 ] && { [ "$APPS" = "$RESTRICTED_MSG" ] || [ "$APPS" = "$RESTRICTED_MSG"$'\n' ]; }
}
void_seal() {  # void_seal <폴더 이름> — VOID_RUNS 에 그 이름이 꼭 한 줄이면 기록한 봉인 sha256 · 아니면 빈 글 (셸 내장만 — 바깥 명령 실패가 '무효 아님' 으로 새지 않게)
  local n s v="" c=0
  while read -r n s; do [ -n "$n" ] && [ "$n" = "$1" ] && { v=$s; c=$((c + 1)); }; done <<< "$VOID_RUNS"
  [ "$c" = 1 ] && [[ $v =~ ^[0-9a-f]{64}$ ]] && printf '%s' "$v"
  return 0
}

home_ok() {  # 홈 · ~/work/runs 의 실제 경로 = $HOME 글자 — 실제 경로는 화면에 안 찍는다
  local hp
  hp=$(cd "$HOME" 2>/dev/null && pwd -P) || { say "⛔ 홈 폴더로 못 들어간다"; return 1; }
  [ "$hp" = "$HOME" ] || { say "⛔ 홈이 링크다 (실제 경로 ≠ \$HOME 글자) — 봉인 안 경로가 ~ 로 안 줄어든다 · 실제 경로 셸 (HOME=\"\$(cd ~ && pwd -P)\" bash) 에서 같은 블록을 (블록 문서 §2-1)"; return 1; }
  if [ "$(readlink -m "$RUNS")" != "$RUNS" ]; then   # GL R19: 아직 없어도 본다 (~/work 가 링크면 --run 이 만들 폴더가 홈 밖)
    say "⛔ ~/work/runs 의 실제 경로가 \$HOME/work/runs 가 아니다 (~/work 또는 ~/work/runs 가 링크) — 봉인에 계정 경로가 남는다"; return 1
  fi
  say "  홈     실제 경로 = \$HOME 글자 · ~/work/runs $([ -e "$RUNS" ] && echo 있음 || echo '없음 (실행 때 만든다)') ✓"
}

versions_ok() {  # 판 다섯 (결정 ⑤ 정확히 · torch 만 +로컬 꼬리) · CUDA 보임 → VERS_LINE (ibb 실행기 node.txt 와 같은 꼴)
  local out rc k want got n bad=0 cuda
  [ -x "$PY" ] || { say "⛔ uma python 이 없다 (~/apps/miniforge3/envs/uma/bin/python)"; return 1; }
  out=$(cd "$HOME" && timeout -k "$BIND_K" 300 "$PY" -I -c "$PROBE" 2>/dev/null); rc=$?
  [ "$rc" = 0 ] || { say "⛔ uma env 가져오기 실패 (fairchem · torch · ase · numpy · 종료 $rc)"; return 1; }
  VERS_LINE=""
  for k in python torch fairchem-core ase numpy; do
    case $k in python) want=$WANT_PYTHON;; torch) want=$WANT_TORCH;; fairchem-core) want=$WANT_FAIRCHEM;; ase) want=$WANT_ASE;; numpy) want=$WANT_NUMPY;; esac
    n=$(printf '%s\n' "$out" | grep -c "^$k=")
    got=$(printf '%s\n' "$out" | grep "^$k=" | head -1); got=${got#*=}
    if [ "$n" != 1 ] || [ -z "$got" ]; then say "⛔ $k 판을 못 읽었다 (탐침 줄 $n 개)"; bad=1; continue; fi
    VERS_LINE="$VERS_LINE${VERS_LINE:+ · }$k $got"
    if [ "$k" = torch ]; then [ "${got%%+*}" = "$want" ] || { say "⛔ $k $got ≠ $want (결박 고침이 받는 판 · 결정 ⑤) — 시작하지 않는다"; bad=1; }
    else [ "$got" = "$want" ] || { say "⛔ $k $got ≠ $want (결박 고침이 받는 판 · 결정 ⑤) — 시작하지 않는다"; bad=1; }; fi
  done
  cuda=$(printf '%s\n' "$out" | grep -x 'cuda=[01]' | tail -1)
  [ "$cuda" = cuda=1 ] || { say "⛔ torch 가 CUDA 를 못 본다 (GPU run 불가)"; bad=1; }
  [ "$bad" = 0 ] || return 1
  say "  판     $VERS_LINE · CUDA 보임 ✓"
}

ckpt_ok() {  # uma-s-1p1.pt 꼭 하나 · 실제 경로 홈 안 일반 파일 · 크기 · sha256 = 원장
  #   agy C-P3-3: find -L (링크된 캐시 하위 폴더 안의 둘째 파일도 센다) · 같은 실제 파일을 두 길로 만나면 하나로 센다 (실제 경로로 겹침 제거)
  local c n real sz h d hp
  hp=$(cd "$HOME" 2>/dev/null && pwd -P)
  c=$(for d in "$HOME/.cache/fairchem" "$HOME/.cache/huggingface"; do [ -e "$d" ] && find -L "$d" -name uma-s-1p1.pt 2>/dev/null; done)
  n=$(printf '%s\n' "$c" | grep . | while IFS= read -r d; do readlink -f "$d" || printf '%s\n' "$d"; done | sort -u | grep -c .)
  c=$(printf '%s\n' "$c" | grep -m1 .)
  [ "$n" = 1 ] || { say "⛔ 체크포인트 uma-s-1p1.pt 가 ~/.cache/fairchem · ~/.cache/huggingface 에 $n 개 (꼭 하나여야 — 어느 것을 열지 모른다 · 받지 않는다)"; return 1; }
  real=$(readlink -f "$c")
  [ -n "$real" ] && [ -f "$real" ] || { say "⛔ 체크포인트가 깨진 링크이거나 일반 파일이 아니다"; return 1; }
  case $real in "$hp"/*) ;; *) say "⛔ 체크포인트 실제 경로가 홈 밖이다 (봉인 안 경로가 ~ 로 안 줄어든다)"; return 1;; esac
  sz=$(stat -c %s "$real")
  [ "$sz" = "$CK_BYTES" ] || { say "⛔ 체크포인트 크기 $sz B ≠ 원장 $CK_BYTES B"; return 1; }
  h=$(sha256sum "$real" | cut -d' ' -f1)
  [ "$h" = "$CK" ] || { say "⛔ 체크포인트 sha256 ${h:0:16}… ≠ 원장 ${CK:0:16}…"; return 1; }
  CK_REL=$(tilde "$c")
  say "  체크포인트 uma-s-1p1.pt 1 개 · $sz B · sha256 ${CK:0:16}… = 원장 ✓"
}

gpu_ok() {  # 보이는 장 1 · 3090 · 카드 합계 ≤ 문턱 · 계산 프로세스마다 < 문턱 · 계산 프로세스 줄은 다 '정수, 정수' (그 밖 = 메모리 모름 · GL R17) · nvidia-smi 마다 한도 SMI_T 초 (+ SMI_K 초 뒤 KILL)
  #   제한 갈래 (사용자 결정 12-17 '합계와 사용률' · GN P1-2 · P2-3): 계산 프로세스 조회가 종료 꼭 1 · 출력이 바이트 그대로 RESTRICTED_MSG (끝 줄바꿈 0–1 개) 일 때만 →
  #   카드 합계 ≤ GPU_TOTAL_MAX · 표본 UTIL_N 개 (산술 반복 · UTIL_EVERY 초 간격 · sleep 실패 = 멈춤) 를 표본마다 한 조회 (memory.used,utilization.gpu) 로 —
  #   꼭 한 줄 · 칸 꼭 둘 · 칸마다 양끝 빈칸만 떼고 ^[0-9]{1,6}$ · 메모리 ≤ GPU_TOTAL_MAX · 사용률 ≤ UTIL_MAX · 유효 표본 3 개 → 통과 (GPU_MODE=restricted · 화면 '제한 갈래 ✓')
  #   비교는 다 '넘어야 통과' 꼴 ([ … -le … ] && … || 멈춤) — 비교 오류 (종료 2) 가 통과로 새지 않는다 (GN P2-3)
  #   GP P2-3: nvidia-smi 출력 (카드 · 계산 프로세스 · 표본) 은 다 파일로 먼저 받고 인쇄 가능한 ASCII · 줄바꿈만일 때만 셸 변수로 — NUL 이 빠진 글로 안 읽는다
  #   GQ P1-1: 그 파일은 smi_read 한 번 (열기 · 읽기 · 바이트 검사) 으로만 · 반환 코드부터 본다 — 못 읽음 · 짧게 읽고 실패 · 검사 실패는 다 멈춤
  local q n idx name used total np big unk s m u i rd nv=0 us=""
  GPU_MODE=""
  smi_dir || return 1
  timeout -k "$SMI_K" "$SMI_T" nvidia-smi --query-gpu=index,name,memory.used,memory.total --format=csv,noheader,nounits > "$SMI_D/q" 2>/dev/null || { say "⛔ nvidia-smi 실패 (오류 또는 ${SMI_T} 초 넘김) — GPU 를 못 본다"; return 1; }
  smi_read q "$SMI_D/q"; rd=$?
  case $rd in
    0) ;;
    2) say "⛔ nvidia-smi 카드 조회 출력에 NUL · 제어 바이트 (인쇄 가능한 ASCII · 줄바꿈 밖) 가 있다 — GPU 를 못 본다 · 계속이면 이 화면을 보내 주세요"; return 1;;
    *) say "⛔ nvidia-smi 카드 조회 출력을 못 읽었다 (열기 · 읽기 실패 — 짧게 읽힌 값을 쓰지 않는다 · GQ P1-1) — GPU 를 못 본다 · 계속이면 이 화면을 보내 주세요"; return 1;;
  esac
  n=$(printf '%s\n' "$q" | grep -c .)
  [ "$n" = 1 ] || { say "⛔ 보이는 GPU $n 장 ≠ 1"; return 1; }
  IFS=, read -r idx name used total <<< "$q"
  trim_sp name "$name"; trim_sp used "$used"; trim_sp total "$total"
  case $name in *"$GPU_NAME"*) ;; *) say "⛔ GPU 가 RTX 3090 이 아니다 ($name)"; return 1;; esac
  # 계산 프로세스 조회는 stdout · stderr 를 같이 받는다 — 제한 문구가 어느 쪽으로 오는지 모른다 (정상 길에 다른 줄이 섞여도 '정수, 정수' 가 아니면 멈춤 · 안전한 쪽)
  apps_q
  if restricted; then   # 제한 갈래 (검사 · 시작 때 · 드라이버 직전 같은 잣대)
    GPU_LINE="$name · 합계 $used / $total MiB · 계산 프로세스 조회 막힘"
    { int6 "$used" && [ "$used" -le "$GPU_TOTAL_MAX" ]; } ||
      { say "⛔ 다른 계산이 이 GPU 를 쓰고 있다 ($GPU_LINE · 제한 갈래 문턱: 합계 ≤ $GPU_TOTAL_MAX MiB · 합계는 정수 1–6 자리) — 빌 때 다시"; return 1; }
    for ((i = 1; i <= UTIL_N; i++)); do
      if [ "$i" -gt 1 ]; then
        sleep "$UTIL_EVERY" || { say "⛔ 표본 간격 대기 (sleep $UTIL_EVERY) 실패 — 제한 갈래 표본을 못 모은다 · 계속이면 이 화면을 보내 주세요"; return 1; }
      fi
      timeout -k "$SMI_K" "$SMI_T" nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader,nounits > "$SMI_D/s" 2>/dev/null ||
        { say "⛔ GPU 표본 조회 실패 (표본 $i · 제한 갈래 · 메모리 + 사용률 · 오류 또는 ${SMI_T} 초 넘김) — 남의 계산을 못 가린다 · 계속이면 이 화면을 보내 주세요"; return 1; }
      smi_read s "$SMI_D/s"; rd=$?; m=""; u=""   # GQ P1-1: 한 번 읽어 바이트 검사까지 — 반환 코드부터
      case $rd in
        0) s=${s%$'\n'}   # 꼭 한 줄 · 칸 꼭 둘 = 쉼표가 있고 두 칸이 다 정수 꼴 (줄바꿈 · 쉼표 · 빈칸이 칸에 더 들면 정수 꼴에서 떨어진다)
           case $s in *,*) trim_sp m "${s%%,*}"; trim_sp u "${s#*,}";; esac;;
        2) ;;   # GP P2-3: NUL · 제어 바이트 — 칸이 빈 채 아래 정수 꼴에서 멈춘다 (문구 그대로)
        *) say "⛔ GPU 표본 출력을 못 읽었다 (표본 $i · 제한 갈래 · 열기 · 읽기 실패 — 짧게 읽힌 값을 쓰지 않는다 · GQ P1-1) — 남의 계산을 못 가린다 · 계속이면 이 화면을 보내 주세요"; return 1;;
      esac
      { int6 "$m" && int6 "$u"; } ||
        { say "⛔ GPU 표본 꼴이 '정수, 정수' 한 줄이 아니다 (표본 $i · 제한 갈래 · 빈 줄 더 · 여러 줄 · 칸 수 · [N/A] · 소수 · 안쪽 빈칸 · 7 자리 넘음 · NUL · 제어 바이트) — 남의 계산을 못 가린다 · 계속이면 이 화면을 보내 주세요"; return 1; }
      us="$us${us:+ · }$m/$u"
      { [ "$m" -le "$GPU_TOTAL_MAX" ] && [ "$u" -le "$UTIL_MAX" ]; } ||
        { say "⛔ 다른 계산이 이 GPU 를 쓰고 있다 ($GPU_LINE → 표본 (메모리 MiB / 사용률 %) $us · 제한 갈래 문턱: 표본마다 메모리 ≤ $GPU_TOTAL_MAX MiB · 사용률 ≤ $UTIL_MAX %) — 빌 때 다시"; return 1; }
      nv=$((nv + 1))
    done
    [ "$nv" -ge 3 ] ||
      { say "⛔ 제한 갈래 유효 표본 $nv 개 (UTIL_N $UTIL_N · 3 개 이상이어야) — 남의 계산을 못 가린다"; return 1; }
    GPU_LINE="$GPU_LINE → 표본 $nv 개 (메모리 MiB / 사용률 %: $us)"
    GPU_MODE=restricted
    say "  GPU    제한 갈래 ✓ — $GPU_LINE (계산 프로세스 조회가 막힌 기계 · 사용자 결정 12-17 '합계와 사용률' · 12-21 V1 한 번 사용률 조건 뺌 · 문턱 합계 · 표본마다 메모리 ≤ $GPU_TOTAL_MAX MiB · 사용률 ≤ $UTIL_MAX %)"
    return 0
  fi
  [ "$APPS_RC" = 0 ] || { say "⛔ nvidia-smi 계산 프로세스 조회 실패 (종료 $APPS_RC$(case $APPS_RD in 0) ;; 2) echo ' · 출력에 NUL · 제어 바이트';; *) echo ' · 출력 못 읽음';; esac) · 오류 또는 ${SMI_T} 초 넘김 — 제한 갈래는 종료 1 + 꼭 그 한 줄일 때만)"; return 1; }
  case $APPS_RD in   # GQ P1-1: 반환 코드부터 — 읽었을 때만 프로세스 표로 본다 (못 읽은 출력을 빈 표로 읽지 않는다)
    0) ;;
    2) say "⛔ nvidia-smi 계산 프로세스 조회 출력에 NUL · 제어 바이트 (인쇄 가능한 ASCII · 줄바꿈 밖) 가 있다 — 남의 계산을 못 가린다 · 계속이면 이 화면을 보내 주세요"; return 1;;   # GP P2-3
    *) say "⛔ nvidia-smi 계산 프로세스 조회 출력을 못 읽었다 (열기 · 읽기 실패 — 빈 표로 읽지 않는다 · GQ P1-1) — 남의 계산을 못 가린다 · 계속이면 이 화면을 보내 주세요"; return 1;;
  esac
  # GL R17 (agy C-P3-1): 빈 줄이 아닌 줄은 다 '정수, 정수' 여야 한다 — 쉼표 없는 [N/A] · 'Insufficient Permissions' 같은 줄을 빈 목록으로 읽지 않는다
  np=$(printf '%s\n' "$APPS" | awk 'NF > 0 {c++} END {print c + 0}')
  big=$(printf '%s\n' "$APPS" | awk -v m="$GPU_PROC_MAX" '/^[ \t]*[0-9]+,[ \t]*[0-9]+[ \t]*$/ { split($0, f, ","); if (f[2] + 0 >= m) c++ } END {print c + 0}')
  unk=$(printf '%s\n' "$APPS" | awk 'NF > 0 && !/^[ \t]*[0-9]+,[ \t]*[0-9]+[ \t]*$/ {c++} END {print c + 0}')
  GPU_LINE="$name · 합계 $used / $total MiB · 계산 프로세스 $np 개"
  if [ "$unk" != 0 ]; then
    say "⛔ GPU 계산 프로세스 줄 $unk 개가 '정수, 정수' 가 아니다 (메모리 모름 $unk — [N/A] · 권한 · 오류 줄이면 남의 계산을 못 가린다) — 빌 때 다시 · 계속이면 이 화면을 보내 주세요"
    return 1
  fi
  { int6 "$used" && [ "$used" -le "$GPU_TOTAL_MAX" ] && [ "$big" = 0 ]; } || {
    say "⛔ 다른 계산이 이 GPU 를 쓰고 있다 ($GPU_LINE · 문턱: 합계 ≤ $GPU_TOTAL_MAX MiB (정수 1–6 자리) · 계산 프로세스마다 < $GPU_PROC_MAX MiB · 넘는 프로세스 $big) — 빌 때 다시"
    return 1
  }
  GPU_MODE=procs
  say "  GPU    $GPU_LINE ✓ (문턱 합계 ≤ $GPU_TOTAL_MAX · 프로세스마다 < $GPU_PROC_MAX MiB)"
}

bind_ok() {  # GL R11 (Codex B7): 같은 env 의 CPU 에서 실물 make_calc_bound 1 회 → 체크포인트 = 원장 · fairchem 판 · 보조 두 파일 핀 · weights_match
  #   판정 (드라이버 v1_bind_probe_report = v1-judge 와 같은 잣대) 은 탐침의 종료 0 과 bind_problem 줄 0 개 · 여기서 ckpt · fairchem · weights_match 줄을 한 번 더 맞댄다
  local out rc why probs aux secs
  out=$(cd "$HOME" && CUDA_VISIBLE_DEVICES= timeout -k "$BIND_K" "$BIND_T" "$PY" -I -c "$BINDPROBE" "$REPO/tools/wad" "$CK" 2>/dev/null); rc=$?
  case $rc in 124|137) say "⛔ 결박 탐침이 $BIND_T 초 안에 안 끝났다 (CPU 실물 make_calc_bound · 종료 $rc — 137 = TERM 뒤 $BIND_K 초에 KILL) — 이 화면을 보내 주세요"; return 1;; esac
  why=$(printf '%s\n' "$out" | grep -m1 '^bind_why=' | cut -d= -f2- | cut -c1-300)
  probs=$(printf '%s\n' "$out" | grep '^bind_problem=' | cut -d= -f2- | paste -sd';' - | cut -c1-300)
  aux=$(printf '%s\n' "$out" | grep -m1 '^bind_aux=' | cut -d= -f2- | cut -c1-160)
  secs=$(printf '%s\n' "$out" | grep -m1 '^bind_secs=' | cut -d= -f2- | cut -c1-12)
  if [ "$rc" != 0 ] || [ -n "$why" ] || [ -n "$probs" ] || [ "$(printf '%s\n' "$out" | grep -cxF "bind_ckpt=$CK")" != 1 ] ||
     [ "$(printf '%s\n' "$out" | grep -cxF "bind_fairchem=$WANT_FAIRCHEM")" != 1 ] || [ "$(printf '%s\n' "$out" | grep -cxF 'bind_weights_match=True')" != 1 ]; then
    say "⛔ 결박 탐침 못 넘음 (종료 $rc) — ${why:-${probs:-체크포인트 · fairchem 판 · weights_match 줄이 기대와 다르다}} — 시작하지 않는다 (이 화면을 보내 주세요)"; return 1
  fi
  say "  결박   CPU 실물 make_calc_bound 1 회 (모델만 · 에너지 평가 없음 · ${secs:-?} 초) · 체크포인트 ${CK:0:16}… = 원장 · fairchem $WANT_FAIRCHEM · 보조 ${aux:-?} = 고정값 · weights_match ✓"
}

argv_is() {  # argv_is <pid> <argv[1] 끝> <argv[2]> [argv[3]] — /proc 의 인자 줄로 그 프로세스가 맞는지 (pgrep 글자 셈 대신)
  local a
  mapfile -t a < <(tr '\0' '\n' 2>/dev/null < /proc/"$1"/cmdline)
  [ "${#a[@]}" -ge 3 ] && case ${a[1]} in *"$2") true;; *) false;; esac && [ "${a[2]}" = "$3" ] && { [ -z "${4:-}" ] || [ "${a[3]:-}" = "$4" ]; }
}

dup_ok() {  # $1 = check | run — 두 번째 사본 · 이전 런 (봉인된 폴더 가운데 무효 런 — 이름이 VOID_RUNS 에 있고 봉인이 일반 파일 · sha256 = 기록한 값 — 만 뺀다 · 카드 개정 5)
  local x d f n v nvoid=0
  if [ "$1" = check ] && tmux has-session -t "=$SESSION" 2>/dev/null; then
    say "⛔ tmux 세션 $SESSION 이 이미 있다 — 두 번째 사본을 띄우지 않는다 (감시 화면을 보내 주세요)"; return 1
  fi
  for x in $(pgrep -f "gb_theta_uma.py" 2>/dev/null); do
    case "$(cat /proc/"$x"/comm 2>/dev/null)" in python*) ;; *) continue;; esac
    if tr '\0' '\n' 2>/dev/null < /proc/"$x"/cmdline | grep -qE "/work/runs/${SESSION}_[^/]*/out$"; then
      say "⛔ θ V1 드라이버가 이미 돈다 (PID $x) — 두 번째 사본을 띄우지 않는다"; return 1
    fi
  done
  for x in $(pgrep -f "run_gb_theta_uma_kgy.sh" 2>/dev/null); do
    [ "$x" = "$$" ] && continue
    if argv_is "$x" /run_gb_theta_uma_kgy.sh --run; then say "⛔ 다른 θ V1 실행기가 돈다 (PID $x) — 두 번째 사본을 띄우지 않는다"; return 1; fi
  done
  for f in "$RUNS"/"${SESSION}"_*/out/v1_uma_energies.json; do   # 봉인된 폴더 (봉인 이름이 있으면 — 링크 · 깨진 링크도 센다)
    [ -e "$f" ] || [ -L "$f" ] || continue
    n=${f%/out/v1_uma_energies.json}; n=${n##*/}; v=$(void_seal "$n")
    if [ -n "$v" ] && [ -f "$f" ] && [ ! -L "$f" ] && [ "$(sha256sum < "$f" 2>/dev/null | cut -c1-64)" = "$v" ]; then
      say "  무효   ~/work/runs/$n — 봉인 = 기록한 무효 봉인 ${v:0:16}… (카드 개정 5 · 사용자 12-18 · 회수 · 판정 안 함) · 봉인된 폴더 검사에서 뺀다"; nvoid=$((nvoid + 1)); continue
    fi
    say "⛔ 봉인된 $SESSION 폴더가 이미 있다 (~/work/runs/$n${v:+ — 무효 목록의 이름인데 봉인이 기록한 무효 봉인이 아니다 (일반 파일 · sha256)}) — 다시 내지 않는다 (봉인은 한 번)"; return 1
  done
  for d in "$RUNS"/"${SESSION}"_*/; do
    [ -d "$d" ] || continue
    [ "$1" = run ] && [ "${d%/}" = "${R:-}" ] && continue
    [ -s "$d/done.txt" ] || { say "⛔ 끝나지 않은 $SESSION 폴더가 있다 (~/work/runs/$(basename "$d")) — 도는 중이거나 끊겼다 · 다시 내지 않는다 (감시 화면을 보내 주세요)"; return 1; }
  done
  say "  사본   tmux $SESSION · 도는 θ V1 드라이버 · 실행기 · 봉인된 폴더 (무효 런 $nvoid 빼고) · 끝나지 않은 폴더 없음 ✓"
}

code_list() {  # $1 = 뿌리 — 핀 여섯 (CODE_FILES 차례) 의 '<sha256>  <경로>' 줄 (블록 PIN_CODE 와 같은 꼴) · 못 읽으면 1
  local f h
  for f in $CODE_FILES; do
    h=$(sha256sum < "$1/$f" 2>/dev/null | cut -c1-64); [[ $h =~ ^[0-9a-f]{64}$ ]] || return 1
    printf '%s  %s\n' "$h" "$f"
  done
}
code_copy() {  # GM P2-d: 핀 여섯 + 1 단계 정본 (드라이버가 REPO/db/raw 에서 대조 · 드라이버 상수가 지킨다) 을 계산 폴더 code/ 로 — 드라이버 · preflight 는 이 사본에서 돈다
  local f
  mkdir -p "$R/code/tools/wad" "$R/code/$V1REF" || return 1
  for f in $CODE_FILES; do cp -- "$REPO/$f" "$R/code/$f" || return 1; done
  cp -- "$REPO/$V1REF"/[0-9][0-9]_*.in "$REPO/$V1REF/manifest.json" "$REPO/$V1REF/SHA256SUMS" "$R/code/$V1REF/"
}
code_ok() {  # 계산 폴더 code/ 의 핀 여섯 목록 sha256 = PC (블록이 넘긴 PIN_CODE 여섯 줄의 sha256) — 어긋나면 지금 목록 (앞 16 자) 을 찍는다
  local l
  l=$(code_list "$R/code") && [ "$(printf '%s\n' "$l" | sha256sum | cut -c1-64)" = "$PC" ] && return 0
  say "⛔ 코드 사본 (계산 폴더 code/) 핀 여섯의 sha256 목록 ≠ 블록 핀 (PC ${PC:0:16}…) — 지금 사본:"
  printf '%s\n' "$l" | awk 'NF == 2 { print "    " substr($1, 1, 16) "…  " $2 }'
  return 1
}

check() {
  local bad=0
  trap '[ -z "$SMI_D" ] || rm -rf -- "$SMI_D"' EXIT   # GP P2-3: nvidia-smi 출력 임시 폴더 (smi_dir) — 끝날 때 지운다
  home_ok || bad=1
  dup_ok check || bad=1
  versions_ok || bad=1
  ckpt_ok || bad=1
  gpu_ok || bad=1
  if [ "$bad" = 0 ]; then bind_ok || bad=1   # GL R11: 앞이 다 넘었을 때만 (CPU 로 모델을 세우는 데 몇십 초 · 거부가 있으면 안 돌린다)
  else say "  결박   건너뜀 — 앞 검사가 다 넘어야 CPU 탐침을 돌린다"; fi
  [ "$bad" = 0 ] && say "  ✓ 검사 다 통과 (판 · 체크포인트 · 홈 · GPU · 사본 · 결박)"
  [ "$bad" = 0 ]
}

run() {
  local ID=$1 T0 START prc=- drc=- rc h want got SMI="" WD="" DPID="" CDRV
  PC=$2
  [[ $ID =~ ^[0-9]{8}_[0-9]{6}$ ]] || { say "⛔ ID 꼴이 아니다 (YYYYmmdd_HHMMSS): $ID"; exit 2; }
  [[ $PC =~ ^[0-9a-f]{64}$ ]] || { say "⛔ 코드 핀 목록 sha256 (PC — 블록 PIN_CODE 여섯 줄의 sha256) 꼴이 아니다"; exit 2; }
  R=$RUNS/${SESSION}_$ID; CDRV=$R/code/tools/wad/gb_theta_uma.py
  [ ! -e "$R" ] || { say "⛔ ~/work/runs/${SESSION}_$ID 가 이미 있다 — V1 은 전용 새 폴더에서만 (기존 폴더 · 봉인 보존)"; exit 2; }
  mkdir -p "$RUNS" && mkdir "$R" || { say "⛔ 계산 폴더를 못 만들었다"; exit 2; }
  cd "$R" || exit 2
  T0=$(date +%s); START=$(date '+%Y-%m-%dT%H:%M:%S%z')
  echo "$$" > run.pid
  mkdir .run.lock 2>/dev/null || { say "⛔ 같은 폴더 잠금 충돌 (.run.lock)"; exit 5; }
  printf 'PID=%s AT=%s\n' "$$" "$(date '+%F %T')" > .run.lock/owner.txt
  fin() { printf 'RC=%s WALL_S=%s START=%s END=%s PREFLIGHT_RC=%s DRIVER_RC=%s\n' "$1" "$(( $(date +%s) - T0 ))" "$START" "$(date '+%Y-%m-%dT%H:%M:%S%z')" "$prc" "$drc" > done.txt; }
  stop() { echo "STOP: $2" > STOPPED.txt; echo "[$(date '+%F %T')] 멈춤 rc=$1 · $2" >> chain.log; fin "$1"; exit "$1"; }
  gpu_note() {  # 제한 갈래로 넘었으면 chain.log 에 한 줄 (사용자 결정 12-17 · 화면 · gates.txt 에는 gpu_ok 가 '제한 갈래 ✓' 줄을 이미 남겼다)
    [ "$GPU_MODE" = restricted ] || return 0
    echo "[$(date '+%F %T')] GPU 제한 갈래 — 계산 프로세스 조회 막힘 · 카드 합계 · 표본 (메모리 · 사용률) 으로 남의 계산 없음 (사용자 결정 12-17 '합계와 사용률' · $GPU_LINE)" >> chain.log
  }
  gpu_node_last() {  # GN P2-4: 드라이버 직전 문턱이 넘은 갈래를 node.txt 에 따로 한 줄 (첫 검사는 프로세스 표 · 직전은 제한 갈래로 바뀐 꼴도 node.txt 에 남게)
    case $GPU_MODE in
      restricted) echo "GPU 제한 갈래 (드라이버 직전) — 계산 프로세스 조회 막힘 (종료 1 · '$RESTRICTED_MSG') · $GPU_LINE";;
      *) echo "GPU 프로세스 표 (드라이버 직전) — $GPU_LINE";;
    esac >> node.txt
  }
  smp_fail() {  # GN P2-4: 실행 중 표본 실패 — 시각 · 무엇 · 실패 상태를 chain.log 에 한 줄 (멈추지 않는다 · 사용자 결정 12-17: 시작 뒤 경합은 표본만)
    echo "[$(date '+%F %T')] GPU 표본 실패 — $1 (실행 중 · 멈추지 않는다)" >> chain.log
  }
  drv_alive() {  # $1 PID — 이 런의 드라이버 (인자에 $R/out) 가 아직 살아 있나 (좀비 · PID 재사용 · 남의 프로세스는 아니라고 본다)
    local st; st=$(sed -E 's/^[0-9]+ \(.*\) ([A-Z]).*/\1/' "/proc/$1/stat" 2>/dev/null) && [ -n "$st" ] && [ "$st" != Z ] &&
      tr '\0' '\n' < "/proc/$1/cmdline" 2>/dev/null | grep -qxF -- "$R/out"
  }
  term_kill() {  # $1 PID — TERM 을 보내고 KILL_GRACE_S 초 안에 안 죽으면 KILL (agy C-P3-2 · 한도 감시 · 신호 길이 같이 쓴다)
    local i
    drv_alive "${1:-0}" || return 0
    kill -TERM "$1" 2>/dev/null
    for i in $(seq "$KILL_GRACE_S"); do drv_alive "$1" || return 0; sleep 1; done
    drv_alive "$1" || return 0
    echo "[$(date '+%F %T')] TERM 뒤 $KILL_GRACE_S 초에도 드라이버가 살아 있다 — KILL" >> chain.log
    kill -KILL "$1" 2>/dev/null; return 0
  }
  cleanup() { [ -n "$SMI" ] && kill "$SMI" 2>/dev/null; [ -n "$WD" ] && kill "$WD" 2>/dev/null; rm -rf "$R/.run.lock"; [ -z "$SMI_D" ] || rm -rf -- "$SMI_D"; }
  trap cleanup EXIT
  trap 'term_kill "$DPID"; stop 143 "끊김 (신호)"' TERM INT HUP
  echo "[$(date '+%F %T')] 시작 — 검사 (판 · 체크포인트 · 홈 · GPU · 사본)" >> chain.log
  { home_ok && dup_ok run && versions_ok && ckpt_ok && gpu_ok; } > gates.txt 2>&1 || stop 2 "검사 거부 — $(grep -m1 '⛔' gates.txt)"
  gpu_note
  [ -f "$DRV" ] || stop 2 "드라이버 없음 (tools/wad/gb_theta_uma.py)"
  # GM P2-d: 전용 코드 사본 — 핀 여섯을 code/ 로 복사한 직후 목록 sha256 = 블록 핀 (PC) · 드라이버 · preflight 는 이 사본에서 · 드라이버 바로 앞에 한 번 더
  code_copy || stop 2 "코드 사본 (code/) 을 못 만들었다"
  { echo "— 코드 사본 (code/ · 핀 여섯 = 블록 핀)"; code_ok; } >> gates.txt 2>&1 || stop 2 "코드 사본 sha256 목록 ≠ 블록 핀 — 판이 블록과 다르다 (worktree 가 검사 뒤 바뀜 · gates.txt)"
  echo "[$(date '+%F %T')] 코드 사본 code/ (핀 여섯 = 블록 핀 ${PC:0:16}…)" >> chain.log
  mkdir -p in out
  [ -f "$SRC/manifest.json" ] && [ -f "$SRC/SHA256SUMS" ] || stop 2 "입력 폴더에 manifest.json · SHA256SUMS 가 없다"
  for f in "$SRC"/[0-9][0-9]_*.in "$SRC"/manifest.json "$SRC"/SHA256SUMS; do
    cp "$f" in/ || stop 2 "복사 실패 $(basename "$f")"
  done
  (cd in && sha256sum -c --quiet SHA256SUMS) > /dev/null 2>&1 || stop 3 "입력 sha256 불일치 (SHA256SUMS 와 사본이 다르다)"
  { echo "기계   공유 RTX 3090 한 장 (Slurm 없음 · tmux $SESSION)"
    timeout -k "$SMI_K" "$SMI_T" nvidia-smi --query-gpu=index,name,driver_version,memory.total --format=csv,noheader
    echo "MODE=v1-run PLANE=- CPU=$OMP_NUM_THREADS HF_HUB_OFFLINE=$HF_HUB_OFFLINE"
    echo "$VERS_LINE"
    echo "commit $(git -C "$REPO" rev-parse HEAD 2>/dev/null || echo 없음) · 드라이버 sha256 $(sha256sum "$CDRV" | cut -d' ' -f1)"
    echo "실행기 sha256 $(sha256sum "$SELF" | cut -d' ' -f1)"
    echo "코드 사본 sha256 목록 $PC (블록 핀 · 시작 직전 다시 대조)"
    echo "체크포인트 $CK_REL · $CK_BYTES B · sha256 $CK (원장 기준_체크포인트)"
    echo "GPU 문턱 합계 ≤ $GPU_TOTAL_MAX MiB · 계산 프로세스마다 < $GPU_PROC_MAX MiB · 시작 때 $GPU_LINE"
    if [ "$GPU_MODE" = restricted ]; then
      echo "GPU 제한 갈래 — 계산 프로세스 조회 막힘 (종료 1 · '$RESTRICTED_MSG') · 카드 합계 ≤ $GPU_TOTAL_MAX MiB · 표본 $UTIL_N 개 (${UTIL_EVERY} 초 간격 · 메모리 + 사용률 한 조회) 마다 메모리 ≤ $GPU_TOTAL_MAX MiB · 사용률 ≤ $UTIL_MAX % (사용자 결정 12-17 '합계와 사용률' · 12-21 V1 한 번 사용률 조건 뺌 = 100 · D-2026-12-21-dem-req03-gb-theta-uma-amend6-v1-util-gate-off)"
    fi
    echo "시작 $START"; } > node.txt 2>&1
  "$PY" -I -u "$CDRV" v1-run --src "$R/in" --out "$R/out" --preflight > preflight.log 2>&1; prc=$?
  [ "$prc" = 0 ] || stop 2 "드라이버 preflight 거부 (preflight.log)"
  { echo "— 시작 직전 GPU 다시"; gpu_ok; } >> gates.txt 2>&1 || stop 2 "GPU 문턱 — 시작 직전 다른 계산이 GPU 를 쓰고 있다 (gates.txt)"
  gpu_note
  gpu_node_last   # GN P2-4: 드라이버 직전 갈래를 node.txt 에
  { echo "— 시작 직전 코드 사본 다시 (code/ · 핀 여섯 = 블록 핀)"; code_ok; } >> gates.txt 2>&1 || stop 2 "시작 직전 코드 사본 sha256 목록 ≠ 블록 핀 — 사본이 바뀌었다 (gates.txt)"
  echo "[$(date '+%F %T')] 시작 v1-run (GPU · 한도 $((LIMIT_S / 3600)) 시간 · 코드 사본 code/)" >> chain.log
  "$PY" -I -u "$CDRV" v1-run --src "$R/in" --out "$R/out" --device cuda --ckpt_sha256 "$CK" >> run.log 2>&1 < /dev/null & DPID=$!
  echo "$DPID" > driver.pid
  # 표본 · 한도 감시 — sleep 을 자식으로 두고 wait (TERM 이 오면 바로 깨어 그 sleep 을 지우고 끝 · 남는 sleep 없음 · agy C-P3-2)
  #   프로세스 표본이 제한 문구 (종료 1 · 바이트 그대로 그 한 줄) 면 그 표본 대신 카드 사용률 (gpu_util.csv) — 사용자 결정 12-17 · 멈추지 않는다 (시작 뒤 경합은 표본만)
  #   GN P2-4: 표본 조회가 실패하거나 꼴 ('정수, 정수' 한 줄) 이 다르면 그 표본은 csv 에 안 넣고 시각 · 무엇 · 종료를 chain.log 에 (smp_fail · 조용히 0 개로 끝나지 않게)
  #   GP P2-3: 표본도 파일로 먼저 받고 바이트 검사를 넘을 때만 셸 변수로 — NUL · 제어 바이트면 그 표본은 '꼴 다름' (카드) · 'NUL · 제어 바이트' (계산 프로세스) 로 chain.log 에
  #   GQ P1-1: 표본 파일도 smi_read 한 번 — 못 읽으면 (열기 · 읽기 실패 · 짧은 읽기) 그 표본은 CSV 에 안 쓰고 chain.log 에 '못 읽음' (멈추지 않는다)
  ( sp=""; trap '[ -n "$sp" ] && kill "$sp" 2>/dev/null; exit 0' TERM   # SMI_D = 드라이버 직전 gpu_ok 가 만든 폴더 (못 만들면 그 문턱에서 멈췄다 · 그새 지워지면 표본마다 chain.log 에 실패 줄)
    while :; do
      timeout -k "$SMI_K" "$SMI_T" nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits > "$SMI_D/m" 2>/dev/null; gc=$?; smi_read g "$SMI_D/m"; rd=$?; g=${g%$'\n'}
      if [ "$gc" = 0 ] && [ "$rd" = 0 ] && [[ $g =~ ^[0-9]+,\ *[0-9]{1,6}$ ]]; then printf '%s\n' "$g" >> gpumem.csv; else smp_fail "카드 메모리 ($(smp_why "$gc" "$rd"))"; fi
      apps_q
      if restricted; then
        timeout -k "$SMI_K" "$SMI_T" nvidia-smi --query-gpu=index,utilization.gpu --format=csv,noheader,nounits > "$SMI_D/u" 2>/dev/null; gc=$?; smi_read g "$SMI_D/u"; rd=$?; g=${g%$'\n'}
        if [ "$gc" = 0 ] && [ "$rd" = 0 ] && [[ $g =~ ^[0-9]+,\ *[0-9]{1,6}$ ]]; then printf '%s\n' "$g" >> gpu_util.csv; else smp_fail "카드 사용률 (제한 갈래 · $(smp_why "$gc" "$rd"))"; fi
      elif [ "$APPS_RC" = 0 ] && [ "$APPS_RD" = 0 ]; then
        printf '%s\n' "$APPS" | awk -F', *' -v p="$DPID" '$1 == p { print "ours, " $2 }' >> gpu_ours.csv
      else
        smp_fail "계산 프로세스 (종료 $APPS_RC$(case $APPS_RD in 0) ;; 2) echo ' · NUL · 제어 바이트';; *) echo ' · 못 읽음';; esac))"
      fi
      sleep "$SMI_EVERY" & sp=$!; wait "$sp"; sp=""
    done ) & SMI=$!
  ( sp=""; trap '[ -n "$sp" ] && kill "$sp" 2>/dev/null; exit 0' TERM
    sleep "$LIMIT_S" & sp=$!; wait "$sp"; sp=""
    echo "[$(date '+%F %T')] 한도 $((LIMIT_S / 3600)) 시간 — 드라이버를 멈춘다" >> chain.log
    term_kill "$DPID" ) & WD=$!
  wait "$DPID"; drc=$?; rc=$drc; DPID=""
  kill "$SMI" "$WD" 2>/dev/null; SMI=""; WD=""
  if [ "$rc" = 0 ]; then
    h=$(sha256sum out/v1_uma_energies.json 2>/dev/null | cut -d' ' -f1)
    want=$(awk 'NF > 0 {c++; if (c == 1) x = $1} END {if (c == 1) print x}' out/v1_uma_energies.json.sha256 2>/dev/null)
    if ! [[ $want =~ ^[0-9a-f]{64}$ ]] || [ "$want" != "$h" ]; then
      stop 4 "V1 봉인 파일 (out/v1_uma_energies.json · .sha256) 누락 또는 sha256 불일치 (run.log)"
    fi
    grep -qx "sealed_sha256=$h" out/progress.txt 2>/dev/null || stop 4 "progress.txt 가 이 봉인을 가리키지 않는다"
    "$PY" -I -c "$SEALCHK" out/v1_uma_energies.json "$CK" "$(sha256sum < "$CDRV" | cut -c1-64)" 2>/dev/null ||
      stop 4 "봉인의 체크포인트 sha256 (calc 의 checkpoint_sha256 · checkpoint · loaded_checkpoint_sha256) ≠ 원장 ${CK:0:16}… · 또는 최상위 driver_sha256 ≠ 사본 드라이버 · 중복 키 — 봉인은 그대로 두고 쓰지 않는다"
    echo "[$(date '+%F %T')] 끝 (봉인)" >> chain.log
  elif [ "$rc" = 6 ]; then
    stop 6 "V1 모드에서 허용되지 않은 종료 코드 (후보 0 은 훑기 전용 · 봉인 없음 · run.log)"
  else
    case $rc in 2) got="거부 (입력 · UMA 결박)";; 3) got="판정 못 함";; 4) got="드라이버 멈춤 (유한하지 않은 에너지 · 구조 오류)";; 143) got="끊김 (한도 · 신호)";;
      137) got="끊김 (한도 · TERM 뒤에도 살아 있어 KILL)";; *) got="비정상 종료";; esac
    stop "$rc" "rc=$rc · $got (run.log)"
  fi
  fin 0
  exit 0
}

selftest() {  # 가짜 HOME · python · nvidia-smi · tmux · sha256sum + 이 파일 · tools/wad/*.py · 입력의 임시 사본 — 사본 실행기를 자식으로 불러 검사 · 실행 길 (음성 포함)
  #   FAILFAST=1 이면 첫 실패에서 끝 (변이 시험용 · 시험 스크립트 test_theta_v1_kgy_block.sh --mutate 가 쓴다)
  local H M RT RN ok=0 bad=0 out rc sha_real py3 id r bg i
  ST_T=$(mktemp -d); H=$ST_T/home; M=$ST_T/mock; RT=$ST_T/repo; sha_real=$(command -v sha256sum); py3=$(command -v python3); T=$ST_T; ST_M=$M
  #   가짜 드라이버 (잠자는 python · 인자에 이 임시 폴더) 도 끝에 KILL — 실행기를 깬 변이 (한도 · 신호 길) 가 남긴 드라이버가 다음 selftest 의 사본 검사에 걸려
  #   c01 부터 빨개지는 일 (GN-B 변이 시험에서 m50 뒤 52 개가 다 c01 · 거짓 빨강) 을 막는다
  st_cleanup() { local p; for p in $(cat "$ST_M/drivers" 2>/dev/null); do tr '\0' ' ' 2>/dev/null < "/proc/$p/cmdline" | grep -qF "$ST_T" && kill -KILL "$p" 2>/dev/null; done
    for p in $(cat "$ST_M/dummies" 2>/dev/null); do pkill -P "$p" 2>/dev/null; kill "$p" 2>/dev/null; done; if [ "${ST_KEEP:-0}" = 1 ]; then echo "  (selftest 임시 폴더 남김: $ST_T)"; else rm -rf "$ST_T"; fi; }
  trap st_cleanup EXIT
  mkdir -p "$H/apps/miniforge3/envs/uma/bin" "$H/.cache/fairchem/models--facebook--UMA/snapshots/s0/checkpoints" "$T/bin" "$M" "$RT/tools/wad" "$RT/db/inputs/dem_req03_gb_sep_2026_12_07"
  mkdir -p "$RT/db/raw/dem_req03_gb_sep_010_398866"   # 드라이버의 정본 대조 폴더 (V1_SRC_DEFAULT · 드라이버 상수가 지킨다)
  cp "$REPO"/tools/wad/*.py "$RT/tools/wad/" && cp "$SELF" "$RT/tools/wad/run_gb_theta_uma_kgy.sh" && cp -r "$SRC" "$RT/db/inputs/dem_req03_gb_sep_2026_12_07/" &&
    cp "$REPO"/db/raw/dem_req03_gb_sep_010_398866/[0-9][0-9]_*.in "$REPO"/db/raw/dem_req03_gb_sep_010_398866/manifest.json "$REPO"/db/raw/dem_req03_gb_sep_010_398866/SHA256SUMS "$RT/db/raw/dem_req03_gb_sep_010_398866/" ||
    { echo "selftest: 사본 실패"; return 1; }
  RN=$RT/tools/wad/run_gb_theta_uma_kgy.sh
  PCX=$(for f in $CODE_FILES; do printf '%s  %s\n' "$("$sha_real" < "$RT/$f" | cut -c1-64)" "$f"; done | "$sha_real" | cut -c1-64)   # 블록 PIN_CODE 꼴 목록의 sha256 (= 블록 ⑤ 가 넘길 값)
  truncate -s "$CK_BYTES" "$H/.cache/fairchem/models--facebook--UMA/snapshots/s0/checkpoints/uma-s-1p1.pt"
  printf 'python=3.11.15\ntorch=2.8.0+cu128\nfairchem-core=2.21.0\nase=3.29.0\nnumpy=2.4.6\ncuda=1\n' > "$M/versions.ok"
  cat > "$T/bin/nvidia-smi" <<EOF
#!/bin/bash
# 가짜 nvidia-smi — smi_termign = 카드 조회가 TERM 을 무시하고 30 초 잠 (timeout -k 시험 · 끝나면 smi_after) · code_drift_at = 카드 조회 n 번째에 계산 폴더 code/ 의 relax_uma_d3.py 를 바꿈 ·
#   apps_restricted = 계산 프로세스 조회가 이 파일 바이트 그대로 (종료 apps_restricted_rc · 기본 1 · apps_restricted_err 면 stderr 로 · apps_restricted_after=n 이면 n 번째 조회 뒤부터만) ·
#   util = 사용률 표본 값 (부를 때마다 다음 줄 · 끝나면 마지막 줄) · smem = 표본 메모리 값 (같은 꼴 · 없으면 gpu 셋째 칸) · sraw_<n> = n 번째 표본 출력 바이트 그대로 ·
#   util_fail · util_multi (두 줄) · util_hang (TERM 무시 30 초 · 끝나면 util_after) — 표본 조회 (memory.used,utilization.gpu) · 옛 사용률 단독 조회 (utilization.gpu) 둘 다
#   (옛 단독 조회는 고치기 전 실행기에 같은 시험을 돌려 빨간불을 보려고 남긴다 · GN P1-2) · run_mem_fail · run_util_fail · run_apps_fail = 실행 중 (driver.pid 뒤) 표본 조회 실패 ·
#   run_mem_garbage · run_util_garbage = 실행 중 표본이 종료 0 인데 꼴이 다름 (GN P2-4) ·
#   run_mem_raw · run_util_raw · run_apps_raw = 실행 중 (driver.pid 뒤) 표본 출력을 이 파일 바이트 그대로 (NUL 포함 · run_apps_raw 의 PID 는 드라이버 PID 로 · GQ-B) ·
#   GR-B (GQ P1-1): busy_only = 카드 조회 n 번째만 9,000 MiB · apps_at = 계산 프로세스 조회 n 번째만 apps_at_out 바이트 그대로 (종료 apps_at_rc · 기본 0) ·
#   smi_gone = '<이름> <몇 번째|all>' — 그 이름의 출력 파일 (gbthv1smi.*/<이름>) 을 다 쓴 뒤 그 폴더를 옮긴다 (판독 전에 사라짐 = 열기 실패)
gone() {
  [ -s "$M/smi_gone" ] || return 0
  local o g k n; o=\$(readlink /proc/\$\$/fd/1 2>/dev/null); case \$o in */gbthv1smi.*/*) ;; *) return 0;; esac
  read -r g k < "$M/smi_gone"; [ "\${o##*/}" = "\$g" ] || return 0
  n=\$(( \$(cat "$M/gonec" 2>/dev/null || echo 0) + 1 )); echo "\$n" > "$M/gonec"; [ "\$k" = all ] || [ "\$k" = "\$n" ] || return 0
  mv -- "\${o%/*}" "$T/gone.\$n.\$\$" 2>/dev/null; return 0
}
trap gone EXIT
case "\$*" in
  *--query-gpu=index,name,memory.used,memory.total*)
    [ -e "$M/smi_fail" ] && exit 9
    [ -e "$M/smi_hang" ] && sleep 30
    [ -e "$M/smi_termign" ] && { trap '' TERM; sleep 30; touch "$M/smi_after"; }
    n=\$(( \$(cat "$M/qcount" 2>/dev/null || echo 0) + 1 )); echo "\$n" > "$M/qcount"
    if [ -s "$M/code_drift_at" ] && [ "\$n" = "\$(cat "$M/code_drift_at")" ]; then for f in "$H"/work/runs/gbthv1_*/code/tools/wad/relax_uma_d3.py; do echo '# drift' >> "\$f"; done; fi
    if { [ -s "$M/busy_after" ] && [ "\$n" -gt "\$(cat "$M/busy_after")" ]; } || { [ -s "$M/busy_only" ] && [ "\$n" = "\$(cat "$M/busy_only")" ]; }; then echo "0, NVIDIA GeForce RTX 3090, 9000, 24576"; else cat "$M/gpu"; fi;;
  *--query-gpu=index,name,driver_version,memory.total*) [ -s "$M/node_hang" ] && sleep "\$(cat "$M/node_hang")"; awk -F', ' '{print \$1 ", " \$2 ", 550.00, " \$4 " MiB"}' "$M/gpu";;
  *--query-gpu=index,memory.used*) [ -e "$M/run_mem_fail" ] && exit 9; [ -e "$M/run_mem_garbage" ] && { echo "[N/A]"; exit 0; }; [ -s "$M/samp_hang" ] && sleep "\$(cat "$M/samp_hang")"
    [ -s "$M/run_mem_raw" ] && ls "$H"/work/runs/gbthv1_*/driver.pid > /dev/null 2>&1 && { cat "$M/run_mem_raw"; exit 0; }
    awk -F', ' '{print \$1 ", " \$3}' "$M/gpu";;
  *--query-gpu=memory.used,utilization.gpu*|*--query-gpu=utilization.gpu*) [ -e "$M/util_fail" ] && exit 9
    [ -e "$M/util_hang" ] && { trap '' TERM; sleep 30; touch "$M/util_after"; }
    n=\$(( \$(cat "$M/ucount" 2>/dev/null || echo 0) + 1 )); echo "\$n" > "$M/ucount"
    u=\$(sed -n "\${n}p" "$M/util" | grep . || tail -1 "$M/util")
    case "\$*" in *memory.used,*) ;; *) [ -e "$M/util_multi" ] && { printf '0\n0\n'; exit 0; }; echo "\$u"; exit 0;; esac
    [ -e "$M/util_multi" ] && { printf '%s, 0\n%s, 0\n' 3812 3812; exit 0; }
    [ -e "$M/sraw_\$n" ] && { cat "$M/sraw_\$n"; exit 0; }
    m=\$( { sed -n "\${n}p" "$M/smem" 2>/dev/null | grep .; } || { [ -s "$M/smem" ] && tail -1 "$M/smem"; } || awk -F', ' '{print \$3}' "$M/gpu")
    echo "\$m, \$u";;
  *--query-gpu=index,utilization.gpu*) [ -e "$M/run_util_fail" ] && exit 9; [ -e "$M/run_util_garbage" ] && { echo "0, [N/A]"; exit 0; }; [ -s "$M/run_util_raw" ] && { cat "$M/run_util_raw"; exit 0; }
    echo "0, \$(tail -1 "$M/util" | tr -d ' ')";;
  *--query-compute-apps*) [ -e "$M/apps_fail" ] && exit 9; [ -e "$M/apps_hang" ] && sleep 30
    [ -s "$M/samp_hang" ] && ls "$H"/work/runs/gbthv1_*/driver.pid > /dev/null 2>&1 && sleep "\$(cat "$M/samp_hang")"   # 표본 줄만 (driver.pid 뒤)
    [ -e "$M/run_apps_fail" ] && ls "$H"/work/runs/gbthv1_*/driver.pid > /dev/null 2>&1 && exit 9
    [ -s "$M/run_apps_raw" ] && ls "$H"/work/runs/gbthv1_*/driver.pid > /dev/null 2>&1 && { sed "s/PID/\$(cat "$H"/work/runs/gbthv1_*/driver.pid | head -1)/" "$M/run_apps_raw"; exit 0; }
    a=\$(( \$(cat "$M/acount" 2>/dev/null || echo 0) + 1 )); echo "\$a" > "$M/acount"
    if [ -s "$M/apps_at" ] && [ "\$a" = "\$(cat "$M/apps_at")" ]; then cat "$M/apps_at_out"; exit "\$(cat "$M/apps_at_rc" 2>/dev/null || echo 0)"; fi
    if [ -s "$M/apps_restricted" ] && [ "\$a" -gt "\$(cat "$M/apps_restricted_after" 2>/dev/null || echo 0)" ]; then
      if [ -e "$M/apps_restricted_err" ]; then cat "$M/apps_restricted" >&2; else cat "$M/apps_restricted"; fi; exit "\$(cat "$M/apps_restricted_rc" 2>/dev/null || echo 1)"
    fi
    cat "$M/apps"; for f in "$H"/work/runs/gbthv1_*/driver.pid; do [ -s "\$f" ] && kill -0 "\$(cat "\$f")" 2>/dev/null && echo "\$(cat "\$f"), 1530"; done; true;;
  *) exit 1;;
esac
EOF
  cat > "$T/bin/tmux" <<EOF
#!/bin/bash
# 가짜 tmux — has-session -t =이름 은 정확히 · -t 이름 (= 없음) 은 앞자리 맞춤 (진짜 tmux 처럼) · 세션 목록 = $M/tmux_on 줄
[ "\$1" = has-session ] && [ "\$2" = -t ] && [ -f "$M/tmux_on" ] || exit 1
while read -r s; do case \$3 in "=\$s") exit 0;; =*) ;; "\$s"|*) case \$s in "\$3"*) exit 0;; esac;; esac; done < "$M/tmux_on"
exit 1
EOF
  cat > "$T/bin/sha256sum" <<EOF
#!/bin/bash
if [ \$# = 1 ] && [ "\${1##*/}" = uma-s-1p1.pt ]; then echo "\$(cat "$M/ck_sha")  \$1"; exit 0; fi
exec "$sha_real" "\$@"
EOF
  cat > "$H/apps/miniforge3/envs/uma/bin/python" <<EOF
#!/bin/bash
# 가짜 uma python — 판 탐침 = $M/versions (종료 \$MOCK_PROBE_RC) · 결박 탐침 = $M/bind (종료 \$MOCK_BIND_RC · \$MOCK_BIND_SLEEP 초 뒤 · 부른 인자는 $M/bind_calls) ·
#   드라이버 = 시스템 python3 + LJ · CPU 뒤 봉인에 가짜 체크포인트 (sha256 = CK)
#   MOCK_SEAL_CK_TOP · MOCK_SEAL_CK_DICT · MOCK_SEAL_SRC · MOCK_SEAL_CK_LOADED (봉인의 calc.checkpoint_sha256 · calc.checkpoint.sha256 · source ·
#   calc.loaded_checkpoint_sha256 하나만 바꿈) · MOCK_SEAL_DRV (최상위 driver_sha256 을 바꿈) · MOCK_SEAL_DUP=1 (calc 에 checkpoint_sha256 키를 하나 더 — 앞은 딴 값 · 뒤 = 원장) ·
#   MOCK_DRV_RC=n (드라이버가 바로 n) · MOCK_DRV_SLEEP=s (드라이버 대신 s 초 잠 · 인자 그대로) · MOCK_DRV_TERMIGN=s (TERM 을 무시하고 s 초 잠) ·
#   MOCK_BIND_TERMIGN=s (결박 탐침이 TERM 을 무시하고 s 초 · 끝나면 bind_after) · MOCK_BAD_SIDE=1 (옆 .sha256 틀림) · MOCK_BAD_PROGRESS=1 (progress 가 딴 sha256) ·
#   드라이버 인자는 $M/drv_args 에 한 줄씩
if [ "\$1" = -I ] && [ "\$2" = -c ]; then case \$3 in
  *θV1-판-탐침*) cat "$M/versions"; exit "\${MOCK_PROBE_RC:-0}";;
  *θV1-결박-탐침*) printf '%s|%s|%s|%s|%s\n' "\$4" "\$5" "\${CUDA_VISIBLE_DEVICES-unset}" "\$PWD" "\$#" >> "$M/bind_calls"
    [ -n "\${MOCK_BIND_TERMIGN:-}" ] && { trap '' TERM; sleep "\$MOCK_BIND_TERMIGN"; touch "$M/bind_after"; }
    [ -n "\${MOCK_BIND_SLEEP:-}" ] && sleep "\$MOCK_BIND_SLEEP"; cat "$M/bind"; exit "\${MOCK_BIND_RC:-0}";;
esac; exec "$py3" "\$@"; fi
echo "\$1 \${FAIRCHEM_CACHE_DIR-unset} \${HF_HOME-unset} \${HF_HUB_CACHE-unset} \${HUGGINGFACE_HUB_CACHE-unset} \${XDG_CACHE_HOME-unset} \${HF_HUB_OFFLINE-unset}/\${OMP_NUM_THREADS-unset} \${CUDA_VISIBLE_DEVICES-unset}" >> "$M/drv_env"
printf '%s\n' "\$*" >> "$M/drv_args"
pre=0; out=""; prev=""; for a in "\$@"; do [ "\$a" = --preflight ] && pre=1; [ "\$prev" = --out ] && out=\$a; prev=\$a; done
if [ \$pre = 0 ]; then
  [ -n "\${MOCK_DRV_RC:-}" ] && exit "\$MOCK_DRV_RC"
  [ -n "\${MOCK_DRV_SLEEP:-}" ] && { echo "\$\$" >> "$M/drivers"; exec "$py3" -c 'import sys, time; time.sleep(float(sys.argv[1]))' "\$MOCK_DRV_SLEEP" "\$@"; }
  [ -n "\${MOCK_DRV_TERMIGN:-}" ] && { echo "\$\$" >> "$M/drivers"; exec "$py3" -c 'import signal, sys, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(float(sys.argv[1]))' "\$MOCK_DRV_TERMIGN" "\$@"; }
fi
"$py3" "\$@" --calc lj --device cpu; rc=\$?
if [ \$rc = 0 ] && [ \$pre = 0 ]; then "$py3" -I - "\$out" "\${MOCK_SEAL_CK_TOP:-$CK}" "\${MOCK_SEAL_CK_DICT:-$CK}" "\${MOCK_SEAL_SRC:-loaded_calc}" "\${MOCK_BAD_SIDE:-0}" "\${MOCK_BAD_PROGRESS:-0}" \
  "\${MOCK_SEAL_CK_LOADED:-$CK}" "\${MOCK_SEAL_DRV:-}" "\${MOCK_SEAL_DUP:-0}" <<'PY' || exit 9
import hashlib, json, os, sys
o, ck_top, ck_dict, src, bad_side, bad_prog = sys.argv[1:5] + [sys.argv[5] == "1", sys.argv[6] == "1"]
ck_loaded, drv, dup = sys.argv[7], sys.argv[8], sys.argv[9] == "1"
p = os.path.join(o, "v1_uma_energies.json")
d = json.load(open(p, encoding="utf-8"))
d["calc"]["checkpoint"] = {"path": "~/.cache/fairchem/x/uma-s-1p1.pt", "sha256": ck_dict, "MB": 1119, "source": src}
d["calc"]["checkpoint_sha256"] = ck_top
d["calc"]["loaded_checkpoint_sha256"] = ck_loaded
if drv:
    d["driver_sha256"] = drv
s = json.dumps(d, ensure_ascii=False)
if dup:
    s = s.replace('"calc": {', '"calc": {"checkpoint_sha256": "' + "9" * 64 + '", ', 1)
open(p, "w", encoding="utf-8").write(s)
h = hashlib.sha256(open(p, "rb").read()).hexdigest()
open(p + ".sha256", "w").write(("0" * 64 if bad_side else h) + "  v1_uma_energies.json\n")
q = os.path.join(o, "progress.txt")
s = "".join(f"sealed_sha256={'1' * 64 if bad_prog else h}\n" if ln.startswith("sealed_sha256=") else ln for ln in open(q, encoding="utf-8"))
open(q, "w", encoding="utf-8").write(s)
PY
fi
exit \$rc
EOF
  chmod +x "$T/bin/"* "$H/apps/miniforge3/envs/uma/bin/python"
  sx() { ( cd "$H" && env -i HOME="$H" USER=selftestacct PATH="$T/bin:/usr/bin:/bin" LANG=C.UTF-8 "$@" ) > "$T/out" 2>&1; rc=$?; out=$(cat "$T/out"); }
  ck() {
    if eval "$2"; then ok=$((ok+1)); else
      bad=$((bad+1)); echo "FAIL [$1]"; sed 's/^/    /' "$T/out" | head -12
      [ "${FAILFAST:-0}" = 1 ] && { echo "selftest 첫 실패에서 끝 (FAILFAST · ${ok}/$((ok+bad)))"; exit 1; }
    fi
  }
  reset() {
    cp "$M/versions.ok" "$M/versions"; echo "0, NVIDIA GeForce RTX 3090, 3812, 24576" > "$M/gpu"; : > "$M/apps"; echo "$CK" > "$M/ck_sha"
    printf 'bind_ckpt=%s\nbind_fairchem=2.21.0\nbind_weights_match=True\nbind_aux=Jd.pt ×2 b4059c45… · wigner_d_coefficients.pt ×1 f431b4f9…\nbind_secs=41\n' "$CK" > "$M/bind"
    rm -f "$M/tmux_on" "$M/smi_fail" "$M/apps_fail" "$M/busy_after" "$M/qcount" "$M/smi_hang" "$M/apps_hang" "$M/bind_calls" "$M/node_hang" "$M/samp_hang" \
      "$M/smi_termign" "$M/smi_after" "$M/code_drift_at" "$M/apps_restricted" "$M/apps_restricted_rc" "$M/apps_restricted_err" "$M/ucount" \
      "$M/util_fail" "$M/util_multi" "$M/util_hang" "$M/util_after" "$M/bind_after" "$M/drv_args" \
      "$M/smem" "$M"/sraw_* "$M/acount" "$M/apps_restricted_after" "$M/run_mem_fail" "$M/run_util_fail" "$M/run_apps_fail" "$M/run_mem_garbage" "$M/run_util_garbage" "$M/sleep_fail" "$T/bin/seq" "$T/bin/sleep" \
      "$M/run_mem_raw" "$M/run_util_raw" "$M/run_apps_raw" \
      "$M/rdx" "$M/rdxc" "$T/bin/od" "$T/bin/cat" "$T/bin/tr" "$M/apps_at" "$M/apps_at_out" "$M/apps_at_rc" "$M/smi_gone" "$M/gonec" "$M/busy_only"
    echo 0 > "$M/util"
  }
  dummy() { "$@" > /dev/null 2>&1 & echo $! >> "$M/dummies"; }   # 두 번째 사본 흉내 (EXIT 에서 PID 로 정리)
  undummy() { local p; for p in $(cat "$M/dummies" 2>/dev/null); do pkill -P "$p" 2>/dev/null; kill "$p" 2>/dev/null; wait "$p" 2>/dev/null; done; : > "$M/dummies"; }
  reset
  # 검사 양성 (화면 앱 3.8 GB 는 지나간다 · torch +cu128 허용)
  sx bash "$RN" --check; ck c01 '[ $rc = 0 ] && grep -q "판     python 3.11.15 · torch 2.8.0+cu128 · fairchem-core 2.21.0" "$T/out" && grep -q "검사 다 통과" "$T/out" && ! grep -q "⛔" "$T/out"'
  ck c01b 'grep -q "결박   CPU 실물 make_calc_bound 1 회 (모델만 · 에너지 평가 없음 · 41 초) · 체크포인트 ${CK:0:16}… = 원장 · fairchem 2.21.0 · 보조 Jd.pt ×2 b4059c45… · wigner_d_coefficients.pt ×1 f431b4f9… = 고정값 · weights_match ✓" "$T/out" &&
    [ "$(cat "$M/bind_calls")" = "$RT/tools/wad|$CK||$H|5" ]'
  # 판 음성
  sed -i 's/^fairchem-core=.*/fairchem-core=2.21.1/' "$M/versions"; sx bash "$RN" --check; ck c02 '[ $rc = 1 ] && grep -q "⛔ fairchem-core 2.21.1 ≠ 2.21.0" "$T/out"'; reset
  sed -i 's/^torch=.*/torch=2.8.1+cu128/' "$M/versions"; sx bash "$RN" --check; ck c03 '[ $rc = 1 ] && grep -q "⛔ torch 2.8.1+cu128 ≠ 2.8.0" "$T/out"'; reset
  sed -i 's/^cuda=.*/cuda=0/' "$M/versions"; sx bash "$RN" --check; ck c04 '[ $rc = 1 ] && grep -q "CUDA 를 못 본다" "$T/out"'; reset
  sed -i '/^numpy=/d' "$M/versions"; sx bash "$RN" --check; ck c05 '[ $rc = 1 ] && grep -q "⛔ numpy 판을 못 읽었다" "$T/out"'; reset
  sed -i 's/^python=.*/python=3.11.14/' "$M/versions"; sx bash "$RN" --check; ck c05b '[ $rc = 1 ] && grep -q "⛔ python 3.11.14 ≠ 3.11.15" "$T/out"'; reset
  sed -i 's/^ase=.*/ase=3.30.0/' "$M/versions"; sx bash "$RN" --check; ck c05c '[ $rc = 1 ] && grep -q "⛔ ase 3.30.0 ≠ 3.29.0" "$T/out"'; reset
  sed -i 's/^numpy=.*/numpy=2.4.6+local/' "$M/versions"; sx bash "$RN" --check; ck c05d '[ $rc = 1 ] && grep -q "⛔ numpy 2.4.6+local ≠ 2.4.6" "$T/out"'; reset
  sx env MOCK_PROBE_RC=1 bash "$RN" --check; ck c18 '[ $rc = 1 ] && grep -q "uma env 가져오기 실패" "$T/out"'
  echo "numpy=2.5.0" >> "$M/versions"; sx bash "$RN" --check; ck c19 '[ $rc = 1 ] && grep -q "⛔ numpy 판을 못 읽었다 (탐침 줄 2 개)" "$T/out"'; reset
  mv "$H/apps/miniforge3/envs/uma/bin/python" "$T/python.off"; sx bash "$RN" --check; ck c20 '[ $rc = 1 ] && grep -q "uma python 이 없다" "$T/out"'
  mv "$T/python.off" "$H/apps/miniforge3/envs/uma/bin/python"
  # 체크포인트 음성
  echo 0000 > "$M/ck_sha"; sx bash "$RN" --check; ck c06 '[ $rc = 1 ] && grep -q "⛔ 체크포인트 sha256" "$T/out"'; reset
  mkdir -p "$H/.cache/huggingface/hub/m/snapshots/s1"; : > "$H/.cache/huggingface/hub/m/snapshots/s1/uma-s-1p1.pt"; sx bash "$RN" --check
  ck c07 '[ $rc = 1 ] && grep -q "에 2 개" "$T/out"'; rm -rf "$H/.cache/huggingface"
  truncate -s 1000 "$T/small"; mv "$H/.cache/fairchem/models--facebook--UMA/snapshots/s0/checkpoints/uma-s-1p1.pt" "$T/big"; mv "$T/small" "$H/.cache/fairchem/models--facebook--UMA/snapshots/s0/checkpoints/uma-s-1p1.pt"
  sx bash "$RN" --check; ck c08 '[ $rc = 1 ] && grep -q "체크포인트 크기 1000 B" "$T/out"'
  ln -sfn "$T/big" "$H/.cache/fairchem/models--facebook--UMA/snapshots/s0/checkpoints/uma-s-1p1.pt"; sx bash "$RN" --check; ck c09 '[ $rc = 1 ] && grep -q "홈 밖" "$T/out"'
  ln -sfn "$H/.cache/fairchem/gone.pt" "$H/.cache/fairchem/models--facebook--UMA/snapshots/s0/checkpoints/uma-s-1p1.pt"; sx bash "$RN" --check; ck c21 '[ $rc = 1 ] && grep -q "깨진 링크이거나" "$T/out"'
  rm "$H/.cache/fairchem/models--facebook--UMA/snapshots/s0/checkpoints/uma-s-1p1.pt"; mv "$T/big" "$H/.cache/fairchem/models--facebook--UMA/snapshots/s0/checkpoints/uma-s-1p1.pt"
  # agy C-P3-3: 링크된 캐시 하위 폴더 안의 둘째 파일도 센다 (c36) · 같은 실제 파일을 두 길로 만나면 하나 (c36b)
  mkdir -p "$H/other/snap" "$H/.cache/huggingface/hub"; truncate -s "$CK_BYTES" "$H/other/snap/uma-s-1p1.pt"; ln -s "$H/other/snap" "$H/.cache/huggingface/hub/linked"
  sx bash "$RN" --check; ck c36 '[ $rc = 1 ] && grep -q "에 2 개" "$T/out"'; rm -rf "$H/.cache/huggingface" "$H/other"
  mkdir -p "$H/.cache/huggingface/hub"; ln -s "$H/.cache/fairchem/models--facebook--UMA/snapshots/s0/checkpoints" "$H/.cache/huggingface/hub/same"
  sx bash "$RN" --check; ck c36b '[ $rc = 0 ] && grep -q "체크포인트 uma-s-1p1.pt 1 개" "$T/out"'; rm -rf "$H/.cache/huggingface"
  # GPU 음성
  echo "0, NVIDIA GeForce RTX 3090, 9000, 24576" > "$M/gpu"; sx bash "$RN" --check; ck c10 '[ $rc = 1 ] && grep -q "⛔ 다른 계산이 이 GPU" "$T/out"'; reset
  echo "4242, 1024" > "$M/apps"; sx bash "$RN" --check; ck c11 '[ $rc = 1 ] && grep -q "넘는 프로세스 1" "$T/out"'; reset
  echo "4242, [N/A]" > "$M/apps"; sx bash "$RN" --check; ck c12 '[ $rc = 1 ] && grep -q "메모리 모름 1" "$T/out"'; reset
  printf '0, NVIDIA GeForce RTX 3090, 10, 24576\n1, NVIDIA GeForce RTX 3090, 10, 24576\n' > "$M/gpu"; sx bash "$RN" --check; ck c13 '[ $rc = 1 ] && grep -q "보이는 GPU 2 장" "$T/out"'; reset
  echo "0, NVIDIA A100-SXM4-40GB, 10, 40960" > "$M/gpu"; sx bash "$RN" --check; ck c14 '[ $rc = 1 ] && grep -q "RTX 3090 이 아니다" "$T/out"'; reset
  echo "0, NVIDIA GeForce RTX 3090, [N/A], 24576" > "$M/gpu"; sx bash "$RN" --check; ck c30 '[ $rc = 1 ] && grep -q "⛔ 다른 계산이 이 GPU" "$T/out"'; reset
  touch "$M/smi_fail"; sx bash "$RN" --check; ck c22 '[ $rc = 1 ] && grep -q "nvidia-smi 실패" "$T/out"'; reset
  touch "$M/apps_fail"; sx bash "$RN" --check; ck c27 '[ $rc = 1 ] && grep -q "계산 프로세스 조회 실패" "$T/out"'; reset
  echo "4242, 1023" > "$M/apps"; echo "0, NVIDIA GeForce RTX 3090, 8000, 24576" > "$M/gpu"; sx bash "$RN" --check; ck c28 '[ $rc = 0 ] && grep -q "검사 다 통과" "$T/out"'; reset
  # GL R17 (agy C-P3-1): 계산 프로세스 줄은 다 '정수, 정수' — 쉼표 없는 [N/A] · 권한 줄 · 섞인 줄 (c31–c32b) · nvidia-smi 가 안 돌아오면 SMI_T 초에 멈춤 (c33 · c34)
  echo "[N/A]" > "$M/apps"; sx bash "$RN" --check; ck c31 '[ $rc = 1 ] && grep -q "메모리 모름 1" "$T/out"'; reset
  echo "Insufficient Permissions" > "$M/apps"; sx bash "$RN" --check; ck c32 '[ $rc = 1 ] && grep -q "계산 프로세스 줄 1 개가" "$T/out"'; reset
  printf '4242, 12\nNo data\n' > "$M/apps"; sx bash "$RN" --check; ck c32b '[ $rc = 1 ] && grep -q "메모리 모름 1" "$T/out"'; reset
  sed 's/^SMI_T=20; /SMI_T=2; /' "$RN" > "$RT/tools/wad/run_gb_theta_uma_kgy_smit.sh"
  touch "$M/smi_hang"; sx bash "$RT/tools/wad/run_gb_theta_uma_kgy_smit.sh" --check; ck c33 '[ $rc = 1 ] && grep -q "nvidia-smi 실패 (오류 또는 2 초 넘김)" "$T/out"'; reset
  touch "$M/apps_hang"; sx bash "$RT/tools/wad/run_gb_theta_uma_kgy_smit.sh" --check; ck c34 '[ $rc = 1 ] && grep -q "계산 프로세스 조회 실패 (종료 124 · 오류 또는 2 초 넘김" "$T/out"'; reset
  # GM P3 (timeout -k): TERM 을 무시하는 nvidia-smi · 결박 탐침도 한도 + SMI_K · BIND_K 초에 KILL — 옛 꼴 (timeout 만) 은 30 초를 다 기다렸다 (Codex C/results_c.json controls)
  sed -e 's/^SMI_T=20; SMI_K=5; /SMI_T=2; SMI_K=1; /' -e 's/^BIND_T=600 /BIND_T=2 /' -e 's/^BIND_K=15 /BIND_K=1 /' "$RN" > "$RT/tools/wad/run_gb_theta_uma_kgy_k.sh"
  touch "$M/smi_termign"; t0=$SECONDS; sx bash "$RT/tools/wad/run_gb_theta_uma_kgy_k.sh" --check; t1=$((SECONDS - t0))
  ck c48 '[ $rc = 1 ] && grep -q "nvidia-smi 실패 (오류 또는 2 초 넘김)" "$T/out" && [ "$t1" -lt 15 ] && [ ! -e "$M/smi_after" ]'; reset
  t0=$SECONDS; sx env MOCK_BIND_TERMIGN=30 bash "$RT/tools/wad/run_gb_theta_uma_kgy_k.sh" --check; t1=$((SECONDS - t0))
  ck c49 '[ $rc = 1 ] && grep -q "⛔ 결박 탐침이 2 초 안에 안 끝났다 (CPU 실물 make_calc_bound · 종료 137 — 137 = TERM 뒤 1 초에 KILL)" "$T/out" && [ "$t1" -lt 15 ] && [ ! -e "$M/bind_after" ]'; reset
  #   정적 대조 (c57): 코드의 nvidia-smi 여섯 곳 (카드 · 계산 프로세스 · 제한 갈래 표본 · node.txt · 실행 중 카드 메모리 · 사용률) 이 다 timeout -k "$SMI_K" "$SMI_T" 로 · '-k' 없는 timeout 0 — 매달림 시험이 없는 줄 (실행 중 사용률 표본) 도 잡는다
  local ctxt n1 n2 n3
  ctxt=$(sed '/^selftest() {/,$d' "$RN")
  n1=$(grep -o 'nvidia-smi --' <<< "$ctxt" | wc -l); n2=$(grep -oF 'timeout -k "$SMI_K" "$SMI_T" nvidia-smi --' <<< "$ctxt" | wc -l)
  n3=$(grep -v '^[[:space:]]*#' <<< "$ctxt" | grep -oE '(^|[^A-Za-z_-])timeout [^-]' | wc -l)
  ck c57 '[ "$n1" = 6 ] && [ "$n2" = 6 ] && [ "$n3" = 0 ]'
  # 사용자 결정 12-17 '합계와 사용률' — 제한 갈래: 계산 프로세스 조회가 종료 1 + 꼭 그 한 줄일 때만 · 합계 ≤ 8,000 · 사용률 표본 3 개 (5 초 간격) 다 ≤ UTIL_MAX → 통과 · 그 밖은 멈춤
  #   UTIL_MAX = 100 (12-21 V1 한 번 · 사용률 조건 뺌 · 사용자) — 경계 100 통과 (c50c) · 101 은 꼴 밖이라 멈춤 (c51 · 비교가 살아 있는지) · kgy 12-21 실측 62 · 65 · 57 % 통과 (c51e)
  #   c50 = 이 파일 그대로 (간격 5 초 · 표본 셋 = 10 초 남짓) · 나머지는 간격 0.2 초 사본 (_u)
  sed 's/^UTIL_MAX=100; UTIL_N=3; UTIL_EVERY=5 /UTIL_MAX=100; UTIL_N=3; UTIL_EVERY=0.2 /' "$RN" > "$RT/tools/wad/run_gb_theta_uma_kgy_u.sh"
  sed -e 's/^SMI_T=20; SMI_K=5; /SMI_T=2; SMI_K=1; /' -e 's/^UTIL_MAX=100; UTIL_N=3; UTIL_EVERY=5 /UTIL_MAX=100; UTIL_N=3; UTIL_EVERY=0.2 /' "$RN" > "$RT/tools/wad/run_gb_theta_uma_kgy_uk.sh"
  RU=$RT/tools/wad/run_gb_theta_uma_kgy_u.sh
  printf '%s\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; printf '18\n20\n13\n' > "$M/util"; t0=$SECONDS; sx bash "$RN" --check; t1=$((SECONDS - t0))   # kgy 12-17 바탕 (우리 잡 없음)
  ck c50 '[ $rc = 0 ] && grep -q "  GPU    제한 갈래 ✓ — NVIDIA GeForce RTX 3090 · 합계 3812 / 24576 MiB · 계산 프로세스 조회 막힘 → 표본 3 개 (메모리 MiB / 사용률 %: 3812/18 · 3812/20 · 3812/13) (계산 프로세스 조회가 막힌 기계 · 사용자 결정 12-17" "$T/out" &&
    grep -q "검사 다 통과" "$T/out" && [ "$(cat "$M/ucount")" = 3 ] && [ "$t1" -ge 9 ] && [ -s "$M/bind_calls" ]'; reset
  printf '%s\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; touch "$M/apps_restricted_err"; sx bash "$RU" --check
  ck c50b '[ $rc = 0 ] && grep -q "제한 갈래 ✓" "$T/out" && grep -q "검사 다 통과" "$T/out"'; reset   # 제한 문구가 stderr 로 와도
  printf '%s\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; printf '100\n100\n100\n' > "$M/util"; sx bash "$RU" --check
  ck c50c '[ $rc = 0 ] && grep -q "표본 3 개 (메모리 MiB / 사용률 %: 3812/100 · 3812/100 · 3812/100)" "$T/out"'; reset   # 경계 = 100 % 는 통과 (12-21 사용률 조건 뺌)
  printf '%s\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; printf '62\n65\n57\n' > "$M/util"; sx bash "$RU" --check
  ck c51e '[ $rc = 0 ] && grep -q "표본 3 개 (메모리 MiB / 사용률 %: 3812/62 · 3812/65 · 3812/57)" "$T/out" && grep -q "12-21 V1 한 번 사용률 조건 뺌" "$T/out" && grep -q "검사 다 통과" "$T/out"'; reset   # kgy 12-21 실측 (남의 잡 57–65 %) — 통과
  printf '%s\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; printf '0\n101\n0\n' > "$M/util"; sx bash "$RU" --check
  ck c51 '[ $rc = 1 ] && grep -q "⛔ 다른 계산이 이 GPU 를 쓰고 있다 (NVIDIA GeForce RTX 3090 · 합계 3812 / 24576 MiB · 계산 프로세스 조회 막힘 → 표본 (메모리 MiB / 사용률 %) 3812/0 · 3812/101 · 제한 갈래 문턱: 표본마다 메모리 ≤ 8000 MiB · 사용률 ≤ 100 %)" "$T/out" &&
    grep -q "결박   건너뜀" "$T/out" && [ ! -s "$M/bind_calls" ] && [ "$(cat "$M/ucount")" = 2 ]'; reset
  printf '%s\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; echo "0, NVIDIA GeForce RTX 3090, 8001, 24576" > "$M/gpu"; sx bash "$RU" --check
  ck c52 '[ $rc = 1 ] && grep -q "제한 갈래 문턱: 합계 ≤ 8000 MiB" "$T/out" && [ ! -e "$M/ucount" ]'; reset
  echo "Some other NVML error." > "$M/apps_restricted"; sx bash "$RU" --check; ck c53 '[ $rc = 1 ] && grep -q "계산 프로세스 조회 실패 (종료 1 " "$T/out" && ! grep -q "제한 갈래 ✓" "$T/out"'; reset
  printf '%s\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; echo 2 > "$M/apps_restricted_rc"; sx bash "$RU" --check
  ck c54 '[ $rc = 1 ] && grep -q "계산 프로세스 조회 실패 (종료 2 " "$T/out" && ! grep -q "제한 갈래 ✓" "$T/out"'; reset
  printf '%s \n' "$RESTRICTED_MSG" > "$M/apps_restricted"; sx bash "$RU" --check; ck c55 '[ $rc = 1 ] && ! grep -q "제한 갈래 ✓" "$T/out"'; reset   # 끝 빈칸 하나 = 그 한 줄이 아니다
  printf '%s\nextra\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; sx bash "$RU" --check; ck c55b '[ $rc = 1 ] && ! grep -q "제한 갈래 ✓" "$T/out"'; reset   # 한 줄 더
  printf '%s\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; touch "$M/util_fail"; sx bash "$RU" --check
  ck c56 '[ $rc = 1 ] && grep -q "⛔ GPU 표본 조회 실패 (표본 1 · 제한 갈래" "$T/out"'; reset
  printf '%s\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; echo "[N/A]" > "$M/util"; sx bash "$RU" --check
  ck c56b '[ $rc = 1 ] && grep -q "⛔ GPU 표본 꼴이 .* (표본 1 · 제한 갈래 · 빈 줄 더" "$T/out"'; reset
  printf '%s\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; touch "$M/util_multi"; sx bash "$RU" --check
  ck c56c '[ $rc = 1 ] && grep -q "⛔ GPU 표본 꼴이 .* (표본 1 · 제한 갈래 · 빈 줄 더" "$T/out"'; reset
  printf '%s\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; touch "$M/util_hang"; t0=$SECONDS; sx bash "$RT/tools/wad/run_gb_theta_uma_kgy_uk.sh" --check; t1=$((SECONDS - t0))
  ck c56d '[ $rc = 1 ] && grep -q "⛔ GPU 표본 조회 실패 (표본 1 · 제한 갈래 · 메모리 + 사용률 · 오류 또는 2 초 넘김)" "$T/out" && [ "$t1" -lt 15 ] && [ ! -e "$M/util_after" ]'; reset
  # GL R11 (Codex B7): 결박 탐침 — 거부 까닭 (c37) · 줄이 원장 · 판 · weights_match 와 다름 (c38–c40 · c45) · 문제 줄 (c41 · c46) · 빈 출력 (c42) ·
  #   한도 넘김 (c43 · BIND_T=2 사본) · 앞 검사가 못 넘으면 탐침 안 돎 (c44 · c44b)
  printf 'bind_why=Refuse: UMA 체크포인트 실제 로드 검증 충돌 — 보조 파일\n' > "$M/bind"; sx env MOCK_BIND_RC=3 bash "$RN" --check
  ck c37 '[ $rc = 1 ] && grep -q "⛔ 결박 탐침 못 넘음 (종료 3) — Refuse: UMA 체크포인트 실제 로드 검증 충돌 — 보조 파일" "$T/out" && ! grep -q "검사 다 통과" "$T/out"'; reset
  sed -i "s/^bind_ckpt=.*/bind_ckpt=${CK%?}0/" "$M/bind"; [ "${CK: -1}" != 0 ] || sed -i "s/^bind_ckpt=.*/bind_ckpt=${CK%?}1/" "$M/bind"; sx bash "$RN" --check
  ck c38 '[ $rc = 1 ] && grep -q "⛔ 결박 탐침 못 넘음 (종료 0) — 체크포인트 · fairchem 판 · weights_match 줄이 기대와 다르다" "$T/out"'; reset
  sed -i 's/^bind_weights_match=.*/bind_weights_match=False/' "$M/bind"; sx bash "$RN" --check; ck c39 '[ $rc = 1 ] && grep -q "⛔ 결박 탐침 못 넘음" "$T/out"'; reset
  sed -i 's/^bind_fairchem=.*/bind_fairchem=2.21.1/' "$M/bind"; sx bash "$RN" --check; ck c40 '[ $rc = 1 ] && grep -q "⛔ 결박 탐침 못 넘음" "$T/out"'; reset
  sed -i 's/^bind_fairchem=.*/bind_fairchem=2x21y0/' "$M/bind"; sx bash "$RN" --check; ck c40b '[ $rc = 1 ] && grep -q "⛔ 결박 탐침 못 넘음" "$T/out"'; reset
  echo "bind_problem=aux_package_loads 에 보조 파일 1 개가 없다" >> "$M/bind"; sx bash "$RN" --check
  ck c41 '[ $rc = 1 ] && grep -q "⛔ 결박 탐침 못 넘음 (종료 0) — aux_package_loads 에 보조 파일 1 개가 없다" "$T/out"'; reset
  echo "bind_problem=weights_match 가 True 가 아니다" >> "$M/bind"; sx env MOCK_BIND_RC=1 bash "$RN" --check
  ck c46 '[ $rc = 1 ] && grep -q "⛔ 결박 탐침 못 넘음 (종료 1) — weights_match 가 True 가 아니다" "$T/out"'; reset
  sed '/^bind_problem=/d' "$M/bind" > "$M/bind.x"; mv "$M/bind.x" "$M/bind"; sx env MOCK_BIND_RC=1 bash "$RN" --check; ck c46b '[ $rc = 1 ] && grep -q "⛔ 결박 탐침 못 넘음 (종료 1)" "$T/out"'; reset
  : > "$M/bind"; sx bash "$RN" --check; ck c42 '[ $rc = 1 ] && grep -q "⛔ 결박 탐침 못 넘음 (종료 0)" "$T/out"'; reset
  echo "bind_ckpt=$CK" >> "$M/bind"; sx bash "$RN" --check; ck c45 '[ $rc = 1 ] && grep -q "⛔ 결박 탐침 못 넘음" "$T/out"'; reset
  sed 's/^BIND_T=600 /BIND_T=2 /' "$RN" > "$RT/tools/wad/run_gb_theta_uma_kgy_bt.sh"
  ( cd "$T" && env -i HOME="$H" USER=selftestacct PATH="$T/bin:/usr/bin:/bin" LANG=C.UTF-8 bash "$RN" --check ) > "$T/out" 2>&1; rc=$?
  ck c47 '[ $rc = 0 ] && [ "$(cat "$M/bind_calls")" = "$RT/tools/wad|$CK||$H|5" ]'; reset   # 부른 곳이 홈 밖이어도 탐침은 홈에서 (판 탐침과 같이)
  sx env MOCK_BIND_SLEEP=20 bash "$RT/tools/wad/run_gb_theta_uma_kgy_bt.sh" --check; ck c43 '[ $rc = 1 ] && grep -q "⛔ 결박 탐침이 2 초 안에 안 끝났다" "$T/out"'; reset
  sed -i 's/^fairchem-core=.*/fairchem-core=2.21.1/' "$M/versions"; sx bash "$RN" --check
  ck c44 '[ $rc = 1 ] && grep -q "결박   건너뜀" "$T/out" && [ ! -s "$M/bind_calls" ]'; reset
  echo "0, NVIDIA GeForce RTX 3090, 9000, 24576" > "$M/gpu"; sx bash "$RN" --check; ck c44b '[ $rc = 1 ] && grep -q "결박   건너뜀" "$T/out" && [ ! -s "$M/bind_calls" ]'; reset
  # 사본 · 홈 음성
  echo gbthv1 > "$M/tmux_on"; sx bash "$RN" --check; ck c15 '[ $rc = 1 ] && grep -q "tmux 세션 gbthv1 이 이미 있다" "$T/out"'; reset
  echo gbthv1x > "$M/tmux_on"; sx bash "$RN" --check; ck c15b '[ $rc = 0 ] && grep -q "검사 다 통과" "$T/out"'; reset
  mkdir -p "$H/work/runs/gbthv1_20000101_000000"; sx bash "$RN" --check; ck c16 '[ $rc = 1 ] && grep -q "끝나지 않은 gbthv1 폴더" "$T/out"'; rm -rf "$H/work/runs"
  # GL R23 (agy C-P3-4): 빈 done.txt (fin 이 쓰다 끊김) 는 끝난 게 아니다 — 감시 (-s) 와 같은 잣대
  mkdir -p "$H/work/runs/gbthv1_20000101_000000"; : > "$H/work/runs/gbthv1_20000101_000000/done.txt"; sx bash "$RN" --check; ck c16b '[ $rc = 1 ] && grep -q "끝나지 않은 gbthv1 폴더" "$T/out"'; rm -rf "$H/work/runs"
  mkdir -p "$H/work/runs/gbthv1_20000101_000001/out"; echo '{}' > "$H/work/runs/gbthv1_20000101_000001/out/v1_uma_energies.json"; echo "RC=0 " > "$H/work/runs/gbthv1_20000101_000001/done.txt"
  sx bash "$RN" --check; ck c26 '[ $rc = 1 ] && grep -q "봉인된 gbthv1 폴더가 이미 있다" "$T/out"'; rm -rf "$H/work/runs"
  mkdir -p "$H/work/runs/gbthv1_19990101_000000" && echo "RC=2 " > "$H/work/runs/gbthv1_19990101_000000/done.txt"
  dummy "$py3" -c 'import time; time.sleep(60)' "$RT/tools/wad/gb_theta_uma.py" v1-run --out "$H/work/runs/gbthv1_19990101_000000/out"; sleep 0.3
  sx bash "$RN" --check; ck c24 '[ $rc = 1 ] && grep -q "θ V1 드라이버가 이미 돈다" "$T/out"'; undummy; rm -rf "$H/work/runs"
  mkdir -p "$T/other"; echo 'sleep 60' > "$T/other/run_gb_theta_uma_kgy.sh"
  dummy bash "$T/other/run_gb_theta_uma_kgy.sh" --run 19990101_000001; sleep 0.3
  sx bash "$RN" --check; ck c25 '[ $rc = 1 ] && grep -q "다른 θ V1 실행기가 돈다" "$T/out"'; undummy
  dummy bash -c 'sleep 60; :' x "$RT/tools/wad/gb_theta_uma.py" v1-run --out "$H/work/runs/gbthv1_19990101_000003/out"; sleep 0.3
  sx bash "$RN" --check; ck c29 '[ $rc = 0 ] && grep -q "검사 다 통과" "$T/out"'; undummy
  mkdir -p "$T/elsewhere/runs" "$H/work" && ln -s "$T/elsewhere/runs" "$H/work/runs"; sx bash "$RN" --check; ck c23 '[ $rc = 1 ] && grep -q "~/work/runs 의 실제 경로" "$T/out"'; rm "$H/work/runs"
  # GL R19 (agy C-P2-2): ~/work 가 링크이고 runs 는 아직 없음 → --run 이 만들 폴더가 홈 밖 → 검사가 멈춘다 (readlink -m)
  rm -rf "$H/work"; mkdir -p "$T/elsewhere2"; ln -s "$T/elsewhere2" "$H/work"; sx bash "$RN" --check
  ck c35 '[ $rc = 1 ] && grep -q "~/work/runs 의 실제 경로" "$T/out" && [ ! -e "$T/elsewhere2/runs" ]'; rm "$H/work"
  mv "$H" "$T/realhome"; ln -s realhome "$H"; sx bash "$RN" --check; ck c17 '[ $rc = 1 ] && grep -q "홈이 링크다" "$T/out" && ! grep -qF "$T/realhome" "$T/out"'
  rm "$H"; mv "$T/realhome" "$H"
  # 실행 양성 (LJ · CPU) — 기록 · 봉인 · 체크포인트 = 원장 · 계정 이름 없음
  id=20261216_000001; r=$H/work/runs/gbthv1_$id
  rm -f "$M/drv_env"
  sx env FAIRCHEM_CACHE_DIR="$T/fc" HF_HOME="$T/hf" HF_HUB_CACHE="$T/hc" HUGGINGFACE_HUB_CACHE="$T/hh" XDG_CACHE_HOME="$T/xc" CUDA_VISIBLE_DEVICES=3 bash "$RN" --run "$id" "$PCX"
  ck r01 '[ $rc = 0 ] && grep -q "^RC=0 WALL_S=[0-9]* START=.* END=.* PREFLIGHT_RC=0 DRIVER_RC=0$" "$r/done.txt" && [ ! -e "$r/STOPPED.txt" ] && [ -s "$r/out/v1_uma_energies.json" ]'
  ck r02 '( for f in node.txt gates.txt chain.log run.log preflight.log run.pid driver.pid gpumem.csv in/SHA256SUMS out/progress.txt; do [ -s "$r/$f" ] || exit 1; done ) && [ ! -e "$r/.run.lock" ]'
  ck r03 'grep -q "^python 3.11.15 · torch 2.8.0+cu128 · fairchem-core 2.21.0 · ase 3.29.0 · numpy 2.4.6$" "$r/node.txt" && grep -q "^MODE=v1-run " "$r/node.txt" && grep -q " · 드라이버 sha256 [0-9a-f]\{64\}$" "$r/node.txt" && grep -q "— 시작 직전 GPU 다시" "$r/gates.txt" && grep -qx "실행기 sha256 $(sha256sum "$RN" | cut -c1-64)" "$r/node.txt"'
  ck r04 '! grep -rqwF selftestacct "$r" --exclude-dir=code && ! grep -rqw kgy "$r" --exclude-dir=in --exclude-dir=out --exclude-dir=code && ! grep -qw kgy "$r/out/progress.txt"'
  ck r21 '[ "$(grep -c . "$M/drv_env")" = 2 ] && [ "$(sort -u "$M/drv_env")" = "-I unset unset unset unset unset 1/4 unset" ]'
  # 실행 음성 — 같은 ID 다시 (봉인은 한 번) · 봉인 체크포인트 ≠ 원장 · GPU 문턱 (검사 때 · 시작 직전) · 입력 사본 · preflight · 드라이버 종료 · 봉인 · progress · 한도 · 신호
  sx bash "$RN" --run "$id" "$PCX"; ck r05 '[ $rc = 2 ] && grep -q "이미 있다" "$T/out" && grep -q "^RC=0 " "$r/done.txt"'
  rm -rf "$H/work/runs"; id=20261216_000002; r=$H/work/runs/gbthv1_$id
  sx env MOCK_SEAL_CK_TOP=1111 bash "$RN" --run "$id" "$PCX"; ck r06 '[ $rc = 4 ] && grep -q "봉인의 체크포인트 sha256" "$r/STOPPED.txt" && grep -q "^RC=4 .* DRIVER_RC=0$" "$r/done.txt"'
  rm -rf "$H/work/runs"; id=20261216_000012; r=$H/work/runs/gbthv1_$id
  sx env MOCK_SEAL_CK_DICT=2222 bash "$RN" --run "$id" "$PCX"; ck r18 '[ $rc = 4 ] && grep -q "봉인의 체크포인트 sha256" "$r/STOPPED.txt"'
  rm -rf "$H/work/runs"; id=20261216_000013; r=$H/work/runs/gbthv1_$id
  sx env MOCK_SEAL_SRC=fallback_glob bash "$RN" --run "$id" "$PCX"; ck r19 '[ $rc = 4 ] && grep -q "봉인의 체크포인트 sha256" "$r/STOPPED.txt"'
  rm -rf "$H/work/runs"; id=20261216_000003; r=$H/work/runs/gbthv1_$id
  echo "0, NVIDIA GeForce RTX 3090, 9000, 24576" > "$M/gpu"; sx bash "$RN" --run "$id" "$PCX"
  ck r07 '[ $rc = 2 ] && grep -q "검사 거부 — ⛔ 다른 계산이" "$r/STOPPED.txt" && [ ! -e "$r/out/v1_uma_energies.json" ] && [ ! -e "$r/driver.pid" ]'; reset
  rm -rf "$H/work/runs"; sx bash "$RN" --run 2026-12-16 "$PCX"; ck r08 '[ $rc = 2 ] && grep -q "ID 꼴이 아니다" "$T/out" && [ ! -e "$H/work/runs" ]'
  reset; id=20261216_000004; r=$H/work/runs/gbthv1_$id; echo 1 > "$M/busy_after"; sx bash "$RN" --run "$id" "$PCX"
  ck r09 '[ $rc = 2 ] && grep -q "GPU 문턱 — 시작 직전" "$r/STOPPED.txt" && grep -q "^RC=2 .* PREFLIGHT_RC=0 DRIVER_RC=-$" "$r/done.txt" && [ ! -e "$r/driver.pid" ]'; reset; rm -rf "$H/work/runs"
  echo '! x' >> "$RT/db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/01_d00p00.in"; id=20261216_000005; r=$H/work/runs/gbthv1_$id; sx bash "$RN" --run "$id" "$PCX"
  ck r10 '[ $rc = 3 ] && grep -q "입력 sha256 불일치" "$r/STOPPED.txt" && [ ! -e "$r/preflight.log" ]'; cp "$SRC/01_d00p00.in" "$RT/db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/"; rm -rf "$H/work/runs"
  echo ' ' >> "$RT/db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/manifest.json"; id=20261216_000006; r=$H/work/runs/gbthv1_$id; sx bash "$RN" --run "$id" "$PCX"
  ck r11 '[ $rc = 2 ] && grep -q "preflight 거부" "$r/STOPPED.txt" && grep -q "PREFLIGHT_RC=2 DRIVER_RC=-$" "$r/done.txt"'; cp "$SRC/manifest.json" "$RT/db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/"; rm -rf "$H/work/runs"
  id=20261216_000007; r=$H/work/runs/gbthv1_$id; sx env MOCK_DRV_RC=4 bash "$RN" --run "$id" "$PCX"
  ck r12 '[ $rc = 4 ] && grep -q "rc=4 · 드라이버 멈춤" "$r/STOPPED.txt" && grep -q "DRIVER_RC=4$" "$r/done.txt"'; rm -rf "$H/work/runs"
  id=20261216_000014; r=$H/work/runs/gbthv1_$id; sx env MOCK_DRV_RC=6 bash "$RN" --run "$id" "$PCX"
  ck r20 '[ $rc = 6 ] && grep -q "허용되지 않은 종료 코드" "$r/STOPPED.txt" && grep -q "DRIVER_RC=6$" "$r/done.txt"'; rm -rf "$H/work/runs"
  id=20261216_000008; r=$H/work/runs/gbthv1_$id; sx env MOCK_BAD_SIDE=1 bash "$RN" --run "$id" "$PCX"
  ck r13 '[ $rc = 4 ] && grep -q "V1 봉인 파일 .* sha256 불일치" "$r/STOPPED.txt"'; rm -rf "$H/work/runs"
  id=20261216_000009; r=$H/work/runs/gbthv1_$id; sx env MOCK_BAD_PROGRESS=1 bash "$RN" --run "$id" "$PCX"
  ck r14 '[ $rc = 4 ] && grep -q "progress.txt 가 이 봉인을" "$r/STOPPED.txt"'; rm -rf "$H/work/runs"
  sed 's/^LIMIT_S=7200 /LIMIT_S=2 /' "$RN" > "$RT/tools/wad/run_gb_theta_uma_kgy_lim.sh"
  id=20261216_000010; r=$H/work/runs/gbthv1_$id; sx env MOCK_DRV_SLEEP=30 bash "$RT/tools/wad/run_gb_theta_uma_kgy_lim.sh" --run "$id" "$PCX"
  ck r15 '[ $rc = 143 ] && grep -q "rc=143 · 끊김" "$r/STOPPED.txt" && grep -q "한도 0 시간 — 드라이버를 멈춘다" "$r/chain.log"'; rm -rf "$H/work/runs"
  id=20261216_000011; r=$H/work/runs/gbthv1_$id
  ( cd "$H" && exec env -i HOME="$H" USER=selftestacct PATH="$T/bin:/usr/bin:/bin" LANG=C.UTF-8 MOCK_DRV_SLEEP=30 bash "$RN" --run "$id" "$PCX" ) > "$T/out" 2>&1 & bg=$!
  for i in $(seq 100); do [ -s "$r/driver.pid" ] && break; sleep 0.1; done; sleep 0.3
  kill -TERM "$bg"; wait "$bg"; rc=$?
  ck r16 '[ $rc = 143 ] && grep -q "끊김 (신호)" "$r/STOPPED.txt" && [ ! -e "$r/.run.lock" ] && dp=$(cat "$r/driver.pid") &&
    { [ ! -e "/proc/$dp" ] || [ "$(sed -E "s/^[0-9]+ \(.*\) ([A-Z]).*/\1/" "/proc/$dp/stat" 2>/dev/null)" = Z ]; }'
  rm -rf "$H/work/runs"
  # agy C-P3-2: 끝난 뒤 남는 sleep 없음 (r22 · 이 selftest 만의 한도 · 간격 값으로 찾는다) · 한도 TERM 을 무시하면 KILL (r23) · 신호 길도 KILL (r24)
  ul=$((7000 + $$ % 997)); ue="3.$(( $$ % 89 + 10 ))"
  sed -e "s/^LIMIT_S=7200 /LIMIT_S=$ul /" -e "s/; SMI_EVERY=5 /; SMI_EVERY=$ue /" "$RN" > "$RT/tools/wad/run_gb_theta_uma_kgy_orph.sh"
  id=20261216_000015; r=$H/work/runs/gbthv1_$id; sx bash "$RT/tools/wad/run_gb_theta_uma_kgy_orph.sh" --run "$id" "$PCX"; sleep 0.5
  ck r22 '[ $rc = 0 ] && grep -q "^RC=0 " "$r/done.txt" && ! pgrep -fx "sleep $ul" > /dev/null && ! pgrep -fx "sleep $ue" > /dev/null'
  pkill -fx "sleep $ul" 2>/dev/null; pkill -fx "sleep $ue" 2>/dev/null; rm -rf "$H/work/runs"
  # GL R17: 실행 중 nvidia-smi (node.txt 한 번 · 표본) 도 SMI_T 초 한도 — 안 돌아오면 node.txt 에 GPU 줄 없이 지나가고 (r25) 표본 쪽 매달린 프로세스가 안 남는다 (r26)
  uh="3$(( $$ % 9 )).$(( $$ % 89 + 10 ))"; echo "$uh" > "$M/node_hang"; echo "$uh" > "$M/samp_hang"   # 30–38 초 · 이 selftest 만의 값
  sed 's/^SMI_T=20; /SMI_T=2; /' "$RN" > "$RT/tools/wad/run_gb_theta_uma_kgy_smit.sh"
  id=20261216_000018; r=$H/work/runs/gbthv1_$id; sx bash "$RT/tools/wad/run_gb_theta_uma_kgy_smit.sh" --run "$id" "$PCX"; sleep 3
  ck r25 '[ $rc = 0 ] && grep -q "^RC=0 " "$r/done.txt" && ! grep -q "550.00" "$r/node.txt" && grep -q "^MODE=v1-run " "$r/node.txt"'
  ck r26 '! pgrep -fx "sleep $uh" > /dev/null'
  pkill -fx "sleep $uh" 2>/dev/null; reset; rm -rf "$H/work/runs"
  sed -e 's/^LIMIT_S=7200 /LIMIT_S=2 /' -e 's/^KILL_GRACE_S=30 /KILL_GRACE_S=2 /' "$RN" > "$RT/tools/wad/run_gb_theta_uma_kgy_kill.sh"
  id=20261216_000016; r=$H/work/runs/gbthv1_$id; sx env MOCK_DRV_TERMIGN=40 bash "$RT/tools/wad/run_gb_theta_uma_kgy_kill.sh" --run "$id" "$PCX"
  ck r23 '[ $rc = 137 ] && grep -q "rc=137 · 끊김 (한도 · TERM 뒤에도 살아 있어 KILL)" "$r/STOPPED.txt" && grep -q "TERM 뒤 2 초에도 드라이버가 살아 있다 — KILL" "$r/chain.log" &&
    grep -q "^RC=137 .* DRIVER_RC=137$" "$r/done.txt"'
  dp=$(cat "$r/driver.pid" 2>/dev/null); [ -n "$dp" ] && kill -KILL "$dp" 2>/dev/null; rm -rf "$H/work/runs"
  sed -e 's/^KILL_GRACE_S=30 /KILL_GRACE_S=2 /' "$RN" > "$RT/tools/wad/run_gb_theta_uma_kgy_kill2.sh"
  id=20261216_000017; r=$H/work/runs/gbthv1_$id
  ( cd "$H" && exec env -i HOME="$H" USER=selftestacct PATH="$T/bin:/usr/bin:/bin" LANG=C.UTF-8 MOCK_DRV_TERMIGN=40 bash "$RT/tools/wad/run_gb_theta_uma_kgy_kill2.sh" --run "$id" "$PCX" ) > "$T/out" 2>&1 & bg=$!
  for i in $(seq 100); do [ -s "$r/driver.pid" ] && break; sleep 0.1; done; sleep 0.5
  kill -TERM "$bg"; wait "$bg"; rc=$?; sleep 0.3; dp=$(cat "$r/driver.pid" 2>/dev/null)
  ck r24 '[ $rc = 143 ] && grep -q "끊김 (신호)" "$r/STOPPED.txt" && grep -q "TERM 뒤 2 초에도 드라이버가 살아 있다 — KILL" "$r/chain.log" && [ -n "$dp" ] &&
    { [ ! -e "/proc/$dp" ] || [ "$(sed -E "s/^[0-9]+ \(.*\) ([A-Z]).*/\1/" "/proc/$dp/stat" 2>/dev/null)" = Z ]; }'
  [ -n "$dp" ] && kill -KILL "$dp" 2>/dev/null; rm -rf "$H/work/runs"
  # GM P2-d: 전용 코드 사본 — 드라이버 · preflight 가 code/ 사본에서 · 드라이버에 --ckpt_sha256 원장 (r31) · 블록 핀과 다름 (r29) · worktree 가 검사 뒤 바뀜 (r32) ·
  #   사본이 시작 직전에 바뀜 (r30) · --run 인자 (r33 · r34)
  reset; id=20261216_000021; r=$H/work/runs/gbthv1_$id; sx bash "$RN" --run "$id" "$PCX"
  ck r31 '[ $rc = 0 ] && grep -q "^RC=0 " "$r/done.txt" && [ "$(grep -c . "$M/drv_args")" = 2 ] &&
    [ "$(cut -d" " -f3 "$M/drv_args" | sort -u)" = "$r/code/tools/wad/gb_theta_uma.py" ] && grep -q -- " --device cuda --ckpt_sha256 $CK\$" "$M/drv_args" &&
    [ "$(cd "$r/code" && for f in $CODE_FILES; do printf "%s  %s\n" "$(sha256sum < "$f" | cut -c1-64)" "$f"; done | sha256sum | cut -c1-64)" = "$PCX" ] &&
    [ -s "$r/code/db/raw/dem_req03_gb_sep_010_398866/SHA256SUMS" ] && grep -qx "코드 사본 sha256 목록 $PCX (블록 핀 · 시작 직전 다시 대조)" "$r/node.txt" &&
    [ "$(grep -c "^— 코드 사본\|^— 시작 직전 코드 사본 다시" "$r/gates.txt")" = 2 ] && grep -q " · 드라이버 sha256 $(sha256sum < "$RT/tools/wad/gb_theta_uma.py" | cut -c1-64)$" "$r/node.txt"'
  rm -rf "$H/work/runs"
  id=20261216_000022; r=$H/work/runs/gbthv1_$id; sx bash "$RN" --run "$id" "$(printf "%064d" 0)"
  ck r29 '[ $rc = 2 ] && grep -q "코드 사본 sha256 목록 ≠ 블록 핀" "$r/STOPPED.txt" && grep -q "^RC=2 .* PREFLIGHT_RC=- DRIVER_RC=-$" "$r/done.txt" && [ ! -e "$r/preflight.log" ] && [ ! -e "$r/driver.pid" ] &&
    grep -q "^    [0-9a-f]\{16\}…  tools/wad/relax_uma_d3.py$" "$r/gates.txt"'; rm -rf "$H/work/runs"
  cp "$RT/tools/wad/relax_uma_d3.py" "$T/relax.keep"; echo "# 검사 뒤 바뀜 (Codex dispatch drift)" >> "$RT/tools/wad/relax_uma_d3.py"
  id=20261216_000023; r=$H/work/runs/gbthv1_$id; sx bash "$RN" --run "$id" "$PCX"
  ck r32 '[ $rc = 2 ] && grep -q "코드 사본 sha256 목록 ≠ 블록 핀" "$r/STOPPED.txt" && [ ! -e "$r/driver.pid" ]'; cp "$T/relax.keep" "$RT/tools/wad/relax_uma_d3.py"; rm -rf "$H/work/runs"
  reset; echo 2 > "$M/code_drift_at"; id=20261216_000024; r=$H/work/runs/gbthv1_$id; sx bash "$RN" --run "$id" "$PCX"
  ck r30 '[ $rc = 2 ] && grep -q "시작 직전 코드 사본 sha256 목록 ≠ 블록 핀" "$r/STOPPED.txt" && grep -q "^RC=2 .* PREFLIGHT_RC=0 DRIVER_RC=-$" "$r/done.txt" && [ ! -e "$r/driver.pid" ]'; reset; rm -rf "$H/work/runs"
  sx bash "$RN" --run 20261216_000025; ck r33 '[ $rc = 2 ] && grep -q "⛔ --run <ID> <코드 핀 목록 sha256" "$T/out" && [ ! -e "$H/work/runs" ]'
  sx bash "$RN" --run 20261216_000026 "${PCX:0:63}"; ck r34 '[ $rc = 2 ] && grep -q "코드 핀 목록 sha256 (PC" "$T/out" && [ ! -e "$H/work/runs" ]'
  # GM P2-c: 봉인 칸 — loaded_checkpoint_sha256 ≠ 원장 (r35) · 최상위 driver_sha256 ≠ 사본 드라이버 (r36) · 중복 키 (앞 = 딴 값 · 뒤 = 원장 — json 은 뒤를 읽는다 · r37)
  id=20261216_000027; r=$H/work/runs/gbthv1_$id; sx env MOCK_SEAL_CK_LOADED=3333 bash "$RN" --run "$id" "$PCX"
  ck r35 '[ $rc = 4 ] && grep -q "봉인의 체크포인트 sha256" "$r/STOPPED.txt"'; rm -rf "$H/work/runs"
  id=20261216_000028; r=$H/work/runs/gbthv1_$id; sx env MOCK_SEAL_DRV="$(printf "%064d" 0)" bash "$RN" --run "$id" "$PCX"
  ck r36 '[ $rc = 4 ] && grep -q "최상위 driver_sha256" "$r/STOPPED.txt"'; rm -rf "$H/work/runs"
  id=20261216_000029; r=$H/work/runs/gbthv1_$id; sx env MOCK_SEAL_DUP=1 bash "$RN" --run "$id" "$PCX"
  ck r37 '[ $rc = 4 ] && grep -q "중복 키" "$r/STOPPED.txt"'; rm -rf "$H/work/runs"
  # 사용자 결정 12-17 — 실행도 제한 갈래 (검사 · 시작 직전 둘 다): 기록 (gates · node · chain) · 표본은 사용률 (gpu_util.csv · 우리 프로세스 표본 없음) (r38) · 시작 직전 사용률이 넘음 (r39)
  printf '%s\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; printf '0\n2\n0\n' > "$M/util"; id=20261216_000030; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r38 '[ $rc = 0 ] && grep -q "^RC=0 " "$r/done.txt" && [ "$(grep -c "^  GPU    제한 갈래 ✓ — " "$r/gates.txt")" = 2 ] &&
    grep -q "^GPU 제한 갈래 — 계산 프로세스 조회 막힘 (종료 1 · " "$r/node.txt" && grep -qF "$RESTRICTED_MSG" "$r/node.txt" &&
    grep -q " · 카드 합계 ≤ 8000 MiB · 표본 3 개 (0.2 초 간격 · 메모리 + 사용률 한 조회) 마다 메모리 ≤ 8000 MiB · 사용률 ≤ 100 % (사용자 결정 12-17 " "$r/node.txt" &&
    grep -q "^GPU 제한 갈래 (드라이버 직전) — 계산 프로세스 조회 막힘 (종료 1 · " "$r/node.txt" &&
    [ "$(grep -c "GPU 제한 갈래 — 계산 프로세스 조회 막힘" "$r/chain.log")" = 2 ] && grep -q "^0, 0$" "$r/gpu_util.csv" && [ ! -s "$r/gpu_ours.csv" ]'; reset; rm -rf "$H/work/runs"
  printf '%s\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; printf '0\n0\n0\n101\n' > "$M/util"; id=20261216_000031; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r39 '[ $rc = 2 ] && grep -q "GPU 문턱 — 시작 직전" "$r/STOPPED.txt" && grep -q "^RC=2 .* PREFLIGHT_RC=0 DRIVER_RC=-$" "$r/done.txt" && [ ! -e "$r/driver.pid" ] &&
    grep -q "표본 (메모리 MiB / 사용률 %) 3812/101 · 제한 갈래 문턱" "$r/gates.txt"'; reset; rm -rf "$H/work/runs"
  # ── GP-B (Codex GN P1-2 · P2-3 · P2-4 — 사용자 결정 12-17 상한 그대로 · Li₂S S0-4 · S0-5 문과 같은 규칙): 표본 수 고정 (산술 반복 · seq 안 씀) · 간격 sleep 실패 = 멈춤 ·
  #   표본마다 메모리 + 사용률 한 조회 (둘째 · 셋째 표본에서 메모리가 넘어도 멈춤 · 드라이버 0 번) · 정수 꼴 (안쪽 빈칸 '2 1' · 7 자리 · 과대 정수 · 소수 · 부호 · 탭) ·
  #   한 줄 (빈 줄 더 · 앞 빈 줄) · 제한 문구 바이트 그대로 (빈 줄 더 · CR · 종료 0) · 드라이버 직전 갈래 node.txt (P2-4) · 실행 중 표본 실패 chain.log (P2-4)
  #   (옛 실행기에 이 시험을 붙이면 c58–c64 · c65 · r40–r43 이 빨개진다 — 옛 사용률 단독 조회는 가짜 nvidia-smi 가 아직 받는다)
  local sleep_real; sleep_real=$(command -v sleep)
  RQ() { printf '%s\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; }
  RQ; printf '#!/bin/bash\nexit 1\n' > "$T/bin/seq"; chmod +x "$T/bin/seq"; sx bash "$RU" --check
  ck c58 '[ $rc = 0 ] && grep -q "제한 갈래 ✓ — .* → 표본 3 개 (메모리 MiB / 사용률 %: 3812/0 · 3812/0 · 3812/0)" "$T/out" && [ "$(cat "$M/ucount" 2>/dev/null)" = 3 ]'; reset   # seq 가 빈 목록 (옛 꼴 = 0 개로 통과)
  RQ; printf '#!/bin/bash\necho 1\nexit 1\n' > "$T/bin/seq"; chmod +x "$T/bin/seq"; sx bash "$RU" --check
  ck c58b '[ $rc = 0 ] && [ "$(cat "$M/ucount" 2>/dev/null)" = 3 ]'; reset   # seq 가 한 줄 뒤 실패 (옛 꼴 = 1 개로 통과)
  sed 's/^UTIL_MAX=100; UTIL_N=3; UTIL_EVERY=5 /UTIL_MAX=100; UTIL_N=0; UTIL_EVERY=0.2 /' "$RN" > "$RT/tools/wad/run_gb_theta_uma_kgy_n0.sh"
  sed 's/^UTIL_MAX=100; UTIL_N=3; UTIL_EVERY=5 /UTIL_MAX=100; UTIL_N=1; UTIL_EVERY=0.2 /' "$RN" > "$RT/tools/wad/run_gb_theta_uma_kgy_n1.sh"
  RQ; sx bash "$RT/tools/wad/run_gb_theta_uma_kgy_n0.sh" --check; ck c59 '[ $rc = 1 ] && grep -q "⛔ 제한 갈래 유효 표본 0 개 (UTIL_N 0 · 3 개 이상이어야)" "$T/out" && ! grep -q "제한 갈래 ✓" "$T/out"'; reset
  RQ; sx bash "$RT/tools/wad/run_gb_theta_uma_kgy_n1.sh" --check; ck c59b '[ $rc = 1 ] && grep -q "⛔ 제한 갈래 유효 표본 1 개 (UTIL_N 1 · 3 개 이상이어야)" "$T/out" && ! grep -q "제한 갈래 ✓" "$T/out"'; reset
  RQ; printf '#!/bin/bash\n[ "$1" = 0.2 ] && exit 1\nexec %s "$@"\n' "$sleep_real" > "$T/bin/sleep"; chmod +x "$T/bin/sleep"; sx bash "$RU" --check
  ck c60 '[ $rc = 1 ] && grep -q "⛔ 표본 간격 대기 (sleep 0.2) 실패" "$T/out" && ! grep -q "제한 갈래 ✓" "$T/out" && [ "$(cat "$M/ucount")" = 1 ]'; reset
  RQ; printf '3812\n16000\n3812\n' > "$M/smem"; sx bash "$RU" --check
  ck c61 '[ $rc = 1 ] && grep -q "→ 표본 (메모리 MiB / 사용률 %) 3812/0 · 16000/0 · 제한 갈래 문턱: 표본마다 메모리 ≤ 8000 MiB" "$T/out" && [ "$(cat "$M/ucount")" = 2 ] && [ ! -s "$M/bind_calls" ]'; reset
  RQ; printf '3812\n3812\n8001\n' > "$M/smem"; sx bash "$RU" --check
  ck c61b '[ $rc = 1 ] && grep -q "→ 표본 (메모리 MiB / 사용률 %) 3812/0 · 3812/0 · 8001/0 · 제한 갈래 문턱" "$T/out" && [ "$(cat "$M/ucount")" = 3 ]'; reset   # 셋째 표본 · 경계 + 1
  RQ; printf '8000\n' > "$M/smem"; sx bash "$RU" --check; ck c61c '[ $rc = 0 ] && grep -q "표본 3 개 (메모리 MiB / 사용률 %: 8000/0 · 8000/0 · 8000/0)" "$T/out" && grep -q "검사 다 통과" "$T/out"'; reset   # 경계 8,000 은 통과
  RQ; printf '0\n2 1\n0\n' > "$M/util"; sx bash "$RU" --check; ck c62 '[ $rc = 1 ] && grep -q "⛔ GPU 표본 꼴이 .* (표본 2 · " "$T/out"'; reset   # 사용률 '2 1' (옛 꼴 = 21)
  RQ; printf '3812\n38 12\n' > "$M/smem"; sx bash "$RU" --check; ck c62b '[ $rc = 1 ] && grep -q "⛔ GPU 표본 꼴이 .* (표본 2 · " "$T/out"'; reset   # 표본 메모리 '38 12'
  echo "0, NVIDIA GeForce RTX 3090, 38 12, 24576" > "$M/gpu"; sx bash "$RU" --check
  ck c62c '[ $rc = 1 ] && grep -q "⛔ 다른 계산이 이 GPU 를 쓰고 있다 (NVIDIA GeForce RTX 3090 · 합계 38 12 / 24576 MiB · 계산 프로세스 0 개 · 문턱" "$T/out"'; reset   # 카드 합계 '38 12' (프로세스 표 · 옛 꼴 = 3812)
  RQ; echo "0, NVIDIA GeForce RTX 3090, 38 12, 24576" > "$M/gpu"; sx bash "$RU" --check
  ck c62d '[ $rc = 1 ] && grep -q "제한 갈래 문턱: 합계 ≤ 8000 MiB · 합계는 정수 1–6 자리" "$T/out" && [ ! -e "$M/ucount" ]'; reset   # 카드 합계 '38 12' (제한 갈래)
  RQ; printf '0\n99999999999999999999999999\n' > "$M/util"; sx bash "$RU" --check; ck c63 '[ $rc = 1 ] && grep -q "⛔ GPU 표본 꼴이 .* (표본 2 · " "$T/out"'; reset   # 과대 정수 (옛 꼴 = 비교 오류 뒤 통과)
  echo "0, NVIDIA GeForce RTX 3090, 99999999999999999999999999, 24576" > "$M/gpu"; sx bash "$RU" --check
  ck c63b '[ $rc = 1 ] && grep -q "⛔ 다른 계산이 이 GPU 를 쓰고 있다" "$T/out" && ! grep -q "검사 다 통과" "$T/out"'; reset   # 카드 합계 과대 정수 (프로세스 표)
  RQ; printf '0000018\n' > "$M/util"; sx bash "$RU" --check; ck c63c '[ $rc = 1 ] && grep -q "⛔ GPU 표본 꼴이 .* (표본 1 · " "$T/out"'; reset   # 7 자리 (값은 18)
  echo "0, NVIDIA GeForce RTX 3090, 0003812, 24576" > "$M/gpu"; sx bash "$RU" --check
  ck c62e '[ $rc = 1 ] && grep -q "⛔ 다른 계산이 이 GPU 를 쓰고 있다 (NVIDIA GeForce RTX 3090 · 합계 0003812 / 24576 MiB · 계산 프로세스 0 개 · 문턱" "$T/out"'; reset   # 카드 합계 7 자리 (값은 3812 · 프로세스 표)
  RQ; echo "0, NVIDIA GeForce RTX 3090, 0003812, 24576" > "$M/gpu"; sx bash "$RU" --check
  ck c62f '[ $rc = 1 ] && grep -q "제한 갈래 문턱: 합계 ≤ 8000 MiB · 합계는 정수 1–6 자리" "$T/out"'; reset   # 카드 합계 7 자리 (제한 갈래)
  RQ; printf '0003812\n' > "$M/smem"; sx bash "$RU" --check; ck c62g '[ $rc = 1 ] && grep -q "⛔ GPU 표본 꼴이 .* (표본 1 · " "$T/out"'; reset   # 표본 메모리 7 자리 (값은 3812)
  RQ; printf '12\n' > "$M/sraw_1"; sx bash "$RU" --check; ck c63i '[ $rc = 1 ] && grep -q "⛔ GPU 표본 꼴이 .* (표본 1 · " "$T/out"'; reset   # 칸 하나 (쉼표 없음)
  local w miss=""
  for w in "[N/A]" "3812.5" "-1" "+3812" "0x10" ""; do   # 메모리 칸 정수 아님 (옛 꼴은 표본 메모리를 안 봐서 통과)
    RQ; printf '%s\n' "$w" > "$M/smem"; [ -n "$w" ] || printf '3812,\n' > "$M/sraw_1"; sx bash "$RU" --check   # 빈 칸은 사용률 칸 ('3812,')
    { [ $rc = 1 ] && grep -q "⛔ GPU 표본 꼴이 .* (표본 1 · " "$T/out"; } || miss="$miss [$w]"; reset
  done
  ck c63d '[ -z "$miss" ]'
  RQ; printf '18.5\n' > "$M/util"; sx bash "$RU" --check; ck c63e '[ $rc = 1 ] && grep -q "⛔ GPU 표본 꼴이" "$T/out"'; reset   # 사용률 소수 (옛 꼴도 멈춤 — 회귀)
  RQ; printf '3812, 18, 0\n' > "$M/sraw_1"; sx bash "$RU" --check; ck c63f '[ $rc = 1 ] && grep -q "⛔ GPU 표본 꼴이 .* (표본 1 · " "$T/out"'; reset   # 칸 셋
  RQ; printf '3812,\t18\n' > "$M/sraw_1"; sx bash "$RU" --check; ck c63g '[ $rc = 1 ] && grep -q "⛔ GPU 표본 꼴이 .* (표본 1 · " "$T/out"'; reset   # 탭 (양끝 빈칸만 뗀다)
  RQ; printf '  3812 ,   18  \n' > "$M/sraw_1"; sx bash "$RU" --check; ck c63h '[ $rc = 0 ] && grep -q "표본 3 개 (메모리 MiB / 사용률 %: 3812/18 · 3812/0 · 3812/0)" "$T/out"'; reset   # 양끝 빈칸은 뗀다 (양성)
  RQ; printf '3812, 18\n\n' > "$M/sraw_1"; sx bash "$RU" --check; ck c64 '[ $rc = 1 ] && grep -q "⛔ GPU 표본 꼴이 .* (표본 1 · " "$T/out"'; reset   # 표본 뒤 빈 줄
  RQ; printf '\n3812, 18\n' > "$M/sraw_1"; sx bash "$RU" --check; ck c64b '[ $rc = 1 ] && grep -q "⛔ GPU 표본 꼴이 .* (표본 1 · " "$T/out"'; reset   # 앞 빈 줄
  RQ; printf '3812, 18' > "$M/sraw_1"; sx bash "$RU" --check; ck c64c '[ $rc = 0 ] && grep -q "3812/18 · 3812/0 · 3812/0" "$T/out"'; reset   # 끝 줄바꿈 없음 (양성)
  printf '%s\n\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; sx bash "$RU" --check
  ck c65 '[ $rc = 1 ] && grep -q "계산 프로세스 조회 실패 (종료 1 " "$T/out" && ! grep -q "제한 갈래 ✓" "$T/out"'; reset   # 문구 + 빈 줄 (옛 꼴 = 명령 치환이 지워 통과)
  printf '%s' "$RESTRICTED_MSG" > "$M/apps_restricted"; sx bash "$RU" --check; ck c65b '[ $rc = 0 ] && grep -q "제한 갈래 ✓" "$T/out"'; reset   # 끝 줄바꿈 없는 그 문구 (양성)
  printf '%s\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; echo 0 > "$M/apps_restricted_rc"; sx bash "$RU" --check
  ck c65c '[ $rc = 1 ] && grep -q "메모리 모름 1" "$T/out" && ! grep -q "제한 갈래 ✓" "$T/out"'; reset   # 그 문구 · 종료 0 (회귀)
  printf '\n%s\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; sx bash "$RU" --check; ck c65d '[ $rc = 1 ] && ! grep -q "제한 갈래 ✓" "$T/out"'; reset   # 앞 빈 줄 (회귀)
  printf '%s\r\n' "$RESTRICTED_MSG" > "$M/apps_restricted"; sx bash "$RU" --check; ck c65e '[ $rc = 1 ] && ! grep -q "제한 갈래 ✓" "$T/out"'; reset   # CR (회귀)
  # 실행 — 시작 때 · 드라이버 직전 표본에서 메모리가 넘으면 드라이버 0 번 (r40 · r41 · r41b) · 드라이버 직전에만 제한 갈래 (r42) · 프로세스 표 (r42b) · 실행 중 표본 실패 (r43–r43c)
  RQ; printf '3812\n16000\n3812\n' > "$M/smem"; id=20261216_000040; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r40 '[ $rc = 2 ] && grep -q "검사 거부 — ⛔ 다른 계산이 이 GPU" "$r/STOPPED.txt" && grep -q "^RC=2 .* PREFLIGHT_RC=- DRIVER_RC=-$" "$r/done.txt" && [ ! -e "$r/driver.pid" ] &&
    ! grep -q -- "--device cuda" "$M/drv_args" 2>/dev/null && [ ! -e "$r/preflight.log" ]'; reset; rm -rf "$H/work/runs"
  RQ; printf '3812\n3812\n3812\n3812\n3812\n16000\n' > "$M/smem"; id=20261216_000041; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r41 '[ $rc = 2 ] && grep -q "GPU 문턱 — 시작 직전" "$r/STOPPED.txt" && grep -q "^RC=2 .* PREFLIGHT_RC=0 DRIVER_RC=-$" "$r/done.txt" && [ ! -e "$r/driver.pid" ] &&
    [ "$(grep -c -- "--device cuda" "$M/drv_args" 2>/dev/null)" = 0 ] && grep -q "표본 (메모리 MiB / 사용률 %) 3812/0 · 3812/0 · 16000/0 · 제한 갈래 문턱" "$r/gates.txt"'; reset; rm -rf "$H/work/runs"
  RQ; printf '3812\n3812\n3812\n3812\n16000\n3812\n' > "$M/smem"; id=20261216_000042; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r41b '[ $rc = 2 ] && grep -q "GPU 문턱 — 시작 직전" "$r/STOPPED.txt" && [ "$(grep -c -- "--device cuda" "$M/drv_args" 2>/dev/null)" = 0 ] && grep -q "3812/0 · 16000/0 · 제한 갈래 문턱" "$r/gates.txt"'; reset; rm -rf "$H/work/runs"
  RQ; echo 1 > "$M/apps_restricted_after"; id=20261216_000043; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r42 '[ $rc = 0 ] && grep -q "^RC=0 " "$r/done.txt" && grep -q "^GPU 제한 갈래 (드라이버 직전) — 계산 프로세스 조회 막힘 (종료 1 · " "$r/node.txt" && ! grep -q "^GPU 제한 갈래 — " "$r/node.txt" &&
    [ "$(grep -c "^  GPU    제한 갈래 ✓ — " "$r/gates.txt")" = 1 ] && [ "$(grep -c "GPU 제한 갈래 — 계산 프로세스 조회 막힘" "$r/chain.log")" = 1 ]'; reset; rm -rf "$H/work/runs"
  id=20261216_000044; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r42b '[ $rc = 0 ] && grep -q "^GPU 프로세스 표 (드라이버 직전) — NVIDIA GeForce RTX 3090 · 합계 3812 / 24576 MiB · 계산 프로세스 0 개$" "$r/node.txt" && ! grep -q "^GPU 제한 갈래" "$r/node.txt"'; reset; rm -rf "$H/work/runs"
  RQ; touch "$M/run_util_fail"; id=20261216_000045; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r43 '[ $rc = 0 ] && grep -q "^RC=0 " "$r/done.txt" && grep -qE "^\[[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}\] GPU 표본 실패 — 카드 사용률 \(제한 갈래 · 종료 9\) \(실행 중 · 멈추지 않는다\)$" "$r/chain.log" && [ ! -s "$r/gpu_util.csv" ]'; reset; rm -rf "$H/work/runs"
  touch "$M/run_mem_fail"; id=20261216_000046; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r43b '[ $rc = 0 ] && grep -qE "^\[[0-9-]+ [0-9:]+\] GPU 표본 실패 — 카드 메모리 \(종료 9\) \(실행 중 · 멈추지 않는다\)$" "$r/chain.log" && [ ! -s "$r/gpumem.csv" ]'; reset; rm -rf "$H/work/runs"
  touch "$M/run_apps_fail"; id=20261216_000047; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r43c '[ $rc = 0 ] && grep -qE "^\[[0-9-]+ [0-9:]+\] GPU 표본 실패 — 계산 프로세스 \(종료 9\) \(실행 중 · 멈추지 않는다\)$" "$r/chain.log" && [ ! -s "$r/gpu_ours.csv" ]'; reset; rm -rf "$H/work/runs"
  touch "$M/run_mem_garbage"; id=20261216_000048; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r43d '[ $rc = 0 ] && grep -qE "^\[[0-9-]+ [0-9:]+\] GPU 표본 실패 — 카드 메모리 \(종료 0 · 꼴 다름\) \(실행 중 · 멈추지 않는다\)$" "$r/chain.log" && [ ! -s "$r/gpumem.csv" ]'; reset; rm -rf "$H/work/runs"
  RQ; touch "$M/run_util_garbage"; id=20261216_000049; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r43e '[ $rc = 0 ] && grep -qE "^\[[0-9-]+ [0-9:]+\] GPU 표본 실패 — 카드 사용률 \(제한 갈래 · 종료 0 · 꼴 다름\) \(실행 중 · 멈추지 않는다\)$" "$r/chain.log" && [ ! -s "$r/gpu_util.csv" ]'; reset; rm -rf "$H/work/runs"
  # ── GQ-B (Codex GP P2-3 — 합성 NUL): nvidia-smi 출력은 파일로 먼저 받고, 인쇄 가능한 ASCII · 줄바꿈 밖 바이트 (NUL) 가 있으면 셸 변수로 안 옮긴다 —
  #   검사 (--check) 의 제한 문구 (c66) · 표본 (c66b) · 카드 조회 (c66c) · 계산 프로세스 표 (c66d) · 실행 시작 때 표본 (r44) · 드라이버 직전 표본 (r44b · Codex util_nul) ·
  #   실행 중 표본 (카드 메모리 r44c · 사용률 r44d · 계산 프로세스 r44e — 멈추지 않고 chain.log 에 한 줄 · csv 에 안 넣음)
  #   (옛 실행기에 붙이면 다 빨갛다 — bash 명령 치환이 NUL 을 버려 'restr<NUL>icted.' = 문구 · '2<NUL>1' = 21 · '38<NUL>12' = 3812 · '10<NUL>23' = 1023 으로 읽혔다)
  printf 'Process-level GPU information is restr\0icted.\n' > "$M/apps_restricted"; sx bash "$RU" --check
  ck c66 '[ $rc = 1 ] && ! grep -q "제한 갈래 ✓" "$T/out" && grep -q "계산 프로세스 조회 실패 (종료 1 " "$T/out" && [ ! -s "$M/bind_calls" ]'; reset
  RQ; printf '3812,2\0001\n' > "$M/sraw_2"; sx bash "$RU" --check
  ck c66b '[ $rc = 1 ] && grep -q "⛔ GPU 표본 꼴이 .* (표본 2 · 제한 갈래 · 빈 줄 더 .* · NUL · 제어 바이트)" "$T/out" && ! grep -q "제한 갈래 ✓" "$T/out"'; reset
  printf '0, NVIDIA GeForce RTX 3090, 38\00012, 24576\n' > "$M/gpu"; sx bash "$RN" --check
  ck c66c '[ $rc = 1 ] && grep -q "⛔ nvidia-smi 카드 조회 출력에 NUL · 제어 바이트" "$T/out" && ! grep -q "검사 다 통과" "$T/out"'; reset
  printf '4242, 10\00023\n' > "$M/apps"; sx bash "$RN" --check
  ck c66d '[ $rc = 1 ] && grep -q "⛔ nvidia-smi 계산 프로세스 조회 출력에 NUL · 제어 바이트" "$T/out" && ! grep -q "검사 다 통과" "$T/out"'; reset
  RQ; printf '3812,2\0001\n' > "$M/sraw_2"; id=20261216_000050; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r44 '[ $rc = 2 ] && grep -q "검사 거부 — ⛔ GPU 표본 꼴이" "$r/STOPPED.txt" && grep -q "^RC=2 .* PREFLIGHT_RC=- DRIVER_RC=-$" "$r/done.txt" && [ ! -e "$r/driver.pid" ] &&
    ! grep -q -- "--device cuda" "$M/drv_args" 2>/dev/null'; reset; rm -rf "$H/work/runs"
  RQ; printf '3812,2\0001\n' > "$M/sraw_6"; id=20261216_000051; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r44b '[ $rc = 2 ] && grep -q "GPU 문턱 — 시작 직전" "$r/STOPPED.txt" && grep -q "^RC=2 .* PREFLIGHT_RC=0 DRIVER_RC=-$" "$r/done.txt" && [ ! -e "$r/driver.pid" ] &&
    [ "$(grep -c -- "--device cuda" "$M/drv_args" 2>/dev/null)" = 0 ] && grep -q "⛔ GPU 표본 꼴이 .* (표본 3 · 제한 갈래 · 빈 줄 더 .* · NUL · 제어 바이트)" "$r/gates.txt"'; reset; rm -rf "$H/work/runs"
  printf '0, 38\00012\n' > "$M/run_mem_raw"; id=20261216_000052; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r44c '[ $rc = 0 ] && grep -qE "^\[[0-9-]+ [0-9:]+\] GPU 표본 실패 — 카드 메모리 \(종료 0 · 꼴 다름\) \(실행 중 · 멈추지 않는다\)$" "$r/chain.log" && [ ! -s "$r/gpumem.csv" ]'; reset; rm -rf "$H/work/runs"
  RQ; printf '0, 1\0003\n' > "$M/run_util_raw"; id=20261216_000053; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r44d '[ $rc = 0 ] && grep -qE "^\[[0-9-]+ [0-9:]+\] GPU 표본 실패 — 카드 사용률 \(제한 갈래 · 종료 0 · 꼴 다름\) \(실행 중 · 멈추지 않는다\)$" "$r/chain.log" && [ ! -s "$r/gpu_util.csv" ]'; reset; rm -rf "$H/work/runs"
  printf 'PID, 15\00030\n' > "$M/run_apps_raw"; id=20261216_000054; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r44e '[ $rc = 0 ] && grep -qE "^\[[0-9-]+ [0-9:]+\] GPU 표본 실패 — 계산 프로세스 \(종료 0 · NUL · 제어 바이트\) \(실행 중 · 멈추지 않는다\)$" "$r/chain.log" && [ ! -s "$r/gpu_ours.csv" ]'; reset; rm -rf "$H/work/runs"
  # ── GR-B (Codex GQ P1-1 · 사용자 12-18 '셋 다 권고대로'): nvidia-smi 출력 파일은 판독기 하나 (smi_read — od 한 번이 열기 · 읽기 · 바이트 검사) 로만 읽고 반환 코드부터 본다 —
  #   짧게 읽고 실패 (c67b · c67c · r45g · r45h · r45i) · 읽기 오류 (c67d · r45 · r45b) · 검사 도구 실패 (c67e · r45d) · 검사 직후 폴더 사라짐 (c67f · r45c) · 판독 전에 폴더 사라짐 = 열기 실패 (c67g–c67i) ·
  #   od 가 꼴 다른 줄 · 실패 (c67k · c67l) 는 다 멈춤 · 드라이버 0 번 (세 지점: --check · 실행 시작 · 드라이버 직전) · 정상적인 빈 프로세스 표는 지나감 (c67j) · 실행 중 표본은 chain.log '못 읽음' · CSV 에 안 씀 (r46–r46c)
  #   대조 (Codex 그대로 · 옛 판도 멈춤): c67 (gpu_io normal · 셋째 표본 31 %) · r45e (busy_last) · r45f (nul_last)
  #   (옛 실행기에 붙이면 대조 셋 · c67j 밖은 다 빨갛다 — tr | wc 로 검사하고 cat 으로 따로 읽어 tr · cat 실패를 가렸다 · Codex B/gpu_run.json · B/gpu_io.json)
  local od_real cat_real tr_real vd vs RV
  od_real=$(command -v od); cat_real=$(command -v cat); tr_real=$(command -v tr)
  cat > "$M/rdwrap" <<EOF
#!/bin/bash
# 가짜 판독 도구 (od · cat · tr 한 글 — 이름으로 갈린다 · GQ P1-1 시험): $M/rdx = '<꼴> <이름> <몇 번째|all> <바이트> [run]' — 그 nvidia-smi 출력 파일 (gbthv1smi.*/<이름>) 을 읽을 때
#   err  = n 번째 읽기 (cat · od) 가 앞 <바이트> 바이트만 내고 종료 1 (짧게 읽고 실패 · Codex gpu_io short_error · gpu_run read_error)
#   chk  = n 번째 바이트 검사 · 판독 (tr · od) 이 아무것도 안 내고 종료 1 (Codex gpu_run tr_error)
#   drop = n 번째 바이트 검사 · 판독 (tr · od) 이 끝까지 읽은 바로 뒤 그 폴더를 옮김 (Codex gpu_run drop_a — 검사 직후 사라짐)
#   run  = driver.pid 가 생긴 뒤 (실행 중 표본) 의 읽기만 센다 · 그 밖은 진짜 도구
me=\${0##*/}; case \$me in od) real=$od_real;; cat) real=$cat_real;; *) real=$tr_real;; esac
f=""; if [ "\$me" = cat ]; then [ \$# = 2 ] && [ "\$1" = -- ] && f=\$2; else f=\$(readlink /proc/\$\$/fd/0 2>/dev/null); fi
[ -n "\$f" ] && [ -s "$M/rdx" ] || exec "\$real" "\$@"
read -r mode b k nb when < "$M/rdx"
case \$f in */gbthv1smi.*/"\$b") ;; *) exec "\$real" "\$@";; esac
case "\$mode:\$me" in err:cat|err:od|chk:tr|chk:od|drop:tr|drop:od) ;; *) exec "\$real" "\$@";; esac
if [ "\$when" = run ]; then ls "$H"/work/runs/gbthv1_*/driver.pid > /dev/null 2>&1 || exec "\$real" "\$@"; fi
n=\$(( \$($cat_real "$M/rdxc" 2>/dev/null || echo 0) + 1 )); echo "\$n" > "$M/rdxc"
[ "\$k" = all ] || [ "\$k" = "\$n" ] || exec "\$real" "\$@"
case \$mode in
  err) if [ "\$me" = cat ]; then head -c "\$nb" -- "\$f"; else head -c "\$nb" | "\$real" "\$@"; fi; exit 1;;
  chk) exit 1;;
  drop) "\$real" "\$@"; rc=\$?; mv -- "\${f%/*}" "$T/dropped.\$n.\$\$" 2>/dev/null; exit \$rc;;
esac
exec "\$real" "\$@"
EOF
  rdx() { local x; printf '%s\n' "$*" > "$M/rdx"; rm -f "$M/rdxc"; for x in od cat tr; do cp "$M/rdwrap" "$T/bin/$x" && chmod +x "$T/bin/$x"; done; }
  busy_a() { echo "$1" > "$M/apps_at"; printf '233, 2500\n' > "$M/apps_at_out"; }   # n 번째 계산 프로세스 조회만 남의 계산 2,500 MiB (Codex busy_last 꼴)
  nul_a() { echo "$1" > "$M/apps_at"; printf 'Process-level GPU information is restr\0icted.\n' > "$M/apps_at_out"; echo 1 > "$M/apps_at_rc"; }   # n 번째만 NUL 든 제한 문구 · 종료 1 (Codex nul_last 꼴)
  RQ; printf '8000\n8000\n8000\n' > "$M/smem"; printf '0\n0\n101\n' > "$M/util"; sx bash "$RU" --check
  ck c67 '[ $rc = 1 ] && grep -q "표본 (메모리 MiB / 사용률 %) 8000/0 · 8000/0 · 8000/101 · 제한 갈래 문턱" "$T/out" && [ ! -s "$M/bind_calls" ]'; reset   # 대조 (Codex gpu_io normal · 12-21 UTIL_MAX 100 — 31 대신 101 로 '끝까지 읽어 멈춤' 을 본다)
  RQ; printf '8000\n8000\n8000\n' > "$M/smem"; printf '0\n0\n101\n' > "$M/util"; rdx err s 3 7; sx bash "$RU" --check
  ck c67b '[ $rc = 1 ] && grep -q "⛔ GPU 표본 출력을 못 읽었다 (표본 3 · 제한 갈래 · 열기 · 읽기 실패" "$T/out" && ! grep -q "제한 갈래 ✓" "$T/out" && ! grep -qE "8000/1([^0-9]|$)" "$T/out" && [ ! -s "$M/bind_calls" ]'; reset   # Codex gpu_io short_error ('8000, 1' 만 읽고 종료 1 · 12-21 은 101 의 앞 7 바이트)
  echo "0, NVIDIA GeForce RTX 3090, 9000, 24576" > "$M/gpu"; rdx err q 1 30; sx bash "$RN" --check
  ck c67c '[ $rc = 1 ] && grep -q "⛔ nvidia-smi 카드 조회 출력을 못 읽었다 (열기 · 읽기 실패" "$T/out" && ! grep -q "검사 다 통과" "$T/out" && [ ! -s "$M/bind_calls" ]'; reset   # 카드 9,000 → '…, 90' 까지만 읽고 종료 1
  printf '233, 2500\n' > "$M/apps"; rdx err a 1 0; sx bash "$RN" --check
  ck c67d '[ $rc = 1 ] && grep -q "⛔ nvidia-smi 계산 프로세스 조회 출력을 못 읽었다 (열기 · 읽기 실패" "$T/out" && ! grep -q "계산 프로세스 0 개" "$T/out" && [ ! -s "$M/bind_calls" ]'; reset   # Codex read_error (--check)
  printf 'Process-level GPU information is restr\0icted.\n' > "$M/apps_restricted"; rdx chk a 1 0; sx bash "$RU" --check
  ck c67e '[ $rc = 1 ] && ! grep -q "제한 갈래 ✓" "$T/out" && grep -q "계산 프로세스 조회 실패 (종료 1 · 출력 못 읽음" "$T/out" && [ ! -s "$M/bind_calls" ]'; reset   # Codex tr_error (--check)
  printf '233, 2500\n' > "$M/apps"; rdx drop a 1 0; sx bash "$RN" --check
  ck c67f '[ $rc = 1 ] && grep -q "계산 프로세스 1 개 · 문턱" "$T/out" && grep -q "넘는 프로세스 1" "$T/out" && [ ! -s "$M/bind_calls" ]'; reset   # Codex drop_a (--check · 검사 직후 사라짐)
  echo "q 1" > "$M/smi_gone"; sx bash "$RN" --check; ck c67g '[ $rc = 1 ] && grep -q "⛔ nvidia-smi 카드 조회 출력을 못 읽었다" "$T/out" && [ ! -s "$M/bind_calls" ]'; reset
  echo "a 1" > "$M/smi_gone"; sx bash "$RN" --check; ck c67h '[ $rc = 1 ] && grep -q "⛔ nvidia-smi 계산 프로세스 조회 출력을 못 읽었다" "$T/out" && [ ! -s "$M/bind_calls" ]'; reset
  RQ; echo "s 2" > "$M/smi_gone"; sx bash "$RU" --check; ck c67i '[ $rc = 1 ] && grep -q "⛔ GPU 표본 출력을 못 읽었다 (표본 2 · " "$T/out" && ! grep -q "제한 갈래 ✓" "$T/out"'; reset
  sx bash "$RN" --check; ck c67j '[ $rc = 0 ] && grep -qx "  GPU    NVIDIA GeForce RTX 3090 · 합계 3812 / 24576 MiB · 계산 프로세스 0 개 ✓ (문턱 합계 ≤ 8000 · 프로세스마다 < 1024 MiB)" "$T/out"'; reset   # 정상적인 빈 프로세스 표 (양성)
  printf '#!/bin/bash\necho " zz 0a"\n' > "$T/bin/od"; chmod +x "$T/bin/od"; sx bash "$RN" --check
  ck c67k '[ $rc = 1 ] && grep -q "⛔ nvidia-smi 카드 조회 출력에 NUL · 제어 바이트" "$T/out" && [ ! -s "$M/bind_calls" ]'; reset   # od 가 꼴 다른 칸을 냄 → 검사 실패
  printf '#!/bin/bash\nexit 127\n' > "$T/bin/od"; chmod +x "$T/bin/od"; sx bash "$RN" --check
  ck c67l '[ $rc = 1 ] && grep -q "⛔ nvidia-smi 카드 조회 출력을 못 읽었다" "$T/out" && [ ! -s "$M/bind_calls" ]'; reset   # od 없음 · 실패 → 못 읽음 (안전한 쪽)
  # ── GS-0 (Codex GR P1-3 · 사용자 12-18 '둘 다 권고대로'): 판독기 안에서 bash 가 here-string 임시 입력을 못 만드는 실패 (파일 크기 한도 · 5.0 호환) 를 빈 표로 읽지 않는다 —
  #   함수 단독 (c70 5.0 호환 + 1 KiB 한도 · 작은 표 / c70b 기본 bash + 32 KiB 한도 · 큰 표 — 실패면 반환 1 · 빈 글) · 대조 (c70c — 한도 없으면 바이트 그대로 · 반환 0) ·
  #   256 바이트 분류 (c70d — 줄바꿈 · 0x20–0x7E 만 0 · 나머지 2) · 문턱 (c70e — 큰 표 끝 '233, 2500' 이 '계산 프로세스 0 개' 로 안 읽힘 · 결박 탐침 안 부름)
  #   (옛 판독기에 붙이면 c70 · c70b · c70e 가 빨갛다 — read 반환을 안 봐 빈 배열 → 반환 0 · 빈 글 · Codex B/small_read · B/bytecheck)
  local i srx
  sed -n '/^smi_read() {/,/^}/p' "$SELF" > "$M/sr_fn.sh"
  printf '%s\n' 'z=old; smi_read z "$1"; r=$?; printf "%s" "$z" > "$2"; exit $r' > "$M/sr_call.sh"
  : > "$M/sr_small"; for ((i = 0; i < 40; i++)); do printf '%d, 2\n' $((100000 + i)); done >> "$M/sr_small"; printf '233, 2500\n' >> "$M/sr_small"
  : > "$M/sr_big"; for ((i = 0; i < 2400; i++)); do printf '%d, 2\n' $((100000 + i)); done >> "$M/sr_big"; printf '233, 2500\n' >> "$M/sr_big"
  srb() { rm -f "$M/sr_out"; bash --norc --noprofile -c "$1"'; . "$0"; . "$1" "$2" "$3"' "$M/sr_fn.sh" "$M/sr_call.sh" "$2" "$M/sr_out" > "$T/out" 2>&1; rc=$?; }
  srb "BASH_COMPAT=50; ulimit -f 1; trap '' XFSZ" "$M/sr_small"; ck c70 '[ $rc = 1 ] && [ ! -s "$M/sr_out" ]'
  srb "ulimit -f 32; trap '' XFSZ" "$M/sr_big"; ck c70b '[ $rc = 1 ] && [ ! -s "$M/sr_out" ]'
  srb "true" "$M/sr_big"; ck c70c '[ $rc = 0 ] && cmp -s "$M/sr_out" "$M/sr_big"' && { srb "true" "$M/sr_small"; ck c70c2 '[ $rc = 0 ] && cmp -s "$M/sr_out" "$M/sr_small"'; }
  for ((i = 0; i < 256; i++)); do printf "\\x$(printf %02x "$i")" > "$M/byte_$i"; done
  srx=$(bash --norc --noprofile -c '. "$0"; bad=0; for ((i = 0; i < 256; i++)); do smi_read z "$1/byte_$i"; r=$?; if [ "$i" = 10 ] || { [ "$i" -ge 32 ] && [ "$i" -le 126 ]; }; then w=0; else w=2; fi; [ "$r" = "$w" ] || bad=$((bad + 1)); done; echo "$bad"' "$M/sr_fn.sh" "$M" 2>&1)
  ck c70d '[ "$srx" = 0 ]'
  cp "$M/sr_big" "$M/apps"; sx bash -c 'ulimit -f 32; trap "" XFSZ; exec bash "$0" --check' "$RN"
  ck c70e '[ $rc = 1 ] && grep -q "⛔ nvidia-smi 계산 프로세스 조회 출력을 못 읽었다" "$T/out" && ! grep -q "계산 프로세스 0 개" "$T/out" && [ ! -s "$M/bind_calls" ]'; reset
  # 실행 — 시작 때 문턱 (r45 · r45h) · 드라이버 직전 문턱 (r45b · r45c · r45d · r45g · r45i) 의 판독 실패 → 드라이버 0 번 · 대조 (r45e busy_last · r45f nul_last)
  busy_a 1; rdx err a 1 0; id=20261216_000060; r=$H/work/runs/gbthv1_$id; sx bash "$RN" --run "$id" "$PCX"
  ck r45 '[ $rc = 2 ] && grep -q "검사 거부 — ⛔ nvidia-smi 계산 프로세스 조회 출력을 못 읽었다" "$r/STOPPED.txt" && grep -q "^RC=2 .* PREFLIGHT_RC=- DRIVER_RC=-$" "$r/done.txt" && [ ! -e "$r/driver.pid" ] &&
    ! grep -q -- "--device cuda" "$M/drv_args" 2>/dev/null'; reset; rm -rf "$H/work/runs"
  busy_a 2; rdx err a 2 0; id=20261216_000061; r=$H/work/runs/gbthv1_$id; sx bash "$RN" --run "$id" "$PCX"
  ck r45b '[ $rc = 2 ] && grep -q "GPU 문턱 — 시작 직전" "$r/STOPPED.txt" && grep -q "^RC=2 .* PREFLIGHT_RC=0 DRIVER_RC=-$" "$r/done.txt" && [ ! -e "$r/driver.pid" ] &&
    [ "$(grep -c -- "--device cuda" "$M/drv_args" 2>/dev/null)" = 0 ] && grep -q "⛔ nvidia-smi 계산 프로세스 조회 출력을 못 읽었다" "$r/gates.txt"'; reset; rm -rf "$H/work/runs"   # Codex read_error
  busy_a 2; rdx drop a 2 0; id=20261216_000062; r=$H/work/runs/gbthv1_$id; sx bash "$RN" --run "$id" "$PCX"
  ck r45c '[ $rc = 2 ] && grep -q "GPU 문턱 — 시작 직전" "$r/STOPPED.txt" && [ ! -e "$r/driver.pid" ] && [ "$(grep -c -- "--device cuda" "$M/drv_args" 2>/dev/null)" = 0 ] &&
    grep -q "넘는 프로세스 1" "$r/gates.txt"'; reset; rm -rf "$H/work/runs"   # Codex drop_a
  RQ; nul_a 2; rdx chk a 2 0; id=20261216_000063; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r45d '[ $rc = 2 ] && grep -q "GPU 문턱 — 시작 직전" "$r/STOPPED.txt" && [ ! -e "$r/driver.pid" ] && [ "$(grep -c -- "--device cuda" "$M/drv_args" 2>/dev/null)" = 0 ] &&
    grep -q "계산 프로세스 조회 실패 (종료 1 · 출력 못 읽음" "$r/gates.txt" && [ "$(grep -c "^  GPU    제한 갈래 ✓ — " "$r/gates.txt")" = 1 ]'; reset; rm -rf "$H/work/runs"   # Codex tr_error
  busy_a 2; id=20261216_000064; r=$H/work/runs/gbthv1_$id; sx bash "$RN" --run "$id" "$PCX"
  ck r45e '[ $rc = 2 ] && grep -q "GPU 문턱 — 시작 직전" "$r/STOPPED.txt" && [ ! -e "$r/driver.pid" ] && grep -q "넘는 프로세스 1" "$r/gates.txt"'; reset; rm -rf "$H/work/runs"   # 대조 (Codex busy_last)
  RQ; nul_a 2; id=20261216_000065; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r45f '[ $rc = 2 ] && grep -q "GPU 문턱 — 시작 직전" "$r/STOPPED.txt" && [ ! -e "$r/driver.pid" ] && grep -q "계산 프로세스 조회 실패 (종료 1 " "$r/gates.txt"'; reset; rm -rf "$H/work/runs"   # 대조 (Codex nul_last)
  RQ; printf '8000\n' > "$M/smem"; printf '0\n0\n0\n0\n0\n31\n' > "$M/util"; rdx err s 6 7; id=20261216_000066; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r45g '[ $rc = 2 ] && grep -q "GPU 문턱 — 시작 직전" "$r/STOPPED.txt" && [ ! -e "$r/driver.pid" ] && [ "$(grep -c -- "--device cuda" "$M/drv_args" 2>/dev/null)" = 0 ] &&
    grep -q "⛔ GPU 표본 출력을 못 읽었다 (표본 3 · 제한 갈래" "$r/gates.txt"'; reset; rm -rf "$H/work/runs"   # 드라이버 직전 셋째 표본 31 → '8000, 3' 까지만
  echo 1 > "$M/busy_only"; rdx err q 1 30; id=20261216_000067; r=$H/work/runs/gbthv1_$id; sx bash "$RN" --run "$id" "$PCX"
  ck r45h '[ $rc = 2 ] && grep -q "검사 거부 — ⛔ nvidia-smi 카드 조회 출력을 못 읽었다" "$r/STOPPED.txt" && [ ! -e "$r/driver.pid" ] && ! grep -q -- "--device cuda" "$M/drv_args" 2>/dev/null'; reset; rm -rf "$H/work/runs"
  echo 2 > "$M/busy_only"; rdx err q 2 30; id=20261216_000068; r=$H/work/runs/gbthv1_$id; sx bash "$RN" --run "$id" "$PCX"
  ck r45i '[ $rc = 2 ] && grep -q "GPU 문턱 — 시작 직전" "$r/STOPPED.txt" && [ ! -e "$r/driver.pid" ] && [ "$(grep -c -- "--device cuda" "$M/drv_args" 2>/dev/null)" = 0 ] &&
    grep -q "⛔ nvidia-smi 카드 조회 출력을 못 읽었다" "$r/gates.txt"'; reset; rm -rf "$H/work/runs"
  # 실행 중 표본 판독 실패 — 멈추지 않고 chain.log 에 '못 읽음' 줄 · CSV 에 안 씀 (카드 메모리 r46 · 사용률 r46b · 계산 프로세스 r46c)
  rdx err m all 5 run; id=20261216_000069; r=$H/work/runs/gbthv1_$id; sx bash "$RN" --run "$id" "$PCX"
  ck r46 '[ $rc = 0 ] && grep -q "^RC=0 " "$r/done.txt" && grep -qE "^\[[0-9-]+ [0-9:]+\] GPU 표본 실패 — 카드 메모리 \(종료 0 · 못 읽음\) \(실행 중 · 멈추지 않는다\)$" "$r/chain.log" && [ ! -s "$r/gpumem.csv" ]'; reset; rm -rf "$H/work/runs"
  RQ; rdx err u all 4 run; id=20261216_000070; r=$H/work/runs/gbthv1_$id; sx bash "$RU" --run "$id" "$PCX"
  ck r46b '[ $rc = 0 ] && grep -qE "^\[[0-9-]+ [0-9:]+\] GPU 표본 실패 — 카드 사용률 \(제한 갈래 · 종료 0 · 못 읽음\) \(실행 중 · 멈추지 않는다\)$" "$r/chain.log" && [ ! -s "$r/gpu_util.csv" ]'; reset; rm -rf "$H/work/runs"
  rdx err a all 0 run; id=20261216_000071; r=$H/work/runs/gbthv1_$id; sx bash "$RN" --run "$id" "$PCX"
  ck r46c '[ $rc = 0 ] && grep -qE "^\[[0-9-]+ [0-9:]+\] GPU 표본 실패 — 계산 프로세스 \(종료 0 · 못 읽음\) \(실행 중 · 멈추지 않는다\)$" "$r/chain.log" && [ ! -s "$r/gpu_ours.csv" ]'; reset; rm -rf "$H/work/runs"
  # ── 무효 런 (카드 ⏩ 개정 5 · 결정 D-2026-12-18-dem-req03-gb-theta-uma-amend5-v1-void-run · 사용자 12-18): '봉인된 폴더' 검사에서 무효 런은 이름 + 봉인 sha256 (일반 파일) 이 VOID_RUNS 와 맞을 때만 뺀다 —
  #   맞음 → 검사 · 실행 지나감 (c68 · r47) · 이름만 같고 봉인 다름 (c68b · r47b) · 무효 + 다른 봉인 폴더 (c68c) · 봉인이 링크 (c68d) · 같은 이름이 목록에 둘 (c68f) 은 멈춤 ·
  #   이 파일 그대로 (진짜 무효 런 이름 gbthv1_20261218_091154) 에 다른 봉인 → 멈춤 '무효 목록의 이름' (c68e — 진짜 목록이 걸렸다) · 봉인 이름이 깨진 링크인 폴더도 센다 (c68g)
  vd=$H/work/runs/gbthv1_20000101_000002; mkdir -p "$vd/out"; printf '{"void": "test seal"}\n' > "$vd/out/v1_uma_energies.json"; echo "RC=0 WALL_S=46 START=x END=y PREFLIGHT_RC=0 DRIVER_RC=0" > "$vd/done.txt"
  vs=$("$sha_real" < "$vd/out/v1_uma_energies.json" | cut -c1-64); RV=$RT/tools/wad/run_gb_theta_uma_kgy_void.sh
  sed "s/^VOID_RUNS='[^']*'/VOID_RUNS='gbthv1_20000101_000002 $vs'/" "$RN" > "$RV"
  sx bash "$RV" --check
  ck c68 '[ $rc = 0 ] && grep -qF "  무효   ~/work/runs/gbthv1_20000101_000002 — 봉인 = 기록한 무효 봉인 ${vs:0:16}… (카드 개정 5" "$T/out" && grep -q "봉인된 폴더 (무효 런 1 빼고)" "$T/out" && grep -q "검사 다 통과" "$T/out"'; reset
  id=20261216_000072; r=$H/work/runs/gbthv1_$id; sx bash "$RV" --run "$id" "$PCX"
  ck r47 '[ $rc = 0 ] && grep -q "^RC=0 " "$r/done.txt" && grep -qF "  무효   ~/work/runs/gbthv1_20000101_000002 — 봉인 = 기록한 무효 봉인" "$r/gates.txt" && [ "$("$sha_real" < "$vd/out/v1_uma_energies.json" | cut -c1-64)" = "$vs" ]'
  rm -rf "$r"; printf '{"void": "other seal"}\n' > "$vd/out/v1_uma_energies.json"; sx bash "$RV" --check
  ck c68b '[ $rc = 1 ] && grep -qF "⛔ 봉인된 gbthv1 폴더가 이미 있다 (~/work/runs/gbthv1_20000101_000002 — 무효 목록의 이름인데 봉인이 기록한 무효 봉인이 아니다" "$T/out" && [ ! -s "$M/bind_calls" ]'; reset
  id=20261216_000073; r=$H/work/runs/gbthv1_$id; sx bash "$RV" --run "$id" "$PCX"
  ck r47b '[ $rc = 2 ] && grep -q "검사 거부 — ⛔ 봉인된 gbthv1 폴더가 이미 있다 (~/work/runs/gbthv1_20000101_000002 — 무효 목록의 이름인데" "$r/STOPPED.txt" && [ ! -e "$r/driver.pid" ]'; rm -rf "$r"
  printf '{"void": "test seal"}\n' > "$vd/out/v1_uma_energies.json"; mkdir -p "$H/work/runs/gbthv1_20000101_000003/out"; echo '{}' > "$H/work/runs/gbthv1_20000101_000003/out/v1_uma_energies.json"
  echo "RC=0 " > "$H/work/runs/gbthv1_20000101_000003/done.txt"; sx bash "$RV" --check
  ck c68c '[ $rc = 1 ] && grep -qF "⛔ 봉인된 gbthv1 폴더가 이미 있다 (~/work/runs/gbthv1_20000101_000003) — 다시 내지 않는다" "$T/out"'; reset; rm -rf "$H/work/runs/gbthv1_20000101_000003"
  mv "$vd/out/v1_uma_energies.json" "$T/void_seal.json"; ln -s "$T/void_seal.json" "$vd/out/v1_uma_energies.json"; sx bash "$RV" --check
  ck c68d '[ $rc = 1 ] && grep -qF "(~/work/runs/gbthv1_20000101_000002 — 무효 목록의 이름인데" "$T/out"'; reset; rm "$vd/out/v1_uma_energies.json"; mv "$T/void_seal.json" "$vd/out/v1_uma_energies.json"
  sed "s/^VOID_RUNS='[^']*'/VOID_RUNS='gbthv1_20000101_000002 $vs\ngbthv1_20000101_000002 $vs'/" "$RN" > "$RT/tools/wad/run_gb_theta_uma_kgy_void2.sh"; sx bash "$RT/tools/wad/run_gb_theta_uma_kgy_void2.sh" --check
  ck c68f '[ $rc = 1 ] && grep -qF "⛔ 봉인된 gbthv1 폴더가 이미 있다 (~/work/runs/gbthv1_20000101_000002) — " "$T/out"'; reset
  rm -rf "$H/work/runs"; vd=$H/work/runs/gbthv1_20261218_091154; mkdir -p "$vd/out"; printf '{"not": "the recorded seal"}\n' > "$vd/out/v1_uma_energies.json"; echo "RC=0 " > "$vd/done.txt"; sx bash "$RN" --check
  ck c68e '[ $rc = 1 ] && grep -qF "⛔ 봉인된 gbthv1 폴더가 이미 있다 (~/work/runs/gbthv1_20261218_091154 — 무효 목록의 이름인데" "$T/out"'; reset; rm -rf "$H/work/runs"
  vd=$H/work/runs/gbthv1_20000101_000004; mkdir -p "$vd/out"; ln -s "$T/nowhere.json" "$vd/out/v1_uma_energies.json"; echo "RC=2 " > "$vd/done.txt"; sx bash "$RN" --check
  ck c68g '[ $rc = 1 ] && grep -qF "⛔ 봉인된 gbthv1 폴더가 이미 있다 (~/work/runs/gbthv1_20000101_000004) — " "$T/out"'; reset; rm -rf "$H/work/runs"   # 봉인 이름이 깨진 링크 — 옛 ls -d 처럼 센다
  echo "selftest ${ok}/$((ok+bad))"; [ "$bad" = 0 ]
}

case ${1:-} in
  --check) check;;
  --run) [ $# = 3 ] || { say "⛔ --run <ID> <코드 핀 목록 sha256 (블록 ⑤ 가 넘긴다)>"; exit 2; }; run "$2" "$3";;
  --selftest) selftest;;
  *) sed -n '2,10p' "$SELF"; exit 2;;
esac
