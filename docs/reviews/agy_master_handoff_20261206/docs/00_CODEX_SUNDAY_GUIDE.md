# 일요일 Codex 감사 실행 가이드 (3건 일괄 묶음 · 2026-12-05)

> **동봉 ZIP**: `<Windows 사용자 폴더>\agy\claude_handoff\codex_sunday_review_20261205.zip`  
> **구성**: Pre-launch 반박 재심 **2건** (각각 잔여 P1 1~2건만 닫은 최종 라운드) + 물리 업그레이드 설계 리뷰 **1건**.  
> **권장 순서**: ① `W_ad` R7 → ② Suyoung 3D Wave 1C R4 → ③ Coating Stage 3 설계 리뷰 (①·②는 `GO` 즉시 클러스터 본런 투입 가능!).

---

## 1번 · `W_ad` 23-Run Follow-Up Pack R7 (`279d6a3eb`) — 잔여 P1 1건(`R6-01`) 최종 재심

- **ZIP 내부 파일**: `01_wad_23run_r7/codex_prompt_prelaunch_wad_followup_r7.md` + `0001-wad-followup-close-Codex-R6-P1-R6-01-canonical-lowes.patch` + `wad_followup_23run_20cpu_bundle.sha256`
- **로컬 고정 핀**:
  - Repo: `<Windows 사용자 폴더>\agy\dem-agy` · Branch: `agy/carbon-peel-1130`
  - Parent (R6): `b01914551eb88724de5e367edbd8ea5cb52a0fc4` → **Target (R7): `279d6a3eb32b191956a70bc79c1799752c616f6e`** (3파일만 수정)
  - 배포 번들: `<Windows 사용자 폴더>\agy\wad_followup_23run_ibb_1204\wad_followup_23run_20cpu_bundle.tar.gz` (`219,965 B`, SHA-256 `5682737ff3445f24826c8d277147133be4d8f175c2e149c324771ab52e7e5fc1`)
- **Codex 창 복붙 방법**: `01_wad_23run_r7/codex_prompt_prelaunch_wad_followup_r7.md` 전문을 그대로 붙여넣고 실행.
- **기대 산출물**: `<Windows 사용자 폴더>\Documents\Codex\audit_prelaunch_wad_followup_r7_1204\delivery\REVIEW.md` (첫 줄 **`DESIGN_GO`** 확인)
- **`DESIGN_GO` 통과 시 다음 액션**: `wad_followup_23run_20cpu_bundle.tar.gz`를 `ibb` 20 CPU에 투입 (`23`팔: `7C 12 + 6C 8 + 8B1_EXT 3`).

---

## 2번 · Suyoung 3D Wave 1C `Model 3 (full_mpm)` 9-Arm R4 (`4fb83ba6f`) — 잔여 `R3-01..03` 최종 재심

- **ZIP 내부 파일**: `02_suyoung_wave1c_r4/codex_prompt_wave1c_m3_pregpu_r4.md` + `0001-suyoung_3d_wave1c-close-Codex-R3-findings-R3-01.03-t.patch` + `wave1c_4fb83ba6f_bundle.sha256`
- **로컬 고정 핀**:
  - Repo: `<Windows 사용자 폴더>\agy\dem-agy` · Branch: `agy/suyoung-1130`
  - Parent (R3): `8ad596c4b93bc0753117e0cb101b4b5bf284564b` → **Target (R4): `4fb83ba6f73ad4c4fda8975309c74ba92c70aa93`** (3파일만 수정)
  - 배포 번들: `<Windows 사용자 폴더>\agy\suyoung_3d_wave1c_kgy_1204\wave1c_4fb83ba6f_bundle.tar.gz` (`131,861 B`, SHA-256 `5216e3de693311d877615ba6b9d894fdca11166a0f73c1a97bbeeb37f092f8ea`)
- **Codex 창 복붙 방법**: `02_suyoung_wave1c_r4/codex_prompt_wave1c_m3_pregpu_r4.md` 전문을 그대로 붙여넣고 실행.
- **기대 산출물**: `<Windows 사용자 폴더>\Documents\Codex\audit_pregpu_wave1c_m3_r4_1204\delivery\REVIEW.md` (첫 줄 **`PRE_GPU_GO`** 확인)
- **`PRE_GPU_GO` 통과 시 다음 액션**: `wave1c_4fb83ba6f_bundle.tar.gz`를 `kgy` RTX 3090 (또는 `ibb` GPU)에 투입 (`9`팔 `Model 3 full_mpm` 자격시험).

---

## 3번 · Coating Stage 2C (`36/36`) 포스트모템 & Stage 3 물리 업그레이드 설계 리뷰

- **ZIP 내부 파일**: `03_coating_stage3_design/codex_prompt_coating_stage2c_postmortem_stage3_design.md` + `stage2c_offline_analysis.json` + `stage2c_run_status.json` + `stage2c_check_only.json` + `coating_stage2c_results.sha256`
- **로컬 고정 핀**:
  - Repo: `<Windows 사용자 폴더>\agy\dem-agy` · Branch: `agy/coating-1130` · Commit: `78f682317`
  - 원자료 아카이브: `<Windows 사용자 폴더>\agy\coating_stage2c_results\coating_stage2c_results.tar.gz` (`72,401,204 B`, SHA-256 `45cfbd406e96a82df19df87b7ae63b912b7e9894d1820804719e839c453e9a18`)
- **Codex 창 복붙 방법**: `03_coating_stage3_design/codex_prompt_coating_stage2c_postmortem_stage3_design.md` 전문을 그대로 붙여넣고 실행.
- **기대 산출물**: `<Windows 사용자 폴더>\Documents\Codex\audit_design_coating_stage3_1204\delivery\REVIEW.md` (**`STAGE3_DESIGN_GO` / `STAGE3_DESIGN_REVISE`** + P0/P1 설계 게이트 목록).
- **통과 시 다음 액션**: Stage 2C `36/36` 정식 아카이브 커밋 후 Stage 3A (`1-disk` 유한 `W_ad > 0` 격자/`dt` 수렴 게이트) 구현 착수.

---

## 공통 금지 사항 (Codex 전달 확인)
- 원 저장소(`<Windows 사용자 폴더>\agy\dem-agy`) 수정·커밋·`git push` 금지.
- 원격 SSH/SCP·실제 클러스터 제출·실제 LAMMPS/GPU 본 실행(0건) 금지.
- 모든 판정문 도착 시 AGY 창에 `REVIEW.md` 경로 또는 전문을 붙여주시면 즉시 반영/투입 명령 생성 + Claude 원장 인계본 갱신 진행.
