"""Merge the two bit-proof summaries (case subsets run in two processes) into one evidence JSON and print a table."""
import json
import sys

a = json.load(open(sys.argv[1]))
b = json.load(open(sys.argv[2]))
out = sys.argv[3]
assert a["code_sha256"] == b["code_sha256"] and a["env"] == b["env"] and a["bed"] == b["bed"]
m = dict(a)
m["cases"] = {}
order = ["C0", "P1", "P2", "P3", "P4", "N1", "N2"]
for k in order:
    m["cases"][k] = a["cases"].get(k) or b["cases"].get(k)
m["all_pass"] = all(v["pass"] for v in m["cases"].values())
m["runs_in"] = "two processes (8c cases · 10c + 6c cases), each run its own process, TI_CPU_MAX_NUM_THREADS=1"
open(out, "w", encoding="utf-8").write(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
print("code", json.dumps(m["code_sha256"]))
print("env", json.dumps(m["env"]))
for k in order:
    c = m["cases"][k]
    cmp_ = c["compare"]
    ra, rb = c["runs"]["a"], c["runs"]["b"]
    print(f"{k} {c['cells']}c {ra['run']} vs {rb['run']} expect {c['expect']} got {cmp_['verdict']} pass={c['pass']} "
          f"receipt_same={cmp_['receipt_same_except_volatile']} n_diff_keys={cmp_['n_receipt_diff_keys']} "
          f"npz_file_same={cmp_['npz_file_bytes_same']} npz_common_same={cmp_['npz_common_members_same']} "
          f"n_diff_members={len(cmp_['npz_diff_members'])} only_b={cmp_['npz_members_only_in_b']} "
          f"steps {ra['steps']} / {rb['steps']} wall {ra['wall_s']}/{rb['wall_s']} s")
    if cmp_["verdict"] == "DIFFERENT":
        print("   first diff keys:", cmp_["receipt_diff_keys"][:12])
print("all_pass", m["all_pass"])
