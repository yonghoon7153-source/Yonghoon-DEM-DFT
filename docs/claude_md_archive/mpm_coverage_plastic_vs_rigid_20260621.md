# MPM coverage PLASTIC vs RIGID — CLAUDE.md 에서 발췌한 전문

> CLAUDE.md 의 컨텍스트 예산을 위해 본문을 옮긴 것.
> 구속력 있는 줄은 CLAUDE.md 에 원문 그대로 남아 있다.
> 발췌: 줄 · 조각 단위 남김 목록 (블록 B 제안 A) 으로 — `scripts/context_budget.py` 는 빈 줄 없는 절을 문단으로 못 나눠 거부했다.

### ★ MPM coverage PLASTIC vs RIGID — why the value is USABLE (2026-06-21) ★
Closes the "값도 바뀌고" coverage saga.  Full record: docs/mpm_coverage_plastic_vs_rigid.md
+ docs/data/mpm_coverage_plastic_vs_rigid.csv.  Report TWO settings-independent measures at
the SAME bands (Hertz 0.13 / Tabor 0.26 µm); their difference = the MPM's unique plastic
conforming (a rigid-sphere DEM has zero of it):
  • RIGID (geometric_coverage) = AM surface → SE SPHERE surface gap, ANALYTIC (no point
    cloud / n_vox / subsample) → invariant by construction; stable 0.1 %p over n_samp 800–10000.
  • PLASTIC (deformed_coverage, run at ALL SE points `--cov-sub 0`) = AM surface → nearest
    DEFORMED SE material point.  All-points = NO subsample → fully determined by the SE cloud.
    (r_pt = ½-median-NN band correction makes a SURFACE cloud subsample-invariant but only
    APPROXIMATELY for the volume-filling MPM cloud → that's WHY production runs all-points.)
  • ⚠ NEVER report the voxel-adjacency `coverage_AM_*_mpm_pct` (~26 %) — density/n_vox-bound,
    does NOT converge; it is a preview artifact.  The cov_method field = plastic_deformed_vs_
    rigid_geometric (was a stale `geom` NameError, fixed 2026-06-21 — payload crashed AFTER a
    good compaction, no mpm_payload.json saved; one-line `geom`→`geom_rigid` fix).
- MODEST plastic increment is CORRECT physics, not a defect: (1) near-contact bands → rigid
  packing already wins most coverage, plastic only mops the margin (Tabor Δ < Hertz Δ as
  expected); (2) σ_y=0.30 GPa = the 300 MPa press → SE on its yield point, moderate flow not
  liquid smear; (3) AM-rich shields the SE AND its flow closes SE–SE bulk voids (porosity loose
  24.4→15.9 %, −8.5 %p) not AM wrapping.  Plastic's DRAMATIC signatures are porosity void-fill
  + morphology (SEM), NOT near-contact coverage.
- input_S_1 (SE-rich) vs real_14 (AM-rich) PROVES load-shielding on the coverage axis:
  S_1 plastic 70/91 vs rigid 60/87 (Δ +10/+4); real_14 AM_P plastic 52/74 vs rigid 46/70
  (Δ +6/+3, PERIODIC RVE — porosity held 15.93→15.91 %, AM_P plastic 51/73→52/74; rigid
  unchanged = same scaffold geometry).  SE-rich covers MORE (even rigid) AND its plastic
  increment is 2× bigger — because SE-rich SE is load-BEARING (full pressure → flows more)
  while AM-rich SE is load-SHIELDED by the rigid AM skeleton.  predicted real_14 ~50/73 →
  measured 52/74 (hit).  (input_S_1 is pre-periodic walls-RVE; periodic bump ~+1–3 %p does
  not change the SE-rich>AM-rich direction.)  MPM is NOT "failing
  to represent coverage" — the plastic increment IS the MPM-only value, and it behaves correctly
  across the SE-rich→AM-rich contrast.

