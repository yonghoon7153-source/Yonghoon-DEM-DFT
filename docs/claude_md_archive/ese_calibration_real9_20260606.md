# E_SE calibration — 2mAh_real_9 — CLAUDE.md 에서 발췌한 전문

> CLAUDE.md 의 컨텍스트 예산을 위해 본문을 옮긴 것.
> 구속력 있는 줄은 CLAUDE.md 에 원문 그대로 남아 있다.
> 발췌: 줄 · 조각 단위 남김 목록 (블록 B 제안 A) 으로 — `scripts/context_budget.py` 는 빈 줄 없는 절을 문단으로 못 나눠 거부했다.

### E_SE calibration — 2mAh_real_9 → KEEP E_SE = 1.35 GPa (2026-06-06)
Decision DONE.  Compared E_SE = 1.35 / 1.5 (×3 seeds) / 2.0 GPa on
`input_2mAh_real_9` (bimodal, AM:SE 82:18, P:S 7:3, 300 MPa).  Full measured
data + verdict: `docs/esse_calibration_2mAh_real_9.md` +
`docs/data/esse_calibration_2mAh_real_9.csv`.
- **1.35 ≡ 1.5 — identical regime** across structure, mechanics, transport.
  overlap 1.75 vs 1.74% and ⟨δ⟩ 0.0739 vs 0.0743µm are the SAME (1.35 sits
  mid-band of the 1.5 three-seed spread) → E_SE 1.35↔1.5 does not change
  compaction mechanics.
- ε_sphere: 1.35=13.47%, 1.5=12.77±0.31% (3 seeds 12.64/13.19/12.47),
  2.0=15.01%.  Non-monotonic; the 1.35–1.5 +0.7%p gap is a single-seed
  PACKING offset (plate stopped 0.3µm higher), NOT an E effect (overlap same).
- σ_ionic tracks POROSITY not E (ε↓ → σ_ionic↑ monotone: σ_ionic_P
  0.108/0.114/0.127 for ε 13.47/13.19/12.47).
- Dead-AM warning (f_AM^cc<80%) is seed-borderline, NOT 1.35-specific:
  1.35=71%, 1.5-S3=77.5% (also ⚠), 1.5-S2=82%.  StageE σ_e (1.056–1.087) and
  κ (7.5–8.1) constant — AM-network spread washes out post-StageE.
- **Only 2.0 is distinct** (overlap 1.38 −21%, ε +2.2%p — stiffer) → rejected.
- Verdict: **keep 1.35** (≡1.5 physically + matches ~13.5% exp porosity +
  production continuity; both within LPSCl cold-press ~1–2 GPa lit range).
- Cronau overlap gap RESOLVED (2026-06-06, SE-only validation): composite
  SE overlap 1.75% looked << Cronau 5–10% floor, but PURE-SE @ 1.35 GPa
  (SE load-bearing, lens approx EXACT) gives overlap 11–12% across 2 loadings
  (SE 20vol% 12.13%, SE 25wt% 11.44%; ⟨δ⟩ ≈ 11% of diameter) — i.e. AT/above
  Cronau.  → 1.35 GPa SE material model reproduces the Cronau plastic floor;
  the composite's low 1.75% is correct AM load-SHIELDING (rigid 140 GPa AM
  skeleton carries the 300 MPa, SE only lightly loaded), NOT a model defect.
  The 1.75% ↔ 12% gap quantifies AM shielding.  Note dense SE-only gives
  NEGATIVE/near-zero ε_sphere-sum (V_sphere>V_box overlap artifact) → use
  ε_union for those.  Data appended to docs/data/esse_calibration_2mAh_real_9.csv.
- Porosity convention: ε_sphere-sum is the PHYSICALLY CORRECT void for
  plastic compaction (material-conserving — displaced contact material
  re-emerges as a bulge, so solid = Σ original sphere vol).  ε_union assumes
  rigid geometric interpenetration → under-counts solid; it is only a sanity
  cross-check / upper bound.  In the composite the two differ by ~1.5%p
  (13.47 vs 14.98) — within noise because overlap is small (AM-shielded) →
  use ε_sphere (what webapp/production already does).
- Over-compression is capped in the CONTACT-AREA metric, not porosity: the
  5-regime decomposition (`network_conductivity.py:240-264`)
  A_physics = max(lower[A_hertz=πR*δ, A_ligg], min(caps[A_tabor=F/H,
  A_volume=V/h_min, A_geom=2πR_min²])).  The min(caps) ceiling stops a
  deeply-overlapped contact from over-reporting area → coverage stays
  physical even where ε_sphere would go negative.  (Same over-compression
  problem the porosity method hits, already solved on the area side.)
- Elastic-model caveat (resolved): hooke/hysteresis loading is ~linear-Hertz,
  so it UNDER-deforms vs true plasticity (no local pressure cap at H → reaches
  300 MPa target with less overlap).  This is exactly why E_eff is softened
  18× (24→1.35 GPa): the softening compensates the elastic under-deformation
  so the model compacts like real plastic powder — independently confirmed by
  the pure-SE Cronau match (11-12% overlap).  Stage-E Physics (Tabor+volume)
  area re-derivation is the 2nd correction layer (elastic overlap → plastic
  area).  Residual approximation (low impact): composite AM↔SE load split
  assumes elastic-stiffness routing ≈ plastic routing.
- Cross-case TRENDS are safe: every case uses the same ε_sphere convention
  and the same 5-regime capped areas, so the convention offset is uniform and
  does not distort relative trends / scaling laws.  Only mixing degenerate
  pure-SE (negative-ε) cases into a composite corpus would break a trend —
  those stay out of the production corpus.  → E_SE = 1.35 FINAL (no switch
  to 1.5; common model bias cancels in the relative comparison).
- E_eff = 1.35 GPa CROSS-VALIDATED by independent true-plastic MPM (2026-06-06).
  Built a GPU MPM (Taichi, von Mises/J2 plasticity, scripts/mpm*.py — 2D/3D,
  AM rigid + SE plastic) as an INDEPENDENT compaction reference.  pure-SE
  calibration sweep @300 MPa:
    • E_SE = 24 (bulk single-crystal): porosity 33–38% — stuck near RCP
      (σ_y barely matters); too stiff → builds pressure before densifying.
    • E_SE = 1.35 (DEM effective): porosity ~8% — matches DEM ε_union ~10% /
      experiment ~10–15%.
  KEY findings: (1) the BULK MODULUS E is the dominant lever, NOT σ_y;
  (2) the SAME 18× softening (24→1.35) that DEM uses is INDEPENDENTLY required
  by the MPM to densify realistically.  Physical reason: neither a rigid-sphere
  DEM nor a single-phase MPM continuum captures granular rearrangement /
  grain-boundary sliding / brittle fracture, so both must LUMP those missing
  mechanisms into an effective (softened) modulus.  → E_eff=1.35 is physically
  justified, not arbitrary.  THIRD independent confirmation of the softening
  (after pure-SE Cronau overlap and plastic-vs-rigid).
  MPM also reproduced: void-filling plastic flow (porosity drops BELOW RCP via
  volume-preserving shape change), plastic SE densifies ~14%p more than rigid
  SE, and the Furnas dip emerges only at the real 12:4:1 size ratio (bimodal).
  Production E_SE/σ_y for MPM = 1.53 GPa / 0.15 GPa (2D champion; ⚠ this 2026-06-06
  "1.35/0.3" first-cut was the DEM-effective modulus, NOT the MPM champion — see
  frame [1] / champion §; mpm3d_compaction.py default = 1.53).
  CAVEAT: MPM is a continuum → NO explicit contact network → it validates
  mechanics/porosity but does NOT replace the DEM **contact-network** σ (Holm
  협착 per contact).  ★ 정정 2026-08-11: "DEM = transport, MPM = mechanics" 는 이
  시점(6월) 서술이다.  STEP3 복셀 FV 솔버 도입 후 MPM 도 σ_ion/σ_e/k 를 낸다 —
  다른 이산화의 **독립 두 번째 측정**이지 DEM 접촉망 σ 의 대체가 아니다.  frame[5] 표 참조.

