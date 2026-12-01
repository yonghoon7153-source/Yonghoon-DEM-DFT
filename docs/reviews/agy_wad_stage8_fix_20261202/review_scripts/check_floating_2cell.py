import sys, warnings
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
import carbon_peel_stage8_postproc_A1_A3 as s8
warnings.simplefilter("always")
m = np.zeros((16, 16, 16), dtype=bool); m[:, 4:8, 4:8] = True
f0 = s8._solve_voxel_diffusion_axis(m, axis=0)
for name, sl in [("1x1x2 island", (slice(7,8), slice(12,13), slice(11,13))),
                 ("2x1x1 island", (slice(7,9), slice(12,13), slice(12,13))),
                 ("2x2x2 island", (slice(7,9), slice(11,13), slice(11,13)))]:
    m2 = m.copy(); m2[sl] = True
    with warnings.catch_warnings(record=True) as w:
        f2 = s8._solve_voxel_diffusion_axis(m2, axis=0)
    print(f"{name}: f={f2:.5f} (channel only {f0:.5f}) warnings={[str(x.message)[:40] for x in w]}")
