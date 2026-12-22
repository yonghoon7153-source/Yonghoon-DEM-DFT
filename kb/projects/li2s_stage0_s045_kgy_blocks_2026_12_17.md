---
title: Li₂S 양극 도핑 0 단계 — kgy S0-4 · S0-5 블록 (DFT E4 이온 이완 4 · DFT NEB 두 경로 · watch · 잠깐 멈춤 · 회수)
date: 2026-12-17
updated: 2026-12-22
tags: [li2s-cathode, li2s-doping, stage0, s0-4, s0-5, paste-blocks, kgy, qe, gpu, neb, e4, g0]
status: 블록 준비 (12-17 · 결과 전) · GPU 문 = GN 조임 판 (사용자 12-17 '합계와 사용률' · '30 % 로 올림') · 봉인 0ddb3b2d… · S0 원자료 c0017f8d… · S0-3 원자료 dea09f57… 위에서만 돈다 · 비용 상한 S0-4 40 · S0-5 150 GPU-h · 끝점 공유 = 사용자 12-17 결정 (D-2026-12-17-li2s-cathode-doping-amend2-stage0-gpuh) · 메인 검토 · 합침 257614d30 → ⏭ 사용자가 S0-4 블록을 kgy 에 붙인다
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: single-source
---

# Li₂S 양극 도핑 0 단계 — kgy S0-4 · S0-5 블록 (DFT)

트랙 Li₂S 양극 도핑 (1저자 = 재민 · 계산 쪽 결정 = 사용자). 카드 `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` §2 E3 · E4 · §4 G0 · 비용_상한 (안 고쳤어요) ·
봉인 매니페스트 `db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json` (봉인 `0ddb3b2d…` · `qe` 절 — ecut 60/480 · gaussian 0.005 · 상 7 · path_thr 0.05 · no-CI → CI) ·
앞 블록 노트 `kb/projects/li2s_stage0_kgy_blocks_2026_12_16.md` (S0-1 · S0-2) · `kb/projects/li2s_stage0_s03_kgy_blocks_2026_12_17.md` (S0-3 — 블록 꼴을 그대로 따라요) · 허브 `kb/projects/li2s_cathode_doping_track_2026_12_08.md`.
출발점 = 회수된 원자료 둘 — S0 `db/raw/li2s_cathode_doping_stage0_2026_12_16/kgy_s0` (`SHA256SUMS` 의 sha256 = `c0017f8d…`) · S0-3 `db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s03` (`dea09f57…`) — 블록이 둘 다 박아요.
도구 셋 (같은 파일을 넓혔어요) — 구동기 `tools/doping/li2s_stage0_run.py` (`dft-plan` · `dft-init` · `dft-next` · `dft-check` · `dft-cost` · `dft-collect` · `status` · `export` 가 S0-4 · S0-5 폴더를 알아봐요) ·
러너 `tools/doping/run_li2s_stage0_kgy.sh` (`MODE=S04` · `MODE=S05`) · 감시 `tools/doping/watch_li2s_stage0.sh` (폴더를 보고 S0-4 · S0-5 화면).
입력은 전부 봉인된 생성기 `tools/sei/build_neb_inputs.neutral_cell_inputs` ('relax' · 'neb_noci' · 'neb_ci') 가 쓰고 · 마지막 좌표는 `relaxed_rows` 로 읽어요 · 곡선 판독은 `li2s_screen.neb_profile` (그 셋 · `li2s_orbits.py` 는 안 고쳤어요).
⏩ **12-22 가지 이름만 바꿨어요** — 블록이 받고 올리는 가지를 대피 가지 (evac-2026-12-16) 에서 본 가지 (`claude/friendly-meitner-lldvar`) 로 (S0-5 원자료가 옛 가지로 올라가지 않게). 도구 · 입력 · 지문 열여섯은 그대로예요.
지금 도는 S0-5 는 옛 시작 블록 (지문 `f70078e5d6c0692f` · 옛 가지) 으로 시작했어요 — 다시 붙일 일이 생기면 새 판을 붙여도 같은 지문 열여섯을 보고 이어 돌아요.
**결과 전** — 이 노트에는 에너지 · 장벽 · 힘 같은 값이 없어요. 아래 '결과 전 기준' 은 값을 보기 전에 정했어요.

## 한눈에 — 붙여넣는 것: S0-4 (시작 → 회수) → S0-5 (시작 → 회수), 그 사이는 watch

| 순서 | 어디 | 블록 | 하는 일 | 돌아오는 길 |
|---|---|---|---|---|
| 1 | kgy | **S0-4** | GPU 문 → worktree → 지문 열다섯 (S0 원자료 다시 셈) → 판 · 봉인 · 원자료 · 입력 계획 검사 (CPU 수 초) → tmux 러너 `li2s_s04` → CHECK 를 기다려 보여 줌 | 화면 `== 끝` 과 watch 한 줄 |
| 2 | kgy | watch | 30 초마다 단계 표 · 잡마다 [대기\|진행\|끝\|멈춤] · 지금 잡 (BFGS · SCF · 에너지 · 힘 · 압력 · k · 메모리) · 비용 · GPU · 경고 · 판정 | 끝 줄 (`END` · `멈춤` · `잠깐 멈춤`) |
| (필요할 때) | kgy | **잠깐 멈춤** | θ V1 같은 짧은 잡에 kgy 를 내줄 때 — '이 잡 끝나고' 또는 '지금 (EXIT)' · 다시 붙이면 이어 돌아요 | `잠깐 멈춤` 끝 줄 |
| 3 | kgy | **S0-4 회수** | 끝 (또는 멈춤) 뒤 — 내보내기 → 지문 → 누출 검사 → 커밋 → 푸시 | 원자료 `kgy_s04` 커밋 |
| 4 | kgy | **S0-5** | S0-4 의 E4 둘 (Zr · Cu/I) 이 ok 로 끝난 뒤 — S0-4 실행 폴더를 묶어 (공유 끝점) tmux 러너 `li2s_s05` | 화면 `== 끝` 과 watch 한 줄 |
| 5 | kgy | **S0-5 회수** | 끝 (또는 멈춤) 뒤 — `kgy_s05` | 원자료 커밋 |
| 6 | 여기 | 판독 | 판정 줄 · e4.json · e3_dft.json → S0-6 (역방향 UMA 단일점) · S0-7 (기준상 vc-relax) 블록 → G0 판정 | 메인 세션이 open_items 에 |

러너 단계 (`MODE=S04` · `S05` 같은 꼴): **CHECK** (GPU 문 · pw.x (S0-5 는 neb.x 도) 링크 = CUDA · 같은 libmpi · 빈 입력 머리 = v.7.4.1 · 봉인 · 판 ·
원자료 지문 · 입력 계획 = 블록이 박은 해시 · S0-5 는 S0-4 공유 끝점 ok 검사 · init) → **J** (구동기 `dft-next` 가 내는 잡을 차례로 — 잡마다 GPU 문 · 비용 상한 ·
GPU 줄 없으면 끊음 · E4 첫 SCF ≠ S0-2 단일점이면 끊음 · 끝나면 `dft-check` 가 기록 · failed 도 적고 다음 잡) → **C** (`dft-collect` — 회수 묶음을 쓰고 ok 아닌 잡이 있으면 멈춤) → **END**.
멈추면 `STOPPED.txt` · 잠깐 멈춤이면 `PAUSED.txt` 와 판정 줄이 남아요 (러너는 고치거나 실패한 잡을 다시 돌리지 않아요 — 사용자 결정).

## 잡 목록 — 카드에서 (인용 · 값 없음)

카드 원문 (봉인 · 안 고침):
- §2 E4 — *"대상: 0 단계 기준 넷 (Se_S · Cu_Li + I_S + V_Li · Zr_Li + 3V_Li · Zr_i(4b) + 4V_Li) 의 C\* (0 단계 DFT 단일점 기준) 를 DFT 이온 이완 (G3) → nscf + 무도핑 같은 셀 nscf 하나 · nscf 는 G0 판정 뒤"*
- §4 G0 — *"역방향 (DFT 이완 구조 → UMA 단일점) = E4 이온 이완 4 + DFT NEB 끝점 4"* · ⑥ *"E3 두 경로: Zr 탈출 (0 단계 DFT 단일점에서 낮은 Zr 상태의 C\* · UMA 에서 탈출 장벽이 가장 낮은 홉) + Cu/I 탈출 (같은 규칙) · |UMA − DFT| ≤ 0.10 eV (DFT NEB 2 경로 · 끝점 이완 포함)"* · *"E4 는 DFT 만이라 G0 대상이 아니다 (G0 판정 뒤 nscf)"*
- 비용_상한 — *"0 단계 = 잡 수로 — DFT 단일점 ≤ 20 (고르기 11) · NEB 2 경로 (끝점 이완 포함 · 개정 1 의 1 경로에서 늘림) · E4 이온 이완 4 + 고정 점유 nscf 5 · 기준상 vc-relax ≤ 6 · 첫 DFT 단일점 실측 뒤 GPU-h 로 바꿔 적는다 · 넘으면 멈추고 사용자 결정"*
- §4 G3 — *"도핑 셀 = 고정 셀 (각 방법의 무도핑 Li₂S 이완 격자를 3×3×3 으로) · 이온만 … DFT 이온 이완 · NEB 숫자는 SEI NEB 규약 (§11)"* — vc-relax 없음 (CLAUDE.md 기본 규칙 그대로).

**S0-4 — DFT 이온 이완 4** (러너 `MODE=S04` · 셀 = 봉인 host.dft 3×3×3 고정 · 이온만 BFGS · forc_conv_thr 1e-3 · tstress · nstep = QE 기본 50 · k = 생성기 kdens 0.04 → 3×3×3):

| 잡 | 시작 구조 | 이유 |
|---|---|---|
| E4_Se · E4_CuI · E4_Zr8c · E4_Zr4b | S0 원자료의 앞방향 C\* 넷 (`Se_cstar` · `CuI_cstar` · `Zr8c_cstar` · `Zr4b_cstar` — S0-2 DFT 단일점을 낸 바로 그 구조) 을 DFT 셀로 옮긴 것 | 판독기 `gate_g0` 이 E4 행의 궤도를 앞방향 C\* 궤도와 대조해요 (다르면 거부) · 첫 SCF = S0-2 단일점이어야 해요 (같은 구조 · 같은 설정) |

계획 해시 `d8b3e2342869edb22da621538b0345ccc10302df816963739da61659ed7bc615` (블록이 박아요 · 입력 넷의 sha256 이 들어 있어요).

**S0-5 — DFT NEB 두 경로 (끝점 이완 포함)** (러너 `MODE=S05` · S0-3 회수의 G0 ⑥ 고르기 그대로 — 지금 원자료에서는 Zr = Zr8c 탈출 1 홉 · Cu/I = CuI 탈출 1 홉):

| 잡 | 하는 일 |
|---|---|
| EP_Zr_final · EP_CuI_final | 끝 끝점 (S0-3 의 UMA 이완 끝 끝점 — geometry_hash = `g0_6_pick` 의 final_geometry_hash) 을 DFT 셀로 옮겨 이온 이완 |
| NEB_Zr_noCI → NEB_Zr_CI · NEB_CuI_noCI → NEB_CuI_CI | neb.x — 끝점 둘 (아래) · 상 7 (끝 포함) · no-CI 로 path_thr 0.05 까지 → 같은 `.path` 위에서 CI auto (restart) · nstep_path 100 은 두 단계 합 |

- **시작 끝점 = S0-4 의 E4 이완 (다시 안 돌림 · 공유)** — 탈출 홉은 C\* 에서 시작하고, 그 DFT 이온 이완은 E4 이완과 같은 계산이에요 (같은 시작 구조 · 같은 입력 · 같은 기계).
  판독기 `gate_g0` 이 이 경우를 '정당한 역할 공유' 로 받아요 (E4 행과 NEB 시작 끝점 행이 같은 geometry_hash). S0-5 는 시작할 때 S0-4 실행 폴더의 그 두 기록을
  검사해 (ok · 출력 지문 = 기록 · 마지막 좌표 해시 = 기록 · S0-4 러너가 안 돎) `shared/` 에 사본을 묶어요 (지문은 `dft_meta.json`). → 사용자 12-17 결정 ① = 공유 (아래).
- 계획 해시 `45eb0affae80364e33000d93e0bc6e89d231080e762f953fa0c1d419fa78d2a3` · S0-4 계획 해시 `d8b3e2342869edb22da621538b0345ccc10302df816963739da61659ed7bc615` (공유 끝점이 그 계획의 E4 잡이에요).
- 끝점 기하 확인 (바로 멈춤): S0-3 기록의 시작 끝점 해시 = `g0_6_pick` = S0 원자료 C\* 행 · 끝 끝점 해시 = `g0_6_pick` final_geometry_hash · 경로 기록 ok · 홉 = 고른 홉 ·
  끝 끝점 공공 배치 궤도 = final_orbit · DFT 셀로 옮긴 끝 끝점의 자리 검사 · NEB 입력 때 끝점 연속성 (뛰는 Li 가 a/2 의 0.5–1.5 배 · 그 밖 원자는 1.0 Å 안).

**이번에 안 만든 것** (카드 순서 · §8 *"0 단계 (UMA 먼저 → 그 구조로 DFT 단일점 → DFT 이온 이완 · NEB 2 · 기준상 vc-relax → G0 판정 → E4 nscf → G1 판정)"*):
- **E4 고정 점유 nscf 5** — 카드가 *"G0 판정 뒤"* 라고 해요. ⚠ 정정: S0-1 · S0-3 노트의 단계 표가 'S0-4 = 이온 이완 4 + 고정 점유 nscf 5' 로 적었는데, nscf 는 G0 판정 뒤의 블록이에요 (S0-4 에는 없어요).
- **S0-6** 역방향 UMA 단일점 8 (E4 넷 + NEB 끝점 넷 — 이 두 블록의 DFT 구조에서) · **S0-7** 기준상 vc-relax ≤ 6 (G0 ⑤ 용) — G0 판정은 S0-4 · S0-5 · S0-6 · S0-7 이 다 모여야 해요.

## 결과 전 기준 — 무엇이 나오면 다음으로 가나 (값을 보기 전에 정함 · 12-17)

**S0-4 기준 채움** = E4 넷이 다 `ok`:
1. 입력 계획 = 블록 해시 (`d8b3e2342869edb22da621538b0345ccc10302df816963739da61659ed7bc615`) · 실행 폴더의 relax.in 넷 sha256 = 계획 · PP 사본 sha256 = 봉인 (아니면 바로 멈춤).
2. 잡마다 — 조각마다 판 v.7.4.1 · SCF 를 돈 조각마다 `GPU acceleration is ACTIVE` · 머리 `nstep = 50` · pw.x 가 읽은 셀 = host.dft 3×3×3 · 시작 좌표 = 입력 (1e-4 Å) ·
   `bfgs converged` + `Begin/End final coordinates` + `JOB DONE` · BFGS 걸음 ≤ 50 (이어 돌기 합 — QE 가 이력을 잇는다) · 마지막 `!` = `Final energy` (1e-6 Ry) ·
   마지막 기하의 힘 nat 줄 · 응력 줄 · **첫 SCF `!` = S0-2 단일점 (|Δ| ≤ 0.01 eV — 같은 구조 · 같은 설정)** · 마지막 좌표의 자리 검사 통과.
3. 회수 — 기록 넷을 다시 검사 → `dft_collect/e4.json` (역방향 행 넷 · 궤도 = 앞방향 C\* · DFT 힘 · 기록 지문 · F_uma 는 S0-6 이 더해요).

**S0-5 기준 채움** = 잡 여섯이 다 `ok` (+ S0-4 공유 E4 둘 ok — 시작할 때 봤어요):
1. 입력 계획 = 블록 해시 (`45eb0affae80364e33000d93e0bc6e89d231080e762f953fa0c1d419fa78d2a3`) · S0-4 계획 해시 = `d8b3e2342869edb22da621538b0345ccc10302df816963739da61659ed7bc615` · S0 · S0-3 원자료 지문 = 블록 · S0-3 사슬 다시 셈 (경로 계획 · 기록 15 · 곡선 판독 · G0 ⑥ 고르기 = e3.json) ·
   끝점 기하 확인 (위) — 아니면 바로 멈춤.
2. 끝 끝점 이완 둘 — S0-4 의 2 와 같은 기준 (첫 SCF 대조만 빼고 — 대조할 S0-2 값이 없어요).
3. NEB 두 경로 — no-CI: 판 · `CI_scheme = no-CI` · 상 PW.out 마다 GPU 줄 · `neb: convergence achieved` (path_thr 0.05 · nstep_path 100 안) · `.path` 의 반복 = 출력 · `.path` 에너지 = 마지막 표 (1e-4 eV) ·
   CI: 같은 것 + `CI_scheme = auto` · `climbing image` 줄 · 곡선 판독 (`neb_profile` — 봉우리 하나 · 구경꾼 ≤ 0.8 Å · 끝점 = 입력 끝점 0.05 Å · 뛰는 원자 = Li) → 탈출 = E‡ − E(시작) 값 있음.
4. 회수 — `dft_collect/e3_dft.json` (두 경로 · DFT 탈출 · KRA · 포획 · UMA 쪽 (g0_6_pick 그대로) · 시작 끝점 = 공유 E4 · 끝 끝점 = EP · 홉 수 검산 한 줄 (300 K · ν₀ 10¹³ s⁻¹ 가정)).

**바로 멈춤 (사용자 결정 · 기록 없이)**: 예외 (Traceback) · 지문 · 봉인 · 계획 해시가 블록과 다름 · PP 사본 ≠ 봉인 · relax.in ≠ 계획 · 끝점 기하 (해시) ≠ `g0_6_pick` ·
NEB 끝점이 안 이어짐 · S0-4 공유 E4 가 ok 아님 · S0-4 러너가 돎 · **QE 오류 · GPU 메모리 오류** (같은 오류를 되풀이하지 않는다) · **끝 표시 없이 끝난 QE** (크래시 — 다시 붙이면
그 잡은 아래 '다시 붙는 법' 규칙대로 다시) · 비용 상한 · 요청 없는 깨끗한 멈춤.

**잡 failed 로 적고 다음 잡 → 단계 경계 (회수 C) 에서 멈춤 (사용자 결정)**: SCF 미수렴 · BFGS 50 걸음 안 미수렴 (이어 돌기 합) · BFGS 실패 · NEB 미수렴 (nstep_path 소진) ·
**GPU 줄 없음** (러너가 보자마자 끊어요) · **E4 첫 SCF ≠ S0-2 단일점** (러너가 첫 `!` 에서 끊어요) · 판 · nstep · 셀 · 시작 좌표 · 마지막 `!` · 힘 · 응력 어긋남 · `.path` 어긋남 · 곡선 판독 실패.
`flagged` 도 같은 자리에서 멈춰요: `site_reconstructed` (이완 뒤 결함 자리가 바뀜 — 판독기 gate_g0 가 거부) · `안장점 하나 아님` (CI 곡선). 앞 잡이 ok 가 아니면 뒤 잡은 `skipped` (S0-5 — 끝점 이완 failed → 그 경로 NEB 안 돌림 · 다른 경로는 계속).

**기록만 (멈춤 아님)**: 압력 (고정 셀 이온 이완 — GPa) · 최대 힘 · BFGS 걸음 · SCF 반복 · k · 메모리 어림 (`Estimated max dynamical RAM`) · 벽시계 · NEB 반복 (no-CI · 합) · 경로 최대 힘 ·
기어오른 상 · 홉 수 검산 한 줄 · 도는 동안 GPU 표본 (실패 표본도 시각 · 상태로) · 잡마다 조각 수 (이어 돈 횟수).
- 이 단계에도 **G0 판정이 없어요** — G0 숫자 판정 (|UMA − DFT| · ⑤ · ⑥) 은 S0-6 · S0-7 뒤 판독기 `gate_g0` 이 해요. '기준 채움' 은 G0 통과가 아니에요 · '멈춤' 은 실패가 아니라 미리 정한 멈춤 자리예요.

## 비용 상한 — 잡 수 → GPU-h (S0-2 kgy 실측으로 · 사용자 12-17 결정 = S0-4 40 · S0-5 150)

카드는 0 단계 비용을 잡 수로 적고 *"첫 DFT 단일점 실측 뒤 GPU-h 로 바꿔 적는다 · 넘으면 멈추고 사용자 결정"* 이라고 해요. 블록마다 한 변수 `CAP_GPUH` 로 박았어요 —
러너가 그 실행 폴더의 QE 조각 벽시계 합 (`segments.tsv` · GPU 한 장 = 벽시계) 으로 세고, 잡 시작 전에 넘었으면 시작하지 않고 · 도는 중에 넘으면 `<prefix>.EXIT` 로 깨끗이 세운 뒤 멈춰요
(다시 붙이면 이어 돌아요 — 올리는 것은 사용자 결정 · 블록의 `CAP_GPUH=` 한 줄만 바꿔 붙여요). GPU 문 대기 · CHECK 는 안 세요.

S0-2 실측 (kgy · 같은 시작 구조의 scf — `db/raw/…/kgy_s0/qe/*/scf.out` 의 시간 줄):

| C\* | k | SCF 반복 | electrons | (k · 반복) 당 | forces + stress | 메모리 어림 |
|---|---|---|---|---|---|---|
| Se | 4 | 14 | 336 s | 6.0 s | 23 s | 10.65 GB |
| CuI | 14 | 18 | 1,406 s | 5.58 s | 71 s | 12.61 GB |
| Zr8c | 10 | 17 | 922 s | 5.43 s | 49 s | 11.52 GB |
| Zr4b | 6 | 18 | 591 s | 5.48 s | 32 s | 10.76 GB |

가정 (어림 · 실측 아님): (k · SCF 반복) 당 5.5 s · 이온 걸음마다 forces + stress ≈ 5 s × k · 첫 SCF 18 반복 · 그 뒤 SCF 평균 10.6 반복 (SEI 선례 kgy c222 relax — 15 SCF 에 159 반복) ·
걸음 수 보통 15 (SEI 끝점 이완 14–15 BFGS) · 상한 50 (QE nstep) 에서는 SCF 14 반복 · NEB 상 SCF = 15 반복 · k 14 (상은 대칭이 깨져요 · 3×3×3 격자의 최대) ·
첫 반복은 상 7 (끝점 포함) · 그 뒤 5 · NEB 반복 보통 24 (SEI 선례 19 · 12 의 큰 쪽 × 1.25) · 상한 60 · 끝 100 (nstep_path).

- 이완 한 잡 = k × [5.5 × (SCF 반복 합) + 5 × 걸음] + 40 s → 보통 k × [5.5 × (18 + 10.6 × 14) + 75] ≈ **944 s × k** · 상한 k × [5.5 × 14 × 50 + 250] ≈ **4,100 s × k**.
- **S0-4** (Σk = 4 + 14 + 10 + 6 = 34): 보통 34 × 944 + 160 ≈ 32,300 s ≈ **9.0 GPU-h** · 상한 (넷 다 50 걸음) 34 × 4,100 + 160 ≈ 139,600 s ≈ **38.8 GPU-h**.
- **S0-5**: 끝점 이완 둘 (k 14 로 어림) 보통 2 × 14 × 944 ≈ 7.3 h · 상한 2 × 14 × 4,100 ≈ 31.9 h ·
  NEB 상 SCF ≈ 15 × 14 × 5.5 + 17 ≈ 1,172 s → 첫 반복 7 × 1,172 ≈ 2.28 h · 그 뒤 반복 5 × 1,172 ≈ 1.63 h →
  경로마다 보통 (24 반복) 2.28 + 23 × 1.63 ≈ 39.8 h · 60 반복 ≈ 98.5 h · 100 반복 ≈ 163.6 h →
  **S0-5 보통 ≈ 7.3 + 2 × 39.8 ≈ 87 GPU-h (kgy ≈ 3.6 일)** · 60 반복 ≈ 31.9 + 197 ≈ 229 GPU-h · 끝까지 (50 걸음 · 100 반복) ≈ 359 GPU-h (≈ 15 일).

| 블록 | 변수 | 제안 | 까닭 | 다른 선택 |
|---|---|---|---|---|
| S0-4 | `CAP_GPUH` | **40** | 카드의 '이온 이완 4' 를 걸음 상한 (50) 까지 그대로 바꾼 값 (≈ 38.8) — 이 상한에 걸리면 잡이 아니라 비용 가정이 틀린 것 | 20 (보통 × 2) |
| S0-5 | `CAP_GPUH` | **150** | 보통 (≈ 87) × 1.7 — 경로마다 NEB 반복 ≈ 40 까지 · 넘으면 깨끗이 세우고 사용자 결정 (이어 돌 수 있어요) | 240 (60 반복) |

✅ 두 값은 **사용자 12-17 결정** 이에요 (권고대로 · 결정 `D-2026-12-17-li2s-cathode-doping-amend2-stage0-gpuh` · 올릴 때는 블록의 그 줄만 바꿔요 — 블록 지문이 바뀌어요). kgy 는 공유 기계라 S0-5 를 붙이기 전에 θ V1 같은 잡과 순서를 정하는 게 좋아요.

## GPU 문 — GN 조임 판 (사용자 12-17 '합계와 사용률' · '30 % 로 올림' · 리뷰 GN 이 θ 러너에서 재현한 구멍을 막음)

블록 ① · 러너 (CHECK · 잡마다) 가 같은 문턱을 써요 — S0-3 블록 노트 ① 과 같은 갈래 셋에, 막힌 갈래를 이렇게 조였어요:
1. 첫 합계 (`memory.used`) ≤ 8,000 MiB 는 그대로 — 혼자로는 통과가 아니에요.
2. 프로세스별 조회 (`--query-compute-apps`) 가 종료 0 이면 줄마다 'pid, MiB' 정수 둘 · 1,024 MiB 넘는 것 없음 (보통 갈래 · 그대로).
3. **막힌 갈래는 종료가 꼭 1 이고 출력이 꼭 `Process-level GPU information is restricted.` (끝 줄바꿈 하나까지만)** 일 때만 — 앞뒤 빈칸 · 빈 줄 · 다른 줄 · 종료 0 · 2 는 아니에요 (바쁨).
4. 그때 **표본 셋 (산술 고리 · 고정 · 5 초 간격)** — 표본마다 `--query-gpu=memory.used,utilization.gpu` 한 조회 (`timeout -k 2 10`) 가 종료 0 · 꼭 한 줄 · 꼭 두 칸 ·
   칸마다 앞뒤 빈칸만 떼고 `^[0-9]{1,6}$` ('2 1' · 7 자리 · 소수 · [N/A] 는 정수 아님) · **표본마다 메모리 ≤ 8,000 MiB 이고 사용률 ≤ 30 %** · 셋 다 맞아야 비었다고 봐요.
   표본 사이 `sleep` 이 실패해도 바쁨. 하나라도 어긋나면 바쁨 (모르면 안 써요).
5. 통과하면 판단 한 줄에 표본 셋을 그대로 남겨요 — `GPU 프로세스별 조회 막힘 → 표본 3 개 (메모리 MiB/사용률 %) a/b · c/d · e/f 로 판단 (…)` (블록 화면 · 러너 `runner.log` · `gpu_gate.txt`).
6. 도는 동안 30 초 표본 (`gpumem.csv`) 도 한 조회에 메모리 · 사용률 — 실패한 표본은 버리지 않고 `시각, -, -, 실패 상태` 로 적어요 (watch 가 셈과 경고로 보여 줘요).
⚠ 이 문으로도 '우리 잡이 없을 때의 바탕 (13–20 % · ≈ 3.8 GB)' 과 '문턱 아래의 작은 남의 잡' 은 못 갈라요 (S0-3 때와 같은 한계).

## 블록 S0-4 — kgy (GPU run: pw.x 이온 이완 4 · 러너는 tmux · CPU 는 검사만)

**kgy — GPU run (DFT E4 이온 이완 4 · pw.x · tmux 러너) · CPU 는 검사만 (지문 · 판 · 봉인 · 원자료 · 입력 계획 읽기 · run 아님 · 이 블록은 길어야 12 분 뒤 손을 놓아요)**.

- ① GPU 문 (위 · GN 조임 판) · ② 두 번 띄우지 않기 — tmux `li2s_s04` · 러너 PID · (S0-5 tmux `li2s_s05` 가 돌면 멈춤 — 한 GPU 에 둘을 안 띄워요) ·
- ③ worktree `~/work/wt_li2s_s0` 에서 받고 바꿔요 · ④ 지문 열다섯 — 도구 열 (구동기 · 러너 · 감시 · li2s_screen · li2s_orbits · run_uma_screening · _provenance · build_neb_inputs · collect_neb · qe_gpu_runtime) ·
  카드 · 매니페스트 · PP 목록 · MP 껍질 · S0 원자료 `SHA256SUMS` (그리고 원자료 파일을 다시 셈) ·
- ⑤ 검사용 — `check` (봉인 · fairchem-core · ase 판) 와 `dft-plan --stage S04` (원자료 대조 · 입력 넷 렌더 · 계획 해시 = `P4`) · CPU 수 초 ·
- ⑥ tmux `li2s_s04` 에서 러너 (`MODE=S04` · `CAP_GPUH`) · 실행 폴더 `~/work/runs/li2s_s04_kgy_run1` · 러너는 도구와 S0 원자료를 실행 폴더 `snap/` 으로 떠서 거기서 돌아요 ·
- ⑦ CHECK (GPU 문 · pw.x 링크 · 머리 · 봉인 · 계획 · init) 를 길어야 600 초 기다려 상태를 보여 줘요.
- 화면: ① GPU 사용량 (막힌 계정이면 표본 셋 판단 한 줄 · 10 초) · ③ 커밋 한 줄 · ④ `✓ 열다섯 · 원자료 71 파일` · ⑤ `봉인 … 통과 …` 와 `S0-4 입력 계획 — 이온 이완 4: …` ·
  ⑦ `PHASE=J` (또는 멈춘 자리) 와 `[check]` · `[plan]` 줄 · 끝에 watch 한 줄.

```bash
set +H; echo "kgy — GPU run (DFT E4 이온 이완 4 · pw.x · tmux 러너) · CPU 는 검사만 (지문 · 판 · 봉인 · 원자료 · 입력 계획 읽기 · run 아님 · 이 블록은 길어야 12 분 뒤 손을 놓는다)"
B=claude/friendly-meitner-lldvar; MAIN=$HOME/lldvar; W=$HOME/work/wt_li2s_s0; PY=$HOME/apps/miniforge3/envs/uma/bin/python; PWX=$HOME/apps/qe-7.4.1-gpu/bin/pw.x; SEAL=0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe; R=$HOME/work/runs/li2s_s04_kgy_run1; T=li2s_s04; M=db/inputs/li2s_cathode_doping_stage0_2026_12_08; K=db/raw/li2s_cathode_doping_stage0_2026_12_16/kgy_s0; KS=c0017f8d23001b7bdf20ab984f72d256a325bae444caacf7c47433382b458dfa; P4=d8b3e2342869edb22da621538b0345ccc10302df816963739da61659ed7bc615
CAP_GPUH=40   # 비용 상한 (GPU-h) — 사용자 12-17 결정 (D-2026-12-17-li2s-cathode-doping-amend2-stage0-gpuh) · 40 = 걸음 상한 50 까지
GPU_UTIL_MAX=30; GPU_MEM_MAX=8000; MSG='Process-level GPU information is restricted.'; NV(){ timeout -k 2 10 nvidia-smi "$@"; }
gs(){ local o rc m u; o=$(NV --query-gpu=memory.used,utilization.gpu --format=csv,noheader,nounits 2>/dev/null; printf 'x%d' $?); rc=${o##*x}; o=${o%x*}; o=${o%$'\n'}
  [ "$rc" = 0 ] || { GW="조회 실패 (종료 $rc)"; return 1; }; case $o in *$'\n'*) GW="한 줄이 아니다"; return 1;; *,*,*|'') GW="두 칸이 아니다"; return 1;; *,*) ;; *) GW="두 칸이 아니다"; return 1;; esac
  m=${o%%,*}; u=${o#*,}; m=${m#"${m%%[! ]*}"}; m=${m%"${m##*[! ]}"}; u=${u#"${u%%[! ]*}"}; u=${u%"${u##*[! ]}"}
  [[ $m =~ ^[0-9]{1,6}$ && $u =~ ^[0-9]{1,6}$ ]] || { GW="정수 아님 ('${m:0:12}' · '${u:0:12}')"; return 1; }; GM=$m; GU=$u; }
gpu_free(){ local q u a rc v i us=; q=$(NV --query-gpu=memory.used,memory.total --format=csv,noheader,nounits 2>/dev/null | head -1); u=${q%%,*}; u=${u// /}
  [[ $u =~ ^[0-9]+$ ]] || { echo "⛔ GPU 합계를 못 읽었다 (${q:-빈 출력}) — 모르면 안 쓴다"; return 1; }
  echo "  GPU ${u} / ${q#*, } MiB"; [ "$u" -le 8000 ] || { echo "⛔ 다른 잡이 이 GPU 를 쓰고 있다 (합계 8000 MiB 초과) — 빌 때 다시"; return 1; }
  a=$(NV --query-compute-apps=pid,used_memory --format=csv,noheader,nounits 2>&1; printf 'x%d' $?); rc=${a##*x}; a=${a%x*}
  if [ "$rc" = 0 ]; then while IFS= read -r v; do [ -z "${v//[[:space:]]/}" ] && continue; [[ $v =~ ^[[:space:]]*[0-9]+,[[:space:]]*([0-9]+)[[:space:]]*$ ]] || { echo "⛔ 프로세스 줄을 못 읽었다 ($v) — 모르면 안 쓴다"; return 1; }; [ "${BASH_REMATCH[1]}" -lt 1024 ] || { echo "⛔ 다른 잡이 이 GPU 를 쓰고 있다 (1024 MiB 넘는 계산 프로세스 — $v) — 빌 때 다시"; return 1; }; done <<< "$a"; echo "  계산 프로세스 $(printf '%s' "$a" | grep -c '[0-9]') 개 (1024 MiB 넘는 것 없음)"; return 0; fi
  { [ "$rc" = 1 ] && { [ "$a" = "$MSG" ] || [ "$a" = "$MSG"$'\n' ]; }; } || { echo "⛔ 프로세스별 조회 실패 (종료 $rc · $(printf '%s' "$a" | head -1 | cut -c1-60)) — 모르면 안 쓴다"; return 1; }
  for ((i = 1; i <= 3; i++)); do if [ $i -gt 1 ]; then sleep 5 || { echo "⛔ 표본 사이 sleep 실패 — 모르면 안 쓴다"; return 1; }; fi
    gs || { echo "⛔ 프로세스별 조회 막힘 · 표본 $i $GW — 모르면 안 쓴다"; return 1; }; us="${us:+$us · }$GM/$GU"
    { [ "$GM" -le $GPU_MEM_MAX ] && [ "$GU" -le $GPU_UTIL_MAX ]; } || { echo "⛔ 프로세스별 조회 막힘 · 표본 (MiB/%) $us — 표본 $i 이 문턱 (메모리 ≤ $GPU_MEM_MAX MiB · 사용률 ≤ $GPU_UTIL_MAX %) 넘음 — 다른 잡이 도는 것으로 본다"; return 1; }; done
  echo "  GPU 프로세스별 조회 막힘 → 표본 3 개 (메모리 MiB/사용률 %) $us 로 판단 (사용자 12-17 '합계와 사용률' · '30 % 로 올림' · GN 조임)"; }
( echo "== ① GPU — 다른 잡이 이 카드를 쓰면 멈춘다 (GN 조임 판)" && gpu_free \
 && echo "== ② 두 번 띄우지 않는다 — tmux $T · 러너 PID · S0-5 tmux" \
 && { ! tmux has-session -t $T 2>/dev/null || { echo "⛔ tmux $T 가 이미 있다 — 도는 중이면 watch 로 보고, 끝났으면 tmux kill-session -t $T 뒤에"; false; }; } \
 && { ! tmux has-session -t li2s_s05 2>/dev/null || { echo "⛔ tmux li2s_s05 (S0-5) 가 돈다 — 한 GPU 에 둘을 안 띄운다"; false; }; } \
 && { ! { [ -s $R/runner.pid ] && kill -0 "$(cat $R/runner.pid)" 2>/dev/null; } || { echo "⛔ 러너가 이미 돈다 (PID $(cat $R/runner.pid))"; false; }; } \
 && echo "== ③ 판 받기 — worktree ${W/#$HOME/\~} (있으면 그 worktree 에서 받고 바꾼다)" \
 && if [ -e $W ]; then git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD; else git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --detach $W FETCH_HEAD; fi \
 && git -C $W log --oneline -1 | cut -c1-90 \
 && echo "== ④ 지문 — 도구 · 카드 · 매니페스트 · PP 목록 · MP 껍질 · S0 원자료 (SHA256SUMS 지문 + 파일 다시 셈)" \
 && ( cd $W && printf '%s\n' \
   "ba7c2888509ba01f537c8162156395e44dc41433e87492d0f50170983e2e98bb  tools/doping/li2s_stage0_run.py" \
   "4af890d5ffafc945e3d4cb3c8e5099ac93347e69872cdff8c14d93b4adbb7638  tools/doping/run_li2s_stage0_kgy.sh" \
   "64e15965cbbe183b893baf658ed20c7703cfa482e872cdd7c13f61bf95f257aa  tools/doping/watch_li2s_stage0.sh" \
   "d0292a02ea38ba14ea4f1dbf600af3b336a53145790babbbc572dcc098d1522a  tools/doping/li2s_screen.py" \
   "9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095  tools/doping/li2s_orbits.py" \
   "7f6d083256aeff1c20549a2a926b9ac3d93eea68fe938d4295098d0c2de2a78a  tools/doping/run_uma_screening.py" \
   "f7ccf0edf3572e62b318e8b6166cec2365337e23fef10eeecb1940bd0fbb9e05  tools/doping/_provenance.py" \
   "40306eaea0ed76d733d9fd46c8c9cff920bdc71f79de9d1107385433e1200163  tools/sei/build_neb_inputs.py" \
   "d372044fb5da58a010a7777ec37e82df59865a47523e11c3d9511d1154c61c12  tools/sei/collect_neb.py" \
   "de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53  tools/lib/qe_gpu_runtime.sh" \
   "5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777  db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json" \
   "6c2a0c33c45cb462fc92676470228fee35d84985397768d1765e4c2ece77ed24  $M/manifest.json" \
   "5eda0478b1eee6d941ddd54f720e29128f3c86ee8ee14bc34728b96a6c3e16da  $M/pseudo/SHA256SUMS" \
   "39417e6e064d4f8e508233e6bc14692fab3c7a629ef6f9e60a22270c449422d9  db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/manifest_shell.json" \
   "$KS  $K/SHA256SUMS" \
   | sha256sum -c --quiet - ) && ( cd $W/$K && sha256sum -c --quiet SHA256SUMS ) && echo "  ✓ 열다섯 · 원자료 $(wc -l < $W/$K/SHA256SUMS) 파일" \
 && echo "== ⑤ 판 · 봉인 · 원자료 · 입력 계획 — 검사용 (CPU · 봉인 검증 · 판 읽기 · 원자료 대조 · 입력 넷 렌더 · run 아님 · 길어야 120 초씩)" \
 && { [ -x $PY ] || { echo "⛔ ${PY/#$HOME/\~} 가 없다"; false; }; } \
 && timeout 120 $PY $W/tools/doping/li2s_stage0_run.py check --expect-seal $SEAL \
 && timeout 120 $PY $W/tools/doping/li2s_stage0_run.py dft-plan --expect-seal $SEAL --stage S04 --src $W/$K --src-sums $KS --expect-plan $P4 \
 && echo "== ⑥ 러너 시작 — tmux $T (CHECK → J → C) · 실행 폴더 ${R/#$HOME/\~} · 비용 상한 $CAP_GPUH GPU-h" \
 && mkdir -p $R && tmux new-session -d -s $T "MODE=S04 PY=$PY PWX=$PWX SEAL=$SEAL SRC=$K SRC_SUMS=$KS EXPECT_PLAN=$P4 CAP_GPUH=$CAP_GPUH bash $W/tools/doping/run_li2s_stage0_kgy.sh $W $R 2>&1 | tee -a $R/runner.log" \
 && echo "== ⑦ CHECK 를 기다린다 (GPU 문 · pw.x 링크 · 머리 · 봉인 · 입력 계획 · init) — 길어야 600 초" \
 && { for i in $(seq 60); do sleep 10; P=$(sed -n 's/^PHASE=//p' $R/state.txt 2>/dev/null); case "$P" in J|C|END|STOP|PAUSED) break;; esac; done; sed 's/^/  /' $R/state.txt 2>/dev/null | head -3; true; } \
 && { [ ! -e $R/STOPPED.txt ] || { echo "⛔ 러너가 멈췄다 —"; tail -n +2 $R/STOPPED.txt | cut -c1-300; false; }; } \
 && grep -a -e '^\[check\]' -e '^\[plan\]' $R/runner.log | cut -c1-160 \
 && echo "== 끝 — 러너는 tmux $T 에서 돈다 · 감시는 아래 한 줄을 붙인다" \
 && echo "watch -n 30 'bash \$HOME/work/wt_li2s_s0/tools/doping/watch_li2s_stage0.sh \$HOME/work/runs/li2s_s04_kgy_run1'" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

- ⑦ 에서 600 초 안에 `PHASE=J` 가 안 나와도 (GPU 대기) 러너는 계속 돌아요 — watch 로 봐요. 블록은 푸시하지 않아요.

## watch 한 줄 (S0-4 · S0-5 같은 도구 — 폴더만 다름)

```bash
watch -n 30 'bash $HOME/work/wt_li2s_s0/tools/doping/watch_li2s_stage0.sh $HOME/work/runs/li2s_s04_kgy_run1'
```

S0-5 는 끝의 폴더를 `li2s_s05_kgy_run1` 로 (S0-5 블록 끝에 그 줄을 찍어요). 화면 (줄마다 이름표): 머리 `══ Li₂S 0 단계 S0-4 · DFT 이온 이완 (E4) · kgy · <시각> ══`
(S0-5 는 `S0-5 · DFT NEB 두 경로`) · `tmux` (세션 · 러너 PID 살았나 — `kill -0`) · `폴더` (`~` 로 줄임) · `단계` (지금 단계 · 언제부터 · 한 줄) ·
`단계표` (CHECK · 잡 · 회수 `[대기|진행|끝|멈춤]`) 와 그 아래 잡마다 `[대기|진행|끝|멈춤]` (ok 아닌 끝은 상태를 붙여요 — `failed` · `flagged` · `skipped`) · `잡` (기록 / 계획 · 실패 · 표지 · 안 돌림) ·
`지금` (잡 · 종류 · 조각 · 처음/이어 · 경과 · 다음 줄에 이완 = BFGS 걸음/50 · SCF 반복 · 마지막 `!` 에너지 · 힘 합 · 압력 · k · 메모리 어림 / NEB = 반복/100 · 마지막 표의 최대 힘 · 문턱 · 지금 상 · CI 켬/끔) ·
`비용` (쓴 GPU ≈ 끝난 조각 합 + 지금 잡 경과 / `CAP_GPUH`) · `GPU` (지금 / 이 런 최대 · 표본 실패 셈 · 막힌 계정이면 `GPU 문` 두 줄 — 표본 셋 판단 한 줄) ·
`⚠ 경고` (줄마다 — ok 아닌 잡 · GPU 표본 실패 · ⛔ · Traceback · QE 오류 글 · GPU 대기 · 러너가 표시 없이 사라짐) · `끝` (END · 멈춤 · 잠깐 멈춤) · `판정` (구동기의 `verdict.txt` 글자 그대로 · 줄만 나눠요).
창이 좁으면 `COLS=200` 을 앞에 붙여요.

## 잠깐 멈춤 — θ V1 같은 짧은 잡에 kgy 를 내줄 때

러너는 잡 사이마다 · 도는 중 QE_POLL (20 초) 마다 실행 폴더의 요청 파일을 봐요. 멈추면 `PAUSED.txt` (멈춤 `STOPPED.txt` 가 아니에요) 와 판정 줄 `잠깐 멈춤` 이 남고 tmux 가 닫혀요.
다시 돌리려면 **그 단계의 시작 블록을 그대로 다시** 붙여요 (요청 파일은 러너가 지우고 시작해요 · 기록된 잡은 건너뛰고 · 멈춘 잡은 이어 돌아요).

이 잡 끝나고 멈춤 (지금 잡을 끝까지 · 기록 뒤 — 길게는 잡 하나 시간):

```bash
touch $HOME/work/runs/li2s_s04_kgy_run1/PAUSE_AFTER && echo "요청함 — 지금 잡이 끝나면 멈춘다 (S0-5 면 폴더를 li2s_s05_kgy_run1 로)"
```

지금 멈춤 (QE 를 `<prefix>.EXIT` 로 깨끗이 세움 — 이완은 SCF 반복 하나 안 · NEB 는 반복 끝에서 · EXIT_WAIT 900 초 안에 안 서면 끊어요):

```bash
touch $HOME/work/runs/li2s_s04_kgy_run1/PAUSE_NOW && echo "요청함 — QE 가 걸음 끝에서 멈춘다 (S0-5 면 폴더를 li2s_s05_kgy_run1 로)"
```

- 깨끗이 멈춘 이완은 다시 붙이면 `restart_mode='restart'` (outdir 의 save · BFGS 이력 승계 · 걸음은 합으로 50 까지) 로 이어 돌아요. NEB 는 `.path` 에서 이어요.
- EXIT_WAIT 안에 안 서서 끊긴 이완은 처음부터 다시 돌아요 (SEI 선례 — 마커 없이 끊긴 save 는 못 믿어요) · 끊긴 NEB 는 상 스크래치만 지우고 `.path` 에서 이어요.

## 회수 블록 S0-4 — kgy (끝 · 멈춤 뒤 · 검사용 CPU 수십 초 → 커밋 → 푸시)

**kgy — 회수: 검사용 (파일 모으기 · 지문 · 누출 검사 · run 아님 · CPU 수십 초 · 길어야 600 초) → 커밋 → 푸시**.
멈춘 런도 그대로 회수해요 (멈춘 자리까지의 잡 기록 · `STOPPED.txt` · 판정 줄 · 있으면 `dft_collect` 가 같이 가요 · CHECK 에서 멈춘 런은 올릴 기록이 없어 ③ 에서 멈춰요 ·
잠깐 멈춘 런은 먼저 다시 붙여 끝내요 — ① 에서 멈춰요).

- ① `END.txt` 나 `STOPPED.txt` 가 있고 러너 PID 가 죽었을 때만 · 판정 줄을 보여 줘요 · ② worktree 를 받고 올릴 폴더 `db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s04` 가 비었나 ·
- ③ `export` — `dft_meta.json` · `dft_plan.json` · 잡 기록 (`jobs.jsonl`) · 잡마다 입력 (relax.in · 이어 돌기 입력) · 출력 조각 (`relax.out.gz` · `relax.out.seg<n>.gz` — stderr 는 안 올려요) ·
  `dft_collect/` (e4.json · 요약) · 벽시계 · 쓴 GPU-h · GPU 표본 (`timings.json` · `gpumem.csv`) · 판 (`software.json`) · GPU 문 줄 · 비용 상한 · 도구 스냅숏 지문 · `SHA256SUMS` ·
- ④ 누출 — 홈 경로 · 계정 · 주소 · 기계 이름 · 키 꼴이 하나라도 있으면 푸시 안 해요 (압축 파일은 풀어서 봐요) · 마지막 줄이 커밋 → 받기 → 얹기 → 푸시.

```bash
set +H; echo "kgy — 회수: 검사용 (파일 모으기 · 지문 · 누출 검사 · run 아님 · CPU 수십 초 · 길어야 600 초) → 커밋 → 푸시"
B=claude/friendly-meitner-lldvar; W=$HOME/work/wt_li2s_s0; PY=$HOME/apps/miniforge3/envs/uma/bin/python; SEAL=0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe; R=$HOME/work/runs/li2s_s04_kgy_run1; O=db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s04
( echo "== ① 러너가 끝났나 — END 또는 STOPPED (도는 중 · 잠깐 멈춤이면 안 모은다)" \
 && { [ -e $R/END.txt ] || [ -e $R/STOPPED.txt ] || { echo "⛔ 아직 돌거나 잠깐 멈춤이다 (END · STOPPED 없음) — 끝낸 뒤에 (잠깐 멈춤이면 시작 블록을 다시)"; false; }; } \
 && { ! { [ -s $R/runner.pid ] && kill -0 "$(cat $R/runner.pid)" 2>/dev/null; } || { echo "⛔ 러너 PID 가 아직 산다"; false; }; } \
 && sed 's/^/  /' $R/verdict.txt | cut -c1-300 \
 && echo "== ② 판 받기 — worktree ${W/#$HOME/\~} · 올릴 폴더가 비었나" \
 && git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD && git -C $W log --oneline -1 | cut -c1-90 \
 && { [ ! -e $W/$O ] || { echo "⛔ $O 가 이미 있다 — 덮어쓰지 않는다"; false; }; } \
 && echo "== ③ 모으기 — 잡 기록 · 입력 · 출력 조각 · e4.json · 벽시계 · GPU 표본 · SHA256SUMS" \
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
) && cd $W && git commit -q -m "li2s cathode doping stage 0: kgy S0-4 raw (DFT E4 ion relaxations, reverse rows)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01Er41drwDRfvL6hhZbVtBiw" && git fetch -q origin $B && git rebase -q FETCH_HEAD && git push origin HEAD:$B || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (푸시만 실패했으면 아래 '푸시만 다시')"
```

### 푸시만 다시 S0-4 (회수 블록이 `== 끝` 까지 갔는데 푸시만 실패했을 때)

```bash
cd $HOME/work/wt_li2s_s0 && git log --oneline -1 | cut -c1-90 && { git cat-file -e HEAD:db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s04/SHA256SUMS || { echo "⛔ 이 커밋에 S0-4 회수 원자료가 없다 — 푸시 안 함"; false; }; } && git fetch -q origin claude/friendly-meitner-lldvar && git rebase -q FETCH_HEAD && git push origin HEAD:claude/friendly-meitner-lldvar
```

## 블록 S0-5 — kgy (GPU run: 끝점 이완 2 + neb.x 두 경로 · 러너는 tmux · CPU 는 검사만)

**kgy — GPU run (DFT 끝점 이완 2 + NEB 두 경로 · pw.x · neb.x · tmux 러너) · CPU 는 검사만 (지문 · 판 · 봉인 · 원자료 둘 · 입력 계획 · S0-4 공유 끝점 읽기 · run 아님 · 이 블록은 길어야 12 분 뒤 손을 놓아요)**.
S0-4 의 E4 둘 (`E4_Zr8c` · `E4_CuI` — 지금 원자료의 고르기) 이 ok 로 기록되고 S0-4 러너가 끝난 뒤에 붙여요 (S0-4 회수 전이든 뒤든 괜찮아요 — S0-4 실행 폴더를 읽어요).

- ① GPU 문 · ② 두 번 띄우지 않기 — tmux `li2s_s05` · 러너 PID · **S0-4 tmux `li2s_s04` 가 있거나 S0-4 러너가 돌면 멈춤** · ③ worktree ·
- ④ 지문 열여섯 — S0-4 의 열다섯 + **S0-3 원자료 `SHA256SUMS`** (그리고 두 원자료 파일을 다시 셈) ·
- ⑤ 검사용 — `check` 와 `dft-plan --stage S05` (S0 · S0-3 원자료 사슬 다시 셈 · 끝점 기하 · S0-4 계획 해시 `P4` · **S0-4 실행 폴더의 공유 E4 둘 = ok · 출력 지문 · 좌표 해시** · 계획 해시 `P5`) ·
- ⑥ tmux `li2s_s05` 에서 러너 (`MODE=S05` · `NEBX` · `CAP_GPUH`) · 실행 폴더 `~/work/runs/li2s_s05_kgy_run1` · ⑦ CHECK 를 기다려 보여 줘요.

```bash
set +H; echo "kgy — GPU run (DFT 끝점 이완 2 + NEB 두 경로 · pw.x · neb.x · tmux 러너) · CPU 는 검사만 (지문 · 판 · 봉인 · 원자료 둘 · 입력 계획 · S0-4 공유 끝점 읽기 · run 아님 · 이 블록은 길어야 12 분 뒤 손을 놓는다)"
B=claude/friendly-meitner-lldvar; MAIN=$HOME/lldvar; W=$HOME/work/wt_li2s_s0; PY=$HOME/apps/miniforge3/envs/uma/bin/python; PWX=$HOME/apps/qe-7.4.1-gpu/bin/pw.x; NEBX=$HOME/apps/qe-7.4.1-gpu/bin/neb.x; SEAL=0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe; R=$HOME/work/runs/li2s_s05_kgy_run1; R4=$HOME/work/runs/li2s_s04_kgy_run1; T=li2s_s05; M=db/inputs/li2s_cathode_doping_stage0_2026_12_08; K=db/raw/li2s_cathode_doping_stage0_2026_12_16/kgy_s0; KS=c0017f8d23001b7bdf20ab984f72d256a325bae444caacf7c47433382b458dfa; K3=db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s03; KS3=dea09f578c2b0362de7c2ab61afc040f690ccc383322983b9ee532a3a59a2778; P4=d8b3e2342869edb22da621538b0345ccc10302df816963739da61659ed7bc615; P5=45eb0affae80364e33000d93e0bc6e89d231080e762f953fa0c1d419fa78d2a3
CAP_GPUH=150   # 비용 상한 (GPU-h) — 사용자 12-17 결정 (D-2026-12-17-li2s-cathode-doping-amend2-stage0-gpuh) · 150 = 보통 ≈ 87 × 1.7
GPU_UTIL_MAX=30; GPU_MEM_MAX=8000; MSG='Process-level GPU information is restricted.'; NV(){ timeout -k 2 10 nvidia-smi "$@"; }
gs(){ local o rc m u; o=$(NV --query-gpu=memory.used,utilization.gpu --format=csv,noheader,nounits 2>/dev/null; printf 'x%d' $?); rc=${o##*x}; o=${o%x*}; o=${o%$'\n'}
  [ "$rc" = 0 ] || { GW="조회 실패 (종료 $rc)"; return 1; }; case $o in *$'\n'*) GW="한 줄이 아니다"; return 1;; *,*,*|'') GW="두 칸이 아니다"; return 1;; *,*) ;; *) GW="두 칸이 아니다"; return 1;; esac
  m=${o%%,*}; u=${o#*,}; m=${m#"${m%%[! ]*}"}; m=${m%"${m##*[! ]}"}; u=${u#"${u%%[! ]*}"}; u=${u%"${u##*[! ]}"}
  [[ $m =~ ^[0-9]{1,6}$ && $u =~ ^[0-9]{1,6}$ ]] || { GW="정수 아님 ('${m:0:12}' · '${u:0:12}')"; return 1; }; GM=$m; GU=$u; }
gpu_free(){ local q u a rc v i us=; q=$(NV --query-gpu=memory.used,memory.total --format=csv,noheader,nounits 2>/dev/null | head -1); u=${q%%,*}; u=${u// /}
  [[ $u =~ ^[0-9]+$ ]] || { echo "⛔ GPU 합계를 못 읽었다 (${q:-빈 출력}) — 모르면 안 쓴다"; return 1; }
  echo "  GPU ${u} / ${q#*, } MiB"; [ "$u" -le 8000 ] || { echo "⛔ 다른 잡이 이 GPU 를 쓰고 있다 (합계 8000 MiB 초과) — 빌 때 다시"; return 1; }
  a=$(NV --query-compute-apps=pid,used_memory --format=csv,noheader,nounits 2>&1; printf 'x%d' $?); rc=${a##*x}; a=${a%x*}
  if [ "$rc" = 0 ]; then while IFS= read -r v; do [ -z "${v//[[:space:]]/}" ] && continue; [[ $v =~ ^[[:space:]]*[0-9]+,[[:space:]]*([0-9]+)[[:space:]]*$ ]] || { echo "⛔ 프로세스 줄을 못 읽었다 ($v) — 모르면 안 쓴다"; return 1; }; [ "${BASH_REMATCH[1]}" -lt 1024 ] || { echo "⛔ 다른 잡이 이 GPU 를 쓰고 있다 (1024 MiB 넘는 계산 프로세스 — $v) — 빌 때 다시"; return 1; }; done <<< "$a"; echo "  계산 프로세스 $(printf '%s' "$a" | grep -c '[0-9]') 개 (1024 MiB 넘는 것 없음)"; return 0; fi
  { [ "$rc" = 1 ] && { [ "$a" = "$MSG" ] || [ "$a" = "$MSG"$'\n' ]; }; } || { echo "⛔ 프로세스별 조회 실패 (종료 $rc · $(printf '%s' "$a" | head -1 | cut -c1-60)) — 모르면 안 쓴다"; return 1; }
  for ((i = 1; i <= 3; i++)); do if [ $i -gt 1 ]; then sleep 5 || { echo "⛔ 표본 사이 sleep 실패 — 모르면 안 쓴다"; return 1; }; fi
    gs || { echo "⛔ 프로세스별 조회 막힘 · 표본 $i $GW — 모르면 안 쓴다"; return 1; }; us="${us:+$us · }$GM/$GU"
    { [ "$GM" -le $GPU_MEM_MAX ] && [ "$GU" -le $GPU_UTIL_MAX ]; } || { echo "⛔ 프로세스별 조회 막힘 · 표본 (MiB/%) $us — 표본 $i 이 문턱 (메모리 ≤ $GPU_MEM_MAX MiB · 사용률 ≤ $GPU_UTIL_MAX %) 넘음 — 다른 잡이 도는 것으로 본다"; return 1; }; done
  echo "  GPU 프로세스별 조회 막힘 → 표본 3 개 (메모리 MiB/사용률 %) $us 로 판단 (사용자 12-17 '합계와 사용률' · '30 % 로 올림' · GN 조임)"; }
( echo "== ① GPU — 다른 잡이 이 카드를 쓰면 멈춘다 (GN 조임 판)" && gpu_free \
 && echo "== ② 두 번 띄우지 않는다 — tmux $T · 러너 PID · S0-4 (tmux · 러너)" \
 && { ! tmux has-session -t $T 2>/dev/null || { echo "⛔ tmux $T 가 이미 있다 — 도는 중이면 watch 로 보고, 끝났으면 tmux kill-session -t $T 뒤에"; false; }; } \
 && { ! tmux has-session -t li2s_s04 2>/dev/null || { echo "⛔ tmux li2s_s04 (S0-4) 가 아직 있다 — S0-4 가 끝난 뒤에 (한 GPU 에 둘을 안 띄운다)"; false; }; } \
 && { ! { [ -s $R4/runner.pid ] && kill -0 "$(cat $R4/runner.pid)" 2>/dev/null; } || { echo "⛔ S0-4 러너가 아직 돈다 (PID $(cat $R4/runner.pid))"; false; }; } \
 && { ! { [ -s $R/runner.pid ] && kill -0 "$(cat $R/runner.pid)" 2>/dev/null; } || { echo "⛔ 러너가 이미 돈다 (PID $(cat $R/runner.pid))"; false; }; } \
 && echo "== ③ 판 받기 — worktree ${W/#$HOME/\~} (있으면 그 worktree 에서 받고 바꾼다)" \
 && if [ -e $W ]; then git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD; else git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --detach $W FETCH_HEAD; fi \
 && git -C $W log --oneline -1 | cut -c1-90 \
 && echo "== ④ 지문 — 도구 · 카드 · 매니페스트 · PP 목록 · MP 껍질 · S0 · S0-3 원자료 (SHA256SUMS 지문 + 파일 다시 셈)" \
 && ( cd $W && printf '%s\n' \
   "ba7c2888509ba01f537c8162156395e44dc41433e87492d0f50170983e2e98bb  tools/doping/li2s_stage0_run.py" \
   "4af890d5ffafc945e3d4cb3c8e5099ac93347e69872cdff8c14d93b4adbb7638  tools/doping/run_li2s_stage0_kgy.sh" \
   "64e15965cbbe183b893baf658ed20c7703cfa482e872cdd7c13f61bf95f257aa  tools/doping/watch_li2s_stage0.sh" \
   "d0292a02ea38ba14ea4f1dbf600af3b336a53145790babbbc572dcc098d1522a  tools/doping/li2s_screen.py" \
   "9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095  tools/doping/li2s_orbits.py" \
   "7f6d083256aeff1c20549a2a926b9ac3d93eea68fe938d4295098d0c2de2a78a  tools/doping/run_uma_screening.py" \
   "f7ccf0edf3572e62b318e8b6166cec2365337e23fef10eeecb1940bd0fbb9e05  tools/doping/_provenance.py" \
   "40306eaea0ed76d733d9fd46c8c9cff920bdc71f79de9d1107385433e1200163  tools/sei/build_neb_inputs.py" \
   "d372044fb5da58a010a7777ec37e82df59865a47523e11c3d9511d1154c61c12  tools/sei/collect_neb.py" \
   "de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53  tools/lib/qe_gpu_runtime.sh" \
   "5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777  db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json" \
   "6c2a0c33c45cb462fc92676470228fee35d84985397768d1765e4c2ece77ed24  $M/manifest.json" \
   "5eda0478b1eee6d941ddd54f720e29128f3c86ee8ee14bc34728b96a6c3e16da  $M/pseudo/SHA256SUMS" \
   "39417e6e064d4f8e508233e6bc14692fab3c7a629ef6f9e60a22270c449422d9  db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/manifest_shell.json" \
   "$KS  $K/SHA256SUMS" \
   "$KS3  $K3/SHA256SUMS" \
   | sha256sum -c --quiet - ) && ( cd $W/$K && sha256sum -c --quiet SHA256SUMS ) && ( cd $W/$K3 && sha256sum -c --quiet SHA256SUMS ) \
 && echo "  ✓ 열여섯 · 원자료 $(wc -l < $W/$K/SHA256SUMS) + $(wc -l < $W/$K3/SHA256SUMS) 파일" \
 && echo "== ⑤ 판 · 봉인 · 원자료 둘 · 입력 계획 · S0-4 공유 끝점 — 검사용 (CPU · 사슬 다시 셈 · 렌더 · run 아님 · 길어야 120 초씩)" \
 && { [ -x $PY ] || { echo "⛔ ${PY/#$HOME/\~} 가 없다"; false; }; } \
 && timeout 120 $PY $W/tools/doping/li2s_stage0_run.py check --expect-seal $SEAL \
 && timeout 120 $PY $W/tools/doping/li2s_stage0_run.py dft-plan --expect-seal $SEAL --stage S05 --src $W/$K --src-sums $KS --s03 $W/$K3 --s03-sums $KS3 --plan4 $P4 --s04-run $R4 --expect-plan $P5 \
 && echo "== ⑥ 러너 시작 — tmux $T (CHECK → J → C) · 실행 폴더 ${R/#$HOME/\~} · 비용 상한 $CAP_GPUH GPU-h" \
 && mkdir -p $R && tmux new-session -d -s $T "MODE=S05 PY=$PY PWX=$PWX NEBX=$NEBX SEAL=$SEAL SRC=$K SRC_SUMS=$KS SRC3=$K3 SRC3_SUMS=$KS3 PLAN4=$P4 S04_RUN=$R4 EXPECT_PLAN=$P5 CAP_GPUH=$CAP_GPUH bash $W/tools/doping/run_li2s_stage0_kgy.sh $W $R 2>&1 | tee -a $R/runner.log" \
 && echo "== ⑦ CHECK 를 기다린다 (GPU 문 · pw.x · neb.x 링크 · 머리 · 봉인 · 계획 · 공유 끝점 · init) — 길어야 600 초" \
 && { for i in $(seq 60); do sleep 10; P=$(sed -n 's/^PHASE=//p' $R/state.txt 2>/dev/null); case "$P" in J|C|END|STOP|PAUSED) break;; esac; done; sed 's/^/  /' $R/state.txt 2>/dev/null | head -3; true; } \
 && { [ ! -e $R/STOPPED.txt ] || { echo "⛔ 러너가 멈췄다 —"; tail -n +2 $R/STOPPED.txt | cut -c1-300; false; }; } \
 && grep -a -e '^\[check\]' -e '^\[plan\]' $R/runner.log | cut -c1-160 \
 && echo "== 끝 — 러너는 tmux $T 에서 돈다 · 감시는 아래 한 줄을 붙인다" \
 && echo "watch -n 30 'bash \$HOME/work/wt_li2s_s0/tools/doping/watch_li2s_stage0.sh \$HOME/work/runs/li2s_s05_kgy_run1'" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

## 회수 블록 S0-5 — kgy (끝 · 멈춤 뒤 · 검사용 CPU 수십 초 → 커밋 → 푸시)

**kgy — 회수: 검사용 (파일 모으기 · 지문 · 누출 검사 · run 아님 · CPU 수십 초 · 길어야 600 초) → 커밋 → 푸시**.
S0-4 회수와 같은 꼴 · 올릴 폴더 `db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s05` · 묶음에 더해지는 것 = 공유 끝점 사본 (`shared/E4_*/relax.out.gz` · `record.json`) ·
NEB 출력 조각 (`neb.out.gz` · `neb_ci.out.gz`) · `.path` · `.dat` · `.xyz` · 상 PW.out (`images/*.gz`) · `prep_neb_*.json` · `dft_collect/e3_dft.json`.

```bash
set +H; echo "kgy — 회수: 검사용 (파일 모으기 · 지문 · 누출 검사 · run 아님 · CPU 수십 초 · 길어야 600 초) → 커밋 → 푸시"
B=claude/friendly-meitner-lldvar; W=$HOME/work/wt_li2s_s0; PY=$HOME/apps/miniforge3/envs/uma/bin/python; SEAL=0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe; R=$HOME/work/runs/li2s_s05_kgy_run1; O=db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s05
( echo "== ① 러너가 끝났나 — END 또는 STOPPED (도는 중 · 잠깐 멈춤이면 안 모은다)" \
 && { [ -e $R/END.txt ] || [ -e $R/STOPPED.txt ] || { echo "⛔ 아직 돌거나 잠깐 멈춤이다 (END · STOPPED 없음) — 끝낸 뒤에 (잠깐 멈춤이면 시작 블록을 다시)"; false; }; } \
 && { ! { [ -s $R/runner.pid ] && kill -0 "$(cat $R/runner.pid)" 2>/dev/null; } || { echo "⛔ 러너 PID 가 아직 산다"; false; }; } \
 && sed 's/^/  /' $R/verdict.txt | cut -c1-300 \
 && echo "== ② 판 받기 — worktree ${W/#$HOME/\~} · 올릴 폴더가 비었나" \
 && git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD && git -C $W log --oneline -1 | cut -c1-90 \
 && { [ ! -e $W/$O ] || { echo "⛔ $O 가 이미 있다 — 덮어쓰지 않는다"; false; }; } \
 && echo "== ③ 모으기 — 잡 기록 · 입력 · 출력 조각 · .path · 상 출력 · 공유 끝점 · e3_dft.json · 벽시계 · SHA256SUMS" \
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
) && cd $W && git commit -q -m "li2s cathode doping stage 0: kgy S0-5 raw (DFT NEB two paths with endpoint relaxations, E3 DFT rows)" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01QtbBQvJTvwH5CtkzA6CTzs" && git fetch -q origin $B && git rebase -q FETCH_HEAD && git push origin HEAD:$B || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (푸시만 실패했으면 아래 '푸시만 다시')"
```

### 푸시만 다시 S0-5

```bash
cd $HOME/work/wt_li2s_s0 && git log --oneline -1 | cut -c1-90 && { git cat-file -e HEAD:db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s05/SHA256SUMS || { echo "⛔ 이 커밋에 S0-5 회수 원자료가 없다 — 푸시 안 함"; false; }; } && git fetch -q origin claude/friendly-meitner-lldvar && git rebase -q FETCH_HEAD && git push origin HEAD:claude/friendly-meitner-lldvar
```

## 다시 붙는 법 (끊김 · 멈춤 · 재부팅 · 잠깐 멈춤)

- **러너가 끝 표시 없이 사라짐** (tmux 가 닫힘 · 재부팅 · watch 의 `⚠ 러너가 끝 · 멈춤 표시 없이 사라졌다`) → 그 단계 시작 블록을 **그대로 다시** 붙여요.
  기록된 잡은 건너뛰어요 (failed · skipped 도 기록 — 다시 안 돌아요). 끊긴 잡은: 깨끗이 멈춘 이완 (EXIT · tmux 창이 닫히거나 Ctrl-C 면 러너가 먼저 EXIT 를 걸고 120 초 기다려요 —
  QE 는 제 세션 (`setsid`) 으로 띄워서 창의 신호가 QE 에 바로 안 가요) + save → restart ·
  끝 표시 없이 끊긴 이완 → 출력을 `relax.out.seg<n>` 로 옮기고 tmp/ 를 지운 뒤 처음부터 (SEI 선례 `restart_qe_relax.sh` · 첫 SCF 대조는 앞 조각의 것) ·
  NEB no-CI → `.path` 가 읽히고 끝난 반복이 있으면 restart (끊김이면 상 스크래치만 지움) · 아니면 처음부터 · CI → 늘 `.path` 에서. 비용은 끊긴 조각의 마지막 심장 박동까지 세요.
  어느 쪽으로 다시 도는지는 `logs/driver.log` 에 잡마다 한 줄로 남아요 (`앞 조각 (…) → relax.out.seg1 · 이어서 (restart)` · `… · 처음부터 (tmp/ 지움 …)`) — 조용히 다시 돌리지 않아요.
- **잠깐 멈춤** (`PAUSED.txt`) → 같은 시작 블록을 다시 붙여요 (위 '잠깐 멈춤').
- **멈춤 CHECK** (GPU 대기 6 시간 · 링크 · 머리 · 판 · 원자료 · 계획 · S0-4 공유 끝점) → `STOPPED.txt` 를 보고 원인이 사라졌으면 블록을 다시 (지문 · 계획이 다르면 블록 · 노트를 고쳐야 해요 — 사용자 결정).
- **멈춤 J · QE 오류 · GPU 메모리 오류** → 다시 붙여도 같은 자리에서 멈춰요 (같은 오류를 되풀이하지 않는다) — 회수 블록으로 올려 여기서 같이 봐요 (사용자 결정).
- **멈춤 J · 비용 상한** → EXIT 로 깨끗이 섰어요. 이어 돌리려면 블록의 `CAP_GPUH=` 한 줄을 올려 다시 붙여요 (사용자 결정) · 그만두면 회수 블록 (멈춘 런 그대로 올라가요).
- **멈춤 C · ok 아닌 잡** (failed · flagged · skipped) → **사용자 결정** 자리예요. `dft_collect/` (e4.json · e3_dft.json · 요약) 가 이미 써졌어요 — 회수 블록으로 올려요.
  다시 붙이면 바로 C 로 가서 같은 자리에서 멈춰요 (실패한 잡을 다시 돌리려면 사용자 결정 · 새 블록).
- **잘린 마지막 줄** (`⛔ … 마지막 줄이 잘렸다` — `jobs.jsonl`) → 러너가 죽은 뒤에 한 번:
  `$HOME/apps/miniforge3/envs/uma/bin/python $HOME/work/wt_li2s_s0/tools/doping/li2s_stage0_run.py fix-tail --expect-seal 0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe --run $HOME/work/runs/li2s_s04_kgy_run1`
  (S0-5 면 폴더를 `li2s_s05_kgy_run1` 로 · 꼬리를 `<파일>.torn` 으로 옮겨요 · 그 잡은 다시 판정돼요) → 그 단계 시작 블록.
- **회수 블록이 ④ 누출에서 멈춤** → 올리지 않은 채로 여기 알려 주세요. 다시 돌리기 전에 `git -C $HOME/work/wt_li2s_s0 reset -q && rm -rf $HOME/work/wt_li2s_s0/db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s04` (S0-5 면 `kgy_s05` · 만든 묶음만 지워요).

## 사용자가 정할 것 (권고) — ✅ 사용자 12-17 셋 다 권고대로 (결정 `D-2026-12-17-li2s-cathode-doping-amend2-stage0-gpuh` · 순서 = S0-4 지금 → S0-5 · θ V1 은 GO 뒤 잠깐 멈춤으로)

1. **S0-5 시작 끝점 = S0-4 E4 이완 공유** — 권고: 공유 (같은 시작 구조 · 같은 입력 · 판독기의 '정당한 역할 공유' · 다시 돌리면 ≈ 이완 둘 만큼 GPU 를 더 써요). 따로 돌리려면 S0-5 계획에 잡 둘을 더해야 해요 (새 블록).
2. **비용 상한** — 권고: S0-4 `CAP_GPUH=40` · S0-5 `CAP_GPUH=150` (위 셈) · 다른 선택 20 · 240.
3. **S0-5 를 붙이는 때** — kgy 는 공유라 S0-5 (보통 ≈ 3.6 일) 전에 θ V1 같은 잡과 순서를 정해요 · 도는 중에도 '잠깐 멈춤' 으로 내줄 수 있어요.

## 시험 — 이 세션 (가짜 HOME · 가짜 대역 · 진짜 도구)

`tools/doping/test_stage0_s045_kgy_blocks.sh` 가 이 노트에서 블록 (S0-4 · S0-5 · watch · 잠깐 멈춤 둘 · 회수 둘 · 푸시만 다시 둘) 과 '다시 붙는 법' 의 두 줄을 그대로 꺼내 가짜 HOME 에서 돌려요
(봉인 · 매니페스트 지문 · 원자료 지문 · 계획 해시만 시험용으로 바꿔요 — 가짜 체크포인트로 다시 봉인한 매니페스트 · 장난감 원자료라서).
대역: `pw.x` · `neb.x` (구동기의 `_fake_qe_main` — QE 7.4.1 relax · neb 꼴 줄을 걸음마다 내고 · `<prefix>.EXIT` 를 보면 깨끗이 멈추고 · save · `.path` · 상 PW.out 을 써요 ·
선택지 FAKE_QE_MODE · FAKE_NEB_MODE) · `mpirun` · `ldd` (CUDA · libmpi) · `nvidia-smi` (첫 합계 · 프로세스 조회 꼴 · 표본 차례) · `hostname` · fairchem · torch 판 ·
S0 원자료 (`_fake_s0_src` + `_fake_s0_se`) · S0-3 원자료 (`_fake_s03_raw` — 장난감으로 S0-3 을 끝까지 돌린 묶음).
구동기 · 러너 · 감시 · `li2s_screen.py` · `build_neb_inputs.py` · tmux · flock · git (가짜 원격 · 실제 푸시) 는 진짜예요.

- 구동기 `--selftest` (㉑–㉛ 이 S0-4 · S0-5 · 음성 포함) · 러너 · 감시 `--selftest` · 변이 (`li2s_doping_mutations.py --only run --match '^S0-45'` · `--only runner`) 는 지킴 줄을 하나씩 깨서 빨강이 되는지 봐요.
- 러너 몸통 (CHECK · J — 러너 `--selftest` 가 못 닿는 곳: GPU 문이 빈 입력 머리보다 먼저 · GPU 줄 없으면 끊음 · 첫 SCF 다르면 끊음 · 비용 상한 둘 · 지금 멈춤 · 신호 → EXIT · QE 제 세션) 은
  `RUNNER_MUTANTS=1 bash tools/doping/test_stage0_s045_kgy_blocks.sh` 가 줄 하나씩 깬 러너로 해당 블록 시험을 돌려 빨강을 봐요.
- S0-1 · S0-3 블록 시험은 각 블록 지문이 박은 도구 판 (커밋 `fdabc0e8d` · `0db541dc2`) 을 꺼내 돌아요 — 이 노트의 도구 변경이 두 블록 지문을 바꿨어요 (둘 다 회수 끝).
- 숫자 (통과 · 빨강 수) 는 시험 출력이 정본이에요 — 이 노트에 박지 않아요.

블록 지문 (꺼낸 블록의 sha256 앞 16 자리 — 붙여넣기 전 대조용) 을 다시 꺼내는 줄 (`h=` 를 블록 제목으로 · 예 `h='## 회수 블록 S0-4'`):

```text
awk -v h='## 블록 S0-4' 'BEGIN{t="``" "`"} index($0,h)==1{a=1} a&&$0==t"bash"{f=1;next} f&&$0==t{exit} f' kb/projects/li2s_stage0_s045_kgy_blocks_2026_12_17.md | sha256sum | cut -c1-16
```

## 못 본 것 · 확인 못 한 것

- 진짜 QE — relax 의 걸음 수 · SCF 반복 · 시간 · GPU 메모리 (S0-2 scf 는 17.9 GB 최대 · relax 는 응력 · BFGS 가 더해져요) · neb.x 의 메모리 (상 하나씩 차례로 — S0-2 와 비슷할 것으로 어림) 는 kgy 에서 처음 봐요. 위 비용은 어림이에요.
- **QE 의 EXIT 처리** — relax 가 `<prefix>.EXIT` (작업 폴더 · outdir 둘 다 만들어요) 를 SCF 반복마다 보는지 · neb.x 가 반복 안에서 보는지는 시험 대역으로만 봤어요. 안 서면 EXIT_WAIT 뒤 끊고, 다시 붙이면 위 규칙대로 다시 돌아요.
  깨끗이 멈춘 이완의 restart 가 BFGS 이력을 잇는지는 S0 쪽 선례 (CLAUDE.md 탄성 23_m · `number of bfgs steps` 가 이어짐) 만 있어요.
- QE 7.4.1 의 `Program stopped by user request` 문구 · neb.x 의 '최대 반복' 문구는 선례 도구 (`restart_qe_relax.sh`) 의 문자열을 따랐어요 — 문구가 다르면 깨끗한 멈춤이 크래시로 읽혀 (끝 표시 없음) 이완은 처음부터 다시 돌아요 (값이 틀리지는 않고 시간을 더 써요) · NEB 미수렴은 반복 번호 (≥ nstep_path) 로도 잡아요.
- neb.x 의 상 출력 위치 (`tmp/<prefix>_<상>/PW.out`) 는 kgy 의 VGCF 감시 도구가 쓰는 자리를 따랐어요 — 없으면 NEB 가 'GPU 줄을 못 봤다' 로 failed 가 돼요 (멈춤 C · 사용자 결정).
- kgy neb.x 경로 (`~/apps/qe-7.4.1-gpu/bin/neb.x`) 는 빌드 스크립트 (`tools/vgcf_hbn/build_qe_neb_gpu_kgy.sh` 의 GPUBIN 기본값) 에서 읽었어요 — CHECK 가 없으면 멈춰요 (pw.x 와 같은 libmpi · CUDA 도 봐요).
- `nvidia-smi --query-gpu=memory.used,utilization.gpu` 를 kgy 계정에서 한 조회로 부르는 것 (12-17 은 따로 불렀어요) · 표본 셋의 실제 값 — 블록 ① 이 처음 보여 줘요.
- 큰 도펀트 이완에서 DFT 이완 뒤 자리 검사가 통과하는지 (site_reconstructed 면 flagged · C 에서 멈춤) — 장난감은 일부러 옮긴 경우만 봤어요.
