"""Q4. Exercise restoration with the official stand-in, without running simulation steps."""
from contextlib import ExitStack
import json
from pathlib import Path
import sys
from unittest.mock import Mock, patch

sys.stdout.reconfigure(encoding="utf-8", newline="\n")
sys.path.insert(0, str(Path.cwd()))
import scripts.test_coating_mpm_stage3b0_r3 as t

d = t._drv()
slots = [
    (d.s3b.pilot, "project_top_blade_unilateral"),
    (d.s3b, "_sanitize_json"),
    (d.s3b, "_run_multifield_7disk_core"),
    (d.r2, "compute_lc_jn_corrected_lattice"),
    (d.r2, "compute_pinched_subset_and_lambdas"),
    (d.r2, "_verify_locked_upstream_hashes"),
]


def snapshot():
    return [getattr(obj, key) for obj, key in slots]


for case in ("control", "postloop_exception", "extra_ke_memory", "extra_ke_arithmetic"):
    engine = Mock()
    engine.solver.model.E = d.cm.E_MOD
    fake = t._fake_core_factory(nan_field="u_el_release_start_per_disk" if case == "postloop_exception" else None)
    with ExitStack() as ctx:
        ctx.enter_context(patch.object(d.s3b, "_run_multifield_7disk_core", fake))
        if case.startswith("extra_ke"):
            exc = MemoryError if case.endswith("memory") else ArithmeticError
            ctx.enter_context(patch.object(d.cm, "grid_ke", side_effect=exc()))
        before = snapshot()
        rec = d.run_r3_arm(engine, d.spec_by_tag()["R7"])
        after = snapshot()
    obs = rec["observer"]
    print(json.dumps(dict(case=case, fake_status=rec["status"], restored=sum(x is y for x, y in zip(before, after)),
                          slots=len(slots), projection=obs["real_projection_calls"], extra=obs["extra_observation_calls"],
                          memory=obs["memory_errors"], internal=obs["internal_errors"]), sort_keys=True))
