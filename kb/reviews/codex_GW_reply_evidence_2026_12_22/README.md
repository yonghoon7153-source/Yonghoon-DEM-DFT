# GW 독립 재검토 증거

[한국어 판정문](GW_reply_codex.md) · [문헌 대조](L/labels.md) · [사전등록 선택 목록](J/choices.md)

- 저장소 `yonghoon7153-source/Yonghoon-DEM-DFT`, 브랜치 `claude/friendly-meitner-lldvar`, 기준 `cd0a031482bf265ca27a54100fc797b6e74ef9ae`.
- `SHA256SUMS`는 ZIP 안에서 자기 자신을 제외한 모든 파일의 SHA-256입니다. `pins_git.json`과 `pins_sha256.json`은 대조에 사용한 원본 31개를 가리킵니다. Git blob ID와 파일 SHA-256을 구분합니다.
- `source/`에는 독립 기하·확률 재현에 필요한 카드, 목록, H2 CIF 세 파일만 원본으로 동봉합니다. 전체 논문 메모, 과거 원자료와 다른 도구는 포함하지 않습니다. 외부 문헌은 링크 및 판독 위치를 적었습니다.
- `G/`는 독립 기하·대칭 계산, 두 합성 판정 반례입니다. G 합성 예시는 카드의 표시 정밀도로 재현했습니다. `P/`는 독립 순열 수, 이상혼합과 등급, 구조 정보가 없는 점수의 반례입니다. P 보정은 수식으로 계산했습니다. `J/`는 원 도구 로그와 CLI 대조, 연결 예정 함수의 가상 입력 시험입니다. `edge.py`와 `route.py`는 필요한 순수 함수만 AST로 읽었습니다. `edge.py`의 FIRE는 마지막 스텝에 True를 돌려주는 모의 객체입니다. 실물 시뮬레이션 결과가 아닙니다.
- 독립 검토 판정에 외부 리뷰 답변을 사용하지 않았습니다. 스크립트는 생산 작업, 계산기 로딩, 외부 데이터베이스 조회 및 브랜치 조작을 수행하지 않습니다.

## 재현

압축을 푼 디렉터리에서 실행합니다. 첫 두 줄은 원 저장소 없이 가능합니다. Linux와 Python 3.12에서 확인했습니다.

```bash
sha256sum -c SHA256SUMS
python3 -IB replay.py
```

31개 원본이 있는 로컬 Git 저장소 또는 LF 원본 트리가 있으면 아래 둘 중 한 가지로 원 도구 시험까지 총 11개 출력을 대조합니다. 스크립트는 원본 지문을 확인하고 임시 폴더에서 실행합니다. 설치 환경은 `J/env.txt`에 Python, NumPy, SciPy, ASE 순으로 기록했습니다. H의 Python 3.12 문법과 기존 의존 패키지가 필요합니다.

```bash
python3 -IB replay.py --git /path/to/local/repo
python3 -IB replay.py --source /path/to/full/pinned/tree
```

`J/check.sh`는 검토 당시의 로그 생성 명령이며 출력 파일을 다시 씁니다. 자료 검증에는 위의 `replay.py`를 사용하세요. Windows 기본 줄바꿈과 패키지 버전에 따라 출력 형식이 달라질 수 있습니다.
