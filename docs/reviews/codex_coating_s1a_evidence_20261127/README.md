# 코팅 S1-A 개정 1과 S0 결과 독립 검산

기준일 2026-11-27. 제출 ZIP의 문서와 세 가지 보고 JSON, 로컬 Git에 이미 있는 두 커밋으로 수행했다. 새 입자계·덱·연구 결과를 생성하지 않는다. 사용자는 숫자·판독 정의의 검토를 요청했다.

| 파일 | 내용 |
|---|---|
| source_identity.txt | 입력 ZIP, 내부 목록, 8개 리포 파일의 Git 바이트 대조, 문헌 카드·접착식 참조 핀과 개별 신원 |
| s1_numbers.tsv | 문서 기재값·독립값·차이(독립−기재)·반올림 폭. 문서가 숫자를 제시하지 않는 파생량은 기재값이 비어 있음 |
| s0_tables.tsv | 보고서 행 번호와 팔·항목별 기재값, JSON 또는 재계산값, 허용 표시폭, 결과. 동일 측정의 반복 표기가 있음 |
| logic_examples.txt | 결정표 충돌, 삼체 사건·부착 분모·분리·투영에 대한 소형 반례와 수치 |
| literature.md | 지정된 11개 카드와 등록문 §0-1 대조 및 보조 참조 |
| check_s1.py / check_s0.py / check_logic.py / verify_source.py | 독립 산술·원자료 대조 및 반례 재현, 로컬 자료 신원 확인 |
| SHA256SUMS | 이 증거 ZIP 내 다른 파일들의 SHA256 |

재현은 표준 라이브러리 Python 3로 수행한다. 아래에서 `REQUEST.zip`은 1저자가 준 원래 ZIP이며, `reproduced`는 새 출력 폴더다. 원자료는 제출 ZIP에서 직접 읽는다. 원본 Git과 문헌 카드까지 검증하려면 두 고정 커밋을 이미 보유한 저장소의 실제 Git 디렉터리를 지정한다. 최신 Git의 `--no-lazy-fetch` 옵션을 사용한다.

```
python verify_source.py REQUEST.zip
python verify_source.py REQUEST.zip --git-dir LOCAL_REPO/.git
python check_s1.py reproduced
python check_s0.py REQUEST.zip reproduced
python check_logic.py reproduced
```

제출 당시 위의 전 과정을 반복해 산술표 두 개와 반례 출력의 바이트를 대조했다. `check_s1.py`의 접촉·비용 입력은 등록문의 해당 표에서 옮겼다. 초안의 주장과 같은 수치인지 독립 식으로 검산하며, 등록문에서 판정에 영향을 주는 조건·표본 정의는 사람이 원문과 대조했다. `check_s0.py`는 문서의 주요 인쇄 표와 이미 생성된 JSON의 요약을 검산한다. 원시 시계열 또는 전체 실행 영수증이 있어야 확인되는 값의 지위는 `not in supplied JSON`이다. `logic_examples.txt`는 합성 예이며 S0·S1의 새 관측이 아니다.
