#!/usr/bin/env bash
# day_page.sh — 올라온 Zn 결과에서 그날의 페이지까지 한 번에: 판독 → 답이 된 구조 → 페이지 → 그림 → 자료 묶음 → 점검 → 화면. 글과 규칙은 여기 없다 (단계마다의 도구가 갖고 있다).
#
#   day_page.sh step4 <YYYY-MM-DD> <일차> <단계 표의 글 JSON> <zn_step4_날짜>=<푼 폴더>
#   day_page.sh chain <YYYY-MM-DD> <일차> <단계 표의 글 JSON> <zn_step2a_날짜>=<푼 폴더[,폴더…]> <zn_step2d_…>=… <zn_step2e_…>=… <zn_step2f_…>=… [<zn_step2g_…>=… <zn_step2h_…>=…]
#   day_page.sh order <YYYY-MM-DD> <일차> <단계 표의 글 JSON> <zn_step3a_날짜>=<푼 폴더[,폴더…]> <zn_step3b_날짜>=<푼 폴더[,폴더…]> [<zn_step3d_날짜>=<푼 폴더[,폴더…]>] [<zn_step3c_날짜>=<푼 폴더[,폴더…]>]
#   day_page.sh iodine <YYYY-MM-DD> <일차> <단계 표의 글 JSON> <zn_step6a_날짜>=<푼 폴더[,폴더…]> <zn_step6b_날짜>=<푼 폴더[,폴더…]>
#   day_page.sh esp <YYYY-MM-DD> <일차> <단계 표의 글 JSON> <zn_step5_이름>=<다 셈한 폴더[,폴더…]> [<zn_step5_이름>=…]
#   day_page.sh --selftest
#
#   푼 폴더 = land_zn.sh 나 zn_collect.py --unpack 이 만든 것. zn_step2f_… 와 zn_step2h_… (I₃⁻ 를 다시 찾은 세트 · 개정 7) 는 zn_again.py 로 읽는다.
#   chain 은 세트 넷을 다 줘야 한다 (개정 10). 사슬 4 를 읽을 때는 zn_step2g_… (맨 토막 · Zn) 와 zn_step2h_… (I₃⁻) 를 더해 여섯을 준다 — 둘 가운데 하나만 주면 멈춘다. 네 세트의 단일점으로 더 낮은 꼴이 남았을 종을 먼저 가려 (shortlist_check.py) 그 표지를 사슬 판독에 넘긴다.
#   개정 10 의 규칙을 아직 안 쓰는 판독 도구로는 그 단계를 읽지 않는다 (도구에 zn_rules 가 없으면 멈춘다).
#   order (3 단계 · 바인더끼리 견주기) 는 저장소에 있는 가장 새 4 단계 판독과 사슬 길이의 판독을 같이 읽는다. 둘 가운데 하나라도 없으면 시작하지 않는다. 앞부분 (3a) 도 그 사슬 판독으로 다시 읽어 새 날짜로 남긴다.
#   zn_step3c_… (여섯째 확인) 를 같이 주면 3b 까지의 판독을 먼저 zn_step3b_reading_<날짜>.json 으로 남기고 (여섯째 확인의 기록이 이것에서 나왔다고 적혀 있어서, 나중에 다시 맞대 보려면 저장소에 있어야 한다), 거기에 여섯째 확인을 더한 것이 zn_step3_reading_<날짜>.json 이다.
#   zn_step3d_… 는 폭이 0.05 eV 를 넘어 시작을 두 배로 늘린 종의 둘째 세트다 — 3b 를 읽을 때 합친다 (규칙 6).
#   iodine (6 단계 · I₂ · I₃⁻ 와 토막의 접촉) 은 두 세트를 한꺼번에 읽어 확정 기록 하나를 남긴다. 저장소에 있는 가장 새 사슬 길이의 판독과 3 단계의 판독 (바인더끼리) 을 같이 받고, 하나라도 없으면 시작하지 않는다. 구조는 두 세트의 것을 한 폴더에 남긴다.
#   esp (5 단계 · 겉면의 정전 퍼텐셜) 의 폴더는 zn_esp.py pick 이 모으고 run 이 다 셈한 것이다 (토막마다 나눠 모았으면 다 적는다). 모으는 것도 개정 10 의 것이어야 한다 — 이 도구가 만든 고친 사본 (reading_fixes.py shadow) 의 pick 을 쓴다. 그림과 cube 는 커서 저장소에 안 넣고 OUT 에 ZIP 으로 따로 낸다.
#   FROM=page   판독과 구조는 있는 것을 쓰고 페이지부터 다시 짓는다 (페이지와 묶음 기록은 먼저 지운다)
#   OUT=<폴더>  묶음마다의 판독 · 화면을 둘 곳 (기본 /tmp/zn_day_page_<날짜>) · SHOTS=0 이면 화면을 안 찍는다
#   도는 줄이 지문으로 묶어 둔 판독 도구에 고칠 것이 남아 있으면 (reading_fixes.py) 고친 사본을 OUT 에 만들어 거기서 읽고 짓는다. 결과가 가는 곳은 같다.
#   저장소에 들어가는 것: 판독 JSON 하나 (order 는 앞부분의 것까지 둘, 여섯째 확인이 있으면 셋) · 구조 폴더 · 페이지 · 묶음 기록. 이미 있으면 덮어쓰지 않고 멈춘다. 가다가 멈추면 이번에 만든 것은 OUT 의 failed_… 로 옮긴다 (반쯤 만든 것이 저장소에 남지 않는다).
#   앞 단계의 기록은 지금 받을 수 있는 가장 새 것을 쓴다 (zn_rules.py newest — 못 쓰게 된 것은 건너뛴다).
#
# ⛔ 못 하는 것: 값이 맞는지 보지 않는다 · 덜 모인 묶음을 거르는 것은 단계마다의 도구다 · 웹앱의 표 (COLLAB_REPORTS · nav) · 사다리 · NOW · 허브는 손으로 고친다 · 화면은 사람이 본다.
set -e -o pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); ROOT=${ROOT:-$(cd "$HERE/../../.." && pwd)}

selftest() {
  local T n=0 bad=0 o rc; T=$(mktemp -d); mkdir -p "$T"/tools/{zn/lines,design} "$T"/db/{properties,structures} "$T/docs/collab" "$T/w1" "$T/w2" "$T/w3" "$T/w4"
  ck() { if [ "$1" = 1 ]; then n=$((n + 1)); echo "  ⭕ $2"; else bad=$((bad + 1)); echo "  ⛔ $2"; fi; }
  for x in zn_strip zn_funnel zn_again zn_chain zn_bind zn_rank zn_iodine zn_esp zn_draw zn_pack lines/shortlist_check lines/strip_page lines/chain_page lines/order_page lines/iodine_page lines/esp_page; do      # 부른 말을 적고, 만들 것을 만드는 척만 한다
    printf '%s\n' "import os, sys" "import zn_rules" "a = sys.argv[1:]; open(r'$T/calls', 'a').write(' '.join([os.path.basename(__file__)] + a) + chr(10))" \
      "if os.environ.get('STUB_FAIL') == os.path.basename(__file__) + ' ' + a[0]: print('가짜 거부'); sys.exit(2)" \
      "for k in ('--json',):" "    if k in a: open(a[a.index(k) + 1], 'w').write('{}')" \
      "if a[0] == 'keep': os.makedirs(a[a.index('--to') + 1] if '--to' in a else a[1] if 'order_page' in __file__ else a[-1])" "if '--day' in a: open(a[1], 'w').write('page')" "print('가짜', a[0])" > "$T/tools/zn/$x.py"; done
  printf '%s\n' "import os, sys" "if sys.argv[1:2] == ['newest']:" "    d = r'$T/db/properties'; f = [x for x in sorted(os.listdir(d)) if x.startswith(sys.argv[2]) and '무효' not in open(os.path.join(d, x), encoding='utf-8').read()]" "    print('db/properties/' + f[-1]) if f else sys.exit(1)" > "$T/tools/zn/zn_rules.py"; cp "$T/tools/zn/zn_rules.py" "$T/tools/zn/lines/"
  echo "console.log('걸린 것 없음')" > "$T/tools/design/ai_tell_check.js"; echo '{}' > "$T/w.json"
  go() { set +e; o=$(cd / && ROOT=$T OUT=$T/out SHOTS=0 STUB_FAIL=$F FROM=$P bash "$HERE/$(basename "${BASH_SOURCE[0]}")" "$@" 2>&1); rc=$?; set -e; }
  calls() { sed "s|$T|T|g" "$T/calls" 2>/dev/null; }
  F= P=; go step4 2099-01-02 4 "$T/w.json" zn_step4_2026_12_28="$T/w1"
  want="zn_strip.py read db/inputs/zn_step4_2026_12_28 --work T/w1 --json db/properties/zn_step4_reading_2099_01_02.json
strip_page.py keep db/properties/zn_step4_reading_2099_01_02.json db/inputs/zn_step4_2026_12_28 T/w1 db/structures/zn_step4_relaxed_2099_01_02
strip_page.py db/properties/zn_step4_reading_2099_01_02.json docs/collab/zn_day04_2099_01_02.html 2099-01-02 --day 4 --where T/w.json
zn_draw.py fill docs/collab/zn_day04_2099_01_02.html
zn_pack.py step4 db/properties/zn_step4_reading_2099_01_02.json db/structures/zn_step4_relaxed_2099_01_02 --date 2099-01-02 --json db/properties/zn_step4_pack_2099_01_02.json
zn_pack.py page db/properties/zn_step4_pack_2099_01_02.json docs/collab/zn_day04_2099_01_02.html
zn_draw.py check docs/collab/zn_day04_2099_01_02.html
zn_pack.py check db/properties/zn_step4_pack_2099_01_02.json docs/collab/zn_day04_2099_01_02.html"
  ck "$([ $rc = 0 ] && [ "$(calls)" = "$want" ] && echo 1)" "4 단계: 여덟 걸음을 차례대로 · 말도 그대로"
  : > "$T/calls"; go step4 2099-01-02 4 "$T/w.json" zn_step4_2026_12_28="$T/w1"; ck "$([ $rc != 0 ] && [ ! -s "$T/calls" ] && [[ $o == *"이미 있다"* ]] && echo 1)" "⛔음성: 같은 날짜의 것이 있으면 아무것도 부르지 않고 멈춘다"
  rm "$T/docs/collab/zn_day04_2099_01_02.html" "$T/db/properties/zn_step4_pack_2099_01_02.json"; P=page; go step4 2099-01-02 4 "$T/w.json" zn_step4_2026_12_28="$T/w1"; P=
  ck "$([ $rc = 0 ] && ! calls | grep -q "zn_strip.py read\|strip_page.py keep" && [ "$(calls | wc -l)" = 6 ] && echo 1)" "FROM=page: 판독과 구조는 다시 만들지 않는다"
  # 고칠 것이 남은 판독 도구 — 고친 사본에서 읽고, 결과는 저장소의 자리에 간다
  printf '%s\n' "import os, shutil, sys" "a = sys.argv[1:]; open(r'$T/fx', 'a').write(a[0] + chr(10))" "if a[0] == 'done': sys.exit(0 if os.path.exists(r'$T/fixed') else 1)" "if os.path.exists(r'$T/nofix'): print('가짜: 못 고친다', file=sys.stderr); sys.exit(1)" \
    "os.makedirs(a[1]); [os.symlink(os.path.join(r'$T', d), os.path.join(a[1], d)) for d in ('db', 'docs')]; shutil.copytree(r'$T/tools', os.path.join(a[1], 'tools'))" \
    "for r, _, fs in os.walk(os.path.join(a[1], 'tools', 'zn')):" "    for f in fs: q = os.path.join(r, f); s = open(q).read(); open(q, 'w').write(s.replace(\"' '.join([\", \"' '.join(['고친'] + [\"))" "print(a[1])" > "$T/tools/zn/lines/reading_fixes.py"
  : > "$T/calls"; go step4 2099-02-01 4 "$T/w.json" zn_step4_2026_12_28="$T/w1"; ck "$([ $rc = 0 ] && [ "$(calls | grep -c '^고친 ')" = 8 ] && [ "$(calls | wc -l)" = 8 ] && [ -f "$T/db/properties/zn_step4_reading_2099_02_01.json" ] && [ -f "$T/docs/collab/zn_day04_2099_02_01.html" ] && [[ $o == *"고친 사본"* ]] && echo 1)" "묶여 있는 판독 도구에 고칠 것이 남았으면 여덟 걸음을 다 고친 사본에서 하고, 결과는 저장소의 자리에 간다"
  : > "$T/fixed"; : > "$T/calls"; go step4 2099-02-02 4 "$T/w.json" zn_step4_2026_12_28="$T/w1"; ck "$([ $rc = 0 ] && ! calls | grep -q '^고친 ' && [ "$(calls | wc -l)" = 8 ] && echo 1)" "고침이 원본에 들어갔으면 사본을 안 만든다"
  rm "$T/fixed"; : > "$T/nofix"; : > "$T/calls"; go step4 2099-02-03 4 "$T/w.json" zn_step4_2026_12_28="$T/w1"; ck "$([ $rc != 0 ] && [ ! -s "$T/calls" ] && echo 1)" "⛔음성: 고친 사본을 못 만들면 옛 도구로 읽지 않고 멈춘다"
  rm -rf "$T/nofix" "$T/tools/zn/lines/reading_fixes.py" "$T"/db/properties/*2099_02_* "$T"/db/structures/*2099_02_* "$T"/docs/collab/*2099_02_*
  : > "$T/calls"; go chain 2099-01-03 5 "$T/w.json" zn_step2a_2026_12_24="$T/w1,$T/w2" zn_step2d_2026_12_28="$T/w3" zn_step2e_2026_12_28="$T/w2" zn_step2f_2026_12_29="$T/w4"
  ck "$([ $rc = 0 ] && [ "$(calls | sed -n 1p)" = "zn_funnel.py read db/inputs/zn_step2a_2026_12_24 --work T/w1 T/w2 --json T/out/zn_step2a_2026_12_24.json" ] && [ "$(calls | sed -n 4p)" = "zn_again.py read db/inputs/zn_step2f_2026_12_29 --work T/w4 --json T/out/zn_step2f_2026_12_29.json" ] && echo 1)" "사슬: 묶음마다 읽는다 · 폴더가 둘이면 둘 다 · 다시 찾은 세트는 zn_again.py 로"
  A="T/out/zn_step2a_2026_12_24.json T/out/zn_step2d_2026_12_28.json T/out/zn_step2e_2026_12_28.json T/out/zn_step2f_2026_12_29.json"
  SL="shortlist_check.py db/inputs/zn_step2a_2026_12_24=T/w1,T/w2 db/inputs/zn_step2d_2026_12_28=T/w3 db/inputs/zn_step2e_2026_12_28=T/w2 db/inputs/zn_step2f_2026_12_29=T/w4 --json T/out/shortlist.json"
  ck "$([ "$(calls | sed -n 5p)" = "$SL" ] && [ "$(calls | sed -n 6p)" = "zn_chain.py read $A --shortlist T/out/shortlist.json --json db/properties/zn_step2_chain_reading_2099_01_03.json" ] && [ "$(calls | sed -n 7p)" = "zn_chain.py keep $A --work T/w1 T/w2 T/w3 T/w2 T/w4 --to db/structures/zn_step2_relaxed_2099_01_03 --reading db/properties/zn_step2_chain_reading_2099_01_03.json" ] && echo 1)" "사슬: 표지의 근거를 네 세트에서 먼저 내고, 판정과 구조는 네 판독을 다 받아서"
  ck "$([ "$(calls | sed -n 8p)" = "chain_page.py db/properties/zn_step2_chain_reading_2099_01_03.json docs/collab/zn_day05_2099_01_03.html 2099-01-03 --day 5 --kept db/structures/zn_step2_relaxed_2099_01_03 --where T/w.json" ] && [ "$(calls | wc -l)" = 13 ] && ! calls | grep -q -- "--again" && echo 1)" "사슬: 페이지와 자료 묶음은 확정한 판독 하나만 받는다"
  : > "$T/calls"; go chain 2099-01-04 6 "$T/w.json" zn_step2a_2026_12_24="$T/w1" zn_step2d_2026_12_28="$T/w3" zn_step2e_2026_12_28="$T/w2"; r1=$([ $rc != 0 ] && [ ! -s "$T/calls" ] && [[ $o == *"모자라다: zn_step2f_"* ]] && echo 1); go chain 2099-01-04 6 "$T/w.json" zn_step2a_2026_12_24="$T/w1" zn_step2d_2026_12_28="$T/w3" zn_step2e_2026_12_28="$T/w2" zn_step2f_2026_12_29="$T/w4"; ck "$([ "$r1" = 1 ] && [ $rc = 0 ] && echo 1)" "⛔음성: 다시 찾은 세트가 빠지면 아무것도 읽지 않는다"
  F="zn_chain.py read"; : > "$T/calls"; go chain 2099-01-05 6 "$T/w.json" zn_step2a_2026_12_24="$T/w1" zn_step2d_2026_12_28="$T/w3" zn_step2e_2026_12_28="$T/w2" zn_step2f_2026_12_29="$T/w4"; F=; ck "$([ $rc != 0 ] && [ "$(calls | wc -l)" = 6 ] && [ ! -e "$T/docs/collab/zn_day06_2099_01_05.html" ] && [[ $o == *"가짜 거부"* ]] && echo 1)" "⛔음성: 사슬 판독이 말하지 않으면 구조도 페이지도 만들지 않는다"
  for x in "chain lines/chain_page zn_step2a_x zn_step2d_x zn_step2e_x zn_step2f_x" "chain zn_pack zn_step2a_x zn_step2d_x zn_step2e_x zn_step2f_x" "chain zn_chain zn_step2a_x zn_step2d_x zn_step2e_x zn_step2f_x" "order zn_rank zn_step3a_x zn_step3b_x" "order zn_bind zn_step3a_x zn_step3b_x" "order lines/order_page zn_step3a_x zn_step3b_x" "iodine zn_iodine zn_step6a_x zn_step6b_x" "iodine lines/iodine_page zn_step6a_x zn_step6b_x" "iodine zn_pack zn_step6a_x zn_step6b_x" "iodine zn_draw zn_step6a_x zn_step6b_x" "iodine lines/order_page zn_step6a_x zn_step6b_x" "step4 zn_pack zn_step4_x" "step4 lines/strip_page zn_step4_x" "esp zn_pack zn_step5_x" "esp zn_esp zn_step5_x" "esp lines/esp_page zn_step5_x"; do read -r k q s <<< "$x"; cp "$T/tools/zn/$q.py" "$T/q.py"; sed -i 's/^import zn_rules$/# import zn_rules 라고 적기만 했다/' "$T/tools/zn/$q.py"; w=(); for y in $s; do w+=("$y=$T/w1"); done
    : > "$T/calls"; go "$k" 2099-01-05 6 "$T/w.json" "${w[@]}"; r1=$([ $rc != 0 ] && [ ! -s "$T/calls" ] && [[ $o == *"$q.py 가 아직 개정 10"* ]] && echo 1); mv "$T/q.py" "$T/tools/zn/$q.py"; ck "$r1" "⛔음성: $q.py 가 개정 10 의 규칙을 안 쓰면 $k 를 읽지 않는다"; done
  : > "$T/calls"; go chain 2099-01-05 6 "$T/w.json" zn_step2a_2026_12_24="$T/w1" zn_step2d_2026_12_28="$T/w3"; ck "$([ $rc != 0 ] && [ ! -s "$T/calls" ] && [[ $o == *"모자라다"* ]] && echo 1)" "⛔음성: 두 배 세트가 빠지면 아무것도 읽지 않는다"
  go chain 2099-01-05 6 "$T/w.json" zn_step2a_2026_12_24="$T/w1" zn_step2d_2026_12_28="$T/none" zn_step2e_2026_12_28="$T/w2" zn_step2f_2026_12_29="$T/w4"; ck "$([ $rc != 0 ] && [ ! -s "$T/calls" ] && [[ $o == *"폴더가 없다"* ]] && echo 1)" "⛔음성: 푼 폴더가 없으면 아무것도 읽지 않는다"
  : > "$T/calls"; E4=(zn_step2a_2026_12_24="$T/w1" zn_step2d_2026_12_28="$T/w3" zn_step2e_2026_12_28="$T/w2" zn_step2f_2026_12_29="$T/w4"); go chain 2099-01-05 6 "$T/w.json" "${E4[@]}" zn_step2g_2026_12_31="$T/w1"; r1=$([ $rc != 0 ] && [ ! -s "$T/calls" ] && [[ $o == *"사슬 4 는 세트 둘"* ]] && echo 1); go chain 2099-01-05 6 "$T/w.json" "${E4[@]}" zn_step2h_2099_01_03="$T/w1"
  ck "$([ "$r1" = 1 ] && [ $rc != 0 ] && [ ! -s "$T/calls" ] && [[ $o == *"사슬 4 는 세트 둘"* ]] && echo 1)" "⛔음성: 사슬 4 의 세트가 하나만 왔으면 (어느 쪽이든) 아무것도 읽지 않는다"
  go chain 2099-01-05 6 "$T/w.json" "${E4[@]}" zn_step2g_2026_12_31="$T/w1,$T/w2" zn_step2h_2099_01_03="$T/w3"; ck "$([ $rc = 0 ] && [ "$(calls | sed -n 5p)" = "zn_funnel.py read db/inputs/zn_step2g_2026_12_31 --work T/w1 T/w2 --json T/out/zn_step2g_2026_12_31.json" ] && [ "$(calls | sed -n 6p)" = "zn_again.py read db/inputs/zn_step2h_2099_01_03 --work T/w3 --json T/out/zn_step2h_2099_01_03.json" ] && [[ "$(calls | sed -n 7p)" == "shortlist_check.py "*" db/inputs/zn_step2g_2026_12_31=T/w1,T/w2 db/inputs/zn_step2h_2099_01_03=T/w3 --json T/out/shortlist.json" ]] && [[ "$(calls | sed -n 8p)" == "zn_chain.py read "*" T/out/zn_step2g_2026_12_31.json T/out/zn_step2h_2099_01_03.json --shortlist "* ]] && [ "$(calls | wc -l)" = 15 ] && echo 1)" "사슬 4: 여섯 세트를 다 읽고 (I₃⁻ 의 세트는 zn_again.py 로) 표지와 판정에 여섯을 함께 넘긴다"
  rm -rf "$T"/db/properties/*2099_01_05* "$T"/db/structures/*2099_01_05* "$T"/docs/collab/*2099_01_05*
  F="zn_strip.py read"; : > "$T/calls"; go step4 2099-01-06 7 "$T/w.json" zn_step4_2026_12_28="$T/w1"; F=; ck "$([ $rc != 0 ] && [ "$(calls | wc -l)" = 1 ] && [[ $o == *"가짜 거부"* ]] && echo 1)" "⛔음성: 판독이 거부하면 거기서 멈추고 까닭을 보인다"
  : > "$T/calls"; go order 2099-01-07 6 "$T/w.json" zn_step3a_2026_12_28="$T/w1,$T/w2" zn_step3b_2026_12_31="$T/w3,$T/w4"
  R4=db/properties/zn_step4_reading_2099_01_02.json; RC=db/properties/zn_step2_chain_reading_2099_01_04.json; R3=db/properties/zn_step3a_reading_2099_01_07.json; R=db/properties/zn_step3_reading_2099_01_07.json; KK=db/structures/zn_step3_relaxed_2099_01_07; PG=docs/collab/zn_day06_2099_01_07.html; PK=db/properties/zn_step3_pack_2099_01_07.json
  want="shortlist_check.py db/inputs/zn_step3a_2026_12_28=T/w1,T/w2 db/inputs/zn_step3b_2026_12_31=T/w3,T/w4 --json T/out/shortlist.json
zn_bind.py read db/inputs/zn_step3a_2026_12_28 --work T/w1 T/w2 --step4 $R4 --chain $RC --shortlist T/out/shortlist.json --json $R3
zn_rank.py read db/inputs/zn_step3b_2026_12_31 --work T/w3 T/w4 --step3a $R3 --step4 $R4 --chain $RC --shortlist T/out/shortlist.json --json $R
order_page.py keep $KK $R3=db/inputs/zn_step3a_2026_12_28=T/w1,T/w2 $R=db/inputs/zn_step3b_2026_12_31=T/w3,T/w4
order_page.py $R $PG 2099-01-07 --day 6 --where T/w.json
zn_draw.py fill $PG
zn_pack.py step3 $R $KK --date 2099-01-07 --json $PK
zn_pack.py page $PK $PG
zn_draw.py check $PG
zn_pack.py check $PK $PG"
  ck "$([ $rc = 0 ] && [ "$(calls)" = "$want" ] && echo 1)" "3 단계: 열 걸음을 차례대로 · 표지의 근거를 먼저 내고, 가장 새 4 단계 판독과 사슬 길이의 판독을 넘긴다"
  : > "$T/calls"; go order 2099-01-10 7 "$T/w.json" zn_step3a_2026_12_28="$T/w1" zn_step3b_2026_12_31="$T/w3" zn_step3c_2027_01_02="$T/w2,$T/w4"; X=2099_01_10; R3=db/properties/zn_step3a_reading_$X.json; R=db/properties/zn_step3_reading_$X.json; JB=db/properties/zn_step3b_reading_$X.json
  want="shortlist_check.py db/inputs/zn_step3a_2026_12_28=T/w1 db/inputs/zn_step3b_2026_12_31=T/w3 db/inputs/zn_step3c_2027_01_02=T/w2,T/w4 --json T/out/shortlist.json
zn_bind.py read db/inputs/zn_step3a_2026_12_28 --work T/w1 --step4 $R4 --chain $RC --shortlist T/out/shortlist.json --json $R3
zn_rank.py read db/inputs/zn_step3b_2026_12_31 --work T/w3 --step3a $R3 --step4 $R4 --chain $RC --shortlist T/out/shortlist.json --json $JB
zn_rank.py read db/inputs/zn_step3c_2027_01_02 --work T/w2 T/w4 --step3a $R3 --step4 $R4 --chain $RC --shortlist T/out/shortlist.json --after $JB --json $R
order_page.py keep db/structures/zn_step3_relaxed_$X $R3=db/inputs/zn_step3a_2026_12_28=T/w1 $JB=db/inputs/zn_step3b_2026_12_31=T/w3 $R=db/inputs/zn_step3c_2027_01_02=T/w2,T/w4"
  ck "$([ $rc = 0 ] && [ "$(calls | head -n 5)" = "$want" ] && [ "$(calls | sed -n 6p)" = "order_page.py $R docs/collab/zn_day07_$X.html 2099-01-10 --day 7 --where T/w.json" ] && [ "$(calls | wc -l)" = 11 ] && echo 1)" "3 단계 · 여섯째 확인까지: 앞 판독도 저장소에 남기고 (다시 맞대 볼 수 있게), 더한 판독에서 페이지를 짓는다"
  : > "$T/calls"; go order 2099-01-19 9 "$T/w.json" zn_step3a_2026_12_28="$T/w1" zn_step3b_2026_12_31="$T/w3" zn_step3d_2027_01_05="$T/w2,$T/w4"; X=2099_01_19; ck "$([ $rc = 0 ] && [ "$(calls | sed -n 1p)" = "shortlist_check.py db/inputs/zn_step3a_2026_12_28=T/w1 db/inputs/zn_step3b_2026_12_31=T/w3 db/inputs/zn_step3d_2027_01_05=T/w2,T/w4 --json T/out/shortlist.json" ] && calls | grep -qF "zn_rank.py read db/inputs/zn_step3b_2026_12_31 --work T/w3 --step3a db/properties/zn_step3a_reading_$X.json --step4 $R4 --chain $RC --shortlist T/out/shortlist.json --again db/inputs/zn_step3d_2027_01_05 --again_work T/w2 T/w4 --json db/properties/zn_step3_reading_$X.json" && calls | grep -qF "db/properties/zn_step3_reading_$X.json=db/inputs/zn_step3b_2026_12_31=T/w3 db/properties/zn_step3_reading_$X.json=db/inputs/zn_step3d_2027_01_05=T/w2,T/w4" && [ ! -e "$T/db/properties/zn_step3b_reading_$X.json" ] && echo 1)" "3 단계 · 시작을 두 배로 늘린 세트: 3b 를 읽을 때 합치고 그 구조도 함께 남긴다"
  rm -f "$T"/db/properties/*2099_01_19* "$T"/docs/collab/*2099_01_19*; rm -rf "$T"/db/structures/*2099_01_19*
  : > "$T/calls"; F="zn_rank.py read"; go order 2099-01-11 8 "$T/w.json" zn_step3a_2026_12_28="$T/w1" zn_step3b_2026_12_31="$T/w3" zn_step3c_2027_01_02="$T/w2"; F=; ck "$([ $rc != 0 ] && [ "$(calls | wc -l)" = 3 ] && [ ! -e "$T/db/structures/zn_step3_relaxed_2099_01_11" ] && echo 1)" "⛔음성: 앞 판독이 거부하면 여섯째 확인은 읽지 않는다"
  : > "$T/calls"; F="shortlist_check.py db/inputs/zn_step3a_2026_12_28=$T/w1"; go order 2099-01-08 8 "$T/w.json" zn_step3a_2026_12_28="$T/w1" zn_step3b_2026_12_31="$T/w3"; F=; ck "$([ $rc != 0 ] && [ "$(calls | wc -l)" = 1 ] && [[ $o == *"표지의 근거"* ]] && [ ! -e "$T/db/properties/zn_step3a_reading_2099_01_08.json" ] && echo 1)" "⛔음성: 표지의 근거를 못 내면 아무것도 읽지 않는다"
  : > "$T/calls"; echo '{}' > "$T/db/properties/zn_step3a_reading_2099_01_09.json"; go order 2099-01-09 6 "$T/w.json" zn_step3a_2026_12_28="$T/w1" zn_step3b_2026_12_31="$T/w3"; ck "$([ $rc = 1 ] && [ ! -s "$T/calls" ] && [[ $o == *"이미 있다: db/properties/zn_step3a_reading_2099_01_09.json"* ]] && echo 1)" "⛔음성: 앞부분의 판독이 이미 있으면 덮어쓰지 않는다"
  : > "$T/calls"; go order 2099-01-08 6 "$T/w.json" zn_step3a_2026_12_28="$T/w1"; r1=$([[ $o == *"모자라다"* ]] && echo $rc); mv "$T/$RC" "$T/rc.json"; mv "$T/db/properties/zn_step2_chain_reading_2099_01_03.json" "$T/rc3.json"; go order 2099-01-08 6 "$T/w.json" zn_step3a_2026_12_28="$T/w1" zn_step3b_2026_12_31="$T/w3"; r2=$([[ $o == *"사슬 길이의 판독이 없다"* ]] && echo $rc); mv "$T/rc.json" "$T/$RC"
  mv "$T/$R4" "$T/r4.json"; go order 2099-01-08 6 "$T/w.json" zn_step3a_2026_12_28="$T/w1" zn_step3b_2026_12_31="$T/w3"; r3=$([[ $o == *"4 단계의 판독이 없다"* ]] && echo $rc); mv "$T/r4.json" "$T/$R4"; ck "$([ "$r1$r2$r3" = 111 ] && [ ! -s "$T/calls" ] && echo 1)" "⛔음성: 나머지 세트 · 사슬 길이의 판독 · 4 단계의 판독 가운데 하나라도 없으면 아무것도 읽지 않는다"
  : > "$T/calls"; go iodine 2099-01-12 9 "$T/w.json" zn_step6b_2027_01_04="$T/w3" zn_step6a_2027_01_02="$T/w1,$T/w2"; X=2099_01_12; R=db/properties/zn_step6_reading_$X.json; KK=db/structures/zn_step6_relaxed_$X; PG=docs/collab/zn_day09_$X.html; PK=db/properties/zn_step6_pack_$X.json; S3=db/properties/zn_step3_reading_2099_01_10.json
  want="shortlist_check.py db/inputs/zn_step6b_2027_01_04=T/w3 db/inputs/zn_step6a_2027_01_02=T/w1,T/w2 --json T/out/shortlist.json
zn_iodine.py read db/inputs/zn_step6a_2027_01_02=T/w1,T/w2 db/inputs/zn_step6b_2027_01_04=T/w3 --chain $RC --step3 $S3 --shortlist T/out/shortlist.json --json $R
order_page.py keep $KK $R=db/inputs/zn_step6a_2027_01_02=T/w1,T/w2 $R=db/inputs/zn_step6b_2027_01_04=T/w3
iodine_page.py $R $PG 2099-01-12 --day 9 --where T/w.json
zn_draw.py fill $PG
zn_pack.py step6 $R $KK --date 2099-01-12 --json $PK
zn_pack.py page $PK $PG
zn_draw.py check $PG
zn_pack.py check $PK $PG"
  ck "$([ $rc = 0 ] && [ "$(calls)" = "$want" ] && echo 1)" "6 단계: 아홉 걸음을 차례대로 · 표지의 근거를 먼저 내고, 두 세트를 가장 새 사슬 길이 · 3 단계의 판독과 함께 한 번에 읽는다"; ck "$([[ $o == *"판독 ✅ zn_iodine · zn_step6a_2027_01_02"* ]] && echo 1)" "6 단계: 화면에는 폴더의 자리가 아니라 세트의 이름이 나온다"
  : > "$T/calls"; go iodine 2099-01-13 9 "$T/w.json" zn_step6a_2027_01_02="$T/w1"; r1=$([[ $o == *"모자라다: zn_step6b_"* ]] && echo $rc); go iodine 2099-01-13 9 "$T/w.json" zn_step6b_2027_01_04="$T/w3"; r2=$([[ $o == *"모자라다: zn_step6a_"* ]] && echo $rc); ck "$([ "$r1$r2" = 11 ] && [ ! -s "$T/calls" ] && echo 1)" "⛔음성: 6 단계의 세트 둘이 다 있어야 읽는다"
  I6=(zn_step6a_2027_01_02="$T/w1" zn_step6b_2027_01_04="$T/w3"); F="zn_iodine.py read"; go iodine 2099-01-13 9 "$T/w.json" "${I6[@]}"; F=; ck "$([ $rc != 0 ] && [ "$(calls | wc -l)" = 2 ] && [ ! -e "$T/db/structures/zn_step6_relaxed_2099_01_13" ] && [ ! -e "$T/docs/collab/zn_day09_2099_01_13.html" ] && echo 1)" "⛔음성: 6 단계의 판독이 말하지 않으면 구조도 페이지도 만들지 않는다"
  : > "$T/calls"; mkdir "$T/away"; mv "$T"/db/properties/zn_step3_reading_*.json "$T/away/"; go iodine 2099-01-13 9 "$T/w.json" "${I6[@]}"; r1=$([[ $o == *"3 단계의 판독이 없다"* ]] && echo $rc); mv "$T"/away/* "$T/db/properties/"; mv "$T"/db/properties/zn_step2_chain_reading_*.json "$T/away/"; go iodine 2099-01-13 9 "$T/w.json" "${I6[@]}"; r2=$([[ $o == *"사슬 길이의 판독이 없다"* ]] && echo $rc); mv "$T"/away/* "$T/db/properties/"; rmdir "$T/away"
  ck "$([ "$r1$r2" = 11 ] && [ ! -s "$T/calls" ] && echo 1)" "⛔음성: 3 단계의 판독이나 사슬 길이의 판독이 없으면 6 단계를 읽지 않는다"
  rm "$T/$PG" "$T/$PK"; : > "$T/calls"; P=page; go iodine 2099-01-12 9 "$T/w.json" zn_step6a_2027_01_02="$T/w1" zn_step6b_2027_01_04="$T/w3"; P=; ck "$([ $rc = 0 ] && ! calls | grep -q "zn_iodine.py\|keep" && [ "$(calls | wc -l)" = 6 ] && echo 1)" "6 단계 · FROM=page: 판독과 구조는 다시 만들지 않는다"
  : > "$T/calls"; go esp 2099-01-14 10 "$T/w.json" zn_step5_a="$T/w1,$T/w2" zn_step5_b="$T/w3"; X=2099_01_14; R=db/properties/zn_step5_reading_$X.json; KK=db/structures/zn_step5_esp_$X; PG=docs/collab/zn_day10_$X.html; PK=db/properties/zn_step5_pack_$X.json
  want="zn_esp.py read T/w1 T/w2 T/w3 --json $R
zn_esp.py keep T/w1 T/w2 T/w3 --reading $R --to $KK
zn_esp.py maps T/w1 T/w2 T/w3 --reading $R --out T/out/maps
esp_page.py $R $PG 2099-01-14 --day 10 --where T/w.json --maps T/out/maps
zn_pack.py step5 $R $KK --date 2099-01-14 --json $PK
zn_esp.py bundle T/w1 T/w2 T/w3 --reading $R --maps T/out/maps --date 2099-01-14 --out T/out/zn_esp_maps_$X.zip
zn_pack.py page $PK $PG
zn_pack.py check $PK $PG"
  ck "$([ $rc = 0 ] && [ "$(calls)" = "$want" ] && echo 1)" "5 단계: 여덟 걸음을 차례대로 · 그림을 그린 폴더를 페이지와 묶음이 함께 쓴다"
  : > "$T/calls"; F="zn_esp.py read"; go esp 2099-01-15 10 "$T/w.json" zn_step5_a="$T/w1"; F=; r1=$([ $rc != 0 ] && [ "$(calls | wc -l)" = 1 ] && [ ! -e "$T/db/structures/zn_step5_esp_2099_01_15" ] && echo 1); go esp 2099-01-15 10 "$T/w.json" zn_step4_a="$T/w1"; r2=$([[ $o == *"zn_step5_"* ]] && [ $rc = 1 ] && [ "$(calls | wc -l)" = 1 ] && echo 1); ck "$([ "$r1$r2" = 11 ] && echo 1)" "⛔음성: 5 단계의 판독이 거부하면 거기서 멈춘다 · 다른 단계의 세트는 받지 않는다"
  mkdir -p "$T/out/maps"; : > "$T/out/maps/old.png"; rm "$T/$PG" "$T/$PK"; : > "$T/calls"; P=page; go esp 2099-01-14 10 "$T/w.json" zn_step5_a="$T/w1,$T/w2" zn_step5_b="$T/w3"; P=; ck "$([ $rc = 0 ] && ! calls | grep -q "zn_esp.py read\|zn_esp.py keep" && [ "$(calls | wc -l)" = 6 ] && [ ! -e "$T/out/maps/old.png" ] && echo 1)" "5 단계 · FROM=page: 판독과 구조는 그대로 두고, 그림은 새로 그린다"
  # 가다가 멈추면 반쯤 만든 것이 저장소에 안 남는다 · 여덟째 · 아홉째 날 · 다른 단계의 세트
  E4=(zn_step2a_2026_12_24="$T/w1" zn_step2d_2026_12_28="$T/w3" zn_step2e_2026_12_28="$T/w2" zn_step2f_2026_12_29="$T/w4"); F="zn_pack.py step2"; go chain 2099-01-16 8 "$T/w.json" "${E4[@]}"; F=; r1=$([ $rc != 0 ] && [ -z "$(ls "$T"/db/properties/*2099_01_16* "$T"/db/structures/*2099_01_16* "$T"/docs/collab/*2099_01_16* 2>/dev/null)" ] && [ "$(ls "$T"/out/failed_*/ | grep -c 2099_01_16)" = 3 ] && [[ $o == *"이번에 만든 것은"* ]] && echo 1); go chain 2099-01-16 08 "$T/w.json" "${E4[@]}"; ck "$([ "$r1" = 1 ] && [ $rc = 0 ] && [ -f "$T/docs/collab/zn_day08_2099_01_16.html" ] && [[ "$(calls | grep chain_page.py | tail -n 1)" == *"--day 8 "* ]] && echo 1)" "⛔음성: 묶음에서 멈추면 판독 · 구조 · 페이지를 다 치우고 다시 부를 수 있다 · 여덟째 날을 08 로 적어도 된다"
  : > "$T/calls"; go chain 2099-01-17 9 "$T/w.json" "${E4[@]}" zn_step3a_2026_12_28="$T/w1"; ck "$([ $rc != 0 ] && [ ! -s "$T/calls" ] && [[ $o == *"줄 수 없는 세트다: zn_step3a_2026_12_28"* ]] && echo 1)" "⛔음성: 그 단계의 것이 아닌 세트를 주면 아무것도 읽지 않는다"
  echo '{"무효": 1}' > "$T/db/properties/zn_step2_chain_reading_2099_09_09.json"; : > "$T/calls"; go order 2099-01-18 11 "$T/w.json" zn_step3a_2026_12_28="$T/w1" zn_step3b_2026_12_31="$T/w3"; ck "$([ $rc = 0 ] && ! calls | grep -q 2099_09_09 && calls | grep -q -- "--chain db/properties/zn_step2_chain_reading_2099_01_16.json" && echo 1)" "⛔음성: 못 쓰게 된 사슬 판독은 가장 새것이어도 넘기지 않는다"; rm "$T/db/properties/zn_step2_chain_reading_2099_09_09.json"
  : > "$T/calls"; go step9 2099-01-06 7 "$T/w.json" x="$T/w1"; r1=$rc; go step4 2099-1-6 7 "$T/w.json" zn_step4_2026_12_28="$T/w1"; r2=$rc; go step4 2099-01-06 7 "$T/none.json" zn_step4_2026_12_28="$T/w1"; ck "$([ $r1 != 0 ] && [ $r2 != 0 ] && [ $rc != 0 ] && [ ! -s "$T/calls" ] && echo 1)" "⛔음성: 모르는 이름 · 날짜 꼴 · 없는 글 파일"
  rm -rf "$T"; echo "  day_page.sh selftest: ⭕ $n · ⛔ $bad"; [ $bad = 0 ]
}

[ "$1" = --selftest ] && { selftest; exit; }
KIND=$1; D=$2; DN=$3; WH=$4; J2=
[[ $KIND =~ ^(step4|chain|order|iodine|esp)$ && $D =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ && $DN =~ ^[0-9]+$ && -f $WH && $# -ge 5 ]] || { sed -n '4,10p' "${BASH_SOURCE[0]}" | cut -c3-; exit 2; }
WH=$(realpath "$WH"); shift 4; U=${D//-/_}; J3=; O=${OUT:-/tmp/zn_day_page_$U}; mkdir -p "$O"; FX=$ROOT/tools/zn/lines/reading_fixes.py
if [ -f "$FX" ] && ! python3 -B "$FX" done; then ROOT=$(python3 -B "$FX" shadow "$(mktemp -d "$O/fixed_XXXXXX")/repo"); echo "판독 도구 · 고친 사본 $ROOT"; fi
cd "$ROOT"; DN=$((10#$DN)); P=docs/collab/zn_day$(printf %02d "$DN")_$U.html
case $KIND in chain) N="zn_chain.py zn_pack.py zn_draw.py lines/chain_page.py"; OK='zn_step2[adefgh]_*';; order) OK='zn_step3[abcd]_*';; iodine) OK='zn_step6[ab]_*';; step4) OK='zn_step4*';; *) OK='zn_step5_*';; esac
for x in "$@"; do [[ $x == $OK=* ]] || { echo "⛔ $KIND 에 줄 수 없는 세트다: ${x%%=*} (${OK%\*}… 만)"; exit 1; }; done
case $KIND in chain) ;; order) N="zn_bind.py zn_rank.py zn_pack.py zn_draw.py lines/order_page.py";; iodine) N="zn_iodine.py zn_pack.py zn_draw.py lines/order_page.py lines/iodine_page.py";; esp) N="zn_esp.py zn_pack.py lines/esp_page.py";; *) N="zn_pack.py lines/strip_page.py";; esac
for x in $N; do grep -Eq '^[[:space:]]*(import|from)[[:space:]]+zn_rules' "tools/zn/$x" || { echo "⛔ $x 가 아직 개정 10 의 규칙을 쓰지 않는다 — 그 도구가 들어간 뒤에 읽는다"; exit 1; }; done
newest() { python3 -B tools/zn/zn_rules.py newest "$1" || true; }
case $KIND in
  step4) J=db/properties/zn_step4_reading_$U.json; K=db/structures/zn_step4_relaxed_$U; Q=db/properties/zn_step4_pack_$U.json; [ $# = 1 ] || { echo "⛔ 4 단계는 세트 하나다"; exit 1; };;
  order) J=db/properties/zn_step3_reading_$U.json; J3=db/properties/zn_step3a_reading_$U.json; if [[ " $*" == *" zn_step3c_"* ]]; then J2=db/properties/zn_step3b_reading_$U.json; fi; K=db/structures/zn_step3_relaxed_$U; Q=db/properties/zn_step3_pack_$U.json; for x in 3a 3b; do [[ " $*" == *" zn_step${x}_"* ]] || { echo "⛔ 세트가 모자라다: zn_step${x}_…"; exit 1; }; done
         S4=$(ls db/properties/zn_step4_reading_*.json 2>/dev/null | tail -n 1 || true); CH=$(newest zn_step2_chain_reading_); [ -n "$S4" ] || { echo "⛔ 4 단계의 판독이 없다 (db/properties/zn_step4_reading_…)"; exit 1; }; [ -n "$CH" ] || { echo "⛔ 사슬 길이의 판독이 없다 (db/properties/zn_step2_chain_reading_…)"; exit 1; };;
  iodine) J=db/properties/zn_step6_reading_$U.json; K=db/structures/zn_step6_relaxed_$U; Q=db/properties/zn_step6_pack_$U.json; for x in 6a 6b; do [[ " $*" == *" zn_step${x}_"* ]] || { echo "⛔ 세트가 모자라다: zn_step${x}_…"; exit 1; }; done
          CH=$(newest zn_step2_chain_reading_); S3=$(newest zn_step3_reading_); [ -n "$CH" ] || { echo "⛔ 사슬 길이의 판독이 없다 (db/properties/zn_step2_chain_reading_…)"; exit 1; }; [ -n "$S3" ] || { echo "⛔ 3 단계의 판독이 없다 (db/properties/zn_step3_reading_…)"; exit 1; };;
  esp) J=db/properties/zn_step5_reading_$U.json; K=db/structures/zn_step5_esp_$U; Q=db/properties/zn_step5_pack_$U.json; for x in "$@"; do [[ $x == zn_step5_*=* ]] || { echo "⛔ 5 단계의 폴더는 zn_step5_<이름>=<다 셈한 폴더> 로 적는다: $x"; exit 1; }; done;;
  chain) J=db/properties/zn_step2_chain_reading_$U.json; K=db/structures/zn_step2_relaxed_$U; Q=db/properties/zn_step2_pack_$U.json; for x in 2a 2d 2e 2f; do [[ " $*" == *" zn_step${x}_"* ]] || { echo "⛔ 세트가 모자라다: zn_step${x}_… (2 단계는 묶음이 다 온 뒤에만 읽는다)"; exit 1; }; done
         n4=0; for x in 2g 2h; do [[ " $*" != *" zn_step${x}_"* ]] || n4=$((n4 + 1)); done; [ $n4 != 1 ] || { echo "⛔ 사슬 4 는 세트 둘 (zn_step2g_… · zn_step2h_…) 이 다 온 뒤에만 읽는다"; exit 1; };;
esac
if [ "$FROM" = page ]; then L="$P $Q"; else L="$J $J2 $J3 $K $P $Q"; fi
for x in $L; do [ ! -e "$x" ] || { echo "⛔ 이미 있다: $x"; exit 1; }; done
undo() { local rc=$? x b=; [ $rc != 0 ] || return 0; for x in $L; do [ -e "$x" ] || continue; [ -n "$b" ] || b=$(mktemp -d "$O/failed_XXXXXX"); mv "$x" "$b/"; done; [ -z "$b" ] || echo "⚠ 가다가 멈췄다 — 이번에 만든 것은 $b 로 옮겼다"; }
trap undo EXIT
F=(); W=(); G=()                                                        # G = 세트마다 '봉인한 폴더=푼 폴더' (표지의 근거를 낼 때)
for x in "$@"; do IFS=, read -ra d <<< "${x#*=}"; for y in "${d[@]}"; do [ -d "$y" ] || { echo "⛔ 폴더가 없다: $y"; exit 1; }; done; done
read_one() { python3 -B "tools/zn/$1" read "${@:2}" > "$O/read.txt" 2>&1 || { echo "⛔ 판독 ($1)"; tail -n 5 "$O/read.txt"; exit 1; }; cat "$O/read.txt" >> "$O/reads.txt"; echo "판독 ✅ ${1%.py} · $(basename "${2%%=*}" .json)"; }
flags() { python3 -B tools/zn/lines/shortlist_check.py "${G[@]}" --json "$O/shortlist.json" >> "$O/reads.txt" || { echo "⛔ 표지의 근거 (shortlist_check.py)"; exit 1; }; }
if [ "$FROM" != page ]; then : > "$O/reads.txt"; fi
for x in "$@"; do s=${x%%=*}; IFS=, read -ra d <<< "${x#*=}"; W+=("${d[@]}"); f=$O/$s.json; F+=("$f"); G+=("db/inputs/$s=${x#*=}"); t=zn_funnel.py; case $s in zn_step2[fh]_*) t=zn_again.py;; esac
  [ "$KIND" = chain ] && [ "$FROM" != page ] && read_one $t "db/inputs/$s" --work "${d[@]}" --json "$f"; done
if [ "$KIND" = step4 ]; then
  if [ "$FROM" != page ]; then read_one zn_strip.py "db/inputs/${1%%=*}" --work "${W[@]}" --json "$J"; python3 -B tools/zn/lines/strip_page.py keep "$J" "db/inputs/${1%%=*}" "${1#*=}" "$K" | tail -n 1; fi
  python3 -B tools/zn/lines/strip_page.py "$J" "$P" "$D" --day "$DN" --where "$WH" | tail -n 1
  python3 -B tools/zn/zn_draw.py fill "$P" | tail -n 1; python3 -B tools/zn/zn_pack.py step4 "$J" "$K" --date "$D" --json "$Q" | tail -n 1
elif [ "$KIND" = order ]; then
  C3=; D3=; AG=(); for x in "$@"; do case $x in zn_step3a_*) A3=${x%%=*}; WA=${x#*=};; zn_step3b_*) B3=${x%%=*}; WB=${x#*=};; zn_step3c_*) C3=${x%%=*}; WC=${x#*=};; zn_step3d_*) D3=${x%%=*}; WD=${x#*=};; esac; done; IFS=, read -ra da <<< "$WA"; IFS=, read -ra db <<< "$WB"
  [ -z "$D3" ] || { IFS=, read -ra dd <<< "$WD"; AG=(--again "db/inputs/$D3" --again_work "${dd[@]}"); }
  if [ "$FROM" != page ]; then
    JB=$J; [ -z "$C3" ] || { JB=$J2; IFS=, read -ra dc <<< "$WC"; }
    flags; SH=(--step4 "$S4" --chain "$CH" --shortlist "$O/shortlist.json"); read_one zn_bind.py "db/inputs/$A3" --work "${da[@]}" "${SH[@]}" --json "$J3"; read_one zn_rank.py "db/inputs/$B3" --work "${db[@]}" --step3a "$J3" "${SH[@]}" "${AG[@]}" --json "$JB"
    [ -z "$C3" ] || read_one zn_rank.py "db/inputs/$C3" --work "${dc[@]}" --step3a "$J3" "${SH[@]}" --after "$JB" --json "$J"
    python3 -B tools/zn/lines/order_page.py keep "$K" "$J3=db/inputs/$A3=$WA" "$JB=db/inputs/$B3=$WB" ${D3:+"$JB=db/inputs/$D3=$WD"} ${C3:+"$J=db/inputs/$C3=$WC"} | tail -n 1; fi
  python3 -B tools/zn/lines/order_page.py "$J" "$P" "$D" --day "$DN" --where "$WH" | tail -n 1
  python3 -B tools/zn/zn_draw.py fill "$P" | tail -n 1; python3 -B tools/zn/zn_pack.py step3 "$J" "$K" --date "$D" --json "$Q" | tail -n 1
elif [ "$KIND" = iodine ]; then
  for x in "$@"; do case $x in zn_step6a_*) A6=${x%%=*}; WA=${x#*=};; zn_step6b_*) B6=${x%%=*}; WB=${x#*=};; esac; done
  if [ "$FROM" != page ]; then
    flags; read_one zn_iodine.py "db/inputs/$A6=$WA" "db/inputs/$B6=$WB" --chain "$CH" --step3 "$S3" --shortlist "$O/shortlist.json" --json "$J"
    python3 -B tools/zn/lines/order_page.py keep "$K" "$J=db/inputs/$A6=$WA" "$J=db/inputs/$B6=$WB" | tail -n 1; fi
  python3 -B tools/zn/lines/iodine_page.py "$J" "$P" "$D" --day "$DN" --where "$WH"
  python3 -B tools/zn/zn_draw.py fill "$P" | tail -n 1; python3 -B tools/zn/zn_pack.py step6 "$J" "$K" --date "$D" --json "$Q" | tail -n 1
elif [ "$KIND" = esp ]; then
  if [ "$FROM" != page ]; then read_one zn_esp.py "${W[@]}" --json "$J"; python3 -B tools/zn/zn_esp.py keep "${W[@]}" --reading "$J" --to "$K" | tail -n 1; fi
  M=$O/maps; if [ -d "$M" ]; then rm -f "$M"/*.png; fi
  python3 -B tools/zn/zn_esp.py maps "${W[@]}" --reading "$J" --out "$M"; python3 -B tools/zn/lines/esp_page.py "$J" "$P" "$D" --day "$DN" --where "$WH" --maps "$M"
  python3 -B tools/zn/zn_pack.py step5 "$J" "$K" --date "$D" --json "$Q" | tail -n 1; python3 -B tools/zn/zn_esp.py bundle "${W[@]}" --reading "$J" --maps "$M" --date "$D" --out "$O/zn_esp_maps_$U.zip"
else
  if [ "$FROM" != page ]; then flags; read_one zn_chain.py "${F[@]}" --shortlist "$O/shortlist.json" --json "$J"; python3 -B tools/zn/zn_chain.py keep "${F[@]}" --work "${W[@]}" --to "$K" --reading "$J" | tail -n 1; fi
  python3 -B tools/zn/lines/chain_page.py "$J" "$P" "$D" --day "$DN" --kept "$K" --where "$WH" | tail -n 1
  python3 -B tools/zn/zn_draw.py fill "$P" | tail -n 1; python3 -B tools/zn/zn_pack.py step2 "$J" "$K" --date "$D" --json "$Q" | tail -n 1
fi
python3 -B tools/zn/zn_pack.py page "$Q" "$P" | tail -n 1; if [ "$KIND" != esp ]; then python3 -B tools/zn/zn_draw.py check "$P" | tail -n 1; fi; python3 -B tools/zn/zn_pack.py check "$Q" "$P" | tail -n 1
for m in "" --dark --phone; do node tools/design/ai_tell_check.js "$P" $m > "$O/tell$m.txt" 2>&1 && w= || w='⚠ '; echo "${w}디자인 점검 ${m:-밝은 바탕}: $(tail -n 1 "$O/tell$m.txt")"; done
if [ "$SHOTS" != 0 ]; then
  for v in "desk 1280 light" "phone 390 light" "dark 1280 dark"; do read -r a b c <<< "$v"
    node -e "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:$b,height:900},colorScheme:'$c'});const p=await c.newPage();await p.goto('file://$ROOT/$P');await p.screenshot({path:'$O/$a.png',fullPage:true});await b.close()})()"; done; echo "화면 $O/{desk,phone,dark}.png"; fi
echo "✅ $P · 남은 일: 화면을 본다 → webapp/data.py 의 COLLAB_REPORTS · webapp/nav.py · 사다리 · kb/NOW.md · 허브 · open_items → 시험 → 올리기"
