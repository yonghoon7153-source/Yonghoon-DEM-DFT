# 재확인 12-21 — 재현 명령 (도구 v2.5 · 독립 검토)

보고 = `REPORT.md`.  판정 (노트 읽기 전) = `out/judgments_before_notes.txt`.

## 자리 표기

- `<wt>` = 리포 루트 (검토 때 = 조수 작업 트리 · 대상 HEAD `d25228086` · 기준 v2.4 `048b80800`).
- `<scratch>` = 리포 밖 스크래치 폴더.  출력의 절대 경로는 `<scratch>` 로 바꿨다.
- `R` = `<wt>/docs/reviews/coating_stage3b0_r3_run_20261216/v25/recheck_20261221`.
- 모든 Python = `python3 -B` · `PYTHONDONTWRITEBYTECODE=1` · 수치 스레드 1 (`scripts/run_in.sh` 가 넣는다).  무거운 일은 한 번에 하나.

## 1. 두 사본 (리포 밖)

```bash
# 두 판 사본 = <scratch>/coat_v25_rc_copies/{v24,v25} (v24 = 048b80800 · v25 = HEAD 의 git 내용)
cd <wt>
TMPDIR=<scratch>/coat_v25_rc_tmp bash R/scripts/copies_check.sh <scratch>/coat_v25_rc_copies/v24 048b80800 > R/out/copies_check_v24.txt
TMPDIR=<scratch>/coat_v25_rc_tmp bash R/scripts/copies_check.sh <scratch>/coat_v25_rc_copies/v25 HEAD > R/out/copies_check_v25.txt
```

## 2. 탐침 (두 판에 같은 입력)

```bash
cd R
export RC_COPIES=<scratch>/coat_v25_rc_copies RC_TMP=<scratch>/coat_v25_rc_tmp
for v in v24 v25; do
  for s in v24rc_exc_place_probe v24rc_exc_place_probe2 v24rc_exc_place_probe3 v24rc_exc_place_probe4 v24rc_env_key_probe \
           v24rc_honest_runs v24rc_honest_inf2 v24rc_cuts_any v24rc_cuts_pos v24rc_probes_items \
           place_attacks_v25 key_attacks_v25 counter_attacks_v25 mem_honest_v25 core_places_trace window_b; do
    bash scripts/run_in.sh $v scripts/$s.py > out/${s}_$v.txt 2> out/${s}_$v.err
  done
done
python3 -B scripts/cmp_rows.py out/place_attacks_v25_v24.txt out/place_attacks_v25_v25.txt > out/place_attacks_v25_cmp.txt
python3 -B scripts/cmp_rows.py out/mem_honest_v25_v24.txt out/mem_honest_v25_v25.txt > out/mem_honest_v25_cmp.txt
diff out/v24rc_probes_items_v24.txt out/v24rc_probes_items_v25.txt > out/v24rc_probes_items_diff.txt
```

- `v24rc_*.py` = v2.4 재확인 `v24/recheck_20261221/scripts/` 의 같은 이름 파일 복사본 (바꾸지 않음).
- 출력 이름: 이 판의 `*_v25.py` 탐침은 `out/<이름>_v25_<판>.txt` (예 `out/key_attacks_v25_v24.txt`) · `core_places_trace` · `window_b` 는 `out/<이름>_<판>.txt`.
- `place_attacks_v25.py` 는 인자 `all` (기본) · `bound` · `form` · `rr` 로 묶음을 고른다.

## 3. 창 (b) 실제 신호 (자기 프로세스만 · kill 없음)

```bash
for shape in plain ex; do for seed in 7 8 9; do
  unshare -pf --mount-proc env PYTHONDONTWRITEBYTECODE=1 python3 -B R/scripts/window_b_cpython.py 200000 $seed $shape 2>&1 | tail -2
done; done | tee R/out/window_b_cpython.txt
```

## 4. 변이 (리포 밖 사본)

```bash
# 사본 = 하네스의 복사 함수 (COPY_TREES · COPY_FILES · __pycache__ 뺌) · 작업 트리 = HEAD d25228086 상태
cd <wt> && PYTHONDONTWRITEBYTECODE=1 python3 -B -c "import runpy, pathlib; h = runpy.run_path('docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py'); h['_copy_tree'](pathlib.Path('<scratch>/coat_v25_rc_mut'))"
cd R
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 TMPDIR=<scratch>/coat_v25_rc_tmp \
  python3 -B scripts/mutants_v25.py <scratch>/coat_v25_rc_mut > out/mutants_v25.jsonl 2> out/mutants_v25.err
```

- 변이마다 생성기로 핀을 다시 쓴다 · N00 = 주석 한 줄 대조 (가벼운 묶음 전체).  끝나면 사본을 바이트 그대로 되돌린다.

## 5. 동결 r2 회귀 (같은 사본 · 두 문서 더함)

```bash
cd <wt>
for f in docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md; do
  cp -p "$f" "<scratch>/coat_v25_rc_mut/$f"; done
cd <scratch>/coat_v25_rc_mut
env USER=tester PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python3 -B -m unittest scripts.test_coating_mpm_stage3b_r2 > R/out/r2_regression.txt 2>&1
rm -rf scripts/__pycache__
```

## 6. 동결 17 · 핀

```bash
cd <wt>
bash R/scripts/frozen17.sh > R/out/frozen17.txt
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/make_coating_stage3b0_r3_block.py --check > R/out/maker_check.txt
```
