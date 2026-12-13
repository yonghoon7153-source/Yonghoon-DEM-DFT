# FN 재현 자료 · 2026-12-13

동봉한 회신의 반례는 합성 입력·구조 열거에서 나온 판독 결과입니다. 생산 결과나 후보 추천으로 사용하지 마세요. 전체 원격 저장소, 계산 파일, 실행 환경, 캐시, 임시 작업 경로는 포함하지 않습니다. `SHA256SUMS`로 각 파일을 대조할 수 있습니다.

## 실행

원본 ZIP은 보존하고 별도의 복사본에서 실행하세요. REPO는 `agy/evac-2026-12-09`의 `73697f0f5` Git 원본 바이트를 보존한 디렉터리입니다. 기준 코드 `987bf17d1`에 뒤이어 추가된 FN 요청서도 해시 목록에 포함돼 있습니다. 자동 CRLF 변환을 끄고 Python에 저장소 테스트 의존성(NumPy, SciPy, ASE 등)을 준비해야 합니다. WSL에서 원본과 변이를, Windows에서 추가 판독 시험을 실행했습니다. 아래 예시는 Bash입니다.

```bash
sha256sum -c SHA256SUMS
export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export HF_HUB_OFFLINE=1
REPO=/path/to/snapshot
python fn_replay.py "$REPO"
python fn_continue.py "$REPO"
for name in manifest g0 qe rank shell_count
do
  python "fn_${name}.py" "$REPO" "fn_${name}.json" || exit 1
done
python fn_mutations.py "$REPO"
```

## 기록 해석

- `pins.json`은 비교한 커밋·Git blob·SHA-256입니다. `fn_replay.py`가 42개 blob과 요청서의 해시 8개, FK의 보존된 스크립트 해시를 먼저 검사합니다.
- `results/replay.json`은 원본 실행의 종료 상태입니다. 개별 stdout·stderr는 재실행 때 로컬에만 생깁니다. 세 원본의 조기 종료는 `results/continue_*.json`과 함께 읽으세요. `fn_continue.py`는 임시 시험 사본의 과거 성공 가정과 오류 기록만 바꿉니다. `results/replay_fe.json`은 FH에 보존된 FE 어댑터의 실행입니다.
- `fn_manifest`는 합성 정상 입력, CLI와 직접 파일 변경, 마지막에 별도 Python 객체 공유 시험을 포함합니다. `fn_g0`는 G0·G1, `fn_qe`는 구조 및 텍스트 판독 대조입니다. 81원자 예의 전자·띠 필드는 FK의 모의 값이며 구조 변위에 대한 점군과 대표점만 검증합니다.
- `fn_rank`는 후보 29종의 합성 전체 목록을 사용한 CLI, 임시 원장에 대한 직접 호출, 구조 열거를 포함합니다. `fn_shell_count`는 거리에서 이웃을 다시 구한 별도 검사입니다.
- `results/mutations.json`은 screen·neb 대상 228개를 임시 복사본에서 하나씩 바꿔 저장소의 `classify_red`로 분류한 결과입니다. `exception`은 예외 또는 정상 시험 요약 누락입니다. `expected_fail`은 해당 분류기가 잡은 시험 실패이며 모든 변이의 의도와 실패 이유가 일치한다고 보증하지 않습니다.
- 스크립트 성공은 관측 기록 완료를 의미합니다. 수정 후에는 회신에 명시한 잘못된 입력이 거부되는지와 정상 입력이 유지되는지를 각각 확인하세요.
