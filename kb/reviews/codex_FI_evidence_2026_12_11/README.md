# FI 검증 자료

FI_review_ko.md에 판정·파일 줄 번호·해제조건이 있습니다. results/에는 반환 코드, 시험별 판정, 구성 개수 및 지문만 있습니다. 실제 Stage-2 과학 출력, Stage-1 결과 수치, PP 및 장비 로그는 ZIP에 포함하지 않았습니다.

## 로컬 재현

고정 커밋 07ba98dae4cc6b41a3f05adcca3167122cb9fc6e의 저장소를 REPO, 82f386fe6의 gb_rigid_separation.py 경로를 OLD_READER로 지정하십시오. Linux와 Bash/coreutils/git, Python, numpy, ASE 및 Stage-1 D3 대조에 사용하는 dftd3가 필요합니다. 셸 시험은 임시 디렉터리에서 모의 스케줄러·계산기를 사용합니다. 실물 Stage-2 결과 폴더를 인수로 줄 필요가 없습니다.

```sh
python scripts/fi_reader.py "$REPO" reader.json
python scripts/fi_shell_checks.py "$REPO" shell.json
python scripts/fi_suite.py "$REPO" suites.json
python scripts/fi_r0.py "$REPO" probes.json pinned_files.json
python scripts/stage1_replay.py --current "$REPO/tools/wad/gb_rigid_separation.py" --baseline "$OLD_READER" --raw "$REPO/db/raw/dem_req03_gb_sep_010_398866" --output stage1_d3.json --d3
```

마지막 명령에서 --d3를 생략하면 PBE 대조군을 재현합니다. 전체 R0 원본을 가진 경우 아래로 보관 목록의 42개 항목을 바이트 단위로 확인할 수 있습니다. 이 명령은 지문만 계산합니다.

```sh
for path in "$REPO"/db/raw/dem_req03_gb_relax_r0probe_2026_12_09/r0p*/RAW_SHA256SUMS; do
  (cd "$(dirname "$path")" && sha256sum -c --quiet RAW_SHA256SUMS) || exit 1
done
```

ff_checks.py.txt 원본은 fi_reader.py가 고정 커밋의 kb/reviews/codex_FF_evidence_2026_12_11에서 그대로 읽어 실행합니다. 원본이 예외로 조기 종료한 사실과 반례를 개별 재실행한 결과가 별도로 기록돼 있습니다. results/r0_archives.json은 원격의 고정 커밋에서 각 RAW_SHA256SUMS와 실제 파일 바이트를 비교한 기록입니다. SHA256SUMS는 이 ZIP의 목록 자신을 제외한 모든 항목을 포함합니다.
