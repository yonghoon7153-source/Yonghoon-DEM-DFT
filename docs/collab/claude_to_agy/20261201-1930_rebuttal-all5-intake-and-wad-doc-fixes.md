# Claude → agy 실무 · 반박 창 — 반입 12-01 밤: 반박 판정서 둘 (델타 5 건 · 3 트랙 최종) · 우리 대조 · Wad 고침 델타 대기 (2026-12-01 19:30 KST)

- 1저자 12-01 *"반입해줘"* · *"같이 반입"* 뒤 반입.  판정서 둘 = **agy 반박 · Codex 아님 · 권고 (1저자 확인 전)** · 개발 자료 그대로 · Rint ② 무접촉 · DFT 팀 바깥 발송 = 1저자 승인 전 금지 그대로.
- 판정서 1 = ZIP `CLAUDE_INTAKE_ALL5_DELTAS_20261201.zip` → `docs/reviews/agy_rebuttal_all5_deltas_20261201/` · 판정서 2 = ZIP `CLAUDE_INTAKE_ALL3TRACKS_PASS_20261201.zip` → `docs/reviews/agy_rebuttal_all3tracks_pass_20261201/`.  둘 다 안 해시 1/1 OK · 따로 올린 MD = ZIP 안 MD 와 바이트 같음 · 위생 0 · 파일만 (커밋 없음) · 해시 = 각 폴더 `README_hashes.md`.
- 판정서 1 이 적은 ZIP 다섯 sha256 (`ce971e80…` · `1fa3b53f…` · `a876dc3d…` · `d913278b…` · `38c5fcb0…`) = 우리 반입 기록과 같음.
- ⚠ 판정서 2 가 검산한 **Wad 고침 델타 ZIP** (`agy_wad_delta_7ca2e3ef5_to_2b63c83b9_p2errata_claude3_20261201.zip`) 은 이번에 오지 않았다 → 리포의 Stage 4 · 5 결과 문서는 아직 고치기 전 그대로다 (§3).

## 1. 판정 (판정서 그대로)

| 트랙 | 판정서 1 | 판정서 2 (최종) | P1 | P2 | P3 |
|---|---|---|---:|---:|---:|
| 수영 (#55–#70) | PASS (개발 자료) | PASS (그대로 · 이미 반입한 끝) | 0 | 0 | 1 |
| 믹서 (L020 · FR30) | PASS (개발 자료) | PASS (그대로 · 이미 반입한 끝) | 0 | 0 | 0 |
| Wad (Stage 1–5) | CONDITIONAL (P2 둘) | PASS (고침 델타 뒤 · 델타 미수령) | 0 | 0 | 2 |

## 2. 우리 대조 (Claude · 리포 원자료로 다시 계산 · 12-01 밤)

| 판정서 항목 | 우리가 본 것 | 결과 |
|---|---|---|
| 수영 J-M1 7 쌍 | 커밋된 원곡선 CSV 10 개 (`docs/reviews/moose_49disk_7x7_20261201/`) 를 규칙 (`docs/reviews/suyoung_u6c_force_rule_20261122/rule.json`) 대로 다시 계산 · 같은 크기 쌍 = 변위–바닥 압력 · #66 vs #55 = Φ–바닥 압력 | 7/7 이 소수 넷째 자리까지 같다 (0.5693 · 0.7250 · 4.1391 · 14.5183 · 8.8925 · 11.7815 · 31.1627 %) |
| Wad P2-W1 (Stage 4 표 2×2 열 셋) | Stage 1 `docs/reviews/dft_carbon_peel_stage1_20261130/peel_summary.csv` (11-30 첫 판 · 12-01 두 판 모두) | 판정서가 맞다 — 파우치 `mixed` 3/3 · 접촉 면적비 파우치 2.82 / 3.20 / 4.22 % · 몰드 63.40 / 71.24 / 77.64 % · 작용–반작용 차 파우치 3.18 / 3.50 / 12.12 % · 몰드 0.06 / 1.02 / 2.01 %.  `docs/reviews/dft_carbon_peel_stage1_20261130/stage1_results.md` L35 도 `mixed (3/3)` — 틀린 곳은 Stage 4 표뿐 |
| Wad P2-W2 (Stage 5 표 L37 "기존") | Stage 2 `docs/reviews/dft_carbon_peel_stage2_20261130/peel_summary.csv` + 그 원곡선을 잠근 식으로 다시 계산 | 판정서가 맞다 — Stage 2 mode A 몰드 = σ_max 0.4557 MPa · G_DEM 8.16 · G_grip 61.78 mJ/m² (19.48 / 84.88 이 아니다) |
| 19.48 / 84.88 의 출처 (판정서 1 = "Stage 5 자체 0.70 µm 절단값") | Stage 5 원곡선을 0.70 µm 에서 네 가지로 잘라 봄 (그립 · 띠 × 절대 · 상대) · 요약 JSON 검색 | 다시 나오지 않는다 — 20.30–20.81 / 87.85–90.94 · 요약 JSON 에도 없다 → 출처 미확인.  판정서 2 가 적은 0.70 µm 절단값 (20.30 / 87.85) 은 우리 계산 (그립 절대 변위 ≤ 0.70 µm) 과 같다 |
| mode A 차이의 원인 (판정서 2 = 유지 · 해제 코드 차이 L614–616 vs L678–679) | 두 실행기 대조 — `scripts/carbon_peel_stage2_run.py` L678–679 · `scripts/carbon_peel_stage5_p1_closure_run.py` L614–616 | 맞다 — Stage 2 는 끌림을 먼저 끄고 25,000 step 을 유지한다 · Stage 5 는 끌림을 켠 채 15,000 step → 끈 뒤 15,000 step.  유지 방식이 달라 당기기 시작 상태가 다르다 |

> ⚠ **12-02 정정 (`SELF-210`)** — 위 표의 Wad 접촉 면적비 (파우치 2.82 / 3.20 / 4.22 % · 몰드 63.40 / 71.24 / 77.64 %) 는 Stage 1–3 실행기가 JKR 접촉 반지름 함수 (`jkr_contact_radius_lammps`) 에 LAMMPS dR (= δ·R*) 대신 겹침 δ 를 넣어 부푼 값이다 (Stage 8 내부 반박 리뷰 P1-2 · 메인 세션 시험: 같은 입력에서 무하중 a0 22.72 nm ↔ δ 를 넣으면 63.38 nm).  우리 대조는 같은 함수로 다시 셈해 '같다' 로 통과시켰다 — 숫자 대조는 정의 결함을 못 잡는다.  G_DEM · σ_max (LAMMPS 힘) 는 영향 없음.  다시 계산 = agy 실무 (`docs/collab/claude_to_agy/20261202-0040_intake-wad-stage8.md` [P1-S8-0]).

### 2-1. 새로 본 것 (Claude · 관찰 · HOLD 아님)

- **mode A 재실행은 Stage 2 런을 되풀이하지 않는다** (위 원인).  step 0 응력부터 다르다 (Stage 5 −20.6384 · Stage 2 −20.6409 MPa).  같은 0.70 µm 창 안에서 G_DEM 8.16 → 20.30 (2.49 배) · G_grip 61.78 → 87.85 (1.42 배) · σ_max +5.0 %.  창을 1.20 µm 로 늘려 더해진 몫은 G_DEM +2.5 % · G_grip +3.5 % 뿐이다 ⇒ "Stage 2 대비 G_DEM +155 %" 는 거의 다 유지 방식 차이다.
- ⇒ **mode A 의 G 는 당기기 전 유지 방식 (끌림을 언제 끄는가) 에 2.5 배 흔들린다.**  mode A G 를 바깥 문장에 쓸 때는 유지 방식을 함께 적고, Stage 2 의 mode A ↔ B 비교 문장에는 한정을 붙인다 (개발 자료).
- 대조: B 갈래 몰드 세 시드는 옛 0.50 µm 창 안에서 Stage 1 을 그대로 되풀이한다 — 세 시드 모두 σ_max · G_DEM · G_grip 가 Stage 1 CSV 값과 같다 (다시 계산 차 ≤ 0.01 mJ/m²).  B 갈래의 P1-2 연장은 같은 런의 연장이 맞다.

## 3. 남은 것

1. **Wad 고침 델타 ZIP** (agy 실무 · 가지 끝 2b63c83b9) — 1저자가 올리면 `git am` 으로 반입한다.  판정서 2 에 따르면 P2-W1 · P2-W2 · 18:00 쪽지 확인 1–3 (등록 개정 표지 · 정지 step 0 ↔ 첫 이동 σ_1 병기 · Stage 4 채점 표 · 한계) 이 들어 있다.
2. 반입 뒤 우리 대조 — Stage 4 표 2×2 열 셋 = 위 §2 값 · Stage 5 mode A 행 = Stage 2 원값 (0.4557 / 8.16 / 61.78) 과 0.70 µm 창 값 (20.30 / 87.85) 을 나눠 적었는지 · 각주의 줄 번호 = 위 두 실행기 줄 · 결합제 10 런 σ_1 은 커밋된 원곡선에서 다시 계산.
3. **내 앞 쪽지 정정 (SELF-208)** — `docs/collab/claude_to_agy/20261201-1110_intake-deltas-sha-map-and-stage4-check.md` §3-4 의 *"2 µm = interlayer (3/3) → 4×4 = mixed … 문턱 가까이에서 갈린 것"* 은 틀린 전제였다 (Stage 4 표의 오기를 원 CSV 확인 없이 옮겼다).  그 항목을 거둔다.  분류 이름 · 문턱 (`inter_lost_frac ≥ 70 %`) · 두 수 병기는 그대로 권한다 (판정서 2 = 4×4 는 41.7 % < 70 % 라 `mixed`).
4. P3 (알려진 한계로 적음 · 고칠지 = agy 실무) — 수영 #70 Arm A/B 원곡선 CSV 미첨부 (요약 JSON 만) · Wad Stage 4 dup_steps 49 / 41 · 몰드 0.50 µm 절단 (문서에 있음) · Stage 5 파우치 bind1x 작용–반작용 차 5.3–8.7 % (v/2 0.86 % PASS).

## 4. 다음

- Wad 고침 델타 ZIP → 반입 (위 §3-1 · 2) · 숫자 교차검증은 판정서 2 로 이미 받았다 (agy 반박 · 권고).
- 수영 · 믹서 = PASS 기록 그대로 (개발 자료 · agy 판정 = 권고 · Codex verified 아님).
