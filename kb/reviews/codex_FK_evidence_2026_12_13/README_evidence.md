# FK 검증 자료

고정된 리포 사본과 별도로 사용하세요. 코드는 원격 HEAD `b5416097e`의 해당 파일들과 일치합니다. 코드 기준 `290ed5d8e`에 없는 FK 프롬프트도 해시로 검사하므로 재현 시에는 HEAD `b5416097e`의 LF 원본을 사용하세요. 아래 REPO는 그 사본의 루트입니다. 저장소를 편집하지 않습니다. 모든 주입값은 합성 자료입니다. 원본 계산 결과와 계정 정보는 포함하지 않았습니다.

Python·ASE·SciPy·NumPy 등 시험 환경에서 아래 명령을 실행할 수 있습니다. `fk_replay.py`는 저장소에 보존된 FH 스크립트 다섯 개를 원문 그대로 실행합니다. `replay/`는 실행 때 만들어지는 출력 폴더입니다. 동봉한 판정 기록은 `evidence/`에 따로 있습니다.

```sh
export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python fk_replay.py "$REPO"
python fk_plan_cli.py "$REPO" plan.json
python fk_seal_extra.py "$REPO" seal.json
python fk_rank.py "$REPO" rank.json
python fk_qe_probe.py "$REPO" --output qe.json
python fk_qe_full.py "$REPO" full.json
python fk_mut42.py "$REPO" mutations.json
```

- `pins.json`, `dependencies.json`, `verification.json`에 커밋·SHA-256·Git 객체 지문·실행 환경이 있습니다. 8개 대상 파일의 SHA-256과 총 35개 Git 파일 지문을 대조했습니다.
- `evidence/fh_replay_summary.json`은 보존된 시험의 판정 필드만 모은 것입니다. 과거 스크립트가 출력에 고정 기입하는 과거 커밋명은 현재 실행 핀으로 사용하지 않았습니다.
- `fh_plan` 원본은 처음부터 취약 동작을 기대하므로 새 코드의 첫 거부에서 멈춥니다. `fk_plan_cli`가 궤도와 hop 양쪽을 나눠 확인합니다. `replay_fe`는 보존된 FH 어댑터로 FE 12개를 확인합니다.
- `fk_mut42`의 대상은 FH 당시의 변이 튜플과 비교해 새로 생기거나 수정된 42개입니다. `index`는 0부터 시작합니다. 예외로 끝난 변이는 개별 기록의 `exception`을 보세요.
- QE 시험은 출력 형식을 흉내 낸 텍스트를 사용합니다. 실물 로그와의 대조나 계산은 수행하지 않았습니다. 예제의 원소 기호, 수치, 선발 목록은 테스트 조건입니다.
- 독립 검증은 별도 폴더에 압축을 푼 뒤 `sha256sum -c SHA256SUMS`로 하실 수 있습니다.
