# 코팅 r3 도구 v2.3 — v2.2 재확인 반례 다시 돌리기 (12-17 · 개발 자료 · 판정 아님)

- **무엇**: v2.2 독립 재확인 (`../../v22/recheck_20261217/` · 보고 `REPORT.md`) 의 반례 하네스 13 개를 v2.2 · v2.3 두 판 사본에서 돌린 출력 · 재확인의 변이 목록 34 개 (M01–M34 · 글 그대로) 를 v2.3 에서 · 핀치 목록 탐침 둘 (p5 · p6).  실행 README §15-2 · §15-4 · §15-5 가 이 폴더를 가리킨다.
- **사본** (리포 밖 · `<scratch>/coat_v23_out/copies/`): `git archive` 로 `paths.txt` 의 12 경로만 풀었다.
  - `v22` = `2c36dde3c` (v2.2 도구 · 기준).
  - `v23` = `c473c8820` (본 가지 · 커밋 ② · 도구 v2.3 + 커밋 ① 의 시험 파일 · 고친 조수는 임시 가지의 같은 커밋에서 풀었다 · `paths.txt` 의 12 경로 트리가 두 sha 에서 같음 = 본 세션 12-17 대조).
  - `v23f` = `v23` + 최종 시험 파일 (커밋 ③ · sha256 `87742af0…` · 바뀐 것 = test_89 · test_92 의 입력 하나씩 · 설명 줄).
- **하네스 스크립트** = 재확인 `../../v22/recheck_20261217/scripts/` 의 13 개 (`cx_records` · `cx_suite` · `cx_env` · `cx_misc` · `cx_extra` · `cx_observer` · `cx_observer_loops` · `cx_v22_chain` · `cx_v22_smoke` · `cx_v22_rc01_suite` · `cx_v22_env2` · `cx_v22_comv` · `cx_v22_m20probe`) 를 바이트 그대로 썼다 (`cmp` 13/13 같음 · 리포에 다시 넣지 않음).
  - 다른 것은 공용 `_common.py` 하나다 (이 폴더): 사본 자리 `BASE` · 판 이름에 `v23` 허용.  두 줄 말고는 재확인의 것과 같다.
  - `v23f` 다시 돌리기는 같은 스크립트를 판 이름에 `v23f` 도 허용한 `_common.py` (그 한 줄만 다름) 로 `RC_VER=v23f` 에서 돌렸다 (출력 끝 `# VER v23f` 줄을 `# VER v23` 으로 읽고 대조).
- **이 폴더의 파일**:
  - `_common.py` · `run_harness.sh` (두 판 × 13 · 한 번에 하나 · 판마다 시간 줄) · `paths.txt` (archive 경로).
  - `mut_run_v23.py` = 재확인 `mut_run.py` 와 다른 곳 셋 + 머리 설명: 자리 (`BASE` · `SRC` = `copies/v23f` · `MUT`) · 대상 시험 열에 v2.3 셋 (`TestR3V23SignalCut` · `TestR3V23PerDiskLeaves` · `TestR3V23LeafGaps`) 을 더함 · 출력 자리.  변이 목록 M01–M34 는 글 그대로다.
  - `probe/p5_pinch_lists_cut.py` · `probe/p6_worker_record_after_report_error.py` = 이 작업의 탐침 (리포 밖 원본과 scratch 앞머리만 다름).
  - `out/<이름>_v23.txt` · `.err` = v2.3 출력 (커밋 ② 의 도구와 시험 파일) · `out/cx_v22_added_v23.txt` = v2.2 고친 사람의 `cx_v22_added.py` 를 v2.3 사본 안에서 돌린 것.
  - `out/diff_v22_v23.txt` = v2.2 출력 (재확인의 것 · `cx_v22_chain` 은 세션 다시 돌리기 정본 `rerun_cx_v22_chain_v22.txt` · `cx_v22_added` 는 `../../v22/recheck_rerun/out/cx_v22_added.txt`) → v2.3 출력 줄 차이.
  - `out/compare_v23.txt` = 바이트 대조 다섯 묶음 (아래) · `out/harness_run_log.txt` = `run_harness.sh` 의 rc · 오류 바이트 · 시간 줄.
  - `out/mutations_v23.{json,txt}` = 재확인 변이 목록의 v2.3 결과.
- **바이트 대조 (`out/compare_v23.txt`)**:
  1. v2.2 사본의 출력 ↔ 재확인 출력 = 13 / 13 같음 (하네스 · 사본 재현 확인).
  2. 최종 시험 파일 사본 (`v23f`) 의 출력 ↔ `out/` = 13 / 13 같음.
  3. v2.2 고친 사람의 `../../v22/recheck_rerun/run_rerun.sh` (무변경) 를 v2.3 사본 (커밋 ②) 안에서 ↔ 커밋된 v2.2 출력 = 17 / 17 파일 같음 (v2.2 반례 줄의 회귀 0).
  4. v2.1 (재확인의 `cx_v22_smoke_v21.txt` · `cx_v22_rc01_suite_v21.txt`) ↔ v2.3 = 둘 다 같음 (`# VER` 줄 빼고) — 신호 꼴이 v2.1 판정으로 돌아옴.
  5. 탐침 p5 · p6 = v2.2 · v2.3 출력 같음 (v2.3 이 바꾸지 않은 경로).
- **결과 요약**: 모든 실행 rc 0 · 오류 출력 0 B.  줄 차이 = `cx_v22_chain` 4 줄 (C1 `separation_ke` · `separation_time` · C2 묶음 · `# VER`) · `cx_v22_smoke` 7 줄 (S3 · S4 · S5 · S8 · R7 둘 · `# VER`) · `cx_v22_rc01_suite` 3 줄 (두 꼴 · `# VER`) · `cx_v22_env2` 1 줄 (`# VER`) · 나머지 아홉 + `cx_v22_added` = 0 줄.  재확인 변이 34 = 잡힘 33 · 살아남음 M20 (재확인과 같은 판정 = 같은 동작) · M14 · M15 · M17 = 새 test_94 가 잡음.  해석 = 실행 README §15-2 · §15-4 · §15-5.
- **시험을 짜기 전 탐색 탐침** (넷 · 리포 밖) 은 test_90 · test_92 · test_94 의 입력이 되었고 리포에 넣지 않았다.

다시 돌리는 법 (리포 루트에서 · `<scratch>` 를 채운다 · 수치 스레드 1 · `python3 -B` · 한 번에 하나):

```bash
D=docs/reviews/coating_stage3b0_r3_run_20261216; R=$D/v23/recheck_rerun; O=<scratch>/coat_v23_out
for c in v22:2c36dde3c v23:c473c8820; do v=${c%%:*}; mkdir -p $O/copies/$v
  git archive ${c#*:} $(cat $R/paths.txt) | tar -x -C $O/copies/$v; done
cp -a $O/copies/v23 $O/copies/v23f && git show <커밋 ③>:scripts/test_coating_mpm_stage3b0_r3.py > $O/copies/v23f/scripts/test_coating_mpm_stage3b0_r3.py
mkdir -p $O/harness $O/out_v22 $O/out_v23
cp $D/v22/recheck_20261217/scripts/cx_*.py $R/_common.py $R/mut_run_v23.py $O/harness/
bash $R/run_harness.sh                                          # 두 판 × 13 (출력 $O/out_v22 · $O/out_v23)
E="PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1"
env $E python3 -B $O/harness/mut_run_v23.py                     # 재확인 변이 34 (copies/v23f · 출력 $O/out_v23)
for v in v22 v23; do for p in p5_pinch_lists_cut p6_worker_record_after_report_error; do
  env RC_VER=$v $E python3 -B $R/probe/$p.py; done; done        # 탐침 (안의 <scratch> 를 채운다)
```
