# FX 오프라인 재현 안내

2026-12-14 KST · 원 요청일 2026-12-13. 코드 b20cbf1c7, 요청서 8d29cfe45, FU 수정 9a89eab22. 전체 식별자는 pinned_files.json에 있습니다. 검토 결과는 codex_FX_reply로 시작하는 문서에 있습니다.

## 실행 방법

압축을 새 폴더에 푼 뒤 그 폴더에서 실행하세요. 첫 명령은 Python 표준 라이브러리만 필요합니다. 나머지는 일반 사용자 Linux 셸, Python과 과학 패키지, Bash, Git, awk 및 GNU 기본 도구가 필요합니다. 확인한 환경은 WSL, Python 3.12.3, NumPy 2.5.5, SciPy 1.18.1, ASE 3.30.0, Bash 5.2.21입니다. Python 최적화 옵션은 끄세요. 실제 Slurm 도구와 pw.x가 없는 환경에서 실행하세요.

```sh
python -B verify.py
python -B replay_core.py
```

두 번째 명령은 이 ZIP만으로 22개 시험 묶음을 임시 경로에서 재실행하고 results의 JSON과 비교합니다. REPRODUCED는 이 버전에서 결함까지 같은 결과가 나왔다는 뜻입니다. 핵심 반례만 보려면 다음 명령을 쓰세요.

```sh
python -B replay_core.py fx_scf fx_prefix fx_carry fx_shell fx_cli fx_carry_geom
```

- fx_scf는 닫힌 1단계 참조를 연결한 합성 010으로 R2와 CSV를 확인합니다. fx_prefix는 실패 부모의 첫 사이클 유실, fx_carry는 STOP 모순, fx_carry_geom은 자식 입력 재봉인, fx_cli는 별도 임시 폴더에서 경로 충돌을 시험합니다.
- fx_shell은 §19의 두 제출 블록을 모의 명령으로 실행하고 동일한 합성 03 출력을 Python R1에 대입합니다. 실제 제출이나 계산은 없습니다.
- fu_scf와 fu_direct는 보관 원문 그대로입니다. fu_runner는 블록 시험 파일 해시만 바꿨습니다. fu_carry와 fu_replay_carry에는 정상 실패의 .postcheck를 붙였고 증명 누락 시험을 따로 두었습니다. offline 아래 FU 보관 사본과 비교할 수 있습니다. 이전 FO·FR 대조에는 블록 해시 갱신, 모의 에너지 행 추가, 정상 실패 증명 보강이 포함됩니다.
- 입력 원형은 offline 아래 파일명 뒤에 .txt를 추가해 저장했습니다. 핵심 재현은 Git 저장소나 네트워크가 필요 없습니다. 운영 메모 대신 blocks.txt에 제출 블록을 원래 줄 순서대로 담았습니다. 실제 PP 파일은 배포하지 않습니다. 오프라인 셸 모의 시험은 대체 파일과 그에 맞춘 임시 사본의 핀을 사용합니다. 원본 핀 검증과 모의 실행 결과는 구분됩니다. fm_joint도 모의 실행에서만 두 PP 사전의 핀을 대체합니다.
- results/suite.json은 격리된 원본 스냅숏에서 실행한 35개 묶음의 종료 코드입니다. 플래그와 결과는 각 JSON에 있습니다. results/flfofrfu88.json은 별도 변이 결과입니다. verify.py는 저장된 결과와 원본 해시를 검사합니다. 기본 재실행 대상에 전체 자가시험과 88개 변이는 들어가지 않습니다.

## 전체 시험을 다시 돌릴 때

선택 사항입니다. 고정 커밋의 Git 객체를 모두 보유한 로컬 저장소가 있으면 아래 명령으로 지정 파일만 읽어 임시 경로에 복원하고 전체 시험 및 변이를 실행할 수 있습니다. 이 보조 명령의 로컬 Git 추출 단계는 이번 환경에서 별도로 재실행하지 않았습니다.

```sh
python -B full_from_git.py LOCAL_REPO
```

Stage-2 과학 출력·실제 계산·클러스터 접속은 범위에서 제외했습니다. 허용된 마감 1단계 파일, R0 탐침, 입력 봉인, 모의 결과만 재현에 사용합니다. SHA256SUMS는 목록 자체를 제외한 모든 파일을 대상으로 합니다.
