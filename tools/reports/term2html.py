#!/usr/bin/env python3
"""term2html.py — 터미널 출력 텍스트를 '터미널처럼 보이는' HTML 한 장으로 바꾼다 (월별 증빙 캡처용).

왜: 터미널에는 스크롤 캡처가 없어서 긴 출력 (증빙 결과지 · `last` 접속 기록) 을 여러 장으로 찍어야 했다 (9 월 4 · 5 번 PDF).
    HTML 한 장으로 만들면 브라우저에서 ① 전체 페이지 캡처 (Chrome/Edge: F12 → Ctrl+Shift+P → 'Capture full size screenshot')
    ② 인쇄 → 'PDF로 저장' (배경 그래픽 켬) 으로 한 번에 나온다.

    bash tools/reports/gabia_october_evidence.sh > ~/evid/evidence_2026_10.txt 2>&1
    python3 tools/reports/term2html.py ~/evid/evidence_2026_10.txt --cmd "bash tools/reports/gabia_october_evidence.sh" -o ~/evid/evidence_2026_10.html
    python3 tools/reports/term2html.py --selftest
    # 2026-12-01 — 10 월 4 번 PDF 꼴 (Windows 터미널 검정 · A4 가로) 로 바로 PDF 까지 (붙여 받은 출력을 고치지 않고 그대로):
    python3 tools/reports/term2html.py last_2026_11.txt --theme win -o last_2026_11.html --pdf last_2026_11.pdf

모양: Ubuntu 기본 터미널 색 (배경 #300a24 · 글자 흰색 · 고정폭) — 9 월 캡처와 같은 색. 글꼴은 보는 쪽 (Windows) 글꼴을 쓴다
(한글은 브라우저가 맑은 고딕 등으로 채운다). --cmd 를 주면 맨 위에 프롬프트 줄을, 맨 아래에 만든 시각 · 원문 sha256 · 줄 수를 단다.

--theme win = 10 월 캡처 색 (흰 쪽 위 검정 상자 #0c0c0c · 글자 #cccccc · 프롬프트 색 없음). 인쇄 · PDF 에서는 긴 줄을 접는다
(화면에서는 터미널처럼 안 접는다). --pdf 는 node + playwright (chromium) 가 있는 곳에서만 된다 — 없으면 HTML 만 쓰고 rc 3.

⛔ 못 하는 것: 색 코드 (ANSI) 를 색으로 바꾸지 않는다 — 지운다 (우리 증빙 스크립트는 색을 안 쓴다) · 원문을 고치거나 거르지 않는다
   (무엇을 찍을지는 원래 명령이 정한다) · 빈 입력은 거부한다 (빈 캡처는 거의 항상 실수다) ·
   화면 캡처 (이미지) 를 만들지 않는다 — PDF 의 글자는 고를 수 있는 글자다 (원문 그대로임을 sha256 으로 대조할 수 있다).
"""
import argparse
import shutil
import subprocess
import tempfile
import datetime as dt
import hashlib
import html
import os
import re
import socket
import sys

ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
CSS = ("body{background:#300a24;color:#ffffff;margin:0;padding:18px 22px}"
       "pre{margin:0;white-space:pre;font:14px/1.28 'Ubuntu Mono','DejaVu Sans Mono','D2Coding',Consolas,'Malgun Gothic',monospace}"
       ".p{color:#8ae234;font-weight:bold}.d{color:#729fcf;font-weight:bold}.f{color:#ad7fa8}")
# 10 월 4 번 PDF (Windows 터미널 캡처) 꼴 — 흰 쪽 위 검정 상자
CSS_WIN = ("body{background:#ffffff;margin:0;padding:0}"
           "pre{margin:0;padding:10px 14px;background:#0c0c0c;color:#cccccc;white-space:pre;"
           "font:13px/1.3 'Cascadia Mono',Consolas,'D2Coding','DejaVu Sans Mono','Malgun Gothic',monospace}"
           ".p,.d,.f{color:#cccccc;font-weight:normal}")
THEMES = {"ubuntu": CSS, "win": CSS_WIN}
# 인쇄 · PDF — 긴 줄 (명령 줄) 이 잘리지 않게 접는다 · 검정 상자는 쪽마다 이어진다
PRINT_CSS = ("@media print{pre{white-space:pre-wrap;overflow-wrap:anywhere;"
             "-webkit-print-color-adjust:exact;print-color-adjust:exact;box-decoration-break:clone}}")


def render(text, cmd=None, host=None, user="root", cwd="~", when=None, theme="ubuntu", source=None, print_px=None):
    if theme not in THEMES:
        raise ValueError(f"모르는 theme '{theme}' — {' · '.join(THEMES)}")
    if not text.strip():
        raise ValueError("빈 입력 — 캡처가 비었다 (명령이 실패했거나 출력이 다른 곳으로 갔다)")
    text = ANSI.sub("", text.replace("\r\n", "\n"))
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    lines = text.rstrip("\n").split("\n")
    here = socket.gethostname()                 # 꼬리 줄 = 실제로 그린 기계 (--host 는 프롬프트에만 · 2026-12-01)
    host = host or here
    when = when or dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S %Z").strip()
    body = []
    if cmd:
        body.append(f'<span class="p">{html.escape(user)}@{html.escape(host)}</span>:<span class="d">{html.escape(cwd)}</span># {html.escape(cmd)}')
    body += [html.escape(ln) for ln in lines]
    if cmd:
        body.append(f'<span class="f">— {len(lines)} lines · sha256 {sha[:16]} · rendered {html.escape(when)} on {html.escape(here)}'
                    + (f' · source {html.escape(source)}' if source else '') + '</span>')
    title = html.escape(cmd or "terminal output")
    return (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{title}</title>'
            f'<style>{THEMES[theme]}{PRINT_CSS}' + (f'@media print{{pre{{font-size:{float(print_px):g}px}}}}' if print_px else '')
            + '</style></head><body><pre>' + "\n".join(body) + "</pre></body></html>\n"), len(lines), sha


_PDF_JS = r'''
const { chromium } = require('playwright');
(async () => {
  const [, , html, pdf, orient] = process.argv;   // argv = [node, 이 스크립트, html, pdf, landscape|portrait]
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + html, { waitUntil: 'load' });
  await p.pdf({ path: pdf, format: 'A4', landscape: orient !== 'portrait', printBackground: true,
                margin: { top: '12mm', bottom: '12mm', left: '10mm', right: '10mm' } });
  await b.close();
})().catch((e) => { console.error(String(e)); process.exit(1); });
'''


def to_pdf(html_path, pdf_path, page="landscape"):
    """HTML → PDF (A4 · 가로 기본 · 배경 인쇄). node + playwright 가 없으면 RuntimeError."""
    if page not in ("landscape", "portrait"):
        raise RuntimeError(f"page 는 landscape · portrait 만: {page}")
    if not os.path.isfile(html_path):
        raise RuntimeError(f"HTML 이 없다: {html_path}")
    if os.path.abspath(html_path) == os.path.abspath(pdf_path):
        raise RuntimeError("PDF 경로가 HTML 경로와 같다 — HTML 을 덮어쓴다")
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
        f.write(_PDF_JS); js = f.name
    try:
        r = subprocess.run(["node", js, os.path.abspath(html_path), os.path.abspath(pdf_path), page],
                           capture_output=True, text=True, timeout=180)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise RuntimeError(f"node 를 못 돌렸다: {e}")
    finally:
        os.unlink(js)
    if r.returncode != 0 or not os.path.exists(pdf_path):
        raise RuntimeError("PDF 를 못 만들었다 (node + playwright 필요): " + (r.stderr or r.stdout).strip()[:300])
    return pdf_path


def _selftest():
    ok = bad = 0

    def ck(name, cond):
        nonlocal ok, bad
        print(("  ✓ " if cond else "  ✗ ") + name)
        ok, bad = ok + bool(cond), bad + (not cond)

    h, n, sha = render("a < b & c\n  두 칸 들여쓰기\n\x1b[1;32mgreen\x1b[0m\n", cmd="echo x", host="h1", when="T")
    ck("[양성] <, & 를 이스케이프한다", "a &lt; b &amp; c" in h)
    ck("[양성] 앞 공백 · 한글을 그대로 둔다", "\n  두 칸 들여쓰기\n" in h)
    ck("[양성] ANSI 색 코드는 지운다", "\x1b" not in h and "\ngreen\n" in h)
    ck("[양성] 줄 수 = 원문 줄 수 (3) · 꼬리에 sha256 앞 16 자", n == 3 and sha[:16] in h)
    ck("[양성] 프롬프트 줄 (user@host:~# 명령)", "root</span>" not in h and "root@h1</span>" in h and "# echo x" in h)
    ck("⛔[음성] --host 를 줘도 꼬리 줄은 실제로 그린 기계 이름 (남의 기계에서 그렸다고 쓰지 않는다)", f"on {socket.gethostname()}" in h and "on h1" not in h)
    hs, _, _ = render("x\n", cmd="echo x", host="h1", when="T", source="h1:~/x.txt")
    ck("[양성] --source 는 꼬리 줄에 붙는다", "source h1:~/x.txt" in hs)
    h2, _, _ = render("x\n")
    ck("[양성] --cmd 가 없으면 프롬프트 · 꼬리 줄을 달지 않는다", "lines · sha256" not in h2 and 'class="p"' not in h2)
    for nm, t in (("빈 문자열", ""), ("공백만", " \n\n\t\n")):
        try:
            render(t); refused = False
        except ValueError:
            refused = True
        ck(f"⛔[음성] {nm} 입력은 거부", refused)
    hw, _, _ = render("root     pts/9  " + "x" * 300 + "\n— 줄 수: 1\n", theme="win")
    ck("[양성] --theme win = 흰 쪽 위 검정 상자 (#0c0c0c · #cccccc)", "background:#0c0c0c" in hw and "color:#cccccc" in hw and "#300a24" not in hw)
    ck("[양성] 인쇄에서는 긴 줄을 접는다 (두 theme 다)", "pre-wrap" in hw and "pre-wrap" in h)
    try:
        render("x\n", theme="black"); refused = False
    except ValueError:
        refused = True
    ck("⛔[음성] 모르는 theme 은 거부", refused)
    hp9, _, _ = render("x\n", print_px=9)
    ck("[양성] --print-px 9 → 인쇄에서만 글자 9 px (화면 글자는 그대로)", "@media print{pre{font-size:9px}}" in hp9 and "font:14px" in hp9)
    d = tempfile.mkdtemp(prefix="t2h_")
    try:
        have = subprocess.run(["node", "-e", "require('playwright')"], capture_output=True, timeout=60).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        have = False
    if not have:   # 건너뜀은 도구가 없을 때만 — 도구가 있는데 PDF 가 안 나오면 실패다
        print("  · PDF 시험 건너뜀 (이 기계에 node + playwright 없음)")
    else:
        hp, pp = os.path.join(d, "t.html"), os.path.join(d, "t.pdf")
        open(hp, "w", encoding="utf-8").write(hw)
        try:
            to_pdf(hp, pp); head = open(pp, "rb").read(5)
        except RuntimeError as e:
            head = b""; print(f"    ({str(e)[:120]})")
        ck("[양성] --pdf → PDF 파일 (%PDF 머리) · HTML 은 그대로", head == b"%PDF-" and open(hp, encoding="utf-8").read() == hw)
        mb = lambda f: re.search(rb"/MediaBox\s*\[\s*0 0 ([\d.]+) ([\d.]+)", open(f, "rb").read())
        pp2 = os.path.join(d, "t2.pdf")
        try:
            to_pdf(hp, pp2, page="portrait"); m1, m2 = mb(pp), mb(pp2)
        except RuntimeError:
            m1 = m2 = None
        ck("[양성] 기본은 A4 가로 · --page portrait 는 A4 세로", bool(m1 and m2) and float(m1.group(1)) > float(m1.group(2)) and float(m2.group(1)) < float(m2.group(2)))
    d2 = tempfile.mkdtemp(prefix="t2h_neg_")
    gone, outp = os.path.join(d2, "none.html"), os.path.join(d2, "none.pdf")
    try:
        to_pdf(gone, outp); msg = ""
    except RuntimeError as e:
        msg = str(e)
    ck("⛔[음성] 없는 HTML 로는 PDF 를 만들지 않는다 (그 이유로 · 파일 0)", msg.startswith("HTML 이 없다") and os.listdir(d2) == [])
    same = os.path.join(d2, "same.html"); open(same, "w", encoding="utf-8").write(hw)
    try:
        to_pdf(same, same); msg = ""
    except RuntimeError as e:
        msg = str(e)
    ck("⛔[음성] PDF 경로 = HTML 경로면 거부 (HTML 그대로)", msg.startswith("PDF 경로가 HTML") and open(same, encoding="utf-8").read() == hw)
    for x in (d, d2):
        shutil.rmtree(x, ignore_errors=True)
    print(f"term2html selftest: ✓ {ok} · ✗ {bad}")
    return 0 if bad == 0 else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("src", nargs="?", help="텍스트 파일 (없으면 표준 입력)")
    ap.add_argument("-o", "--out", help="쓸 HTML (없으면 src 옆에 .html)")
    ap.add_argument("--cmd", help="맨 위 프롬프트 줄에 적을 명령 (주면 꼬리 줄도 단다)")
    ap.add_argument("--host", help="프롬프트의 호스트 이름 (기본 이 기계)")
    ap.add_argument("--cwd", default="~", help="프롬프트의 현재 폴더 (기본 ~)")
    ap.add_argument("--theme", default="ubuntu", choices=sorted(THEMES), help="ubuntu (9 월 캡처 색 · 기본) · win (10 월 4 번 PDF 꼴)")
    ap.add_argument("--source", help="꼬리 줄에 붙일 원문 출처 (예: kserver116-27:~/evid/x.txt) — 다른 기계에서 그릴 때")
    ap.add_argument("--pdf", help="HTML 을 쓴 뒤 이 경로에 PDF (A4) 도 만든다 — node + playwright 필요")
    ap.add_argument("--print-px", type=float, help="인쇄 · PDF 에서만 글자 크기 (px) — 세로 쪽에 긴 줄을 접지 않고 넣을 때 (5 번 = 9)")
    ap.add_argument("--page", default="landscape", choices=["landscape", "portrait"], help="PDF 쪽 방향 (4 번 = landscape · 5 번 = portrait)")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return _selftest()
    text = open(a.src, encoding="utf-8", errors="replace").read() if a.src else sys.stdin.read()
    out = a.out or ((os.path.splitext(a.src)[0] + ".html") if a.src else None)
    if not out:
        ap.error("표준 입력이면 -o 가 필요하다")
    try:
        page, n, sha = render(text, a.cmd, a.host, cwd=a.cwd, theme=a.theme, source=a.source, print_px=a.print_px)
    except ValueError as e:
        print(f"⛔ {e}", file=sys.stderr); return 2
    open(out, "w", encoding="utf-8").write(page)
    print(f"→ {out} · {n} 줄 · sha256 {sha[:16]}")
    if a.pdf:
        try:
            to_pdf(out, a.pdf, page=a.page)
        except RuntimeError as e:
            print(f"⛔ {e}", file=sys.stderr); return 3
        print(f"→ {a.pdf}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
