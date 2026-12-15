# REIL-COBYQA-OPTS-v1 오프라인 검토 자료 — 대상 커밋 `cebca656cdbd1d32a9fef6ae3638f6211028de4c`

- **목적:** 검토 기기에 대상 커밋이 없을 때, 검토에 쓰는 파일이 대상 커밋 안의 바로 그 바이트임을 **네트워크 · 저장소 변경 없이** 확인한다. 검토 본문 (PROMPT) 은 그대로이고 이 자료는 접근 보충이다.
- **들어 있는 것:** `files/` (경로 = 저장소 경로 · 바이트 그대로 · 32 파일) · `objects/` (git 원 객체 — 대상 커밋 · 기준 커밋 `e17047d25d3ea77b15cce80c16c2f4da5e304815` · 경로의 트리 16) ·
  `MANIFEST.json` (파일마다 크기 · sha256 · git blob sha1 · 루트에서 그 파일까지의 트리 사슬) · `TREES.txt` (트리 원본을 사람이 읽게 푼 목록 — 대조의 근거는 이진 원본).
- **뺀 것:** 실자료 (`LFP_Data.xlsx`) · `util_LFP.py` 와 모든 사본 · `bms-balancing/reviews/` 전부 (앞 회차 회신 포함 — 앞 회차 지적은 원장 §176 대조표로 인용) · 그 밖의 저장소 파일 · 이력.

## 확인 방법 (git 이 있으면 저장소 밖 아무 폴더에서 · `-w` 없이 · 쓰기 0)

1. 커밋: `git hash-object --literally -t commit --no-filters objects/cebca656cdbd1d32a9fef6ae3638f6211028de4c.commit` 의 출력 = `cebca656cdbd1d32a9fef6ae3638f6211028de4c` · 그 파일 첫 줄 `tree 65f0d7120486662d82ecd0dd0bd362c88b4bff0d`.
2. 트리: `objects/*.tree` 마다 `git hash-object --literally -t tree --no-filters objects/<T>.tree` 의 출력 = 파일 이름의 `<T>`.
   `--literally` 가 필요한 까닭: `.gitattributes` 항목이 든 트리 (루트 · `bms-balancing`) 는 `--literally` 없이 하면 git 의 객체 검사가 그 blob 을 읽으려다 멈춘다
   (`gitattributesMissing`) — 해시 값은 같고 검사만 건너뛴다 (git 2.43 에서 16 / 16 확인).
3. 파일: `files/<경로>` 마다 `git hash-object --no-filters files/<경로>` 의 출력 = `MANIFEST.json` 의 `git_blob_sha1` (Windows 의 줄끝 변환을 막으려고 `--no-filters` 필수).
4. 연결: `MANIFEST.json` 의 `chain` — 루트 트리 `65f0d7120486662d82ecd0dd0bd362c88b4bff0d` 에서 시작해 각 트리 원본 안의 그 이름 항목이 다음 트리 · 마지막에 파일의 blob 해시를 가리킨다. 트리 원본은 이진
   (`<mode> <name>\0<20 바이트 해시>` 의 반복) · `TREES.txt` 는 같은 내용을 풀어 쓴 것. git 으로 보려면 새로 만든 빈 임시 저장소 (`git init <임시 폴더>`) 에서만
   `git hash-object -w --literally -t tree --no-filters <트리 파일>` 로 넣고 `git ls-tree <T>` 로 항목을 본다 (기존 저장소에는 쓰지 않는다).
5. 코드 변경 0 (본문의 `git diff e17047d cebca65 -- bms-balancing/scripts bms-balancing/tests` 빈 출력): 기준 커밋 `e17047d25d3ea77b15cce80c16c2f4da5e304815` 과 대상 커밋의 `bms-balancing` 트리에서
   `scripts` = `12d9e1f7e141616bd2344722139ed0b110a0d6ab` · `tests` = `a5ba27589dc3992da54dd46de70b4f74493fdc3f` 로 같다 (`MANIFEST.json` 의 `unchanged_since_base` · 두 커밋의 루트 · `bms-balancing` 트리 원본이 `objects/` 에 있다).

git 이 없으면 같은 해시를 직접 셈한다: `sha1(b"<type> <len>\0" + bytes)` (type = blob · tree · commit · len = 바이트 수의 10 진 문자열).

## 이 자료가 아닌 것

실행 지시가 아니다. `files/` 안의 스크립트 (`scripts/*.py` · `evidence/*/tools/*.py`) 를 실행 · import 하지 않는다 (본문의 금지 그대로). 시험 · 계산은 요청하지 않는다.
