#!/usr/bin/env python3
"""Wave 1G Stage 1: attach each new arm's RUN_TAU2_16 output to its raw receipt.

Same steps as the frozen attach_g0_tau2_from_w1f_aggregate (G0 only):
  rec = raw receipt; t2 = RUN_TAU2_16 output;
  t2["origin_parity"] = evaluate_origin_cpu_gpu_parity(t2["offsets"][0], rec["voxel_load"]);
  rec["tau2_geom16"] = t2.
Raw receipts are only read. Usage: assemble_w1g_stage1.py <code_scripts_dir> <out_wave1g_dir> <post_dir>
"""
import json
import sys
from pathlib import Path

ARMS = (
    "w1g_m3_mu25_v0025_12c_s101",
    "w1g_m3_mu25_v0025_10c_s202",
    "w1g_m3_mu25_v0025_12c_s202",
)


def assemble(w1g, out_dir: Path, post_dir: Path) -> int:
    bad = 0
    for arm in ARMS:
        rec_p = out_dir / f"{arm}.json"
        t16_p = post_dir / f"t16_{arm}.json"
        try:
            rec = json.loads(rec_p.read_text(encoding="utf-8"))
            t2 = json.loads(t16_p.read_text(encoding="utf-8"))
        except Exception as exc:  # missing or unreadable input
            print(f"ASSEMBLE_FAIL {arm} read_error:{type(exc).__name__}")
            bad += 1
            continue
        why = []
        if not isinstance(rec, dict) or rec.get("name") != arm:
            why.append("receipt_name_mismatch")
        if not isinstance(t2, dict) or t2.get("rc") != 0 or t2.get("arm") != arm:
            why.append("t16_rc_or_arm_mismatch")
        if isinstance(t2, dict) and t2.get("state") != "load":
            why.append("t16_state_not_load")
        if isinstance(t2, dict) and t2.get("r_gb") != 0.0:
            why.append("t16_r_gb_not_zero")
        if isinstance(t2, dict) and "c1r_roll" not in t2:
            why.append("t16_missing_c1r_roll")
        offs = t2.get("offsets") if isinstance(t2, dict) else None
        if not (isinstance(offs, list) and len(offs) == 16):
            why.append("t16_offsets_not_16")
        if isinstance(rec, dict) and "tau2_geom16" in rec:
            why.append("receipt_already_has_tau2_geom16")
        if why:
            print(f"ASSEMBLE_FAIL {arm} " + ",".join(why))
            bad += 1
            continue
        t2["origin_parity"] = w1g.evaluate_origin_cpu_gpu_parity(offs[0], rec.get("voxel_load"))
        rec["tau2_geom16"] = t2
        w1g.write_json_atomic(post_dir / f"eval_in_{arm}.json", rec)
        print(f"ASSEMBLE_OK {arm} origin_parity={t2['origin_parity'].get('status')}")
    return 2 if bad else 0


def main() -> int:
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
    import suyoung_3d_wave1g as w1g  # frozen registered tool
    return assemble(w1g, Path(sys.argv[2]), Path(sys.argv[3]))


if __name__ == "__main__":
    sys.exit(main())
