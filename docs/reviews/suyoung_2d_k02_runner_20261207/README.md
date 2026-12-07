# 수영 2D K02 탈압 12 팔 러너 (12-07 · 개발 자료 · A/F 상대 비교 전용 · 탈압 값 아님)

- 정본 = 결정안 r1 `docs/reviews/suyoung_2d_k10g24_k02unload_decision_20261206.md` §3 (팔 상태 · 시드 판정 · 묶음 · 처분) · §4 (실행 꼴) · §5 (표지).  agy 좁은 재확인 `SUY2D-R1-1206` = GO (좁은 범위) · 러너 몫 = `SY2R1-P201` (trace 전수 유한성) · `SY2R1-P301` (한쪽 경계 표지).  1저자 12-07 *"권고대로해"*.
- 러너 `scripts/run_stepA2d_k02ul.py` (sha256 `8e76d323f25d57eaae1b7d797137e4a4679e0cc794fdbb26391a47e291cc371a`) · 시험 `scripts/test_stepA2d_k02ul.py` (sha256 `92dbc8fe69a814905c4e0a3c01920863ff7c33b44d74f42c6b90c706f4248dc3`).
- 커밋 셋 = 시험 먼저 → 구현 → 이 문서 + 결정안 L233 고침 (커밋 식별자는 반입 판에서 정해지므로 여기서는 파일 sha256 으로 가리킨다).

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| 러너 구현 (시험 먼저) · `SY2R1-P201` (UNLOAD p_top NaN · inf · 숫자 아닌 칸 = TECH) · `SY2R1-P301` (한쪽 경계 표지) · `SY2R1-P302` (결정안 L233 문구) | 실제 12 팔 실행 (1저자 · hit2 또는 연구실 WSL) · 원장 상태 (메인 몫) · 게이트 단계 연결 (메인 몫) · 판정 규칙 · 문턱 · 팔 정의 (결정안 그대로 · 바꾸지 않음) |

## 1. 하는 일

1. 핀 4 파일 (드라이버 둘 · A-2C 러너 · 확인 스크립트 `check_k02_r1_rules.py`) sha256 대조 → 그 뒤에만 import.  등록 상수 (0.15 W · 1e-3 · 0.95) 가 확인 스크립트와 다르면 멈춤.
2. 100 걸음 교차 대조 (REF_S100 · A-2C 러너 함수 그대로) → 실패면 팔을 띄우지 않는다.
3. 12 팔 = `K02UL_{A,F}05_g{16,12}_s{101,202,303}` (κ 0.2 · µ 0.5 · g16 먼저) 를 핀 드라이버 `run_3b_arm(..., do_unload=True, limit_s=43200)` 로 직접 부른다 (CLI `RUN_3B` 는 7200 s 에서 끊김 · 결정안 §4).
4. 팔마다 원자료를 엄격하게 다시 읽는다 — trace.csv (ASCII · CRLF · 머리 18 열 · 칸 수 · step 연속 · phase 순서 · 숫자 꼴 · **모든 행 · 모든 수치 열 유한**) · result.json (44 키 · 엄격 JSON: NaN · Infinity · 중복 키 거부) · receipt.json (해시 · 행 수).  드라이버의 U4 (`nan < x` = 거짓) · smax (`max(x, nan)` = x) 가 NaN 을 삼키므로 판정은 다시 읽은 trace 로 하고, result.json 과 h_u · h_sep · e · U4 · 목표점 Φ 가 비트로 같아야 한다 (다르면 TECH).
5. 팔 상태 (위에서 먼저 걸리는 것) TECH → CENSORED_STROKE (0.15 W 안 미분리) → NEAR_CAP_MARGINAL (u = e/e_max > 0.95) → SEPARATED.
6. 시드 판정 = 확인 스크립트 `classify_r1` 그대로 + TECH 우선 · 묶음 = `bundle_r1` 그대로 + TECH 우선 (`K02UL_TECH` · 판정 없음).  한쪽 경계 표지 (`SY2R1-P301`): g16 한 팔 절단 + 상대 g16 팔 u ≤ 0.95 분리 = "엄밀 한쪽 경계" · 상대 g16 팔이 경계 (u > 0.95) = **"0.15 W 관측 기준 (양 팔 경계 / 절단)"** · 둘 다 판정 밖 보고.
7. 가압 신원 (옛 가압 기록과 가압 구간 대조): 같은 환경 (`--same-machine-as-a2c` + python · numpy · 스레드 변수 넷이 A-2C arm_meta 와 같음 + 팩 · 격자 · dt · v_wall 같음) 일 때만 차 ≠ 0 = TECH · 그 밖은 보고만.  환경 기록이 있는 옛 기록 = A-2C (g16 s202 · s303 넷) 뿐 · A-2 · A-2B 기록 팔은 늘 보고만.
8. 팔마다 `arm_receipt.json` (러너 · 핀 sha256 · 입력 지문 `spec_sha256` · 상태 · 사유 · 환경) → 끝에 `k02ul_summary.json` (팔 상태 · 시드 판정 · 묶음 · 표지 · 예측 P-UL-1–5 대조 = 보고만).
9. 재개 = 같은 명령.  끝난 팔은 영수증 + 원자료를 다시 판독해 영수증과 같을 때만 건너뛴다 (TECH 팔도 다시 돌리지 않음 · 다시 돌릴지 = 1저자).  끊긴 팔의 staging 은 지우지 않고 `_incomplete/` 로 옮긴 뒤 그 팔만 다시.

## 2. 돌리는 법 (1저자 · `<리포>` = 이 커밋이 있는 체크아웃 · `<작업 폴더>` = 리포 밖 새 폴더)

```bash
cd <리포>
python3 scripts/test_stepA2d_k02ul.py                  # 63/63 OK 기대 · 약 15 s · MPM 0 걸음
python3 scripts/run_stepA2d_k02ul.py --dry-run          # 팔 목록 · 명령만 (쓰기 0)
python3 scripts/run_stepA2d_k02ul.py --check-only       # 핀 · 12 팔 사양 · n_unload (팩 생성기만 · MPM 0 · 약 15 s)
nohup python3 -B scripts/run_stepA2d_k02ul.py --out <작업 폴더> --workers 12 > <작업 폴더>.log 2>&1 &
```

- 작업 폴더는 러너가 만든다.  로그는 **작업 폴더 밖** (`<작업 폴더>.log`) 에 둔다 — 러너는 작업 폴더 안의 모르는 항목을 보면 멈춘다.
- `--same-machine-as-a2c` = A-2C 를 돌린 기계에서 python · numpy 가 A-2C arm_meta (`--check-only` 가 찍음: python 3.14.4 · numpy 2.5.5 · 스레드 넷 1) 와 같을 때만 붙인다.  안 붙이면 가압 신원 차는 보고만 (§10 Q1 · Q2).
- 스레드 변수 넷 (OMP · OPENBLAS · MKL · NUMEXPR) 은 비어 있으면 러너가 1 로 둔다 · 셸에 다른 값이 있으면 `[STOP]`.
- 재개 = 같은 명령 그대로.  러너 · 핀이 바뀌면 (sha256 다름) 옛 작업 폴더로 재개 · 판정이 멈춘다 → 새 작업 폴더.
- 끝난 뒤 다시 판독만 (계산 0): `python3 scripts/run_stepA2d_k02ul.py --out <작업 폴더> --judge-only` → `k02ul_judge_only.json`.
- 종료 코드: 0 = 판정 끝 (화면 끝에 묶음 · 시드 셋 · 팔 상태 줄) · 2 = `[STOP] 사유` (판정 없음) · 핀 불일치 = import 때 traceback (rc 1).
- `--workers 0` = 한 프로세스에서 차례로 (시험 · 메모리 부족 때).
- ⚠ 운영 주의 (12-07 내부 독립 확인 `independent_check_20261207.md` · 원장 `K02R-P201` · `K02R-P301`):
  - **멈출 때는 프로세스 그룹 전체** — `kill -- -<PGID>` (`ps -o pgid= -p <메인 PID>` 로 PGID 확인).  메인만 끝내면 Python 3.14 (forkserver) 일꾼이 몇 시간 더 돌 수 있고, 그 상태로 곧바로 다시 시작하면 그 팔의 staging 을 `_incomplete/` 로 옮겨 런 하나를 버린다 → 다시 시작 전 `pgrep -f run_stepA2d_k02ul` 이 비었는지 본다.
  - 실행 중 그 체크아웃에서 `git pull` · checkout 하지 않는다 (팔 끝에 옛 기록을 다시 읽는다 → 바뀌면 RUNNER_ERROR).
  - `python3 -B` 로 띄운다 (리포 안 `__pycache__` 쓰기 0).
  - 묶음이 `K02UL_TECH` 이면 요약 `status` 가 `JUDGED` 여도 판정 없음 · 시드 줄 = 참고값.

## 3. 나오는 것 (`<작업 폴더>`)

| 항목 | 내용 |
|---|---|
| `_crosscheck_K02_F00_100/` | 100 걸음 교차 대조 (A-2C 러너 함수가 쓰는 꼴 그대로) |
| `K02UL_<팔>/` × 12 | `trace.csv` · `result.json` · `receipt.json` (핀 드라이버) + `arm_receipt.json` (러너) |
| `k02ul_summary.json` | `status` = `JUDGED` (팔 상태 · 시드 판정 · 묶음 · flags · predictions_check · 환경 · 핀) 또는 `RUNNER_ERROR` (판정 없음) |
| `.k02ul.lock` | 단일 작성자 잠금 |
| `_incomplete/` | 끊긴 staging 보존 (있을 때만) |
| `k02ul_judge_only.json` | `--judge-only` 때만 |

결과 전 기대 = 결정안 §3 P-UL-1–5 (러너는 대조를 보고만 · 판정 아님).  s101 은 이 행정으로 결과 전에 미정이 유력 · 묶음 `K02UL_UNDET` 유력 (결정안 §3 "이 런이 가를 수 있는 것").

## 4. 돌려받는 법

```bash
cd <작업 폴더>/..
tar czf k02ul_receipts.tgz --exclude='trace.csv' <작업 폴더 이름> <작업 폴더 이름>.log   # 작음 · 먼저 보냄
tar czf k02ul_full.tgz <작업 폴더 이름>                                                 # trace 포함
sha256sum k02ul_receipts.tgz k02ul_full.tgz > k02ul_tgz.sha256
```

- 리포에는 요약 JSON · 영수증만 (결정안 §4 · A-2C 와 같이) · trace tar 는 리포에 넣지 않는다.  로그에 경로가 찍혔으면 반입 때 가린다.
- trace.csv 합 ≈ 140 MB (압축 전) [추정 = 행 수 약 39 만 × 행당 약 360 B].

## 5. 시간 [추정]

| 팔 | 걸음 (옛 가압 + n_unload) | 걸음당 | 팔당 |
|---|---|---|---|
| g16 × 6 | 35,512–38,863 | 0.246–0.254 s (A-2C K02 A05 · F05 g16 result.json 의 elapsed_s ÷ steps_done · hit2 · 결정안 §3 = 10 동시) | 2.4–2.7 h |
| g12 × 6 | 27,197–28,976 | 0.129–0.172 s (결정안 §3 · A-2B · A-2 잔여 6 팔 · 기계 [미확인]) | 1.0–1.4 h |

- 12 동시 (CPU 20) 벽시계 ≈ g16 팔 길이 2.4–2.7 h + 교차 대조 · 판독 몇 분 ≈ 2.5–3 h [추정 · 결정안 §3 "≈ 3 h" · limit_s 12 h 의 1/4 아래].  RAM ≈ 0.12–0.14 GB/팔 (결정안 §3 · A-2C g16 실측) → 12 팔 ≈ 1.7 GB [추정].
- 가정: 탈압 걸음당 시간 = 가압과 같음 · 기계 부하가 A-2C 와 비슷함.  A-2 첫 팔들 g12 는 0.038–0.043 s/걸음 (A-2 요약 elapsed_s · 기계 [미확인]) — 빠른 기계면 더 짧다.
- 사전 점검 (`--check-only` · 이 컨테이너): 12 팔 사양 OK · grid g16 239–242 · g12 179–182 · n_unload g16 17,571–17,791 · g12 13,160–13,380 · P 파 왕복 / 행정 5.22–5.38 % · 옛 기록 = A-2 (s101 넷 · g12 s202 둘) · A-2B (g12 s303 둘) · A-2C (g16 s202 · s303 넷) (`evidence/check_only.txt`).

## 6. 시험 (고치기 전 → 뒤)

| 판 | 결과 | 파일 |
|---|---|---|
| 러너 없음 (시험 먼저 커밋의 시험 61) | `ModuleNotFoundError: run_stepA2d_k02ul` | `evidence/before_runner_absent.txt` |
| 고치기 전 판 `K02UL_TEST_IMPL=baseline_r1_check` (드라이버 result.json + 확인 스크립트 tech_r1 · classify_r1 · bundle_r1) · 시험 먼저 커밋의 시험 61 | failures 73 (부분 시험 포함) · skipped 23 (러너 전용) | `evidence/before_baseline_r1_check.txt` |
| 같은 고치기 전 판 · 최종 시험 63 | failures 77 · skipped 24 | `evidence/after_baseline_final_tests.txt` |
| 러너 (sha256 `8e76d323…`) · 최종 시험 63 | **63/63 OK** (14.7 s) | `evidence/after_runner.txt` |
| 변이 17 (보호 하나씩 깨고 지목 시험 실행 · 원본 되돌림 확인) | **17/17 잡음** (러너 sha256 전후 `8e76d323…` 같음) | `evidence/mutation.txt` |

- 고치기 전 판의 T4_nan_ptop: *"UNLOAD p_top NaN 이 조용히 통과: state=NEAR_CAP_MARGINAL reasons=[]"* (끝 · 가운데 둘 다) — `SY2R1-P201` 이 옳은 이유로 실패.
- 시험 묶음: A 핀 3 · B 팔 상태 5 (문턱 칼날 포함) · C TECH 21 (NaN · inf · 숫자 아닌 칸 21 꼴 · 구조 결함 14 꼴 · 비트 대조 · 해시 · 엄격 JSON 14 꼴 · 드라이버 예외 · 멈춤 재생) · D 시드 7 (CE-1a/b · CE-2a–e · CE-4 · 81 상태 · P301 6 꼴 · TECH 우선) · E 묶음 3 · F 가압 신원 6 · G 러너 흐름 17 (끝-끝 · 일꾼 풀 = 차례 실행과 같음 · 재개 · 손댄 기록 거부 · staging 보존 · 교차 대조 실패 · 스레드 · 판정 전용 · dry-run 쓰기 0 · 리포 안 작업 폴더 거부 · 남의 작업 폴더 거부) · H 실제 사양 1.
- 합성 팔은 핀 드라이버 `run_3b_arm` 진짜 코드 (trace · result · receipt · smax · U4) 를 그대로 돌리고 물리만 각본 상태로 바꾼다 (MPM 0 걸음).
- pyflakes 0 (러너 · 시험).

## 7. 결정안 L233 고침 (`SY2R1-P302`)

- 결정안 §7 L233 의 "1저자 확인 대상" 을 `[정정 12-07 · SY2R1-P302]` 1저자 12-07 확인 = 건다 (§3 처분 끝 줄 · §7 끝 줄 ②) 로 고침.  옛 문구 = r1 (`c22c576cd`) 의 확인 전 표기 · `6d82ce4eb` 가 §3 처분 줄만 고치고 남긴 것.  판정 규칙 · 문턱 · 팔 정의 무변경 · 줄 수 236 그대로.
- agy 재확인 스크립트 다시 실행 = 차이 한 줄 (`P3-02 stale L233=True` → `False`) · 나머지 같음 (`evidence/agy_verify_after_doc_fix.txt`).  확인 스크립트 출력 = 커밋된 출력과 바이트 같음.

## 8. 한계 · 미확인

- 실제 12 팔은 돌리지 않았다 (합성 · 작은 모의만).  실제 탈압 궤적 · 시간 한도 도달 · 디스크 부족은 시험 밖.
- ⚠ 사고 (기록): 변이 시험 중 한 번, 옛 판 G14 시험이 막지 못해 이 컨테이너에서 실제 러너가 약 10 분 돌았다 (일꾼 12 · 교차 대조 REF_S100 통과 [관찰 · 차 값 기록 안 함] · 작업 트리 안 시험 폴더에 staging 생성).  내 자식 프로세스만 하나씩 끝내고 그 폴더를 지웠다 · 판정 · 기록에 쓰지 않음.  그 뒤 시험에 실제 실행 함수를 부르면 실패하는 가드 (`no_real_run` · G13 · G14) 를 넣고 변이 17 을 다시 돌림 (실제 실행 0).
- 결정안 §4 "같은 환경 (A2C 기록 Python 3.12.3 · numpy 2.5.2)" ↔ A-2C arm_meta 19/19 = python 3.14.4 · numpy 2.5.5.  3.12.3 · 2.5.2 는 `docs/reviews/agy_master_handoff_20261206/results_summaries/stepA2c_offline_analysis.json` (오프라인 판독 환경) 의 값이다.  러너는 arm_meta (팔을 돌린 환경) 를 기준으로 삼는다 (결정안은 안 고침 · 질문).  → [12-07 · 사실 정정] 결정안 L179 에 정정 표지 (메인 · 줄 수 그대로 · agy 재확인 스크립트 출력 = 기록과 같음) · 기준 = arm_meta (§10 Q1 · 1저자 12-07 권고대로).
- A-2 요약의 일부 값은 반올림 (예: F05 g16 s101 `phi_m_at_target` 0.851236946591) — A-2 기록은 환경 미상이라 가압 신원 차는 어차피 보고만.
- 한쪽 경계 · 예측 P-UL-1–5 대조 = 판정 밖 보고.  잠금 2 표지 = 1저자 12-07 해석 (경계로 미정인 시드도 셈 · s101 미정이면 건다) 그대로.
- 원장 (`SY2R1-P201` · `P301` · `P302`) 갱신 · 게이트 단계 연결 = 메인 몫.

## 9. 증거 (`evidence/` · 경로는 `<리포>` 로 가림)

`before_runner_absent.txt` · `before_baseline_r1_check.txt` (시험 먼저 커밋) · `after_baseline_final_tests.txt` · `after_runner.txt` · `mutation.txt` · `check_only.txt` · `dry_run.txt` · `agy_verify_after_doc_fix.txt`.

## 10. 1저자가 정할 것

| # | 질문 | 권고 |
|---|---|---|
| Q1 | 가압 신원의 "같은 환경" 기준 — 결정안 §4 의 3.12.3 · 2.5.2 (오프라인 판독 환경) 와 A-2C arm_meta 3.14.4 · 2.5.5 (팔을 돌린 환경) 가운데 | arm_meta (러너 그대로) · 결정안 §4 문장은 메인이 정정 표지 |
| Q2 | 기계 · 플래그 | hit2 · `--workers 12` · python · numpy 가 arm_meta 와 같으면 `--same-machine-as-a2c` (P-UL-2 채점) · 다르면 플래그 없이 (보고만) · 두 기계에 섞어 돌리지 않음 (결정안 §4) |
| Q3 | 새 시험 (63 · 약 15 s) 을 게이트 단계로 | 넣는다 (메인 몫) |

✅ 1저자 12-07 *"권고대로"* = Q1 arm_meta 기준 · Q2 hit2 · `--workers 12` · python · numpy 가 arm_meta (3.14.4 · 2.5.5) 와 같으면 `--same-machine-as-a2c` (다르면 빼고 보고만) · Q3 게이트 단계 = 본 세션 복귀 때 넣음.
