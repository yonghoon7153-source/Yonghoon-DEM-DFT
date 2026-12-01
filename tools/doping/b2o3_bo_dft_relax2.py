#!/usr/bin/env python3
"""b2o3 B·O 배치 카드 — 9 단계 2 번 후보 이완 (개정 6) 입력 만들기 · 검사 · 대조 잡 · 판독.

카드 db/properties/b2o3_bo_placement_estimand_2026_11_09.json — 개정_6_9단계_2번후보_이완_2026_11_23
(결정 D-2026-11-23-b2o3-bo-placement-amend6-relax2 · active · 사용자 비준 11-23 · 결과 전에 썼다 — 2 번 후보 이완 결과 0 건):
가족마다 9 단계 단일점 2 번 후보 (가족 대표가 아닌 쪽) 를 판 고정 도구 b2o3_bo_dft.py v6 (0c3b7f51) 의 _expected_relax 로 같은 기준 셀 ·
같은 설정에서 고정셀 이온 이완 (잡 rx_FP_cfg0019 → rx_FB_cfg0015 → rx_Ffree_cfg0017) · 가족 값 = 대표 · 2 번 두 이완 에너지 중 낮은 것 ·
압력 어림 2³ (B 가족별 21.7 / 32.5 GPa · 가족 안 두 후보는 같은 B) · 판독 규칙 (a)–(d) (카드 원문을 이 판에 박은 digest 로 묶는다).

왜 새 파일인가: 9 단계 도구는 판 고정 (sha256 0c3b7f51 · 카드 개정 5 · 원장 · gabia 블록이 지문을 본다) — 개정 6 이 '얇은 새 도구가 판 고정
모듈을 불러 쓴다' 고 정했다 (b2o3_bo_dft_es.py 와 같은 꼴 · import 때 sha256 대조 · 판 고정 판독기 872d91f7 의 eos_robust · eos_correction ·
end_motif 를 그대로 쓴다).

  prepare  9 단계 사슬 4 파일 (relax_verdict · kprobe_verdict · sp_verdict · dft_plan) 을 **이 판에 박은 sha256** 으로 결속 · 고리 · 만든 도구 →
           결정 active → 유사포텐셜이 9 단계 계획 기록 그대로 (sha256 · md5 · z_valence) → 대조 잡 (control 과 같다) → 가족마다 대표가 아닌
           단일점 후보 = 카드 대상 셋 (잡 · 이름 · 순위 · i = 2) → 판 고정 _expected_relax 로 입력 셋 (기준 셀 기록 = 9 단계 탐침 판정 ·
           셀 줄 = 9 단계 이완 입력과 같은 바이트) → 슬롯 <q1_FP|q2_FB|q3_Ffree>/relax/<잡>/scf.in (실행기를 슬롯마다 불러 카드 순서
           F_P → F_B → F_free 를 지킨다) + relax2_plan.json (맨 끝 · 판 고정 _commit)
  check    계획 다시 결속 (도구 셋 sha256 · 계약 · 카드 digest · 결정 · 사슬 · PP · host · 입력을 다시 만들어 계획 · 디스크와 바이트 대조 ·
           대조 잡) · --job 이면 그 잡 출력 상태: 종료코드 0 완료 (판 고정 이완 출력 검사 통과) · 3 대기 (scf.out 없음) · 4 문제
           (문제 문장의 숫자는 가려서 찍는다) · --decision 은 더 볼 결정 (드라이버가 12 단계 전에 개정 7 을 본다)
  control  대조 잡 — 같은 판독 경로 (판 고정 read_stage_outputs → 출력에서 (E, P, V) · 최종 구조 · 배위 기록 → 2³ 조합) 로 9 단계 대표 이완
           판정 (relax_verdict.json) 을 다시 내서 저장된 판정과 키마다 같은지 본다 (stage10 · 도구 경로만 빼고 전부 · 2³ 조합은 판 고정
           eos_robust 와 이 도구의 robust2 둘 다) · 값은 찍지 않는다
  read     계획 다시 결속 → 대조 잡 → 2 번 후보 이완 출력 3 (판 고정 검사 · 누락이면 멈춤) → 가족 값 = 두 후보 중 낮은 것 (조합마다 다시) →
           (a)–(d) → relaxed/<잡>.xyz · relax2_verdict.json (맨 끝) · 화면에는 판정 글자 · 최저 가족 · 깃발 · 파일 지문만 (에너지 · 압력 ·
           차는 파일에만)

판독 규칙 (카드 · 결과 전): 후보마다 ΔE_V ≈ −P²V/(2B) (판 고정 eos_correction) · B 를 가족별로 21.7 · 32.5 중 하나로 독립인 2³ 조합 ·
조합마다 가족 값 = 보정 뒤 두 후보 중 낮은 것 → 순서 · 승자–차저 · 0.10 판정. 결론 = 모든 후보 |P| ≤ 2 GPa 이고 모든 조합에서 (보정 전과)
순서 · 0.10 판정이 같을 때만 (9 단계 eos_robust 와 같은 꼴) → (a) F_B 최저 · 차 ≥ 0.10 · (b) F_B 최저 · 차 < 0.10 · (c) 다른 가족 최저 ·
결론이 안 서면 (d) 판정 보류 (그 셀 EOS 는 새 결정). 가족 안 두 후보 차 (이완 뒤) 는 기록만 (판정에 안 쓴다).

⛔ 이 도구가 못 하는 것
  · pw.x 를 돌리지 않는다 — 실행기 tools/doping/run_force_check_scf.sh (e2d6f728 · GPU_EXCLUSIVE=1 MIN_FREE_MIB=45000) 를 슬롯마다
    (드라이버 tools/doping/run_b2o3_relax2_es_chain.sh) · GPU · 비용 · 순서는 드라이버 몫이다.
  · 9 단계 판정 사슬을 8 단계까지 다시 내지 않는다 — 사슬 4 파일은 sha256 고정으로만 묶고, 대조 잡은 이완 판독 경로 (출력 3 → 판정) 까지다.
    relax_verdict 의 stage10 (10 단계 고르기 · 8 단계 기록이 필요) 은 다시 내지 않는다 (파일 sha256 고정으로만).
  · EOS 를 하지 않는다 — (d) 면 판정 보류로 끝난다 (그 셀 EOS 는 새 결정 · 카드).
  · '가족 전체 DFT 최저' · 'DFT 바닥상태 배치' · '자유 셀에서 가장 안정' 이 아니다 — 가족마다 후보 둘 · 고정 기준 셀 · 이 수렴 설정 조건부
    (카드 금지 서술 · 판정 파일에 같이 적는다). 0.10 은 판정 여유이지 정확도가 아니다.
  · 9 단계 대표 이완 판정 (relax_verdict.json) · 10 단계 · 11a · 11b · 12 를 바꾸지 않는다 — (b) (c) 의 조건부 서술 문장을 기록할 뿐이다.
  · 위조 방지 장치가 아니다 — 판 고정 출력 검사의 범위 (형식 · 블록 문법 · 결속) 그대로다 (b2o3_bo_dft.py ⛔ 절과 같다).
  · 출력 꼴은 QE 7.4.1 고정셀 relax (BFGS · tprnfor · tstress) 실측 꼴 — 판 고정 검사가 다른 꼴은 거부한다.

쓰는 법 (gabia — 9 단계 폴더 C=/data/work/runs/b2o3_bo_2026_11_09/s9_v6 · 이 worktree W)
  python3 b2o3_bo_dft_relax2.py --selftest
  python3 b2o3_bo_dft_relax2.py control --stage9 $C
  python3 b2o3_bo_dft_relax2.py prepare --stage9 $C --host $W/db/structures/modelc_V0_k663.xyz --out_dir <새 폴더>
  python3 b2o3_bo_dft_relax2.py check --plan <폴더>/relax2_plan.json [--job rx_FP_cfg0019] [--decision <ID>]
  GPU_EXCLUSIVE=1 MIN_FREE_MIB=45000 bash $W/tools/doping/run_force_check_scf.sh <폴더>/q1_FP/relax   (q2_FB · q3_Ffree 차례로)
  python3 b2o3_bo_dft_relax2.py read --plan <폴더>/relax2_plan.json
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import itertools
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

SELF = Path(__file__).resolve()
HERE = SELF.parent
REPO = HERE.parent.parent
PINNED_DFT = HERE / "b2o3_bo_dft.py"
PINNED_DFT_SHA256 = "0c3b7f51dbebff7ab9b818e165f0a4cf36a627a93efc878d2db04ff69b08cd0b"   # 카드 개정 5 v6 · 판 고정 (고치지 않는다)
READOUT = HERE / "b2o3_bo_readout.py"                                                      # 판 고정 872d91f7 (D.check_rd 가 본다)
CARD = REPO / "db" / "properties" / "b2o3_bo_placement_estimand_2026_11_09.json"
CARD_KEY = "개정_6_9단계_2번후보_이완_2026_11_23"
CARD_DIGEST = "07b532a3d35765fbe5a6fc9d236ead6b77afe99f0370ef0be41d027e2caa1858"          # sha256(json.dumps(카드[CARD_KEY], sort_keys, 압축))
DECISIONS = REPO / "db" / "governance" / "decisions.json"
DEC_AM6 = "D-2026-11-23-b2o3-bo-placement-amend6-relax2"
#: 9 단계 판정 사슬 (gabia s9_v6 · 저장소 회수본 db/raw/b2o3_bo_stage9_dft_2026_11_20/SHA256SUMS · 11-22 회수 대조 34/34) — 비준 때 본 판
STAGE9_SHA256 = {
    "relax_verdict.json": "ede4ba0881123626fbddd6dc0c130b2b2a6140726bf13664c9ae67f9f873c4d4",
    "kprobe_verdict.json": "fad487830bbc210a21d7fb1fa7e9dc7df5984e33b30a8c0d0151948187f7f1ba",
    "sp_verdict.json": "77e382268d4876cc5b2002fa6fd7bf26aa626edfbea518513bc8b28e30c60d98",
    "dft_plan.json": "5224375fb9e9d8dc0716bdd2e3ad5ea0c42b59e0b0650356c33e495afce89ee1",
}
KIND_PLAN = "b2o3_bo_relax2_plan/v1"
KIND_VERDICT = "b2o3_bo_relax2_verdict/v1"
ORDER = ["F_P", "F_B", "F_free"]                                  # 카드: 판정에 가장 중요한 쪽 먼저 · F_free 는 마지막
SLOT = {"F_P": "q1_FP", "F_B": "q2_FB", "F_free": "q3_Ffree"}
#: 카드 대상 (sp_verdict.json rows i = 2) — 잡 이름은 판 고정 _expected_relax 가 순위에서 만든다
TARGETS = {
    "F_B": {"sp_job": "sp_FB_2_cfg0015", "name": "cfg0015_E-2254.436_O-bo4", "rank": 15, "job": "rx_FB_cfg0015"},
    "F_P": {"sp_job": "sp_FP_2_cfg0019", "name": "cfg0019_E-2254.209_O-distributed", "rank": 19, "job": "rx_FP_cfg0019"},
    "F_free": {"sp_job": "sp_Ffree_2_cfg0017", "name": "cfg0017_E-2254.242_O-free_s", "rank": 17, "job": "rx_Ffree_cfg0017"},
}
#: 9 단계 read_relax 가 판정에 쓴 글자 (판 고정 b2o3_bo_dft.py 1478–1485 행 그대로 — 대조 잡이 이 글자까지 같아야 한다)
SCOPE9 = ("사전 규칙으로 고른 가족 대표 구조를 공통 기준 셀 (host 모양 · V₀) 에서 이온 이완한 에너지 비교 — "
          "이 수렴 설정 (forc 1e-3 Ry/Bohr · etot 1e-5 Ry · nstep 200) 조건부 · 가족 전체 DFT 최저 · 자유 셀 바닥상태 아님 · "
          "0.10 eV 는 판정 여유 (인증된 정확도 아님)")
REL_BASE9 = "rows · relaxed · 대상의 rel 은 계획 폴더 기준 · prev 는 이 판정 폴더 기준"
_RX_NUM = re.compile(r"[-+]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[EeDd][-+]?[0-9]+)?")


def _sha_file(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _load_module(path, name, want_sha=None):
    p = Path(path).resolve()
    if not p.is_file():
        raise SystemExit(f"⛔ {p} 가 없다")
    sha = _sha_file(p)
    if want_sha and sha != want_sha:
        raise SystemExit(f"⛔ {p.name} sha256 {sha[:12]}… 이 판 고정 값 {want_sha[:12]}… 이 아니다 — 판 고정 도구만 불러 쓴다")
    spec = importlib.util.spec_from_file_location(name, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.__r2_path__, mod.__r2_sha256__ = str(p), sha
    return mod


D = _load_module(PINNED_DFT, "b2o3_bo_dft_pinned_for_relax2", PINNED_DFT_SHA256)   # 9 단계 판 고정 (고치지 않는다)
FAM, TAG = D.FAM, D.TAG
V0 = D.DFT["ref_cell"]["V0_A3"]


def load_rd(path=None):
    """판 고정 판독기 (872d91f7) — eos_robust · eos_correction · end_motif · CONTRACT (D.check_rd 가 sha256 · 계약을 본다)."""
    RD = D.load_rd(path or READOUT)
    D.check_rd(RD)
    return RD


def _norm(o):
    return json.loads(json.dumps(o, ensure_ascii=False, default=D._jdefault))


def _digest(o) -> str:
    return hashlib.sha256(json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def mask(s) -> str:
    """문제 문장의 숫자를 가린다 (출력 검사 문구에 에너지 · 압력 · 힘 값이 섞일 수 있다 — 드라이버 · 감시 화면에 값을 안 띄운다)."""
    return _RX_NUM.sub("…", str(s))


def _tools(RD) -> dict:
    return {"relax2_tool": {"path": str(SELF), "sha256": _sha_file(SELF)},
            "pinned_dft_tool": {"path": D.__r2_path__, "sha256": D.__r2_sha256__},
            "readout_tool": {"path": RD.__dft_path__, "sha256": RD.__dft_sha256__}}


def _same_tools(d, RD, what):
    t, now = d.get("tools") or {}, _tools(RD)
    for k in now:
        if (t.get(k) or {}).get("sha256") != now[k]["sha256"]:
            raise SystemExit(f"⛔ {k} sha256 이 {what} 를 만든 판과 다르다 — 같은 판으로만 잇는다")


def decisions_ok(ids, path=None):
    """결정 원장에서 ids 가 모두 decision_state active 여야 한다 (proposed · superseded · 없음 → 멈춘다)."""
    p = Path(path) if path else DECISIONS
    if not p.is_file():
        raise SystemExit(f"⛔ 결정 원장 {p} 가 없다 — 결정 상태를 모른다 · 시작하지 않는다")
    rows = {e.get("id"): e for e in (json.loads(p.read_bytes().decode("utf-8")).get("decisions") or []) if isinstance(e, dict)}
    bad = [i for i in ids if (rows.get(i) or {}).get("decision_state") != "active"]
    if bad:
        raise SystemExit(f"⛔ 결정 {bad} 이 원장에서 active 가 아니다 — 시작하지 않는다")


def contract(expect=None, card=None) -> dict:
    """계약 — 카드 개정 6 원문 (digest 로 결속) + 9 단계 사슬 지문 + 판 고정 판정 수치."""
    cp = Path(card) if card else CARD
    c = json.loads(cp.read_bytes().decode("utf-8"))
    am = c.get(CARD_KEY)
    if not isinstance(am, dict) or _digest(am) != CARD_DIGEST:
        raise SystemExit(f"⛔ 카드 {CARD_KEY} 내용이 이 판이 결속한 원문 (digest {CARD_DIGEST[:12]}…) 과 다르다 — 판독 규칙이 바뀌었으면 새 개정")
    return {"stage": "9_relax2 (카드 개정 6 · 9 단계 단일점 2 번 후보 고정셀 이온 이완)",
            "card": f"{cp.relative_to(REPO) if cp.is_relative_to(REPO) else cp}#{CARD_KEY}", "card_digest": CARD_DIGEST,
            "decision": DEC_AM6, "order": ORDER, "slots": SLOT, "targets": TARGETS,
            "stage9_sha256": dict(STAGE9_SHA256 if expect is None else expect),
            "family_value": "가족 값 = 그 가족 두 후보 (대표 · 2 번) 이완 에너지 중 낮은 것 — B 조합마다 다시 고른다 (가족 안 두 후보는 같은 B)",
            "margin_eV": D.DFT["margin_dft_eV"], "B_range_GPa": D.DFT["B_range_GPa"], "P_max_GPa": D.DFT["P_max_GPa"],
            "unit": "eV/B₂O₃ (셀에 B₂O₃ 하나 · 9 단계와 같다) · 총에너지 절대값은 판정 · 서술에 안 쓴다",
            "reading_rule": am["판독_규칙 (결과 전)"], "cases": am["결과별"], "prohibited": am["금지_서술"], "record_rule": am["기록"],
            "runner": "tools/doping/run_force_check_scf.sh (e2d6f728) · GPU_EXCLUSIVE=1 MIN_FREE_MIB=45000 · 슬롯마다 한 번 (q1_FP → q2_FB → q3_Ffree)"}


# ───────────────────────── 9 단계 사슬 · 대상 ─────────────────────────
def bind_stage9(stage9_dir, expect=None) -> dict:
    """9 단계 사슬 4 파일을 박은 sha256 으로 결속 · 고리 (prev · sp_verdict · plan) · 만든 도구 · 탐침 발동 안 함 · EOS 생략 판정."""
    expect = STAGE9_SHA256 if expect is None else expect
    s9 = Path(stage9_dir).resolve()
    if sorted(expect) != sorted(STAGE9_SHA256):
        raise SystemExit(f"⛔ 사슬 지문 목록 {sorted(expect)} ≠ {sorted(STAGE9_SHA256)}")
    files = {}
    for name, sha in expect.items():
        p = s9 / name
        if not p.is_file():
            raise SystemExit(f"⛔ 9 단계 {name} 가 없다 ({p})")
        got = _sha_file(p)
        if got != sha:
            raise SystemExit(f"⛔ 9 단계 {name} sha256 {got[:12]}… ≠ 이 판에 박은 {sha[:12]}… — 비준 때 본 판정 사슬이 아니다")
        files[name] = p
    rv = D._load(files["relax_verdict.json"], D.KIND_RX)
    kv = D._load(files["kprobe_verdict.json"], D.KIND_KP)
    sv = D._load(files["sp_verdict.json"], D.KIND_SP)
    plan = D._load(files["dft_plan.json"], D.KIND_PLAN)
    if D._bound(rv.get("prev"), s9, "탐침 판정 (relax_verdict.prev)") != files["kprobe_verdict.json"]:
        raise SystemExit("⛔ relax_verdict.prev 가 이 폴더의 kprobe_verdict.json 이 아니다")
    if D._bound(kv.get("sp_verdict"), s9, "단일점 판정 (kprobe_verdict.sp_verdict)") != files["sp_verdict.json"]:
        raise SystemExit("⛔ kprobe_verdict.sp_verdict 가 이 폴더의 sp_verdict.json 이 아니다")
    if D._bound(sv.get("plan"), s9, "9 단계 계획 (sp_verdict.plan)") != files["dft_plan.json"]:
        raise SystemExit("⛔ sp_verdict.plan 이 이 폴더의 dft_plan.json 이 아니다")
    for nm, v in (("relax_verdict", rv), ("kprobe_verdict", kv), ("sp_verdict", sv), ("dft_plan", plan)):
        t = v.get("tools") or {}
        if (t.get("dft_tool") or {}).get("sha256") != PINNED_DFT_SHA256 or (t.get("readout_tool") or {}).get("sha256") != D.PINNED_RD_SHA256:
            raise SystemExit(f"⛔ {nm} 를 만든 도구 · 판독기가 판 고정 (0c3b7f51 · 872d91f7) 이 아니다")
    if kv.get("triggered") is not False:
        raise SystemExit("⛔ k 탐침이 발동한 판 (또는 기록 없음) — 3×2×1 이완 판의 2 번 후보가 아니다")
    if plan.get("k_main") != D.DFT["k_main"] or _norm(plan.get("contract")) != _norm(D.DFT):
        raise SystemExit("⛔ 9 단계 계획의 k_main · 계약이 판 고정 도구의 값과 다르다")
    if (rv.get("eos") or {}).get("skip_eos") is not True:
        raise SystemExit("⛔ 9 단계 대표 이완이 EOS 생략 판정이 아니다 — 2 번 후보 비교의 기준이 없다")
    return {"dir": s9, "files": files, "rv": rv, "kv": kv, "sv": sv, "plan": plan}


def second_candidates(ch) -> dict:
    """가족마다 대표가 아닌 단일점 후보 (= 카드 대상 · i = 2) → {가족: 9 단계 계획의 jobs_sp 항목}."""
    plan, sv, kv = ch["plan"], ch["sv"], ch["kv"]
    reps = sv.get("representatives") or {}
    out = {}
    for F in FAM:
        js = [j for j in plan.get("jobs_sp") or [] if j.get("family") == F]
        rows = [r for r in sv.get("rows") or [] if r.get("family") == F]
        if len(js) != 2 or len(rows) != 2:
            raise SystemExit(f"⛔ {F}: 9 단계 단일점이 가족마다 둘이 아니다 (계획 {len(js)} · 판정 {len(rows)})")
        rep = reps.get(F)
        other = [j for j in js if j.get("job") != rep]
        if rep not in [j.get("job") for j in js] or len(other) != 1:
            raise SystemExit(f"⛔ {F}: 단일점 대표 {rep} 가 가족 단일점 둘 중 하나가 아니다")
        o, t = other[0], TARGETS[F]
        row = next((r for r in rows if r.get("job") == o.get("job")), None)
        if ((o.get("job"), o.get("name"), int(o.get("rank", -1)), o.get("i")) != (t["sp_job"], t["name"], t["rank"], 2)
                or row is None or row.get("i") != 2 or row.get("name") != t["name"]):
            raise SystemExit(f"⛔ {F}: 대표가 아닌 단일점 후보 {o.get('job')} 이 카드 대상 {t['sp_job']} (i = 2) 와 다르다")
        jr = [j for j in kv.get("jobs_relax") or [] if j.get("family") == F]
        if len(jr) != 1 or jr[0].get("parent_sp_job") != rep:
            raise SystemExit(f"⛔ {F}: 9 단계 대표 이완의 부모가 단일점 대표 {rep} 가 아니다")
        out[F] = o
    return out


def _cell_lines(text) -> list:
    L = text.split("\n")
    i = next(n for n, ln in enumerate(L) if ln.strip().startswith("CELL_PARAMETERS"))
    return L[i:i + 4]


def expected_inputs(ch, host):
    """판 고정 _expected_relax 로 2 번 후보 이완 입력 셋 → (잡 목록, 텍스트, 기준 셀 기록) — 기준 셀 · 셀 줄이 9 단계 이완과 같아야 한다."""
    reps2 = second_candidates(ch)
    jobs, texts, cell_rec = D._expected_relax(ch["plan"], ch["dir"], reps2, host)
    if _norm(cell_rec) != _norm(ch["kv"].get("reference_cell")):
        raise SystemExit("⛔ 기준 셀 기록이 9 단계 탐침 판정의 reference_cell 과 다르다 (host · 스케일)")
    cells = set()
    for j in ch["kv"]["jobs_relax"]:
        _, fin, _ = D._job_dirs(ch["dir"], "relax", j["job"])
        if not fin.is_file() or _sha_file(fin) != j.get("input_sha256"):
            raise SystemExit(f"⛔ 9 단계 이완 입력 {j['job']}/scf.in 이 탐침 판정 기록과 다르다 (sha256)")
        cells.add(tuple(_cell_lines(fin.read_bytes().decode("utf-8"))))
    if len(cells) != 1:
        raise SystemExit("⛔ 9 단계 이완 입력 셋의 셀 줄이 서로 다르다")
    for j in jobs:
        if tuple(_cell_lines(texts[j["job"]])) not in cells:
            raise SystemExit(f"⛔ {j['job']}: 셀 줄이 9 단계 이완 입력과 바이트까지 같지 않다")
    return jobs, texts, cell_rec


# ───────────────────────── 판독 경로 (9 단계 · 2 번 후보 공통) ─────────────────────────
def read_relax_jobs(plan_dir, jobs, pp, RD, entry_base) -> list:
    """이완 잡 → [{가족 · 잡 · 행 · (E, P, V) · 최종 구조 · xyz 텍스트 · 배위 기록}] — 판 고정 read_stage_outputs (입력 sha256 · 출력 검사 ·
    누락이면 멈춤) 뒤 판 고정 read_relax 와 같은 식으로 읽는다 (E = '!' Ry × RY_EV · P = kbar/10 · V = 출력 부피 · 행 칸 · 출력 기록)."""
    from ase import Atoms
    outs = D.read_stage_outputs(plan_dir, jobs, stage="relax", pp=pp, V0=V0)
    recs = []
    for j in jobs:
        o = outs[j["job"]]
        inp = D.parse_pw_in(Path(plan_dir) / "relax" / j["job"] / "scf.in")
        fin = o["final"]
        if fin["units"] != "crystal":
            raise SystemExit(f"⛔ {j['job']}: 최종 좌표 단위 {fin['units']} ≠ crystal")
        a = Atoms(fin["symbols"], scaled_positions=np.array(fin["xyz"]), cell=inp["cell"], pbc=True)
        if D._geom_bad(a):
            raise SystemExit(f"⛔ {j['job']}: 최종 좌표를 셀로 바꾼 구조가 유한 · 정칙이 아니다")
        E, P, V = o["E_Ry"] * D.RY_EV, o["P_kbar"] / 10.0, o["volume_A3"]
        row = {"job": j["job"], "family": j["family"], "name": j["name"], "E_eV": E, "P_GPa": P, "V_A3": V,
               "bfgs": o["bfgs"], "final_force_max_comp_RyBohr": o["final_forces_max_comp_RyBohr"],
               "output": D._entry(o["path"], entry_base), "wall": o["wall"]}
        recs.append({"family": j["family"], "job": j["job"], "row": row, "epv": (E, P, V), "atoms": a,
                     "xyz": D._xyz_text(a), "record": D.coord_record(RD, a)})
    return recs


def robust2(cands, RD):
    """cands = {가족: [(E, P, V), …] (후보 1 또는 2)} → (core, detail). core 는 판 고정 eos_robust 와 같은 꼴 · 같은 식 — 가족 값 = 후보 중
    낮은 것 (보정 전 · B 조합마다 다시 · 가족 안 후보는 같은 B) · 후보 하나면 eos_robust 와 값까지 같다 (대조 잡이 본다)."""
    C = RD.CONTRACT
    margin, B_range, P_max = C["margin_dft_eV"], C["B_range_GPa"], C["eos_P_max_GPa"]
    if set(cands) != set(FAM):
        raise SystemExit(f"⛔ 후보 가족 {sorted(cands)} ≠ {FAM}")
    c2 = {}
    for F in FAM:
        lst = cands[F]
        if not isinstance(lst, (list, tuple)) or not 1 <= len(lst) <= 2:
            raise SystemExit(f"⛔ {F}: 후보가 하나 또는 둘이 아니다")
        vals = []
        for t in lst:
            try:
                E_, P_, V_ = (float(x) for x in t)
            except (TypeError, ValueError):
                raise SystemExit(f"⛔ {F}: (E, P, V) 세 수가 아니다")
            if not all(math.isfinite(x) for x in (E_, P_, V_)):
                raise SystemExit(f"⛔ {F}: E · P · V 가 유한하지 않다")
            if V_ <= 0:
                raise SystemExit(f"⛔ {F}: 부피 ≤ 0")
            vals.append((E_, P_, V_))
        c2[F] = vals
    if not all(math.isfinite(float(B)) and float(B) > 0 for B in B_range) or not math.isfinite(float(margin)):
        raise SystemExit("⛔ 판정 설정 (B 범위 · 여유) 가 유한 · 양수가 아니다")
    names = sorted(c2)

    def pick(F, B):
        v = [E_ for (E_, P_, V_) in c2[F]] if B is None else [E_ + RD.eos_correction(P_, V_, B) for (E_, P_, V_) in c2[F]]
        i = min(range(len(v)), key=lambda k: (v[k], k))
        return v[i], i

    def verdict(Ec):
        order = sorted(names, key=lambda F: (Ec[F], F))
        gap = Ec[order[1]] - Ec[order[0]]
        return order, gap, (order[0], gap >= margin - 1e-12)

    base = {F: pick(F, None) for F in names}
    b_order, b_gap, b_dec = verdict({F: base[F][0] for F in names})
    corners, picks = [], []
    for Bs in itertools.product(B_range, repeat=len(names)):
        m = {F: pick(F, B) for F, B in zip(names, Bs)}
        order, gap, dec = verdict({F: m[F][0] for F in names})
        corners.append({"B": dict(zip(names, Bs)), "order": order, "gap": gap,
                        "same_as_baseline": order == b_order and dec == b_dec})
        picks.append({F: m[F][1] for F in names})
    common = []
    for B in B_range:
        order, gap, dec = verdict({F: pick(F, B)[0] for F in names})
        common.append(order == b_order and dec == b_dec)
    p_ok = all(abs(P_) <= P_max for F in names for (_, P_, _) in c2[F])
    rob = all(c["same_as_baseline"] for c in corners)
    core = {"baseline_order": b_order, "baseline_gap": b_gap,
            "baseline_decision": {"lowest": b_dec[0], "gap_ge_margin": b_dec[1], "margin": margin},
            "robust_independent_B": rob, "robust_common_B": all(common), "pressure_ok": p_ok, "skip_eos": p_ok and rob,
            "corners": corners}
    return core, {"baseline_pick": {F: base[F][1] for F in names}, "corner_picks": picks}


def decide(core) -> str:
    """(a)–(d) — 결론 (|P| ≤ 2 · 모든 조합 같은 순서 · 판정) 이 안 서면 d · 서면 최저 가족과 0.10 판정으로 a · b · c."""
    if not core["pressure_ok"] or not core["robust_independent_B"]:
        return "d"
    d = core["baseline_decision"]
    if d["lowest"] == "F_B":
        return "a" if d["gap_ge_margin"] else "b"
    return "c"


def reproduce_stage9(ch, RD) -> dict:
    """대조 잡 — 같은 판독 경로로 9 단계 대표 이완 판정을 다시 내서 저장된 relax_verdict.json 과 키마다 대조 (값은 안 찍는다)."""
    s9, rv, kv, plan = ch["dir"], ch["rv"], ch["kv"], ch["plan"]
    jobs = kv.get("jobs_relax") or []
    if sorted(j.get("family") for j in jobs) != sorted(FAM):
        raise SystemExit("⛔ 9 단계 이완 잡이 가족마다 하나가 아니다")
    recs = read_relax_jobs(s9, jobs, plan["pseudo"]["files"], RD, entry_base=s9)
    fam = {r["family"]: r["epv"] for r in recs}
    eos = RD.eos_robust(fam)
    core, _ = robust2({F: [fam[F]] for F in FAM}, RD)
    if _norm(core) != _norm(eos):
        raise SystemExit("⛔ 대조 잡 — 이 도구의 2³ 조합 (robust2) 이 판 고정 eos_robust 와 다르다")
    if not eos["skip_eos"]:
        raise SystemExit("⛔ 대조 잡 — 다시 낸 9 단계 판정이 EOS 생략이 아니다")
    gaps = [c["gap"] for c in eos["corners"]]
    jmap = {j["job"]: j for j in jobs}
    relaxed = {}
    for r in recs:
        j = jmap[r["job"]]
        relaxed[r["family"]] = {"job": r["job"], "file": {"rel": D._rel(s9 / "relaxed" / f"{r['job']}.xyz", s9),
                                                        "sha256": D._text_sha(r["xyz"])},
                                "parent_structure": j["structure"], "parent_sp_job": j["parent_sp_job"], "record": r["record"]}
    d = eos["baseline_decision"]
    exp = {"kind": D.KIND_RX, "prev": D._entry(ch["files"]["kprobe_verdict.json"], s9), "k_main": plan["k_main"],
           "reference_cell": kv["reference_cell"], "rows": [r["row"] for r in recs],
           "eos_input": {F: {"E_eV": fam[F][0], "P_GPa": fam[F][1], "V_A3": fam[F][2],
                             "output": next(r["row"]["output"] for r in recs if r["family"] == F)} for F in FAM},
           "eos": eos, "corrected_gap_range_eV": [min(gaps), max(gaps)], "relaxed": relaxed, "scope": SCOPE9, "rel_base": REL_BASE9,
           "decision": (f"DFT 이온 이완 (고정 기준 셀 · 보정 전) 최저 {d['lowest']} · 승자–차저 {eos['baseline_gap']:.3f} "
                        + ("≥" if d["gap_ge_margin"] else "<") + f" {d['margin']} — 압력 보정 범위 전체에서 순서 · 판정 그대로 (EOS 생략)"),
           "electronic_targets": [{"family": F, **relaxed[F]["file"], "parent_structure": relaxed[F]["parent_structure"]} for F in FAM]}
    diff = [k for k in exp if _norm(exp[k]) != _norm(rv.get(k))]
    extra = sorted(set(rv) - set(exp) - {"tools", "stage10"})
    lack = [k for k in ("tools", "stage10") if k not in rv]
    xyzbad = [r["job"] for r in recs if (s9 / "relaxed" / f"{r['job']}.xyz").read_bytes() != r["xyz"].encode("utf-8")]
    if diff or extra or lack or xyzbad:
        raise SystemExit("⛔ 대조 잡 — 같은 판독 경로로 다시 낸 9 단계 판정이 저장된 relax_verdict.json 과 다르다 · 다른 키 "
                         f"{diff} · 남는 키 {extra} · 없는 키 {lack} · relaxed xyz 바이트 {xyzbad} — 판독 경로가 갈린다 (2 번 후보를 읽지 않는다)")
    return {"recs": recs, "fam": fam, "eos": eos, "keys_compared": sorted(exp),
            "not_rederived": ["stage10 (10 단계 고르기 · 8 단계 기록이 필요 — 파일 sha256 고정으로만)", "tools 경로 (sha256 만 · bind_stage9)"],
            "relax_verdict_sha256": _sha_file(ch["files"]["relax_verdict.json"])}


# ───────────────────────── prepare · 다시 결속 ─────────────────────────
def _separate(base, s9):
    if base == s9 or s9 in base.parents or base in s9.parents:
        raise SystemExit(f"⛔ 2 번 후보 폴더 {base} 와 9 단계 폴더 {s9} 가 겹친다 — 9 단계 폴더에는 아무것도 안 쓴다 (따로 둔다)")


def _plan_jobs(jobs, ch, base) -> list:
    out = []
    for j in jobs:
        F = j["family"]
        st = D._bound(j["structure"], ch["dir"], f"{j['job']} 구조 (8 단계 post_relax)")
        out.append({"order": ORDER.index(F) + 1, "family": F, "slot": SLOT[F], "job": j["job"], "name": j["name"],
                    "rank": j["rank"], "parent_sp_job": j["parent_sp_job"], "structure": D._entry(st, base),
                    "input_sha256": j["input_sha256"]})
    return sorted(out, key=lambda x: x["order"])


def prepare(stage9_dir, host, out_dir, *, expect=None, decisions=None, RD=None) -> dict:
    RD = RD or load_rd()
    C = contract(expect)
    decisions_ok([DEC_AM6], decisions)
    ch = bind_stage9(stage9_dir, expect)
    base = Path(out_dir).resolve()
    _separate(base, ch["dir"])
    ps = D.pseudo_record(ch["plan"]["pseudo"]["dir"])
    if _norm(ps) != _norm(ch["plan"]["pseudo"]):
        raise SystemExit("⛔ 유사포텐셜이 9 단계 계획 기록과 다르다 (파일 · sha256 · md5 · z_valence) — 같은 PP 로만 잇는다")
    ctrl = reproduce_stage9(ch, RD)
    hp = Path(host).resolve()
    jobs, texts, cell_rec = expected_inputs(ch, hp)
    pj = _plan_jobs(jobs, ch, base)
    plan = {"kind": KIND_PLAN, "contract": C, "tools": _tools(RD),
            "stage9_dir_rel": D._rel(ch["dir"], base), "stage9": {n: D._entry(p, base) for n, p in ch["files"].items()},
            "host": D._entry(hp, base), "pseudo": ch["plan"]["pseudo"], "reference_cell": cell_rec, "jobs": pj,
            "control": {"relax_verdict_sha256": ctrl["relax_verdict_sha256"], "keys_compared": ctrl["keys_compared"],
                        "not_rederived": ctrl["not_rederived"], "result": "같음"},
            "rel_base": "stage9 · host · jobs 의 structure rel 은 이 계획 폴더 기준 · 잡 입력은 <slot>/relax/<job>/scf.in"}
    D._commit(base, {f"{j['slot']}/relax": {j["job"]: texts[j["job"]]} for j in pj}, {}, plan, base / "relax2_plan.json")
    return plan


def rebind(plan_path, *, expect=None, decisions=None, RD=None, extra_decisions=()):
    """계획 다시 결속 → (계획, 계획 폴더, 사슬, 대조 잡 결과, 판독기). 하나라도 어긋나면 멈춘다 (아무것도 안 쓴다)."""
    RD = RD or load_rd()
    pp_ = Path(plan_path).resolve()
    base = pp_.parent
    plan = D._load(pp_, KIND_PLAN)
    _same_tools(plan, RD, "계획")
    if _norm(plan.get("contract")) != _norm(contract((plan.get("contract") or {}).get("stage9_sha256") if expect is None else expect)):
        raise SystemExit("⛔ 계획의 계약 (contract) 이 이 도구 · 카드의 값과 다르다")
    if expect is None and plan["contract"]["stage9_sha256"] != STAGE9_SHA256:
        raise SystemExit("⛔ 계획의 9 단계 사슬 지문이 이 판에 박은 값과 다르다")
    decisions_ok([DEC_AM6, *extra_decisions], decisions)
    ch = bind_stage9((base / plan["stage9_dir_rel"]).resolve(), plan["contract"]["stage9_sha256"])
    _separate(base, ch["dir"])
    for n, p in ch["files"].items():
        if D._entry(p, base) != (plan.get("stage9") or {}).get(n):
            raise SystemExit(f"⛔ 9 단계 {n} 가 계획의 기록과 다르다")
    hp = D._bound(plan.get("host"), base, "host (modelc_V0_k663.xyz)")
    ps = D.pseudo_record(ch["plan"]["pseudo"]["dir"])
    if _norm(ps) != _norm(plan.get("pseudo")) or _norm(ps) != _norm(ch["plan"]["pseudo"]):
        raise SystemExit("⛔ 유사포텐셜 기록이 계획 뒤 바뀌었다 (또는 9 단계 계획과 다르다)")
    ctrl = reproduce_stage9(ch, RD)
    jobs, texts, cell_rec = expected_inputs(ch, hp)
    if _norm(cell_rec) != _norm(plan.get("reference_cell")):
        raise SystemExit("⛔ 기준 셀 기록이 계획과 다르다")
    if _norm(_plan_jobs(jobs, ch, base)) != _norm(plan.get("jobs")):
        raise SystemExit("⛔ 계획의 잡 (순서 · 슬롯 · 이름 · 구조 · 입력 sha256) 이 다시 만든 것과 다르다")
    for j in plan["jobs"]:
        p = base / j["slot"] / "relax" / j["job"] / "scf.in"
        if not p.is_file() or p.read_bytes() != texts[j["job"]].encode("utf-8"):
            raise SystemExit(f"⛔ {j['slot']}/relax/{j['job']}/scf.in: 디스크의 입력이 계획과 다르다 (바뀌었거나 없다)")
    return plan, base, ch, ctrl, RD


def job_state(plan, base, job) -> tuple:
    """(종료코드, 상태, 가린 문제 목록) — 0 완료 · 3 대기 (scf.out 없음) · 4 문제 (판 고정 이완 출력 검사)."""
    j = next((x for x in plan["jobs"] if x["job"] == job), None)
    if j is None:
        raise SystemExit(f"⛔ 잡 {job} 이 계획에 없다 ({[x['job'] for x in plan['jobs']]})")
    _, fin, fout = D._job_dirs(base / j["slot"], "relax", job)          # 입력 바이트는 rebind 가 바로 앞에서 계획과 대조했다
    if not fout.is_file():
        return 3, "대기 (scf.out 없음)", []
    q = D.out_problems(D.parse_pw_out(fout), D.parse_pw_in(fin), stage="relax", pp=plan["pseudo"]["files"], V0=V0)
    if not q:
        return 0, "완료 (판 고정 이완 출력 검사 통과)", []
    return 4, f"문제 {len(q)} 건 (판 고정 이완 출력 검사)", [mask(x) for x in q]


# ───────────────────────── read ─────────────────────────
def read(plan_path, out=None, *, expect=None, decisions=None, RD=None) -> dict:
    plan, base, ch, ctrl, RD = rebind(plan_path, expect=expect, decisions=decisions, RD=RD)
    out = Path(out) if out else base / "relax2_verdict.json"          # 이미 있으면 판 고정 _commit 이 쓰기 직전에 멈춘다 (덮지 않는다)
    pp = plan["pseudo"]["files"]
    recs2 = []
    for j in plan["jobs"]:
        jj = {"job": j["job"], "family": j["family"], "name": j["name"], "input_sha256": j["input_sha256"]}
        recs2 += read_relax_jobs(base / j["slot"], [jj], pp, RD, entry_base=base)
    rep = {r["family"]: r for r in ctrl["recs"]}
    sec = {r["family"]: r for r in recs2}
    core, detail = robust2({F: [rep[F]["epv"], sec[F]["epv"]] for F in FAM}, RD)
    case = decide(core)
    gaps = [c["gap"] for c in core["corners"]]
    cand_jobs = {F: [rep[F]["job"], sec[F]["job"]] for F in FAM}
    big_P = [r["job"] for r in [*ctrl["recs"], *recs2] if abs(r["epv"][1]) > core_pmax(RD)]
    flips = [i for i, c in enumerate(core["corners"]) if not c["same_as_baseline"]]
    pj = {j["job"]: j for j in plan["jobs"]}
    relaxed = {r["job"]: {"family": r["family"], "file": {"rel": D._rel(base / "relaxed" / f"{r['job']}.xyz", base),
                                                         "sha256": D._text_sha(r["xyz"])},
                          "parent_structure": pj[r["job"]]["structure"], "parent_sp_job": pj[r["job"]]["parent_sp_job"],
                          "record": r["record"]} for r in recs2}
    cases = plan["contract"]["cases"]
    d = core["baseline_decision"]
    sentence = None
    if case == "a":
        sentence = (f"가족마다 단일점 최저 둘을 공통 기준 셀에서 이온 이완한 DFT 비교에서도 F_B 가 가장 낮다 "
                    f"(차 {core['baseline_gap']:.3f} eV/B₂O₃ · 압력 보정 범위 {min(gaps):.3f}–{max(gaps):.3f})")
    verdict = {
        "kind": KIND_VERDICT, "tools": _tools(RD), "plan": D._entry(Path(plan_path).resolve(), base), "contract": plan["contract"],
        "stage9_control": {k: ctrl[k] for k in ("relax_verdict_sha256", "keys_compared", "not_rederived")} | {"result": "같음"},
        "rows_stage9_representative": [r["row"] for r in ctrl["recs"]],
        "rows_second": [r["row"] for r in recs2],
        "candidates": cand_jobs,
        "family_value": {F: {"E_eV": min(rep[F]["epv"][0], sec[F]["epv"][0]),
                             "from": cand_jobs[F][detail["baseline_pick"][F]]} for F in FAM},
        "within_family_second_minus_representative_eV": {F: sec[F]["epv"][0] - rep[F]["epv"][0] for F in FAM},
        "within_family_note": "가족 안 퍼짐 — 기록만 (판정에 안 쓴다 · 카드 '기록')",
        "robust": core, "picks": {"baseline": {F: cand_jobs[F][i] for F, i in detail["baseline_pick"].items()},
                                  "corners": [{F: cand_jobs[F][i] for F, i in p.items()} for p in detail["corner_picks"]]},
        "corrected_gap_range_eV": [min(gaps), max(gaps)],
        "case": case, "case_text": cases[f"({case})"], "sentence": sentence,
        "hold_reasons": ([f"|P| > {core_pmax(RD)} GPa: {big_P}"] if big_P else []) +
                        ([f"B 조합 {len(flips)}/{len(core['corners'])} 에서 순서 · 0.10 판정이 보정 전과 다르다"] if flips else []),
        "decision_text": (f"가족 값 (두 후보 중 낮은 것 · 보정 전) 최저 {d['lowest']} · 승자–차저 {core['baseline_gap']:.3f} "
                          + ("≥" if d["gap_ge_margin"] else "<") + f" {d['margin']} · 결론 " + ("섬" if case != "d" else "안 섬 (판정 보류)")),
        "prohibited": plan["contract"]["prohibited"],
        "relaxed": relaxed,
        "scope": ("가족마다 단일점 후보 둘 (대표 · 2 번) 을 공통 기준 셀 (host 모양 · V₀) 에서 이온 이완한 에너지 비교 — 이 수렴 설정 조건부 · "
                  "가족 전체 DFT 최저 · 자유 셀 바닥상태 아님 · 9 단계 대표 이완 판정은 그대로 둔다 (소급해 안 바꾼다)"),
        "rel_base": "rows · relaxed · plan 의 rel 은 이 계획 폴더 기준 (9 단계 행의 rel 은 9 단계 폴더 기준)",
    }
    D._commit(base, {}, {base / "relaxed" / f"{r['job']}.xyz": r["xyz"] for r in recs2}, verdict, out)
    return verdict


def core_pmax(RD) -> float:
    return RD.CONTRACT["eos_P_max_GPa"]


# ───────────────────────── selftest ─────────────────────────
def _fake_pipeline(root):
    """판 고정 도구의 prepare → read_sp → read_kprobe → read_relax 를 가짜 8 단계 (판 고정 _FakeRD) 위에서 그대로 돌려 9 단계 폴더를 만든다 —
    저장된 relax_verdict 는 **판 고정 read_relax 가 쓴 것** (이 도구의 코드로 만들지 않는다 → 대조 잡이 순환 시험이 되지 않게)."""
    from collections import Counter
    from ase import Atoms
    from ase.io import read as aread, write as awrite
    root = Path(root)
    real = load_rd()
    host = REPO / "db" / "structures" / "modelc_V0_k663.xyz"
    pdir = root / "pseudo"
    pdir.mkdir()
    for el in D.PP:
        D._write_fake_pp(pdir, el)
    ps = D.pseudo_record(pdir)
    PPR = ps["files"]
    h = aread(str(host)).repeat((1, 2, 1))
    rng = np.random.default_rng(7)
    sy = h.get_chemical_symbols()
    for i in [i for i, s in enumerate(sy) if s == "P"][:2]:
        sy[i] = "B"
    for i in [i for i, s in enumerate(sy) if s == "S"][:3]:
        sy[i] = "O"
    frac = list(h.get_scaled_positions()) + [list(rng.random(3)) for _ in range(4)]
    sy += ["Li"] * 4
    base_atoms = Atoms(sy, scaled_positions=np.array(frac), cell=h.cell, pbc=True)
    assert dict(sorted(Counter(sy).items())) == D.DFT["composition"]
    names = {"F_B": [("cfg0040_E-2252.241_O-bo4", 40, -10.0), ("cfg0015_E-2254.436_O-bo4", 15, -9.95),
                     ("cfg0019_E-2254.209_O-bo4", 19, -9.5), ("cfg0021_E-2254.000_O-bo4", 21, -9.4)],
             "F_P": [("cfg0015_E-2254.436_O-distributed", 15, -9.48), ("cfg0019_E-2254.209_O-distributed", 19, -9.40),
                     ("cfg0023_E-2254.000_O-distributed", 23, -9.3), ("cfg0025_E-2254.000_O-distributed", 25, -9.2)],
             "F_free": [("cfg0039_E-2252.471_O-free_s", 39, -6.3), ("cfg0017_E-2254.242_O-free_s", 17, -6.0),
                        ("cfg0027_E-2254.000_O-free_s", 27, -5.9), ("cfg0029_E-2254.000_O-free_s", 29, -5.8)]}
    rdir = root / "s8_anneal"
    rdir.mkdir()
    plan8, recs, raw = [], {}, []
    n = 0
    for F in FAM:
        for name, rank, E in names[F]:
            a = base_atoms.copy()
            a.set_cell(np.asarray(a.cell.array) * (0.995 + 0.001 * (n % 4)), scale_atoms=True)
            a.positions += np.random.default_rng(n).normal(0, 0.02, a.positions.shape)
            n += 1
            (rdir / name).mkdir()
            awrite(str(rdir / name / "post_relax.xyz"), a, format="extxyz")
            plan8.append({"name": name, "rank": rank, "family": F, "start": {"sha256": "x"}})
            recs[name] = {"ok": True, "E": E, "atoms": a}
            raw.append({"name": name, "outputs": {"post_relax": {"rel": f"{name}/post_relax.xyz",
                                                                 "sha256": _sha_file(rdir / name / "post_relax.xyz")}}})
    res = rdir / "anneal_results.json"
    res.write_text(json.dumps({"results": raw}))
    A100 = {"order": ["F_B", "F_P", "F_free"], "winner": "F_B", "decision": "승자 F_B", "winner_runner_up_gap_eV": 0.52,
            "hold_reasons": None, "families": {F: {"n_success": 4, "min": {"name": names[F][0][0]}} for F in FAM}}
    for nm in ("verdict.json", "receipt.json"):
        (root / nm).write_text("{}")
    (root / "s8_readout.json").write_text(json.dumps(A100))
    RD8 = D._FakeRD(real, A100, plan8, recs, res)
    s9 = root / "s9"
    plan = D.prepare(RD8, root / "verdict.json", root / "receipt.json", res, root / "s8_readout.json", pdir, s9)
    sp_E = {"F_B": [-100.00, -99.99], "F_P": [-99.50, -99.45], "F_free": [-96.0, -95.9]}
    for j in plan["jobs_sp"]:
        d = s9 / "sp" / j["job"]
        D._write_bytes(d / "scf.out", D._fake_out(d / "scf.in", E_list=[sp_E[j["family"]][j["i"] - 1]], stage="sp", pp=PPR))
    spv = D.read_sp(RD8, s9 / "dft_plan.json", s9 / "sp_verdict.json")
    for j in spv["jobs_kprobe"]:
        d = s9 / "kprobe" / j["job"]
        E = next(r["E_eV"] for r in spv["rows"] if r["job"] == spv["representatives"][j["family"]])
        D._write_bytes(d / "scf.out", D._fake_out(d / "scf.in", E_list=[E - 0.5], stage="kprobe", pp=PPR))
    kpv = D.read_kprobe(RD8, s9 / "sp_verdict.json", s9 / "kprobe_verdict.json", host)
    ERX = {"F_B": -101.0, "F_P": -100.5, "F_free": -97.0}
    PRX = {"F_B": 0.4, "F_P": -2.6, "F_free": -3.3}
    for j in kpv["jobs_relax"]:
        d = s9 / "relax" / j["job"]
        D._write_bytes(d / "scf.out", D._fake_out(d / "scf.in", E_list=[ERX[j["family"]] + 0.3, ERX[j["family"]]], stage="relax",
                                                  pp=PPR, P_kbar=PRX[j["family"]]))
    D.read_relax(RD8, s9 / "kprobe_verdict.json", s9 / "relax_verdict.json", host)
    expect = {n_: _sha_file(s9 / n_) for n_ in STAGE9_SHA256}
    dec = root / "decisions.json"
    dec.write_text(json.dumps({"decisions": [{"id": DEC_AM6, "decision_state": "active"},
                                             {"id": "D-x-amend7", "decision_state": "proposed"}]}))
    return {"root": root, "s9": s9, "pdir": pdir, "PPR": PPR, "host": host, "RD": real, "expect": expect, "dec": dec,
            "ERX": ERX}


def _selftest() -> int:
    import contextlib
    import io
    import shutil
    import tempfile
    import warnings
    from types import SimpleNamespace
    res = []

    def chk(cond, msg):
        res.append(bool(cond))
        print(("  ✓ " if cond else "  ✗ ") + msg)

    def refuses(want, fn, *a, **k):
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                fn(*a, **k)
        except SystemExit as e:
            if want in str(e):
                return True
            print(f"     (다른 이유로 멈춤: {mask(str(e))[:200]})")
            return False
        except Exception as e:                                   # noqa: BLE001 — 터지면 빨강
            print(f"     (터짐: {type(e).__name__}: {mask(e)[:200]})")
            return False
        return False

    def quiet(fn, *a, **k):
        with contextlib.redirect_stdout(io.StringIO()) as so:
            try:
                rc = fn(*a, **k)
            except (SystemExit, Exception) as e:                  # noqa: BLE001 — 멈춤 · 터짐은 종료코드 대신 글자로 (그 시험이 ✗)
                rc = f"멈춤/터짐 {type(e).__name__}: {mask(e)[:120]}"
        return rc, so.getvalue()

    root = Path(tempfile.mkdtemp(prefix="b2o3r2_"))
    try:
        P = _fake_pipeline(root)
        s9, RD, ex, dec, PPR, host = P["s9"], P["RD"], P["expect"], P["dec"], P["PPR"], P["host"]
        kw = {"expect": ex, "decisions": dec, "RD": RD}
        V = 2436.33

        # ── 판정 조각 (robust2 ↔ 판 고정 eos_robust · (a)–(d) · 숫자 가림) ──
        rng = np.random.default_rng(3)
        same = True
        for _ in range(60):
            fam = {F: (float(rng.uniform(-1, 1)), float(rng.uniform(-3, 3)), V) for F in FAM}
            core, _ = robust2({F: [fam[F]] for F in FAM}, RD)
            same = same and _norm(core) == _norm(RD.eos_robust(fam))
        chk(same, "양성: 후보 하나면 robust2 = 판 고정 eos_robust (무작위 60 · 값까지 같다)")
        core, det = robust2({"F_B": [(0.3, 0.0, V), (0.05, 0.0, V)], "F_P": [(0.2, 0.0, V)], "F_free": [(3.0, 0.0, V)]}, RD)
        chk(core["baseline_order"] == ["F_B", "F_P", "F_free"] and det["baseline_pick"]["F_B"] == 1
            and abs(core["baseline_gap"] - 0.15) < 1e-12,
            "양성: 가족 값 = 두 후보 중 낮은 것 (대표만이면 F_P 최저 · F_B 2 번 0.05 가 F_B 값 → F_B 최저 · 차 0.15)")
        core, det = robust2({"F_B": [(0.0, 0.0, V), (0.4, 1.5, V)], "F_P": [(0.05, 0.0, V)], "F_free": [(3.0, 0.0, V)]}, RD)
        chk(det["baseline_pick"]["F_B"] == 0 and any(p["F_B"] == 1 for p in det["corner_picks"]) and not core["robust_independent_B"],
            "양성: 조합마다 가족 값을 다시 고른다 (2 번 후보 P 1.5 GPa → 보정 뒤 2 번이 낮아지는 조합 · 판정 흔들림 = 결론 안 섬)")
        dd = lambda po, ro, lo, g: {"pressure_ok": po, "robust_independent_B": ro, "baseline_decision": {"lowest": lo, "gap_ge_margin": g}}  # noqa: E731
        chk(decide(dd(True, True, "F_B", True)) == "a" and decide(dd(True, True, "F_B", False)) == "b"
            and decide(dd(True, True, "F_P", True)) == "c" and decide(dd(False, True, "F_B", True)) == "d"
            and decide(dd(True, False, "F_B", True)) == "d",
            "양성: (a)–(d) 고르기 — 결론이 안 서면 (|P| > 2 · 조합마다 갈림) 최저 가족과 상관없이 d")
        one = [(0.0, 0.0, 1.0)]
        chk(refuses("유한하지 않다", robust2, {"F_B": [(float("nan"), 0, 1)], "F_P": one, "F_free": one}, RD)
            and refuses("부피", robust2, {"F_B": [(0, 0, -1)], "F_P": one, "F_free": one}, RD)
            and refuses("후보 가족", robust2, {"F_B": one, "F_P": one}, RD)
            and refuses("하나 또는 둘", robust2, {"F_B": one * 3, "F_P": one, "F_free": one}, RD)
            and refuses("세 수", robust2, {"F_B": [("x", 0, 1)], "F_P": one, "F_free": one}, RD),
            "⛔음성: robust2 — NaN · 부피 ≤ 0 · 가족 누락 · 후보 셋 · 숫자 아님 → 거부")
        badRD = SimpleNamespace(CONTRACT={**RD.CONTRACT, "B_range_GPa": [0.0, 32.5]}, eos_correction=RD.eos_correction)
        chk(refuses("판정 설정", robust2, {F: one for F in FAM}, badRD), "⛔음성: robust2 — B 범위가 양수가 아니면 거부")
        chk(mask("Final energy -7.42335821 ≠ 마지막 '!' -7.42 · P= 25.00 · 1.0E-03") == "Final energy … ≠ 마지막 '!' … · P= … · …",
            "양성: 문제 문장의 숫자 가림 (음수 · 지수 포함)")
        cd = root / "card_bad.json"
        cj = json.loads(CARD.read_bytes().decode("utf-8"))
        cj[CARD_KEY]["판독_규칙 (결과 전)"] += " "
        cd.write_text(json.dumps(cj, ensure_ascii=False))
        chk(refuses("카드", contract, None, cd), "⛔음성: 카드 개정 6 원문이 바뀌었다 (digest) → 계약을 안 낸다")

        # ── 9 단계 사슬 사본 (JSON 을 바꾸고 고리를 다시 묶는다 · 지문을 새로 낸다) ──
        LINKS = [("sp_verdict.json", "plan", "dft_plan.json"), ("kprobe_verdict.json", "sp_verdict", "sp_verdict.json"),
                 ("relax_verdict.json", "prev", "kprobe_verdict.json")]

        def chain(tag, edits=(), relink=True, files=None):
            c = root / f"s9_{tag}"
            shutil.copytree(s9, c)
            if files:
                files(c)
            for fname, fn in edits:
                o = json.loads((c / fname).read_text())
                fn(o)
                (c / fname).write_text(json.dumps(o, ensure_ascii=False))
            if relink:
                for f, key, target in LINKS:
                    o = json.loads((c / f).read_text())
                    o[key] = D._entry(c / target, c)
                    (c / f).write_text(json.dumps(o, ensure_ascii=False))
            return c, {n_: _sha_file(c / n_) for n_ in STAGE9_SHA256 if (c / n_).is_file()}

        def rx_out(c, job, F, **kw2):
            d = c / "relax" / job
            D._write_bytes(d / "scf.out", D._fake_out(d / "scf.in", E_list=[P["ERX"][F] + 0.3, P["ERX"][F]], stage="relax",
                                                      pp=PPR, **kw2))

        def set_cell(c, jobs_, eps):
            def m(k):
                for j in k["jobs_relax"]:
                    if j["job"] in jobs_:
                        f = c / "relax" / j["job"] / "scf.in"
                        L = f.read_text().split("\n")
                        i = next(n for n, ln in enumerate(L) if ln.startswith("CELL_PARAMETERS"))
                        L[i + 1] = "  " + "  ".join(f"{float(x) + eps:.10f}" for x in L[i + 1].split())
                        f.write_text("\n".join(L))
                        j["input_sha256"] = _sha_file(f)
            return m

        # ── 대조 잡 (판 고정 read_relax 가 쓴 판정을 같은 판독 경로로 다시 낸다) ──
        ctrl = reproduce_stage9(bind_stage9(s9, ex), RD)
        chk(len(ctrl["keys_compared"]) == 13 and len(ctrl["recs"]) == 3,
            "양성: 대조 잡 — 판 고정 read_relax 의 판정을 키 13 개 (stage10 · tools 빼고 전부) 다시 낸다")
        chk(refuses("이 판에 박은", bind_stage9, s9), "⛔음성: 박은 sha256 (실제 9 단계) 과 다른 사슬 → 거부")
        chk(refuses("사슬 지문 목록", bind_stage9, s9, {k_: v_ for k_, v_ in ex.items() if k_ != "dft_plan.json"}),
            "⛔음성: 사슬 지문이 넷이 아니다 → 거부")
        c, e = chain("gone", files=lambda c: (c / "sp_verdict.json").unlink(), relink=False)
        chk(refuses("가 없다", bind_stage9, c, ex), "⛔음성: 9 단계 사슬 파일 하나가 없다 → 거부")
        chk(refuses("결정 원장", decisions_ok, [DEC_AM6], root / "no_such_ledger.json"), "⛔음성: 결정 원장 파일이 없다 → 거부 (모르는 것을 active 로 읽지 않는다)")
        for tag, fn, what in (
                ("E", lambda r: r["rows"][1].update({"E_eV": r["rows"][1]["E_eV"] + 1e-6}), "행 E_eV 1e-6 eV"),
                ("P", lambda r: r["eos_input"]["F_free"].update({"P_GPa": r["eos_input"]["F_free"]["P_GPa"] + 0.01}), "eos_input P"),
                ("gap", lambda r: r["eos"]["corners"][3].update({"gap": r["eos"]["corners"][3]["gap"] + 1e-9}), "조합 하나의 차 1e-9"),
                ("dec", lambda r: r.update({"decision": r["decision"].replace("≥", "<")}), "판정 문장"),
                ("rec", lambda r: r["relaxed"]["F_P"]["record"].update({"P_not_4": 7}), "배위 기록"),
                ("tgt", lambda r: r["electronic_targets"].reverse(), "전자구조 대상 순서"),
                ("x", lambda r: r.update({"extra": 1}), "남는 키"),
                ("s10", lambda r: r.pop("stage10"), "stage10 없음")):
            c, e = chain(tag, [("relax_verdict.json", fn)])
            chk(refuses("대조 잡", reproduce_stage9, bind_stage9(c, e), RD), f"⛔음성: 저장된 9 단계 판정의 {what} 를 바꿨다 (지문은 맞춤) → 대조 잡 거부")
        c, e = chain("xyz", files=lambda c: (c / "relaxed" / "rx_FP_cfg0015.xyz").write_text(
            (c / "relaxed" / "rx_FP_cfg0015.xyz").read_text() + "\n"))
        chk(refuses("relaxed xyz", reproduce_stage9, bind_stage9(c, e), RD), "⛔음성: 9 단계 relaxed xyz 바이트가 다르다 → 대조 잡 거부")
        c, e = chain("out", files=lambda c: (c / "relax" / "rx_FB_cfg0040" / "scf.out").write_text(
            (c / "relax" / "rx_FB_cfg0040" / "scf.out").read_text().replace("bfgs converged in", "bfgs conver9ed in")))
        chk(refuses("검사 실패", reproduce_stage9, bind_stage9(c, e), RD), "⛔음성: 9 단계 이완 출력이 판 고정 검사에 걸린다 → 대조 잡 거부")
        c, e = chain("P25", files=lambda c: rx_out(c, "rx_Ffree_cfg0039", "F_free", P_kbar=25.0))
        chk(refuses("다시 낸 9 단계 판정이 EOS", reproduce_stage9, bind_stage9(c, e), RD),
            "⛔음성: 9 단계 출력을 다시 읽으니 EOS 생략이 아니다 (|P| 2.5 GPa) → 대조 잡 거부")
        c, e = chain("fam", [("kprobe_verdict.json", lambda k: k["jobs_relax"].pop())])
        chk(refuses("가족마다 하나", reproduce_stage9, bind_stage9(c, e), RD), "⛔음성: 9 단계 이완 잡이 가족마다 하나가 아니다 → 거부")
        skewRD = SimpleNamespace(**{k_: getattr(RD, k_) for k_ in ("CONTRACT", "FAM_ORDER", "eos_correction", "end_motif")},
                                 eos_robust=lambda fam: {**RD.eos_robust(fam), "baseline_gap": RD.eos_robust(fam)["baseline_gap"] + 1e-9})
        chk(refuses("robust2", reproduce_stage9, bind_stage9(s9, ex), skewRD), "⛔음성: 판 고정 eos_robust 와 이 도구의 robust2 가 갈리면 거부")
        c, e = chain("kv", [("kprobe_verdict.json", lambda k: k.update({"next": "x"}))], relink=False)
        chk(refuses("sha256", bind_stage9, c, e), "⛔음성: 탐침 판정만 바꿨다 (relax_verdict.prev 고리 그대로) → 사슬 거부")
        c, e = chain("sv", [("sp_verdict.json", lambda v: v.update({"next": "x"}))], relink=False)
        chk(refuses("sha256", bind_stage9, c, e), "⛔음성: 단일점 판정만 바꿨다 (kprobe_verdict.sp_verdict 고리 그대로) → 사슬 거부")
        c, e = chain("pl", [("dft_plan.json", lambda p: p.update({"rel_base": "x"}))], relink=False)
        chk(refuses("sha256", bind_stage9, c, e), "⛔음성: 9 단계 계획만 바꿨다 (sp_verdict.plan 고리 그대로) → 사슬 거부")
        c, e = chain("tool", [("relax_verdict.json", lambda r: r["tools"]["dft_tool"].update({"sha256": "0" * 64}))])
        chk(refuses("판 고정", bind_stage9, c, e), "⛔음성: 판정을 만든 도구가 판 고정이 아니다 → 거부")
        c, e = chain("trig", [("kprobe_verdict.json", lambda k: k.update({"triggered": True}))])
        chk(refuses("발동", bind_stage9, c, e), "⛔음성: k 탐침이 발동한 판 → 거부")
        c, e = chain("ctr", [("dft_plan.json", lambda p: p["contract"].update({"margin_dft_eV": 0.05}))])
        chk(refuses("계약", bind_stage9, c, e), "⛔음성: 9 단계 계획의 계약이 판 고정 값과 다르다 → 거부")
        c, e = chain("eos", [("relax_verdict.json", lambda r: r["eos"].update({"skip_eos": False}))])
        chk(refuses("대표 이완이 EOS 생략", bind_stage9, c, e), "⛔음성: 9 단계 대표 이완이 EOS 보류 판정 → 거부")

        # ── 2 번 후보 고르기 · 입력 ──
        c, e = chain("rep", [("sp_verdict.json", lambda v: v["representatives"].update({"F_P": "sp_FP_2_cfg0019"}))])
        chk(refuses("카드 대상", second_candidates, bind_stage9(c, e)), "⛔음성: 단일점 대표가 바뀐 판 (2 번 후보 ≠ 카드 대상) → 거부")
        c, e = chain("rows", [("sp_verdict.json", lambda v: v["rows"].pop())])
        chk(refuses("가족마다 둘", second_candidates, bind_stage9(c, e)), "⛔음성: 단일점 행이 가족마다 둘이 아니다 → 거부")
        c, e = chain("repx", [("sp_verdict.json", lambda v: v["representatives"].update({"F_B": "sp_FB_9_cfg0099"}))])
        chk(refuses("둘 중 하나가 아니다", second_candidates, bind_stage9(c, e)), "⛔음성: 단일점 대표가 가족 단일점이 아니다 → 거부")
        c, e = chain("par", [("kprobe_verdict.json", lambda k: k["jobs_relax"][0].update({"parent_sp_job": "sp_FB_2_cfg0015"}))])
        chk(refuses("부모", second_candidates, bind_stage9(c, e)), "⛔음성: 9 단계 이완의 부모가 단일점 대표가 아니다 → 거부")
        c, e = chain("cell", [("kprobe_verdict.json", lambda k: k["reference_cell"].update({"scale": k["reference_cell"]["scale"] + 1e-9}))])
        chk(refuses("기준 셀 기록이 9 단계", expected_inputs, bind_stage9(c, e), host), "⛔음성: 탐침 판정의 기준 셀 기록 ≠ host 에서 다시 낸 셀 → 거부")
        c, e = chain("in9", files=lambda c: (c / "relax" / "rx_FB_cfg0040" / "scf.in").write_text(
            (c / "relax" / "rx_FB_cfg0040" / "scf.in").read_text() + "\n"))
        chk(refuses("9 단계 이완 입력", expected_inputs, bind_stage9(c, e), host), "⛔음성: 9 단계 이완 입력 바이트가 탐침 판정 기록과 다르다 → 거부")
        c1, e1 = chain("cell1", [("kprobe_verdict.json", lambda k: set_cell(root / "s9_cell1", {"rx_Ffree_cfg0039"}, 1e-6)(k))])
        chk(refuses("서로 다르다", expected_inputs, bind_stage9(c1, e1), host), "⛔음성: 9 단계 이완 입력 셋의 셀 줄이 서로 다르다 → 거부")
        c3, e3 = chain("cell3", [("kprobe_verdict.json", lambda k: set_cell(root / "s9_cell3",
                                                                          {"rx_FB_cfg0040", "rx_FP_cfg0015", "rx_Ffree_cfg0039"}, 1e-6)(k))])
        chk(refuses("바이트까지 같지 않다", expected_inputs, bind_stage9(c3, e3), host),
            "⛔음성: 9 단계 이완 셀 줄 (셋 다 같게 바꿈) ≠ host 에서 만든 셀 줄 → 거부 (같은 기준 셀만)")

        # ── prepare ──
        X = root / "r2"
        plan = prepare(s9, host, X, **kw)
        js = plan["jobs"]
        chk([j["job"] for j in js] == ["rx_FP_cfg0019", "rx_FB_cfg0015", "rx_Ffree_cfg0017"]
            and [j["slot"] for j in js] == ["q1_FP", "q2_FB", "q3_Ffree"] and (X / "relax2_plan.json").is_file(),
            "양성: prepare — 카드 순서 F_P → F_B → F_free · 슬롯 셋 · 계획")
        ins = {j["job"]: (X / j["slot"] / "relax" / j["job"] / "scf.in") for j in js}
        chk(all(_sha_file(ins[j["job"]]) == j["input_sha256"] for j in js)
            and all(_cell_lines(ins[j["job"]].read_text()) == _cell_lines((s9 / "relax" / "rx_FB_cfg0040" / "scf.in").read_text())
                    for j in js), "양성: 입력 sha256 = 계획 · 셀 줄 = 9 단계 이완 입력 (같은 기준 셀)")
        t9 = (s9 / "relax" / "rx_FB_cfg0040" / "scf.in").read_text()
        t2 = ins["rx_FB_cfg0015"].read_text()
        chk(t9.split("ATOMIC_SPECIES")[0].replace("rx_FB_cfg0040", "X") == t2.split("ATOMIC_SPECIES")[0].replace("rx_FB_cfg0015", "X")
            and "calculation = 'relax'" in t2 and "tstress = .true." in t2 and "3 2 1 0 0 0" in t2,
            "양성: 설정 줄 (CONTROL · SYSTEM · ELECTRONS · IONS) = 9 단계 대표 이완과 같다 (prefix 만 다름) · relax · tstress · k 3×2×1")
        X2 = root / "r2b"
        prepare(s9, host, X2, **kw)
        chk(all(ins[j["job"]].read_bytes() == (X2 / j["slot"] / "relax" / j["job"] / "scf.in").read_bytes() for j in js),
            "양성: 결정론 — 두 번 만든 입력이 바이트까지 같다")
        chk(refuses("이미 있다", prepare, s9, host, X, **kw), "⛔음성: 계획이 이미 있으면 덮지 않는다")
        chk(refuses("겹친다", prepare, s9, host, s9 / "r2", **kw), "⛔음성: 9 단계 폴더 안에 만들려 하면 거부 (9 단계 폴더에 안 쓴다)")
        nodec = root / "nodec.json"
        nodec.write_text('{"decisions": [{"id": "%s", "decision_state": "proposed"}]}' % DEC_AM6)
        chk(refuses("active", prepare, s9, host, root / "r2_dec", expect=ex, decisions=nodec, RD=RD),
            "⛔음성: 결정 개정 6 이 원장에 active 가 아니면 거부")
        pbad = root / "pseudo_bad"
        shutil.copytree(P["pdir"], pbad)
        D._write_fake_pp(pbad, "O", extra="<!-- other -->\n")
        c, e = chain("pp", [("dft_plan.json", lambda p: p["pseudo"].update({"dir": str(pbad.resolve())}))])
        chk(refuses("유사포텐셜", prepare, c, host, root / "r2_pp", expect=e, decisions=dec, RD=RD),
            "⛔음성: 유사포텐셜 바이트가 9 단계 계획 기록과 다르다 → 거부")
        chk(refuses("host", prepare, s9, s9 / "relaxed" / "rx_FB_cfg0040.xyz", root / "r2_host", **kw),
            "⛔음성: host 가 카드의 modelc_V0_k663.xyz 가 아니다 → 거부 (판 고정 reference_cell)")
        c, e = chain("ctrl", [("relax_verdict.json", lambda r: r["rows"][0].update({"P_GPa": r["rows"][0]["P_GPa"] + 0.01}))])
        chk(refuses("대조 잡", prepare, c, host, root / "r2_ctrl", expect=e, decisions=dec, RD=RD) and not (root / "r2_ctrl").exists(),
            "⛔음성: prepare 도 대조 잡을 돈다 — 9 단계 판정 P 를 바꾼 사슬 (지문은 맞춤) 에서는 입력을 안 만든다")

        # ── check · 다시 결속 ──
        PL = X / "relax2_plan.json"
        rc, txt = quiet(main, ["check", "--plan", str(PL)], _ctx=kw)
        chk(rc == 0 and "결속 OK" in txt, "양성: check — 계획 다시 결속 (입력 바이트 · 대조 잡)")
        rc3, _ = quiet(main, ["check", "--plan", str(PL), "--job", "rx_FB_cfg0015"], _ctx=kw)
        chk(rc3 == 3, "양성: check --job — 출력 없음 → 3 (대기)")
        chk(refuses("active", main, ["check", "--plan", str(PL), "--decision", "D-x-amend7"], _ctx=kw),
            "⛔음성: check --decision — 더 볼 결정이 proposed 면 거부 (드라이버가 12 단계 전에 본다)")
        chk(refuses("계획에 없다", main, ["check", "--plan", str(PL), "--job", "rx_FB_cfg0040"], _ctx=kw),
            "⛔음성: check --job — 계획에 없는 잡 (9 단계 대표) → 거부")
        chk(refuses("박은 값", rebind, PL, expect=None, decisions=dec, RD=RD), "⛔음성: 계획의 사슬 지문이 이 판에 박은 실제 9 단계 지문과 다르다 → 거부")
        f1 = X / "q2_FB" / "relax" / "rx_FB_cfg0015" / "scf.in"
        b1 = f1.read_bytes()
        f1.write_bytes(b1.replace(b"nstep = 200", b"nstep = 300"))
        chk(refuses("디스크의 입력", rebind, PL, **kw), "⛔음성: 디스크의 입력을 바꿨다 → 거부")
        f1.write_bytes(b1)
        pb = PL.read_bytes()
        for what, fn, want in (
                ("입력 sha256", lambda d: d["jobs"][0].update({"input_sha256": "0" * 64}), "다시 만든 것과 다르다"),
                ("만든 도구 판", lambda d: d["tools"]["relax2_tool"].update({"sha256": "0" * 64}), "relax2_tool"),
                ("계약 (여유 0.10 → 0.05)", lambda d: d["contract"].update({"margin_eV": 0.05}), "계약"),
                ("9 단계 파일 기록", lambda d: d["stage9"]["sp_verdict.json"].update({"rel": "../s9/sp_verdict.json.x"}), "계획의 기록과 다르다"),
                ("host 기록", lambda d: d["host"].update({"sha256": "0" * 64}), "host"),
                ("PP 기록 (md5)", lambda d: d["pseudo"]["files"]["B"].update({"md5": "0" * 32}), "유사포텐셜 기록"),
                ("기준 셀 기록", lambda d: d["reference_cell"].update({"scale": 1.0}), "기준 셀 기록이 계획과")):
            pj_ = json.loads(pb)
            fn(pj_)
            PL.write_text(json.dumps(pj_, ensure_ascii=False))
            chk(refuses(want, rebind, PL, **kw), f"⛔음성: 계획의 {what} 을 손댔다 → 거부")
        PL.write_bytes(pb)

        # ── 2 번 후보 출력 · read ──
        def put(Xd, Emap, Pmap, over=None):
            for j in js:
                d = Xd / j["slot"] / "relax" / j["job"]
                D._write_bytes(d / "scf.out", D._fake_out(d / "scf.in", E_list=[Emap[j["family"]] + 0.3, Emap[j["family"]]],
                                                          stage="relax", pp=PPR, P_kbar=Pmap[j["family"]],
                                                          **((over or {}).get(j["family"], {}))))

        def fresh(tag, Emap, Pmap, over=None):
            Xd = root / f"case_{tag}"
            prepare(s9, host, Xd, **kw)
            put(Xd, Emap, Pmap, over)
            return Xd

        small = {"F_B": 0.3, "F_P": -0.4, "F_free": 0.2}
        EA = {"F_B": -100.97, "F_P": -100.60, "F_free": -97.10}
        Xa = fresh("a", EA, small)
        va = read(Xa / "relax2_plan.json", **kw)
        chk(va["case"] == "a" and va["picks"]["baseline"] == {"F_B": "rx_FB_cfg0040", "F_P": "rx_FP_cfg0019", "F_free": "rx_Ffree_cfg0017"}
            and abs(va["robust"]["baseline_gap"] - 0.40) < 1e-6 and va["sentence"] and "F_B 가 가장 낮다" in va["sentence"],
            "양성: read (a) — F_B 최저 · 차 0.40 ≥ 0.10 · 가족 값 = 두 후보 중 낮은 것 (F_P · F_free 는 2 번) · 허용 문장")
        chk(abs(va["within_family_second_minus_representative_eV"]["F_B"] - 0.03) < 1e-6
            and abs(va["within_family_second_minus_representative_eV"]["F_P"] + 0.10) < 1e-6
            and all((Xa / "relaxed" / f"{j['job']}.xyz").is_file() for j in js) and (Xa / "relax2_verdict.json").is_file()
            and va["stage9_control"]["result"] == "같음",
            "양성: read — 가족 안 차 (2 번 − 대표) 기록 · relaxed xyz 셋 · 판정 파일 · 대조 잡 같음")
        vb = read(fresh("b", {**EA, "F_P": -100.95}, small) / "relax2_plan.json", **kw)
        chk(vb["case"] == "b" and vb["robust"]["baseline_decision"]["lowest"] == "F_B" and not vb["robust"]["baseline_decision"]["gap_ge_margin"],
            "양성: read (b) — F_B 최저 · 차 0.05 < 0.10 (F_P 2 번이 F_P 값) → 가족 못 가름")
        vc = read(fresh("c", {**EA, "F_P": -101.30}, small) / "relax2_plan.json", **kw)
        chk(vc["case"] == "c" and vc["robust"]["baseline_decision"]["lowest"] == "F_P", "양성: read (c) — 다른 가족 (F_P 2 번) 최저 → (c)")
        vd = read(fresh("d1", EA, {**small, "F_free": 25.0}) / "relax2_plan.json", **kw)
        chk(vd["case"] == "d" and not vd["robust"]["pressure_ok"] and any("rx_Ffree_cfg0017" in h for h in vd["hold_reasons"]),
            "양성: read (d) — 2 번 후보 하나 |P| 2.5 GPa > 2 → 판정 보류 (에너지가 (a) 꼴이어도)")
        vd2 = read(fresh("d2", {**EA, "F_P": -100.95}, {**small, "F_P": -15.0}) / "relax2_plan.json", **kw)
        chk(vd2["case"] == "d" and vd2["robust"]["pressure_ok"] and not vd2["robust"]["robust_independent_B"],
            "양성: read (d) — |P| ≤ 2 지만 B 조합에 따라 순서가 갈린다 (F_P 2 번 P 1.5 GPa) → 판정 보류")
        chk(refuses("이미 있다", read, Xa / "relax2_plan.json", **kw), "⛔음성: 판정이 이미 있으면 덮지 않는다")
        Xm = fresh("miss", EA, small)
        (Xm / "q3_Ffree" / "relax" / "rx_Ffree_cfg0017" / "scf.out").unlink()
        chk(refuses("누락", read, Xm / "relax2_plan.json", **kw) and not (Xm / "relax2_verdict.json").exists()
            and not (Xm / "relaxed").exists(), "⛔음성: 2 번 후보 출력 하나 누락 → 판독 안 함 · 아무것도 안 씀")
        rc0, _ = quiet(main, ["check", "--plan", str(Xm / "relax2_plan.json"), "--job", "rx_FP_cfg0019"], _ctx=kw)
        chk(rc0 == 0, "양성: check --job — 검사 통과 출력 → 0 (완료)")
        Xb = fresh("bad", EA, small, over={"F_B": {"final_E": -100.47}})
        chk(refuses("검사 실패", read, Xb / "relax2_plan.json", **kw), "⛔음성: 2 번 후보 출력이 판 고정 검사에 걸린다 (Final energy ≠ 마지막 '!') → 판독 안 함")
        rc4, txt4 = quiet(main, ["check", "--plan", str(Xb / "relax2_plan.json"), "--job", "rx_FB_cfg0015"], _ctx=kw)
        qlines = [ln for ln in txt4.splitlines() if ln.startswith("    - ")]
        chk(rc4 == 4 and any("Final energy" in ln for ln in qlines) and not any(re.search(r"[0-9]", ln) for ln in qlines),
            "양성: check --job — 검사에 걸린 출력 → 4 · 문제 문장의 숫자 (에너지) 를 가려서 찍는다")
        Xn = fresh("nobfgs", EA, small, over={"F_P": {"bfgs": False}})
        rcn, _ = quiet(main, ["check", "--plan", str(Xn / "relax2_plan.json"), "--job", "rx_FP_cfg0019"], _ctx=kw)
        chk(rcn == 4, "⛔음성: 이완 미수렴 ('bfgs converged' 없음) 출력 → check --job 4 (완료로 건너뛰지 않는다)")
        Xu = fresh("units", EA, small, over={"F_B": {"post": lambda t: t.replace("ATOMIC_POSITIONS (crystal)", "ATOMIC_POSITIONS (angstrom)")}})
        chk(refuses("crystal", read, Xu / "relax2_plan.json", **kw), "⛔음성: 최종 좌표 단위가 crystal 이 아니다 → 판독 안 함")
        Xg = fresh("geom", EA, small, over={"F_P": {"post": lambda t: D._final_li(t, "1e308")}})
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)          # 넘침 경고는 이 시험이 일부러 낸다
            chk(refuses("유한 · 정칙", read, Xg / "relax2_plan.json", **kw), "⛔음성: 최종 분수 좌표 1e308 (셀을 곱하면 inf) → 판독 안 함")
        Xr = fresh("xyz", EA, small)
        (Xr / "relaxed").mkdir()
        (Xr / "relaxed" / "rx_FP_cfg0019.xyz").write_text("other\n")
        chk(refuses("이미 있고", read, Xr / "relax2_plan.json", **kw) and not (Xr / "relax2_verdict.json").exists(),
            "⛔음성: relaxed xyz 가 이미 있고 다르다 → 덮지 않는다 · 판정 안 씀")
        rcr, txtr = quiet(main, ["read", "--plan", str(root / "case_b" / "relax2_plan.json"), "--out", str(root / "vb2.json")], _ctx=kw)
        vb2 = json.loads((root / "vb2.json").read_text())
        vals = [vb2["robust"]["baseline_gap"], *vb2["corrected_gap_range_eV"],
                *[r[k_] for r in vb2["rows_second"] + vb2["rows_stage9_representative"] for k_ in ("E_eV", "P_GPa")],
                *vb2["within_family_second_minus_representative_eV"].values()]
        shown = [f"{v:.{n}f}" for v in vals for n in (2, 3, 4) if f"{v:.{n}f}" in txtr]
        chk(rcr == 0 and "판정 (b)" in txtr and not shown,
            f"양성: read 화면 — 판정 글자 · 깃발 · 지문만 (에너지 · 압력 · 차 값을 찍지 않는다 {shown[:2]})")
    finally:
        shutil.rmtree(root, ignore_errors=True)
    n_ok = sum(res)
    print(f"selftest: {n_ok}/{len(res)} {'PASS' if n_ok == len(res) else 'FAIL'}")
    return 0 if n_ok == len(res) else 1


# ───────────────────────── CLI ─────────────────────────
def main(argv=None, _ctx=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--selftest", action="store_true")
    sp = ap.add_subparsers(dest="cmd")
    a = sp.add_parser("prepare")
    a.add_argument("--stage9", required=True, help="9 단계 폴더 (relax_verdict · kprobe_verdict · sp_verdict · dft_plan · relax · relaxed)")
    a.add_argument("--host", required=True, help="db/structures/modelc_V0_k663.xyz (판 고정 sha256)")
    a.add_argument("--out_dir", required=True, help="새 폴더 (9 단계 폴더 밖)")
    c = sp.add_parser("check", help="계획 다시 결속 (출력은 --job 일 때만 · 숫자는 가림)")
    c.add_argument("--plan", required=True)
    c.add_argument("--job")
    c.add_argument("--decision", action="append", default=[], help="active 여야 하는 결정을 더 (여러 번)")
    t = sp.add_parser("control", help="대조 잡 — 9 단계 대표 이완 판정을 같은 판독 경로로 다시 내서 대조 (값은 안 찍는다)")
    t.add_argument("--stage9", required=True)
    b = sp.add_parser("read")
    b.add_argument("--plan", required=True)
    b.add_argument("--out")
    x = ap.parse_args(argv)
    k = dict(_ctx or {})
    if x.selftest:
        return _selftest()
    if x.cmd == "prepare":
        p = prepare(x.stage9, x.host, x.out_dir, **k)
        pp = Path(x.out_dir) / "relax2_plan.json"
        print(f"  계획 {pp} · sha256 {_sha_file(pp)[:16]} · 대조 잡 같음 (9 단계 relax_verdict {p['control']['relax_verdict_sha256'][:16]})")
        for j in p["jobs"]:
            print(f"  {j['order']} {j['family']:6s} {j['slot']}/relax/{j['job']}/scf.in sha256 {j['input_sha256'][:16]} ← {j['parent_sp_job']}")
        return 0
    if x.cmd == "check":
        plan, base, ch, ctrl, RD = rebind(x.plan, extra_decisions=tuple(x.decision), **k)
        print(f"  계획 결속 OK · sha256 {_sha_file(x.plan)[:16]} · 입력 바이트 = 계획 · 대조 잡 같음 · 결정 active {[DEC_AM6, *x.decision]}")
        if x.job:
            rc, st, q = job_state(plan, base, x.job)
            print(f"  {x.job} · {st}")
            for s in q[:6]:
                print(f"    - {s}")
            return rc
        for j in plan["jobs"]:
            rc, st, q = job_state(plan, base, j["job"])
            print(f"  {j['order']} {j['job']} · {st}")
        return 0
    if x.cmd == "control":
        RD = k.get("RD") or load_rd()
        ctrl = reproduce_stage9(bind_stage9(x.stage9, k.get("expect")), RD)
        print(f"  대조 잡 같음 — 9 단계 relax_verdict.json (sha256 {ctrl['relax_verdict_sha256'][:16]}) 를 같은 판독 경로로 다시 냈다 · "
              f"키 {len(ctrl['keys_compared'])} 개 같음 · robust2 = 판 고정 eos_robust · 다시 안 낸 것: {ctrl['not_rederived']}")
        return 0
    if x.cmd == "read":
        v = read(x.plan, x.out, **k)
        out = Path(x.out) if x.out else Path(x.plan).resolve().parent / "relax2_verdict.json"
        r = v["robust"]
        print(f"  판정 ({v['case']}) · 최저 가족 {r['baseline_decision']['lowest']} · 차 ≥ 0.10 {r['baseline_decision']['gap_ge_margin']} · "
              f"|P| ≤ 2 {r['pressure_ok']} · 모든 B 조합 같음 {r['robust_independent_B']}")
        print(f"  → {out} (sha256 {_sha_file(out)[:16]}) · relaxed/*.xyz 셋 — 값 (에너지 · 압력 · 차) 은 판정 파일에만")
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
