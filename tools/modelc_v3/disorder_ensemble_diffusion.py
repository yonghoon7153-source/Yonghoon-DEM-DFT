#!/usr/bin/env python3
"""disorder_ensemble_diffusion.py — Test whether Cl-/S2- site disorder lowers
the Li migration barrier Ea (the experimental Minafra/Kraft/Zeier narrative),
for comp1 (LPSCl) and modelc (LPSCl1.6).

Motivation
----------
Our earlier single-cell UMA Arrhenius gave modelc (LPSCl1.6) a HIGHER Ea than
comp1 (LPSCl) and attributed the conductivity gain to the prefactor — OPPOSITE
to the experimental "disorder flattens the landscape -> lower Ea" picture. But
both starting cells are nearly ORDERED on the Cl-/S2- (free-anion) sublattice
(comp1 fully ordered; modelc only 1/8 anti-site), so they structurally cannot
show the disorder effect. This script builds an ENSEMBLE of Cl/S anti-site
configurations at controlled disorder levels and measures Ea(disorder).

If Ea drops with disorder -> we reproduce the experiment and our earlier
ordered-cell Ea was the artifact. If Ea stays high even fully disordered ->
the prefactor mechanism is robust. Either outcome resolves the tension.

Disorder model
--------------
Free anions = S NOT bonded to any P (the free S2-) + all Cl. An "anti-site
swap" exchanges the chemical identity of one free-S site and one Cl site at
FIXED positions (lattice unchanged, only S<->Cl labels swap). Composition and
charge are conserved (atom counts unchanged). disorder_frac d = fraction of
free-anion sites that are anti-occupied = 2*n_swaps / n_free_anion_sites.

Pipeline (one UMA load for the whole ensemble)
----------------------------------------------
for each disorder level d:
    for each config replica:
        generate anti-site config
        for each T: Langevin MD (equilib + prod) -> Li MSD -> D(T)
        Arrhenius ln D vs 1/T -> Ea_config, D0_config
    Ea(d) = mean +/- std over replicas

Usage (v100, GPU free after comp1-600K):
    python3 disorder_ensemble_diffusion.py \
        --v0_xyz db/structures/comp1_V0_k444.xyz --label comp1 \
        --out_root /home/ubuntu/work/runs/comp1_v3/disorder_diffusion \
        --disorder_levels 0.0 0.5 --n_configs 3 \
        --temperatures 600 800 1000 --equilib_ps 5 --prod_ps 50 \
        --device cuda
Then the same for modelc (--v0_xyz <modelc V0 xyz> --label modelc ...).

Cost ~ (n_levels with d=0 counts as 1 replica) * n_configs * n_T MD runs.
Default comp1: (1 + 3) configs * 3 T = 12 MD * ~35-45 min = ~7-9 h. Run in bg.

K1 (우주 K1 α(T) · 2026-12-01 · 결과 전) — NPT 경로는 --k1 로만 들어온다 (아래 'K1' 절 · 옛 경로는 그대로)
------------------------------------------------------------------------------------------------
카드 db/properties/space_k1_lpscl_alpha_T_estimand_2026_12_01.json (D-2026-12-01-space-k1-lpscl-alpha-t · active · 개정 1–3) §4 G0 의
'--ensemble npt_mtk_iso (C4 용 npt_mtk_full)' 이 여기 있다: 등방 MTK NPT (ASE IsotropicMTKNPT · Nosé–Hoover 사슬 ·
열욕 100 스텝 · 바로스탯 1000 스텝 · P_ext = 운동 항 포함 총압) · 전체 셀 MTK (MTKNPT · C4 한 런) · Langevin NVT (C2 · G-mode).
계획 · 환경 지문 · 판독 · 게이트는 tools/space/k1_alpha.py. 도구 메모 kb/projects/space_k1_alpha_T_tools_2026_12_01.md.
    python3 tools/space/k1_alpha.py plan seal --root <R>                      # 봉인 (파일럿 전)
    python3 disorder_ensemble_diffusion.py --k1 queue --k1_root <R> --k1_first_job   # 첫 잡 (지문 기준을 만든다)
    python3 disorder_ensemble_diffusion.py --k1 queue --k1_root <R>           # 그다음부터 (결정이 빠지면 멈춘다)
⚠ 질량 중심 운동량을 0 에서 시작한다 (Stationary) — ASE MTK 사슬은 3N 자유도로 데우므로 내부 온도는 T·3N/(3N−3)
  (416 원자 +0.24 % · 52 원자 +1.9 %) 이다. thermo 의 T 는 3N 으로 재서 목표와 같다 (G2). 고칠 수 없다 (MTKNPT 는 구속을 안 받는다).
"""
import argparse
import sys
import json
import time
from pathlib import Path
import numpy as np

from ase import units
from ase.io import read, write
from ase.md.langevin import Langevin
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution, Stationary
from ase.optimize import FIRE
import itertools
import os
import platform

kB_eV = 8.617333262e-5  # eV/K


# ----------------------------- disorder model -----------------------------
def identify_free_anions(atoms, p_s_cut=2.6):
    """Return (free_S_idx, hal_idx). free S = S with no P neighbor < p_s_cut.
    hal_idx = ALL halides (Cl, Br, I) so mixed-halide argyrodites (e.g. comp2
    Li6PS5Cl0.5Br0.5) disorder BOTH Cl<->S2- and Br<->S2-. Pure-Cl systems
    (comp1/modelc) are unaffected (no Br/I present)."""
    syms = np.array(atoms.get_chemical_symbols())
    P_idx = np.where(syms == "P")[0]
    S_idx = np.where(syms == "S")[0]
    Cl_idx = np.where(np.isin(syms, ["Cl", "Br", "I"]))[0].tolist()
    if len(P_idx) == 0:
        return S_idx.tolist(), Cl_idx
    D = atoms.get_all_distances(mic=True)
    free_S = []
    for s in S_idx:
        if D[s, P_idx].min() >= p_s_cut:
            free_S.append(int(s))
    return free_S, Cl_idx


def make_disordered(atoms, n_swaps, free_S, cl_idx, rng):
    """Swap n_swaps free-S <-> Cl identities at fixed positions. Returns a copy."""
    a = atoms.copy()
    syms = list(a.get_chemical_symbols())
    if n_swaps <= 0:
        return a, []
    s_pick = rng.choice(free_S, size=n_swaps, replace=False)
    c_pick = rng.choice(cl_idx, size=n_swaps, replace=False)
    swaps = []
    for s, c in zip(s_pick, c_pick):
        syms[s], syms[c] = syms[c], syms[s]   # S-site becomes Cl, Cl-site becomes S
        swaps.append((int(s), int(c)))
    a.set_chemical_symbols(syms)
    return a, swaps


# ----------------------------- MSD (cell-correct) -----------------------------
def msd_multi_origin(cart_li, dt_ps, n_lag=150):
    """Multi-time-origin (windowed) MSD:  MSD(tau) = <|r(t0+tau) - r(t0)|^2>_{t0, ions}.

    WHY (2026-08-03, first-author question "is a 2-50 ps fit window right?").
      The MSD above uses a SINGLE time origin (ref = cart[0]).  With only 27 Li in the
      62-atom cells (58 in b2o3), that is 27 samples per lag -- the curve is dominated by
      whichever few ions happened to find a fast channel.  Measured consequence: modelc
      600 K has beta = 0.76 over 2-50 ps but 1.00 over 1-100 ps, and the slope changes
      1.75x.  Averaging over every time origin multiplies the sample count by the number
      of (weakly correlated) origins at no extra MD cost.

    ⚠ Only lags up to n_frames/2 are returned.  At lag ~ n_frames there is a single
      origin left and the estimator is noisier than the single-origin curve, which is
      exactly the failure this is meant to remove.

    ⚠ This does NOT replace msd_Li_A2 / D_Li_cm2_s.  Those stay byte-identical so every
      published number stays reproducible; the MTO curve is stored alongside as
      msd_Li_A2_mto for the window/statistics audit (tools/ionic/msd_refit_window.py --mto).
    """
    nt = cart_li.shape[0]
    if nt < 8:
        return [], [], []
    lag_max = max(2, nt // 2)
    lags = np.unique(np.linspace(1, lag_max, min(n_lag, lag_max)).astype(int))
    tau, msd, norig = [], [], []
    for L in lags:
        d = cart_li[L:] - cart_li[:-L]               # (nt-L, n_Li, 3)
        msd.append(float((d ** 2).sum(-1).mean()))
        tau.append(float(L * dt_ps))
        norig.append(int(nt - L))
    return tau, msd, norig


#: He/Zhu/Epstein/Mo, npj Comput. Mater. 4, 18 (2018) 식 (8)·(9) 의 `a`.
#: `msd_diffusive_check.D_HOP_A` 와 **같은 값·같은 뜻**이다 (이웃 Li 자리 간격).
#: ⛔ 여기 박아 두는 이유: `msd.json` 만 보고 N_eff 를 다시 낼 수 있어야 하는데,
#:   `a` 가 기록에 없으면 다음 사람이 **딴 값을 가정**한다.
HE2018_SITE_DISTANCE_A = 3.0

#: 정본 MSD 적합 창 [ps] — `CLAUDE.md` §MLIP-MD · `convention_check.CANON_WINDOW` 와 같다.
#: ⛔ 리스트로 둔다: 리터럴 튜플이면 규약 검사기가 창 대입으로 읽는다.
CANON_FIT_WINDOW_PS = [2.0, 50.0]


def he2018_neff(n_li, msd_max_a2, a=HE2018_SITE_DISTANCE_A):
    """He 2018 식 (8) 의 유효 점프 수 `N_eff = n_Li · max(MSD) / a²`.

    ⛔⛔ **`max(MSD)` 는 궤적 전체의 최대값이다 — 적합 창끝 값이 아니다.**
    2026-09-22 회신 BT 에서 내가 정확히 그 둘을 헷갈렸다: C1·C2 게이트의 문턱
    (창끝 50 ps 의 3 / 48.88 Å²)을 궤적 전체(400 ps) 공식에 넣어 **N_eff 를 8 배
    과소평가**했고, 거기서 "셀이 정밀도 천장 25 % 를 정한다" 는 틀린 결론을 냈다.
    그래서 `msd.json` 은 **두 값을 다른 이름으로 따로** 적는다.

    ⛔ 이 함수가 **못 하는 것**: He 식은 **lag 창을 제한한 적합**에 대해 검증된 적이
    없다. 궤적이 길어지면 정밀도가 좋아지는데 식에는 그게 안 들어간다(회신 BT §6-e).
    런 내부 오차의 정본은 **시간원점 블록 부트스트랩**이고 이 값은 **귀무모형**이다.
    """
    if not n_li or msd_max_a2 is None or msd_max_a2 <= 0:
        return None
    return float(n_li) * float(msd_max_a2) / float(a) ** 2


def li_diffusion_from_frames(frames, save_fs, fit_window_ps):
    """Cell-correct unwrap in fractional coords; MSD(Li); D from MSD=6Dt fit.

    Returns (D, t_ps, msd, extra) where extra carries the multi-time-origin curve.
    """
    syms = np.array(frames[0].get_chemical_symbols())
    li = syms == "Li"
    cell = frames[0].cell.array  # NVT -> fixed cell
    # fractional positions, wrapped
    spos = np.array([f.get_scaled_positions(wrap=True) for f in frames])  # (T,N,3)
    dspos = np.diff(spos, axis=0)
    dspos -= np.round(dspos)                       # minimum image in fractional
    spos_uw = np.concatenate([spos[:1], spos[:1] + np.cumsum(dspos, axis=0)],
                             axis=0)
    cart = spos_uw @ cell                          # (T,N,3) Cartesian, unwrapped
    ref = cart[0, li]
    disp2 = ((cart[:, li] - ref) ** 2).sum(axis=-1)  # (T, n_Li)
    msd = disp2.mean(axis=-1)                        # (T,)
    t_ps = np.arange(len(frames)) * save_fs / 1000.0

    # --- multi-time-origin companion curve (free: no extra MD, no extra disk) ------
    tau, msd_mto, norig = msd_multi_origin(cart[:, li], save_fs / 1000.0)
    lo, hi = fit_window_ps
    n_li = int(li.sum())
    # ⛔ **두 MSD 를 다른 이름으로 적는다** (회신 BT — 내가 이 둘을 헷갈려 N_eff 를
    #   8 배 과소평가했다). 이름이 같으면 다음 사람도 똑같이 헷갈린다.
    #   · msd_max_A2            = **궤적 전체** 최대 → He 2018 N_eff 용
    #   · msd_at_fit_window_end_A2 = **적합 창끝** 값 → C1·C2 게이트용
    extra = {"times_ps_mto": tau, "msd_Li_A2_mto": msd_mto, "n_origins_mto": norig,
             "n_Li": n_li,
             "msd_max_A2": float(np.max(msd)) if len(msd) else None,
             "site_distance_A": HE2018_SITE_DISTANCE_A,
             "site_distance_source":
                 "msd_diffusive_check.D_HOP_A 와 같은 규약 (이웃 Li 자리 간격)",
             "n_eff_he2018": he2018_neff(n_li, float(np.max(msd)) if len(msd) else None),
             "n_eff_note":
                 "He 2018 식 (8). **궤적 전체 max(MSD)** 로 냈다 — 창끝 값이 아니다. "
                 "⛔ He 식은 lag 창을 제한한 적합에 대해 **검증되지 않았다**(회신 BT §6-e); "
                 "런 내부 오차의 정본은 시간원점 블록 부트스트랩이고 이 값은 귀무모형이다."}
    if tau:
        mm = [(a, b) for a, b in zip(tau, msd_mto) if lo <= a <= hi]
        if len(mm) >= 3:
            s = np.polyfit([p[0] for p in mm], [p[1] for p in mm], 1)[0]
            extra["D_Li_cm2_s_mto"] = float(s / 6.0 * 1e-4)

    m = (t_ps >= lo) & (t_ps <= hi)
    if m.sum() < 3:
        # ⛔ **'못 구함' 과 '없음' 을 가른다** — 키를 빼면 다음 사람이 0 으로 읽는다.
        extra["msd_at_fit_window_end_A2"] = None
        extra["msd_at_fit_window_end_why"] = (
            f"적합 창 [{lo}, {hi}] ps 안에 점이 {int(m.sum())} 개뿐이라 안 구했다 "
            "(구했는데 0 인 것이 아니다)")
        return None, t_ps.tolist(), msd.tolist(), extra
    extra["msd_at_fit_window_end_A2"] = float(msd[m][-1])   # C1·C2 게이트가 보는 값
    slope = np.polyfit(t_ps[m], msd[m], 1)[0]        # Å²/ps
    D = slope / 6.0 * 1e-4                            # Å²/ps -> cm²/s
    return float(D), t_ps.tolist(), msd.tolist(), extra


def anneal_relax_config(atoms, calc, anneal_T, anneal_ps, dt_fs, friction, fmax, seed):
    """Prepare a disordered (label-swapped) config for MD: ANNEAL the Li sublattice at
    anneal_T so Li redistributes around the new anion arrangement, keep the lowest-E
    snapshot, then RELAX (FIRE) to a real local minimum. Without this, a Br/Cl label
    forced onto a small S2- site stays metastable -> unphysical over-diffusion in MD
    (sigma_300K blew up to ~70 mS/cm, 2026-07-27). Returns (relaxed_atoms, E0, E_relaxed).
    Anions are heavy -> stay put; only Li hops + local anion settling occur."""
    a = atoms.copy(); a.calc = calc
    E0 = float(a.get_potential_energy())
    MaxwellBoltzmannDistribution(a, temperature_K=anneal_T, rng=np.random.default_rng(seed))
    md = Langevin(a, dt_fs * units.fs, temperature_K=anneal_T, friction=friction,
                  rng=np.random.default_rng(seed + 7919), logfile=None)   # ★ P1-3
    best = {"E": E0, "at": a.copy()}

    def _track(a=a, best=best):
        e = float(a.get_potential_energy())
        if e < best["E"]:
            best["E"] = e; best["at"] = a.copy()
    md.attach(_track, interval=max(1, int(50.0 / dt_fs)))   # sample ~every 50 fs
    md.run(int(anneal_ps * 1000 / dt_fs))
    r = best["at"]; r.calc = calc
    FIRE(r, logfile=None).run(fmax=fmax, steps=400)
    return r, E0, float(r.get_potential_energy())


def run_md(atoms, calc, T, equilib_ps, prod_ps, dt_fs, friction, save_fs,
           out_dir, fit_window_ps, seed, save_traj=False):
    out_dir.mkdir(parents=True, exist_ok=True)
    # resume-safe: 완료된 (config,T)는 msd.json 있으면 재계산 없이 그대로 사용
    mj = out_dir / "msd.json"
    if mj.exists():
        try:
            d = json.loads(mj.read_text())
            if d.get("D_Li_cm2_s") is not None:
                print(f"    [resume] {out_dir.name} msd.json 있음 -> skip "
                      f"(D={d['D_Li_cm2_s']:.3e})")
                return float(d["D_Li_cm2_s"])
        except Exception:
            pass
    atoms = atoms.copy()
    atoms.calc = calc
    rng_seed = seed
    # ⛔⛔ 2026-08-11 자체검토 P1-3 — 옛 코드는 아래 Langevin 에 rng 를 안 넘겼다.
    #   ASE 는 rng=None 이면 **전역 np.random** 을 쓰는데 이 드라이버는 전역을 seed 하지
    #   않는다(default_rng 는 전역을 안 건드린다). 즉 --seed 가 초기속도·disorder 만
    #   고정하고 **thermostat 잡음은 매 실행 달랐다** → 궤적이 재현되지 않았다.
    #   ⚠ 파급: kb/open_items.md 의 "comp1 s2 **같은 시드**, 200 → 1600 ps" 비교는
    #     통제된 비교가 아니었다. 같은 시드라도 앞 50 ps 가 같을 수 없으므로
    #     β 0.64 → 0.37 을 "시간을 늘리면 나빠진다" 의 근거로 쓸 수 없다 — 재검토 대상.
    MaxwellBoltzmannDistribution(atoms, temperature_K=T, rng=np.random.default_rng(rng_seed))
    dt = dt_fs * units.fs
    md = Langevin(atoms, dt, temperature_K=T, friction=friction,
                  rng=np.random.default_rng(rng_seed),   # ★ P1-3 — 없으면 전역 RNG
                  logfile=str(out_dir / "md.log"))
    md.run(int(equilib_ps * 1000 / dt_fs))
    save_int = max(1, int(save_fs / dt_fs))
    frames = []
    # ⭐⭐ 2026-08-27 — **궤적을 진행 중에 쓴다** (Codex 회신 G 권고 ①).
    #   옛 판은 frames 를 메모리에만 쌓고 `write(traj.xyz)` 를 **끝에 한 번** 했다. 두 가지가 깨졌다:
    #     (a) 진행 중 누적 prefix(100/200/400 ps) 분석이 **원리적으로 불가능**했다 —
    #         디스크에 아무것도 없으니 D_inc plateau 를 보고 조기 종료할 수가 없다.
    #         800 ps 런에서 이건 곧 "20시간 넘게 더 돌지 말지" 를 못 정한다는 뜻이다.
    #     (b) 45시간짜리가 죽으면 **궤적과 MSD 가 통째로** 날아간다. md.log 는 ASE
    #         MDLogger 라 위치가 없어 아무것도 복구 못 한다.
    #   → 스냅샷마다 append 한다. 메모리 목록은 그대로 유지해 MSD 계산 경로를 안 바꾼다
    #     (기존 D 값이 그대로 재현돼야 한다 — 아래 ⚠ 규약).
    if save_traj:
        _trj = out_dir / "traj.xyz"
        _trj.unlink(missing_ok=True)          # resume 시 옛 프레임에 이어붙지 않게

        def _snap():
            a = atoms.copy()
            frames.append(a)
            # ⚠ append=True 는 프레임마다 열고 닫는다. save_fs 100 fs 면 8050 프레임 =
            #   45시간에 걸쳐 20초당 한 번이라 비용이 무시할 만하다.
            write(str(_trj), a, append=True)
        md.attach(_snap, interval=save_int)
    else:
        md.attach(lambda: frames.append(atoms.copy()), interval=save_int)
    md.run(int(prod_ps * 1000 / dt_fs))
    D, t_ps, msd, extra = li_diffusion_from_frames(frames, save_fs, fit_window_ps)
    # ⚠ D_Li_cm2_s / times_ps / msd_Li_A2 의 정의는 **바꾸지 않는다** — 이미 나간 값들이
    #   그대로 재현돼야 한다. 다중 시간원점 곡선은 옆에 덧붙이기만 한다(창 감사용).
    # ⚠ 2026-08-11 — traj 를 **msd.json 보다 먼저** 쓴다. 옛 순서에서는 그 사이에 죽으면
    #   resume 이 msd.json 을 보고 건너뛰어 **traj 가 영영 안 생겼다** — --save_traj 를
    #   넣은 목적(소급 MTO·홉 통계 복구)이 정확히 그 상황에서 깨진다.
    if save_traj:
        # 궤적은 위에서 **이미 증분으로 다 썼다** — 여기서 다시 쓰지 않는다.
        # ⚠ 옛 판의 `write(traj.xyz, frames)` 를 남겨두면 같은 파일을 통째로 덮어써서
        #   증분 기록의 의미가 사라진다(그리고 8050 프레임을 한 번 더 직렬화한다).
        # sidecar meta 는 그대로 — downstream 도구가 save_fs 를 자동으로 읽는다.
        (out_dir / "aimd_results.json").write_text(json.dumps(
            {"T_K": T, "save_fs": save_fs, "n_frames": len(frames),
             "prod_ps": prod_ps, "dt_fs": dt_fs}, indent=2))
    (out_dir / "msd.json").write_text(json.dumps(
        {"T_K": T, "D_Li_cm2_s": D, "times_ps": t_ps, "msd_Li_A2": msd,
         "fit_window_ps": list(fit_window_ps), **extra}, indent=2))
    return D


def arrhenius(Ts, Ds):
    Ts, Ds = np.asarray(Ts, float), np.asarray(Ds, float)
    m = Ds > 0
    if m.sum() < 2:
        return None
    slope, intc = np.polyfit(1.0 / Ts[m], np.log(Ds[m]), 1)
    Ea = -slope * kB_eV
    D0 = float(np.exp(intc))
    D300 = D0 * np.exp(-Ea / (kB_eV * 300.0))
    return {"Ea_eV": float(Ea), "D0_cm2_s": D0,
            "D_300K_cm2_s": float(D300),
            "points": [{"T_K": float(t), "D_cm2_s": float(d)}
                       for t, d in zip(Ts[m], Ds[m])]}


def selftest():
    """He 2018 N_eff 기록 경로 — **음성 경로가 본체다** (2026-09-22 신설).

    왜 필요한가: 회신 BT 에서 내가 **적합 창끝 MSD 를 궤적 전체 공식에 넣어** N_eff 를
    8 배 과소평가했다. 코드는 그 계산을 안 했지만(그래서 실행에는 영향이 없었다),
    **`msd.json` 이 두 값을 구분해 적지 않으면 다음 사람이 같은 실수를 한다.**
    그래서 이 시험의 핵심은 *"두 값이 다른 이름으로, 실제로 다르게 적히는가"* 다.

    ⛔ 이 시험이 **못 하는 것**: He 식이 이 계에서 **맞는지**는 안 본다 (유리는 He 의
    적합 대상이 아니다 — 회신 BT §6-d). 기록이 맞는지만 본다.
    """
    import numpy as _np
    from ase import Atoms as _Atoms
    ok = [0, 0]

    def chk(name, cond):
        print(("  ⭕ " if cond else "  ⛔ ") + name)
        ok[0 if cond else 1] += 1

    # ── he2018_neff — 양성 + 음성 ────────────────────────────────────────
    chk("양성: N_eff = n_Li·max(MSD)/a²  (48 · 24 / 9 = 128)",
        abs(he2018_neff(48, 24.0) - 128.0) < 1e-9)
    chk("양성: a 를 바꾸면 제곱으로 들어간다 (a=6 이면 1/4)",
        abs(he2018_neff(48, 24.0, a=6.0) - 32.0) < 1e-9)
    chk("⛔음성: max(MSD) 가 None 이면 **None** 이다 (0 이 아니다 — 0 이면 RSD 가 발산한다)",
        he2018_neff(48, None) is None)
    chk("⛔음성: max(MSD) 가 0 이어도 None (자리 이탈 0 은 '쟀는데 0' 이 아니라 '못 잰 것')",
        he2018_neff(48, 0.0) is None)
    chk("⛔음성: n_Li 가 0 이면 None (Li 없는 계를 조용히 통과시키지 않는다)",
        he2018_neff(0, 24.0) is None)

    # ── 기록 경로 — **두 MSD 가 다르게 적히는가** ─────────────────────────
    #   합성 궤적: Li 1개가 x 로 등속 이동 ⇒ MSD = (v t)², 창끝과 전체가 **다르다**
    cell = _np.eye(3) * 100.0                  # 감김 없게 큰 셀
    nt, v, dt = 101, 0.5, 1.0                  # 100 ps · 0.5 Å/ps · save 1000 fs
    frames = [_Atoms("Li", positions=[[v * i * dt, 0, 0]], cell=cell, pbc=True)
              for i in range(nt)]
    D, t_ps, msd, ex = li_diffusion_from_frames(frames, save_fs=1000.0,
                                                fit_window_ps=(2.0, 50.0))
    chk("양성: 궤적 전체 max(MSD) 를 적는다 ((0.5·100)² = 2500)",
        ex["msd_max_A2"] is not None and abs(ex["msd_max_A2"] - 2500.0) < 1e-6)
    chk("양성: 적합 창끝 MSD 를 **따로** 적는다 ((0.5·50)² = 625)",
        abs(ex["msd_at_fit_window_end_A2"] - 625.0) < 1e-6)
    chk("⛔음성(핵심): **두 값이 실제로 다르다** — 같으면 구분이 무의미하다 (4 배)",
        abs(ex["msd_max_A2"] / ex["msd_at_fit_window_end_A2"] - 4.0) < 1e-6)
    chk("⛔음성: N_eff 는 **궤적 전체** 값으로 낸다 (창끝으로 내면 1/4 이 된다)",
        abs(ex["n_eff_he2018"] - he2018_neff(1, 2500.0)) < 1e-6)
    chk("양성: a 를 기록에 박는다 (없으면 다음 사람이 딴 값을 가정한다)",
        ex["site_distance_A"] == HE2018_SITE_DISTANCE_A and ex.get("site_distance_source"))
    chk("양성: He 식의 **미검증 범위**를 기록에 같이 적는다",
        "검증되지 않았다" in ex.get("n_eff_note", ""))

    # ── 창에 점이 모자랄 때 — '못 구함' 과 '없음' 을 가른다 ────────────────
    #   ⚠ 창을 엉뚱한 값으로 주지 **않는다** — `convention_check` 가 리터럴 (100,200) 을
    #     정당하게 잡는다(2026-09-22 실측). **정본 창 (2,50) 을 그대로 쓰고 궤적을 짧게**
    #     해서 같은 경로를 탄다. 그게 실제 생산 조건과도 같다.
    D2, _, _, ex2 = li_diffusion_from_frames(frames[:3], save_fs=1000.0,
                                             fit_window_ps=CANON_FIT_WINDOW_PS)
    chk("⛔음성: 정본 창에 점이 모자라면 D 는 None (창을 바꾼 게 아니다)",
        D2 is None)
    chk("⛔음성: 창끝 MSD 를 **None 으로 명시**한다 (키를 빼면 0 으로 읽힌다)",
        "msd_at_fit_window_end_A2" in ex2 and ex2["msd_at_fit_window_end_A2"] is None)
    chk("⛔음성: **왜 못 구했는지**를 같이 적는다 ('구했는데 0' 과 구분)",
        "안 구했다" in ex2.get("msd_at_fit_window_end_why", ""))
    chk("⛔음성: 그래도 **N_eff 는 살아 있다** — 창과 무관한 양이다",
        ex2.get("msd_max_A2") is not None and ex2.get("n_eff_he2018") is not None)

    _k1_selftest(lambda name, cond: chk(name, cond))     # K1 (우주 α(T)) NPT 경로 — 조화 상자 계산기 · UMA 없이

    print(f"\n  selftest {ok[0]}/{ok[0]+ok[1]} 통과")
    return 1 if ok[1] else 0


# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# K1 — 우주 K1 α(T) 의 NPT 경로 (2026-12-01 · 결과 전 · 카드 db/properties/space_k1_lpscl_alpha_T_estimand_2026_12_01.json)
# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════════
#  카드 §4 G0: 'NPT 경로는 기존 드라이버 … 에 --ensemble npt_mtk_iso (C4 용 npt_mtk_full) 를 더한다'. 여기는 **UMA 를 도는
#  쪽** 만 있다 — 계획 (봉인 순서 · 멈춤 순서 · 상한) · 환경 지문 대조 · 판독 · 게이트는 tools/space/k1_alpha.py (UMA 없이 돈다).
#  옛 경로 (Langevin NVT · MSD · 아레니우스) 는 바이트 하나 안 바뀐다 — K1 은 --k1 로만 들어온다.
#
#  하위 명령 (--k1 …)
#    queue    봉인 순서대로 다음 잡들을 돈다 (0 단계 G1 EOS · G9 포논 · G-mode NVT · 담금질 · 파일럿 · G-mode 판독 · 주 런 …) —
#             잡마다 시작 전: 결정 누락 (G1 통과 · 버림 · t_prod · 모드 · C2 부피) 이면 멈춤 · 누적 + 견적 > 상한이면 k1_stop.json
#             쓰고 멈춤 · 외부 잡 (G8 DFT) 이면 멈춤. MD 가 끝나면 G2 (k1_alpha.summarize_run) — 떨어지면 새 속도 시드로 바로 한 번
#             (Q7) · 두 번이면 결측. 연장 결정 (extend_to_ps) 이 있으면 끝난 런을 이어 돈다.
#    run      한 잡만 (봉인 순서에서 앞선 잡이 다 끝났을 때만 · --ensemble 이 계획과 같을 때만)
#  잡 시작 때마다: ASE MTK 클래스 확인 (없으면 거부) · 환경 지문 (UMA 체크포인트 sha256 · ASE · PyTorch · CUDA · NVIDIA 드라이버 ·
#  이 드라이버 sha256 · k1 모듈 sha256 · 호스트 · GPU) 을 첫 잡 기준 (<root>/k1_env_reference.json) 과 대조 — 다르면 거부.
#
#  ⛔ K1 경로가 못 하는 것
#    · Berendsen · Langevin-NPT · 다른 바로스탯을 고를 수 없다 (카드 §3 ①) — 앙상블은 npt_mtk_iso · npt_mtk_full · langevin_nvt 뿐.
#    · turbo 를 요청했는데 안 걸리면 기본 모드로 **내려가지 않는다** (옛 경로와 다르다) — K1 은 한 모드라 멈춘다.
#    · 이어 돌리기 (연장) 는 위치 · 운동량 · 셀만 잇는다 — Nosé–Hoover 사슬 · 바로스탯 운동량은 0 에서 다시 시작한다 (Q20).
#    · 비용 (GPU-h) 은 벽시계 × --k1_gpu_share 다 — 공유 점유를 재지 못한다 (카드 §4c 셈법 · 기본 1.0 = 보수).
#    · G8 DFT 단일점 · QE 는 돌리지 않는다 (tools/doping/run_force_check_scf.sh · 끝나면 k1_alpha.py ledger-add).
#    · 판독하지 않는다 — G2 는 재시도 결정에만 쓰고 ⟨V⟩ · α 를 찍지 않는다 (화면에 부피 요약 없음 · 결과 전 규율).
K1_ENSEMBLES = ("langevin_nvt", "npt_mtk_iso", "npt_mtk_full")
K1_V0_XYZ = Path(__file__).resolve().parents[2] / "db/structures/comp1_V0_k444.xyz"
K1_MAX_REDRAW = 5
_K1_MOD = None


def _k1():
    """tools/space/k1_alpha.py (계획 · 지문 · 판독) — 같은 저장소의 다른 폴더."""
    global _K1_MOD
    if _K1_MOD is None:
        p = str(Path(__file__).resolve().parents[2] / "tools" / "space")
        if p not in sys.path:
            sys.path.insert(0, p)
        import k1_alpha as _m
        _K1_MOD = _m
    return _K1_MOD


def k1_make_calc(kind, atoms=None, device="cuda", mode="default"):
    """K1 계산기. uma = uma-s-1p1 · omat (turbo 실패 시 멈춤 — 내려가지 않는다). harmonic · lj = selftest 용 (물리 아님)."""
    if kind == "uma":
        from fairchem.core import pretrained_mlip
        from fairchem.core.calculate.ase_calculator import FAIRChemCalculator
        kw = {"inference_settings": "turbo"} if mode == "turbo" else {}
        pu = pretrained_mlip.get_predict_unit("uma-s-1p1", device=device, **kw)
        c = FAIRChemCalculator(pu, task_name="omat")
        c._k1_mode = mode
        return c
    if kind == "harmonic":
        return _k1().harmonic_box_calc(atoms.get_scaled_positions(), np.full(len(atoms), 3.0), 25.0, atoms.get_volume())
    if kind == "lj":
        from ase.calculators.lj import LennardJones
        return LennardJones(sigma=2.3, epsilon=0.02, rc=6.0, smooth=True)
    raise _k1().RefuseStart(f"K1 계산기 {kind!r} 는 없다 (uma · harmonic · lj)")


def k1_dynamics(atoms, spec, seed):
    """앙상블 → ASE 동역학. 등방 MTK (IsotropicMTKNPT) · 전체 셀 MTK (MTKNPT) · Langevin NVT (관례 friction). 그 밖은 거부."""
    k1 = _k1()
    iso_cls, full_cls = k1.require_mtk()
    ens, T = spec["ensemble"], float(spec["T_K"])
    dt = float(spec["dt_fs"]) * units.fs
    if ens in ("npt_mtk_iso", "npt_mtk_full"):
        cls = iso_cls if ens == "npt_mtk_iso" else full_cls
        dyn = cls(atoms, dt, temperature_K=T, pressure_au=float(spec["P_ext_GPa"]) * units.GPa,
                  tdamp=float(spec["tdamp_fs"]) * units.fs, pdamp=float(spec["pdamp_fs"]) * units.fs,
                  tchain=int(spec["tchain"]), pchain=int(spec["pchain"]))
        info = {"tdamp_fs": spec["tdamp_fs"], "pdamp_fs": spec["pdamp_fs"], "tchain": spec["tchain"], "pchain": spec["pchain"],
                "tloop": 1, "ploop": 1, "P_ext_GPa": spec["P_ext_GPa"], "pressure_controlled": "total (kinetic included)"}
    elif ens == "langevin_nvt":
        dyn = Langevin(atoms, dt, temperature_K=T, friction=float(spec["friction"]), fixcm=True,
                       rng=np.random.default_rng([int(seed), 1]))
        info = {"friction": spec["friction"], "fixcm": True, "noise_seed": [int(seed), 1]}
    else:
        raise k1.RefuseStart(f"앙상블 {ens!r} 는 K1 에 없다 (npt_mtk_iso · npt_mtk_full · langevin_nvt · Berendsen 금지)")
    info.update({"class": type(dyn).__name__, "module": type(dyn).__module__})
    return dyn, info


class K1Thermo:
    """thermo.csv — 10 fs 마다: V · 총압 (운동 항 포함 = 바로스탯이 조절하는 양) · 퍼텐셜 (virial) 압 · T · 원소별 운동 온도 ·
    E_pot · E_kin · 확장 해밀토니안 · 총 응력 6 성분 · 편차 응력 6 성분 · 셀 길이 · 각. 단계 (eq · prod) 를 줄마다 적는다."""

    def __init__(self, atoms, dyn, path, eq_steps, dt_fs, step0=0, skip_first=False):
        self.a, self.dyn, self.eq, self.dt, self.step0, self.skip = atoms, dyn, eq_steps, dt_fs, step0, skip_first
        sy = atoms.get_chemical_symbols()
        self.el = sorted(set(sy))
        self.idx = {e: np.array([i for i, s in enumerate(sy) if s == e]) for e in self.el}
        self.m = atoms.get_masses()
        self.cols = (["step", "t_ps", "phase", "V_A3", "P_total_GPa", "P_pot_GPa", "T_K"] + [f"T_{e}" for e in self.el]
                     + ["E_pot_eV", "E_kin_eV", "E_cons_eV", "s_xx", "s_yy", "s_zz", "s_yz", "s_xz", "s_xy",
                        "sdev_xx", "sdev_yy", "sdev_zz", "sdev_yz", "sdev_xz", "sdev_xy",
                        "a_A", "b_A", "c_A", "alpha_deg", "beta_deg", "gamma_deg"])
        new = not Path(path).exists()
        self.f = open(path, "a")
        if new:
            self.f.write(",".join(self.cols) + "\n")
        self.n = 0

    def __call__(self):
        if self.skip and self.dyn.nsteps == 0:
            return
        k1, a = _k1(), self.a
        n = self.step0 + self.dyn.nsteps
        V = a.get_volume()
        sp = np.asarray(a.get_stress(voigt=False, include_ideal_gas=False), float)
        p = a.get_momenta()
        st = sp - (p.T @ (p / self.m[:, None])) / V
        G = k1.EV_A3_TO_GPA
        ke = (p ** 2).sum(1) / (2.0 * self.m)
        T = 2.0 * ke.sum() / (3.0 * len(a) * kB_eV)
        Te = [2.0 * ke[self.idx[e]].sum() / (3.0 * len(self.idx[e]) * kB_eV) for e in self.el]
        try:
            ec = float(self.dyn.get_conserved_energy())
        except Exception:
            ec = float("nan")
        dev = st - np.trace(st) / 3.0 * np.eye(3)
        cp = a.cell.cellpar()
        vo = lambda s: [s[0, 0], s[1, 1], s[2, 2], s[1, 2], s[0, 2], s[0, 1]]
        row = ([n, n * self.dt / 1000.0, "prod" if n > self.eq else "eq", V, -np.trace(st) / 3.0 * G, -np.trace(sp) / 3.0 * G, T]
               + Te + [a.get_potential_energy(), ke.sum(), ec] + [x * G for x in vo(st)] + [x * G for x in vo(dev)] + list(cp))
        self.f.write(",".join(x if isinstance(x, str) else repr(float(x)) for x in row) + "\n")
        self.n += 1
        if self.n % 200 == 0:
            self.f.flush()

    def close(self):
        self.f.flush()
        os.fsync(self.f.fileno())
        self.f.close()


class K1Frames:
    """traj.xyz — 0.5 ps 마다 좌표 · 셀 (extxyz · info step · t_ps) 를 진행 중에 덧붙인다."""

    def __init__(self, atoms, dyn, path, dt_fs, step0=0, skip_first=False):
        self.a, self.dyn, self.path, self.dt, self.step0, self.skip = atoms, dyn, str(path), dt_fs, step0, skip_first

    def __call__(self):
        if self.skip and self.dyn.nsteps == 0:
            return
        from ase import Atoms as _A
        n = self.step0 + self.dyn.nsteps
        fr = _A(numbers=self.a.numbers, positions=self.a.positions, cell=self.a.cell.array, pbc=True)
        fr.info = {"step": int(n), "t_ps": n * self.dt / 1000.0}
        write(self.path, fr, format="extxyz", append=True)


def k1_run_dir(root, run_id, attempt):
    return Path(root) / "runs" / (run_id if int(attempt) == 1 else f"{run_id}__a{int(attempt)}")


def k1_structure(root, spec):
    """런의 시작 구조 — 'v0' = comp1_V0_k444 (DFT V₀ · 계획 셀 배수) · 'config:cX' = 담금질 잡의 config.xyz. C2 는 고정 부피로 등방 스케일."""
    k1 = _k1()
    s = spec["structure"]
    if s == "v0":
        p = K1_V0_XYZ
        a = read(str(p)).repeat(tuple(spec.get("supercell") or (1, 1, 1)))
        cid = None
    elif s.startswith("config:"):
        cid = s.split(":", 1)[1]
        p = Path(root) / "configs" / cid / "config.xyz"
        if not p.exists():
            raise k1.MissingDecision(f"{spec['run_id']}: 배치 {cid} 의 config.xyz 가 없다 — 담금질 잡 먼저")
        a = read(str(p))
    else:
        raise k1.RefuseStart(f"구조 {s!r} 를 모른다")
    want = 52 * int(np.prod(spec.get("supercell") or [1, 1, 1]))
    if len(a) != want:
        raise k1.RefuseStart(f"{spec['run_id']}: 원자 {len(a)} ≠ 계획 셀 {spec.get('supercell')} 의 {want}")
    if spec.get("volume_A3"):
        f = (float(spec["volume_A3"]) / a.get_volume()) ** (1.0 / 3.0)
        a.set_cell(a.cell.array * f, scale_atoms=True)
    return a, {"path": str(p), "sha256": k1._sha256_file(p), "config_id": cid}


def k1_run_md(root, spec, calc, attempt, fp_ref_sha, gpu_share=1.0, extend=False, log=print):
    """MD 한 런 (또는 연장 한 마디). 반환 (run_dir, wall_h). 진행 중 run.json status 'running' → 끝나면 'done'."""
    k1 = _k1()
    d = k1_run_dir(root, spec["run_id"], attempt)
    seed = k1.velocity_seed(spec["run_id"], attempt)
    eq_steps = int(round(float(spec["eq_ps"]) * 1000.0 / float(spec["dt_fs"])))
    th_int = int(round(float(spec["thermo_fs"]) / float(spec["dt_fs"])))
    fr_int = int(round(float(spec["frame_ps"]) * 1000.0 / float(spec["dt_fs"])))
    t0 = time.time()
    if extend:
        rec = json.loads((d / "run.json").read_text())
        prev = rec.get("extend_in_progress")
        if prev:                                         # 지난 연장이 죽었다 — 연장 전 크기로 되돌린다 (같은 스텝을 두 번 쓰지 않게)
            for key, fn in (("thermo_bytes", "thermo.csv"), ("traj_bytes", "traj.xyz")):
                with open(d / fn, "r+b") as fh:
                    fh.truncate(int(prev[key]))
            log(f"  ⚠ {d.name}: 죽은 연장의 덧붙은 줄을 잘라 냈다 (thermo {prev['thermo_bytes']} · traj {prev['traj_bytes']} 바이트로)")
        done_ps = float(rec["spec"]["prod_ps"])
        add_ps = float(spec["prod_ps"]) - done_ps
        if add_ps <= 0:
            raise k1.RefuseStart(f"{spec['run_id']}: 연장할 길이가 없다 ({done_ps} ≥ {spec['prod_ps']})")
        atoms = read(str(d / "final_state.extxyz"))
        step0 = int(rec["last_step"])
        n_steps = int(round(add_ps * 1000.0 / float(spec["dt_fs"])))
        rec["extend_in_progress"] = {"thermo_bytes": (d / "thermo.csv").stat().st_size,
                                     "traj_bytes": (d / "traj.xyz").stat().st_size, "from_step": step0,
                                     "recovered_from_crash": bool(prev)}
    else:
        if d.exists():
            old = json.loads((d / "run.json").read_text()) if (d / "run.json").exists() else {}
            if old.get("status") == "done":
                raise k1.RefuseStart(f"{d} 가 이미 끝난 런이다 — 덮어쓰지 않는다")
            d.rename(d.parent / f"{d.name}__crashed_{k1._utc().replace(':', '')}")
        d.mkdir(parents=True)
        atoms, cfg = k1_structure(root, spec)
        write(str(d / "start.xyz"), atoms, format="extxyz")
        MaxwellBoltzmannDistribution(atoms, temperature_K=float(spec["T_K"]), rng=np.random.default_rng(seed))
        Stationary(atoms)
        step0 = 0
        n_steps = eq_steps + int(round(float(spec["prod_ps"]) * 1000.0 / float(spec["dt_fs"])))
        rec = {"schema": "k1_run/v1", "run_id": spec["run_id"], "attempt": int(attempt), "spec": spec,
               "plan_sealed_sha256": spec["plan_sealed_sha256"], "velocity_seed": seed, "config": cfg,
               "fingerprint_sha256": fp_ref_sha, "segments": []}
    atoms.calc = calc
    dyn, info = k1_dynamics(atoms, spec, seed)
    rec.update({"dynamics": info, "status": "running", "fingerprint": _K1_FP})
    (d / "run.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1, default=str))
    th = K1Thermo(atoms, dyn, d / "thermo.csv", eq_steps, float(spec["dt_fs"]), step0=step0, skip_first=extend)
    dyn.attach(th, interval=th_int)
    dyn.attach(K1Frames(atoms, dyn, d / "traj.xyz", float(spec["dt_fs"]), step0=step0, skip_first=extend), interval=fr_int)
    log(f"  [{spec['run_id']} a{attempt}] {'연장 ' if extend else ''}{n_steps} 스텝 · {info['class']} · {len(atoms)} 원자 "
        f"· T {spec['T_K']} K · seed {seed}", flush=True)
    dyn.run(n_steps)
    th.close()
    write(str(d / "final_state.extxyz"), atoms, format="extxyz")
    wall_h = (time.time() - t0) / 3600.0
    rec["segments"].append({"steps": n_steps, "step0": step0, "wall_h": wall_h, "gpu_share": gpu_share, "utc_end": k1._utc(),
                            "restart_note": ("위치 · 운동량 · 셀 승계 · 열욕/바로스탯 사슬 변수는 0 에서 (Q20)" if extend else None)})
    rec["last_step"] = step0 + n_steps
    rec.pop("extend_in_progress", None)
    rec["status"] = "done"
    rec["spec"] = spec
    sim_ps = sum(s_["steps"] for s_ in rec["segments"]) * float(spec["dt_fs"]) / 1000.0
    tot_h = sum(s_["wall_h"] for s_ in rec["segments"])
    rec["throughput_ps_per_h"] = sim_ps * (float(spec["dt_fs"]) / k1.DT_FS) / tot_h if tot_h > 0 else None
    rec["thermo_sha256"] = k1._sha256_file(d / "thermo.csv")
    rec["traj_sha256"] = k1._sha256_file(d / "traj.xyz")
    (d / "run.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1, default=str))
    return d, wall_h


def k1_anion_msd(a0, a1):
    """두 구조 사이 음이온 MSD (골격 COM 을 뺀 · 분율 MIC) — 담금질 뒤 검사."""
    k1 = _k1()
    sym = np.array(a0.get_chemical_symbols())
    pos = np.array([a0.get_positions(), a1.get_positions()])
    cells = np.array([a0.cell.array, a1.cell.array])
    disp, _ = k1.framework_disp(sym, pos, cells)
    an = np.isin(sym, k1.ANIONS)
    return float((disp[1, an] ** 2).sum(-1).mean())


def k1_job_anneal(root, spec, calc_factory, log=print):
    """§1b 배열_층 — 600 K · 50 ps Langevin NVT (DFT V₀ × 셀 고정 · friction 0.02 · 담금질 시드 c) → 셀 고정 FIRE (fmax 0.03) =
    anneal_relax_config. 검사: PS₄ 1.000 · 음이온 MSD < 1 Å² · FIRE 수렴 — 못 지나면 시드 c + 1000·k 로 다시 (Q18 · 수를 적는다)."""
    k1 = _k1()
    cid = spec["config_id"]
    out = Path(root) / "configs" / cid
    out.mkdir(parents=True, exist_ok=True)
    if (out / "config.xyz").exists():
        raise k1.RefuseStart(f"{out}/config.xyz 가 이미 있다 — 덮어쓰지 않는다 (짝 설계)")
    base = read(str(K1_V0_XYZ)).repeat(tuple(spec["supercell"]))
    swaps = []
    if float(spec.get("d_disorder", 0.0)) > 0:
        free_S, cl_idx = identify_free_anions(base)
        n_sites = len(free_S) + len(cl_idx)
        n_sw = min(int(round(float(spec["d_disorder"]) * n_sites / 2.0)), min(len(free_S), len(cl_idx)))
        base, swaps = make_disordered(base, n_sw, free_S, cl_idx, np.random.default_rng(k1.velocity_seed(spec["run_id"] + "|swap")))
    seed0 = {"c3x3": 33, "c6": 6}.get(cid, int(cid[1:]) if cid[1:].isdigit() else None)
    if seed0 is None:
        raise k1.RefuseStart(f"배치 {cid} 의 담금질 시드 규칙이 없다")
    tries = []
    for k in range(K1_MAX_REDRAW):
        seed = seed0 + 1000 * k
        calc = calc_factory(base)
        r, E0, E1 = anneal_relax_config(base, calc, float(spec["anneal_T"]), float(spec["anneal_ps"]), 2.0, k1.FRICTION,
                                        float(spec["fmax"]), seed)
        fm = float(np.abs(r.get_forces()).max())
        extra = 0
        if fm > float(spec["fmax"]):
            opt = FIRE(r, logfile=None)
            opt.run(fmax=float(spec["fmax"]), steps=2000)
            extra = int(opt.nsteps)
            fm = float(np.abs(r.get_forces()).max())
        sym = np.array(r.get_chemical_symbols())
        ps4 = k1.ps4_fraction(sym, r.get_positions()[None], r.cell.array[None])
        msd = k1_anion_msd(base, r)
        ok = ps4 == 1.0 and msd < k1.G2["anion_msd_A2"] and fm <= float(spec["fmax"])
        tries.append({"seed": seed, "E_before_eV": E0, "E_after_eV": E1, "fmax_eV_A": fm, "extra_fire_steps": extra,
                      "ps4_fraction": ps4, "anion_msd_A2": msd, "pass": bool(ok)})
        if ok:
            break
    rec = {"config_id": cid, "spec": spec, "tries": tries, "n_redraws": len(tries) - 1, "swaps": swaps,
           "source_structure": str(K1_V0_XYZ), "source_sha256": k1._sha256_file(K1_V0_XYZ), "utc": k1._utc()}
    (out / "prepare.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1, default=float))
    if not tries[-1]["pass"]:
        raise k1.RefuseStart(f"배치 {cid}: {K1_MAX_REDRAW} 번 다시 뽑아도 검사를 못 지났다 — 카드 개정 (prepare.json)")
    write(str(out / "config.xyz"), r, format="extxyz")
    return rec


def k1_job_eos(root, spec, calc, base=None, log=print):
    """G1 — comp1_V0_k444 를 원장 8 부피 (eos.json comp1_v3 data_source) 로 등방 스케일 · 셀 고정 FIRE (Q16) → eos_points.json."""
    k1 = _k1()
    scales, _ = k1.eos_scales_from_ledger()
    base = read(str(K1_V0_XYZ)) if base is None else base
    fmax = float(k1.OPEN_CHOICES["Q16_g1_relax_fmax"]["value"])
    pts = []
    for s in scales:
        a = base.copy()
        a.set_cell(base.cell.array * s ** (1.0 / 3.0), scale_atoms=True)
        a.calc = calc
        FIRE(a, logfile=None).run(fmax=fmax, steps=3000)
        fm = float(np.abs(a.get_forces()).max())
        pts.append({"scale": s, "V_A3": float(a.get_volume()), "E_eV": float(a.get_potential_energy()), "fmax_eV_A": fm,
                    "converged": bool(fm <= fmax)})
    out = Path(root) / "g1"
    out.mkdir(parents=True, exist_ok=True)
    rec = {"points": pts, "fmax_target": fmax, "fingerprint": _K1_FP, "utc": k1._utc()}
    (out / "eos_points.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1))
    return rec


def k1_job_phonons(root, spec, calc, base=None, supercell=(2, 2, 2), log=print):
    """G9 — V₀ × {0.99, 1.00, 1.01} 에서 셀 고정 이온 이완 (Q11) → ase.phonons 유한 변위 (2×2×2) → D(q) (질량 가중 · 같은 2×2×2 의
    맞는 q 8 개) → phonons.npz. R(T) 는 k1_alpha.py g9 가 낸다."""
    from ase.phonons import Phonons
    k1 = _k1()
    ch = k1.OPEN_CHOICES["Q11_g9_volume_and_relax"]["value"]
    base = read(str(K1_V0_XYZ)) if base is None else base
    out = Path(root) / "g9"
    out.mkdir(parents=True, exist_ok=True)
    qs = [np.array(q, float) * 0.5 for q in itertools.product((0, 1), repeat=3)]
    D, vol, rel = {}, {}, {}
    for s in k1.G9["vol_scales"]:
        a = base.copy()
        a.set_cell(base.cell.array * s ** (1.0 / 3.0), scale_atoms=True)
        a.calc = calc
        FIRE(a, logfile=None).run(fmax=float(ch["fmax_eV_A"]), steps=5000)
        fm = float(np.abs(a.get_forces()).max())
        if fm > float(ch["fmax_eV_A"]):
            raise k1.RefuseStart(f"G9: V × {s} 이완이 {ch['fmax_eV_A']} eV/Å 에 수렴하지 않았다 ({fm:.4f})")
        ph = Phonons(a, calc, supercell=tuple(supercell), delta=float(ch["delta_A"]), name=str(out / f"ph_{s:.2f}"))
        ph.run()
        ph.read(acoustic=True)
        D[s] = np.array([ph.compute_dynamical_matrix(q, ph.D_N) for q in qs])
        vol[s], rel[s] = float(a.get_volume()), fm
    sc = k1.G9["vol_scales"]
    np.savez(out / "phonons.npz", D_minus=D[sc[0]], D0=D[sc[1]], D_plus=D[sc[2]], q=np.array(qs), V0=vol[sc[1]],
             symbols=np.array(base.get_chemical_symbols()))
    rec = {"volumes_A3": {str(k): v for k, v in vol.items()}, "fmax_after_relax": {str(k): v for k, v in rel.items()},
           "supercell": list(supercell), "delta_A": ch["delta_A"], "fingerprint": _K1_FP, "utc": k1._utc()}
    (out / "phonons.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1))
    return rec


def k1_job_gmode(root, plan, calc_default, calc_turbo, log=print):
    """G-mode — G-mode NVT 세 런 (253.15 · 293.15 · 333.15 K · 카드 개정 4 FD Q5) 과 파일럿 (Q12: 333.15 K) 의 생산 프레임 각 10
    (고르게) 에서 같은 좌표의 turbo − default 퍼텐셜 압력 차만 적는다 (P · V 는 적지 않는다) → gmode_eval.json.
    묶음 → 런 표는 k1_alpha.GMODE_SOURCES 하나에서 온다 (판독 gmode_decide 와 같은 표 · 여기서 다시 적지 않는다)."""
    from ase.io import iread
    k1 = _k1()
    src = dict(k1.GMODE_SOURCES)
    rows, shas = [], {}
    for g, rid in src.items():
        d = k1_run_dir(root, rid, 1)
        rec = json.loads((d / "run.json").read_text())
        eq = int(round(float(rec["spec"]["eq_ps"]) * 1000.0 / float(rec["spec"]["dt_fs"])))
        frs = [x for x in iread(str(d / "traj.xyz"), index=":") if int(x.info.get("step", -1)) >= eq]
        pick = np.unique(np.linspace(0, len(frs) - 1, k1.GMODE["n_frames_each"]).round().astype(int))
        if len(pick) != k1.GMODE["n_frames_each"]:
            raise k1.RefuseStart(f"G-mode: {rid} 생산 프레임이 {len(frs)} 개라 10 개를 못 고른다")
        for i, j in enumerate(pick):
            a = frs[int(j)]
            ps = []
            for c in (calc_turbo, calc_default):
                a.calc = c
                ps.append(-float(np.mean(a.get_stress(voigt=True, include_ideal_gas=False)[:3])) * k1.EV_A3_TO_GPA)
            rows.append({"group": g, "frame": i, "dP_mode_GPa": ps[0] - ps[1]})
        shas[rid] = k1._sha256_file(d / "traj.xyz")
    out = Path(root) / "gmode"
    out.mkdir(parents=True, exist_ok=True)
    (out / "gmode_eval.json").write_text(json.dumps({"rows": rows, "traj_sha256": shas, "fingerprint": _K1_FP,
                                                     "utc": k1._utc()}, ensure_ascii=False, indent=1))
    return rows


_K1_FP = None


def k1_note_crashes(root, log=print):
    """run.json 이 'running' 인 폴더 = 드라이버가 죽은 시도 → 장부에 'crashed' (비용만 · 시도로 세지 않음) 를 적는다."""
    k1 = _k1()
    for rj in sorted(Path(root).glob("runs/*/run.json")):
        rec = json.loads(rj.read_text())
        if rec.get("status") == "running" and not rec.get("crash_noted"):
            th = rj.parent / "thermo.csv"
            age_h = (time.time() - rj.stat().st_mtime) / 3600.0 if not th.exists() else (th.stat().st_mtime - rj.stat().st_mtime) / 3600.0
            k1.append_ledger(root, {"run_id": rec["run_id"], "attempt": rec.get("attempt", 1), "status": "crashed",
                                    "gpu_h": max(0.0, age_h), "note": "드라이버가 죽은 시도 — 같은 시드로 다시 (crashed 는 시도가 아니다)"})
            rec["crash_noted"] = True
            rj.write_text(json.dumps(rec, ensure_ascii=False, indent=1, default=str))
            log(f"  ⚠ {rj.parent.name}: 죽은 시도를 장부에 적었다 (crashed)")


def _k1_calc(args, calcs, mode="default", atoms=None):
    """UMA 는 모드마다 한 번만 싣는다 (setdefault 는 기본값을 먼저 만들어 매번 다시 싣는다 — 쓰지 않는다)."""
    if args.calc != "uma":
        return k1_make_calc(args.calc, atoms=atoms)
    if mode not in calcs:
        calcs[mode] = k1_make_calc("uma", device=args.device, mode=mode)
    return calcs[mode]


def k1_execute(args, plan, rid, calcs, log=print):
    """잡 하나 (시도 포함). 반환 'continue' (다음 잡으로) 또는 'stop' (멈춤 — 이유는 화면에)."""
    k1 = _k1()
    root = Path(args.k1_root)
    while True:
        rows = k1.read_ledger(root)
        st = k1.run_state(rows, rid)
        tmpl = k1.run_spec_any(plan, rid)
        extend = False
        if st == "missing":
            return "continue"
        if st == "done":
            if tmpl["kind"] != "md":
                return "continue"
            try:
                spec = k1.resolve_run(plan, rid)
            except (k1.MissingDecision, k1.CampaignStopped):
                return "continue"
            last_att = max(int(r.get("attempt", 1)) for r in rows if r["run_id"] == rid and r["status"] == "done")
            rj = k1_run_dir(root, rid, last_att) / "run.json"
            if float(json.loads(rj.read_text())["spec"]["prod_ps"]) + 1e-9 >= float(spec["prod_ps"]):
                return "continue"
            extend, attempt = True, last_att
        else:
            attempt = st[1] if isinstance(st, tuple) else 1
        try:
            spec = k1.resolve_run(plan, rid)
        except k1.CampaignStopped as e:                  # 개정 3 Q14 (12-01 저녁) — 캠페인 전체 멈춤 → 어떤 잡도 시작하지 않는다 (장부에 안 적는다)
            k1._write_json(root / "k1_stop.json", {"why": k1.CAMPAIGN_STOP_LABEL, "next": k1.CAMPAIGN_STOP_NEXT, "next_run": rid,
                                                  "check": str(e), "utc": k1._utc()})
            log(f"⛔ {e} (k1_stop.json)")
            return "stop"
        except k1.MissingDecision as e:
            log(f"⏸ {rid}: {e}")
            return "stop"
        if tmpl["kind"] == "external":
            log(f"⏸ 외부 잡 {rid} — 끝나면 'python3 tools/space/k1_alpha.py ledger-add --root {root} --run_id {rid} --gpu_h … "
                f"--status done' 로 적고 다시 띄운다")
            return "stop"
        if extend:
            spec_est = dict(spec, eq_ps=0.0, prod_ps=float(spec["prod_ps"]) - float(json.loads(rj.read_text())["spec"]["prod_ps"]))
        else:
            spec_est = spec
        est = k1.estimate_gpu_h(spec_est, plan)
        ok, cum, msg = k1.cap_check(rows, est, plan["sealed"]["cap_gpu_h"])
        if not ok:
            k1._write_json(root / "k1_stop.json", {"why": "상한 (§4c)", "check": msg, "next_run": rid, "utc": k1._utc(),
                                                  "block1_complete": k1.block1_complete(plan, rows)})
            log(f"⛔ 상한 — 새 런을 시작하지 않는다: {msg} (k1_stop.json)")
            return "stop"
        if args.k1_max_runs is not None and args._k1_n >= args.k1_max_runs:
            log(f"⏸ --k1_max_runs {args.k1_max_runs} 에 닿았다")
            return "stop"
        global _K1_FP                                    # FA Q7: 잡마다 시작 때 지문을 다시 재서 첫 잡과 대조 (다르면 거부)
        _K1_FP = k1.collect_fingerprint(args.calc, driver_path=__file__)
        k1.check_or_init_reference(root, _K1_FP)
        args._k1_n += 1
        t0 = time.time()
        kind = spec["kind"]
        if kind == "md":
            calc = _k1_calc(args, calcs, spec["inference_mode"],
                            atoms=None if args.calc == "uma" else k1_structure(root, spec)[0])
            d, wall_h = k1_run_md(root, spec, calc, attempt, _K1_REF_SHA, args.k1_gpu_share, extend=extend, log=log)
            ref_fp = json.loads((root / "k1_env_reference.json").read_text())["fingerprint"]
            s = k1.summarize_run(d, spec, ref_fp)
            k1._write_json(d / "run_summary.json", s)
            gate_free = spec["group"] in ("pilot", "stage0")
            if s["excluded"]:
                k1.append_ledger(root, {"run_id": rid, "attempt": attempt, "status": "failed", "gpu_h": wall_h * args.k1_gpu_share,
                                        "note": "설정 · 기록 문제: " + " · ".join(s["excluded"])})
                log(f"⛔ {rid}: 설정 · 기록 문제 — 큐를 멈춘다 (버그다 · 시드를 바꿔 다시 돌 일이 아니다): {s['excluded']}")
                return "stop"
            good = s["G2"]["pass"] or gate_free
            k1.append_ledger(root, {"run_id": rid, "attempt": attempt, "status": "done" if good else "g2_fail",
                                    "gpu_h": wall_h * args.k1_gpu_share, "segment": "extend" if extend else "first",
                                    "g2": s["G2"]["pass"]})
            if not good:
                failed = [k for k, v in s["G2"]["criteria"].items() if not v.get("pass")]
                if attempt >= 2:
                    k1.append_ledger(root, {"run_id": rid, "attempt": attempt, "status": "missing", "gpu_h": 0.0,
                                            "note": "G2 두 번 실패 → 결측"})
                    log(f"  {rid}: G2 두 번 실패 ({failed}) → 결측")
                    return "continue"
                log(f"  {rid}: G2 실패 ({failed}) → 새 속도 시드로 바로 한 번 (Q7)")
                continue
            return "continue"
        if kind == "anneal":
            k1_job_anneal(root, spec, lambda at: _k1_calc(args, calcs, "default", atoms=at), log=log)
        elif kind == "eos":
            k1_job_eos(root, spec, _k1_calc(args, calcs, "default", atoms=read(str(K1_V0_XYZ))), log=log)
        elif kind == "phonons":
            k1_job_phonons(root, spec, _k1_calc(args, calcs, "default", atoms=read(str(K1_V0_XYZ))), log=log)
        elif kind == "gmode":
            if args.calc == "uma":
                cd, ct = _k1_calc(args, calcs, "default"), _k1_calc(args, calcs, "turbo")
            else:
                a0 = read(str(k1_run_dir(root, "pilot_c1_T333.15", 1) / "start.xyz"))
                cd = ct = k1_make_calc(args.calc, atoms=a0)
            k1_job_gmode(root, plan, cd, ct, log=log)
        else:
            raise k1.RefuseStart(f"잡 종류 {kind!r} 를 모른다")
        k1.append_ledger(root, {"run_id": rid, "attempt": 1, "status": "done", "gpu_h": (time.time() - t0) / 3600.0 * args.k1_gpu_share})
        return "continue"


_K1_REF_SHA = None


def k1_lock(root):
    """한 루트에 큐 하나 (Q21) — <root>/k1_queue.lock (PID · 호스트). 살아 있는 잠금이면 거부 · 죽은 PID 의 잠금은 덮는다."""
    k1 = _k1()
    p = Path(root) / "k1_queue.lock"
    if p.exists():
        try:
            d = json.loads(p.read_text())
        except Exception:
            d = {}
        pid, host = d.get("pid"), d.get("host")
        alive = True                                     # 모르면 살아 있다고 본다 (다른 기계 · 깨진 잠금 파일)
        if host == platform.node() and isinstance(pid, int):
            try:
                os.kill(pid, 0)
            except OSError:
                alive = False
        if alive:
            raise k1.RefuseStart(f"{p}: 다른 큐 (pid {pid} · {host}) 가 이 루트를 돌고 있다 — 한 루트에 큐 하나 (Q21) · "
                                 "그 큐가 죽었는데 이 메시지가 나오면 잠금 파일을 확인하고 지운다")
    p.write_text(json.dumps({"pid": os.getpid(), "host": platform.node(), "utc": k1._utc()}))
    return p


def k1_main(argv):
    """--k1 queue | run — 봉인 계획 (tools/space/k1_alpha.py plan seal) 을 따라 돈다."""
    global _K1_FP, _K1_REF_SHA
    ap = argparse.ArgumentParser(prog="disorder_ensemble_diffusion.py --k1")
    # ⚠ required=True 를 쓰지 않는다 — tools/convention_check.py 의 셸 러너 대조가 하위 파서의 required 도 옛 경로의 필수로 읽는다
    #   (옛 러너 run_b2o3_md.sh 등이 --k1_root 를 안 넘긴다고 잡혔다 · 2026-12-01). 아래에서 손으로 거부한다.
    ap.add_argument("--k1", choices=("queue", "run"), default=None)
    ap.add_argument("--k1_root", default=None, help="캠페인 루트 (k1_plan.json · k1_ledger.jsonl · runs/ · configs/) · 필수")
    ap.add_argument("--k1_first_job", action="store_true", help="첫 잡 — 환경 지문 기준을 이 잡에서 만든다 (한 번만)")
    ap.add_argument("--k1_block", default="all", choices=("1", "2", "all"))
    ap.add_argument("--k1_run_id", default=None, help="run: 이 잡 하나")
    ap.add_argument("--ensemble", choices=K1_ENSEMBLES, default=None,
                    help="run: 계획의 앙상블과 같아야 한다 (카드 G0 의 --ensemble npt_mtk_iso · npt_mtk_full)")
    ap.add_argument("--k1_max_runs", type=int, default=None, help="이 수만큼 잡을 돌고 멈춘다 (쪼개 돌리기)")
    ap.add_argument("--k1_gpu_share", type=float, default=1.0, help="GPU 점유 몫 (비용 = 벽시계 × 몫 · §4c · 기본 1 = 보수)")
    ap.add_argument("--calc", choices=("uma", "harmonic", "lj"), default="uma")
    ap.add_argument("--device", default="cuda")
    args = ap.parse_args(argv)
    args._k1_n = 0
    k1 = _k1()
    if args.k1 is None or not args.k1_root:
        raise k1.RefuseStart("--k1 (queue · run) 와 --k1_root 는 필수다")
    root = Path(args.k1_root)
    k1.require_mtk()
    plan = k1.load_plan(root)
    if plan["sealed"]["calc"] != args.calc:
        raise k1.RefuseStart(f"계획은 calc={plan['sealed']['calc']!r} 로 봉인됐다 — --calc {args.calc} 로 돌지 않는다")
    _K1_FP = k1.collect_fingerprint(args.calc, driver_path=__file__)
    ref = k1.check_or_init_reference(root, _K1_FP, first_job=args.k1_first_job)
    _K1_REF_SHA = ref["fingerprint_sha256"]
    lock = k1_lock(root)
    try:
        return _k1_main_locked(args, k1, root, plan)
    finally:
        try:
            if json.loads(lock.read_text()).get("pid") == os.getpid():
                lock.unlink()
        except Exception:
            pass


def _k1_main_locked(args, k1, root, plan):
    print(f"[K1] 환경 지문 = 첫 잡 기준 ({_K1_REF_SHA[:16]}…) · 계획 {plan['sealed_sha256'][:16]}… · 누적 "
          f"{k1.cumulative_gpu_h(k1.read_ledger(root)):.2f} GPU-h / 상한 {plan['sealed']['cap_gpu_h']}", flush=True)
    k1_note_crashes(root)
    calcs = {}
    ids = k1.stop_order_ids(plan)
    if args.k1 == "run":
        if args.k1_run_id not in ids:
            raise k1.RefuseStart(f"{args.k1_run_id} 는 봉인 순서에 없다")
        rows = k1.read_ledger(root)
        before = ids[:ids.index(args.k1_run_id)]
        undone = [i for i in before if k1.run_state(rows, i) not in ("done", "missing")]
        if undone:
            raise k1.RefuseStart(f"순서 밖 — 앞선 잡 {undone[:3]}{'…' if len(undone) > 3 else ''} 가 안 끝났다 (멈춤 순서 §4c)")
        tmpl = k1.run_spec_any(plan, args.k1_run_id)
        if tmpl["kind"] == "md" and args.ensemble != tmpl["ensemble"]:
            raise k1.RefuseStart(f"--ensemble {args.ensemble!r} ≠ 계획 {tmpl['ensemble']!r}")
        return 0 if k1_execute(args, plan, args.k1_run_id, calcs) in ("continue", "stop") else 1
    if args.k1_block == "2" and not k1.block1_complete(plan, k1.read_ledger(root)):
        raise k1.RefuseStart("멈춤 순서 ① 이 끝나기 전에 ② 를 돌리지 않는다 (§4c)")
    for rid in ids:
        if args.k1_block != "all" and k1.block_of(plan, rid) != int(args.k1_block):
            continue
        if k1_execute(args, plan, rid, calcs) == "stop":
            return 0
    print("[K1] 봉인 순서 끝 (이 블록)", flush=True)
    return 0


def _k1_selftest(chk):
    """K1 경로 (UMA 없이 조화 상자 계산기) — 앙상블 · 시작 거부 · thermo 운동 항 · 결정적 시드 · 순서 · 상한 · 지문."""
    import tempfile
    import shutil
    k1 = _k1()
    tmp = Path(tempfile.mkdtemp(prefix="k1drv_", dir=str(Path(__file__).resolve().parents[2] / ".k1tmp")
                                if (Path(__file__).resolve().parents[2] / ".k1tmp").is_dir() else None))
    try:
        a52 = read(str(K1_V0_XYZ))
        spec = {"run_id": "t", "ensemble": "npt_mtk_iso", "T_K": 300.0, "P_ext_GPa": 0.0, "dt_fs": 2.0, "tdamp_fs": 200.0,
                "pdamp_fs": 2000.0, "tchain": 3, "pchain": 3, "friction": 0.02}
        a = a52.copy()
        a.calc = k1_make_calc("harmonic", atoms=a)
        d1, _ = k1_dynamics(a, spec, 1)
        d2, _ = k1_dynamics(a, dict(spec, ensemble="npt_mtk_full"), 1)
        d3, _ = k1_dynamics(a, dict(spec, ensemble="langevin_nvt"), 1)
        chk("K1 양성: 앙상블 → IsotropicMTKNPT · MTKNPT · Langevin",
            [type(x).__name__ for x in (d1, d2, d3)] == ["IsotropicMTKNPT", "MTKNPT", "Langevin"])
        try:
            k1_dynamics(a, dict(spec, ensemble="npt_berendsen"), 1)
            chk("K1 ⛔음성: Berendsen 앙상블을 못 막았다", False)
        except k1.RefuseStart:
            chk("K1 ⛔음성: Berendsen (목록 밖 앙상블) 은 시작 거부", True)
        # ── 작은 캠페인 (52 원자 · 아주 짧은 길이 · 조화 상자) ───────────────────────────────────────────────────
        root = tmp / "camp"
        root.mkdir()
        plan = k1.seal_plan(calc="harmonic")
        S = plan["sealed"]
        for r in S["runs"].values():                      # 시험용으로만 줄인다 (봉인 해시를 다시 낸다)
            r["supercell"] = [1, 1, 1]
            if r["kind"] == "md":
                r["frame_ps"] = 0.05                      # G-mode 가 생산 프레임 10 개를 고를 수 있게 (시험만)
                r["eq"] = 0.1 if r["eq"] != "discard" else r["eq"]
                if not isinstance(r["prod"], str):
                    r["prod"] = 0.5
            if r["kind"] == "anneal":
                r["anneal_ps"] = 0.2
        plan["sealed_sha256"] = k1._sha256_json(S)
        for k, v in (("g1", True), ("discard_ps", 0.1), ("t_prod_ps", 0.5), ("inference_mode", "default")):
            k1.add_decision(plan, k, v, "selftest")
        k1._write_json(root / "k1_plan.json", plan)
        base = ["--k1_root", str(root), "--calc", "harmonic", "--device", "cpu"]
        try:
            k1_main(["--k1", "queue"] + base)
            chk("K1 ⛔음성: 첫 잡 기준 없이 시작했다", False)
        except k1.RefuseStart:
            chk("K1 ⛔음성: 첫 잡을 밝히지 않으면 지문 기준을 안 만들고 거부", True)
        try:
            k1_main(["--k1", "run", "--k1_run_id", "main_c1_T293.15", "--ensemble", "npt_mtk_iso", "--k1_first_job"] + base)
            chk("K1 ⛔음성: 순서 밖 런을 돌렸다", False)
        except k1.RefuseStart as e:
            chk("K1 ⛔음성: 봉인 순서에서 앞선 잡이 안 끝났으면 run 거부 (멈춤 순서)", "순서 밖" in str(e))
        k1_main(["--k1", "queue", "--k1_max_runs", "7"] + base)
        rows = k1.read_ledger(root)
        done = [r["run_id"] for r in rows if r["status"] == "done"]
        chk("K1 양성: 큐가 봉인 순서대로 (G1 EOS · G9 포논 · G-mode NVT 셋 (253.15 · 293.15 · 333.15 K · 개정 4) · 담금질 c1 · c2)",
            done == ["g1_eos", "g9_phonons", "gmode_nvt_T253.15", "gmode_nvt_T293.15", "gmode_nvt_T333.15", "anneal_c1", "anneal_c2"])
        prep = json.loads((root / "configs/c1/prepare.json").read_text())
        chk("K1 양성: 담금질 검사 (PS₄ 1.000 · 음이온 MSD < 1 Å² · FIRE 수렴) 와 시도 수를 적는다",
            prep["tries"][-1]["pass"] and prep["tries"][-1]["ps4_fraction"] == 1.0 and "n_redraws" in prep)
        k1_main(["--k1", "queue", "--k1_max_runs", "3"] + base)
        dP = k1_run_dir(root, "pilot_c1_T333.15", 1)
        th = k1.read_thermo(dP / "thermo.csv")
        chk("K1 양성: thermo 총압 = 퍼텐셜 압 + 2E_kin/(3V) (운동 항 포함 · 바로스탯이 조절하는 양)",
            k1.pressure_column_problem(th, 52) is None and {"T_Li", "T_P", "T_S", "T_Cl", "sdev_xy", "E_cons_eV"} <= set(th))
        chk("K1 양성: 등방 MTK 는 셀 모양을 지킨다 (각 90° · 길이비 1)",
            np.allclose(th["alpha_deg"], 90.0) and np.allclose(th["a_A"], th["c_A"]))
        chk("K1 양성: 단계 열 (eq → prod) · 생산 줄 수 = 계획 (0.5 ps / 10 fs)",
            int((th["phase"] == "prod").sum()) == 50 and th["phase"][0] == "eq")
        gm = json.loads((root / "gmode/gmode_eval.json").read_text())
        chk("K1 양성: G-mode 판독 입력은 ΔP_mode 만 (네 묶음 — NVT 세 온도 + 파일럿 · 묶음마다 10 프레임 · P · V 없음)",
            len(gm["rows"]) == 40 and all(set(r) == {"group", "frame", "dP_mode_GPa"} for r in gm["rows"])
            and {r["group"] for r in gm["rows"]} == set(k1.GMODE_SOURCES) and "gmode_nvt_T293.15" in gm["traj_sha256"])
        rec = json.loads((dP / "run.json").read_text())
        chk("K1 양성: run.json 에 속도 시드 · 동역학 클래스 · 지문 · 봉인 해시 · 파일 해시",
            rec["velocity_seed"] == k1.velocity_seed("pilot_c1_T333.15", 1) and rec["dynamics"]["class"] == "IsotropicMTKNPT"
            and rec["fingerprint"]["md_driver_sha256"] == k1._sha256_file(__file__) and rec.get("thermo_sha256"))
        # 드라이버 출력 → 판독 (같은 파일 꼴로 이어지는가 · CLI 포함)
        pts = json.loads((root / "g1/eos_points.json").read_text())["points"]
        g1r = k1.g1_check(pts)
        chk("K1 양성: G1 판독이 드라이버 EOS 출력 (8 점) 을 읽는다 (조화 상자 B′ ≈ −1 → 실패가 맞다)",
            len(pts) == 8 and all(p_["converged"] for p_ in pts) and g1r["pass"] is False)
        z = np.load(root / "g9/phonons.npz")
        g9r = k1.g9_evaluate(z["D_minus"], z["D0"], z["D_plus"], z["q"], float(z["V0"]), [str(x) for x in z["symbols"]])
        chk("K1 양성: G9 판독이 드라이버 포논 출력 (q 8 개 · 156×156) 을 읽는다",
            z["D0"].shape == (8, 156, 156) and g9r["n_modes"] == 8 * 156 - 3)
        chk("K1 양성: G-mode 판독 (같은 계산기 → ΔP 0 → turbo)", k1.gmode_decide(gm["rows"])["mode"] == "turbo")
        sumP = json.loads((dP / "run_summary.json").read_text())
        chk("K1 양성: 런마다 G2 요약 (run_summary.json) — 설정 문제 없음 · 홉 셈",
            sumP["excluded"] == [] and "criteria" in sumP["G2"] and sumP.get("hops") is not None)
        import io as _io
        from contextlib import redirect_stdout as _rs
        buf = _io.StringIO()
        with _rs(buf):
            rc = [k1.main(["plan", "check", "--root", str(root)]),
                  k1.main(["gmode", "--root", str(root), "--eval", str(root / "gmode/gmode_eval.json")]),
                  k1.main(["pilot", "--root", str(root), "--run_dir", str(dP)]),
                  k1.main(["run-summary", "--root", str(root), "--run_dir", str(dP)]),
                  k1.main(["g9", "--root", str(root), "--npz", str(root / "g9/phonons.npz")]),
                  k1.main(["readout", "--root", str(root)])]
        prov = json.loads((root / "k1_readout_provisional.json").read_text())
        chk("K1 양성: k1_alpha CLI (plan check · gmode · pilot · run-summary · g9 · readout) 가 드라이버 출력을 읽는다",
            rc == [0] * 6 and prov["headline"] is None and prov["citable"] is False
            and f"{float(np.mean(th['V_A3'][th['phase'] == 'prod'])):.1f}" not in buf.getvalue())
        # 결정적 시드 — 같은 설정 두 번 → 같은 thermo
        sp2 = k1.resolve_run(plan, "main_c1_T293.15")
        outs = []
        for tag in ("x", "y"):
            rr = tmp / tag
            rr.mkdir()
            (rr / "configs").symlink_to(root / "configs")
            a0 = k1_structure(root, sp2)[0]
            k1_run_md(rr, sp2, k1_make_calc("harmonic", atoms=a0), 1, "sha", log=lambda *x, **k: None)
            outs.append((k1_run_dir(rr, sp2["run_id"], 1) / "thermo.csv").read_text())
        chk("K1 양성: 같은 (run_id · attempt) → 같은 속도 시드 → 같은 궤적 (thermo 바이트 같음)", outs[0] == outs[1])
        # 연장이 죽었을 때 — 덧붙은 줄을 잘라 내고 다시 잇는다 (스텝이 겹치지 않는다)
        rx = tmp / "x"
        dx = k1_run_dir(rx, sp2["run_id"], 1)
        recx = json.loads((dx / "run.json").read_text())
        recx["extend_in_progress"] = {"thermo_bytes": (dx / "thermo.csv").stat().st_size,
                                      "traj_bytes": (dx / "traj.xyz").stat().st_size, "from_step": recx["last_step"]}
        recx["status"] = "running"
        (dx / "run.json").write_text(json.dumps(recx, default=str))
        with open(dx / "thermo.csv", "a") as fh:
            fh.write("999999,1.0,prod,0\n")
        with open(dx / "traj.xyz", "a") as fh:
            fh.write("garbage\n")
        sp3 = dict(sp2, prod_ps=1.0)
        k1_run_md(rx, sp3, k1_make_calc("harmonic", atoms=k1_structure(root, sp2)[0]), 1, "sha", extend=True,
                  log=lambda *x, **k: None)
        thx = k1.read_thermo(dx / "thermo.csv")
        recx = json.loads((dx / "run.json").read_text())
        chk("K1 양성: 죽은 연장 뒤 다시 이으면 덧붙은 줄을 잘라 내고 스텝이 이어진다 (생산 1.0 ps = 100 줄)",
            int((thx["phase"] == "prod").sum()) == 100 and recx["status"] == "done" and "extend_in_progress" not in recx
            and len(recx["segments"]) == 2 and k1.read_frames(dx / "traj.xyz")[3][-1] == recx["last_step"])
        # 큐 잠금 — 같은 루트에 살아 있는 큐가 있으면 거부 · 죽은 PID 의 잠금은 덮는다
        lk = root / "k1_queue.lock"
        lk.write_text(json.dumps({"pid": os.getpid(), "host": platform.node(), "utc": "x"}))
        try:
            k1_main(["--k1", "queue", "--k1_max_runs", "0"] + base)
            chk("K1 ⛔음성: 같은 루트에 두 번째 큐가 돌았다", False)
        except k1.RefuseStart as e:
            chk("K1 ⛔음성: 같은 루트에 살아 있는 큐가 있으면 거부 (한 루트에 큐 하나 · Q21)", "다른 큐" in str(e))
        lk.write_text(json.dumps({"pid": 2 ** 22 + 12345, "host": platform.node(), "utc": "x"}))
        k1_main(["--k1", "queue", "--k1_max_runs", "0"] + base)
        chk("K1 양성: 죽은 PID 의 잠금은 덮고 · 끝나면 잠금을 지운다", not lk.exists())
        # G2 재시도 — 짧은 주 런은 정상성 (반쪽이 블록 평균에 짧다) 에서 떨어진다 → 새 시드로 한 번 → 또 떨어지면 결측
        k1_main(["--k1", "queue", "--k1_max_runs", "2"] + base)
        rows = k1.read_ledger(root)
        m1 = next(i for i in k1.stop_order_ids(plan) if i.startswith("main_"))
        mine = [r_["status"] for r_ in rows if r_["run_id"] == m1]
        r1 = json.loads((k1_run_dir(root, m1, 1) / "run.json").read_text())
        r2 = json.loads((k1_run_dir(root, m1, 2) / "run.json").read_text())
        chk("K1 양성: G2 실패 → 새 속도 시드로 바로 한 번 (Q7) → 또 실패 → 결측 (장부 g2_fail · g2_fail · missing)",
            mine == ["g2_fail", "g2_fail", "missing"] and r1["velocity_seed"] != r2["velocity_seed"]
            and k1.run_state(rows, m1) == "missing")
        # 지문 불일치 → 거부
        refp = root / "k1_env_reference.json"
        good = refp.read_text()
        bad = json.loads(good)
        bad["fingerprint"]["ase"] = "0.0.0"
        refp.write_text(json.dumps(bad))
        try:
            k1_main(["--k1", "queue"] + base)
            chk("K1 ⛔음성: 지문 불일치인데 시작했다", False)
        except k1.RefuseStart as e:
            chk("K1 ⛔음성: 환경 지문 (ASE 판) 이 첫 잡과 다르면 시작 거부", "첫 잡과 다르다" in str(e))
        try:
            k1_main(["--k1", "queue", "--k1_max_runs", "0"] + base)
            chk("K1 ⛔음성: 시작 때 지문 대조를 건너뛰었다", False)
        except k1.RefuseStart:
            chk("K1 ⛔음성: 시작 때 지문 대조 (잡을 하나도 안 돌아도) — 다르면 거부", True)
        refp.write_text(good)
        _orig = k1.collect_fingerprint                      # 큐가 도는 사이 환경이 바뀐다 (둘째 측정부터 torch 판이 다르다)
        _n = [0]

        def _flaky(*a_, **k_):
            _n[0] += 1
            f_ = _orig(*a_, **k_)
            return f_ if _n[0] == 1 else dict(f_, torch="9.9.9")
        k1.collect_fingerprint = _flaky
        try:
            k1_main(["--k1", "queue", "--k1_max_runs", "1"] + base)
            chk("K1 ⛔음성: 잡 시작 때 바뀐 지문을 못 잡았다", False)
        except k1.RefuseStart as e:
            chk("K1 ⛔음성: 잡마다 시작 때 지문을 다시 재서 첫 잡과 다르면 거부 (FA Q7)", "첫 잡과 다르다" in str(e))
        finally:
            k1.collect_fingerprint = _orig
        # 옛 경로에 NPT 앙상블을 주면 거부 (MSD 가 고정 셀을 가정한다)
        _argv = sys.argv
        sys.argv = ["x", "--v0_xyz", str(K1_V0_XYZ), "--label", "t", "--out_root", str(tmp / "legacy"), "--ensemble", "npt_mtk_iso"]
        try:
            main()
            chk("K1 ⛔음성: 옛 경로가 NPT 를 받았다", False)
        except SystemExit as e:
            chk("K1 ⛔음성: 옛 (Langevin · MSD) 경로에 --ensemble npt_* 를 주면 거부", "NPT" in str(e))
        finally:
            sys.argv = _argv
        # 상한 → k1_stop.json 쓰고 새 런 안 함
        k1.append_ledger(root, {"run_id": "selftest_cost", "status": "done", "gpu_h": 449.999, "kind": "manual"})
        n0 = len(k1.read_ledger(root))
        k1_main(["--k1", "queue", "--k1_max_runs", "1"] + base)
        chk("K1 ⛔음성: 누적 + 다음 견적 > 상한 → k1_stop.json · 새 런 없음",
            (root / "k1_stop.json").exists() and len(k1.read_ledger(root)) == n0)
        try:
            k1_main(["--k1", "run", "--k1_run_id", "c4_c1_T293.15_full", "--ensemble", "npt_mtk_full"] + base)
            chk("K1 ⛔음성: 순서 밖 런 (② 블록) 을 돌렸다", False)
        except k1.RefuseStart as e:
            chk("K1 ⛔음성: ② 블록 런은 ① 이 끝나기 전에 거부 (순서 밖)", "순서 밖" in str(e))
        try:
            k1_main(["--k1", "queue", "--k1_block", "2", "--k1_max_runs", "1"] + base)
            chk("K1 ⛔음성: ① 이 안 끝났는데 ② 블록 큐를 돌렸다", False)
        except k1.RefuseStart as e:
            chk("K1 ⛔음성: --k1_block 2 는 ① 이 끝나기 전에 거부 (멈춤 순서)", "① 이 끝나기 전" in str(e))
        nxt = next(i for i in k1.stop_order_ids(plan) if k1.run_state(k1.read_ledger(root), i) not in ("done", "missing"))
        try:
            k1_main(["--k1", "run", "--k1_run_id", nxt, "--ensemble", "langevin_nvt"] + base)
            chk("K1 ⛔음성: --ensemble 불일치를 못 잡았다", False)
        except k1.RefuseStart as e:
            chk(f"K1 ⛔음성: 다음 차례 런 ({nxt}) 이라도 --ensemble 이 계획과 다르면 거부", "≠ 계획" in str(e))
        try:
            k1_main(["--k1", "queue", "--calc", "lj", "--k1_root", str(root)])
            chk("K1 ⛔음성: 봉인과 다른 계산기로 돌았다", False)
        except k1.RefuseStart as e:                       # 지문 (calc 칸) 도 막지만 — 이 시험은 계획 대조 자체를 본다
            chk("K1 ⛔음성: 계획에 봉인된 계산기와 다른 --calc 는 거부 (계획 대조)", "봉인됐다" in str(e))
        # 개정 3 Q14 (12-01 저녁 고침) — 파일럿 과도가 두 번 다 안 끝나 캠페인이 멈추면 큐는 파일럿 뒤의 어떤 잡도 시작하지 않는다
        #   (같은 루트의 파일럿까지 장부 · 런 폴더를 새 루트에 복사해 '파일럿 뒤' 상태를 만든다 · 큐가 돈 뒤 장부 · 런 폴더가 그대로여야 한다)
        root5 = tmp / "camp5"
        (root5 / "runs").mkdir(parents=True)
        pl6 = json.loads(json.dumps(plan))
        k1.add_decision(pl6, k1.CAMPAIGN_STOP_KEY, {"label": k1.CAMPAIGN_STOP_LABEL, "next": k1.CAMPAIGN_STOP_NEXT,
                                                    "checks": [{"pass": False, "discard_ps": 20.0}, {"pass": False, "discard_ps": 40.0}]},
                        "selftest")
        k1._write_json(root5 / "k1_plan.json", pl6)
        ids6 = k1.stop_order_ids(pl6)
        keep6 = ids6[:ids6.index("pilot_c1_T333.15") + 1]
        rows0 = [r_ for r_ in k1.read_ledger(root) if r_["run_id"] in keep6]
        for r_ in rows0:
            k1.append_ledger(root5, r_)
        for rid_ in {r_["run_id"] for r_ in rows0}:
            if (root / "runs" / rid_).is_dir():
                shutil.copytree(root / "runs" / rid_, root5 / "runs" / rid_)
        dirs0 = sorted(p_.name for p_ in (root5 / "runs").iterdir())
        n0 = len(k1.read_ledger(root5))
        buf5 = _io.StringIO()
        with _rs(buf5):
            rc5 = k1_main(["--k1", "queue", "--k1_first_job", "--k1_root", str(root5), "--calc", "harmonic", "--device", "cpu"])
        st5 = json.loads((root5 / "k1_stop.json").read_text()) if (root5 / "k1_stop.json").exists() else {}
        chk("K1 ⛔음성: 캠페인 멈춤 (Q14) → 큐가 파일럿 뒤 잡을 하나도 안 연다 (장부 · 런 폴더 그대로 · k1_stop.json 'campaign stopped …')",
            rc5 == 0 and all(k1.run_state(rows0, i) == "done" for i in keep6) and len(k1.read_ledger(root5)) == n0
            and sorted(p_.name for p_ in (root5 / "runs").iterdir()) == dirs0 and st5.get("why") == k1.CAMPAIGN_STOP_LABEL
            and st5.get("next_run") == ids6[len(keep6)] and k1.CAMPAIGN_STOP_LABEL in buf5.getvalue())
        ns5 = argparse.Namespace(k1_root=str(root5), calc="harmonic", device="cpu", k1_max_runs=None, k1_gpu_share=1.0, _k1_n=0)
        res5 = {}
        for rid_ in ("main_c1_T293.15", "g8_dft", "anneal_c6", "c5_c1_T353.15_dt1"):   # 순서 가드를 거치지 않고 잡 하나씩 (멈춤 가지만 본다)
            res5[rid_] = (k1_execute(ns5, pl6, rid_, {}, log=lambda *x, **k: None),
                          json.loads((root5 / "k1_stop.json").read_text()).get("next_run"))
        chk("K1 ⛔음성: 멈춘 캠페인 — 잡 하나씩 (주 · 외부 G8 DFT · C6 담금질 · C5) 도 'stop' · 멈춤 파일에 그 잡 · 장부 · 런 폴더 그대로",
            all(v == ("stop", k) for k, v in res5.items()) and ns5._k1_n == 0 and len(k1.read_ledger(root5)) == n0
            and sorted(p_.name for p_ in (root5 / "runs").iterdir()) == dirs0)
        # MTK 클래스가 없는 판 → 어떤 잡도 시작하지 않는다 (새 루트 · 장부가 비어 있어야 한다)
        import ase.md.nose_hoover_chain as _nhc
        root4 = tmp / "camp4"
        root4.mkdir()
        k1._write_json(root4 / "k1_plan.json", plan)
        saved = _nhc.IsotropicMTKNPT
        del _nhc.IsotropicMTKNPT
        try:
            k1_main(["--k1", "queue", "--k1_first_job", "--k1_root", str(root4), "--calc", "harmonic", "--device", "cpu"])
            chk("K1 ⛔음성: MTK 클래스 없이 시작했다", False)
        except k1.RefuseStart as e:
            chk("K1 ⛔음성: ASE 에 IsotropicMTKNPT 가 없으면 아무 잡도 시작하지 않는다 (카드 규칙)",
                "IsotropicMTKNPT" in str(e) and k1.read_ledger(root4) == [])
        finally:
            _nhc.IsotropicMTKNPT = saved
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    if "--selftest" in sys.argv:
        raise SystemExit(selftest())
    if "--k1" in sys.argv:                       # 우주 K1 α(T) NPT 경로 (2026-12-01 · 아래 K1 절) — 옛 경로와 안 섞인다
        raise SystemExit(k1_main(sys.argv[1:]))
    ap.add_argument("--v0_xyz", required=True)
    ap.add_argument("--supercell", type=int, nargs=3, default=None, metavar=("NA", "NB", "NC"),
                    help="V0 를 이 배수로 타일링한 뒤 MD 를 돈다 (예: 2 2 2). "
                         "⚠ comp1 판정(2026-08-06)의 **남은 수**가 이것이다 — 62원자 셀에 "
                         "Li 24개라 200 ps 는커녕 1600 ps 로도 600 K 가 β 0.37 로 케이지였다. "
                         "시간이 아니라 **이온 수**를 늘려 MSD 앙상블 평균의 통계를 채운다. "
                         "⚠ 비용은 원자 수에 대략 선형 — 2×2×2 는 8배다.")
    ap.add_argument("--label", required=True, help="comp1 or modelc")
    ap.add_argument("--out_root", required=True)
    ap.add_argument("--disorder_levels", type=float, nargs="+",
                    default=[0.0, 0.5],
                    help="anti-site fractions to test (0.0 = ordered baseline)")
    ap.add_argument("--n_configs", type=int, default=3,
                    help="replicas per disorder level (d=0 forced to 1)")
    ap.add_argument("--relax_configs", action="store_true",
                    help="anneal Li + relax each swapped config to a real minimum before "
                         "MD (prevents metastable label-swap over-diffusion). STRONGLY "
                         "recommended for mixed-halide (Br on S2- site).")
    ap.add_argument("--anneal_T", type=float, default=700.0,
                    help="Li-anneal temperature (K) for --relax_configs")
    ap.add_argument("--anneal_ps", type=float, default=20.0,
                    help="Li-anneal duration (ps) for --relax_configs")
    ap.add_argument("--relax_fmax", type=float, default=0.03,
                    help="FIRE force threshold (eV/A) for post-anneal relax")
    ap.add_argument("--temperatures", type=float, nargs="+",
                    default=[600, 800, 1000])
    ap.add_argument("--equilib_ps", type=float, default=5.0)
    ap.add_argument("--prod_ps", type=float, default=50.0)
    ap.add_argument("--timestep_fs", type=float, default=2.0)
    ap.add_argument("--friction", type=float, default=0.02)
    ap.add_argument("--save_fs", type=float, default=100.0)
    # ⛔ 2026-09-08 — 기본값이 [5.0, 40.0] 이었다. CLAUDE.md 정본은 **2–50 ps** 다.
    #   러너가 `--fit_window_ps` 를 안 적으면 이 기본값이 그대로 논문 숫자가 된다
    #   (run_b2o3_md.sh 가 실제로 안 적고 있었다 → 그 D 는 5–40 창 값이었다).
    #   convention_check.py ⑥ 가 이제 이 줄을 본다 — 되돌리면 검사에서 걸린다.
    ap.add_argument("--fit_window_ps", type=float, nargs=2, default=[2.0, 50.0],
                    metavar=("LO_PS", "HI_PS"),
                    help="MSD 자유절편 적합창 [ps] — 정본 2 50 (CLAUDE.md 데이터 규율)")
    ap.add_argument("--save_traj", action="store_true",
                    help="dump production frames to traj.xyz + aimd_results.json "
                         "(enables jump stats / Li-density cube / van Hove)")
    ap.add_argument("--p_s_cut", type=float, default=2.6)
    ap.add_argument("--seed", type=int, default=1234)
    ap.add_argument("--uma_model", default="uma-s-1p1")
    ap.add_argument("--uma_task", default="omat")
    ap.add_argument("--turbo", action="store_true",
                    help="fairchem inference_settings='turbo' (MD 전용 · 실측 ≈1.9배). 없으면 기본 모드로 "
                         "내려가고 실제 모드를 결과 json 에 적는다. ⛔ 한 캠페인 안에서 섞지 말 것 — "
                         "등가성 근거는 db/properties/uma_turbo_equivalence_2026_09_11.json")
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--ensemble", choices=K1_ENSEMBLES, default="langevin_nvt",
                    help="이 (옛) 경로는 langevin_nvt 만 — npt_mtk_iso · npt_mtk_full 은 --k1 경로로만 (MSD 가 고정 셀을 가정한다)")
    args = ap.parse_args()
    if args.ensemble != "langevin_nvt":
        raise SystemExit("⛔ NPT 앙상블은 --k1 경로로만 돈다 (이 경로의 MSD · D 는 고정 셀을 가정한다 · 카드 K1 G0)")

    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    base = read(args.v0_xyz)
    # ★ 2026-08-11 — 셀 확대. open_items #1 이 "시간으로는 못 닫는다 → 남은 수는 셀 확대"
    #   로 닫혔고 그 실행 손잡이다. **타일링은 물리를 안 바꾼다** (같은 결정, 같은 밀도) —
    #   바뀌는 건 MSD 를 평균낼 Li 개수뿐이다. 그래서 β 가 올라가면 그건 통계가 채워진
    #   것이지 다른 계를 잰 게 아니다. 그 논증이 성립하려면 밀도가 같아야 하므로 검산한다.
    sc = tuple(args.supercell) if args.supercell else (1, 1, 1)
    if sc != (1, 1, 1):
        n0 = len(base)
        nli0 = sum(1 for s in base.get_chemical_symbols() if s == "Li")
        rho0 = nli0 / base.get_volume()
        base = base.repeat(sc)
        nli = sum(1 for s in base.get_chemical_symbols() if s == "Li")
        rho = nli / base.get_volume()
        # 타일링이 밀도를 바꿨다면 xyz 에 격자가 없거나 pbc 가 꺼진 것이다 — 즉사시킨다
        if abs(rho - rho0) / rho0 > 1e-9:
            raise SystemExit(f"⛔ 타일링이 Li 밀도를 바꿨다 ({rho0:.6e} → {rho:.6e} Å⁻³) — "
                             f"{args.v0_xyz} 에 격자가 없거나 pbc 가 꺼져 있다. 중단.")
        print(f"[{args.label}] 셀 확대 {sc[0]}×{sc[1]}×{sc[2]}: "
              f"{n0} → {len(base)} 원자 · Li {nli0} → {nli} · "
              f"n_Li {rho * 1e24:.4e} cm⁻³ (불변 ✓)")
    free_S, cl_idx = identify_free_anions(base, args.p_s_cut)
    n_sites = len(free_S) + len(cl_idx)
    max_swaps = min(len(free_S), len(cl_idx))
    print(f"[{args.label}] {len(base)} atoms | free-S={len(free_S)} Cl={len(cl_idx)} "
          f"| free-anion sites={n_sites} | max_swaps={max_swaps}", flush=True)

    # ⭐ 2026-08-26 — **시작 즉시** run_meta.json 을 쓴다.
    #   왜: 위 print 는 `| tee` 를 물리면 stdout 이 블록 버퍼가 되어 몇 분~몇십 분 뒤에야 나온다.
    #   그 사이 `--supercell` 이 먹었는지 확인할 방법이 없어서, 62원자를 20시간 돌리는
    #   사고를 화면상 정상인 채로 겪을 수 있다 (2026-08-26 gabia 실측).
    #   ensemble_results.json 은 **끝나야** 나오므로 감시에 못 쓴다.
    try:
        out_root_p = Path(args.out_root); out_root_p.mkdir(parents=True, exist_ok=True)
        (out_root_p / "run_meta.json").write_text(json.dumps({
            "label": args.label, "n_atoms": len(base), "supercell": list(sc),
            "v0_xyz": str(args.v0_xyz), "temperatures": list(args.temperatures),
            "prod_ps": args.prod_ps, "equilib_ps": args.equilib_ps,
            "seed": args.seed, "fit_window_ps": list(args.fit_window_ps),
            "save_traj": bool(args.save_traj), "uma_model": args.uma_model,
            "uma_inference_mode_requested": ("turbo" if getattr(args, "turbo", False) else "default"),
            "note": "MD 시작 직후 기록 — 감시용. 결과는 ensemble_results.json 을 볼 것",
        }, ensure_ascii=False, indent=2))
    except Exception as e:                       # 감시용 파일 때문에 계산이 죽으면 안 된다
        print(f"  ⚠ run_meta.json 을 못 썼다 ({type(e).__name__}: {e}) — 계산은 계속한다")

    # one UMA load for the whole ensemble
    from fairchem.core import pretrained_mlip
    from fairchem.core.calculate.ase_calculator import FAIRChemCalculator
    # ⚠ 2026-09-11 — `--turbo` 는 fairchem 의 MD 전용 실행모드다(미리 컴파일 · 실측 ≈1.9배).
    #   **같은 가중치·같은 task** 이고 바뀌는 것은 실행경로뿐이지만, 컴파일러가 연산 순서를
    #   바꿔 힘이 끝자리에서 달라진다. 등가성 실측은 db/properties/uma_turbo_equivalence_2026_09_11.json:
    #   700 K 스냅샷에서 max|ΔF| 1.99e-3 eV/Å (0.194 %) = 모델 자신의 오차(0.4417)의 0.45 %.
    #   ⛔ **한 캠페인의 모든 런이 같은 모드여야 한다** — 섞으면 그 묶음을 한 표에 못 쓴다.
    #     그래서 실제 모드를 ensemble_results.json 의 uma_inference_mode 에 기록한다.
    _mode = "default"
    if getattr(args, "turbo", False):
        try:
            predictor = pretrained_mlip.get_predict_unit(args.uma_model, device=args.device,
                                                         inference_settings="turbo")
            _mode = "turbo"
        except Exception as e:
            print(f"⚠ turbo 불가 ({type(e).__name__}: {e}) — 기본 모드로 돈다", flush=True)
            predictor = pretrained_mlip.get_predict_unit(args.uma_model, device=args.device)
    else:
        predictor = pretrained_mlip.get_predict_unit(args.uma_model, device=args.device)
    print(f"UMA inference mode: {_mode}", flush=True)
    # ⛔ run_meta.json 은 UMA 로드 **전**에 쓰이므로 요청값만 담긴다 — turbo 가 못 걸렸을 때
    #   감시 파일이 거짓말한다. 실제 모드를 확정한 지금 같은 파일을 갱신한다.
    try:
        _rm = Path(args.out_root) / "run_meta.json"
        _d = json.loads(_rm.read_text(encoding="utf-8")); _d["uma_inference_mode"] = _mode
        _rm.write_text(json.dumps(_d, ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"  ⚠ run_meta.json 갱신 실패 ({type(e).__name__}: {e}) — 계산은 계속한다", flush=True)
    calc = FAIRChemCalculator(predictor, task_name=args.uma_task)

    rng = np.random.default_rng(args.seed)
    t_start = time.time()
    levels_out = []
    for d in args.disorder_levels:
        n_swaps = int(round(d * n_sites / 2.0))
        n_swaps = min(n_swaps, max_swaps)
        d_actual = 2.0 * n_swaps / n_sites if n_sites else 0.0
        nconf = 1 if n_swaps == 0 else args.n_configs
        print(f"\n##### disorder d={d} -> n_swaps={n_swaps} (actual d={d_actual:.3f}), "
              f"{nconf} config(s) #####")
        config_results = []
        for ci in range(nconf):
            atoms_d, swaps = make_disordered(base, n_swaps, free_S, cl_idx, rng)
            cdir = out_root / f"d{d_actual:.2f}_cfg{ci}"
            cdir.mkdir(parents=True, exist_ok=True)
            # anneal Li + relax the swapped config to a real minimum before MD
            # (skip for d=0 ordered baseline; resume-safe via config_relaxed.xyz)
            if args.relax_configs and swaps:
                rx = cdir / "config_relaxed.xyz"
                if rx.exists():
                    atoms_d = read(str(rx))
                    print(f"    [resume] {cdir.name} config_relaxed.xyz 있음 -> skip anneal")
                else:
                    atoms_d, E0, E1 = anneal_relax_config(
                        atoms_d, calc, args.anneal_T, args.anneal_ps,
                        args.timestep_fs, args.friction, args.relax_fmax,
                        seed=args.seed + 500 + ci)
                    print(f"    cfg{ci} anneal({args.anneal_T}K,{args.anneal_ps}ps)+relax: "
                          f"E {E0:.3f} -> {E1:.3f} eV (dropped {E0 - E1:.3f})")
                    write(str(rx), atoms_d)
            write(str(cdir / "config.xyz"), atoms_d)
            Ds = []
            for T in args.temperatures:
                t0 = time.time()
                D = run_md(atoms_d, calc, T, args.equilib_ps, args.prod_ps,
                           args.timestep_fs, args.friction, args.save_fs,
                           cdir / f"T{int(T)}", tuple(args.fit_window_ps),
                           seed=args.seed + 1000 * ci + int(T),
                           save_traj=args.save_traj)
                Ds.append(D)
                print(f"    d={d_actual:.2f} cfg{ci} T={int(T)}: "
                      f"D_Li={D:.3e} cm²/s  ({(time.time()-t0)/60:.1f} min)")
            arr = arrhenius(args.temperatures, Ds)
            config_results.append({"config": ci, "swaps": swaps,
                                   "D_per_T": Ds, "arrhenius": arr})
            if arr:
                print(f"    -> cfg{ci} Ea={arr['Ea_eV']:.4f} eV  D0={arr['D0_cm2_s']:.3e}")
            # incremental save (crash-safe)
            (out_root / "ensemble_results.json").write_text(json.dumps({
                "label": args.label, "v0_xyz": args.v0_xyz,
                "supercell": list(sc), "n_atoms": len(base),
                "n_Li": sum(1 for s in base.get_chemical_symbols() if s == "Li"),
                "free_anion_sites": n_sites, "temperatures": args.temperatures,
                "equilib_ps": args.equilib_ps, "prod_ps": args.prod_ps,
                "fit_window_ps": args.fit_window_ps,
                "levels": levels_out + [{
                    "disorder_target": d, "disorder_actual": d_actual,
                    "n_swaps": n_swaps, "configs": config_results}],
            }, indent=2, default=str))
        # aggregate Ea over configs at this level
        Eas = [c["arrhenius"]["Ea_eV"] for c in config_results if c["arrhenius"]]
        D0s = [c["arrhenius"]["D0_cm2_s"] for c in config_results if c["arrhenius"]]
        agg = {"disorder_target": d, "disorder_actual": d_actual,
               "n_swaps": n_swaps, "n_configs": len(config_results),
               "Ea_mean_eV": float(np.mean(Eas)) if Eas else None,
               "Ea_std_eV": float(np.std(Eas)) if Eas else None,
               "D0_mean_cm2_s": float(np.mean(D0s)) if D0s else None,
               "configs": config_results}
        levels_out.append(agg)
        if Eas:
            print(f"### d={d_actual:.2f}: Ea = {np.mean(Eas):.4f} ± "
                  f"{np.std(Eas):.4f} eV  (n={len(Eas)})")

    summary = {
        "label": args.label, "v0_xyz": args.v0_xyz,
        "supercell": list(sc), "n_atoms": len(base),
        "n_Li": sum(1 for s in base.get_chemical_symbols() if s == "Li"),
        "free_anion_sites": n_sites, "temperatures": args.temperatures,
        "equilib_ps": args.equilib_ps, "prod_ps": args.prod_ps,
        "fit_window_ps": args.fit_window_ps,
        "uma_model": args.uma_model, "uma_task": args.uma_task, "uma_inference_mode": _mode,
        "runtime_min": (time.time() - t_start) / 60,
        "levels": levels_out,
        "headline": [{"d": L["disorder_actual"], "Ea_eV": L["Ea_mean_eV"],
                      "Ea_std": L["Ea_std_eV"], "D0": L["D0_mean_cm2_s"]}
                     for L in levels_out],
    }
    (out_root / "ensemble_results.json").write_text(
        json.dumps(summary, indent=2, default=str))
    print(f"\n==== {args.label} DONE ({summary['runtime_min']:.0f} min) ====")
    for h in summary["headline"]:
        print(f"  d={h['d']:.2f}  Ea={h['Ea_eV']} ± {h['Ea_std']} eV  D0={h['D0']}")
    print(f"  → {out_root / 'ensemble_results.json'}")


if __name__ == "__main__":
    main()
