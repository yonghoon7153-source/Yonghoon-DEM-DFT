---
title: "DEM 03 θ 카드 V1 단독 — kgy 블록 (제출 · 감시 · 회수) 과 클라우드 판정 · 2026-12-16"
date: 2026-12-16
updated: 2026-12-16
tags: [dem, w_ad, grain-boundary, theta, uma, kgy, block]
status: GL 리뷰 고침 반영 (대조표 `kb/reviews/claude_GL_reconcile_dem03_gb_rerun_theta_kgy_2026_12_16.md` §5 '권고대로') — 회수 블록 새로 (사본 한 번 · 별칭 가림 · 누출 검사 · 올린 목록 · 커밋 이름) · 제출 ④ 에 CPU 결박 탐침 · 핀 새로 (§6) · 시험 §7 · 사용자에게 줄 수 있어요
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: multi-source-primary
---

# DEM 03 θ 카드 V1 단독 — kgy 블록과 클라우드 판정

트랙 = W_ad (DEM-DFT) · DEM 요청 03 갈래 A (θ UMA 길) · 1저자 = 사용자.
θ 개정 4 (`D-2026-12-15-dem-req03-gb-theta-uma-amend4-v1-kgy` · active) 가 V1 단독 (v1-run → v1-judge) 의 기계를 ibb 에서 kgy 로 옮겼어요.
결박 규칙 `D-2026-12-16-dem-req03-gb-theta-uma-weight-proof-rule` (active) ⑤ 의 판 다섯 · 체크포인트를 실행기가 그대로 걸어요.
ibb 판 블록 (`kb/projects/dem_req03_theta_v1_ibb_blocks_2026_12_15.md`) 은 은퇴했고, 이 문서는 그 꼴을 kgy (Slurm 없음 · 공유 RTX 3090 한 장 · tmux) 에 맞춘 거예요.
이 문서는 블록 셋 · 판정 기준 · 핀만 담아요. 허브 · `kb/open_items.md` · 카드 · 결정 원장은 안 고쳤어요 — 기록은 메인 세션 몫이에요.

## 0. 흐름 한눈에

| 차례 | 누가 · 어디서 | 하는 일 | 절 |
|---|---|---|---|
| ① 제출 | 사용자 · kgy | 사본 없음 (tmux `gbthv1` · 봉인된 · 끝나지 않은 폴더) → worktree 받기 → 입력 · 코드 sha256 = 핀 → 실행기 검사 (판 다섯 · 체크포인트 · 홈 · GPU 문턱 · 도는 사본 · CPU 결박 탐침) → tmux 안에서 실행기 | §2 |
| ② 감시 | 사용자 · kgy | `watch -n 30` (값 없음 · 진행 · GPU · 봉인 ✓) | §3 |
| ③ 회수 | 사용자 · kgy | 기록 사본 한 번 → 봉인 · 옆 `.sha256` (바이트 그대로) + 실행 기록 (홈 별칭 가림 · 계정 · 호스트 · IP 누출 검사) → 커밋 (올린 목록 · 바이트 · 이름 대조) · push | §4 |
| ④ 기록 먼저 | 메인 세션 · 클라우드 | 봉인 sha256 을 `kb/open_items.md` · 카드에 적고 커밋 (카드 §9 ③) | §5 |
| ⑤ 판정 | 메인 세션 · 클라우드 | `v1-judge` → 통과 / 못 넘음 한 줄 · 게이트 표 JSON | §5 |

- **GPU run 이에요 (CPU 계산 아님)** — UMA 단일점 15 개 (탐침 두 점은 주 점과 같은 기하라 좌표 대조만) · RTX 3090 한 장 · **≈ 5 분** (카드 §9 [3] *"몇 분"* · 모델 로드와 체크포인트 해시가 대부분) · 한도 2 시간 (ibb 블록과 같은 값). 아무 데도 제출하지 않아요 (Slurm 없음).
- **쓰는 곳**: θ 전용 worktree `~/work/wt_gbth` — 메인 `~/lldvar` 에서 받기 · `worktree add` 만 하고 `~/lldvar` 의 체크아웃 · 파일은 안 건드려요 (li2s 12-15 kgy 블록과 같은 꼴 · `~/lldvar` 는 다른 kgy 잡이 쓰는 판이라서).
  계산 폴더 `~/work/runs/gbthv1_<ID>` 는 실행기가 만들어요 (ID = 시작 시각 `YYYYmmdd_HHMMSS` · 블록 ⑤ 가 찍어요).
- **GPU 문턱** (개정 4 *"다른 계산 프로세스 · 합계 메모리"*): 보이는 장 1 · 이름에 3090 · 카드 합계 ≤ 8,000 MiB · 계산 프로세스마다 < 1,024 MiB · 메모리를 모르는 계산 프로세스가 있으면 멈춤 · **시작 직전에 한 번 더** 봐요.
  값은 li2s 12-15 kgy 블록과 같아요 — 화면 앱 몫 (≈ 3.8 GB · 계산 프로세스 아님) 은 지나가고, 남의 계산이 하나라도 1 GB 를 넘으면 기다려요. V1 은 156 원자 단일점이라 ≈ 2–3 GB 로 봐요 (kgy 398 원자 UMA 탐침 최대 예약 2,666 MiB · UMA 로드 ≈ 1.2 GB) → 문턱에서 시작해도 남는 몫이 16 GB 넘어요.
  시작한 뒤 남이 GPU 를 쓰기 시작하면 막지 않고 5 초 표본 (`gpumem.csv` 카드 합계 · `gpu_ours.csv` 우리 프로세스) 만 남겨요.
- **판 · 체크포인트** (결정 ⑤ · 원장 `db/properties/uma_checkpoint_provenance_2026_09_13.json` 기준_체크포인트): python 3.11.15 · torch 2.8.0 (`+cu128` 같은 꼬리는 받고 그대로 기록) · fairchem-core 2.21.0 · ase 3.29.0 · numpy 2.4.6 ·
  `uma-s-1p1.pt` 가 `~/.cache/fairchem` · `~/.cache/huggingface` 에 꼭 하나 · 실제 경로가 홈 안 일반 파일 · 1,173,759,575 B · sha256 `07068e9c76702ca1…`. 하나라도 다르면 시작하지 않아요.
- **판정은 kgy 에서 안 해요** — 실행기는 V1 을 판정하지 않고, 카드 §9 ③ 이 sha256 을 먼저 적으라고 해서 판정은 회수 · 기록 뒤 클라우드에서 해요 (§5 · ibb 블록과 같은 차례).

## 1. 결과 전 판정 기준 — 카드 원문 그대로

카드 `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json` · 결정 `D-2026-12-08-dem-req03-gb-theta-uma`.
개정 1–4 · 12-11 문구 정리가 모두 V1 문턱을 *'안 바뀌는 것'* 에 적었어요. 아래는 키와 원문이에요 — 새 기준을 더하지 않았어요 (`…` 은 줄임).

- **§5 `V1 (1 단계 · 강체)`** — 1 단계 17 구조 = 기하 15 (탐침 두 점은 δ 0 · 10 과 같은 기하) 에 UMA 단일점 → ① |W_UMA^rigid − W_DFT^rigid| ≤ 0.05 J/m² (δ 10 · DFT 주 k) ② 15 점 ΔE(δ)/A RMSE ≤ 0.05 J/m²
- **§5 `공통`** — 비교는 PBE 짝 (UMA 단독 ↔ QE PBE) · D3 는 양쪽에 같은 꼴로 사후 (게이트에 안 넣는다) · UMA 값에 보정 (옮기기 · 배율 · 맞춤) 없음
- **§5 `판정_못_함`** — DFT 쪽에 값이 없으면 (V1 = 1 단계 G3 로 곡선 없음 · …) 기다린다 — DFT 쪽을 값 없이 닫으면 그 V 는 '못 넘음' 으로 친다 (1저자가 다르게 정하면 그 결정이 이긴다)
- **§5 `통과`** — V1 · V2 · V3 · 순서가 다 넘을 때만 θ 값을 결과로 낸다 (고를 거리 ② 를 넣으면 V3b 도)
- **§9 [1]** — … ① V1 의 기하 15 · 문턱 (|Δ| 0.05 · RMSE 0.05 J/m²) · UMA 설정 (uma-s-1p1 · omat · 단일점 · 보정 없음) 이 1 단계 값을 열기 전의 커밋 (이 카드) 으로 고정된다 ② UMA 쪽에는 맞출 손잡이가 없다 (모델 · 과제 · 기하 고정 · 옮기기 · 배율 · 맞춤 금지) ③ UMA 단일점은 비준 뒤 돌리고, 출력 sha256 을 open_items · 이 카드에 먼저 적은 뒤 판독 도구가 DFT 곡선과 같이 읽는다.
- **§9 [2]** — 판독 순서: 1 단계 게이트 · 판정 (G0–G5 · k 탐침) 을 먼저 내고, 곡선이 있으면 (G3 통과) 그다음에 V1 을 판정한다 · G2 (고원) · G4 (UBER) 결과는 V1 에 쓰지 않는다 (같은 기하끼리의 비교라 고원 · 맞춤과 상관없다).
- **§9 [3]** — V1 판정은 UMA 단일점이 나오면 바로 한다 (몇 분) — θ 쪽은 게이트 전에 아무것도 안 내므로 1 단계 전달 (DEM) 을 V1 이 막지 않는다 · UMA 훑기는 V1 을 기다리지 않는다 (개발 자료).
- **§2 `게이트_전_값`** — 개발 자료 — 요청자에게도 DEM 결합 입력으로도 안 낸다 · 화면은 진행만 찍고 값은 봉인 파일 (sha256 기록) 에만 · 판독은 1저자가 부를 때 (V 판정과 같이)
- **§6 [0]** — V1 · V2 · V3 · 순서 중 하나라도 못 넘으면 θ UMA 길을 'θ 없음 — UMA 가 LPSCl 입계 DFT 대조를 못 넘음 (어느 V · 얼마)' 으로 닫는다 · 마감 기록 db/properties/dem_req03_gb_theta_uma_closed_<날짜>.json (확정값 · 허용 · 금지 문장 · 재개 조건 없음).
- **§6 [1]** — 보정 · 미세조정 · 다른 MLIP 으로 살리지 않는다 — 새 질문은 새 카드 (…).
- **12-11 문구 정리 `Q10_V1_단독_선행_범위`** — V1 은 1단계 정본 입력 17개 (manifest.json + SHA256SUMS) 및 실제 로드된 단일 체크포인트 파일 SHA-256 1개 결속을 강제한다 (gb_theta_uma.py 반영). …
- **개정 4 `안_바뀌는_것`** — V1 문턱 · 1 단계 정본 입력 17 개 (manifest.json + SHA256SUMS) 결속 · 실제 로드된 체크포인트 파일 하나의 sha256 결속 · 판정 (v1-judge --sealed) · 봉인 sha256 을 카드 · open_items 에 적는 절차 · …
- **개정 4 `바뀌는_것`** — … kgy RTX 3090 한 장 (공유 기계 · Slurm 없음 → 붙여넣기 블록이 GPU 문턱 (다른 계산 프로세스 · 합계 메모리) 을 보고 시작 · 끝나면 봉인 · 회수는 git) · … kgy uma env (python · torch · fairchem-core · ase · numpy 판을 실행 기록에 남기고, 결박 고침이 받는 판과 다르면 시작하지 않는다) · …
- **개정 4 `리뷰`** — 결박 고침 (relax_uma_d3.py) 과 kgy 실행 블록을 한 요청서로 Codex · agy 에 같은 프롬프트 (반박 두 곳 규칙) — … · 둘 다 GO 뒤에 kgy 블록을 사용자에게 준다

도구에서 이 기준이 사는 곳: `tools/wad/gb_theta_uma.py` 의 `V1_TOL` · `V1_RMSE_MAX` (둘 다 카드 문턱 그대로 · 감시 화면 판정 줄도 이 상수를 읽어요) ·
`v1-judge` 종료 0 = 통과 · 1 = 못 넘음 · 2 = 거부 · 3 = 판정 못 함 (1 단계 G3 가 통과가 아니면 3 = 카드 `판정_못_함`).
화면에는 *"V1 ① 통과/못 넘음 · ② … → V1 …"* 한 줄만 나오고 |Δ| · RMSE 는 `--json` 게이트 표에만 들어가요.

## 2. 제출 블록 (kgy · 사용자 붙여넣기 · tmux gbthv1)

- 하는 일:
  - ① **사본 먼저** — tmux 세션 `gbthv1` 이 없어야 해요 (이름 정확히 · `=gbthv1`). 봉인된 `gbthv1_*` 폴더도 (봉인은 한 번), `done.txt` 가 없거나 빈 `gbthv1_*` 폴더도 (도는 중이거나 끊김) 없어야 해요. ② 가 판을 옮기기 전에 봐요 — 도는 런이 쓰는 worktree 를 옮기지 않게.
  - ② `~/lldvar` 가 git worktree 인지 (`.git` 이 파일인 linked worktree 도 됨 · `[ -d .git ]` 로 안 봐요) · `~/work/wt_gbth` 가 있으면 진짜 worktree 이고 깨끗한지 → 받기와 체크아웃을 같은 worktree 안에서 (FETCH_HEAD 는 worktree 마다 따로) · 받은 커밋으로 옮겨졌는지 대조.
  - ③ **봉인 대조** — 1 단계 정본 입력 (manifest.json · SHA256SUMS · `.in` 17) 과 코드 (실행기 · 드라이버 · 드라이버가 모듈 머리에서 읽는 모듈 넷) 의 sha256 = 핀 (§6 생성기가 쓴 자리).
  - ④ `run_gb_theta_uma_kgy.sh --check` (검사용 · run 아님 · ≈ 1 분 — uma env 가져오기 · 체크포인트 해시 1.17 GB · CPU 결박 탐침) — 판 다섯 (결정 ⑤ 정확히) · CUDA 보임 · 체크포인트 꼭 하나 · 크기 · sha256 = 원장 · 홈 · `~/work/runs` 실제 경로 = `$HOME` 글자 · GPU 문턱 (`nvidia-smi` 마다 20 초 한도 · 계산 프로세스 줄은 다 '정수, 정수') · 도는 θ V1 드라이버 · 실행기 없음 →
    앞이 다 넘으면 **CPU 결박 탐침** (GL R11 · Codex B7) — 같은 uma env 의 CPU 에서 실물 `make_calc_bound` 1 회 (모델만 세워요 · 에너지 평가 없음 · GPU 안 씀 · 600 초 뒤 자동 종료) 로 실제 로드된 체크포인트 = 원장 · fairchem 판 · 보조 두 파일 (`Jd.pt` · `wigner_d_coefficients.pt`) = 고정값 · `weights_match` 를 봐요 (v1-judge 와 같은 잣대).
  - ⑤ `tmux new-session -d -s gbthv1` 안에서 실행기 `--run <ID>` → 30 초 안에 계산 폴더의 `run.pid` 가 생기면 ✅ 와 감시 줄을 찍어요. 실행기가 검사를 한 번 더 하고 (GPU 는 드라이버 직전에도) 기록을 남겨요.
- tmux 서버가 이미 떠 있으면 새 세션은 서버의 환경을 받아요 — 그래서 `HOME` · `PATH` 를 명령에 박아 넘겨요 (§2-1 의 실제 경로 셸 `HOME` 도 그대로 가요).
- 화면: `== ①` … `== ⑤` 줄이 차례로 나오고, 끝에 `✅ 시작했다 (tmux gbthv1 · 런 <ID>) — 감시: watch -n 30 '…'` 한 줄이 나와요. 멈추면 마지막 `==` 줄이 멈춘 단계예요.
  ⑤ 에서 tmux 가 실패하거나 30 초 안에 폴더가 안 생기면 (종료 11) **시작 여부를 모르는 거라** 감시 줄로 먼저 보고, 다시 내지 않아요.
- 실행기가 멈추면 (검사 거부 · 시작 직전 GPU 문턱 · 드라이버 멈춤) 계산 폴더에 `STOPPED.txt` · `done.txt` (RC) 가 남고 감시 화면에 `⚠ 멈춤` 이 떠요. 봉인 없이 멈춘 런은 같은 블록을 다시 내도 돼요 (새 ID · 새 폴더 · GPU 가 빌 때). 봉인된 폴더가 있으면 다시 내지 않아요.

```bash
set +H
# GPU run (CPU 계산 아님) — DEM 03 θ 카드 V1 단독: v1-run (UMA uma-s-1p1 · omat 단일점 15 · 탐침 2 는 좌표 대조만) · kgy RTX 3090 한 장 · tmux gbthv1 · ≈ 5 분 (한도 2 시간) · ④ 의 CPU 결박 탐침은 검사용 · run 아님 · 600 초 뒤 자동 종료 (모델만 세움 · 에너지 평가 없음) · 아무 데도 제출하지 않음 (Slurm 없음) · 판정은 회수 뒤 클라우드 v1-judge
B=claude/friendly-meitner-lldvar; MAIN=$HOME/lldvar; W=$HOME/work/wt_gbth; S=$W/db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25; RN=$W/tools/wad/run_gb_theta_uma_kgy.sh
# ⟪핀 · 제출⟫ theta_v1_kgy_pins.py --write 가 쓴다 — 손으로 고치지 않는다 (입력 19 · 코드 6)
PIN_IN='adbcd1dd95dcb63e21a7be34ac1bfaddfb091a54e4239ec015c2e871ddd3c1f4  manifest.json
f67ae6e23c71dd9f70883bc3067fc4d9ef685f800a86afc54e165cec5c2c1873  SHA256SUMS
9f06fe206818a32880b570bfbb50f2c3aea5dc005df01582ecf65ab8dd9a9afc  01_d00p00.in
f06afb0baa83828f1faddbf1308f115b8308bad280d3485eb845450d777e981f  02_d00p25.in
1f41842bcd877ea76bbad990c52d8b0daa7c87f7f42f306a7f87588d969f0915  03_d00p50.in
9e2c84189ab915dd8720b7d4d94c068ad686783dce2caafb9cbe210c84a22319  04_d00p75.in
cdfe0c033902140c2251234839ca7b3da86af77146098fa4a693828da41a9bd6  05_d01p00.in
21ecf4daee70532049888c591d29cd8d0587d6876ee3ca367236ac2cccb472d4  06_d01p25.in
1bc6ed9fb1d0755ba14d611e9ec07acdc4c7cfcb34123582836e605c87f0e4e9  07_d01p50.in
3f5b46501e263109c1082060a6adc46d76109bf3ac09ac074d625e5197a328f1  08_d02p00.in
d03a3939ae74a50d1ef88916ad1456cf81eda64ec6457395aa06cf05a9d499fa  09_d02p50.in
fb47ad74c752a39867608bafa3aa31c15c17266383db067175306e24f2c52fc4  10_d03p00.in
e03920ae584557edee2729187b81cb0b96fac65b1d0b4a110d8023733f7daf43  11_d04p00.in
a48da9b59fd87edb4d40f4db41e8759e474decdf5fe38a1bf53b8a063ca0d9b2  12_d05p00.in
443624fded679747cecffbc67a330b51bace9bee781d7448cf379e575f13ed9d  13_d06p00.in
52d325ae15c4966f36b20ab874badf81a4f55308137612940380c4f1b93e3aef  14_d08p00.in
aa331a76198affd406873081e82e8744a6de265f143d9bcfc771214162f4f19e  15_d10p00.in
578bc44135e18a0b1ac1a47217d4ec2f6a1ff13008cfdfd657c2c4f714f66287  16_kp_d00p00.in
fc5ad84c2e45a7c4e20ed531055678dc6b224cf26aa8ff077798507ed14eea7e  17_kp_d10p00.in'
PIN_CODE='5d9118a4e0a85b2cb8301ff66f5e1fd50b4e442dc02cfbd7d2dcd2dc7514a06e  tools/wad/run_gb_theta_uma_kgy.sh
7f41224640d61210b42386f1eb996c398637207ee85476baa444f766ef8ae5fa  tools/wad/gb_theta_uma.py
0977c51d98bb7858d55d461d89786e0a14b5054ffbc809b0f96b1cf756841b5a  tools/wad/gb_csl_bicrystal.py
472621e6d43b3abb40c98b2b527ebc08d2da93dbc2dfdcf13b692b08865015f9  tools/wad/gb_rigid_separation.py
cad9235689432372aebd8d389ed24b94bd31798b4b9800ec23eb216fbdf01a47  tools/wad/relax_uma_d3.py
bff4e0d423950593612bf708b9010fccdb589a8fcb23f8a54541e458ddf96e8d  tools/wad/se_sym_slab.py'
# ⟪핀 끝⟫
( echo "== ① 사본 — tmux gbthv1 없음 · 봉인된 · 끝나지 않은 gbthv1 폴더 없음 (판을 옮기기 전에 본다 · 봉인은 한 번)" \
 && { ! tmux has-session -t =gbthv1 2>/dev/null || { echo "⛔ tmux 세션 gbthv1 이 이미 있다 — 다시 내지 않는다 (감시 화면을 보내 주세요)"; false; }; } \
 && { [ -z "$(ls -d "$HOME"/work/runs/gbthv1_*/out/v1_uma_energies.json 2>/dev/null)" ] || { echo "⛔ 봉인된 gbthv1 폴더가 이미 있다 — 다시 내지 않는다 (봉인은 한 번)"; false; }; } \
 && { for d in "$HOME"/work/runs/gbthv1_*/; do [ ! -d "$d" ] || [ -s "$d/done.txt" ] || { echo "⛔ 끝나지 않은 gbthv1 폴더가 있다 (~/work/runs/$(basename "$d")) — 도는 중이거나 끊겼다 · 다시 내지 않는다 (감시 화면을 보내 주세요)"; exit 1; }; done; } && echo "  ✓ 사본 없음" \
 && echo "== ② 판 받기 — ~/lldvar 에서 받기 · ~/work/wt_gbth 깨끗함 · $B 끝으로 (~/lldvar 의 체크아웃 · 파일은 안 바꾼다)" \
 && { { TL=$(git -C "$MAIN" rev-parse --show-toplevel 2>/dev/null) && [ "$TL" = "$(cd "$MAIN" && pwd -P)" ]; } || { echo "⛔ ~/lldvar 가 git worktree 가 아니다 (없거나 · 그냥 폴더)"; false; }; } \
 && { [ ! -e "$W" ] || { TW=$(git -C "$W" rev-parse --show-toplevel 2>/dev/null) && [ "$TW" = "$(cd "$W" && pwd -P)" ]; } || { echo "⛔ ~/work/wt_gbth 가 있는데 git worktree 가 아니다 — 지우지 않는다 (이 화면을 보내 주세요)"; false; }; } \
 && { [ ! -e "$W" ] || [ -z "$(git -C "$W" status --porcelain)" ] || { echo "⛔ ~/work/wt_gbth 에 커밋 안 된 변경이 있다"; false; }; } \
 && { if [ -e "$W" ]; then git -C "$W" fetch -q origin "$B" && C=$(git -C "$W" rev-parse FETCH_HEAD) && git -C "$W" checkout -q --detach "$C"; else git -C "$MAIN" fetch -q origin "$B" && C=$(git -C "$MAIN" rev-parse FETCH_HEAD) && mkdir -p "$HOME/work" && git -C "$MAIN" worktree add -q --detach "$W" "$C"; fi; } \
 && { [ "$(git -C "$W" rev-parse HEAD)" = "$C" ] || { echo "⛔ ~/work/wt_gbth 가 받은 판이 아니다"; false; }; } \
 && git --no-pager -C "$W" log -1 --format='  판 %h %s' | cut -c1-80 \
 && echo "== ③ 봉인 대조 — 1 단계 정본 입력 (manifest · SHA256SUMS · .in 17) · 실행기 · 드라이버 · 드라이버가 읽는 모듈 넷 = 핀" \
 && { ( cd "$S" && printf '%s\n' "$PIN_IN" | sha256sum -c --quiet - && sha256sum -c --quiet SHA256SUMS ) || { echo "⛔ 1 단계 입력 sha256 ≠ 핀 — 시작하지 않는다"; false; }; } \
 && { ( cd "$W" && printf '%s\n' "$PIN_CODE" | sha256sum -c --quiet - ) || { echo "⛔ 실행기 · 드라이버 · 모듈 sha256 ≠ 핀 — 시작하지 않는다 (판이 이 블록과 다르다)"; false; }; } && echo "  ✓ 입력 · 코드 = 핀" \
 && echo "== ④ 실행기 검사 (--check · 검사용 · run 아님 · ≈ 1 분) — 판 다섯 (결정 ⑤) · 체크포인트 꼭 하나 · sha256 = 원장 · 홈 실제 경로 · GPU 문턱 · 도는 사본 · CPU 결박 탐침 (실물 make_calc_bound 1 회 · 에너지 평가 없음 · 600 초 뒤 자동 종료)" \
 && bash "$RN" --check \
 && echo "== ⑤ 시작 — tmux gbthv1 안에서 실행기 (--run · 검사를 한 번 더 · GPU 는 드라이버 직전에도)" \
 && ID=$(date +%Y%m%d_%H%M%S) && R=$HOME/work/runs/gbthv1_$ID \
 && { [ ! -e "$R" ] || { echo "⛔ ~/work/runs/gbthv1_$ID 가 이미 있다 — 잠깐 뒤 다시"; false; }; } \
 && { tmux new-session -d -s gbthv1 "env HOME='$HOME' PATH='$PATH' bash '$RN' --run $ID" || { echo "⛔ tmux 세션을 못 띄웠다 — 시작 여부 미확인 · 감시 줄로 먼저 본다 (다시 내지 않는다)"; exit 11; }; } \
 && { for i in $(seq 30); do [ -s "$R/run.pid" ] && break; sleep 1; done; [ -s "$R/run.pid" ] || { echo "⛔ 30 초 안에 실행기가 계산 폴더를 못 만들었다 — 시작 여부 미확인 · 감시 줄로 먼저 본다 (다시 내지 않는다)"; exit 11; }; } \
 && echo "✅ 시작했다 (tmux gbthv1 · 런 $ID) — 감시: watch -n 30 'bash \$HOME/work/wt_gbth/tools/wad/watch_gb_theta_uma_ibb.sh --kgy $ID'" \
) || { RC=$?; if [ "$RC" = 11 ]; then echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (시작 여부 미확인 · 감시 화면을 먼저 · 다시 내지 않는다)"; else echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (시작 안 함)"; fi; false; }
```

## 2-1. 홈이 링크인 기계 — 실제 경로 셸에서 같은 블록

- 드라이버는 봉인 안 경로를 `$HOME` 글자만 `~` 로 줄여요 (`_home_scrub`). 홈이 링크면 봉인에 계정이 든 실제 경로가 남고, 봉인은 sha256 때문에 나중에 가릴 수 없어요 → 실행기 검사 (④) 가 *"홈이 링크다"* 로 멈춰요 (실제 경로는 화면에 안 찍어요).
- 그때는 블록을 고치지 않고: `HOME="$(cd ~ && pwd -P)" bash` 로 새 셸을 열고 §2 블록을 그대로 붙여요 — tmux 명령에 박힌 `HOME` 도 실제 경로가 돼요. 감시 줄은 어느 셸에서 돌려도 같고, 회수 (§4) 는 두 셸 다 돼요 (`$HOME` · `pwd -P` 둘 다 `~` 로 가려요). 끝나면 `exit`.
- kgy 의 홈이 링크인지는 아직 안 봤어요 (ibb 는 링크였어요 · 12-15) — ④ 가 봐요.

## 3. 감시 줄 · 화면

`watch -n 30 'bash $HOME/work/wt_gbth/tools/wad/watch_gb_theta_uma_ibb.sh --kgy <ID>'`

제출 블록 끝 줄이 ID 를 채워 이 줄을 그대로 찍어요. 감시 스크립트는 ibb 것을 넓혔어요 (`--kgy <ID>` · ibb 화면은 그대로). 받은 판의 worktree (`~/work/wt_gbth`) 에서 돌려요 — `~/lldvar` 판은 핀과 다를 수 있어서예요.

화면 — 값 · 에너지 · 힘은 안 찍고, 경로는 `~` 로 줄여요:

- 머리 `══ θ V1 (kgy) · <월-일 시:분:초> ══`.
- `tmux   gbthv1 있음 · 런 <ID> · 실행기 살아 있음 (PID … · 경과 h:mm:ss)` — 실행기는 `run.pid` 의 PID 가 살아 있고 그 인자가 `…/run_gb_theta_uma_kgy.sh --run <ID>` 일 때만 '살아 있음' (PID 재사용 · 남의 프로세스를 거름). 끝나면 `tmux   gbthv1 없음 · 런 <ID> · 실행기 없음`.
- `폴더   ~/work/runs/gbthv1_<ID>` — 아직 없으면 `폴더   아직 없음 — 블록 ⑤ 가 띄우면 생긴다 (…)`.
- `단계   V1 단일점[대기|진행|끝|멈춤] 봉인[…]` — 드라이버 전 (검사 · 입력 대조 · preflight) 에는 `단계   드라이버 시작 전 (…)`.
- `진행   V1 단일점 · n/15 · 지금 … · 단일점 n (이 잡 h:mm:ss) · 벽시계 h:mm:ss` (끝나기 전만) · `개수   탐침 2/2 = 주 점 기하 (좌표 대조 · 단일점 안 함)`.
- `GPU    카드 지금 x GB · 최대 y GB / 24 · 우리 지금 a GB · 최대 b GB` — 카드 = 남의 몫 (화면 앱 등) 까지 든 합계 · 우리 = 드라이버 프로세스 (끝나면 최대만).
- `⚠ …` — 멈춤 (`STOPPED.txt` 첫 줄) · 진행 파일이 10 분 넘게 그대로 · **실행기가 없는데 `done.txt` 없음** (끊겼을 수 있다 — 다시 내지 않고 화면을 보내 주세요) · 로그의 고정 상태 코드.
- `끝     RC=0 WALL_S=… START=… END=… PREFLIGHT_RC=0 DRIVER_RC=0`.
- `판정   V1 봉인 ✓ · 단일점 15/15 · sha256 <앞 16 자>… · 게이트 (V1 ① |ΔW(δ 10)| ≤ 0.05 · ② RMSE 15 점 ≤ 0.05 J/m²) 는 v1-judge 로 (회수 뒤 클라우드 · …)` — 문턱은 드라이버 상수를 읽어요 · 이 줄이 나오면 §4 회수예요.
  봉인이 없으면 `판정   봉인 없음 — 멈춤 (위 ⚠ · run.log)` → 회수 블록을 내지 말고 화면을 보내 주세요.
  봉인은 있는데 실행기가 멈췄으면 (`done.txt` 가 `RC=0` 이 아니거나 `STOPPED.txt` — 예: 봉인 뒤 체크포인트 대조 거부) `판정   ⚠ 봉인은 있지만 실행기가 멈췄다 (RC=… · STOPPED.txt) — 쓰지 않는다 · 회수 블록을 내지 않는다 · 이 화면을 보내 주세요` (GL R18 — 초록 줄을 안 찍어요).

⚠ 감시 화면은 인계 증명이 아니에요 — 회수 블록이 `done.txt` · `STOPPED.txt` · 봉인 sha256 · 핀을 따로 다시 봐요.

## 4. 회수 블록 (kgy · 런이 끝난 뒤 · 검사용 · run 아님)

- 하는 일:
  - ① 봉인된 `gbthv1_*` 폴더가 꼭 하나 (ID 는 폴더 이름에서 읽어요) · tmux `gbthv1` 없음 · `run.pid` 의 실행기가 안 돎 · `STOPPED.txt` 없음 →
    **기록 사본 한 번** (GL R2) — 봉인 · 옆 `.sha256` · 실행 기록을 괄호 안 임시 폴더로 (링크인 기록 · 없는 필수 기록이면 멈춤). 이 뒤 검사 · 가림 · 커밋은 다 이 사본만 봐요 — 그새 원본이 바뀌어도 검사한 바이트 = 올린 바이트예요.
    사본에서: `done.txt` `RC=0` · 봉인 sha256 (S1) = 옆 `.sha256` = `progress.txt` 의 `sealed_sha256` · 런 `in/` 의 입력 19 = 핀 · `node.txt` 의 드라이버 · 실행기 sha256 = 핀 · 봉인의 드라이버 sha256 = 핀 ·
    **봉인의 체크포인트 sha256 = 원장** · 봉인 안에 홈 경로 · 계정 · 호스트 · IP 없음 (봉인은 가리지 않아요 — 가리면 sha256 이 바뀌어요).
  - ② `~/work/wt_gbth` 가 진짜 worktree (뿌리 = 그 폴더) 이고 깨끗함 → 그 안에서 받기 → 목적 폴더 `db/raw/dem_req03_gb_theta_v1_kgy_<ID>/` 가 없어야 해요.
  - ③ **가림** (GL R3) — 봉인 · 옆 `.sha256` 은 바이트 그대로 (사본 sha256 = S1 을 다시 봐요). 실행 기록 (`done.txt` · `node.txt` · `gates.txt` · `chain.log` · `run.log` · `preflight.log` · `progress.txt` + 있으면 `gpumem.csv` · `gpu_ours.csv` · `progress.json`) 은
    홈 별칭을 **긴 것부터 글자 그대로** `~` 로 바꿔요 (`python3 -I` · 정규식 꼴 아님) — 별칭 = 논리 `$HOME` · `pwd -P` · 링크 단계마다 (3 단 링크도) · `getent passwd` 의 홈. 논리 셸 · 실제 경로 셸 어느 쪽에서 돌려도 같은 별칭을 가려요.
    옆에 글자가 이어지는 꼴 (`<홈>2` · `<홈>.bak`) 은 가리지 않아요 — 그건 누출 검사가 잡아 멈춰요.
    **누출 검사**: 홈 별칭 · 계정 이름 (`$USER` · `id -un` · 대소문자 무시 · 밑줄 `_` 도 경계라 `torchinductor_<계정>` 도 · 파일 이름도) · 호스트 이름 (`hostname` · `hostname -s`) · IP (`hostname -I` 의 주소 · IPv4 꼴 전부) 가 하나라도 있으면 멈춰요 (종류 · 파일 이름만 찍고 값은 안 찍어요).
    실행기 파일 이름 `run_gb_theta_uma_kgy.sh` 만 허용 목록이라 지워 놓고 봐요. 검사 도구 자체가 오류 (종료 2) 면 '없음' 으로 안 읽고 멈춰요 → `RAW_SHA256SUMS`.
  - ④ 사본을 목적 폴더로 → `git add -f` (전역 gitignore 의 `*.log` 같은 규칙이 기록을 조용히 빼지 않게 · GL R16) → **올린 목록 = 사본 목록** · 올린 봉인 = S1 · 올린 `progress.txt` 가 S1 →
    커밋 (이름 `gbthv1` — 작성자 · 커미터 둘 다) → 커밋의 파일 목록 · 바이트 = 사본 · 이름 · 메시지 대조 →
    마지막 줄 = 받기 · 그 위로 올리기 (`rebase` — 그새 메인 세션이 push 했을 때 · 같은 이름) · 커밋 이름 다시 대조 · `git push` (인증 줄 뒤에 다른 줄 없음).
  - 임시 폴더 (`mktemp -d`) 와 지우기 덫은 괄호 (서브셸) 안 첫 줄이에요 (GL R4) — 붙여 넣은 셸의 `TMP` 변수 · `EXIT` 덫을 건드리지 않고, 성공 · 멈춤 어느 쪽이든 임시 폴더가 안 남아요.
- 감시 화면이 `끝     RC=0 …` · `판정   V1 봉인 ✓` 인데 `tmux   gbthv1 있음 · … · 실행기 없음` 이면 (tmux 설정 remain-on-exit 로 빈 창이 남은 꼴) 정확한 이름으로만 닫고 회수해요: `tmux kill-session -t =gbthv1`.
- 커밋 이름은 `gbthv1` 표지예요 (`-c user.name · author.name · committer.name=gbthv1` + `env -u GIT_AUTHOR_NAME …`) — 공유 기계의 git 이름이 비어 있거나 남의 것이어도, 셸이 물려받은 `GIT_AUTHOR_*` · `GIT_COMMITTER_*` 가 있어도 막히거나 잘못 붙지 않게 (ibb 회수와 같은 꼴) · 본문에 공동 작성 줄 둘 (li2s kgy 블록과 같은 꼴).
- **계정 이름이 기계 별명과 같아서** 기록 어디에든 그 낱말이 남으면 ③ 이 멈춰요 — 실행기는 기계 · 계정 이름을 안 써요 (`node.txt` 첫 줄은 *"공유 RTX 3090 한 장"*). 멈추면 화면 (종류 · 파일 이름만) 을 보내 주세요.
- push 만 실패했으면 (인증 · 그새 원격이 움직임) 이 한 줄만 다시:
  `W=$HOME/work/wt_gbth; git -C "$W" fetch -q origin claude/friendly-meitner-lldvar && env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" -c user.name=gbthv1 -c user.email=gbthv1@localhost -c author.name=gbthv1 -c author.email=gbthv1@localhost -c committer.name=gbthv1 -c committer.email=gbthv1@localhost rebase -q FETCH_HEAD && [ "$(git -C "$W" log -1 --format='%an|%ae|%cn|%ce')" = "gbthv1|gbthv1@localhost|gbthv1|gbthv1@localhost" ] && git -C "$W" push origin HEAD:refs/heads/claude/friendly-meitner-lldvar`

```bash
set +H
# 검사용 · run 아님 (θ V1 kgy 런이 끝난 뒤 — 봉인 · 실행 기록을 저장소로 · 홈 경로 가림 · claude/friendly-meitner-lldvar 커밋 · push)
B=claude/friendly-meitner-lldvar; W=$HOME/work/wt_gbth; GI=(-c user.name=gbthv1 -c user.email=gbthv1@localhost -c author.name=gbthv1 -c author.email=gbthv1@localhost -c committer.name=gbthv1 -c committer.email=gbthv1@localhost)
# ⟪핀 · 회수⟫ theta_v1_kgy_pins.py --write 가 쓴다 — 손으로 고치지 않는다
PIN_IN='adbcd1dd95dcb63e21a7be34ac1bfaddfb091a54e4239ec015c2e871ddd3c1f4  manifest.json
f67ae6e23c71dd9f70883bc3067fc4d9ef685f800a86afc54e165cec5c2c1873  SHA256SUMS
9f06fe206818a32880b570bfbb50f2c3aea5dc005df01582ecf65ab8dd9a9afc  01_d00p00.in
f06afb0baa83828f1faddbf1308f115b8308bad280d3485eb845450d777e981f  02_d00p25.in
1f41842bcd877ea76bbad990c52d8b0daa7c87f7f42f306a7f87588d969f0915  03_d00p50.in
9e2c84189ab915dd8720b7d4d94c068ad686783dce2caafb9cbe210c84a22319  04_d00p75.in
cdfe0c033902140c2251234839ca7b3da86af77146098fa4a693828da41a9bd6  05_d01p00.in
21ecf4daee70532049888c591d29cd8d0587d6876ee3ca367236ac2cccb472d4  06_d01p25.in
1bc6ed9fb1d0755ba14d611e9ec07acdc4c7cfcb34123582836e605c87f0e4e9  07_d01p50.in
3f5b46501e263109c1082060a6adc46d76109bf3ac09ac074d625e5197a328f1  08_d02p00.in
d03a3939ae74a50d1ef88916ad1456cf81eda64ec6457395aa06cf05a9d499fa  09_d02p50.in
fb47ad74c752a39867608bafa3aa31c15c17266383db067175306e24f2c52fc4  10_d03p00.in
e03920ae584557edee2729187b81cb0b96fac65b1d0b4a110d8023733f7daf43  11_d04p00.in
a48da9b59fd87edb4d40f4db41e8759e474decdf5fe38a1bf53b8a063ca0d9b2  12_d05p00.in
443624fded679747cecffbc67a330b51bace9bee781d7448cf379e575f13ed9d  13_d06p00.in
52d325ae15c4966f36b20ab874badf81a4f55308137612940380c4f1b93e3aef  14_d08p00.in
aa331a76198affd406873081e82e8744a6de265f143d9bcfc771214162f4f19e  15_d10p00.in
578bc44135e18a0b1ac1a47217d4ec2f6a1ff13008cfdfd657c2c4f714f66287  16_kp_d00p00.in
fc5ad84c2e45a7c4e20ed531055678dc6b224cf26aa8ff077798507ed14eea7e  17_kp_d10p00.in'
DRV_SHA=7f41224640d61210b42386f1eb996c398637207ee85476baa444f766ef8ae5fa
RUN_SHA=5d9118a4e0a85b2cb8301ff66f5e1fd50b4e442dc02cfbd7d2dcd2dc7514a06e
CK=07068e9c76702ca173d13155095f2117c1b327ec228557e64cd2709c777b824a
# ⟪핀 끝⟫
RX='# θV1-가림 (회수 블록 · GL R3) — red <원본 폴더> <사본 폴더> = 별칭 (HOME · pwd -P · 링크 단계마다 · getent 홈) 을 긴 순서로 글자 그대로 ~ 로 · scan <파일|폴더> = 별칭 · 계정 · 호스트 · IP 가 남았나 (0 없음 · 1 남음 · 2 오류)
import os, re, sys
def hops(p):
    out = []
    p = os.path.normpath(p)
    for _ in range(64):
        out.append(p)
        parts = p.split("/")
        for i in range(2, len(parts) + 1):
            q = "/".join(parts[:i])
            if os.path.islink(q):
                p = os.path.normpath(os.path.join(os.path.dirname(q), os.readlink(q), *parts[i:]))
                break
        else:
            break
    return out + [os.path.realpath(p)]
def rd(f):
    with open(f, "rb") as fh:
        return fh.read().decode("utf-8", "surrogateescape")
def main(mode, home, hp, gh, names, hosts, ips, path, dst=None):
    al = set()
    for x in (home, hp, gh):
        if not x.startswith("/") or os.path.normpath(x) == "/":
            print("⛔ 홈 경로를 못 읽었다 (HOME · pwd -P · getent passwd)"); return 2
        al.update(hops(x))
    al = sorted(al, key=len, reverse=True)
    if not names.split() or not hosts.split():
        print("⛔ 계정 · 호스트 이름을 못 읽었다"); return 2
    if mode == "red":
        rx = re.compile("|".join("(?<![A-Za-z0-9._/-])" + re.escape(a) + "(?![A-Za-z0-9._-])" for a in al))
        for f in sorted(os.listdir(path)):
            with open(os.path.join(dst, f), "xb") as fh:
                fh.write(rx.sub("~", rd(os.path.join(path, f))).encode("utf-8", "surrogateescape"))
        return 0
    if mode != "scan":
        return 2
    wd = lambda w: re.compile("(?<![A-Za-z0-9])" + re.escape(w) + "(?![A-Za-z0-9])", re.I)
    nm = [wd(w) for w in set(names.split())]
    hs = [wd(w) for w in set(hosts.split())]
    ip = [re.compile("(?<![0-9A-Fa-f:.])" + re.escape(w) + "(?![0-9A-Fa-f:])") for w in set(ips.split())]
    v4 = re.compile(r"(?<![0-9])(?<![0-9]\.)(?:(?:25[0-5]|2[0-4][0-9]|1?[0-9]?[0-9])\.){3}(?:25[0-5]|2[0-4][0-9]|1?[0-9]?[0-9])(?![0-9])(?!\.[0-9])")
    fs = [path] if os.path.isfile(path) else [os.path.join(path, f) for f in sorted(os.listdir(path))]
    hit = {}
    for f in fs:
        b = os.path.basename(f)
        for s in (rd(f), b):
            t = s.replace("run_gb_theta_uma_kgy.sh", " ")
            for k, bad in (("홈 경로", any(a in s for a in al)), ("계정 이름", any(r.search(t) for r in nm)),
                           ("호스트 이름", any(r.search(t) for r in hs)), ("IP 주소", any(r.search(t) for r in ip) or v4.search(t))):
                if bad:
                    hit.setdefault(k, set()).add(b)
    for k in ("홈 경로", "계정 이름", "호스트 이름", "IP 주소"):
        if k in hit:
            print("⛔ %s 남음 (%s)" % (k, " ".join(sorted(hit[k]))))
    return 1 if hit else 0
try:
    sys.exit(main(*sys.argv[1:]))
except Exception as e:
    print("⛔ 가림 · 누출 검사 오류 (%s)" % type(e).__name__); sys.exit(2)'
{ ( TD=$(mktemp -d) && readonly TD && trap 'rm -rf -- "$TD"' EXIT && mkdir "$TD/raw" "$TD/raw/seal" "$TD/raw/log" "$TD/out" \
 && echo "== ① V1 런 끝 확인 — 봉인된 gbthv1 폴더 하나 · tmux · 실행기 없음 · 사본 한 번 (이 뒤 검사 · 가림 · 커밋은 사본만) · RC=0 · 봉인 = 옆 .sha256 = progress · 입력 · 드라이버 · 실행기 · 체크포인트 = 핀 · 봉인 안 경로" \
 && { ls -d "$HOME"/work/runs/gbthv1_*/out/v1_uma_energies.json 2>/dev/null | grep -c . | grep -qx 1 || { echo "⛔ 봉인된 gbthv1 폴더가 하나가 아니다 (0 = 아직이거나 멈춤 — 감시 화면의 판정 · ⚠ 줄을 보내 주세요 · 2 이상 = 봉인이 둘)"; false; }; } \
 && JD=$(dirname "$(dirname "$(ls -d "$HOME"/work/runs/gbthv1_*/out/v1_uma_energies.json)")") && ID=${JD##*/gbthv1_} \
 && { [[ "$ID" =~ ^[0-9]{8}_[0-9]{6}$ ]] || { echo "⛔ 런 ID 를 못 읽었다"; false; }; } && echo "  런 $ID · ~/work/runs/gbthv1_$ID" \
 && { ! tmux has-session -t =gbthv1 2>/dev/null || { echo "⛔ tmux gbthv1 이 아직 있다 — 끝난 뒤 다시"; false; }; } \
 && { P=$(head -1 "$JD/run.pid" 2>/dev/null); A=$(tr '\0' '\n' 2>/dev/null < "/proc/${P:-0}/cmdline"); ! { [ -n "$P" ] && kill -0 "$P" 2>/dev/null && grep -qx -- --run <<< "$A" && grep -qxF "$ID" <<< "$A"; } || { echo "⛔ 실행기 (PID $P) 가 아직 돈다 — 끝난 뒤 다시"; false; }; } \
 && { [ ! -e "$JD/STOPPED.txt" ] || { echo "⛔ STOPPED.txt 가 있다 — 회수하지 않는다 (감시 화면을 보내 주세요)"; false; }; } \
 && for f in out/v1_uma_energies.json out/v1_uma_energies.json.sha256 done.txt node.txt gates.txt chain.log run.log preflight.log out/progress.txt gpumem.csv gpu_ours.csv out/progress.json; do
      case $f in out/v1_uma_energies.json*) d=seal;; *) d=log;; esac
      if [ -L "$JD/$f" ]; then echo "⛔ 기록이 링크다: $f — 회수하지 않는다"; exit 1
      elif [ -f "$JD/$f" ]; then cp -- "$JD/$f" "$TD/raw/$d/${f#out/}" || exit 1
      else case $f in gpumem.csv|gpu_ours.csv|out/progress.json) ;; *) echo "⛔ 파일 없음: $f"; exit 1;; esac; fi
    done \
 && echo "  사본 $(find "$TD/raw" -type f | wc -l) 파일 — 이 뒤 검사 · 가림 · 커밋은 이 사본만" \
 && { grep -q '^RC=0 ' "$TD/raw/log/done.txt" || { echo "⛔ done.txt 가 RC=0 이 아니다"; false; }; } \
 && S1=$(sha256sum < "$TD/raw/seal/v1_uma_energies.json" | cut -c1-64) \
 && { [ "$(cat "$TD/raw/seal/v1_uma_energies.json.sha256")" = "$S1  v1_uma_energies.json" ] || { echo "⛔ 봉인 sha256 ≠ 옆 .sha256"; false; }; } \
 && { grep -qx "sealed_sha256=$S1" "$TD/raw/log/progress.txt" && grep -qx 'verdict=봉인 끝' "$TD/raw/log/progress.txt" || { echo "⛔ progress.txt 가 이 봉인을 가리키지 않는다"; false; }; } \
 && { ( cd "$JD/in" && printf '%s\n' "$PIN_IN" | sha256sum -c --quiet - ) || { echo "⛔ 런의 입력 사본 ≠ 핀"; false; }; } \
 && { grep -qF " · 드라이버 sha256 $DRV_SHA" "$TD/raw/log/node.txt" && grep -qx "실행기 sha256 $RUN_SHA" "$TD/raw/log/node.txt" && grep -q '^MODE=v1-run ' "$TD/raw/log/node.txt" && grep -qF "\"driver_sha256\": \"$DRV_SHA\"" "$TD/raw/seal/v1_uma_energies.json" || { echo "⛔ node.txt · 봉인의 드라이버 · 실행기 sha256 (또는 MODE) 이 핀과 다르다"; false; }; } \
 && { grep -qF "\"checkpoint_sha256\": \"$CK\"" "$TD/raw/seal/v1_uma_energies.json" || { echo "⛔ 봉인의 체크포인트 sha256 ≠ 원장 ${CK:0:16}… — 회수하지 않는다 (이 화면을 보내 주세요)"; false; }; } \
 && HP=$(cd "$HOME" && pwd -P) && GH=$(getent passwd "$(id -un)" | cut -d: -f6) && HN=$(hostname 2>/dev/null || uname -n) && HS=$(hostname -s 2>/dev/null || true) && IPS=$(hostname -I 2>/dev/null || true) \
 && PV=("$HOME" "$HP" "$GH" "$USER $(id -un)" "$HN $HS" "$IPS") \
 && { python3 -I -c "$RX" scan "${PV[@]}" "$TD/raw/seal/v1_uma_energies.json" || { [ $? = 1 ] && echo "⛔ 봉인 안에 홈 경로 · 계정 · 호스트 · IP 가 있다 — 봉인은 고치지 않는다 (sha256 이 바뀐다) · 커밋 안 함 · 이 화면을 보내 주세요"; false; }; } \
 && echo "  ✓ 봉인 sha256 ${S1:0:16}… · RC=0 · 입력 · 드라이버 · 실행기 · 체크포인트 = 핀 · 봉인 안 홈 경로 · 계정 · 호스트 · IP 없음" \
 && echo "== ② worktree ~/work/wt_gbth (진짜 worktree · 깨끗함) · $B 끝으로 · 목적 폴더 없음" \
 && DST=db/raw/dem_req03_gb_theta_v1_kgy_$ID \
 && { { TW=$(git -C "$W" rev-parse --show-toplevel 2>/dev/null) && [ "$TW" = "$(cd "$W" && pwd -P)" ] && ST=$(git -C "$W" status --porcelain 2>/dev/null) && [ -z "$ST" ]; } || { echo "⛔ ~/work/wt_gbth 가 없거나 (git worktree 아님) 커밋 안 된 변경이 있다"; false; }; } \
 && git -C "$W" fetch -q origin "$B" && git -C "$W" checkout -q --detach FETCH_HEAD \
 && { [ ! -e "$W/$DST" ] || { echo "⛔ $DST 가 이미 있다 — 덮지 않는다"; false; }; } \
 && echo "== ③ 가림 — 봉인 · 옆 .sha256 은 바이트 그대로 (사본 = S1) · 실행 기록은 홈 별칭 (HOME · pwd -P · 링크 단계 · getent 홈) 을 ~ 로 · 누출 검사 (홈 경로 · 계정 · 호스트 · IP) · RAW_SHA256SUMS" \
 && cp -- "$TD/raw/seal/v1_uma_energies.json" "$TD/raw/seal/v1_uma_energies.json.sha256" "$TD/out/" \
 && { [ "$(sha256sum < "$TD/out/v1_uma_energies.json" | cut -c1-64)" = "$S1" ] && [ "$(cat "$TD/out/v1_uma_energies.json.sha256")" = "$S1  v1_uma_energies.json" ] || { echo "⛔ 봉인 사본 sha256 ≠ S1"; false; }; } \
 && python3 -I -c "$RX" red "${PV[@]}" "$TD/raw/log" "$TD/out" \
 && { grep -qx "sealed_sha256=$S1" "$TD/out/progress.txt" && grep -qx 'verdict=봉인 끝' "$TD/out/progress.txt" || { echo "⛔ 가린 progress.txt 가 이 봉인을 가리키지 않는다"; false; }; } \
 && { python3 -I -c "$RX" scan "${PV[@]}" "$TD/out" || { [ $? = 1 ] && echo "⛔ 가린 뒤에도 남았다 — 커밋 안 함 (이 화면을 보내 주세요)"; false; }; } \
 && ( cd "$TD/out" && find . -maxdepth 1 -type f ! -name RAW_SHA256SUMS -printf '%f\n' | LC_ALL=C sort | xargs sha256sum > RAW_SHA256SUMS && sha256sum -c --quiet RAW_SHA256SUMS ) \
 && echo "  ✓ $(ls "$TD/out" | wc -l) 파일 · 가림 · 누출 0 · RAW_SHA256SUMS" \
 && echo "== ④ 커밋 ($B) — 올린 목록 = 사본 · 올린 봉인 · progress = S1 · 커밋 바이트 = 사본 · 이름 gbthv1 — 그 뒤 git push (인증을 물으면 입력 · 이 줄 뒤엔 아무 줄도 없음)" \
 && mkdir -p "$W/$DST" && cp -- "$TD"/out/* "$W/$DST/" \
 && git -C "$W" add -f -- "$DST" \
 && L=$(ls "$TD/out" | LC_ALL=C sort | sed "s|^|$DST/|") \
 && { [ "$(git -C "$W" diff --cached --name-only | LC_ALL=C sort)" = "$L" ] || { echo "⛔ 올린 목록 ≠ 사본 목록 (gitignore 등) — 커밋 안 함"; false; }; } \
 && { [ "$(git -C "$W" cat-file blob ":$DST/v1_uma_energies.json" | sha256sum | cut -c1-64)" = "$S1" ] && git -C "$W" cat-file blob ":$DST/progress.txt" | grep -qx "sealed_sha256=$S1" || { echo "⛔ 올린 봉인 · progress 가 S1 이 아니다 — 커밋 안 함"; false; }; } \
 && M1="DEM 03 theta V1 (kgy RTX 3090): UMA single-point seal and run records (run $ID, home path redacted)" \
 && env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" "${GI[@]}" commit -q -m "$M1" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01QtbBQvJTvwH5CtkzA6CTzs" \
 && { [ "$(git -C "$W" diff-tree --no-commit-id --name-only -r HEAD | LC_ALL=C sort)" = "$L" ] && ( for f in "$TD"/out/*; do [ "$(git -C "$W" rev-parse "HEAD:$DST/${f##*/}")" = "$(git -C "$W" hash-object --no-filters -- "$f")" ] || exit 1; done ) || { echo "⛔ 커밋의 파일 · 바이트가 사본과 다르다 — push 안 함 (커밋은 worktree 에 남음 · 이 화면을 보내 주세요)"; false; }; } \
 && { [ "$(git -C "$W" log -1 --format='%an|%ae|%cn|%ce')" = "gbthv1|gbthv1@localhost|gbthv1|gbthv1@localhost" ] && [ "$(git -C "$W" log -1 --format=%B | head -1)" = "$M1" ] && [ "$(git -C "$W" log -1 --format=%B | grep -c .)" = 3 ] || { echo "⛔ 커밋 이름 · 메시지가 gbthv1 · 정한 글이 아니다 — push 안 함 (커밋은 worktree 에 남음 · 이 화면을 보내 주세요)"; false; }; } \
 && git --no-pager -C "$W" log -1 --stat --oneline
) || { echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (push 안 함)"; false; }; } && git -C "$W" fetch -q origin "$B" && env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" "${GI[@]}" rebase -q FETCH_HEAD && { [ "$(git -C "$W" log -1 --format='%an|%ae|%cn|%ce')" = "gbthv1|gbthv1@localhost|gbthv1|gbthv1@localhost" ] || { echo "⛔ rebase 뒤 커밋 이름이 gbthv1 이 아니다 — push 안 함"; false; }; } && git -C "$W" push origin HEAD:refs/heads/$B
```

## 5. 판정 블록 (클라우드 · 메인 세션 · 사용자 붙여넣기 아님)

순서 (카드 §9 ③ · ibb 블록과 같아요):

1. 메인 세션이 회수 커밋을 받아요 (`git pull`).
2. 봉인 sha256 (`db/raw/dem_req03_gb_theta_v1_kgy_<ID>/v1_uma_energies.json.sha256` 첫 칸) 을 `kb/open_items.md` 와 카드에 **먼저** 적고 커밋해요. 이 문서를 쓴 에이전트는 두 파일을 고칠 수 없어서 (지시 범위) 메인 세션 몫이에요.
3. 아래 블록을 저장소 뿌리에서 돌려요 — 앞에 `ID=<런 ID>; SHA=<적은 64 자>;`. ① 이 봉인의 체크포인트 sha256 을 원장과 다시 맞대고, ② 가 HEAD 의 open_items · 카드에서 그 sha256 을 못 찾으면 판정하지 않아요.
4. 판정 한 줄 (통과 / 못 넘음) 을 open_items · 카드에 적어요. 못 넘음이면 카드 §6 (θ 길 닫기) · 값 (|Δ| · RMSE) 은 게이트 표 JSON 에만 둬요.

**클라우드에서 돌아요.** `v1-judge` 는 numpy · ase 만 써요 — torch · fairchem · GPU 가 필요 없고, 체크포인트 파일도 열지 않고 봉인에 적힌 sha256 · 결박 기록만 대조해요.
기준 파일은 저장소에 있어요 — 1 단계 정본 `db/raw/dem_req03_gb_sep_010_398866` · DFT 결과 기록 `db/properties/dem_req03_gb_separation_010_result_2026_12_08.json` · 점 CSV.
게이트 표는 `db/raw/dem_req03_gb_theta_v1_kgy_<ID>_judge_<날짜>/` (`v1_gates.json` · `v1_judge.log` · `SHA256SUMS`) 에 써요. 거부 (2) · 판정 못 함 (3) 이면 까닭을 찍고 그 폴더를 지워요.

```bash
set +H
# 클라우드 (메인 세션) · 사용자 붙여넣기 아님 — kgy 회수 커밋을 받고, 봉인 sha256 을 kb/open_items.md · 카드에 먼저 적어 커밋한 뒤 (카드 §9 ③) · 저장소 뿌리에서 ID · SHA 를 주고
ID=${ID:?런 ID (YYYYmmdd_HHMMSS)}; SHA=${SHA:?open_items · 카드에 적은 봉인 sha256 64 자}; D=db/raw/dem_req03_gb_theta_v1_kgy_$ID; CARD=db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json; LEDGER=db/properties/uma_checkpoint_provenance_2026_09_13.json; O=${D}_judge_$(TZ=Asia/Seoul date +%Y_%m_%d)
( echo "== ① 회수물 대조 — RAW_SHA256SUMS · 봉인 sha256 = 옆 .sha256 = 적은 값 · 봉인의 체크포인트 sha256 = 원장" \
 && { [[ "$ID" =~ ^[0-9]{8}_[0-9]{6}$ ]] && [[ "$SHA" =~ ^[0-9a-f]{64}$ ]] || { echo "⛔ ID 가 YYYYmmdd_HHMMSS 가 아니거나 SHA 가 64 자 sha256 이 아니다"; false; }; } \
 && ( cd "$D" && sha256sum -c --quiet RAW_SHA256SUMS ) \
 && { [ "$(sha256sum < "$D/v1_uma_energies.json" | cut -c1-64)" = "$SHA" ] && [ "$(cat "$D/v1_uma_energies.json.sha256")" = "$SHA  v1_uma_energies.json" ] || { echo "⛔ 봉인 sha256 이 적은 값 · 옆 .sha256 과 다르다"; false; }; } \
 && CK=$(python3 -I -c 'import json, sys; print(json.load(open(sys.argv[1], encoding="utf-8"))["기준_체크포인트"]["sha256"])' "$LEDGER") \
 && { [[ "$CK" =~ ^[0-9a-f]{64}$ ]] && grep -qF "\"checkpoint_sha256\": \"$CK\"" "$D/v1_uma_energies.json" || { echo "⛔ 봉인의 체크포인트 sha256 ≠ 원장 기준_체크포인트"; false; }; } \
 && echo "== ② 기록 먼저 (카드 §9 ③) — 이 sha256 이 HEAD 의 kb/open_items.md 와 카드에 있다 · 게이트 표 폴더 없음" \
 && { git grep -qF "$SHA" HEAD -- kb/open_items.md && git grep -qF "$SHA" HEAD -- "$CARD" || { echo "⛔ sha256 이 커밋된 open_items · 카드에 없다 — 먼저 적고 커밋한 뒤 판정한다"; false; }; } \
 && { [ ! -e "$O" ] || { echo "⛔ $O 가 이미 있다 — 덮지 않는다"; false; }; } \
 && echo "== ③ v1-judge — 화면은 통과 / 못 넘음만 · |Δ| · RMSE 는 게이트 표 JSON 에만" \
 && mkdir "$O" \
 && { python3 -I tools/wad/gb_theta_uma.py v1-judge --sealed "$D/v1_uma_energies.json" --sha256 "$SHA" --json "$O/v1_gates.json" > "$O/v1_judge.log" 2>&1; JR=$?; cat "$O/v1_judge.log"
      case $JR in 0|1) echo "  v1-judge 종료 $JR (0 통과 · 1 못 넘음)";; *) rm -r "$O"; echo "⛔ v1-judge 종료 $JR (2 거부 · 3 판정 못 함 — 게이트 표 없음 · 폴더 지움)"; false;; esac; } \
 && { [ -s "$O/v1_gates.json" ] || { rm -r "$O"; echo "⛔ 게이트 표 (v1_gates.json) 가 없다 — 폴더 지움"; false; }; } \
 && ( cd "$O" && sha256sum v1_gates.json v1_judge.log > SHA256SUMS ) \
 && echo "✅ 판정 끝 — $O (위 한 줄을 open_items · 카드에 적는다 · 못 넘음이면 카드 §6 · 값은 v1_gates.json 에만)" \
) || { echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (게이트 표를 안 남겼다)"; false; }
```

## 6. 핀 — 생성기 한 곳에서

핀 (블록의 `PIN_IN` · `PIN_CODE` · `DRV_SHA` · `RUN_SHA` · `CK` 와 아래 표) 은 손으로 안 써요. `tools/wad/theta_v1_kgy_pins.py` 가 지금 저장소 파일에서 다시 내요:

- `python3 tools/wad/theta_v1_kgy_pins.py --check` — 0 신선 · 1 낡음 · 2 거부. `--write` — 세 자리 (`# ⟪핀 · 제출⟫` · `# ⟪핀 · 회수⟫` · 핀표) 를 다시 써요. `--selftest` — 음성 포함.
- 다시 내기 전에 맞대는 것 (어긋나면 안 써요): 드라이버 `STAGE1_MANIFEST_SHA256` · `STAGE1_SUMS_SHA256` = 지금 입력 · SHA256SUMS 줄 = `.in` 17 · 실행기 `CK` · `CK_BYTES` = 원장 · 실행기 판 다섯 = 결정 ⑤ 문장 · 그 결정 active.
- 코드 핀 = 실행기 + 드라이버 + 드라이버가 **모듈 머리에서** 가져오는 tools/wad 모듈의 닫힘 (AST). 함수 안 가져오기는 이름만 표에 적어요 (V1 길에서 안 불려요 — 사람이 본 것).
- **결박 고침 (relax_uma_d3.py) 이 들어오면** `--write` 로 다시 내고 문서와 같이 커밋해요 — 그 줄이 *'새 핀 (GK 뒤 바뀜 · GK …)'* 으로 바뀌어요. 안 다시 내면 블록 ③ 이 멈춰요 (안전한 쪽).

<!-- 핀표 시작 (theta_v1_kgy_pins.py --write 가 쓴다 — 손으로 고치지 않는다) -->
| 핀 | sha256 (앞 16) | 분류 |
|---|---|---|
| `tools/wad/run_gb_theta_uma_kgy.sh` | `5d9118a4e0a85b2c…` | 새 파일 (GK 뒤 생김 · kgy 실행기) |
| `tools/wad/gb_theta_uma.py` | `7f41224640d61210…` | 새 핀 (GK 뒤 바뀜 · GK `b7230a7bccc92cbb…`) |
| `tools/wad/gb_csl_bicrystal.py` | `0977c51d98bb7858…` | GK 그대로 |
| `tools/wad/gb_rigid_separation.py` | `472621e6d43b3abb…` | GK 목록 밖 (지금 저장소 값) |
| `tools/wad/relax_uma_d3.py` | `cad9235689432372…` | 새 핀 (GK 뒤 바뀜 · GK `f78340899915846d…`) |
| `tools/wad/se_sym_slab.py` | `bff4e0d423950593…` | GK 목록 밖 (지금 저장소 값) |
| `db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/manifest.json` | `adbcd1dd95dcb63e…` | 드라이버 상수 STAGE1_MANIFEST_SHA256 = 지금 |
| `db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/SHA256SUMS` | `f67ae6e23c71dd9f…` | GK 그대로 · 드라이버 상수 STAGE1_SUMS_SHA256 = 지금 |
| 입력 .in 17 개 (`01_d00p00.in` … `17_kp_d10p00.in`) | SHA256SUMS 줄 | SHA256SUMS 줄 = 파일 (이름 · sha256) |
| 체크포인트 uma-s-1p1.pt | `07068e9c76702ca1…` | 원장 기준_체크포인트 (1,173,759,575 B) = 실행기 CK = 결정 ⑤ |
| 판 (실행기 WANT_*) | python 3.11.15 · torch 2.8.0 · fairchem-core 2.21.0 · ase 3.29.0 · numpy 2.4.6 | 결정 ⑤ 문장과 같다 |
| 함수 안 가져오기 (핀 밖) | `build_aprime_interfaces` (relax_uma_d3._selftest, relax_uma_d3.collect) · `gb_relax_parent_proofs` (gb_rigid_separation._parent_proof_call) | 모듈 머리에서 안 불린다 |
<!-- 핀표 끝 -->

## 7. 시험 — `tools/wad/test_theta_v1_kgy_block.sh` (가짜 HOME)

시험이 블록 글을 이 문서 §2 · §4 · §5 의 첫 `bash` 울타리에서 그대로 읽어요 (고치지 않아요). `bash tools/wad/test_theta_v1_kgy_block.sh` · `--mutate` (`MUT_ONLY="block runner gen"` 으로 나눠 돌려요).
다른 θ V1 시험 (실행기 `--selftest` 등) 과 동시에 돌리지 않아요 — 사본 검사가 기계의 프로세스 표를 같이 봐요.

| 묶음 | 결과 (12-16 · GL 고침 판) | 무엇 |
|---|---|---|
| 블록 시험 | 170/170 | 구조 18 · 제출 k01–k42 · 끝-끝 e01–e04 (제출 → 가짜 tmux 안 실제 실행기 (LJ · CPU) → 감시 두 장 → 회수 → 진짜 `v1-judge` 의 거부까지) · 회수 f01–f45b · 판정 j01–j12 · 회수 가림 도구 x01 |
| 고치기 전 빨간불 | 131/170 | 같은 시험을 고치기 전 §2 · §4 (핀만 새 값) 에 — 실패 39 = 새 음성 사례 · 구조 둘 (회수 꼴 · 제출 둘째 줄) |
| 블록 변이 | 112/112 빨강 | 제출 26 · 회수 71 · 판정 15 — 검사를 한 자리씩 끄거나 넓혀 그 사례가 빨개지는지 |
| 실행기 변이 | 75/75 빨강 | `run_gb_theta_uma_kgy.sh` 의 문턱 · 검사 · 실행 길을 한 자리씩 → `FAILFAST=1 --selftest` |
| 생성기 변이 | 18/18 빨강 | `theta_v1_kgy_pins.py` 의 대조 · 표지 · 분류를 한 자리씩 → `--selftest` |
| 자체 시험 | 실행기 83/83 · 생성기 31/31 · 감시 173/173 (변이 39/39 빨강) | 셋 다 음성 포함 |
| 핀한 코드 | `relax_uma_d3.py` 264/264 (torch 없는 python) · 266/266 (fairchem 2.21.0 CPU env) · 변이 68/68 빨강 (그중 27 은 실제 로더 사례도 빨강) · 실제 로더 사례 27/27 · `gb_theta_uma.py` 380/380 · 변이 전수 196/204 빨강 (새 m191–m204 14/14 · 초록 8 = 고치기 전부터 있던 m67 · m68 · m107 · m113 · m114 · m116 · m117 · m118 — V3b · sweep · relax_job 검사 · 이번 고침과 무관) | GL R6 · R11–R14 · agy B-P3-1/2 |
| 은퇴 ibb 시험 | 93/93 · 변이 61/61 빨강 | 아래 |

- 짚은 음성: 판 fairchem 2.21.1 (k15) · torch 2.8.1 (k16) · python · numpy · ase (k17–k19) · 체크포인트 sha256 (k23) · 둘 (k24) · 없음 · 크기 · 홈 밖 · 깨진 링크 (k25–k28) ·
  GPU 바쁨 (합계 k29 · 프로세스 k30 · 메모리 모름 k31 · 두 장 k32 · 실행기 검사 때 e03 · 드라이버 직전 e04) · 핀 다름 (입력 k05 · k06 · 실행기 k07 · 모듈 k08) ·
  `~/lldvar` 없음 · 그냥 폴더 (k09 · k10 · 홈이 git 저장소일 때 k10c) · 두 번째 사본 (tmux k11 · 봉인된 폴더 k12 · 끝나지 않은 폴더 k13 · `done.txt` 가 빈 폴더 k13b · 드라이버 k35 · 실행기 k36) ·
  홈이 링크 (k37 · e02 · 회수 f16 · f17 · f28 — 실제 경로 · 계정 이름이 화면 · 커밋에 안 남아요) · CPU 결박 탐침 (부른 꼴 k01 · 거부 k41 · `weights_match` 가 False k42).
- 회수 블록 (GL R2 · R3 · R4 · R16 · agy C-P3-4) — ① 사본 한 번: 필수 기록 없음 f26 · 기록이 링크 f45 · f45b · 받는 동안 원본을 서로 맞춘 다른 짝으로 바꿔도 검사한 사본을 올림 f30 ·
  ③ 누출: 밑줄로 붙은 계정 · 대문자 f32 · 셸에 `USER` 없음 f32b · 호스트 짧은 이름 · FQDN f33 · IPv4 f34 · 이 기계 IPv6 f34b · 3 단 링크 가운데 단 f35 · 실제 경로 셸 f36 · 검사 도구 오류 (종료 2) f37 · f37b · `getent` 홈 없음 f37c · 허용 목록 밖 f39b · 홈 옆 이름 · 홈으로 끝나는 다른 경로 f44 · f44b ·
  ④ 커밋: 물려받은 `GIT_AUTHOR_*` · `GIT_COMMITTER_*` + rebase f38 · 이름 · 메시지가 다시 들어옴 f38b–f38f · 전역 gitignore 의 `*.log` · `*.txt` f40 · `git add` · commit 사이에 바뀐 파일 f41–f41e ·
  덫 · 임시 폴더 (셸의 EXIT 덫 · `TD` · `TMP` 를 안 건드림) f31 · f31b · 홈이 git 저장소일 때 f21b · 가림 도구 자체 (가림 · 누출 · 오류 종료 2) x01.
- 실행기 자체 시험의 새 음성: 결박 탐침 (거부 c37 · 줄 다름 c38 · 보조 파일 c41 · 종료 1 c46 · 홈에서 부름 c47 · 다른 검사가 막으면 안 부름 c44) · `~/work` 가 링크 c35 · nvidia-smi 가 멈춤 (한도 `SMI_T` · 고아 `sleep` 없음 r25 · r26) · 끊김 뒤 KILL (r23 · r24) · 고아 `sleep` (r22).
- 가짜 tmux 는 명령을 서버 환경 (다른 HOME · 짧은 PATH) 에서 돌려요 — 블록이 tmux 명령에 `HOME` · `PATH` 를 안 박으면 빨개져요 (변이 둘).
- 시험의 `PATH` (GL R20 · agy C-P2-3) — 블록 · 클라우드 · 감시를 부를 때 시험을 돌린 python 의 폴더를 `PATH` 에 넣어요 (venv 의 python3 가 떨어지지 않게). 구조 사례가 세 길에서 `command -v python3` 를 봐요 —
  고치기 전 꼴은 venv 를 앞에 둔 `PATH` 에서 빨개졌어요 (`/usr/local/bin/python3` ≠ venv) · 은퇴 ibb 시험도 같은 고침 · 같은 사례.
- **은퇴 ibb 시험** (`tools/wad/test_theta_v1_block.sh`): 결박 고침이 `relax_uma_d3.py` 를 바꾸면 그 블록의 핀 검사가 빨개질 자리였어요. 지우거나 끄지 않고 **'핀한 판으로 재생'** 으로 바꿨어요 —
  코드 여섯은 지금 파일이 핀과 같으면 그 파일, 다르면 핀 sha256 과 대조한 git blob 을 가짜 origin 에 넣어요 (blob 이 없는 얕은 클론이면 `exit 2` · `fetch --deepen`).
  은퇴 블록 문서는 남고 '그 블록이 자기가 핀한 코드로 돈다' 는 증명은 계속 뜻이 있어요 · 남의 고침으로 빨개지는 시험은 무시당해요 · 지우면 그 증명이 사라져요.
  시험 사본 (relax 한 줄 바꿈 · blob 있음) 에서 92/92 + 재생 표시, blob 없는 사본에서 `exit 2` 를 봤어요. GL 고침 뒤에는 `gb_theta_uma.py` · `relax_uma_d3.py` 둘 다 핀과 달라 재생으로 돌아요.

## 8. 확인 못 한 것 · 어긋남

확인 못 한 것:

- 진짜 kgy — tmux 서버가 이미 떠 있을 때 넘긴 `HOME` · `PATH` 로 실행기가 도는지 (시험은 서버 환경이 다른 가짜 tmux) · 진짜 UMA · GPU · 체크포인트 로드 · 걸리는 시간 (시험은 LJ · CPU) · 진짜 nvidia-smi 의 계산 프로세스 메모리 칸이 `[N/A]` 로 나오는지 (나오면 문턱이 멈춰요 — 안전한 쪽).
- 제출 ④ 의 CPU 결박 탐침 (실물 `make_calc_bound` 1 회) 이 kgy CPU 에서 몇 초 걸리는지 — 한도 600 초 · 시험은 가짜 python 이에요. 한도를 넘기면 멈추고 시작하지 않아요 (안전한 쪽).
- 회수 블록이 읽는 이름 셋이 kgy 에서 다 나오는지 — `getent passwd` 의 홈 (안 나오면 ① 에서 '홈 경로를 못 읽었다' 로 멈춰요) · `hostname -s` · `hostname -I` (안 되면 비워 두고 IPv4 꼴 검사만 남아요 — 그 기계의 IPv6 는 못 잡아요).
- kgy 의 git 판 · 전역 설정 — `author.name` · `committer.name` 설정 키는 git 2.22 부터예요 (옛 판이면 무시되고 `user.name=gbthv1` 로 가요 · 커밋 뒤 이름 대조가 봐요) · 전역 훅 (`core.hooksPath`) · 전역 gitignore 는 시험의 꼴 (commit-msg 훅 · `*.log` `*.txt` 무시) 만 봤어요.
- 거짓 멈춤 (안전한 쪽) — 기록에 홈 경로 바로 뒤 `.` · `-` 가 붙으면 (문장 끝 마침표 등) 옆 이름으로 보고 가리지 않아 누출 검사가 멈춰요 · 네 마디 판 번호 (숫자 넷을 점 셋으로 이은 꼴) · 루프백처럼 아무것도 드러내지 않는 주소 꼴 (예: 분산 초기화 로그) 도 IPv4 꼴로 잡혀 멈춰요. 멈추면 화면 (종류 · 파일 이름) 을 보고 정해요.
- 진짜 UMA 봉인 안 체크포인트 경로가 `~` 로 줄어드는지 (LJ 라 안 읽음) — 회수 블록 ① 의 '봉인 안 홈 경로 · 계정 · 호스트 · IP' 검사가 봐요.
- 진짜 UMA 봉인의 `v1-judge` 종료 0 / 1 — 가짜 LJ 봉인은 거부 (2) 까지만 봤어요.
- push 자격 증명 · kgy 의 홈이 링크인지 (실행기 ④ 가 봐요).
- 은퇴 ibb 시험의 재생은 핀 판 blob 이 그 클론에 있어야 돼요 — 없으면 시험이 `exit 2` 로 멈춰요 (초록으로 속이지 않아요).
- 판정 블록 시험 (j*) 은 게이트 표 폴더 이름을 KST 날짜로 정해요 — 시험이 KST 자정 (UTC 15:00) 을 넘어 돌면 j01 · j05 · j07 이 빨개져요 (12-16 한 번 봤어요 · 다시 돌리면 초록 · 블록 탓 아님).
- 변이로 빨간불을 못 낸 검사 — 앞 검사와 겹치는 뒷받침이라 남겨 뒀어요 (끄면 앞 검사가 먼저 막아요):
  제출 ③ `sha256sum -c SHA256SUMS` (`PIN_IN` 이 manifest · SHA256SUMS · `.in` 17 을 먼저 봐요) · 제출 ② `HEAD = $C` (바로 앞 `checkout --detach "$C"` 가 `&&` 로 걸려 있어요) ·
  제출 ⑤ `[ ! -e "$R" ]` (실행기 `--run` 이 같은 검사를 다시 해요) · 실행기 잠금 `.run.lock` (exit 5 — 동시에 두 번 띄우는 경합에서만 닿아요) ·
  회수 ③ 봉인 사본 sha256 재검사 (사본 폴더에서 바로 복사 · 그 폴더는 `mktemp` 개인 폴더) · `readonly TD` · 별칭 `pwd -P` (링크 단계 끝의 실제 경로와 같아요) · `hostname` FQDN (짧은 이름이 FQDN 앞자리로 잡아요) · 파일 이름 훑기 (기록 이름이 고정) · 별칭 긴 순서 (앞뒤 경계가 있어 순서가 결과를 안 바꿔요).

어긋남 (보고만):

1. 지시는 *"v1-run → v1-judge 를 tmux 안에서"* 였지만, ibb 실행기도 v1-judge 를 안 돌렸고 카드 §9 ③ (sha256 을 먼저 적은 뒤 판정) 때문에 판정은 회수 뒤 클라우드예요 (§5).
2. 감시 줄은 `$HOME/lldvar/tools/…` 가 아니라 받은 판의 worktree `$HOME/work/wt_gbth/tools/…` 예요 — `~/lldvar` 를 옮기지 않으려고 (li2s 선례 `~/work/wt_li2s_s0`).
3. 실행기는 판 탐침과 드라이버를 둘 다 `python -I` 로 돌려요 (ibb 실행기는 드라이버에 `-I` 없음) — 탐침이 본 패키지와 드라이버가 쓰는 패키지가 같게 (사용자 site · PYTHONPATH 무시).
4. 시작 뒤 GPU 경합은 막지 않아요 (5 초 표본만) — 단일점 몇 분이라 중간 정지 장치를 안 넣었어요.
5. 감시 스크립트는 핀하지 않았어요 (화면만 · 봉인에 안 닿음).

기록만 (GL 대조표 R23 · 고치지 않음 — 다 멈추는 쪽이거나 앞 검사가 막아요):

- `theta_v1_kgy_pins.py --check` 는 표지 안 핀만 대조해요 — 표지 밖 블록 줄을 손으로 바꾸면 못 잡아요 (agy C-P3-4). 블록 시험의 구조 사례 · 변이가 그 줄들을 봐요.
- §4 ① · §5 의 체크포인트 대조는 봉인 JSON 을 글자 (`"checkpoint_sha256": "<원장 값>"`) 로 찾아요 — JSON 을 펴서 칸을 짚지 않아요 (agy C-P3-4). 시작 전에는 실행기 ④ (캐시의 체크포인트 꼭 하나 · sha256 = 원장 · 결박 탐침) 가, 봉인 뒤에는 실행기가 JSON 을 펴서 (`calc.checkpoint_sha256` · `calc.checkpoint` = 원장 · 아니면 멈춤 4 · ① 이 `RC=0` 을 봐요) 보고, `v1-judge` 가 봉인 안 체크포인트 칸 셋이 서로 같은지 봐요.
- `relax_uma_d3.py` 의 멈추는 쪽 가장자리 셋 (`dataclasses.asdict` 가 추적 사전에서 TypeError · 섞인 꼴 이중 `torch.load` · `.pyc` 만 깔린 패키지 — agy B-P3-3) — 셋 다 거부로 끝나요 (거짓 통과 없음).
