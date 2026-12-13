# FQ 재현 자료 · Li₂S 양극 도핑

리뷰 대상은 30칸 봉인과 0단계 진입입니다. 실제 계산값·실행 허가·새 비준 자료로 쓰지 마세요. 생산 계산기·원격 연결·MP 키·외부 저장소 없이 재현하게 구성했습니다. Python 패키지 자체는 포함하지 않습니다.

## 재현 방법

압축을 별도 폴더에 풀고 그 안에서 실행하세요. 시험 환경은 WSL Linux, Python 3.12.3이며 사용한 패키지는 requirements.txt에 적었습니다. UTF-8, 쓰기 가능한 임시 폴더가 필요합니다.

```bash
python verify.py
python replay.py --quick
python verify.py --compare --quick
```

변이 73개도 함께 실행할 때는 아래 두 줄을 사용합니다. 병렬 작업을 최대 6개 사용합니다.

```bash
python replay.py
python verify.py --compare
```

`replay.py`는 임시 폴더의 복사본만 사용합니다. 결과는 `results/`에, 원래 관찰은 `reference/`에 있습니다. 일치 검사는 결함까지 그대로 재현한다는 뜻입니다. 공식 도구의 성공과 구별하세요. 독립 파일 하나만 확인하려면 예컨대 `python fq_site.py offline site.json`을 실행합니다.

## 포함 범위와 검증

- `pins.json`에 커밋 관계, Git blob, SHA-256, 원문 위치와 B₂O₃ 체인 고정값이 있습니다. `offline/`은 검토와 재현에 필요한 파일만 포함합니다. 도구·카드·매니페스트의 8개 지정 SHA는 정본과 같습니다. 첨부된 FQ 요청서 원문은 `prompt/`에서 확인하세요.
- 원 리뷰는 Git 원본의 결정 장부로 진행했습니다. 배포 사본의 `offline/db/governance/decisions.json`에는 다른 연구 기록을 제외하고 필요한 두 결정의 식별자·상태·비준 선택만 남겼습니다. 원문과 축약본의 지문을 구분합니다. 축약본은 리뷰용입니다. 전체 장부를 포함한 기준 커밋의 LF 스냅숏이 있으면 `python replay.py /path/to/snapshot --quick`으로도 확인할 수 있습니다.
- FN 원본 세 스크립트는 보존된 SHA256SUMS와 대조합니다. `fn_manifest` 원본은 64행에서 옛 객체 동일성 단언으로 멈추는 것이 예상 결과입니다. 이어서 임시 사본의 그 단언 하나만 반대로 바꿔 나머지를 확인합니다. `fn_manifest_deepcopy.json`에는 두 번째 실행 결과가 있습니다. 내부 SHA256SUMS는 원 자료의 색인이라 미포함된 과거 파일도 나열합니다. 배포 ZIP 검증에는 최상위 파일을 사용하세요.
- `fq_seal_extra`는 MP 후보 선택·PP 입력 경계·B₀ 행 대응·중복 키, `fq_roles_extra`는 G0 구조·E2·E3 및 E4 기준, `fq_site`는 재구성 판정, `fq_qe_extra`는 G1 출처와 격자, `fq_controls`는 허용·초과 E2 대조와 동률·경로를 시험합니다. PW 문자열의 전자 수·고유값은 파서용 모의 수치입니다. 실험 데이터나 QE 계산 결과가 아닙니다.
- `mutations.json`은 원본 도구의 분류기를 사용합니다. FN 36, FK 32, screen의 기존 수정 항목 10·11·61·62·63(0부터 시작) 총 73개입니다. 전체 변이를 모두 실행했다는 뜻은 아닙니다. 이 범위에는 기존 자체 시험의 회귀 확인이 들어가며 차기 순위 단계의 정책 판단은 포함하지 않습니다.
