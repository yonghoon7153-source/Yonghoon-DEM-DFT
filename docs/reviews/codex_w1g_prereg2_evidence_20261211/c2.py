"""Reproduce the C2 arithmetic and remaining-budget counterexample from a reviewed checkout."""
import argparse
import json
from pathlib import Path

GIB = 2 ** 30
DOC = Path("docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md")
EVIDENCE = Path("docs/reviews/codex_w1g_prereg_evidence_20261211/resources.json")


def coarea(nz):
    return 480 ** 2 * 8 * (14 * 2 * nz + 10 * (2 * nz - 1))


def size_summary(coarea_bytes, total_bytes, threshold):
    return {
        "coarea_bytes": coarea_bytes,
        "total_bytes": total_bytes,
        "coarea_GB_GiB": [round(coarea_bytes / 1e9, 3), round(coarea_bytes / GIB, 3)],
        "total_GB_GiB": [round(total_bytes / 1e9, 3), round(total_bytes / GIB, 3)],
        "threshold_GiB": threshold,
    }


def inspect(root):
    doc = (root / DOC).read_text(encoding="utf-8")
    previous = json.loads((root / EVIDENCE).read_bytes())
    ns, na = 18_255_475, 25_020_672
    count = ns + na
    nz_load, nz_initial = 127, 216
    load_total = coarea(nz_load) + count * (2 * 24 + 8)
    end_state = 12 * (240 ** 2 * nz_load) + 28 * na + 8 * ns
    initial_state = 20 * ns + 4 * na + 24 * count
    initial_arguments = 12 * ns + 24 * na
    voxel_caller = 32 * ns + 13 * count + 44 * (240 ** 2 * nz_initial)
    layer2_total = coarea(nz_initial) + end_state + initial_state + initial_arguments + voxel_caller
    assert [load_total, layer2_total] == [previous["bound_offset_bytes"], previous["layer2_estimated_floor_bytes"]]
    assert all(t in doc for t in (
        "11.218 GB", "13.641 GB", "12.704 GiB", "19.092 GB", "24.044 GB",
        "22.393 GiB", "32 GiB", "48 GiB", "REFUSED_INSUFFICIENT_RAM", "RLIMIT_AS",
        "MemAvailable", "memory.max - memory.current", "rc = 2", "actual peak RSS",
    ))

    # Mixing incremental available bytes and a total address-space ceiling.
    # Existing mappings are unrelated to and stay live during this allocation.
    sources = {"host_available": 80, "cgroup_remaining": 64, "slurm_allocation": 64,
               "address_space_limit": 50}
    existing_virtual = 36
    literal_min = min(sources.values())
    available_as = sources["address_space_limit"] - existing_virtual
    actual_min = min(literal_min, available_as)
    assert literal_min >= 48 and actual_min * GIB < coarea(nz_initial)
    return {
        "compressed": size_summary(coarea(nz_load), load_total, 32),
        "initial_layer2": size_summary(coarea(nz_initial), layer2_total, 48),
        "actual_RSS_measured": False,
        "finite_RLIMIT_AS_case_GiB": {
            **sources,
            "already_mapped_unrelated": existing_virtual,
            "literal_registered_min": literal_min,
            "registered_decision": "ALLOW",
            "remaining_address_space": available_as,
            "actual_effective_headroom": actual_min,
            "required_decision": "REFUSED_INSUFFICIENT_RAM (rc=2)",
            "remaining_lt_coarea_arrays_alone": actual_min * GIB < coarea(nz_initial),
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    data = inspect(parser.parse_args().checkout)
    print(json.dumps(data, ensure_ascii=True, indent=2, sort_keys=True))
