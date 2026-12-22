# 코팅 3B-0 r3 도구 v2.9 — 고침 기록 (2026-12-22 · DEVELOPMENT_DATA_ONLY · 판정 아님 · 등록 런 0)

- 범위 = 두 창 판정 COAT3B0R3-TOOL-V28-1222 (Codex `docs/reviews/codex_review_coat3b0r3_tool_v28_20261222.md` · Antigravity `docs/reviews/agy_review_coat3b0r3_tool_v28_20261222.md`) 의 새 지적 열둘.  계획 `docs/reviews/coating_r3_v29_fix_plan_20261222.md` (1저자 12-22 *"둘 다 권고대로"*).
- 표지 그대로: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2` · r2 `3B0_R2_HOLD`.  이 기록은 발사 권한이 아니다.
- 커밋: 시험 먼저 `959bdefbf` → 도구 · 실행기 · 블록 · 보충 `0c1e11ec4`.  서버 접속 0 · 실제 제출 0 (가짜 Slurm) · **s404 적분 0**.
- 바꾸지 않은 것: 등록 본문 (`e75a0ef7…`) · 보충 v25 · 동결 자산 17 · 팔 · 시드 · dt · 걸음 · 문턱 · 판정 이름 · 판정 계산 · 관측기 · 감싸개.

## 1. 지적 → 고침 → 시험

| 원장 | 고침 | 자리 | 시험 |
|---|---|---|---|
| `R3V8C-P101` (실행기) 겹친 같은 명령 · 답을 잃은 제출 | 제출은 한 번에 하나 (`mkdir` 자물쇠) · 제출마다 고유한 잡 이름 · `sbatch` 가 번호를 주지 않으면 대기열에 그 이름을 물어 번호를 적거나 자물쇠를 푼다 (끊긴 명령도 끝나면서 묻는다) · 물을 수 없으면 자물쇠를 남기고 `release` 가 나중에 묻는다 | 실행기 `take_submission` · `send_submission` · `settle_submission` · `do_release` | test_155 · 156 |
| `R3V8C-P101` (도구) 남의 끝난 결과를 지움 | 시도 폴더를 만든 일꾼만 그 폴더 · 해시 파일을 지운다 · 예약 파일은 일꾼마다 다른 이름 | 도구 `_run_one_worker` · `_undo_start` | test_157 (저장 동작마다 · 네 가지 실패) |
| `R3V8C-P102` · `R3V8A-P203` 빈 시도가 묶음에서 사라짐 | 기록 없는 시도는 `no_record.txt` 와 함께 묶는다 · 묶기 전에 시도 목록을 원본과 견준다 · 등록 밖 폴더가 있으면 거부 | 도구 `make_bundle` | test_158 |
| `R3V8C-P103` · `R3V8A-P101` 훼손된 다른 팔 기록으로 첫 실행 | 모든 시도가 온전할 때만 (해시 · 실행 기록 · 핀 · 환경) · 등록 밖 폴더가 있으면 거부 | 도구 `_record_whole` · `first_run_refusal` | test_159 |
| `R3V8C-P201` float 가 담지 못하는 수 | 읽을 때 거부 = 읽을 수 없는 기록 (64 비트를 넘는 정수도) | 도구 `_json_float` · `_json_int` | test_160 |
| `R3V8C-P202` status 가 저장 실패를 숨김 | 새 회차도 못 놓고 옛 파일도 못 치우면 파일을 비우고 status rc 2 | 실행기 `accounting_round_end` · `do_status` | test_161 |
| `R3V8A-P102` 재현 스크립트가 Python 3.14 에서 진짜 팔을 시작 | 대역 안의 일꾼 묶음은 늘 `fork` 로 (시험 도우미 · 공격 스크립트 공용 로더) | 시험 `_v27_arm` · `docs/reviews/coating_stage3b0_r3_run_20261216/v27/preattack_20261222/cx/common.py` | test_163 · 3.14.6 에서 a4 = 4 초 · 출력 같음 |
| `R3V8A-P201` 훼손된 기록의 회계가 앞 시도에 번짐 | 해시가 맞는 기록의 회계만 앞 시도에 쓴다 | 도구 `load_out` | test_162 |
| `R3V8A-P202` 잘린 요약에서 `--verify-out` 이 예외로 끝남 | `summary_unreadable:<꼴>` 로 말한다 | 도구 `main` | test_162 |
| `R3V8A-P301` 거부 줄의 `(rc=0)` | 평가기의 끝 코드를 적는다 | 실행기 `do_rerun` | test_156 |
| `R3V8C-P301` · 두 창 Q4 문안 | 보충 v27 §2 · §3 · §4 의 3 · 6 · 8 을 도구가 하는 만큼으로 좁힘 | 보충 v27 | 글 |

## 2. 돌린 것

| 무엇 | 결과 |
|---|---|
| 가벼운 묶음 164 (155 + 새 9) — Python 3.10.20 · NumPy 1.26.4 / 3.14.6 · NumPy 2.5.5 (기본 시작 방식 `forkserver`) | 둘 다 통과 (건너뜀 1 = 무거운 test_39) · `evidence/test_runs_v29.txt` |
| 새 시험 아홉을 옛 도구 · 실행기에 | 아홉 모두 실패 (같은 파일) |
| Codex 탐침 셋 | A · B · D = 막힘 · C (같은 시도의 두 번째 잡을 손으로 놓음) = 끝난 결과 그대로 · E · 1e400 = 정해진 답 · status = rc 2 (`evidence/codex_*_on_v29.txt`) |
| Antigravity 탐침 (3.14.6) | P101 일곱 상태 모두 거부 · 마지막 P201 줄에서 스크립트가 멈춤 — 교체 자격이 없어 옛 실행 칸이 나오지 않기 때문 (`evidence/agy_verify_on_v29.txt`) |
| 운영자 무작위 걸음 25 × 25 (v2.8 스크립트 그대로) | 어긋남 0 · 센 값도 같음 |
| 옛 공격 반례 13 | 9 바이트 같음 · a3 · a16 = 거부 줄의 rc 숫자 · a9 = status rc 2 (뜻한 변화) · a14 = 기계 정보 해시 |
| 생성기 `--check` | `CHECK_OK r3_block.txt md5=971266ba5057ba9f62e13858b4c7d582 pins=20` |

- 무거운 test_39 는 돌리지 않았다 (관측기 · 감싸개 · 코어 호출 무변경).

## 3. 한계

- 번호를 잃은 제출이 **대기열에서도 이미 사라졌으면** `release` 는 '그런 잡 없음' 으로 읽는다.  그 잡이 돌았으면 시도 폴더가 남아 평가기가 막고, 돌다 끊겼으면 그 잡의 끝 상태를 아무도 묻지 않아 팔이 닫힌다 → 1저자.
- 자물쇠는 이 실행 폴더 하나의 것이다.  명령이 다른 접속 노드에서 아직 도는지는 `release` 가 알 수 없다 (같은 노드면 거부한다).
- 부분 묶음은 등록 밖 폴더가 있으면 만들지 않는다 — 그 폴더를 밖으로 옮긴 뒤 다시 한다.
- v2.8 기록 §5 의 나머지 한계는 그대로다.  서버의 실제 `sacct` · `squeue -n` 답 꼴 = [미확인].
