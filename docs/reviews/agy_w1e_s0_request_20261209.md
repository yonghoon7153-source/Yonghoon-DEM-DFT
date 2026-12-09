# [agy 반박 교차검증 요청] W1E-S0-1209 — 수영 3D Wave 1E 단계 0 REPORT (두 영수증 · 기술 관문 · 몫 나눔 · 길 규칙) 교차검증 (2026-12-09)

- 요청 ID = `W1E-S0-1209` · 받는 쪽 = agy 반박 창 (독립) · 숫자 교차검증 + 등록 대조.
- 리뷰 핀 = 핀 = 이 요청서가 든 커밋 (본 세션이 백업 가지에 올린 뒤 적음) · 가지 `claude/stoic-knuth-NObVQ-backup`.  핀 뒤에 바뀐 파일은 보지 않는다.
- 지위 = 개발 자료 · 판정 아님 (`physics_result` · `stage3_go` · `three_dimensional_go` = false).  Wave 1E 공식 기록 (세 관문 SCIENTIFIC_HOLD) 은 그대로다.  단계 0 = Wave 1E 결과와 agy W1E-HOLD-1208 을 본 뒤 고른 사후 설계의 보고 전용 재분석이다 (등록 머리).
- **1저자는 12-09 에 이미 길 (ii) (생산자 고침 · 바닥 + 뚜껑 Q7 (a) 먼저 · 시험 먼저) 를 골랐다** (계획 v2 머리 결정 줄 · 커밋 `66c2349de`).  리뷰는 그 결정을 바꿀 만한 것 — 기술 관문이 실제로는 실패 · 길 규칙 행이 다름 · 몫 숫자 오류 · README 읽기의 과장 — 이 있으면 적는다.  길 결정 자체는 1저자 몫이다.
- npz 여덟은 리포에 없고 이 리뷰에 필요 없다 — RUN 은 다시 돌리지 않는다.  영수증 둘 · 도구 · 등록 대조와 REPORT 재실행만 한다.
- HOLD = 보고 숫자나 판정 (기술 관문 통과 · 길 규칙 행) 을 바꾸는 새 P1 만.  P2 · P3 = 알려진 한계.
- ⚠ **독립성 한정 (짧게)**: 등록 · 도구 · 블록 · README = Claude 쪽 (조수 + 본 세션).  단계 0 설계는 agy W1E-HOLD-1208 의 지적 (원장 `W1EH-P101` 바닥 · `W1EH-P102` 뚜껑 · 판정문 §2 Q13 의 덫) 을 바탕으로 했고, hit2 실행 python 은 agy 가 hit2 에서 쓰던 venv (python 3.14.4 · numpy 2.5.5 · 등록 §11 결정 줄) 다 — 도구 · 생산자 바이트는 등록 sha256 으로 묶였다.  판정문 첫머리에 이 한정을 적어 달라.  원장에는 agy 표지로 적는다 (Codex verified 아님).
- **열지 말 것** = Rint σ (verdict_results.json) · 다른 리뷰어의 판정문.

---

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (이 요청) | 닫지 않는 것 |
|---|---|
| REPORT 를 두 영수증에서 다시 내 바이트 같음 · 영수증 sha256 = README (질문 1) | RUN 재실행 (npz 리포 밖) · 복셀 값 (τ² · σ_rel · φ) 을 새로 계산하는 일 |
| 기술 관문이 등록 §5 대로 적용됐는가 — C0 의 13 칸 · 허용폭 · C1R · C0 ↔ C4 rgb0 · 입력 전 · 후 · 경우마다 수렴 · C4 rc (질문 2 · 3) | 길 결정 (1저자 12-09 = (ii)) · 생산자 고침 (바닥 · 뚜껑) · Wave 1F 등록 (결과 0 건 · 다음) |
| 몫 나눔 항등식 · README 가 옮긴 모든 숫자 (질문 4 · 7) | Wave 1E · 1D · 1C 공식 판정 · 등록 문턱 (QS · 정련 · 이동 · 압력 · KE) — 단계 0 은 쓰지도 옮기지도 않는다 |
| 길 규칙이 등록 §6 대로 적용됐는가 (행 4) · 결과 전 고정 (도구 · 등록 · 기록 순서) (질문 5) | 원장 `W1EH-P101`–`P302` (열림 · 생산자 고침 몫) |
| README 의 상호작용 읽기 ("보고만" · 창 몫 0.477 · "셋 가운데 가장 크다") 가 뒷받침되는가 (질문 6) | 12c · 단계 1 · ⑤–⑧ 의 C1 (K4 = 하지 않음) |
| README 문장 전수 대조 (질문 8) | 몫 나눔의 일반화 — 단일 짝 · 저장 상태 여덟만 본다 (등록 §12) |

---

## 1. 볼 것 (핀에서)

- 결과 폴더 `docs/data/suyoung_3d_wave1e_stage0_20261209/`
  - `README.md` (ibb 표 · hit2 표 · REPORT 몫 표 · 길 규칙 제안 · 보고 전용 줄)
  - `docs/data/suyoung_3d_wave1e_stage0_20261209/labpc/stage0_labpc_receipt.json` — hit2 · ①–④ · 84 단계 · sha256 294b6350d2f32ac71daf71721a2da3537132de1047a5c58af0f36ceece8aa114
  - `docs/data/suyoung_3d_wave1e_stage0_20261209/ibb/stage0_ibb_receipt.json` — ibb 잡 400644 · ⑤–⑧ · 9 단계 · sha256 bc335b87f5c6764e5b847e094072fece40fc8362ca14e4d9bd65d26c9107dfeb
  - `docs/data/suyoung_3d_wave1e_stage0_20261209/stage0_report.json` — REPORT · sha256 a0a7a84a0dc57891adfc6d8bb303ba85a2ff7b11f9a071b82758ca8120e4d16e
  - 영수증 칸: `inputs` (npz 여덟 · `sha256` · `sha256_after` · 이름 · sha256 일치 수) · `results` (경우마다 `case_id` · `window` · `window_box` · `same_as` · `metrics`) · `analyze_state` (C4 12 · `rc` · `analysis`) · `checks` (`c0_reproduction` · `c0_vs_analyze_state_rgb0` · `roll` · `technical_flags`) · `derived` (`tau2_by_rule` · `pairs` · `c1` · `shares`) · `versions` · `resources` · `stop_codes`
- 등록 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/stage0_registration_20261208.md` — §1 (npz 여덟 · sha256) · §2 (도구 · 생산자 · 표 sha256) · §3 (창 · 경우 표) · **§5 (기술 관문)** · **§6 (몫 식 · 길 규칙)** · **§7 (보고하는 것)** · §8 (돌려받는 것) · §9 (멈춤 · rc) · **§11 (K1–K5 · 1저자 결정 줄)** · §12 (확인 못 한 것 · 단일 짝).  등록 커밋 `046fddd79` 뒤에 이 파일에 생긴 것 = 기록 줄 셋 추가 (§2 끝 반입 줄 · §11 결정 줄 · §12 정정 줄) 뿐이라는 것이 요청자 보고다 — 확인해 달라.
- 도구 `scripts/suyoung_3d_wave1e_stage0.py` (sha256 = 등록 §2 = 두 영수증 `tool_sha256`) — `compare_c0` · `roll_check` · `shares_and_route` · `route_relevant_flags` · `tau_by_rule` · `derive_site` · `derive_report` · `cmd_report` · 상수 (`C0_EXACT_KEYS` · 허용폭 · `ROUTE_WINDOW_FRACTION` · `SHARE_CASE_IDS` · `EVALUATOR_RECEIPT_VALUES` · `ARMS`).
- 생산자 `scripts/suyoung_3d_am_benchmark.py` · `scripts/suyoung_3d_stage4_dev.py` (sha256 = 등록 §2 · 읽기만) · 평가기 `scripts/suyoung_3d_wave1e.py` (REPORT 가 `_stats` 를 부른다).
- Wave 1E 원 회수 (C0 이 다시 내야 하는 값의 출처) — `docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/out/<팔>.json` 의 `voxel_load` · `state_npz_sha256` · 평가기 출력 `docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/eval_all_399839.json`.
- 계획 v2 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/plan_after_hold_v2_20261208.md` — §3-3 (몫 식) · §3-5 (길 표) · 머리 결정 줄 둘 (12-08 밤 Q1–Q14 · 12-09 길 (ii)).
- 시험 `scripts/test_suyoung_3d_wave1e_stage0.py` (합성 npz · 40/40 · 1저자 12-09 = 지금 게이트 밖).
- 기록 순서 — 커밋 `2429786d1` (시험 먼저) · `046fddd79` (등록 · 도구 · 블록) · `8defa7c5c` (반입 기록) · `6e34606d0` (1저자 K1–K5 · 실행 시작 기록) · `9a5a9a0bf` (ibb 영수증) · `082ed2d4e` (hit2 영수증 · REPORT · README) · `66c2349de` (길 (ii) 결정).
- 원장 `docs/reviews/findings.json` — `W1EH-P101`–`P302` (열림).

---

## 2. 질문

1. **REPORT 재현.**  두 영수증 sha256 = README (= 두 화면 끝 줄 · 요청자 보고) · REPORT 를 다시 내 커밋된 `stage0_report.json` 과 바이트 같은가 (§3 명령 · 이 세션 python 3.11.18 · numpy 2.4.6 = 같음 · 요청자 보고).
   - REPORT 는 몫 (`shares`) 을 다시 계산하지 않고 hit2 영수증의 `derived.shares` 를 옮긴다 (`derive_report`).  영수증 `results` 의 여섯 경우 (`SHARE_CASE_IDS` · `same_as` 를 따라감) 의 `tau2_bulk_fv` 에서 몫을 네가 새로 계산해 `derived.shares` · REPORT 와 같은가.  `derived.tau2_by_rule` · `pairs` · `c1` 도 `results` 에서 다시 내 같은가.
   - REPORT 의 거부 조건 (schema · site · status · rc · registry · producer · C0 · tool_sha256 같음) 이 등록 §8 · §9 의 뜻과 맞는가 · 빠진 거부 (예: case_plan_sha256 · 입력 sha256 · `registry_overridden`) 가 있으면 P 로.

2. **C0 (등록 §5-2 · K2).**
   - (가) 도구 `C0_EXACT_KEYS` 13 칸 = 등록 §5-2 의 13 칸 · 허용폭 τ² 0.0001 · σ_rel 0.000001 (Decimal) · 정규 JSON 일치 = 보고만 — 코드가 등록 그대로인가.
   - (나) 도구 `ARMS` 에 박힌 영수증 값 (13 칸 · τ² · σ_rel · `voxel_load_canon_sha256`) 이 Wave 1E 원 회수 `out/<팔>.json` 의 `voxel_load` 와 여덟 팔 모두 같은가 (도구의 `canon_sha256` 정의로 다시 냄 · 원 회수 파일에서 직접).
   - (다) 두 영수증의 C0 경우 (`C0__<팔>`) `metrics` 를 원 회수 `voxel_load` 와 직접 대조 — `checks.c0_reproduction` 8/8 (τ² · σ 차 0 · `full_canon_match` 참) 이 맞는가.  hit2 numpy 2.5.5 ↔ 원 회수 numpy 1.26.4 인데 정규 JSON 까지 같다는 것이 자연스러운가 [추론이면 추론으로].

3. **C1R · C0 ↔ C4 · 입력 · 경우마다 (등록 §5-3 – §5-6 · K3).**
   - (가) C1R (① · (1, 1) · 다른 칸 0 / 2,201,600 · τ² · σ 차 0 → EXACT) — 판정 꼴 (EXACT / WITHIN_TOL / FAIL) 과 허용폭 (다른 칸 비율 0.00001 · τ² 0.0001 · σ 0.000001) 이 등록 §5-3 · K3 그대로인가 · 비교 대상이 C0 복셀의 `np.roll` (x +1 · y +1) 인가.
   - (나) "C0 ↔ C4 rgb0 같음" 이 무엇과 무엇을 견주는지 (도구 코드) · 영수증 안의 C0 `metrics` 와 C4 rgb0 `analysis` 를 네가 견줘 넷 모두 같은가.
   - (다) 입력: npz 여덟 sha256 = 등록 §1 · `sha256_after` = 전 · 이름 일치 수 · sha256 일치 수 = 1 · `registry_overridden` 거짓.
   - (라) 경우마다: 계산 72 (hit2) · 9 (ibb) · `same_as` 8 · 4 가 등록 §3-2 의 "같은 창 · 같은 이동이면 C0 으로 잇는다" 와 §3-1 표 (C3 내림 · +1 이 C0 과 같은 팔) 에 맞는가 · FV 수렴 72/72 · 9/9 · 예외 0 · `technical_flags` 0 · `stop_codes` 0 · rc 0 · status DONE.
   - (마) C4 12/12 rc 0 — README 는 "R_ASR 1.0 S/m 10c 포함" 이라 적는다 (등록 §12 는 못 받을 수 있다고 어림).  rc 0 이 그 `analysis` 의 수렴 표지 · 반복 수 (maxiter 5,000 에 닿았나) · 끝 잔차와 같은 뜻인가.  길 규칙과는 무관하다 (등록 §5-5) — README 문장이 맞는지만.

4. **몫 나눔 항등식 · 숫자 (등록 §6).**  여섯 경우 (등록 §6 표의 경우 id) 의 τ² 와 창 — 영수증 `window_box` 의 z0 · nz 가 등록 §3-1 · §3-2 (① [4.00, 90.00] · ④ [4.50, 90.50] · 맞바꿈 · C2X (−½, −½)) 와 같은가 → Δ_total · 세 몫 · 확인 값 둘 · 상호작용 둘 · |창 몫| / |Δ_total| 를 Decimal 로 다시 셈 · 세 몫의 합 = Δ_total (정확히) · 부호 규약 "④ 쪽 − ① 쪽" (창 · 위상 모두 · 등록 §6).  README REPORT 표의 숫자와 같은가.

5. **길 규칙 (등록 §6 행 1–4 · K1) · 결과 전 고정.**
   - (가) 행 1 기술 표지 목록 (`route_relevant_flags` · `shares_and_route` 의 이유 목록) 이 등록 §6 행 1 · §9 의 뜻 (몫 여섯 경우 · C1R FAIL · 입력 바뀜 · C0 ↔ C4 다름 · 예외 · 수렴 실패 · 값 없음 · Δ_total = 0) 과 같은가 · 빠지거나 넘친 것.
   - (나) 행 2 "≥ ½ (같음 포함 · 부호 무관)" · 행 3 "|복셀화| > |동역학|" · 행 4 "그 밖 (같음 포함)" 이 코드 그대로인가 · 순서 (행 1 → 4) 가 등록 그대로인가.
   - (다) 이번 값으로 행 4 (`ROUTE_I_OR_II_FIRST_AUTHOR`) 가 맞는가.  |창 몫| 과 ½ |Δ_total| 의 차를 τ² 단위로 내고, C0 허용폭 (0.0001) · C1 16 오프셋 퍼짐과 견줘 칼날인지.
   - (라) 결과 전 고정: 등록 커밋 `046fddd79` 의 도구 = 두 영수증 `tool_sha256` 인가 · 등록 §5 · §6 · §7 이 그 커밋 뒤 바뀌지 않았는가 · K1–K4 결정 기록 커밋 `6e34606d0` (12-08 17:29 UTC) 이 두 실행 시작 (영수증 `started_utc` · ibb 17:20:45 · hit2 17:25:01 UTC) 보다 늦게 커밋된 것이 "결과 전" 을 해치는가 (첫 결과 = ibb 영수증 끝 · 결정 내용 = 이미 등록 도구 안).

6. **상호작용 읽기 (README).**  README 는 상호작용 둘 (창 −0.1991 · 복셀화 −0.0283) 을 "보고만" 으로 두고, 창 몫 0.477 (½ 미만) · 복셀화 "반대 부호" · 동역학 "셋 가운데 가장 크다" 로 읽는다.  창 상호작용이 창 몫 (−0.2085) 의 대부분이다 — ① 에서 같은 창 바꿈 (확인 값) 은 −0.0094 뿐이다.
   - (가) 등록 §6 대로 "보고만" 인 것은 맞는가.
   - (나) 이 읽기가 뒷받침되는가 — 몫이 나누는 순서에 얼마나 기대는지, REPORT 에 이미 있는 숫자 (④ 의 C1 16 오프셋 · C2 · C2X) 로 다른 순서 (예: 위상을 먼저 맞추고 창을 나중에) 를 만들어, 행 (2 · 3 · 4) 이 바뀌는지 · 어느 몫의 부호 · 크기가 순서에 따라 바뀌는지 보고.  한 칸 굴림 동치 (−½ ↔ +½) 는 ① 에서만 쟀다 (C1R) — ④ 에 쓰면 그 가정을 적는다.
   - (다) README 문장 가운데 순서에 기대는 것을 고쳐야 하는가 · 그것이 길 (ii) 결정에 닿는가.

7. **보고 전용 숫자 (README · 등록 §7).**  다시 냄: ibb 표 (⑤–⑧ 영수증 창 τ² · C3 내림 · 백분율 · ⑦ C2P 2.00 dx 부터 · "= 영수증 창") · hit2 표 (실행 시각 · 도구 초 · 최대 RSS · 판 · CPU) · "보고 전용" 줄 (16 오프셋 τ² CV · 짝 rel_tau2 QS · 정련 · 이동 · 실제 바닥 규칙의 이동 · 시드 셋 CV 둘 · 6c → 8c → 10c R 둘) · "영수증 규칙 행 = 평가기 값" (도구 `EVALUATOR_RECEIPT_VALUES` ↔ `eval_all_399839.json` 직접 대조 · 반올림 규약 · `receipt_rule_matches_evaluator` 가 무엇을 견주나).  등록 §7 · §12 의 표지 ("보고 전용 · 판정 아님" · "단일 짝 · 일반화 아님") 가 README 에 다 있는가.

8. **README 문장 전수 대조.**  README 의 문장마다 근거 (영수증 칸 · REPORT 칸 · 등록 §) 를 대고 맞음 / 고칠 것 / 근거 없음 표를 만든다.  특히 "기술 이유 0" · "C0 ↔ C4 4/4 같음" · "덮어쓰기 없음" · "(numpy 판이 달라도 τ² · σ_rel 차 0)" · "계산 9 (나머지 4 = 같은 창이라 C0 으로 이음)" · "셋 가운데 가장 크다" · "제안일 뿐 결정은 1저자".

---

## 3. 재현 명령 (로컬 · 서버 접속 없음 · npz 없음)

```bash
git fetch origin claude/stoic-knuth-NObVQ-backup
git checkout <리뷰핀>
D=docs/data/suyoung_3d_wave1e_stage0_20261209
sha256sum $D/labpc/stage0_labpc_receipt.json $D/ibb/stage0_ibb_receipt.json $D/stage0_report.json
python3 -B scripts/suyoung_3d_wave1e_stage0.py REPORT --labpc $D/labpc/stage0_labpc_receipt.json \
    --ibb $D/ibb/stage0_ibb_receipt.json --out <임시폴더>/stage0_report.json
#   기대: rc 0 · 화면 끝 줄 sha256 = 커밋된 stage0_report.json 과 같음 (요청자 보고) · numpy 만 있으면 된다 (taichi 불필요)
#   --out 은 리포 밖 임시 폴더로 (커밋된 파일을 덮지 않는다)
python3 -B scripts/suyoung_3d_wave1e_stage0.py CASES --site labpc    # 경우 표 · 값 없음 · case_plan_sha256 = 등록 §2
python3 -B scripts/suyoung_3d_wave1e_stage0.py CASES --site ibb
python3 scripts/test_suyoung_3d_wave1e_stage0.py                     # 선택 · 합성 npz · 기대 40/40 (요청자 보고 · 약 70 초)
git diff 046fddd79 <리뷰핀> -- docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/stage0_registration_20261208.md scripts/suyoung_3d_wave1e_stage0.py
```

- 몫 · 항등식 · 백분율은 네 스크립트로 다시 낸다 (영수증 `results` 에서 · 도구의 `shares_and_route` 를 부르지 않고).  숫자 대조는 표로: 칸 · 우리 값 · 네 값 · 차이 · 허용폭.
- 근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.

---

## 4. 판정문 · 증거 · ZIP

- 판정문 = docs/reviews 폴더의 파일 이름 agy_review_w1e_s0_20261209.md (아직 없음) — 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 범위 · 독립성 한정 · 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대 · 실제) · 숫자 대조 표 · 질문마다 답 · 길 (ii) 결정에 닿는 것이 있는지 한 줄 · README 문장 표 (질문 8) · 닫힌 것 · 닫지 않은 것 · 돌린 명령.
- 증거 = docs/reviews 폴더의 폴더 이름 agy_w1e_s0_evidence_20261209 (아직 없음 · 바이트 그대로 · 네 REPORT 출력 · 네 계산 스크립트 + 출력).
- ZIP = `AGY_W1E-S0-1209_review.zip` · 안 `REVIEW.md` 첫 줄 = `[AGY 독립 리뷰] W1E-S0-1209 — <판정>` · 둘째 줄 = `요청: docs/reviews/agy_w1e_s0_request_20261209.md` · 셋째 줄 = 독립성 한정 (단계 0 설계 = W1E-HOLD-1208 지적 바탕 · hit2 실행 venv = agy 가 쓰던 것).
- 끝나면 네 가지에 커밋 → Claude 인계 ZIP (반입할 커밋의 패치 · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋)) → 1저자에게 ZIP 이름 · 판정 한 줄.

---

## 5. 붙여 넣을 프롬프트 (relay §5-1 + §5-2 + §5-4 · `<리뷰핀>` = 본 세션이 백업 가지에 올린 뒤 채움)

```
너는 1저자 (용훈) 의 GitHub 리포 yonghoon7153-source/Yonghoon-DEM-DFT 에서 일한다.
1. 처음 한 번, 새 폴더에 clone 한다 (줄끝을 바꾸지 않게 · 다음부터는 git fetch 로 받기만):
   git clone --config core.autocrlf=false https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT <폴더>
   그리고 claude/stoic-knuth-NObVQ-backup 의 <리뷰핀> 에서 네 가지 agy/review-w1es0-1209 를 만든다.
2. 시작 전에 CLAUDE.md 와 .claude/skills/relay/SKILL.md 를 읽는다. CLAUDE.md 가 앞선다.
3. 가지: Claude 작업 가지 = claude/stoic-knuth-NObVQ-backup (리뷰 핀이 있는 곳) · 본 가지 = claude/stoic-knuth-NObVQ · 최신 인계 = docs/handoff_return_to_stoic_knuth_20261208.md.
   이 가지들과 claude/rint2-seal-20261118 에는 쓰지 않는다. 네 가지에만 로컬 커밋하고, GitHub 에 push 하지 않는다.
   넘긴 커밋은 rebase · amend 로 고치지 않는다 (고칠 것은 새 커밋).  결과는 Claude 인계 ZIP 으로 만들고, 1저자가 Claude 세션에 올려 반입시킨다.
4. 리포는 공개다: 서버 주소 · 포트 · 계정 · 홈 경로 · 동료 이름 · 메일을 리포에 쓰지 않는다.
5. 서버 (kgy · gabia · ibb) 에 접속하지 않고, 잡을 발사 · 취소하지 않는다. Rint σ (verdict_results.json) 를 열어 보지 않는다.
6. 답은 한국어로 짧게. 확인 안 된 것은 [미확인], 추정은 [추정] 으로 적는다.

할 일 = 반박 리뷰 + 실무 교차검증. 요청서 docs/reviews/agy_w1e_s0_request_20261209.md (리뷰 핀 = claude/stoic-knuth-NObVQ-backup 의 <리뷰핀>) 를 읽고,
고친 사람의 설명이 아니라 diff · 시험 출력 · 네가 직접 만든 작은 반례로 판정한다.
수영 3D Wave 1E 단계 0 의 npz 여덟은 리포에 없고 필요 없다 — RUN 은 다시 돌리지 않는다. 영수증 둘 · 도구 · 등록 대조와 REPORT 재실행만 한다.
요청서의 계산 (REPORT · 몫 나눔 · 보고 숫자) 을 같은 입력 (docs/data/suyoung_3d_wave1e_stage0_20261209/ 의 영수증 둘) 으로 네가 독립으로 다시 해서,
숫자가 같은지 표로 보고한다 (칸 · 우리 값 · 네 값 · 차이 · 허용폭). 다르면 어디서 갈렸는지 줄 단위로 찾는다.
1저자는 12-09 에 이미 길 (ii) 를 골랐다 — 그 결정을 바꿀 만한 것이 있으면 적는다 (결정은 1저자 몫).
판정문 하나 = docs/reviews/agy_review_w1e_s0_20261209.md
  - 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 그 범위
  - 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대값과 실제값)
  - 닫힌 항목 · 닫지 않은 것 · 네가 돌린 명령
증거는 docs/reviews/agy_w1e_s0_evidence_20261209/ 에 바이트 그대로 둔다.
다른 리뷰어의 판정문이 리포에 있어도 열어 보지 않는다.
ZIP 이름 = AGY_W1E-S0-1209_review.zip · 그 안 REVIEW.md 첫 줄 = [AGY 독립 리뷰] W1E-S0-1209 — <판정> · 둘째 줄 = 요청: docs/reviews/agy_w1e_s0_request_20261209.md.
근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
시작 전에 1저자에게 추론 강도를 묻는다. '좁은 재확인' 이면 요청서가 정한 범위만 본다.
HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계로 적는다).
끝나면 네 가지에 커밋하고 Claude 인계 ZIP 을 만든다 — 반입할 커밋의 패치 (git format-patch <리뷰핀>..agy/review-w1es0-1209) · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋).
그리고 1저자에게 ZIP 이름 · 판정 한 줄을 알린다.
```
