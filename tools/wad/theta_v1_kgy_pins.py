#!/usr/bin/env python3
"""theta_v1_kgy_pins.py — θ V1 kgy 블록 문서의 sha256 핀을 지금 저장소 파일에서 다시 낸다 (핀은 이 도구 한 곳에서만 나온다).

  python3 tools/wad/theta_v1_kgy_pins.py --check      # 문서 핀 = 지금 파일? · 0 신선 · 1 낡음 (--write 로 다시) · 2 거부 (대조 어긋남 · 표지 꼴)
  python3 tools/wad/theta_v1_kgy_pins.py --write      # 문서의 핀 자리 넷을 다시 쓴다 (# ⟪핀 · 제출⟫ · # ⟪핀 · 회수⟫ · # ⟪핀 · 판정⟫ · <!-- 핀표 시작 …)
  python3 tools/wad/theta_v1_kgy_pins.py --selftest   # 임시 사본에서 (음성 포함)

문서 = kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md (§2 제출 블록 · §4 회수 블록 · §5 판정 블록 · §6 핀표).
핀 — 제출 블록: 1 단계 정본 입력 (manifest.json · SHA256SUMS · [0-9][0-9]_*.in 17 개 = 실행기가 복사하는 그 파일들) ·
  코드 (kgy 실행기 · 드라이버 · 드라이버가 모듈 머리에서 가져오는 tools/wad 모듈의 닫힘 — AST 로 센다).
  회수 블록: 같은 입력 핀 · 드라이버 sha256 (node.txt · 봉인 driver_sha256 대조) · 실행기 sha256 · 코드 핀 목록 sha256 (CODE_SHA = 제출 PIN_CODE 여섯 줄의
  sha256 — 실행기가 계산 폴더 code/ 사본에 대조하고 node.txt 에 적는 값 · GM P2-d) · 체크포인트 sha256 (원장).
  판정 블록: 코드 핀 여섯의 경로 · 차례 (PIN_PATHS — 판정 블록이 실행 판 PIN_CODE 가 꼭 이 여섯 · 이 차례 · 중복 없음인지 보고 그 판에서 판정 사본을 꺼낸다 · GP P2-4).
  무효 런 (GR-B · 사용자 12-18 · 카드 ⏩ 개정 5): 세 블록의 VOID ('<폴더 이름> <봉인 sha256>' 줄마다) = 카드의 ⏩_개정_* 가운데 '무효_런' 이 든 개정 (status 첫 낱말이 꼭 active ·
  그 개정의 '결정' 이 원장에 꼭 하나 · decision_state 꼭 active · 결정당 한 쌍 — statement 의 런 이름 꼴 (gbthv1_…) 과 64 자 16 진이 꼭 하나씩이고 카드의 이름 · 봉인 sha256 과 같다 ·
  GS-B · Codex GR P2-3 · 토큰 경계 (앞뒤에 글자 · 숫자가 붙은 더 긴 16 진 · 이름은 그 꼴이 아니다) · 대소문자 무시로 센다 (대문자 64 자 16 진도 둘째 해시) · '무효_런' 은 꼭 한 줄 (빈 목록 · 둘 거부) ·
  statement 가 글이 아니면 거부 · GT-B · Codex GS P2-2 · agy P2-7) — 정본은 카드 한 곳 · 이 도구가 블록에 써 넣고 실행기 VOID_RUNS 는 같은지 맞대기만 한다. 결정 원장 · 카드 · 체크포인트 원장은 같은 키 두 번이면 거부 (_nodup).
대조 (하나라도 어긋나면 쓰지 않고 2): 드라이버 STAGE1_MANIFEST_SHA256 · STAGE1_SUMS_SHA256 = 지금 manifest · SHA256SUMS ·
  SHA256SUMS 의 줄 = 입력 17 개 (이름 · sha256) · 실행기 CK · CK_BYTES = 원장 기준_체크포인트 ·
  실행기 WANT_* (판 다섯) = 결정 D-2026-12-16-dem-req03-gb-theta-uma-weight-proof-rule ⑤ 문장의 판 · 그 결정 active ·
  그 문장에 CK 앞 16 자리와 원장 bytes (쉼표 꼴) 가 있다 · 실행기 CODE_FILES (코드 사본에 복사 · 대조할 핀 여섯 · 차례) = 이 도구가 센 코드 핀 목록 (GM P2-d —
  어긋나면 블록 ⑤ 가 넘기는 PC 와 실행기 대조가 갈린다) · 실행기 VOID_RUNS = 카드 무효 런 (이름 · 봉인 sha256 · 차례 = 이름 차례).
분류 (핀표): GK 그대로 (codex GK 핀 = 지금) · 새 핀 (GK 뒤 바뀜 — GK 값을 같이 적는다) · GK 목록 밖 (지금 저장소 값) · 새 파일 (GK 뒤 생김).
못 하는 것: 파일 내용이 옳은지 보지 않는다 (해시만) · 함수 안 (지연) 가져오기는 핀에 넣지 않는다 (핀표에 '핀 밖' 으로 이름만 적는다 —
  V1 길에서 안 불린다는 것은 사람이 본 것이다) · sys.path 를 바꿔 tools/wad 밖에서 가져오는 모듈은 못 센다 · 감시 스크립트는 핀하지 않는다
  (화면만 · 봉인에 안 닿는다) · GK 핀 파일이 없으면 분류를 '확인 못 함' 으로 · 커밋하지 않는다 ·
  무효 런 봉인 sha256 이 kgy 의 그 폴더 봉인과 같은지는 못 본다 (카드에 적힌 값을 옮길 뿐 — 블록 · 실행기가 그 자리에서 맞대 본다).
"""
import argparse
import ast
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_DEFAULT = os.path.abspath(os.path.join(HERE, "..", ".."))
DOC_REL = "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md"
SRC_REL = "db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25"
RUNNER_REL = "tools/wad/run_gb_theta_uma_kgy.sh"
DRIVER_REL = "tools/wad/gb_theta_uma.py"
WAD_REL = "tools/wad"
LEDGER_REL = "db/properties/uma_checkpoint_provenance_2026_09_13.json"
DECISIONS_REL = "db/governance/decisions.json"
WEIGHT_DECISION = "D-2026-12-16-dem-req03-gb-theta-uma-weight-proof-rule"
GK_PINS_REL = "kb/reviews/codex_GK_evidence_2026_12_15/pins.json"
CARD_REL = "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json"   # 무효 런 정본 (⏩_개정_* 의 '무효_런' · GR-B)
VERSION_KEYS = (("python", "WANT_PYTHON"), ("torch", "WANT_TORCH"), ("fairchem-core", "WANT_FAIRCHEM"), ("ase", "WANT_ASE"), ("numpy", "WANT_NUMPY"))
MARKS = {"submit": ("# ⟪핀 · 제출⟫", "# ⟪핀 끝⟫"), "collect": ("# ⟪핀 · 회수⟫", "# ⟪핀 끝⟫"), "judge": ("# ⟪핀 · 판정⟫", "# ⟪핀 끝⟫"),
         "table": ("<!-- 핀표 시작", "<!-- 핀표 끝 -->")}


class Refuse(Exception):
    pass


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _imports(path):
    """(모듈 머리 가져오기 이름들, [(함수 이름, 가져오기 이름)]) — def · class 몸통 안은 '함수 안' 으로 따로."""
    tree = ast.parse(open(path, encoding="utf-8").read(), filename=path)
    top, lazy = [], []

    def names(n):
        if isinstance(n, ast.Import):
            return [a.name.split(".")[0] for a in n.names]
        if isinstance(n, ast.ImportFrom) and n.level == 0 and n.module:
            return [n.module.split(".")[0]]
        return []

    def walk(body, fn):
        for n in body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                for m in ast.walk(n):
                    for x in names(m):
                        lazy.append((n.name, x))
                continue
            (lazy.extend((fn, x) for x in names(n)) if fn else top.extend(names(n)))
            for f in ("body", "orelse", "finalbody", "handlers"):
                b = getattr(n, f, None)
                if isinstance(b, list):
                    walk(b, fn)

    walk(tree.body, None)
    return top, lazy


def closure(repo):
    """드라이버에서 시작한 tools/wad 모듈 머리 가져오기 닫힘 (순서 = 처음 만난 순) · 함수 안 지연 가져오기 (닫힘 밖 · 이름만)."""
    wad = os.path.join(repo, WAD_REL)
    seen, todo, lazy = [], ["gb_theta_uma"], {}
    while todo:
        m = todo.pop(0)
        if m in seen:
            continue
        seen.append(m)
        top, lz = _imports(os.path.join(wad, m + ".py"))
        todo += [x for x in top if os.path.exists(os.path.join(wad, x + ".py"))]
        for fn, x in lz:
            if os.path.exists(os.path.join(wad, x + ".py")):
                lazy.setdefault(x, set()).add(f"{m}.{fn}")
    lazy = {k: sorted(v) for k, v in lazy.items() if k not in seen}
    return [f"{WAD_REL}/{m}.py" for m in seen], lazy


def _const(text, name, pat):
    ms = re.findall(rf"(?:^|;[ \t]*){name}[ \t]*=[ \t]*({pat})(?![\w.])", text, re.M)   # 줄 머리 또는 ; 뒤 (한 줄 여러 대입)
    if len(ms) != 1:
        raise Refuse(f"{name} 를 꼭 한 번 못 찾았다 ({len(ms)} 번)")
    return ms[0].strip('"')


def _nodup(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise Refuse(f"JSON 같은 키 두 번 ({str(k)[:30]})")
        d[k] = v
    return d


RUN_TOK = re.compile(r"(?<![0-9A-Za-z_])gbthv1_[0-9]{8}_[0-9]{6}(?![0-9A-Za-z_])", re.I)   # 런 이름 토큰 (앞뒤에 글자 · 숫자 · _ 가 붙으면 다른 이름)
HEX_TOK = re.compile(r"(?<![0-9A-Za-z_])[0-9A-Fa-f]{64}(?![0-9A-Za-z_])")   # 64 자 16 진 토큰 (더 긴 16 진 · 이름 안 · 앞뒤 _ 는 아니다 (RUN_TOK 와 같은 경계 · GU V7 · agy GT P3-6) · 대문자도)


def void_runs(repo, decs):
    """카드의 ⏩_개정_* 가운데 '무효_런' 이 든 개정 → [(폴더 이름, 봉인 sha256)] (이름 차례) — 개정 status 첫 낱말이 꼭 active ('active_pending' 같은 꼴 거부) ·
    '결정' 이 원장에 꼭 하나 · decision_state 꼭 active · 결정당 한 쌍 (GS-B · Codex GR P2-3): 그 statement 에 런 이름 꼴 (gbthv1_YYYYmmdd_HHMMSS) 과
    64 자 16 진 글이 꼭 하나씩이고 카드의 이름 · 봉인 sha256 과 같다 — 한 결정에 무효 런 둘을 적고 카드에서 짝을 맞바꾸면 '둘 다 문장 어딘가에 있다' 로는
    못 막는다 · 비준된 결정 항목은 봉인이라 구조 칸 (쌍 목록) 을 더하지 못해서 이 길을 골랐다 (무효 런을 더 두려면 결정을 따로 낸다) ·
    꼴 (gbthv1_YYYYmmdd_HHMMSS · 64 자 16 진) · 이름 겹침 없음 (GR-B · 사용자 12-18 · 어긋나면 Refuse)."""
    card = json.load(open(os.path.join(repo, CARD_REL), encoding="utf-8"), object_pairs_hook=_nodup)
    if not isinstance(card, dict):   # GU V7 (agy GT P2-9): 최상위 꼴이 틀리면 거부 (2) — 트레이스백 (1 = 낡음과 같은 코드) 이 아니다
        raise Refuse("카드 최상위가 사전이 아니다 (꼴)")
    out = []
    for k, v in card.items():
        if not (k.startswith("⏩_개정_") and isinstance(v, dict) and "무효_런" in v):
            continue
        st = v.get("status")
        if not (isinstance(st, str) and st.split(None, 1)[:1] == ["active"]):
            raise Refuse(f"카드 {k[:20]}… (무효 런) status 첫 낱말이 active 가 아니다")
        did = v.get("결정")
        hit = [d for d in decs if isinstance(d, dict) and d.get("id") == did]
        if not isinstance(did, str) or len(hit) != 1 or hit[0].get("decision_state") != "active":
            raise Refuse(f"무효 런 결정 {did} 이 원장에 꼭 하나 · active 가 아니다")
        stmt = hit[0].get("statement")
        if not isinstance(stmt, str):
            raise Refuse(f"무효 런 결정 {did} 의 statement 가 글이 아니다")
        names = sorted({x.lower() for x in RUN_TOK.findall(stmt)})   # GT-B (Codex GS P2-2 · agy P2-7): 토큰 경계 · 대소문자 무시로 센다
        shas = sorted({x.lower() for x in HEX_TOK.findall(stmt)})
        rows = v["무효_런"] if isinstance(v["무효_런"], list) else [v["무효_런"]]
        if len(rows) != 1:   # GT-B: 빈 목록 ('무효_런': []) 은 무효 런 요구를 조용히 지우고 · 둘은 결정당 한 쌍이 아니다 — 결정당 꼭 한 줄
            raise Refuse(f"카드 {k[:20]}… 의 무효_런 이 꼭 한 줄이 아니다 ({len(rows)} 줄 — 결정당 무효 런 하나)")
        for r in rows:
            n, h = (r.get("id"), r.get("봉인_sha256")) if isinstance(r, dict) else (None, None)
            if not (isinstance(n, str) and re.fullmatch(r"gbthv1_[0-9]{8}_[0-9]{6}", n) and isinstance(h, str) and re.fullmatch(r"[0-9a-f]{64}", h)):
                raise Refuse(f"카드 {k[:20]}… 의 무효_런 꼴 (id = gbthv1_YYYYmmdd_HHMMSS · 봉인_sha256 = 64 자 16 진)")
            if names != [n] or shas != [h]:
                raise Refuse(f"결정 {did} statement 의 런 이름 · 64 자 16 진이 꼭 한 쌍 ({n} · {h[:16]}…) 이 아니다 — 결정당 무효 런 하나 (짝을 맞바꾸지 못하게)")
            out.append((n, h))
    if len({n for n, _ in out}) != len(out):
        raise Refuse("무효 런 이름이 두 번")
    return sorted(out)


def void_text(voids):
    """블록 VOID · 실행기 VOID_RUNS 꼴 — '<폴더 이름> <봉인 sha256>' 줄마다 (줄 끝 없음 · 없으면 빈 글)."""
    return "\n".join(f"{n} {h}" for n, h in voids)


def build(repo):
    """핀 · 대조 · 분류 → dict (거부는 Refuse)."""
    p = lambda rel: os.path.join(repo, rel)
    src = p(SRC_REL)
    ins = sorted(f for f in os.listdir(src) if re.match(r"^[0-9][0-9]_.*\.in$", f))
    if len(ins) != 17:
        raise Refuse(f"1 단계 입력 .in 이 {len(ins)} 개 ≠ 17")
    in_sha = {f: sha(os.path.join(src, f)) for f in ins}
    sums = {}
    for ln in open(os.path.join(src, "SHA256SUMS"), encoding="utf-8").read().splitlines():
        if not ln.strip():
            continue
        m = re.match(r"^([0-9a-f]{64}) [ *]?(\S+)$", ln)
        if not m or m.group(2) in sums:
            raise Refuse(f"SHA256SUMS 줄 꼴 · 중복: {ln[:60]}")
        sums[m.group(2)] = m.group(1)
    if sums != in_sha:
        bad = sorted(set(sums) ^ set(in_sha)) or sorted(k for k in in_sha if sums.get(k) != in_sha[k])
        raise Refuse(f"SHA256SUMS ≠ 입력 파일 ({', '.join(bad[:4])})")
    man, sm = sha(os.path.join(src, "manifest.json")), sha(os.path.join(src, "SHA256SUMS"))
    drv_text = open(p(DRIVER_REL), encoding="utf-8").read()
    if _const(drv_text, "STAGE1_MANIFEST_SHA256", r'"[0-9a-f]{64}"') != man:
        raise Refuse("드라이버 STAGE1_MANIFEST_SHA256 ≠ 지금 manifest.json")
    if _const(drv_text, "STAGE1_SUMS_SHA256", r'"[0-9a-f]{64}"') != sm:
        raise Refuse("드라이버 STAGE1_SUMS_SHA256 ≠ 지금 SHA256SUMS")
    run_text = open(p(RUNNER_REL), encoding="utf-8").read()
    ck, ck_bytes = _const(run_text, "CK", r"[0-9a-f]{64}"), int(_const(run_text, "CK_BYTES", r"[0-9]+"))
    led = json.load(open(p(LEDGER_REL), encoding="utf-8"), object_pairs_hook=_nodup)   # GT-B (agy P2-7): 체크포인트 원장도 같은 키 두 번 거부
    led = led.get("기준_체크포인트") if isinstance(led, dict) else None
    if not isinstance(led, dict):
        raise Refuse("원장 기준_체크포인트 를 못 읽었다 (꼴)")
    if led.get("sha256") != ck or led.get("bytes") != ck_bytes:
        raise Refuse("실행기 CK · CK_BYTES ≠ 원장 기준_체크포인트")
    want = {k: _const(run_text, v, r"[0-9][0-9.]*") for k, v in VERSION_KEYS}
    dj = json.load(open(p(DECISIONS_REL), encoding="utf-8"), object_pairs_hook=_nodup)   # GS-B (GR P2-3): 같은 키 두 번 (proposed 다음 active) 거부
    decs = dj.get("decisions") if isinstance(dj, dict) else None
    if not isinstance(decs, list):   # GU V7 (agy GT P2-9): 최상위가 사전 · decisions 가 목록이 아니면 거부 (2)
        raise Refuse("결정 원장 꼴 (최상위 사전 · decisions 목록) 이 아니다")
    hit = [d for d in decs if isinstance(d, dict) and d.get("id") == WEIGHT_DECISION]
    if len(hit) != 1 or hit[0].get("decision_state") != "active":
        raise Refuse(f"결정 {WEIGHT_DECISION} 이 꼭 하나 · active 가 아니다")
    st = hit[0].get("statement")
    if not isinstance(st, str):
        raise Refuse(f"결정 {WEIGHT_DECISION} 의 statement 가 글이 아니다")
    five = st[st.find("⑤"):] if "⑤" in st else ""
    for k, _ in VERSION_KEYS:
        got = re.findall(rf"(?<![\w-]){re.escape(k)} ([0-9]+(?:\.[0-9]+)+)", five)
        if got != [want[k]]:
            raise Refuse(f"실행기 판 {k} {want[k]} ≠ 결정 ⑤ 문장 {got}")
    if ck[:16] not in five or f"{ck_bytes:,} B" not in five:
        raise Refuse("결정 ⑤ 문장에 체크포인트 sha256 앞 16 자리 · bytes 가 없다")
    code, lazy = closure(repo)
    code = [RUNNER_REL] + code
    run_code = _const(run_text, "CODE_FILES", r'"[^"\n]*"').split()
    if run_code != code:
        raise Refuse(f"실행기 CODE_FILES ({' '.join(os.path.basename(x) for x in run_code)}) ≠ 코드 핀 목록 ({' '.join(os.path.basename(x) for x in code)}) "
                     f"— 차례까지 같아야 블록 PC 와 실행기 코드 사본 대조가 맞는다")
    voids = void_runs(repo, decs)   # GR-B: 무효 런 정본 = 카드 (결정 active · statement 대조)
    rv = re.findall(r"^VOID_RUNS='([^']*)'[ \t]*(?:#[^\n]*)?$", run_text, re.M)   # GU V7 (agy GT P2-8): 줄 끝까지 — 뒤에 대입 (; VOID_RUNS=…) 이 붙은 줄은 못 찾음 = 거부
    if len(re.findall(r"(?m)^[ \t]*VOID_RUNS=|;[ \t]*VOID_RUNS=", run_text)) != 1:
        raise Refuse("실행기에 VOID_RUNS 대입이 꼭 한 번이 아니다 (한 줄 뒤 대입 · 다른 줄 포함)")
    if len(rv) != 1:
        raise Refuse(f"실행기 VOID_RUNS 를 꼭 한 번 못 찾았다 ({len(rv)} 번)")
    if rv[0] != void_text(voids):
        raise Refuse("실행기 VOID_RUNS ≠ 카드 무효 런 (이름 · 봉인 sha256 · 차례) — 실행기가 다른 봉인을 '무효' 로 뺄 수 있다")
    code_sha = {rel: sha(p(rel)) for rel in code}
    try:
        gk = json.load(open(p(GK_PINS_REL), encoding="utf-8"))
    except (OSError, ValueError):
        gk = None
    else:
        if not isinstance(gk, dict):   # GU V7 (agy GT P2-9): 최상위가 사전이 아니면 거부 (2) — 없는 파일 · 못 읽는 JSON 은 옛 꼴대로 '확인 못 함'
            raise Refuse("GK 핀 파일 최상위가 사전이 아니다 (꼴)")
        gk = gk.get("sha256")
        gk = gk if isinstance(gk, dict) else None
    return {"ins": ins, "in_sha": in_sha, "man": man, "sums": sm, "code": code, "code_sha": code_sha, "ck": ck, "ck_bytes": ck_bytes,
            "want": want, "lazy": lazy, "gk": gk, "voids": voids}


def classify(rel, h, gk):
    if gk is None:
        return "GK 핀 파일 없음 — 확인 못 함"
    if rel not in gk:
        return "새 파일 (GK 뒤 생김 · kgy 실행기)" if rel == RUNNER_REL else "GK 목록 밖 (지금 저장소 값)"
    return "GK 그대로" if gk[rel] == h else f"새 핀 (GK 뒤 바뀜 · GK `{gk[rel][:16]}…`)"


def code_list_sha(b):
    """제출 블록 PIN_CODE 여섯 줄 (줄마다 '\\n') 의 sha256 = 블록 ⑤ 가 실행기에 넘기는 PC = 실행기가 node.txt 에 적는 '코드 사본 sha256 목록' (GM P2-d)."""
    return hashlib.sha256("".join(f"{b['code_sha'][r]}  {r}\n" for r in b["code"]).encode()).hexdigest()


def regions(b):
    pin_in = "\n".join([f"{b['man']}  manifest.json", f"{b['sums']}  SHA256SUMS"] + [f"{b['in_sha'][f]}  {f}" for f in b["ins"]])
    pin_code = "\n".join(f"{b['code_sha'][r]}  {r}" for r in b["code"])
    head = "theta_v1_kgy_pins.py --write 가 쓴다 — 손으로 고치지 않는다"
    void = f"VOID='{void_text(b['voids'])}'"   # GR-B: 무효 런 (카드 ⏩ 개정 5) — 세 블록 같은 글
    sub = (f"{MARKS['submit'][0]} {head} (입력 {len(b['ins']) + 2} · 코드 {len(b['code'])} · 무효 런 {len(b['voids'])})\n"
           f"PIN_IN='{pin_in}'\nPIN_CODE='{pin_code}'\n{void}\n{MARKS['submit'][1]}")
    col = (f"{MARKS['collect'][0]} {head}\nPIN_IN='{pin_in}'\nDRV_SHA={b['code_sha'][DRIVER_REL]}\n"
           f"RUN_SHA={b['code_sha'][RUNNER_REL]}\nCODE_SHA={code_list_sha(b)}\nCK={b['ck']}\n{void}\n{MARKS['collect'][1]}")
    jud = f"{MARKS['judge'][0]} {head} (코드 {len(b['code'])} · 차례 · 무효 런 {len(b['voids'])})\nPIN_PATHS='{' '.join(b['code'])}'\n{void}\n{MARKS['judge'][1]}"   # GP P2-4 · GR-B
    rows = ["| 핀 | sha256 (앞 16) | 분류 |", "|---|---|---|"]
    for r in b["code"]:
        rows.append(f"| `{r}` | `{b['code_sha'][r][:16]}…` | {classify(r, b['code_sha'][r], b['gk'])} |")
    rows.append(f"| `{SRC_REL}/manifest.json` | `{b['man'][:16]}…` | 드라이버 상수 STAGE1_MANIFEST_SHA256 = 지금 |")
    rows.append(f"| `{SRC_REL}/SHA256SUMS` | `{b['sums'][:16]}…` | {classify(SRC_REL + '/SHA256SUMS', b['sums'], b['gk'])} · 드라이버 상수 STAGE1_SUMS_SHA256 = 지금 |")
    rows.append(f"| 입력 .in {len(b['ins'])} 개 (`{b['ins'][0]}` … `{b['ins'][-1]}`) | SHA256SUMS 줄 | SHA256SUMS 줄 = 파일 (이름 · sha256) |")
    rows.append(f"| 체크포인트 uma-s-1p1.pt | `{b['ck'][:16]}…` | 원장 기준_체크포인트 ({b['ck_bytes']:,} B) = 실행기 CK = 결정 ⑤ |")
    rows.append("| 판 (실행기 WANT_*) | " + " · ".join(f"{k} {b['want'][k]}" for k, _ in VERSION_KEYS) + " | 결정 ⑤ 문장과 같다 |")
    for n, h in b["voids"]:
        rows.append(f"| 무효 런 `{n}` | 봉인 `{h[:16]}…` | 카드 ⏩ 개정 (무효_런) = 결정 active · statement = 실행기 VOID_RUNS — §2 ① · 실행기 사본 검사는 봉인 sha256 이 맞을 때만 뺀다 · §4 · §5 는 받지 않는다 |")
    lz = " · ".join(f"`{k}` ({', '.join(v)})" for k, v in sorted(b["lazy"].items())) or "없음"
    rows.append(f"| 함수 안 가져오기 (핀 밖) | {lz} | 모듈 머리에서 안 불린다 |")
    tab = f"{MARKS['table'][0]} ({head}) -->\n" + "\n".join(rows) + f"\n{MARKS['table'][1]}"
    return {"submit": sub, "collect": col, "judge": jud, "table": tab}


def _span(lines, key):
    beg, end = MARKS[key]
    idx = [i for i, ln in enumerate(lines) if ln.startswith(beg)]
    if len(idx) != 1:
        raise Refuse(f"표지 '{beg}' 가 {len(idx)} 번 (꼭 한 번)")
    j = next((k for k in range(idx[0] + 1, len(lines)) if lines[k].startswith(end)), None)
    if j is None or any(lines[k].startswith(MARKS[o][0]) for o in MARKS for k in range(idx[0] + 1, j)):
        raise Refuse(f"표지 '{beg}' 뒤에 '{end}' 가 없다 (또는 다른 표지가 먼저)")
    return idx[0], j


def check(repo, write=False, quiet=False):
    """0 신선 · 1 낡음 (write 면 다시 쓰고 0) · 2 거부."""
    say = (lambda *a: None) if quiet else print
    try:
        b = build(repo)
        doc = os.path.join(repo, DOC_REL)
        lines = open(doc, encoding="utf-8").read().split("\n")
        want = regions(b)
        spans = {k: _span(lines, k) for k in ("submit", "collect", "judge", "table")}
    except (Refuse, OSError, ValueError, SyntaxError) as e:
        say(f"⛔ 거부: {e}")
        return 2
    stale = [k for k, (i, j) in spans.items() if "\n".join(lines[i:j + 1]) != want[k]]
    if not stale:
        say(f"✓ 핀 신선 (코드 {len(b['code'])} · 입력 {len(b['ins']) + 2} · 체크포인트 {b['ck'][:16]}…)")
        return 0
    if not write:
        say(f"⚠ 핀 낡음: {', '.join(stale)} — python3 tools/wad/theta_v1_kgy_pins.py --write")
        return 1
    for k, (i, j) in sorted(spans.items(), key=lambda kv: -kv[1][0]):
        lines[i:j + 1] = want[k].split("\n")
    with open(doc, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    say(f"✓ 핀 다시 씀: {', '.join(stale)} (코드 {len(b['code'])} · 입력 {len(b['ins']) + 2})")
    return 0


def selftest():
    ok = bad = 0
    T = tempfile.mkdtemp()

    def ck(name, cond):
        nonlocal ok, bad
        if cond:
            ok += 1
        else:
            bad += 1
            print("FAIL", name)

    def fresh():
        R = os.path.join(T, "r")
        shutil.rmtree(R, ignore_errors=True)
        for rel in (SRC_REL,):
            shutil.copytree(os.path.join(REPO_DEFAULT, rel), os.path.join(R, rel))
        cl, lz = closure(REPO_DEFAULT)
        for rel in [RUNNER_REL, LEDGER_REL, GK_PINS_REL, CARD_REL] + cl + [f"{WAD_REL}/{k}.py" for k in lz]:
            os.makedirs(os.path.dirname(os.path.join(R, rel)), exist_ok=True)
            shutil.copy2(os.path.join(REPO_DEFAULT, rel), os.path.join(R, rel))
        decs = json.load(open(os.path.join(REPO_DEFAULT, DECISIONS_REL), encoding="utf-8"))["decisions"]
        os.makedirs(os.path.join(R, os.path.dirname(DECISIONS_REL)), exist_ok=True)
        card = json.load(open(os.path.join(REPO_DEFAULT, CARD_REL), encoding="utf-8"))
        vdec = {v.get("결정") for k, v in card.items() if k.startswith("⏩_개정_") and isinstance(v, dict) and "무효_런" in v}   # GR-B: 무효 런 결정도
        json.dump({"decisions": [d for d in decs if isinstance(d, dict) and (d.get("id") == WEIGHT_DECISION or d.get("id") in vdec)]},
                  open(os.path.join(R, DECISIONS_REL), "w", encoding="utf-8"), ensure_ascii=False)
        os.makedirs(os.path.join(R, os.path.dirname(DOC_REL)), exist_ok=True)
        open(os.path.join(R, DOC_REL), "w", encoding="utf-8").write(
            "# 시험 문서\n```bash\nset +H\n# ⟪핀 · 제출⟫ 옛\nPIN_IN='x'\n# ⟪핀 끝⟫\necho 다음\n```\n\n```bash\n# ⟪핀 · 회수⟫ 옛\n# ⟪핀 끝⟫\n```\n\n"
            "```bash\n# ⟪핀 · 판정⟫ 옛\nPIN_PATHS='x'\n# ⟪핀 끝⟫\n```\n\n"
            "<!-- 핀표 시작 옛 -->\n| 옛 |\n<!-- 핀표 끝 -->\n끝 줄\n")
        return R

    def edit(R, rel, a, b_, n=1):
        f = os.path.join(R, rel)
        s = open(f, encoding="utf-8").read()
        assert s.count(a) == n, (rel, a, s.count(a))
        open(f, "w", encoding="utf-8").write(s.replace(a, b_))

    try:
        R = fresh()
        ck("P1 처음은 낡음 (1)", check(R, quiet=True) == 1)
        ck("P2 --write → 0", check(R, write=True, quiet=True) == 0)
        ck("P3 다시 --check → 0 (신선)", check(R, quiet=True) == 0)
        doc = open(os.path.join(R, DOC_REL), encoding="utf-8").read()
        ck("P4 표지 밖 줄 그대로", "echo 다음\n" in doc and doc.endswith("끝 줄\n") and doc.startswith("# 시험 문서\n```bash\nset +H\n"))
        b = build(R)
        ck("P5 코드 핀 = 실행기 + 드라이버 + 닫힘 넷", b["code"][:2] == [RUNNER_REL, DRIVER_REL] and len(b["code"]) == 6
           and f"{WAD_REL}/se_sym_slab.py" in b["code"] and f"{WAD_REL}/relax_uma_d3.py" in b["code"])
        ck("P6 PIN_IN 19 줄 (manifest · SUMS · .in 17)", doc.count("  manifest.json\n") == 2 and doc.count(".in\n") + doc.count(".in'") == 34)
        ck("P7 회수 핀에 DRV_SHA · RUN_SHA · CK", f"DRV_SHA={sha(os.path.join(R, DRIVER_REL))}" in doc and f"CK={b['ck']}" in doc
           and f"RUN_SHA={sha(os.path.join(R, RUNNER_REL))}" in doc)
        # P7b GM P2-d: CODE_SHA = 제출 PIN_CODE 여섯 줄 ('\n' 끝) 의 sha256 — 기대값은 문서의 PIN_CODE 글에서 따로 낸다 (code_list_sha 를 안 빌린다)
        pcode = doc.split("PIN_CODE='", 1)[1].split("'", 1)[0]
        ck("P7b 회수 핀 CODE_SHA = 제출 PIN_CODE (블록 ⑤ 의 printf '%s\\n' 꼴) 의 sha256 · 줄 여섯",
           f"CODE_SHA={hashlib.sha256((pcode + chr(10)).encode()).hexdigest()}\n" in doc and len(pcode.split(chr(10))) == 6)
        # P8 · P8b: 드라이버 줄은 GK 핀과 대조한 그대로 — 기대값은 GK 파일에서 따로 낸다 (classify 를 안 빌린다 · 드라이버가 GK 뒤 바뀌어도 이 시험이 맞다)
        gk_drv = json.load(open(os.path.join(R, GK_PINS_REL), encoding="utf-8"))["sha256"][DRIVER_REL]
        want_drv = "GK 그대로" if gk_drv == b["code_sha"][DRIVER_REL] else f"새 핀 (GK 뒤 바뀜 · GK `{gk_drv[:16]}…`)"
        ck("P8 핀표 실행기 = 새 파일 · 드라이버 = GK 대조 그대로 (같으면 GK 그대로 · 다르면 새 핀 + GK 값)",
           "| 새 파일 (GK 뒤 생김" in doc and f"`{DRIVER_REL}` | `{b['code_sha'][DRIVER_REL][:16]}…` | {want_drv} |" in doc)
        gkj = json.load(open(os.path.join(R, GK_PINS_REL), encoding="utf-8"))
        gkj["sha256"][DRIVER_REL] = b["code_sha"][DRIVER_REL]                # GK 핀 = 지금 드라이버 → 'GK 그대로' 길
        json.dump(gkj, open(os.path.join(R, GK_PINS_REL), "w", encoding="utf-8"), ensure_ascii=False)
        check(R, write=True, quiet=True)
        doc_b = open(os.path.join(R, DOC_REL), encoding="utf-8").read()
        ck("P8b GK 핀 = 지금 드라이버 → 드라이버 줄 'GK 그대로'", f"`{DRIVER_REL}` | `{b['code_sha'][DRIVER_REL][:16]}…` | GK 그대로 |" in doc_b)
        ck("P9 지연 가져오기가 핀표에 이름만", "핀 밖" in doc and "`build_aprime_interfaces`" in doc and "`gb_relax_parent_proofs`" in doc)
        # P10 GP P2-4: 판정 핀 PIN_PATHS = 제출 PIN_CODE 의 경로 여섯 (차례 그대로 · 한 줄 · 빈칸 하나로) — 기대값은 문서의 PIN_CODE 글에서 따로 낸다
        pcode10 = doc.split("PIN_CODE='", 1)[1].split("'", 1)[0]
        ck("P10 판정 핀 PIN_PATHS = 제출 PIN_CODE 경로 여섯 (차례 · 실행기 맨 앞)", f"\nPIN_PATHS='{' '.join(ln.split()[1] for ln in pcode10.split(chr(10)))}'\n" in doc
           and doc.count("PIN_PATHS='") == 1 and len(pcode10.split(chr(10))) == 6 and f"PIN_PATHS='{RUNNER_REL} {DRIVER_REL} " in doc)
        # N relax_uma_d3 바뀜 → 낡음 · 다시 쓰면 '새 핀 (GK 뒤 바뀜 · GK f7834…)'
        with open(os.path.join(R, WAD_REL, "relax_uma_d3.py"), "a", encoding="utf-8") as fh:   # 끝에 한 줄 (결박 고침이 파일을 바꿔도 같은 시험)
            fh.write("# 바뀜\n")
        ck("N1 relax_uma_d3 바뀜 → 낡음", check(R, quiet=True) == 1)
        check(R, write=True, quiet=True)
        doc = open(os.path.join(R, DOC_REL), encoding="utf-8").read()
        ck("N1b 다시 쓰면 새 핀 (GK 값 표시)", "`tools/wad/relax_uma_d3.py`" in doc and "새 핀 (GK 뒤 바뀜 · GK `f78340899915846d…`)" in doc)
        # N 드라이버 모듈 머리 가져오기 하나 더 → 닫힘이 는다
        shutil.copy2(os.path.join(REPO_DEFAULT, WAD_REL, "gb_relax_parent_proofs.py"), os.path.join(R, WAD_REL, "gb_relax_parent_proofs.py"))
        edit(R, DRIVER_REL, "\nimport gb_rigid_separation as G", "\nimport gb_relax_parent_proofs  # noqa\nimport gb_rigid_separation as G")
        ck("N2b 모듈 머리 가져오기 추가 · 실행기 CODE_FILES 그대로 (여섯) → 2 (GM P2-d — 실행기가 일곱째를 사본 · 대조 안 한다)", check(R, quiet=True) == 2)
        run_cf = _const(open(os.path.join(R, RUNNER_REL), encoding="utf-8").read(), "CODE_FILES", r'"[^"\n]*"')
        edit(R, RUNNER_REL, f'CODE_FILES="{run_cf}"', 'CODE_FILES="' + " ".join([RUNNER_REL] + closure(R)[0]) + '"')
        ck("N2 모듈 머리 가져오기 추가 (실행기 CODE_FILES 도 맞춤) → 닫힘 7 · 낡음", f"{WAD_REL}/gb_relax_parent_proofs.py" in build(R)["code"] and check(R, quiet=True) == 1)
        # 음성 (거부 2)
        for name, rel, a, b_ in (
                ("N3 실행기 CK 가 원장과 다름", RUNNER_REL, "CK=07068e9c", "CK=17068e9c"),
                ("N4 실행기 CK_BYTES 다름", RUNNER_REL, "CK_BYTES=1173759575", "CK_BYTES=1173759576"),
                ("N5 실행기 fairchem 판 ≠ 결정 ⑤", RUNNER_REL, "WANT_FAIRCHEM=2.21.0", "WANT_FAIRCHEM=2.21.1"),
                ("N6 드라이버 STAGE1_SUMS 상수 다름", DRIVER_REL, 'STAGE1_SUMS_SHA256 = "f67a', 'STAGE1_SUMS_SHA256 = "067a'),
                ("N7 입력 .in 한 바이트", SRC_REL + "/01_d00p00.in", "\n", "\n\n"),
        ):
            R = fresh()
            n = 1 if name != "N7 입력 .in 한 바이트" else open(os.path.join(R, rel), encoding="utf-8").read().count("\n")
            edit(R, rel, a, b_, n)
            ck(name + " → 2", check(R, quiet=True) == 2 and check(R, write=True, quiet=True) == 2)
        R = fresh()
        dj = os.path.join(R, DECISIONS_REL)
        d = json.load(open(dj, encoding="utf-8"))
        d["decisions"][0]["decision_state"] = "proposed"
        json.dump(d, open(dj, "w", encoding="utf-8"), ensure_ascii=False)
        ck("N8 결정 active 아님 → 2", check(R, quiet=True) == 2)
        d["decisions"][0]["decision_state"] = "active"
        d["decisions"][0]["statement"] = d["decisions"][0]["statement"].replace("numpy 2.4.6", "numpy 2.4.7")
        json.dump(d, open(dj, "w", encoding="utf-8"), ensure_ascii=False)
        ck("N9 결정 ⑤ 판이 실행기와 다름 → 2", check(R, quiet=True) == 2)
        R = fresh()
        edit(R, DOC_REL, "<!-- 핀표 끝 -->\n", "")
        ck("N10 끝 표지 없음 → 2", check(R, quiet=True) == 2)
        R = fresh()
        edit(R, DOC_REL, "끝 줄\n", "끝 줄\n# ⟪핀 · 제출⟫ 둘째\n# ⟪핀 끝⟫\n")
        ck("N11 표지 두 번 → 2", check(R, quiet=True) == 2)
        R = fresh()
        check(R, write=True, quiet=True)
        f = os.path.join(R, DOC_REL)
        s = open(f, encoding="utf-8").read()
        open(f, "w", encoding="utf-8").write(s.replace(f"CK={build(R)['ck']}", "CK=" + "0" * 64, 1))
        ck("N12 문서 핀 한 줄 손고침 → 낡음 1 · --write 로 0", check(R, quiet=True) == 1 and check(R, write=True, quiet=True) == 0)
        s = open(f, encoding="utf-8").read()
        pp = s.split("PIN_PATHS='", 1)[1].split("'", 1)[0]
        open(f, "w", encoding="utf-8").write(s.replace(f"PIN_PATHS='{pp}'", "PIN_PATHS='" + " ".join(pp.split()[:2]) + "'", 1))
        ck("N23 판정 핀 PIN_PATHS 손고침 (두 경로만 — Codex short_pins 꼴) → 낡음 1 · --write 로 0 · 다시 여섯", check(R, quiet=True) == 1 and check(R, write=True, quiet=True) == 0
           and open(f, encoding="utf-8").read().count("PIN_PATHS='" + pp + "'") == 1)
        os.remove(os.path.join(R, GK_PINS_REL))
        check(R, write=True, quiet=True)
        ck("N13 GK 핀 파일 없음 → 분류 '확인 못 함'", "GK 핀 파일 없음 — 확인 못 함" in open(f, encoding="utf-8").read())
        # N14 입력 .in 하나 빠짐 (SHA256SUMS 줄도 지우고 드라이버 STAGE1_SUMS 상수도 새 SHA256SUMS 로 맞춤 — 목록 · 상수 대조는 통과 · 개수만 걸린다)
        R = fresh()
        sd = os.path.join(R, SRC_REL)
        os.remove(os.path.join(sd, "17_kp_d10p00.in"))
        sp_ = os.path.join(sd, "SHA256SUMS")
        kept = [ln for ln in open(sp_, encoding="utf-8") if not ln.rstrip().endswith("17_kp_d10p00.in")]   # 먼저 읽고 (open "w" 가 먼저 비운다 — 옛 판이 빈 파일로 '통과' 했다)
        assert len(kept) == 16, len(kept)
        open(sp_, "w", encoding="utf-8").write("".join(kept))
        old_sm = _const(open(os.path.join(R, DRIVER_REL), encoding="utf-8").read(), "STAGE1_SUMS_SHA256", r'"[0-9a-f]{64}"')
        edit(R, DRIVER_REL, f'STAGE1_SUMS_SHA256 = "{old_sm}"', f'STAGE1_SUMS_SHA256 = "{sha(sp_)}"')
        ck("N14 입력 .in 16 개 (SHA256SUMS · 드라이버 상수는 맞춤) → 2", check(R, quiet=True) == 2)
        # N20 SHA256SUMS 에 같은 줄 두 번 (드라이버 상수는 맞춤 — 목록 대조는 dict 라 통과 · 중복 검사만 걸린다)
        R = fresh()
        sp_ = os.path.join(R, SRC_REL, "SHA256SUMS")
        s_ = open(sp_, encoding="utf-8").read()
        open(sp_, "w", encoding="utf-8").write(s_ + next(ln for ln in s_.splitlines(True) if ln.rstrip().endswith(".in")))
        old_sm = _const(open(os.path.join(R, DRIVER_REL), encoding="utf-8").read(), "STAGE1_SUMS_SHA256", r'"[0-9a-f]{64}"')
        edit(R, DRIVER_REL, f'STAGE1_SUMS_SHA256 = "{old_sm}"', f'STAGE1_SUMS_SHA256 = "{sha(sp_)}"')
        ck("N20 SHA256SUMS 같은 줄 두 번 (드라이버 상수는 맞춤) → 2", check(R, quiet=True) == 2)
        R = fresh()
        edit(R, DRIVER_REL, 'STAGE1_MANIFEST_SHA256 = "adbc', 'STAGE1_MANIFEST_SHA256 = "0dbc')
        ck("N15 드라이버 STAGE1_MANIFEST 상수 다름 → 2", check(R, quiet=True) == 2)
        R = fresh()
        dj = os.path.join(R, DECISIONS_REL)
        d = json.load(open(dj, encoding="utf-8"))
        d["decisions"][0]["statement"] = d["decisions"][0]["statement"].replace("07068e9c76702ca1", "17068e9c76702ca1")
        json.dump(d, open(dj, "w", encoding="utf-8"), ensure_ascii=False)
        ck("N16 결정 ⑤ 체크포인트 sha256 앞자리가 실행기와 다름 → 2", check(R, quiet=True) == 2)
        for name, key, val in (("N18 원장 sha256 이 실행기 CK 와 다름", "sha256", "1" * 64), ("N19 원장 bytes 가 실행기 CK_BYTES 와 다름", "bytes", 1173759576)):
            R = fresh()
            lj = os.path.join(R, LEDGER_REL)
            d = json.load(open(lj, encoding="utf-8"))
            d["기준_체크포인트"][key] = val
            json.dump(d, open(lj, "w", encoding="utf-8"), ensure_ascii=False)
            ck(name + " → 2", check(R, quiet=True) == 2)
        # N21 · N22 GM P2-d: 실행기 CODE_FILES 가 코드 핀 목록과 차례 · 개수가 다름 → 2 (블록 PC 와 실행기 코드 사본 대조가 갈린다)
        for name, a, b_ in (("N21 실행기 CODE_FILES 차례 다름", "tools/wad/gb_csl_bicrystal.py tools/wad/gb_rigid_separation.py", "tools/wad/gb_rigid_separation.py tools/wad/gb_csl_bicrystal.py"),
                            ("N22 실행기 CODE_FILES 하나 빠짐", " tools/wad/se_sym_slab.py\"", "\"")):
            R = fresh()
            edit(R, RUNNER_REL, a, b_)
            ck(name + " → 2", check(R, quiet=True) == 2 and check(R, write=True, quiet=True) == 2)
        R = fresh()
        f = os.path.join(R, DOC_REL)
        s_ = open(f, encoding="utf-8").read()
        open(f, "w", encoding="utf-8").write(s_.replace("# ⟪핀 끝⟫\n", "", 1))
        ck("N17 제출 끝 표지 없음 (회수 끝 표지가 대신 걸림) → 2", check(R, quiet=True) == 2 and check(R, write=True, quiet=True) == 2)
        R = fresh()
        f = os.path.join(R, DOC_REL)
        s_ = open(f, encoding="utf-8").read()
        open(f, "w", encoding="utf-8").write(s_.replace("# ⟪핀 · 판정⟫ 옛\n", "", 1))
        ck("N24 판정 표지 없음 (GP P2-4 — 판정 핀 자리를 못 찾음) → 2", check(R, quiet=True) == 2 and check(R, write=True, quiet=True) == 2)
        # ── GR-B (사용자 12-18 · 카드 ⏩ 개정 5): 무효 런 — 정본은 카드 · 세 블록 VOID 는 이 도구가 쓴다 · 실행기 VOID_RUNS 는 맞대기만
        #   기대값은 카드 JSON 에서 따로 낸다 (void_runs 를 안 빌린다)
        R = fresh()
        check(R, write=True, quiet=True)
        doc = open(os.path.join(R, DOC_REL), encoding="utf-8").read()
        cj = json.load(open(os.path.join(R, CARD_REL), encoding="utf-8"))
        vr = [v["무효_런"] for k, v in cj.items() if k.startswith("⏩_개정_") and isinstance(v, dict) and "무효_런" in v]
        want_v = "VOID='" + "\n".join(f"{r['id']} {r['봉인_sha256']}" for r in sorted(vr, key=lambda r: r["id"])) + "'"
        ck("P11 세 블록 VOID = 카드 무효 런 (이름 · 봉인 sha256) · 제출 · 회수 · 판정 표지 안에 꼭 한 번씩", len(vr) >= 1 and doc.count("\n" + want_v + "\n") == 3
           and all(doc.split(MARKS[k][0], 1)[1].split("# ⟪핀 끝⟫", 1)[0].count(want_v) == 1 for k in ("submit", "collect", "judge"))
           and "gbthv1_20261218_091154 a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e" in want_v)
        ck("P12 핀표에 무효 런 줄 (이름 · 봉인 앞 16)", "| 무효 런 `gbthv1_20261218_091154` | 봉인 `a574dc3a9fa1f7ee…` |" in doc)
        f = os.path.join(R, DOC_REL)
        open(f, "w", encoding="utf-8").write(doc.replace(want_v, "VOID=''", 1))
        ck("N29 블록 VOID 한 곳 손고침 (빈 목록) → 낡음 1 · --write 로 0 · 다시 셋", check(R, quiet=True) == 1 and check(R, write=True, quiet=True) == 0
           and open(f, encoding="utf-8").read().count("\n" + want_v + "\n") == 3)

        def card_edit(R, fn):
            cp = os.path.join(R, CARD_REL)
            d = json.load(open(cp, encoding="utf-8"))
            k = next(k for k, v in d.items() if k.startswith("⏩_개정_") and isinstance(v, dict) and "무효_런" in v)
            fn(d[k])
            json.dump(d, open(cp, "w", encoding="utf-8"), ensure_ascii=False)
        R = fresh()
        edit(R, RUNNER_REL, "VOID_RUNS='gbthv1_20261218_091154 a574", "VOID_RUNS='gbthv1_20261218_091154 b574")
        ck("N25 실행기 VOID_RUNS 봉인이 카드와 다름 → 2 (실행기가 다른 봉인을 뺄 수 있다)", check(R, quiet=True) == 2 and check(R, write=True, quiet=True) == 2)
        R = fresh()
        edit(R, RUNNER_REL, "VOID_RUNS='gbthv1_20261218_091154 a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e'", "VOID_RUNS=''")
        ck("N25b 실행기 VOID_RUNS 빈 목록 (카드엔 무효 런) → 2", check(R, quiet=True) == 2)
        R = fresh()
        card_edit(R, lambda v: v["무효_런"].update({"봉인_sha256": "b" + v["무효_런"]["봉인_sha256"][1:]}))
        edit(R, RUNNER_REL, "VOID_RUNS='gbthv1_20261218_091154 a574", "VOID_RUNS='gbthv1_20261218_091154 b574")
        ck("N26 카드 · 실행기 봉인을 같이 바꿈 (결정 statement 는 옛 봉인) → 2", check(R, quiet=True) == 2)
        R = fresh()
        card_edit(R, lambda v: v.update({"status": "proposed — 시험"}))
        ck("N27 무효 런 개정 status 가 active 아님 → 2", check(R, quiet=True) == 2)
        R = fresh()
        dj = os.path.join(R, DECISIONS_REL)
        d = json.load(open(dj, encoding="utf-8"))
        for x in d["decisions"]:
            if x.get("id") != WEIGHT_DECISION:
                x["decision_state"] = "proposed"
        json.dump(d, open(dj, "w", encoding="utf-8"), ensure_ascii=False)
        ck("N28 무효 런 결정이 active 아님 → 2", check(R, quiet=True) == 2)
        R = fresh()   # 꼴만 어긋나게 — 결정 statement 와 실행기 VOID_RUNS 는 그 이름으로 맞춘다 (꼴 검사만 걸린다)
        card_edit(R, lambda v: v["무효_런"].update({"id": "gbthv1_2026-12-18"}))
        edit(R, RUNNER_REL, "VOID_RUNS='gbthv1_20261218_091154 ", "VOID_RUNS='gbthv1_2026-12-18 ")
        dj = os.path.join(R, DECISIONS_REL)
        d = json.load(open(dj, encoding="utf-8"))
        for x in d["decisions"]:
            if x.get("id") != WEIGHT_DECISION:
                x["statement"] += " (시험: gbthv1_2026-12-18)"
        json.dump(d, open(dj, "w", encoding="utf-8"), ensure_ascii=False)
        ck("N30 카드 무효 런 이름 꼴 다름 (결정 · 실행기는 그 이름으로 맞춤) → 2", check(R, quiet=True) == 2)
        # ── GS-B (Codex GR P2-3 · J/void_audit): 원장 같은 키 · status 첫 낱말 · 결정당 한 쌍 — 무효 런 (이름 · 봉인 · 결정) 은 카드 JSON 에서 따로 읽는다
        cv = next(v for k, v in json.load(open(os.path.join(REPO_DEFAULT, CARD_REL), encoding="utf-8")).items()
                  if k.startswith("⏩_개정_") and isinstance(v, dict) and "무효_런" in v)
        nm, sl, vdid = cv["무효_런"]["id"], cv["무효_런"]["봉인_sha256"], cv["결정"]

        def stmt_add(R, extra):
            dj = os.path.join(R, DECISIONS_REL)
            d = json.load(open(dj, encoding="utf-8"))
            hit = [x for x in d["decisions"] if x.get("id") == vdid]
            assert len(hit) == 1, len(hit)
            hit[0]["statement"] += extra
            json.dump(d, open(dj, "w", encoding="utf-8"), ensure_ascii=False)
        R = fresh()
        card_edit(R, lambda v: v.update({"status": "active_pending — 시험"}))
        ck("N31 무효 런 개정 status 가 active_pending (첫 낱말이 active 가 아님 — Codex active_prefix) → 2", check(R, quiet=True) == 2)
        R = fresh()
        dj = os.path.join(R, DECISIONS_REL)
        s_ = open(dj, encoding="utf-8").read()
        a_ = '{"id": "%s"' % vdid
        assert s_.count(a_) == 1, s_.count(a_)
        open(dj, "w", encoding="utf-8").write(s_.replace(a_, '{"decision_state": "proposed", "id": "%s"' % vdid))
        ck("N32 무효 런 결정에 decision_state 두 번 (proposed 다음 active — Codex duplicate_decision_field · 마지막 값만 읽던 옛 꼴) → 2", check(R, quiet=True) == 2)
        R = fresh()   # Codex list_swapped: 한 결정 statement 에 런 둘 · 봉인 둘 · 카드와 실행기는 짝을 맞바꿔 서로 맞춤
        second, hb = "gbthv1_20261219_000000", "b" * 64
        stmt_add(R, f" (시험: {second} · 봉인 sha256 {hb})")
        card_edit(R, lambda v: v.update({"무효_런": [{"id": nm, "봉인_sha256": hb}, {"id": second, "봉인_sha256": sl}]}))
        edit(R, RUNNER_REL, f"VOID_RUNS='{nm} {sl}'", f"VOID_RUNS='{nm} {hb}\n{second} {sl}'")
        ck("N33 한 결정에 무효 런 둘 · 카드 · 실행기가 짝을 맞바꿈 (Codex list_swapped — 이름 · sha256 이 다 문장에 있어 옛 꼴은 받음) → 2", check(R, quiet=True) == 2)
        R = fresh()
        stmt_add(R, " (시험: 앞 런 gbthv1_20261218_090711 은 봉인 없음)")
        ck("N34 무효 런 결정 statement 에 런 이름 꼴이 둘 (64 자 16 진은 하나) → 2 (결정당 한 쌍)", check(R, quiet=True) == 2)
        R = fresh()
        stmt_add(R, " (시험: 다른 sha256 " + "c" * 64 + ")")
        ck("N35 무효 런 결정 statement 에 64 자 16 진이 둘 (런 이름은 하나) → 2 (결정당 한 쌍)", check(R, quiet=True) == 2)

        # ── GT-B (Codex GS P2-2 · agy P2-7 · J/void_audit · gsb/probe_05): 토큰 경계 · 대소문자 · '무효_런' 한 줄 · 체크포인트 원장 같은 키 · 글 아닌 statement
        def stmt_set(R, fn, did=None):
            dj = os.path.join(R, DECISIONS_REL)
            d = json.load(open(dj, encoding="utf-8"))
            hit = [x for x in d["decisions"] if x.get("id") == (did or vdid)]
            assert len(hit) == 1, len(hit)
            hit[0]["statement"] = fn(hit[0]["statement"])
            json.dump(d, open(dj, "w", encoding="utf-8"), ensure_ascii=False)
        for name, fn in (("N36 statement 의 봉인 sha256 뒤에 16 진 한 자 더 (65 자 — Codex seal_extra_char · agy G02 · 옛 꼴은 앞 64 자를 받음)", lambda st: st.replace(sl, sl + "f")),
                         ("N36b statement 의 봉인 sha256 앞에 16 진 한 자 더 (65 자)", lambda st: st.replace(sl, "0" + sl)),
                         ("N36c statement 의 봉인 sha256 뒤에 글자가 붙음 (토큰이 아님 — sha256…x)", lambda st: st.replace(sl, sl + "x")),
                         ("N37 statement 의 런 이름 뒤에 숫자 하나 더 (Codex name_extra_digit · agy G03 · 옛 꼴은 앞부분을 받음)", lambda st: st.replace(nm, nm + "9")),
                         ("N37b statement 의 런 이름 앞에 글자가 붙음 (xgbthv1_… — 다른 이름)", lambda st: st.replace(nm, "x" + nm)),
                         ("N38 statement 에 대문자 64 자 16 진이 하나 더 (Codex second_uppercase · agy G04 — 둘째 해시로 센다)", lambda st: st + " (시험: " + "C" * 64 + ")"),
                         ("N38b statement 에 대소문자 섞인 64 자 16 진이 하나 더 (agy G05)", lambda st: st + " (시험: " + "aB" * 32 + ")"),
                         ("N38c statement 에 대문자 런 이름 꼴이 하나 더 (다른 이름 — 대소문자 무시로 둘째 이름으로 센다)", lambda st: st + " (시험: GBTHV1_20000101_000009)")):
            R = fresh()
            stmt_set(R, fn)
            ck(name + " → 2", check(R, quiet=True) == 2)
        R = fresh()
        stmt_set(R, lambda st: st + " (시험: 같은 해시 대문자 " + sl.upper() + " · 같은 이름 대문자 " + nm.upper() + ")")
        ck("P13 statement 에 같은 봉인 sha256 · 같은 런 이름의 대문자 꼴이 더 (대소문자 무시로 센다 — 한 쌍 그대로) → 1 (낡음 · 거부 아님)", check(R, quiet=True) == 1)
        R = fresh()
        card_edit(R, lambda v: v.update({"무효_런": []}))
        edit(R, RUNNER_REL, f"VOID_RUNS='{nm} {sl}'", "VOID_RUNS=''")
        ck("N39 카드 '무효_런': [] · 실행기 VOID_RUNS 도 비움 (Codex empty_both · agy G01 — 옛 꼴은 0 건으로 통과) → 2 (결정당 꼭 한 줄)", check(R, quiet=True) == 2 and check(R, write=True, quiet=True) == 2)
        R = fresh()
        card_edit(R, lambda v: v.update({"무효_런": [v["무효_런"]]}))
        ck("P14 카드 '무효_런' 이 한 줄짜리 목록 (꼴만 다름) → 1 (낡음 · 거부 아님)", check(R, quiet=True) == 1)
        R = fresh()
        card_edit(R, lambda v: v.update({"무효_런": [v["무효_런"], v["무효_런"]]}))
        ck("N39b 카드 '무효_런' 에 같은 줄 둘 (결정당 한 쌍이 아님) → 2", check(R, quiet=True) == 2)
        R = fresh()
        lj = os.path.join(R, LEDGER_REL)
        s_ = open(lj, encoding="utf-8").read()
        a_ = '"기준_체크포인트": {'
        assert s_.count(a_) == 1, s_.count(a_)
        open(lj, "w", encoding="utf-8").write(s_.replace(a_, a_ + ' "sha256": "' + "1" * 64 + '",'))
        ck("N40 체크포인트 원장 기준_체크포인트 에 sha256 키 두 번 (앞 값은 다름 — agy G06 · 옛 꼴은 마지막 값만 읽어 통과) → 2", check(R, quiet=True) == 2)
        R = fresh()
        lj = os.path.join(R, LEDGER_REL)
        d = json.load(open(lj, encoding="utf-8"))
        d["기준_체크포인트"] = "x"
        json.dump(d, open(lj, "w", encoding="utf-8"), ensure_ascii=False)
        ck("N40b 체크포인트 원장 기준_체크포인트 가 사전이 아님 → 2 (AttributeError 로 죽지 않는다)", check(R, quiet=True) == 2)
        R = fresh()
        stmt_set(R, lambda st: [st])
        ck("N41 무효 런 결정 statement 가 글이 아님 (목록 — agy G07 · 옛 꼴은 TypeError) → 2", check(R, quiet=True) == 2)
        R = fresh()
        stmt_set(R, lambda st: 5, did=WEIGHT_DECISION)
        ck("N41b 판 결정 ⑤ statement 가 글이 아님 (수 — 옛 꼴은 '⑤' in 5 에서 TypeError) → 2", check(R, quiet=True) == 2)
        R = fresh()
        stmt_set(R, lambda st: {"ko": st}, did=WEIGHT_DECISION)
        ck("N41c 판 결정 ⑤ statement 가 글이 아님 (사전) → 2", check(R, quiet=True) == 2)

        # ── GU V7 (agy GT P2-8 · P2-9 · P3-6): VOID_RUNS 줄 끝까지 · 최상위 JSON 꼴 → 거부 (2 · 트레이스백 1 아님) · 64 자 16 진 토큰 경계에 _
        R = fresh()
        edit(R, RUNNER_REL, f"VOID_RUNS='{nm} {sl}'", f"VOID_RUNS='{nm} {sl}'; VOID_RUNS='evil'")
        ck("N42 실행기 VOID_RUNS 줄 뒤에 대입이 더 (agy P2-8 — 옛 꼴은 앞 글을 받아 0) → 2", check(R, quiet=True) == 2 and check(R, write=True, quiet=True) == 2)
        R = fresh()
        edit(R, RUNNER_REL, f"VOID_RUNS='{nm} {sl}'", f"VOID_RUNS='{nm} {sl}'\nVOID_RUNS=''")
        ck("N42b 실행기에 VOID_RUNS 대입이 둘 (둘째는 빈 목록 — 셸은 뒤 값을 쓴다) → 2", check(R, quiet=True) == 2)
        R = fresh()
        with open(os.path.join(R, RUNNER_REL), "a", encoding="utf-8") as fh:
            fh.write("\ntrue; VOID_RUNS=''\n")
        ck("N42c 실행기 다른 줄에 '; VOID_RUNS=' 대입 (줄 머리 꼴 검색은 못 봄) → 2", check(R, quiet=True) == 2)
        R = fresh()
        edit(R, RUNNER_REL, f"VOID_RUNS='{nm} {sl}'", f"VOID_RUNS='{nm} {sl}'x")
        ck("N42d 실행기 VOID_RUNS 닫는 따옴표 뒤에 글이 붙음 (셸 값은 sha256 + x — 대입은 하나라 세기는 못 봄 · 줄 끝 고정이 봄) → 2", check(R, quiet=True) == 2)
        R = fresh()
        edit(R, RUNNER_REL, f"VOID_RUNS='{nm} {sl}'", f"VOID_RUNS='{nm} {sl}'  ")
        ck("P15 실행기 VOID_RUNS 줄 끝에 빈칸 · 주석 (지금 실행기 꼴) → 1 (낡음 · 거부 아님)", check(R, quiet=True) == 1)
        for name, rel, val in (("N43 카드 최상위가 목록", CARD_REL, []), ("N43b 결정 원장 최상위가 목록", DECISIONS_REL, []),
                               ("N43c 결정 원장 decisions 가 수", DECISIONS_REL, {"decisions": 123}), ("N43d GK 핀 파일 최상위가 목록", GK_PINS_REL, []),
                               ("N43e 체크포인트 원장 최상위가 목록", LEDGER_REL, [])):
            R = fresh()
            json.dump(val, open(os.path.join(R, rel), "w", encoding="utf-8"))
            ck(name + " (agy P2-9 — 옛 꼴은 AttributeError · TypeError 트레이스백 1) → 2", check(R, quiet=True) == 2)
        for name, fn in (("N44 statement 의 봉인 sha256 뒤에 _ 꼬리 (agy P3-6 — 옛 꼴은 앞 64 자를 토큰으로)", lambda st: st.replace(sl, sl + "_x")),
                         ("N44b statement 의 봉인 sha256 앞에 _ (x_<sha256>)", lambda st: st.replace(sl, "x_" + sl))):
            R = fresh()
            stmt_set(R, fn)
            ck(name + " → 2", check(R, quiet=True) == 2)
    except Exception as e:   # 시험 도중 예외 = 실패로 센다 (집계 없이 죽지 않게 · 변이 시험이 FAIL 줄로 읽는다)
        bad += 1
        print("FAIL 예외", type(e).__name__, str(e)[:120])
    finally:
        shutil.rmtree(T, ignore_errors=True)
    print(f"selftest {ok}/{ok + bad}")
    return 0 if bad == 0 else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--write", action="store_true")
    g.add_argument("--selftest", action="store_true")
    ap.add_argument("--repo", default=REPO_DEFAULT, help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    return check(a.repo, write=a.write)


if __name__ == "__main__":
    sys.exit(main())
