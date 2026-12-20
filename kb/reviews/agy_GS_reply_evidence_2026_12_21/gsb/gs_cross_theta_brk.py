#!/usr/bin/env python3
"""Cross-test GS-A's over-broad and under-broad BRK cases against theta §4 RX directly."""
import json, pathlib, re, subprocess, tempfile

ROOT = pathlib.Path("/tmp/gs_review_4a09b2d70")
txt = (ROOT / "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md").read_text(encoding="utf-8")
m4 = re.search(r"^## 4\.", txt, re.M)
blk4 = re.search(r"```bash\n(.*?)\n```", txt[m4.end():], re.S).group(1)
rx_m = re.search(r"\nRX='(.*?)'\nSJ='", blk4, re.S)
assert rx_m, "RX='...' not found"
rx_src = rx_m.group(1)

# Check how RX is invoked in blk4
inv = [l for l in blk4.splitlines() if '"$RX"' in l]
print("RX_INVOCATIONS:", inv)

cases = {
    "theta_brk_overbroad_link_v4": "<div>111</div><div>192.0.<link>2.8</div>",
    "theta_brk_overbroad_param_v4": '<table><tr><td>111</td><td>192.0.<param name="x">2.8</td></tr></table>',
    "theta_brk_overbroad_base_v4": "<div>111</div><div>192.0.<base>2.8</div>",
    "theta_brk_overbroad_col_v4": "<table><tr><td>111</td><td>192.0.<col>2.8</td></tr></table>",
    "theta_brk_overbroad_link_v6": "<table><tr><td>111</td><td>2001:db8:0:0:0:0:0:<link>7</td></tr></table>",
    "theta_brk_overbroad_link_user": "<table><tr><td>111</td><td>ali<link>ce</td></tr></table>",
    "theta_brk_overbroad_link_host": "<table><tr><td>111</td><td>bo<link>x</td></tr></table>",
    "theta_brk_underbroad_style_v4": "<style>111</style><b>192.0.</b>2.8",
    "theta_brk_underbroad_script_v4": "<script>111</script><b>192.0.</b>2.8",
    "theta_brk_underbroad_textarea_v4": "<textarea>111</textarea><b>192.0.</b>2.8",
    "theta_brk_underbroad_template_v4": "<template>111</template><b>192.0.</b>2.8",
    "theta_brk_underbroad_hgroup_v4": "<hgroup>111</hgroup><b>192.0.</b>2.8",
    "theta_brk_ctl_ff_v4": "111\x0c192.0.<b>2.8</b>",
    "theta_brk_ctl_ff_em_v4": "111\x0c192.0.*2.8*",
    "theta_brk_gr_control_br_v4": "111<br><b>192.0.</b>2.8",
}

results = {}
with tempfile.TemporaryDirectory() as td:
    tdp = pathlib.Path(td)
    for name, content in cases.items():
        d = tdp / name
        (d / "raw" / "seal").mkdir(parents=True)
        (d / "raw" / "log").mkdir(parents=True)
        (d / "out").mkdir(parents=True)
        (d / "raw" / "log" / "run.log").write_text(content + "\n", encoding="utf-8")
        # Invoke RX with exact args from blk4: mode, home, hp, gh, names, hosts, ips, path
        r = subprocess.run(
            [
                "/tmp/venv_agy_theta/bin/python", "-I", "-c", rx_src,
                "scan", "/home/alice", "/home/alice", "/home/alice",
                "alice alice", "box.example.invalid box box", "192.0.2.1 2001:db8::1",
                str(d / "raw" / "log"),
            ],
            capture_output=True, text=True,
        )
        results[name] = {"rc": r.returncode, "out": (r.stdout + r.stderr).strip()[:200]}
        print(f"THETA_RX {name:35s} -> rc={r.returncode} | {results[name]['out']}")

pathlib.Path("/tmp/gs_probe_B/probe_08_theta_brk_cross.json").write_text(
    json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
)
