#!/usr/bin/env python3
"""End-to-end (E2E) verification that representative P1 bypasses pass the FULL
theta §4 retrieval block (FET, f126e98aca496fec) at commit bd8e7d0cf and push
unredacted RFC test payloads (192.0.2.x, 2001:db8::/32, kgy, synth-node-07, /home/alice)
to an isolated mock origin.git inside /tmp/gt_clean_run/gtb1.

Uses ONLY RFC test addresses and synthetic fixture files (ZERO real W values).
"""
import hashlib
import json
import os
import pathlib
import shutil
import stat
import subprocess
import tempfile

DOC = pathlib.Path("/tmp/gt_review_bd8e7d0cf/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")
TEST_SH = pathlib.Path("/tmp/gt_review_bd8e7d0cf/tools/wad/test_theta_v1_kgy_block.sh")
PY = "/tmp/venv_agy_theta/bin/python"


def extract_block(md_text: str, heading: str) -> str:
    i = md_text.index("\n" + heading)
    a = md_text.index("\n```bash\n", i) + len("\n```bash\n")
    b = md_text.index("\n```\n", a) + 1
    return md_text[a:b]


def parse_pins(sec4: str):
    def get_var(name):
        prefix = name + "="
        for ln in sec4.splitlines():
            if ln.startswith(prefix):
                return ln[len(prefix):].strip().strip("'")
        raise ValueError(name)
    # PIN_IN is multiline single-quoted
    a = sec4.index("PIN_IN='") + len("PIN_IN='")
    b = sec4.index("'\nDRV_SHA=", a)
    pin_in = sec4[a:b]
    return {
        "PIN_IN": pin_in,
        "DRV_SHA": get_var("DRV_SHA"),
        "RUN_SHA": get_var("RUN_SHA"),
        "CODE_SHA": get_var("CODE_SHA"),
        "CK": get_var("CK"),
        "VOID": get_var("VOID"),
    }


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def run_e2e_case(sec4: str, pins: dict, case_id: str, payload: str, target_file: str = "run.log"):
    with tempfile.TemporaryDirectory(prefix=f"gtb1_e2e_{case_id}_") as td:
        td_p = pathlib.Path(td)
        home = td_p / "home"
        kbin = td_p / "kbin"
        origin = td_p / "origin.git"
        work_clone = td_p / "main_clone"
        wt = home / "work" / "wt_gbth"
        runs = home / "work" / "runs"
        jid = "20261221_120000"
        jdir = runs / f"gbthv1_{jid}"
        (jdir / "in").mkdir(parents=True)
        (jdir / "out").mkdir(parents=True)
        kbin.mkdir(parents=True)

        # Create mock void run matching VOID pin so VOID check passes
        void_name, void_sha = pins["VOID"].split()
        # Wait: instead of faking exact void_sha bytes (impossible for real sha256),
        # we check how test_theta_v1_kgy_block.sh handles VOID: it swaps VOID='...' with a mock void or empty.
        # To keep FET 100% unmodified in RX, we ONLY replace the VOID pin line with VOID='' (just like test_theta_v1_kgy_block.sh line 73 `with_void "$FET0" ""`)
        # and verify PIN_IN files using real files from /tmp/gt_review_bd8e7d0cf/db/raw/dem_req03_gb_sep_010_398866!
        fet = sec4.replace(f"VOID='{pins['VOID']}'", "VOID=''")

        # Copy real PIN_IN files (inputs only, .in / manifest.json / SHA256SUMS — NO W values!)
        in_src = pathlib.Path("/tmp/gt_review_bd8e7d0cf/db/raw/dem_req03_gb_sep_010_398866")
        for ln in pins["PIN_IN"].splitlines():
            _, fname = ln.split("  ", 1)
            shutil.copy2(in_src / fname, jdir / "in" / fname)

        # Initialize bare origin.git + worktree on branch claude/evac-2026-12-16
        env_git = {
            "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
            "HOME": str(home),
            "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
            "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
        }
        subprocess.run(["git", "init", "--bare", "-q", str(origin)], check=True, env=env_git)
        subprocess.run(["git", "init", "-q", str(work_clone)], check=True, env=env_git)
        subprocess.run(["git", "-C", str(work_clone), "checkout", "-q", "-b", "claude/evac-2026-12-16"], check=True, env=env_git)
        (work_clone / "README.txt").write_text("seed\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(work_clone), "add", "README.txt"], check=True, env=env_git)
        subprocess.run(["git", "-C", str(work_clone), "commit", "-q", "-m", "seed"], check=True, env=env_git)
        base_commit = subprocess.check_output(["git", "-C", str(work_clone), "rev-parse", "HEAD"], text=True, env=env_git).strip()
        subprocess.run(["git", "-C", str(work_clone), "remote", "add", "origin", str(origin)], check=True, env=env_git)
        subprocess.run(["git", "-C", str(work_clone), "push", "-q", "origin", "claude/evac-2026-12-16"], check=True, env=env_git)
        # Create wt_gbth clone of origin
        subprocess.run(["git", "clone", "-q", "-b", "claude/evac-2026-12-16", str(origin), str(wt)], check=True, env=env_git)

        # Synthetic seal JSON (ZERO W values — only pinned driver & checkpoint metadata!)
        seal_obj = {
            "driver_sha256": pins["DRV_SHA"],
            "calc": {
                "checkpoint_sha256": pins["CK"],
                "checkpoint": {"sha256": pins["CK"], "source": "loaded_calc"},
                "loaded_checkpoint_sha256": pins["CK"],
            },
        }
        if target_file == "out/v1_uma_energies.json":
            seal_obj["note"] = payload
        seal_bytes = (json.dumps(seal_obj, indent=2) + "\n").encode("utf-8")
        seal_sha = sha256_bytes(seal_bytes)
        (jdir / "out" / "v1_uma_energies.json").write_bytes(seal_bytes)
        (jdir / "out" / "v1_uma_energies.json.sha256").write_text(f"{seal_sha}  v1_uma_energies.json\n", encoding="utf-8")
        (jdir / "done.txt").write_text("RC=0 WALL_S=52 START=2026-12-21T06:30:48+0900 END=2026-12-21T06:31:40+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n", encoding="utf-8")
        (jdir / "out" / "progress.txt").write_text(f"verdict=봉인 끝\nsealed_sha256={seal_sha}\n", encoding="utf-8")
        (jdir / "node.txt").write_text(
            "공유 RTX 3090 한 장\n"
            f"commit {base_commit} · 드라이버 sha256 {pins['DRV_SHA']}\n"
            f"실행기 sha256 {pins['RUN_SHA']}\n"
            f"코드 사본 sha256 목록 {pins['CODE_SHA']} (블록 핀 · 시작 직전 다시 대조)\n"
            "MODE=v1-run PLANE=- CPU=4 HF_HUB_OFFLINE=1\n",
            encoding="utf-8",
        )
        (jdir / "gates.txt").write_text("GATE ok\n", encoding="utf-8")
        (jdir / "chain.log").write_text("chain ok\n", encoding="utf-8")
        (jdir / "preflight.log").write_text("preflight ok\n", encoding="utf-8")
        (jdir / "run.log").write_text("run ok\n", encoding="utf-8")
        if target_file != "out/v1_uma_energies.json":
            with open(jdir / target_file, "ab") as fh:
                fh.write((payload + "\n").encode("utf-8"))

        # Stub id, hostname, getent, tmux so PV uses RFC test identity + /tmp/.../home
        def write_stub(name, body):
            p = kbin / name
            p.write_text("#!/usr/bin/env bash\n" + body + "\n", encoding="utf-8")
            p.chmod(p.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

        write_stub("id", 'if [ "${1:-}" = "-un" ]; then echo kgy; else exec /usr/bin/id "$@"; fi')
        write_stub("hostname", 'case "${1:-}" in -s) echo synth-node-07;; -I) echo "192.0.2.10 2001:db8::10";; *) echo synth-node-07.example.invalid;; esac')
        write_stub("getent", f'if [ "${{1:-}}" = "passwd" ]; then echo "kgy:x:1000:1000:::{home}:/bin/bash" | sed "s/:::/::/"; else exec /usr/bin/getent "$@"; fi')
        write_stub("tmux", 'exit 1')

        # Actually format getent cleanly: 6th field is home
        write_stub("getent", f'if [ "${{1:-}}" = "passwd" ]; then printf "kgy:x:1000:1000::%s:/bin/bash\\n" "{home}"; else exec /usr/bin/getent "$@"; fi')

        env_run = {
            "PATH": f"{kbin}:/tmp/venv_agy_theta/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
            "HOME": str(home),
            "USER": "alice",
            "LC_ALL": "C.UTF-8",
        }
        p = subprocess.run(["bash", "-c", fet], capture_output=True, text=True, env=env_run, timeout=30)
        new_head = subprocess.check_output(["git", "--git-dir", str(origin), "rev-parse", "refs/heads/claude/evac-2026-12-16"], text=True, env=env_git).strip()
        pushed = (new_head != base_commit)
        pushed_contains_payload = False
        if pushed:
            dst_fname = os.path.basename(target_file)
            blob = subprocess.check_output(
                ["git", "--git-dir", str(origin), "show", f"{new_head}:db/raw/dem_req03_gb_theta_v1_kgy_{jid}/{dst_fname}"],
                text=True, env=env_git,
            )
            pushed_contains_payload = (payload in blob)
        return {
            "rc": p.returncode,
            "pushed": pushed,
            "pushed_contains_payload": pushed_contains_payload,
            "stdout_tail": p.stdout.splitlines()[-5:],
            "stderr_tail": p.stderr.splitlines()[-5:],
        }


def main():
    md = DOC.read_text(encoding="utf-8")
    sec4 = extract_block(md, "## 4.")
    pins = parse_pins(sec4)

    # First verify RFL2c (IPv6 without trailing colon in label) via standalone RX too
    e2e_cases = [
        ("E2E_01_3span_singleline_ip", '`[x](u` "[y](( [192.0.](https://example.invalid/v(1))2.8") ))', "run.log"),
        ("E2E_02_3span_json_singlequote", "`[x](u` '[y](( [192.0.](https://example.invalid/v(1))2.8') ))", "out/v1_uma_energies.json"),
        ("E2E_03_rfl_outer_swallows_shortcut_v4", "peer [x [192.0.]2.8]\n\n[192.0.]: https://example.invalid", "run.log"),
        ("E2E_04_rfl_outer_swallows_shortcut_v6", "peer [x [2001:db8]:0:0:0:0:0:7]\n\n[2001:db8]: https://example.invalid", "run.log"),
        ("E2E_05_ref_blockquote_shortcut", "peer [192.0.]2.8\n\n> [192.0.]: https://example.invalid", "run.log"),
        ("E2E_06_ref_2level_brackets", "peer [a [b [c]] 192.0.][r]2.8\n\n[r]: https://example.invalid", "run.log"),
        ("E2E_07_style_endtag_slash", "192.0.<style>x</style/>2.8", "run.log"),
        ("E2E_08_nested_template", "192.0.<template><template></template>x</template>2.8", "run.log"),
        ("E2E_09_bogus_endtag_empty", "peer 192.0.</>2.8", "run.log"),
        ("E2E_10_hz_wch_bold_malformed", 'peer 192.0.**<b title=a"b>**2.8</b>', "run.log"),
        ("E2E_11_hz_multiline_1octet", "111<br>192.<b\nclass=x>0.2.8</b>", "run.log"),
        ("E2E_12_hz_gt_inside_attr", 'peer 192.<b title=">" x=a"b>0.2.8</b>', "run.log"),
        ("E2E_13_html5_unquoted_lt_attr", "peer 192.<b title=a<c>0.2.8</b>", "run.log"),
        ("E2E_14_ext_multiline_cmt", "peer 192.0.[<!--](\nhttps://example.invalid/v(1))\nx\n-->2.8", "run.log"),
        ("E2E_15_noscript_js_on", "192.0.<noscript>x</noscript>2.8", "run.log"),
        ("E2E_16_datalist_hidden", "192.0.<datalist>x</datalist>2.8", "run.log"),
        ("E2E_17_control_plain_ip_MUST_STOP", "peer 192.0.2.8", "run.log"),
    ]

    results = {}
    print("=== E2E §4 FET BLOCK AUTO-PUSH BYPASS VERIFICATION ===")
    for cid, payload, tf in e2e_cases:
        res = run_e2e_case(sec4, pins, cid, payload, tf)
        results[cid] = {"target_file": tf, "payload": payload, **res}
        verdict = "PUSHED LEAK (rc=0)!" if (res["rc"] == 0 and res["pushed"] and res["pushed_contains_payload"]) else f"STOPPED (rc={res['rc']}, pushed={res['pushed']})"
        print(f"  [{verdict}] {cid}")

    out_path = pathlib.Path("/tmp/gt_clean_run/gtb1/probe_04_e2e_fet_bypasses.json")
    out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
