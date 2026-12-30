"""Re-run only prior shear probes. Use current field names and permit null formatting.
DEVELOPMENT_DATA_ONLY / physics_result=false. Run at repository root.
"""
from pathlib import Path
import hashlib
import os
import subprocess
import sys

ROOT = Path("docs/reviews")
PROBES = [ROOT / "codex_mpm3d_base_evidence_20261230" / (f + ".py")
          for f in ("b_schedule", "b2_lp", "b1_own", "b1_work")]
PROBES.append(ROOT / "agy_mpm3d_base_evidence_20261230/attack_b_shear_dev.py")

def replay(p):
    code = p.read_bytes()
    print("file", p.name, "sha256", hashlib.sha256(code).hexdigest(), flush=True)
    src = code.decode("utf-8-sig")
    for w in ("floor", "lid"):
        src = src.replace("s_" + w + "_slips", "s_" + w + "_at_limit")
        src = src.replace("slipping_" + w, "at_limit_" + w)
        src = src.replace("['at_limit_" + w + "']:.3f", "['at_limit_" + w + "']!s")
    # Preserve specimen values and calculations. Original captions refer to the old version.
    g = dict(__file__=str(p.absolute()), __name__="__main__")
    exec(compile(src, str(p), "exec"), g)

if __name__ == "__main__":
    if len(sys.argv) == 2:
        replay(PROBES[int(sys.argv[1])])
    else:
        print("Original labels and comments in the following prints describe the previous tool.", flush=True)
        for i in range(len(PROBES)):
            subprocess.run([sys.executable, "-B", "-u", __file__, str(i)], check=True,
                           env=dict(os.environ, TI_SKIP_VERSION_CHECK="ON"))
