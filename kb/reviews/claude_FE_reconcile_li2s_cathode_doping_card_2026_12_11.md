---
title: "FE 두 곳 처분표 (⚑ agy 정리 — 일요일 Claude 재검) — Li₂S 양극 도핑 카드 (개정 2 + amend1) 및 0단계 코드 (9679adb0f) · Codex NO-GO (P0 4 · P1 2) 12/12 재현 및 처분"
date: 2026-12-11
updated: 2026-12-11
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, reconcile, codex, agy]
letter: FE
track: li2s-cathode-doping
channel: claude
kind: reconcile
status: ⚑ agy 정리 — 일요일 Claude 재검 (Codex FE NO-GO 반례 12/12 100% 재현 · 0단계 발사 보류 · 코드 P0 4 + P1 2 수정 및 결과 전 문구 3건 확정 대기 · 생산 계산 0건)
confidence: high
verificationStatus: unverified
explored: true
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/agy_FE_prompt_li2s_cathode_doping_card_2026_12_08.md`
회신 (agy · 12-08 · ⚑보조 · 개정 1 텍스트만): `kb/reviews/agy_FE_reply_li2s_cathode_doping_card_2026_12_08.md` (1차 처분표 `kb/reviews/claude_FE_reconcile_li2s_cathode_doping_card_2026_12_08.md`)
회신 (Codex · 12-11 · 눈가림 독립 · 개정 2 + amend1 + 0단계 코드 `9679adb0f` 실행): `kb/reviews/codex_FE_reply_li2s_cathode_doping_card_2026_12_11.md`
증거: `kb/reviews/codex_FE_evidence_2026_12_11/` (`SHA256SUMS` 4/4 OK · `Codex_FE_9679adb0f.zip` sha256 `ee33870b693c49df…`)

> **⚑ agy 정리 — 일요일 Claude 재검.**
> 반박 두 곳 규칙에 따라 Codex 는 `agy_FE_reply` 와 1차 처분표를 열지 않고 `9679adb0f` 의 카드(개정 1 → 개정 2 + amend1)와 실제 0단계 코드를 직접 실행·감사했다.
> **우리 재현 (2026-12-11 · `~/wt_agy_1209` `9679adb0f` · `/tmp/venv_agy_theta` · 생산 계산 0건)**:
> - `verification.json` 의 소스 파일 8건 SHA-256 전부 일치 ✓.
> - Codex 반례 12건(`review_probes.py`)을 `~/wt_agy_1209` 에서 직접 재실행 → `probe_results.json` 과 **12/12 바이트 수준 값 100% 일치** ✓.
> - 현재 0단계 계산은 0건이고 `gabia` 도 `b2o3` 진행 중이므로, **0단계 봉인·발사 전에 아래 P0 4건 + P1 2건 코드 결함과 결과 전 문구 3건을 모두 닫은 뒤 재검증**한다.

## 1. 두 곳(agy vs Codex) 비교 및 독립 재현

| 항목 | agy (12-08 · 개정 1만) | Codex (12-11 · 개정 2 + 코드 `9679adb0f`) | 우리 재현 (`9679adb0f`) | 처분 (권고) |
|---|---|---|---|---|
| **P0-1 · G0 표본·단위** (`li2s_screen.py:943`) | Q5 원자당 MAE 희석·Zr 경로 단일 지적 → 개정 2에서 셀당·11+8로 확장 | `CuI` 묶음만 남기고 Zr 전부 제거 + 역방향 힘 1개만 + DFT 단위를 eV/atom 으로 바꿔도 `gate_g0` `pass=True` | **재현됨** (`G0_subset_wrong_DFT_unit`: `passed=True`, `groups=['CuI']`, `structures=1`) | **반영 필수 (코드 P0)**: D07 비준 앞방향 11 · 역방향 8 역할, `CuI`+`Zr` 묶음 필수, 양쪽 단위(`eV/cell`)·기하 해시·국소 원자 대조, 정당한 역할 공유 시 통계 분모 명시 |
| **P0-2 · 봉인↔비준 대조 & `b0-fit`** (`li2s_screen.py:479,2020`) | Q10 결과 후 재량 고정 요구 → D01–D16 비준·manifest 생성 | 현재 D01–D16 값은 비준과 일치하나, D13 누락·D07 변경·G0 문턱 변조(8.0 vs 0.1) 사본도 `seal_manifest`/`verify_sealed` 통과 · `b0-fit` 은 실제 ±3% 입력에 비준 ±6% 라벨 기록 | **재현됨** (`seal_nonratified`: `accepted=True`, `missing_D13=True`, `stored=8.0 vs exec=0.1`; `B0_mislabeled_schedule`: `actual=[0.97,1.03]` → `recorded=[0.94,1.06]`) | **반영 필수 (코드 P0)**: 활성 결정 2건 + D01–D16 전 키/값 + 실행 상수 `THRESH` 일치 대조, `b0-fit` 입력 부피를 봉인 host 기준 부피(`±6%`)와 대조 |
| **P0-3 · 구조 재구성·중복 궤도·NEB 영상·QE 조성** (`li2s_screen.py:597,725,804`, `build_neb_inputs.py:1041`) | Q1·Q9 다중 결함 정의 및 열거 문법 요구 → 개정 2에서 정의 해결 | 호스트 Li↔S 맞바꿈이 `reconstructed=False, energy ok` · 같은 orbit ID 중복으로 C*=차점 · 영상 좌표 없는 NEB 가 `spectator_max=None, ok` · 공공 2개 빠진 `Li52S27Zr` 이 짝수 전자 검사 통과 후 QE 입력 생성 | **재현됨** (`host_antisite`, `duplicate_orbit`, `NEB_without_images`, `QE_parity_without_composition` 4/4 일치) | **반영 필수 (코드 P0)**: 원소별 자리 점유(안티사이트 검출), 예상 궤도/홉 ID 전수·중복 거부, NEB 전 영상 좌표·원자 대응·구경꾼 변위 필수, QE 생산 진입점에 봉인 조성·궤도 결속 |
| **P0-4 · 미완결 QE 출력 채택** (`li2s_screen.py:886`, `extract_gap.py:131`, `build_neb_inputs.py:1010`) | Q7 PBE E4 한계 논의 (출력 파서 미검토) | `JOB DONE` 없고 k블록 1개뿐인 출력이 `gap_record` `ok` · 앞 실행 `JOB DONE` 뒤 끊긴 2차 이완 출력을 `relaxed_rows` 가 채택 | **재현됨** (`incomplete_nscf`: `job_done=False, kblocks=1, ok`; `incomplete_final_segment`: `got_coords=True`) | **반영 필수 (코드 P0)**: 마지막 실행 안 `JOB DONE`·수렴·좌표 블록 종료·예정 k블록/밴드 전수 회수 및 SCF↔NSCF 계보 대조 강제 |
| **P1-1 · 3³→4³ 이식 비불변 & G4 먼 KRA 생략** (`li2s_orbits.py:600`, `li2s_screen.py:1123`) | Q2 먼 경로·G4 제안 (이식 코드 미존재) | 같은 3³ orbit `V01.02.04` 의 `(1,2,4)` 와 `(12,15,21)` 이 `D12=vector` 이식에서 서로 다른 4³ orbit (`V001.003.009` vs `V001.003.005`, 공공쌍 거리² `[32,32,32]` vs `[8,24,32]`) 로 갈라짐 · `D13=both` 에서 탈출 경로 `undefined` 면 유효한 먼 KRA 검사를 건너뜀 | **재현됨** (`G4_embeddings` 2케이스 · `G4_without_escape`: `far=None, redo=[]` 100% 일치) | **반영 필수 (코드 P1)**: `embed_3to4` 가 3³ 궤도 정규형·결함군 주기 동률에 불변이도록 수정(모든 동등 입력 → 동일 4³ orbit 시험 추가) · G4 먼 KRA 와 탈출 대비 독립 판정 |
| **P1-2 · 미승인·G4 결측 상태에서 stage2 출력** (`li2s_screen.py:1088,1234,2030`) | Q9 게이트 미통과 시 순위 차단 요구 | Se 층 3 + G4 없음 + 사용자 결정 없음 입력에 `rc=0`, `user_decision_required=True` 와 함께 `stage2=['Mg']` 동시 출력 | **재현됨** (`readout_without_owner_or_G4`: `rc=0`, `stage2=['Mg']`) | **반영 필수 (코드 P1)**: G3/G4 재검·면제 또는 Se/G1 사용자 결정이 미해제면 실행 가능한 `stage2` 명단을 비움(잠정 진단만 출력) · G1 결정 기록 연결 |
| **Q3 · Se_S / Cu_Li undefined** | OK · P2 | OK · P2 (해제) | 일치 | **유지** |
| **Q4 · 제한상 DFT E1 범위** (`li2s_screen.py:690`) | 원안 ill-posed P0 → 개정 2 LP 도입 | 현행 change P1: G0 DFT 는 UMA 가 고른 분해상만 계산하므로 독립 DFT hull E1 이하가 될 수 있음 → **‘고정한 분해 반응(UMA 선택상)에 대한 방법 간 일치’** 로 범위 한정 시 현 6잡 상한 유지 가능 | 코드 확인 일치 (`dissolution_energy.py` LP 정상 · G0 DFT 후보 제한 사실) | **결과 전 문구 확정 (사용자 확인 · 권고: 범위 한정 채택, 현 6잡 상한 유지)** |
| **Q6 · 근접 Zr 두 자리 + E4 상반** | 원안 change P1 → 개정 2 이온 기록·전자 굳은 문 | 현행 change P1: Zr `8c` vs `4b` 에너지가 수치상 미구분인데 E4 방향이 갈리면 **판정 불가 → 사용자 결정** 분기를 결과 전에 고정 | 카드 확인 일치 | **결과 전 규칙 추가 (사용자 확인 · 권고: 채택)** |
| **Q7 · +U 없는 E4 해석 문구** (`카드 L61`) | 원안 change P1 | 현행 change P1(해석): 카드의 `"넓어짐은 +U로 더 강해질 뿐"` 은 띠끝 궤도 성분이 다르면 보장 불가 → **PBE 전용 중단 정책**으로 명시 (0단계 HSE 불필요) | 카드 확인 일치 | **결과 전 문구 정정 (사용자 확인 · 권고: 채택, HSE 미추가)** |
| **Q9 · 열거 수 대조** | Se 1 · Cu/I 105 · Zr 8c 1,248 · Zr 4b 전수 7,471 | Se 1 · Cu/I 105 · Zr 8c 1,248 · Zr 4b 지정 846 / 전수 7,471 **완전 일치** | 1차 처분표 재현과 일치 | **유지** (실제 투입·회수 목록 대조는 P0-1/P0-3 에서 강제) |
| **부수 메모 · 경로 오기** | — | 프롬프트에 `tools/doping/` 아래로 오기한 두 파일의 실제 경로는 `tools/cascade/dissolution_energy.py` · `tools/sei/build_neb_inputs.py` | 확인 일치 | 차기 FE 재검 프롬프트에 실제 경로 표기 |

## 2. 재승인 최소조건 및 다음 순서 (0단계 발사 전)

1. **사용자 결정 3건 (결과 전 카드 작은 덧붙임 · 권고 모두 채택)**:
   - ① `Q4` G0 E1 합격 문구를 **「고정한 분해 반응(UMA 선택상)에 대한 방법 간 일치」** 로 한정 (현 6잡 상한 유지).
   - ② `Q6` `Zr 8c` vs `4b` 에너지 근접(수치 미구분) + E4 부호 상반 시 **판정 불가 → 사용자 결정** 분기 명시.
   - ③ `Q7` 카드의 `"+U로 넓어짐 강화"` 문구 제거 → **PBE 전용 중단 규칙**으로 명시 (0단계 HSE 없음).
2. **코드 수정 (`P0-1`~`P0-4`, `P1-1`~`P1-2`) + 12건 반례 음성 시험 편입 + 변이 하네스 재실행** (`tools/doping/li2s_screen.py`, `tools/doping/li2s_orbits.py`, `tools/sei/extract_gap.py`, `tools/sei/build_neb_inputs.py`, `tools/doping/li2s_doping_mutations.py`).
3. **기계·과학 입력 30칸 채움 (`gabia` 가 빈 뒤) → 봉인 → Codex 좁은 재확인(GO) 뒤 0단계 발사.**

## 3. 병렬 코드 수정 반영 및 재검증 (2026-12-11 · `1121cebc5`)

- **수정 커밋**: `1121cebc5` (`agy/evac-2026-12-09` · 4파일 수정 · `db/properties/*` 및 `db/governance/decisions.json` 무변경 · 생산 계산 0건).
  - `tools/doping/li2s_screen.py` (`5660c2d913c0c3ab…`)
  - `tools/doping/li2s_orbits.py` (`9a574b8114f185fd…`)
  - `tools/doping/li2s_doping_mutations.py` (`c63a6b3fbdcc8105…`)
  - `tools/sei/build_neb_inputs.py` (`3831bc0d4acbf832…`)
  - **고정 파일 보존**: `tools/sei/extract_gap.py` 는 현재 `gabia` 가동 중 `b2o3` 개정 7 `FP_LIST` 에 SHA-256 고정돼 있어 원본 그대로 유지(`30d0933be7b29c51…`)하고, P0-4 엄격 PWSCF 띠틈·계보 검증을 `li2s_screen.py` 래퍼(`_validate_pwscf_gap`)에 배치함.
- **교차 자가시험 · 변이 · Codex 반례 재실행 (`~/wt_agy_1209` · `/tmp/venv_agy_theta`)**:
  - `li2s_orbits.py --selftest`: **40/40** (기존 37/37) · `li2s_screen.py --selftest`: **111/111** (기존 96/96) · `dissolution_energy.py --selftest`: **34/34** · `build_neb_inputs.py --selftest`: **133/133** (기존 126/126) · `extract_gap.py --selftest`: 통과 · `b2o3_bo_dft_es.py --selftest`: **45/45** · `li2s_doping_mutations.py --selftest`: **18/18**.
  - 전체 변이(`li2s_doping_mutations.py`): **197/197 빨강** (`orbits 20 · screen 142 · dissolution 12 · neb 23`, 기존 147/147, 초록 0).
  - Codex 반례 12건 (`review_probes.py`): **12/12 전부 차단·일치** (G0 표본/단위 거부 · 비준 불일치 봉인 거부 · 중복 orbit 거부 · Li↔S 안티사이트 검출 · 3³→4³ 이식 `V001.003.005` `[8,24,32]` 일치 · 탈출 결측 시 먼 KRA 독립 판정 · 영상 없는 NEB `failed` · 미완결 nscf `failed` · 미승인/G4 결측 시 `stage2=[]` · `b0-fit` ±3% 대 ±6% 거부 · `neutral_cell_inputs` 조성 강제 · 끊긴 2차 relax 거부).
- **남은 것**: §2-1 사용자 결과 전 문구 3건(Q4 · Q6 · Q7) 확인 → 좁은 Codex 재확인(GO) → `gabia` 빈 뒤 30칸 채움 · 봉인 · 0단계 발사.
