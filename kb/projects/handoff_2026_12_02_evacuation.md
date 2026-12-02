---
title: "대피 인계 — 2026-12-02 (friendly 세션 토큰 소진 · 서브 브랜치 · 머지 때 충돌 0 · W_ad U 단계 gabia 진행 · litdb 빠진 그림 진단 끝)"
date: 2026-12-02
updated: 2026-12-02
tags: [handoff, session, evacuation, branch, merge, wad, uma, litdb, figures, extractor, hyeokju]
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

# 대피 인계 — 2026-12-02

> 본 세션 (`claude/friendly-meitner-lldvar` · session …CTzs) 이 토큰을 다 써서, 다음은 **서브 브랜치**에서 이어 간다
> (사용자 2026-12-02 *"이거 push하고 여기 토큰 다돼서 서브 브랜치로 가자. 평소처럼 프롬프트 써주고 올때 머지 잘되도록 해줘"*).
> 선례: `handoff_2026_11_25_evacuation.md` (대피) → `handoff_2026_12_01_return_to_origin.md` (복귀).
>
> **충돌 0 의 조건은 하나다 — 대피하는 동안 friendly 에 아무도 쓰지 않는다.** 이 카드를 담은 커밋 ("Evacuation handoff card 2026-12-02") 이 friendly 세션의 마지막 커밋이다.
> 원격 블록도 friendly 로 push 하지 않는다 — ⚠ 특히 **lab 의 `~/wt_litdb_gaps`** 는 지금까지 `git push origin HEAD:claude/friendly-meitner-lldvar` 로 올렸다. 대피 동안은 `HEAD:<이 세션 브랜치>` 로 바꾼다 (§2).
> 그러면 복귀는 `git merge --ff-only` 한 줄이다 (사용자 로컬 웹앱 메모 커밋 · litdb 정리 세션 커밋이 끼면 ■6 의 --no-ff 갈래).
>
> ⚠ 원격 상태 마지막 실측 = **2026-12-02 13:18:40 KST** (gabia 감시 · `wad_u` 첫 잡 `P0__eos_Li15Ag` 도는 중 · GPU 36,483 MiB · 100 %) · lab `~/wt_litdb_gaps` = `a9535a2a5` (진단 보고 push). 그 뒤는 사용자가 붙여 주는 출력으로만 쓴다.

## 0. 새 세션 (서브) 에 붙여 넣을 프롬프트

```text
[대피 세션 시작 — 2026-12-02 · 서브]

너는 Yonghoon-DEM-DFT 캠페인의 임시 대피 세션이다. 본 세션(브랜치 claude/friendly-meitner-lldvar)이 토큰을 다 써서
이 서브 브랜치로 옮겨 왔다. friendly 세션이 하던 일을 그대로 이어 간다. 나중에 사용자가 "돌아가자" 하면
이 브랜치를 friendly 로 **충돌 없이** 되돌린다 — 그 조건이 아래 ■1 · ■5 · ■6 이다.

■ 1. 브랜치 (제일 먼저)
- 이 세션 브랜치 = 너의 시스템 지시에 적힌 개발 브랜치 (아래 <이 세션 브랜치>).
- git fetch origin claude/friendly-meitner-lldvar
- git log --oneline -4 origin/claude/friendly-meitner-lldvar → 맨 위가 "Evacuation handoff card 2026-12-02" 커밋이어야 한다
  (그 아래 a9535a2a5 "litdb: crop-gap diagnostic on the lab PDFs …" (사용자 lab 회수) · 71ec35758 "W_ad U stage queue started on gabia …").
  카드 커밋 위에 커밋이 더 있으면 누가 올렸는지 (git log --format='%h %an %ad %s') 본다 — litdb 정리 세션 ('litdb: …') · 사용자 로컬 웹앱 메모
  (`notes: 화면에서 쓴 메모·형광펜`) · 사용자 회수 커밋은 정상이다 (알리기만). 그 밖의 것이면 사용자에게 묻는다. 카드 커밋이 없으면 멈추고 말한다.
- 이 세션 브랜치가 friendly 끝을 포함하지 않고 아직 내 커밋도 없으면 friendly 끝에서 시작한다:
    git checkout -B <이 세션 브랜치> origin/claude/friendly-meitner-lldvar
  (첫 push 가 non-fast-forward 로 거절되면 그 원격 브랜치에 내 커밋이 없는지 확인한 뒤에만 --force-with-lease.) 이미 내 커밋이 있으면 멈추고 묻는다.
- 브랜치를 옮겼으면 CLAUDE.md 를 다시 읽는다.
- ⛔ friendly 에는 push 하지 않는다. CLAUDE.md 의 "friendly 에만 커밋/푸시" 는 이 세션에서 "friendly 에는 쓰지 않는다 · 커밋 · 푸시는 <이 세션 브랜치> 에만"
  으로 읽는다 (사용자 2026-12-02 대피 지시). friendly 반영은 ■6 대로만.
- ⛔ 원격 (gabia · kgy · lab) 붙여넣기 블록에서 git fetch · checkout · push 할 때도 <이 세션 브랜치> 를 쓴다 (friendly 로 push 하면 복귀가 꼬인다).
  · gabia W_ad 큐 (tmux wad_u) 는 이미 고정된 판 (worktree /data/work/wt_wad_u · repo b09a823ad · agc_li d91bf64b · 러너 8146ddb7) 으로 돈다 — 판을 바꾸지 않는다.
  · lab ~/wt_litdb_gaps 의 push 줄은 git push origin HEAD:<이 세션 브랜치> (이전 블록은 friendly 였다).
- PR 만들지 않는다 · force-push 는 --force-with-lease 만 · 커밋 메시지에 모델 ID 를 넣지 않는다.

■ 2. 먼저 읽을 것 (큰 파일은 grep · 부분 읽기)
- kb/projects/handoff_2026_12_02_evacuation.md ← 이 인계 카드 (§1–§6 통째로)
- kb/open_items.md 머리 ('지금 상태 — 2026-12-02 (오후 · 대피 직전)' 목록) · 🔔 줄 (grep -n "🔔 용훈 포메이션" kb/open_items.md)
- W_ad U 단계: kb/projects/wad_agc_li_u_stage_blocks_2026_12_01.md (맨 위 ⏩ 12-02 13:17:57 줄 · 감시 · 판독 절) ·
  사전등록 db/properties/wad_agc_li_interfaces_prereg_2026_12_01.json + 덧붙임 3 · 4 · 5 (db/properties/wad_agc_li_interfaces_prereg_addendum{3,4,5}_*.json)
- litdb 빠진 그림: litdb/_curation/crop_gaps_why_2026_12_02_found.json (lab 실측 · 원본 PDF 연결판) · 같은 날 crop_gaps_why_2026_12_02.json (inbox 만)
- 값 · 판정은 원장이 이긴다: db/governance/decisions.json · db/properties/canonical_registry.json · db/properties/citation_hazards.json

■ 3. 시작 점검 (대피 직전 friendly 실측 기대값을 옆에 적었다)
  python3 tools/kb_wiki.py lint | tail -1                 # RESULT: 0 errors
  python3 tools/db/validate_canonical.py | tail -3        # 거버넌스 결정 229 · 판정 8 · 그래프 무결성 ✅ · 배선 전부 일치
  python3 tools/convention_check.py | tail -1             # RESULT: 0 위반
  python3 tools/litdb/build_index.py --check > /tmp/bi.log; echo $?    # 0
  python3 -m pytest -q webapp/tests/test_collab_reports.py | tail -1   # 17 passed

■ 4. 지금 상태와 할 일 — 인계 카드 §1–§4. 요약:
- W_ad Ag–C|Li U 단계 (트랙 W_ad · 1저자 = 사용자): gabia tmux wad_u 12-02 13:17:57 시작 (B 자리 2 단계 bsite_s2 옆 · 공존 예외 (8)).
  덧붙임 5 (B4 LiCl(110) · B5ctl 빼기 · B6 상한 20 · U 단계만 · 큐 맨 뒤 · E2 Li(100)) 반영판. B8a = 부정합 쌍 (−6.160 %) → 9 위치 · 덧점 없음.
  할 일 = 감시만 · 값은 사용자가 판독을 부를 때만 (결과 전 규칙 · 덧붙임 3 보고 규칙). 큐가 서면 queue_STOPPED.txt 의 이유를 보고 카드 §1 대로.
- litdb 빠진 그림 (digest 가 다루는데 크롭 없음 · 57 편 · 키 116): lab 진단 끝 — found_now 22 · caption_mid_block 15 · crop_no_graphics 14 ·
  crop_no_region 9 · caption_rejected 7 · no_text 29 · pdf_not_found 16 · 그 밖 4. 다음 = 카드 §2 순서 (빠진 것만 채우는 다시 자르기 → 덩어리 가운데 캡션 → …).
- [혁주] 사례 B 공유 보고서 반영 끝 (4e6137c7d) · 남은 것 (부록 방법 줄 · 요약) 은 사용자가 시킬 때만.
- 대기 (사용자가 알려 줌): hit RTX 5060 Ti 16 GB 설치 → hit 의 Claude 앱 (TeamViewer) 에 GPU 인계 섹션 · 🔔 줄들.

■ 5. 머지 충돌을 안 만드는 규칙 (friendly 에는 사용자 로컬 웹앱 · litdb 정리 세션이 쓸 수 있다 — 그 파일은 건드리지 않는다)
- ⛔ 손대지 않는다: db/file_comments.json · db/file_highlights.json · db/note_images/ (사용자 로컬 웹앱이 friendly 에 쓴다) ·
  litdb 정리 세션이 만든 digest · 그림 (고칠 거리가 있으면 사용자에게 알린다).
- 생성 파일은 손으로 고치지 않는다 — kb/index.md (python3 tools/kb_wiki.py index) · kb/reviews/INDEX.md (python3 tools/kb_wiki.py reviews --write).
- litdb: litdb/INDEX.md · litdb/comparison_vs_ours.md · litdb/figures/_sources.json · litdb/pdf_map.tsv · litdb/_curation/wishlist.md 는 **행을 덧붙이기만** 한다.
- kb/open_items.md: ⏭ 머리는 '지금 상태' 목록 꼴이다 — 목록 줄을 고치고, 밀려난 상태는 접힌 '지난 갱신 기록' 맨 위에 한 항목으로 옮긴다.
  그 밖의 절은 옛 문장을 지우거나 고쳐 쓰지 않고 '⏩ **날짜**: …' 로 덧붙인다. 🔔 줄은 처리되면 ✅ 로 바꾼다 (지우지 않는다).
- db/governance/decisions.json: 내가 다루는 결정만 고친다 · ratification 이 있는 결정은 내용을 바꾸지 않는다 (decision_digest 가 깨진다) — 새 사실은 새 결정이나 runlog 에.
  새 결정의 digest 는 webapp/canonical.py::decision_digest 로 낸다 (접두 sha256: 포함).
- runlog · 카드 JSON 은 새 키를 덧붙인다 · 파일마다 원래 indent · ensure_ascii=False 를 지킨다.

■ 6. 복귀 (사용자가 "돌아가자" 할 때)
- 이 세션이 kb/projects/handoff_<날짜>_return_to_origin.md 를 쓴다 (선례 handoff_2026_12_01_return_to_origin.md) — §0 에 friendly 세션용 프롬프트.
- 먼저 가상 머지로 충돌을 잰다 (아무것도 안 바꾼다):
    git fetch origin claude/friendly-meitner-lldvar <이 세션 브랜치>
    git merge-tree --write-tree origin/claude/friendly-meitner-lldvar origin/<이 세션 브랜치> | tail -5   # 충돌 줄이 없어야 한다
- friendly 가 이 카드 커밋에서 안 움직였으면: friendly 쪽에서 git merge --ff-only origin/<이 세션 브랜치> 한 줄 (충돌 0).
- friendly 가 움직였으면 (메모 · litdb 커밋): 이 세션 브랜치에서 먼저 git merge --no-ff origin/claude/friendly-meitner-lldvar →
  충돌은 생성 파일이면 도구로 다시 만들고 · litdb 표 · open_items 는 양쪽 행을 다 남기고 → lint 0 · validate ✅ · 웹앱 시험 확인 → push →
  그 다음 friendly 쪽은 git merge --ff-only origin/<이 세션 브랜치> (friendly 에서 rebase · force 금지).
- 복귀 카드에 원격 상태 (gabia wad_u · lab ~/wt_litdb_gaps 의 HEAD · 마지막 실측 시각) 와 이 세션에서 바뀐 원장 목록을 적는다.
- lab ~/wt_litdb_gaps 를 복귀 뒤 friendly 로 돌리는 한 줄도 복귀 카드에 적는다:
    git -C ~/wt_litdb_gaps fetch -q origin claude/friendly-meitner-lldvar && git -C ~/wt_litdb_gaps checkout -q --detach FETCH_HEAD
- 로컬 웹앱 안내: 로컬 127.0.0.1:5001 은 로컬 체크아웃을 읽는다 — 대피 중 로컬을 대피 브랜치로 옮겼으면
  git switch claude/friendly-meitner-lldvar && git pull --ff-only · friendly 에 있었으면 git pull --ff-only.
```

## 1. W_ad Ag–C|Li U 단계 — gabia 큐 진행 중 (트랙 W_ad · 1저자 = 사용자)

**정한 것 (원장 · 다시 논증하지 않는다)**
- 사전등록 `db/properties/wad_agc_li_interfaces_prereg_2026_12_01.json` (sha256 c3a62f08…) + 덧붙임 2 (B8a Li₃Ag · 사전등록 안 키) · 3 (보고 · 마감 규칙) · 4 (S0 창 옮겨 한 번 더 · 합친 격자) · 5 (네 쌍 갈래).
  결정 `D-2026-12-02-wad-agc-li-prereg-addendum4` · `D-2026-12-02-wad-agc-li-prereg-addendum5` (둘 다 비준 · active).
- 덧붙임 5 (사용자 12-02 AskUserQuestion · 권고 넷 다): B4 → LiCl(110) ('LiCl(100) 아님' 라벨) · B5ctl → 빼기 ('맞춤 없음 (S0 격자 · 덧붙임 5)') · B6 → 상한 20 · 'U 단계만 (DFT 검증 없음)' · 큐 맨 뒤 · E2 → Li(100) ('다른 쌍은 Li(110)').
- 도구 `tools/wad/agc_li.py` sha256 `d91bf64b909398caa770876d2609480723bbee29dd0d7f26fca483669ceee840` (ee3638bbb · selftest 328 · 전수 변이 250/250) · 러너 `agc_li_queue_gabia.sh` `8146ddb7…` (selftest 37).
- 공존: 예외 (8) = B 자리 2 단계 (tmux `bsite_s2`) 옆 UMA 만. B 자리가 끝나면 큐는 도는 잡만 끝내고 서고 (종료 15) 예외는 소멸한다.
  ⛔ 사용자 12-02 '권고대로' (새 예외 (9) 를 b2o3 사슬 옆에) 는 **만들지 않았다** — b2o3 카드 운영 규칙 '9 단계가 도는 동안 gabia 에 다른 GPU 잡 (UMA · pw.x) 금지'
  · 사슬 이완 `GPU_EXCLUSIVE=1 MIN_FREE_MIB=45000`. B 자리 끝 어림 12-09 – 12-18. 그 전에 U 단계가 못 끝나면 그때 사용자에게 다시 묻는다 (b2o3 규칙을 같이 보여 준다).

**지금 (13:18:40 KST 실측)**
- 큐 시작 13:17:57 · 결정 active ✓ · torch 2.8.0+cu128 · fairchem 2.19.0 · ase 3.28.0 · repo b09a823ad.
- 첫 잡 `P0__eos_Li15Ag` (시작 전 GPU 36,216 MiB · host 51,437 MiB) · P0 0/3 (포아송 · Li₁₅Ag EOS · B8a 포아송) · 계획 ④ 통과 (B8b G6 3 % 안).
- B8a 덧붙임 = 부정합 쌍 (|−6.160 %| > 1 %) → 9 위치 · bcc 이어짐 덧점 없음 (덧붙임 2 ③).

**감시 (진행만 · 값 없음)** — 블록 노트 '감시' 절 그대로:
```bash
watch -n 30 'R=/data/work/runs/wad_agc_li_u_2026_12_01; tmux ls 2>/dev/null | grep -E "wad_u|bsite_s2"; tail -n 3 $R/queue.log 2>/dev/null | cut -c1-140; /data/apps/miniforge3/envs/uma/bin/python /data/work/wt_wad_u/tools/wad/agc_li.py --status $R 2>/dev/null | cut -c1-140; tail -n 1 $R/queue_STOPPED.txt 2>/dev/null | cut -c1-140; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader'
```

**큐가 서면** (`$R/queue_STOPPED.txt` · 종료 코드는 큐 머리글)
- 15 = B 자리 끝 → 예외 소멸 · 남은 잡은 새 결정 (위 ⛔ 줄 · 사용자에게).
- 2 = UMA 가드 ③ (우리 잡 6,000 MiB) — B6 두께 대조 붙음 793 원자 (시험 격자 어림) 가 걸릴 수 있다 · B6 이 맨 뒤라 그때는 다른 쌍이 끝나 있다 → 사용자에게 (B6 만 남은 것을 보여 준다).
- 그 밖 → 블록 노트 '못 하는 것' · 러너 머리글 · 사용자에게.

**판독** — 사용자가 부를 때만 (`agc_li.py --readout` · UMA 표지 · 덧붙임 3 보고 규칙 · 덧붙임 5 라벨 · B6 'U 단계만').

**조수가 남긴 질문 셋 (12-02 · 사전등록대로 처리)** — B8b G6 는 계획 ④ 가 봤다 (통과) · B6 판독 §10 고르기는 남기고 'D 위치 아님' 라벨 · Li(111) γ 사다리 8 잡 유지 (γLi,min = 세 면 최솟값).

## 2. litdb 빠진 그림 — 진단 끝 · 고치기 (트랙 litdb · 도구)

**배경** — `--audit` 확인 필요 88 편 중 digest 가 다루는 그림인데 크롭이 없는 논문 57 편 · 키 116 (사용자 12-02 *'개선할 수 있는부분이면 끝까지가도 되고'*).
- 진단 기능 `extract_figures.py --why_gaps` (519bec1f3 · 읽기만 · selftest 265 · 변이 21 · `--audit` 출력 전후 바이트 같음).
- lab 실측 (12-02): `litdb/_curation/crop_gaps_why_2026_12_02.json` (inbox 만 → 111 pdf_not_found) · `…_found.json` (원본 PDF 를 링크로 모은 폴더 · 출처 89 중 88 연결).

**원인 (found 판 · 키 116)**

| 원인 | 수 | 메모 |
|---|---|---|
| found_now | 22 | 지금 추출기는 자른다 — 빠진 것만 채우면 된다 (bucci2017 f3 f4 · kim2025 f1 f2 · kim2026_hts f2 f3 · ma2024 f3 f4 · zaby2026 fS3 fS5 fS18 …) |
| caption_mid_block | 15 | 캡션 줄이 글 덩어리 가운데 (huang2022 f2 · huang2025 f13 · jadidi2023 f3 · kahle2020 f7 f13 · lischka2025 f1 · nadeem2023 f4 · patil1987 f1 f4 f5 · sakuda2013 f5 · storakers1997 f5 f7 · zaby2026 f5 · kim2026_cnf fS7) |
| crop_no_graphics | 14 | 캡션 쪽에 그래픽 없음 (다른 쪽 · 옆캡션 · 래스터) — 하나씩 본다 |
| crop_no_region | 9 | 캡션 위를 산문 · 머리글 띠가 막음 (aqib fS8 · kim2026_cnf fS12 fS13 · kurniawan f3 · mun2025 f6 · nguyen2020 f5 · patil f2 · peng2023 f1 · whitten f5) |
| caption_rejected | 7 | kahle2020: 'Fig. 2' 만 있는 줄 · SI 'Fig. S2 We plot …' ('We' 가 VERBS) · chen2011 f5 'Fig. 5 illustrates how' (본문 — 진짜 캡션은 따로?) · pranami2015 fS2 'Figure 2(a):' (라벨 꼴) |
| no_text | 29 | 그 번호가 PDF 글에 한 번도 없음 · 0.1 s 로 끝난 편 다수 · roman2026 · liu2026 은 본문과 SI 에 **같은 파일** 이 잡혔다 → 판이 다르거나 연결이 틀렸을 수 있다 (먼저 확인) |
| pdf_not_found | 16 | liu2024 SI 13 = 원본이 Word (.docx) · park2026 본문 PDF 없음 · kang2025 SI (`adma202416872sup0001suppmat`) 없음 |
| 그 밖 | 4 | 나사 문서 둘 글자 층 없음 · storakers1997 f1 참조만 · mesarovic f6 거의 백지 |

**다음 (순서 · 결과 전 규칙은 해당 없음 — 그림 크롭)**
1. **빠진 것만 채우는 다시 자르기** (새 플래그 · 예 `--fill_gaps`): `--why_gaps` 대상과 같은 고르기 → 임시 폴더로 추출 → 빠진 키만 figures.json · PNG 에 더한다 (있는 항목 · `recrop` · `manual_crop` 은 그대로 · 항목에 'gap_fill 날짜' 표지) · selftest 음성 (있는 키 덮어쓰기 거부 · 다른 키 안 바뀜 · 해시).
2. **덩어리 가운데 캡션** — 블록을 캡션 줄에서 나눠 캡션 판정에 넣기 (extract · why · why_gaps 가 같은 길) · selftest (덩어리 9 번째 줄 캡션) · 과거 크롭 대조 (`--audit` 전후 · 기존 크롭 수 안 줄어야).
3. **caption_rejected 손질** — 'Fig. N' 단독 줄 + 다음 블록 · 'We …' 로 시작하는 SI 캡션 (kahle2020 꼴) · 'Figure 2(a):' 라벨 — 음성 시험 ('We show in Fig. 2 …' 본문은 여전히 본문).
4. **no_text 29 확인** — lab 에서 그 PDF 들 쪽 수 · 글자 수 · 'Fig' 등장 수만 찍는 검사 한 줄 (보고 JSON 의 `pdf.main` · `pdf.si` 경로) → 판이 다르면 원본 찾기 · 같은 파일 두 번이면 매처 손질.
5. crop_no_graphics · crop_no_region 하나씩 (보고의 `why_cmd` 로 lab 에서 `--why --why_key`).
6. lab 블록 하나로 ① ② ③ 를 돌리고 push → 새 크롭을 **열어서** 본다 (CLAUDE.md litdb 규칙 · 본 그림 / 안 본 그림 구분).

**lab 사실 (12-02)**
- `~/litdb-api` = 브랜치 `litdb-api/2026-11-29` (**바꾸지 않는다** · 다른 일이 쓴다) · PDF inbox `~/litdb-api/litdb/inbox`.
- `~/wt_litdb_gaps` = 우리 브랜치를 꺼낸 sparse worktree (그림 PNG 없음 · `'/*' '!/litdb/figures/**/*.png'` · detached `a9535a2a5`).
  ⚠ 다시 자르기 (1) 는 PNG 를 써야 한다 — 그 슬러그 폴더를 sparse 에 넣거나 (`git sparse-checkout add '/litdb/figures/<slug>/'`) `git add --sparse` 로 올린다. 대피 동안 push 는 `HEAD:<이 세션 브랜치>`.
  ⏩ **12-02 (대피 세션)**: 위 `'/litdb/figures/<slug>/'` 는 PNG 를 못 꺼낸다 (`'!/litdb/figures/**/*.png'` 가 이긴다 · 임시 저장소 실측) → **`'/litdb/figures/<slug>/*.png'`** 로 쓴다 (`--fill_gaps` 안내 줄도 고침). 다음 (1) 은 끝났다 — lab d065568d3 · 21 장 · 판정 · 처분 `litdb/_curation/crop_gaps_fill_2026_12_02_review.json`.
- `~/litdb_gap_inbox` = 원본 PDF 링크 폴더 (`figures.json` sources 경로 그대로 · 복사 아님) · 만든 스크립트 `~/link_gap_pdfs.py` (뿌리: inbox · 바탕화면 · 문서 · 다운로드 · OneDrive).
- lab python = `~/.venvs/litdb/bin/python3`.

## 3. [혁주] 사례 B · 공유 보고서 (트랙 [혁주] · 1저자 = 혁주 · 계산 결정 = 사용자)

- 통합 보고서 `docs/collab/sulfide_se_interface_thermo_2026_11_17.html` 3 절: B.4 LZO 안정 창 (1b 카드 허용 문장 · 주의 상자) · B.5 ZrO₂ 띠틈 (2a 개정 2) · B.6 해석 — 4e6137c7d · 웹앱 `/interface-thermo` 반영.
- 1b 카드 §5b 금지값 (LiO₈ 계단 3.37 V) 을 LZO 보고서 두 장 (11-23 판 · 11-17 진행판) 에서 뺐다 (뜻 그대로).
- 남은 것 (사용자가 시킬 때만): 부록 A 에 B.4 · ZrO₂ 방법 줄 · 요약 절 · 폰 폭 B.3 표 'LPSCl' 줄바꿈 (원래 것) · kicker 대비 (원래 것).

## 4. 그 밖 · 대기

- **b2o3 사슬 (gabia)**: B 자리 2 단계 끝 (어림 12-09 – 12-18) 을 기다린다 · kgy `sp_read_v2.json` 회수 대기 (작업 #100).
- **hit RTX 5060 Ti 16 GB** (사용자 12-02 *'설치하면 다시 얘기해줄게 hit에 할거고 teamviewer로 할거라서 거기 앱에 하면 좋을듯'* · *'gpu 오면 얘기해줄게 그때 작업하자'*) —
  설치 뒤 hit 의 Claude 앱에 'GPU 인계 섹션' (우리 일을 그대로 가져가고 GPU 실행이 필요할 때 넘기는 자리) 을 만든다. 지금은 손대지 않는다.
  참고: 이 클라우드 세션이 붙일 수 있는 로컬 폴더는 12-02 에 0 개였다 (Remote Control 미설정).
- **🔔 줄** (`grep -n "🔔 용훈 포메이션" kb/open_items.md`): DEM 편지 (V5 · '아직 안옴') · 우주 사이트 장면 점수 (사용자가 읽은 뒤) · ③ 사면체 자리 MD (kgy · 학교 3090 · 사용자가 알려 줌).
- **AVI**: hj01 최종 r13 · 승인 ② · 최종 인계 ZIP · 검사 스크립트 ZIP 보냄 (`kb/projects/avi_hj01_handoff_2026_12_01.md`) · 목소리 결정 (공개판 Typecast 문정 · 내부 MeloTTS).

## 5. 이 세션이 대피 직전에 한 것 (12-02)

- [혁주] 사례 B 반영 + 금지값 정리 (`4e6137c7d`).
- 추출기: 쉼표 캡션 규칙 + zhou2026 SI 그림 3-11 키 `fS3` → `fS3-11` (`3d97d1ca9`) · lu2024 그림 1 · 4 쪽 선 3 px 깎기 (`0c48e89f4` · 전체 18,649 장 중 그 둘뿐) · 추출기 뒤처리 닫음 (`0a626df35`).
- `--why_gaps` 진단 (`519bec1f3` · WIP 저장 `816857056` · `293e91a57` 을 대체) · lab 실측 회수 (`a9535a2a5` · 사용자).
- W_ad 덧붙임 5 도구 (`ee3638bbb`) · 기록 (`b09a823ad`) · gabia 블록 1 · 2 · B8a → 큐 시작 기록 (`71ec35758`).

## 6. 복귀 체크리스트 (복귀 카드에 옮길 것)

- [ ] friendly 가 이 카드 커밋에서 움직였는가 (`git log origin/claude/friendly-meitner-lldvar`) → 안 움직였으면 ff-only · 움직였으면 대피 브랜치에서 먼저 --no-ff 머지
- [ ] 가상 머지 `git merge-tree --write-tree` 에 충돌 줄 0
- [ ] 생성 파일 다시 만들기 (kb_wiki index · reviews --write) · lint 0 errors · validate_canonical ✅ · convention_check 0 · build_index --check 0 · 공유 보고서 시험
- [ ] 원격 마지막 실측 (gabia wad_u · lab ~/wt_litdb_gaps HEAD · 시각) · 이 세션에서 바뀐 원장 목록 (카드 · runlog · decisions · open_items · litdb · 공유 보고서)
- [ ] lab ~/wt_litdb_gaps 를 friendly 로 되돌리는 한 줄 (■6)
- [ ] CLAUDE.md 를 고쳤으면 그 줄을 복귀 카드에 적는다
- [ ] 로컬 웹앱 안내 (■6 마지막 줄)
