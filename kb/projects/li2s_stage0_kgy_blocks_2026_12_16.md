---
title: Li₂S 양극 도핑 0 단계 — kgy 첫 계산 블록 (S0-1 UMA 이완 → S0-2 QE scf 11 · watch · 회수)
date: 2026-12-16
updated: 2026-12-17
tags: [li2s-cathode, li2s-doping, stage0, paste-blocks, kgy, uma, qe-gpu, g0]
status: 블록 준비 · ▶ S0-1 12-16 시작 (U 19:11) · 사용자 '권고대로 kgy로 0단계 블록 만들어줘' (12-16) · 메인 세션 검토 12-16 (li2s_screen 지문 → d0292a02 · 시험만 더한 판) · 봉인 0ddb3b2d… 위에서만 돈다 · ⏭ 사용자가 S0-1 블록을 kgy 에 붙인다
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: single-source
---

# Li₂S 양극 도핑 0 단계 — kgy 첫 계산 블록 (S0-1 · S0-2)

트랙 Li₂S 양극 도핑 (1저자 = 재민 · 계산 쪽 결정 = 사용자). 카드 `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` (안 고친다 · sha256 `5d3209d3…`) ·
봉인 매니페스트 `db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json` (봉인 `0ddb3b2d…` · 파일 `6c2a0c33…` · 12-16 L2) ·
앞 블록 노트 `kb/projects/li2s_stage0_machine_fields_blocks_2026_12_15.md` (기계 칸 30 개 · 블록 B 꼴을 그대로 따라요) · 허브 `kb/projects/li2s_cathode_doping_track_2026_12_08.md`.
새 도구 셋 — 구동기 `tools/doping/li2s_stage0_run.py` · 러너 `tools/doping/run_li2s_stage0_kgy.sh` · 감시 `tools/doping/watch_li2s_stage0.sh`.
판정 · 고르기 · 자리 검사 · E2 · 앞방향 행 형식은 전부 봉인된 `tools/doping/li2s_screen.py` 함수를 그대로 불러요 (그 파일은 안 고쳤어요).
**결과 전** — 이 노트에는 에너지 · 힘 · 고른 배치 같은 값이 없어요. 아래 '결과 전 기준' 은 값을 보기 전에 정했어요.

## 한눈에 — 붙여넣는 것은 둘 (시작 · 회수), 그 사이는 watch

| 순서 | 어디 | 블록 | 하는 일 | 돌아오는 길 |
|---|---|---|---|---|
| 1 | kgy | **S0-1** | GPU 확인 → worktree → 지문 열셋 → 판 · 봉인 검사 (CPU 수 초) → tmux 러너 시작 → 첫 단계 (CHECK) 를 기다려 보여 줌 | 화면 `== 끝` 과 watch 한 줄 |
| 2 | kgy | watch | 30 초마다 단계 표 · UMA 기록 수 · QE 반복 · GPU · 경고 · 판정 | 끝 줄 (`END` 또는 `멈춤`) |
| 3 | kgy | **회수** | 끝 (또는 멈춤) 뒤 — 내보내기 → 지문 → 누출 검사 → 커밋 → 푸시 | 원자료 커밋 |
| 4 | 여기 | 판독 | 받은 원자료로 판정 줄 확인 · 첫 단일점 벽시계 → GPU-h 환산 (카드) · 다음 블록 (S0-3 …) | 메인 세션이 open_items 에 |

러너 단계: **CHECK** (pw.x 링크 · 머리 판 · 봉인 · fairchem/ase 판 · UMA 체크포인트 해시 · 단일점 1) → **U** (UMA 이완 2,201 배치 · 조각 2 개 동시) →
**P** (고르기 · 풀어낸 상태 8 · E2 · 앞방향 11 · QE 입력 11) → **D** (pw.x scf 11 을 하나씩 · GPU) → **C** (회수 정리) → **END**.
멈추면 `STOPPED.txt` 와 판정 줄이 남아요 (러너는 고치거나 다시 돌리지 않아요 — 사용자 결정).

걸리는 시간 (어림 · 실측 아님): UMA 는 배치당 수 초 – 30 초쯤이라 조각 2 개면 수 시간 · QE scf 는 81 원자 · 평면파 ≈ 6.6 만 · 띠 ≈ 190 · k 3×3×3 (대칭 없으면 14) 이라
3090 한 장에서 역할당 0.5 – 3 시간쯤 → 11 개면 반나절 – 하루 반. 넓게 잡은 건 3090 의 배정밀도 속도를 이 계에서 재 본 적이 없어서예요 —
**첫 scf 벽시계가 나오면 카드대로 잡 상한을 GPU-h 로 바꿔요** (화면 'QE' 줄 아래 `끝난 scf 벽시계`).

## 결과 전 기준 — 무엇이 나오면 다음으로 가나 (값을 보기 전에 정함 · 12-16)

**S0-1 (UMA) 기준 채움** = 아래 넷이 다:
1. 공공 묶음 셋의 기대 배치가 전부 기록 — CuI (Cu 8c + I 4a + 공공 1) 105 · Zr8c (Zr 8c + 공공 3) 1,248 · Zr4b (Zr 4b + 공공 4 · 문법) 846 — 상태 ok 또는 자리바뀜 표지 (flagged) ·
   Se (4a) 1 · 무도핑 Li₅₄S₂₇ 1 은 ok.
2. 세 묶음의 C* · UMA 둘째가 다 나옴 (`pick_cstar` · 자리바뀜 표지 배치는 후보에서 빠져요).
3. C* 공공마다 풀어낸 상태 (`far_site`) 이완 — CuI 1 · Zr8c 3 · Zr4b 4 = 8 (제자리면 C* 그대로 · 다시 안 돌려요).
4. 앞방향 11 구조 (`picks/forward/<역할>.json` · `.extxyz`) + QE scf 입력 11 (PP 해시 = 봉인 · 조성 = G0 역할 조성).

**멈춤 (사용자 결정 · DFT 로 안 가요)**: 이완 하나라도 실패 · 미수렴 · 기록 없는 배치 · Se · 무도핑 자리 바뀜 · 둘째 없음 · E2 승자 없음 ·
앞방향 단일점이 이완 기록과 0.01 eV 넘게 다름 (같은 구조 · 같은 계산기가 아님) · PP · 입력 해시 다름.
**기록만 (멈춤 아님)**: 자리바뀜 표지 수 · E2 > 0 의 '검색 불완전' 표지 — 판정 줄과 `picks/e2.json` 에 남아요.

**S0-2 (QE) 기준 채움** = scf 11/11 이 다: 판 7.4.1 · GPU 줄 (`GPU acceleration is ACTIVE`) · `convergence has been achieved` · `!` 총에너지 한 줄 · 힘 nat 줄 ·
pw.x 가 읽은 원자 · 좌표 · 셀 = 입력 (1e-4 Å) · `JOB DONE` — 그리고 첫 단일점 벽시계 기록.
**멈춤**: 처음 나쁜 역할에서 (미수렴 · GPU 줄 없음 · QE 오류 · 원자 · 좌표 다름) — 러너가 다시 돌리지 않아요.

- 이 단계에는 **G0 판정이 없어요** — 역방향 8 (S0-4 E4 이온 이완 4 · S0-5 NEB 끝점 4) 이 와야 G0 ① – ⑥ 을 읽어요. 회수 정리 (C) 는 앞방향 행만 `gate_g0` 에 넣어 '형식이 판독기와 맞는지' 만 봐요 (값 · 통과 여부는 버려요).
- 판정 줄의 '기준 채움' 은 G0 통과가 아니에요 · '멈춤' 은 실패가 아니라 미리 정한 멈춤 자리예요.

## 블록 S0-1 — kgy (GPU run: UMA → QE · 러너는 tmux · CPU 는 검사만)

**kgy — GPU run (UMA 이완 2,201 배치 + 풀어낸 8 → QE scf 11 · tmux 러너) · CPU 는 검사만 (지문 · 판 · 봉인 읽기 · run 아님 · 이 블록은 길어야 12 분 뒤 손을 놓아요)**.

- ① GPU — 합계 8,000 MiB 초과 또는 1,024 MiB 넘는 계산 프로세스가 있으면 멈춰요 (블록 B 와 같은 문턱 · 다른 사람 화면 앱 몫은 지나가요). 러너도 단계마다 다시 봐요.
- ② 두 번 띄우지 않기 — tmux `li2s_s0` 가 있거나 러너 PID 가 살아 있으면 멈춰요 (러너 안에도 실행 폴더 잠금이 있어요).
- ③ worktree `~/work/wt_li2s_s0` (블록 B 가 만든 것 · 있으면 그 worktree 에서 받고 바꿔요) · ④ 지문 열셋 — 새 도구 셋 · 봉인 때 도구 여섯 · 카드 · 매니페스트 · PP 목록 · MP 껍질 ·
- ⑤ 검사용 — `check` (봉인 검증 · fairchem-core · ase 판 = 봉인) 과 `plan` (묶음 다섯의 배치 수) · CPU 수 초 ·
- ⑥ tmux `li2s_s0` 에서 러너 (`NSHARD=2`) · 실행 폴더 `~/work/runs/li2s_s0_kgy_run1` · 러너는 시작할 때 도구를 실행 폴더 `snap/` 으로 떠서 거기서 돌아요 (worktree 를 바꿔도 도는 런은 안 바뀌어요) ·
- ⑦ CHECK 단계 (pw.x 링크에 CUDA · 빈 입력 머리 판 · UMA 올림 · 체크포인트 = 봉인 해시 · 단일점 1) 를 길어야 600 초 기다려 상태를 보여 줘요.
- 화면: ① GPU 사용량 · ③ 커밋 한 줄 · ④ `✓ 열셋` · ⑤ `봉인 0ddb3b2d0826… 통과 · fairchem-core … · ase … (= 봉인)` 와 `묶음 다섯 — 이완 2201 배치 (…)` · ⑦ `PHASE=U` (또는 멈춘 자리) 와 `[check]` 줄 · 끝에 watch 한 줄.

```bash
set +H; echo "kgy — GPU run (UMA 이완 2201 배치 + 풀어낸 8 → QE scf 11 · tmux 러너) · CPU 는 검사만 (지문 · 판 · 봉인 읽기 · run 아님 · 이 블록은 길어야 12 분 뒤 손을 놓는다)"
B=claude/evac-2026-12-16; MAIN=$HOME/lldvar; W=$HOME/work/wt_li2s_s0; PY=$HOME/apps/miniforge3/envs/uma/bin/python; PWX=$HOME/apps/qe-7.4.1-gpu/bin/pw.x; SEAL=0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe; R=$HOME/work/runs/li2s_s0_kgy_run1; T=li2s_s0; M=db/inputs/li2s_cathode_doping_stage0_2026_12_08
gpu_free(){ GQ=$(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits | head -1); GU=${GQ%%,*}; GA=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits | grep '[0-9]'); echo "  GPU ${GU} / ${GQ#*, } MiB · 계산 프로세스 $(printf '%s' "$GA" | grep -c .) 개"; if [ "$GU" -le 8000 ] 2>/dev/null && ! printf '%s\n' "$GA" | awk -F', *' '$2+0 >= 1024 {f=1} END {exit !f}'; then return 0; fi; echo "⛔ 다른 잡이 이 GPU 를 쓰고 있다 (합계 8000 MiB 초과 또는 1024 MiB 넘는 계산 프로세스) — 빌 때 다시"; printf '%s\n' "$GA"; return 1; }
( echo "== ① GPU — 다른 잡이 이 카드를 쓰면 멈춘다" && gpu_free \
 && echo "== ② 두 번 띄우지 않는다 — tmux $T · 러너 PID" \
 && { ! tmux has-session -t $T 2>/dev/null || { echo "⛔ tmux $T 가 이미 있다 — 도는 중이면 watch 로 보고, 끝났으면 tmux kill-session -t $T 뒤에"; false; }; } \
 && { ! { [ -s $R/runner.pid ] && kill -0 "$(cat $R/runner.pid)" 2>/dev/null; } || { echo "⛔ 러너가 이미 돈다 (PID $(cat $R/runner.pid))"; false; }; } \
 && echo "== ③ 판 받기 — worktree ${W/#$HOME/\~} (있으면 그 worktree 에서 받고 바꾼다)" \
 && if [ -e $W ]; then git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD; else git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --detach $W FETCH_HEAD; fi \
 && git -C $W log --oneline -1 | cut -c1-90 \
 && echo "== ④ 지문 — 새 도구 셋 · 봉인 도구 여섯 · 카드 · 매니페스트 · PP 목록 · MP 껍질" \
 && ( cd $W && printf '%s\n' \
   "c3e417ca1b73ecfee697b787d257cc1b68d4d3123722c3becc3d78e785f15647  tools/doping/li2s_stage0_run.py" \
   "f46a1910f2deccd0e650da73f0685512daeb0a16cd31616cf5a0adb652d0529f  tools/doping/run_li2s_stage0_kgy.sh" \
   "76416ee9d28aa182b00992ccccdffd4a5977851b63247ca6faaedd1c4cf67d15  tools/doping/watch_li2s_stage0.sh" \
   "d0292a02ea38ba14ea4f1dbf600af3b336a53145790babbbc572dcc098d1522a  tools/doping/li2s_screen.py" \
   "9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095  tools/doping/li2s_orbits.py" \
   "7f6d083256aeff1c20549a2a926b9ac3d93eea68fe938d4295098d0c2de2a78a  tools/doping/run_uma_screening.py" \
   "f7ccf0edf3572e62b318e8b6166cec2365337e23fef10eeecb1940bd0fbb9e05  tools/doping/_provenance.py" \
   "40306eaea0ed76d733d9fd46c8c9cff920bdc71f79de9d1107385433e1200163  tools/sei/build_neb_inputs.py" \
   "de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53  tools/lib/qe_gpu_runtime.sh" \
   "5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777  db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json" \
   "6c2a0c33c45cb462fc92676470228fee35d84985397768d1765e4c2ece77ed24  $M/manifest.json" \
   "5eda0478b1eee6d941ddd54f720e29128f3c86ee8ee14bc34728b96a6c3e16da  $M/pseudo/SHA256SUMS" \
   "39417e6e064d4f8e508233e6bc14692fab3c7a629ef6f9e60a22270c449422d9  db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/manifest_shell.json" \
   | sha256sum -c --quiet - ) && echo "  ✓ 열셋" \
 && echo "== ⑤ 판 · 봉인 — 검사용 (CPU · 봉인 검증 · fairchem/ase 판 읽기 · run 아님 · 길어야 120 초씩)" \
 && { [ -x $PY ] || { echo "⛔ ${PY/#$HOME/\~} 가 없다"; false; }; } && { [ -x $PWX ] || { echo "⛔ ${PWX/#$HOME/\~} 가 없다"; false; }; } \
 && timeout 120 $PY $W/tools/doping/li2s_stage0_run.py check --expect-seal $SEAL \
 && timeout 120 $PY $W/tools/doping/li2s_stage0_run.py plan --expect-seal $SEAL \
 && echo "== ⑥ 러너 시작 — tmux $T (CHECK → U → P → D → C) · 실행 폴더 ${R/#$HOME/\~}" \
 && mkdir -p $R && tmux new-session -d -s $T "PY=$PY PWX=$PWX SEAL=$SEAL NSHARD=2 bash $W/tools/doping/run_li2s_stage0_kgy.sh $W $R 2>&1 | tee -a $R/runner.log" \
 && echo "== ⑦ CHECK 를 기다린다 (pw.x 링크 · 머리 · UMA 올림 · 체크포인트 · 단일점 1) — 길어야 600 초" \
 && { for i in $(seq 60); do sleep 10; P=$(sed -n 's/^PHASE=//p' $R/state.txt 2>/dev/null); case "$P" in U|P|D|C|END|STOP) break;; esac; done; sed 's/^/  /' $R/state.txt 2>/dev/null | head -3; true; } \
 && { [ ! -e $R/STOPPED.txt ] || { echo "⛔ 러너가 멈췄다 —"; tail -n +2 $R/STOPPED.txt | cut -c1-300; false; }; } \
 && grep -a '^\[check\]' $R/runner.log | cut -c1-160 \
 && echo "== 끝 — 러너는 tmux $T 에서 돈다 · 감시는 아래 한 줄을 붙인다" \
 && echo "watch -n 30 'bash \$HOME/work/wt_li2s_s0/tools/doping/watch_li2s_stage0.sh \$HOME/work/runs/li2s_s0_kgy_run1'" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

- ⑦ 에서 600 초 안에 `PHASE=U` 가 안 나와도 (GPU 대기 · 느린 첫 올림) 러너는 계속 돌아요 — watch 로 봐요.
- 블록은 푸시하지 않아요 (올릴 것이 아직 없어요). 원자료는 회수 블록이 올려요.

## watch 한 줄

```bash
watch -n 30 'bash $HOME/work/wt_li2s_s0/tools/doping/watch_li2s_stage0.sh $HOME/work/runs/li2s_s0_kgy_run1'
```

화면 (줄마다 이름표): 머리 `══ Li₂S 0 단계 · kgy · <시각> ══` · `tmux` (세션 · 러너 PID 살았나 — `kill -0` 로 봐요) · `폴더` (`~` 로 줄임) · `단계` (지금 단계 · 언제부터 · 한 줄 설명) ·
`단계표` (UMA 묶음 다섯 · 고르기 · 풀어낸 · QE 1–11 · 회수 — 칸마다 `[대기|진행|끝|멈춤]`) · `UMA` (기록 / 계획 · 실패 · 자리바뀜 · 최근 배치 중간값 · 남은 시간 어림 · 묶음별 셈) ·
`picks` (고른 C*) · `QE` (지금 역할 · 반복 · 정확도 · 에너지 · k 점 · 메모리 어림 · 경과 — 끝 · 멈춤 뒤에는 `마지막` 역할 · 끝난 scf 수 · 첫 단일점 · 합) · `GPU` (지금 / 이 런 최대) · `⚠ 경고` · `끝` ·
`판정` (구동기가 쓴 `verdict.txt` 글자 그대로 · 줄 자르기에 안 잘리게 S0-1 · S0-2 · G0 · 멈춘 자리로 줄만 나눠요).
창이 좁으면 줄이 잘려요 (`COLS=200` 을 앞에 붙이면 더 길게).

## 회수 블록 — kgy (끝 · 멈춤 뒤 · 검사용 CPU 수십 초 → 커밋 → 푸시)

**kgy — 회수: 검사용 (파일 모으기 · 지문 · 누출 검사 · run 아님 · CPU 수십 초 · 길어야 600 초) → 커밋 → 푸시**.
멈춘 런도 그대로 회수해요 (멈춘 자리까지의 기록 · `STOPPED.txt` · 판정 줄이 같이 가요).

- ① `END.txt` 나 `STOPPED.txt` 가 있고 러너 PID 가 죽었을 때만 · 판정 줄을 보여 줘요 · ② worktree 를 받고 올릴 폴더 `db/raw/li2s_cathode_doping_stage0_2026_12_16/kgy_s0` 가 비었나 ·
- ③ `export` — UMA 기록 (`uma/enum_records.jsonl.gz` · 풀어낸 기록) · 모든 이완 구조 한 파일 (`structures_all.extxyz.gz`) · `picks/` (picks · e2 · index · forward 11 JSON + extxyz) ·
  `qe/<역할>/` (scf.in · meta · scf.out — 파동함수 · save 폴더 · PP 없음) · `collect/` (G0 앞방향 행 · qe_collect · 요약) · 벽시계 (`timings.json`) · 판 (`software.json`) · 도구 스냅숏 지문 · `SHA256SUMS` ·
- ④ 누출 — 홈 경로 · 계정 · 주소 · 기계 이름 · 키 꼴이 하나라도 있으면 푸시 안 해요 (압축 파일은 풀어서 봐요) · 마지막 줄이 커밋 → 받기 → 얹기 → 푸시.

```bash
set +H; echo "kgy — 회수: 검사용 (파일 모으기 · 지문 · 누출 검사 · run 아님 · CPU 수십 초 · 길어야 600 초) → 커밋 → 푸시"
B=claude/evac-2026-12-16; W=$HOME/work/wt_li2s_s0; PY=$HOME/apps/miniforge3/envs/uma/bin/python; SEAL=0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe; R=$HOME/work/runs/li2s_s0_kgy_run1; O=db/raw/li2s_cathode_doping_stage0_2026_12_16/kgy_s0
( echo "== ① 러너가 끝났나 — END 또는 STOPPED (도는 중이면 안 모은다)" \
 && { [ -e $R/END.txt ] || [ -e $R/STOPPED.txt ] || { echo "⛔ 아직 돈다 (END · STOPPED 없음) — watch 로 보고 끝난 뒤에"; false; }; } \
 && { ! { [ -s $R/runner.pid ] && kill -0 "$(cat $R/runner.pid)" 2>/dev/null; } || { echo "⛔ 러너 PID 가 아직 산다"; false; }; } \
 && sed 's/^/  /' $R/verdict.txt | cut -c1-300 \
 && echo "== ② 판 받기 — worktree ${W/#$HOME/\~} · 올릴 폴더가 비었나" \
 && git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD && git -C $W log --oneline -1 | cut -c1-90 \
 && { [ ! -e $W/$O ] || { echo "⛔ $O 가 이미 있다 — 덮어쓰지 않는다"; false; }; } \
 && echo "== ③ 모으기 — 기록 · 고르기 · 앞방향 · QE 입출력 (파동함수 없음) · 벽시계 · SHA256SUMS" \
 && timeout 600 $PY $W/tools/doping/li2s_stage0_run.py export --expect-seal $SEAL --run $R --out $W/$O \
 && ( cd $W/$O && sha256sum -c --quiet SHA256SUMS ) && echo "  ✓ 지문 $(wc -l < $W/$O/SHA256SUMS) 파일 · $(du -sh $W/$O | cut -f1)" \
 && echo "== ④ 누출 — 홈 경로 · 계정 · 주소 · 기계 이름 · 키 꼴 (압축 파일은 풀어서)" \
 && git -C $W add $O \
 && { git -C $W grep -qIF --cached -f <(printf '%s\n' "$HOME" "/$(id -un)/" "$(id -un)@" $(hostname -I 2>/dev/null)) -- $O; [ $? -eq 1 ] || { echo "⛔ 올릴 파일에 홈 경로 · 계정 · 주소가 있다 (또는 검사 실패) — 푸시 안 함"; false; }; } \
 && { git -C $W grep -qIwF --cached -e "$(hostname)" -- $O; [ $? -eq 1 ] || { echo "⛔ 올릴 파일에 기계 이름이 있다 — 푸시 안 함"; false; }; } \
 && { git -C $W grep -qIE --cached -e '-----BEGIN [A-Z ]*PRIVATE KEY' -e 'gh[pousr]_[A-Za-z0-9]{30,}' -e 'hf_[A-Za-z0-9]{30,}' -e 'AKIA[0-9A-Z]{16}' -e 'sk-[A-Za-z0-9]{30,}' -- $O; [ $? -eq 1 ] || { echo "⛔ 키 꼴 문자열이 있다 — 푸시 안 함"; false; }; } \
 && { find $W/$O -name '*.gz' -exec gzip -dc {} + | grep -qF -e "$HOME" -e "/$(id -un)/"; [ $? -eq 1 ] || { echo "⛔ 압축 파일 안에 홈 경로 · 계정이 있다 — 푸시 안 함"; false; }; } \
 && { find $W/$O -name '*.gz' -exec gzip -dc {} + | grep -qwF -e "$(hostname)"; [ $? -eq 1 ] || { echo "⛔ 압축 파일 안에 기계 이름이 있다 — 푸시 안 함"; false; }; } \
 && echo "  누출 0" \
 && echo "== 끝 — 다음 줄의 푸시가 자격 증명을 묻는다" \
) && cd $W && git commit -q -m "li2s cathode doping stage 0: kgy S0-1/S0-2 raw (UMA relax records, picks, E2, forward 11, QE scf 11)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01QtbBQvJTvwH5CtkzA6CTzs" && git fetch -q origin $B && git rebase -q FETCH_HEAD && git push origin HEAD:$B || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (푸시만 실패했으면 아래 '푸시만 다시')"
```

### 푸시만 다시 (회수 블록이 `== 끝` 까지 갔는데 푸시만 실패했을 때)

```bash
cd $HOME/work/wt_li2s_s0 && git log --oneline -1 | cut -c1-90 && { git cat-file -e HEAD:db/raw/li2s_cathode_doping_stage0_2026_12_16/kgy_s0/SHA256SUMS || { echo "⛔ 이 커밋에 회수 원자료가 없다 — 푸시 안 함"; false; }; } && git fetch -q origin claude/evac-2026-12-16 && git rebase -q FETCH_HEAD && git push origin HEAD:claude/evac-2026-12-16
```

## 다시 붙는 법 (끊김 · 멈춤 · 재부팅)

- **러너가 끝 표시 없이 사라짐** (tmux 가 닫힘 · 재부팅 · watch 의 `⚠ 러너가 끝 · 멈춤 표시 없이 사라졌다`) → S0-1 블록을 **그대로 다시** 붙여요.
  기록된 배치는 건너뛰고 (같은 봉인 기록만), 고르기가 끝났으면 지문만 보고, 끝난 scf 는 판정 (qe-check 0) 이 통과하면 건너뛰고, 덜 끝난 scf 는 처음부터 다시 돌려요 (옛 출력은 `logs/*.prev` 로).
- **멈춤 U** (조각이 죽음 — 예: GPU 메모리) → `logs/uma_s<i>.log` 마지막 줄을 보고, 원인이 사라졌으면 S0-1 블록을 다시 붙여요 (남은 배치만 돌아요).
- **멈춤 P** (빠진 · 실패한 배치 · 둘째 없음 · E2 · 단일점 차) → **사용자 결정** 자리예요. 다시 붙이면 같은 자리에서 또 멈춰요. 회수 블록으로 원자료를 올리고 여기서 같이 봐요.
- **멈춤 D** (나쁜 scf) → **사용자 결정** 자리예요 (설정을 바꾸지 않고 다시 돌릴지 · 무엇을 바꿀지). 정해서 다시 돌릴 때만 그 역할 출력을 옮기고 블록을 다시 붙여요:
  `mv $HOME/work/runs/li2s_s0_kgy_run1/picks/qe/<역할>/scf.out $HOME/work/runs/li2s_s0_kgy_run1/logs/` (그래야 '없음' 으로 읽혀 다시 돌아요).
- **잘린 마지막 줄** (`⛔ … 마지막 줄이 잘렸다`) → 러너가 죽은 뒤에 한 번:
  `$HOME/apps/miniforge3/envs/uma/bin/python $HOME/work/wt_li2s_s0/tools/doping/li2s_stage0_run.py fix-tail --expect-seal 0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe --run $HOME/work/runs/li2s_s0_kgy_run1`
  (꼬리를 `<파일>.torn` 으로 옮겨요 · 그 배치는 다시 돌아요) → S0-1 블록.
- **회수 블록이 ④ 누출에서 멈춤** → 올리지 않은 채로 여기 알려 주세요. 다시 돌리기 전에 `git -C $HOME/work/wt_li2s_s0 reset -q && rm -rf $HOME/work/wt_li2s_s0/db/raw/li2s_cathode_doping_stage0_2026_12_16/kgy_s0` (만든 묶음만 지워요).
- GPU 가 6 시간 넘게 다른 잡에 잡혀 있으면 러너가 멈춰요 (`GPU_WAIT_MAX`) — 빈 뒤 S0-1 블록을 다시 붙여요.

## 다음 블록 계획 — 이번에 안 만든 것 (S0-3 … S0-7 · 판독)

이번 묶음은 S0-1 · S0-2 까지예요. 뒤 블록은 S0-1 · S0-2 의 원자료가 들어온 뒤 (C* · 풀어낸 상태 · 첫 scf 벽시계를 보고) 만들고, 블록마다 결과 전 기준을 먼저 적어요.

⏩ 12-17 — S0-3 블록은 `kb/projects/li2s_stage0_s03_kgy_blocks_2026_12_17.md` 에 있어요 (회수된 원자료 `db/raw/li2s_cathode_doping_stage0_2026_12_16/kgy_s0` 에서 시작).
S0-3 이 구동기 · 러너 · 감시를 넓혀서 위 S0-1 블록의 지문 셋 (그 세 파일) 은 이제 지금 파일과 달라요 — S0-1 은 회수가 끝나 이 블록을 다시 붙일 일이 없어요 (붙이면 ④ 에서 멈춰요).
블록 시험 `tools/doping/test_stage0_kgy_run_blocks.sh` 는 S0-1 블록이 박은 판 (커밋 `fdabc0e8d`) 을 꺼내 돌아요.

| 블록 | 어디 | 하는 일 | S0-1 · S0-2 에서 받는 것 |
|---|---|---|---|
| S0-3 | kgy GPU · UMA | C* 의 UMA NEB — 탈출 홉 · 먼 홉 (카드 G1 입력) · ⏩ 12-17 블록 노트 `li2s_stage0_s03_kgy_blocks_2026_12_17.md` | `picks/forward/*_cstar.json` · `picks/picks.json` |
| S0-4 | kgy GPU · QE | DFT E4 — 이온 이완 4 + 고정 점유 nscf 5 (띠틈 규율 = fixed nscf) · 역방향 4 의 구조 | 앞방향 구조 · scf 전하밀도 (파동함수는 지웠어요) |
| S0-5 | kgy GPU · QE | DFT NEB 2 경로 · 역방향 끝점 4 | S0-3 의 경로 · 앞방향 구조 |
| S0-6 | kgy GPU · UMA | 역방향 — DFT 구조 8 에서 UMA 단일점 | S0-4 · S0-5 의 DFT 구조 |
| S0-7 | kgy GPU · QE | 기준상 DFT vc-relax ≤ 6 (비-argyrodite 기준 결정 · MP 구조에서 · 결정 `D-2026-12-08-li2s-cathode-doping-screen` 개정 2 의 G3 예외) | UMA 껍질 LP 에서 이긴 상 |
| 판독 | 여기 | G0 (앞방향 11 + 역방향 8) · G1 — `li2s_screen.gate_g0` · 카드 순서 | `collect/g0_forward_rows.json` + 역방향 행 |

- G0 앞방향 행 (`collect/g0_forward_rows.json`) 은 `gate_g0` 의 입력 꼴 그대로예요 — 역방향 8 행을 더해 `structures=forward+reverse` (D07) 로 읽어요.
- 앞방향 행의 셀은 봉인 host.uma 3×3×3, 역방향 행의 셀은 봉인 host.dft 3×3×3 이어야 해요 (`gate_g0` 가 봐요) — S0-4 · S0-5 입력을 만들 때 이 줄부터 봐요.

## 시험 — 이 세션 (가짜 HOME · 가짜 대역 · 진짜 도구)

`tools/doping/test_stage0_kgy_run_blocks.sh` 가 이 노트에서 블록 둘 (S0-1 · 회수) 을 그대로 꺼내 가짜 HOME 에서 돌려요 (봉인 · 매니페스트 지문만 시험용으로 바꿔요 —
가짜 체크포인트 해시로 다시 봉인한 매니페스트라서요). 대역은 `fairchem` (조화 + 밀어냄 장난감 계산기 · `hf_hub_download` 로 체크포인트를 열어요) · `huggingface_hub` · `torch` · 판 메타데이터 ·
`nvidia-smi` · `ldd` · `mpirun` · `pw.x` (QE 7.4.1 scf 출력 꼴 · 입력 좌표 그대로) 예요. 구동기 · `li2s_screen.py` · `li2s_orbits.py` · `build_neb_inputs.py` · ASE · tmux · git (가짜 원격 · 실제 푸시) 는 진짜예요.

- 양성: S0-1 → 러너 CHECK → U (2,201 배치 · 조각 2) → P → D (scf 11) → C → END → 회수 → 가짜 원격에 커밋 · 판정 줄 '기준 채움' 둘.
- 음성: GPU 사용 중 · 매니페스트 바뀜 (④ 지문) · 지문은 맞췄지만 봉인이 안 맞음 (⑤) · fairchem 판 다름 (⑤) · tmux 두 번 · 러너 두 번 (잠금) ·
  pw.x 에 CUDA 없음 (CHECK) · 이완 실패 → 고르기에서 멈춤 (QE 입력 · scf 없음) · scf 미수렴 → 그 역할에서 멈춤 (뒤 역할 안 돎) · GPU 줄 없는 pw.x → 끊고 멈춤 · 회수 누출 → 푸시 안 함 ·
  잘린 마지막 줄 → U 에서 멈춤 → fix-tail 줄 → 다시 붙이면 빠진 배치만 · 도는 중 tmux 를 닫음 (HUP) → 멈춤 기록 · 남는 프로세스 없음 → 다시 붙이면 남은 배치만 · 푸시 실패 → '푸시만 다시'.
- 구동기 `--selftest` (음성 포함) · 러너 · 감시 `--selftest` · 변이 (`tools/doping/li2s_doping_mutations.py --only run`) 는 지킴 줄을 하나씩 깨서 selftest 가 빨강이 되는지 봐요.
- 숫자 (통과 · 빨강 수) 는 시험 출력이 정본이에요 — 이 노트에 박지 않아요.

블록 지문 (꺼낸 블록의 sha256 앞 16 자리 — 붙여넣기 전 대조용) 을 다시 꺼내는 줄 (회수 블록은 `h='## 회수 블록'`):

```text
awk -v h='## 블록 S0-1' 'BEGIN{t="``" "`"} index($0,h)==1{a=1} a&&$0==t"bash"{f=1;next} f&&$0==t{exit} f' kb/projects/li2s_stage0_kgy_blocks_2026_12_16.md | sha256sum | cut -c1-16
```

## 못 본 것 · 확인 못 한 것

- 진짜 UMA · 진짜 QE 의 수치 · 시간 · GPU 메모리 — 시험의 계산기와 pw.x 는 가짜예요. 위 시간 어림은 재 본 값이 아니에요.
- kgy pw.x 의 `ldd` 에 CUDA 라이브러리 이름 (`libcudart` · `libcublas` · `libcufft` · `libcudafor` …) 이 실제로 보이는지 — 안 보이면 CHECK 에서 멈춰요 (조용히 CPU 로 돌지는 않아요 · 그때 `ldd` 출력을 받아 고쳐요).
- kgy fairchem 2.21.0 이 체크포인트를 `hf_hub_download` 로 여는지 — 블록 B 에서는 그 길로 열렸어요 (같은 가로채기). 다른 길이면 CHECK 에서 멈춰요.
- QE 7.4.1 이 81 원자 셀에서 3090 24 GB 에 들어가는지 (어림으로는 여유 · `Estimated max dynamical RAM` 은 첫 scf 출력 · watch `메모리 어림` 에 나와요).
- kgy `tmux` 판 · 다른 사람 잡이 도는 동안의 GPU 문턱 (블록 B 와 같은 숫자라 12-16 에는 지나갔어요).
