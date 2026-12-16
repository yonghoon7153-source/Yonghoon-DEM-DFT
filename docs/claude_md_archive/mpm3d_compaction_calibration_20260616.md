# 3D MPM compaction — CLAUDE.md 에서 발췌한 전문

> CLAUDE.md 의 컨텍스트 예산을 위해 본문을 옮긴 것.
> 구속력 있는 줄은 CLAUDE.md 에 원문 그대로 남아 있다.
> 발췌: 줄 · 조각 단위 남김 목록 (블록 B 제안 A) 으로 — `scripts/context_budget.py` 는 빈 줄 없는 절을 문단으로 못 나눠 거부했다.

### ★ 3D MPM compaction — 3-fix calibration + pure-SE Minnmann + composite (2026-06-16) ★
Built/calibrated the production 3D MPM `scripts/mpm3d_compaction.py` (MLS-MPM, von
Mises J2, GPU/Taichi) — the 3D companion to the 2D champion.  Full record:
`docs/mpm3d_calibration.md`.  Anchors are OURS (~~Minnmann~~ pure-SE ~10 % @ 300 MPa [`CL-94` 출처 철회 — 우리 보정 수렴값 · 외부 앵커 없음]; our
rigid 3D DEM composite 36–41 %; de Larrard ~20 %), NOT the EA review paper.
Production LOCKED defaults: **E_SE=1.53, ν_SE=0.49, σ_y=0.30, target=0.30 GPa,
readout=wallP**.
- First GPU runs over-compressed pure-SE to **0 %**.  THREE independent fixes:
  (1) **wallP readout** = platen reaction Σ m·(v−v_wall)/(dt·area) (boundary force
      balance, resolution-invariant, true BC) replaces the volume-mean σzz, which is
      resolution-biased — direct proof: once dense, wallP=1.08 GPa vs volume-mean
      σzz=0.09 (12× dilution).  `--readout sigzz` keeps the old one; both printed.
      (At static settling wallP→0 — use the porosity@target readout.)
  (2) **ν_SE=0.49 (stiff bulk)** — the 18× E softening softened the BULK too (ν=0.30→
      K=1.27 GPa → ~20 % volumetric over-crush → 0 %).  ν=0.49 → **K = E/(3(1−2ν)) = 25.5 GPa
      ≈ our-DFT EOS B₀ 26.23 (−2.8 %)**, μ = E/(2(1+ν)) = 0.51 GPa soft shear
      = volume-preserving granular flow.
      ⚠ **K↔B₀ 로만 비교할 것** — 구 표기 "K 25.5 ≈ real LPSC bulk 24" 의 24는 **영률 E**
      (Sakuda 2013) 라 비교 대상이 틀렸다 (값이 우연히 가까웠을 뿐).  우리 DFT 의
      (E_VRH 22.06, B₀ 26.23) 쌍은 **ν = 0.360** 을 함축하고 그때 실제 μ = 8.11 GPa →
      우리 μ 0.5134 는 **15.8배 연화** (기존 "18배" 는 ν=0.30 가정의 μ 9.23 기준).
      ⚠ ν=0.3 자체는 **DEM 접촉모델 입력값**이라 무해하다 (E* 에만 들어가는 2차 인자 —
      0.30→0.360 시 E* +3.8~4.5 %, 겹침 δ −3 % = 18배 연화 앞에서 무시 가능).
      문제는 **그 값에서 K·μ 를 유도해 "물성"으로 적을 때**다: SDCP Methods SI 표의
      "ν ≈ 0.3 (K ≈ 20, μ ≈ 9.2)" 에서 K 20 은 우리 DFT B₀ 26.23 과 24 % 어긋난다.
      ⇒ **물성 행은 DFT 쌍 (B₀ 26.23, ν 0.360, μ 8.11), ν 0.3 은 DEM 설정에만** 두고 분리.
      ν-sweep: 0.45 (K=5.1)→0.00 %, 0.49 (K=25.5)→6.3 % ✓.  3D mirror of the 2D
      CORRECTION 1: only SHEAR softening is the granular proxy, bulk-softening was a
      side effect; SE bulk should be REAL.
  (3) **servo arm-after-compaction guard** (por≤por0−5 %p) — a big rigid AM hitting the
      platen on first contact spikes wallP → premature arm → crawl → under-compact
      (40 %).  Guard ignores the transient; descend continues to the real target.
      Added porosity@target (porosity when target stress FIRST reached, overshoot-proof).
- **pure-SE calibration ✓** (ν=0.49, σ_y sweep, settled): 0.15→5.6 / 0.20→6.7 /
  0.25→9.0 / **0.30→10.0 %** = ~~Minnmann 300→10 %~~ [`CL-94` 출처 철회 — 10 % 는 보정 표적 · 출처 [미확인]].  σ_y=0.30 = top of LPSC lit range.
  3D needs stiffer shear than the 2D champion (0.15) — extra flow direction densifies
  more (geometric 2D↔3D, not a model change).  At ν=0.49 wallP≈volume-mean σzz (uniform
  internal stress when incompressible) → readout question closed.
- **composite** (ν=0.49, σ_y=0.30, sizes 2.5:1, settled): am_frac 0.5→**27.6 %**,
  0.6→**33.2 %**.  TREND ✓ (50<60, more SSE denser).  **plastic < rigid 3D DEM**
  (27.6 vs 36) → plastic void-fills ~8–10 %p the rigid sphere can't (DEM↔MPM gap
  quantified).  BUT absolute still high, dominated by the **size ratio** not plasticity:
  2.5:1 (default) ≪ real 12:4:1 → small SE can't reach the AM interstices; real ratio
  unresolvable at n_grid=256 (SE <1 cell).  Frame [5]: composite absolute porosity =
  geometric packing (real sizes, de Larrard/DEM) × plastic flow (MPM); neither half
  alone hits the dense composite.  → MPM owns the plastic densification increment +
  composition trend; composite ABSOLUTE stays with de Larrard/DEM.  DON'T chase the
  composite absolute with the resolved-grain MPM — packing-limited, not a plasticity limit.

