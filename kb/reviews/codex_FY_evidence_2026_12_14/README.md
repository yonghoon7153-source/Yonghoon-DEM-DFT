# FY · θ V1 단독 오프라인 재현

검토일 2026-12-14 KST. 원 요청서의 날짜는 2026-12-13입니다. 같은 ZIP 안의 codex_FY_reply 문서에 판정과 줄 번호를 정리했습니다. 이 묶음의 재현 성공은 고정한 코드의 정상 경로와 오승인 경로가 모두 같은 동작을 보였다는 뜻입니다.

## 실행

새 폴더에 압축을 풀고 그 안에서 실행하세요. 첫 줄은 Python 표준 라이브러리만 사용합니다. 나머지는 일반 사용자 Linux 또는 WSL에서 Bash, GNU 기본 도구, Python, NumPy, ASE, SciPy를 사용합니다. 검토 시 Python 3.12.3, NumPy 2.5.5, ASE 3.30.0, SciPy 1.18.1을 사용했습니다. Python 최적화 옵션은 끄고, 실제 클러스터 명령과 pw.x가 없는 환경을 사용하세요.

```sh
python -B verify.py
python -B fy_suite.py
python -B verify.py --rerun
```

기본 명령은 저장소·네트워크·실제 모델·GPU 없이 13개 묶음을 다시 실행합니다. FV 원시험 6개, FY 추가 시험 4개, V1 사전 검사, relax_uma_d3 자체시험, 기존 셸 회귀시험입니다. 모의 로더, NumPy 배열, ASE 시험용 계산기 및 임시 폴더만 사용합니다. 셸 회귀는 기존 시험 파일을 실행합니다. 러너에 별도로 제출할 필요가 없습니다.

- `offline/`에는 끝에 .txt를 붙인 원본이 있습니다. 실행 때 고정 파일을 임시 경로에 복원하고 Git blob과 지정 SHA-256을 확인합니다. 17개 입력의 두 사본도 검사합니다.
- `pins.json`은 커밋, 요청서·코드 지문, 고정 파일 목록, FV 원본 ZIP 지문과 시험 파일 지문을 담습니다. FV의 fv_fp.py 및 fv_fm.py는 Git 보관 목록에 결과만 있어 이전 FV 원본 ZIP에서 복원했습니다. 원본 ZIP의 파일별 해시와 Git에 남은 두 결과의 해시를 대조했습니다.
- `results/`가 이번 관측, `rerun/`이 재실행 결과입니다. `fv_live.py`는 수정 전 오승인을 기대하는 원본 132행에서 종료 코드 1이 나와야 합니다. fy_suite.py는 해당 행의 예외인지 확인하며 verify.py가 먼저 기록된 JSON으로 수정된 동작을 검사합니다. 그 외 실패를 정상으로 취급하지 않습니다.
- `fy_live.json`의 dual_bare_control과 dual_bare_stale, `fy_eval.json`의 intermittent_no_backup과 intermittent_saved_callable이 핵심 비교입니다. 같은 합성 가중치 파일을 사용하고 모델에서 실제 참조한 배열의 지문을 대조합니다. `fy_judge.json`은 재봉인 음성 시험과 파일 교체 모의, `fy_paths.json`은 링크·경로와 입력 보존을 확인합니다. 이 데이터는 실제 ibb 환경이나 과학 결과의 측정치가 아닙니다.
- `SHA256SUMS`는 목록 자체를 제외한 배포 파일 전부를 포함합니다.

## 선택 사항

기본 재현에 필요 없는 벌크 구조 파일은 원문에 로컬 경로가 포함돼 제외했습니다. 전체 자체시험과 변이 시험의 원 결과 및 검증은 포함합니다. 해당 파일의 원본을 이미 보유한 경우에만 다음 명령으로 전체 17개 묶음을 다시 돌릴 수 있습니다. BULK_XYZ에는 b20cbf1c7의 db/structures/comp1_V0_k444.xyz 원본 경로를 지정하세요. 코드에 고정된 원본 SHA-256을 검사합니다.

```sh
python -B fy_suite.py --full-with-bulk BULK_XYZ
python -B verify.py --rerun
```

전체 모드에서 gb_theta_uma 자체시험이 읽는 공용 셸 파일과 기존 셸 시험이 파일 존재를 확인하는 감시기는 원본 그대로 포함했습니다. 이번 판정 범위는 V1의 두 Python 파일에 한정합니다.
