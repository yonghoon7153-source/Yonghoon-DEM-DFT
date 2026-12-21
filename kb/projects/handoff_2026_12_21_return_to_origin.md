---
title: "복귀 카드 — 대피 브랜치 claude/evac-2026-12-16 을 friendly 로 (2026-12-21 · DEM 03 회수 길 GL→GU · θ V1 봉인 · Li₂S S0 · Zn 트랙 · litdb Zn 축 · S6 감사 비준)"
date: 2026-12-21
updated: 2026-12-21
tags: [merge, handoff, return, evacuation, dem, wad, li2s, zn, litdb, space, htcs, ibb, kgy, gabia]
status: "준비 끝 — friendly 끝 (d30d637c4 · 12-17–19 speech-coach 28 커밋) 을 evac 에 --no-ff 로 합침 (충돌 0 · 가상 머지로 먼저 잼) · friendly 세션은 ff-only 한 줄 · 사용자가 §0 을 본 세션에 붙여 넣음"
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: multi-source-primary
---

# 복귀 카드 — `claude/evac-2026-12-16` → `claude/friendly-meitner-lldvar` (2026-12-21)

> 사용자 2026-12-21: *"사용자가 정할 것들 다 권고대로 진행하고 그것들을 지금 원래 브랜치 토큰 돌아와서 돌아가려하니까 evac에 있던 litdb들 잘 복귀하고, 우리도 내용 빠짐없이 전달되고 머지되도록 프롬프트 잘 써서 줘봐"*.
> 선례: `kb/projects/handoff_2026_12_15_return_to_origin.md` · 대피 인계 `kb/projects/handoff_2026_12_16_evacuation.md` (§5 = 대피 동안의 커밋 · 결정 · 원격 잡을 시간순으로 적은 원본 — 이 카드 §3 의 근거).
> ⛔ **값 규율**: 이 카드에 DEM 03 `W` · `ΔW` · `σ̄` 수치 없음 (위치만) · θ V1 값은 아무도 안 봄 · K1 `α(T)` 는 `withheld` · Li₂S 장벽 · 에너지 값 없음.

## 0. 본 세션 (`claude/friendly-meitner-lldvar`) 에 붙여 넣을 복귀 프롬프트

```text
[본 세션 복귀 — 2026-12-21 · 대피 브랜치 origin/claude/evac-2026-12-16 전량 반입]

12-16 대피 뒤 서브 세션 (claude/evac-2026-12-16) 에서 DEM 03 (회수 길 GL→GU · θ V1 · 2 단계) · Li₂S 양극 도핑 S0 · Zn 배터리 (채정) · litdb (듀엣 · Zn 축) 를 이어 했고, 이제 본 세션으로 돌아옵니다.
먼저 복귀 카드 kb/projects/handoff_2026_12_21_return_to_origin.md (evac 끝에 있음) 를 끝까지 읽고 아래 순서대로 하세요. 세부 근거는 카드 §1–§6 입니다.

1. 반입 — friendly 에서 rebase · force 금지
   git fetch origin claude/friendly-meitner-lldvar claude/evac-2026-12-16
   git merge-base --is-ancestor origin/claude/friendly-meitner-lldvar origin/claude/evac-2026-12-16 && echo FF-OK
   · FF-OK 면 (서브 세션이 friendly 끝 d30d637c4 를 이미 evac 에 합쳐 두었다):
     git checkout claude/friendly-meitner-lldvar && git merge --ff-only origin/claude/evac-2026-12-16
   · FF-OK 가 안 나오면 (그 뒤 friendly 가 또 움직임 — 보통 apps/speech-coach 만):
     git merge-tree --write-tree origin/claude/friendly-meitner-lldvar origin/claude/evac-2026-12-16   ← CONFLICT 줄 0 이어야
     → friendly 에서 git merge --no-ff origin/claude/evac-2026-12-16
   · 2 의 검사가 다 통과한 뒤에만 git push origin claude/friendly-meitner-lldvar (재시도 4 번 · 백오프).
   · 반입 뒤 evac 에 커밋이 더 붙었는지 본다 — 듀엣 litdb 세션이 아직 evac 에 push 했을 수 있다:
     git log --oneline <반입한 evac 끝>..origin/claude/evac-2026-12-16
     있으면 litdb/** · tools/litdb/** 만인지 확인 → 누출 검사 → 같은 방법으로 들이고 → python3 tools/litdb/build_index.py --check (rc 0).

2. 검사 — 반입한 트리에서, 저장소 루트에서
   python3 tools/kb_wiki.py index && python3 tools/kb_wiki.py lint          → RESULT: 0 errors (index 글 바뀜 없음)
   python3 tools/kb_wiki.py reviews --write                                → INDEX 바뀜 없음 · GU 의 '한 곳 회신만 반입' 경고는 정상 (agy 회신 기다림)
   python3 tools/db/validate_canonical.py                                  → ✅ (결정 258 · 그래프 무결성 ✅)
   python3 tools/convention_check.py                                       → 0 위반
   python3 tools/litdb/build_index.py --check                              → rc 0
   pytest webapp/tests -q                                                  → 실패 0 (서브 세션이 합친 트리에서: 719 통과 · 1 건너뜀 · ≈ 16 분 · 반드시 저장소 루트에서)
   누출 검사 (서브 쪽 추가 줄 · 명령은 카드 §1) → 알려진 가짜 꼴만 (카드 §1 목록 · 서브 세션 12-21 전체 재검 = 그 꼴 말고 0)

3. 원격 블록의 가지 이름 — 지금 블록들 (θ V1 kgy §2 · §4 · §4-1 · §5 · 2 단계 회수 v2 · push 블록 · 제출 v2 · 010r1 · 111 보존 · Li₂S S0) 은 evac 를 받는다.
   ⚠ 지금 바로 friendly 로 바꾸지 않는다 — 블록 지문이 GU 반박 (Codex · agy) 에 걸려 있다 (카드 §2).
   다음 블록 개정 (GU 처분 뒤 고친 묶음 GV) 때 friendly 로 바꾸고 지문 · 핀 · 시험을 다시 낸다.
   그때까지 evac 가지는 지우지도 더 쓰지도 않는다 — evac 끝 = 반입한 내용이라 블록이 받는 코드는 같다.

4. 사용자에게 상태 브리핑 (용훈 포메이션 꼴 · 짧게) — 카드 §3 표 + §4 '정해진 것 · 남은 것'.
   🔔 대기 두 개 (open_items 의 '🔔 용훈 포메이션') 를 같이 싣는다.

5. 이어서 할 일 — 사용자 12-21 '사용자가 정할 것들 다 권고대로' 가 정한 순서 (카드 §4):
   ① gabia · kgy 상태 확인 블록 (읽기만) — b2o3 사슬 · Ag–C B6 · [혁주] 기록이 12-01–12-03 에서 멈춰 있다.
   ② GU agy 회신이 오면 Codex 회신과 함께 대조표 (claude_GU_reconcile_…) → 작은 고친 묶음 GV (P1-1 서식 목록 규칙 둘 · P1-2 보기 명령 · P2-1 원격 기준) → 회수 (111 → θ V1 → 010r1 → 110 · 각자 서식 목록 확인 → push 블록).
   ③ 우주 HTCS: S6 도펀트 풀 감사가 비준됐다 (12-21) → tools/cascade/dopant_pool_audit.py audit 판독 → 우주 HTCS 카드 초안.
   ④ ibb 433743 (010r1) 이 끝나면 110 제출 (블록 6a5695e56e9ca49c · ibb 기간 ~01-02).
   ⑤ kgy Li₂S S0-5 END → 회수 블록 0fa3cdf38a1f58bf → G0 판정 → 1 단계 UMA 상한 개정 (사용자).
   ⑥ θ V1 판정 (§5) 뒤 입계 검증 ⓐ 카드 초안 (허브 §29 · 실행은 1저자 GO 뒤).

⛔ 손대지 않는다: db/file_comments.json · db/file_highlights.json · db/note_images/ (사용자 로컬 웹앱) · apps/speech-coach/** (발표 교정 앱 세션) · litdb 정리 세션이 만든 digest · 그림.
⛔ 값 규율: DEM 03 W · ΔW · σ̄ (위치만) · θ V1 값 (판정 전 안 봄) · K1 α(T) withheld · Li₂S 장벽 · 에너지.
⛔ 반박 두 곳 규칙: GU 는 Codex 회신만 반입된 상태 — agy 회신을 함께 놓고 대조표 · agy 판정은 ⚑보조 · 엇갈린 칸은 사용자에게.
```

## 1. Git 계보 · 무충돌 검증

- **갈라진 점** `de2f1138e` (12-16 22:23 · 대피 인계 카드 커밋 = 대피 전 friendly 의 마지막 계산 쪽 커밋).
- **friendly** 는 그 뒤 28 커밋 (12-17 09:36 – 12-19 14:40) · 끝 `d30d637c4` · **바뀐 파일은 전부 `apps/speech-coach/**`** (마스코트 · 장면 · 시험 · 배포 — 발표 교정 앱 세션).
- **evac** 은 378 커밋 + 이 카드 · `apps/speech-coach/**` 0 파일 · 사용자 메모 파일 (`db/file_comments.json` · `db/file_highlights.json` · `db/note_images/`) 0 파일.
- **가상 머지** `git merge-tree --write-tree origin/claude/friendly-meitner-lldvar <evac>` → 충돌 0 (12-21 이 세션 실측).
- 그래서 이 세션이 대피 인계 ■6 대로 **evac 에서 `git merge --no-ff origin/claude/friendly-meitner-lldvar`** 를 먼저 하고 push 했다 → 본 세션은 `--ff-only` 한 줄로 들인다.
- **누출 검사 명령** (본 세션 · 반입 전에 한 번):

```bash
# 패턴 토큰은 일부러 쪼개 적었다 ('…''…' 이어 붙이기) — 이 카드 자체가 누출 검사에 걸리지 않게
PAT='(?<![0-9.])(?!(?:192\.0\.2\.|198\.51\.100\.|203\.0\.113\.|127\.0\.0\.|0\.0\.0\.0))(?:[0-9]{1,3}\.){3}[0-9]{1,3}(?![0-9.])|/home/(?!alice)[A-Za-z]|''kg''y@|esp-''Z590|59\.12\.|121\.78\.|@han''yang|yonghoon''71(?!53)|C:/''Users'
git diff de2f1138e origin/claude/evac-2026-12-16 -- . ':!apps/speech-coach' ':!litdb/figures' | grep -a '^+' | grep -av '^+++' | grep -av '^+§' | grep -aPn "$PAT" | head
```

  걸리는 줄은 **알려진 가짜 꼴뿐**이어야 한다 (아래 예는 이 카드가 검사에 안 걸리게 끝자리를 x 로 적었다) — Li₂S 궤도 이름 (`V00.01.31.x` 꼴) · 시험 하네스의 가짜 HOME (`$CUR/home/…` · `/home/<가짜 계정>`) · 음성 시험용 가짜 주소 (`10.0.0.x` · `10.20.30.x` · `192.168.x.x` · `300.200.x.x`) · 판 번호 (`7.4.1.x` · `4.1.6.x`) · litdb 절 번호 (`§3.2.2.x` 꼴) · 리뷰 증거 폴더의 합성 입력.
  서브 세션이 12-21 에 `de2f1138e..evac` 전체를 이 명령으로 다시 훑었다: 665 줄 = 위 꼴 (궤도 이름 466 · 나머지 199 = 시험 하네스 · 리뷰 증거 · 문서 속 시험 주소 · 판 번호) · 실제 주소 · 계정 · 홈 경로 0. 커밋마다 새 줄만 보는 반입 때 검사는 매번 0 이었다.

## 2. 대피 기간에 바뀐 것 — 전수 (`de2f1138e..evac`)

| 묶음 | 바뀐 것 | 비고 |
|---|---|---|
| 결정 원장 | **+3**: `D-2026-12-17-li2s-cathode-doping-amend2-stage0-gpuh` · `D-2026-12-18-dem-req03-gb-theta-uma-amend5-v1-void-run` · `D-2026-12-21-dem-req03-gb-theta-uma-amend6-v1-util-gate-off` (셋 다 active) · **변경 1**: `D-2026-12-16-s6-dopant-pool-audit` proposed → **active** (12-21 사용자 '다 권고대로' · Q1–Q5 권고 그대로 · 카드 글 안 고침 · `card_sha256` 그대로) | `validate_canonical` ✅ |
| 카드 | θ 카드 `dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json` — 개정 4 (기계 ibb → kgy) · 개정 5 (09:11 런 무효) · 개정 6 (kgy V1 한 번 · GPU 사용률 조건 뺌) · `V1_기록_봉인` (런 · 봉인 sha256 · 회수 전에 먼저 적음) | 값 없음 |
| 원자료 | `db/raw/li2s_cathode_doping_stage0_2026_12_16/` (72) · `…_2026_12_17/` (57) · `db/raw/dem_req03_gb_relax_stage2_2026_12_15/` (2) · `db/inputs/dem_req03_gb_relax_rerun_2026_12_15/` (5 · 010r1) | 누출 0 |
| 도구 | `tools/wad/` 17 (2 단계 회수 v2 · push 블록 시험 · θ V1 kgy 블록 시험 · 확인 블록 시험 · 핀 생성기 · 실행기 `run_gb_theta_uma_kgy.sh` · 드라이버 · 감시) · `tools/doping/` 7 (Li₂S S0 블록 · 변이) · `tools/litdb/build_index.py` (듀엣) | 실행기 `e26c1da7…` 는 V1 회수까지 얼림 |
| 블록 문서 | θ V1 kgy (§2 `801c2c20fc9261da` · §4 `2f4e2bc8dea73e93` · §4-1 push `c0e6cc973a3afdec` · §5 `86ec08ab97ef187c`) · 확인 블록 `899dd027ce9b9245` · 2 단계 회수 v2 `b940f561ac8b974b` · push 블록 `b0903319a929267e` · 111 보존 `845c7f4960b92b87` · 제출 111 `cfc1197b98d7784b` · 110 `6a5695e56e9ca49c` · 010r1 `48255005215b2b79` · Li₂S S0-3 · S0-4/5 블록 | GU 반박이 이 지문들에 걸려 있다 |
| 리뷰 | `kb/reviews/` 432 파일 — GL · GM · GN · GP · GQ · GR · GS · GT · GU 편지 · 회신 · 증거 · 대조표 (GL · GS · GT 는 agy 도) · GU = 요청서 + Codex 회신 (agy 대기) | §3 |
| 화면 | 웹앱 `/zn` (Zn 캠페인) · 공유 보고서 `zn-separator` (`docs/collab/zn_separator_binder_calc_design_2026_12_21.html` · `webapp/data.py` `COLLAB_REPORTS`) · 시험 2 파일 (Zn 축 읽기 · 보고서 수 6) | 웹앱 시험 전체 719 통과 · 1 건너뜀 (합친 트리) |
| kb | 허브 · 블록 문서 14 (위) · 새 문서 `zn_battery_mof808_paa_track_2026_12_21.md` · `li2s_stage0_s03_kgy_blocks_2026_12_17.md` · `li2s_stage0_s045_kgy_blocks_2026_12_17.md` · `dem_req03_gbrlx111_preserve_block_2026_12_17.md` · `dem_req03_theta_v1_kgy_precheck_2026_12_18.md` · 이 카드 | — |
| litdb (듀엣) | `litdb/papers` 91 · `litdb/figures` 2,557 · `litdb/_curation` 108 · `INDEX.md` · `INDEX_DEM.md` · **`INDEX_ZN.md` (새 축 · 12-21)** · `comparison_vs_ours*.md` 3 · `README.md` · `topics.json` · `pdf_map.tsv` | 정본 가지는 이제 다시 friendly (아래 §6) |
| 그림 | `docs/figures/dem_req03_gb/gb_types_2026_12_21.png` + 스크립트 (12-21 입계 논의 · (a) 만 실제 원자) | 허브 §29 |

## 3. 트랙별 현황 (12-21 · 마지막 실측)

### W_ad · DEM 요청문 03 (1저자 = 사용자) — 허브 `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` §28-5 · §29

| 항목 | 상태 | 근거 | 다음 |
|---|---|---|---|
| 2 단계 이완 (Xie Σ1 셋) | 111 끝 (412183 · 4/4 수렴 · R0 통과) → ibb 현장 보존 · 010r1 = 잡 433743 RUNNING (R0 통과 · 14.2 GB/장) · 110 대기 | tar sha256 `ca2eb20cf5cd68e3…` · 010r1 발급 `951ee1440` | 433743 끝 → 110 제출 |
| θ V1 (UMA 단일점 15) | 런 `gbthv1_20261221_063048` RC 0 · 15/15 · 봉인 `c59dcf82fdcb7215…` · 값 안 봄 · kgy 보존 · 카드 `V1_기록_봉인` 에 쌍 등록 | 결정 amend6 | GU 처분 → 회수 §4 → push §4-1 → §5 판정 |
| 회수 길 반박 | GL→GT 일곱 차례 수렴 안 함 → 사용자 12-21 길 바꿈 (회수는 push 안 함 · 사람이 서식 목록 본 뒤 push 블록) → GU-A · B · C 합침 · θ 서식 규칙 = 2 단계 규칙 코드 그대로 · 전수 변이 θ 블록 493/493 · 생성기 56/56 · 2 단계 448/448 | 리뷰 대상 `7c8400ae7` · 요청서 `codex_GU_prompt_…` | — |
| GU 회신 | **Codex 반입** (`ebfc22a8a`): (i) · (iv-a) · (iv-b) 조건부 GO (로컬 회수 GO · 지금 목록만 보고 push 는 NO-GO) · P1-1 서식 목록이 비는 반례 (이메일 자동 링크 · 제목에 `\"` 든 참조 정의 — 서브 세션 재현 같음) · P1-2 보기 명령 누락 · P2 둘 · P3 / **agy 대기** | `codex_GU_reply_dem03_gt_fix_bundle_2026_12_21.md` · 증거 27 | agy 회신 → 대조표 → GV |
| 입계 범위 재검토 (12-21) | Xie 셋 = Σ1 · 입방 {110} · {110} · {100} · 혼합면 ({110}\|{100} · CSL 없음 · √2) 은 어느 카드에도 없음 · 사용자 *'V1 뒤 카드 초안'* (검증 ⓐ 같은 셀 병진 훑기) | 허브 §29 · 그림 | V1 판정 뒤 카드 초안 |
| θ V2 · V3 | V2 = 2 단계 DFT 기다림 · V3 (Σ3 (111) DFT) 안 돌림 | θ 카드 §5 | — |
| Ag–C\|Li (gabia) | B6 두께 대조 한 잡 (793 원자) 만 남음 · b2o3 사슬 뒤 혼자 | open_items (12-02) | ⚠ 12-02 뒤 기록 없음 — 확인 |
| 🔔 DEM 다음 편지 (회신 10) | 대기 (사용자 10-06) | `wad_dem_reply_draft_2026_09_23.md` | 2 단계 결과와 한 번에 |

### Li₂S 양극 도핑 (1저자 = 재민) — 허브 `kb/projects/li2s_cathode_doping_track_2026_12_08.md`

| 항목 | 상태 | 근거 | 다음 |
|---|---|---|---|
| S0-1 · S0-2 · S0-3 · S0-4 | 끝 · 회수 | `ecfd249bb` · `6654402f1` | — |
| S0-5 (kgy) | 12-18 09:21 시작 → θ V1 때 잠깐 멈춤 → **12-21 13:37 같은 블록으로 다시** (`NEB_Zr_CI` 부터 · 쓴 GPU ≈ 50.57 / 150 h · watch 첫 화면의 125 h 는 옛 `cur.txt` 착시) | 블록 `f70078e5d6c0692f` · 결정 amend2 (GPU-h 상한) | END → 회수 `0fa3cdf38a1f58bf` → G0 판정 |
| 보충 변이 309 | 조각 4–27 기록 없음 · 초록 둘 (조각 14 · 15) | 대피 인계 §3 | S0 회수 뒤 다시 · 고침 |

### Zn 배터리 (1저자 = 채정) — 허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md`

| 항목 | 상태 | 근거 | 다음 |
|---|---|---|---|
| litdb Zn 축 (듀엣) | 11 편 · 태그 `Zn-battery` · `INDEX_ZN.md` · `comparison_vs_ours_Zn.md` | litdb 커밋 `bf52559a8` … `2961eab24` | 작은 어긋남 셋을 듀엣에 알림 (README 'Yang 2026' → Wei · cho2026 type 'DEM' · INDEX_ZN 제목의 `\`) |
| 계산 설계 | 허브 §2 에 '바로' 9 반영 · 정할 것 6 (문헌 재현 대조 잡 ±0.10 eV · 표준 상태 · SMD · 비교 범위 · 투과 모델 · MD 길) | 허브 §2-1 | 채정 지침서 뒤 보고량 카드 |
| 처음 보는 사람용 안내 | 공개 · 웹앱 `/zn` · 공유 보고서 | `1ada6b974` | — |

### 우주배터리 (1저자 = 사용자) — 허브 `kb/projects/space_battery_track_2026_11_29.md`

| 항목 | 상태 | 근거 | 다음 |
|---|---|---|---|
| HTCS ① S6 도펀트 풀 감사 | **비준 12-21** (사용자 '다 권고대로' · Q1 음이온 일곱 · Q2 명단 91 · Q3 쌍 · Q4 독성 여섯 뺌 · Q5 hull ≤ 1e-6) · 결정 active · 받기 (gabia · MP 2026.09.28) 는 12-16 끝 | `D-2026-12-16-s6-dopant-pool-audit` · `kb/projects/s6_dopant_pool_audit_blocks_2026_12_16.md` | `dopant_pool_audit.py audit` 판독 → 우주 HTCS 카드 초안 |
| cascade 묶음 3 (우주) | 카드 proposed (12-01) | `cascade_axes_bundle3_space_estimand_2026_12_01.json` | 비준 / 보류 (사용자 · 권고 없던 질문) |
| 묶음 3C · K1 α(T) | 둘 다 마감 (12-01 · 12-13) | `_closed_` 파일 | 재개 = 새 카드 |
| 🔔 우주 사이트 첫 판 점수 | 대기 (12-02) | artifact `Fw1PvpghUbKY19uhiJfmYR` | 사용자가 읽고 장면별 점수 |

### b2o3 (원고 1저자 = 외부) · [혁주] LZO (1저자 = 혁주)

| 항목 | 상태 | 근거 | 다음 |
|---|---|---|---|
| b2o3 gabia 사슬 | 12-01 19:37 무장 (누계 100.72 / 230 GPU-h · B 자리 2 단계 → 이완 셋 → 12 단계) 이 마지막 기록 | `kb/projects/b2o3_gabia_chain_relax2_es_2026_12_01.md` | ⚠ 대피 동안 안 봄 — 상태 확인 블록 |
| [혁주] md0 DFT · 계면 k 점 | 11-17 기록이 마지막 · Li₂ZrO₃ 띠틈 ibb 재현 ✅ 12-03 | `kb/projects/hyeokju_lzo_interface_2026_11_16.md` | ⚠ 확인 |

### 그 밖

- 주간보고 (12-14 – 12-20): DFT 쪽은 사용자에게 넘김 · DEM 쪽에 넣을 입계 세 문장은 허브 §29 (사용자 12-21 '다 권고대로').
- 닫힘 · 조용: SDCP (12-08 닫음) · li2s 유리 계열 (11-16 닫음 · 새 li2s 제안 금지) · cascade 묶음 2 (11-11) · CEI (대피 동안 안 봄).
- hit: GPU 카드 고르는 중 (높이 111 mm 이하 · 사용자).

## 4. 사용자 12-21 *'사용자가 정할 것들 다 권고대로'* — 정해진 것 · 남은 것

| 트랙 | 정해진 것 (권고 그대로) | 본 세션이 할 일 |
|---|---|---|
| DEM 03 | GU 는 agy 회신을 기다려 두 곳 대조 → 작은 GV (P1-1 · P1-2 · P2-1) 뒤 회수 · 입계 검증 ⓐ 는 V1 판정 뒤 카드 초안 (사용자 따로 *'V1 뒤 카드 초안'*) · 🔔 DEM 편지는 2 단계 결과와 한 번에 | agy 반입 → 대조표 → GV 에이전트 → 시험 · 전수 변이 · 핀 → (반박 범위는 사용자) → 회수 |
| Li₂S | S0-5 END 뒤 회수 블록 그대로 | 회수 → G0 → 1 단계 UMA 상한 개정 질문 |
| 우주 | HTCS S6 Q1–Q5 권고 그대로 → **결정 active 로 기록함 (이 세션 · validate ✅)** | `audit` 판독 → HTCS 카드 초안 |
| b2o3 · 혁주 · Ag–C | 상태 확인 블록을 받는다 | gabia · kgy 읽기만 블록 (서버매니저 꼴 · `watch -n 30` 아님 · 한 번 찍기) |
| 주간보고 | DEM 쪽에 입계 세 문장 | 허브 §29 문장을 DEM 쪽에 |

**권고가 없던 질문 — '다 권고대로' 에 안 들어감 (사용자에게 다시)**: ① Zn — kim2026 1저자 Chaejeong Kim 이 채정인지 (두 번 물음 · 답 없음) ② 우주 cascade 묶음 3 카드 비준 / 보류 ③ 🔔 우주 사이트 첫 판 장면 점수 (사용자 행동).

## 5. 원격 마지막 실측 · 복귀 직후 우선순위

- **ibb** (학교 · ~2027-01-02): 433743 (010r1) RUNNING — 12-21 사용자 화면 · 111 (412183) COMPLETED 3-11:26:40 → 현장 보존 · 110 은 433743 뒤.
- **kgy**: Li₂S S0-5 12-21 13:37 다시 시작 (사용자 watch) · θ V1 런 폴더 봉인 보존 (값 안 봄) · 확인 블록 때 GPU 사용률 62–65 % (남의 계정 잡 · 우리 잡 아님).
- **gabia**: 대피 동안 안 봄 — 마지막 기록 12-01 (b2o3 사슬) · 12-02 (Ag–C B6 대기).
- **우선순위**: ① 반입 · 검사 · push ② 상태 확인 블록 (gabia · kgy) + ibb watch 한 번 ③ GU agy 회신 반입 · 대조표 ④ S6 `audit` ⑤ 110 제출 (433743 끝) ⑥ S0-5 회수 ⑦ V1 판정 뒤 입계 ⓐ 카드 초안.

## 6. 유지 규약 · 사후 정리

- 반박 두 곳 규칙 (같은 글 · 함께 반입 · 대조표 · agy ⚑보조 · 엇갈린 칸은 사용자) · 서버매니저 ①–⑦ · 감시는 `watch -n 30 '…'` · 블록 첫 줄 `set +H` · 인증을 묻는 줄 뒤에 다른 줄 없음 (정리는 같은 줄 `&&`).
- **litdb 정본 가지 = friendly 로 돌아간다** — 대피 동안 듀엣은 evac 에 push 했다 (대피 인계 §5 12-18). 큐레이션 키트 README 는 원래부터 friendly 를 정본으로 적고 있어 글은 안 고친다 · 사용자가 듀엣 세션에 '이제 friendly 로 push' 를 알린다.
- 로컬 웹앱: 로컬 체크아웃을 evac 로 옮겼으면 `git switch claude/friendly-meitner-lldvar && git pull --ff-only`.
- evac 가지 (`claude/evac-2026-12-16`) 지우기는 **사용자에게 묻고 나서만** — 원격 블록이 GV 전까지 이 가지를 받는다.
- 서브 세션의 임시 폴더 (scratchpad · 파이썬 3.12 + ase 임시 venv · 대조 스크립트) 는 넘어가지 않는다 — 결과는 다 저장소에 있다 (시험 수 · 지문 · 맞대기 수 = 허브 §28-5 · θ 문서 §7 · 이 카드).
- 서브 세션이 마지막에 한 것 (12-21): GU-C 합침 · 전수 변이 · f94 시험 1 초 틈 · GU 요청서 두 곳 · Codex GU 회신 반입 · 입계 범위 재검토 (허브 §29 · 그림) · S6 감사 비준 기록 · 용훈 포메이션 · 이 카드 · friendly 합침.
