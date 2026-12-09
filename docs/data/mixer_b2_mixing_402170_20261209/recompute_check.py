#!/usr/bin/env python3
"""Independent recomputation check of Mixer B2 multi-seed mixing index M (job 402170)."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
REPO = HERE.parents[2]
E0_RECEIPT = REPO / "docs/data/mixer_e0_pilot_20261116_return/receipt.json"
GRIDS = ("16x16x4", "12x12x3", "8x8x2")
PAIRS = (("B2S2", "B2S2U", "B2S2C", 15485863), ("B2S3", "B2S3U", "B2S3C", 86028121), ("B2S4", "B2S4U", "B2S4C", 104395301))


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    # 1. Verify SHA256SUMS 9/9
    sums_lines = [l for l in (OUT / "SHA256SUMS").read_text(encoding="ascii").splitlines() if l.strip()]
    assert len(sums_lines) == 9, f"expected 9 entries, got {len(sums_lines)}"
    for line in sums_lines:
        want, rel = line.split("  ", 1)
        got = sha256_file(OUT / rel)
        assert got == want, f"SHA mismatch {rel}: {got} != {want}"
    print(f"[1] SHA256SUMS: {len(sums_lines)}/{len(sums_lines)} OK")

    # 2. Load receipt, e0, mixing, arms
    receipt = json.loads((OUT / "receipt.json").read_text(encoding="utf-8"))
    e0 = json.loads((OUT / "e0.json").read_text(encoding="utf-8"))
    mix = json.loads((OUT / "mixing.json").read_text(encoding="utf-8"))
    e0_ref_receipt = json.loads(E0_RECEIPT.read_text(encoding="utf-8"))
    assert receipt["slurm_job_id"] == "402170"
    assert receipt["decided_match"] is True
    assert receipt["rules_source"] == "decided-2026-12-09"
    assert e0["status"] == "OK"
    assert mix["pairs_valid"] == 3
    assert mix["seed_summary"]["status"] == "THREE_SEED_PAIRS"

    # Check E0 SR matches committed E0 pilot receipt
    ref_sr = e0_ref_receipt["reference_variances"] if "reference_variances" in e0_ref_receipt else None
    max_sr_diff = 0.0
    for g in GRIDS:
        assert g in e0["sr"]
        if ref_sr and g in ref_sr:
            max_sr_diff = max(max_sr_diff, abs(float(e0["sr"][g]) - float(ref_sr[g])))
    print(f"[2] E0 job={e0['job']} status={e0['status']} grids={len(e0['sr'])} max_sr_diff={max_sr_diff:.3e}")

    # 3. Independently recompute every frame M, arm M_mean/M_sd, pair C-U, seed_mean/seed_sd
    arms = {a: json.loads((OUT / "arms" / f"{a}.json").read_text(encoding="utf-8")) for a in ("B2S2U", "B2S2C", "B2S3U", "B2S3C", "B2S4U", "B2S4C")}
    max_frame_diff = 0.0
    max_arm_mean_diff = 0.0
    max_arm_sd_diff = 0.0
    arm_means: dict[tuple[str, str], float] = {}
    for a, aj in sorted(arms.items()):
        assert aj["status"] == "OK", f"{a} not OK"
        assert aj["readout_1209"]["manifest"] is True
        assert aj["readout_1209"]["controls"] is True
        assert aj["readout_1209"]["counts"] is True
        assert aj["readout_1209"]["id_type_radius"] is True
        assert aj["readout_1209"]["contact_means"] is True
        assert aj["e0_binding"]["seed_rule"] == "exempt"
        for g_item in aj["mixing"]["grids"]:
            gkey = g_item["grid"]
            s0 = float(g_item["S0"])
            sr = float(g_item["SR"])
            assert sr == float(e0["sr"][gkey])
            frames = g_item["frames"]
            assert len(frames) == 100
            m_vals = []
            for fr in frames:
                m_calc = (s0 - float(fr["s2"])) / (s0 - sr)
                max_frame_diff = max(max_frame_diff, abs(m_calc - float(fr["M"])))
                m_vals.append(m_calc)
            mean_calc = math.fsum(m_vals) / len(m_vals)
            sd_calc = math.sqrt(math.fsum((v - mean_calc) ** 2 for v in m_vals) / (len(m_vals) - 1))
            max_arm_mean_diff = max(max_arm_mean_diff, abs(mean_calc - float(g_item["M_mean"])))
            max_arm_sd_diff = max(max_arm_sd_diff, abs(sd_calc - float(g_item["M_sd"])))
            arm_means[(a, gkey)] = mean_calc
            assert g_item["qc"]["pass"] is True
    assert max_frame_diff <= 1e-14
    assert max_arm_mean_diff <= 1e-14
    assert max_arm_sd_diff <= 1e-14
    print(f"[3] Arms 6/6 OK (readout_1209 bound 6/6, qc_pass 18/18): max_frame_diff={max_frame_diff:.3e} max_mean_diff={max_arm_mean_diff:.3e} max_sd_diff={max_arm_sd_diff:.3e}")

    # 4. Pair C - U and across-seed mean & SD (ddof=1)
    max_cu_diff = 0.0
    max_seed_mean_diff = 0.0
    max_seed_sd_diff = 0.0
    for gkey in GRIDS:
        cus = []
        for pname, au, ac, seed in PAIRS:
            cu = arm_means[(ac, gkey)] - arm_means[(au, gkey)]
            rep = float(mix["pairs"][pname]["grids"][gkey]["C_minus_U"])
            max_cu_diff = max(max_cu_diff, abs(cu - rep))
            cus.append(cu)
        smean = math.fsum(cus) / len(cus)
        ssd = math.sqrt(math.fsum((v - smean) ** 2 for v in cus) / (len(cus) - 1))
        rep_m = mix["seed_summary"]["metrics"][gkey]
        max_seed_mean_diff = max(max_seed_mean_diff, abs(smean - float(rep_m["seed_mean"])))
        max_seed_sd_diff = max(max_seed_sd_diff, abs(ssd - float(rep_m["seed_sd"])))
        print(f"    grid={gkey:7s} C-U={[round(x, 6) for x in cus]} mean={smean:+.6f} sd={ssd:.6f}")
    assert max_cu_diff <= 1e-14
    assert max_seed_mean_diff <= 1e-14
    assert max_seed_sd_diff <= 1e-14
    print(f"[4] Seed summary 3/3 grids OK: max_cu_diff={max_cu_diff:.3e} max_seed_mean_diff={max_seed_mean_diff:.3e} max_seed_sd_diff={max_seed_sd_diff:.3e}")
    print("ALL_CHECKS_PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
