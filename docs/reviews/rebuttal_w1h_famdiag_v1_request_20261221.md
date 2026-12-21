# 등록 초안 반박 요청 (Codex · agy 두 창 · 같은 요청서) — 수영 Wave 1H s202 f_AM 원인 진단 등록 초안 v1 (W1HFD-V1-1221)

- **리뷰 핀** = 이 요청서를 담은 커밋.  sha 는 프롬프트에 적는다 (가지 `claude/sdcp-dem-manuscript-si-pqwtv8` = 지금의 Claude 작업 가지 · 서브 세션).
- **요청 ID** = W1HFD-V1-1221.  **반박 창 = Codex · agy 두 창에 같은 요청서** (1저자 12-21 *"그리고 agy 돌아와서 반박에 agy 써도돼"*).  두 창은 서로의 판정문을 보지 않는다 · 1저자가 두 ZIP 을 함께 반입하면 Claude 가 대조표로 정리한다.
- **대상** = 등록 초안 v1 `docs/reviews/suyoung_3d_w1h_fam_diag_20261221/preregistration_draft_v1.md` (395 줄 · 반입 `5e5800b53`) + 바뀐 것 지도 `docs/reviews/suyoung_3d_w1h_fam_diag_20261221/v1_changes.md` + 짝 코드 조사 `docs/reviews/suyoung_3d_w1h_fam_diag_20261221/code_survey.md`.
- **이력** = v0 `docs/reviews/suyoung_3d_w1h_fam_diag_20261221/preregistration_draft.md` (반입 `886fa60c7` · 바이트 그대로) → 내부 사전 공격 `docs/reviews/suyoung_3d_w1h_fam_diag_preattack_20261221/REPORT.md` (반입 `d64df53b3` · 독립 조수 · 합성 반례 `cx/` · 출력 `out/` · 새 결함 P1 3 · P2 8 · P3 8 = 원장 `PAFD-01` – `PAFD-19`) → v1 (조수 · 19 건 모두 고침 · 원장 claimed_fixed `5e5800b53`).
- **계기**: 1저자 12-21 *"ㅇㅇ ㄱㄱ 관련해서 답답하더라도 확실하게 무결성을 얻고 1 track 가압 simulation 만들어보자"* = W1H 기계 HOLD (s202 `Δf_AM` = 0.0581 ≥ 0.05) 의 원인을 **결과 전 규칙**으로 가르는 새 등록.  W1H README `docs/data/suyoung_3d_wave1h_12c14c_20261217/README.md` §4 의 재개 조건 줄.
- **지금 상황**: 결과 0 건 · 도구 0 (가칭 `suyoung_3d_w1h_famdiag.py` · 아직 없음) · 실행 0 · 서버 접속 0 · 1저자 등록 GO 전.
- **표지 (v1 머리 그대로)**: `DEVELOPMENT_DATA_ONLY / W1H_FAMDIAG_S202_POSTHOC_LAB20261014` (이름 = 가칭 · v1 Q6) · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `role: diagnostic_only` · `posthoc_design: true` (s202 의 `Δf_AM` 을 본 뒤 설계).  **이 진단은 W1H 판정 (`SCIENTIFIC_HOLD`) · 문턱 · 추정량을 바꾸지 않는다.**

## ★ 결과 눈가림 — 리뷰어도 지킨다

- **열지 않는다**: W1H 회수 `docs/data/suyoung_3d_wave1h_12c14c_20261217/return_420783/` 전체 · W1G Stage 1 회수 `docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/` 전체 · W1F 회수 폴더.  `git show` · `git cat-file` 로 다른 판에서 꺼내 보지도 않는다.  이유 = 진단 규칙이 12c · 14c 추적 값을 보지 않고 정해져야 한다 (v1 §0-1 · §5-6).
- 그 밖 제한: `**/verdict_results.json` · `docs/data/req03_trackb_pellet_20261207/` · `docs/data/req03_trackb_rerun_20261209/legacy_compare_counts.json` · `docs/reviews/w_ad_req04_order_estimate_20261208.md` · `docs/reviews/coating_mpm_cluster_stage2b_20261203/results*` · W_ad 23 런 ③ 판정.
- `docs/data` · `docs/reviews` 를 통째로 재귀 검색하지 않는다.  영수증 · 상태 파일의 칸 이름은 코드 (생산자 `scripts/suyoung_3d_am_benchmark.py` · 평가 도구 `scripts/suyoung_3d_wave1h.py` · `scripts/suyoung_3d_wave1g.py`) 에서 읽는다.
- 반례는 합성 입력으로만 만든다 (사전 공격 `cx/` 와 같은 꼴).

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| v1 의 분류 규칙 (§3 진단량 · §4 해석 규칙) 이 **한 입력에 한 분류** 를 내는가 (경계 · 비유한 · 분모 0 · 칼날 포함) · 표현 몫을 '상판 접촉 사건' 이나 '격자 귀속' 으로 잘못 읽는 길이 남았는가 | W1H 판정 · 문턱 (`|Δf_AM| < 0.05`) · 추정량 (`f_am_top_hold_end`) · 시드 쌍 |
| 사전 공격 19 건 (`PAFD-01` – `19`) 이 v1 에서 닫혔는가 (닫힘 · 부분 · 열림) · 고치며 새 결함이 생겼는가 | 도구 구현 · 시험 (등록 GO 뒤 · 다음 반박 회차) |
| 입력 지문 · 결속 (`PASS` · `TECH_ERROR` · `PENDING_BINDING` · `BIND`) · 고정 코드 · 열람 순서가 결과 전에 값을 보이는 길을 막는가 | 물리 원인 주장 · `12c` 자격 · 격자 수렴 · `16c` · 새 시드 · GPU |
| 사후 설계 정직성 (§0-1 · 본 세션 열람 [미확인] 기재) 이 시비를 막기에 충분한가 | 1저자 Q1 – Q12 의 답 (두 창 판정 뒤 처분표와 함께) |

## 1. 질문

- **Q-A ((ii) 몫 · 문턱)** — v1 §7 그대로: "(ii) 의 점 세로 폭 몫과 띠 끝 민감도 문턱 `θ = max(0.025, 3ν)` (§3-2 · §4-1) 이 점 격자 표현 몫을 (ii) '상판 접촉 사건' 으로 읽는 길을 막는가?  그 대가로 알갱이 하나의 접촉 검출을 `N_flip` 에만 맡기는 것이 (ii) 의 정의 ('닿은 알갱이 또는 닿은 조성 몫이 다름') 를 지키는가 — 아니면 대안 (`ΔS_0.10` 을 (ii) 신호에서 뺌) 이 나은가?"
- **Q-B ((iii) 교차 분해)** — v1 §7 그대로: "(iii) 의 교차 분해 규칙 (§4-2 · 두 `rep` 같은 부호 `≥ 0.025` ∧ 두 `geo` `< 0.025` · 대조 s101 은 `rep` 만) 이 정적 근사 (`pt_am` 아님) 위에서 '격자 귀속 표현' 을 가르기에 충분한가, 지나친가 — 상판 위상 (`frac(z_lid/dx)`) 에 따른 교차 항 흔들림과 대조 정의의 비대칭을 포함해서."
- **Q-C (열람 경계 · 사후 설계)** — v1 §7 그대로: "§0-1 의 본 세션 열람 [미확인] (12c · 14c 영수증) 기재 · `PENDING_BINDING` · `BIND` 단계 · 고정 코드 · `detail.json` = 결과 파일 규칙 (§2-2 · §2-3 · §5-6) 이, `posthoc_design: true` 인 이 등록에서 '결과를 보고 규칙 (D1 보간 지점 1/3 · 2/3 포함) 을 골랐다' 는 시비를 막기에 충분한가?"
- **Q-D (일반)** — 위 셋 밖에서 분류가 바뀌는 새 반례 (P1) 가 있는가.  특히 v1 이 사전 공격 후보에서 바꾼 일곱 곳 (`v1_changes.md` §2: 보간 지점 1/3 · 2/3 · (iii) 셋 나눔 · `ν` 이름 · D2–D4′ 칼날 `1e-9` · `BIND` · R3 뺌 · G2 목록에 가림 전 목록) 과 코드 사실 ([코드] 줄 번호) 의 대조.

## 2. 요청자가 돌린 것

| 무엇 | 결과 | 표지 |
|---|---|---|
| 사전 공격 반례 cx01 – cx05 (반입 뒤 이 리포 트리 · `python3 -B`) | 다섯 출력 모두 커밋된 `out/` 과 바이트 같음 · rc 0 | 직접 재현 (요청자) |
| cx06 위생 (대상 = v0 · 조사 두 파일 · 이 스크립트에 박힌 대상) | 0 건 · 고정 라벨 빠짐 없음 | 직접 재현 (요청자) |
| v1 두 파일 위생 훑기 (주소 · 메일 · 홈 경로 · 개인 작업 경로 · 모델 이름 · 원격 접속 명령) | 0 건 | 직접 재현 (요청자) |
| v1 규칙을 사전 공격 합성 입력에 댄 재확인 (표현만으로 나는 (ii) 신호 0/24 · 0/25 · 0/100 · 생산자 꼴 SE 0/3 · 알갱이 하나 더 닿음 = `ΔS` 로 0/4 → `N_flip` 몫 · cx02 상판 위상 셋 한 분류 · cx03 '(iii) 충족' 오판 사라짐 · cx04 [a] TECH_ERROR · [b] 한 답 · [d] (i) 판단 불가 + 대조 표지) | v1 조수 보고 · 리포에 출력 없음 | 요청자 보고 (관찰 · 도구 시험으로 다시 고정할 것) |

## 3. 지킬 것

- 판정문 (아직 없는 파일) = docs/reviews/codex_review_w1h_famdiag_v1_20261221.md · docs/reviews/agy_review_w1h_famdiag_v1_20261221.md · 증거 = docs/reviews/<리뷰어>_w1h_famdiag_v1_evidence_20261221/ (바이트 그대로).
- 서버 접속 · 잡 발사 0 · 리포 공개 (주소 · 포트 · 계정 · 홈 경로 · 노드 이름 · 사람 이름 · 메일 금지).
- HOLD = 분류 · 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계로).
- 다시 돌리기: `cd docs/reviews/suyoung_3d_w1h_fam_diag_preattack_20261221 && PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 python3 -B cx/cx01_s010_lattice.py` (cx02 – cx05 같은 꼴 · cx06 = 리포 뿌리를 인자로).  돌린 뒤 `__pycache__` 를 지운다.
