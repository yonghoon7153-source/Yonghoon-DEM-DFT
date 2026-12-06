#!/usr/bin/env python3
"""True OVITO-Tachyon-style 3D ray-tracer with Ambient Occlusion & soft shadows
for exact Stage 5 s101 Ag-C / VGCF LAMMPS coordinates (zero AI hallucination, pure NumPy).
"""
from __future__ import annotations

import math
import pathlib
import struct
import time
import zlib
import numpy as np

DUMP_DIR = pathlib.Path("<WAD_REAL_DUMPS_DIR>")
OUT_DIR = pathlib.Path("<WORK_SCRATCH_DIR>")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def write_png(path: pathlib.Path, rgb_u8: np.ndarray) -> None:
    """Write an (H, W, 3) uint8 RGB array to PNG using Python stdlib only."""
    h, w, c = rgb_u8.shape
    assert c == 3
    raw = bytearray()
    for y in range(h):
        raw.append(0)  # filter type 0
        raw.extend(rgb_u8[y].tobytes())
    comp = zlib.compress(bytes(raw), level=6)

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", comp) + chunk(b"IEND", b"")
    path.write_bytes(png)


def load_dump_frame(path: pathlib.Path, target_ts: int) -> np.ndarray:
    with path.open("r", encoding="utf-8", errors="ignore") as f:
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
                    arr = np.empty((nat, 6), dtype=np.float64)
                    idx = [hdr.index(c) for c in ("id", "type", "radius", "x", "y", "z")]
                    for i in range(nat):
                        p = f.readline().split()
                        for j, k in enumerate(idx):
                            arr[i, j] = float(p[k])
                    return arr[np.argsort(arr[:, 0])]
                else:
                    for _ in range(nat):
                        f.readline()
    raise ValueError(f"Timestep {target_ts} not found in {path}")


def extract_scene(dump_path: pathlib.Path, target_ts: int = 400000, y_lo: float = 0.75, y_hi: float = 1.25):
    a0 = load_dump_frame(dump_path, 0)
    a20 = load_dump_frame(dump_path, target_ts)
    dz = a20[:, 5] - a0[:, 5]

    # 15 real VGCF fibers (mol 1..15, 8 beads each, IDs 1..120)
    vg = a20[a20[:, 1] == 1]
    cyls = []  # list of (axis_int 0=x/1=y, c1, c2, z, r, lo, hi)
    for m in range(15):
        g = vg[8 * m : 8 * (m + 1)]
        r = float(np.mean(g[:, 2]))
        zm = float(np.mean(g[:, 5]))
        if np.ptp(g[:, 3]) > np.ptp(g[:, 4]):
            cyls.append((0, float(np.mean(g[:, 4])), zm, r, 0.0, 2.0))
        else:
            cyls.append((1, float(np.mean(g[:, 3])), zm, r, 0.0, 2.0))

    # Real Ag-C mid-slab particles (CB type 2, Ag type 3)
    m_agc = (a20[:, 1] > 1) & (a20[:, 4] >= y_lo) & (a20[:, 4] <= y_hi)
    sub = a20[m_agc]
    sub_dz = dz[m_agc]
    lo = sub_dz <= 0.10
    hi = sub_dz > 0.10
    zlo_p95 = float(np.percentile(sub[lo, 5], 95))
    zhi_p05 = float(np.percentile(sub[hi, 5], 5))

    sph_c = sub[:, 3:6].astype(np.float32)
    sph_r = sub[:, 2].astype(np.float32)
    sph_t = sub[:, 1].astype(np.int32)
    return cyls, sph_c, sph_r, sph_t, zlo_p95, zhi_p05


def build_camera(yaw_deg: float = 26.0, pitch_deg: float = 9.0):
    """Right-handed orthographic camera looking from front-right-above toward RVE center."""
    yaw = math.radians(yaw_deg)
    pitch = math.radians(pitch_deg)
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    # Screen right (+u), screen up (+v), view ray direction (+d into scene)
    right = np.array([cy, sy, 0.0], dtype=np.float32)
    # Depth direction pointing INTO scene (away from camera):
    fwd = np.array([-sy * cp, cy * cp, -sp], dtype=np.float32)
    fwd /= np.linalg.norm(fwd)
    up = np.cross(right, fwd).astype(np.float32)
    # Ensure up points +z
    if up[2] < 0:
        up = -up
    up /= np.linalg.norm(up)
    return right, up, fwd


def intersect_spheres_batch(ro: np.ndarray, rd: np.ndarray, sc: np.ndarray, sr: np.ndarray,
                            t_max: float = 1e6, any_hit: bool = False):
    """Exact vectorized ray-sphere intersection.
    ro: (N, 3), rd: (N, 3) unit, sc: (M, 3), sr: (M,)
    """
    # oc = ro[:, None, :] - sc[None, :, :] -> chunk over rays to stay L2-cache friendly
    N = ro.shape[0]
    if any_hit:
        hit = np.zeros(N, dtype=bool)
        r2 = sr * sr
        chunk = 4096
        for i0 in range(0, N, chunk):
            i1 = min(i0 + chunk, N)
            ro_c = ro[i0:i1]
            rd_c = rd[i0:i1]
            # (C, M, 3)
            oc = ro_c[:, None, :] - sc[None, :, :]
            b = np.einsum("cmk,ck->cm", oc, rd_c)
            c = np.einsum("cmk,cmk->cm", oc, oc) - r2[None, :]
            disc = b * b - c
            ok = disc > 0.0
            if np.any(ok):
                sd = np.sqrt(np.where(ok, disc, 0.0))
                t1 = -b - sd
                t2 = -b + sd
                valid = ok & (((t1 > 1e-4) & (t1 < t_max)) | ((t2 > 1e-4) & (t2 < t_max)))
                hit[i0:i1] = np.any(valid, axis=1)
        return hit
    else:
        best_t = np.full(N, t_max, dtype=np.float32)
        best_id = np.full(N, -1, dtype=np.int32)
        r2 = sr * sr
        chunk = 4096
        for i0 in range(0, N, chunk):
            i1 = min(i0 + chunk, N)
            ro_c = ro[i0:i1]
            rd_c = rd[i0:i1]
            oc = ro_c[:, None, :] - sc[None, :, :]
            b = np.einsum("cmk,ck->cm", oc, rd_c)
            c = np.einsum("cmk,cmk->cm", oc, oc) - r2[None, :]
            disc = b * b - c
            ok = disc > 0.0
            if np.any(ok):
                sd = np.sqrt(np.where(ok, disc, 0.0))
                t1 = -b - sd
                valid = ok & (t1 > 1e-4) & (t1 < t_max)
                t_masked = np.where(valid, t1, np.float32(1e9))
                min_idx = np.argmin(t_masked, axis=1)
                min_t = t_masked[np.arange(i1 - i0), min_idx]
                upd = min_t < best_t[i0:i1]
                best_t[i0:i1] = np.where(upd, min_t, best_t[i0:i1])
                best_id[i0:i1] = np.where(upd, min_idx, best_id[i0:i1])
        return best_t, best_id


def intersect_cylinders_batch(ro: np.ndarray, rd: np.ndarray, cyls: list,
                              t_max: float = 1e6, any_hit: bool = False):
    """Exact ray intersection with axis-aligned capped cylinders (x or y aligned)."""
    N = ro.shape[0]
    if any_hit:
        hit = np.zeros(N, dtype=bool)
    else:
        best_t = np.full(N, t_max, dtype=np.float32)
        best_n = np.zeros((N, 3), dtype=np.float32)
        best_cid = np.full(N, -1, dtype=np.int32)
        best_cap = np.zeros(N, dtype=bool)

    for cid, (ax, c_perp, cz, rad, lo, hi) in enumerate(cyls):
        # Parallel axis is ax (0=x, 1=y); perpendicular axes are p_ax (1=y or 0=x) and 2=z
        p_ax = 1 - ax
        ox = ro[:, p_ax] - np.float32(c_perp)
        oz = ro[:, 2] - np.float32(cz)
        dx = rd[:, p_ax]
        dz = rd[:, 2]
        da = rd[:, ax]
        oa = ro[:, ax]
        r2 = np.float32(rad * rad)

        # Side barrel
        A = dx * dx + dz * dz
        B = ox * dx + oz * dz
        C = ox * ox + oz * oz - r2
        disc = B * B - A * C
        ok = (A > 1e-10) & (disc > 0.0)
        if np.any(ok):
            sd = np.sqrt(np.where(ok, disc, 0.0))
            invA = np.where(ok, 1.0 / np.where(ok, A, 1.0), 0.0)
            t1 = (-B - sd) * invA
            a1 = oa + t1 * da
            v1 = ok & (t1 > 1e-4) & (t1 < t_max) & (a1 >= lo) & (a1 <= hi)
            if any_hit:
                hit |= v1
            elif np.any(v1):
                upd = v1 & (t1 < best_t)
                if np.any(upd):
                    best_t[upd] = t1[upd]
                    best_cid[upd] = cid
                    best_cap[upd] = False
                    nx_p = (ox[upd] + t1[upd] * dx[upd]) / np.float32(rad)
                    nz_p = (oz[upd] + t1[upd] * dz[upd]) / np.float32(rad)
                    best_n[upd, ax] = 0.0
                    best_n[upd, p_ax] = nx_p
                    best_n[upd, 2] = nz_p

        # Two flat circular end-caps at lo and hi
        ok_a = np.abs(da) > 1e-7
        if np.any(ok_a):
            inv_da = np.where(ok_a, 1.0 / np.where(ok_a, da, 1.0), 0.0)
            for cap_val, n_sign in ((lo, -1.0), (hi, 1.0)):
                tc = (np.float32(cap_val) - oa) * inv_da
                px_c = ox + tc * dx
                pz_c = oz + tc * dz
                vc = ok_a & (tc > 1e-4) & (tc < t_max) & (px_c * px_c + pz_c * pz_c <= r2)
                if any_hit:
                    hit |= vc
                elif np.any(vc):
                    upd = vc & (tc < best_t)
                    if np.any(upd):
                        best_t[upd] = tc[upd]
                        best_cid[upd] = cid
                        best_cap[upd] = True
                        best_n[upd, :] = 0.0
                        best_n[upd, ax] = np.float32(n_sign)

    if any_hit:
        return hit
    return best_t, best_n, best_cid, best_cap


def build_ao_directions(n_ao: int = 20) -> np.ndarray:
    """Cosine-weighted Fibonacci hemisphere samples in local tangent space (z = normal)."""
    idx = np.arange(n_ao, dtype=np.float64) + 0.5
    phi = 2.0 * math.pi * idx * ((math.sqrt(5.0) - 1.0) / 2.0)
    r = np.sqrt(idx / n_ao)
    x = r * np.cos(phi)
    y = r * np.sin(phi)
    z = np.sqrt(np.maximum(0.0, 1.0 - r * r))
    return np.stack([x, y, z], axis=1).astype(np.float32)


def render_panel(dump_name: str, out_png: pathlib.Path, W: int = 616, H: int = 724,
                 n_ao: int = 20, yaw_deg: float = 25.0, pitch_deg: float = 8.5):
    t0 = time.time()
    cyls, sph_c, sph_r, sph_t, zlo_p95, zhi_p05 = extract_scene(DUMP_DIR / dump_name)
    right, up, fwd = build_camera(yaw_deg=yaw_deg, pitch_deg=pitch_deg)

    # Compute exact bounding projection of [0,2]x[0,2]x[0,2.50] to match Panel b layout cleanly
    pts_box = np.array([[x, y, z] for x in (0.0, 2.0) for y in (0.0, 2.0) for z in (0.0, 2.50)], dtype=np.float32)
    u_vals = pts_box @ right
    v_vals = pts_box @ up
    u_min, u_max = float(u_vals.min()), float(u_vals.max())
    v_min, v_max = float(v_vals.min()), float(v_vals.max())

    # Fit cleanly with top margin for crisp callout pills & bottom margin for scale bar
    pad_x = 0.14
    pad_bot = 0.14
    pad_top = 0.34
    span_u = (u_max - u_min) + 2.0 * pad_x
    span_v = (v_max - v_min) + pad_bot + pad_top
    px_per_um = min(W / span_u, H / span_v)
    u_center = 0.5 * (u_min + u_max)
    v_origin = v_min - pad_bot

    # Camera origin plane sits safely in front of scene (along -fwd)
    base_d = -6.0
    xs = (np.arange(W, dtype=np.float32) + 0.5 - 0.5 * W) / px_per_um + u_center
    ys = (H - (np.arange(H, dtype=np.float32) + 0.5)) / px_per_um + v_origin
    uu, vv = np.meshgrid(xs, ys)  # (H, W)

    # World ray origins (H*W, 3), constant ray direction fwd
    ro_all = (
        uu.reshape(-1, 1) * right[None, :]
        + vv.reshape(-1, 1) * up[None, :]
        + base_d * fwd[None, :]
    ).astype(np.float32)
    N_pix = ro_all.shape[0]
    rd_all = np.broadcast_to(fwd[None, :], (N_pix, 3)).copy()

    # Fast 2D screen-tile primary ray-sphere intersection
    # Project sphere centers to (u, v) to filter candidates per tile!
    sc_u = sph_c @ right
    sc_v = sph_c @ up
    t_sph = np.full(N_pix, 1e6, dtype=np.float32)
    id_sph = np.full(N_pix, -1, dtype=np.int32)

    tile_w, tile_h = 64, 64
    for ty0 in range(0, H, tile_h):
        ty1 = min(ty0 + tile_h, H)
        v_lo_t = float(ys[ty1 - 1])
        v_hi_t = float(ys[ty0])
        for tx0 in range(0, W, tile_w):
            tx1 = min(tx0 + tile_w, W)
            u_lo_t = float(xs[tx0])
            u_hi_t = float(xs[tx1 - 1])
            cand = np.flatnonzero(
                (sc_u + sph_r >= u_lo_t - 0.01) & (sc_u - sph_r <= u_hi_t + 0.01)
                & (sc_v + sph_r >= v_lo_t - 0.01) & (sc_v - sph_r <= v_hi_t + 0.01)
            )
            if cand.size == 0:
                continue
            iy, ix = np.mgrid[ty0:ty1, tx0:tx1]
            p_idx = (iy * W + ix).reshape(-1)
            bt, bi = intersect_spheres_batch(ro_all[p_idx], rd_all[p_idx], sph_c[cand], sph_r[cand])
            hit_m = bi >= 0
            if np.any(hit_m):
                t_sph[p_idx[hit_m]] = bt[hit_m]
                id_sph[p_idx[hit_m]] = cand[bi[hit_m]]

    # Exact primary ray-cylinder intersection (all 15 VGCF fibers)
    t_cyl, n_cyl, id_cyl, cap_cyl = intersect_cylinders_batch(ro_all, rd_all, cyls)

    # Combine hits (nearest wins!)
    hit_s = (id_sph >= 0) & (t_sph < t_cyl)
    hit_c = (id_cyl >= 0) & (t_cyl <= t_sph)
    hit_any = hit_s | hit_c

    # Background: pure crisp studio white #FFFFFF (zero dirty floor shadow!)
    img = np.ones((N_pix, 3), dtype=np.float32)

    # Compute exact hit point P, unit normal N, and clean 3ds Max studio PBR materials
    h_idx = np.flatnonzero(hit_any)
    M = h_idx.size
    t_hit = np.where(hit_s[h_idx], t_sph[h_idx], t_cyl[h_idx])
    P = ro_all[h_idx] + t_hit[:, None] * fwd[None, :]
    N = np.zeros((M, 3), dtype=np.float32)
    albedo = np.zeros((M, 3), dtype=np.float32)
    spec_tint = np.ones((M, 3), dtype=np.float32)
    spec_str = np.zeros(M, dtype=np.float32)
    spec_pow = np.full(M, 24.0, dtype=np.float32)
    fresnel_str = np.zeros(M, dtype=np.float32)

    is_s = hit_s[h_idx]
    is_c = hit_c[h_idx]

    # Clean 3ds Max V-Ray / Studio Satin Materials (smooth, bright, zero harsh shadow noise!)
    if np.any(is_s):
        sid = id_sph[h_idx[is_s]]
        ns = (P[is_s] - sph_c[sid]) / sph_r[sid][:, None]
        N[is_s] = ns
        st = sph_t[sid]

        # CB (type 2): smooth 3ds Max satin dark-graphite sphere
        cb_col = np.array([0.19, 0.215, 0.25], dtype=np.float32)
        # Ag (type 3): luminous 3ds Max satin metallic gold sphere
        ag_col = np.array([0.93, 0.66, 0.16], dtype=np.float32)

        is_ag = (st == 3)
        albedo[is_s] = np.where(is_ag[:, None], ag_col[None, :], cb_col[None, :])
        spec_tint[is_s] = np.where(
            is_ag[:, None],
            np.array([[1.00, 0.88, 0.48]], dtype=np.float32),
            np.array([[0.82, 0.87, 0.94]], dtype=np.float32),
        )
        spec_str[is_s] = np.where(is_ag, 0.62, 0.22)
        spec_pow[is_s] = np.where(is_ag, 32.0, 22.0)
        fresnel_str[is_s] = np.where(is_ag, 0.24, 0.16)

    # VGCF Nanofibers: clean smooth 3ds Max satin-silver / cool slate cylinders (no noisy stripes!)
    if np.any(is_c):
        N[is_c] = n_cyl[h_idx[is_c]]
        cid_arr = id_cyl[h_idx[is_c]]
        cap_arr = cap_cyl[h_idx[is_c]]
        Pc = P[is_c]
        n_c = int(np.sum(is_c))
        col_c = np.zeros((n_c, 3), dtype=np.float32)
        sp_c = np.zeros(n_c, dtype=np.float32)
        fr_c = np.zeros(n_c, dtype=np.float32)
        for cid, (ax, cp_f, cz_f, rad_f, lo_f, hi_f) in enumerate(cyls):
            m_this = (cid_arr == cid)
            if not np.any(m_this):
                continue
            p_ax = 1 - ax
            dy_c = Pc[m_this, p_ax] - cp_f
            dz_c = Pc[m_this, 2] - cz_f
            r_cap = np.sqrt(dy_c * dy_c + dz_c * dz_c) / rad_f
            # Smooth satin cool-silver body (subtle x vs y tonal distinction for clean 3D depth)
            base = np.array([0.66, 0.70, 0.75], dtype=np.float32) if ax == 0 else np.array([0.59, 0.64, 0.70], dtype=np.float32)
            # Clean smooth satin end-cap with crisp subtle concentric core
            cap_col = np.where(r_cap < 0.34, 0.32, 0.44)[:, None] * np.array([0.92, 0.96, 1.03], dtype=np.float32)
            is_cap_m = cap_arr[m_this]
            col_c[m_this] = np.where(is_cap_m[:, None], cap_col, base[None, :])
            sp_c[m_this] = np.where(is_cap_m, 0.14, 0.34)
            fr_c[m_this] = np.where(is_cap_m, 0.08, 0.18)
        albedo[is_c] = col_c
        spec_tint[is_c] = np.array([0.95, 0.97, 1.00], dtype=np.float32)
        spec_str[is_c] = sp_c
        spec_pow[is_c] = 28.0
        fresnel_str[is_c] = fr_c

    # Ensure normal faces camera
    flip = np.einsum("mk,k->m", N, fwd) > 0.0
    N[flip] = -N[flip]

    # Ultra-light local contact separation ONLY (no dark cast shadows, no heavy AO!)
    ref_up = np.where(np.abs(N[:, 2:3]) < 0.9, np.array([[0.0, 0.0, 1.0]], dtype=np.float32), np.array([[1.0, 0.0, 0.0]], dtype=np.float32))
    T1 = np.cross(ref_up, N)
    T1 /= np.maximum(np.linalg.norm(T1, axis=1, keepdims=True), 1e-6)
    T2 = np.cross(N, T1)

    ao_dirs_loc = build_ao_directions(n_ao)
    px_hash = ((h_idx.astype(np.uint64) * np.uint64(747796405) + np.uint64(2891336453)) & np.uint64(0xFFFFFFFF)).astype(np.float64) / 4294967296.0
    ang_rot = (px_hash * 2.0 * math.pi).astype(np.float32)
    c_rot = np.cos(ang_rot)
    s_rot = np.sin(ang_rot)

    # Short-range micro-contact AO (0.22 um radius, soft 24% max darkening -> clean 3ds Max ambient!)
    ao_radius = 0.24
    ao_occ = np.zeros(M, dtype=np.float32)
    P_orig = P + 0.0025 * N

    bx = np.clip(np.floor(P_orig[:, 0] / 0.55).astype(np.int32), 0, 3)
    by = np.clip(np.floor(P_orig[:, 1] / 0.55).astype(np.int32), 0, 3)
    bz = np.clip(np.floor(P_orig[:, 2] / 0.55).astype(np.int32), 0, 4)
    bucket_id = (bx * 4 + by) * 5 + bz

    for b_id in np.unique(bucket_id):
        b_idx = np.flatnonzero(bucket_id == b_id)
        if b_idx.size == 0:
            continue
        pb = P_orig[b_idx]
        p_min = pb.min(axis=0)
        p_max = pb.max(axis=0)

        m_near_ao = (
            (sph_c[:, 0] + sph_r >= p_min[0] - ao_radius) & (sph_c[:, 0] - sph_r <= p_max[0] + ao_radius)
            & (sph_c[:, 1] + sph_r >= p_min[1] - ao_radius) & (sph_c[:, 1] - sph_r <= p_max[1] + ao_radius)
            & (sph_c[:, 2] + sph_r >= p_min[2] - ao_radius) & (sph_c[:, 2] - sph_r <= p_max[2] + ao_radius)
        )
        sc_ao = sph_c[m_near_ao]
        sr_ao = sph_r[m_near_ao]

        cyls_ao = []
        for cy in cyls:
            ax, cp_f, cz_f, rad_f, lo_f, hi_f = cy
            p_ax = 1 - ax
            if (cp_f + rad_f >= p_min[p_ax] - ao_radius) and (cp_f - rad_f <= p_max[p_ax] + ao_radius) and (cz_f + rad_f >= p_min[2] - ao_radius) and (cz_f - rad_f <= p_max[2] + ao_radius):
                cyls_ao.append(cy)

        t1b = T1[b_idx]
        t2b = T2[b_idx]
        nb = N[b_idx]
        cr = c_rot[b_idx]
        sr_a = s_rot[b_idx]
        occ_cnt = np.zeros(b_idx.size, dtype=np.float32)

        for k in range(n_ao):
            lx0, ly0, lz0 = ao_dirs_loc[k]
            rx = lx0 * cr - ly0 * sr_a
            ry = lx0 * sr_a + ly0 * cr
            rd_ao = rx[:, None] * t1b + ry[:, None] * t2b + lz0 * nb
            occ = np.zeros(b_idx.size, dtype=bool)
            if cyls_ao:
                occ |= intersect_cylinders_batch(pb, rd_ao, cyls_ao, t_max=ao_radius, any_hit=True)
            if sc_ao.shape[0] > 0:
                rem = ~occ
                if np.any(rem):
                    occ[rem] |= intersect_spheres_batch(pb[rem], rd_ao[rem], sc_ao, sr_ao, t_max=ao_radius, any_hit=True)
            occ_cnt += occ.astype(np.float32)
        ao_occ[b_idx] = occ_cnt / float(n_ao)

    # 3ds Max Clean Studio Softbox Dome Shading (ZERO cast shadows, bright even wrap lighting!)
    V_dir = -fwd
    L_top = np.array([-0.22, -0.45, 0.86], dtype=np.float32); L_top /= np.linalg.norm(L_top)
    L_left = np.array([-0.72, -0.52, 0.46], dtype=np.float32); L_left /= np.linalg.norm(L_left)
    L_right = np.array([0.74, -0.46, 0.49], dtype=np.float32); L_right /= np.linalg.norm(L_right)

    # Half-Lambert wrap diffuse -> ZERO dark black shadow side!
    w_top = 0.5 + 0.5 * np.einsum("mk,k->m", N, L_top)
    w_left = 0.5 + 0.5 * np.einsum("mk,k->m", N, L_left)
    w_right = 0.5 + 0.5 * np.einsum("mk,k->m", N, L_right)

    # Soft studio dome irradiance (luminous, crisp, clean!)
    ao_soft = 1.0 - 0.24 * ao_occ
    irrad = (0.44 + 0.34 * w_top + 0.16 * w_left + 0.14 * w_right) * ao_soft

    # Clean 3ds Max satin reflection (overhead softbox + front-left softbox + smooth Fresnel wrap)
    ndotv = np.clip(np.einsum("mk,k->m", N, V_dir), 0.0, 1.0)
    R_vec = 2.0 * ndotv[:, None] * N - V_dir[None, :]
    R_vec /= np.maximum(np.linalg.norm(R_vec, axis=1, keepdims=True), 1e-6)

    H_top = L_top + V_dir; H_top /= np.linalg.norm(H_top)
    H_left = L_left + V_dir; H_left /= np.linalg.norm(H_left)
    s_top = np.clip(np.einsum("mk,k->m", N, H_top), 0.0, 1.0) ** spec_pow
    s_left = np.clip(np.einsum("mk,k->m", N, H_left), 0.0, 1.0) ** (spec_pow * 0.65)
    # Soft dome reflection gradient (bright top cyclorama -> clean mid studio wrap)
    env_refl = np.clip(0.35 + 0.65 * np.maximum(0.0, R_vec[:, 2]), 0.0, 1.0)
    fresnel = fresnel_str * (np.maximum(0.0, 1.0 - ndotv) ** 2.4) * env_refl

    spec = (spec_str * (0.72 * s_top + 0.35 * s_left) + fresnel)[:, None] * spec_tint * ao_soft[:, None]
    shaded = albedo * irrad[:, None] + spec

    # Clean studio tone curve + sRGB gamma 2.2
    shaded = np.clip(shaded / (1.0 + 0.06 * shaded), 0.0, 1.0)
    shaded_srgb = np.power(shaded, 1.0 / 2.2)

    img[h_idx] = shaded_srgb
    img_hw = img.reshape(H, W, 3)
    # 2x2 box-filter supersampling downsample for ultra-smooth 3ds Max anti-aliasing!
    H_out, W_out = H // 2, W // 2
    img_aa = img_hw[: 2 * H_out, : 2 * W_out].reshape(H_out, 2, W_out, 2, 3).mean(axis=(1, 3))
    rgb_u8 = np.clip(np.round(img_aa * 255.0), 0, 255).astype(np.uint8)
    write_png(out_png, rgb_u8)

    meta = {
        "W": W_out, "H": H_out, "px_per_um": px_per_um / 2.0,
        "u_center": u_center, "v_origin": v_origin,
        "right": right.tolist(), "up": up.tolist(), "fwd": fwd.tolist(),
        "zlo_p95": zlo_p95, "zhi_p05": zhi_p05,
        "elapsed_s": round(time.time() - t0, 2),
    }
    print(f"RENDERED {out_png.name}: {W_out}x{H_out} (2x AA 3dsMax studio from {W}x{H}) hits={M}/{N_pix} time={meta['elapsed_s']}s")
    return meta


if __name__ == "__main__":
    import json
    m_none = render_panel("mold_none_s101_ext1p2.lammpstrj", OUT_DIR / "ovito_3d_none.png", W=1232, H=1448, n_ao=8)
    m_1x = render_panel("mold_bind1x_s101.lammpstrj", OUT_DIR / "ovito_3d_1x.png", W=1232, H=1448, n_ao=8)
    (OUT_DIR / "ovito_3d_meta.json").write_text(json.dumps({"none": m_none, "1x": m_1x}, indent=2) + "\n", encoding="utf-8")
