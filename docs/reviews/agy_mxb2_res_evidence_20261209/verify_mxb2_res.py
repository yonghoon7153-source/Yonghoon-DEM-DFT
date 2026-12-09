#!/usr/bin/env python3
"""Independent cross-verification script for MXB2-RES-1209.

Recomputes every per-seed, n=3, and auxiliary n=4 statistic from scratch using
only integer frame counts in out/arms/*.json and the 11-24 development seed
record (b2_u_c_contacts.json), WITHOUT importing or calling mixer_b2_readout.py
or recompute_check.py.
"""

from datetime import datetime, timezone
from fractions import Fraction
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tarfile

from scipy import stats


REPO = Path(__file__).resolve().parents[3]
RESULT_DIR = REPO / "docs/data/mixer_b2_readout_400600_20261209"
OUT_DIR = RESULT_DIR / "out"
DEV_JSON = REPO / "docs/reviews/mixer_b2_pair_return_20261124/b2_u_c_contacts.json"
READOUT_TOOL = REPO / "docs/reviews/mixer_b2_multiseed_20261202/readout_block/mixer_b2_readout.py"
BLOCK_TXT = REPO / "docs/reviews/mixer_b2_multiseed_20261202/readout_block/block.txt"
E0_RECEIPT = REPO / "docs/data/mixer_e0_pilot_20261116_return/receipt.json"
REG_OBSERVER = REPO / "scripts/mixer_precal_observe.py"
PREREG_ORIG = REPO / "docs/reviews/mixer_b2_multiseed_20261202/preregistration.md"
B2S3C_SUPP = REPO / "docs/reviews/agy_supp_20261206/04_mixer_b2/B2S3C_sanitized/collection_wyiax47k.json"
RESUME_RET_DIR = REPO / "docs/data/mixer_b2_resume_return_20261208"

ARMS = ("B2S2U", "B2S2C", "B2S3U", "B2S3C", "B2S4U", "B2S4C")
PAIRS = (("B2S2", 15485863), ("B2S3", 86028121), ("B2S4", 104395301))
EXPECTED_TGZ_SHA = "3ad2134667f52bc19fe9254ec8ccc1c7b63f123fffa2ea3b577c02ee6ccdf9c8"
EXPECTED_TGZ_BYTES = 50140
EXPECTED_BLOCK_MD5 = "d144084150882a598088c1cce9048e97"
EXPECTED_PREREG_OBS_SHA = "bb2f322987fa6eb2e49159e6cc1447f5264036fc9cd84b3f4d59a60ffbc63710"
T_REG_N3 = 4.30265
T_REG_N4 = 3.18245
THRESH_PP = 2.0
DUMP_EVERY = 32976
WINDOW_START = 134
WINDOW_END = 233
EXPECTED_DENOM = 99158

HYGIENE_RE = re.compile(
    "|".join([
        "/" + "lustre" + "/",
        "/" + "home" + "/",
        "/" + "Users" + "/",
        r"[A-Za-z]:\\",
        "~" + "/",
        "@",
        r"192\.168\.",
        r"10\.\d+\.\d+\.\d+",
    ]),
    re.IGNORECASE,
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def canon_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def utc_iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def parse_embedded_profile_readonly(tool_path: Path) -> dict:
    """Parse EMBEDDED JSON literal as plain text (never imports mixer_b2_readout.py)."""
    src = tool_path.read_text(encoding="utf-8")
    marker = 'EMBEDDED = json.loads(r"""'
    i = src.index(marker) + len(marker)
    j = src.index('""")', i)
    return json.loads(src[i:j])


def indep_category(metric: str, lo: float, hi: float) -> str:
    if metric == "se_frac_in_clusters":
        if hi <= -THRESH_PP:
            return "practical"
        if hi < 0.0:
            return "direction_only"
        if lo > 0.0:
            return "opposite"
        return "includes_zero"
    if lo >= THRESH_PP:
        return "practical"
    if lo > 0.0:
        return "direction_only"
    if hi < 0.0:
        return "opposite"
    return "includes_zero"


def main() -> int:
    print("MXB2-RES-1209 INDEPENDENT VERIFICATION")
    print("=" * 72)

    # ------------------------------------------------------------------
    # [V1] Integrity, archive byte-equality, receipt identity, hygiene
    # ------------------------------------------------------------------
    print("\n[V1] INTEGRITY, IDENTITY, HYGIENE")
    tgz_path = RESULT_DIR / "out.tgz"
    tgz_bytes = tgz_path.read_bytes()
    tgz_sha = sha256_bytes(tgz_bytes)
    print(f"out.tgz bytes={len(tgz_bytes)} (expected {EXPECTED_TGZ_BYTES}, match={len(tgz_bytes) == EXPECTED_TGZ_BYTES})")
    print(f"out.tgz sha256={tgz_sha} (match={tgz_sha == EXPECTED_TGZ_SHA})")

    sums_lines = (OUT_DIR / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    sums_ok = 0
    for ln in sums_lines:
        want_h, rel = ln.split("  ", 1)
        got_h = sha256_file(OUT_DIR / rel)
        if got_h == want_h:
            sums_ok += 1
    print(f"out/SHA256SUMS entries={len(sums_lines)} ok={sums_ok}/{len(sums_lines)}")

    tar_members = []
    tar_unsafe = 0
    tar_nonreg = 0
    tar_byte_eq = 0
    tar_meta_det = 0
    with gzip.GzipFile(fileobj=io.BytesIO(tgz_bytes), mode="rb") as gz:
        with tarfile.open(fileobj=gz, mode="r:") as tf:
            for m in tf.getmembers():
                tar_members.append(m.name)
                if m.name.startswith("/") or ".." in m.name.split("/") or "\\" in m.name:
                    tar_unsafe += 1
                if not m.isfile():
                    tar_nonreg += 1
                    continue
                if m.mode == 0o600 and m.mtime == 0:
                    tar_meta_det += 1
                rel = m.name[len("out/"):] if m.name.startswith("out/") else m.name
                member_data = tf.extractfile(m).read()
                if member_data == (OUT_DIR / rel).read_bytes():
                    tar_byte_eq += 1
    out_files = sorted(str(p.relative_to(OUT_DIR)).replace("\\", "/") for p in OUT_DIR.rglob("*") if p.is_file())
    print(f"out.tgz members={len(tar_members)} (out/ files={len(out_files)}) unsafe={tar_unsafe} nonreg={tar_nonreg} "
          f"byte_eq={tar_byte_eq}/{len(tar_members)} det_mode0600_mtime0={tar_meta_det}/{len(tar_members)}")
    print(f"out.tgz member_list={tar_members}")

    receipt = json.loads((OUT_DIR / "receipt.json").read_text(encoding="utf-8"))
    readout = json.loads((OUT_DIR / "readout.json").read_text(encoding="utf-8"))
    e0_rec = json.loads(E0_RECEIPT.read_text(encoding="utf-8"))
    embedded = parse_embedded_profile_readonly(READOUT_TOOL)

    tool_sha = sha256_file(READOUT_TOOL)
    reg_obs_sha = sha256_file(REG_OBSERVER)
    block_md5 = hashlib.md5(BLOCK_TXT.read_bytes()).hexdigest()
    e0_obs = e0_rec["observer_modules_sha256"]
    rec_obs = receipt["observer_sha256"]
    obs_match_count = sum(1 for k, v in e0_obs.items() if rec_obs.get(k) == v)
    elapsed_s = receipt["finished_unix"] - receipt["started_unix"]

    print(f"tool_sha256 match={receipt['tool_sha256'] == tool_sha} ({tool_sha})")
    print(f"observer 9 modules match E0 approved B={obs_match_count}/{len(e0_obs)} (exact_dict={rec_obs == e0_obs})")
    print(f"registered_observer sha256 match scripts/mixer_precal_observe.py={reg_obs_sha == EXPECTED_PREREG_OBS_SHA == receipt['registered_observer']['sha256']}")
    print(f"block.txt md5={block_md5} (match={block_md5 == EXPECTED_BLOCK_MD5})")
    print(f"receipt slurm_job_id={receipt['slurm_job_id']} attempt={receipt['attempt']} cpus={receipt['cpus']} "
          f"elapsed_s={elapsed_s:.6f} (round={round(elapsed_s)}) rules={receipt['rules']} "
          f"runtime={receipt['runtime']}")

    cr_total = 0
    hygiene_hits = 0
    for rel in out_files:
        raw = (OUT_DIR / rel).read_bytes()
        cr_total += raw.count(b"\r")
        txt = raw.decode("utf-8")
        if HYGIENE_RE.search(txt):
            hygiene_hits += 1
    print(f"out/ hygiene scan files={len(out_files)} CR={cr_total} HYGIENE_HITS={hygiene_hits}")

    # ------------------------------------------------------------------
    # [V2] Independent per-arm checks & per-seed C - U recomputation
    # ------------------------------------------------------------------
    print("\n[V2] INDEPENDENT PER-ARM & PER-SEED C - U RECOMPUTATION")
    arm_data = {}
    expected_steps = [k * DUMP_EVERY for k in range(WINDOW_START, WINDOW_END + 1)]
    for arm in ARMS:
        aj = json.loads((OUT_DIR / "arms" / f"{arm}.json").read_text(encoding="utf-8"))
        arm_data[arm] = aj
        fc = aj["frame_counts"]
        rows = fc["rows"]
        denom = fc["denominator_se"]
        steps = [r[0] for r in rows]
        bounds_ok = all(
            0 <= r[3] <= r[1] <= r[4] <= denom and 0 <= r[5] <= r[2] <= r[6] <= denom
            for r in rows
        )
        sum_clu = sum(r[1] for r in rows)
        sum_att = sum(r[2] for r in rows)
        obs_c = aj["counts"]["observed"]
        w = str(embedded["arms"][arm]["wave"])
        wf = embedded["waves"][w]["files"]
        ctrl_ok = all(
            aj["controls"][k] == wf[f"assets/{arm}/{k}"]
            for k in ("in.mixer", "deck_meta.json", "Drum.stl", "Front.stl", "Back.stl")
        )
        arch_ok = aj["archives"] == embedded["arms"][arm]["archives"]
        print(
            f"  {arm}: status={aj['status']} kind={aj['kind']} rows={len(rows)} steps_ok={steps == expected_steps} "
            f"denom={denom} bounds_ok={bounds_ok} totals_ok={(sum_clu == aj['totals']['cluster'] and sum_att == aj['totals']['contact'])} "
            f"SE={obs_c['SE']} AM_P={obs_c['AM_P']} AM_S={obs_c['AM_S']} AM_sum={obs_c['AM_P'] + obs_c['AM_S']} "
            f"init_miss={aj['counts']['initial_missing']} ctrl_ok={ctrl_ok} arch_ok={arch_ok} "
            f"t=[{utc_iso(aj['started_unix'])} .. {utc_iso(aj['finished_unix'])}]"
        )

    max_float_diff_pairs = 0.0
    exact_frac_matches = 0
    all_frame_sds = []
    pair_exact_deltas = {"se_frac_in_clusters": [], "se_attached_any_frac": []}

    for fam, seed in PAIRS:
        u = arm_data[fam + "U"]
        c = arm_data[fam + "C"]
        ro_p = readout["pairs"][fam]
        assert u["seed"] == c["seed"] == seed
        assert u["ratio"] == 0.1 and c["ratio"] == 1.0
        assert u["role"] == "U" and c["role"] == "C"
        same_itr = u["id_type_radius_sha256"] == c["id_type_radius_sha256"]
        same_steps = [r[0] for r in u["frame_counts"]["rows"]] == [r[0] for r in c["frame_counts"]["rows"]]
        print(f"\n  Pair {fam} (seed={seed}, kinds={u['kind']}/{c['kind']}, same_steps={same_steps}, same_itr={same_itr}):")

        nu = u["frame_counts"]["denominator_se"]
        nc = c["frame_counts"]["denominator_se"]
        ru = u["frame_counts"]["rows"]
        rc = c["frame_counts"]["rows"]
        n_fr = len(ru)

        for metric, col, lo_i, hi_i in (
            ("se_frac_in_clusters", 1, 3, 4),
            ("se_attached_any_frac", 2, 5, 6),
        ):
            mu = Fraction(sum(r[col] for r in ru), n_fr * nu)
            mc = Fraction(sum(r[col] for r in rc), n_fr * nc)
            delta = mc - mu
            pair_exact_deltas[metric].append(delta)

            per_fr = [Fraction(rb[col], nc) - Fraction(ra[col], nu) for ra, rb in zip(ru, rc)]
            per_mean = sum(per_fr, Fraction(0)) / n_fr
            per_var = sum((x - per_mean) ** 2 for x in per_fr) / (n_fr - 1)
            frame_sd_pp = 100.0 * math.sqrt(float(per_var))
            all_frame_sds.append(frame_sd_pp)

            plo = sum((Fraction(rb[lo_i], nc) - Fraction(ra[hi_i], nu) for ra, rb in zip(ru, rc)), Fraction(0)) / n_fr
            phi = sum((Fraction(rb[hi_i], nc) - Fraction(ra[lo_i], nu) for ra, rb in zip(ru, rc)), Fraction(0)) / n_fr

            u_pct = float(100 * mu)
            c_pct = float(100 * mc)
            d_pp = float(100 * delta)
            plo_pp = float(100 * plo)
            phi_pp = float(100 * phi)

            ro_m = ro_p["metrics"][metric]
            diffs = [
                abs(u_pct - ro_m["U_percent"]),
                abs(c_pct - ro_m["C_percent"]),
                abs(d_pp - ro_m["C_minus_U_percentage_points"]),
                abs(frame_sd_pp - ro_m["frame_sd_pp"]),
                abs(plo_pp - ro_m["precision_interval_pp"][0]),
                abs(phi_pp - ro_m["precision_interval_pp"][1]),
            ]
            max_float_diff_pairs = max(max_float_diff_pairs, max(diffs))
            frac_eq = str(delta) == ro_m["exact_fraction_delta"]
            if frac_eq:
                exact_frac_matches += 1
            print(
                f"    {metric}: U={u_pct:.12f}% C={c_pct:.12f}% C-U={d_pp:+.12f}%p "
                f"exact={delta} (eq={frac_eq}) frame_sd={frame_sd_pp:.12f}%p "
                f"prec=[{plo_pp:+.12f}, {phi_pp:+.12f}] max_diff={max(diffs):.3e}"
            )

    print(f"\n  SUMMARY_PAIRS: exact_frac_matches={exact_frac_matches}/6 "
          f"max_float_diff={max_float_diff_pairs:.3e} "
          f"frame_sd_range=[{min(all_frame_sds):.6f}, {max(all_frame_sds):.6f}]%p")

    # ------------------------------------------------------------------
    # [V3] Independent n = 3 aggregate & category logic
    # ------------------------------------------------------------------
    print("\n[V3] INDEPENDENT n = 3 AGGREGATE & CATEGORY LOGIC")
    t_closed_n3 = math.sqrt(722.0 / 39.0)
    t_scipy_n3 = float(stats.t.ppf(0.975, df=2))
    print(f"  t_reg={T_REG_N3}  t_closed=sqrt(722/39)={t_closed_n3:.16f}  t_scipy={t_scipy_n3:.16f}")
    ro_agg = readout["aggregate"]
    max_diff_agg_reg = 0.0
    for metric in ("se_frac_in_clusters", "se_attached_any_frac"):
        vals_pp = [d * 100 for d in pair_exact_deltas[metric]]
        mean_fr = sum(vals_pp, Fraction(0)) / 3
        var_fr = sum((v - mean_fr) ** 2 for v in vals_pp) / 2
        mean_f = float(mean_fr)
        sd_f = math.sqrt(float(var_fr))
        half_reg = T_REG_N3 * sd_f / math.sqrt(3.0)
        half_closed = t_closed_n3 * sd_f / math.sqrt(3.0)
        ci_reg = (mean_f - half_reg, mean_f + half_reg)
        ci_closed = (mean_f - half_closed, mean_f + half_closed)
        cat_reg = indep_category(metric, ci_reg[0], ci_reg[1])
        cat_closed = indep_category(metric, ci_closed[0], ci_closed[1])

        ro_m = ro_agg["metrics"][metric]
        d_mean = abs(mean_f - ro_m["seed_mean_pp"])
        d_sd = abs(sd_f - ro_m["seed_sd_pp"])
        d_ci_reg = max(abs(ci_reg[0] - ro_m["ci95_pp"][0]), abs(ci_reg[1] - ro_m["ci95_pp"][1]))
        d_ci_closed_vs_ro_exact = max(
            abs(ci_closed[0] - ro_m["ci95_exact_t_pp"][0]),
            abs(ci_closed[1] - ro_m["ci95_exact_t_pp"][1]),
        )
        d_reg_vs_closed = max(abs(ci_reg[0] - ci_closed[0]), abs(ci_reg[1] - ci_closed[1]))
        eq_6dec = (
            f"{ci_reg[0]:.6f}" == f"{ci_closed[0]:.6f}"
            and f"{ci_reg[1]:.6f}" == f"{ci_closed[1]:.6f}"
        )
        max_diff_agg_reg = max(max_diff_agg_reg, d_mean, d_sd, d_ci_reg)

        if metric == "se_frac_in_clusters":
            dist_thresh_hi = abs(ci_reg[1] - (-THRESH_PP))
            dist_thresh_lo = abs(ci_reg[0] - (-THRESH_PP))
            dist_zero = abs(ci_reg[1] - 0.0)
        else:
            dist_thresh_hi = abs(ci_reg[1] - THRESH_PP)
            dist_thresh_lo = abs(ci_reg[0] - THRESH_PP)
            dist_zero = abs(ci_reg[0] - 0.0)

        print(f"  {metric}:")
        print(f"    mean={mean_f:+.15f} (diff={d_mean:.3e})  sd={sd_f:.15f} (diff={d_sd:.3e})")
        print(f"    ci95_reg   =[{ci_reg[0]:+.15f}, {ci_reg[1]:+.15f}] (diff={d_ci_reg:.3e})")
        print(f"    ci95_closed=[{ci_closed[0]:+.15f}, {ci_closed[1]:+.15f}] (vs_ro_exact={d_ci_closed_vs_ro_exact:.3e}, vs_reg={d_reg_vs_closed:.3e}, eq_6dec={eq_6dec})")
        print(f"    cat_reg={cat_reg} cat_closed={cat_closed} ro_cat={ro_m['category']} ro_b1e9={ro_m['boundary_within_1e9']}")
        print(f"    margins: dist_lo_to_thresh={dist_thresh_lo:.6f}%p dist_hi_to_thresh={dist_thresh_hi:.6f}%p dist_to_0={dist_zero:.6f}%p")

    both_ok = (
        indep_category("se_frac_in_clusters", *ro_agg["metrics"]["se_frac_in_clusters"]["ci95_pp"]) == "practical"
        and indep_category("se_attached_any_frac", *ro_agg["metrics"]["se_attached_any_frac"]["ci95_pp"]) == "practical"
    )
    print(f"  SUMMARY_AGG: max_diff_reg={max_diff_agg_reg:.3e} both_practical_directions={both_ok} (ro={ro_agg['both_practical_directions']})")

    # ------------------------------------------------------------------
    # [V4] Independent auxiliary n = 4 (dev seed 32452843 + 3 seeds)
    # ------------------------------------------------------------------
    print("\n[V4] INDEPENDENT AUXILIARY n = 4 (df = 3, t = 3.18245)")
    dev = json.loads(DEV_JSON.read_text(encoding="utf-8"))
    t_scipy_n4 = float(stats.t.ppf(0.975, df=3))
    print(f"  dev_seed={dev['generator_seed']} bins={dev['bins']} t_reg={T_REG_N4} t_scipy={t_scipy_n4:.16f}")
    for metric in ("se_frac_in_clusters", "se_attached_any_frac"):
        dev_fr = Fraction(dev["metrics"][metric]["exact_fraction_delta"])
        vals4 = [dev_fr * 100] + [d * 100 for d in pair_exact_deltas[metric]]
        mean4 = sum(vals4, Fraction(0)) / 4
        var4 = sum((v - mean4) ** 2 for v in vals4) / 3
        sd4 = math.sqrt(float(var4))
        half4_reg = T_REG_N4 * sd4 / math.sqrt(4.0)
        half4_exact = t_scipy_n4 * sd4 / math.sqrt(4.0)
        ci4_reg = (float(mean4) - half4_reg, float(mean4) + half4_reg)
        ci4_exact = (float(mean4) - half4_exact, float(mean4) + half4_exact)
        print(f"  {metric}:")
        print(f"    seeds_pp={[round(float(v), 6) for v in vals4]}")
        print(f"    mean={float(mean4):+.12f} ({float(mean4):+.3f})  sd={sd4:.12f}")
        print(f"    ci95_reg  =[{ci4_reg[0]:+.12f}, {ci4_reg[1]:+.12f}] (round3=[{ci4_reg[0]:+.3f}, {ci4_reg[1]:+.3f}])")
        print(f"    ci95_exact=[{ci4_exact[0]:+.12f}, {ci4_exact[1]:+.12f}] (max_diff_vs_reg={max(abs(ci4_reg[0]-ci4_exact[0]), abs(ci4_reg[1]-ci4_exact[1])):.3e})")
        print(f"    category={indep_category(metric, ci4_reg[0], ci4_reg[1])}")

    # ------------------------------------------------------------------
    # [V5] Resumed arms & B2S3C provenance
    # ------------------------------------------------------------------
    print("\n[V5] RESUMED ARMS & B2S3C PROVENANCE")
    for arm in ("B2S3U", "B2S4U", "B2S4C"):
        aj = arm_data[arm]
        rs = aj["resume"]
        cl = aj["completion_log"]
        ckpt = rs["checkpoint_step"]
        orig_n = rs["frames_from_original"]
        res_n = rs["frames_from_resume"]
        eval_resumed = sum(1 for k in range(WINDOW_START, WINDOW_END + 1) if k > orig_n)
        t0_orig = 34 <= orig_n
        ret_sha = sha256_file(RESUME_RET_DIR / arm / "return.json")
        ptr_eq = ret_sha == receipt["arms"][arm]["pointer_sha256"]
        print(
            f"  {arm}: ckpt={ckpt} ({rs['checkpoint_file']}) orig={orig_n} res={res_n} "
            f"eval_resumed={eval_resumed} t0_in_orig={t0_orig} "
            f"cl_rule={cl['rule']} cl_status={cl['status']} cut_last={cl['original_cut_last_step']} "
            f"cut_rows={cl['original_cut_rows']} partial={cl['original_partial_last_line_chars']} "
            f"r_rows={cl['resume_rows']} r_steps={cl['resume_loop_steps']} r_procs={cl['resume_loop_procs']} "
            f"atoms={cl['atoms']} ptr_eq_repo_return={ptr_eq}"
        )

    b2s3c_aj = arm_data["B2S3C"]
    b2s3c_supp = json.loads(B2S3C_SUPP.read_text(encoding="utf-8"))
    b2s3c_emb = embedded["arms"]["B2S3C"]["record"]
    print(f"  B2S3C: w9_in_arm_json={'w9' in json.dumps(b2s3c_aj)} "
          f"receipt_profile_label={receipt['profile_label']} "
          f"emb_w9={b2s3c_emb['w9']} emb_post_runtime_matches={b2s3c_emb['post_runtime_matches']} "
          f"emb_disposition={b2s3c_emb['disposition']} "
          f"supp_canon_eq_emb={canon_json(b2s3c_supp) == canon_json(b2s3c_emb)} "
          f"[INDEPENDENCE_LIMITATION: B2S3C_sanitized came from agy supp ZIP]")

    # ------------------------------------------------------------------
    # [V6] Independent counterfactual check of count-rule & b2s3c flags
    # ------------------------------------------------------------------
    print("\n[V6] COUNTERFACTUAL ELIGIBILITY CHECK (registered3 & b2s3c=ga)")
    for scenario, count_rule, b2s3c_rule in (
        ("actual(observer,na)", "observer", "na"),
        ("counterfactual(registered3,na)", "registered3", "na"),
        ("counterfactual(observer,ga)", "observer", "ga"),
    ):
        arm_elig = {}
        for arm in ARMS:
            aj = arm_data[arm]
            rec = embedded["arms"][arm]["record"]
            status = aj["status"]
            if status != "OK":
                arm_elig[arm] = (status, False, "arm_" + status.lower())
            elif rec["w9"] == "RECOVERY_ONLY" and b2s3c_rule == "ga":
                arm_elig[arm] = (status, False, "w9_recovery_only_rule_ga")
            elif count_rule == "registered3" and not aj["counts"]["equal_registered"]:
                arm_elig[arm] = (status, False, "count_rule")
            else:
                arm_elig[arm] = (status, True, "yes")
        valid_pairs = sum(1 for fam, _ in PAIRS if arm_elig[fam + "U"][1] and arm_elig[fam + "C"][1])
        excluded = {a: v for a, v in arm_elig.items() if not v[1]}
        agg_status = "THREE_SEED_PAIRS" if valid_pairs == 3 else "NEED_THREE_VALID_SEEDS"
        print(f"  {scenario}: valid_pairs={valid_pairs} agg={agg_status} excluded={excluded}")

    # ------------------------------------------------------------------
    # [V7] Pre-result decision timeline (git commits vs receipt unix)
    # ------------------------------------------------------------------
    print("\n[V7] PRE-RESULT TIMELINE")
    commits = [
        ("49a86671b", "B2S3C=(na)"),
        ("77814b2fa", "amendment_ratified"),
        ("1960d687a", "agy_MXB2-READ-1208_GO"),
        ("ec759fc3d", "job_400600_start_record"),
        ("360b5ea3c", "MXB2-READ-1208_intake"),
        ("c17f4bf30", "job_400600_result_intake"),
    ]
    for sha, label in commits:
        r = subprocess.run(
            ["git", "-C", str(REPO), "show", "--no-patch", "--format=%aI|%cI", sha],
            capture_output=True, text=True, encoding="utf-8", check=True,
        )
        ad, cd = r.stdout.strip().split("|")
        print(f"  commit {sha} ({label}): author={ad} committer={cd}")
    arm_finish_min = min(arm_data[a]["finished_unix"] for a in ARMS)
    arm_finish_max = max(arm_data[a]["finished_unix"] for a in ARMS)
    print(f"  receipt started_unix ={utc_iso(receipt['started_unix'])} ({receipt['started_unix']:.6f})")
    print(f"  arms finished range  =[{utc_iso(arm_finish_min)} .. {utc_iso(arm_finish_max)}]")
    print(f"  receipt finished_unix={utc_iso(receipt['finished_unix'])} ({receipt['finished_unix']:.6f})")

    # ------------------------------------------------------------------
    # [V8] Co-intervention check: PRECAL_R1_B2_C / U 10-pair F0 & CED
    # ------------------------------------------------------------------
    print("\n[V8] CO-INTERVENTION PHYSICS (PRECAL_R1_B2 C / U)")
    sys.path.insert(0, str(REPO / "scripts"))
    import mixer_precal_prepare as mpp  # noqa: E402

    pu_list = mpp.prepare_case("PRECAL_R1_B2_U")["meta"]["pairs"]
    pc_list = mpp.prepare_case("PRECAL_R1_B2_C")["meta"]["pairs"]
    for pu, pc in zip(pu_list, pc_list):
        name = pu["pair"]
        f0_u, f0_c = pu["F0_N"], pc["F0_N"]
        ced_u, ced_c = pu["CED"], pc["CED"]
        if f0_u:
            print(f"  {name:10s}: F0_ratio={f0_c / f0_u:10.6f}  CED_ratio={ced_c / ced_u:10.6f}")
        else:
            print(f"  {name:10s}: F0_ratio=N/A         CED_ratio=0.0")

    print("\nALL_CHECKS_DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
