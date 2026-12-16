# 코팅 3B-0 r3 도구 v2 — 시험 먼저 적색 기록 (2026-12-16 · DEVELOPMENT_DATA_ONLY · 판정 아님)

- 근거: 두 창 대조표 `docs/reviews/rebuttal_compare_coat3b0r3_tool_20261216.md` (묶음 ID `R3T-…`) · 계획 `docs/reviews/coating_stage3b0_r3_tool_v2_plan_20261216.md` (1저자 12-16 Q1–Q6 권고대로).
- 이 기록은 **시험 파일만 바꾼 커밋** (도구 · 생성기 · 실행기 · 블록 · 등록 0 줄) 에서 옛 도구 v1 으로 새 시험을 돌린 결과다.  v1 지문: 도구 sha256 `561f5b621bec…` · 실행기 sha256 `7153523f3559…` · 생성기 sha256 `298fa65ab30b…`.
- 환경: Python 3.11.18 · NumPy 2.4.6 · 수치 스레드 1 · `PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 USER=reviewer` · 서버 접속 0 · 실제 제출 0 (가짜 `sinfo` · `squeue` · `sacct` · `sbatch` 만).
- **test_51 · test_51b 는 이 적색 실행에서 뺐다** (1저자 Q1 — 고치기 전 test_51 은 지금도 돌리지 않음 · s404 이력을 늘리지 않음).  이 커밋의 새 test_51 은 s404 팔을 무적분 대역으로만 돌리고 test_51b 는 R7 (s202) · R8 (s101) 만 짧게 적분하지만, 적색 실행에서는 둘 다 돌리지 않았다.

명령 (리포 루트):

```bash
S3R3_SKIP_HEAVY=1 python3 -W default -m unittest -v -k test_0 -k test_1 -k test_2 -k test_3 -k test_4 -k test_50 -k test_52 \
  -k test_53 -k test_54 -k test_55 -k test_56 -k test_57 -k test_58 -k test_59 -k test_6 scripts.test_coating_mpm_stage3b0_r3
```

결과: **67 개 돌림** (전체 69 − test_51 · test_51b) · 통과 53 · 건너뜀 1 (무거운 test_39) · **실패 시험 함수 13 개 (하위 실패 76 건)** · 오류 (import · 형) 0 · 67 s.

| 시험 | 묶음 | 하위 실패 | 옛 도구에서 실패한 이유 (기대 ↔ 실제) |
|---|---|---:|---|
| test_53 | R3T-P101 | 11 | DWELL 평균 밖 NaN 에도 P_dwell 1 ULP · 999 편집이 TECH_ARM · 한 단계 NaN 이 다른 단계 합 · 횟수 편집을 TECH_ARM 으로 · PINCH NaN 이 `P_bar_W` 키 없음 · 문자열 · 부울을 TECH_ARM 으로 · 상위 키 묶기 (`blade_projection_diag` · `adhesion`) 가 다른 하위 경로 훼손을 TECH_ARM 으로 (기대 모두 TECH_TOOL) |
| test_54 | R3T-P102 | 11 | `n_viol_b` −1 = OK · 1e310 · 호출 수 + 1 = FAIL · `memory_errors` −1 = TECH_RESOURCE · 잘림 수 −1 · 1 (상한 미도달) · 최대 위치 null = OK · 상한 도달 뒤 보존 + 잘림 ≠ 단계 횟수도 OK · 9 팔 묶음 PASS (기대 TECH_TOOL · TECH_HOLD) |
| test_55 | R3T-P103 · P205 | 5 | 프레임 읽기 MemoryError · ArithmeticError 의 카운터 0 · 보조 KE MemoryError 가 TECH_TOOL · 0 걸음 TIME_LIMIT 연기가 TECH_TOOL (기대 카운터 1 · TECH_RESOURCE) |
| test_56 | R3T-P104 | 1 | 원판 0 의 유한 무효 입력 + 원판 6 NaN = TECH_ARM (기대 TECH_TOOL) |
| test_57 | R3T-P105 | 8 | 원인만 있는 실행 기록 · 다른 팔 기록 = TECH_RESOURCE · 회복 뒤 PASS · 실행 기록 표지 · 열쇠 · 도구 SHA · 양쪽 핀 · NORMAL + 예외 = PASS (기대 TECH_TOOL · TECH_HOLD) |
| test_58 | R3T-P106 | 6 | kind · 환경 열쇠를 지운 반복 = FAIL · 영수증 없는 같은 코어 예외 둘 = TECH_ARM · 정제 전 기록 삭제 · 실행 기록 예외 종류만 다름 = FAIL · 열쇠 None 두 번 = FAIL |
| test_59 | R3T-P107 | 7 | 시도 2 단독 · 3 단독 · 빈 시도 1 + 시도 2 · 한 팔 환경 교체 = PASS · 승인 아홉 팔 교체 = TECH · 옛 핀 FAIL + 새 핀 OK = OK · 새 핀 다음 시도 3 을 실행기가 거부 |
| test_60 | R3T-P108 · P302 | 11 | 32 GB 기록 → 1 GB · 1 워커 기록 · 2 걸음 기록 · RSS 4 GB 기록으로 시작 = 제출 · 시드 404 · 다른 등록명 = LAUNCH_OK · 잡 번호 `999123;clusterx` 그대로 · `-I` 없는 드라이버 호출 · rerun 이 qos 검사 없이 제출 (뒤 하위 둘은 그 제출이 남긴 상태 때문에 함께 실패) |
| test_61 | R3T-P109 | 3 | 회계 rc 1 + TIMEOUT 출력 · 서로 다른 두 줄 = 기록 · 같은 잡의 모순 줄 = TECH_RESOURCE |
| test_62 | R3T-P110 · P204 | 4 | 미등록 폴더 묶음이 복원 뒤 PASS · TECH 요약 + 비교 칸이 검증 통과 (두 창 꼴) · OOM 무영수증 시도 1 + 시도 2 OK 정식 묶음 거부 |
| test_64 | R3T-P112 | 5 | `min_j_bn` · `min_am_jn_node` · `_raw` · 둘 다 지우기 = FAIL · 9 팔 = HOLD (기대 TECH_TOOL · TECH_HOLD) |
| test_65 | R3T-P113 | 3 | R7 · R3 조기 이탈 · R3 결정론적 L FAIL 뒤 사유에 `GATE_FAIL_NEG` · `GATE_FAIL_C` 가 더 붙음 |
| test_67 | R3T-P201 | 1 | 코드 묶음에 재생 기준 (r2 R7 · C-0 R8 영수증) 이 없음 |

- **v1 에서 통과한 새 시험 셋** (도구 결함 시험이 아님): test_63 (s404 지킴 — 이 커밋에서 test_51 을 함께 바꿔 시험 묶음 성질이 바로 섬) · test_66 (잠긴 코어 독립 목록 = 도구의 15 개와 같음) · test_68 (변이 잡기 — S9 네 쌍 · S10 · 재생 승격 · NEG · 비영 경로).
- **바꾼 옛 시험** (모두 v1 에서 통과): test_11 (측정된 예외 `ValueError` · 첫 모듈 `scripts/dem_suyoung_sf2d_dev.py` 를 고정하고 독립 목록으로 대조 — 기대를 좁힘) · test_22 (합성 시도에 완전한 identity · 환경 열쇠를 줌 — v2 의 반복 FAIL 증거 요건 · 기대값 그대로) · test_42 (`extractall(filter="data")` 명시 · R3T-P301) · test_51 → 무적분 대역 9 팔 + test_51b (s202 · s101 만 실제 짧은 적분) · 시험 머리 docstring 정정 표지 (R3T-P111 · SELF-246 · 원문 유지).

## 2 차 시험 먼저 — v2 가 더하는 검사 표면 (test_69 · test_70)

- 이유: 1 차 시험 (test_53 – test_68) 은 두 창의 반례를 시험으로 옮긴 것이다.  v2 구현이 더하는 검사 (아홉 팔 환경 교체 실행기 명령 `rerun-env` · 평가기 지킴 · 영수증 · 실행 기록 꼴 · 핀 순서 · `--verify-out` · `--run` 시도 번호 · probe 결속 · 회계 미지 상태 · 잡 번호 · 생성기 `-I` lint) 마다 그 검사를 지우는 변이가 잡히도록 (R3T-P202 · 변이 4 회차) 구현 커밋보다 먼저 시험을 더했다.
- 이 커밋도 **시험 파일만** 바꾼다 (도구 · 생성기 · 실행기 · 블록 0 줄).  실행 = v1 도구 (`561f5b621bec…`) 로 test_69 · test_70 만 · 실제 적분 0 (`--run` 을 부르는 하위 시험 둘은 동결 코어 대역 `_fake_core_factory` + 워커 1 · s404 지킴 설치됨) · 가짜 Slurm 만.

명령: `S3R3_SKIP_HEAVY=1 python3 -W default -m unittest -v -k test_69 -k test_70 scripts.test_coating_mpm_stage3b0_r3`

결과: **2 개 돌림 · 하위 실패 26 + 오류 1 = 27** · 4.8 s.  옳은 이유:

| 시험 · 하위 | v1 실제 | 기대 (v2) |
|---|---|---|
| 69 `rerun-env` 허용 | 실행기에 명령 없음 (Usage · rc 2) | rc 0 · 제출 1 · `--arms all --attempt 2 --env-change-reason …` |
| 69 `--env-change-check` PASS 묶음 · 같은 소프트웨어 열쇠 | rc 0 (핀 안 횟수만 봄) | rc 2 |
| 69 `--run --env-change-reason` PASS 묶음 | rc 0 · 시도 2 폴더 생성 (대역 코어) | rc 2 · 폴더 0 |
| 69 첫 판 FAIL 뒤 환경 교체 | TECH_TOOL · TECH_HOLD (`RERUN_WITHOUT_TECH`) | FAIL · HOLD (첫 판 FAIL 유지) |
| 70 영수증 파일 목록에 도구 없음 · 영수증 열쇠 ≠ 자기 환경 기록 · 잘림 수 −1 · 보조 호출 실패 기록 (오류 수 0) · 실행 기록 잉여 칸 · 잡 번호 `12a` · 사유 `two words` · 핀이 엇갈린 블록 | OK | TECH_TOOL |
| 70 단계 걸음 0 기록 · 코어 하중 NaN + 관측 문자열 · 영수증 없는 후처리 파생 주장 | TECH_ARM | TECH_TOOL |
| 70 오류 수 10⁹ | TECH_RESOURCE | TECH_TOOL |
| 70 영수증이 증명 못 하는 옛 핀 · OK 뒤 새 핀 | OK · PASS | TECH_TOOL · TECH_HOLD |
| 70 증명된 옛 핀 TECH_TOOL 뒤 고친 핀 첫 실행 | 재시도 거부 | 허용 · 시도 2 |
| 70 `--verify-out` 옛 핀 TOOL → 고친 핀 OK | rc 2 (옛 시도도 검사) | rc 0 (옛 핀 = 이력) |
| 70 `--run --attempt 2` (첫 폴더 없음) | rc 0 · 폴더 생성 (대역 코어) | rc 2 · 폴더 0 |
| 70 `read_probe(workers=…)` | TypeError (결속 인자 없음) | 기록 ≠ 호출 값 → FAIL |
| 70 `--check` 잠긴 코어 목록 변조 | rc 0 | rc 2 · `locked_core_list` |
| 70 생성기 lint `-I` 없는 호출 | 오류 없음 | "isolated" 오류 |
| 70 회계 `WEIRD_STATE` | 기록됨 | 기록 안 함 |
| 70 `sbatch` 비숫자 답 | rc 0 · `jobid.txt` = `Submitted` | rc 2 · 파일 없음 |

- **v1 에서 통과한 하위 (지킴 · 반례 아님)**: 69 확인 인자 셋 · 한 단어 사유 (v1 = Usage rc 2) · 폴더당 한 번 · TECH 묶음 허용 · 두 번째 실행이 이미 있으면 거부 · 다른 핀의 시도 2 · 같은 소프트웨어 열쇠 두 번 (v1 도 TECH) / 70 다른 소프트웨어 환경의 단독 FAIL 유지 (v1 도 FAIL · HOLD).
- 시험 고침 하나: 70 의 실행기 하위 둘을 처음엔 한 임시 폴더에서 이어 돌려, v1 에서 앞 하위가 실패하면 남은 `jobid.txt` 때문에 뒤 하위가 다른 이유 (한 폴더 한 발사) 로 실패했다 → 하위마다 새 폴더 (위 표 = 고친 뒤 다시 돌린 결과).
