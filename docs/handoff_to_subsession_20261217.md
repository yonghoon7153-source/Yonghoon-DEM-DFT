# 본 세션 (stoic) → 서브 세션 (pqwtv8) 인계 (2026-12-17 새벽 · 1저자 12-16 *"오늘 새벽 push 끝나고 나서 서브 브랜치로 다시 가야될듯. 관련해서 평소처럼 잘 이전할 수 있게 프롬프트 준비해놔용"*)

> **한 줄**: 오늘 새벽 밤 게이트 (02:47 KST) 가 본 가지 `claude/stoic-knuth-NObVQ` 를 백업 끝으로 올린 뒤, 작업 가지를 서브 세션 가지 `claude/sdcp-dem-manuscript-si-pqwtv8` 로 넘긴다.  pqwtv8 끝 `94898c0de` 는 지금 본 가지 끝의 조상이다 (12-16 확인) → 서브 세션은 **fast-forward 만** 한다.
> **시작 조건 (1저자 12-16 *"그럼 조수까지 다 끝내고서 하자 ㅇㅇ"*)** = 본 세션이 조수 둘 (Wave 1H v0.7 · 코팅 r3 도구 v2) 을 반입하고 백업에 올린 뒤 — 12-16 밤에 끝남 (§6).  밤 게이트는 그때까지 백업에 있던 것을 본 가지에 올린다.
> 서브 세션은 백업 끝의 이 문서를 읽는다.

## 0. 붙여 넣을 프롬프트 (서브 세션 첫 메시지)

```
본 세션 (stoic) 이 하던 일을 넘겨받는다 (1저자 12-16 "오늘 새벽 push 끝나고 나서 서브 브랜치로 다시 가야될듯 · 평소처럼 잘 이전할 수 있게").
1. git fetch origin claude/stoic-knuth-NObVQ claude/stoic-knuth-NObVQ-backup claude/sdcp-dem-manuscript-si-pqwtv8 claude/friendly-meitner-lldvar claude/rint2-seal-20261118
   → origin backup 끝 트리에 docs/handoff_to_subsession_20261217.md 가 있는지, origin pqwtv8 끝 (94898c0de) 과 origin stoic 끝이 둘 다 origin backup 끝의 조상인지 확인 (아니면 아무것도 하지 말고 보고)
   → origin stoic 끝 = origin backup 끝 이면 밤 게이트가 올린 것 (정상). 다르면 그 문서 §6 의 "본 세션 마지막 커밋" 과 origin backup 끝이 같은지 확인 (다르면 보고)
   → pqwtv8 에서 git merge --ff-only origin/claude/stoic-knuth-NObVQ-backup → pqwtv8 에 push (force · rebase · merge 커밋 없음)
   → stoic · backup 은 복귀 때까지 쓰지 않는다 (동결) · 봉인 가지 claude/rint2-seal-20261118 = push 금지 그대로
2. 밤 게이트 예약 작업 (매일 02:47 KST · 본 세션에 묶임 · list_triggers 로 이름을 보고 찾음) = 오늘 새벽 실행이 끝났으면 끈다 (enabled=false) — 동결한 본 가지를 움직이지 않게 · 복귀 때 다시 켠다
3. 재시작 대비: python3 -m pip install -r webapp/requirements.txt "pandas==2.3.3" "scipy==1.17.1" pytz (데비안 blinker 가 막으면 그 하나만 --ignore-installed blinker · SELF-233) · bash scripts/setup_kgy_py38.sh
4. 커밋마다 빠른 점검 넷 (check_fingerprint_pins · check_doc_refs --quiet · check_review_findings · --ban-sweep) → pqwtv8 에 바로 push (작업 가지 = 백업 역할) · 게이트 = 212 단계 세 조각 (CHECK_ALL_RANGE=1-148 · 149-162 · 163-212 · 먼저 CHECK_ALL_LIST=1 로 212 확인 · run_in_background + timeout 7200000) · 첫날 한 번 · 복귀 전 마지막 커밋에서 세 조각 실패 0
5. docs/handoff_to_subsession_20261217.md 를 끝까지 읽는다 — §3 진행 중인 일 (ep04 등록 · W1H v0.7 · 코팅 r3 도구 v2 · 반박 대기) · §4 규칙 · §5 1저자 대기 · §6 마지막 상태
6. 규칙 = CLAUDE.md (★ 12-16 반박 = Codex 한 창 · agy 토큰 소진) · relay 스킬 · 이 문서 §4. 새 SELF 번호 = 247 부터 (246 = 12-16 본 세션이 씀)
7. 1저자가 이 메시지와 함께 올리는 W1H v0.7 파일 일곱 (Codex 프롬프트 W1H-V07-RECHECK-1216_prompt.md 하나 + CPU 블록 README_w1h_v07_block.txt · w1h_v07_block_1_prepare.txt … w1h_v07_block_5_collect.txt 여섯) 을 이 가지에 넣는다 (1저자 12-16 "인계할때 이거 저쪽 브랜치에 먹여달라고"):
   → 리포 밖 새 폴더에 받고 sha256 을 이 문서 §6 의 값과 대조 (하나라도 다르면 넣지 말고 보고)
   → 공개 리포이므로 주소 · 포트 · 계정 · 노드 이름 · 홈 경로 글자 (리터럴) 가 없는지 grep 으로 한 번 더 확인 ($HOME 변수는 괜찮다)
   → docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v07_fix_evidence_20261216/server_block/ 에 바이트 그대로 넣고 그 폴더 README.md 에 한 줄 (무엇 · sha256 · 붙이는 순서 1 → 2 → 3 · 4 = Codex GO 뒤 · 5 = 평가 뒤 · 블록 3 은 잡 상태를 다시 확인) → 빠른 점검 → 커밋 → pqwtv8 push
   → 블록을 계산 서버에 붙이는 것은 1저자 (서브 세션은 붙인 결과 · Codex 판정 ZIP 을 받아 이어감)
```

## 1. 가지 지도

| 가지 | 지금 | 규칙 |
|---|---|---|
| `claude/stoic-knuth-NObVQ` (본 · stoic) | 오늘 새벽 밤 게이트가 백업 끝으로 올림 (실패면 그 전 끝에서 멈춤) | 인계 뒤 동결 · 복귀 때 서브 끝으로 fast-forward |
| `claude/stoic-knuth-NObVQ-backup` | 이 인계 커밋 (+ §6 의 본 세션 마지막 커밋) 에서 멈춤 | 서브 세션은 읽기만 |
| `claude/sdcp-dem-manuscript-si-pqwtv8` (서브 작업 가지) | `94898c0de` (12-14 복귀 때 끝) | 시작 때 백업 끝으로 fast-forward · 한 줄 이력 |
| `claude/rint2-seal-20261118` (봉인) | 그대로 | push 금지 |
| `claude/friendly-meitner-lldvar` (litdb 정본 · DFT 쪽) | 그대로 | litdb 카드만 |

- 본 세션 컨테이너의 조수 작업 트리 · 가지 (`.claude/worktrees/agent-*`) 와 스크래치는 **넘어가지 않는다** — 서브 세션에 필요한 것은 모두 백업 끝에 있다 (§6 표가 무엇이 들어왔는지 적는다).

## 2. 본 세션이 한 일 (12-15 ~ 12-16 · 자세한 줄 = 진행 기록 `docs/session_20260923_progress.md` 12-15 · 12-16)

| 트랙 | 한 일 | 근거 |
|---|---|---|
| AVI ep04 | S9c 두 창 (Codex HOLD · agy 조건부 GO) → 두 문장 고침 r6 · 독립 S4 재리뷰 · 다시 녹음 · 렌더 · S9b r6 → 1저자 승인 ① · ② → 공개판 꾸러미 · 웹앱 화면 확인 | `docs/avi/ep04_mpm/DECISIONS.md` 12-16 줄 · `docs/avi/ep04_mpm/review/external_review_compare_r5.md` · `docs/avi/ep04_mpm/review/s10_public_r6.md` · `docs/avi/ep04_mpm/review/final_flow_review_r6.md` |
| Wave 1H | v0.5 · v0.6 (시험 먼저) · V05 · V06 두 창 반입 · 처분 HOLD (Codex P1 `W1HJC-P101`) · 1저자 v0.7 비준 | `docs/reviews/rebuttal_w1h_v06_disposition_20261216.md` |
| 코팅 r3 | 등록 v0.3 · v0.4 (두 창 GO · 비준) · 도구 (시험 먼저) · 도구 재확인 두 창 (HOLD · 묶음 20) · 1저자 v2 비준 | `docs/reviews/rebuttal_compare_coat3b0r3_tool_20261216.md` · `docs/reviews/coating_stage3b0_r3_tool_v2_plan_20261216.md` |
| CLAUDE.md | 블록 B 19 절 보관 (원문 그대로) · 1,592 줄 · 반박 편성 바뀜 (Codex 한 창) | `docs/claude_md_archive/` · CLAUDE.md 머리 반박 편성 줄 |

## 3. 진행 중인 일 (넘겨받을 것)

| 일 | 지금 | 다음 |
|---|---|---|
| **ep04 웹앱 등록** (#16) | 승인 ① = r6 MP4 sha256 `31e8112166e6…` · 승인 ② = 공개 지시 · 공개판 꾸러미 `ep04_mpm.zip` sha256 `4663e135c588…` (리포 밖 · 1저자에게 드림) · 1저자가 연구실 PC 의 웹앱 코드 트리 (`~/dem-web`) 에서 등록 명령을 돌리는 중 (12-16 밤 · 꾸러미 내려받기 전) | 등록 결과 ("등록 ep04_mpm — 공개판 · 파일 6 개") · `/videos` 화면 확인 → 닫음 · S9b r6 P3 둘 = 권고 '그대로' (1저자 따로 답 없음) · 다음 주간보고에 한 줄 정정 권고 (12-07 초안 "3D는 입자마다 속도장" ↔ 실제 12 장 · 처음 이웃만 구분) |
| **Wave 1H v0.7** | ✅ 반입 (`2bb61c9b1` · `a1bb22b0c` · `eec6b6ffe` · `1b2c82fd8` · 원장 `5b0a0ba95`) · Codex 프롬프트 (리뷰 핀 `5b0a0ba95`) 와 CPU 블록 (리포 밖) 을 1저자에게 드림 · 1저자 12-16 *"권고대로해"* = FIX-1–5 (시험 먼저) · Codex 한 창 좁은 재확인 W1H-V07-RECHECK-1216 · CPU 재실행 블록 (CPU 단계 넷 · 새 폴더 `post_v07/` · 평가 없음) 을 같이 드림 · 평가 = Codex GO 뒤 · 14c 결과 열람 = Codex GO + 재실행 뒤 (§8-A) | §6 에 반입 여부 · 계산 서버 큐 (12-16 22:19 KST · 1저자 sacct): 412123 `w1h_h1` COMPLETED 0:0 · 412124 `w1h_h2` RUNNING · 412125 · 412126 `w1h_r101` · `r202` COMPLETED (발사 때 판 · A-7 대로 채택 안 함) · 412127 · 412128 · 412129 (`t16` ×2 · `eval`) = 보류 (release 하지 않음 · v0.7 블록이 확인 뒤 정리) |
| **코팅 r3 도구 v2** | ✅ 반입 (`aff3ce08d` · `8c52c88a8` · `5e49b91a4` · `dc7c6889d` · `5aac9da4a` · 원장 `c778f7a5c` · 변이 128/128 · 계획과 다르게 한 곳 7 = 실행 폴더 README §12-8) · 1저자 12-16 Q1–Q6 권고대로 (s404 그대로 · v2 부터 시험 s404 적분 0 · R3T 20 한 판 · R3T-P205 P1 · 등록 개정 없음 · 잠긴 코어 15 · 아홉 팔 환경 교체 최소 구현) | §6 에 반입 여부 → 독립 사전 공격 (diff 만) → Codex 한 창 요청서 · 프롬프트 → 발사 = r2 HOLD 봉인 뒤 |
| 반박 대기 | FIX3-RECHECK-1215 (Codex 만이면 충분) · 요청문 3 회신 .docx (REQ03B-DOC 두 판정 ZIP 을 1저자가 다시 올려야 함) | 받으면 반입 · 대조 (한 창이면 처분표) |
| 보류 목록 (12-09) | 그대로 — 언로딩 G2c′ · 피복 설계 구현 · LHS v1.3 · 50kg D0.7 · 이종기술 D3 | 다시 여는 조건 = CLAUDE.md 머리 12-09 줄 |
| 계산 서버 QE 사슬 (`gbrlx*`) | 402147 FAILED (2 단계 미수렴 · RC=4) · 412183 도는 중 | **DFT 쪽 가지 (friendly-meitner) 의 일** — 이 세션 소관 아님 · 그 세션에 넘김 |

## 4. 규칙 (짧게 — 정본 = CLAUDE.md)

- 반박 = **Codex 한 창** (1저자 12-16 · agy 토큰 소진 · 이미 보낸 요청의 agy 몫이 오면 반입 · Antigravity 표지 · agy 닫힘 = claimed_fixed 유지).
- 열지 않을 것 (검색 명령 안에서 빼기): Rint σ `verdict_results.json` · W_ad 23 런 ③ 판정 · `docs/data/req03_trackb_pellet_20261207/` · `docs/reviews/w_ad_req04_order_estimate_20261208.md` · `docs/reviews/coating_mpm_cluster_stage2b_20261203/results*` · Wave 1H 14c 결과 (`out_w1h/*.json` · `post/t16_w1h_*` · `post/eval_w1h.json` · 평가 출력 · watch 판정 · 세부 기록).
- 주소 · 포트 · 계정 · 홈 경로 = 채팅만 (리포 공개) · 수영 트랙 문서는 서버 별칭 없이 "계산 서버 CPU 큐" · 리포에 사람 이름 · 메일 · 미공개 값 · 원고 문장 · 모델 이름 금지.
- 조수 지시서: `GIT_DIR` · `GIT_WORK_TREE` · `GIT_INDEX_FILE` export · 앞붙임 금지 (SELF-169) · `--ban-sweep` · `check_all.sh` 는 조수가 돌리지 않음 · 원장 · 진행 기록 · CLAUDE.md = 세션만.
- 조수 커밋을 옮기면 (cherry-pick) 문서 안의 조수 sha 를 본 가지 sha 로 바꾸고 `check_doc_refs` 로 확인.

## 5. 1저자 대기 (답이 오면 이어서)

- ep04: 등록 결과 · `/videos` 화면.
- Wave 1H: v0.7 이 나오면 Codex 프롬프트 (리뷰 핀) + CPU 블록 → 1저자가 보냄 · 붙여 넣음.
- 코팅 r3: v2 → 사전 공격 뒤 Codex 프롬프트.
- 반박 ZIP 둘 (FIX3-RECHECK-1215 · REQ03B-DOC 재업로드).

## 6. 마지막 상태 (12-16 밤 · 조수 둘 반입 끝)

| 항목 | 값 |
|---|---|
| 본 세션 마지막 커밋 | 이 문서를 고친 커밋 (백업 가지 끝 · 서브 세션이 fetch 로 확인) |
| W1H v0.7 | 반입 끝 · 다음 = 1저자가 Codex 에 W1H-V07-RECHECK-1216 을 보냄 · CPU 블록 1–3 을 계산 서버에 붙임 (블록 4 평가 = Codex GO 뒤) → Codex ZIP 반입 (서브 세션) |
| 코팅 r3 도구 v2 | 반입 끝 · 다음 = 독립 사전 공격 (diff 만 · 보장마다 작은 반례 · 서브 세션이 조수로) → Codex 한 창 요청서 + 프롬프트 → 발사 = r2 HOLD 봉인 뒤 |
| ep04 | 1저자 등록 대기 (꾸러미 내려받는 중) |
| W1H CPU 블록 (리포 밖 · 1저자 보관 · 본 세션 컨테이너에만 원본) | README_w1h_v07_block.txt `29762017710a6c77…` · w1h_v07_block_1_prepare.txt `dc55f2dcec22db9a…` · w1h_v07_block_2_check.txt `b7593795366c8385…` · w1h_v07_block_3_submit_cpu.txt `079114cfd986b8f2…` · w1h_v07_block_4_eval_after_go.txt `64c6d1aeb6c9c3c9…` · w1h_v07_block_5_collect.txt `709dcaf149224333…` · 붙이는 순서 1 → 2 → 3 (블록 3 이 잡 상태를 다시 확인 · 412124 끝남 · 보류 잡 취소됨 = 허용 차이) · 4 = Codex GO 뒤 · 5 = 평가 뒤 · 파일을 잃으면 v07 증거 README 와 이 sha256 으로 다시 만든 것을 대조 |
| W1H Codex 프롬프트 파일 (리포 밖 · 1저자 보관) | W1H-V07-RECHECK-1216_prompt.md `8cd76da571563fa8…` (리뷰 핀 5b0a0ba95) |
| 원장 | SELF 최댓값 246 (다음 247) |
