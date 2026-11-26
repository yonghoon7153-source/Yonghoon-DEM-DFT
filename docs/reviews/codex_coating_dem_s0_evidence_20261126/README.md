# 코팅 S0 숫자 검산 증거

`python -I -B -X utf8 verify_evidence.py`로 빈 임시 폴더에서 메모와 S0의 세 표를 재작성하고 제공본과 바이트를 비교한다. 같은 Python의 표준 수학 함수와 표기 정밀도를 사용한다. 시스템의 수학 라이브러리가 달라 끝자리의 표기가 다르면 표의 허용폭을 함께 대조한다.

| 파일 | 내용 |
|---|---|
| input_receipt.txt, receipt.py | 입력 ZIP·개정 2 단독 원문 대조. `python -I -B receipt.py <zip> <md>`에 수령한 두 파일 경로를 주면 원바이트를 확인한다. |
| s0_numbers.tsv, check_s0.py | 자유/전체/층 분모, 7고리, 긁개, 시간표, pp·pw 탄성 해와 비용. pp는 입자–입자, pw는 입자–벽이다. 같은 인쇄값을 두 접촉 가정에 대입한 행은 비교용이다. |
| gate_examples.py, replay.txt | 끝점·상대차 분모·비교 팔·창 첫 접촉·힘 사영의 작은 산술 예와 재현 출력. |
| memo/numbers.tsv, memo/assumptions.tsv, memo/recalculate.py | 메모의 148칸, 추가 가정별 민감도. 숫자와 계산을 앞선 같은 고정 메모의 검산에서 가져와 이번에 다시 만들었다. |
| literature.md, memo/bibliography.tsv, memo/sources.tsv | 인용된 값과 인쇄/판독 구분, 서지 23건, 사용한 고정 파일 식별자. |

입력 원자료 식별과 새 계산의 지위는 판정문 §1을 따른다. 실제 충돌, 측정, 코어 처리율 시험은 범위 밖이다.
