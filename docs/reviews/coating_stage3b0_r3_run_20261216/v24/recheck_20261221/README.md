# 재확인 12-21 — 재현 명령 (도구 v2.4 · 독립 검토)

보고 = `REPORT.md`.  판정 (노트 읽기 전) = `out/judgments_before_notes.txt`.

> 반입 12-21 (세션): 검토 조수의 임시 가지 두 커밋을 세션 가지로 cherry-pick -x (`43d204142` · `6cfb32200`) · 보고의 임시 가지 커밋 번호를 이 가지 번호로 바꾸고 상대 경로 셋을 리포 경로로 고침 (내용 · 판정 무변경).  정정 (조수 보고 · 원 출력은 고치지 않음): `out/mutants_v24.jsonl` 의 G24 item 칸 `R3V23-P102` = 맞는 항목 `R3T-P102` · `scripts/exc_place_probe.py` 의 phase_step=6 꼬리표는 틀림 (근거로 쓰지 않음).

## 자리 표기

- `<wt>` = 리포 루트 (검토 때 = 조수 작업 트리 · 대상 HEAD `756d334c4` · 지금은 세션 가지에서 같은 명령).
- `<scratch>` = 리포 밖 스크래치 폴더.
- `R` = `<wt>/docs/reviews/coating_stage3b0_r3_run_20261216/v24/recheck_20261221`.
- 모든 Python = `python3 -B` · `PYTHONDONTWRITEBYTECODE=1` · 수치 스레드 1 (`scripts/run_in.sh` 가 넣는다).  무거운 일은 한 번에 하나.

## 1. 두 판 사본 (리포 밖)

```bash
cd <wt>
P=docs/reviews/coating_stage3b0_r3_run_20261216/v23/recheck_rerun/paths.txt
E=docs/reviews/codex_coat3b0r3_tool_v23_evidence_20261217
mkdir -p <scratch>/coat_v24_rc_copies/v23 <scratch>/coat_v24_rc_copies/v24 <scratch>/coat_v24_rc_tmp
git archive 7aa3fb519 -- $(cat $P) $E | tar -x -C <scratch>/coat_v24_rc_copies/v23
# v24 = 고친 쪽 기록 폴더 (v24/) 를 뺀다 (판정 전에 열지 않으려고)
git archive 756d334c4 -- $(cat $P) $E ':(exclude)docs/reviews/coating_stage3b0_r3_run_20261216/v24' | tar -x -C <scratch>/coat_v24_rc_copies/v24
```

확인 (12-21): 목록의 모든 파일이 그 커밋의 git blob 과 같다 — v23 1,380 / 1,380 · v24 1,384 / 1,384.

## 2. 탐침 하나 돌리기

```bash
cd R
RC_COPIES=<scratch>/coat_v24_rc_copies RC_TMP=<scratch>/coat_v24_rc_tmp \
  timeout 900 bash scripts/run_in.sh v24 scripts/<탐침>.py > out/<탐침>_v24.txt 2> out/<탐침>_v24.err
# v23 도 같은 줄에서 v24 → v23
```

| 탐침 (`scripts/`) | 보는 것 | 출력 (`out/`) |
|---|---|---|
| `cuts_any.py` | 관측기 원천 줄마다 정직한 신호 · `MemoryError` (추적 훅 · 12 칸 연기 런) | `cuts_any_v2{3,4}.txt` |
| `cuts_pos.py` | 양의 줄을 쓰는 자리의 끊김 (에너지 주입) | `cuts_pos_v2{3,4}.txt` |
| `probes_items.py` | 항목 탐침 (P102 · P105 · P106 · PA101 · RC101 · R2P201 · R2P203 · Q701) | `probes_items_v2{3,4}.txt` |
| `attacks_v24.py` | 새 가드 공격 (면제 꼴 · 줄 최대 · 저장 합 · 기록 꼴 · 요약 칸 · 환경 교체 사유 · 열쇠) | `attacks_v2{3,4}.txt` |
| `surface_more.py` | 실행기 상태 읽기 (가짜 sacct · squeue) | `surface_more_v2{3,4}.txt` |
| `honest_runs.py` · `honest_inf2.py` · `honest_inf_detail.py` | 실제 연기 런 주입 (NaN · inf · 1e300) | `honest_runs_*` · `honest_inf2_*` |
| `exc_place_probe.py` · `exc_place_probe2.py` · `exc_place_probe3.py` | RC4-01 (예외 자리 ↔ 시간표) | `exc_place_probe*_v2{3,4}.txt` |
| `exc_place_probe4.py` | RC4-01 대조 = 상 준비 줄의 정직 자리 (노트 읽은 뒤) | `exc_place_probe4_v2{3,4}.txt` |
| `bind_probe.py` | 영수증 ↔ 실행 기록 결합 · 다른 판본 영수증 (한 칸씩 고친 R7 · 노트 읽은 뒤) | `bind_probe_v2{3,4}.txt` |
| `env_key_probe.py` | RC4-02 (환경 교체 새 열쇠 완전성) | `env_key_probe_v2{3,4}.txt` |

Codex v2.3 증거 스크립트 다시 돌리기 (사본 안의 같은 파일):

```bash
cd R
for s in environment records sums signals surface reeval cuts edges; do
  for v in v23 v24; do
    RC_COPIES=<scratch>/coat_v24_rc_copies RC_TMP=<scratch>/coat_v24_rc_tmp timeout 900 \
      bash scripts/run_in.sh $v <scratch>/coat_v24_rc_copies/$v/docs/reviews/codex_coat3b0r3_tool_v23_evidence_20261217/$s.py \
      > out/codex_rerun/${s}_$v.txt 2> out/codex_rerun/${s}_$v.err
  done
done
```

- v23 의 여덟 출력 = Codex 가 커밋한 `.out` 과 바이트 같다 (12-21 `cmp`).
- `cuts.py` · `edges.py` 는 v2.3 줄 번호로 도구를 고친다 — v24 에서는 다른 줄을 겨눈다.  v24 비교는 글자로 줄을 찾는 `cuts_any.py` 로 한다.

## 3. 변이 시험 (리포 밖 사본)

```bash
# 사본 = 하네스의 복사 함수 (COPY_TREES · COPY_FILES · __pycache__ 뺌) · 작업 트리 = HEAD 756d334c4 상태
cd <wt> && PYTHONDONTWRITEBYTECODE=1 python3 -B -c "import runpy, pathlib; h = runpy.run_path('docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py'); h['_copy_tree'](pathlib.Path('<scratch>/coat_v24_rc_mut'))"
cd R
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python3 -B scripts/mutants_v24.py <scratch>/coat_v24_rc_mut > out/mutants_v24.jsonl 2> out/mutants_v24.err
# P05 만 (N00 대조는 늘 함께 돈다):
#   ... python3 -B scripts/mutants_v24.py <scratch>/coat_v24_rc_mut P05 > out/mutants_v24_p05.jsonl 2> out/mutants_v24_p05.err
```

- 하네스 = 사본 안의 공식 `docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py` 도우미 (`_copy_tree` · `_env` · `_clear_pyc` · `_maker`).  변이마다 생성기로 핀을 다시 쓴다.  N00 = 주석 한 줄 대조.
- 끝나면 사본의 바이트를 되돌리고 `.pyc` 를 지운다.  12-21 확인: 사본의 도구 · 시험 · 실행기 · 블록 sha256 = HEAD 와 같음.

## 4. 동결 17

```bash
cd <wt> && bash R/scripts/frozen17.sh > R/out/frozen_blob_compare_rc.txt
```

## 5. 지킨 것

- 서버 · GPU · 망 0.  push 0.  커밋 = 이 작업 트리의 임시 가지만.
- OS 신호 0 — 신호는 같은 프로세스 안 `TerminationSignal` (추적 훅) 만.
- `GIT_DIR` · `GIT_WORK_TREE` · `GIT_INDEX_FILE` 을 쓰지 않았다.  `scripts/check_all.sh` · `--ban-sweep` 을 돌리지 않았다.
- 원장 · 클레임 · 진행 기록 · CLAUDE.md · 리포 README 는 고치지 않았다.
- 출력 파일의 절대 경로는 `<scratch>` 로 바꿨다.
