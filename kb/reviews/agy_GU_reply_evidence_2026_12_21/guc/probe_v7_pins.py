#!/usr/bin/env python3
"""Independent V7 (theta_v1_kgy_pins.py) adversarial probe at 7c8400ae7.
Strict hygiene: RFC test addresses / fake users (alice) / fake paths only.
Tests:
  - VOID_RUNS regex anchoring & shell bypasses (&&, ||, export, declare, readonly, unset, +=, if/then, trailing comment, multiline, escaped quote, second line)
  - _const bypasses for CK, CK_BYTES, WANT_*, CODE_FILES
  - Non-dict / list / null / int / str / bool top-level AND nested JSON in CARD_REL, DECISIONS_REL, GK_PINS_REL, LEDGER_REL (checking rc==2 vs rc==1 traceback!)
  - HEX_TOK & RUN_TOK boundary tests (_, -, ., :, /, Unicode, case sensitivity, multiple pairs, swapped pairs)
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

REPO = "/tmp/gu_review_7c8400ae7"
PINS_PY = os.path.join(REPO, "tools/wad/theta_v1_kgy_pins.py")
PYTHON = "/tmp/venv_agy_theta/bin/python"

CARD_REL = "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json"
DECISIONS_REL = "db/governance/decisions.json"
GK_PINS_REL = "kb/reviews/codex_GK_evidence_2026_12_15/pins.json"
LEDGER_REL = "db/properties/uma_checkpoint_provenance_2026_09_13.json"
RUNNER_REL = "tools/wad/run_gb_theta_uma_kgy.sh"
DOC_REL = "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md"
SRC_REL = "db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25"
WAD_REL = "tools/wad"
WEIGHT_DECISION = "D-2026-12-16-dem-req03-gb-theta-uma-weight-proof-rule"

VOID_NM = "gbthv1_20261218_091154"
VOID_SL = "a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e"
VOID_DID = "D-2026-12-18-dem-req03-gb-theta-uma-amend5-v1-void-run"

COPY_FILES = [
    RUNNER_REL,
    "tools/wad/gb_theta_uma.py",
    "tools/wad/gb_csl_bicrystal.py",
    "tools/wad/gb_rigid_separation.py",
    "tools/wad/relax_uma_d3.py",
    "tools/wad/se_sym_slab.py",
    "tools/wad/build_aprime_interfaces.py",
    "tools/wad/gb_relax_parent_proofs.py",
    LEDGER_REL,
    GK_PINS_REL,
    CARD_REL,
    DECISIONS_REL,
    DOC_REL,
]

def make_repo(base):
    r = os.path.join(base, "repo")
    shutil.copytree(os.path.join(REPO, SRC_REL), os.path.join(r, SRC_REL))
    for rel in COPY_FILES:
        src = os.path.join(REPO, rel)
        if not os.path.exists(src):
            continue
        dst = os.path.join(r, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
    return r

def run_pins(repo, mode="--check"):
    p = subprocess.run(
        [PYTHON, PINS_PY, mode, "--repo", repo],
        capture_output=True,
        text=True,
    )
    return {"rc": p.returncode, "stdout": p.stdout.strip()[:240], "stderr": p.stderr.strip()[:240]}

def edit_file(repo, rel, fn):
    p = os.path.join(repo, rel)
    txt = open(p, encoding="utf-8").read()
    new_txt = fn(txt)
    assert new_txt != txt, f"edit had no effect on {rel}"
    open(p, "w", encoding="utf-8").write(new_txt)

def main():
    results = {"void_runs_cases": [], "const_cases": [], "json_cases": [], "hex_tok_cases": []}

    def run_case(bucket, cid, desc, setup_fn, expect_rc=2, check_write=False):
        tmp = tempfile.mkdtemp(prefix="gu_v7_")
        try:
            r = make_repo(tmp)
            setup_fn(r)
            res = run_pins(r, "--check")
            wres = run_pins(r, "--write") if check_write else None
            has_tb = "Traceback" in res["stderr"] or (wres is not None and "Traceback" in wres["stderr"])
            passed = (res["rc"] == expect_rc) and (not has_tb)
            if check_write and expect_rc == 2:
                passed = passed and (wres["rc"] == 2)
            results[bucket].append({
                "id": cid,
                "desc": desc,
                "expect_rc": expect_rc,
                "actual_rc": res["rc"],
                "write_rc": wres["rc"] if wres else None,
                "has_traceback": has_tb,
                "ok": passed,
                "stdout": res["stdout"],
                "stderr": res["stderr"],
            })
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    orig_assign = f"VOID_RUNS='{VOID_NM} {VOID_SL}'"

    # === 1. VOID_RUNS anchoring & bypasses ===
    void_muts = [
        ("v_semi_evil", "Same line ; VOID_RUNS='evil'", lambda s: s.replace(orig_assign, orig_assign + "; VOID_RUNS='evil'"), 2),
        ("v_trail_comment", "Valid trailing comment (baseline)", lambda s: s.replace(orig_assign, orig_assign + "  # ok comment"), 0),
        ("v_trail_garbage", "Trailing char after closing quote", lambda s: s.replace(orig_assign, orig_assign + "x"), 2),
        ("v_escaped_quote", "Embedded quote-concatenated tail ''\"evil\"", lambda s: s.replace(orig_assign, orig_assign + "''\"evil\""), 2),
        ("v_multiline_second_void", "Multiline quote with second entry", lambda s: s.replace(orig_assign, f"VOID_RUNS='{VOID_NM} {VOID_SL}\ngbthv1_20261219_000000 " + "b"*64 + "'"), 2),
        ("v_second_line_assign", "Second VOID_RUNS='' on new line", lambda s: s + "\nVOID_RUNS=''\n", 2),
        ("v_and_and_bypass", "BYPASS: true && VOID_RUNS='' on later line", lambda s: s + "\ntrue && VOID_RUNS=''\n", 2),
        ("v_or_or_bypass", "BYPASS: false || VOID_RUNS='' on later line", lambda s: s + "\nfalse || VOID_RUNS=''\n", 2),
        ("v_export_bypass", "BYPASS: export VOID_RUNS='' on later line", lambda s: s + "\nexport VOID_RUNS=''\n", 2),
        ("v_declare_bypass", "BYPASS: declare VOID_RUNS='' on later line", lambda s: s + "\ndeclare VOID_RUNS=''\n", 2),
        ("v_unset_bypass", "BYPASS: unset VOID_RUNS on later line", lambda s: s + "\nunset VOID_RUNS\n", 2),
        ("v_append_bypass", "BYPASS: VOID_RUNS+=$'\\n...' on later line", lambda s: s + "\nVOID_RUNS+=' extra'\n", 2),
        ("v_if_then_bypass", "BYPASS: if true; then VOID_RUNS=''; fi on later line", lambda s: s + "\nif true; then VOID_RUNS=''; fi\n", 2),
        ("v_printf_v_bypass", "BYPASS: printf -v VOID_RUNS '' on later line", lambda s: s + "\nprintf -v VOID_RUNS ''\n", 2),
        ("v_same_line_and_and", "Same line && VOID_RUNS=''", lambda s: s.replace(orig_assign, orig_assign + " && VOID_RUNS=''"), 2),
    ]
    for cid, desc, fn, exp in void_muts:
        run_case("void_runs_cases", cid, desc, lambda r, f=fn: edit_file(r, RUNNER_REL, f), expect_rc=exp, check_write=(exp == 2))

    # === 2. _const bypasses on CK / CODE_FILES / WANT_PYTHON ===
    const_muts = [
        ("c_ck_semi_short", "BYPASS: CK=<real>; CK=0 on same line (short value misses pat)", lambda s: re.sub(r"(^CK=[0-9a-f]{64})", r"\1; CK=0", s, count=1, flags=re.M), 2),
        ("c_ck_and_and", "BYPASS: true && CK=<fake64> on later line", lambda s: s + "\ntrue && CK=" + "0"*64 + "\n", 2),
        ("c_codefiles_single_quote", "BYPASS: CODE_FILES='<evil>' (single quotes miss double-quote pat)", lambda s: s + "\nCODE_FILES=''\n", 2),
        ("c_want_python_export", "BYPASS: export WANT_PYTHON=9.9.9 on later line", lambda s: s + "\nexport WANT_PYTHON=9.9.9\n", 2),
    ]
    for cid, desc, fn, exp in const_muts:
        run_case("const_cases", cid, desc, lambda r, f=fn: edit_file(r, RUNNER_REL, f), expect_rc=exp, check_write=True)

    # === 3. Malformed JSON (top-level AND nested) across all 4 JSON files ===
    bad_tops = [("list", []), ("null", None), ("int", 42), ("str", "hello"), ("bool", True)]
    for rel_name, rel in [("card", CARD_REL), ("decisions", DECISIONS_REL), ("gk_pins", GK_PINS_REL), ("ledger", LEDGER_REL)]:
        for tname, val in bad_tops:
            run_case("json_cases", f"top_{rel_name}_{tname}", f"{rel_name} top-level is {tname}",
                     lambda r, p=rel, v=val: open(os.path.join(r, p), "w", encoding="utf-8").write(json.dumps(v)), expect_rc=2)

    # Nested malformed JSON cases
    nested_cases = [
        ("nested_gk_sha256_int_val", "GK_PINS sha256[driver] is int 123 (TypeError crash?)",
         lambda r: open(os.path.join(r, GK_PINS_REL), "w").write(json.dumps({"sha256": {"tools/wad/gb_theta_uma.py": 123}})), 2),
        ("nested_gk_sha256_null_val", "GK_PINS sha256[driver] is null (TypeError crash?)",
         lambda r: open(os.path.join(r, GK_PINS_REL), "w").write(json.dumps({"sha256": {"tools/wad/gb_theta_uma.py": None}})), 2),
        ("nested_gk_sha256_dict_val", "GK_PINS sha256[driver] is dict {} (TypeError crash?)",
         lambda r: open(os.path.join(r, GK_PINS_REL), "w").write(json.dumps({"sha256": {"tools/wad/gb_theta_uma.py": {"a": 1}}})), 2),
        ("nested_gk_sha256_list_val", "GK_PINS sha256[driver] is list ['a'] (nonsense table or refuse?)",
         lambda r: open(os.path.join(r, GK_PINS_REL), "w").write(json.dumps({"sha256": {"tools/wad/gb_theta_uma.py": ["a", "b"]}})), 2),
        ("nested_gk_sha256_is_list", "GK_PINS top-level {'sha256': []} (silently falls back to None?)",
         lambda r: open(os.path.join(r, GK_PINS_REL), "w").write(json.dumps({"sha256": []})), 2),
        ("nested_gk_broken_syntax", "GK_PINS invalid JSON syntax '{broken' (silently ignored?)",
         lambda r: open(os.path.join(r, GK_PINS_REL), "w").write("{broken"), 2),
        ("nested_ledger_ckpt_null", "LEDGER 기준_체크포인트 is null",
         lambda r: open(os.path.join(r, LEDGER_REL), "w").write(json.dumps({"기준_체크포인트": None})), 2),
        ("nested_ledger_ckpt_list", "LEDGER 기준_체크포인트 is []",
         lambda r: open(os.path.join(r, LEDGER_REL), "w").write(json.dumps({"기준_체크포인트": []})), 2),
        ("nested_ledger_bytes_str", "LEDGER bytes is string",
         lambda r: edit_file(r, LEDGER_REL, lambda s: json.dumps({**json.loads(s), "기준_체크포인트": {**json.loads(s)["기준_체크포인트"], "bytes": "1173759575"}})), 2),
        ("nested_dec_null_item", "DECISIONS list contains null/int/str alongside valid items",
         lambda r: edit_file(r, DECISIONS_REL, lambda s: json.dumps({"decisions": [None, 123, "x", []] + json.loads(s)["decisions"]})), 0),
        ("nested_dec_decisions_null", "DECISIONS {'decisions': null}",
         lambda r: open(os.path.join(r, DECISIONS_REL), "w").write(json.dumps({"decisions": None})), 2),
        ("nested_dec_state_list", "DECISIONS weight decision_state is ['active']",
         lambda r: edit_file(r, DECISIONS_REL, lambda s: json.dumps({"decisions": [{**d, "decision_state": ["active"]} if d.get("id") == WEIGHT_DECISION else d for d in json.loads(s)["decisions"]]})), 2),
        ("nested_card_void_null", "CARD 무효_런 is null",
         lambda r: edit_file(r, CARD_REL, lambda s: json.dumps({k: ({**v, "무효_런": None} if k.startswith("⏩_개정_") and isinstance(v, dict) and "무효_런" in v else v) for k, v in json.loads(s).items()})), 2),
        ("nested_card_void_int", "CARD 무효_런 is 123",
         lambda r: edit_file(r, CARD_REL, lambda s: json.dumps({k: ({**v, "무효_런": 123} if k.startswith("⏩_개정_") and isinstance(v, dict) and "무효_런" in v else v) for k, v in json.loads(s).items()})), 2),
        ("nested_card_status_int", "CARD status is 123",
         lambda r: edit_file(r, CARD_REL, lambda s: json.dumps({k: ({**v, "status": 123} if k.startswith("⏩_개정_") and isinstance(v, dict) and "무효_런" in v else v) for k, v in json.loads(s).items()})), 2),
        ("nested_card_decision_list", "CARD 결정 is ['...']",
         lambda r: edit_file(r, CARD_REL, lambda s: json.dumps({k: ({**v, "결정": [VOID_DID]} if k.startswith("⏩_개정_") and isinstance(v, dict) and "무효_런" in v else v) for k, v in json.loads(s).items()})), 2),
        ("nested_card_void_id_int", "CARD 무효_런.id is int",
         lambda r: edit_file(r, CARD_REL, lambda s: json.dumps({k: ({**v, "무효_런": {"id": 123, "봉인_sha256": VOID_SL}} if k.startswith("⏩_개정_") and isinstance(v, dict) and "무효_런" in v else v) for k, v in json.loads(s).items()})), 2),
        ("nested_card_amend_is_list", "CARD ⏩_개정_5 value is [] (non-dict)",
         lambda r: edit_file(r, CARD_REL, lambda s: json.dumps({k: ([] if k.startswith("⏩_개정_") and isinstance(v, dict) and "무효_런" in v else v) for k, v in json.loads(s).items()})), 2),
    ]
    for cid, desc, fn, exp in nested_cases:
        run_case("json_cases", cid, desc, fn, expect_rc=exp)

    # === 4. HEX_TOK & RUN_TOK boundary & pair cases ===
    def stmt_mut(fn):
        def _do(r):
            p = os.path.join(r, DECISIONS_REL)
            d = json.load(open(p, encoding="utf-8"))
            for x in d["decisions"]:
                if x.get("id") == VOID_DID:
                    x["statement"] = fn(x["statement"])
            json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False)
        return _do

    tok_cases = [
        ("hex_suffix_underscore", "<64hex>_extra -> refuse 2", stmt_mut(lambda st: st.replace(VOID_SL, VOID_SL + "_extra")), 2),
        ("hex_prefix_underscore", "extra_<64hex> -> refuse 2", stmt_mut(lambda st: st.replace(VOID_SL, "extra_" + VOID_SL)), 2),
        ("hex_suffix_hyphen", "INFO: <64hex>-extra (hyphen not in boundary class)", stmt_mut(lambda st: st.replace(VOID_SL, VOID_SL + "-extra")), 0),
        ("hex_prefix_hyphen", "INFO: extra-<64hex> (hyphen not in boundary class)", stmt_mut(lambda st: st.replace(VOID_SL, "extra-" + VOID_SL)), 0),
        ("hex_suffix_dot", "INFO: <64hex>.extra (dot not in boundary class)", stmt_mut(lambda st: st.replace(VOID_SL, VOID_SL + ".extra")), 0),
        ("hex_suffix_hex", "<64hex>a (65 hex) -> refuse 2", stmt_mut(lambda st: st.replace(VOID_SL, VOID_SL + "a")), 2),
        ("hex_uppercase_only", "Statement has ONLY uppercase <64HEX> (case-insensitive dedup -> matches lower)", stmt_mut(lambda st: st.replace(VOID_SL, VOID_SL.upper())), 0),
        ("hex_second_upper_diff", "Second distinct uppercase 64-hex -> refuse 2", stmt_mut(lambda st: st + " " + "D"*64), 2),
        ("run_suffix_underscore", "gbthv1_..._extra -> refuse 2", stmt_mut(lambda st: st.replace(VOID_NM, VOID_NM + "_extra")), 2),
        ("run_prefix_underscore", "extra_gbthv1_... -> refuse 2", stmt_mut(lambda st: st.replace(VOID_NM, "extra_" + VOID_NM)), 2),
        ("run_suffix_hyphen", "INFO: gbthv1_...-extra (hyphen not in boundary class)", stmt_mut(lambda st: st.replace(VOID_NM, VOID_NM + "-extra")), 0),
        ("pair_two_pairs_swapped", "Two pairs swapped in card + runner + stmt -> refuse 2",
         lambda r: (
             stmt_mut(lambda st: st + f" gbthv1_20261219_000000 {'b'*64}")(r),
             edit_file(r, CARD_REL, lambda s: json.dumps({k: ({**v, "무효_런": [{"id": VOID_NM, "봉인_sha256": "b"*64}, {"id": "gbthv1_20261219_000000", "봉인_sha256": VOID_SL}]} if k.startswith("⏩_개정_") and isinstance(v, dict) and "무효_런" in v else v) for k, v in json.loads(s).items()})),
             edit_file(r, RUNNER_REL, lambda s: s.replace(orig_assign, f"VOID_RUNS='{VOID_NM} {'b'*64}\ngbthv1_20261219_000000 {VOID_SL}'")),
         ), 2),
    ]
    for cid, desc, fn, exp in tok_cases:
        run_case("hex_tok_cases", cid, desc, fn, expect_rc=exp)

    with open("/tmp/gu_probe_C/probe_v7_pins_results.json", "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, ensure_ascii=False)

    for bname, items in results.items():
        fails = [x for x in items if not x["ok"]]
        print(f"=== {bname}: {len(items)-len(fails)}/{len(items)} expected ===")
        for x in fails:
            print(f"  FAIL {x['id']}: expect={x['expect_rc']} actual={x['actual_rc']} write_rc={x['write_rc']} tb={x['has_traceback']} | {x['desc']}")
            if x["stderr"]:
                print("    stderr:", x["stderr"].splitlines()[-1])

if __name__ == "__main__":
    main()
