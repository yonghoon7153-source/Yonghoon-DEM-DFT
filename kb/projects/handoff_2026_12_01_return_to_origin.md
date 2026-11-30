---
title: "복귀 카드 — 대피 브랜치 claude/evac-2026-11-25 를 friendly 로 (2026-12-01 새벽 · 우주배터리 인계 · litdb API 묶음 · W_ad 별건)"
date: 2026-11-30
updated: 2026-11-30
tags: [merge, handoff, return, evacuation, space-battery, litdb, openai-api, wad, cascade]
status: 준비 끝 — 대피 세션이 friendly 8e97d237b 를 1bfaf7565 로 먼저 들여 push 했다 (11-30 밤) · 사용자가 12-01 새벽 §0 을 본 세션 (friendly) 에, §0b 를 litdb 정리 세션에 붙여 넣는다
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: empirical
evidenceScope: single-source
---


# 복귀 카드 — `claude/evac-2026-11-25` → `claude/friendly-meitner-lldvar` (2026-12-01 새벽)

> 사용자 11-30: *"우주 배터리 관련해서는 오리진 브랜치에서 잘 인계되게 준비해놔줘 · 내일 새벽에 origin 브랜치로 옮길거야"* ·
> *"cascade의 결과랑 흐름들은 우주배터리에 통합이 될거야 · 스토리도 그렇고"* ·
> *"push 다 끝내고 원래 브랜치 잘 돌아갈 수 있도록 프롬프트랑 인계zip등 있으면 잘 작성해줘 · 여기서 했던 부분들 빠진거 없이 인계될 수 있도록"*.
> 선례: `kb/projects/handoff_2026_11_23_return_to_origin.md` (대피 세션이 friendly 를 먼저 `--no-ff` 로 들인 뒤 friendly 쪽은 ff-only) ·
> 대피 인계 `kb/projects/handoff_2026_11_25_evacuation.md` ■5 · ■6 · §6 · §7 · §8.
>
> **실측 (2026-11-30 밤 · 대피 세션 · 이 카드의 마지막 갱신)**
> · merge-base `163aeb428` · friendly 끝 **`8e97d237b`** (litdb 정리 세션 커밋 95 · 11-26 – 11-30 · 전부 `litdb: …`) — 병합 직전에 다시 받아 봐도 그대로였다.
> · 대피 세션이 friendly 를 `--no-ff` 로 먼저 들였다 → 병합 **`1bfaf7565`** (push 끝) ⇒ friendly 쪽은 **ff-only 한 줄** (§0 ■1 경우 B).
> · 충돌 둘: ① `tools/litdb/openai_digest.py` = 대피 판 (friendly `8e97d237b` 판 **그대로** + litdb 프로필 · `29697c3f5`)
>   ② `litdb/figures/_sources.json` = 3-way 합집합 (base 646 · 대피 696 · friendly 685 → **735 키** · 같은 키를 양쪽이 바꾼 곳 0 · 잃은 키 0) · `webapp/data.py` 는 자동으로 합쳐졌다.
> · 보호 경로 (`db/file_comments.json` · `db/file_highlights.json` · `db/note_images/`) = friendly 판 그대로 (차이 0).
> · 대피 기간 커밋 **86** (사용자 `litdb-api/2026-11-26` 가지를 들인 병합 2 개 `7f4716b15` · `94792ea09` 는 따로) + friendly 병합 `1bfaf7565` + 인계 정리 (이 카드 커밋들) —
>   전체 목록 §2 · 원문 목록은 인계 zip 의 `commits.txt` (= friendly `8e97d237b` 에 없는 커밋 전부 · friendly 가 ff 로 받는 것).

## 0. 본 세션 (friendly) 에 붙여 넣을 프롬프트

```text
[본 세션 복귀 — 2026-12-01 · 대피 브랜치 claude/evac-2026-11-25 들이기]

너는 Yonghoon-DEM-DFT 캠페인의 본 세션이다 (브랜치 claude/friendly-meitner-lldvar). 11-25 밤에 사용자가 대피 세션
(브랜치 claude/evac-2026-11-25) 으로 옮겼고, 그동안 friendly 에는 litdb 정리 세션 커밋만 올라갔다 (11-30 밤 끝 8e97d237b).
대피 세션이 11-30 밤에 friendly 8e97d237b 를 먼저 들여 두었다 (병합 1bfaf7565) — 보통은 ff-only 한 줄이다.
할 일: 들이고 → 점검 → push → litdb 정리 세션 · 사용자 로컬 (웹앱 · space 명령) 을 맞추고 → 원장 · 기록으로 상태를 다시 맞춘 뒤 이어서 일한다.
복귀 카드 = kb/projects/handoff_2026_12_01_return_to_origin.md (이 글의 원본 · §1–§4 가 자세한 목록 · 사용자는 인계 zip 도 받았다).
⛔ origin/main 으로 머지하거나 push 하지 않는다 · 대피 브랜치는 지우지 않는다 · friendly 에서 rebase · force 금지.
⛔ 손대지 않는다: db/file_comments.json · db/file_highlights.json · db/note_images/ (사용자 로컬 웹앱) · litdb 정리 세션이 만든 digest · 그림.

■ 0. 아무것도 쓰기 전에
    set -o pipefail
    git rev-parse --abbrev-ref HEAD                                   # claude/friendly-meitner-lldvar
    git status --short                                                # 비어 있어야 한다
    git fetch origin claude/friendly-meitner-lldvar claude/evac-2026-11-25
    git log --oneline origin/claude/friendly-meitner-lldvar..HEAD     # 0 이어야 한다
    git log --oneline -3 origin/claude/evac-2026-11-25                # 맨 위 = '복귀 인계 …' 커밋 (병합 1bfaf7565 위)
    git merge-base --is-ancestor origin/claude/friendly-meitner-lldvar origin/claude/evac-2026-11-25 && echo FF가능

■ 1. 들이기
  경우 B (FF가능 — 11-30 밤 기대값):
    git merge --ff-only origin/claude/evac-2026-11-25 && git push origin claude/friendly-meitner-lldvar
  경우 C (FF가능 아님 — litdb 정리 세션이 8e97d237b 뒤로 또 push 했다): friendly 에서 직접 머지하지 않는다.
    git switch -c tmp-evac origin/claude/evac-2026-11-25
    git merge --no-ff origin/claude/friendly-meitner-lldvar
    충돌 규칙:
    · tools/litdb/openai_digest.py — 대피 판 = friendly 8e97d237b 판 + litdb 프로필. friendly 가 8e97d237b 뒤로 이 파일을 안 고쳤으면 대피 판
      (git checkout --ours). 고쳤으면 friendly 최신 판에 litdb 덩어리만 옮긴다: 파일 끝 '# ── litdb 프로필' 절 전체 · finish() 의 check 인자 두 줄 ·
      cmd_run 의 prof/lit 다섯 줄 + fin · build 두 줄 · parser 의 --profile choices · --purpose · main 의 selftest_litdb · 머리말 사용 세 줄.
      그 뒤 python3 tools/litdb/openai_digest.py --selftest (space · dem · litdb 셋 다).
    · litdb/figures/_sources.json — 3-way 합집합 (base · ours · theirs 키를 다 남긴다 · 같은 키를 양쪽이 다르게 바꿨으면 사용자에게 보인다) · json.load 로 읽히는지.
    · litdb/INDEX.md · litdb/comparison_vs_ours.md · litdb/_curation/wishlist.md · kb/open_items.md — 양쪽 행을 다 남긴다.
    · 생성 파일 (kb/index.md) 은 손으로 풀지 말고 python3 tools/kb_wiki.py index 로 다시 만든다.
    · db/file_comments.json · db/file_highlights.json · db/note_images/ 가 충돌하면 friendly 판 (git checkout --theirs) — 대피 쪽은 안 건드렸다.
    ■2 점검 뒤: git push origin tmp-evac:claude/evac-2026-11-25 (fast-forward 여야 한다 — 아니면 멈추고 묻는다) → 경우 B.

■ 2. 점검 (대피 세션 11-30 밤 · 병합 1bfaf7565 실측 = 기대값)
    python3 tools/kb_wiki.py lint                       # 0 errors
    python3 tools/db/validate_canonical.py              # ✅ 배선된 항목은 전부 원자료와 일치
    python3 tools/convention_check.py                   # 0 위반
    python3 tools/litdb/build_index.py --check          # rc 0
    python3 tools/space/build_atlas.py --check          # ✅ atlas 최신
    python3 space/serve.py --selftest                   # 5/5
    node tools/design/ai_tell_check.js --selftest       # 19/19
    bash tools/claude/dev_aliases.sh --selftest         # ✅ (⑩–⑰ space)
    bash tools/litdb/run_space_codex.sh --selftest      # 48/48 (PyMuPDF 있는 python 을 PYFITZ 로 · 없으면 표지 시험 한 칸 빨강 = 설계)
    python3 tools/litdb/openai_digest.py --selftest     # space 54 · dem 72 · litdb 30 (PyMuPDF 없으면 space 51/52 = 설계)
    python3 -m pytest -q webapp/tests                   # 707 passed · 1 failed · 1 skipped
  ⚠ 그 1 실패 = test_recent_digests_are_on_every_litdb_surface — friendly 8e97d237b 단독 worktree 에서도 같은 1 실패다 (대피 쪽 원인 아님).
    litdb 정리 세션의 11-30 DEM 카드 7 편이 comparison_vs_ours.md 에 아직 없다: armstrong1974_elastic_recovery_surface_area_compacted_powders ·
    capece2014_porosity_prediction_particle_interactions_dry_coating_cohesive_powders · jallo2011_interparticle_adhesion_force_surface_energy_roughness_afm ·
    khakhar1997_radial_segregation_granular_mixtures_rotating_cylinders · koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate ·
    ogihara2012_porous_electrode_eis_symmetric_cell_ionic_resistance_tortuosity · sakuda2017_assb_electrode_sheets_slurry_coating_sulfide.
    → 본 세션은 고치지 않는다 (litdb 정리 세션 몫 · §0b ①). 그 세션이 이미 고쳤으면 0 failed 가 맞다. 다른 실패가 있으면 멈추고 본다.

■ 3. 네 기억은 11-25 에 멈춰 있다 — 들인 뒤 먼저 다시 읽는다
- CLAUDE.md 가 대피 중 바뀌었다 (다시 읽는다): ① 맨 위 표 '리뷰' 줄 — 반박은 Codex · agy 두 곳 ② '1저자' 절 우주배터리 줄 (1저자 = 사용자 · 허브 ·
  기획 원문은 고치지 않는다) ③ 작업 원칙 '화면 디자인은 design_judgment 틀로' 줄 ④ 새 절 '반박 두 곳 규칙' ⑤ litdb 절 '논문 에이전트를 Codex API 로' 두 줄 (11-30).
- kb/open_items.md 머리 '지금 상태 — 2026-11-30 (밤)' · 🚀 우주배터리 줄 · '돌고 있는 것' · '사용자 결정 대기'
  (grep -n "지금 상태\|🚀\|돌고 있는 것\|사용자 결정 대기" kb/open_items.md | head -6).
- 이 카드 §1 (우주배터리) · §2 (대피 중 한 것 전부) · §3 (진행 체크).

■ 4. 원장에서 바뀐 것 (대피 중 새 결정 4 · 전부 active · 바뀐 옛 결정 0 · 원장이 정본)
- 우리 DFT 기준선 (B₂O₃ B 자리 DFT · 1저자 = 사용자) — 개정 2 D-2026-11-26-b2o3-site-dft-amend2-kgy (kgy · local-TF β 0.2 · 새 폴더 sp_dft_v2) ·
  개정 3 D-2026-11-26-b2o3-site-dft-amend3-kgy-threshold (시작 문턱 '남의 몫 ≤ 4,000 MiB') · 개정 4 D-2026-11-28-b2o3-site-dft-amend4-gabia
  (단계 2 이완 · 기준상 · k 탐침 = gabia · 11b 뒤) · 개정 5 D-2026-11-29-b2o3-site-dft-amend5-cap500 (상한 250 → 500 GPU-h).
- 결과 (원장 밖 기록): B 자리 단계 1 판독 G1 12/12 · G2 통과 (06c4232d9 · 런로그 db/properties/b2o3_site_dft_runlog_2026_11_23.json) ·
  b2o3 11b 판정 '셋_다_움직임' (23dc9417f · db/properties/b2o3_bo_stage11b_framework_result_2026_11_29.json · 봉인 문장은 그 파일에서만).

■ 5. 원격 (대피 세션 마지막 실측 · 사용자가 붙인 화면)
- gabia — tmux bsite_s2 (B 자리 DFT 단계 2 · 개정 4–5): 기준상 넷 끝 (11-29 00:05) → r1 이완 중 (11-30 17:58 걸음 16 · 수렴 전) → r2 → r3.
  11-29 오전부터 GPU 를 사용자 DEM 쪽 python3 (4.4 GB) 와 나눠 써서 반복당 2–3 배 느렸다 → 사용자 11-30 '내일이면 단독' (공존 수용 · 안전장치 없음).
  어림: 혼자 돌면 r1 끝 ≈ 12-03 – 06 · 셋 다 ≈ 12-09 – 18 · GPU-h ≈ 290–510 / 상한 500.
  ⏭ r1 '수렴' 이 보이면 진단 한 줄로 걸음 수를 받아 → ≈ 110 걸음 넘으면 r3 시작 전에 상한을 묻는다 (런로그 gabia_공존_수용_2026_11_30).
  ⛔ gabia /data/work/wt_bsite (대피 브랜치 커밋으로 떠 있는 worktree · 실행기가 여기 도구를 쓴다) 는 단계 2 가 끝날 때까지 지우거나 옮기지 않는다.
  그동안 gabia GPU 는 이걸로 찬다 (b2o3 12 단계 띠틈 · 개정 6 이완은 그 뒤나 다른 기계).
- kgy — 우리 잡 없음 (B 자리 단계 1 sp_dft_v2 12/12 끝 11-28 · 묶음은 gabia 로 옮김). ~/wt_bsite_1123 은 카드가 끝날 때까지 그대로 (11-23 규칙).
- V100 — 우리 잡 없음 (B 자리 단일점은 개정 2 로 kgy 에서 돌았다).
- ⚠ 들인 뒤부터 원격 붙여넣기 블록의 fetch · checkout 은 friendly 로 (evac 로 보내지 않는다). 메인 저장소: gabia /data/work/repo · kgy ~/lldvar.
  원격 push 는 자격 증명을 묻는다 — 인증 줄 뒤에 다른 줄을 두지 않는다.

■ 6. 우주배터리 (트랙 · 1저자 = 사용자) — 대피 기간에 다 생긴 것 · 들인 뒤 §1 표를 하나씩 확인한다.
- 사용자 로컬 space 명령: dftpull 로 friendly 를 받은 뒤 '대피 다리' 를 지운다 (사용자에게 이 한 줄):
    sed -i '/^# >>> space:/,/^# <<< space <<</d' ~/.bashrc
  확인 = space 가 '· space: claude/friendly-meitner-lldvar @ …' 를 찍는다 (대피 브랜치 이름이 나오면 다리가 아직 이긴 것). 자세히 대피 인계 카드 §7.
- 대피 중 못 한 것 (복귀 뒤 본 세션 몫): 옛 digest 넷에 우주 표지 — 읽기 목록 값 그대로
  (머리 '> slug …' 줄에 [우주] · 그 아래 한 줄 주석 · 꼴은 litdb/papers/aktekin2024_operando_xps_lpscl_decomposition.md 7–8 줄):
    lu2024_lowtemp_assb_li2zro3_interface                              <!-- space: scenario=C · hyp=H1,H3 · claim=V12 -->
    damore2022_lpscl_symmetry_breaking_surface_energy_wulff_pbe0       <!-- space: scenario=B · hyp=H4 · claim=V14 -->
    dem_mechanical_stresses_ssb_electrode_cycling (Alabdali 2024)      <!-- space: scenario=B · hyp=H4 · claim=V16 -->
    so2022_dem_compaction_coated_particles_assb                        <!-- space: scenario= · hyp=H4 · claim=V16 -->
  먼저 git log -3 -- litdb/papers/<slug>.md 로 litdb 정리 세션이 요즘 손댔는지 본다 (손대는 중이면 그 세션 일이 끝난 뒤) ·
  단 뒤 python3 -m pytest -q webapp/tests/test_space_literature.py 와 python3 tools/space/build_atlas.py --check.
- cascade: 사용자 11-30 — 결과 · 흐름 · 스토리를 우주배터리로 통합한다 (허브 §4 · §7). 통합 문서 · 사이트 장면은 아직 없다 ·
  'DFT 확인 후보 카드' 결정도 우주배터리 쪽에서.

■ 7. W_ad (트랙 W_ad · 1저자 = 사용자)
- a5 (외주 VASP) — 11-25 업체 발송 (시간 모름) · 사용자 11-30 '아직 안 끝났어' → 반송이 오면 받아 들이고, 회신 10 (DEM 편지 10) 은 a5 가 끝난 뒤 (🔔 그대로).
- 별건 '탄소 두 장 떼기' (Li 전착으로 위 Ag–C 층과 아래 VGCF 층이 벌어지는 조건 · 이 요청 한정 · 회신 10 과 별개) —
  노트 kb/projects/wad_cc_separation_request_2026_11_30.md: 요청자 2차 회신 + 랩실 논문 (Kang 2026 AEM · litdb 카드 있음) 대조 → DEM 편지 3 보냄 →
  DEM 3차 답 → 짧은 답 보냄 → DEM 4차 '두 줄 다 반영' (LAMMPS JKR 매개변수 정의 · 첫 몰드는 150 MPa 라미네이션 이력 150 → 20 → 0 → 당김) · 열린 질문 없음.
  ⏭ DEM 쪽 결과 (설계 메모 · 두 구 시험) 를 기다린다 · 요청자 카톡 초안 2 는 보류 — 다음 소식과 같이 보낸다 (사용자 11-30).

■ 8. litdb
- 대피 중 들어온 것: 11-26 API 10 편 (사용자 WSL claude -p · $56.73) · 11-29 우주 묶음 (읽기 목록 39 중 digest 37 · ESA ECSS 는 문서 · Starlink 덱은
  공개 확인 전 보류) · 11-30 W_ad 후보 일곱 (OpenAI API litdb 프로필 · 7/7 · 비용 장부 litdb/_curation/batch_2026_11_30_api/) ·
  추출기 고침 34e7e59f9 (일부만 보이는 폴더에서 출처 색인 덮어쓰기 거부).
- '논문 에이전트를 Codex API 로' 다시 할 때 = CLAUDE.md litdb 절 두 줄 (PROFILE=litdb ENGINE=openai · 클라우드는 추적되는 백그라운드).
  대피 세션의 클라우드 환경은 프록시가 api.openai.com 자격 증명을 넣었다 (키 없이 200) — 다른 환경이면 먼저
    curl -s -o /dev/null -w '%{http_code}\n' https://api.openai.com/v1/models      # 401 이면 키 없음 → 사용자 WSL 에서 OPENAI_API_KEY 로
- 일곱 편의 [판독] (그림에서 읽은 값) 은 대조하지 않았다 — 인용 전에 그림을 본다.
- litdb 정리 세션 맞추기: 들이고 push 한 뒤 사용자에게 말한다 — litdb 정리 세션에 복귀 카드 §0b 를 붙여 달라고
  (그 세션이 다음 커밋 전에 friendly 를 받아야 push 가 거절되지 않는다).

■ 9. 사용자 로컬 웹앱 (127.0.0.1:5001 은 사용자 로컬 체크아웃을 읽는다) · 우주 사이트 (127.0.0.1:5300)
들이고 push 한 뒤 사용자에게 직접 말한다:
- 로컬이 대피 브랜치에 있으면 git switch claude/friendly-meitner-lldvar && git pull --ff-only · friendly 에 있었으면 git pull --ff-only (dftpull).
- 서버를 다시 띄운다 (용어집 등은 시작 때 읽는다) · 메모 저장 (notes 커밋) 은 friendly 에 쓰므로 pull 먼저.
- 대피 중 웹앱에서 바뀐 것: /literature 🚀 우주 묶음 (data.py · literature.html · 시험 test_space_literature.py) · app.py.
- 우주 사이트는 DFT 웹앱과 따로다 — space 명령 (■6) · 공유 페이지 https://claude.ai/artifact/Fw1PvpghUbKY19uhiJfmYR (13 판 · 'A 와 B' 는 #ab).

■ 10. 이어서 할 것 (open_items '사용자 결정 대기' 와 같다)
- b2o3 — 사용자 11-30 '그냥 납둬': B 자리 단계 2 감시만 (■5) · 개정 6 이완 · 12 단계 띠틈 · 개정 6 도구 (b2o3_bo_dft_relax2.py · tools/doping 에 만들 것 · 아직 없음) 는 보류.
- 보류 (사용자 11-30 '일단 가지고 있어봐 · 나중에'): 우리 DFT 기준선 ③ (🔔 · 시작 조건은 채워짐) · kgy 접속 방식. ('복귀 시점' 은 이번 복귀로 끝.)
- 우주배터리: 사이트 점수 · 짝 비교 (사용자) · 옛 digest 넷 표지 (■6) · cascade 통합 방법 · 추출기 결함 셋
  (같은 그림 번호가 두 번이면 앞 크롭을 기록 없이 지움 · 'Figure 2-1' 꼴 장-항 번호 · lu2024 Fig. 2 위 패널 잘림).
- W_ad: a5 반송 → 회신 10 · 별건 DEM 결과 · 카톡 초안 2.
- [혁주]: 자료 요청은 안 보낸다 (사용자 11-26) · 혁주 쪽에서 자료가 오면.
- 주간 정리 11-23 – 11-29 는 안 썼다 (사용자가 시키면 · 이 카드 §2 가 바탕).
```

## 0b. litdb 정리 세션에 붙여 넣을 프롬프트

```text
[litdb 정리 세션 — 대피 브랜치 들이기 뒤 맞추기 (2026-12-01)]

friendly (claude/friendly-meitner-lldvar) 에 대피 세션 (claude/evac-2026-11-25) 커밋이 fast-forward 로 들어왔다
(본 세션이 복귀 카드 kb/projects/handoff_2026_12_01_return_to_origin.md 대로 들였다). 너의 95 커밋 (끝 8e97d237b) 은 그 안에 그대로 있다
(대피 세션이 11-30 밤 먼저 머지했다 · 병합 1bfaf7565 · 충돌 둘 = tools/litdb/openai_digest.py · litdb/figures/_sources.json 키 합집합).
다음 커밋 전에:
    git status --short     # 하던 카드 작업이 있으면 커밋하지 말고 git stash push -u -m "pre-pull-2026-12-01" → 받기 → git stash pop
    git fetch origin claude/friendly-meitner-lldvar && git merge --ff-only origin/claude/friendly-meitner-lldvar
      # 로컬에만 있는 커밋이 있어 ff-only 가 거절되면: git merge --no-ff origin/claude/friendly-meitner-lldvar (충돌은 행 합집합 · _sources.json 키 합집합)
    git merge-base --is-ancestor 1bfaf7565 HEAD && echo 대피커밋_들어옴    # 안 나오면 본 세션이 아직 안 들였다 — 사용자에게 알리고 본 세션 push 뒤 다시 받는다
    python3 tools/litdb/build_index.py --check > /tmp/litdb_check.txt; echo rc=$?          # rc=0
    python3 -m pytest -q webapp/tests/test_webapp.py -k recent_digests                    # 지금 1 실패 = 아래 ①
들어온 것 중 너와 겹치는 것:
① 네 11-30 DEM 카드 7 편이 comparison_vs_ours.md 에 없어서 test_recent_digests_are_on_every_litdb_surface 가 빨갛다 (네 8e97d237b 단독에서도 같다) —
  armstrong1974 · capece2014 · jallo2011 · khakhar1997 · koerver2017 · ogihara2012 · sakuda2017 (slug 전체는 시험 출력 · -vv 로 봐도 목록 끝이 잘린다). 네 몫이다 — 비교 항목을 달아 0 실패로.
② digest — 11-26 API 10 편 (shang2026 · shi2026 · mistry · yu2025 · zhang FPDS · lai · peng · liu2025 BDTS · shao · gadea) ·
  11-29 우주배터리 묶음 (머리 [우주] + <!-- space: … --> · 읽기 목록 litdb/_curation/space_reading_list.json) ·
  11-30 W_ad 후보 일곱 (liu2026_carbon_interlayer… · roman2026_operando_void… · banerjee2026_vacancy_diffusion… · becker2025_li_microstructure_steel… ·
  becker2025_li_purity_stripping… · tong2025_nondeposition… · orlandi2025_li_li2o…). INDEX.md · comparison_vs_ours.md · figures/_sources.json ·
  wishlist.md · pdf_map.tsv · topics.json 에 행 · 항목만 덧붙였다 — 이 행 · 항목은 고치거나 지우지 않는다.
③ 우주 표지: 우주 digest 의 [우주] 태그와 space 주석은 읽기 목록 값과 같아야 한다 (webapp/tests/test_space_literature.py) —
  옛 digest 넷 (lu2024 · damore2022 · alabdali2024 · so2022) 에는 본 세션이 표지를 단다 · 그 넷을 손볼 일이 있으면 겹치지 않게 사용자에게 먼저 말한다.
④ 도구 — tools/litdb/extract_figures.py (34e7e59f9: 일부만 보이는 작업 폴더에서 출처 색인 덮어쓰기 거부) · tools/litdb/openai_digest.py (litdb 프로필 ·
  네 판 위에 덧붙임) · tools/litdb/run_space_codex.sh (새 파일) · .claude/agents/litdb-curator.md ('우주 임무 관점' 절).
그 다음 하던 일을 잇는다.
⛔ 대피 브랜치 (claude/evac-2026-11-25) 에 쓰지 않는다 · rebase · force 하지 않는다 · 받기 전에 push 하지 않는다.
```

## 1. 우주배터리 — friendly 로 가는 것 (전부 대피 브랜치에서 생겼다)

| 무엇 | 경로 | 들인 뒤 확인 |
|---|---|---|
| 트랙 등록 | `CLAUDE.md` '1저자' 절 우주배터리 줄 (11-29) | 줄이 있는지 |
| 허브 · 기획 원문 | `kb/projects/space_battery_track_2026_11_29.md` · `kb/projects/space_battery/v3_1_final/` (해시 그대로 · 고치지 않는다) | 허브 §2 출처 해시 |
| 읽기 목록 · 우주 digest | `litdb/_curation/space_reading_list.json` (39 건 · digest 37 · 우리 원문 대조 27) · `litdb/papers/<우주 slug>.md` · `litdb/figures/<우주 slug>/` | `build_atlas.py --check` · `build_index.py --check` |
| 옛 digest 넷 표지 | lu2024 · damore2022 · alabdali2024 · so2022 — **아직 안 달았다** (§0 ■6) | `test_space_literature.py` |
| 사이트 (독립 웹앱) | `space/` (index.html · data/atlas.json · content/ · serve.py · README.md) · `tools/space/build_atlas.py` · 공유 페이지 https://claude.ai/artifact/Fw1PvpghUbKY19uhiJfmYR (13 판 · `#ab`) | `serve.py --selftest` · `space` 명령 |
| 디자인 판단 틀 | `kb/methodology/design_judgment_2026_11_29.md` · `tools/design/ai_tell_check.js` | `--selftest` |
| 본 웹앱 우주 묶음 | `/literature` 🚀 (시험 `webapp/tests/test_space_literature.py`) | pytest |
| API 실행기 | `tools/litdb/run_space_codex.sh` (ENGINE=codex · openai · PROFILE=space · litdb) · `tools/litdb/openai_digest.py` (space · dem · litdb 프로필) | 두 selftest |
| space 명령 | `tools/claude/dev_aliases.sh` (`space` · `spacestop`) · 사용자 `.bashrc` 의 대피 다리는 지운다 | `--selftest` ⑩–⑰ |
| cascade 통합 | 허브 §4 · §7 (사용자 11-30) · 묶음 2 마감 `db/properties/cascade_axes_bundle2_closed_2026_11_11.json` | — |

남은 일 (허브 §6 · §7 · open_items 🚀 줄): 사이트 점수 · 짝 비교 (사용자) · 추출기 결함 셋 · cascade 통합 방법 · Starlink 덱 공개 확인.

## 2. 이 대피 세션에서 한 것 (11-25 밤 – 11-30 밤 · 커밋 86 + 병합 `1bfaf7565` + 인계 정리)

- **대피 시작 (11-25)**: `d5fafe92e` 시작 점검 (friendly 끝 `163aeb428` 와 기대값 같음) · `3ea645aa9` W_ad a5 업체 발송 기록 (사용자 '이미 보냄 · 시각 모름').
- **반박 두 곳 규칙 (11-26 · 사용자)**: `5cbe1606d` CLAUDE.md 절 + `kb_wiki.py reviews` 가 Codex · agy 회신을 짝짓고 agy 에 ⚑보조 · `81d803b2a` 예비 매처도 Codex 우선 · 임시 repo 끝–끝 selftest.
- **사용자 결정 기록 (11-26)**: `983149d9c` 24g/48h 분석은 B 자리 DFT 뒤 · repo VESTA 구조 다시 확인 (`argyrodite_canonical_cif_4d_halide_2026_11_17.json`) · `82b098435` [혁주] 자료 요청 목록은 우리 쪽에만 (안 보냄).
- **W_ad 공유 보고서 (11-26)**: `0262e21ae` `docs/collab/wad_dem_interface_adhesion_report_2026_11_24.html` — 3 절 내부 점검 세부 뺌 · 2-4 문헌값 주의 한 줄 (웹앱 공유 보고서 표에 이미 걸린 파일).
- **b2o3 B 자리 DFT (우리 DFT 기준선 · 11-26 – 11-30)**: `0830c347d` 개정 1 믹싱을 도구에 · 개정 2 (kgy) · `a5671ddb2` 블록 6 문턱에서 섬 → 6b · `238c59d3e` 개정 3 ·
  `5ac0fad1c` sp_dft_v2 12/12 (kgy) · `06c4232d9` 단계 1 판독 (G1 12/12 · G2 통과 · 자리마다 단계 2 고름) · `8ad61a335` 단계 2 도구 (relax_inputs · ref_inputs · mp_fetch) · 개정 4 ·
  `ef4575d19` gabia 블록 1 (Li₃PS₄ 다형 받음 · tmux bsite_s2) · `7e2f601c1` 개정 5 (상한 500) · `b8bf1dbbb` · `48e9b49b0` · `bba101fc4` r1 감시 · 진단 · 공존 수용.
- **b2o3 11b 골격 열적안정 MD (11-29)**: `03bcc59d2` 끝 (8/8) · 판독 스크립트 `tools/doping/read_b2o3_11b.sh` · `23dc9417f` 판정 '셋_다_움직임' ·
  `e4ffb0a11` 회수 (`db/raw/b2o3_bo_stage11b_md_2026_11_23` · 78 파일) · `bcc36e30d` census 32/32 = 판독 로그 · 원소별 사건 · S/Cl β.
- **litdb API 10 편 (11-26 – 27 · 사용자 WSL `claude -p` · 가지 `litdb-api/2026-11-26` → 병합 `7f4716b15` · `94792ea09`)**: `6d2b5f24a` 시험 1 편 · `c2a35139b` 9 편 · `62b384aa5` 결속 (INDEX · J-97–J-105 · `_sources` · wishlist) · `6079d3852` shang2026 다시 쓰기 · `5cc44c0f9` 결속 (J-106).
- **우주배터리 (11-29)**: `16ad064df` 트랙 등록 · 기획 v3.1 반입 · 읽기 목록 · `/literature` 묶음 · 사이트 첫 판 · `592114119` · `71e8f5ebb` 사이트 글꼴 ·
  묶음 1 (hong2025 · wu2026 · arcas2025 · turyshev2026b · 작업 중 커밋 `0a9092bef` – `3f87cb527`) → `658625c0d` 병합 + 원문 대조 판정 ·
  묶음 2 (`7e2aa7b23` dalton2021 · `5d9f345c8` yost2026 · `2078b368f` bowens2017) · Starlink 덱 보류 (`83f2229f5` · `ce11d671c`) ·
  `b6a828bcf` 바탕화면 8 편 · Codex 실행기 (`e5c2a56c7` · `4951c9311` · `3347f3790`) · `27ea55d58` 배정 이견 반영 · Starlink 이력 삭제 기록 · `6a262872a` `.gitignore` `_api_runs/` ·
  `7495e4526` chen2026 (V29) · `55dcd205f` Starcloud (V30) · `c479e2ddc` OpenAI 직접 실행기 · `9069fd4f7` · `f01cd56f8` 시범 + Codex 6 편 · `6d965326a` 10 편 ·
  `53809d41c` 시나리오 '자세히 보기' · 디자인 판단 틀 · 점검 도구 · `80a7a17ee` `#ab` 페이지 · `10b977c8e` space 명령 · open_items (`c38e51abf` · `5b60c3d77` · `d3fed6438` · `5e951bc4f` · `d0a5e53bf`).
- **추출기 (11-29)**: `34e7e59f9` 일부만 보이는 작업 폴더에서 출처 색인 덮어쓰기 거부 (selftest 156 · 변이 2 빨강).
- **W_ad 별건 '탄소 두 장 떼기' (11-30)**: `edea7fec2` 요청 기록 + DEM 프롬프트 · `a59fb6bc5` DEM 첫 답 (sjkr 힘 맞춤 → 접촉당 떼는 일 JKR 의 2.25 배) · `3bcc88da1` DEM 2차 ·
  `0b196e28c` 편지 3 §1 · `51fee7392` 카톡 초안 2 보류 · `0d555533f` 편지 3 보냄 · `7f4f7e70d` DEM 3차 답 · `9fd5210d0` 짧은 답 보냄 → DEM 4차.
- **litdb 프로필 + W_ad 후보 일곱 (11-30)**: `29697c3f5` 도우미 litdb 프로필 + 실행기 `PROFILE=litdb` · `19b3898a8` · `7f4f7e70d` · `468e5f3fe` · `1dda2c59f` · `59b17d12a` · `7d07700b6` (편마다 병합 · 메인 표본 대조).
- **복귀 (11-30)**: `b6ea943f6` 복귀 카드 첫 판 · cascade → 우주배터리 (허브 §4 · §7) · `1bfaf7565` friendly 병합 · 인계 정리 커밋 (이 카드 · open_items · CLAUDE.md litdb 줄 · 비용 장부 · 허브 §6).

## 3. 복귀 진행 체크

- [x] friendly 끝 `8e97d237b` 를 대피 브랜치로 먼저 머지 (`1bfaf7565` · 충돌 둘 처리)
- [x] 머지 뒤 점검 (§0 ■2 기대값 · 웹앱 1 실패는 friendly 단독에도 있음)
- [x] push (evac `1bfaf7565` · 그 위 인계 정리 커밋)
- [x] 이 카드 · open_items 머리 · CLAUDE.md litdb 줄 · 비용 장부 (`litdb/_curation/batch_2026_11_30_api/`) · 허브 §6 · kb index
- [x] 인계 zip (사용자에게 보냄 · §4)
- [x] 본 세션 들이기 (§0) — 12-01 01:0x KST · 경우 B (FF가능) · friendly `8e97d237..c20d96b4` push · ■2 점검 전부 기대값 (lint 0 · validate ✅ · 규약 0 · build_index rc 0 (digest 761 · DFT 327/327) · atlas ✅ · space serve 5/5 · ai_tell 19/19 · dev_aliases ✅ · run_space_codex 48/48 · openai_digest 54/72/30 · 웹앱 707 통과 · 1 실패 (recent_digests = DEM 카드 7 편 · litdb 정리 세션 몫) · 1 건너뜀)
- [ ] litdb 정리 세션 받기 (§0b)
- [x] DEM 카드 7 편 비교 항목 — 사용자가 '이 세션에서' 를 골라 본 세션이 달았다 (12-01 · `litdb/comparison_vs_ours_DEM.md` 7 곳 + koerver2018 옆 가리킴 1 줄 · digest 는 안 건드림) · `test_recent_digests_are_on_every_litdb_surface` 통과 · build_index --check rc 0 → litdb 정리 세션은 이 항목을 다시 달지 않는다 (받기만)
- [x] 사용자 로컬 웹앱 pull · space 다리 지우기 (§0 ■6 · ■9) — 12-01 사용자 화면: dftpull · sed · dev_aliases 다시 읽기 → `✅ http://127.0.0.1:5300` · `~/.bashrc` 에 `>>> space:` · `SPACE_BRANCH` 없음 · `space` 는 저장소 판 함수 (브랜치 줄 `· space: claude/friendly-meitner-lldvar @ …` 은 화면에서 잘려 확인 한 줄을 더 부탁함)
- [x] 옛 digest 넷 우주 표지 (§0 ■6) — 12-01 · lu2024 · damore2022 · dem_mechanical_stresses (Alabdali 2024) · so2022 — 머리 slug 줄 끝 `**[우주]**` + 아래 `space:` 한 줄 주석 (읽기 목록 값 그대로) · 네 파일 모두 litdb 정리 세션이 요즘 손대지 않음 (git log) · test_space_literature 14/14 · atlas ✅ · 우주 표지 37/37

## 4. 인계 zip — `return_handover_2026_12_01.zip` (repo 밖 · 사용자에게 보냄)

| 파일 | 내용 |
|---|---|
| `README.txt` | 순서 (본 세션 → litdb 정리 세션 → 로컬) · 무엇이 repo 에 있고 무엇이 zip 에만 있나 |
| `RETURN_PROMPT_friendly.txt` | §0 원문 그대로 |
| `LITDB_SESSION_PROMPT.txt` | §0b 원문 그대로 |
| `commits.txt` | 대피 커밋 전체 (`163aeb428..` 대피 끝 · 해시 · 날짜 · 제목) |
| `checks.txt` | 인계 정리 커밋 뒤 점검 출력 |
| `api_runs/` | `_api_runs/` 사본 — `openai_costs.tsv` · 편마다 state · prompt · response · log · extract.log (**git 밖이라 컨테이너가 회수되면 이것만 남는다**) |
| `litdb_batch/` | `api_litdb_list.json` · `ledger.tsv` · 실행 로그 둘 |
| `pdf_manifest.tsv` | c1–c7 PDF 이름 · 크기 · sha256 (PDF 자체는 넣지 않았다 — 사용자가 가진 원본) |

## 5. 웹앱 시험

- 대피 세션 · 병합 뒤 (11-30 밤) · 인계 정리 뒤 다시 (613.6 초): **707 passed · 1 failed · 1 skipped** — 실패 하나는 §0 ■2 (friendly `8e97d237b` 단독 worktree 에서 같은 시험만 돌려 1 failed 확인).
- 11-23 복귀 때는 671 passed · 1 skipped 였다 (그 뒤 시험이 늘었다 — 우주 묶음 `test_space_literature.py` 등).
