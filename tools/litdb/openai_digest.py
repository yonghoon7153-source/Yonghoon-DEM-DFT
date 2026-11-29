#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""openai_digest.py — 우주배터리 자료 한 편을 OpenAI Responses API 로 litdb-curator digest 로 만든다 (2026-11-29).

왜: Codex CLI (ChatGPT 로그인) 는 사용 한도에 걸렸고 API 크레딧은 그대로다. Codex 는 저장소를 스스로 읽고
  도구를 돌리지만 API 는 한 번의 호출이다. 그래서 실행기 (run_space_codex.sh · ENGINE=openai) 가 표지 검사 ·
  그림 자르기를 하고, 이 도우미가 지시문 (큐레이터 절차 + 기획 정의 + 등록부 행 + 크롭 목록) 과 첨부
  (본문 PDF · 크롭 그림) 를 묶어 보낸 뒤, 답을 검사해서 통과한 것만 digest 로 쓴다.

사용
  python3 openai_digest.py models [거름말]        # 이 키로 쓸 수 있는 모델 id (돈 안 듦)
  python3 openai_digest.py run --root R --runs R/_api_runs --slug S --space "scenario=… · hyp=… · claim=…" \
      --title T --venue V --pdf P [--pdf P2 …] --figures-dir R/litdb/figures/S [--dry] [--fresh]
  python3 openai_digest.py cancel --runs R/_api_runs --slug S   # 서버에서 도는 응답 취소
  python3 openai_digest.py --selftest                           # 가짜 로컬 서버로 양성 + 음성

키: OPENAI_API_KEY 환경 변수에서만 읽는다. 화면 · 파일 어디에도 쓰지 않는다 (서버 오류문에 섞여 와도 가린다).

중단 · 재개 (돈을 두 번 내지 않게)
  · 생성 직후 응답 id 를 <runs>/openai_<slug>.state.json 에 쓴다. 다시 돌리면 새로 보내지 않고 그 응답을
    이어서 기다리거나, 이미 끝났으면 저장된 답을 다시 검사한다. 새로 (다시 청구) 돌리려면 --fresh.
  · 생성 요청이 답 없이 끊기면 서버에 응답이 생겼는지 모른다 — 자동으로 다시 보내지 않는다 (rc 4).

종료 코드
  0 digest 씀 · 2 입력 · 참고 파일 문제 (돈 안 듦) · 3 키 없음 · 4 HTTP · 네트워크 (생성 거절은 돈 안 듦)
  5 응답이 completed 가 아님 (failed · incomplete · cancelled) 또는 시간 상한 (state 남음 → 다시 돌리면 이어서)
  6 답이 형식 검사에 떨어짐 (<runs>/openai_<slug>.rejected.md · digest 안 씀) · 7 사용자가 끊음 (응답은 서버에서 계속)
  8 이미 끝난 응답이 있는데 completed 가 아님 (새로 돌리려면 --fresh) · 9 digest 는 썼지만 토큰을 못 읽음 (브레이크 못 믿음)

⛔ 이 도구가 못 하는 것
  · 가격을 모른다 — 토큰만 센다 (달러 어림은 실행기의 PRICE_* · 정본은 OpenAI 대시보드).
  · digest 내용 (수치 · 판정) 이 맞는지 모른다 — 형식 (머리 주석 · space 주석 · 우주 절 네 소절 · 작성 줄 ·
    끝 보고) 만 본다. 판정 어휘는 경고만 한다. 원문 대조는 메인 세션이 한다.
  · 첨부한 크롭을 모델이 정말 들여다봤는지는 출력으로만 안다 — figures.json 의 viewed 는 '첨부됨' 이다 (viewed_how 에 적는다).
  · PDF 가 크면 (쪽 · 크기 상한) 그 PDF 는 글 층만 보낸다 — 그때 쪽 그림 (그림 속 글자) 은 크롭으로만 본다.
    스캔 PDF (글 층 없음) 는 글 모드에서 비고, 경고만 한다.
  · 크롭 축소에 PyMuPDF 를 쓴다 — 없으면 원본 바이트를 보낸다 (크기 상한에 더 빨리 걸린다).
"""
import argparse
import base64
import contextlib
import csv
import hashlib
import http.client
import io
import json
import os
import re
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from datetime import date, datetime
from pathlib import Path

BASE = "https://api.openai.com/v1"
TERMINAL = ("completed", "failed", "incomplete", "cancelled")
MIN_CHARS = 4000            # 진짜 digest 의 하한 (miyazawa 예시 ≈ 40 KB)
BACKOFF = 5.0               # 생성 재시도 첫 대기 (초) — selftest 가 줄인다
EXAMPLE = "litdb/papers/miyazawa2025_iss_assb_demo.md"
REFS = {
    "spec": ".claude/agents/litdb-curator.md",
    "template": "litdb/papers/_TEMPLATE.md",
    "baseline": "litdb/our_dft_baseline.md",
    "charter": "kb/projects/space_battery/v3_1_final/knowledge/00_RESEARCH_CHARTER.md",
    "mission": "kb/projects/space_battery/v3_1_final/knowledge/02_MISSION_SYSTEM_MODEL.md",
    "gates": "kb/projects/space_battery/v3_1_final/knowledge/03_DOE_AND_COMPUTE_GATES.md",
    "register": "kb/projects/space_battery/v3_1_final/knowledge/05_CLAIM_REGISTER.csv",
}
# (참고 파일, 머리줄 정규식, 붙일 이름) — 절을 못 찾으면 멈춘다 (지시문이 정의 없이 나가지 않게)
PLAN_SECTIONS = (
    ("charter", r"^## 2\. ", "00_RESEARCH_CHARTER.md §2 원칙"),
    ("charter", r"^## 3\. ", "00_RESEARCH_CHARTER.md §3 가설 H1–H6"),
    ("mission", r"^## 1\. ", "02_MISSION_SYSTEM_MODEL.md §1 시나리오 A–E"),
    ("gates", r"^## 3\. ", "03_DOE_AND_COMPUTE_GATES.md §3 계산 게이트 K0–K5"),
)
VERDICT = re.compile(r"^(지지|부분 지지|반박|원문에 없음)( \(.+\))?$")
_SK = re.compile(r"sk-[A-Za-z0-9_\-\*\.]{4,}")


class Fail(Exception):
    def __init__(self, rc, msg):
        super().__init__(msg)
        self.rc, self.msg = rc, msg


class ApiError(Exception):
    def __init__(self, status, msg, code=""):
        super().__init__(msg)
        self.status, self.msg, self.code = status, msg, code


def scrub(s, key=None):
    """오류문 · 기록에서 키를 가린다 (서버가 'Incorrect API key provided: sk-…' 로 되돌려 줄 때)."""
    s = str(s)
    if key:
        s = s.replace(key, "<키 가림>")
    return _SK.sub("sk-<가림>", s)


def log(*a):
    print(*a, flush=True)


# ── HTTP ─────────────────────────────────────────────────────────────────────
def call(base, key, method, path, body=None, timeout=120.0):
    url = base.rstrip("/") + path
    hdr = {"Authorization": "Bearer " + key, "Accept": "application/json"}
    data = None
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        hdr["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=hdr)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        try:
            raw = e.read() or b""
        except Exception:
            raw = b""
        txt, code = raw.decode("utf-8", "replace"), ""
        try:
            err = (json.loads(txt) or {}).get("error") or {}
            code = str(err.get("code") or err.get("type") or "")
            txt = "%s: %s" % (code or "error", err.get("message") or txt)
        except (ValueError, AttributeError):
            pass
        raise ApiError(e.code, scrub(txt[:1000], key), code) from None
    except (urllib.error.URLError, OSError, http.client.HTTPException) as e:   # TimeoutError 도 OSError 다 · 끊긴 답은 HTTPException
        raise ApiError(0, scrub("%s: %s" % (type(e).__name__, e), key)) from None
    try:
        return json.loads(raw.decode("utf-8")) if raw else {}
    except ValueError:
        raise ApiError(-1, "JSON 이 아닌 답: " + scrub(raw[:300].decode("utf-8", "replace"), key)) from None


def create(base, key, body, timeout):
    for k in range(4):
        try:
            return call(base, key, "POST", "/responses", body, timeout)
        except ApiError as e:
            retry = e.status in (429, 500, 502, 503, 504) and "insufficient_quota" not in (e.code + " " + e.msg)
            if retry and k < 3:
                w = BACKOFF * (2 ** k)
                log("   생성 요청 HTTP %s — %.0f 초 뒤 다시 (%d/3) · %s" % (e.status, w, k + 1, e.msg[:160]))
                time.sleep(w)
                continue
            if e.status == 0:
                raise Fail(4, "생성 요청이 답 없이 끊겼다 — 서버에 응답이 생겼는지 모른다. 다시 보내지 않는다 (중복 청구 방지). "
                              "OpenAI 대시보드 Logs 에서 확인한 뒤 다시 돌린다 · " + e.msg)
            raise Fail(4, "생성 요청 거절 (HTTP %s · 청구 없음) — %s" % (e.status, e.msg))
    raise Fail(4, "생성 요청 재시도 소진")


def poll(base, key, rid, every, timeout):
    t0, shown, errs = time.time(), 0.0, 0
    while True:
        try:
            r = call(base, key, "GET", "/responses/" + rid, None, 120)
            errs = 0
        except ApiError as e:
            if e.status in (0, -1, 429, 500, 502, 503, 504) and errs < 8:
                errs += 1
                time.sleep(min(60.0, every * errs))
                continue
            raise Fail(4, "응답 조회 실패 (HTTP %s) — %s · 응답 id 는 state 파일에 있다 (다시 돌리면 이어서 기다린다)"
                       % (e.status, e.msg))
        st = r.get("status")
        if st in TERMINAL:
            return r
        el = time.time() - t0
        if el >= timeout:
            raise Fail(5, "시간 상한 %.0f 분 — 응답은 서버에서 아직 '%s'. 다시 돌리면 같은 응답을 이어서 기다린다 "
                          "(새 청구 없음) · 취소는 cancel" % (timeout / 60.0, st))
        if el - shown >= 120:
            log("   … %s · %.0f 분" % (st, el / 60.0))
            shown = el
        time.sleep(every)


def output_text(resp):
    out, refusal = [], []
    for it in resp.get("output") or []:
        if not isinstance(it, dict) or it.get("type") != "message":
            continue
        for c in it.get("content") or []:
            if not isinstance(c, dict):
                continue
            if c.get("type") == "output_text":
                out.append(c.get("text") or "")
            elif c.get("type") == "refusal":
                refusal.append(c.get("refusal") or "")
    return "".join(out), "".join(refusal)


def usage(resp):
    """→ (입력, 캐시, 출력, 그중 추론) · usage 가 없으면 None (0 으로 둔갑시키지 않는다)."""
    u = resp.get("usage")
    if not isinstance(u, dict) or "input_tokens" not in u or "output_tokens" not in u:
        return None
    try:
        return (int(u["input_tokens"]), int((u.get("input_tokens_details") or {}).get("cached_tokens") or 0),
                int(u["output_tokens"]), int((u.get("output_tokens_details") or {}).get("reasoning_tokens") or 0))
    except (TypeError, ValueError):
        return None


# ── 참고 자료 · 지시문 ────────────────────────────────────────────────────────
def section(md, head_re):
    """head_re 에 맞는 머리줄부터 같은 수준 이상의 다음 머리줄 전까지 · 없으면 None."""
    lines = md.splitlines()
    for i, ln in enumerate(lines):
        if re.match(head_re, ln):
            lvl = len(ln) - len(ln.lstrip("#"))
            out = [ln]
            for ln2 in lines[i + 1:]:
                m = re.match(r"^(#+)\s", ln2)
                if m and len(m.group(1)) <= lvl:
                    break
                out.append(ln2)
            return "\n".join(out).strip()
    return None


def _read(refs, rel):
    p = Path(refs) / rel
    try:
        return p.read_text(encoding="utf-8")
    except OSError as e:
        raise Fail(2, "참고 파일을 못 읽었다: %s (%s)" % (rel, e))


def example_excerpt(md):
    """형식 예시: 머리 (첫 ## 전까지) · 절 목차 · 우주 임무 관점 절. space · 작성 줄은 자리표시로 바꾼다."""
    lines = md.splitlines()
    head = []
    for ln in lines:
        if ln.startswith("## "):
            break
        head.append(ln)
    sub = lambda s: re.sub(r"(?m)^> 작성:.*$", "> 작성: ([F] 의 작성 줄 그대로)",
                           re.sub(r"(?m)^<!--\s*space:.*?-->\s*$", "<!-- space: ([F] 의 space 주석 줄 그대로) -->", s))
    skel = "\n".join(ln for ln in lines if ln.startswith("## ") or ln.startswith("### "))
    sp = section(md, r"^## 우주 임무 관점")
    if sp is None:
        raise Fail(2, "형식 예시 digest 에 '## 우주 임무 관점' 절이 없다")
    return "%s\n\n(절 목차)\n%s\n\n(우주 임무 관점 절 전문)\n%s" % (sub("\n".join(head).strip()), skel, sub(sp))


def register_rows(refs, claims):
    txt = _read(refs, REFS["register"])
    rows = list(csv.reader(io.StringIO(txt)))
    if not rows or rows[0][:1] != ["claim_id"]:
        raise Fail(2, "등록부 CSV 머리가 claim_id 로 시작하지 않는다")
    got = {r[0]: r for r in rows[1:] if r}
    miss = [c for c in claims if c not in got]
    if miss:
        raise Fail(2, "등록부에 없는 V 번호: %s" % ", ".join(miss))
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(rows[0])
    for c in claims:
        w.writerow(got[c])
    return buf.getvalue().strip()


def space_fields(space):
    f = {}
    for part in re.split(r"\s*·\s*", space.strip()):
        if "=" in part:
            k, v = part.split("=", 1)
            f[k.strip()] = [x.strip() for x in v.split(",") if x.strip()]
    for k in ("scenario", "hyp", "claim"):
        if k not in f:
            raise Fail(2, "--space 에 %s= 가 없다 (읽기 목록 주석 꼴: scenario=… · hyp=… · claim=…)" % k)
    bad = [c for c in f["claim"] if not re.match(r"^V\d{2}$", c)]
    if bad:
        raise Fail(2, "claim 값이 V## 꼴이 아니다: %s" % bad)
    return f


def instructions(refs, example):
    spec = _read(refs, REFS["spec"])
    spec = re.sub(r"\A---\n.*?\n---\n", "", spec, flags=re.S).strip()      # 머리말 (도구 · 모델) 뺌
    plan = []
    for name, rx, label in PLAN_SECTIONS:
        s = section(_read(refs, REFS[name]), rx)
        if s is None:
            raise Fail(2, "기획 문서 절을 못 찾았다: %s (%s)" % (label, REFS[name]))
        plan.append("### %s\n%s" % (label, s))
    return "\n\n".join([
        RULES,
        "[A] litdb-curator 절차서 (.claude/agents/litdb-curator.md · 머리말 뺌)\n\n" + spec,
        "[B] digest 틀 (litdb/papers/_TEMPLATE.md)\n\n" + _read(refs, REFS["template"]).strip(),
        "[C] 형식 예시 — 메인 세션이 원문 대조를 끝낸 우주 digest (%s) 의 머리 · 절 목차 · 우주 임무 관점 절.\n"
        "형식 · 깊이만 따른다 — 내용 · 수치 · 판정은 옮기지 않는다.\n\n%s" % (example, example_excerpt(_read(refs, example))),
        "[D] 우리 DFT 기준선 (litdb/our_dft_baseline.md) — [A] 4 (§7 대조) 에 쓴다. 우리 값은 계 간 상대 비교로만 언급한다.\n\n"
        + _read(refs, REFS["baseline"]).strip(),
        "[E] 우주배터리 기획 정의 (kb/projects/space_battery/v3_1_final/knowledge/ · 원문 그대로 · 고치지 않는다)\n\n"
        + "\n\n".join(plan),
    ])


RULES = """[0] 이번 실행의 규칙 — 이 절이 [A] 절차서보다 앞선다
1. 너는 OpenAI API 한 번의 호출로 돈다. 파일을 읽고 쓰거나 명령 · 도구를 돌릴 수 없고, 인터넷도 못 본다.
   보이는 것은 이 요청에 붙은 것뿐이다: [A]–[E] 참고 자료 · [F] 이번 자료 안내 · 본문 PDF (input_file — 쪽마다 글 + 쪽 그림,
   또는 '글 층' 텍스트) · 크롭 그림 (input_image · 각 그림 앞에 [크롭 …] 표지).
   [A] 가 가리키는 다른 파일 (zuo2022 깊이 기준 · INDEX · talks · properties 등) 은 못 본다 — 깊이 기준은 [C] 예시로 갈음한다.
2. 답 = digest 마크다운 한 편이다 (그대로 litdb/papers/<slug>.md 로 저장된다). 앞뒤 설명 · 인사 금지 · 코드 울타리 (```) 로 감싸지 않는다.
3. [A] 3a (그림 자르기) 는 실행기가 이미 했다 ([F] 크롭 목록). 첨부된 크롭 = 직접 본 그림이다. 첨부 안 된 크롭은 '안 봄' (캡션만 앎) —
   다만 본문 PDF 를 input_file 로 받았으면 쪽 그림으로는 보였을 수 있으니, 그렇게 읽은 값은 '쪽 그림으로 봄 (크롭 아님)' 으로 구분한다.
   그림에서만 읽은 값은 figure-read ≈ 로 쓴다. 표 (tab_*) 는 PDF 글로 읽는다.
4. [A] 5 · 6 · 7 (INDEX · comparison · properties · talk · 사용자 설명 · git) 은 하지 않는다 — 메인 세션이 한다. 대신 digest 맨 끝에
   HTML 주석 한 덩어리를 둔다: <!-- 끝 보고 · slug · 크롭 N 장 (본 것 a / 안 본 것 b) · V 번호별 판정 · 못 한 것 · INDEX 행 제안 한 줄 ·
   comparison_vs_ours 에 넣을 점 (없으면 '없음') -->
5. digest 맨 위 = litdb-curator 표준 HTML 주석 한 덩어리 ([C] 처럼): 'digest <날짜> · OpenAI API (litdb-curator 절차)' · 크롭 장수 (그림 · 표) ·
   첨부로 본 그림 목록 · 안 본 그림 목록 (그 값을 어디서 읽었나) · 손 크롭 없음.
6. 머리 메타 줄 (> slug `…` · DOI · type · PDF `…` · [우주]) 바로 아래 순서: [F] 의 space 주석 줄 (한 글자도 바꾸지 않는다) → > elements: →
   > methods: → [F] 의 작성 줄 (그대로). [우주] 표지는 머리 메타 줄 안에 넣는다 ([C] 처럼).
   space 주석 값이 원문과 안 맞는다고 보면 주석은 그대로 두고 이견을 '## 우주 임무 관점' (a) 에 적는다.
7. '## 우주 임무 관점' 은 네 소절이다: ### (a) 시나리오 · 가설 · 게이트 / ### (b) 기획 주장 등록부 해당 행 / ### (c) 원문 대조 판정 /
   ### (d) 온도 구분 · 우리 계산과의 연결. (c) 는 표 | V | 기획 주장 | 판정 | 근거 (쪽 · 그림 · 표) |.
   판정 칸 = 지지 · 부분 지지 · 반박 · 원문에 없음 중 하나 (+ 괄호 단서 하나까지) — 굵게 쓰지 않고 다른 말을 넣지 않는다.
   [F] 에 V 번호가 없으면 (b) 는 '해당 행 없음 (V 번호 미배정)' · (c) 표는 '| — | (V 없음) | — | — |' 한 행 뒤에
   이 자료가 기획의 어느 가설 · 시나리오를 떠받치는지 서술한다.
8. 원문을 직접 본 것만 판정한다. 기획 요약 ([F] 의 등록부 행) 을 옮겨 적지 않는다. 숫자는 원문에 있는 것만 — 없으면 n/a. 확인 못 한 것은 '미확인'.
9. 문헌 수치는 소환값이다 — 우리 db 값 ([D]) 과 섞지 않는다. 기획 수치 ([E] · [F]) 는 '기획 수치' 로 밝힌다. 셀 온도와 외부 환경 온도를 섞지 않는다.
10. 한국어로 쓴다 (용어 · 수치 · 그림 번호 · 고유명사는 원문 표기). 그림은 'Fig. 3' · 'Table S1' 꼴로 적는다 (웹앱 자동 링크)."""


# ── 첨부 ─────────────────────────────────────────────────────────────────────
def _fitz():
    try:                          # 새 판은 pymupdf 이름 · 옛 판은 fitz (fitz 이름은 경고를 찍는다)
        import pymupdf
        return pymupdf
    except Exception:
        pass
    try:
        import fitz
        return fitz
    except Exception:
        return None


def pdf_info(path):
    """→ (쪽 수 또는 None, 바이트). 열 수 없는 PDF 는 멈춘다."""
    nb = os.path.getsize(path)
    fz = _fitz()
    if fz is None:
        return None, nb
    try:
        d = fz.open(path)
    except Exception as e:
        raise Fail(2, "PDF 를 열 수 없다: %s (%s)" % (path, e))
    try:
        return d.page_count, nb
    finally:
        d.close()


def pdf_text(path, budget):
    fz = _fitz()
    d = fz.open(path)
    try:
        n, out, used, cut, chars = d.page_count, [], 0, None, 0
        for i in range(n):
            t = d[i].get_text().strip()
            block = "===== %s · p%d/%d =====\n%s\n" % (os.path.basename(path), i + 1, n, t)
            if used + len(block) > budget:
                cut = i + 1
                break
            out.append(block)
            used += len(block)
            chars += len(t)
        if cut:
            out.append("===== (p%d–%d 는 글자 상한 때문에 안 보냄 — 이 쪽들은 못 읽었다) =====\n" % (cut, n))
        return "".join(out), n, cut, chars
    finally:
        d.close()


def shown_path(p, root):
    ap, ar = os.path.abspath(p), os.path.abspath(root)
    return os.path.relpath(ap, ar) if ap.startswith(ar + os.sep) else os.path.basename(ap) + " (실행기 밖 경로)"


def pdf_parts(pdfs, mode, pages_max, mb_max, text_max, root):
    parts, notes, pages_used, bytes_used, left = [], [], 0, 0, text_max
    for p in pdfs:
        pages, nb = pdf_info(p)
        sp = shown_path(p, root)
        if mode == "file":
            as_file = True
        elif mode == "text":
            as_file = False
        else:
            as_file = bytes_used + nb <= mb_max * 1e6 and (pages is None or pages_used + pages <= pages_max)
        if as_file:
            data = base64.b64encode(Path(p).read_bytes()).decode("ascii")
            parts.append({"type": "input_file", "filename": os.path.basename(p),
                          "file_data": "data:application/pdf;base64," + data})
            pages_used += pages or 0
            bytes_used += nb
            notes.append("%s — input_file (쪽 글 + 쪽 그림 · %s 쪽 · %.1f MB%s)"
                         % (sp, pages if pages is not None else "?", nb / 1e6,
                            " · 쪽 수 모름 (PyMuPDF 없음)" if pages is None else ""))
        else:
            if _fitz() is None:
                raise Fail(2, "글 모드는 PyMuPDF 가 있어야 한다 (%s)" % sp)
            txt, n, cut, chars = pdf_text(p, max(0, left))
            left -= len(txt)
            parts.append({"type": "input_text", "text": "[본문 글 층 · %s · 쪽 표시]\n%s" % (sp, txt)})
            why = "PDF_MODE=text" if mode == "text" else ("쪽 %s · %.1f MB 가 상한 (누적 %d 쪽 · %d MB) 을 넘어서"
                                                          % (pages, nb / 1e6, pages_max, mb_max))
            notes.append("%s — 글 층만 (%s · %d 쪽%s%s) · 쪽 그림은 못 봄 → 그림은 크롭으로만"
                         % (sp, why, n, " · p%d 부터 안 보냄" % cut if cut else "",
                            " · ⚠ 글 층이 거의 없다 (스캔본?)" if chars < 200 else ""))
    return parts, notes


def png_bytes(path, maxpx):
    raw = Path(path).read_bytes()
    fz = _fitz()
    if not maxpx or fz is None:
        return raw
    try:
        pix = fz.Pixmap(str(path))
        w, h = pix.width, pix.height
        if max(w, h) <= maxpx:
            return raw
        if pix.alpha:
            pix = fz.Pixmap(pix, 0)
        s = maxpx / float(max(w, h))
        return fz.Pixmap(pix, max(1, int(w * s)), max(1, int(h * s)), None).tobytes("png")
    except Exception:
        return raw


def crops(figdir, img_max, img_mb, maxpx, with_tables):
    """→ (첨부 [(행, png)], 안 첨부 [(행, 이유)], missing_labels). figures.json 이 없으면 크롭 0."""
    fj = Path(figdir) / "figures.json"
    if not fj.is_file():
        return [], [], []
    try:
        meta = json.loads(fj.read_text(encoding="utf-8"))
    except ValueError as e:
        raise Fail(2, "figures.json 을 못 읽었다: %s" % e)

    def order(f):
        lab = str(f.get("label") or "")
        m = re.match(r"S?(\d+)", lab, re.I)
        return (0 if f.get("kind") == "figure" else 1, 1 if lab.upper().startswith("S") else 0,
                int(m.group(1)) if m else 9999, lab, str(f.get("file") or ""))
    att, skip, used = [], [], 0
    for f in sorted(meta.get("figures") or [], key=order):
        fn = str(f.get("file") or "")
        p = Path(figdir) / fn
        if not fn or not p.is_file():
            skip.append((f, "파일 없음"))
        elif f.get("kind") != "figure" and not with_tables:
            skip.append((f, "표 — PDF 글로 읽는다"))
        elif len(att) >= img_max:
            skip.append((f, "장수 상한 %d" % img_max))
        else:
            data = png_bytes(p, maxpx)
            if used + len(data) > img_mb * 1e6:
                skip.append((f, "크기 상한 %d MB" % img_mb))
            else:
                att.append((f, data))
                used += len(data)
    return att, skip, meta.get("missing_labels") or []


def _crop_line(f, extra=""):
    kind = "그림" if f.get("kind") == "figure" else "표"
    cap = re.sub(r"\s+", " ", str(f.get("caption") or "")).strip()
    return "   · %s — %s %s · p%s%s — %s" % (f.get("file"), kind, f.get("label"), f.get("page"), extra,
                                            (cap[:300] + "…") if len(cap) > 300 else (cap or "(캡션 없음)"))


def build(a, key_needed=True):
    """→ (body, 사람이 읽는 지시문, 첨부 크롭 파일 목록, 요약 줄들)."""
    refs = a.refs or a.root
    sf = space_fields(a.space)
    instr = instructions(refs, a.example)
    reg = register_rows(refs, sf["claim"]) if sf["claim"] else None
    for p in a.pdf:
        if not Path(p).is_file():
            raise Fail(2, "본문 PDF 가 없다: %s" % p)
    pparts, pnotes = pdf_parts(a.pdf, a.pdf_mode, a.pages_max, a.pdf_mb, a.text_max, a.root)
    att, skip, missing = crops(a.figures_dir, a.img_max, a.img_mb, a.img_maxpx, a.with_tables) if a.figures_dir else ([], [], [])
    today = date.today().isoformat()
    F = ["[F] 이번 자료",
         "- slug: %s → litdb/papers/%s.md" % (a.slug, a.slug),
         "- 서지 (우주배터리 읽기 목록 기준 · 원문으로 확인): %s — %s" % (a.title, a.venue or "(목록에 서지 없음)"),
         "- space 주석 줄 (그대로 쓴다): <!-- space: %s -->" % a.space,
         "- 작성 줄 (그대로 쓴다): > 작성: OpenAI API (모델 %s · 추론 %s) · %s · 메인 세션 대조 전" % (a.model, a.effort, today),
         "- 본문 · 보낸 방식:"] + ["  · " + n for n in pnotes]
    if a.note:
        F.append("- " + a.note)
    if reg:
        F += ["- 기획 주장 등록부 05_CLAIM_REGISTER.csv 해당 행 (%s) — 기획이 이 자료로 주장한 것 (판정은 원문으로):" % ", ".join(sf["claim"]),
              "```csv", reg, "```"]
    else:
        F.append("- V 번호 없음 — [0] 7 대로 (b) '해당 행 없음 (V 번호 미배정)'")
    F.append("- 크롭 (실행기가 tools/litdb/extract_figures.py 로 자름 · %d 장 · 첨부 %d 장):" % (len(att) + len(skip), len(att)))
    F.append("  첨부 (본 것 · 아래에 같은 순서로 붙는다):" if att else "  첨부 없음")
    F += [_crop_line(f) for f, _ in att]
    if skip:
        F.append("  첨부 안 함 (안 본 것 · 이유):")
        F += [_crop_line(f, " · " + why) for f, why in skip]
    if missing:
        F.append("  추출기 경고 (번호 공백 · 놓친 캡션 후보 — 크롭이 없다): %s" % json.dumps(missing, ensure_ascii=False)[:600])
    F.append("- 아래에 본문 (PDF 또는 글 층) → 크롭 그림 순서로 붙는다.")
    ftxt = "\n".join(F)
    parts = [{"type": "input_text", "text": ftxt}] + pparts
    for f, data in att:
        parts.append({"type": "input_text", "text": "[크롭 %s · %s %s · p%s · %s]" % (
            f.get("file"), "그림" if f.get("kind") == "figure" else "표", f.get("label"), f.get("page"), f.get("src") or "")})
        parts.append({"type": "input_image", "detail": "high",
                      "image_url": "data:image/png;base64," + base64.b64encode(data).decode("ascii")})
    body = {"model": a.model, "instructions": instr, "input": [{"role": "user", "content": parts}],
            "reasoning": {"effort": a.effort}, "max_output_tokens": a.max_output,
            "background": True, "store": True, "metadata": {"tool": "litdb-space-digest", "slug": a.slug[:64]}}
    if a.verbosity:
        body["text"] = {"verbosity": a.verbosity}
    nimg = sum(len(p.get("image_url", "")) for p in parts if p["type"] == "input_image")
    nfile = sum(len(p.get("file_data", "")) for p in parts if p["type"] == "input_file")
    summ = ["   지시문 %d 자 · [F] %d 자 · PDF %d 개 (input_file %.1f MB · 글 층 %d 개) · 크롭 첨부 %d / %d 장 (%.1f MB) · 요청 ≈ %.1f MB"
            % (len(instr), len(ftxt), len(a.pdf), nfile * 0.75 / 1e6, sum(1 for p in pparts if p["type"] == "input_text"),
               len(att), len(att) + len(skip), nimg * 0.75 / 1e6, (len(instr) + len(ftxt) + nimg + nfile) / 1e6)]
    summ += ["   · " + n for n in pnotes]
    human = instr + "\n\n" + ftxt
    return body, human, [str(f.get("file")) for f, _ in att], summ


def elide(body):
    """기록용 사본 — base64 를 길이 표시로 바꾼다."""
    b = json.loads(json.dumps(body))
    for msg in b.get("input") or []:
        for p in msg.get("content") or []:
            for k in ("file_data", "image_url"):
                if isinstance(p.get(k), str) and ";base64," in p[k]:
                    p[k] = p[k].split(";base64,")[0] + ";base64,<%d 자 생략>" % len(p[k])
    return b


# ── 답 검사 · 쓰기 ───────────────────────────────────────────────────────────
def clean(t):
    s = t.strip()
    m = re.match(r"^```[A-Za-z]*[ \t]*\n(.*)\n```$", s, re.S)
    if m:
        s = m.group(1).strip()
    return s + "\n"


def validate(text, slug, space):
    errs, warns = [], []
    lines = [ln.strip() for ln in text.splitlines()]
    if len(text) < MIN_CHARS:
        errs.append("너무 짧다 (%d 자 < %d)" % (len(text), MIN_CHARS))
    if not text.lstrip().startswith("<!--"):
        errs.append("맨 위에 litdb-curator 표준 HTML 주석이 없다")
    want = "<!-- space: %s -->" % space
    got = [ln for ln in lines if re.match(r"^<!--\s*space:", ln)]
    if len(got) != 1 or got[0] != want:
        errs.append("space 주석이 목록 값과 다르다 (원함 %s · 받음 %s)" % (want, got[:2] or "없음"))
    if "[우주]" not in text[:6000]:
        errs.append("머리 6000 자 안에 [우주] 표지가 없다")
    if slug not in text[:6000]:
        errs.append("머리 6000 자 안에 slug 가 없다")
    if not re.search(r"(?m)^> 작성: OpenAI API", text):
        errs.append("작성 줄 (> 작성: OpenAI API …) 이 없다")
    sp = section(text, r"^## 우주 임무 관점")
    if sp is None:
        errs.append("'## 우주 임무 관점' 절이 없다")
    else:
        for s in ("a", "b", "c", "d"):
            if not re.search(r"(?m)^###\s*\(%s\)" % s, sp):
                errs.append("우주 임무 관점에 ### (%s) 소절이 없다" % s)
        cs = section(sp, r"^###\s*\(c\)") or ""
        for ln in cs.splitlines():
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if ln.lstrip().startswith("|") and len(cells) >= 4 and re.match(r"^V\d{2}$", cells[0]) and not VERDICT.match(cells[2]):
                warns.append("(c) 판정 어휘 밖: %s → '%s'" % (cells[0], cells[2]))
    if not re.search(r"<!--\s*끝 보고", text):
        errs.append("끝 보고 주석 (<!-- 끝 보고 …) 이 없다")
    return errs, warns


def write_atomic(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix="." + path.name + ".", dir=str(path.parent))
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.chmod(tmp, 0o644)                     # mkstemp 은 600 이다 — 저장소 파일은 보통 권한으로
    os.replace(tmp, path)


def mark_viewed(figdir, files, how):
    fj = Path(figdir) / "figures.json"
    if not files or not fj.is_file():
        return 0
    meta = json.loads(fj.read_text(encoding="utf-8"))
    n = 0
    for f in meta.get("figures") or []:
        if f.get("file") in files:
            f["viewed"], f["viewed_how"] = True, how
            n += 1
    write_atomic(fj, json.dumps(meta, ensure_ascii=False, indent=1))
    return n


def finish(a, resp, st, new):
    """끝난 응답 → USAGE 줄 · 검사 · digest. 반환 rc."""
    runs = Path(a.runs)
    write_atomic(runs / ("openai_%s.response.json" % a.slug), json.dumps(resp, ensure_ascii=False, indent=1))
    u = usage(resp)
    rid = st["id"]
    if u is None:
        log("USAGE_UNKNOWN\t%s\t%s" % (resp.get("status"), rid))
    else:
        log("USAGE\t%d\t%d\t%d\t%d\t%s\t%s\t%s" % (u + (resp.get("status"), rid, "new" if new else "resumed")))
    status = resp.get("status")
    text, refusal = output_text(resp)
    if status != "completed":
        if text.strip():
            write_atomic(runs / ("openai_%s.partial.md" % a.slug), text)
        why = (resp.get("incomplete_details") or {}).get("reason") or (resp.get("error") or {}).get("message") or ""
        log("■ 응답이 completed 가 아니다: %s%s%s" % (status, " · " + scrub(why) if why else "",
                                                     " · 부분 답 → openai_%s.partial.md" % a.slug if text.strip() else ""))
        if status == "incomplete" and "max_output" in str(why):
            log("   출력 상한 (MAXOUT=%d) 에 닿았다 — 올려서 --fresh 로 다시 (다시 청구)" % a.max_output)
        return 5
    text = clean(text)
    errs, warns = validate(text, a.slug, a.space)
    if refusal.strip() and not errs:
        errs.append("거절 문구가 섞였다: " + refusal[:200])
    for w in warns:
        log("   ⚠ " + w)
    if errs:
        write_atomic(runs / ("openai_%s.rejected.md" % a.slug), text + ("\n<!-- 거절: %s -->\n" % refusal if refusal else ""))
        log("■ 형식 검사 실패 (digest 안 씀 · 저장된 답 openai_%s.rejected.md) —" % a.slug)
        for e in errs:
            log("   ✗ " + e)
        log("   검사기를 고친 뒤 다시 돌리면 같은 답을 다시 검사한다 (새 청구 없음) · 새로 돌리려면 --fresh")
        return 6
    out = Path(a.root) / "litdb" / "papers" / ("%s.md" % a.slug)
    if out.exists():
        log("■ digest 가 그사이 생겼다 — 덮어쓰지 않는다 · 답은 openai_%s.rejected.md" % a.slug)
        write_atomic(runs / ("openai_%s.rejected.md" % a.slug), text)
        return 6
    write_atomic(out, text)
    nv = mark_viewed(a.figures_dir, st.get("attached") or [],
                     "%s OpenAI API: input_image 첨부 (detail high · 긴 변 ≤ %d px) — 모델이 본 것은 digest 로만 확인"
                     % (date.today().isoformat(), a.img_maxpx)) if a.figures_dir else 0
    log("   ✓ digest %s (%d 자 · %d 줄) · figures.json viewed %d 장" % (shown_path(out, a.root), len(text), text.count("\n"), nv))
    return 0 if u is not None else 9


# ── 명령 ─────────────────────────────────────────────────────────────────────
def get_key():
    k = os.environ.get("OPENAI_API_KEY", "").strip()
    if not k:
        raise Fail(3, "OPENAI_API_KEY 가 없다 — read -rs 로 넣는다 (화면에 안 보인다 · 파일에 쓰지 않는다)")
    return k


def cmd_run(a):
    runs = Path(a.runs)
    runs.mkdir(parents=True, exist_ok=True)
    stp = runs / ("openai_%s.state.json" % a.slug)
    out = Path(a.root) / "litdb" / "papers" / ("%s.md" % a.slug)
    if out.exists():
        raise Fail(2, "digest 가 이미 있다 — 덮어쓰지 않는다 (%s)" % shown_path(out, a.root))
    st = None
    if stp.exists() and not a.dry:
        try:
            st = json.loads(stp.read_text(encoding="utf-8"))
        except ValueError as e:
            raise Fail(2, "state 파일을 못 읽었다: %s (%s)" % (stp, e))
        if a.fresh:
            old = stp.with_name("openai_%s.state.%s.json" % (a.slug, datetime.now().strftime("%Y%m%d-%H%M%S")))
            os.replace(stp, old)
            log("   옛 응답 기록을 옮겼다 → %s (새로 보낸다 · 다시 청구)" % old.name)
            st = None
    if st is None:
        body, human, attached, summ = build(a)
        for s in summ:
            log(s)
        write_atomic(runs / ("openai_%s.prompt.txt" % a.slug), human)
        if a.dry:
            write_atomic(runs / ("openai_%s.request.dry.json" % a.slug), json.dumps(elide(body), ensure_ascii=False, indent=1))
            log("   DRY — 보내지 않았다 · 지시문 openai_%s.prompt.txt · 요청 사본 openai_%s.request.dry.json" % (a.slug, a.slug))
            return 0
        key = get_key()
        phash = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:16]
        r = create(a.base_url, key, body, a.create_timeout)
        rid = r.get("id")
        if not rid:
            raise Fail(4, "생성 답에 id 가 없다: %s" % scrub(json.dumps(r, ensure_ascii=False)[:300], key))
        st = {"id": rid, "slug": a.slug, "model": a.model, "effort": a.effort, "max_output": a.max_output,
              "created": datetime.now().isoformat(timespec="seconds"), "prompt_sha16": phash, "attached": attached}
        write_atomic(stp, json.dumps(st, ensure_ascii=False, indent=1))
        log("   보냄 · 응답 id %s · 상태 %s · 기다림 (Ctrl-C 로 끊어도 서버에서 계속 돈다 — 다시 돌리면 이어서)" % (rid, r.get("status")))
        new = True
        resp = r if r.get("status") in TERMINAL else None
    else:
        key = get_key()
        log("   이어서 — 응답 id %s (%s · 모델 %s · 추론 %s) · 새로 보내지 않는다" % (st["id"], st.get("created"), st.get("model"), st.get("effort")))
        new = False
        resp = None
    try:
        if resp is None:
            resp = poll(a.base_url, key, st["id"], a.poll, a.timeout)
    except KeyboardInterrupt:
        log("\n■ 끊었다 — 응답 %s 은 서버에서 계속 돈다. 다시 돌리면 이어서 기다린다 · 취소: cancel --slug %s" % (st["id"], a.slug))
        return 7
    if not new and resp.get("status") != "completed":
        rc = finish(a, resp, st, new)
        log("   (이미 끝난 응답이 %s 이다 — 새로 돌리려면 --fresh · 다시 청구)" % resp.get("status"))
        return 8 if rc == 5 else rc
    return finish(a, resp, st, new)


def cmd_models(a):
    key = get_key()
    try:
        r = call(a.base_url, key, "GET", "/models", None, 60)
    except ApiError as e:
        raise Fail(4, "모델 목록 조회 실패 (HTTP %s) — %s" % (e.status, e.msg))
    ids = sorted(str(m.get("id")) for m in r.get("data") or [] if isinstance(m, dict))
    for i in ids:
        if not a.filter or a.filter.lower() in i.lower():
            log(i)
    return 0


def cmd_cancel(a):
    stp = Path(a.runs) / ("openai_%s.state.json" % a.slug)
    if not stp.exists():
        raise Fail(2, "state 파일이 없다: %s" % stp)
    st = json.loads(stp.read_text(encoding="utf-8"))
    key = get_key()
    try:
        r = call(a.base_url, key, "POST", "/responses/%s/cancel" % st["id"], {}, 60)
    except ApiError as e:
        raise Fail(4, "취소 실패 (HTTP %s) — %s" % (e.status, e.msg))
    log("   취소 요청 · %s → %s" % (st["id"], r.get("status")))
    return 0


def parser():
    ap = argparse.ArgumentParser(description="우주배터리 자료 → OpenAI Responses API → litdb-curator digest")
    ap.add_argument("--selftest", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    r = sub.add_parser("run")
    r.add_argument("--root", required=True)
    r.add_argument("--refs", default="", help="참고 파일을 읽을 곳 (기본 = --root)")
    r.add_argument("--runs", required=True)
    r.add_argument("--slug", required=True)
    r.add_argument("--space", required=True, help="읽기 목록 주석 값: scenario=… · hyp=… · claim=…")
    r.add_argument("--title", default="")
    r.add_argument("--venue", default="")
    r.add_argument("--note", default="")
    r.add_argument("--pdf", action="append", default=[], required=True)
    r.add_argument("--figures-dir", default="")
    r.add_argument("--example", default=EXAMPLE)
    r.add_argument("--model", default="gpt-6.2-astra")
    r.add_argument("--effort", default="xhigh")
    r.add_argument("--verbosity", default="")
    r.add_argument("--max-output", type=int, default=100000)
    r.add_argument("--pdf-mode", choices=("auto", "file", "text"), default="auto")
    r.add_argument("--pages-max", type=int, default=100)
    r.add_argument("--pdf-mb", type=float, default=20.0)
    r.add_argument("--text-max", type=int, default=600000)
    r.add_argument("--img-max", type=int, default=30)
    r.add_argument("--img-mb", type=float, default=16.0)
    r.add_argument("--img-maxpx", type=int, default=2048)
    r.add_argument("--with-tables", action="store_true")
    r.add_argument("--poll", type=float, default=20.0)
    r.add_argument("--timeout", type=float, default=6 * 3600.0)
    r.add_argument("--create-timeout", type=float, default=600.0)
    r.add_argument("--base-url", default=BASE)
    r.add_argument("--dry", action="store_true")
    r.add_argument("--fresh", action="store_true")
    m = sub.add_parser("models")
    m.add_argument("filter", nargs="?", default="")
    m.add_argument("--base-url", default=BASE)
    c = sub.add_parser("cancel")
    c.add_argument("--runs", required=True)
    c.add_argument("--slug", required=True)
    c.add_argument("--base-url", default=BASE)
    return ap


def main(argv=None):
    a = parser().parse_args(argv)
    if a.selftest:
        return selftest()
    try:
        if a.cmd == "run":
            return cmd_run(a)
        if a.cmd == "models":
            return cmd_models(a)
        if a.cmd == "cancel":
            return cmd_cancel(a)
        parser().print_help()
        return 2
    except Fail as e:
        log("■ " + scrub(e.msg, os.environ.get("OPENAI_API_KEY", "").strip() or None))
        return e.rc


# ── selftest (가짜 로컬 서버 · 진짜 urllib 경로) ──────────────────────────────
GOOD_KEY = "sk-test-SELFTESTKEY0123456789abcd"


def _good_digest(slug, space, extra=""):
    body = "\n".join("- 본문 줄 %d · Fig. %d 에서 읽은 값 figure-read ≈ %d" % (i, i % 5 + 1, i) for i in range(160))
    return ("<!-- digest 2026-11-29 · OpenAI API (litdb-curator 절차) · 크롭 2 장 · 첨부로 본 그림 Fig. 1 · Fig. S1 -->\n\n"
            "# Toy — Someone (*J.* **2026**)\n\n"
            "> slug `%s` · DOI `10.0/x` · type `exp` · PDF `litdb/inbox/x.pdf` · [우주]\n"
            "<!-- space: %s -->\n> elements: Li, S\n> methods: —\n"
            "> 작성: OpenAI API (모델 m · 추론 e) · 2026-11-29 · 메인 세션 대조 전\n\n## 1. 한 줄 요약\n\n%s\n\n"
            "## 우주 임무 관점\n\n### (a) 시나리오 · 가설 · 게이트\n- D · H6\n\n### (b) 기획 주장 등록부 해당 행\n- V07\n\n"
            "### (c) 원문 대조 판정\n\n| V | 기획 주장 | 판정 | 근거 |\n|---|---|---|---|\n| V07 | x | 부분 지지 (단서) | p3 |\n%s\n"
            "### (d) 온도 구분 · 우리 계산과의 연결\n- 셀 온도 ≠ 환경 온도\n\n## 13. 인용 가능 문장\n- x\n\n"
            "<!-- 끝 보고 · slug %s · 크롭 2 장 (본 것 2 / 안 본 것 0) · V07 부분 지지 · 못 한 것 없음 -->\n"
            % (slug, space, body, extra, slug))


def _fake_refs(root):
    w = lambda rel, s: (Path(root) / rel).parent.mkdir(parents=True, exist_ok=True) or (Path(root) / rel).write_text(s, encoding="utf-8")
    w(REFS["spec"], "---\nname: litdb-curator\ntools: Read\n---\n\nYou are the curator. SPEC-BODY-MARK\n")
    w(REFS["template"], "# Title\n## 1. 한 줄 요약\n")
    w(REFS["baseline"], "# baseline BASELINE-MARK\n")
    w(REFS["charter"], "# C\n## 1. a\nx\n## 2. 원칙\nP-MARK\n## 3. 가설\nH-MARK\n## 4. 로드맵\nROADMAP-SHOULD-NOT-APPEAR\n")
    w(REFS["mission"], "# M\n## 1. 시나리오\nS-MARK\n### 1.1 sub\nSUB-MARK\n## 2. 식\nEQ-SHOULD-NOT-APPEAR\n")
    w(REFS["gates"], "# G\n## 3. 게이트\nK-MARK\n")
    w(REFS["register"], "claim_id,topic,existing_claim\nV07,ASCEND,\"기획 주장, 쉼표\"\nV08,x,y\n")
    w(EXAMPLE, "<!-- digest -->\n\n# Ex\n\n> slug `ex` · [우주]\n<!-- space: scenario=B,C · hyp=H1 · claim=V01 -->\n> 작성: Claude\n\n"
               "## 1. 요약\nEXAMPLE-BODY-SHOULD-NOT-APPEAR\n## 우주 임무 관점\n### (a) x\nSPACE-SECTION-MARK\n## 13. 끝\n")


def selftest():
    global BACKOFF
    import http.server
    ok, bad = [0], [0]

    def chk(name, cond):
        if cond:
            ok[0] += 1
        else:
            bad[0] += 1
            print("  ✗ " + name)

    BACKOFF = 0.01
    mask = lambda k: k[:6] + "*" * 12 + k[-4:]        # 진짜 서버처럼 앞 · 뒤만 보이게 되돌려 준다
    SC = {"bodies": [], "gets": {}, "scen": {}, "posts": 0, "attempts": 0, "fail_first_post": 0}
    slug_space = {}

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code, obj):
            raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _auth(self):
            if self.headers.get("Authorization") != "Bearer " + GOOD_KEY:
                self._send(401, {"error": {"type": "invalid_request_error", "code": "invalid_api_key",
                                           "message": "Incorrect API key provided: %s." % mask(self.headers.get("Authorization", "")[7:])}})
                return False
            return True

        def do_POST(self):
            if not self._auth():
                return
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
            SC["attempts"] += 1
            if self.path.endswith("/cancel"):
                return self._send(200, {"id": self.path.split("/")[-2], "status": "cancelled"})
            slug = (body.get("metadata") or {}).get("slug", "")
            scen = SC["scen"].get(slug, "ok")
            if scen == "drop":                       # 받고 나서 답 없이 끊는다 (서버에 생겼는지 모르는 경우)
                self.close_connection = True
                return
            if scen == "quota":
                return self._send(429, {"error": {"code": "insufficient_quota", "message": "You exceeded your current quota"}})
            if scen == "flaky" and SC["fail_first_post"] == 0:
                SC["fail_first_post"] = 1
                return self._send(503, {"error": {"message": "overloaded"}})
            SC["bodies"].append(body)
            SC["posts"] += 1
            rid = "resp_%d" % SC["posts"]
            SC["gets"][rid] = (slug, scen, 0)
            self._send(200, {"id": rid, "status": "queued"})

        def do_GET(self):
            if not self._auth():
                return
            if self.path.endswith("/models"):
                return self._send(200, {"data": [{"id": "gpt-zeta"}, {"id": "gpt-alpha"}, {"id": "other"}]})
            rid = self.path.rsplit("/", 1)[-1]
            slug, scen, k = SC["gets"].get(rid, ("", "", 0))
            SC["gets"][rid] = (slug, scen, k + 1)
            need = 12 if scen == "slow" else 1
            if k < need:
                return self._send(200, {"id": rid, "status": "in_progress"})
            space = slug_space.get(slug, "")
            u = {"input_tokens": 1000, "input_tokens_details": {"cached_tokens": 200},
                 "output_tokens": 300, "output_tokens_details": {"reasoning_tokens": 120}}
            msg = lambda t: [{"type": "reasoning", "summary": []},
                             {"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": t}]}]
            if scen in ("ok", "slow", "flaky"):
                return self._send(200, {"id": rid, "status": "completed", "output": msg(_good_digest(slug, space)), "usage": u})
            if scen == "fenced":
                return self._send(200, {"id": rid, "status": "completed", "output": msg("```markdown\n" + _good_digest(slug, space) + "```"), "usage": u})
            if scen == "badword":
                return self._send(200, {"id": rid, "status": "completed", "usage": u,
                                        "output": msg(_good_digest(slug, space).replace("| 부분 지지 (단서) |", "| **지지** |"))})
            if scen == "bad":
                return self._send(200, {"id": rid, "status": "completed", "output": msg(_good_digest(slug, "scenario=Z · hyp= · claim=")), "usage": u})
            if scen == "incomplete":
                return self._send(200, {"id": rid, "status": "incomplete", "incomplete_details": {"reason": "max_output_tokens"},
                                        "output": msg("<!-- 반쯤 -->"), "usage": u})
            if scen == "failed":
                return self._send(200, {"id": rid, "status": "failed", "error": {"code": "server_error", "message": "boom"}, "usage": u})
            if scen == "nousage":
                return self._send(200, {"id": rid, "status": "completed", "output": msg(_good_digest(slug, space))})
            self._send(404, {"error": {"message": "no"}})

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d/v1" % srv.server_address[1]
    saved_env = {k: os.environ.get(k) for k in ("OPENAI_API_KEY", "no_proxy", "NO_PROXY")}
    os.environ["no_proxy"] = os.environ["NO_PROXY"] = "127.0.0.1,localhost"
    os.environ["OPENAI_API_KEY"] = GOOD_KEY
    T = Path(tempfile.mkdtemp(prefix="oaidigest_"))
    root, runs = T / "root", T / "root" / "_api_runs"
    _fake_refs(root)
    (root / "litdb" / "papers").mkdir(parents=True, exist_ok=True)
    pdf = root / "litdb" / "inbox" / "toy.pdf"
    pdf.parent.mkdir(parents=True, exist_ok=True)
    fz = _fitz()
    if fz is not None:
        d = fz.open()
        for i in range(3):
            pg = d.new_page()
            pg.insert_text((72, 72), "Toy page %d text PAGE-TEXT-MARK" % (i + 1), fontsize=11)
        d.save(str(pdf))
        d.close()
    else:
        pdf.write_bytes(b"%PDF-1.4\n% toy\n")
    figdir = root / "litdb" / "figures"
    allout = []

    def mkfig(slug):
        fd = figdir / slug
        fd.mkdir(parents=True, exist_ok=True)
        png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")
        rows = []
        for fn, kind, lab, pg in (("fig_1.png", "figure", "1", 2), ("fig_S1.png", "figure", "S1", 1),
                                  ("tab_1.png", "table", "1", 3), ("fig_2.png", "figure", "2", 3)):
            (fd / fn).write_bytes(png)
            rows.append({"key": fn, "kind": kind, "label": lab, "page": pg, "file": fn, "caption": "Caption %s" % lab, "src": "toy.pdf"})
        (fd / "figures.json").write_text(json.dumps({"slug": slug, "figures": rows, "missing_labels": ["3"]}, ensure_ascii=False, indent=1), encoding="utf-8")
        return fd

    def run(slug, scen="ok", space="scenario=D · hyp=H6 · claim=V07", extra=(), key=GOOD_KEY):
        SC["scen"][slug] = scen
        slug_space[slug] = space
        fd = mkfig(slug) if not (figdir / slug).exists() else figdir / slug
        if key is None:
            os.environ.pop("OPENAI_API_KEY", None)
        else:
            os.environ["OPENAI_API_KEY"] = key
        argv = ["run", "--root", str(root), "--runs", str(runs), "--slug", slug, "--space", space, "--title", "Toy",
                "--venue", "J. 2026", "--pdf", str(pdf), "--figures-dir", str(fd), "--model", "m", "--effort", "e",
                "--base-url", base, "--poll", "0.02", "--img-max", "2"] + list(extra)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            rc = main(argv)
        out = buf.getvalue()
        allout.append(out)
        os.environ["OPENAI_API_KEY"] = GOOD_KEY
        return rc, out

    dg = lambda s: root / "litdb" / "papers" / ("%s.md" % s)
    try:
        # ① 양성: 보냄 → 기다림 → 검사 통과 → digest · viewed · USAGE
        rc, out = run("toy_ok")
        chk("양성: rc 0 · digest 씀", rc == 0 and dg("toy_ok").is_file())
        chk("양성: USAGE 줄 (입력 캐시 출력 추론 · new)", "USAGE\t1000\t200\t300\t120\tcompleted\tresp_1\tnew" in out)
        b = SC["bodies"][-1]
        parts = b["input"][0]["content"]
        chk("요청: background · store · 추론 · 출력 상한 · metadata slug",
            b.get("background") is True and b.get("store") is True and b["reasoning"] == {"effort": "e"}
            and b["max_output_tokens"] == 100000 and b["metadata"]["slug"] == "toy_ok")
        chk("요청: 지시문에 [0] 규칙 · 절차서 본문 · 기획 절 · 기준선 · 예시 우주 절", all(x in b["instructions"] for x in (
            "[0] 이번 실행의 규칙", "SPEC-BODY-MARK", "P-MARK", "H-MARK", "S-MARK", "SUB-MARK", "K-MARK", "BASELINE-MARK", "SPACE-SECTION-MARK")))
        chk("요청: 절차서 머리말 · 기획 다른 절 · 예시 본문은 안 들어감 (음성)", not any(x in b["instructions"] for x in (
            "tools: Read", "ROADMAP-SHOULD-NOT-APPEAR", "EQ-SHOULD-NOT-APPEAR", "EXAMPLE-BODY-SHOULD-NOT-APPEAR")))
        chk("요청: 예시의 space · 작성 줄은 자리표시 (모델이 베끼지 않게)",
            "claim=V01" not in b["instructions"] and "> 작성: ([F] 의 작성 줄 그대로)" in b["instructions"]
            and "<!-- space: ([F] 의 space 주석 줄 그대로) -->" in b["instructions"])
        f0 = parts[0]["text"]
        chk("요청 [F]: space 줄 · 작성 줄 · 등록부 행 (쉼표 칸 따옴표 보존) · 추출기 경고",
            "<!-- space: scenario=D · hyp=H6 · claim=V07 -->" in f0 and "> 작성: OpenAI API (모델 m · 추론 e)" in f0
            and 'V07,ASCEND,"기획 주장, 쉼표"' in f0 and "V08" not in f0 and '["3"]' in f0)
        kinds = [p["type"] for p in parts]
        chk("요청: PDF 는 input_file (data URL base64 = 원본 바이트)", kinds[1] == "input_file" and
            base64.b64decode(parts[1]["file_data"].split(",", 1)[1]) == pdf.read_bytes())
        imgs = [p for p in parts if p["type"] == "input_image"]
        chk("요청: 크롭 2 장 (본문 그림 먼저 → SI · 표 제외 · 상한 2) · 표지 글 앞에", len(imgs) == 2
            and "[크롭 fig_1.png" in parts[2]["text"] and "[크롭 fig_2.png" in parts[4]["text"] and imgs[0]["detail"] == "high")
        chk("요청 [F]: 안 첨부 목록에 SI 그림 (장수 상한) · 표 (PDF 글)", "fig_S1.png — 그림 S1 · p1 · 장수 상한 2" in f0 and "tab_1.png — 표 1 · p3 · 표 — PDF 글로 읽는다" in f0)
        fj = json.loads((figdir / "toy_ok" / "figures.json").read_text(encoding="utf-8"))
        vw = {f["file"]: f.get("viewed") for f in fj["figures"]}
        chk("figures.json: 첨부한 것만 viewed (fig_1 · fig_2) · 나머지 그대로", vw == {"fig_1.png": True, "fig_S1.png": None, "tab_1.png": None, "fig_2.png": True})
        stf = runs / "openai_toy_ok.state.json"
        st = json.loads(stf.read_text(encoding="utf-8")) if stf.is_file() else {}
        chk("state: id · 첨부 목록 · 지시문 해시", st.get("id") == "resp_1" and st.get("attached") == ["fig_1.png", "fig_2.png"] and len(st.get("prompt_sha16") or "") == 16)
        # ② 재개: digest 를 치우고 다시 → 새로 안 보냄 · 같은 답 재검사 · resumed
        posts = SC["posts"]
        dg("toy_ok").unlink()
        rc, out = run("toy_ok")
        chk("재개: 새 POST 없음 · digest 다시 씀 · resumed", rc == 0 and SC["posts"] == posts and dg("toy_ok").is_file() and "\tresumed" in out)
        rc, out = run("toy_ok")
        chk("digest 가 있으면 보내기 전에 멈춤 (rc 2 · 음성)", rc == 2 and SC["posts"] == posts)
        # ③ 코드 울타리로 감싼 답 → 벗겨서 통과
        rc, out = run("toy_fenced", "fenced")
        chk("울타리 답: 벗기고 통과", rc == 0 and dg("toy_fenced").read_text(encoding="utf-8").startswith("<!--"))
        # ④ 판정 어휘 밖 → 경고만 (digest 는 씀)
        rc, out = run("toy_badword", "badword")
        chk("판정 어휘 밖: 경고 · digest 는 씀", rc == 0 and "판정 어휘 밖: V07 → '**지지**'" in out)
        # ⑤ 형식 실패 → rejected · digest 없음 · viewed 안 건드림 · 재검사도 실패 · --fresh 는 새로 보냄
        rc, out = run("toy_bad", "bad")
        fjb = json.loads((figdir / "toy_bad" / "figures.json").read_text(encoding="utf-8"))
        chk("형식 실패: rc 6 · rejected · digest 없음 · viewed 그대로 (음성)", rc == 6 and (runs / "openai_toy_bad.rejected.md").is_file()
            and not dg("toy_bad").exists() and all(f.get("viewed") is None for f in fjb["figures"]) and "space 주석이 목록 값과 다르다" in out)
        posts = SC["posts"]
        rc, out = run("toy_bad", "bad")
        chk("형식 실패 재실행: 새로 안 보내고 같은 답 재검사 → 6", rc == 6 and SC["posts"] == posts)
        SC["scen"]["toy_bad"] = "ok"
        rc, out = run("toy_bad", "ok", extra=["--fresh"])
        chk("--fresh: 옛 state 옮기고 새로 보냄 → 통과", rc == 0 and SC["posts"] == posts + 1 and list(runs.glob("openai_toy_bad.state.*.json")))
        # ⑥ incomplete · failed · 사용량 없음
        rc, out = run("toy_inc", "incomplete")
        chk("incomplete: rc 5 · 부분 답 저장 · 출력 상한 안내", rc == 5 and (runs / "openai_toy_inc.partial.md").is_file() and "MAXOUT" in out and "\tincomplete\t" in out)
        rc, out = run("toy_inc", "incomplete")
        chk("끝난 incomplete 를 다시: 새로 안 보냄 · rc 8 (--fresh 안내)", rc == 8 and "--fresh" in out)
        rc, out = run("toy_fail", "failed")
        chk("failed: rc 5 · 오류문", rc == 5 and "boom" in out and not dg("toy_fail").exists())
        rc, out = run("toy_nousage", "nousage")
        chk("사용량 없음: digest 는 쓰되 rc 9 (브레이크 못 믿음) · USAGE_UNKNOWN", rc == 9 and dg("toy_nousage").is_file() and "USAGE_UNKNOWN" in out)
        # ⑦ 시간 상한 → rc 5 · state 남음 → 다시 돌리면 이어서 (새 POST 없음)
        rc, out = run("toy_slow", "slow", extra=["--timeout", "0.05"])
        posts = SC["posts"]
        chk("시간 상한: rc 5 · state 남음 · digest 없음", rc == 5 and (runs / "openai_toy_slow.state.json").is_file() and not dg("toy_slow").exists())
        rc, out = run("toy_slow", "slow")
        chk("시간 상한 뒤 재실행: 이어서 기다려 통과 · 새 POST 없음", rc == 0 and SC["posts"] == posts and dg("toy_slow").is_file())
        # ⑧ 생성 재시도 · 한도 소진 · 키 틀림 · 키 없음
        att = SC["attempts"]
        rc, out = run("toy_flaky", "flaky")
        chk("503 한 번 → 다시 보내 통과 (시도 2 번)", rc == 0 and "HTTP 503" in out and SC["attempts"] == att + 2)
        posts, att = SC["posts"], SC["attempts"]
        rc, out = run("toy_quota", "quota")
        chk("429 insufficient_quota: 다시 안 보냄 (시도 1 번) · rc 4 · state 없음 (음성)", rc == 4 and "insufficient_quota" in out
            and SC["posts"] == posts and SC["attempts"] == att + 1 and not (runs / "openai_toy_quota.state.json").exists())
        posts, att = SC["posts"], SC["attempts"]
        rc, out = run("toy_drop", "drop")
        chk("생성 요청이 답 없이 끊김: 다시 안 보냄 (시도 1 번) · rc 4 · state 없음 · 대시보드 안내 (음성)", rc == 4 and "끊겼다" in out
            and SC["attempts"] == att + 1 and not (runs / "openai_toy_drop.state.json").exists())
        rc, out = run("toy_wrongkey", "ok", key="sk-WRONG-abcdef0123456789")
        chk("키 틀림: 401 · rc 4 · 서버가 되돌린 가린 키 (앞 · 뒤 4 자) 도 가림", rc == 4 and "invalid_api_key" in out
            and "sk-WRONG-abcdef0123456789" not in out and "6789" not in out and "sk-<가림>" in out)
        rc, out = run("toy_nokey", "ok", key=None)
        chk("키 없음: rc 3 · 보내지 않음", rc == 3 and not (runs / "openai_toy_nokey.state.json").exists())
        # ⑨ 입력 문제 (돈 안 듦)
        rc, out = run("toy_badspace", "ok", space="scenario=D · hyp=H6")
        chk("space 에 claim= 없음 → rc 2 (음성)", rc == 2)
        rc, out = run("toy_noreg", "ok", space="scenario=D · hyp= · claim=V99")
        chk("등록부에 없는 V → rc 2 (음성)", rc == 2 and "V99" in out)
        rc, out = run("toy_nopdf", "ok", extra=["--pdf", str(root / "none.pdf")])
        chk("없는 PDF → rc 2 (음성)", rc == 2)
        rc, out = run("toy_nov", "ok", space="scenario=A · hyp= · claim=")
        chk("V 없음: 등록부 행 대신 안내 · 통과", rc == 0 and "V 번호 없음" in SC["bodies"][-1]["input"][0]["content"][0]["text"])
        # ⑩ DRY: 보내지 않고 사본 (base64 생략)
        posts = SC["posts"]
        rc, out = run("toy_dry", "ok", extra=["--dry"])
        rq = (runs / "openai_toy_dry.request.dry.json").read_text(encoding="utf-8")
        chk("DRY: 보내지 않음 · 요청 사본에 base64 없음", rc == 0 and SC["posts"] == posts and "자 생략>" in rq and "JVBER" not in rq)
        # ⑪ 글 모드 (쪽 상한) · 축소
        if fz is not None:
            rc, out = run("toy_text", "ok", extra=["--pages-max", "2"])
            p1 = SC["bodies"][-1]["input"][0]["content"]
            chk("쪽 상한 넘음 → 글 층 (쪽 표시) · input_file 없음", rc == 0 and not any(p["type"] == "input_file" for p in p1)
                and "===== toy.pdf · p1/3 =====" in p1[1]["text"] and "PAGE-TEXT-MARK" in p1[1]["text"])
            rc, out = run("toy_textcut", "ok", extra=["--pdf-mode", "text", "--text-max", "80"])
            p2 = SC["bodies"][-1]["input"][0]["content"]
            chk("글자 상한 → 안 보낸 쪽 명시", rc == 0 and "는 글자 상한 때문에 안 보냄" in p2[1]["text"])
            big = T / "big.png"
            pm = fz.Pixmap(fz.csRGB, fz.IRect(0, 0, 400, 100), False)
            pm.clear_with(200)
            pm.save(str(big))
            sm = png_bytes(big, 100)
            chk("크롭 축소: 긴 변 400 → 100 px", fz.Pixmap(sm).width == 100)
        else:
            print("  (PyMuPDF 없음 — 글 모드 · 축소 시험 셋 건너뜀)")
            bad[0] += 1
        # ⑫ 모델 목록 · 취소
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main(["models", "gpt", "--base-url", base])
        chk("models: 거름말로 걸러 정렬", rc == 0 and buf.getvalue().split() == ["gpt-alpha", "gpt-zeta"])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main(["cancel", "--runs", str(runs), "--slug", "toy_ok", "--base-url", base])
        chk("cancel: state 의 id 로 취소", rc == 0 and "cancelled" in buf.getvalue())
        # ⑬ 검사기 단위 (음성 위주)
        g = _good_digest("s1", "scenario=A · hyp= · claim=")
        chk("검사: 좋은 digest 는 오류 0", validate(g, "s1", "scenario=A · hyp= · claim=")[0] == [])
        cases = {"우주 절 없음": g.replace("## 우주 임무 관점", "## 다른 절"),
                 "작성 줄 없음": g.replace("> 작성: OpenAI API", "> 작성: 누군가"),
                 "space 두 줄": g.replace("> elements:", "<!-- space: scenario=A · hyp= · claim= -->\n> elements:"),
                 "머리 주석 없음": g.split("\n", 1)[1],
                 "(c) 소절 없음": g.replace("### (c)", "### (x)"),
                 "끝 보고 없음": g.replace("<!-- 끝 보고", "<!-- 끝"),
                 "[우주] 없음": g.replace("[우주]", ""),
                 "짧음": g[:3000]}
        for name, t in cases.items():
            chk("검사 음성: " + name, validate(t, "s1", "scenario=A · hyp= · claim=")[0] != [])
        chk("울타리 벗김", clean("```markdown\nA\n```") == "A\n" and clean("```\nB\n```\n") == "B\n" and clean("C") == "C\n")
        chk("scrub: 키 · sk- 꼴 가림", scrub("x sk-abcdEFGH1234 y", None) == "x sk-<가림> y" and "SECRET" not in scrub("SECRETKEY", "SECRETKEY"))
        # ⑭ 진짜 참고 파일로 지시문이 만들어지나 (저장소 안에서만)
        real = Path(__file__).resolve().parents[2]
        if (real / REFS["spec"]).is_file() and (real / EXAMPLE).is_file():
            ins = instructions(str(real), EXAMPLE)
            chk("진짜 참고 파일: 지시문 (절차서 3c · 기획 가설 · 시나리오 · 게이트 · 예시 우주 절)",
                "3c." in ins and "H1" in ins and "K0" in ins and "### (c)" in ins and "claim=V01" not in ins)
            chk("진짜 등록부: V07 행", register_rows(str(real), ["V07"]).count("\n") == 1)
        # ⑮ 키가 화면 · 파일 어디에도 없다
        files_txt = "".join(p.read_text(encoding="utf-8", errors="replace") for p in runs.glob("*") if p.is_file())
        chk("키가 출력 · 기록 파일 어디에도 없다", GOOD_KEY not in "".join(allout) and GOOD_KEY not in files_txt)
    finally:
        srv.shutdown()
        for k, v in saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        import shutil
        shutil.rmtree(T, ignore_errors=True)
    print("selftest %d/%d" % (ok[0], ok[0] + bad[0]))
    return 0 if bad[0] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
