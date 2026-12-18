"""Targeted GP edge controls, synthetic Linux file-only harness.
Run: python3 -IB A/gq_focus.py SOURCE  (requires adjacent gq_collection.py).
The pinned collection block is unmodified. Only fixture inputs and one fake Git
status are varied. Test-network literals only.
"""
from pathlib import Path
import re
h=Path(__file__).with_name('gq_collection.py').read_text(encoding='utf8')
cases=('normal qe_first ordinary markdown markdown_prefix markdown_suffix namesplit '
 'commented_prefix code_prefix ip_attr bold_in_tag md_tag comment_tag dcs_insert '
 'hidden_char soft_hyphen hidden_selector wrong_utf8 wrong_utf8_marker csi_control '
 'sparse_prefix ip6_prefix ip6_ctrl named_host named_account host_ctrl account_ctrl html_title cmt_bad ansi_attr '
 'lsr_empty_err lsr_late_err lsr_broken_line lsr_twin lsr_ok')
h=re.sub(r'(?m)^for name in normal .+; do$', 'for name in '+cases+'; do',h)
h=h.replace('      orphan)',r"""
      ordinary) echo 'job_111_192.0.2.8' >> "$e";;
      markdown) echo 'peer 192.0.**2.8**' >> "$e";;
      markdown_prefix) echo 'job_111_192.0.**2.8**' >> "$e";;
      markdown_suffix) echo 'peer 192.0.**2.8**_111' >> "$e";;
      namesplit) echo 'test' > "$j0/job_111_192.0.**2.8**.log";;
      commented_prefix) echo '<!-- job_111_192.0.**2.8** -->' >> "$e";;
      code_prefix) echo 'rank_4_192.0.~~2.8~~' >> "$e";;
      ip_attr) echo '<span title="peer 192.0.**2.8**">text</span>' >> "$e";;
      bold_in_tag) echo 'peer 192.0.<**b**>2.8</b>' >> "$e";;
      md_tag) echo 'peer 192.0.<_b_>2.8</b>' >> "$e";;
      comment_tag) echo 'peer 192.0.<b><!-- note -->2.8</b>' >>"$e";;
      dcs_insert) printf 'peer 192.0.\033Pmissing\n2.8\n' >> "$e";;
      hidden_char) printf 'peer 192.0.\315\2172.8\n' >> "$e";; # U+034F
      soft_hyphen) printf 'peer 192.0.\302\2552.8\n' >> "$e";;
      hidden_selector) printf 'peer 192.0.\357\270\2172.8\n' >> "$e";; # U+FE0F
      wrong_utf8) printf 'peer 192.0.\3772.8\n' >> "$e";;
      wrong_utf8_marker) printf 'note \377 peer 192.0.\23331m2.8\n' >> "$e";;
      csi_control) printf 'peer 192.0.\033[31\n2.8\n' >> "$e";;
      sparse_prefix) echo 'job_111_192.0.<b>2.8</b>' >> "$e";;
      ip6_prefix) echo 'job_111_2001:db8:**:7**' >> "$e";;
      ip6_ctrl) echo 'job_111_2001:db8::7' >> "$e";;
      host_ctrl) echo 'job_111_IBBTESTLOGIN' >> "$e";;
      account_ctrl) echo 'job_111_IBBTESTUSER' >> "$e";;
      named_account) echo 'job_111_IBB**TEST**USER' >> "$e";;
      named_host) echo 'job_111_IBB**TEST**LOGIN' >> "$e";;
      html_title) echo '<span title="peer 192.0.<b>2.8</b>">t</span>' >> "$e";;
      cmt_bad) echo '<span title="<!-- unclosed">x</span>' >> "$e";;
      ansi_attr) printf 'peer 192.0.<span title="\033[31mX">2.8</span>\n' >> "$e";;
      lsr_*)
         echo "$name" > "$CUR/mock/lsrcase"
         mv "$CUR/bin/git" "$CUR/bin/git_base"
         cat > "$CUR/bin/git" <<'SUB'
#!/bin/bash
case " $* " in
  *" ls-remote "*)
    rd=$(dirname "$0")/../mock
    gitbase=$(dirname "$0")/git_base
    [ "$GIT_TERMINAL_PROMPT" = 0 ] || exit 47
    mode=$(cat "$rd/lsrcase")
    touch "$rd/queried"
    case "$mode" in
      lsr_empty_err) exit 128;;
      lsr_late_err) "$gitbase" "$@" || exit 50; exit 128;;
      lsr_broken_line) "$gitbase" "$@" | sed 's/$/ extra/';exit 0;;
      lsr_twin) "$gitbase" "$@" || exit 50; "$gitbase" "$@"; exit $?;;
      lsr_ok) "$gitbase" "$@"; exit $?;;
    esac;;
esac
exec "$(dirname "$0")/git_base" "$@"
SUB
         chmod +x "$CUR/bin/git";;
      orphan)""")
h=h.replace('    rc=$?\n    same=',r'''    rc=$?
    case "$name" in lsr_*) test -e "$CUR/mock/queried" || exit 51;; esac
    same=''')
h=h.replace("    refs=$(git -C",r'''    if [ "$push" = 1 ] && [ -d "$CUR/verify/$dst" ]; then
        if [ -f "$CUR/verify/$dst/job_111_192.0.**2.8**.log" ] || grep -aREq '192[.]0[.]|2001:db8:|IBB\*\*TEST' "$CUR/verify/$dst";then marker=1;fi
    fi
    refs=$(git -C''')
assert 'lsr_empty_err)' in h and 'refs=$(git -C' in h and 'mock/queried' in h
exec(compile(h,'gq_collection.py','exec'))
