#!/usr/bin/env python3
"""Probe 03:
1. Inspect Stage-2 guard code vs theta §4 hz guard (for §3 two-guard comparison)
2. Verify all remaining edge cases (JSON single-quote 3-span, IPv6 RFL, E2E RX red+scan, O(N^2) curve, ext 512 cap, realistic clean UMA/PyTorch/ASE/kgy logs)
3. Check system tools/parsers (without modifying anything outside /tmp/gt_clean_run/gtb1)
"""
import json
import os
import pathlib
import subprocess
import tempfile
import time

DOC = pathlib.Path("/tmp/gt_review_bd8e7d0cf/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")
STAGE2 = pathlib.Path("/tmp/gt_review_bd8e7d0cf/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md")
PY = "/tmp/venv_agy_theta/bin/python"


def extract_rx():
    md = DOC.read_text(encoding="utf-8")
    i = md.index("\n## 4.")
    a = md.index("\n```bash\n", i) + len("\n```bash\n")
    b = md.index("\n```\n", a) + 1
    sec4 = md[a:b]
    j = sec4.index("RX='") + 4
    k = sec4.index("sys.exit(2)'\nSJ='", j) + len("sys.exit(2)")
    return sec4[j:k]


def run_rx(rx_code, content, filename="run.log",
           home="/home/alice", hp="/home/alice", gh="/home/alice",
           names="alice alice", hosts="synth-node-07.example.invalid synth-node-07 synth-node-07",
           ips="192.0.2.10 2001:db8::10", timeout=5.0):
    with tempfile.TemporaryDirectory(prefix="gtb1p3_") as td:
        fp = os.path.join(td, filename)
        with open(fp, "wb") as fh:
            fh.write(content.encode("utf-8", "surrogateescape"))
        t0 = time.perf_counter()
        try:
            p = subprocess.run(
                [PY, "-I", "-c", rx_code, "scan", home, hp, gh, names, hosts, ips, fp],
                capture_output=True, text=True, timeout=timeout
            )
            dt = time.perf_counter() - t0
            return {"rc": p.returncode, "out": p.stdout.strip(), "err": p.stderr.strip(), "dt_ms": round(dt * 1000, 2), "timeout": False}
        except subprocess.TimeoutExpired:
            dt = time.perf_counter() - t0
            return {"rc": -999, "out": "", "err": "TIMEOUT", "dt_ms": round(dt * 1000, 2), "timeout": True}


def main():
    # 1. Extract Stage-2 Python scanner guard code
    s2 = STAGE2.read_text(encoding="utf-8").splitlines()
    print("=== STAGE-2 GUARD CODE (from dem_req03_stage2_fetch_block_v2_2026_12_15.md) ===")
    guard_lines = []
    for idx, ln in enumerate(s2, 1):
        if "def " in ln or "guard" in ln.lower() or "서식이 주소" in ln or "GRD" in ln or "FMT" in ln:
            if idx > 400:  # inside code block
                guard_lines.append((idx, ln))
    for idx, ln in guard_lines[:40]:
        print(f"  L{idx}: {ln}")

    # Find the guard function block in stage2
    s2_block_lines = []
    for idx, ln in enumerate(s2, 1):
        if idx >= 450 and ("서식이 주소" in ln or "def guard" in ln or "def fmt" in ln or "def unres" in ln or "def _g" in ln):
            start = max(450, idx - 60)
            end = min(len(s2), idx + 30)
            s2_block_lines = [(k, s2[k - 1]) for k in range(start, end + 1)]
            break
    print("\n--- Stage-2 guard snippet ---")
    for k, ln in s2_block_lines:
        print(f"  {k}: {ln}")

    rx = extract_rx()

    # 2. Verify remaining edge cases
    print("\n=== EXTRA BYPASS VERIFICATIONS ===")
    extra_cases = [
        ("JSON1b_3span_singlequote_in_json", json.dumps({"msg": "`[x](u` '[y](( [192.0.](https://example.invalid/v(1))2.8') ))"}), "run.json"),
        ("RFL2b_outer_swallows_shortcut_v6_8grp", "peer [x [2001:db8:0:0:0:0:0:]7]\n\n[2001:db8:0:0:0:0:0:]: https://example.invalid", "run.log"),
        ("RFL8_nested_ref_with_tab_ws_in_def", "peer [a [b] 192.0.][r]2.8\n\n\t[r]: https://example.invalid", "run.log"),
        ("RFL9_shortcut_in_ul_star", "peer [192.0.]2.8\n\n* [192.0.]: https://example.invalid", "run.log"),
        ("RFL10_shortcut_in_ul_plus", "peer [192.0.]2.8\n\n+ [192.0.]: https://example.invalid", "run.log"),
        ("RFL11_shortcut_in_ol_paren", "peer [192.0.]2.8\n\n1) [192.0.]: https://example.invalid", "run.log"),
        ("D9_3span_singlequote_singleline", "`[x](u` '[y](( [192.0.](https://example.invalid/v(1))2.8') ))", "run.log"),
        ("D10_3span_no_codespan_autolink_fail", '<a href="x"> [x](u "[y](( [192.0.](https://example.invalid/v(1))2.8") ))', "run.log"),
        ("C18_hz_unquoted_squote_plus_bold", "peer 192.0.**<b title=a'b>**2.8</b>", "run.log"),
        ("C19_hz_multiline_comment_prefix_br", "111<br>192.<style\n>x</style>0.2.8", "run.log"),
        ("C20_hz_multiline_style_slash_end", "111<style>\n9\n</style/><b>192.0.</b>2.8", "run.log"),
        ("C21_hz_fullwidth_lt_newline_tag", "111<br>192.0.\uff1cb\nclass=x>2.8</b>", "run.log"),
        ("A20_style_endtag_tab_attr", "192.0.<style>x</style\ta>2.8", "run.log"),
        ("A21_style_endtag_newline_attr", "192.0.<style>x</style\na>2.8", "run.log"),
        ("A22_script_endtag_attr_eq", '192.0.<script>x</script a="1">2.8', "run.log"),
        ("A23_template_nested_3deep", "192.0.<template><template><template></template></template>x</template>2.8", "run.log"),
        ("B12_bogus_end_underscore", "peer 192.0.</_>2.8", "run.log"),
        ("B13_bogus_end_colon", "peer 192.0.</:>2.8", "run.log"),
        ("B14_bogus_end_lt", "peer 192.0.</<>2.8", "run.log"),
        # Check whether 192.0.<b/class=x>2.8 (HTML5 slash after tagname) works
        ("H1_html5_slash_attr", "peer 192.0.<b/class=x>2.8</b>", "run.log"),
        ("H2_html5_unquoted_gt_inside_comment", "peer 192.0.<!--a>b-->2.8", "run.log"),
        # Check HTML5 RCDATA/RAWTEXT: <title> or <style> inside <div> with unclosed?
        ("H3_unclosed_style_hides_prefix", "<style>111\n192.0.2.8", "run.log"),
        # Check 2-char account with hz on various constructs
        ("H4_2char_acct_multiline", "111<br>a<b\nclass=x>b</b>", "run.log"),
        # Check ext 512-cap: 10 nested/crossing multiline links
        ("EXT_512_nested", " ".join(f"[a{i}](u \"[b{i}]((\n[c{i}](v(1)) \") ))" for i in range(10)), "run.log"),
    ]
    extra_res = {}
    for name, txt, fn in extra_cases:
        kw = {}
        if name == "H4_2char_acct_multiline":
            kw = dict(home="/opt/work", hp="/opt/work", gh="/opt/work", names="ab ab")
        r = run_rx(rx, txt, filename=fn, **kw)
        extra_res[name] = {"input": txt, "filename": fn, **r}
        tag = "BYPASS rc=0!" if r["rc"] == 0 else f"stopped rc={r['rc']}"
        print(f"  [{tag}] {name}: {r['out']}")

    # 3. Quadratic scaling confirmation for CMT / HID
    print("\n=== O(N^2) SCALING CURVE FOR CMT / HID ===")
    quad = []
    for n in (1000, 2000, 4000, 8000):
        payload = "<style>" * n
        r = run_rx(rx, payload, timeout=15.0)
        quad.append({"n": n, "len": len(payload), **r})
        print(f"  '<style>' * {n} (len={len(payload)}): rc={r['rc']} dt={r['dt_ms']}ms timeout={r['timeout']}")
        if r["timeout"]:
            break

    # 4. Realistic clean UMA / PyTorch / ASE / kgy log files (all synthetic, NO real W values)
    print("\n=== REALISTIC SYNTHETIC KGY/UMA/PYTORCH/ASE LOG SUITE ===")
    synthetic_files = {
        "node.txt": (
            "공유 RTX 3090 한 장\n"
            "commit 0123456789abcdef0123456789abcdef01234567 · 드라이버 sha256 " + "a" * 64 + "\n"
            "실행기 sha256 " + "b" * 64 + "\n"
            "코드 사본 sha256 목록 " + "c" * 64 + " (블록 핀 · 시작 직전 다시 대조)\n"
            "MODE=v1-run PLANE=- CPU=4 HF_HUB_OFFLINE=1\n"
            "torch==2.8.0+cu128 ase==3.24.0 fairchem-core==2.2.0 driver=550.54.15 cuda=12.8\n"
        ),
        "gates.txt": (
            "GATE preflight=PASS\n"
            "GATE mem_mib=5700 <= 8000\n"
            "GATE util_pct=61 <= 100\n"
            "GATE 0.2<G/B<1.0 ok\n"
            "GATE 0.0001<err ok\n"
        ),
        "chain.log": (
            "[2026-12-21T06:30:48+0900] start ~/work/runs/gbthv1_20261221_063048\n"
            "[2026-12-21T06:30:49+0900] preflight ok\n"
            "[2026-12-21T06:31:40+0900] sealed 15/15 RC=0\n"
        ),
        "run.log": (
            "UserWarning: torch.meshgrid: in an upcoming release, it will be required to pass the indexing argument.\n"
            "  File \"~/apps/miniforge3/envs/uma/lib/python3.12/site-packages/torch/functional.py\", line 512, in meshgrid\n"
            "  File \"<frozen importlib._bootstrap>\", line 488, in _call_with_frames_removed\n"
            "  dtype=<class 'torch.float32'>, device=cuda:0, shape=torch.Size([192, 3])\n"
            "  out = self.blocks[i](\n"
            "      x, edge_index=ei)\n"
            "  step 01/15 elapsed=3.12s max_mem=5712MiB\n"
            "  done 15/15\n"
        ),
        "preflight.log": (
            "torch 2.8.0+cu128 cuda available=True device=NVIDIA GeForce RTX 3090\n"
            "offline HF_HUB_OFFLINE=1 checkpoint loaded sha256=" + "d" * 64 + "\n"
            "ase.io.extxyz ok, atoms=192, pbc=[True, True, True]\n"
        ),
        "gpumem.csv": "ts,used_mib,total_mib\n2026-12-21T06:30:50+0900,5712,24576\n",
        "gpu_ours.csv": "ts,pid,used_mib\n2026-12-21T06:30:50+0900,12345,5712\n",
        "done.txt": "RC=0 WALL_S=52 START=2026-12-21T06:30:48+0900 END=2026-12-21T06:31:40+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n",
        "progress.txt": "verdict=봉인 끝\nsealed_sha256=" + "e" * 64 + "\n",
        "v1_uma_energies.json": json.dumps({
            "driver_sha256": "a" * 64,
            "calc": {
                "checkpoint_sha256": "d" * 64,
                "checkpoint": {"sha256": "d" * 64, "source": "loaded_calc"},
                "loaded_checkpoint_sha256": "d" * 64,
            },
            "meta": {"torch": "2.8.0+cu128", "ase": "3.24.0"},
        }, indent=2),
    }
    synth_res = {}
    for fn, body in synthetic_files.items():
        r = run_rx(rx, body, filename=fn)
        synth_res[fn] = r
        print(f"  synth {fn}: rc={r['rc']} dt={r['dt_ms']}ms out={r['out']}")

    # 5. Check real realistic Python/PyTorch/ASE warning lines that MIGHT trip hz or CLS
    # e.g., with typical Linux hostname like "gpu-node-01" or "kgy-gpu" or home "/home/alice"
    real_warn_cases = [
        ("W1_hostname_gpu_in_log", "if gpu<n_gpus: break", "gpu-node-01 gpu-node-01"),
        ("W2_hostname_node_in_log", "assert node<max_nodes", "gpu-node-01 gpu-node-01"),
        ("W3_home_ome_in_log", "if some<limit: warn()", "synth-node-07 synth-node-07"),
        ("W4_home_ome_outcome", "outcome<threshold", "synth-node-07 synth-node-07"),
        ("W5_home_ome_isomer", "isomer<cutoff", "synth-node-07 synth-node-07"),
        ("W6_version_lt_pkg", "packaging: torch==2.8.0<3.0", "synth-node-07 synth-node-07"),
        ("W7_version_lt_str", "packaging: fairchem>=2.0.0,<next", "synth-node-07 synth-node-07"),
        ("W8_ase_repr_multiline", "<Atoms(symbols='Li6PS5Cl',\n  pbc=True)>", "synth-node-07 synth-node-07"),
        ("W9_torch_repr_multiline", "<class 'torch.Tensor'\n  device='cuda:0'>", "synth-node-07 synth-node-07"),
        ("W10_python_dict_getitem_call", "val = d[k[0]][m](x)", "synth-node-07 synth-node-07"),
        ("W11_python_3level_bracket_call", "val = a[b[c[0]]](x)", "synth-node-07 synth-node-07"),
        ("W12_cpp_stacktrace_unclosed", "c10::Error: std::vector<c10::IValue", "synth-node-07 synth-node-07"),
        ("W13_timestamp_colon_lt", "06:30:48<INFO starting", "synth-node-07 synth-node-07"),
    ]
    print("\n=== REALISTIC WARNING / TRACEBACK FALSE-POSITIVE PROBE ===")
    warn_res = {}
    for name, txt, h in real_warn_cases:
        r = run_rx(rx, txt, hosts=h)
        warn_res[name] = {"input": txt, "hosts": h, **r}
        print(f"  [{'FALSE STOP' if r['rc']!=0 else 'ok'}] {name}: rc={r['rc']} out={r['out']}")

    out = {
        "stage2_guard_snippet": s2_block_lines,
        "extra_cases": extra_res,
        "quadratic_scaling": quad,
        "synthetic_files": synth_res,
        "warn_fp_cases": warn_res,
    }
    out_path = pathlib.Path("/tmp/gt_clean_run/gtb1/probe_03_stage2_guard_and_repros.json")
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved {out_path}")


if __name__ == "__main__":
    main()
