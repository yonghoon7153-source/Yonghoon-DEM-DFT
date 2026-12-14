# GA R8 오프라인 재현 안내

검사 대상은 코드 9b17c9c309fb178832a4e1d3c9838844edb19921과 요청서 169a0a2b6d6e31b5d7186a407a113f4cdc769cd1입니다. 판정과 사례별 위치는 동봉한 codex_GA_reply 문서에 있습니다.

## 실행 순서

ZIP을 새 디렉터리에 풀고 그 위치에서 실행하세요. 검증에는 Python 표준 라이브러리만 필요합니다. 재현에는 일반 사용자 권한의 Linux 또는 WSL, Bash, Git, GNU 도구 및 requirements.txt의 의존성이 미리 설치된 Python 환경이 필요합니다. 검토에 사용한 Python은 3.12.3입니다. 최적화 옵션은 사용하지 마세요.

```bash
python -B verify.py
export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B replay_core.py ga_scf ga_retry ga_shell ga_cli ga_old
python -B replay_core.py
```

마지막 명령은 앞의 5종까지 포함한 27종을 임시 폴더에서 재현합니다. 원본 저장소, 네트워크, 실제 클러스터, QE 및 운영용 의사퍼텐셜은 필요 없습니다. REPRODUCED는 저장한 관측과의 일치로, 예상한 결함의 재현도 포함합니다. 확인할 파일은 results/ga_scf.json의 cases, ga_retry.json과 ga_cli.json 및 ga_old.json의 runs, ga_shell.json의 두 면입니다.

## 범위와 사본 처리

- pinned_files.json은 원 검토에서 대조한 파일과 지문을 기록합니다. SHA256SUMS와 verify.py는 배포 내용과 코드 지문을 검사합니다.
- offline/에는 재현에 필요한 파일을 선별했습니다. 실제 2단계 계산 결과는 포함하지 않았습니다. 1단계 마감 대조 자료와 R0 확인 자료를 구분했습니다. 2단계 QE 문구, 응력, 제출과 감시 대상은 합성 자료와 로컬 모의 명령으로 만들었습니다.
- §19는 필요한 블록만 수록했습니다. 모의 실행용 사본에서는 Li·S 시험 파일에 맞춰 의사퍼텐셜 지문과 해당 블록 참조를 바꿉니다. 원래 §19 고정값은 별도로 확인했습니다. fi_r0 비교는 축소판의 입력 파일 개수 두 항목만 제외합니다.
- results/suite.json은 원 검토의 전체 실행 기록입니다. unadapted.json은 예전 시험의 원래 종료 상태를 보존합니다. FX의 CLI 시험은 저장된 관측을 유지하고 마지막 기대 판정만 바꿨습니다. 과거 모의 정상 출력에는 현재 요구되는 BFGS 횟수를 명시했습니다. 실제 심사 대상 소스는 변경하지 않았습니다.
- 선택 사항인 full_from_git.py는 고정 Git 객체가 있는 로컬 저장소 경로를 인자로 받습니다. 전체 자가시험과 변이 시험을 다시 하려는 경우에 쓰는 별도 경로입니다. 동봉본만으로 검증한 경로는 verify.py와 replay_core.py입니다.
