#!/usr/bin/env python3
"""gb_relax_parent_proofs.py — DEM 03 2 단계 이완 부모 폴더의 두 증명 (2026-12-15 · 허브 §21 발견 ① ②).

① 구 러너 부모 증명 (legacy_parent_proof.json) — 잡 402147 (gbrlx010 · 010_0.25) 은 영수증 · 사후 검사 · pseudo_local 을 안 쓰는
   옛 실행기 (74c1bb9c2 판 · f39bac4b…) 로 돌아 회수 폴더에 02_open_relax.postcheck 가 없다. 이 도구가 회수 폴더 (402147 회수 블록이 만든 꼴)
   에서 아래 허용 목록을 다 확인하고 증명을 내면 (legacy --dir), gb_rigid_separation.py 가 그 폴더에서만 사후 검사 대신 받는다:
   prepare --rerun (실패 단계 02 의 좌표 · 첫 SCF 승계) · read --relax (다시 돌리기 폴더가 옮겨 온 01 · first_scf_from).
   받을 때마다 폴더에서 다시 내서 증명 파일과 바이트로 같아야 한다 (손으로 쓴 증명 · 낡은 증명 거부).
② 가린 회수 증명 (redaction_proof.txt) — 현행 실행기 (a2c302fd…) 의 <tag>.receipt · <tag>.postcheck OUT_SHA256 은 가림 전 .out 의 sha256 이다.
   회수 블록 v2 (kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md) 가 ibb 에서 가리기 전에 영수증 · 사후 검사 결속 (IN · OUT · PP ·
   RUNTIME) 을 원본과 대조하고 OUT 결속마다 'raw = 원본 sha256 · red = 가린 본 sha256' 을 적는다. 판독은 OUT_SHA256 이 저장소 .out 과
   다를 때만 이 줄을 본다 — raw = 영수증 값 · red = 저장소 파일 · RAW_SHA256SUMS 전수 통과일 때만 받는다 (증명 없으면 오늘처럼 거부).

쓰는 법:
  python3 tools/wad/gb_relax_parent_proofs.py legacy --dir <회수 폴더>            # 증명을 내서 그 폴더에 쓴다 (같은 것이 있으면 그대로 · 다르면 거부)
  python3 tools/wad/gb_relax_parent_proofs.py legacy --dir <회수 폴더> --check    # 쓰지 않고 다시 내서 파일과 같은지만
  python3 tools/wad/gb_relax_parent_proofs.py redaction --dir <회수 폴더>         # 영수증 · 사후 검사의 OUT 결속을 하나씩 (직접 일치 · 가림 증명 · 거부)
  python3 tools/wad/gb_relax_parent_proofs.py --selftest                          # 양성 + 음성 (허용 목록 하나씩 어기기)
  끝 코드: 0 = 통과 · 2 = 거부 (쓴 것 없음) · 3 = redaction --dir 에 볼 영수증 · 사후 검사가 0 개 (판정 아님 · 2026-12-16 리뷰 GL R10)

허용 목록 (① · 하나라도 어기면 증명을 안 낸다):
  · 폴더 = 저장소 안 · 맨 위 보통 파일만 · 이름 = 필수 15 (01 · 02 의 .in · .out · manifest.json · R0.txt · SHA256SUMS · PSEUDO_SHA256 · done.txt ·
    STOPPED.txt · chain.log · r0_gate.txt · collect_402147.txt · sacct_402147.txt · RAW_SHA256SUMS) + 있어도 되는 6 (.err 둘 · gpumem.csv ·
    node.txt · exit_stop.log · running.txt) + 회수 뒤 도구가 쓰는 3 (이 증명 · rerun_ledger.json · stress_ledger.json) — 그 밖 (영수증 · 사후 검사 ·
    오염 표지 · 탐침 · 덜 끝난 기록 · EXIT · pseudo_local) 은 거부.
  · RAW_SHA256SUMS = 회수 블록 꼴 (C 순서 · 중복 없음) · 도구가 나중에 쓰는 3 을 뺀 폴더 파일 전부 · 전부 지금 바이트와 일치.
  · manifest = relax · 이름 010_0.25 · 상태 01_gb_relax (gb · relax) → 02_open_relax (open · relax) 둘 다 여기서 · 다시 돌리기 아님.
  · SHA256SUMS sha256 = efee2118… (승인 검수본) + 그 안의 입력 · manifest · R0.txt 가 지금 바이트와 일치 (02 .in = 봉인 입력).
  · PSEUDO_SHA256 = 정본 바이트 (sha256 c307ced3… = gb_rigid_separation.CANONICAL_PSEUDO_SHA256).
  · done.txt = 'RC=4 WALL_S=S' 한 줄 (4 = 실행기 카드 R1 정지 · 다른 끝 코드 거부 · 리뷰 GL R10) · STOPPED.txt = 'STOP 02_open_relax rc=N (…)' 한 줄 · 같은 N · _verify_parent_stopped 통과.
  · collect_402147.txt = 회수 블록의 8 줄 그대로: JOB=402147 gbrlx010 · 010_0.25 · VERDICT=EXIT_STOP · DONE · STOPPED = 두 파일 줄 ·
    SEAL = efee2118… · PSEUDO_NOW=ok · EXIT_LEFT=없음 (QE 가 EXIT 를 먹고 지운다) · SKIPPED 꼴 (pseudo_local · 링크 (l) · 영수증 · 사후 검사 · 오염 표지 없음).
  · sacct_402147.txt 필수 (없으면 거부 — 잡 폴더 밖 유일한 증인): 머리 줄 · 402147|gbrlx010|FAILED|N:0 한 줄 · 402147.batch|batch|FAILED|N:0 한 줄 ·
    그 밖은 402147.extern|extern|COMPLETED|0:0 하나까지 · JobID 중복 없음 · Elapsed · Start · End 빈칸 없음 (2026-12-16 리뷰 GL R10).
  · chain.log = 시작 01 → 끝 01 (relax) → 시작 02 → 멈춤 02 rc=N 네 줄 (이어 돌리기 · 탐침 · 건너뜀 없음 · 시각 역순 없음).
  · 01 .out 에 'JOB DONE' (멈춤 줄 없음) · 02 .out 에 'Program stopped by user request' 한 번 → 그 뒤 'JOB DONE' 한 번 (EXIT 정지).
  · 01 · 02 .out 의 PP 줄 = 넷 · 이름 = PSEUDO_SHA256 · 원소 ↔ UPF = 봉인 입력의 ATOMIC_SPECIES · 폴더 = ~/work/pseudo (옛 실행기 · 가림 뒤) ·
    MD5 = 정본 MD5 표 (아래) · 'PseudoPot. #' 머리는 빈칸 너그럽게 세어 다 읽혀야 한다.
  · R0 (gb_rigid_separation._r0_state) 통과.

정본 PP MD5 표 (QE 가 실행 때 .out 에 찍는 MD5 — 실행 중 PP 의 증인): 저장소 db/raw/b2o3_bo_stage9_dft_2026_11_20/dft_plan.json 이
  같은 네 파일의 sha256 (= PSEUDO_SHA256 정본) 과 md5 를 짝으로 적었다 · Li · S 는 저장소 UPF (db/inputs/li2s_neb_cellconv_2026_10_09/pseudo)
  로 md5 · sha256 둘 다 재 본다 (selftest) · Cl · P 는 저장소에 UPF 가 없어 그 짝 기록까지만이다.

못 하는 것:
  · 어느 실행기가 돌았는지 폴더에서 확인하지 못한다 — 제출 블록이 고정한 f39bac4b… 는 기록일 뿐 (PP 경로 · 영수증 없음이 옛 실행기 꼴과 맞을 뿐).
  · 실행 중 PP 가 그대로였다는 사후 검사가 없다 — 대신 실행 때 QE 가 찍은 MD5 (두 .out) · 회수 시각 PSEUDO_NOW=ok (실행 뒤) · 제출 블록의
    사전 sha256 대조 (실행 전) 셋으로 둘레만 친다 (MD5 는 sha256 보다 약하다 · 같은 MD5 의 다른 파일을 일부러 만든 경우는 못 가린다).
  · 실행 중 .in 이 그대로였는지 — 지금 .in = 봉인까지만 · 런타임 라이브러리 sha256 은 옛 실행기가 안 적어 모른다.
  · 가림 전 원본 sha256 이 없다 (402147 회수 블록이 안 남겼다) — 회수 블록이 홈 경로만 가렸다고 믿는다.
  · 회수 폴더가 ibb 에서 push 된 그 커밋과 같은지는 git 이 본다 — 이 도구는 폴더 바이트 · RAW_SHA256SUMS 만 본다 (사본 폴더를 RAW 까지
    다시 만들어 넣는 위조는 못 막는다 · 커밋 검토 몫).
  · ② 는 회수 블록 v2 가 그 자리에서 대조했다는 기록을 믿는다 (원본은 ibb 에만 있다) · 가림이 홈 경로 바꾸기뿐이었는지는 다시 못 본다 ·
    받는 키는 OUT_SHA256 하나뿐이다 (IN · PP · RUNTIME 은 가림이 안 바꾼다 — 다르면 오늘처럼 거부) · JOB 줄은 폴더 이름 (<이름>_<번호>) 과만 견준다.
  · 다시 돌리기 발급 한도는 장부 (부모 폴더 rerun_ledger.json · 저장소 공용 장부) 가 지킨다 — 둘 다 지우면 이 도구도 못 막는다
    (리뷰 GL R9: 공용 장부 하나 · 한 사람이 발급 · 새 입력과 rerun_ledger.json 을 같은 커밋에).
  · 402147 밖의 옛 실행기 잡은 받지 않는다 (허용 목록이 잡 번호 · 봉인 · 상태를 박았다).
"""
import argparse
import contextlib
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

LEGACY_PROOF_FILE = "legacy_parent_proof.json"
REDACTION_PROOF_FILE = "redaction_proof.txt"
LEGACY_SCHEMA = "gb_relax legacy-parent proof v1"
REDACTION_SCHEMA = "gb_relax redaction-proof v1"
LEGACY_FAILED_TAG = "02_open_relax"
LEGACY_RC = 4   # 실행기 카드 R1 정지 끝 코드 (402147 done RC=4 · sacct FAILED 4:0) — 다른 끝 코드 (137 = 죽임 등) 는 받지 않는다 (리뷰 GL R10)
LEGACY_CARRIED_TAGS = ("01_gb_relax",)
LEGACY_PP_DIR = "~/work/pseudo"   # 옛 실행기 ESPRESSO_PSEUDO=$HOME/work/pseudo · 회수 블록이 $HOME → ~
OLD_RUNNER_SHA256 = "f39bac4b637808da5c663826e1ce1f3c327d90a8587b194a8de956dd2cf79f79"   # 기록만 (폴더에서 확인 못 함)
CANONICAL_PP_MD5 = {   # dft_plan.json (b2o3 stage 9) 의 sha256 ↔ md5 짝 · Li · S 는 저장소 UPF 로 재 본다
    "P.pbe-n-rrkjus_psl.1.0.0.UPF": "8b930f418f0a4573dca56cd030ffe088",
    "cl_pbe_v1.4.uspp.F.UPF": "fc6f6913ecf08c9257cb748ef0700058",
    "li_pbe_v1.4.uspp.F.UPF": "e912e257baa3777c20ea3d68f190483c",
    "s_pbe_v1.4.uspp.F.UPF": "88d86576ff6df21479756cfb9bdac1df",
}
SACCT_HEADER = "JobID|JobName|State|ExitCode|Elapsed|Start|End"
LEGACY_REQUIRED = ("01_gb_relax.in", "01_gb_relax.out", "02_open_relax.in", "02_open_relax.out", "manifest.json", "R0.txt", "SHA256SUMS",
                   "PSEUDO_SHA256", "done.txt", "STOPPED.txt", "chain.log", "r0_gate.txt", "collect_402147.txt", "sacct_402147.txt",
                   "RAW_SHA256SUMS")
LEGACY_OPTIONAL = ("01_gb_relax.err", "02_open_relax.err", "gpumem.csv", "node.txt", "exit_stop.log", "running.txt")
LATER_WRITTEN = (LEGACY_PROOF_FILE, "rerun_ledger.json", "stress_ledger.json")   # 회수 뒤 도구가 그 폴더에 쓰는 파일 (RAW_SHA256SUMS 밖)
CURRENT_LATER_WRITTEN = ("rerun_ledger.json", "stress_ledger.json")   # 현행 실행기 회수 폴더 — 구 러너 증명은 회수 뒤에도 생기지 않는다 (리뷰 GL R9)
PP_BLOCK_RE = re.compile(r"PseudoPot\. #\s*(\d+) for (\S+)\s+read from file:\n\s*(\S+)\n\s*MD5 check sum: (\S+)")
PP_HEAD_RE = re.compile(r"PseudoPot\.\s*#")   # 머리는 빈칸 너그럽게 센다 — 다 읽혀야 한다 (리뷰 GL R7 · R10)
SPECIES_RE = re.compile(r"[ \t]*([A-Z][a-z]?)[ \t]+[0-9.]+[ \t]+(\S+)[ \t]*")
BOUND_RE = re.compile(r"BOUND ([A-Za-z0-9_.-]+\.(?:receipt|postcheck)) (OUT_SHA256) ([A-Za-z0-9_.-]+\.out) raw=([0-9a-f]{64}) red=([0-9a-f]{64})")
CANNOT_PROVE = [
    "어느 실행기가 돌았는지 — 폴더에 실행기 sha256 이 없다 (제출 블록 고정값 f39bac4b… 는 기록 · PP 경로 ~/work/pseudo 와 영수증 없음이 옛 실행기 꼴과 맞을 뿐)",
    "실행 중 PP 가 그대로였는지 — 사후 검사가 없다 · 실행 때 QE MD5 (두 .out) = 정본 MD5 표 · 회수 시각 PSEUDO_NOW=ok · 제출 블록 사전 대조로 둘레만 친다",
    "실행 중 .in 이 그대로였는지 — 지금 .in = 봉인까지만 · 런타임 라이브러리 sha256 은 옛 실행기가 안 적었다",
    "가림 전 원본 sha256 — 402147 회수 블록이 안 남겼다 (홈 경로만 가렸다고 믿는다)",
    "회수 폴더 = ibb 에서 push 된 커밋인지 — git 검토 몫 (이 증명은 폴더 바이트 · RAW_SHA256SUMS 만 본다)",
]


def _sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def _lines(path):
    """회수 블록이 쓰는 꼴의 줄 목록 — UTF-8 · 끝 줄바꿈 하나 · 빈 줄 · CR 없음 (아니면 None)."""
    try:
        txt = open(path, "rb").read().decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    if not txt.endswith("\n") or "\r" in txt:
        return None
    ls = txt[:-1].split("\n")
    return None if any(not x for x in ls) else ls


def _dumps(proof):
    return (json.dumps(proof, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8")


def raw_sums(d, later=LATER_WRITTEN):
    """RAW_SHA256SUMS 전수 대조 → ({이름: sha256}, None) 또는 (None, 까닭) — 맨 위 보통 파일만 · 회수 뒤 도구가 쓰는 파일 (later) 을 뺀 파일 전부가
    목록에 있고 전부 지금 바이트와 같아야 한다 (회수 뒤 더하거나 바꾼 파일 거부). 현행 실행기 회수 폴더는 later = CURRENT_LATER_WRITTEN (구 러너 증명 빼지 않음)."""
    names = sorted(os.listdir(d))
    for n in names:
        p = os.path.join(d, n)
        if os.path.islink(p) or not os.path.isfile(p):  # RS-01
            return None, f"보통 파일이 아닌 항목 {n} (회수 블록은 맨 위 보통 파일만 가져온다)"
    rl = _lines(os.path.join(d, "RAW_SHA256SUMS")) if "RAW_SHA256SUMS" in names else None
    if rl is None:  # RS-02
        return None, "RAW_SHA256SUMS 없음 또는 꼴 오류"
    listed = {}
    for ln in rl:
        m = re.fullmatch(r"([0-9a-f]{64})  ([A-Za-z0-9_.-]+)", ln)
        if not m or m.group(2) in listed:  # RS-03
            return None, f"RAW_SHA256SUMS 줄 꼴 오류 또는 중복 ({ln[:60]})"
        listed[m.group(2)] = m.group(1)
    if list(listed) != sorted(listed):  # RS-04
        return None, "RAW_SHA256SUMS 가 이름 순 (C) 이 아니다 (회수 블록 꼴 아님)"
    want = set(names) - {"RAW_SHA256SUMS"} - set(later)
    if set(listed) != want:  # RS-05
        return None, (f"RAW_SHA256SUMS 목록 ≠ 폴더 파일 (목록에 없음 {sorted(want - set(listed))} · 폴더에 없음 {sorted(set(listed) - want)}) — "
                      "회수 뒤 더하거나 뺀 파일")
    bad = [n for n, h in listed.items() if _sha(os.path.join(d, n)) != h]
    if bad:  # RS-06
        return None, f"RAW_SHA256SUMS 불일치 {bad} (회수 뒤 바뀐 파일)"
    return listed, None


def pp_blocks(txt):
    """QE 출력의 PP 줄 → [(파일 이름, 폴더, md5, 원소)] · 'PseudoPot. #' 머리 수 (빈칸 너그럽게) 와 다 읽은 블록 수가 다르면 None."""
    bl = PP_BLOCK_RE.findall(txt)
    if len(PP_HEAD_RE.findall(txt)) != len(bl):
        return None
    return [(os.path.basename(p), os.path.dirname(p), m, e) for _, e, p, m in bl]


def species_map(in_txt):
    """입력 ATOMIC_SPECIES → {원소: UPF 파일} (다음 줄부터 꼴이 맞는 줄까지) · 없거나 원소가 겹치면 None."""
    ls = in_txt.split("\n")
    if [x.strip() for x in ls].count("ATOMIC_SPECIES") != 1:
        return None
    sp = {}
    for ln in ls[[x.strip() for x in ls].index("ATOMIC_SPECIES") + 1:]:
        m = SPECIES_RE.fullmatch(ln)
        if not m:
            break
        if m.group(1) in sp:
            return None
        sp[m.group(1)] = m.group(2)
    return sp or None


def derive_legacy(g, d):
    """구 러너 회수 폴더 → (증명 dict, None) 또는 (None, 까닭) — 허용 목록 (머리말) 하나라도 어기면 거부. 쓰지 않는다."""
    d = os.path.abspath(d)
    if not os.path.isdir(d):  # LG-01
        return None, "폴더 없음"
    try:
        rel = g._rel(d, True)
    except ValueError as e:
        return None, str(e)
    names = set(os.listdir(d))
    extra = sorted(names - set(LEGACY_REQUIRED) - set(LEGACY_OPTIONAL) - set(LATER_WRITTEN))
    if extra:  # LG-02
        return None, f"허용 목록 밖 파일 {extra} (영수증 · 사후 검사 · 오염 표지 · 탐침 · 덜 끝난 기록 · EXIT 는 구 러너 부모로 안 받는다)"
    missing = sorted(set(LEGACY_REQUIRED) - names)
    if missing:  # LG-03
        return None, f"필수 파일 없음 {missing} (sacct_402147.txt 가 없으면 잡 폴더 밖 증인이 없다 — 받지 않는다)"
    listed, why = raw_sums(d)
    if listed is None:  # LG-04
        return None, why
    try:
        man = json.loads(open(os.path.join(d, "manifest.json"), encoding="utf-8").read(), object_pairs_hook=g._no_dup_pairs)
    except (OSError, ValueError) as e:
        return None, f"manifest.json 읽기 실패 ({e})"
    if not isinstance(man, dict):
        return None, "manifest.json 꼴 오류"
    # (LG-05 는 뺐다 — manifest 바이트는 아래 LG-06 · LG-07 (승인 봉인 sha256 + 봉인 대조) 이 고정한다: 010_0.25 원 2 상태 · rerun.count 0)
    if listed["SHA256SUMS"] != g.APPROVED_STAGE2_010_SUMS_SHA256:  # LG-06
        return None, f"SHA256SUMS sha256 ≠ 승인 010_0.25 검수본 {g.APPROVED_STAGE2_010_SUMS_SHA256[:8]}…"
    cs = g._check_sums(d, man=man)
    if not cs["pass"]:  # LG-07
        return None, f"입력 · manifest · R0.txt 가 봉인과 다르다 ({cs.get('bad')})"
    ok_pp, why_pp = g._check_pseudo_file(os.path.join(d, "PSEUDO_SHA256"), exact_canonical=True)
    if not ok_pp:  # LG-08
        return None, f"PSEUDO_SHA256 ≠ 정본 ({why_pp})"
    dl = _lines(os.path.join(d, "done.txt"))
    m_d = re.fullmatch(r"RC=([1-9][0-9]*) WALL_S=([0-9]+)", dl[0]) if dl and len(dl) == 1 else None
    if not m_d:  # LG-09
        return None, "done.txt 가 'RC=N WALL_S=S' 한 줄 (N > 0) 이 아니다"
    rc = int(m_d.group(1))
    if rc != LEGACY_RC:  # LG-47
        return None, f"done RC={rc} ≠ RC={LEGACY_RC} (402147 은 실행기 카드 R1 정지 rc={LEGACY_RC} 로 끝났다 — 다른 끝 코드는 EXIT 정지 증명으로 안 받는다)"
    sl = _lines(os.path.join(d, "STOPPED.txt"))
    m_s = re.fullmatch(rf"STOP {LEGACY_FAILED_TAG} rc=([1-9][0-9]*) \((.+)\)", sl[0]) if sl and len(sl) == 1 else None
    if not m_s or int(m_s.group(1)) != rc:  # LG-10
        return None, f"STOPPED.txt 가 'STOP {LEGACY_FAILED_TAG} rc={rc} (…)' 한 줄이 아니다"
    ok_st, why_st = g._verify_parent_stopped(os.path.join(d, "STOPPED.txt"), None, d, man, failed_tag=LEGACY_FAILED_TAG)
    if not ok_st:  # LG-11
        return None, f"실패 중단 기록 검증 실패 ({why_st})"
    cl = _lines(os.path.join(d, "collect_402147.txt"))
    if cl is None or len(cl) != 8:  # LG-12
        return None, "collect_402147.txt 가 회수 블록의 8 줄 꼴이 아니다"
    m_j = re.fullmatch(rf"JOB={g.LEGACY_010_JOB_ID} {g.LEGACY_010_JOB_NAME} · {re.escape(g.LEGACY_010_FACE_NAME)} · 회수 "
                       r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)", cl[0])
    if not m_j:  # LG-13
        return None, f"collect JOB 줄 ≠ {g.LEGACY_010_JOB_ID} {g.LEGACY_010_JOB_NAME} · {g.LEGACY_010_FACE_NAME} ({cl[0][:60]})"
    if cl[1] != "VERDICT=EXIT_STOP":  # LG-14
        return None, f"collect {cl[1]} ≠ VERDICT=EXIT_STOP (EXIT 정지가 아닌 실패는 받지 않는다)"
    if cl[2] != "DONE=" + dl[0] or cl[3] != "STOPPED=" + sl[0]:  # LG-15
        return None, "collect DONE · STOPPED 줄 ≠ done.txt · STOPPED.txt"
    if cl[4] != f"SEAL=SHA256SUMS sha256 {g.APPROVED_STAGE2_010_SUMS_SHA256} · sha256sum -c 통과":  # LG-16
        return None, "collect SEAL 줄 ≠ 승인 봉인 · sha256sum -c 통과"
    if cl[5] != "PSEUDO_NOW=ok (~/work/pseudo · PSEUDO_SHA256 · 회수 시각)":  # LG-17
        return None, f"collect {cl[5].split(' (', 1)[0][:40]} ≠ PSEUDO_NOW=ok (회수 시각 ~/work/pseudo 가 PSEUDO_SHA256 과 달랐다)"
    m_x = re.fullmatch(r"EXIT_LEFT=(없음|(?:[A-Za-z0-9_./-]+\.EXIT )+)", cl[6])
    m_k = re.fullmatch(r"SKIPPED=(없음|(?:[A-Za-z0-9_.-]+\([a-zA-Z]\) )+)", cl[7])
    if not m_x or not m_k or "pseudo_local(" in cl[7]:  # LG-18
        return None, "collect EXIT_LEFT · SKIPPED 줄 꼴 오류 (또는 pseudo_local 이 있었다 = 옛 실행기 폴더 아님)"
    if m_x.group(1) != "없음":  # LG-40
        return None, f"collect {cl[6][:60]} ≠ EXIT_LEFT=없음 (QE 는 EXIT 를 먹고 지운다 — 남은 EXIT 는 받지 않는다)"
    sk = re.findall(r"([A-Za-z0-9_.-]+)\(([a-zA-Z])\) ", m_k.group(1)) if m_k.group(1) != "없음" else []
    if any(t == "l" or n.endswith((".tainted", ".receipt", ".postcheck")) for n, t in sk):  # LG-41
        return None, f"collect SKIPPED 에 링크 (l) · 영수증 · 사후 검사 · 오염 표지 ({cl[7][:80]}) — 옛 실행기 폴더 꼴이 아니다"
    sa = _lines(os.path.join(d, "sacct_402147.txt"))
    rows = [r.split("|") for r in sa[1:]] if sa and sa[0] == SACCT_HEADER else None
    if rows is None or any(len(r) != 7 for r in rows):  # LG-19
        return None, "sacct_402147.txt 머리 줄 · 칸 수 꼴 오류"
    if len({r[0] for r in rows}) != len(rows):  # LG-42
        return None, "sacct JobID 중복 (같은 잡 · 하위 단계 줄이 둘)"
    if any(not r[4] or not r[5] or not r[6] for r in rows):  # LG-43
        return None, "sacct Elapsed · Start · End 빈칸 (끝난 잡 기록이 아니다)"
    jid = g.LEGACY_010_JOB_ID
    job = [r for r in rows if r[0] == jid]
    batch = [r for r in rows if r[0] == jid + ".batch"]
    other = [r for r in rows if r[0] not in (jid, jid + ".batch")]
    if len(job) != 1 or job[0][1:4] != [g.LEGACY_010_JOB_NAME, "FAILED", f"{rc}:0"]:  # LG-20
        return None, f"sacct 잡 줄 ≠ {jid}|{g.LEGACY_010_JOB_NAME}|FAILED|{rc}:0 (done RC={rc} 와 맞는 Slurm 기록이 아니다)"
    if len(batch) != 1 or batch[0][1:4] != ["batch", "FAILED", f"{rc}:0"]:  # LG-21
        return None, f"sacct {jid}.batch 줄 ≠ batch|FAILED|{rc}:0"
    if any(r[:4] != [f"{jid}.extern", "extern", "COMPLETED", "0:0"] for r in other):  # LG-22
        return None, f"sacct 에 다른 잡 번호 또는 {jid}.extern|extern|COMPLETED|0:0 아닌 하위 단계가 있다 (옛 실행기는 srun 단계가 없다)"
    ch = _lines(os.path.join(d, "chain.log"))
    ts_ = r"\[(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)\] "
    pats = [ts_ + r"시작 01_gb_relax \(gpumem 줄 \d+\)", ts_ + r"끝 01_gb_relax \(relax · gpumem 줄 \d+\)",
            ts_ + r"시작 02_open_relax \(gpumem 줄 \d+\)", ts_ + rf"멈춤 02_open_relax rc={rc}"]
    ms = [re.fullmatch(p, x) for p, x in zip(pats, ch)] if ch and len(ch) == 4 else []
    if len(ms) != 4 or not all(ms):  # LG-23
        return None, f"chain.log 가 '시작 01 → 끝 01 → 시작 02 → 멈춤 02 rc={rc}' 네 줄이 아니다 (이어 돌리기 · 탐침 · 건너뜀은 받지 않는다)"
    if [m.group(1) for m in ms] != sorted(m.group(1) for m in ms):  # LG-24
        return None, "chain.log 시각 역순"
    o2 = open(os.path.join(d, "02_open_relax.out"), encoding="utf-8", errors="replace").read()
    if "Program stopped by user request" not in o2 or "JOB DONE" not in o2:  # LG-25
        return None, "02_open_relax.out 에 'Program stopped by user request' + 'JOB DONE' (EXIT 정지) 이 없다"
    if o2.count("Program stopped by user request") != 1 or o2.count("JOB DONE") != 1 or o2.index("Program stopped by user request") > o2.index("JOB DONE"):  # LG-45
        return None, "02_open_relax.out 의 'Program stopped by user request' → 'JOB DONE' 이 한 번씩 그 차례가 아니다"
    o1 = open(os.path.join(d, "01_gb_relax.out"), encoding="utf-8", errors="replace").read()
    if o1.count("JOB DONE") != 1 or "Program stopped by user request" in o1:  # LG-46
        return None, "01_gb_relax.out 이 'JOB DONE' 한 번으로 끝난 출력이 아니다 (멈춤 줄 · 끝 줄 없음)"
    for t in ("01_gb_relax", "02_open_relax"):
        bl = pp_blocks(open(os.path.join(d, t + ".out"), encoding="utf-8", errors="replace").read())
        if bl is None or sorted(b[0] for b in bl) != sorted(g.PSEUDO_SHA256) or {b[1] for b in bl} != {LEGACY_PP_DIR}:  # LG-26
            return None, f"{t}.out PP 줄 ≠ 정본 네 파일 · 폴더 {LEGACY_PP_DIR} (옛 실행기 꼴 아님)"
        if {b[0]: b[2] for b in bl} != CANONICAL_PP_MD5:  # LG-27
            return None, f"{t}.out PP MD5 ≠ 정본 MD5 표 (실행 때 읽은 PP 가 정본이 아니다)"
        sp = species_map(open(os.path.join(d, t + ".in"), encoding="utf-8", errors="replace").read())
        if sp is None or {b[3]: b[0] for b in bl} != sp:  # LG-44
            return None, f"{t}.out PP 원소 ↔ UPF ≠ 봉인 입력 ATOMIC_SPECIES (원소마다 그 UPF 를 읽었어야 한다)"
    r0 = g._r0_state(d, man)
    if r0.get("pass") is not True:  # LG-28
        return None, f"R0 게이트 미통과 ({r0.get('note') or r0.get('result')})"
    proof = {
        "schema": LEGACY_SCHEMA,
        "dir": rel,
        "job": {"id": jid, "name": g.LEGACY_010_JOB_NAME, "face": g.LEGACY_010_FACE_NAME},
        "failed_tag": LEGACY_FAILED_TAG,
        "carried_tags": list(LEGACY_CARRIED_TAGS),
        "done": {"rc": rc, "line": dl[0]},
        "stopped_line": sl[0],
        "seal_sha256": g.APPROVED_STAGE2_010_SUMS_SHA256,
        "pseudo_sha256": g.CANONICAL_PSEUDO_SHA256,
        "pp": {"dir": LEGACY_PP_DIR, "md5": dict(CANONICAL_PP_MD5)},
        "collect": {"collected_utc": m_j.group(1), "verdict": "EXIT_STOP", "pseudo_now": "ok",
                    "exit_left": m_x.group(1), "skipped": m_k.group(1)},
        "sacct": {"job": "|".join(job[0][:4]), "batch": "|".join(batch[0][:4]), "other_steps": ["|".join(r[:4]) for r in other]},
        "chain": [m.group(0) for m in ms],
        "files_sha256": listed,
        "raw_sha256sums_sha256": _sha(os.path.join(d, "RAW_SHA256SUMS")),
        "runner_recorded_not_verified": OLD_RUNNER_SHA256,
        "rule": ("구 러너 (영수증 · 사후 검사 없음) 부모 402147 전용 — gb_rigid_separation.py 가 사후 검사 (02_open_relax.postcheck) 대신 받는다 · "
                 "받을 때마다 이 폴더에서 다시 내서 바이트로 같아야 한다 · 손으로 만든 .postcheck · .receipt 는 이 폴더에서 거부"),
        "cannot_prove": CANNOT_PROVE,
    }
    return proof, None


def _matching_proof(g, d):
    proof, why = derive_legacy(g, d)
    if proof is None:
        return None, why
    p = os.path.join(d, LEGACY_PROOF_FILE)
    if os.path.islink(p) or not os.path.isfile(p):  # LG-29
        return None, f"{LEGACY_PROOF_FILE} 없음 (legacy --dir 로 낸다)"
    if open(p, "rb").read() != _dumps(proof):  # LG-30
        return None, f"{LEGACY_PROOF_FILE} ≠ 지금 폴더에서 다시 낸 증명 (손으로 고쳤거나 폴더가 바뀌었다)"
    return proof, None


def _same_file(a, b):
    return os.path.realpath(a) == os.path.realpath(b)


def legacy_failed_step_ok(g, d, tag, in_path, out_path, done_rc=None, expected_pp_sha=None):
    """실패 단계 사후 검사 대신 — 그 폴더의 구 러너 증명이 다시 내도 같고 단계 · 입출력 · done RC · PP 목록이 증명과 맞을 때만 (True, None)."""
    proof, why = _matching_proof(g, d)
    if proof is None:
        return False, why
    if tag != proof["failed_tag"]:  # LG-31
        return False, f"{tag} ≠ 증명의 실패 단계 {proof['failed_tag']}"
    if not _same_file(in_path, os.path.join(d, tag + ".in")) or not _same_file(out_path, os.path.join(d, tag + ".out")):  # LG-32
        return False, "실패 단계 입출력이 증명 폴더의 그 단계 파일이 아니다"
    if done_rc != proof["done"]["rc"]:  # LG-33
        return False, f"done RC={done_rc} ≠ 증명 RC={proof['done']['rc']}"
    if expected_pp_sha is not None and expected_pp_sha != proof["pseudo_sha256"]:  # LG-34
        return False, "PSEUDO_SHA256 ≠ 증명의 정본 PP 목록"
    return True, None


def legacy_carried_step_ok(g, cdir, ct, cin, cout, pp_sha=None, child_man=None):
    """다시 돌리기 폴더가 옮겨 온 상태 (영수증 대신) — 구 러너 증명 · 옮겨 온 단계 · 입출력 · PP · 자식 manifest (rerun.of · 이름) · 부모 STOP 이 맞을 때만."""
    proof, why = _matching_proof(g, cdir)
    if proof is None:
        return False, why
    if ct not in proof["carried_tags"]:  # LG-35
        return False, f"{ct} 는 증명의 성공 단계 {proof['carried_tags']} 가 아니다"
    if not _same_file(cin, os.path.join(cdir, ct + ".in")) or not _same_file(cout, os.path.join(cdir, ct + ".out")):  # LG-36
        return False, "옮겨 온 입출력이 증명 폴더의 그 단계 파일이 아니다"
    if pp_sha != proof["pseudo_sha256"]:  # LG-37
        return False, "자식 PSEUDO_SHA256 없음 또는 ≠ 증명의 정본 PP 목록"
    rof = ((child_man.get("rerun") or {}).get("of") or {}) if isinstance(child_man, dict) else {}
    if (not isinstance(child_man, dict) or rof.get("manifest_sha256") != proof["files_sha256"]["manifest.json"]
            or os.path.normpath(str(rof.get("dir"))) != os.path.normpath(proof["dir"]) or child_man.get("name") != proof["job"]["face"]):  # LG-38
        return False, "자식 manifest 없음 또는 rerun.of (dir · manifest_sha256) · 이름 ≠ 증명 부모"
    cman = json.loads(open(os.path.join(cdir, "manifest.json"), encoding="utf-8").read())
    ok_st, why_st = g._verify_parent_stopped(os.path.join(cdir, "STOPPED.txt"), ct, cdir, cman, child_man=child_man)
    if not ok_st:  # LG-39
        return False, f"부모 STOP 대조 실패 ({why_st})"
    return True, None


def read_redaction(d):
    """redaction_proof.txt → ({(영수증, .out): (raw, red)}, None) 또는 (None, 까닭) — 꼴 · RAW_SHA256SUMS 전수 (증명도 폴더 파일이라 RS-05 가
    목록 안을 요구한다 — 회수 뒤 더한 증명은 거기서 걸린다)."""
    p = os.path.join(d, REDACTION_PROOF_FILE)
    if os.path.islink(p) or not os.path.isfile(p):  # RD-01
        return None, "가린 회수 증명 (redaction_proof.txt) 없음"
    ls = _lines(p)
    if not ls or len(ls) < 3 or ls[0] != f"SCHEMA={REDACTION_SCHEMA}" or not re.fullmatch(r"JOB=[0-9]+ [A-Za-z0-9_.-]+", ls[1]):  # RD-02
        return None, "redaction_proof.txt 머리 꼴 오류 (SCHEMA · JOB · BOUND 줄)"
    bound = {}
    for ln in ls[2:]:
        m = BOUND_RE.fullmatch(ln)
        if not m or (m.group(1), m.group(3)) in bound:  # RD-03
            return None, f"redaction_proof.txt 줄 꼴 오류 또는 중복 ({ln[:60]})"
        bound[(m.group(1), m.group(3))] = (m.group(4), m.group(5))
    listed, why = raw_sums(d, later=CURRENT_LATER_WRITTEN)
    if listed is None:  # RD-04
        return None, why
    jid, jname = ls[1][4:].split(" ", 1)
    if f"{jname}_{jid}" != os.path.basename(os.path.abspath(d)):  # RD-10
        return None, f"redaction_proof.txt {ls[1]} ≠ 폴더 이름 {os.path.basename(os.path.abspath(d))} (회수 블록은 <이름>_<번호> 폴더에 그 잡 증명을 쓴다)"
    return bound, None


def redaction_accepts(g, d, rec, key, target, recorded):
    """<rec> 의 <key> (OUT_SHA256 만) 가 저장소 <target> 과 다를 때 — 증명 줄 raw = 영수증 값 · red = 저장소 파일이면 (True, None)."""
    if key != "OUT_SHA256":  # RD-06
        return False, f"가린 회수 증명은 OUT_SHA256 만 받는다 ({key})"
    bound, why = read_redaction(d)
    if bound is None:
        return False, why
    tp = os.path.join(d, target)
    if (rec, target) not in bound or not os.path.isfile(os.path.join(d, rec)) or not os.path.isfile(tp):  # RD-07
        return False, f"{rec} → {target} 결속 줄 없음"
    raw, red = bound[(rec, target)]
    if raw == red:  # RD-11
        return False, f"증명 원본 sha256 = 가린 본 sha256 ({rec} → {target}) — 가림이 바꾼 게 없는 결속 줄은 받지 않는다"
    if raw != recorded:  # RD-08
        return False, f"증명 원본 sha256 ≠ {rec} 의 {key}"
    if red != g._sha_file(tp):  # RD-09
        return False, f"증명 가린 본 sha256 ≠ 저장소 {target}"
    return True, None


def _rec_kv(path):
    kv = {}
    for ln in open(path, encoding="utf-8", errors="replace").read().splitlines():
        if "=" in ln:
            k, v = ln.split("=", 1)
            kv.setdefault(k.strip(), v.strip())
    return kv


def check_redaction_folder(g, d):
    """폴더의 영수증 · 사후 검사마다 OUT 결속 → [(영수증, '직접 일치' | '가림 증명' | '거부: …')] — STEP = 파일 이름 줄기 ·
    대상 .out 의 실제 경로가 이 폴더 안일 때만 본다 (리뷰 GL R10 · 경로 탈출 거부)."""
    out = []
    for fn in sorted(os.listdir(d)):
        if not (fn.endswith(".receipt") or fn.endswith(".postcheck")):
            continue
        kv = _rec_kv(os.path.join(d, fn))
        if kv.get("STEP") != fn.rsplit(".", 1)[0]:  # RD-12
            out.append((fn, f"거부: STEP={kv.get('STEP', '')[:40]} ≠ 파일 이름 {fn.rsplit('.', 1)[0]}"))
            continue
        tgt = f"{kv['STEP']}.out"
        tp = os.path.join(d, tgt)
        if os.path.lexists(tp) and os.path.dirname(os.path.realpath(tp)) != os.path.realpath(d):  # RD-13
            out.append((fn, f"거부: {tgt} 의 실제 경로가 폴더 밖"))
            continue
        if os.path.isfile(tp) and kv.get("OUT_SHA256") == g._sha_file(tp):
            out.append((fn, "직접 일치"))
            continue
        ok, why = redaction_accepts(g, d, fn, "OUT_SHA256", tgt, kv.get("OUT_SHA256"))
        out.append((fn, "가림 증명" if ok else f"거부: {why}"))
    return out


def write_legacy(g, d, check=False):
    """legacy --dir — (끝 코드, 줄 목록). check = True 면 쓰지 않는다."""
    proof, why = derive_legacy(g, d)
    if proof is None:
        return 2, [f"⛔ 구 러너 부모 증명 거부 — {why} (쓴 것 없음)"]
    p = os.path.join(d, LEGACY_PROOF_FILE)
    body = _dumps(proof)
    head = [f"  잡 {proof['job']['id']} {proof['job']['name']} · {proof['job']['face']} · 실패 단계 {proof['failed_tag']} rc={proof['done']['rc']} · "
            f"성공 단계 {', '.join(proof['carried_tags'])}",
            f"  sacct {proof['sacct']['job']} · {proof['sacct']['batch']} · 회수 {proof['collect']['collected_utc']} · PSEUDO_NOW ok",
            f"  PP {LEGACY_PP_DIR} · MD5 = 정본 표 (두 .out) · 봉인 {proof['seal_sha256'][:8]}… · RAW_SHA256SUMS 전수 통과"]
    if os.path.lexists(p):
        if not os.path.isfile(p) or os.path.islink(p) or open(p, "rb").read() != body:
            return 2, head + [f"⛔ {LEGACY_PROOF_FILE} 가 있는데 지금 다시 낸 것과 다르다 — 덮지 않는다 (어느 쪽이 맞는지 사람이 본다 · 쓴 것 없음)"]
        return 0, head + [f"✅ {LEGACY_PROOF_FILE} = 다시 낸 증명 (sha256 {hashlib.sha256(body).hexdigest()[:12]}…)"]
    if check:
        return 2, head + [f"⛔ {LEGACY_PROOF_FILE} 없음 (--check 는 쓰지 않는다)"]
    fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    with os.fdopen(fd, "wb") as fh:
        fh.write(body)
    return 0, head + [f"✅ {LEGACY_PROOF_FILE} 씀 (sha256 {hashlib.sha256(body).hexdigest()[:12]}…) — 회수 폴더와 같은 커밋에 넣는다"]


def _load_g():
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import gb_rigid_separation as g  # noqa: E402
    return g


# ── selftest ────────────────────────────────────────────────────────────────────────────────────────────────────────
def _fake_out(name, pp_dir, md5=None, exit_stop=False):
    md5 = md5 or CANONICAL_PP_MD5
    pp = "".join(f"     PseudoPot. # {i + 1} for {e:<2s} read from file:\n     {pp_dir}/{u}\n     MD5 check sum: {md5[u]}\n"
                 f"     Pseudo is Ultrasoft, Zval =  1.0\n\n"
                 for i, (e, u) in enumerate([("Cl", "cl_pbe_v1.4.uspp.F.UPF"), ("Li", "li_pbe_v1.4.uspp.F.UPF"),
                                             ("P", "P.pbe-n-rrkjus_psl.1.0.0.UPF"), ("S", "s_pbe_v1.4.uspp.F.UPF")]))
    tail = "     Program stopped by user request\n\n   JOB DONE.\n" if exit_stop else "     bfgs converged in   3 scf cycles\n   JOB DONE.\n"
    return f"     Program PWSCF v.7.4.1 starts\n     Reading input from {name}.in\n\n{pp}{tail}"


def _write(p, txt):
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(txt)


def _reraw(d):
    names = sorted(n for n in os.listdir(d) if n not in ("RAW_SHA256SUMS",) + LATER_WRITTEN)
    _write(os.path.join(d, "RAW_SHA256SUMS"), "".join(f"{_sha(os.path.join(d, n))}  {n}\n" for n in names))


def _legacy_fixture(g, root, rc=4):
    """회수 블록이 만드는 꼴의 402147 폴더 (진짜 봉인 입력 + 짧은 가짜 출력)."""
    src = os.path.join(g._repo_root(), "db", "inputs", "dem_req03_gb_relax_2026_12_08", "010_0.25")
    d = os.path.join(root, "db", "raw", "st", "gbrlx010_402147")
    os.makedirs(d)
    for f in ("01_gb_relax.in", "02_open_relax.in", "manifest.json", "R0.txt", "SHA256SUMS", "PSEUDO_SHA256"):
        shutil.copy(os.path.join(src, f), d)
    _write(os.path.join(d, "01_gb_relax.out"), _fake_out("01_gb_relax", LEGACY_PP_DIR))
    _write(os.path.join(d, "02_open_relax.out"), _fake_out("02_open_relax", LEGACY_PP_DIR, exit_stop=True))
    _write(os.path.join(d, "01_gb_relax.err"), "")
    _write(os.path.join(d, "done.txt"), f"RC={rc} WALL_S=518377\n")
    stop = f"STOP 02_open_relax rc={rc} (bfgs converged 없음 — 카드 R1 · 뒤 단계는 안 돌린다)"
    _write(os.path.join(d, "STOPPED.txt"), stop + "\n")
    _write(os.path.join(d, "chain.log"), "[2026-12-09 19:55:31] 시작 01_gb_relax (gpumem 줄 0)\n[2026-12-11 08:12:40] 끝 01_gb_relax (relax · gpumem 줄 9)\n"
                                         f"[2026-12-11 08:12:40] 시작 02_open_relax (gpumem 줄 9)\n[2026-12-15 19:41:33] 멈춤 02_open_relax rc={rc}\n")
    _write(os.path.join(d, "gpumem.csv"), "0, 15872\n1, 15790\n2, 15801\n")
    _write(os.path.join(d, "r0_gate.txt"), "NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=탐침 잡 401922 · r0-fill: r0_probe.txt sha256 233dd2eab450\n")
    _write(os.path.join(d, "collect_402147.txt"), "\n".join([
        "JOB=402147 gbrlx010 · 010_0.25 · 회수 2026-12-15T11:00:00Z", "VERDICT=EXIT_STOP", f"DONE=RC={rc} WALL_S=518377", f"STOPPED={stop}",
        f"SEAL=SHA256SUMS sha256 {g.APPROVED_STAGE2_010_SUMS_SHA256} · sha256sum -c 통과",
        "PSEUDO_NOW=ok (~/work/pseudo · PSEUDO_SHA256 · 회수 시각)", "EXIT_LEFT=없음", "SKIPPED=tmp_02_open_relax(d) "]) + "\n")
    _write(os.path.join(d, "sacct_402147.txt"), "\n".join([
        SACCT_HEADER, f"402147|gbrlx010|FAILED|{rc}:0|5-23:46:11|2026-12-09T19:55:22|2026-12-15T19:41:33",
        f"402147.batch|batch|FAILED|{rc}:0|5-23:46:11|2026-12-09T19:55:22|2026-12-15T19:41:33",
        "402147.extern|extern|COMPLETED|0:0|5-23:46:11|2026-12-09T19:55:22|2026-12-15T19:41:33"]) + "\n")
    _reraw(d)
    return d


def _edit(p, old, new):
    t = open(p, encoding="utf-8").read()
    assert t.count(old) >= 1, (p, old)
    _write(p, t.replace(old, new))


def selftest():
    g = _load_g()
    ok = bad = 0

    def chk(name, cond):
        nonlocal ok, bad
        if cond:
            ok += 1
        else:
            bad += 1
            print("  ✗", name)

    real_root = g._repo_root()
    # 정본 MD5 표 — Li · S 는 저장소 UPF 로 md5 · sha256 둘 다 · 넷 다 dft_plan.json 짝 기록과
    upf = os.path.join(real_root, "db", "inputs", "li2s_neb_cellconv_2026_10_09", "pseudo")
    for u in ("li_pbe_v1.4.uspp.F.UPF", "s_pbe_v1.4.uspp.F.UPF"):
        b = open(os.path.join(upf, u), "rb").read()
        chk(f"MD5 표 {u} = 저장소 UPF md5 · 그 UPF sha256 = 정본", hashlib.md5(b).hexdigest() == CANONICAL_PP_MD5[u]
            and hashlib.sha256(b).hexdigest() == g.PSEUDO_SHA256[u])
    plan = os.path.join(real_root, "db", "raw", "b2o3_bo_stage9_dft_2026_11_20", "dft_plan.json")
    files = (json.load(open(plan, encoding="utf-8")).get("pseudo") or {}).get("files") or {}
    pairs = {v.get("file"): (v.get("sha256"), v.get("md5")) for v in files.values() if isinstance(v, dict)}
    chk("MD5 표 넷 = dft_plan.json 의 sha256 ↔ md5 짝 (sha256 = 정본 PSEUDO_SHA256)",
        all(pairs.get(u) == (g.PSEUDO_SHA256[u], m) for u, m in CANONICAL_PP_MD5.items()))
    probe = os.path.join(real_root, "db", "raw", "dem_req03_gb_relax_r0probe_2026_12_09", "r0p010_401922", "02_open_relax.probe.out")
    bl = pp_blocks(open(probe, encoding="utf-8", errors="replace").read())
    chk("실물 QE 출력 (R0 탐침 401922 · 옛 실행기) PP 줄 = 넷 · ~/work/pseudo · 정본 MD5", bl is not None and len(bl) == 4
        and {b[1] for b in bl} == {LEGACY_PP_DIR} and {b[0]: b[2] for b in bl} == CANONICAL_PP_MD5)

    real_in = open(os.path.join(real_root, "db", "inputs", "dem_req03_gb_relax_2026_12_08", "010_0.25", "02_open_relax.in"), encoding="utf-8").read()
    chk("species_map 실물 봉인 입력 = 네 원소 ↔ 정본 UPF", species_map(real_in) == {"Cl": "cl_pbe_v1.4.uspp.F.UPF", "Li": "li_pbe_v1.4.uspp.F.UPF",
                                                                          "P": "P.pbe-n-rrkjus_psl.1.0.0.UPF", "S": "s_pbe_v1.4.uspp.F.UPF"})
    chk("species_map 음성 — 블록 없음 · 둘 · 원소 겹침 · 빈 블록 → None",
        species_map(real_in.replace("ATOMIC_SPECIES", "ATOMIC_SPECIEZ")) is None
        and species_map(real_in + "ATOMIC_SPECIES\n  Li 6.94 li.UPF\n") is None
        and species_map(real_in.replace("  Li ", "  Cl ", 1)) is None
        and species_map("ATOMIC_SPECIES\nATOMIC_POSITIONS crystal\n") is None)
    chk("pp_blocks 음성 — 머리 빈칸 둘 (PseudoPot.  #) 블록은 셈에 들고 읽히지 않으면 None",
        pp_blocks("     PseudoPot.  # 1 for Li read from file:\n     /x/li.UPF\n     MD5 check sum: ab\n") is None
        and pp_blocks("     PseudoPot. # 1 for Li read from file:\n     /x/li.UPF\n     MD5 check sum: ab\n") == [("li.UPF", "/x", "ab", "Li")])

    T = tempfile.mkdtemp(prefix="gbproofs_st_")
    orig_root = g._repo_root
    try:
        g._repo_root = lambda: T
        os.makedirs(os.path.join(T, "db", "inputs", "dem_req03_gb_relax_2026_12_08"))
        shutil.copytree(os.path.join(real_root, "db", "inputs", "dem_req03_gb_relax_2026_12_08", "010_0.25"),
                        os.path.join(T, "db", "inputs", "dem_req03_gb_relax_2026_12_08", "010_0.25"))
        d = _legacy_fixture(g, T)
        pr, why = derive_legacy(g, d)
        chk(f"양성 — 증명을 낸다 ({why})", pr is not None and pr["done"]["rc"] == 4 and pr["failed_tag"] == "02_open_relax")
        rc0, msg0 = write_legacy(g, d, check=True)
        chk("양성 — --check 는 증명 파일이 없으면 거부 · 안 쓴다", rc0 == 2 and not os.path.exists(os.path.join(d, LEGACY_PROOF_FILE)))
        rc1, msg1 = write_legacy(g, d)
        chk("양성 — 쓰고 · 다시 내도 같다 (결정적)", rc1 == 0 and write_legacy(g, d)[0] == 0 and write_legacy(g, d, check=True)[0] == 0)
        ip, op = os.path.join(d, "02_open_relax.in"), os.path.join(d, "02_open_relax.out")
        c_in, c_out = os.path.join(d, "01_gb_relax.in"), os.path.join(d, "01_gb_relax.out")
        chk("양성 — 실패 단계 받음", legacy_failed_step_ok(g, d, "02_open_relax", ip, op, 4, g.CANONICAL_PSEUDO_SHA256) == (True, None))
        chk("음성 — 다른 단계 · 그 단계 파일 (LG-31)", "≠ 증명의 실패 단계" in (legacy_failed_step_ok(g, d, "01_gb_relax", c_in, c_out, 4)[1] or ""))
        chk("음성 — 폴더 없음 (LG-01)", derive_legacy(g, os.path.join(T, "db", "raw", "st", "nope")) == (None, "폴더 없음"))
        chk("음성 — 다른 입력 파일 (LG-32)", "입출력" in (legacy_failed_step_ok(g, d, "02_open_relax", os.path.join(d, "01_gb_relax.in"), op, 4)[1] or ""))
        chk("음성 — done RC 다름 · 없음 (LG-33)", all("done RC" in (legacy_failed_step_ok(g, d, "02_open_relax", ip, op, x)[1] or "") for x in (3, None)))
        chk("음성 — PP 목록 다름 (LG-34)", "PSEUDO_SHA256" in (legacy_failed_step_ok(g, d, "02_open_relax", ip, op, 4, "0" * 64)[1] or ""))
        child = {"name": "010_0.25", "rerun": {"of": {"dir": g._rel(d, True), "manifest_sha256": _sha(os.path.join(d, "manifest.json"))}},
                 "states": [{"tag": "01_gb_relax", "run": "carried"}, {"tag": "02_open_relax_r1", "rerun_of": {"tag": "02_open_relax"}}]}
        chk("양성 — 옮겨 온 01 받음", legacy_carried_step_ok(g, d, "01_gb_relax", c_in, c_out, g.CANONICAL_PSEUDO_SHA256, child) == (True, None))
        bad_child = json.loads(json.dumps(child))
        bad_child["rerun"]["of"]["manifest_sha256"] = "0" * 64
        other_child = json.loads(json.dumps(child))
        other_child["states"][1]["rerun_of"]["tag"] = "01_gb_relax"
        dir_child = json.loads(json.dumps(child))
        dir_child["rerun"]["of"]["dir"] = "db/raw/st/elsewhere"
        cp = g.CANONICAL_PSEUDO_SHA256
        chk("음성 — 옮겨 온 단계가 02 (LG-35)", "성공 단계" in (legacy_carried_step_ok(g, d, "02_open_relax", ip, op, cp, child)[1] or ""))
        chk("음성 — 옮겨 온 입출력이 다른 파일 (LG-36)", "그 단계 파일" in (legacy_carried_step_ok(g, d, "01_gb_relax", ip, c_out, cp, child)[1] or ""))
        chk("음성 — 자식 PP 다름 · 없음 (LG-37)", all("PSEUDO_SHA256" in (legacy_carried_step_ok(g, d, "01_gb_relax", c_in, c_out, x, child)[1] or "")
                                                   for x in ("1" * 64, None)))
        chk("음성 — 자식 manifest 없음 · rerun.of sha · dir 다름 (LG-38)", all("rerun.of" in (legacy_carried_step_ok(g, d, "01_gb_relax", c_in, c_out, cp, x)[1] or "")
                                                                            for x in (None, bad_child, dir_child)))
        chk("음성 — 자식 재시도 대상 ≠ 부모 STOP 단계 (LG-39)", "STOP" in (legacy_carried_step_ok(g, d, "01_gb_relax", c_in, c_out, cp, other_child)[1] or ""))
        pp = os.path.join(d, LEGACY_PROOF_FILE)
        body = open(pp, "rb").read()
        _write(pp, body.decode("utf-8").replace('"rc": 4', '"rc": 5'))
        chk("음성 — 손으로 고친 증명 거부 (LG-30)", "다시 낸 증명" in (legacy_failed_step_ok(g, d, "02_open_relax", ip, op, 4)[1] or ""))
        os.unlink(pp)
        chk("음성 — 증명 파일 없음 거부 (LG-29)", "없음" in (legacy_failed_step_ok(g, d, "02_open_relax", ip, op, 4)[1] or ""))
        open(pp, "wb").write(body)
        # 허용 목록 하나씩 어기기 — 사본마다 RAW 를 다시 만들어 그 검사만 걸리게 (RS · LG 앞 검사가 먼저 걸리지 않게)
        negs = [
            ("LG-02 영수증 더함", lambda x: _write(os.path.join(x, "02_open_relax.postcheck"), "STEP=02_open_relax\n"), True, "허용 목록 밖"),
            ("LG-02 EXIT 파일", lambda x: _write(os.path.join(x, "02_open_relax.EXIT"), ""), True, "허용 목록 밖"),
            ("LG-03 sacct 없음", lambda x: os.unlink(os.path.join(x, "sacct_402147.txt")), True, "필수 파일 없음"),
            ("LG-03 collect 없음", lambda x: os.unlink(os.path.join(x, "collect_402147.txt")), True, "필수 파일 없음"),
            ("RS-05 RAW 밖 파일", lambda x: _write(os.path.join(x, "node.txt"), "gpu03\n"), False, "목록에 없음"),
            ("RS-06 회수 뒤 바뀐 파일", lambda x: _edit(os.path.join(x, "02_open_relax.out"), "JOB DONE", "JOB  DONE"), False, "RAW_SHA256SUMS 불일치"),
            ("RS-04 RAW 순서", lambda x: _write(os.path.join(x, "RAW_SHA256SUMS"), "".join(sorted(open(os.path.join(x, "RAW_SHA256SUMS")).readlines(), reverse=True))), False, "이름 순"),
            ("RS-01 심볼릭 링크 (같은 내용 · RAW 그대로)", lambda x: (_write(os.path.join(T, "outside.err"), ""), os.unlink(os.path.join(x, "01_gb_relax.err")),
                                                                os.symlink(os.path.join(T, "outside.err"), os.path.join(x, "01_gb_relax.err"))), False, "보통 파일이 아닌"),
            ("RS-02 RAW CRLF", lambda x: open(os.path.join(x, "RAW_SHA256SUMS"), "wb").write(open(os.path.join(x, "RAW_SHA256SUMS"), "rb").read().replace(b"\n", b"\r\n")), False, "꼴 오류"),
            ("RS-03 RAW 중복 줄", lambda x: _write(os.path.join(x, "RAW_SHA256SUMS"), (lambda ls: ls[0] + ls[0] + "".join(ls[1:]))(open(os.path.join(x, "RAW_SHA256SUMS")).readlines())), False, "중복"),
            ("LG-07 manifest 바뀜 (봉인 고정)", lambda x: _edit(os.path.join(x, "manifest.json"), '"count": 0', '"count": 1'), True, "봉인과 다르다"),
            ("LG-06 다른 봉인", lambda x: _write(os.path.join(x, "SHA256SUMS"), open(os.path.join(x, "SHA256SUMS")).read() + "\n"), True, "승인 010_0.25"),
            ("LG-07 입력 바뀜", lambda x: _edit(os.path.join(x, "02_open_relax.in"), "mixing_beta", "mixing_beta "), True, "봉인과 다르다"),
            ("LG-08 PP 목록", lambda x: _write(os.path.join(x, "PSEUDO_SHA256"), open(os.path.join(x, "PSEUDO_SHA256")).read() + "# x\n"), True, "정본"),
            ("LG-09 done RC=0", lambda x: _write(os.path.join(x, "done.txt"), "RC=0 WALL_S=1\n"), True, "done.txt"),
            ("LG-10 STOPPED 01", lambda x: _edit(os.path.join(x, "STOPPED.txt"), "STOP 02_open_relax", "STOP 01_gb_relax"), True, "STOPPED.txt"),
            ("LG-10 STOPPED rc 다름", lambda x: _edit(os.path.join(x, "STOPPED.txt"), "rc=4", "rc=5"), True, "STOPPED.txt"),
            ("LG-10 STOPPED rc 없음 (collect 도 맞춤)", lambda x: (_edit(os.path.join(x, "STOPPED.txt"), "rc=4 (", "("), _edit(os.path.join(x, "collect_402147.txt"), "STOPPED=STOP 02_open_relax rc=4 (", "STOPPED=STOP 02_open_relax (")), True, "한 줄이 아니다"),
            ("LG-11 이유 안 rc= 하나 더 (collect 도 맞춤)", lambda x: (_edit(os.path.join(x, "STOPPED.txt"), "(bfgs", "(rc=0 bfgs"), _edit(os.path.join(x, "collect_402147.txt"), "(bfgs", "(rc=0 bfgs")), True, "실패 중단 기록 검증 실패"),
            ("LG-12 collect 7 줄", lambda x: _write(os.path.join(x, "collect_402147.txt"), "".join(open(os.path.join(x, "collect_402147.txt")).readlines()[:7])), True, "8 줄"),
            ("LG-13 다른 잡 번호", lambda x: _edit(os.path.join(x, "collect_402147.txt"), "JOB=402147", "JOB=402148"), True, "JOB 줄"),
            ("LG-14 VERDICT", lambda x: _edit(os.path.join(x, "collect_402147.txt"), "VERDICT=EXIT_STOP", "VERDICT=NOT_EXIT_STOP"), True, "VERDICT"),
            ("LG-15 collect DONE", lambda x: _edit(os.path.join(x, "collect_402147.txt"), "DONE=RC=4", "DONE=RC=5"), True, "DONE"),
            ("LG-16 collect SEAL", lambda x: _edit(os.path.join(x, "collect_402147.txt"), "sha256sum -c 통과", "sha256sum -c 생략"), True, "SEAL"),
            ("LG-17 PSEUDO_NOW=bad", lambda x: _edit(os.path.join(x, "collect_402147.txt"), "PSEUDO_NOW=ok", "PSEUDO_NOW=bad"), True, "PSEUDO_NOW"),
            ("LG-18 pseudo_local 있었다", lambda x: _edit(os.path.join(x, "collect_402147.txt"), "SKIPPED=tmp_02_open_relax(d) ", "SKIPPED=pseudo_local(d) tmp_02_open_relax(d) "), True, "SKIPPED"),
            ("LG-19 sacct 머리", lambda x: _edit(os.path.join(x, "sacct_402147.txt"), "JobID|", "JobId|"), True, "sacct_402147.txt"),
            ("LG-20 sacct COMPLETED 0:0", lambda x: _edit(os.path.join(x, "sacct_402147.txt"), "402147|gbrlx010|FAILED|4:0", "402147|gbrlx010|COMPLETED|0:0"), True, "sacct 잡 줄"),
            ("LG-20 sacct 다른 잡 이름", lambda x: _edit(os.path.join(x, "sacct_402147.txt"), "402147|gbrlx010|", "402147|gbrlx011|"), True, "sacct 잡 줄"),
            ("LG-21 batch 0:0", lambda x: _edit(os.path.join(x, "sacct_402147.txt"), "402147.batch|batch|FAILED|4:0", "402147.batch|batch|COMPLETED|0:0"), True, "batch"),
            ("LG-22 다른 잡 줄", lambda x: _write(os.path.join(x, "sacct_402147.txt"), open(os.path.join(x, "sacct_402147.txt")).read() + "402148|x|FAILED|4:0|1|a|b\n"), True, "다른 잡 번호"),
            ("LG-23 이어 돌리기 줄", lambda x: _write(os.path.join(x, "chain.log"), open(os.path.join(x, "chain.log")).read() + "[2026-12-15 19:41:34] 건너뜀 01_gb_relax (이미 성공)\n"), True, "chain.log"),
            ("LG-24 시각 역순", lambda x: _edit(os.path.join(x, "chain.log"), "[2026-12-09 19:55:31]", "[2026-12-12 19:55:31]"), True, "역순"),
            ("LG-25 EXIT 정지 아님", lambda x: _edit(os.path.join(x, "02_open_relax.out"), "Program stopped by user request", "Program interrupted"), True, "EXIT"),
            ("LG-26 pseudo_local 경로", lambda x: _edit(os.path.join(x, "01_gb_relax.out"), "~/work/pseudo/", "~/work/ibb_jobs/x/pseudo_local/"), True, "PP 줄"),
            ("LG-26 PP 하나 빠짐", lambda x: _edit(os.path.join(x, "02_open_relax.out"), "MD5 check sum: 88d86576ff6df21479756cfb9bdac1df", "MD5 check sum Not computed"), True, "PP 줄"),
            ("LG-27 MD5 다름", lambda x: _edit(os.path.join(x, "02_open_relax.out"), "fc6f6913ecf08c9257cb748ef0700058", "0123456789abcdef0123456789abcdef"), True, "MD5"),
            ("LG-28 R0 걸림", lambda x: _write(os.path.join(x, "r0_gate.txt"), "NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=넘음 BASIS=x\n"), True, "R0"),
            # 2026-12-16 리뷰 GL R10 — 구 러너 증명 조이기
            ("LG-40 EXIT 남음", lambda x: _edit(os.path.join(x, "collect_402147.txt"), "EXIT_LEFT=없음", "EXIT_LEFT=02_open_relax.EXIT "), True, "EXIT_LEFT=없음"),
            ("LG-41 SKIPPED 링크 (l)", lambda x: _edit(os.path.join(x, "collect_402147.txt"), "SKIPPED=tmp_02_open_relax(d) ", "SKIPPED=pseudo(l) tmp_02_open_relax(d) "), True, "SKIPPED 에 링크"),
            ("LG-41 SKIPPED 영수증", lambda x: _edit(os.path.join(x, "collect_402147.txt"), "SKIPPED=tmp_02_open_relax(d) ", "SKIPPED=01_gb_relax.receipt(f) tmp_02_open_relax(d) "), True, "SKIPPED 에 링크"),
            ("LG-41 SKIPPED 사후 검사", lambda x: _edit(os.path.join(x, "collect_402147.txt"), "SKIPPED=tmp_02_open_relax(d) ", "SKIPPED=tmp_02_open_relax(d) 02_open_relax.postcheck(f) "), True, "SKIPPED 에 링크"),
            ("LG-41 SKIPPED 오염 표지", lambda x: _edit(os.path.join(x, "collect_402147.txt"), "SKIPPED=tmp_02_open_relax(d) ", "SKIPPED=02_open_relax.tainted(f) tmp_02_open_relax(d) "), True, "SKIPPED 에 링크"),
            ("LG-42 extern 줄 둘", lambda x: _write(os.path.join(x, "sacct_402147.txt"), open(os.path.join(x, "sacct_402147.txt")).read()
                                                     + "402147.extern|extern|COMPLETED|0:0|5-23:46:11|2026-12-09T19:55:22|2026-12-15T19:41:33\n"), True, "중복"),
            ("LG-43 잡 줄 End 빈칸", lambda x: _edit(os.path.join(x, "sacct_402147.txt"), "402147|gbrlx010|FAILED|4:0|5-23:46:11|2026-12-09T19:55:22|2026-12-15T19:41:33",
                                                    "402147|gbrlx010|FAILED|4:0|5-23:46:11|2026-12-09T19:55:22|"), True, "빈칸"),
            ("LG-43 batch 줄 Start 빈칸", lambda x: _edit(os.path.join(x, "sacct_402147.txt"), "402147.batch|batch|FAILED|4:0|5-23:46:11|2026-12-09T19:55:22|",
                                                        "402147.batch|batch|FAILED|4:0|5-23:46:11||"), True, "빈칸"),
            ("LG-43 extern 줄 Elapsed 빈칸", lambda x: _edit(os.path.join(x, "sacct_402147.txt"), "402147.extern|extern|COMPLETED|0:0|5-23:46:11|",
                                                           "402147.extern|extern|COMPLETED|0:0||"), True, "빈칸"),
            ("LG-21 batch 이름 다름", lambda x: _edit(os.path.join(x, "sacct_402147.txt"), "402147.batch|batch|", "402147.batch|bash|"), True, "batch"),
            ("LG-22 srun 단계 (402147.0)", lambda x: _write(os.path.join(x, "sacct_402147.txt"), open(os.path.join(x, "sacct_402147.txt")).read()
                                                            + "402147.0|pw.x|COMPLETED|0:0|1-00:00:00|2026-12-09T19:55:30|2026-12-10T19:55:30\n"), True, "하위 단계"),
            ("LG-22 extern 이름 다름", lambda x: _edit(os.path.join(x, "sacct_402147.txt"), "402147.extern|extern|", "402147.extern|ext|"), True, "하위 단계"),
            ("LG-44 원소 이름 다름 (Li → Na)", lambda x: _edit(os.path.join(x, "01_gb_relax.out"), "for Li read", "for Na read"), True, "원소 ↔ UPF"),
            ("LG-44 두 원소 UPF 맞바꿈 (이름 · MD5 표 그대로)", lambda x: (_edit(os.path.join(x, "02_open_relax.out"), "for Li read", "for XX read"),
                                                                    _edit(os.path.join(x, "02_open_relax.out"), "for S  read", "for Li read"),
                                                                    _edit(os.path.join(x, "02_open_relax.out"), "for XX read", "for S  read")), True, "원소 ↔ UPF"),
            ("LG-45 멈춤 줄이 JOB DONE 뒤", lambda x: _edit(os.path.join(x, "02_open_relax.out"), "     Program stopped by user request\n\n   JOB DONE.\n",
                                                          "   JOB DONE.\n     Program stopped by user request\n"), True, "차례"),
            ("LG-45 JOB DONE 둘", lambda x: _write(os.path.join(x, "02_open_relax.out"), open(os.path.join(x, "02_open_relax.out")).read() + "   JOB DONE.\n"), True, "차례"),
            ("LG-45 멈춤 줄 둘", lambda x: _edit(os.path.join(x, "02_open_relax.out"), "     Program stopped by user request\n",
                                                 "     Program stopped by user request\n     Program stopped by user request\n"), True, "차례"),
            ("LG-47 RC=137 (done · STOPPED · collect · sacct · chain 다 맞춤)", lambda x: (
                _edit(os.path.join(x, "done.txt"), "RC=4 ", "RC=137 "), _edit(os.path.join(x, "STOPPED.txt"), "rc=4 (", "rc=137 ("),
                _edit(os.path.join(x, "collect_402147.txt"), "RC=4 ", "RC=137 "), _edit(os.path.join(x, "collect_402147.txt"), "rc=4 (", "rc=137 ("),
                _edit(os.path.join(x, "sacct_402147.txt"), "FAILED|4:0", "FAILED|137:0"), _edit(os.path.join(x, "chain.log"), "rc=4\n", "rc=137\n")), True, "RC=4"),
            ("LG-46 01 끝 줄 없음", lambda x: _edit(os.path.join(x, "01_gb_relax.out"), "JOB DONE", "JOB  DONE"), True, "01_gb_relax.out 이"),
            ("LG-46 01 멈춤 줄", lambda x: _edit(os.path.join(x, "01_gb_relax.out"), "     bfgs converged", "     Program stopped by user request\n     bfgs converged"), True, "01_gb_relax.out 이"),
            ("LG-26 PP 머리 빈칸 둘 (다섯째 블록)", lambda x: _edit(os.path.join(x, "01_gb_relax.out"), "     bfgs converged",
                                                                   "     PseudoPot.  # 5 for Li read from file:\n     ~/work/elsewhere/li_pbe_v1.4.uspp.F.UPF\n"
                                                                   "     MD5 check sum: 0123456789abcdef0123456789abcdef\n     bfgs converged"), True, "PP 줄"),
        ]
        for i, (name, fn, rer, key) in enumerate(negs):
            x = os.path.join(T, "db", "raw", "st", f"neg{i:02d}")
            shutil.copytree(d, x)
            os.unlink(os.path.join(x, LEGACY_PROOF_FILE))
            fn(x)
            if rer:
                _reraw(x)
            p2, w2 = derive_legacy(g, x)
            chk(f"음성 {name} — 거부 · 까닭에 '{key}' ({w2})", p2 is None and key in (w2 or ""))
            chk(f"음성 {name} — 쓴 것 없음", write_legacy(g, x)[0] == 2 and not os.path.exists(os.path.join(x, LEGACY_PROOF_FILE)))
        # 증명이 있는데 다르면 덮지 않는다
        x = os.path.join(T, "db", "raw", "st", "negw")
        shutil.copytree(d, x)
        _edit(os.path.join(x, LEGACY_PROOF_FILE), '"skipped"', '"skipped "')
        chk("음성 — 다른 증명 파일이 있으면 덮지 않는다 (rc 2)", write_legacy(g, x)[0] == 2 and b'"skipped "' in open(os.path.join(x, LEGACY_PROOF_FILE), "rb").read())
        # ② 가린 회수 증명
        r = os.path.join(T, "db", "raw", "st", "gbrlx111_77")
        os.makedirs(r)
        raw_txt = "     PseudoPot. # 1 for Li read from file:\n     /home/acct/work/ibb_jobs/gbrlx111_77/pseudo_local/li.UPF\n   JOB DONE.\n"
        red_txt = raw_txt.replace("/home/acct", "~")
        raw_sha = hashlib.sha256(raw_txt.encode()).hexdigest()
        _write(os.path.join(r, "03_gb_relax.out"), red_txt)
        _write(os.path.join(r, "03_gb_relax.in"), "x\n")
        _write(os.path.join(r, "03_gb_relax.receipt"), f"STEP=03_gb_relax\nRC=0\nIN_SHA256={_sha(os.path.join(r, '03_gb_relax.in'))}\n"
                                                      f"PP_SHA256={'a' * 64}\nOUT_SHA256={raw_sha}\nRUNTIME_SHA256={'b' * 64}\n")
        red_sha = _sha(os.path.join(r, "03_gb_relax.out"))
        _write(os.path.join(r, REDACTION_PROOF_FILE), f"SCHEMA={REDACTION_SCHEMA}\nJOB=77 gbrlx111\n"
                                                    f"BOUND 03_gb_relax.receipt OUT_SHA256 03_gb_relax.out raw={raw_sha} red={red_sha}\n")
        _reraw(r)
        chk("② 양성 — raw = 영수증 · red = 저장소 · RAW 전수", redaction_accepts(g, r, "03_gb_relax.receipt", "OUT_SHA256", "03_gb_relax.out", raw_sha) == (True, None))
        chk("② 양성 — 폴더 점검 = 가림 증명", check_redaction_folder(g, r) == [("03_gb_relax.receipt", "가림 증명")])
        chk("② 음성 — IN_SHA256 은 안 받는다 (RD-06)", not redaction_accepts(g, r, "03_gb_relax.receipt", "IN_SHA256", "03_gb_relax.out", raw_sha)[0])
        chk("② 음성 — 영수증 값 ≠ 증명 raw (RD-08)", "원본" in (redaction_accepts(g, r, "03_gb_relax.receipt", "OUT_SHA256", "03_gb_relax.out", "c" * 64)[1] or ""))
        chk("② 음성 — 결속 줄 없는 짝 (RD-07)", "결속 줄 없음" in (redaction_accepts(g, r, "03_gb_relax.postcheck", "OUT_SHA256", "03_gb_relax.out", raw_sha)[1] or ""))
        rneg = [
            ("RD-09 red ≠ 저장소", lambda x: (_edit(os.path.join(x, REDACTION_PROOF_FILE), f"red={red_sha}", f"red={'d' * 64}"), _reraw(x)), "가린 본"),
            ("RD-08 raw 틀림", lambda x: (_edit(os.path.join(x, REDACTION_PROOF_FILE), f"raw={raw_sha}", f"raw={'e' * 64}"), _reraw(x)), "원본"),
            ("RD-03 중복 줄", lambda x: (_write(os.path.join(x, REDACTION_PROOF_FILE), open(os.path.join(x, REDACTION_PROOF_FILE)).read()
                                                + open(os.path.join(x, REDACTION_PROOF_FILE)).read().splitlines()[2] + "\n"), _reraw(x)), "중복"),
            ("RD-02 SCHEMA", lambda x: (_edit(os.path.join(x, REDACTION_PROOF_FILE), "proof v1", "proof v0"), _reraw(x)), "머리"),
            ("RS-05 증명이 RAW 밖 (회수 뒤 더한 증명)", lambda x: _write(os.path.join(x, "RAW_SHA256SUMS"), "".join(ln for ln in open(os.path.join(x, "RAW_SHA256SUMS")) if REDACTION_PROOF_FILE not in ln)), "목록에 없음"),
            ("RS-02 RAW 없음", lambda x: os.unlink(os.path.join(x, "RAW_SHA256SUMS")), "RAW_SHA256SUMS 없음"),
            ("RS-01 폴더 (tmp_* · 회수 블록은 맨 위 보통 파일만)", lambda x: os.makedirs(os.path.join(x, "tmp_03_gb_relax")), "보통 파일이 아닌"),
            ("RS-06 회수 뒤 .out 바뀜 (증명 · RAW 그대로)", lambda x: _edit(os.path.join(x, "03_gb_relax.out"), "JOB DONE", "JOB DONE!"), "RAW_SHA256SUMS 불일치"),
            ("RD-01 증명 없음", lambda x: (os.unlink(os.path.join(x, REDACTION_PROOF_FILE)), _reraw(x)), "없음"),
            # 2026-12-16 리뷰 GL R9 · R10
            ("RD-10 JOB 번호 ≠ 폴더 이름", lambda x: (_edit(os.path.join(x, REDACTION_PROOF_FILE), "JOB=77 gbrlx111", "JOB=78 gbrlx111"), _reraw(x)), "폴더 이름"),
            ("RD-10 JOB 이름 ≠ 폴더 이름", lambda x: (_edit(os.path.join(x, REDACTION_PROOF_FILE), "JOB=77 gbrlx111", "JOB=77 gbrlx110"), _reraw(x)), "폴더 이름"),
            ("RS-05 현행 폴더에 구 러너 증명 (RAW 밖 · R9)", lambda x: (_write(os.path.join(x, LEGACY_PROOF_FILE), "{}\n"), _reraw(x)), "목록에 없음"),
        ]
        for i, (name, fn, key) in enumerate(rneg):
            x = os.path.join(T, "db", "raw", "st", f"rneg{i:02d}", "gbrlx111_77")
            shutil.copytree(r, x)
            fn(x)
            ok_r, why_r = redaction_accepts(g, x, "03_gb_relax.receipt", "OUT_SHA256", "03_gb_relax.out", raw_sha)
            chk(f"② 음성 {name} — 거부 · 까닭에 '{key}' ({why_r})", ok_r is False and key in (why_r or ""))
        x = os.path.join(T, "db", "raw", "st", "rd11", "gbrlx111_77")
        shutil.copytree(r, x)
        _edit(os.path.join(x, REDACTION_PROOF_FILE), f"raw={raw_sha}", f"raw={red_sha}")
        _reraw(x)
        ok_r, why_r = redaction_accepts(g, x, "03_gb_relax.receipt", "OUT_SHA256", "03_gb_relax.out", red_sha)
        chk(f"② 음성 RD-11 raw = red (가림이 바꾼 게 없는 결속 줄) — 거부 ({why_r})", ok_r is False and "가린 본 sha256" in (why_r or ""))
        x = os.path.join(T, "db", "raw", "st", "rd12", "gbrlx111_77")
        shutil.copytree(r, x)
        _write(os.path.join(x, "04_other.out"), raw_txt)
        _edit(os.path.join(x, "03_gb_relax.receipt"), "STEP=03_gb_relax", "STEP=04_other")
        res12 = check_redaction_folder(g, x)
        chk(f"② 음성 RD-12 STEP ≠ 파일 이름 (다른 .out 과 직접 일치해도) — 거부 ({res12})", res12 == [("03_gb_relax.receipt", "거부: STEP=04_other ≠ 파일 이름 03_gb_relax")])
        x = os.path.join(T, "db", "raw", "st", "rd13", "gbrlx111_77")
        shutil.copytree(r, x)
        _write(os.path.join(T, "outside_03.out"), raw_txt)
        os.unlink(os.path.join(x, "03_gb_relax.out"))
        os.symlink(os.path.join(T, "outside_03.out"), os.path.join(x, "03_gb_relax.out"))
        res13 = check_redaction_folder(g, x)
        chk(f"② 음성 RD-13 .out 이 폴더 밖 파일 링크 (영수증과 직접 일치) — 거부 ({res13})", res13 == [("03_gb_relax.receipt", "거부: 03_gb_relax.out 의 실제 경로가 폴더 밖")])
        x = os.path.join(T, "db", "raw", "st", "rd14", "gbrlx111_77")
        os.makedirs(x)
        sink = io.StringIO()
        with contextlib.redirect_stdout(sink):
            rc14, rc_ok, rc_bad = main(["redaction", "--dir", x]), main(["redaction", "--dir", r]), main(["redaction", "--dir", os.path.dirname(os.path.dirname(x)) + "/rd12/gbrlx111_77"])
        chk(f"② RD-14 redaction --dir 끝 코드 — 볼 것 0 개 = 3 · 다 받음 = 0 · 거부 = 2 ({rc14} · {rc_ok} · {rc_bad})", (rc14, rc_ok, rc_bad) == (3, 0, 2))
    finally:
        g._repo_root = orig_root
        shutil.rmtree(T, ignore_errors=True)
    print(f"gb_relax_parent_proofs selftest {ok}/{ok + bad}")
    return bad == 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="DEM 03 2 단계 이완 부모 폴더 증명 (구 러너 402147 · 가린 회수)")
    ap.add_argument("--selftest", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    a1 = sub.add_parser("legacy", help="구 러너 부모 증명 (402147 회수 폴더)")
    a1.add_argument("--dir", required=True)
    a1.add_argument("--check", action="store_true", help="쓰지 않고 다시 내서 파일과 같은지만")
    a2 = sub.add_parser("redaction", help="영수증 · 사후 검사 OUT 결속 점검 (가린 회수)")
    a2.add_argument("--dir", required=True)
    a = ap.parse_args(argv)
    if a.selftest:
        return 0 if selftest() else 1
    g = _load_g()
    if a.cmd == "legacy":
        rc, lines = write_legacy(g, a.dir, check=a.check)
        print("\n".join(lines))
        return rc
    if a.cmd == "redaction":
        res = check_redaction_folder(g, a.dir)
        for fn, st in res:
            print(f"  {fn}: {st}")
        if not res:  # RD-14
            print("⚠ 영수증 · 사후 검사 0 개 — 볼 것이 없다 (판정 아님 · 끝 코드 3)")
            return 3
        bad = [fn for fn, st in res if st.startswith("거부")]
        print(f"{'⛔' if bad else '✅'} 영수증 · 사후 검사 {len(res)} 개 · 거부 {len(bad)}")
        return 2 if bad else 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
