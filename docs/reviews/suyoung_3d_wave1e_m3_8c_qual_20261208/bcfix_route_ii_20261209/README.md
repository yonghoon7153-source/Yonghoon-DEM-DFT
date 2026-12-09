# 수영 3D Wave 1E 길 (ii) — 생산자 벽 BC 고침 (시험 먼저 · CPU · 개발 자료 · 판정 아님)

- **작성일**: 2026-12-09 · **작성**: Claude 조수 (작업 트리 · Codex 아님 · agy 아님) · **지위**: 고침 · 시험 · CPU 비트 증명 보고 — 1저자 확인 전.  **Wave 1F 등록이 아니다** (등록에 남은 질문은 §10).
- **바탕**: 1저자 12-09 길 (ii) (`docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/plan_after_hold_v2_20261208.md` 머리 결정 줄 · §5-1 · §5-2 · §5-3 · Q7 · Q8) · agy 판정 `docs/reviews/agy_review_wave1e_hold_plan_20261208.md` (P1-01 바닥 · P1-02 뚜껑) · 반입 확인 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/agy_w1e_hold_intake_check_20261208.md` · 진단 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/hold_diagnosis_20261208.md` · 단계 0 결과 `docs/data/suyoung_3d_wave1e_stage0_20261209/README.md` · 원장 `W1EH-P101` · `W1EH-P102`.
- **표지**: `DEVELOPMENT_DATA_ONLY` · 숫자 = 개발 자료 · `physics_result` · `stage3_go` · `three_dimensional_go` = false.  Wave 1C · 1D · 1E 기록 · 판정 · 숫자는 그대로다 (다시 매기지 않는다).  문턱은 옮기지 않았다.  GPU 0 · 서버 0 · 이 컨테이너 CPU 만.
- **표지 규칙**: [관찰] = 시험 · 런 · 코드 실측 / [추정] = 가정이 든 읽기 / [미확인] = 모름.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| 바닥 고침 (정수 고정면 = 명목 바닥 · 비정수 sz 거부) · 뚜껑 고침 (a) 선형 가중 · 둘 다 새 인자 뒤 (기본 꺼짐) · 시험 먼저 (실패 재현 → 고친 쪽 통과) · CPU 1 스레드 비트 증명 | 뚜껑 (b) (두 단 속도 + 압력 유지) · Wave 1F 등록 · GPU 런 · 12c 생산자 런 · Wave 1C/1D/1E 다시 매기기 · 문턱 |

## 1. 무엇을 바꿨나 (`scripts/suyoung_3d_am_benchmark.py` 만 · `scripts/suyoung_3d_stage4_dev.py` 무변경)

| 자리 | 옛 꼴 (기본 · `legacy`) | 새 꼴 (새 인자로 켬) |
|---|---|---|
| 바닥 BC (커널 3 · 7 단계) | `ti.cast(k, ti.f32) * dx <= z_floor_box` (float32 곱 · 6c · 12c 는 한 면 아래 · 비정수 sz 는 명목 바닥만 옮김) | `--floor-bc k_floor`: 호스트가 `k_floor = z_floor_base_cells + sz` 를 정하고 커널은 정수 비교 `k <= k_floor`.  고정면 = `k_floor·dx` = `z_floor_box` (같은 실수 · 호스트에서 단언) → 복셀 창 아래끝 · Φ 분모 · z_bed · AM 높이 보고가 모두 실제 고정면 기준 |
| 비정수 sz | 받음 (바닥이 안 움직임) | `k_floor` 에서는 **거부** (함수 = ValueError · CLI = rc 2 · 포장 · taichi 전) · z 정렬은 범위 밖 · `k_floor < 2` 도 거부 |
| 뚜껑 BC (커널 3 · 7 단계) | `z_node >= z_lid` 인 층 전체를 판 속도에 묶음 (면을 지날 때 한 층씩 계단) | `--lid-bc linear`: 마디 k 의 칸 [(k−½)dx, (k+½)dx] 가운데 뚜껑 위 몫 `c = clamp(k + ½ − z_lid/dx, 0, 1)` 만큼만 판 속도를 건다 (`c = 1` = 옛 묶음) · 유지 규약 (높이 고정) 그대로 |
| 영수증 · npz | 그대로 (키 추가 없음) | 고침을 켰을 때만 `bc_fix_generation` = w1f_route_ii_bc_v1 · `floor_bc` · `lid_bc` · `floor_plane_k` · `floor_plane_box` (npz 도 같은 표지) |
| CLI | — | `RUN_3WAY --floor-bc {legacy,k_floor} --lid-bc {legacy,linear}` · 기본 legacy · 거부는 rc 2 |

- 생산자 sha256: **전** 3b0b47e4f43c6e4ee92d045eb506896c163aba6cd3edd92d7d1e07526c726107 (Wave 1E 핀) → **뒤** 00940ca190cc92649baba9dbc4398e34dfa25b3fac94ef2cd5beb45c8a7427a0.  stage-4 모듈 sha256 3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22 그대로.
- 바닥은 허용폭 대신 호스트 정수 `k_floor` 로 골랐다 — 커널 비교에 실수가 없어 float32 칼날이 원리적으로 없다 [관찰 · 코드].  정수 sz 에서는 옛 식 `(z_base + sz)·dx` 와 `k_floor·dx` 가 같은 실수라 호스트 값이 하나도 안 바뀐다 [관찰 · 시험 a1].

## 2. 시험 먼저 → 뒤 (`scripts/test_suyoung_3d_bc_fix.py`)

- 두 모드: `BCFIX_MODE=legacy` = 새 인자 없이 부름 (재현 모드) · `fixed` (기본) = `k_floor` + `linear` 를 함께 켬.  층 A = NumPy 만 (초) · 층 B = 생산자 진짜 CPU 런 (taichi + `BCFIX_CPU_RUNS=1` · 분 단위).
- 층 B 침대 = lx = ly = 2.5 µm · lz = 3 µm · AM 1.2 µm 넷 · seed 101 · lab20261014 · μ_AM–SE 0.25 · Mach 0.015.  이 lx 는 생산 격자의 float32 바닥을 그대로 지닌다 (6c nx 15 → k = 2 = nx 120 · 8c nx 20 → k = 4 = nx 160) [관찰 · 시험 a0].

| 시험 | 무엇 | 전 (66c2349de · legacy) | 뒤 (fixed) |
|---|---|---|---|
| a0 | 작은 침대 = 생산 격자의 float32 바닥 | 통과 | 통과 |
| a1 [가] | 고정면 = z_base + sz · 고정면 ·dx = z_floor_box (생산 격자 4c–12c · sz 0 · 1) | **실패** — 6c sz 0 면 2 (명목 3) · 12c sz 0 면 5 (6) · 12c sz 1 면 6 (7) | 통과 |
| a2 [나] | 비정수 z 이동 = 바닥이 따라가거나 거부 | **실패** — 8c sz 0.25 · 0.5 · 0.75 모두 면 4 그대로 | 통과 (거부) |
| a3 [다] | 묶인 층 합이 뚜껑 이동만큼만 바뀜 | **실패** — dx/64 이동에 한 층 (1.0) 계단 | 통과 |
| a4 · a5 | 새 함수 · 인자 · CLI (fixed 만) | — | 통과 |
| b1 [가] | 6c · 1 GPa 누름 뒤 최저 물질점 ≥ 명목 바닥 − 0.6 dx | **실패** — −0.9074 dx | 통과 — +0.1160 dx · 영수증 `floor_plane_k` 3 |
| b2 [나] | 8c z 이동 s → 절대 높이도 s (±0.25 dx) | **실패** — sz 0.5 에 뚜껑 +0.0637 · AM 중심 +0.0433 dx (바닥이 안 움직임) | 통과 — sz 0.5 거부 · sz 1 에 +1.0000 · +1.0000 dx (걸음 4400 · Φ 0.58396 같음) |
| b3 [다] | 12 MPa 이상 위판 급등이 면 통과 직후 첫 ¼ dx 에 몰리지 않음 (이항 꼬리 < 0.01 이면 잠김) | **실패** — 17/17 첫 ¼ (꼬리 5.8e-11) | 통과 — 4 개 [0, 0, 4, 0] (§5 의 단서) |
| b4 | 고침 끔 = 새 키 없음 · 켬 = 키 있음 | 통과 | 통과 |

- 셈 [관찰]: legacy 층 A+B = 10 시험 · 실패 6 (재현 여섯) · fixed 층 A+B (고치기 전) = 오류 9 (새 함수 · 인자 없음) → fixed 층 A+B (고친 뒤) = **10/10 통과**.  고친 뒤 legacy 층 A+B = 실패 6 그대로 (두 인자를 끄면 옛 동작 · 런 바이트까지 같음 · §4).
- 층 B 의 legacy 런 셋 · fixed 런 셋은 런마다 1 스레드 · 3.6–7 분 [관찰].
- 증거: 전 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/before_tests_20261209.txt` · 뒤 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/after_tests_20261209.txt` (명령 · 출력 · 측정값 · 절대 경로 없음).

## 3. 작은 CPU 런에서 본 부수 효과 (보고만 · 개발 자료 · 한 침대 · 판정 아님)

| 런 | legacy | fixed | 읽기 |
|---|---|---|---|
| s8_0 (8c · sz 0 · 바닥 고침은 이 격자에서 일 없음 → **뚜껑 고침만의 효과**) | 목표 걸음 3140 · Φ 0.477 · 위판 / 아래판 0.340 / 0.160 GPa | 4400 · 0.584 · 0.309 / 0.324 | [관찰] 옛 뚜껑은 침대가 하중을 받기 전에 급등으로 목표를 찍었다 (아래판 0.16) · 선형 뚜껑은 두 판이 0.3 GPa 근처를 함께 받을 때 찍었다 [추정 · 한 침대 · Mach 0.015] |
| f6 (6c · 1 GPa · 두 고침이 함께 듦) | 4340 · 0.762 · 1.443 / 1.134 | 3760 · 0.646 · 1.073 / 1.046 | [관찰] 바닥이 한 면 위 (k 2 → 3) + 뚜껑 효과가 섞여 나눌 수 없다 |

- 이 숫자를 Wave 1E 와 한 표에 두지 않는다 (침대 · Mach · 격자가 다르고 새 코드 세대다).

## 4. CPU 1 스레드 비트 증명 (계획 §5-2 단계 3)

- 도구 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/bitproof_bcfix.py` · 결과 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/bitproof_summary_20261209.json` (두 프로세스로 나눠 돌린 요약을 `merge_bitproof_summaries.py` 로 합침) · 화면 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/bitproof_log_20261209.txt`.
- 옛 코드 = 커밋 `66c2349de` 의 생산자 · stage-4 · additives (git show) · 새 코드 = 이 작업 트리.  런마다 따로 프로세스 · `TI_CPU_MAX_NUM_THREADS=1` · python 3.11.18 · numpy 2.4.6 · taichi 1.7.3 (CPU).
- 짧은 런 = 작은 침대 (§2) · 가압 600 걸음 (뚜껑 1.45 칸 이동 · 바닥 하중 걸림) + 유지 + 탈압 짧게 + 상태 저장 · 복셀 지표 둘.
- 같음 판정 = 영수증에서 벽시계 · 메모리 · 경로 키만 뺀 나머지 전부 같음 + 상태 npz 파일 바이트 같음.  고침을 켠 쪽은 새 키 다섯과 `state_npz_sha256` 을 따로 보고 npz 는 옛 멤버 하나하나가 바이트 같은지 본다 (새 멤버 넷은 목록만).

| 경우 | 격자 · 무엇 | 기대 | 결과 [관찰] |
|---|---|---|---|
| C0 | 8c · 옛 ↔ 옛 (비교의 결정성) | 같음 | **같음** (영수증 · npz 파일 바이트) |
| P1 | 8c · sz 0 · 새 `--floor-bc k_floor` ↔ 옛 | 같음 | **같음** (영수증 차 키 0 · npz 옛 멤버 차 0 · 새 멤버 4) |
| P2 | 10c · sz 0 · 새 `--floor-bc k_floor` ↔ 옛 | 같음 | **같음** (같은 꼴) |
| P3 | 8c · 새 (두 인자 끔) ↔ 옛 | 같음 | **같음** (영수증 · npz 파일 바이트) |
| P4 | 6c · 새 (두 인자 끔) ↔ 옛 | 같음 | **같음** (버그도 그대로 남음) |
| N1 (음성 대조) | 6c · 새 `--floor-bc k_floor` ↔ 옛 | 다름 | **다름** (영수증 키 24 · npz 멤버 11) — 고침이 6c 에서 문다 |
| N2 (음성 대조) | 8c · 새 `--lid-bc linear` ↔ 옛 | 다름 | **다름** (키 24 · 멤버 12) — 비교가 차이를 잡는다 |

- ⇒ 버그가 물지 않는 곳 (8c · 10c · sz 0 · 뚜껑 고침 끔) 에서 고친 코드 = 옛 코드 (바이트) · 두 인자를 끄면 6c 를 포함해 옛 코드 = 새 코드 (바이트) [관찰 · CPU 1 스레드 · 짧은 런].
- **긴 런 짝** (덧붙임 · `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/compare_long_legacy_runs.py` → `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/long_legacy_compare_20261209.json`): 시험 층 B 의 legacy 런 셋 (6c 1 GPa · 7,489 걸음 / 8c sz 0 · 5,325 / 8c sz 0.5 · 5,965 · 가압 · 유지 · 탈압 · 복셀 지표 끝까지) 을 옛 코드 (고치기 전) 와 새 코드 (두 인자 끔) 로 — **3/3 영수증 · npz 파일 바이트 같음** [관찰].

## 5. (a) 가 급등 잠김에 한 일 — **잠김이 사라지지 않았다 (작아지고 자리를 옮겼다)**

| 8c s8_0 (같은 침대 · 뚜껑만 다름) | legacy | linear (a) |
|---|---|---|
| 12 MPa 이상 급등 · 면 통과 뒤 ¼ 칸별 | 17 · [17, 0, 0, 0] | 4 · [0, 0, 4, 0] |
| 20 MPa 이상 | 10 · [10, 0, 0, 0] | 0 |
| 8 MPa 이상 | 21 · [21, 0, 0, 0] | 9 · [0, 0, 8, 1] |
| 한 행 (20 걸음) 사이 가장 큰 위판 상승 | 82.62 MPa | 14.18 MPa |
| 행마다 위판 상승 평균 (Q1 · Q2 · Q3 · Q4) | +15.83 · −4.21 · −3.17 · −0.86 MPa | +0.66 · −1.39 · +3.85 · +2.51 MPa |

- [관찰] 등록한 시험 (b3 = 첫 ¼ 칸 몰림) 은 통과한다.  급등 크기는 약 1/6 로 줄었다 (82.6 → 14.2 MPa).
- [관찰 · **사후** · 결과를 본 뒤 더한 보고 · 시험 아님] 남은 작은 상승은 셋째 ¼ 칸 (뚜껑이 지난 면에서 0.5–0.75 dx = 다음 마디 층의 선형 경사가 시작하는 반 면) 에 몰린다 — 8 MPa 이상 8/9 (어느 ¼ 이든 고른 꼬리 × 4 = 4.3e-4) · 평균 상승도 Q3 · Q4 가 크다.
- ⇒ **(a) 는 면 통과 급등을 작게 만들고 위상을 반 칸 옮겼지만, 격자 위상에 묶인 성분을 없애지 못했다.**  판정 시점이 격자 위상에 묶이는 P1-02 의 꼴이 약하게 남을 수 있다 [추정].  지시대로 여기서 멈춘다 — (b) 는 만들지 않았다 (1저자 결정 · §10 Q1).
- 왜 남나 [추정]: 경사가 한 칸이라 어느 때나 한 마디 층만 경사 위에 있다.  그 층은 판 속도와의 차가 경사 시작에 가장 크고 갈수록 줄어, 충격량 증가율이 경사 시작 (반 면) 에서 튄다.  경사를 여러 칸에 겹치거나 매끈한 꼴 (smoothstep) 로 바꾸면 줄어들 수 있다 — 시험 안 함.
- 범위: 작은 CPU 침대 한 런 (Mach 0.015 · trace 매 프레임) — 실침대 (8c · Mach 0.0025 · GPU) 에서 같은 꼴인지는 [미확인].

## 6. 대가 (계획 §5-3)

- 생산자 무변경 원칙 (Wave 1E Q4) 을 깼다 → **새 코드 세대**.  고침을 켠 런의 숫자는 Wave 1C · 1D · 1E 숫자와 섞지 않는다 (영수증 `bc_fix_generation` 표지 · npz 같은 표지).  고침을 끈 런은 옛 동작과 같다 (§4).
- Wave 1E 도구는 생산자 sha256 핀으로 이제 새 생산자를 **거부**한다 (설계대로) [관찰]: `scripts/test_suyoung_3d_wave1e.py` 실패 1 · `scripts/test_suyoung_3d_wave1e_ibb_block.py` 실패 27 · `scripts/test_suyoung_3d_wave1e_stage0.py` 실패 13 + 오류 1 — 셋 모두 옛 생산자를 넣으면 다시 OK.  `scripts/test_suyoung_3d_am_benchmark.py` 22 OK · `scripts/test_suyoung_3d_wave1d.py` 13 OK.  이 시험들은 게이트 (`scripts/check_all.sh`) 에 걸려 있지 않다.
- 관문 팔을 고친 생산자로 다시 돌려야 한다 — Wave 1E 꼴 8 팔이면 ≈ 23.5 GPU-h (Mach 0.0025) · v/2 기준이면 약 2 배 [추정 · 계획 §5-3 그대로].

## 7. 확인 못 한 것

- GPU (CUDA) 에서의 비트 같음 — CPU 1 스레드만 증명했다.  GPU 는 atomic 순서가 비결정이라 같은 입력도 0.004–1.63 % 흔들린다 (진단 S3) [미확인].
- 12c 생산자 런 — 비용 (작은 침대 1 GPa 누름 ≈ 50 분 · 1 스레드) [추정] 으로 돌리지 않았다.  12c 는 float32 식 재생 (a1) 과 정수 고정면 (구성상) 으로만 본다.
- 실침대 (20 × 20 × 18 µm) 에서 바닥 · 뚜껑 고침의 크기 — 작은 침대만 돌렸다.
- 뚜껑 (a) 의 남은 위상 성분이 목표 판정 시점을 실제로 묶는지 — 한 런 · 사후 보고뿐.
- `damp_ul_c` · 유지 끝 아래판/위판 비 · 희박파 읽기 — 이번 고침과 무관 · 그대로 [미확인].

## 8. 원장 · 파일

- 원장 `docs/reviews/findings.json`: `W1EH-P101` = claimed_fixed (범위: 새 인자 `--floor-bc k_floor` 를 켠 새 코드 세대 런에만 · 기본 꺼짐 · 옛 Wave 1C/1D/1E 기록 · 판정 · 숫자 그대로 · 비정수 sz 는 거부 (z 정렬 범위 밖) · CPU 작은 침대 시험 · GPU · 실침대 · 12c 런 없음 · Antigravity 판정 항목 · Codex verified 아님).  `W1EH-P102` = **open 그대로** (뚜껑 (a) 는 등록 시험은 통과했지만 위상 잠김이 작아져 옮겨 남음 · `partial_note` 에 적음 · (b) / (a′) = 1저자).
- 이 폴더: `README.md` (이 문서) · `before_tests_20261209.txt` · `after_tests_20261209.txt` · `bitproof_log_20261209.txt` · `bitproof_summary_20261209.json` · `long_legacy_compare_20261209.json` · 도구 `bcfix_measure.py` · `bitproof_bcfix.py` · `merge_bitproof_summaries.py` · `compare_long_legacy_runs.py`.  시험 = `scripts/test_suyoung_3d_bc_fix.py` (`--selftest` 진입점 없음 · 게이트에 걸지 않았다).

## 9. 재현 (리포 맨 위에서)

```bash
# 층 A (taichi 없어도 됨 · 초)
BCFIX_MODE=legacy python3 scripts/test_suyoung_3d_bc_fix.py -v      # 기대: 실패 3 (a1 a2 a3)
BCFIX_MODE=fixed  python3 scripts/test_suyoung_3d_bc_fix.py -v      # 기대: OK (층 B 건너뜀)
# 층 B (taichi 1.7.3 venv · 1 스레드 · 런마다 몇 분 · 결과는 BCFIX_RUN_DIR 에 캐시)
BCFIX_MODE=fixed BCFIX_CPU_RUNS=1 BCFIX_RUN_DIR=DIR TI_CPU_MAX_NUM_THREADS=1 VENV_PY scripts/test_suyoung_3d_bc_fix.py -v
BCFIX_MODE=fixed BCFIX_RUN_DIR=DIR TI_CPU_MAX_NUM_THREADS=1 VENV_PY docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/bcfix_measure.py
# 비트 증명 (옛 코드 = git show 66c2349de)
VENV_PY docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/bitproof_bcfix.py --out FILE --work DIR
```

## 10. Wave 1F 등록에 남은 질문 (1저자 · 등록 자체는 쓰지 않았다)

[수영 3D · Wave 1F (가칭) · 길 (ii)]
- **Q1 뚜껑 잠김** — (a) 는 잠김을 작게 만들고 반 칸 옮겼을 뿐이다 (§5).  (가) (a) 그대로 Wave 1F · (나) (b) 두 단 속도 + 압력 유지 · (다) 넓거나 매끈한 경사 (a′ · 예: 경사 두 칸 · smoothstep) 를 같은 작은 CPU 침대에서 먼저 견줌.  **권고: (다) 를 먼저 (CPU 몇 분 · 시험 먼저 · 새 인자) — (b) 는 유지 규약을 바꿔 τ² 를 재는 상태가 달라지므로 그 뒤.**
- **Q2 b3 잣대** — 등록한 '첫 ¼ 칸 몰림' 에 '어느 ¼ 칸이든 몰림 (이항 꼬리 × 4 < 0.01)' 을 더할지 (결과를 본 뒤 정한 잣대임을 밝힘).  **권고: 더한다 · 사후 표지.**
- **Q3 팔 · 속도** — Wave 1E 꼴 팔 (8c v · v/2 · 10c · 8c (x, y) 반 칸 · s202 · s303 + 보고 6c · μ 0) 을 새 생산자 (두 고침 켬) 로.  **권고: Wave 1E 꼴 그대로 · Mach 0.0025 기준 (뚜껑 고침의 효과를 QS 짝으로 바로 본다) · ≈ 23.5 GPU-h [추정].**
- **Q4 이동 관문** — 새 생산자는 비정수 sz 를 받지 않는다.  **권고: 이동 = (x, y) 만 `--grid-origin-shift 0.5 0.5 0.0` · "z 정렬 시험 안 함" 표지 · 정수 z (sz 1) 팔은 넣지 않음 (작은 CPU 시험 b2 가 +1.0000 dx 를 이미 보였다).**
- **Q5 τ² 주 추정량** — 계획 v2 Q5 (가) (16 오프셋 기하평균 · 이동 0.125 dx · 관통 안 되면 HOLD) 를 Wave 1F 에도 쓸지.  **권고: 그대로 (12-08 결과 전 결정) — 길 (ii) 이므로 한 줄로 다시 확인.**
- **Q6 문턱 · 판정 규칙** — QS · 정련 · 이동 · 짝 압력 · 목표 압력 · KE 문턱과 3 프레임 목표 판정.  **권고: 모두 그대로 (BC 변화와 규칙 변화가 섞이지 않게).**
- **Q7 기술 관문 (결과 전)** — 영수증 `bc_fix_generation` · `floor_bc` = k_floor · `lid_bc` · `floor_plane_k` = z_base + sz · `floor_plane_box` = `z_floor_box` · npz 같은 표지 · 최저 물질점 ≥ 바닥 − 0.6 dx.  **권고: 넣는다 — 하나라도 어긋나면 그 팔 기술 오류 (판정 없음).**
- **Q8 GPU 첫 확인** — CPU 비트 증명만 있다.  새 생산자 · 두 고침 끔 · 8c ① 하나를 GPU 로 돌려 Wave 1E 영수증과 같은 입력 재실행 폭 (τ² 0.004 %) 안인지.  **권고: 넣는다 (≈ 2.3–2.9 GPU-h [추정 · Wave 1E ① 167,285 걸음 ÷ 20.28 걸음/s] · 1저자 GO).**
- **Q9 12c** — 바닥 고침으로 12c 가 가능해졌다.  **권고: 이번 등록에는 넣지 않음 (비용 · 정련 관문은 Wave 1E 에서 통과) · 다음 등록 후보.**
- **Q10 Wave 1E 도구** — 실행기 · ibb 블록 · stage-0 도구 · 그 시험이 sha256 핀으로 새 생산자를 거부한다 (§6).  **권고: 그대로 둔다 (Wave 1E 세대 = `66c2349de`) · Wave 1F 실행기 · 블록 · 평가기는 새 sha256 에 핀해 새로 만든다 (시험 먼저).**
- **Q11 결과 전 예상** — 작은 CPU 침대에서 선형 뚜껑이 목표 판정 때 두 판 압력 차를 크게 줄였다 (8c 0.180 → 0.015 GPa · §3).  **권고: SEEDS 아래판 짝 동등성은 "좋아진다" 는 방향만 적고 크기는 적지 않는다 [추정].**
- **Q12 옛 팔 재사용** — 새 코드 세대라 Wave 1E ② 등을 쓸 수 없다.  **권고: 관문 팔을 모두 새로 돌린다 (재사용 없음 · 계획 v2 Q13 의 결합 문제도 사라진다).**
