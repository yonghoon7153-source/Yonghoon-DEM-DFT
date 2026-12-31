# HF · 오프라인 재현 묶음

**[검토 회신](HF_reply.md)** · [동일 요청서](references/HF_prompt_for_codex_and_agy.md) · [기준 파일 지문](references/pins.json) · [의존 파일 지문](references/imports.json)

검토 기준은 `7f405becf6950106249a529f33aaef05f2c2f258`입니다. `snapshot/`에는 필요한 원본 파일만 담았습니다. 사용자의 작업 트리와 계산 경로를 쓰지 않습니다. 결정 원장은 해당 결정의 비준 상태와 카드 지문만 [발췌](references/decision_extract.json)했습니다. 원본 코드의 실행·업로드 기능은 재현 절차에 필요하지 않습니다.

## 재현 순서

압축 해제 후 `replay.py`가 있는 폴더에서 원하는 명령 하나를 실행하세요. 네트워크·Git·ORCA·g-xTB·GPU는 필요 없습니다. 파일 쓰기가 가능한 짧은 경로를 권합니다. Python 3.12 또는 3.13을 권하며 `-O`를 붙이지 마세요.

```text
python -B replay.py --quick
python -B replay.py
python -B replay.py --scan
python3 -B replay.py --scan --selftest
```

- `--quick`은 묶음과 원본 바이트를 대조하고, 비준 거부·봉인·좌표·이성질체·G0 중단점·가상 속도 계산을 확인합니다.
- 기본 명령은 대조군용 합성 출력 578개를 일시 생성하고, 판독 결과 29항목을 비교한 뒤 정리합니다. 실제 화학 계산 결과는 없습니다.
- `--scan`은 NumPy를 사용해 역방향 출발점, 교차 없는 곡선, 과거 로그를 다시 쓰는 반례까지 확인합니다. RDKit이나 xTB를 실행하지 않습니다.
- `--selftest`는 Linux/WSL의 Bash에서 원래 도구의 가짜 실행 시험 58개를 추가합니다. NumPy가 없으면 `--scan`을 생략하세요. 원본 시험은 실행 가능한 임시 저장 공간과 공백 없는 경로를 권합니다. `--temp-parent`로 임시 폴더 위치를 지정할 수 있습니다.

`MATCH`와 `REPRODUCED`는 검토 당시의 동작이 재현되었다는 의미입니다. **결함이 다시 나타나도 재현은 성공**하며 수정판의 통과 기준은 [회신](HF_reply.md) 마지막 절에 있습니다. 수치 비교는 소수점 연산 차이만 허용합니다. 재생성한 JSON을 저장된 결과와 대조합니다. CSV와 원래 로그는 묶음의 SHA256SUMS로 보존합니다.

## 증거를 볼 때

| 자료 | 확인할 내용 |
|---|---|
| [기본 검사](out/check.log) · [자가시험 전문](out/selftest.log) | 기준 세트와 기존 시험 결과 |
| [시작 구조 171개](out/structures.csv) · [경로 수](out/coverage.csv) · [금속 접촉](out/audit.json) | 파일에 이미 있는 좌표만 사용 |
| [불소 위치](out/g0_isomers.json) · [대조 그림의 위치와 지문](references/crop_index.json) | 문헌 도식은 사람이 판독. XYZ에서의 연결은 독립 계산. 논문 이미지는 재배포하지 않음 |
| [G0 중단점](out/g0_control.json) | 실제 `Runner.go`에 정상 기준값·기준 이탈·기술 오류를 각각 넣고 다음 요청 직전에 멈춘 모의 시험 |
| [판독기 시험](out/probes.json) | C0 대조, A 계열 게이트, B 계열 상태, C1–C7 출력, D 계열 선택·수식 |
| [스캔 시험](out/scan_probes.json) | 모의 경로와 실제 FEC 시작 거리 |
| [속도와 λ](out/kinetics.json) | 가상 X·Y 반례. 실제 분자에 대한 예측값으로 인용 금지 |

[재현 실행기](replay.py)는 `tools/`의 독립 시험 여섯 개를 호출합니다. [검토본 전체 지문](SHA256SUMS)은 자기 자신을 제외합니다. 논문명·URL·식·추가 검토는 회신에 있습니다. 원문 대조는 독립 판독이며 출판사 좌표 전수 복제는 포함하지 않습니다.
