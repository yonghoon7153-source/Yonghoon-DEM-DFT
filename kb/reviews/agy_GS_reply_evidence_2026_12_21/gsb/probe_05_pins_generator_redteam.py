import json, os, shutil, sys, tempfile

REPO = "/tmp/gs_review_4a09b2d70"
sys.path.insert(0, os.path.join(REPO, "tools/wad"))
import theta_v1_kgy_pins as P

def make_repo(T):
    R = os.path.join(T, "r")
    shutil.rmtree(R, ignore_errors=True)
    shutil.copytree(os.path.join(REPO, P.SRC_REL), os.path.join(R, P.SRC_REL))
    cl, lz = P.closure(REPO)
    for rel in [P.RUNNER_REL, P.LEDGER_REL, P.GK_PINS_REL, P.CARD_REL, P.DOC_REL, P.DECISIONS_REL] + cl + [f"{P.WAD_REL}/{k}.py" for k in lz]:
        os.makedirs(os.path.dirname(os.path.join(R, rel)), exist_ok=True)
        shutil.copy2(os.path.join(REPO, rel), os.path.join(R, rel))
    return R

def edit_file(R, rel, fn):
    p = os.path.join(R, rel)
    s = open(p, encoding="utf-8").read()
    open(p, "w", encoding="utf-8").write(fn(s))

def edit_json(R, rel, fn):
    p = os.path.join(R, rel)
    d = json.load(open(p, encoding="utf-8"))
    fn(d)
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False)

card0 = json.load(open(os.path.join(REPO, P.CARD_REL), encoding="utf-8"))
vk, vv = next((k, v) for k, v in card0.items() if k.startswith("⏩_개정_") and isinstance(v, dict) and "무효_런" in v)
nm0, sl0, did0 = vv["무효_런"]["id"], vv["무효_런"]["봉인_sha256"], vv["결정"]

results = []

def run_case(name, expect_note, mutator):
    with tempfile.TemporaryDirectory() as T:
        R = make_repo(T)
        mutator(R)
        try:
            rc = P.check(R, quiet=True)
            exc = None
        except Exception as e:
            rc = -1
            exc = f"{type(e).__name__}: {e}"
        results.append({"name": name, "expect_note": expect_note, "rc": rc, "exc": exc})

# 1. Baseline real repo copy -> must be 0
run_case("G00_baseline", "expect 0", lambda R: None)

# 2. Empty list "무효_런": [] + VOID_RUNS='' + doc VOID=''
def m_empty_list(R):
    edit_json(R, P.CARD_REL, lambda d: d[vk].update({"무효_런": []}))
    edit_file(R, P.RUNNER_REL, lambda s: s.replace(f"VOID_RUNS='{nm0} {sl0}'", "VOID_RUNS=''"))
    edit_file(R, P.DOC_REL, lambda s: s.replace(f"VOID='{nm0} {sl0}'", "VOID=''"))
run_case("G01_empty_void_list_bypasses_decision", "BUG if rc!=2 (empty list skips statement check and drops void run!)", m_empty_list)

# 3. 65-hex string in statement (contains valid 64-hex as prefix!)
def m_65hex_in_stmt(R):
    def f(d):
        hit = [x for x in d["decisions"] if x.get("id") == did0][0]
        hit["statement"] = hit["statement"].replace(sl0, sl0 + "f")
    edit_json(R, P.DECISIONS_REL, f)
run_case("G02_65hex_hash_in_statement", "BUG if rc==0 (65-hex substring matched as 64-hex!)", m_65hex_in_stmt)

# 4. Run ID with extra trailing digit in statement (gbthv1_20261218_0911540)
def m_runid_suffix_in_stmt(R):
    def f(d):
        hit = [x for x in d["decisions"] if x.get("id") == did0][0]
        hit["statement"] = hit["statement"].replace(nm0, nm0 + "9")
    edit_json(R, P.DECISIONS_REL, f)
run_case("G03_runid_extra_digit_in_statement", "BUG if rc==0 (unbounded run-id regex matches prefix!)", m_runid_suffix_in_stmt)

# 5. Second 64-hex hash in UPPERCASE in statement
def m_upper_second_hash(R):
    def f(d):
        hit = [x for x in d["decisions"] if x.get("id") == did0][0]
        hit["statement"] += " (other sha256: " + "B"*64 + ")"
    edit_json(R, P.DECISIONS_REL, f)
run_case("G04_uppercase_second_64hex_in_statement", "BUG if rc==0 (uppercase 64-hex ignored by [0-9a-f]{64}!)", m_upper_second_hash)

# 6. Mixed-case second 64-hex hash (starts with 'A', rest lowercase hex)
def m_mixed_second_hash(R):
    def f(d):
        hit = [x for x in d["decisions"] if x.get("id") == did0][0]
        hit["statement"] += " (other sha256: A" + "b"*63 + ")"
    edit_json(R, P.DECISIONS_REL, f)
run_case("G05_mixedcase_second_64hex_in_statement", "BUG if rc==0 (mixed-case 64-hex ignored!)", m_mixed_second_hash)

# 7. Duplicate key in checkpoint ledger (uma_checkpoint_provenance_2026_09_13.json)
def m_dup_ledger_key(R):
    def f(s):
        k = '"sha256":'
        i = s.find(k)
        assert i != -1
        return s[:i] + '"sha256": "' + "0"*64 + '", ' + s[i:]
    edit_file(R, P.LEDGER_REL, f)
run_case("G06_duplicate_key_in_ledger", "BUG if rc==0 (ledger read without _nodup, unlike card/decisions and §5 LG!)", m_dup_ledger_key)

# 8. Non-string statement (e.g. list) in void decision -> unhandled TypeError vs rc 2
def m_nonstring_stmt(R):
    def f(d):
        hit = [x for x in d["decisions"] if x.get("id") == did0][0]
        hit["statement"] = [nm0, sl0]
    edit_json(R, P.DECISIONS_REL, f)
run_case("G07_nonstring_statement_crashes", "BUG if unhandled TypeError (rc==-1) instead of rc==2", m_nonstring_stmt)

# 9. decision_state == "active " (trailing space) -> expect 2
def m_dec_state_space(R):
    def f(d):
        hit = [x for x in d["decisions"] if x.get("id") == did0][0]
        hit["decision_state"] = "active "
    edit_json(R, P.DECISIONS_REL, f)
run_case("G08_decision_state_trailing_space", "expect 2", m_dec_state_space)

# 10. Amendment status == "active (superseded)" vs "active_pending" vs " active"
run_case("G09_status_active_paren", "check rc (0 expected for 'active (…)')", lambda R: edit_json(R, P.CARD_REL, lambda d: d[vk].update({"status": "active (note)"})))
run_case("G10_status_active_pending", "expect 2", lambda R: edit_json(R, P.CARD_REL, lambda d: d[vk].update({"status": "active_pending"})))
run_case("G11_status_leading_space_active", "check rc", lambda R: edit_json(R, P.CARD_REL, lambda d: d[vk].update({"status": " active"})))

# 11. Two void rows in card pointing to SAME decision ID (same pair -> duplicate run name)
def m_two_same_dec(R):
    def f(d):
        d["⏩_개정_99_dup"] = dict(d[vk])
    edit_json(R, P.CARD_REL, f)
run_case("G12_two_amendments_same_void_run", "expect 2", m_two_same_dec)

# 12. Two void rows with TWO separate decisions, but card swaps pairs across the two decisions
def m_two_decs_swapped(R):
    nm2, sl2, did2 = "gbthv1_20261219_000000", "b"*64, "D-2026-12-19-void-test"
    def fd(d):
        d["decisions"].append({"id": did2, "decision_state": "active", "statement": f"void {nm2} seal {sl2}"})
    edit_json(R, P.DECISIONS_REL, fd)
    def fc(d):
        d[vk]["무효_런"]["봉인_sha256"] = sl2
        d["⏩_개정_99_void2"] = {"status": "active", "결정": did2, "무효_런": {"id": nm2, "봉인_sha256": sl0}}
    edit_json(R, P.CARD_REL, fc)
    edit_file(R, P.RUNNER_REL, lambda s: s.replace(f"VOID_RUNS='{nm0} {sl0}'", f"VOID_RUNS='{nm0} {sl2}\n{nm2} {sl0}'"))
run_case("G13_two_decisions_swapped_pairs", "expect 2", m_two_decs_swapped)

# 13. Alter single pin in §2, §4, §5 -> expect rc 1 (stale)
run_case("G14_tamper_sec2_PIN_CODE", "expect 1", lambda R: edit_file(R, P.DOC_REL, lambda s: s.replace("e26c1da775374e9c", "f26c1da775374e9c", 1)))
run_case("G15_tamper_sec4_CODE_SHA", "expect 1", lambda R: edit_file(R, P.DOC_REL, lambda s: s.replace("CODE_SHA=5", "CODE_SHA=6", 1)))
run_case("G16_tamper_sec5_PIN_PATHS", "expect 1", lambda R: edit_file(R, P.DOC_REL, lambda s: s.replace("se_sym_slab.py'", "se_sym_slab.py tools/wad/x.py'", 1)))
run_case("G17_tamper_sec5_VOID", "expect 1", lambda R: edit_file(R, P.DOC_REL, lambda s: s.replace(f"VOID='{nm0} {sl0}'", "VOID=''", 3)))

# 14. Same-pair duplicated inside a single amendment's "무효_런" list: [{"id": nm0, "봉인_sha256": sl0}, {"id": nm0, "봉인_sha256": sl0}]
def m_dup_row_in_list(R):
    edit_json(R, P.CARD_REL, lambda d: d[vk].update({"무효_런": [d[vk]["무효_런"], dict(d[vk]["무효_런"])]}))
run_case("G18_dup_row_in_void_list", "expect 2", m_dup_row_in_list)

open("/tmp/gs_probe_B/probe_05_pins_generator_redteam.json", "w", encoding="utf-8").write(json.dumps(results, indent=2, ensure_ascii=False) + "\n")
for r in results:
    print(f"  rc={r['rc']:2d}  {r['name']:42s}  {r['expect_note']}  {r['exc'] or ''}")
