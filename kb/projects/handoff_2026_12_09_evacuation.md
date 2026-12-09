---
title: "대피 인계 — 2026-12-09 (friendly 세션 토큰 소진 · 서브 브랜치 · 머지 때 충돌 0 · θ 결정 다시 묻기 · K1 G8 유사포텐셜 고친 블록 · 에이전트 B 다시)"
date: 2026-12-09
updated: 2026-12-09
tags: [handoff, session, evacuation, branch, merge, dem, gb, theta, k1, space, qe, ibb, kgy]
status: 진행
kind: project
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: empirical
evidenceScope: multi-source-primary
---

# 대피 인계 — 2026-12-09

> 본 세션 (`claude/friendly-meitner-lldvar` · session …CTzs) 이 토큰을 다 써서 **서브 브랜치**에서 이어 간다
> (사용자 2026-12-09 *"잠만 지금 토큰이 다 떨어져서 우선 여기서 하는 업무 다시 서브브랜치에서 진행되게 프롬프트 줘봐 평소처럼 잘되고 다시 머지했을때 빠짐없이 인계되게"* ·
> θ 결정 질문은 *"이것도 다시 서브 브랜치에서 물어보게 해줘"*). 선례: `handoff_2026_11_25_evacuation.md` · `handoff_2026_11_20_evacuation.md` → `handoff_2026_11_23_return_to_origin.md`.
>
> **충돌 0 의 조건은 하나다 — 대피하는 동안 friendly 에 아무도 쓰지 않는다.** 이 카드의 보강 커밋 ("대피 인계 카드 2026-12-09 보강") 이 friendly 세션의 마지막 커밋이다 (그 아래 a27abafa 가 첫 카드 커밋).
> 원격 (kgy · gabia · ibb) 블록도 friendly 로 push 하지 않는다. 그러면 복귀는 `git merge --ff-only` 한 줄이다 (사용자 로컬 웹앱 메모 커밋이 끼면 ■6 의 --no-ff 갈래).
>
> ⚠ 원격 상태 마지막 실측 = **2026-12-09 오전 브리핑** (gabia · kgy watch 넷) + **kgy G8 블록 출력 12-09 12:09 KST**. 그 뒤는 사용자가 붙여 주는 출력으로만 쓴다.

## 0. 새 세션 (서브) 에 붙여 넣을 프롬프트

```text
[대피 세션 시작 — 2026-12-09 · 서브]

너는 Yonghoon-DEM-DFT 캠페인의 임시 대피 세션이다. 본 세션(브랜치 claude/friendly-meitner-lldvar)이 토큰을 다 써서
이 서브 브랜치로 옮겨 왔다. friendly 세션이 하던 일을 그대로 이어 간다. 나중에 사용자가 "돌아가자" 하면
이 브랜치를 friendly 로 빠짐없이 · 충돌 없이 되돌린다 — 그 조건이 아래 ■1 · ■5 · ■6 이다.

■ 1. 브랜치 (제일 먼저)
- 이 세션 브랜치 = 너의 시스템 지시에 적힌 개발 브랜치 (아래 <이 세션 브랜치>).
- git fetch origin claude/friendly-meitner-lldvar
- git log --oneline -4 origin/claude/friendly-meitner-lldvar → 맨 위가 "대피 인계 카드 2026-12-09 보강 — …" 커밋이어야 한다
  (그 아래 a27abafa "대피 인계 카드 2026-12-09 — …" · 2cc7b625 'DEM 03 허브 §14 …' · 4fe50299 'DEM 03 θ 개정 1 구현 …').
  카드 커밋 위에 커밋이 더 있으면 누가 올렸는지 (git log --format='%h %an %ad %s') 본다 — 사용자 로컬 웹앱 메모 (`notes: …`) ·
  litdb 정리 세션 ('litdb: …') · 사용자 회수 커밋은 정상이다 (알리기만). 그 밖의 것이면 사용자에게 묻는다. 카드 커밋이 없으면 멈추고 말한다.
- 이 세션 브랜치에 아직 내 커밋이 없으면 friendly 끝에서 시작한다:
    git checkout -B <이 세션 브랜치> origin/claude/friendly-meitner-lldvar
  (첫 push 가 non-fast-forward 로 거절되면 그 원격 브랜치에 내 커밋이 없는지 확인한 뒤에만 --force-with-lease.) 이미 내 커밋이 있으면 멈추고 묻는다.
- 브랜치를 옮겼으면 CLAUDE.md 를 다시 읽는다 (해요체 · 서버매니저 · 값 규율 · 반박 두 곳 규칙 등 전부 그대로).
- ⛔ friendly 에는 push 하지 않는다. CLAUDE.md 의 "friendly 에만 커밋/푸시" 는 이 세션에서 "friendly 에는 쓰지 않는다 · 커밋 · 푸시는 <이 세션 브랜치> 에만"
  으로 읽는다 (사용자 2026-12-09 대피 지시). friendly 반영은 ■6 대로만.
- ⛔ 원격 (kgy · gabia · ibb) 붙여넣기 블록에서 git fetch · show · checkout 할 때도 <이 세션 브랜치> 를 쓴다 (friendly 이름으로 받으면 새 커밋이 안 보인다).
  K1 worktree (kgy ~/work/k1_wt) 는 2b87799e 봉인이라 새 코드를 받지 않는다.
- PR 만들지 않는다 · force-push 는 --force-with-lease 만 · 커밋 메시지에 모델 ID 를 넣지 않는다.

■ 2. 먼저 읽을 것 (큰 파일은 grep · 부분 읽기)
- kb/projects/handoff_2026_12_09_evacuation.md ← 이 인계 카드 (§1–§6 통째로 · 짧다)
- kb/open_items.md 머리 ('지금 상태 — 2026-12-09') · 🔔 줄 (grep -n "🔔 용훈 포메이션" kb/open_items.md)
- DEM 03 허브 kb/projects/dem_request03_lpscl_gb_2026_12_07.md §12–§14
- K1 kb/projects/space_k1_alpha_T_tools_2026_12_01.md 끝 절 '## kgy G8 DFT 탐침 블록 (12-09 …)'
- 값 · 판정은 원장이 이긴다: db/governance/decisions.json · db/properties/canonical_registry.json · db/properties/citation_hazards.json

■ 3. 시작 점검 (대피 직전 friendly 실측 기대값)
  python3 tools/kb_wiki.py lint | tail -1                 # RESULT: 0 errors
  python3 tools/db/validate_canonical.py | tail -3        # 거버넌스 결정 244 · 판정 8 · 그래프 무결성 ✅ · 배선 전부 일치
  python3 tools/convention_check.py | tail -1             # RESULT: 0 위반

■ 4. 첫 답 — 이 순서로
  ① θ 결정 질문을 인계 카드 §1 원문 그대로 다시 묻는다 (사용자 12-09 "이것도 다시 서브 브랜치에서 물어보게 해줘") — 해요체 · 질문은 맨 끝 단락 하나.
  ② K1 G8 DFT 고친 블록 (카드 §2) — 가짜 HOME 시험 (양성 + 음성) 뒤 낸다. 첫 줄에 'PP 복사 · 해시 = CPU 검사용 · run 아님'.
  ③ 에이전트 B 를 이 대피 브랜치에서 처음부터 새로 낸다 (카드 §3 ①–④ · 브리프 원문 kb/projects/handoff_2026_12_09/agentB_brief.txt · 부분 패치는 적용 안 함).
  ④ 그 뒤 카드 §3 · §4 순서 (ibb R0 탐침 블록은 FF 전에 내도 되는지 사용자에게 먼저 묻는다).

■ 5. 머지 충돌을 안 만드는 규칙
- ⛔ 손대지 않는다: db/file_comments.json · db/file_highlights.json · db/note_images/ (사용자 로컬 웹앱이 friendly 에 쓴다) · litdb 정리 세션이 만든 digest · 그림.
- 생성 파일은 손으로 고치지 않는다 — kb/index.md (python3 tools/kb_wiki.py index) · kb/reviews/INDEX.md (python3 tools/kb_wiki.py reviews --write).
- litdb 공유 표 (INDEX.md · comparison_vs_ours.md · figures/_sources.json · pdf_map.tsv · _curation/wishlist.md) 는 행을 덧붙이기만 한다.
- kb/open_items.md: ⏭ 머리는 '지금 상태' 목록 꼴 — 줄을 고치고, 밀려난 상태는 접힌 '지난 갱신 기록' 맨 위로 옮긴다. 그 밖의 절은 '⏩ **날짜**: …' 로 덧붙인다. 🔔 는 처리되면 ✅.
- db/governance/decisions.json: 내가 다루는 결정만 · ratification 이 있는 결정은 내용을 안 바꾼다 (digest) — 새 사실은 새 결정이나 runlog. digest 는 webapp/canonical.py::decision_digest.
- runlog · 카드 JSON 은 새 키를 덧붙인다 · 파일마다 원래 indent · ensure_ascii=False.
- 이 카드 §6 '서브 세션 기록' 에 커밋 · 결정 · 원격 잡 (JOBID · 시각) 을 그때그때 덧붙인다 — 복귀 때 이 절이 인계 목록이다.

■ 6. 복귀 (사용자가 "돌아가자" 할 때)
- 이 세션이 kb/projects/handoff_<날짜>_return_to_origin.md 를 쓴다 (선례 handoff_2026_11_23_return_to_origin.md) — §0 에 friendly 세션용 프롬프트 · 원격 상태 (마지막 실측 시각) · 이 세션에서 바뀐 원장 목록.
- 먼저 가상 머지로 충돌을 잰다 (아무것도 안 바꾼다):
    git fetch origin claude/friendly-meitner-lldvar <이 세션 브랜치>
    git merge-tree --write-tree origin/claude/friendly-meitner-lldvar origin/<이 세션 브랜치> | tail -5   # 충돌 줄이 없어야 한다
- friendly 가 이 카드 커밋에서 안 움직였으면: friendly 쪽에서 git merge --ff-only origin/<이 세션 브랜치> 한 줄 (충돌 0).
- friendly 가 움직였으면 (메모 커밋 등): 이 세션 브랜치에서 먼저 git merge --no-ff origin/claude/friendly-meitner-lldvar →
  생성 파일 충돌은 도구로 다시 만들고 · litdb 표 · open_items 는 양쪽 행을 다 남기고 → lint 0 · validate ✅ · convention 0 → push →
  그 다음 friendly 쪽은 git merge --ff-only origin/<이 세션 브랜치> (friendly 에서 rebase · force 금지).
- 로컬 웹앱 안내: 로컬 체크아웃을 대피 브랜치로 옮겼으면 git switch claude/friendly-meitner-lldvar && git pull --ff-only.
```

## 1. θ 결정 (DEM 03 · 1저자 = 사용자) — 첫 답에서 다시 묻는다

근거: 허브 §14 · 원자료 `db/raw/dem_req03_gb_theta_checks_2026_12_09/` (README 에 표 · 명령 · sha256) · 구현 4fe50299.
요점: comp1 V0 쌍결정을 θ 카드 개정 1 규칙으로 만들면 다섯 면 (111 · 112 · 210 · 110 · 100) × rot · ref 모두 후보 0 (Σ3 (111) 포함) → 개정 1 '후보_0' = 사용자에게 묻는다.
rot = ③ 쌍극자 (알갱이 |p|/A ≥ 0.099 e/Å · 문턱 0.001) · ref = ④ 두 입계를 잇는 등거리 변환이 0.5 Å 안에도 없음 ((111) 481/481 · (112) 62/62 · (210) 12/12).

사용자가 본 보고 원문 (friendly 12-09 · 사용자가 대피 직전 다시 붙여 줌 *"이거 관련해서 서브 브랜치에서 이어서 얘기할 수 있도록 잘 인계해줘"*) —
**서브 세션은 이 글에서 이어서 얘기한다** (첫 답에서 맨 끝 질문을 다시 묻는다):

> **확인한 것**
> - 시험 넷을 다시 돌렸고 다 통과했어요 (110/110 · 147/147 · 84/84 · 59/59).
> - 후보 수를 처음부터 다시 셌더니 커밋된 파일과 같았어요. 만든 시각만 달라요.
>
> **결과: 다섯 면 × 두 꼴 모두 후보가 0 개예요 (Σ3 (111) 포함)**
>
> 쌍결정 셀 하나에는 입계가 둘 들어가요. 그래서 우리 규칙은 두 가지를 요구해요. 셀 전체 쌍극자가 0 이어야 하고 (③), 두 입계가 같은 입계여야 해요 (④). 그래야 셀 에너지를 입계 하나의 값으로 나눌 수 있어요.
> - **rot (법선 둘레 180° 회전)**: 아홉 끝면이 다 ③ 에서 걸려요. 알갱이 쌍극자가 가장 작은 경우도 0.099 e/Å 라 문턱 0.001 e/Å 의 백 배가 넘어요. 이 면들은 comp1 에서 극성 면이라, 끝면을 골라서는 못 넘어요.
> - **ref (입계면 반사)**: 쌍극자는 저절로 0 이 돼요. 대신 두 입계가 '위 끝면끼리' 와 '아래 끝면끼리' 라서 서로 다른 입계예요.
>   - 겹치지 않는 경우 전부에서, 한 입계를 다른 입계로 보내는 대칭 연산이 없어요. 문턱을 열 배인 0.5 Å 로 풀어도 마찬가지예요 ((111) 481/481 · (112) 62/62 · (210) 12/12).
>   - 그래서 문턱을 풀어서 해결될 문제가 아니에요.
> - Xie 의 공개 쌍결정도 ③ · ④ 를 다 넘지는 못해요.
>
> 2 단계 (010 · 111 · 110 쌍정 이완) 는 이 결과와 상관없어요. 에이전트 B 는 아직 코드를 읽는 중이에요. 끝나면 리뷰한 뒤 ibb R0 탐침 블록을 드릴게요. kgy K1 G8 탐침 블록은 그대로 실행을 기다리고 있어요.
>
> **정하실 것 (θ · 1저자 = 사용자)**
> - **(가) 'θ 없음' 으로 닫기**
>   - 12-08 에 정하신 규칙 *"못 넘으면 'θ 없음' 으로 닫습니다"* 그대로예요.
>   - 비용이 들지 않고, ibb 는 2 단계로 가요. agy FF 반박도 2 단계 이완 입력만 보면 돼요.
>   - 허용 문장은 'comp1 모델로는 쌍극자 0 과 두 입계 같음을 함께 만족하는 쌍결정을 만들 수 없어 θ 의존성을 보고하지 않는다' 꼴이 돼요. 'θ 의존성이 없다 · 작다' 는 금지예요.
> - **(나) 만들기 규칙 고치기 (결과 전 개정 2)**
>   - 두 입계가 다른 셀의 평균값을 허용하거나, 끝면 원자를 옮겨 쌍극자를 없애는 길이에요.
>   - 도구 작업과 반박 한 차례가 더 들고, V3 · V3b 를 다시 정의해야 해요.
>   - 원자를 옮기면 어느 원자를 옮길지 고르는 규칙이 새로 필요해서 보고량이 다시 애매해져요. 그렇게 해도 후보가 0 일 수 있어요.
> - **권고: (가)**. A 가 남긴 나머지 질문 여덟 개 (V3b 읽기 등) 는 (나) 를 고르실 때만 여쭐게요.
>
> θ 를 (가) 'θ 없음' 으로 닫을까요, 아니면 (나) 만들기 규칙을 고치는 개정 2 로 갈까요?

- ⚠ 원문의 상태 줄은 그 뒤 바뀌었다 — '에이전트 B 는 아직 코드를 읽는 중' → 대피로 멈춤 · 새로 한다 (§3) / 'K1 G8 탐침 블록은 실행을 기다리고' → 사용자가 돌렸고 ④ 에서 멈춤 (§2). 다시 물을 때 이 두 줄은 지금 상태로 고쳐 말한다.
- 보강 (대피 직전): ④ 0.5 Å 진단을 다섯 면 다 돌렸다 — (111) 481/481 · (112) 62/62 · (210) 12/12 · **(110) 300/300 · (100) 794/794** (스크립트 · 결과 `db/raw/dem_req03_gb_theta_checks_2026_12_09/equal_gb_0p5A/` · README 덧붙임 절).
- 이어서 나올 만한 질문과 근거 (값은 0 건 — 구조만이라 W · σ 숫자는 이 대화에 없다):
  - *rot 은 왜 쌍극자가 남나* → 끝면 아홉의 알갱이 쌍극자 `counts.csv` `dipole_e_per_A` (면마다 최소 0.099 ((112)) – 0.372 ((111)) e/Å) · rot 은 두 알갱이 쌍극자가 더해진다 (README '읽는 법').
  - *ref 의 두 입계는 왜 다른가* → 반사 꼴은 입계 하나가 '위 끝면과 그 거울상', 다른 하나가 '아래 끝면과 그 거울상' 이라 위 · 아래 끝면이 같은 면이 아니면 다른 입계다 · 0.5 Å 진단 표.
  - *Xie 는 어떻게 했나* → Xie 공개 구조 셋의 ③ · ④ 수치 (허브 §13 · §14: 110 ③ +0.0140 e/Å · 010 ④ 는 0.2 Å 에서야 · 111 ④ 0.0314 Å) — 우리 규칙이 더 엄격하다는 것만 말한다. Xie 가 왜 그렇게 만들었는지는 원문 대조 전이라 추측하지 않는다.
  - *(나) 를 고르면 구체적으로* → ⓐ 평균 σ̄: ref 꼴에서 ⑤ 를 넘은 경우를 그대로 두고 두 입계 에너지의 평균을 보고 (두 입계의 방위차 θ 는 같다 — 같은 CSL · 끝면만 다름) · V3 는 어느 입계를 가를지 정해야 해서 W_sep 이 둘이 된다.
    ⓑ 끝면 재배치: 극성 끝면의 Li 일부를 반대쪽으로 옮겨 쌍극자 0 — 옮길 Li 를 고르는 규칙 (예: UMA 최저 에너지) 이 '상태 여럿 → 선택 규칙' 이 된다 (CLAUDE.md 계산 규율 · 보고량 카드). 둘 다 결과 전 개정 2 + 반박 한 차례.
  - *닫으면 DEM 약속은* → DFT 약속 = Σ1 쌍정 W_sep (1 단계 강체 010_0.25 끝 · 2 단계 이완 010 · 110 · 111) — 영향 없다. θ 는 12-08 1저자가 '닫기 전에 UMA 길을 먼저' 로 덧붙인 것 (`D-2026-12-08-dem-req03-gb-theta-uma` · 개정 1 `D-2026-12-09-dem-req03-gb-theta-uma-amend1` '후보_0').

- (가) 이면: 마감 기록 `db/properties/dem_req03_gb_theta_closed_<날짜>.json` (확정 = 후보 0 · 허용 문장 · 금지 문장 · 재개 조건) · 결정 (proposed → 사용자 비준) · 허브 §15 · open_items · FF 요청서 범위를 2 단계 이완 입력으로 줄임 · DEM 에 알릴지는 사용자 몫.
- (나) 이면: 개정 2 카드 초안 (결과 전) + 아래 A 의 질문 2–9 를 묻는다.
- 에이전트 A 가 남긴 질문 2–9 (원문 요지): ② V3b '(꼴 × 끝면) 최저 셋' 을 순위 전체 앞 셋으로 읽음 — 묶음마다 하나씩인지 · ③ ③ 을 알갱이 표지로 펼친 z 로 읽음 (지금 0 과 무관) ·
  ④ 섞이는 끝면 (δ 0 에서 입계 1 이 안 갈림 · 면마다 5–9) 은 기록만 — ①–④ 에서 뺄지 · ⑤ D3 는 V3b 게이트 밖 기록만 · ⑥ H_TIE 1e-6 Å (근접 높이 3.7e-5 · 3.7e-4 Å 를 다른 나눔으로 자름 · 대칭 같은 나눔 안 합침) ·
  ⑦ R0 두 번 채우기 (탐침 전 none · 뒤 `--r0_from` 으로 새 폴더) · ⑧ R1 다시 돌리기 입력은 안 만듦 (v3b-judge 가 종료 3 으로 알림) · ⑨ V3b 입력 = write_input 에서 tprnfor 만 뺌 (δ 0 · k = ceil(20 Å/|a|)).
  그 밖에 A 가 확인을 부탁한 것: V3b 에서 '섞이는 끝면' 을 빼지 않고 표지만 달아 셋 다 씀 (0b9f7ec3 은 뺐다).

## 2. K1 G8 DFT 탐침 — ④ 에서 멈춤 (유사포텐셜 경로) · 고친 블록 필요 (트랙 우주배터리 · 1저자 = 사용자)

- 사용자 출력 12-09 12:09 KST: ① ✓ (GPU 3,995 / 24,576 MiB) · ② ✓ 2b87799e · 지문 넷 · ③ 입력 10 점 생성 (`~/work/runs/k1_alpha_kgy_2026_12_07/g8_dft/k1g8_*/scf.in`) ·
  ④ DRY_RUN: GPU 빌드 → 랭크 1 · MPI = `~/apps/openmpi-4.1.6` · **⛔ 유사포텐셜 없음 넷** `/home/kgy/work/pseudo/{cl_pbe_v1_4_uspp_F,li_pbe_v1_4_uspp_F,P_pbe-n-rrkjus_psl_1_0_0,s_pbe_v1_4_uspp_F}.UPF` → 시작 안 함 · tmux k1g8 안 띄움 · **계산 0**.
- 원인: G8 DFT 틀 `runs/static_ab/a/scf.in` = `pseudo_dir='/home/kgy/work/pseudo'` + **밑줄 표기** 이름 (`k1_alpha.py` 는 pseudo 를 안 건드리고 틀 그대로 복사).
  `runs/static_ab/manifest.json` `pp_sha256_reference`: *"기준은 내용 해시 · 파일명은 기계에서 맞춘다 — scf.in 은 고치지 않는다"* — 그런데 kgy 에 그 밑줄 이름 파일을 만든 적이 없다.
  점 표기 사본은 kgy `$HOME/work/pseudo_wadu` · `$HOME/work/pseudo_b2o3s9` (12-01 블록이 gabia 에서 받아 해시 대조) · 원본 gabia `/data/work/pseudo` (kgy → gabia scp 비밀번호 없이 됨 · CLAUDE.md).
  실행기 `tools/doping/run_force_check_scf.sh:318` 은 `-f` 존재만 본다 (내용 해시 안 봄) → **블록이 해시를 봐야 한다**.
- 고친 블록 (만들 것 · 원 블록 = K1 문서 끝 절):
  ① 상태 = k1_q 없음 · k1g8 없음 · GPU ≤ 8,000 MiB · `$D` 에 `k1g8_*/scf.in` 10 개 · **출력 0** (한 번도 안 돎 — `$D` 가 이미 있으니 원 블록 ① '새 폴더' 대신 이 꼴) ·
  ② 판 · 지문 넷 (원 블록 그대로) ·
  ③ PP 넷 (CPU 검사용): `/home/kgy/work/pseudo/<밑줄 이름>` 이 없으면 점 표기 사본 (`pseudo_wadu` → `pseudo_b2o3s9` → gabia scp 순) 을 **`cp -n`** 으로 밑줄 이름에 복사 →
     넷 다 sha256 = static_ab manifest 값 (li 02cc4b38… · P 2d112dfe… · s 84ad7318… · cl 5b1ebdea… — 전체 64 자는 manifest `pp_sha256_reference.files`) 아니면 멈춤 ·
     밑줄 파일이 이미 있는데 해시가 다르면 덮지 않고 멈춤 (공유 폴더 · 남의 잡) ·
  ④ DRY_RUN · ⑤ 띄움 (원 블록 그대로).
  가짜 HOME 시험: 양성 1 + 음성 (사본 해시 다름 · 밑줄 파일 있는데 해시 다름 · `$D` 에 출력 있음 · scf.in 9 개 · 원 블록 음성들) 뒤 낸다. 시험 결과 · 블록은 K1 문서에 새 절로.
- 끝난 뒤 (사용자가 '완료 10 / 10 · 문제 0' 붙이면): g8-table → g8 --choose_M → g8-inputs --M 20|40 → 실행기 (끝난 점 건너뜀) → g8-table → `ledger-add --run_id g8_dft --gpu_h X --status done` → 큐 재시작 (K1 문서 '다음' 절).
  C3 · G7 은 카드 쓰임 재확인 + 사용자 결정 뒤.

## 3. DEM 03 2 단계 — 에이전트 B 일 다시 (friendly 에서 중단)

- B = friendly 에서 돌던 도구 에이전트: 분리 개정 5 구현 · 개정 1 B (입력 다시 만들기 `db/inputs/dem_req03_gb_relax_2026_12_08/`) · r0-fill. 대피하면서 **멈췄다** —
  그때까지 `tools/wad/gb_rigid_separation.py` 만 고치는 중이었다 (시험 · 커밋 전 · 1,307 줄 + / 927 줄 −).
  브리프 원문 `kb/projects/handoff_2026_12_09/agentB_brief.txt` · 부분 패치 `kb/projects/handoff_2026_12_09/agentB_partial.patch` (기준 74c1bb9c · **적용 안 한 참고용** — 미완성이다).
- **B 는 새 대피 브랜치에서 처음부터 새로 한다** (사용자 12-09 *"그 B도 새로운 대피 브랜치에서 새로 할 수 있게"*):
  ① 대피 브랜치 끝 (이 카드 커밋 · A 의 4fe50299 포함) 에서 새 에이전트를 낸다 — Agent 도구 · `isolation: "worktree"` · 백그라운드 · 프롬프트 = `agentB_brief.txt` 의 text 블록 그대로
     (바꿀 것: 기준 커밋 '74c1bb9c' → 대피 브랜치 끝 · scratch 경로는 새로). A 의 파일 (gb_csl_bicrystal.py · gb_theta_uma.py · run_gb_theta_uma_ibb.sbatch) 은 B 가 안 건드린다.
  ② 부분 패치는 적용하지 않는다 (미완성 · B 가 어디까지 왔는지 볼 때만 연다).
  ③ B 가 끝나면 메인이 다시 돌린다: selftest · 실행기 시험 · watch selftest · 1 단계 봉인 시험 · convention 0 · (P0 · P1 고침이면) 변이 전수 → 커밋 · push (대피 브랜치) → 허브 §15 · open_items · 카드 §6 기록.
  ④ 그 다음 아래 ibb R0 탐침 블록 — FF 전에 낼지 먼저 묻는다.
- 그 다음 ibb R0 탐침 블록: 010 N=3 · 111 N=3 · 110 N=3 과 N=4 · `--qos=rtx3090-5` · `-N 1` · 장마다 CPU 4–8 · `PROBE=1` · 문턱 셋 (sha256 = 검수본 · pseudo md5 · 같은 이름 잡 없음) ·
  가짜 HOME 시험 · watch `watch -n 30 'KIND="R0 탐침" bash $HOME/work/ibb_jobs/watch_qe_chain_ibb.sh <JOBID>'` · 서버매니저 ⑤ 화면.
  ⚠ 허브 §12 '**ibb 잡은 agy 반박 뒤** (사용자 12-08 밤)' — 탐침 (에너지 안 남김 · 단계마다 ≤ 6 분) 을 FF 전에 내도 되는지 **사용자에게 먼저 묻는다** (권고 + 근거).
- → r0-fill → agy FF (§4) → 대조 → 2 단계 3 잡 (010 · 111 · 110) (+ θ 2 잡은 θ 결정이 (나) 일 때만).

## 4. agy FF 반박 요청서 (진행 중)

- `kb/reviews/agy_FF_prompt_dem03_gb_theta_stage2_tools_2026_12_08.md` §4–§5 채우기 (입력 · 질문) → 요청서 지시대로 보냄 (반박 두 곳 규칙 확인 · agy 판정은 ⚑보조) → 반입 · 대조표 → 제출.
- θ 를 닫으면 범위가 2 단계 이완 입력 (+ 실행기 · 감시 · R0 탐침 모드) 으로 준다.

## 5. 원격 상태 (마지막 실측 12-09)

- gabia: b2o3 자리 DFT bsite_s2 — Li2S · Li3PS4 수렴 · r1_BMP_04_OB 124 스텝 수렴 · r2_BMLi_01_OB BFGS 59 진행 · 36,670 MiB · 99 % / b2o3_bo 사슬: bsite_s2 대기 → 다음 rx_FP_cfg0019 · 디스크 52 %.
- wad_agc_li_u: 12-02 가드 ③ 멈춤 그대로 (thick__B6__bound · P5 56/57).
- kgy: K1 큐 k1_q 없음 · G8 DFT [멈춤] → §2 · 바깥 잡 g8_dft ledger-add 대기 · 53.29 / 450 GPU-h.
- ibb: GPU 5 장 · cpu-60 비어 있음 (사용자 12-09) · hit2 CPU 빔 (우리 일 없음 · GPU 없음 → QE run 없음).

## 6. 이 세션이 대피 직전에 한 것 (12-09) · 서브 세션 기록

- friendly 12-09: 17ebc444 결과 전 개정 (권고대로 · θ 개정 1 · 분리 개정 5) · 74c1bb9c R0 탐침 모드 · 68fbdb79 K1 G8 탐침 블록 + open_items ⏭ · 4fe50299 θ 개정 1 구현 + 후보 수 · 2cc7b625 허브 §14 · 이 카드 커밋.
- 에이전트 A (θ) 끝 · 메인이 시험 넷 · 후보 수 재실행 확인 뒤 커밋 / 에이전트 B 멈춤 (§3).
- 나중: Li₂S 양극 도핑 0 단계 (gabia 12-18 무렵까지 바쁨) · litdb lab 블록 (사용자 대기) · SDCP 인용 점검 닫음 (DEM 세션이 다시 오면 본다).
- **서브 세션 기록** (서브 세션이 여기에 덧붙인다 — 커밋 · 결정 · 원격 잡):
  - **12-09 서브 시작** — 브랜치 `claude/evac-2026-12-09` (12-02 사용자 선택 · 날짜 이름 선례 09-28 – 12-02 — 시스템 지시의 `main` 은 'Initial commit' 하나뿐이라 쓰지 않음) · friendly 끝 `1d3deda75` (카드 보강 커밋 · 위에 커밋 없음) 에서 `checkout -B` · CLAUDE.md 다시 읽음 · 시작 점검 = 기대값 (lint 0 errors · 결정 244 · 판정 8 · 그래프 ✅ · 배선 일치 · 규약 0 위반).
  - **에이전트 B 다시 냄 (12-09 · 서브)** — worktree 격리 · 백그라운드 · 프롬프트 = `agentB_brief.txt` text 블록 그대로 + 머리 (기준 = `1d3deda75` · 부분 패치를 읽지도 쓰지도 않는다 · scratch 새로) · 답 대기.
    기준선 (`1d3deda75` · 메인 실측): `gb_rigid_separation.py --selftest` 52/52 + relax 146/146 · `test_run_gb_relax_ibb.sh` 126/126 · `watch_qe_chain_ibb.sh --selftest` 116/116 · 1 단계 봉인 `test_run_gb_sep_ibb.sh` 36/36 ·
    ⚠ `gb_relax_mutations.py --selftest` **30/31** — 실행기 손 변이 셋 ('pw.x -nk 1 → 2' · 'mpirun -np NGPU → 1' · '성공 뒤 tmp_ 안 지움') 이 두 곳에 걸림 (74c1bb9c R0 탐침 모드가 같은 글을 한 번 더 넣은 듯) → B 범위라 B 에게 알림 (고쳐서 보고).
  - **K1 G8 고친 블록 (12-09 · 서브)** — K1 문서 `kb/projects/space_k1_alpha_T_tools_2026_12_01.md` '## kgy G8 DFT 탐침 블록 — 고친 판' 절 · 시험 `tools/space/test_k1g8_block.sh` (블록을 문서에서 그대로 읽음) **87/87** · 변이 **17/17 빨강** · 사용자 실행 대기 · 12:44 KST 감시 (사용자 붙임) = k1_q 없음 · G8 DFT [멈춤] · GPU 3.9 / 24 GB · 누적 53.29 / 450 GPU-h (원격 마지막 실측 = 이 줄).
  - **θ 결정** — 서브 첫 답 (용훈 포메이션 · 사용자 12-09 *'하고서 용훈 포메이션'* · θ 보고에 *'이거에 대해서도 설명해줘'*) 에서 설명 + (가)/(나) 다시 물음 · 답 대기 · 결정 원장 안 건드림.
  - 원격 잡: 서브가 낸 잡 0 (ibb · gabia · kgy 에 아무것도 안 냄 · K1 고친 블록은 사용자가 돌린다).
  - 커밋 `0ea9488fb` (K1 고친 블록 · `tools/space/test_k1g8_block.sh` · 이 절 · open_items) → `claude/evac-2026-12-09` 첫 push (새 원격 브랜치). 미추적 `.claude/worktrees/` (B 의 worktree) 는 커밋하지 않고 `.git/info/exclude` 에만 넣음 (저장소 안 바뀜).
  - **원격 잡 (kgy) — K1 G8 DFT 탐침 12-09 12:56 KST 띄움 (사용자)**: 고친 블록 ①–⑤ 통과 · PP 넷 ← `~/work/pseudo_wadu` · tmux `k1g8` · 10 점 ≈ 1.5 h · 입력 지문 `f4290f2fae9df163` · 감시 `watch -n 30 'bash $HOME/work/k1_wt/tools/doping/watch_force_check.sh $HOME/work/runs/k1_alpha_kgy_2026_12_07/g8_dft; …'` (K1 문서 '고친 판' 절). 끝나면 `ledger-add --run_id g8_dft` · 큐 다시 (사용자 블록).
  - **결정 (사용자 12-09 *'나머지는 권고대로'*)**: ibb R0 탐침은 agy FF 반박 **전에** 낸다 (B 리뷰 · 커밋 뒤) — 허브 §15. 결정 원장 항목은 안 만듦 (§12 의 '반박 뒤' 규칙도 허브 · open_items 에만 있다).
  - 컨테이너 재시작 (12-09) → 에이전트 B 멈춤 → 같은 worktree (`.claude/worktrees/agent-…` · 변경 `gb_rigid_separation.py` +35/−16 · scratch 그대로) 에서 이어 돌림.
  - θ: 사용자 *'(나)를 하면 손해가 있어?'* → 답 (비용 · 위험 · (가) 가 내려놓는 것) 하고 다시 물음 · 답 대기.
  - 원격 마지막 실측 = **kgy 12-09 13:01 KST** (사용자 붙임): K1 G8 첫 점 `k1g8_T253.15_s12500` SCF 반복 3 회 (시작 12:56) · 나머지 9 대기 · 문제 0 · GPU 11,664 / 24,576 MiB (우리 pw.x ≈ 7.7 GB · 남의 것 3.95 GB 포함).
  - **결정 θ = (나)** (사용자 12-09 *'그래도 해보는게 낫지 않을까? 나로 가자'*) — 개정 2 초안의 고를 거리를 권고와 함께 물음 · θ 카드 키 `⏩_사용자_결정_2026_12_09_후보_0_뒤` · 허브 §15. 결정 원장 항목은 개정 2 비준 때 (proposed → active).
  - **결정 θ 개정 2 비준 (사용자 12-09 '권고대로')** — θ 카드 키 `⏩_개정_2_2026_12_09_결과_전` · `D-2026-12-09-dem-req03-gb-theta-uma-amend2` (active · 결정 245 · digest 9ba8844f…) · 허브 §15 · 다음 = 에이전트 C (θ 도구) · 반박 FF / FG 로 나눔.
  - **에이전트 스냅숏 (사용자 '재시작돼도 휘발되지 않게 bundle 같은 걸로')** — `kb/projects/handoff_2026_12_09/{agentB,agentC}_wip_snapshot/` (worktree.patch · scratch.tar.gz · MANIFEST.json) · 스크립트 `kb/projects/handoff_2026_12_09/wip_snapshot.sh` (대상 = B · C) · 10 분마다 바뀌었을 때만 한 커밋 · push (백그라운드 되풀이 · 최대 2 h 뒤 다시 건다) · 첫 B `d69dc8273` 13:08 · B + C `262f35775` 13:33 KST · 되살리기 시험 (B) 통과.
  - **에이전트 C 냄 (12-09 · 서브)** — θ 개정 2 도구 (gb_csl_bicrystal · gb_theta_uma · θ 실행기 · 감시 · 시험 · 새 원자료 폴더 `db/raw/dem_req03_gb_theta_checks_2026_12_09_amend2/`) · 기준 `9e66a6939` · worktree 격리 · 백그라운드 · B 의 파일은 안 건드림 · 답 대기.
    복귀 · 새 컨테이너에서 B 를 되살릴 때: `git worktree add --detach <폴더> 1d3deda75 && git -C <폴더> apply --binary worktree.patch` · scratch 는 `tar -xzf`. B 의 진짜 커밋이 들어가면 이 폴더는 지운다 (기록은 git 에).
    ⚠ 메인 커밋은 `flock .git/wip_snapshot.lock` 으로 스냅숏과 줄 세운다.
