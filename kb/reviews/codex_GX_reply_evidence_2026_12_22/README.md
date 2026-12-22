# GX 독립 검토 재현

- 기준은 `claude/friendly-meitner-lldvar`의 `3b889b39f8ee37c7c7afe1439129b54f2ae7e327`입니다. 회신은 `GX_reply_codex.md`입니다.
- 기존 계산에 대한 새 순위나 실제 물성값을 만들지 않았습니다. 점수 예시는 판정 코드의 동작을 확인하기 위한 가상 입력입니다.
- `SHA256SUMS`는 자신을 제외한 ZIP 내 파일을 다룹니다. Linux에서 압축 해제한 폴더 안에서 `sha256sum -c SHA256SUMS`로 확인합니다.
- 사용 환경은 Linux, Python 3.12.3, NumPy 2.5.5, SciPy 1.18.1, ASE 3.30.0입니다. 도구의 문자열 구문과 심볼릭 링크 시험에 맞춰 Python 3.12 이상, Linux/WSL을 권합니다. 설치·원격 조회·과학 계산은 스크립트에 없습니다.

## 재실행

```sh
python3 -IB replay.py
```

ZIP에 들어 있는 원본 12개를 임시 경로로 복사해 Git 객체와 SHA-256을 확인합니다. 순열·비용·대조 결측·16개 추가 판독 사례와 원본 자가시험 185건을 다시 돌려 보관한 출력과 비교합니다. 표준 라이브러리만 있으면 `python3 -IB P/panels.py source` 및 `python3 -IB P/cost.py source`를 별도로 실행할 수 있습니다.

```sh
python3 -IB replay.py --git /path/to/local/repo
# 또는 해당 커밋의 LF 원본 파일이 이미 있다면
python3 -IB replay.py --source /path/to/pinned/tree
```

이 경우만 원장과 논문 노트를 추가로 사용합니다. 원본 29개의 지문을 확인한 뒤 `check`, 인용 20건, 카드·목록 시험 9건까지 재현합니다. Git 사용 시 로컬에 이미 있는 객체를 읽기만 합니다. 임시 경로 밖의 저장소는 고치지 않습니다. 원장 전체와 논문 노트, 출판사 그림은 ZIP에서 제외했습니다.

## 출력

- `T/check.log`, `T/selftest.log`, `T/env.txt`는 기준 커밋에서 받은 실제 결과입니다. `T/run.sh`는 전체 사본이 있을 때 처음 사용한 기록 명령입니다. 보관 출력에 쓰는 스크립트이므로 재현 시에는 위 replay.py를 사용하세요.
- `T/gx_audit.jsonl` 1–16행은 같은 입력 오류를 두 라벨 배치에서 반복한 시험입니다. 17–25행은 내부 검사와 원장 해시를 구분합니다. 마지막 20행은 노트 파일 내 인용 위치·일치 횟수·문구 해시입니다.
- `P/panels.tsv`의 p_joint는 한 열에서 모든 엄격 순서가 같은 가능성일 때의 비율입니다. G4 세 열의 독립성은 가정하지 않습니다. sensitivity는 의사결정 기준을 대체하지 않습니다. `P/cost.txt`는 카드의 단가 가정에 따른 환산이며 실측 비용이 아닙니다.
- `P/judge_missing.json`은 Na를 시험용 키로 쓴 모의 반례입니다. `L/`에는 판독 범위와 원출처가 있습니다. `pins_git.json`과 `pins_sha256.json`은 기준 사본 원본 51개, `L/zn_si_sources.tsv`는 Zn·Si 판독에 쓴 원본 7개(2개 중복)의 Git 객체를 기록합니다. 원도 검토는 사람이 했으며 재현 스크립트가 XRD를 해석하지 않습니다.
