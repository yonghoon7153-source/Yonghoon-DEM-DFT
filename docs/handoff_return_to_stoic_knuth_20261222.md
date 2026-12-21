# 서브 세션 (pqwtv8) → 본 세션 (stoic) 복귀 인계 (2026-12-22 · 1저자 12-22 00:2x KST *"그리고 반박 관련해서 3건 다 보냈고 이제 원래 브랜치로 돌아가야돼서 잘 push하고 반박관련해서 원래 브랜치로 돌아가서 받을 수 있게 자세하고 빠짐없이 인계하고 충돌없이 머지되게 해줘요."*)

> **한 줄**: 12-17 아침부터 이 서브 세션이 쥔 작업 가지 `claude/sdcp-dem-manuscript-si-pqwtv8` 를 본 세션 (stoic) 에 돌려준다.  본 가지와 백업 가지의 끝은 둘 다 `d4c18ecea` (12-17 동결 · 이 서브 세션 동안 움직이지 않음 · push 때마다 `git ls-remote` 로 확인) 이고 작업 가지 끝의 조상이다 (merge 커밋 0) → 본 세션은 **fast-forward 만** 한다 (merge · rebase · force 없음 → 충돌이 생길 자리가 없다).
> **반박 셋 = 발송 끝** (1저자 12-22 00:2x · 위 원문) — 세 요청 × 두 창 (Codex · agy) = **판정 ZIP 여섯**을 본 세션이 받는다.  받는 법 전부 = §5.
> **게이트**: 서브 세션은 이 문서를 담은 커밋 (작업 가지 끝) 을 빠른 점검 · 금지 문구 검사 (철회값 누수 없음) 뒤 push 하고, 같은 끝에서 214 단계 세 조각 (1-148 · 149-162 · 163-214) 실패 0 을 확인한 **뒤에만** 아래 §0 프롬프트를 1저자에게 드린다 (결과 = 그 보고 · 진행 기록).  한 조각이라도 실패하면 고쳐 새 끝에서 세 조각을 다시 돌리고 그 끝으로 드린다 → 1저자가 프롬프트를 받았으면 그 끝은 게이트를 지났다 · 본 세션이 다시 돌릴 필요 없다.
> **v6 표지**: 1저자 12-22 00:2x *"권고대로"* = 펠릿 등록 v6 §11-6 Q1–Q4 모두 권고 — v6 의 그 머리 줄 끝에만 표지를 붙였다 (줄 번호 그대로 · 본문 무변경).  두 창이 읽는 판 = 리뷰 핀 `733e1ea63` 의 v6 (표지 전) 이고, 핀 뒤 v6 에서 바뀐 것은 이 한 줄뿐이다.

## 0. 붙여 넣을 프롬프트 (본 세션 첫 메시지)

```
서브 세션 (pqwtv8) 이 하던 일을 돌려준다 (1저자 12-22 "이제 원래 브랜치로 돌아가야돼서 잘 push하고 반박관련해서 원래 브랜치로 돌아가서 받을 수 있게 자세하고 빠짐없이 인계하고 충돌없이 머지되게 해줘요"). stoic · backup 끝 d4c18ecea5d0686a98f5a69624c55d27a3ae3bbc (12-17 동결 · 둘 다 같음) 은 작업 가지 끝의 조상이라 fast-forward 만 한다.
1. git fetch origin claude/stoic-knuth-NObVQ claude/stoic-knuth-NObVQ-backup claude/sdcp-dem-manuscript-si-pqwtv8 claude/friendly-meitner-lldvar claude/rint2-seal-20261118
   → origin stoic = origin backup = d4c18ecea5d0686a98f5a69624c55d27a3ae3bbc 인지 확인 (다르면 아무것도 하지 말고 보고)
   → origin pqwtv8 끝 트리에 docs/handoff_return_to_stoic_knuth_20261222.md 가 있는지 (git cat-file -e origin/claude/sdcp-dem-manuscript-si-pqwtv8:docs/handoff_return_to_stoic_knuth_20261222.md) · git merge-base --is-ancestor d4c18ecea5d0686a98f5a69624c55d27a3ae3bbc origin/claude/sdcp-dem-manuscript-si-pqwtv8 이 참인지 확인 (아니면 아무것도 하지 말고 보고)
   → 로컬에 claude/stoic-knuth-NObVQ 가 있으면 push 안 한 커밋이 없는지 확인: git log --oneline origin/claude/stoic-knuth-NObVQ..claude/stoic-knuth-NObVQ 가 빈 출력이어야 한다 (있으면 멈추고 git bundle 로 묶어 1저자에게 드린 뒤 보고)
   → git checkout claude/stoic-knuth-NObVQ (로컬에 없으면 git checkout -b claude/stoic-knuth-NObVQ origin/claude/stoic-knuth-NObVQ) → git merge --ff-only origin/claude/sdcp-dem-manuscript-si-pqwtv8 → git push origin claude/stoic-knuth-NObVQ (force 없음) → git push origin claude/stoic-knuth-NObVQ:claude/stoic-knuth-NObVQ-backup (fast-forward · force 없음)
   → push 뒤 git ls-remote 로 stoic = backup = pqwtv8 끝 · 봉인 가지 = 29643188524f4fe31f81db5eb252edaa8cbbef7c 그대로인지 확인
   → 게이트 = 서브 세션이 pqwtv8 끝에서 214 단계 세 조각 실패 0 (+ 금지 문구 검사) 을 확인한 뒤에만 이 프롬프트를 1저자에게 드렸다 · 다시 불필요
   → 봉인 가지 claude/rint2-seal-20261118 = push 금지 그대로.
2. 재시작 대비: python3 -m pip install -r webapp/requirements.txt "pandas==2.3.3" "scipy==1.17.1" pytz (데비안 blinker 가 막으면 그 하나만 --ignore-installed blinker · SELF-233) · bash scripts/setup_kgy_py38.sh
3. 밤 게이트 예약 작업 (매일 02:47 KST · 본 세션에 묶임) — 12-17 서브 세션의 list_triggers · CronList 어디에도 없어 끄지 못했다 (진행 기록 12-17 09:25 줄 · 백업이 동결이라 돌아도 올릴 것이 없었다 [추정]). 본 세션에서 list_triggers 로 이름을 보고 찾아 켜져 있는지 본다 — stoic · backup 이 같은 끝이 된 뒤에만 켜 둔다 · 못 찾으면 1저자에게 알린다. 그 뒤 A안 (12-01) 그대로: 커밋 → backup push · 본 가지 = 밤 게이트.
4. docs/handoff_return_to_stoic_knuth_20261222.md 를 끝까지 읽는다. 첫 일 = (가) 반박 셋의 판정 ZIP 여섯 반입 (§5 · 1저자가 올리면 · 같은 요청의 두 창을 함께 · W1HFD 는 결과 눈가림 지킴) (나) 믹서 D3 R1_B3 끝 → endcheck · collect · 가져오기 명령 (§6-2 · 한도 12-24 19:13 KST) → 회수 반입 → 실험 승인 요청 붙일 글 (세션 몫 · SELF-254) (다) 판정 뒤 = 펠릿 v6 봉인 (1저자 날짜 + 말) → F0 · 진단 Q1–Q12 → 등록 GO → 도구 (시험 먼저) → 도구 두 창 → 실행 GO · 코팅 r3 다음 = 1저자. §6-1 = 주간보고 정정 끝 (1저자 12-22) · 요청자 정오는 다음 회신 초안에 세션이 넣는다 (다시 묻지 않는다).
5. 규칙 = CLAUDE.md (★ 12-21 반박 두 창 · ★ W_ad 요청문 03 · 04 목적 = 12-21 1저자 정정 정본 · ★ 보고 규칙 12-09 + 12-21 SELF-250 · 251 · 254) · relay 스킬 · 이 문서 §4. 새 SELF 번호 = 259 부터 (258 = 12-21 서브 세션이 씀). 게이트 = 214 단계 세 조각 (1-148 · 149-162 · 163-214).
```

## 1. 이 서브 세션이 한 일 (12-17 아침 ~ 12-22 새벽)

작업 가지 = `d4c18ecea` 위 커밋 161 (merge 0) · 진행 기록 `docs/session_20260923_progress.md` 의 12-17 09:25 줄 ~ 12-22 줄 (1881–1963 행).

| 날짜 | 일 | 근거 |
|---|---|---|
| 12-17 | 인계 수령 (fast-forward 177) · 첫날 게이트 · W1H v0.7 서버 블록 · Codex 판정 · v0.8 · 블록 4 · 5 회수 · 봉인 (기계 `SCIENTIFIC_HOLD` · 수송 `GO` · 원인 = s202 `Δf_AM` 0.0581 > 0.05) · Codex 봉인 반박 (판독 GO · 원본 TGZ 공개 반출 HOLD = `HSEAL-P101`) · 코팅 r3 도구 v2.1 → v2.3 · Codex 한 창 요청 | 진행 기록 12-17 줄 · `docs/data/suyoung_3d_wave1h_12c14c_20261217/README.md` |
| 12-18 | W1H 두 질문 권고대로 (Q1 문구 · Q2 멈춤) · 코팅 Codex v2.3 판정 = HOLD · v2.4 계획 · 비준 | 진행 기록 12-18 줄 |
| 12-21 오전 | 조수 재개 · 반박 두 창 복귀 (agy) · 주간보고 12-21 · 멈춘 트랙 점검 · 펠릿 v3 · 수영 탈압 단면 계획 · 믹서 길 1 + 4 (보류 이종기술 D3 다시 엶) · 요청문 3 회신 '대기' 정정 (`SELF-251`) · ep04 닫힘 | 진행 기록 12-21 06:35 – 12-21 12:00 줄 |
| 12-21 낮 | 믹서 D3 탐색 팔 초안 v2 → v3 · 관문 G2–G7 · 코팅 v2.4 → v2.5 · Codex MGN-V2 GO · 믹서 공백 문서 v3 (`be474d57e`) · 요청문 3 회신 v2 = 닫음 · 펠릿 v4 · agy REQ04P-V3 반입 | 진행 기록 12-21 12:25 – 17:1x 줄 |
| 12-21 저녁 | 믹서 D3 R1_B3 발사 묶음 → 1저자 제출 (job 435177 U · 435178 C · 한도 72 h) · 수영 3D 탈압 단면 잡 435128 PASS · 마지막 그림 (랩 글꼴) · 코팅 v2.6 · 세미나 MPM 쪽 대조 · 1저자 *"ㅇㅇ ㄱㄱ 관련해서 답답하더라도 확실하게 무결성을 얻고 1 track 가압 simulation 만들어보자"* → s202 진단 등록 v0 → 사전 공격 → v1 · 두 창 요청 | 진행 기록 12-21 17:4x – 22:xx 줄 · `docs/reviews/mixer_d3_exploration_arm_launch_20261221/LAUNCH.md` · `docs/data/suyoung_3d_unload_section_20261221/README.md` |
| 12-21 밤 | W_ad 목적 정정 (1저자 원문 · `SELF-255`) · 펠릿 v5 = 이력 전용 → v6 (주 팔 = a_b = a_c · 주 산출 = 약한 입계 분포) · 기록 문장 셋 한정 (`SELF-256`) · `R04VC-*` 원장 따라잡기 (`SELF-258`) · 두 창 요청 | 진행 기록 12-21 20:4x · 23:2x 줄 · `docs/reviews/w_ad_purpose_correction_20261221.md` |
| 12-22 새벽 | v6 Q1–Q4 권고대로 (표지) · 반박 셋 발송 끝 · D3 중간 화면 기록 · 조수 작업 트리 25 · 임시 로컬 가지 23 정리 (커밋은 모두 반입됨 확인) · 이 문서 · 게이트 · push | 진행 기록 12-22 줄 |

## 2. 가지

| 가지 | 지금 끝 | 할 일 |
|---|---|---|
| `claude/stoic-knuth-NObVQ` (본) | `d4c18ecea` (12-17 동결) | pqwtv8 끝으로 fast-forward |
| `claude/stoic-knuth-NObVQ-backup` | `d4c18ecea` | 같은 끝으로 fast-forward |
| `claude/sdcp-dem-manuscript-si-pqwtv8` (작업) | 이 문서를 담은 커밋 | 본 세션이 받은 뒤 이 서브 세션은 쓰지 않는다 |
| `claude/rint2-seal-20261118` (봉인) | `29643188524f4fe31f81db5eb252edaa8cbbef7c` 그대로 | push 금지 |
| litdb 정본 `claude/friendly-meitner-lldvar` | 그대로 | 이 서브 세션은 쓰지 않았다 |

- 리뷰어 가지 (`codex/review-…-1221` · `agy/review-…-1221`) 는 리뷰어 쪽 로컬 가지다 — GitHub 에 올라오지 않는다 (relay · 받기만).  판정은 ZIP 으로만 들어온다.
- 서브 세션 쪽 조수 작업 트리 · 임시 가지 (`tmp/*`) 는 모두 지웠다 (깨끗 · 그 커밋은 `d4c18ecea..` 위에 cherry-pick -x 로 모두 들어옴 · 원격에 올린 적 없음).

## 3. 트랙별 지금 · 다음 (용훈 포메이션 순서 · 모두 1저자 지시 뒤)

| 트랙 | 지금 | 다음 |
|---|---|---|
| [DEM 우선] Ⓐ 언로딩 G2c′ | 보류 (12-09) 그대로 | 다시 여는 조건 = DEM 제하 상태가 납품물에 필요해질 때 |
| [DEM 우선] Ⓑ 피복 · 계면 | 보류 (12-09 · 따로 하지 않음) 그대로 | — |
| [DEM 우선] Ⓒ 코팅 3B-0 r3 도구 | v2.6 = `6f7d9692e` (기록 꼴 검사 하나 · 가벼운 127 OK · `test_39` OK · r2 11 OK · 변이 58/59 · 동결 17/17 · CHECK_OK pins=20 · 세션 재현 SAME 46) · 두 창 요청 COAT3B0R3-TOOL-V26-1221 **발송 끝** · 등록 런 0 · 서버 접속 0 | §5 반입 → 대조표 → 두 창 GO 이면 등록 런 발사 = 1저자 결정 (실행 순서 = `docs/reviews/coating_stage3b0_r3_run_20261216/README.md` §5) · HOLD 이면 고침 계획 → v2.7 |
| [DEM 우선] Ⓒ 믹서 D3 탐색 팔 R1_B3 | ibb CPU 두 잡 RUNNING (12-21 15:17 UTC 화면 · U step 1,121,213 · C 1,705,000 / 7,716,595 · 이른 `endcheck` = PAIR NOT_TERMINAL · `collect` 거부 = 설계대로) · 끝 [추정 · 선형 외삽] C ≈ 12-22 14–18 시 · U ≈ 12-23 0–6 시 KST · 한도 12-24 19:13 KST · 개발 자료 · 보정 전 탐색 (미보정) | 두 잡이 큐에서 빠지면 §6-2 명령 → 회수 묶음 업로드 → 반입 (sha256 · 위생 · 바이트 그대로) → **실험 승인 요청 붙일 글 = 세션 몫** (초안 `docs/reviews/mixer_d3_exploration_arm_prereg_draft_v3_20261221.md` §9 Q6 · `SELF-254` — 12-21 15:45 1저자 = 안 보냄 · 권고 = R1_B3 짝 결과 뒤 11-23 Q1 (같은 SE 탐침 AFM 힘 비) 과 B2 판정 한정을 넣어 세션이 다시 써서 넘긴다 · 출발 = 뼈대 `docs/reviews/mixer_precal_experiment_request_outline_20261104.md` · 합본 `docs/reviews/mixer_precal_experiment_request_combined_draft_20261104.md` · 세션이 먼저 만들어 드린다 · '끝났나요?' 로 묻지 않는다) |
| [DEM 우선] Ⓒ 믹서 원고 방향 | 길 1 + 4 (12-21 · B2 = SI 개발 자료 · 기전 절 후보 · D3 = 길 4) | 원고 · SI 쓰기 = D3 회수 뒤 1저자와 |
| [DEM 우선 (수영)] W1H 12c ↔ 14c | 봉인 · 기계 `SCIENTIFIC_HOLD` · 수송 `GO` · 12-17 Q1 문구 (3D 결과 전체 = 개발 자료) · Q2 = 멈춤 (GPU 0 · 16c · 새 시드 · 문턱 완화 없음) | 그대로 · 열린 것 §6-4 |
| [DEM 우선 (수영)] s202 `f_AM` 원인 진단 (1 track 가압 무결성) | 등록 초안 v1 (`5e5800b53` · `PAFD-01`–`19` claimed_fixed) · 두 창 요청 W1HFD-V1-1221 **발송 끝** · 결과 눈가림 · 도구 0 · 실행 0 | §5 반입 → 대조표 → 1저자 Q1–Q12 (`docs/reviews/suyoung_3d_w1h_fam_diag_20261221/preregistration_draft_v1.md` §6 · 권고 = Q1 · Q2 넣는다 · Q8 지금 안 함 · 나머지 그대로) → 등록 GO → 도구 (가칭 suyoung_3d_w1h_famdiag.py · 아직 없음 · 시험 먼저 · CPU 전용 · 등록 §5-2) → 도구 두 창 반박 → 1저자 실행 GO → CPU 실행 (팔마다 CPU 잡 + 조립 잡 · Q7 · 등록 Q9 순서) |
| [DEM 우선 (수영)] 3D 탈압 단면 | 잡 435128 PASS · 회수 · 마지막 그림 (맑은 고딕 · `fonts missing: none`) · 개발 자료 · 8c 격자 (수렴 검증 격자 12c · 14c 보다 거침) | 쓸 때 개발 자료 · 격자 표지 그대로 |
| [W_ad] 목적 (요청문 03 · 04) | 정본 = 1저자 12-21 정정 (`docs/reviews/w_ad_purpose_correction_20261221.md` §1) · `SELF-255` (P1) open | 정오 문안 §5 = 다음 요청자 회신 초안에 세션이 넣는다 (§6-1) · 닫힘 = v6 두 창 판정 뒤 |
| [W_ad] 요청문 04 펠릿 등록 v6 | 주 팔 a_b = a_c (27 런) · 비교 0.25 µm W 0.11 (9) · D2 3 · D3 1 = 첫 묶음 40 · 주 산출 = 구동압 유지 끝 (지지 상태) 약한 입계 분포 · Q1–Q4 = 권고대로 (12-22) · 두 창 요청 REQ04P-V6-1221 **발송 끝** · 결과 0 · 실행 0 | §5 반입 → 대조표 → (HOLD 면 고침 계획 → v7) → 1저자 봉인 (날짜 + 말) → F0 (기계 = v2 §10 주 기계 · 96 GB) → GO |
| [W_ad] 요청문 3 회신 | v2 = 닫음 (1저자 12-21 *"이건 이제 신경쓰지말고 그냥 닫아"*) · `R03DC-*` · `R03DA-*` claimed_fixed | 할 일 없음 · 다시 묻지 않는다 |
| 믹서 공백 문서 (MGN) | v2 = Codex GO · agy GO (Antigravity) · v3 `be474d57e` | 그대로 |
| 주간보고 | 12-21 판 (덱 = 리포 밖 · 1저자에게 드림) · ✅ 정정 끝 (12-14 7쪽 · 12-21 6쪽 · 1저자 12-22) | 다음 판 (1저자가 '주간보고 생성' 이라고 하면) = 12-21 판 틀 + 목적 정정 문구 (정정 기록 §5 의 6쪽 꼴) |
| ep04 (AVI) | 닫힘 (12-16 등록 · 12-21 확인) | — |
| LHS v1.3 · 50kg D0.7 | 보류 (12-09) 그대로 | §7 |

## 4. 지킬 것 (그대로 · 반입 때도)

- 잠긴 · 봉인 자산 0 바이트 무변경 — Stage 3A / 3B / 3B-r2 동결본 · 봉인 데이터 여섯 트리 · Wave 1F / 1G 동결 도구.
- 고정 범위 라벨 — `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · Stage 3B-0 r2 `posthoc_amendment: true` · `G3B0-R2-C1` · "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정".  문서 위생 = 금지 문구 0 · 주소 · 포트 · 계정 · 호스트 별칭 원문 · 개인 경로 · 사람 이름 · 메일 · 미출판 원고 문장 · 모델 이름 없음 (리포 공개).
- **열지 않는다** (검색 범위에서도 뺀다 · `git show` 로 다른 판에서 꺼내 보지도 않는다): `**/verdict_results.json` (Rint σ) · W_ad 23 런 ③ 판정 · 트랙 B 12-07 54 런 결과 (`docs/data/req03_trackb_pellet_20261207/` 아래 · `docs/data/req03_trackb_rerun_20261209/legacy_compare_counts.json`) · `docs/reviews/w_ad_req04_order_estimate_20261208.md` · `docs/reviews/w_ad_req03_status_20261208.md` 의 결과 행 · `docs/reviews/coating_mpm_cluster_stage2b_20261203/results*` · Wave 1H · 1G · 1F 회수 폴더 (`docs/data/suyoung_3d_wave1h_12c14c_20261217/return_420783/` 와 그 안 out · post · eval 묶음 · `docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/` · W1F 회수 폴더).  `docs/data` · `docs/reviews` 를 통째로 재귀 검색하지 않는다 (`SELF-242` · `SELF-253`).  원장 `R03DA-P102` 제목에는 트랙 B 숫자가 있다 — 인용하지 않는다.
- **결과 눈가림 (W1HFD)**: s202 진단은 등록이 봉인되고 GO 가 나기 전까지 W1H · W1G · W1F 회수 폴더를 본 세션도 열지 않는다 (리뷰어도 같은 규칙).
- **W_ad 목적 규칙 (1저자 12-21 원문)**: *"앞으로는 모든 후속 계산에 대해 이 계산이 보이드 주변의 입계 손상을 이해하고 줄이는 데 어떤 역할을 하는지 먼저 설명해라. 목적과 연결되지 않는 계산을 계속 늘리지 마라."* · *"단, 원하는 파손 결과를 얻기 위해 물성을 임의로 조정해서도 안 된다."* · *"손상을 보이려고 강도를 임의로 낮추거나, 손상이 없던 한 조건으로 방전 전체를 일반화하지 마라."* · *"반대로 보이드만 있으면 반드시 깨진다고 정해 놓지도 마라."* — 요청자 12-11 세미나의 미공개 숫자는 리포에 넣지 않는다.
- 새 생산 발사 = 1저자 명시 지시 뒤.  반박 = Codex · agy 두 창 같은 요청서 (1저자 12-21 *"그리고 agy 돌아와서 반박에 agy 써도돼"*) · agy 판정 = Antigravity 표지 (Codex verified 아님).
- ibb (`docs/ibb_gpu_20261203/README.md` §13): 주소 · 포트 · 계정은 리포에도 채팅 · 쪽지에도 쓰지 않는다 (명령 블록은 자리표시 · 1저자 화면을 옮길 때 프롬프트의 사용자@기계 · 홈 경로를 지운다) · 블록 맨 앞 `set +H` · 제출 전 `sinfo` · `squeue` · DFT 세션은 ibb 에 잡을 올리지 않는다 (12-07 · 3090 = DEM 쪽).
- 보고 규칙 (CLAUDE.md 12-09 · 12-21): 보고마다 빈 자원 (ibb · hit2 · kgy) · 반박 후보 · 보류 목록 · 비준됐으나 시작 안 한 일 · 대기 중인 반박 (대기 일수) 을 먼저 넣는다 · '1저자 대기' 항목마다 명령 · 붙일 글을 같은 보고에 · 1저자 쪽에서만 끝나는 일은 '끝났나요?' 한 줄 · 세션이 넘긴 적 없는 일은 세션 몫으로.
- 조수 지시서: `GIT_DIR` · `GIT_WORK_TREE` · `GIT_INDEX_FILE` 을 export 하거나 명령 앞에 붙이지 않는다 · 조수는 `check_all.sh` · `--ban-sweep` 을 돌리지 않는다 · 원장 · claims · 진행 기록 · CLAUDE.md · README 는 세션만 쓴다.

## 5. 반박 셋 — 받는 법 (판정 ZIP 여섯)

### 5-1. 표

| 요청 ID | 요청서 | 리뷰 핀 (요청서를 담은 커밋) | 리뷰어 가지 (리뷰어 로컬) | 판정 ZIP (1저자가 올림) | 판정문 · 증거 (반입 뒤 리포 자리) | 이 요청이 닫힘을 보는 원장 | 판정 뒤 |
|---|---|---|---|---|---|---|---|
| COAT3B0R3-TOOL-V26-1221 (코팅 r3 도구 v2.4 – v2.6) | `docs/reviews/rebuttal_coat3b0r3_tool_v26_request_20261221.md` | `721925b6617e48bd0459d6b635ce8c29b4d1dce7` | codex/review-coat3b0r3-v26-1221 · agy/review-coat3b0r3-v26-1221 | CODEX_COAT3B0R3-TOOL-V26-1221_review.zip · AGY_COAT3B0R3-TOOL-V26-1221_review.zip | 판정문 docs/reviews/codex_review_coat3b0r3_tool_v26_20261221.md · docs/reviews/agy_review_coat3b0r3_tool_v26_20261221.md · 증거 docs/reviews/codex_coat3b0r3_tool_v26_evidence_20261221/ · docs/reviews/agy_coat3b0r3_tool_v26_evidence_20261221/ (요청서 L97) | `R3V23-P101`–`P106` · `P201` · `P202` · `P301` · `Q701` · `R3R3-P201` · `P301` · `R3FX-P301` · `R3RC4-P101` · `P102` · `R3RC5-P101`–`P103` · `P301` (claimed_fixed) · 남은 칸이 옮겨 간 열린 것 `R3T-P107` · `P109` · `P110` · `R3PA-P202` · `P302` · `P304` (요청서 §0 · §2) | §3 코팅 줄 |
| W1HFD-V1-1221 (수영 s202 `f_AM` 진단 등록 v1 · **결과 눈가림**) | `docs/reviews/rebuttal_w1h_famdiag_v1_request_20261221.md` | `fc803cb2ec80d0c7d0d3777cb651d1f45c0ffd13` | codex/review-w1h-famdiag-v1-1221 · agy/review-w1h-famdiag-v1-1221 | CODEX_W1HFD-V1-1221_review.zip · AGY_W1HFD-V1-1221_review.zip | 판정문 docs/reviews/codex_review_w1h_famdiag_v1_20261221.md · docs/reviews/agy_review_w1h_famdiag_v1_20261221.md · 증거 docs/reviews/codex_w1h_famdiag_v1_evidence_20261221/ · docs/reviews/agy_w1h_famdiag_v1_evidence_20261221/ (요청서 L45) | `PAFD-01`–`19` (claimed_fixed `5e5800b53`) | §3 진단 줄 |
| REQ04P-V6-1221 (W_ad 펠릿 등록 v6 + v4 · v5 고침 좁은 재확인) | `docs/reviews/rebuttal_req04p_v6_request_20261221.md` | `733e1ea630576a3f37483ece9d594c639cc693c3` | codex/review-req04p-v6-1221 · agy/review-req04p-v6-1221 | CODEX_REQ04P-V6-1221_review.zip · AGY_REQ04P-V6-1221_review.zip | 판정문 docs/reviews/codex_review_req04p_v6_20261221.md · docs/reviews/agy_review_req04p_v6_20261221.md · 증거 docs/reviews/codex_req04p_v6_evidence_20261221/ · docs/reviews/agy_req04p_v6_evidence_20261221/ (요청서 §4) | Codex = `R04VC-P101`–`P302` (13 · claimed_fixed `8005a515f`) · agy = `R04VA-*` (9 claimed_fixed `8005a515f` · `P302` wontfix) · 두 창 = `PA4-01`–`16` (15 claimed_fixed `8005a515f` · `PA4-06` wontfix) · `SELF-255` (open · 목적 정정) · `SELF-256` · `257` · `258` · 함께 볼 옛 열린 것 `R04PC-P101` · `P102` · `P103` · `P105` · `P106` · `R04PA-P101` · `P102` · `P103` · `P105` | §3 펠릿 줄 |

- 세 요청 모두 12-21 밤 ~ 12-22 새벽 발송 (1저자) · 대기 0 일 (12-22 기준).  판정 ZIP 이 늦게 오는 창은 보고마다 대기 일수를 적는다.
- 위 판정문 · 증거 이름은 요청서가 정한 자리다 — 반입 전에는 리포에 없다 (반입 커밋이 만든다).

### 5-2. 반입 순서 (relay §3 의 4–7 · 12-14 · 12-21 선례 그대로)

1. **두 ZIP 을 함께** — 같은 요청의 Codex · agy 를 한 번에 반입한다.  한쪽이 오래 늦으면 먼저 온 쪽만 '한쪽만' 표지로 정리하고 나머지는 온 뒤 덧붙인다 (relay §3-5).
2. **리포 밖 빈 폴더에 푼다** — 받은 ZIP 은 믿지 않는 자료다: 요청마다 새 빈 폴더 (`mktemp -d`) · `python3 -I -m zipfile -e <ZIP> <폴더>/x` · 그 폴더 안에서 스크립트를 실행하지 않는다.
3. **sha256** — ZIP 자체의 sha256 을 진행 기록에 적고, 안의 `SHA256SUMS` 를 `sha256sum -c` 로 대조 (몇 / 몇).
4. **바탕 확인** — 패치 (또는 bundle) 의 바탕이 위 리뷰 핀인지 본다 (패치 머리 · 쪽지의 base 칸).  다르면 멈추고 보고.
5. **`git am`** — 작업 끝 (본 가지) 에 적용한다.  리뷰어 패치는 새 파일 (판정문 · 증거) 만 더하므로 충돌이 없어야 한다.  충돌 · 기존 파일 수정이 보이면 `git am --abort` 하고 보고 (리뷰어가 리포 파일을 고친 패치는 받지 않는다 · 제안은 판정문에서 읽는다).  ⚠ v6 는 리뷰 핀 뒤 §11-6 머리 줄 하나만 바뀌었다 — 리뷰어가 v6 본문을 고치는 패치를 보냈다면 그 자리 근처에서 걸릴 수 있다 (받지 않는다).
6. **stable patch-id** — ZIP 쪽 patch-id 목록과 `git patch-id --stable` 이 같은지 · 사본 (판정문 · 증거) 이 `cmp` 로 같은지.
7. **위생 훑기** — 더해지는 파일에 주소 · 포트 · 계정 · 개인 경로 · 사람 이름 · 메일 · 모델 이름이 없는지 (이름 grep).  W1HFD 는 추가로 회수 폴더 이름 (`return_420783` · `return_406783` · out_w1h · post · eval_w1h 묶음 이름) 이 증거 경로 · 판정문에 나오는지 이름으로만 본다 (내용은 열지 않는다) — 나오면 반입을 멈추고 1저자에게 보고 (눈가림 위반 여부).
8. **우리 트리에서 재현** — 판정문이 낸 재현 명령 · 산술을 리포 밖 사본에서 다시 돌려 판정값 차이를 적는다 (선례: 'SAME n · DIFF 0').  W1HFD 는 합성 · 코드 근거만 (회수 결과 없이).
9. **원장** (`docs/reviews/findings.json` · dict `{note, findings}` · `json.dumps(d, ensure_ascii=False, indent=1) + '\n'` 로 써서 바이트 왕복 유지):
   - Codex 가 닫힘이라 한 자기 범위 = `verified` (범위 한정 · 리뷰 핀 · 판정문 표 번호를 note 에).  부분 · 열림 = `open` (claimed_fixed_sha 유지 · 남은 칸을 note 에).
   - agy 판정 = 'Antigravity' 표지 · `verified` 로 올리지 않는다 (note 에 'agy 닫힘' 만).
   - 새 지적 = 새 ID (아래 5-4) · `found_by` · `opened_in` (판정문) · `external_id` (판정문의 번호) · severity.
   - 두 판정이 엇갈리면 둘 다 적고 엇갈린 칸만 1저자 Q (권고 한 줄 + 틀리면 무엇이 깨지나 한 줄).
10. **대조표** — `docs/reviews/rebuttal_compare_<주제>_<YYYYMMDD>.md` (12-14 · 12-16 선례 이름 · 항목 · Codex · agy · 일치 · 우리 재현 · 처분) · 주제 제안 = `coat3b0r3v26` · `w1hfdv1` · `req04pv6`.
11. **진행 기록 줄 · README 표지 · 고침 계획** — 처분과 다음 (Q) 을 1저자에게.  HOLD 면 고침 계획 (Q · 권고 한 줄) → 1저자 비준 → 고침 (시험 먼저) → 좁은 재확인.
12. **빠른 점검 → push** — `check_doc_refs` · `check_review_findings` · `--ban-sweep` 뒤 A안 그대로 (커밋 → backup push · 본 가지 = 밤 게이트 · 낮에 본 가지로 바로 올릴 때는 꼭 필요할 때만 · 그때는 전체 게이트 뒤).

### 5-3. 요청마다 주의

- **COAT3B0R3-TOOL-V26-1221** — 지난 회차 (COAT3B0R3-TOOL-V23-1217) 는 Codex 한 창이었다 · 이번이 첫 두 창.  두 창 GO 여도 등록 런 발사는 1저자 결정 (등록 런 0 · 서버 재현 0 인 상태로 판정이 나온다 · 서버 Python 판에서 같게 도는가 = 요청서 Q4).  `SELF-232` 는 동결본을 그대로 둔다 (3B-0 r2 봉인 뒤 다음 도구 판 · 1저자 12-14 Q3).
- **W1HFD-V1-1221** — 결과 눈가림 (§4).  두 창이 GO 여도 1저자 Q1–Q12 (등록 v1 §6 · 1저자 답 전) 가 먼저다 — 권고 = Q1 · Q2 넣는다 · Q8 지금 안 함 (다음 등록 몫) · Q3–Q7 · Q9–Q12 그대로.  순서 = 등록 Q9 (두 창 → 1저자 등록 GO → 도구 (시험 먼저) → 도구 두 창 반박 → 1저자 실행 GO → 실행).  도구 = 등록 §5-2 (가칭 · 아직 없음 · CPU 전용 · Taichi 없음 · 잠긴 생산자 · 동결 도구의 함수를 가져와 부르기만).
- **REQ04P-V6-1221** — Codex = `R04VC-*` 와 `PA4-*` · agy = `R04VA-*` 와 `PA4-*` 를 좁게 재확인한다 (요청서 §1 Part A).  1저자 Q1–Q4 답은 핀 뒤에 붙었다 (리뷰 범위 '닫지 않는 것' 칸) — 판정문이 Q1–Q4 를 말하면 '이미 1저자 권고대로' 로 대조표에 적는다.  두 창 판정 뒤 봉인 순서 = (P1 0 이면) 1저자 봉인 (날짜 + 말) → F0 → GO · (P1 이 있으면) 고침 계획 → v7.  옛 열린 것 (`R04PC-*` 5 · `R04PA-*` 4) 은 `R04VC` · `R04VA` 의 판정과 함께 처분한다 (그 남은 칸이 v3 회차 지적으로 옮겨 갔다 · 진행 기록 12-21 11:30 · 17:1x 줄).  `SELF-255` 닫힘 = 두 창이 v6 의 목적 · 몫 문장에 P1 이 없다고 볼 때 (본 세션 처분).

### 5-4. 새 원장 ID 제안 (12-22 겹침 0 확인)

| 요청 | Codex | agy |
|---|---|---|
| COAT3B0R3-TOOL-V26-1221 | `R3V26C-P1nn` · `P2nn` · `P3nn` | `R3V26A-…` |
| W1HFD-V1-1221 | `W1HFDC-…` | `W1HFDA-…` |
| REQ04P-V6-1221 | `R04V6C-…` | `R04V6A-…` |

(본 세션이 다른 꼴을 고르면 그쪽이 앞선다 · 고르기 전에 원장 ID 겹침을 다시 본다.)

## 6. 열린 것 · 1저자 대기 (명령 · 붙일 글 포함)

### 6-1. 정오 · 정정 (1저자 12-22 답)

- **주간보고 정정** (12-14 7쪽 · 12-21 6쪽) = ✅ 끝 (1저자 12-22 00:4x *"주간보고는 끝났어"*) — 다시 묻지 않는다.
- **요청자 회신 정오** (12-09 회신 §1 · §5 · 12-14 답) = 1저자 답 없음 → 다음 요청자 회신 초안을 만들 때 세션이 정오 문안 (정정 기록 `docs/reviews/w_ad_purpose_correction_20261221.md` §5) 을 넣는다 (세션 몫 · '끝났나요?' 로 다시 묻지 않는다 · 이미 보냈다고 1저자가 말하면 그 판 · 날짜를 기록).

### 6-2. 믹서 D3 R1_B3 — 끝 · 회수 명령 (ibb · 두 잡이 큐에서 빠진 뒤)

지켜보기 (읽기 전용 · Ctrl-C 로 나가도 잡은 그대로):

```bash
set +H
watch -n 30 python3 -I -B ~/d3_r1b3.py status
```

두 잡 모두 큐에서 빠진 뒤 — 끝 판정 → 회수 (`PAIR NOT_TERMINAL` 이면 기다린다 · `collect` 도 거부한다 · 취소 · 재제출 안 함):

```bash
set +H
python3 -I -B ~/d3_r1b3.py endcheck
python3 -I -B ~/d3_r1b3.py collect
```

PC (WSL) 로 가져오기 → 세션에 `d3_r1b3_return.tar.gz` 업로드:

```bash
scp -P <포트> '<계정>@<주소>:~/mixer_d3_r1b3/returns/d3_r1b3_return.tar.gz*' ~/
cd ~ && sha256sum -c d3_r1b3_return.tar.gz.sha256
```

- `collect` = `RETURN …/returns/d3_r1b3_return.tar.gz sha256 …` 한 번만 (덮어쓰지 않음) · 덤프 · restart 는 서버에 남는다 (묶음에는 이름 · 바이트 · sha256 목록만).  하지 않는 것 = 재개 · 자동 재제출 · 배열 · 의존 잡 · 이 묶음이 `scancel` 을 부르는 일 (취소 = 1저자 결정만) · 서버에서 손으로 고치기 (`docs/reviews/mixer_d3_exploration_arm_launch_20261221/LAUNCH.md` §2 (라)–(바)).
- 한도 72 h 에 걸리면 (12-24 19:13 KST) `endcheck` 가 그 끝 상태를 판정한다 — 재개는 하지 않는다 (재개 = LIGGGHTS 재개 규칙 · 1저자).

### 6-3. 판정 뒤 1저자 결정 (본 세션이 Q 로 드린다)

- 펠릿 v6 봉인 (날짜 + 말) → F0 GO (§3).
- 진단 등록 v1 Q1–Q12 (§5-3) → 등록 GO → (도구 · 도구 두 창 뒤) 실행 GO.
- 코팅 r3 다음 (등록 런 발사 또는 v2.7).
- D3 실험 승인 요청 — 붙일 글은 세션이 먼저 만든다 (D3 회수 뒤 · `SELF-254`).

### 6-4. 원장 — 이 서브 세션이 열었거나 다시 연 열린 것 (12-22)

| ID | 등급 | 한 줄 | 처분 길 |
|---|---|---|---|
| `SELF-255` | P1 | W_ad 목적 해석 사슬 (12-15 세션 해석 철회) | v6 두 창 판정 뒤 |
| `SELF-250` · `251` · `252` · `254` | P2 | 비준 · 반박 놓침 · '대기' 오보 · B2 기록 어긋남 셋 · 넘긴 적 없는 일을 '끝났나요?' | 보고 규칙 (CLAUDE.md 12-21) 로 지킨다 · `SELF-252` = B2 기록 고침 |
| `SELF-253` | P3 | 조수가 두 폴더 통째 재귀 검색 (`SELF-242` 재발) | 조수 지시서 |
| `HSEAL-P101` (P1) · `HSEAL-P201` (P2) | | W1H 원본 TGZ 헤더의 계정 이름 · 회수 스크립트 성공 줄 한계 | 다음 웨이브 회수 스크립트 (공개 반출 안 함 · 리포 쪽은 `SELF-249` 로 막음) |
| `W1HKC-P202` · `P203` · `W1HLC-P201` (P2) · `W1HLC-P301` · `W1HLP-P301` · `P304`–`P307` (P3) | | W1H v0.7 · v0.8 블록 · 도구의 알려진 한계 | 블록을 다시 쓸 일이 생기면 (W1H = 멈춤) |
| `R3T-P107` · `P109` · `P110` (P1) · `R3PA-P202` · `P302` · `P304` (P2) · `R3PA-P305` · `R3RC-P305` · `P306` (P3) | | 코팅 r3 도구 지난 회차 부분 · 알려진 한계 | COAT3B0R3-TOOL-V26-1221 판정과 함께 |
| `R04PC-P101` · `P102` · `P103` · `P105` · `P106` · `R04PA-P101` · `P102` · `P103` · `P105` | P1 | 펠릿 등록 12-14 회차 지적의 남은 칸 | REQ04P-V6-1221 판정과 함께 |

## 7. 빈 자원 · 반박 후보 · 보류 (12-22 새벽)

| 자원 | 지금 | 권고 |
|---|---|---|
| ibb CPU | D3 두 잡 (끝 [추정] 12-22 오후 ~ 12-23 새벽) · 나머지 [미확인] | D3 회수 뒤 비면 — 진단 등록이 GO 나면 그 CPU 실행 후보 [추정 · W1H 상태 파일이 있는 서버 · 등록 §5 · 1저자] |
| ibb RTX 3090 | DEM 쪽 (12-07) · 지금 GPU 잡 [미확인] (12-21 D3 제출 때 1저자 계정의 다른 GPU 파티션 잡 하나가 있었음) | 올릴 DEM 쪽 GPU 일 없음 (W1H Q2 = 멈춤 · GPU 0) |
| hit2 (96 GB) | [미확인] — 빈 것으로 보임 [추정] | 펠릿 F0 = 등록 v2 §10 · Q12 의 주 기계 (봉인 뒤 · F0 ≈ 3–10 코어·시간 [추정 · v6 §10 의 v1 어림]) |
| kgy | DFT 쪽 계산이 먼저 (12-07) · 지금 [미확인] | DEM 쪽 일은 먼저 알림 |

- **반박 후보 (다음)**: D3 회수 판독 + 실험 승인 요청 붙일 글 (보내기 전 한 창 · 선택) · 진단 도구 (GO 뒤 시험 먼저 구현 → 실행 전 두 창) · 펠릿 F0 결과 (F0 뒤).
- **비준됐으나 시작 안 한 일**: 진단 도구 (12-21 *"1 track 가압"* · 두 창 판정 → Q1–Q12 → GO 뒤) · 펠릿 F0 (봉인 뒤) · D3 실험 승인 요청 붙일 글 (회수 뒤 · 세션 몫) · 믹서 길 1 원고 · SI 쓰기 (D3 뒤).
- **대기 중인 반박**: 위 셋 (12-22 기준 0 일).
- **의도적 보류 (12-09 · 다시 여는 조건)**: ① Ⓐ 언로딩 G2c′ A·B = DEM 제하 상태가 납품물에 필요해질 때 · ② Ⓑ 피복 · 계면 설계 구현 = 따로 하지 않음 (지표는 Wave 1F 등록에) · ③ LHS v1.3 = ML 쪽 요청 (그때 압력 열 '미포함' 표지로) · ④ 50kg D0.7 = 과제 일정 · 1저자 (그때 ibb 읽기 전용 상태 확인부터) · ⑤ 이종기술 D3 = ✅ 12-21 다시 엶 (R1_B3 도는 중) · 그 밖 = W1H Q2 멈춤 (16c · 새 시드 · 문턱 완화 없음 · 진단 = 새 등록으로만).
