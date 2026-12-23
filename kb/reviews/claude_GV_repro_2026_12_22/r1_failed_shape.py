#!/usr/bin/env python3
"""010r1 회수 줄 확인 (2026-12-23) — SCF 가 수렴 못 해 끝난 잡 (끝 코드 4 · 영수증 0 · 사후 검사 1 · STOPPED 한 줄) 을 회수 블록이 받아 주나.
시험 도구의 010r1 칸 (c22) 은 다 수렴한 잡이라 이 꼴이 없었다. 그 도구의 사본에서 가짜 출력만 실패 꼴로 바꾸고,
사용자에게 줄 한 줄 (line_010r1_fetch.txt) 을 진짜 대화형 창 (tmux) 에 붙여 끝까지 본다.  python3 r1_failed_shape.py <저장소 뿌리>  (≈ 15 초)
못 하는 것: 진짜 ibb 저장소 · 진짜 010r1 폴더 · 진짜 GitHub 은 안 본다 (가짜 홈 · 가짜 원격)."""
import os, subprocess, sys, tempfile
R = os.path.abspath(sys.argv[1]); H = os.path.dirname(os.path.abspath(__file__))
s = open(R + "/tools/wad/test_stage2_fetch_block_v2.sh", encoding="utf-8").read()
s = s[:s.index('\nif [ "$MODE" = --mutate ]; then')]
def rep(a, b):
    global s
    assert s.count(a) >= 1, a
    s = s.replace(a, b, 1)
rep('REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)', "REPO='" + R + "'")
rep('.write(one(os.path.basename(r1), "02_open_relax_r1", True, base=os.path.dirname(r1)))', '.write(one(os.path.basename(r1), "02_open_relax_r1", False, base=os.path.dirname(r1)))')
rep('t = g._fake_relax_out(els, st, bfgs=False, mid_pos=p1, **kw)', 't = g._fake_relax_out(els, st, bfgs=False, mid_pos=p1, last_conv=("r1" not in n), **kw)')
rep('[ "$RC5" = 0 ]', '[ "$RC5" = 4 ]')
rep('[ "$(ls "$J5"/*.receipt | wc -l)" = 1 ] && [ -f "$J5/02_open_relax_r1.receipt" ]',
    '[ "$(ls "$J5"/*.receipt 2>/dev/null | wc -l)" = 0 ] && [ -f "$J5/02_open_relax_r1.postcheck" ] && grep -q "^STOP 02_open_relax_r1 rc=4 (" "$J5/STOPPED.txt"')
rep('echo "keep me" > "$S/kb/README_fake.md";', 'mkdir -p "$S/kb/projects" && cp "$DOC" "$S/kb/projects/"; echo "keep me" > "$S/kb/README_fake.md";')
s += r'''
CUR=""
sed -n 1p "$J5/STOPPED.txt" 2>/dev/null; cat "$FX/jobs/plain/gbrlx010r1_510113/STOPPED.txt" "$FX/jobs/plain/gbrlx010r1_510113/done.txt" "$FX/jobs/plain/gbrlx010r1_510113/02_open_relax_r1.postcheck" | sed 's/[0-9a-f]\{40\}$/…/'
grep -a "convergence" "$FX/jobs/plain/gbrlx010r1_510113/02_open_relax_r1.out"
mk_case c22f gbrlx010r1 510113; run_block
chk "c22f 010r1 SCF 미수렴으로 끝난 잡 (rc 4 · 영수증 0 · 사후 검사 1) — 회수 · push · 증명 1 줄 · 판독 1/1" pushed_ok 1
grep -a "✓\|⛔\|⚠\|✅" "$CUR/out.txt" | cut -c1-230
echo "== 붙일 줄 그대로 (진짜 대화형 창에 붙여넣기)"
mk_case c22g gbrlx010r1 510113; snap
sed "s/@COMMIT@/$BASE_SHA/; s/J=433743/J=510113/" "$LINEF" > "$CUR/line"
SK=r1line_$$; TM() { /usr/bin/tmux -L $SK "$@"; }
for PM in "-p" ""; do
  [ -n "$PM" ] || { mk_case c22h gbrlx010r1 510113; snap; sed "s/@COMMIT@/$BASE_SHA/; s/J=433743/J=510113/" "$LINEF" > "$CUR/line"; }
  TM kill-server 2>/dev/null; sleep 0.5
  env -i HOME="$CH" USER=$TUSER PATH="$CUR/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 TERM=xterm /usr/bin/tmux -L $SK -f /dev/null new-session -d -s p -x 220 -y 300 "cd; bash --norc -i"; sleep 0.5
  TM load-buffer "$CUR/line"; TM paste-buffer $PM -t p; [ -z "$PM" ] || TM send-keys -t p Enter
  for i in $(seq 200); do TM capture-pane -p -J -S - -t p > "$CUR/scr"; grep -aqE '^(✅|⛔)' "$CUR/scr" && break; sleep 0.2; done; sleep 0.5; TM capture-pane -p -J -S - -t p > "$CUR/scr"; cp "$CUR/scr" "$CUR/out.txt"
  chk "c22g 한 줄 붙여넣기 (${PM:-괄호 없음}) — 회수 커밋 끝" bash -c 'grep -aq "^✅ 회수 커밋 끝 (push 안 함" "$1" && [ -n "$(git -C "$2" for-each-ref refs/gbrlx/collect/gbrlx010r1_510113)" ]' _ "$CUR/scr" "$CH/work/Yonghoon-DEM-DFT"
  grep -aE '^(✅|⛔|⚠)|회수 커밋 끝 gbr|push 블록 셋째' "$CUR/scr" | cut -c1-260
done
echo "== 틀린 지문 · 이미 회수한 뒤 다시"
sed -i "s/9d7cc7e9c4df30de/0000000000000000/" "$CUR/line"; ( cd "$CH" && env -i HOME="$CH" USER=$TUSER PATH="$CUR/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 bash --norc --noprofile -c "$(cat "$CUR/line")" ) > "$CUR/o1" 2>&1
chk "지문 틀리면 안 돌림" bash -c 'grep -q "꺼낸 블록 지문이 다르다" "$1" && ! grep -q "^== ①" "$1"' _ "$CUR/o1"
sed -i "s/0000000000000000/9d7cc7e9c4df30de/" "$CUR/line"; ( cd "$CH" && env -i HOME="$CH" USER=$TUSER PATH="$CUR/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 bash --norc --noprofile -c "$(cat "$CUR/line")" ) > "$CUR/o2" 2>&1
chk "이미 회수했으면 ④ 에서 멈춤" bash -c 'grep -q "로컬 회수 ref .* 가 이미 있다" "$1"' _ "$CUR/o2"
TM kill-server 2>/dev/null
echo "맞음 $ok · 어긋남 $bad"; [ "$bad" = 0 ]
'''
with tempfile.TemporaryDirectory() as d:
    p = d + "/t.sh"; open(p, "w", encoding="utf-8").write(s)
    sys.exit(subprocess.run(["bash", p], env=dict(os.environ, LINEF=H + "/line_010r1_fetch.txt", VERBOSE="1")).returncode)
