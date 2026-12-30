# HC 독립 재현 자료

`HC_reply.md`가 회신 원문입니다. 검토 기준은 `claude/friendly-meitner-lldvar`의 `623032829ba00c2586aed2ef34d26503ad0713bd`입니다. 요청서의 SHA-256은 `3cde7c18ec617c30bde5185539b07b9acb3e46d0439a3fdf0344360a1e566faf`입니다.

## 1. 저장소 없이 검산하기

ZIP을 쓰기 가능한 별도 폴더에 풀고 `HC_evidence`에서 아래 한 줄을 실행하십시오. Python에 NumPy와 SciPy가 설치되어 있어야 합니다. 인터넷과 GPU가 필요 없습니다. 검증에 assert가 쓰이므로 최적화 옵션을 끄십시오.

```text
python -B tools/replay.py
```

검증기는 `SHA256SUMS`에 적힌 각 파일을 확인하고 임시 하위 폴더에서 일곱 결과 파일을 다시 만듭니다. 저장 결과와 수치를 비교하고 판독기 발췌본의 모의 판정을 원본 코드 호출 기록과 다시 대조한 뒤 임시 폴더를 지웁니다. 일반 수치 비교는 절대 허용차 1e-7과 상대 허용차 1e-12를 사용합니다. 판독기 두 기록은 소수점 여덟 자리로 통일한 뒤 객체 전체가 같아야 합니다. 확인한 환경은 `out/reader_pins.json`에 있습니다.

## 2. 읽는 순서

- `data/source_pins.json`과 `out/reader_pins.json`에 원본과 독립 검산의 연결, 원판 판독기 두 번, 제공한 추가 검사, 실물 대상 명세, 비준 상태, 계획 변형 시험이 있습니다. 원본 검사는 아래 별도 절차가 필요합니다.
- `data/ledger.json.gz`는 1단계와 선행 자료의 계산에 필요한 열만 추린 JSON입니다. `tools/recompute.py`는 원소 수지로 선형계획을 다시 풀고 C*, 해리 상태, 경로, G3·G4와 D14를 복원한 뒤에만 `data/reference_rank.json`을 엽니다. G0·G1은 선행 판정을 입력으로 씁니다. 결과는 `out/rank_check.json`, `out/e1_states.json`, `out/key_terms.json`입니다.
- `tools/geometry.py`와 `out/geometry.json`은 여섯 후보의 이상격자 대칭과 경로 연결을 봅니다. `min_more_edges_from_escape`는 기록의 첫 탈출 변 끝에서 선택한 방출 배치의 어느 대칭상까지든 필요한 최소 추가 홉 수입니다. 실제 동역학을 추정하지 않습니다.
- `data/r2_peaks.json`은 이전에 끝난 0단계의 내부 이미지별 반복 자료입니다. `out/r2_audit.json`에 반복마다 가장 높은 내부 이미지를 선택한 결과가 있습니다.
- `data/judge_inputs.json`과 `data/stage2_excerpt.txt`는 원판의 대상 정보와 판정 함수 발췌입니다. `tools/probe.py`의 입력은 반례용 합성값입니다. `out/live_probes.json`은 실제 기준 커밋의 함수 호출, `out/offline_probes.json`은 발췌 함수에 최소 대역을 붙인 결과입니다. 두 출력의 live는 원판 코드라는 뜻입니다. 이 파일들에는 2단계 실측이 없습니다. QE 파싱, 파일 재시작, 실제 하드웨어를 시험한 범위도 아닙니다.
- `out/sensitivity.json`은 셀별 비교 범위, 결합 항 단독 검사, B 반례, 잡 수, 논문 표의 재산술입니다. `data/literature.json`에는 확인한 발췌 그림의 지문과 Sjølin 표의 파생 비율이 있습니다. 논문 원문과 그림은 재배포하지 않습니다.

## 3. 선택 사항 — 지정 커밋에서 다시 추출하기

별도의 증거 폴더 사본에서만 아래 순서로 실행하십시오. `ROOT`를 해당 커밋의 원본 LF 바이트를 가진 절대 경로로 바꿉니다. 저장소 외부에서 실행하고 ASE와 spglib도 준비합니다. 추출은 사본의 `data`와 `out`을 갱신하므로 ZIP 원본의 지문 검사는 원본을 푼 다른 폴더에서 수행하십시오.

```text
python -B tools/extract.py ROOT data
python -B tools/literature.py ROOT
python -B tools/r2.py --extract ROOT
python -B tools/verify_live.py ROOT
python -B tools/recompute.py
python -B tools/geometry.py
python -B tools/probe.py
python -B tools/sensitivity.py
```

원본 확인은 등록된 데이터와 판독기만 읽고 이 폴더에 기록합니다. `verify_live.py`의 `targets` 호출은 잡 명세만 얻습니다. UMA·DFT 실행이나 제출 명령은 없습니다. OS에 따라 줄바꿈 및 환경 지문은 달라질 수 있어 LF 변환본과 원시 바이트를 따로 기록합니다. `SHA256SUMS`에는 자기 자신을 제외한 파일이 들어 있습니다.
