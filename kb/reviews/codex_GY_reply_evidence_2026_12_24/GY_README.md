# GY 독립 재현 자료
- 요청서 GY_request_body.md SHA-256 6fab81d8817bec8fced2d87c7fa269d784ae39dd83bd45f7b0e5abc3ff2ee372
- yonghoon7153-source/Yonghoon-DEM-DFT / claude/friendly-meitner-lldvar / bd1c70d1c3648ee762d0cc4f2d97edbb697118e2
- GY_reply.md가 정식 회신입니다. 인용 문헌의 원문 링크와 확인 범위는 그 안에 있습니다.
- pins.json은 코드·데이터 8개 원본의 Git blob ID와 SHA-256입니다. gy_literature.json은 대조한 노트·그림의 Git blob ID입니다. 논문과 저장소 전체를 재배포하지 않습니다.
- SHA256SUMS는 이 파일 자체를 제외한 ZIP 내 파일 전체를 검증합니다. ZIP을 풀고 이 폴더에서 실행합니다. 아래 시험은 Python 3 + NumPy만 사용합니다. -O로 실행하지 마세요.

## 독립 실행 (오프라인)
```sh
sha256sum -c SHA256SUMS
python -IB -X utf8 gy_audit.py
```
기준 입력은 excerpts.json입니다. 고정본에서 잘라낸 함수와 관련 행·수치만 담았습니다. gy_audit.json과 JSON 내용으로 대조할 수 있습니다. 순서·개행·부동소수점 마지막 자리는 환경에 따라 다를 수 있습니다. 01–05의 원본 기반 계산, 05의 기하학적 반례, 06–07의 순수 합성 시험, 08의 메모리 안 변경 시험, 09의 조건부 산술을 구분하세요. 장벽 합성 예는 물리 계산 결과가 아닙니다.

## 원본 재검증 (해당 커밋이 있는 로컬 사본 필요)
```sh
python -IB -X utf8 gy_audit.py --repo REPO_PATH --tests
```
또는 Git에서 추출한 LF 바이트 그대로의 8개 파일이 지정된 경로에 있는 폴더로 확인합니다.
```sh
python -IB -X utf8 gy_audit.py --snapshot SNAPSHOT_PATH --tests
python -IB -X utf8 gy_aspect.py SNAPSHOT_PATH
```
--repo 는 git cat-file 로 읽기만 합니다. --tests 는 스크립트 옆의 임시 폴더에서 원본 cells_check.py --selftest 및 --check를 실행합니다. 처음 실행한 출력은 selftest.txt 및 check.txt, 추가 기하 검사 출력은 gy_aspect.txt입니다. gy_aspect.py 는 위 커밋에서 가져온 파일에만 사용하세요. 격리 사본의 셀 열거 함수만 호출합니다. 전체 도구를 돌리거나 원저장소에 쓸 필요가 없습니다. 
