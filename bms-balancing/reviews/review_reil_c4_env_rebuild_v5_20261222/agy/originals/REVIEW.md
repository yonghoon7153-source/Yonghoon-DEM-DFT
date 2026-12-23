[AGY 독립 리뷰] REIL-C4ENV-REBUILD-v5 — ACCEPT · 추론 최상(XHigh)

## 독립성 · 검토 범위 · 대상 식별 확인

- **요청 ID / 브랜치 / 커밋**: `REIL-C4ENV-REBUILD-v5` · `claude/14-gate-code-review-9qkx05` · `8857ebcd3d95fc2704289655ab297c3bee977d5d`
- **검토 범위 (좁은 정적 재검토)**: ① v5 §A의 고침(`CG-B1` · `CG-N1 [A]` · `CG-B2` · `CG-IF1` · `CG-IF2` · `CG-N1 [C]` · `CG-N2 [A]` · `CG-N3 [A]`), ② 직접 바뀐 코드 경로(`Run.git` · `foreign_git_env` · `require_plain_repo` · `checks` · `commit_e2` · `publish_text` · `child_env` · `precheck` flush · 하네스 끝 처리 및 주 세션 더한 것 ①–⑦), ③ 문안(§B rc 표 · 상태 칸 표 · §E 단독 사용 · 사람 확인 표 · '정상' 조건 · push 보류).
- **대상 식별 (원자료 대조)**:
  - `docs/REIL_C4_ENV_REBUILD_REQUEST_v5_20261222.md`: `42,537` B (`206`줄) · sha256 `19cc0b8ae670aa477fbc1e0c92c666bc17873e819a9176816159c428a4433224`
  - `docs/REIL_C4_ENV_REBUILD_REQUEST_v4_20261221.md`: `35,622` B · sha256 `b1e7cf18ae4493dda88d78ef24119508f5d9ce6c407bfbdf3038f423f0543634` (`b1e7cf18…` 보호 파일 일치)
  - `docs/REIL_C4_ENV_REBUILD_REQUEST_v3_20261216.md` (`c4581723…`) · `v2` (`5ac9a109…`) · `v1` (`eff01804…`): 전부 보호 파일 일치
  - `scripts/reil_c4_env_rebuild_run.py`: `165,034` B (`2,034`줄) · sha256 `d3366812723a2d86cda4b3ee9cd6c11ad515fa51b2accccdcab23ae5cf65825a` (`d3366812…` 일치)
  - `scripts/reil_c4_env_rebuild_harness.py`: `30,982` B (`475`줄) · sha256 `6e811441b6b5ef1bc3426c62887228d863b08b314d585854bd4b7da660a063ae` (`6e811441…` 일치)
  - `evidence/reil_c4_env_rebuild_selftest_v5_20261222/`: **`54 / 54`** 추적 파일 (`1,227,630` B · 링크 `0` · tree `73fbda5fdfd68593ab215d1863c65604df44880e`) · README §9 표 전수 대조 **53 / 53** (+ README = 54) 일치 · v4 대비 diff **2 / 2** 바이트 완전 일치 · 보호 tree **19 / 19** · 보호 파일 **18 / 18** 일치 · 기존 보호 경로 diff **0** · 원장 승인 울타리 문자열 **0**건 (`git log -S` 빈 목록).
- **독립성 경위**: 대상 커밋 8857ebcd3d95fc2704289655ab297c3bee977d5d 는 1저자가 로컬 저장소에 미리 준비한 커밋 객체로, 검토자는 네트워크(git fetch/pull) 0 · 작업 트리 변경(checkout/pull) 0 상태에서 git archive로 필요한 대상 경로만 D: 임시 폴더에 읽기 전용으로 추출해 대조한 뒤 임시 폴더를 즉시 삭제했다. 저장소 스크립트(새 실행기 · 하네스 · 대조기 · 게이트 · 프로필 스크립트 · evidence/*/ 시험/도구 포함) 실행/import 0, 설치 · venv · pip 0, 실자료(LFP_Data.xlsx · util_LFP.py 및 사본) 개봉 0, COMSOL 실행 0, 대상 커밋 이후 커밋 · 다른 검토자의 v5 회신 열람 0을 지켰다.
- **보존 상태 (이번 검토로 승인되지 않는 것)**: 재구축 실행(`precheck` · `run` · venv · 내려받기 · pip · 설치 · emit · check · 게이트), 재봉인, 옵션 변경, 자료 복원, C4-B, `util_LFP.py` 읽기, COMSOL(사용자 안내 전 보류).

---

## ① 판정 및 차단 기준 점검

- **판정**: **`ACCEPT`** (요청서 v5와 실행기 · 하네스 코드를 실행 승인 요청의 기준으로 수용 — **실행 승인 아님**). 차단 지적 `0`건 · 조건 지적 `0`건 · 비차단 지적 `2`건(`CH-N1`, `CH-N2`).
- **차단 기준 (a)–(d) 점검**:
  - **(a) 옛 봉인과 다른 환경 채택 (fail-open)**: **충족 (차단 0)** — `S0`–`S9e` 사슬에 더해 `require_plain_repo`(숨김 표시 · 서브모듈 · 필터 차단), `status` 비교 5규칙 고정, `precheck` stdout `flush=True`, `PY_KEEP` 보강까지 모두 fail-closed.
  - **(b) 저장소 · 옛 봉인 · 옛 기록 · 승인 밖 파일 변경**: **충족 (차단 0)** — `foreign_git_env` 허용 목록(실행기 · 하네스 AST 본문/상수 완전 일치) + `Run.git` `GIT_*` 미상속 · `GIT_FLAGS` · `GIT_ENV` · `GIT_ENV_CLOSED` + `--no-replace-objects`/대체 ref·접붙임 거부 + `SSLKEYLOGFILE`·`PYTHON*` 제거 + `TMPDIR=R/tmp`로 승인 밖 파일 쓰기와 비인가 외부 프로그램 실행 경로가 닫힘 (`probe_git_facts` 34사실 · `probe_own_config` 서명 1회만 확인).
  - **(c) 옵션 · 경로의 승인 밖 변경**: **충족 (차단 0)** — `v5 §E-1` · `§E-2` · `§E-3`가 요청서 v5 · 코드/도구 6개 sha · wheel 3분류 · `D1=(A)` · `approved_target` · 단독 사용 범위 · 사람 확인 표 ①–⑥(승인 HEAD 유지) · '정상' 12조건 · push 보류를 정확히 고정.
  - **(d) 실행의 구조적 막힘**: **충족 (차단 0)** — 보호 tree `19/19` · 보호 파일 `18/18` · 원장 승인 울타리 `0`건 · `v5 §E-2` 11키/6sha 100% 일치 · `core.checkStat=minimal`/`core.trustctime=false`로 전체 `status` 51 s → 0.1 s 복원 · 컨테이너 사전 확인 일치.

---

## ② 주장(E1–E4) 평가 및 질문별 답변 (`Q24`–`Q29`)

- **주장 E1–E4**: `E1` [원자료 대조 · 수용], `E2` [원자료 대조 · 수용], `E3` [원자료 대조 · 수용], `E4` [원자료 대조 · 수용].

| 질문 | 핵심 답 | 근거 수준 |
|---|---|---|
| **Q24** | 성립한다(차단 0 · 비차단 CH-N2) — foreign_git_env 허용 목록(실행기·하네스 AST 본문·상수 완전 일치, 알려진 5이름 + GIT_CONFIG_{KEY,VALUE}_<n> + 키 2꼴)이 하네스 첫 쓰기 전·실행기 첫 git 전에 차단하고, Run.git이 상속 GIT_* 전량 제거 + GIT_FLAGS(훅·fsmonitor·사용자 attributes/ignore·log 서명확인 끔 + status 비교 5규칙) + GIT_ENV(trace2 3종 0 + GIT_NO_LAZY_FETCH=1 + GIT_ATTR_NOSYSTEM=1) + GIT_ENV_CLOSED(시스템·사용자 설정 닫음)를 고정한다. 사용자 설정을 여는 셋(config commit.gpgsign · commit-tree · update-ref)도 추적·훅·fsmonitor가 꺼져 있고 TMPDIR=R/tmp이며, 인자로 끌 수 없는 필터·textconv·서브모듈·숨김 표시는 require_plain_repo가 precheck·S0·S10 첫 status 앞에서 막아 서명 도구 밖 프로그램이나 승인 밖 파일 쓰기 경로가 닫혔다(probe_git_facts 34사실 · probe_own_config 서명 1회만 확인). | 원자료 대조 |
| **Q25** | 성립한다 — 모든 Run.git 호출에 --no-replace-objects가 고정되어 read-tree · add · diff --cached · commit-tree -p bhead · diff-tree · ls-tree · read_refs · reset · 관측이 전부 원래 객체를 보고, checks()가 precheck·S0에서 for-each-ref refs/replace/(목록 읽기 실패 포함)와 .git/info/grafts(lexists)를 거부하므로 사람이 보는 git과 실행기가 보는 원본이 일치한다. 실행 중 대체 ref나 접붙임이 생겨도 원래 부모(승인 커밋) 대비 정확히 E2만 바뀐다(R5-B2a–g · T126 · H32 · H44–H46). | 원자료 대조 |
| **Q26** | 남지 않는다 — 실행기는 Run.index_reset(맞춤 명령)과 Run.index_e2_left(관측 차이 수)를 분리해 관측에서 E2 차이 0을 본 때만 '끝남 (관측: E2 차이 0)'을 적고, 미관측·잔류·맞춤 실패·미상·rc 3·S10 쓰기 실패 모든 끝에 PUSH_HOLD와 손 확인 명령을 남긴다. 하네스는 run의 rc가 0·2 밖이거나 log_hash_missing이 있으면 바깥 기록 쓰기보다 먼저 stderr에 안내를 내고(say로 끊긴 stderr 방어), 로그 해시 누락 또는 outer_return.json 쓰기 실패 시 rc 0을 1로 바꿔 절대 정상으로 보이지 않는다(R5-IF1a–g · T121 · T122a–e · T127). | 원자료 대조 |
| **Q27** | 코드와 일치하며 CG-IF2 · CG-N1 [C] · CG-N2 [A]를 모두 닫는다 — §B의 모드별 실행기 rc 표(rc 0/1/2/3/120, R·E2 잔존 명료화 포함) · 하네스 rc 표 · commit 아래 상태 칸 6개 표 · 울타리 공백 · deadline env 범위 설명이 코드와 정확히 맞고, §E-1 단독 사용 범위(.git·설정·index·훅·속성·대체 ref·마지막 읽기 뒤 창 설명)와 §E-2 사람 확인 표(승인 §에는 ①·④직전0·⑤·계획만, ②·③·④직후1·⑥은 대화 기록 뒤 run 끝난 다음 결과 §로 이전)로 승인 커밋 HEAD를 움직이지 않고 ①–⑥ 전부를 이행할 수 있다. | 원자료 대조 |
| **Q28** | 새 문제를 만들지 않는다 — 7건 모두 fail-closed 보강이며 실행기/하네스 정합성을 깨지 않는다: ① SSLKEYLOGFILE 제거, ② user=True 셋 TMPDIR=R/tmp, ③ require_plain_repo(필터·textconv·서브모듈·index 비-H 표시를 precheck·S0·S10 첫 status 앞에서 차단 · 현재 저장소 0), ④ plumbing 훅 설명 정정, ⑤ status 비교 5규칙(checkStat=minimal·trustctime=false로 전체 status 51 s → 0.1 s 복원 + ignoreCase=false·fileMode=true·symlinks=true로 은폐 차단), ⑥ precheck JSON flush=True(쓰기 실패 시 rc 0 방지), ⑦ PY_KEEP=(PYTHONUNBUFFERED,)로 물려받은 PYTHON*/_PYTHON* 전량 제거(S1/S7/S8 외부 .pyc 쓰기 차단 · S7/S8의 PYTHONDONTWRITEBYTECODE=1 유지), 하네스 rc 1/3 손 확인 안내 확장 모두 정상 작동한다. | 원자료 대조 |
| **Q29** | ACCEPT — 요청서 v5와 실행기(d3366812…) · 하네스(6e811441…) 코드를 실행 승인 요청의 기준으로 수용한다(실행 승인 아님 · 차단 0 · 조건 0 · 비차단 2건 CH-N1 · CH-N2만 남음). | 원자료 대조 |

*(앞 회차 질문 `Q1`–`Q23`: `Q14` · `Q18` · `Q20`의 git env · 대체 객체 · 게시 범위 틈이 v5의 `CG-B1`/`CG-B2`/`CG-IF1` + 주 세션 ①–⑦ 고침으로 닫혀 이제 조건 없이 성립하며, `Q22`의 `CG-N2 [A]` 문구도 닫혔다. 나머지 질문은 지난 답 그대로다.)*

---

## ③ 지난 지적 닫힘 표 (`CG-` 및 주 세션 더한 것 ①–⑦)

| ID | 출처 · 등급 | 상태 | 근거 (원자료 대조) |
|---|---|---|---|
| **CG-B1 [C] + CG-N1 [A]** | v4 (Codex 차단 · AGY 비차단) | **닫힘** | foreign_git_env 허용 목록(run.py:377-388 · harness.py:100-111 AST 본문·상수 일치, 하네스 첫 쓰기 전·실행기 첫 git 전 거부 rc 2) + Run.git(:470-486, GIT_* 미상속 · GIT_FLAGS · GIT_ENV · GIT_ENV_CLOSED · user=True 3호출만 사용자 설정+TMPDIR=R/tmp) + require_plain_repo(:926-938) + R5-B1a–j · T119–T120 · T125 · H01–H30 · H33–H36 · H39 잡힘 + probe_git_facts(34사실 0차이) · probe_own_config(서명 1회만) |
| **CG-B2 [C]** | v4 (Codex 차단) | **닫힘** | GIT_FLAGS에 --no-replace-objects 고정(run.py:199) + checks(:968-972)에서 for-each-ref refs/replace/(읽기 실패 포함) 및 .git/info/grafts(lexists) 거부 rc 2 + R5-B2a–g · T120a · T124b · T126 · H32 · H44–H46 잡힘 |
| **CG-IF1 [C]** | v4 (Codex 보완) | **닫힘** | run.py:459-460,1788-1821,1841,1909-1947(real_index_reset · real_index_e2_left 분리 · 관측 0일 때만 '끝남' · 비정상 모든 끝에 PUSH_HOLD) + harness.py:447-465(rc 0·2 밖·log_hash_missing 시 outer_return.json 쓰기 전 say 안내 · 쓰기 실패/해시 누락 시 rc 0→1) + R5-IF1a–g · T121 · T122a–e · T127 · H48–H63 · H66–H77 잡힘 |
| **CG-IF2 [C]** | v4 (Codex 보완) | **닫힘** | v5 §E-1(:117-121) 단독 사용 범위(.git·설정·index·훅·속성·대체 ref·마지막 읽기 뒤 창) 명시 + §E-2(:155-165) 사람 확인 표(승인 § vs 대화 vs 사후 결과 § 분리 → 승인 HEAD 유지) + §E-3(:167-187) '정상' 12조건 · push 보류 반영 |
| **CG-N1 [C] · CG-N2 [A]** | v4 (Codex·AGY 비차단) | **닫힘** | v5 §B(:46-103) 모드별 실행기 rc 표(rc 1 넷째 행 'R · E2 는 남는다' 명료화 · rc 120 포함) · 하네스 rc 표 · commit 아래 상태 칸 표 · 울타리 공백 · deadline env 범위 설명 코드 대조 일치 |
| **CG-N3 [A]** | v4 (AGY 비차단) | **유지 (운용 전제)** | v5 §E-3 4–6단계에 SP₀ 부모 · 배경 명령 ≥ 2,400 s · 턴 종료 금지 · 컨테이너 재시작 시 손 확인 ①–⑤가 그대로 유지됨 (CH-N2) |
| **주 세션 더한 것 ①–⑦** | v5 (요청 전 자체 보강) | **확인 · 닫힘** | ① SSLKEYLOGFILE(run.py:183,622, R5-X1/H64-H65) · ② user=True TMPDIR=R/tmp(:480, R5-X2/H31) · ③ require_plain_repo(:926-938,967,1856, R5-X3–X6/H40-H43·H47·H80-H85) · ④ 훅 설명 정정(:62-63,1586-1587) · ⑤ status 비교 5규칙(:202-203, R5-X7/H37-H38·H86-H88) · ⑥ precheck JSON flush=True(:1993, R5-X8/H89) · ⑦ PY_KEEP=(PYTHONUNBUFFERED,)(:182,621, R5-X9/M20·H90-H93) 모두 원자료·변이 검증 일치 |

---

## ④ 새 지적 목록 (`CH-` 접두사)

- **차단 (`CH-B*`)**: 없음 (`0`건)
- **조건 (`CH-IF*`)**: 없음 (`0`건)

### 비차단 (`CH-N1`–`CH-N2`)

#### `CH-N1` [비차단] v5 근거 폴더 run_logged.py의 meta 파일에 끝 시점 HEAD 줄(repo_head_end) 미기록 (v5 §C · README 문구와 미세 차이)
- **근거 위치**: `docs/REIL_C4_ENV_REBUILD_REQUEST_v5_20261222.md:122; evidence/reil_c4_env_rebuild_selftest_v5_20261222/README.txt:9; evidence/reil_c4_env_rebuild_selftest_v5_20261222/run_logged.py:72-77`
- **차단 여부**: 비차단 (`ACCEPT` 유지 · 코드/v5 수정 불필요)
- **내용 (원자료 대조)**: 원자료 대조 — v5 §C:122와 README.txt:9는 기록마다 meta에 '시작 · 끝의 HEAD · .git/index sha256 · status 줄 수 · 두 코드 파일의 sha (시작 = 끝)'를 적었다고 서술하나, 실제 run_logged.py:72-77은 시작 repo_head(d867abdd…)만 적고 끝 시점에는 repo_end(.git/index sha256 · git status 줄 수)와 repo_code_same만 적으며 repo_head_end 줄은 생략되어 있다. 다만 9개 기록 전부 시작 repo_head가 동일한 d867abdd…이고 .git/index(eee96473…) · status 줄 0 · repo_code_same이 전후 일치하며 git 이력상 다음 커밋이 2분 뒤 요청 커밋 8857ebcd이므로 실질적 저장소 불변성에는 이상이 없다.
- **고칠 것**: v5 문서·코드를 고칠 필요는 없다. 향후 다음 세대 기록 틀(run_logged.py) 재사용 시 끝 시점 repo_head_end 줄을 함께 적거나 설명 문구를 실제 필드와 맞춘다.
- **확인 방법**: 다음 세대 run_logged.py와 생성된 .meta.txt에서 시작/끝 HEAD 필드 일치로 확인한다.

#### `CH-N2` [비차단] 실행 전 사람 확인 항목(§E-3 4단계) 및 외부 운용 전제(user=True 서명 설정 · 단독 사용 · 배경 명령 ≥ 2,400 s · push 보류) 이행 확인
- **근거 위치**: `docs/REIL_C4_ENV_REBUILD_REQUEST_v5_20261222.md:125-134,173-187; scripts/reil_c4_env_rebuild_run.py:470-486`
- **차단 여부**: 비차단 (`ACCEPT` 유지 · 코드/v5 수정 불필요)
- **내용 (원자료 대조)**: 원자료 대조 — Run.git의 user=True 3호출(config commit.gpgsign · commit-tree · update-ref)은 서명과 reflog 이름을 위해 시스템·사용자 설정을 열며(trace2·hooks·fsmonitor는 차단됨), §C에서 밝힌 전제(git 2.43.0 판 확인 · LD_* 없음 · degradation-degeneracy/tools/__pycache__ 없음 · 작업트리 깨끗 · HEAD=승인 커밋=origin · .git/index.lock 없음 · 단독 사용 · 배경 명령 ≥ 2,400 s · 컨테이너 재시작/비정상 시 push 보류 및 손 확인 ①–⑤)는 도구 밖 사람 확인 몫이다.
- **고칠 것**: 실행 승인 요청 및 실행 시 §E-2 사람 확인 표(승인 § / 대화 / 사후 결과 § 분리)와 §E-3 1–7단계 절차를 그대로 준수한다.
- **확인 방법**: 승인 커밋 기록(울타리 0→1 · HEAD 고정), precheck 직전 사람 확인 기록, 2a 실행 보고서(§E-3 6단계 '정상' 조건 전수 대조)로 확인한다.

---

## ⑤ 미확인 · 미실행 범위 (`NOT_RUN` / `NOT_EVALUATED`)

- S9a–S9e에서 실제 도구(K · Pf · G)와 S9e를 실제 재구축 venv에 실행한 결과 (실행 전 — NOT_RUN)
- 실제 PyPI(pypi.org · files.pythonhosted.org) 도달 가능 여부 및 동일 28+4 wheel 제공 여부 (네트워크 금지 — NOT_RUN)
- 새 컨테이너 샌드박스에서 옛 경로 SP₀ 생성 허용 · 세션 중 하네스 정리 여부 · 실제 34 RECORD 및 11 봉인 파일 바이트 재현 · CPU 차이 무영향 · 운영 시작 지연 δ 실측 (실행 전 — NOT_RUN)
- 시스템 속성 파일(/etc/gitattributes) · 시스템 설정 닫기의 실제 OS 수준 효과 및 1저자 실제 서명 도구 동작 (정적 검토 — NOT_RUN; probe_git_facts 기록만 대조)
- 실자료(LFP_Data.xlsx) · util_LFP.py(사본 포함) · COMSOL 계산 (개봉/실행 금지 및 보류 — NOT_EVALUATED)

세부 정량 대조 표는 `evidence/REBUILD_V5_CROSSCHECK.md`, 전체 파일 · 트리 해시 및 재계수 JSON은 `evidence/TARGET_IDENTITIES.json`에 수록했다.
