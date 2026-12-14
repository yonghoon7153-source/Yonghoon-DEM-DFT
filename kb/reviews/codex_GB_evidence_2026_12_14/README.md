# GB · θ V1 단독 오프라인 재현

검토일 2026-12-14 KST. 원 요청서는 `offline/kb/reviews/`에 있으며, 판정과 수정 범위는 함께 제공하는 codex_GB_reply 문서에 있습니다. 재현 성공은 정상 사례와 문제 사례의 동작이 저장한 관측과 같다는 뜻입니다.

## 실행

ZIP을 빈 폴더에 풀고 그 위치에서 실행하세요. 첫 명령에는 Python 표준 라이브러리만 필요합니다. 재실행은 Linux 또는 WSL 일반 사용자 권한과 Bash, Git, GNU 기본 도구 및 미리 설치한 Python 패키지가 필요합니다. 검토 환경은 Python 3.12.3, NumPy 2.5.5, SciPy 1.18.1, ASE 3.30.0입니다. Python 최적화 옵션 없이, 실제 스케줄러와 pw.x가 없는 환경에서 실행합니다.

```sh
python -B verify.py
python -B gb_suite.py
python -B verify.py --rerun
```

기본 실행은 저장소·네트워크·실제 모델·GPU 없이 15개 묶음을 대조합니다. `gb_suite.py gb_extra`로 새 14개 합성 사례만 실행해도 됩니다. 결과는 rerun/에 생성됩니다. 전체 대조 시에는 위 세 명령을 순서대로 사용하세요.

## 해석

- `results/gb_extra.json`의 각 쌍은 동일한 체크포인트 바이트와 참조를 사용합니다. `alias`, `unit`, `dual`은 대조군입니다. `rich`는 로더가 실제로 선택한 전체 사전에 루트 추가 상태를 넣습니다. `legacy`, `split`, `prop`은 계산기에서 실제로 쓰는 모델과 검사기가 찾은 경로를 비교합니다. `evaluated_second_sha`는 평가 15회에서 직접 읽은 배열의 지문입니다. 이 파일에는 실제 물성값이 없습니다.
- 과거 시험 원본 두 개가 결과 JSON을 기록한 뒤 이전 동작을 기대하며 멈춥니다. `fv_live.py`는 132행 AssertionError, `fy_eval.py`는 승인이 거부되어 `passed`가 없는 경우 KeyError입니다. 스위트가 그 종료 지점을 확인하고, verify.py는 저장된 결과와 대조해 거부 동작 자체를 따로 판정합니다.
- `pins.json`에는 Git 객체와 요청서·코드의 지문, FV·FY·GB 러너 비교가 있습니다. `SHA256SUMS`는 목록 자체를 제외한 배포 파일을 검사합니다. 두 입력 디렉터리는 각각 17개 입력을 검증합니다. 2단계 계산 자료는 쓰지 않습니다.
- 원 검토의 총 20개 묶음 중 벌크 구조가 필요한 자체 시험 두 개와 변이 세 묶음은 결과를 포함했습니다. 해당 원본 구조에는 로컬 경로가 있어 배포에서 제외했습니다. 이 5개도 다시 실행하려면 코드 기준 커밋의 `db/structures/comp1_V0_k444.xyz` 원본을 별도로 가진 경우에 한해 아래 명령을 사용하세요. 실행 전에 원본 지문을 대조합니다.

```sh
python -B gb_suite.py --full-with-bulk "$BULK_XYZ"
python -B verify.py --rerun
```
