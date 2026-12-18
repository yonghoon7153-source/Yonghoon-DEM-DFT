"""GQ-A synthetic concurrent Git writer and address-format controls.
Run python3 -IB A/gq_concurrency.py SOURCE alongside gq_collection.py.
Uses the same local fixture and a purely local mock Git remote.
"""
import re
from pathlib import Path
h=Path(__file__).with_name('gq_collection.py').read_text(encoding='utf8')
cases='normal nested_comment nested_colour first_stamp short_name qe_ghost ref_moved ref_before_read ref_before_err'
h=re.sub(r'(?m)^for name in normal .+; do$', 'for name in '+cases+'; do',h)
h=h.replace('      orphan)',r"""
      nested_comment) echo '<!-- peer 192.0.<b>2.8</b> -->' >> "$e";;
      nested_colour) printf '<!-- peer 192.0.\033[1m2.8\033[0m -->\n' >> "$e";;
      first_stamp) printf 'Program PWSCF v.192.0.2.8 starts on report\n' > "$j0/99_sample.out";;
      short_name) echo 'peer 192.0.<b>2.8</b>' >> "$e";;
      ref_before_read|ref_before_err)
         git -C "$M" -c user.name=synthetic -c user.email=synthetic@example.invalid commit -q --allow-empty -m 'local synthetic unrelated' || exit 26
         git -C "$M" rev-parse HEAD > "$CUR/mock/ref_move_early"
         if [ "$name" = ref_before_err ]; then touch "$CUR/mock/ref_early_error";fi
         mv "$CUR/bin/git" "$CUR/bin/git_base"
         cat > "$CUR/bin/git" <<'SUB'
#!/bin/bash
case " $* " in
  *" fetch "*)
    "$(dirname "$0")/git_base" "$@" || exit $?
    rd=$(dirname "$0")/../mock
    f="${!#}"; f="${f#*:}"
    [[ "$f" == refs/gbfetch/* ]] || exit 45
    "$(dirname "$0")/git_base" -C "$2" update-ref "$f" "$(cat "$rd/ref_move_early")" || exit 44
    touch "$rd/injected"
    if [ -e "$rd/ref_early_error" ];then exit 1;fi
    exit 0;;
esac
exec "$(dirname "$0")/git_base" "$@"
SUB
         chmod +x "$CUR/bin/git";;
      orphan)""")
h=h.replace('    printf \x27CASE %s %s %s %s %s %s %s %s %s %s %s\\n\x27 ',r"""    early=0; foreign=0
    if [ -e "$CUR/mock/injected" ];then
        early=1
        if [ "$(sref_list | awk '{print $2}')" = "$(cat "$CUR/mock/ref_move_early")" ];then ref_kept=1;fi
        if [ "$(git --git-dir="$CUR/origin.git" rev-parse --verify -q "refs/heads/$BR^")" = "$(cat "$CUR/mock/ref_move_early")" ]; then foreign=1;fi
    fi
    printf 'CASE %s %s %s %s %s %s %s %s %s %s %s %s %s\n' """)
h=h.replace('"$stage" "$marker" "$same" "$cleanup_warning" "$ref_kept"','"$stage" "$marker" "$same" "$cleanup_warning" "$ref_kept" "$early" "$foreign"')
h=h.replace('warning,kept=l.split()', 'warning,kept,early,foreign=l.split()').replace('moved_ref_preserved=bool(int(kept)))','moved_ref_preserved=bool(int(kept)),early_ref_moved=bool(int(early)),unrelated_local_parent_pushed=bool(int(foreign)))')
assert 'unrelated_local_parent_pushed' in h and 'early=0; foreign=0' in h
exec(compile(h,'gq_collection.py','exec'))
