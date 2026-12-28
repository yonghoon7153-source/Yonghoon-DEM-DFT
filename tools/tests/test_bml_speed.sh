#!/usr/bin/env bash
#
# `bml speed` — 느린 것이 망인가, 서버인가, 이 PC 의 브라우저인가.
#
# 셋은 화면에서 똑같이 "느리다" 로 보이는데 고칠 곳이 다르다.  그래서 틀린
# 쪽을 짚는 것이 아무 말도 안 하는 것보다 나쁘다 — 사람은 하루를 공유기에 쓴다.
# 가짜 서버를 실제로 느리게 만들어 놓고, 느린 쪽을 짚는지 본다.
#
# 사용: bash tools/tests/test_bml_speed.sh     (실패 0 이면 exit 0)

set -uo pipefail

HERE="$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BML="$HERE/../bml"

pass=0
fail=0
check() {
  local what="$1" got="$2" want="$3"
  if [ "$got" = "$want" ]; then
    pass=$((pass + 1)); printf '  ok   %s\n' "$what"
  else
    fail=$((fail + 1)); printf '  FAIL %s\n           얻음: %s\n           기대: %s\n' "$what" "$got" "$want"
  fi
}
has() {
  case "$2" in
    *"$3"*) pass=$((pass + 1)); printf '  ok   %s\n' "$1" ;;
    *) fail=$((fail + 1)); printf '  FAIL %s\n           "%s" 가 없습니다\n%s\n' "$1" "$3" "$2" ;;
  esac
}
hasnt() {
  case "$2" in
    *"$3"*) fail=$((fail + 1)); printf '  FAIL %s\n           "%s" 가 있습니다\n%s\n' "$1" "$3" "$2" ;;
    *) pass=$((pass + 1)); printf '  ok   %s\n' "$1" ;;
  esac
}

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"; [ -n "${SERVER_PID:-}" ] && kill "$SERVER_PID" 2>/dev/null' EXIT

BML_SOURCE_ONLY=1 . "$BML"
unset WORKBENCH_PASSWORD WORKBENCH_SERVER_TUNNEL
SERVER=""
REPO="$TMP/repo"; RUN_DIR="$REPO/.bml"; mkdir -p "$RUN_DIR"
export TMPDIR="$TMP/tmp"; mkdir -p "$TMPDIR"      # 쿠키가 남는지 보려고 따로 둔다

# 워크벤치 흉내: 문, 화면 파일, 대시보드.  느리게 만드는 값은 파일로 건넨다.
python3 - "$TMP" >/dev/null 2>&1 <<'PYSRV' &
import http.server, os, sys, time, urllib.parse
root = sys.argv[1]

def knob(name, default):
    try:
        with open(os.path.join(root, name)) as fh:
            return fh.read().strip()
    except OSError:
        return default

class Workbench(http.server.BaseHTTPRequestHandler):
    def _send(self, code, body, kind="application/json", headers=(), slow=False):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        for name, value in headers:
            self.send_header(name, value)
        self.end_headers()
        if not slow:
            self.wfile.write(body)
            return
        for at in range(0, len(body), len(body) // 5):      # 좁은 망
            self.wfile.write(body[at:at + len(body) // 5]); self.wfile.flush()
            time.sleep(0.2)

    def _open(self):
        return not knob("password", "") or "gate=in" in (self.headers.get("Cookie") or "")

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/api/health":
            return self._send(200, b'{"status":"ok","instance":"abc"}')
        if not self._open():
            return self._send(401, b'{"detail":"x"}')
        if path == "/api/revision":
            return self._send(200, ('{"revision":5,"served_commit":"%s"}' % knob("served", "")).encode())
        if path == "/api/dashboard":
            time.sleep(float(knob("dashboard", "0")))
            once = os.path.join(root, "queued")             # 밀린 일은 한 번 기다리면 풀린다
            if os.path.exists(once):
                os.remove(once)
                time.sleep(1.5)
            return self._send(200, b"[" + b"1," * 5000 + b"1]")
        if path == "/assets/index-Abcdef12.js":
            return self._send(200, b"x" * 500_000, "text/javascript", slow=knob("narrow", "") == "yes")
        return self._send(200, b'<script type="module" src="/assets/index-Abcdef12.js"></script>', "text/html")

    def do_POST(self):
        form = urllib.parse.parse_qs(self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode())
        if form.get("password") == [knob("password", "")]:
            return self._send(303, b"", headers=[("Location", "/"), ("Set-Cookie", "gate=in; Path=/")])
        return self._send(401, b"no")

    def log_message(self, *args):
        pass

srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Workbench)
with open(os.path.join(root, "port.tmp"), "w") as fh:
    fh.write(str(srv.server_address[1]))
os.rename(os.path.join(root, "port.tmp"), os.path.join(root, "port"))
srv.serve_forever()
PYSRV
SERVER_PID=$!
for _ in $(seq 1 50); do [ -s "$TMP/port" ] && break; sleep 0.1; done
[ -s "$TMP/port" ] || { printf '  FAIL 시험용 서버를 못 띄웠다\n'; exit 1; }
LIVE="http://127.0.0.1:$(cat "$TMP/port")"
# 이 시험의 "이 기계" 는 서버가 아니라 동료 PC 다.
URL="http://127.0.0.1:1"

# 명령 하나를 통째로 돌린다.  서브셸이라 그 안의 trap·변수가 여기 남지 않는다.
speed() { ( cmd_speed "$@" ) 2>&1 </dev/null; }

echo "망도 서버도 빠르면 남는 것은 이 PC 다"
SERVER="$LIVE"
out="$(speed)"; rc=$?
check "잰 것은 성공이다"                  "$rc" "0"
has   "어디를 쟀는지 적는다"              "$out" "$LIVE"
has   "연결 시간을 적는다"                "$out" "연결"
has   "화면 파일의 크기를 적는다"         "$out" "488 KB"
has   "대시보드를 적는다"                 "$out" "대시보드"
has   "이 PC 의 브라우저 쪽을 짚는다"     "$out" "이 PC 의 브라우저"
hasnt "망을 탓하지 않는다"                "$out" "망이 느립니다"
hasnt "서버를 탓하지 않는다"              "$out" "서버 계산이 느립니다"

echo
echo "서버가 느리면 서버를 짚는다"
echo 1.7 > "$TMP/dashboard"
out="$(speed)"
has   "서버 계산이 느리다고 한다"         "$out" "서버 계산이 느립니다"
has   "서버 PC 에서도 재 보라고 한다"     "$out" "중추 서버 PC 에서도"
hasnt "망을 탓하지 않는다"                "$out" "망이 느립니다"
hasnt "이 PC 를 탓하지 않는다"            "$out" "이 PC 의 브라우저"
rm "$TMP/dashboard"

echo
echo "처음 한 번이 아주 길었으면 서버가 밀려 있던 것이지 이 PC 탓이 아니다"
SPEED_STUCK_MS=1000
touch "$TMP/queued"
out="$(speed)"
has   "일이 밀려 있었다고 한다"           "$out" "서버에 일이 밀려 있었습니다"
has   "얼마나 걸렸는지 적는다"            "$out" "1.5 초"
hasnt "이 PC 를 탓하지 않는다"            "$out" "이 PC 의 브라우저"
hasnt "지금 느린 것은 아니라고 본다"      "$out" "서버 계산이 느립니다"
has   "다시 재면 풀려 있다"               "$(speed)" "이 PC 의 브라우저"

echo
echo "망이 좁으면 망을 짚는다"
echo yes > "$TMP/narrow"
out="$(speed)"
has   "망이 느리다고 한다"                "$out" "망이 느립니다"
hasnt "서버를 탓하지 않는다"              "$out" "서버 계산이 느립니다"
hasnt "랩 안 주소면 bmlin 을 권하지 않는다" "$out" "bmlin"
WORKBENCH_SERVER_TUNNEL="$LIVE"
has   "밖 주소로 붙어 있으면 bmlin 을 권한다" "$(speed)" "bmlin"
unset WORKBENCH_SERVER_TUNNEL
rm "$TMP/narrow"

echo
echo "문이 있을 때"
echo 'lab secret&=%7' > "$TMP/password"
out="$(speed)"; rc=$?
check "암호가 없어도 멈춰 서지 않는다"    "$rc" "0"
has   "연결은 잰다"                       "$out" "연결"
has   "못 잰 것이 무엇인지 말한다"        "$out" "암호가 없어 연결만 쟀습니다"
hasnt "안 잰 것으로 판정하지 않는다"      "$out" "이 PC 의 브라우저"
WORKBENCH_PASSWORD='lab secret&=%7'
out="$(speed)"
has   "적어 둔 암호로 들어가 끝까지 잰다" "$out" "이 PC 의 브라우저"
hasnt "암호를 화면에 찍지 않는다"         "$out" "lab secret"
WORKBENCH_PASSWORD='wrong one'
has   "틀린 암호면 그렇다고 한다"         "$(speed)" "암호가 다릅니다"
unset WORKBENCH_PASSWORD
check "쿠키를 남기지 않는다"              "$(find "$TMPDIR" -type f | wc -l | tr -d ' ')" "0"
rm "$TMP/password"

echo
echo "서버가 옛 코드면 말한다"
git -C "$REPO" init -q && git -C "$REPO" config user.email t@t && git -C "$REPO" config user.name t
commit() { mkdir -p "$REPO/$(dirname "$1")"; echo "$2" > "$REPO/$1"; git -C "$REPO" add "$1"; git -C "$REPO" commit -qm "$2"; }
commit apps/a.py one;  git -C "$REPO" rev-parse HEAD > "$TMP/served"
hasnt "같은 코드면 조용하다"              "$(speed)" "옛 코드"
commit docs/log.md two
hasnt "문서만 바뀌었으면 조용하다"        "$(speed)" "옛 코드"
commit apps/a.py three
out="$(speed)"
has   "화면을 바꾼 커밋이 있으면 말한다"  "$out" "서버가 옛 코드입니다"
has   "고치는 명령을 준다"                "$out" "bml"
echo 0123456789abcdef0123456789abcdef01234567 > "$TMP/served"
hasnt "모르는 커밋이면 단정하지 않는다"   "$(speed)" "옛 코드"
rm "$TMP/served"

echo
echo "주소"
SERVER=""
has   "주소를 주면 그것을 잰다"           "$(speed "$LIVE")" "이 PC 의 브라우저"
SERVER="http://127.0.0.1:1"
out="$(WORKBENCH_WAIT=1 speed)"; rc=$?
check "못 닿으면 실패로 끝난다"           "$rc" "1"
has   "못 닿았다고 말한다"                "$out" "응답하지 않습니다"

echo
printf '%d 통과, %d 실패\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
