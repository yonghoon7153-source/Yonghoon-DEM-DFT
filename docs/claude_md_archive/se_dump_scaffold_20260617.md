# SE-DUMP scaffold — CLAUDE.md 에서 발췌한 전문

> CLAUDE.md 의 컨텍스트 예산을 위해 본문을 옮긴 것.
> 구속력 있는 줄은 CLAUDE.md 에 원문 그대로 남아 있다.
> 발췌: 줄 · 조각 단위 남김 목록 (블록 B 제안 A) 으로 — `scripts/context_budget.py` 는 빈 줄 없는 절을 문단으로 못 나눠 거부했다.

### ★ SE-DUMP scaffold — porosity/thickness EMERGE (no targeting) + coverage ground-truth (2026-06-17) ★
`--se-dump` (mpm3d_compaction.py): seed a D1 SE sphere at every REAL DEM SE centre
(`docs/data/real14_se_scaffold.csv`, 32,832 from atom_2060000; voxel union, non-AM cells)
instead of uniform cell-fill → SE volume·distribution REAL → porosity·thickness EMERGE
(the user's "real physics, not porosity targeting").
- USE `--protocol hold`: servo (const-stress) OVER-COMPACTS plastic SE — it yields at ~const
  stress + relaxes after each press → const-σ ratchets the plate down with no stable stop
  (15.9→9.5 %).  hold = descend-to-first-300MPa + FIX plate (real LIGGGHTS displacement-stop)
  → locks porosity.  RESULT (n_grid=384, hold, ZERO targeting): porosity **15.93 %** (real 15.6 ✓),
  thickness **29.95 µm** (30.28 ✓), SE/solid 25.9 % (≈27 ✓), ρ_bulk 3.27 g/cm³.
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
- 3D mesh: `viz_mpm_continuum --target-porosity 0.159 --target-coverage 0.52` pins BOTH →
  porosity 15.9 % · coverage 50/54 % · SE 28 %, 2.5 M tris, COMSOL-separable (OBJ o-groups +
  per-phase STL + PLY + JSON, --palette dem).  Targets REPRODUCE validated values at render res
  (fidelity, not fabrication).  `--target-coverage` binary-searches the interfacial SE film at
  FIXED SE total (volume fractions unchanged — coverage = where SE sits, not how much).

