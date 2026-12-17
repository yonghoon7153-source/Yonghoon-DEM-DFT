# 코팅 r3 도구 v2.3 — 세션 직접 검증 (12-17 · 개발 자료 · 판정 아님)

- **누가**: 본 세션 (서브 세션 · 고친 조수의 숫자를 다시 잼 · 독립 리뷰 아님 · Codex 아님).
- **대상**: 고친 조수의 임시 가지 세 커밋 (`cf83d9398` · `59b2e2be2` · `bd8826883` · 바탕 `2c36dde3c`) → 본 가지 cherry-pick -x `b610834ef` (시험 먼저) · `c473c8820` (고침) · `117be3532` (README §15 · 증거 · 변이 8 회차).  patch-id 3/3 같음.
- **바뀐 파일 범위**: 도구 · 시험 · 이 폴더 (`docs/reviews/coating_stage3b0_r3_run_20261216/`) 뿐.  원장 · 진행 기록 · CLAUDE.md · 등록 초안 · 생성기 = 0 줄.
- **환경**: 이 컨테이너 Python 3.13.18 · NumPy 2.5.3 · 한 번에 한 프로세스 · 수치 스레드 1 · `python3 -B` · 서버 접속 0 · 실제 제출 0 · 신호는 모두 프로세스 안 raise (OS 신호 0).

## 1. 지문 (본 가지 HEAD = 조수 HEAD · sha256)

| 파일 | v2.3 |
|---|---|
| 도구 `scripts/coating_mpm_stage3b0_r3.py` | `376d6dc41c1770914a0709ea052033e43dd47ab347fd55fd91f0c019f3c726a3` |
| 시험 `scripts/test_coating_mpm_stage3b0_r3.py` (95 개) | `87742af0965843c3e5732260cc4de3abfd7164e27d6f46026b888942728e4423` |
| 실행기 `r3_run.sh` | `aba6c31d573b…` · md5 `e44ec1fefeee7e0d5472b6cbc3f0733a` |
| 블록 `r3_block.txt` | `cd3b9881d2ab7fb7095af750010ef7b8988c53b75cdeb5dad577fe5edec60f73` |
| 변이 하네스 `docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py` | `13ac23fcb688…` |

- 실행기 · 블록의 v2.2 대비 차이 = 드라이버 핀 줄 (둘 다) + 블록의 실행기 md5 게이트 줄뿐 (`git diff 2c36dde3c`).

## 2. 다시 잰 것

| 확인 | 방법 | 결과 |
|---|---|---|
| `--plan` · `--check` | 본 가지 트리에서 | rc 0 · 3,067 B `de21184e…` · 3,437 B `54ef8bb3…` · stderr 0 B = v2.2 와 바이트 같음 |
| 생성기 `scripts/make_coating_stage3b0_r3_block.py --check` | 본 가지 트리에서 | `CHECK_OK r3_block.txt md5=e44ec1fe… pins=20` · rc 0 |
| 동결 · 의존 16 + 등록 초안 | `2c36dde3c` · HEAD · 작업 파일의 git blob | **17 / 17 같음** · 그 사이 diff 0 |
| 반례 하네스 13 개 × 두 판 (v2.2 = `2c36dde3c` · v2.3 = `bd8826883` (임시 가지 · paths.txt 12 경로 blob = 본 가지 `117be3532` 와 같음 · 12-17 재확인 RC3-04 대응) 를 `git archive` 로 새로 푼 사본 · 스크립트 = `v22/recheck_20261217/scripts/` 와 바이트 같음) | `RC_VER=v22\|v23` | 26 / 26 rc 0 · stderr 0 B · v2.3 출력 13 = 조수 `v23/recheck_rerun/out/` 과 바이트 같음 · v2.2 출력 13 = 조수 사본 출력과 같음 |
| v2.2 ↔ v2.3 바뀐 출력 줄 | `diff` | `cx_v22_chain` 4 · `cx_v22_smoke` 7 · `cx_v22_rc01_suite` 3 · `cx_v22_env2` 1 (VER 줄) · 나머지 9 개 0 = 조수 표와 같음 |
| P201 이 v2.1 판정으로 돌아왔나 | v2.3 출력 ↔ 앞선 세션 재현의 v2.1 출력 (`cx_v22_smoke` · `cx_v22_rc01_suite`) | VER 줄 빼고 바이트 같음 (R7 = TECH_RESOURCE · `RERUN_ONCE`) |
| P202 | `cx_v22_chain` C1 · C2 | ATTACHED 원판 0 의 `separation_ke` → TECH_TOOL `RETURN_RECORD_AT_UNSEPARATED_DISK_LEAF` · `separation_time` → `RETURN_RECORD_AT_FINITE_ONLY_LEAF` · C2 묶음 `3B0_R3_HOLD` rc 0 → `3B0_R3_TECH_HOLD` (`--verify-out` rc 2) |
| 가벼운 시험 (v2.3 사본 · `S3R3_SKIP_HEAVY=1`) | `python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3` | 95 돌림 · OK · 건너뜀 1 (test_39) · 67.5 s |
| 새 시험이 옛 도구에서 옳게 실패하나 (v2.2 사본 + v2.3 시험 파일) | 같은 명령 | 95 돌림 · **실패 24** (test_89 8 · test_90 4 · test_91 2 · test_92 9 · test_93 1) · 건너뜀 1 = 조수의 "최종 시험 파일을 v2.2 에서 돌리면 하위 실패 24" 와 같음 · test_94 는 v2.2 에서도 통과 (P301 = 시험 공백 · 도구 동작은 맞았음) |
| 변이 8 회차 (v2.3 사본 · 빈 scratch `--dest`) | `docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py` | 기준선 76 시험 rc 0 · **243 중 242 잡힘 · 살아남음 Z13 · 적용 안 됨 0** · 243 줄 모두 (id · 결과 · rc · 맡은 시험) 가 `docs/reviews/coating_stage3b0_r3_run_20261216/mutation/mutation_results_round8_20261217.jsonl` 과 같음 |

## 3. 하지 않은 것 · [미확인]

- 무거운 test_39 · 동결 r2 회귀 시험 = 안 돌림 (조수도 안 돌림 · README §15-5 8).
- 실제 OS 신호 재현 = 안 함 (P201 면제 · 핀치 목록 끊김 둘 다 프로세스 안 raise 로만 확인).
- 이 기록은 고친 조수의 숫자를 다시 잰 것이다.  면제의 경계 · 새 결함 여부의 독립 판단 = 다음 단계 (독립 짧은 재확인 → Codex 한 창).
