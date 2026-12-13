# FO 독립 재현 자료 · 2026-12-13

리뷰 판정은 동봉한 codex_FO_reply 문서에 있습니다. 대상은 agy/evac-2026-12-09의 73697f0f5이고, 도구 기준은 987bf17d1입니다. pinned_files.json에 Git 객체와 요청 SHA-256을 기록했습니다. 이 묶음에는 시험 코드와 판정 기록만 담았습니다. 2단계 실측 결과를 열지 않았고 계산이나 클러스터 제출은 하지 않았습니다.

## 재현

Linux 또는 WSL에서 Git, Bash, Python, NumPy, ASE, simple-dftd3의 Python 패키지 dftd3를 준비합니다. Slurm 명령과 pw.x가 없는 로컬 환경에서 실행합니다. 원본 ZIP은 보관하고 별도 사본에서 실행하세요. 재실행은 그 사본의 JSON을 갱신하며 별도의 임시 로그를 만듭니다.

REPO는 73697f0f5의 LF 원본 파일을 담은 로컬 사본입니다. 1단계 마감 010, R0, 승인 입력, 기존 재현 스크립트가 필요합니다. OLD는 82f386fe6의 tools/wad/gb_rigid_separation.py입니다. 해당 Git blob은 0a32471bb49f5d9d3b3da045dd18d1af2f7b9a3a입니다.

```bash
set -eu
sha256sum -c SHA256SUMS
export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 LC_ALL=C.UTF-8
unset GB_RELAX_LEDGER
REPO=/path/to/lf-snapshot-of-73697f0f5
OLD=/path/to/82f386fe6/tools/wad/gb_rigid_separation.py
CLOSED="$REPO/db/raw/dem_req03_gb_sep_010_398866"
python fo_replay.py "$REPO" "$OLD" "$CLOSED"
python fo_controls.py "$REPO"
python fo_targeted.py "$REPO"
```

## 읽는 법

- results/suite.json에 원래 FL 시험 5개를 포함한 종료 상태가 있습니다. fl_submit은 이전 시험 파일 해시, fl_cscan은 초기 좌표표가 없다는 전제에서 멈춥니다. 임시 사본에서 바꾼 부분은 fo_replay.py와 fo_controls.py에 명시했습니다. 조정한 결과는 results/submit_repin.json 및 results/adapt_cscan.json입니다.
- results/stage1_*.json과 results/fi_r0.json은 마감 자료와 봉인 바이트를 비교합니다. results/fl25.json의 red는 비정상 종료도 포함합니다. fo_more.json의 mutant_pp는 PP 변이 한 건의 예외를 분리합니다.
- fo_targeted.py는 fo_legacy, fo_carry, fo_submit, fo_more를 각각 별도 임시 사본에서 실행합니다. 모의 영수증 발급 직전의 자료 불일치, 기존 영수증 유지, 로컬 재봉인을 구분합니다. 재봉인 시험은 별도 보관한 외부 해시까지 무력화했다는 의미가 없습니다.
- yes_rows는 허용된 CSV 행 수입니다. FileNotFoundError와 함께 이전 파일이 그대로 남은 경우는 과거 허용 행이 잔존한 상황입니다. 모의 자료와 화면의 성공 표시는 실제 2단계의 과학 판정이나 접수 사실을 증명하지 않습니다.
