#!/usr/bin/env python3
"""Sanitized verbatim copy of the 2026-12-05 CACOV-01 read-only recalculation script.
Only the SSH wrapper (<USER>@<HOST>) and ~/sdcp path prefix were replaced with
os.environ.get("SDCP_DATA_ROOT", "<SDCP_DATA_ROOT>"). Core calculation logic is untouched.
"""
import os, glob, json
import numpy as np
from scipy import ndimage as ndi

TARGETS = [
    ("Oct_SBE",     os.path.join(os.environ.get("SDCP_DATA_ROOT", "<SDCP_DATA_ROOT>"), "kit_SBE/run_VGCF3_PTFE1_20260827_134104_3672586")),
    ("Oct_DBE",     os.path.join(os.environ.get("SDCP_DATA_ROOT", "<SDCP_DATA_ROOT>"), "kit_DBE_sdcp1um/run_VGCF3_PTFE0.5_SDCP0.5_20261019_191217_2231061")),
    ("Rint2_SBE",   os.path.join(os.environ.get("SDCP_DATA_ROOT", "<SDCP_DATA_ROOT>"), "kit_SBE_vgcf100/run_VGCF3_PTFE1_20261023_210442_2904445")),
    ("Rint2_DBE",   os.path.join(os.environ.get("SDCP_DATA_ROOT", "<SDCP_DATA_ROOT>"), "kit_DBE_sdcp1um_vgcf100/run_VGCF3_PTFE0.5_SDCP0.5_20261023_213224_2924195")),
]

def _shift_nb(a, s, ax, wrap, fill=0):
    if wrap:
        return np.roll(a, s, ax), np.ones(a.shape, bool)
    out = np.full(a.shape, fill, a.dtype)
    valid = np.zeros(a.shape, bool)
    src = [slice(None)] * a.ndim
    dst = [slice(None)] * a.ndim
    if s > 0:
        dst[ax] = slice(s, None); src[ax] = slice(None, -s)
    else:
        dst[ax] = slice(None, s); src[ax] = slice(-s, None)
    out[tuple(dst)] = a[tuple(src)]
    valid[tuple(dst)] = True
    return out, valid

def coverage_fraction(pin_c, occ_c, amt, periodic_xy=False):
    tot = 0; cov = 0
    for ax in range(3):
        wrap = bool(periodic_xy) and ax in (0, 1)
        for s in (1, -1):
            pin_sh, valid = _shift_nb(pin_c, s, ax, wrap)
            iface = amt & (pin_sh == 0) & valid
            tot += int(iface.sum())
            occ_sh, _ = _shift_nb(occ_c.astype(np.int8), s, ax, wrap)
            cov += int((iface & occ_sh.astype(bool)).sum())
    return (100.0 * cov / tot if tot else 0.0), cov, tot

def find_files(rdir):
    # Strictly skip any verdict/sigma/rint JSONs
    mfiles = [p for p in sorted(glob.glob(os.path.join(rdir, "*metrics*.json")))
              if not any(k in os.path.basename(p).lower() for k in ("verdict", "sigma", "rint", "step3"))]
    if not mfiles:
        return None, None, None, sorted(os.listdir(rdir))
    mpath = mfiles[0]
    m = json.load(open(mpath))
    n_pts = int(m["n_pts"])
    se_p = ph_p = None
    for p in sorted(glob.glob(os.path.join(rdir, "*.npy"))):
        bn = os.path.basename(p).lower()
        arr = np.load(p, mmap_mode="r")
        if arr.ndim == 2 and arr.shape == (n_pts, 3) and np.issubdtype(arr.dtype, np.floating):
            if se_p is None or "se" in bn or "end" in bn or "pos" in bn:
                se_p = p
        elif arr.ndim == 1 and arr.shape == (n_pts,) and np.issubdtype(arr.dtype, np.integer) and "phase" in bn:
            ph_p = p
    return mpath, se_p, ph_p, None

for label, rdir in TARGETS:
    print(f"\n================ {label} ================")
    print("dir:", rdir)
    mpath, se_p, ph_p, listing = find_files(rdir)
    if not (mpath and se_p and ph_p):
        print("  MISSING files:", dict(mpath=mpath, se_p=se_p, ph_p=ph_p))
        if listing is not None:
            print("  files:", [f for f in listing if f.endswith((".json", ".npy", ".npz"))][:25])
        else:
            print("  npy/json:", [f for f in sorted(os.listdir(rdir)) if f.endswith((".json", ".npy", ".npz"))][:25])
        continue

    m = json.load(open(mpath))
    am_csv = os.path.join(os.path.dirname(rdir), "am_scaffold.csv")
    amraw = np.atleast_2d(np.loadtxt(am_csv, delimiter=","))
    n_grid = int(m["n_grid"]); nz = int(m["nz"])
    lateral_box = float(m["lateral_box"])
    PERIODIC = bool(m.get("periodic", False))
    DZ = max(float(m.get("dilate_z") or 1.0), 1.0)

    SW = (0.04, 0.96); WIDTH = SW[1] - SW[0]; FLOOR = 0.05
    scl = WIDTH / lateral_box
    am_c = np.column_stack([SW[0] + amraw[:, 1] * scl, SW[0] + amraw[:, 2] * scl, FLOOR + amraw[:, 3] * scl * DZ]).astype(np.float64)
    am_r = (amraw[:, 4] * scl).astype(np.float64)
    LO_m = int(round(SW[0] * n_grid)); WC_m = int(round(WIDTH * n_grid))

    pin_np = np.zeros((n_grid, n_grid, nz), np.int32)
    for i in range(len(am_r)):
        cx, cy, cz = am_c[i]; rr = float(am_r[i]); setval = int(amraw[i, 0])
        iz0 = max(int(np.floor((cz - rr) * n_grid)), 0)
        iz1 = min(int(np.ceil((cz + rr) * n_grid)), nz)
        if iz1 <= iz0: continue
        if PERIODIC:
            ix = np.arange(int(np.floor((cx - rr) * n_grid)), int(np.ceil((cx + rr) * n_grid)))
            iy = np.arange(int(np.floor((cy - rr) * n_grid)), int(np.ceil((cy + rr) * n_grid)))
        else:
            ix = np.arange(max(int(np.floor((cx - rr) * n_grid)), 0), min(int(np.ceil((cx + rr) * n_grid)), n_grid))
            iy = np.arange(max(int(np.floor((cy - rr) * n_grid)), 0), min(int(np.ceil((cy + rr) * n_grid)), n_grid))
        if len(ix) == 0 or len(iy) == 0: continue
        iz = np.arange(iz0, iz1)
        X, Y, Z = np.meshgrid((ix + 0.5) / n_grid, (iy + 0.5) / n_grid, (iz + 0.5) / n_grid, indexing="ij")
        inside = (X - cx) ** 2 + (Y - cy) ** 2 + (Z - cz) ** 2 <= rr * rr
        if not inside.any(): continue
        ii, jj, kk = np.nonzero(inside)
        if PERIODIC:
            wx = LO_m + ((ix[ii] - LO_m) % WC_m + WC_m) % WC_m
            wy = LO_m + ((iy[jj] - LO_m) % WC_m + WC_m) % WC_m
        else:
            wx, wy = ix[ii], iy[jj]
        pin_np[wx, wy, iz[kk]] = setval

    xf = np.load(se_p)
    ph = np.load(ph_p)
    ci = (xf * n_grid).astype(int)
    ci[:, :2] = np.clip(ci[:, :2], 0, n_grid - 1)
    ci[:, 2]  = np.clip(ci[:, 2], 0, nz - 1)

    u, cnt = np.unique(ph, return_counts=True)
    print(f"  stored: thick={m.get('thickness_um')} um, por={m.get('porosity_settled_pct')}%, "
          f"cov_AM_S_SE={m.get('coverage_AM_S_pct')}%, cov_AM_S_add={m.get('coverage_AM_S_add_pct')}%, "
          f"grid={n_grid}x{n_grid}x{nz}, periodic={PERIODIC}, dilate_z={m.get('dilate_z')}")
    print("  phases (1:SE 2:VGCF 3:SP 4:PTFE 5:SDCP):", dict(zip(map(int, u), map(int, cnt))))

    sl = slice(LO_m, LO_m + WC_m) if PERIODIC else slice(None)
    pin_c = pin_np[sl, sl, :]

    def occ_of(sel, close=True):
        occ = np.zeros((n_grid, n_grid, nz), bool)
        if sel.any():
            cc = ci[sel]
            occ[cc[:, 0], cc[:, 1], cc[:, 2]] = True
            if close:
                occ = ndi.binary_closing(occ, iterations=1)
        return occ[sl, sl, :]

    masks = [
        ("SE_only (ph==1) [repro]",          ph == 1, True),
        ("All_add (ph!=1) [repro]",          ph != 1, True),
        ("CA_only (VGCF+SDCP, ph in 2,3,5,6)", np.isin(ph, [2, 3, 5, 6]), True),
        ("VGCF_only (ph==2)",                ph == 2, True),
        ("SDCP_only (ph==5)",                ph == 5, True),
        ("PTFE_only (ph==4)",                ph == 4, True),
        ("CA_only_raw (no closing)",         np.isin(ph, [2, 3, 5, 6]), False),
    ]
    for t, nm in ((1, "AM_P"), (2, "AM_S")):
        amt = (pin_c == t)
        if not amt.any(): continue
        print(f"  --- {nm} ---")
        for name, sel, cl in masks:
            if not sel.any():
                print(f"    {name:38s}:   0.00%  (0 pts)")
                continue
            pct, cov, tot = coverage_fraction(pin_c, occ_of(sel, close=cl), amt, periodic_xy=PERIODIC)
            print(f"    {name:38s}: {pct:6.2f}%  (round1={pct:5.1f}%, {cov:,}/{tot:,})")
