import hashlib, json, os, re

REPO = "/tmp/gs_review_4a09b2d70"
DOC = os.path.join(REPO, "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")
RUNNER = os.path.join(REPO, "tools/wad/run_gb_theta_uma_kgy.sh")
PINS_PY = os.path.join(REPO, "tools/wad/theta_v1_kgy_pins.py")
TEST_SH = os.path.join(REPO, "tools/wad/test_theta_v1_kgy_block.sh")
CARD = os.path.join(REPO, "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json")
LEDGER = os.path.join(REPO, "db/properties/uma_checkpoint_provenance_2026_09_13.json")
DECS = os.path.join(REPO, "db/governance/decisions.json")

def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()

def sha_file(p):
    return sha_bytes(open(p, "rb").read())

doc_text = open(DOC, encoding="utf-8").read()

def extract_fence(md, heading_prefix):
    idx = md.find(heading_prefix)
    assert idx != -1, heading_prefix
    m = re.search(r"```bash\n(.*?)\n```", md[idx:], re.S)
    assert m, heading_prefix
    return m.group(1) + "\n"

f2 = extract_fence(doc_text, "## 2. ")
f4 = extract_fence(doc_text, "## 4. ")
f5 = extract_fence(doc_text, "## 5. ")

def get_var(block, name):
    m = re.search(rf"^{name}='([^']*)'", block, re.M)
    if m:
        return m.group(1)
    m = re.search(rf"^{name}=([^\n]+)", block, re.M)
    return m.group(1) if m else None

pin_in_2 = get_var(f2, "PIN_IN")
pin_in_4 = get_var(f4, "PIN_IN")
pin_code_2 = get_var(f2, "PIN_CODE")
void_2 = get_var(f2, "VOID")
void_4 = get_var(f4, "VOID")
void_5 = get_var(f5, "VOID")
drv_4 = get_var(f4, "DRV_SHA")
run_4 = get_var(f4, "RUN_SHA")
code_sha_4 = get_var(f4, "CODE_SHA")
ck_4 = get_var(f4, "CK")
pin_paths_5 = get_var(f5, "PIN_PATHS")

computed_code_sha = sha_bytes((pin_code_2 + "\n").encode("utf-8"))

# Verify every PIN_CODE entry against repo
code_checks = []
for line in pin_code_2.splitlines():
    h, rel = line.split("  ")
    actual = sha_file(os.path.join(REPO, rel))
    code_checks.append({"rel": rel, "pin": h, "actual": actual, "match": h == actual})

# Verify every PIN_IN entry against repo
in_dir = os.path.join(REPO, "db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25")
in_checks = []
for line in pin_in_2.splitlines():
    h, fn = line.split("  ")
    actual = sha_file(os.path.join(in_dir, fn))
    in_checks.append({"file": fn, "pin": h, "actual": actual, "match": h == actual})

runner_text = open(RUNNER, encoding="utf-8").read()
runner_void = re.search(r"^VOID_RUNS='([^']*)'", runner_text, re.M).group(1)
runner_code_files = re.search(r'^CODE_FILES="([^"]*)"', runner_text, re.M).group(1)
runner_util_max = re.search(r"^UTIL_MAX=([0-9]+);", runner_text, re.M).group(1)

# Check prose mentions of CODE_SHA and block hashes in doc and GS prompt
prose_code_sha_doc = re.findall(r"CODE_SHA[^0-9a-f]*([0-9a-f]{8,64})", doc_text)
gs_prompt = open(os.path.join(REPO, "kb/reviews/codex_GS_prompt_dem03_gr_fix_bundle_2026_12_18.md"), encoding="utf-8").read()
prose_code_sha_gs = re.findall(r"CODE_SHA[^0-9a-f]*([0-9a-f]{8,64})", gs_prompt)
prose_hashes_gs = re.findall(r"§[245][^0-9a-f]*`([0-9a-f]{16})`", gs_prompt)

# Check decisions for amend5 & amend6 (NO W/sigma values!)
decs = json.load(open(DECS, encoding="utf-8"))["decisions"]
amend_meta = {}
for did in ("D-2026-12-18-dem-req03-gb-theta-uma-amend5-v1-void-run", "D-2026-12-21-dem-req03-gb-theta-uma-amend6-v1-util-gate-off"):
    hits = [d for d in decs if d.get("id") == did]
    amend_meta[did] = [{"decision_state": h.get("decision_state"), "status": h.get("status"), "results_seen": h.get("results_seen")} for h in hits]

# Check card amend5 & amend6 keys (NO W/sigma values!)
card = json.load(open(CARD, encoding="utf-8"))
card_amends = {k: {"status": v.get("status"), "decision": v.get("결정"), "void_run": v.get("무효_런")} for k, v in card.items() if k.startswith("⏩_개정_5") or k.startswith("⏩_개정_6")}

out = {
    "file_sha256_16": {
        "run_gb_theta_uma_kgy.sh": sha_file(RUNNER)[:16],
        "theta_v1_kgy_pins.py": sha_file(PINS_PY)[:16],
        "test_theta_v1_kgy_block.sh": sha_file(TEST_SH)[:16],
    },
    "block_sha256_16": {
        "sec2_with_nl": sha_bytes(f2.encode())[:16],
        "sec2_no_nl": sha_bytes(f2[:-1].encode())[:16],
        "sec4_with_nl": sha_bytes(f4.encode())[:16],
        "sec4_no_nl": sha_bytes(f4[:-1].encode())[:16],
        "sec5_with_nl": sha_bytes(f5.encode())[:16],
        "sec5_no_nl": sha_bytes(f5[:-1].encode())[:16],
    },
    "consistency": {
        "PIN_IN_2_eq_4": pin_in_2 == pin_in_4,
        "PIN_IN_count": len(in_checks),
        "PIN_IN_all_match_repo": all(x["match"] for x in in_checks),
        "PIN_CODE_count": len(code_checks),
        "PIN_CODE_all_match_repo": all(x["match"] for x in code_checks),
        "DRV_SHA_matches": drv_4 == [x["actual"] for x in code_checks if x["rel"] == "tools/wad/gb_theta_uma.py"][0],
        "RUN_SHA_matches": run_4 == [x["actual"] for x in code_checks if x["rel"] == "tools/wad/run_gb_theta_uma_kgy.sh"][0],
        "CODE_SHA_in_sec4": code_sha_4,
        "CODE_SHA_computed_from_sec2": computed_code_sha,
        "CODE_SHA_matches": code_sha_4 == computed_code_sha,
        "CK_matches_ledger": ck_4 == json.load(open(LEDGER, encoding="utf-8"))["기준_체크포인트"]["sha256"],
        "PIN_PATHS_5_eq_sec2_paths": pin_paths_5 == " ".join(x["rel"] for x in code_checks),
        "PIN_PATHS_5_eq_runner_CODE_FILES": pin_paths_5 == runner_code_files,
        "VOID_all_eq": void_2 == void_4 == void_5 == runner_void,
        "runner_UTIL_MAX": runner_util_max,
    },
    "prose_check": {
        "doc_CODE_SHA_mentions": prose_code_sha_doc,
        "gs_prompt_CODE_SHA_mentions": prose_code_sha_gs,
        "gs_prompt_sec_hashes": prose_hashes_gs,
    },
    "amend_meta": amend_meta,
    "card_amends": card_amends,
}
open("/tmp/gs_probe_B/probe_01_pins_and_hashes.json", "w", encoding="utf-8").write(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
print(json.dumps(out, indent=2, ensure_ascii=False))
