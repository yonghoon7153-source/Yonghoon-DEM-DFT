#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""run_dem_openai.py — 3 순위 DEM 논문을 OpenAI API 로 한 편씩, 돈 상한 안에서 (2026-11-29 · stdlib).

편마다 도우미 openai_digest.py 를 `run --profile dem` 으로 부른다 (카드 + 정독 출력 · 형식 검사 · state 재개 = 도우미 몫).
이 실행기가 하는 일 (순서):
  queue.json 항목 · NN · slug 확인 → PDF · SI 가 --uploads 에 있나 → 크롭 폴더 litdb/figures/<slug>/figures.json 이 이미 있나
  (자르지 않는다 · --clean 같은 것 없음) → 배포 제한 표지 검사 → 브레이크 (도우미 --dry 로 입력 어림 → 최악 → 남은 한도)
  → 도우미 → USAGE 줄 → <runs>/openai_costs.tsv → rc 가 0 이 아니면 바로 멈춤.

사용
  python3 tools/litdb/run_dem_openai.py N-95 [N-96 …] --runs <기록 폴더> [--uploads <PDF 폴더>] [--root <정본 작업 트리>] [--max N] [--dry]
  python3 tools/litdb/run_dem_openai.py --selftest            # 가짜 도우미 (FAKE_RC · FAKE_USAGE) · 네트워크 없음
  N 꼴: N-95 · N-95:164 (정독 NN) · N-95=<slug> · N-95:164=<slug>
    · NN 기본 = queue.json 의 nn 칸 (비었으면 :NN 으로 준다)
    · slug 기본 = litdb/figures/*/figures.json 가운데 queue 본문 PDF 를 sources · src 로 가진 폴더가 꼭 하나일 때 그 이름

돈 상한 (브레이크)
  --tokcap T (기본 = 환경 변수 TOKCAP) — 입력 + 출력 누적 토큰 (openai_costs.tsv 의 2 · 4 칸 합)
  --price-in · --price-cached · --price-out (기본 PRICE_IN · PRICE_CACHED · PRICE_OUT · 달러 / 100만 토큰) + --cap-usd (기본 CAP_USD · 없으면 120)
  · 둘 다 없으면 이번 실행은 1 편만 (새로 보낸 편 · 이어 기다린 편을 센다) — run_space_codex.sh 와 같다.
  · 새로 보낼 편은 먼저 도우미 --dry 로 입력을 어림한다 (EST_INPUT 줄 · 돈 안 듦). 최악 = 어림 입력 + 출력 상한 (--max-output).
    남은 TOKCAP 이 최악보다 작거나, 남은 달러 (CAP_USD − 쓴 돈) 가 최악 달러 (어림 입력 × PRICE_IN + 출력 상한 × PRICE_OUT) 보다 작으면
    그 편을 시작하지 않고 멈춘다.
  · 기록에 토큰을 모르는 줄 (? · 도우미 rc 9) 이 있으면 브레이크를 못 믿는다 — 새로 보내지 않는다 (대시보드로 확인한 뒤 그 줄을 고친다).
  · 도우미 rc 가 0 이 아니면 바로 멈춘다 (다음 편으로 안 간다).
  · 같은 slug 를 다시 돌리면 도우미가 state 로 같은 응답을 이어 기다린다 (새 청구 없음 → 어림 · 브레이크 생략 · 편수에는 센다).
  · --fresh 는 사람이 이 실행기에 줄 때만 도우미에 넘긴다 (끝난 응답을 버리고 새로 보낸다 — 다시 청구 · 브레이크 적용).
배포 제한 표지 검사 = run_space_codex.sh marks() 의 정규식 · 제외 정규식 그대로 — 걸리면 <runs>/openai_<slug>.hold.txt 를 남기고 다음 편
  (공개 repo 에 올리기 전 사람이 판단) · 검사를 못 하면 멈춘다 (rc 8). --no-mark-check = 사람이 그 PDF 가 공개본임을 확인했을 때만.

종료 코드: 0 끝 (브레이크 · 편수 상한으로 멈춤 포함 — 화면의 ■ 줄) · 2 입력 문제 (돈 안 듦) · 3 키 없음 · 7 사용자가 끊음 ·
  8 표지 검사 못 함 · 그 밖 = 도우미 rc (openai_digest.py 머리말: 4 HTTP · 5 미완료 · 6 형식 실패 · 9 토큰 못 읽음 …)
⛔ 못 하는 것: 가격표를 모른다 (달러는 PRICE_* 를 줄 때만 어림 · 청구 정본 = OpenAI 대시보드) · 어림은 일부러 크게 잡은 값이다 ·
  표지 검사는 글 층만 본다 (그림 속 글자 · 스캔본 못 봄) · 같은 편을 두 실행기가 같은 순간에 시작하는 경쟁은 막지 못한다.
"""
import argparse
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
QUEUE = "litdb/_curation/evac/tools/queue.json"
# ↓ run_space_codex.sh marks() 의 두 정규식 그대로 (2026-11-29 · Starlink 덱의 숨은 'EXPORT-CONTROLLED … PROPRIETARY & CONFIDENTIAL' 뒤)
MARK_PAT = re.compile(r"export[\s\-–]*control|\bITAR\b|Export Administration Regulations|\bEAR\s*99\b|proprietary|"
                      r"confidential|not\s+for\s+(?:public\s+)?(?:release|distribution)|distribution\s+(?:is\s+)?(?:limited|restricted|authorized\s+to)|"
                      r"sensitive\s+but\s+unclassified|controlled\s+unclassified|(?-i:\bCUI\b)|do\s+not\s+(?:distribute|copy)", re.I)
# 표지가 '없다 · 공개 승인 · 뺐다' 는 문장 안이면 표지가 아니다 (JPL '… determined not to contain export controlled …' · NASA 편집 방침 등)
MARK_EXC = re.compile(r"not\s+(?:to\s+)?contain|does\s+not\s+contain|free\s+of|cleared\s+for\s+public|approved\s+for\s+public|"
                      r"not\s+appropriate\s+for\s+public\s+dissemination|no\s+export[\s\-–]*control", re.I)


class Stop(Exception):
    def __init__(self, rc, msg):
        super().__init__(msg)
        self.rc, self.msg = rc, msg


def log(*a):
    print(*a, flush=True)


def _fitz():
    try:                          # 새 판은 pymupdf 이름 · 옛 판은 fitz
        import pymupdf
        return pymupdf
    except Exception:
        pass
    try:
        import fitz
        return fitz
    except Exception:
        return None


def marks(paths):
    """PDF 들 → (rc, 줄들) · 0 = 표지 있음 (보류) · 1 = 없음 · 4 = PyMuPDF 없음 · 5 = 열기 · 읽기 실패 (0 · 1 밖 = 검사 못 함 → 멈춤)."""
    fz = _fitz()
    if fz is None:
        return 4, ["PyMuPDF 없음"]
    hits = []
    for p in paths:
        try:
            d = fz.open(p)
        except Exception as e:
            return 5, ["열기 실패 %s: %s" % (p, e)]
        try:
            for i, pg in enumerate(d):
                t = pg.get_text()
                for m in MARK_PAT.finditer(t):
                    win = t[max(0, m.start() - 80):m.end() + 60].replace("\n", " ")
                    if MARK_EXC.search(win):
                        continue
                    hits.append("%s p%d [%s]: …%s…" % (os.path.basename(str(p)), i + 1, m.group(0), win))
        except Exception as e:
            return 5, ["읽기 실패 %s: %s" % (p, e)]
        finally:
            d.close()
    return (0 if hits else 1), hits


def parse_item(s):
    """'N-95' · 'N-95:164' · 'N-95=slug' · 'N-95:164=slug' → dict."""
    left, _, slug = s.partition("=")
    n, _, nn = left.partition(":")
    if not re.match(r"^[A-Za-z]+-[0-9][0-9A-Za-z\-]*$", n) or (nn and not re.match(r"^\d{1,4}$", nn)) \
            or ("=" in s and not re.match(r"^[A-Za-z0-9][A-Za-z0-9_\-]*$", slug)):
        raise Stop(2, "N 꼴이 아니다: %r (N-95 · N-95:164 · N-95=<slug> · N-95:164=<slug>)" % s)
    return {"n": n, "nn": nn, "slug": slug}


def load_queue(root):
    p = Path(root) / QUEUE
    try:
        q = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise Stop(2, "queue.json 을 못 읽었다: %s (%s)" % (p, e))
    if not isinstance(q, dict):
        raise Stop(2, "queue.json 꼴이 아니다 (dict 아님)")
    return q


def find_slug(root, pdfname):
    """크롭 폴더 가운데 figures.json 의 sources · src 가 pdfname 인 것들 (자르지 않는다 — 있는 것만 찾는다)."""
    hits = []
    for fj in sorted((Path(root) / "litdb" / "figures").glob("*/figures.json")):
        try:
            txt = fj.read_text(encoding="utf-8")
        except OSError:
            continue
        if pdfname not in txt:
            continue
        try:
            m = json.loads(txt)
        except ValueError:
            continue
        srcs = {os.path.basename(str(x)) for x in (m.get("sources") or [])}
        srcs |= {os.path.basename(str(f.get("src") or "")) for f in (m.get("figures") or []) if isinstance(f, dict)}
        if pdfname in srcs:
            hits.append(fj.parent.name)
    return hits


def resolve(it, q, root, uploads):
    """돈 쓰기 전에 한 편의 입력을 다 확인한다 → dict (n · nn · slug · pdfs · figdir · done). 문제 = Stop(2)."""
    n = it["n"]
    e = q.get(n)
    if not isinstance(e, dict):
        raise Stop(2, "queue.json 에 %s 가 없다" % n)
    nn = it["nn"] or str(e.get("nn") or "").strip()
    if not re.match(r"^\d{1,4}$", nn):
        raise Stop(2, "%s 의 정독 NN 이 없다 (queue.json nn 칸이 비었다 — %s:<NN> 꼴로 준다)" % (n, n))
    pdf = os.path.basename(str(e.get("pdf") or ""))
    if not pdf:
        raise Stop(2, "queue.json %s 에 pdf 칸이 없다" % n)
    paths = [Path(uploads) / pdf] + [Path(uploads) / os.path.basename(str(x)) for x in (e.get("si") or [])]
    gone = [p.name for p in paths if not p.is_file()]
    if gone:
        raise Stop(2, "%s 의 PDF · SI 가 --uploads (%s) 에 없다: %s" % (n, uploads, " · ".join(gone)))
    slug = it["slug"]
    if not slug:
        hits = find_slug(root, pdf)
        if len(hits) != 1:
            raise Stop(2, "%s 의 크롭 폴더 (slug) 를 %s — %s=<slug> 꼴로 준다 (실행기는 자르지 않는다 · 크롭 폴더가 먼저 있어야 한다)"
                       % (n, "못 찾았다" if not hits else "하나로 못 정했다 (%s)" % " · ".join(hits), n))
        slug = hits[0]
    figdir = Path(root) / "litdb" / "figures" / slug
    done = (Path(root) / "litdb" / "papers" / ("%s.md" % slug)).exists()
    if not done:
        if not (figdir / "figures.json").is_file():
            raise Stop(2, "%s 의 크롭 폴더가 없다 (%s/figures.json) — 이 실행기는 자르지 않는다 · 먼저 extract_figures.py 로 자른다" % (n, figdir))
        if (Path(root) / "litdb" / "_curation" / "reading" / ("batch_%s_findings.md" % nn)).exists():
            raise Stop(2, "%s 의 정독 출력 batch_%s_findings.md 가 이미 있다 — 다른 NN 은 %s:<NN> 으로" % (n, nn, n))
    return {"n": n, "nn": nn, "slug": slug, "pdfs": [str(p) for p in paths], "figdir": str(figdir), "done": done}


def read_costs(path):
    if not Path(path).is_file():
        return []
    return [ln.split("\t") for ln in Path(path).read_text(encoding="utf-8").splitlines() if ln.strip()]


def usd_of(i, c, o, prices):
    pin, pca, pout = prices
    return ((i - c) * pin + c * pca + o * pout) / 1e6


def spent(rows, prices):
    """기록 줄들 → (입력 + 출력 토큰, 달러, 숫자를 모르는 줄 수). 달러 칸이 빈 줄은 지금 가격으로 다시 어림한다."""
    tok, usd, unknown = 0, 0.0, 0
    for c in rows:
        try:
            i, ca, o = int(c[1]), int(c[2]), int(c[3])
        except (IndexError, ValueError):
            unknown += 1
            continue
        tok += i + o
        if prices:
            try:
                usd += float(c[5]) if len(c) > 5 and c[5].strip() else usd_of(i, ca, o, prices)
            except ValueError:
                unknown += 1
    return tok, usd, unknown


def brake(rows, tokcap, prices, cap_usd, est, maxout):
    """→ 멈출 이유 (문장) 또는 None. 이 편의 최악 = 어림 입력 + 출력 상한."""
    tok, usd, unknown = spent(rows, prices)
    if unknown:                                                                                    # [R4]
        return "기록 (openai_costs.tsv) 에 토큰 · 달러를 모르는 줄이 %d 개 — 브레이크를 못 믿는다 (대시보드로 확인한 뒤 그 줄을 고친다)" % unknown
    worst = est + maxout
    if tokcap is not None and tokcap - tok < worst:                                                # [R2]
        return "토큰 브레이크 — 남은 TOKCAP %d (= %d − 쓴 %d) < 이 편 최악 %d (어림 입력 %d + 출력 상한 %d)" % (
            tokcap - tok, tokcap, tok, worst, est, maxout)
    if prices:
        wusd = (est * prices[0] + maxout * prices[2]) / 1e6
        if cap_usd - usd < wusd:                                                                   # [R3]
            return "달러 브레이크 — 남은 $%.4f (= CAP_USD %.2f − 쓴 %.4f) < 이 편 최악 $%.4f (어림 입력 %d · 출력 상한 %d)" % (
                cap_usd - usd, cap_usd, usd, wusd, est, maxout)
    return None


def parse_usage(out):
    """도우미 출력의 마지막 USAGE 줄 → dict · 없으면 None (생성 거절 · 입력 문제 = 청구 없음)."""
    u = [ln.rstrip("\n") for ln in out.splitlines() if ln.startswith("USAGE")]
    if not u:
        return None
    c = u[-1].split("\t")
    if c[0] == "USAGE" and len(c) >= 8 and all(x.isdigit() for x in c[1:5]):
        return {"in": c[1], "cached": c[2], "out": c[3], "reason": c[4], "status": c[5], "id": c[6], "kind": c[7]}
    if c[0] == "USAGE_UNKNOWN" and len(c) >= 3:
        return {"in": "?", "cached": "?", "out": "?", "reason": "?", "status": c[1], "id": c[2], "kind": "?"}
    return {"in": "?", "cached": "?", "out": "?", "reason": "?", "status": "?", "id": "?", "kind": "?"}


def record(costs, slug, u, rc, prices):
    """비용 한 줄 (run_space_codex.sh 와 같은 8 칸: slug · 입력 · 캐시 · 출력 · rc · 달러 · 추론 · 응답 id) · 같은 응답 id 는 한 번만."""
    rows = read_costs(costs)
    if u["id"] != "?" and any(len(c) > 7 and c[7] == u["id"] for c in rows):                       # [R8]
        return False
    d = ""
    if prices and u["in"] != "?":
        d = "%.4f" % usd_of(int(u["in"]), int(u["cached"]), int(u["out"]), prices)
    with open(costs, "a", encoding="utf-8") as fh:
        fh.write("\t".join((slug, u["in"], u["cached"], u["out"], str(rc), d, u["reason"], u["id"])) + "\n")
    return True


def run_helper(cmd, env, logpath):
    """도우미를 돌리며 화면에 그대로 보이고 기록 파일에도 쓴다 → (rc, 출력 전부)."""
    buf = []
    with open(logpath, "w", encoding="utf-8") as fh:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, text=True,
                             encoding="utf-8", errors="replace", bufsize=1)
        try:
            for ln in p.stdout:
                print(ln, end="", flush=True)
                fh.write(ln)
                fh.flush()
                buf.append(ln)
            rc = p.wait()
        except KeyboardInterrupt:
            with contextlib.suppress(Exception):
                p.wait(timeout=60)
            raise Stop(7, "사용자가 끊었다 — 서버의 응답은 계속 돈다 (같은 편을 다시 돌리면 도우미가 이어서 기다린다)")
    return rc, "".join(buf)


def helper_cmd(a, it, root, runs, helper, dry):
    c = [a.python or sys.executable, "-I", "-W", "ignore", str(helper), "run", "--profile", "dem", "--root", str(root),
         "--runs", str(runs), "--slug", it["slug"], "--n", it["n"], "--nn", it["nn"], "--figures-dir", it["figdir"],
         "--max-output", str(a.max_output)]
    for p in it["pdfs"]:
        c += ["--pdf", p]
    for flag, val in (("--model", a.model), ("--effort", a.effort), ("--model-card", a.model_card),
                      ("--pdf-mode", a.pdf_mode), ("--img-max", a.img_max), ("--img-mb", a.img_mb)):
        if val not in (None, ""):
            c += [flag, str(val)]
    if dry:
        c.append("--dry")
    elif a.fresh:                                                                                  # [R10]
        c.append("--fresh")
    return c


def _num(v, name, kind):
    if v in (None, ""):
        return None
    try:
        x = kind(v)
    except ValueError:
        raise Stop(2, "%s 가 숫자가 아니다: %r" % (name, v))
    if x < 0:
        raise Stop(2, "%s 가 음수다: %r" % (name, v))
    return x


def parser(env):
    ap = argparse.ArgumentParser(description="3 순위 DEM 논문 → OpenAI API (openai_digest.py run --profile dem) · 돈 상한")
    ap.add_argument("items", nargs="*", help="N-95 · N-95:164 · N-95=<slug> · N-95:164=<slug>")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--runs", default="", help="기록 폴더 (state · 로그 · openai_costs.tsv) — 필수")
    ap.add_argument("--root", default=str(ROOT), help="정본 작업 트리 (litdb/papers · figures · _curation)")
    ap.add_argument("--uploads", default="", help="PDF · SI 폴더 (queue.json 파일 이름 그대로 · 기본 = <root>/litdb/inbox)")
    ap.add_argument("--max", type=int, default=99, help="이번 실행의 편수 상한 (브레이크가 없으면 1)")
    ap.add_argument("--dry", action="store_true", help="도우미 --dry 만 (요청 크기 · 어림 · 돈 안 듦 · 키 필요 없음)")
    ap.add_argument("--fresh", action="store_true", help="끝난 응답을 버리고 새로 보낸다 (다시 청구) — 사람이 줄 때만")
    ap.add_argument("--no-mark-check", action="store_true", help="배포 제한 표지 검사 건너뜀 (공개본임을 사람이 확인했을 때만)")
    ap.add_argument("--tokcap", default=env.get("TOKCAP", ""))
    ap.add_argument("--price-in", default=env.get("PRICE_IN", ""))
    ap.add_argument("--price-cached", default=env.get("PRICE_CACHED", ""))
    ap.add_argument("--price-out", default=env.get("PRICE_OUT", ""))
    ap.add_argument("--cap-usd", default=env.get("CAP_USD", ""))
    ap.add_argument("--max-output", type=int, default=int(env.get("MAXOUT") or 100000))
    ap.add_argument("--model", default=env.get("MODEL", ""))
    ap.add_argument("--effort", default=env.get("EFFORT", ""))
    ap.add_argument("--model-card", default="")
    ap.add_argument("--pdf-mode", default=env.get("PDF_MODE", ""))
    ap.add_argument("--img-max", default=env.get("IMG_MAX", ""))
    ap.add_argument("--img-mb", default=env.get("IMG_MB", ""))
    ap.add_argument("--helper", default="", help="도우미 경로 (기본 = 이 파일 옆 openai_digest.py)")
    ap.add_argument("--python", default="", help="도우미를 돌릴 파이썬 (기본 = 이 실행기의 파이썬 · PyMuPDF 가 있어야 한다)")
    return ap


def run(a, env):
    if not a.runs:
        raise Stop(2, "--runs 가 없다 (state · 로그 · openai_costs.tsv 를 둘 폴더)")
    if not a.items:
        raise Stop(2, "N 이 없다 (예: N-95)")
    root = Path(a.root).resolve()
    runs = Path(a.runs)
    runs.mkdir(parents=True, exist_ok=True)
    uploads = Path(a.uploads) if a.uploads else root / "litdb" / "inbox"
    helper = Path(a.helper) if a.helper else HERE / "openai_digest.py"
    if not helper.is_file():
        raise Stop(2, "도우미를 못 찾았다: %s" % helper)
    if a.max_output <= 0 or a.max < 1:
        raise Stop(2, "--max-output · --max 는 1 이상")
    tokcap = _num(a.tokcap, "TOKCAP", int)
    pin, pca, pout = _num(a.price_in, "PRICE_IN", float), _num(a.price_cached, "PRICE_CACHED", float), _num(a.price_out, "PRICE_OUT", float)
    if (pin is None) != (pout is None):
        raise Stop(2, "PRICE_IN 과 PRICE_OUT 은 함께 준다")
    prices = (pin, pin if pca is None else pca, pout) if pin is not None else None
    cap_usd = _num(a.cap_usd, "CAP_USD", float)
    cap_usd = 120.0 if cap_usd is None else cap_usd
    braked = tokcap is not None or prices is not None
    limit = a.max if braked else 1                                                                 # [R1]
    if not a.dry and not env.get("OPENAI_API_KEY", "").strip():                                    # [R12]
        raise Stop(3, "OPENAI_API_KEY 가 없다 — read -rs OPENAI_API_KEY 로 넣고 export (화면에 안 보인다 · 파일에 쓰지 않는다)")
    q = load_queue(root)
    items = [parse_item(s) for s in a.items]
    plan, seen = [], {}
    for it in items:                                    # 돈 쓰기 전에 전부 확인 (한 편이라도 입력 문제면 아무것도 안 보낸다)
        r = resolve(it, q, root, uploads)
        for k in ("slug", "nn"):
            if not r["done"] and (k, r[k]) in seen:
                raise Stop(2, "%s 와 %s 의 %s 가 같다 (%s) — 한 번에 하나만" % (seen[(k, r[k])], r["n"], k, r[k]))
            seen[(k, r[k])] = r["n"]
        plan.append(r)
    if not braked and not a.dry and len([r for r in plan if not r["done"]]) > 1:
        log("■ 가격 (PRICE_IN · PRICE_OUT) 도 TOKCAP 도 없다 — 브레이크가 없으니 이번엔 1 편만")
    costs = runs / "openai_costs.tsv"
    n_ran = 0
    for it in plan:
        slug = it["slug"]
        if it["done"]:
            log("== %s %s 카드가 이미 있다 · 건너뜀" % (it["n"], slug))
            continue
        if not a.dry and n_ran >= limit:                                                           # [R13]
            log("■ 이번 실행의 편수 상한 %d 편 — %s 부터는 다음에" % (limit, it["n"]))
            break
        if not a.no_mark_check:
            mrc, lines = marks(it["pdfs"])
            if mrc == 0:                                                                           # [R5]
                hold = runs / ("openai_%s.hold.txt" % slug)
                hold.write_text("\n".join(lines) + "\n", encoding="utf-8")
                log("■ %s %s 보류 — PDF 글 층에 배포 제한 표지 · 카드 안 만듦 (공개 repo 전 사람 확인) · %s" % (it["n"], slug, hold))
                for ln in lines[:3]:
                    log("   " + ln[:240])
                continue
            if mrc != 1:                                                                           # [R6]
                raise Stop(8, "%s 표지 검사를 못 했다 (rc %d) — 멈춘다 · %s" % (it["n"], mrc, (lines or [""])[0][:200]))
        stp = runs / ("openai_%s.state.json" % slug)
        resume = stp.exists() and not a.fresh and not a.dry                                       # [R9]
        if resume:
            log("== %s %s 이어서 (state 있음 · 새 청구 없음 · 어림 · 브레이크 생략)" % (it["n"], slug))
        else:
            log("== %s %s 어림 (도우미 --dry · 돈 안 듦)" % (it["n"], slug))
            rc, out = run_helper(helper_cmd(a, it, root, runs, helper, True), env, runs / ("openai_%s.dry.log" % slug))
            if rc != 0:
                raise Stop(rc, "%s 어림 (도우미 --dry) 이 rc %d — 멈춘다" % (it["n"], rc))
            m = re.search(r"(?m)^EST_INPUT\t(\d+)", out)
            if m is None:                                                                          # [R11]
                raise Stop(2, "%s 어림 줄 (EST_INPUT) 을 못 읽었다 — 브레이크를 못 믿어 멈춘다 (도우미가 dem 프로필 판인가)" % it["n"])
            est = int(m.group(1))
            if a.dry:
                log("   DRY — 어림 입력 %d 토큰 · 최악 %d (+ 출력 상한 %d) · 보내지 않았다" % (est, est + a.max_output, a.max_output))
                continue
            if braked:
                why = brake(read_costs(costs), tokcap, prices, cap_usd, est, a.max_output)
                if why:
                    log("■ " + why + " — %s %s 는 시작하지 않는다" % (it["n"], slug))
                    break
        log("== %s %s 시작 · OpenAI API · 출력 상한 %d%s" % (it["n"], slug, a.max_output, " · --fresh (다시 청구)" if a.fresh else ""))
        rc, out = run_helper(helper_cmd(a, it, root, runs, helper, False), env, runs / ("openai_%s.log" % slug))
        if stp.exists():
            n_ran += 1                                          # 돈을 쓴 호출 또는 이어 기다림
        u = parse_usage(out)
        if u is not None:
            new = record(costs, slug, u, rc, prices)
            log("   끝 rc=%d · 토큰 (입력 캐시 출력 · 그중 추론) %s %s %s · %s · %s%s" % (
                rc, u["in"], u["cached"], u["out"], u["reason"], u["status"], "" if new else " · (같은 응답 · 기록 그대로)"))
        if rc != 0:                                                                                # [R7]
            log("■ %s %s rc=%d — 멈춘다 (다음 편으로 안 간다 · 도우미 머리말의 종료 코드)" % (it["n"], slug, rc))
            return rc
    if costs.is_file():
        log("== 기록 (%s · slug 입력 캐시 출력 rc 달러 추론 응답id):" % costs)
        for ln in costs.read_text(encoding="utf-8").splitlines():
            log("   " + ln)
    return 0


def main(argv=None, env=None):
    env = dict(os.environ if env is None else env)
    try:
        a = parser(env).parse_args(argv)
        if a.selftest:
            return selftest()
        return run(a, env)
    except Stop as e:
        log("■ " + e.msg)
        return e.rc


# ── selftest (가짜 도우미 · 네트워크 없음 · 저장소 안 건드림) ───────────────────
FAKE_HELPER = r'''
import json, os, sys
a = sys.argv[1:]
runs, slug = a[a.index("--runs") + 1], a[a.index("--slug") + 1]
mode = "dry" if "--dry" in a else "run"
with open(os.path.join(runs, "calls.log"), "a", encoding="utf-8") as fh:
    fh.write(json.dumps({"mode": mode, "slug": slug, "args": a}, ensure_ascii=False) + "\n")
if mode == "dry":
    print("   지시문 (가짜 도우미) · 요청 ≈ 0.1 MB")
    if os.environ.get("FAKE_EST", "1000") != "none":
        print("EST_INPUT\t%s\t(가짜 어림)" % os.environ.get("FAKE_EST", "1000"))
    sys.exit(int(os.environ.get("FAKE_DRY_RC", "0")))
if os.environ.get("FAKE_NOSTATE") != "1":
    open(os.path.join(runs, "openai_%s.state.json" % slug), "w").write("{}")
u = os.environ.get("FAKE_USAGE", "")
if u:
    print(u.replace("{slug}", slug).replace("|", "\t"))
sys.exit(int(os.environ.get("FAKE_RC", "0")))
'''


def selftest():
    ok, bad = [0], [0]

    def chk(name, cond):
        if cond:
            ok[0] += 1
        else:
            bad[0] += 1
            print("  ✗ " + name)

    T = Path(tempfile.mkdtemp(prefix="demrun_"))
    try:
        root, runs, up = T / "root", T / "runs", T / "up"
        (root / "litdb" / "papers").mkdir(parents=True)
        up.mkdir()
        q = {"N-1": {"nn": "401", "pdf": "p1.pdf", "si": ["p1_si.pdf"]}, "N-2": {"nn": "402", "pdf": "p2.pdf", "si": None},
             "N-3": {"nn": "", "pdf": "p3.pdf"}, "N-4": {"nn": "404", "pdf": "hot.pdf"}, "N-5": {"nn": "405", "pdf": "broken.pdf"},
             "N-6": {"nn": "406", "pdf": "p6.pdf"}, "N-7": {"nn": "407", "pdf": "p7.pdf"}, "N-8": {"nn": "408", "pdf": "p8.pdf", "si": ["p8_si.pdf"]}}
        (root / QUEUE).parent.mkdir(parents=True)
        (root / QUEUE).write_text(json.dumps(q, ensure_ascii=False), encoding="utf-8")
        fz = _fitz()
        texts = {"p1.pdf": "Main paper one.", "p1_si.pdf": "Supporting information.", "p2.pdf": "Paper two, Cui et al.",
                 "p3.pdf": "Paper three.", "p6.pdf": "Paper six.", "p7.pdf": "Paper seven.", "p8.pdf": "Paper eight.",
                 "hot.pdf": "MAY CONTAIN U.S. EXPORT-CONTROLLED DATA – PROPRIETARY"}
        for name, txt in texts.items():
            if fz is not None:
                d = fz.open()
                d.new_page().insert_text((72, 72), txt, fontsize=5, color=(0.95, 0.95, 0.95) if name == "hot.pdf" else (0, 0, 0))
                d.save(str(up / name))
                d.close()
            else:
                (up / name).write_bytes(b"%PDF-1.4\n")
        (up / "broken.pdf").write_bytes(b"")
        for slug, src in (("s1", "p1.pdf"), ("s2", "p2.pdf"), ("s3", "p3.pdf"), ("s4", "hot.pdf"), ("s5", "broken.pdf"),
                          ("s6a", "p6.pdf"), ("s6b", "p6.pdf"), ("s8", "p8.pdf")):
            fd = root / "litdb" / "figures" / slug
            fd.mkdir(parents=True)
            (fd / "figures.json").write_text(json.dumps({"slug": slug, "sources": ["litdb/inbox/" + src],
                                                         "figures": [{"file": "fig_1.png", "src": src}]}), encoding="utf-8")
        fake = T / "fakehelper.py"
        fake.write_text(FAKE_HELPER, encoding="utf-8")
        base_env = {"PATH": os.environ.get("PATH", ""), "OPENAI_API_KEY": "x"}

        def reset():
            for p in runs.glob("*"):
                p.unlink()

        def calls():
            f = runs / "calls.log"
            return [json.loads(ln) for ln in f.read_text(encoding="utf-8").splitlines()] if f.is_file() else []

        def R(items, *opts, env=None, **fake_env):
            e = dict(base_env)
            e.update(env or {})
            e.update({k: str(v) for k, v in fake_env.items()})
            argv = list(items) + ["--root", str(root), "--runs", str(runs), "--uploads", str(up), "--helper", str(fake)] + list(opts)
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                    rc = main(argv, env=e)
            except Exception as ex:                                     # 시험 안에서 터지면 그 시험만 빨간불
                rc = "EXC %s: %s" % (type(ex).__name__, ex)
            return rc, buf.getvalue()

        real = lambda: [c["slug"] for c in calls() if c["mode"] == "run"]
        dry = lambda: [c["slug"] for c in calls() if c["mode"] == "dry"]
        rows = lambda: read_costs(runs / "openai_costs.tsv")
        U = "USAGE|300|50|200|80|completed|resp_{slug}|new"
        # ① 브레이크 없음 → 1 편만 (MAX 5 여도)
        reset()
        rc, out = R(["N-1", "N-2"], "--max", "5", FAKE_USAGE=U)
        chk("브레이크 없음: MAX 5 여도 1 편만 (둘째는 어림도 안 함)", rc == 0 and real() == ["s1"] and dry() == ["s1"] and "1 편만" in out)
        # ② TOKCAP 넉넉 → 두 편 다 · 편마다 어림 먼저
        reset()
        rc, out = R(["N-1", "N-2"], "--tokcap", "1000000", FAKE_USAGE=U)
        chk("TOKCAP 넉넉: 두 편 다 · 편마다 어림 (dry) 뒤 실행", rc == 0 and real() == ["s1", "s2"]
            and [c["mode"] for c in calls()] == ["dry", "run", "dry", "run"])
        chk("비용 기록: 8 칸 · slug · 입력 · 캐시 · 출력 · rc · 추론 · 응답 id", [r for r in rows()] == [
            ["s1", "300", "50", "200", "0", "", "80", "resp_s1"], ["s2", "300", "50", "200", "0", "", "80", "resp_s2"]])
        a1 = next(c["args"] for c in calls() if c["mode"] == "run" and c["slug"] == "s1")
        chk("도우미 인자: --profile dem · --n · --nn · --slug · --figures-dir · --pdf 본문 + SI · --max-output · --fresh 없음",
            a1[:3] == ["run", "--profile", "dem"] and a1[a1.index("--n") + 1] == "N-1" and a1[a1.index("--nn") + 1] == "401"
            and a1[a1.index("--slug") + 1] == "s1" and a1[a1.index("--figures-dir") + 1] == str(root / "litdb" / "figures" / "s1")
            and [a1[i + 1] for i, x in enumerate(a1) if x == "--pdf"] == [str(up / "p1.pdf"), str(up / "p1_si.pdf")]
            and a1[a1.index("--max-output") + 1] == "100000" and "--fresh" not in a1 and "--dry" not in a1)
        # ③ 토큰 브레이크: 최악 (어림 + 출력 상한) 이 남은 TOKCAP 보다 크면 시작하지 않는다 · 같으면 시작
        reset()
        rc, out = R(["N-1", "N-2"], "--tokcap", "1099", "--max-output", "500", FAKE_EST=100, FAKE_USAGE=U)
        chk("토큰 브레이크: 남은 599 < 최악 600 → 둘째 시작 안 함 (어림은 함)", rc == 0 and real() == ["s1"] and dry() == ["s1", "s2"]
            and "토큰 브레이크" in out)
        reset()
        rc, out = R(["N-1", "N-2"], "--tokcap", "1100", "--max-output", "500", FAKE_EST=100, FAKE_USAGE=U)
        chk("토큰 브레이크 경계: 남은 600 = 최악 600 → 시작 (음성)", rc == 0 and real() == ["s1", "s2"])
        reset()
        rc, out = R(["N-1"], "--tokcap", "599", "--max-output", "500", FAKE_EST=100, FAKE_USAGE=U)
        chk("토큰 브레이크: 첫 편부터 최악 600 > 599 → 아무것도 안 보냄", rc == 0 and real() == [] and "토큰 브레이크" in out)
        # ④ 달러 브레이크: 쓴 돈 + 이 편 최악 > CAP_USD → 시작하지 않는다 · 달러 칸 기록
        reset()
        rc, out = R(["N-1", "N-2"], "--price-in", "1000", "--price-out", "1000", "--cap-usd", "1.0", "--max-output", "500",
                    FAKE_EST=100, FAKE_USAGE="USAGE|300|0|200|80|completed|resp_{slug}|new")
        chk("달러 브레이크: 남은 $0.5 < 최악 $0.6 → 둘째 시작 안 함 · 달러 칸 0.5000", rc == 0 and real() == ["s1"]
            and "달러 브레이크" in out and rows()[0][5] == "0.5000")
        reset()
        rc, out = R(["N-1", "N-2"], "--price-in", "1000", "--price-out", "1000", "--cap-usd", "2.0", "--max-output", "500",
                    FAKE_EST=100, FAKE_USAGE="USAGE|300|0|200|80|completed|resp_{slug}|new")
        chk("달러 브레이크: 한도 넉넉하면 두 편 다 (음성)", rc == 0 and real() == ["s1", "s2"])
        # ⑤ 편수 상한 (브레이크 있음)
        reset()
        rc, out = R(["N-1", "N-2"], "--tokcap", "1000000", "--max", "1", FAKE_USAGE=U)
        chk("--max 1: 브레이크가 있어도 1 편", rc == 0 and real() == ["s1"] and "편수 상한" in out)
        # ⑥ rc 가 0 이 아니면 바로 멈춤 · 그 편 비용은 적는다
        reset()
        rc, out = R(["N-1", "N-2"], "--tokcap", "1000000", FAKE_RC=6, FAKE_USAGE=U)
        chk("rc 6: 바로 멈춤 (둘째 안 부름) · 실행기 rc 6 · 비용 줄 rc 칸 6", rc == 6 and real() == ["s1"] and dry() == ["s1"]
            and rows() and rows()[0][4] == "6")
        reset()
        rc, out = R(["N-1", "N-2"], "--tokcap", "1000000", FAKE_RC=4, FAKE_NOSTATE=1)
        chk("rc 4 (생성 거절 · USAGE 없음): 멈춤 · 비용 줄 없음 (음성)", rc == 4 and real() == ["s1"] and rows() == [])
        # ⑦ 이어 기다림: state 가 있으면 어림 · 브레이크 생략 (새 청구 없음) · 같은 응답 id 는 한 번만
        reset()
        rc, out = R(["N-1"], "--tokcap", "1000000", FAKE_USAGE=U)
        rc, out = R(["N-1"], "--tokcap", "1", FAKE_USAGE=U.replace("|new", "|resumed"))
        chk("이어 기다림: state 있으면 TOKCAP 1 이어도 부름 · 어림 없음 · 같은 응답 id 두 번 안 적음", rc == 0
            and [c["mode"] for c in calls()] == ["dry", "run", "run"] and len(rows()) == 1 and "이어서" in out)
        rc, out = R(["N-1"], "--tokcap", "1000000", "--fresh", FAKE_USAGE=U.replace("resp_{slug}", "resp2_{slug}"))
        chk("--fresh: 사람이 줄 때만 넘긴다 · state 있어도 어림 · 브레이크 다시 · 새 응답은 새 줄", rc == 0
            and calls()[-1]["mode"] == "run" and "--fresh" in calls()[-1]["args"] and calls()[-2]["mode"] == "dry"
            and "--fresh" not in calls()[-2]["args"] and len(rows()) == 2 and not any("--fresh" in c["args"] for c in calls()[:3]))
        # ⑧ 토큰 못 읽음 (rc 9) → ? 기록 · 멈춤 · 다음 실행은 브레이크를 못 믿어 안 보냄
        reset()
        rc, out = R(["N-1", "N-2"], "--tokcap", "1000000", FAKE_RC=9, FAKE_USAGE="USAGE_UNKNOWN|completed|resp_u")
        chk("rc 9: ? 로 적고 멈춤", rc == 9 and rows() == [["s1", "?", "?", "?", "9", "", "?", "resp_u"]] and real() == ["s1"])
        rc, out = R(["N-2"], "--tokcap", "1000000", FAKE_USAGE=U)
        chk("모르는 줄이 있으면 새로 안 보냄 (브레이크 못 믿음)", rc == 0 and real() == ["s1"] and "모르는 줄" in out)
        # ⑨ 배포 제한 표지: 걸리면 보류 (도우미 안 부름 · hold.txt) · 다음 편은 간다 · 검사를 못 하면 8
        if fz is not None:
            reset()
            rc, out = R(["N-4", "N-2"], "--tokcap", "1000000", FAKE_USAGE=U)
            chk("표지 있는 편: 보류 · hold.txt · 도우미 안 부름 · 다음 편은 감", rc == 0 and (runs / "openai_s4.hold.txt").is_file()
                and "s4" not in real() + dry() and real() == ["s2"])
            reset()
            rc, out = R(["N-5", "N-2"], "--tokcap", "1000000", FAKE_USAGE=U)
            chk("열 수 없는 PDF: 검사 못 함 → rc 8 · 아무것도 안 부름 (음성)", rc == 8 and calls() == [])
            reset()
            rc, out = R(["N-4"], "--tokcap", "1000000", "--no-mark-check", FAKE_USAGE=U)
            chk("--no-mark-check: 사람이 준 때만 건너뜀", rc == 0 and real() == ["s4"])
            for name, txt, want in (("hot", "MAY CONTAIN U.S. EXPORT-CONTROLLED DATA – PROPRIETARY", 0),
                                    ("cold", "Approved for public release; distribution is unlimited.", 1),
                                    ("cui", "Yuhan Wu, Lang Huang & Guanglei Cui, Qingdao", 1),
                                    ("jpl", "This document has been reviewed and determined not to contain export controlled technical data.", 1),
                                    ("cuiup", "This is CUI material.", 0)):
                d = fz.open()
                d.new_page().insert_text((72, 72), txt, fontsize=5)
                d.save(str(T / ("%s.pdf" % name)))
                d.close()
                chk("표지 정규식 (marks 그대로): %s → %d" % (name, want), marks([str(T / ("%s.pdf" % name))])[0] == want)
        else:
            print("  (PyMuPDF 없음 — 표지 검사 시험 건너뜀 · 실제 실행은 이때 멈춘다)")
            bad[0] += 1
        # ⑩ 이미 있는 카드는 건너뜀 · 입력 문제는 돈 쓰기 전에 rc 2 (아무것도 안 부름)
        reset()
        (root / "litdb" / "papers" / "s2.md").write_text("x", encoding="utf-8")
        rc, out = R(["N-2"], "--tokcap", "1000000", FAKE_USAGE=U)
        chk("카드가 이미 있으면 건너뜀 (도우미 안 부름)", rc == 0 and calls() == [] and "건너뜀" in out)
        (root / "litdb" / "papers" / "s2.md").unlink()
        for name, items, msg in (("queue 에 없는 N", ["N-99"], "queue.json 에 N-99"),
                                 ("NN 빈칸", ["N-3"], "정독 NN 이 없다"),
                                 ("SI 없음", ["N-8"], "p8_si.pdf"),
                                 ("크롭 폴더 없음 (slug 못 찾음)", ["N-7"], "못 찾았다"),
                                 ("크롭 폴더가 둘 (slug 못 정함)", ["N-6"], "하나로 못 정했다"),
                                 ("준 slug 의 크롭 폴더 없음", ["N-1=nofolder"], "크롭 폴더가 없다"),
                                 ("N 꼴 아님", ["N-1:abc"], "N 꼴이 아니다"),
                                 ("한 번에 같은 NN", ["N-1", "N-2:401"], "같다"),
                                 ("뒤 편 입력 문제 → 앞 편도 안 보냄", ["N-1", "N-99"], "queue.json 에 N-99")):
            reset()
            rc, out = R(items, "--tokcap", "1000000", FAKE_USAGE=U)
            chk("입력 음성 %s: rc 2 · 아무것도 안 부름" % name, rc == 2 and calls() == [] and msg in out)
        reset()
        rc, out = R(["N-3:403", "N-6=s6a"], "--tokcap", "1000000", FAKE_USAGE=U)
        chk("N-3:403 (NN 줌) · N-6=s6a (slug 줌) → 넘김", rc == 0 and real() == ["s3", "s6a"]
            and calls()[1]["args"][calls()[1]["args"].index("--nn") + 1] == "403")
        reset()
        (root / "litdb" / "_curation" / "reading").mkdir(parents=True, exist_ok=True)
        (root / "litdb" / "_curation" / "reading" / "batch_401_findings.md").write_text("x", encoding="utf-8")
        rc, out = R(["N-1"], "--tokcap", "1000000", FAKE_USAGE=U)
        chk("정독 출력이 이미 있으면 rc 2 · 안 부름", rc == 2 and calls() == [] and "batch_401_findings.md" in out)
        (root / "litdb" / "_curation" / "reading" / "batch_401_findings.md").unlink()
        # ⑪ 키 없음 → 3 · 어림 실패 → 멈춤 · DRY
        reset()
        rc, out = R(["N-1"], "--tokcap", "1000000", env={"OPENAI_API_KEY": ""}, FAKE_USAGE=U)
        chk("키 없음: rc 3 · 아무것도 안 부름 (음성)", rc == 3 and calls() == [])
        reset()
        rc, out = R(["N-1"], "--tokcap", "1000000", FAKE_EST="none", FAKE_USAGE=U)
        chk("어림 줄 없음: 멈춤 rc 2 · 실제 호출 없음", rc == 2 and real() == [] and "EST_INPUT" in out)
        reset()
        rc, out = R(["N-1"], "--tokcap", "1000000", FAKE_DRY_RC=2, FAKE_USAGE=U)
        chk("어림 rc 2: 멈춤 · 실제 호출 없음", rc == 2 and real() == [])
        reset()
        rc, out = R(["N-1", "N-2"], "--dry", env={"OPENAI_API_KEY": ""}, FAKE_USAGE=U)
        chk("DRY: 키 없이 · 브레이크 없어도 두 편 어림만 · 실제 호출 · 비용 없음", rc == 0 and dry() == ["s1", "s2"] and real() == []
            and rows() == [] and all("--dry" in c["args"] for c in calls()))
        reset()
        rc, out = R(["N-1"], "--price-in", "1", FAKE_USAGE=U)
        chk("가격은 PRICE_IN · PRICE_OUT 함께 (하나만 → rc 2)", rc == 2 and calls() == [])
        rc, out = R(["N-1"], "--tokcap", "-5", FAKE_USAGE=U)
        chk("TOKCAP 음수 → rc 2", rc == 2 and calls() == [])
    finally:
        shutil.rmtree(T, ignore_errors=True)
    print("selftest %d/%d" % (ok[0], ok[0] + bad[0]))
    return 0 if bad[0] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
