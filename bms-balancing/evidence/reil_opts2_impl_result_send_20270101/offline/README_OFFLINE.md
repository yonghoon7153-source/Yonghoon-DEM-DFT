# REIL-COBYQA-OPTS-IMPL-RESULT 오프라인 검토 자료 — 대상 커밋 `4c2dcbc03bbb1ceef370777c5659902c1dfde5db`

- **목적:** 검토 기기에 대상 커밋이 없을 때, 검토에 쓰는 파일이 대상 커밋 안의 바로 그 바이트임을 **네트워크 · 저장소 변경 없이** 확인한다. 검토 본문 (PROMPT) 은 그대로이고 이 자료는 접근 보충이다.
- **들어 있는 것:** `files/` (경로 = 저장소 경로 · 바이트 그대로 · 990 파일) · `objects/` (git 원 객체 — 대상 커밋 · 경로의 트리 89) · `MANIFEST.json` (파일마다 크기 · sha256 ·
  git blob sha1 · 루트에서 그 파일까지의 트리 사슬) · `TREES.txt` (트리 원본을 사람이 읽게 푼 목록 — 대조의 근거는 이진 원본).
- **뺀 것:** 실자료 (`LFP_Data.xlsx`) · `util_LFP.py` 와 모든 사본 · `bms-balancing/reviews/` 전부 · 그 밖의 저장소 파일 · 이력.

## 확인 방법 (git 이 있으면 저장소 밖 아무 폴더에서 · `-w` 없이 · 쓰기 0)

1. 커밋: `git hash-object --literally -t commit --no-filters objects/4c2dcbc03bbb1ceef370777c5659902c1dfde5db.commit` 의 출력 = `4c2dcbc03bbb1ceef370777c5659902c1dfde5db` · 그 파일 첫 줄 `tree e4c45d221297aa0e388bb9983af37d3e001b6f40`.
2. 트리: `objects/*.tree` 마다 `git hash-object --literally -t tree --no-filters objects/<T>.tree` 의 출력 = 파일 이름의 `<T>` (`--literally` — `.gitattributes` 를 품은 트리에서 git 의 객체
   검사가 그 blob 을 읽으려다 멈추는 것만 건너뜀 · 해시는 같다).
3. 파일: `files/<경로>` 마다 `git hash-object --no-filters files/<경로>` 의 출력 = `MANIFEST.json` 의 `git_blob_sha1` (Windows 의 줄끝 변환을 막으려고 `--no-filters` 필수).
4. 연결: `MANIFEST.json` 의 `chain` — 루트 트리 `e4c45d221297aa0e388bb9983af37d3e001b6f40` 에서 시작해 각 트리 원본 안의 그 이름 항목이 다음 트리 · 마지막에 파일의 blob 해시를 가리킨다 (트리 원본은 이진
   `<mode> <name>\0<20 바이트 해시>` 의 반복 · `TREES.txt` 는 풀어 쓴 것). git 으로 보려면 새로 만든 빈 임시 저장소에서만 `git hash-object -w --literally -t tree --no-filters` 로 넣고
   `git ls-tree <T>` 로 본다 (기존 저장소에는 쓰지 않는다).

git 이 없으면 같은 해시를 직접 셈한다: `sha1(b"<type> <len>\0" + bytes)` (type = blob · tree · commit).

## 이 자료가 아닌 것

실행 지시가 아니다. `files/` 안의 스크립트 · 시험 파일을 실행 · import 하지 않는다 (본문의 금지 그대로).
