---
title: "agy 인계 — 2026-12-09 → 일요일 12-13 (서브 Claude 토큰 소진 · DEM 03 은 agy 에서 바로 진행 · 반박 = agy 지금 · Codex 는 사용자가 말할 때 · 일요일 반입 · friendly 복귀 준비)"
date: 2026-12-09
updated: 2026-12-15
tags: [handoff, agy, dem, grain-boundary, theta, k1, ibb, kgy, review, evacuation]
status: 완료 — 2026-12-15 3대 DFT 트랙(GF·GI·GK) 전원 최종 GO · 복귀 카드 kb/projects/handoff_2026_12_15_return_to_origin.md 작성 완료
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: multi-source-primary
---

# agy 인계 — 2026-12-09 → 일요일 12-13

> 왜: 사용자 12-09 *"여기 에이전트 다 돌아가면 여기 토큰이 없어서 agy로가서 실무보다가 일요일날다시 올거야. 에이전트 결과랑 요청할거 잘 정리해서 agy 인계문 써주고 agy, codex 반박도 받을 수 있게 해줘 · 그리고 일요일날 여기 다시와서 잘 반입하고 나중에 원래 브랜치로 다시 잘 인계해서 반입될 수 있게 준비해줘 · 특히 특히 DEM-DFT 건 관련해서는 agy에서도 바로바로 진행될 수 있게 해줘요"* ·
> *"codex는 지금 토큰이 안열려서 내가 나중에 하라고 할때 하라고 agy한테도 전해줘"*.
> 이 문서 = agy 실무 세션의 정본 인계 (§0 프롬프트 · §1 상태 · §2 에이전트 결과 · §3 DEM 03 · §4 K1 · §5 그 밖 · §6 agy 기록 · §7 일요일 반입 · §8 friendly 복귀 준비).
> 브랜치 사슬: `claude/friendly-meitner-lldvar` (본 · 12-09 대피 전 끝 `1d3deda75`) → `claude/evac-2026-12-09` (서브 Claude · 이 문서) → `agy/evac-2026-12-09` (agy · 12-09 – 12-13) → 일요일 서브 Claude 가 반입 → friendly 복귀.

## 0. agy 에 붙여 넣을 프롬프트

```text
[agy 실무 인계 — 2026-12-09 · Yonghoon-DEM-DFT · 일요일 12-13 까지]

너는 Yonghoon-DEM-DFT 캠페인 (전고체전지 황화물 SE 계산) 의 실무 세션이다. Claude 서브 세션이 토큰이 없어
일요일 (12-13) 까지 비운다. 그동안 특히 DEM 03 (DEM-DFT 입계 분리 일) 을 바로바로 진행한다.
사용자와는 한국어 존댓말 (해요체) 로 짧고 구체적으로 말한다.

■1 저장소 · 브랜치 (제일 먼저)
- lab 의 로컬 체크아웃 "$DFT_REPO" 는 사용자 웹앱이 friendly 로 쓰니 그대로 둔다. 새 worktree 를 만든다:
    git -C "$DFT_REPO" fetch origin claude/evac-2026-12-09 && git -C "$DFT_REPO" worktree add -b agy/evac-2026-12-09 "$HOME/wt_agy_1209" FETCH_HEAD
  (이미 있으면 새로 만들지 말고: git -C "$HOME/wt_agy_1209" status · log -3 을 보고 이어 쓴다)
- 커밋 · push 는 agy/evac-2026-12-09 에만 (git -C "$HOME/wt_agy_1209" push -u origin agy/evac-2026-12-09).
  ⛔ claude/friendly-meitner-lldvar · claude/evac-2026-12-09 · main 에는 push 하지 않는다 — 일요일에 Claude 가 반입하고 friendly 로 되돌린다.
- force-push 금지 · 커밋 메시지에 모델 ID 를 넣지 않는다 · PR 을 만들지 않는다.
- 원격 (ibb · kgy · gabia) 붙여넣기 블록에서 저장소를 받을 때는 agy/evac-2026-12-09 를 쓴다 (첫 R0 탐침 블록만 claude/evac-2026-12-09 — §3-1).

■2 먼저 읽을 것 (큰 파일은 grep · 부분 읽기)
- CLAUDE.md — 규칙 전부 (소통 · 데이터 규율 · 계산 자원 · 반박 두 곳 규칙 · 마감 규율 · 코드 규율 · kb 위키 규율)
- kb/projects/handoff_2026_12_09_agy.md — 이 인계 (§1–§8 통째로)
- kb/projects/dem_request03_lpscl_gb_2026_12_07.md §12–§16 (DEM 03 허브) · kb/projects/space_k1_alpha_T_tools_2026_12_01.md 끝 두 절 (K1)
- kb/projects/handoff_2026_12_09_evacuation.md §6 (서브 세션 기록) · kb/open_items.md 머리 ('지금 상태 — 2026-12-09') · 🔔 줄 (grep -n "🔔 용훈 포메이션" kb/open_items.md)
- 값 · 판정은 원장이 이긴다: db/governance/decisions.json · db/properties/canonical_registry.json · db/properties/citation_hazards.json

■3 지킬 것 (요약 — CLAUDE.md 가 이긴다)
- 원격에 직접 접속하지 않는다. 붙여넣기 블록을 만들어 사용자에게 주고 출력을 받는다 · 블록 맨 앞 set +H ·
  인증을 묻는 명령 (git push 등) 뒤에는 다른 줄을 두지 않는다 · ibb 의 주소 · 포트 · 계정은 저장소 · 쪽지에 쓰지 않는다.
- 새 블록은 내기 전에 가짜 HOME 으로 돌려 본다 (틀: tools/space/test_k1g8_block.sh · tools/wad/test_r0probe_block.sh) — 양성 + 음성 · 시험 대상을 일부러 깨서 빨간불 확인.
- QE 계산 (run) 은 GPU 로만 · CPU 는 검사만 (CPU 블록은 첫 줄에 '검사용 · run 아님').
- 값 규율: 분리 · 점착 W 값은 결과 기록 (db/properties/…result…json · csv) 에만 — 허브 · open_items · 편지 산문에는 위치만 · DFT 에너지와 실험 G_c · K_IC 를 같은 줄에 두지 않는다.
- 결과 전 규칙: 카드 · 판정 기준은 결과 전에 · 결정은 proposed → 사용자 비준 (decision_digest = webapp/canonical.py::decision_digest · decisions.json 은 indent 2) ·
  비준된 결정 · 카드 원문은 안 고친다 (새 키 '⏩_…' · 새 결정) · 카드 JSON 은 원래 indent · ensure_ascii=False.
- 생성 파일은 도구로만: kb/index.md = python3 tools/kb_wiki.py index · kb/reviews/INDEX.md = python3 tools/kb_wiki.py reviews --write ·
  끝낼 때 python3 tools/kb_wiki.py lint (0 errors) · python3 tools/db/validate_canonical.py (✅) · python3 tools/convention_check.py (0 위반).
- ⛔ 손대지 않는다: db/file_comments.json · db/file_highlights.json · db/note_images/ (사용자 로컬 웹앱이 friendly 에 쓴다) · litdb 공유 표는 행을 덧붙이기만.
- 반박 (반박 두 곳 규칙): 요청서 하나 · 같은 글을 Codex 반박창과 agy 반박창에. ⛔ 지금 Codex 는 토큰이 안 열렸다 —
  사용자가 '하라' 고 할 때만 Codex 에 보낸다. 그 전까지는 agy 반박창 (이 실무 세션과 다른 새 창 · 서로의 판정문을 안 보게) 에만 보낸다 · agy 판정은 ⚑보조.
- 1저자: DEM 03 · 우주배터리 (K1) 는 1저자 = 사용자 (결정이 그 자리에서 난다) · 다른 트랙은 CLAUDE.md '1저자' 절.

■4 할 일 = 인계 §3 (DEM 03) → §4 (K1) 순서. 하는 일마다 인계 §6 'agy 기록' 에 한 줄씩 (커밋 · 결정 · 원격 잡 JOBID · 시각) 덧붙이고 커밋 · push.
   첫 답에서 먼저 묻는다: 인계 §2-1 의 'B 가 남긴 결정 거리' 1–9 (권고 붙여 · 질문은 맨 끝 단락 하나) — 사용자 12-09 *'위 권고도 agy에서 다시 물어보게 해줘'*.
   답을 기다리는 동안에도 §3-1 R0 탐침 블록은 내도 된다 (사용자 승인 12-09 · 결정 거리와 무관). R0 채우기 (§3-1 끝) · 2 단계 제출 (§3-3) 은 그 답 뒤.
■5 일요일 (12-13) Claude 가 돌아오면 사용자가 'agy 브랜치 반입' 을 말한다 — 그 전까지 커밋 · push 를 끝내 두고, 끝나지 않은 일은 §6 에 '진행 중 · 다음 할 일' 로 적는다.
```

## 1. 지금 상태 (12-09 · agy 로 넘길 때)

| 트랙 | 상태 | 근거 | agy 다음 |
|---|---|---|---|
| DEM 03 1 단계 (Σ1 010 강체) | 닫힘 · DEM 이 받음 확인 | `db/properties/dem_req03_gb_separation_010_result_2026_12_08.json` (값은 거기에만) | — |
| DEM 03 2 단계 (Σ1 010 · 111 · 110 이완) | 도구 = 에이전트 B (분리 개정 5 · 입력 다시 만들기 · r0-fill) — 결과 §2 | 카드 `db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json` `⏩_개정_5` · θ 카드 개정 1 B (R0–R4) | §3-1 R0 탐침 → §3-2 FF → §3-3 제출 |
| DEM 03 θ (CSL 쌍결정 · UMA 길) | 후보 0 → 사용자 (나) → **개정 2 비준** (`D-2026-12-09-dem-req03-gb-theta-uma-amend2` · ⓐ 두 입계 평균) · 도구 = 에이전트 C — 결과 §2 | θ 카드 `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json` `⏩_개정_2_2026_12_09_결과_전` · 허브 §15 | §3-5 FG → θ 잡 |
| ibb R0 탐침 순서 | 사용자 12-09 *'나머지는 권고대로'* → **agy FF 반박 전에 낸다** (결과를 안 남기는 메모리 · 대칭 검사) · 2 단계 이완 잡 (결과 잡) 은 FF 뒤 | 허브 §15 | §3-1 |
| K1 G8 DFT 탐침 (우주배터리) | kgy tmux `k1g8` 12-09 12:56 띄움 · 13:01 첫 점 SCF 3 회 · 10 점 ≈ 1.5–2.5 h | K1 문서 '고친 판' 절 | §4 |
| 원격 그 밖 (12-09 브리핑) | gabia b2o3 자리 DFT r2 BFGS 59 진행 · b2o3_bo 사슬 대기 · wad_agc_li_u 12-02 가드 ③ 멈춤 그대로 · ibb GPU 5 장 · DEM 이 3 장 (Wave 1E) | 대피 카드 §5 | 사용자가 말할 때만 |

## 2. 에이전트 결과 (서브 Claude 가 리뷰 · 시험 · 커밋)

### 2-1. 에이전트 B — 2 단계 도구 (끝 · 커밋 `4b3000fb1`)

- 바뀐 것: `tools/wad/gb_rigid_separation.py` (이완 입력 · R2 성분 기준 · 대조 쌍 ⑨ · `prepare --rerun` / `--stress` / `--cscan` · `read --stress_dir` / `--cscan_dir` · `r0-fill` · 010 Xie 0.28) · `tools/wad/gb_relax_mutations.py` (새 함수 깨기 · 옛 깨짐 — 손 변이 넷이 두 곳에 걸림 — 고침) ·
  입력 세 폴더 다시 만듦 (`db/inputs/dem_req03_gb_relax_2026_12_08/` — 010 = 01 입계 · 02 열린 이완 / 111 · 110 = 01 강체 δ8 · 02 강체 δ10 (dipfield 없음) · 03 입계 · 04 열린 이완 · R0.txt 장 수 넷 다 none · PSEUDO_SHA256 그대로).
- 시험 (메인 재실행 = B 보고와 같음): selftest 52/52 · relax 156/156 · relax5 146/146 (D3 판 56 · 158 · 146 — numpy · simple-dftd3 있는 python) · 변이 도구 36/36 · 실행기 126/126 · 감시 116/116 · 1 단계 봉인 36/36 · θ 회귀 147/147 · 110/110 · 변이 전수 875/892 (에이전트 · 남은 17 = 같은 뜻 12 · 도달 못 함 5 · 독스트링에 판정).
- 쓰는 법 (B 보고): `r0-fill --probe <탐침 폴더> --dir <입력 폴더> --ngpu N` (거부면 rc 2 · '멈춤' 줄) · `prepare --rerun --from <끝난 잡 원자료> --tag <상태> --out <새 폴더>` · `prepare --stress --from …` · `prepare --cscan --from … --stress_dir …` · `read --relax --dir … [--stress_dir …] [--cscan_dir …] [--json …] [--summary_csv …] [--d3]`.
- **B 가 남긴 결정 거리 (사용자 · 1저자) — 권고는 B 의 권고** (허브 §16 · FF §6 질문 11 에도) — ⛔ **아직 안 정했다: agy 가 첫 답에서 사용자에게 다시 묻는다** (사용자 12-09 *'위 권고도 agy에서 다시 물어보게 해줘'* · 서브 Claude 가 한 번 물었고 사용자가 agy 로 넘겼다).
  정해지면: 카드 = 분리 카드 `db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json` 에 새 키 `⏩_개정_6_<날짜>_결과_전 (B 결정 거리 · …)` (원문 · 개정 1–5 는 안 고친다) + 결정 원장 새 항목 (proposed → 사용자 답 = 비준 · `decision_digest` · 선례 `D-2026-12-09-dem-req03-gb-sep-amend5-relax-path`) ·
  코드가 바뀌는 것 (4 = DEM 에 줄 W 칸 · 9 = prepare 거부) 은 selftest 음성 + 고친 함수 변이 (P0 · P1 이면 전수) 뒤 커밋 · 허브 · open_items · §6 기록.
  1. ⑧ 111 대칭 점검 — 156 원자 셀은 a/2 이동이 격자 벡터라 QE 가 연산을 못 찾는 게 정상 ('기대 = No symmetry found') → '의도한 대칭을 못 찾음' 이 이 입력에선 일어날 수 없다. 권고: 지금 꼴 (연산 수 대조) 유지.
  2. 다시 돌리기 규칙 — '한 번' 은 폴더 (입계 사슬) 마다 · 첫 SCF 에서 멈춘 relax 는 원 좌표로 · 깨진 (유한하지 않은 · F 꼴 아닌 · 잘린) 좌표 블록은 건너뛰고 앞 블록 (건너뛴 수 기록). 권고: 셋 다 유지.
  3. 010 W^rigid = 1 단계 δ10 − δ0 (다른 안: 1 단계 δ10 − 2 단계 입계 첫 SCF). 권고: 지금 꼴 (대조 쌍이 두 δ0 차를 2 meV 로 묶는다).
  4. R4 표지일 때 DEM 에 줄 W — 지금은 보정 안 한 W_sep_relax (보정값은 옆 칸). 권고: 표지면 c 두 점 값을 DEM 에 (정하면 칸을 옮긴다 · c 최저가 ±1 % 밖이면 외삽 → 못 본 게이트).
  5. 실제 잡 차례 = [강체 →] 입계 → 열린 → (새 폴더) stress (실행기가 좌표를 못 이어 붙여서 · 개정 5 원문은 입계 → stress → 열린). 권고: 이 차례.
  6. stress SCF 가 메모리로 죽으면 'N = 4 로 한 번' — 그 폴더를 4 장으로 탐침 · r0-fill 한 뒤에만 돈다. 권고: 죽을 때만 이 길.
  7. r0-fill 은 저장소에서 (탐침 폴더의 SHA256SUMS · r0_probe.txt 두 파일만 받아서) → 커밋 → ibb 는 fetch · none 이거나 문턱 넘은 끝 줄도 그대로 옮김 (실행기가 안 띄움) · 같은 장 수 줄을 다시 채우면 새 줄로. 권고: 그대로.
  8. stress · c 두 점이 R1 을 못 넘을 때 다시 돌리기 길 없음 (`--rerun` 은 relax 만). 권고: 일어나면 그때 정하기.
  9. `prepare --relax` 가 봉인 밖 옛 NN_*.in 을 안 지움 (실행기는 거부) — 권고: 다음 판에서 prepare 도 거부하게.

### 2-2. 에이전트 C — θ 개정 2 도구

- 끝 (12-09 · 이 커밋에 들임 · **메인 재실행 안 함 — 토큰 끝**). 바뀐 것: gb_csl_bicrystal.py · gb_theta_uma.py · θ 실행기 (주석) · 실행기 시험 · watch + 새 원자료 `db/raw/dem_req03_gb_theta_checks_2026_12_09_amend2/` (SHA256SUMS).
- C 보고 시험 (C 작업 폴더 · base 9e66a6939): csl 138/138 · θ 184/184 · 실행기 93/93 · watch 68/68 · 변이 전수 37/37 · 93/93 · 19/19 · 16/16.
- 다시 센 후보 (구조만 · ref): Σ3 (111) 425 (끝면 7 · 열 수 있음 W①/W② 381 · V3 입력 점검 통과 359) · Σ3 (112) 62 · Σ5 (210) 12 (둘 다 섞임 9/9 → 열 수 있음 0) · (110) 300 · (100) 608.
- **agy 할 일 (먼저)**: ① numpy · ase · dftd3 있는 python 으로 θ 시험 넷 + 2 단계 시험 다시 (B 판 gb_rigid_separation 과 같이) ② `python3 tools/wad/gb_csl_bicrystal.py counts --out <새 폴더>` 다시 — C 는 B 전 gb_rigid_separation (3d3157a1) 로 V3 점검 수를 셌다 (geometry · ps_bonds_check · dip_region · OPEN_DELTA_A 를 B 가 바꿨으면 수가 바뀐다) ③ 그 뒤 FG 요청서 (θ 개정 2 도구 · FF 와 같은 꼴 · agy 지금 · Codex 는 사용자가 말할 때).
- **C 의 질문 (사용자에게 · 권고는 agy 가 근거와 함께)**: Q1 '열 수 있음' = 끝면 (δ0) 과 이완 상태가 둘 다 그 입계에서 갈림 (→ (112) · (210) 0 · δ+1.5 에서는 다 갈림) · Q2 ⑨ 근접 = 입계마다 대표에서 σ̄ 0.01 안 · 열 수 있는 상태만 · Q3 ⑫ 두께 탐침 = 대표마다 한 번 · 주 셀은 입계마다 ·
  Q4 V3b '같은 끝면' 은 남긴 끝면하고만 비교 · 끝면 셋 미만이면 거부 · Q5 ① 사본 = ① 틈 가운데로 옮김 (c/2 아님 · `boundary_centre_A` 기록) · Q6 ④ 어긋남 = 시도한 연산 중 최소 (위쪽 경계 · bijective 기록) · Q7 V3 입력 점검이 셀 전체라 한 입계 PS₄ 문제가 둘 다 막음 ((111) t0 22 개) — 다음 상태로 넘어갈지 · 입계별 점검 (B 도구) 으로 바꿀지 · Q8 rot 든 후보 파일 = 거부 (RC 2).
  확인 요청: 옛 도구 · 허브 글의 '입계 1 (경계) / 2 (가운데)' 는 개정 2 의 ① (가운데) / ② (경계) 와 번호가 반대 — 코드는 개정 번호 (W1 = ①) 로 통일.

**⚠ 서브 Claude 가 여기를 못 채우고 끝났으면 (⏳ 가 남아 있으면) agy 가 이어받는다** — 에이전트 작업은 10 분마다 저장소에 꾸러미로 올라가 있다:
`kb/projects/handoff_2026_12_09/agentB_wip_snapshot/` (2 단계 도구) · `agentC_wip_snapshot/` (θ 개정 2 도구) — 각 `worktree.patch` (커밋 전 변경 · 새 파일 포함) · `scratch.tar.gz` · `MANIFEST.json` (기준 커밋 · 찍은 시각 · 되살리는 법).
1. 마지막 꾸러미를 그 기준 커밋 위에 적용: `git -C "$HOME/wt_agy_1209" apply --check --binary kb/projects/handoff_2026_12_09/agentB_wip_snapshot/worktree.patch` → 되면 `apply --binary` (B 는 기준 `1d3deda75` · C 는 `9e66a6939` 위에서 만든 패치 — 그 뒤 커밋이 같은 파일을 안 건드렸으면 그대로 붙는다 · 안 붙으면 멈추고 사용자에게).
2. 브리프를 다시 읽고 (B = `kb/projects/handoff_2026_12_09/agentB_brief.txt` · C = 허브 §15 의 θ 개정 2 + θ 카드 키 `⏩_개정_2_2026_12_09_결과_전`) 빠진 일을 끝낸다 — 꾸러미는 **미완성일 수 있다** (MANIFEST 의 시각 · diff 요약을 본다).
3. 시험: B = `python3 tools/wad/gb_rigid_separation.py --selftest` · `python3 tools/wad/gb_relax_mutations.py --selftest` (기준선 30/31 — 실행기 손 변이 셋이 두 곳에 걸리는 옛 깨짐) · `bash tools/wad/test_run_gb_relax_ibb.sh` · `bash tools/electronic/watch_qe_chain_ibb.sh --selftest` · `bash tools/wad/test_run_gb_sep_ibb.sh` (1 단계 봉인 36/36) /
   C = `python3 tools/wad/gb_csl_bicrystal.py --selftest` · `python3 tools/wad/gb_theta_uma.py --selftest` · `bash tools/wad/test_run_gb_theta_uma_ibb.sh` · `bash tools/wad/watch_gb_theta_uma_ibb.sh --selftest` · 각 `--mutants` (P0 · P1 이라 전수).
4. 통과하면 agy 브랜치에 커밋 (메시지에 '에이전트 B/C 작업 이어받음 · 꾸러미 <시각>') · 이 문서 §6 에 기록 · 일요일 Claude 가 다시 본다.

## 3. DEM 03 — agy 가 바로 할 일 (순서)

### 3-1. ibb R0 탐침 (FF 전 · 사용자 승인 12-09) — 블록 준비 끝

- 블록 = DEM 03 허브 `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` **§16** (그대로 사용자에게 · 받을 브랜치 = `claude/evac-2026-12-09` · 검수본 해시 = B 입력 `4b3000fb1`) · 가짜 HOME 시험 `bash tools/wad/test_r0probe_block.sh` 15/15 · `--mutate` 5/5.
- 잡 넷: r0p010 (3 장) · r0p111 (3) · r0p110a (3) · r0p110b (4) · PROBE=1 · 단계마다 ≤ 360 s (010 둘 · 111 · 110 넷) · qos 5 장이라 차례로 · DEM 이 3 장을 쓰면 기다린다. JOBID 넷과 시각을 §6 · open_items DEM 03 줄에 적는다.
- 감시: 블록 끝 줄이 JOBID 넷을 넣은 `watch -n 30 '…watch_qe_chain_ibb.sh …'` 를 찍는다.
- 끝나면 회수 (사용자 · ibb → lab): 잡 폴더 `~/work/ibb_jobs/r0p*_<JOBID>/` 의 `r0_probe.txt` · `SHA256SUMS` · `*.probe.out` · `chain.log` · `gpumem.csv` · `node.txt` → 저장소 `db/raw/dem_req03_gb_relax_r0probe_<날짜>/<잡이름>/` (홈 경로는 가림 · SHA256SUMS 다시).
- R0 채움 (agy · lab 저장소 · CPU 검사): `python3 tools/wad/gb_rigid_separation.py r0-fill --probe db/raw/…/r0p010 --dir db/inputs/dem_req03_gb_relax_2026_12_08/010_0.25 --ngpu 3` (111 · 110a = 3 · 110b = 4 · 110 은 3 장 · 4 장 둘 다 채움) → 끝 줄 PER_CARD_GB 가 23 GB 넘으면 그 장 수는 못 씀 (110 이 3 장에서 넘으면 4 장 · 4 에서도 넘으면 멈추고 사용자에게) ·
  111 대칭 줄은 '기대 = No symmetry found' (B 결정 거리 1) → 거부되면 멈추고 사용자에게 → 커밋 (agy 브랜치) · 허브 · §6 에 장 수 · 장마다 GB 를 적는다 (메모리 값은 값 규율 밖 — 적어도 된다).

### 3-2. FF 반박 — 2 단계 (agy 지금 · Codex 는 사용자가 말할 때)

- 요청서 `kb/reviews/agy_FF_prompt_dem03_gb_theta_stage2_tools_2026_12_08.md` — **발송 준비 끝** (§4 · §5 = B 결과 · 질문 11 = B 의 결정 거리). 보내는 글 = '---' 아래 영어 부분 (‘이 아래는 보내지 않는다’ 앞까지).
- agy 반박창 (이 실무 세션과 **다른 새 창**) 에 그 영어 글 + 필요하면 파일 (저장소 경로를 주거나 ZIP) → 회신 원문을 `kb/reviews/agy_FF_reply_dem03_gb_stage2_tools_2026_12_<일>.md` 로 (머리에 `요청: kb/reviews/agy_FF_prompt_dem03_gb_theta_stage2_tools_2026_12_08.md` · 판정은 ⚑보조).
- 대조표 `kb/reviews/claude_FF_reconcile_dem03_gb_stage2_tools_2026_12_<일>.md` — agy 가 쓰면 머리에 '⚑ agy 정리 — 일요일 Claude 재검' · 항목마다 일치 / 우리 재현 / 처분 · P0 · P1 은 고칠 때까지 2 단계 잡을 안 낸다 · 엇갈리거나 설계를 바꾸는 칸은 사용자에게 (권고 한 줄).
- Codex: 사용자가 '하라' 고 하면 같은 영어 글 그대로 → `codex_FF_reply_…` → 대조표를 두 곳판으로 다시.
- 생성 파일: `python3 tools/kb_wiki.py reviews --write` · `index` · lint 0.
### 3-3. 2 단계 제출 (FF 처분 뒤 · 010 → 111 → 110)

- 조건: FF 처분 (대조표) 에 P0 · P1 이 없거나 다 고쳐 다시 시험했고 · R0.txt 세 폴더에 장 수 줄이 채워졌고 (§3-1) · 사용자가 '내자' 라고 했을 때. DEM 12-08 조건 *'2 단계를 ibb 에서 돌리면 시작 전에 1저자에게 먼저'* — 블록 첫 줄에 그대로 적는다 (1저자 = 사용자).
- 잡 셋 (한 번에 하나 · qos rtx3090-5 = 5 장인데 잡마다 3–4 장 · DEM 도 같은 계정): `gbrlx010` (010_0.25) → `gbrlx111` (111_0.45) → `gbrlx110` (110_0.47).
  실행기 사용법 (실행기 머리말 그대로): `sbatch -J gbrlx010 --gres=gpu:rtx3090:<N> -c <장마다 4–8 × N> --export=ALL,NGPU=<N>,SRC=<입력 폴더>,REPO=<worktree> tools/wad/run_gb_relax_ibb.sbatch` · N = 그 폴더 R0.txt 의 'NGPU=<N> PER_CARD_GB=…' 줄 (넘음이면 실행기가 RC 5 로 안 띄운다 → 장 수를 사용자에게).
- 블록 꼴 = §3-1 R0 탐침 블록과 같다 (받을 브랜치 = agy/evac-2026-12-09 · 봉인 파일 셋 sha256 = r0-fill 뒤 커밋의 값 · 입력 sha256 · pseudo sha256 · 같은 이름 잡 없음 → sbatch). 가짜 HOME 시험 = `tools/wad/test_r0probe_block.sh` 를 본떠 새 시험 (양성 · 음성 · 변이).
- 판정 기준은 이미 결과 전에 서 있다 (분리 카드 개정 3–5 · θ 카드 개정 1 B R0–R5 · 대조 쌍 ⑨) — JOBID · 시각 · 블록 판을 open_items DEM 03 줄 '⏩' 와 §6 에 적는다.
- 감시: `watch -n 30 'bash $HOME/work/wt_gbsep/tools/electronic/watch_qe_chain_ibb.sh <JOBID>'` (서버매니저 ⑤ 화면 · 이완 줄 · R0 · 쌍극자) — 시간 한도 · 멈춤 뒤 이어 돌리기는 같은 블록에 `RUN_DIR=<옛 폴더>` (실행기 머리말).

### 3-4. 감시 · 회수 · 판독 · DEM 전달

- 끝나면 (감시 '끝' · RC 0) 사용자가 계산 폴더를 회수한다 (tmp_* · *.save 빼고 · 홈 경로 가림 · SHA256SUMS) → `db/raw/dem_req03_gb_relax_<tag>_<JOBID>/` (선례 1 단계 회수 58b53a1c · 58 파일).
- 판독: `python3 tools/wad/gb_rigid_separation.py read --relax …` (B 판 · §2 의 정확한 인자) → 게이트 (R1–R5 · 대조 쌍 ⑨ · R0) → 결과 기록 `db/properties/dem_req03_gb_relax_<tag>_result_<날짜>.json` + CSV (**W 값은 여기에만**) → 허브 새 절 (위치만) → DEM 전달 글 초안 `kb/projects/dem_request03_stage2_result_letter_<날짜>.md` (값은 그 글 안 · 보낼지는 사용자).
- 게이트에 걸리면: R1 은 B 의 다시 돌리기 경로 한 번 (β 0.1 · verified-carry) · R4 넘으면 c 두 점 · 그 밖은 '멈추고 설정 점검' — 카드에 없는 길을 새로 만들지 않는다 (필요하면 결과 전 개정을 사용자에게).
- 판독 도구를 고치면 1 단계 마감을 같은 도구로 다시 재현한다 (CLAUDE.md 코드 규율 '대조 잡').

### 3-5. FG 반박 — θ 개정 2 도구 → θ 잡

- 요청서 FG (⏳ 서브 Claude 가 C 결과 뒤 kb/reviews 에 만든다) → agy 반박창 (Codex 는 사용자가 말할 때 같은 글) → 회신 `kb/reviews/agy_FG_reply_…` (원문 · `요청:` 역링크) → 대조표 `kb/reviews/claude_FG_reconcile_…` (agy 가 쓰면 머리에 '⚑ agy 정리 — 일요일 Claude 재검' ) → 처분.
- θ 잡 순서 (FG 처분 뒤 · ibb 는 2 단계가 먼저 · 장이 빌 때): V1 UMA 단일점 (1 단계 15 기하 · 몇 분) → Σ3 (111) · Σ3 (112) · Σ5 (210) UMA 훑기 (UMA 1 장 · `tools/wad/run_gb_theta_uma_ibb.sbatch`) → V3b DFT SCF 셋 (R0 탐침 → `v3b-prepare --r0_from` → 제출) → V3 DFT 이완 (두 입계 W① · W② · c/2 옮긴 사본) → V2 (2 단계 값이 나온 뒤) → θ 판정 (게이트 다 넘으면 결과 · 아니면 카드 §6 'θ 없음' 마감).
- σ̄ 는 '두 입계 평균' 표지 · W① · W② 는 따로 · 평균 · 작은 값 하나로 안 줄인다 (개정 2 금지 서술).

### 3-6. DEM 에서 글이 오면

- 원문을 허브 새 절에 그대로 (W 값이 있으면 결과 글 파일 끝 절에만 · 허브는 위치만) · 질문이면 회신 초안 → 사용자 승인 뒤 보냄 (보낼지 · 언제는 사용자).
- DEM 트랙 1저자 = 사용자 · DEM 쪽 결정 ('DEM 1저자 결정') 은 허브 §10 처럼 원문 + 우리 처리 한 줄.

## 4. K1 G8 (우주배터리 · 1저자 = 사용자)

- 지금: kgy tmux `k1g8` (12-09 12:56 · 10 점 · 점마다 ≈ 8–15 분) · 감시 `watch -n 30 'bash $HOME/work/k1_wt/tools/doping/watch_force_check.sh $HOME/work/runs/k1_alpha_kgy_2026_12_07/g8_dft; tmux has-session -t k1g8 2>/dev/null && echo tmux k1g8 도는 중 || echo tmux k1g8 끝남; nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader'`.
- 사용자가 '완료 10 / 10 · 문제 0' 을 붙이면: K1 문서 `kb/projects/space_k1_alpha_T_tools_2026_12_01.md` 의 '끝나면' 순서 — `g8-table` → `g8 --choose_M` → `g8-inputs --M 20 또는 40` → 같은 실행기 (끝난 점은 건너뜀) → `g8-table` → `ledger-add --run_id g8_dft --gpu_h <합> --status done` → 큐 (tmux `k1_q`) 다시.
  블록은 kgy · 봉인 worktree `~/work/k1_wt` (`2b87799e` · 새 코드를 받지 않는다 · 지문 넷) · PY = `/home/kgy/apps/miniforge3/envs/uma/bin/python` · 가짜 HOME 시험 (`tools/space/test_k1g8_block.sh` 틀) · 큐 다시 띄우는 줄은 K1 문서 'kgy 봉인 · 첫 잡 블록' 절의 tmux k1_q 줄을 그대로.
- '문제' (미수렴 · ☠) 가 있으면 멈추고 사용자에게 (빼고 판정하지 않는다 · 실행기 · 카드 §8).
- C3 · G7 은 카드에서 어디 쓰이는지 다시 본 뒤 사용자 결정 (대피 카드 §2).

## 5. 그 밖 트랙 — 사용자가 말할 때만

- Li₂S 양극 도핑 (1저자 = 재민): 개정 1 결정 16 권고대로 · 매니페스트 봉인 전 · 기계 칸 30 남음 → gabia 가 12-18 무렵까지 바쁘다 (허브 `kb/projects/li2s_cathode_doping_track_2026_12_08.md`).
- b2o3 (외부 1저자): gabia `bsite_s2` → `b2o3_chain` 이 스스로 이어 간다 · 사용자가 화면을 붙이면 런로그에 적는다.
- W_ad Ag–C|Li U 단계: 12-02 가드 ③ 멈춤 — gabia 가 빈 뒤 그 한 잡만 혼자 (사용자 12-02 '나중에 혼자').
- litdb: lab 블록 (두 편 새 판 크롭 렌더 · 다시 자르기 셋 · 맞는 SI PDF) — 사용자.
- 🔔 우주 사이트 첫 판 장면별 점수 (사용자가 줄 때) · 🔔 lab 옮기기 브랜치 지우기 (사용자 '권고대로' · 원격에 아직 있음): lab 에서 `git -C "$DFT_REPO" push origin --delete transfer/mixer-intro-2026-12-01` (인증 줄 — 뒤에 다른 줄 없이).
- SDCP (닫힘 · 새 판이 오면) · [혁주] (영상 최종 · 올리기는 사용자) · hit GPU (카드 문의 중) — 할 일 없음.

## 6. agy 기록 (agy 가 덧붙인다 — 커밋 · 결정 · 원격 잡 · 시각)

- **12-09 15:00–16:25 KST (agy 세션 시작 · 에이전트 C 재실행 · counts 재검 · FG 작성)**:
  - worktree `~/wt_agy_1209` 생성 (`agy/evac-2026-12-09` ← `origin/claude/evac-2026-12-09` 끝 `01a67b2f2` · 로컬 `friendly` 체크아웃 무변경).
  - 시작 점검: `kb_wiki.py lint` 0 errors · `validate_canonical.py` 결정 245 · 판정 8 · 그래프 ✅ · `convention_check.py` 0 위반.
  - 임시 venv (`/tmp/venv_agy_theta` · Python 3.12 · numpy 2.5.5 · ase 3.30.0 · dftd3 1.7.0) 에서 에이전트 C θ 시험 넷 + B 2 단계 D3 합동 재실행:
    `gb_csl_bicrystal --selftest` **138/138** · `gb_theta_uma --selftest` **184/184** · `test_run_gb_theta_uma_ibb.sh` **93/93** · `watch_gb_theta_uma_ibb.sh --selftest` **68/68** ·
    `gb_rigid_separation --selftest` (D3 포함) **56/56 · 158/158 · 146/146** · `gb_relax_mutations` **36/36** · `test_run_gb_relax_ibb.sh` **126/126** · `watch_qe_chain_ibb.sh` **116/116** · `test_run_gb_sep_ibb.sh` **36/36** · `test_r0probe_block.sh` **15/15**.
  - `gb_csl_bicrystal.py counts` 를 B 판 `gb_rigid_separation.py` (`15b24a97…`) 기준으로 재실행 → `db/raw/dem_req03_gb_theta_checks_2026_12_09_amend2/` 와 `counts_summary.csv` · `counts.csv` · `counts_candidates.csv` **바이트 일치** (`counts.json` 도 `made_at` · `tool_sha256` 빼고 100 % 동일 · Σ3 (111) 425 / 381 / 359 불변).
  - FG 반박 요청서 `kb/reviews/agy_FG_prompt_dem03_gb_theta_amend2_tools_2026_12_09.md` 작성 (발송 준비 끝 · agy 반박창 지금 · Codex 는 사용자가 말할 때 같은 글) · 생성 파일 (`kb/reviews/INDEX.md` · `kb/index.md`) 갱신 · B 결정 거리 1–9 + C 질문 Q1–Q8 권고와 함께 사용자 질문 대기 · §3-1 R0 탐침 블록 전달 준비 끝. 커밋 `3d3d2b169`.
- **12-09 16:31 KST (사용자 지시 — FF · FG 반박은 agy 반박창 생략 · Codex 대기 누적)**:
  - 원래 agy 반박 창에서 실무를 진행 중이므로, FF (`kb/reviews/agy_FF_prompt_dem03_gb_theta_stage2_tools_2026_12_08.md`) · FG (`kb/reviews/agy_FG_prompt_dem03_gb_theta_amend2_tools_2026_12_09.md`) 는 agy 반박창에 보내지 않고 **Codex 반박 대기 목록에 누적**해 두었다가 사용자가 Codex 를 열 때 보낸다 (기존 FE `kb/reviews/agy_FE_prompt_li2s_cathode_doping_card_2026_12_08.md` 도 Codex 대기 누적). 매 답 끝 꼬리에 Codex 반박 누적 목록 + 일요일 Claude 반입 / 인계 ZIP 누적 목록을 함께 유지한다.
- **12-09 16:30 KST (원격 잡 · ibb R0 탐침 넷 제출 확인 — 사용자 watch 출력)**:
  - `r0p010` **JOBID `401922`** (3 장 · `gpu03` · `RUNNING` 1:04 · `01_gb_relax[탐침]` 60/360 s · E_pw 12.44 GB/장 · 실측 13.0 / 24 GB/장 · SCF 반복 1 · `No symmetry found` · `02_open_relax[대기]`)
  - `r0p111` **JOBID `401923`** (3 장 · `PENDING QOSMaxGRESPerUser`) · `r0p110a` **JOBID `401924`** (3 장 · `PENDING`) · `r0p110b` **JOBID `401925`** (4 장 · `PENDING`).
  - `kb/open_items.md` DEM 03 줄에 JOBID 넷 · 시각 기록. 커밋 `6e8571e5f`.
- **12-09 16:32–16:46 KST (사용자 비준 *'위에 권고안은 다 권고대로'* — 분리 개정 6 · θ 개정 3 · 코드 반영 · 전수 변이 · 1 단계 대조 잡)**:
  - 결정 원장 `db/governance/decisions.json` +2 (거버넌스 결정 247 · `validate_canonical` ✅):
    · `D-2026-12-09-dem-req03-gb-sep-amend6-b-decisions` (active · 분리 카드 키 `⏩_개정_6_2026_12_09_결과_전` · B 1–9 권고대로 + FF/FG Codex 대기 누적 중 R0·`r0-fill` 뒤 2 단계 본 잡 바로 제출)
    · `D-2026-12-09-dem-req03-gb-theta-uma-amend3-c-decisions` (active · θ 카드 키 `⏩_개정_3_2026_12_09_결과_전` · C Q1–Q8 + 입계 번호 ① 가운데 / ② 경계 통일 · Q7 `v3_input_check` 걸림 시 다음 통과 상태로 넘김)
  - 코드 반영 및 검증:
    · `tools/wad/gb_rigid_separation.py` (`24c53715…`) · `tools/wad/gb_relax_mutations.py` (`5339e9d7…`): B #4 (`r4_flagged` → `dem_input` = `W_sep_relax_cscan`) · B #9 (`prepare_relax` `_empty_out(out)` 거부) 구현 · selftest **56/56 · 158/158 · 152/152** · 변이 도구 **36/36** · **전수 변이 py 778/795 빨강** (신규 변이 11 건 전원 빨강 · 기존 초록 17 건 불변) · **1 단계 마감 재현 (대조 잡)** `db/raw/dem_req03_gb_sep_010_398866/` 점/요약 CSV **바이트 0 차** · `db/inputs/dem_req03_gb_relax_2026_12_08/` 봉인 해시 3 폴더 전부 불변.
    · `tools/wad/gb_theta_uma.py` (`b9a07dce…`): C Q7 (`pick_open` + `sweep` `v3_input_check` 건너뛰기 · `skipped_v3_check` 기록) 구현 · selftest **187/187** · **전수 변이 96/96 빨강** (`m94–m96` 포함).
  - 허브 `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` §17 · `kb/open_items.md` DEM 03 줄 · FG 요청서 도구 해시 갱신 완료. 다음 = R0 탐침 `401922–401925` 회수 → `r0-fill` → 2 단계 본 잡 제출. 커밋 `7491dc21d`.
- **12-09 17:31 KST (원격 실측 둘 · K1 G8 표/M 고르기 블록 + DEM 03 R0 탐침 4잡 회수 블록 시험)**:
  - **K1 G8 (`kgy` · 17:31:12 KST):** 탐침 10/10 완료 (`진행 0 · 문제 0` · 16–18 SCF 반복 · 점당 평균 31분 · `tmux k1g8` 끝남 · GPU 3,903 / 24,576 MiB). CPU 검사 블록 (`g8-table` → `g8 --choose_M` · `g8_grid` `enough` · 탐침 `PWSCF WALL` GPU-h 합계 · 원시 값 미노출) 을 K1 문서 끝 절에 추가하고 가짜 HOME 시험 `tools/space/test_k1g8_choose_block.sh` (**28/28 · 변이 11/11 빨강**) 통과.
  - **DEM 03 ibb R0 탐침 (`401922–401925` · 17:31:16–17 KST):** `401922` (`010_0.25` 3장 · **통과 16.94 GB/장** · 732 s) · `401923` (`111_0.45` 3장 · **통과 16.62 GB/장** · 1,464 s) · `401924` (`110_0.47` 3장 · **넘음 25.78 GB/장** · 1,465 s · 3장 거부) · `401925` (`110_0.47` 4장 · `PENDING Resources`). 4잡 회수 블록 (`agy/evac-2026-12-09` · 홈 경로 가림 · 누출/에너지 0 · `RAW_SHA256SUMS` · 마지막 줄 `git push`) 을 허브 §18 에 추가하고 가짜 HOME 시험 `tools/wad/test_r0probe_fetch_block.sh` (**23/23 · 실제 `r0-fill` 4/4 호환 포함 · 변이 11/11 빨강**) 통과.
  - 다음: ① 사용자가 kgy 에서 K1 `g8-table` · `g8 --choose_M` 블록 실행 → `M` (20/40) 회신 시 본 런 블록 전달 ② ibb `401925` 완료 시 §18 회수 블록 실행 → fetch → `r0-fill` → 2 단계 본 잡 (`gbrlx010 → 111 → 110`) 제출. 커밋 `cf2cdd762`.
- **12-09 17:45 KST (K1 G8 `M = 20` 확정 · 본 런 블록 시험 · ibb `401925` 큐 대기 확인)**:
  - **K1 G8 (`kgy` · 사용자 실행):** `plan check` 통과 (`9e32fdda404b64e5…` · 결정 5 건) · `g8-table` 10 행 (`253.15 K` 5 · `333.15 K` 5) · **`g8 --choose_M` = `M = 20 (개정 2 Q3)`** (`tau_V` 0.052/0.067 ps · 간격 5.0 ps · 격자 `20/20` `enough=True` · 탐침 겹침 `5/5`) · 탐침 `PWSCF WALL` 합 **4.53 GPU-h** (점당 평균 27.2 분) → 본 런 추가 30 점 (전체 40 점 · 어림 ≈ 13.6 h). `M=20` 본 런 블록 (`g8-inputs --M 20` · 탐침 10점 무변경 검증 · `DRY_RUN=1` 10 건너뜀 / 30 대기 · `tmux k1g8`) 을 K1 문서 끝 절에 추가하고 가짜 HOME 시험 `tools/space/test_k1g8_m20_block.sh` (**41/41 · 변이 13/13 빨강**) 통과.
  - **DEM 03 ibb (`401925`):** §18 회수 블록 ① 가드가 `401925` 큐 잔존을 정상 차단 (push 안 함 · `401925` 완료 뒤 재실행 대기). 커밋 `3a5e6c812`.
- **12-09 19:38 KST (K1 G8 `M=20` 본 런 띄움 · ibb 큐 빔 확인)**:
  - **K1 G8 (`kgy` · 19:38 KST):** `M=20` 본 런 블록 ①–⑤ 전부 통과 (`GPU 3,967 / 24,576 MiB` · 40점 생성 · 기존 10점 무변경 · `DRY_RUN` `key 070d5476` 건너뜀 10 / 대기 30 · `tmux k1g8` 시작 · `k1g8_T253.15_s102500` 진행 · `완료 10 / 40 · 진행 1 · 문제 0` · 예상 완료 ≈ 12-10 09:15 KST).
  - **DEM 03 (`ibb` · 19:38:25 KST):** `squeue` 완전 빔 (`401925` 포함 R0 탐침 4잡 큐 종료 · DEM `w1e_stage0` `400644` COMPLETED). §18 4잡 회수 블록 즉시 실행 안내. 커밋 `8d6073cfa`.
- **12-09 19:51 KST (DEM 03 R0 탐침 4잡 회수 반입 `0f4b7b197` · `r0-fill` 4/4 · 2단계 첫 잡 `gbrlx010` 블록 시험)**:
  - ibb 회수 커밋 `0f4b7b197` pull (`db/raw/dem_req03_gb_relax_r0probe_2026_12_09/` · 46 파일 · `RAW_SHA256SUMS` 4/4 일치).
  - `gb_rigid_separation.py r0-fill` 4/4 완료 (`010_0.25` 3장 **16.94 GB/장** 통과 · `111_0.45` 3장 **16.62 GB/장** 통과 + **111 대칭 점검 4/4 통과** `expected 1 == found 1` · `110_0.47` 3장 25.78 GB 넘음 기록 / **4장 19.76 GB/장 통과** · 새 봉인 `SHA256SUMS` sha256 `efee2118…` / `42f4aa1e…` / `8a90c717…`). 회귀 `gb_rigid_separation --selftest` 56/158/152 · `test_run_gb_relax_ibb.sh` 126/126.
  - 2단계 첫 잡 제출 블록 (`gbrlx010` · `010_0.25` · 3장 · CPU 12 · `PROBE=0` · 6일 한도 · DEM 12-08 1저자 통지 조건 명시) 을 허브 §19 에 추가하고 가짜 HOME 시험 `tools/wad/test_stage2_gbrlx010_block.sh` (**20/20 · 변이 7/7 빨강**) 통과. 커밋 `719df9dfb`.
- **12-09 19:55 KST (원격 잡 · DEM 03 2단계 첫 잡 `gbrlx010` RUNNING 확인 — 사용자 watch)**:
  - `gbrlx010` **JOBID `402147`** (`010_0.25` · RTX 3090 3장 · `gpu03` · `RUNNING` 0:04 / 6-00:00:00 · 폴더 `~/work/ibb_jobs/gbrlx010_402147` · `R0 NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과` · `01_gb_relax → 02_open_relax`).
- **12-10 09:17–09:31 KST (원격 3대 watch 실측 · K1 G8 40/40 완료 · 블록 ① 재개 블록 시험 · ibb/gabia 진행)**:
  - **K1 G8 (`kgy` · 09:17:07 KST):** `M=20` 본 런 **`완료 40 / 40 · 진행 0 · 문제 0`** (40점 모두 16–18회 SCF 수렴 · 30점 평균 26분 · `tmux k1g8 끝남` · GPU `3,853 / 24,576 MiB`). K1 문서 끝 절에 40점 완료 · `g8-table` · `ledger-add g8_dft` · `c2-volume --apply` · `tmux k1_q --k1_block 1` (최소판 남은 6런 `C1` 둘 + `C2` 넷 · ② `C3` 1,404 원자 `turbo` 98 % 앞에서 자동 멈춤) 블록을 추가하고 가짜 HOME 시험 `tools/space/test_k1g8_finish_block.sh` (**22/22 · 변이 18/18 빨강**) 통과.
  - **DEM 03 (`ibb` · `gbrlx010` JOBID `402147` · 09:17:07 → 09:31:12 KST):** `RUNNING` 경과 `13:35:54 / 6-00:00:00` (`gpu03`) · `01_gb_relax` BFGS 24 → 25 스텝 (SCF 25 → 26 · 최대 성분 힘 `0.0226` → `0.0252` ≤ 문턱 `0.0257 eV/Å` · `|ΔE| ≈ 6.4e-5 Ry` vs `etot_conv_thr 1e-5 Ry` 막바지) · GPU 최대 `17.7 / 24 GB` (R0 문턱 23 GB 안) · `02_open_relax` 대기.
  - **b2o3 (`gabia` · 09:16:53 KST):** `bsite_s2` `r2_BMLi_01_OB` BFGS 79 · SCF 4988 · 수렴 0 (`36,670 MiB · 100 %`) · `b2o3_chain` 대기 중 (`db/properties/b2o3_site_dft_runlog_2026_11_23.json` 에 진행 기록 덧붙임).
- **12-10 09:44 KST (원격 잡 · kgy K1 G8 40점 표/장부/C2 부피/큐 블록 ① 재개 확인 — 사용자 출력)**:
  - 블록 ①–⑤ 무오류 통과: `g8-table` 40행 (`253.15K=20 · 333.15K=20`) · `PWSCF WALL 합 = 17.979 GPU-h` (40/40 · 점당 27.0분) · `ledger-add g8_dft` (`done` · 누적 **71.27 / 450.0 GPU-h** · 장부 31행) · `c2-volume --apply` (`결정 6 건` · 마지막 `c2_volume_A3`) · `UMA 환경 지문` 일치 (`3ab6f56c7ab07df2…`) · `tmux k1_q` (`--k1_block 1` · `queue_4_b1.log`) 기동.
  - 첫 화면 (09:44:09 KST): `G8 DFT [끝] · C1 0/2 [진행] · C2 0/4` · 지금 `c1_c1_T293.15_P+0.20 · md` · GPU `4.2 / 24 GB` · 남은 6런 (1,080 ps · 주 런 실측 ≈ 75–80 ps/h 기준 어림 ≈ 13–15 h · 예상 완료 12-10 23시–12-11 01시 KST · ② `C3` 앞 자동 정지).
- **12-11 07:19 KST (원격 잡 · kgy K1 블록 ① 최소판 34/34 전체 완료 확인 — 사용자 watch)**:
  - `tmux k1_q` 정상 종료 (`로그 마지막: [K1] 봉인 순서 끝 (이 블록)` · 블록 ② `main_c3_T233.15` 앞에서 자동 정지 · GPU `3.8 / 24 GB`).
  - 단계 ① 전원 완료: `G1 EOS [끝] · G9 포논 [끝] · G-mode NVT 3/3 · 담금질 3/3 · 파일럿 [끝] · G-mode 판독 [끝] · 주 15/15 · G8 UMA 2/2 · G8 DFT [끝] · C1 2/2 · C2 4/4` (결측 0 · `results_seen = false` 유지 — 판독 한 번 규칙).
  - 누적 비용 **`87.57 / 450.0 GPU-h`** (장부 39행 · `C1+C2` 6런 몫 `16.30 GPU-h`). 사용자께 블록 ② 및 `C3 · G7` (1,404원자 `turbo` 98% ⚠) 갈래 (가/나/다 · 권고 (가)) 질문.
- **12-11 07:38 KST (사용자 결정 *'ㅇㅇ 가 권고대로 하자'* — K1 블록 ② + `C3 · G7` 봉인 판 그대로 실행 · 블록 시험)**:
  - 1저자(사용자)가 (가) 권고 채택: 봉인 판 `2b87799e` 그대로 `--k1_block 2` 14런(`바깥 6 · C3 담금질+2 · C4 · C5 · C6 담금질+2`, 어림 ≈ 60–75 GPU-h → 전체 누적 ≈ 150–165 / 450 GPU-h) 실행 (`results_seen = false` 유지 · 실제 `C3` OOM 시에만 대안 개정).
  - K1 문서 끝 절에 블록 ② 실행 블록 추가 + 가짜 HOME 시험 `tools/space/test_k1_block2_block.sh` (**16/16 · 변이 14/14 빨강**) 통과.
- **12-11 07:57 KST (원격 잡 · kgy K1 블록 ② 기동 확인 — 사용자 watch)**:
  - `tmux k1_q` (`--k1_block 2` · `queue_5_b2.log`) 정상 기동: `② 바깥 0/6 [진행]` · 지금 `main_c3_T233.15 · md · t 2.3 ps · eq · T 235 K` · 누적 `87.57 / 450.0 GPU-h` · GPU `15.4 / 24 GB` (바깥 6런 ≈ 18 h → `C3` 12-12 새벽 진입 예상 · 전체 블록 ② ≈ 60–75 h).

- **12-11 09:20 KST (`W_ad a5` 최종 반송 반입 · 공식 G5 재집계 · DEM 회신 10 초안 갱신 — 사용자 승인 *'ㄱㄱ'*)**:
  - 원자료 반입: `db/raw/wad_a5_vasp_2026_11_20/final_return_2026_12_10/` (`SHA256SUMS` 6/6 OK · 업로드 zip `wad_a5_return_2026-12-10.zip` sha256 `0e0f386b5c89c881…` · `a5_return.tgz` `fb0c4f8d…` · 금지 파일/개인 경로 누출 0).
  - 봉인 검사 (`build_a5_vasp_package.py --check` · 도구 `6482901e…` · MANIFEST `01e39753…` · 등록부 `999aa2da…`): **rc 0 · OK (`c1` 주 기준 수렴)** (`W0_WAVECAR=none` → `A5f` 227 스텝 OK → `c1` 122 스텝 · `MAXMIX 200` · `history_max 120` · 시작점 `A5` WAVECAR `2d3097d1…` 재시작 일치 · `c2 MISSING` · 총 34.4 / 180 h · VASP·POTCAR 5종 등록부 일치 · 위반/고장 0 · `a5_result_2026_12_11.json` `9731ae00…`).
  - 판독 도구 재현 + 공식 G5 재집계 1회: 현재 `build_v5_vasp_package.py` (`90065ed5…`) 로 11-20 `a4` 집계 바이트 일치 확인(`rc 3`) 뒤 `--a5_result` 반영 재집계 → `db/raw/wad_aprime_v5_vasp_2026_09_27/g5_collect_2026_12_11_a5/` (`SHA256SUMS` 3/3 OK · `collect_G5_2026_12_11_a5.json` `5f2042d4…` · **rc 0 · 18/18 완료 · G3 PASS · G4 PASS (`e70` `a5_c1` primary) · G5 PASS · `usage_eligible true`** · 필수 라벨 `G5 원시 결과를 본 뒤 정한 재시도 (개정 5 · 1저자 결정)` · 기존 11-20 기록 무변경 보존 · W·Δ 값은 원자료 폴더에만).
  - 기록·초안 갱신: `db/properties/wad_aprime_v5_vasp_result_2026_10_15.json` (`⏩_3단계_a5_반송_G5_재집계_2026_12_11`) · `db/properties/wad_a5_vasp_handoff_2026_11_24.json` (`✅_반송_검사_G5_재집계_2026_12_11`) · `db/properties/wad_a5_build_log_2026_11_20.json` (`⑳_반송_검사_G5_재집계_2026_12_11`) · `kb/projects/wad_dem_reply_draft_2026_09_23.md` (`§회신 10` 갱신) · **발송본 `kb/projects/wad_dem_reply_10_send_2026_12_11.md`** (사용자 12-11 발송 지시 · DEM 10차 회신 수령·원문 반입 시 함께 일요일 Claude 인계) · `kb/open_items.md`.

- **12-11 13:20 KST (`W_ad` DEM 10차 회신 수령 · 원문 반입 · 교환 마감)**:
  - `kb/projects/wad_dem_reply_10_send_2026_12_11.md` (발송본 · 저장소/브랜치 위치 명시 `364e355ca`) 발송 완료 후 DEM 10차 회신 수령 → 원문 그대로 `kb/projects/wad_dem_reply_draft_2026_09_23.md` (`## DEM 10차 회신` · `### 우리 읽기`) 에 반입.
  - 수용 확인: `LPSCl|흑연` · `LPSCl|Ag` (개정 5 재시도 필수 라벨 셋 포함) · `Ag–C` 정정 두 문장 · 정보 2건(크기 효과 · C–C 두 방법 차) 금지 규약 전원 수용 · DEM 검산(`wad_a5_return_2026-12-10.zip` `0e0f386b…` · `a5_return.tgz` `fb0c4f8d…`) 우리 보관본과 완전 일치 · **SE 쌍 보류(H) 유지 (`D10-1`) · 추가 DFT 요청 없음**.
  - 메모(추가 회신 불필요): DEM 10차 §4 가 회신 4 §3 을 요약할 때 '계면 쪽 최종 기하 상이' 문구가 줄어들어 있음 → 향후 보류(H) 해제 시 확인하는 메모를 `우리 읽기` 에 기록.

- **12-11 13:45 KST (`FE` Codex 독립 회신 수령 · 반례 12/12 재현 · 두 곳 처분표 작성)**:
  - 원문 반입: `kb/reviews/codex_FE_reply_li2s_cathode_doping_card_2026_12_11.md` (기준 `9679adb0f` · 눈가림 독립 · **NO-GO**) + 증거 `kb/reviews/codex_FE_evidence_2026_12_11/` (`SHA256SUMS` 4/4 OK · 소스 8건 SHA-256 일치 · `review_probes.py` 12/12 우리 환경 `/tmp/venv_agy_theta` 100% 재현 일치).
  - 두 곳 처분표: `kb/reviews/claude_FE_reconcile_li2s_cathode_doping_card_2026_12_11.md` (`⚑ agy 정리 — 일요일 Claude 재검`) — P0 4건 (`G0` 표본/단위 · 봉인↔비준/`b0-fit` · 호스트 안티사이트/중복 궤도/NEB 영상/QE 조성 · 미완결 QE 출력) + P1 2건 (3³→4³ 이식 비불변·G4 먼 KRA 생략 · 미승인 stage2 출력) + 결과 전 문구 3건 (Q4 제한상 E1 · Q6 Zr 근접 자리 · Q7 PBE 전용) 정리 · `kb/open_items.md` · `kb/reviews/INDEX.md` 갱신 (코드 수정 전 · 생산 계산 0건 · `FF`/`FG` Codex 회신 대기 중).

- **12-11 13:57 KST (`FF` Codex 독립 회신 수령 · 반례 8/8 + R0 4/4 재현 · 처분표 작성)**:
  - 원문 반입: `kb/reviews/codex_FF_reply_dem03_gb_stage2_tools_2026_12_11.md` (기준 `9679adb0f` · 독립 · **NO-GO**) + 증거 `kb/reviews/codex_FF_evidence_2026_12_11/` (`SHA256SUMS` 2/2 OK · 소스 5건 SHA-256 일치 · `ff_checks.py` 반례 8/8 + R0 원기록 4/4 100% 재현).
  - 처분표: `kb/reviews/claude_FF_reconcile_dem03_gb_stage2_tools_2026_12_11.md` (`⚑ agy 정리 — 일요일 Claude 재검`) — P0 5건(외삽/미결 DEM `yes`·낡은 CSV · 마지막 힘 블록 폴백 · 실패 재개 승격/`c±` 교환 · R0 STEP 초과/0표본/watcher · `squeue` 오류/`RUN_DIR=$SRC`/환경 상속) + P1 1건(형제 재시도 중복·후기 손상 오분류). **가동 중 `gbrlx010` (`402147`) 중단 근거 없음 · R0 네 탐침 재사용 가능** · `111`/`110` 제출·재개·DEM 전달은 수정 뒤 · `FG` 회신 수령 직후 FE·FF·FG 병렬 수정 착수.

- **12-11 14:09 KST (`FG` Codex 독립 회신 수령 · 3/3 반례 + 12/12 해시 + CSV 바이트 재현 · 처분표 작성)**:
  - 원문 반입: `kb/reviews/codex_FG_reply_dem03_gb_theta_amend2_tools_2026_12_11.md` (기준 `9679adb0f` · 독립 · **NO-GO**) + 증거 `kb/reviews/codex_FG_evidence_2026_12_11/` (`SHA256SUMS` 3/3 OK · `checked_sha256` 12/12 일치 · `recount_summary.csv` 바이트 일치 · `fg_coupling.py` 3/3 재현).
  - 처분표: `kb/reviews/claude_FG_reconcile_dem03_gb_theta_amend2_tools_2026_12_11.md` (`⚑ agy 정리 — 일요일 Claude 재검`) — Q1/Q3/Q4/Q6/Q8/Q9 P0 + Q10 V1 17개 입력/단일 체크포인트 SHA 정리. FE·FF·FG 3건 회신 완료 → 사용자 지시대로 3갈래 병렬 수정 착수.

- **12-11 15:08 KST (`FE` · `FF` · `FG` 3건 병렬 코드 수정 완료 · 본 worktree 합동 교차 검증 통과 · 임시 worktree 정리)**:
  - **FE (`1121cebc5` · 4파일)**: `li2s_screen.py` (`5660c2d9…`) · `li2s_orbits.py` (`9a574b81…`) · `li2s_doping_mutations.py` (`c63a6b3f…`) · `build_neb_inputs.py` (`3831bc0d…`). `tools/sei/extract_gap.py` 는 `b2o3` 개정 7 `FP_LIST` 고정 SHA(`30d0933b…`) 원본 보존(P0-4 엄격 PWSCF 띠틈·계보 검증을 `li2s_screen.py` 안으로 배치). 검증: `orbits 40/40 · screen 111/111 · dissolution 34/34 · neb 133/133 · b2o3_bo_dft_es 45/45 · mutations 197/197 빨강 · Codex 반례 12/12 차단`.
  - **FF (`c3e6c5e41` · 8파일)**: `gb_rigid_separation.py` (`8bee0966…`) · `gb_relax_mutations.py` (`33f96f39…`) · `run_gb_relax_ibb.sbatch` (`a90899a8…`) · `test_run_gb_relax_ibb.sh` (`1e97020b…`) · `watch_qe_chain_ibb.sh` (`a970879e…`) · `test_r0probe_block.sh` (`860c80bc…`) · `test_stage2_gbrlx010_block.sh` (`c49a38e0…`) · `dem_request03_lpscl_gb_2026_12_07.md` (§16/§19 제출 블록 `squeue` 및 `--export=NONE` 보강). 검증: `56/56 · 164/164 · 177/177 · 36/36 · 144/144 · 130/130 · 36/36 · 블록 17/17(6/6)·22/22(8/8) · FF 변이 40/40(32/32 신규) 빨강 · 1단계 마감 010 바이트 일치 · R0 4건 유효 · Codex 반례 8/8 차단` (`402147` 무변경).
  - **FG (`0a61de4d2` · 5파일)**: `gb_csl_bicrystal.py` (`2f385d53…`) · `gb_theta_uma.py` (`9ccac479…`) · `run_gb_theta_uma_ibb.sbatch` (`ce733b74…`) · `test_run_gb_theta_uma_ibb.sh` (`484d3e82…`) · `watch_gb_theta_uma_ibb.sh` (`45122acf…`). 검증(FF 수정본 `gb_rigid_separation.py` 합동): `140/140(39/39) · 232/232(119/119) · 102/102(21/21) · 93/93(20/20) · counts CSV 3/3 바이트 일치 · Codex 결합 반례 3/3 차단`.
  - 처분표 3건(`claude_{FE,FF,FG}_reconcile_…`) · `kb/open_items.md` · `kb/index.md` · `kb/reviews/INDEX.md` 갱신 · 임시 worktree 3곳 삭제 완료 · `lint 0 · validate ✅ · convention 0` 통과.

- **12-11 15:30 KST (사용자 비준 *'ㄱㄱ'* · FE/FF/FG 결과 전 문구 정리 `07ba98dae` + 좁은 Codex 재확인 프롬프트 `FH` · `FI` · `FJ` 작성)**:
  - 코드·카드 기준 커밋 **`07ba98dae`**: 3개 카드(`li2s_cathode_doping_screen_estimand_2026_12_08.json` · `dem_req03_lpscl_gb_separation_estimand_2026_12_07.json` · `dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json`)에 `⏩_문구_정리_2026_12_11_결과_전` 추가(추가 계산 0건), 미봉인 `li2s` `manifest.json` `card.sha256` 동기화, `li2s_screen.py` `gate_g1` 에 Q6(Zr 8c/4b 에너지 근접 `< 0.10 eV/cell` + E4 상반 → `user_decision`) 코드 결속 (`li2s_screen` 112/112 · `li2s_doping_mutations` 198/198 빨강 · `gb_rigid_separation` 56/164/177 · `gb_theta_uma` 232/232 · `validate_canonical` ✅).
  - 병렬 Codex 좁은 재확인 프롬프트 3건 작성 (`CODE_COMMIT=07ba98dae` 기준):
    - **`FH`** (FE-r2): `kb/reviews/codex_FH_prompt_li2s_cathode_doping_r2_2026_12_11.md`
    - **`FI`** (FF-r2): `kb/reviews/codex_FI_prompt_dem03_gb_stage2_tools_r2_2026_12_11.md`
    - **`FJ`** (FG-r2 · V1 단독 GO 우선 분리 판정): `kb/reviews/codex_FJ_prompt_dem03_gb_theta_amend2_tools_r2_2026_12_11.md`
  - `kb/open_items.md` · `kb/reviews/INDEX.md` · `kb/index.md` 갱신 · `lint 0 · validate ✅ · convention 0` 통과.

- **12-11 15:56 KST (`FH` Codex 2차 재확인 회신 수령 · 반례 5스크립트 100% 바이트 재현 · 처분표 작성)**:
  - 원문: `kb/reviews/codex_FH_reply_li2s_cathode_doping_r2_2026_12_11.md` (`07ba98dae` / `c82d967d3` · **NO-GO**: 30칸 수집·입력 GO, 봉인·Stage 0 보류) · 증거 `kb/reviews/codex_FH_evidence_2026_12_11/` (`SHA256SUMS` 13/13 OK · ZIP `eb0a9e18bf903020…` · 8/8 파일 SHA 일치 · 5/5 반례 스크립트 JSON 바이트 일치 재현) · 처분표 `kb/reviews/claude_FH_reconcile_li2s_cathode_doping_r2_2026_12_11.md` (`⚑ agy 정리`).
  - 원래 FE 반례 12/12 전부 해소 및 `tools/sei/extract_gap.py` (`30d0933b…`) 원본 보존 확인. 신규 지적 P0 4건(`B₀` 재적합 대조 · G0 힘 원자수/단위 · QE 7.4.1 `verbosity='high'` 2중 k표/k경로 · 구조표 필수/`bfgs failed`) + P1 3건(Q6 G0 직접 소비 · 타 트랙 결정 ID/부분 G4/G3 누락 · 예상 ID 필수) + P2 1건(카드 §2 `+U` 문장 폐기 표지) 정리 완료 · `FI`/`FJ` 회신 대기 중.

- **12-11 16:04 KST (`FJ` Codex 2차 재확인 회신 수령 · 반례 5스크립트 독립 재현 일치 · 처분표 작성)**:
  - 원문: `kb/reviews/codex_FJ_reply_dem03_gb_theta_amend2_tools_r2_2026_12_11.md` (`07ba98dae` / `c82d967d3` · **V1 단독 NO-GO / 전체 sweep+V3b+watcher NO-GO**) · 증거 `kb/reviews/codex_FJ_evidence_2026_12_11/` (`SHA256SUMS` 17/17 OK · ZIP `32bb4bf5c000cfef…` · 5/5 반례 스크립트 재현 일치) · 처분표 `kb/reviews/claude_FJ_reconcile_dem03_gb_theta_amend2_tools_r2_2026_12_11.md` (`⚑ agy 정리`).
  - 원래 FG 핵심 결합 반례(R0 3장 초과·V3b 출력 교환·평행이동·두꺼운 셀 V3)는 해제됐으나 신규 P0 3건(V1 미사용 캐시 체크포인트 · 실제 `build` 5면 `dipole_ok` 타입→`preflight` rc 2 · V3b 러너 실패/영수증 미검증) + P1 5건(V1 `--v1_src`/점별 SHA · 재개 캐시 `rigid.jsonl`/이완 쌍 · 후보 소실/`separable` · `PSEUDO_SHA256` 봉인 누락 · 감시기 보류 두꺼운 셀 오표시) + P2 3건 정리 완료 · `FI` 회신 대기 중.

- **12-11 16:10 KST (`FI` Codex 2차 재확인 회신 수령 · 처분표 작성 · `FH`/`FI`/`FJ` 3건 병렬 수정 + 체크포인트 번들 착수)**:
  - 원문: `kb/reviews/codex_FI_reply_dem03_gb_stage2_tools_r2_2026_12_11.md` (`07ba98dae` / `c82d967d3` · **010 공식 판독 NO-GO / 111·110 제출 NO-GO · Q2 R0 42/42 및 1단계 010 바이트 일치 통과**) · 증거 `kb/reviews/codex_FI_evidence_2026_12_11/` (`SHA256SUMS` 14/14 OK · ZIP `49f8407b87bfe21e…`) · 처분표 `kb/reviews/claude_FI_reconcile_dem03_gb_stage2_tools_r2_2026_12_11.md` (`⚑ agy 정리`).
  - 사용자 지시(*'같이 하돼 지금 토큰 2% 남아서 중간중간하면서 안 끊기게 bundle 등 잘 남겨두면서 해봐'*): `FH` · `FI` · `FJ` 3건 병렬 수정 진행 + 커밋마다 `origin/agy/evac-2026-12-09` 즉시 push 및 로컬 `git bundle` 체크포인트 갱신.

- **12-11 16:29 KST (`429` 쿼터 소진 대응 — R2 병렬 수정 WIP 3건 구출 · 원격 패치 보관 · 휴대용 번들/ZIP 마감)**:
  - 병렬 R2 수정 워커 3곳(`/tmp/wt_r2_fh` · `/tmp/wt_r2_fi` · `/tmp/wt_r2_fj`)이 12–15분 작업 후 `429 RESOURCE_EXHAUSTED` 로 중단됨. 작성된 코드 전원 손실 없이 로컬 WIP 브랜치(`e4efca297` · `dba508ce1` · `74ee76154`) 및 원격 패치 폴더 `r2_wip_patches_2026_12_11/ (커밋 `1e9e7f277` 보존 · 12-13 삭제)` (`fh`/`fi`/`fj_wip_from_0ac182579.patch` + `README.md`) 에 구출·push 완료 (`tools/` 는 `0ac182579` 검증 통과 상태 그대로 유지).
  - FH WIP 는 P0 4건 전부 구현·자가시험 통과(`li2s_screen` 112/112 · `build_neb_inputs` 136/136), FI WIP 는 `gb_rigid_separation.py` +508줄, FJ WIP 는 V1 P0-1 체크포인트 결속 및 `RUN_DIR==JOBDIR` 표지 보존까지 완료됨 — 상세 남은 목록은 `r2_wip_patches_2026_12_11/README.md (커밋 `1e9e7f277` 보존 · 12-13 병합 완료로 삭제)` 참조.

- **12-13 10:51–11:00 KST (원격 3대 watch 실측 갱신 — 일요일 재개)**:
  - **`kgy` (12-13 10:51 KST):** `K1 α(T)` 블록 ② `tmux k1_q` **RUNNING · 12/14 완료** (`바깥 6/6 · C3 담금질 · C3 2/2 · C4 · C5 · C6 담금질` 완료 · 현재 **`C6 0/2`**, `c6_c6_T253.15` `prod 113.8 ps` · `T 248 K` · GPU `19.0/24 GB` · 누적 **`137.20 / 450 GPU-h`** · 장부 53행).
  - **`gabia` (12-13 10:52 & 11:00 KST):** `bsite_s2` **RUNNING** (`Li₂S` + `Li₃PS₄` 3다형 완료 · **`r1_BMP_04_OB`** BFGS 124 수렴 1 · **`r2_BMLi_01_OB`** BFGS 132 수렴 1 12-12 18:56 완료 · **`r3_BMP_00_OB`** BFGS 12 · SCF 745 진행 중 · `36,248 MiB · 100%` · `b2o3_chain` 대기). 사용자 요청으로 `r1`/`r2` 읽기 전용 잠정 중간 확인 수행 (`r1` `P=-0.41`, `r2` `P=-0.54 GPa` 모두 `|P| ≤ 2 GPa` · 잠정 `D=+0.0152 eV/B`, 압력 어림 `+0.0197~+0.0468 eV/B` — `±0.10 eV/B` 문턱 안 · `r3` 결과로 최종 판정 · 추후 2단계 `b2o3_site_dft.py read_relax` 도구 구축 시 이 12-13 중간 열람 사실 투명 기록 필요).
  - **`ibb` (12-13 10:58 KST):** `gbrlx010` **JOBID `402147` RUNNING** (`3-15:02:50 / 6-00:00:00` · `gpu03` · **`01_gb_relax` 수렴 완료** · **`02_open_relax` BFGS 4 · SCF 5** · `dipfield` 가동 · GPU 최대 `21.5 / 24 GB` ≤ 23 GB R0 문턱 · 3/5장 사용 중 · CPU `404755` 완료/퇴장).
- **12-13 11:55 KST (`FH` · `FI` · `FJ` R2 병렬 수정 완료 · FI+FJ 합동 교차 검증 통과 · WIP 패치 정리 · 3차 Codex 병렬 프롬프트 `FK` · `FL` · `FM` 작성)**:
  - **FH (`ca18bd181` · 5파일)**: `li2s_screen.py` · `li2s_doping_mutations.py` · `build_neb_inputs.py` · 카드 · `manifest.json` (`extract_gap.py` `30d0933b…` 원본 보존) · selftest 40/120/34/137/45/18 · FH 변이 42/42 빨강 · FH 5스크립트 & FE 12/12 전부 차단/통과.
  - **FI (`b0e9377cf` · 8파일)**: `gb_rigid_separation.py` · `gb_relax_mutations.py` · `run_gb_relax_ibb.sbatch` · `test_run_gb_relax_ibb.sh` · `watch_qe_chain_ibb.sh` · `test_stage2_gbrlx010_block.sh` · 신규 `test_stage2_gbrlx111_110_block.sh` · 허브 §19 · selftest 56/183/185 · 36 · 151 · 153 · 36 · 블록 17(6)/27(12)/32(22) · FI 변이 24/24 빨강 · 1단계 마감 `010` 3/3 및 R0 `r0-fill` 6/6 바이트 일치 · `fi_reader`/`fi_shell` 결함 전원 차단.
  - **FJ (`290ed5d8e` = `CODE_COMMIT_R3` · 7파일)**: `gb_csl_bicrystal.py` · `gb_theta_uma.py` · `relax_uma_d3.py` · `run_gb_theta_uma_ibb.sbatch` · `test_run_gb_theta_uma_ibb.sh` · `watch_gb_theta_uma_ibb.sh` · θ 카드 (`FJ_V3b_SCF_R1_정합`) · 합동 selftest 142/266/51/107(22)/109(22) · FJ 변이 25/25 + 3/3 빨강 · `counts` CSV 3/3 바이트 일치 · **`fj_fresh_planes` 5/5 실제 면 원문 그대로 PASS** · FI 6키 영수증/`V3B_RUNTIME_SHA256` 교차 정합.
  - 임시 worktree(`/tmp/wt_r2_{fh,fi,fj}`), 임시 브랜치, 대체된 `r2_wip_patches_2026_12_11/ (커밋 `1e9e7f277` 보존 · 12-13 삭제)` 정리 완료.
  - 병렬 Codex 3차 재확인 프롬프트 작성 (`CODE_COMMIT_R3 = 290ed5d8e` 기준): **`FK`** (`kb/reviews/codex_FK_prompt_li2s_cathode_doping_r3_2026_12_13.md`) · **`FL`** (`kb/reviews/codex_FL_prompt_dem03_gb_stage2_tools_r3_2026_12_13.md`) · **`FM`** (`kb/reviews/codex_FM_prompt_dem03_gb_theta_amend2_tools_r3_2026_12_13.md`).

- **12-13 12:49 KST (`FK` Codex 3차 재확인 회신 수령 · 반례 5스크립트 JSON 5/5 완전 재현 · 처분표 작성)**:
  - 원문: `kb/reviews/codex_FK_reply_li2s_cathode_doping_r3_2026_12_13.md` (`290ed5d8e` / `b5416097e` · **NO-GO**: 30칸 작성 GO, 봉인·0단계 보류) · 증거 `kb/reviews/codex_FK_evidence_2026_12_13/` (`SHA256SUMS` 19/19 OK · 원본 ZIP sha256 `cc50dfb0106ba0cf…` · 8/8 SHA-256 & 35/35 Git 객체 일치 · 5개 FK 반례 스크립트 JSON 5/5 완전 일치 재현) · 처분표 `kb/reviews/claude_FK_reconcile_li2s_cathode_doping_r3_2026_12_13.md` (`⚑ agy 정리`).
  - 기존 FE 12/12 + FH 5개 스크립트 + QE 7.4.1 64/36 이중 좌표표 + `extract_gap.py` 원본 보존(`30d0933b…`) 전부 확인. 추가 변형 반례로 P0 4건(Zr `C*` 2행 직접 차 · Se 국소 힘 좌표/자리표 재계산 · SCF 고유값 `NaN` · 36점 k격자 등가점/다중도) + P1 7건(봉인 고정 계획·양수 `B₀`·G1 자리 추정 제거·상대/절대 경로·`NaN` 이완 좌표·후속 순위 명단/상태/탈출항/응력/면제 범위) + P2 1건 정리 완료 · `FL`/`FM` 회신 대기 중.

- **12-13 13:02 KST (`FL` · `FM` Codex 3차 재확인 회신 수령 · 반례 9스크립트 JSON 9/9 완전 재현 · 처분표 작성 — 3건 모두 수령 완료)**:
  - **`FL` (DEM 03 2단계)**: 원문 `kb/reviews/codex_FL_reply_dem03_gb_stage2_tools_r3_2026_12_13.md` (`290ed5d8e` / `b5416097e` · **010 공식 판독 NO-GO / 111·110 제출 조건부 GO · Q2 통과**) · 증거 `kb/reviews/codex_FL_evidence_2026_12_13/` (`SHA256SUMS` 22/22 OK · ZIP `dec9fb23774dec75…` · 10/10 SHA-256 & 44/44 Git 객체 일치 · 4/4 JSON 완전 재현) · 처분표 `kb/reviews/claude_FL_reconcile_dem03_gb_stage2_tools_r3_2026_12_13.md` (`⚑ agy 정리`). P0 3건(`--legacy_proof` 부모 단일 행 · `open` `verified_carry` · `stress` 단일 SCF) + P1 5건(실행기 `EXPECTED_*_SHA256` 필수화/단계 직전 입력 대조 + §19 Slurm `--export=NGPU=...,...` 규격 정합 · 중복 RC/stress PP · `c-scan` 초기 좌표 · JSON 쓰기 실패 CSV 삭제) + P2 2건.
  - **`FM` (DEM 03 θ)**: 원문 `kb/reviews/codex_FM_reply_dem03_gb_theta_amend2_tools_r3_2026_12_13.md` (`290ed5d8e` / `b5416097e` · **V1 단독 조건부 GO / 전체 sweep·V3b·감시기 NO-GO**) · 증거 `kb/reviews/codex_FM_evidence_2026_12_13/` (`SHA256SUMS` 22/22 OK · ZIP `ffdafb2ebcfa1bca…` · 25/25 Git 객체 일치 · 5/5 JSON 완전 재현) · 처분표 `kb/reviews/claude_FM_reconcile_dem03_gb_theta_amend2_tools_r3_2026_12_13.md` (`⚑ agy 정리`). V1 단독은 실제 로드 바이트/속성 교차검증 **1건**만 닫으면 즉시 GO · 전체는 P0 1건(두꺼운 셀 `NaN` 승격) + P1 4건(캐시 행 해시 · 감시기 실제 키 `①`/`②` 정합 · V3b 입력 면적/순위 · 부모 없는 두께 상태/0반복 R0) + P2 3건 + P3 1건.

- **12-13 13:55 KST (`FK` · `FL` · `FM` R3 병렬 수정 완료 · FL+FM+FK 합동 교차 검증 통과 · 4차 Codex 병렬 프롬프트 `FN` · `FO` · `FP` 작성)**:
  - **FL (`7a109d63f` · 8파일)**: `--legacy_proof` 부모 단일 행 대조 · `open` `verified_carry` · `stress` 단일 SCF · 실행기 비탐침 `EXPECTED_*_SHA256` 필수화 및 단계 직전 입력 재대조 · §19 Slurm 공식 `--export=NGPU=...,...` 규격 및 러너 SHA(`dfb2a75d…`) 3/3 갱신 · 감시기 6키/`SHA256SUMS`/빈 `STOPPED` · 깨진 장부 fail-closed · selftest 56/213/190 · 36 · 159 · 168 · 36 · 블록 17(6)/33(14)/46(28) · 신규 FL 변이 25/25 빨강 · 1단계 `010` 3/3 & R0 6/6 바이트 일치 · FL 반례 5종 전원 차단.
  - **FK (`1a3db024c` · 3파일 · `extract_gap.py` `30d0933b…` 원본 보존)**: D08 Zr `C*` 2행 직접 차 · D07 국소 힘 좌표/자리표 재계산 · SCF/NSCF `NaN` 유한성 · 36점 역격자 정규화/다중도 · 봉인 고정 계획 대조 · 양수 `B₀` · G1 자리 추정 제거 · QE 경로 구분 · `NaN` 이완 좌표 차단 · 순위 명단/상태/`escape_present`/응력/`bool`/후보별 G4 면제 · 변이 예상실패/예외 분리 · selftest 40/132/34/140/45/19 · 표적 변이 **78/78 빨강(`expected_fail=78 · exception=0`)** · FK 반례 5종 & FE 12/12 전부 차단/통과.
  - **FM (`987bf17d1` = `CODE_COMMIT_R4` · 6파일)**: V1 실제 읽은 바이트 SHA↔`checkpoint_path` 교차검증(충돌/실패/보조파일 `rc=2 · 0 evals`) · 두꺼운 셀 `NaN` 승격 차단 · `rigid.jsonl` 행 해시/누락 해시 · 감시기 실제 키 `①`/`②` 정합 · V3b 입력 면적/순위/부모/R0/PP 실존 · 러너 표지 보존 · `done.txt` 중복 RC & 옛 판정 삭제 · V1 힘 유한성 · `m37` AST 보완 · 합동 selftest 142/289/57/121(24)/119(25) · 표적 변이 4/4 + 43/43 빨강 · `counts` CSV 3/3 바이트 일치 · `fj_fresh_planes` 5/5 PASS · `fm_loader`/`fm_sweep`/`fm_sweep_111`/`fm_shell`/`fm_joint`(FL 합동 원문!) 전원 통과.
  - 임시 worktree(`/tmp/wt_r3_{fk,fl,fm}`) 및 임시 브랜치 정리 완료.
  - 병렬 Codex 4차 재확인 프롬프트 작성 (`CODE_COMMIT_R4 = 987bf17d1` 기준): **`FN`** (`kb/reviews/codex_FN_prompt_li2s_cathode_doping_r4_2026_12_13.md`) · **`FO`** (`kb/reviews/codex_FO_prompt_dem03_gb_stage2_tools_r4_2026_12_13.md`) · **`FP`** (`kb/reviews/codex_FP_prompt_dem03_gb_theta_amend2_tools_r4_2026_12_13.md`).

- **12-13 14:40 KST (`FN` · `FO` · `FP` Codex 4차 재확인 회신 3건 동시 수령 · 15/15 반례 스크립트 JSON 100% 일치 재현 · 처분표 작성)**:
  - **`FN` (Li₂S 도핑)**: 원문 `kb/reviews/codex_FN_reply_li2s_cathode_doping_r4_2026_12_13.md` (`NO-GO` · 30칸 미봉인 초안 GO · 봉인/0단계 보류) · 증거 `kb/reviews/codex_FN_evidence_2026_12_13/` (`SHA256SUMS` 23/23 · 5/5 JSON 재현 일치 · `extract_gap.py` 보존) · 처분표 `kb/reviews/claude_FN_reconcile_li2s_cathode_doping_r4_2026_12_13.md` (`⚑ agy 정리`). 봉인·0단계 차단 = P0 4건(D07/D08 역할 중복 · Cu/I E2 직접 산출 · `dgap_record` 지문 보존 · 미세 변위 QE 점군 오인) + P1 2건(30칸 필수 입력 유효성 · 생산 `e4_gap_record` 봉인 필수) · 순위 전용 P1 3건 분리.
  - **`FO` (DEM 03 2단계)**: 원문 `kb/reviews/codex_FO_reply_dem03_gb_stage2_tools_r4_2026_12_13.md` (**Q2 GO · `111`→`110` 순차 제출 조건부 GO · 010 공식 판독 NO-GO · `402147` 중단 근거 없음**) · 증거 `kb/reviews/codex_FO_evidence_2026_12_13/` (`SHA256SUMS` 24/24 · 4/4 JSON 재현 일치) · 처분표 `kb/reviews/claude_FO_reconcile_dem03_gb_stage2_tools_r4_2026_12_13.md` (`⚑ agy 정리`). `111`/`110` 제출 단독 조건 = P1-3(작업 전용 PP 사본/불변성) · 010 공식 판독 = P0 2건(공백 `ATOMIC_POSITIONS`/초기표/final · 재시도 부모 성공 증명/`010_0.25` 핀) + P1 3건.
  - **`FP` (DEM 03 θ)**: 원문 `kb/reviews/codex_FP_reply_dem03_gb_theta_amend2_tools_r4_2026_12_13.md` (V1 단독 NO-GO 2건 · 전체 NO-GO) · 증거 `kb/reviews/codex_FP_evidence_2026_12_13/` (`SHA256SUMS` 24/24 · 6/6 JSON 재현 일치) · 처분표 `kb/reviews/claude_FP_reconcile_dem03_gb_theta_amend2_tools_r4_2026_12_13.md` (`⚑ agy 정리`). Codex 권고: V1 단독 2건(`P0-1` 성공 로드 0건 차단 + `P1-1` `--export=ALL` 제거·명시 변수 · 판독 `P1-5`) 먼저 닫아 별도 재승인, 전체 경로(`P0-2` 5점 필수 · `P0-3` 공백 에너지 줄 · `P1-2..6`)는 단계 진입 전 해결.

- **12-13 17:45 KST (사용자 결정 '(가)' 이행 — `FN` · `FO` · `FP` R4 병목 집중 병렬 수정 완료 · 합동 교차 검증 통과 · 5차 좁은 재승인 프롬프트 `FQ` · `FR` · `FS` 작성)**:
  - **FN (`81433d283` · 2파일 · 봉인/0단계 집중)**: `li2s_screen.py` · `li2s_doping_mutations.py` — D07/D08 역할별 실배치·양쪽 좌표 필수 · Cu/I 원행 `E2` 직접 산출 · `dgap_record` 도핑 구조 지문 보존 · 미세 변위 QE 점군 엄격화 · 30칸 봉인 타입/의미 검증 · 생산 `e4_gap_record` 봉인 필수 · 공백 경로 대응 (`tools/sei/extract_gap.py` `30d0933b…` 불변 · 순위 전용 P1 3건은 Codex FN Q3 대로 0단계 뒤 순위 전으로 분리). 7종 selftest 통과(`40/137/34/140/PASS/45/20`) · 표적 FN+FK 변이 **72/72 빨강(`exception=0`)** · `fn_g0`/`fn_qe`/`fn_manifest`/`fk_qe_probe`/`replay_fe` 전건 통과.
  - **FO (`7b0d42529` · 8파일 · `111`/`110` PP 불변성 + `010` 공식 판독 전건)**: `run_gb_relax_ibb.sbatch`(`88d2a7f7…` · 작업 전용 읽기 전용 `$RR/pseudo_local` + 실행 전후 재검증 + `.tainted`) · `gb_rigid_separation.py`(공백 포함 좌표/에너지/초기표/최종좌표 — 공용 `FP P0-3` 6/6 동시 해소 · 재시도 부모 성공 증명/`010_0.25` 핀 · 전체 `SHA256SUMS` & 실패 시 이전 CSV 제거 · 부모 끝 구조 `stress`/`c-scan` 재구성 대조 · 강체 `d08`/`d10` 대조) · `watch_qe_chain_ibb.sh` · `gb_relax_mutations.py`(`has_traceback=False`) · §19 러너 SHA 3/3 고정 및 P3 문구 정정. selftest `56/233/198` · `38/38` · `164/164` · `176/176` · `36/36` · 블록 `17(6)/33(15)/50(30)` · 표적 FL+FO 변이 **45/45 빨강(`exception=0`)** · 1단계 `010` 3/3 및 R0 `r0-fill` 6/6 바이트 일치 · `fo_legacy`/`fo_carry`/`fo_more`/`fo_submit` 전건 통과.
  - **FP (`20ebe864c` = `CODE_COMMIT_R5` · 4파일 · V1 단독 1 GPU 집중)**: `relax_uma_d3.py` · `gb_theta_uma.py` · `run_gb_theta_uma_ibb.sbatch` · `test_run_gb_theta_uma_ibb.sh` — 실제 예측기 연결 성공 가중치 로드 바이트 필수(`fp_loader` 적대 8/8 `rc=2 · evals=0 · sealed=false`, 양성 2/2 통과 · `fm_loader` 4/4·8/8·`rc=4` 통과) · `--export=ALL` 제거 및 V1 비어 있지 않은 `PLANE`/`RUN_DIR`·변조 `SRC` 부분 재개 차단 · `v1-judge` 예외 시 이전 `v1_gates.json` 삭제(`3/3 old_pass_unchanged=false`) · 완료 폴더 잘못된 `MODE` 표지 보존(`preserved=true · stop_created=false`). selftest `65/302(20 RED)/144(29 RED)/142` · 합동 `fm_joint.py.txt` 원문 100% PASS (`sweep`/`V3b`/감시기 후속 항목은 Codex FP 권고대로 V1 뒤 분리).
  - 임시 worktree(`/tmp/wt_r4_{fn,fo,fp}`) 및 임시 브랜치 정리 완료 · `validate_canonical` ✅ · `convention_check` 0 위반.
  - 병렬 Codex 5차 좁은 재승인 프롬프트 작성 (`CODE_COMMIT_R5 = 20ebe864c` 기준): **`FQ`** (`kb/reviews/codex_FQ_prompt_li2s_cathode_doping_r5_2026_12_13.md`) · **`FR`** (`kb/reviews/codex_FR_prompt_dem03_gb_stage2_tools_r5_2026_12_13.md`) · **`FS`** (`kb/reviews/codex_FS_prompt_dem03_gb_theta_v1_r5_2026_12_13.md`).

- **12-13 19:20 KST (우주 K1 α(T) 48/48 완주 · 잠정 판독 · 원시 진단 · 정식 보류 마감 — 사용자 12-13 '권고대로 하고')**:
  - `kgy` 봉인 48/48 완료(`done 47` · `missing 1`: `c6_c6_T253.15` · `C3` 1,404원자 `turbo` 2/2 OOM 없음 · 누적 `144.73 / 450 GPU-h` · `kgy` GPU 비어 있음).
  - 봉인 `2b87799e` 판독(`g9` → `readout` → `g8` → `readout` · `k1_readout_provisional.json` `643b95f4…`): **`headline = null` (보류 2건: `293.15 K` `c1`/`c2` 1차 정상성 `Q8` + `G6` 4.49σ 불일치)** · `G1`/`G-mode`/`G3`/`G4`/`G5`/`G7`/`C4`/`C5` 통과 · `G8` `'G8 fail (UMA bias exceeds threshold)'` (`2σ` 비유의) · `G9` `R(253 K)=0.837` `cold_caveat` · `C6` `253 K` `missing`(`f_hop 17–19%`), `333 K` `f_hop 45.3%`.
  - 원시 진단(CPU 읽기 전용 · 새 계산 0건): 1차 실패 7건 전원 `f_hop=0.0` · NVT `C2` 에서도 같은 `50–100 ps` 느린 요동(`±0.02–0.04 GPa`) 확인 → 코드/바로스탯 버그 배제, `140–200 ps` 창과 짧은 블록 SE 한계로 규명.
  - 정식 마감 아카이브: `db/properties/space_k1_lpscl_alpha_T_closed_2026_12_13.json` (`citable: false`) · `D-2026-12-13-space-k1-lpscl-alpha-t-closed` (`active` · 결정 248) · 카드 포인터 · `kb/projects/space_battery_track_2026_11_29.md` §8 · `kb/projects/space_k1_alpha_T_tools_2026_12_01.md` · `kb/open_items.md` 갱신 완료.

- **12-13 19:25 KST (`FQ` · `FR` · `FS` Codex 5차 재승인 회신 3건 동시 수령 · 14/14 반례 스크립트 100% 재현 일치 · 아카이브 및 처분표 작성)**:
  - **`FQ` (Li₂S 봉인·0단계)**: 원문 `kb/reviews/codex_FQ_reply_li2s_cathode_doping_r5_2026_12_13.md` (`30칸 초안 GO · 봉인/0단계 NO-GO`) · 증거 `kb/reviews/codex_FQ_evidence_2026_12_13/` (`SHA256SUMS` 22/22 · `verify.py` 51/51 · 5/5 스크립트 재현 일치 · `extract_gap.py` 불변) · 처분표 `kb/reviews/claude_FQ_reconcile_li2s_cathode_doping_r5_2026_12_13.md` (`⚑ agy 정리`). 남은 차단 = 봉인 2건(MP `select_shell` 재실행 + 6종 GBRV PP) + 0단계 2건(G0 실배치/`site_check` + G1 생산 E4 결속).
  - **`FR` (DEM 03 2단계)**: 원문 `kb/reviews/codex_FR_reply_dem03_gb_stage2_tools_r5_2026_12_13.md` (**`111`→`110` 순차 제출 조건부 GO · `010` 공식 판독 NO-GO · Q2 보존 GO · `402147` 중단 근거 없음**) · 증거 `kb/reviews/codex_FR_evidence_2026_12_13/` (`SHA256SUMS` 29/29 · `verify.py` 121/121 · 5/5 JSON 완전 재현) · 처분표 `kb/reviews/claude_FR_reconcile_dem03_gb_stage2_tools_r5_2026_12_13.md` (`⚑ agy 정리`). `111`/`110` 단독 조건 = `pseudo_local` `0500` + 재개 쓰기비트 검사 + §19 핀 갱신(판독기 수정과 독립 진행 가능). `010` 판독 = P0 1 + P1 4.
  - **`FS` (DEM 03 θ V1 단독)**: 원문 `kb/reviews/codex_FS_reply_dem03_gb_theta_v1_r5_2026_12_13.md` (**Q2 러너 완전 해제 ✅ · V1 단독 재승인 조건 딱 2건**) · 증거 `kb/reviews/codex_FS_evidence_2026_12_13/` (`SHA256SUMS` 19/19 · `verify.py` 74/74 · 4/4 JSON 완전 재현) · 처분표 `kb/reviews/claude_FS_reconcile_dem03_gb_theta_v1_r5_2026_12_13.md` (`⚑ agy 정리`). 재승인 조건 = ① 고정 바이트 가중치 ↔ 실제 계산기 모델 파라미터 지문 대조(`P0-1`), ② `--json`=`--sealed` 경로 충돌 원본 보호(`P1`).

- **12-13 20:45 KST (사용자 '권고대로' 이행 — `FQ` · `FR` · `FS` R5 병렬 수정 완료 · 합동 교차 검증 통과 · 6차 좁은 재승인 프롬프트 `FT` · `FU` · `FV` 작성)**:
  - **FR (`09628a938` · 8파일)**: `run_gb_relax_ibb.sbatch`(`d184a81b8ade…` · `pseudo_local` `0500`/`0444` + 시작·재개·단계 전 쓰기비트 검사 · §19 3/3 핀 갱신 — `111`→`110` 조건부 GO 요건 충족) + `gb_rigid_separation.py`/`watch_qe_chain_ibb.sh`(`P0` 마지막 이온 단계 SCF 수렴 · `P1` 끝 좌표/마지막 SCF 동등성 · `stress`/`c-scan` 부모 원입력 변환 · 예외 시 CSV+JSON 동시 삭제 · `first_scf_from` & 승계 부모 STOP · `P2` R0 중복 키 & 감시기 manifest 대조). selftest `56/233/218` · `38/38` · `177/177` · `187/187` · `36/36` · 블록 `17(6)/33(15)/50(30)` · FL+FO+FR 변이 **66/66 빨강(`exception=0`)** · `fr_read`/`fr_r0`/`fr_carry`/`fr_runner`(`dir_mode=500`)/`fm_joint` 100% 통과 · 1단계 `010` 3/3 및 R0 6/6 바이트 일치.
  - **FS (`74502ec04` · 4파일 · V1 단독 1 GPU)**: `relax_uma_d3.py` · `gb_theta_uma.py` · `run_gb_theta_uma_ibb.sbatch`(`73ab9b9d…`) · `test_run_gb_theta_uma_ibb.sh` — `P0-1`(체크포인트 `state_dict` 지문 스냅숏 ↔ 실제 `calc` 활성 모델 파라미터 지문 대조, 생산·소비 양쪽 강제) + `P1`(`--json`/`--sealed`/기준 입력 경로 충돌 원본 보호) + `P2` 4건(파싱 실패 시 비충돌 옛 JSON 정리 · 유한 양수 면적 · V1 봉인 확인 · 봉인 폴더 `RUN_DIR` 표지 보존). selftest `77/326/142/158` · 변이 **41/41(Python)** & **32/32(shell)** 빨강 · `fs_load_extra` 원문 `gate_admitted_wrong_predictor=[]` · `fs_independent`/`fs_judge`/`fs_shell` 전건 통과 · FR+FS 합동 `fm_joint` 100% 통과.
  - **FQ (`7b6e3f5f8` = `CODE_COMMIT_R6` · 2파일)**: `li2s_screen.py` · `li2s_doping_mutations.py` — `P0-1`(MP 원본 docs `select_shell` 재검증) · `P0-2`(G0 실궤도/고정 도펀트/`far_site`/DFT 최저 `4b`↔NEB/`site_check`) · `P0-3`(G1 생산 E4 봉인·부모·순열 불변 지문·공통 무도핑 결속) · `P1`(6종 GBRV PP) · `P2` 3건(`B0` 정렬·중복 JSON 키·상대 `lineage_dir`). selftest `40/141/20/140/PASS/34` · 표적 변이 **104/104 빨강(`exception=0`)** · `fq_*` 5종 전원 통과 · `extract_gap.py` (`30d0933b…`) 불변.
  - 임시 worktree(`/tmp/wt_r5_{fq,fr,fs}`) 및 임시 브랜치 정리 완료 · `validate_canonical` ✅ (결정 248) · `convention_check` 0 위반 · `kb lint` 0 오류.
  - 병렬 Codex 6차 좁은 재승인 프롬프트 작성 (`CODE_COMMIT_R6 = 7b6e3f5f8` 기준): **`FT`** (`kb/reviews/codex_FT_prompt_li2s_cathode_doping_r6_2026_12_13.md`) · **`FU`** (`kb/reviews/codex_FU_prompt_dem03_gb_stage2_tools_r6_2026_12_13.md`) · **`FV`** (`kb/reviews/codex_FV_prompt_dem03_gb_theta_v1_r6_2026_12_13.md`).

- **12-13 22:15 KST (`FT` · `FU` · `FV` Codex 6차 재승인 회신 3건 동시 수령 · ZIP 무결성 전수 검증 · 아카이브 및 처분표 작성)**:
  - **`FU` (DEM 03 2단계 — 마일스톤 확정)**: 원문 `kb/reviews/codex_FU_reply_dem03_gb_stage2_tools_r6_2026_12_13.md` (**`111`→`110` 순차 제출 추가 코드 수정 없이 조건부 GO 확정** · Q2 GO · `402147` 유지 · `010` 공식 판독만 P0 1 + P1 3 대기) · 증거 `kb/reviews/codex_FU_evidence_2026_12_13/` (`SHA256SUMS` 31/31 · `verify.py` 157/157) · 처분표 `kb/reviews/claude_FU_reconcile_dem03_gb_stage2_tools_r6_2026_12_13.md` (`⚑ agy 정리`).
  - **`FV` (DEM 03 θ V1 단독)**: 원문 `kb/reviews/codex_FV_reply_dem03_gb_theta_v1_r6_2026_12_13.md` (**러너 완전 통과 ✅ 16+35건 · 셸 변이 32/32** · 남은 범위 = Python 2파일 `P0-1` 전체 키/버퍼/봉인 직전 재검증 + `P1-1` 고유 임시파일/양쪽 `.sha256` 보호 + `P1-2` `allow_abbrev=False`/중복 옵션 + `P2` 변환/개수) · 증거 `kb/reviews/codex_FV_evidence_2026_12_13/` (`SHA256SUMS` 27/27 · `verify.py` 88/88) · 처분표 `kb/reviews/claude_FV_reconcile_dem03_gb_theta_v1_r6_2026_12_13.md` (`⚑ agy 정리`).
  - **`FT` (Li₂S 봉인·0단계)**: 원문 `kb/reviews/codex_FT_reply_li2s_cathode_doping_r6_2026_12_13.md` (`30칸 초안 GO · 봉인/0단계 NO-GO` · `extract_gap.py` 불변 · 변이 104/104 · 남은 P0 5 + P1 2 + P2 1, 특히 정상 십진 `0.10 eV` 부동소수점 경계 P0-5) · 증거 `kb/reviews/codex_FT_evidence_2026_12_13/` (`SHA256SUMS` 24/24 · `verify.py` 60/60) · 처분표 `kb/reviews/claude_FT_reconcile_li2s_cathode_doping_r6_2026_12_13.md` (`⚑ agy 정리`).

- **12-13 23:55 KST (`FT` · `FU` · `FV` R6 3트랙 병렬 수정 완료 · 통합 교차 검증 · 7차 좁은 재승인 프롬프트 `FW` · `FX` · `FY` 작성 · 통합 코드 기준 `b20cbf1c7`)**:
  - **`FV` → `FY` (DEM 03 θ V1 단독 · `a85874935` · Python 2파일 한정)**: `tools/wad/relax_uma_d3.py` · `tools/wad/gb_theta_uma.py` 만 수정 (`run_gb_theta_uma_ibb.sbatch` `73ab9b9d…` 바이트 동일·무변경 유지) — `93/93` · `344/344` · `142/142` · 러너 `158/158` · 변이 41+8 RED · `fv_live`/`fv_paths` 43/43(손상 0)/`fv_consumer` 30/30/`fv_judge`/`fv_fp`/`fv_fm`/`fv_shell` 전건 통과 → `kb/reviews/codex_FY_prompt_dem03_gb_theta_v1_r7_2026_12_13.md`.
  - **`FU` → `FX` (DEM 03 2단계 · `9a89eab22`)**: `gb_rigid_separation.py` · `run_gb_relax_ibb.sbatch` (`6705e242…`) · `watch_qe_chain_ibb.sh` · `gb_relax_mutations.py` · 시험 3종 + §19 핀 3곳 동기화 — `534/534` · `38/38` · `188/188` · `194/194` · `36/36` · 블록 `17(6)`/`33(15)`/`50(30)` · FL+FO+FR+FU 변이 `88/88` RED (`exception=0`) · 1단계 3/3 · R0 4/4+6/6 · `FV`+`FU` 통합 `fm_joint` 100% PASS · `fu_scf`/`fu_direct`/`fu_runner`/`fu_carry`/`fu_replay_carry` 전건 교정 → `kb/reviews/codex_FX_prompt_dem03_gb_stage2_tools_r7_2026_12_13.md` (직전 `111→110` 조건부 GO 판 `d184a81b…` 는 `d98811057` 에 보존).
  - **`FT` → `FW` (Li₂S 봉인·0단계 · `b20cbf1c7`)**: `tools/doping/li2s_screen.py` · `tools/doping/li2s_doping_mutations.py` 만 수정 (`extract_gap.py` `30d0933b…` 불변) — 6도구 `144/20/40/140/PASS/34` · 핵심 변이 `133/133` RED (`exception=0, green=0`) · `ft_seal`/`ft_g0`/`ft_g1`/`ft_bridge` 전건 교정 · FE 12/12 · FK 17/17 → `kb/reviews/codex_FW_prompt_li2s_cathode_doping_r7_2026_12_13.md`.

- **12-14 09:30 KST (`FW` · `FX` · `FY` Codex 7차 재승인 회신 3건 동시 수령 · ZIP 무결성 및 14/14 반례 JSON 전수 재현 · 아카이브 및 처분표 작성)**:
  - **`FY` (DEM 03 θ V1 단독 — 재승인 필수조건 P0 2건만!)**: 원문 `kb/reviews/codex_FY_reply_dem03_gb_theta_v1_r7_2026_12_13.md` (`V1 단독 NO-GO` · 러너 Q2 통과 `73ab9b9d…` · 변이 41+8 RED · 필수조건 = `relax_uma_d3.py` P0-1 EMA 폴백 차단 + P0-2 활성 모델 백업 대체 차단 · P1 3건은 운영 조건 분리 가능) · 증거 `kb/reviews/codex_FY_evidence_2026_12_14/` (`SHA256SUMS` 22/22 · `verify.py` 98/98) · 처분표 `kb/reviews/claude_FY_reconcile_dem03_gb_theta_v1_r7_2026_12_14.md` (`⚑ agy 정리`).
  - **`FX` (DEM 03 2단계)**: 원문 `kb/reviews/codex_FX_reply_dem03_gb_stage2_tools_r7_2026_12_13.md` (`010 공식 판독 NO-GO` · `현 §19 111→110 NO-GO` · Q2 통과 · `402147` 완주 유지 · 최소 재승인 분리 = 010 직접 `P0-1` + 111/110 최초 제출 `P1-1`/§19 핀 + 재시도 승계 `P0-2`/`P1-2` + P2 4건) · 증거 `kb/reviews/codex_FX_evidence_2026_12_14/` (`SHA256SUMS` 38/38 · `verify.py` 175/175) · 처분표 `kb/reviews/claude_FX_reconcile_dem03_gb_stage2_tools_r7_2026_12_14.md` (`⚑ agy 정리`).
  - **`FW` (Li₂S 봉인·0단계)**: 원문 `kb/reviews/codex_FW_reply_li2s_cathode_doping_r7_2026_12_13.md` (`30칸 초안 GO · 공식 봉인/0단계 NO-GO` · FT 4/8 완전 해제 · `extract_gap.py` 불변 · 변이 133/133 RED · 남은 P0 4 + P1 1 + P2 1) · 증거 `kb/reviews/codex_FW_evidence_2026_12_14/` (`SHA256SUMS` 33/33 · `verify.py` 74/74) · 처분표 `kb/reviews/claude_FW_reconcile_li2s_cathode_doping_r7_2026_12_14.md` (`⚑ agy 정리`).

- **12-14 11:30 KST (`FW` · `FX` · `FY` R7 3트랙 병렬 수정 완료 · 통합 교차 검증 · 8차 좁은 재승인 프롬프트 `FZ` · `GA` · `GB` 작성 · 통합 코드 기준 `9b17c9c30`)**:
  - **`FY` → `GB` (DEM 03 θ V1 단독 · `971874937` · Python 2파일 한정)**: `relax_uma_d3.py` · `gb_theta_uma.py` 만 수정 (`run_gb_theta_uma_ibb.sbatch` `73ab9b9d…` 바이트 동일·무변경) — 필수 P0 2건 + P1 3건 + P2 1건 전건 해결 (`112/112` · `355/355` · `142/142` · 러너 `158/158` · 변이 `57/57` RED · `fy_*` 4종 + `fv_*` 전건 통과) → `kb/reviews/codex_GB_prompt_dem03_gb_theta_v1_r8_2026_12_14.md`.
  - **`FX` → `GA` (DEM 03 2단계 · `f1ddd5d12`)**: `gb_rigid_separation.py` · `run_gb_relax_ibb.sbatch` (`c4c6f5ae…`) · `watch_qe_chain_ibb.sh` · `gb_relax_mutations.py` · 시험 3종 + §19 핀 3곳 동기화 — P0 2 + P1 2 + P2 4 전건 해결 (`547/547` · `38/38` · `211/211` · `202/202` · `36/36` · 블록 `17(6)`/`33(15)`/`50(30)` · 변이 `108/108` RED · 1단계 3/3 · R0 4/4+6/6 · `FY`+`FX` 통합 `fm_joint` 100% PASS · `fx_*` 6종 전건 교정) → `kb/reviews/codex_GA_prompt_dem03_gb_stage2_tools_r8_2026_12_14.md`.
  - **`FW` → `FZ` (Li₂S 봉인·0단계 · `9b17c9c30`)**: `tools/doping/li2s_screen.py` · `tools/doping/li2s_doping_mutations.py` 만 수정 (`extract_gap.py` `30d0933b…` · `dissolution_energy.py` `59d0cad6…` 불변) — P0 4 + P1 1 + P2 1 전건 해결 (`li2s_screen` 148/148 · 핵심 변이 152/152 RED · `fw_*` 4종 전건 교정) → `kb/reviews/codex_FZ_prompt_li2s_cathode_doping_r8_2026_12_14.md`.

- **12-14 14:45 KST (`FZ` · `GA` · `GB` Codex 8차 재승인 회신 3건 수령 · ZIP 무결성 및 10/10 반례 JSON 전수 재현 · 아카이브 및 처분표 작성)**:
  - **`GB` (DEM 03 θ V1 단독 — `relax_uma_d3.py` 단일 파일 P0 2건만!)**: 원문 `kb/reviews/codex_GB_reply_dem03_gb_theta_v1_r8_2026_12_14.md` (`V1 단독 NO-GO` · **FY P1 3건+P2 전부 해제 ✅** · `gb_theta_uma.py` 결함 0 · 러너 `73ab9b9d…` Q2 OK · 변이 57/57 · 남은 필수 = `relax_uma_d3.py` P0-1 `_extra_state` EMA 폴백 + P0-2 `predictor`/`predict_unit` 다중 모델·속성 조회 실패) · 증거 `kb/reviews/codex_GB_evidence_2026_12_14/` (`SHA256SUMS` 22/22 · `verify.py` 105/105) · 처분표 `kb/reviews/claude_GB_reconcile_dem03_gb_theta_v1_r8_2026_12_14.md` (`⚑ agy 정리`).
  - **`GA` (DEM 03 2단계)**: 원문 `kb/reviews/codex_GA_reply_dem03_gb_stage2_tools_r8_2026_12_14.md` (`010 / 111→110 / 승계 NO-GO` · FX 반례 전부 차단 · Q2 OK · `402147` 완주 유지 · 남은 010 `P0-1`/`P1-2` + 111/110 `P1-1`/§19 + 승계 `P0-2` + P2 3묶음) · 증거 `kb/reviews/codex_GA_evidence_2026_12_14/` (`SHA256SUMS` 41/41 · `verify.py` 197/197) · 처분표 `kb/reviews/claude_GA_reconcile_dem03_gb_stage2_tools_r8_2026_12_14.md` (`⚑ agy 정리`).
  - **`FZ` (Li₂S 봉인·0단계 — `li2s_screen.py` 필수 3건만!)**: 원문 `kb/reviews/codex_FZ_reply_li2s_cathode_doping_r8_2026_12_14.md` (`30칸 초안 GO · 봉인/0단계 NO-GO` · FW 6묶음 전부 차단 · `extract_gap.py`/`dissolution_energy.py` 불변 · 변이 152/152 · 남은 필수 3건 = `P0-1` 소수식 `Li1.9S`, `P0-2` 순방향 `host.uma` 셀, `P1` E3 선택행 원값 + P2 2/P3 1) · 증거 `kb/reviews/codex_FZ_evidence_2026_12_14/` (`SHA256SUMS` 33/33 · `verify.py` 83/83) · 처분표 `kb/reviews/claude_FZ_reconcile_li2s_cathode_doping_r8_2026_12_14.md` (`⚑ agy 정리`).

- **12-14 16:20 KST (`FZ` · `GA` · `GB` R8 3트랙 병렬 수정 완료 · 통합 교차 검증 · 9차 좁은 재승인 프롬프트 `GC` · `GD` · `GE` 작성 · 통합 코드 기준 `18b9808a2`)**:
  - **`GB` → `GE` (DEM 03 θ V1 단독 · `f875bba3d` · `relax_uma_d3.py` 단일 파일만 수정)**: `gb_theta_uma.py` (`b7230a7b…`) · `run_gb_theta_uma_ibb.sbatch` (`73ab9b9d…`) 바이트 동일·무변경 — 필수 P0 2건 해결 (`133/133` · `355/355` · `142/142` · 러너 `158/158` · 변이 `57/57` RED · `gb_extra` 14/14 + `fy_*`/`fv_*` 전건 통과) → `kb/reviews/codex_GE_prompt_dem03_gb_theta_v1_r9_2026_12_14.md`.
  - **`GA` → `GD` (DEM 03 2단계 · `947225e97`)**: `gb_rigid_separation.py` · `run_gb_relax_ibb.sbatch` (`7e50747b2fef…`) · `watch_qe_chain_ibb.sh` · `gb_relax_mutations.py` · `test_run_gb_relax_ibb.sh` + §19 핀 3곳 동기화 — P0 2 + P1 2 + P2 3 전건 해결 (`563/563` · `38/38` · `241/241` · `210/210` · `36/36` · 블록 `17(6)`/`33(15)`/`50(30)` · 변이 `128/128` RED · 1단계 3/3 · R0 4/4+6/6 · `GB`+`GA` 통합 `fm_joint` 100% PASS · `ga_*` 5종 전건 교정) → `kb/reviews/codex_GD_prompt_dem03_gb_stage2_tools_r9_2026_12_14.md`.
  - **`FZ` → `GC` (Li₂S 봉인·0단계 · `18b9808a2`)**: `tools/doping/li2s_screen.py` · `tools/doping/li2s_doping_mutations.py` 만 수정 (`extract_gap.py` `30d0933b…` · `dissolution_energy.py` `59d0cad6…` 불변) — 필수 3건 + P2 2 + P3 1 전건 해결 (`li2s_screen` 151/151 · 핵심 변이 167/167 RED · `fz_*` 4종 전건 교정) → `kb/reviews/codex_GC_prompt_li2s_cathode_doping_r9_2026_12_14.md`.

- **12-14 18:25 KST (`GC` · `GD` · `GE` Codex 9차 회신 3건 일괄 수령 · ZIP 3종 무결성 및 13/13 반례 JSON 일치 검증 · 원문·압축증거·처분표 보존)**:
  - **`GC` (Li₂S 도핑 · `codex_GC_reply_li2s_cathode_doping_r9_2026_12_14.md` · ZIP 93/93 `0b7800c097ae…` · 4/4 JSON 일치)**: **30칸 채움·공식 봉인 GO 획득!** / 0단계 NO-GO (`li2s_screen.py` 단 2건: P0 실제 셀 필수+PBC 최소이미지 · P1 E3 JSON 원문 Decimal 정밀도 + 비차단 P2/P3 · `extract_gap.py`/`dissolution_energy.py` 불변).
  - **`GD` (DEM 03 2단계 · `codex_GD_reply_dem03_gb_stage2_tools_r9_2026_12_14.md` · ZIP 213/213 `cbce09d33009…` · 5/5 JSON 일치)**: GA 기존 반례 전부 차단 & Q2 전부 유지(P3 0건) / 010·111-110·승계 NO-GO (P0-1 `Writing all...` 뒤 중복 힘 · P1-1 매 SCF 힘 `1..nat`+합계 · P1-2 부모 요약 일관성 · P1-3 한 줄 다중 설정 · P2 백업실패/`rc=`).
  - **`GE` (DEM 03 θ V1 단독 · `codex_GE_reply_dem03_gb_theta_v1_r9_2026_12_14.md` · ZIP 114/114 `65deb4ed6af5…` · 4/4 JSON 일치)**: GB 14/14 및 무변경 3파일·133/355/142/158·변이 57/57 전부 통과(P1/P2/P3 0건) / V1 단독 NO-GO (`relax_uma_d3.py` 1파일 P0 2건: 허용 컨테이너/메타데이터 화이트리스트 명시 & `type(obj).__getattribute__` 1줄 위임 차단).

- **12-14 20:35 KST (`GC` · `GD` · `GE` R9 3트랙 병렬 수정 완료 · 통합 교차 검증 · 10차 좁은 재승인 프롬프트 `GF` · `GG` · `GH` 작성 · 통합 코드 기준 `6463ae555`)**:
  - **`GE` → `GH` (DEM 03 θ V1 단독 · `c99db4a23` · `relax_uma_d3.py` 단일 파일만 수정)**: `gb_theta_uma.py` (`b7230a7b…`) · `run_gb_theta_uma_ibb.sbatch` (`73ab9b9d…`) 바이트 동일·무변경 — 허용 컨테이너·순수 메타데이터 화이트리스트 명시 + 내부 읽기 선택 + `type(obj).__getattribute__` 위임 차단 (`156/156` · `355/355` · `142/142` · 러너 `158/158` · 변이 `57/57` RED · `ge_*` 71건 + `gb_extra` 14/14 통과) → `kb/reviews/codex_GH_prompt_dem03_gb_theta_v1_r10_2026_12_14.md`.
  - **`GD` → `GG` (DEM 03 2단계 · `6463ae555`)**: `gb_rigid_separation.py` · `run_gb_relax_ibb.sbatch` (`c1ad116e1e03…`) · `watch_qe_chain_ibb.sh` · `gb_relax_mutations.py` · `test_run_gb_relax_ibb.sh` + §19 핀 3곳 동기화 — P0 1 + P1 3 + P2 1 전건 해결 (`569/569` · `38/38` · `274/274` · `220/220` · `36/36` · 블록 `17(6)`/`33(15)`/`50(30)` · 변이 `150/150` RED · 1단계 3/3 · R0 4/4+6/6 · `GE`+`GD` 통합 `fm_joint` 100% PASS · `gd_*` 5종 전건 교정) → `kb/reviews/codex_GG_prompt_dem03_gb_stage2_tools_r10_2026_12_14.md`.
  - **`GC` → `GF` (Li₂S 0단계 · `913e64fea` · 공식 봉인 GO 유지)**: `tools/doping/li2s_screen.py` · `tools/doping/li2s_doping_mutations.py` 만 수정 (`extract_gap.py` `30d0933b…` · `dissolution_energy.py` `59d0cad6…` 불변) — P0 실제 셀 필수+최소이미지 PBC · P1 JSON E3 원문 Decimal 정밀도 + P2/P3 전건 해결 (`li2s_screen` 154/154 · 핵심 변이 178/178 RED · `gc_*` 4종 전건 교정) → `kb/reviews/codex_GF_prompt_li2s_cathode_doping_r10_2026_12_14.md`.

- **12-14 22:20 KST (`GF` · `GG` · `GH` Codex 10차 회신 3건 일괄 수령 · ZIP 3종 무결성 및 16/16 반례 JSON 일치 검증 · 원문·압축증거·처분표 보존)**:
  - **`GF` (Li₂S 도핑 · `codex_GF_reply_li2s_cathode_doping_r10_2026_12_14.md` · ZIP 108/108 `4d8a998dfcfa…` · 6/6 JSON 일치)**: **공식 봉인 GO 유지 / 0단계 진입 조건부 GO — 별도 11차 재심 불필요!** (P0 완전 해소 · `_dec_sub` 0-피연산자 4줄 수정 + 회귀 통과로 최종 0단계 GO 확정 + 비차단 P2/P3 동반 정리).
  - **`GG` (DEM 03 2단계 · `codex_GG_reply_dem03_gb_stage2_tools_r10_2026_12_14.md` · ZIP 227/227 `619e057d311e…` · 5/5 JSON 일치)**: **010 조건부 GO · P0 0건 · P3 0건 · Q2 전부 유지** / 111→110·승계 NO-GO (`P1-1` `tprnfor=.true.` 힘 블록 전체/헤더 누락 차단 · `P1-2` 자식 `.in` 허용 3줄 namelist 위치 보존 제자리 비교 · `P2` BFGS 요약 상한·공백/대소문자 통일).
  - **`GH` (DEM 03 θ V1 단독 · `codex_GH_reply_dem03_gb_theta_v1_r10_2026_12_14.md` · ZIP 126/126 `ee38e45af482…` · 5/5 JSON 일치)**: **GE P0-2 완전 해소 · GE 71건/GB 14건/신규 14건/Q2 무변경 3파일 전부 통과** / V1 단독 NO-GO (`relax_uma_d3.py` 1파일 `P0-1` 1건 + 비차단 `P2` 루트 ndarray 통일 · Codex `gh_differential.py` 21+96 검증 완료).

- **12-14 23:25 KST (`GF` Li₂S 최종 GO 마감 · `GG`/`GH` R10 병렬 수정 완료 · 통합 교차 검증 · 11차 좁은 재승인 프롬프트 `GI` · `GJ` 작성 · 통합 코드 기준 `105308532`)**:
  - **`GF` (Li₂S 양극 도핑 · `52fb5d5c2` · ✅ 공식 봉인 + 0단계 최종 GO — 별도 11차 Codex 재심 불필요)**: 유일 해제조건 `P1` (`_dec_sub` 0-피연산자 4줄) + 비차단 `P2`/`P3` 전건 반영 (`extract_gap.py` `30d0933b…` · `dissolution_energy.py` `59d0cad6…` 불변 · `li2s_screen` 157/157 · 핵심 변이 183/183 RED · `gf_precision` 15/15 0불일치 + 산술 432/432 + `gf_nonblocking` 전부 통과) → `kgy` 실물 봉인·0단계 즉시 투입 가능.
  - **`GH` → `GJ` (DEM 03 θ V1 단독 · `f160581c4` · `relax_uma_d3.py` 단일 파일만 수정)**: `gb_theta_uma.py` (`b7230a7b…`) · `run_gb_theta_uma_ibb.sbatch` (`73ab9b9d…`) 바이트 동일·무변경 — 유일 차단 `P0-1` + `P2` 해결 (`183/183` · `355/355` · `142/142` · 러너 `158/158` · 변이 `57/57` RED · 209건 오봉인 0건) → `kb/reviews/codex_GJ_prompt_dem03_gb_theta_v1_r11_2026_12_14.md`.
  - **`GG` → `GI` (DEM 03 2단계 · `105308532`)**: `gb_rigid_separation.py` · `run_gb_relax_ibb.sbatch` (`a2c302fdae8c…`) · `watch_qe_chain_ibb.sh` · `gb_relax_mutations.py` · `test_run_gb_relax_ibb.sh` · 블록시험 모의 `pw.x` 2종 + §19 핀 3곳 동기화 — P1 2 + P2 1 전건 해결 (`574/574` · `38/38` · `312/312` · `229/229` · `36/36` · 블록 `17(6)`/`33(15)`/`50(30)` · 변이 `176/176` RED · 1단계 3/3 · R0 4/4+6/6 · `GH`+`GG` 통합 `fm_joint` 100% PASS · `gg_*` 5종 전건 교정) → `kb/reviews/codex_GI_prompt_dem03_gb_stage2_tools_r11_2026_12_14.md`.

- **12-15 13:35 KST (`GI` DEM 03 2단계 전 경로 최종 GO 마감 · `GJ` Codex 11차 회신 수령 · ZIP 2종 무결성 및 8/8 반례 JSON 일치 검증 · 원문·압축증거·처분표 보존)**:
  - **`GI` (DEM 03 2단계 · `codex_GI_reply_dem03_gb_stage2_tools_r11_2026_12_14.md` · ZIP 241/241 `a6690561c93d…` · 4/4 JSON 일치)**: **✅ 전 경로 최종 GO 마감 (010 GO · 111→110 조건부 GO(FU P1-4 운영만) · 실패 부모 승계 GO · P0/P1/P3 0건 · 추가 재승인 불필요!)**.
  - **`GJ` (DEM 03 θ V1 단독 · `codex_GJ_reply_dem03_gb_theta_v1_r11_2026_12_14.md` · ZIP 137/137 `58a15e578c9e…` · 4/4 JSON 일치)**: 기존 209건 오봉인 0건 & Q2 무변경 3파일·183/355/142/158·변이 57/57 전부 통과 / V1 단독 NO-GO (`relax_uma_d3.py` 1파일 `_extra_state` P0-1 1묶음 + 비차단 P2 2건 · `gj_guard.py` 209+39 검증 완료 → 즉시 수정 후 마지막 12차 `GK` 발송 예정).

- **12-15 13:50 KST (`GJ` → `GK` DEM 03 θ V1 단독 단일 파일 수정 완료 · 256건 오봉인 0건 · 마지막 12차 좁은 재승인 프롬프트 `GK` 작성 · 코드 기준 `a01e4a64d`)**:
  - **`GJ` → `GK` (`a01e4a64d` · `tools/wad/relax_uma_d3.py` 단일 파일만 수정)**: `gb_theta_uma.py` (`b7230a7b…`) · `run_gb_theta_uma_ibb.sbatch` (`73ab9b9d…`) 바이트 동일·무변경 — `P0-1`(`_extra_state` 접두어 충돌 거부 + `version_only` 예외 외 1:1 키·지문 일치) + `P2-1`(`ndarray` 원시 형상) + `P2-2`(`_metadata` 읽기 미집계) 전건 반영 (`187/187` · `355/355` · `142/142` · 러너 `158/158` · 변이 `57/57` RED · 12개 스위트 256건 오봉인 0건 · `fm_joint` PASS) → `kb/reviews/codex_GK_prompt_dem03_gb_theta_v1_r12_2026_12_15.md` (GO 시 3트랙 전원 GO 완료 → Claude 정본 브랜치 복귀).

- **12-15 14:10 KST (`GK` ✅ V1 단독 최종 GO 수령 · 3대 DFT 트랙 전원 최종 GO 달성 · Claude 정본 복귀 카드 작성)**:
  - **`GK` (DEM 03 θ V1 단독 · 코드 `a01e4a64d` · 프롬프트 `a199865ad`)**: **✅ 최종 GO** (`codex_GK_reply_dem03_gb_theta_v1_r12_2026_12_15.md` · 잔여 P0–P3 0건 · 추가 재승인 불필요 · ZIP `155/155` OK · 기존 256건 + 신규 `gk_extra` 19건 + `gk_read` 80건 = **355건 오봉인 0건** · `gk_extra`/`gk_read` 독립 재현 100% 일치 · `relax_uma_d3` 187/187 · `gb_theta_uma` 355/355 · `gb_csl_bicrystal` 142/142 · 러너 158/158 · 변이 57/57 RED · `preflight` rc=0).
  - **3트랙 전원 최종 GO 완결**: ① `GF` Li₂S 양극 도핑 Stage-0 (`52fb5d5c2`) · ② `GI` DEM 03 2단계 Σ1 이완 (`105308532`) · ③ `GK` DEM 03 θ V1 단독 (`a01e4a64d`).
  - **Claude 정본 복귀 카드 작성**: `kb/projects/handoff_2026_12_15_return_to_origin.md` (`origin/claude/friendly-meitner-lldvar @ 1d3deda75` 대비 완전 직선 무충돌 ff-only 가능 · 7개 트랙 전수 정리 · 최종 이식 번들 검증 완료).

## 7. 일요일 반입 (서브 Claude · 사용자가 'agy 브랜치 반입' 이라고 할 때)

1. `git fetch origin agy/evac-2026-12-09 claude/evac-2026-12-09` → `git log --oneline origin/claude/evac-2026-12-09..origin/agy/evac-2026-12-09` (agy 커밋) 를 이 문서 §6 과 맞춘다 · 사람 (사용자 웹앱 메모 `notes:`) 커밋이 섞였는지 본다.
2. 가상 머지로 충돌을 잰다: `git merge-tree --write-tree origin/claude/evac-2026-12-09 origin/agy/evac-2026-12-09` (서브 브랜치는 agy 분기 뒤에도 스냅숏 · 기록 커밋이 있을 수 있다).
3. 리뷰 (agy 가 바꾼 것만): 도구 = selftest · 실행기 시험 · watch selftest · (P0 · P1 이면) 변이 다시 · 원장 = 결정 digest · 카드는 새 키만 · indent · 값 규율 grep (허브 · open_items · 편지에 W 숫자 없음) · 블록은 가짜 HOME 시험이 저장소에 있는지 · 반박 회신 원문 · 대조표 (agy 처분은 ⚑보조 · 엇갈린 칸은 사용자에게).
4. 서브 브랜치에서 `git merge --no-ff origin/agy/evac-2026-12-09` → 생성 파일은 도구로 다시 (kb/index.md · reviews INDEX) → lint 0 · validate ✅ · convention 0 → push → 대피 카드 §6 · 허브 · open_items 에 '반입' 한 줄.
5. Codex 반박이 그 사이 열렸으면 같은 요청서 (FF · FG) 를 Codex 에 보내고 받은 뒤 대조표를 두 곳판으로 다시 쓴다 (반박 두 곳 규칙).
6. lab worktree 정리는 반입 뒤 사용자: `git -C "$DFT_REPO" worktree remove "$HOME/wt_agy_1209"` · 원격 agy 브랜치는 friendly 복귀 뒤 지워도 된다.

## 8. friendly 복귀 준비

- 순서 = 대피 카드 `kb/projects/handoff_2026_12_09_evacuation.md` ■6 그대로: 복귀 카드 `kb/projects/handoff_<날짜>_return_to_origin.md` (선례 `handoff_2026_12_07_return_to_origin.md` · §0 friendly 세션 프롬프트 · 원격 상태 (마지막 실측 시각) · 바뀐 원장 목록) →
  가상 머지 `git merge-tree --write-tree origin/claude/friendly-meitner-lldvar origin/claude/evac-2026-12-09` → friendly 가 `1d3deda75` 에서 안 움직였으면 friendly 쪽 `git merge --ff-only origin/claude/evac-2026-12-09` 한 줄 ·
  움직였으면 (사용자 웹앱 메모 등) 서브 브랜치에서 먼저 `git merge --no-ff origin/claude/friendly-meitner-lldvar` → 생성 파일 도구로 · litdb 표 · open_items 는 양쪽 행 → 점검 → push → 그 다음 friendly 쪽 ff-only (friendly 에서 rebase · force 금지).
- 복귀 전에: 에이전트 결과가 커밋된 뒤 `kb/projects/handoff_2026_12_09/{agentB,agentC}_wip_snapshot/` 을 지운다 (기록은 git 에 남는다 · 스냅숏 되풀이는 먼저 멈춘다) · agy 반입 (§7) 이 먼저.
- 지금까지 서브에서 바뀐 원장 · 파일 (12-09 · 복귀 카드 목록의 씨앗):
  · `db/governance/decisions.json` +1 — `D-2026-12-09-dem-req03-gb-theta-uma-amend2` (active · 결정 245)
  · θ 카드 새 키 둘 — `⏩_사용자_결정_2026_12_09_후보_0_뒤 ((나) 개정 2 로 · 초안 전)` · `⏩_개정_2_2026_12_09_결과_전 ((나)-ⓐ 두 입계 평균 · 권고대로)`
  · DEM 03 허브 §15 (+ §16 R0 탐침 블록 예정) · K1 문서 '고친 판' 절 (+ 12:56 띄움 기록) · `tools/space/test_k1g8_block.sh` (새)
  · `kb/open_items.md` (머리 · DEM 03 줄 · K1 줄 · 지난 갱신 기록 맨 위 하나) · 대피 카드 §6 · 이 문서 · `kb/projects/handoff_2026_12_09/` (스냅숏 · `wip_snapshot.sh`)
  · ⏳ 에이전트 B · C 결과 커밋 (§2) · agy 반입분 (§6 · §7)
- 원격 상태 마지막 실측 (복귀 카드에 옮길 것): kgy 12-09 13:01 (K1 G8 첫 점 SCF 3 · GPU 11,664 / 24,576 MiB) · 그 밖은 12-09 오전 브리핑 (대피 카드 §5).
