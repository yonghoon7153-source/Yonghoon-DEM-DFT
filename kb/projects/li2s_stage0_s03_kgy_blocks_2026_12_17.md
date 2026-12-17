---
title: Li₂S 양극 도핑 0 단계 — kgy S0-3 블록 (UMA NEB 15 경로 · E3 줄 · G0 ⑥ 고르기 · watch · 회수)
date: 2026-12-17
updated: 2026-12-17
tags: [li2s-cathode, li2s-doping, stage0, s0-3, paste-blocks, kgy, uma, neb, e3, g0]
status: 블록 준비 (12-17 · 결과 전) · 메인 검토 반영 12-17 (GPU 문 — 프로세스별 조회 막힘 갈래 · 사용률 30 % · 실패 경로는 적고 넘어가 C 에서 멈춤) · 봉인 0ddb3b2d… · S0 원자료 지문 c0017f8d… 위에서만 돈다 · ⏭ 메인 세션 재검토 → 사용자가 S0-3 블록을 kgy 에 붙인다
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: single-source
---

# Li₂S 양극 도핑 0 단계 — kgy S0-3 블록 (UMA NEB)

트랙 Li₂S 양극 도핑 (1저자 = 재민 · 계산 쪽 결정 = 사용자). 카드 `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` §2 E3 · §4 G0 ⑥ · §11 UMA_NEB (안 고쳤어요) ·
봉인 매니페스트 `db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json` (봉인 `0ddb3b2d…` · `uma_neb` · `uma_relax` · 결정 D01–D04 를 코드가 거기서 읽어요) ·
앞 블록 노트 `kb/projects/li2s_stage0_kgy_blocks_2026_12_16.md` (S0-1 · S0-2 — 블록 꼴을 그대로 따라요) · 허브 `kb/projects/li2s_cathode_doping_track_2026_12_08.md`.
출발점 = 회수된 S0 원자료 `db/raw/li2s_cathode_doping_stage0_2026_12_16/kgy_s0` (커밋 `ecfd249bb` · `SHA256SUMS` 71 파일 · 그 `SHA256SUMS` 의 sha256 = `c0017f8d…` 를 블록이 박아요) —
kgy 실행 폴더가 아니라 이 커밋된 묶음의 C* · 풀어낸 상태 · DFT 단일점만 써요.
도구 셋 (같은 파일을 넓혔어요) — 구동기 `tools/doping/li2s_stage0_run.py` (`neb-plan` · `neb-init` · `neb` · `neb-collect` · `status` · `export` 가 S0-3 폴더를 알아봐요) ·
러너 `tools/doping/run_li2s_stage0_kgy.sh` (`MODE=S03`) · 감시 `tools/doping/watch_li2s_stage0.sh` (S0-3 폴더면 S0-3 화면).
홉 · 곡선 판독 · 요약 · 고르기는 전부 봉인된 도구 함수를 그대로 불러요 — `li2s_orbits.escape_hops` · `first_shell_hops` · `far_hop` · `hop_endpoint` ·
`li2s_screen.expected_escape_hops_for_orbit` · `uma_relax` · `uma_neb` · `neb_profile` · `e3_summary` · `pick_lower_state` · `lowest_escape` · `hop_line` (그 두 파일은 안 고쳤어요).
**결과 전** — 이 노트에는 장벽 · 에너지 · 어느 Zr 상태가 낮은지 같은 값이 없어요. 아래 '결과 전 기준' 은 값을 보기 전에 정했어요.

## 한눈에 — 붙여넣는 것은 둘 (시작 · 회수), 그 사이는 watch

| 순서 | 어디 | 블록 | 하는 일 | 돌아오는 길 |
|---|---|---|---|---|
| 1 | kgy | **S0-3** | GPU 확인 → worktree → 지문 열넷 (S0 원자료 71 파일 다시 셈) → 판 · 봉인 · 원자료 · 경로 계획 검사 (CPU 수 초) → tmux 러너 → CHECK 를 기다려 보여 줌 | 화면 `== 끝` 과 watch 한 줄 |
| 2 | kgy | watch | 30 초마다 단계 표 · 묶음마다 경로 수 · 조각마다 지금 경로 (NEB 걸음 · fmax · CI 켬/끔) · GPU · 경고 · 판정 | 끝 줄 (`END` 또는 `멈춤`) |
| 3 | kgy | **회수** | 끝 (또는 멈춤) 뒤 — 내보내기 → 지문 → 누출 검사 → 커밋 → 푸시 | 원자료 커밋 |
| 4 | 여기 | 판독 | 판정 줄 · E3 줄 · G0 ⑥ 고르기 → S0-5 (DFT NEB 두 경로) 블록 | 메인 세션이 open_items 에 |

러너 단계 (`MODE=S03`): **CHECK** (봉인 · fairchem/ase 판 · UMA 체크포인트 해시 · 단일점 1 · S0 원자료 지문 · 경로 계획 = 블록이 박은 수) →
**N** (NEB 15 경로 · 조각 2 개 동시 · 경로마다 끝점 이완 → 자리 검사 → NEB → 기록 한 줄 · 실패 경로도 `failed` 로 적고 다음 경로로) →
**C** (회수 정리 — 곡선 판독 다시 셈 · E3 줄 · G0 ⑥ 고르기 · 실패 경로가 있거나 고르기가 안 되면 쓰고 나서 멈춤) → **END**.
멈추면 `STOPPED.txt` 와 판정 줄이 남아요 (러너는 고치거나 다시 돌리지 않아요 — 사용자 결정).

걸리는 시간 (어림 · 실측 아님): S0-1 의 UMA 이완이 힘 한 번에 ≈ 0.1 s 였어요 (배치 중간값 4.1 s · 30–40 걸음). NEB 한 걸음은 안쪽 상 7 개라 ≈ 0.7 s ·
경로마다 끝점 이완 + NEB 100–400 걸음이면 1–5 분 · 1,500 걸음을 다 쓰면 ≈ 20 분 → 15 경로 · 조각 2 개면 20 분 – 1 시간 반쯤이에요.
GPU 메모리는 UMA 둘 (조각마다 하나) 이라 S0-1 U 단계 (≈ 6.5 GB) 근처일 거예요 — watch `GPU` 줄에 이 런 최대가 나와요.

## 결과 전 기준 — 무엇이 나오면 다음으로 가나 (값을 보기 전에 정함 · 12-17)

**S0-3 기준 채움** = 아래 다섯이 다:
1. 경로 계획 = 블록이 박은 수 (`CuI=2,1,1;Zr8c=6,-,1;Zr4b=2,1,1` — 묶음마다 탈출 · 첫 껍질 · 먼) = **15 경로**. 탈출 홉은 `li2s_orbits.escape_hops` (Cu/I 는 D04 합집합) 로 세고
   `li2s_screen.expected_escape_hops_for_orbit` 가 C* 이름에서 따로 낸 목록과 같아야 해요.
2. 15 경로가 다 기록됨 — 경로마다 한 줄 (같은 봉인 · 같은 원자료 지문 · 같은 계획 해시).
3. 경로마다 끝점 둘이 매니페스트 `uma_relax` (FIRE · fmax 0.05 eV/Å · 1,500 걸음 · 고정 셀) 로 수렴 · 시작 끝점 (원자료 C* 또는 풀어낸 상태) 의 UMA 단일점이 원자료 단일점과 0.01 eV 안
   (이미 이완된 구조라 보통 0 걸음).
4. 끝점이 멀쩡한 (자리 검사 통과) 경로는 NEB 가 매니페스트 `uma_neb` 대로 수렴 — 상 9 (D01 안쪽 7) · IDPP 첫 경로 · 스프링 0.1 eV/Å² · improvedtangent (D03) ·
   CI 없는 띠 fmax 0.05 → CI fmax 0.03 · 합계 1,500 걸음 (D02).
5. 회수: 기록 값으로 곡선 판독 (`neb_profile` — 봉우리 수 · 구경꾼 0.8 Å) 을 다시 세어 기록과 같음 → 묶음 셋의 E3 줄 (`e3_summary` — 근처 = 탈출 장벽의 최소 · 먼 = 먼 경로 KRA) →
   **G0 ⑥ 고르기** (S0-5 DFT NEB 두 경로): Zr = 원자료 `collect/qe_collect.json` 의 DFT 단일점 (Zr8c_cstar · Zr4b_cstar · D08) 에서 낮은 상태 (`pick_lower_state`) 의 탈출 홉 중
   UMA 탈출 장벽이 가장 낮은 것 (`lowest_escape`) · Cu/I 같은 규칙. 고른 것은 `neb_collect/e3.json` 의 `g0_6_pick` 에 기록돼요 (이 노트에는 안 적어요).

**멈춤 (사용자 결정)**:
- 원자료 지문 · 파일 sha256 · 봉인 · 행 대조 (picks ↔ C* 행 · e2 승자 ↔ 풀어낸 행 · far_site · qe_collect ↔ 행 · 자리 검사) 가 다름 — ④ · ⑤ · CHECK 에서 시작 안 함.
- 경로 계획 ≠ 블록의 경로 수 · 탈출 홉 ≠ `expected_escape_hops_for_orbit` — ⑤ · CHECK 에서 시작 안 함.
- 시작 끝점의 UMA 단일점 ≠ 원자료 단일점 (0.01 eV 넘게 — 같은 구조 · 같은 계산기가 아님) · 예외 (크래시) — 그 조각이 기록 없이 바로 멈추고 러너는 N 에서 멈춰요.
- **실패 경로 (회수 C 에서 멈춤)** — 끝점 이완 미수렴 · NEB 미수렴 · 곡선 판독 실패 = 그 경로는 `failed` (값 없음 · 0 아님 · 곡선은 기록) 로 적고 **그 조각은 다음 경로로 가요**
  (S0-1 U 단계와 같은 꼴 · 12-17). N 이 15 경로를 다 적은 뒤 C 가 `neb_collect/` (E3 줄 — failed 는 `e3_summary` 대로 번져요 · G0 ⑥ 고르기 시도 · 실패 목록) 를 쓰고
  멈춰요 — 판정 줄 `멈춤 … · 실패 경로 n (번호 · 경로 · 이유 …) · G0 ⑥ 고르기 됨|불가`. 다시 붙이면 경로는 다 기록돼 있어 바로 C 로 가서 같은 자리에서 멈춰요.
- 회수: 기록 수 ≠ 계획 · 기록된 곡선 판독 ≠ 기록 값으로 다시 센 것 (이때는 `neb_collect/` 를 안 써요).
- **G0 ⑥ 고르기 불가** — 고른 Zr 상태 또는 Cu/I 의 탈출 홉이 하나라도 ok 가 아님 ('안장점 하나 아님' · site_reconstructed · 값 없음 · failed) 이거나 탈출 홉이 없음.
  판독기 `gate_g0` ⑥ 이 탈출 홉 전부의 ok UMA 값을 요구해서 가장 낮은 홉을 정할 수 없어요. 이때도 E3 줄은 `neb_collect/e3.json` 에 남겨요 (C 에서 멈춤).

**기록만 (멈춤 아님)**:
- '안장점 하나 아님' (극대 둘 이상 · 구경꾼 원자 변위 > 0.8 Å) · `site_reconstructed` (끝점 자리 바뀜 — NEB 안 돌림 · 끝점 에너지는 표지 달고 기록) — G0 ⑥ 에 쓰는 두 묶음의 탈출 홉이 아니면.
  표지가 붙은 묶음의 E3 줄은 `e3_summary` 대로 탈출 최소에 표지가 합쳐지거나 (값 없는 홉이면) failed 로 남아요 — 순위에서는 보류예요 (카드 §12).
- 먼 경로 '비대칭' (|E_f − E_i| > 0.03 eV · D05 = 기록만).
- (가) 첫 껍질 안 경로 — 덫 안 맴돌기 · 순위에 안 써요 · Zr8c 는 정의 안 됨 (8c 첫 껍질 6 자리 사이에 <100> 변이 없어요 · 경로 없음 · 이유만 기록).
- 고르지 않은 Zr 상태의 E3 줄 · 홉 수 검산 한 줄 (300 K · ν₀ 10¹³ s⁻¹ 가정 — 장벽을 문장에 쓸 때는 그 자리에서 T 를 다시 적어요).

- 이 단계에도 **G0 판정이 없어요** — G0 ⑥ 숫자 판정 (|UMA − DFT| ≤ 0.10 eV) 은 S0-5 DFT NEB (두 경로 · 끝점 이완 포함) 뒤 `gate_g0` 이 해요. 순위 · G1 · G4 도 여기서 안 해요.
- 판정 줄의 '기준 채움' 은 G0 통과가 아니에요 · '멈춤' 은 실패가 아니라 미리 정한 멈춤 자리예요.

## 경로 계획 — 커밋된 C* · 풀어낸 상태에서 (기하만 · 값 없음)

카드 §2 E3 그대로: 홉은 <100> 최근접 (a/2 · 8c 단순 입방 부격자) 만 · (나) 탈출 = C* 의 첫 껍질 공공마다 첫 → 둘째 껍질 홉 (대칭이 같은 홉은 하나로 · 중복 수 기록) ·
(가) 첫 껍질 안 = 첫 껍질에 <100> 변이 있는 결함 (4a 자리 I_S · 4b 침입) 둘레만 · (다) 먼 = 풀어낸 상태 (E2 승자) 에서 옮긴 공공을 <100> 로 한 번 (두 끝점의 남은 결함까지 최소 거리가 가장 큰 변).
경로마다 KRA = E‡ − ½(E_i + E_f) · 탈출 = E‡ − E(근처 쪽) · 포획 = E‡ − E(먼 쪽) 셋을 다 기록해요 — 근처 쪽은 탈출 · 첫 껍질 = 시작 끝 · 먼 경로 = 남은 결함에 더 가까운 끝 (셋 다 끝 쪽).
끝 끝점은 `hop_endpoint` 로 시작 구조에서 Li 하나만 옮겨 만들어요 (원자 순서 같음 · 감싸지 않은 좌표).

| 묶음 | C* (원자료) | 탈출 (나) | 첫 껍질 (가) | 먼 (다) | 계 |
|---|---|---|---|---|---|
| CuI (Cu 8c + I 4a + 공공 1) | `8c+4a+1V\|n3\|X00\|V28` | 2 (28→7 ×2 · 28→25 ×1) | 1 (I 둘레 · 28→6 ×2) | 1 (풀어낸 V53 → 14) | 4 |
| Zr8c (Zr 8c + 공공 3) | `8c+3V\|n3\|X-\|V28.30.37` | 6 (28→6 · 28→7 · 30→2 · 30→5 · 30→18 · 30→21 · 각 ×2) | — (정의 안 됨 · 8c) | 1 (풀어낸 V30.34.37 의 34 → 22) | 7 |
| Zr4b (Zr 4b + 공공 4) | `4b+4V\|n3\|X-\|V00.01.31.37` | 2 (0→28 ×4 · 0→30 ×8) | 1 (4b 둘레 · 0→39 ×4) | 1 (풀어낸 V00.26.31.37 의 26 → 35) | 4 |

경로 이름 = `<묶음>:<escape|first_shell|far>:<from>-><to>|<끝 배치 궤도>` (탈출의 hop_id 는 `expected_escape_hops_for_orbit` 꼴 그대로) — 계획 파일 `neb_plan.json` 에 15 줄 · 실행 폴더마다 같아야 이어 돌아요.

## 블록 S0-3 — kgy (GPU run: UMA NEB · 러너는 tmux · CPU 는 검사만)

**kgy — GPU run (UMA NEB 15 경로 · 끝점 이완 · 조각 2 · tmux 러너) · CPU 는 검사만 (지문 · 판 · 봉인 · 원자료 · 경로 계획 읽기 · run 아님 · 이 블록은 길어야 12 분 뒤 손을 놓아요)**.

- ① GPU — 합계 8,000 MiB 초과 또는 1,024 MiB 넘는 계산 프로세스가 있으면 멈춰요 (S0-1 과 같은 문턱 · θ V1 같은 다른 잡이 돌면 여기서 멈춰요). 러너도 CHECK · N 전에 다시 봐요.
  kgy 의 이 계정은 프로세스별 조회가 막혀 있어요 (`--query-compute-apps` 가 `Process-level GPU information is restricted.` 한 줄 · rc 1 — 사용자 진단 12-17) —
  S0-1 · S0-2 블록은 이걸 '프로세스 0 개' 로 읽고 지나갔어요. 이제는 **그 한 줄일 때만** 합계 ≤ 8,000 MiB 와 5 초 간격 사용률 3 번 (`utilization.gpu`) 이
  다 정수 ≤ `GPU_UTIL_MAX` = 30 % 일 때 비었다고 보고 판단 한 줄을 찍어요 (`GPU 프로세스별 조회 막힘 → 합계 … MiB · 사용률 …/…/… % 로 판단 (사용자 12-17 '합계와 사용률')`).
  30 % 인 까닭 — kgy 는 우리 잡이 없을 때도 사용률 13–20 % · 메모리 ≈ 3.8 GB 가 늘 잡혀요 (12-17 읽기 확인 · 12-09 에도 3,953 MiB) · 10 % 면 늘 못 시작해서 사용자가 12-17 '30 % 로 올림' 으로 정했어요.
  다른 오류 글 · 빈 출력 · 정수 아닌 줄 · 사용률 > 30 % · 시간 초과는 다 '바쁨' 이에요 (모르면 안 써요) · `nvidia-smi` 는 부를 때마다 10 초 안에 안 끝나면 끊어요 (블록 · 러너 · watch).
- ② 두 번 띄우지 않기 — tmux `li2s_s03` 가 있거나 러너 PID 가 살아 있으면 멈춰요 (러너 안에도 실행 폴더 잠금이 있어요).
- ③ worktree `~/work/wt_li2s_s0` (S0-1 이 쓴 것) 에서 받고 바꿔요 · ④ 지문 열넷 — 도구 · 카드 · 매니페스트 · PP 목록 · MP 껍질 · S0 원자료 `SHA256SUMS` (그리고 원자료 71 파일을 다시 셈) ·
- ⑤ 검사용 — `check` (봉인 · fairchem-core · ase 판) 와 `neb-plan` (원자료 대조 · 경로 계획 = `EP`) · CPU 수 초 ·
- ⑥ tmux `li2s_s03` 에서 러너 (`MODE=S03` · `NSHARD=2`) · 실행 폴더 `~/work/runs/li2s_s03_kgy_run1` · 러너는 시작할 때 도구와 S0 원자료를 실행 폴더 `snap/` 으로 떠서 거기서 돌아요 ·
- ⑦ CHECK (UMA 올림 · 체크포인트 = 봉인 해시 · 단일점 1 · 원자료 · 계획) 를 길어야 600 초 기다려 상태를 보여 줘요.
- 화면: ① GPU 사용량 (막힌 계정이면 판단 한 줄 · 사용률 3 번에 10 초) · ③ 커밋 한 줄 · ④ `✓ 열넷 · 원자료 71 파일` · ⑤ `봉인 0ddb3b2d0826… 통과 …` 와 `경로 계획 — CuI 탈출 2 · … = 15 경로 …` · ⑦ `PHASE=N` (또는 멈춘 자리) 와 `[check]` · `[plan]` 줄 · 끝에 watch 한 줄.

```bash
set +H; echo "kgy — GPU run (UMA NEB 15 경로 · 끝점 이완 · 조각 2 · tmux 러너) · CPU 는 검사만 (지문 · 판 · 봉인 · 원자료 · 경로 계획 읽기 · run 아님 · 이 블록은 길어야 12 분 뒤 손을 놓는다)"
B=claude/evac-2026-12-16; MAIN=$HOME/lldvar; W=$HOME/work/wt_li2s_s0; PY=$HOME/apps/miniforge3/envs/uma/bin/python; SEAL=0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe; R=$HOME/work/runs/li2s_s03_kgy_run1; T=li2s_s03; M=db/inputs/li2s_cathode_doping_stage0_2026_12_08; K=db/raw/li2s_cathode_doping_stage0_2026_12_16/kgy_s0; KS=c0017f8d23001b7bdf20ab984f72d256a325bae444caacf7c47433382b458dfa; EP='CuI=2,1,1;Zr8c=6,-,1;Zr4b=2,1,1'
GPU_UTIL_MAX=30; NV(){ timeout -k 2 10 nvidia-smi "$@"; }
gpu_free(){ local q u a rc t v i us=; q=$(NV --query-gpu=memory.used,memory.total --format=csv,noheader,nounits 2>/dev/null | head -1); u=${q%%,*}; u=${u// /}
  [[ $u =~ ^[0-9]+$ ]] || { echo "⛔ GPU 합계를 못 읽었다 (${q:-빈 출력}) — 모르면 안 쓴다"; return 1; }
  echo "  GPU ${u} / ${q#*, } MiB"; [ "$u" -le 8000 ] || { echo "⛔ 다른 잡이 이 GPU 를 쓰고 있다 (합계 8000 MiB 초과) — 빌 때 다시"; return 1; }
  a=$(NV --query-compute-apps=pid,used_memory --format=csv,noheader,nounits 2>&1); rc=$?
  if [ $rc -eq 0 ]; then while IFS= read -r v; do [ -z "${v//[[:space:]]/}" ] && continue; [[ $v =~ ^[[:space:]]*[0-9]+,[[:space:]]*([0-9]+)[[:space:]]*$ ]] || { echo "⛔ 프로세스 줄을 못 읽었다 ($v) — 모르면 안 쓴다"; return 1; }; [ "${BASH_REMATCH[1]}" -lt 1024 ] || { echo "⛔ 다른 잡이 이 GPU 를 쓰고 있다 (1024 MiB 넘는 계산 프로세스 — $v) — 빌 때 다시"; return 1; }; done <<< "$a"; echo "  계산 프로세스 $(printf '%s' "$a" | grep -c '[0-9]') 개 (1024 MiB 넘는 것 없음)"; return 0; fi
  t=${a#"${a%%[![:space:]]*}"}; t=${t%"${t##*[![:space:]]}"}; [ "$t" = "Process-level GPU information is restricted." ] || { echo "⛔ 프로세스별 조회 실패 (rc $rc · ${t:-빈 출력}) — 모르면 안 쓴다"; return 1; }
  for i in 1 2 3; do [ $i -gt 1 ] && sleep 5; v=$(NV --query-gpu=utilization.gpu --format=csv,noheader,nounits 2>/dev/null | head -1); v=${v// /}; us=${us:+$us/}$v; [[ $v =~ ^[0-9]+$ ]] && [ "$v" -le $GPU_UTIL_MAX ] || { echo "⛔ 프로세스별 조회 막힘 · 사용률 ${us} % (${GPU_UTIL_MAX} % 넘음 또는 못 읽음) — 다른 잡이 도는 것으로 본다"; return 1; }; done
  echo "  GPU 프로세스별 조회 막힘 → 합계 ${u} MiB · 사용률 ${us} % 로 판단 (사용자 12-17 '합계와 사용률')"; }
( echo "== ① GPU — 다른 잡이 이 카드를 쓰면 멈춘다" && gpu_free \
 && echo "== ② 두 번 띄우지 않는다 — tmux $T · 러너 PID" \
 && { ! tmux has-session -t $T 2>/dev/null || { echo "⛔ tmux $T 가 이미 있다 — 도는 중이면 watch 로 보고, 끝났으면 tmux kill-session -t $T 뒤에"; false; }; } \
 && { ! { [ -s $R/runner.pid ] && kill -0 "$(cat $R/runner.pid)" 2>/dev/null; } || { echo "⛔ 러너가 이미 돈다 (PID $(cat $R/runner.pid))"; false; }; } \
 && echo "== ③ 판 받기 — worktree ${W/#$HOME/\~} (있으면 그 worktree 에서 받고 바꾼다)" \
 && if [ -e $W ]; then git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD; else git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --detach $W FETCH_HEAD; fi \
 && git -C $W log --oneline -1 | cut -c1-90 \
 && echo "== ④ 지문 — 도구 · 카드 · 매니페스트 · PP 목록 · MP 껍질 · S0 원자료 (SHA256SUMS 지문 + 파일 다시 셈)" \
 && ( cd $W && printf '%s\n' \
   "7d1ff9887e4830ab5a103629eac8869557da9315f6e500308c6f60b501a3b7fa  tools/doping/li2s_stage0_run.py" \
   "c56909b5fa91c6bd3be520efe60a91cb08d2d3fbc0dcf5a9ce177b869530055c  tools/doping/run_li2s_stage0_kgy.sh" \
   "516c0644bda94675a2b7f94699581fe5e8f0ef826e0938b2883282c3c979898f  tools/doping/watch_li2s_stage0.sh" \
   "d0292a02ea38ba14ea4f1dbf600af3b336a53145790babbbc572dcc098d1522a  tools/doping/li2s_screen.py" \
   "9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095  tools/doping/li2s_orbits.py" \
   "7f6d083256aeff1c20549a2a926b9ac3d93eea68fe938d4295098d0c2de2a78a  tools/doping/run_uma_screening.py" \
   "f7ccf0edf3572e62b318e8b6166cec2365337e23fef10eeecb1940bd0fbb9e05  tools/doping/_provenance.py" \
   "40306eaea0ed76d733d9fd46c8c9cff920bdc71f79de9d1107385433e1200163  tools/sei/build_neb_inputs.py" \
   "d372044fb5da58a010a7777ec37e82df59865a47523e11c3d9511d1154c61c12  tools/sei/collect_neb.py" \
   "5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777  db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json" \
   "6c2a0c33c45cb462fc92676470228fee35d84985397768d1765e4c2ece77ed24  $M/manifest.json" \
   "5eda0478b1eee6d941ddd54f720e29128f3c86ee8ee14bc34728b96a6c3e16da  $M/pseudo/SHA256SUMS" \
   "39417e6e064d4f8e508233e6bc14692fab3c7a629ef6f9e60a22270c449422d9  db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/manifest_shell.json" \
   "$KS  $K/SHA256SUMS" \
   | sha256sum -c --quiet - ) && ( cd $W/$K && sha256sum -c --quiet SHA256SUMS ) && echo "  ✓ 열넷 · 원자료 $(wc -l < $W/$K/SHA256SUMS) 파일" \
 && echo "== ⑤ 판 · 봉인 · 원자료 · 경로 계획 — 검사용 (CPU · 봉인 검증 · 판 읽기 · 원자료 대조 · 계획 셈 · run 아님 · 길어야 120 초씩)" \
 && { [ -x $PY ] || { echo "⛔ ${PY/#$HOME/\~} 가 없다"; false; }; } \
 && timeout 120 $PY $W/tools/doping/li2s_stage0_run.py check --expect-seal $SEAL \
 && timeout 120 $PY $W/tools/doping/li2s_stage0_run.py neb-plan --expect-seal $SEAL --src $W/$K --src-sums $KS --expect-plan "$EP" \
 && echo "== ⑥ 러너 시작 — tmux $T (CHECK → N → C) · 실행 폴더 ${R/#$HOME/\~}" \
 && mkdir -p $R && tmux new-session -d -s $T "MODE=S03 PY=$PY SEAL=$SEAL SRC=$K SRC_SUMS=$KS EXPECT_PLAN='$EP' NSHARD=2 bash $W/tools/doping/run_li2s_stage0_kgy.sh $W $R 2>&1 | tee -a $R/runner.log" \
 && echo "== ⑦ CHECK 를 기다린다 (UMA 올림 · 체크포인트 · 단일점 1 · 원자료 · 경로 계획) — 길어야 600 초" \
 && { for i in $(seq 60); do sleep 10; P=$(sed -n 's/^PHASE=//p' $R/state.txt 2>/dev/null); case "$P" in N|C|END|STOP) break;; esac; done; sed 's/^/  /' $R/state.txt 2>/dev/null | head -3; true; } \
 && { [ ! -e $R/STOPPED.txt ] || { echo "⛔ 러너가 멈췄다 —"; tail -n +2 $R/STOPPED.txt | cut -c1-300; false; }; } \
 && grep -a -e '^\[check\]' -e '^\[plan\]' $R/runner.log | cut -c1-160 \
 && echo "== 끝 — 러너는 tmux $T 에서 돈다 · 감시는 아래 한 줄을 붙인다" \
 && echo "watch -n 30 'bash \$HOME/work/wt_li2s_s0/tools/doping/watch_li2s_stage0.sh \$HOME/work/runs/li2s_s03_kgy_run1'" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

- ⑦ 에서 600 초 안에 `PHASE=N` 이 안 나와도 (GPU 대기 · 느린 첫 올림) 러너는 계속 돌아요 — watch 로 봐요.
- 블록은 푸시하지 않아요 (올릴 것이 아직 없어요). 원자료는 회수 블록이 올려요.

## watch 한 줄

```bash
watch -n 30 'bash $HOME/work/wt_li2s_s0/tools/doping/watch_li2s_stage0.sh $HOME/work/runs/li2s_s03_kgy_run1'
```

화면 (줄마다 이름표): 머리 `══ Li₂S 0 단계 S0-3 · UMA NEB · kgy · <시각> ══` · `tmux` (세션 `li2s_s03` · 러너 PID 살았나 — `kill -0`) · `폴더` (`~` 로 줄임) · `단계` (지금 단계 · 언제부터 · 한 줄 설명) ·
`단계표` (CHECK · NEB · 회수 — `[대기|진행|끝|멈춤]`) 와 그 아래 묶음마다 경로 수 (`CuI 2/4 [진행] · Zr8c 0/7 [대기] · …` — 기록 0 이면 `[대기]` ·
실패 경로는 `실패 n` 을 붙여요 · failed 도 기록이라 다 적으면 그 묶음 · NEB 는 `[끝]` 이고 멈춤은 회수 `[멈춤]` 으로 보여요 · N 에서 멈춘 런만 덜 끝난 묶음이 `[멈춤]`) ·
`NEB` (경로 기록 / 계획 · 실패 · 표지 (안장점 하나 아님 · site) · 최근 경로 중간값 · 남은 시간 어림) · `지금` (조각마다 지금 경로 · 끝점 이완 또는 NEB 띠 (CI 끔) / NEB CI 켬 · 걸음 · fmax · 시각) ·
`GPU` (지금 / 이 런 최대 · 막힌 계정이면 그 아래 `GPU 문` 두 줄 — 러너가 합계 + 사용률로 판단한 마지막 단계 · 시각과 판단 한 줄) ·
`⚠ 경고` (실패 경로 — 적고 넘어감 · 회수 C 에서 멈춘다 · ⛔ 줄 · Traceback · GPU 대기 (이유) · 러너가 표시 없이 사라짐 — 표지는 기록만이라 경고가 아니에요) · `끝` ·
`판정` (구동기가 쓴 `verdict.txt` 글자 그대로 · S0-3 · G0 ⑥ · G0 · 멈춘 자리로 줄만 나눠요). 창이 좁으면 `COLS=200` 을 앞에 붙여요.

## 회수 블록 — kgy (끝 · 멈춤 뒤 · 검사용 CPU 수십 초 → 커밋 → 푸시)

**kgy — 회수: 검사용 (파일 모으기 · 지문 · 누출 검사 · run 아님 · CPU 수십 초 · 길어야 600 초) → 커밋 → 푸시**.
멈춘 런도 그대로 회수해요 (멈춘 자리까지의 경로 기록 · `STOPPED.txt` · 판정 줄 · 있으면 `neb_collect` 가 같이 가요 · CHECK 에서 멈춘 런은 올릴 기록이 없어 ③ 에서 멈춰요).

- ① `END.txt` 나 `STOPPED.txt` 가 있고 러너 PID 가 죽었을 때만 · 판정 줄을 보여 줘요 · ② worktree 를 받고 올릴 폴더 `db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s03` 가 비었나 ·
- ③ `export` — `neb_meta.json` · `neb_plan.json` · 경로 기록 (`neb/records.jsonl.gz` · 상 9 의 에너지 · 좌표 · 끝점 · 자리 검사 · 곡선 판독) · 상 구조 (`neb/images.extxyz.gz`) · FIRE 로그 (`neb/logs/p01–15.log`) ·
  `neb_collect/` (E3 줄 · G0 ⑥ 고르기 · 요약) · 벽시계 (`timings.json`) · 판 (`software.json`) · 도구 스냅숏 지문 · `SHA256SUMS` ·
- ④ 누출 — 홈 경로 · 계정 · 주소 · 기계 이름 · 키 꼴이 하나라도 있으면 푸시 안 해요 (압축 파일은 풀어서 봐요) · 마지막 줄이 커밋 → 받기 → 얹기 → 푸시.

```bash
set +H; echo "kgy — 회수: 검사용 (파일 모으기 · 지문 · 누출 검사 · run 아님 · CPU 수십 초 · 길어야 600 초) → 커밋 → 푸시"
B=claude/evac-2026-12-16; W=$HOME/work/wt_li2s_s0; PY=$HOME/apps/miniforge3/envs/uma/bin/python; SEAL=0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe; R=$HOME/work/runs/li2s_s03_kgy_run1; O=db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s03
( echo "== ① 러너가 끝났나 — END 또는 STOPPED (도는 중이면 안 모은다)" \
 && { [ -e $R/END.txt ] || [ -e $R/STOPPED.txt ] || { echo "⛔ 아직 돈다 (END · STOPPED 없음) — watch 로 보고 끝난 뒤에"; false; }; } \
 && { ! { [ -s $R/runner.pid ] && kill -0 "$(cat $R/runner.pid)" 2>/dev/null; } || { echo "⛔ 러너 PID 가 아직 산다"; false; }; } \
 && sed 's/^/  /' $R/verdict.txt | cut -c1-300 \
 && echo "== ② 판 받기 — worktree ${W/#$HOME/\~} · 올릴 폴더가 비었나" \
 && git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD && git -C $W log --oneline -1 | cut -c1-90 \
 && { [ ! -e $W/$O ] || { echo "⛔ $O 가 이미 있다 — 덮어쓰지 않는다"; false; }; } \
 && echo "== ③ 모으기 — 경로 기록 · 계획 · 상 구조 · FIRE 로그 · E3 줄 · G0 ⑥ 고르기 · 벽시계 · SHA256SUMS" \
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
) && cd $W && git commit -q -m "li2s cathode doping stage 0: kgy S0-3 raw (UMA NEB 15 paths, E3 rows, G0 pick for S0-5)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01Er41drwDRfvL6hhZbVtBiw" && git fetch -q origin $B && git rebase -q FETCH_HEAD && git push origin HEAD:$B || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (푸시만 실패했으면 아래 '푸시만 다시')"
```

### 푸시만 다시 (회수 블록이 `== 끝` 까지 갔는데 푸시만 실패했을 때)

```bash
cd $HOME/work/wt_li2s_s0 && git log --oneline -1 | cut -c1-90 && { git cat-file -e HEAD:db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s03/SHA256SUMS || { echo "⛔ 이 커밋에 S0-3 회수 원자료가 없다 — 푸시 안 함"; false; }; } && git fetch -q origin claude/evac-2026-12-16 && git rebase -q FETCH_HEAD && git push origin HEAD:claude/evac-2026-12-16
```

## 다시 붙는 법 (끊김 · 멈춤 · 재부팅)

- **러너가 끝 표시 없이 사라짐** (tmux 가 닫힘 · 재부팅 · watch 의 `⚠ 러너가 끝 · 멈춤 표시 없이 사라졌다`) → S0-3 블록을 **그대로 다시** 붙여요.
  기록된 경로는 건너뛰고 (같은 봉인 · 원자료 · 계획 기록만), 끊긴 경로는 끝점 이완부터 처음부터 다시 돌아요. 회수 정리가 끝났으면 같은지만 보고 그대로 둬요.
- **멈춤 CHECK** (GPU 대기 6 시간 · 판 · 체크포인트 · 원자료 · 계획) → `STOPPED.txt` 를 보고 원인이 사라졌으면 블록을 다시 붙여요 (지문 · 계획이 다르면 블록 · 노트를 고쳐야 해요 — 사용자 결정).
- **멈춤 N** (예외 · 단일점 대조 실패 · 잘린 줄 · 신호) → `STOPPED.txt` 와 그 조각 로그 (`logs/neb_s*.log` 의 ⛔ · Traceback) 를 보고 원인이 사라졌으면 블록을 다시 붙여요
  (적힌 경로는 건너뛰어요) · 원인을 모르면 회수 블록으로 올려 여기서 같이 봐요.
- **멈춤 C · 실패 경로** (끝점 이완 미수렴 · NEB 미수렴 · 곡선 판독 실패 — 적고 넘어가서 N 은 다 돌았어요) → **사용자 결정** 자리예요. `neb_collect/e3.json` 에 E3 줄 ·
  G0 ⑥ 고르기 (됨 · 불가) · 실패 목록이 있어요 — 회수 블록으로 올려 여기서 같이 봐요. 다시 붙이면 바로 C 로 가서 같은 자리에서 또 멈춰요
  (설정은 봉인이라 같은 설정으로 다시 돌려도 같은 곡선이에요 · 실패 경로를 다시 돌리려면 사용자 결정 · 새 블록).
- **멈춤 C · 고르기 불가** (`G0 ⑥ 고르기 불가` · 실패 경로 없음) · 기록 수 · 판독 대조 → **사용자 결정** 자리예요. E3 줄은 `neb_collect/e3.json` 에 남아 있어요 — 회수 블록으로 올려요.
- **잘린 마지막 줄** (`⛔ … 마지막 줄이 잘렸다`) → 러너가 죽은 뒤에 한 번:
  `$HOME/apps/miniforge3/envs/uma/bin/python $HOME/work/wt_li2s_s0/tools/doping/li2s_stage0_run.py fix-tail --expect-seal 0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe --run $HOME/work/runs/li2s_s03_kgy_run1`
  (꼬리를 `<파일>.torn` 으로 옮겨요 · 그 경로는 다시 돌아요) → S0-3 블록.
- **회수 블록이 ④ 누출에서 멈춤** → 올리지 않은 채로 여기 알려 주세요. 다시 돌리기 전에 `git -C $HOME/work/wt_li2s_s0 reset -q && rm -rf $HOME/work/wt_li2s_s0/db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s03` (만든 묶음만 지워요).

## S0-3 뒤 — 이번에 안 만든 것

| 블록 | 어디 | 하는 일 | S0-3 에서 받는 것 |
|---|---|---|---|
| S0-4 | kgy GPU · QE | DFT E4 — 이온 이완 4 + 고정 점유 nscf 5 · 역방향 4 의 구조 | (S0-3 과 무관 · S0-1 의 C*) |
| S0-5 | kgy GPU · QE | DFT NEB 두 경로 (끝점 이완 포함) · 역방향 끝점 4 | `neb_collect/e3.json` 의 `g0_6_pick` (Zr · Cu/I 홉 · UMA 끝점 geometry_hash) · `neb/images.extxyz.gz` |
| S0-6 | kgy GPU · UMA | 역방향 — DFT 구조 8 에서 UMA 단일점 | S0-4 · S0-5 의 DFT 구조 |
| 판독 | 여기 | G0 ①–⑥ (`gate_g0` · ⑥ 의 `uma_escape_hops` 는 `g0_6_pick` 에서) · G1 | 앞방향 11 + 역방향 8 · E3 줄 |

- `gate_g0` ⑥ 은 NEB 끝점 행의 geometry_hash 를 DFT 끝점 (S0-5) 으로 대조해요 — `g0_6_pick` 의 UMA 끝점 해시는 S0-5 입력을 만들 때 출발 구조 확인용이에요.

## 시험 — 이 세션 (가짜 HOME · 가짜 대역 · 진짜 도구)

`tools/doping/test_stage0_s03_kgy_blocks.sh` 가 이 노트에서 블록 넷 (S0-3 · watch · 회수 · 푸시만 다시) 과 '다시 붙는 법' 의 두 줄 (fix-tail · 누출 정리) 을 그대로 꺼내 가짜 HOME 에서 돌려요
(봉인 · 매니페스트 지문 · 원자료 지문만 시험용으로 바꿔요 — 가짜 체크포인트 해시로 다시 봉인한 매니페스트 · 장난감 계산기로 만든 S0 원자료라서요).
대역: `fairchem` (매끈한 장난감 `_ToyHop` — Li 는 8c · S 는 4a · 도펀트는 모든 자리의 가우스 우물 + 도펀트–Li 밀어냄 · <100> 홉에 안장점 하나 · `hf_hub_download` 로 체크포인트를 열어요) ·
`huggingface_hub` · `torch` · 판 메타데이터 · `nvidia-smi` · `hostname` · S0 원자료 (`_fake_s0_src` — 커밋된 것과 같은 C* 이름 · 장난감 이완 · DFT 단일점 = 장난감 − 1000 eV · Zr 4b 를 낮게).
장난감 선택지 (noise · mid · push · bump · slow) 는 가짜 fairchem 이 환경변수로 켜요 — push · bump 는 Zr8c 구조 (Zr 이 8c 자리) 에만, noise 는 한 홉 (Zr8c 30→18) 의
가운데를 Li 가 지날 때만 걸어요 (다른 묶음의 시작 끝점은 그대로라 원자료 단일점 대조가 안 깨지고, 실패 경로가 하나뿐이라 15 경로가 금방 끝나요).
가짜 `nvidia-smi` 는 프로세스별 조회 꼴을 고를 수 있어요 — 보통 · 막힘 (stdout · stderr) · 다른 오류 글 · rc 1 빈 출력 · 정수 아닌 줄 · 안 끝남 (10 초 끊기) · 사용률은 부를 때마다 다음 값.
구동기 · `li2s_screen.py` · `li2s_orbits.py` · ASE (NEB · FIRE · IDPP) · tmux · flock · git (가짜 원격 · 실제 푸시) 는 진짜예요.

- 양성: S0-3 → CHECK → N (15 경로 · 조각 2) → C → END · 판정 '기준 채움' · watch 줄 · 다시 붙이면 다 건너뜀 → 회수 → 가짜 원격에 커밋 · 푸시 · 남의 푸시 뒤 '푸시만 다시'.
- GPU 문: 막힘 + 사용률 18/20/13 (kgy 바탕) → ① 지나 판단 한 줄 · 러너 CHECK · N 도 같은 갈래 (runner.log · `gpu_gate.txt` · watch `GPU 문`) → END ·
  막힘 + 30/30/30 → ① 지남 (문턱) · 음성 ① 멈춤: 막힘 + 셋째 사용률 31 · 다른 오류 글 · rc 1 빈 출력 · 정수 아닌 프로세스 줄 · 합계를 못 읽음 · 안 끝나는 조회 (10 초 끊기) ·
  블록 ① 지킴 줄을 하나씩 깬 블록 (막힘 글 정확히 · 사용률 문턱 · 사용률 세 번 · 문턱 30 → 31 · 29 · 프로세스 줄 꼴 · 합계 정수 · timeout) 은 그 음성이 빨개져요.
- 음성: GPU 사용 중 · 매니페스트 바뀜 (④) · 봉인 (⑤) · fairchem 판 (⑤) · 원자료 파일 바뀜 (④ `sha256sum -c`) · 원자료 지문 바뀜 (④ `KS` 줄) · 경로 수 다름 (⑤ `neb-plan`) ·
  tmux 두 번 · 러너 두 번 (잠금) · 도는 중 tmux 닫음 (HUP → 멈춤 기록 · 남는 프로세스 없음 → 다시 붙이면 남은 경로만 · 앞 기록 그대로) ·
  NEB 미수렴 (장난감 noise · 한 경로) → 다른 경로는 다 돌고 → C 가 E3 줄 · 고르기 · 실패 목록을 쓰고 멈춤 → 다시 붙여도 같은 C 멈춤 → 멈춘 런 회수 · 푸시 ·
  끝점 이완 미수렴 (장난감 push · Zr8c 두 경로) → 다 돌고 C 멈춤 ·
  곡선 봉우리 둘 (장난감 mid) → '안장점 하나 아님' 기록 · ok 아님 → C 에서 G0 ⑥ 고르기 불가 멈춤 · 뛰어든 Li 되밀림 (장난감 bump · 고르지 않는 Zr8c) → site_reconstructed 기록 · END ·
  잘린 마지막 줄 → 멈춤 → fix-tail 줄 → 다시 붙이면 END · 회수 누출 → 푸시 안 함.
- 구동기 `--selftest` (⑬–⑳ 이 S0-3 · 음성 포함) · 러너 · 감시 `--selftest` · 변이 (`tools/doping/li2s_doping_mutations.py --only run` · `--only runner` — 러너의 GPU 문 · S0-3 환경)
  는 지킴 줄을 하나씩 깨서 selftest 가 빨강이 되는지 봐요.
- S0-1 블록 시험 `tools/doping/test_stage0_kgy_run_blocks.sh` 는 이제 S0-1 블록이 핀한 도구 판 (커밋 `fdabc0e8d`) 을 꺼내 돌아요 — 이 노트의 도구 변경이 S0-1 블록 지문을 바꿨어요 (S0-1 은 회수 끝).
- 숫자 (통과 · 빨강 수) 는 시험 출력이 정본이에요 — 이 노트에 박지 않아요.

블록 지문 (꺼낸 블록의 sha256 앞 16 자리 — 붙여넣기 전 대조용) 을 다시 꺼내는 줄 (회수 블록은 `h='## 회수 블록'`):

```text
awk -v h='## 블록 S0-3' 'BEGIN{t="``" "`"} index($0,h)==1{a=1} a&&$0==t"bash"{f=1;next} f&&$0==t{exit} f' kb/projects/li2s_stage0_s03_kgy_blocks_2026_12_17.md | sha256sum | cut -c1-16
```

## 못 본 것 · 확인 못 한 것

- 진짜 UMA 의 NEB — 수렴 걸음 · 시간 · GPU 메모리 · 곡선 모양 (안장점 하나인지 · 구경꾼 변위) 은 시험의 장난감 계산기가 아니라 kgy 에서 처음 봐요. 위 시간 어림은 재 본 값이 아니에요.
- UMA 에서 끝점 이완이 자리를 지키는지 (공공 홉 끝 끝점이 되돌아가거나 이웃이 메우면 site_reconstructed) — 장난감은 일부러 되밀게 만든 경우만 봤어요.
- 원자료 C* 의 UMA 단일점이 kgy 에서 0.01 eV 안으로 다시 나오는지 (S0-1 은 같은 문턱으로 통과했어요 · GPU 비결정성은 그보다 훨씬 작을 거예요).
- fairchem 2.21.0 이 NEB 의 공유 계산기 (상 7 개를 차례로) 에서 이상 없이 도는지 · 두 조각이 한 GPU 에서 같이 돌 때 메모리 — CHECK 의 단일점 1 번만 봐요.
- ASE 3.29.0 (kgy) 의 FIRE 로그 줄 꼴 — 시험은 3.30.0 에서 돌았어요. 꼴이 달라도 NEB 는 돌고 기록 값은 `uma_neb` 가 주지만, watch 의 걸음 · fmax · CI 표시와 기록의 `ci_ran` · `segments` 가 비어 보일 수 있어요.
- `neb_profile` 의 봉우리 셈은 수치 허용이 없어요 (같은 값이 이어질 때만 묶어요) — 진짜 곡선에서 아주 얕은 둘째 봉우리도 '안장점 하나 아님' 으로 셀 수 있어요 (카드 그대로 · 판독기 규칙).
