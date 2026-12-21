---
title: "대피 인계 — 2026-12-16 (friendly 세션 토큰 소진 · 서브 브랜치 · 머지 때 충돌 0 · GL 고친 묶음 둘 검토 · 합침 · θ V1 핀 다시 · 402147 바이트 대조 · kgy V1 블록 · 111 감시)"
date: 2026-12-16
updated: 2026-12-16
tags: [handoff, session, evacuation, branch, merge, dem, gb, theta, ibb, kgy, review, li2s, mutation]
status: 준비 끝 — 에이전트 A · B 패치 · 보고 반입 (검토 전) · 서브 세션 프롬프트 §0
kind: project
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: empirical
evidenceScope: multi-source-primary
---

# 대피 인계 — 2026-12-16

> 본 세션 (`claude/friendly-meitner-lldvar` · session …CTzs) 이 토큰을 다 써서 **서브 브랜치**에서 이어 간다
> (사용자 2026-12-16 *"에이전트 끝나고 잘 push 한다음에 그 작업은 지금 토큰이 다 떨어져서 서브 브랜치에서 진행될 수 있게 평소처럼 프롬프트 잘해서 넘어가자"*).
> 선례: `handoff_2026_12_09_evacuation.md` → `handoff_2026_12_15_return_to_origin.md`.
>
> **충돌 0 의 조건 — 대피하는 동안 우리 (계산 쪽) 는 friendly 에 쓰지 않는다.** 이 카드의 커밋 ("대피 인계 카드 2026-12-16 — …") 이 friendly 세션의 마지막 커밋이다.
> 원격 (ibb · kgy · gabia) 블록도 friendly 로 push 하지 않는다. friendly 가 안 움직이면 복귀는 `git merge --ff-only` 한 줄이다.
> ⚠ **friendly 에 직접 쓰는 다른 쪽이 있다** — 발표 교정 앱 세션 (`apps/speech-coach/` 만 · 12-16 에 커밋 4 개를 올려 이 세션 push 가 한 번 거절됐다 → `06f4403f6` 로 병합) · 사용자 로컬 웹앱 메모.
> 둘 다 우리 파일과 안 겹쳐서 ■6 의 --no-ff 갈래로 충돌 없이 합쳐진다.
>
> ⚠ 고친 묶음 두 갈래 (에이전트 A · B) 는 **검토 전**이다. 이 세션은 에이전트 커밋을 friendly 에 합치지 않고 **패치 파일**로만 넘긴다 (`kb/projects/handoff_2026_12_16/`) —
> 검토 · 합침 · 시험 · 핀 다시는 서브 세션 몫이다.
> 이 세션이 확인한 것은 두 패치가 A → B 순서로 깨끗이 붙는 것과 핀 다시 쓰기 결과뿐이다 (§1-1 ✔) — 시험 · 변이 수는 에이전트 실측이다.
>
> ⚠ 원격 상태 마지막 실측 = **ibb watch 12-16 22:16:15 KST** (사용자 붙여 넣음) · **kgy S0-1 12-16 19:17 KST** (148/2201 배치). 그 뒤는 사용자가 붙여 주는 출력으로만 쓴다.

## 0. 새 세션 (서브) 에 붙여 넣을 프롬프트

```text
[대피 세션 시작 — 2026-12-16 · 서브]

너는 Yonghoon-DEM-DFT 캠페인의 임시 대피 세션이다. 본 세션(브랜치 claude/friendly-meitner-lldvar)이 토큰을 다 써서
이 서브 브랜치로 옮겨 왔다. friendly 세션이 하던 일을 그대로 이어 간다. 나중에 사용자가 "돌아가자" 하면
이 브랜치를 friendly 로 빠짐없이 · 충돌 없이 되돌린다 — 그 조건이 아래 ■1 · ■5 · ■6 이다.

■ 1. 브랜치 (제일 먼저)
- 이 세션 브랜치 = 너의 시스템 지시에 적힌 개발 브랜치 (아래 <이 세션 브랜치>).
- git fetch origin claude/friendly-meitner-lldvar
- git log --oneline -12 origin/claude/friendly-meitner-lldvar → "대피 인계 카드 2026-12-16 — …" 커밋이 맨 위여야 한다. 그 아래에 이 세션 커밋
  06f4403f6 (발표 교정 앱 커밋 병합) · b0cd0479b '인계 폴더 2026-12-16: 에이전트 B 패치 …' · 31d0f364e '대피 인계 카드 2026-12-16 (초안) …' · abd866651 'kb lint: catch unmarked cascade 47 …' ·
  dc3f2bc77 'cascade 47 memo …' · ab750911f 'DEM 03: record GL answers …' · e5128252f 와 발표 교정 앱 커밋 4 개 (849b14e74 … 2f0aaa05e) 가 날짜 순으로 섞여 보인다.
  카드 커밋 위에 커밋이 더 있으면 누가 올렸는지 (git log --format='%h %an %ad %s') 본다 — 발표 교정 앱 ('발표 교정 앱: …' · apps/speech-coach/ 만) · 사용자 로컬 웹앱 메모 (`notes: …`) ·
  litdb 정리 세션 ('litdb: …') · 사용자 회수 커밋은 정상이다 (알리기만). 그 밖의 것이면 사용자에게 묻는다. 카드 커밋이 없으면 멈추고 말한다.
- 이 세션 브랜치에 아직 내 커밋이 없으면 friendly 끝에서 시작한다:
    git checkout -B <이 세션 브랜치> origin/claude/friendly-meitner-lldvar
  (첫 push 가 non-fast-forward 로 거절되면 그 원격 브랜치에 내 커밋이 없는지 확인한 뒤에만 --force-with-lease.) 이미 내 커밋이 있으면 멈추고 묻는다.
- 브랜치를 옮겼으면 CLAUDE.md 를 다시 읽는다 (해요체 · 서버매니저 · 값 규율 · 반박 두 곳 규칙 · 코드 규율 '전수 변이는 P0 · P1' 등 전부 그대로).
- ⛔ friendly 에는 push 하지 않는다. CLAUDE.md 의 "friendly 에만 커밋/푸시" 는 이 세션에서 "friendly 에는 쓰지 않는다 · 커밋 · 푸시는 <이 세션 브랜치> 에만"
  으로 읽는다 (사용자 2026-12-16 대피 지시). friendly 반영은 ■6 대로만.
- ⛔ 원격 (ibb · kgy · gabia) 붙여넣기 블록에서 git fetch · show · worktree 할 때도 <이 세션 브랜치> 를 쓴다 (friendly 이름으로 받으면 새 커밋이 안 보인다).
  ibb 의 111 은 이미 도는 잡이라 받는 코드가 없다 · kgy S0-1 은 li2s_screen d0292a02 고정이라 그 파일을 고치지 않는다 (S0 회수 뒤에).
- PR 만들지 않는다 · force-push 는 --force-with-lease 만 · 커밋 메시지에 모델 ID 를 넣지 않는다.

■ 2. 먼저 읽을 것 (큰 파일은 grep · 부분 읽기)
- kb/projects/handoff_2026_12_16_evacuation.md ← 이 인계 카드 (§1–§5 통째로)
- kb/projects/handoff_2026_12_16/ 의 agentA_report.txt · agentB_report.txt (에이전트 최종 보고 원문 · 그 안의 로그 · worktree 경로는 대피 전 컨테이너에만 있었다 — 여기엔 없다)
- 대조표 kb/reviews/claude_GL_reconcile_dem03_gb_rerun_theta_kgy_2026_12_16.md (R1–R23 · §5 사용자 답 · §6 다음 순서)
- DEM 03 허브 kb/projects/dem_request03_lpscl_gb_2026_12_07.md §27–§28-4
- 결정 D-2026-12-16-dem-req03-gbrlx010-rerun-r1-amend2-legacy-parent (db/governance/decisions.json · active)
- kb/open_items.md 머리 ('지금 상태 — 2026-12-16') · 🔔 줄 (grep -n "🔔 용훈 포메이션" kb/open_items.md)
- 값 · 판정은 원장이 이긴다: db/governance/decisions.json · db/properties/canonical_registry.json · db/properties/citation_hazards.json

■ 3. 시작 점검 (대피 직전 friendly 실측 기대값)
  python3 tools/kb_wiki.py lint | tail -1                 # RESULT: 0 errors
  python3 tools/kb_wiki.py --selftest | grep -cE "selftest PASS"   # 4 (env · reviews · paths · pool47)
  python3 tools/db/validate_canonical.py | tail -3        # 거버넌스 결정 255 · 판정 8 · 그래프 무결성 ✅ · 배선 전부 일치
  python3 tools/convention_check.py | tail -1             # RESULT: 0 위반

■ 4. 첫 답 — 이 순서로
  ① 에이전트 패치 둘을 이 브랜치에 얹는다 (카드 §1 ①) — 충돌 · 실패가 나면 거기서 멈추고 말한다.
  ② 검토 (카드 §1 ②) — 대조표 R 항목마다 고쳐졌는지 코드로 보고 · 에이전트 시험 · 전수 변이를 다시 돌려 보고 수와 맞춘다 (P0 · P1 이라 전수).
  ③ θ V1 핀 다시 · 블록 지문 · 402147 실물 바이트 대조 (카드 §1 ③ ④ — ④ 가 다르면 r1 을 내지 않고 묻는다).
  ④ 커밋 · push (이 세션 브랜치) → 사용자에게 한 번에: 고친 것 · 시험 수 · 남은 것 + kgy V1 블록 (kgy GPU 가 비었을 때) + 질문 (카드 §1-2 ⑦):
     다시 리뷰 (GM — Codex · agy 같은 요청서 · 반박 두 곳 규칙) 를 받을지 (권고 한 줄 · 111 이 끝나기 전에 회수 블록 v2 가 준비돼야 한다는 시간 제약을 같이) +
     작은 것 하나 — kgy 블록 시험의 `TUSER=kgy` 고정값 (= kgy 실제 계정 이름) 을 둘지 (권고 한 줄).
  ⑤ 사용자가 111 첫 화면을 붙여 주면 카드 §2 대로 본다.

■ 5. 머지 충돌을 안 만드는 규칙
- ⛔ 손대지 않는다: db/file_comments.json · db/file_highlights.json · db/note_images/ (사용자 로컬 웹앱이 friendly 에 쓴다) · litdb 정리 세션이 만든 digest · 그림.
- 생성 파일은 손으로 고치지 않는다 — kb/index.md (python3 tools/kb_wiki.py index) · kb/reviews/INDEX.md (python3 tools/kb_wiki.py reviews --write).
- litdb 공유 표 (INDEX.md · comparison_vs_ours.md · figures/_sources.json · pdf_map.tsv · _curation/wishlist.md) 는 행을 덧붙이기만 한다.
- kb/open_items.md: ⏭ 머리는 '지금 상태' 목록 꼴 — 줄을 고치고, 밀려난 상태는 접힌 '지난 갱신 기록' 맨 위로 옮긴다. 그 밖의 절은 '⏩ **날짜**: …' 로 덧붙인다. 🔔 는 처리되면 ✅.
- db/governance/decisions.json: 내가 다루는 결정만 · ratification 이 있는 결정은 내용을 안 바꾼다 (digest) — 새 사실은 새 결정이나 runlog. digest 는 webapp/canonical.py::decision_digest.
- runlog · 카드 JSON 은 새 키를 덧붙인다 · 파일마다 원래 indent · ensure_ascii=False.
- 이 카드 §5 '서브 세션 기록' 에 커밋 · 결정 · 원격 잡 (JOBID · 시각) 을 그때그때 덧붙인다 — 복귀 때 이 절이 인계 목록이다.

■ 6. 복귀 (사용자가 "돌아가자" 할 때)
- 이 세션이 kb/projects/handoff_<날짜>_return_to_origin.md 를 쓴다 (선례 handoff_2026_12_15_return_to_origin.md) — §0 에 friendly 세션용 프롬프트 · 원격 상태 (마지막 실측 시각) · 이 세션에서 바뀐 원장 목록.
- 먼저 가상 머지로 충돌을 잰다 (아무것도 안 바꾼다):
    git fetch origin claude/friendly-meitner-lldvar <이 세션 브랜치>
    git merge-tree --write-tree origin/claude/friendly-meitner-lldvar origin/<이 세션 브랜치> | tail -5   # 충돌 줄이 없어야 한다
- friendly 가 이 카드 커밋에서 안 움직였으면: friendly 쪽에서 git merge --ff-only origin/<이 세션 브랜치> 한 줄 (충돌 0).
- friendly 가 움직였으면 (발표 교정 앱 커밋 · 메모 커밋 등): 이 세션 브랜치에서 먼저 git merge --no-ff origin/claude/friendly-meitner-lldvar →
  생성 파일 충돌은 도구로 다시 만들고 · litdb 표 · open_items 는 양쪽 행을 다 남기고 → lint 0 · validate ✅ · convention 0 → push →
  그 다음 friendly 쪽은 git merge --ff-only origin/<이 세션 브랜치> (friendly 에서 rebase · force 금지).
- 로컬 웹앱 안내: 로컬 체크아웃을 대피 브랜치로 옮겼으면 git switch claude/friendly-meitner-lldvar && git pull --ff-only.
```

## 1. GL 고친 묶음 — 에이전트 A · B 패치 (DEM 03 · 1저자 = 사용자) — 검토 전

사용자 12-16 *'ㅇㅇ'* = GL 질문 넷 권고대로 (대조표 §5 · 허브 §28-4). 묶음을 둘로 나눠 에이전트 둘 (worktree) 에 맡겼다 — 둘 다 **기준 커밋 `e5128252f`** 에서 갈라졌다.

| 갈래 | 맡은 대조표 항목 | 손대도 되는 곳 |
|---|---|---|
| A — 2 단계 ibb 회수 · 제출 쪽 | R1 (P0 · 회수 v2 가 잡 출력을 두 번 연다 → 스냅숏 하나) · R3 (누출 · 가림 별칭 · 회수 · 제출 쪽) · R5 (`worktree remove --force` 없앰) · R7 (`_pp_source_reasons` PP 걸름) · R8 (옛 `.receipt` 손 영수증) · R9 · R10 (`gb_relax_parent_proofs.py` 원장 · 검사) · R15 (제출 블록 libmpi 는 파일 이름만) · R20 A-P2-4 (시험 환경 host soname) · 싼 R23 | `tools/wad/gb_rigid_separation.py` · `gb_relax_parent_proofs.py` · `gb_relax_mutations.py` · 필요하면 sbatch · watch · 2 단계 하네스 · testkit · 회수 v2 · 제출 v2 · 010r1 제출 문서 |
| B — θ V1 kgy 쪽 | R2 (V1 §4 sha = S1) · R3 (V1 쪽) · R4 (`TMP` · `EXIT` 트랩이 서브셸 밖) · R6 (`relax_uma_d3.py` 2302 · 2351 보조 `open()` 탈출) · R11 (추적 범위 문서 + B7 싼 검사) · R12 (OmegaConf Enum 키) · R13 (`_float32_cast_sha` 유한 아닌 값) · R14 (`v1_judge` 오프라인 핀) · R16 (로그 `git add -f`) · R17 (GPU 조회 정수 + 시간 제한) · R18 (`watch --kgy` RC=4 / STOPPED) · R19 (`home_ok` = `readlink -m`) · R20 C-P2-3 (venv PATH) · 싼 R23 B/C | `tools/wad/relax_uma_d3.py` · `gb_theta_uma.py` · `theta_v1_kgy_pins.py` (`--write` 는 제 worktree 에서) · θ 하네스 · 변이 도구 · `watch --kgy` 도구 · `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md` (2 단계 파일 · ibb θ 문서는 안 건드림) |

R21 (요청서 지문 오타 `f792222a0867ff5f`) 은 허브 §28-3 · 대조표에 정오로 적었다 · R22 는 그대로.

### 1-1. 패치 · 보고 (12-16 에이전트 끝 · ✔ = 이 세션이 확인한 것)

| 갈래 | 패치 (이 폴더) | 에이전트 커밋 (기준 `e5128252f` · 에이전트 가지는 대피 전 컨테이너에만 있었다) | 바뀐 파일 | 보고 원문 |
|---|---|---|---|---|
| A — 2 단계 | `gl_fix_A_stage2.patch` · 2870 줄 · sha256 `8b99ee9e3323ce60…` | `a146628c7` 회수 v2 (R1 R3 R5) · `35e8978e2` 읽기 도구 (R7 R8 R9 R10 · 변이 하네스 기준선 · 임시 폴더 격리) · `497db057b` 제출 블록 · testkit (R15 R20) · `6420eff45` 같은 값 변이 둘 바꿈 | 11 · +1355/−305 | `agentA_report.txt` |
| B — θ V1 kgy | `gl_fix_B_theta_kgy.patch` · 2142 줄 · sha256 `1bc15efc29206f4a…` | `b6fc89dfd` (R2–R4 · R6 · R11–R14 · R16–R20 · 싼 R23) | 8 · +1041/−187 | `agentB_report.txt` |

✔ 이 세션 확인 (12-16): 두 패치 주소 · 계정 grep 0 · 작성자 `Claude <noreply@anthropic.com>` · 트레일러 있음 ·
friendly `06f4403f6` 위 임시 worktree 에서 **A → B 순서 `git am --3way` 둘 다 깨끗이 붙음** · 그 위에서 `theta_v1_kgy_pins.py --check` rc 1 (`⚠ 핀 낡음: submit, table`) →
`--write` → `--check` rc 0 (`✓ 핀 신선 (코드 6 · 입력 19 · 체크포인트 07068e9c76702ca1…)`) · 바뀐 줄은 kgy 블록 문서의 `gb_rigid_separation.py` 두 줄뿐 (`472621e6…` → `5ca91168…`).
시험 · 변이는 이 세션이 다시 돌리지 않았다 (§1-2 ② — 서브 세션 몫).

**A 보고 요약** (수는 에이전트 실측 — 서브 세션이 다시 돌려 맞춘다)
- 고침: R1 (P0 · 잡 폴더를 임시 스냅숏 하나로 읽고 · push 전 실물과 바이트 대조) · R3 회수 쪽 (`python3 -I` 별칭 가림 · 누출 검사 · 신원 고정) · R3 제출 쪽 = R15 (libmpi 는 파일 이름만) ·
  R5 (남은 `wt_fetch<J>` 이면 멈춤 · push 전에는 안 지움) · R7 (PP 머리 수 = 읽은 수 = 원소 수 · 경로 = `…/<이 잡 폴더>/pseudo_local/<파일>` 만) · R8 (옛 실행기 폴더의 `.receipt` · `.postcheck` 거부) ·
  R9 (현행 폴더의 `legacy_parent_proof.json` 거부 + 010r1 문서에 발급 절차) · R10 (LG-21/22 · LG-40..47 · RD-10..14) · R20 A-P2-4 (testkit 가짜 soname `.9999` · `ldd --inhibit-cache`). R22 판 올림 없음 · R23 은 전부 θ 파일이라 A 몫 없음.
- 시험: 회수 v2 95/95 (12-15 블록에 45 빨강) · 제출 v2 160/160 · r1 91/91 · testkit 20/20 · parent_proofs selftest 164/164 (전 114/164) · 끝-끝 75/75 (전 도구로 72/75) ·
  grs selftest 52/52 · 261/261 · 278/278 · 변이 하네스 selftest 44/44.
- 변이: py 전수 2237 (손 248 · 자동 1989) → 빨강 1829 · 초록 408 · 빠짐 0 — 새 · 바뀐 코드의 변이는 전부 빨강 · 초록 408 은 전부 안 바뀐 코드
  (그중 225 개를 고치기 전 트리에 다시 → 0/225 빨강 ⇒ 이번 묶음 전부터 있던 것) · 블록 변이: 회수 v2 84/84 · 제출 v2 111/111 · r1 61/61 · 끝-끝 M1 65/65 · M2 35/35.
- 디스크가 찬 창 (16:54–17:25) 에 끝난 것은 다 다시 돌렸고 그 창의 결과는 안 셌다.
- 402147: 0be078d00 실물에서 고친 도구로 다시 → **바이트 같음** (증명 `1b51c8cdcfefe4ff…` · r1 SHA256SUMS `035ad11242b22c89…` · `02_open_relax_r1.in` `0c00d1635f7e9f2e…`) · 커밋 안 함 (R9 절차: 메인 세션만 발급 · 커밋).
- 안 한 것: 010r1 문서 47–48 줄 TODO (결정 ID — 원장에 이미 있다) · θ 핀 다시 · r1 발급 · 커밋 · 옛 초록 408.
- 범위 밖 관찰: ① root 컨테이너에서 실행기 기반 시험은 `setpriv` 밑에서 (§1-2 ②) ② 공용 장부 `.gb_relax_ledger.json` 이 추적도 무시도 안 된다 — 재발급 한도는 R9 '한 커밋' 절차가 지킨다 ·
  ③ R7 남은 구멍 (PP 머리 · summary 줄이 다 없는 출력은 수를 못 본다 · 도구 '못 하는 것' 에 적음) ④ 블록 오류 길은 아직 절대 경로를 찍을 수 있다 ⑤ testkit 은 진짜 `libcuda.so.1` 이 있는 호스트에서 로그인 노드를 흉내 못 낸다.

**B 보고 요약**
- 고침: R2 (V1 §4 = 실행 폴더를 임시 스냅숏 하나로 · S1 · 진행도도 스냅숏에서 · 커밋 트리와 다시 대조) · R3 V1 쪽 · R4 (`TD` · `trap … EXIT` 가 서브셸 첫 줄) ·
  R6 (`aux_by_rel` 을 `io_read_paths` 앞에 · raw-open 제외는 `torch.load` 로 핀한 보조 파일만) · R11 (추적 창 안 보조 파일 쓰기 · 반환 때 재해시 불일치 거부 + 실행기 `--check` 에 CPU 결박 탐침 · 600 초 한도 · `v1_bind_probe_report` 판정) ·
  R12 · R13 · R14 · R16 · R17 (GPU 조회 정수 둘 · `timeout` · `CUDA_VISIBLE_DEVICES` 지움) · R18 · R19 · R20 C-P2-3 · 싼 R23 (B-P3-1 · B-P3-2 · C-P3-2 · C-P3-3 · C-P3-4 일부).
- 시험: kgy 블록 170/170 (고치기 전 판에 131/170) · 실행기 83/83 (옛 54/79) · relax 264/264 (fcenv 266/266) · 실제 로더 27/27 · 드라이버 380/380 · ibb 93/93 · 핀 생성기 31/31 · venv 가 PATH 앞일 때 kgy 18/18 · ibb 16/16.
- 변이: 블록 112/112 · 실행기 75/75 · 생성기 18/18 · relax 68/68 (같은 값이라 뺀 G07 · G13) · 드라이버 196/204 (초록 8 = m67 m68 m107 m113 m114 m116–m118 · HEAD 에서도 초록 · 허브 :691 기록과 같음) · watch 39/39 · 은퇴 ibb 61/61.
- 핀 (앞 16 자리): relax `f7b53dc6…` → `cad92356…` · 드라이버 `b7230a7b…` → `7f412246…` · 실행기 `b395fb3f…` → `5d9118a4…` · 그 밖 그대로 (checkpoint `07068e9c…`) — A 를 얹으면 grs 두 줄이 더 바뀐다 (위 ✔).
- kgy 블록 문서: §2 둘째 줄 '검사용 · run 아님 · 600 초 뒤 자동 종료' (실행기 `BIND_T` 와 구조 검사로 묶음) · §3 R18 줄 · §4 회수 블록 새로 · §6 핀 · §7 시험 · §8 미검증 · 거짓 멈춤 · KST 흔들림 · 기록만.
- 기록만: B-P3-3 (relax 가장자리 셋 — 다 거부로 끝남) · C-P3-4 (pins `--check` 는 표지 밖 편집을 못 잡음 · §4/§5 checkpoint 를 글자로 대조 — 실행기는 봉인 JSON 을 파싱해 rc 4).
- 사용자 판단으로 넘긴 것: ① `TUSER=kgy` 시험 고정값 = kgy 실제 계정 이름 (허용 사례 시험에 필요 · 질문 §1-2 ⑦) ② KST 자정 흔들림 (j01 j05 j07 · 시험이 15:00 UTC 를 넘기면 빨강 · 옛 결함 · 다시 돌리면 통과) ·
  ③ 루프백 IPv4 거짓 멈춤 (안전 쪽) ④ kgy 결박 탐침 시간 모름 (클라우드 CPU 41 초 · 한도 600 초 — 첫 kgy 실행에서 잰다).
- 은퇴 ibb θ 문서에 옛 드라이버 핀 3 곳 · 옛 grs 핀 2 곳 — 낡음 (§1-2 ③) · `kb/index.md` 는 에이전트가 다시 만들지 않았다.

### 1-2. 서브 세션이 할 일

① **얹기** — `git am --3way kb/projects/handoff_2026_12_16/gl_fix_A_stage2.patch` → `git am --3way kb/projects/handoff_2026_12_16/gl_fix_B_theta_kgy.patch` (A 4 커밋 → B 1 커밋).
  ✔ 이 세션이 `06f4403f6` 위에서 같은 순서로 해 봤다 — 둘 다 깨끗이 붙었다 (두 패치는 서로 겹치는 파일이 없고 · 기준 `e5128252f` 뒤 friendly 가 바꾼 파일도 안 건드린다).
  `git am` 이 멈추면 `git am --abort` 하고 사용자에게 말한다 (손으로 섞지 않는다). 작성자 · 트레일러는 패치 그대로 둔다.
② **검토** — 대조표 R 항목마다: 고친 줄 · 음성 시험 · 변이 하나 이상이 그 고침에 닿는지. 에이전트 보고의 시험 수 · 변이 수를 **직접 다시 돌려** 맞춘다 (P0 · P1 이라 전수 — CLAUDE.md 코드 규율).
  두 리뷰어 원문 (Codex · agy ⚑보조) 의 재현 명령이 고친 코드에서 이제 빨강이 아니라 통과로 바뀌는지도 본다 (`kb/reviews/codex_GL_reply_evidence_2026_12_16/`).
  ⚠ 컨테이너가 root 면 실행기 기반 시험 · 변이는 `setpriv --bounding-set -dac_override,-dac_read_search,-fowner -- …` 밑에서 돌린다 (안 그러면 root 가 읽기 전용 파일을 무시해
  실행기 하네스가 107/312 · 변이가 다 거짓 빨강 — A 의 하네스는 이제 기준선이 초록이 아니면 rc 2 로 거부한다).
  드라이버 변이 초록 8 (m67 m68 m107 m113 m114 m116–m118) · grs 초록 408 은 이번 묶음 전부터 있던 것이다 (보고 원문) — 새로 생긴 초록만 문제로 센다.
③ **핀 · 지문** — A 가 `gb_rigid_separation.py` 를 바꾸므로 (`472621e6…` → `5ca91168…`) 둘을 다 얹은 뒤 `python3 tools/wad/theta_v1_kgy_pins.py --write` → `--check` rc 0
  (✔ 이 세션 확인: 얹은 직후 `--check` rc 1 `⚠ 핀 낡음: submit, table` → `--write` → rc 0 · 바뀐 줄은 kgy V1 블록 문서 `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md` 의 grs 두 줄뿐).
  그다음 θ 시험을 다시 잰다 — B 의 수 (kgy 블록 170/170 · 실행기 83/83 …) 는 A 를 얹기 전이고 A 의 확인 (126/127 · 남은 하나 = 진짜 저장소 핀) 은 B 전이다.
  은퇴한 ibb θ 문서 (`kb/projects/dem_req03_theta_v1_ibb_blocks_2026_12_15.md`) 에 옛 핀 (드라이버 3 곳 · grs 79 · 102 줄) 이 박혀 있다 → 머리에 '은퇴 · 핀 낡음' 한 줄만 (본문 그대로).
  010r1 제출 문서 47–48 줄 TODO — 블록 둘째 줄 주석에 결정 ID `D-2026-12-16-dem-req03-gbrlx010-rerun-r1-amend2-legacy-parent` (원장 active) 를 더하고 TODO 줄을 지운다 (하네스 검사가 `grep -qF` 라 초록 그대로일 것 — 다시 돌려 본다).
  2 단계 회수 v2 · 제출 v2 · 010r1 제출 문서의 블록 지문도 새 판으로 (A: 블록에 박힌 도구 sha 가 없어 지문은 안 바꿨다 · 실행기 핀 a2c302fd 그대로).
④ **402147 실물 바이트 대조** (결정 amend2 ③ · 결과 전 규칙) — 고친 도구로 실물 회수본 (`db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010_402147`) 의 **임시 사본**에서
  `legacy --dir` → `prepare --rerun --from <사본> --tag 02_open_relax --out <임시>/010_0.25_r1` (F 메모 §5 와 같은 길) → 증명 `legacy_parent_proof.json` sha256 `1b51c8cd…` ·
  r1 `SHA256SUMS` `035ad112…` · `02_open_relax_r1.in` `0c00d163…` 와 바이트 대조 (끝-끝 시험 ⑧ 이 같은 값을 고정한다). **다르면 r1 을 저장소에 내지 않고** 어디가 왜 다른지 적고 사용자에게 묻는다.
  에이전트 A 가 0be078d00 실물에서 고친 도구로 이미 다시 냈다 → 바이트 같음 (보고 원문) — 이 컨테이너에서 한 번 더 한다.
  발급 (`prepare --rerun`) 은 이 세션 한 곳에서만 · `GB_RELAX_LEDGER` 없이 (R9 절차 · 010r1 문서) · 공용 장부 `.gb_relax_ledger.json` 은 지금 추적도 무시도 안 되는 파일이라 (A 관찰) 같은 커밋에 넣을 때 `git add` 를 빠뜨리지 않는다.
  같으면 실제 r1 폴더 (`db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1`) · 증명 · `rerun_ledger.json` 을 **같은 커밋**으로 (amend2 ④) — 단 010r1 **제출**은 111 이 큐를 떠난 뒤 (amend1-order).
  01_gb_relax 는 기존 증거 수준 (MD5 대조만 · RUNTIME_SHA256 · 실행 뒤 입력/PP 대조 없음) 을 증명 · 원장 · 허브에 적는다 (amend2 ②).
⑤ **기록** — 허브 §28-5 · 대조표 처분 칸 · open_items ⏭ · lint 0 · validate ✅ · convention 0 → 커밋 · push.
⑥ **kgy V1 블록** — kgy GPU 는 Li₂S S0-1 (UMA) → S0-2 (DFT 11 · GPU) 가 먼저 쓴다 (사용자 12-16). θ V1 은 S0 가 끝난 뒤 — 사용자 kgy watch 로 확인하고 낸다. 412113 은 다시 내지 않는다.
⑦ **질문 (첫 답 끝 · 하나)** — 다시 리뷰 (GM) 를 받을지. 시간 제약: 111 은 12-18 08:11 KST 예상보다 일찍 끝날 수 있고 그 회수는 **고친 회수 v2** 로만 한다 —
  GM 회신 (하루 이상) 전에 111 이 끝나면 어떻게 할지 (예: 회수만 고친 v2 로 · 원자료 커밋까지 · 판독 · DEM 전달은 GM 뒤) 를 같이 묻는다. 권고는 서브 세션이 검토 결과를 보고 한 줄로.

## 2. 111 (`412183` · gbrlx111) — ibb 에서 도는 중 (DEM 03 · 1저자 = 사용자)

- 마지막 실측: 사용자 watch 12-16 22:16:15 KST — `412183 rtx3090 gbrlx111 R 4:25:33 gpu03` (⇒ 시작 ≈ 17:51 · 실행기 머리 6 일 한도 · 제출 -t 7 일) ·
  같은 화면의 `412124 w1h_h2 R` · `412127–412129 w1h_* PD (JobHeldUser)` 는 **DEM 쪽 잡**이다 — 말하지도 섞지도 않는다.
- 사용자가 보던 화면은 옛 잡 402147 (12-15 회수 끝 · `FAILED 4:0` = EXIT 정지) 이었다 → 준 감시 줄:
  `watch -n 30 'squeue -u "$USER"; KIND="입계 이완" VERDICT=gates bash $HOME/work/wt_gbsep/tools/electronic/watch_qe_chain_ibb.sh 412183'`
- 첫 111 화면이 오면: 단계 (01_rigid_d08p00 → 02_rigid_d10p00 → 03_gb_relax → 04_open_relax) · 장마다 GPU 메모리 (R0 16.62 GB · 010 실측 R0 + 4.6 GB → ≈ 21 GB < 24) · ⚠ 경고 줄.
- 회수는 **고친 회수 v2 블록**으로만 (지금 판은 GL 두 리뷰어가 '고치기 전 사용 금지'). 111 · 010r1 은 같은 `~/work/wt_gbsep` 을 쓴다 — 010r1 은 111 이 큐를 떠난 뒤 (amend1-order) · 그다음 110 (ibb 끝 01-02 전 자리 빠듯).
- 값 규율: 2 단계 W · ΔW · σ̄ 수치는 어디에도 싣지 않는다 (위치만).

## 3. 그 밖에 열린 것 (이 세션에서 안 바뀐 것 — 원문은 open_items 머리)

- **Li₂S 도핑 0 단계 (1저자 = 재민)** — kgy S0-1 시작 12-16 19:11:51 · 19:17 에 148/2201 배치 · 실패 0 · ⏭ 첫 scf 끝 화면 → 남은 시간 · GPU-h 다시 잡기 · END/멈춤 뒤 회수 블록 (`kb/projects/li2s_stage0_kgy_blocks_2026_12_16.md`).
  ⛔ S0 회수 전에는 `tools/doping/li2s_screen.py` (d0292a02 고정) 를 고치지 않는다.
- **Li₂S 보충 변이 309** (`tools/doping/li2s_doping_mutations.py --only screen --shard i/28`) — 기록된 것은 조각 0–3 (45 개 · 빨강 43 · 초록 2 → 시험 둘 더해 빨강 · `kb/projects/li2s_stage0_machine_fields_blocks_2026_12_15.md` 끝).
  조각 4–27 은 저장소 기록이 없다 → **다시 돈다**. 이 세션이 조각 12–15 일부 (21 개) 를 돌리다 초록 둘을 봤다: 조각 14 `P0-1 G0 CuI+Zr 두 묶음 필수` · 조각 15 `FH P1-5 G1 근접 시 양쪽 자리(8c/4b) 누락 거부` —
  둘 다 시험을 더해 고칠 일이고, 고치는 것은 S0 회수 뒤 (도구 고정). 초록이 봉인 검사 길이면 고친 도구로 `manifest-check --official` 다시 (결과 전 규칙 12-16).
- **S6 도펀트 풀 감사 (우주배터리 · HTCS 하위)** — 결정 `D-2026-12-16-s6-dopant-pool-audit` **proposed** (비준 질문 Q1–Q5 답 없음 · 권고 Q1 음이온 일곱 계열 · Q2 명단 91 · Q3 쌍 단위 · Q4 독성 여섯 (Be Cd Hg Tl Pb As) 뺌 · Q5 hull ≤ 1e-6) — proposed 동안 `audit` 은 안 돈다 · 그 뒤 우주 HTCS 카드.
- **cascade 47** — 문서의 옛 47 은 그대로 (사용자 12-16 '권고대로') · `kb_wiki.py lint` 의 pool47 검사가 표지 없는 새 줄을 오류로 잡는다 (메모 `kb/projects/cascade_pool_47_marker_2026_12_16.md` '12-16 셋째').
  별견 (안 고침): 08-14 회수분 탭의 '내려받기' 표가 원래부터 비어 있다 (`V.downloads` 대 `CASCADE_V2_META["downloads"]`).
- ⛔ ■4 — 원격 `agy/evac-2026-12-09` · `claude/evac-2026-12-09` · lab `wt_agy_1209` · 로컬 번들 `agy_evac_2026_12_15_all3_go_final_handoff.bundle` 지우기는 **사용자에게 묻고 나서만** · `kb/projects/handoff_2026_12_09/` 는 둔다.

## 4. 이 세션이 대피 직전에 한 것 (12-16 밤)

- `e5128252f` open_items: 111 (412183) RUNNING · 사용자 watch 가 옛 402147 을 보고 있었음.
- `ab750911f` GL 질문 넷 권고대로 기록 · 결정 `D-2026-12-16-dem-req03-gbrlx010-rerun-r1-amend2-legacy-parent` (active · 사용자 비준 · digest 검증 · validate ✅) · 허브 §28-4 · 대조표 §5 · open_items.
- `dc3f2bc77` 47 메모: 문서의 옛 47 그대로 (사용자 '권고대로').
- `abd866651` `kb_wiki.py lint` pool47 검사 (selftest 양성 · 음성 · 변이 8/8 빨강 · 일부러 깨기 셋 잡힘) · open_items T10 · T14 표지 (첫 표시가 놓친 두 줄).
- `b0cd0479b` 인계 폴더: 에이전트 B 패치 · 보고 원문 — 첫 push 가 non-fast-forward 로 거절됐다 (발표 교정 앱 세션 커밋 4 개 · `apps/speech-coach/` 만) → 규칙대로 fetch + 병합 `06f4403f6` (rebase · force 없음).
- 디스크가 99 % (남은 0.9 GB) 로 차서 끝난 에이전트 worktree 셋을 지웠다 (그 커밋은 friendly 에 같은 내용이 있거나 패치로 떴다 · 가지는 이 컨테이너에만) → 27 GB · 에이전트 A 는 그 창 (16:54–17:25) 에 끝난 시험 · 변이를 다 다시 돌렸다.
- (이 카드 커밋) 에이전트 A 패치 · 보고 → `kb/projects/handoff_2026_12_16/` · §1-1 채움 · §0 ■1 · ■2 · ■4 · ■6 고침 · open_items ⏭ 대피 표시.

## 5. 서브 세션 기록 (복귀 때 이 절이 인계 목록)

- (서브 세션이 덧붙임)
- **12-17 09시대 KST · 브랜치** — 이 세션 브랜치 = **`claude/evac-2026-12-16`** (사용자 *'main 말고 예전처럼 evac으로 해야지'*) · friendly 끝 `de2f1138e` 에서 시작 · 처음에 시스템 지시의 `main` 으로 friendly 끝까지 fast-forward push 했다가 (`bf0dd1a32..de2f1138e`) 바로 되돌림 (`--force-with-lease=main:de2f1138e` → `bf0dd1a32` · 3 월 Initial commit 하나뿐이던 원래 상태 · 잃은 것 없음).
- 시작 점검 = 기대값: lint 0 · `--selftest` PASS 4 · 결정 255 · 판정 8 · 그래프 ✅ · 배선 일치 · 규약 0.
- **Li₂S S0 끝 (kgy · 사용자 watch 12-17 09:19:11)** — END 2026-12-16 23:40:48 · S0-1 · S0-2 기준 채움 (U 2201/2201 · 실패 0 · 자리바뀜 표지 423 · 풀어낸 8/8 · scf 11/11 · 첫 단일점 0.42 h · 합 2.73 h) · G0 숫자 판정은 S0-4 · S0-5 뒤 · 블록 노트 `li2s_stage0_kgy_blocks_2026_12_16.md` 의 S0-1 · 회수 · 푸시만 다시 세 블록이 friendly 로 받고 올리던 것을 **evac 가지로** 바꿈 (대피 규칙 · 시험 `test_stage0_kgy_run_blocks.sh` `BR` 같이 · 34/34 · setpriv) · 회수 블록 지문 `86d06366fa77b6f4`.
- **12-17 GL 묶음** — 패치 A → B `git am --3way` 깨끗 (`378d76630` · `946eb9b5f` · `7c9e5d8ca` · `3e3b46927` · `73932da3d`) · 시험 18 묶음 = 에이전트 수 (허브 §28-5 · 환경 차이 셋) · θ V1 핀 다시 · DEM 03 원격 블록 가지 = evac · 은퇴 ibb 문서 표시 · 010r1 TODO → `44f098a89`.
- **12-17 r1 발급** — 402147 임시 사본 바이트 대조 같음 → 저장소 발급 · 한 커밋 `951ee1440` (r1 · 증명 `1b51c8cd…` · `rerun_ledger.json` · 공용 장부) · 010r1 블록 `EXP_SUMS` 채움 (제출은 111 이 큐를 떠난 뒤).
- ⏳ 전수 변이 (12-17 오전 시작) — 블록 하네스 넷 · θ kgy 블록 (block · runner · gen) → θ 드라이버 · 감시 · 은퇴 ibb → grs py 전수 (조각).
- **12-17 사용자 답** — 다시 리뷰 GM = **Codex 한 곳만** (*'Agy는 지금 토큰이없어서 codex 리뷰만'* · 반박 두 곳 규칙의 예외 · 요청서 `kb/reviews/codex_GM_prompt_dem03_gl_fix_bundle_2026_12_17.md`) · `TUSER=kgy` 시험 고정값 그대로 (*'2도 권고대로'*) · 111 이 GM 전에 끝나면 고친 회수 v2 로 원자료 커밋까지만 · 판독 · DEM 전달 · V1 `v1-judge` 는 GM 뒤.
- **12-17 Li₂S S0 회수** — kgy 회수 블록 (evac) → 원자료 `ecfd249bb` (72 파일 · SHA256SUMS 71 ✓ · 누출 0) · S0-1 · S0-2 기준 채움 · 판독 기록 = Li₂S 허브 S0 절 '⏩ 12-17' · ⏭ 비용 상한 GPU-h 환산 · 1 단계 UMA 상한 개정 (사용자) · S0-3 … 블록.
- **12-17 litdb Thakur 2026** — 12-16 본 세션이 HTCS 정의 중 요청 없이 논문 에이전트로 만든 digest (`975f34b82` · `f82716ba1` · 본문은 `672080920` 에 섞임) · 사용자 *'그대로 두기'* (12-17) — open_items 의 '답 없는 제안' 은 이걸로 답함.
- **12-17 GM 회신 반입 · 처분** — `kb/reviews/codex_GM_reply_…` · 증거 35 파일 · 처분표 `claude_GM_reconcile_…` (`dbd6e9cf4`) · 고친 묶음 GN-A (2 단계 · 에이전트 · 도는 중) · GN-B (θ V1 · kgy `nvidia-smi` 진단 뒤) · 111 보존 블록 (가짜 HOME 16/16 · 변이 8/8) · 사용자 *'ㅇㅇ'* = 111 회수는 GN 재확인 뒤 · 010r1 제출은 P2-f 고침 뒤 따로.
- **12-17 θ V1 kgy** — ④ 에서 멈춤 (프로세스별 GPU 정보 제한 · rc 1) · 사용자 *'합계와 사용률'* → GN-B 에이전트 (GM θ 쪽 + kgy 제한 갈래 · 도는 중).
- **12-17 kgy 사용률 문턱** — 검사 줄 (사용자) 사용률 18 · 20 · 13 % · 3,803 MiB (우리 잡 없음 · 늘 있는 바탕) · 사용자 *'30 % 로 올림'* → 제한 갈래 = 합계 ≤ 8,000 MiB + 사용률 3 번 다 ≤ 30 % (GN-B · S0-3 에 전달).
- **12-17 Li₂S S0-3** — 에이전트 블록 받음 (`worktree-agent-a37b63ba7204fa0fe` `390eb46c5` · `a56e18f33` · 합치기 전) → 메인 검토에서 두 곳 돌려보냄 (kgy GPU 확인이 조용히 통과 — S0-1 · S0-2 도 합계 문턱 하나였음 · 실패 경로 하나에 다 서던 것 → S0-1 처럼 C 에서 멈춤) · 고치는 중.
- **12-17 GN-A 합침** `489410e4b` (GM 2 단계 쪽 고침 · 충돌 0 · 시험 = 에이전트 수 · 끝-끝 3.11 · 3.12 둘 다 79/79) · 기록 `0198fec58` · 변이 도는 중.
- **12-17 사용자 *'GQ 만들고 재확인'* · θ V1 *'S0-4 끝난 뒤'*** → GQ-A · GQ-B 에이전트 (도는 중) · 합친 GP 작업 폴더 둘 지움.
- **12-17 GQ-A 합침** `48c010d9d` (회수 v2 · 지문 `8bc2dbb6ca3879dc` · 시험 215/215 3.11 · 3.12 · 변이 192/192) · **GP 판 grs 전수 변이 끝** (2,283 → 빨강 1,884 · 초록 399 · GL 판 대비 새 초록 0 · GP 처분표 §5) · GQ-B (θ) 도는 중.
- **12-17 GQ-B 합침** `048f7bfec` (θ §4 서식 사본 · 멈춤 · done/MODE · 실행기 NUL · §5 여섯 핀 + 판정 사본 · 핀 신선 · V1 지문 §2 `ab64fe81…` · §4 `cb1b3451…` · §5 `7d233027…`) · 합친 판 θ 시험 다 통과 · 변이 블록 261 · 실행기 132 · 생성기 23 · 감시 43 빨강 · 드라이버 212/220 (초록 8 = 알려진 것) ·
  에이전트 작업 폴더 지움 · **GQ 요청서** (Codex · 코드 `048f7bfec`) — 보내기 전 사용자 결정 둘 (§3 한계 · θ V1 §2 시점).
- **12-18 사용자 *'둘 다 권고대로'*** — GQ §3 한계 셋 받아들임 · θ V1 은 S0-4 끝나면 새 §2 로 바로 (GQ 회신 안 기다림 · 결과 kgy 보존) → S0-5 · GQ 요청서를 Codex 에 보냄 (사용자).
- **12-18 Li₂S S0-4 끝 · 회수** `6654402f1` (END 01:12:41 KST · 4/4 ok · 2.01 GPU-h · 누출 0 · 기준 다시 봄 — Li₂S 허브) · **θ V1 시작** (kgy · 새 §2 · 런 `20261218_090711` · 09:07 KST · `--check` 통과 — 새 nvidia-smi 파일 경유 · 막힘 갈래 실물 통과) · ⏭ θ 끝 → S0-5 블록 · §4 는 GQ 회신 뒤.
- **12-18 θ V1 런 둘** — 09:07 런 GPU 문턱 멈춤 (31 % · 봉인 없음) · 09:11 런 RC 0 · 15/15 · 봉인 `a574dc3a9fa1f7ee…` (값 안 봄 · kgy 보존) · **GQ 회신 반입** — Codex (i) NO-GO (111 보존 GO) · (iv) §2 `--check` GO · 현재 판 `--run` NO-GO (P1-1) · §4 NO-GO · §5 GO · P1 셋 · 처분표 `claude_GQ_reconcile_…` · ⏭ GR · 09:11 런 처분 · kgy 순서 (사용자).
- **12-18 사용자 *'셋 다 권고대로'*** — GR 에이전트 둘 → Codex 재확인 · 09:11 θ 런 무효 (결정 `D-2026-12-18-dem-req03-gb-theta-uma-amend5-v1-void-run` · 카드 ⏩ 개정 5 · 봉인 `a574dc3a…` · 값 안 봄) · Li₂S S0-5 블록을 사용자에게 (`f70078e5d6c0692f`) · θ 재실행은 GR 재확인 뒤 S0-5 '잠깐 멈춤' 으로.
- **12-18 Li₂S S0-5 시작** — kgy J 09:21:21 KST · 첫 잡 EP_Zr_final · GPU 문 막힘 갈래 3,883 MiB / 12–14 % · ⏭ END 뒤 회수 (`0fa3cdf38a1f58bf`).
- **12-18 GR-A 합침** `5c85445af` (회수 v2 · 지문 `a93de97bf362ce7f` · 시험 251/251 3.11 · 3.12 · 보존 16 · 끝-끝 79 · 변이 225/225) · 에이전트 작업 폴더 지움 · GR-B (θ) 도는 중.
- **12-18 GR-B 합침** `7aa627448` (실행기 판독기 하나 · §4 단일 밑줄 · ESC · 시각 · 무효 런 목록 · V1 지문 §2 `13f7a135…` · §4 `4f98bba2…` · §5 `2fa049b1…` · 핀 신선) · 에이전트 작업 폴더 지움 · 합친 판 θ 시험 다 통과 (블록 331 · 실행기 194 · 생성기 47 · 빈 HOME 331) · 변이 블록 287 · 생성기 32 빨강 · 실행기 변이 도는 중 · **GR 요청서** (Codex) — 사용자 12-18 *'둘 다 권고대로'* → 사용자가 Codex 에 보냄.
- **12-18 litdb (사용자 · 듀엣 세션에서 논문 에이전트)** — 대피 동안 litdb 의 정본 가지 = `claude/evac-2026-12-16` (friendly push 금지 그대로) · 듀엣 세션은 `litdb/**` 한정 커밋을 evac 끝 위로 rebase 해 push (litdb 한정 push = 1저자 상시 승인 · kit `litdb/_curation/README.md` §2 의 가지 이름만 evac 으로) · 그 세션 git 이 evac push 를 막으면 세션 가지에 push → 이 세션이 litdb 경로만인지 · 누출 0 · `build_index.py --check` 를 보고 evac 에 합침 · 이 세션은 litdb 를 안 건드린다 (12-16 규칙 그대로) · 지난 대피 도구 (`litdb/_curation/evac/tools/` — 가지 이름이 friendly 로 박혀 있음) 는 scratchpad 사본에서 evac 으로 바꿔 쓴다.
- **12-18 GR 회신 반입** — Codex (i) NO-GO · (iv) §2 `--check` GO · `--run` 조건부 GO (판독기 두 줄 + 재핀 + 무효 봉인 확인 + GPU 반납 확인 → V1 한 번) · §4 NO-GO · §5 GO · P1 셋 · 처분표 `claude_GR_reconcile_…` · ⏭ GS-0 (실행 길) · GS (회수기) (사용자).
- **12-18 사용자 *'둘 다 권고대로'*** — GS-0 반영 (실행기 `smi_read` 두 줄 · 음성 시험 c70–c70e · 변이 m125 · m141 · m142 · 핀 다시 · V1 지문 §2 `64cada50fa499a28` · §4 `f54d3e3076ccfc83` · 실행기 `12ee9f4b05d14298` V1 회수까지 얼림) · ⏭ S0-5 지금 멈춤 → 확인 → V1 한 번 → S0-5 다시 · GS 에이전트 둘 (실행기 안 건드림) → Codex 재확인.
- **12-18 GS-0 시험 끝 · GS-A 합침** — 실행기 변이 143/143 빨강 · V1 앞 확인 블록 (`9d8313824698848b` · 34/34 · 변이 25/25) · GS-A `59951c6b1` (회수 v2 `ba381f6618699818` · 블록 태그까지 경계) · litdb 듀엣 커밋 받아 합침 (litdb 경로만 · 누출 0 · `build_index --check`) · ⏭ 사용자 V1 블록.
- **12-18 GS-B 합침 `d29905e33`** (θ §2 `8898735de0c87dba` · §4 `31fd940679720221` · §5 `9a5819908f2797a4` · 실행기 · 핀 그대로 · 합친 판 시험 · 변이 다 통과) · GS 요청서 준비 (V1 뒤 보냄).
- **12-21** ibb 412183 (111) 끝 (COMPLETED 3-11:26:40 · 4/4 수렴 · R0 통과) → ✅ 현장 보존 (tar 12 M · 29 파일 · sha256 `ca2eb20cf5cd68e3…`) → ✅ 010r1 = 잡 433743 (RUNNING · R0 통과 · 14.2 GB/장) → ⏭ 433743 끝난 뒤 110 · kgy 확인 블록 ✅ 인데 GPU 사용률 62–65 % (남의 계정 잡 · 우리 프로세스 없음) → 사용자 12-21 V1 한 번 사용률 조건 뺌 (`D-2026-12-21-dem-req03-gb-theta-uma-amend6-v1-util-gate-off` · 실행기 UTIL_MAX 100 · §2 `c382d2de11c1db4e`) → ⏭ V1 · S0-5 는 GPU 가 빌 때 · **12-21 agy 복귀 — 반박은 다시 두 곳 (Codex · agy 같은 프롬프트 · agy ⚑보조)** · GS 요청서를 두 곳용으로 고침 · Li₂S S0-5 는 12-20 17:56 GPU 문 6 시간으로 멈춤 (3/6 ok · 50.57 GPU-h) → θ V1 뒤 시작 블록 다시.
- **12-21 V1 런 · Codex GS 회신 반입** — V1 `gbthv1_20261221_063048` (06:30:48–06:31:40 KST · RC 0 · 52 s · 단일점 15/15 · 봉인 sha256 `c59dcf82fdcb7215…` · 제한 갈래 ✓ 2 번 · GPU 카드 최대 5.7 GB · 사용률 최대 61 % · 값 안 봄) · Codex GS (i) 회수 v2 자동 push NO-GO · (iv-a) θ §4 회수 자동 push NO-GO · (iv-b) §5 v1-judge GO · (iv-c) V1 에 쓴 §2 · 개정 6 GO · **V1 실행 보존 · 다시 안 돌림** · P0 없음 · P1 셋 = 코드 표시 · 밑줄 · 보이지 않는 태그 조합 (두 회수기) / 링크 제목 중첩 · 정규화 순서 (θ §4) / 읽을 수 없는 과거 봉인 폴더를 없음으로 셈 (확인 블록 · §2 · §4 · 실행기) · 문턱 변이 50/50 · 옛 CODE_SHA `0ff563bd…` 를 `54c3da62…` 로 정정 (θ 문서 §7 · 허브 · GS 요청서 덧붙임) · ⏭ agy GS 회신 → 대조표 → 회수 길 (사용자).
- **12-21 agy GS 회신 반입 · 처분표** — 판정 넷 Codex 와 일치 (회수 두 길 자동 push NO-GO · §5 GO · V1 에 쓴 §2 · 실행기 · 개정 6 GO) · 두 회신 P1 반례 우리 재현 (θ §4 25 꼴 · 2 단계 27 꼴 통과) · 처분표 `kb/reviews/claude_GS_reconcile_dem03_gr_fix_bundle_2026_12_21.md` · ⏭ 사용자 질문 셋 → 고친 묶음 GT (실행기 안 건드림) → GT 두 곳.
- **12-21 사용자 *'셋 다 권고대로'*** — GT-A (2 단계) · GT-B (θ) 에이전트 시작 · 실행기 · 드라이버 · 핀한 코드는 안 건드림 · 다음 = 합침 → 전수 변이 → 핀 다시 → GT 요청서 (두 곳).
- **12-21 입계 범위 재검토 · 다 권고대로 · 복귀 준비** — DEM 실무 질문 (Xie 셋으로 압착 펠릿 입계 분포를 대표하나 · 혼합면) → 회신 (Xie 셋 = Σ1 · 입방 {110} · {110} · {100} · 혼합면 {110}|{100} CSL 없음 · θ 와 중복 아님 · 허브 §29 · 그림 `docs/figures/dem_req03_gb/`) → 사용자 *'V1 뒤 카드 초안'* · 용훈 포메이션 → 사용자 *'사용자가 정할 것들 다 권고대로'* (S6 감사 결정 active 기록 · validate ✅ · 나머지는 복귀 카드 §4) · Codex GU 회신 반입 (`ebfc22a8a`) · 복귀 카드 `kb/projects/handoff_2026_12_21_return_to_origin.md` · friendly `d30d637c4` 를 evac 에 --no-ff 로 합침 (충돌 0).
- **12-21 GU-C 합침 · 재확인** — 사용자 *'θ 맞추고 GU'* · GU-C `a267d11e3` (에이전트 `d2f3582f9` · θ §4 서식 목록 = 2 단계 `flines` 코드 그대로 · §4 `2f4e2bc8dea73e93`) · θ 블록 491 (3.11 · 3.12) · 확인 74 · 생성기 81 · 핀 그대로 · 맞대기 2 단계만 0 · θ 블록 전수 변이 493/493 (첫 판 492 — f94 시험에 1 초 틈 뒤 7/7) · 실데이터 36,108 항목 (`.cif` 밑줄 강조 새로) → GU 요청서 채움 → ✅ 12-21 사용자가 두 곳에 보냄 → ✅ Codex 회신 (조건부 GO 셋 · P1 둘 — 서식 목록이 비는 반례 · 보기 명령 누락 · 이 세션 재현) · agy 기다림.
- **12-21 GU 합침 · 재확인** — GU-A `5938a6584` (회수 v2 `b940f561ac8b974b` · push 블록 `b0903319a929267e` · 회수는 push 안 함) · GU-B `67fadd9e5` (θ §2 `801c2c20fc9261da` · §4 `e266b90ee3ed8ac8` · §4-1 push `c0e6cc973a3afdec` · §5 `86ec08ab97ef187c` · 실행기 · 핀 그대로) · 기준 시험 다 통과 (2 단계 602 · 16 · 79 · 168 · θ 487 · 74 · 201 · 81) · ⚠ 서식 규칙 갈림 (θ 가 여러 줄 서식 · 참조 정의 대괄호 줄을 안 띄움) → 맞출지 사용자 · θ 전수 변이 · GU 요청서는 그 뒤.
- **12-21 GT 합침 · 재확인** — GT-A `5f530bce5` (회수 v2 `7564d9a086718064` · 504 · 변이 385/385 전수 다시) · GT-B `484fad117` (θ §2 `781839b5a3a2d80c` · §4 `f126e98aca496fec` · §5 그대로 · 확인 블록 `899dd027ce9b9245` · 실행기 · 핀 그대로 · 블록 422 · 확인 블록 74 · 생성기 69 · 실행기 201) · θ 블록 전수 변이 초록 8 (경계 태그 목록 변이가 새 화면 기준 목록에 가려짐) → 시험 파일 고침 `bd8e7d0cf` → 8/8 · 우리 재현 62 꼴 다 멈춤 · GT 요청서 (두 곳) 준비 → ✅ 12-21 사용자가 Codex · agy 에 보냄 → ✅ 회신 둘 반입 (Codex P1 4 · agy P1 13 계열 · 자동 push 둘 다 NO-GO · §5 엇갈림 · 두 곳 다 '자동 push 떼고 확인 뒤 회수' 조건부 GO) · 처분표 `claude_GT_reconcile_…` → ✅ 사용자 *'셋 다 권고대로'* → ▶ GU-A · GU-B 에이전트 (push 분리 · 서식 목록 · 일대일 · 등록 쌍) → 짧은 GU 두 곳 → 회수.
- **12-17 GP 회신 반입** — Codex (i) NO-GO (111 보존 GO) · (ii) GO · (iii) GO · (iv) θ `--check` · `--run` GO · §4 NO-GO · P1 둘 (자동 전송) · 처분표 `claude_GP_reconcile_…` · ⏭ GQ (사용자) · θ V1 시점 (사용자).
- **12-17 사용자 *'권고대로 보내기'*** — GP §3 의 GP-A 둘 받아들임 · GP 요청서를 Codex 에 보냄 (사용자).
- **12-17 GP 합침** — GP-A `a12a0a2a2` · GP-B `6dc518745` · θ 핀 다시 `5c183ed80` · 시험 다 통과 · 합친 에이전트 작업 폴더 넷 지움 (디스크 98 % → 49 %) · **GP 요청서** (Codex · 코드 `5c183ed80`) → 사용자가 보냄 · 변이 마저 도는 중.
- **12-17 Li₂S S0-4 시작** — kgy J 23:11:16 (KST) · E4_Se 부터 · GPU 문 막힘 갈래 3,761 MiB / 12 % · 보통 ≈ 9 GPU-h 어림 · ⏭ END 뒤 회수 S0-4 → S0-5.
- **12-17 Li₂S S0-4 · S0-5 블록 합침** `257614d30` · 사용자 셋 다 권고대로 → 결정 `D-2026-12-17-li2s-cathode-doping-amend2-stage0-gpuh` (CAP 40 · 150 · 끝점 공유 · S0-4 지금) · ▶ S0-4 블록을 사용자에게.
- **12-17 사용자 *'GP 만들고 재확인'*** → GP-A · GP-B 에이전트 (도는 중) · Li₂S S0-4 · S0-5 에이전트에도 같은 GPU 문 고침 전달.
- **12-17 GN 회신 반입** — Codex (i) NO-GO (111 보존만) · (ii) GO · (iii) GO · (iv) NO-GO · P1 셋 · 처분표 `claude_GN_reconcile_…` · ⏭ GP 고친 묶음 (사용자) · 지금 열린 길 = 111 보존 → 010r1 → 110.
- **12-17 사용자 *'다 권고대로'*** — GN 요청서 §3 여섯 (GN-A ①–④ · GN-B 둘) 권고 그대로 · 허브 §28-5.
- **12-17 GN-B 합침** `79012be76` · θ 핀 다시 `95a8042ff` · θ 시험 다 통과 · **GN 요청서** `kb/reviews/codex_GN_prompt_dem03_gm_fix_bundle_2026_12_17.md` (Codex 한 곳 · 코드 `95a8042ff`) → 사용자가 보냄 · 변이 마저 도는 중.
- **12-17 Li₂S S0-4 · S0-5 블록** — 사용자 *'S0-4 S0-5 블록 만들기'* → 에이전트 (결과 전 기준 · GPU-h 상한안 = 사용자 결정 · 이어 돌기 · S0-3 과 같은 GPU 문) · 도는 중.
- **12-17 Li₂S S0-3 끝 · 회수** — kgy END 17:38:01 · 원자료 `92ae662cc` (사용자 push · 29 파일 · 누출 0) · 기준 채움 · G0 ⑥ 고르기 됨 · 판독 = Li₂S 허브 S0 절 '⏩ 12-17 S0-3' · ⏭ S0-4 · S0-5 · S0-6 블록 + 비용 상한 (사용자).
- **12-17 S0-3 고친 판 합침** `866750468` (에이전트 `0db541dc2` · `7e349d89d` · 충돌 2 — Li₂S 허브 (두 줄 다 살림) · `kb/index.md` (도구로 다시)) · 시험 다 통과 · 블록 지문 S0-3 `49367bbbde9e9995` · 회수 `b4329023ffb85669` → 사용자에게 S0-3 블록.
