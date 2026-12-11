---
title: "R2 병렬 수정 WIP 스냅숏 패치 (FH · FI · FJ · 2026-12-11 · 429 쿼터 중단 전 구출)"
date: 2026-12-11
updated: 2026-12-11
tags: [handoff, agy, evacuation, wip, fh, fi, fj]
status: 진행
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: procedural
evidenceScope: multi-source-primary
---

# R2 병렬 수정 WIP 스냅숏 (기준 커밋 `0ac182579`)

2026-12-11 16:23–16:27 KST 에 병렬 실행 중이던 R2 수정 워커 3곳(`FH` · `FI` · `FJ`)이 `429 RESOURCE_EXHAUSTED` 로 중단되기 직전까지 작성한 코드를 `0ac182579` 기준 패치로 그대로 구출해 보관한다. 본 브랜치(`agy/evac-2026-12-09`)의 `tools/` 는 검증 통과 상태(`0ac182579`)로 깨끗하게 유지된다.

## 패치 목록 및 진행 현황

| 트랙 | 패치 파일 (SHA-256) | 로컬 임시 worktree / 브랜치 / WIP 커밋 | 이미 구현된 범위 | 남은 작업 (이어받기) |
|---|---|---|---|---|
| **FH** (`Li₂S` 도핑) | `fh_wip_from_0ac182579.patch` (`602e2c7821b603bc…`) | `/tmp/wt_r2_fh` · `wip/r2-fh-1211` · `e4efca297` (+356/-65 · 2파일) | **P0 4건 전부 구현·통과** (`li2s_screen` 112/112 · `build_neb_inputs` 136/136 · `extract_gap.py` `30d0933b…` 무변경): `B₀` 재적합 대조 · G0 힘 원자수/단위 · QE 7.4.1 `verbosity='high'` 2중 k표 분리 · 양쪽 구조표 필수 + `bfgs failed` 거부 | P1-5 (Q6 G0 Zr 차이 직접 소비) · P1-6 (타 트랙 결정 ID / G3 / 부분 G4 차단) · P1-7 (예상 궤도/홉 ID 필수) · P2-8 (카드 §2 `+U` 폐기 표지 + `manifest.json` `card.sha256` 동기화) · 신규 FH 시험/변이 + 5스크립트 재검 |
| **FI** (`DEM 03` 2단계) | `fi_wip_from_0ac182579.patch` (`f417f1d80ca12626…`) | `/tmp/wt_r2_fi` · `wip/r2-fi-1211` · `dba508ce1` (+508/-22 · `gb_rigid_separation.py`) | `gb_rigid_separation.py` 핵심 P0-1/2/3 + P1-5 + P2-7 (+508줄) 작성 진행 (`read --relax` 실패/영수증 검사 · `σzz` 유한성/셀 대조/JSON 선직렬화 · `c-scan` 같은 구조 가지 · 최종 `open` 전기장 보정 · 부모 재시도 이력) | `selftest_relax` 픽스처 정합(`R4_sigma_zz` 빈 값 1건) · `run_gb_relax_ibb.sbatch` (`EXPECTED_SUMS_SHA256` / `EXPECTED_PP_SUMS_SHA256`) · `watch_qe_chain_ibb.sh` (STEP 누락/NGPU/영수증) · 허브 §19 `111`/`110` 제출 블록 + 블록/변이 시험 + FI 스크립트 재검 |
| **FJ** (`DEM 03` θ) | `fj_wip_from_0ac182579.patch` (`d8e764fedea7f11e…`) | `/tmp/wt_r2_fj` · `wip/r2-fj-1211` · `74ee76154` (+136/-49 · 3파일) | V1 P0-1 실제 로더 체크포인트 경로 결속(`gb_theta_uma.py` + `relax_uma_d3.py`, 미사용 캐시 추측 거부) + V1 `RUN_DIR==JOBDIR` 기존 표지 보존(`run_gb_theta_uma_ibb.sbatch`) 작성 | `_selftest` 모의 로더 갱신 · P0-2 (`gb_csl_bicrystal.py` `dipole_ok` 네이티브 `bool` + 5면 `build`→`preflight` 회귀) · P0-3 (V3b `done RC=0`/영수증 3장/SHA) · P1-4..8 (`--v1_src`/점별 SHA · 재개 캐시 · 후보/표지/`kind` · `PSEUDO_SHA256` 봉인 · 감시기 보류 두꺼운 셀) · θ 카드 V3b SCF R1 정합 + FJ 5스크립트 재검 |

## 이어받는 방법 (새 세션 / 일요일 Claude)
```bash
# 방법 A (같은 PC WSL): 이미 커밋된 /tmp/wt_r2_{fh,fi,fj} 에서 바로 이어서 작업
# 방법 B (다른 PC / GitHub 만 있을 때): 0ac182579 에서 새 worktree 만들고 아래 패치 적용
git apply kb/projects/handoff_2026_12_09/r2_wip_patches_2026_12_11/fh_wip_from_0ac182579.patch
git apply kb/projects/handoff_2026_12_09/r2_wip_patches_2026_12_11/fi_wip_from_0ac182579.patch
git apply kb/projects/handoff_2026_12_09/r2_wip_patches_2026_12_11/fj_wip_from_0ac182579.patch
```
