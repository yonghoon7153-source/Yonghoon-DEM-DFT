# 코팅 2D MPM Stage 3B-0 r2 보류 처분 — 단계 1 · C-0 진단 블록 도구 (개발 자료 · 판정 아님 · 2026-12-15)

> **표지 (모든 출력에 그대로)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `diagnostic_only: true` · `verdict: null` · "r2 결과를 본 뒤의 진단 (판정 아님)".
> **근거**: 처분 계획 `docs/reviews/coating_3b0r2_hold_disposition_plan_20261215.md` (머리의 1저자 결정 12-15 = Q1–Q7 모두 권고대로 · §5-3 C-0 표 · §8 걸음 수 표 · §10 단계 1 · §11 마지막 점검 1–9).  r2 등록 `docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md` (v3.2) · r2 회수 원자료 `docs/data/coating_stage3b0_r2_20261214/return_406840/`.
> **지위**: 도구 · 시험만.  이 폴더를 만들며 진단 런은 **0 건** 돌렸다 (아래 숫자 가운데 런 값은 r2 영수증 값 · 계획 §8 어림 · 연기 시험 표지 값뿐).  발사 = 단계 0 (r2 README 좁은 재확인 → 1저자 비준 → r2 HOLD 봉인) 뒤 **1저자 발사 승인** 때.  리뷰 없이 돈다 (개발 자료 · 11-16 실행 우선 Q3 · 계획 Q7).
> **동결 자산 0 바이트 무변경**: 잠긴 3A `scripts/coating_mpm_stage3a.py` · 3B `scripts/coating_mpm_stage3b.py` · pilot `scripts/coating_mpm_impact_pilot.py` · r2 모듈 겸 평가기 `scripts/coating_mpm_stage3b_r2.py` · r2 실행기 `docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh` · 회수 원자료 (시험 `test_21` 이 sha256 로 지킨다).

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| C-0 진단 드라이버 · 실행기 · 블록 · 코드 묶음 생성기 · 시험 (시험 먼저) | 진단 런 자체 (1저자 발사 승인 뒤) · 진단 값 · r3 등록 |
| 진단 전에 고정한 규칙 셋 (Q4 결정 규칙 · D0 재생 규칙 · D4 dry-bench 규칙) | r2 다시 채점 · L 처분 (L-A 는 r3 도구 몫) |
| s303 기하 확인 (계획 Q5 · 기하만) | 원장 · 공유 기록 · 동결 실행기 고침 |
| 실행기 결함 둘의 다음 판 (`C3R2A-P202` · `C3R2C-P203`) · 위생 금지 목록 리포 밖 (`SELF-232`) | 원장 상태 바꾸기 (그 일은 본 세션 몫) |

## 1. 무엇을 · 왜 (계획 §5-2 · §5-3)

r2 관문 C 는 두 갈래로 실패했다.  격자 사다리가 dt 를 dt_CFL(36) 에 고정해 CFL 비 ν = dt / dt_CFL(c) 가 18 · 24 · 36c 에서 1/2 · 2/3 · 1 로 섞였다 (P_dwell 실패의 대부분을 설명하는 후보) — 그런데 ν 를 1/2 로 맞춰 r2 값을 다시 놓아도 P_bar_W 는 24 → 36c 에서 약 12 % 떨어진다 (ν 와 무관한 격자 의존 후보).  둘 다 r2 값을 다시 놓은 **진단 · 사후 재배열** 이라 판정이 아니다.  이 블록은 그 둘을 **결과 전에 정한 칸** 으로 가른다:

- **D1–D3 (s202 · ν = 1/4)**: 격자마다 시간 수렴 (ν 1/2 ↔ 1/4) · ν 를 맞춘 격자 사다리 (18 → 24 → 36c) — '시간 오차는 주로 ν 로 정해진다' 는 가정 (계획 §5-2 ⚠) 을 직접 본다.
- **D4 (48c · s202 · ν = 1/2)**: P_bar_W 가 36 → 48c 에서도 떨어지는가 (Q4 결정 규칙의 입력).  dry-bench 통과 때만.
- **D5–D7 (s101 · ν = 1/2)**: s101 도 같은 모양인가 (계획 §6 — s101 은 C 판정 밖 · 모양만 본다).
- **D0 (18c · s202 · dt36 = ν 1/2)**: r2 의 `S3B0R2_C18_MU50_DT36_S202` 를 그대로 다시 돈다 — P_bar_W `0.5394280182738233` · P_dwell `0.4946359482578486` 와 **비트 같을 때만** 진단 칸을 r2 칸과 섞는다 (계획 §10 단계 1 · §11-1).

돌리는 법: r2 모듈의 팔 실행 함수 (`run_stage3b_r2_cluster_arm`) 를 **그대로** 부르고 `custom_phases` = r2 자기 단계표 (`build_stage3b_r2_phases(dt)`) 의 앞 두 단계 (PINCH + DWELL) · `y_b_end_snap_override` = 0.4400 (r2 와 같은 날 고정) 만 넘긴다.  RELEASE · HOLD_FREE 는 돌지 않는다 (걸음 수 = 전체의 58.5 %).  PINCH · DWELL 안의 계산은 그 뒤 단계에 기대지 않으므로 (잠긴 코어 코드 읽기 [코드]) 같은 실행 환경이면 D0 가 r2 값과 비트 같아야 한다 — 그것을 D0 가 확인한다 (이 전제는 시험 `test_31` 이 한 환경 안에서 본다: PINCH + DWELL 만 + 관측기 ↔ RELEASE 까지 가는 r2 호출 = PINCH · DWELL 값 비트 같음 · 12c 연기 시험).

## 2. 진단 전에 고정한 규칙 (결과 0 건 · 바꾸려면 결과를 보기 전에 1저자)

| 규칙 | 내용 | 코드 |
|---|---|---|
| **Q4 결정 규칙** (1저자 12-15 Q4) | D4 의 P_bar_W 와 r2 `S3B0R2_C36_MU50_DT36H_S202` (36c · ν = 1/2) 의 P_bar_W 의 상대 차 \|P48 − P36\| / \|P48\| (**48c 분모 · ν = 1/2**) **≤ 5 %** (+1e-12 = r2 시간쌍과 같은 허용) 이면 **C-2 조건 충족** · 넘으면 **C-3 을 1저자에게 다시 올림** (그때도 사후 개정 표지) · P_dwell 은 C-1 그대로 (정보만) | `q4_rule` → `C2_CONDITION_MET` / `C3_ESCALATE_TO_FIRST_AUTHOR` / `NOT_EVALUABLE` |
| D0 재생 규칙 | D0 의 P_bar_W · P_dwell 둘 다 r2 영수증과 비트 같음 (`float.hex` 같음) → `r2_cells_mixable = true`.  아니면 r2 칸이 끼는 비교 (24 · 36c 시간쌍 · 36 → 48c · s202 ↔ s101 24 · 36c) 를 모두 비우고 Q4 규칙은 `NOT_EVALUABLE` | `d0_replay_compare` |
| **D4 dry-bench 규칙** | 36c · 48c 를 따로 한 프로세스씩 (s202 · ν = 1/2 dt · 날을 클러스터 꼭대기에서 시작 · 접촉 활성 · 관측기 포함 · 기본 200 걸음).  ratio = ms48 (큰 쪽) / ms36 (작은 쪽) · 48c 걸음당 예측 = ratio × r2 36c 실측 최대 358.73 ms (`S3B0R2_C36_MU50_DT36_S202` · 7 워커) · D4 예측 시간 = 그 값 × 82,186 걸음.  **D4 포함 ⇔ 예측 시간 × 1.5 ≤ 36 h 그리고 (rss48 + (워커 − 1) × rss36) ≤ 0.8 × 잡 메모리**.  probe 비정상 (상태 · 걸음 수 · 시간 일관 · 접촉 · RSS) = FAIL (발사 거부) · D4 를 뺀 팔도 r2 격자별 실측 최대 × 걸음 × 1.5 ≤ 36 h | `dry_bench_rule` · 결과 파일에서 다시 계산해 맞을 때만 쓰인다 (`--read-dry-bench`) |
| 팔당 시간 | 잡 한도 36 h 안에서 팔이 35.75 h (`C0D_LIMIT_S` 128700) 에 스스로 멈춘다 — 그래야 그 팔의 영수증 (`TIME_LIMIT`) 과 요약이 남는다 | 잠긴 코어의 `limit_s` |

- 1.5 와 0.8 은 [추정] 여유다 (단일 프로세스 측정 ↔ 8 워커 동시 실행 · 접촉이 무거운 단계 몫).  측정은 비율로만 쓰고 절대 속도는 r2 의 클러스터 실측에 묶어, 측정 기계가 달라도 첫 차수로는 상쇄되게 했다.
- [연기 시험 · 이 컨테이너 · 판정 무관] 같은 probe 를 20 걸음씩 돌린 값: 36c 204 ms · 48c 391 ms → ratio 1.92 → 위 식으로 D4 ≈ 15.7 h (× 1.5 = 23.6 h ≤ 36 h) · peak RSS 0.14 · 0.22 GB.  클러스터 값은 dry-bench 가 정한다.

## 3. 팔 표 (계획 §5-3 · §8 — 걸음 수 = PINCH + DWELL)

| 팔 | arm id | c (grid) | seed | dt | ν | 걸음 수 | 어림 [추정 · 계획 §8] |
|---|---|---:|---:|---|---|---:|---:|
| D0 | `C0D_D0_C18_DT36_S202` | 18 (300) | 202 | dt36 | 1/2 | 30,820 | 0.5–1.1 h |
| D1 | `C0D_D1_C18_DT36H_S202` | 18 (300) | 202 | dt36/2 | 1/4 | 61,640 | 1.0–2.2 h |
| D2 | `C0D_D2_C24_DT24Q_S202` | 24 (400) | 202 | dt24/4 | 1/4 | 82,186 | 4.0–4.6 h |
| D3 | `C0D_D3_C36_DT36Q_S202` | 36 (600) | 202 | dt36/4 | 1/4 | 123,278 | 8.8–13.7 h |
| D4 | `C0D_D4_C48_DT48H_S202` | 48 (800) | 202 | dt48/2 (= 0.375 dt36 · D2 와 비트 같은 dt) | 1/2 | 82,186 | 7.4–16.3 h (dry-bench 통과 때만) |
| D5 | `C0D_D5_C18_DT36_S101` | 18 (300) | 101 | dt36 | 1/2 | 30,820 | 0.5–1.1 h |
| D6 | `C0D_D6_C24_DT24H_S101` | 24 (400) | 101 | dt24/2 | 1/2 | 41,093 | 2.0–2.3 h |
| D7 | `C0D_D7_C36_DT36H_S101` | 36 (600) | 101 | dt36/2 | 1/2 | 61,640 | 4.4–6.9 h |

- 걸음 수는 r2 단계표 식 (`ceil(T_k / dt)` · T = 8.2309 · 1.0) 으로 다시 셌고 계획 §8 표와 8/8 같다 (시험 `test_04`).  dt 는 r2 와 같은 꼴 (`0.5 · dt36` 등 · 2 의 거듭제곱 배라 정확) — D0 · D6 · D7 의 dt 는 r2 의 `C18 DT36` · `C24 DT24H` · `C36 DT36H` 와 비트 같다.
- 합 29–48 코어시간 · 벽시계 9–16 h (D4 빼면 9–14 h) [추정 · 계획 §8].  워커 = 팔 수 (8 또는 7) · 큰 팔부터 (D4 → D3 → D7 → …).
- 진단 표에 함께 놓는 r2 칸 (영수증 값 그대로 · 섞는 것은 D0 재생 뒤): 18c ν 1/2 · 24c ν 1 · 2/3 · 1/2 · 36c ν 1 · 1/2 (s202) · 36c ν 1 (s101).

## 4. 실행 순서 (서버 이름 · 주소 없이 · 붙여 넣을 줄)

1. (리포) 코드 묶음: `python3 scripts/make_coating_stage3b0_c0_diag_block.py --make-code-tgz c0_diag_code.tgz` → 16 파일 (동결 런타임 15 + 드라이버 · 시험 파일은 싣지 않음) · 중립 소유자.  블록 = `docs/reviews/coating_stage3b0_c0_diag_20261215/c0_diag_block.txt` (첫 줄 `set +H` · md5 확인 뒤에만 실행기 설치).
2. (클러스터) 코드 풀기: `mkdir -p ~/coating_c0_diag_20261215/code && tar -xzf ~/c0_diag_code.tgz -C ~/coating_c0_diag_20261215/code`
3. 설치 + 점검 (발사 안 함): `C0D_PY=<venv_python> bash ~/c0_diag_block.txt` → `CHECK_OK` 를 본다.  이때 python/numpy 판이 r2 (3.10.20 / 1.26.4) 와 다르면 줄에 그 사실이 찍힌다 — 그래도 돌 수 있지만 D0 재생이 어긋날 수 있다.
4. dry-bench: `C0D_PY=<venv_python> bash ~/coating_c0_diag_20261215/c0_diag_run.sh dry-bench` → `DRY_BENCH_DONE decision=OK_D4_IN` (8 팔) 또는 `OK_D4_OUT` (7 팔).  r2 와 같이 지금 셸에서 한 코어로 몇 분 돈다 (probe 2 개 × 200 걸음 · 잡 제출 없음).  결정 줄 (`.c0d_dry_bench_status`) 은 결과 파일 (`c0d_dry_bench.json`) 에서 규칙을 다시 계산해 같을 때만 쓰이고, `start` 가 그 둘이 같은지 다시 본다.
5. **1저자 발사 승인 뒤**: `C0D_PY=<venv_python> bash ~/coating_c0_diag_20261215/c0_diag_run.sh start --confirm-first-author-go --confirm-dft-notified` (두 인자가 다 있어야 · 같은 폴더 두 번째 제출 거부).  둘째 인자는 계획 Q3 대로 r2 등록 §5 꼴을 그대로 둔 것이다 — 이 파티션에 그 알림이 지금도 필요한지는 1저자가 정한다 (인자는 확인 표지일 뿐).
6. 지켜보기: `watch -n 30 'squeue -u "$USER"; bash ~/coating_c0_diag_20261215/c0_diag_run.sh status'`
7. 회수: `C0D_PY=<venv_python> bash ~/coating_c0_diag_20261215/c0_diag_run.sh bundle` (완전 검증) · 실패 시 `bundle-partial`.  묶음 = 요약 · 팔 영수증 · dry-bench 결과 · `env_host.json` · `SHA256SUMS.txt`.
8. (리포) 묶음을 1저자가 올리면 원자료 폴더에 풀고 `python3 scripts/coating_mpm_stage3b0_c0_diag.py --evaluate-only --out <폴더> --arm-set <with_d4 또는 without_d4>` → **진단 표 (개발 자료 · 판정 없음)**.

- 기계 = r2 와 같은 클러스터 CPU 파티션 (qos cpu-60 · 60 코어 상한).  다른 웨이브가 최대 20 코어를 쓸 수 있어, 제출 전 검사가 '이미 쓰는 코어 + 요청 ≤ 60' 과 '요청 + 20 ≤ 60' 을 둘 다 본다 (`C0D_SLURM_RESERVE`).  같은 이름 잡이 있으면 거부.

## 5. 실행기 다음 판에서 고친 것 (동결 r2 실행기는 그대로)

| 원장 | r2 실행기 결함 | 이 실행기 |
|---|---|---|
| `C3R2A-P202` | 범용 `RUN_DIR` 를 물려받아 다른 트랙 폴더를 조회 | `C0D_*` 변수만 읽는다 · 범용 `RUN_DIR` / `OUT_DIR` / `CODE_ROOT` / `PY_VENV` 가 셸에 있으면 '무시' 한 줄 · 생성기 lint 가 범용 변수 읽기를 막는다 · 출력 폴더는 실행 폴더 안이어야 함 |
| `C3R2C-P203` | `status` 가 활성 경로를 안 보임 | `status` · `check` 첫 줄 = `ACTIVE run_dir=… code_dir=… out_dir=…` · 단계 표지 (`.c0d_stage_marker`) 가 정확히 맞아야 `check` 밖의 모든 명령이 움직인다 · 표지 없는 비어 있지 않은 폴더 = 거부 |
| `SELF-232` | 동결 시험에 주소 접두 · 호스트 이름 | 리포에는 일반 꼴 (주소 꼴 · 홈 경로 꼴 · 메일 꼴) 만 · 실제 이름은 묶음 때 그 기계의 런타임 값 (호스트 이름 · 계정 · 홈 · 실행 폴더) 과 리포 밖 금지 목록 파일 (`C0D_DENYLIST_FILE` · 선택) 로 본다 · 걸리면 묶음 거부 (일부 회수도) |

## 6. 출력

- 팔 영수증 `<arm>/diag_receipt.json`: 표지 · 팔 (dt · ν · 단계표) · 상태 · 걸음 수 · 벽시계 · P_bar_W (W/2 · W · 2W) · P_dwell · I_pinch · DWELL 끝 압착 원판 집합 · 관측기 (아래) · PINCH + DWELL 장부 (관문 아님) · 환경 판 (python · numpy · BLAS 이름) · 코드 sha256 · 잠긴 코어 결과 그대로 (RELEASE · HOLD_FREE 칸 = 미관측 표지) · D0 는 r2 재생 대조.
- 관측기 (날 투영을 감싸 읽기만): PINCH 하중 성긴 시계열 (0.04 칸) · **DWELL 하중 성긴 시계열 (0.005 칸 · 계획 §11-4)** · P_bar_W 창 위치 (W/2 · W · 2W) · 날 투영 양수분을 단계별로 (횟수 · 합 · 최대 · 그 걸음 격자 KE · 마디 수 · 관문 밖) · DWELL 마지막 걸음 시작의 KE/(KE+U_el) (참고 · 계획 §11-9).  **교차 검사 10 개** — 관측기가 다시 계산한 P_bar_W (셋) · P_dwell · I_pinch · 날 양수 합이 잠긴 코어 값과 비트 같은지 · 걸음 수 · 단계 dt · 날 속도 — 하나라도 거짓이면 그 영수증은 진단에 안 쓰인다.
- 요약 `c0_diag_summary.json`: D0 재생 · `r2_cells_mixable` · s202 / s101 표 · 시간쌍 (ν 1/2 → 1/4 · ν 1/4 분모) · 사다리 (GC-1 식을 적용한 값 · 관문 아님) · s202 ↔ s101 · Q4 규칙 결과.  `verdict` 는 늘 `null`.

## 7. s303 기하 확인 (계획 Q5 · 기하만 · MPM 걸음 0)

기록 `docs/reviews/coating_stage3b0_c0_diag_20261215/geom_s303_20261215.json` (`--geom-report --seeds 303 --cells 18 24 36 48`) — **4/4 격자 모두 등록 격자 규칙 통과**:

| c (grid) | AM 헤일로 | 날 헤일로 | 최소 AM 간극 | 최소 날 간극 | y_b,end · y_rel,end 마디 | 판정 |
|---|---:|---:|---:|---:|---|---|
| 18 (300) | 0 | 0 | 1.904 h | 2.571 h | 정렬 (φ 0 · 0) | 통과 |
| 24 (400) | 0 | 0 | 2.474 h | 3.345 h | 정렬 | 통과 |
| 36 (600) | 0 | 0 | 3.717 h | 4.892 h | 정렬 | 통과 |
| 48 (800) | 0 | 0 | 4.944 h | 6.440 h | 정렬 | 통과 |

- s303 클러스터 꼭대기 y_top0 = 0.57726 (s202 0.57563 · s101 0.57395 — 같은 도구로 다시 셈 · r2 등록 §2-2 와 같음).  규칙 = 3 \| c · 100 \| grid · g % 50 = 0 · AM 중심 격자점 · t = 0 AM · 날 1.5h 헤일로 입자 0 · 날 끝점 0.4400 · 0.5200 마디 정렬.  s303 은 진단 블록에 쓰지 않는다 (r3 관문 시드 · 결과 전 시험 몫).

## 8. 한계 · 남은 것 (계획 §11 대응)

1. 결정론 가정: D0 가 어긋나면 (판 · BLAS 차) r2 칸과 섞지 않는다 — 그때 Q4 규칙은 판단 불가로 1저자에게 간다.
2. 48c 메모리 · 속도는 dry-bench 가 정한다 (이 컨테이너 값은 연기 시험뿐).
3. ν 를 맞춘 칸은 물리 dt 가 다르다 — D1–D3 (ν 1/4) 가 그 가정 자체를 본다.  그래도 두 ν 점뿐이다.
4. DWELL 하중 시계열은 성긴 칸 (0.005) 평균 · 최소 · 최대다 — 걸음별 궤적 전체는 남기지 않는다 (영수증 크기).
5. 날 투영 양수분 기록은 날 투영만 · PINCH + DWELL 만 (r2 의 양수합이 RELEASE 에서 났다면 여기서는 안 보인다 · L 처분은 r3 의 L-A 몫).
6. 비용은 두 회차의 걸음 속도뿐 · 파티션 혼잡이면 늘 수 있다 · 팔당 35.75 h 에 멈춘 팔은 `TIME_LIMIT` 로 남고 그 칸은 비운다.
7. 이 블록 자체가 r2 결과를 본 뒤의 진단이다 — 진단 칸 (D0–D7 · s202 · s101) 은 r3 관문 시험에 쓰지 않는다 (r3 관문 = 새 시드 s303).
8. r2 팔 실행 함수를 등록 밖 dt · 시드 · 48c 로 부르는 것은 시험이 본다 (단계표 · snap 인자 · 48c 격자 규칙 · 48c 연기 시험).
9. 준정적 평형은 이번에도 관문이 아니다 — DWELL 끝 KE 비는 참고 값만.

## 9. 파일 · 시험

- 드라이버 `scripts/coating_mpm_stage3b0_c0_diag.py` (`--plan` · `--check` · `--geom-report` · `--dry-bench` · `--run` · `--evaluate-only` · `--verify-out` · `--make-bundle` · `--hygiene-scan` · `--selftest` 같은 자기검사 플래그 없음 = 등재 표 무변경)
- 블록 · 코드 묶음 생성기 `scripts/make_coating_stage3b0_c0_diag_block.py` (`--check` · `--make-code-tgz`)
- 실행기 `docs/reviews/coating_stage3b0_c0_diag_20261215/c0_diag_run.sh` · 블록 `docs/reviews/coating_stage3b0_c0_diag_20261215/c0_diag_block.txt` (본문 `!` 0 · 탭 0 · CR 0)
- 시험 `scripts/test_coating_mpm_stage3b0_c0_diag.py` (unittest · 시험 먼저 · 짧은 MPM 실행 = 연기 시험 표지) — `python3 scripts/test_coating_mpm_stage3b0_c0_diag.py`

## 10. 발사 기록 (12-15 · 개발 자료 · 판정 없음)

- 1저자 12-15 *"권고대로해"* = 사전 측정 바로 · 진단은 README 좁은 재확인 (FIX3-RECHECK) · r2 봉인을 기다리지 않고 사전 측정 통과 뒤 바로 · `--confirm-dft-notified` = 따로 알리지 않고 제출 직전 cpu-60 사용량 확인으로 대신 (12-07 결정 · 이 진단은 CPU 만).
- 설치 + 점검 (계산 서버 · 1저자 화면): `CHECK_OK` · Python · NumPy = 3.10.20 · 1.26.4 (r2 와 같음) · 코드 해시 16/16 · cpu-60 사용 20 (붙잡아 둔 Wave 1H 잡 포함) + 요청 8 ≤ 60.
- 사전 측정: `DRY_BENCH decision=OK_D4_IN pred_hours_d4=14.777112424121894 ratio_48_over_36=1.8043518115214503` → 8 팔 (48칸 D4 포함 · 14.78 h × 1.5 = 22.2 h ≤ 36 h).
- 발사: 잡 412184 (`s3b0c0dg` · 12-15 21:01 KST 무렵 · `arm_set=with_d4` · 워커 8).
- 코드 묶음: 보낸 판 sha256 `cd5e7847fd2818705cdef7b4665c3d464920f53a82f211e366a52b8d527ba532` (229,042 B) — 같은 생성기로 다시 만들면 gzip 머리의 만든 시각만 달라 해시가 바뀐다 (내용 16 파일은 같음 · 서버 핀 16/16 · `SELF-239`).

