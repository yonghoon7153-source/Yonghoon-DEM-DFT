"""REIL C4-ENV 재구축 실행기 (요청 ID `REIL-C4ENV-REBUILD` · 2a) — 재구축 요청서 (`request_rel` · §3-3) 의 argv 를 순서대로 그대로 부른다.
v3 실행기 (`reil_c4_env_reseal_run.py` · 11 월 실행 증거 `NE/00_runner.py` 와 짝 · 고치지 않음) 를 바탕으로 한 새 세대다 (요청서 §3-5 · D2).
바깥 하네스 (`reil_c4_env_rebuild_harness.py`) 만 이 파일을 부른다.

  /usr/bin/python3.11 -I -B bms-balancing/scripts/reil_c4_env_rebuild_run.py precheck   읽기만 (쓰기 0 · 디렉터리 생성 0) · 결과 = stdout JSON
  /usr/bin/python3.11 -I -B bms-balancing/scripts/reil_c4_env_rebuild_run.py run        S0–S10 1 회
  (-I · -B 둘 다 없으면 시작하지 않는다 — -B 는 저장소 안 pyc 쓰기를 막는다)

- 경로 (D1 (A) · 요청서 §3-2): venv 를 11 월과 같은 경로 문자열 `SP₀/reil_env18/venv` 에 다시 만든다. `SP₀` 는 **다시 만든 경로 문자열**이고 이전 컨테이너의
  파일이 아니다. `SP₀` 한 단계는 하네스 precheck 가 만든다 (절차 전체의 첫 쓰기 — 부모가 없거나 `SP₀` 가 이미 있으면 거기서 쓰기 0 · rc 2). 이 실행기는
  precheck · S0 에서 `SP₀` 의 부모 있음 · `SP₀` 가 링크 아닌 디렉터리 · 그 안이 하네스 출력 `c4env18r_outer` 하나뿐 (`R` · `c4e1` · `c4a` 없음) · `R` · `E2` 없음을
  보고, 하나라도 어긋나면 쓰기 0 으로 rc 2 다 (다른 경로 fallback 없음 · A → B 자동 전환 없음).
- 승인은 원장 (`REIL_PREREQUISITES_STATUS_20261004.md`) 안의 **새 울타리** (```c4env-rebuild-approval · kind `C4ENV_REBUILD_EXECUTION`) 블록 **하나** 에서
  읽는다 — 11 월 울타리 (```c4env-reseal-approval · §145) 는 세지 않는다. 칸: 요청서 경로 · sha · 요청 커밋 · 이 파일 · 하네스 · 부르는 고정 도구 넷
  (대조기 `K` · 프로필 스크립트 `Pf` · 환경 게이트 `G` · `env_profile.py`) 의 sha · 사용자 원문. 요청서 경로는 이 파일이 고정한다 (`request_rel`).
  (v3 그대로) 도입 커밋의 블록 본문 = HEAD 의 블록 본문 · 블록 커밋 ≠ 요청 커밋 · 요청 커밋의 요청서 sha = 블록의 sha 를 본다 (도입 뒤 승인 대상이 바뀌면
  새 승인). 이 파일은 승인 값을 품지 않는다 — 자기 sha 를 품을 수 없기 때문이다 (C4-A v4 §4-2 의 승인 블록 선례).
- 옛 C6 봉인 `NS` (`reil_c6_rebuild_20261124`) 는 읽기만 한다 — 새 봉인 · 봉인 폴더 쓰기 0. S7 emit 은 저장소 밖 비교용 `PR` = `R/probe_emit` (봉인 아님) ·
  S8 = `Pf check NS` · S9a = K records + RECORD 34 ↔ 11 월 보존 원문 (`NE`) 바이트 · S9b = K seal (비교용) · S9c = `PR` ↔ `NS` 11 파일 바이트 + 옵션 변경 0 장치 ·
  S9d = 환경 게이트 `G` (rc 0 · 대상 8). S10 은 기록 폴더 `E2` 만 커밋한다.
- 옵션 변경 0 (§4-4): S7 · S8 시작 전 `Pf` sha = 고정값 · S9c 에서 비교용 `COBYQA_OPTIONS.json` 의 바이트 sha = 고정값 · `initial_tr_radius` planned "1.0" ·
  구현 파일 넷 (`models.py` 없음). 하나라도 어긋나면 멈춘다 (§4-3 20).
- RECORD 밖 파일 (D5 · §4-3 21): 실행 경로 관련이든 아니든 하나라도 있으면 멈춘다 (11 월의 '채택 보류' 를 멈춤으로 · 게이트 `G:333–334` 와 같은 기준).
- 재시도 · 다른 경로 · 다른 interpreter · 추가 명령 없음. 실패하면 **첫 원인** (`STOP.json` · 한 번만 씀) 과 확보한 기록을 남기고 멈춘다. S8 이 `check OK` 가
  아니면 `PR` 의 다른 파일 사본을 `E2/07_probe_diff/` (README: 봉인 아님 · 비교용) 에 두고 S10 기록까지 간다 (§4-3 17).
- 시간: 자식마다 timeout = min(단계 배정의 남은 몫, 전체의 남은 몫) · 넘으면 프로세스 그룹째 끊는다. 실행기 안의 순수 Python 작업 (해시 · du ·
  바이트 대조 · 기록 쓰기) 은 도중에 끊지 못하고 **끝난 뒤** 초과를 잡는다 — 상한에서는 바깥 하네스가 실제 단계까지 자손 전부를 끝내고 확인한다.
- 자식 env (검토 §137 ENV18-N1 · v3 그대로): 비밀 형태 이름 · `PIP_CERT` 밖의 `PIP_*` · `REQUESTS_CA_BUNDLE` · `CURL_CA_BUNDLE` · `SSL_CERT_FILE` ·
  `SSL_CERT_DIR` · `PYTHONUNBUFFERED` 밖의 `PYTHON*` (v5 — v3 · v4 는 이름 넷만) · `SSLKEYLOGFILE` (v5) 을 뺀다 (이름만 기록). 실행기 자신의 env 는
  정리하지 않는다 — 실행기가 부르는 git 의 env 는 `Run.git` 이 따로 정한다 (v5 판 · 아래).
- S10 (v3 그대로): `10_end.json` 은 커밋 **전** 기록 (PRE_COMMIT · S10 PENDING) 이다. 커밋 결과 · S10 끝 · 한도 판정은 커밋 **밖**
  `SP₀/reil_env18/11_after_commit.json` 에 쓴다. 못 얻은 값은 null 로 둔다. index: precheck · S0 와 S10 의 커밋 단계 전에 실제 index 에 스테이지된 변경이
  있으면 거부한다 (사용자 스테이지는 건드리지 않는다). (v3 판 · CE-B5) `add` 는 격리 index 에 한다 — 스테이지 집합 = `E2` 파일, 새 커밋의 변경 집합도 같아야
  한다 (아래). 자식 정리의 KILL 뒤 대기도 유한하다 (5 s).
- (V3-N1 · v3 판에서 범위를 바로 적음 · CE-N2) **이 실행기가 직접 만드는** 기록 파일 (`Run.write` · `Run.dump` · 단계 stdout / stderr · `STOP.json` ·
  precheck 사본 셋 · `07_probe_diff`) 은 소유한 폴더의 fd 기준 `O_EXCL | O_NOFOLLOW` (x 모드) 로 쓴다 — 있으면 덮어쓰지 않고 첫 원인으로 멈춘다.
  위임한 도구가 쓰는 것 (K 의 `write_text` · RECORD 사본 폴더 · Pf · G 의 출력) 과 자식 단계가 경로로 쓰는 것은 x 모드가 **아니다** — 그 바이트는 S9 대조와
  S10 의 blob 대조가 본다. v3 의 낡은 주석 둘 (단계 표의 '요청서 v2 §2-2' · '절대 반환은 하네스') 을 고쳤다.
- (V3-N2) `11_after_commit.json` 의 `protected_changed` 는 보호 대조 직후 넣는다 (커밋 전에 멈춰도 남는다). `git diff --cached` 와 보호 경로 `git status` 의
  rc 를 본다 — index 를 못 읽으면 '스테이지 0 · 변경 0' 으로 보지 않는다 (precheck · S0 는 문제로 · S10 은 첫 원인으로).
- (재구축 · 합성 시험 T45 가 찾음) 실행기의 git 은 `--no-optional-locks` 로 부른다 — v3 의 precheck 는 `git status` 의 index stat 캐시 다시 쓰기로
  `.git/index` 를 바꿨다 (기록 파일은 0 이었지만 저장소 안 쓰기 0 은 아니었다).
- 시험만 `main(argv, plan=...)` 으로 계획을 바꾼다 — 명령줄 · 환경 변수로는 바꿀 수 없다 (v3 와 같은 장치 · 운영은 늘 `production_plan()`).
- (v3 판 · 검토 §188 · §189 — 요청서 v3) 고친 것:
  - CE-B1 소유: `R` · `E2` 는 이 호출의 배타적 mkdir 로만 만들고, 만든 직후 lstat 정체 (st_dev, st_ino) · 링크 아닌 디렉터리를 적는다. 그 뒤 R · E2 안 쓰기 ·
    `STOP.json` · 자식 시작 · S10 진입 · 커밋 단계마다 경로의 정체가 그대로인지 본다. 소유 전 (E2 생성 충돌 · 앞선 예외 포함) 에는 R · E2 · 저장소 쓰기 0 ·
    add · 커밋 0 · stderr 만 · **rc 2**. 소유한 뒤 정체를 잃으면 더 쓰지 않고 **rc 3** (stderr 만 — 게시 전이면 가지에 커밋 0 · 게시 뒤면 아래 S10-P3).
    소유한 뒤의 실패는 전처럼 `STOP.json` + S10.
    자동 삭제 없음.
  - CE-B2 조상: precheck · S0 에서 '/' 부터 `SP₀` 의 부모까지 있는 조상마다 lstat (링크 아닌 디렉터리) · realpath(부모) = 고정 문자열 · 부모가 저장소 밖
    (실제 경로). `R` 은 '/' 부터 `O_NOFOLLOW` 로 연 `SP₀` 의 fd 기준으로 만든다 (그 뒤 경로 정체 대조 — 다르면 rc 3).
  - CE-B3 precheck 사본: precheck 폴더 = 링크 아닌 폴더 · 정확히 셋 (`outer_return.json` · `stdout.log` · `stderr.log`) · 각각 링크 아닌 일반 파일 (lstat ·
    링크 수 1) · `O_NOFOLLOW | O_NONBLOCK` 로 연 fd 의 fstat = lstat. 바깥 반환의 kind · mode · rc · argv · cwd · 시작한 스크립트 sha · 하네스 sha · 로그 크기 ·
    sha 를 지금 값 · 읽은 바이트와 대조하고, precheck stdout 의 요청 · 승인 identity 를 지금 것과 대조한 **뒤에만** E2 를 만든다. 사본 = 대조한 그 바이트
    (x 모드로 쓰고 다시 읽어 sha 대조). 하나라도 어긋나면 사본 · E2 · R 없이 rc 2.
  - CE-B4 해시 없는 등록 파일 (S9e): K · G 뒤 설치 영역 둘 (`install_areas` · 과학 site-packages · 시험 도구 `--target`) 의 `*.dist-info/RECORD` 마다 해시가
    빈 줄 (pyc · RECORD 자기 줄 포함 · 건너뛰는 줄 없음) 이 영역 안 ('..' · 절대 경로 · 빈 조각 없음) 의 링크 아닌 일반 파일인지 본다 (lstat · 중간 폴더도
    `O_NOFOLLOW`). RECORD 는 `O_NOFOLLOW` 로 읽는다. pyc 바이트 identity 는 보지 않는다. 첫 원인으로 멈춘다 (표 = `E2/09e_hashless_rows.json`).
  - CE-B5 S10: 남은 시간을 index 를 바꾸는 단계 (와 그 앞 조회) 마다 **바로 앞에서** 다시 잰다 (5 s 미만이면 시작하지 않음). 커밋 = 격리 index
    (`R/tmp/s10_index` · `read-tree <기대 HEAD>`) 에 `add -f -- E2` → 스테이지 집합 = E2 · blob = 디스크 → `write-tree` → `commit-tree -p <기대 HEAD>` →
    게시 전 대조 (변경 집합 = E2 · blob = 스테이지) → `update-ref <가지> <새> <기대 HEAD>` (CAS) → 실제 index 는 E2 경로만 `reset -q <새> -- E2` → 게시 뒤
    HEAD = 새 커밋. 남의 스테이지는 커밋에 들지 않고 그대로 남는다. (v5 에서 바로 적음: plumbing 도 `reference-transaction` ·
    `post-index-change` 훅은 돌린다 — v4 까지의 '훅은 돌지 않는다' 는 틀렸다 · 이제 `Run.git` 이 훅을 끈다.) 서명은 `commit.gpgsign` 이 true 일 때
    `commit-tree -S` 로 `git commit` 과 맞춘다. (자체 검토) 게시는 10 s 가 남았을 때만 하고, 게시한 뒤의 단계 (실제 index 맞춤 · HEAD 확인 · 관측)
    는 남은 시간으로 건너뛰지 않는다 — 건너뛰면 실제 index 에 'E2 삭제' 가 스테이지된 채 남는다 (그 timeout · 소유 정체 · 게시 판정은 아래 S10-P2 묶음).
  - CE-IF1: 필수 명령 (git 전부 · dpkg-query · dpkg -V · du) 은 rc 0 과 기대 출력 둘 다 본다 — 실패 · 일부 출력을 '변경 0' · '한도 안' 으로 보지 않는다
    (precheck · S0 는 문제로 · 그 뒤는 첫 원인으로 · 명령 · rc · stderr 앞부분). git 은 모두 `Run.git` 경유 (`--no-optional-locks`).
  - CE-IF2: 자식의 대기 = `Popen` 바로 뒤 다시 잰 남은 몫 (meta 의 시작 시각은 준비 전에 잡는다).
  - agy CE-N1 ③: K records 보고의 RECORD 밖 수는 `type(k) is int and k == 0` 일 때만 0 으로 본다 (False · 0.0 은 멈춤).
- (v3 판 2 차 · 2026-12-16 · 본 세션 검토 S10-P2 · P2b · P3 · P4 · PC-1) 고친 것:
  - S10-P2: 게시 뒤의 git (실제 index 맞춤 `reset` · `rev-parse HEAD` · 관측 `diff --cached` · 아래 가지 읽기) 은 timeout 을 `Run.left()` (최소 1 s) 가
    아니라 정해진 `post_publish_timeout_s` (15 s) 로 부르고, 시간으로 건너뛰지 않는다. (3 차 · 주 세션 결정 D-a) 게시 뒤 git 은 어느 길에서도 셋
    이하다 — A (update-ref rc 0): reset · rev-parse HEAD · 관측 / B (update-ref 가 성공을 알리지 않았지만 가지 = 새 커밋): 가지 읽기 · reset · rev-parse
    HEAD (관측은 생략 · `real_index_staged_after` = 표지) / 알 수 없음 · 게시 0: 가지 읽기 하나 / reset 실패: 거기서 멈춤. 그래서 고정 관계 (시험 T27c):
    하네스 run 상한 − `total_s` (1,860 − 1,800 = 60 s) ≥ 3 × 15 + 10 = 55. 전체 배정을 넘기면 전처럼 `total.within` 거짓 → ok 아님 → rc 1
    (`11_after_commit.json` 에 남는다).
  - S10-P2b: 게시 여부는 update-ref 의 rc 만이 아니라 **가지 값**으로 정한다 — update-ref 가 timeout 이거나 rc ≠ 0 이면 `rev-parse --verify -q <가지>`
    (같은 정해진 timeout) 를 읽어 = 새 커밋 → 게시됨 (`new_commit` 참 · `publish_check` 에 근거) → 실제 index 를 맞춘 뒤 첫 원인으로 멈춘다 (rc 1 · 검토 ·
    관측 생략 — 위 D-a) · = 기대 HEAD → 게시 0 (전처럼 멈춤) · 그 밖 · 못 읽음 (rc ≠ 0 · timeout · OSError — 3 차 D-c) → '가지가 움직였거나 알 수 없음'
    으로 멈춤 (실제 index 맞춤 0 · `Run.published` = 알 수 없음 — rc 3 이어도 '게시 전' 이라 적지 않는다).
  - S10-P3: 게시 뒤 단계 (가지 읽기 · 실제 index 맞춤 · HEAD 확인 · 관측) 는 R · E2 에 쓰지 않으므로 소유 정체로 막지 않는다 — 정체를 잃었어도 실제
    index 를 게시한 커밋에 맞춘다. 쓰기 (`STOP.json` · `11_after_commit.json`) 는 전처럼 소유 대조 뒤에만 (잃으면 IdentityLost → rc 3). 게시한 sha 를
    `Run.published` 에 두고, rc 3 의 stderr 는 게시 여부 · sha · 실제 index 맞춤 여부를 적는다 (앞 판은 게시한 뒤에도 '커밋 없이' 라고 적었다).
  - S10-P4: 게시 뒤 실제 index 맞춤 (`reset`) 이 실패하거나 끊기거나 그 밖 예외로 끝나면 첫 원인과 stderr 에 '커밋은 게시됐다' (sha) 와 손 맞춤
    `git reset -q HEAD -- <E2>` 를 적는다.
  - PC-1: precheck 의 대조 중 예외 (예: `source_sha` 의 파일 · interpreter 경로가 없거나 못 읽음) 는 traceback (rc 1) 이 아니라 통제된 거부 — stdout
    에 JSON 하나 (mode precheck · 이름 붙은 문제) · rc 2 · 쓰기 0. run 의 같은 예외는 전처럼 E2 소유 전 rc 2 이고, 그 stderr 줄에 원인을 적는다.
- (v4 판 · 2026-12-21 · 원장 §193 · §194 — Codex 검토 CF-B1 · B2 · IF2 · IF3 · IF4 · N2 · 요청서 v4) 고친 것:
  - CF-B1 묶음: precheck · S0 의 identity 에 작업트리 (toplevel · 절대 git 폴더 · 공통 폴더 · index 경로) · 가지 전체 이름 (`symbolic-ref -q HEAD` ·
    `refs/heads/` 로 시작) · HEAD (40 자) 를 더한다 — precheck 뒤 하나라도 바뀌면 S0 이 거부한다 (rc 2 · 쓰기 0). S10 은 S10 시작 HEAD = 묶은 HEAD 일
    때만 커밋을 만들고, 게시는 묶은 가지에만 한다 (가지를 다시 읽지 않는다). update-ref 바로 앞 (같은 시간 · 정체 대조 안) 에 한 번 읽어
    (`rev-parse <묶은 가지> HEAD --symbolic-full-name HEAD` — 2 차 MS-2 부터 앞에 작업트리 옵션 넷 · 아래) 가지 = HEAD = 묶은 HEAD · HEAD 의 가지 = 묶은
    가지일 때만 게시한다 (아니면 게시 0 · index 그대로). update-ref 뒤에는 (결과가 무엇이든) 같은 읽기 한 번 (`post_publish_timeout_s` · 바이트): 가지 =
    새 커밋 → 게시됨 · = 기대 HEAD → 게시 0 (update-ref 가 실패했을 때만 — 성공인데 옛 값이면 미상) · 그 밖 · 못 읽음 → 미상. 게시됨이고 HEAD = 새 커밋 ·
    HEAD 의 가지 = 묶은 가지일 때만 `reset -q <새> -- E2` → 관측 `diff --cached -z` (기본 index · 2 차 MS-1 부터 `--no-renames`): E2 아래 스테이지가
    하나라도 있으면 정상 아님 (첫 원인 '게시 뒤 기본 index 에 E2 차이') ·
    남의 스테이지는 기록만 (실패 아님) · 관측을 못 하면 정상 아님. 게시됐지만 HEAD 가 움직였거나 가지가 바뀌었으면 reset 0 · sha · 가지 · 손 확인 안내로
    멈춘다 (자동 복구 없음). 게시 뒤 git 은 어느 길에서도 셋 이하 (읽기 · reset · 관측).
  - CF-B2 재지정: `REDIRECT_VARS` (GIT_DIR · GIT_WORK_TREE · GIT_INDEX_FILE · GIT_COMMON_DIR · GIT_OBJECT_DIRECTORY · GIT_ALTERNATE_OBJECT_DIRECTORIES ·
    GIT_NAMESPACE) 가 하나라도 있으면 main 의 맨 앞 (git 호출 · 쓰기 전) 에서 거부한다 — 두 모드 모두 stdout 에 JSON 하나 (stage start · 이름만 · 값은
    적지 않음) · rc 2. (v5 에서 바뀜: 막는 목록이 아니라 허용 목록이다 · `Run.git` 은 GIT_* 를 하나도 물려주지 않는다 — 아래 CG-B1.) `Run.git` 은 늘 env 를
    밝혀 준다 (격리 index 단계만 GIT_INDEX_FILE 을 더함). precheck · S0 는 실제 대상 (toplevel = 저장소 · git 폴더 =
    공통 폴더 = 저장소/.git · index = 저장소/.git/index) 을 본다 — core.worktree 같은 설정 재지정 · gitfile 도 여기서 잡힌다.
  - CF-IF2 공통 종료 시각: 하네스가 env `REIL_C4ENV_HARNESS_DEADLINE_MONO` (CLOCK_MONOTONIC · 하네스 시작 + 상한) 를 준다. 실행기는 그것을 요구한다 (없음 ·
    수 아님 · 유한 아님 · 이미 지남 · 지금부터 하네스 상한 (`harness_limits`) 보다 멂 → precheck 문제 · S0 거부 rc 2). update-ref 앞에서 하네스 남은 몫 ≥
    update-ref timeout (`update_ref_timeout_s` 10 s — update-ref 의 timeout 도 이것 · Run.left() 아님) + 3 × `post_publish_timeout_s` + du 몫
    (`du_reserve_s`) + 쓰기 몫 (`write_reserve_s`) 일 때만 게시한다 (아니면 게시 0 · 이름 붙은 사유). 실행기 예산 대조 (10 s) 도 그대로다. du 는 하네스
    종료 시각 − 쓰기 몫을 넘지 않는다 (마지막 du 포함 — 넘으면 부르지 않거나 끊고 미관측). 상수를 늘리는 것으로 대신하지 않는다.
  - CF-IF3 미상: update-ref · 게시 뒤 읽기 · reset · 관측은 바이트로 받고 sha 는 ASCII 40 자 소문자 hex 로만 읽는다 (메시지는 errors=replace). 해석 실패 ·
    그 밖 예외는 미상이다 (빠져나가는 예외가 아니다). update-ref 를 부르기 바로 앞에서 `Run.published` = 미상 (sha · 가지) · `new_commit` null 로 두고, 정해질
    때만 바꾼다 (게시됨 → 참 · 게시 0 → 거짓). 미상이면 reset 0 · 손 확인 안내. rc 3 의 stderr 는 update-ref 를 시도한 뒤에는 '게시 전' 이라 적지 않는다.
  - CF-IF4 du: 필수 세 경로 (R · E2 · outer) 가 모두 링크 아닌 폴더로 있고 각각 잰 때만 센다 — 하나라도 없거나 링크면 표본 = 멈춤 · 마지막 du = 미관측
    (within null · 오류 기록 → ok 아님). 표본은 S0 가 R · E2 를 소유한 뒤에만 있다 (그 전 표본은 없다 — 부르면 오류 · 조용히 건너뛰지 않는다).
  - CF-N2 승인 블록: 겹친 키 거부 (object_pairs_hook) · 최상위 칸 정확히 11 · request 정확히 {path, sha256} · 값은 비어 있지 않은 문자열 (request 는
    객체) · user_text 가 공백뿐이 아님 · sha 칸 여섯 + request.sha256 = 64 자 소문자 hex · request_commit = 40 자 소문자 hex. 문제마다 이름을 붙인다.
  - v3 3 차 D-a 의 길 B 표지 (`OBS_SKIPPED_PATH_B` — 관측 생략) 는 뺐다: 이제 모든 길에서 관측이 정상 판정의 일부다 (게시 뒤 git = 읽기 · reset · 관측).
  - 검토 발견이 아닌 것 하나: S10 커밋의 TRAILER 첫 줄을 `Co-Authored-By: Claude Code <noreply@anthropic.com>` 로 (2026-12-21 세션의 커밋 귀속 규칙이
    바뀜 · 주 세션 지시) — `Claude-Session:` 줄은 바이트 그대로.
- (v4 판 2 차 · 2026-12-21 · 주 세션 검토 MS-1 · MS-2 · MS-3 — 검토 발견 아님 · 요청 전 · Codex 지적 아님) 고친 것:
  - MS-1 관측: 게시 뒤 기본 index 관측을 `diff --cached --name-only --no-renames -z` 로 — git 의 기본 이름 바꿈 찾기가 있으면, E2 파일 하나가 기본
    index 에서 빠지고 같은 바이트의 남의 파일이 스테이지됐을 때 git 이 둘을 이름 바꿈 하나로 보고 남의 이름만 내어 E2 삭제가 숨는다. precheck · S0 ·
    S10 시작의 `diff --cached` (범위 밖 스테이지 거부) 는 그대로다.
  - MS-2 작업트리: 게시 직전 · 게시 뒤 읽기가 작업트리 넷 (toplevel · git 폴더 · 공통 폴더 · index 경로) 도 같은 호출로 읽는다 —
    `rev-parse <TARGET_ARGS> <가지> HEAD --symbolic-full-name HEAD` (정확히 일곱 줄 · 옵션 튜플 `TARGET_ARGS` 를 git_target 과 같이 써서 둘이 어긋나지
    않게 · 못 읽으면 값 모두 None). S0 은 identity 의 작업트리 · 가지 · HEAD 셋을 묶는다 (하나라도 없으면 거부 · commit_e2 도 같음). 게시 직전: 읽기 ok ·
    작업트리 = 묶은 것 · 가지 = HEAD = 묶은 HEAD · HEAD 의 가지 = 묶은 가지일 때만 게시 (아니면 게시 0 · 어느 칸이 다른지 사유에 · index 그대로). 게시 뒤:
    git 폴더 · 공통 폴더가 묶은 것과 다르면 미상 (다른 저장소의 가지 값은 이 저장소의 게시 근거가 아니다 · reset 0) · toplevel · index 경로만 다르면
    게시됨이지만 reset 0 · 손 확인 (HEAD 가 움직였을 때와 같은 길). 읽은 작업트리를 pre_publish_check · publish_check 에 적는다.
  - MS-3 기록 쓰기 예외: 게시 상태가 정해진 뒤 S10 의 기록 쓰기 (STOP.json · 11_after_commit.json) 가 예외로 끝나면 (예: 디스크 가득) traceback 뒤
    stderr 한 줄 (11_after_commit.json 이 없거나 불완전할 수 있다 · 게시 상태 — rc 3 줄과 같은 네 꼴 `publish_text` · 예외) · rc 1. 다시 쓰지 않는다
    (E2 · R 에 새 파일 0 · 재시도 없음). IdentityLost 는 그대로 rc 3 (rc 3 줄의 글자는 그대로).
- (v4 판 3 차 · 2026-12-21 · 주 세션 검토 MS-4 — 검토 발견 아님 · 요청 전 · Codex 지적 아님) 고친 것:
  - MS-4 승인된 대상: 묶을 작업트리 · 가지를 계획에 글자로 고정한다 (`approved_target` = toplevel `/home/user/Yonghoon-DEM-DFT` · 가지 전체 이름 — 실행기
    위치 (`repo`) 에서 끌어내지 않는다). precheck · S0 이 같이 쓰는 `checks` 가 git_target 이 읽은 toplevel · bound_branch 가 읽은 가지를 이것과 견주고,
    다르면 (못 읽음도 다름) want / got 을 담은 문제 하나 → precheck rc 2 · run 은 S0 에서 rc 2 (만들기 0). 앞 판은 작업트리가 같은 커밋의 다른 가지
    여도 그 가지를 묶어 게시했다 (CF-B1 의 최소 고침 = 승인된 작업트리 · 전체 가지 이름 · 바탕 HEAD 를 묶는다). 승인된 대상은 info 에 적고 identity
    에는 넣지 않는다 (identity 는 읽은 값 · 승인된 대상은 계획 값). S10 은 그대로.
- (v5 판 · 2026-12-22 · 원장 §197 · §198 — Codex 검토 CG-B1 · B2 · IF1 · 요청서 v5) 고친 것:
  - CG-B1 시작: 이름이 `GIT_` 로 시작하는 env 가 알려진 것 (`GIT_ENV_KNOWN` · `GIT_CONFIG_KEY_n` · `GIT_CONFIG_VALUE_n`) 밖이거나, 주입된 설정 키가
    `credential.interactive` · `url.….insteadOf` 가 아니면 main 의 맨 앞 (git 호출 · 쓰기 전) 에서 거부한다 (`foreign_git_env` · rc 2 · 이름만 — 값도 설정 키의
    내용도 적지 않음). 하네스도 같은 함수로 첫 쓰기 전에 본다. v4 의 재지정 일곱 이름은 이 안에 든다. 새 컨테이너가 모르는 이름을 넣으면 코드를 고치지
    않고 1저자에게 묻는다 (AA2).
  - CG-B1 git: `Run.git` 은 물려받은 GIT_* 를 하나도 넘기지 않고 (알려진 것도) `GIT_FLAGS` · `GIT_ENV` 를 늘 붙인다 — 훅 · fsmonitor · 추적 · 대체 객체 · 없는
    객체의 자동 내려받기 (부분 복제) 끔 · status 의 비교 규칙 고정 (저장소 설정이 느슨하게 하지 못한다). 시스템 · 사용자 설정은 읽지 않는다
    (`GIT_ENV_CLOSED`). 서명 · 이름이 필요한 셋 (`config commit.gpgsign` · `commit-tree` · `update-ref`) 만 읽고 (`user=True`), 그 셋의 TMPDIR 은 소유한
    `R/tmp` 다 (서명 임시 파일의 자리). 인자로 끌 수 없는 셋 — 저장소 자신의 설정이 파일 내용을 거르게 하는 프로그램 (필터 · textconv) · 서브모듈 (status 가
    안쪽 저장소의 git 을 부르고 그쪽 필터가 돈다) · index 의 숨김 표시 (status 가 그 파일의 변경을 말하지 않는다) — 은 `require_plain_repo` 가 이름과 수를
    보고 첫 status 앞에서 막는다 (precheck · S0 거부 rc 2 · S10 은 게시 없이 멈춤). 남는 바깥 프로그램은 서명 도구 하나다.
  - CG-B2: 모든 git 이 원본 객체를 본다 (`--no-replace-objects`) — 게시 전 대조의 부모도 진짜 부모다. precheck · S0 은 대체 ref (`refs/replace/`) 나 접붙임
    파일 (`.git/info/grafts`) 이 있으면 거부한다.
  - CG-IF1: 게시 뒤 '맞춤 명령' (`Run.index_reset`) 과 '관측한 E2 차이 수' (`Run.index_e2_left`) 를 따로 둔다 (기록 = commit.real_index_reset ·
    real_index_e2_left). 관측에서 차이 0 을 본 때만 '맞춤 끝남' 이라 적고, 나머지는 '끝난 것으로 보지 않는다 · 손으로 확인 · push 보류' 다.
  - 검토 발견이 아닌 것 (주 세션): 자식 env 에서 `SSLKEYLOGFILE` (TLS 키를 파일에 쓰게 하는 이름) 도 뺀다 · 훅 설명 정정 (위 CE-B5) · 서명 임시 파일의 자리
    (위 `R/tmp`) · 저장소 자신의 필터 · textconv · 서브모듈 · 숨김 표시를 막음 (위 `require_plain_repo`) · status 의 비교 규칙 고정 (위 `GIT_FLAGS`) ·
    precheck 의 JSON 을 쓰지 못했는데 rc 0 으로 끝나는 길을 막음 (그 자리에서 내보낸다 — 파이썬은 스크립트 끝의 출력 실패를 지울 수 있다) · 물려받은 `PYTHON*` ·
    `_PYTHON*` 은 `PYTHONUNBUFFERED` 하나만 자식에 남김 (`PY_KEEP` — S1 의 venv 는 안쪽에서 파이썬을 `-I` 없이 다시 부르고 S7 · S8 은 처음부터 `-I` 가
    없어, `PYTHONPYCACHEPREFIX` 같은 이름 하나가 컴파일 결과를 R · E2 밖에 쓰게 했다).
"""
from __future__ import annotations

import csv
import datetime
import difflib
import hashlib
import io
import json
import math
import os
import platform
import re
import shutil
import signal
import stat
import subprocess
import sys
import time
import traceback
from pathlib import Path

SECRET_NAME = re.compile(r"TOKEN|SECRET|PASSW|ACCESS_KEY|CREDENTIAL|COOKIE|^GIT_CONFIG_", re.I)   # 10월 실행기 그대로
CA_NAMES = ("REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE", "SSL_CERT_FILE", "SSL_CERT_DIR")             # v2 · ENV18-N1
PY_KEEP = ("PYTHONUNBUFFERED",)                                                                  # v5 — 물려받은 PYTHON* 가운데 자식에 남기는 것 (주 세션 · v3 의 agy V2-N2 는 이름 넷만 뺐다)
LOG_NAMES = ("SSLKEYLOGFILE",)                                                                   # v5 — TLS 키를 파일에 쓰게 하는 이름 (주 세션)
PUSH_HOLD = "사람이 확인할 때까지 push 하지 않는다"                                                     # v5 · CG-IF1 — 게시됨 · 미상인데 정상이 아닌 모든 끝에 붙는다
PROXY_NAMES = ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy", "ALL_PROXY", "all_proxy")   # v3 · 비밀값 검사에 값으로 (agy V2-N3)
APPROVAL_FENCE = "```c4env-rebuild-approval"      # 재구축 §3-5 의 2 — 새 울타리만 센다 (11 월 ```c4env-reseal-approval 은 세지 않는다)
APPROVAL_KIND = "C4ENV_REBUILD_EXECUTION"
BLOCK_SHA_KEYS = ("runner_sha256", "harness_sha256", "checker_sha256", "profile_sha256", "gate_sha256", "env_profile_sha256")
TRAILER = ("Co-Authored-By: Claude Code <noreply@anthropic.com>\n"          # v4 · 2026-12-21 — 세션의 커밋 귀속 규칙이 바뀜 (검토 발견 아님)
           "Claude-Session: https://claude.ai/code/session_0157zrP6GFu6cJF5x8CwZaEm\n")
DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC                  # CE-B1 · B2 · B4 — 링크를 따라가지 않고 폴더를 연다
NEW_FILE_FLAGS = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC     # x 모드 (있으면 실패 · 링크 거부)
READ_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC                  # CE-B3 · B4 — 링크 거부 · FIFO 에 매이지 않음
PRECHECK_FILES = ("outer_return.json", "stderr.log", "stdout.log")                       # CE-B3 — precheck 폴더는 정확히 이 셋
BLOCK_KEYS = ("kind", "decision", "request", "request_commit", *BLOCK_SHA_KEYS, "user_text")   # v4 · CF-N2 — 승인 블록의 최상위 칸 (정확히 이 11)
GIT_ENV_KNOWN = ("GIT_ASKPASS", "GIT_CONFIG_COUNT", "GIT_EDITOR", "GIT_SSL_CAINFO", "GIT_TERMINAL_PROMPT")   # v5 · CG-B1 (AA2) — 알려진 git env (하네스와 같음)
GIT_ENV_PAIR = re.compile(r"GIT_CONFIG_(KEY|VALUE)_[0-9]+")                                      # 주입된 설정의 n 번째 키 · 값
GIT_KEY_KNOWN = re.compile(r"credential\.interactive|url\.[^\x00-\x1f\x7f]+\.insteadof", re.I | re.A)   # 주입해도 되는 설정 키 (ASCII 로만 견줌)
GIT_FLAGS = ("--no-optional-locks", "--no-replace-objects",                                      # 재구축 T45 · v5 CG-B2 — 늘 원본 객체
             "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false",                     # v5 · CG-B1 — 훅 · fsmonitor 프로그램 0
             "-c", "core.attributesFile=/dev/null", "-c", "core.excludesFile=/dev/null",         # 설정을 닫아도 ~/.config/git/{attributes,ignore} 는 읽으므로
             "-c", "core.checkStat=minimal", "-c", "core.trustctime=false",                      # v4 때 사용자 설정이 주던 값 (status 가 전체를 다시 해시하지 않게)
             "-c", "core.ignoreCase=false", "-c", "core.fileMode=true", "-c", "core.symlinks=true",   # 저장소 설정이 status 의 비교를 느슨하게 하지 못하게
             "-c", "log.showSignature=false")                                                    # 저장소 설정이 켜도 log 가 서명 확인 도구를 부르지 않게
GIT_ENV = {"GIT_NO_LAZY_FETCH": "1", "GIT_ATTR_NOSYSTEM": "1", "GIT_TRACE2": "0", "GIT_TRACE2_PERF": "0", "GIT_TRACE2_EVENT": "0"}
GIT_ENV_CLOSED = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"}                  # 시스템 · 사용자 설정을 읽지 않는다 (user=True 셋만 뺀다)
RUNS_PROGRAM = re.compile(r"(?is)filter\..+\.(clean|process)|diff\..+\.textconv")                 # 저장소 자신의 설정이 파일 내용을 거르는 프로그램
DEADLINE_ENV = "REIL_C4ENV_HARNESS_DEADLINE_MONO"      # v4 · CF-IF2 — 하네스가 주는 절대 종료 시각 (CLOCK_MONOTONIC · 하네스 시작 + 상한)
SHA40 = re.compile(rb"[0-9a-f]{40}")                   # v4 · CF-IF3 — 게시 뒤 읽기의 sha (ASCII 40 자 소문자 hex · 바이트)


def production_plan() -> dict:
    repo = Path(__file__).resolve().parents[2]
    sp = Path("/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad")   # SP₀ — D1 (A) · 다시 만든 경로 문자열
    R = sp / "reil_env18"
    PR = R / "probe_emit"                                      # S7 비교용 emit (저장소 밖 · 봉인 아님 · §3-3)
    P = ["/usr/bin/python3.11", "-I", "-B"]
    K = "bms-balancing/scripts/reil_c4_env_reseal_check.py"    # 대조기 v3 (고치지 않음)
    Pf = "bms-balancing/scripts/reil_c6_profile.py"            # 프로필 스크립트 (고치지 않음 · 옵션 상수 Pf:32–33)
    G = "bms-balancing/scripts/reil_c4a_env_gate.py"           # 환경 게이트 RES-IF1 (고치지 않음)
    V = str(R / "venv" / "bin" / "python")
    C = "bms-balancing/evidence/reil_p0_20261006/01_venv_constraints.txt"
    OE = "bms-balancing/evidence/reil_c4_env_20261013"
    NE = "bms-balancing/evidence/reil_c4_env_20261124"          # 11 월 실행 기록 (RECORD 보존 원문 30 + 4 · 읽기만)
    E = "bms-balancing/evidence/reil_c4_env_rebuild_20261215"   # E2 (D9) — S10 이 커밋하는 유일한 폴더
    NS = "bms-balancing/reil_c6_rebuild_20261124"               # 옛 C6 봉인 (읽기만 · 새 봉인 없음)
    X = ["--no-cache-dir", "--disable-pip-version-check"]
    I = ["--index-url", "https://pypi.org/simple"]
    SCI = ["numpy==2.4.6", "scipy==1.17.1", "pandas==3.0.5", "openpyxl==3.1.5", "matplotlib==3.11.2", "seaborn==0.13.2", "pymoo==0.6.2"]
    TEST = ["pytest==9.1.1", "pluggy==1.6.0", "iniconfig==2.3.0", "pygments==2.21.0"]
    pip_env = {"PIP_CONFIG_FILE": "/dev/null"}
    py_env = {"PYTHONDONTWRITEBYTECODE": "1"}
    return {
        "repo": repo, "sp": sp, "R": R, "PR": PR, "outer": sp / "c4env18r_outer", "E_rel": E, "NS_rel": NS, "NE_rel": NE,
        "py": "/usr/bin/python3.11",
        "ledger_rel": "bms-balancing/docs/REIL_PREREQUISITES_STATUS_20261004.md",
        "request_rel": "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v5_20261222.md",     # 승인될 요청서 (경로만 고정 · sha 는 승인 블록 · §198 v5)
        "runner_rel": "bms-balancing/scripts/reil_c4_env_rebuild_run.py",
        "harness_rel": "bms-balancing/scripts/reil_c4_env_rebuild_harness.py",
        "tools": {"checker_sha256": K, "profile_sha256": Pf, "gate_sha256": G,
                  "env_profile_sha256": "degradation-degeneracy/tools/env_profile.py"},     # 승인 블록 칸 → 파일 (HEAD · 작업트리 둘 다 대조)
        "base_runner_rel": "bms-balancing/scripts/reil_c4_env_reseal_run.py",              # S0 diff 의 바탕 = v3 실행기 (= NE/00_runner.py)
        "guarded": ["bms-balancing/scripts", "degradation-degeneracy/tools/env_profile.py",
                    "bms-balancing/evidence/reil_c4_env_rebuild_selftest_20261215",    # 이 세대 근거 (그 tree 는 기록이 실행기 sha 를 담아 품을 수 없다 — v3 와 같은 까닭)
                    "bms-balancing/evidence/reil_c4_env_rebuild_selftest_20261216",    # v3 판 근거 (§189 — 같은 까닭 · _20261215 도 그대로)
                    "bms-balancing/evidence/reil_c4_env_rebuild_selftest_v4_20261221",    # v4 판 근거 (§194 — 같은 까닭 · 앞의 둘도 그대로)
                    "bms-balancing/evidence/reil_c4_env_rebuild_selftest_v5_20261222"],   # v5 판 근거 (§198 — 같은 까닭 · 앞의 셋도 그대로)
        "protected_trees": {
            "bms-balancing/reil_c6_rebuild_20261013": "f4384bb265ccd73ffc39cd4a43d7507014234bde",
            "bms-balancing/evidence/reil_c4_env_20261013": "df74b0e340c2c17fec440fa01c790d1c190fdc8e",
            "bms-balancing/evidence/reil_c4_env_20261013_outer_return": "3e6808af5c902d882f133fd8d910cd12be3a8291",
            "bms-balancing/evidence/reil_c4_env_compare_selftest_20261013": "e8dbb40efd11176c8a7f33201cbfa0eb8d5b1759",
            "bms-balancing/reil_c6_20261005": "3ec46373da366265242e92df9c6e112e5ff100e0",
            "bms-balancing/reil_c6_rebuild_20261006": "b55f3a439e23bd41626d64bbb40b8221571f8690",
            "bms-balancing/evidence/reil_p0_20261006": "82a74d69c3f3cad363d6f120fe0e88658af0a496",
            "bms-balancing/evidence/reil_c6_n1_20261006": "fdd12a5f30dc52242e0553b6b616c463a264fe54",
            "bms-balancing/evidence/reil_c5_impl_20261006": "cfea813242c2d47f559a3807c5bab1bb63f3e183",
            "bms-balancing/evidence/reil_c5_pilot_20261006": "514e4dcd284f831a92e158ad4542136cc455f018",
            "bms-balancing/evidence/reil_c5_pilot_20261006_wrapper": "6238fff9ff7bc6a54747f28653eca4e3f1b20a2d",
            "bms-balancing/evidence/reil_c4_env_reseal_pre_20261124": "1e759c6a5d0e38fb7c84f20fe7233f8b15276cc7",
            "bms-balancing/evidence/reil_c4_env_reseal_selftest_20261124": "6cedd7828d7a0949e70836efacb4b60f1aca3998",
            "bms-balancing/evidence/reil_c4_env_reseal_v2_selftest_20261124": "6b29febe0afa950ec6ddd9d53a24dfdffc63fdda",
            # 재구축 §3-5 의 3 — 더함
            NS: "26ddf79ad449eb0906cb38fd42e157d812d578df",                                         # 옛 C6 봉인 (대조 기준 · 읽기만)
            NE: "c3360890de50ab257e081bbc31256e87fef33b18",                                         # 11 월 실행 기록
            NE + "_after": "a549bace0d813492b44518aecd20962fa6ffa193",                              # 11 월 커밋 뒤 관측
            "bms-balancing/evidence/reil_c4_env_reseal_v3_selftest_20261130": "dfa1a21a6b1d7541fd850e9c12cac6790ce2d064",   # v3 근거 (v3 에서는 guarded)
            "bms-balancing/evidence/reil_c4a_20261208": "a0e845ce621397e4a1073fa90a7c117325673942",          # C4-A v1 기록
        },
        "protected_files": {
            "bms-balancing/docs/REIL_C4_ENV_RESEAL_REQUEST_20261124.md": "ae25f895051ec28f06aebf0bf43f07a9e58b77cb24e3a7abb6448572ed0e0791",   # v1
            "bms-balancing/docs/REIL_C4_ENV_RESEAL_REQUEST_v2_20261124.md": "a0b539a88a52173c8f80782f33c353b3e40818e2683420665987832ed753caf0",  # v2
            "bms-balancing/scripts/reil_c6_profile.py": "408afc4bb5eb1069583b955e0eb6215bf48dd9259ad474c230549d1b3642df5d",
            "degradation-degeneracy/tools/env_profile.py": "83b0d8365d039d75050d087fe980ad7b64818686b699e5d06da1c0ad63148563",
            "bms-balancing/scripts/reil_c4_env_compare.py": "eff94d3dfd4b3d31c7a19e440dfb968734dab1afb16b584c2fdee354100695e0",
            "bms-balancing/scripts/reil_c5_pilot.py": "73bee8dc412b39863afb64b70bc128cbecee2075a3a17914fc7288f353ef11a6",
            C: "db63333bdaf1835444a86187215ed7faf06897eb8a247c667ed167a5ee1dc772",
            # 재구축 §3-5 의 3 — 더함
            "bms-balancing/docs/REIL_C4_ENV_RESEAL_REQUEST_v3_20261130.md": "d5e2c18b5c04f7a415c9469f660097d9c39d25179b1c2dc26fe821480dc2de7e",  # v3
            "bms-balancing/scripts/reil_c4_env_reseal_run.py": "5641fb00249256a7391a85f0c34d0c3d4b9930835fe1c85e2888b52871c5aa08",       # v3 실행기
            "bms-balancing/scripts/reil_c4_env_reseal_harness.py": "4093622047c85b9480bf0c7a2852c1408397a383d94eaf531ebd8e4a75ac2efb",   # v3 하네스
            K: "b7458055261fe0f67df9a95957dc30c85264abe73465f7bb027f57e59735e787",                                                       # 대조기 v3
            G: "ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9",                                                       # 환경 게이트
            "bms-balancing/docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md": "ecd18aeddb108f38aac22246bc7361f0c245a947e2640c54b28ebc12b8661f99",
            "bms-balancing/docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v2_20261215.md": "4c87812c1e69af6b9e6a27c0db954ac4f451793f0b658854fa3485bd5fbff5f8",
            "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v1_20261215.md": "eff01804d9f069e62e3e5e476f47e45bceb1e0439efb8b39ade548cd3a477de7",  # 재구축 v1 (덧붙임 · v3 의 v1 · v2 보호와 같은 꼴)
            "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v2_20261215.md": "5ac9a109141053bfcaa6fc480edce322328d6f030cfba6592a58e0119d894640",  # 재구축 v2 (§189 · 같은 꼴)
            "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v3_20261216.md": "c4581723faca5cce6a5a3ff8df74126867c29d95f784e885966dae51d5f9b6c2",  # 재구축 v3 (§194 · 같은 꼴)
            "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v4_20261221.md": "b1e7cf18ae4493dda88d78ef24119508f5d9ce6c407bfbdf3038f423f0543634",  # 재구축 v4 (§198 · 같은 꼴)
        },
        "interpreter": {"path": "/usr/bin/python3.11", "is_symlink": False, "size": 6644312,
                        "sha256": "ca969be9adfbddc0a593745da84da0348a4c2baf849daae18806a344708934c4",
                        "version": "3.11.18", "build": ["main", "Oct 26 2026 15:28:55"], "compiler": "GCC 13.3.0",
                        "implementation": "CPython", "system": "Linux", "machine": "x86_64", "libc": "glibc 2.39"},
        "deb": {"python3.11-minimal": "3.11.18-1+noble1", "libpython3.11-stdlib": "3.11.18-1+noble1", "python3.11-venv": "3.11.18-1+noble1"},
        "dpkg_verify": {"package": "python3.11-venv",
                        "stdout": "??5??????   /usr/lib/python3.11/ensurepip/_bundled/pip-24.0-py3-none-any.whl\n"},
        "source_sha": {"/usr/lib/python3.11/ensurepip/__init__.py": "0f4e3b95882c914577a9045e27ac88f78d9a0a931a409d3d0287df1cd49e945a",
                       "/usr/lib/python3.11/venv/__init__.py": "8671bc5810ee3e52a5ae7aa3b625764688cf12513b2f8e1b0b82aaec93f118a6"},
        "dpkg_query": ["dpkg-query", "-W", "-f=${Version}"], "dpkg_v": ["dpkg", "-V"],
        "total_s": 1800.0, "disk_limit": 2_000_000_000, "free_min": 4_000_000_000, "precheck_s": 60.0,
        "s0": {"allot": 60.0, "bundled": P + [K, "bundled", "--bundled", "/usr/lib/python3.11/ensurepip/_bundled",
                                              "--out", E + "/00_bundled_check.json"]},
        "groups": [   # (그룹 · 배정 s · 자식들 [id · argv · env 더함 · 네트워크]) — 재구축 요청서 §3-3 표 그대로 (S9c 는 실행기 안 · 09b 뒤)
            ("S1", 120.0, [("01_venv", ["/usr/bin/python3.11", "-I", "-m", "venv", str(R / "venv")], {}, "0")]),
            ("S2", 480.0, [("02_download_science", [V, "-I", "-m", "pip", "download", *X, *I, "--only-binary=:all:",
                                                    "--dest", str(R / "wheels"), "-c", C, *SCI], pip_env, "PyPI")]),
            ("S3", 120.0, [("03_download_test", [V, "-I", "-m", "pip", "download", *X, *I, "--only-binary=:all:", "--no-deps",
                                                 "--dest", str(R / "wheels_test"), *TEST], pip_env, "PyPI")]),
            ("S4", 30.0, [("04a_wheels_science", P + [K, "wheels", "--wheels", str(R / "wheels"), "--expect", OE + "/04_artifacts_science.json",
                                                      "--out", E + "/04a_wheels_science.json"], {}, "0"),
                          ("04b_wheels_test", P + [K, "wheels", "--wheels", str(R / "wheels_test"), "--expect", OE + "/04_artifacts_test.json",
                                                   "--out", E + "/04b_wheels_test.json"], {}, "0")]),
            ("S5", 300.0, [("05_install_science", [V, "-I", "-m", "pip", "install", *X, "--no-index", "--find-links", str(R / "wheels"),
                                                   "-c", C, *SCI], pip_env, "0")]),
            ("S6", 120.0, [("06_install_test", [V, "-I", "-m", "pip", "install", *X, "--no-index", "--find-links", str(R / "wheels_test"),
                                                "--no-deps", "--target", str(R / "pytest_t"), *TEST], pip_env, "0")]),
            ("S7", 180.0, [("07_emit", [V, Pf, "emit", str(PR)], py_env, "0")]),
            ("S8", 180.0, [("08_check", [V, Pf, "check", NS], py_env, "0")]),
            ("S9", 120.0, [("09a_records", P + [K, "records", "--venv", str(R / "venv"), "--target", str(R / "pytest_t"),
                                                "--records-out", E + "/09_records", "--test-records-out", E + "/09_test_tool_records",
                                                "--out", E + "/09a_records.json"], {}, "0"),
                           ("09b_seal", P + [K, "seal", "--new", str(PR), "--new-records", E + "/09_records",
                                             "--records-report", E + "/09a_records.json", "--out", E + "/09b_seal.json"], {}, "0"),
                           ("09d_env_gate", P + [G, "--out", E + "/09d_env_gate.json"], {}, "0")]),
        ],
        "disk_after": ["S2", "S3", "S5", "S6", "S8", "S9"],
        "s10_allot": 90.0,
        "post_publish_timeout_s": 15.0,   # S10-P2 — 게시 뒤 git (읽기 · reset · 관측 — 길마다 셋 이하) 의 timeout (Run.left() 아님)
        "update_ref_timeout_s": 10.0,     # v4 · CF-IF2 — update-ref 의 timeout (Run.left() 아님)
        "du_reserve_s": 3.0,              # v4 · CF-IF2 — 게시 뒤 마지막 du 의 몫
        "write_reserve_s": 2.0,           # v4 · CF-IF2 — 11_after_commit.json 쓰기 · 반환 몫 (du 는 하네스 종료 시각 − 이것을 넘지 않는다)
        #   → 게시 앞 하네스 남은 몫 ≥ 10 + 3 × 15 + 3 + 2 = 60 = 하네스 run 상한 − total_s (1,860 − 1,800) — 시작 지연 δ ≤ 10 s 면 실행기 예산 대조 (10 s) 가
        #     먼저 걸린다 (T27c)
        "harness_limits": {"precheck": 90.0, "run": 1860.0},   # v4 · CF-IF2 — 하네스 상한 (= 하네스 production · 종료 시각 env 가 지금 + 이것보다 멀면 거부)
        "check_ok_step": "08_check",
        "records_step": "09a_records",
        "seal_step": "09b_seal",
        "gate_step": "09d_env_gate",
        "options_guard_before": ["07_emit", "08_check"],
        "record_dirs": ["09_records", "09_test_tool_records"],      # S9a: E2 ↔ NE 바이트 (30 + 4)
        "options": {"profile_rel": Pf, "profile_sha256": "408afc4bb5eb1069583b955e0eb6215bf48dd9259ad474c230549d1b3642df5d",
                    "file": "COBYQA_OPTIONS.json", "sha256": "0317d11b240a948f86b75f049a75cef59a6673a7585fb32f8257901d99b9ee14",
                    "option": "initial_tr_radius", "planned": "1.0",
                    "impl_files": ["scipy/_lib/cobyqa/framework.py", "scipy/_lib/cobyqa/main.py", "scipy/_lib/cobyqa/problem.py",
                                   "scipy/_lib/cobyqa/settings.py"]},      # §4-4 — 넷 (models.py 없음 · 다섯은 3 단계의 것)
        "gate_checks": ["pins", "interpreter", "deb", "libc", "records", "installed", "unlisted", "seal"],   # S9d 대상 8 (G:369–370)
        "install_areas": {"science": "venv/lib/python3.11/site-packages", "test_tools": "pytest_t"},       # S9e (CE-B4) — R 기준 · RECORD 줄의 기준 폴더
        "environ": None,          # None = os.environ (시험에서만 바꾼다)
        # v4 판 3 차 · MS-4 (주 세션 검토) — 승인된 작업트리 · 가지 전체 이름 (글자 고정 · repo 에서 끌어내지 않는다 · checks 가 읽은 값과 대조)
        "approved_target": {"toplevel": "/home/user/Yonghoon-DEM-DFT", "branch": "refs/heads/claude/14-gate-code-review-9qkx05"},
    }


# ── 작은 도구 ──────────────────────────────────────────────────────────────────

def utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def json_bytes(obj) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode("utf-8")


def foreign_git_env(environ) -> list:
    """v5 · CG-B1 (AA2) — `GIT_` 로 시작하는 env 가운데 시작을 막을 것의 이름 (정렬 · ASCII 로만). 알려진 이름 (GIT_ENV_KNOWN) 과 주입된 설정의 키 · 값 칸은
    두되, 키 칸의 내용이 허용된 설정 키 (GIT_KEY_KNOWN) 가 아니면 그 칸 이름을 돌려준다. 값 · 설정 키의 내용은 돌려주지 않는다 (자격 증명이 들 수 있다).
    하네스와 글자까지 같은 함수다 (시험 T27d)."""
    bad = []
    for name, value in environ.items():
        if not name.startswith("GIT_") or name in GIT_ENV_KNOWN:
            continue
        m = GIT_ENV_PAIR.fullmatch(name)
        if m is None or (m.group(1) == "KEY" and GIT_KEY_KNOWN.fullmatch(value) is None):
            bad.append(ascii(name)[1:-1])
    return sorted(bad)


def strict_same(a, b) -> bool:
    """JSON 으로 같은가 — 형까지 (False ≠ 0 · 0.0 ≠ 0 · CE-B3 의 바깥 반환 대조)."""
    return json.dumps(a, sort_keys=True, ensure_ascii=False, default=str) == json.dumps(b, sort_keys=True, ensure_ascii=False, default=str)


def open_dir(path: Path) -> int:
    """'/' 부터 한 조각씩 O_NOFOLLOW · O_DIRECTORY 로 연다 (CE-B2 — 확인 뒤 링크로 바뀐 조상을 따라가지 않는다). 실패는 OSError."""
    fd = os.open("/", DIR_FLAGS)
    try:
        for part in Path(path).parts[1:]:
            nfd = os.open(part, DIR_FLAGS, dir_fd=fd)
            os.close(fd)
            fd = nfd
    except BaseException:
        os.close(fd)
        raise
    return fd


def read_fd(fd: int) -> bytes:
    chunks = []
    while True:
        b = os.read(fd, 1 << 20)
        if not b:
            return b"".join(chunks)
        chunks.append(b)


class CmdFailed(Exception):
    """CE-IF1 — 필수 명령의 실패 (명령 · rc · stderr 앞부분). 출력이 없거나 일부인 것을 '0' · '한도 안' 으로 보지 않고 첫 원인으로 남긴다."""

    def __init__(self, cmd: str, rc, err: str = ""):
        self.cmd, self.rc = cmd, rc
        super().__init__(f"{cmd} 실패 (rc {rc}) — {str(err).strip()[:200]}")


class GitTimeout(RuntimeError):
    """S10 의 git 한 번 (commit_e2 의 step) 이 timeout 으로 끊겼다 — 첫 원인. v4 판: update-ref 는 step 을 거치지 않는다 (끊김 · 실패 · 성공 모두 게시 뒤
    읽기 한 번으로 게시됨 · 게시 0 · 미상을 정한다 · CF-IF3)."""


class NotOwned(Exception):
    """CE-B1 — 이 호출의 배타적 mkdir 로 만들지 못했다 (생성 충돌 · 만든 직후 정체가 다름) — 소유 전 실패 (쓰기 0 · rc 2)."""


class IdentityLost(BaseException):
    """CE-B1 — 소유한 R · E2 의 경로가 더는 이 호출이 만든 폴더가 아니다 (바꿔치기) — 더 쓰지 않고 rc 3 (게시 전이면 S10 · 커밋 없이 · 게시 뒤 단계는
    쓰기가 아니라 이것으로 막지 않는다 — S10-P3).
    BaseException 인 까닭: 기록 · 정리의 일반 `except Exception` 이 삼켜 쓰기를 이어 가지 않게."""


class Run:
    """한 번의 precheck 또는 run 의 상태. 시각은 monotonic 원점 기준 초."""

    def __init__(self, plan: dict, mode: str):
        self.plan, self.mode = plan, mode
        self.environ = dict(os.environ if plan.get("environ") is None else plan["environ"])
        self.t0 = time.monotonic()
        self.t0_utc = utc()
        self.steps, self.disk, self.followups = [], [], []
        self.stopped = None
        self.E = plan["repo"] / plan["E_rel"]
        self.NS = plan["repo"] / plan["NS_rel"]           # 옛 봉인 — 읽기만
        self.NE = plan["repo"] / plan["NE_rel"]           # 11 월 기록 — 읽기만
        self.adoption_hold = None
        self.group = None                 # (이름, 배정, 시작 monotonic)
        self.owned, self.paths, self.fds = {}, {}, {}     # CE-B1 — "R" · "E" → (st_dev, st_ino) · 경로 · 연 fd
        self.published = None             # S10-P3 · v4 CF-IF3 — 게시 판정 {"state": "미상" | "게시 0" | "게시됨", "sha", "branch", …} (None = update-ref 를 부르지 않음)
        self.index_reset = None           # S10-P3 · P4 · v5 CG-IF1 — 게시 뒤 실제 index 맞춤 명령 (reset): None (부르지 않음) · True (rc 0) · False (실패 · 끊김)
        self.index_e2_left = None         # v5 · CG-IF1 — 맞춤 뒤 관측한 기본 index 의 E2 차이 수: None (관측하지 못함 · 앞에서 멈춤) · 0 · N
        self.deadline = None              # v4 · CF-IF2 — 하네스 종료 시각 (CLOCK_MONOTONIC 절대값 · checks() 가 env 에서 읽는다)
        self.bound = None                 # v4 · CF-B1 · 2 차 MS-2 — S0 가 묶은 {"worktree", "branch", "head"} (precheck identity 와 같은 값 · S10 은 이것만 쓴다)

    def rel(self) -> float:
        return round(time.monotonic() - self.t0, 3)

    def log(self, msg: str) -> None:
        print(f"[{utc()} +{self.rel():.1f}s] {msg}", flush=True)

    def git(self, *args, timeout=None, text=True, index=None, user=False, **kw):
        """timeout 을 안 주면 남은 몫 (v3 · min(단계, 전체) · 최소 1 s · agy V2-N1 · Codex V2-C1).
        재구축: `--no-optional-locks` — `git status` 가 index 의 stat 캐시를 다시 쓰지 않는다 (precheck · 거부 경로의 '쓰기 0' 이 저장소 안에서도 맞게 ·
        add · commit 의 필수 잠금은 그대로). v3 판 (CE-IF1): 실행기의 git 은 모두 이것으로 (날 `git show` 0 · text=False 는 바이트).
        v4 판 (CF-B2): env 를 늘 밝혀 준다 · `index` 를 주면 (격리 index 단계만) GIT_INDEX_FILE 을 더한다.
        v5 판 (CG-B1 · B2): 프로세스 env 의 GIT_* 는 하나도 넘기지 않고 GIT_FLAGS · GIT_ENV 를 늘 붙인다. 시스템 · 사용자 설정은 닫는다 (GIT_ENV_CLOSED) —
        `user=True` (S10 의 서명 설정 읽기 · commit-tree · update-ref) 만 열고, 그때 TMPDIR = 소유한 R/tmp (서명 임시 파일)."""
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_ENV)
        if user:
            env["TMPDIR"] = str(self.plan["R"] / "tmp")
        else:
            env.update(GIT_ENV_CLOSED)
        if index is not None:
            env["GIT_INDEX_FILE"] = str(index)
        return subprocess.run(["git", "-C", str(self.plan["repo"]), *GIT_FLAGS, *args], capture_output=True, text=text,
                              timeout=self.left() if timeout is None else timeout, env=env, **kw)

    def git_ok(self, *args, what=None, **kw) -> str:
        """필수 git (CE-IF1) — rc 0 이 아니면 CmdFailed (명령 · rc · stderr 앞부분)."""
        g = self.git(*args, **kw)
        if g.returncode != 0:
            raise CmdFailed(f"git {what or args[0]}", g.returncode, g.stderr)
        return g.stdout

    # ── 소유 (CE-B1) ──
    def own(self, key: str, parent_fd: int, path: Path) -> None:
        """부모 fd 기준 배타적 mkdir (있으면 실패 → 소유하지 않음) → 만든 직후 lstat 정체 (st_dev, st_ino) · 링크 아닌 디렉터리 → 연 fd 의 fstat 이
        같은 정체 → 그때만 소유로 적는다. 그 뒤 곧바로 경로 문자열로도 같은 정체인지 본다 (다르면 IdentityLost · rc 3)."""
        try:
            os.mkdir(path.name, 0o777, dir_fd=parent_fd)
        except FileExistsError as exc:
            raise NotOwned(f"{path} 가 이미 있다 (남의 것 · 생성 충돌) — 소유하지 않는다") from exc
        st = os.stat(path.name, dir_fd=parent_fd, follow_symlinks=False)
        if not stat.S_ISDIR(st.st_mode):
            raise NotOwned(f"{path} 를 만든 직후 링크 아닌 디렉터리가 아니다 — 소유하지 않는다")
        fd = os.open(path.name, DIR_FLAGS, dir_fd=parent_fd)
        fst = os.fstat(fd)
        if (fst.st_dev, fst.st_ino) != (st.st_dev, st.st_ino):
            os.close(fd)
            raise NotOwned(f"{path} 를 만든 직후 정체가 바뀌었다 — 소유하지 않는다")
        self.owned[key], self.paths[key], self.fds[key] = (st.st_dev, st.st_ino), path, fd
        self.require_owned(f"{key} 를 만든 직후")

    def require_owned(self, where: str) -> None:
        """소유한 폴더 (R · E2) 의 경로가 아직 그 폴더인가 — lstat 정체 (st_dev, st_ino) · 링크 아닌 디렉터리. 아니면 IdentityLost (쓰기 · add · 커밋 0)."""
        for key, ident in self.owned.items():
            p = self.paths[key]
            try:
                st = os.lstat(p)
            except OSError as exc:
                raise IdentityLost(f"{where}: {key} ({p}) 를 lstat 하지 못함 ({exc.strerror}) — 소유한 폴더가 아니다")
            if not stat.S_ISDIR(st.st_mode) or (st.st_dev, st.st_ino) != ident:
                raise IdentityLost(f"{where}: {key} ({p}) 의 정체가 바뀌었다 (만든 것 {ident} · 지금 {(st.st_dev, st.st_ino)})")

    def close(self) -> None:
        for fd in self.fds.values():
            os.close(fd)
        self.fds = {}

    def _walk(self, key: str, rel: str) -> tuple[int, str, list]:
        """소유한 폴더의 fd 에서 rel 의 부모까지 O_NOFOLLOW · O_DIRECTORY 로 내려간다 → (부모 fd, 이름, 닫을 fd 들)."""
        parts = rel.split("/")
        if any(x in ("", ".", "..") for x in parts):
            raise ValueError(f"기록 상대 경로가 아니다: {rel!r}")
        fd, opened = self.fds[key], []
        try:
            for comp in parts[:-1]:
                fd = os.open(comp, DIR_FLAGS, dir_fd=fd)
                opened.append(fd)
        except BaseException:
            for x in opened:
                os.close(x)
            raise
        return fd, parts[-1], opened

    def open_new(self, key: str, rel: str) -> int:
        """기록 파일을 x 모드로 연다 (소유한 폴더의 fd 기준 · O_EXCL | O_NOFOLLOW · 정체 대조 뒤) — 돌려받은 fd 는 부른 쪽이 닫는다."""
        self.require_owned(f"쓰기 {key}/{rel}")
        pfd, name, opened = self._walk(key, rel)
        try:
            return os.open(name, NEW_FILE_FLAGS, 0o644, dir_fd=pfd)
        finally:
            for x in opened:
                os.close(x)

    def write(self, key: str, rel: str, data) -> None:
        """기록 파일 쓰기 (V3-N1 · CE-B1) — 있으면 FileExistsError (x 모드) · 링크 거부 · 소유 · 정체 대조 뒤에만."""
        b = data if isinstance(data, bytes) else data.encode("utf-8")
        fd = self.open_new(key, rel)
        try:
            view = memoryview(b)
            while view:
                view = view[os.write(fd, view):]
        finally:
            os.close(fd)

    def dump(self, key: str, rel: str, obj) -> None:
        self.write(key, rel, json_bytes(obj))

    def mkdir(self, key: str, rel: str) -> None:
        """기록 하위 폴더 (있으면 실패) — 소유한 폴더의 fd 기준 · 정체 대조 뒤."""
        self.require_owned(f"폴더 {key}/{rel}")
        pfd, name, opened = self._walk(key, rel)
        try:
            os.mkdir(name, 0o777, dir_fd=pfd)
        finally:
            for x in opened:
                os.close(x)

    def read_sha(self, key: str, rel: str) -> str:
        """쓴 기록을 다시 읽어 sha (O_NOFOLLOW · 소유한 폴더의 fd 기준)."""
        self.require_owned(f"읽기 {key}/{rel}")
        pfd, name, opened = self._walk(key, rel)
        try:
            fd = os.open(name, READ_FLAGS, dir_fd=pfd)
            try:
                return sha_bytes(read_fd(fd))
            finally:
                os.close(fd)
        finally:
            for x in opened:
                os.close(x)

    # ── 시간 ──
    def total_left(self) -> float:
        return self.plan["total_s"] - (time.monotonic() - self.t0)

    def group_left(self) -> float:
        name, allot, start = self.group
        return allot - (time.monotonic() - start)

    def left(self) -> float:
        """이 단계와 전체에서 남은 몫 중 작은 것 (최소 1 s)."""
        rest = self.total_left() if self.group is None else min(self.group_left(), self.total_left())
        return max(1.0, rest)

    def check_budget(self, where: str) -> None:
        """순수 Python 작업 뒤의 사후 초과 탐지 — 도중에 끊지 못한다 (상한에서 단계까지 끝내는 일은 바깥 하네스 · 종료 시도 시각 + 정리 예산)."""
        if self.total_left() < 0:
            self.stop(where, f"전체 {self.plan['total_s']} s 초과 (사후 탐지 · +{self.rel()} s)")
        if self.group is not None and self.group_left() < 0:
            self.stop(where, f"단계 {self.group[0]} 배정 {self.group[1]} s 초과 (사후 탐지)")

    # ── 자식 ──
    def child_env(self, extra: dict) -> tuple[dict, dict]:
        base = self.environ
        r_secret = sorted(k for k in base if SECRET_NAME.search(k))
        r_pip = sorted(k for k in base if k.startswith("PIP_") and k != "PIP_CERT")
        r_ca = sorted(k for k in base if k in CA_NAMES)
        r_py = sorted(k for k in base if k.lstrip("_").startswith("PYTHON") and k not in PY_KEEP)
        r_log = sorted(k for k in base if k in LOG_NAMES)
        drop = set(r_secret) | set(r_pip) | set(r_ca) | set(r_py) | set(r_log)
        env = {k: v for k, v in base.items() if k not in drop}
        env.update(extra)
        return env, {"removed_secret_names": r_secret, "removed_pip_names": r_pip, "removed_ca_names": r_ca, "removed_py_names": r_py,
                     "removed_log_names": r_log, "names_passed": sorted(env), "runner_set": extra}

    def child(self, sid: str, argv: list, extra: dict, network: str) -> dict:
        start_utc, start_rel = utc(), self.rel()          # CE-IF2 — 시작 시각은 준비 (env · 로그 열기 · Popen) 전에 잡는다
        if min(self.group_left(), self.total_left()) <= 0:
            self.stop(sid, "단계 또는 전체 배정 소진 — 이 자식을 시작하지 않음")
        env, env_rec = self.child_env({"TMPDIR": str(self.plan["R"] / "tmp"), **extra})
        meta = {"step": sid, "group": self.group[0], "argv": argv, "cwd": str(self.plan["repo"]), "env": env_rec, "network": network,
                "group_allot_s": self.group[1], "timeout_s": None, "start_utc": start_utc, "start_rel": start_rel}
        self.require_owned(f"{sid} 시작 전")               # CE-B1 — 자식이 R · E2 의 경로로 쓰기 전에
        t = time.monotonic()
        fo = self.open_new("E", f"{sid}.stdout.log")
        try:
            fe = self.open_new("E", f"{sid}.stderr.log")
            try:
                p = subprocess.Popen(argv, cwd=str(self.plan["repo"]), env=env, stdout=fo, stderr=fe, start_new_session=True)
            finally:
                os.close(fe)
        finally:
            os.close(fo)
        timeout = min(self.group_left(), self.total_left())   # CE-IF2 — Popen 바로 뒤 다시 잰 남은 몫 (준비에 쓴 시간은 빠진다)
        meta["timeout_s"] = round(timeout, 3)
        self.log(f"{sid} start (timeout {timeout:.1f}s)")
        timed_out, survivors = False, False
        try:
            p.wait(timeout=max(0.0, timeout))
        except subprocess.TimeoutExpired:
            timed_out = True
            self._kill_group(p)
        if not timed_out:
            survivors = self._kill_group(p, only_if_alive=True)
        unconfirmed = p.returncode is None             # v3 · 자체 검토: TERM · KILL 뒤 5 s 더 기다려도 끝나지 않음
        meta.update({"end_utc": utc(), "end_rel": self.rel(), "elapsed_s": round(time.monotonic() - t, 3), "rc": p.returncode,
                     "timed_out": timed_out, "group_survivors_killed": survivors, "kill_unconfirmed": unconfirmed})
        self.dump("E", f"{sid}.meta.json", meta)
        self.steps.append({k: meta[k] for k in ("step", "group", "rc", "timed_out", "elapsed_s", "start_rel", "end_rel", "timeout_s")})
        self.log(f"{sid} end rc={p.returncode} timed_out={timed_out} elapsed={meta['elapsed_s']}s")
        if timed_out:
            self.stop(sid, f"timeout {round(timeout, 3)} s (프로세스 그룹 종료"
                           + (" · KILL 뒤 종료 미확인 — 남은 자손은 바깥 하네스의 정리가 받는다)" if unconfirmed else ")"))
        if p.returncode != 0:
            self.stop(sid, f"rc {p.returncode}")
        if survivors:
            self.stop(sid, "rc 0 이지만 같은 프로세스 그룹에 남은 자식이 있어 끊었다")
        self.check_budget(sid)
        return meta

    @staticmethod
    def _kill_group(p, only_if_alive=False) -> bool:
        """자식의 프로세스 그룹 (start_new_session) 을 TERM → KILL 로 끊는다. 그룹에 아무도 없으면 False.
        only_if_alive=True 는 정상 종료 뒤 남은 그룹원만 잡는다. 기다리는 동안 p.poll() 로 본 자식을 거둬 좀비가 그룹을 붙잡지 않게 한다."""
        p.poll()
        try:
            os.killpg(p.pid, 0)
        except (ProcessLookupError, PermissionError):
            return False
        for sig, wait in ((signal.SIGTERM, 5.0), (signal.SIGKILL, 5.0)):
            try:
                os.killpg(p.pid, sig)
            except ProcessLookupError:
                break
            end = time.monotonic() + wait
            gone = False
            while time.monotonic() < end:
                p.poll()
                try:
                    os.killpg(p.pid, 0)
                except ProcessLookupError:
                    gone = True
                    break
                time.sleep(0.05)
            if gone:
                break
        if p.poll() is None:
            try:
                p.wait(timeout=5.0)          # v3 · 자체 검토: KILL 뒤에도 끝나지 않는 자식 (D 상태 등) 에 무한히 매이지 않는다
            except subprocess.TimeoutExpired:
                pass                          # returncode 가 None 으로 남는다 → child() 가 '종료 미확인' 으로 적는다
        return True

    # ── 디스크 ──
    def du(self) -> dict:
        """CE-IF1 — du 는 rc 0 과 완전한 출력 (`<수>\\t<경로>\\n` 한 줄) 둘 다일 때만 센다. 아니면 CmdFailed (부분 합계를 '한도 안' 으로 보지 않는다).
        v4 판 (CF-IF4): 필수 세 경로 (R · E2 · outer) 가 모두 링크 아닌 폴더로 있을 때만 잰다 — 하나라도 없거나 링크 · 폴더 아님이면 CmdFailed (조용히
        건너뛰지 않는다 · 아무것도 재지 않는다). 표본은 S0 가 R · E2 를 소유한 뒤에만 있다 — 그 전에 부르면 CmdFailed. (CF-IF2) 하나하나의 timeout 은
        하네스 종료 시각 − 쓰기 몫 (`write_reserve_s`) 을 넘지 않는다 (남은 것이 없으면 부르지 않고 CmdFailed · 넘으면 끊김 → 미관측)."""
        if not {"R", "E"} <= set(self.owned):
            raise CmdFailed("du", None, "R · E2 를 소유하기 전 표본 — 표본은 S0 가 R · E2 를 소유한 뒤에만 있다 (CF-IF4)")
        if self.deadline is None:
            raise CmdFailed("du", None, "하네스 종료 시각을 모른다 — du 를 부르지 않는다 (CF-IF2)")
        need = (self.plan["R"], self.E, self.plan["outer"])          # 재구축: 봉인 폴더 없음 (PR 은 R 안) · v4: 셋 모두 필수
        for p in need:
            try:
                st = os.lstat(p)
            except OSError as exc:
                raise CmdFailed(f"du 필수 경로 {p}", None, f"없음 · 읽지 못함 ({type(exc).__name__}) — 세지 않는다 (CF-IF4)") from exc
            if not stat.S_ISDIR(st.st_mode):
                raise CmdFailed(f"du 필수 경로 {p}", None, "링크 아닌 폴더가 아님 — 세지 않는다 (CF-IF4)")
        parts, total = {}, 0
        for p in need:
            t = min(max(1.0, min(60.0, self.left())), self.deadline - self.plan["write_reserve_s"] - time.monotonic())
            if t <= 0:
                raise CmdFailed(f"du -sb {p}", None, f"하네스 종료 시각 − 쓰기 몫 {self.plan['write_reserve_s']:g} s 까지 남은 시간이 없다 — 부르지 않는다 (CF-IF2)")
            out = subprocess.run(["du", "-sb", str(p)], capture_output=True, text=True, timeout=t)
            m = re.fullmatch(r"(\d+)\t" + re.escape(str(p)) + r"\n", out.stdout)
            if out.returncode != 0 or not m:
                raise CmdFailed(f"du -sb {p}", out.returncode, out.stderr or f"출력 {out.stdout[:120]!r}")
            n = int(m.group(1))
            parts[str(p)] = n
            total += n
        return {"du_sb_total": total, "du_sb_parts": parts, "free_bytes": shutil.disk_usage(str(self.plan["repo"])).free}

    def disk_sample(self, label: str) -> None:
        try:
            d = self.du()
        except (CmdFailed, subprocess.TimeoutExpired, OSError) as exc:        # CE-IF1 — 표본을 못 얻으면 그 자리에서 멈춘다
            self.stop(label, f"du 실패 — {type(exc).__name__}: {str(exc)[:240]} (부분 합계를 '한도 안' 으로 보지 않는다)")
        obs = {"label": label, "utc": utc(), "t_rel": self.rel(), **d}
        self.disk.append(obs)
        self.log(f"disk {label}: {obs['du_sb_total']} B")
        if obs["du_sb_total"] > self.plan["disk_limit"]:
            self.stop(label, f"디스크 합계 {obs['du_sb_total']} B > {self.plan['disk_limit']} B")
        self.check_budget(f"disk {label}")

    # ── 멈춤 (첫 원인은 한 번만) ──
    def stop(self, sid: str, reason: str):
        rec = {"step": sid, "reason": reason, "utc": utc(), "t_rel": self.rel()}
        if self.stopped is None:
            self.stopped = rec
            self.log(f"STOP {sid}: {reason}")
            self.write_stop(rec)
            raise Stopped(rec)
        self.followups.append(rec)          # 첫 원인을 덮지 않는다
        raise Stopped(rec)

    def write_stop(self, rec: dict) -> None:
        """STOP.json (첫 원인 · 한 번만) — 이 호출이 소유한 E2 에만 · 정체 대조 뒤 (CE-B1: 소유 전 · 남의 E2 에는 쓰지 않는다). 있으면 덮지 않는다."""
        if "E" not in self.owned:
            return
        try:
            self.dump("E", "STOP.json", rec)
        except FileExistsError:
            pass


class Stopped(Exception):
    pass


# ── 승인 블록 · 사전 대조 ────────────────────────────────────────────────────────

def find_approval(text: str) -> tuple[dict | None, list, str | None]:
    """승인 블록 (울타리 하나 · 닫힘 · JSON 객체) 을 찾아 꼴을 본다 — 돌려줌 = (블록 또는 None, 문제, 울타리 안 원문).
    v4 판 (CF-N2): 겹친 키 거부 (object_pairs_hook — 마지막 값으로 덮지 않는다) · 최상위 칸 정확히 BLOCK_KEYS (11) · request = 정확히 {path, sha256} ·
    값은 비어 있지 않은 문자열 (request 는 객체) · user_text 가 공백뿐이 아님 · sha 칸 여섯 + request.sha256 = 64 자 소문자 hex · request_commit = 40 자
    소문자 hex. 문제마다 이름을 붙인다."""
    lines = text.split("\n")
    starts = [i for i, ln in enumerate(lines) if ln.strip() == APPROVAL_FENCE]
    if len(starts) != 1:
        return None, [f"승인 블록이 정확히 하나가 아님 ({len(starts)})"], None
    i = starts[0]
    ends = [k for k in range(i + 1, len(lines)) if lines[k].strip() == "```"]
    if not ends:
        return None, ["승인 블록이 닫히지 않음"], None
    raw = "\n".join(lines[i + 1:ends[0]])
    dups = []

    def pairs(kv):                                                     # v4 · CF-N2 — 겹친 키를 모은다 (어느 깊이든)
        d = {}
        for k, v in kv:
            if k in d:
                dups.append(k)
            d[k] = v
        return d
    try:
        blk = json.loads(raw, object_pairs_hook=pairs)
    except json.JSONDecodeError as exc:
        return None, [f"승인 블록 JSON 오류: {exc}"], raw
    if dups:
        return None, [f"승인 블록 JSON 에 겹친 키 {sorted(set(dups))} — 어느 값도 쓰지 않는다 (CF-N2)"], raw
    if not isinstance(blk, dict):
        return None, ["승인 블록이 JSON 객체가 아님"], raw
    P = []
    if blk.get("kind") != APPROVAL_KIND or blk.get("decision") != "APPROVED":
        P.append(f"승인 블록의 kind · decision 이 {APPROVAL_KIND} · APPROVED 가 아님")
    extra = sorted(set(blk) - set(BLOCK_KEYS))
    if extra:
        P.append(f"승인 블록에 모르는 칸 {extra} — 최상위 칸은 정확히 {len(BLOCK_KEYS)} (CF-N2)")
    for k in BLOCK_KEYS:
        v = blk.get(k)
        if not v:
            P.append(f"승인 블록에 {k} 없음")
        elif k == "request":                                                       # v3 · agy B3 (3) · v4 · CF-N2 — 정확히 두 칸
            if not isinstance(v, dict) or set(v) != {"path", "sha256"}:
                P.append("승인 블록 request 가 정확히 path · sha256 두 칸의 객체가 아님 (CF-N2)")
                continue
            for kk in ("path", "sha256"):
                if not isinstance(v[kk], str) or not v[kk].strip():
                    P.append(f"승인 블록 request.{kk} 가 비어 있지 않은 문자열이 아님 (CF-N2)")
            if isinstance(v["sha256"], str) and not re.fullmatch(r"[0-9a-f]{64}", v["sha256"]):
                P.append("승인 블록 request.sha256 이 64 자 소문자 hex 가 아님 (CF-N2)")
        elif not isinstance(v, str):
            P.append(f"승인 블록 {k} 가 비어 있지 않은 문자열이 아님 ({type(v).__name__} · CF-N2)")
        elif k == "user_text" and not v.strip():
            P.append("승인 블록 user_text 가 공백뿐 (CF-N2)")
        elif k in BLOCK_SHA_KEYS and not re.fullmatch(r"[0-9a-f]{64}", v):
            P.append(f"승인 블록 {k} 이 64 자 소문자 hex 가 아님 (CF-N2)")
        elif k == "request_commit" and not re.fullmatch(r"[0-9a-f]{40}", v):
            P.append("승인 블록 request_commit 이 40 자 sha 가 아님")
    return blk, P, raw


def sp_parent_problem(parent: Path, repo: Path) -> dict | None:
    """CE-B2 — 하네스와 같은 확인 (실행기 쪽 · 첫 쓰기 전): '/' 부터 부모까지 있는 조상마다 lstat (링크 아닌 디렉터리) · realpath(부모) = 고정 문자열 ·
    부모가 저장소 밖 (실제 경로). 문제 (키 하나) 또는 None."""
    if not parent.is_absolute():
        return {"sp_parent_not_absolute": str(parent)}
    cur = Path("/")
    for part in parent.parts[1:]:
        cur = cur / part
        try:
            st = os.lstat(cur)
        except FileNotFoundError:
            return {"sp_parent_missing": str(parent)}
        except OSError as exc:
            return {"sp_ancestor_unreadable": f"{cur} ({exc.strerror})"}
        if stat.S_ISLNK(st.st_mode):
            return {"sp_ancestor_link": str(cur)}
        if not stat.S_ISDIR(st.st_mode):
            return {"sp_ancestor_not_dir": str(cur)}
    real = os.path.realpath(parent)
    if real != str(parent):
        return {"sp_parent_realpath": {"string": str(parent), "realpath": real}}
    repo_real = os.path.realpath(repo)
    if os.path.commonpath([repo_real, real]) == repo_real:
        return {"sp_parent_in_repo": str(parent)}
    return None


def harness_deadline(plan: dict, mode: str) -> tuple[float | None, str | None]:
    """v4 · CF-IF2 — 하네스가 준 종료 시각 (env DEADLINE_ENV · CLOCK_MONOTONIC 의 절대값). 돌려줌 = (시각, None) 또는 (None, 이름 붙은 문제):
    없음 · 수로 못 읽음 · 유한한 수가 아님 · 이미 지남 · 지금부터 하네스 상한 (`harness_limits[mode]`) 보다 멂."""
    raw = os.environ.get(DEADLINE_ENV)
    if raw is None:
        return None, f"하네스 종료 시각 env {DEADLINE_ENV} 가 없다 — 하네스 밖에서 부른 실행기는 시작하지 않는다 (CF-IF2)"
    try:
        v = float(raw)
    except ValueError:
        return None, f"하네스 종료 시각 env {DEADLINE_ENV} 를 수로 읽지 못함 (CF-IF2)"
    if not math.isfinite(v):
        return None, f"하네스 종료 시각 env {DEADLINE_ENV} 가 유한한 수가 아님 (CF-IF2)"
    left = v - time.monotonic()
    if left <= 0:
        return None, f"하네스 종료 시각 env {DEADLINE_ENV} 가 이미 지났다 ({left:.3f} s · CF-IF2)"
    lim = float(plan["harness_limits"][mode])
    if left > lim:
        return None, f"하네스 종료 시각 env {DEADLINE_ENV} 가 지금부터 하네스 상한 {lim:g} s 보다 멀다 ({left:.3f} s · CF-IF2)"
    return v, None


#: v4 · CF-B1 · B2 · 2 차 MS-2 (주 세션 검토) — git 의 실제 대상 (작업트리) 을 읽는 rev-parse 옵션 · 읽은 값의 이름. git_target (precheck · S0) 과
#: read_refs (게시 직전 · 게시 뒤) 가 이 튜플을 같이 쓴다 — 둘이 어긋나지 않게 (시험 T94 가 둘의 argv 를 글자로 본다).
TARGET_ARGS = ("--show-toplevel", "--absolute-git-dir", "--path-format=absolute", "--git-common-dir", "--git-path", "index")
TARGET_KEYS = ("toplevel", "git_dir", "common_dir", "index")


def git_target(run: "Run") -> tuple[dict | None, object]:
    """v4 · CF-B1 · B2 — git 의 실제 대상: `rev-parse <TARGET_ARGS>` = `--show-toplevel --absolute-git-dir --path-format=absolute --git-common-dir
    --git-path index` (바이트 · 정확히 네 줄). 저장소 · 저장소/.git · 저장소/.git · 저장소/.git/index 여야 한다 (core.worktree · gitfile · 연결 작업트리 ·
    다른 index 를 여기서 잡는다 · env 재지정은 main 이 먼저 거부). 돌려줌 = (읽은 값 {toplevel, git_dir, common_dir, index} 또는 None, 문제 또는 None)."""
    repo = run.plan["repo"]
    want = {"toplevel": str(repo), "git_dir": str(repo / ".git"), "common_dir": str(repo / ".git"), "index": str(repo / ".git" / "index")}
    g = run.git("rev-parse", *TARGET_ARGS, text=False)
    try:
        lines = g.stdout.decode("utf-8").split("\n")
    except UnicodeDecodeError:
        lines = None
    if g.returncode != 0 or lines is None or len(lines) != 5 or lines[4] != "":
        return None, f"git 대상을 읽지 못함 (rev-parse rc {g.returncode}) — 실제 대상을 확인하지 못함 (CF-B2)"
    got = dict(zip(TARGET_KEYS, lines[:4]))
    real = os.path.realpath(repo)
    if got != want or real != str(repo):
        return got, {"git 대상이 이 저장소가 아니다 (toplevel · git 폴더 · 공통 폴더 · index — core.worktree · gitfile · 재지정 · CF-B2)":
                     {"want": want, "got": got, "repo_realpath": real}}
    return got, None


def bound_branch(run: "Run") -> tuple[str | None, str | None]:
    """v4 · CF-B1 — 묶을 가지: `symbolic-ref -q HEAD` (바이트) 가 rc 0 · 한 줄 · `refs/heads/` 로 시작하는 전체 이름일 때만. 떨어진 HEAD · 그 밖 → 문제."""
    g = run.git("symbolic-ref", "-q", "HEAD", text=False)
    try:
        out = g.stdout.decode("utf-8")
    except UnicodeDecodeError:
        out = None
    if g.returncode != 0 or out is None or not re.fullmatch(r"refs/heads/[^\x00-\x20\x7f]+\n", out):
        return None, (f"HEAD 가 refs/heads/ 가지를 가리키지 않는다 (symbolic-ref rc {g.returncode}) — 떨어진 HEAD 이거나 읽지 못함 · 묶을 가지가 없다 "
                      "(CF-B1)")
    return out[:-1], None


def require_plain_repo(run: "Run") -> None:
    """v5 (CG-B1 · 주 세션) — 첫 `status` 앞의 문 (checks · S10): status 가 남의 프로그램을 돌리거나 변경을 말하지 않게 하는 저장소 상태 셋이 있으면 예외.
    ① 저장소 자신의 설정이 파일 내용을 거르게 하는 프로그램 (필터 · textconv) ② 서브모듈 (gitlink 160000 — status 가 안쪽 저장소의 git 을 따로 부르고 그쪽
    필터가 돈다) ③ index 의 보통 (H) 이 아닌 표시 — 숨김 (assume-unchanged · skip-worktree: 그 파일의 작업트리 변경을 status 가 말하지 않는다) · 병합 중.
    셋 다 인자로 끌 수 없다. 적는 것 = 수와 이름 앞 셋 (설정 값은 적지 않는다)."""
    names = run.git_ok("config", "--name-only", "--list", "-z", what="config --list (이름만)").split("\0")
    rows = [r.partition("\t") for r in run.git_ok("ls-files", "-s", "-v", "-z", what="ls-files -s -v").split("\0") if r]    # '<표시> <모드> <sha> <단>\t<경로>'
    found = {"파일 내용을 거르는 프로그램을 부르는 저장소 설정": sorted({n for n in names if RUNS_PROGRAM.fullmatch(n)}),
             "서브모듈": [path for meta, _, path in rows if meta.split()[1] == "160000"],
             "index 의 숨김 · 병합 중 표시 (assume-unchanged · skip-worktree)": [path for meta, _, path in rows if meta[0] != "H"]}
    bad = [f"{what} {len(v)} ({' · '.join(ascii(x)[1:-1] for x in v[:3])})" for what, v in found.items() if v]
    if bad:
        raise RuntimeError(f"git status 를 믿을 수 없는 저장소 — {' · '.join(bad)} — 인자로 끌 수 없어 멈춘다 (CG-B1)")


def checks(run: Run) -> tuple[dict, list, str]:
    """S0 와 precheck 가 같이 쓰는 읽기 전용 대조 — 만들거나 쓰지 않는다.
    v4 판: 하네스 종료 시각 (CF-IF2) · git 의 실제 대상 (CF-B2) · 묶을 가지 · HEAD (CF-B1) 를 보고, identity 에 작업트리 · 가지 · HEAD 를 더한다.
    v4 판 3 차 (MS-4): 읽은 작업트리 (toplevel) · 가지 = 계획의 approved_target 일 때만 (못 읽음도 다름) — 승인된 대상은 info 에 (identity 밖).
    v5 판: 필터 · textconv 설정 · 서브모듈 · 숨김 표시가 있으면 그것에 걸리는 git (status · log -S) 앞에서 예외로 멈춘다 (`require_plain_repo` · PC-1 의
    통제된 거부 · rc 2) · 대체 ref · 접붙임 파일이 있으면 문제 (CG-B2)."""
    plan, P, info = run.plan, [], {}
    t = time.monotonic()
    info["runner"] = {"sys_executable": sys.executable, "isolated": bool(sys.flags.isolated),
                      "dont_write_bytecode": bool(sys.flags.dont_write_bytecode), "sha256": sha_file(__file__)}
    if os.path.realpath(sys.executable) != plan["py"] or not sys.flags.isolated or not sys.flags.dont_write_bytecode:
        P.append({"runner_interpreter": info["runner"]})

    def need(*args, what=None, **kw):
        """필수 git (CE-IF1) — 실패면 문제로 적고 None (빈 · 일부 출력을 '0' · '변경 없음' 으로 보지 않는다)."""
        try:
            return run.git_ok(*args, what=what, **kw)
        except CmdFailed as exc:
            P.append(str(exc))
            return None

    head = (need("rev-parse", "HEAD", what="rev-parse HEAD") or "").strip()
    info["head"] = head
    head_ok = bool(re.fullmatch(r"[0-9a-f]{40}", head))
    if not head_ok:                                                                  # v4 · CF-B1 — 묶을 HEAD (40 자 소문자 hex)
        P.append(f"HEAD 가 40 자 sha 가 아님 ({head[:60]!r}) — 묶을 HEAD 가 없다 (CF-B1)")
    require_plain_repo(run)                                                          # v5 · CG-B1 — 필터 설정 · 서브모듈 · 숨김 표시 (status · log -S 앞)
    repl = need("for-each-ref", "--format=%(refname)", "refs/replace/", what="for-each-ref refs/replace/")   # v5 · CG-B2
    if repl:
        P.append(f"대체 객체 ref 가 있다 ({len(repl.split())} · {repl.split()[:3]}) — 시작하지 않는다 (사람이 보는 git 과 실행기가 보는 원본이 다르다 · CG-B2)")
    if os.path.lexists(plan["repo"] / ".git" / "info" / "grafts"):
        P.append("접붙임 파일 .git/info/grafts 가 있다 — 시작하지 않는다 (커밋의 부모를 바꿔 읽게 한다 · CG-B2)")
    run.deadline, dlp = harness_deadline(plan, run.mode)                             # v4 · CF-IF2 — 하네스 종료 시각
    info["deadline"] = {"env": DEADLINE_ENV, "left_s": None if run.deadline is None else round(run.deadline - time.monotonic(), 3)}
    if dlp:
        P.append(dlp)
    worktree, wtp = git_target(run)                                                  # v4 · CF-B1 · B2 — 실제 대상 (작업트리 · git 폴더 · index)
    if wtp:
        P.append(wtp)
    branch, brp = bound_branch(run)                                                  # v4 · CF-B1 — 묶을 가지 (전체 이름)
    if brp:
        P.append(brp)
    approved = plan.get("approved_target")                                           # v4 판 3 차 · MS-4 — 승인된 대상 (계획 값 · identity 밖)
    seen = {"toplevel": (worktree or {}).get("toplevel"), "branch": branch}          # 읽은 대상 (못 읽음 = None)
    info["approved_target"] = approved
    if None in seen.values() or seen != approved:                                    # 못 읽음도 다름 (계획에 없거나 꼴이 틀려도 다름)
        P.append({"묶을 작업트리 · 가지가 승인된 대상이 아니다 (계획 approved_target · MS-4 — 못 읽음도 다름)": {"want": approved, "got": seen}})
    ledger = need("show", f"HEAD:{plan['ledger_rel']}", what="show HEAD:원장") or ""
    blk, bp, raw = find_approval(ledger)
    P += bp
    info["approval"] = blk
    if blk and not bp:
        def at_head(rel):
            g = run.git("show", f"HEAD:{rel}", text=False)                          # CE-IF1 — Run.git 경유 (바이트 · rc 0 일 때만 sha)
            return sha_bytes(g.stdout) if g.returncode == 0 else None
        if blk["request"]["path"] != plan["request_rel"]:      # 승인된 요청서가 이 실행기의 요청서인가 (다른 요청서 + 그 sha 로 바꿔 넣기 거부)
            P.append(f"승인 블록의 요청서 경로가 {plan['request_rel']} 가 아님 ({blk['request']['path']})")
        if at_head(blk["request"]["path"]) != blk["request"]["sha256"]:
            P.append("요청서 sha 가 승인 블록과 다름 (HEAD)")
        for key, rel in (("runner_sha256", plan["runner_rel"]), ("harness_sha256", plan["harness_rel"]), *plan["tools"].items()):
            on_disk = sha_file(plan["repo"] / rel) if (plan["repo"] / rel).is_file() else None
            if at_head(rel) != blk[key] or on_disk != blk[key]:
                P.append(f"{rel} 의 sha 가 승인 블록 ({key}) 과 다름 (HEAD 또는 작업트리)")
        if sha_file(__file__) != blk["runner_sha256"]:
            P.append("지금 돌고 있는 실행기 파일의 sha 가 승인 블록과 다름")
        rc = blk["request_commit"]
        if run.git("merge-base", "--is-ancestor", rc, "HEAD").returncode != 0:
            P.append(f"요청 커밋 {rc} 이 HEAD 의 조상이 아님")
        intro = (need("log", "--format=%H", f"-S{APPROVAL_FENCE}", "--", plan["ledger_rel"], what="log -S 승인 울타리") or "").split()
        info["approval_commit"] = intro[0] if len(intro) == 1 else intro
        if len(intro) != 1:
            P.append(f"승인 블록을 넣은 커밋이 하나가 아님 ({intro})")
        elif run.git("merge-base", "--is-ancestor", rc, intro[0]).returncode != 0:
            P.append("승인 블록 커밋이 요청 커밋 뒤가 아님")
        else:
            if intro[0] == rc:                                               # v3 · agy B3 (2) (덤)
                P.append("승인 블록 커밋이 요청 커밋과 같다 — 요청 커밋 뒤의 별도 커밋이어야 한다")
            _, bp_at, raw_at = find_approval(need("show", f"{intro[0]}:{plan['ledger_rel']}", what="show 도입 커밋:원장") or "")
            if bp_at or raw_at != raw:                                       # v3 · Codex V2-N3 · agy B3 (1)
                P.append("승인 블록 본문이 도입 커밋의 것과 다르다 — 도입 뒤 승인 대상이 바뀌면 새 승인이 필요하다")
        g_rc = run.git("show", f"{rc}:{blk['request']['path']}", text=False)                 # CE-IF1 — Run.git 경유 (날 git show 0)
        if g_rc.returncode != 0 or sha_bytes(g_rc.stdout) != blk["request"]["sha256"]:   # v3 · 요청 커밋이 고정하는 대상
            P.append("요청 커밋의 요청서가 승인 블록의 sha 와 다르다 — 승인은 요청 커밋에 있던 바이트에만 쓴다")
        changed = need("diff", "--name-only", rc, "HEAD", "--", *plan["guarded"], *plan["protected_trees"],
                       what="diff --name-only (요청 커밋 → HEAD · 보호 경로)")             # CE-IF1 — 실패를 '바뀐 경로 0' 으로 보지 않는다
        if changed is not None and changed.split():
            P.append({"요청 커밋 뒤 바뀐 보호 경로": changed.split()})
    porcelain = need("status", "--porcelain=v1", "--untracked-files=all", what="status (전체 작업트리)")
    if porcelain is None:                                                            # CE-IF1 — 문제로 적었다 (S0 는 여기서 멈춘다)
        porcelain = ""
    cached = run.git("diff", "--cached", "--name-only", "-z")
    staged = [x for x in cached.stdout.split("\0") if x]
    info["staged_before"] = staged
    if cached.returncode != 0:                                                       # V3-N2 — 못 읽은 index 를 '스테이지 0' 으로 보지 않는다
        P.append(f"git diff --cached 실패 (rc {cached.returncode}) — index 를 읽지 못함 (스테이지 0 으로 보지 않는다)")
    if staged:                                                                       # v3 · Codex V2-N1 · agy B5
        P.append({"스테이지된 변경 (실행 전 index 는 HEAD 와 같아야 한다 · 사용자 스테이지는 건드리지 않는다)": staged})
    dirty = run.git("status", "--porcelain=v1", "--untracked-files=all", "--", *plan["guarded"], *plan["protected_trees"])
    if dirty.returncode != 0:                                                        # V3-N2 (같은 꼴) — 작업트리를 못 읽으면 '변경 0' 으로 보지 않는다
        P.append(f"git status 실패 (rc {dirty.returncode}) — 보호 경로 작업트리를 확인하지 못함")
    if dirty.stdout.strip():
        P.append({"보호 경로 작업트리 변경": dirty.stdout.splitlines()})
    info["porcelain_lines"] = len(porcelain.splitlines())
    info["trees"] = {p: (need("rev-parse", f"HEAD:{p}", what=f"rev-parse HEAD:{p}") or "").strip() or None for p in plan["protected_trees"]}
    P += [{"tree": p, "want": w, "got": info["trees"][p]} for p, w in plan["protected_trees"].items() if info["trees"][p] != w]
    info["files"] = {p: (sha_file(plan["repo"] / p) if (plan["repo"] / p).is_file() else None) for p in plan["protected_files"]}
    P += [{"file": p, "want": w, "got": info["files"][p]} for p, w in plan["protected_files"].items() if info["files"][p] != w]
    exp = plan["interpreter"]
    interp = {"path": exp["path"], "is_symlink": os.path.islink(exp["path"]), "size": os.path.getsize(exp["path"]), "sha256": sha_file(exp["path"]),
              "version": platform.python_version(), "build": list(platform.python_build()), "compiler": platform.python_compiler(),
              "implementation": platform.python_implementation(), "system": platform.system(), "machine": platform.machine(),
              "libc": " ".join(platform.libc_ver()).strip()}
    info["interpreter"] = interp
    P += [{"interpreter": k, "want": w, "got": interp[k]} for k, w in exp.items() if interp[k] != w]
    deb = {}
    for k in plan["deb"]:                                                            # CE-IF1 — rc 0 과 판 문자열 둘 다
        q = subprocess.run(plan["dpkg_query"] + [k], capture_output=True, text=True, timeout=min(10.0, run.left()))
        deb[k] = {"rc": q.returncode, "stdout": q.stdout, "stderr_head": q.stderr[:200]}
    info["deb"] = deb
    P += [{"deb": k, "want": w, "got": deb[k]} for k, w in plan["deb"].items() if deb[k]["rc"] != 0 or deb[k]["stdout"] != w]
    dv = subprocess.run(plan["dpkg_v"] + [plan["dpkg_verify"]["package"]], capture_output=True, text=True, timeout=min(30.0, run.left()))
    info["dpkg_verify"] = {"stdout": dv.stdout, "rc": dv.returncode, "stderr_head": dv.stderr[:200]}
    if dv.returncode != 0 or dv.stdout != plan["dpkg_verify"]["stdout"]:            # CE-IF1 — 11 월 기록 = rc 0 · 이 한 줄 (둘 다)
        P.append({"dpkg_verify": info["dpkg_verify"]})
    info["source_sha"] = {p: sha_file(p) for p in plan["source_sha"]}
    P += [{"source": p, "want": w, "got": info["source_sha"][p]} for p, w in plan["source_sha"].items() if info["source_sha"][p] != w]
    cert = run.environ.get("PIP_CERT")
    if not cert or not os.path.isfile(cert):
        P.append("PIP_CERT 가 없거나 파일이 아님 (유효 CA 가 고정되지 않는다 · ENV18-N1)")
        info["pip_cert"] = None
    else:
        info["pip_cert"] = {"size": os.path.getsize(cert), "sha256": sha_file(cert), "note": "경로는 적지 않는다"}
    info["env_names"] = {"ca_present": sorted(k for k in run.environ if k in CA_NAMES),
                         "pip_present": sorted(k for k in run.environ if k.startswith("PIP_")),
                         "secret_shaped_present": sorted(k for k in run.environ if SECRET_NAME.search(k)),
                         "proxy_present": sorted(k for k in run.environ if "proxy" in k.lower())}
    info["netrc_present"] = os.path.exists(os.path.expanduser("~/.netrc"))
    sp = plan["sp"]                                                                  # 재구축 §3-2 · §4-3 16 — SP₀ (다시 만든 경로 문자열)
    anc = sp_parent_problem(sp.parent, plan["repo"])                                 # CE-B2 — 조상 링크 · 실제 경로 · 저장소 밖
    sp_dir = anc is None and sp.is_dir() and not os.path.islink(sp)
    info["sp"] = {"parent_ok": anc is None, "parent_problem": anc, "is_dir_not_link": sp_dir,
                  "entries": sorted(os.listdir(sp)) if sp_dir else None,
                  "note": "SP₀ = 다시 만든 경로 문자열 (D1 (A)) — 이전 컨테이너의 파일이 아니다 · 한 단계는 하네스 precheck 가 만든다"}
    if anc is not None:
        P.append(anc)
    elif not sp_dir:
        P.append({"sp_not_dir": str(sp)})
    elif info["sp"]["entries"] != [plan["outer"].name]:                              # 하네스 출력 밖의 것 (R · c4e1 · c4a · 그 밖) 이 있으면 멈춤 (§3-2 · §6)
        P.append({"sp_entries": info["sp"]["entries"]})
    for p in (plan["R"], run.E):
        if os.path.lexists(p):
            P.append({"path_exists": str(p)})
    info["free_bytes"] = shutil.disk_usage(str(plan["repo"])).free
    if info["free_bytes"] < plan["free_min"]:
        P.append({"free_bytes": info["free_bytes"]})
    hp = plan["repo"] / plan["harness_rel"]
    info["identity"] = {"request_rel": plan["request_rel"],                         # CE-B3 — precheck 와 run 이 같은 요청 · 승인 · 실행기 · 하네스인가
                        "request_sha256": blk["request"].get("sha256") if blk and isinstance(blk.get("request"), dict) else None,
                        "request_commit": blk.get("request_commit") if blk else None,
                        "approval_commit": info.get("approval_commit"),
                        "approval_block_sha256": sha_bytes(raw.encode("utf-8")) if raw is not None else None,
                        "runner_sha256": info["runner"]["sha256"],
                        "harness_sha256": sha_file(hp) if hp.is_file() and not hp.is_symlink() else None,
                        "worktree": worktree, "branch": branch, "head": head if head_ok else None}    # v4 · CF-B1 — 묶음 (precheck ↔ S0 strict_same)
    info["elapsed_s"] = round(time.monotonic() - t, 3)
    limit = plan["precheck_s"] if run.mode == "precheck" else plan["s0"]["allot"]
    if info["elapsed_s"] > limit:
        P.append(f"사전 대조가 {limit} s 를 넘음 ({info['elapsed_s']} s)")
    return info, P, porcelain


# ── S0 · 단계 · S10 ─────────────────────────────────────────────────────────────

def read_precheck(plan: dict) -> tuple[dict | None, str | None]:
    """CE-B3 — `SP₀/c4env18r_outer/precheck/` 를 '/' 부터 O_NOFOLLOW 로 연다. 정확히 세 이름 · 셋 모두 lstat 으로 링크 아닌 일반 파일 (링크 수 1) 임을
    **먼저** 본 뒤 (FIFO · 링크 · 하드링크는 열지 않는다) 하나씩 O_NOFOLLOW | O_NONBLOCK 로 열어 fstat = lstat (장치 · inode · 종류 · 링크 수 · 크기) 일
    때만 한 번 읽는다. 돌려주는 것 = ({이름: 바이트}, None) 또는 (None, 거부 사유) — 대조 · 사본은 이 바이트로만 한다."""
    pre = plan["outer"] / "precheck"
    try:
        dfd = open_dir(pre)
    except FileNotFoundError:
        return None, "precheck 의 바깥 반환이 없다 — precheck 1 회 뒤에만 실행한다 (precheck 폴더 없음)"
    except OSError as exc:
        return None, f"precheck 기록을 읽지 못함 (폴더를 링크 없이 열지 못함 · {type(exc).__name__}: {exc.strerror})"
    try:
        names = sorted(os.listdir(dfd))
        if "outer_return.json" not in names:
            return None, "precheck 의 바깥 반환이 없다 — precheck 1 회 뒤에만 실행한다"
        if names != sorted(PRECHECK_FILES):
            return None, f"precheck 기록 폴더가 정확히 셋 ({' · '.join(PRECHECK_FILES)}) 이 아니다: {names[:8]}"
        sts = {}
        for n in PRECHECK_FILES:
            st = os.stat(n, dir_fd=dfd, follow_symlinks=False)
            if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
                return None, f"precheck 기록 {n} 이 링크 아닌 일반 파일 (링크 수 1) 이 아니다 (mode {oct(st.st_mode)} · 링크 수 {st.st_nlink}) — 열지 않는다"
            sts[n] = st
        data = {}
        for n in PRECHECK_FILES:
            st = sts[n]
            fd = os.open(n, READ_FLAGS, dir_fd=dfd)
            try:
                fst = os.fstat(fd)
                if (fst.st_dev, fst.st_ino, fst.st_mode, fst.st_nlink, fst.st_size) != (st.st_dev, st.st_ino, st.st_mode, st.st_nlink, st.st_size):
                    return None, f"precheck 기록 {n} 이 lstat 과 연 파일 사이에 바뀌었다"
                b = read_fd(fd)
            finally:
                os.close(fd)
            if len(b) != st.st_size:
                return None, f"precheck 기록 {n} 의 읽은 크기 {len(b)} ≠ lstat {st.st_size}"
            data[n] = b
        return data, None
    except OSError as exc:
        return None, f"precheck 기록을 읽지 못함 ({type(exc).__name__}: {exc.strerror})"
    finally:
        os.close(dfd)


def precheck_record_problems(run: Run, info: dict, data: dict) -> list:
    """CE-B3 — 읽은 바이트 셋의 내용 대조: 바깥 반환의 kind · mode · rc · argv · cwd · 시작한 스크립트 sha · 하네스 sha · 로그 크기 · sha = 지금 값 · 읽은
    바이트 (형까지), precheck stdout 의 문제 0 · 실행기 sha · 요청 · 승인 identity = 지금 것."""
    plan = run.plan
    try:                                                              # v3 · agy V2-N5 — 깨진 기록은 통제된 거부로
        r = json.loads(data["outer_return.json"].decode("utf-8"))
        out = json.loads(data["stdout.log"].decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        return [f"precheck 기록을 읽지 못함 ({type(exc).__name__})"]
    if not isinstance(r, dict) or not isinstance(out, dict):
        return ["precheck 기록이 JSON 객체가 아니다"]
    P = []
    if not strict_same(r.get("rc"), 0) or out.get("problems") != [] or out.get("runner_sha256") != info["runner"]["sha256"]:
        P.append("precheck 가 rc 0 · 문제 0 · 같은 실행기 sha 로 끝나지 않았다")
    me = list(sys.orig_argv)                                          # 지금 호출 (하네스가 준 argv 그대로 · 인터프리터 옵션 포함)
    if not me or me[-1] != "run":
        P.append(f"지금 실행기 argv 의 끝이 run 이 아니다 ({me[-1:]}) — precheck argv 를 대조할 수 없다")
    launched = sys.argv[0]                                            # 하네스가 시작한 스크립트 (운영 = 이 파일)
    want = {"kind": "C4ENV_REBUILD_OUTER_RETURN", "mode": "precheck", "rc": 0, "argv": me[:-1] + ["precheck"], "cwd": str(plan["repo"]),
            "runner_sha256_at_launch": sha_file(launched) if os.path.isfile(launched) else None,
            "harness_sha256": info["identity"]["harness_sha256"],
            "stdout": {"bytes": len(data["stdout.log"]), "sha256": sha_bytes(data["stdout.log"])},
            "stderr": {"bytes": len(data["stderr.log"]), "sha256": sha_bytes(data["stderr.log"])}}
    for k, w in want.items():
        got = r.get(k)
        if k in ("stdout", "stderr") and isinstance(got, dict):
            got = {"bytes": got.get("bytes"), "sha256": got.get("sha256")}
        if w is None or not strict_same(got, w):
            P.append({"precheck 바깥 반환이 지금 값 · 읽은 바이트와 다르다": k, "want": w, "got": got})
    if not strict_same(out.get("identity"), info["identity"]):
        P.append({"precheck 의 요청 · 승인 identity 가 지금과 다르다": {"precheck": out.get("identity"), "now": info["identity"]}})
    return P


def s0(run: Run) -> None:
    plan = run.plan
    run.group = ("S0", plan["s0"]["allot"], run.t0)
    info, P, porcelain = checks(run)
    data, why = read_precheck(plan)                                   # CE-B3 — 대조 · 사본은 이 바이트로만 (사본 전에 다시 읽지 않는다)
    if why:
        P.append(why)
    else:
        P += precheck_record_problems(run, info, data)
    ident = info["identity"]
    run.bound = {"worktree": ident.get("worktree"), "branch": ident.get("branch"), "head": ident.get("head")}   # v4 · CF-B1 · 2 차 MS-2 — precheck 와
    if not run.bound["worktree"] or not run.bound["branch"] or not run.bound["head"]:                             # 같은 값 (위 strict_same) · S10 은 이것만 쓴다
        P.append("묶을 작업트리 · 가지 · HEAD 가 없다 — 시작하지 않는다 (CF-B1 · MS-2)")
    if P:
        print(json.dumps({"mode": "run", "stage": "S0", "problems": P, "info": info}, ensure_ascii=False, indent=1, default=str))
        run.log("S0 사전 조건 실패 — 시작하지 않음 (기록 폴더를 만들지 않았다)")
        sys.exit(2)
    if plan["R"].parent != plan["sp"]:
        raise NotOwned(f"R ({plan['R']}) 이 SP₀ 바로 아래가 아니다 — 설정 오류 (만들지 않는다)")
    sp_fd = open_dir(plan["sp"])          # CE-B2 — '/' 부터 O_NOFOLLOW (확인 뒤 링크로 바뀐 조상을 따라가지 않는다)
    try:
        run.own("R", sp_fd, plan["R"])    # SP₀ 는 하네스 precheck 가 만들었다 — 여기서는 R · R/tmp · E2 만 (있으면 실패 · CE-B1 소유)
    finally:
        os.close(sp_fd)
    run.mkdir("R", "tmp")
    ev_fd = open_dir(run.E.parent)
    try:
        run.own("E", ev_fd, run.E)
    finally:
        os.close(ev_fd)
    run.write("E", "00_porcelain_start.txt", porcelain)
    run.write("E", "00_runner.py", Path(__file__).read_bytes())
    run.write("E", "00_harness.py", (plan["repo"] / plan["harness_rel"]).read_bytes())
    base = (plan["repo"] / plan["base_runner_rel"]).read_text(encoding="utf-8").splitlines(keepends=True)
    mine = Path(__file__).read_text(encoding="utf-8").splitlines(keepends=True)
    run.write("E", "00_runner_vs_v3.diff", "".join(difflib.unified_diff(base, mine, plan["base_runner_rel"], plan["runner_rel"])))
    run.mkdir("E", "00_precheck_before_t0")                           # CE-B3 — 사본 = 대조한 그 바이트 · x 모드 · 다시 읽어 sha 대조
    for n in PRECHECK_FILES:
        run.write("E", f"00_precheck_before_t0/{n}", data[n])
        if run.read_sha("E", f"00_precheck_before_t0/{n}") != sha_bytes(data[n]):
            raise RuntimeError(f"precheck 사본 {n} 을 다시 읽은 sha 가 대조한 바이트와 다르다")
    info["precheck_copy"] = {n: {"bytes": len(data[n]), "sha256": sha_bytes(data[n])} for n in PRECHECK_FILES}
    info["runner_copy_sha256"] = run.read_sha("E", "00_runner.py")
    info["t0_utc"] = run.t0_utc
    run.dump("E", "00_s0_precheck.json", info)
    blk = info["approval"]
    run.write("E", "00_approval.json", json.dumps({"approval_block": blk, "approval_commit": info["approval_commit"], "t0_utc": run.t0_utc},
                                                  ensure_ascii=False, sort_keys=True, indent=1) + "\n")
    run.steps.append({"step": "S0-checks", "group": "S0", "rc": 0, "timed_out": False, "elapsed_s": info["elapsed_s"], "start_rel": 0.0,
                      "end_rel": run.rel(), "timeout_s": plan["s0"]["allot"]})
    run.check_budget("S0")
    run.child("00_bundled_check", plan["s0"]["bundled"], {}, "0")
    run.log(f"S0 ok head={info['head'][:12]}")


def groups(run: Run) -> None:
    plan = run.plan
    for name, allot, children in plan["groups"]:
        run.group = (name, allot, time.monotonic())
        for sid, argv, extra, net in children:
            if sid in plan["options_guard_before"]:
                options_guard_profile(run, sid)                  # §4-4 — 시작 전 Pf sha = 고정값
            try:
                run.child(sid, argv, extra, net)
                if sid == plan["check_ok_step"] and b"check OK" not in (run.E / f"{sid}.stdout.log").read_bytes():
                    run.stop(sid, "rc 0 이지만 'check OK' 출력 없음")
            except Stopped:
                if sid == plan["check_ok_step"] and s8_ran_not_ok(run, sid):
                    probe_diff(run)                              # §4-3 17 — 첫 원인은 이미 STOP.json · 이 기록의 실패는 followups
                raise
            if sid == plan["records_step"]:
                records_vs_nov(run)                              # S9a 바이트 34 · D5
            if sid == plan["seal_step"]:
                probe_vs_seal(run)                               # S9c · §4-4
            if sid == plan["gate_step"]:
                gate_report(run)                                 # S9d 대상 8
                hashless_rows(run)                               # S9e (CE-B4) — K · G 뒤 · 영역 둘의 해시 없는 줄
        if name in plan["disk_after"]:
            run.disk_sample(name)


# ── 재구축에서 더한 대조 (S8 실패 기록 · S9a 바이트 · D5 · S9c · §4-4 · S9d) ───────────────────

def internal_step(run: Run, sid: str, t: float, ok: bool) -> None:
    run.steps.append({"step": sid, "group": run.group[0], "rc": 0 if ok else 1, "timed_out": False, "elapsed_s": round(time.monotonic() - t, 3),
                      "start_rel": round(t - run.t0, 3), "end_rel": run.rel(), "timeout_s": None})


def compare_dirs(probe: Path, seal: Path) -> dict:
    """두 폴더의 바로 아래 항목을 이름으로 맞춰 바이트로 대조한다 (stdlib · 하위 폴더 · 링크는 따라가지 않고 다름으로)."""
    def entry(p: Path):
        if os.path.islink(p):
            return {"type": "link"}
        if p.is_dir():
            return {"type": "dir"}
        if p.is_file():
            b = p.read_bytes()
            return {"type": "file", "size": len(b), "sha256": sha_bytes(b)}
        return {"type": "other"}
    a = sorted(os.listdir(probe)) if probe.is_dir() else []
    b = sorted(os.listdir(seal)) if seal.is_dir() else []
    rows = []
    for n in sorted(set(a) | set(b)):
        x = entry(probe / n) if n in a else None
        y = entry(seal / n) if n in b else None
        same = bool(x and y and x["type"] == y["type"] == "file" and (probe / n).read_bytes() == (seal / n).read_bytes())
        rows.append({"name": n, "probe": x, "seal": y, "same": same})
    return {"probe": str(probe), "seal": str(seal), "n_probe": len(a), "n_seal": len(b), "n_same": sum(r["same"] for r in rows), "rows": rows}


def s8_ran_not_ok(run: Run, sid: str) -> bool:
    """S8 이 실제로 돌았고 (meta 있음) rc 0 · timeout 없음 · 'check OK' 가 아닌가 — 돌지 않았거나 check OK 뒤의 사후 초과면 07_probe_diff 를 쓰지 않는다."""
    meta = run.E / f"{sid}.meta.json"
    if not meta.is_file():
        return False
    m = json.loads(meta.read_text(encoding="utf-8"))
    return not (m.get("rc") == 0 and not m.get("timed_out") and b"check OK" in (run.E / f"{sid}.stdout.log").read_bytes())


def probe_diff(run: Run) -> None:
    """S8 이 check OK 가 아닐 때만 (§3-4 · §4-3 17): PR 의 다른 파일 사본 → E2/07_probe_diff/files/ · 표 · README (봉인 아님 · 비교용)."""
    try:
        cmp = compare_dirs(run.plan["PR"], run.NS)
        run.mkdir("E", "07_probe_diff")
        run.mkdir("E", "07_probe_diff/files")
        run.write("E", "07_probe_diff/README.txt", "봉인 아님 · 비교용 — S8 (Pf check 옛 봉인) 이 check OK 가 아니어서, 저장소 밖 비교용 emit (PR) 의 파일 가운데 옛 봉인과\n"
                                                   "바이트가 다르거나 한쪽에만 있는 것의 사본을 files/ 에 둔다 (일반 파일만 · 링크 · 폴더는 표에만). 표 = 07_probe_diff.json.\n")
        copied = []
        for r in cmp["rows"]:
            if not r["same"] and (r["probe"] or {}).get("type") == "file":
                run.write("E", f"07_probe_diff/files/{r['name']}", (run.plan["PR"] / r["name"]).read_bytes())
                copied.append(r["name"])
        run.dump("E", "07_probe_diff/07_probe_diff.json", {"compare": cmp, "copied": copied, "note": "봉인 아님 · 비교용"})
    except Exception as exc:                               # 첫 원인 (S8) 을 덮지 않는다
        run.followups.append({"step": "07_probe_diff", "reason": f"{type(exc).__name__}: {str(exc)[:300]}", "utc": utc(), "t_rel": run.rel()})


def records_vs_nov(run: Run) -> None:
    """S9a 뒤 (§3-3 · §4-3 18 · 21 · D5): K records 가 보존한 RECORD 원문 (E2/09_records · 09_test_tool_records) ↔ 11 월 보존 원문 (NE) 을 이름 집합 · 바이트로
    대조하고, K records 보고의 RECORD 밖 파일 수가 science · test_tools 모두 0 이 아니면 멈춘다 (실행 경로 관련이든 아니든 — 11 월의 '채택 보류' 를 멈춤으로)."""
    plan, t = run.plan, time.monotonic()
    rr = json.loads((run.E / "09a_records.json").read_text(encoding="utf-8"))
    run.adoption_hold = {"hold": bool(rr.get("adoption_hold")), "reasons": rr.get("adoption_hold_reasons", [])}   # 기록 (D5 판정은 아래 수)
    rep, bad = {"dirs": {}, "unlisted": {}}, []
    for sub in plan["record_dirs"]:
        new, old = run.E / sub, run.NE / sub
        a = sorted(os.listdir(new)) if new.is_dir() else []
        b = sorted(os.listdir(old)) if old.is_dir() else []
        differ = [n for n in sorted(set(a) | set(b)) if n not in a or n not in b or os.path.islink(new / n) or not (new / n).is_file()
                  or not (old / n).is_file() or (new / n).read_bytes() != (old / n).read_bytes()]
        rep["dirs"][sub] = {"new": len(a), "nov": len(b), "same": len(set(a) | set(b)) - len(differ), "differ": differ}
        if differ or not b:
            bad.append(f"{sub} 다름 {differ[:5]} ({len(differ)} · 11 월 {len(b)})")
    obs = rr.get("observations") if isinstance(rr.get("observations"), dict) else {}
    for label in ("science", "test_tools"):
        o = obs.get(label)
        k = o.get("files_not_in_any_record") if isinstance(o, dict) else None
        rep["unlisted"][label] = k
        if not (type(k) is int and k == 0):                         # agy CE-N1 ③ — False · 0.0 은 정수 0 이 아니다
            bad.append(f"RECORD 밖 파일 {label} {k!r} (D5 — 정수 0 이어야 한다)")
    rep["ok"] = not bad
    run.dump("E", "09a_records_vs_nov.json", rep)
    internal_step(run, "09a_records_vs_nov", t, not bad)
    if bad:
        run.stop("09a_records", "S9a: " + " · ".join(bad))
    run.check_budget("09a_records_vs_nov")


def options_problems(run: Run, p: Path) -> list:
    """§4-4 의 비교용 COBYQA_OPTIONS.json 대조 — 바이트 sha · initial_tr_radius planned · 구현 파일 목록 (각각 따로 적는다)."""
    o = run.plan["options"]
    if os.path.islink(p) or not p.is_file():
        return [f"{o['file']} 없음"]
    b = p.read_bytes()
    P = [] if sha_bytes(b) == o["sha256"] else [f"{o['file']} sha {sha_bytes(b)[:12]}… ≠ 고정 {o['sha256'][:12]}…"]
    try:
        j = json.loads(b.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        return P + [f"{o['file']} 를 읽지 못함 ({type(exc).__name__})"]
    opts = j.get("options") if isinstance(j, dict) else None
    ent = opts.get(o["option"]) if isinstance(opts, dict) else None
    planned = ent.get("planned") if isinstance(ent, dict) else None
    if planned != o["planned"]:
        P.append(f"{o['option']} planned {planned!r} ≠ {o['planned']!r}")
    impl = j.get("implementation_files_sha256") if isinstance(j, dict) else None
    names = sorted(impl) if isinstance(impl, dict) else None
    if names != sorted(o["impl_files"]):
        P.append(f"구현 파일 {names} ≠ {sorted(o['impl_files'])}")
    return P


def options_guard_profile(run: Run, sid: str) -> None:
    """§4-4 옵션 변경 0 장치 — S7 · S8 시작 전: 옵션 상수를 가진 프로필 스크립트 (Pf) 의 sha = 고정값. 다르면 그 단계를 시작하지 않고 멈춘다."""
    o = run.plan["options"]
    p = run.plan["repo"] / o["profile_rel"]
    got = sha_file(p) if p.is_file() else None
    if got != o["profile_sha256"]:
        run.stop(sid, f"옵션 변경 0 장치 (§4-4) — 시작 전 {o['profile_rel']} sha {str(got)[:12]}… ≠ 고정 {o['profile_sha256'][:12]}… (시작하지 않음)")


def probe_vs_seal(run: Run) -> None:
    """S9c (§3-3 · §4-3 18 · 20 · §4-4): 비교용 emit (PR) ↔ 옛 봉인 NS — 파일마다 이름 · 크기 · sha · 바이트 표 + 옵션 변경 0 장치. 표 = E2/09c_probe_vs_seal.json."""
    plan, t = run.plan, time.monotonic()
    cmp = compare_dirs(plan["PR"], run.NS)
    opt = options_problems(run, plan["PR"] / plan["options"]["file"])
    differ = [r["name"] for r in cmp["rows"] if not r["same"]]
    bad = []
    if opt:
        bad.append("옵션 변경 0 장치 (§4-4) 어긋남: " + " · ".join(opt))
    if differ or not cmp["n_seal"]:
        bad.append(f"비교용 ↔ 옛 봉인 다름 {differ[:5]} ({cmp['n_same']} / {cmp['n_seal']} 같음)")
    run.dump("E", "09c_probe_vs_seal.json", {"compare": cmp, "options_guard": {"problems": opt, "expect": plan["options"]}, "ok": not bad,
                                             "note": "PR 은 저장소 밖 비교용 emit (봉인 아님) · NS 는 읽기만"})
    internal_step(run, "09c_probe_vs_seal", t, not bad)
    if bad:
        run.stop("09c_probe_vs_seal", "S9c: " + " · ".join(bad))
    run.check_budget("09c_probe_vs_seal")


def gate_report(run: Run) -> None:
    """S9d (§3-3 · §4-3 19): 게이트 rc 0 (child 가 본다) 에 더해 보고 = ok · 대상 8 (이름 집합) 모두 같음. rc 와 보고가 어긋나면 멈춘다."""
    plan = run.plan
    try:
        rep = json.loads((run.E / "09d_env_gate.json").read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        rep = {"read_error": type(exc).__name__}
    chk = rep.get("checks") if isinstance(rep, dict) else None
    names = sorted(chk) if isinstance(chk, dict) else None
    differ = sorted(k for k, c in chk.items() if not (isinstance(c, dict) and c.get("ok") is True)) if isinstance(chk, dict) else None
    if not isinstance(rep, dict) or rep.get("ok") is not True or names != sorted(plan["gate_checks"]) or differ:
        run.stop("09d_env_gate", f"S9d: 게이트 보고가 대상 {len(plan['gate_checks'])} 모두 같음이 아님 (ok {rep.get('ok') if isinstance(rep, dict) else None} · "
                                 f"대상 {names} · 다름 {differ})")


def hashless_problem(area_fd: int, rel: str) -> str | None:
    """CE-B4 — RECORD 의 해시 없는 줄 하나: 영역 안 ('..' · 절대 경로 · 빈 조각 · '.' 없음) · 중간 폴더도 O_NOFOLLOW · 끝은 lstat 으로 링크 아닌 일반 파일.
    문제 (사유 조각) 또는 None. 바이트는 보지 않는다 (pyc identity 는 11 월 판정 기준 밖)."""
    parts = rel.split("/")
    if rel.startswith("/") or any(x in ("", ".", "..") for x in parts):
        return "이 영역 밖 ('..' · 절대 경로 · 빈 조각) — 따라가지 않는다"
    fd, opened = area_fd, []
    try:
        for comp in parts[:-1]:
            try:
                fd = os.open(comp, DIR_FLAGS, dir_fd=fd)
            except FileNotFoundError:
                return f"이 없음 (중간 경로 {comp} 없음)"
            except OSError as exc:
                return f"의 중간 경로가 링크 · 폴더 아님 ({comp} · {exc.strerror})"
            opened.append(fd)
        try:
            st = os.stat(parts[-1], dir_fd=fd, follow_symlinks=False)
        except FileNotFoundError:
            return "이 없음"
        except OSError as exc:
            return f"을 확인하지 못함 ({exc.strerror})"
        if stat.S_ISLNK(st.st_mode):
            return "이 링크 (링크 아닌 일반 파일이어야 한다 · 같은 바이트여도)"
        if stat.S_ISDIR(st.st_mode):
            return "이 폴더 (일반 파일 아님)"
        if not stat.S_ISREG(st.st_mode):
            return f"이 일반 파일 아님 (mode {oct(st.st_mode)})"
        return None
    finally:
        for x in opened:
            os.close(x)


def hashless_rows(run: Run) -> None:
    """S9e (CE-B4): K · G 뒤 — 설치 영역 둘 (`install_areas` · 소유한 R 의 fd 에서 O_NOFOLLOW 로 연다) 의 `*.dist-info/RECORD` (O_NOFOLLOW 로 읽음) 마다
    해시가 빈 줄 전부 (pyc · RECORD 자기 줄 · 그 밖 — 건너뛰는 줄 없음) 가 영역 안의 링크 아닌 일반 파일인지 본다. 해시 있는 줄의 대조 · 충돌 규칙은
    K · G 그대로. 영역 · RECORD 를 못 열거나 RECORD 가 0 개여도 멈춘다. 첫 원인으로 멈춘다 · 표 = E2/09e_hashless_rows.json."""
    plan, t = run.plan, time.monotonic()
    run.require_owned("09e_hashless_rows")
    rep = {"areas": {}, "problems": [], "note": "해시 없는 줄 = RECORD 의 둘째 칸이 빈 줄 · 경로는 영역 기준 · 바이트 identity 는 보지 않는다"}
    for label, rel in plan["install_areas"].items():
        a = {"rel": rel, "records": 0, "rows_hashless": 0, "problems": []}
        rep["areas"][label] = a
        try:
            pfd, name, opened = run._walk("R", rel)
            try:
                area_fd = os.open(name, DIR_FLAGS, dir_fd=pfd)
            finally:
                for x in opened:
                    os.close(x)
        except OSError as exc:
            a["problems"].append(f"{label}: 설치 영역 {rel} 을 링크 없이 열지 못함 ({exc.strerror})")
            continue
        try:
            for dist in sorted(n for n in os.listdir(area_fd) if n.endswith(".dist-info")):
                try:
                    dfd = os.open(dist, DIR_FLAGS, dir_fd=area_fd)
                except OSError as exc:
                    a["problems"].append(f"{label}: {dist} 를 링크 아닌 폴더로 열지 못함 ({exc.strerror})")
                    continue
                try:
                    fd = os.open("RECORD", READ_FLAGS, dir_fd=dfd)
                except OSError as exc:
                    a["problems"].append(f"{label}: {dist}/RECORD 를 열지 못함 (링크 · 없음 — {exc.strerror})")
                    continue
                finally:
                    os.close(dfd)
                try:
                    if not stat.S_ISREG(os.fstat(fd).st_mode):
                        a["problems"].append(f"{label}: {dist}/RECORD 가 일반 파일이 아님")
                        continue
                    rows = list(csv.reader(io.StringIO(read_fd(fd).decode("utf-8"))))
                except (ValueError, csv.Error) as exc:
                    a["problems"].append(f"{label}: {dist}/RECORD 를 읽지 못함 ({type(exc).__name__})")
                    continue
                finally:
                    os.close(fd)
                a["records"] += 1
                for row in rows:
                    if len(row) != 3:
                        a["problems"].append(f"{label}: {dist}/RECORD 의 줄이 세 칸이 아님 ({row[:3]})")
                        continue
                    if row[1]:
                        continue                                   # 해시 있는 줄 — K · G 의 대조 그대로
                    a["rows_hashless"] += 1
                    why = hashless_problem(area_fd, row[0])
                    if why:
                        a["problems"].append(f"{label}: {dist}/RECORD 의 해시 없는 줄 '{row[0]}' {why}")
        finally:
            os.close(area_fd)
        if not a["records"] and not a["problems"]:
            a["problems"].append(f"{label}: {rel} 에 RECORD 가 0 개")
    rep["problems"] = [p for a in rep["areas"].values() for p in a["problems"]]
    rep["ok"] = not rep["problems"]
    run.dump("E", "09e_hashless_rows.json", rep)
    internal_step(run, "09e_hashless_rows", t, rep["ok"])
    if rep["problems"]:
        more = f" (외 {len(rep['problems']) - 1} 건 · 표 09e_hashless_rows.json)" if len(rep["problems"]) > 1 else ""
        run.stop("09e_hashless_rows", "S9e (CE-B4): " + rep["problems"][0] + more)
    run.check_budget("09e_hashless_rows")


def secret_scan(run: Run) -> list:
    vals = {k: v for k, v in run.environ.items() if SECRET_NAME.search(k) and len(v) >= 8 and not k.endswith("_FILE")
            and not k.startswith("GIT_CONFIG_KEY_") and k != "GIT_CONFIG_COUNT"}
    vals.update({k: v for k, v in run.environ.items() if (k == "PIP_CERT" or k in PROXY_NAMES) and len(v) >= 8})   # v3 · agy V2-N3
    hits = []
    for root in (run.E,):                       # 재구축: 커밋하는 폴더는 E2 하나 (봉인 폴더 없음)
        if root.exists():
            for p in sorted(root.rglob("*")):
                if p.is_file():
                    b = p.read_bytes()
                    hits += [{"file": str(p.relative_to(run.plan["repo"])), "env_name": k} for k, v in vals.items() if v.encode() in b]
    return hits


def read_refs(run: Run, branch: str, timeout=None) -> dict:
    """v4 · CF-B1 · IF3 · 2 차 MS-2 (주 세션 검토) — 한 번의 읽기 `rev-parse <TARGET_ARGS> <가지> HEAD --symbolic-full-name HEAD` (바이트 · timeout 을
    안 주면 Run.left()) — 작업트리 넷 (git_target 과 같은 옵션) 과 가지 · HEAD · HEAD 의 가지를 같은 호출로. 예외를 올리지 않는다 (끊김 · 부르지 못함 ·
    해석 실패 = 못 읽음). 돌려줌 {rc, worktree, branch_value, head_value, head_symbolic, read}: read = "ok" 는 rc 0 · 정확히 일곱 줄 · 앞의 넷 (경로) 이
    utf-8 · 다섯째 · 여섯째가 ASCII 40 자 소문자 hex · 일곱째가 refs/… 또는 HEAD (떨어진 HEAD) 일 때만 — 아니면 못 읽은 꼴을 적고 값은 모두 None
    (worktree 포함). 비교는 하지 않는다 (부른 쪽 commit_e2 가 묶은 값과 견준다)."""
    r = {"rc": None, "worktree": None, "branch_value": None, "head_value": None, "head_symbolic": None, "read": None}
    try:
        g = run.git("rev-parse", *TARGET_ARGS, branch, "HEAD", "--symbolic-full-name", "HEAD", text=False, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        r["read"] = f"timeout ({exc.timeout:g} s)"
        return r
    except Exception as exc:                                           # OSError 등 — 못 읽음 (미상 쪽 · 빠져나가는 예외가 아니다)
        r["read"] = f"{type(exc).__name__}: {exc}"[:200]
        return r
    r["rc"] = g.returncode
    parts = g.stdout.split(b"\n") if isinstance(g.stdout, bytes) else []
    try:
        ok = (g.returncode == 0 and len(parts) == 8 and parts[7] == b"" and SHA40.fullmatch(parts[4]) is not None
              and SHA40.fullmatch(parts[5]) is not None and re.fullmatch(r"refs/[^\x00-\x20\x7f]+|HEAD", parts[6].decode("utf-8")) is not None)
        wt = dict(zip(TARGET_KEYS, (x.decode("utf-8") for x in parts[:4]))) if ok else None
    except UnicodeDecodeError:
        ok, wt = False, None
    if not ok:
        err = g.stderr.decode("utf-8", "replace") if isinstance(g.stderr, bytes) else str(g.stderr)
        r["read"] = f"rc {g.returncode} · 해석 실패 (stdout {bytes(g.stdout or b'')[:600]!r} · stderr {err.strip()[:120]!r})"
        return r
    r.update(worktree=wt, branch_value=parts[4].decode("ascii"), head_value=parts[5].decode("ascii"), head_symbolic=parts[6].decode("utf-8"), read="ok")
    return r


def wt_diff(got, want) -> list:
    """v4 · 2 차 MS-2 — 읽은 작업트리와 묶은 작업트리에서 값이 다른 칸 이름 (TARGET_KEYS 차례). 둘 중 하나가 dict 가 아니면 모든 칸."""
    if not isinstance(got, dict) or not isinstance(want, dict):
        return list(TARGET_KEYS)
    return [k for k in TARGET_KEYS if got.get(k) != want.get(k)]


def commit_e2(run: Run, after: dict, head_before: str, problems: list, stopped: bool, end: dict) -> None:
    """CE-B5 — E2 만 커밋한다. 격리 index (`R/tmp/s10_index` · `read-tree <묶은 HEAD>`) 에 `add -f -- E2` → ls-files blob = 디스크 (`hash-object
    --no-filters`) · 스테이지 집합 (`diff --cached --name-only --no-renames <묶은 HEAD>`) = E2 파일 → `write-tree` → `commit-tree -p <묶은 HEAD>` →
    게시 전 대조 (변경 집합 = E2 · blob = 스테이지) → 게시 직전 확인 → `update-ref <묶은 가지> <새> <묶은 HEAD>` (CAS) → 게시 뒤 읽기 → (게시됨 ·
    HEAD = 새 커밋 · HEAD 의 가지 = 묶은 가지일 때만) 실제 index 는 E2 경로만 `reset -q <새> -- E2` (남의 스테이지는 그대로) → 관측. 게시 전의 git 은
    부를 때마다 바로 앞에서 남은 시간 (5 s) 과 소유 정체를 다시 본다 — 게시 (update-ref) 는 10 s 가 남았을 때만. 훅은 `Run.git` 이 끈다 (v5 · CG-B1 —
    plumbing 도 reference-transaction · post-index-change 는 돌린다). 서명: `commit.gpgsign` 이 true 면 `commit-tree -S` (`git commit` 과 같은 설정 · 같은
    서명 도구 — 이 셋 (설정 읽기 · commit-tree · update-ref) 만 사용자 설정을 읽는다 · user=True).
    (v4 · CF-B1) S10 시작 HEAD (`head_before`) = 묶은 HEAD (S0 · precheck 와 같은 값) 일 때만 만든다 · 가지는 다시 읽지 않는다 (묶은 가지). 게시 직전
    읽기 한 번 (`read_refs` · 정체 · 시간 대조 안): 가지 = HEAD = 묶은 HEAD · HEAD 의 가지 = 묶은 가지가 아니면 게시 0 (index 그대로).
    (v4 · CF-IF2) update-ref 앞: 하네스 남은 몫 ≥ update_ref_timeout_s + 3 × post_publish_timeout_s + du_reserve_s + write_reserve_s — 아니면 게시 0.
    update-ref 의 timeout = update_ref_timeout_s (Run.left() 아님).
    (v4 · CF-IF3) update-ref 바로 앞에서 Run.published = 미상 · new_commit null. update-ref 뒤 (결과가 무엇이든) 읽기 한 번 (`read_refs` ·
    post_publish_timeout_s): 가지 = 새 커밋 → 게시됨 · = 묶은 HEAD 이고 update-ref 가 실패 → 게시 0 · 그 밖 · 못 읽음 · 성공인데 옛 값 → 미상 (reset 0 ·
    손 확인). 게시됨이어도 HEAD ≠ 새 커밋 · HEAD 의 가지 ≠ 묶은 가지면 reset 0 · 손 확인 (자동 복구 없음). 게시 뒤 git (읽기 · reset · 관측) 은 바이트 ·
    timeout = post_publish_timeout_s · 시간으로 건너뛰지 않음 · 소유 정체로 막지 않음 (R · E2 에 쓰지 않는다 — 실제 index · ref 만) · 어느 길에서도
    셋 이하. 관측 (`diff --cached -z` · 기본 index): E2 아래 스테이지 = 정상 아님 (첫 원인) · 남의 스테이지는 기록만 · 관측 실패 = 정상 아님.
    (S10-P4) 실제 index 맞춤이 실패 · 끊기면 첫 원인과 stderr 에 '게시됐다' 와 손 맞춤 `git reset -q HEAD -- <E2>` (HEAD = 그 커밋 · 가지를 확인한 뒤).
    (v4 · 2 차 MS-1 · 주 세션 검토) 관측은 `diff --cached --name-only --no-renames -z` — 이름 바꿈 찾기가 E2 삭제를 남의 같은 바이트 스테이지 뒤에 숨기지
    않게. (MS-2) 두 읽기 (`read_refs`) 는 작업트리 넷도 읽는다: 묶은 작업트리 (S0 의 identity) 가 없으면 만들지 않는다 · 게시 직전에 작업트리 ≠ 묶은
    것이면 게시 0 · 게시 뒤 git 폴더 · 공통 폴더 ≠ 묶은 것이면 미상 (reset 0) · toplevel · index 경로만 다르면 게시됨이지만 reset 0 · 손 확인.
    (v5 · CG-IF1) 맞춤 명령의 결과 (Run.index_reset) 와 관측한 E2 차이 수 (Run.index_e2_left) 는 따로다 — 관측이 0 을 본 때만 맞춤이 끝난 것이다."""
    plan, c = run.plan, after["commit"]
    E_rel = plan["E_rel"]
    E_b = E_rel.encode("utf-8")
    t_post = plan["post_publish_timeout_s"]
    t_ur = plan["update_ref_timeout_s"]

    def guard(name: str, need: float | None) -> None:
        left = min(run.group_left(), run.total_left())               # CE-B5 — 그 단계 바로 앞에서 다시 잰다
        if need is not None and left < need:
            c["skipped_reason"] = (f"S10 또는 전체 배정이 {need:g} s 미만 남음 ({left:.2f} s · git {name} 앞) — 시작하지 않음 "
                                   "(git 을 도중에 죽이면 잠금이 남을 수 있다 · 기록은 작업트리에 남는다)")
            raise RuntimeError(c["skipped_reason"])
        run.require_owned(f"S10 git {name} 앞")                       # CE-B1

    def step(name: str, *args, ok=(0,), need: float | None = 5.0, post: bool = False, **kw):
        """게시 전: need = 시작에 필요한 남은 몫 (s) · 소유 정체 대조 · timeout = Run.left(). post=True (게시 뒤 · S10-P2 · P3): 남은 시간 · 소유 정체를
        보지 않고 timeout = post_publish_timeout_s. stderr 가 바이트면 (v4 · CF-IF3) errors=replace 로 읽는다."""
        if not post:
            guard(name, need)
        else:
            kw["timeout"] = t_post
        try:
            g = run.git(*args, **kw)
        except subprocess.TimeoutExpired:
            c["steps"].append([name, None])
            c["timed_out"] = True
            raise GitTimeout(f"git {name} timeout ({kw['timeout']:g} s 고정) — 끊음" if post else f"git {name} timeout — 끊음")
        c["steps"].append([name, g.returncode])
        if g.returncode not in ok:
            err = g.stderr.decode("utf-8", "replace") if isinstance(g.stderr, bytes) else g.stderr
            c["rc"], c["stderr_tail"] = g.returncode, err[-400:]
            raise CmdFailed(f"git {name}", g.returncode, err)
        return g

    def deadline_guard() -> None:
        """v4 · CF-IF2 — update-ref 바로 앞: 하네스 종료 시각까지 게시 뒤 몫 (update-ref + 게시 뒤 git 셋 + du + 쓰기) 이 남았을 때만 게시한다."""
        need = t_ur + 3 * t_post + plan["du_reserve_s"] + plan["write_reserve_s"]
        left = None if run.deadline is None else run.deadline - time.monotonic()
        c["deadline_check"] = {"harness_left_s": None if left is None else round(left, 3), "need_s": need}
        if left is None or left < need:
            c["skipped_reason"] = (f"하네스 종료 시각까지 {'모름' if left is None else f'{left:.2f} s'} — 게시 뒤 몫 {need:g} s (update-ref {t_ur:g} + 3 × "
                                   f"{t_post:g} + du {plan['du_reserve_s']:g} + 쓰기 {plan['write_reserve_s']:g}) 미만 · 게시하지 않음 (게시 0 · index 그대로 · "
                                   "CF-IF2)")
            raise RuntimeError(c["skipped_reason"])

    bound = run.bound or {}
    branch, bhead, bwt = bound.get("branch"), bound.get("head"), bound.get("worktree")
    c.update({"branch": branch, "expected_head": bhead, "head_at_s10_start": head_before})
    if not branch or not bhead or not isinstance(bwt, dict) or not bwt:
        raise RuntimeError("묶은 작업트리 · 가지 · HEAD 가 없다 (S0 가 묶지 않음) — 커밋 · 게시하지 않는다 (게시 0 · CF-B1 · MS-2)")
    if head_before != bhead:
        raise RuntimeError(f"S10 시작 HEAD {head_before} 가 묶은 HEAD {bhead} 와 다르다 — 커밋 · 게시하지 않는다 (게시 0 · index 그대로 · CF-B1)")
    pre_staged = [x for x in step("diff --cached", "diff", "--cached", "--name-only", "-z").stdout.split("\0") if x]
    if pre_staged:                                                     # v3 · 실행 중 범위 밖 스테이지 — 사용자 스테이지는 건드리지 않는다
        after["staged_before_add"] = pre_staged
        raise RuntimeError(f"git add 전 index 에 범위 밖 스테이지가 있다 — 커밋하지 않는다: {pre_staged[:5]}")
    index = plan["R"] / "tmp" / "s10_index"
    if os.path.lexists(index):
        raise RuntimeError(f"격리 index 가 이미 있다 — 커밋하지 않는다: {index}")
    # 격리 index — 실제 index 의 남의 스테이지가 커밋에 들지 않는다 (v4 · CF-B2: Run.git 이 env 를 밝혀 주고 이 단계만 GIT_INDEX_FILE 을 더한다)
    step("read-tree", "read-tree", bhead, index=index)
    step("add", "add", "-f", "--", E_rel, index=index)
    staged = {}
    for ent in step("ls-files", "ls-files", "-s", "-z", "--", E_rel, index=index).stdout.split("\0"):
        if ent:
            meta, path = ent.split("\t", 1)
            staged[path] = meta.split()[1]
    files = sorted(staged)
    hashed = step("hash-object", "hash-object", "--no-filters", "--stdin-paths", input="\n".join(files) + "\n").stdout.split()
    run.require_owned("S10 디스크 목록")
    on_disk = sorted(str(p.relative_to(plan["repo"])) for p in (plan["repo"] / E_rel).rglob("*") if p.is_file())
    if [staged[f] for f in files] != hashed or files != on_disk:
        raise RuntimeError("스테이지 blob ↔ 디스크 바이트 대조 실패")
    staged_all = sorted(x for x in step("diff --cached (격리)", "diff", "--cached", "--name-only", "--no-renames", "-z", bhead,
                                         index=index).stdout.split("\0") if x)
    if staged_all != on_disk:                                          # v3 · 스테이지 집합 = 기록 파일 (E2)
        raise RuntimeError(f"스테이지 집합이 기록 파일과 다르다 ({len(staged_all)} ≠ {len(on_disk)})")
    after["files"]["staged"] = len(files)
    tree = step("write-tree", "write-tree", index=index).stdout.strip()
    gs = step("config commit.gpgsign", "config", "--bool", "commit.gpgsign", ok=(0, 1), user=True)     # rc 1 = 설정 없음 (서명 안 함)
    sign = ["-S"] if gs.returncode == 0 and gs.stdout.strip() == "true" else []
    c["signed"] = bool(sign)
    ok_so_far = not stopped and not run.stopped and not problems and not run.followups   # v3 · agy B6
    hold = " · ⚠ 채택 보류 표지 (RECORD 밖 실행 경로 관련 파일)" if (run.adoption_hold or {}).get("hold") else ""
    if ok_so_far:
        title = (f"REIL C4-ENV 재구축 실행 기록 (S0–S9 · 옛 봉인 {plan['NS_rel'].split('/')[-1]} 그대로 확인 · 새 봉인 없음 · 자동 채택 없음 · 검토 대기)"
                 f"{hold}")
    else:
        why = run.stopped or {"step": "S10", "reason": f"보호 경로 변경 {problems[:3]}"}
        title = f"REIL C4-ENV 재구축 정지 기록 ({why['step']} · {why['reason']}) — 정지 상태의 기록 · 채택 아님{hold}"
    steps_s = " · ".join(f"{s['step']} {s['elapsed_s']}s" for s in run.steps)
    body = (f"{title}\n\n- 단계: {steps_s}\n"
            f"- t0 {run.t0_utc} · 커밋 전 기록 +{end['written_rel']} s · S10 결과 · 한도 판정은 커밋 밖 11_after_commit.json\n"
            f"- 파일 {len(files)} · 스테이지 blob = 디스크 바이트 (전수) · 비밀값 검사 0 건\n\n{TRAILER}")
    c.update({"attempted": True, "new_commit": False})                # 시도한 뒤에는 참 · 거짓 (게시 = update-ref 성공일 때만 참)
    new = step("commit-tree", "commit-tree", tree, "-p", bhead, *sign, "-F", "-", input=body, user=True).stdout.strip()
    if not re.fullmatch(r"[0-9a-f]{40}", new):
        raise RuntimeError(f"commit-tree 가 커밋 sha 를 내지 않았다 ({new[:60]!r})")
    c["new_sha"] = new
    changed = sorted(x for x in step("diff-tree", "diff-tree", "--no-commit-id", "--name-only", "--no-renames", "-r", "-z", bhead, new)
                     .stdout.split("\0") if x)
    c["changed_files_match"] = changed == files                        # v3 · 커밋의 변경 집합 (게시 전에 본다)
    if changed != files:
        raise RuntimeError(f"새 커밋의 변경 집합이 기록 파일과 다르다 ({len(changed)} ≠ {len(files)}) — 게시하지 않는다")
    in_tree = {}
    for ent in step("ls-tree", "ls-tree", "-r", "-z", new, "--", E_rel).stdout.split("\0"):
        if ent:
            meta, path = ent.split("\t", 1)
            in_tree[path] = meta.split()[2]
    if in_tree != staged:
        raise RuntimeError("새 커밋의 blob 이 스테이지 (= 디스크) 와 다르다 — 게시하지 않는다")
    # 자체 검토 (v3 판 · 2026-12-16): 게시는 10 s 가 남았을 때만 한다 (게시 뒤 단계가 보통 배정 안에서 끝나게). 게시한 뒤의 단계는 남은 시간으로
    # 건너뛰지 않는다 — 건너뛰면 가지에는 E2 가 있는데 실제 index 에는 없어 'E2 삭제' 가 스테이지된 채 남는다 (다음 `git commit` 이 E2 를 지운다).
    # S10-P2 · P3 (본 세션 검토): 게시 뒤 git 의 timeout 은 정해진 값 (Run.left() 의 최소 1 s 가 아님) · 소유 정체로 막지 않는다 (쓰기가 아니다).
    # 배정을 넘기면 within 거짓 → ok 아님 → rc 1 (11_after_commit.json). v4 (CF-B1 · IF2 · IF3): 게시 직전 확인 → 하네스 몫 대조 → 미상 → update-ref →
    # 게시 뒤 git 은 길마다 셋 이하 (읽기 · reset · 관측) → 게시 앞 하네스 남은 몫 ≥ update-ref + 3 × 게시 뒤 timeout + du + 쓰기 (T27c).
    guard("게시 직전 확인", 5.0)
    pre = c["pre_publish_check"] = read_refs(run, branch)               # v4 · CF-B1 — update-ref 바로 앞의 읽기 한 번 (이 뒤 · update-ref 앞에 git 0)
    c["steps"].append(["rev-parse (게시 직전)", pre["rc"]])
    if pre["read"] != "ok":
        differs = [f"읽지 못함 ({pre['read']})"]
    else:                                                              # 2 차 MS-2 — 작업트리 (넷) 도 묶은 것과 같아야 한다
        differs = ([f"작업트리 ({' · '.join(wt_diff(pre['worktree'], bwt))})"] if pre["worktree"] != bwt else [])
        differs += [n for n, got, want in (("가지", pre["branch_value"], bhead), ("HEAD", pre["head_value"], bhead),
                                           ("HEAD 의 가지", pre["head_symbolic"], branch)) if got != want]
    if differs:
        raise RuntimeError(f"게시 직전 확인: {' · '.join(differs)} — 묶은 것과 다르다 · 게시하지 않는다 (게시 0 · index 그대로 · CF-B1 · MS-2) · 읽은 값: 가지 "
                           f"{branch} = {pre['branch_value']} · HEAD = {pre['head_value']} · HEAD 의 가지 = {pre['head_symbolic']} · 작업트리 = "
                           f"{pre['worktree']} · 묶은 값: HEAD {bhead} · 작업트리 {bwt}")
    guard("update-ref", 10.0)
    deadline_guard()
    run.published = {"state": "미상", "sha": new, "branch": branch}       # v4 · CF-IF3 — update-ref 를 부르기 바로 앞 (정해질 때만 바꾼다)
    c.update({"publish_state": "미상", "new_commit": None})
    ur_rc, ur_detail = None, None
    try:
        g = run.git("update-ref", "-m", "REIL C4-ENV 재구축 S10 (E2 만 · 기대 HEAD 대조)", branch, new, bhead, text=False, timeout=t_ur,
                    user=True)                                         # v5 — 사용자 설정의 이름 (reflog) · R/tmp
        ur_rc = g.returncode
        if ur_rc != 0:
            ur_detail = g.stderr.decode("utf-8", "replace").strip()[-400:] if isinstance(g.stderr, bytes) else str(g.stderr)[-400:]
    except subprocess.TimeoutExpired:
        ur_detail = f"timeout ({t_ur:g} s 고정) — 끊음"
        c["timed_out"] = True
    except Exception as exc:                                           # 부르지 못함 등 — 게시 여부는 아래 읽기로 정한다 (빠져나가지 않는다)
        ur_detail = f"{type(exc).__name__}: {exc}"[:200]
    c["steps"].append(["update-ref", ur_rc])
    ur_ok = ur_rc == 0
    ur_txt = "rc 0" if ur_ok else (f"rc {ur_rc}" if ur_rc is not None else str(ur_detail))
    if not ur_ok:
        c["rc"], c["stderr_tail"] = ur_rc, ur_detail
    post = read_refs(run, branch, t_post)                               # 게시 뒤 git 1 / 3 — 결과가 무엇이든 한 번
    c["steps"].append(["rev-parse (게시 뒤)", post["rc"]])
    bv, hv, hs, wt = post["branch_value"], post["head_value"], post["head_symbolic"], post["worktree"]
    store_moved = post["read"] == "ok" and (wt["git_dir"], wt["common_dir"]) != (bwt.get("git_dir"), bwt.get("common_dir"))  # 2 차 MS-2 — 다른 git 저장소
    state = "미상" if store_moved else ("게시됨" if bv == new else ("게시 0" if bv == bhead and not ur_ok else "미상"))
    c["publish_state"] = state
    c["publish_check"] = {"update_ref": ur_txt, "branch_value": bv, "head_value": hv, "head_symbolic": hs, "worktree": wt, "read": post["read"],
                          "published": {"게시됨": True, "게시 0": False}.get(state)}
    if state == "게시 0":
        c["new_commit"] = False
        run.published = {"state": "게시 0", "sha": new, "branch": branch}
        raise RuntimeError(f"git commit 게시 실패 (update-ref {ur_txt} · 가지 {branch} = 기대 HEAD {bhead[:12]} · 잠김 또는 기대 HEAD 대조 거부) — 새 커밋 "
                           f"{new} 은 가지에 없다 (게시 0 · reset 0): {ur_detail}")
    if state == "미상":
        run.published = {"state": "미상", "sha": new, "branch": branch, "branch_value": None if store_moved else bv}
        if store_moved:                                                # 2 차 MS-2 — 그 저장소의 가지 값은 이 저장소의 게시 근거가 아니다
            raise RuntimeError(f"게시 여부를 알 수 없다 (미상 · {PUSH_HOLD}) — 게시 뒤 읽기가 다른 git 저장소를 가리킨다 (git 폴더 · 공통 폴더 ≠ 묶은 것 · MS-2) · update-ref "
                               f"{ur_txt} · 새 커밋 {new} · 기대 HEAD {bhead} — 실제 index 를 맞추지 않는다 (reset 0) · 손으로 확인: 묶은 git 폴더 "
                               f"{bwt.get('git_dir')} 의 가지 {branch} · HEAD · 기본 index 의 {E_rel} (읽은 git 폴더 {wt['git_dir']} · 공통 폴더 "
                               f"{wt['common_dir']} · 그 저장소의 가지 값 {bv})")
        raise RuntimeError(f"게시 여부를 알 수 없다 (미상 · {PUSH_HOLD}) — update-ref {ur_txt} 뒤 가지 {branch} = {bv or '읽지 못함 · ' + str(post['read'])} (새 커밋 "
                           f"{new} · 기대 HEAD {bhead}) — 실제 index 를 맞추지 않는다 (reset 0) · 손으로 확인: 가지 {branch} 의 값 · HEAD · 기본 index 의 "
                           f"{E_rel}")
    c["new_commit"] = True
    run.published = {"state": "게시됨", "sha": new, "branch": branch}
    wt_moved = wt_diff(wt, bwt)                                         # 2 차 MS-2 — git 폴더 · 공통 폴더는 같고 toplevel · index 경로만 다를 수 있다
    if hv != new or hs != branch or wt_moved:                           # v4 · CF-B1 — 게시됐지만 HEAD 가 움직였거나 가지 · 작업트리가 바뀜: reset 0 · 자동 복구 없음
        moved = [t for t, on in (("HEAD 가 새 커밋이 아니다", hv != new), ("HEAD 의 가지가 묶은 가지가 아니다", hs != branch),
                                 (f"작업트리 ({' · '.join(wt_moved)}) 가 묶은 것과 다르다", bool(wt_moved))) if on]
        raise RuntimeError(f"게시됐지만 {' · '.join(moved)} — {PUSH_HOLD} · 커밋 {new} 은 가지 {branch} 에 게시됐고 실제 index 는 맞추지 않는다 (reset 0 · 자동 복구 없음) · "
                           f"손으로 확인: HEAD · 가지 · 작업트리 · 기본 index 의 {E_rel} (읽은 값: HEAD {hv} · HEAD 의 가지 {hs} · 작업트리 {wt} · 묶은 "
                           f"작업트리 {bwt})")
    try:                                                               # 게시 뒤 git 2 / 3 — 실제 index 의 E2 경로만 새 커밋에 맞춘다 (남의 스테이지는 그대로)
        step("reset", "reset", "-q", new, "--", E_rel, post=True, text=False)
    except Exception as exc:                                           # S10-P4 — 실패 · 끊김 · 그 밖 예외 모두: 게시됐다 · 손 맞춤 안내 (첫 원인 · stderr 둘 다 · 안내를 앞에)
        run.index_reset = c["real_index_reset"] = False
        msg = (f"게시 뒤 실제 index 맞춤 실패 ({PUSH_HOLD}) — 커밋 {new} 은 가지 {branch} 에 게시됐다 · 손으로 (HEAD = 그 커밋 · 가지를 확인한 뒤): git reset -q HEAD -- "
               f"{E_rel} (실제 index 에 E2 가 'D ' 로 스테이지된 채 남았을 수 있다) · 원인: {exc}")
        print(msg, file=sys.stderr, flush=True)
        raise RuntimeError(msg) from exc
    run.index_reset = c["real_index_reset"] = True                     # v5 · CG-IF1 — 명령이 rc 0 이라는 뜻뿐 (끝났는지는 아래 관측이 정한다)
    c["head_after"] = hv
    why = None
    try:                                                               # 게시 뒤 git 3 / 3 — 관측 (기본 index · 바이트 · 2 차 MS-1: 이름 바꿈 찾기 끔)
        obs = run.git("diff", "--cached", "--name-only", "--no-renames", "-z", text=False, timeout=t_post)
        c["steps"].append(["diff --cached (관측)", obs.returncode])
        if obs.returncode != 0:
            why = f"rc {obs.returncode}"
    except subprocess.TimeoutExpired:
        c["steps"].append(["diff --cached (관측)", None])
        why = f"timeout ({t_post:g} s 고정)"
    except Exception as exc:
        c["steps"].append(["diff --cached (관측)", None])
        why = f"{type(exc).__name__}: {exc}"[:200]
    if why is not None:
        c["real_index_staged_after"] = None
        raise RuntimeError(f"게시 뒤 기본 index 를 관측하지 못함 ({why}) — 정상으로 보지 않는다 ({PUSH_HOLD}) · 커밋 {new} 은 가지 {branch} 에 게시됐고 맞춤 "
                           f"명령은 rc 0 이지만 결과를 보지 못했다 · 손으로 확인: git diff --cached -- {E_rel}")
    paths = [x for x in obs.stdout.split(b"\0") if x]
    c["real_index_staged_after"] = sorted(x.decode("utf-8", "replace") for x in paths)    # 남의 스테이지 (기록만 · 실패 아님)
    e2_left = sorted(x.decode("utf-8", "replace") for x in paths if x == E_b or x.startswith(E_b + b"/"))
    run.index_e2_left = c["real_index_e2_left"] = len(e2_left)         # v5 · CG-IF1 — 0 일 때만 맞춤이 끝난 것이다
    if e2_left:
        c["real_index_e2_after"] = e2_left
        raise RuntimeError(f"게시 뒤 기본 index 에 E2 차이 ({len(e2_left)} · {e2_left[:3]}) — {PUSH_HOLD} · 커밋 {new} 은 가지 {branch} 에 게시됐다 · 손으로 확인: "
                           f"git diff --cached -- {E_rel}" + ("" if ur_ok else f" · update-ref 도 성공을 알리지 않았다 ({ur_txt})"))
    if not ur_ok:                                                      # 게시됨 · 맞춤 끝 · 관측 끝 · 그래도 update-ref 가 성공을 알리지 않았다 → 첫 원인 (검토)
        raise RuntimeError(f"update-ref 가 성공을 알리지 않았다 ({ur_txt}) — 가지 {branch} = 새 커밋 {new} 이라 게시된 것으로 보고 실제 index 를 맞췄다 "
                           f"(게시됨 · 맞춤 끝 · 관측 끝 · 검토 · {PUSH_HOLD})")
    c.update({"rc": 0, "timed_out": False})


def s10(run: Run, stopped: bool) -> int:
    """커밋 전 기록 → 비밀값 검사 → E2 만 커밋 (`commit_e2` · CE-B5) → (커밋 밖) 11_after_commit.json. 커밋 전 기록은 S10 결과를 담지 않는다.
    소유한 R · E2 의 정체를 잃으면 IdentityLost 가 그대로 올라간다 (더 쓰지 않는다 · rc 3 · CE-B1). 게시 뒤 단계 (읽기 · 실제 index 맞춤 · 관측) 는
    쓰기가 아니라 정체로 막지 않고, 그 뒤의 쓰기 (STOP.json · 11_after_commit.json) 에서 막는다 (S10-P3). 마지막 du 는 하네스 종료 시각 − 쓰기 몫을
    넘지 않는다 (v4 · CF-IF2 · 못 재면 within null · 오류 기록 · ok 아님)."""
    plan = run.plan
    run.require_owned("S10 시작")                                       # CE-B1
    run.group = ("S10", plan["s10_allot"], time.monotonic())
    s10_start = run.rel()
    after = {"kind": "C4ENV_REBUILD_AFTER_COMMIT", "stopped": run.stopped, "followups": run.followups,
             "commit": {"attempted": False, "method": "격리 index · commit-tree · update-ref 기대 HEAD 대조 (CE-B5)", "steps": [], "rc": None,
                        "timed_out": None, "stderr_tail": None, "branch": None, "expected_head": None, "new_sha": None, "head_after": None,
                        "new_commit": None, "changed_files_match": None,
                        "post_publish_timeout_s": plan["post_publish_timeout_s"], "publish_check": None,      # S10-P2 · P2b
                        "head_at_s10_start": None, "publish_state": None, "update_ref_timeout_s": plan["update_ref_timeout_s"],
                        "pre_publish_check": None, "deadline_check": None,                                    # v4 · CF-B1 · IF2 · IF3
                        "real_index_reset": None, "real_index_e2_left": None},     # v5 · CG-IF1 — 맞춤 명령 (null = 부르지 않음) · 관측한 E2 차이 수 (null = 못 봄)
             "s10": {"start_rel": s10_start, "end_rel": None, "elapsed_s": None, "allot_s": plan["s10_allot"], "within": None},
             "total": {"end_rel": None, "limit_s": plan["total_s"], "within": None},
             "disk": {"after_commit": None, "limit": plan["disk_limit"], "within": None},
             "files": {"10_end_json_sha256": None, "staged": None}, "protected_changed": None,    # V3-N2 — 못 얻으면 null 로 남는다
             "adoption_hold": run.adoption_hold, "ok": False}
    head_before = None
    try:
        head_before = run.git_ok("rev-parse", "HEAD", what="rev-parse HEAD").strip()   # CE-IF1 — 기대 HEAD (못 읽으면 첫 원인)
        protected_end = {}
        for p in plan["protected_trees"]:
            g = run.git("rev-parse", f"HEAD:{p}")
            protected_end[p] = g.stdout.strip() if g.returncode == 0 else None      # CE-IF1 — 못 읽으면 None (고정값과 달라 문제로)
        problems = [p for p, w in plan["protected_trees"].items() if protected_end[p] != w]
        problems += [p for p, w in plan["protected_files"].items() if not (plan["repo"] / p).is_file() or sha_file(plan["repo"] / p) != w]
        require_plain_repo(run)                                      # v5 · CG-B1 — 실행 중 생긴 필터 설정 · 서브모듈 · 숨김 표시 (status 앞 · 첫 원인)
        st = run.git("status", "--porcelain=v1", "--untracked-files=all", "--", *plan["guarded"], *plan["protected_trees"])
        dirty_end = st.stdout.splitlines()
        if st.returncode != 0:                                       # V3-N2 (같은 꼴) — 작업트리를 못 읽으면 '변경 0' 으로 보지 않는다
            problems.append(f"git status rc {st.returncode} — 보호 경로 작업트리를 확인하지 못함")
        problems += [f"작업트리: {ln}" for ln in dirty_end]          # v3 · agy B2 — 10월 실행기 272–275 의 끝 대조 복원
        after["protected_changed"] = problems                        # V3-N2 — 일찍 대입 (커밋 전에 멈춰도 남는다)
        porcelain_end = run.git_ok("status", "--porcelain=v1", "--untracked-files=all", what="status (전체 작업트리)")   # CE-IF1 — 실패는 첫 원인
        try:
            run.disk_sample("S10-pre-commit")
        except Stopped:
            pass                                   # 첫 원인은 이미 기록됐다 · 커밋 전 기록은 그대로 쓴다
        run.write("E", "10_porcelain_end.txt", porcelain_end)        # V3-N1 — x 모드 (단계가 먼저 써 둔 파일을 덮지 않는다)
        end = {"phase": "PRE_COMMIT", "s10": {"status": "PENDING", "start_rel": s10_start,
                                              "note": "이 파일은 커밋 전에 쓴다 — 커밋 결과 · S10 끝 · 한도 판정은 커밋 밖 11_after_commit.json"},
               "t0_utc": run.t0_utc, "written_rel": run.rel(), "stopped": run.stopped, "followups": run.followups, "steps": run.steps,
               "disk": run.disk, "protected_trees_end": protected_end, "protected_worktree_dirty_end": dirty_end, "protected_changed": problems, "adoption_hold": run.adoption_hold,
               "head_before_commit": head_before}
        run.dump("E", "10_end.json", end)
        after["files"]["10_end_json_sha256"] = run.read_sha("E", "10_end.json")
        hits = secret_scan(run)
        if hits:
            after["secret_scan_hits"] = hits
            raise RuntimeError("비밀값 검사 실패 — 커밋하지 않는다")
        commit_e2(run, after, head_before, problems, stopped, end)
    except Stopped:
        pass
    except Exception as exc:                     # 첫 원인을 덮지 않고 따로 남긴다 (IdentityLost 는 BaseException — 여기서 삼키지 않는다)
        rec = {"step": "S10", "reason": f"{type(exc).__name__}: {str(exc)[:300]}", "utc": utc(), "t_rel": run.rel()}
        if run.stopped is None:
            run.stopped = rec
            run.write_stop(rec)
        else:
            run.followups.append(rec)
    after["stopped"], after["followups"] = run.stopped, run.followups        # v3 · agy B6 — 예외가 없어도 늘 갱신
    try:                                                                      # v3 · Codex V2-C1 — 마지막 du 를 먼저, 그 뒤 끝 시각 · 판정
        d = run.du()
        after["disk"].update({"after_commit": d["du_sb_total"], "within": d["du_sb_total"] <= plan["disk_limit"]})
    except Exception as exc:                                                  # CE-IF1 — 못 얻으면 within 은 null (한도 안으로 보지 않는다)
        after["disk"]["error"] = f"{type(exc).__name__}: {exc}"
    end_rel = run.rel()
    after["s10"].update({"end_rel": end_rel, "elapsed_s": round(end_rel - s10_start, 3)})
    after["s10"]["within"] = after["s10"]["elapsed_s"] <= plan["s10_allot"]
    after["total"].update({"end_rel": end_rel, "within": end_rel <= plan["total_s"]})
    after["snapshot_note"] = "end_rel · within 은 마지막 du 뒤의 값 — 이 파일 쓰기와 그 뒤 반환은 담지 않는다"
    after["ok"] = bool(not run.stopped and not run.followups and after["commit"]["rc"] == 0 and after["commit"]["new_commit"]
                       and after["s10"]["within"] and after["total"]["within"] and after["disk"]["within"] and not after.get("protected_changed")
                       and after["commit"].get("changed_files_match") is True)
    run.dump("R", "11_after_commit.json", after)                              # CE-B1 — 소유한 R 의 fd 기준 · 정체 대조 뒤 (커밋 밖)
    run.log(f"S10 done ok={after['ok']} commit_rc={after['commit']['rc']} +{end_rel}s")
    return 0 if after["ok"] else 1


def publish_text(run: Run) -> str:
    """S10-P3 · v4 판 (CF-IF3) · 2 차 MS-3 — 게시 상태 한 토막 (rc 3 줄과 MS-3 줄이 같이 쓴다 · 앞머리 · 예외는 부른 쪽이 붙인다): 상태는 넷 —
    update-ref 를 부르지 않음 (None · '게시 전') · 게시 0 · 미상 · 게시됨 (sha · 가지 · 실제 index 맞춤 여부). update-ref 를 부른 뒤에는 '게시 전' 이라
    적지 않는다 (부르기 바로 앞에서 미상이 된다). v5 (CG-IF1): '맞춤 끝남' 은 관측에서 E2 차이 0 을 본 때만 — 명령만 성공했으면 (관측 못 함 · 차이 남음)
    끝난 것으로 적지 않고 손 확인 명령을 적는다."""
    pub, E_rel = run.published, run.plan["E_rel"]
    if pub is None:
        return "가지에 게시한 커밋 0 (게시 전 — update-ref 를 부르지 않았다)"
    if pub["state"] == "게시 0":
        return f"가지에 게시한 커밋 0 (update-ref 실패 · 가지 {pub['branch']} = 기대 HEAD · 새 커밋 {pub['sha']} 은 가지에 없다 · reset 0)"
    if pub["state"] != "게시됨":
        return (f"게시 여부를 알 수 없다 (미상 · 새 커밋 {pub['sha']} · 가지 {pub['branch']} = {pub.get('branch_value')}) · 실제 index 는 "
                f"맞추지 않았다 (reset 0) · 손으로 확인: 가지 · HEAD · 기본 index 의 {E_rel}")
    if run.index_reset is None:
        aligned = "하지 않음 (HEAD 가 움직였거나 가지가 바뀜 · 또는 맞춤 앞에서 멈춤 — 손으로 확인)"
    elif not run.index_reset:
        aligned = f"실패 — 손으로 (HEAD = 그 커밋 · 가지를 확인한 뒤): git reset -q HEAD -- {E_rel}"
    elif run.index_e2_left == 0:
        aligned = "끝남 (관측: E2 차이 0)"
    else:
        seen = "결과를 관측하지 못함" if run.index_e2_left is None else f"관측에서 E2 차이 {run.index_e2_left} 건이 남음"
        aligned = f"명령만 rc 0 · {seen} — 끝난 것으로 보지 않는다 · 손으로 확인: git diff --cached -- {E_rel}"
    return f"커밋 {pub['sha']} 은 가지 {pub['branch']} 에 게시됐다 · 실제 index 의 E2 맞춤 {aligned}"


def rc3_message(run: Run, exc) -> str:
    """S10-P3 — rc 3 의 stderr 한 줄: 소유 정체를 잃어 더 쓰지 않았다 + push 보류 (v5 · CG-IF1) + 게시 상태 (`publish_text` · 네 꼴). 게시 뒤 단계는
    정체와 무관하게 한다."""
    head = f"소유한 폴더의 정체가 바뀌었다 — 더 쓰지 않고 멈춘다 (rc 3 · STOP.json · 11_after_commit.json 을 쓰지 않음 · {PUSH_HOLD})"
    return f"{head} · {publish_text(run)}: {exc}"


def s10_write_message(run: Run, exc) -> str:
    """v4 판 2 차 MS-3 (주 세션 검토) — S10 이 예외로 끝남 (첫 원인 STOP.json · 11_after_commit.json 쓰기 등 · IdentityLost 는 rc 3 쪽) 의 stderr 한 줄:
    기록이 없거나 불완전할 수 있다 + push 보류 (v5 · CG-IF1) + 게시 상태 (`publish_text` · rc 3 줄과 같은 네 꼴) + 예외. 다시 쓰지 않는다 (E2 · R 에 새
    파일 0 · 재시도 0)."""
    why = re.sub(r"[\r\n]+", " ", str(exc))
    return (f"S10 의 기록 쓰기가 예외로 끝났다 — 11_after_commit.json 이 없거나 불완전할 수 있다 (STOP.json 도 · 다시 쓰지 않는다 · rc 1 · {PUSH_HOLD}) · "
            f"{publish_text(run)}: {type(exc).__name__}: {why}")


def main(argv=None, plan=None) -> int:
    """rc: 0 = 정상 · 1 = 멈춤 (STOP.json + S10 기록 — 게시한 뒤의 멈춤도 여기: 커밋은 가지에 남고 첫 원인에 sha · 필요하면 손 맞춤 안내) · 2 = 시작
    거부 · E2 소유 전 실패 (생성 충돌 · 대조 중 예외 포함 · 쓰기 · 커밋 0 · stderr 한 줄에 원인 — PC-1: precheck 의 예외는 stdout JSON 하나 · rc 2) ·
    3 = 소유한 R · E2 의 정체를 잃음 (그 뒤 쓰기 0 · stderr 만 · CE-B1). 게시 전이면 가지에 커밋 0, 게시한 뒤면 (S10-P3) 커밋은 가지에 있고 게시 뒤
    단계 (실제 index 맞춤 등) 는 정체와 무관하게 했다 — stderr 가 게시 상태 · sha · 맞춤 여부를 적는다.
    v5 판 (CG-B1 · v4 CF-B2 를 넓힘): 모르는 git env (`foreign_git_env`) 가 하나라도 있으면 맨 앞 (git 호출 · 쓰기 전) 에서 두 모드 모두 stdout 에 JSON
    하나 (stage start · 이름만 · 값은 적지 않음) 를 내고 rc 2. precheck 의 JSON 을 쓰지 못하면 (디스크 가득 등) rc 0 이 아니다 — 예외 (rc 1 · 남은 출력까지
    내보내지 못하면 파이썬이 rc 를 120 으로 바꾼다).
    v4 판 2 차 MS-3 (주 세션 검토): S10 이 IdentityLost 밖의 예외로 끝나면 (첫 원인 STOP.json · 11_after_commit.json 쓰기 실패 등) traceback 뒤 stderr
    한 줄 ('S10 의 기록 쓰기가 예외로 끝났다' · 11_after_commit.json 이 없거나 불완전할 수 있음 · 게시 상태 — rc 3 줄과 같은 네 꼴 · 예외) 을 내고 rc 1
    (다시 쓰지 않는다 · 새 파일 0)."""
    argv = sys.argv[1:] if argv is None else argv
    if argv not in (["precheck"], ["run"]):
        print(__doc__, file=sys.stderr)
        return 2
    plan = plan or production_plan()
    bad = sorted(set(foreign_git_env(os.environ)) | set(foreign_git_env(plan.get("environ") or {})))
    if bad:                                          # v4 CF-B2 · v5 CG-B1 — git 호출 · 쓰기 전 (두 모드 같은 꼴 · 이름만 · 값은 적지 않음)
        try:
            me = sha_file(__file__)
        except OSError:
            me = None
        print(json.dumps({"mode": argv[0], "stage": "start",
                          "problems": [f"모르는 git env 가 있다 ({' · '.join(bad)}) — 시작하지 않는다 (git 호출 · 쓰기 0 · rc 2 · 값은 적지 않음 · CG-B1) · "
                                       "코드를 고치지 않고 1저자에게 묻는다 (이 이름이 없는 셸에서 다시 부를지 · AA2)"],
                          "git_env_refused": bad, "info": None, "runner_sha256": me, "identity": None, "t0_utc": utc()},
                         ensure_ascii=False, indent=1))
        return 2
    run = Run(plan, argv[0])
    if argv[0] == "precheck":
        run.group = ("precheck", plan["precheck_s"], run.t0)            # v3: 호출마다 남은 몫 (precheck 한도)
        try:
            info, P, _ = checks(run)
        except Exception as exc:                     # PC-1 — 대조 중 예외는 traceback (rc 1) 이 아니라 통제된 거부 (JSON 하나 · 이름 붙은 문제 · rc 2 · 쓰기 0)
            try:
                me = sha_file(__file__)
            except OSError:
                me = None
            print(json.dumps({"mode": "precheck", "problems": [f"사전 대조 중 예외 — {type(exc).__name__}: {str(exc)[:300]} (통제된 거부 · 쓰기 0)"],
                              "info": None, "runner_sha256": me, "identity": None, "t0_utc": run.t0_utc}, ensure_ascii=False, indent=1, default=str))
            return 2
        print(json.dumps({"mode": "precheck", "problems": P, "info": info, "runner_sha256": info["runner"]["sha256"],
                          "identity": info["identity"], "t0_utc": run.t0_utc}, ensure_ascii=False, indent=1, default=str),
              flush=True)                            # v5 — 쓰지 못한 JSON 이 rc 0 으로 끝나지 않게 (파이썬은 스크립트 끝의 출력 실패를 지울 수 있다)
        return 0 if not P else 2
    try:
        stopped, cause = False, None
        try:
            s0(run)
            groups(run)
        except Stopped:
            stopped = True
        except (SystemExit, IdentityLost):
            raise
        except BaseException as exc:                 # 예상 밖 예외도 첫 원인으로 남기고 멈춘다 (기록 폴더 전이면 stderr 의 traceback 이 유일한 원문)
            stopped = True
            traceback.print_exc()
            rec = {"step": "runner", "reason": f"예외 {type(exc).__name__}: {str(exc)[:300]}", "utc": utc(), "t_rel": run.rel()}
            cause = rec["reason"]
            if "E" in run.owned:
                if run.stopped is None:
                    run.stopped = rec
                    run.write_stop(rec)
                else:
                    run.followups.append(rec)
        if "E" not in run.owned:                     # CE-B1 — E2 를 이 호출이 만들지 못함: STOP.json · S10 · add · 커밋 0 (stderr 만 · PC-1: 원인을 그 줄에)
            why = cause or (run.stopped or {}).get("reason") or "원인 기록 없음"
            print(f"기록 폴더 E2 를 이 호출이 소유하지 못했다 — STOP.json · S10 · 커밋 없이 멈춘다 (rc 2 · R 소유 {'R' in run.owned}) · 원인: {why}",
                  file=sys.stderr)
            return 2
        try:
            return s10(run, stopped)
        except Exception as exc:                     # v4 판 2 차 MS-3 — S10 의 기록 쓰기 등이 예외: traceback 을 남기고 게시 상태 한 줄 · rc 1 (다시 쓰지 않음)
            traceback.print_exc()                    # IdentityLost 는 BaseException — 여기서 잡지 않고 아래 rc 3 으로
            print(s10_write_message(run, exc), file=sys.stderr, flush=True)
            return 1
    except IdentityLost as exc:                      # CE-B1 — 소유한 뒤 정체를 잃음: 더 쓰지 않는다 (S10-P3 — 게시 여부 · sha · 맞춤 여부를 함께)
        print(rc3_message(run, exc), file=sys.stderr)
        return 3
    finally:
        run.close()


if __name__ == "__main__":
    sys.exit(main())
