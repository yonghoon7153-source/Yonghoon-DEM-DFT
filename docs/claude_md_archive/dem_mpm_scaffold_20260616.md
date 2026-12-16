# DEM→MPM SCAFFOLD — CLAUDE.md 에서 발췌한 전문

> CLAUDE.md 의 컨텍스트 예산을 위해 본문을 옮긴 것.
> 구속력 있는 줄은 CLAUDE.md 에 원문 그대로 남아 있다.
> 발췌: 줄 · 조각 단위 남김 목록 (블록 B 제안 A) 으로 — `scripts/context_budget.py` 는 빈 줄 없는 절을 문단으로 못 나눠 거부했다.

### ★ DEM→MPM SCAFFOLD + cross-validation + frame[5] capability division (2026-06-16) ★
SOLVES the composite-absolute problem by COUPLING (not the resolved-grain MPM alone).
Full record: `docs/mpm3d_calibration.md`.  Take the REAL AM positions from the production
LIGGGHTS dump (input_real_14 → `docs/data/real14_am_scaffold.csv`, 36 AM_P + 421 AM_S, the
300-MPa-compacted final skeleton), FIX them as a grid obstacle (`--am-scaffold`, am_mask
pins v=0, NO AM material points → no OOM/CFL, exact geometry), and make SE the only MPM
material — cell-filled to a target φ (`--se-frac`, "grid SE") then plastically compacted.
AM packing = DEM's strength, SE morphology = MPM's strength.  DON'T unfreeze the AM:
(1) the dump AM are already the real 300-MPa equilibrium (unfreezing drifts off the
measured skeleton); (2) mobile rigid-AM re-introduces over-shielding (force chains shield
the SE = the 36–41 % problem); (3) fixing forces the SE to bear the load and densify.
- **CROSS-VALIDATION (n_grid=384, se_frac=0.27, servo, coh=0)**: porosity **16.7 % vs
  LIGGGHTS 15.6 %**; thickness **30.7 vs 30.28 µm**; **Tabor coverage AM_P/S 49.6/48.2 %
  vs DEM Physics 48.3/51.8 %** (Hertz 18 % confirmed too low).
  ⛔⛔ **정정 2026-09-09 (전수 감사 P0 · CDX-16) — 옛 문장 "두 독립 보정 모델이 porosity ·
  thickness · mechanical-coverage 에서 AGREE = frame[4] 교차검증" 은 철회한다.**  세 양 중
  **둘이 같은 기하를 공유**한다: AM 골격은 **DEM 자신의 출력**을 그대로 얼린 것이고, SE 씨앗은
  DEM 압축 **후** 좌표라 `solid_vol` 이 상수다 ⇒ coverage 와 porosity 의 일치는 **같은-기하
  일관성**이지 두 모델의 독립 확인이 아니다 (CDX-16 이 이 주장을 기각).  porosity 쪽은 그 위에
  **관례 오프셋 1.251 %p** 가 겹쳐 있어 (ε_sphere 로 통일하면 14.70 vs 15.63 = **0.93 %p
  과압축**) 보이던 "±1 %p" 는 **두 오차의 상쇄**였다.
  ⇒ **살아남는 것은 응력-정지 두께 하나**다 (30.7 vs 30.28 µm).  The Minnmann pure-SE anchor
  (10 % @300) still transfers as the SE **material** calibration.  ⛔ 그 앵커 자체가 `CL-94` 출처 철회 — Minnmann 2021 에 없음 · 외부 앵커 없음.
- se_frac→porosity MONOTONE (user hypothesis ✓): 0.20→21.3 / 0.27→16.7 / 0.35→7.1 %.
  cell-fill 24.84 % → 16.7 % = −8.2 %p plastic densification (MPM-only).  B3 surface-
  roughness coverage = TRANSPORT-only correction the smooth-sphere MPM correctly ignores.
- ★ 512 GRID-CONVERGENCE (2026-06-17) — the +1.2 %p gap is CONVERGED, NOT resolution.
  I hypothesised 16.7 vs 15.6 % was sub-cell SE UNDER-RESOLUTION (finer grid → SE fills AM
  interstices → lower jamming → toward 15.6).  512 (115 M pts, se_frac=0.27, servo) REFUTES
  it: porosity 384 16.7 → 512 **16.80 %** (Δ+0.1), thickness 30.71 µm, **wall_z 0.616 at
  BOTH grids** (jamming position grid-INVARIANT), coverage 49.6/48.2 → 52.5/52.9 % (rose
  ~3 %p, still in DEM Tabor 48–52 band).  WHY immovable: porosity = 1−solid/(area·(wall_z−
  FLOOR)); solid pinned (SE=se_frac, AM=scaffold) → porosity = f(wall_z) only, and wall_z
  locks at 0.616 both grids.  ⇒ the 1.2 %p is a CONVERGED constitutive-model difference
  (rigid-sphere+overlap-proxy DEM vs plastic-continuum MPM @300 MPa), so the ~1 %p frame[4]
  agreement is grid-INDEPENDENT — the STRONGER cross-validation: 1.2 %p IS the model-trust
  bound, not a res artifact.  (se_frac=0.27 = real φ_SE → keep it, report the honest gap.)
  ★★ **정정 2026-08-12 — 위 "model-trust bound" 는 반증됐다** (플래튼 정본 rev6 §31,
  `docs/mpm_platen_kinematic_stop_defect.md`).  그 1.2 %p 는 구성모델 차이가 아니라 **관례
  오프셋**이다: scaffold CSV 에서 렌즈 겹침을 쌍별로 계산하면 SE–SE 0.402 %p + AM–SE
  0.848 %p = **1.251 %p** 이고, `MPM관례(16.877) − ε_sphere(15.626) = 1.251 %p` 로 **소수
  셋째 자리까지 일치**한다 (DEM 은 ε_sphere = 구 부피 합, MPM 은 union 부기).  격자수렴
  시험은 이것을 원리적으로 못 잡는다 — 관례 오프셋은 **정의상 격자 무관**이라 384↔512 가
  같이 나오는 것이 당연하다.  ⇒ "격자 무관 = 구성모델 차이" 추론이 무효.
  ⚠ 또한 512 런은 **플래튼 속도를 맞추지 않고** 얻었다 (rev5 §28(a): n_grid>391 에서 CFL 이
  dt 를 물어 512 가 384 보다 **31 % 빠르게** 내려찍는다) → 수렴 주장 자체를 `--platen-mach`
  로 속도를 맞춰 **재확인해야 한다**.  **모든 porosity 는 ε_sphere 로 통일해 보고할 것.**
- REAL-PHYSICS knobs (not target fudges): `--protocol {servo=const-pressure dwell ≈ real
  press, hold=LIGGGHTS displacement-stop+relax}`, `--coh` (SE cold-weld+vdW adhesion =
  attractive σ in compression → changes wallP but NOT porosity: porosity is pinned by
  wall_z/jamming geometry, not SE internal stress — confirmed by a coh sweep, all 16.7 %).
  Fixed gotchas: arm-guard off for scaffold (over-compressed dense beds), CFL-safe dt +
  boundary clamp (AM-as-material preset blew up at n_grid≥384), thickness printed in µm.
- **Frame[5] capability division (concrete)**:  DEM-only = σ_ionic/e/thermal **접촉망**
  (Kirchhoff/Holm; ★2026-08-11 정정 — 복셀 σ 는 STEP3 로 MPM 도 낸다),
  percolation, coordination, tortuosity, fracture (Auerbach), force-chains, conduction
  coverage (Tabor+B3), AM packing/Furnas-dip.  BOTH (independent cross-check) = porosity,
  thickness, Tabor/mechanical coverage, stress, composition, composition→porosity trend.
  MPM-only = SE plastic morphology, plastic-strain field (degradation onset), void-fill
  mechanism, spatial stress/strain/density fields, SE bridge channel-width, pore-location
  map.  COUPLING = scaffold.  Viz: `scripts/viz_mpm_morphology.py` (x-z slice: AM+SE+void).

