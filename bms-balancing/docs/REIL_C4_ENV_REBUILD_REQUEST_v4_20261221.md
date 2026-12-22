# REIL C4-ENV 재구축 요청서 v4 — v3 검토 반영 · 실행기 · 하네스 정정 · 확정 승인 문안 (요청 ID `REIL-C4ENV-REBUILD-v4`) · 2026-12-21

> 문서 · 코드 · 합성 시험만 · 재구축 실행 0. 이 문서는 어떤 실행의 승인도 아니다 — venv · 내려받기 · pip · 설치 · emit · check · 게이트 · precheck · 재구축 · 자료 복원 0. 실행은 이 문서의
> §E 확정 문안 (v3 §E 를 대체) 과 원장의 승인 블록 (별도 커밋) 으로만 받는다.
> **읽는 순서:** 이 v4 의 §A–§F → v3 (`docs/REIL_C4_ENV_REBUILD_REQUEST_v3_20261216.md` · 30,419 B · sha256 `c4581723faca5cce6a5a3ff8df74126867c29d95f784e885966dae51d5f9b6c2` · §A–§D) →
> v2 (`docs/REIL_C4_ENV_REBUILD_REQUEST_v2_20261215.md` · 8,072 B · sha256 `5ac9a109141053bfcaa6fc480edce322328d6f030cfba6592a58e0119d894640` · §A–§D) →
> v1 (`docs/REIL_C4_ENV_REBUILD_REQUEST_v1_20261215.md` · 61,931 B · sha256 `eff01804d9f069e62e3e5e476f47e45bceb1e0439efb8b39ade548cd3a477de7` · §0–§9). 어긋나면 새 판이 앞선다.
> v1–v3 은 새 실행기의 보호 목록에 있어 바뀌지 않는다. 줄임 (`SP₀` · `R` · `E2` · `NS` · `NE` · `K` · `G` · `Pf` …) 은 v1 그대로.
> 근거: 원장 §191 · §192 (v3 발송 · Codex 한 창) · §193 (Codex 회신 · 대조표) · §194 (1저자 결정 Z1–Z5) · §195 (구현 · 주 세션 검토 · 기록 · 이 요청 커밋).
> **검토 범위 (두 창 같은 본문):** ① 필수 — §A 의 고침과 그것이 바꾼 길 (게시 · 기본 index · env · 종료 시각 · 승인 블록 · 문안). ② 열어 둠 — v3 §A 의 고침 (`CE-` 지적). agy 는 v3 를 본 적이 없다
> (§192) — v3 를 처음 보는 창은 v3 §A 도 반박 대상으로 본다.

## §A v3 → v4 — 지적별 고침 (원장 §193 대조표 · §194 Z1–Z4)

`CF-` = Codex 의 v3 지적. 실행기 = `run` · 하네스 = `HAR`. 줄 번호는 v4 파일 기준 (실행기 `e6a43431…` · 하네스 `c9e7219e…` — §C). 시험 이름의 `R4-` = v3 코드에서 먼저 실패를 본 재현 시험 (RED), 나머지는 더하거나
기대를 고친 합성 사례 (README §7 · §8).

| ID | 지적 | v4 고침 | 시험 | 변이 |
|---|---|---|---|---|
| CF-B1 (P1 · 차단) | S0 뒤 가지 · HEAD 가 바뀌어도 그때의 가지에 게시하고 rc 0 이 될 수 있다 · index 맞춤이 HEAD 확인보다 앞이다 | **묶음:** precheck · S0 의 identity 에 작업트리 (toplevel · git 폴더 · 공통 폴더 · index 경로) · 가지 전체 이름 · HEAD (40 자) 를 더한다 (run `checks` :1015–:1022) → precheck 뒤 하나라도 다르면 S0 거부 (rc 2 · `R` · `E2` 없음). **S10 (run `commit_e2` :1499–:1736):** 시작 HEAD = 묶은 HEAD 일 때만 커밋을 만든다 → update-ref 바로 앞 읽기 한 번 (`read_refs` :1461–:1489) 이 작업트리 · 가지 · HEAD · HEAD 의 가지 모두 묶은 값일 때만 **묶은 가지**에 게시 (가지를 다시 고르지 않음 · 기대 HEAD 비교 교체 그대로) — 아니면 게시 0 · index 그대로 → update-ref 뒤 (결과가 무엇이든) 같은 읽기 한 번으로 게시됨 · 게시 0 · 미상을 정하고, 게시됨이고 작업트리 = 묶은 값 · HEAD = 새 커밋 · HEAD 의 가지 = 묶은 가지일 때만 기본 index 의 `E2` 를 맞춘다 (아니면 맞춤 0 · sha · 가지 · 손 확인 안내 · 자동 복구 없음) → 관측: 기본 index 에 `E2` 차이가 있거나 관측을 못 하면 정상 아님 (남의 스테이지는 기록만). 게시 뒤 git 은 어느 길이든 셋 이하 (읽기 · 맞춤 · 관측 — v3 의 길 A · B 가 한 길이 됐고 관측 생략은 없어짐). 운용 조건 = §E-1 의 단독 사용 | R4-B1a–e · T81a · b · d · T82 · T84–T86 · T89 · T90 · T92–T94 · T105 · T118 (+ T75b · T76a · T77a · b 기대) | F01–F16 · X39 · X42 · X61 · X63 · X64 |
| CF-B2 (P1 · 차단) | 상속한 `GIT_INDEX_FILE` 이면 다른 index 를 맞추고 rc 0 이 될 수 있다 | 재지정 변수 7 (`GIT_DIR` · `GIT_WORK_TREE` · `GIT_INDEX_FILE` · `GIT_COMMON_DIR` · `GIT_OBJECT_DIRECTORY` · `GIT_ALTERNATE_OBJECT_DIRECTORIES` · `GIT_NAMESPACE`) 이 하나라도 있으면 하네스는 첫 쓰기 전에, 실행기는 첫 git 전에 거부 (rc 2 · 이름만 적고 값은 적지 않음 · 조용히 지우고 진행하지 않음). 다른 `GIT_*` (이 컨테이너의 `GIT_CONFIG_*` · `GIT_ASKPASS` 등) 는 그대로 통과. 실행기의 git 은 env 를 늘 밝혀 주고 (재지정 0 · run `Run.git` :419–:428) 격리 index 단계만 `GIT_INDEX_FILE` 을 더한다. precheck · S0 는 git 의 실제 대상 (toplevel = 저장소 · git 폴더 = 공통 폴더 = 저장소`/.git` · index = 저장소`/.git/index` · 저장소의 실제 경로 = 적힌 경로) 을 본다 — `core.worktree` 설정 · gitfile · 연결 작업트리도 여기서 거부 (run `git_target` :833–:851) | R4-B2a–e · T27d · T91a · b · T92 · T103a · b | F05 · F06 · F17–F22 · X37 |
| CF-IF1 (P2) | §E-1 의 wheel 기준이 한 덩어리라 pip 24.0 도 10 월과 같은 것처럼 읽힌다 | **문안만** — §E-1 을 11 월 고정 ensurepip 2 (pip · setuptools) · 10 월 일치 과학 wheel 28 · 시험 도구 wheel 4 로 나눔. 실행기의 두 목록 (S0 bundled · S4) 은 처음부터 따로였고 바꾸지 않음 | — | — |
| CF-IF2 (P2) | 게시 뒤 여유가 하네스 시계와 실행기 시계의 원점 차이 δ 만큼 줄어든다 | 하네스가 종료 시각 (시작 + 상한 · `CLOCK_MONOTONIC` 절대값) 을 env 하나 (`REIL_C4ENV_HARNESS_DEADLINE_MONO`) 로 준다 → 실행기는 그것이 없거나 깨졌거나 지났거나 하네스 상한보다 멀면 시작하지 않는다 (rc 2 · run `harness_deadline` :806–:824). 게시 앞: 하네스 남은 몫 ≥ update-ref 10 + 게시 뒤 3 × 15 + du 3 + 쓰기 2 = **60 s** 일 때만 게시 — 아니면 게시 0 · 이름 붙은 사유. update-ref 의 timeout = 10 s 고정 · du 는 종료 시각 − 2 s 를 넘지 않음. run 이 정상으로 끝나지 않으면 (rc 124 · 125 · 126 · 신호로 죽음) 바깥 반환 `manual_check` 와 stderr 에 손 확인 안내. 상한 · 배정 (1,860 · 1,800 · 15) 은 늘리지 않음 | R4-IF2a–d · T27c · T29b · T81a–c · T95b · c · T97a–d · T100 (+ T75b · T76a 기대) | F23–F37 · F65–F67 · F70 · F71 · X59 |
| CF-IF3 (P2) | 게시 결과를 못 읽으면 rc 3 이 '게시 전' · `new_commit` 거짓으로 남을 수 있다 | update-ref 를 부르기 바로 앞에서 상태 = 미상 (새 sha · 가지 · `new_commit` null) → 확실할 때만 게시됨 (참) · 게시 0 (거짓) 으로 바꾼다. update-ref · 읽기 · 맞춤 · 관측은 바이트로 받고 sha 는 ASCII 40 자 소문자 hex 만 · 해석 실패 · 끊김 · 그 밖 예외 = 미상 쪽 (빠져나가는 예외 아님) · update-ref 가 rc 0 인데 가지가 옛 값이어도 미상. 미상 = 맞춤 0 + 가지 · HEAD · 기본 index 확인 안내. rc 3 의 stderr 는 네 꼴 (부르지 않음 · 게시 0 · 미상 · 게시됨) 이고 update-ref 를 부른 뒤에는 '게시 전' 이라 적지 않는다. 손 맞춤 안내 앞에 'HEAD = 그 커밋 · 가지를 확인한 뒤' 를 붙임 | R4-IF3a–d · T77c–e · T79c · T83 · T87 · T88 · T94 · T101 · T104 · T106 (+ R-B5c 기대) | F38–F49 · M19 · X38 · X66–X69 · X80 · X81 |
| CF-IF4 (P2) | du 가 없는 경로를 빼고 합계를 낸다 | 세 경로 (`R` · `E2` · outer) 가 모두 링크 아닌 폴더로 있고 각각 잰 때만 합계 (run `Run.du` :648–:677). 표본에서 하나라도 없으면 멈춤 · 마지막 du 면 미관측 (within null · 오류 기록) → ok 아님 | R4-IF4a · b · R4-IF2d · T95a · d | F50–F53 · X48 |
| CF-N1 (P3) | rc 2 · rc 1 문구가 모든 길에 맞지 않는다 | **문안만** — §B 의 rc 표 | — | — |
| CF-N2 (P3) | 승인 블록에서 도구가 보는 것과 사람이 보는 것이 섞여 있다 | 파서 강화 (run `find_approval` :718–:776): 겹친 키 거부 (어느 깊이든) · 칸 정확히 11 · `request` 정확히 두 칸 · 값은 비어 있지 않은 문자열 · `user_text` 가 공백뿐이면 거부 · sha 꼴 확인 · 문제마다 이름. 도구 / 사람 구분은 §E-2 · §E-3 | R4-N2a–e · T96a–d · T27d | F54–F62 · M15 |
| MS-1 (주 세션 검토) | 고친 첫 판의 관측이 이름 바꿈 추정 때문에 `E2` 빠짐을 가릴 수 있었다 — 기본 index 에서 `E2` 파일이 빠지고 같은 내용의 다른 파일이 스테이지돼 있으면 git 이 새 이름만 보인다 | 관측에 `--no-renames` | T107 (+ T76a · T77a · b · T84 기대) | G01 · X63 · F13 |
| MS-2 (주 세션 검토) | 고친 첫 판은 작업트리를 S0 에서만 대조하고 게시 직전 · 맞춤 직전에는 가지 · HEAD 만 다시 봤다 (§194 Z2 의 문구와 다름) | 두 읽기 모두 작업트리 넷을 함께 읽어 묶은 값과 대조 (git 호출 수 그대로). 게시 뒤 git 폴더가 다르면 읽은 값을 믿지 않고 미상 · toplevel · index 경로만 다르면 게시됨 · 맞춤 0 | T94 · T108–T110 (+ T76a · T77a · b · d · e · T81b 기대) | G02–G04 · G08 · G09 · X39 · X66 · X67 · F10 · F11 · F45 · F48 |
| MS-3 (주 세션 검토) | S10 의 기록 쓰기 (`STOP.json` · `11_after_commit.json`) 자체가 실패하면 traceback 만 남아 게시 여부를 알 수 없었다 | traceback + stderr 한 줄 (게시 상태 네 꼴 · sha · 가지 · 맞춤 여부) · rc 1 | T111 · T112 | G05 |
| MS-4 (주 세션 검토) | 고친 두 번째 판까지는 precheck 가 본 가지에 묶기만 했다 — 작업트리가 같은 커밋의 다른 가지에 있을 때 precheck 를 부르면 그 가지에 게시하고 rc 0 이 될 수 있었다 (사람 확인에만 기댐) | 승인한 작업트리 경로 · 가지 (§E-1 과 같은 값) 를 실행기 계획에 고정 (`approved_target`) → precheck · S0 가 읽은 값이 다르거나 읽지 못하면 거부 (rc 2 · 만든 것 0) | T115–T117 (+ T27 기대) | G10–G16 |
| 시험 빈틈 둘 (주 세션 검토) | 게시 뒤 HEAD 의 가지만 달라진 꼴 · 관측이 끊긴 꼴에 시험이 없었다 | 코드 고침 없음 · 사례만 더함 (고치기 전 판도 PASS = 대조) | T113 · T114 | G06 · G07 |

MS-1 · MS-2 · MS-4 는 v4 고침의 앞 판에 있던 것이고 MS-3 은 v3 부터 있던 빈틈이다. 넷 다 요청 전에 주 세션이 찾아 보존 커밋의 바이트로 실패를 먼저 본 뒤 고쳤다 (원장 §195 · README §1).

## §B v3 · v2 · v1 문구 정정 (해당 칸을 이것으로 읽는다)

| 자리 | 지금 | v4 | 근거 |
|---|---|---|---|
| v3 §E-1 (:87–:88) | "30 배포판을 … 10 월 기록과 이름 · 크기 · SHA256 이 같은 wheel 로만" | §E-1 — 11 월 고정 ensurepip 2 · 10 월 일치 과학 wheel 28 · 시험 도구 wheel 4. pip 24.0 의 sha 는 11 월 값 (`9c51d6ad…`) 이고 10 월 값 (`ba0d021a…`) 과 다르다 (`cacert.pem` 한 행 선언 · 원장 §138) | CF-IF1 |
| v3 §A CE-B1 행 (:16) · §B 실행기 rc 행 (:50) | "소유 전 실패 · 생성 충돌 = `R` · `E2` · 저장소 쓰기 0 · stderr 만 · rc 2" · "1 = 멈춤 · `STOP.json` + S10" | 아래 **rc 표** | CF-N1 |
| v3 §A S10-P2 · S10-P2b 행 · §D D-a | 길 A (맞춤 → HEAD 확인 → 관측) · 길 B (가지 읽기 → 맞춤 → HEAD 확인 · 관측 생략) | 한 길: 읽기 (작업트리 · 가지 · HEAD · HEAD 의 가지를 한 번에) → 맞춤 → 관측. D-b (update-ref 가 성공을 알리지 않은 게시 = rc 1) 는 그대로 | CF-B1 · IF3 |
| v3 §C '덮지 않는 것' ① | 가지 읽기의 그 밖 예외는 첫 원인으로 올라가고 rc 3 이면 '게시 전' 으로 적힐 수 있다 | 닫음 (미상) | CF-IF3 |
| v3 §B identity · 바깥 반환 행 (:51) | precheck stdout 의 `identity` 일곱 칸 · 바깥 반환 칸 | + `identity.worktree` {toplevel · git_dir · common_dir · index} · `identity.branch` · `identity.head` · `info.deadline` · `info.approved_target`. 바깥 반환 + `deadline` {env · monotonic · meaning} · `manual_check` · `env_names` = 실행기에 넘긴 env 의 이름 | CF-B1 · B2 · IF2 |
| v1 §3-4 · v3 — 실행기를 부르는 법 | 하네스로 부른다 | 하네스 없이는 시작하지 않는다 (종료 시각 env 가 없으면 precheck · run 모두 rc 2) | CF-IF2 |
| `11_after_commit.json` 의 `commit` 칸 (v3 §B :53) | `post_publish_timeout_s` · `publish_check` | + `head_at_s10_start` · `publish_state` (미상 · 게시 0 · 게시됨) · `update_ref_timeout_s` · `pre_publish_check` · `deadline_check` · `publish_check` 에 HEAD · HEAD 의 가지 · 작업트리 · `real_index_e2_after` (`E2` 차이일 때). `new_commit` = 시도 전 null · 커밋 시작 거짓 · update-ref 앞 null · 게시됨 참 · 게시 0 거짓 · 미상 null | CF-B1 · IF2 · IF3 |
| v1 §3-3 · v3 — 계획 키 | — | + `update_ref_timeout_s` 10 · `du_reserve_s` 3 · `write_reserve_s` 2 · `harness_limits` {precheck 90 · run 1,860} (= 하네스 값 · 시험이 고정) · `approved_target` {작업트리 경로 · 가지} | CF-IF2 · MS-4 |
| v3 §B v2 A5 보호 · 감시 행 (:54) | v3 근거 폴더 · 요청서 v1 · v2 | + 감시 `evidence/reil_c4_env_rebuild_selftest_v4_20261221/` · 보호 파일 요청서 v3 (`c4581723…`) | §194 |
| S10 기록 커밋의 꼬리말 | 첫 줄에 모델 이름 | 첫 줄 = `Co-Authored-By: Claude Code <noreply@anthropic.com>` (둘째 줄 그대로) — **검토 지적이 아니라** 2026-12-21 에 이 세션의 커밋 귀속 규칙이 바뀐 것 (그 규칙은 12-22 에 다시 바뀌었지만 실행기는 고치지 않았다 — 꼬리말은 표시일 뿐이고 판정에 쓰지 않는다) | §195 |

**rc 표 (실행기 · CF-N1)** — 하네스는 실행기 rc 를 그대로 돌려주고, 상한에서 끊음 · 정리 미완 · 자손 남음은 124 · 125 · 126 이다. 실행기가 신호로 죽으면 바깥 반환의 rc 는 음수 (셸에는 256 에서 뺀 값 —
예: −9 → 247). 넷 다 바깥 반환 `manual_check` 와 stderr 에 손 확인 안내가 남는다 (run 일 때).

| rc | 길 | 남는 것 | 읽을 곳 |
|---|---|---|---|
| 0 | 정상 | `R` · `E2` (커밋됨) | `11_after_commit.json` (ok 참) |
| 1 | `E2` 를 만든 뒤 첫 원인으로 멈춤 | `R` · `E2` · `STOP.json` — 게시한 뒤의 멈춤이면 `STOP.json` 은 게시한 커밋 밖 (미추적) 에 남는다. 이름 붙은 멈춤에서 `STOP.json` 쓰기만 실패하면 그 파일이 없거나 덜 쓰이고 S10 은 그대로 간다 | `STOP.json` + `11_after_commit.json` (게시 여부 = `commit.publish_state` · 첫 원인은 `stopped` 칸에도 있다) |
| 1 | 첫 원인 없이 마지막 판정만 거짓 — 배정 · 전체 초과 · 마지막 du 미관측 · 디스크 한도 · 보호 경로 변경 | `R` · `E2` · **`STOP.json` 없음** | `11_after_commit.json` (ok 거짓 · 어긋난 칸) |
| 1 | S10 의 기록 쓰기 자체가 실패 (MS-3) | `11_after_commit.json` 이 없거나 덜 쓰임 (다 쓰인 뒤 로그 쓰기만 실패했을 수도 있다) | stderr 끝 줄 (게시 상태 · sha · 가지 · 맞춤 여부) |
| 1 | S10 앞에서 예외가 나고 첫 원인 `STOP.json` 쓰기도 실패 | `R` · `E2` · `STOP.json` · `11_after_commit.json` 없음 · S10 · 커밋 0 | stderr 의 traceback 만 (게시 상태 줄 없음) |
| 2 | 시작 거부 — 재지정 변수 · precheck 의 문제 · precheck 의 대조 중 예외 · run 의 S0 거부 (`R` · `E2` 가 이미 있는 것도 여기) | 이 호출의 실행기가 만든 것 0 | **stdout 의 JSON 하나** (S0 거부는 로그 한 줄도) |
| 2 | run 의 S0 에서 그 밖 예외 · 대조 뒤에 생긴 `R` 과의 생성 충돌 | 이 호출이 만든 것 0 | stderr (traceback + 원인 한 줄) |
| 2 | `R` 을 만든 뒤 `R/tmp` · `E2` 를 만들지 못함 (예: 대조 뒤에 생긴 `E2` 와의 생성 충돌) | **`R` (· `R/tmp`) 빈 폴더가 남는다** — 자동 정리 없음 · 남의 `E2` 에 쓰기 0 · S10 · 커밋 0 | stderr (같은 꼴 · `R` 소유 참) |
| 3 | 소유한 `R` · `E2` 의 정체를 잃음 | 그때까지 쓴 것 · 그 뒤 `R` · `E2` 쓰기 0 (이미 게시했으면 기본 index 맞춤은 정체와 무관하게 한다) | stderr 한 줄 (게시 상태 네 꼴) |

하네스 쪽: 인자 · 재지정 변수 · 경로 거부는 rc 2 · stderr 만 · 쓰기 0. 출력 폴더 만들기 · 로그 열기 · 실행기 시작이 실패하면 rc 2 · stderr 한 줄이고 그때까지 만든 폴더 · 파일이 남는다 (§E-1 대로 멈추고 묻는다).
바깥 반환 `outer_return.json` 을 쓰지 못하면 traceback · rc 1 이고 그 파일이 없거나 덜 쓰인다 — 그 파일의 rc 0 이 없으면 정상으로 읽지 않는다. 실행기도 인자가 틀리면 rc 2 (stderr 에 쓰는 법만) 이지만 하네스는
precheck · run 두 가지만 넘긴다.

## §C 코드 · 합성 시험 결속

| 항목 | 값 |
|---|---|
| 실행기 | `bms-balancing/scripts/reil_c4_env_rebuild_run.py` · sha256 `e6a43431959192dd02c75ef14caac45d5ea5816646b2a289110230fcf5da87a4` · 152,222 B · 1,934 줄 (v3 `81b8c414…` · 116,307 B · 1,583 줄) · v3 대비 diff +478 −127 (머리 두 줄 포함 · `rebuild_run_vs_v3.diff` 78,702 B · `d6494e20…`) |
| 하네스 | `bms-balancing/scripts/reil_c4_env_rebuild_harness.py` · sha256 `c9e7219eafce5a86438995e531ed07f3db2266ef072994624dfac2487499a528` · 27,297 B · 435 줄 (v3 `55e48f5c…` · 23,819 B · 410 줄) · v3 대비 diff +30 −5 (`rebuild_harness_vs_v3.diff` 8,890 B · `ec135cb2…`) |
| 고치지 않은 도구 넷 | 대조기 v3 `b7458055…` · 프로필 스크립트 `408afc4b…` · 환경 게이트 `ad0e38d5…` · `env_profile.py` `83b0d836…` (기록마다 meta 에 전체 sha) |
| 근거 폴더 | `bms-balancing/evidence/reil_c4_env_rebuild_selftest_v4_20261221/` (실행기의 감시 경로 · 요청 커밋 뒤 바뀌면 실행기가 멈춤) — 파일 77 (하위 작업 38 + 주 세션 38 + README · README §15 에 파일마다 sha256 · 크기) · 1,280,285 B. README §1–§16 — RED (§1) · 고침 (§2) · GREEN (§3) · 더 닫힌 쪽으로 간 곳 (§4) · 변이 증명 (§6) · 바뀐 기대 (§7) · 발견 → 고침 → 시험 → 변이 (§8) · 시험 없는 방어 (§9) · 남는 위험 (§10) · 주 세션 기록 (§16). 앞 판 코드의 기록 · 개발 실행 · 거울 · 작업 메모는 넣지 않음 (§13 · §15) |
| 재현 시험 (CF 목록 25) | v3 바이트 (`git show b447eb7e` 의 샌드박스 사본) → **0 / 25** (rc 1 · 25 모두 이름 붙은 FAIL · UNREACHED 0) · v4 → **25 / 25** (rc 0) — 하위 작업 기록 (`red_repro_v3` · `green_repro_new`) 과 주 세션 기록 (`main_red_repro_v3` · `main_green_repro_new`) 이 사례마다 같다 |
| 주 세션 검토의 RED (고치기 전 판 거울 = 보존 커밋 바이트) | 첫 판 `270e721d…` (보존 커밋 `d738c91b`): T94 · T107–T114 → **2 / 9** (FAIL 7 = MS-1–MS-3 · PASS 2 = 빈틈 사례 T113 · T114 의 대조) · 둘째 판 `e35725d9…` (`c8ad40c9`): T1a · T27 · T115–T118 → **2 / 6** (FAIL 4 = T27 · T115–T117 = MS-4 · PASS 2 = 대조 T1a · T118) — 모두 UNREACHED 0 · 주 세션 기록 (`main_red_ms_prev` · `main_red_ms4_prev`) 도 사례마다 같다 |
| 합성 시험 | **228 / 228** PASS (FAIL 0 · UNREACHED 0 · 예외 0 · rc 0 · stderr 0 B) — 하위 작업 268.3 s · 주 세션 265.9 s (`main_selftest_runner`). 앞 세대 150 사례 모두 (기대를 바꾼 것과 사유는 README §7) + 재현 25 + 새 사례 53 |
| 변이 증명 (등록 판정식 · v3 와 같음) | 변이 **232** (v3 146 − 은퇴 1 + `F01`–`F71` + `G01`–`G16`) · 주 세션 기록 세 조각 (`mutation_proof_r4_1–3` · `--jobs 6` · 조각마다 대조군 먼저): **232 / 232 잡힘** (놓침 0) · 기대 사례 (변이 × 사례) **388 = 실행된 FAIL 388 + UNREACHED 0** (그 밖 0) · 대조군 RM0 **3 / 3** (조각마다 228 / 228) · 덤 변이 51 (기대 밖 사례 1155 · 그중 UNREACHED 0) · 표지 0 · 시험 틀 예외 0 · 셋 모두 rc 0 · stderr 0 B (조각마다 65–81 min) — 합계 `main_mutation_aggregate.txt` (요약 JSON 셋을 읽기만). 변이 증명의 기록 실행은 주 세션만 (하위 작업은 개발 점검만 · 기록 밖 · README §5 · §13) |
| 기록의 저장소 불변 | 주 세션 기록마다 meta 에 시작 · 끝의 HEAD · `.git/index` sha256 · status 줄 수 (같음) · 옛 경로 `SP₀` 없음 (시험 틀이 호출마다 확인 · 끝에 다시 확인) |
| 덮지 않는 것 · 시험하지 못한 것 (README §9 · §10 · 요약) | ① 게시 직전 읽기와 update-ref 사이, 게시 뒤 읽기와 맞춤 사이의 전환은 읽기가 못 본다 — 가지는 기대 HEAD 비교 교체가 막고, 나머지는 단독 사용 (§E-1) 이 전제다 (맞춤 뒤 관측이 일부를 잡음). ② 게시 앞 몫 60 s = 하네스 여유 60 s. 시작 지연 δ 가 10 s 이하면 실행기의 '남은 배정 10 s' 확인이 먼저 걸리고, δ 가 10 s 를 넘고 실행기가 전체 배정을 거의 다 썼을 때만 이 몫이 모자라 게시 0 으로 멈춘다 (rc 1 · 기록 남음 · 닫힌 쪽). 운영 δ 는 재지 않았다. ③ git 이 끊기면 `refs/heads/<가지>.lock` · `.git/index.lock` 이 남을 수 있다 (사람이 확인 뒤 지움). 다른 git 이 그 순간 기본 index 를 잠그고 있으면 맞춤이 실패한다 (게시됨 · 맞춤 실패 · rc 1 · 재시도 없음 — 단독 사용 전제). ④ 재지정 7 밖의 `GIT_*` 는 거부하지 않는다 (§194 Z3). `git rev-parse --local-env-vars` 가 내는 이름 가운데 나머지 9 를 임시 저장소에서 넣어 보니 대상 · index 경로 · 가지 값 · 관측을 바꾸는 것은 없었고 `GIT_SHALLOW_FILE` · `GIT_GRAFT_FILE` 은 조상 판정만 바꿨다 (`main_probe_git_env` · git 2.43.0). ⑤ 종료 시각 env 는 실행기의 자식 단계에도 이름이 넘어간다 (수 하나 · 비밀 아님 · 고정 도구 넷은 env 를 읽지 않음). ⑥ 디스크가 가득 차 기록을 못 쓰는 때는 실행기의 stderr 로그도 못 쓸 수 있다 — 그때 게시 상태의 근거는 git 자체 (가지 값) 다. ⑦ v3 §C 의 ④ · ⑤ · ⑥ 그대로 (같은 사용자의 `E2` 내부 경쟁 · reference-transaction 훅 · 변이로 끄지 않은 방어) |

## §D 결정 기록

- **§194 (1저자 "권고대로" = §193 Z1–Z5):** Z1 Codex REVISION_REQUIRED 를 따라 새 지적 8 을 모두 고침 · A 경로 · 옛 봉인 읽기만 · 옵션 변경 0 그대로 · Z2 묶음 + 단독 사용 · Z3 재지정 거부 · Z4 승인 블록
  파서 + 도구 / 사람 구분 · Z5 재현 시험 (RED 먼저) → 코드 → 합성 시험 · 변이 증명 전체 → 이 v4 → 재검토 (두 창 — 1저자 "agy 토큰 생김" · 2026-12-21).
- **§184 D1–D9 그대로** (v2 §C). D9 의 근거 폴더에 `evidence/reil_c4_env_rebuild_selftest_v4_20261221/` 을 더한다 (실행 출력 `E2` · `…_after/` 이름은 그대로).
- **v3 의 주 세션 결정:** D-a (관측 생략) 는 v4 에서 없어짐 — 읽기 하나가 작업트리 · 가지 · HEAD 를 함께 봐서 관측까지 해도 셋이다. D-b · D-c 는 그대로 (D-c 는 '못 읽음 = 미상' 으로 넓힘).
- **구현 중 주 세션 결정 (Z1–Z5 범위 안 · 모두 더 닫힌 쪽 · 원장 §195):** D-d 관측을 못 하면 정상 아님 · update-ref 가 rc 0 인데 가지가 옛 값이면 미상 · 게시 뒤 다른 git 저장소가 보이면 미상 · D-e 게시 앞
  몫은 상한을 늘리지 않고 모자라면 게시 0 · D-f 승인한 작업트리 · 가지를 실행기에 고정 (MS-4) · D-g 재지정 7 밖의 `GIT_*` 는 Z3 대로 거부하지 않음 (§C ④ · Q20).

## §E 확정 실행 승인 문안 (v3 §E 를 대체 · 자리표시 없음)

### E-1 문안

> 이 요청서 v4 (`bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v4_20261221.md` — 요청 커밋과 sha256 은 승인 블록의 칸 그대로) 의 고정 표와 범위로 C4-ENV 재구축 1 건만 승인합니다.
> 경로는 D1 = (A) — 옛 경로 문자열 `SP₀` (`/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad`) 재현이며 fallback 은 없습니다.
>
> 확인된 interpreter (`/usr/bin/python3.11` · sha256 `ca969be9…`) 에 옛 C6 봉인 lock 의 30 배포판을 같은 판으로 둡니다. 그 가운데 ensurepip 의 pip 24.0 과 setuptools 79.0.1 은 11 월에 고정한
> 크기와 SHA-256 을 따르고, pip 에는 10 월 설치 RECORD 와 다른 `cacert.pem` 한 행의 기존 선언만 적용합니다 (그 행을 바꾼 주체 · ensurepip pip wheel 의 출처는 미확인 — 남는 위험 · 원장 §138).
> 나머지 과학 wheel 28 개와 시험 도구 wheel 4 개는 각각 10 월 목록의 파일명 · 크기 · SHA-256 과 같아야 하며, 시험 도구는 따로 `--target` (`pytest_t`) 에 둡니다.
>
> 옛 C6 봉인 `reil_c6_rebuild_20261124` (MANIFEST `44e7900e…`) 은 읽기만 하고 고치지 않으며, 새 봉인을 만들지 않습니다. COBYQA 옵션은 바꾸지 않습니다 (`initial_tr_radius` 1.0 그대로 —
> 이 실행은 옛 1.0 옵션의 재현이고 §182 의 정정 기록은 효력 그대로).
>
> 실행은 요청 커밋에 고정된 실행기 (`scripts/reil_c4_env_rebuild_run.py` · `e6a43431…`) · 하네스 (`scripts/reil_c4_env_rebuild_harness.py` · `c9e7219e…`) 와, 고치지 않은 도구 넷 —
> 대조기 v3 (`b7458055…`) · 프로필 스크립트 (`408afc4b…`) · 환경 게이트 (`ad0e38d5…`) · `env_profile.py` (`83b0d836…`) — 로만 하며, 원장에 승인 블록 하나를 넣은 뒤 하네스 precheck 1 회 →
> run 1 회만 부릅니다. precheck 의 쓰기는 `SP₀` 한 단계와 하네스 출력 (`SP₀/c4env18r_outer/precheck/` 세 파일) 뿐입니다. precheck 가 거부하거나 실패해 `SP₀` 가 남으면 멈추고 다시
> 묻습니다 (재시도 · 정리 0).
>
> 기록 커밋은 이 작업트리 (`/home/user/Yonghoon-DEM-DFT`) 의 요청 브랜치 `refs/heads/claude/14-gate-code-review-9qkx05` 에만 게시합니다. precheck 부터 run 이 끝날 때까지 이 작업트리에서 다른
> checkout · commit · `E2` 편집은 하지 않습니다 (주 세션 포함). 실행기는 이 작업트리 · 브랜치가 아니면 시작하지 않고, precheck 때 묶은 작업트리 · 가지 · HEAD 가 그 뒤 달라지면 게시하지 않습니다.
> 묶은 HEAD 가 승인 커밋인지는 run 전에 사람이 precheck 결과로 확인합니다.
>
> emit 1 회 (저장소 밖 비교용 · 봉인 아님) 와 check 1 회 (옛 봉인 대상) 만 허용하며, check 내부를 포함해 합성 COBYQA 2 회 · Sobol 경로 2 벌임을 수용합니다. pytest · 변이 시험 · C5 재측정은
> 포함하지 않습니다. 네트워크는 S2 · S3 의 PyPI 뿐입니다.
>
> 전체 1,800 초 · 디스크 2,000,000,000 B 를 한도로 합니다. 예상 밖 차이 · 실패 · 한도 초과는 첫 원인과 확보된 기록을 남기고 멈춥니다. 재시도 · 판 완화 · 다른 interpreter · 새 경로
> fallback · 코드 수정은 하지 않습니다. 실행이 끝까지 가지 못했거나 게시 여부가 '미상' 이면 자동 정리 · 복구 없이 가지 · sha · 기본 index · `E2` 를 손으로 확인하고 다시 묻습니다.
>
> old (11 월 기록) → new 차이표와 게이트 보고를 제출하고 멈춥니다. 결과 검토 수용과 1저자 확인 전에는 재구축 venv 를 C4 · 2b 환경으로 쓰지 않습니다.
>
> REIL 원자료 · `util_LFP.py` · 자료 복원 · C4-A · Phase A v2 · 옵션 v2 · C4-B · COMSOL 은 승인하지 않습니다.

### E-2 승인 블록 (원장 · 요청 커밋 뒤의 별도 커밋 · 칸 명세)

- 울타리: 줄 전체가 백틱 셋 + `c4env-rebuild-approval` 인 줄 하나로 열고, 그 뒤 줄 전체가 백틱 셋인 첫 줄로 닫는다. 원장 HEAD 에서 정확히 하나 (11 월 `c4env-reseal-approval` 울타리는 세지 않는다).
- 본문 = JSON 객체 하나 · 칸 정확히 11 (아래 이름 그대로 · 더하거나 빼지 않음 · 같은 이름 두 번 0) · `request` 는 칸 둘 (`path` · `sha256`) 만:

~~~json
{"kind": "C4ENV_REBUILD_EXECUTION", "decision": "APPROVED",
 "request": {"path": "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v4_20261221.md", "sha256": "<요청 커밋에 있는 이 파일의 sha256 · 64 hex>"},
 "request_commit": "<요청 커밋 · 40 hex>",
 "runner_sha256": "e6a43431959192dd02c75ef14caac45d5ea5816646b2a289110230fcf5da87a4", "harness_sha256": "c9e7219eafce5a86438995e531ed07f3db2266ef072994624dfac2487499a528",
 "checker_sha256": "b7458055261fe0f67df9a95957dc30c85264abe73465f7bb027f57e59735e787", "profile_sha256": "408afc4bb5eb1069583b955e0eb6215bf48dd9259ad474c230549d1b3642df5d",
 "gate_sha256": "ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9", "env_profile_sha256": "83b0d8365d039d75050d087fe980ad7b64818686b699e5d06da1c0ad63148563",
 "user_text": "<1저자 승인 원문 그대로>"}
~~~

- **도구가 보는 것** (실행기 — 하나라도 어긋나면 precheck 는 문제 (rc 2) · run 은 S0 거부 (rc 2) · `R` · `E2` 없음): 원장 HEAD 의 울타리 정확히 하나 · 닫힘 · JSON 객체 · 겹친 키 0 (어느 깊이든) ·
  칸 정확히 11 · `request` 정확히 두 칸 · 값은 비어 있지 않은 문자열 (`request` 는 객체) · `user_text` 가 공백뿐이 아님 · sha256 칸 일곱 = 64 자 소문자 hex · `request_commit` = 40 자 소문자 hex ·
  kind · decision (run `find_approval` :718–:776) / `request.path` = 실행기의 `request_rel` · 요청서 sha = HEAD 와 요청 커밋 둘 다 · 실행기 · 하네스 · 도구 넷 sha = HEAD 와 작업트리 둘 다 ·
  지금 돌고 있는 실행기 sha · 요청 커밋이 HEAD 의 조상 · 도입 커밋 (원장 경로의 `git log -S`) 이 정확히 하나 · 요청 커밋 뒤의 다른 커밋 · 도입 때 블록 본문과 같음 · 요청 커밋 → HEAD 사이 감시
  경로 · 보호 tree 변경 0 · 보호 tree · 보호 파일 = 고정값 · 작업트리 경로 · 가지 = 승인한 값 (실행기에 고정 · §E-1 과 같은 값) · 작업트리 · 가지 · HEAD 가 precheck 때와 같음 (run `checks`
  :867–:1027 · `precheck_record_problems` :1076–:1107).
- **사람이 보는 것** (도구가 보장하지 않는다 — 주 세션이 보고 승인 § 에 적고, 1저자가 그 § 를 본다):
  ① `user_text` = 대화에 남은 1저자 승인 메시지 원문 그대로 (요약 · 의역 아님 — 도구는 공백뿐이 아닌지만 본다) ② 승인 커밋이 바꾼 파일 = 원장 하나 · 덧붙임만 ③ push 뒤 HEAD = origin
  ④ 원장의 울타리 문자열 수 직전 0 → 직후 1 ⑤ 승인 메시지가 이 요청서 v4 의 §E-1 을 가리킨다 (다른 요청 · 다른 판이 아님) ⑥ precheck stdout 의 `identity.head` = 승인 커밋 (도구는 승인 커밋 뒤에
  보호 경로를 바꾸지 않는 커밋이 더 있어도 받아들인다).

### E-3 승인 절차

1. 1저자가 E-1 문안 (또는 같은 뜻의 원문) 으로 승인 → 주 세션이 원장에 § 하나 + 블록 하나를 덧붙여 **별도 커밋** (요청 커밋 뒤 · 원장 한 파일만).
2. 그 커밋 직전: 원장 HEAD 바이트에서 울타리 문자열 수 = **0** (덧붙임 도구가 백틱 셋을 막는다 · 회신 보존 폴더의 문자열은 원장 밖이라 실행기가 세지 않는다).
3. 직후: 같은 수 = **1** · 원장 경로의 `git log -S` 도입 커밋 = 그 커밋 하나 · 블록 JSON 이 E-2 명세와 같다 · push · HEAD = origin · E-2 의 '사람이 보는 것' ①–⑤ 를 확인.
4. precheck 직전: 작업트리 깨끗 · HEAD = 승인 커밋 = origin · 남은 잠금 파일 (`.git/index.lock`) 없음 · 하네스를 부를 셸에 재지정 변수 7 없음 (있으면 하네스 · 실행기가 시작을 거부한다 — 지우고 다시
   부르기 전에 묻는다). 이때부터 단독 사용 (§E-1) 을 지킨다.
5. 하네스 precheck 1 회 → rc 0 · 문제 0 이고 '사람이 보는 것' ⑥ 이 맞을 때만 run 1 회. 아니면 멈추고 묻는다. run 은 배경 명령 하나로 부르고 (상한 1,860 s 는 도구가 앞에서 기다려 주는 한도 600 s 보다 길다 ·
   배경 명령의 제한 시간은 2,400 s 이상으로 밝혀 준다 — 기본값 1,800 s 는 하네스 상한보다 짧아 하네스가 스스로 멈추기 전에 도구가 끊을 수 있다), 끝날 때까지 주 세션은 턴을 끝내지 않고 이 저장소에서
   git 명령을 부르지 않는다 — 턴 끝의 자동 점검은 `git diff` 로 기본 index 를 잠깐 잠글 수 있고 (그 순간의 맞춤은 실패한다), 아직 커밋되지 않은 `E2` 를 커밋하라고 요구한다.
6. run 뒤: 하네스 rc · 실행기 rc · `11_after_commit.json` (없으면 stderr 끝 줄) 을 §B 의 rc 표대로 읽어 그대로 보고한다. rc 3 · 124 · 125 · 126 · 음수이거나, 게시 상태가 '미상' · '게시됨 · 맞춤 안 함' 이거나,
   컨테이너가 다시 시작돼 run 이 끊겼으면 (rc 도 `outer_return.json` 도 없음 — 2026-12-22 의 변이 기록 중에 실제로 한 번 있었다) 자동 정리 · 복구 없이 ① 가지 값 ② HEAD 와 HEAD 의 가지
   ③ 기본 index 의 `E2` (`git diff --cached --no-renames -- <E2>`) ④ `E2` 내용이 게시한 커밋과 같은지 ⑤ 남은 잠금 파일 (`.git/index.lock` · `<가지>.lock`) 을 손으로 확인해 적고 묻는다. 손 맞춤 (`git reset -q HEAD -- <E2>`) 도 ①–④ 를 확인한 뒤 1저자가 정하면 한다. push 는 run 밖이다
   (v1 §3-6 · 실행기는 push 하지 않는다) — 주 세션이 위를 읽은 뒤 결과 커밋을 push 하고 HEAD = origin 을 적는다 (묻는 때에는 답을 받은 뒤).

## §F 검토 질문 (v4 — v1 Q1–Q8 · v2 Q9–Q12 · v3 Q13–Q17 에 더함 · 새 지적 ID `CG-`)

- Q18. §A 의 고침이 `CF-` 지적마다 적힌 종결 조건을 닫는가 — 재현 시험 · 변이 근거로? 고치면서 새로 열린 (fail-open) 갈래가 있는가?
- Q19. 승인한 작업트리 · 가지 고정 + 묶음 (S0 · 게시 직전 · 맞춤 직전 대조) + 단독 사용 조건 (§E-1) 으로 "승인한 가지에 `E2` 만 게시하고 다른 index 를 바꾸지 않는다" 가 성립하는가 — §C 의 '덮지 않는 것' ① · ③ 을
  남겨도 되는가?
- Q20. 재지정 변수 7 거부 + 실제 대상 대조 + git 마다 밝힌 env 로 충분한가 — 그대로 통과시키는 `GIT_*` (설정 주입 · §C ④ 의 9) 때문에 게시 대상이나 기본 index 가 달라질 길이 남는가?
- Q21. 공통 종료 시각과 게시 앞 몫 60 s 가 게시 뒤 단계 도중 하네스가 끊는 길을 막는가 — 여유가 정확히 60 s 인 것 (모자라면 게시 0) 을 받아들일 수 있는가?
- Q22. §E 의 확정 문안 · 블록 명세 · 절차와 §B 의 rc 표가 코드와 맞고, 도구가 보장하는 것과 사람이 확인하는 것을 빠짐없이 나누는가?
- Q23. (v3 를 처음 보는 창) v3 §A 의 `CE-` 고침에 남은 fail-open 이 있는가? (v3 를 본 창은 바뀐 길과 겹치는 부분만)
- (v1 의 Q8 그대로 — 남는 지적이 작으면 조건부 수용 `ACCEPT_IF` 로 답할 수 있는가.)
