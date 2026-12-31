# HB · 오프라인 재현 자료

먼저 [HB 회신](HB_reply.md)을 읽어 주세요. [요청서](references/HB_prompt_for_codex_and_agy.md)와 같은 범위를 검토했습니다. 검토한 Git 커밋은 `fc73cc0aba756de6e879b4c5315a4ab2e6ec2734`입니다. 선택한 76개 파일의 Git blob, 크기 및 SHA-256은 [provenance.json](references/provenance.json)에 있습니다. 원 저장소가 없어도 다시 확인할 수 있습니다.

## 실행

압축을 짧고 쓰기 가능한 경로에 해제하고 `HB_evidence`로 들어갑니다. Python 최적화 플래그(-O, -OO)를 사용하지 마십시오. 아래 명령은 셋 중 필요한 하나를 선택합니다. Python과 라이브러리는 미리 설치되어 있어야 합니다. Windows에서는 python3 대신 python을 사용할 수 있습니다.

```sh
python3 -B replay.py --core
python3 -B replay.py
python3 -B replay.py --scale
```

- **--core**는 NumPy와 SciPy로 파일 지문, 유효한 결정과 규칙, 무도핑 자료 재계산, 배치 합과 기울기, 경계 및 기하를 검사하고 원 저자의 재판독과 부분합도 반복합니다.
- **기본**은 위에 ASE를 더해 판독기의 실제 결정 경로와 가상 입력 시험을 확인합니다. Linux에서는 원래 `metal_site.py read` 명령도 실행해 JSON을 바이트로 비교합니다. Windows의 원래 지문 목록 비교 실패를 확인한 뒤 시험 프로세스 안에서만 상대 경로 구분자를 통일합니다. 원본 파일은 바꾸지 않습니다.
- **--scale**은 기본 검사에 Numba를 더해 원 저자의 격자 모형 표까지 다시 계산합니다. 시간이 더 걸립니다. 보관된 자료와 이산 격자 모형의 산술만 다룹니다.
- 임시 파일은 이 폴더의 상위 폴더에 따로 만들었다가 자동 정리합니다. 자료를 원격으로 보내거나 양자 계산 실행기를 부르거나 학습 모형을 불러오지 않습니다. `snapshot` 안의 생산 명령을 실행할 필요가 없습니다.
- Linux Python 3.12.3 및 Windows Python 3.13.17에서 확인했습니다. NumPy는 각각 2.5.3과 2.5.5, SciPy는 1.18.1, ASE는 3.30.0입니다. Windows의 전체 검사에는 Numba 0.68.1을 사용했습니다. 버전에 따른 끝자리 차이는 숫자 비교에서 절대 5×10⁻⁸, 상대 10⁻⁹의 허용차를 둡니다. 원 판독 JSON과 저자의 표는 별도로 직접 비교합니다.
- POSIX 도구가 있으면 `sha256sum -c SHA256SUMS`로도 확인할 수 있습니다. 루트의 목록은 자기 자신만 제외합니다. 하위 폴더의 동명 목록은 원 저장소 자료입니다.

## 근거를 찾는 곳

| 확인 대상 | 실행 코드 | 저장 결과 |
|---|---|---|
| 원출력·에너지·주파수·탐색·구조 대조 | [recalc.py](tools/recalc.py) | [recalc.json](out/recalc.json) |
| 호스트 부분합·대칭 표지·회귀 민감도 | [arrangements.py](tools/arrangements.py) | [arrangements.json](out/arrangements.json) |
| 보정의 귀속과 금속별 경계 | [thresholds.py](tools/thresholds.py) | [thresholds.json](out/thresholds.json) |
| 기하 정렬·진동 바닥 변화 | [geometry.py](tools/geometry.py) | [geometry.json](out/geometry.json) |
| 자리 이탈·부피 검사·대조·누락·순서 반례 | [decision_probes.py](tools/decision_probes.py) | [decision_probes.json](out/decision_probes.json) |
| 원 판독 JSON과 격자 모형 표 | [replay.py](replay.py) | [Linux JSON](out/linux_read.json) · [격자 모형](out/arrangement_scale_replay.out) |
| 시험 환경 및 콘솔 요약 | [replay.py](replay.py) | [실행 기록](out/validation.txt) |

`recalc.py`는 원 판독기를 가져오지 않습니다. `arrangements.py`는 저자의 대칭 연산·자리 대응·병합 함수를 재사용합니다. 별도로 대칭군과 표지 중복, 가중 방식, 기준 변화의 영향을 검사했습니다. `decision_probes.py`는 원 판독 코드와 원 저자의 모의 객체를 사용합니다. 모든 금속값은 결함을 재현하기 위한 가상 입력이며 실제 계산 결과로 인용할 수 없습니다. 선택된 무도핑 파일을 바꾸는 시험은 임시 사본만 사용합니다.

[HA §4](references/HA_section4.md)와 [활성 결정 2건](references/two_active_decisions.json), [실행기 발췌](references/runner_L97-107.txt)는 지정 범위의 대조에 필요한 부분만 담았습니다. [논문 목록](references/papers.json)에는 확인한 공개 원문 식별자, 쪽, 그림·표, PDF 지문을 적었습니다. 논문 파일은 묶음에 없습니다. Kam SI 원본을 가지고 있다면 아래 선택 검사로 [S7 판독값](out/kam_s7.json)을 재현할 수 있습니다. 원 PDF의 지문과 PyMuPDF가 필요합니다.

```sh
python3 -B tools/kam_s7.py cm3c01793_si_002.pdf
```
