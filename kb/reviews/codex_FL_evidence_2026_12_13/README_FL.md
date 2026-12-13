# Codex FL · 2026-12-13

동봉한 판정문과 JSON은 동일한 고정판에 대한 결과입니다. `pinned_files.json`은 지정 HEAD와 기준판, 대상 10개의 SHA-256, 재현에 필요한 Git blob 목록을 담습니다. 프롬프트는 HEAD에서 읽고 나머지는 기준판과 동일한 파일을 썼습니다. 기존 작업 공간의 브랜치는 바꾸지 않았습니다.

## 증거 읽기

- `fl_chain.json`의 `yes_rows`는 CLI 처리 뒤 실제로 남아 있는 CSV의 인계 허용 행 수입니다. `failure_with_missing_json_parent`는 직전 허용 행의 잔존입니다. 새 계산을 승인했다는 뜻으로 해석하면 안 됩니다.
- `fl_cscan.json`의 `csv_yes`는 판독 결과를 실제 CSV 작성기에 전달해 읽은 허용 행 수입니다. 두 파일 모두 합성 대조군입니다. `stale_digest`와 `stale_receipt`는 기존 지문을 남기고 파일만 바꿉니다. 최초 수집 시 잘못된 산출물이 들어간 경우에는 시험용 함수가 해당 바이트의 지문을 기록합니다.
- `fl_submit.json`은 §19-2·3의 양성, 대기 중 재봉인, 해시 키 미전달, 단계 사이 파일 변경, 스케줄러 응답을 분리한 26건입니다. 미전달은 모의 전달계층에서 키를 하나씩 뺐습니다. 실클러스터의 환경 유실을 입증하지 않습니다. 실행 중 변경은 다음 입력에 주석 한 줄을 더하고 실제로 그 파일이 모의 프로그램에 들어갔는지 확인했습니다.
- `results/watcher.json`은 가짜 작업 폴더에서 기본 명령과 gates 판정을 각각 확인합니다. 초록색 표시는 DEM 인계와 별개입니다.
- `results/suite_rc.json`에서 원본 fi_reader의 종료 1은 새 공용 장부의 두 번째 재발급 거부입니다. `fl_reader_followup.py`가 원래 스크립트에서 예상 거부·파일 부재만 처리하고 장부 손상 사례를 추가합니다. `reader_continuation.json`과 함께 보세요. 이전 FF 스크립트 역시 새 거부 경로에서 중단됩니다. `nan_cli_json_rejects=false`는 JSON이 보류 진단으로 직렬화된 경우로, 인계는 차단됐습니다.
- `fi_shell_checks.json`의 `literal_stage19_only_submits_010`은 과거 FI 시험이 §19-1 하나를 호출한 사실입니다. 이번에 §19-2·3을 따로 시험했습니다. `fi_mutants.json`의 번호는 FI 손 변이 24건 부분집합 기준입니다. 각 변이에서 실제로 실패한 시험 수가 있습니다.
- `fi_r0.json`의 세 지문은 재생성한 SHA256SUMS입니다. FI 원본 스크립트가 R0.txt와 SHA256SUMS의 바이트를 각각 단언합니다. `r0_inventory.json`은 이번 RAW_SHA256SUMS와 기존 FI의 보관 파일 검증 지문을 비교한 결과입니다. `stage1_d3.json`과 `stage1_pbe.json`은 과거 판독기와 현 판독기를 같은 마감 자료로 실행한 대조입니다.

## 재현

Linux 또는 WSL의 일회용 작업 폴더에서 실행합니다. 이 검증은 로컬 Bash, Git, Python, NumPy, ASE, dftd3 및 일반 Unix 도구를 사용합니다. 실 스케줄러·솔버가 없는 환경에서만 실행하세요. REPO는 b5416097e의 별도 LF 스냅숏이며 실제 2단계 결과 폴더는 필요 없습니다. OLD는 커밋 82f386fe6의 tools/wad/gb_rigid_separation.py 사본입니다. 외부 원자료·솔버·계정·개인 경로는 ZIP에 넣지 않았습니다.

```bash
sha256sum -c SHA256SUMS
export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 LC_ALL=C.UTF-8
unset GB_RELAX_LEDGER
CLOSED="$REPO/db/raw/dem_req03_gb_sep_010_398866"
python fl_replay.py "$REPO" "$OLD" "$CLOSED"
python fl_reader_followup.py "$REPO" results/reader_continuation.json
python fl_mutants.py "$REPO" "$CLOSED"
python fl_chain.py "$REPO" fl_chain.json
python fl_cscan.py "$REPO" fl_cscan.json
python fl_submit.py "$REPO" fl_submit.json
python fl_watch.py "$REPO" results/watcher.json
```

`fl_replay.py` uses the archived FI probes from the pinned repository. The Stage-1 adapter changes only the current reader hash and label. Raw stdout/stderr stay in local .internal files during reproduction and are excluded from the evidence package.
