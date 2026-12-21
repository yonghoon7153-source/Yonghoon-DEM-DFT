#!/usr/bin/env python3
"""GT-B2 Adversarial Probe 3: S14 theta_v1_kgy_pins.py (8422ba98d73decd0) red-team (fast minimal repo copy)."""
import json, os, shutil, subprocess, sys, tempfile

REPO_SRC = "/tmp/gt_review_bd8e7d0cf"
PINS_PY = os.path.join(REPO_SRC, "tools/wad/theta_v1_kgy_pins.py")
DOC_REL = "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md"
SRC_REL = "db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25"
CARD_REL = "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json"
DEC_REL = "db/governance/decisions.json"
LED_REL = "db/properties/uma_checkpoint_provenance_2026_09_13.json"
RUN_REL = "tools/wad/run_gb_theta_uma_kgy.sh"
GK_REL = "kb/reviews/codex_GK_evidence_2026_12_15/pins.json"
WAD_FILES = [
    "tools/wad/run_gb_theta_uma_kgy.sh",
    "tools/wad/gb_theta_uma.py",
    "tools/wad/gb_csl_bicrystal.py",
    "tools/wad/gb_rigid_separation.py",
    "tools/wad/relax_uma_d3.py",
    "tools/wad/se_sym_slab.py",
    "tools/wad/build_aprime_interfaces.py",
    "tools/wad/gb_relax_parent_proofs.py",
]

T = tempfile.mkdtemp(prefix="gt_b2_s14_", dir="/tmp/gt_probe_B2")
results = []

def clone_min_repo():
    r = os.path.join(T, "repo")
    shutil.rmtree(r, ignore_errors=True)
    shutil.copytree(os.path.join(REPO_SRC, SRC_REL), os.path.join(r, SRC_REL))
    for rel in [DOC_REL, CARD_REL, DEC_REL, LED_REL, GK_REL] + WAD_FILES:
        src = os.path.join(REPO_SRC, rel)
        if os.path.exists(src):
            dst = os.path.join(r, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
    return r

def run_pins(r, flag="--check"):
    p = subprocess.run(["/tmp/venv_agy_theta/bin/python", PINS_PY, flag, "--repo", r], capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()

try:
    card0 = json.load(open(os.path.join(REPO_SRC, CARD_REL), encoding="utf-8"))
    vk = next(k for k, v in card0.items() if k.startswith("⏩_개정_") and isinstance(v, dict) and "무효_런" in v)
    nm = card0[vk]["무효_런"]["id"]
    sl = card0[vk]["무효_런"]["봉인_sha256"]
    vdid = card0[vk]["결정"]

    def test_case(cid, desc, mut_fn, expect_rc):
        r = clone_min_repo()
        mut_fn(r)
        rc, out = run_pins(r, "--check")
        wrc, wout = (None, "")
        if expect_rc == 2:
            wrc, wout = run_pins(r, "--write")
        results.append({
            "id": cid, "desc": desc, "expect_rc": expect_rc,
            "check_rc": rc, "write_rc": wrc,
            "traceback": "Traceback" in out or "Traceback" in wout,
            "out": out[:260]
        })

    def edit_card(r, fn):
        p = os.path.join(r, CARD_REL)
        d = json.load(open(p, encoding="utf-8"))
        fn(d)
        json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False)

    def edit_dec(r, fn):
        p = os.path.join(r, DEC_REL)
        d = json.load(open(p, encoding="utf-8"))
        fn(d)
        json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False)

    def edit_runner(r, old, new):
        p = os.path.join(r, RUN_REL)
        s = open(p, encoding="utf-8").read()
        assert old in s
        open(p, "w", encoding="utf-8").write(s.replace(old, new, 1))

    test_case("S14_00_baseline", "Real repo baseline", lambda r: None, 0)

    def m_empty_both(r):
        edit_card(r, lambda d: d[vk].update({"무효_런": []}))
        edit_runner(r, f"VOID_RUNS='{nm} {sl}'", "VOID_RUNS=''")
    test_case("S14_01_empty_void_list", "Card 무효_런: [] and runner VOID_RUNS=''", m_empty_both, 2)

    def m_two_rows(r):
        n2, h2 = "gbthv1_20261219_000000", "b" * 64
        edit_dec(r, lambda d: [x.update({"statement": x["statement"] + f" {n2} {h2}"}) for x in d["decisions"] if x.get("id") == vdid])
        edit_card(r, lambda d: d[vk].update({"무효_런": [{"id": nm, "봉인_sha256": sl}, {"id": n2, "봉인_sha256": h2}]}))
        edit_runner(r, f"VOID_RUNS='{nm} {sl}'", f"VOID_RUNS='{nm} {sl}\n{n2} {h2}'")
    test_case("S14_02_two_rows_one_dec", "2 rows under 1 decision (matching statement)", m_two_rows, 2)

    def m_two_dec_swap(r):
        n2, h2, did2 = "gbthv1_20261219_000000", "b" * 64, "D-2026-12-19-test-void-2"
        edit_dec(r, lambda d: d["decisions"].append({"id": did2, "decision_state": "active", "statement": f"void {n2} seal {h2}"}))
        def fcard(d):
            d[vk]["무효_런"] = {"id": nm, "봉인_sha256": h2}
            d["⏩_개정_7_test"] = {"status": "active — test", "결정": did2, "무효_런": {"id": n2, "봉인_sha256": sl}}
        edit_card(r, fcard)
        edit_runner(r, f"VOID_RUNS='{nm} {sl}'", f"VOID_RUNS='{nm} {h2}\n{n2} {sl}'")
    test_case("S14_03_two_dec_swapped", "2 separate decisions with swapped seal hashes", m_two_dec_swap, 2)

    def m_two_dec_valid(r):
        n2, h2, did2 = "gbthv1_20261219_000000", "b" * 64, "D-2026-12-19-test-void-2"
        edit_dec(r, lambda d: d["decisions"].append({"id": did2, "decision_state": "active", "statement": f"void {n2} seal {h2}"}))
        edit_card(r, lambda d: d.update({"⏩_개정_7_test": {"status": "active — test", "결정": did2, "무효_런": {"id": n2, "봉인_sha256": h2}}}))
        edit_runner(r, f"VOID_RUNS='{nm} {sl}'", f"VOID_RUNS='{nm} {sl}\n{n2} {h2}'")
    test_case("S14_04_two_dec_valid", "2 separate valid active decisions -> rc=1 (stale, accepted)", m_two_dec_valid, 1)

    test_case("S14_05_hex_65f", "65-hex token (<64hex>f) in statement", lambda r: edit_dec(r, lambda d: [x.update({"statement": x["statement"].replace(sl, sl + "f")}) for x in d["decisions"] if x.get("id") == vdid]), 2)
    test_case("S14_06_hex_underscore_suffix", "ADVERSARIAL: <64hex>_extra in statement (HEX_TOK allows _ boundary!)", lambda r: edit_dec(r, lambda d: [x.update({"statement": x["statement"].replace(sl, sl + "_extra")}) for x in d["decisions"] if x.get("id") == vdid]), 2)
    test_case("S14_07_hex_2nd_upper", "2nd uppercase 64-hex in statement", lambda r: edit_dec(r, lambda d: [x.update({"statement": x["statement"] + " " + "D"*64}) for x in d["decisions"] if x.get("id") == vdid]), 2)
    test_case("S14_08_hex_2nd_mixed", "2nd mixed-case 64-hex in statement", lambda r: edit_dec(r, lambda d: [x.update({"statement": x["statement"] + " " + "aB"*32}) for x in d["decisions"] if x.get("id") == vdid]), 2)
    test_case("S14_09_name_extra_digit", "gbthv1_20261218_0911549 in statement", lambda r: edit_dec(r, lambda d: [x.update({"statement": x["statement"].replace(nm, nm + "9")}) for x in d["decisions"] if x.get("id") == vdid]), 2)
    test_case("S14_10_name_prefix_x", "xgbthv1_20261218_091154 in statement", lambda r: edit_dec(r, lambda d: [x.update({"statement": x["statement"].replace(nm, "x" + nm)}) for x in d["decisions"] if x.get("id") == vdid]), 2)
    test_case("S14_11_name_underscore_suffix", "gbthv1_20261218_091154_copy in statement", lambda r: edit_dec(r, lambda d: [x.update({"statement": x["statement"].replace(nm, nm + "_copy")}) for x in d["decisions"] if x.get("id") == vdid]), 2)

    def m_ledger_dup(r):
        p = os.path.join(r, LED_REL)
        s = open(p, encoding="utf-8").read()
        a = '"기준_체크포인트": {'
        open(p, "w", encoding="utf-8").write(s.replace(a, a + ' "sha256": "' + "1"*64 + '",', 1))
    test_case("S14_12_ledger_dup_key", "Duplicate sha256 key in checkpoint ledger", m_ledger_dup, 2)

    for tag, val in [("none", None), ("list", ["x"]), ("dict", {"a": 1})]:
        test_case(f"S14_13_stmt_{tag}", f"Void decision statement is {tag}", lambda r, v=val: edit_dec(r, lambda d: [x.update({"statement": v}) for x in d["decisions"] if x.get("id") == vdid]), 2)

    test_case("S14_14_dec_state_proposed", "Void decision decision_state=proposed", lambda r: edit_dec(r, lambda d: [x.update({"decision_state": "proposed"}) for x in d["decisions"] if x.get("id") == vdid]), 2)
    test_case("S14_15_status_active_pending", "Card amendment status='active_pending'", lambda r: edit_card(r, lambda d: d[vk].update({"status": "active_pending"})), 2)
    test_case("S14_16_dup_dec_id", "Duplicate decision ID in decisions.json", lambda r: edit_dec(r, lambda d: d["decisions"].append({"id": vdid, "decision_state": "proposed", "statement": "dup"})), 2)
    test_case("S14_17_card_upper_sha", "Card row with uppercase 봉인_sha256", lambda r: (edit_card(r, lambda d: d[vk]["무효_런"].update({"봉인_sha256": sl.upper()})), edit_runner(r, sl, sl.upper())), 2)

    # ADVERSARIAL UNHANDLED EXCEPTION / PARSER EDGE PROBES
    test_case("S14_BUG01_card_json_list", "ADVERSARIAL: card JSON top-level is [] -> should be rc=2, not AttributeError!", lambda r: open(os.path.join(r, CARD_REL), "w").write("[]"), 2)
    test_case("S14_BUG02_decs_json_list", "ADVERSARIAL: decisions.json top-level is [] -> should be rc=2, not AttributeError!", lambda r: open(os.path.join(r, DEC_REL), "w").write("[]"), 2)
    test_case("S14_BUG03_decs_field_int", "ADVERSARIAL: decisions.json decisions=123 -> should be rc=2, not TypeError!", lambda r: open(os.path.join(r, DEC_REL), "w").write('{"decisions": 123}'), 2)
    test_case("S14_BUG04_gk_json_list", "ADVERSARIAL: GK pins.json top-level is [] -> should not crash!", lambda r: open(os.path.join(r, GK_REL), "w").write("[]"), 0)
    test_case("S14_BUG05_runner_void_semicolon", "ADVERSARIAL: runner VOID_RUNS='...'; VOID_RUNS='evil' on same line", lambda r: edit_runner(r, f"VOID_RUNS='{nm} {sl}'", f"VOID_RUNS='{nm} {sl}'; VOID_RUNS='evil'"), 2)

    out_path = "/tmp/gt_probe_B2/probe_s14_results.json"
    open(out_path, "w", encoding="utf-8").write(json.dumps({"cases": results}, indent=2, ensure_ascii=False))
    for row in results:
        bad = (row["check_rc"] != row["expect_rc"]) or (row["expect_rc"] == 2 and row["write_rc"] != 2) or row["traceback"]
        flag = "  <=== MISMATCH / FINDING!" if bad else ""
        print(f"{row['id']:32s} exp={row['expect_rc']} check={row['check_rc']} write={row['write_rc']} tb={row['traceback']}{flag}")
finally:
    shutil.rmtree(T, ignore_errors=True)
