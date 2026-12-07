---
title: "복귀 카드 — 대피 브랜치 claude/evac-2026-12-02 를 friendly 로 (2026-12-07 · litdb 두 세션 합침 · DEM 요청문 03)"
date: 2026-12-07
updated: 2026-12-07
tags: [merge, handoff, return, evacuation, litdb, dem, wad, ibb, k1]
status: 준비 끝 — 대피 세션이 friendly b176895bc 를 3be2ecec9 로 먼저 들여 push 했다 · 사용자가 §0 을 본 세션 (friendly) 에, §0b 를 litdb 정리 세션에 붙인다
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: empirical
evidenceScope: single-source
---

# 복귀 카드 — `claude/evac-2026-12-02` → `claude/friendly-meitner-lldvar` (2026-12-07)

> 사용자 12-07: *"이제 원래 브랜치로 돌아가야되니까 충돌안되게 잘 머지할 수 있도록 프롬프트 써주고"* ·
> *"원래 브랜치에 대피소에 있는 litdb들 잘 돌아갈 수 있도록 해줘"*.
> 선례: `kb/projects/handoff_2026_12_01_return_to_origin.md` · 대피 인계 `kb/projects/handoff_2026_12_02_evacuation.md` ■5 · ■6 · §6.
>
> **실측 (2026-12-07 · 대피 세션 · 이 카드의 마지막 갱신)**
> · merge-base `d7066cde9` (대피 카드 커밋) · friendly 끝 **`b176895bc`** (litdb 정리 세션 커밋 21 · 12-06 · 전부 `litdb: …`).
> · 대피 세션이 friendly 를 `--no-ff` 로 먼저 들였다 → 병합 **`3be2ecec9`** (push 끝) · 그 위에 이 카드 커밋 ⇒ friendly 쪽은 **ff-only 한 줄** (§0 ■1 경우 B).
> · 충돌 여섯 (전부 litdb):
>   ① `litdb/_curation/api_litdb_list_20261206.json` ② `litdb/_curation/batch_2026_12_06_api_claude/README.md` — 두 세션이 같은 날 **같은 이름으로 다른 묶음**을 반입
>     (대피 = 키 1 · 4 · 5 · 7 · 8 · friendly = 키 1 · 2 · 3 · 6 · 9 · 10 · ⚠ 키 1 이 서로 다른 논문) → friendly 판이 원래 이름을 갖고, 대피 판은
>     `api_litdb_list_20261206_evac.json` · `README_evac.md` 로 옮겼다 (대피 쪽 `run_lab.sh` 의 목록 경로 · open_items 줄도 같이).
>   ③ `litdb/comparison_vs_ours_DEM.md` — 양쪽이 같은 번호 I-37 로 절을 더했다 → friendly 의 Xie 절 = **I-37** · 대피의 취성 파괴 부류 지도 = **I-38** (머리에 옛 번호 적음).
>   ④ `litdb/figures/_sources.json` — 3-way 합집합 (base 735 · 대피 758 · friendly 735 → **758 키** · 양쪽이 바꾼 키 = sakuda2013 하나 · 잃은 키 0).
>   ⑤ `litdb/figures/sakuda2013_sulfide_mechanical_property/figures.json` — f1–f6 (f5 = 대피 12-02 `--fill_gaps`) + fS1–fS3 (friendly 12-06 SI 손 크롭) = **9 장** · `_sources` figures 9.
>   ⑥ `litdb/INDEX_DEM.md` — 생성 파일 → `python3 tools/litdb/build_index.py` 로 다시 만듦.
> · **겹친 논문 하나 — Xie 2024** (*Adv. Energy Mater.* 14, 2304230): `xie2024_grain_boundaries_surfaces_electronic_mechanical_solid_electrolytes` (friendly · 12-06 묶음 10 번 · 그림 20) ·
>   `xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes` (대피 · 12-07 취성 파괴 키 1 · 공개 저장소 원자료 대조 · DEM 부류 표지 · 그림 20). 둘 다 남기고 대피 쪽 카드 · INDEX 두 행 ·
>   comparison `[Xie24GB]` 행에 교차 표지를 달았다 (friendly 쪽 카드는 안 건드림) — 하나로 합칠지는 사용자 결정 (§3).
> · 보호 경로 (`db/file_comments.json` · `db/file_highlights.json` · `db/note_images/`) = friendly 판 그대로 (차이 0).
> · 병합 뒤 점검 (12-07): kb lint 0 errors · validate_canonical 결정 234 · 판정 8 · 그래프 ✅ · 배선 일치 · convention 0 위반 · build_index --check rc 0
>   (표 셀 0 · 옛 조각 경고 69 / 148 / 121 = 병합 전과 같음) · 웹앱 시험 공유 보고서 · 문헌 · 우주 51 passed · 전체 웹앱 시험 712 passed · 1 skipped (실패 0) · 가짜 실행기 시험 `test_run_lab.sh` 24/24.
> · 다른 가지: `litdb-api/2026-11-29` 는 조상이 아니지만 **내용은 다 들어와 있다** (그 가지가 바꾼 446 파일 중 지금과 다른 48 개 = 전부 그 뒤 대피 쪽이 고친 새 판) → 들일 것 없음.
>   `lit-reader` (다른 트랙 · 링크로만 잇는 가지) · `claude/wip-20261021/evac` (10-21 백업) 은 들이지 않는다.

## 0. 본 세션 (friendly) 에 붙여 넣을 프롬프트

```text
[본 세션 복귀 — 2026-12-07 · 대피 브랜치 claude/evac-2026-12-02 들이기]

너는 Yonghoon-DEM-DFT 캠페인의 본 세션이다 (브랜치 claude/friendly-meitner-lldvar). 12-02 에 사용자가 대피 세션
(브랜치 claude/evac-2026-12-02) 으로 옮겼고, 그동안 friendly 에는 litdb 정리 세션 커밋만 올라갔다 (12-06 · 끝 b176895bc).
대피 세션이 12-07 에 friendly b176895bc 를 먼저 들여 두었다 (병합 3be2ecec9) — 보통은 ff-only 한 줄이다.
할 일: 들이고 → 점검 → push → litdb 정리 세션 · 사용자 로컬 (웹앱 · lab) 을 맞추고 → 원장 · 기록으로 상태를 다시 맞춘 뒤 이어서 일한다.
복귀 카드 = kb/projects/handoff_2026_12_07_return_to_origin.md (이 글의 원본 · 머리 실측 · §1–§4 가 자세한 목록).
⛔ origin/main 으로 머지하거나 push 하지 않는다 · 대피 브랜치는 지우지 않는다 · friendly 에서 rebase · force 금지.
⛔ 손대지 않는다: db/file_comments.json · db/file_highlights.json · db/note_images/ (사용자 로컬 웹앱) · litdb 정리 세션이 만든 digest · 그림.

■ 0. 아무것도 쓰기 전에
    set -o pipefail
    git rev-parse --abbrev-ref HEAD                                   # claude/friendly-meitner-lldvar
    git status --short                                                # 비어 있어야 한다
    git fetch origin claude/friendly-meitner-lldvar claude/evac-2026-12-02
    git log --oneline origin/claude/friendly-meitner-lldvar..HEAD     # 0 이어야 한다
    git log --oneline -3 origin/claude/evac-2026-12-02                # 맨 위 = 'Evacuation return card 2026-12-07 …' 커밋 (덧붙임 커밋이 그 위에 더 있을 수 있다 · 전부 병합 3be2ecec9 위)
    git merge-base --is-ancestor origin/claude/friendly-meitner-lldvar origin/claude/evac-2026-12-02 && echo FF가능

■ 1. 들이기
  경우 B (FF가능 — 12-07 기대값):
    git merge --ff-only origin/claude/evac-2026-12-02 && git push origin claude/friendly-meitner-lldvar
  경우 C (FF가능 아님 — litdb 정리 세션이 b176895bc 뒤로 또 push 했다): friendly 에서 직접 머지하지 않는다.
    git switch -c tmp-evac origin/claude/evac-2026-12-02
    git merge --no-ff origin/claude/friendly-meitner-lldvar
    충돌 규칙 (12-07 대피 세션이 쓴 규칙 · 복귀 카드 머리 ①–⑥):
    · litdb/figures/_sources.json — 3-way 합집합 (키를 다 남긴다 · 같은 키를 양쪽이 다르게 바꿨으면 그 폴더 figures.json 을 먼저 합치고
      'figures' = 합친 그림 수 · 'pdfs' = 합집합) · json.load 로 읽히는지 · 원래 꼴 (indent 1 · ensure_ascii=False · 끝 줄바꿈).
    · litdb/figures/<slug>/figures.json — 그림 항목 합집합 (key 기준 · 양쪽 다 남긴다 · 순서 = 본문 그림 → SI · gap_fill_log · note 같은 기록 키도 둘 다) ·
      폴더의 PNG 수와 항목 수가 맞는지.
    · litdb/INDEX.md · litdb/comparison_vs_ours.md · litdb/comparison_vs_ours_DEM.md · litdb/_curation/wishlist.md · litdb/pdf_map.tsv · kb/open_items.md
      — 양쪽 행을 다 남긴다 (같은 절 번호가 겹치면 나중 것의 번호를 하나 올리고 그 머리에 옛 번호를 적는다).
    · 같은 이름의 새 파일 (add/add) 이 서로 다른 내용이면 friendly 판이 이름을 갖고 대피 판에 _evac 를 붙인다 (그 파일을 가리키는 대피 쪽 기록도 고친다).
    · 생성 파일은 손으로 풀지 않는다 — litdb/INDEX_DEM.md (python3 tools/litdb/build_index.py) · kb/index.md (python3 tools/kb_wiki.py index).
    · db/file_comments.json · db/file_highlights.json · db/note_images/ 가 충돌하면 friendly 판 (git checkout --theirs) — 대피 쪽은 안 건드렸다.
    · 같은 논문 카드가 또 겹치면 (slug 이 다르면 git 충돌이 안 난다 — DOI · 제목으로 찾는다) 둘 다 두고 사용자에게 보인다.
    ■2 점검 뒤: git push origin tmp-evac:claude/evac-2026-12-02 (fast-forward 여야 한다 — 아니면 멈추고 묻는다) → 경우 B.

■ 2. 점검 (대피 세션 12-07 · 병합 3be2ecec9 실측 = 기대값)
    python3 tools/kb_wiki.py lint | tail -1               # RESULT: 0 errors
    python3 tools/db/validate_canonical.py | tail -3      # 거버넌스 결정 235 · 판정 8 · 그래프 무결성 ✅ · 배선 전부 일치
    python3 tools/convention_check.py | tail -1           # RESULT: 0 위반
    python3 tools/litdb/build_index.py --check > /tmp/bi.log; echo rc=$?   # rc=0 (표 셀 0 · 옛 조각 경고 69 / 148 / 121 은 전부터 있던 것)
    bash litdb/_curation/batch_fracture/test_run_lab.sh | tail -1          # 시험 24/24
    python3 -m pytest -q webapp/tests                     # 712 passed · 1 skipped (≈ 14 분 · 실패 0 — 12-01 의 recent_digests 1 실패도 이제 통과)
  다른 실패가 있으면 멈추고 본다.

■ 3. 네 기억은 12-02 에 멈춰 있다 — 들인 뒤 먼저 다시 읽는다
- CLAUDE.md 가 대피 중 바뀌었다 (다시 읽는다): ① §소통 '서버매니저' (사용자 12-03 · 바깥 컴퓨터 (lmb) 의 ibb 잡 요청 → 받기 · 검수 · 판정 기준 ·
  제출 블록 · watch · 카톡 회신 · 회수) ② 계산 자원 'ibb' 줄 (학교 GPU 클러스터 · qos rtx3090-5 · 한 노드 안 · 2027-01-02 까지) ③ 감시 블록
  'watch 는 잡에 맞춘 감시 스크립트 · 서버매니저 ⑤ 형식' ④ vc-relax 예외 목록 끝에 12-03 [혁주] Li₂ZrO₃ ibb 재현 1 ⑤ hit 줄 (5060 Ti 취소 · 카드 찾는 중).
- kb/open_items.md 머리 '지금 상태 — 2026-12-07 (밤 · 복귀 직전)' (grep -n "지금 상태" kb/open_items.md | head -2) · 🔔 줄 (grep -n "🔔 용훈 포메이션" kb/open_items.md).
- 이 카드 §1 (대피 중 한 것) · §2 (litdb 정리 세션과 겹친 것) · §3 (사용자 결정 대기).

■ 4. 원장에서 바뀐 것 (대피 중 새 결정 5 · 전부 active · 바뀐 옛 결정 0 · 원장이 정본)
- 우주 K1 열팽창 α(T): D-2026-12-02-space-k1-lpscl-alpha-t-amend5-ibb (기계 ibb) → D-2026-12-06-space-k1-lpscl-alpha-t-amend6-kgy (결과 전 kgy 로).
- ③ Li 24g/48h 사면체 자리: D-2026-12-02-li-tetra-site-occupancy-amend2-ibb → D-2026-12-06-li-tetra-site-occupancy-amend3-kgy →
  D-2026-12-06-li-tetra-site-occupancy-closed (마감 · 모든 온도 비교 불가 · G5).

■ 5. 원격 (대피 세션 마지막 기록 = open_items 줄 · 그 뒤는 사용자가 붙이는 화면으로만)
- kgy — K1 주 15 런 (12-07 11:06 시작 · queue_3 · 각 220 ps · turbo) → G8 UMA 둘 → G8 DFT (밖 잡) 앞에서 멈춘다 ·
  ⚠ C3 · G7 은 띄우기 전 카드를 다시 보고 사용자 결정 · 사용자 12-07 'kgy 는 놔두지' (K1 은 kgy 그대로 · ibb 병렬 안 함).
- gabia — B 자리 DFT 단계 2 (tmux bsite_s2 · pw.x 36 GB) → 끝나면 b2o3 사슬 (b2o3_chain · 12-01 19:37 무장) 이 이완 셋 → 12 단계 ·
  W_ad U 단계 큐 (wad_u) 는 B6 두께 잡 하나 남기고 섰다 (가드 3) → 사용자 12-02 '나중에 혼자' (gabia 에 다른 GPU 잡이 없을 때 같은 판으로 그 한 잡만).
- ibb — 우리 잡 하나: gbsep010 398789 (DEM 요청문 03 입계 분리 곡선 · 3090 한 장 · 12-07 밤 · ■7) · 나머지 빈 GPU 는 DEM 쪽이 쓴다 (사용자 12-07) · 바깥 컴퓨터 (lmb) 요청이 오면 '서버매니저' 절차
  (첫 사례 12-03 Li₂ZrO₃ 띠틈 재현 383558 · 끝 · 기록 db/inputs/ibb_lmb_2026_12_03/ · db/properties/ibb_gpu_benchmark_2026_12_03.json).
- lab — ~/wt_litdb_gaps 는 대피 동안 대피 브랜치로 push 했다. 들이고 push 한 뒤 사용자에게 이 한 줄 (friendly 로 되돌리기):
    git -C ~/wt_litdb_gaps fetch -q origin claude/friendly-meitner-lldvar && git -C ~/wt_litdb_gaps checkout -q --detach FETCH_HEAD
  그 뒤 lab 블록의 push 줄은 다시 git push origin HEAD:claude/friendly-meitner-lldvar.
- hit — RTX 5060 Ti 취소 (높이 120 mm > 한도 111 mm) · 카드 찾는 중 · 그동안 GPU 일은 ibb.
- ⚠ 들인 뒤부터 원격 붙여넣기 블록의 fetch · checkout · push 는 friendly 로. 메인 저장소: gabia /data/work/repo · kgy ~/lldvar.
  원격 push 는 자격 증명을 묻는다 — 인증 줄 뒤에 다른 줄을 두지 않는다.
  ⚠ 대피 브랜치 커밋에 떠 있는 원격 worktree (gabia W_ad · B 자리 · kgy K1 · Li 자리) 는 그 잡이 끝날 때까지 지우거나 옮기지 않는다.

■ 6. litdb
- 대피 중 들어온 것: 빠진 그림 메우기 ① ② ③ ②b (tools/litdb/extract_figures.py · --fill_gaps · 덩어리 가운데 캡션 · 글꼴 짝 · 패널 묶음 ·
  기록 litdb/_curation/crop_gaps_*) · 12-06 다섯 편 (키 1 · 4 · 5 · 7 · 8 · 목록 api_litdb_list_20261206_evac.json · README_evac.md) ·
  12-07 취성 파괴 · DEM-DFT 14 편 (Claude API · lab · $58.82 · 목록 api_litdb_list_fracture.json · INDEX '🔨' 절 · comparison 참조 키 14 ·
  comparison_vs_ours_DEM §I-38 · 코드 · 자료 대조 키 1 (Xie 저장소) · 2 · 7 · 13 (Zenodo) · litdb/_curation/batch_fracture/).
- 같은 논문 카드 둘 (Xie 2024) — ✅ 사용자 12-07 '권고대로': 대피 쪽 카드 (xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes) 가 W_ad · DEM 쪽 정본 · friendly 쪽 카드 머리에는
  litdb 정리 세션이 같은 논문 표지 한 줄을 단다 (§0b ② · 그 세션 몫) · 두 카드를 하나로 다시 쓰지 않는다.
- litdb 정리 세션 맞추기: 들이고 push 한 뒤 사용자에게 말한다 — litdb 정리 세션에 복귀 카드 §0b 를 붙여 달라고
  (그 세션이 다음 커밋 전에 friendly 를 받아야 push 가 거절되지 않는다).
- Claude API 로 litdb 묶음을 다시 돌릴 때 = litdb/_curation/batch_fracture/run_lab.sh 꼴 (셸 변수 정리 · 목록 경로 고정 · --status ·
  큰 첨부는 목록 · 작은 글 파일만 담은 조회 ZIP).

■ 7. W_ad · DEM 요청문 03 (트랙 W_ad (DEM-DFT) · 1저자 = 사용자)
- 회신문 보냄 (kb/projects/dem_request03_lpscl_gb_2026_12_07.md §5 · 보낸 판의 '§I-37' = 지금 §I-38).
- DEM 이 답함 (같은 파일 §6 — T(δ) 꼴 = 이완 W_sep + 수치 표 (δ · ΔE/A · T) + UBER 넷 · a 0.25 µm · d 0.866 µm · 결정식 · 우리 검산 일치).
- ✅ (2) 보고량 카드 — 대피 세션이 12-07 밤에 썼고 사용자가 비준했다 (D-2026-12-07-dem-req03-gb-rigid-separation active ·
  db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json) · 1 단계 010_0.25 ibb 잡 **JOBID 398789** (12-07 밤 제출 · 판 1ce156c54 · 문턱 셋 ✓ · 블록 = 카드 키 '⏩_제출_블록_2026_12_07') ·
  감시 watch -n 30 'VERDICT=none bash $HOME/work/wt_gbsep/tools/electronic/watch_qe_chain_ibb.sh 398789' · 값은 사용자가 판독을 부를 때만 (gb_rigid_separation.py read) ·
  ⚠ ibb worktree ~/work/wt_gbsep 는 대피 브랜치 커밋에 떠 있다 — 잡이 끝날 때까지 옮기지 않는다 · 아래 줄들은 카드 쓰기 전 기록.
- (옛 계획) (2) 보고량 카드 초안 — kb/templates/estimand_card.md 로 · 결정 원장 proposed · 사용자 비준 뒤 계산 · 카드는 사용자가 DEM 에 보낸다.
  계산 기계 = ibb RTX 3090 한 장 (사용자 12-07 밤 'ibb 한자리 남았어' · 그때 w1d_full 이 4 장 · qos rtx3090-5 · 그 자리는 그사이 찰 수 있다).
  순서: 카드 → 비준 → CPU 메모리 프로브 (검사용 · run 아님) 로 입계 셋 중 한 장 (24 GB) 에 드는 것부터 → 제출 블록 · watch (서버매니저 ⑤ 꼴).
  ⚠ 원자 수 = 010_0.25 156 · 110_0.47 208 · 111_0.45 312 (입계 셀 = 알갱이 둘) — 312 는 한 장에 안 들 수 있다 (그러면 장 수를 늘리거나 모델을 줄인다 · CLAUDE.md 계산 자원).
  적을 것 = 같은 파일 §6 끝 목록 (대상 셋 · 보고량 · 전단은 검토만 · 펠릿 E_eff 대 Song 질문 · 기계 · 일정).
- a5 (외주 VASP) — 반송이 오면 받아 들이고 회신 10 (🔔).

■ 8. 사용자 로컬 웹앱 (127.0.0.1:5001 은 사용자 로컬 체크아웃을 읽는다)
들이고 push 한 뒤 사용자에게 직접 말한다:
- 로컬이 대피 브랜치에 있으면 git switch claude/friendly-meitner-lldvar && git pull --ff-only · friendly 에 있었으면 git pull --ff-only (dftpull).
- 서버를 다시 띄운다 · 메모 저장 (notes 커밋) 은 friendly 에 쓰므로 pull 먼저.

■ 9. 이어서 할 것 (open_items '지금 상태' 와 같다)
- DEM 요청문 03 (2) 보고량 카드 (■7).
- K1 감시 (kgy) · G8 DFT 앞 멈춤 · C3 · G7 사용자 결정.
- b2o3 — bsite_s2 → b2o3 사슬 감시만 · 판독은 사용자가 부를 때.
- W_ad U 단계 B6 두께 한 잡 = gabia 가 빌 때 혼자 (사용자 12-02).
- litdb — 빠진 그림 남은 것 (사용자 12-02 '원래 브랜치에서 이어서' · litdb/_curation/crop_gaps_why_2026_12_02_found.json · 대피 중 ① ② ③ ②b 끝) ·
  Xie 카드 — litdb 정리 세션이 friendly 쪽 카드에 표지 한 줄을 달았는지 확인 (§0b ②).
- 🔔 용훈 포메이션 대기 줄들.
```

## 0b. litdb 정리 세션에 붙여 넣을 프롬프트

```text
[litdb 정리 세션 — 대피 브랜치 들이기 뒤 맞추기 (2026-12-07)]

friendly (claude/friendly-meitner-lldvar) 에 대피 세션 (claude/evac-2026-12-02) 커밋이 fast-forward 로 들어왔다
(본 세션이 복귀 카드 kb/projects/handoff_2026_12_07_return_to_origin.md 대로 들였다). 너의 12-06 커밋 21 개 (끝 b176895bc) 는 그 안에 그대로 있다
(대피 세션이 12-07 먼저 머지했다 · 병합 3be2ecec9 · 충돌 여섯 = 아래 ①–④ + INDEX_DEM 다시 만듦).
다음 커밋 전에:
    git status --short     # 하던 카드 작업이 있으면 커밋하지 말고 git stash push -u -m "pre-pull-2026-12-07" → 받기 → git stash pop
    git fetch origin claude/friendly-meitner-lldvar && git merge --ff-only origin/claude/friendly-meitner-lldvar
      # 로컬에만 있는 커밋이 있어 ff-only 가 거절되면: git merge --no-ff origin/claude/friendly-meitner-lldvar (충돌은 행 합집합 · _sources.json 키 합집합)
    git merge-base --is-ancestor 3be2ecec9 HEAD && echo 대피커밋_들어옴    # 안 나오면 본 세션이 아직 안 들였다 — 사용자에게 알리고 본 세션 push 뒤 다시 받는다
    python3 tools/litdb/build_index.py --check > /tmp/litdb_check.txt; echo rc=$?          # rc=0
들어온 것 중 너와 겹치는 것:
① 12-06 묶음 이름 — 너의 목록 · README 가 원래 이름 (litdb/_curation/api_litdb_list_20261206.json · batch_2026_12_06_api_claude/README.md) 을 그대로 갖는다.
   대피 세션도 같은 날 같은 이름으로 다른 다섯 편 (키 1 · 4 · 5 · 7 · 8) 을 반입했다 → 그쪽은 api_litdb_list_20261206_evac.json · README_evac.md 로 옮겼다
   (같은 폴더의 run_lab.sh 는 대피 쪽 것이다). ⚠ 두 목록에서 키 1 은 다른 논문이다 (너 = vajja2027 · 대피 = wang2026 가넷 리뷰).
② Xie 2024 (Adv. Energy Mater. 14, 2304230) 카드가 둘이다 — 너의 xie2024_grain_boundaries_surfaces_electronic_mechanical_solid_electrolytes (12-06 · DEM §I-37) 와
   대피 세션의 xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes (12-07 취성 파괴 묶음 키 1 · 공개 저장소 원자료 대조 · DEM 부류 표지 · DEM §I-38).
   대피 쪽에만 교차 표지를 달았다 (너의 카드는 안 건드렸다). ✅ 사용자 12-07 결정 (권고대로) — 대피 쪽 카드가 W_ad · DEM 쪽 정본이다.
   너의 카드 머리 (> slug 줄 바로 아래) 에 이 한 줄을 단다:
     > ⚠ 같은 논문 카드가 하나 더 있다 — `xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes` (12-07 · 공개 저장소 원자료 대조 · DEM 부류 표지 · comparison_vs_ours_DEM §I-38) = W_ad · DEM 쪽 정본 (사용자 12-07).
   두 카드를 하나로 다시 쓰지 않는다 · 그 밖은 고치거나 지우지 않는다 · 단 뒤 python3 tools/litdb/build_index.py --check (rc 0).
   참조 키 [Xie24GB] 는 두 카드가 같이 쓴다 (comparison_vs_ours.md 의 [Xie24GB] 행은 대피 쪽 행이다).
③ comparison_vs_ours_DEM.md — 너의 I-37 (Xie) 은 그대로 · 대피 세션의 취성 파괴 부류 지도는 I-38 로 그 뒤에 붙였다.
④ sakuda2013 figures.json — 너의 fS1–fS3 + 대피 세션 12-02 --fill_gaps 의 f5 (fig_5.png) = 9 장 · _sources.json 의 figures = 9.
   이 카드를 다시 자를 때 f5 를 지우지 않는다 (figures.json 의 gap_fill_log 가 그 기록이다).
⑤ 대피 중 들어온 digest — 12-06 다섯 편 (wang2026 가넷 리뷰 · sagagi2026 · li2026 황화물 막 · wang2026 Li 유기 골격 · wang2026 경계 계면상) ·
   12-07 취성 파괴 14 편 (xie2024_gb… · mehdizadeh2025 · ning2023 · yuan2026 · borgsmiller2022 · lin2025 · sorensen2025 · perera2024 · porz2017 · tian2019 ·
   niu2019 · mazhnik2019 · focassio2024 · pei2026) · INDEX.md · comparison_vs_ours.md · comparison_vs_ours_DEM.md · _sources.json · pdf_map.tsv · wishlist.md 에
   행 · 항목만 덧붙였다 — 이 행 · 항목은 고치거나 지우지 않는다.
⑥ 도구 — tools/litdb/extract_figures.py (빠진 그림 메우기: --fill_gaps · 덩어리 가운데 캡션 · 글꼴 짝 · 패널 묶음 · 검토자가 뺀 키는 다시 안 넣음) ·
   tools/litdb/run_space_codex.sh · tools/litdb/anthropic_digest.py — 같은 도구를 고칠 일이 있으면 받은 판 위에서.
⑦ 너의 12-06 새 그림 폴더 여섯 (chang2026 · dahari2026 · nam2026 · vajja2027 · wang2026 나트륨 DEM · xie2024_grain_boundaries…) 은 _sources.json 항목이 없다
   (네 커밋 그대로 · 병합이 만든 차이 아님) — 필요하면 네가 단다.
그 다음 하던 일을 잇는다.
⛔ 대피 브랜치 (claude/evac-2026-12-02) 에 쓰지 않는다 · rebase · force 하지 않는다 · 받기 전에 push 하지 않는다.
```

## 1. 이 대피 세션에서 한 것 (12-02 – 12-07 · first-parent 커밋 109 + 병합 `3be2ecec9` + 이 카드)

| 트랙 | 한 것 | 커밋 |
|---|---|---|
| ibb 학교 GPU 클러스터 (12-02 – 12-03) | 셋업 `setup/new_server_ibb_setup.sh` (kgy · gabia 와 같은 환경 · lab 중계 전송) · Phase 6 보정 통과 (A_s3 에너지 kgy · gabia 와 같음) · Phase 8 (GPU 메모리 피크 · 노드 넘는 k 풀 OOM) · qos rtx3090-5 · 한 달 · 4 장 시험 (평면파 ×1.34 · k 풀 ×1.59 · 3 장 대비) · 벤치마크 원장 · '서버매니저' 절차 · 감시 `tools/electronic/watch_qe_chain_ibb.sh` (selftest 29) · 첫 사례 Li₂ZrO₃ 띠틈 재현 383558 | `faa6215f7` · `43247107f` · `bb72342bf` · `f356e4fd4` · `3ece6dba2` · `8bafcf442` · `46b77f474` · `8cff8910a` · `a0d16ea39` · `ecd24a709` · `00d1ca7bd` |
| 우주 K1 α(T) (1저자 = 사용자) | 개정 5 (ibb) → 개정 6 (kgy · 결과 전) · 시작 조건 ②③ · 봉인 · 첫 잡 · G1 통과 · 파일럿 · G-mode · 주 15 런 시작 · 사용자 12-07 kgy 그대로 | `b5297bb2c` · `206f71a44` · `bffd2aa47` · `f812a46b9` · `5d9e53f85` · `43a3328d9` · `d397b15a5` |
| ③ Li 24g/48h 사면체 자리 | 개정 2 (ibb) · 개정 3 (kgy) · 블록 0 · 1 · 마감 (모든 온도 비교 불가 · G5) | `49351d8e3` · `99d1b982c` · `404b21efc` · `721d9a653` |
| W_ad U 단계 | 큐가 B6 두께 잡 하나 남기고 섬 (가드 3) · 사용자 '나중에 혼자' | `050c29e14` |
| litdb 빠진 그림 | ① fill_gaps 21 장 검토 · ② 덩어리 가운데 캡션 · ③ 굵은 머리 캡션 · 패널 · ②b 글꼴 짝 · 사용자 12-02 '원래 브랜치에서 이어서' | `5a14e6549` · `415576237` · `23ca8ce61` · `8b879a390` · `a4613148a` · `96085646c` · `dc1391e04` · `bf442691b` · `068638b94` |
| hit GPU 카드 | ASUS 5060 Ti 높이 때문에 취소 · 카드 찾는 중 | `012fc44e1` |
| litdb 12-06 다섯 편 | 목록 · lab 스크립트 · 반입 | `0460339f0` · `7c19c08e1` · `d7cd2a834` · `e138e09b8` |
| litdb 12-07 취성 파괴 14 편 | 읽기 목록 · 실행기 (시험 24/24) · 반입 · 키 13 Zenodo 대조 | `dc893036a` · `39ca234b8` · `746c38466` · `849d271c2` · `c893aa0fb` |
| DEM 요청문 03 (W_ad (DEM-DFT)) | 기록 · Xie 저장소 대조 · 회신문 (고침 셋) · DEM 답 · 검산 | `17d0719c9` · `37e7e7d1f` · `7daf01756` · `46a45d67e` · `c893aa0fb` · `3be2ecec9` |
| 복귀 | friendly 21 커밋을 먼저 들임 (충돌 여섯) · 이 카드 | `3be2ecec9` · 이 카드 커밋 |

## 2. litdb 정리 세션과 겹친 것 — 처리

머리 실측 ①–⑥ 과 Xie 카드 둘. friendly 쪽 파일 중 대피 세션이 바꾼 것은 충돌 풀이에 든 셋뿐이다 — 12-06 목록 · README (이름은 friendly 판 그대로 · 내용도 그대로) ·
sakuda2013 figures.json (항목 합집합) · `_sources.json` (합집합). friendly 쪽 digest · 그림 파일은 하나도 안 바꿨다.

## 3. 사용자 결정 대기

- ✅ [litdb] Xie 2024 카드 둘 — 사용자 12-07 '권고대로' (§0 ■6 · §0b ②). 원래 권고: 대피 쪽 카드 (`xie2024_gb_…` · 공개 저장소 원자료 대조 · DEM 부류 표지) 를 W_ad · DEM 쪽 정본으로 쓰고, friendly 쪽 카드 머리에는
  litdb 정리 세션이 '같은 논문 · 정본 = …' 한 줄을 단다 (두 카드를 하나로 다시 쓰지 않는다 — 두 세션의 기록이 엉킨다).
- ✅ [W_ad · DEM] (2) 보고량 카드의 계산 기계 — 사용자 12-07 밤 'ibb 한자리 남았어' → ibb 3090 한 장 (§0 ■7 · 카드 · 비준 · 메모리 프로브 먼저).
- [우주 K1] C3 · G7 띄우기 전 결정 (open_items K1 줄).

## 4. 복귀 진행 체크

- [x] friendly 가 대피 카드 커밋에서 움직였나 → 움직임 (21 · litdb 정리 세션 12-06) → 대피 브랜치에서 먼저 `--no-ff` (`3be2ecec9`)
- [x] 가상 머지 충돌 여섯 → 다 풂 · friendly ⊂ 대피 브랜치 (ff-only 가능)
- [x] 생성 파일 다시 만들기 (INDEX_DEM · kb/index) · lint 0 · validate ✅ · convention 0 · build_index rc 0 · 웹앱 시험 · 가짜 실행기 시험
- [x] 원격 마지막 기록 = open_items 줄 · 바뀐 원장 = §0 ■4
- [x] lab `~/wt_litdb_gaps` 되돌리기 한 줄 = §0 ■5
- [x] CLAUDE.md 바뀐 줄 = §0 ■3
- [x] 로컬 웹앱 안내 = §0 ■8
- [ ] (사용자) §0 을 본 세션에 · §0b 를 litdb 정리 세션에 붙인다
- [ ] (본 세션) 경우 B ff-only · push · ■2 점검 · lab 한 줄 · 로컬 웹앱 안내

## 5. 덧붙임 (12-07 밤) — DEM 요청문 03 입계 분리 곡선

- 사용자 *'ㅇㅇ ibb에 넣어 한장'* → 대피 세션이 카드 · 도구 · 입력 · 실행기 · 감시를 쓰고 (`8d814a388`) 사용자가 비준했다 (AskUserQuestion '비준 — 이대로 내기').
- 새 원장 항목 1: `D-2026-12-07-dem-req03-gb-rigid-separation` (active · 결과 전 · 계산 0 건) — §0 ■4 의 '새 결정 5' 에 더해 **6** 이다 · 결정 수 기대값 234 → **235**.
- 새 도구: `tools/wad/gb_rigid_separation.py` (selftest 23) · `tools/wad/run_gb_sep_ibb.sbatch` + `tools/wad/test_run_gb_sep_ibb.sh` (23) · `tools/electronic/watch_qe_chain_ibb.sh` 넓힘 (두 자리 단계 · 미수렴 칸 · STOPPED · VERDICT=none · selftest 41).
- ibb 잡 **398789** 제출 (12-07 밤 · 사용자 화면: 판 1ce156c54 · ① 입력 sha256 ✓ · ② pseudo sha256 ✓ · ③ 같은 이름 잡 없음 ✓) · 폴더 `~/work/ibb_jobs/gbsep010_398789` · 값은 사용자가 판독을 부를 때만.

