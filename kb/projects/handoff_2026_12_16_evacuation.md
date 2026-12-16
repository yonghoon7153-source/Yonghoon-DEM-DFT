---
title: "대피 인계 — 2026-12-16 (friendly 세션 토큰 소진 · 서브 브랜치 · 머지 때 충돌 0 · GL 고친 묶음 둘 검토 · 합침 · θ V1 핀 다시 · 402147 바이트 대조 · kgy V1 블록 · 111 감시)"
date: 2026-12-16
updated: 2026-12-16
tags: [handoff, session, evacuation, branch, merge, dem, gb, theta, ibb, kgy, review, li2s, mutation]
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

# 대피 인계 — 2026-12-16

> 본 세션 (`claude/friendly-meitner-lldvar` · session …CTzs) 이 토큰을 다 써서 **서브 브랜치**에서 이어 간다
> (사용자 2026-12-16 *"에이전트 끝나고 잘 push 한다음에 그 작업은 지금 토큰이 다 떨어져서 서브 브랜치에서 진행될 수 있게 평소처럼 프롬프트 잘해서 넘어가자"*).
> 선례: `handoff_2026_12_09_evacuation.md` → `handoff_2026_12_15_return_to_origin.md`.
>
> **충돌 0 의 조건은 하나다 — 대피하는 동안 friendly 에 아무도 쓰지 않는다.** 이 카드의 커밋 ("대피 인계 카드 2026-12-16 — …") 이 friendly 세션의 마지막 커밋이다.
> 원격 (ibb · kgy · gabia) 블록도 friendly 로 push 하지 않는다. 그러면 복귀는 `git merge --ff-only` 한 줄이다 (사용자 로컬 웹앱 메모 커밋이 끼면 ■6 의 --no-ff 갈래).
>
> ⚠ 고친 묶음 두 갈래 (에이전트 A · B) 는 **검토 전**이다. 이 세션은 에이전트 커밋을 friendly 에 합치지 않고 **패치 파일**로만 넘긴다 (`kb/projects/handoff_2026_12_16/`) —
> 검토 · 합침 · 시험 · 핀 다시는 서브 세션 몫이다.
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
- git log --oneline -5 origin/claude/friendly-meitner-lldvar → 맨 위가 "대피 인계 카드 2026-12-16 — …" 커밋이어야 한다
  (그 아래 abd866651 'kb lint: catch unmarked cascade 47 …' · dc3f2bc77 'cascade 47 memo …' · ab750911f 'DEM 03: record GL answers …' · e5128252f).
  카드 커밋 위에 커밋이 더 있으면 누가 올렸는지 (git log --format='%h %an %ad %s') 본다 — 사용자 로컬 웹앱 메모 (`notes: …`) ·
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
- kb/projects/handoff_2026_12_16/ 의 agentA_report.md · agentB_report.md (에이전트 최종 보고 원문)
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
  ④ 커밋 · push (이 세션 브랜치) → 사용자에게 한 번에: 고친 것 · 시험 수 · 남은 것 + kgy V1 블록 (kgy GPU 가 비었을 때) + 질문 하나:
     다시 리뷰 (GM — Codex · agy 같은 요청서 · 반박 두 곳 규칙) 를 받을지 (권고 한 줄 · 111 이 끝나기 전에 회수 블록 v2 가 준비돼야 한다는 시간 제약을 같이).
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
- friendly 가 움직였으면 (메모 커밋 등): 이 세션 브랜치에서 먼저 git merge --no-ff origin/claude/friendly-meitner-lldvar →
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

### 1-1. 패치 · 보고 (이 세션이 에이전트 끝에 채움)

<!-- AGENT_RESULTS -->

### 1-2. 서브 세션이 할 일

① **얹기** — `git am --3way kb/projects/handoff_2026_12_16/gl_fix_A_stage2.patch` → `git am --3way kb/projects/handoff_2026_12_16/gl_fix_B_theta_kgy.patch`.
  기준 `e5128252f` 뒤 friendly 가 바꾼 파일: `db/governance/decisions.json` · `kb/open_items.md` · DEM 03 허브 (§28-4 덧붙임) · 대조표 §5 · 47 메모 · `tools/kb_wiki.py` · `kb/index.md` — 패치가 이것들을 건드리면 충돌이 날 수 있다 (생성 파일은 도구로 다시).
  `git am` 이 멈추면 `git am --abort` 하고 사용자에게 말한다 (손으로 섞지 않는다).
② **검토** — 대조표 R 항목마다: 고친 줄 · 음성 시험 · 변이 하나 이상이 그 고침에 닿는지. 에이전트 보고의 시험 수 · 변이 수를 **직접 다시 돌려** 맞춘다 (P0 · P1 이라 전수 — CLAUDE.md 코드 규율).
  두 리뷰어 원문 (Codex · agy ⚑보조) 의 재현 명령이 고친 코드에서 이제 빨강이 아니라 통과로 바뀌는지도 본다 (`kb/reviews/codex_GL_reply_evidence_2026_12_16/`).
③ **핀 · 지문** — A 가 `gb_rigid_separation.py` 를 바꾸므로 둘을 다 얹은 뒤 `python3 tools/wad/theta_v1_kgy_pins.py --write` → `--check` rc 0 · kgy V1 블록 문서 (`kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md`) 지문 · 시험 다시.
  은퇴한 ibb θ 문서 (`kb/projects/dem_req03_theta_v1_ibb_blocks_2026_12_15.md`) 에 옛 핀이 박혀 있으면 머리에 '은퇴 · 핀 낡음' 한 줄만 (본문 그대로).
  2 단계 회수 v2 · 제출 v2 · 010r1 제출 문서의 블록 지문도 새 판으로.
④ **402147 실물 바이트 대조** (결정 amend2 ③ · 결과 전 규칙) — 고친 도구로 실물 회수본 (`db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010_402147`) 의 **임시 사본**에서
  `legacy --dir` → `prepare --rerun --from <사본> --tag 02_open_relax --out <임시>/010_0.25_r1` (F 메모 §5 와 같은 길) → 증명 `legacy_parent_proof.json` sha256 `1b51c8cd…` ·
  r1 `SHA256SUMS` `035ad112…` · `02_open_relax_r1.in` `0c00d163…` 와 바이트 대조 (끝-끝 시험 ⑧ 이 같은 값을 고정한다). **다르면 r1 을 저장소에 내지 않고** 어디가 왜 다른지 적고 사용자에게 묻는다.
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
- (이 카드 커밋) 에이전트 A · B 패치 · 보고 → `kb/projects/handoff_2026_12_16/`.

## 5. 서브 세션 기록 (복귀 때 이 절이 인계 목록)

- (서브 세션이 덧붙임)
