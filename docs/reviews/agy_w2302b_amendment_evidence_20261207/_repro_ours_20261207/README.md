# 우리 트리 재현 — agy 독립 반박 W23B-1207 (12-07)

- 트리 = 작업 가지 `6be75e610` + 이 판정 반입 (git am · stable patch-id `8e3a443a71c81e0671150b4a53f0c64eebc36b9b` = ZIP 의 `PATCH_ID.txt` 와 같음 · 들어온 파일 5 = ZIP 사본과 바이트 같음 5/5).
- 리뷰 핀 `6c624b3ae` ↔ 이 트리의 `scripts/` 차이 = 새 파일 둘 (`run_stepA2d_k02ul.py` · `test_stepA2d_k02ul.py` · 수영 K02 러너) 뿐 — 팩 · 시험 · 대역은 같다.  Python 3.11.18 · 리포 밖 빈 작업 디렉터리 · `TMPDIR` = 리포 밖 폴더 (돌린 뒤 비어 있음) · 리포 작업 트리 변화 0.
- 돌리기 전 확인 (agy 스크립트 전문 읽음) = LAMMPS 실행 함수 `_run_lammps_with_deadline` 를 mock 으로 바꿔 부르고 `--skip-lmp-qualify` · 파일 쓰기 = `tempfile` 폴더 안 · 하위 프로세스 = 팩의 `git rev-parse HEAD` (읽기) 뿐 · 네트워크 없음.

| 무엇 | 명령 | 결과 |
|---|---|---|
| agy 반례 스크립트 (Check 0–8) | `python3 -I -B docs/reviews/agy_w2302b_amendment_evidence_20261207/verify_w2302b_amendment.py` | rc 0 · 54 s · stdout 40 줄 = agy 출력 (`../verify_w2302b_amendment_output.txt`) 과 **바이트 같음 (차이 0 줄)** → `verify_w2302b_amendment_output_ours.txt` · stderr 2 줄 = `[TEST-STANDIN]` (s6 · s7 대역) → `verify_w2302b_amendment_stderr_ours.txt` |
| Stage 8 알려진 답 (T0–T9) | `python3 -I -B scripts/test_stage8_known_answers.py` (+ 끝에 `rc=0` 한 줄 · agy 꼴) | rc 0 · 10/10 PASS · 81 줄 = agy 사본 (`../stage8_known_answers_output.txt`) 과 **바이트 같음** → `stage8_known_answers_output_ours.txt` |
| 단위시험 35 | `python3 -I -B -m unittest discover -v -s <리포>/scripts -p 'test_wad_*.py' -t <리포>/scripts` (agy = 리포 맨 위에서 `python3 -m unittest -v scripts/test_wad_followup_23run_pack.py scripts/test_wad_w2302b_refinalize.py` — 같은 두 파일) | rc 0 · `Ran 35 tests … OK` · 179 s · `[TEST-STANDIN]` 4 줄 → `unittest_35_ours_scrubbed.txt` (리포 밖 임시 경로만 `<tmp>` 로 가림) |
| 단위시험 구조 대조 | `python3 -I -B compare_unittest_structure.py ../unittest_35_scrubbed.txt unittest_35_ours_scrubbed.txt` | `STRUCTURE_SAME=True` — 시험 이름 35 순서 같음 · 끝 줄 (35 · OK) 같음 · `[TEST-STANDIN]` 4 = 4 · 대괄호 표지 26 종 개수 차이 0 → `unittest_35_compare_ours.txt` |

- 단위시험은 바이트 대조를 하지 않았다: agy 사본은 119 자에서 줄이 접히고 경로 · 시간이 가려져 있다.  견준 것은 위 구조 넷뿐이다 (대조 스크립트가 표지 하나 · 끝 줄 · 시험 이름 하나를 바꾼 변이 셋을 모두 `False` 로 잡는 것을 확인함).  환경 차 = agy 사본의 `DeprecationWarning` (tarfile 추출 필터 · Python 3.12 이상) 2 줄이 우리 3.11 에는 없다.
- 한정: 이 재현도 agy 처럼 **대역** (`scripts/wad_followup_test_standins.py`) 으로 돌았다 — s6 · s7 원본은 이 리포에 없다 (`registration.md` §7-3).  판정문의 GO 조건 1 (서버 원본 번들에서 35/35 · `[TEST-STANDIN]` 0 줄 · 재확정 23/23) 은 이 재현으로 대신할 수 없다.
- agy 사본 `unittest_35_scrubbed.txt` 에 Windows 임시 경로 조각 네 줄이 남아 있다 (509 · 572 · 600 · 640 행 — `pData\Local\<tmp>` · `ta\Local\<tmp>` · 임시 폴더 이름 끝 두 개).  사용자 이름 · 주소는 없다 (반입 위생 검사).
