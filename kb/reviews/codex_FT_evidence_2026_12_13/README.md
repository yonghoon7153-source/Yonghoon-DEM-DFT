# FT 오프라인 재현 안내

이 묶음은 Li₂S 양극 도핑 30칸 봉인과 0단계 진입을 검토한 자료입니다. 실물 계산이나 네트워크 조회 없이 합성 입력으로 코드의 판정만 시험합니다. 기존 결과를 확인하려면 먼저 같은 폴더의 `codex_FT_reply_*.md`를 읽어 주세요.

## 재현 방법

빈 폴더에 압축을 풀고 그 폴더에서 실행하세요. 무결성 검사는 Python 표준 라이브러리만 씁니다. 재실행 환경은 WSL Linux, Python 3.12.3이고 패키지 판은 `requirements.txt`에 있습니다. Python의 최적화 옵션은 끄고 실행합니다.

```sh
python verify.py
python replay.py --quick
python verify.py --compare --quick
```

두 번째 명령은 도구 6종, 보존한 과거 시험 및 추가 반례를 임시 사본에서 실행합니다. 세 번째 명령은 결과 JSON 15개를 항목별로 대조합니다. 실패 입력이 여전히 통과하는 현상도 재현 대상이므로 검증 스크립트 자체의 성공은 생산 승인을 뜻하지 않습니다.

변이 104개까지 다시 실행하려면 다음 두 줄을 사용하세요. 변이 구간은 동시 작업을 최대 6개까지 사용합니다.

```sh
python replay.py
python verify.py --compare
```

개별 재현은 아래처럼 실행할 수 있습니다. 각 스크립트의 첫 인자는 동봉된 소스 폴더이고 둘째 인자는 새로 쓸 JSON입니다. `ft_bridge.py`는 옆의 G0·G1 스크립트에서 합성 입력 생성 부분을 불러옵니다.

```sh
python ft_seal.py offline seal.json
python ft_g0.py offline g0.json
python ft_g1.py offline g1.json
python ft_bridge.py offline bridge.json
```

## 자료와 한계

- `pins.json`에는 코드 기준, 요청서 HEAD, 파일 SHA-256, Git blob ID, 기존 extract_gap 핀이 있습니다. `SHA256SUMS`는 자기 자신을 제외한 동봉 파일을 검증합니다.
- `offline/`에는 검토 대상 파일과 재현에 필요한 의존 파일·카드·시험만 담았습니다. 최초 검토에는 원본 결정 파일을 사용했습니다. 동봉한 `db/governance/decisions.json`은 해당 판독 경로에 필요한 결정 두 건의 관련 필드만 남긴 사본으로, 원본과 사본의 식별자를 분리했습니다. 전체 거버넌스 검증이나 저장소 전역 규약 검사는 이번 재현에 포함하지 않았습니다.
- `reference/`는 원래 대조 결과, `rerun/`은 다시 실행할 때 만드는 결과입니다. `checks.json`에 구판 원문 두 건의 종료 코드 1을 그대로 남겼습니다. `fn_manifest`는 얕은 참조를 기대하는 예전 단언에서 멈춥니다. 임시 사본만 `is not`으로 바꿔 깊은 복사와 나머지 시험을 확인했습니다. `fq_seal_extra`는 마지막 중복 키 입력을 새 판독기가 거부하며 보고서 저장 전에 멈춥니다. 임시 사본에서 해당 키의 ValueError를 확인한 결과가 `fq_seal_caught.json`입니다. 원문 및 검토 대상 제품 코드는 그대로입니다.
- `ft_seal.json`의 PP 시험은 서로 다른 합성 Zr 헤더에 대한 판독 차이를 확인합니다. 실제 PP 파일, 실계산 산출물, 개인 경로, 비밀키는 배포하지 않습니다.
- `mutations.json`은 FQ 31개, FN 36개, FK 32개와 기존 screen 색인 10·11·61·62·63을 각각 독립적으로 바꾼 뒤 도구가 지정한 실패 분류를 기록합니다. 이 집합의 전건 검출은 새 반례까지 검출한다는 뜻이 아닙니다.
