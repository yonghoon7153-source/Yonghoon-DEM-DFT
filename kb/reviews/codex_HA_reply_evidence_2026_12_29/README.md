# HA 독립 검토 재현 안내

코드나 원장을 수정하지 않았습니다. 이 자료는 논문 도표의 수치 검산과 기하·열역학 식의 일관성 점검입니다. 새 원자계산 결과를 담지 않습니다. 인용된 표와 외부 근거의 직접 확인 범위는 HA_reply.md를 보세요.

## 오프라인

압축 해제 폴더에서 Python 3.12 표준 라이브러리로 실행합니다. assert가 켜진 기본 실행을 사용하세요. 결과는 표준 출력의 JSON이며 같은 이름의 .json이 동봉된 기대 결과입니다. 줄끝은 LF로 비교하세요. 운영체제별 수학 라이브러리의 마지막 자리 차이는 가능합니다.

```text
python -IB -X utf8 HA_checks.py
python -IB -X utf8 kam_check.py
python -IB -X utf8 supplement.py
```

- HA_checks.py는 원본에서 에너지와 주석을 제외한 host_geometry.xyz로 조성·기하를 확인합니다. 균형식·유리수 꼭짓점·경계·합성 반례는 별도로 계산합니다. P는 원소 인과 자리 모형 양쪽을 가리킬 수 있으므로 문맥을 확인하세요.
- inputs.json은 대상 커밋과 원본 파일 식별자, 문헌 메모 대조 기록입니다. 기본 실행은 기록의 개수와 결과를 검사합니다. 커밋을 보유한 로컬 저장소가 있으면 HA_checks.py 뒤에 저장소 최상위 경로를 추가해 Git 객체에서 직접 대조할 수 있습니다. 이 검토에서는 원격 커밋의 해당 파일들을 읽어 대조했습니다.
- kam_check.py는 공개 구조 항목과 도표의 좌표를 내장합니다. S7의 723·823 K는 700–800·800–900 K 사이에서, S8은 720–730·820–830 K 사이에서 선형 보간합니다. 별도 비교인 공개 원고 Fig. 15 적분은 0 K 상수 0 가정입니다. 수치 출력의 많은 자릿수는 재현용입니다.
- supplement.py는 동봉한 kam_check.json을 읽고 반응 눈금 민감도, 문장 교집합, 동률, 탐색과 재절단 등 합성 사례를 출력합니다. 임의 예시 숫자는 측정값이 아닙니다.
- SHA256SUMS는 자기 자신을 제외한 내부 파일 전부의 SHA-256입니다. sha256sum -c SHA256SUMS로 확인할 수 있습니다.

## 공개 자료를 직접 대조할 때

공개 자료 원본은 ZIP에 포함하지 않습니다. 아래 순서로 파일 세 개를 준비해 pdfplumber 0.11.9가 설치된 Python에서 실행하면 SHA-256, 에너지 항목과 도표 벡터를 원본에서 직접 대조합니다. 원본 지문은 kam_check.json의 source_sha256 순서입니다.

1. [SI 1 구조와 전자에너지](https://ndownloader.figshare.com/files/42859865) → SIraw.zip
2. [SI 2 도표](https://ndownloader.figshare.com/files/42859868) → SIcheck.pdf
3. [공개 원고](https://arxiv.org/pdf/2307.00878) → preprint.pdf

```text
python -IB -X utf8 kam_check.py SIraw.zip SIcheck.pdf preprint.pdf
```

위 세 원본 대조와 기본 모드의 결과가 같은지 함께 검증했습니다. 출판사나 원고 제공자가 파일을 갱신하면 지문 확인 단계에서 정지합니다.
