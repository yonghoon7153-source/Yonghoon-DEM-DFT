---
title: "복귀 카드 — 대피 브랜치 claude/evac-2026-11-25 를 friendly 로 (2026-12-01 새벽 · 우주배터리 인계 · litdb API 묶음 · W_ad 별건)"
date: 2026-11-30
updated: 2026-11-30
tags: [merge, handoff, return, evacuation, space-battery, litdb, openai-api, wad, cascade]
status: 준비 — 사용자가 12-01 새벽 friendly 로 옮길 때 §0 을 본 세션 (friendly) 에 붙여 넣는다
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
> *"cascade의 결과랑 흐름들은 우주배터리에 통합이 될거야 · 스토리도 그렇고"*.
> 선례: `kb/projects/handoff_2026_11_23_return_to_origin.md` (대피 세션이 friendly 를 먼저 `--no-ff` 로 들인 뒤 friendly 쪽은 ff-only) ·
> 대피 인계 `kb/projects/handoff_2026_11_25_evacuation.md` ■5 · ■6 · §6 · §7.
>
> **실측 (2026-11-30 · 대피 세션 · 이 카드를 쓴 때)**
> · merge-base = `163aeb428` · friendly 끝 **`8e97d237b`** (litdb 정리 세션 커밋 95 개 · 11-26 – 11-30 · 전부 `litdb: …`).
> · 미리 병합 시험 (`git merge-tree`): 충돌 둘 — ① `tools/litdb/openai_digest.py` (양쪽이 새로 만듦) ② `litdb/figures/_sources.json` (내용) ·
>   `webapp/data.py` 는 자동으로 합쳐진다.
> · ① 은 11-30 에 미리 풀어 두었다: 대피 판 (`29697c3f5`) = friendly `8e97d237b` 판 **그대로** + litdb 프로필 덩어리 → 대피 판이 상위 집합이다.
> · 대피 세션이 friendly 를 **아직 들이지 않았다** — litdb API 묶음 (§2) 이 `litdb/figures/_sources.json` 을 쓰는 중이라 섞지 않았다.
>   묶음이 끝난 뒤 대피 세션이 먼저 `--no-ff` 로 들이면 friendly 쪽은 ff-only 한 줄이 된다 (§0 ■1 경우 B). 못 했으면 경우 C.

## 0. 본 세션 (friendly) 에 붙여 넣을 프롬프트

```text
[본 세션 복귀 — 2026-12-01 · 대피 브랜치 claude/evac-2026-11-25 들이기]

너는 Yonghoon-DEM-DFT 캠페인의 본 세션이다 (브랜치 claude/friendly-meitner-lldvar). 11-25 에 사용자가 대피 세션
(브랜치 claude/evac-2026-11-25) 으로 옮겼고, 그동안 friendly 에는 litdb 정리 세션 커밋만 올라갔다 (11-30 기준 끝 8e97d237b).
할 일: 대피 커밋을 들이고 → 점검 → push → 사용자 로컬 (웹앱 · space 명령) 을 맞춰 주고 → 원장 · 기록으로 상태를 다시 맞춘 뒤 이어서 일한다.
복귀 카드 = kb/projects/handoff_2026_12_01_return_to_origin.md (이 글의 원본 · §1–§3 이 자세한 목록).
⛔ origin/main 으로 머지하거나 push 하지 않는다 · 대피 브랜치는 지우지 않는다 · friendly 에서 rebase · force 금지.
⛔ 손대지 않는다: db/file_comments.json · db/file_highlights.json · db/note_images/ (사용자 로컬 웹앱) · litdb 정리 세션이 만든 digest · 그림.

■ 0. 아무것도 쓰기 전에
    set -o pipefail
    git rev-parse --abbrev-ref HEAD                                   # claude/friendly-meitner-lldvar
    git status --short                                                # 비어 있어야 한다
    git fetch origin claude/friendly-meitner-lldvar claude/evac-2026-11-25
    git log --oneline origin/claude/friendly-meitner-lldvar..HEAD     # 0 이어야 한다
    git log --oneline -1 origin/claude/evac-2026-11-25                # 대피 세션의 마지막 커밋 (복귀 카드 갱신이면 맞다)
    git merge-base --is-ancestor origin/claude/friendly-meitner-lldvar origin/claude/evac-2026-11-25 && echo FF가능

■ 1. 들이기
  경우 B (FF가능) — 대피 세션이 friendly 를 먼저 들여 두었다:
    git merge --ff-only origin/claude/evac-2026-11-25 && git push origin claude/friendly-meitner-lldvar
  경우 C (FF가능 아님 — friendly 가 그 뒤 또 움직였거나 대피 세션이 못 들였다): friendly 에서 직접 머지하지 않는다.
    대피 브랜치를 따로 받아 그 위에서 friendly 를 --no-ff 로 들이고 (충돌은 아래 규칙) → 점검 ■2 → 대피 브랜치에 push → 경우 B.
    git switch -c tmp-evac origin/claude/evac-2026-11-25
    git merge --no-ff origin/claude/friendly-meitner-lldvar
    충돌 규칙:
    · tools/litdb/openai_digest.py — 대피 판 = friendly 8e97d237b 판 + litdb 프로필. friendly 가 8e97d237b 뒤로 이 파일을 안 고쳤으면
      대피 판 (git checkout --ours). 고쳤으면 friendly 최신 판에 litdb 덩어리만 옮긴다: 파일 끝 '# ── litdb 프로필' 절 전체 ·
      finish() 의 check 인자 두 줄 · cmd_run 의 prof/lit 다섯 줄 + fin · build 두 줄 · parser 의 --profile choices · --purpose · main 의
      selftest_litdb · 머리말 사용 세 줄. 그 뒤 python3 tools/litdb/openai_digest.py --selftest (space · dem · litdb 셋 다).
    · litdb/figures/_sources.json — 양쪽 키를 다 남긴다 (같은 slug 가 양쪽에 있으면 사용자에게 보인다) · json.load 로 읽히는지.
    · litdb/INDEX.md · litdb/comparison_vs_ours.md · kb/open_items.md — 양쪽 행을 다 남긴다.
    · 생성 파일 (kb/index.md) 은 손으로 풀지 말고 python3 tools/kb_wiki.py index 로 다시 만든다.
    git push origin tmp-evac:claude/evac-2026-11-25   (fast-forward 여야 한다 — 아니면 멈추고 묻는다)

■ 2. 점검 (대피 세션 11-30 실측 기대값)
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
    python3 -m pytest -q webapp/tests                   # 11-23 기준 671 passed · 1 skipped — 그 뒤 늘었으면 실패 0 만 본다

■ 3. 우주배터리 (트랙 · 1저자 = 사용자) — 대피 기간에 다 생긴 것 · 들인 뒤 §1 표를 하나씩 확인한다.
  사용자 로컬 space 명령: dftpull 로 friendly 를 받은 뒤 '대피 다리' 를 지운다 (사용자에게 이 한 줄):
    sed -i '/^# >>> space:/,/^# <<< space <<</d' ~/.bashrc
  확인 = space 가 '· space: claude/friendly-meitner-lldvar @ …' 를 찍는다. 자세히 대피 인계 카드 §7.
  cascade: 사용자 11-30 — 결과 · 흐름 · 스토리를 우주배터리로 통합한다 (허브 §4 · §7). 통합 문서 · 사이트 장면은 아직 없다.

■ 4. 진행 중 (§2) — litdb API 묶음 · W_ad 별건 편지 · b2o3 · 보류 셋. 원격 마지막 실측은 open_items ⏭ 줄.

■ 5. 사용자 로컬 웹앱 (127.0.0.1:5001) — 로컬 체크아웃을 읽는다: friendly 에 있으면 git pull --ff-only ·
  대피 중 대피 브랜치로 옮겼으면 git switch claude/friendly-meitner-lldvar && git pull --ff-only.
```

## 1. 우주배터리 — friendly 로 가는 것 (전부 대피 브랜치에서 생겼다)

| 무엇 | 경로 | 들인 뒤 확인 |
|---|---|---|
| 트랙 등록 | `CLAUDE.md` '1저자' 절 우주배터리 줄 (11-29) | 줄이 있는지 |
| 허브 · 기획 원문 | `kb/projects/space_battery_track_2026_11_29.md` · `kb/projects/space_battery/v3_1_final/` (해시 그대로 · 고치지 않는다) | 허브 §2 출처 해시 |
| 읽기 목록 · 우주 digest | `litdb/_curation/space_reading_list.json` (39 건 · litdb 37 · 우리 원문 대조 27) · `litdb/papers/<우주 slug>.md` · `litdb/figures/<우주 slug>/` | `build_atlas.py --check` · `build_index.py --check` |
| 사이트 (독립 웹앱) | `space/` (index.html · data/atlas.json · serve.py · README.md) · `tools/space/build_atlas.py` · 공유 페이지 https://claude.ai/artifact/Fw1PvpghUbKY19uhiJfmYR (13 판 · `#ab`) | `serve.py --selftest` · `space` 명령 |
| 디자인 판단 틀 | `kb/methodology/design_judgment_2026_11_29.md` · `tools/design/ai_tell_check.js` | `--selftest` |
| 본 웹앱 우주 묶음 | `/literature` 🚀 (시험 `webapp/tests/test_space_literature.py`) | pytest |
| API 실행기 | `tools/litdb/run_space_codex.sh` (ENGINE=codex · openai · PROFILE=space · litdb) · `tools/litdb/openai_digest.py` (space · dem · litdb 프로필) | 두 selftest |
| space 명령 | `tools/claude/dev_aliases.sh` (`space` · `spacestop`) | `--selftest` ⑩–⑰ |
| cascade 통합 | 허브 §4 · §7 (사용자 11-30) · 묶음 2 마감 `db/properties/cascade_axes_bundle2_closed_2026_11_11.json` | — |

남은 일 (허브 §6 · §7 · open_items 🚀 줄): 사이트 점수 · 짝 비교 (사용자) · 추출기 결함 셋 (#76 · #79 · #84) · R3b 나머지 · 11-29 API 묶음 비용 기록.

## 2. 진행 중 · 이 대피 세션이 마지막에 한 것 (11-30)

- **litdb API 묶음 (일곱 편 · W_ad 후보)** — 사용자 *'후보 일곱도 지금 하는김에 codex api로'* → 새 **litdb 프로필** (기존 논문 에이전트 = 표준 digest 를 OpenAI API 로 ·
  본보기 = DEM 프로필 [0] 7 · 12 · 13 · `29697c3f5`) · 목록 `litdb/_curation/api_litdb_list.json` (c1–c7) · 이 대피 세션 컨테이너에서 실행
  (프록시 자격 증명 · 모델 gpt-6.2-astra · 추론 xhigh · 토큰 상한 350 만 · 기록 `_api_runs/` 는 git 밖).
  끝난 편은 메인 대조 → INDEX · comparison · pdf_map 병합 → push 가 대피 세션 몫. **복귀 전에 다 못 끝나면**: 끝난 digest 만 커밋하고,
  나머지는 응답 id (`_api_runs/openai_<slug>.state.json` — 대피 세션이 open_items 에 옮겨 적는다) 로 이어 기다린다 (같은 응답 · 새 청구 없음).
  랩실 논문 Kang 2026 AEM 은 litdb 카드가 이미 있어 돌리지 않았다 (`kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode`).
- **W_ad 별건 (탄소 두 장 떼기)** — 요청자 2차 회신 · 원고 대조 · **DEM 편지 3 · 요청자 카톡 초안 2** (`kb/projects/wad_cc_separation_request_2026_11_30.md` · 사용자 발송 대기).
  a5 (외주) 는 아직 진행 중 (사용자 11-30) — 회신 10 은 그대로 대기 (🔔).
- **b2o3** — 사용자 11-30 *'그냥 납둬'*: B 자리 DFT r1 (gabia · 11-30 17:58 걸음 16) 그대로 · 개정 6 이완 · 12 단계 띠틈 · 상한 판단 다 보류 (r1 수렴 때 진단 한 줄).
- **보류 (사용자 11-30 '일단 가지고 있어봐 · 나중에')** — 우리 DFT 기준선 ③ (🔔 · 시작 조건은 채워짐) · kgy 접속 방식.

## 3. 이 대피 세션이 바꾼 원장 · 기록 (11-25 – 11-30 · 큰 것만)

- 결정 원장: b2o3 B 자리 DFT 개정 2–5 (`D-2026-11-29-b2o3-site-dft-amend5-cap500` 등) · 그 밖은 `git log --oneline 163aeb428..origin/claude/evac-2026-11-25 -- db/governance/decisions.json`.
- 런로그: `db/properties/b2o3_site_dft_runlog_2026_11_23.json` (단계 1 · 2 · 공존 수용) · b2o3 11b 결과 `db/properties/b2o3_bo_stage11b_framework_result_2026_11_29.json`.
- litdb: API 10 편 (11-26) · 우주 묶음 (11-29) · 일곱 편 (11-30 · 진행 중).
- kb: 우주 허브 · 디자인 판단 틀 · W_ad 별건 노트 · 이 카드 · open_items ⏭.
- CLAUDE.md: '1저자' 절 우주배터리 줄 (11-29) · 작업 원칙 (화면 디자인 틀) 줄.
