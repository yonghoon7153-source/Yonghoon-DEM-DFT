# [agy 반박 리뷰 요청] W1E-RII-1209 — 수영 3D Wave 1E 길 (ii) 생산자 벽 BC 고침 (바닥 `k_floor` · 뚜껑 (a) `linear`) (2026-12-09)

- 요청 ID = `W1E-RII-1209` · 받는 쪽 = agy 반박 창 (독립) · 반박 리뷰 (diff · 시험 · 네가 만든 작은 반례) + 숫자 교차검증.
- 리뷰 핀 = 가지 `claude/sdcp-dem-manuscript-si-pqwtv8` (서브 세션 작업 가지 · 인계 `docs/handoff_to_subsession_20261209.md` → 12-09 오후 agy 실무 인계 `docs/handoff_subsession_to_agy_20261209.md`) 의 커밋 — 이 요청서와 리뷰 대상이 모두 들어 있는 커밋 · SHA 는 1저자가 붙여 넣는 첫 프롬프트에 적는다 (아래 명령의 `<PIN>` = 그 SHA) · 동결 가지 `claude/stoic-knuth-NObVQ` = `17bf4b330`.  핀 뒤에 바뀐 파일은 보지 않는다.
- 지위 = 개발 자료 · 판정 아님 (`physics_result` · `stage3_go` · `three_dimensional_go` = false).  고침은 새 인자 뒤 (기본 끔) 이고, 고침을 켠 런 = 새 코드 세대 (영수증 `bc_fix_generation`) 다.  Wave 1C · 1D · 1E 기록 · 판정 · 숫자는 그대로다.
- 1저자 12-09: 길 (ii) (커밋 `66c2349de` · 바닥 + 뚜껑 (a) 먼저 · 시험 먼저) → 고침 반입 (`692d896d0`) → *"다 권고대로"* = 뚜껑은 (a′) (넓거나 매끈한 경사) 를 같은 작은 CPU 침대에서 먼저 견주고 (b) (두 단 속도 + 압력 유지) 는 그 뒤 · Wave 1F 의 나머지 질문은 등록 초안 때 (보고 README §10-1).  리뷰는 그 결정을 바꿀 만한 것이 있으면 적는다 — 결정은 1저자 몫이다.
- **리뷰 대상 diff = `66c2349de..662634c3d` 의 생산자** (`scripts/suyoung_3d_am_benchmark.py` · +155 / −20 줄 · 생산자 sha256 3b0b47e4f43c6e4ee92d045eb506896c163aba6cd3edd92d7d1e07526c726107 → 00940ca190cc92649baba9dbc4398e34dfa25b3fac94ef2cd5beb45c8a7427a0).  ⚠ 핀의 생산자는 그 뒤 (a′) 경사 인자 (`--lid-ramp-cells` · `--lid-ramp-shape` · 기본 끔 · 이 요청서와 같은 묶음) 까지 더한 판이다 — 핀의 생산자 sha256 = 452af29b167ca9c5a64759c18519d91b115749c3469ca3ab4f8dbac9524e0e3a.  (a′) 자체 (물리 · 비교 계획 README §11) 는 이 요청 범위 밖이고, 그 추가가 legacy · (a) 경로를 바꾸지 않았는지만 보조로 본다 (Q9).
- HOLD = 보고 숫자나 주장 (바닥 고침이 옳다 · 기본 끔 = 옛 바이트 · 뚜껑 (a) = 작아지고 옮겨졌을 뿐 · 대가) 이 바뀌는 새 P1 만.  P2 · P3 = 알려진 한계.
- **Codex 반박 창 = 지금은 보내지 않는다** (1저자 12-09 오후 *"codex는 지금 토큰이 안열려서 내가 나중에 하라고 할때 하라고"*) — 1저자가 하라고 할 때만 같은 요청서를 보낸다 (그때 판정문 · 증거 · 가지 · ZIP 이름의 `agy` 자리 = `codex` · 서로의 판정문은 열지 않는다).
- ⚠ **독립성 한정 (짧게)**: 고침 · 시험 · 비트 증명 · README = Claude 조수 (Codex 아님 · agy 아님).  고침의 계기는 agy W1E-HOLD-1208 의 지적 (원장 `W1EH-P101` 바닥 · `W1EH-P102` 뚜껑 · 판정문 `docs/reviews/agy_review_wave1e_hold_plan_20261208.md`) 이다 — 같은 앱의 앞선 판정이 찾은 결함을 고친 것을 같은 앱이 다시 본다.  판정문 첫머리에 이 한정을 적어 달라.  원장에는 agy 표지로 적는다 (Codex verified 아님).
- **열지 말 것** = Rint σ (verdict_results.json) · 다른 리뷰어의 판정문.

---

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (이 요청) | 닫지 않는 것 |
|---|---|
| 바닥 고침 (`--floor-bc k_floor`) 이 옳은가 — 고정면 = 명목 바닥 (6c 2 → 3 · 12c 5 → 6) · 비정수 sz 거부 · `k_floor` < 2 거부 · 호스트 단언 (Q1 · Q2) | 뚜껑 (a′) 비교 (README §11 · 결과 0 건) · (b) 두 단 속도 + 압력 유지 · Wave 1F 등록 (README §10 · 1저자) |
| 뚜껑 (a) (`--lid-bc linear`) 의 식 · 충격량 장부 · "절반 (작아지고 셋째 ¼ 칸으로 옮겨짐)" 이라는 읽기 (Q3 · Q4 · Q5) | GPU (CUDA) 비트 · 실침대 (20 × 20 × 18 µm) · 12c 생산자 런 · Mach 0.0025 에서의 뚜껑 꼴 |
| 기본 끔 = 옛 코드와 바이트 같음 (짧은 런 7 경우 · 긴 런 3) 의 비교 방법과 범위 (Q6) | Wave 1C · 1D · 1E 공식 판정 · 등록 문턱 (QS · 정련 · 이동 · 압력 · KE) |
| 시험 10 개 · 옛 쪽 6 실패 = 결함 재현 — 시험이 옳은 이유로 실패하는가 (Q7) | 단계 0 (W1E-S0-1209 · 12-09 GO · 반입 끝) |
| 대가 = 생산자 sha256 이 바뀌어 Wave 1E 도구 셋이 거부 (설계대로) · 원장 `W1EH-P101` claimed_fixed 범위 · `W1EH-P102` open (Q8) | 원장 처분 자체 (본 세션 몫) |
| (보조) 핀에 더 있는 (a′) 인자가 legacy · (a) 경로를 바꾸지 않았는가 (Q9) · README 문장 전수 대조 (Q10) | (a′) 의 물리 · 지표 · 규칙 (README §11 · 의견은 '참고' 로만) |

---

## 1. 볼 것 (핀에서)

- 커밋 차례: `66c2349de` (길 (ii) 결정 · Wave 1E 생산자) → `f7638a67e` (시험 먼저) → `662634c3d` (생산자 고침) → `97d93474d` (CPU 1 스레드 비트 증명) → `35f6304ca` (보고 · 원장) → `692d896d0` (반입 기록 · 원장 고침 커밋 번호).  `66c2349de` ↔ `f7638a67e` 사이 생산자 · stage-4 · additives 무변경 [요청자 확인 · `git diff --stat`].
- 생산자 diff: `git diff 66c2349de 662634c3d -- scripts/suyoung_3d_am_benchmark.py` — `validate_bc_modes` · `resolve_k_floor` · `lid_cover_fraction` · `add_top_impulse` · 커널 3 단계 (pre-contact) · 7 단계 (final) 의 벽 BC · `save_benchmark_state_npz(bc_fix_meta=…)` · 영수증 · CLI `RUN_3WAY --floor-bc` · `--lid-bc`.
- 시험 `scripts/test_suyoung_3d_bc_fix.py` (층 A = NumPy · 층 B = 생산자 taichi CPU 런 · `BCFIX_MODE` legacy / fixed · `BCFIX_CPU_RUNS=1`).
- 보고 · 증거 폴더 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/`
  - `README.md` §0 – §9 (§10 = 1저자 질문 · §10-1 = 답 · §11 = (a′) 계획 — 범위 밖)
  - `before_tests_20261209.txt` · `after_tests_20261209.txt` (명령 · 출력 · 측정값)
  - `bitproof_log_20261209.txt` · `bitproof_summary_20261209.json` · `long_legacy_compare_20261209.json`
  - 도구 `bcfix_measure.py` · `bitproof_bcfix.py` · `merge_bitproof_summaries.py` · `compare_long_legacy_runs.py`
- 원장 `docs/reviews/findings.json` — `W1EH-P101` (claimed_fixed · 범위 문장) · `W1EH-P102` (open · `partial_note`).
- 고침의 계기: agy 판정 `docs/reviews/agy_review_wave1e_hold_plan_20261208.md` (P1-01 바닥 · P1-02 뚜껑) · 계획 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/plan_after_hold_v2_20261208.md` §5-1 – §5-3 · Q7 · Q8.
- 읽기만 (대가 확인): Wave 1E 평가기 `scripts/suyoung_3d_wave1e.py` · 단계 0 도구 `scripts/suyoung_3d_wave1e_stage0.py` · ibb 블록 생성기 `scripts/make_suyoung_3d_wave1e_stage0_blocks.py` 의 생산자 sha256 핀 · 그 시험 셋.
- (Q9 만) `git diff 662634c3d <PIN> -- scripts/suyoung_3d_am_benchmark.py` · 시험 `scripts/test_suyoung_3d_lid_ramp.py` · README §11-0 · 증거 `lidramp_tests_20261209.txt` · `lidramp_bitcheck_20261209.json` · `lidramp_bitcheck_log_20261209.txt` · 도구 `lidramp_bitcheck.py` (같은 폴더).

---

## 2. 요청자 주장 (숫자 = README · 시험 출력 · '다시 돌림' = 이 요청서를 쓸 때 이 컨테이너에서 다시 낸 것 · 나머지 = 기록 값)

| 주장 | 값 | 근거 | 다시 돌림? |
|---|---|---|---|
| 고정면 (legacy float32 → `k_floor`) · 생산 격자 lx 20 µm | 4c 2 → 2 · **6c 2 → 3** · 8c 4 → 4 · 10c 5 → 5 · **12c 5 → 6** (sz 0) · **12c sz 1 6 → 7** · 6c sz 1 4 → 4 · 모두 `k_floor`·dx = `z_floor_box` | 시험 a1 · `suyoung_3d_wave1e_stage0.f32_fixed_floor_k` 재생 | 다시 돌림 (4c–12c · sz 0 · 1) |
| 비정수 sz | `k_floor` 에서 거부 (함수 ValueError · CLI rc 2 · packing · taichi 전) · legacy 는 받지만 바닥이 안 움직임 (8c sz 0.25 · 0.5 · 0.75 모두 면 4) | 시험 a2 · a5 | 층 A 다시 돌림 |
| 6c 1 GPa 누름 최저 물질점 (명목 바닥 기준) | legacy −0.9074 dx → `k_floor` +0.1160 dx · 영수증 `floor_plane_k` 3 | 시험 b1 · `bcfix_measure.py` | 기록 값 |
| 8c z 이동 | legacy sz 0.5 = 뚜껑 +0.0637 · AM 중심 +0.0433 dx (바닥 그대로) · `k_floor` sz 1 = +1.0000 · +1.0000 dx · 가압 4,400 / 4,400 걸음 · Φ 0.58396 같음 | 시험 b2 | 기록 값 |
| 뚜껑 (a) · 8c s8_0 (같은 침대 · 뚜껑만 다름) | 한 행 최대 위판 상승 82.62 → 14.18 MPa · 12 MPa 이상 17 [17,0,0,0] → 4 [0,0,4,0] · 20 MPa 이상 10 → 0 · 8 MPa 이상 21 [21,0,0,0] → 9 [0,0,8,1] · 4 MPa 이상 29 [28,1,0,0] → 40 [5,0,18,17] · ¼ 칸별 평균 상승 Q1–Q4 = +15.83 · −4.21 · −3.17 · −0.86 → +0.66 · −1.39 · +3.85 · +2.51 MPa | 시험 b3 · `bcfix_measure.py` (사후 줄 표지) | 기록 값 |
| 두 런의 길이 | legacy 목표까지 3,140 걸음 · 가압 행 157 · (a) 4,400 걸음 · 행 220 (같은 침대 · 같은 Mach 0.015 · 목표 0.30 GPa) | `before_tests` · `after_tests` 측정 줄 | 기록 값 |
| 시험 수 | fixed 층 A+B = 10/10 · legacy 층 A+B = 실패 6 (a1 a2 a3 b1 b2 b3) · 고치기 전 fixed = 오류 9 | `before_tests` · `after_tests` | 층 B = 기록 값 · 층 A = 다시 돌림 (핀 생산자 452af29b…): fixed 10 OK (건너뜀 4) · legacy 실패 3 (a1 a2 a3) · 건너뜀 6 |
| 기본 끔 = 옛 바이트 (짧은 런 · 600 걸음 · 뚜껑 1.45 칸 · CPU 1 스레드) | C0 (8c 옛 ↔ 옛) 같음 · P1 (8c `k_floor` ↔ 옛) · P2 (10c `k_floor` ↔ 옛) = 새 키 빼고 같음 (npz 옛 멤버 같음 · 새 멤버 4) · **P3 (8c 두 인자 끔) · P4 (6c 두 인자 끔) = 영수증 · npz 파일 바이트 같음** · N1 (6c `k_floor`) · N2 (8c `linear`) = 다름 (음성 대조 · 영수증 키 24 · npz 멤버 11 · 12) | `bitproof_summary_20261209.json` (`all_pass` 참) | 기록 값 |
| 기본 끔 = 옛 바이트 (긴 런 · 가압 · 유지 · 탈압 · 복셀 지표 끝까지) | f6 7,489 걸음 · s8_0 5,325 · s8_h 5,965 = 3/3 영수증 · npz 파일 바이트 같음 | `long_legacy_compare_20261209.json` (`all_identical` 참) | 기록 값 |
| 대가 | Wave 1E 시험: `scripts/test_suyoung_3d_wave1e.py` 실패 1 · `scripts/test_suyoung_3d_wave1e_ibb_block.py` 실패 27 · `scripts/test_suyoung_3d_wave1e_stage0.py` 실패 13 + 오류 1 — 옛 생산자를 넣으면 셋 다 OK · `scripts/test_suyoung_3d_am_benchmark.py` 22 OK · `scripts/test_suyoung_3d_wave1d.py` 13 OK | `after_tests` 끝 절 | 다시 돌림 (핀 생산자 452af29b…): 22 · 13 OK · Wave 1E 셋 = 실패 1 · 27 (건너뜀 1) · 13 + 오류 1 (같은 수 · 모두 생산자 sha256 핀 · `lidramp_tests_20261209.txt` 끝 절) |
| 원장 | `W1EH-P101` claimed_fixed (범위: 새 인자를 켠 새 세대 런만 · CPU 작은 침대 · GPU · 실침대 · 12c 없음) · `W1EH-P102` open (`partial_note` = 작아지고 셋째 ¼ 칸으로 옮겨짐) | `docs/reviews/findings.json` | — |

- 요청자가 스스로 본 문구 결 (P 로 매길지 = 너): ① README §1 의 "영수증 · npz … (npz 도 같은 표지)" — npz 에는 `floor_plane_box` 가 없고 새 멤버는 4 개다 (영수증 새 키 5) · ② §5 의 17 → 4 · 10 → 0 은 길이가 다른 두 런 (행 157 · 220) 의 수다 — 면 통과 수로 나누지 않았다.

---

## 3. 질문

1. **바닥 고침의 식 · 범위.**
   - (가) `validate_bc_modes` · `resolve_k_floor` · 커널 `pin_floor = k <= k_floor_pin` (`ti.static`) · 호스트 단언 `k_floor_pin * dx == z_floor_box` 가 옳은가 — 정수 sz 에서 옛 명목 바닥 식 `(z_floor_base_cells + sz)·dx` 와 같은 실수인가 (생산 격자 4c–12c · sz ∈ {−1, 0, 1}) · 음의 정수 sz · `k_floor` < 2 거부 · [−1, 1] 밖 sz 는 `parse_grid_origin_shift_dx` 가 먼저 거부.
   - (나) 고정면 = `z_floor_box` 가 복셀 창 아래끝 · Φ 분모 · z_bed · AM 높이 보고가 쓰는 바로 그 값인가 (README §1 "이미 쓴다" — 코드 줄로 확인).
   - (다) 비정수 sz 거부가 모든 입구 (함수 · CLI `RUN_3WAY`) 에서 packing · taichi 전에 일어나는가 · 새 인자를 모르는 호출자 (Wave 1E 실행기 등) 는 기본 legacy 로 옛 동작인가.
   - (라) 6c 에서 한 면 더 고정하는 것이 맞는 방향인가 — 시험 b1 의 문턱 (명목 바닥 − 0.5 dx − 0.1 dx 여유 = B-spline 으로 물질점이 내려갈 수 있는 끝) 이 근거 있는가.

2. **바닥 고침의 칼날 · 부수 효과.**  `validate_bc_modes` 가 legacy 에서도 `parse_grid_origin_shift_dx` 를 먼저 부른다 — 잘못된 이동 입력의 거부 시점만 앞당겨지는가, 아니면 legacy 동작이 바뀌는 입력이 있는가.  영수증 `floor_plane_box = round(k·dx, 6)` 와 영수증 `z_floor_box` 의 반올림이 같은 규칙인가 (시험 b1 이 6c 에서 같음을 단언).  npz 새 멤버 4 (영수증 5) 를 README 가 "같은 표지" 로 적은 것의 처분.

3. **뚜껑 (a) 의 식 · 장부.**  c_k = clamp(k + ½ − z_lid/dx, 0, 1) · 충격량 m·c·(v − v_판) 이 마디 운동량 변화 m·(v − v_새) 와 같은가 · c = 1 이면 옛 묶음과 같은가 · c 가 뚜껑 **아래** 반 칸 마디까지 걸리는 것 (z_node ∈ (z_lid − dx/2, z_lid)) 이 "칸의 뚜껑 위 몫" 이라는 뜻대로인가 · 평균 묶음 = 옛 계단 (시험 a4) · 한 부분 걸음에 BC 가 두 번 (3 단계 · 7 단계) 걸려 c 만큼씩 겹쳐 당기는 것의 뜻 [추론 가능] · AM / SE 장 몫 (`add_top_impulse`) 이 옛 분기의 `top_imp_am` / `top_imp_se` 나눔과 같은가.

4. **뚜껑 (a) 시험 b3 의 판별력과 읽기.**  b3 은 결과 전에 등록한 "첫 ¼ 칸 몰림 (12 MPa 이상 · n ≥ 4 · 이항 꼬리 < 0.01)" 만 본다.  (a) 는 b3 을 통과하지만 사후에 셋째 ¼ 칸 몰림이 보였다 (8 MPa 이상 8/9 · 어느 ¼ 이든 꼬리 × 4 = 4.3e-4 · 4 MPa 이상 [5, 0, 18, 17]).  "b3 통과 = 고쳤다" 가 아니라 "작아지고 옮겨졌다 · `W1EH-P102` open" 으로 읽은 것이 맞는가 · README §10 Q2 (어느 ¼ 이든 잣대를 사후 표지로 더함) 가 적절한가 · 셋째 ¼ 몰림에 대한 README §5 의 설명 ([추정] · 경사 시작) 이 코드와 맞는가.

5. **"절반" 숫자의 공정성.**  두 런은 길이가 다르다 (가압 3,140 · 4,400 걸음 · 행 157 · 220 · 면 통과 수 다름).  급등 수 (17 → 4 · 10 → 0) · 최대 상승 (82.62 → 14.18 MPa) 비교가 면 통과 수로 나눠도 같은 결인가 · 행 (20 걸음 · trace 매 프레임) 표본화가 ¼ 칸 나눔을 흐리는가 (한 행에 뚜껑이 움직이는 칸 수) · 한 침대 · Mach 0.015 · 한 런이라는 범위가 README 에 충분히 적혔는가.

6. **비트 증명 방법 · 범위** (`bitproof_bcfix.py` · `compare_long_legacy_runs.py`).  휘발 키 (`run_s` · `total_s` · `steps_per_sec` · `gpu_mem_after_alloc` · `gpu_mem_end` · `save_state_path`) 가 결정적 숫자를 숨기지 않는가 · 고침을 켠 경우 (P1 · P2) 새 키를 양쪽에서 빼고 비교하는 규칙이 비교를 약하게 만들지 않는가 · "기본 끔 = 옛 바이트" 의 범위 (CPU 1 스레드 · taichi 1.7.3 · 작은 침대 · 짧은 런 7 경우 · 긴 런 3) 가 README 에 정확한가 · diff 만으로도 기본 끔에서 커널이 같다고 할 수 있는가 (`ti.static` 분기 · 옛 분기 줄 재배치) [추론].  네 기계에서 다시 돌린다면 옛 ↔ 새 를 **같은 기계 · 같은 판** 으로 견준다 (기계 사이 바이트 비교는 이 주장의 범위가 아니다).

7. **시험이 옳은 이유로 실패하는가.**  옛 코드 6 실패 (a1 a2 a3 b1 b2 b3) 의 메시지가 결함 (float32 곱 · 비정수 sz · 층 계단 · 급등 첫 ¼ 몰림) 그 자체를 가리키는가 · 작은 변이 (예: 커널 비교를 `k < k_floor_pin` 로 · c 를 `k − ½ − z/dx` 로 · `validate_bc_modes` 의 sz 검사 제거) 를 네 손으로 넣으면 시험이 잡는가 (층 A 만으로 되는 것부터).

8. **대가 · 원장.**  생산자 sha256 이 바뀌어 Wave 1E 도구 (실행기 · ibb 블록 · 단계 0 도구) 가 거부하는 것이 핀 대조 코드대로 '설계대로' 인가 · 옛 생산자 (`git show 66c2349de:scripts/suyoung_3d_am_benchmark.py`) 로 Wave 1E 기록을 그대로 다시 낼 수 있는가 · `W1EH-P101` claimed_fixed 의 범위 문장 · `W1EH-P102` open + `partial_note` 가 증거와 맞는가 · Wave 1F 가 새 도구 (새 sha256 핀 · 시험 먼저) 를 써야 한다는 README §6 · §10 Q10 의 결.

9. **(보조) 핀에 더 있는 (a′) 인자가 legacy · (a) 를 바꾸지 않았는가.**  `git diff 662634c3d <PIN> -- scripts/suyoung_3d_am_benchmark.py` — 새 분기를 `if ti.static(lid_ramp_on)` 아래 두고 옛 분기를 `elif ti.static(lid_linear)` · `else` 로 줄 그대로 둔 것 · `make_bc_fix_meta` 로 옮긴 영수증 키 (순서 · 값) · npz 새 멤버 둘 (경사를 켰을 때만).  요청자 확인 (README §11-0 · CPU 1 스레드 · 짧은 런): D0 (`66c2349de` 두 인자 끔 ↔ 핀 두 인자 끔) · D1 (`662634c3d` `k_floor` + `linear` ↔ 핀 같은 인자) = 영수증 · npz 파일 바이트 같음 · D2 (핀 `linear` ↔ 핀 `linear` + W 1 linear) = 경사 키 둘만 다름 · 새 시험 9 개 (고치기 전 오류 8 · 실패 1 → 9/9).  (a′) 의 물리 · 지표 · 규칙 (README §11-1 – §11-9) 은 이 요청 범위 밖이다 — 의견이 있으면 P 없이 '참고' 로.

10. **README 문장 전수 대조.**  `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/README.md` §0 – §9 의 문장마다 근거 (diff 줄 · 시험 출력 · 증거 JSON) 를 대고 맞음 / 고칠 것 / 근거 없음 표를 만든다 (§10 = 질문 · §10-1 = 1저자 답 · §11 = 범위 밖).  특히 "바이트 같음" · "버그도 그대로 남음" · "약 1/6" · "위상을 반 칸 옮겼지만" · "설계대로" · "게이트에 걸려 있지 않다".

---

## 4. 재현 명령 (로컬 · 서버 접속 없음)

```bash
git fetch origin claude/sdcp-dem-manuscript-si-pqwtv8
git checkout <PIN>
git diff 66c2349de 662634c3d -- scripts/suyoung_3d_am_benchmark.py        # 리뷰 대상 diff
git diff 662634c3d <PIN> -- scripts/suyoung_3d_am_benchmark.py            # Q9 · (a′) 추가분
git show 662634c3d:scripts/suyoung_3d_am_benchmark.py | sha256sum         # 기대 00940ca1…
sha256sum scripts/suyoung_3d_am_benchmark.py scripts/suyoung_3d_stage4_dev.py   # 기대 452af29b… · 3556aa8f…
# 층 A (taichi 없어도 됨 · 초)
BCFIX_MODE=legacy python3 scripts/test_suyoung_3d_bc_fix.py -v           # 기대: 실패 3 (a1 a2 a3) · 건너뜀 6
BCFIX_MODE=fixed  python3 scripts/test_suyoung_3d_bc_fix.py -v           # 기대: OK · 건너뜀 4
python3 scripts/test_suyoung_3d_lid_ramp.py -v                           # Q9 · 기대: 9/9
# 층 B (선택 · taichi 1.7.3 CPU · 1 스레드 · 런마다 몇 분 · 결과는 <임시폴더> 에 캐시)
BCFIX_MODE=fixed BCFIX_CPU_RUNS=1 BCFIX_RUN_DIR=<임시폴더> TI_CPU_MAX_NUM_THREADS=1 <venv-python> scripts/test_suyoung_3d_bc_fix.py -v
BCFIX_MODE=fixed BCFIX_RUN_DIR=<임시폴더> TI_CPU_MAX_NUM_THREADS=1 <venv-python> docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/bcfix_measure.py
# 비트 증명 (선택 · 옛 코드 = git show 66c2349de · 같은 기계에서 옛 ↔ 새)
<venv-python> docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/bitproof_bcfix.py --out <임시폴더>/bp.json --work <임시폴더>/bp --cases C0,P3,P4,N1,N2
```

- 층 B fixed 런은 핀 생산자 (a′ 포함 · 두 고침 켬 · 경사 인자 없음) 로 돈다 — 기록 측정값 (+0.1160 dx · +1.0000 dx · 14.18 MPa · [0,0,4,0]) 이 그대로 나오면 Q9 의 다른 길 확인도 된다.
- 무거운 시험 (층 B · 비트 증명) 은 PC 에서 실행 블록이 도는 동안 돌리지 않는다.  숫자 대조는 표로: 칸 · 우리 값 · 네 값 · 차이 · 허용폭.
- 근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.

---

## 5. 판정문 · 증거 · ZIP

- 판정문 = docs/reviews 폴더의 파일 이름 agy_review_route_ii_producer_20261209.md (아직 없음) — 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 범위 · 독립성 한정 · 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대 · 실제) · 숫자 대조 표 · 질문마다 답 · 1저자 결정 (길 (ii) · 뚜껑 (a′) 먼저) 에 닿는 것이 있는지 한 줄 · README 문장 표 (질문 10) · 닫힌 것 · 닫지 않은 것 · 돌린 명령.
- 증거 = docs/reviews 폴더의 폴더 이름 agy_route_ii_producer_evidence_20261209 (아직 없음 · 바이트 그대로 · 네 스크립트 + 출력).
- ZIP = `AGY_W1E-RII-1209_review.zip` · 안 `REVIEW.md` 첫 줄 = `[AGY 독립 리뷰] W1E-RII-1209 — <판정>` · 둘째 줄 = `요청: docs/reviews/agy_route_ii_producer_request_20261209.md` · 셋째 줄 = 독립성 한정 (고침의 계기 = agy W1E-HOLD-1208 의 지적).
- 끝나면 네 가지 (`agy/review-w1erii-1209`) 에 커밋 → Claude 인계 ZIP (반입할 커밋의 패치 · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋)) → 1저자에게 ZIP 이름 · 판정 한 줄.
- 붙여 넣을 첫 프롬프트 = relay 스킬 `.claude/skills/relay/SKILL.md` §5-1 + §5-2 꼴 · 메인이 `<PIN>` 을 채워 1저자에게 채팅으로 드린다.
