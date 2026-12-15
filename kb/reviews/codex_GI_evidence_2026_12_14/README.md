# GI 11차 독립 재확인

코드 `10530853210c46f0c2d1391a73a85dfb82d7a528` · 문서 `8eefa098df09dbc5b0310f93fa6199c7ed5b3dc3`

요청문 SHA-256 `dedca6df8808c66fe827352e9088ba8ab989bcad1448fc9de46e2eade51c8cc2`

대상은 010 직접 판독과 인계, §19 두 면의 순차 제출, 실패 부모의 승계입니다. 실제 2단계 과학 출력을 열지 않았습니다. 이 묶음에서는 해당 출력을 모두 합성했습니다. 저장소 변경, 실제 계산, 클러스터 제출은 없습니다. 판정은 함께 넣은 codex_GI_reply 문서를 보시면 됩니다.

## 재현 방법

1. 새 폴더에 압축을 풀고 `python -B verify.py`를 실행합니다. Python 표준 라이브러리로 SHA256SUMS, 대상 소스와 결과표를 대조합니다. 성공 메시지에는 두 비정상 사례의 재현도 포함됩니다.
2. `python -B replay_core.py`는 오프라인으로 41개 묶음을 재실행합니다. Linux 또는 WSL 일반 사용자와 Python 3.12, Bash, GNU 도구, Git, requirements.txt에 적힌 패키지를 사용합니다. Python 최적화 옵션은 끄고 실제 스케줄러와 pw.x가 없는 환경을 쓰세요. 임시 디렉터리에서만 동작합니다. §19는 동봉한 블록의 지문을 검사합니다. 배포용 묶음에는 실제 UPF를 넣지 않았습니다. 실행기의 모의 시험은 대체 파일과 그에 맞는 지문을 씁니다.
3. 좁은 확인만 원하면 `python -B replay_core.py gi_gb gi_010 gi_shell gi_parent gg_cycles010 gg_shell gg_cycles gg_parent gg_norm`을 실행합니다.
4. 전체 원본 Git 객체가 로컬에 있을 때 별도로 `python -B full_from_git.py <저장소>`를 쓸 수 있습니다. 이 선택 경로는 Git 객체에서 허용한 파일만 임시 복사합니다. 이번에는 고정한 파일 사본에 fx_suite.py와 ga_mutants.py를 직접 실행했습니다. 이 선택 경로 자체는 시험하지 않았습니다.

## 읽는 법

- `pinned_files.json`에는 고정한 Git 객체와 지문이 있습니다. `offline/`은 독립 재현에 필요한 부분집합이며 원본 경로에 .txt를 붙였습니다. 프로젝트 일지에서는 §19에 쓰는 블록만 따로 뽑았습니다.
- `results/suite.json`은 49개 시험 묶음의 최종 종료 코드입니다. GG 5개와 GD 5개의 보관 스크립트는 원문과 대조했습니다. 요청대로 공용 ga_retry.py 및 ga_shell.py에서 대상 판과 지문을 맞추고 모의 01·02·04에만 정상 원자 수와 힘 블록을 보충했습니다. 03의 결함 입력은 유지했습니다.
- 부가 대조군 fr_runner, fu_runner, fx_shell, submit_repin은 첫 실행에서 구판 지문이나 구판 정상 출력 형식으로 실패했습니다. 모의 실행의 정상 출력과 지문을 현행 형식으로 맞추고 다시 실행했습니다. 원래 실패를 기대한 조건은 완화하지 않았습니다.
- `gi_gb`는 원본 GG 도구가 GB에서 직접 저장하지 않았던 두 셸의 ok_out을 추가 검사합니다. `gi_010`은 stress와 open에 정상, 한 줄 중복, 서로 다른 줄 중복, 누락, 비유한값 등의 변형을 적용합니다. `gi_shell`은 §19 모의 실행 및 재개, 헤더 지연 시 셸과 Python의 차이를 담았습니다. `gi_parent`는 입력 위치와 BFGS 경계를 추가로 검사합니다.
- `results/stage1_*.json`은 마감본의 바이트 대조, `fi_r0.json`은 탐침 재구성, `fr_pins.json`은 §19, `fm_joint.json`은 공용 도구 연동입니다. R0의 재현 성공은 110의 GPU 3장 구성이 거부된 사실까지 포함합니다.
- `results/flfofrfufxgagdgg176.json`은 손 변이별 검출기와 예외 여부입니다. 전체 변이와 원본 셸 시험은 41개 오프라인 재실행 묶음과 따로 계산합니다.
