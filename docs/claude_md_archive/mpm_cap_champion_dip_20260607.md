# MPM cap/champion — CLAUDE.md 에서 발췌한 전문

> CLAUDE.md 의 컨텍스트 예산을 위해 본문을 옮긴 것.
> 구속력 있는 줄은 CLAUDE.md 에 원문 그대로 남아 있다.
> 발췌 도구: `scripts/context_budget.py` (제약 유실 시 거부).

### ★ MPM cap/champion + dip resolution-invariance (TIMELOG 2026-06-07→08) ★
Controlling record for the SE plastic-compaction physics.  DO NOT lose this to
context compaction again (this section exists BECAUSE compaction dropped it once).

SE mechanical parameters — 3 layers (not just one E_eff):
  • real bulk:        E=24 GPa, σ_y 0.05–0.30 GPa (LPSCl single-crystal lit).  ⚠ σ_y 범위 = [미확인 · 카드 없음] (`SELF-160` · 위 frame [1] 의 같은 표지).
  • DEM effective:    E_eff=1.35 GPa (18× softened); Heckel σ_y_eff≈46 MPa.
  • MPM champion:     E_eff=1.53 GPa, σ_y=0.15 GPa (softened-J2) — matches SEM
                      (vis_zoom ④) + pure-SE ≈86%.  ★ HELD / 유보 (workaround).

Two cap-calibration lines (가)/(나):
  • (가) resolved-grain MPM (uma ~/work/mpm/, PUSH PENDING — uma no GitHub auth).
    CODE READ 2026-06-08:
      - mpm2d_PS_pressure.py = ★CHAMPION run: lame(1.53,0.30)+YIELD_SE=0.15
        (E=1.53/σ_y=0.15), HARD_SE=10 work-hardening, von-Mises J2 (+0.5·tr →
        STILL isochoric, NO cap).  Over-compression blocked by wall_floor=
        top_full+0.002 (geometric full-pack clamp, NOT a cap).  Readout =
        Pcur=mean(prs) = COMMON Pmean (resolution-biased — the very problem
        mpm2d_jamming fixed with a self-normalised readout).
      - mpm2d_real9.py = real E=24/σ_y=0.30 J2 attempt (also no cap).
    RESULTS (uma):
      - dbg320.log: pure-SE (AM0) @300MPa = 11.4% porosity ✓ (≈ ~~Minnmann~~ [`CL-94` 출처 철회]
        300→10%).  450/600MPa readouts = 0.0 are SENTINELS (out.get default —
        soft SE can't build 450+MPa mean-pressure before the wall hits
        wall_floor; NOT real 0%).  The old npy AM0=0/0/0 were these sentinels —
        my earlier "over-densify" reading was WRONG.
      - vis_/viszoom_E1.53_sy0.15.png morphology MATCHES SEM (core-preserved +
        boundary-flattening).
      - RIGID/RCP mpm2d_PS_rcp.npy → Furnas dip @ AM~70-80 wt%, all 5 P:S
        (10:0@0.3: AM80=23.6 min,AM90=32,AM100=39) — cross-validates
        mpm2d_jamming + de Larrard geometry.
    ⇒ champion 1.53/0.15 VALIDATED on BOTH morphology (SEM) AND the pure-SE
    porosity anchor (300→11.4%).  Softening E 24→1.53 is the PHYSICAL proxy for
    granular rearrangement/GB-slide/micro-fracture (frame [2], triple cross-
    validated); real E=24 (mpm2d_real9) UNDER-densifies (33–38%, too stiff) and
    is NOT more physical (MPM continuum lacks the contact network those
    mechanisms need — frame [1] LIMITS).
    OPEN: (i) plastic DIP full sweep (AM 0..100) not yet run — only endpoints;
    (ii) common-Pmean readout returns 0.0 for unreached high P → use
    self-normalised readout (mpm2d_jamming) or report por@max-P.  DISCUSS.
  • (나) homogenized REV Drucker-Prager-CAP — scripts/cap_compaction_heckel.py.
    real E=24, plastic VOLUMETRIC compaction, p_c diverges at φ_min → physical
    residual porosity.  Clean multi-pressure Heckel (100→13.9/300→10.0/600→8.3%,
    ~~Minnmann~~ 300→10% anchor [`CL-94` 출처 철회 — 외부 앵커 없음]; φ0=0.5, φ_min=0.03, b=2.5) but NO dip (0D).
    COMPANION reference for the target curve, NOT the chosen path.

WHY 1.53/0.15 is HELD: softening E 24→1.53 is a workaround for J2's missing
plastic volume change.  "더 맞는 물리" = real E=24 + a proper volumetric cap so
(가) keeps the dip AND stops at a physical residual porosity instead of 0.
OPEN: confirm (가) cap status / cap strategy — DISCUSS, do NOT solo-decide.

Dip resolution-invariance — CONFIRMED (docs/mpm_dip_resolution_invariance.md):
  • grid-free geometric (de Larrard, self-validated to Furnas ideal): dip @
    AM 85–90 wt%, robust across β 0.64–0.88 AND P:S 7:3/5:5/3:7.
  • rigid-jamming MPM (scripts/mpm2d_jamming.py, E=24, self-normalised readout)
    320 vs 512: shape identical (Pearson ≥0.992; dip pinned AM95% both res; all
    3 P:S).  Resolution shifts only a ~5%p constant offset, converging toward
    the grid-free geometry.  → dip trend resolution-invariant (frame [3]),
    cross-validated by 2 independent tools (frame [4]).
  • mpm2d_jamming readouts f05(early/geometric)…f50(deep/plastic); --e-se /
    --yield-se test plastic-SE dip survival.  PLASTIC-SE dip test DONE
    2026-06-08 (champion E=1.53/σ_y=0.15, 320 vs 512):
      - Absolute porosity now REALISTIC: f50 512 = 9–16% (AM90 10.6%) ≈
        ~~Minnmann~~/exp ~10–16% [`CL-94` 출처 철회 — 순수 SE 실험값 아님] (vs rigid 30–50%) — plasticity truly densifies.
      - dip APPEARS (min AM70–90, uptick AM100) BUT attenuated + LESS
        resolution-invariant: Pearson(320,512) f05=0.89 / f50=0.80 (vs rigid
        0.99); dip location shifts (f50 320@85 vs 512@70).  Deeper compaction
        (f50) is LESS invariant than early (f05) → plasticity erodes the
        resolution-invariance.
      - PHYSICS: clean resolution-invariant dip is a GEOMETRIC property
        (rigid); plastic flow of the small SE (resolution-sensitive) partially
        erases the dip AND its resolution-invariance (frame [3] quantified +
        new finding).  → champion plastic = real porosity/morphology;
        geometry/rigid = clean dip trend (frame [5] division).
      - 768 CONVERGENCE (2026-06-08): Pearson(512,768) f50 = 0.94 (UP from 0.80
        at 320,512); dip pinned AM70 at BOTH 512 & 768; f50 abs 8–9% ≈ exp.
        ⇒ the plastic dip's grid-sensitivity is an UNDER-RESOLUTION artifact of
        the small SE — as the grid refines (768) the SE plastic flow converges
        and the plastic dip BECOMES resolution-invariant too.  (f50 does NOT
        converge to the geometry curve — plastic densifies BELOW rigid packing,
        as expected.)  MPM 4-step COMPLETE: rigid-invariant / plastic-converges /
        champion morphology+porosity validated / cap dead-end.

