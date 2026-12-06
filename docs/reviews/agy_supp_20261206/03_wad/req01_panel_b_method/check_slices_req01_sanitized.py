import csv
import json
import pathlib
import numpy as np

# 1. Verify exact cross-section slices at u_grip = 0.200 um (ts=400000) and peak frames
def load_frame(path, target_ts):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        while True:
            ln = f.readline()
            if not ln:
                break
            if ln.startswith("ITEM: TIMESTEP"):
                ts = int(f.readline().strip())
                f.readline()
                nat = int(f.readline().strip())
                f.readline()
                f.readline(); f.readline(); f.readline()
                hdr = f.readline().strip().replace("ITEM: ATOMS ", "").split()
                if ts == target_ts:
                    data = np.empty((nat, 6), dtype=float)
                    idx_map = [hdr.index(c) for c in ("id", "type", "radius", "x", "y", "z")]
                    for i in range(nat):
                        p = f.readline().split()
                        for j, k in enumerate(idx_map):
                            data[i, j] = float(p[k])
                    return data
                else:
                    for _ in range(nat):
                        f.readline()
    raise ValueError(f"ts {target_ts} not found")

dump_dir = pathlib.Path("<WAD_REAL_DUMPS_DIR>")
for btag, fn in [("none", "mold_none_s101_ext1p2.lammpstrj"), ("1x", "mold_bind1x_s101.lammpstrj")]:
    a0 = load_frame(dump_dir / fn, 0)
    a20 = load_frame(dump_dir / fn, 400000)  # u_grip = 0.200 um
    # Sort by id to align
    a0 = a0[np.argsort(a0[:, 0])]
    a20 = a20[np.argsort(a20[:, 0])]
    assert np.all(a0[:, 0] == a20[:, 0])
    dz = a20[:, 5] - a0[:, 5]
    # Check VGCF fiber arrangement in x and y (which fibers run along x vs y!)
    m_v = a0[:, 1] == 1
    print(f"\n=== {btag} @ u_grip=0.200 um (ts=400000) ===")
    print("  VGCF unique z levels:", np.round(np.unique(np.round(a0[m_v, 5], 2)), 3))
    for y0, y1 in [(0.0, 0.5), (0.5, 1.0), (0.75, 1.25), (1.0, 1.5), (1.5, 2.0)]:
        ms = (a20[:, 4] >= y0) & (a20[:, 4] <= y1)
        m_agc_s = ms & (a20[:, 1] > 1)
        lo = m_agc_s & (dz <= 0.10)
        hi = m_agc_s & (dz > 0.10)
        zlo_max = a20[lo, 5].max() if np.any(lo) else np.nan
        zhi_min = a20[hi, 5].min() if np.any(hi) else np.nan
        zlo_p95 = np.percentile(a20[lo, 5], 95) if np.any(lo) else np.nan
        zhi_p05 = np.percentile(a20[hi, 5], 5) if np.any(hi) else np.nan
        nv = int(np.sum(ms & (a20[:, 1] == 1)))
        print(f"  y=[{y0:.2f},{y1:.2f}]: n_vgcf={nv:2d}, lo={int(lo.sum()):3d} (p95={zlo_p95:.3f}, max={zlo_max:.3f}), hi={int(hi.sum()):3d} (p05={zhi_p05:.3f}, min={zhi_min:.3f}), gap_p={zhi_p05 - zlo_p95:+.3f}")

    # Also check initial fracture onset: where do dz > 0.5*dz_g particles first separate at ts=40000 (0.020) and ts=60000 (0.030)?
    for ts_chk in (40000, 60000, 100000):
        ac = load_frame(dump_dir / fn, ts_chk)
        ac = ac[np.argsort(ac[:, 0])]
        dzc = ac[:, 5] - a0[:, 5]
        m_agc = a0[:, 1] > 1
        dz_g = float(np.median(dzc[m_agc & (a0[:, 5] >= np.percentile(a0[m_agc, 5], 90))]))
        lo_c = m_agc & (dzc <= 0.5 * dz_g)
        hi_c = m_agc & (dzc > 0.5 * dz_g)
        z_split = 0.5 * (float(np.percentile(a0[lo_c, 5], 95)) + float(np.percentile(a0[hi_c, 5], 5)))
        print(f"  initial crack z0 @ ts={ts_chk} (u={dz_g:.3f}): lo_z0_p95={np.percentile(a0[lo_c,5],95):.3f}, hi_z0_p05={np.percentile(a0[hi_c,5],5):.3f}, z_split0={z_split:.3f} um (above VGCF 1.500 by {(z_split-1.500)*1e3:+.0f} nm)")
