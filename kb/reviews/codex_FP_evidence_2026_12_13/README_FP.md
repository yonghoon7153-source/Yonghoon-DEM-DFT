# FP 독립 검증 자료 · 2026-12-13

판정은 `codex_FP_reply_dem03_gb_theta_amend2_tools_r4_2026_12_13.md`에 있습니다. `pins.json`에 대상 커밋과 파일 지문을 기록했습니다. Linux/WSL에서 실행한 재현 코드와 조건별 결과만 담았습니다. 모델·원출력·실행 로그·계정 정보는 제외했습니다.

## 오프라인 재현

원본 ZIP을 보존하고 압축 해제한 사본에서 실행하세요. REPO는 GitHub 저장소의 73697f0f5 LF 원본 사본입니다. Python, ASE, NumPy, SciPy, dftd3, Bash, GNU 기본 도구와 Git을 설치한 Linux 환경을 사용하세요. 경로에 실제 pw.x나 스케줄러 명령이 없어야 합니다. 입력은 승인된 구조, 마감한 1단계 자료, 인계된 시험용 코드입니다. 모델과 MPI·스케줄러·GPU는 모의 자료를 사용합니다. 실제 제출 명령은 없습니다.

```bash
set -eu
sha256sum -c SHA256SUMS
REPO=/path/to/lf-snapshot-of-73697f0f5
export HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 LC_ALL=C.UTF-8
unset GB_RELAX_LEDGER
python fp_replay.py "$REPO"
python fp_mutate.py "$REPO" results/mutations.json
for name in fp_loader fp_fit fp_cache fp_v3b fp_joint fp_ops
do
    python "$name.py" "$REPO" "$name.json"
done
```

재실행하면 동명 JSON을 새로 기록하고 임시 로그가 생깁니다. 실행기 셸 변이 시험이 가장 오래 걸립니다. 좁은 V1 재확인만 하려면 `python fp_replay.py "$REPO" fm_loader fm_shell repin_shell` 뒤에 `fp_loader.py`와 `fp_ops.py`를 실행하면 됩니다. 이 경우 suite.json에는 선택한 시험 항목만 갱신됩니다.

## 결과 해석

- `results/suite.json`에 시험별 종료 코드가 있습니다. 원본 fm_shell은 구 해시 단언이 있어 실패합니다. repin_shell은 두 SHA만 교체한 임시 사본입니다. FM 스크립트는 보관된 SHA256SUMS를 검증하고 임시 폴더에 .py로 복사합니다. fm_sweep_111이 fm_sweep을 import할 수 있게 하기 위한 조치입니다.
- `fp_loader`는 모의 예측기에서 실제로 소비한 바이트를 매번 추적해 봉인과 대조합니다. `matching_predictor=false`가 잘못된 결속입니다. 재현한 경로가 실제 설치된 FAIR-Chem에서 일어나는지는 시험하지 않았습니다. 열린 파일 교체 시험은 POSIX가 필요합니다.
- `fp_fit`은 완전한 5점과 양의 방향 두 점이 빠진 경우를 비교합니다. 미수렴 대조 하나만 스텝 수를 줄였습니다. `fp_cache`는 재개 입력과 V3 인계 중 파일 소실을 다룹니다. 합성 후보의 화학 검사는 통과하게 설정했습니다. 실제 111 구조와 V3 검사는 별도의 `results/fm_sweep_111.json`에 있습니다.
- `fp_v3b`는 별도의 승인 SHA 두 개를 대조합니다. 영수증 생성 전 모순과 생성 이후 변경을 구별합니다. 부모 면적 대조만 생성 시점부터 모순된 합성 봉인을 사용합니다.
- `fp_joint`는 FM의 격리 도구와 공용 셸 실행기를 사용하며 실제 MPI 명령을 모의 프로그램으로 대체했습니다. 공용 셸과 런타임 파일은 그대로 사용합니다. 두 Python PP 지문 사전만 임시 파일에 맞췄습니다. 모의 출력은 실행기 호출 전에 준비하고 영수증은 실행기가 발급합니다. PP 교체 시험은 임시 사본만 바꿉니다.
- `fp_ops`는 [Slurm의 환경변수 우선순위](https://slurm.schedmd.com/sbatch.html#OPT_export)를 Python에서 모사한 뒤 원래 셸에 전달합니다. 감시 시험에서 V1 게이트 표는 합성 자료입니다.
- `results/mutations.json`은 이번에 독립 선택한 Python 변이 4개·43개와 전체 문법 검사입니다. 비정상 종료에 traceback 여부와 시험 실패 표시를 구분했습니다. `m129`는 PP 목록 누락으로 유발된 Refuse가 잡히지 않은 경우입니다. `results/suite.json`은 셸 변이 결과도 담고 있습니다.
