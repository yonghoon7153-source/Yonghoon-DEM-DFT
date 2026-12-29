#!/usr/bin/env bash
# ssh_login_status.sh [--selftest] — 이 서버에 비밀번호로 들어올 수 있나, 지난 30 일에 실제로 무엇으로 들어왔나를 보기만 한다. 아무것도 바꾸지 않는다.
#   주소 · 계정 · 기계 이름은 찍지 않는다 (들어온 곳은 '곳 1 · 곳 2' 로만 부른다) — 화면을 그대로 보내도 된다.
#   붙이는 줄:  git -C <저장소> fetch -q origin claude/friendly-meitner-lldvar && git -C <저장소> show FETCH_HEAD:setup/ssh_login_status.sh | bash
# ⛔ 못 하는 것: root 가 아니면 설정 파일을 읽어 짐작한다 (계정마다 다르게 정한 Match 절은 풀지 못하고 있다고만 적는다) · 로그를 못 읽으면 '모른다' 고 적는다 · 밖에서 정말 들어와지는지는 안 해 본다.
set -o pipefail
ETC=${ETC:-/etc/ssh}; ME=${ME:-$(id -un)}; HM=${HM:-$HOME}

conf() {          # → '이름 값' (소문자) 줄들. root 면 sshd 에게 묻고, 아니면 파일에서 처음 나온 값을 쓴다 (sshd 도 처음 것을 쓴다)
  [ -z "$FAKE" ] && sshd -T 2> /dev/null && return
  local f; for f in "$ETC"/sshd_config.d/*.conf "$ETC/sshd_config"; do [ -r "$f" ] && awk '{ sub(/#.*/, "") } tolower($1) == "match" { print "match", 1; exit } NF > 1 { print tolower($1), tolower($2) }' "$f"; done
}
val() { conf | awk -v k="$1" -v d="$2" '$1 == k && !n { print $2; n = 1 } END { if (!n) print d }'; }
logs() {
  if [ -n "$LOG" ]; then cat "$LOG"; return; fi
  journalctl -u ssh -u sshd --since '-30 days' -o short-iso --no-pager 2> /dev/null | grep -a 'Accepted\|Failed password' && return
  local f; for f in /var/log/auth.log /var/log/auth.log.* /var/log/secure /var/log/secure-*; do [ -r "$f" ] && zcat -f "$f" 2> /dev/null; done | grep -a 'sshd.*\(Accepted\|Failed password\)'
}
show() {
  local pw key root kbd n f p
  pw=$(val passwordauthentication yes); key=$(val pubkeyauthentication yes); root=$(val permitrootlogin prohibit-password); kbd=$(val kbdinteractiveauthentication yes)
  echo "== 로그인 설정 (보기만 해요 · 아무것도 안 바꿔요)"
  echo "비밀번호 로그인   $([ "$pw" = no ] && echo 꺼짐 || echo 켜짐)$([ "$pw" = no ] && [ "$kbd" != no ] && echo ' · 다만 묻고 답하는 방식 (keyboard-interactive) 은 켜져 있다')"
  echo "열쇠 로그인       $([ "$key" = no ] && echo 꺼짐 || echo 켜짐)"
  echo "관리자 계정       $(case $root in yes) echo '비밀번호로도 들어온다';; no) echo '못 들어온다';; *) echo '열쇠로만 들어온다';; esac)"
  [ -n "$(conf | grep '^match')" ] && echo "⚠ 계정마다 다르게 정한 절 (Match) 이 있다 — 위의 값과 다를 수 있다"
  [ "$(id -u)" = 0 ] || echo "(관리자 계정이 아니라 설정 파일을 읽은 것이다)"
  f=$HM/.ssh/authorized_keys; n=$(grep -Ec '^[^#]*(ssh-|ecdsa-|sk-)' "$f" 2> /dev/null); n=${n:-0}
  echo "== 내 계정에 등록된 열쇠   $n 개$([ "$n" -gt 0 ] && grep -Eo '(ssh-ed25519|ssh-rsa|ecdsa-sha2-[a-z0-9]+|sk-[a-z0-9-]+)' "$f" | sort | uniq -c | awk '{ printf " · %s %d", $2, $1 }')"
  for p in "$HM" "$HM/.ssh" "$f"; do [ -e "$p" ] && [ $(( 8#$(stat -c %a "$p") & 8#022 )) -ne 0 ] && echo "⚠ $([ "$p" = "$HM" ] && echo 홈 폴더 || basename "$p") 를 다른 사람도 고칠 수 있게 돼 있다 — 이러면 sshd 가 열쇠를 안 받는다"; done
  echo "== 지난 30 일에 들어온 방법"
  logs | awk -v me="$ME" '
    function when() { return $1 ~ /^20[0-9][0-9]-/ ? substr($1, 6, 11) : $1 " " $2 " " substr($3, 1, 5) }
    { for (i = 1; i < NF; i++) if ($i == "from") break; ip = $(i + 1); u = $(i - 1) }
    / Accepted / { k = / Accepted password / ? "비밀번호" : / Accepted publickey / ? "열쇠" : "다른 방법"; w = (u == me) ? "내 계정" : "다른 계정"; c[w, k]++; if (!((w, k, ip) in s)) { s[w, k, ip]; d[w, k]++ }
      if (w == "내 계정") { if (!(ip in id)) { id[ip] = ++m; o[m] = ip }; t[ip, k] = when(); e[ip, k]++ }; any = 1; next }
    / Failed password / { bad++; if (!(ip in b)) { b[ip]; nb++ }; any = 1 }
    END {
      if (!any) { print "모른다 — 로그를 읽을 수 없거나 비어 있다"; exit }
      split("내 계정,다른 계정", W, ","); split("비밀번호,열쇠,다른 방법", K, ",")
      for (i = 1; i <= 2; i++) for (j = 1; j <= 3; j++) if (c[W[i], K[j]]) printf "%s   %s %d 번 (서로 다른 곳 %d)\n", W[i], K[j], c[W[i], K[j]], d[W[i], K[j]]
      for (i = 1; i <= m; i++) for (j = 1; j <= 3; j++) if (e[o[i], K[j]]) printf "  곳 %d · %s %d 번 · 마지막 %s\n", i, K[j], e[o[i], K[j]], t[o[i], K[j]]
      printf "틀린 비밀번호   %d 번 (서로 다른 곳 %d)\n", bad, nb
    }'
}
selftest() {
  local d n=0 bad=0 o; d=$(mktemp -d); trap 'rm -rf "$d"' EXIT
  ok() { n=$((n + 1)); if [ "$2" = 1 ]; then echo "  ok  $1"; else bad=$((bad + 1)); echo "  FAIL  $1"; fi; }
  has() { case "$o" in *"$1"*) echo 1;; *) echo 0;; esac; }
  hasnt() { case "$o" in *"$1"*) echo 0;; *) echo 1;; esac; }
  mkdir -p "$d/etc/sshd_config.d" "$d/home/.ssh"; chmod 700 "$d/home" "$d/home/.ssh"
  printf '#PasswordAuthentication no\nPasswordAuthentication yes\nPermitRootLogin yes\n' > "$d/etc/sshd_config"
  printf 'ssh-ed25519 AAAAC3 someone@some-pc\n# ssh-rsa old\nssh-rsa AAAAB3 other@pc\n' > "$d/home/.ssh/authorized_keys"; chmod 600 "$d/home/.ssh/authorized_keys"
  { echo '2026-12-29T14:41:22+0900 boxname sshd[11]: Accepted password for worker from 192.0.2.7 port 5011 ssh2'
    echo '2026-12-28T09:00:01+0900 boxname sshd[12]: Accepted publickey for worker from 192.0.2.7 port 5012 ssh2: ED25519 SHA256:abc'
    echo 'Dec 27 08:15:00 boxname sshd[13]: Accepted password for worker from 198.51.100.4 port 22 ssh2'
    echo 'Dec 27 08:16:00 boxname sshd[13]: Accepted password for guest from 198.51.100.9 port 22 ssh2'
    echo 'Dec 27 08:17:00 boxname sshd[14]: Failed password for invalid user admin from 203.0.113.5 port 22 ssh2'
    echo 'Dec 27 08:18:00 boxname sshd[14]: Failed password for worker from 203.0.113.5 port 22 ssh2'; } > "$d/log"
  run() { o=$(FAKE=1 ETC="$d/etc" LOG="${1:-$d/log}" ME=worker HM="$d/home" bash "$0" 2>&1); }
  run; ok "켜져 있는 비밀번호 로그인을 켜짐으로 적는다 (주석은 안 센다)" "$(has '비밀번호 로그인   켜짐')"
  ok "관리자 계정이 비밀번호로 들어오는 것을 적는다" "$(has '비밀번호로도 들어온다')"
  ok "열쇠를 센다 (주석은 뺀다)" "$(has '등록된 열쇠   2 개')"
  ok "내 계정의 방법과 횟수 · 서로 다른 곳" "$([ "$(has '내 계정   비밀번호 2 번 (서로 다른 곳 2)')$(has '내 계정   열쇠 1 번 (서로 다른 곳 1)')" = 11 ] && echo 1)"
  ok "다른 계정은 따로 센다" "$(has '다른 계정   비밀번호 1 번 (서로 다른 곳 1)')"
  ok "곳마다 마지막 때 (두 가지 시각 꼴)" "$([ "$(has '곳 1 · 비밀번호 1 번 · 마지막 12-29T14:41')$(has '곳 2 · 비밀번호 1 번 · 마지막 Dec 27 08:15')" = 11 ] && echo 1)"
  ok "틀린 비밀번호를 센다 (없는 계정도)" "$(has '틀린 비밀번호   2 번 (서로 다른 곳 1)')"
  ok "주소 · 계정 · 기계 이름 · 열쇠의 이름을 안 찍는다" "$([ "$(hasnt 192.0.2)$(hasnt 198.51)$(hasnt 203.0)$(hasnt worker)$(hasnt guest)$(hasnt boxname)$(hasnt some-pc)$(hasnt AAAA)" = 11111111 ] && echo 1)"
  printf 'PasswordAuthentication no\n' > "$d/etc/sshd_config.d/10.conf"; run; ok "먼저 읽는 파일의 값이 이긴다 · 묻고 답하는 방식이 남았으면 알린다" "$([ "$(has '비밀번호 로그인   꺼짐')$(has 'keyboard-interactive')" = 11 ] && echo 1)"
  printf 'PasswordAuthentication no\nKbdInteractiveAuthentication no\nPermitRootLogin prohibit-password\nMatch User guest\n  PasswordAuthentication yes\n' > "$d/etc/sshd_config.d/10.conf"; run
  ok "다 꺼졌으면 다른 말을 안 붙인다 · 관리자는 열쇠로만 · Match 절은 있다고 적는다" "$([ "$(has '비밀번호 로그인   꺼짐')$(hasnt keyboard)$(has '열쇠로만 들어온다')$(has '(Match)')" = 1111 ] && echo 1)"
  chmod 775 "$d/home/.ssh"; run; ok "남이 고칠 수 있는 .ssh 를 알린다" "$(has '⚠ .ssh 를 다른 사람도')"; chmod 700 "$d/home/.ssh"
  : > "$d/none"; run "$d/none"; ok "로그가 비면 모른다고 적는다 (0 번이라고 안 한다)" "$([ "$(has '모른다')$(hasnt '0 번')" = 11 ] && echo 1)"
  rm "$d/home/.ssh/authorized_keys"; run; ok "열쇠 파일이 없으면 0 개" "$(has '등록된 열쇠   0 개')"
  echo "$((n - bad))/$n"; [ $bad = 0 ]
}
if [ "$1" = --selftest ]; then selftest; else show; fi
