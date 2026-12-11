"""Static v2.2 specification checks and a byte-exact, independent arithmetic oracle."""
from pathlib import Path
import json
import sys
import zipfile

DOC = "docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md"
GIB = 1 << 30

def load_document(path):
    if path.is_dir():
        return (path / DOC).read_bytes()
    with zipfile.ZipFile(path) as archive:
        return archive.read("files/" + DOC)

def clause(lines, *tokens):
    matches = [n for n, line in enumerate(lines, 1) if all(token in line for token in tokens)]
    assert len(matches) == 1, (tokens, matches)
    return matches[0]

def check(path):
    lines = load_document(path).decode("utf-8").splitlines()
    clauses = {
        "before_allocation_minimum": clause(lines, "모든", "할당 전", "4개", "최솟값", "eff_avail_bytes"),
        "host": clause(lines, "/proc/meminfo", "MemAvailable"),
        "cgroup": clause(lines, "max(0, memory.max - memory.current)", "max(0, memory.limit_in_bytes - memory.usage_in_bytes)"),
        "slurm": clause(lines, "max(0, slurm_limit_bytes - current_process_rss_bytes)", "SLURM_MEM_PER_CPU * SLURM_CPUS_PER_TASK", "VmRSS"),
        "as": clause(lines, "max(0, soft_limit_bytes - current_process_virtual_bytes)", "resource.getrlimit(RLIMIT_AS)[0]", "VmSize", "읽지 못하면", "rc = 2"),
        "refusal": clause(lines, "16 / 28 / 32 / 48 GiB", "미만", "단 1바이트", "rc = 2", "REFUSED_INSUFFICIENT_RAM"),
        "mandatory_example": clause(lines, "필수 계층 2 인수시험", "80 GiB", "64 GiB", "50 GiB", "36 GiB", "14 GiB < 48 GiB", "배열 할당 전", "rc = 2", "REFUSED_INSUFFICIENT_RAM")
    }
    def headroom(host, cgroup, slurm, rss, soft, vmsize):
        available = [host, cgroup]
        if slurm is not None:
            available.append(max(0, slurm - rss))
        if soft is not None:
            if vmsize is None:
                return None
            available.append(max(0, soft - vmsize))
        return min(available)

    def decision(remaining):
        return "REFUSED_INSUFFICIENT_RAM" if remaining is None or remaining < 48 * GIB else "MEETS_MEMORY_FLOOR"

    # All figures below use bytes. No host readings, allocations or production calls.
    usual = (80 * GIB, 64 * GIB, 64 * GIB)
    available = headroom(*usual, 8 * GIB, 50 * GIB, 36 * GIB)
    assert available == 14 * GIB
    # VmRSS is unspecified in the source example. On 0 <= VmRSS <= VmSize
    # each possible Slurm remainder is at least 28 GiB, above the AS minimum.
    slurm_minimum = usual[2] - 36 * GIB
    assert slurm_minimum > available
    assert all(headroom(*usual, rss, 50 * GIB, 36 * GIB) == available for rss in (0, 36 * GIB))
    cases = {
        "prior_counterexample": available,
        "slurm_is_limiting": headroom(*usual, 20 * GIB, 100 * GIB, 28 * GIB),
        "already_above_adjusted_limit": headroom(*usual, GIB, 32 * GIB, 36 * GIB),
        "finite_limit_missing_virtual_size": headroom(*usual, GIB, 50 * GIB, None),
        "at_floor": headroom(*usual, 16 * GIB, None, None),
        "one_byte_below_floor": headroom(*usual, 16 * GIB + 1, None, None)
    }
    assert list(cases.values()) == [14 * GIB, 44 * GIB, 0, None, 48 * GIB, 48 * GIB - 1]
    assert [decision(x) for x in cases.values()].count("MEETS_MEMORY_FLOOR") == 1
    return {
        "scope": "static document check and arithmetic; no runtime gate invoked",
        "finding": "W1G-02", "status": "CLOSED", "clause_lines": clauses,
        "layer2_floor_bytes": 48 * GIB,
        "source_example_minimum_slurm_remaining_bytes_given_vmsize": slurm_minimum,
        "registered_insufficient_decision": {"rc": 2, "status": "REFUSED_INSUFFICIENT_RAM", "before_array_allocation": True},
        "oracle_cases": {k: {"effective_available_bytes": v, "decision": decision(v)} for k, v in cases.items()}
    }

if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1])), sort_keys=True, indent=2))
