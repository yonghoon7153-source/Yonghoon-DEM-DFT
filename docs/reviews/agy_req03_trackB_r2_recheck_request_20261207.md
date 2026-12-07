# agy 반박 리뷰 요청 (좁은 재확인) — W_ad 요청문_03 트랙 B 사전등록 초안 r2 (2026-12-07)

- **요청 ID**: `REQ03B-R2-1207`
- **앞 회차**: `REQ03B-R1-1207` (판정 = HOLD · 새 P1 1 · P2 4 · P3 3 · 판정문 `docs/reviews/agy_review_req03_trackB_r1_recheck_20261207.md` · 증거 `docs/reviews/agy_req03_trackB_r1_recheck_evidence_20261207/` · 우리 트리 재현 = 네 출력 · r1 확인 출력 바이트 같음 · LAMMPS 발췌 20 조각 = 상류 원문 글자 같음 (`docs/reviews/agy_req03_trackB_r1_recheck_evidence_20261207/_repro_ours_20261207/README.md`) · 원장 `RQ3BR-P101`–`P303` + 재개방 `RQ3B-P202`).  앞 회차 판정문 · 증거는 너 (agy) 의 것이라 읽어도 된다.
- **리뷰 핀**: 가지 `claude/sdcp-dem-manuscript-si-pqwtv8` 의 이 요청서를 처음 넣은 커밋 (sha 는 프롬프트에 적는다).  r1 = 커밋 `37bf0dc11` 의 초안 (네 앞 회차 리뷰 핀의 초안과 바이트 같음 · sha256 a8567475…).
- **리뷰어**: agy 반박 창 (1저자 12-06 저녁 편성 *"여기서 work 진행하고 agy한테는 반박을 받을거야"*).
- **처분 · 결정**: 1저자 12-07 = **A안** — §3 G-O 54 런을 `pair_style zero` (순수 BPM 망 · 비결합 Hertz 없음) 로 · 비결합 쌍 관통 진단 열 `n_nonbonded_overlap` (r < 2R) · 두 입자 시험 T1b + 새 P2 넷 · P3 셋을 같은 판에 (네 대안 B · 비권고 C 는 쓰지 않음) → 초안 r2 (문서만 · 실행 0) → **이 좁은 재확인** → 1저자 비준 (봉인 · 구현 · 실행은 그 뒤 · 요청자 답 Q-a … Q-d 는 여전히 대기).
- **대상 (결과 0 건 · 실행 0)**:
  1. 초안 r2 `docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md` — 바뀐 곳 = `[r2 · RQ3BR-Pxxx]` 표지 · 머리의 '바뀐 줄' 목록 (105 줄 = git diff 와 같음) · 머리의 원장 ID 대응표 · 틀린 r1 문장 = '옛 (r1):' 뒤 · 새 §6-2 (네 Q1–Q11 처분) · §8 ⑩–⑬.
  2. r2 확인 스크립트 `docs/reviews/w_ad_req03_trackB_r2_evidence_20261207/check_req03b_r2.py` · 출력 `docs/reviews/w_ad_req03_trackB_r2_evidence_20261207/check_req03b_r2_output.txt` (r2 판 rc 0 · [OK] 85 · [FAIL] 0) · `docs/reviews/w_ad_req03_trackB_r2_evidence_20261207/check_req03b_r2_on_r1_output.txt` (같은 스크립트를 r1 판에 = rc 1 · [OK] 29 · [FAIL] 56) · 설명 `docs/reviews/w_ad_req03_trackB_r2_evidence_20261207/README.md`.
  3. (참고 · 고치지 않음) 정본 가지 `claude/friendly-meitner-lldvar` 의 litdb 카드 song2025_porous_argyrodite_modulus_fracture_toughness §3.1 (Song E 의 시험 방식 · git show 로 읽기만).

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| 새 P1 `RQ3BR-P101` (네 번호 REQ03B-R1-P1-01) — §3-1 · §3-2 의 `pair_style zero` · §3-4 의 비결합 관통 · 균열 닫힘 열과 결과 전 한정 규칙 · §5-4 · §5-5 의 T1b · T1b-음성 이 네 판정문 §1 의 HOLD 해제 조건을 채우는지 · 재개방 `RQ3B-P202` 의 남은 둘 (Hertz 제외 기전 · E/d 팔 k_s) | 구현 · 실행 (두 입자 시험 · 집합체 · 시험 먼저 · 1저자 GO 뒤) · 결과 판독 · CSV 실제 값 |
| P2 넷 — `RQ3BR-P201` (frame average 명시 · 압축 파단 기록 · T1c) · `RQ3BR-P202` (E/d 팔 k_s = 주 팔 Mindlin 고정 · 그 팔 dt 점검) · `RQ3BR-P203` (횡 σ_xx = σ_yy = 0 권고 · 1 % 확인) · `RQ3BR-P204` (smooth no 명시 · T6 G_out = ∫F du · engpot = smooth no 에서만) | 트랙 A (DFT 분리 곡선) · 요청자 답 넷 · G-M 추출기 · G-E 를 다시 넣는 일 |
| P3 셋 — `RQ3BR-P301` (확인 스크립트 1e-11 · `>=`) · `RQ3BR-P302` (그림 (a) 여섯 W = T1 ∪ T2 · 벽개선 W_f 0.43) · `RQ3BR-P303` (T8 `run 0` · dt 예비 T_b,min/400 · 첫 상자 10 λ_ref = 12 µm) | §2-0–§2-4 (입력 · 사상 식 — r2 는 바꾸지 않음 · 앞 회차에서 닫힘) · 원고 · 인계표 숫자 · 웹앱 |
| r2 가 새로 정한 결과 전 규칙: ρ 한정 등급 (0.1 · 1) · 압축 파단 기록 간격 (100 걸음) · 횡 제어 문턱 (1 %) · λ_ref 1.20 · T1b 의 걸음 · 기대값 | 기존 판정 문턱 (E_eff 0.5 % · 장부 2 % · T1–T8 판정선) · 54 런 합계 — 바꾸지 않음 |

HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 · P2 · P3 = 알려진 한계로 적는다 (11-16 실행 우선).

## 1. 질문 (r2 가 바꾼 곳만)

- **Q1 (`RQ3BR-P101` · 해제 조건)** §3-1 '고정' · '파단 뒤' 와 §3-2 G-O 행의 `pair_style zero` 규약이 네 판정문 §1 의 해제 조건 (수정 없는 상류 098ffdefa525 동작과 정합 · `pair_style zero` 명시 · `n_nonbonded_overlap` 열 · G_out 에 비결합 마찰 없음 명시) 을 채우는지.  비결합 힘이 다른 길로 다시 생기는 자리 (위아래 처방 입자층 · 재축척 · 횡 제어 · 감쇠) 가 남았는지.
- **Q2 (비결합 관통 정의 · 한정 규칙)** `n_nonbonded_overlap` = 결합 없던 쌍 (r < 2R · 렌즈 밖 관통 · 결합 생성 직후 0) + 파단 쌍 (r < 2R · 렌즈 안 열린 균열 · 수만 기록) 으로 나누고, 크기는 ρ_nb = F_H(깊이)/f_rc,med (F_H = (4/3)E*√(R/2)δ^{3/2}) · ρ_cl = (r₀ − r)/δ_c 로 잰다.  결과 전 등급 (ρ < 0.1 한정 없음 · 0.1–1 문장 한정 · ≥ 1 = `pure_bond_network` 로 Song · Xie 대조 밖 · 등급이 다른 두 팔은 비교 N/A) 이 규칙으로 맞는지 · 파단 쌍이 다시 닿는 기준을 2R 이 아니라 r₀ 로 둔 것이 맞는지.
- **Q3 (T1b · T1b-음성 · 걸음 순서)** T1b (세 입자 · 결합 1–2 하나 · 단계 A 2000 걸음 1.5 u_c · 단계 B 3000 걸음 2.3 u_c + 입자 3 을 g 0.02 + d₃ 0.05 µm) 의 기대값 (A1334 파단 · `n_nb_overlap_never` B858 · 균열 닫힘 B1957 · ρ_nb 0.1 B1086 · 1 B1916 · ρ_cl 0.1 B2087 · 끝 ρ_nb 2.8829 · ρ_cl 0.8000 · 칼날 여유 1.72e-7 µm) 과 T1b-음성 판정 (A1334 F₂ = 0 · A1335 F₂,z ≥ f_rc · 기대 389.2 µN = 11.92 f_rc) 이 상류 소스의 걸음 순서 (한 걸음 안 pair → bond · 파단 걸음에는 pair 가 아직 제외 · 다음 걸음 `pre_force` 뒤 켜짐 · `neigh_modify every 1` 이면 `pre_exchange` 도 다음 걸음) 와 맞는지.  발췌 밖 (Verlet 순서) 은 우리 [미확인] 이다.
- **Q4 (`RQ3BR-P201`)** frame average 를 고른 까닭 (파단에 감쇠가 안 들어감 L481–484 ↔ particle 은 들어감 L726–727 · pair zero 뒤 남는 감쇠 = 결합 감쇠뿐) · 압축 파단 기록 (100 걸음 기록의 r < r₀ · `compute bond/local` 의 b1 = 기준 길이 [우리 추정 · L1226 · L311]) · 한정 규칙 (σ_init 인장 파단만 값 나란히) · T1c (순수 압축 · A1334 파단 기대) 가 맞는지.  b1 의 뜻을 소스로 확인할 수 있으면 해 달라.
- **Q5 (`RQ3BR-P202`)** E/d 팔 k_s = 주 팔 Mindlin 값 고정 (② · 아핀 Voigt 8.79 / 11.71 / 14.64 GPa · −5.7 %) 이 '한 손잡이' 원칙에 맞는지 · 보 규약 (③ · −28.9 %) 을 팔에서 뺀 것 · E/d 팔 자기 dt (a/R 0.60 → 14.74 ps) 를 따로 점검하는 것.
- **Q6 (`RQ3BR-P203`)** 횡 σ_xx = σ_yy = 0 권고의 근거 (Song E = 외팔보 굽힘 FE 역맞춤 영률 · L_x · L_y 고정이면 M/E 1.004 (아핀 ν 0.045) · 1.200 · 1.649) · 1 % 확인 · `lateral_control_unmet` · 위아래 입자층 x, y 를 상자와 같이 움직이는 것.  098ffdefa525 에서 BPM 과 함께 쓸 횡 응력 제어 명령에 함정이 있는지 (운동 항 · 처방 입자층 · 결합 기준 벡터 · 비리얼).
- **Q7 (`RQ3BR-P204`)** 결합 규약에 smooth no 를 적은 것 (상류 기본 yes · r1 은 §3-5 에만) · T6 G_out = ∫F du (기대 0.999998923 W A_b · engpot 은 1.5 배) · 집합체 G_GB = engpot (smooth no) · 파단 순간 값을 직전 기록에서 읽는 한정.
- **Q8 (`RQ3BR-P301` · `P302` · `P303`)** r2 스크립트 1e-11 · `>=` (등호 칼날 예 Δ = 2^-10: `>=` 1024 · `>` 1025) · §5-5 T1–T4 의 정수 칼날 단서 · 그림 (a) 여섯 W = T1 ∪ T2 (벽개선 = W_f 0.43 · 표 S3 2γ 0.44 와 같은 양의 반올림) · T8 `run 0` 뒤 변위 (음성 표지 = 진폭 < 1e-6 u_c) · G-O 재축척 뒤 첫 run 에서 기준 길이 · dt 후보 T_b,min/400 (VV 어림 3.09e-4) · 첫 상자 12 µm (λ_ref 1.20 · 최종 9.60–10.43 µm · 입자 2,112 · 결합 6.3–10.6 × 10³).
- **Q9 (숫자 · 전칭)** r2 에 새로 쓴 숫자 · 전칭 ("인용 줄 38 개" · "105 줄" · "나머지 줄 = r1 과 글자 같음" · "r1 판 FAIL 56 → r2 판 0" · 위 Q 의 값) 가운데 소스 · 스크립트 출력과 안 맞는 것.

## 2. 재현 (리포만 · 서버 없음 · CPU 1 초 안)

```
git diff 37bf0dc11 <리뷰핀> -- docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md
python3 -I -B docs/reviews/w_ad_req03_trackB_r2_evidence_20261207/check_req03b_r2.py
git show 37bf0dc11:docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md > <리포 밖>/r1_draft.md
python3 -I -B docs/reviews/w_ad_req03_trackB_r2_evidence_20261207/check_req03b_r2.py --draft <리포 밖>/r1_draft.md
python3 -I -B docs/reviews/agy_req03_trackB_r1_recheck_evidence_20261207/verify_req03_trackB_r1.py
```

- 우리 확인 스크립트 = 표준 라이브러리만 · 쓰기 · 하위 프로세스 · 네트워크 없음 (읽기 = 초안 · 네 LAMMPS 발췌 · 우리 재현 출력 · B3 요약) · 우리 컨테이너: r2 판 rc 0 · [OK] 85 · [FAIL] 0 / r1 판 rc 1 · [OK] 29 · [FAIL] 56 (문서 53 · 규약 3 · 모형 0) · 두 판 모두 두 번 돌려 출력 같음.
- 네 검증 스크립트를 r2 위에서 돌리면 rc 0 이고 저장 출력과의 차는 초안 digest 한 줄뿐이다 — 그 스크립트의 초안 검사는 r1 문구 (r2 의 '옛 (r1)' 줄에 남음) 만 보므로 r1 ↔ r2 를 가르지 못한다.  고친 내용은 우리 스크립트 §1–§10 과 diff 로 본다.

## 3. 규칙

- 근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
- LAMMPS · DEM · DFT 를 돌리지 않는다 (산술 · 작은 해석 모형 · 상류 소스 읽기 · 앞 회차 발췌 재판독까지).  상류 저장소는 앞 회차처럼 읽기 전용.  Rint σ (`verdict_results.json`) 를 열지 않는다 · 서버 접속 · 잡 없음 · 작업 가지 · 동결 가지 · 봉인 가지 · 정본 litdb 가지 쓰기 없음 · 리포 push 없음 (로컬 가지 `agy/review-req03b-r2-1207` 만).
- 회신 = `AGY_REQ03B-R2-1207_review.zip` · 그 안 `REVIEW.md` 첫 줄 = `[AGY 독립 리뷰] REQ03B-R2-1207 — <판정>` · 둘째 줄 = `요청: docs/reviews/agy_req03_trackB_r2_recheck_request_20261207.md` · 판정문 = docs/reviews/ 폴더의 agy_review_req03_trackB_r2_recheck_20261207.md (회신 뒤 생김) · 증거 = docs/reviews/ 폴더의 agy_req03_trackB_r2_recheck_evidence_20261207/ (회신 뒤 생김) · 패치 (git format-patch) · patch-id · SHA256SUMS.
- 판정 낱말 = GO (좁은 재확인 범위) · 조건부 GO · HOLD — 범위 밖 (구현 · 실행 · 결과 · 원고 숫자) 승인 아님.  봉인 · 실행 GO 는 1저자다.
