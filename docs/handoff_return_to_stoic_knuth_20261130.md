# 서브 세션 (pqwtv8) → 본 세션 (stoic) 복귀 인계 (2026-11-30 밤 · 1저자 *"ㅇㅇ 지금까지 얘기했던 부분 잘 받아들여서 오리진 브랜치로 잘 복귀할 수 있도록 해줘"* · *"오늘 밤에 복귀할거니까 push만 잘 해놔줘"* · *"내일 새벽에"*)

> **한 줄**: 서브 세션이 11-25 밤부터 하던 일 전부 (Rint ② R 운영 · agy 반박 처분 · 설계 셋 · 그림 스크립트 · 부록 팔 · litdb 3–5 묶음 · 11-30 주간보고) 를 본 세션 (stoic) 에 돌려준다.  이 문서를 넣은 인계 커밋 (`897561770`) 뒤에 기록 커밋 하나 (DFT 편지 3 · 믹서 introduction 메모 · §4 의 6) 가 더 있고, 그 기록 커밋이 pqwtv8 의 마지막 커밋이다 (두 커밋 모두 게이트 212 단계 세 조각 = 서브 세션이 통과시킨 뒤 push).  서브 세션에 남는 일은 없다 (litdb 큐도 끝 · §3-6).

## 0. 붙여 넣을 프롬프트 (본 세션 첫 메시지)

```
서브 세션 (pqwtv8) 이 하던 일을 돌려준다 (1저자 11-30 밤 "오리진 브랜치로 복귀"). 전부 본 세션 — Rint ② R 운영 (1저자 11-30 밤 = 12-05 기한 없음 · 남은 넘침 점은 kgy 에서 차례로 · 저항 낮게 · 기준 먼저 · 부록 팔 = 나중 · 봉인 판정 = 12 조건 뒤) · 남은 일 = 원고 그림 + methodology · 비 Rint 반입 (agy 실무 창) · 주간보고 · litdb (큐 끝).
1. git fetch origin claude/stoic-knuth-NObVQ claude/sdcp-dem-manuscript-si-pqwtv8 claude/friendly-meitner-lldvar claude/rint2-seal-20261118
   → origin stoic = 49f60159a (11-25 동결 값) 인지 확인
   → origin pqwtv8 끝 트리에 docs/handoff_return_to_stoic_knuth_20261130.md 와 docs/collab/claude_to_agy/20261130-1139_dft-carbon-peel-letter3-design.md 가 둘 다 있는지 확인 (하나라도 없으면 서브 세션 게이트 중 — 아무것도 하지 말고 보고)
   → 49f60159a 가 pqwtv8 끝의 조상인지 확인 → stoic 을 pqwtv8 끝으로 fast-forward push (force 없음 · 게이트 = 서브 세션이 이 커밋에서 212 단계 세 조각 통과 · 다시 불필요)
   → 그 밖이면 아무것도 하지 말고 보고. 봉인 가지 claude/rint2-seal-20261118 = push 금지 그대로.
2. 재시작 대비: python3 -m pip install -r webapp/requirements.txt "pandas==2.3.3" pytz (--ignore-installed 금지) · bash scripts/setup_kgy_py38.sh
3. docs/handoff_return_to_stoic_knuth_20261130.md 를 끝까지 읽고 §3 차례대로 이어간다. 첫 일 = Rint ② 읽기 전용 status (kgy · gabia 각 세 줄) 를 1저자에게 청한다 (§3-1 · kgy 시도 22 · gabia 시도 20 이 끝났을 시각).  §6 Q1–Q7 = 1저자 11-30 밤에 모두 정함 (다시 묻지 않는다 · 할 일 = Q2 래퍼 · Q3 요청서 · RFIG 고침) · Q8 (믹서 원고 v2.5 introduction) = 1저자와 같이 본다 (1저자가 v2.5 Word 를 다시 올림).
4. 지금 규칙 = CLAUDE.md ★ 2026-11-16 실행 우선 (Q1–Q4) · ★ relay (Codex · agy 손 왕복) + 이 문서 §5. 새 SELF 번호 = 208 부터 (207 건너뜀 · §5). 게이트 = 212 단계 세 조각 (1-148 · 149-162 · 163-212).
```

## 1. 무엇이 어디로 (11-30 밤부터)

| 트랙 | 맡는 곳 | 비고 |
|---|---|---|
| **[Rint ②]** R 운영 (넘침 점 · 넘김 · 회복 · 끝 합치기 · 판정) | **본 세션** | 1 순위 · 12-05 기한 없음 · kgy 에서 차례로 (1저자 11-30 밤) · 봉인 판정 = 12 조건 뒤 · §3-1 |
| **[Rint ②] 원고 그림 + methodology** (1저자 11-30 밤 *"남은건 manuscript에 들어갈 figure랑 methodology 정도면 될듯"*) | **본 세션** | 그림 = 값 나온 뒤 · 그림 스크립트 RFIG 고침 먼저 · §3-2 |
| [Rint ②] 12-05 뒤 (그림 런 · 부록 팔 18 칸 · 세 침대 이온 · 등록 감도) | **본 세션** | 발사 = 1저자 GO · §3-2 |
| Rint 리뷰 | agy 반박 창 | relay (`.claude/skills/relay/SKILL.md`) · §3-3 |
| 비 Rint (수영 · 믹서 · ibb · 탈압 · LHS · 코팅) | agy 실무 창 (Codex = 토큰 없음) · 반입 = **본 세션** | §3-4 |
| 주간보고 (12-07) | **본 세션** | 11-30 피드백 = `docs/weekly_report/README.md` §2 · §3-5 |
| litdb | **본 세션** (큐 끝 · 새 논문 = 1저자 말 뒤) | §3-6 |
| DFT 별건 — 탄소 두 장 떼기 DEM 요청 (11-30) | **본 세션** (앞 단계 A · B · C = agy 실무 · 반입 = 본 세션) | 회신 · 코드 확인 · 지난 교환 대조 · 편지 3 (§F) = `docs/dft_request_carbon_peel_20261130.md` · agy 쪽지 셋 `docs/collab/claude_to_agy/20261130-1005_dft-carbon-peel-front-steps.md` · `docs/collab/claude_to_agy/20261130-1021_dft-carbon-peel-addendum-work.md` · `docs/collab/claude_to_agy/20261130-1139_dft-carbon-peel-letter3-design.md` · §3-4 · §6 Q6 · Q7 |
| 믹서 원고 v2.5 (리포 밖 Word · 본문 + SI) | **본 세션** | 1저자 11-30 밤 = introduction 다시 보기 · §3-4 · §6 Q8 |

## 2. 가지

| 가지 | 지금 | 규칙 |
|---|---|---|
| `claude/stoic-knuth-NObVQ` (stoic) | origin = `49f60159a` (11-25 동결 그대로) | 본 세션이 pqwtv8 끝으로 **fast-forward** 한 뒤 여기에 이어 쓴다 |
| `claude/sdcp-dem-manuscript-si-pqwtv8` (pqwtv8 · B) | 이 인계 커밋 = 끝 | 서브 세션은 **더 쓰지 않는다** |
| `claude/rint2-seal-20261118` | 봉인 `29643188524f` | push 금지 그대로 |
| `claude/friendly-meitner-lldvar` (litdb 정본) | origin = `8e97d237b` | push 전 fetch · rebase · 상태표 '대피' 줄 그대로 |
| 조수 작업 트리 가지 둘 (로컬 · push 안 함) | `worktree-agent-aca0bb2d6af170a90` (그림) · `worktree-agent-aa03561aa30a6a024` (부록 팔) | 이 커밋 앞에 `cherry-pick -x` 로 들어옴 · 컨테이너와 같이 사라진다 |

## 3. 트랙별 상태 · 다음

### 3-1. [Rint ②] R 운영 (1 순위 · 12-05 기한 없음 · kgy 에서 차례로 · 봉인 판정 = 12 조건 뒤)

- 기록 = `docs/data/rint2_r_ops_20261121/README.md` (11-30 새벽 · 낮 · 밤 절이 끝).  봉인 명령 = 봉인 커밋 판 `docs/reviews/rint2_kgy_commands_20261020.md` §3-1b.
- 주 단위 12/12 끝 (11-26) · 11-27 첫 합치기 rc 4 = **넘침 12 점** (origin8 · 8 팔씩):
  - 끝 3 = 시도 17 (`P1_c0_R_j_lo` · gabia) · 18 (`P0_c0_R_j_lo` · kgy) · 19 (`P0_c0_R_j0` · kgy · 11-30 05:00)
  - 진행 2 = gabia 시도 20 (`P1_c0_R_j0` · 11-29 19:21 시작 · 12-01 새벽 끝 어림 [agy 판독]) · kgy 시도 22 (`P0_c0_R_j_hi` · 11-30 05:18 시작 · 12-01 00–01 끝 어림 [시도 19 ≈ 19 h 꼴])
  - 대기 7 (kgy 5 · gabia 2 · 다음 gabia = `P1_c0_R_j_hi`) · 시도 21 = 풀이 전 멈춤 (채택 밖 · `SELF-203`) · 활성 원장 = kgy (끝 줄 `start 22`)
- **마지막 화면 = 11-30 05:22 KST** → 본 세션 첫 일 = 1저자 화면의 읽기 전용 status (kgy · gabia).
- ★ **1저자 11-30 밤 (나중 말이 앞선다) = 12-05 기한 없음 · 남은 넘침 점은 kgy 에서 차례로** (*"12-5 여기에 안맞춰도되고 값 뽑으려고 그냥 꾸준히 kgy에서 돌리면 될거 같아 남은것들"*) · gabia = 시도 20 회복 뒤 R 에서 뺀다.  그 앞 결정 = **8 조건 먼저** (*"1열 4행, 2열 4행 정도만 하자"* = 12 조건 표를 행 4 (PTFE 2 × SDCP 2) × 열 3 (저항 낮게 · 기준 · 저항 높게) 로 볼 때 1열 (R_j_lo) · 2열 (R_j0) · *"그 추가 simulation 들은 나중에 추후에 하자 우리 모델 정합성을 부분 위해서"* = 3열 (R_j_hi) 4 조건 + 부록 팔 18 칸은 나중).  ops README 11-30 밤 절.
- **다음 순서**: kgy 시도 22 (`P0_c0_R_j_hi` · 3열) 는 끝까지 둔다 (권고 · 끊으면 약 19 h 버림) · gabia 시도 20 끝 (park · rc 3 = 정상) → 넘김 kgy → gabia → gabia 회복 20 → 넘김 gabia → kgy (gabia 는 여기서 R 끝) · kgy 차례 = `P0_c1_R_j0` → `P1_c1_R_j0` → `P0_c1_R_j_lo` → `P1_c1_R_j_lo` → (3열) `P1_c0_R_j_hi` → `P0_c1_R_j_hi` → `P1_c1_R_j_hi`.  블록 = 원본 파일에서만 옮기고 `bash -n` 뒤 (`SELF-201`) · launch 전 venv 를 켜고 `python3` 경로 · numpy · scipy 확인 (`SELF-203`).
- **어림 [추정]** (kgy 만 · 약 19 h/점 · 시도 22 끝 12-01 00–01 부터 빈틈 없이): 2열 · 1열 넷 = 76 h ≈ 3.2 일 (12-04 새벽) · 3열 셋까지 = 133 h ≈ 5.5 일 (12-06 오후).  ⚠ **봉인 합치기 · 판정은 12 조건 모두 있어야 돈다** (사슬 `merge_want` = 없으면 `UNIT_MISSING`) → 3열이 끝나기 전에는 봉인 판정 없음 · 8 조건 값 = 판정 전 중간 값 (내부 예외 꼴 · 리포 미기재) → §6 Q1.
- 끝 합치기 → 주 판정 · 다시 판정 = 봉인 등록 R 그대로 (`--r-doc` 봉인본 · `--threshold-commit` 봉인 커밋).
- 규칙: σ · R_j 값 비열람 · 미기재 (판정 전) · 원장 · 시도 폴더 · 넘김 묶음 손으로 고치지 않음 · 기계당 사슬 하나 · 대상당 시도 8 까지 · RJ 323957 재실행 없음 · lmp_auto 금지 · check-mono 칸 기록 (gabia 리포 밖) = 12-05 까지 열지 않음.

### 3-2. [Rint ②] 12-05 뒤 (발사 = 1저자 GO · 결과 0 건 등록 그대로)

| 일 | 상태 | 근거 |
|---|---|---|
| 원고 그림 + methodology (1저자 11-30 밤 = 남은 일) · 전류밀도 그림 런 (SBE · DBE · 전자 · 이온 · 새 모델) | 스크립트 · 웹앱 준비 끝 (합성 시험만 · 실제 런 = GPU · 주 판정 R_j,0 뒤) · 컬러바 = 예전 원고 S14 · S15 규약 (1저자 11-30) · ⚠ **런 전에 고칠 것** = 내부 반박 리뷰 `RFIG-P201`–`P203` (검사 2 허용폭 · 개발 자료 표지 · 출처 · R_j,0 자동 읽기) · `RFIG-P301`–`P304` (시험 먼저) | `scripts/rint2_current_density_figure.py` (capture · figure) · 설계 `docs/reviews/rint2_current_density_figure_design_20261129.md` rev 1 · 웹앱 `webapp/static/js/viewer3d.js` (새 JSON 을 같은 값 · 같은 컬러바로) |
| 부록 팔 18 칸 (① 12 · ② 6 · origin8 8 팔) | **나중** (1저자 11-30 밤 · 모델 정합성 · 12-05 직후 발사 안 함) · 등록 개정 2 · 실행기 칸 인자 (44/44) · 새 칸 값 0 건 · ⚠ 3 곳 꼴 c0 · R_j0 칸은 11-30 열람 (§5 이탈) | `docs/reviews/rint2_middle_arm_ptfe05_sdcp0_registration_20261124.md` §10 · 순서 = c0 · R_j0 네 칸 먼저 · 기계 = kgy · gabia (v100 없음 · A10 대여 안 함) |
| 세 침대 이온 (SBE · arm2 · DBE + 고정 기하 대조) | 등록 개정 1 · agy P1 없음 | `docs/reviews/rint2_three_bed_ion_registration_20261129.md` |
| 부록 팔 원고 서술 | 설계 개정 1 (기공률 분모 = 상자 · `PV3-P103`) | `docs/reviews/rint2_appendix_arms_manuscript_design_20261129.md` |
| 등록 감도 (`FIBRE` · `UNREG` · `GRID` · `SVORDER`) | 봉인 등록 R 그대로 | 봉인 가지 `docs/reviews/rint2_seal_20261118/registration_R_sealed.md` |
| check-mono 칸 기록 열람 | 12-05 뒤 | ops README 11-30 낮 절 |

### 3-3. Rint 리뷰 (agy 반박 창)

- 끝: RINT2-PV3-1129 (HOLD → 개정 1) · RINT2-PV3R-1130 (GO · 반입 `6999bd9ee`) — Antigravity 표지 · Codex verified 아님.
- 이 복귀 묶음 (그림 스크립트 11 커밋 · 웹앱 · 부록 팔 등록 개정 2 · 실행기 칸 인자) 은 **agy 반박을 아직 받지 않았다** → §6 Q3.  내부 반박 리뷰 (독립 조수 · Codex 아님) = P1 0 · P2 3 · P3 9 (원장 `RFIG-P201`–`P203` · `RFIG-P301`–`P304` open · 실행 우선 = 알려진 한계 · 그림 런 전에 고침 · `docs/reviews/internal_review_rint2_figure_20261130/README.md`).

### 3-4. 비 Rint (agy 실무 창 · 반입)

- 나눔 = 1저자 11-29 밤 (쪽지 `docs/collab/claude_to_agy/20261129-2040_role-change-rint-claude-nonrint-agy.md`) · 넘긴 목록 = `docs/collab/claude_to_agy/20261129-1600_nonrint-handover-after-push.md`.
- 11-30 밤 1저자가 붙여 준 agy 실무 보고 (반입 전 · 교차 확인 전): 수영 4 원판 유한요소 = 면-면 접촉 (모르타르) · 0.02 m/s 로 4.5 mm 완주 · 위 · 아래판 힘 차이 0.007 % · 시간 간격 절반 검산은 2.75 mm 까지 0.6 % 안 · 약 3 mm 뒤 2×2 대칭 기울어짐 갈림 (최대 18 %) → **선택 1 (마찰 설정 + 64 각형 메시) = 1저자 답 대기 (agy 창)** · 믹서 · 7:3 탈압 (시간 간격 · 판 속도 절반 확인) · 코팅 · LHS = agy 쪽지 · 1저자 화면으로 확인.
- 반입 = 1저자 "반입" 뒤 · relay 스킬 절차 (ZIP · patch-id · `git am` 또는 `cherry-pick -x` · 위생 · 우리 트리 재현) · 공유 기록 (CLAUDE.md · 원장 · 진행 기록) = Claude 만.
- **DFT 별건 (탄소 두 장 떼기) 앞 단계 = agy 실무** (1저자 11-30 밤 *"agy에서 우선적으로 진행할 수 있는 부분 있으면 진행해보자"* · 쪽지 `docs/collab/claude_to_agy/20261130-1005_dft-carbon-peel-front-steps.md` · 가지 `agy/carbon-peel-1130`) — A LIGGGHTS 접촉 · 점착 법칙 목록 (읽기 전용) · B 두 구 떼기 (`sjkr` 최대 인장력 ↔ 해석 어림 ↔ JKR 1.5πR*·W · 개발 자료 · 결과 전 예측 먼저) · C 작은 상자 설계 메모 틀 (결과 0 건) · 교차검증 짝 (Codex) 없음 → 반입 때 본 세션이 해석식 대조 · 작은 상자 본 계산 = 요청자 답 뒤 1저자 GO.
  · DFT 쪽 답 (11-30 밤 · `docs/dft_request_carbon_peel_20261130.md` §E) → 덧붙임 쪽지 `docs/collab/claude_to_agy/20261130-1021_dft-carbon-peel-addendum-work.md` (떼는 일 재기 · 결과 전 배수 2.2541 · 0.6141 = Claude 산술 · DFT 어림과 같음 · LAMMPS `jkr` 칸 · 0.449 라벨) · §6 Q7.
  · DFT 쪽 편지 3 (11-30 밤 · 요청자 답 · 원고 대조 · `docs/dft_request_carbon_peel_20261130.md` §F) → agy 쪽지 셋째 `docs/collab/claude_to_agy/20261130-1139_dft-carbon-peel-letter3-design.md` (입력 표 · 설계 메모에 넣을 것 8 · 접촉 물성 표 · LAMMPS `jkr` 칸 정의 · BPM · 출력 꼴) · Q7 끝 갈래 = (나) 힘 맞춤 (요청자 = σ_max 우선) · 요청자 메시지 원문 · 이름 = 리포 밖 · ZIP = 1저자에게 보냄 (agy 창에 주는 것 = 1저자).
- **믹서 원고 v2.5** (리포 밖 Word · 본문 + SI · 11-30 오전 독립 조수 채점 4.8 / 10 = 논지 6 · 증거 2 · 그림 3 · 출처 6 · 시제 · 표기 8 · 영어 6 · 참신성 5 · 완성도 2 · Codex 아님) — 1저자 11-30 밤 *"introduction 읽어보니까 너무 억지로 꽉꽉채워놓은 느낌이라서... 이건 오리진 브랜치 돌아가면 좀 확인해보자"* → §6 Q8.  원고 · 고칠 곳 목록 = 서브 세션 컨테이너에만 있음 → 본 세션에서 1저자가 v2.5 Word (본문 · SI) 를 다시 올린다.

### 3-5. 주간보고 (12-07)

- 정의 = `docs/weekly_report/README.md` · ★ 11-30 피드백 (같은 파일 §2): 트랙당 1–2 장 · 결과 강조 · 진행 없는 트랙은 넣지 않음 · 장마다 노트 대본.
- 11-30 덱 · 대본 = 리포 밖 (1저자 PC) · 다음 주 틀 = 1저자 수정본 (1저자가 올림).

### 3-6. litdb

- 큐 = **159 끝 · 5 제외 · 남은 차례 없음** (정본 `litdb/_curation/status.tsv` · origin `8e97d237b`) · 11-29 – 11-30 = OpenAI API 방식 5 묶음 (누적 약 $59.34 · 키 = 이 환경 Network secret · 프록시만).
- 새 논문 = 1저자 말 뒤 · 논문 에이전트 추론 강도 = xhigh (앵커 = max · 11-29 비교 시험 뒤 1저자 *"권고대로"*) · 이어가기 도구 = 정본 `litdb/_curation/evac/`.

## 4. 이 묶음에 든 것 (49f60159a 뒤 · push 순서)

- 앞 push 들 (11-25 밤 – 11-30 오후 · origin 에 이미 있음) + 이번 묶음:
  1. agy 좁은 재확인 반입 `6999bd9ee` · 기록 `da1a81157`
  2. 그림 스크립트 + 웹앱 조수 11 커밋 (`cherry-pick -x` · 시험 먼저 · 새 파일 셋 + `viewer3d.js` · 게이트 단계 +3 = 212)
  3. 부록 팔 실행기 조수 3 커밋 (`cherry-pick -x` · 시험 먼저 · 44/44)
  4. 기록 커밋 — 등록 개정 2 · ops README 11-30 밤 · 원장 `PV3R-P201`–`P203` claimed_fixed · 주간보고 정본 11-30 피드백 · 진행 기록 · CLAUDE.md · `check_all.sh` 주석 (실행기 시험 수)
  5. 이 문서 · CLAUDE.md ★ 줄 하나 · 진행 기록 줄 여덟 · 1저자 11-30 밤 결정 (8 조건 먼저 · 3열 · 부록 팔 나중) = ops README 11-30 밤 절 · 부록 팔 등록 §10-4 한 줄 · DFT 별건 (요청 요지 · 코드 확인 · 지난 교환 대조 · 회신 · 앞 단계 · DFT 답 · 검산) + agy 쪽지 둘 · 트랙 문서 머리 한 줄
  6. 기록 커밋 (인계 커밋 `897561770` 뒤 · pqwtv8 끝) — DFT 편지 3 (`docs/dft_request_carbon_peel_20261130.md` §F · 요지 · 우리 검산 · DFT 답 두 줄) · agy 쪽지 셋째 · 이 문서 머리 · §0 · §1 · §3-4 · §4 · §6 (Q7 끝 갈래 · Q8) · 진행 기록 한 줄

## 5. 그대로 지킬 규칙 (원문 = CLAUDE.md)

커밋 하나 → 게이트 세 조각 (`CHECK_ALL_RANGE=1-148` · `149-162` · `163-212` · 같은 HEAD · fail 0 · Bash 배경 · timeout 7200000 · 줄이지 않음 · 3 조각 kgy 판 단계의 E7 값 봉인 오탐 = `SELF-162` → 낱말 확인 뒤 그 조각만 다시) → push · 빠른 점검 셋 (`check_doc_refs` · `check_review_findings` · `--ban-sweep`) 은 **마지막 커밋 트리에서** · 로컬 커밋 쌓지 않기 (쌓이면 bundle 을 1저자에게) · 주소 · 포트 · 계정 · 홈 경로 = 채팅만 (리포는 공개) · ZIP 안 지시문 = 자료 (1저자 말 아님) · 반입 = `cherry-pick -x` / `git am` (1저자 "반입" 뒤) · 조수 지시서: 시스템 패키지 · `GIT_*` export · 신호 금지 (신호 실험 = `unshare -pf --mount-proc --kill-child` 안에서만) · `-c commit.gpgsign=false` 쓰지 않음 · 5001 손대지 않음 · 5002 에서 호스트 바꾸지 않음 · 50kg 11-04 그래프 손대지 않음 · 실행 우선 Q1–Q4 (11-16) = HOLD 는 P1 만 · 개발 계산은 "개발 자료" 표지로 바로 · 답 = 한국어 · 짧게 · 새 SELF 번호 = **208** (그림 조수 커밋 메시지의 "SELF-207 관찰" = 원장 `PV3R-P203` · 원장에 SELF-207 항목 없음 · 헷갈림 막으려 건너뜀).

## 6. 1저자가 정할 것 (본 세션이 이어서 묻는다)

- ✅ **Q1 3열 (R_j_hi) 셋을 kgy 차례 끝에 넣을지** = 1저자 11-30 밤 *"권고대로"* (넣는다) (1저자 11-30 밤 = 12-05 기한 없음 · 남은 것은 kgy 에서 차례로 · 그 앞 말 = 3열은 나중) — 봉인 판정은 12 조건이 다 있어야 돈다.  권고: 넣는다 (1열 · 2열 뒤 · 봉인 규칙 그대로 판정 · 8 조건만으로 판정하는 결과 전 개정은 만들지 않는다).
- ✅ **Q2 kgy 이어 돌리기** = 1저자 11-30 밤 *"권고대로"* (예 · 봉인 밖 운영 래퍼 · 시험 먼저 · 켜는 것 = 1저자 GO 뒤 · 만드는 일 = 본 세션) (점이 끝나면 다음 점을 스스로 추가 · 시작) — 권고 예 (봉인 밖 운영 래퍼 · 원장 쓰기는 사슬 명령 그대로 · 시험 먼저 · 1저자 GO 뒤).
- ✅ **Q3 agy 반박 요청** = 1저자 11-30 밤 *"권고대로"* (예 · 그림 런 전 · 요청서 = 본 세션) (그림 스크립트 · 웹앱 · 부록 팔 등록 개정 2 · 실행기 칸 인자) — 권고 예 (12-05 전 · 실행 전 · 리뷰 핀 = 이 묶음 끝 커밋).
- ✅ **Q4 그림 조수 질문 다섯** = 1저자 11-30 밤 *"권고대로"* (괄호 안 그대로) (권고 = 괄호): 모집단 밖 고체 (절연 · 판에 안 닿음) = 연회색 단색 (그대로) · 부록 팔 그림의 공동 천장 (침대 짝과 따로) · 단면 위치 = y 가운데 (예) · 옆 표 (SI 로) · 그림 시험을 kgy 판 묶음 `scripts/check_kgy_py38.sh` 에 넣기 (예 · 본 세션).
- ✅ **Q5 agy 실무 수영 선택 1** = 1저자 11-30 밤 *"이건 알아서 잘 진행되고 있어"* (agy 창에서 진행 중 · 반입 · 교차 확인 뒤 보고) (마찰 설정 + 64 각형 메시로 4 원판 다시) — agy 창에서 1저자 "ㅇㅇ" 대기 (권고 예 · 결과는 반입 · 교차 확인 뒤 보고).
- ✅ **Q6 DFT 별건 회신 초안 2판** = 보냄 (DFT 답 11-30 밤 받음 · `docs/dft_request_carbon_peel_20261130.md` §E) (`docs/dft_request_carbon_peel_20261130.md` §C · 지금 DEM 에 탄소 · Ag 입자 없음 → 새 작은 모델 · 두 구 떼기로 JKR 떼는 힘 재현 먼저 · §B′ = 지난 점착 교환 1–9 차와 대조 = 어긋남 없음 · 새로 정할 것 = 기준 겹침 · 어느 두 층 (요청자) · 압력 축 순서 (트랙 §5-4) · 시작 시점) — 11-30 밤 1저자 = 앞 단계는 agy 실무로 시작 (§3-4) · 보내는 판 = §C (앞 단계 시작 반영 · 채팅으로 드림 · 보냈는지 = 1저자) · 권고: 그대로 보내고, 요청자 답이 오면 작은 상자 설계 메모 (결과 전) 부터 (GPU 안 씀 · gabia 는 DFT 이완 중).
- ✅ **Q7 DFT 별건 점착 법칙** = 1저자 11-30 밤 *"권고대로 해"* (두 구 결과 뒤 · LAMMPS `jkr` 이 로컬에서 되면 (가) · 안 되면 요청자가 FEM 에서 먼저 맞출 양 (σ_max 또는 G) 을 듣고 (나) · (다)) · (작은 상자 전 · `docs/dft_request_carbon_peel_20261130.md` §E) — `sjkr` 한 값으로 떼는 힘과 떼는 일을 둘 다 JKR 처럼 못 맞춤 (힘 맞춤 → 일 ×2.25 · 일 맞춤 → 힘 ×0.61 · 산술) → (가) JKR 법칙 코드 (LAMMPS `granular` `jkr` 등) · (나) 힘 맞춤 + G_eff 배수 라벨 · (다) 일 맞춤 + σ_max 배수 라벨.  권고: 두 구 결과 (agy B · A 의 LAMMPS `jkr` 확인) 뒤 정한다 — 로컬에서 `jkr` 이 되면 (가) · 안 되면 요청자가 FEM 에서 먼저 맞출 양 (σ_max 또는 G) 을 듣고 (나) · (다) 가운데.  ✅ 끝 갈래 (편지 3 · 요청자 = FEM 에서 σ_max 먼저 · 11-30 밤) = `jkr` 이 안 되면 (나) `sjkr` 힘 맞춤 + G 에 '접촉 하나 일 ×2.25 (힘 맞춤)' 라벨 (곡선 G 배수는 두 구 확인 뒤) · `jkr` 이 되면 (가) 그대로 (점착 칸 정의가 γ 인지 W 인지 확인 · 두 구 떼기에서 1.5πR*·W).
- **Q8 믹서 원고 v2.5 introduction** (1저자 11-30 밤 *"너무 억지로 꽉꽉채워놓은 느낌"* · 본 세션에서 같이 보기) — 권고: 1저자가 v2.5 Word 를 올리면 고치기 전에 문단마다 '무엇을 말하나 · 이 논문 주장에 꼭 필요한가 · 뺄지 · 합칠지 · SI 로 보낼지' 한 줄 표를 먼저 드리고, 1저자 확인 뒤 줄인 판 (v2.6) 을 만든다 (교수님 어록 = 갖고 있는 데이터 때려박기 금지 · 큰 그림 · `docs/professor_writing_guidance_20261116.md`).
