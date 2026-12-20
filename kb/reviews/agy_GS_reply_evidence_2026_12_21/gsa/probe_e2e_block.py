"""End-to-end adversarial reproduction against unmodified collection v2 block ba381f6618699818.

Runs inside a temporary local-only fake HOME with a local bare git origin (no network,
no cluster/GPU commands, no repo mutations). Only RFC test addresses (192.0.2.x,
2001:db8::/32, example.invalid) and synthetic harness markers (IBBTESTUSER / IBBTESTLOGIN)
are used.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SRC = Path("/tmp/gs_review_4a09b2d70").resolve()
DOC = SRC / "kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md"
TEST = SRC / "tools/wad/test_stage2_fetch_block_v2.sh"
PROOFS_TOOL = SRC / "tools/wad/gb_relax_parent_proofs.py"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


body = DOC.read_text(encoding="utf-8").split("```bash\n", 1)[1].split("```", 1)[0]
block_sha = sha(body.encode("utf-8"))
harness_sha = sha(TEST.read_bytes())
assert block_sha.startswith("ba381f6618699818"), f"unexpected block sha {block_sha}"
assert harness_sha.startswith("ca648945736eff0a"), f"unexpected harness sha {harness_sha}"

setup_prefix = TEST.read_text(encoding="utf-8").split("\nCASES=")[0]
setup_prefix = re.sub(r"^REPO=.*$", 'REPO="$GS_SOURCE"', setup_prefix, flags=re.M)
setup_prefix = setup_prefix.replace("env -i HOME=", "env -i GIT_ALLOW_PROTOCOL=file HOME=")

CASES_BASH = r'''
ALL_NAMES=(
  normal
  gr_table_bold gr_break_prefix gr_tag_break gr_md_full_v6 gr_table_user gr_table_host
  gr_table_clean gr_break_clean
  ifs_nl_tab
  md_link_simple md_link_paren md_link_ref md_link_img md_link_user md_link_host md_link_v6 md_link_filename
  brk_destroy_link_v4 brk_destroy_param_v4 brk_destroy_base_v4 brk_destroy_track_v4 brk_destroy_col_v4
  brk_destroy_link_v6 brk_destroy_link_user brk_destroy_param_host brk_destroy_br_link
  cond1_style_v4 cond1_script_v4 cond1_textarea_v4 cond1_style_user cond1_script_host
  html5_template_v4 html5_hgroup_v4 html5_xmp_v4 html5_listing_v4 html5_select_v4
  ctl_ff_tag_v4 ctl_ff_em_v4 ctl_ff_user ctl_ff_host ctl_vt_em_v4 ctl_nel_em_v4 ctl_ff_in_tag
  cm_pi_v4 cm_decl_v4 cm_cdata_v4 cm_pi_user cm_pi_filename
  html5_attr_nospace html5_slash_attr html5_slash_space
  ems_tag_under_user ems_tag_under_host ems_tag_under_v6
  w_in_bs_witness
  dash_filename
)

for name in "${ALL_NAMES[@]}"; do
  mk_case "$name" gbrlx111 510111 plain || exit 5
  j0=$(JDOF)
  M=$CH/work/Yonghoon-DEM-DFT
  dst=$RAWP/gbrlx111_510111
  e=$j0/03_gb_relax.err
  cifs=0
  case "$name" in
    normal) ;;
    gr_table_bold) printf '%s\n' '<table><tr><td>111</td><td>192.0.<b>2.8</b></td></tr></table>' >> "$e" ;;
    gr_break_prefix) printf '%s\n' '111<br><b>192.0.</b>2.8' >> "$e" ;;
    gr_tag_break) printf '%s\n' '<span>111</span><br>192.0.<strong>2.8</strong>' >> "$e" ;;
    gr_md_full_v6) printf '%s\n' 'job_111_2001:d**b**8:0:0:0:0:0:_7_' >> "$e" ;;
    gr_table_user) printf '%s\n' '<table><tr><td>111</td><td>IBB<b>TEST</b>USER</td></tr></table>' >> "$e" ;;
    gr_table_host) printf '%s\n' '<table><tr><td>111</td><td>IBB<b>TEST</b>LOGIN</td></tr></table>' >> "$e" ;;
    gr_table_clean) printf '%s\n' '<table><tr><td>111</td><td>ready <b>now</b></td></tr></table>' >> "$e" ;;
    gr_break_clean) printf '%s\n' '111<br><b>done</b>' >> "$e" ;;
    ifs_nl_tab) cifs=1 ;;
    md_link_simple) printf '%s\n' 'peer [192.0.](https://example.invalid)2.8' >> "$e" ;;
    md_link_paren) printf '%s\n' 'peer [192.0.](https://example.invalid/v(1))2.8' >> "$e" ;;
    md_link_ref) printf 'peer [192.0.][r]2.8\n\n[r]: https://example.invalid\n' >> "$e" ;;
    md_link_img) printf '%s\n' 'peer ![192.0.](https://example.invalid/a.png)2.8' >> "$e" ;;
    md_link_user) printf '%s\n' 'peer [IBB](https://example.invalid)TESTUSER' >> "$e" ;;
    md_link_host) printf '%s\n' 'peer [IBB](https://example.invalid)TESTLOGIN' >> "$e" ;;
    md_link_v6) printf '%s\n' 'peer [2001:db8:](https://example.invalid)0:0:0:0:0:7' >> "$e" ;;
    md_link_filename) echo note > "$j0/peer_[192.0.](x)2.8.txt" ;;
    brk_destroy_link_v4) printf '%s\n' '<div>111</div><div>192.0.<link>2.8</div>' >> "$e" ;;
    brk_destroy_param_v4) printf '%s\n' '<table><tr><td>111</td><td>192.0.<param name="x">2.8</td></tr></table>' >> "$e" ;;
    brk_destroy_base_v4) printf '%s\n' '<div>111</div><div>192.0.<base>2.8</div>' >> "$e" ;;
    brk_destroy_track_v4) printf '%s\n' '<table><tr><td>111</td><td>192.0.<track>2.8</td></tr></table>' >> "$e" ;;
    brk_destroy_col_v4) printf '%s\n' '<table><tr><td>111</td><td>192.0.<col>2.8</td></tr></table>' >> "$e" ;;
    brk_destroy_link_v6) printf '%s\n' '<table><tr><td>111</td><td>2001:db8:0:0:0:0:0:<link>7</td></tr></table>' >> "$e" ;;
    brk_destroy_link_user) printf '%s\n' '<table><tr><td>111</td><td>IBB<link>TESTUSER</td></tr></table>' >> "$e" ;;
    brk_destroy_param_host) printf '%s\n' '<table><tr><td>111</td><td>IBB<param name="a">TESTLOGIN</td></tr></table>' >> "$e" ;;
    brk_destroy_br_link) printf '%s\n' '111<br/><i>192.0.</i><link>2.8' >> "$e" ;;
    cond1_style_v4) printf '%s\n' '<style>111</style><b>192.0.</b>2.8' >> "$e" ;;
    cond1_script_v4) printf '%s\n' '<script>111</script><b>192.0.</b>2.8' >> "$e" ;;
    cond1_textarea_v4) printf '%s\n' '<textarea>111</textarea><b>192.0.</b>2.8' >> "$e" ;;
    cond1_style_user) printf '%s\n' '<style>111</style>IBB<b>TEST</b>USER' >> "$e" ;;
    cond1_script_host) printf '%s\n' '<script>111</script>IBB<b>TEST</b>LOGIN' >> "$e" ;;
    html5_template_v4) printf '%s\n' '<template>111</template><b>192.0.</b>2.8' >> "$e" ;;
    html5_hgroup_v4) printf '%s\n' '<hgroup>111</hgroup><b>192.0.</b>2.8' >> "$e" ;;
    html5_xmp_v4) printf '%s\n' '<xmp>111</xmp><b>192.0.</b>2.8' >> "$e" ;;
    html5_listing_v4) printf '%s\n' '<listing>111</listing><b>192.0.</b>2.8' >> "$e" ;;
    html5_select_v4) printf '%s\n' '<select>111</select><b>192.0.</b>2.8' >> "$e" ;;
    ctl_ff_tag_v4) printf '111\014192.0.<b>2.8</b>\n' >> "$e" ;;
    ctl_ff_em_v4) printf '111\014192.0.*2.8*\n' >> "$e" ;;
    ctl_ff_user) printf '111\014IBB*TEST*USER\n' >> "$e" ;;
    ctl_ff_host) printf '111\014IBB<b>TEST</b>LOGIN\n' >> "$e" ;;
    ctl_vt_em_v4) printf '111\013192.0.*2.8*\n' >> "$e" ;;
    ctl_nel_em_v4) printf '111\302\205192.0.*2.8*\n' >> "$e" ;;
    ctl_ff_in_tag) printf '192.0.<b\014class="x">2.8</b>\n' >> "$e" ;;
    cm_pi_v4) printf '%s\n' '192.0.<?pi?>2.8' >> "$e" ;;
    cm_decl_v4) printf '%s\n' '192.0.<!A x>2.8' >> "$e" ;;
    cm_cdata_v4) printf '%s\n' '192.0.<![CDATA[]]>2.8' >> "$e" ;;
    cm_pi_user) printf '%s\n' 'IBB<?pi?>TESTUSER' >> "$e" ;;
    cm_pi_filename) echo note > "$j0/192.0.<?pi?>2.8.txt" ;;
    html5_attr_nospace) printf '%s\n' '192.0.<b class="x"id="y">2.8</b>' >> "$e" ;;
    html5_slash_attr) printf '%s\n' '192.0.<b/class=x>2.8</b>' >> "$e" ;;
    html5_slash_space) printf '%s\n' '192.0.<b/ >2.8</b>' >> "$e" ;;
    ems_tag_under_user) printf '%s\n' '<b>111</b>_<i>IBB</i><b>__TEST__</b>USER' >> "$e" ;;
    ems_tag_under_host) printf '%s\n' '<b>111</b>_<i>IBB</i><b>__TEST__</b>LOGIN' >> "$e" ;;
    ems_tag_under_v6) printf '%s\n' '<b>111</b>_<i>2001</i>:d<b>__b__</b>8:0:0:0:0:0:7' >> "$e" ;;
    w_in_bs_witness) printf '%s\n' '111<td id=* class=_ title=~><b>192.0.</b>2.8</td>' >> "$e" ;;
    dash_filename) echo note > "$j0/-note.txt" ;;
  esac

  if [ "$cifs" = 1 ]; then
    b=$'IFS=$\'\\n\\t\'\n'"$BLOCK"
    run_block "$b"
    rc=$?
  else
    run_block
    rc=$?
  fi

  same=0; remote_same >/dev/null && same=1
  push=0; origin_unchanged || push=1
  proof_rc=-1
  marker=0
  if [ "$push" = 1 ]; then
    rm -rf "$CUR/vcheck"
    git clone -q -b "$BR" "$CUR/origin.git" "$CUR/vcheck" 2>/dev/null
    if [ -d "$CUR/vcheck/$dst" ]; then
      if grep -aREq '192[.]0[.]|2001:|2001</i>:|IBB.*TEST|TESTUSER|TESTLOGIN' "$CUR/vcheck/$dst" || ls "$CUR/vcheck/$dst" | grep -Eq '192[.]0[.]'; then
        marker=1
      fi
      if [ "$name" = ifs_nl_tab ]; then
        proof_line=$(grep -m1 '^BOUND ' "$CUR/vcheck/$dst/redaction_proof.txt" 2>/dev/null || echo "MISSING")
        python3 -I "$GS_PROOFS_TOOL" redaction --dir "$CUR/vcheck/$dst" > "$CUR/proof_out.txt" 2>&1
        proof_rc=$?
        printf 'IFS_PROOF_LINE %s\n' "$proof_line"
        printf 'IFS_PROOF_OUT %s\n' "$(tr '\n' '|' < "$CUR/proof_out.txt")"
        printf 'IFS_SUMMARY %s\n' "$(grep -m1 '✓ 파일 ' "$CUR/out.txt" || true)"
        printf 'IFS_STDERR_HIT %s\n' "$(grep -m1 'sha256sum:' "$CUR/out.txt" || true)"
      fi
    fi
  fi
  refs=$(git -C "$M" for-each-ref --format='%(refname)' refs/gbfetch | wc -l)
  stage=$(grep -a '^== ' "$CUR/out.txt" | tail -1 | cut -c4-6)
  printf 'CASE %s rc=%s push=%s marker=%s same=%s refs=%s stage=%s proof_rc=%s\n' \
    "$name" "$rc" "$push" "$marker" "$same" "$refs" "${stage:-?}" "$proof_rc"
done
'''

script = setup_prefix + "\n" + CASES_BASH

with tempfile.TemporaryDirectory(prefix="gs_e2e_") as tmp:
    env = dict(
        PATH="/tmp/venv_agy_theta/bin:" + os.environ["PATH"],
        HOME=tmp,
        TMPDIR=tmp,
        LANG="C.UTF-8",
        PYTHONUTF8="1",
        PYTHONDONTWRITEBYTECODE="1",
        GS_SOURCE=str(SRC),
        GS_PROOFS_TOOL=str(PROOFS_TOOL),
        GIT_ALLOW_PROTOCOL="file",
        GIT_CONFIG_GLOBAL="/dev/null",
        GIT_CONFIG_NOSYSTEM="1",
        HF_HUB_OFFLINE="1",
        OPENBLAS_NUM_THREADS="1",
        CUDA_VISIBLE_DEVICES="",
    )
    run = subprocess.run(
        ["bash", "--noprofile", "--norc", "-s"],
        cwd=tmp,
        input=script,
        env=env,
        capture_output=True,
        text=True,
        errors="replace",
        timeout=300,
    )
    if run.returncode != 0:
        print("STDERR:", run.stderr[-1500:], file=sys.stderr)
        print("STDOUT:", run.stdout[-1500:], file=sys.stderr)
        sys.exit(run.returncode)

rows = {}
ifs_details = {}
for line in run.stdout.splitlines():
    if line.startswith("CASE "):
        parts = line.split()
        name = parts[1]
        kv = dict(p.split("=", 1) for p in parts[2:])
        rows[name] = {
            "rc": int(kv["rc"]),
            "pushed_to_origin": kv["push"] == "1",
            "marker_in_remote": kv["marker"] == "1",
            "remote_bytes_same": kv["same"] == "1",
            "refs_left": int(kv["refs"]),
            "last_phase": kv["stage"],
            "proof_rc": int(kv["proof_rc"]),
        }
    elif line.startswith("IFS_"):
        k, _, v = line.partition(" ")
        ifs_details[k] = v

out = {
    "block_sha256": block_sha,
    "harness_sha256": harness_sha,
    "total_cases": len(rows),
    "ifs_nl_tab_details": ifs_details,
    "cases": rows,
}
Path("/tmp/gs_probe_A/e2e_repro.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"Total E2E cases: {len(rows)}")
print("\n=== PUSHED TO MOCK ORIGIN (rc=0, pushed=True) ===")
for k, v in rows.items():
    if v["pushed_to_origin"]:
        print(f"  [PUSHED]  {k:26s} rc={v['rc']} marker={v['marker_in_remote']} phase={v['last_phase']} proof_rc={v['proof_rc']}")
print("\n=== BLOCKED (pushed=False) ===")
for k, v in rows.items():
    if not v["pushed_to_origin"]:
        print(f"  [BLOCKED] {k:26s} rc={v['rc']} same={v['remote_bytes_same']} refs={v['refs_left']} phase={v['last_phase']}")
if ifs_details:
    print("\n=== IFS=$'\\n\\t' DETAILS ===")
    print(json.dumps(ifs_details, indent=2, ensure_ascii=False))
