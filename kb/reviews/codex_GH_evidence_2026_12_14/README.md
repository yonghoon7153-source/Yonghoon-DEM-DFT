# GH · θ V1 오프라인 재현 자료

검토 대상은 `6463ae555b829cdf8853d9c2533373a9f03c4724`입니다. 요청서 커밋은 `dcc92997dcde8e2b36ea8918c514216e96398afd`, 요청서 SHA-256은 `02b0162e82f2c57966463e7d31e2dbd5fe249200167d10e7430d488f6262624d`입니다. 동봉한 회신에 판정과 한계를 적었습니다.

## 실행

새 폴더에서 압축을 푼 뒤 아래 명령을 실행합니다. 첫 명령은 Python 표준 라이브러리로 묶음의 지문과 기록된 결과를 검사합니다. 나머지는 Linux 또는 WSL 일반 사용자 권한, Git, Bash, GNU 기본 도구 및 설치된 Python 패키지가 필요합니다. Python 최적화 옵션을 끄고 실제 클러스터 명령과 pw.x가 없는 환경에서 실행합니다. 사용한 오프라인 환경은 Python 3.12 계열, NumPy 2.5.5, SciPy 1.18.1, ASE 3.30.0입니다.

```sh
python -B verify.py
python -B gh_suite.py
python -B verify.py --rerun
```

기본 재실행은 23개 묶음입니다. V1 산출물 판정과 구조 결합을 검사하며 생산 모델·GPU·저장소·네트워크가 필요 없습니다. 재현 성공은 정상 사례와 오승인 사례가 저장한 결과에 일치한다는 의미입니다. 모의 모델에서 확인한 현상으로 실제 ibb 모델의 구조나 결과를 추정할 수 없습니다.

## 주요 파일

- `results/ge_containers.json`, `ge_state.json`, `ge_owners.json`은 저장소에 보존된 GE 스크립트의 원시험 71건입니다. `gh_attr.json`은 상속한 속성, 슬롯, 지연 오류, 정상 동적 속성 등 14건입니다.
- `results/gh_read.json`의 alt_none, alt_mismatch, alt_nopeek_mismatch, alt_inner_mismatch를 비교하세요. `gh_meta.json`의 outer_extra와 inner_ordered는 최상위 형식과 순수성의 경계를 검사합니다.
- `results/gh_target.json`의 pure_none, pure_mismatch, pure_late는 파이썬 원시 목록 형태로 저장한 추가 상태를 모델에서 배열로 복원한 경우입니다. 직접 배열을 넣은 direct 계열이 대조군입니다. 루트 ndarray 시험은 모의 torch를 사용했습니다. 실제 PyTorch 로드 호환성을 시험한 결과로 해석하지 마세요.
- 정상·변형 쌍은 동일한 두 배열의 바이트를 쓰고 합성 로더의 디코딩 방식을 정해 사용합니다. 해시 비교는 각 쌍 안에서만 하세요. 판정 전후의 검증 플래그와 파일·검증 지문 및 평가에 사용한 두 번째 배열의 해시를 대조할 수 있습니다.
- `gh_differential.py`는 시스템 임시 폴더에 한정해 네 가지 추가 검사를 적용한 대조 실험입니다. 원본과 해시를 다시 대조합니다. 이 검사는 허용 형식을 보수적으로 좁힌 진단용 예시로, 실제 형식 호환성을 보장하지 않습니다. 209개 사례 중 오승인 변형 21건은 모두 차단됐고 종전 GE 71건, GB 14건, FY 11건 및 GH 속성 시험 14건의 주요 판정은 그대로입니다. 이전에 통과한 비허용 형식의 정상 대조 일부도 함께 거부됩니다.
- `fv_live.py`와 `fy_eval.py`는 결과 JSON 기록 뒤 종전 기대값에서 멈춥니다. gh_suite.py는 해당 오류 위치를 검사하고 verify.py가 JSON의 실제 판정과 거부 상태를 별도로 확인합니다.

전체 28개 묶음 중 벌크 구조가 필요한 자체 시험 2개와 변이 3개의 결과는 ZIP에 포함했습니다. 해당 구조 파일은 경로 정보가 있어 제외했습니다. 코드 기준 커밋의 `db/structures/comp1_V0_k444.xyz`를 이미 보유한 경우 아래처럼 전체를 다시 검사할 수 있습니다. 읽기 전에 해당 파일의 SHA-256을 대조합니다.

```sh
python -B gh_suite.py --full-with-bulk "$BULK_XYZ"
python -B verify.py --rerun
```
