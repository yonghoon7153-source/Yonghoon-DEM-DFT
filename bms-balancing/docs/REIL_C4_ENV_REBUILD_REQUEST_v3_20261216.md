# REIL C4-ENV 재구축 요청서 v3 — v2 두 창 검토 반영 · 실행기 · 하네스 정정 · 확정 승인 문안 (요청 ID `REIL-C4ENV-REBUILD-v3`) · 2026-12-16

> 문서 · 코드 · 합성 시험만 · 재구축 실행 0. 이 문서는 어떤 실행의 승인도 아니다 — venv · 내려받기 · pip · 설치 · emit · check · 게이트 · precheck · 재구축 · 자료 복원 0. 실행은 이 문서의
> §E 확정 문안 (v1 §3-7 초안을 대체) 과 원장의 승인 블록 (별도 커밋) 으로만 받는다.
> **읽는 순서:** 이 v3 의 §A–§F → v2 (`docs/REIL_C4_ENV_REBUILD_REQUEST_v2_20261215.md` · 8,072 B · sha256 `5ac9a109141053bfcaa6fc480edce322328d6f030cfba6592a58e0119d894640` · §A–§D) →
> v1 (`docs/REIL_C4_ENV_REBUILD_REQUEST_v1_20261215.md` · 61,931 B · sha256 `eff01804d9f069e62e3e5e476f47e45bceb1e0439efb8b39ade548cd3a477de7` · §0–§9). 앞 판이 뒤 판보다 앞선다.
> v1 · v2 는 새 실행기의 보호 목록에 있어 바뀌지 않는다. 줄임 (`SP₀` · `R` · `E2` · `NS` · `NE` · `K` · `G` · `Pf` …) 은 v1 그대로.
> 근거: 원장 §187 (v2 발송) · §188 (두 창 회신 · 대조표) · §189 (1저자 결정 Y1–Y4) · §190 (구현 · 보존 커밋 셋 · 주 세션 검토 · 합성 시험 · 주 세션 기록 · 이 요청 커밋).

## §A v2 → v3 — 지적별 고침 (원장 §188 대조표 · §189 Y2)

`[C]` = Codex · `[A]` = agy `[agy · 대조 중]` (같은 ID 가 두 회신에서 다른 지적을 가리킴). 실행기 = `run` · 하네스 = `HAR`. 줄 번호는 v3 파일 기준 (실행기 `81b8c414…` · 하네스 `55e48f5c…` — §C).

| ID | 지적 | v3 고침 | 재현 시험 (v2 RED → v3 GREEN) | 변이 |
|---|---|---|---|---|
| CE-B1 [C] | S0 예외 → 이번 호출이 만들지 않은 `E2` 에 `STOP.json` → S10 커밋 | `R` · `E2` 는 이번 호출의 배타적 mkdir (부모 fd 기준) 로만 소유 · 만든 직후 (st_dev, st_ino) · 링크 아닌 폴더 · 연 fd 의 fstat 같음 → 소유 (`Run.own`). 그 뒤 쓰기 · `STOP.json` · 자식 시작 · S10 진입 · git 단계마다 정체 재확인 (`require_owned`) · 쓰기는 소유한 폴더 fd 기준 `O_EXCL`·`O_NOFOLLOW`. 소유 전 실패 · 생성 충돌 = `R` · `E2` · 저장소 쓰기 0 · stderr 만 · **rc 2** · 소유 뒤 정체 잃음 = 더 쓰지 않음 · **rc 3** (게시 전이면 S10 · 커밋 없이 · 게시 뒤면 아래 S10-P3) | R-B1a–d · R-B2j | X01–X04 |
| CE-B2 [C] = CE-IF2 ② [A] | `SP₀` 조상 링크 (`parent.is_dir()` 가 링크를 따라감) | 하네스 (precheck · run) 와 실행기 (precheck · S0) 가 `/` 부터 `SP₀` 부모까지 조상마다 lstat (링크 아닌 폴더) · realpath(부모) = 고정 문자열 · 부모가 저장소 밖 (실제 경로) 을 본다. 하네스 출력 폴더와 `R` 은 `/` 부터 `O_NOFOLLOW`·`O_DIRECTORY` 로 연 부모 fd 기준 `mkdir(dir_fd)` (확인 뒤 조상이 링크로 바뀌면 열기 실패 → 하네스 rc 2 · 실행기 rc 2 / 3) | R-B2a–j · T40–T45 | X05–X12 · N05 · N09 |
| CE-B3 [C] | precheck 폴더 통째 복사 (`copytree` · 링크 따라감) | precheck 폴더 = 정확히 세 이름 · 각각 lstat 일반 파일 · 링크 수 1 → `O_NOFOLLOW`·`O_NONBLOCK` 로 연 fd 의 fstat = lstat 일 때만 한 번 읽음. 바깥 반환의 kind · mode · rc (형까지) · argv · cwd · 시작 스크립트 sha · 하네스 sha · 두 로그 크기 · sha = 지금 값 · 읽은 바이트 · precheck stdout 의 identity (요청서 경로 · sha · 요청 커밋 · 승인 커밋 · 승인 블록 sha · 실행기 · 하네스 sha) = 지금 것 → 그 뒤에만 `E2` 생성 · 사본 = 대조한 그 바이트 (x 모드 · 다시 읽어 sha). 하네스가 바깥 반환에 그 칸들을 적는다 (로그는 닫은 뒤 fd 기준으로 다시 읽어 잼) | R-B3a–j · T72 · T73a–f · T1i | X13–X26 · M06 · M24 |
| CE-B4 [C] | 해시 없는 등록 pyc · 자기 RECORD 가 끊긴 링크여도 통과 (`G` 는 `lexists` · `K` 는 종류만) | 새 단계 **S9e** (`hashless_rows` · 기록 `E2/09e_hashless_rows.json`): 두 설치 영역 (`R/venv/lib/python3.11/site-packages` · `R/pytest_t`) 의 `*.dist-info/RECORD` 마다 (`O_NOFOLLOW` 로 읽음) 해시가 빈 줄 전부 (pyc · 자기 줄 · 건너뛰는 줄 없음) 가 영역 안 (`..` · 절대 경로 · 빈 조각 없음) 의 링크 아닌 일반 파일 (중간 폴더도 `O_NOFOLLOW`) 인지. 어긋나면 첫 원인. 해시 있는 줄 · 충돌 규칙은 `K` · `G` 그대로 (도구 넷 고치지 않음). 11 월 보존 RECORD (30 + 4) 의 해시 없는 줄 5,741 = RECORD 자기 줄 34 + 영역 안 pyc 5,707 · 영역 밖 0 (주 세션 확인) | R-B4a–i · T71 | X27–X35 |
| CE-B5 [C] | S10 — 5 s 검사가 `diff --cached` 앞 · 경로 제한 없는 commit | index 를 바꾸는 단계와 그 앞 조회마다 바로 앞에서 남은 몫을 다시 잼 (5 s · 모자라면 시작 안 함). 커밋 = 격리 index (`R/tmp/s10_index` · `read-tree <기대 HEAD>`) 에 `add -f -- E2` → blob = 디스크 · 스테이지 집합 = `E2` 파일 → `write-tree` → `commit-tree -p <기대 HEAD>` (`commit.gpgsign` true 면 `-S` — `commit-tree` 는 그 설정을 스스로 따르지 않음 · 주 세션도 임시 저장소로 확인) → 게시 전 대조 (변경 집합 = `E2` · blob = 스테이지) → `update-ref <가지> <새> <기대 HEAD>` (비교 교체) → 실제 index 는 `E2` 경로만 `reset -q <새> -- E2` → HEAD = 새 커밋. 남의 스테이지는 커밋에 들지 않고 그대로. plumbing 이라 commit 훅은 돌지 않음 (진짜 저장소 훅 = `*.sample` 뿐) | R-B5a–d · T9b · T9c · T26 · T26c · T74 · T12 · T25b | X36–X42 · M05 · M19 · M23 · M25 · N19 · N23 |
| CE-IF1 [C] (+ CE-N1 ① [A]) | 명령 rc · 부분 출력 (diff · status ×2 · dpkg-query · `dpkg -V` · du · 날 `git show` 둘) | 필수 git (rev-parse · 원장 show · 보호 경로 diff · 전체 status · log -S · 도입 커밋 show) = rc 0 이어야 (실패를 '바뀐 경로 0' 으로 보지 않음) · `diff --cached` · 보호 경로 status rc · dpkg-query · `dpkg -V` 는 rc 0 과 기대 출력 둘 다 (`dpkg -V` 는 11 월 기록 rc 0 + 한 줄) · du 는 rc 와 엄격한 꼴 · 실행기의 git 은 모두 `Run.git` (`--no-optional-locks` · 날 `git show` 0). 실패 = precheck · S0 의 문제 · 그 뒤는 첫 원인 | R-IF1a–g · R-N2b · R-N2d · T74 | X43–X49 · N21 · N22 · N24 · N28 |
| CE-IF2 [C] | 하네스 기산점 · 첫 표본 뒤에만 보인 자손 | 하네스 main 첫 줄에서 원점 고정 (준비 시간이 상한 안) · 실행기 대기 = Popen 바로 뒤 다시 잰 남은 몫 (없으면 시작 안 함 · rc 2) · 바깥 반환 `t_rel` 여섯 (준비 끝 · 실행기 시작 · 종료 시도 · 실행기 끝 · 정리 끝 · 반환 직전) · 정리의 모든 표본에서 본 자손을 모음 (`sweep.seen` → 하나라도 있으면 126) · 124 / 125 / 126 구분 유지. 실행기의 자식 대기도 Popen 뒤에 다시 잰다 | R-IF2a–c · T1i | X50–X53 |
| CE-N1 ② [A] | precheck mkdir `OSError` → traceback rc 1 | 하네스가 `SP₀` · 출력 폴더 · `run/` 을 만들다 `OSError` → 사유 한 줄 · rc 2 | R-N1b | X54 |
| CE-N1 ③ [A] | `k != 0` 에 `False` · `0.0` 통과 | `type(k) is int and k == 0` (bool 제외) | R-N1c · T63 · T64 | X55 · N16 |
| (자체 검토) S10-P1 | 고친 첫 판에서 게시 뒤 두 단계 (index 맞춤 · HEAD 확인) 도 '5 s 미만이면 건너뜀' → 가지엔 `E2` 가 있는데 실제 index 엔 없음 ('D ' 스테이지) | 게시 (`update-ref`) 는 게시 뒤 두 단계 몫까지 10 s 남았을 때만 · 게시 뒤 두 단계는 시간으로 건너뛰지 않음 | T75a · T75b (RED = 고치기 전 판 · v2 에는 이 단계 없음) | X59–X61 |
| (주 세션 검토) S10-P2 | 고친 판에서 게시 뒤 git (실제 index 맞춤 · HEAD 확인) 의 timeout 이 `Run.left()` — 배정을 넘긴 뒤에는 최소 1 s 라 끊기기 쉽고, 끊기면 실제 index 에 `E2` 가 'D ' 로 남을 수 있다 | 게시 뒤 git 의 timeout = 계획 `post_publish_timeout_s` = 15 s (고정 · `Run.left()` 아님) · 시간으로 건너뛰지 않음. **게시 뒤 git 은 어느 길이든 셋 이하** (주 세션 결정 D-a): 보통 (update-ref rc 0) = reset · `rev-parse HEAD` · 관측 `diff --cached` / update-ref 가 성공을 알리지 않은 길 = 가지 읽기 · reset · `rev-parse HEAD` (관측 생략 · `real_index_staged_after` = 표지) / 게시 0 · 알 수 없음 = 가지 읽기 하나 / reset 실패 = 거기서 멈춤 → 하네스 run 상한 − `total_s` = 1,860 − 1,800 = 60 ≥ 3 × 15 + 10 (시험 T27c 가 고정) · 하네스 바이트 그대로 | T27c · T76a · T76b (RED = 고치기 전 판 `aefc9cc2`) · T77a · T77b 의 관측 생략 (RED = `39c3ef9d`) | X62–X65 · X79 · X60 · X61 |
| (주 세션 검토) S10-P2b | update-ref 가 끊기거나 rc ≠ 0 이면 '게시 실패' 로만 봄 — 실제로는 가지가 옮겨졌을 수 있다 (끊김 · 잠금 뒤 실패 보고) | 게시 여부 = **가지 값** (`rev-parse --verify -q <가지>` · 15 s): = 새 커밋 → 게시됨 → 실제 index 맞춤 · HEAD 확인 뒤 첫 원인 (**rc 1** · 검토 · fail-closed — 결정 D-b) · = 기대 HEAD → 게시 0 (멈춤) · 그 밖 · 못 읽음 (rc ≠ 0 · 끊김 · `OSError` — 결정 D-c) → '게시 여부를 알 수 없다' (reset 0 · 멈춤 · `Run.published` = 알 수 없음). 기록 `commit.publish_check` {update_ref · branch_value · read · published} | T77a–T77e · T9b · R-B5c | X66–X69 · X80 · X81 · M19 |
| (주 세션 검토) S10-P3 | 게시 뒤 소유 정체를 잃으면 (rc 3) 실제 index 맞춤을 건너뛰고, stderr 가 게시한 뒤에도 '커밋 없이' 라고 틀리게 적음 | 게시 뒤 단계 (가지 읽기 · 실제 index 맞춤 · HEAD 확인 · 관측) 는 `R` · `E2` 에 쓰지 않으므로 정체로 막지 않음 · 쓰기 (`STOP.json` · `11_after_commit.json`) 만 소유 대조 뒤. rc 3 의 stderr 한 줄 = 게시 여부 · 게시한 sha · 가지 · 실제 index 맞춤 여부 (끝남 · 실패 + 손 맞춤 안내 · 하지 않음) · '알 수 없음' 이면 그 가지 값 | T78 · T77e | X70–X73 |
| (주 세션 검토) S10-P4 | 게시 뒤 실제 index 맞춤이 실패하면 사람이 무엇을 해야 하는지 남지 않음 | 실패 · 끊김 · 그 밖 예외 모두 → 첫 원인과 실행기 stderr 에 '커밋 … 은 가지 … 에 게시됐다 · 손으로: `git reset -q HEAD -- <E2>`' (시험이 안내대로 하면 깨끗함을 확인) | T79a · T79b | X74–X76 · X42 |
| (주 세션 검토) PC-1 | precheck 의 대조 중 예외 (예: 고정 소스 파일 없음) → traceback · rc 1 | stdout = JSON 하나 (mode precheck · 이름 붙은 문제) · **rc 2** · 쓰기 0. run 의 같은 예외는 `E2` 소유 전 rc 2 이고 그 stderr 줄에 원인 | T80a · T80b (RED = `aefc9cc2` 와 v2 둘 다) | X77 · X78 |
| CE-N1 [C] | 변이 검출 수치 ↔ 개별 단언 도달 (N35 · T1g) | 사례마다 PASS · FAIL (단언 실행) · UNREACHED (묶음 예외 · 미도달) 를 가른다. 검출은 등록 판정식으로만 세고 FAIL · UNREACHED 를 따로 적는다. v2 기록의 N35 · T1g 는 독립 검출로 세지 않는다 (T27 은 따로 검출) | — | — |
| CE-N2 [C] | 기록 방식 · 수집 주체 문구 | §B 문구 정정 | — | — |
| CE-IF1 [A] | 승인 문안이 초안 · 도구 셋 · P5 · D8 ↔ v2 A1 | §E 확정 문안 (도구 넷 · 경로 · D1 · precheck 쓰기 범위 · 블록 칸) · §B 의 P5 · D8 정정 | — | — |
| CE-IF2 ① [A] | 원장의 울타리 문자열 | §E-3 절차 — 승인 커밋 직전 원장 0 · 직후 1 · 도입 커밋 = 그 커밋 하나 (실행기 검사는 그대로 — 하나가 아니면 rc 2) | — | — |
| CE-N1 ④ [A] | `TRAILER` 의 세션 URL | **고치지 않음** — 지금 이 세션의 꼬리말 (재현 안 됨 · §188) | — | — |

S10-P1 · S10-P2 묶음은 v2 에 없던 꼴이다 (v2 의 S10 은 `git commit` 한 번). 고친 첫 판 · 둘째 판에서 자체 검토와 주 세션 검토가 찾았고, 각각 고치기 전 판 (보존 커밋의 바이트 · 원장 §190) 으로 RED 를 먼저 본 뒤 고쳤다.

## §B v2 · v1 문구 정정 (해당 칸을 이것으로 읽는다)

| 자리 | 지금 | v3 | 근거 |
|---|---|---|---|
| v2 A1 | 하네스 precheck 가 처음 쓰기 — 부모 있음 · `SP₀` 없음 확인 뒤 한 단계 mkdir | + `/` 부터 `SP₀` 부모까지 모든 조상이 링크 아닌 폴더 · 실제 경로 = 고정 문자열 · 저장소 밖 · `SP₀` 는 검증한 부모를 기준으로 링크를 따라가지 않고 만든다 · run 모드와 실행기 S0 에서 다시 확인 | CE-B2 |
| v1 P5 (:164) · D8 (:398) | "precheck 1 회 (읽기만 · 쓰기 0)" · "precheck 는 쓰기 · 네트워크 0" | **하네스 precheck 의 쓰기 = `SP₀` 한 단계 + 하네스 출력 (`SP₀/c4env18r_outer/precheck/` 의 세 파일) 뿐** · 저장소 쓰기 0 · 네트워크 0. 그 안에서 부르는 실행기 precheck 자체는 쓰기 0 | CE-IF1 [A] |
| v2 A9 | "모든 기록 파일을 x 모드로" | 실행기가 **직접** 만드는 기록 (단계 로그 · JSON · 사본 · `STOP.json` · `11_after_commit.json`) 은 모두 소유한 폴더 fd 기준 `O_CREAT \| O_EXCL \| O_NOFOLLOW` 로 만든다 (x 모드 · 덮어쓰기 0 · run `Run.open_new` :416 · `Run.write` :426). 위임 도구 · 자식 단계가 경로로 쓰는 파일 (`K` 의 records · seal 출력 · `Pf` 의 비교 출력 · `G` 보고) 은 각 도구의 방식이다 (그 바이트는 S9 · S10 대조가 본다). precheck 세 파일의 사본도 대조한 바이트를 같은 x 모드로 쓰고 다시 읽어 sha 를 견준다 (run `s0` :939–:943) | CE-N2 [C] |
| v1 §2 표 CPU (:69) · (가)-호스트 (:294) | "기록만" | **수집 주체 = 실행 뒤 주 세션의 관측 (meta)** — 실행기 S0 는 CPU · `SPn` 을 모으지 않는다. 거부 조건 없음 · 못 보면 "미관측" 으로 적는다 | CE-N2 [C] |
| v1 S2 판정 (:193) | "rc 0 · `Downloading` 줄 모두 이름 꼴" | 실행기의 자동 판정 = **rc 0 만**. `Downloading` 줄의 수 · 꼴은 S2 로그로 남고 실행 뒤 주 세션 보고가 분류한다 (이상이면 결과 검토에 올림 · 실행을 멈추는 조건 아님). wheel 신원의 fail-closed 판정은 S4 (설치 전 · 28 · 4 정확 집합 · 이름 · 크기 · sha = 10 월 기록) | CE-N2 [C] |
| v2 A7 · Q12 (W1) | "엄밀히 0 이 아니었을 수 있다" | "index stat 캐시만큼은 엄밀히 0 이 아니었을 **가능성** 이 있다 `[추론 · 내용 변화 0]`" — 확정 사실로 읽지 않는다 | Codex Q12 |
| v2 §B 변이 증명 칸 | "변이 65 / 65 잡힘" | **등록 판정식 기준** 검출 65 / 65. N35 의 T1g 는 독립 검출로 세지 않는다 (묶음 예외 · T27 은 따로 검출) | CE-N1 [C] |
| 실행기 rc (v1 §3 · v2) | 0 · 1 (멈춤 · `STOP.json` + S10) · 2 (시작 거부) | 0 · 1 (멈춤 · `STOP.json` + S10) · **2** (시작 거부 · `E2` 를 이 호출이 소유하지 못함 · 생성 충돌 — stderr 만 · 쓰기 · 커밋 0) · **3** (소유 뒤 `R` · `E2` 정체 잃음 — 그 뒤 쓰기 0 · stderr 한 줄만: 게시 전이면 '가지에 게시한 커밋 0' · 게시 뒤면 게시한 sha · 가지 · 실제 index 맞춤 여부 · 알 수 없으면 그 가지 값). 게시한 뒤의 멈춤 (예: update-ref 가 성공을 알리지 않았지만 가지 = 새 커밋 · 맞춤 실패) 은 **rc 1** — 커밋은 가지에 남고 첫 원인에 sha (필요하면 손 맞춤 안내). precheck 의 대조 중 예외 = stdout JSON 하나 · **rc 2** | CE-B1 · S10-P2b · P3 · P4 · PC-1 |
| 실행기 precheck stdout · 하네스 바깥 반환 (v1 §3-4) | 문제 · 실행기 sha · rc | + `identity` (요청서 경로 · sha · 요청 커밋 · 승인 커밋 · 승인 블록 sha · 실행기 · 하네스 sha) · 바깥 반환에 `argv` · `cwd` · `runner_sha256_at_launch` · `harness_sha256` · 두 로그 크기 · sha · `t_rel` 여섯 · `sweep.seen` | CE-B3 · CE-IF2 |
| v1 §3-3 S9 · v2 A11 기록 이름 | S9a–S9d | + **S9e** (해시 없는 RECORD 줄 · `E2/09e_hashless_rows.json` · 계획 `install_areas`) — S9 배정 안 | CE-B4 |
| v1 §3-3 S10 (:204) | "`git add -f E2` → 스테이지 blob = 디스크 → commit" | §A 의 CE-B5 구조 (격리 index · `commit-tree` · `update-ref` 비교 교체 · 실제 index 는 `E2` 경로만) + 게시 판정 = 가지 값 · 게시 뒤 git 의 timeout 15 s 고정 · 어느 길이든 셋 이하 · 게시 뒤 단계는 시간 · 소유 정체로 건너뛰지 않음 (쓰기만 막음) · 새 계획 키 `post_publish_timeout_s` · `11_after_commit.json` 새 칸 `commit.post_publish_timeout_s` · `commit.publish_check` | CE-B5 · S10-P1 · S10-P2 묶음 |
| v2 A5 보호 · 감시 | v1 요청서 · v2 세대 근거 폴더 | + 감시에 `evidence/reil_c4_env_rebuild_selftest_20261216/` (옛 `_20261215/` 유지) · 보호 파일에 재구축 요청서 v1 (`eff01804…`) · v2 (`5ac9a109…`) | §189 |

## §C 코드 · 합성 시험 결속

| 항목 | 값 |
|---|---|
| 실행기 | `bms-balancing/scripts/reil_c4_env_rebuild_run.py` · sha256 `81b8c4147fd9f49d3fa0aa63614db4226c3f4709497e318f4b10f648009aa1d3` · 116,307 B · 1,583 줄 (v2 `8f8262b7…` · 69,412 B · 954 줄) · v2 대비 diff +827 −198 (머리 두 줄 포함 · `rebuild_run_vs_v2.diff` 99,880 B · `e76e035e…`) |
| 하네스 | `bms-balancing/scripts/reil_c4_env_rebuild_harness.py` · sha256 `55e48f5ca147ee3e3f083c6567bbc1bf71a72fa881a8c0c4f1c15c6c9c1f0c2e` · 23,819 B · 410 줄 (v2 `19c3e752…` · 13,951 B · 243 줄) · v2 대비 diff +201 −34 (`rebuild_harness_vs_v2.diff` 19,396 B · `47be128a…`) |
| 고치지 않은 도구 넷 | 대조기 v3 `b7458055…` · 프로필 스크립트 `408afc4b…` · 환경 게이트 `ad0e38d5…` · `env_profile.py` `83b0d836…` (기록마다 meta 에 전체 sha) |
| 근거 폴더 | `bms-balancing/evidence/reil_c4_env_rebuild_selftest_20261216/` (실행기의 감시 경로 · 요청 커밋 뒤 바뀌면 실행기가 멈춤) — README 머리말 · §1–§15 (발견 → 고친 자리 → 시험 → 변이 대응표 §8 · 변이로 끄지 않은 자리 §9 · 남는 위험 §10 · v2 와 다른 점 §11 · 주 세션 기록 §15) · 파일 75 (하위 작업 38 + 주 세션 36 + README · README §14 에 파일마다 sha256 · 크기) — 앞 차례 코드의 기록 · 개발 실행 · 거울 · 작업 메모는 넣지 않음 (README §14) |
| 재현 시험 (CE 목록 49) | v2 바이트 (`git show f66aa5dd` 의 샌드박스 사본) → **0 / 49** (rc 1 · 49 모두 이름 붙은 FAIL · UNREACHED 0) · v3 → **49 / 49** (rc 0) — 하위 작업 기록과 주 세션 기록 (`main_red_repro_v2` · `main_green_repro_new`) 이 같다 |
| 자체 · 주 세션 검토의 RED (고치기 전 판 거울 = 보존 커밋 바이트) | S10-P1: T75a · b **0 / 2** (거울 `831ed5ce…`) · S10-P2 묶음: T27c · T76a · b · T77a–c · T78 · T79a · b · T80a · b **0 / 11** (`aefc9cc2` = `3c6c583d…`) · PC-1 은 v2 에도: **0 / 2** · 3 차 (D-a · D-c): T77a · b · d · e **0 / 4** (`39c3ef9d` = `f637b8d1…`) — 모두 FAIL (UNREACHED 0) · 주 세션 기록 (`main_red_*`) 도 같다 |
| 합성 시험 | **150 / 150** PASS (FAIL 0 · UNREACHED 0 · 예외 0 · rc 0 · stderr 0 B) — 하위 작업 184.1 s · 주 세션 188.0 s (`main_selftest_runner`). 앞 세대 74 사례 모두 + 이 세대 재현 49 + 1 차 새 사례 14 + 2 차 11 + 3 차 2 |
| 변이 증명 (등록 판정식 · Codex CE-N1) | 변이 **146** (1 차 126 + 2 차 17 + 3 차 3 · 은퇴 0) · 주 세션 기록 세 조각 (`mutation_proof_r3_1–3` · `--jobs 3` · 조각마다 대조군 먼저): **146 / 146 잡힘** (놓침 0) · 기대 사례 (변이 × 사례) **249 = 실행된 FAIL 249 + UNREACHED 0** (그 밖 0) · 대조군 RM0 **3 / 3** (조각마다 150 / 150) · 덤 변이 18 (기대 밖 사례 309 · 모두 실행된 FAIL) · 표지 0 · 시험 틀 예외 0 · 셋 모두 rc 0 · stderr 0 B (조각마다 51–56 min) — 합계 `main_mutation_aggregate.txt` (요약 JSON 셋을 읽기만 · 입력마다 sha256). 변이 증명의 기록 실행은 주 세션만 (하위 작업은 개발 점검만 · 기록 밖 · README §12) |
| 기록의 저장소 불변 | 주 세션 기록마다 meta 에 시작 · 끝의 HEAD · `.git/index` sha256 · status 줄 수 (같음) · 옛 경로 `SP₀` 없음 (시험 틀이 호출마다 확인 · 끝에 다시 확인) |
| 덮지 않는 것 · 시험하지 못한 것 (README §9 · §10 · 요약) | ① 가지 읽기는 `TimeoutExpired` · `OSError` 만 '못 읽음' 으로 바꾼다 — 그 밖 예외 (예: 출력 디코딩) 는 첫 원인으로 올라가고 `Run.published` 가 비어 rc 3 이면 '게시 전' 으로 적힐 수 있다 (`rev-parse --verify` 는 ASCII sha 만 내므로 실현 경로를 찾지 못함 · 시험 없음). ② '게시 뒤 git 셋 이하' 는 보통 길 (T76a) · 길 B (T77a · b) · OSError 알 수 없음 (T77d) 에서 시험이 센다 — 다른 알 수 없음 (T77c) · 게시 0 (T9b) · reset 실패 (T79a · b) 는 git 한 번 뒤 곧바로 멈추는 구조라 셋 안이지만 세지 않는다. ③ update-ref 가 끊기면 `refs/heads/<가지>.lock` · reset 이 끊기면 `.git/index.lock` 이 남을 수 있다 (사람이 확인 뒤 지움 · 게시 판정은 가지 값이라 맞다). ④ 같은 사용자가 소유한 `E2` 안의 파일을 실행 중 바꾸는 경쟁은 막지 않는다 (blob = 디스크 · 게시 전 대조가 일부를 잡음). ⑤ `update-ref` 는 reference-transaction 훅을 부른다 (진짜 저장소 훅 = `*.sample` 뿐 · `core.hooksPath` 없음 · 읽기만 확인). ⑥ 그 밖 변이로 끄지 않은 방어 (O_NONBLOCK · 사본 다시 읽기 경쟁 · 격리 index 스테이지 집합 대조 등) 는 README §9 |

## §D 결정 기록

- **§189 (1저자 "권고대로" = §188 Y1–Y4):** Y1 Codex REVISION_REQUIRED 를 따른다 · Y2 처분 "고침" 전부 (CE-N1 ④ [A] 만 고치지 않음) · Y3 새 파일 v3 (v2 바이트 보존 · `request_rel` → v3) ·
  Y4 새 세대 코드 + 재현 시험 (RED 먼저) + 합성 시험 · 변이 증명 → 이 v3 → 두 창 재검토.
- **§184 D1–D9 그대로** (v2 §C). D9 의 근거 폴더에 `evidence/reil_c4_env_rebuild_selftest_20261216/` 을 더한다 (실행 출력 `E2` · `…_after/` 이름은 그대로).
- **구현 중 주 세션 결정 (§189 Y4 범위 안 · 원장 §190):** D-a 길 B (update-ref 가 성공을 알리지 않았지만 가지 = 새 커밋) 는 관측 `diff --cached` 를 생략해 게시 뒤 git 을 어느 길이든 셋 이하로 묶는다
  (하네스 상한 · `post_publish_timeout_s` 15 s 는 그대로) · D-b 길 B 는 실제 index 를 맞춘 뒤에도 **rc 1** (검토 · fail-closed — rc 0 으로 받아들이지 않음) · D-c 가지 읽기의 `OSError` 는 '못 읽음'
  (알 수 없음 길 · `Run.published` 를 남김). 하위 작업이 덧붙인 T77e · X81 (D-c 의 rc 3 문구를 직접 고정) 을 받아들였다.

## §E 확정 실행 승인 문안 (v1 §3-7 초안을 대체 · 자리표시 없음)

### E-1 문안

> 이 요청서 v3 (`bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v3_20261216.md` — 요청 커밋과 sha256 은 승인 블록의 칸 그대로) 의 고정 표와 범위로 C4-ENV 재구축 1 건만 승인합니다.
> 경로는 D1 = (A) — 옛 경로 문자열 `SP₀` (`/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad`) 재현이며 fallback 은 없습니다.
>
> 확인된 interpreter (`/usr/bin/python3.11` · sha256 `ca969be9…`) 에 옛 C6 봉인 lock 의 30 배포판을 같은 판으로, 10 월 기록과 이름 · 크기 · SHA256 이 같은 wheel 로만 준비하고,
> 시험 도구 넷을 `--target` 으로 둡니다. ensurepip pip wheel 의 출처 미확인은 남는 위험으로 압니다 (원장 §138).
>
> 옛 C6 봉인 `reil_c6_rebuild_20261124` (MANIFEST `44e7900e…`) 은 읽기만 하고 고치지 않으며, 새 봉인을 만들지 않습니다. COBYQA 옵션은 바꾸지 않습니다 (`initial_tr_radius` 1.0 그대로 —
> 이 실행은 옛 1.0 옵션의 재현이고 §182 의 정정 기록은 효력 그대로).
>
> 실행은 요청 커밋에 고정된 실행기 (`scripts/reil_c4_env_rebuild_run.py` · `81b8c414…`) · 하네스 (`scripts/reil_c4_env_rebuild_harness.py` · `55e48f5c…`) 와, 고치지 않은 도구 넷 —
> 대조기 v3 (`b7458055…`) · 프로필 스크립트 (`408afc4b…`) · 환경 게이트 (`ad0e38d5…`) · `env_profile.py` (`83b0d836…`) — 로만 하며, 원장에 승인 블록 하나를 넣은 뒤 하네스 precheck 1 회 →
> run 1 회만 부릅니다. precheck 의 쓰기는 `SP₀` 한 단계와 하네스 출력 (`SP₀/c4env18r_outer/precheck/` 세 파일) 뿐입니다. precheck 가 거부하거나 실패해 `SP₀` 가 남으면 멈추고 다시
> 묻습니다 (재시도 · 정리 0).
>
> emit 1 회 (저장소 밖 비교용 · 봉인 아님) 와 check 1 회 (옛 봉인 대상) 만 허용하며, check 내부를 포함해 합성 COBYQA 2 회 · Sobol 경로 2 벌임을 수용합니다. pytest · 변이 시험 · C5 재측정은
> 포함하지 않습니다. 네트워크는 S2 · S3 의 PyPI 뿐입니다.
>
> 전체 1,800 초 · 디스크 2,000,000,000 B 를 한도로 합니다. 예상 밖 차이 · 실패 · 한도 초과는 첫 원인과 확보된 기록을 남기고 멈춥니다. 재시도 · 판 완화 · 다른 interpreter · 새 경로
> fallback · 코드 수정은 하지 않습니다.
>
> old (11 월 기록) → new 차이표와 게이트 보고를 제출하고 멈춥니다. 결과 검토 수용과 1저자 확인 전에는 재구축 venv 를 C4 · 2b 환경으로 쓰지 않습니다.
>
> REIL 원자료 · `util_LFP.py` · 자료 복원 · C4-A · Phase A v2 · 옵션 v2 · C4-B · COMSOL 은 승인하지 않습니다.

### E-2 승인 블록 (원장 · 요청 커밋 뒤의 별도 커밋 · 칸 명세)

- 울타리: 줄 전체가 백틱 셋 + `c4env-rebuild-approval` 인 줄 하나로 열고, 그 뒤 줄 전체가 백틱 셋인 첫 줄로 닫는다. 원장 HEAD 에서 정확히 하나 (11 월 `c4env-reseal-approval` 울타리는 세지 않는다).
- 본문 = JSON 객체 하나 (칸 11 · 값은 모두 비어 있지 않음):

~~~json
{"kind": "C4ENV_REBUILD_EXECUTION", "decision": "APPROVED",
 "request": {"path": "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v3_20261216.md", "sha256": "<요청 커밋에 있는 이 파일의 sha256 · 64 hex>"},
 "request_commit": "<요청 커밋 · 40 hex>",
 "runner_sha256": "81b8c4147fd9f49d3fa0aa63614db4226c3f4709497e318f4b10f648009aa1d3", "harness_sha256": "55e48f5ca147ee3e3f083c6567bbc1bf71a72fa881a8c0c4f1c15c6c9c1f0c2e",
 "checker_sha256": "b7458055261fe0f67df9a95957dc30c85264abe73465f7bb027f57e59735e787", "profile_sha256": "408afc4bb5eb1069583b955e0eb6215bf48dd9259ad474c230549d1b3642df5d",
 "gate_sha256": "ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9", "env_profile_sha256": "83b0d8365d039d75050d087fe980ad7b64818686b699e5d06da1c0ad63148563",
 "user_text": "<1저자 승인 원문 그대로>"}
~~~

- 실행기가 보는 것 (run `find_approval` :629–:655 · `checks` :702–:743 · :760–:763): 원장 HEAD 의 울타리 정확히 하나 · 닫힘 · JSON 객체 · kind · decision · 칸 있음 · `request` = {path, sha256} ·
  `request_commit` 40 hex · `request.path` = 실행기 `request_rel` · 요청서 sha = HEAD 와 요청 커밋 둘 다 · 실행기 · 하네스 · 도구 넷 sha = HEAD 와 작업트리 둘 다 · 지금 돌고 있는 실행기 sha ·
  요청 커밋이 HEAD 의 조상 · 도입 커밋 (원장 경로의 `git log -S`) 이 정확히 하나 · 요청 커밋 뒤의 별도 커밋 · 도입 때 블록 본문과 같음 · 요청 커밋 → HEAD 사이 감시 경로 · 보호 tree 의
  변경 0 (`diff --name-only`) · 보호 tree · 보호 파일 = 고정값. 하나라도 어긋나면 precheck 는 문제 (rc 2) · run 은 S0 거부 (rc 2) · 쓰기 0.

### E-3 승인 절차 (CE-IF2 ① [A])

1. 1저자가 E-1 문안 (또는 같은 뜻의 원문) 으로 승인 → 주 세션이 원장에 § 하나 + 블록 하나를 덧붙여 **별도 커밋** (요청 커밋 뒤 · 원장 한 파일만).
2. 그 커밋 직전: 원장 HEAD 바이트에서 울타리 문자열 수 = **0** (덧붙임 도구가 백틱 셋을 막는다 · 회신 보존 폴더의 `VERDICT.json` 안 문자열은 원장 밖이라 실행기가 세지 않는다).
3. 직후: 같은 수 = **1** · 원장 경로의 `git log -S` 도입 커밋 = 그 커밋 하나 · 블록 JSON 이 E-2 명세와 같다 · push · HEAD = origin.
4. 그 뒤에만 하네스 precheck 1 회 → 문제 0 이면 run 1 회. 0 이 아니면 멈추고 묻는다.

## §F 검토 질문 (v3 — v1 Q1–Q8 · v2 Q9–Q12 에 더함 · 새 지적 ID `CF-`)

- Q13. §A 의 고침이 각 지적의 종결 조건 (Codex 의 "종결 조건" · agy 의 조건) 을 닫는가 — 재현 시험 · 변이 근거로? 고치면서 새로 열린 (fail-open) 갈래가 있는가?
- Q14. CE-B5 의 격리 index · 기대 HEAD 비교 교체 방식이 "`E2` 만 커밋 · 다른 작성자의 stage 불변" 을 보장하는가 — 남는 경합이 있는가?
- Q15. §E 의 확정 문안 · 블록 명세 · 절차가 승인 대상 (요청서 · 요청 커밋 · 실행기 · 하네스 · 도구 넷 · 경로 · precheck 쓰기 범위) 을 빠짐없이 묶는가?
- Q16. §B 의 문구 정정이 v2 · v1 의 해당 칸을 정확히 대체하는가 (수집 주체 · 시점 · 거부 조건 · 미관측 표시)?
- Q17. S10 의 게시 판정 (가지 값) 과 게시 뒤 처리 (timeout 15 s 고정 · 어느 길이든 git 셋 이하 · 소유 정체로 건너뛰지 않음 · 길 B rc 1 · 손 맞춤 안내 · rc 3 문구) 가 실제 index 에 `E2` 가 'D ' 로 남는 상태를
  막거나 사람에게 정확히 알리는가 — §C 의 '덮지 않는 것' ① · ② 를 남겨도 되는가?
- (v1 의 Q8 그대로 — 남는 지적이 작으면 조건부 수용 `ACCEPT_IF` 로 답할 수 있는가.)
