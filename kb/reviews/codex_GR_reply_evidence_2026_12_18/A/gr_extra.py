"""Extra GR controls through the original local-only mock Git block.
Requires adjacent gr_collection.py. Run: python3 -IB A/gr_extra.py SOURCE.
No external service. Cases use documentation prefixes and dummy accounts only.
"""
from pathlib import Path
import re
from shlex import quote

h=Path(__file__).with_name("gr_collection.py").read_text(encoding="utf8")
logcases={
 "table_plain":"<table><tr><td>111</td><td>192.0.2.8</td></tr></table>",
 "table_bold":"<table><tr><td>111</td><td>192.0.<b>2.8</b></td></tr></table>",
 "table_nonnumeric":"<table><tr><td>rank</td><td>192.0.<b>2.8</b></td></tr></table>",
 "table_clean":"<table><tr><td>111</td><td>ready <b>now</b></td></tr></table>",
 "break_prefix":"111<br><b>192.0.</b>2.8",
 "break_suffix":"111<br>192.0.<b>2.8</b>",
 "break_plain":"111<br>192.0.2.8",
 "break_clean":"111<br><b>done</b>",
 "md_mixed":"job_111_192.0._**2.8**_",
 "md_full_v6":"job_111_2001:d**b**8:0:0:0:0:0:_7_",
 "md_full_v6_plain":"job_111_2001:db8:0:0:0:0:0:7",
 "md_short_v6":"job_111_2001:d**b**8::_7_",
 "label_ctrl":"job_111_1**92**.0._2.8_",
 "hidden_plus":"job_111_192.0._**2.\U000e01008**_",
 "tag_break":"<span>111</span><br>192.0.<strong>2.8</strong>",
 "table_user":"<table><tr><td>111</td><td>IBB<b>TEST</b>USER</td></tr></table>",
 "table_host":"<table><tr><td>111</td><td>IBB<b>TEST</b>LOGIN</td></tr></table>",
}
h=re.sub(r"(?m)^for name in normal .+; do$", "for name in normal "+" ".join(logcases)+"; do",h)
h=h.replace("      orphan)", "".join("      "+name+") echo "+quote(txt)+' >> "$e";;\n' for name,txt in logcases.items())+"      orphan)")
h=h.replace('    refs=$(git -C',r"""
    if [ "$push" = 1 ] && [ "$name" != normal ]; then
       marker=0
       grep -aRFxq "$(tail -1 "$e")" "$CUR/verify/$dst" && marker=1
    fi
    refs=$(git -C""")
h=h.replace(" print(json.dumps({'block_sha"," for key,txt in logcases.items(): rows[key]['log_line']=txt\n print(json.dumps({'block_sha")
exec(compile(h,'gr_collection.py','exec'))
