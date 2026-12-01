#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""anthropic_digest.py — litdb 논문 한 편을 Claude API (Anthropic Messages API) 로 litdb-curator 표준 digest 로 만든다 (2026-12-01).

왜: 1저자 Claude API 크레딧으로 논문을 digest 한다. OpenAI 엔진 (openai_digest.py --profile litdb) 과 같은 틀이다 —
  실행기 (run_space_codex.sh · ENGINE=anthropic) 가 목록 · 폴더 · 표지 검사 · 그림 자르기를 하고, 이 도우미가 지시문 (규칙 12 개 +
  절차서 + 틀 + 형식 예시 + 우리 기준선) 과 첨부 (본문 · SI PDF · 크롭 그림) 를 묶어 한 번 보낸 뒤, 답을 같은 형식 검사로 보고
  통과한 것만 litdb/papers/<slug>.md 로 쓴다. 규칙 · 형식 검사 · 크롭 고르기 · 예시 발췌는 openai_digest.py 의 것을 그대로 불러 쓴다
  (같은 폴더에 있어야 한다) — 엔진 말 (OpenAI API · input_file · input_image · 작성 줄) 만 바꾼다.

사용
  python3 anthropic_digest.py run --profile litdb --root R --runs R/_api_runs --slug S --title T --venue V [--purpose "읽는 목적"] \\
      --pdf <본문> [--pdf <SI> …] --figures-dir R/litdb/figures/S [--list-key 1] [--dry] [--count] [--fresh | --continue-partial]
  python3 anthropic_digest.py models [거름말]         # 이 키로 쓸 수 있는 모델 id (생성 없음)
  python3 anthropic_digest.py price --model M        # 가격표 (달러 / 100만 토큰) · 모르는 모델이면 rc 1
  python3 anthropic_digest.py marks PDF …            # 배포 제한 표지 검사만 (실행기 marks() 와 같은 정규식 · 0 표지 · 1 없음 · 2 못 함)
  python3 anthropic_digest.py --selftest             # 가짜 로컬 서버 (SSE) · 가짜 참고 파일로 양성 + 음성 — 진짜 API 를 부르지 않는다

키: ANTHROPIC_API_KEY 환경 변수에서만 읽는다 (read -rs). 화면 · 파일 어디에도 쓰지 않는다 (서버 오류문에 섞여 와도 가린다).

요청 (claude-api 스킬 · 2026-12-01 에 읽은 판): POST {base}/messages · 머리 x-api-key · anthropic-version 2026-10-21 · content-type ·
  stream true (긴 출력은 스트리밍) · model (기본 claude-opus-5-5) · max_tokens · thinking {type: adaptive} · output_config {effort} ·
  system = 긴 고정 지시문 한 블록 (cache_control ephemeral · 기본 ttl 1h — 네 편을 이어 돌리면 둘째부터 캐시 읽기) ·
  user = PDF document 블록 (base64 · 본문 먼저) → [F] 안내 → [크롭 …] 표지 + image 블록 → 끝 글 ·
  fallbacks "default" + anthropic-beta server-side-fallback-2026-07-01 (기본 켬 · 분류기 거절이면 서버가 대체 모델로 다시 돌린다 ·
  digest 작성 줄 · 기록에 실제 모델을 적는다 · 끄기 = --fallbacks off). temperature · top_p · top_k 는 보내지 않는다 (2026-10-21 판 400).

중단 · 재개 (돈을 두 번 내지 않게)
  · Messages API 에는 '응답 id 로 다시 받기' 가 없다. 그래서 보내기 전 <runs>/anthropic_<slug>.state.json (상태 sending) 을 쓰고,
    message_start 를 받으면 메시지 id 를 적고 (streaming), 끝까지 받으면 응답 사본 anthropic_<slug>.response.json 을 쓴 뒤 done 으로 바꾼다.
  · 다시 돌리면: 응답 사본이 있으면 새로 보내지 않고 그 답을 다시 검사한다 (새 청구 없음 · digest 를 지웠어도 다시 쓴다).
    사본 없이 상태만 남았으면 (중간에 끊김) 서버에서 청구됐을 수 있으니 자동으로 다시 보내지 않는다 (rc 4) — 다시 보내려면 --fresh.
  · 출력 상한 (max_tokens · rc 5) 에서 끊긴 편 = --continue-partial (실행기 CONT=1): 부분 답 (anthropic_<slug>.partial.md) 의 끊긴 마지막 줄만
    빼고 그대로 두고, 같은 자료 · 지시 끝에 [이어 쓰기] 블록 (앞부분 전문) 을 붙여 남은 부분만 받는다 → digest = 앞부분 + 이어 쓴 것.
    청구 = 입력 다시 (앞부분 포함) + 남은 출력만 · --fresh (처음부터 · 전부 다시 청구) 와 같이 못 쓴다 · 또 끊기면 부분 답 = 이은 글 → 한 번 더.
  · 생성 요청이 HTTP 오류 (429 · 5xx · 529) 로 거절되면 생성 전이라 usage 가 없다 — 세 번까지 다시 보낸다 (retry-after · x-should-retry
    를 따르고, 월 지출 상한 429 는 다시 보내지 않는다). 요청을 다 보낸 뒤 답 없이 끊기면 다시 보내지 않는다 (rc 4).

종료 코드 (openai_digest.py 와 같게 + 10)
  0 digest 씀 · 2 입력 · 참고 파일 · 제목 불일치 · 요청 크기 (돈 안 듦) · 3 키 없음 · 4 HTTP · 네트워크 · 스트림 끊김 (끊김은 청구됐을 수 있음)
  5 stop_reason 이 end_turn 이 아님 (refusal · max_tokens …) · 6 답이 형식 검사에 떨어짐 (anthropic_<slug>.rejected.md · digest 안 씀)
  7 사용자가 끊음 · 8 저장된 답이 end_turn 이 아님 (새로 돌리려면 --fresh) · 9 digest 는 썼지만 토큰을 못 읽음 (브레이크 못 믿음)
  10 보류 — PDF 글 층에 배포 제한 표지 (anthropic_<slug>.hold.txt · 안 보냄 · 실행기는 다음 편으로 간다)

기록 <runs>/anthropic_ledger.tsv (머리줄 있음 · 새로 받은 응답마다 한 줄 · 같은 메시지 id 는 한 번만) — 11-30 묶음 ledger.tsv 열 그대로
  key · slug · input_tokens (캐시 포함 전체 = input + cache_creation + cache_read) · cached_tokens (= cache_read) · output_tokens (생각 포함) ·
  reasoning_tokens (생각 · 응답이 알려 줄 때만) · rc · response_id (메시지 id) 에 더해 cache_read_tokens · cache_write_tokens · usd_est · model
  (실제로 답한 모델) · stop_reason · when. 달러는 PRICES (claude-api 스킬 가격표 · 캐시 2026-11-03) 로 어림한다 — 청구 정본은 Console.

⛔ 이 도구가 못 하는 것
  · digest 내용 (수치 · 판정) 이 맞는지 모른다 — 형식만 본다 (openai_digest.validate_litdb 그대로 · 작성 줄만 Claude 판). 원문 대조는 메인 세션.
  · 첨부한 크롭을 모델이 정말 봤는지는 출력으로만 안다 — figures.json 의 viewed 는 '첨부됨' 이다 (viewed_how 에 적는다).
  · fallback 이 돈 경우 거절된 시도의 토큰 · 달러는 Console 이 정본이다 (어림은 답한 모델 값으로만).
  · 진짜 API 로 시험하지 않았다 (2026-12-01 · 키 없음) — 가짜 서버 selftest 만. 첫 실행은 DRY → --count → 한 편 순서로.
  · 표지 · 제목 검사는 글 층만 본다 — 스캔본 · 그림 속 글자는 못 본다 (걸리면 사람이 보고 --no-mark-check · --no-title-check).
"""
import argparse
import base64
import contextlib
import hashlib
import http.client
import importlib.util
import io
import json
import os
import re
import sys
import tempfile
import threading
import time
import traceback
import unicodedata
import urllib.error
import urllib.request
from datetime import date, datetime
from pathlib import Path


def _load_od():
    """같은 폴더의 openai_digest.py (규칙 · 검사 · 크롭 · 예시) — python3 -I 에서도 되게 경로로 불러온다."""
    p = Path(__file__).resolve().with_name("openai_digest.py")
    if not p.is_file():
        sys.stderr.write("■ openai_digest.py 가 이 파일 옆에 없다 (%s) — 규칙 · 형식 검사를 그 파일에서 불러 쓴다\n" % p)
        sys.exit(2)
    spec = importlib.util.spec_from_file_location("openai_digest", str(p))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


OD = _load_od()
Fail = OD.Fail                     # openai_digest 함수가 던지는 Fail 도 같은 꼴로 잡는다
scrub = OD.scrub

BASE = "https://api.anthropic.com/v1"
API_VERSION = "2026-10-21"
FALLBACK_BETA = "server-side-fallback-2026-07-01"
DEFAULT_MODEL = "claude-opus-5-5"
EFFORTS = ("low", "medium", "high", "xhigh", "max")
MAX_REQUEST_MB = 32.0               # 스킬: PDF 요청 상한 32 MB (요청 전체)
BACKOFF = 5.0                       # 생성 재시도 첫 대기 (초) — selftest 가 줄인다
RC_HOLD = 10
WRITER = "> 작성: Claude API"
LEDGER = "anthropic_ledger.tsv"
LEDGER_COLS = ("key", "slug", "input_tokens", "cached_tokens", "output_tokens", "reasoning_tokens", "rc", "response_id",
               "cache_read_tokens", "cache_write_tokens", "usd_est", "model", "stop_reason", "when")
# 달러 / 100만 토큰: (입력, 출력, 캐시 쓰기 5분, 캐시 쓰기 1시간, 캐시 읽기) — claude-api 스킬 (모델 표 cached 2026-11-03 ·
# Opus 5.5 · Sonnet 5.5 · Fable 5.2 캐시 읽기는 스킬에 적힌 값 · 캐시 쓰기는 스킬 배수 1.25× / 2× 로 셈 · Opus 5.5 쓰기 5 · 8 은 스킬 값)
PRICES = {
    "claude-opus-5-5": (4.00, 20.00, 5.00, 8.00, 0.20),
    "claude-opus-5": (5.00, 25.00, 6.25, 10.00, 0.50),
    "claude-opus-4-8": (5.00, 25.00, 6.25, 10.00, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00, 2.50, 4.00, 0.10),
    "claude-fable-5-2": (8.00, 40.00, 10.00, 16.00, 0.20),
}


def log(*a):
    print(*a, flush=True)


# ── 규칙 · 지시문 · 형식 검사 (openai_digest 의 litdb 판 그대로 · 엔진 말만 바꿈) ─────────────
# (openai 규칙 원문, Claude 판) — 원문이 바뀌어 한 번씩 맞지 않으면 멈춘다 (규칙이 몰래 갈라지지 않게)
RULE_SUBS = (
    ("(표준 litdb digest · OpenAI API)", "(표준 litdb digest · Claude API)"),
    ("1. 너는 OpenAI API 한 번의 호출로 돈다.", "1. 너는 Claude API (Anthropic Messages API) 한 번의 호출로 돈다."),
    ("본문 PDF (input_file — 쪽마다 글 + 쪽 그림,", "본문 PDF (document 블록 — 쪽마다 글 + 쪽 그림,"),
    ("크롭 그림 (input_image · 각 그림 앞에 [크롭 …] 표지)", "크롭 그림 (image 블록 · 각 그림 앞에 [크롭 …] 표지)"),
    ("본문 PDF 를 input_file 로 받았으면", "본문 PDF 를 document 블록으로 받았으면"),
    ("'digest <날짜> · OpenAI API (litdb-curator 절차)'", "'digest <날짜> · Claude API (litdb-curator 절차)'"),
)
ENGINE_WORDS = ("OpenAI", "input_file", "input_image")
OD_WRITER_ERR = "작성 줄 (> 작성: OpenAI API …) 이 없다"       # openai_digest.validate_litdb 의 엔진별 오류 한 줄
END_TEXT = "[끝] 위 자료로 [0] 규칙 · [A] 절차대로 digest 마크다운 한 편만 답한다 — 앞뒤 설명 · 코드 울타리 없이."
CONT_HEAD = ("[이어 쓰기] 같은 자료 · 같은 지시로 digest 를 쓰다가 출력 상한에서 끊겼다. 아래 <앞부분> 이 그때 쓴 글이다 (끊긴 마지막 줄은 뺐다).\n"
             "할 일: <앞부분> 의 마지막 줄 바로 다음 줄부터 digest 끝까지 이어 쓴다.\n"
             "- 앞부분을 다시 쓰지 않는다 · 요약하지 않는다 · 고치지 않는다. 앞부분의 절 번호 · 표 · 형식을 그대로 잇는다.\n"
             "- 답의 첫 줄 = 앞부분 마지막 줄의 다음 내용이다 (표 안에서 끊겼으면 다음 행부터 · 표 머리줄을 다시 쓰지 않는다).\n"
             "- 머리 메타 · 작성 줄은 앞부분에 이미 있다 — 다시 쓰지 않는다.\n"
             "- 지시문의 마지막 절까지 남은 절을 다 쓰고 끝낸다. 앞뒤 설명 · 코드 울타리 없이 이어 쓸 글만 답한다.\n\n<앞부분>\n")
CONT_MARK = re.compile(r"\n<!-- 부분 답 · ([^>]*)-->\s*\Z")


def load_partial(runs, slug):
    """출력 상한에서 끊긴 부분 답 → 이어 쓸 앞부분 (끊긴 마지막 줄을 뺀 글 · 끝은 줄바꿈)."""
    p = Path(runs) / ("anthropic_%s.partial.md" % slug)
    if not p.is_file():
        raise Fail(2, "이어 쓸 부분 답이 없다 (%s) — 출력 상한 (rc 5) 에서 끊긴 편에만 쓴다" % p.name)
    txt = p.read_text(encoding="utf-8")
    m = CONT_MARK.search(txt)
    why = m.group(1).strip() if m else ""
    if "max_tokens" not in why:
        raise Fail(2, "이 부분 답은 출력 상한 (max_tokens) 에서 끊긴 것이 아니다 (%s) — 이어 쓰지 않는다 · 새로 돌리려면 --fresh"
                   % (why or "표지 없음"))
    txt = txt[:m.start()]
    if not txt.endswith("\n"):
        txt = txt[:txt.rfind("\n") + 1]                         # 끊긴 마지막 줄 (반쯤 쓴 줄) 은 뺀다 — 모델이 그 줄부터 다시 쓴다
    if len(txt.strip()) < 200:
        raise Fail(2, "부분 답의 앞부분이 너무 짧다 (%d 자) — 이어 쓸 것이 없다 · 새로 돌리려면 --fresh" % len(txt.strip()))
    return txt


def join_cont(pre, add):
    """앞부분 + 이어 쓴 글.  이어 쓴 글의 첫 줄이 앞부분 마지막 줄과 같으면 한 번만 둔다."""
    last = [ln for ln in pre.split("\n") if ln.strip()][-1:]
    if last and add.split("\n", 1)[0].strip() == last[0].strip():
        add = add.split("\n", 1)[1] if "\n" in add else ""
    return pre + add


def claude_rules(src):
    out = src
    for old, new in RULE_SUBS:
        n = out.count(old)
        if n != 1:
            raise Fail(2, "openai_digest.RULES_LITDB 가 바뀌었다 ('%s…' 가 %d 번) — anthropic_digest.RULE_SUBS 를 원문에 맞춘다 "
                          "(규칙 12 개는 엔진 말만 바꿔 같이 쓴다)" % (old[:30], n))
        out = out.replace(old, new)
    left = [w for w in ENGINE_WORDS if w in out]
    if left:
        raise Fail(2, "Claude 판 규칙에 다른 엔진 말이 남았다: %s — RULE_SUBS 를 고친다" % left)
    nums = re.findall(r"(?m)^(\d+)\. ", out)
    if nums != [str(k) for k in range(1, 13)]:
        raise Fail(2, "규칙 번호가 1–12 가 아니다: %s — openai_digest.RULES_LITDB 를 확인한다" % nums)
    return out


def instructions(refs, example):
    """openai_digest.instructions_litdb 와 같은 묶음 ([0] [A] [B] [C] [D]) · [0] 만 Claude 판."""
    base = OD.instructions_litdb(refs, example)
    if not base.startswith(OD.RULES_LITDB):
        raise Fail(2, "openai_digest.instructions_litdb 가 [0] 규칙으로 시작하지 않는다 — 묶는 순서가 바뀌었다")
    return claude_rules(OD.RULES_LITDB) + base[len(OD.RULES_LITDB):]


def validate(text, slug, purpose=False):
    """openai_digest.validate_litdb 그대로 (오류 · 경고) — 작성 줄 검사만 Claude 판으로 바꾼다."""
    errs, warns = OD.validate_litdb(text, slug, purpose)
    errs = [e for e in errs if e != OD_WRITER_ERR]
    if not re.search(r"(?m)^%s" % re.escape(WRITER), text):
        errs.append("작성 줄 (%s …) 이 없다" % WRITER)
    if re.search(r"(?m)^> 작성: (?:OpenAI API|Codex CLI)", text):
        errs.append("다른 엔진의 작성 줄이 있다 (OpenAI API · Codex CLI) — [F] 의 작성 줄을 그대로 쓰지 않았다")
    return errs, warns


# ── 돈 쓰기 전 검사: 배포 제한 표지 (실행기 run_space_codex.sh marks() 와 같은 정규식 — 바꾸면 둘 다) · 제목 ──────────
MARK_PAT = re.compile(r"export[\s\-–]*control|\bITAR\b|Export Administration Regulations|\bEAR\s*99\b|proprietary|"
                      r"confidential|not\s+for\s+(?:public\s+)?(?:release|distribution)|distribution\s+(?:is\s+)?(?:limited|restricted|authorized\s+to)|"
                      r"sensitive\s+but\s+unclassified|controlled\s+unclassified|(?-i:\bCUI\b)|do\s+not\s+(?:distribute|copy)", re.I)
MARK_EXC = re.compile(r"not\s+(?:to\s+)?contain|does\s+not\s+contain|free\s+of|cleared\s+for\s+public|approved\s+for\s+public|"
                      r"not\s+appropriate\s+for\s+public\s+dissemination|no\s+export[\s\-–]*control", re.I)
TITLE_STOP = {"with", "from", "into", "onto", "between", "across", "using", "based", "their", "this", "that", "than", "over", "under", "about"}


def mark_hits(pdfs):
    """→ 걸린 줄 목록 (빈 목록 = 표지 없음). PyMuPDF 가 없거나 PDF 를 못 열면 Fail(2) — 검사를 못 하면 멈춘다."""
    fz = OD._fitz()
    if fz is None:
        raise Fail(2, "표지 검사를 못 했다 (PyMuPDF 없음) — 멈춘다 · 공개본임을 사람이 확인했으면 --no-mark-check (실행기 NOMARKCHECK=1)")
    hits = []
    for p in pdfs:
        try:
            d = fz.open(p)
        except Exception as e:
            raise Fail(2, "표지 검사: PDF 를 열 수 없다 %s (%s) — 멈춘다" % (p, e))
        try:
            for i, pg in enumerate(d):
                t = pg.get_text()
                for m in MARK_PAT.finditer(t):
                    win = t[max(0, m.start() - 80):m.end() + 60].replace("\n", " ")
                    if MARK_EXC.search(win):
                        continue
                    hits.append("%s p%d [%s]: …%s…" % (os.path.basename(p), i + 1, m.group(0), win))
        finally:
            d.close()
    return hits


def _words(s):
    s = unicodedata.normalize("NFKC", s).lower()
    return re.findall(r"[a-z0-9]+", s)


def title_check(pdfs, title, pages=2, need=0.6):
    """목록 제목 낱말 (4 자 이상) 이 어느 PDF 의 첫 두 쪽 글 층에 need 이상 있나 → (통과, 가장 높은 비율, 빠진 낱말).
    잘못된 폴더 · key 로 다른 논문을 보내는 것을 돈 쓰기 전에 막는다 (낱말이 셋보다 적으면 검사하지 않는다)."""
    want = {w for w in _words(title) if len(w) >= 4 and w not in TITLE_STOP}
    if len(want) < 3:
        return True, 1.0, []
    fz = OD._fitz()
    if fz is None:
        raise Fail(2, "제목 검사를 못 했다 (PyMuPDF 없음) — 맞는 PDF 임을 확인했으면 --no-title-check (실행기 NOTITLECHECK=1)")
    best, miss = 0.0, sorted(want)
    for p in pdfs:
        try:
            d = fz.open(p)
        except Exception as e:
            raise Fail(2, "제목 검사: PDF 를 열 수 없다 %s (%s)" % (p, e))
        try:
            txt = "\n".join(d[i].get_text() for i in range(min(pages, d.page_count)))
        finally:
            d.close()
        txt = re.sub(r"-\s*\n\s*", "", unicodedata.normalize("NFKC", txt))        # 줄 끝 하이픈 잇기
        have = set(_words(txt))
        frac = len(want & have) / float(len(want))
        if frac > best:
            best, miss = frac, sorted(want - have)
    return best >= need, best, miss


SI_RE = re.compile(r"(?:^|\s)Sup\d*\)")


def is_si(path):
    """SI = 이름에 'Sup)' · 'Sup2)' 꼴 ('<key>. Sup) <원제>.pdf' — 바탕화면 규칙). 'Superconducting' 같은 제목 낱말은 SI 가 아니다."""
    return bool(SI_RE.search(os.path.basename(str(path))))


def order_pdfs(pdfs):
    return sorted(pdfs, key=lambda p: 1 if is_si(p) else 0)    # 본문 먼저 · 같은 종류 안에서는 받은 순서


# ── 요청 묶기 ──────────────────────────────────────────────────────────────────
def img_mime(data):
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if data[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def pdf_blocks(pdfs, mode, pages_max, mb_max, text_max, root):
    """→ (블록 [document | text], 안내 줄). openai_digest.pdf_parts 와 같은 판단 (크기 · 쪽 상한을 넘으면 글 층) · 블록 꼴만 Claude."""
    blocks, notes, pages_used, bytes_used, left = [], [], 0, 0, text_max
    for k, p in enumerate(pdfs, 1):
        pages, nb = OD.pdf_info(p)
        sp = OD.shown_path(p, root)
        role = "SI" if is_si(p) else "본문"
        if mode == "file":
            as_file = True
        elif mode == "text":
            as_file = False
        else:
            as_file = bytes_used + nb <= mb_max * 1e6 and (pages is None or pages_used + pages <= pages_max)
        if as_file:
            data = base64.b64encode(Path(p).read_bytes()).decode("ascii")       # 줄바꿈 없는 base64
            blocks.append({"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": data}})
            pages_used += pages or 0
            bytes_used += nb
            notes.append("문서 %d (%s) — %s — document 블록 (쪽 글 + 쪽 그림 · %s 쪽 · %.1f MB%s)"
                         % (k, role, sp, pages if pages is not None else "?", nb / 1e6, " · 쪽 수 모름 (PyMuPDF 없음)" if pages is None else ""))
        else:
            if OD._fitz() is None:
                raise Fail(2, "글 모드는 PyMuPDF 가 있어야 한다 (%s)" % sp)
            txt, n, cut, chars = OD.pdf_text(p, max(0, left))
            left -= len(txt)
            blocks.append({"type": "text", "text": "[문서 %d (%s) · 글 층 · %s · 쪽 표시]\n%s" % (k, role, sp, txt)})
            why = "PDF_MODE=text" if mode == "text" else ("쪽 %s · %.1f MB 가 상한 (누적 %d 쪽 · %g MB) 을 넘어서" % (pages, nb / 1e6, pages_max, mb_max))
            notes.append("문서 %d (%s) — %s — 글 층만 (%s · %d 쪽%s%s) · 쪽 그림은 못 봄 → 그림은 크롭으로만"
                         % (k, role, sp, why, n, " · p%d 부터 안 보냄" % cut if cut else "", " · ⚠ 글 층이 거의 없다 (스캔본?)" if chars < 200 else ""))
    return blocks, notes


def build(a):
    """→ (body, 사람이 읽는 지시문, 첨부 크롭 파일 목록, 요약 줄들, 요청 바이트)."""
    refs = a.refs or a.root
    instr = instructions(refs, OD.litdb_example(a))
    pdfs = order_pdfs(a.pdf)
    pblocks, pnotes = pdf_blocks(pdfs, a.pdf_mode, a.pages_max, a.pdf_mb, a.text_max, a.root)
    att, skip, missing = OD.crops(a.figures_dir, a.img_max, a.img_mb, a.img_maxpx, a.with_tables) if a.figures_dir else ([], [], [])
    good = []
    for f, data in att:
        mt = img_mime(data)
        if mt is None:
            skip.append((f, "모르는 그림 형식"))
        else:
            good.append((f, data, mt))
    today = date.today().isoformat()
    F = ["[F] 이번 자료",
         "- slug: %s → litdb/papers/%s.md" % (a.slug, a.slug),
         "- 서지 (실행 목록 기준 · 원문으로 확인): %s — %s" % (a.title, a.venue or "(목록에 서지 없음)"),
         "- 작성 줄 (그대로 쓴다): %s (모델 %s · 추론 %s) · %s · 메인 세션 대조 전" % (WRITER, a.model, a.effort, today),
         "- 본문 · 보낸 방식 (이 요청 맨 앞에 이 순서로 붙었다):"] + ["  · " + n for n in pnotes]
    pur = (a.purpose or "").strip()
    F.append("- 읽는 목적 ([0] 7 · '## 0.' 절에서 질문마다 답한다): " + pur if pur
             else "- 읽는 목적: 따로 없음 — [B] 틀 · [C] 예시 순서대로 ('## 0.' 절은 없어도 된다)")
    if a.note:
        F.append("- " + a.note)
    F.append("- 크롭 (실행기가 tools/litdb/extract_figures.py 로 자름 · %d 장 · 첨부 %d 장):" % (len(good) + len(skip), len(good)))
    F.append("  첨부 (본 것 · 아래에 같은 순서로 붙는다):" if good else "  첨부 없음")
    F += [OD._crop_line(f) for f, _, _ in good]
    if skip:
        F.append("  첨부 안 함 (안 본 것 · 이유):")
        F += [OD._crop_line(f, " · " + why) for f, why in skip]
    if missing:
        F.append("  추출기 경고 (번호 공백 · 놓친 캡션 후보 — 크롭이 없다): %s" % json.dumps(missing, ensure_ascii=False)[:600])
    F.append("- 위에 본문 PDF (document 블록 또는 글 층) · 아래에 크롭 그림 (image 블록 · 각 그림 앞에 [크롭 …] 표지) 순서로 붙었다.")
    ftxt = "\n".join(F)
    content = pblocks + [{"type": "text", "text": ftxt}]
    for f, data, mt in good:
        content.append({"type": "text", "text": "[크롭 %s · %s %s · p%s · %s]" % (
            f.get("file"), "그림" if f.get("kind") == "figure" else "표", f.get("label"), f.get("page"), f.get("src") or "")})
        content.append({"type": "image", "source": {"type": "base64", "media_type": mt, "data": base64.b64encode(data).decode("ascii")}})
    content.append({"type": "text", "text": END_TEXT})
    sysblock = {"type": "text", "text": instr}
    if a.cache_ttl == "1h":
        sysblock["cache_control"] = {"type": "ephemeral", "ttl": "1h"}
    elif a.cache_ttl == "5m":
        sysblock["cache_control"] = {"type": "ephemeral"}
    body = {"model": a.model, "max_tokens": a.max_output, "stream": True, "system": [sysblock],
            "messages": [{"role": "user", "content": content}],
            "thinking": {"type": "adaptive"}, "output_config": {"effort": a.effort}}
    if a.fallbacks == "default":
        body["fallbacks"] = "default"
    size = len(json.dumps(body, ensure_ascii=False).encode("utf-8"))
    nimg = sum(len(c["source"]["data"]) for c in content if c["type"] == "image")
    ndoc = sum(len(c["source"]["data"]) for c in content if c["type"] == "document")
    summ = ["   [litdb · Claude] 지시문 %d 자 · [F] %d 자 · PDF %d 개 (document %.1f MB · 글 층 %d 개) · 크롭 첨부 %d / %d 장 (%.1f MB) · 요청 %.1f MB"
            % (len(instr), len(ftxt), len(pdfs), ndoc * 0.75 / 1e6, sum(1 for c in pblocks if c["type"] == "text"),
               len(good), len(good) + len(skip), nimg * 0.75 / 1e6, size / 1e6)]
    summ += ["   · " + n for n in pnotes]
    return body, instr + "\n\n" + ftxt, [str(f.get("file")) for f, _, _ in good], summ, size


def elide(body):
    """기록용 사본 — base64 를 길이 표시로 바꾼다."""
    b = json.loads(json.dumps(body))
    for msg in b.get("messages") or []:
        for c in msg.get("content") or []:
            src = c.get("source") if isinstance(c, dict) else None
            if isinstance(src, dict) and isinstance(src.get("data"), str):
                src["data"] = "<base64 %d 자 생략>" % len(src["data"])
    return b


# ── HTTP · SSE ─────────────────────────────────────────────────────────────────
class ApiError(Exception):
    def __init__(self, status, msg, etype="", retry_after=None, should_retry=None, spend_cap=False, sent=True):
        super().__init__(msg)
        self.status, self.msg, self.etype = status, msg, etype
        self.retry_after, self.should_retry, self.spend_cap, self.sent = retry_after, should_retry, spend_cap, sent


class StreamError(Exception):
    pass


class Rejected(Fail):
    """생성 전에 거절 · 실패한 요청 (HTTP 오류 · 연결 전 실패) — usage 가 없다 · 다음 실행은 --fresh 없이 다시 보내도 된다."""


def headers(key, beta=None):
    h = {"x-api-key": key, "anthropic-version": API_VERSION, "content-type": "application/json"}
    if beta:
        h["anthropic-beta"] = beta
    return h


def _api_error(e, key):
    try:
        raw = e.read() or b""
    except Exception:
        raw = b""
    txt, etype, spend = raw.decode("utf-8", "replace"), "", False
    try:
        err = (json.loads(txt) or {}).get("error") or {}
        etype = str(err.get("type") or "")
        spend = str((err.get("details") or {}).get("error_code") or "") == "enforced_spend_limit_reached"
        txt = "%s: %s" % (etype or "error", err.get("message") or txt)
    except (ValueError, AttributeError):
        pass
    ra = None
    try:
        ra = float(e.headers.get("retry-after")) if e.headers and e.headers.get("retry-after") else None
    except (TypeError, ValueError):
        ra = None
    sr = (e.headers.get("x-should-retry") or "").strip().lower() if e.headers else ""
    return ApiError(e.code, scrub(txt[:1000], key), etype, ra, sr or None, spend, True)


def call_json(base, key, method, path, body=None, timeout=120.0):
    url = (base or BASE).rstrip("/") + path
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers=headers(key))
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        raise _api_error(e, key) from None
    except urllib.error.URLError as e:
        raise ApiError(0, scrub("%s: %s" % (type(e.reason).__name__, e.reason), key), sent=False) from None
    except (OSError, http.client.HTTPException) as e:
        raise ApiError(0, scrub("%s: %s" % (type(e).__name__, e), key)) from None
    try:
        return json.loads(raw.decode("utf-8")) if raw else {}
    except ValueError:
        raise ApiError(-1, "JSON 이 아닌 답: " + scrub(raw[:300].decode("utf-8", "replace"), key)) from None


def open_stream(base, key, body, read_timeout):
    """POST /messages (stream) → HTTP 200 응답 객체. 생성 전 HTTP 오류는 세 번까지 다시 (retry-after · x-should-retry · 지출 상한)."""
    url = (base or BASE).rstrip("/") + "/messages"
    data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    hdr = headers(key, FALLBACK_BETA if "fallbacks" in body else None)
    hdr["accept"] = "text/event-stream"
    for k in range(4):
        req = urllib.request.Request(url, data=data, method="POST", headers=hdr)
        try:
            return urllib.request.urlopen(req, timeout=read_timeout)
        except urllib.error.HTTPError as e:
            err = _api_error(e, key)
        except urllib.error.URLError as e:                    # 연결 전 (이름 · 연결 거부) — 요청이 서버에 닿지 않았다
            err = ApiError(0, scrub("%s: %s" % (type(e.reason).__name__, e.reason), key), sent=False)
        except (OSError, http.client.HTTPException) as e:     # 다 보낸 뒤 답 없이 끊김 — 서버가 시작했는지 모른다
            raise Fail(4, "생성 요청을 보낸 뒤 답 없이 끊겼다 — 서버에서 생성 · 청구됐는지 모른다. 다시 보내지 않는다 (중복 청구 방지) · "
                          "Console 에서 확인한 뒤 --fresh · %s" % scrub("%s: %s" % (type(e).__name__, e), key)) from None
        retry = (err.status in (429, 500, 502, 503, 504, 529) or (err.status == 0 and not err.sent)) \
            and not err.spend_cap and err.should_retry != "false"
        if err.should_retry == "true" and not err.spend_cap:
            retry = True
        if retry and k < 3:
            wait = min(300.0, err.retry_after) if err.retry_after is not None else BACKOFF * (2 ** k)
            log("   생성 요청 HTTP %s — %.0f 초 뒤 다시 (%d/3) · %s" % (err.status or "연결 실패", wait, k + 1, err.msg[:160]))
            time.sleep(max(wait, BACKOFF if err.retry_after is None else 0.0))
            continue
        if err.spend_cap:
            raise Rejected(4, "월 지출 상한 (spend limit) 에 닿았다 (HTTP 429 · 생성 전 거절) — Console 의 한도 · 결제를 확인한다 · %s" % err.msg)
        if err.status == 0:
            raise Rejected(4, "API 에 연결하지 못했다 (생성 전) — 네트워크 · 프록시를 확인한다 · %s" % err.msg)
        raise Rejected(4, "생성 요청 거절 (HTTP %s · 생성 전이라 usage 없음) — %s" % (err.status, err.msg))
    raise Rejected(4, "생성 요청 재시도 소진")


def sse_events(fp):
    """바이트 줄 → (event, data) · 빈 줄에서 끝 · ':' 주석 무시 · data 여러 줄은 '\\n' 으로 잇는다."""
    ev, data = None, []
    for raw in fp:
        line = raw.decode("utf-8", "replace").rstrip("\r\n")
        if not line:
            if ev is not None or data:
                yield ev or "message", "\n".join(data)
            ev, data = None, []
            continue
        if line.startswith(":"):
            continue
        field, _, val = line.partition(":")
        if val.startswith(" "):
            val = val[1:]
        if field == "event":
            ev = val
        elif field == "data":
            data.append(val)
    if ev is not None or data:
        yield ev or "message", "\n".join(data)


class Acc:
    """SSE 사건 → 메시지 하나 (message_start · content_block_* · message_delta · message_stop · error)."""

    def __init__(self):
        self.msg, self.done, self.err = None, False, None

    def _blk(self, i):
        c = self.msg["content"]
        while len(c) <= i:
            c.append({"type": "unknown"})
        return c[i]

    def feed(self, ev, raw):
        if ev == "ping":
            return None
        try:
            d = json.loads(raw) if raw else {}
        except ValueError:
            raise StreamError("JSON 이 아닌 사건 (%s): %s" % (ev, raw[:200]))
        t = d.get("type") or ev
        if t == "error" or ev == "error":
            self.err = d.get("error") or {}
            raise StreamError("%s: %s" % (self.err.get("type") or "error", self.err.get("message") or ""))
        if t == "message_start":
            m = d.get("message") or {}
            if self.msg is None:
                self.msg = dict(m)
                self.msg["content"] = list(m.get("content") or [])
            else:                                              # 두 번째 시작 (대체 모델 등) — 내용은 두고 머리만 갱신
                for k in ("id", "model"):
                    if m.get(k):
                        self.msg[k] = m[k]
                if isinstance(m.get("usage"), dict):
                    self.msg.setdefault("usage", {}).update(m["usage"])
            return "start"
        if self.msg is None:
            raise StreamError("message_start 전에 %s 가 왔다" % t)
        if t == "content_block_start":
            i = int(d.get("index", len(self.msg["content"])))
            self._blk(i)
            self.msg["content"][i] = dict(d.get("content_block") or {})
        elif t == "content_block_delta":
            blk, dl = self._blk(int(d.get("index", 0))), d.get("delta") or {}
            dt = dl.get("type")
            if dt == "text_delta":
                blk["text"] = (blk.get("text") or "") + (dl.get("text") or "")
            elif dt == "thinking_delta":
                blk["thinking"] = (blk.get("thinking") or "") + (dl.get("thinking") or "")
            elif dt == "signature_delta":
                blk["signature"] = (blk.get("signature") or "") + (dl.get("signature") or "")
            elif dt == "input_json_delta":
                blk["partial_json"] = (blk.get("partial_json") or "") + (dl.get("partial_json") or "")
            elif dt == "citations_delta":
                blk.setdefault("citations", []).append(dl.get("citation"))
            else:
                blk.setdefault("_other_deltas", []).append(dl)
        elif t == "message_delta":
            dl = d.get("delta") or {}
            for k in ("stop_reason", "stop_sequence", "stop_details"):
                if k in dl:
                    self.msg[k] = dl[k]
            if isinstance(d.get("usage"), dict):
                self.msg.setdefault("usage", {}).update(d["usage"])      # 누적값 — 덮어쓴다
        elif t == "message_stop":
            self.done = True
        return t


# ── 응답 읽기 · 값 ─────────────────────────────────────────────────────────────
def text_of(msg):
    """→ (글 = text 블록을 순서대로 이음, 생각 블록 수, fallback 전환 [(from, to)])."""
    parts, nthink, fb = [], 0, []
    for b in (msg or {}).get("content") or []:
        if not isinstance(b, dict):
            continue
        t = b.get("type")
        if t == "text":
            parts.append(b.get("text") or "")
        elif t in ("thinking", "redacted_thinking"):
            nthink += 1
        elif t == "fallback":
            fb.append(((b.get("from") or {}).get("model"), (b.get("to") or {}).get("model")))
    return "".join(parts), nthink, fb


def usage_of(msg):
    """→ dict (input_total = input + cache_creation + cache_read …) · usage 가 없으면 None (0 으로 둔갑시키지 않는다)."""
    u = (msg or {}).get("usage")
    if not isinstance(u, dict) or "input_tokens" not in u or "output_tokens" not in u:
        return None
    try:
        inp, out = int(u.get("input_tokens") or 0), int(u.get("output_tokens") or 0)
        cw, cr = int(u.get("cache_creation_input_tokens") or 0), int(u.get("cache_read_input_tokens") or 0)
        cc = u.get("cache_creation") if isinstance(u.get("cache_creation"), dict) else {}
        cw5, cw1 = int(cc.get("ephemeral_5m_input_tokens") or 0), int(cc.get("ephemeral_1h_input_tokens") or 0)
        th = (u.get("output_tokens_details") or {}).get("thinking_tokens") if isinstance(u.get("output_tokens_details"), dict) else None
        th = int(th) if th is not None else None
    except (TypeError, ValueError):
        return None
    return {"input_total": inp + cw + cr, "input": inp, "cache_write": cw, "cache_read": cr, "cache_write_5m": cw5,
            "cache_write_1h": cw1, "output": out, "thinking": th}


def fallback_info(msg, requested):
    """→ (fallback 이 답했나, 전환 목록, 답 도중 전환인가) — iterations 의 fallback_message · fallback 블록 · 모델 이름이 다르면.
    답 도중 = 마지막 fallback 블록 앞에 글이 있다 (요청 모델이 앞부분을 썼다) · 아니면 답 전 전환 (전부 대체 모델)."""
    _, _, fb = text_of(msg)
    its = ((msg or {}).get("usage") or {}).get("iterations") or []
    ran = any(isinstance(x, dict) and x.get("type") == "fallback_message" for x in its)
    served = (msg or {}).get("model") or requested
    content = [b for b in (msg or {}).get("content") or [] if isinstance(b, dict)]
    last = max((i for i, b in enumerate(content) if b.get("type") == "fallback"), default=-1)
    mid = any(b.get("type") == "text" and (b.get("text") or "").strip() for b in content[:max(last, 0)])
    return bool(ran or fb or (served and requested and served != requested)), fb, mid


def prices_for(model, override=""):
    if override:
        try:
            v = tuple(float(x) for x in override.split(","))
        except ValueError:
            raise Fail(2, "--prices 꼴: '입력,출력,쓰기5분,쓰기1시간,읽기' (달러 / 100만 토큰)")
        if len(v) != 5:
            raise Fail(2, "--prices 는 다섯 값이다 (입력,출력,쓰기5분,쓰기1시간,읽기)")
        return v
    return PRICES.get(model)


def usd(u, model, ttl, override=""):
    pr = prices_for(model, override)
    if pr is None or u is None:
        return None
    pin, pout, pw5, pw1, prd = pr
    cw5, cw1 = u["cache_write_5m"], u["cache_write_1h"]
    rest = u["cache_write"] - cw5 - cw1                     # TTL 나눔이 없으면 요청한 TTL 로 본다
    if rest > 0:
        if ttl == "1h":
            cw1 += rest
        else:
            cw5 += rest
    return (u["input"] * pin + cw5 * pw5 + cw1 * pw1 + u["cache_read"] * prd + u["output"] * pout) / 1e6


def ledger_add(runs, row):
    """기록에 한 줄 (머리줄은 처음에) — 같은 메시지 id 가 이미 있으면 안 적는다 (재개 · 재검사)."""
    p = Path(runs) / LEDGER
    lines = p.read_text(encoding="utf-8").splitlines() if p.is_file() else []
    idx = LEDGER_COLS.index("response_id")
    mid = str(row.get("response_id") or "-")
    if mid != "-" and any(len(ln.split("\t")) > idx and ln.split("\t")[idx] == mid for ln in lines[1:]):
        return False
    vals = [scrub(re.sub(r"[\t\r\n]+", " ", str(row.get(c) if row.get(c) is not None else "-"))) for c in LEDGER_COLS]   # 키 꼴은 가린다
    with open(p, "a", encoding="utf-8") as fh:
        if not lines:
            fh.write("\t".join(LEDGER_COLS) + "\n")
        fh.write("\t".join(vals) + "\n")
    return True


def _num(x):
    return "-" if x is None else str(x)


def fix_writer(text, requested, served, fb, mid):
    """대체 모델이 답했으면 작성 줄의 모델 칸에 그 사실을 적는다 (첫 작성 줄 하나만 · 내용은 건드리지 않는다)."""
    chain = [requested] + [t for _, t in fb if t and t != requested]
    if served and chain[-1] != served:
        chain.append(served)
    note = "서버 fallback · 앞부분은 요청 모델일 수 있다" if mid else "서버 fallback · 답 전에 바뀜 = 전부 대체 모델"
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        if ln.startswith(WRITER):
            head = "(모델 %s" % requested
            if head in ln:
                lines[i] = ln.replace(head, "(모델 %s (%s)" % (" → ".join(chain), note), 1)
            else:
                lines[i] = ln + " · 실제 답한 모델 %s (%s)" % (served, note)
            break
    return "\n".join(lines)


# ── 끝난 응답 → 검사 · digest · 기록 ───────────────────────────────────────────
def finish(a, msg, st, new):
    runs = Path(a.runs)
    u = usage_of(msg)
    mid = (msg or {}).get("id") or st.get("message_id") or "-"
    requested = st.get("model") or a.model
    fb_ran, fb, fb_mid = fallback_info(msg, requested)
    served = (msg or {}).get("model") or requested
    price = usd(u, served, st.get("cache_ttl") or a.cache_ttl, a.prices)
    stop = (msg or {}).get("stop_reason") or "?"
    if u is None:
        log("USAGE_UNKNOWN\t%s\t%s" % (stop, mid))
    else:
        log("USAGE\t%d\t%d\t%d\t%s\t%s\t%s\t%s\t%d\t%s\t%s" % (
            u["input_total"], u["cache_read"], u["output"], _num(u["thinking"]), stop, mid, "new" if new else "resumed",
            u["cache_write"], "%.4f" % price if price is not None else "-", served))
    text, nthink, _ = text_of(msg)
    pre = st.get("continue_prefix") or ""
    if pre:
        n_add = len(text)
        text = join_cont(pre, text)
        log("   이어 쓰기 — 앞부분 %d 자 (앞 답 %s) + 이번 %d 자 → %d 자" % (len(pre), st.get("continue_from") or "-", n_add, len(text)))
    if fb_ran:
        log("   ⚠ fallback — 요청 모델 %s 이 거절해 서버가 %s 로 다시 돌렸다%s · 거절된 시도의 토큰 · 달러는 Console 이 정본"
            % (requested, served, " (전환 %s)" % fb if fb else ""))
    rc = None
    if stop != "end_turn":
        if text.strip():
            OD.write_atomic(runs / ("anthropic_%s.partial.md" % a.slug), text + "\n<!-- 부분 답 · stop_reason %s · digest 아님 -->\n" % stop)
        if stop == "refusal":
            sd = msg.get("stop_details") or {}
            log("■ 거절 (stop_reason refusal · 범주 %s%s) — digest 안 씀 · 부분 답은 쓰지 않는다%s"
                % (sd.get("category"), " · " + scrub(sd.get("explanation")) if sd.get("explanation") else "",
                   "" if fb_ran or a.fallbacks == "default" else " · 서버 fallback 이 꺼져 있다 (--fallbacks default)"))
        elif stop == "max_tokens":
            log("■ 출력 상한 (max_tokens %d · MAXOUT) 에 닿았다 — digest 안 씀 · 부분 답 anthropic_%s.partial.md · "
                "이어 쓰기 = CONT=1 (--continue-partial · 앞부분 그대로 · 입력 다시 + 남은 출력만) · 처음부터 = FRESH=1 (전부 다시 청구)"
                % (st.get("max_output") or a.max_output, a.slug))
        else:
            log("■ stop_reason 이 end_turn 이 아니다: %s — digest 안 씀" % stop)
        rc = 5
    else:
        text = OD.clean(text)
        errs, warns = validate(text, a.slug, bool((a.purpose or "").strip()))
        for wn in warns:
            log("   ⚠ " + wn)
        out = Path(a.root) / "litdb" / "papers" / ("%s.md" % a.slug)
        if errs:
            OD.write_atomic(runs / ("anthropic_%s.rejected.md" % a.slug), text)
            log("■ 형식 검사 실패 (digest 안 씀 · 저장된 답 anthropic_%s.rejected.md) —" % a.slug)
            for e in errs:
                log("   ✗ " + e)
            log("   검사기를 고친 뒤 다시 돌리면 같은 답을 다시 검사한다 (새 청구 없음) · 새로 돌리려면 --fresh")
            rc = 6
        elif out.exists():
            log("■ digest 가 그사이 생겼다 — 덮어쓰지 않는다 · 답은 anthropic_%s.rejected.md" % a.slug)
            OD.write_atomic(runs / ("anthropic_%s.rejected.md" % a.slug), text)
            rc = 6
        else:
            if fb_ran:
                text = fix_writer(text, requested, served, fb, fb_mid)
            OD.write_atomic(out, text)
            nv = OD.mark_viewed(a.figures_dir, st.get("attached") or [],
                                "%s Claude API: image 블록 첨부 (긴 변 ≤ %d px) — 모델이 본 것은 digest 로만 확인"
                                % (date.today().isoformat(), a.img_maxpx)) if a.figures_dir else 0
            log("   ✓ digest %s (%d 자 · %d 줄) · 생각 블록 %d · figures.json viewed %d 장"
                % (OD.shown_path(out, a.root), len(text), text.count("\n"), nthink, nv))
            rc = 0 if u is not None else 9
    if not new and rc == 5:
        log("   (저장된 답이 %s 이다 — 새로 돌리려면 --fresh · 다시 청구)" % stop)
        rc = 8
    ledger_add(runs, {"key": a.list_key or "-", "slug": a.slug, "input_tokens": u and u["input_total"], "cached_tokens": u and u["cache_read"],
                      "output_tokens": u and u["output"], "reasoning_tokens": u and u["thinking"], "rc": rc, "response_id": mid,
                      "cache_read_tokens": u and u["cache_read"], "cache_write_tokens": u and u["cache_write"],
                      "usd_est": "%.4f" % price if price is not None else None, "model": served, "stop_reason": stop,
                      "when": datetime.now().isoformat(timespec="seconds")})
    return rc


def save_partial(a, acc, st, stp, why):
    """끊긴 스트림: 부분 답 · state interrupted · 기록 (입력은 message_start 값 · 출력 ?)."""
    runs = Path(a.runs)
    msg = acc.msg or {}
    text, _, _ = text_of(msg)
    if text.strip():
        OD.write_atomic(runs / ("anthropic_%s.partial.md" % a.slug), text + "\n<!-- 부분 답 · %s · digest 아님 -->\n" % why)
    st.update({"status": "interrupted", "why": why, "finished": datetime.now().isoformat(timespec="seconds")})
    OD.write_atomic(stp, json.dumps(st, ensure_ascii=False, indent=1))
    u = usage_of(msg)
    if msg.get("id"):
        ledger_add(runs, {"key": a.list_key or "-", "slug": a.slug, "input_tokens": u and u["input_total"], "cached_tokens": u and u["cache_read"],
                          "output_tokens": "?", "reasoning_tokens": "?", "rc": 4, "response_id": msg.get("id"),
                          "cache_read_tokens": u and u["cache_read"], "cache_write_tokens": u and u["cache_write"], "usd_est": None,
                          "model": msg.get("model") or st.get("model"), "stop_reason": "interrupted",
                          "when": datetime.now().isoformat(timespec="seconds")})
    return len(text)


def stream_run(a, key, body, st, stp):
    """보내고 스트림을 끝까지 받는다 → 메시지 dict. 끊기면 부분 답 · 상태를 남기고 Fail(4) (자동으로 다시 보내지 않는다)."""
    t0, shown = time.time(), 0.0
    resp = open_stream(a.base_url, key, body, a.read_timeout)
    acc = Acc()
    rid = resp.headers.get("request-id") if resp.headers else None
    try:
        for ev, data in sse_events(resp):
            kind = acc.feed(ev, data)
            if kind == "start" and acc.msg is not None and st.get("message_id") != acc.msg.get("id"):
                st.update({"status": "streaming", "message_id": acc.msg.get("id"), "request_id": rid, "served_model": acc.msg.get("model")})
                OD.write_atomic(stp, json.dumps(st, ensure_ascii=False, indent=1))
                log("   받는 중 · 메시지 id %s · 모델 %s" % (acc.msg.get("id"), acc.msg.get("model")))
            el = time.time() - t0
            if el - shown >= 120:
                txt, nth, _ = text_of(acc.msg)
                log("   … 생성 중 · 글 %d 자 · 생각 블록 %d · %.0f 분" % (len(txt), nth, el / 60.0))
                shown = el
            if el > a.timeout:
                n = save_partial(a, acc, st, stp, "시간 상한 %.0f 분" % (a.timeout / 60.0))
                raise Fail(4, "시간 상한 %.0f 분 — 스트림을 끊었다 (부분 답 %d 자 · 이어 받기 없음 · 청구됐을 수 있다) · 다시 보내려면 --fresh"
                           % (a.timeout / 60.0, n))
            if acc.done:
                break
    except KeyboardInterrupt:
        n = save_partial(a, acc, st, stp, "사용자가 끊음")
        log("\n■ 끊었다 — 부분 답 %d 자 · 받은 만큼은 청구됐을 수 있다 (Console 확인) · 다시 보내려면 --fresh (다시 청구)" % n)
        raise Fail(7, "사용자가 끊음")
    except StreamError as e:
        n = save_partial(a, acc, st, stp, "스트림 오류 %s" % e)
        raise Fail(4, "스트림 중 오류 사건 — %s · 부분 답 %d 자 · 받은 만큼은 청구됐을 수 있다 · 자동으로 다시 보내지 않는다 · 다시 보내려면 --fresh"
                   % (scrub(e, key), n)) from None
    except (OSError, http.client.HTTPException, ValueError) as e:
        n = save_partial(a, acc, st, stp, "연결 끊김 %s" % type(e).__name__)
        raise Fail(4, "스트림이 중간에 끊겼다 (%s) — 부분 답 %d 자 · 청구됐을 수 있다 · 자동으로 다시 보내지 않는다 · 다시 보내려면 --fresh"
                   % (scrub("%s: %s" % (type(e).__name__, e), key), n)) from None
    finally:
        try:
            resp.close()
        except Exception:
            pass
    if not acc.done or acc.msg is None:
        n = save_partial(a, acc, st, stp, "message_stop 없이 끝남")
        raise Fail(4, "스트림이 끝 (message_stop) 없이 닫혔다 — 부분 답 %d 자 · 청구됐을 수 있다 · 자동으로 다시 보내지 않는다 · "
                      "다시 보내려면 --fresh (다시 청구 · Console 에서 먼저 확인)" % n)
    msg = acc.msg
    msg["_meta"] = {"request_id": rid, "elapsed_s": round(time.time() - t0, 1), "engine": "anthropic", "api_version": API_VERSION}
    return msg


# ── 명령 ─────────────────────────────────────────────────────────────────────
def get_key():
    k = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not k:
        raise Fail(3, "ANTHROPIC_API_KEY 가 없다 — read -rs ANTHROPIC_API_KEY && export ANTHROPIC_API_KEY 로 넣는다 "
                      "(화면에 안 보인다 · 파일에 쓰지 않는다)")
    return k


def _sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def cmd_run(a):
    if re.match(r"\s*sk-", a.list_key or ""):                # API 키를 인자로 잘못 준 경우 — 값은 보이지 않고 멈춘다
        raise Fail(2, "--list-key 에 API 키 같은 값이 들어왔다 — 목록 key (예: 1) 를 준다 · API 키는 ANTHROPIC_API_KEY 환경 변수로만 (read -rs)")
    if (a.space or "").strip():
        raise Fail(2, "litdb 프로필에 --space 를 줬다 — 우주 자료면 space 프로필 (codex · openai 엔진) 로 돌린다")
    OD.litdb_precheck(a)                                     # --title 필수 · PDF 있음 · 예시가 표준 digest (돈 안 듦)
    if a.max_output < 1:
        raise Fail(2, "--max-output 은 1 이상")
    if a.prices:
        prices_for(a.model, a.prices)                        # 꼴이 틀리면 보내기 전에 멈춘다 (받은 뒤 finish 에서가 아니라)
    runs = Path(a.runs)
    runs.mkdir(parents=True, exist_ok=True)
    stp = runs / ("anthropic_%s.state.json" % a.slug)
    rsp = runs / ("anthropic_%s.response.json" % a.slug)
    out = Path(a.root) / "litdb" / "papers" / ("%s.md" % a.slug)
    if out.exists():
        raise Fail(2, "digest 가 이미 있다 — 덮어쓰지 않는다 (%s)" % OD.shown_path(out, a.root))
    if not a.no_mark_check:                                  # 돈 쓰기 전 · 실행기 marks() 와 같은 정규식
        hits = mark_hits(a.pdf)
        if hits:
            OD.write_atomic(runs / ("anthropic_%s.hold.txt" % a.slug), "\n".join(hits) + "\n")
            log("■ %s 보류 — PDF 글 층에 배포 제한 표지 · 보내지 않음 · digest 안 만듦 (공개 repo 전 사람 확인) · anthropic_%s.hold.txt"
                % (a.slug, a.slug))
            for h in hits[:3]:
                log("   " + h)
            return RC_HOLD
    if not a.no_title_check:
        okt, frac, miss = title_check(a.pdf, a.title)
        if not okt:
            raise Fail(2, "PDF 가 목록 제목과 맞지 않는다 (첫 두 쪽에 제목 낱말 %.0f%% < 60%% · 없는 낱말 %s) — 폴더 (dir) · key · "
                          "파일 이름을 확인한다 · 맞는 PDF 면 --no-title-check (실행기 NOTITLECHECK=1)" % (frac * 100, ", ".join(miss[:8])))
    pdf_sha = [[os.path.basename(p), _sha(p)] for p in order_pdfs(a.pdf)]
    st = None
    cont = cont_from = None
    if a.continue_partial:
        if a.fresh:
            raise Fail(2, "--continue-partial 와 --fresh 는 같이 못 쓴다 — 이어 쓰기는 앞부분을 살리고 --fresh 는 버린다")
        if a.count:
            raise Fail(2, "--continue-partial 은 --count 와 같이 쓰지 않는다")
        cont = load_partial(runs, a.slug)
        old = {}
        if stp.exists():
            try:
                old = json.loads(stp.read_text(encoding="utf-8"))
            except ValueError as e:
                raise Fail(2, "state 파일을 못 읽었다: %s (%s)" % (stp, e))
            if old.get("stop_reason") != "max_tokens":
                raise Fail(2, "앞 시도가 출력 상한 (max_tokens) 으로 끝나지 않았다 (상태 %s · %s) — 이어 쓰지 않는다"
                           % (old.get("status"), old.get("stop_reason")))
            if old.get("pdf_sha256") and old["pdf_sha256"] != pdf_sha:
                raise Fail(2, "끊긴 답을 쓴 PDF 와 지금 PDF 가 다르다 (state 의 pdf_sha256) — 이어 쓰지 않는다 · 새로 돌리려면 --fresh")
        cont_from = old.get("message_id") or "-"
        if not a.dry:
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            for p, kind in ((stp, "state"), (rsp, "response"), (runs / ("anthropic_%s.partial.md" % a.slug), "partial")):
                if p.exists():
                    os.replace(p, p.with_name("anthropic_%s.%s.%s%s" % (a.slug, kind, stamp, p.suffix)))
            log("   이어 쓰기 — 앞 답 %s (출력 상한) 의 앞부분 %d 자 · %d 줄에 이어 쓴다 · 옛 기록을 옮겼다 (%s) · 입력은 다시 청구 · 출력은 남은 부분만"
                % (cont_from, len(cont), cont.count("\n"), stamp))
    if (stp.exists() or rsp.exists()) and not a.dry and not a.count:
        if a.fresh:
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            for p, kind in ((stp, "state"), (rsp, "response"), (runs / ("anthropic_%s.partial.md" % a.slug), "partial")):
                if p.exists():                               # anthropic_<slug>.state.<때>.json 꼴 (openai 판과 같은 이름 규칙)
                    os.replace(p, p.with_name("anthropic_%s.%s.%s%s" % (a.slug, kind, stamp, p.suffix)))
            log("   옛 기록을 옮겼다 (%s) — 새로 보낸다 · 다시 청구" % stamp)
        else:
            try:
                st = json.loads(stp.read_text(encoding="utf-8")) if stp.exists() else {}
            except ValueError as e:
                raise Fail(2, "state 파일을 못 읽었다: %s (%s)" % (stp, e))
            if rsp.exists():
                if st.get("pdf_sha256") and st["pdf_sha256"] != pdf_sha:
                    raise Fail(2, "저장된 답과 지금 PDF 가 다르다 (state 의 pdf_sha256) — 새 PDF 로 돌리려면 --fresh (다시 청구)")
                try:
                    msg = json.loads(rsp.read_text(encoding="utf-8"))
                except ValueError as e:
                    raise Fail(2, "응답 사본을 못 읽었다: %s (%s)" % (rsp, e))
                log("   이어서 — 저장된 답 (메시지 id %s · %s · 모델 %s · 추론 %s) 을 다시 검사한다 · 새로 보내지 않는다"
                    % (msg.get("id"), st.get("created"), st.get("model"), st.get("effort")))
                return finish(a, msg, st or {"model": a.model, "cache_ttl": a.cache_ttl}, False)
            if st.get("status") != "rejected":
                raise Fail(4, "이전 시도 (상태 %s · 메시지 id %s) 가 끝까지 못 받았다 — 서버에서 청구됐을 수 있다. 자동으로 다시 보내지 않는다 "
                              "(중복 청구 방지) · 부분 답 anthropic_%s.partial.md · 다시 보내려면 --fresh (다시 청구 · Console 에서 먼저 확인)"
                           % (st.get("status"), st.get("message_id"), a.slug))
            log("   이전 요청은 생성 전에 거절됐다 (%s) — 청구 없던 시도라 다시 보낸다" % (st.get("why") or "")[:160])
            st = None
    body, human, attached, summ, size = build(a)
    if cont is not None:
        body["messages"][0]["content"].append({"type": "text", "text": CONT_HEAD + cont + "</앞부분>\n"})
        human += "\n\n" + CONT_HEAD + "… (앞부분 %d 자 · %d 줄)\n</앞부분>\n" % (len(cont), cont.count("\n"))
        size = len(json.dumps(body, ensure_ascii=False).encode("utf-8"))
        summ.append("   · 이어 쓰기 — 끝 글 뒤에 [이어 쓰기] 블록 (앞부분 %d 자 · 앞 답 %s) · 요청 %.1f MB" % (len(cont), cont_from, size / 1e6))
    for s in summ:
        log(s)
    OD.write_atomic(runs / ("anthropic_%s.prompt.txt" % a.slug), human)
    if a.dry:
        OD.write_atomic(runs / ("anthropic_%s.request.dry.json" % a.slug), json.dumps(elide(body), ensure_ascii=False, indent=1))
        log("   DRY — 보내지 않았다 · 지시문 anthropic_%s.prompt.txt · 요청 사본 anthropic_%s.request.dry.json" % (a.slug, a.slug))
    if size > a.max_request_mb * 1e6:
        raise Fail(2, "요청이 %.1f MB — API 상한 %g MB 를 넘는다 (안 보냄) · PDF_MODE=text 또는 IMG_MB · IMG_MAX 를 줄인다"
                   % (size / 1e6, a.max_request_mb))
    if a.dry:
        return 0
    key = get_key()
    if a.count:
        cbody = {"model": body["model"], "system": [{k: v for k, v in body["system"][0].items() if k != "cache_control"}],
                 "messages": body["messages"]}
        try:
            r = call_json(a.base_url, key, "POST", "/messages/count_tokens", cbody, a.read_timeout)
        except ApiError as e:
            raise Fail(4, "count_tokens 실패 (HTTP %s · 생성 없음) — %s" % (e.status, e.msg))
        n = r.get("input_tokens")
        pr = prices_for(a.model, a.prices)
        est = "%.4f" % (n * pr[0] / 1e6) if pr and isinstance(n, int) else "-"
        log("COUNT\t%s\t%s" % (n, est))
        log("   입력 %s 토큰 (캐시 없을 때 입력만 어림 $%s · 출력 · 생각은 따로) · 생성 안 함" % (n, est))
        return 0
    phash = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:16]
    st = {"engine": "anthropic", "slug": a.slug, "list_key": a.list_key or "-", "model": a.model, "effort": a.effort, "max_output": a.max_output,
          "cache_ttl": a.cache_ttl, "fallbacks": a.fallbacks, "api_version": API_VERSION, "created": datetime.now().isoformat(timespec="seconds"),
          "prompt_sha16": phash, "pdf_sha256": pdf_sha, "attached": attached, "status": "sending"}
    if cont is not None:
        st.update({"continue_prefix": cont, "continue_from": cont_from})
    OD.write_atomic(stp, json.dumps(st, ensure_ascii=False, indent=1))
    log("   보냄 · 모델 %s · 추론 %s · 출력 상한 %d · 캐시 %s · fallback %s (Ctrl-C 로 끊으면 부분 답만 남는다 — 이어 받기 없음)"
        % (a.model, a.effort, a.max_output, a.cache_ttl, a.fallbacks))
    try:
        msg = stream_run(a, key, body, st, stp)
    except Rejected as e:                                    # 생성 전 거절 — 청구 없음 · 다음 실행은 그대로 다시 보낸다
        st.update({"status": "rejected", "why": scrub(e.msg, key)[:400], "finished": datetime.now().isoformat(timespec="seconds")})
        OD.write_atomic(stp, json.dumps(st, ensure_ascii=False, indent=1))
        raise
    except KeyboardInterrupt:                                # 보내는 중 · 스트림 열리기 전 Ctrl-C — 서버가 시작했는지 모른다
        st.update({"status": "interrupted", "why": "Ctrl-C (스트림 열리기 전)", "finished": datetime.now().isoformat(timespec="seconds")})
        OD.write_atomic(stp, json.dumps(st, ensure_ascii=False, indent=1))
        raise Fail(7, "사용자가 끊음 (스트림 열리기 전) — 서버에서 시작됐는지 모른다 · 다시 보내려면 --fresh (Console 에서 먼저 확인)") from None
    OD.write_atomic(rsp, json.dumps(msg, ensure_ascii=False, indent=1))
    st.update({"status": "done", "message_id": msg.get("id"), "served_model": msg.get("model"), "stop_reason": msg.get("stop_reason"),
               "finished": datetime.now().isoformat(timespec="seconds")})
    OD.write_atomic(stp, json.dumps(st, ensure_ascii=False, indent=1))
    return finish(a, msg, st, True)


def cmd_models(a):
    key = get_key()
    try:
        r = call_json(a.base_url, key, "GET", "/models", None, 60)
    except ApiError as e:
        raise Fail(4, "모델 목록 조회 실패 (HTTP %s) — %s" % (e.status, e.msg))
    rows = [m for m in r.get("data") or [] if isinstance(m, dict)]
    for m in rows:
        i = str(m.get("id"))
        if not a.filter or a.filter.lower() in i.lower():
            log("%s\t%s" % (i, m.get("display_name") or ""))
    if r.get("has_more"):
        log("   (더 있다 — 첫 쪽만 보였다)")
    return 0


def cmd_price(a):
    pr = PRICES.get(a.model)
    if pr is None:
        log("가격표에 없는 모델: %s (토큰만 센다 · 실행기는 TOKCAP 없으면 한 번에 1 편)" % a.model)
        return 1
    log("%s\t입력 %.2f\t출력 %.2f\t캐시쓰기5분 %.2f\t캐시쓰기1시간 %.2f\t캐시읽기 %.2f\t(달러 / 100만 토큰 · claude-api 스킬 표 · 청구 정본은 Console)"
        % ((a.model,) + pr))
    return 0


def cmd_marks(a):
    try:
        hits = mark_hits(a.pdfs)
    except Fail as e:
        log(e.msg)
        return 2
    for h in hits:
        log(h)
    return 0 if hits else 1


def cmd_cancel(a):
    log("Messages API 스트리밍은 서버에 따로 도는 작업이 없다 — 돌고 있으면 Ctrl-C 로 끊는다 (부분 답 · state 가 남는다). 취소할 것 없음.")
    return 2


# ── 명령줄 ───────────────────────────────────────────────────────────────────
def parser():
    ap = argparse.ArgumentParser(description="litdb 논문 → Claude API (Anthropic Messages API) → litdb-curator 표준 digest")
    ap.add_argument("--selftest", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    r = sub.add_parser("run")
    r.add_argument("--root", required=True)
    r.add_argument("--refs", default="", help="참고 파일을 읽을 곳 (기본 = --root)")
    r.add_argument("--runs", required=True)
    r.add_argument("--slug", required=True)
    r.add_argument("--list-key", default="", help="실행 목록의 key (예: 1 · 기록 첫 열 · 없으면 -) — API 키가 아니다 (키는 환경 변수로만)")
    r.add_argument("--profile", choices=("litdb",), default="litdb", help="litdb = 표준 litdb digest (이 엔진은 litdb 만)")
    r.add_argument("--space", default="", help="(받지 않는다 — 주면 rc 2 · 우주 자료는 openai · codex 엔진)")
    r.add_argument("--purpose", default="", help="읽는 목적 — 주면 '## 0.' 절에서 질문마다 답하게 하고 검사한다")
    r.add_argument("--title", default="")
    r.add_argument("--venue", default="")
    r.add_argument("--note", default="")
    r.add_argument("--pdf", action="append", default=[], required=True)
    r.add_argument("--figures-dir", default="")
    r.add_argument("--example", default=OD.EXAMPLE)
    r.add_argument("--model", default=DEFAULT_MODEL)
    r.add_argument("--effort", choices=EFFORTS, default="xhigh")
    r.add_argument("--max-output", type=int, default=100000, help="max_tokens (생각 포함 · Opus 5.5 상한 128000)")
    r.add_argument("--cache-ttl", choices=("1h", "5m", "off"), default="1h", help="system 지시문 캐시 (기본 1h — 여러 편을 이어 돌릴 때)")
    r.add_argument("--fallbacks", choices=("default", "off"), default="default", help="서버 fallback (분류기 거절 → 대체 모델 · 기본 켬)")
    r.add_argument("--pdf-mode", choices=("auto", "file", "text"), default="auto")
    r.add_argument("--pages-max", type=int, default=100)
    r.add_argument("--pdf-mb", type=float, default=16.0, help="document 블록으로 보낼 PDF 합 (원본 MB · base64 는 4/3 배)")
    r.add_argument("--text-max", type=int, default=600000)
    r.add_argument("--img-max", type=int, default=30)
    r.add_argument("--img-mb", type=float, default=6.0)
    r.add_argument("--img-maxpx", type=int, default=2000)
    r.add_argument("--with-tables", action="store_true")
    r.add_argument("--max-request-mb", type=float, default=MAX_REQUEST_MB, help=argparse.SUPPRESS)
    r.add_argument("--prices", default="", help="가격 바꿔 쓰기 '입력,출력,쓰기5분,쓰기1시간,읽기' (달러 / 100만 토큰)")
    r.add_argument("--read-timeout", type=float, default=900.0, help="스트림이 이만큼 (초) 조용하면 끊긴 것으로 본다")
    r.add_argument("--timeout", type=float, default=6 * 3600.0, help="한 편 전체 시간 상한 (초)")
    r.add_argument("--base-url", default="")
    r.add_argument("--no-mark-check", action="store_true", help="배포 제한 표지 검사를 건너뜀 (공개본임을 사람이 확인했을 때만)")
    r.add_argument("--no-title-check", action="store_true", help="PDF 첫 쪽 ↔ 목록 제목 검사를 건너뜀")
    r.add_argument("--dry", action="store_true")
    r.add_argument("--count", action="store_true", help="count_tokens 로 입력 토큰만 센다 (생성 없음)")
    r.add_argument("--fresh", action="store_true")
    r.add_argument("--continue-partial", action="store_true",
                   help="출력 상한에서 끊긴 부분 답에 이어 쓴다 (앞부분 그대로 · 청구 = 입력 다시 + 남은 출력만 · --fresh 와 같이 못 씀)")
    m = sub.add_parser("models")
    m.add_argument("filter", nargs="?", default="")
    m.add_argument("--base-url", default="")
    pr = sub.add_parser("price")
    pr.add_argument("--model", default=DEFAULT_MODEL)
    mk = sub.add_parser("marks")
    mk.add_argument("pdfs", nargs="+")
    c = sub.add_parser("cancel")
    c.add_argument("--runs", default="")
    c.add_argument("--slug", default="")
    return ap


def main(argv=None):
    a = parser().parse_args(argv)
    if a.selftest:
        return selftest()
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip() or None
    try:
        if a.cmd == "run":
            return cmd_run(a)
        if a.cmd == "models":
            return cmd_models(a)
        if a.cmd == "price":
            return cmd_price(a)
        if a.cmd == "marks":
            return cmd_marks(a)
        if a.cmd == "cancel":
            return cmd_cancel(a)
        parser().print_help()
        return 2
    except Fail as e:
        log("■ " + scrub(e.msg, key))
        return e.rc
    except Exception as e:                                   # 예상 못 한 오류도 키를 가린 채로만 보인다
        log("■ 예상 못 한 오류 %s: %s" % (type(e).__name__, scrub(e, key)))
        log(scrub(traceback.format_exc(), key))
        return 1


# ── selftest (가짜 로컬 서버 · SSE · 진짜 urllib 경로 · 진짜 API 안 부름) ──────────────────
GOOD_KEY = "sk-ant-test-SELFTESTKEY0123456789abcd"
BAD_KEY = "sk-ant-test-WRONGKEYXYZ9876543210wxyz"


def _sse(ev, obj, eol="\n"):
    return ("event: %s%sdata: %s%s%s" % (ev, eol, json.dumps(obj, ensure_ascii=False), eol, eol)).encode("utf-8")


def _good(slug, writer=None):
    g = OD._good_litdb(slug, purpose=True)
    g = g.replace("· OpenAI API (litdb-curator", "· Claude API (litdb-curator").replace("> 작성: OpenAI API", WRITER)
    if writer:
        g = re.sub(r"(?m)^> 작성: .*$", lambda m: writer, g, count=1)
    return g


def selftest():
    global BACKOFF, BASE
    import http.server
    import shutil
    ok, bad = [0], [0]

    def chk(name, cond):
        if cond:
            ok[0] += 1
        else:
            bad[0] += 1
            print("  ✗ [claude] " + name)

    BACKOFF = 0.01
    saved_base, BASE = BASE, "http://127.0.0.1:9/v1"        # 시험 중 --base-url 을 빠뜨려도 진짜 API 로 나가지 않게
    mask = lambda k: (k[:7] + "*" * 10 + k[-4:]) if len(k) > 12 else "*"
    SC = {"bodies": [], "post_hdrs": [], "hdrs": 0, "attempts": 0, "posts": 0, "counts": 0, "scen": {}, "busy_left": 0, "cont_pre": []}

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _json(self, code, obj, extra=None):
            raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(raw)

        def _err(self, code, etype, msg, extra=None, details=None):
            e = {"type": etype, "message": msg}
            if details:
                e["details"] = details
            self._json(code, {"type": "error", "error": e, "request_id": "req_selftest"}, extra)

        def _hdr_ok(self):
            SC["hdrs"] += 1
            if self.headers.get("x-api-key") != GOOD_KEY:            # 일부러 키를 통째로 되돌려 준다 — 가림 (scrub) 시험
                self._err(401, "authentication_error", "invalid x-api-key: %s" % (self.headers.get("x-api-key") or ""))
                return False
            if self.headers.get("anthropic-version") != API_VERSION:
                self._err(400, "invalid_request_error", "anthropic-version must be %s" % API_VERSION)
                return False
            return True

        def do_GET(self):
            if not self._hdr_ok():
                return
            if self.path.split("?")[0].endswith("/v1/models"):
                return self._json(200, {"data": [{"id": "claude-opus-5-5", "display_name": "Claude Opus 5.5"},
                                                 {"id": "claude-sonnet-5-5", "display_name": "Claude Sonnet 5.5"}], "has_more": False})
            self._err(404, "not_found_error", "no such path")

        def do_POST(self):
            if not self._hdr_ok():
                return
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
            if self.path.endswith("/messages/count_tokens"):
                SC["counts"] += 1
                bad_keys = [k for k in body if k not in ("model", "system", "messages")]
                if bad_keys:
                    return self._err(400, "invalid_request_error", "count_tokens: unexpected %s" % bad_keys)
                return self._json(200, {"input_tokens": 4321})
            if not self.path.endswith("/messages"):
                return self._err(404, "not_found_error", "no such path")
            SC["attempts"] += 1
            hd = {k.lower(): v for k, v in self.headers.items()}
            beta = hd.get("anthropic-beta", "")
            if ("fallbacks" in body) != (FALLBACK_BETA in beta):
                return self._err(400, "invalid_request_error", "fallbacks needs anthropic-beta %s" % FALLBACK_BETA)
            if any(k in body for k in ("temperature", "top_p", "top_k")):
                return self._err(400, "invalid_request_error", "sampling parameters are not supported")
            ftxt = next((c.get("text", "") for c in body["messages"][0]["content"]
                         if c.get("type") == "text" and c.get("text", "").startswith("[F]")), "")
            m = re.search(r"- slug: (\S+) →", ftxt)
            slug = m.group(1) if m else ""
            wm = re.search(r"(?m)^- 작성 줄 \(그대로 쓴다\): (> 작성: .*)$", ftxt)
            scen = SC["scen"].get(slug, "ok")
            if scen == "busy" and SC["busy_left"] > 0:
                SC["busy_left"] -= 1
                return self._err(529, "overloaded_error", "Overloaded", {"retry-after": "0"})
            if scen == "spendcap":
                return self._err(429, "rate_limit_error", "monthly spend limit reached",
                                 details={"error_code": "enforced_spend_limit_reached"})
            SC["posts"] += 1
            SC["bodies"].append(body)
            SC["post_hdrs"].append(hd)
            text = _good(slug, wm.group(1) if wm else None)
            if scen == "bad":
                text = text.replace("<!-- 끝 보고", "<!-- 끝")
            elif scen == "fenced":
                text = "```markdown\n" + text + "```"
            if scen in ("cont", "cont_max"):                  # 이어 쓰기 — 요청 끝 블록의 앞부분을 떼고 나머지만 보낸다
                ctext = next((c.get("text", "") for c in body["messages"][0]["content"]
                              if c.get("type") == "text" and c.get("text", "").startswith("[이어 쓰기]")), "")
                mm = re.search(r"<앞부분>\n(.*)</앞부분>\n?\Z", ctext, re.S)
                pre = mm.group(1) if mm else ""
                SC["cont_pre"].append(pre)
                text = text[len(pre):] if pre and text.startswith(pre) else "CONT_MISMATCH\n" + text
            eol = "\r\n" if scen == "crlf" else "\n"
            mid = "msg_selftest_%d" % SC["posts"]
            req_model = body.get("model")
            served = "claude-opus-5" if scen in ("fallback", "fallback_mid") else req_model
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            wr = self.wfile.write
            u0 = {"input_tokens": 2000, "cache_creation_input_tokens": 500, "cache_read_input_tokens": 0, "output_tokens": 1,
                  "cache_creation": {"ephemeral_5m_input_tokens": 0, "ephemeral_1h_input_tokens": 500}}
            start = {"id": mid, "type": "message", "role": "assistant", "model": served, "content": [], "stop_reason": None}
            if scen != "nousage":
                start["usage"] = u0
            wr((": keepalive comment" + eol + eol).encode("utf-8"))
            wr(_sse("message_start", {"type": "message_start", "message": start}, eol))
            wr(_sse("ping", {"type": "ping"}, eol))
            i = 0
            if scen == "fallback":
                wr(_sse("content_block_start", {"type": "content_block_start", "index": 0, "content_block":
                        {"type": "fallback", "from": {"model": req_model}, "to": {"model": served}}}, eol))
                wr(_sse("content_block_stop", {"type": "content_block_stop", "index": 0}, eol))
                i = 1
            wr(_sse("content_block_start", {"type": "content_block_start", "index": i,
                                            "content_block": {"type": "thinking", "thinking": "", "signature": ""}}, eol))
            wr(_sse("content_block_delta", {"type": "content_block_delta", "index": i,
                                            "delta": {"type": "signature_delta", "signature": "sig-selftest"}}, eol))
            wr(_sse("content_block_stop", {"type": "content_block_stop", "index": i}, eol))
            i += 1
            chunks = [text[k:k + 97] for k in range(0, len(text), 97)]
            if scen == "fallback_mid":                        # 요청 모델이 앞 조각을 쓰고 거절 → 경계 블록 → 대체 모델이 잇는다
                wr(_sse("content_block_start", {"type": "content_block_start", "index": i, "content_block": {"type": "text", "text": ""}}, eol))
                for ch in chunks[:5]:
                    wr(_sse("content_block_delta", {"type": "content_block_delta", "index": i, "delta": {"type": "text_delta", "text": ch}}, eol))
                wr(_sse("content_block_stop", {"type": "content_block_stop", "index": i}, eol))
                wr(_sse("content_block_start", {"type": "content_block_start", "index": i + 1, "content_block":
                        {"type": "fallback", "from": {"model": req_model}, "to": {"model": served}}}, eol))
                wr(_sse("content_block_stop", {"type": "content_block_stop", "index": i + 1}, eol))
                i, chunks = i + 2, chunks[5:]
            wr(_sse("content_block_start", {"type": "content_block_start", "index": i, "content_block": {"type": "text", "text": ""}}, eol))
            if scen in ("refusal", "maxtok", "drop", "sseerr", "cont_max"):
                chunks = chunks[:3]
            for ch in chunks:
                wr(_sse("content_block_delta", {"type": "content_block_delta", "index": i, "delta": {"type": "text_delta", "text": ch}}, eol))
            if scen == "drop":                                # 끝 (message_stop) 없이 연결을 닫는다
                self.close_connection = True
                return
            if scen == "sseerr":
                wr(_sse("error", {"type": "error", "error": {"type": "overloaded_error", "message": "Overloaded"}}, eol))
                self.close_connection = True
                return
            wr(_sse("content_block_stop", {"type": "content_block_stop", "index": i}, eol))
            stop = {"refusal": "refusal", "maxtok": "max_tokens", "cont_max": "max_tokens"}.get(scen, "end_turn")
            md = {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None},
                  "usage": {"output_tokens": 900, "output_tokens_details": {"thinking_tokens": 300}}}
            if scen == "refusal":
                md["delta"]["stop_details"] = {"type": "refusal", "category": "cyber", "explanation": "selftest"}
            if scen in ("fallback", "fallback_mid"):
                md["usage"]["iterations"] = [{"type": "message", "model": req_model}, {"type": "fallback_message", "model": served}]
            if scen == "nousage":
                md.pop("usage")
            wr(_sse("message_delta", md, eol))
            wr(_sse("message_stop", {"type": "message_stop"}, eol))

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d/v1" % srv.server_address[1]
    saved_env = {k: os.environ.get(k) for k in ("ANTHROPIC_API_KEY", "no_proxy", "NO_PROXY")}
    os.environ["no_proxy"] = os.environ["NO_PROXY"] = "127.0.0.1,localhost"
    os.environ["ANTHROPIC_API_KEY"] = GOOD_KEY
    T = Path(tempfile.mkdtemp(prefix="claudedigest_"))
    root, runs = T / "root", T / "root" / "_api_runs"
    OD._fake_refs(root)
    w = lambda rel, s: (root / rel).parent.mkdir(parents=True, exist_ok=True) or (root / rel).write_text(s, encoding="utf-8")
    w(OD.LITDB_EXAMPLE, "<!-- digest -->\n\n# Ex2 — 결론\n\n> slug `ex2` · DOI `x`\n> 작성: Claude (litdb-curator)\n\n"
                        "## 0. 읽기축\nLITDB-EXAMPLE-BODY-SHOULD-NOT-APPEAR\n## 1. 한 줄 요약\nx\n### 1-1 소절 LITDB-OUTLINE-MARK\ny\n")
    (root / "litdb" / "papers").mkdir(parents=True, exist_ok=True)
    fz = OD._fitz()
    nopdf = fz is None
    TITLE = "Toy Carbon Nanotube Junction Resistance Study"
    inbox = root / "litdb" / "inbox" / "toybatch"
    inbox.mkdir(parents=True, exist_ok=True)

    def mkpdf(path, lines, hidden=None):
        if fz is None:
            path.write_bytes(b"%PDF-1.4\n% toy " + path.name.encode("utf-8") + b"\n")
            return path
        d = fz.open()
        pg = d.new_page()
        y = 72
        for ln in lines:
            pg.insert_text((72, y), ln, fontsize=11)
            y += 16
        if hidden:
            pg.insert_text((72, 700), hidden, fontsize=5, color=(0.95, 0.95, 0.95))
        d.save(str(path))
        d.close()
        return path

    main_pdf = mkpdf(inbox / "1. Toy main.pdf", [TITLE, "Body text LITDB-PAGE-MARK"])
    si_pdf = mkpdf(inbox / "1. Sup) Toy main.pdf", ["Supporting Information for " + TITLE])
    hot_pdf = mkpdf(inbox / "2. Hot.pdf", [TITLE], hidden="CONFIDENTIAL - NOT FOR PUBLIC RELEASE")
    other_pdf = mkpdf(inbox / "3. Other.pdf", ["Graphene oxide supercapacitor electrolyte review"])
    figdir = root / "litdb" / "figures"
    png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")
    allout = []

    def mkfig(slug):
        fd = figdir / slug
        fd.mkdir(parents=True, exist_ok=True)
        rows = []
        for fn, kind, lab, pgn in (("fig_1.png", "figure", "1", 1), ("fig_2.png", "figure", "2", 1)):
            (fd / fn).write_bytes(png)
            rows.append({"key": fn, "kind": kind, "label": lab, "page": pgn, "file": fn, "caption": "Caption %s" % lab, "src": "toy.pdf"})
        (fd / "figures.json").write_text(json.dumps({"slug": slug, "figures": rows, "missing_labels": []}, ensure_ascii=False, indent=1),
                                        encoding="utf-8")
        return fd

    def cmd(argv, key=GOOD_KEY):
        if key is None:
            os.environ.pop("ANTHROPIC_API_KEY", None)
        else:
            os.environ["ANTHROPIC_API_KEY"] = key
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                try:
                    rc = main(argv)
                except SystemExit as e:                  # argparse 오류도 rc 로 (selftest 가 조용히 끝나지 않게)
                    rc = e.code if isinstance(e.code, int) else 2
        finally:
            os.environ["ANTHROPIC_API_KEY"] = GOOD_KEY
        allout.append(buf.getvalue())
        return rc, buf.getvalue()

    def run(slug, scen="ok", extra=(), title=TITLE, purpose="접합 저항 · 길이 의존", pdfs=None, key=GOOD_KEY, checks=True):
        SC["scen"][slug] = scen
        argv = ["run", "--profile", "litdb", "--root", str(root), "--runs", str(runs), "--slug", slug, "--list-key", "k-" + slug,
                "--venue", "J. 2026", "--figures-dir", str(mkfig(slug)), "--model", DEFAULT_MODEL, "--effort", "xhigh",
                "--base-url", base]
        for p in (pdfs or [si_pdf, main_pdf]):              # SI 를 먼저 줘도 본문이 먼저 가야 한다
            argv += ["--pdf", str(p)]
        if title is not None:
            argv += ["--title", title]
        if purpose:
            argv += ["--purpose", purpose]
        if nopdf and checks:
            argv += ["--no-mark-check", "--no-title-check"]
        argv += list(extra)
        return cmd(argv, key)

    dg = lambda s: root / "litdb" / "papers" / ("%s.md" % s)
    rf = lambda s, ext: runs / ("anthropic_%s.%s" % (s, ext))

    def ledger_rows():
        p = runs / LEDGER
        if not p.is_file():
            return []
        lines = p.read_text(encoding="utf-8").splitlines()
        head = lines[0].split("\t") if lines else []
        return [dict(zip(head, ln.split("\t"))) for ln in lines[1:] if ln.strip()]

    try:
        # ① 양성: 보냄 → 스트림 → 검사 통과 → digest · viewed · USAGE · 기록
        rc, out = run("c_ok")
        chk("양성: rc 0 · digest 씀", rc == 0 and dg("c_ok").is_file())
        b = SC["bodies"][-1] if SC["bodies"] else {}
        hd = SC["post_hdrs"][-1] if SC["post_hdrs"] else {}
        chk("머리: x-api-key · anthropic-version 2026-10-21 · fallback beta · Authorization 없음",
            hd.get("x-api-key") == GOOD_KEY and hd.get("anthropic-version") == "2026-10-21"
            and FALLBACK_BETA in hd.get("anthropic-beta", "") and "authorization" not in hd)
        chk("본문: model · stream · max_tokens · adaptive · effort · fallbacks default · 표본 매개변수 없음",
            b.get("model") == DEFAULT_MODEL and b.get("stream") is True and b.get("max_tokens") == 100000
            and b.get("thinking") == {"type": "adaptive"} and b.get("output_config") == {"effort": "xhigh"}
            and b.get("fallbacks") == "default" and not any(k in b for k in ("temperature", "top_p", "top_k")))
        sysb = b.get("system") or [{}]
        ins = sysb[0].get("text", "")
        chk("system: 한 블록 · cache_control ephemeral ttl 1h",
            len(sysb) == 1 and sysb[0].get("cache_control") == {"type": "ephemeral", "ttl": "1h"})
        chk("system: Claude 규칙 1–12 · 절차서 · 틀 · 기준선 · 예시 목차",
            re.findall(r"(?m)^(\d+)\. ", ins.split("\n\n[A] ")[0]) == [str(k) for k in range(1, 13)]
            and "Claude API (Anthropic Messages API)" in ins and "SPEC-BODY-MARK" in ins and "BASELINE-MARK" in ins
            and "LITDB-OUTLINE-MARK" in ins)
        chk("system: 엔진 말 (OpenAI · input_file · input_image) · 우주 정의 · 예시 본문 없음 (음성)",
            ins != "" and not any(x in ins for x in ("OpenAI", "input_file", "input_image", "P-MARK", "S-MARK", "K-MARK",
                                                     "SPACE-SECTION-MARK", "LITDB-EXAMPLE-BODY-SHOULD-NOT-APPEAR")))
        cont = ((b.get("messages") or [{}])[0]).get("content") or []
        types = [c.get("type") for c in cont]
        chk("user: document 둘 맨 앞 → [F] → 크롭 image 둘 (image/png) → 끝 글",
            types[:2] == ["document", "document"] and len(types) > 2 and types[2] == "text"
            and cont[2].get("text", "").startswith("[F]") and types.count("image") == 2
            and all((c.get("source") or {}).get("media_type") == "image/png" for c in cont if c.get("type") == "image")
            and types[-1] == "text" and all((c.get("source") or {}).get("media_type") == "application/pdf"
                                            for c in cont if c.get("type") == "document"))
        chk("문서 순서: SI 를 먼저 줘도 본문이 먼저 (base64 · 줄바꿈 없음)",
            len(cont) > 1 and base64.b64decode((cont[0].get("source") or {}).get("data", "")) == main_pdf.read_bytes()
            and base64.b64decode((cont[1].get("source") or {}).get("data", "")) == si_pdf.read_bytes()
            and "\n" not in (cont[0].get("source") or {}).get("data", "x\n"))
        ftxt = cont[2].get("text", "") if len(cont) > 2 else ""
        chk("[F]: 작성 줄 · 서지 · 읽는 목적 · 문서 1 본문 / 문서 2 SI · space 없음",
            "%s (모델 %s · 추론 xhigh) · " % (WRITER, DEFAULT_MODEL) in ftxt and TITLE + " — J. 2026" in ftxt
            and "접합 저항 · 길이 의존" in ftxt and "문서 1 (본문)" in ftxt and "문서 2 (SI)" in ftxt and "space" not in ftxt)
        chk("USAGE 줄 (입력 2000 + 캐시 쓰기 500 = 2500 · 캐시 읽기 0 · 출력 900 · 생각 300)",
            "USAGE\t2500\t0\t900\t300\tend_turn\tmsg_selftest_" in out)
        L = ledger_rows()
        chk("기록: 머리줄 + 한 줄 · 11-30 열 + 캐시 읽기 · 쓰기 · 달러 · 모델",
            len(L) == 1 and L[0].get("key") == "k-c_ok" and L[0].get("slug") == "c_ok" and L[0].get("input_tokens") == "2500"
            and L[0].get("cached_tokens") == "0" and L[0].get("output_tokens") == "900" and L[0].get("reasoning_tokens") == "300"
            and L[0].get("rc") == "0" and L[0].get("response_id", "").startswith("msg_selftest_")
            and L[0].get("cache_read_tokens") == "0" and L[0].get("cache_write_tokens") == "500"
            and L[0].get("usd_est") == "0.0300" and L[0].get("model") == DEFAULT_MODEL and L[0].get("stop_reason") == "end_turn")
        try:
            fj = json.loads((figdir / "c_ok" / "figures.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            fj = {"figures": [{}]}
        chk("figures.json viewed 표시 (Claude API · image 블록)",
            all(r.get("viewed") for r in fj["figures"]) and "Claude API" in str(fj["figures"][0].get("viewed_how")))
        try:
            st = json.loads(rf("c_ok", "state.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            st = {}
        chk("state: done · 메시지 id · 응답 사본", st.get("status") == "done" and str(st.get("message_id", "")).startswith("msg_selftest_")
            and rf("c_ok", "response.json").is_file())
        # ② 형식 실패 → rc 6 · digest 안 씀 · rejected 남김 · 기록은 남김
        n0 = SC["posts"]
        rc, out = run("c_bad", "bad")
        chk("형식 음성: rc 6 · digest 없음 · rejected · 한 번 보냄", rc == 6 and not dg("c_bad").exists()
            and rf("c_bad", "rejected.md").is_file() and SC["posts"] == n0 + 1)
        chk("형식 음성도 기록 한 줄 (rc 6)", [r.get("rc") for r in ledger_rows() if r.get("slug") == "c_bad"] == ["6"])
        # ③ 재개 — 새 청구 없음
        n0 = SC["posts"]
        rc, out = run("c_bad", "ok")
        chk("재개: 저장된 답을 다시 검사 · 새로 안 보냄 · rc 6 · resumed", rc == 6 and SC["posts"] == n0 and "\tresumed" in out)
        chk("재개: 같은 메시지 id 는 기록에 한 번만", len([r for r in ledger_rows() if r.get("slug") == "c_bad"]) == 1)
        if dg("c_ok").exists():
            dg("c_ok").unlink()
        rc, out = run("c_ok")
        chk("재개: digest 를 지운 뒤 다시 돌리면 저장된 답으로 다시 씀 · 새 청구 없음",
            rc == 0 and dg("c_ok").is_file() and SC["posts"] == n0 and "\tresumed" in out)
        rc, out = run("c_bad", "ok", extra=["--fresh"])
        chk("--fresh: 다시 보냄 · 옛 기록 옮김 · rc 0", rc == 0 and SC["posts"] == n0 + 1 and dg("c_bad").is_file()
            and any(p.name.startswith("anthropic_c_bad.state.") and p.name != "anthropic_c_bad.state.json" for p in runs.iterdir()))
        # ④ 돈 쓰기 전 거부 — 표지 · 제목 · 입력
        n0, nh = SC["posts"], SC["hdrs"]
        if not nopdf:
            rc, out = run("c_hold", pdfs=[hot_pdf])
            hold = rf("c_hold", "hold.txt")
            chk("표지: rc 10 · hold.txt (걸린 줄) · 안 보냄 · digest 없음", rc == RC_HOLD and hold.is_file()
                and "CONFIDENTIAL" in hold.read_text(encoding="utf-8") and SC["hdrs"] == nh and not dg("c_hold").exists())
            rc, out = run("c_hold2", pdfs=[hot_pdf], extra=["--no-mark-check"])
            chk("표지: --no-mark-check 면 보냄 (양성 짝)", rc == 0 and SC["posts"] == n0 + 1)
            rc, out = run("c_title", pdfs=[other_pdf])
            chk("제목: PDF 첫 쪽이 목록 제목과 다르면 rc 2 · 안 보냄", rc == 2 and SC["posts"] == n0 + 1 and "제목" in out)
            rc, out = run("c_title2", pdfs=[other_pdf], extra=["--no-title-check"])
            chk("제목: --no-title-check 면 보냄 (양성 짝)", rc == 0 and SC["posts"] == n0 + 2)
            broken = inbox / "broken.pdf"
            broken.write_bytes(b"not a pdf at all")
            r_hot, _ = cmd(["marks", str(hot_pdf)])
            r_cold, _ = cmd(["marks", str(main_pdf)])
            r_br, _ = cmd(["marks", str(broken)])
            chk("marks: 표지 0 · 없음 1 · 못 엶 2 (실행기 marks() 와 같은 약속)", (r_hot, r_cold, r_br) == (0, 1, 2))
        else:
            rc, out = run("c_hold", pdfs=[hot_pdf], checks=False)
            chk("PyMuPDF 없음: 표지 검사를 못 하면 rc 2 · 안 보냄 (멈춤)", rc == 2 and SC["hdrs"] == nh)
        n0, nh = SC["posts"], SC["hdrs"]
        rc, out = run("c_badprice", extra=["--prices", "1,2,3"])
        chk("--prices 꼴이 틀리면 보내기 전에 rc 2 (돈 쓴 뒤가 아니라)", rc == 2 and SC["hdrs"] == nh and "--prices" in out)
        rc, out = run("c_keyarg", extra=["--list-key", GOOD_KEY])
        chk("--list-key 에 API 키 같은 값 → rc 2 · 안 보냄 · 값은 안 보임", rc == 2 and SC["hdrs"] == nh and GOOD_KEY not in out)
        rc, out = run("c_sp", extra=["--space", "scenario=A · hyp= · claim="])
        chk("--space 주면 rc 2 · 안 보냄", rc == 2 and SC["hdrs"] == nh)
        rc, out = run("c_notitle", title=None)
        chk("--title 없으면 rc 2 · 안 보냄", rc == 2 and SC["hdrs"] == nh)
        rc, out = run("c_ok")
        chk("digest 있으면 rc 2 · 덮어쓰지 않음", rc == 2 and SC["hdrs"] == nh)
        rc, out = run("c_big", extra=["--max-request-mb", "0.001"])
        chk("요청 크기 상한 (32 MB) 을 넘으면 rc 2 · 안 보냄", rc == 2 and SC["hdrs"] == nh and "MB" in out)
        # ⑤ 키
        rc, out = run("c_nokey", key=None)
        chk("키 없음: rc 3 · 서버에 아무 요청 없음 · read -rs 안내", rc == 3 and SC["hdrs"] == nh and "read -rs" in out)
        rc, out = run("c_dry", extra=["--dry"], key=None)
        dry = rf("c_dry", "request.dry.json")
        chk("DRY: 키 없이 rc 0 · 안 보냄 · 지시문 · 요청 사본 (base64 생략) · state 없음",
            rc == 0 and SC["hdrs"] == nh and rf("c_dry", "prompt.txt").is_file() and dry.is_file()
            and "생략" in dry.read_text(encoding="utf-8") and not rf("c_dry", "state.json").exists())
        rc, out = run("c_401", key=BAD_KEY)
        chk("401 (틀린 키 · 서버가 키를 되돌려 줌): rc 4 · 키 가림", rc == 4 and BAD_KEY not in out and "authentication_error" in out
            and ("<키 가림>" in out or "sk-<가림>" in out))
        n0 = SC["posts"]
        rc, out = run("c_401")
        chk("생성 전 거절 (401) 뒤에는 --fresh 없이 다시 보낸다 (청구 없던 시도)", rc == 0 and SC["posts"] == n0 + 1 and dg("c_401").is_file())
        # ⑥ 끊김 · 스트림 오류 — 자동으로 다시 보내지 않는다
        n0 = SC["posts"]
        rc, out = run("c_drop", "drop")
        try:
            sdrop = json.loads(rf("c_drop", "state.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            sdrop = {}
        chk("끊김: rc 4 · 부분 답 · digest 없음 · state interrupted", rc == 4 and rf("c_drop", "partial.md").is_file()
            and not dg("c_drop").exists() and sdrop.get("status") == "interrupted" and SC["posts"] == n0 + 1)
        chk("끊김: 기록 한 줄 (입력 2500 · 출력 ? · rc 4)",
            [(r.get("input_tokens"), r.get("output_tokens"), r.get("rc")) for r in ledger_rows() if r.get("slug") == "c_drop"]
            == [("2500", "?", "4")])
        rc, out = run("c_drop", "ok")
        chk("끊긴 뒤 다시 돌려도 자동으로 안 보냄 (중복 청구 방지) · --fresh 안내", rc == 4 and SC["posts"] == n0 + 1 and "--fresh" in out)
        rc, out = run("c_sseerr", "sseerr")
        chk("스트림 오류 이벤트 (overloaded_error): rc 4 · 부분 답", rc == 4 and rf("c_sseerr", "partial.md").is_file()
            and "overloaded_error" in out)
        # ⑦ 거절 · 출력 상한
        rc, out = run("c_ref", "refusal")
        chk("거절 (stop_reason refusal): rc 5 · digest 없음 · 범주 표시", rc == 5 and not dg("c_ref").exists() and "cyber" in out)
        rc, out = run("c_max", "maxtok")
        chk("출력 상한 (max_tokens): rc 5 · 부분 답 · MAXOUT 안내", rc == 5 and rf("c_max", "partial.md").is_file() and "MAXOUT" in out)
        n0 = SC["posts"]
        rc, out = run("c_max", "ok")
        chk("저장된 답이 end_turn 이 아니면 rc 8 · 새로 안 보냄", rc == 8 and SC["posts"] == n0)
        # ⑦-2 이어 쓰기 — 출력 상한에서 끊긴 앞부분은 그대로 두고 남은 부분만 받는다 (1저자 12-01 밤 · 두 번 청구 막기)
        rc, out = run("c_max", "cont", extra=("--continue-partial", "--fresh"))
        chk("이어 쓰기: --fresh 와 같이 주면 rc 2 · 안 보냄", rc == 2 and SC["posts"] == n0)
        rc, out = run("c_nopart", "cont", extra=("--continue-partial",))
        chk("이어 쓰기: 부분 답이 없으면 rc 2 · 안 보냄", rc == 2 and SC["posts"] == n0 and "부분 답" in out)
        n1 = SC["posts"]
        rc, out = run("c_ref", "cont", extra=("--continue-partial",))
        chk("이어 쓰기: 출력 상한이 아닌 시도 (거절) 의 부분 답은 rc 2 · 안 보냄", rc == 2 and SC["posts"] == n1)
        part0 = rf("c_max", "partial.md").read_text(encoding="utf-8") if rf("c_max", "partial.md").is_file() else ""
        rc, out = run("c_max", "cont", extra=("--continue-partial", "--dry"))
        dry = rf("c_max", "request.dry.json")
        chk("이어 쓰기 DRY: rc 0 · 안 보냄 · 요청 끝 블록 = 이어 쓰기 · 부분 답은 그 자리에",
            rc == 0 and SC["posts"] == n1 and dry.is_file() and "[이어 쓰기]" in dry.read_text(encoding="utf-8")
            and rf("c_max", "partial.md").is_file())
        rc, out = run("c_max", "cont", extra=("--continue-partial",))
        pre = SC["cont_pre"][-1] if SC["cont_pre"] else ""
        last = (SC["bodies"][-1]["messages"][0]["content"][-1] if SC["bodies"] else {}).get("text", "")
        txt = dg("c_max").read_text(encoding="utf-8") if dg("c_max").is_file() else ""
        chk("이어 쓰기: rc 0 · 한 번 보냄 · 끝 블록 = 이어 쓰기 · 앞부분 = 끊긴 줄 뺀 부분 답 · digest = 앞부분 + 이어 쓴 것",
            rc == 0 and SC["posts"] == n1 + 1 and last.startswith("[이어 쓰기]") and bool(pre) and pre.endswith("\n")
            and part0.startswith(pre) and len(pre) < len(part0) and txt.startswith(pre) and "CONT_MISMATCH" not in txt)
        chk("이어 쓰기: 옛 부분 답은 옮김 (이름에 때) · 기록 끝 줄 rc 0",
            not rf("c_max", "partial.md").exists() and any(q.name.startswith("anthropic_c_max.partial.") for q in runs.iterdir())
            and [r.get("rc") for r in ledger_rows() if r.get("slug") == "c_max"][-1:] == ["0"])
        rc, out = run("c_max2", "maxtok")
        rc, out = run("c_max2", "cont_max", extra=("--continue-partial",))
        p2 = rf("c_max2", "partial.md").read_text(encoding="utf-8") if rf("c_max2", "partial.md").is_file() else ""
        pre2 = SC["cont_pre"][-1] if SC["cont_pre"] else ""
        chk("이어 쓰기가 또 끊기면: rc 5 · 부분 답 = 앞부분 + 이번 조각 (더 길다)",
            rc == 5 and bool(pre2) and p2.startswith(pre2) and len(p2) > len(pre2) + 50)
        rc, out = run("c_max2", "cont", extra=("--continue-partial",))
        t2 = dg("c_max2").read_text(encoding="utf-8") if dg("c_max2").is_file() else ""
        chk("한 번 더 이어 쓰면 rc 0 · digest 에 CONT_MISMATCH 없음", rc == 0 and bool(t2) and "CONT_MISMATCH" not in t2)
        # ⑧ 재시도 · 지출 상한
        SC["busy_left"] = 1
        na = SC["attempts"]
        rc, out = run("c_busy", "busy")
        chk("529 과부하 한 번 → 다시 보내 rc 0 (시도 둘)", rc == 0 and SC["attempts"] == na + 2 and dg("c_busy").is_file())
        na = SC["attempts"]
        rc, out = run("c_cap", "spendcap")
        try:
            scap = json.loads(rf("c_cap", "state.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            scap = {}
        chk("429 월 지출 상한: 다시 안 보냄 · rc 4 · state rejected", rc == 4 and SC["attempts"] == na + 1 and "지출" in out
            and scap.get("status") == "rejected")
        # ⑨ fallback — 실제 모델을 작성 줄 · 기록에 (답 전에 바뀜 = 전부 대체 모델)
        rc, out = run("c_fb", "fallback")
        txt = dg("c_fb").read_text(encoding="utf-8") if dg("c_fb").exists() else ""
        chk("fallback: rc 0 · 작성 줄 '모델 요청 → 실제 (답 전 전환)' · 기록 모델 claude-opus-5",
            rc == 0 and bool(re.search(r"(?m)^> 작성: Claude API \(모델 claude-opus-5-5 → claude-opus-5 \(서버 fallback · 답 전에 바뀜", txt))
            and [r.get("model") for r in ledger_rows() if r.get("slug") == "c_fb"] == ["claude-opus-5"])
        chk("fallback: 달러는 답한 모델 값 (5 · 25 · 쓰기 1h 10 /MTok → 0.0375)",
            [r.get("usd_est") for r in ledger_rows() if r.get("slug") == "c_fb"] == ["0.0375"])
        rc, out = run("c_fbmid", "fallback_mid")
        txt = dg("c_fbmid").read_text(encoding="utf-8") if dg("c_fbmid").exists() else ""
        chk("fallback (답 도중 전환): 두 조각을 이어 rc 0 · 작성 줄 '앞부분은 요청 모델일 수 있다'",
            rc == 0 and "(서버 fallback · 앞부분은 요청 모델일 수 있다)" in txt and "<!-- 끝 보고" in txt)
        # ⑩ 선택 · 응답 꼴
        rc, out = run("c_nofb", extra=["--fallbacks", "off", "--cache-ttl", "5m"])
        b = SC["bodies"][-1] if SC["bodies"] else {}
        hd = SC["post_hdrs"][-1] if SC["post_hdrs"] else {}
        chk("--fallbacks off: 필드 · beta 머리 없음 · --cache-ttl 5m = ephemeral 만", rc == 0 and "fallbacks" not in b
            and FALLBACK_BETA not in hd.get("anthropic-beta", "") and (b.get("system") or [{}])[0].get("cache_control") == {"type": "ephemeral"})
        rc, out = run("c_nocache", extra=["--cache-ttl", "off"])
        chk("--cache-ttl off: cache_control 없음", rc == 0 and "cache_control" not in ((SC["bodies"][-1].get("system") or [{}])[0]))
        rc, out = run("c_fence", "fenced")
        chk("코드 울타리로 감싼 답도 벗겨서 rc 0", rc == 0 and not dg("c_fence").read_text(encoding="utf-8").startswith("```"))
        rc, out = run("c_nousage", "nousage")
        chk("usage 없음: digest 는 쓰고 rc 9 · USAGE_UNKNOWN", rc == 9 and dg("c_nousage").is_file() and "USAGE_UNKNOWN" in out)
        rc, out = run("c_crlf", "crlf")
        chk("CRLF 줄 끝 SSE 도 읽는다", rc == 0 and dg("c_crlf").is_file())
        # ⑪ 세기 (count_tokens) — 생성 없음
        n0, c0 = SC["posts"], SC["counts"]
        rc, out = run("c_count", extra=["--count"])
        chk("--count: count_tokens 한 번 · 생성 없음 · state 없음 · COUNT 줄", rc == 0 and SC["counts"] == c0 + 1
            and SC["posts"] == n0 and not rf("c_count", "state.json").exists() and "COUNT\t4321" in out)
        # ⑫ 단위: 규칙 대응표 · 검사기 · SSE · 가격 · 모델 목록
        try:
            claude_rules(OD.RULES_LITDB.replace("OpenAI API 한 번의", "OpenAI 한 번의"))
            chk("규칙 대응표: openai 규칙 문장이 바뀌면 멈춤 (rc 2)", False)
        except Fail as e:
            chk("규칙 대응표: openai 규칙 문장이 바뀌면 멈춤 (rc 2)", e.rc == 2)
        except Exception:
            chk("규칙 대응표: openai 규칙 문장이 바뀌면 멈춤 (rc 2)", False)
        g = _good("s1")
        chk("검사: 좋은 digest (Claude 작성 줄) 오류 0", validate(g, "s1", True)[0] == [])
        chk("검사: Claude 작성 줄 없으면 오류", validate(g.replace(WRITER, "> 작성: 누군가"), "s1", True)[0] != [])
        chk("검사: OpenAI 작성 줄 (엔진 섞임) 이면 오류", validate(g.replace(WRITER, "> 작성: OpenAI API"), "s1", True)[0] != [])
        chk("SI 이름 규칙: 'Sup)' · 'Sup2)' 만 (제목 낱말 Superconducting · Supported 는 본문)",
            [is_si(n) for n in ("1. Sup) T.pdf", "c7. Sup2) data.zip", "1. Superconducting fibers.pdf", "2. Supported Pt.pdf")]
            == [True, True, False, False])
        fp = io.BytesIO(b"event: a\r\ndata: {\"x\": 1}\r\n\r\n: comment\n\nevent: b\ndata: {\"y\":\ndata: 2}\n\n")
        chk("SSE: CRLF · 주석 줄 · 여러 data 줄", list(sse_events(fp)) == [("a", '{"x": 1}'), ("b", '{"y":\n2}')])
        rc, out = cmd(["price", "--model", DEFAULT_MODEL])
        r2, _ = cmd(["price", "--model", "claude-unknown-9"])
        chk("price: 아는 모델 rc 0 (4 · 20) · 모르는 모델 rc 1", rc == 0 and "4.00" in out and "20.00" in out and r2 == 1)
        rc, out = cmd(["models", "--base-url", base])
        chk("models: 목록", rc == 0 and "claude-opus-5-5" in out)
        # ⑬ 키가 화면 · 파일 어디에도 없다
        texts = "".join(allout)
        for p in list(runs.glob("*")) + list((root / "litdb" / "papers").glob("*")):
            if p.is_file():
                texts += p.read_text(encoding="utf-8", errors="replace")
        chk("키가 출력 · state · 기록 · 응답 · 부분 답 · digest 어디에도 없다",
            texts != "" and GOOD_KEY not in texts and BAD_KEY not in texts and "SELFTESTKEY" not in texts and "WRONGKEYXYZ" not in texts)
        # ⑭ 진짜 참고 파일로 지시문이 만들어지나 (저장소 안에서만)
        real = Path(__file__).resolve().parents[2]
        if (real / OD.REFS["spec"]).is_file() and (real / OD.LITDB_EXAMPLE).is_file() and (real / OD.REFS["baseline"]).is_file():
            ins = instructions(str(real), OD.LITDB_EXAMPLE)
            chk("진짜 참고 파일: Claude 규칙 · 절차서 · 예시 목차 · 우주 기획 정의 없음",
                "Claude API (Anthropic Messages API)" in ins and "litdb-curator" in ins and "(절 목차)" in ins
                and "[E] 우주배터리 기획 정의" not in ins and "input_file" not in ins.split("\n\n[A] ")[0])
        else:
            print("  (진짜 참고 파일 없음 — 진짜 지시문 시험 건너뜀 · 저장소 밖이거나 sparse checkout)")
    finally:
        srv.shutdown()
        BASE = saved_base
        for k, v in saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        shutil.rmtree(T, ignore_errors=True)
    print("selftest claude %d/%d%s" % (ok[0], ok[0] + bad[0], " (PyMuPDF 없음 — 표지 · 제목 검사 시험은 rc 2 하나로)" if nopdf else ""))
    return 0 if bad[0] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
