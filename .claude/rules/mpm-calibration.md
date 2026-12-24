---
paths:
  - "scripts/mpm2d_*.py"
  - "scripts/mpm3d_compaction.py"
  - "scripts/mpm_*.py"
  - "scripts/cap_compaction_heckel.py"
  - "scripts/heckel_analysis.py"
  - "scripts/dem3d_plastic.py"
  - "scripts/packing_dip_model.py"
  - "scripts/porosity_*.py"
  - "scripts/plastic_coverage.py"
  - "scripts/backfill_e_se.py"
  - "scripts/dem_am_load_fraction.py"
  - "scripts/am_load_balance_jam.py"
  - "scripts/comsol_export.py"
  - "webapp/templates/single.html"
  - "docs/mpm*.md"
  - "docs/esse_calibration_2mAh_real_9.md"
---

# MPM 보정 · 기공 세는 법 · scaffold · 피복

> 쉬는 트랙의 **지킬 문단** — `CLAUDE.md` (커밋 `8c51b3878` 판 · 12-24) 에서 원문 그대로 옮겼다.  위 `paths` 의 파일을 열면 저절로 뜬다.
> 날짜를 보고 읽는다.  고치면 여기를 고친다 (`CLAUDE.md` 의 표에는 금지 줄만 있다).
> 아래의 '맨 위 DO-NOT 블록' = `CLAUDE.md` 의 MPM DO-NOT.  E_SE 1.35 = DEM 접촉 모델 · 1.53 = MPM (`scripts/mpm3d_compaction.py`) — 섞지 않는다.

2. **AM 하중분담 ②** (옛 제목 *"플래튼 정지 결함 ③ × …"* — ⛔ **③ 은 R1 §11-2 가 철회**했다:
   *"서보는 정상 작동했다 · 정지 기준 재설계는 불필요 · 큐에서 뺀다"*.  **②만 남았다.**
   맨 위 DO-NOT 블록이 최신이다) — 정본 `docs/mpm_platen_kinematic_stop_defect.md`
   (rev7 2026-09-02 에 R1 반영 — §7-1~7-7 · f_AM 검증 상태는 §7-8 2026-09-22), 실행 계약
   `docs/reviews/fam_platen_prereg_20260812.md` (**이쪽이 최신**).  ⚠ **정지만 고치면 더
   나빠진다** — ~~9.4 %~~ → **ε_sphere 1.13 %** vs 실험 15.6 % = **14.5 %p 과압축**
   (R1 완주 정착 실측, prereg §11-1 · CL-04.  옛 9.4 % 의 근거 "독립 외삽 3개" 는
   CDX-S3b-16 대로 **1.5중 계상**이었다).  ②없이 ③ 못 감 — 결론은 그대로이고 **크기가
   2.3배 더 심하다**.

### E_SE calibration — 2mAh_real_9 → KEEP E_SE = 1.35 GPa (2026-06-06)

전문(파생·표·이력) → `docs/claude_md_archive/ese_calibration_real9_20260606.md`.  아래는 **구속력 있는 줄만** 원문 그대로 (일부는 줄의 조각):

- Verdict: **keep 1.35** (≡1.5 physically + matches ~13.5% exp porosity +
  production continuity; both within LPSCl cold-press ~1–2 GPa lit range).

Note dense SE-only gives
  NEGATIVE/near-zero ε_sphere-sum (V_sphere>V_box overlap artifact) → use
  ε_union for those.

- Porosity convention: ε_sphere-sum is the PHYSICALLY CORRECT void for
  plastic compaction (material-conserving — displaced contact material
  re-emerges as a bulge, so solid = Σ original sphere vol).  ε_union assumes
  rigid geometric interpenetration → under-counts solid; it is only a sanity
  cross-check / upper bound.  In the composite the two differ by ~1.5%p
  (13.47 vs 14.98) — within noise because overlap is small (AM-shielded) →
  use ε_sphere (what webapp/production already does).

- Cross-case TRENDS are safe: every case uses the same ε_sphere convention
  and the same 5-regime capped areas, so the convention offset is uniform and
  does not distort relative trends / scaling laws.  Only mixing degenerate
  pure-SE (negative-ε) cases into a composite corpus would break a trend —
  those stay out of the production corpus.  → E_SE = 1.35 FINAL (no switch
  to 1.5; common model bias cancels in the relative comparison).

  Production E_SE/σ_y for MPM = 1.53 GPa / 0.15 GPa (2D champion; ⚠ this 2026-06-06
  "1.35/0.3" first-cut was the DEM-effective modulus, NOT the MPM champion — see
  frame [1] / champion §; mpm3d_compaction.py default = 1.53).

### ★ MPM cap/champion + dip resolution-invariance (TIMELOG 2026-06-07→08) ★

Controlling record for the SE plastic-compaction physics.  DO NOT lose this to

전문(파생·표·이력) → `docs/claude_md_archive/mpm_cap_champion_dip_20260607.md`.  아래는 **구속력 있는 문단만** 원문 그대로:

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

### ★ DPC volumetric cap × resolved-grain — CROSS-CHECK (2026-06-09) ★

Built DPC (Drucker-Prager + divergent hardening cap) as `--model dpc` in

전문(파생·표·이력) → `docs/claude_md_archive/mpm_dpc_cap_crosscheck_20260609.md`.  아래는 **구속력 있는 문단만** 원문 그대로:


### ★ WHY DEM electrode porosity OUTLIERS occur (DEM↔MPM, 2026-06-09) ★

전문(파생·표·이력) → `docs/claude_md_archive/dem_porosity_outliers_20260609.md`.  남긴 줄 없음 (전부 측정 · 해석 이력).

### ★ PER-CASE 512 matcher — wallP + 2 CORRECTIONS: dip NOT reproduced, force-chain=soft-bulk artifact (2026-06-10) ★

전문(파생·표·이력) → `docs/claude_md_archive/mpm_dem_percase512_wallp_20260610.md`.  아래는 **구속력 있는 줄만** 원문 그대로 (일부는 줄의 조각):

  • READOUT FIX (the 512 blocker): the matcher servoed to mean(prs) = a VOLUME
    average → resolution-biased (well-resolved soft SE dilutes the mean → 512
    over-compresses before the mean hits 300 MPa).  pure-SE absP collapsed 320→
    512 = 7.2→0.8 % (9×).  NEW **wallP** = wall REACTION stress
    Σ grid_m·(v+wall_vf)/(n_sub·dt·WIDTH) = boundary force/area; force balance →
    ≈ constitutive stress (GPa), dx/n_sub/ρ cancel → resolution-invariant AND
    the TRUE experimental BC (press AT 300 MPa).  pure-SE wallP 320/512 = 23.5/
    12.7 % (512 ≈ ~~Minnmann~~ 10 [`CL-94` 출처 철회]); the 320→512 shift is genuine small-SE plastic-
    flow under-resolution that CONVERGES (768), NOT the absP artifact.  (f50
    self-normalised = 22%, TREND-only, rejected for absolute; --readout {f50,
    wallP,absP}, ⚠ CODE default = f50 (trend-only, ~22%); pass --readout wallP for the
    512 absolute porosity (~12.7%) — mpm_dem_match.py argparse default is f50, not wallP.)

  • ★ CORRECTION 1 — the FORCE-CHAIN was a SOFT-BULK ARTIFACT, NOT a continuum
    limit (earlier "FORCE-CHAIN LIMIT, frame[4], 768 can't fix" was WRONG):
    the 18× E softening softened the SE BULK modulus too, so under 300 MPa the
    soft SE volumetrically squishes/escapes → big rigid AM forms ARTIFICIAL force
    chains bearing the load at high porosity (52–56 %, +35 vs DEM).  REAL SE (bulk
    24 GPa ≫ 300 MPa) is near-incompressible → no such chain.  --nu-se raises SE
    Poisson→~0.49 (stiff BULK + soft shear = volume-preserving granular flow) →
    the force chain DISSOLVES: AM-rich rSE=0.5 outliers 22→2 (the 2 left are
    ultra-dense-DEM 3–4 %, a different thing).  full-132 @512 nu0.49: rSE≤0.5
    mean|Δ| 8.5→4.6, bias +5.3→+2.1.  ⇒ softening is NOT irreducible on the BULK
    axis — only the SHEAR softening is the granular-rearrangement proxy; softening
    bulk was an unintended side effect.  CAVEAT: nu0.49 OVER-stiffens comparable-
    size (rSE1.0 0→+5.7, rSE1.5 +5→+10) → nu~0.45–0.49 is a production-ABSOLUTE
    lever, not a global optimum; and nu0.49 morphology-vs-SEM is UNVERIFIED (nu is
    bulk, SEM morphology is shear-driven → likely intact, must confirm).
  • ★ CORRECTION 2 — the FURNAS DIP is NOT reproduced by the plastic MPM (earlier
    "DIP CO-LOCATES" headline was WRONG — a median-CROSSING misread as a shared dip):

DEM (or de Larrard geometric) OWNS the dip; the resolved-grain
    plastic MPM cannot, at any calibration.

⇒ MPM = morphology /
    plastic-mechanics; DEM (or de Larrard geometric) = porosity / dip / transport.
    For porosity-incl-dip use DEM, NOT the resolved-grain plastic MPM.  wallP @512
    (nu0.49) gives a usable production-ABSOLUTE porosity (rSE≤0.5 mean|Δ| 4.6 %p,
    force-chain gone) but NOT the dip/trend.

### ★ 3D MPM compaction — 3-fix calibration + pure-SE Minnmann + composite (2026-06-16) ★

전문(파생·표·이력) → `docs/claude_md_archive/mpm3d_compaction_calibration_20260616.md`.  아래는 **구속력 있는 줄만** 원문 그대로 (일부는 줄의 조각):

Production LOCKED defaults: **E_SE=1.53, ν_SE=0.49, σ_y=0.30, target=0.30 GPa,
readout=wallP**.

      ⚠ **K↔B₀ 로만 비교할 것** — 구 표기 "K 25.5 ≈ real LPSC bulk 24" 의 24는 **영률 E**
      (Sakuda 2013) 라 비교 대상이 틀렸다 (값이 우연히 가까웠을 뿐).  우리 DFT 의
      (E_VRH 22.06, B₀ 26.23) 쌍은 **ν = 0.360** 을 함축하고 그때 실제 μ = 8.11 GPa →
      우리 μ 0.5134 는 **15.8배 연화** (기존 "18배" 는 ν=0.30 가정의 μ 9.23 기준).
      ⚠ ν=0.3 자체는 **DEM 접촉모델 입력값**이라 무해하다 (E* 에만 들어가는 2차 인자 —
      0.30→0.360 시 E* +3.8~4.5 %, 겹침 δ −3 % = 18배 연화 앞에서 무시 가능).
      문제는 **그 값에서 K·μ 를 유도해 "물성"으로 적을 때**다: SDCP Methods SI 표의
      "ν ≈ 0.3 (K ≈ 20, μ ≈ 9.2)" 에서 K 20 은 우리 DFT B₀ 26.23 과 24 % 어긋난다.
      ⇒ **물성 행은 DFT 쌍 (B₀ 26.23, ν 0.360, μ 8.11), ν 0.3 은 DEM 설정에만** 두고 분리.

→ MPM owns the plastic densification increment +
  composition trend; composite ABSOLUTE stays with de Larrard/DEM.  DON'T chase the
  composite absolute with the resolved-grain MPM — packing-limited, not a plasticity limit.

### ★ DEM→MPM SCAFFOLD + cross-validation + frame[5] capability division (2026-06-16) ★

전문(파생·표·이력) → `docs/claude_md_archive/dem_mpm_scaffold_20260616.md`.  아래는 **구속력 있는 줄만** 원문 그대로 (허공을 가리키던 '위 · 아래' 1 곳만 보관 파일로 고침):

AM packing = DEM's strength, SE morphology = MPM's strength.  DON'T unfreeze the AM:
(1) the dump AM are already the real 300-MPa equilibrium (unfreezing drifts off the
measured skeleton); (2) mobile rigid-AM re-introduces over-shielding (force chains shield
the SE = the 36–41 % problem); (3) fixing forces the SE to bear the load and densify.

  ⛔⛔ **정정 2026-09-09 (전수 감사 P0 · CDX-16) — 옛 문장 "두 독립 보정 모델이 porosity ·
  thickness · mechanical-coverage 에서 AGREE = frame[4] 교차검증" 은 철회한다.**  세 양 중
  **둘이 같은 기하를 공유**한다: AM 골격은 **DEM 자신의 출력**을 그대로 얼린 것이고, SE 씨앗은
  DEM 압축 **후** 좌표라 `solid_vol` 이 상수다 ⇒ coverage 와 porosity 의 일치는 **같은-기하
  일관성**이지 두 모델의 독립 확인이 아니다 (CDX-16 이 이 주장을 기각).  porosity 쪽은 그 위에
  **관례 오프셋 1.251 %p** 가 겹쳐 있어 (ε_sphere 로 통일하면 14.70 vs 15.63 = **0.93 %p
  과압축**) 보이던 "±1 %p" 는 **두 오차의 상쇄**였다.
  ⇒ **살아남는 것은 응력-정지 두께 하나**다 (30.7 vs 30.28 µm).  The Minnmann pure-SE anchor
  (10 % @300) still transfers as the SE **material** calibration.  ⛔ 그 앵커 자체가 `CL-94` 출처 철회 — Minnmann 2021 에 없음 · 외부 앵커 없음.

  ★★ **정정 2026-08-12 — 보관 파일 "512 GRID-CONVERGENCE" 문단의 "model-trust bound" 는 반증됐다** (플래튼 정본 rev6 §31,
  `docs/mpm_platen_kinematic_stop_defect.md`).  그 1.2 %p 는 구성모델 차이가 아니라 **관례
  오프셋**이다: scaffold CSV 에서 렌즈 겹침을 쌍별로 계산하면 SE–SE 0.402 %p + AM–SE
  0.848 %p = **1.251 %p** 이고, `MPM관례(16.877) − ε_sphere(15.626) = 1.251 %p` 로 **소수
  셋째 자리까지 일치**한다 (DEM 은 ε_sphere = 구 부피 합, MPM 은 union 부기).  격자수렴
  시험은 이것을 원리적으로 못 잡는다 — 관례 오프셋은 **정의상 격자 무관**이라 384↔512 가
  같이 나오는 것이 당연하다.  ⇒ "격자 무관 = 구성모델 차이" 추론이 무효.
  ⚠ 또한 512 런은 **플래튼 속도를 맞추지 않고** 얻었다 (rev5 §28(a): n_grid>391 에서 CFL 이
  dt 를 물어 512 가 384 보다 **31 % 빠르게** 내려찍는다) → 수렴 주장 자체를 `--platen-mach`
  로 속도를 맞춰 **재확인해야 한다**.  **모든 porosity 는 ε_sphere 로 통일해 보고할 것.**

### ★ SE-DUMP scaffold — porosity/thickness EMERGE (no targeting) + coverage ground-truth (2026-06-17) ★

전문(파생·표·이력) → `docs/claude_md_archive/se_dump_scaffold_20260617.md`.  아래는 **구속력 있는 줄만** 원문 그대로:

  ★★ **정정 2026-08-12 — "EMERGE (no targeting)" 는 하향 조정됐다** (플래튼 정본 rev3 §17 ·
  rev4 §22 · rev6 §31).  세 겹으로 무너진다:
  ① **porosity 는 정지 프레임의 함수일 뿐이다.**  속도 사다리(`--sub` 40/80/160, 변형 이력
     동일)에서 porosity 14.38 → 12.76 → **11.08 %** 로 계속 내려가고 수렴하지 않는다.
     sub=80 궤적의 frame 15 가 **정확히 15.93 %**, frame 17 이 14.38 % — 앵커값은 물리가
     아니라 **정지 시점**이 정한 값이었다.
  ② **이 모델의 정직한 준정적 답은 ε_sphere 1.13 %** 다 — ~~"~9.4 %, 독립 외삽 3개 일치"~~ 는
     **2026-08-12 R1 완주로 반증됐다** (prereg §11-1 · CL-04: h0·h1 **둘 다 기각**).  외삽 3개는
     같은 궤적의 같은 외삽이라 **1.5중 계상**이었다 (CDX-S3b-16).  실험 15.6 % 대비
     **14.5 %p 과압축**이고, "첫 접촉에서 얼어붙는" 플래튼 결함이 그것을 **우연히 상쇄**하고
     있었다.  ⇒ 방향은 그대로, **크기는 2.3배 더 심하다**.
  ③ 공통 관례(ε_sphere)로 읽으면 15.93 이 아니라 **14.70 vs DEM 15.63 = 0.93 %p 과압축**이다
     (관례 오프셋 1.251 %p, 위 정정 참조) — "0.3 %p 일치" 는 **두 오차의 상쇄**였다.
  ⇒ scaffold 런에서 **porosity 는 독립 정보를 담지 않는다**: `solid_vol` 은 씨앗 시점에 DEM
     dump 로 고정된 상수이고 MPM 의 유일한 출력은 `wall_z` 다.  플래튼을 DEM 높이에 두면
     ε_sphere 는 DEM porosity 를 **반드시** 돌려준다(산술).  **진짜 반증 가능한 MPM 산출물은
     응력-정지 두께 하나**다 (29.95 vs 30.28 µm).  실행 계약: `docs/reviews/fam_platen_prereg_20260812.md`.
- COVERAGE ground-truth (geometric, MPM-independent — Fibonacci AM-surface + SE-centre KDTree):
  SE touching AM (gap≤0)=**16 %≈Hertz 18**; within 0.14 µm (1 vox)=**49 %≈Tabor 52**.  BOTH DEM
  values validated (contact vs plastic-spread).  ⇒ cell-fill 52 % was NOT inflated (= geometric
  Tabor); the mpm3d --se-dump raw 26 % is an UNDER-COUNT (discrete-point "adjacent-cell" measure
  has sampling holes).  Report 16 (Hertz) / 52 (Tabor), NOT 26.

### ★ MPM scaffold porosity 신뢰성 regime map + AM-freeze 근거 (2026-06-26) ★

전문(파생·표·이력) → `docs/claude_md_archive/mpm_scaffold_regime_map_20260626.md`.  아래는 **구속력 있는 줄만** 원문 그대로:

- **AM을 freeze하는 4 근거** (=AM에 물리 주면 안 되는 이유): ① frame[5] AM load-bearing은 rigid 접촉망
  현상 = DEM 영역, 연속체 MPM은 rigid 점접촉 표현 불가; ② mobile-rigid AM 넣으면 force-chain over-shielding
  36–41% (반대 비물리); ③ AM-as-material CFL/OOM blow-up (n_grid≥384); ④ DEM AM이 이미 검증된 300MPa 골격
  → 움직이면 drift.
- **신뢰성: 105 중 80개(76%) DEM↔MPM cross-validated (|gap|≤4%p)** = 신뢰 (real_14 16.7↔15.6↔exp anchor).
  실패는 **양 끝 두 corner에 국한, 반대 방향**: (a) **mono-large(10:0)+thin(1–2mAh)** → MPM 과압축
  [COLLAPSE(MPM<3,→DEM) 또는 BRACKET(target 도달했지만 MPM 하한/DEM 상한, anchor 없음, 진실 사이)];
  (b) **SE-rich(SE/sol≳50%)** → DEM ε_sphere 과압축(overlap artifact) → MPM 신뢰.  ★대조: 같은 SE/sol라도
  8mAh mono-large는 gap~0(일치), thin만 분기 → 두께(AM-obstruction)+DEM-loose가 판별.
- **porosity lock/clamp = 신뢰성 0 (조작).**  정답은 clamp가 아니라 **regime-gate**(옳은 모델 선택)+
  **DEM↔MPM 일치(|gap|≤4)를 validity 증명서로 노출**.  gap 부호로 어느 모델이 무너졌는지 진단.
  ★★ **정정 2026-08-12 — "일치 = validity 증명서" 는 hold 시대에 성립하지 않는다** (플래튼 정본
  rev6 §31, §8 "왜 지금까지 안 보였나").  **씨앗이 정답을 인코딩한다**: SE 씨앗은 `atom_2060000`
  = DEM 압축이 **끝난** 좌표이고 `solid_vol` 은 그 시점에 고정된 상수다.  스트로크가 갭+슬랙
  규모라 **운동학적 정지도 DEM ±1 %p 에 착지**한다 — 반례가 P:S 1차 런 자신(운동학 정지 확정인데
  |gap| ≤ 0.7 %p).  ⇒ **일치를 증명서로 쓰면 순환**이다.  `clamp 금지`·`regime-gate` 는 유지하되,
  증명서 역할은 **판별력 있는 검사**로 옮긴다: 갭-예측 정지 프레임 N · **정착 wallP vs target** ·
  속도 사다리 수렴.  (servo 양방향 경로는 정지 근방 왕복으로 자기보정하므로 이 진단의 직접
  사정권 밖 — 등급이 다르다.)
- **트랜드**: 중간 robust; SE-poor/mono-large 끝은 DEM 트랜드(Furnas rebound), SE-rich 끝은 MPM.  raw-MPM
  전구간 사용 금지(mono-large rebound를 과압축이 지움).  ★정정: a9_50 p10 MPM 9.31%는 over-compression
  CONFOUND → frame[3] "plastic erases dip"의 깨끗한 증거는 standalone 2D champion이지 scaffold p10 아님
  (docs/a9_50_ps_sweep_vs_bimodal266.md §발견3 caveat).

  ★★ 정정 2026-08-11 (Codex 적대리뷰 Q2/Q6): "v1 production = Love-Weber AM-AM 확정"은 **과한 서술**이었다.
  두 **운용 규약**이 있고 어느 쪽도 정확한 플래튼 반력 분율로 검증되지 않았다 — (a) contact-network-only
  `σzz^AM-AM/σzz^total`(SE-rich 자동 ~0 = 퍼콜 게이팅), (b) symmetric phase-virial `Σ_AM σzz_p/Σ_all`
  = **(a) + 0.5·share_AM-SE**(4압력 실측 항등식 ±0.0005; 분산 AM 응력집중 포함 → **자동 게이트 아님**).
  둘 사이는 **운용상 민감도 구간**(엄밀 상·하한 아님).  ★ "DEM 재실행 불필요(overlap→Hertz 재구성)"도 **철회**:
  Hertz 추정기는 4압력에서 실측 대비 **1.30–1.36× 과대**(이력의존 hooke/hysteresis를 정적 스냅샷으로 재구성)
  → 사용 금지.  실측엔 **contact dump**(`pair/gran/local`, AM-AM 규약) 또는 **atom dump c_strs[3]**(phase 규약)이
  필요.  실측 4점: AM-AM 0.517/0.598/0.675/0.620 · phase 0.726/0.768/0.794/0.763 (P=100/200/300/600).
  corner에만 적용(production bimodal은 f_AM=0).  _10 corner 런은 **0 / AM-AM / phase 세 팔**로 검증 대기.

### ★ MPM coverage PLASTIC vs RIGID — why the value is USABLE (2026-06-21) ★

전문(파생·표·이력) → `docs/claude_md_archive/mpm_coverage_plastic_vs_rigid_20260621.md`.  아래는 **구속력 있는 줄만** 원문 그대로:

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
