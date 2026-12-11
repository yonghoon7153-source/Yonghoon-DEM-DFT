"""Static closure checks for W1G-03 through W1G-07. Run with repository root as argv[1]."""
from pathlib import Path
from decimal import Decimal
import hashlib
import json
import sys

root = Path(sys.argv[1]) if len(sys.argv) == 2 else Path.cwd()
draft = root / "docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md"
data = root / "docs/data/suyoung_3d_wave1f_20261211"
prior = root / "docs/reviews/codex_w1g_prereg_evidence_20261211"
lines = draft.read_text(encoding="utf-8").splitlines()


def load(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_in_section(start, end, tokens):
    section = "\n".join(lines[start - 1:end])
    assert all(s in section for s in tokens), (start, end, tokens)


g0 = "w1f_m3_mu25_v0025_10c_s101"
pack = "60db4631a7c5ad7dd25ceee275b4b3ae7f901d59349014d1583edbccf68bb23c"
agg = data / "tau2_geom16_all8.json"
g0file = data / "return_402802/out" / (g0 + ".json")
receipt = load(g0file)
aggregate = load(agg)
rows = aggregate["results"]
joined = [row for row in rows if row["arm"] == receipt["name"] == g0
          and receipt["cells_per_d_se"] == 10 and receipt["seed"] == 101
          and receipt["platen_mach"] == 0.0025 and receipt["pack_sha256"] == pack]
assert len(joined) == 1 and joined[0]["tau2_geom16"]["tau2_geom16"] == 5.588107571809236
owners = [row["arm"] for row in rows if row["tau2_geom16"].get("c1r_roll")]
assert owners == ["w1f_m3_mu25_v0025_8c_s101"]
declared = load(data / "npz_external_manifest.json")["files"][g0 + ".npz"]
assert declared["bytes"] == 520283381 and declared["sha256"] == receipt["state_npz_sha256"]
require_in_section(51, 59, [sha(agg), sha(g0file), declared["sha256"], "cells_per_d_se",
    "platen_mach", "pack_sha256", "g0_c1r_and_floor_evidence.json", "8c", "W1ES0-P201", "rc = 2"])
require_in_section(139, 149, ["EXACT_FULL_F64", "WITHIN_TOL_FULL_F64", "EXACT_RECEIPT_4DP_5DP",
    "phi_se_raw", "sigma_rel_raw", "1e-6"])
tau_a, tau_b, phi_a, phi_b = map(Decimal, load(prior / "precision.json")["raw_inputs"])
assert round(tau_a, 4) == round(tau_b, 4) and round(phi_a, 5) == round(phi_b, 5)
assert abs(phi_b - phi_a) > Decimal("1e-6") and abs(tau_b - tau_a) / max(tau_a, tau_b) > Decimal("1e-6")
require_in_section(189, 193, ["[z_floor_box, z_after_load_box]", "16", "pvol_se_box", "pvol_am_box",
    "T(10, 10)", "T(12, 10)", "T(12, 12)", "T(10, 12)", "tau2_geom16 is None", "null"])
budget = Decimal(load(prior / "producer_budget.json")["field_allocation_lower_bytes"])
units = [f"{budget / 10**9:.3f}", f"{budget / 2**30:.3f}", f"{budget / (24*2**30) * 100:.2f}"]
require_in_section(90, 90, [f"{budget:,}", *units])
require_in_section(110, 111, ["CUDA_VISIBLE_DEVICES", "--id=", "uuid,memory.total,memory.free",
    "16,384 MiB", "10,240 MiB", "rc = 2", "REFUSED_INSUFFICIENT_VRAM"])
half_speed = load(data / "return_402802/out/w1f_m3_mu25_v00125_8c_s101.json")
unload = [r["voxel_unload"]["fv_iters"] for r in (receipt, half_speed)]
assert unload == [4285, 4443] and receipt["voxel_load"]["fv_iters"] == 1164
require_in_section(107, 109, ["600000", "5,000", "4,285", "4,443", "TECH_ERROR",
    "UNLOAD_FV_NONCONVERGED_REPORT_ONLY"])
require_in_section(201, 201, ["W1F-06", "SHA256SUMS.txt", "멤버명", "로그", "파일명"])
print(json.dumps({
    "W1G-03": {"aggregate_row_keys": sorted(joined[0]), "joined_key_metadata": "pinned receipt",
        "row_count": len(joined), "tau": joined[0]["tau2_geom16"]["tau2_geom16"],
        "archived_c1r_owners": owners, "external_npz_bytes_verified_this_review": False},
    "W1G-04": {"primary": "full float64", "secondary": "4dp/5dp",
        "rounded_equal_raw_outside_tolerance": True},
    "W1G-05": {"conditional_path_and_reverse_point": True, "nonpercolating_delta": None},
    "W1G-06": {"field_lower_bytes": int(budget), "GB_GiB_pct_24GiB": units,
        "admission_MiB_10c_12c": [10240, 16384], "gpu_launched": False},
    "W1G-07": {"archived_unload_iterations": unload, "max_load_steps_cap": 600000,
        "FV_maxiter": 5000, "unload_nonconvergence": "report_only", "archive_name_log_checksum_scope": True},
}, ensure_ascii=False, indent=2))
