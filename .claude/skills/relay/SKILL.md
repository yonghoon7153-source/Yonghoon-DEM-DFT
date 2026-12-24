---
name: relay
description: 1저자가 "relay" · "릴레이" · "손 왕복" · "에이전트 편성" · "Codex 랑 Antigravity 에 보내" · "반박 리뷰 맡겨" · "교차검증 맡겨" · "대피" · "Antigravity 판정 반입" 이라고 하면 쓴다. Claude (클라우드 세션 · 상위 책임 + 실무) 가 Codex · Antigravity (1저자가 따로 켜 둔 앱 · 손으로 왕복 · Claude 토큰이 없을 때 대피 + 반박 리뷰 + 실무 교차검증) 에 일을 보내고 받는 꼴이다 — 지금 어느 Claude 세션 (본 세션 · 서브 세션) 이 작업 가지를 쥐는지 읽는 법 · 리뷰 핀 · 요청서 · 첫 프롬프트 · 판정문 받기 · 반입 · 표지. 어느 가지에서 불러도 같은 절차다. Claude 세션끼리의 인계 (본 ↔ 서브) 자체에는 쓰지 않는다 — 그건 CLAUDE.md 의 인계 문서 꼴.
---

# relay — Claude · Codex · agy 손 왕복 편성 (11-26)

> **정본 관계** — CLAUDE.md 가 이 스킬보다 앞선다 (보고 → 설명 → 비준 → 실행 · 게이트 · 원장 · 리포 공개 · 컨테이너 재시작 대비).
> **이름** — `relay` (릴레이 · 손 왕복) — 처음 이름 `orca` 를 1저자 11-26 *"orca는 안할거고 내가 수동으로 보내고 그럴거니까 명칭을 다르게"* 로 바꿨다.  Orca 앱은 쓰지 않는다 (§9).  **Antigravity = agy** (공식 CLI 이름 · 1저자 11-26 *"agy가 더 공식이니까 agy라고 해"*) — 가지 · 쪽지 · 파일 이름도 `agy`.
> **근거** — 1저자 11-26 *"claude 너가 가장 상위 책임자+실무, codex, 안티그래비티를 지금 토큰 없을때 대피용 + 반박용으로"* · *"여기는 서브 브랜치잖아 그 존재에 대해서 확실하게 얘기하고 orca 스킬이라고 정립해서 다른 브랜치 등에서도 이거 적용할 수 있도록"* · *"그 반박이나 실무하고 교차검증하는게 codex에서 안티그래비티도 추가되는거 뿐"* · *"그냥 claude로하고 codex, antigravity 관련해서 따로 앱켜놓고 수동으로 왔다갔다 할게"* (마음이 놓인다 · 1저자는 터미널 환경이 꼭 필요하지 않다).

## 1. 편성

| 누구 | 어디서 | 역할 | 쓰는 가지 | 하지 않는 것 |
|---|---|---|---|---|
| **Claude** | 클라우드 세션 (claude.ai/code) · 한 번에 하나 (본 세션 또는 서브 세션 · §2) | 상위 책임 + 실무 · 일 나누기 · 요청서 · 반입 · 게이트 · push · 원장 처분 | 작업 가지 (§2) | — |
| **Codex** | 1저자가 켠 Codex 앱 (실무 창 · 반박 창을 따로 둘 수 있다 · 11-04 꼴) | 대피 · 반박 리뷰 · 실무 교차검증 · 1저자가 맡긴 실무 | `codex/<트랙>-<MMDD>` | 아래 금지 다섯 |
| **Antigravity** | 1저자가 켠 Antigravity 앱 · **두 창** = 반박 창 ("DEM 반박 관련") · 실무 창 ("DEM 실무") — Codex 때와 같은 꼴 (1저자 11-26) · 앱은 1저자 PC · **로컬 폴더** (Codex 와 같은 꼴 · GitHub 에는 쓰지 않는다) | Codex 와 같음 (두 번째 리뷰어 · 두 번째 대피) | 실무 창 `agy/<트랙>-<MMDD>` · 반박 창 `agy/review-<주제>-<MMDD>` (권고 · §10 Q3) | 아래 금지 다섯 |

- **창 나누기 (Codex · Antigravity 같은 꼴)** — 반박 창 = 반박 리뷰 · 실무 교차검증 (§5-2 · §5-4) · 판정문과 증거만 쓴다.  실무 창 = 대피 · 1저자가 맡긴 실무 (§5-3) · 코드 · 기록을 쓴다.  두 창은 서로 다른 가지를 쓰고, 반박 창은 같은 앱의 실무 창이 만든 커밋도 남의 것처럼 독립으로 본다.
- 왕복은 **1저자가 손으로** 한다 (프롬프트 붙여넣기 · 파일 올리기 · "반입").  셋은 서로 직접 말하지 않는다.
- **어디서 돌리나 (Codex · Antigravity 같은 꼴 · 1저자 11-26)** — 앱은 1저자 PC 에서 **로컬 폴더**로 일하고 결과도 로컬에 저장한다.  GitHub 에서는 받기만 하고 (`git fetch`) push 하지 않는다 (1저자 11-26 *"지금 codex는 완전 github에 저장하거나 그러진 않고 로컬에다가 저장"* · *"그 결과물들을 내가 너한테 반입시켜주잖아"*).  **결과 넘기기** = 에이전트가 Claude 인계 ZIP (지금 Codex 가 만드는 꼴: 반입할 커밋의 패치 · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 필요하면 git bundle) + 쪽지 (바탕 커밋 · 가지 · 반입할 커밋) 를 만들고 → 1저자가 Claude 세션에 올려 "반입" → Claude 가 검사 뒤 cherry-pick -x.  조건: ① 처음 폴더는 GitHub 에서 새로 clone (`git clone --config core.autocrlf=false …`) — PC 의 기존 클론과 그 venv 는 실행 블록이 쓰므로 열지 않는다 ② 시험용 Python 은 그 폴더 안에 따로 venv ③ PC 에서 실행 블록이 도는 동안 무거운 시험을 돌리지 않는다 (팔마다 시간 한도가 있는 블록이 있다) ④ 연구실 서버 (kgy · gabia · ibb) 에는 연결하지 않는다.
- GO · 비준 · 발송 · "반입" 은 늘 1저자다.  리뷰어의 GO 판정은 1저자 GO 를 대신하지 않는다.
- Codex · Antigravity 의 금지 다섯: ① 작업 가지 · 동결 가지 · 봉인 가지에 쓰기 ② GitHub 에 push (받기 `git fetch` 만) · 넘긴 커밋을 rebase · amend 로 고치기 (고칠 것은 새 커밋으로) ③ 서버 (kgy · gabia · ibb) 접속 · 잡 발사 · 취소 ④ Rint σ (`verdict_results.json`) 열람 ⑤ 주소 · 포트 · 계정 · 홈 경로 · 동료 이름 · 메일을 리포에 쓰기 (리포 공개).

## 2. 가지 지도 — 본 세션 · 서브 세션 (일을 보내기 전에 꼭 읽는다)

- Claude 세션은 **둘이 번갈아** 작업 가지를 쥔다.
  - **본 세션** = 가지 `claude/stoic-knuth-NObVQ` (stoic)
  - **서브 세션** = 가지 `claude/sdcp-dem-manuscript-si-pqwtv8` (B · 본 세션 토큰이 떨어졌을 때 이어받는 쪽)
  - 한 때에 한쪽만 쓴다.  다른 쪽은 SHA 를 고정해 **동결** (push 금지 · push 직전마다 그 SHA 그대로인지 확인).
- **지금 누가 쥐었나** = `docs/NOW.md` 의 '가지' 줄 (12-24 부터 · 인계 · 복귀 때 이 줄을 고친다).  지난 것 = 연대기 보관 `docs/claude_md_archive/chronicle_20260929_20261215.md` 의 줄 가운데 가장 최근의 *"본 세션 → 서브 세션 인계"* 또는 *"서브 세션 → 본 세션 복귀"* 줄과, 그 줄이 가리키는 인계 문서의 '가지' 절.  기억으로 정하지 않는다.
  - 예 (11-26) = **서브 세션** · 작업 가지 B · stoic = `49f60159a` 동결 · 인계 `docs/handoff_to_subsession_20261125.md`.
- **복귀** = 1저자 "메인 복귀" → 작업 가지의 마지막 커밋 `docs/handoff_return_to_stoic_knuth_<날짜>.md` → 본 세션이 stoic 을 B 끝으로 fast-forward.  그 뒤로는 Codex · Antigravity 가지의 바탕도 stoic 이다.
- 그 밖의 가지: 봉인 가지 `claude/rint2-seal-20261118` (push 금지) · litdb 정본 `claude/friendly-meitner-lldvar` (litdb 카드만 · CLAUDE.md litdb 절).
- ⚠ Codex · Antigravity 에 일을 줄 때는 **늘 가지 이름 + 커밋 (리뷰 핀)** 을 같이 준다.  서브 세션 동안 B 의 새 커밋은 stoic 에 없다 — 기본 가지 (default branch) 만 보면 엉뚱한 판을 리뷰한다.  리뷰어는 그 핀에서 자기 가지를 만든다.
- ⚠ 같은 가지에 둘이 동시에 쓰지 않는다 (Claude 둘 · Claude 와 리뷰어 · 리뷰어 둘 모두).

## 3. 반박 리뷰 · 실무 교차검증 보내기

0. **Claude — litdb 먼저 (1저자 12-24 · 스킬 `litdb-first`).**  등록의 '근거 논문' 절이 `python3 scripts/litdb_sync.py --basis <문서>` 를 통과한 뒤에 보낸다.  요청서는 그 절을 가리키고, 질문 하나는 *"그 논문이 정말 그 말을 하는가 · 빠진 반대 논문이 있는가"* 다.
1. **Claude — 요청서** `docs/reviews/<받는쪽>_<주제>_request_<YYYYMMDD>.md` (받는쪽 = `codex` · `agy` · 둘 다면 `codex_agy`).  맨 위 *"이번에 닫는 것 / 닫지 않는 것"* · 리뷰 핀 (가지 + 커밋) · 질문 (번호) · 재현 명령 · 증거 자리.  사전 공격 리뷰 (CLAUDE.md ①–⑤) 는 논문 숫자 · 봉인 직전 · 수영 인계표 때만 (11-16 실행 우선).
2. **Claude — 커밋 → 게이트 → push.**  요청서가 GitHub 의 작업 가지에 있어야 리뷰어가 `git fetch` 로 받아 핀으로 읽는다.  큰 묶음 · 리포 밖 자료는 ZIP (선례 = 세미나 덱 ZIP v4–v9).
3. **1저자 — 반박 창에 붙여넣기**: §5-1 공통 + §5-2 (반박) 또는 §5-4 (교차검증).  실무 창에는 §5-1 + §5-3 (대피) 또는 맡긴 실무의 쪽지.  Claude 가 자리 표시를 채운 판을 채팅으로 드린다.  두 리뷰어에게 같이 맡길 때는 **서로의 판정문을 보여 주지 않는다** (독립).
4. **판정문 받기** — 리뷰어가 Claude 인계 ZIP (판정문 · 증거 커밋의 패치 · patch-id · 사본 · sha256 목록) 을 만들고, 1저자가 Claude 세션에 올린다.
   - 판정문 = `docs/reviews/<리뷰어>_review_<주제>_<YYYYMMDD>.md` (리뷰어 = `codex` · `agy`)
   - 증거 = `docs/reviews/<리뷰어>_<주제>_evidence_<YYYYMMDD>/` (바이트 그대로 — `.gitattributes` 가 `codex_*_evidence_*` · `agy_*_evidence_*` 를 변환하지 않는다)
5. **두 판정을 함께 반입 (1저자 11-26 *"같이 반입해서 너가 정리"*)** — 같은 요청서를 둘에게 줬으면 두 ZIP 을 함께 올린다.  기본 = 둘 다 온 뒤 한 번에 · 한쪽이 오래 늦으면 먼저 온 쪽만 '한쪽만' 표지로 정리하고 나머지는 온 뒤 덧붙인다.
6. **Claude 통합 정리** — 대조표 `docs/reviews/<주제>_cross_review_<YYYYMMDD>.md` (항목 · Codex 판정 · agy 판정 · 일치 여부 · 우리 트리 재현 · 처분) · 엇갈린 칸은 조용히 고르지 않고 1저자 Q (권고 한 줄).
7. **1저자 "반입" → Claude** — ZIP 의 sha256 목록부터 대조 → 그 안의 커밋 (bundle 또는 패치) 을 `cherry-pick -x` (patch-id 대조 · 충돌 0 확인) · 커밋 없이 파일만이면 그대로 넣는다 → 우리 트리에서 재현 (판정값 차이) → 원장 (`docs/reviews/findings.json`) 처분 → 수정 계획 (Q · 권고 한 줄) → 1저자.

## 3-1. 실무 나누기 (1저자 11-26 *"실무나누기 저거 맘에 든다 저렇게 진행하자"*)

| 원칙 | 어떻게 | 왜 |
|---|---|---|
| ① 트랙마다 주인 하나 | 같은 일을 Codex 실무와 agy 실무에 같이 시키지 않는다 | 같은 파일을 둘이 고치면 반입 때 충돌이 나고 하나를 버려야 한다 |
| ② 실무가 끝나면 교차검증 | 한 일 단위가 끝나면 주인이 아닌 쪽 반박 창이 같은 입력으로 숫자만 다시 본다 (§5-4) → 두 ZIP (실무 · 교차검증) 을 1저자가 Claude 에 함께 올려 반입 (1저자 11-26 *"각각 실무 끝나면 agy 교차검증받고 다시 받기"*) · 코드는 합치지 않는다 | 독립 확인 + 충돌 0 |
| ③ 엇갈려 보기 | Codex 실무 결과 → agy 반박이, agy 실무 결과 → Codex 반박이 특히 꼼꼼히 본다 (반박 요청서는 같은 프롬프트로 둘에) | 다른 앱이 더 독립적이다 |
| ④ 공유 기록은 Claude 만 | CLAUDE.md · 원장 (`docs/reviews/findings.json`) · 진행 기록은 에이전트가 고치지 않는다 — 쪽지로 남기고 Claude 가 반입 때 반영 | 충돌 0 으로 합쳐지는 핵심 |
| ⑤ 일 주는 법 | Claude 가 트랙별 쪽지 (할 일 · 바탕 커밋 · 끝 기준 · 넘길 것) 를 쓰고 1저자가 그 창에 붙여넣는다 | 지금 Codex 상시 요청서와 같은 꼴 |

- **지금 나눔 (12-14 · 1저자 *"codex 열렸고 지금 실무는 여기서 하니까 codex, agy한테 각각 같이 반박 올려야지"*)** — **실무 = Claude (작업 가지를 쥔 세션)** · **반박 = Codex · agy 두 창에 같은 요청서** (두 ZIP 함께 반입 → Claude 가 대조표 · agy 판정 = Antigravity 표지)
- **12-21 다시 두 창** (1저자 *"그리고 agy 돌아와서 반박에 agy 써도돼"*) — 위 12-14 나눔 그대로.  12-16 ~ 12-20 = agy 토큰 소진으로 반박 = Codex 한 창 (1저자 12-16 *"agy 토큰이 없어서 다음부터는 codex만 반박할거야"* · 그 사이 보낸 요청 = Codex 판정만으로 처분).
- **그 전 나눔 (12-06 저녁 · 1저자 *"여기서 work 진행하고 agy한테는 반박을 받을거야"*)** — **실무 = Claude (작업 가지를 쥔 세션)** · **반박 리뷰 = agy 반박 창** · Codex = 1저자가 다시 정할 때까지 말 없음 · 반입 기록 = `docs/collab/claude_to_agy/20261206-2010_intake-master-handoff-sha-map.md`.
- 그 전 나눔 (12-02 · 1저자 — Claude 토큰 아낌 · Claude 가 다시 정할 때까지) — **Claude = Rint ② 원고만** (methodology · 3D geometry · 새 파일만 · 밤 게이트) · **Codex 실무 = Claude 가 하던 운영** (Rint ② R 운영 kgy · 이어 돌리기 래퍼 · Rint 그림 스크립트 RFIG · AVI 도구 · 가지 `codex/rint2-r-1202` · `codex/avi-tools-1202`) · **agy 실무 = 비 Rint 전부** + 용훈 포메이션 12-02 Q1–Q7 · **반박 = 엇갈려** (Codex 실무 → agy 반박 · agy 실무 → Codex 반박 · Claude 원고 초안 → 두 반박 창에 같은 요청서) · 결과 ZIP = 1저자가 나중에 한꺼번에 반입 · 쪽지 `docs/collab/claude_to_codex/20261202-0040_claude-ops-to-codex-cross-review.md` · `docs/collab/claude_to_agy/20261202-0040_arrangement-1202-cross-review.md` (첫 프롬프트 = 그 안 블록).
- **12-03 덧붙임 (1저자 *"이제 그 codex랑 manuscript 작업할거니까 그것도 적어놔줘"*)** — **SDCP 원고 (시뮬레이션 부분 · 공저자 질문 Q1–Q10) = Codex 실무** (가지 `codex/sdcp-ms-1203` · 쪽지 `docs/collab/claude_to_codex/20261203-0725_sdcp-manuscript-handoff.md` · 원고 파일 · 문장 = git 밖) · agy 실무에는 주지 않는다 (①) · Rint ② 몫 = 1저자 지시 뒤.
- **그 전 나눔 (11-29 밤 · 1저자 *"Rint는 너가 진행하고 비Rint 부분들을 지금 codex가 토큰이없어서 agy에서 진행"* · *"Rint 에서 진행하고 리뷰 받아야되는거는 agy 반박리뷰에서 받자"*)** — **Claude = Rint ② (운영 · 설계)** · **agy 실무 = 비 Rint 전부 (수영 · 믹서 · ibb · 탈압 · LHS · 코팅)** · **Rint 리뷰 = agy 반박 창** · Codex = 토큰 없음 (쪽지 `docs/collab/claude_to_agy/20261129-2040_role-change-rint-claude-nonrint-agy.md`).
- 그 전 나눔 (11-26 오후 · 1저자 *"Rint, 코팅을 안티에서 해야지"*) — **agy 실무 = Rint ② R 운영 (1순위 · 기한) + 코팅 과정 DEM 가능성 메모** (쪽지 `docs/collab/claude_to_agy/20261126-0745_rint2-coating-to-agy.md`) · **Codex 실무 = 수영 · 믹서 · ibb 판독** (쪽지 `docs/collab/claude_to_codex/20261126-0745_nonrint-back-to-codex.md` · 코팅은 Codex 몫 아님) · Claude = 토큰이 있을 때 반입 · 통합 · 공유 기록.

## 4. 표지 (원장 · 문서)

- **Codex 판정** → 지금까지의 규칙 그대로 (닫힘 = Codex verified · 범위 한정).
- **Antigravity 판정** → "Antigravity" 표지를 단다.  **Codex verified 로 올리지 않는다** (권고 · §10 Q2 · 1저자 확인 전).  같은 요청서에 두 리뷰어가 낸 판정이 맞는지 몇 번 대조한 뒤 지위를 정한다.
- **내부 반박 리뷰** (Claude 조수) → 지금까지처럼 "Codex 아님".
- **두 판정이 엇갈리면** — 둘 다 원장에 적고, 엇갈린 칸만 1저자에게 Q (권고 한 줄).  한쪽을 조용히 고르지 않는다.

## 5. 첫 프롬프트 (1저자가 앱에 붙여넣는 것)

Claude 가 `<…>` 를 채워 채팅으로 드린다.  자리 표시: `<작업가지>` · `<동결가지>` · `<동결SHA>` · `<인계문서>` · `<리뷰핀>` (커밋) · `<내가지>` · `<요청서>` · `<리뷰어>` (`codex` · `agy`).

### 5-1. 공통 (Codex · Antigravity 모두)

```
너는 1저자 (용훈) 의 GitHub 리포 yonghoon7153-source/Yonghoon-DEM-DFT 에서 일한다.
1. 처음 한 번, 새 폴더에 clone 한다 (줄끝을 바꾸지 않게 · 다음부터는 git fetch 로 받기만):
   git clone --config core.autocrlf=false https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT <폴더>
   그리고 <작업가지> 의 <리뷰핀> 에서 네 가지 <내가지> 를 만든다.
2. 시작 전에 CLAUDE.md 와 .claude/skills/relay/SKILL.md 를 읽는다. CLAUDE.md 가 앞선다.
3. 가지: Claude 작업 가지 = <작업가지> · 동결 가지 = <동결가지> (= <동결SHA>) · 최신 인계 = <인계문서>.
   이 가지들과 claude/rint2-seal-20261118 에는 쓰지 않는다. 네 가지에만 로컬 커밋하고, GitHub 에 push 하지 않는다.
   넘긴 커밋은 rebase · amend 로 고치지 않는다 (고칠 것은 새 커밋).  결과는 Claude 인계 ZIP 으로 만들고, 1저자가 Claude 세션에 올려 반입시킨다.
4. 리포는 공개다: 서버 주소 · 포트 · 계정 · 홈 경로 · 동료 이름 · 메일을 리포에 쓰지 않는다.
5. 서버 (kgy · gabia · ibb) 에 접속하지 않고, 잡을 발사 · 취소하지 않는다. Rint σ (verdict_results.json) 를 열어 보지 않는다.
6. 답은 한국어로 짧게. 확인 안 된 것은 [미확인], 추정은 [추정] 으로 적는다.
```

### 5-2. 반박 리뷰

```
할 일 = 반박 리뷰. 요청서 <요청서> (리뷰 핀 = <작업가지> 의 <리뷰핀>) 를 읽고,
고친 사람의 설명이 아니라 diff · 시험 출력 · 네가 직접 만든 작은 반례로 판정한다.
판정문 하나 = docs/reviews/<리뷰어>_review_<주제>_<YYYYMMDD>.md
  - 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 그 범위
  - 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대값과 실제값)
  - 닫힌 항목 · 닫지 않은 것 · 네가 돌린 명령
증거는 docs/reviews/<리뷰어>_<주제>_evidence_<YYYYMMDD>/ 에 바이트 그대로 둔다.
다른 리뷰어의 판정문이 리포에 있어도 열어 보지 않는다.
ZIP 이름 = <AGY|CODEX>_<요청 ID>_review.zip · 그 안 REVIEW.md 첫 줄 = [<AGY|CODEX> 독립 리뷰] <요청 ID> — <판정> · 둘째 줄 = 요청: docs/reviews/<요청서>.
근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
시작 전에 1저자에게 추론 강도를 묻는다. '좁은 재확인' 이면 요청서가 정한 범위만 본다.
HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계로 적는다).
끝나면 네 가지에 커밋하고 Claude 인계 ZIP 을 만든다 — 반입할 커밋의 패치 (git format-patch <리뷰핀>..<내가지>) · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋).
그리고 1저자에게 ZIP 이름 · 판정 한 줄을 알린다.
```

### 5-3. 대피 (Claude 토큰이 없을 때)

```
할 일 = 대피. <인계문서> 의 '할 일' 을 네 가지에서 이어받는다.
계산 · 서버 실행이 필요한 단계는 명령 블록만 만들어 1저자에게 주고, 1저자 GO 뒤에만 다음으로 간다.
기록 = 쪽지 새 파일 docs/collab/<리뷰어>_to_claude/YYYYMMDD-HHMM_<주제>.md (UTC · 이미 있는 쪽지는 고치지 않는다).
쪽지에 네 커밋 SHA 를 쓰지 않는다 (cherry-pick 뒤 바뀐다) — 자리 표시 <<sha:커밋 제목 앞 낱말>> 를 쓴다.
끝날 때마다 Claude 인계 ZIP (반입할 커밋의 패치 · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지) 을 만들어 1저자에게 준다.
Claude 가 돌아오면 1저자가 ZIP 을 올려 "반입" 이라고 하고, Claude 가 cherry-pick -x 로 합친다.
```

### 5-4. 실무 교차검증

```
할 일 = 실무 교차검증. <요청서> 의 계산 · 판독을 같은 입력으로 네가 독립으로 다시 해서,
숫자가 같은지 표로 보고한다 (칸 · 우리 값 · 네 값 · 차이 · 허용폭).
다르면 어디서 갈렸는지 줄 단위로 찾는다. 결과 파일은 5-2 의 판정문 · 증거 꼴로 남긴다.
```

## 6. 대피 순서 (Claude 토큰 소진)

1. 작업 가지를 쥔 Claude 세션: 인계 문서 (`docs/handoff_*_<날짜>.md` — 가지 · 도는 것 · 할 일 · 블록 꼴 · 열린 Q) 커밋 → 게이트 → push.  push 를 못 하면 bundle 을 1저자에게 (CLAUDE.md 컨테이너 재시작 대비).
2. 1저자: Codex 또는 Antigravity 앱에 §5-1 + §5-3.
3. 대피 동안 작업 가지에는 아무도 쓰지 않는다.
4. Claude 복귀 → 1저자가 대피 가지의 Claude 인계 ZIP 을 올리고 "반입" → `cherry-pick -x` (patch-id 대조 · 충돌 0) → 대응표 쪽지 `docs/collab/claude_to_<codex|agy>/` → 게이트 → push.
- 선례: 11-21 Rint ② 운영 → Codex 실무 (`docs/collab/claude_to_codex/20261121-1600_rint2-to-codex-practice.md`) · 11-22 반입 ㉒ (77 커밋 · 충돌 0 · 대응표 쪽지).

### 6-1. 한 방향 넘김 (어느 쪽이든 토큰이 다 됐을 때 · 1저자 11-26)

- 1저자가 "X 토큰 다 됐다" 고 하면 X 가 하던 일을 다른 쪽으로 넘기는 쪽지 하나 (할 일 · 바탕 가지 · 커밋 · 명령 블록 · 기록 자리 · 남은 Q) 를 쓴다 — 받는 쪽 = 1저자가 정함.
- 넘긴 뒤 주인 = 받은 쪽 (X 가 돌아와도 1저자가 다시 정하기 전까지) · X 는 돌아오면 반입만 한다.
- 선례 11-26 오후: Claude 서브 세션 → agy 실무 (Rint ② 운영 + 코팅) · Codex 실무 (수영 · 믹서 · ibb) — 쪽지 = §3-1 '지금 나눔' 줄.

## 7. 쪽지 폴더

- Codex: `docs/collab/claude_to_codex/` · `docs/collab/codex_to_claude/` (지금 그대로)
- Antigravity: `docs/collab/claude_to_agy/` · `docs/collab/agy_to_claude/` (첫 쪽지 때 생긴다)
- 규칙 = `docs/collab/README.md` (쪽지 하나 = 새 파일 하나 · 이름 `YYYYMMDD-HHMM_<주제>.md` (UTC) · 쪽지는 정보 — 발사 · 발송 · 비준 · 실행은 1저자 승인 뒤).

## 8. 하지 않는 것

- 같은 가지에 둘이 동시에 쓰기 · 남의 가지에 쓰기.
- 리뷰어 판정으로 1저자 GO 를 대신하기.
- 리뷰어끼리 판정문 돌려보기 (독립이 깨진다).
- 대피 · 리뷰 가지의 커밋 SHA 를 리포 문서에 쓰기 (cherry-pick 뒤 바뀐다 · 문서 검사기가 못 찾는다).
- 동결 가지 · 봉인 가지에 push.

## 9. Orca 앱 (쓰지 않음 · 검토 기록)

- 11-26 검토 (README 기준 · https://github.com/stablyai/orca · 설명서 사이트는 이 환경에서 열리지 않음): Orca = 터미널에서 도는 CLI 에이전트 (Claude Code · Codex · Antigravity "Agy" 포함) 를 각자 떨어진 작업 환경에서 한 앱에 모은다 · diff 줄 메모를 에이전트에 되돌림 · 한 에이전트가 일을 쪼개 다른 에이전트를 띄움 · SSH 서버에서 실행.  WSL · 가지 이름 규칙 · 줄끝 처리는 README 에 없다 [미확인].
- 1저자 결정 = 쓰지 않는다 — Claude 는 지금처럼 클라우드, Codex · Antigravity 는 따로 켠 앱 (손 왕복).
- 다시 볼 때 따질 것: Claude 를 로컬로 옮기는 비용 (게이트 208 단계 환경 · git 인증 · 별도 클론) · 로컬 에이전트가 서버 ssh 키에 닿는 위험 · 줄끝 (`.gitattributes` 는 csv · json · md · py · sh 만 LF 고정 — `.txt` · `.i` 는 아니다 → md5 관문) · 도는 일의 인계.

## 10. 1저자 확인 대기

- **Q2** Antigravity 판정의 지위 — 권고: "Antigravity" 표지로 따로 적고 Codex verified 로 올리지 않는다.  같은 요청서에 대한 두 판정이 몇 번 맞는지 본 뒤 정한다.
- ~~Q3 가지 이름~~ → ✅ 1저자 11-26 = agy (공식 CLI 이름) — 실무 창 `agy/<트랙>-<MMDD>` · 반박 창 `agy/review-<주제>-<MMDD>` (두 창이 같은 가지를 쓰지 않게).
- ~~Q4 리포 연결~~ → ✅ 1저자 11-26 = 로컬 폴더 · push 없음 · 결과 = Claude 인계 ZIP 을 1저자가 반입시킨다 (지금 Codex 와 같은 꼴 · §1 · 앞서 내가 권한 GitHub push 는 틀렸다 — 리포 공개 · 쓰기 권한 · 검증된 반입 길).
