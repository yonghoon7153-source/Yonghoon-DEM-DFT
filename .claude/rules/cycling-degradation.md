---
paths:
  - "scripts/step4_*.py"
  - "scripts/cycle_*.py"
  - "docs/real_degrading_electrode_design.md"
  - "docs/sulfide_se_mechanical_anchors.md"
---

# 사이클 · 열화 · 황화물 SE 기계 안정성

> 쉬는 트랙의 **지킬 문단** — `CLAUDE.md` (커밋 `8c51b3878` 판 · 12-24) 에서 원문 그대로 옮겼다.  위 `paths` 의 파일을 열면 저절로 뜬다.
> 날짜를 보고 읽는다.  고치면 여기를 고친다 (`CLAUDE.md` 의 표에는 금지 줄만 있다).
> 아래의 '이 파일 맨 위 SR-01 절' = `.claude/rules/step3-voxel-sigma.md` (옮기기 전의 말).

### ★ 황화물 SE 기계 안정성 = Fan 2026 §3.5 (2026-08-06, docs/sulfide_se_mechanical_anchors.md) ★

전문(파생·표·이력) → `docs/claude_md_archive/sulfide_se_mechanical_fan2026_20260806.md`.  아래는 **구속력 있는 줄만** 원문 그대로:

출처 = **정본 litdb 카드 `fan2026_sulfide_assb_stability_review_ECERD2600097.md`**
(friendly-meitner-lldvar; ECER-D-26-00097 **미출판 draft** → 인용은 "submitted to ECER" 로만).

- **★★ 입경 = 닫힌 설계창** (가장 값진 지점).  기계(Fan): **>3 µm 파쇄**(탄성에너지 축적>K_IC)
  / **<1 µm 협동변형**.  이온(우리 정본): **Cronau(r_SE)가 sub-µm 에서 σ_grain 절삭**(r≥0.5µm
  1.00 → 30nm 0.33).  두 축이 반대 ⇒ **생산 기본 r_SE=0.5 µm(⌀1.0)가 두 축 최적점에 동시 착지**
  (이온 무손실 최대 크기 ∧ 기계 협동변형 영역) = 사후 정당화된 설계근거.  **코퍼스 r_SE=1.5 µm
  (⌀3.0)는 파쇄 임계 위** → 우리 Auerbach fracture 가 거기서 반응하는지 = **문헌-앵커 fracture
  검증 표적**.  ⚠ 선행: draft §3.5 의 "3/1 µm"이 지름인지 반지름인지 확인(본문 명시 없음).

### ★ 활성 트랙 (2026-07-15): SDCP manuscript + STEP 파이프라인 ★

전문(파생·표·이력) → `docs/claude_md_archive/active_track_sdcp_step_pipeline_20260715.md`.  아래는 **구속력 있는 줄만** 원문 그대로 (일부는 줄의 조각 · 허공을 가리키던 '위 · 아래' 2 곳만 보관 파일로 고침):

**STEP4-v2(갈바노/CV 시간전개: 비선형 BV+구형확산, COMSOL 방정식-수준 패리티·selftest 내부검증 — ⚠수치 패리티 런(PyBaMM/COMSOL 매치드-조건) 대기, defense_review_20260720) = 2026-07-15 구현**

★핵심: 액체-셀 "PC 1오더 빠름"(Trevisanello)은 균열-전해액 침투 기전 → **ASSB에선 역전**
(Ruess/Jung: SE 침투불가, 5C SC74/PC42%) → poly=Chen2020 4e-15(2차입자-반경 규약)…3e-14(FEM 체인,
현행 기본값=측정 아님 명기), SC=1.5e-15–1e-14 밴드; **i0 SC/PC 정량 부재 확인 → 값 미지정, 스윕 전용.**

**[출처 정정 2026-08-19]** LIGGGHTS ±6% 반경진동 선례 =
`litdb/papers/dem_mechanical_stresses_ssb_electrode_cycling.md` (ESM 2024) — ⚠ 옛 표기의
"Alabdali" 는 `alabdali2023_cgmd_wet_manufacturing_ssb_cathode` (JPS 580, 233427) 로 읽히는데
**그 논문이 아니다**: 그쪽은 LAMMPS 이고 사이클도 ±6%도 응력 출력도 없다).

**방향(bimodal>mono) 불변, 1.51× magnitude는 shrink-proxy 아티팩트 → 재해석 필요**(GPU A-1 앵커로 void→σ_e
결합 캘리브 후 확정).  docs/real_degrading_electrode_design.md §6 N6-b.
⚠⚠⚠ **보관 파일의 SDCP 캠페인 문단은 2026-08-13 부로 HISTORICAL — 인용 금지.**  전자·이온 이득
수치(+45.4 / +5.6 / +52.0 / +51.07 %)는 **전부 vox 0.4 µm 격자의 산물**이고, 격자를 조이면
σ_e 비는 +42.15 → +16.21 → **+8.49 %** 로 계속 내려가며 σ_ion 비는 **부호가 뒤집힌다**
(+7.42 → −0.92 %).  미수렴이라 **대체 수치도 아직 없다**.  현재 상태는 이 파일 맨 위 SR-01
절과 `docs/reviews/claims.json`(CL-24 하향판 · CL-25~28)을 볼 것.  보관 파일은 그 시점의
기록으로만 남긴다 (prereg·실패 이력 보존 목적 — 지우지 말 것).
