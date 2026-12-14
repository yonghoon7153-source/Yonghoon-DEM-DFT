"""COAT3B0R2-HOLD-1214. Read-only receipt replay from the review tree. No runner."""
import hashlib
import json
import math
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
DATA = Path("docs/data/coating_stage3b0_r2_20261214")
RET = DATA / "return_406840"
RUN = Path("docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh")
SCRIPT = "scripts/coating_mpm_stage3b_r2.py"
PIN = "c97008b49036458196b5bf092e01f4923f4402cb"


def require(ok, key):
    if not ok:
        raise ValueError(key)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def canon(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False)


def strict_pairs(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate key")
    return result


def read(p):
    result = json.loads(p.read_text(encoding="utf-8"), object_pairs_hook=strict_pairs)
    canon(result)
    return result


def manifest(lines):
    result = {}
    for line in lines.strip().splitlines():
        sig, name = line.split("  ", 1)
        require(re.fullmatch("[0-9a-f]{64}", sig) and name not in result, "manifest")
        result[name] = sig
    return result


def main():
    for path, digest in (
        (RUN, "dab8e83a41c2ddb799b474db1870f36ff2d7f0421fe5e61d530a4ad90ae225a1"),
        (DATA/"README.md", "a04ab0e22ec4053a99cd384990fd2c34cdb19cda39f8c4165d892b1f63b9f51c"),
        (DATA/"recheck_20261214.json", "b9b280f3f785462ea9ce02e21c6690217e2cd974d5d7bc44c8c63cfcb47ddbd7"),
        (RET/"SHA256SUMS.txt", "0bf9c1b10a15f00c4d86878ac73444dd9dd5944f58f2a76a911cc273dcb64663"),
    ):
        require(sha(path) == digest, path.name)
    sh = RUN.read_text(encoding="utf-8")
    pins = manifest(sh.split('PINNED_SHA256="', 1)[1].split('"', 1)[0])
    require(len(pins) == 21 and all(sha(Path(f)) == h for f, h in pins.items()), "pins")
    arms = sh.split('EXPECTED_ARMS="', 1)[1].split('"', 1)[0].split()
    require(len(set(arms)) == len(arms) == 7, "arm ids")
    sums = manifest((RET/"SHA256SUMS.txt").read_text(encoding="utf-8"))
    require(set(sums) == {a+"/arm_receipt.json" for a in arms} |
            {"stage3b0_r2_summary.json", "env_host.json"}, "receipt set")
    files = {p.relative_to(RET).as_posix() for p in RET.rglob("*") if p.is_file()}
    require(files == set(sums) | {"SHA256SUMS.txt"}, "unexpected file")
    require(all(sha(RET/f) == h for f, h in sums.items()), "return hashes")
    require(all(b"\r" not in (RET/f).read_bytes() for f in files), "CR")

    sys.path.insert(0, str(Path("scripts").resolve()))
    import coating_mpm_stage3b_r2 as ev
    require(Path(ev.__file__).resolve() == Path(SCRIPT).resolve(), "module")
    records = ev._load_arm_receipts_r2(RET, "S3B0R2_")
    require(set(records) == set(arms), "receipt ids")
    summary = read(RET/"stage3b0_r2_summary.json")
    env = read(RET/"env_host.json")
    other = read(DATA/"recheck_20261214.json")
    scope = dict(label="DEVELOPMENT_DATA_ONLY", physics_result=False, stage3_go=False,
                 three_dimensional_go=False, posthoc_amendment=True, amendment_id="G3B0-R2-C1",
                 design_decision_note="S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정")
    for obj in [*records.values(), other, summary]:
        require(canon({k: obj[k] for k in scope}) == canon(scope), "scope")
    prov = summary["provenance"]
    keys = set()
    for table in ("pinned_7_sources", "code_hashes", "stage3b_r2_code_hashes"):
        for path, h in prov[table].items():
            require(pins.get(path) == h, "provenance")
            keys.add(path)
    require(other["evaluator_sha256"] == pins[SCRIPT], "evaluator digest")
    require(env["bundle_class"] == "partial_or_unverified" and env["arms_found"] == 7, "recovery")
    res = ev.evaluate_stage3b0_r2_suite(records)
    check = ev.verify_stage3b0_r2_summary_consistency(summary, res)
    require(canon(res) == canon({k:summary[k] for k in res}), "execution summary")
    require(set(summary)-set(res) == {"wall_s", "provenance"}, "summary extras")
    require(canon(other["summary_consistency"]) ==
            canon({k:check[k] for k in ("pass", "errors")}), "check projection")
    require(check == {"pass":False, "errors":["recomputed_G3B0_R2_L_not_true"],
                      "verdict":None}, "strict export")
    require(res["verdict"] == other["verdict_recomputed"] == other["verdict_in_summary"]
            == env["recomputed_verdict"] == "3B0_R2_HOLD", "verdict")
    for k in ("arm_statuses", "gates", "details"):
        require(canon(res[k]) == canon(other[k]), k)
    require(res["gates"] == {"G3B0-R2-L":False, "G3B0-R2-NEG":True, "G3B0-R2-C":False}, "gates")
    require(all(res["arm_statuses"][a] == "COMPLETE" for a in arms), "completion")

    detail = res["details"]
    l = detail["G3B0-R2-L"]
    c = detail["G3B0-R2-C"]
    fields = ("sum_pos_se_se", "sum_pos_st1", "sum_pos_blade", "sum_pos_st2")
    residuals = ("max_identity_rel_residual", "max_registered_step_identity_rel_residual",
                 "max_registered_cum_identity_rel_residual", "max_registered_identity_rel_residual")
    sizes = {}
    for aid in arms:
        a = records[aid]
        require(canon(a) == canon(read(RET/aid/"arm_receipt.json")), "strict read")
        require(a["arm_id"] == aid and a["w_ad"] == 0 and a["status"] == "COMPLETE", aid)
        j = a["ledger_summary"]
        require(j["sum_pos_subproj"] == sum(j[x] for x in fields)
                == j["sum_pos_blade"], "component tally")
        require(all(j[x] == 0 for x in fields if x != "sum_pos_blade"), "other projections")
        require(j["cum_E_exit"] == 0 and all(0 <= j[x] <= 1e-12 for x in residuals), "ledger")
        require(l[aid]["pass"] == (j["sum_pos_subproj"] == 0), "L")
        if not l[aid]["pass"]:
            require(l[aid]["errors"] == ["gate_GL_failed"] and
                    l[aid]["gate_GL"]["errors"] == ["sum_pos_subproj_nonzero"], "L cause")
        require(all(a[x] > 0 for x in ("P_bar_W_half", "P_bar_W", "P_bar_W_double",
                                        "P_dwell", "L_c_jn_corrected_total"))
                and a["n_pinched_dwell_end"] >= 1 and math.isfinite(a["I_pinch"])
                and a["I_pinch"] >= 0, "pinch")
        sizes[aid] = {x:j[x] for x in (*fields, "sum_pos_subproj", "cum_E_exit", "max_w_b")}
        sizes[aid].update(ke_release_start_cluster=a["ke_release_start_cluster"],
                          max_of_registered_checks=max(j[x] for x in residuals))
    # Independent arithmetic confined to the recorded comparisons.
    def val(grid, tag, metric):
        return records[f"S3B0R2_C{grid}_MU50_DT{tag}_S202"][metric]

    for m in ("P_bar_W", "P_dwell"):
        for g in (24, 36):
            b, f = val(g, str(g), m), val(g, str(g)+"H", m)
            relative = abs(f-b)/abs(f)
            row = {"pass":relative <= 0.05 + 1e-12, "base":b, "fine":f, "rel_diff":relative}
            require(canon(row) == canon(c[f"dt{g}_pair"][m]), "dt")
        x = [val(g, "36", m) for g in (18, 24, 36)]
        d1, d2 = x[1]-x[0], x[2]-x[1]
        r1, r2, ratio = abs(d1)/abs(x[2]), abs(d2)/abs(x[2]), abs(d1)/abs(d2)
        ga = r2 <= 0.05
        sat = max(r1,r2) <= 0.02
        order = d1*d2 > 0 and ratio >= 0.843 and r1 <= 0.15
        row = dict(x=x, d1=d1, d2=d2, d1_rel=r1, d2_rel=r2, R=ratio,
                   ga_ok=ga, sat_ok=sat, ord_ok=order)
        row["pass"] = ga and (sat or order)
        require(canon(row) == canon({k:c["grid_18_24_36"][m][k] for k in row}), "grid")
    for seed in (101, 202):
        aid = f"S3B0R2_C36_MU50_DT36_S{seed}"
        a = records[aid]
        require(a["n_attached"] == 0 and a["n_separated"] + a["n_domain_exit"] == 7
                and a["per_disk_tail_am_jn_max"] == [0.0]*7
                and a["bar_theta_react_total_deg"]["eps"] == 0
                and detail["G3B0-R2-NEG"][aid]["pass"], "NEG")
    # Reproduce the rounded entries already printed in the input documents.
    md = (DATA/"README.md").read_text(encoding="utf-8")
    def check_line(key, *tokens):
        lines = [line for line in md.splitlines() if line.startswith("| " + key)]
        require(len(lines) == 1, "unique table row: " + key)
        line = lines[0].replace("−", "-").replace("**", "").replace(chr(96), "")
        require(all(token in line for token in tokens), "printed values: " + key)

    for aid, v in sizes.items():
        if v["sum_pos_subproj"] > 0:
            check_line(chr(96)+aid+chr(96), "sum_pos_subproj_nonzero",
                       f'{v["sum_pos_subproj"]:.2e}', f'{v["max_of_registered_checks"]:.2e}')
    for metric in ("P_bar_W", "P_dwell"):
        for grid in (24, 36):
            z = c[f"dt{grid}_pair"][metric]
            label = " (36c · dt vs dt/2)" if grid == 36 else " (24c)"
            prefix = f"dt{grid} 쌍" + (label if metric == "P_bar_W" else "")
            check_line(prefix+" | "+chr(96)+metric+chr(96),
                       f'{z["base"]:.4f} · {z["fine"]:.4f}', f'{z["rel_diff"]:.2%}'.replace("%"," %"),
                       "통과" if z["pass"] else "실패")
        z = c["grid_18_24_36"][metric]
        check_line("격자 18 → 24 → 36c (GC-1) | "+chr(96)+metric+chr(96),
                   f'd1 {z["d1"]:.4f} · d2 {z["d2"]:.4f}',
                   f'd2 {z["d2_rel"]:.2%} · R {z["R"]:.3f}'.replace("%"," %"),
                   "통과" if z["pass"] else "실패")
    b = records["S3B0R2_C36_MU50_DT36_S202"]["P_dwell"]
    a = records["S3B0R2_C36_MU50_DT36_S101"]["P_dwell"]
    require(f"s202 {b:.3f} · s101 {a:.3f}" in md and f"{abs(b-a)/b:.0%}" == "37%",
            "reported seed comparison, denominator S202")
    require({r["n_pinched_dwell_end"] for r in records.values()} == {2,3}, "pinched range")
    out = dict(review_pin=PIN, **scope, readme_gate_rows_match=True, recovered_class=env["bundle_class"],
               pins_verified=len(pins), recorded_pin_paths=len(keys),
               unlisted_in_provenance=sorted(set(pins)-keys),
               git_head_sha_in_summary=prov["git_head_sha"], hashes_verified=len(sums),
               evaluator_sha256=pins[SCRIPT], summary_evaluated_fields_equal=True,
               recheck_status_gates_details_and_check_projection_equal=True,
               strict_bundle_check=check, verdict=res["verdict"], gates=res["gates"],
               statuses=res["arm_statuses"], ledger_extract=sizes, details=detail)
    sys.stdout.buffer.write((json.dumps(out, ensure_ascii=False, sort_keys=True,
                                       indent=2, allow_nan=False)+"\n").encode("utf-8"))


if __name__ == "__main__":
    main()
