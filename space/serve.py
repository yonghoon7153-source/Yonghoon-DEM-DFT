#!/usr/bin/env python3
"""serve.py — 우주배터리 독립 웹앱을 자기 포트로 띄운다 (DFT 웹앱과 따로 · 표준 라이브러리만).

  python3 space/serve.py                    # http://127.0.0.1:5300
  python3 space/serve.py --port 5310        # 다른 포트
  python3 space/serve.py --host 0.0.0.0     # 같은 망의 다른 PC 에서도 보이게 (공개 여부는 사용자가 정한다)
  python3 space/serve.py --selftest         # 양성 + 음성 (폴더 밖 경로 거부 · 없는 파일 404)

index.html 은 claude.ai 공유 페이지 규약대로 <!doctype>·<head>·<body> 없이 쓴 조각이다.
공유 페이지는 올릴 때 껍데기를 씌워 주고, 이 서버는 같은 껍데기를 여기서 씌운다 — 원본은 한 파일이다.

⛔ 이 서버가 못 하는 것
  · 데이터를 다시 만들지 않는다 — atlas.json 은 tools/space/build_atlas.py 가 만든다 (repo 에서 돌린다).
  · 인증 · HTTPS 가 없다. 바깥에 열 때는 앞단 (역방향 프록시 등) 을 따로 둔다.
  · 이 폴더 (space/) 밖 파일은 내주지 않는다.
"""
import argparse
import http.server
import json
import socketserver
import sys
import threading
import urllib.error
import urllib.request
from functools import partial
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHELL = ('<!doctype html><html lang="ko"><head><meta charset="utf-8">'
         '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
         '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}'
         'body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style></head><body>\n{body}\n</body></html>\n')


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(HERE), **k)

    def do_GET(self):
        path = self.path.split("?", 1)[0].split("#", 1)[0]
        if path in ("/", "/index.html"):
            body = SHELL.replace("{body}", (HERE / "index.html").read_text(encoding="utf-8")).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            self.wfile.write(body)
            return
        target = (HERE / path.lstrip("/")).resolve()
        if HERE not in target.parents and target != HERE:
            self.send_error(404, "outside space/")
            return
        if target.name in ("serve.py",) or target.suffix in (".py",):
            self.send_error(404)
            return
        super().do_GET()

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.log_date_time_string(), fmt % args))


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def selftest() -> int:
    srv = Server(("127.0.0.1", 0), Handler)
    port = srv.server_address[1]
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    ok = fail = 0

    def get(p):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}{p}", timeout=10) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, b""

    def check(name, cond):
        nonlocal ok, fail
        ok, fail = (ok + 1, fail) if cond else (ok, fail + 1)
        if not cond:
            print("  ✗", name)

    st, body = get("/")
    check("/ 200 · 껍데기 · 제목", st == 200 and body.startswith(b"<!doctype html>") and "<title>우주배터리</title>".encode() in body)
    st, body = get("/data/atlas.json")
    try:
        d = json.loads(body)
        check("atlas.json 200 · 시나리오 다섯", st == 200 and len(d.get("scenarios", [])) == 5)
    except ValueError:
        check("atlas.json 이 JSON 이다", False)
    check("폴더 밖 경로는 404", get("/../CLAUDE.md")[0] == 404 and get("/%2e%2e/CLAUDE.md")[0] == 404)
    check("py 파일은 안 내준다", get("/serve.py")[0] == 404)
    check("없는 파일 404", get("/nope.txt")[0] == 404)
    srv.shutdown()
    print(f"selftest {ok}/{ok + fail}")
    return 0 if fail == 0 else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=5300)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    if not (HERE / "data/atlas.json").exists():
        print("⚠ space/data/atlas.json 이 없다 — repo 에서 먼저: python3 tools/space/build_atlas.py")
    with Server((a.host, a.port), Handler) as srv:
        print(f"우주배터리 → http://{a.host}:{a.port}  (끄기: Ctrl-C)")
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
