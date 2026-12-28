#!/usr/bin/env python3
"""kb_wiki.py — kb 위키 하네스: lint | index | new | env  (stdlib 전용).

kb/SCHEMA.md (2026-08-11 채택) 의 기계 검사기. llm-wiki-kit 의 lint.py 를 이 repo 에
번안한 것 — [[wikilink]] 대신 **repo-상대경로 존재 검사**, 수동 index 대신 **생성 index**.

  python3 tools/kb_wiki.py lint          # 0 errors 가 마무리 조건 (경고는 레거시 허용)
  python3 tools/kb_wiki.py index         # kb/index.md 재생성
  python3 tools/kb_wiki.py new results my_slug        # frontmatter 스캐폴드
  python3 tools/kb_wiki.py new questions my_question  # RQ 카드 스캐폴드
  python3 tools/kb_wiki.py env           # **낡을 수 있는 환경 주장** 목록 + 검증 스크립트
  python3 tools/kb_wiki.py env --script > /tmp/chk.sh   # 서버에서 돌릴 검사 스크립트
  python3 tools/kb_wiki.py guard         # 훅 전용: Bash 명령이 push 면 lint 를 먼저 돌리고, 오류가 있으면 그 명령을 막는다

설계 결정 (kb/methodology/llm_wiki_adoption_2026_08_11.md):
  · frontmatter 는 **새 문서부터** — 있는 문서만 깊이 검사, 레거시 199개는 소급 없음.
  · 경로 검사: frontmatter 문서의 깨진 경로 = error, 레거시 = warning (상위 20개만 출력).
  · explored 는 사람만 바꾼다 — lint 는 값 검증만 하고 강제하지 않는다.
"""
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
KB = REPO / "kb"

#: index 에 전 파일을 나열하는 디렉터리 (관리 대상)
#   ⚠ 2026-09-09 — `fairchem` 추가. 11개 문서가 2026-08-25 에 들어왔는데 어느 목록에도
#   없어서 `grep -c fairchem kb/index.md` = 0 이었다. 색인 밖 문서는 없는 문서다.
MANAGED = ["concepts", "physics", "methodology", "results", "reviews", "reports",
           "projects", "questions", "syntheses", "platforms", "descriptors",
           "papers", "literature_db", "seminars", "fairchem"]
#: 개수만 표시 (생성물·대용량)
SUMMARIZED = ["elements", "templates"]

ENUMS = {
    "confidence": {"high", "medium", "low"},
    "verificationStatus": {"unverified", "verified", "disputed", "retracted"},
    "explored": {"true", "false"},
    # ⛔ 2026-09-01 — `external` 추가. 리뷰 **회신**은 우리 에이전트도 1저자도 아닌
    #   **바깥 리뷰어**가 쓴 글이다. 그걸 `agent`/`human` 중 하나로 적으면 출처가
    #   흐려지고, 회신 원문을 우리 주장과 같은 무게로 읽게 된다 (그 구분이 지금
    #   캠페인에서 제일 비싼 정보다). `effort` 는 요구하지 않는다 — 우리가 들인
    #   노력이 아니다.
    "authoredBy": {"agent", "human", "external"},
    "effort": {"low", "medium", "high", "max"},
    "claimType": {"definition", "empirical", "theoretical", "prescriptive",
                  "interpretive", "mixed"},
    "evidenceScope": {"single-source", "multi-source-primary", "multi-source-mixed",
                      "synthesis-only", "user-original"},
}
RQ_STATUS = {"open", "active", "answered", "abandoned"}
REQ_KEYS = ["title", "date", "tags", "status"]          # 우리 레거시 4키가 최소
#: 본문 필수 절 (SCHEMA 문서 3분법)
RQ_SECTIONS = ["왜 중요한가", "Evidence For", "Evidence Against", "결정 실험", "Status Log"]
SY_SECTIONS = ["Thesis", "Counter-arguments", "Gap"]

#: repo-상대경로로 취급하는 접두 (서버 절대경로 /data/... 는 자동 제외)
#: ⚠ 확장자 대안은 **긴 것부터** 쓰고 끝에 `(?![\w])` 를 단다.
#   2026-09-09 실측: 이게 없어서 `…_90.jsonl` 이 `…_90.json` 으로 잘려 나가
#   **실재하는 파일을 "깨진 경로" 로 error 를 냈다.** 검사기가 틀린 답을 확신 있게
#   말한 것이라, 오탐 1건이 아니라 부류다 (`.mdx`·`.inp`·`.csvz` 도 같은 자리).
#: ⚠ 2026-09-23 같은 부류 두 번째: `…_52atoms.cif.BROKEN_PS4_dissociated` (실재 파일) 가
#:   `.cif` 에서 잘려 "깨진 경로" error. 뒤에 `.단어` 가 이어지면 확장자가 아니라 **이름 중간**이다
#:   ⇒ `(?!\.\w)` 도 단다. 목록에 없는 꼬리 확장자(.gz · .bak · .BROKEN_…)는 검사 대상이 아니게 된다.
#:   문장 끝 마침표(`db/x.json.`)는 뒤가 단어가 아니라 그대로 잡힌다 — selftest_paths 가 둘 다 본다.
#: ⚠ 2026-09-30 세 번째: URL 속 `public-docs/blob/main/…/identifiers.md` 의 `docs/…` 를 잡아
#:   "깨진 경로" error (회신 CM 원문 · 고칠 수 없는 인용). 하이픈 뒤는 **단어 중간**이다 ⇒ 앞보기에 `-` 도 넣는다.
PATH_RE = re.compile(
    r"(?<![\w/-])((?:db|tools|kb|docs|litdb|webapp|runs)/[\w][\w./-]*"
    r"\.(?:py|jsonl|json|md|csv|sh|vasp|xyz|cif|png|txt|yaml|yml|tsv|in|UPF|upf))(?![\w])(?!\.\w)")
#: 스킵: 글롭·플레이스홀더가 섞인 토큰
SKIP_TOKEN = re.compile(r"[*{}<>]")
STALE_STATUS = re.compile(r"대기|HOLD|진행|보류|pending", re.I)
STALE_DAYS = 14

# ── cascade 풀 '47 종' 표지 검사 (사용자 2026-12-16 *'근데 헷갈리지 않게 알지?'*) ──────────────
#   47 = 옛 06-29 O·F 판 · 지금 풀 = 계획 91 (정본 kb/projects/cascade_pool_47_marker_2026_12_16.md).
#   문서의 47 은 지우지 않고 (사용자 12-16 '권고대로') 표지로 가른다 ⇒ 표지 · 배너 · 예외 어디에도
#   안 걸린 '47 종' 줄은 lint **오류**다. 같은 날 표시 스크립트가 open_items T10 · T14 두 줄을 놓쳤다
#   (이 검사를 처음 돌려서 찾았다) — 손 표시는 빠진다, 그래서 검사로 막는다.
POOL47_RE = re.compile(r"(?<![\d.,])47\s*(?:종|-?species|도펀트|dopants?)", re.I)
POOL47_MARK = "옛 06-29 판"
#: 머리 배너 — 첫 40 줄 안에 '12-16 표시 … 91' 이 있으면 그 문서의 47 은 전부 덮인다 (본문 대부분이 47 인 문서 넷)
POOL47_BANNER_RE = re.compile(r"12-16 표시.*91")
POOL47_BANNER_LINES = 40
POOL47_SCOPE = ("kb", "litdb", "docs")
POOL47_EXEMPT_DIRS = {     # 봉인 · 이미 낸 자료 — 그 시점 기록이라 고치지 않는다
    "kb/reviews": "리뷰 프롬프트 · 회신 원문 (봉인)",
    "docs/reviews": "감사 · 리뷰 원문 (봉인)",
    "kb/seminars": "이미 낸 발표 자료",
}
POOL47_EXEMPT_FILES = {
    "kb/index.md": "생성물 (문서 제목 목록)",
    "kb/projects/cascade_pool_47_marker_2026_12_16.md": "47 표지 정본 메모 자체",
    "kb/methodology/cascade_rerank_runbook_2026_08_25.md": "'풀의 실제 크기 — 47종이 아니다' 절이 설명한다",
}
#: (파일, 줄 글자 일부, 까닭) — 줄 번호가 아니라 글자로 찾는다. 글자가 문서에서 사라지면 '낡은 예외' 경고.
POOL47_EXEMPT_LINES = [
    ("kb/open_items.md", "8월 47 종 → 91 로 확장 필요", "같은 줄이 91 로의 확장을 말한다"),
    ("kb/open_items.md", "47종 역사 스냅샷", "같은 줄이 역사 스냅샷이라고 적었다"),
    ("kb/open_items.md", "가수분해 ΔE** 47종 표에서", "다른 47 — Zhu 2020 이성분 황화물 표"),
    ("kb/open_items.md", "47종 중 뒤에서 두 번째", "다른 47 — Zhu 2020 표"),
    ("kb/methodology/microstructure_ml_transfer_to_cascade_2026_08_25.md", "47종 중 뒤에서 2번째",
     "다른 47 — Zhu 2020 표"),
    ("kb/results/interface_axes_90_2026_08_19.md", "**Sundar 식 지도가 이미 있었다** — 47종",
     "07-28 파일의 행 수 (날짜 붙음)"),
    ("litdb/comparison_vs_ours.md", "흔히 쓰던 \"47종\"은 **2026-06-29 취합 경계**",
     "같은 줄이 91 계획 · 06-29 취합 경계라고 설명"),
    ("litdb/comparison_vs_ours.md", "우리 ML 학습 표본 47종", "같은 줄이 ML 학습 표본 (06-29) 이지 풀이 아니라고 설명"),
    ("litdb/papers/sendek2017_ml_screening_12k_conductors.md", "ML 학습 표본 47종은 2026-06-29 취합 스냅샷",
     "같은 줄이 설명"),
    ("litdb/papers/xiao2019_cathode_coating_screening.md", "47종 시대의 1위", "같은 줄이 superseded 스냅샷이라고 설명"),
    ("docs/cascade_ml_integration_guide.md", "현재 47종은 사람이 고른 91종 roster",
     "같은 줄이 91 roster 의 O/F 스냅숏이라고 설명"),
]


def pool47_scan(root=None, exempt_lines=None, exempt_files=None, exempt_dirs=None):
    """표지 없는 cascade 풀 '47 종' 줄 → ([(rel, 줄번호, 글자)], [낡은 예외]).

    걸리는 꼴: '47 종' · '47종' · '47 species' · '47-species' · '47 도펀트' · '47 dopant(s)'.
    통과: 같은 줄에 '옛 06-29 판' · 첫 40 줄 안 배너 '12-16 표시 … 91' · 예외 (폴더 · 파일 · 줄 글자).

    ⛔ 이 검사가 못 하는 것:
      · 단위 없는 맨숫자 47 (*47/47* · *47 개*) — 다른 47 (공간군 47 개 · SCF 12–47 개) 과 못 가른다.
      · 배너가 있는 문서 넷은 새 줄을 표지 없이 써도 통과한다 (배너가 문서 전체를 덮는다고 본다).
      · 봉인 폴더 (kb/reviews · docs/reviews · kb/seminars) 와 웹앱 · 코드 · db 는 안 본다 (웹앱은 webapp/tests 가 본다).
      · 문장이 47 을 '지금 풀' 로 썼는지 '옛 판' 으로 썼는지는 모른다 — 표지가 있느냐만 본다.
    """
    root = Path(root) if root else REPO
    exempt_lines = POOL47_EXEMPT_LINES if exempt_lines is None else exempt_lines
    exempt_files = POOL47_EXEMPT_FILES if exempt_files is None else exempt_files
    exempt_dirs = POOL47_EXEMPT_DIRS if exempt_dirs is None else exempt_dirs
    by_file = {}
    for f, sub, _why in exempt_lines:
        by_file.setdefault(f, []).append(sub)
    used, found = set(), []
    for top in POOL47_SCOPE:
        base = root / top
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*.md")):
            rel = p.relative_to(root).as_posix()
            if rel in exempt_files or any(rel == d or rel.startswith(d + "/") for d in exempt_dirs):
                continue
            lines = p.read_text(errors="ignore").splitlines()
            if any(POOL47_BANNER_RE.search(x) for x in lines[:POOL47_BANNER_LINES]):
                continue
            subs = by_file.get(rel, [])
            for i, line in enumerate(lines, 1):
                if not POOL47_RE.search(line) or POOL47_MARK in line:
                    continue
                hit = [s for s in subs if s in line]
                if hit:
                    used.update((rel, s) for s in hit)
                    continue
                found.append((rel, i, line.strip()))
    stale = [(f, s) for f, s, _w in exempt_lines if (f, s) not in used]
    return found, stale


# ── 지금 한 장 (사용자 2026-12-28 *'네 가지 권고대로'*) ──────────────────────────────
#   kb/NOW.md 는 새 세션과 압축 뒤에 CLAUDE.md 의 불러오기 줄로 저절로 읽힌다 — 묵거나 길어지면 오히려 해롭다.
NOW_REL = "kb/NOW.md"
NOW_IMPORT = "@kb/NOW.md"
NOW_LINES, NOW_CHARS, NOW_DAYS = 60, 6000, 2
NOW_DATE = re.compile(r"최종 갱신[^\d\n]*(\d{4}-\d{2}-\d{2})")
#: 웹앱 첫 화면이 글자 그대로 찾는 절 제목 — webapp/tracks.py 의 _NOW_SECTIONS 와 같아야 한다 (그쪽 시험이 견준다).
#:   2026-12-28 제목에 괄호 글을 붙였더니 화면이 그 절을 못 읽은 채로 올라갔다.
NOW_HEADS = ("도는 계산", "사용자를 기다리는 것", "다음 차례", "지금 건드리지 않는 것")
#: 주소처럼 보이는 글 — IP · 계정@기계 · 포트 · 기계 이름 · 토큰 (공개 저장소라 어디에도 안 쓴다)
NOW_ADDRESS = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b|[\w.-]+@[\w-]+(?:\.[\w-]+)+|\b(?:root|kgy|bml)@|\bssh\s+-p\b|"
                         r"\b\w+server\w*|\bserver\d\w*|\bDESKTOP-\w+|\bgh[pousr]_\w{10,}|github_pat_\w+", re.I)


def now_scan(root=None, today=None):
    """지금 한 장의 (오류, 경고). ⛔ 못 하는 것: 적힌 상태가 사실인지는 모른다 — 길이 · 날짜 · 주소 · 경로만 본다."""
    root = Path(root or REPO)
    today = today or datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()
    p, err, warn = root / NOW_REL, [], []
    if not p.is_file():
        return [f"{NOW_REL} 없음 — 지금 상태 한 장 (새 세션이 저절로 읽는다)"], warn
    t = p.read_text(encoding="utf-8", errors="replace")
    n = len(t.rstrip("\n").split("\n"))
    if n > NOW_LINES:
        err.append(f"{NOW_REL}: {n} 줄 > {NOW_LINES} — 지난 일은 kb/open_items.md 의 접힌 기록으로 옮긴다")
    if len(t) > NOW_CHARS:
        err.append(f"{NOW_REL}: {len(t):,} 자 > {NOW_CHARS:,} — 자세한 것은 트랙 줄로 옮긴다")
    for i, line in enumerate(t.split("\n"), 1):
        if NOW_ADDRESS.search(line):
            err.append(f"{NOW_REL}:{i}: 주소 · 계정 · 토큰처럼 보이는 글 — 공개 저장소다")
    err += [f"{NOW_REL}: 깨진 경로 — {x}" for x in sorted(set(PATH_RE.findall(t))) if not (root / x).exists()]
    heads = {x[3:].strip() for x in t.split("\n") if x.startswith("## ")}
    err += [f"{NOW_REL}: 절 제목 '## {h}' 이 없다 — 웹앱 첫 화면이 이 글자 그대로 찾는다 (덧붙일 말은 본문에 쓴다)" for h in NOW_HEADS if h not in heads]
    m = NOW_DATE.search(t)
    try:
        age = (today - datetime.date.fromisoformat(m.group(1))).days if m else None
    except ValueError:
        age = None
    if age is None:
        err.append(f"{NOW_REL}: '최종 갱신 YYYY-MM-DD' 가 없다")
    elif age > NOW_DAYS:
        warn.append(f"{NOW_REL}: {age} 일 묵었다 — 지금 상태를 고치고 날짜를 바꾼다")
    c = root / "CLAUDE.md"
    fence, seen = False, False
    for line in (c.read_text(encoding="utf-8", errors="replace").split("\n") if c.is_file() else []):
        if line.lstrip().startswith("```"):
            fence = not fence
        seen |= not fence and line.strip() == NOW_IMPORT
    if not seen:
        err.append(f"CLAUDE.md 에 불러오기 줄 `{NOW_IMPORT}` 이 없다 (한 줄에 그것만 · 백틱이나 코드 상자 안이면 안 불러온다)")
    return err, warn


# ── 기계별 규칙 파일 (사용자 2026-12-28 *'네 가지 권고대로'* 의 B) ──────────────────────────
#   .claude/rules/*.md 는 머리글의 paths 에 맞는 파일을 열 때만 뜬다 — CLAUDE.md 가 이름을 안 대거나 무늬에 맞는 파일이 없으면 아무도 못 읽는 규칙이 된다.
RULES_DIR = ".claude/rules"
RULES_RE = re.compile(r"\.claude/rules/[\w-]+(?:\.[\w-]+)*\.md")
RULES_ALWAYS = {f"{RULES_DIR}/machine-blocks.md"}       # 늘 실려야 하는 것 — paths 가 있으면 묻고 답하는 때와 압축 뒤에 없다 (12-29 조수가 찾음)


def rules_scan(root=None, files=None):
    """기계별 규칙 파일의 오류. ⛔ 못 하는 것: 규칙이 맞는 말인지 · 제때 떴는지는 모른다 — 이름 · 머리글 · 무늬만 본다."""
    root = Path(root or REPO)
    have = {f"{RULES_DIR}/{p.name}": p for p in sorted((root / RULES_DIR).glob("*.md"))}
    c = root / "CLAUDE.md"
    said = set(RULES_RE.findall(c.read_text(encoding="utf-8", errors="replace"))) if c.is_file() else set()
    err = [f"CLAUDE.md 가 대는 규칙 파일이 없다 — {x}" for x in sorted(said - set(have))]
    err += [f"{x}: CLAUDE.md 가 이름을 대지 않는다 — 맞는 파일을 열지 않으면 아무도 못 읽는다" for x in sorted(set(have) - said)]
    if have and files is None:
        files = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True, check=True).stdout.decode("utf-8", "replace").split("\0")
    for x, p in have.items():
        m = re.match(r"---\n(.*?)\n---\n", p.read_text(encoding="utf-8", errors="replace"), re.S)
        if x in RULES_ALWAYS:
            if m and re.search(r"^paths:", m.group(1), re.M):
                err.append(f"{x}: 늘 실려야 하는 파일인데 paths 가 있다 — 압축되면 사라진다")
            continue
        pats = re.findall(r'^ +- "([^"]+)"$', m.group(1), re.M) if m and re.search(r"^paths:$", m.group(1), re.M) else []
        if not pats:
            err.append(f"{x}: 머리글에 paths 가 없다 — 그러면 늘 실려서 나눈 뜻이 없다")
        for g in pats:
            rx = re.escape(g if "/" in g else "**/" + g).replace(r"\*\*/", "(?:.*/)?").replace(r"\*\*", ".*").replace(r"\*", "[^/]*")
            if not any(map(re.compile(rx).fullmatch, files)):
                err.append(f"{x}: 무늬 '{g}' 에 맞는 파일이 없다 — 이 줄로는 안 뜬다")
    return err


def parse_fm(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None, text
    fm = {}
    for line in m.group(1).splitlines():
        km = re.match(r"^([A-Za-z][A-Za-z0-9_]*):\s*(.*)$", line)
        if km:
            fm[km.group(1)] = km.group(2).strip()
    return fm, text[m.end():]


def all_pages():
    out = []
    for d in MANAGED:
        dd = KB / d
        if dd.is_dir():
            out += sorted(dd.glob("*.md"))
    return out


def title_of(p, fm):
    if fm and fm.get("title"):
        return fm["title"].strip('"')
    for line in p.read_text(errors="ignore").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return p.stem


# ─────────────────────────────────────────────────────────────────────────────
def cmd_lint():
    errors, warnings = [], []
    # 🔴 2026-08-31 — 나이만 보는 규칙은 '회신이 왔는데 status 가 대기' 를 못 봤다.
    #   프롬프트 27건이 그렇게 굳어 있었다. 증거와 status 의 **모순**을 직접 본다.
    try:
        _, _contra = review_chain()
        for _n, _st, _why in _contra:
            warnings.append("kb/reviews/%s: status '%s' 인데 %s" % (_n, _st, _why))
    except Exception as _e:                                      # noqa: BLE001
        warnings.append("리뷰 사슬 검사 실패: %r" % _e)
    legacy_missing = []            # 레거시 문서의 깨진 경로 (요약 출력)
    pages = all_pages()
    n_fm = 0
    today = datetime.date.today()

    for p in pages:
        text = p.read_text(errors="ignore")
        fm, body = parse_fm(text)
        rel = p.relative_to(REPO)
        has_fm = fm is not None
        if has_fm:
            n_fm += 1
            for k in REQ_KEYS:
                if k not in fm:
                    errors.append(f"{rel}: frontmatter 에 `{k}` 없음")
            for k, allowed in ENUMS.items():
                v = fm.get(k, "")
                if v and v not in allowed:
                    errors.append(f"{rel}: `{k}: {v}` ∉ {sorted(allowed)}")
            if fm.get("verificationStatus") == "verified" and \
                    ("verifiedAt" not in fm or "verifiedBy" not in fm):
                errors.append(f"{rel}: verified 인데 verifiedAt/verifiedBy 없음")
            if fm.get("evidenceScope") == "single-source" and fm.get("confidence") == "high":
                warnings.append(f"{rel}: single-source 인데 confidence high — 근거 폭이 상한 (SCHEMA)")
            if fm.get("authoredBy") == "agent" and "effort" not in fm:
                warnings.append(f"{rel}: authoredBy agent 인데 effort 없음")
            # 고여 있는 대기 문서 — 오늘 만든 '회신 대기' 류가 조용히 늙는 것 방지
            st = fm.get("status", "")
            ref_date = fm.get("updated") or fm.get("date") or ""
            try:
                dd = datetime.date.fromisoformat(ref_date)
                if STALE_STATUS.search(st) and (today - dd).days > STALE_DAYS:
                    warnings.append(f"{rel}: status '{st}' 인 채 {(today - dd).days}일 — "
                                    f"닫혔으면 status 갱신, 아니면 후속 조치")
            except ValueError:
                if ref_date:
                    errors.append(f"{rel}: date/updated 파싱 불가: {ref_date}")
            if p.parent.name == "questions":
                stq = fm.get("status", "")
                if stq not in RQ_STATUS:
                    errors.append(f"{rel}: questions/ 는 status ∈ {sorted(RQ_STATUS)} (지금 '{stq}')")
                for sec in RQ_SECTIONS:
                    if sec not in body:
                        errors.append(f"{rel}: 필수 절 없음 — '{sec}'")
            if p.parent.name == "syntheses":
                for sec in SY_SECTIONS:
                    if sec not in body:
                        errors.append(f"{rel}: 필수 절 없음 — '{sec}'")
        elif p.parent.name in ("questions", "syntheses"):
            errors.append(f"{rel}: 신설 디렉터리는 frontmatter 필수 (tools/kb_wiki.py new)")

        # 경로 인용 존재 검사 — 이 repo 의 '링크' 검사.
        # 'lint-skip-path' 가 있는 줄은 제외 (존재하지 않는 경로의 인용/역사 기록용 —
        # 예: 리뷰어가 잘못 인용한 파일명, repo 미수록 서버 전용 스크립트 목록).
        seen_tok = set()
        for line in text.splitlines():
            if "lint-skip-path" in line:
                continue
            for tok in PATH_RE.findall(line):
                if tok in seen_tok or SKIP_TOKEN.search(tok):
                    continue
                seen_tok.add(tok)
                if not (REPO / tok).exists():
                    if has_fm:
                        errors.append(f"{rel}: 깨진 경로 인용 — {tok}")
                    else:
                        legacy_missing.append(f"{rel}: {tok}")

    # index 신선도 — 생성물이 현실과 맞나
    idx = KB / "index.md"
    if not idx.is_file():
        errors.append("kb/index.md 없음 — python3 tools/kb_wiki.py index")
    else:
        m = re.search(r"managed-files: (\d+)", idx.read_text())
        if not m or int(m.group(1)) != len(pages):
            errors.append(f"kb/index.md 가 낡음 (기록 {m.group(1) if m else '?'} vs 실제 "
                          f"{len(pages)}) — python3 tools/kb_wiki.py index 재실행")

    # kb/reviews/INDEX.md 신선도 (경고).
    #   왜 (2026-09-09): INDEX 는 `reviews --write` 생성물인데 **아무도 신선도를 안 봤다.**
    #   실제로 BG·BH·BI 프롬프트가 실물엔 있고 INDEX 엔 없는 채로 굳어 있었고, 같은 이유로
    #   INDEX 의 모순 목록(5건)과 lint 의 모순(3건)이 서로 다른 말을 했다.
    #   ⛔ 여기서 자동 재생성하지 않는다 — 회신 원문/색인은 사람이 확인하고 쓴다.
    rev_idx = KB / "reviews" / "INDEX.md"
    if rev_idx.is_file():
        try:
            prompts_now, _contra = review_chain()
            idx_txt = rev_idx.read_text(errors="ignore")
            missing_rev = [n for n in prompts_now if n not in idx_txt]
            if missing_rev:
                warnings.append(
                    f"kb/reviews/INDEX.md 가 낡음 — 색인에 없는 프롬프트 {len(missing_rev)}건: "
                    + ", ".join(sorted(missing_rev)[:3])
                    + ("…" if len(missing_rev) > 3 else "")
                    + " → python3 tools/kb_wiki.py reviews --write")
            # 반박 두 곳 규칙 (사용자 2026-11-26) — 한 곳만 반입 · 대조표 없음 (경고)
            for n, r in sorted(prompts_now.items()):
                if r.get("two_site"):
                    warnings.append(f"반박 두 곳 규칙: {n} — {r['two_site']}")
        except Exception as e:                       # 색인 검사가 lint 를 죽이지 않게
            warnings.append(f"kb/reviews/INDEX.md 신선도 검사 실패: {e}")

    # cascade 풀 '47 종' 표지 (사용자 2026-12-16) — 표지 없는 줄은 오류 · 사라진 예외 글자는 경고.
    try:
        _p47, _p47_stale = pool47_scan()
        for _rel, _i, _line in _p47:
            errors.append(f"{_rel}:{_i}: '47 종' 에 표지 없음 — '(옛 06-29 판 · 지금 풀 91)' 을 붙이거나 "
                          f"다른 47 이면 tools/kb_wiki.py POOL47_EXEMPT_LINES 에 까닭과 함께 — {_line[:70]}")
        for _f, _s in _p47_stale:
            warnings.append(f"47 표지 예외가 낡음 — {_f} 에 '{_s}' 줄이 없다 (POOL47_EXEMPT_LINES 에서 빼요)")
    except Exception as _e:                                      # noqa: BLE001
        errors.append("47 표지 검사 실패: %r" % _e)

    # litdb 먼저 (사용자 2026-12-24) — 근거 원장 · 표 · 새 카드의 근거_논문 칸 · 새 요청서의 litdb 절.
    #   검사가 못 돌면 오류다 (조용히 건너뛰면 칸이 비어도 초록이 된다).
    try:
        sys.path.insert(0, str(REPO / "tools" / "litdb"))
        import basis as _basis
        _be, _bw = _basis.run_check(REPO)
        errors += ["litdb 근거: " + x for x in _be]
        warnings += ["litdb 근거: " + x for x in _bw]
    except Exception as _e:                                      # noqa: BLE001
        errors.append("litdb 근거 검사 실패: %r" % _e)

    # 지금 한 장 (사용자 2026-12-28) — 없음 · 길이 · 주소 · 불러오기 줄은 오류 · 이틀 넘게 묵으면 경고.
    _ne, _nw = now_scan()
    errors += _ne
    warnings += _nw

    # 기계별 규칙 파일 (사용자 2026-12-28 · B) — CLAUDE.md 가 대는 이름 · 머리글 · 무늬.
    try:
        errors += rules_scan()
    except Exception as _e:                                      # noqa: BLE001
        errors.append("기계별 규칙 파일 검사 실패: %r" % _e)

    # 트랙 단계표 (사용자 2026-12-28) — 웹앱의 홈과 트랙 화면이 읽는다. 깨진 경로 · 못 찾는 문장은 오류 · 허브나 결정보다 낡으면 경고.
    try:
        sys.path.append(str(REPO / "webapp"))
        import tracks as _tracks
        _te, _tw = _tracks.check()
        errors += _te
        warnings += _tw
    except Exception as _e:                                      # noqa: BLE001
        errors.append("트랙 단계표 검사 실패: %r" % _e)

    # litdb INDEX 커버리지 (경고 — litdb 는 자체 관리).
    # INDEX 가 여럿이다 (INDEX.md=DFT/전지 · INDEX_DEM.md=DEM …) — 전부 합쳐서 본다.
    idx_files = sorted((REPO / "litdb").glob("INDEX*.md"))
    if idx_files:
        it = "\n".join(f.read_text(errors="ignore") for f in idx_files)
        missing = [f.stem for f in sorted((REPO / "litdb" / "papers").glob("*.md"))
                   if f.stem not in it and not f.stem.startswith("_")]
        if missing:
            warnings.append(f"litdb INDEX*.md 어디에도 없는 digest {len(missing)}개: "
                            + ", ".join(missing[:5]) + ("…" if len(missing) > 5 else ""))

    print("=== kb lint ===")
    print(f"문서 {len(pages)}개 (frontmatter {n_fm} · 레거시 {len(pages) - n_fm} — 소급 없음)")
    print(f"\nERRORS ({len(errors)}):")
    for e in errors:
        print(" ✗", e)
    print(f"\nWARNINGS ({len(warnings)}):")
    for w in warnings:
        print(" ⚠", w)
    # 레거시 깨진 경로는 **한 줄 요약만** — 소급 수정을 안 하므로 매번 20줄을 찍는 건
    # 순수 낭비다(전체 출력의 85%였다). 목록이 필요하면 `lint --legacy`.
    if legacy_missing:
        if "--legacy" in sys.argv:
            print(f"\n레거시 깨진 경로 {len(legacy_missing)}건 (소급 수정 안 함):")
            for x in legacy_missing:
                print("  ·", x)
        else:
            print(f"\n레거시 깨진 경로 {len(legacy_missing)}건 (목록은 lint --legacy)")
    if not errors:
        print("\nRESULT: 0 errors")
    return 1 if errors else 0


# ─────────────────────────────────────────────────────────────────────────────
def _fm_of(p):
    fm, _ = parse_fm(p.read_text(errors="ignore"))
    return fm or {}


def _mark_of(p, fm):
    """index 한 줄에 붙는 표시. ⚠ 2026-09-09 — `explored` 를 **반전**했다.

    종전에는 `explored: false` 에 ○미열람을 붙였는데 실측 146/147 이 false 라
    표시가 목록 전체에 붙어 표시 구실을 못 했다. **적은 쪽이 신호다** — 사람이 읽은
    것에만 ✔ 를 붙인다. (`explored` 는 사람만 true 로 바꾼다 — SCHEMA.)
    """
    mark = ""
    vs = fm.get("verificationStatus", "")
    if vs == "retracted":
        mark += " ⛔철회"
    elif vs == "disputed":
        mark += " ⚠disputed"
    if fm.get("explored") == "true":
        mark += " ✔읽음"
    if p.parent.name == "questions":
        mark += f" [{fm.get('status', '?')}]"
    return mark


def _meta_of(fm):
    """`updated` 와 `status` 를 한 줄 꼬리로. 없으면 빈 문자열 (레거시는 조용히 넘어간다)."""
    up = (fm.get("updated") or fm.get("date") or "").strip()
    st = (fm.get("status") or "").strip().strip('"')
    if len(st) > 40:
        st = st[:38] + "…"
    bits = " · ".join(x for x in (up, st) if x)
    return f"  ({bits})" if bits else ""


def cmd_index():
    pages = all_pages()
    lines = ["# kb 카탈로그 (생성물 — 손으로 고치지 말 것)", "",
             f"> `python3 tools/kb_wiki.py index` 가 만든다 · {datetime.date.today()} · "
             f"managed-files: {len(pages)}", "",
             "규칙: kb/SCHEMA.md · 코드 체계: kb/CODES.md · 열린 질문: kb/questions/ · "
             "논지 카드: kb/syntheses/ · 원장: kb/open_items.md · 문헌: litdb/INDEX.md", "",
             "값 = `db/properties/canonical_registry.json` · 금지 = "
             "`db/properties/citation_hazards.json` · 판정 = `db/governance/decisions.json` · "
             "리뷰 = `kb/reviews/INDEX.md`", ""]

    # ── 최근 갱신 (updated 기준) ────────────────────────────────────────────
    #   왜: 목록이 폴더별 알파벳순이라 '최근 2주에 뭐가 바뀌었나' 를 못 본다.
    #   실제로 제일 크게 소리치는 문서(대문자 파일명)가 제일 낡은 일이 벌어졌다.
    dated = []
    for p in pages:
        fm = _fm_of(p)
        up = (fm.get("updated") or fm.get("date") or "").strip()
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", up):
            dated.append((up, p, fm))
    dated.sort(key=lambda x: x[0], reverse=True)
    if dated:
        lines.append(f"## 최근 갱신 상위 20 (frontmatter `updated` 기준 · 전체 {len(dated)}건)")
        for up, p, fm in dated[:20]:
            st = (fm.get("status") or "").strip().strip('"')
            if len(st) > 40:
                st = st[:38] + "…"
            lines.append(f"- {up} · `kb/{p.parent.name}/{p.name}` — {title_of(p, fm)}"
                         + (f" · {st}" if st else "") + _mark_of(p, fm))
        lines += ["", "⚠ frontmatter 없는 레거시 문서는 이 목록에 안 뜬다 "
                  "(날짜를 기계로 읽을 수 없다 — SCHEMA 상 소급하지 않는다).", ""]

    for d in MANAGED:
        dd = KB / d
        if not dd.is_dir():
            continue
        files = sorted(dd.glob("*.md"))
        if not files:
            continue
        lines.append(f"## {d}/ ({len(files)})")
        for p in files:
            fm = _fm_of(p)
            lines.append(f"- `kb/{d}/{p.name}` — {title_of(p, fm)}"
                         f"{_mark_of(p, fm)}{_meta_of(fm)}")
        lines.append("")
    for d in SUMMARIZED:
        dd = KB / d
        if dd.is_dir():
            n = len(list(dd.glob("*")))
            lines.append(f"## {d}/ — {n}개 (생성물/템플릿, 목록 생략)")
    lines += ["", f"## litdb/ — digest {len(list((REPO / 'litdb' / 'papers').glob('*.md')))}개 "
              f"(정본 목록: litdb/INDEX.md)"]
    (KB / "index.md").write_text("\n".join(lines) + "\n")
    print(f"→ kb/index.md (관리 문서 {len(pages)}개)")
    return 0


# ─────────────────────────────────────────────────────────────────────────────
SCAFFOLD_RQ = """## 질문

(1문장)

## 왜 중요한가

## 가설

## Evidence For

## Evidence Against

## 결정 실험

무엇이 이 질문을 결판내나.

## Status Log

- {today}: 카드 생성.
"""
SCAFFOLD_SY = """## Thesis

(1문장)

## Argument

## Counter-arguments

(반론은 **보존** — 반박되더라도 지우지 않고 반박을 병기)

## Gap

(아직 비어 있는 근거)
"""


def cmd_new(d, slug):
    if not (KB / d).is_dir():
        sys.exit(f"⛔ kb/{d} 가 없다 (관리 대상: {', '.join(MANAGED)})")
    p = KB / d / f"{slug}.md"
    if p.exists():
        sys.exit(f"⛔ 이미 있다: {p}")
    today = datetime.date.today().isoformat()
    fm = ["---", f"title: {slug}", f"date: {today}", f"updated: {today}", "tags: []",
          "status: open" if d == "questions" else "status: 진행",
          "confidence: medium", "verificationStatus: unverified", "explored: false",
          "authoredBy: agent", "effort: medium", "claimType: empirical",
          "evidenceScope: single-source"]
    if d == "questions":
        fm.append("feedsInto: ")
    if d == "syntheses":
        fm.append("targetVenue: ")
    fm.append("---")
    body = SCAFFOLD_RQ.format(today=today) if d == "questions" else \
        SCAFFOLD_SY if d == "syntheses" else "\n# " + slug + "\n"
    p.write_text("\n".join(fm) + "\n\n" + body)
    print(f"→ {p}\n   (index 재생성 잊지 말 것: python3 tools/kb_wiki.py index)")
    return 0



# ── env: 낡을 수 있는 환경 주장 ──────────────────────────────────────────────
#   왜 필요한가 (2026-08-12): kb 가 "Nd frozen-4f PP 없음"·"gabia 에 neb.x 미설치" 라고
#   적고 있었는데 둘 다 **있었다**. 후자는 "UMA NEB 로 전체 대체" 라는 설계 결정의
#   근거였다. 판정·논거는 안 낡지만 **환경 상태는 낡는다** — 그걸 골라내 검증 가능하게 한다.
#
#   이 검사가 **못 하는 것**: 문장의 뜻을 이해하지 못한다. 패턴으로 후보를 고를 뿐이라
#   오탐이 섞인다. 사람이 목록을 보고 고르라고 만든 것이지 자동 판정기가 아니다.
EXIST_WORDS = ("미설치", "설치", "없다", "없음", "있다", "존재", "빌드에", "하나뿐",
               "처음부터 없", "안 들어", "못 찾", "빠져")
ART_RE = re.compile(r"(/(?:data|scratch|home|opt|usr)/[\w./+-]+|~/[\w./+-]+|"
                    r"\b\w+\.x\b|\b[\w.+-]+\.UPF\b|\bconda\b|\bpseudo\b)")
#: 검증 명령이 근처에 있으면 "재확인 가능" 으로 본다
VERIFY_HINT = re.compile(r"(ls |which |pgrep|--inventory|watch_|nvidia-smi|test -[fdx])")


#: 바로 아래에 이 표시가 붙은 주장은 **이미 정정/해소**된 것이다. 계속 띄우면
#:  도구가 늑대소년이 되고 아무도 안 읽는다 (2026-08-12: neb.x 2건이 그랬다).
CORRECTED_RE = re.compile(r"낡음|정정|해소|폐기|superseded|⛔|✅")


def scan_env(root=None):
    """(파일, 줄번호, 문장, 아티팩트들, 검증힌트있음, 정정됨) 목록."""
    hits = []
    for f in sorted((root or KB).rglob("*.md")):
        if f.name in ("index.md", "SCHEMA.md"):
            continue
        try:
            lines = f.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        for i, ln in enumerate(lines, 1):
            if not any(w in ln for w in EXIST_WORDS):
                continue
            arts = sorted(set(ART_RE.findall(ln)))
            if not arts:
                continue
            near = "\n".join(lines[max(0, i - 4):i + 3])
            # 아래 4줄 안에 정정 표시가 있으면 이미 손본 주장이다
            below = "\n".join(lines[i:i + 4])
            corrected = bool(CORRECTED_RE.search(below))
            try:
                rel = str(f.relative_to(REPO))
            except ValueError:
                rel = str(f)                      # selftest 의 임시 경로
            hits.append((rel, i, ln.strip()[:150], arts,
                         bool(VERIFY_HINT.search(near)), corrected))
    return hits


def cmd_env(as_script=False):
    hits = scan_env()
    arts = {}
    for f, i, _ln, aa, _v, _c in hits:
        for a in aa:
            arts.setdefault(a, []).append(f"{f}:{i}")
    if as_script:
        print("#!/usr/bin/env bash")
        print("# kb 의 환경 주장 검증 — 서버에서 돌리고 출력을 그대로 회수한다.")
        print("# (kb_wiki.py env --script 로 생성. 손으로 고치지 말 것)")
        for a in sorted(arts):
            if a in ("conda", "pseudo"):
                continue
            # ⚠ `(ls ... | head -1) || echo MISSING` 은 종료코드가 head 것이라
            #   **MISSING 이 절대 안 찍힌다**. 변수에 받아 비어 있는지로 판정한다.
            if a.endswith(".x") and "/" not in a:
                print(f'p=$(ls -d /data/apps/qe-*/bin/{a} /data/work/apps/qe-*/bin/{a} '
                      f'/scratch/*/kgy/apps/qe-*/bin/{a} 2>/dev/null | head -1); '
                      f'printf "%-42s %s\\n" "{a}" "${{p:-MISSING}}"')
            else:
                print(f'printf "%-42s %s\\n" "{a}" '
                      f'"$([ -e \'{a}\' ] && echo OK || echo MISSING)"')
        return 0
    fixed = [h for h in hits if h[5]]
    noverify = [h for h in hits if not h[4] and not h[5]]
    print(f"환경 주장 후보 {len(hits)}건 · 아티팩트 {len(arts)}종 · "
          f"이미 정정됨 {len(fixed)}건 · 검증 명령도 정정도 **없는** 것 "
          f"{len(noverify)}건" + ("  (정정본 목록은 --corrected)" if fixed else ""))
    print("\n── 아티팩트별 (많이 언급된 순) ──")
    for a, where in sorted(arts.items(), key=lambda kv: -len(kv[1]))[:18]:
        print(f"  {a:38s} {len(where):2d}곳  {', '.join(where[:3])}"
              + (" …" if len(where) > 3 else ""))
    if fixed and "--corrected" in sys.argv:
        print("\n── 이미 정정된 주장 (참고) ──")
        for f, i, ln, _aa, _v, _c in fixed[:20]:
            print(f"  {f}:{i}\n     {ln[:100]}")
    print("\n── 검증 명령도 정정도 없는 주장 (여기부터 낡는다) ──")
    for f, i, ln, aa, _v, _c in noverify[:20]:
        print(f"  {f}:{i}\n     {ln}")
    if len(noverify) > 20:
        print(f"  … 외 {len(noverify) - 20}건")
    print("\n검증 스크립트:  python3 tools/kb_wiki.py env --script > /tmp/chk.sh"
          "  → 서버에서 bash /tmp/chk.sh")
    return 0


def selftest_env():
    import tempfile
    td = Path(tempfile.mkdtemp(prefix="kbenv_"))
    ok = True

    def chk(c, m):
        nonlocal ok
        print(("  ✓ " if c else "  ✗ ") + m)
        ok &= bool(c)

    (td / "a.md").write_text("- **QE neb.x**: 미설치 (확인됨, 2026-06-01)\n")
    (td / "b.md").write_text("갭은 fixed-occ nscf 고유값이 정본이다. DOS 문턱 판독 금지.\n")
    (td / "c.md").write_text("확인:  ls /data/apps/qe/bin/ph.x\n\nph.x 가 빌드에 없다.\n")
    (td / "d.md").write_text("Nd UPF 가 /data/work/pseudo 에 하나뿐이고 z=14.0 이다.\n")
    h = scan_env(td)
    files = {x[0].split("/")[-1] for x in h}
    chk("a.md" in files, "존재 주장 + 바이너리 → 잡는다")
    chk("d.md" in files, "존재 주장 + 경로 → 잡는다")
    # 음성: 판정·논거 문장은 잡으면 안 된다 (그건 안 낡는다)
    chk("b.md" not in files, "판정 문장(환경 아님)은 **안 잡는다**")
    # 검증 명령이 근처에 있으면 '없는 것' 목록에서 빠져야 한다
    cc = [x for x in h if x[0].endswith("c.md")]
    chk(bool(cc) and cc[0][4], "근처에 ls 가 있으면 '검증 가능' 으로 표시")
    aa = [x for x in h if x[0].endswith("a.md")]
    chk(bool(aa) and not aa[0][4], "검증 명령 없으면 '없음' 으로 표시")
    # ── 정정 감지 (2026-08-12) ──
    #   이미 손본 주장을 계속 띄우면 도구가 늑대소년이 되고 아무도 안 읽는다.
    #   실제로 neb.x 2건이 정정 주석까지 붙었는데 매번 최상위로 올라왔다.
    chk(bool(aa) and not aa[0][5], "정정 주석 없으면 corrected=False")
    (td / "e.md").write_text(
        "- **QE neb.x**: 미설치 (확인됨, 2026-06-01)\n\n"
        "> ⛔ **낡음 (2026-08-12 정정)** — 있다. /data/apps/qe-7.4.1-gpu/bin/neb.x\n")
    ee = [x for x in scan_env(td) if x[0].endswith("e.md") and "미설치" in x[2]]
    chk(bool(ee) and ee[0][5], "바로 아래 정정 주석 → corrected=True")
    # ★ 음성: **멀리 떨어진** 정정은 그 주장의 것이 아니다 (4줄 창 밖)
    (td / "f.md").write_text(
        "- **QE neb.x**: 미설치\n" + "\n" * 8 + "> ⛔ 낡음 — 다른 얘기\n")
    ff = [x for x in scan_env(td) if x[0].endswith("f.md")]
    chk(bool(ff) and not ff[0][5],
        "멀리 있는 정정은 안 세어 준다 (아무 ⛔ 나 있으면 통과가 아니다)")
    import shutil
    shutil.rmtree(td, ignore_errors=True)
    print("selftest PASS" if ok else "selftest FAIL")
    return 0 if ok else 1



# ── 리뷰 사슬 (2026-08-31) ────────────────────────────────────────────────
#: 프롬프트 파일명 규약: codex_<라벨>_prompt_<주제>_<날짜>.md
#: 회신 파일명은 **라벨이 어긋난다** — 실물에 둘 다 있다:
#:    codex_AT_reply_...  ← codex_AT_prompt_...   (같은 라벨)
#:    codex_AV_reply_...  ← codex_AU_prompt_...   (다음 라벨)
#: 그래서 파일명으로 짝을 추측하지 않는다. 본문의 `요청:` 역링크가 정본이고,
#: 없으면 주제 slug 일치를 쓴다.
#: ⚠ 파일명 날짜는 `2026_08_31` — **밑줄**이다 (frontmatter 의 `2026-08-31` 과 다르다)
#: ⛔ 2026-09-22 — 접두어를 `codex_` 로 **하드코딩**하고 있었다. 사슬이 codex 하나뿐이라
#:   그동안 안 드러났는데, 다른 상대와의 왕복(`li2s1a_BS_*`)을 넣자마자 **색인에서 조용히
#:   빠졌다**. 파일은 있는데 INDEX 에 안 나오는 종류의 침묵이라 다음 사람이 "회신 안 했네"
#:   로 읽는다. ⇒ 접두어를 **채널 이름**으로 일반화한다 (소문자·숫자, 예: codex · li2s1a).
#:   ⚠ 라벨(A–BS)은 **채널마다 독립**이다 — 같은 라벨이 두 채널에 있을 수 있다.
REV_CHAN = r"(?P<chan>[a-z][a-z0-9]*)"
REV_PROMPT = re.compile(r"^" + REV_CHAN + r"_([A-Z]{1,2}\d?)_prompt_(.+)_(\d{4}_\d{2}_\d{2})\.md$")
REV_REPLY = re.compile(r"^" + REV_CHAN + r"_([A-Z]{1,2}\d?)_(?:reply_)?(.+?)(?:_reply)?_(\d{4}_\d{2}_\d{2})\.md$")
#: status 가 이 꼴이면 '아직 안 보냈다' 는 주장이다
REV_WAITING = re.compile(r"발송\s*(대기|전)|미발송")
#: 회신 본문이 프롬프트를 가리키는 역링크
REV_BACKLINK = re.compile(r"요청[:\s]*`?(kb/reviews/[^\s`]+\.md)`?")
#: 판정을 인용한 흔적 — 회신에만 있는 것들 (P0 번호·해제조건·Q 답)
REV_VERDICT = re.compile(r"회신\s+([A-Z]{1,2}\d?)\s*(?:P0|P1|해제조건|판정|Q\d)")
#: 반박 두 곳 규칙 (사용자 2026-11-26 · CLAUDE.md §반박 두 곳 규칙) — 같은 요청서를
#:   Codex 와 agy (Antigravity) 두 곳에 준다. 그래서 한 요청서에 회신이 **둘** 붙는다.
#:   ⚠ 종전 짝짓기는 역링크 회신을 **하나만** 잡고 멈췄다 — 둘이 오면 정렬상 먼저인
#:   `agy_` 가 '그 회신' 이 되고 `codex_` 회신은 색인에서 조용히 빠졌을 것이다.
#:   agy 판정은 ⚑보조 표지 — Codex 와 같은 무게로 '확인됨' 처리하지 않는다.
REV_AUX_CHANS = frozenset({"agy"})
REV_TWO_SITE = ("codex", "agy")
#: 이 날짜 (포함) 이후 요청서부터 두 곳 회신 + 대조표를 기대한다 (그 전 요청서는 안 본다)
REV_TWO_SITE_FROM = "2026-11-26"
#: 두 회신을 항목별로 묶은 대조표 (일치 · 엇갈림 · 우리 재현 · 처분) — 본문에 `요청:` 역링크
REV_RECON = re.compile(r"^" + REV_CHAN + r"_([A-Z]{1,2}\d?)_reconcile_(.+)_(\d{4}_\d{2}_\d{2})\.md$")


def _primary_reply(replies):
    """한 요청서에 붙은 회신들 중 '주 회신' — 보조 채널(agy)이 아닌 첫 것.

    보조 채널 회신만 있으면 그것을 돌려주되, 표지는 호출 쪽이 ⚑보조 로 단다.
    입력 순서(정렬된 파일명)를 그대로 따른다 — 보조 채널이 없으면 종전 동작과 같다.
    """
    if not replies:
        return None
    return next((r for r in replies if r["chan"] not in REV_AUX_CHANS), replies[0])


def _two_site_issue(date, replies, recons):
    """반박 두 곳 규칙에서 빠진 것 한 줄 (없으면 None).

    · 규칙 시작일 전 요청서 · 두 반박창 어느 쪽 회신도 없는 요청서 (아직 미반입 · 내부 검토) 는 안 본다.
    · 한 곳 회신만 반입 → 경고 (두 결과는 함께 반입한다).
    · 두 곳 회신이 다 있는데 대조표가 없음 → 경고.
    ⛔ 못 하는 것: 대조표 **내용** (엇갈린 칸을 사용자에게 물었는지 · agy 표지) 은 안 본다.
    """
    if date < REV_TWO_SITE_FROM:
        return None
    chans = {r["chan"] for r in replies}
    got = [c for c in REV_TWO_SITE if c in chans]
    if not got:
        return None
    if len(got) < len(REV_TWO_SITE):
        miss = [c for c in REV_TWO_SITE if c not in chans]
        return ("한 곳 회신만 반입 (%s 있음 · %s 없음) — 두 결과는 함께 반입한다 "
                "(그쪽 회신 본문에 `요청:` 역링크가 있나?)" % ("·".join(got), "·".join(miss)))
    if not recons:
        return "두 곳 회신은 있는데 대조표 (`<채널>_<라벨>_reconcile_…`) 가 없다"
    return None


def review_chain():
    """kb/reviews 를 훑어 (프롬프트, 회신, 모순) 을 낸다.

    → (records, contradictions)
      records: dict(label, prompt, date, status, reply, answered_by, evidence)

    ⛔ 이 함수가 **못 하는 것**
      · 회신이 대화에만 있고 파일이 없으면 `reply=None` 이다 — 인용 흔적으로
        '받았다' 고 **추정**할 뿐 원문을 복원하지 못한다.
      · 라벨이 캠페인 사이에 재사용된다 (S·T·U 가 각 2개). 인용 횟수는 두 캠페인이
        **합산**되므로 라벨만으로 어느 쪽인지 못 가른다 — 그래서 인용은 보조 증거다.
    """
    rd = REPO / "kb" / "reviews"
    prompts, replies, recons = {}, [], []
    for p in sorted(rd.glob("*.md")):
        m = REV_PROMPT.match(p.name)
        if m:
            fm, _ = parse_fm(p.read_text(errors="ignore"))
            prompts[p.name] = {"label": m.group(2), "slug": m.group(3),
                               "date": m.group(4).replace("_", "-"), "path": p,
                               "chan": m.group("chan"),
                               "status": (fm or {}).get("status", "(frontmatter 없음)")}
            continue
        if REV_RECON.match(p.name):                 # 두 곳 회신 대조표 (회신이 아니다)
            bl = REV_BACKLINK.search(p.read_text(errors="ignore"))
            recons.append({"name": p.name, "backlink": bl.group(1) if bl else None})
            continue
        if "_reply" in p.name:
            m2 = REV_REPLY.match(p.name)
            t = p.read_text(errors="ignore")
            bl = REV_BACKLINK.search(t)
            replies.append({"path": p, "name": p.name,
                            "label": m2.group(2) if m2 else "?",
                            "slug": m2.group(3) if m2 else "",
                            "chan": m2.group("chan") if m2 else "?",
                            "backlink": bl.group(1) if bl else None})
    # 판정 인용 (보조 증거) — repo 전체에서
    cited = {}
    for f in list((REPO / "kb").rglob("*.md")) + list((REPO / "db").rglob("*.json")):
        try:
            t = f.read_text(errors="ignore")
        except OSError:
            continue
        for m in REV_VERDICT.finditer(t):
            cited[m.group(1)] = cited.get(m.group(1), 0) + 1

    _lab_n = {}
    for _r in prompts.values():
        _lab_n[_r["label"]] = _lab_n.get(_r["label"], 0) + 1
    # ⛔⛔ 2026-09-01 — 회신을 **소비**한다. 종전에는 각 요청이 전체 회신 목록을
    #   독립으로 훑어서, 이미 역링크로 임자가 정해진 회신을 **뒤 요청이 다시 물었다.**
    #   실물: `U_reply_polaron_S0` 는 본문에 `U_prompt_polaron_S0` 역링크가 있는데,
    #   같은 캠페인의 후속 요청 `V_prompt_polaron_S0` 가 3단계(슬러그 완전일치)에서
    #   그것을 가져가 "발송 대기인데 회신이 있다" 는 거짓 ERROR 를 냈다.
    #   같은 캠페인으로 리뷰를 여러 판 도는 우리 방식에서는 **매번** 터진다.
    #   ⇒ 단계를 셋 다 돌되, 앞 단계에서 임자가 정해진 회신은 뒤 단계에서 뺀다.
    _taken = set()
    # 2026-11-26 — 역링크 회신을 **전부** 붙인다 (반박 두 곳 규칙: Codex · agy 둘이 같은
    #   요청서를 가리킨다). 주 회신은 보조 채널(agy)이 아닌 첫 것 — 보조 채널이 없으면
    #   종전과 같은 회신이 주 회신이다 (11-26 실측: 역링크 회신이 둘인 요청서 0건 · 짝 불변).
    for name, rec in prompts.items():
        rec["reply"], rec["answered_by"], rec["evidence"] = None, None, []
        rec["replies"] = [r for r in replies
                          if r["backlink"] and r["backlink"].endswith(name)]
        rec["recons"] = [c["name"] for c in recons
                         if c["backlink"] and c["backlink"].endswith(name)]
        _taken.update(r["name"] for r in rec["replies"])
        prim = _primary_reply(rec["replies"])
        if prim:
            rec["reply"], rec["answered_by"] = prim["name"], prim["label"]
            rec["evidence"].append("회신 본문의 `요청:` 역링크"
                                   + (" · 회신 %d곳" % len(rec["replies"])
                                      if len(rec["replies"]) > 1 else ""))
    for name, rec in prompts.items():
        if not rec["reply"]:
            # 주제 slug 일치 (역링크 없는 판). ⚠ 완전일치만 보면 실물을 놓친다 —
            #   `X_bundle_reply` ↔ `X_prompt_prospective_bundle_ready`,
            #   `T_reply_polaron_pilot` ↔ `T_prompt_polaron_pilot_seeds`.
            #   그래서 **같은 라벨 안에서** 토큰 겹침으로 맺는다. 라벨을 고정하는
            #   것이 안전장치다 (라벨이 다르면 겹쳐도 맺지 않는다).
            _pt = set(rec["slug"].split("_"))
            # 보조 채널(agy)은 뒤로 — 역링크 없는 두 회신이 같은 주제로 걸리면 codex 가 먼저다
            #   (2026-11-26 · 정렬상 agy_ 가 먼저라 보조 회신이 주 회신이 될 뻔했다)
            for r in sorted(replies, key=lambda x: x["chan"] in REV_AUX_CHANS):
                if r["name"] in _taken:
                    continue                    # 역링크로 임자가 정해진 회신
                if r["label"] != rec["label"] or not r["slug"]:
                    continue
                _rt = set(r["slug"].split("_"))
                if _rt <= _pt or _pt <= _rt or len(_rt & _pt) >= 2:
                    rec["reply"], rec["answered_by"] = r["name"], r["label"]
                    rec["replies"].append(r)
                    rec["evidence"].append("같은 라벨 · 주제 토큰 일치 %s"
                                           % sorted(_rt & _pt))
                    _taken.add(r["name"])
                    break
        if not rec["reply"]:
            # ⚠ 라벨이 **어긋난** 짝: `AR_reply_c12_v15` ← `AQ_prompt_c12_v15`.
            #   역링크도 같은 라벨도 없으므로 주제가 **정확히 같을 때만** 맺는다
            #   (토큰 겹침으로 느슨하게 맺으면 캠페인이 섞인다).
            # 보조 채널(agy)은 뒤로 — 역링크 없는 두 회신이 같은 주제로 걸리면 codex 가 먼저다
            #   (2026-11-26 · 정렬상 agy_ 가 먼저라 보조 회신이 주 회신이 될 뻔했다)
            for r in sorted(replies, key=lambda x: x["chan"] in REV_AUX_CHANS):
                if r["name"] in _taken:
                    continue                    # 앞 단계에서 임자가 정해졌다
                if r["slug"] and r["slug"] == rec["slug"]:
                    rec["reply"], rec["answered_by"] = r["name"], r["label"]
                    rec["replies"].append(r)
                    rec["evidence"].append(
                        "⚠ 라벨 어긋남(%s→%s) · 주제 slug 완전일치"
                        % (rec["label"], r["label"]))
                    _taken.add(r["name"])
                    break
        # ⚠ 라벨이 **재사용**되면(S·T·U 가 각 2개) 인용 횟수는 두 캠페인이 합산된다.
        #   2026-08-31 실물: U(polaron S0)는 미발송인데 U(neutral_close)의 인용 11회를
        #   물려받아 '회신 수령' 으로 오판됐다. ⇒ 재사용 라벨은 인용을 **증거로 쓰지 않는다**.
        n = cited.get(rec["label"], 0)
        rec["label_reused"] = _lab_n.get(rec["label"], 0) > 1
        if n and not rec["label_reused"]:
            rec["evidence"].append("판정 인용 %d회" % n)
        elif n:
            rec["evidence"].append("⚠ 인용 %d회 — 라벨 재사용이라 **증거 아님**" % n)
        rec["cited"] = 0 if rec["label_reused"] else n
        # 반박 두 곳 규칙 (2026-11-26) — 빠진 것 한 줄 (경고 · lint 를 막지 않는다)
        rec["two_site"] = _two_site_issue(rec["date"], rec["replies"], rec["recons"])

    contra = []
    for name, rec in sorted(prompts.items()):
        if not REV_WAITING.search(str(rec["status"])):
            continue
        if rec["reply"]:
            contra.append((name, rec["status"],
                           "회신 파일이 있다: %s" % rec["reply"]))
        elif rec["cited"] >= 5:
            contra.append((name, rec["status"],
                           "판정이 %d회 인용됐다 — 회신을 받은 것으로 보인다 "
                           "(원문 파일 없음)" % rec["cited"]))
    return prompts, contra


def _reply_cell(r):
    """색인의 '회신' 칸 — 회신이 하나뿐이고 보조 채널이 아니면 종전과 같은 꼴.

    회신이 둘 이상이거나 보조 채널(agy)이거나 대조표가 있으면 전부 싣고,
    보조 채널 회신에는 ⚑보조 표지를 단다 (Codex 와 같은 무게로 읽히지 않게).
    """
    reps = r.get("replies") or []
    recons = r.get("recons") or []
    if not reps:
        return ("`%s`" % r["reply"]) if r.get("reply") else "—"
    if len(reps) == 1 and not recons and reps[0]["chan"] not in REV_AUX_CHANS:
        return "`%s`" % reps[0]["name"]
    parts = [("⚑보조 (확인됨 아님) `%s`" if x["chan"] in REV_AUX_CHANS else "`%s`")
             % x["name"] for x in reps]
    parts += ["대조표 `%s`" % c for c in recons]
    return " · ".join(parts)


def cmd_reviews(write=False):
    """리뷰 사슬을 산출물에서 재구성해 보여 준다 (`--write` 면 INDEX 갱신)."""
    prompts, contra = review_chain()
    print("프롬프트 %d건" % len(prompts))
    if contra:
        print("\n🔴 status 와 증거가 **모순**되는 것 %d건:" % len(contra))
        for n, st, why in contra:
            print("   %-56s [%s]\n        → %s" % (n, st, why))
    else:
        print("모순 0건")
    two = [(n, r["two_site"]) for n, r in sorted(prompts.items()) if r.get("two_site")]
    if two:
        print("\n⚠ 반박 두 곳 규칙에서 빠진 것 %d건 (경고):" % len(two))
        for n, why in two:
            print("   %-56s → %s" % (n, why))
    if write:
        L = ["---",
             'title: "리뷰 사슬 색인 — 프롬프트↔회신 (자동 생성)"',
             "date: %s" % datetime.date.today().isoformat(),
             "updated: %s" % datetime.date.today().isoformat(),
             "tags: [index, review, codex]", "status: 자동생성", "kind: index",
             "confidence: high", "verificationStatus: verified",
             "verifiedAt: %s" % datetime.date.today().isoformat(),
             "verifiedBy: tools/kb_wiki.py reviews --write (산출물에서 재구성)",
             "explored: false", "authoredBy: agent", "effort: low",
             "claimType: empirical", "evidenceScope: multi-source-primary",
             "---", "",
             "# 리뷰 사슬 색인", "",
             "> ⛔ **손으로 고치지 않는다.** `python3 tools/kb_wiki.py reviews --write` 로",
             "> 재생성한다. 정본은 `kb/reviews/` 의 실물 파일이다.", "",
             "회신 파일명의 라벨이 프롬프트와 **어긋나는 판이 섞여 있다**",
             "(`AT_reply`←`AT_prompt` 이지만 `AV_reply`←`AU_prompt`).",
             "그래서 짝은 파일명이 아니라 회신 본문의 `요청:` 역링크로 맺는다.", "",
             "> 🔁 **반박 두 곳 규칙 (사용자 2026-11-26 · CLAUDE.md §반박 두 곳 규칙)** —",
             "> 같은 요청서를 Codex 와 agy (Antigravity) 두 곳에 준다. 회신은 "
             "`codex_<라벨>_reply_…` · `agy_<라벨>_reply_…`",
             "> (둘 다 본문에 `요청:` 역링크), 대조표는 `claude_<라벨>_reconcile_…` "
             "(일치 · 엇갈림 · 우리 재현 · 처분).",
             "> agy 회신은 ⚑보조 표지 — Codex 와 같은 무게로 '확인됨' 처리하지 않는다. "
             "%s 이후 요청서에서 한 곳만 반입했거나 대조표가 없으면 아래에 경고한다."
             % REV_TWO_SITE_FROM, "",
             "| 라벨 | 날짜 | 프롬프트 | 회신 | status | 근거 |",
             "|---|---|---|---|---|---|"]
        for name, r in sorted(prompts.items(), key=lambda kv: (kv[1]["date"], kv[0])):
            L.append("| %s | %s | `%s` | %s | %s | %s |"
                     % (r["label"], r["date"], name, _reply_cell(r),
                        r["status"], "; ".join(r["evidence"]) or "—"))
        if contra:
            L += ["", "## 🔴 모순 (status 는 대기인데 증거는 회신 수령)", ""]
            L += ["- `%s` [%s] — %s" % c for c in contra]
        if two:
            L += ["", "## ⚠ 반박 두 곳 규칙에서 빠진 것", ""]
            L += ["- `%s` — %s" % t for t in two]
        (REPO / "kb" / "reviews" / "INDEX.md").write_text("\n".join(L) + "\n",
                                                          encoding="utf-8")
        print("\n→ kb/reviews/INDEX.md")
    return 1 if contra else 0


def selftest_reviews():
    """⛔음성 포함 — 모순 탐지가 실제로 도는가."""
    global REPO     # 끝-끝 시험이 임시 저장소로 잠깐 바꾼다 (finally 에서 되돌린다)
    ok = [True]

    def chk(c, m):
        print(("  ✔ " if c else "  ⛔ ") + m)
        if not c:
            ok[0] = False

    prompts, contra = review_chain()
    chk(len(prompts) > 10, "리뷰 사슬을 실물에서 읽는다 (%d 프롬프트)" % len(prompts))
    # 양성: 역링크가 있는 짝을 실제로 맺는가
    _bl = [n for n, r in prompts.items()
           if r["reply"] and "역링크" in " ".join(r["evidence"])]
    chk(bool(_bl), "회신 본문의 `요청:` 역링크로 짝을 맺는다 (%s)" % (_bl[:1] or "없음"))
    # ⛔음성: 대기 상태 + 회신 파일 → 모순으로 **잡혀야** 한다
    _fake = {"x.md": {"label": "ZZ", "slug": "s", "date": "2026-01-01",
                      "status": "발송 대기", "reply": "r.md", "cited": 0,
                      "evidence": [], "path": None}}
    _c = [(n, r["status"], "x") for n, r in _fake.items()
          if REV_WAITING.search(str(r["status"])) and r["reply"]]
    chk(len(_c) == 1, "[음성] 대기 상태인데 회신 파일이 있으면 모순으로 잡는다")
    chk(not REV_WAITING.search("회신 수령 — 후속 AB"),
        "[음성] '회신 수령' 은 대기로 세지 않는다")
    chk(bool(REV_WAITING.search("발송전")) and bool(REV_WAITING.search("발송 대기")),
        "'발송전'·'발송 대기' 두 표기를 다 잡는다 (실물에 둘 다 있다)")
    # ── 채널 접두어 (2026-09-22) — **`codex_` 를 하드코딩하고 있었다** ────────────
    #   사슬이 codex 하나뿐이라 안 드러났는데, `li2s1a_BS_*` 를 넣자마자 색인에서
    #   **조용히 빠졌다**. 파일은 있는데 INDEX 에 안 나오는 침묵이라 다음 사람이
    #   "회신 안 했네" 로 읽는다. 그리고 그 버그가 `internal_*` 회신도 통째로 가리고
    #   있었다 — 고치자마자 codex_W·codex_X 의 '대기인데 회신 있음' 모순 2건이 새로 떴다.
    _pm = lambda n: REV_PROMPT.match(n)
    _rm = lambda n: REV_REPLY.match(n)
    chk(bool(_pm("codex_BR_prompt_li2s_layer1_g2_density_2026_09_14.md")),
        "채널: 기존 `codex_` 는 그대로 읽는다 (회귀 방지)")
    chk(bool(_pm("li2s1a_BS_prompt_li2s_relax_provenance_2026_09_22.md")),
        "[음성] 다른 채널 `li2s1a_` 프롬프트도 읽는다 (이게 안 되면 색인에서 사라진다)")
    chk(bool(_rm("li2s1a_BS_reply_li2s_relax_provenance_2026_09_22.md")),
        "[음성] 다른 채널 회신도 읽는다")
    chk(bool(_rm("internal_Z2_reply_polaron_S0_2026_09_03.md")),
        "[음성] `internal_` 회신도 읽는다 — 이걸 놓쳐서 모순 2건이 가려져 있었다")
    _m = _pm("li2s1a_BS_prompt_li2s_relax_provenance_2026_09_22.md")
    chk(_m and _m.group("chan") == "li2s1a" and _m.group(2) == "BS",
        "[음성] 채널과 라벨을 **따로** 뽑는다 (chan=li2s1a · label=BS)")
    chk(not _pm("Codex_BS_prompt_x_2026_09_22.md"),
        "[음성] 대문자로 시작하는 접두어는 채널이 아니다 (라벨과 섞이면 안 된다)")
    chk(not _pm("codex_BS_prompt_x_2026-09-22.md"),
        "[음성] 날짜가 하이픈이면 안 받는다 — 파일명은 **밑줄** 규약이다")
    # ⛔음성: 파일명으로 짝을 추측하면 틀리는 실물 사례 (AV_reply ← AU_prompt)
    _au = [r for n, r in prompts.items() if n.startswith("codex_AU_prompt")]
    if _au:
        chk(_au[0]["reply"] and _au[0]["reply"].startswith("codex_AV_reply"),
            "[음성] 라벨이 어긋난 짝(AU 프롬프트 ← AV 회신)을 역링크로 맺는다")
    _aq = [r for n, r in prompts.items() if n.startswith("codex_AQ_prompt")]
    if _aq:
        chk(_aq[0]["reply"] and _aq[0]["reply"].startswith("codex_AR_reply"),
            "[음성] 역링크도 같은 라벨도 없는 짝(AQ←AR)을 주제 완전일치로 맺는다")
    # ⛔음성: 주제가 다르면 라벨이 어긋나도 **맺지 않는다** (캠페인 섞임 방지)
    chk(not any(r["reply"] and "sdcp_binding" in n and "polaron" in str(r["reply"])
                for n, r in prompts.items()),
        "[음성] 라벨 재사용(T 둘)에서 다른 캠페인의 회신을 잘못 맺지 않는다")
    # ⛔음성: 생성한 INDEX 가 **자기 lint 를 통과**해야 한다 (2026-08-31: claimType
    #   descriptive 로 내보내 ERROR 1건을 스스로 만들었다)
    _ix = REPO / "kb" / "reviews" / "INDEX.md"
    if _ix.is_file():
        _fm, _ = parse_fm(_ix.read_text(errors="ignore"))
        _bad = [k for k, allowed in ENUMS.items()
                if (_fm or {}).get(k) and _fm[k] not in allowed]
        chk(not _bad, "생성한 INDEX 가 자기 lint enum 을 통과한다 (위반 %s)" % _bad)
    _reused = sorted({r["label"] for r in prompts.values() if r.get("label_reused")})
    chk(bool(_reused), "재사용된 라벨을 표시한다 (%s)" % _reused)
    _us0 = [r for n, r in prompts.items() if n.startswith("codex_U_prompt_polaron")]
    if _us0:
        # ⚠ 2026-09-01 — 종전 시험은 `not reply` 도 같이 걸었다. 그건 그날의 **상태**이지
        #   불변식이 아니었다 (U 회신이 실제로 오자 시험이 깨졌다). 지키려던 불변식은
        #   *"재사용 라벨의 인용은 증거가 아니다"* 하나다 — 그것만 남긴다.
        chk(_us0[0]["cited"] == 0,
            "⛔음성: 재사용 라벨(U)의 인용을 **증거로 쓰지 않는다** — 2026-08-31 에 "
            "미발송 U(polaron S0)가 다른 U 의 인용으로 '회신 수령' 오판됐다")
    # ⛔음성 2026-09-01 — 회신은 **소비**된다. 역링크로 임자가 정해진 회신을 같은
    #   캠페인의 후속 요청이 다시 물면 안 된다 (V_prompt_polaron_S0 가 U 의 회신을
    #   가져가 거짓 ERROR 를 냈다).
    _dup = {}
    for n, r in prompts.items():
        if r["reply"]:
            _dup.setdefault(r["reply"], []).append(n)
    _shared = {k: v for k, v in _dup.items() if len(v) > 1}
    chk(not _shared,
        "⛔음성: 한 회신이 **두 요청에 동시에** 붙지 않는다 (%s)" % (_shared or "없음"))
    # ── 반박 두 곳 규칙 (2026-11-26) ─────────────────────────────────────────────
    #   종전 짝짓기는 역링크 회신을 하나만 잡고 멈췄다 → 둘이 오면 정렬상 먼저인 agy 가
    #   '그 회신' 이 되고 codex 회신이 색인에서 조용히 빠진다. 그 길을 막는 시험이다.
    _R = lambda ch, nm: {"chan": ch, "name": nm, "label": "ZZ"}
    _a, _c = _R("agy", "agy_ZZ_reply_x_2026_11_27.md"), _R("codex", "codex_ZZ_reply_x_2026_11_27.md")
    chk(_primary_reply([_a, _c]) is _c,
        "[음성] 회신이 agy · codex 둘이면 주 회신은 codex (정렬상 agy 가 먼저여도)")
    chk(_primary_reply([_a]) is _a and _primary_reply([]) is None,
        "agy 회신만 있으면 그것이 주 회신 (표지는 칸에서 단다) · 회신 없으면 None")
    _cell = _reply_cell({"reply": _c["name"], "replies": [_a, _c], "recons": []})
    chk(_c["name"] in _cell and _a["name"] in _cell
        and ("⚑보조 (확인됨 아님) `%s`" % _a["name"]) in _cell
        and ("⚑보조 (확인됨 아님) `%s`" % _c["name"]) not in _cell,
        "[음성] 색인 칸에 두 회신을 다 싣고 ⚑보조 표지는 agy 에만 단다")
    chk(_reply_cell({"reply": _c["name"], "replies": [_c], "recons": []})
        == "`%s`" % _c["name"],
        "회신 하나 · codex 뿐이면 칸 모양이 종전과 같다 (옛 색인 줄이 안 바뀐다)")
    _d0, _d1 = "2026-11-25", REV_TWO_SITE_FROM
    chk(_two_site_issue(_d0, [_c], []) is None,
        "규칙 시작일 전 요청서는 한 곳 회신이어도 경고하지 않는다")
    chk("한 곳" in str(_two_site_issue(_d1, [_c], [])),
        "[음성] 규칙 이후 codex 회신만 반입 → 경고")
    chk("한 곳" in str(_two_site_issue(_d1, [_a], [])),
        "[음성] 규칙 이후 agy 회신만 반입 → 경고")
    chk("대조표" in str(_two_site_issue(_d1, [_a, _c], [])),
        "[음성] 두 곳 회신은 있는데 대조표가 없다 → 경고")
    chk(_two_site_issue(_d1, [_a, _c], ["claude_ZZ_reconcile_x_2026_11_27.md"]) is None,
        "두 곳 회신 + 대조표 → 경고 없음")
    chk(_two_site_issue(_d1, [_R("internal", "internal_ZZ_reply_x_2026_11_27.md")], []) is None,
        "두 반박창이 아닌 회신 (internal 등) 만 있으면 이 규칙으로 경고하지 않는다")
    _m = REV_RECON.match("claude_ZZ_reconcile_wad_a6_2026_11_27.md")
    chk(bool(_m) and not REV_PROMPT.match("claude_ZZ_reconcile_wad_a6_2026_11_27.md"),
        "[음성] 대조표 파일명은 대조표로 읽고 요청서로 읽지 않는다")
    # 실물 불변식: 주 회신은 늘 그 요청서에 붙은 회신 목록 안에 있다
    _orph = [n for n, r in prompts.items()
             if r["reply"] and r["reply"] not in [x["name"] for x in r.get("replies", [])]]
    chk(not _orph, "주 회신은 그 요청서의 회신 목록 안에 있다 (어긋남 %s)" % (_orph[:2] or "없음"))
    # 끝-끝: 임시 저장소에서 실제 review_chain 을 돌린다 (합성 사전이 아니라 파일 읽기부터)
    import tempfile
    _real = REPO
    _P = "codex_ZZ_prompt_twosite_probe_2026_11_27.md"
    _A, _C = "agy_ZZ_reply_twosite_probe_2026_11_27.md", "codex_ZZ_reply_twosite_probe_2026_11_27.md"
    with tempfile.TemporaryDirectory() as _td:
        try:
            REPO = Path(_td)
            _rv = REPO / "kb" / "reviews"
            _rv.mkdir(parents=True)
            (REPO / "db").mkdir()
            (_rv / _P).write_text("---\nstatus: 회신 수령\n---\n", encoding="utf-8")
            (_rv / _A).write_text("x\n", encoding="utf-8")
            (_rv / _C).write_text("x\n", encoding="utf-8")
            _r = review_chain()[0][_P]
            chk(str(_r["reply"]).startswith("codex_"),
                "[음성] 역링크 없는 두 회신이 같은 주제로 걸리면 주 회신은 codex (agy 가 정렬상 먼저여도)")
            chk("한 곳" in str(_r["two_site"]),
                "[음성] 역링크 없는 agy 회신은 조용히 붙지 않고 '한 곳만' 경고로 드러난다")
            for _f in (_A, _C):
                (_rv / _f).write_text("요청: `kb/reviews/%s`\n" % _P, encoding="utf-8")
            _r = review_chain()[0][_P]
            chk(len(_r["replies"]) == 2 and str(_r["reply"]).startswith("codex_")
                and "대조표" in str(_r["two_site"]),
                "[음성] 역링크 둘 → 두 회신이 다 붙고 (주 = codex) 대조표 없음 경고")
            (_rv / "claude_ZZ_reconcile_twosite_probe_2026_11_27.md").write_text(
                "요청: `kb/reviews/%s`\n" % _P, encoding="utf-8")
            _r = review_chain()[0][_P]
            chk(_r["two_site"] is None and len(_r["recons"]) == 1,
                "대조표까지 있으면 경고 없음 (대조표는 회신으로 세지 않는다)")
        finally:
            REPO = _real
    print("reviews selftest %s" % ("PASS" if ok[0] else "FAIL"))
    return 0 if ok[0] else 1


def selftest_paths(pat=None):
    """PATH_RE 가 인용 경로를 **제 길이로** 자르는지 — 양성·음성 둘 다.

    ⛔ 이 시험이 못 하는 것: 파일 존재 여부는 안 본다 (그건 lint 가 한다).
    """
    pat = pat or PATH_RE
    ok = [True]

    def chk(c, m):
        print(("  ✓ " if c else "  ✗ ") + m)
        ok[0] &= bool(c)

    cases = [  # (본문, 기대 토큰 목록)
        ("`db/x.json`.", ["db/x.json"]),                      # 문장 끝 마침표
        ("see db/x.json, then", ["db/x.json"]),
        ("`kb/a_90.jsonl`", ["kb/a_90.jsonl"]),               # 2026-09-09 선례: .json 으로 잘리면 안 된다
        ("(tools/run.sh)", ["tools/run.sh"]),
        # ⛔ 음성: 이름 중간의 `.cif` 에서 자르면 안 된다 (2026-09-23 선례)
        ("`db/structures/l_52atoms.cif.BROKEN_PS4_dissociated`", []),
        ("db/x.json.gz", []),
        # ⛔ 음성: URL 속 하이픈 이름의 `docs/` 는 이 repo 경로가 아니다 (2026-09-30 선례 · 회신 CM)
        ("https://github.com/materialsproject/public-docs/blob/main/data-production/identifiers.md", []),
        ("- db/x.json", ["db/x.json"]),                       # 목록 표시 `- ` 뒤는 그대로 잡는다
    ]
    for text, want in cases:
        got = pat.findall(text)
        chk(got == want, "%-58s → %s" % (text, got))
    print("paths selftest %s" % ("PASS" if ok[0] else "FAIL"))
    return 0 if ok[0] else 1


def selftest_pool47():
    """pool47_scan — 양성 (표지 · 배너 · 예외는 통과) 과 음성 (표지 없는 47 · 낡은 예외 · 늦은 배너) 둘 다."""
    import tempfile
    ok = [True]

    def chk(c, m):
        print(("  ✓ " if c else "  ✗ ") + m)
        ok[0] &= bool(c)

    with tempfile.TemporaryDirectory() as td:
        r = Path(td)

        def w(rel, text):
            (r / rel).parent.mkdir(parents=True, exist_ok=True)
            (r / rel).write_text(text, encoding="utf-8")

        w("kb/a.md", "\n".join([
            "우리 47종 (옛 06-29 판 · 지금 풀 91) 스크리닝",     # 1 표지 → 통과
            "우리 47종 도펀트 스크리닝",                          # 2 ✗
            "the 47 species pool",                               # 3 ✗
            "a 47-species table",                                # 4 ✗
            "우리 47 도펀트 큐레이션",                            # 5 ✗
            "47 dopants were screened",                          # 6 ✗
            "합계 147종 · 0.47 종 · 1,047종",                     # 7 다른 숫자 → 통과
            "SCF 12–47 개 · 공간군 47 개",                        # 8 단위 다름 → 통과 (한계)
            "다른 표 47종 표에서",                                # 9 예외 글자 → 통과
        ]) + "\n")
        w("kb/reviews/r.md", "47종 그대로\n")                     # 봉인 폴더 → 통과
        w("kb/b.md", "> ⚠ **12-16 표시** — 계획 91 종\n본문 47종\n")  # 배너 → 통과
        w("docs/late.md", "\n".join(["x"] * 45 + ["> 12-16 표시 — 91", "본문 47종"]) + "\n")  # 늦은 배너 ✗
        w("litdb/p.md", "47 species pool\r\n")                   # CRLF ✗
        w("kb/skip.md", "47종 메모\n")                            # 파일 예외 → 통과
        ex_lines = [("kb/a.md", "47종 표에서", "다른 47"), ("kb/a.md", "없는 글자", "낡음")]
        found, stale = pool47_scan(r, exempt_lines=ex_lines, exempt_files={"kb/skip.md": "t"},
                                   exempt_dirs={"kb/reviews": "t"})
        got = sorted((f, i) for f, i, _ in found)
        want = [("docs/late.md", 47), ("kb/a.md", 2), ("kb/a.md", 3), ("kb/a.md", 4), ("kb/a.md", 5),
                ("kb/a.md", 6), ("litdb/p.md", 1)]
        chk(got == want, "표지 없는 47 줄만 걸림 (기대 %d · 실제 %s)" % (len(want), got))
        chk(stale == [("kb/a.md", "없는 글자")], "사라진 예외 글자는 낡은 예외로 보고 (%s)" % stale)
        # 음성: 예외 표를 비우면 9 번 줄도 걸린다 (예외가 실제로 일을 하는지)
        f2, _ = pool47_scan(r, exempt_lines=[], exempt_files={"kb/skip.md": "t"}, exempt_dirs={"kb/reviews": "t"})
        chk(("kb/a.md", 9) in [(f, i) for f, i, _ in f2], "예외를 빼면 '다른 47' 줄도 걸림")
        f3, _ = pool47_scan(r, exempt_lines=ex_lines, exempt_files={}, exempt_dirs={})
        g3 = [(f, i) for f, i, _ in f3]
        chk(("kb/reviews/r.md", 1) in g3 and ("kb/skip.md", 1) in g3, "폴더 · 파일 예외를 빼면 걸림")
    print("pool47 selftest %s" % ("PASS" if ok[0] else "FAIL"))
    return 0 if ok[0] else 1


#: Bash 명령이 push 인가 — `git … push` (stash push · 글 속의 push 는 아니다) 나 push 스크립트
PUSH_RE = re.compile(r"\bgit\b(?:\s+-{1,2}[\w-]+(?:[= ]\S+)?)*\s+push\b|\bpush\.sh\b")


def cmd_guard(stdin=None, lint=None):
    """push 직전 검사 (.claude/settings.json 의 PreToolUse 훅). 종료 코드 2 = 그 명령을 막고 까닭을 돌려준다.

    ⛔ 못 하는 것: Claude 의 Bash 도구로 하는 push 만 본다 — 사용자의 셸 · 원격 기계의 올리는 줄은 안 지나간다.
       작업 폴더를 검사하므로 커밋한 것과 다를 수 있다. 논문이 정말 우리 선택을 받치는지는 보지 않는다.
    """
    try:
        cmd = (json.loads((stdin or sys.stdin).read()).get("tool_input") or {}).get("command") or ""
    except (ValueError, AttributeError):
        return 0
    if not PUSH_RE.search(cmd):
        return 0
    p = subprocess.run(lint or [sys.executable, "-B", str(Path(__file__).resolve()), "lint"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=str(REPO))
    if p.returncode == 0:
        return 0
    bad = [x.strip() for x in p.stdout.split("\n") if x.startswith(" ✗")] or p.stdout.strip().split("\n")[-5:]
    print("⛔ push 를 막았다 — kb 검사에 오류가 있다. 고친 뒤 다시 push 한다 (python3 tools/kb_wiki.py lint):", *bad[:12], *(["… 외 %d 개" % (len(bad) - 12)] if len(bad) > 12 else []), sep="\n", file=sys.stderr)
    return 2


def selftest_now():
    """now_scan — 멀쩡한 한 장은 지나가고 · 틀린 것은 하나씩 걸린다."""
    import tempfile
    ok = [True]

    def chk(c, m):
        print(("  ✓ " if c else "  ✗ ") + m)
        ok[0] &= bool(c)

    day = datetime.date(2026, 12, 28)
    good, claude = "# 지금\n\n최종 갱신 2026-12-28\n\n" + "".join(f"## {h}\n" for h in NOW_HEADS) + "- gabia: 도는 중\n", "# 지침\n\n@kb/NOW.md\n"
    left = NOW_LINES - good.count("\n")

    def go(now=good, cl=claude, today=day):
        with tempfile.TemporaryDirectory() as td:
            r = Path(td)
            (r / "kb").mkdir()
            if now is not None:
                (r / NOW_REL).write_text(now, encoding="utf-8")
            (r / "CLAUDE.md").write_text(cl, encoding="utf-8")
            return now_scan(r, today)

    chk(go() == ([], []), "멀쩡한 한 장")
    chk(go(good + "- 줄\n" * left) == ([], []) and "61 줄" in go(good + "- 줄\n" * (left + 1))[0][0], "60 줄까지는 지나가고 61 줄은 오류")
    for h in NOW_HEADS:
        for new in ("", f"## {h} (12-28 밤)\n", f"### {h}\n"):
            e = go(good.replace(f"## {h}\n", new))[0]
            chk(len(e) == 1 and f"'## {h}'" in e[0], f"음성: 절 제목이 달라졌다: {new.strip() or '없음'}")
    chk(len(go(good + "가" * NOW_CHARS)[0]) == 1, "음성: 줄은 짧아도 글자가 많으면 오류")
    chk("없음" in go(None)[0][0], "음성: 파일이 없으면 오류")
    chk(len(go(good.replace("2026-12-28", "어제"))[0]) == 1 and len(go(good.replace("2026-12-28", "2026-13-41"))[0]) == 1, "음성: 날짜가 없거나 틀리면 오류")
    chk(go(today=day + datetime.timedelta(2)) == ([], []) and len(go(today=day + datetime.timedelta(3))[1]) == 1, "이틀까지는 지나가고 사흘이면 경고")
    for bad in ("서버 192.0.2.7 로", "someone@host.example.org", "root@서버", "ssh -p 2222 어디", "gpuserver12 에서", "server07 에서", "DESKTOP-AB12", "ghp_0123456789abcd"):
        chk(len(go(good + bad + "\n")[0]) == 1, "음성: 주소처럼 보이는 글: " + bad)
    chk(go(good + "3.5 배 · 12-28 00:17:50 · 192.0.2.1 판 · @kb 줄\n")[0] == [f"{NOW_REL}:{good.count(chr(10)) + 1}: 주소 · 계정 · 토큰처럼 보이는 글 — 공개 저장소다"], "네 마디 숫자는 주소로 본다 (한계)")
    chk(go(good + "3.5 배 · 12-28 00:17:50 · 7.4.1 판 · `kb/NOW.md`\n") == ([], []), "보통 숫자 · 시각 · 판 번호 · 있는 경로는 지나간다")
    chk(go(good + "`kb/없는쪽.md` · `tools/none.py`\n")[0] == [f"{NOW_REL}: 깨진 경로 — kb/없는쪽.md", f"{NOW_REL}: 깨진 경로 — tools/none.py"], "음성: 없는 경로를 대면 오류")
    for cl in ("# 지침\n", "`@kb/NOW.md`\n", "```\n@kb/NOW.md\n```\n", "여기 @kb/NOW.md\n"):
        chk(len(go(cl=cl)[0]) == 1, "음성: 불러오기 줄이 아니다: " + cl.replace("\n", "⏎"))
    print("now selftest %s" % ("PASS" if ok[0] else "FAIL"))
    return 0 if ok[0] else 1


def selftest_rules():
    """rules_scan — 멀쩡한 것은 지나가고 · 틀린 것은 하나씩 걸린다."""
    import tempfile
    ok = [True]

    def chk(c, m):
        print(("  ✓ " if c else "  ✗ ") + m)
        ok[0] &= bool(c)

    a, b = f"{RULES_DIR}/machine-a.md", f"{RULES_DIR}/machine-b.md"
    head = '---\npaths:\n  - "**/*kgy*"\n  - "tools/zn/*.sh"\n---\n\n# 규칙\n'
    files = ["db/x/run_kgy.sh", "tools/zn/a.sh", "tools/zn/deep/b.py", "kb/n.md"]

    def go(rules=None, cl=f"먼저 읽는다 `{a}` · `{b}` — 끝.\n", fs=files):
        with tempfile.TemporaryDirectory() as td:
            r = Path(td)
            (r / RULES_DIR).mkdir(parents=True)
            for n, x in ({a: head, b: head} if rules is None else rules).items():
                (r / n).write_text(x, encoding="utf-8")
            (r / "CLAUDE.md").write_text(cl, encoding="utf-8")
            return rules_scan(r, fs)

    chk(go() == [], "멀쩡한 두 파일")
    chk(go(rules={}, cl="규칙 파일이 없는 지침\n", fs=None) == [], "나누지 않은 저장소는 지나간다")
    chk(go(rules={a: head}) == [f"CLAUDE.md 가 대는 규칙 파일이 없다 — {b}"], "음성: 이름만 있고 파일이 없다")
    chk([x.split(":")[0] for x in go(cl=f"`{a}` 만\n")] == [b], "음성: 파일은 있는데 CLAUDE.md 가 이름을 안 댄다")
    for bad in ("# 머리글 없음\n", head.replace("paths:", "path:"), head.replace('"', ""), "\n" + head):
        chk([x for x in go(rules={a: bad, b: head}) if "paths 가 없다" in x and x.startswith(a)] != [], "음성: paths 가 없다: " + bad.split("\n")[1][:12])
    c = sorted(RULES_ALWAYS)[0]
    both = f"`{a}` · `{b}` · `{c}`\n"
    chk(go(rules={a: head, b: head, c: "# 늘 실린다\n"}, cl=both) == [], "늘 실리는 파일은 머리글이 없어도 된다")
    chk([x.split(":")[0] for x in go(rules={a: head, b: head, c: head}, cl=both)] == [c], "음성: 늘 실려야 하는 파일에 paths 가 있다")
    chk([x.split(":")[0] for x in go(rules={a: head, b: head, c: "# 늘\n"})] == [c], "음성: 늘 실리는 파일도 CLAUDE.md 가 이름을 대야 한다")
    for g, n in (("**/*kgy*", 0), ("*kgy*", 0), ("tools/zn/*.sh", 0), ("tools/**", 0), ("**/*.sh", 0), ("tools/zn/*.py", 1), ("tools/*.sh", 1), ("**/*gabia*", 1), ("kb/*.mdx", 1), ("tools/zn/*.s", 1), ("x/**/*.sh", 1)):
        chk(len(go(rules={a: f'---\npaths:\n  - "{g}"\n---\n', b: head})) == n, ("음성: 맞는 파일이 없는 무늬: " if n else "맞는 무늬: ") + g)
    print("rules selftest %s" % ("PASS" if ok[0] else "FAIL"))
    return 0 if ok[0] else 1


def selftest_guard():
    """push 만 잡고 · 오류가 있을 때만 막는지."""
    import io
    ok = [True]

    def chk(c, m):
        print(("  ✓ " if c else "  ✗ ") + m)
        ok[0] &= bool(c)

    def go(cmd, code):
        err, old = io.StringIO(), sys.stderr
        sys.stderr = err
        try:
            rc = cmd_guard(io.StringIO(cmd if cmd.startswith("{bad") else json.dumps({"tool_name": "Bash", "tool_input": {"command": cmd}})), [sys.executable, "-c", "print('=== kb lint ===\\n ✗ 빈 칸'); raise SystemExit(%d)" % code])
        finally:
            sys.stderr = old
        return rc, err.getvalue()

    for c in ("git push -u origin x", "cd a && git push", "git -C /tmp/x push origin HEAD:y", "git -c a.b=c --no-pager push", "set -o pipefail; bash $S/push.sh msg.txt | tail -n 3", "for i in 1 2; do git push origin z && break; done"):
        rc, e = go(c, 1)
        chk(rc == 2 and "빈 칸" in e and "막았다" in e, "오류가 있으면 막는다: " + c)
        chk(go(c, 0) == (0, ""), "오류가 없으면 지나간다: " + c[:40])
    for c in ("git stash push", "git status", "echo push", "git log --oneline", "python3 tools/kb_wiki.py lint", "git commit -m 'later'", "ls push_notes"):
        chk(go(c, 1) == (0, ""), "음성: push 가 아니면 검사하지 않는다: " + c)
    chk(go("{bad json", 1) == (0, ""), "음성: 훅이 준 글이 깨져 있으면 막지 않는다")
    print("guard selftest %s" % ("PASS" if ok[0] else "FAIL"))
    return 0 if ok[0] else 1


def main():
    if "--selftest" in sys.argv:
        return selftest_env() or selftest_reviews() or selftest_paths() or selftest_pool47() or selftest_now() or selftest_rules() or selftest_guard()
    if len(sys.argv) < 2 or sys.argv[1] not in ("lint", "index", "new", "env",
                                                "reviews", "guard"):
        print(__doc__)
        return 1
    if sys.argv[1] == "lint":
        return cmd_lint()
    if sys.argv[1] == "guard":
        return cmd_guard()
    if sys.argv[1] == "index":
        return cmd_index()
    if sys.argv[1] == "reviews":
        return cmd_reviews("--write" in sys.argv)
    if sys.argv[1] == "env":
        return cmd_env("--script" in sys.argv)
    if len(sys.argv) != 4:
        sys.exit("쓰기: python3 tools/kb_wiki.py new <dir> <slug>")
    return cmd_new(sys.argv[2], sys.argv[3])


if __name__ == "__main__":
    sys.exit(main())
