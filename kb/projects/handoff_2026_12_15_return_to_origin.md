---
title: "복귀 카드 — 대피 브랜치 agy/evac-2026-12-09 (claude/evac-2026-12-09 포함) 를 friendly 로 (2026-12-15 · 3대 DFT 트랙 GF·GI·GK 전원 최종 GO · W_ad 10차 완결 · K1 정식 보류 마감)"
date: 2026-12-15
updated: 2026-12-15
tags: [merge, handoff, return, evacuation, agy, dem, wad, doping, li2s, k1, b2o3, ibb, kgy, gabia]
status: 준비 끝 — origin/claude/friendly-meitner-lldvar (1d3deda75) 와 완전 직선 무충돌(ff-only 가능) · 3트랙 전원 최종 GO · 사용자가 §0 을 Claude 본 세션(friendly) 에 붙여 반입·복귀
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: multi-source-primary
---

# 복귀 카드 — `agy/evac-2026-12-09` → `claude/friendly-meitner-lldvar` (2026-12-15)

> 사용자 2026-12-15: *"그리고 dft 저것들 관련해서 go 다 나오면 이제 claude로 돌아가자 ㅇㅇ"* · *"claude 인계할때 빠짐없이 인계되게 해줘야돼"*.
> 선례: `kb/projects/handoff_2026_12_07_return_to_origin.md` · 대피 인계 `kb/projects/handoff_2026_12_09_evacuation.md` · `agy` 실무 인계 `kb/projects/handoff_2026_12_09_agy.md`.
> ⛔ **규약 준수**: 본 문서 전체에서 DEM 03 `W`·`ΔW`·`σ̄` 수치는 기재하지 않으며, 우주 K1 `α(T)` 는 `withheld` / `citable: false` 원칙을 유지한다.

## 0. Claude 본 세션 (`claude/friendly-meitner-lldvar`) 에 붙여 넣을 복귀 프롬프트

```text
[본 세션 복귀 — 2026-12-15 · 대피 브랜치 origin/agy/evac-2026-12-09 (claude/evac-2026-12-09 포함) 전량 반입 · 3대 DFT 트랙 전원 최종 GO]

12-09 대피 이후 claude/evac-2026-12-09 (27커밋) → agy/evac-2026-12-09 (82커밋, 총 109커밋) 에서 실무와 Codex 독립 리뷰를 마치고 3대 DFT 트랙 전원 최종 GO를 받아 본 세션으로 복귀합니다.
먼저 복귀 카드 `kb/projects/handoff_2026_12_15_return_to_origin.md` (브랜치 `origin/agy/evac-2026-12-09`) 를 전문 정독한 뒤, 아래 순서대로 무손실 반입·검증·현황 브리핑을 진행해 주세요.

1. Git 상태 확인 및 무충돌 반입 (friendly 에서 rebase · force-push 금지):
   - `git fetch origin --prune`
   - `origin/claude/friendly-meitner-lldvar` 가 `1d3deda75` 에서 안 움직였는지 확인 (`git merge-base origin/claude/friendly-meitner-lldvar origin/agy/evac-2026-12-09` = `1d3deda75` · `git merge-tree --write-tree` 충돌 0건).
   - 안 움직였으면 `git merge --ff-only origin/agy/evac-2026-12-09` (또는 정책상 병합 커밋 선호 시 `--no-ff`) 로 반입. 만약 그 사이 friendly 에 새 커밋(웹앱 메모 등)이 생겼다면 보호 경로(`db/file_comments.json`, `db/file_highlights.json`, `db/note_images/`)는 friendly 판 우선으로 안전 병합.
2. 반입 직후 무결성 점검:
   - `python3 tools/kb_wiki.py lint` (0 errors)
   - `python3 tools/db/validate_canonical.py` (거버넌스 결정 248 · 판정 8 · 그래프 ✅ · 배선 일치)
   - `python3 tools/convention_check.py` (0 위반)
   - 공용 도구 하드 핀 무변경 확인: `tools/sei/extract_gap.py` (`30d0933b…`), `tools/cascade/dissolution_energy.py` (`59d0cad6…`)
   - 보호 경로 3건(`db/file_comments.json`, `db/file_highlights.json`, `db/note_images/`) 변경 0건 확인
   - `kb/reviews/claude_*_reconcile_*.md` 의 `⚑ agy 정리` 표지 항목들(특히 최종 GO 3트랙 `GF`·`GI`·`GK`) 훑고 필요 시 본 브랜치 재검 확정 표지 갱신
   - `kb/projects/handoff_2026_12_09/{agentB_brief.txt,agentB_partial.patch,wip_snapshot.sh}` 정리 여부 확인 (기존 대피 카드 §8 기준)
   - 점검 통과 후 `origin/claude/friendly-meitner-lldvar` 에 push (원격 대피 브랜치·로컬 `wt_agy_1209` 정리는 사용자 확인 후).
3. 반입 완료 후 바로 다음 실무 브리핑(7개 트랙 빠짐없이):
   - (1) `ibb` `gbrlx010` (JOBID 402147) 완료 여부 확인 → `GI` 최종 GO 기준 회수·공식 판독 → `gbrlx111` (3 GPU) → `gbrlx110` (4 GPU) 순차 투입 (`FU P1-4` 운영조건 준수)
   - (2) `ibb` GPU 1장(수 분)으로 DEM 03 θ `V1 단독` (`GK` 최종 GO · `a01e4a64d`) `v1-run → v1-judge` 즉시 실행
   - (3) `kgy` 빈 GPU (`3.8/24 GB`) 에서 `Li₂S 양극 도핑` (`GF` 최종 GO · `52fb5d5c2`) 30칸 초안 채움 → 공식 봉인 → 0단계 생산 진입
   - (4) `gabia` `bsite_s2` (`r3_BMP_00_OB`) 진행/완료 확인 및 `b2o3_chain` 확인
   - (5) 기억 보관 항목(`W_ad Ag–C|Li` 256/257 우선 판독 → 개정 3 `B7 Ag(111)|Li` DFT `ibb` 후보), 종결 항목(`W_ad` DEM 10차 완결 · 우주 `K1 α(T)` 정식 보류 마감 `withheld`/`citable: false`) 확인
4. 주의 규약: DEM 03 `W`/`ΔW`/`σ̄` 수치 비노출 · K1 `α(T)` 보류(`citable: false`) 유지 · DEM 리포 내용 혼입 금지.
```

---

## 1. Git 계보 · 무충돌 검증 · 휴대용 이식 번들

| 항목 | 실측값 (2026-12-15 `agy` 마감 시점) |
|---|---|
| 본 브랜치 (`origin/claude/friendly-meitner-lldvar`) | **`1d3deda75`** (12-09 대피 이후 0커밋 · 완전 무손상 · `~/Yonghoon-DEM-DFT` 도 `1d3deda75` 무손상) |
| 대피 1차 (`origin/claude/evac-2026-12-09`) | **`01a67b2f2`** (`1d3deda75` 이후 +27커밋 · 이후 추가 커밋 없음) |
| 실무 2차 (`origin/agy/evac-2026-12-09`) | `01a67b2f2` 이후 **+82커밋** (이 복귀 카드 포함 · `1d3deda75` 기준 **총 +109커밋**, 완전 직선 조상 관계) |
| `git merge-base friendly agy` | `1d3deda7530e4f23c8bad7a4f4ff548ac3c9827d` |
| `git merge-tree --write-tree` | **충돌 0건** — `git merge --ff-only origin/agy/evac-2026-12-09` 한 줄로 무충돌 반입 가능 |
| 보호 경로 차이 (`1d3deda75..HEAD`) | `db/file_comments.json` · `db/file_highlights.json` · `db/note_images/` **모두 0건 변경** |
| 공용 도구 하드 핀 (`1d3deda75..HEAD`) | `tools/sei/extract_gap.py` (`30d0933be7b29c51…`) · `tools/cascade/dissolution_energy.py` (`59d0cad60e963123…`) **모두 0건 변경 (바이트 동일)** |
| 휴대용 백업 번들 | `agy_evac_2026_12_15_all3_go_final_handoff.bundle` (`1d3deda75..HEAD` · `git bundle verify` 통과 · 사용자 로컬 아티팩트 폴더 보존) |

---

## 2. 3대 DFT 리뷰 트랙 전원 최종 GO 확정표

| 트랙 | 리뷰 사슬 (총 12라운드) | 최종 GO 회신 | 최종 코드 커밋 | 핵심 파일 SHA-256 | 최종 검증 수치 | 유보/운영 조건 & 바로 할 일 |
|---|---|---|---|---|---|---|
| **① Li₂S 양극 도핑 (Stage-0)** | `FE → FH → FK → FN → FQ → FT → FW → FZ → GC → GF` (10차 완결) | `codex_GF_reply_…` (**공식 봉인 GO · 0단계 진입 최종 GO** · Codex가 R11 불필요 명시) | **`52fb5d5c2`** (`tools/doping/li2s_screen.py` 외) | `li2s_screen.py` `9fd9ca0da6f011a0…` · `extract_gap.py` `30d0933b…` (불변) · `dissolution_energy.py` `59d0cad6…` (불변) | 자가시험 `157/157` · 변이 `183/183` RED · `gf_precision` `15/15` 불일치 0 · 산술대조 `432/432` | 순위 단계 전용 `FN` 3건만 순위 직전 유보. **`kgy` 빈 GPU에서 30칸 초안 → 봉인 → 0단계 바로 착수 가능.** |
| **② DEM 03 2단계 Σ1 이완 (`010`/`111`/`110`)** | `FF → FI → FL → FO → FR → FU → FX → GA → GD → GG → GI` (11차 완결) | `codex_GI_reply_…` (**010 GO · 111→110 조건부 GO · 실패 부모 승계 GO · 추가 재승인 불필요**) | **`105308532`** (`gb_rigid_separation.py`, `run_gb_relax_ibb.sbatch`, `watch_qe_chain_ibb.sh` 등) | `gb_rigid_separation.py` `d9fd46993542d118…` · `run_gb_relax_ibb.sbatch` `a2c302fdae8c3c43…` (§19 3핀 `a2c302fdae8c…`) | `gb_rigid_separation` `574/574` · 러너 `312/312` · 감시기 `229/229` · 변이 `176/176` RED · 1단계 `010` 바이트 동일 · `fm_joint` PASS | P0/P1/P3=0 (비차단 P2 2건 후속 정비 가능). `111→110` 기존 운영조건 `FU P1-4`(새 전용 폴더·순차 제출·공용 UPF 미변경) 준수. **`ibb` `402147` 완료 확인·회수·자동 인계 후 `111`(3 GPU)→`110`(4 GPU) 순차 투입.** |
| **③ DEM 03 θ 개정 2·3 `V1 단독`** | `FG → FJ → FM → FP → FS → FV → FY → GB → GE → GH → GJ → GK` (12차 완결) | `codex_GK_reply_…` (**V1 단독 최종 GO · 잔여 P0–P3 0건 · 추가 재승인 불필요**) | **`a01e4a64d`** (`relax_uma_d3.py` 1파일만 수정) | `relax_uma_d3.py` `f78340899915846d…` · `gb_theta_uma.py` `b7230a7b…` (불변) · `run_gb_theta_uma_ibb.sbatch` `73ab9b9d…` (불변) · `test_run_gb_theta_uma_ibb.sh` `cca2e66b…` (불변) | `relax_uma_d3` `187/187` · `gb_theta_uma` `355/355` · `gb_csl_bicrystal` `142/142` · 러너 `158/158` · 변이 `57/57` RED · `preflight` rc=0 · 총 **355건(256+19+80) 오봉인 0건** | `sweep`/5점 적합/`V3b`/감시기는 V1 실측(`v1-run → v1-judge`) 합격 판정 후 별도 정비. **`ibb` GPU 1장(수 분)으로 `V1 단독` 즉시 실행 가능.** |

---

## 3. 대피 기간 전체 7개 트랙 빠짐없는 현황 (2026-12-09 → 2026-12-15)

1. **✅ Li₂S 양극 도핑 (1저자 재민 / 계산 사용자)**: 허브 `kb/projects/li2s_cathode_doping_track_2026_12_08.md` · 카드 `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json`. 위 `GF` 최종 GO 완료 · `FE` 결과 전 문구 정리 3건(`Q4`/`Q6`/`Q7`) 반영 (`07ba98dae`) · `kgy` 착수 대기.
2. **✅ DEM 03 2단계 Σ1 쌍정 이완 (1저자 사용자)**: 허브 `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` · 카드 `db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json`.
   - 개정 6 (B 결정 1–9 비준 · `D-2026-12-09-dem-req03-gb-sep-amend6-b-decisions` · `7491dc21d`) + 결과 전 문구 보강(`07ba98dae`).
   - R0 GPU 메모리 탐침 4잡(`401922–401925`) 완료·원자료 보존(`0f4b7b197`)·R0 채움 4/4 완료(`719df9dfb`: `010` 3장 `16.94 GB/장`, `111` 3장 `16.62 GB/장` + 대칭 4/4, `110` 3장 `25.78` 거부 / 4장 `19.76 GB/장` 통과).
   - `gbrlx010` (`JOBID 402147`, `gpu03` 3 GPU, 12-10 제출 `cbb015d8e`) 가동 → 마지막 실측 `12-14 10:26 KST`: `01_gb_relax` 끝 · `02_open_relax` BFGS 35 / 최대 성분 힘 `0.0703 eV/Å` (문턱 `0.0257`, 경과 `4-14:31:31` / 한도 `6-00:00:00`). `GI` 최종 GO 완료.
3. **✅ DEM 03 θ 개정 2·3 UMA 검증 `V1 단독` (1저자 사용자)**: 카드 `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json`.
   - 개정 2 (`D-2026-12-09-dem-req03-gb-theta-uma-amend2`) + 개정 3 (C Q1–Q8 비준 · `D-2026-12-09-dem-req03-gb-theta-uma-amend3-c-decisions` · `7491dc21d`) + 결과 전 문구 보강(`07ba98dae`).
   - `GK` 최종 GO 완료 (`a01e4a64d`) · `ibb` GPU 1장(수 분) 실행 대기 (`sweep`/`V3b`/감시기 분리 유지).
4. **✅ W_ad SE 쌍 · Ag–C (DEM 10차 회신 왕복 종결)**:
   - `wad_a5` 최종 반송본 수령·검증(`--check rc 0`, `c1` primary) · V5 `G5` 공식 재집계 PASS (`15a957361`, `db/properties/wad_aprime_v5_vasp_result_2026_10_15.json`, `wad_a5_build_log_2026_11_20.json`, `wad_a5_vasp_handoff_2026_11_24.json`).
   - DFT 10차 발송본 (`kb/projects/wad_dem_reply_10_send_2026_12_11.md`, `498c12d92`/`364e355ca`) 발송 → DEM 쪽 검산 통과 및 **DEM 10차 회신 원문 아카이브 완료 (`f66c403a0`)**: SE 쌍 4값·Ag–C·C–C 값 불변 · 라벨 갱신 3건 수용 · SE 쌍 보류(H) 유지 · **추가 DFT 요청 없음 (종결)**.
5. **✅ 우주 K1 열팽창 `α(T)` (`comp1` · UMA MTK NPT · `kgy`) — 정식 보류 마감**:
   - G8 탐침 10/10 → `M=20` 확정 (`3a5e6c812`) → G8 40점 DFT 완료 (17.98 GPU-h · `0cfe555be`/`abf537619`) → Block 1 (34/34) + Block 2 (14런 중 13 완료 + `c6_c6_T253.15` 결측 1, 총 `144.73 / 450 GPU-h`, 12-13 종료, `kgy` GPU 비움).
   - 사전등록 보류 조건 2건 발동(`293.15 K` `c1`/`c2` 1차 정상성 Q8 실패 + `G6` NPT vs NVT 길이 `4.49σ` 불일치 · `G8` 편향 라벨 동반 · `f_hop=0` 느린 50–100 ps 요동 진단).
   - **정식 보류 마감 커밋 완료 (`5a6c41f98`)**: `db/properties/space_k1_lpscl_alpha_T_closed_2026_12_13.json` · 결정 `D-2026-12-13-space-k1-lpscl-alpha-t-closed` (**`headline: null` · `withheld` · `citable: false`**). ⛔ 원시 중간 추정치를 승인 머리값으로 인용 금지. 재개 시 500–1000 ps + 긴 블록 SE + G8 분산 저감 새 카드 필요.
6. **⏳ `b2o3_site_dft` (`gabia` `bsite_s2` tmux · 진행 중) & `b2o3_bo` 사슬 (`b2o3_chain` 대기)**:
   - 마지막 실측 `12-13 10:52 KST`: 기준상 4종(`Li2S`, `Li3PS4` 3다형) + `r1_BMP_04_OB` (124걸음) + `r2_BMLi_01_OB` (132걸음) 수렴 완료 · **`r3_BMP_00_OB` BFGS 12 진행 중** (GPU `36,248 MiB`, 100%).
   - 사용자 요청 중간 비교(비공식·잠정, `r3`/압력보정/k탐침 전): `r1` vs `r2` `D ≈ +0.015 eV/B` (압력 어림 포함 `+0.020 ~ +0.047 eV/B`, 문턱 `±0.10` 안쪽) — `r3` 완료 후 공식 판독. `bsite_s2` 끝나면 대기 중인 `b2o3_chain` (`rx_FP_cfg0019`) 자동 이어짐.
7. **⏸ `W_ad Ag–C|Li` (12-01 Li 찬 계면 · 기억 보관 항목)**:
   - UMA U 단계 `256/257` 완료 (`thick__B6__bound` 793원자 1잡만 `gabia` 공존 VRAM 가드 ③으로 '나중에 혼자' 대기 중 · `db/properties/wad_agc_li_interfaces_estimand_2026_12_01.json`).
   - 사용자 기억 보관 대안: `gabia` 비기를 기다리지 않고 진도를 먼저 빼고 싶을 때는 `256/257` U 단계를 'B6 두께 대조 대기' 라벨로 먼저 판독 → 다음 단계 개정 3 (`B7 Ag(111)|Li` DFT 단일점 확인) 을 `ibb` 로 보내는 경로 선택 가능.

---

## 4. 대피 기간 원장 · 결정 · 도구 변경 전수 목록 (`1d3deda75..HEAD`)

- **거버넌스 결정 +4건 (`244 → 248`, `db/governance/decisions.json`, `validate_canonical` ✅)**:
  1. `D-2026-12-09-dem-req03-gb-theta-uma-amend2` (active · θ 개정 2)
  2. `D-2026-12-09-dem-req03-gb-sep-amend6-b-decisions` (active · 분리 개정 6 · B 결정 1–9)
  3. `D-2026-12-09-dem-req03-gb-theta-uma-amend3-c-decisions` (active · θ 개정 3 · C Q1–Q8)
  4. `D-2026-12-13-space-k1-lpscl-alpha-t-closed` (active · K1 `α(T)` 정식 보류 마감 `withheld`/`citable: false`)
- **물성·실행 원장 (`db/properties/`)**:
  - 신규: `space_k1_lpscl_alpha_T_closed_2026_12_13.json`
  - 갱신: `b2o3_site_dft_runlog_2026_11_23.json`, `dem_req03_lpscl_gb_separation_estimand_2026_12_07.json`, `dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json`, `li2s_cathode_doping_screen_estimand_2026_12_08.json`, `space_k1_lpscl_alpha_T_estimand_2026_12_01.json`, `wad_a5_build_log_2026_11_20.json`, `wad_a5_vasp_handoff_2026_11_24.json`, `wad_aprime_v5_vasp_result_2026_10_15.json`
- **입력 원자료 (`db/inputs/dem_req03_gb_relax_2026_12_08/`)**: `010_0.25`, `111_0.45`, `110_0.47` R0 채움·대칭·봉인 완료 (12-10 이후 불변).
- **도구 및 가짜 HOME 블록 시험 (`tools/`)**:
  - 신규 블록 시험 9건: `tools/space/test_k1{g8,g8_choose,g8_m20,g8_finish,_block2}_block.sh`, `tools/wad/test_{r0probe,r0probe_fetch,stage2_gbrlx010,stage2_gbrlx111_110}_block.sh`
  - 수정 도구 14건: `tools/doping/{li2s_screen,li2s_orbits,li2s_doping_mutations}.py`, `tools/sei/build_neb_inputs.py`, `tools/wad/{gb_rigid_separation,gb_theta_uma,gb_csl_bicrystal,relax_uma_d3,gb_relax_mutations}.py`, `tools/wad/{run_gb_relax_ibb.sbatch,run_gb_theta_uma_ibb.sbatch,test_run_gb_relax_ibb.sh,test_run_gb_theta_uma_ibb.sh,watch_gb_theta_uma_ibb.sh}`, `tools/electronic/watch_qe_chain_ibb.sh`
- **Codex 12라운드 아카이브 (`kb/reviews/`)**:
  - `FE/FF/FG` → `FH/FI/FJ` → `FK/FL/FM` → `FN/FO/FP` → `FQ/FR/FS` → `FT/FU/FV` → `FW/FX/FY` → `FZ/GA/GB` → `GC/GD/GE` → `GF/GG/GH` → `GI/GJ` → `GK` 전 라운드 프롬프트·원문 회신·압축 비실행 증거(`SHA256SUMS` 포함)·`claude_*_reconcile_*` 대조표 보존 완료 (`kb_wiki.py lint` 0 errors).
  - 대조표의 `⚑ agy 정리 — 본 브랜치 반입 시 재검` 표지는 본 세션 Claude 가 반입 시 확인·확정한다.

---

## 5. 원격 3서버 마지막 실측 시각 & 복귀 직후 실행 우선순위

| 서버 | 마지막 실측 시각 (KST) | 마지막 확인 상태 | 복귀 직후 확인·실행 우선순위 |
|---|---|---|---|
| **`ibb`** | 2026-12-14 10:26 | `gbrlx010` (`402147`, `gpu03` 3 GPU, `02_open_relax` BFGS 35 · 최대 성분 힘 `0.0703 eV/Å`, 경과 `4d 14h / 6d`). 남는 GPU 여유 있음. | **1순위**: `squeue`/`sacct`/`watch_qe_chain_ibb.sh 402147` 로 완료 확인 → `GI` 최종 GO 기준 회수·공식 판독 → 빈 GPU 에 `gbrlx111`(3장)→`gbrlx110`(4장) 순차 투입 (`FU P1-4` 준수).<br>**2순위**: 빈 GPU 1장(수 분)으로 **DEM 03 θ `V1 단독` (`GK` 최종 GO)** `v1-run → v1-judge` 실행. |
| **`kgy`** | 2026-12-13 18:50 | K1 큐 종료 완료 · GPU **비어 있음 (`3.8 / 24 GB`)**. | **3순위**: **Li₂S 양극 도핑 (`GF` 최종 GO · `52fb5d5c2`)** 30칸 매니페스트 초안 작성 → 공식 봉인 → 0단계 생산 실행 착수. |
| **`gabia`** | 2026-12-13 10:52 | `bsite_s2` `r3_BMP_00_OB` BFGS 12 진행 중 (GPU `36,248 MiB`, 100%) · `b2o3_chain` (`rx_FP_cfg0019`) 대기 · `wad_agc_li` 마지막 1잡(`thick__B6__bound`) 수동 대기. | **4순위**: `bsite_s2` `r3` 완료 여부 확인 → 완료 시 공식 판독 및 `b2o3_chain` 이어짐 확인 (`W_ad Ag–C|Li` 는 사용자 선택에 따라 대기 또는 256/257 우선 판독 → `B7` `ibb` 진행). |

---

## 6. 절대 유지 규약 · 기타 메모 · 사후 정리 체크리스트

- **DEM 03 수치 비노출**: 본문·요약·허브·프롬프트에 `W`·`ΔW`·`σ̄` 수치 기재 금지.
- **K1 `α(T)` 보류 규약**: `withheld` / `citable: false` 유지 (원시 추정치 인용 금지).
- **DEM 리포 분리**: 대피 중 사용자가 실수로 DEM(`COAT3B0-R2IMPL4-1213`) 회신을 붙였으나 `"dem은 잊어"` 지시대로 본 DFT 저장소에 일절 미반영.
- **대피 잔여 파일 정리 (Claude 복귀 후 확인)**:
  1. `kb/projects/handoff_2026_12_09/{agentB_brief.txt,agentB_partial.patch,wip_snapshot.sh}` — 대피 카드 §8 원칙에 따라 반입 후 정리 여부 결정.
  2. `friendly` 반입·점검·push 완료 후 사용자 정리: 로컬 worktree `git -C "$DFT_REPO" worktree remove "$HOME/wt_agy_1209"`, 원격 대피 브랜치(`agy/evac-2026-12-09`, `claude/evac-2026-12-09`) 는 사용자 확인 후 삭제 가능.
