# GJ · θ V1 단독 오프라인 검증

코드 `10530853210c46f0c2d1391a73a85dfb82d7a528` · 문서 `8eefa098df09dbc5b0310f93fa6199c7ed5b3dc3` · 브랜치 `agy/evac-2026-12-09`.

요청문 SHA-256은 `c2c1ee8bea5cc5ba051e3bdfcf1691cbc47fe0ddd65ef6b390db022de7197054`입니다. 회신과 시험 기록을 함께 담았습니다. 실제 체크포인트·생산 UMA·DFT·GPU·클러스터는 사용하지 않았습니다.

## 오프라인 실행

새 폴더에 압축을 풉니다. 첫 명령은 Python 표준 라이브러리로 입력 지문과 기존 결과의 의미를 검사합니다. 다음 두 명령은 Linux 또는 WSL 일반 사용자로 실행합니다. Bash와 Git, GNU 도구, Python 3.12 환경을 사용했습니다. 패키지는 NumPy 2.5.5, SciPy 1.18.1, ASE 3.30.0입니다. 실제 클러스터 명령과 pw.x가 없는 환경에서 Python 최적화 옵션을 끄고 실행하세요.

```sh
python -B verify.py
python -B gj_suite.py
python -B verify.py --rerun
```

기본 재실행은 26개 시험 묶음입니다. 전체 재실행에만 필요한 원본 bulk 파일은 배포하지 않습니다. 이 파일이 로컬에 있으면 두 번째 명령으로 `python -B gj_suite.py --full-with-bulk <comp1_V0_k444.xyz 경로>`를 사용할 수 있습니다. 지문 일치가 필수입니다. 이 선택 명령 자체는 별도 시험하지 않았습니다. 최초 검증은 고정된 원본 파일을 별도 사본에 모아 31개 묶음을 실행했습니다. 변이 57건은 기존 θ 도구의 시험이며 이번에 추가된 순수 상태 대조를 직접 변이한 수가 아닙니다.

## 판독 안내

- 한정 재현은 `python -B gj_suite.py gj_lock gj_meta gj_arrays gj_guard`로 가능합니다. 일부만 실행하면 전체 대조용 `--rerun`은 사용할 수 없습니다.
- `gj_lock.py` 24건과 `gj_meta.py` 15건은 실제 V1 명령 진입점에 CPU 모의 로더·계산기를 연결합니다. `results/gj_lock.json`에서 renamed_none과 renamed_mismatch의 file_sha, weight_transform, 가중치 지문, 검증 플래그, evaluated_second_sha, passed를 비교하세요. 충돌 재현은 collision_mismatch와 reverse_mismatch를 비교하세요. `results/gj_meta.json`의 innerfirst와 outerfirst는 루트 키에서 같은 현상을 검사하며 bufferalias는 복원된 버퍼를 검사합니다.
- `gj_arrays.py`는 크기가 같은 스칼라와 길이 1 배열의 형상 문제 8건입니다. `gj_guard.py`는 임시 사본에서만 정렬 충돌과 키 집합 검사를 추가합니다. 유일한 예외는 체크포인트에만 있는 정수 version 단일 항목 사전입니다. 루트 키에만 이를 허용하면 GE ordered_none이 막혀 모듈 키도 같은 형식을 허용했습니다. 이 실험은 정상적인 버전 정보와 계산 상태를 구분할 필요성을 보여 줍니다. 실제 모델에 해당 예외가 적합한지는 별도 확인이 필요합니다.
- `results/gj_guard.json`은 가상 수정 후 248건을 기록합니다. 기존 209건은 GH 113, GE 71, GB 14, FY 11의 합입니다. 추가 39건 중 대응이 불분명하면 정상값이어도 보류합니다. verify.py는 기존 결과 일치뿐 아니라 새 오승인 사례가 모두 봉인 전에 막히는지도 확인합니다.
- `fv_live`는 과거 오승인 자체를 요구하는 마지막 단언, `fy_eval`은 거부된 결과에서 passed를 조회하는 부분 때문에 각각 AssertionError와 KeyError로 끝납니다. 둘 다 원문을 보존했습니다. gj_suite.py가 해당 종료 위치를 확인하고 verify.py가 먼저 저장된 JSON 각 6건과 5건을 현행 조건으로 검사합니다.
- `pins.json`에는 고정한 Git 객체와 SHA-256 및 판별 대상이 있습니다. `offline/`은 재현에 필요한 Git 원문에 .txt를 붙인 사본입니다. 검증 성공은 오승인 재현을 포함한 결과 일치를 뜻합니다.
