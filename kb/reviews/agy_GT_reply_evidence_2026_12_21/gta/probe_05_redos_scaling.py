#!/usr/bin/env python3
"""Probe 05: Adversarial scaling / ReDoS + VCAP 512 boundary benchmark on bd8e7d0cf rd.py."""
import json, os, subprocess, sys, tempfile, time

RD_PATH = "/tmp/gt_probe_A/rd_bd8e7d0cf.py"
OUT_JSON = "/tmp/gt_probe_A/probe_05_redos_scaling.json"

def run_timed(payload, timeout_s=15.0):
    with tempfile.TemporaryDirectory(dir="/tmp/gt_probe_A") as d:
        g = os.path.join(d, "g")
        os.mkdir(g)
        open(os.path.join(g, "03_gb_relax.err"), "wb").write(payload.encode("utf-8"))
        env = dict(os.environ, HOME="/home/alice")
        t0 = time.monotonic()
        try:
            p = subprocess.run(
                [sys.executable, "-I", RD_PATH, "check", "gbrlx111_510111", g, "alice", "/home/alice", "login01.example.invalid"],
                capture_output=True, text=True, env=env, timeout=timeout_s,
            )
            dt = time.monotonic() - t0
            return {"rc": p.returncode, "elapsed_s": round(dt, 4), "timeout": False, "stdout": p.stdout.strip()}
        except subprocess.TimeoutExpired:
            return {"rc": -1, "elapsed_s": timeout_s, "timeout": True, "stdout": "TIMEOUT"}

def main():
    cases = []
    for n in (500, 2000, 5000):
        cases.append((f"link_open_{n}", "[a](" * n + "\n"))
        cases.append((f"cmt_open_{n}", "<!--" * n + "\n"))
        cases.append((f"pi_open_{n}", "<?" * n + "\n"))
        cases.append((f"style_open_{n}", "<style>" * n + "\n"))
        cases.append((f"tag_unq_slash_{n}", "<a x=" + "y/" * n + "\n"))
        cases.append((f"tag_attr_repeat_{n}", "<a" + " /a" * n + "\n"))
        cases.append((f"deep_parens_{n}", "[a](" + "(" * n + "x" + ")" * n + ")\n"))

    # VCAP 512 probe: clean-content file with many distinct formatting features to exceed 512 views
    vcap_payload = (
        "1\x0c2\n"
        "a&amp;b\n"
        "\uff41\n"
        "[x](https://example.invalid)\n"
        "<!--c--><b>d</b><br><style>e</style>\n"
        "*f* _g_ ~h~ `i` __j__\n"
    )
    cases.append(("vcap_512_synthetic", vcap_payload))

    # Also test what happens to a clean file that DOES exceed VCAP vs stays under
    vcap_payload_2 = vcap_payload + "<i>k</i>\n" + "1_2 *3* ~4~ `5`\n" + "<!--m--><div>n</div><script>o</script>\n"
    cases.append(("vcap_512_combo2", vcap_payload_2))

    results = []
    for name, payload in cases:
        r = run_timed(payload)
        r["name"] = name
        r["bytes"] = len(payload.encode("utf-8"))
        results.append(r)
        print(f"  {name:24s} bytes={r['bytes']:6d} rc={r['rc']:2d} time={r['elapsed_s']:7.4f}s timeout={r['timeout']} | {r['stdout'][:70]}")

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"results": results}, f, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    main()
