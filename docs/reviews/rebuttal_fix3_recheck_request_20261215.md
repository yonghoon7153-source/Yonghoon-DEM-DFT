# 좁은 재확인 요청 (Codex · agy 두 창) — 고침 셋 (펠릿 등록 v2 · 코팅 3B-0 r2 README · 믹서 B2 요약) (FIX3-RECHECK-1215)

- 리뷰 핀 = 첫 프롬프트에 적은 커밋 (이 요청서가 들어 있는 커밋 · 가지 claude/stoic-knuth-NObVQ-backup)
- **요청 ID** = FIX3-RECHECK-1215.
- **대상 (고친 것 셋)**:
  1. 펠릿 등록 초안 v2 = 새 파일 `docs/reviews/w_ad_req04_pellet_prereg_draft_v2_20261215.md` (v1 `docs/reviews/w_ad_req04_pellet_prereg_draft_20261208.md` 은 바이트 그대로 · 역사) — 고침 계획 `docs/reviews/fixplan_req04p_v2_20261215.md` §4 G1–G25.
  2. 코팅 README = 같은 파일 `docs/data/coating_stage3b0_r2_20261214/README.md` 을 고쳤다 (봉인 · 해시 목록 대상이 아니어서 — §3) — 고침 계획 `docs/reviews/fixplan_coat3b0r2_readme_20261215.md` §4 K0–K9.
  3. 믹서 요약 = 같은 파일 `docs/reviews/mixer_b2_multiseed_20261202/result_summary_20261214.md` — 고침 계획 `docs/reviews/fixplan_mxb2sum_20261215.md` §4 M0–M21.
- **고침 계획 셋 = 1저자 12-15 권고대로 비준** (각 계획 머리 한 줄).  고침은 계획에 적힌 문장 그대로다 — 코팅 · 믹서에서 계획 밖으로 바꾼 곳 셋은 §3 · §4 에, 펠릿 v2 가 두 창 값 후보 밖에서 채운 칸과 남은 빈칸은 §2 에 따로 적었다.
- **지난 회차 (리뷰 핀 `c97008b49`)**: 요청서 `docs/reviews/rebuttal_req04_pellet_prereg_request_20261214.md` · `docs/reviews/rebuttal_coating3b0r2_hold_request_20261214.md` · `docs/reviews/rebuttal_mixer_b2_summary_request_20261214.md` · 대조표 `docs/reviews/rebuttal_compare_req04p_20261214.md` · `docs/reviews/rebuttal_compare_coat3b0r2_20261214.md` · `docs/reviews/rebuttal_compare_mxb2sum_20261214.md`.
- **반박 창** = Codex 반박 · agy 반박 두 창에 같은 요청서를 보낸다.
  - 이번 회차의 다른 창 판정문은 리포에 있어도 열어 보지 않는다 (독립).  지난 회차 판정문 (자기 것 · 상대 것) 은 배경으로 읽어도 된다.
  - agy 판정에는 Antigravity 표지를 단다 (Codex verified 아님).
  - 두 판정은 본 세션이 대조표로 정리한다.
- **표지 (그대로)**: 펠릿 = 결과 0 건 · 실행 0 · 봉인 전.  코팅 = `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R2-C1` · 공식 `3B0_R2_HOLD` · `3B-1 r2` 자동 차단.  믹서 = `DEVELOPMENT_DATA_ONLY` · 주 판정 `both_practical_directions = false` · D3 보류.
- **지킬 것**:
  - 새 런은 없다 (서버 접속 없음).  새 값 계산도 없다 — 리포 자료로 다시 읽기 · 다시 나누기만.
  - 문턱 · 정의 · 판정 · 숫자를 바꾸지 않는다.  봉인 · 동결 자산은 0 바이트 무변경이다.
  - **열지 말 것** (제한 자료):
    - Rint ② σ verdict_results.json
    - W_ad 23 런 ③ 판정 (재확정 판정 지표)
    - 트랙 B 12-07 54 런 결과 — 팔별 결과값 · 결과 JSON · CSV · 요청3 현황 `docs/reviews/w_ad_req03_status_20261208.md` 의 결과 행
    - `docs/reviews/w_ad_req04_order_estimate_20261208.md` — 지난 회차 agy 창이 배경으로 연 문서 (54 런 집계 숫자가 든 배경 문서 · 판정문에는 쓰지 않았다고 적음).  제한 범위에 드는지는 1저자가 정한다 (고침 계획 Q12) — 이번에는 두 창 모두 열지 않는다.
  - 판정문 · 증거에 서버 주소 · 포트 · 계정 · 개인 경로 · 개인 이름을 쓰지 않는다.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (이 재확인) | 닫지 않는 것 |
|---|---|
| 각 창의 **자기 지적** (아래 §1 표의 원장 ID) 이 이 고침으로 닫혔는가 — 닫힘 · 부분 · 열림 | 다른 창 지적의 처분 (각 창은 자기 지적만 본다) |
| 고침이 **새것을 들여왔는가** (틀린 출처 · 과장 · 한정어 탈락 · 결과를 본 뒤 고를 수 있는 숫자 · 깨진 가리킴) | 펠릿 봉인 · F0 · 실행 (1저자) · 코팅 r3 설계 · L 완화 · `3B-1 r2` 진입 · 믹서 원고 방향 · 새 런 |
| 고친 문서의 숫자 · 판정 · 문턱이 고치기 전과 같은가 · 새로 들어온 숫자가 리포 파일에서 다시 얻어지는가 (§5 목록) | 원장 상태 (반입 뒤 본 세션이 바꾼다) · 코팅 실행기 결함의 실행기 몫 (`C3R2A-P202` · `C3R2C-P203` — 다음 실행기 판) |

## 1. 각 창의 지적 → 고친 자리

원장 ID (판정문 원래 번호) → 고침 번호 → 자리.  자리 = 고친 문서의 절.

### 1-1. 펠릿 (v2 · 고침 계획 §3 · §4)

| 원장 ID (원래 번호) | 등급 | 고침 | v2 자리 |
|---|---|---|---|
| `R04PC-P101` (Codex P1-01) | P1 | G1 · G2 · G3 | §8-1 · §8-2 · §3-2 · §4-3 |
| `R04PC-P102` (Codex P1-02) | P1 | G5 (+ G13) | §6-3 · §6-4 |
| `R04PC-P103` (Codex P1-03) | P1 | G6 · G9 | §6-2 · §6-3 |
| `R04PC-P104` (Codex P1-04) | P1 | G11 · G12 | §5 D1 · §6-1 · §7-2 |
| `R04PC-P105` (Codex P1-05) | P1 | G13 | §2 L3 · L7 · §6-4 |
| `R04PC-P106` (Codex P1-06) | P1 | G4 · G7 · G8 · G16 · G17 · G18 · G19 · G20 | §4-1 · §4-2 · §5 · §6-1 · §6-2 · §7-1 · §8-2 |
| `R04PC-P201` (Codex P2-01) | P2 | G22 | §7-2 · §12 |
| `R04PC-P202` (Codex P2-02) | P2 | G23 | §8 머리 · §8-2 F0-1 · F0-6 · §10 |
| `R04PC-P301` (Codex P3-01) | P3 | G25 (a)–(g) | 머리 · §0 · §1 · §2 L6 · §6-2 · §11 |
| `R04PA-P101` (agy REQ04P-P1-01) | P1 | G5 · G13 | §6-3 · §6-4 · §8-2 F0-1 |
| `R04PA-P102` (agy REQ04P-P1-02) | P1 | G6 · G7 · G8 | §6-3 · §4-2 · §5 D2 |
| `R04PA-P103` (agy REQ04P-P1-03) | P1 | G1 · G2 · G3 · G4 · G11 | §8-1 · §8-3 · §4-3 · §6-1 · §5 D1 |
| `R04PA-P104` (agy REQ04P-P1-04) | P1 | G9 · G10 | §6-2 · §1 |
| `R04PA-P105` (agy REQ04P-P1-05) | P1 | G14 · G15 · G16 | §2 L4 · §6-5 · §4-1 |
| `R04PA-P201` (agy REQ04P-P2-01) | P2 | G12 | §7-2 |
| `R04PA-P202` (agy REQ04P-P2-02) | P2 | G22 | §7-2 |
| `R04PA-P203` (agy REQ04P-P2-03) | P2 | G19 · G23 | §2 L9 · §8-2 · §10 |
| `R04PA-P204` (agy REQ04P-P2-04) | P2 | G20 · G21 · G24 | §5 D3 · §8-2 F0-2 · §2 L2 · L8 · L10 · §7-3 |
| `R04PA-P301` (agy REQ04P-P3-01) | P3 | G25 (h) (i) | §3-3 · §8-4 |
| `R04PA-P302` (agy REQ04P-P3-02) | P3 | G25 (j) | §2 머리 |
| `R04PA-P303` (agy REQ04P-P3-03) | P3 | G25 (g) | §11 (개인 이름 → '요청자') |

### 1-2. 코팅 README (고침 계획 §3 · §4)

| 원장 ID (원래 번호) | 등급 | 고침 | README 자리 |
|---|---|---|---|
| `C3R2C-P201` (Codex P2-01) | P2 | K4 | §2-1 |
| `C3R2C-P202` (Codex P2-02) | P2 | K1 | §1 |
| `C3R2C-P203` (Codex P2-03) | P2 | K2 (README 몫 · 실행기 몫은 다음 실행기 판) | §1 운영 메모 |
| `C3R2C-P301` (Codex P3-01) | P3 | K6 | §2-2 |
| `C3R2C-P302` (Codex P3-02) | P3 | K8 | §3 |
| `C3R2A-P201` (agy COAT3B0R2-P2-01) | P2 | K4 | §2-1 |
| `C3R2A-P202` (agy COAT3B0R2-P2-02) | P2 | K2 (README 몫 · 실행기 몫은 다음 실행기 판) | §1 운영 메모 |
| `C3R2A-P203` (agy COAT3B0R2-P2-03) | P2 | K6 | §2-2 |
| `C3R2A-P204` (agy COAT3B0R2-P2-04) | P2 | K3 · K8 | §2 · §3 |
| `C3R2A-P301` (agy COAT3B0R2-P3-01) | P3 | K1 | §1 |
| `C3R2A-P302` (agy COAT3B0R2-P3-02) | P3 | K5 | §2-1 |
| `C3R2A-P303` (agy COAT3B0R2-P3-03) | P3 | K7 · K9 | §2-2 · §3 |

### 1-3. 믹서 요약 (고침 계획 §3 · §4)

| 원장 ID (원래 번호) | 등급 | 고침 | 요약 자리 |
|---|---|---|---|
| `MB2SC-MS01` (Codex MS-01) | P2 | M7 · M8 | §4-5 · §4-6 · §4-8 |
| `MB2SC-MS02` (Codex MS-02) | P2 | M1 · M8 · M14 | §1 · §4-8 · §5 후보 5 |
| `MB2SC-MS03` (Codex MS-03) | P2 | M12 · M13 · M16 | §5 |
| `MB2SC-MS04` (Codex MS-04) | P2 | M15 · M17 · M19 | §5 · §6 · §7 |
| `MB2SC-MS05` (Codex MS-05) | P3 | M10 · M14 | §4-9 ⓑ · §5 후보 5 |
| `MB2SC-MS06` (Codex MS-06) | P3 | M19 | §7 |
| `MB2SA-P201` (agy MXB2SUM-P2-01) | P2 | M12 – M14 · M16 | §5 |
| `MB2SA-P202` (agy MXB2SUM-P2-02) | P2 | M17 | §6 |
| `MB2SA-P203` (agy MXB2SUM-P2-03) | P2 | M6 · M7 · M8 · M18 | §4-2 · §4-5 · §4-8 · §7 |
| `MB2SA-P204` (agy MXB2SUM-P2-04) | P2 | M21 | §8 |
| `MB2SA-P205` (agy MXB2SUM-P2-05) | P2 | M2 · M3 · M4 | §2 |
| `MB2SA-P301` (agy MXB2SUM-P3-01) | P3 | M19 | §7 |
| `MB2SA-P302` (agy MXB2SUM-P3-02) | P3 | M9 · M11 · M20 | §4-9 ⓐ · §4-10 · §7 |
| `MB2SA-P303` (agy MXB2SUM-P3-03) | P3 | M19 (요청서 S1 의 'M README §3' 오기 = 지난 요청서라 고치지 않음 · 이 요청서부터 '§2-2') | §7 |

## 2. 펠릿 v2 — 따로 봐 달라는 것

- **숫자 칸의 출처 표지** (고침 Q8): agy 후보를 채택한 칸은 [agy 후보] 표지 · 정본 카드 (`zunker2025_dem_large_deformation_compaction` · `var2026_sulfide_se_mechanical_properties_local_indentation_pellet` · `miss2026_insitu_conductivity_porosity_pressure_compaction`) 에 있는 값은 카드 표지 · 카드에 없는 값은 [가정] (v2 §4-1 · §6-5 · §8-1 · §8-3 · §8-1 아래 [우리 확인] 줄).  카드 대조가 맞는가.
- **v2 가 새로 채운 칸** (두 창 값 후보 밖 · v2 §13): S5 방식 · 정착 (계획 G16 이 'v2 에서 채워 재확인에 낸다' 고 적은 칸) · 미결합 쌍 기준 (§4-1 아래) · 구현 확인의 하한 · 표본 수 (§7-1) · 등급별 요약표 열 이름 (§7-3) · 횡 점검 차이 분모 = 그 행의 σ_zz (§6-5 · 등록 r2 §3-1 의 1 % 규칙).
- **남은 빈칸 ⬜** (봉인 전 · 두 창 값 후보 없음 · v2 §13): 법선 감쇠 η_n · x_γ,t · 제하 기울기 비교 구간 · 단계마다 최대 걸음 · 재시도 한도 · S6 변형률 속도 대조 런의 침대 · 시점 · 구현 확인의 차이 분모.  v2 규칙 = 빈칸이면 F0 · 봉인 안 함 (G1 · G16).  이 빈칸이 지금 상태로 받아들일 만한가, 어느 빈칸이 자기 P1 을 열어 두는가.
- **B ≥ 0.5 를 덤프 간격 (100 걸음) 으로 볼 때의 한계** (v2 §6-3 · §12) — 지난 회차 두 창 모두 따로 짚지 않았다 (계획 G5 [우리 판단]).
- 팔 수: 덧팔 12 → 22 (D3 1 런 · G20 + D1 W 0.11 9 런 · 고침 Q6).  비용은 F0-6 실측으로 확정 (agy 의 40–350 코어·시간은 옮기지 않았다 · v2 §10).

## 3. 코팅 README — 따로 봐 달라는 것

- **봉인 여부 확인 (고치기 전)**: 폴더의 해시 목록 `docs/data/coating_stage3b0_r2_20261214/return_406840/SHA256SUMS.txt` 는 회수 파일 9 개만 덮는다 (README 없음).  `docs/data/coating_stage3b0_r2_20261214/recheck_20261214.json` 은 평가기 sha256 만 적는다.  실행기 폴더 `docs/reviews/coating_stage3b0_r2_run_20261213/` 와 진행 기록에 README 를 덮는 봉인 기록이 없다 — 3B-0 r2 HOLD 봉인은 이 재확인 · 1저자 비준 뒤다 (고침 계획 §8 4).  ⇒ README 를 같은 파일로 고쳤다 (덧붙임 파일을 따로 만들지 않았다).  `return_406840/` · recheck JSON 은 바이트 그대로다.
- 지난 회차 두 창의 증거는 고치기 전 README 의 sha256 (`a04ab0e2…`) 을 적었다 — Codex `docs/reviews/codex_coat3b0r2_hold_evidence_20261214/replay.py` · agy `docs/reviews/agy_coating3b0r2_hold_evidence_20261214/verify_coat3b0r2_hold_output.txt`.  새 핀에서 README 한 줄이 달라지는 것은 고친 결과다 — 나머지 해시 (recheck JSON · `return_406840/` 9 파일 · 실행기) 는 같아야 한다.
- **계획 밖 한 곳**: K5 의 `max_Pi_over_max_w_b` 7 팔 0.0 에 출처 괄호를 더했다 — "(recheck JSON 의 L 세부 · 팔 영수증 `ledger_summary` 의 같은 칸은 null)".  0.0 은 recheck JSON 의 L 세부 칸이고, 팔 영수증의 같은 이름 칸은 null 이다 [우리 확인].
- 실행기 결함 (`C3R2A-P202` · `C3R2C-P203`) 은 README 문구 몫만 닫는다 — 실행기 몫 (범용 `RUN_DIR` 상속 · `status` 의 활성 경로) 은 다음 실행기 판이고 이번 동결 실행기는 그대로다.

## 4. 믹서 요약 — 따로 봐 달라는 것

- **계획 밖 두 곳**:
  - M3 의 새 문장 "§3 표 아래 첫 줄과 같은 말" 을 "§3 표 아래 **둘째** 줄과 같은 말" 로 적었다 — '걸침 · 안을 나누지 않았다' 는 §3 표 아래 둘째 줄 (고치기 전 L48) 에 있고, 계획 §7 Q4 도 '§3 L48' 이라 적었다 (계획 글의 가리킴 실수).
  - §5 후보 '2–4.' 줄 앞뒤에 빈 줄을 넣었다 — 글자는 계획 그대로이고, 목록 번호 (1 · 5) 가 렌더 때 이어 붙지 않게 한 것이다.
- 봉인 기록 두 폴더 (`docs/data/mixer_b2_readout_400600_20261209/` · `docs/data/mixer_b2_mixing_402170_20261209/`) 는 0 바이트 무변경이다.  지난 회차 증거가 적은 요약 sha256 (`cffab96c…` · Codex `docs/reviews/codex_mxb2sum_evidence_20261214/arith.json` · agy `docs/reviews/agy_mxb2_sum_evidence_20261214/verify_mxb2_sum_output.txt`) 은 고치기 전 판이다.

## 5. 새로 들어온 숫자 — 다시 얻을 곳 (새 계산 없음 · 다시 읽기 · 나누기 · 빼기만)

| 문서 | 숫자 | 리포 출처 |
|---|---|---|
| 코팅 README §1 | 출처 해시 25 칸 · 고유 경로 20 · `driver.py` 없음 · `git_head_sha` null | `docs/data/coating_stage3b0_r2_20261214/return_406840/stage3b0_r2_summary.json` 의 `provenance` 세 표 · 실행기 `docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh` 의 핀 21 |
| 코팅 README §2-1 | 등록 잔차 최댓값 1.92e-13 (`S3B0R2_C36_MU50_DT36_S202`) · 세 부분 합 0 · `max_Pi_over_max_w_b` 0.0 · NEG 칸 | 팔 영수증 7 (`ledger_summary`) · recheck JSON 의 L · NEG 세부 · NEG 두 팔의 `blade_projection_diag.n_hold_free_jbn_pos` |
| 코팅 README §2-1 참고 줄 | +9.2e-24 – +2.5e-23 | `docs/reviews/agy_review_coating3b0r2_hold_20261214.md` R2 의 3) (합성 1 걸음 · Antigravity 판정) |
| 코팅 README §2-2 | 37.13 % · 45.60 % · 16.46 % · `I_pinch` 0.532 · 0.546 · s202 사다리 d2 52.0 % · R 0.038 · 압착 원판 수 3 → 2 → 2 | recheck JSON 의 C 세부 (`nonzero_pinch_per_arm` · `I_pinch_collapse_diag`) |
| 믹서 요약 §4-5 | 잡 시작 16:20:52Z · `rules.count_rule = observer` · 커밋 `ec759fc3d` 16:21:29Z · 첫 팔 판독 출력 16:23:21Z · 36 초 · 112 초 | `docs/data/mixer_b2_readout_400600_20261209/out/receipt.json` · `git log -1 --format=%cI ec759fc3d` · `docs/reviews/agy_review_mxb2_res_20261209.md` L220–L221 |
| 믹서 요약 §4-8 · §5 후보 5 | S₀(C) − S₀(U) = −0.0071 – −0.0179 (16×16×4 · 12×12×3) · 8×8×2 부호 섞임 · E0 관측 수 136 · 693 · 99,171 | `docs/data/mixer_b2_mixing_402170_20261209/out/arms/*.json` 의 `mixing.grids[].S0` · `docs/data/mixer_b2_mixing_402170_20261209/README.md` L63 |
| 믹서 요약 §5 · §6 | N0 38.435 % · C 팔 군집 몫 72.2–72.5 % · 상대 감소 2.3–2.4 % · 1,800 · 87 | `docs/reviews/mixer_b2_prereg_20261124/registration.md` L5 · 요약 §3 표 · `docs/data/mixer_b2_mixing_402170_20261209/out/arms/*.json` |
| 믹서 요약 §7 | 0.954 · 0.952 · 0.9524 · E0 t₀ 0.996 | `docs/data/mixer_highbo_devu_prelim_20261006/README.md` L60–67 · `docs/data/mixer_contact_reader_refs_20261005/README.md` L42 · `docs/data/mixer_e0_pilot_20261116_return/receipt.json` L224 |
| 펠릿 v2 | 새 계산 없음 — 숫자는 v1 · 지난 회차 agy 판정문 (agy 후보) · 정본 카드에서 옮겼다 | 카드 = `git show origin/claude/friendly-meitner-lldvar:litdb/papers/<slug>.md` · 러너 줄 대응 = `git show d94c55861:scripts/req03_trackb_pellet_runner.py` ↔ 리뷰 핀의 같은 파일 · agy 증거 `docs/reviews/agy_req04_pellet_prereg_evidence_20261214/verify_req04p_prereg_output.txt` L99–L103 |

- diff 보기: `git diff c97008b49 <리뷰 핀> -- docs/data/coating_stage3b0_r2_20261214/README.md docs/reviews/mixer_b2_multiseed_20261202/result_summary_20261214.md` · v1 ↔ v2 = `git diff --no-index docs/reviews/w_ad_req04_pellet_prereg_draft_20261208.md docs/reviews/w_ad_req04_pellet_prereg_draft_v2_20261215.md`.

## 6. 질문 (판정마다 P1 · P2 · P3)

범위 = X1 (자기 지적이 닫혔는가) · X2 · X3 (고침이 새것을 들여왔는가) 뿐이다.  X4–X7 은 그 둘을 이번에 고친 자리에 대고 묻는 세부 질문이다 (범위를 넓히지 않는다).

| # | 질문 | 자리 |
|---|---|---|
| X1 | 자기 지적 (§1 표 · 자기 창 원장 ID) 마다: 닫힘 · 부분 · 열림 — 고친 자리를 가리켜 | §1 · 세 문서 |
| X2 | 고친 문서의 숫자 · 판정 · 문턱이 고치기 전과 같은가.  새로 들어온 숫자 (§5) 가 리포 파일에서 다시 얻어지는가 | 세 diff · §5 |
| X3 | 고침이 새 결함을 들여왔는가 — 틀린 출처 · 과장 · 한정어 탈락 · 결과를 본 뒤 고를 수 있는 숫자 · 깨진 가리킴 · 계획 밖 세 곳 (§3 · §4) | 세 diff |
| X4 | (펠릿) 숫자 칸 · v2 가 새로 채운 칸 · 남은 ⬜ (§2) 가 봉인 전 상태로 받아들일 만한가.  어느 ⬜ 이 자기 P1 을 열어 두는가 | v2 §4-1 · §6-5 · §7 · §8-1 · §13 |
| X5 | (펠릿) B ≥ 0.5 를 덤프 간격 (100 걸음) 으로 볼 때의 한계 | v2 §6-3 · §12 |
| X6 | (코팅) README 를 같은 파일로 고친 판단 (봉인 · 해시 목록 대상 아님) 이 맞는가 | §3 · README §1 |
| X7 | (믹서) 계획 밖 두 곳 (§4) 이 맞는가 | 요약 §2 · §5 |

## 7. HOLD 규칙
- HOLD = 보고한 숫자나 주장을 바꾸는 **새 P1** 에만 쓴다.
- 자기 지적이 '부분' 이면 남은 몫을 P2 · P3 로 적는다 — 그 남은 몫이 보고 숫자 · 주장을 바꾸는 P1 일 때만 HOLD.
- P2 · P3 = 알려진 한계다 — 원장에 적고 그대로 간다 (1저자 11-16 실행 우선 규칙).
- 범위 밖 지적 (상대 창 지적 · 새 설계 제안 · 봉인 · F0 · r3 · 원고 방향) 은 따로 적어 주면 원장에 올린다.

## 8. 돌려받을 것
- **판정문** (트랙마다 자기 지적의 닫힘 · 부분 · 열림 수 + 새 지적 P1 · P2 · P3 + 고칠 문장 제안 · 전체 GO / HOLD):
  - Codex = docs/reviews/codex_review_fix3_recheck_20261215.md
  - agy = docs/reviews/agy_review_fix3_recheck_20261215.md (Antigravity 표지)
- **증거** (있으면 · 바이트 그대로 · 다시 읽기 스크립트와 출력): Codex = docs/reviews/codex_fix3_recheck_evidence_20261215/ · agy = docs/reviews/agy_fix3_recheck_evidence_20261215/
- **ZIP** (relay 꼴 인계 ZIP — 판정문 · 증거 커밋의 패치 · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋)):
  - Codex = `CODEX_FIX3-RECHECK-1215_review.zip` · agy = `AGY_FIX3-RECHECK-1215_review.zip`
  - 그 안 REVIEW.md 첫 줄 = [CODEX 독립 리뷰] FIX3-RECHECK-1215 — <판정> (agy = [AGY 독립 리뷰] …) · 둘째 줄 = 요청: `docs/reviews/rebuttal_fix3_recheck_request_20261215.md`.
- 새 런 · 새 값 계산은 하지 않는다 (리포 자료로 다시 읽기만).
