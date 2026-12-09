#!/usr/bin/env python3
"""Clean-room independent verification & cross-check script for MXB2-MIX-1209.

Does NOT import recompute_check.py, mixer_b2_mixing.py, or mixer_precal_observe.py.
Independently checks:
  1. out/SHA256SUMS 9/9 + exact file set + public-repo hygiene across all 13 files
  2. receipt.json rules/pins + tool/readout_tool/9-observer sha256 vs repo/400600/E0 pilot
  3. True E0 SR comparison against mixer_e0_pilot_20261116_return/receipt.json observation.mixing_grids
  4. Full 6-arm binding against 12-09 readout job 400600 (manifest, 101 frames, controls, counts, archives, pointers)
  5. Clean-room recomputation of all 6 arms x 3 grids x 100 frames (1,800 frames):
     M = (S0 - s2)/(S0 - SR), arm M_mean/M_sd(ddof=1), S0/SR, raw QC(am_mean, se_mean, min_by_type),
     pair C - U, frame_mean_of_differences, frame_diff_sd(ddof=1), seed_mean/seed_sd(ddof=1), README rounding
  6. Direct counterexample for MXB2-MIX-P2-01 (vacuous E0 SR check in recompute_check.py L45-50)

No remote servers, no new DEM runs, no timings, no host paths.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import re
import subprocess

REPO = Path(__file__).resolve().parents[3]
DIR = REPO / "docs/data/mixer_b2_mixing_402170_20261209"
OUT = DIR / "out"
RO400 = REPO / "docs/data/mixer_b2_readout_400600_20261209/out"
E0_PILOT_P = REPO / "docs/data/mixer_e0_pilot_20261116_return/receipt.json"
MIX_BLK = REPO / "docs/reviews/mixer_b2_multiseed_20261202/mixing_block"
RO_BLK = REPO / "docs/reviews/mixer_b2_multiseed_20261202/readout_block"

GRIDS = ("16x16x4", "12x12x3", "8x8x2")
ARMS = ("B2S2U", "B2S2C", "B2S3U", "B2S3C", "B2S4U", "B2S4C")
PAIRS = (
    ("B2S2", "B2S2U", "B2S2C", 15485863),
    ("B2S3", "B2S3U", "B2S3C", 86028121),
    ("B2S4", "B2S4U", "B2S4C", 104395301),
)


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def section(title: str) -> None:
    print(f"\n=== {title} ===")


def main() -> int:
    print("MXB2-MIX-1209 CLEAN-ROOM INDEPENDENT VERIFICATION")

    # 1. SHA256SUMS 9/9 & Hygiene across all 13 files
    section("1. SHA256SUMS (9/9) & PUBLIC-REPO HYGIENE (13 FILES)")
    sums_lines = [l for l in (OUT / "SHA256SUMS").read_text(encoding="ascii").splitlines() if l.strip()]
    listed: set[str] = set()
    for ln in sums_lines:
        want, rel = ln.split("  ", 1)
        listed.add(rel)
        got = sha256_file(OUT / rel)
        assert got == want, f"SHA mismatch on {rel}"
    actual = {p.relative_to(OUT).as_posix() for p in OUT.rglob("*") if p.is_file() and p.name != "SHA256SUMS"}
    assert len(sums_lines) == 9 and actual == listed
    print(f"SHA256SUMS ok=9/9 exact_file_set={actual == listed}")

    priv_pat = re.compile(
        r"(?:[A-Za-z]:" + r"\\" + r"|/(?:ho" + r"me|mn" + r"t/[a-z]|scra" + r"tch|wo" + r"rk)/|192\.168\.|10\.\d+\.\d+\.|[A-Za-z0-9._%+-]+\x40[A-Za-z0-9.-]+\.[A-Za-z]{2,})",
        re.IGNORECASE,
    )
    n_hyg = 0
    for p in sorted(DIR.rglob("*")):
        if not p.is_file():
            continue
        n_hyg += 1
        raw = p.read_bytes()
        assert raw.count(b"\r") == 0, f"CR in {p.name}"
        assert not raw.startswith(b"\xef\xbb\xbf"), f"BOM in {p.name}"
        txt = raw.decode("utf-8")
        assert len(re.findall(r"`[0-9a-fA-F]{64}`", txt)) == 0, f"bt64 in {p.name}"
        assert len(priv_pat.findall(txt)) == 0, f"priv hit in {p.name}"
    print(f"HYGIENE scanned={n_hyg} CR=0 BOM=0 bt64=0 priv=0")

    # 2. Receipt pins, observer 9/9, E0 true SR, 400600 6/6 cross-binding
    section("2. PINS, E0 TRUE SR, & 400600 READOUT CROSS-BINDING")
    rec = json.loads((OUT / "receipt.json").read_text(encoding="utf-8"))
    e0 = json.loads((OUT / "e0.json").read_text(encoding="utf-8"))
    mix = json.loads((OUT / "mixing.json").read_text(encoding="utf-8"))
    ro_rec = json.loads((RO400 / "receipt.json").read_text(encoding="utf-8"))
    e0_pilot = json.loads(E0_PILOT_P.read_text(encoding="utf-8"))

    assert rec["slurm_job_id"] == "402170" and rec["attempt"] == 2
    assert rec["rules_source"] == "decided-2026-12-09" and rec["decided_match"] is True
    assert rec["rules"] == rec["decided_rules"] == {
        "b2s3c": "na", "count_rule": "observer", "e0_seed": "exempt", "resumed_log": "rlc1", "seed_summary": "paired"
    }
    tool_ok = rec["tool_sha256"] == sha256_file(MIX_BLK / "mixer_b2_mixing.py")
    ro_tool_ok = rec["readout_tool_sha256"] == sha256_file(RO_BLK / "mixer_b2_readout.py") == ro_rec["tool_sha256"]
    blk_md5 = hashlib.md5((MIX_BLK / "block.txt").read_bytes()).hexdigest()
    obs_vs_400 = rec["observer_sha256"] == ro_rec["observer_sha256"]
    obs_vs_e0 = rec["observer_sha256"] == e0_pilot["observer_modules_sha256"]
    b_pin = e0_pilot["source"]["approved_B_pin"]
    r_b = subprocess.run(["git", "-C", str(REPO), "show", f"{b_pin}:scripts/make_mixer_resume.py"], capture_output=True)
    b_pin_ok = (r_b.returncode == 0) and (hashlib.sha256(r_b.stdout).hexdigest() == rec["observer_sha256"]["make_mixer_resume"])
    wall_s = float(rec["finished_unix"]) - float(rec["started_unix"])
    print(
        f"PINS tool={tool_ok} ro_tool={ro_tool_ok} block_md5_ok={blk_md5 == '02f1fc87421f95ad13d1295353d5c535'} "
        f"obs_400={obs_vs_400} obs_e0={obs_vs_e0} b_pin_resume={b_pin_ok} wall_s={wall_s:.2f}"
    )
    assert tool_ok and ro_tool_ok and blk_md5 == "02f1fc87421f95ad13d1295353d5c535" and obs_vs_400 and obs_vs_e0 and b_pin_ok

    # True E0 SR vs mixer_e0_pilot_20261116_return/receipt.json observation.mixing_grids
    pilot_sr = {"x".join(str(x) for x in it["grid"]): float(it["raw_variance"]) for it in e0_pilot["observation"]["mixing_grids"]}
    max_sr_diff = 0.0
    for g in GRIDS:
        d = abs(float(e0["sr"][g]) - pilot_sr[g])
        max_sr_diff = max(max_sr_diff, d)
        print(f"E0_TRUE_SR {g:7s} e0={float(e0['sr'][g]):.15f} pilot={pilot_sr[g]:.15f} diff={d:.3e}")
        assert d <= 1e-12

    # 400600 6/6 cross-binding
    arm_data: dict[str, dict] = {}
    for arm in ARMS:
        aj = json.loads((OUT / "arms" / f"{arm}.json").read_text(encoding="utf-8"))
        ar = json.loads((RO400 / "arms" / f"{arm}.json").read_text(encoding="utf-8"))
        arm_data[arm] = aj
        assert aj["status"] == "OK"
        assert aj["frames"]["manifest_sha256"] == ar["frames"]["manifest_sha256"]
        assert aj["frames"]["used_sha256"] == ar["frames"]["used_sha256"]
        assert aj["controls"] == ar["controls"]
        assert aj["counts"]["observed"] == ar["counts"]["observed"]
        assert aj["archives"] == ar["archives"]
        assert rec["arms"][arm]["pointer_sha256"] == ro_rec["arms"][arm]["pointer_sha256"]
        assert all(aj["readout_1209"][k] is True for k in ("manifest", "used_frames", "controls", "counts", "id_type_radius", "contact_means"))
    print("READOUT_400600_BINDING arms=6/6 exact_101_frames=True")

    # 3. Clean-room recomputation of all 1,800 frames, QC, pairs, and seed summaries
    section("3. CLEAN-ROOM RECOMPUTATION (6 ARMS x 3 GRIDS x 100 FRAMES = 1800 FRAMES)")
    max_fr_m = 0.0
    max_mean = 0.0
    max_sd = 0.0
    max_s0sr = 0.0
    max_qc_am = 0.0
    max_qc_se = 0.0
    max_qc_min = 0.0
    m_gt1_total = 0
    min_vol_global = math.inf
    m_series: dict[tuple[str, str], list[float]] = {}
    arm_stats: dict[tuple[str, str], tuple[float, float, float]] = {}

    for arm in ARMS:
        aj = arm_data[arm]
        used_steps = [int(x[0]) for x in aj["frames"]["used_sha256"]]
        assert len(used_steps) == 101 and used_steps[0] not in used_steps[1:]
        eval_steps = used_steps[1:]
        mj_arm = mix["arms"][arm]
        for gi in aj["mixing"]["grids"]:
            gkey = gi["grid"]
            s0 = float(gi["S0"])
            sr = float(gi["SR"])
            assert s0 == float(gi["t0_stats"]["s2"]) and sr == float(gi["reference_t0_stats"]["s2"]) == pilot_sr[gkey]
            frames = gi["frames"]
            assert len(frames) == 100 and [int(f["step"]) for f in frames] == eval_steps

            m_vals = []
            am_vols = []
            se_vols = []
            min_bt = {"1": math.inf, "2": math.inf, "3": math.inf}
            for fr in frames:
                mc = (s0 - float(fr["s2"])) / (s0 - sr)
                max_fr_m = max(max_fr_m, abs(mc - float(fr["M"])))
                m_vals.append(mc)
                if mc > 1.0:
                    m_gt1_total += 1
                am_vols.append(float(fr["am_vol_kept"]))
                se_vols.append(float(fr["se_vol_kept"]))
                for t in ("1", "2", "3"):
                    min_bt[t] = min(min_bt[t], float(fr["vol_kept_by_type"][t]))

            m_series[(arm, gkey)] = m_vals
            mean_m = math.fsum(m_vals) / 100.0
            sd_m = math.sqrt(math.fsum((v - mean_m) ** 2 for v in m_vals) / 99.0)
            s0_sr = s0 / sr
            am_mean = math.fsum(am_vols) / 100.0
            se_mean = math.fsum(se_vols) / 100.0
            min_vol_global = min(min_vol_global, min(min_bt.values()))
            qc_ok = (am_mean >= 0.9) and (se_mean >= 0.9) and all(min_bt[t] >= 0.8 for t in ("1", "2", "3"))
            assert qc_ok and gi["qc"]["pass"] is True and mj_arm["grids"][gkey]["qc_pass"] is True

            max_qc_am = max(max_qc_am, abs(am_mean - float(gi["qc"]["am_mean"])))
            max_qc_se = max(max_qc_se, abs(se_mean - float(gi["qc"]["se_mean"])))
            for t in ("1", "2", "3"):
                max_qc_min = max(max_qc_min, abs(min_bt[t] - float(gi["qc"]["min_by_type"][t])))

            for rm, rsd, rs0sr in (
                (gi["M_mean"], gi["M_sd"], gi["S0_over_SR"]),
                (mj_arm["grids"][gkey]["M_mean"], mj_arm["grids"][gkey]["M_sd"], mj_arm["grids"][gkey]["S0_over_SR"]),
            ):
                max_mean = max(max_mean, abs(mean_m - float(rm)))
                max_sd = max(max_sd, abs(sd_m - float(rsd)))
                max_s0sr = max(max_s0sr, abs(s0_sr - float(rs0sr)))
            arm_stats[(arm, gkey)] = (mean_m, sd_m, s0_sr)

    print(
        f"ARM_RECOMP frames=1800 max_frame_M={max_fr_m:.3e} max_mean={max_mean:.3e} "
        f"max_sd={max_sd:.3e} max_S0_over_SR={max_s0sr:.3e}"
    )
    print(
        f"QC_RECOMP pass=18/18 min_vol_global={min_vol_global:.6f} "
        f"max_am={max_qc_am:.3e} max_se={max_qc_se:.3e} max_min_type={max_qc_min:.3e} frames_M_gt_1={m_gt1_total}"
    )
    assert max(max_fr_m, max_mean, max_sd, max_s0sr, max_qc_am, max_qc_se, max_qc_min) <= 1e-14

    max_cu = 0.0
    max_fmd = 0.0
    max_fdsd = 0.0
    max_smean = 0.0
    max_ssd = 0.0
    for gkey in GRIDS:
        cus = []
        for pname, au, ac, _ in PAIRS:
            cu = arm_stats[(ac, gkey)][0] - arm_stats[(au, gkey)][0]
            fdiffs = [mc - mu for mc, mu in zip(m_series[(ac, gkey)], m_series[(au, gkey)])]
            fmd = math.fsum(fdiffs) / 100.0
            fdsd = math.sqrt(math.fsum((d - fmd) ** 2 for d in fdiffs) / 99.0)
            rep = mix["pairs"][pname]["grids"][gkey]
            max_cu = max(max_cu, abs(cu - float(rep["C_minus_U"])))
            max_fmd = max(max_fmd, abs(fmd - float(rep["frame_mean_of_differences"])))
            max_fdsd = max(max_fdsd, abs(fdsd - float(rep["frame_diff_sd"])))
            cus.append(cu)
        smean = math.fsum(cus) / 3.0
        ssd = math.sqrt(math.fsum((v - smean) ** 2 for v in cus) / 2.0)
        rep_s = mix["seed_summary"]["metrics"][gkey]
        max_smean = max(max_smean, abs(smean - float(rep_s["seed_mean"])))
        max_ssd = max(max_ssd, abs(ssd - float(rep_s["seed_sd"])))
        print(f"GRID {gkey:7s} C-U={[round(x, 6) for x in cus]} seed_mean={smean:+.6f} seed_sd={ssd:.6f}")

    print(
        f"SEED_RECOMP max_cu={max_cu:.3e} max_fmd={max_fmd:.3e} max_fdsd={max_fdsd:.3e} "
        f"max_smean={max_smean:.3e} max_ssd={max_ssd:.3e}"
    )
    assert max(max_cu, max_fmd, max_fdsd, max_smean, max_ssd) <= 1e-14

    # 4. README.md rounding & wording checks + P2-01 vacuous E0 check counterexample
    section("4. README ROUNDING, WORDING RULES, & P2-01 COUNTEREXAMPLE")
    readme = (DIR / "README.md").read_text(encoding="utf-8")
    n_tok = 0
    for gkey in GRIDS:
        for pname, au, ac, _ in PAIRS:
            um, usd, us0sr = arm_stats[(au, gkey)]
            cm, csd, cs0sr = arm_stats[(ac, gkey)]
            cu = cm - um
            for tok in (f"{um:.4f}", f"{usd:.4f}", f"{us0sr:.2f}", f"{cm:.4f}", f"{csd:.4f}", f"{cs0sr:.2f}", f"{abs(cu):.4f}", f"{abs(cu):.6f}"):
                assert tok in readme, f"Missing {tok} for {gkey} {pname}"
                n_tok += 1
        sm = float(mix["seed_summary"]["metrics"][gkey]["seed_mean"])
        sd = float(mix["seed_summary"]["metrics"][gkey]["seed_sd"])
        for tok in (f"{abs(sm):.6f}", f"{sd:.6f}", f"{abs(sm):.4f}", f"{sd:.4f}"):
            assert tok in readme, f"Missing seed token {tok} for {gkey}"
            n_tok += 1
    for req_phrase in (
        "E0 기준은 같은 시드 E0 가 아니다",
        "코팅 효과",
        "상쇄된다고 쓰지 않는다",
        "격자 간 M 절대값 비교",
        "402169",
    ):
        assert req_phrase in readme, f"Missing phrase: {req_phrase}"
    print(f"README_CHECK numeric_tokens_matched={n_tok} wording_guards_ok=True")

    # P2-01: recompute_check.py L45 checks non-existent top-level 'reference_variances'
    rc_src = (DIR / "recompute_check.py").read_text(encoding="utf-8")
    uses_wrong_key = 'e0_ref_receipt["reference_variances"]' in rc_src
    has_wrong_key = "reference_variances" in e0_pilot
    print(f"P2_01_VACUOUS_E0_SR_CHECK recompute_uses_reference_variances={uses_wrong_key} pilot_receipt_has_key={has_wrong_key}")
    assert uses_wrong_key and (not has_wrong_key)

    print("\nALL_CHECKS_PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
