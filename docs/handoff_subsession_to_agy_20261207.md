# 서브 세션 → agy 실무 인계 — 원래 가지로 넘어가기 전 (2026-12-07 · 1저자)

- **1저자 12-07 (그대로)** — *"여기서 진행하던것들 오리진 claude branch 넘어가기전에 agy 실무에서 진행할거거든 관련해서 잘 프롬프트 짜주고 여기서 반입을 하고 다시 원래 브랜치로 넘어가는 프롬프트를 내일 짜주면 돼"*
- **순서** — ① 오늘 = agy **실무 창**이 §2 를 이어받는다 (agy 로컬 가지 · push 없음) → ② 내일 = 1저자가 agy 의 Claude 인계 ZIP 을 이 서브 세션에 올려 "반입" → Claude `cherry-pick -x` (patch-id 대조) → ③ 같은 날 Claude 가 복귀 인계 (`docs/handoff_return_to_stoic_knuth_<날짜>.md`) + 본 세션에 붙여 넣을 프롬프트를 쓴다.
- **이 기간 편성** — 실무 = agy 실무 창 · 반박 = 1저자가 정할 때만 (§2 의 일은 개발 자료 · 등록된 규칙 판독이라 기본 없음) · Claude (이 서브 세션) = 오늘 남은 초안 두 묶음 push (§2-5) + 내일 반입 · 공유 기록 · Codex = 말 없음.
- 앞 인계 (agy → Claude 총괄 인계 v2 · 12-06) = `docs/reviews/agy_master_handoff_20261206/` — 그 뒤 12-06 저녁 ~ 12-07 에 이 세션이 한 일만 §2 에 적는다.

## 1. 가지 · 핀

| 가지 | 지금 | agy 실무 |
|---|---|---|
| Claude 작업 가지 `claude/sdcp-dem-manuscript-si-pqwtv8` | 이 인계를 넣은 커밋 = **바탕 핀** (프롬프트에 SHA) | 읽기만 · 여기서 `agy/handoff-1207` 를 만든다 |
| 동결 가지 `claude/stoic-knuth-NObVQ` | `b94144fb8` — ⚠ 작업 가지의 조상이 아니다 (stoic 에만 웹앱 커밋 넷 `a1e1636a9` · `c219efc4c` · `6599e027f` · `b94144fb8` · 작업 가지에는 사후 등재 `14a6e501f` 뿐) · `[12-07 덧붙임]` 12-07 낮 stoic 에 웹앱 커밋 둘 더 (`5b59e1589` · `62cac4b2e` · Fig5a · 같은 계정 · 12-05 넷과 같은 꼴) → stoic 끝 = **`62cac4b2e`** (웹앱 커밋 여섯 · 사후 등재 = §6 덧붙임 커밋) · push 직전 확인 기준 = `62cac4b2e` → 내일 복귀 = fast-forward 불가 · 합치는 법 = 1저자 (내일 인계에서) | 쓰지 않는다 |
| 봉인 `claude/rint2-seal-20261118` | 그대로 | 쓰지 않는다 |
| agy 가지 `agy/handoff-1207` | 새로 | 여기에만 로컬 커밋 · 커밋 제목 앞에 트랙 (`suyoung-2d:` · `wad-23r:` · `suyoung-3d:` · `mixer-b2:` · `ibb:`) |

- **예외 (충돌 0 약속)** — 오늘 Claude 가 작업 가지에 더 넣을 수 있는 것 = 코팅 3A-0 사전등록 r3 · W_ad 트랙 B 사전등록 r2 두 묶음뿐 (그 문서 · 그 증거 폴더 · agy 반박 요청서 · 원장 · 진행 기록).  agy 실무는 이 파일들을 고치지 않는다 → 내일 반입 때 겹치는 파일 0.
- 공유 기록 (CLAUDE.md · `docs/reviews/findings.json` · `docs/session_20260923_progress.md`) = Claude 만.  agy 는 쪽지 (`docs/collab/agy_to_claude/YYYYMMDD-HHMM_<주제>.md` · UTC · 새 파일) 에 '원장에 넣을 것' 을 적는다.

## 2. 이어받을 일 (12-07 11:30 KST 기준)

| # | 트랙 | 지금 | agy 실무가 할 일 | 끝 기준 | 1저자가 정할 것 |
|---|---|---|---|---|---|
| 1 | **수영 2D K02 탈압 12 팔** | hit2 CPU 에서 **도는 중** (12-07 오전 발사 · 핀 `7b311b1e5` · `--workers 12 --same-machine-as-a2c` · 100 걸음 교차 대조 = A-2C 기록과 비트 같음 · g12 ≈ 1–1.4 h · g16 ≈ 2.4–2.7 h [추정]) | 끝 표시 뒤 돌려받기 블록 (§3-1) → 받은 묶음 검사 (tgz sha256 · 12 팔 `arm_receipt.json` · 핀 sha256 · 교차 대조 · `k02ul_summary.json` status · 묶음 · TECH 팔 사유) → 기록 폴더 `docs/data/suyoung_2d_k02ul_20261207/` (요약 JSON · 영수증 · 로그 끝 30 줄 · 경로 가림 · trace 는 넣지 않음) + README (러너 판정 그대로 · 결정안 r1 §3 처분 · 표지 '개발 자료 · A/F 상대 비교 전용 · 탈압 값 아님') | 로그 끝 `[K02UL …] 묶음 = …` 줄 · 러너 rc 0 · 묶음이 `K02UL_TECH` 면 판정 없음 (시드 줄 = 참고값) | 결과 뒤 다음 단계 (결정안 §3 '이 런이 가를 수 있는 것') · TECH 팔을 다시 돌릴지 |
| 2 | **W_ad 23 런 재확정** (W23-02b · 재실행 없음) | ibb 시험 35 끝 (잡 397593 · 팩 v8.1 · Ran 35 OK · TEST-STANDIN 0) · ③ 잡 (반환 tar 연속 확인 → 재확정 → 범주 칸) = 12-07 블록 드림 · **발사 여부 [미확인]** | 발사 여부 확인 (§3-2 첫 블록) → 안 띄웠으면 §3-2 → 끝 기준 확인 → 돌려받기 → 검사 (원 폴더 무변경 · 범주 칸 · sha256) → 기록 폴더 `docs/data/wad_23run_refin_w2302b_20261207/` (아래 ⛔ 지킴) | `CONTINUITY_OK` · `REFINALIZED_W23_02B` `verified=23/23` · `lammps_runs=0` · `refin_rc=0` · `SOURCE_UNCHANGED` · 범주 칸 `확인 필요 = 0` — 하나라도 다르면 멈추고 화면 그대로 1저자에게 | **판정 열람 GO** (7C 브래킷 · 6C 강도비 · 결합) · 등록 §10 열린 질문 |
| 3 | **수영 3D Wave 1C** (M3 `full_mpm` 9 팔 · GPU) | Claude R4 독립 리뷰 `PRE_GPU_GO` (조건부) + agy §5 PC 확인 100 % PASS (12-06 · `PROBE_EXPECT_FAIL=0`) · GPU 협의 대기였음 → 12-07 1저자 = **ibb 의 비는 3090 = DEM 쪽** (`docs/ibb_gpu_20261203/README.md` §13) | 1저자가 'Wave 1C = ibb' 를 정하면: 제출 블록 (§3-3 꼴 · 지킬 것 다섯) · 끝 판정 기준을 먼저 적고 · 잡 맞춤 watch (`watch -n 30`) · 환경 판 기록 (python · numpy · taichi · cupy · 드라이버) · 표지 '개발 자료 · ibb 첫 실행' · **kgy Wave 1B 와 같은 입력 1 팔 대조 먼저** (ibb README §6) → 9 팔 → 회수 · 판독 (사전등록 게이트 그대로) | 사전등록 `docs/reviews/suyoung_3d_wave1c_m3_qual_20261204/preregistration.md` 의 게이트 · TECH 기준 · `--confirm-pre-gpu-go` 가드 | ibb 투입 GO · 장 수 (한 노드 1–4) · 대조 1 팔 먼저 (권고 = 예) |
| 4 | **믹서 B2S4** (w3 · seed 104395301) | ibb CPU 잡 393709 (B2S4U) · 393710 (B2S4C) **도는 중** (12-06 ~12:15 KST 제출 · 예상 26–28 h · 48 h 한도) | 끝나면 회수 · 봉인 (B2S2 · B2S3 와 같은 꼴 · `docs/reviews/agy_supp_20261206/04_mixer_b2/`) → B2 3-seed 판독 = `docs/reviews/mixer_b2_multiseed_20261202/preregistration.md` 그대로 (B2S4 완주 전 B2S2 조기 판독 금지 · 지켜 왔음) | 사전등록의 판독 규칙 · TIMEOUT 이면 B2S3 처럼 TECH 봉인 | 판독 뒤 다음 단계 |
| 5 | **코팅 3A-0 사전등록 r3 · W_ad 트랙 B (요청문_03) 사전등록 r2** | Claude 조수가 이 세션에서 초안 중 (코팅 r3 = agy COAT3A0-R2-1207 HOLD 처분 · 트랙 B r2 = agy REQ03B-R1-1207 HOLD 처분 A안) | **고치지 않는다** — Claude 가 끝나는 대로 작업 가지에 push 하고 agy **반박 창** 프롬프트 (COAT3A0-R3-1207 · REQ03B-R2-1207) 를 1저자에게 준다 | — | 반박 판정 뒤 다음 회차 주인 (내일 반입 때) |

- **⛔ W_ad 판정 지표는 열지 않는다** — 돌려받은 묶음 안의 `wad_followup_refinalized_summary.json` · `wad_followup_refinalized_report.md` · 팔 폴더의 평가 · 판정 칸 (7C 브래킷 · 6C 강도비 > 2.0x · 결합 판정) 은 1저자 '판정 열람 GO' 전에 열지 않는다.  범주 칸은 `docs/reviews/wad_23run_w2302b_amendment_20261207/server/w23_cond1c.py` 출력으로만 보고, 등록 §5 의 이미 본 값 밖을 새로 열지 않는다.  리포에 넣는 것 = 화면 다섯 줄 (§3-2) · 범주 칸 출력 · sha256 목록 · 원 폴더 전후 지문 (판정 칸이 있는 파일은 GO 뒤).
- 원장 (Claude 가 반입 때 다룸 · agy 는 쪽지에만): 수영 2D `K02R-P201` · `K02R-P301` (알려진 한계) · `SELF-226` · W_ad `W23D-01` (조건부 GO · 조건 1 (b) 연속 확인 · (c) 범주 칸이 남음) · `W23B-P201`–`P204` · `W23B-P301`–`P303` (알려진 한계) · 코팅 `C3R2-S3` · `C3R2-P201` · `C3R2-P301` · 트랙 B `RQ3BR-P101` · `RQ3BR-P201`–`P204` · `RQ3BR-P301`–`P303` · `RQ3B-P202`.
- 근거 문서: 수영 2D = `docs/reviews/suyoung_2d_k02_runner_20261207/README.md` (§2 운영 주의 · §4 돌려받는 법) · `docs/reviews/suyoung_2d_k02_runner_20261207/independent_check_20261207.md` · 결정안 r1 `docs/reviews/suyoung_2d_k10g24_k02unload_decision_20261206.md` / W_ad = `docs/reviews/wad_23run_w2302b_amendment_20261207/registration.md` (§8 · §11) · 서버 보조 셋 `docs/reviews/wad_23run_w2302b_amendment_20261207/server/` (`w2302b_refin_job.sh` = 12-07 채팅 블록과 바이트 같음 · `w23_continuity.py` · `w23_cond1c.py`) · agy W23B 판정 `docs/reviews/agy_review_w2302b_amendment_20261207.md` / 수영 3D = `docs/reviews/agy_master_handoff_20261206/claude_reviews_1206/wave1c_r4_REVIEW.md` / ibb = `docs/ibb_gpu_20261203/README.md` §13.
- 이 인계에 넣지 않은 것: Rint ② (12-06 닫힘) · Rint ② 원고 (1저자 지시 뒤) · 로컬 GPU (카드 미정) · 요청문_01 · ps73 · LHS (끝) · SDCP 원고 (Codex 실무 · 12-03).

## 3. 블록 꼴 (agy 가 1저자에게 줄 때 그대로 또는 고쳐 쓴다)

공통: 맨 앞 `set +H` · 주소 · 포트 · 계정은 블록 · 채팅 · 쪽지 어디에도 쓰지 않는다 (`$USER` · `~` 로) · 다른 기계 명령 = 판 확인 줄 → 해석기 경로 고정 → 검사 `&&` 발사 (`SELF-226`) · 잡마다 끝 판정 기준을 먼저 적는다.

### 3-1. 수영 2D K02 돌려받기 (hit2 · 로그 끝에 `[K02UL …] 묶음 = …` 가 나온 뒤)

```bash
set +H
tail -n 30 ~/k02ul_20261207.log
pgrep -fc run_stepA2d_k02ul    # 0 이어야 끝 (남아 있으면 기다린다)
cd ~ && tar czf k02ul_receipts.tgz --exclude='trace.csv' k02ul_20261207 k02ul_20261207.log && tar czf k02ul_full.tgz k02ul_20261207 && sha256sum k02ul_receipts.tgz k02ul_full.tgz | tee k02ul_tgz.sha256
```

- 연구실 PC 로 옮길 것 = `k02ul_receipts.tgz` + `k02ul_tgz.sha256` (full 은 hit2 에 둔다).  watch = hit2 `~/k02ul_watch.sh` (읽기만 · 12-07 드림).  멈춰야 하면 `kill -- -<PGID>` 만 (README §2).

### 3-2. W_ad ③ (ibb)

먼저 이미 띄웠는지 본다:

```bash
set +H
squeue -u "$USER" -h -n w2302b_refin -o '%i %T %M'; sacct -X -n --name=w2302b_refin -S 2026-12-07 -o JobID,State,ExitCode,Elapsed
```

둘 다 비었을 때만 띄운다 (job 스크립트 = `docs/reviews/wad_23run_w2302b_amendment_20261207/server/w2302b_refin_job.sh` 를 `~/wad23_refin_code_1207/` 에 · 없으면 heredoc 으로):

```bash
set +H
cd ~/wad23_refin_code_1207 && [ -f w2302b_refin_job.sh ] && bash -n w2302b_refin_job.sh && sha256sum scripts/carbon_peel_followup_23run_pack.py && if squeue -u "$USER" -h -n w2302b_refin | grep -q . || [ -e ~/wad_followup_23run_1206/out_wad_followup_23run_refin_w2302b ]; then echo "STOP: 같은 이름 잡 또는 새 출력 폴더가 이미 있음"; else sbatch -p cpu --qos=cpu-60 -c 2 --mem=8G -t 02:00:00 -J w2302b_refin -o w2302b_refin_%j.out w2302b_refin_job.sh; fi
```

- 팩 sha256 기대 = `253bb96489d39ccb7ff86572bcee4057a9cd7590744120e22e33b314b4dd865e` (v8.1 · 다르면 띄우지 않는다).
- 끝난 뒤 (끝 기준 = §2 표 2 행):

```bash
set +H
cd ~/wad23_refin_code_1207 && cat w2302b_refin_*.out; tail -n 4 w2302b_continuity.txt; tail -n 2 w2302b_refin.txt; cat w2302b_src_cmp.txt; cat w2302b_cond1c.txt
tar -czf ~/w2302b_refin_return.tgz w2302b_refin_*.out w2302b_continuity.txt w2302b_refin.txt w2302b_src_before.sha256 w2302b_src_after.sha256 w2302b_src_cmp.txt w2302b_cond1c.txt -C ~/wad_followup_23run_1206 out_wad_followup_23run_refin_w2302b && sha256sum ~/w2302b_refin_return.tgz
```

- `STOP` · `CONTINUITY_NO_TAR` · `CONTINUITY_FAIL` · `SOURCE_CHANGED` · rc ≠ 0 이면 묶지 말고 화면 그대로 1저자에게 → agy 가 원인만 적는다 (규칙 · 허용폭은 바꾸지 않는다).

### 3-3. ibb GPU 잡 꼴 (Wave 1C 등 · `docs/ibb_gpu_20261203/README.md` §13)

```bash
set +H
sinfo -p rtx3090 -N -O 'NodeList:12,Gres:24,GresUsed:36,StateCompact:8'     # 빈 장 수 (화면에만 · 리포에 노드 이름 쓰지 않음)
squeue -u "$USER" -h -o '%i %j %T %M %b'                                   # 우리 계정 잡 · GPU 사용량 (qos rtx3090-5 = 계정 전체 5 장)
JOB=<잡이름>; if squeue -u "$USER" -h -n "$JOB" | grep -q .; then echo "STOP: 같은 이름 잡"; else sbatch --qos=rtx3090-5 --partition=rtx3090 -N 1 --gres=gpu:rtx3090:1 --cpus-per-task=20 --time=<7-00:00:00 이하> -J "$JOB" -o "$JOB"_%j.out <잡.sh>; fi
```

- 바깥 컴퓨터 요청이 들어오면 5 장 나누기는 1저자에게 먼저 묻는다.  봉인 Rint ② R = kgy 만 · Rint σ · R_j 는 열지 않는다.  24 GB 넘는 일 · 한 계산을 여러 장에 나누는 일은 안 된다.

## 4. agy 가 돌려줄 것 (Claude 인계 ZIP)

- ZIP 이름 = `AGY_HANDOFF-1207_practice.zip` (회차가 더 있으면 `_2` …) · 안: `git format-patch <바탕 핀>..agy/handoff-1207` · 커밋마다 stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋 · 트랙별 상태 · '원장에 넣을 것' · 1저자 결정 대기).
- 받은 서버 묶음 (`k02ul_receipts.tgz` · `w2302b_refin_return.tgz` · 믹서 · Wave 1C 회수물) 은 ZIP 에 sha256 만 적고, 리포에 넣을 작은 파일만 기록 폴더로 (경로 · 노드 이름 · 계정 가림 · 판정 열람 전 W_ad 판정 칸 제외).
- 쪽지에 agy 커밋 SHA 를 쓰지 않는다 (반입 뒤 바뀐다) — `<<sha:커밋 제목 앞 낱말>>`.

## 5. 내일 Claude (이 서브 세션)

1. 1저자 "반입" → ZIP sha256 · 안전 풀기 · patch-id 대조 → `cherry-pick -x` (겹치는 파일 0 예상 · §1 예외) → 원장 · 진행 기록 반영 → 대응표 쪽지 `docs/collab/claude_to_agy/` → 빠른 점검 → push.
2. 복귀 인계 `docs/handoff_return_to_stoic_knuth_<날짜>.md` — stoic 끝 (`62cac4b2e` · 12-07 덧붙임) 이 작업 가지의 조상이 아닌 문제 (웹앱 커밋 여섯 = 12-05 넷 + 12-07 둘) 를 합치는 방법 (1저자 결정 · 권고 포함) · 게이트 세 조각 실패 0 (복귀 전 마지막 커밋) · 수영 K02 새 시험 63 의 게이트 단계 (1저자 Q3 = 복귀 때) · 본 세션에 붙여 넣을 프롬프트.

## 6. 12-07 덧붙임 — 반박 결과 둘도 agy 실무로 (1저자)

- **1저자 12-07 (그대로)** — *"저거 다 agy 반박 결과물들 agy 실물한테 줄게"* (= 실무 창) → 코팅 3A-0 r3 (`COAT3A0-R3-1207` · 리뷰 핀 `91e992631`) · W_ad 트랙 B r2 (`REQ03B-R2-1207` · 리뷰 핀 `8f9430376`) 의 agy 반박 판정 ZIP 둘은 1저자가 **agy 실무 창**에 준다 → §2 표 5 행의 주인 = agy 실무 (반박 판정을 받은 뒤부터).
- **바탕 핀 = 이 덧붙임을 넣은 커밋** (프롬프트에 SHA) — 코팅 r3 (`f3e4c26f6` · `91e992631`) · 트랙 B r2 (`8f9430376`) · 원장 처리 (`0b8e0df05` · `cee75a03b`) 가 들어 있다.  `agy/handoff-1207` 를 옛 핀 (`3d237bf8b`) 에서 이미 만들었으면 — 아직 넘긴 커밋이 없으므로 `git rebase --onto <새 핀> 3d237bf8b agy/handoff-1207` (겹치는 파일 0) · 커밋 전이면 `git checkout -B agy/handoff-1207 <새 핀>`.
- **반박 ZIP 받는 법** — ZIP 의 패치 (새 파일 = 판정문 + 증거) 를 네 가지에 `git am` → stable patch-id 를 ZIP 의 값과 대조해 쪽지에 적는다 → 판정 처리:
  - GO · 조건부 GO = 조건만 문서로 (다음 판 한 줄 또는 쪽지) · 실행 (3A-0 런 · 트랙 B 54 런) 은 1저자 실행 GO 전에 없음.
  - HOLD (새 P1) = 다음 판 (코팅 r4 · 트랙 B r3) 을 네 가지에서 — 시험 먼저 (확인 스크립트가 고치기 전 판에서 옳은 이유로 실패 → 고친 판에서 통과) · 결과 0 건 · 고친 자리마다 '옛 (rN):' 줄 · 다음 반박 요청서 초안 (같은 꼴 · 리뷰 핀 자리 = 1저자가 채움) 까지.
  - P2 · P3 = 알려진 한계 (11-16 실행 우선) — 쪽지 '원장에 넣을 것' 에 ID · 심각도 · 처분.
- **원장 ID** (Claude 가 반입 때 반영): 지금 claimed_fixed = 코팅 `C3R2-S3` · `C3R2-P301` · 트랙 B `RQ3BR-P101` · `RQ3B-P202` · `RQ3BR-P201`–`P204` · `RQ3BR-P301`–`P303` · 알려진 한계 open = `C3R2-P201` — 반박 판정의 닫힘 · 부분 · 열림을 이 ID 로 쪽지에 적는다.
- **트랙 B r2 의 1저자 결정 Q1–Q5 = 권고대로 (1저자 12-07 *"권고대로 한다고 agy한테 보내줘"*)** — r2 초안에 이미 그대로 들어 있다 → 초안 바이트는 바꾸지 않는다 (리뷰 핀 `8f9430376` 그대로):
  - Q1 옆면 경계 σ_xx = σ_yy = 0 (일축 응력 · §3-1 · 원장 `RQ3BR-P203` 의 "1저자 확인" = 이것 · 비교하는 Song 의 E 도 같은 양 = 외팔보 굽힘 FE 영률).
  - Q2 E/d 팔의 k_s = 주 팔 Mindlin 4Ga/(2−ν) 하나로 고정 · 54 런 그대로 (§3-3 · `RQ3BR-P202` · `RQ3B-P202`).
  - Q3 빠진 반발 ρ 등급 문턱 0.1 / 1 (§3-5) · 압축 파단 기록 100 걸음마다 · 옆면 응력 허용 1 % (§3-4).
  - Q4 `n_nonbonded_overlap` = 결합 없던 쌍 (`n_nb_overlap_never`) / 끊긴 쌍 (`n_nb_overlap_broken`) 으로 나눔 · 다시 닿았다고 보는 기준 = r₀ (§3-4).
  - Q5 조수가 지시 밖으로 더한 시험 둘 (T1b-음성 · T1c) 받아들임 (§5-4 · §5-5).
  - 다음 판 (r3) 을 만들면 결정 절에 "✅ 1저자 12-07 Q1–Q5 권고대로" 한 줄을 넣고 이 다섯은 그대로 둔다 — 반박 판정이 이 다섯 가운데 하나를 P1 로 문제 삼으면 고치지 말고 쪽지에 적어 1저자에게 돌린다.
- 이 덧붙임 뒤로 Claude 는 내일 반입 전까지 작업 가지에 쓰지 않는다.
