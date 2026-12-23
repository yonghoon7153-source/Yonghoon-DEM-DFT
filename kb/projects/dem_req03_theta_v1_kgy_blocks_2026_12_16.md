---
title: "DEM 03 θ 카드 V1 단독 — kgy 블록 (제출 · 감시 · 회수) 과 클라우드 판정 · 2026-12-16"
date: 2026-12-16
updated: 2026-12-23
tags: [dem, w_ad, grain-boundary, theta, uma, kgy, block]
status: ✅ 끝난 문서 — V1 은 12-23 에 회수 · 판정이 끝났고 (통과) 블록과 핀은 그때 코드로 얼려 둔다. 앞 상태 = GV 회신 고침 판 (12-23 · Codex 12-22 '전송 안 됨' 의 P0-1 · P1-1 · P1-2 · P1-3 · P2 · P3 와 agy ⚑보조 12-23 의 P2-1 · P2-2 · P2-3 · P2-5 · P2-6 · P3-7 을 고침 · 가짜 HOME 시험 끝 · 붙일 줄은 본 세션이 낸다) — 회수 · push · 판정 블록 다 GV 회신 고침 판 (회수 검사 계약 · 사용자 12-22 — 글자 그대로 검사 + 정한 글자 · 이름 + 사람이 기록을 읽고 확인 여덟 글자 · 서식 풀이와 서식 목록은 뺌 · 가지 claude/friendly-meitner-lldvar) · 제출 블록 (§2) 은 얼림 · 핀 · 실행기 · CODE_SHA 그대로 · 지문 · 시험 §7 · V1 런 gbthv1_20261221_063048 (RC 0 · 15/15 · 봉인 · 값 안 봄) 은 §2 c382d2de11c1db4e 로 돌았다 · 앞 판 (GL – GU-C) 이력은 git 커밋 39c993af3 의 이 문서
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: multi-source-primary
---

# DEM 03 θ 카드 V1 단독 — kgy 블록과 클라우드 판정

⏳ **GV 회신 고침 판 (12-23)** — 앞 판을 두 곳이 돌려보내서 고쳤어요.
- Codex: 보내는 곳 확인과 보낸 뒤 다시 읽기 (P0-1), push 직전의 글자 그대로 검사 (P1-1), 기록을 끝까지 보여 줬을 때만 확인 글자 (P1-2), 판정 블록의 origin 끝 다시 보기 (P1-3).
- agy (⚑보조): 물려받은 git 설정 파일 (P2-1), 앞뒤에 글자가 바로 붙은 IPv6 (P2-2), 같은 키가 두 번인 JSON (P2-3), 판정이 회수 폴더의 파일 꼴 · 끝난 런의 기록을 안 봄 (P2-5), 서명 설정이 켜진 기계 (P2-6), 판정 표와 끝 코드가 어긋난 꼴 (P3-7).

회수 (§4) · push (§4-1) · 판정 (§5) 블록이 다 새 판이에요 (회수 검사 계약 = `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md` · 가짜 홈 시험 §7). 값을 채운 붙일 줄은 이 세션이 드려요.
111 · θ V1 의 기계 안 회수는 12-22 에 커밋 39c993af3 의 옛 블록으로 끝났어요. 그렇게 만든 로컬 회수 커밋도 새 push 블록이 그대로 올려요 (정한 글자 밖 글자가 있으면 멈춰요 · §7 p16).

트랙 = W_ad (DEM-DFT) · DEM 요청 03 갈래 A (θ UMA 길) · 1저자 = 사용자.
θ 개정 4 (`D-2026-12-15-dem-req03-gb-theta-uma-amend4-v1-kgy` · active) 가 V1 단독 (v1-run → v1-judge) 의 기계를 ibb 에서 kgy 로 옮겼어요.
결박 규칙 `D-2026-12-16-dem-req03-gb-theta-uma-weight-proof-rule` (active) ⑤ 의 판 다섯 · 체크포인트를 실행기가 그대로 걸어요.
ibb 판 블록 (`kb/projects/dem_req03_theta_v1_ibb_blocks_2026_12_15.md`) 은 은퇴했고, 이 문서는 그 꼴을 kgy (Slurm 없음 · 공유 RTX 3090 한 장 · tmux) 에 맞춘 거예요.
이 문서는 블록 넷 · 판정 기준 · 핀만 담아요. 허브 · `kb/open_items.md` · 카드 · 결정 원장은 안 고쳤어요 — 기록은 메인 세션 몫이에요.

## 0. 흐름 한눈에

| 차례 | 누가 · 어디서 | 하는 일 | 절 |
|---|---|---|---|
| ① 제출 | 사용자 · kgy | 사본 없음 (tmux `gbthv1` · 봉인된 · 끝나지 않은 폴더 — 무효 런 (이름 · 봉인 sha256 = `VOID`) 만 빼고) → worktree 받기 → 입력 · 코드 sha256 = 핀 → 실행기 검사 (판 다섯 · 체크포인트 · 홈 · GPU 문턱 · 도는 사본 · CPU 결박 탐침) → tmux 안에서 실행기 | §2 |
| ② 감시 | 사용자 · kgy | `watch -n 30` (값 없음 · 진행 · GPU · 봉인 ✓) | §3 |
| ③ 회수 | 사용자 · kgy | 봉인된 폴더 하나 (무효 런은 빼고 세고 회수 안 함) → 기록 사본 한 번 → 카드 `V1_기록_봉인` = 이 런 · 이 봉인 → 봉인 · 옆 `.sha256` 은 바이트 그대로 · 실행 기록은 홈 별칭만 `~` 로 → 계정 · 호스트 · IP 가 글자 그대로 남았으면 멈춤 → **로컬 커밋까지 · push 안 함** → 마지막 문 (정한 이름 · 글자) · 다이제스트 | §4 |
| ③-1 push | 사용자 · kgy | 앞에 §4 끝 줄의 `ID` · `DG` → 같은 마지막 문 → 같은 글자 그대로 검사 (파일 다) → 실행 기록 글을 다 보여 줌 → 읽고 **확인 여덟 글자** → origin 끝 · 카드 다시 대조 → 보내는 곳이 우리 GitHub 저장소 하나 → 그 회수 폴더 그대로 push (origin 이 앞섰으면 그 끝 위에 커밋 하나를 다시) → 원격 끝을 다시 읽어 확인 | §4-1 |
| ④ 기록 먼저 | 메인 세션 · 클라우드 | 봉인 sha256 을 `kb/open_items.md` · 카드 `V1_기록_봉인` 에 적고 커밋 (카드 §9 ③ — 12-21 V1 은 회수 전에 이미 적힘) | §5 |
| ⑤ 판정 | 메인 세션 · 클라우드 | `v1-judge` → 통과 / 못 넘음 한 줄 · 게이트 표 JSON | §5 |

- **GPU run 이에요 (CPU 계산 아님)** — UMA 단일점 15 개 (탐침 두 점은 주 점과 같은 기하라 좌표 대조만) · RTX 3090 한 장 · **≈ 5 분** (카드 §9 [3] *"몇 분"* · 모델 로드와 체크포인트 해시가 대부분) · 한도 2 시간 (ibb 블록과 같은 값). 아무 데도 제출하지 않아요 (Slurm 없음).
- **쓰는 곳**: θ 전용 worktree `~/work/wt_gbth` — 메인 `~/lldvar` 에서 받기 · `worktree add` 만 하고 `~/lldvar` 의 체크아웃 · 파일은 안 건드려요 (li2s 12-15 kgy 블록과 같은 꼴 · `~/lldvar` 는 다른 kgy 잡이 쓰는 판이라서).
  계산 폴더 `~/work/runs/gbthv1_<ID>` 는 실행기가 만들어요 (ID = 시작 시각 `YYYYmmdd_HHMMSS` · 블록 ⑤ 가 찍어요).
- **GPU 문턱** (개정 4 *"다른 계산 프로세스 · 합계 메모리"*): 보이는 장 1 · 이름에 3090 · 카드 합계 ≤ 8,000 MiB · 계산 프로세스마다 < 1,024 MiB · 메모리를 모르는 계산 프로세스가 있으면 멈춤 · **시작 직전에 한 번 더** 봐요.
  `nvidia-smi` 는 부를 때마다 20 초 한도 · 그래도 안 끝나면 5 초 뒤 KILL (`timeout -k` · GM P3).
  출력은 셸 변수로 옮기기 전에 임시 파일로 먼저 받아, 인쇄 가능한 ASCII · 줄바꿈 밖 바이트 (NUL · 탭 · CR · 제어 바이트) 가 하나라도 있으면 그 조회를 못 읽은 것으로 쳐요 — 검사 · 시작 직전 · 드라이버 직전 문턱은 멈추고, 실행 중 표본은 `chain.log` 에 실패 줄을 남겨요 (GP P2-3 — bash 명령 치환은 NUL 을 버려서, 제한 문구 안의 NUL 이나 사용률 `2<NUL>1` 이 그대로 문구 · `21` 로 읽혔어요).
  그 파일은 **판독기 하나** (`smi_read` — `od` 한 번이 열기 · 읽기 · 바이트 검사까지) 로만 읽고, 성공했을 때만 내용을 써요 — 부르는 쪽은 반환 코드 (0 읽음 · 1 못 읽음 · 2 바이트 검사 실패) 부터 봐요 (GQ P1-1 · 사용자 12-18).
  옛 꼴은 `tr | wc` 로 검사하고 `cat` 으로 따로 읽어, `tr` 실패를 `wc` 의 0 이 · `cat` 실패를 뒤의 `printf` 가 가렸어요 — 검사 직후 폴더가 사라지면 계산 프로세스 0 개 · 셋째 표본 `31` 이 `3` 까지만 읽히고 실패해도 통과했어요.
  이제 못 읽음 (열기 · 읽기 실패 · 짧게 읽고 실패) · 바이트 검사 실패는 세 문턱 (검사 · 시작 직전 · 드라이버 직전) 에서 다 멈추고 (드라이버 0 번), 실행 중 표본은 그 표본을 CSV 에 안 쓰고 `chain.log` 에 `… (종료 0 · 못 읽음)` 실패 줄만 남겨요. 정상적인 빈 프로세스 표 (빈 출력) 는 '읽음' 이라 지나가요.
  값은 li2s 12-15 kgy 블록과 같아요 — 화면 앱 몫 (≈ 3.8 GB · 계산 프로세스 아님) 은 지나가고, 남의 계산이 하나라도 1 GB 를 넘으면 기다려요. V1 은 156 원자 단일점이라 ≈ 2–3 GB 로 봐요 (kgy 398 원자 UMA 탐침 최대 예약 2,666 MiB · UMA 로드 ≈ 1.2 GB) → 문턱에서 시작해도 남는 몫이 16 GB 넘어요.
  시작한 뒤 남이 GPU 를 쓰기 시작하면 막지 않고 5 초 표본 (`gpumem.csv` 카드 합계 · `gpu_ours.csv` 우리 프로세스 — 프로세스 표가 막혀 있으면 대신 `gpu_util.csv` 카드 사용률) 만 남겨요.
  표본 조회가 실패하거나 꼴이 '정수, 정수' 한 줄이 아니면 그 표본은 csv 에 안 넣고 `chain.log` 에 시각 · 무엇 (카드 메모리 · 사용률 · 계산 프로세스) · 종료 코드를 한 줄 남겨요 — 멈추지는 않아요 (GN P2-4 · 표본이 조용히 0 개로 끝나지 않게).
- **제한 갈래** (사용자 결정 12-17 *'합계와 사용률'*): kgy 는 계산 프로세스 조회가 막혀 있어요 — `--query-compute-apps` 가 종료 1 · 꼭 *`Process-level GPU information is restricted.`* 한 줄 (12-17 실측 · 카드 조회는 돼요).
  **그 꼴일 때만** 갈래를 열어요 — 종료 코드가 꼭 1 이고 출력 (표준 출력 + 오류) 이 바이트 그대로 그 문구예요 (끝 줄바꿈은 없거나 하나 · 앞뒤 공백 · 빈 줄 하나 더 · 다른 문구면 멈춤 · 출력은 끝 표지를 붙여 받아서 줄바꿈을 안 잃어요 · GN P1-2).
  그때 남의 계산이 없는지를 카드 합계 ≤ 8,000 MiB 와 **표본 3 개**로 봐요. 표본 하나 = `nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader,nounits` 한 번 (`timeout -k` · 메모리와 사용률을 같은 조회에서) · 5 초 간격 ·
  반복은 셸 산술 (`for ((i=1; i<=UTIL_N; i++))` — `seq` 같은 바깥 명령에 안 기대요) · 간격 `sleep` 이 실패하면 멈춰요. 표본은 꼭 한 줄 · 칸 꼭 둘 · 칸마다 앞뒤 공백만 떼고 정수 1–6 자리여야 해요 (`[N/A]` · 소수 · 부호 · 16 진 · 빈 칸 · 빈 줄 하나 더면 멈춤).
  **표본마다** 메모리 ≤ 8,000 MiB · 사용률 ≤ `UTIL_MAX` 이고 유효 표본 3 개가 다 넘어야 시작해요 — 하나라도 어긋나면 멈춰요. 카드 합계도 같은 정수 꼴이어야 해요 (문턱 값은 그대로예요).
  ⏩ **12-21 V1 한 번은 `UTIL_MAX` = 100 — 사용률 조건을 뺐어요** (사용자 12-21 · 결정 `D-2026-12-21-dem-req03-gb-theta-uma-amend6-v1-util-gate-off` · 카드 ⏩ 개정 6): kgy 에 남의 잡이 사용률 57–65 % 로 18 시간 넘게 돌아 30 % 문을 못 넘었고, 우리 계정 프로세스는 없었어요.
  V1 은 단일점 15 개 (≈ 1 분 · ≈ 2–3 GB) 라 메모리 합계 8,000 MiB 아래면 남는 몫 ≥ 16 GB 안에서 같이 돌아도 값은 같고 느려질 뿐이에요. 메모리 · 표본 꼴 · 표본 셋 · 나머지 검사는 그대로 · 0–100 밖 (101 이상) 은 꼴 밖이라 멈춰요 · Li₂S S0-5 의 30 % 문은 그대로예요.
  문턱 30 % 는 사용자 12-17 *'30 % 로 올림'* 이에요 — kgy 는 우리 잡이 없어도 사용률 13–20 % · 카드 3,803 MiB 로 잡혀요 (12-17 검사용 읽기 · `utilization.gpu` rc 0 · 12-09 에도 카드 3,953 MiB). 처음 정한 10 % 면 늘 시작을 못 해요. 값은 실행기 `UTIL_MAX` 한 곳이에요.
  검사 · 시작 직전 · 드라이버 직전 어디서든 같은 잣대예요 — 넘으면 ④ 화면 · `gates.txt` 에 `GPU    제한 갈래 ✓ — …`, `node.txt` · `chain.log` 에 그 갈래를 썼다는 줄, 감시 화면에 `GPU    제한 갈래 ✓ n 번` 이 나와요.
  드라이버 직전 문턱이 어느 갈래로 넘었는지는 `node.txt` 에 따로 한 줄 (`GPU 제한 갈래 (드라이버 직전) — …` 또는 `GPU 프로세스 표 (드라이버 직전) — …`) 로 남아요 — 첫 검사와 갈래가 바뀐 꼴도 기록에 남게 (GN P2-4).
  ⚠ 이 갈래는 합계 문턱 안에서 사용률 30 % 아래로 도는 남의 계산 (바탕 13–20 % 와 안 갈려요) · 쉬고 있는 남의 작은 프로세스를 못 가려요 — 프로세스 표가 막힌 기계라 그 이상은 못 봐요. 표본 사이 5 초에 잠깐 쓰고 빠지는 계산도 못 봐요 — GPU 를 혼자 쓴다는 증명이 아니에요.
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

> ⏩ **12-21 — V1 한 번은 아래 §2 (이 판) 로 붙여요.** 실행기를 한 번 더 바꿨어요 (`UTIL_MAX` 30 → 100 · 사용자 12-21 · `D-2026-12-21-dem-req03-gb-theta-uma-amend6-v1-util-gate-off`) — 그래서 GS-0 판 §2 (`64cada50fa499a28`) 는 옛 실행기 핀이라 이제 ③ 에서 멈춰요.
> 아래 블록은 GS-B 판 (무효 런 먼저 · 표준 `IFS`) 에 새 핀을 쓴 것이에요 — 확인 블록 (`kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md`) 의 ③ ④ 를 ① 에서 같이 봐서, 12-21 06 시 확인 뒤면 확인 블록을 다시 안 붙여도 돼요.
> (옛 안내 · 12-18: V1 한 번은 GS-0 판 §2 `64cada50fa499a28` 로 — Codex GR '`--run` 조건부 GO' 판 · 확인 블록 `9d8313824698848b` 먼저.)
> (옛 안내 · 12-18: 그때의 GS-B 판 `8898735de0c87dba` 는 GS-0 판과 핀 자리가 같았고 Codex 재확인 전이라 V1 에 안 쓰기로 했어요 — 12-21 실행기 변경으로 이 판에 새 핀을 써서 V1 에 써요.)

- 하는 일:
  - ① **사본 먼저** — tmux 세션 `gbthv1` 이 없어야 해요 (이름 정확히 · `=gbthv1`). 봉인된 `gbthv1_*` 폴더도 (봉인은 한 번), `done.txt` 가 없거나 빈 `gbthv1_*` 폴더도 (도는 중이거나 끊김) 없어야 해요. ② 가 판을 옮기기 전에 봐요 — 도는 런이 쓰는 worktree 를 옮기지 않게.
    **무효 런** (카드 ⏩ 개정 5 · 결정 `D-2026-12-18-dem-req03-gb-theta-uma-amend5-v1-void-run` · 사용자 12-18 — `gbthv1_20261218_091154` · 봉인 `a574dc3a9fa1f7ee…` · 값은 아무도 안 봤고 그 폴더는 kgy 에 그대로) 만 '봉인된 폴더' 에서 빼요 —
    블록의 `VOID` 줄 (`<폴더 이름> <봉인 sha256>` · 핀 생성기가 카드에서 써요) 에 그 이름이 꼭 한 줄이고, 그 폴더 봉인이 일반 파일이고, 그 sha256 이 기록한 값과 같을 때만 (`  무효 런 … 빼고 본다` 줄).
    이름만 같고 봉인이 다르거나 (다른 봉인이 무효 이름 뒤에 숨지 못하게) · 봉인이 링크거나 · 그 밖의 봉인된 폴더가 하나라도 있으면 (봉인 이름이 깨진 링크인 폴더도 세요) 지금처럼 멈춰요.
    ④ 의 실행기 검사 · ⑤ 의 실행도 같은 규칙이에요 (실행기 `VOID_RUNS` — 생성기가 카드와 맞대 봐요 · 어긋나면 핀을 안 써요).
    **무효 런 먼저** (GS-B · Codex GR P2-2): 위 '봉인된 폴더' 검사보다 앞에서 `VOID` 목록을 먼저 돌아, 줄마다 그 런 폴더와 봉인 (`out/v1_uma_energies.json`) 이 있고 · 봉인이 일반 파일 (링크 아님) 이고 · **전체** sha256 이 그 줄의 값과 같은지 봐요 (이름도 `gbthv1_YYYYmmdd_HHMMSS` 꼴) —
    폴더가 없거나 · 봉인이 없거나 · 다르면 `⛔ 무효 런 … 의 봉인이 기록한 무효 봉인이 아니다 (폴더 · 봉인 없음 · …)` 로 멈춰요 (무효 런 폴더는 지우지 않고 그대로 두는 게 전제라서요 · 옛 꼴은 폴더가 없어도 지나갔어요).
    **봉인 없이 성공 기록만 남은 폴더** 도 멈춰요 — 봉인 이름이 없는 `gbthv1_*` 폴더에 `done.txt` 의 `RC=0` · 옆 `out/v1_uma_energies.json.sha256` · `out/progress.txt` 의 `verdict=봉인 끝` 가운데 하나라도 있으면 (봉인만 사라진 꼴 — 다시 돌리면 봉인이 둘이 돼요).
    실행기가 멈추면서 남기는 정상적인 실패 이력 (`STOPPED.txt` · `done.txt` `RC=2 …` · 봉인 · 옆 `.sha256` · `봉인 끝` 없음 — 예: 12-18 `gbthv1_20261218_090711` 의 시작 때 GPU 문턱) 은 지나가요 (시험 k50 이 진짜 실행기로 그 꼴 폴더를 만들어 둬요).
    실행기는 V1 회수까지 얼려 둬서 (`e26c1da775374e9c`) 이 두 검사가 없어요 — 블록 ① 이 먼저 봐요.
    **이력 파일** (GU-B · GT V6 — Codex GT P2-2 · agy P2-7): 다른 `gbthv1_*` 폴더의 `done.txt` · `out/progress.txt` 는 있으면 (끊긴 링크도) 일반 파일 · 링크 아님 · 읽을 수 있어야 해요 (`reg`) — 폴더 · 링크 · FIFO 면 `못 읽는 gbthv1 폴더` 로 멈춰요 (FIFO 는 열지 않아요 · 열면 `grep` 이 기다려요).
    성공 기록 (`okrec`) 을 읽는 `grep` 은 종료 1 (없음) 과 2 이상 (읽기 오류) 을 갈라요 (`gq`) — 읽기 오류면 `⛔ 이력 파일을 못 읽었다 (… — grep 읽기 오류 …)` 로 멈춰요 (옛 꼴은 '기록 없음' 으로 지나갔어요).
    **sha256 은 다 `h64`** (GU-B · GT V11 — Codex GT P3-2): 일반 파일 · 링크 아님 · `sha256sum` 종료 0 · 64 자 소문자 16 진일 때만 값을 써요 (옛 꼴 `sha256sum < f | cut` 은 해시 명령이 맞는 꼴을 찍고 실패해도 지나갔어요) — 무효 런 봉인 두 고리 · ⑤ 의 PC (코드 핀 목록을 임시 파일에 써서).
    블록은 괄호 (서브셸) 첫머리에서 `IFS` 를 표준 (`$' \t\n'`) 으로 두고, `VOID` 를 읽는 곳마다 `while IFS=' ' read -r a b` 로 읽어요 (GS-B · Codex GR P2-1 — 붙여 넣는 셸에 `IFS=$'\n\t'` 가 남아 있으면 이름과 sha256 을 한 칸으로 읽었어요).
  - ② `~/lldvar` 가 git worktree 인지 (`.git` 이 파일인 linked worktree 도 됨 · `[ -d .git ]` 로 안 봐요) · `~/work/wt_gbth` 가 있으면 진짜 worktree 이고 깨끗한지 → **이 세션 전용 ref** (`refs/gbthv1/fetch-sub-<임시 폴더 이름>` — 이름이 `mktemp -d` 폴더 이름에서 와서 세션마다 달라요 · GN P2-2) 로 받아 그 SHA 로만 옮겨요 (GM P2-b — `FETCH_HEAD` 를 안 읽어요 · 같은 worktree 의 `FETCH_HEAD` 를 다른 세션이 바꿔도 안 걸려요) · 받은 커밋으로 옮겨졌는지 대조.
    그 ref 는 괄호 (서브셸) 를 나갈 때 덫 (`srx`) 이 지워요 — 어디서 멈춰도 나갈 때 한 번 · **지금도 받은 SHA 를 가리킬 때만** (`update-ref -d <ref> <받은 SHA>`) · 못 읽었거나 못 지웠으면 `⚠ 이 세션 전용 ref … 를 못 지웠다` 줄을 찍고 남겨 둬요 (조용히 넘어가지 않아요 · 그 화면을 보내 주세요).
  - ③ **봉인 대조** — 1 단계 정본 입력 (manifest.json · SHA256SUMS · `.in` 17) 과 코드 (실행기 · 드라이버 · 드라이버가 모듈 머리에서 읽는 모듈 넷) 의 sha256 = 핀 (§6 생성기가 쓴 자리).
  - ④ `run_gb_theta_uma_kgy.sh --check` (검사용 · run 아님 · ≈ 1 분 — uma env 가져오기 · 체크포인트 해시 1.17 GB · CPU 결박 탐침) — 판 다섯 (결정 ⑤ 정확히) · CUDA 보임 · 체크포인트 꼭 하나 · 크기 · sha256 = 원장 · 홈 · `~/work/runs` 실제 경로 = `$HOME` 글자 · GPU 문턱 (`nvidia-smi` 마다 20 초 한도 + 5 초 뒤 KILL · 계산 프로세스 줄은 다 '정수, 정수' · 조회가 막힌 기계면 제한 갈래 §0) · 도는 θ V1 드라이버 · 실행기 없음 →
    앞이 다 넘으면 **CPU 결박 탐침** (GL R11 · Codex B7) — 같은 uma env 의 CPU 에서 실물 `make_calc_bound` 1 회 (모델만 세워요 · 에너지 평가 없음 · GPU 안 씀 · 600 초 뒤 자동 종료 · 안 끝나면 15 초 뒤 KILL) 로 실제 로드된 체크포인트 = 원장 · fairchem 판 · 보조 두 파일 (`Jd.pt` · `wigner_d_coefficients.pt`) = 고정값 · `weights_match` 를 봐요 (v1-judge 와 같은 잣대).
  - ⑤ `tmux new-session -d -s gbthv1` 안에서 실행기 `--run <ID> <PC>` (PC = 위 `PIN_CODE` 여섯 줄의 sha256) → 30 초 안에 계산 폴더의 `run.pid` 가 생기면 ✅ 와 감시 줄을 찍어요. 실행기가 검사를 한 번 더 하고 (GPU 는 드라이버 직전에도) 기록을 남겨요.
    **전용 코드 사본** (GM P2-d): 실행기가 핀 여섯 + 1 단계 정본 대조 폴더를 계산 폴더 `code/` 로 복사하고, 그 목록 sha256 = PC 를 복사 직후와 드라이버 바로 앞에서 두 번 대조해요 — ③ 검사 뒤 worktree 가 바뀌어도 블록이 핀한 코드로만 돌아요 (다르면 드라이버를 안 띄우고 멈춤 2).
    preflight · 드라이버는 그 사본에서 돌고, 드라이버에는 원장 체크포인트 sha256 (`--ckpt_sha256`) 을 넘겨요 — 드라이버가 실물 계산기를 세운 뒤 **첫 평가 전에** ④ 결박 탐침과 같은 잣대 (`v1_bind_probe_report`) 로 다시 보고, 못 넘으면 단일점 없이 멈춰요.
- tmux 서버가 이미 떠 있으면 새 세션은 서버의 환경을 받아요 — 그래서 `HOME` · `PATH` 를 명령에 박아 넘겨요 (§2-1 의 실제 경로 셸 `HOME` 도 그대로 가요).
- 화면: `== ①` … `== ⑤` 줄이 차례로 나오고, 끝에 `✅ 시작했다 (tmux gbthv1 · 런 <ID>) — 감시: watch -n 30 '…'` 한 줄이 나와요. 멈추면 마지막 `==` 줄이 멈춘 단계예요.
  ⑤ 에서 tmux 가 실패하거나 30 초 안에 폴더가 안 생기면 (종료 11) **시작 여부를 모르는 거라** 감시 줄로 먼저 보고, 다시 내지 않아요.
- 실행기가 멈추면 (검사 거부 · 시작 직전 GPU 문턱 · 드라이버 멈춤) 계산 폴더에 `STOPPED.txt` · `done.txt` (RC) 가 남고 감시 화면에 `⚠ 멈춤` 이 떠요. 봉인 없이 멈춘 런은 같은 블록을 다시 내도 돼요 (새 ID · 새 폴더 · GPU 가 빌 때). 봉인된 폴더가 있으면 다시 내지 않아요.

```bash
set +H
# GPU run (CPU 계산 아님) — DEM 03 θ 카드 V1 단독: v1-run (UMA uma-s-1p1 · omat 단일점 15 · 탐침 2 는 좌표 대조만) · kgy RTX 3090 한 장 · tmux gbthv1 · ≈ 5 분 (한도 2 시간) · ④ 의 CPU 결박 탐침은 검사용 · run 아님 · 600 초 뒤 자동 종료 (모델만 세움 · 에너지 평가 없음) · 아무 데도 제출하지 않음 (Slurm 없음) · 판정은 회수 뒤 클라우드 v1-judge
B=claude/evac-2026-12-16; MAIN=$HOME/lldvar; W=$HOME/work/wt_gbth; S=$W/db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25; RN=$W/tools/wad/run_gb_theta_uma_kgy.sh
# ⟪핀 · 제출⟫ theta_v1_kgy_pins.py --write 가 쓴다 — 손으로 고치지 않는다 (입력 19 · 코드 6 · 무효 런 1)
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
PIN_CODE='e26c1da775374e9c0698be8b1a5f6853a460063f5ae03cc42ce92f6402b5b651  tools/wad/run_gb_theta_uma_kgy.sh
453321564222ef769f6cba98ef85366daa121319f69c023646e0469e3915fd56  tools/wad/gb_theta_uma.py
0977c51d98bb7858d55d461d89786e0a14b5054ffbc809b0f96b1cf756841b5a  tools/wad/gb_csl_bicrystal.py
03c1f8d5ef7ef90704a574eb0fac01e058a9ea29f14c5183e92e032b3dd3e4c0  tools/wad/gb_rigid_separation.py
93e14c8bd9a4d5c46609ff2395e218b96933cf8ee4f003f7d0ed81a7ddaa00ae  tools/wad/relax_uma_d3.py
bff4e0d423950593612bf708b9010fccdb589a8fcb23f8a54541e458ddf96e8d  tools/wad/se_sym_slab.py'
VOID='gbthv1_20261218_091154 a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e'
# ⟪핀 끝⟫
( IFS=$' \t\n' && set +f && shopt -u nullglob failglob nocaseglob && unset GLOBIGNORE && ST=$(mktemp -d) && readonly ST && FR=refs/gbthv1/fetch-sub-${ST##*/} && srx() { local v; [ -n "$1" ] || return 0; v=$(git -C "$1" for-each-ref --format='%(objectname)' "$2" 2>/dev/null) || { echo "⚠ 이 세션 전용 ref $2 를 못 읽었다 — 남았는지 모른다 (이 화면을 보내 주세요)"; return 0; }; [ -n "$v" ] || return 0; [ -n "$3" ] && git -C "$1" update-ref -d "$2" "$3" 2>/dev/null && return 0; echo "⚠ 이 세션 전용 ref $2 를 못 지웠다 (지금 ${v:0:12} · 받은 값 ${3:-모름}) — 남겨 둔다 (이 화면을 보내 주세요)"; } && trap 'srx "${GF:-}" "$FR" "${XF:-}"; rm -rf -- "$ST"' EXIT \
 && h64() { local o; [ -f "$1" ] && [ ! -L "$1" ] && o=$(sha256sum < "$1") && o=${o%% *} && [[ $o =~ ^[0-9a-f]{64}$ ]] && printf '%s' "$o"; } \
 && reg() { { [ ! -e "$1" ] && [ ! -L "$1" ]; } || { [ -f "$1" ] && [ ! -L "$1" ] && [ -r "$1" ]; }; } \
 && gq() { local m=${2#"$HOME"/}; m=${m//\/\//\/}; { [ ! -e "$2" ] && [ ! -L "$2" ]; } && return 1; reg "$2" || { echo "⛔ 이력 파일을 못 읽었다 (~/$m — 일반 파일 · 링크 아님 · 읽기 권한 — 성공 기록이 있는지 모른다) — 다시 내지 않는다 (이 화면을 보내 주세요)"; exit 1; }; grep -aqE -- "$1" "$2"; case $? in 0) return 0;; 1) return 1;; esac; echo "⛔ 이력 파일을 못 읽었다 (~/$m — grep 읽기 오류 · 성공 기록이 있는지 모른다) — 다시 내지 않는다 (이 화면을 보내 주세요)"; exit 1; } \
 && echo "== ① 사본 — tmux gbthv1 없음 · ~/work/runs · gbthv1 폴더 · out 을 다 읽을 수 있음 (못 읽음 ≠ 없음) · 무효 런 (VOID) 먼저 — 폴더 · out · 봉인 (링크 아님 · 일반 파일 · 전체 sha256 = 기록) 이 그대로 · 봉인된 gbthv1 폴더 없음 (무효 런만 빼고) · 끝나지 않은 폴더 · 봉인 없이 성공 기록 (done.txt RC=0 · 옆 .sha256 · progress '봉인 끝') 만 남은 폴더 없음 (판을 옮기기 전에 본다 · 봉인은 한 번)" \
 && { ! tmux has-session -t =gbthv1 2>/dev/null || { echo "⛔ tmux 세션 gbthv1 이 이미 있다 — 다시 내지 않는다 (감시 화면을 보내 주세요)"; false; }; } \
 && { { [ ! -e "$HOME/work/runs" ] && [ ! -L "$HOME/work/runs" ]; } || { [ -d "$HOME/work/runs" ] && [ -r "$HOME/work/runs" ] && [ -x "$HOME/work/runs" ]; } || { echo "⛔ ~/work/runs 를 못 읽는다 (폴더 아님 · 읽기 · 찾기 권한 — 봉인된 폴더가 있는지 모른다) — 다시 내지 않는다 (이 화면을 보내 주세요)"; exit 1; }; } \
 && seen() { [ -d "$1" ] && [ -r "$1" ] && [ -x "$1" ] && { { [ ! -e "$1/out" ] && [ ! -L "$1/out" ]; } || { [ -d "$1/out" ] && [ -r "$1/out" ] && [ -x "$1/out" ]; }; } && reg "$1/done.txt" && reg "$1/out/progress.txt"; } \
 && { for d in "$HOME"/work/runs/gbthv1_*; do { [ -d "$d" ] || [ -L "$d" ]; } || continue; seen "$d" || { echo "⛔ 못 읽는 gbthv1 폴더가 있다 (~/work/runs/${d##*/} — 깨진 링크 · 폴더 · out · done.txt · progress.txt 의 읽기 · 찾기 권한 — 봉인이 있는지 모른다) — 다시 내지 않는다 (이 화면을 보내 주세요)"; exit 1; }; done; } \
 && { while IFS=' ' read -r a b; do [ -n "$a" ] || continue; f=$HOME/work/runs/$a/out/v1_uma_energies.json; { [[ $a =~ ^gbthv1_[0-9]{8}_[0-9]{6}$ ]] && [ ! -L "$HOME/work/runs/$a" ] && [ ! -L "$HOME/work/runs/$a/out" ] && [ -f "$f" ] && [ ! -L "$f" ] && [ "$(h64 "$f")" = "$b" ]; } || { echo "⛔ 무효 런 ~/work/runs/$a 의 봉인이 기록한 무효 봉인이 아니다 (폴더 · 봉인 없음 · 폴더 · out · 봉인이 링크 · 일반 파일 아님 · 전체 sha256 다름 · 이름 꼴 — 무효 런은 지우지 않고 둔다 · 카드 개정 5 · 사용자 12-18) — 다시 내지 않는다 (이 화면을 보내 주세요)"; exit 1; }; done <<< "$VOID"; } \
 && vseal() { local a b v="" c=0; while IFS=' ' read -r a b; do [ -n "$a" ] && [ "$a" = "$1" ] && { v=$b; c=$((c + 1)); }; done <<< "$VOID"; [ "$c" = 1 ] && [[ $v =~ ^[0-9a-f]{64}$ ]] && printf '%s' "$v"; return 0; } \
 && { for f in "$HOME"/work/runs/gbthv1_*/out/v1_uma_energies.json; do [ -e "$f" ] || [ -L "$f" ] || continue; n=${f%/out/v1_uma_energies.json}; n=${n##*/}; v=$(vseal "$n"); if [ -n "$v" ] && [ ! -L "$HOME/work/runs/$n" ] && [ ! -L "$HOME/work/runs/$n/out" ] && [ -f "$f" ] && [ ! -L "$f" ] && [ "$(h64 "$f")" = "$v" ]; then echo "  무효 런 ~/work/runs/$n — 봉인 = 기록한 무효 봉인 ${v:0:16}… (카드 개정 5 · 사용자 12-18 · 회수 · 판정 안 함) · 빼고 본다"; continue; fi; echo "⛔ 봉인된 gbthv1 폴더가 이미 있다 (~/work/runs/$n${v:+ — 무효 목록의 이름인데 봉인이 기록한 무효 봉인이 아니다 (일반 파일 · sha256)}) — 다시 내지 않는다 (봉인은 한 번)"; exit 1; done; } \
 && okrec() { gq '^RC=0([^0-9]|$)' "$1/done.txt" || [ -e "$1/out/v1_uma_energies.json.sha256" ] || [ -L "$1/out/v1_uma_energies.json.sha256" ] || gq '^verdict=봉인 끝' "$1/out/progress.txt"; } \
 && { for d in "$HOME"/work/runs/gbthv1_*/; do [ ! -d "$d" ] || [ -s "$d/done.txt" ] || { echo "⛔ 끝나지 않은 gbthv1 폴더가 있다 (~/work/runs/$(basename "$d")) — 도는 중이거나 끊겼다 · 다시 내지 않는다 (감시 화면을 보내 주세요)"; exit 1; }; [ ! -d "$d" ] || [ -e "$d/out/v1_uma_energies.json" ] || [ -L "$d/out/v1_uma_energies.json" ] || ! okrec "$d" || { echo "⛔ 봉인 없이 성공 기록이 남은 gbthv1 폴더가 있다 (~/work/runs/$(basename "$d") — done.txt RC=0 · 옆 .sha256 · progress '봉인 끝' 가운데 하나 · 봉인이 사라졌을 수 있다) — 다시 내지 않는다 (이 화면을 보내 주세요)"; exit 1; }; done; } && echo "  ✓ 사본 없음" \
 && echo "== ② 판 받기 — ~/lldvar 에서 받기 · ~/work/wt_gbth 깨끗함 · $B 끝으로 (이 세션 전용 ref · 받은 SHA 로만 · 남으면 끝날 때 그 값일 때만 지움 · ~/lldvar 의 체크아웃 · 파일은 안 바꾼다)" \
 && { { TL=$(git -C "$MAIN" rev-parse --show-toplevel 2>/dev/null) && [ "$TL" = "$(cd "$MAIN" && pwd -P)" ]; } || { echo "⛔ ~/lldvar 가 git worktree 가 아니다 (없거나 · 그냥 폴더)"; false; }; } \
 && { [ ! -e "$W" ] || { TW=$(git -C "$W" rev-parse --show-toplevel 2>/dev/null) && [ "$TW" = "$(cd "$W" && pwd -P)" ]; } || { echo "⛔ ~/work/wt_gbth 가 있는데 git worktree 가 아니다 — 지우지 않는다 (이 화면을 보내 주세요)"; false; }; } \
 && { [ ! -e "$W" ] || [ -z "$(git -C "$W" status --porcelain)" ] || { echo "⛔ ~/work/wt_gbth 에 커밋 안 된 변경이 있다"; false; }; } \
 && { if [ -e "$W" ]; then GD=$W; else GD=$MAIN; fi; GF=$GD; git -C "$GD" fetch -q origin "+refs/heads/$B:$FR"; RF=$?; XF=$(git -C "$GD" for-each-ref --format='%(objectname)' "$FR"); [ "$RF" = 0 ] && C=$(git -C "$GD" rev-parse -q --verify "$FR^{commit}") || { echo "⛔ origin $B 를 못 받았다 (이 세션 전용 ref)"; false; }; } \
 && { if [ -e "$W" ]; then git -C "$W" checkout -q --detach "$C"; else mkdir -p "$HOME/work" && git -C "$MAIN" worktree add -q --detach "$W" "$C"; fi; } \
 && { [ "$(git -C "$W" rev-parse HEAD)" = "$C" ] || { echo "⛔ ~/work/wt_gbth 가 받은 판이 아니다"; false; }; } \
 && git --no-pager -C "$W" log -1 --format='  판 %h %s' | cut -c1-80 \
 && echo "== ③ 봉인 대조 — 1 단계 정본 입력 (manifest · SHA256SUMS · .in 17) · 실행기 · 드라이버 · 드라이버가 읽는 모듈 넷 = 핀" \
 && { ( cd "$S" && printf '%s\n' "$PIN_IN" | sha256sum -c --quiet - && sha256sum -c --quiet SHA256SUMS ) || { echo "⛔ 1 단계 입력 sha256 ≠ 핀 — 시작하지 않는다"; false; }; } \
 && { ( cd "$W" && printf '%s\n' "$PIN_CODE" | sha256sum -c --quiet - ) || { echo "⛔ 실행기 · 드라이버 · 모듈 sha256 ≠ 핀 — 시작하지 않는다 (판이 이 블록과 다르다)"; false; }; } && echo "  ✓ 입력 · 코드 = 핀" \
 && echo "== ④ 실행기 검사 (--check · 검사용 · run 아님 · ≈ 1 분) — 판 다섯 (결정 ⑤) · 체크포인트 꼭 하나 · sha256 = 원장 · 홈 실제 경로 · GPU 문턱 · 도는 사본 · CPU 결박 탐침 (실물 make_calc_bound 1 회 · 에너지 평가 없음 · 600 초 뒤 자동 종료)" \
 && bash "$RN" --check \
 && echo "== ⑤ 시작 — tmux gbthv1 안에서 실행기 (--run <ID> <코드 핀 목록 sha256> · 검사를 한 번 더 · 전용 코드 사본 = 핀 · GPU · 코드 사본은 드라이버 직전에도)" \
 && ID=$(date +%Y%m%d_%H%M%S) && R=$HOME/work/runs/gbthv1_$ID && printf '%s\n' "$PIN_CODE" > "$ST/pc" && { PC=$(h64 "$ST/pc") || { echo "⛔ 코드 핀 목록 sha256 을 못 냈다 (sha256sum 종료 0 · 64 자 16 진 — GT V11)"; false; }; } \
 && { [ ! -e "$R" ] || { echo "⛔ ~/work/runs/gbthv1_$ID 가 이미 있다 — 잠깐 뒤 다시"; false; }; } \
 && { tmux new-session -d -s gbthv1 "env HOME='$HOME' PATH='$PATH' bash '$RN' --run $ID $PC" || { echo "⛔ tmux 세션을 못 띄웠다 — 시작 여부 미확인 · 감시 줄로 먼저 본다 (다시 내지 않는다)"; exit 11; }; } \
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
  프로세스 표가 막힌 기계 (제한 갈래 · §0) 에서는 우리 몫 대신 `· 사용률 지금 a % · 최대 b %` (카드 사용률 표본 · 우리 몫과 남의 몫이 같이 들어요).
- `GPU    제한 갈래 ✓ n 번 — 계산 프로세스 조회가 막힌 기계라 카드 합계 · 사용률 표본으로 남의 계산이 없다고 봤다 (사용자 결정 12-17 '합계와 사용률')` — 실행기가 그 갈래로 GPU 문턱을 넘은 횟수 (검사 · 시작 직전 · 보통 2) · 거부 줄은 안 세요.
- `⚠ …` — 멈춤 (`STOPPED.txt` 첫 줄) · 진행 파일이 10 분 넘게 그대로 · **실행기가 없는데 `done.txt` 없음** (끊겼을 수 있다 — 다시 내지 않고 화면을 보내 주세요) · 로그의 고정 상태 코드.
- `끝     RC=0 WALL_S=… START=… END=… PREFLIGHT_RC=0 DRIVER_RC=0`.
- `판정   V1 봉인 ✓ · 단일점 15/15 · sha256 <앞 16 자>… · 게이트 (V1 ① |ΔW(δ 10)| ≤ 0.05 · ② RMSE 15 점 ≤ 0.05 J/m²) 는 v1-judge 로 (회수 뒤 클라우드 · …)` — 문턱은 드라이버 상수를 읽어요 · 이 줄이 나오면 §4 회수예요.
  봉인이 없으면 `판정   봉인 없음 — 멈춤 (위 ⚠ · run.log)` → 회수 블록을 내지 말고 화면을 보내 주세요.
  봉인은 있는데 실행기가 멈췄으면 (`done.txt` 가 `RC=0` 이 아니거나 `STOPPED.txt` — 예: 봉인 뒤 체크포인트 대조 거부) `판정   ⚠ 봉인은 있지만 실행기가 멈췄다 (RC=… · STOPPED.txt) — 쓰지 않는다 · 회수 블록을 내지 않는다 · 이 화면을 보내 주세요` (GL R18 — 초록 줄을 안 찍어요).

⚠ 감시 화면은 인계 증명이 아니에요 — 회수 블록이 `done.txt` · `STOPPED.txt` · 봉인 sha256 · 핀을 따로 다시 봐요.

## 4. 회수 블록 (kgy · 런이 끝난 뒤 · 검사용 · run 아님)

봉인과 실행 기록을 저장소 사본으로 만들어 **로컬 커밋까지만** 해요 — push 는 §4-1 이에요. 무엇을 막고 무엇을 사람이 보는지는 **'회수 검사 계약'** (`kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md` · 사용자 12-22) 하나를 2 단계 회수와 같이 따라요. 화면에는 내용 · 값을 안 찍어요.

- **① 끝난 런 하나 · 기록 사본 한 번** — 무효 런 (`VOID` 의 이름 + 봉인 sha256) 이 적은 그대로인지 먼저 보고 세기에서 빼요 (회수도 안 해요). 봉인 없이 성공 기록만 남은 폴더 · 못 읽는 폴더 (못 읽음 ≠ 없음) · 링크인 런 폴더가 있으면 멈춰요.
  봉인된 `gbthv1_*` 가 꼭 하나 · tmux `gbthv1` 없음 · `run.pid` 의 실행기가 안 돎 · `STOPPED.txt` 없음 (깨진 링크도 있는 것으로) 이면 기록을 임시 폴더로 **한 번만** 옮기고, 뒤의 검사 · 가림 · 커밋은 다 그 사본만 봐요 (검사한 바이트 = 올린 바이트).
  사본에서 보는 것 — `done.txt` 전체가 꼭 한 줄 `RC=0 WALL_S=… START=… END=… PREFLIGHT_RC=0 DRIVER_RC=0` · 봉인 sha256 = 옆 `.sha256` = `progress.txt` 의 `sealed_sha256` · `in/` 의 입력 19 = 핀 · `node.txt` 의 판 · 드라이버 · 실행기 · 코드 사본 목록 · `MODE=` 줄 = 핀 (줄 전체 · 꼭 하나) ·
  봉인 JSON 의 최상위 `driver_sha256` 과 `calc` 의 체크포인트 칸 셋 = 핀 · 원장 (같은 키 두 번이면 멈춤) · 계정 · 호스트 · 주소 조회가 다 됨 · 봉인 안에 홈 경로 · 계정 · 호스트 · IP 없음 (봉인은 가리지 않아요 — 가리면 sha256 이 바뀌어요).
- **② 받기 · 카드** — `~/work/wt_gbth` 가 진짜 worktree 이고 깨끗함 · 로컬 회수 ref `refs/gbthv1/collect/<ID>` 가 아직 없음 (있으면 지우는 명령을 찍고 멈춤) → 이 세션 전용 ref 로 `claude/friendly-meitner-lldvar` 를 받아 그 끝으로 → `node.txt` 의 판이 그 조상 (§5 가 그 판의 핀을 읽어요) →
  받은 끝의 카드에 `V1_기록_봉인` 으로 시작하는 최상위 키가 꼭 하나 · `런` = `gbthv1_<ID>` · `봉인_sha256` = 사본 봉인 · `status` 칸이 있으면 `active` (지금 카드에는 그 칸이 없고, 없으면 유효로 봐요). 회수본이 다르면 카드를 고쳐 맞추지 않아요 → 목적 폴더 `db/raw/dem_req03_gb_theta_v1_kgy_<ID>/` 가 아직 없음.
- **③ 가림 · 글자 그대로 검사** — 봉인 · 옆 `.sha256` 은 바이트 그대로예요. 실행 기록은 홈 별칭 (`$HOME` · `pwd -P` · 링크 단계마다 · `getent passwd` 의 홈) 을 긴 것부터 글자 그대로 `~` 로 바꿔요 (`<홈>2` · `<홈>.bak` 처럼 이어지는 꼴은 안 바꾸고 아래 검사가 잡아요).
  그 뒤 홈 별칭 · 계정 · 호스트 · IPv4 · IPv6 가 **글자 그대로** 남았으면 종류와 파일 이름만 찍고 멈춰요 — 파일 내용 · 파일 이름 · JSON 은 푼 문자열 (키 · 값) 까지. HTML · 마크다운 · ANSI 서식은 풀지 않아요 (계약 4).
  IPv6 는 앞뒤에 글자가 바로 붙은 것도 찾아요 (`ip2001:db8::1` · `2001:db8::1234cpu` · 2 단계 블록과 바이트까지 같은 글). 못 보는 꼴은 §8 에 적었어요.
  점으로 이은 숫자 안에 IPv4 꼴 (마디 넷) 이 하나라도 있으면 문맥 없이 멈춰요 (점 포트 · 다섯 마디 판 번호도 — 사용자 12-18). 실행기 파일 이름 `run_gb_theta_uma_kgy.sh` 만 그 이름 그대로일 때 빼고 봐요. 도구 오류 (종료 2) 는 '없음' 으로 읽지 않아요.
  `RAW_SHA256SUMS` 는 사본 파일을 다 담아야 해요 (찾기 실패 · 줄 수 ≠ 파일 수 · sha256 다름이면 멈춤).
- **④ 로컬 커밋** — `git add -f` (전역 gitignore 가 `*.log` 를 조용히 빼지 않게) → 올린 목록 = 사본 · 올린 봉인 = 사본 봉인 → 커밋 (서명 없이 — 기계에 서명 설정이 켜져 있어도 안 막혀요) → 커밋 대조: 부모 = 받은 끝 · 커밋 하나 · 바뀐 파일 = 목적 폴더 = 사본 · 바이트 = 사본 · 모드 다 `100644` · 작성자 · 커미터 `gbthv1` · 메시지 전체 (훅이 바꿔도 걸려요).
- **⑤ 마지막 문 · 다이제스트 · ref** — push 블록과 **같은 글** (`GV` · 이름 규칙 `NMR`) 이 방금 만든 커밋을 봐요: 정한 파일 이름 · 정한 글자 (ASCII 0x20–0x7E · 탭 · 줄바꿈 · CR · 한글 음절 · 기호 75 개 `SYM`) · `.json` 이 객체나 목록으로 읽힘 (같은 키 두 번 · `NaN` · `Infinity` 같은 비유한 상수 · 글 하나뿐인 것은 안 받음) · `RAW_SHA256SUMS` = 다른 파일 다.
  어긋나면 `<파일>:<줄> — 정한 글자 밖 U+XXXX` 꼴로 자리만 찍고 멈춰요 (로컬 회수 ref 를 안 적어요). 넘으면 다이제스트 `DG` (`git ls-tree -r --full-tree <커밋> -- <목적 폴더>` 의 sha256) 를 내고 커밋을 `refs/gbthv1/collect/<ID>` 에 적어요 (없을 때만). 끝 줄이 `→ push 블록 (§4-1) 앞에: ID=<ID> DG=<64 자>` 예요 — push 블록이 실행 기록을 보여 주고 확인 여덟 글자를 물어요.

알아 둘 것:

- 블록은 괄호 (서브셸) 안에서만 셸 설정을 풀어요 — `set -C` · `set -f` · `nocasematch` · glob 설정 · `IFS` · 물려받은 `GIT_*` (다른 저장소를 가리키는 `GIT_DIR` · 다른 설정 파일을 가리키는 `GIT_CONFIG_GLOBAL` · `GIT_CONFIG_SYSTEM` · `GIT_CONFIG_NOSYSTEM` 등). 붙여 넣은 셸은 그대로예요.
  git 이 안 돌면 (기계의 git 설정 파일이 깨진 꼴) 무엇을 풀지 몰라서 `⛔ 부른 셸의 GLOBIGNORE · GIT_* 를 못 풀었다 …` 로 첫머리에서 멈춰요. 기계 자체의 `~/.gitconfig` 는 그대로 따라요.
  임시 폴더와 세션 전용 ref 는 끝날 때 지워요 (못 지우면 `⚠` 줄 — 그 화면을 보내 주세요).
- 마지막 문 (`GV`) 은 임시 파일로 옮겨 `gv()` 로 불러요 (§4 · §4-1 같은 줄 · 2 단계 블록과 같은 파이썬 글) — `python3 -c "$GV"` 로 바로 부르면 python 3.6 이 `LC_ALL=C` 에서 한글을 못 읽어 멈춰요.
- 감시 화면이 `끝     RC=0 …` · `판정   V1 봉인 ✓` 인데 `tmux   gbthv1 있음 · … · 실행기 없음` 이면 (tmux 설정 remain-on-exit 로 빈 창이 남은 꼴) 정확한 이름으로만 닫고 회수해요: `tmux kill-session -t =gbthv1`.
- 커밋 이름은 `gbthv1` 표지예요 (`-c user.name` 등 + `env -u GIT_AUTHOR_NAME …`) — 공유 기계의 git 이름이 비었거나 남의 것이어도 안 막히고 안 섞여요.
- **계정 이름이 기계 별명과 같아서** 기록 어디에든 그 낱말이 남으면 ③ 이 멈춰요 — 실행기는 기계 · 계정 이름을 안 써요.
- **멈췄으면** 화면 (종류 · 파일 이름 · 줄 번호만 나와요) 을 보내 주세요. ⑤ 끝 전에는 로컬 회수 ref 가 안 적히고 원격은 그대로라 같은 블록을 처음부터 다시 붙일 수 있어요. ⑤ 까지 끝났으면 다시 붙이지 말고 §4-1 로 가요.

```bash
set +H
# 검사용 · run 아님 (θ V1 kgy 런이 끝난 뒤 — 봉인 · 실행 기록을 저장소 사본으로 · 홈 경로 가림 · 카드 V1_기록_봉인 대조 · 로컬 커밋까지 · push 안 함 — 이어서 §4-1 push 블록이 실행 기록을 보여 주고 확인 여덟 글자를 받아 올린다)
B=claude/friendly-meitner-lldvar; W=$HOME/work/wt_gbth; CARD=db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json; GI=(-c user.name=gbthv1 -c user.email=gbthv1@localhost -c author.name=gbthv1 -c author.email=gbthv1@localhost -c committer.name=gbthv1 -c committer.email=gbthv1@localhost -c commit.gpgsign=false)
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
DRV_SHA=453321564222ef769f6cba98ef85366daa121319f69c023646e0469e3915fd56
RUN_SHA=e26c1da775374e9c0698be8b1a5f6853a460063f5ae03cc42ce92f6402b5b651
CODE_SHA=54c3da6244a69d5dcbbbbe1eef0712166169fde8412a3918f89ff51bd18f0418
CK=07068e9c76702ca173d13155095f2117c1b327ec228557e64cd2709c777b824a
VOID='gbthv1_20261218_091154 a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e'
# ⟪핀 끝⟫
RX='# θV1-가림 (회수 블록 · GL R3 · GM P1-1 · GN P1-1 · GP P1-2 · GV) — red <원본 폴더> <사본 폴더> = 별칭 (HOME · pwd -P · 링크 단계마다 · getent 홈) 을 긴 순서로 글자 그대로 ~ 로 · scan <파일|폴더> = 별칭 · 계정 · 호스트 · IP 가 글자 그대로 남았나 — 파일 글 · 파일 이름 · JSON 은 문자열을 풀어서도 (0 없음 · 1 남음 · 2 오류 · 종류와 파일 이름만 찍는다 · 서식은 풀지 않는다 — 회수 검사 계약 1 · 4)
import bisect, ipaddress, json, os, re, sys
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
def addr(w):
    try:
        return ipaddress.ip_address(w)
    except ValueError:
        return None
def strs(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, (list, tuple)):
        for v in x:
            yield from strs(v)
# ── IPv6 꼴 찾기 — 두 회수 블록 · 두 push 블록이 바이트까지 같은 글 (agy GV P1-1 · P2-2) · 바이트를 받아 토막마다 처음 걸린 자리를 준다
# 16 진 · 콜론 · 점 토막을 콜론 · 점에서 다 자르고, 넷보다 긴 16 진 마디는 앞 넷 · 뒤 넷에서도 잘라 (글이 바로 붙은 주소) 그 조각을 ipaddress 로 본다 (조각은 45 자 안 — IPv6 글의 최대).
# 빼는 것 둘 — `::` 하나뿐인 것 · 콜론이 꼭 둘인 C++ · Fortran 이름 토막 (cpp)
HX, G5, AN, AW, N0 = (re.compile(x) for x in (rb"[0-9A-Fa-f:.]+", rb"[0-9A-Fa-f]{5,}", rb"[A-Za-z0-9]", rb"[A-Za-z0-9_]", rb"[0-9]"))
def v6(c):
    try:
        ipaddress.IPv6Address(c.decode("ascii"))
    except ValueError:
        return False
    return True
def cpp(b, i, j, k):  # 콜론이 꼭 둘인 조각 [i, j) 이 이름 `a::b` 의 토막인가 (k = `::` 자리) — 양쪽 낱말이 숫자로 시작하지 않고 (이름은 숫자로 시작하지 못한다), 왼쪽이 영문자나 숫자에 바로 붙었거나 16 진 글자뿐인 PyTorch 이름 (c10 · c10d) 의 오른쪽이 붙은 것
    a = k
    while a and AW.match(b, a - 1):
        a -= 1
    if N0.match(b, a, k) or N0.match(b, k + 2):
        return False
    return bool(i and AN.match(b, i - 1)) or (b[a:k] in (b"c10", b"c10d") and bool(AN.match(b, j)))
def v6_run(b, s, e):  # 토막 [s, e) 안에서 처음 걸린 조각의 자리 (없으면 -1) — 넷보다 긴 마디를 넘어가는 조각은 IPv6 일 수 없어 거기서 그친다
    cut = [k for k in range(s, e) if b[k] in b":."]
    g5 = [m.span() for m in G5.finditer(b, s, e)]
    gx = [x for x, _ in g5]
    en = sorted(set(cut + [e] + [x + 4 for x in gx]))
    for i in sorted(set([s] + [k + 1 for k in cut] + [y - 4 for _, y in g5])):
        r = bisect.bisect_left(gx, i)
        lim = min([i + 45] + [x + 4 for x in gx[r:r + 1]])
        for q in range(bisect.bisect_right(en, i), len(en)):
            j = en[q]
            c = b[i:j]
            if j > lim or b":::" in c:
                break
            n, z = c.count(b":"), c.find(b"::")
            if n < 2 or (z < 0 and n < 6) or c == b"::" or not v6(c):
                continue
            if n > 2 or not cpp(b, i, j, i + z):
                return i
    return -1
def v6_at(b):
    out = []
    for m in HX.finditer(b):
        s, e = m.span()
        n = b.count(b":", s, e)
        if n > 5 or (n > 1 and b.find(b"::", s, e) >= 0):   # 아니면 (시각 · MAC …) IPv6 일 수 없다
            k = v6_run(b, s, e)
            if k >= 0:
                out.append(k)
    return out
# ── IPv6 끝
def ips_in(t):
    return v6_at(t.encode("utf-8", "surrogatepass"))
DOTS = re.compile(r"[0-9]+(?:\.[0-9]+)+")
def v4_in(t):
    for m in DOTS.finditer(t):
        f = m.group(0).split(".")
        if any(all(len(o) <= 3 and int(o) <= 255 for o in f[i:i + 4]) for i in range(len(f) - 3)):
            return True
    return False
def jstrs(raw):
    try:
        return list(strs(json.loads(raw, object_pairs_hook=lambda kv: kv)))
    except ValueError:
        return []
def main(mode, home, hp, gh, names, hosts, ips, path, *more):
    al = set()
    for x in (home, hp, gh):
        if not x.startswith("/") or os.path.normpath(x) == "/":
            print("⛔ 홈 경로를 못 읽었다 (HOME · pwd -P · getent passwd)"); return 2
        al.update(hops(x))
    al = sorted(al, key=len, reverse=True)
    mine = [addr(w) for w in ips.split()]
    if not names.split() or not hosts.split() or not mine or None in mine:
        print("⛔ 계정 · 호스트 이름 · 주소를 못 읽었다 (주소는 ipaddress 로 읽혀야)"); return 2
    if mode == "red" and len(more) == 1:
        rx = re.compile("|".join("(?<![A-Za-z0-9._/-])" + re.escape(a) + "(?![A-Za-z0-9._-])" for a in al))
        for f in sorted(os.listdir(path)):
            with open(os.path.join(more[0], f), "xb") as fh:
                fh.write(rx.sub("~", rd(os.path.join(path, f))).encode("utf-8", "surrogateescape"))
        return 0
    if mode != "scan" or more:
        return 2
    fs = [path] if os.path.isfile(path) else [os.path.join(path, f) for f in sorted(os.listdir(path))]
    wd = lambda w: re.compile("(?<![A-Za-z0-9])" + re.escape(w) + "(?![A-Za-z0-9])", re.I)
    nm = [wd(w) for w in set(names.split())]
    hs = [wd(w) for w in set(hosts.split())]
    lit = set(ips.split()) | {str(a) for a in mine} | {a.exploded for a in mine}
    ip = [re.compile("(?<![0-9A-Za-z])" + re.escape(w) + "(?![0-9A-Za-z])", re.I) for w in lit]
    ok_name = re.compile(r"(?<![A-Za-z0-9_.-])run_gb_theta_uma_kgy\.sh(?![A-Za-z0-9_.-])")
    hit = {}
    for f in fs:
        b = os.path.basename(f)
        raw = rd(f)
        for s in [raw, b] + (jstrs(raw) if b.endswith(".json") else []):
            t = ok_name.sub(" ", s)
            for k, bad in (("홈 경로", any(a in s for a in al)), ("계정 이름", any(r.search(t) for r in nm)),
                           ("호스트 이름", any(r.search(t) for r in hs)), ("IP 주소", any(r.search(t) for r in ip) or v4_in(t) or ips_in(t))):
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
NMR='v1_uma_energies\.json(?:\.sha256)?|(?:done|node|gates|progress)\.txt|(?:chain|run|preflight)\.log|(?:gpumem|gpu_ours|gpu_util)\.csv|progress\.json|RAW_SHA256SUMS'; VWR='[^/]*\.(?:txt|log)'
GV='# 회수 폴더 마지막 문 · 보기 (GV · 두 push 블록 같은 글 · 사용자 12-22) — <저장소> <커밋> <회수 폴더> <파일 이름 규칙> <보일 이름 규칙> : 그 커밋의 파일을 읽어 정한 이름 · 정한 글자 · JSON 꼴 · RAW_SHA256SUMS = 파일 다 를 보고, 자유 형식 로그를 통째로 찍는다 (0 다 찍음 · 1 멈춤 · 2 오류)
import hashlib, json, re, subprocess, sys
SYM = "§°±²³¹½·Å×÷ΔΣαβδεθστ–—…′⁻₀₁₂₄₅₆ℹ→↔∈−∓√∥≈≠≡≤≥⏩①②③④⑤⑥⑦⑧⑨⑩⑫⑬ⓐ─▏▎▍▌▋▊▉█⚠⛔✅✓✗⟂⟨⟩"
def odd(t):
    return ["U+%04X" % ord(c) for c in sorted(set(t)) if not (" " <= c <= "~" or c in "\t\r\n" or "\uac00" <= c <= "\ud7a3" or c in SYM)]
def nan(x):
    raise ValueError(x)
def one(kv):
    d = dict(kv)
    if len(d) != len(kv):
        raise ValueError(kv)
    return d
def main(repo, com, d, nm, vw):
    def git(*a):
        return subprocess.run(("git", "-C", repo) + a, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, check=True).stdout
    bad, out, hid, has, raw = [], [], [], {}, None
    for e in git("ls-tree", "-r", "-z", "--full-tree", com, "--", d).split(b"\0"):
        if not e:
            continue
        m, _, p = e.partition(b"\t")
        m, n = m.split(b" "), p.decode("utf-8", "backslashreplace")[len(d) + 1:]
        if m[:2] != [b"100644", b"blob"] or not re.fullmatch(nm, n):
            bad.append("%s — 정한 파일 이름 · 꼴이 아니다" % ascii(n)); continue
        b = git("cat-file", "blob", m[2].decode())
        try:
            t = b.decode("utf-8")
        except UnicodeDecodeError as x:
            bad.append("%s:%d — UTF-8 글이 아니다" % (n, b.count(b"\n", 0, x.start) + 1)); continue
        ls = t.split("\n")
        if ls[-1] == "":
            ls.pop()
        if n == "RAW_SHA256SUMS":
            raw = ls
        else:
            has[n] = hashlib.sha256(b).hexdigest()
        bad += ["%s:%d — 정한 글자 밖 %s" % (n, k, " ".join(odd(l))) for k, l in enumerate(ls, 1) if odd(l)]
        if n.endswith(".json"):
            try:
                if not isinstance(json.loads(t, parse_constant=nan, object_pairs_hook=one), (dict, list)):
                    raise ValueError(n)
            except ValueError:
                bad.append("%s — JSON 으로 안 읽힌다 (같은 키 두 번 · 묶음이 아닌 글도)" % n)
        if re.fullmatch(vw, n):
            out.append("== %s (%d 줄)" % (n, len(ls)))
            out += ["%s:%d  %s" % (n, k, l.replace("\\", "\\\\").replace("\r", "\\r").replace("\t", "\\t")) for k, l in enumerate(ls, 1)]
        else:
            hid.append(n)
    if raw is None or sorted(raw) != sorted("%s  %s" % (h, n) for n, h in has.items()):
        bad.append("RAW_SHA256SUMS — 회수 폴더의 다른 파일 다와 하나씩 맞지 않는다 (이름 · sha256 · 줄 수)")
    if not out:
        bad.append("보일 로그가 하나도 없다 — 회수 폴더 꼴이 아니다")
    if bad:
        print("⛔ 회수 폴더가 정한 꼴 밖이다 (%d 곳) — push 안 함 (이 화면을 이 세션에 붙여 주세요)" % len(bad))
        print("\n".join("  " + x for x in bad[:40]) + ("\n  … +%d" % (len(bad) - 40) if len(bad) > 40 else ""))
        return 1
    print("\n".join(out))
    print("== 안 보인 파일 %d 개 (기계가 쓴 정한 꼴 — 글자 그대로 검사만 했다): %s" % (len(hid), " ".join(hid)))
    return 0
try:
    sys.exit(main(*sys.argv[1:]))
except Exception as e:
    print("⛔ 마지막 문 오류 (%s) — push 안 함" % type(e).__name__); sys.exit(2)'
SJ='# θV1-봉인 칸 (회수 블록 · GM P2-c) — <봉인> <드라이버 sha256> <체크포인트 sha256> : 같은 키 두 번 없음 · 최상위 driver_sha256 · calc 의 checkpoint_sha256 · checkpoint (sha256 · source loaded_calc) · loaded_checkpoint_sha256 (0 같음 · 1 다름 · 2 오류 — annotation 같은 사본 칸은 안 본다)
import json, re, sys
def nodup(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError("같은 키 두 번")
        d[k] = v
    return d
try:
    s, drv, ck = sys.argv[1:4]
    if not all(re.fullmatch("[0-9a-f]{64}", x) for x in (drv, ck)):
        raise ValueError("핀 꼴")
    with open(s, encoding="utf-8") as fh:
        d = json.load(fh, object_pairs_hook=nodup)
except Exception as e:
    print("⛔ 봉인 JSON 을 못 읽었다 (%s — 같은 키 두 번 · 깨진 JSON · 핀 꼴)" % type(e).__name__); sys.exit(2)
c = d.get("calc") if isinstance(d, dict) else None
k = c.get("checkpoint") if isinstance(c, dict) else None
bad = [n for n, ok in (("최상위 driver_sha256", isinstance(d, dict) and d.get("driver_sha256") == drv),
                       ("calc.checkpoint_sha256", isinstance(c, dict) and c.get("checkpoint_sha256") == ck),
                       ("calc.checkpoint", isinstance(k, dict) and k.get("sha256") == ck and k.get("source") == "loaded_calc"),
                       ("calc.loaded_checkpoint_sha256", isinstance(c, dict) and c.get("loaded_checkpoint_sha256") == ck)) if not ok]
if bad:
    print("⛔ 봉인 칸이 핀 · 원장과 다르다 (%s)" % " · ".join(bad)); sys.exit(1)'
CR='# θV1-기록 봉인 (회수 · push · 판정 블록 같은 글 · GU U4 · Codex GT P1-4 · 사용자 12-21) — <카드 JSON> <런 이름> <봉인 sha256> : 카드 최상위에 V1_기록_봉인 으로 시작하는 키가 꼭 하나 · 그 값의 런 · 봉인_sha256 이 글이고 주어진 둘과 같다 · status 칸이 있으면 active 여야 한다 (GV · agy GU P2-6) — 카드의 다른 칸에 해시가 있어도 안 본다 (0 같음 · 1 다름 · 2 오류 — 같은 키 두 번 · 못 읽음 · 꼴)
import json, re, sys
def nodup(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError("같은 키 두 번")
        d[k] = v
    return d
try:
    p, rn, sh = sys.argv[1:4]
    if not (re.fullmatch("gbthv1_[0-9]{8}_[0-9]{6}", rn) and re.fullmatch("[0-9a-f]{64}", sh)):
        raise ValueError("인자 꼴")
    with open(p, encoding="utf-8") as fh:
        d = json.load(fh, object_pairs_hook=nodup)
    ks = [k for k in d if k.startswith("V1_기록_봉인")] if isinstance(d, dict) else []
    if len(ks) != 1:
        raise ValueError("V1_기록_봉인 키 %d 개" % len(ks))
    v = d[ks[0]]
    r, s, st = (v.get("런"), v.get("봉인_sha256"), v.get("status", "active")) if isinstance(v, dict) else (None, None, None)
    if not (isinstance(r, str) and isinstance(s, str)):
        raise ValueError("런 · 봉인_sha256 꼴")
except Exception as e:
    print("⛔ 카드 V1_기록_봉인 을 못 읽었다 (%s — 키가 꼭 하나 · 런 · 봉인_sha256 글 · 같은 키 두 번 없음)" % type(e).__name__); sys.exit(2)
bad = [n for n, ok in (("런", r == rn), ("봉인_sha256", s == sh), ("status", st == "active")) if not ok]
if bad:
    print("⛔ 카드 V1_기록_봉인 과 다르다 (%s)" % " · ".join(bad)); sys.exit(1)'
{ ( set +f +C && IFS=$' \t\n' && shopt -u nocasematch nullglob failglob nocaseglob && { unset -v GLOBIGNORE GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM GIT_CONFIG_NOSYSTEM 2>/dev/null && LEV=$(git rev-parse --local-env-vars 2>/dev/null) && [ -n "$LEV" ] && unset -v $LEV 2>/dev/null || { echo "⛔ 부른 셸의 GLOBIGNORE · GIT_* 를 못 풀었다 (읽기 전용 · git 이 안 돎) — 새 셸에서 다시"; false; }; } && TD=$(mktemp -d) && readonly TD && FR=refs/gbthv1/fetch-col-${TD##*/} && srx() { local v; [ -n "$1" ] || return 0; v=$(git -C "$1" for-each-ref --format='%(objectname)' "$2" 2>/dev/null) || { echo "⚠ 이 세션 전용 ref $2 를 못 읽었다 — 남았는지 모른다 (이 화면을 보내 주세요)"; return 0; }; [ -n "$v" ] || return 0; [ -n "$3" ] && git -C "$1" update-ref -d "$2" "$3" 2>/dev/null && return 0; echo "⚠ 이 세션 전용 ref $2 를 못 지웠다 (지금 ${v:0:12} · 받은 값 ${3:-모름}) — 남겨 둔다 (이 화면을 보내 주세요)"; } && trap 'srx "${GF:-}" "$FR" "${XF:-}"; rm -rf -- "$TD"' EXIT && mkdir "$TD/raw" "$TD/raw/seal" "$TD/raw/log" "$TD/out" \
 && h64() { local o; [ -f "$1" ] && [ ! -L "$1" ] && o=$(sha256sum < "$1") && o=${o%% *} && [[ $o =~ ^[0-9a-f]{64}$ ]] && printf '%s' "$o"; } \
 && gv() { printf '%s\n' "$GV" > "$2/gv.py" && python3 -I -c 'import io, sys; sys.stdout = io.TextIOWrapper(sys.stdout.buffer, "utf-8"); del sys.argv[0]; exec(compile(open(sys.argv[0], encoding="utf-8").read(), "gv", "exec"))' "$2/gv.py" "$W" "$1" "$DST" "$NMR" "$VWR" > "$2/view"; } \
 && reg() { { [ ! -e "$1" ] && [ ! -L "$1" ]; } || { [ -f "$1" ] && [ ! -L "$1" ] && [ -r "$1" ]; }; } \
 && gq() { local m=${2#"$HOME"/}; m=${m//\/\//\/}; { [ ! -e "$2" ] && [ ! -L "$2" ]; } && return 1; reg "$2" || { echo "⛔ 이력 파일을 못 읽었다 (~/$m — 일반 파일 · 링크 아님 · 읽기 권한 — 성공 기록이 있는지 모른다) — 회수하지 않는다 (이 화면을 보내 주세요)"; exit 1; }; LC_ALL=C grep -aqE -- "$1" "$2"; case $? in 0) return 0;; 1) return 1;; esac; echo "⛔ 이력 파일을 못 읽었다 (~/$m — grep 읽기 오류 · 성공 기록이 있는지 모른다) — 회수하지 않는다 (이 화면을 보내 주세요)"; exit 1; } \
 && echo "== ① V1 런 끝 확인 — ~/work/runs · gbthv1 폴더 · out 을 다 읽을 수 있음 (못 읽음 ≠ 없음) · 무효 런 (VOID) 먼저 — 폴더 · out · 봉인 (링크 아님 · 일반 파일 · 전체 sha256 = 기록) 이 그대로 · 봉인된 gbthv1 폴더 하나 (무효 런은 빼고 세고 회수하지 않는다 · 이 봉인이 무효 봉인이면 멈춤) · 봉인 없이 성공 기록만 남은 폴더 없음 · tmux · 실행기 없음 · STOPPED.txt 없음 (깨진 링크도) · 사본 한 번 (이 뒤 검사 · 가림 · 커밋은 사본만) · done.txt = RC=0 한 줄 · 봉인 = 옆 .sha256 = progress · 입력 · 드라이버 · 실행기 · 코드 사본 = 핀 (node.txt 전체 줄 · 줄 하나씩) · 봉인 칸 (최상위 드라이버 · calc 체크포인트 셋 = 원장 · 같은 키 없음) · 이름 조회 (계정 · 호스트 · 짧은 이름 · 주소) · 봉인 안 경로" \
 && { { [ ! -e "$HOME/work/runs" ] && [ ! -L "$HOME/work/runs" ]; } || { [ -d "$HOME/work/runs" ] && [ -r "$HOME/work/runs" ] && [ -x "$HOME/work/runs" ]; } || { echo "⛔ ~/work/runs 를 못 읽는다 (폴더 아님 · 읽기 · 찾기 권한 — 봉인된 폴더가 있는지 모른다) — 회수하지 않는다 (이 화면을 보내 주세요)"; exit 1; }; } \
 && seen() { [ -d "$1" ] && [ -r "$1" ] && [ -x "$1" ] && { { [ ! -e "$1/out" ] && [ ! -L "$1/out" ]; } || { [ -d "$1/out" ] && [ -r "$1/out" ] && [ -x "$1/out" ]; }; } && reg "$1/done.txt" && reg "$1/out/progress.txt"; } \
 && { for d in "$HOME"/work/runs/gbthv1_*; do { [ -d "$d" ] || [ -L "$d" ]; } || continue; seen "$d" || { echo "⛔ 못 읽는 gbthv1 폴더가 있다 (~/work/runs/${d##*/} — 깨진 링크 · 폴더 · out · done.txt · progress.txt 의 읽기 · 찾기 권한 — 봉인이 있는지 모른다) — 회수하지 않는다 (이 화면을 보내 주세요)"; exit 1; }; done; } \
 && { while IFS=' ' read -r a b; do [ -n "$a" ] || continue; f=$HOME/work/runs/$a/out/v1_uma_energies.json; { [[ $a =~ ^gbthv1_[0-9]{8}_[0-9]{6}$ ]] && [ ! -L "$HOME/work/runs/$a" ] && [ ! -L "$HOME/work/runs/$a/out" ] && [ -f "$f" ] && [ ! -L "$f" ] && [ "$(h64 "$f")" = "$b" ]; } || { echo "⛔ 무효 런 ~/work/runs/$a 의 봉인이 기록한 무효 봉인이 아니다 (폴더 · 봉인 없음 · 폴더 · out · 봉인이 링크 · 일반 파일 아님 · 전체 sha256 다름 · 이름 꼴 — 무효 런은 지우지 않고 둔다 · 카드 개정 5 · 사용자 12-18) — 회수하지 않는다 (이 화면을 보내 주세요)"; exit 1; }; done <<< "$VOID"; } \
 && vseal() { local a b v="" c=0; while IFS=' ' read -r a b; do [ -n "$a" ] && [ "$a" = "$1" ] && { v=$b; c=$((c + 1)); }; done <<< "$VOID"; [ "$c" = 1 ] && [[ $v =~ ^[0-9a-f]{64}$ ]] && printf '%s' "$v"; return 0; } \
 && { JD=""; NS=0; for f in "$HOME"/work/runs/gbthv1_*/out/v1_uma_energies.json; do [ -e "$f" ] || [ -L "$f" ] || continue; d=${f%/out/v1_uma_energies.json}; n=${d##*/}; v=$(vseal "$n"); if [ -n "$v" ]; then { [ ! -L "$d" ] && [ ! -L "$d/out" ] && [ -f "$f" ] && [ ! -L "$f" ] && [ "$(h64 "$f")" = "$v" ]; } || { echo "⛔ 무효 런 ~/work/runs/$n 의 봉인이 기록한 무효 봉인이 아니다 (일반 파일 · sha256) — 회수하지 않는다 (이 화면을 보내 주세요)"; exit 1; }; echo "  무효 런 ~/work/runs/$n (봉인 ${v:0:16}… · 카드 개정 5 · 사용자 12-18) — 회수하지 않는다 · 빼고 센다"; continue; fi; NS=$((NS + 1)); JD=$d; done; [ "$NS" = 1 ] || { echo "⛔ 봉인된 gbthv1 폴더가 하나가 아니다 (무효 런은 빼고 센다 · 0 = 아직이거나 멈춤 — 감시 화면의 판정 · ⚠ 줄을 보내 주세요 · 2 이상 = 봉인이 둘)"; false; }; } \
 && okrec() { gq '^RC=0([^0-9]|$)' "$1/done.txt" || [ -e "$1/out/v1_uma_energies.json.sha256" ] || [ -L "$1/out/v1_uma_energies.json.sha256" ] || gq '^verdict=봉인 끝' "$1/out/progress.txt"; } \
 && { for d in "$HOME"/work/runs/gbthv1_*/; do [ ! -d "$d" ] || [ -e "$d/out/v1_uma_energies.json" ] || [ -L "$d/out/v1_uma_energies.json" ] || ! okrec "$d" || { echo "⛔ 봉인 없이 성공 기록이 남은 gbthv1 폴더가 있다 (~/work/runs/$(basename "$d") — done.txt RC=0 · 옆 .sha256 · progress '봉인 끝' 가운데 하나 · 봉인이 사라졌을 수 있다) — 회수하지 않는다 (이 화면을 보내 주세요)"; exit 1; }; done; } \
 && ID=${JD##*/gbthv1_} \
 && { [[ "$ID" =~ ^[0-9]{8}_[0-9]{6}$ ]] || { echo "⛔ 런 ID 를 못 읽었다"; false; }; } && { ! ( while IFS=' ' read -r a b; do [ "$a" = "gbthv1_$ID" ] && exit 0; done <<< "$VOID"; exit 1 ) || { echo "⛔ 런 $ID 는 무효 목록에 있다 (카드 개정 5 · 사용자 12-18) — 회수하지 않는다"; false; }; } && echo "  런 $ID · ~/work/runs/gbthv1_$ID" \
 && { [ ! -L "$JD" ] && [ ! -L "$JD/out" ] && [ ! -L "$JD/in" ] || { echo "⛔ 회수할 런 폴더 · out · in 가운데 링크가 있다 (~/work/runs/gbthv1_$ID — 실행기는 링크를 안 만든다 · GT V9) — 회수하지 않는다 (이 화면을 보내 주세요)"; false; }; } \
 && { ! tmux has-session -t =gbthv1 2>/dev/null || { echo "⛔ tmux gbthv1 이 아직 있다 — 끝난 뒤 다시"; false; }; } \
 && { P=$(head -1 "$JD/run.pid" 2>/dev/null); A=$(tr '\0' '\n' 2>/dev/null < "/proc/${P:-0}/cmdline"); ! { [ -n "$P" ] && kill -0 "$P" 2>/dev/null && grep -qx -- --run <<< "$A" && grep -qxF "$ID" <<< "$A"; } || { echo "⛔ 실행기 (PID $P) 가 아직 돈다 — 끝난 뒤 다시"; false; }; } \
 && { { [ ! -e "$JD/STOPPED.txt" ] && [ ! -L "$JD/STOPPED.txt" ]; } || { echo "⛔ STOPPED.txt 가 있다 (깨진 링크도 — 실행기는 일반 파일로만 쓴다) — 회수하지 않는다 (감시 화면을 보내 주세요)"; false; }; } \
 && for f in out/v1_uma_energies.json out/v1_uma_energies.json.sha256 done.txt node.txt gates.txt chain.log run.log preflight.log out/progress.txt gpumem.csv gpu_ours.csv gpu_util.csv out/progress.json; do
      case $f in out/v1_uma_energies.json*) d=seal;; *) d=log;; esac
      if [ -L "$JD/$f" ]; then echo "⛔ 기록이 링크다: $f — 회수하지 않는다"; exit 1
      elif [ -f "$JD/$f" ]; then cp -- "$JD/$f" "$TD/raw/$d/${f#out/}" || exit 1
      else case $f in gpumem.csv|gpu_ours.csv|gpu_util.csv|out/progress.json) ;; *) echo "⛔ 파일 없음: $f"; exit 1;; esac; fi
    done \
 && echo "  사본 $(find "$TD/raw" -type f | wc -l) 파일 — 이 뒤 검사 · 가림 · 커밋은 이 사본만" \
 && { python3 -I -c 'import re, sys; T = rb"[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9][+-](0[0-9]|1[0-4])[0-5][0-9]"; sys.exit(0 if re.fullmatch(rb"RC=0 WALL_S=[0-9]+ START=" + T + rb" END=" + T + rb" PREFLIGHT_RC=0 DRIVER_RC=0\n", open(sys.argv[1], "rb").read()) else 1)' "$TD/raw/log/done.txt" || { echo "⛔ done.txt 가 종료 상태 한 줄 'RC=0 … PREFLIGHT_RC=0 DRIVER_RC=0' 이 아니다 (파일 전체가 꼭 그 한 줄 · 끝 줄바꿈 · START · END 는 실행기 꼴 YYYY-mm-ddTHH:MM:SS±hhmm — RC 가 둘 · 다른 RC · 덧붙은 글 · 끝나지 않은 줄 · 시각 꼴 · GP P2-1 · GQ P3)"; false; }; } \
 && { S1=$(h64 "$TD/raw/seal/v1_uma_energies.json") || { echo "⛔ 봉인 사본의 sha256 을 못 냈다 (일반 파일 · 링크 아님 · sha256sum 종료 0 · 64 자 16 진 — GT V11)"; false; }; } \
 && { [ "$(cat "$TD/raw/seal/v1_uma_energies.json.sha256")" = "$S1  v1_uma_energies.json" ] || { echo "⛔ 봉인 sha256 ≠ 옆 .sha256"; false; }; } \
 && { ! ( while IFS=' ' read -r a b; do [ -n "$b" ] && [ "$b" = "$S1" ] && exit 0; done <<< "$VOID"; exit 1 ) || { echo "⛔ 이 봉인 (${S1:0:16}…) 은 무효 런의 봉인이다 (카드 개정 5 · 사용자 12-18) — 회수하지 않는다 (이 화면을 보내 주세요)"; false; }; } \
 && { grep -qx "sealed_sha256=$S1" "$TD/raw/log/progress.txt" && grep -qx 'verdict=봉인 끝' "$TD/raw/log/progress.txt" || { echo "⛔ progress.txt 가 이 봉인을 가리키지 않는다"; false; }; } \
 && { ( cd "$JD/in" && printf '%s\n' "$PIN_IN" | sha256sum -c --quiet - ) || { echo "⛔ 런의 입력 사본 ≠ 핀"; false; }; } \
 && { NT=$TD/raw/log/node.txt && [ "$(grep -c '^commit ' "$NT")" = 1 ] && grep -qxE "commit [0-9a-f]{40} · 드라이버 sha256 $DRV_SHA" "$NT" && [ "$(grep -c '^실행기 sha256 ' "$NT")" = 1 ] && grep -qx "실행기 sha256 $RUN_SHA" "$NT" && [ "$(grep -c '^코드 사본 sha256 목록 ' "$NT")" = 1 ] && grep -qx "코드 사본 sha256 목록 $CODE_SHA (블록 핀 · 시작 직전 다시 대조)" "$NT" && [ "$(grep -c 'MODE=' "$NT")" = 1 ] && grep -qxE 'MODE=v1-run PLANE=- CPU=[0-9]+ HF_HUB_OFFLINE=1' "$NT" || { echo "⛔ node.txt 의 판 · 드라이버 · 실행기 · 코드 사본 sha256 (또는 MODE) 이 핀과 다르다 (전체 줄 · 줄마다 꼭 하나)"; false; }; } \
 && { python3 -I -c "$SJ" "$TD/raw/seal/v1_uma_energies.json" "$DRV_SHA" "$CK" || { [ $? = 1 ] && echo "⛔ 봉인의 최상위 드라이버 · calc 체크포인트 칸 ≠ 핀 · 원장 ${CK:0:16}… — 회수하지 않는다 (이 화면을 보내 주세요)"; false; }; } \
 && { AC=$(id -un 2>/dev/null) && [ -n "$AC" ] || { echo "⛔ 계정 이름 조회 (id -un) 실패 — 누출 검사를 못 하니 회수하지 않는다 (이 화면을 보내 주세요)"; false; }; } \
 && { HN=$(hostname 2>/dev/null || uname -n 2>/dev/null) && [ -n "$HN" ] || { echo "⛔ 호스트 이름 조회 (hostname · uname -n) 실패 — 누출 검사를 못 하니 회수하지 않는다 (이 화면을 보내 주세요)"; false; }; } \
 && { HS=$(hostname -s 2>/dev/null) && [ -n "$HS" ] || { echo "⛔ 짧은 호스트 이름 조회 (hostname -s) 실패 — 누출 검사를 못 하니 회수하지 않는다 (이 화면을 보내 주세요)"; false; }; } \
 && { IPS=$(hostname -I 2>/dev/null) && [ -n "${IPS//[[:space:]]/}" ] || { echo "⛔ 주소 조회 (hostname -I) 실패 또는 빈 결과 — 누출 검사를 못 하니 회수하지 않는다 (이 화면을 보내 주세요)"; false; }; } \
 && HP=$(cd "$HOME" && pwd -P) && GH=$(getent passwd "$AC" | cut -d: -f6) \
 && PV=("$HOME" "$HP" "$GH" "${USER:-} $AC" "$HN $HS ${HN%%.*}" "$IPS") \
 && { python3 -I -c "$RX" scan "${PV[@]}" "$TD/raw/seal/v1_uma_energies.json" || { [ $? = 1 ] && echo "⛔ 봉인 안에 홈 경로 · 계정 · 호스트 · IP 가 있다 — 봉인은 고치지 않는다 (sha256 이 바뀐다) · 커밋 안 함 · 이 화면을 보내 주세요"; false; }; } \
 && echo "  ✓ 봉인 sha256 ${S1:0:16}… · RC=0 · 입력 · 드라이버 · 실행기 · 코드 사본 · 체크포인트 = 핀 · 봉인 칸 · 이름 조회 · 봉인 안 홈 경로 · 계정 · 호스트 · IP 없음" \
 && echo "== ② worktree ~/work/wt_gbth (진짜 worktree · 깨끗함) · 로컬 회수 ref refs/gbthv1/collect/<ID> 없음 · $B 끝으로 (이 세션 전용 ref · 받은 SHA 로만 · 남으면 끝날 때 그 값일 때만 지움) · node.txt 의 판 = origin 의 조상 · 카드 V1_기록_봉인 (origin 끝의 카드 · 런 · 봉인_sha256) = 이 런 · 이 봉인 · 목적 폴더 없음" \
 && DST=db/raw/dem_req03_gb_theta_v1_kgy_$ID \
 && { ! git -C "$W" rev-parse -q --verify "refs/gbthv1/collect/$ID" > /dev/null 2>&1 || { echo "⛔ 로컬 회수 ref refs/gbthv1/collect/$ID 가 이미 있다 — 앞 회수의 push 블록 (§4-1 · 그때 찍힌 DG) 을 쓰거나, 처음부터 다시 하려면 git -C ~/work/wt_gbth update-ref -d refs/gbthv1/collect/$ID 뒤 이 블록을 다시 (push 안 함)"; false; }; } \
 && { { TW=$(git -C "$W" rev-parse --show-toplevel 2>/dev/null) && [ "$TW" = "$(cd "$W" && pwd -P)" ] && ST=$(git -C "$W" status --porcelain 2>/dev/null) && [ -z "$ST" ]; } || { echo "⛔ ~/work/wt_gbth 가 없거나 (git worktree 아님) 커밋 안 된 변경이 있다"; false; }; } \
 && { GF=$W; git -C "$W" fetch -q origin "+refs/heads/$B:$FR"; RF=$?; XF=$(git -C "$W" for-each-ref --format='%(objectname)' "$FR"); [ "$RF" = 0 ] && C0=$(git -C "$W" rev-parse -q --verify "$FR^{commit}") || { echo "⛔ origin $B 를 못 받았다 (이 세션 전용 ref)"; false; }; } \
 && { SC=$(sed -n 's/^commit \([0-9a-f]\{40\}\) · 드라이버 sha256 [0-9a-f]\{64\}$/\1/p' "$TD/raw/log/node.txt") && git -C "$W" merge-base --is-ancestor "$SC" "$C0" || { echo "⛔ node.txt 의 판 (commit) 이 origin $B 의 조상이 아니다 — 실행 판을 모른다 · 회수하지 않는다 (이 화면을 보내 주세요)"; false; }; } \
 && { git -C "$W" cat-file blob "$C0:$CARD" > "$TD/card.json" && python3 -I -c "$CR" "$TD/card.json" "gbthv1_$ID" "$S1" || { echo "⛔ 이 런 · 봉인이 카드 (origin $B 끝) 의 V1_기록_봉인 (런 · 봉인_sha256) 이 아니다 — 회수하지 않는다 (카드 값은 그대로 · 해시를 카드에 더해 통과시키지 않는다 · GU U4 · 이 화면을 보내 주세요)"; false; }; } \
 && git -C "$W" checkout -q --detach "$C0" \
 && { [ ! -e "$W/$DST" ] || { echo "⛔ $DST 가 이미 있다 — 덮지 않는다"; false; }; } \
 && echo "== ③ 가림 — 봉인 · 옆 .sha256 은 바이트 그대로 (사본 = S1) · 실행 기록은 홈 별칭 (HOME · pwd -P · 링크 단계 · getent 홈) 을 ~ 로 · 누출 검사 (글자 그대로 — 홈 경로 · 계정 · 호스트 · IP — IPv4 · IPv6 · 확장형 · 대소문자 · 파일 이름 · JSON 은 푼 문자열도) · RAW_SHA256SUMS = 사본 파일 다" \
 && cp -- "$TD/raw/seal/v1_uma_energies.json" "$TD/raw/seal/v1_uma_energies.json.sha256" "$TD/out/" \
 && { [ "$(h64 "$TD/out/v1_uma_energies.json")" = "$S1" ] && [ "$(cat "$TD/out/v1_uma_energies.json.sha256")" = "$S1  v1_uma_energies.json" ] || { echo "⛔ 봉인 사본 sha256 ≠ S1"; false; }; } \
 && python3 -I -c "$RX" red "${PV[@]}" "$TD/raw/log" "$TD/out" \
 && { grep -qx "sealed_sha256=$S1" "$TD/out/progress.txt" && grep -qx 'verdict=봉인 끝' "$TD/out/progress.txt" || { echo "⛔ 가린 progress.txt 가 이 봉인을 가리키지 않는다"; false; }; } \
 && { python3 -I -c "$RX" scan "${PV[@]}" "$TD/out" || { [ $? = 1 ] && echo "⛔ 가린 뒤에도 남았다 — 커밋 안 함 (이 화면을 보내 주세요)"; false; }; } \
 && { ( cd "$TD/out" && find . -maxdepth 1 -type f ! -name RAW_SHA256SUMS -printf '%f\n' > "$TD/names" && LC_ALL=C sort -o "$TD/names" "$TD/names" && xargs sha256sum < "$TD/names" > RAW_SHA256SUMS && [ "$(wc -l < RAW_SHA256SUMS)" = "$(ls -A | grep -vcx RAW_SHA256SUMS)" ] && sha256sum -c --quiet RAW_SHA256SUMS ) || { echo "⛔ RAW_SHA256SUMS 가 사본 파일 다와 하나씩 맞지 않는다 (find 실패 · 줄 수 · sha256) — 커밋 안 함 (이 화면을 보내 주세요)"; false; }; } \
 && echo "  ✓ $(ls "$TD/out" | wc -l) 파일 · 가림 · 누출 0 · RAW_SHA256SUMS" \
 && echo "== ④ 커밋 ($B) — 올린 목록 = 사본 · 올린 봉인 · progress = S1 · 커밋 대조 (부모 = 받은 판 · 커밋 하나 · 목록 · 바이트 = 사본 · 모드 100644 · 이름 gbthv1 · 메시지 전체)" \
 && mkdir -p "$W/$DST" && cp -- "$TD"/out/* "$W/$DST/" \
 && git -C "$W" add -f -- "$DST" \
 && L=$(ls "$TD/out" | LC_ALL=C sort | sed "s|^|$DST/|") \
 && { [ "$(git -C "$W" diff --cached --name-only | LC_ALL=C sort)" = "$L" ] || { echo "⛔ 올린 목록 ≠ 사본 목록 (gitignore 등) — 커밋 안 함"; false; }; } \
 && { git -C "$W" cat-file blob ":$DST/v1_uma_energies.json" > "$TD/blob" && [ "$(h64 "$TD/blob")" = "$S1" ] && git -C "$W" cat-file blob ":$DST/progress.txt" | grep -qx "sealed_sha256=$S1" || { echo "⛔ 올린 봉인 · progress 가 S1 이 아니다 — 커밋 안 함"; false; }; } \
 && M1="DEM 03 theta V1 (kgy RTX 3090): UMA single-point seal and run records (run $ID, home path redacted)" && M2="Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && M3="Claude-Session: https://claude.ai/code/session_01QtbBQvJTvwH5CtkzA6CTzs" \
 && MSG=$(printf '%s\n\n%s\n\n%s' "$M1" "$M2" "$M3") \
 && vc() { [ "$(git -C "$W" rev-list --parents -n 1 "$1" | wc -w)" = 2 ] && [ "$(git -C "$W" rev-parse -q --verify "$1^")" = "$2" ] && [ "$(git -C "$W" rev-list --count "$2..$1")" = 1 ] || { echo "⛔ ${3}커밋이 받은 판 바로 위 커밋 하나가 아니다 — push 안 함 (이 화면을 보내 주세요)"; return 1; }
      [ "$(git -C "$W" diff-tree --no-commit-id --name-only -r "$1" | LC_ALL=C sort)" = "$L" ] && [ "$(git -C "$W" ls-tree -r --name-only "$1" -- "$DST" | LC_ALL=C sort)" = "$L" ] && ( for f in "$TD"/out/*; do [ "$(git -C "$W" rev-parse "$1:$DST/${f##*/}")" = "$(git -C "$W" hash-object --no-filters -- "$f")" ] || exit 1; done ) || { echo "⛔ ${3}커밋의 파일 · 바이트가 사본과 다르다 — push 안 함 (커밋은 worktree 에 남음 · 이 화면을 보내 주세요)"; return 1; }
      [ "$(git -C "$W" ls-tree -r "$1" -- "$DST" | awk '{print $1}' | LC_ALL=C sort -u)" = 100644 ] || { echo "⛔ ${3}커밋의 파일 모드가 다 100644 (일반 파일) 가 아니다 — push 안 함 (커밋은 worktree 에 남음 · 이 화면을 보내 주세요)"; return 1; }
      [ "$(git -C "$W" log -1 --format='%an|%ae|%cn|%ce' "$1")" = "gbthv1|gbthv1@localhost|gbthv1|gbthv1@localhost" ] && [ "$(git -C "$W" log -1 --format=%B "$1")" = "$MSG" ] || { echo "⛔ ${3}커밋 이름 · 메시지가 gbthv1 · 정한 글이 아니다 — push 안 함 (커밋은 worktree 에 남음 · 이 화면을 보내 주세요)"; return 1; }; } \
 && env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" "${GI[@]}" commit -q -m "$M1" -m "$M2" -m "$M3" \
 && V=$(git -C "$W" rev-parse -q --verify HEAD) && vc "$V" "$C0" "" \
 && echo "== ⑤ 마지막 문 (이 커밋의 파일 = 정한 이름 · 정한 글자 · JSON 꼴 · RAW_SHA256SUMS = 파일 다 — push 블록과 같은 검사 · 아니면 멈춤) · 다이제스트 · 로컬 회수 ref — push 안 함" \
 && { gv "$V" "$TD" || { cat "$TD/view"; echo "⛔ 마지막 문에서 멈췄다 — 로컬 회수 ref 안 적음 (커밋은 worktree 에 남음 · 이 블록을 다시 붙이면 처음부터)"; false; }; } \
 && { git -C "$W" ls-tree -r --full-tree "$V" -- "$DST" > "$TD/tree" && DG=$(h64 "$TD/tree") || { echo "⛔ 다이제스트 (회수 폴더 ls-tree 의 sha256) 를 못 냈다 — push 안 함"; false; }; } \
 && { git -C "$W" update-ref "refs/gbthv1/collect/$ID" "$V" "" || { echo "⛔ 로컬 회수 ref refs/gbthv1/collect/$ID 를 못 적었다 (그새 생겼다) — push 안 함 (이 화면을 보내 주세요)"; false; }; } \
 && echo "  ✓ 로컬 회수 커밋 $V (부모 ${C0:0:12} · origin 에 안 올림) · ref refs/gbthv1/collect/$ID" \
 && echo "  폴더 $DST · 파일 $(ls "$TD/out" | wc -l | tr -d ' ') · $(cat "$TD"/out/* | wc -c | tr -d ' ') B" \
 && echo "  다이제스트 DG $DG (git ls-tree -r --full-tree <커밋> -- $DST 의 sha256)" \
 && echo "  다음 = push 블록 (§4-1) — 실행 기록 글 (.log · .txt) 을 커밋에서 다 보여 주고, 읽은 뒤 확인 여덟 글자를 치면 올린다 (여기서는 내용을 안 찍는다)" \
 && echo "→ push 블록 (§4-1) 앞에: ID=$ID DG=$DG" ) || { echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (push 안 함 · 로컬 회수 ref 는 ⑤ 끝에서만 적힌다 — 같은 블록을 처음부터 다시)"; false; }; }
```

## 4-1. push 블록 (kgy · 회수 블록 뒤 · 기록을 읽고 확인 여덟 글자)

앞에 §4 끝 줄의 `ID=<ID> DG=<64 자>` 를 붙이고 블록을 붙여요. 실행 기록 글이 다 나오니 위로 넘겨 볼 수 있는 창에서 해 주세요.

- **① 로컬 회수 커밋** — `ID` · `DG` 꼴 · ref `refs/gbthv1/collect/<ID>` 의 커밋이 부모 하나 · 회수 폴더만 더함 · 모드 `100644` · 이름 `gbthv1` · 메시지 전체 · 회수 폴더 다이제스트 = `DG`.
- **② 마지막 문 · 글자 그대로 검사 · 기록 읽기 · 확인 글자** — §4 ⑤ 와 같은 `GV` 가 그 커밋을 다시 봐요 (옛 회수 블록으로 만든 커밋에는 이 검사가 없었어요). 어긋나면 자리만 찍고 멈춰요.
  이어서 그 커밋의 파일을 하나씩 임시 폴더로 꺼내 §4 ③ 과 **같은 글** (`RX`) 의 글자 그대로 검사를 돌려요 — 이름 · 내용 · JSON 은 푼 문자열까지, 화면에 안 보이는 봉인 · JSON · 표도요.
  홈 · 계정 · 호스트 · 주소를 못 읽거나 하나라도 걸리면 종류와 파일 이름만 찍고, 기록을 보여 주지 않고 멈춰요.
  넘으면 자유 형식 기록 (`.log` · `.txt`) 을 커밋에서 바로 **자르지 않고** `파일:줄  글` 로 다 보여 줘요 (CR · 탭 · 역슬래시는 `\r` · `\t` · `\\`). 봉인 · JSON · CSV · 해시 목록은 이름만 나와요 — **값은 안 보여요**.
  끝까지 찍혔을 때만 **여덟 글자** (보여 준 글의 sha256 앞 여덟) 를 내요. 읽고 공개 저장소에 두면 안 되는 것이 없으면 그 글자를 치고 Enter. 다른 글자나 입력 끝이면 push 하지 않아요 (빈 줄은 다시 기다려요). 이상한 줄이 있으면 그냥 다른 글자를 치고 `로그 이상 <파일:줄>` 만 알려 주세요.
- **③ 받기 · 다시 대조** — 이 세션 전용 ref 로 origin 끝을 받아요. 회수 폴더가 이미 있으면 멈춰요 (다이제스트가 같으면 *'이미 올라간 것'*) · 받은 끝이 로컬 커밋의 부모를 품어야 하고 (가지가 다시 쓰이지 않음) · **받은 끝의 카드** `V1_기록_봉인` 이 이 런 · 이 봉인 · `active` 여야 해요 (§4 ② 와 같은 글 `CR`).
  origin 이 앞섰으면 그 끝 위에 같은 회수 폴더로 커밋 하나를 다시 만들어 (같은 이름 · 메시지 · 다이제스트 · 훅 없음) ① 과 같은 꼴 검사를 해요.
- **④ 보내는 곳 → push → 다시 읽기** — `git remote get-url --all origin` 과 `--push --all` 이 저마다 성공하고 한 줄이고 우리 GitHub 저장소일 때만 보내요 (2 단계 push 블록과 같은 글 `ours` · 아니면 주소를 찍지 않고 멈춰요).
  대조한 커밋의 SHA 하나만 `--force-with-lease=<가지>:<방금 본 끝>` 으로 올려요 — 늘 그 끝의 바로 위라 덮어쓰기가 아니고, 그새 원격이 움직였으면 거절돼요. 태그는 안 보내요.
  올린 뒤 `ls-remote` 로 원격 끝을 다시 읽어 (`rb`) 보낸 SHA 와 같을 때만 로컬 회수 ref 를 지워요. 인증을 묻는 마지막 줄이라 뒤에 다른 줄이 없어요.

**멈췄으면** — ④ 앞이면 원격은 그대로예요. ④ 의 `⛔ 보낼 곳이 …` 는 `origin` 주소가 우리 저장소 하나로 안 읽힌 거예요 — 아무것도 안 보냈으니 화면을 보내 주세요. push 가 실패했으면 (인증 · `stale info`) 이 블록만 다시 붙여요 — 로컬 회수 ref 가 남아 있어요.
**`⚠` 줄은 멈춘 것이 아니에요** — `⚠ push 는 받아들여졌다 …` 는 올라갔는데 원격 끝을 다시 읽어 확인하지 못한 거예요 (그새 다른 커밋이 얹혀도 이래요). 다시 붙이지 말고 화면을 보내 주세요 (로컬 회수 ref 는 남겨 둬요). `✅ 올렸다` 다음의 `⚠ 로컬 회수 ref … 만 못 지웠다` 는 정리만 남은 거예요.
그래도 다시 붙였으면 ③ 에서 *'이미 올라간 것'* 으로 멈춰요 (두 번 안 올라가요).

```bash
set +H
# push (kgy · 회수 블록 §4 뒤) — §4 가 만든 로컬 회수 커밋 (refs/gbthv1/collect/<ID>) 을 다시 대조하고 · 정한 파일 이름 · 정한 글자 밖이거나 홈 경로 · 계정 · 호스트 · IP 가 남았으면 멈추고 (회수 때와 같은 검사) · 실행 기록 글 (.log · .txt) 을 다 보여 준 뒤 (확인 여덟 글자를 쳐야 이어감 · 봉인 · JSON · 표는 안 보임) 그 회수 폴더를 그 내용 그대로 우리 GitHub 저장소 (origin 이 거기 하나일 때만) 에 · 앞에 §4 끝 줄의 ID=… DG=… 를 주고 · 인증을 물으면 넣어 주세요
B=claude/friendly-meitner-lldvar; W=$HOME/work/wt_gbth; CARD=db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json; ID=${ID:?런 ID (§4 끝 줄 ID=…)}; DG=${DG:?회수 폴더 다이제스트 64 자 (§4 끝 줄 DG=…)}; GI=(-c user.name=gbthv1 -c user.email=gbthv1@localhost -c author.name=gbthv1 -c author.email=gbthv1@localhost -c committer.name=gbthv1 -c committer.email=gbthv1@localhost -c commit.gpgsign=false)
NMR='v1_uma_energies\.json(?:\.sha256)?|(?:done|node|gates|progress)\.txt|(?:chain|run|preflight)\.log|(?:gpumem|gpu_ours|gpu_util)\.csv|progress\.json|RAW_SHA256SUMS'; VWR='[^/]*\.(?:txt|log)'
GV='# 회수 폴더 마지막 문 · 보기 (GV · 두 push 블록 같은 글 · 사용자 12-22) — <저장소> <커밋> <회수 폴더> <파일 이름 규칙> <보일 이름 규칙> : 그 커밋의 파일을 읽어 정한 이름 · 정한 글자 · JSON 꼴 · RAW_SHA256SUMS = 파일 다 를 보고, 자유 형식 로그를 통째로 찍는다 (0 다 찍음 · 1 멈춤 · 2 오류)
import hashlib, json, re, subprocess, sys
SYM = "§°±²³¹½·Å×÷ΔΣαβδεθστ–—…′⁻₀₁₂₄₅₆ℹ→↔∈−∓√∥≈≠≡≤≥⏩①②③④⑤⑥⑦⑧⑨⑩⑫⑬ⓐ─▏▎▍▌▋▊▉█⚠⛔✅✓✗⟂⟨⟩"
def odd(t):
    return ["U+%04X" % ord(c) for c in sorted(set(t)) if not (" " <= c <= "~" or c in "\t\r\n" or "\uac00" <= c <= "\ud7a3" or c in SYM)]
def nan(x):
    raise ValueError(x)
def one(kv):
    d = dict(kv)
    if len(d) != len(kv):
        raise ValueError(kv)
    return d
def main(repo, com, d, nm, vw):
    def git(*a):
        return subprocess.run(("git", "-C", repo) + a, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, check=True).stdout
    bad, out, hid, has, raw = [], [], [], {}, None
    for e in git("ls-tree", "-r", "-z", "--full-tree", com, "--", d).split(b"\0"):
        if not e:
            continue
        m, _, p = e.partition(b"\t")
        m, n = m.split(b" "), p.decode("utf-8", "backslashreplace")[len(d) + 1:]
        if m[:2] != [b"100644", b"blob"] or not re.fullmatch(nm, n):
            bad.append("%s — 정한 파일 이름 · 꼴이 아니다" % ascii(n)); continue
        b = git("cat-file", "blob", m[2].decode())
        try:
            t = b.decode("utf-8")
        except UnicodeDecodeError as x:
            bad.append("%s:%d — UTF-8 글이 아니다" % (n, b.count(b"\n", 0, x.start) + 1)); continue
        ls = t.split("\n")
        if ls[-1] == "":
            ls.pop()
        if n == "RAW_SHA256SUMS":
            raw = ls
        else:
            has[n] = hashlib.sha256(b).hexdigest()
        bad += ["%s:%d — 정한 글자 밖 %s" % (n, k, " ".join(odd(l))) for k, l in enumerate(ls, 1) if odd(l)]
        if n.endswith(".json"):
            try:
                if not isinstance(json.loads(t, parse_constant=nan, object_pairs_hook=one), (dict, list)):
                    raise ValueError(n)
            except ValueError:
                bad.append("%s — JSON 으로 안 읽힌다 (같은 키 두 번 · 묶음이 아닌 글도)" % n)
        if re.fullmatch(vw, n):
            out.append("== %s (%d 줄)" % (n, len(ls)))
            out += ["%s:%d  %s" % (n, k, l.replace("\\", "\\\\").replace("\r", "\\r").replace("\t", "\\t")) for k, l in enumerate(ls, 1)]
        else:
            hid.append(n)
    if raw is None or sorted(raw) != sorted("%s  %s" % (h, n) for n, h in has.items()):
        bad.append("RAW_SHA256SUMS — 회수 폴더의 다른 파일 다와 하나씩 맞지 않는다 (이름 · sha256 · 줄 수)")
    if not out:
        bad.append("보일 로그가 하나도 없다 — 회수 폴더 꼴이 아니다")
    if bad:
        print("⛔ 회수 폴더가 정한 꼴 밖이다 (%d 곳) — push 안 함 (이 화면을 이 세션에 붙여 주세요)" % len(bad))
        print("\n".join("  " + x for x in bad[:40]) + ("\n  … +%d" % (len(bad) - 40) if len(bad) > 40 else ""))
        return 1
    print("\n".join(out))
    print("== 안 보인 파일 %d 개 (기계가 쓴 정한 꼴 — 글자 그대로 검사만 했다): %s" % (len(hid), " ".join(hid)))
    return 0
try:
    sys.exit(main(*sys.argv[1:]))
except Exception as e:
    print("⛔ 마지막 문 오류 (%s) — push 안 함" % type(e).__name__); sys.exit(2)'
CR='# θV1-기록 봉인 (회수 · push · 판정 블록 같은 글 · GU U4 · Codex GT P1-4 · 사용자 12-21) — <카드 JSON> <런 이름> <봉인 sha256> : 카드 최상위에 V1_기록_봉인 으로 시작하는 키가 꼭 하나 · 그 값의 런 · 봉인_sha256 이 글이고 주어진 둘과 같다 · status 칸이 있으면 active 여야 한다 (GV · agy GU P2-6) — 카드의 다른 칸에 해시가 있어도 안 본다 (0 같음 · 1 다름 · 2 오류 — 같은 키 두 번 · 못 읽음 · 꼴)
import json, re, sys
def nodup(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError("같은 키 두 번")
        d[k] = v
    return d
try:
    p, rn, sh = sys.argv[1:4]
    if not (re.fullmatch("gbthv1_[0-9]{8}_[0-9]{6}", rn) and re.fullmatch("[0-9a-f]{64}", sh)):
        raise ValueError("인자 꼴")
    with open(p, encoding="utf-8") as fh:
        d = json.load(fh, object_pairs_hook=nodup)
    ks = [k for k in d if k.startswith("V1_기록_봉인")] if isinstance(d, dict) else []
    if len(ks) != 1:
        raise ValueError("V1_기록_봉인 키 %d 개" % len(ks))
    v = d[ks[0]]
    r, s, st = (v.get("런"), v.get("봉인_sha256"), v.get("status", "active")) if isinstance(v, dict) else (None, None, None)
    if not (isinstance(r, str) and isinstance(s, str)):
        raise ValueError("런 · 봉인_sha256 꼴")
except Exception as e:
    print("⛔ 카드 V1_기록_봉인 을 못 읽었다 (%s — 키가 꼭 하나 · 런 · 봉인_sha256 글 · 같은 키 두 번 없음)" % type(e).__name__); sys.exit(2)
bad = [n for n, ok in (("런", r == rn), ("봉인_sha256", s == sh), ("status", st == "active")) if not ok]
if bad:
    print("⛔ 카드 V1_기록_봉인 과 다르다 (%s)" % " · ".join(bad)); sys.exit(1)'
RX='# θV1-가림 (회수 블록 · GL R3 · GM P1-1 · GN P1-1 · GP P1-2 · GV) — red <원본 폴더> <사본 폴더> = 별칭 (HOME · pwd -P · 링크 단계마다 · getent 홈) 을 긴 순서로 글자 그대로 ~ 로 · scan <파일|폴더> = 별칭 · 계정 · 호스트 · IP 가 글자 그대로 남았나 — 파일 글 · 파일 이름 · JSON 은 문자열을 풀어서도 (0 없음 · 1 남음 · 2 오류 · 종류와 파일 이름만 찍는다 · 서식은 풀지 않는다 — 회수 검사 계약 1 · 4)
import bisect, ipaddress, json, os, re, sys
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
def addr(w):
    try:
        return ipaddress.ip_address(w)
    except ValueError:
        return None
def strs(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, (list, tuple)):
        for v in x:
            yield from strs(v)
# ── IPv6 꼴 찾기 — 두 회수 블록 · 두 push 블록이 바이트까지 같은 글 (agy GV P1-1 · P2-2) · 바이트를 받아 토막마다 처음 걸린 자리를 준다
# 16 진 · 콜론 · 점 토막을 콜론 · 점에서 다 자르고, 넷보다 긴 16 진 마디는 앞 넷 · 뒤 넷에서도 잘라 (글이 바로 붙은 주소) 그 조각을 ipaddress 로 본다 (조각은 45 자 안 — IPv6 글의 최대).
# 빼는 것 둘 — `::` 하나뿐인 것 · 콜론이 꼭 둘인 C++ · Fortran 이름 토막 (cpp)
HX, G5, AN, AW, N0 = (re.compile(x) for x in (rb"[0-9A-Fa-f:.]+", rb"[0-9A-Fa-f]{5,}", rb"[A-Za-z0-9]", rb"[A-Za-z0-9_]", rb"[0-9]"))
def v6(c):
    try:
        ipaddress.IPv6Address(c.decode("ascii"))
    except ValueError:
        return False
    return True
def cpp(b, i, j, k):  # 콜론이 꼭 둘인 조각 [i, j) 이 이름 `a::b` 의 토막인가 (k = `::` 자리) — 양쪽 낱말이 숫자로 시작하지 않고 (이름은 숫자로 시작하지 못한다), 왼쪽이 영문자나 숫자에 바로 붙었거나 16 진 글자뿐인 PyTorch 이름 (c10 · c10d) 의 오른쪽이 붙은 것
    a = k
    while a and AW.match(b, a - 1):
        a -= 1
    if N0.match(b, a, k) or N0.match(b, k + 2):
        return False
    return bool(i and AN.match(b, i - 1)) or (b[a:k] in (b"c10", b"c10d") and bool(AN.match(b, j)))
def v6_run(b, s, e):  # 토막 [s, e) 안에서 처음 걸린 조각의 자리 (없으면 -1) — 넷보다 긴 마디를 넘어가는 조각은 IPv6 일 수 없어 거기서 그친다
    cut = [k for k in range(s, e) if b[k] in b":."]
    g5 = [m.span() for m in G5.finditer(b, s, e)]
    gx = [x for x, _ in g5]
    en = sorted(set(cut + [e] + [x + 4 for x in gx]))
    for i in sorted(set([s] + [k + 1 for k in cut] + [y - 4 for _, y in g5])):
        r = bisect.bisect_left(gx, i)
        lim = min([i + 45] + [x + 4 for x in gx[r:r + 1]])
        for q in range(bisect.bisect_right(en, i), len(en)):
            j = en[q]
            c = b[i:j]
            if j > lim or b":::" in c:
                break
            n, z = c.count(b":"), c.find(b"::")
            if n < 2 or (z < 0 and n < 6) or c == b"::" or not v6(c):
                continue
            if n > 2 or not cpp(b, i, j, i + z):
                return i
    return -1
def v6_at(b):
    out = []
    for m in HX.finditer(b):
        s, e = m.span()
        n = b.count(b":", s, e)
        if n > 5 or (n > 1 and b.find(b"::", s, e) >= 0):   # 아니면 (시각 · MAC …) IPv6 일 수 없다
            k = v6_run(b, s, e)
            if k >= 0:
                out.append(k)
    return out
# ── IPv6 끝
def ips_in(t):
    return v6_at(t.encode("utf-8", "surrogatepass"))
DOTS = re.compile(r"[0-9]+(?:\.[0-9]+)+")
def v4_in(t):
    for m in DOTS.finditer(t):
        f = m.group(0).split(".")
        if any(all(len(o) <= 3 and int(o) <= 255 for o in f[i:i + 4]) for i in range(len(f) - 3)):
            return True
    return False
def jstrs(raw):
    try:
        return list(strs(json.loads(raw, object_pairs_hook=lambda kv: kv)))
    except ValueError:
        return []
def main(mode, home, hp, gh, names, hosts, ips, path, *more):
    al = set()
    for x in (home, hp, gh):
        if not x.startswith("/") or os.path.normpath(x) == "/":
            print("⛔ 홈 경로를 못 읽었다 (HOME · pwd -P · getent passwd)"); return 2
        al.update(hops(x))
    al = sorted(al, key=len, reverse=True)
    mine = [addr(w) for w in ips.split()]
    if not names.split() or not hosts.split() or not mine or None in mine:
        print("⛔ 계정 · 호스트 이름 · 주소를 못 읽었다 (주소는 ipaddress 로 읽혀야)"); return 2
    if mode == "red" and len(more) == 1:
        rx = re.compile("|".join("(?<![A-Za-z0-9._/-])" + re.escape(a) + "(?![A-Za-z0-9._-])" for a in al))
        for f in sorted(os.listdir(path)):
            with open(os.path.join(more[0], f), "xb") as fh:
                fh.write(rx.sub("~", rd(os.path.join(path, f))).encode("utf-8", "surrogateescape"))
        return 0
    if mode != "scan" or more:
        return 2
    fs = [path] if os.path.isfile(path) else [os.path.join(path, f) for f in sorted(os.listdir(path))]
    wd = lambda w: re.compile("(?<![A-Za-z0-9])" + re.escape(w) + "(?![A-Za-z0-9])", re.I)
    nm = [wd(w) for w in set(names.split())]
    hs = [wd(w) for w in set(hosts.split())]
    lit = set(ips.split()) | {str(a) for a in mine} | {a.exploded for a in mine}
    ip = [re.compile("(?<![0-9A-Za-z])" + re.escape(w) + "(?![0-9A-Za-z])", re.I) for w in lit]
    ok_name = re.compile(r"(?<![A-Za-z0-9_.-])run_gb_theta_uma_kgy\.sh(?![A-Za-z0-9_.-])")
    hit = {}
    for f in fs:
        b = os.path.basename(f)
        raw = rd(f)
        for s in [raw, b] + (jstrs(raw) if b.endswith(".json") else []):
            t = ok_name.sub(" ", s)
            for k, bad in (("홈 경로", any(a in s for a in al)), ("계정 이름", any(r.search(t) for r in nm)),
                           ("호스트 이름", any(r.search(t) for r in hs)), ("IP 주소", any(r.search(t) for r in ip) or v4_in(t) or ips_in(t))):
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
( set +f +C && IFS=$' \t\n' && shopt -u nocasematch nullglob failglob nocaseglob && { unset -v GLOBIGNORE GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM GIT_CONFIG_NOSYSTEM 2>/dev/null && LEV=$(git rev-parse --local-env-vars 2>/dev/null) && [ -n "$LEV" ] && unset -v $LEV 2>/dev/null || { echo "⛔ 부른 셸의 GLOBIGNORE · GIT_* 를 못 풀었다 (읽기 전용 · git 이 안 돎) — 새 셸에서 다시"; false; }; } && TP=$(mktemp -d) && readonly TP && FR=refs/gbthv1/fetch-psh-${TP##*/} && srx() { local v; [ -n "$1" ] || return 0; v=$(git -C "$1" for-each-ref --format='%(objectname)' "$2" 2>/dev/null) || { echo "⚠ 이 세션 전용 ref $2 를 못 읽었다 — 남았는지 모른다 (이 화면을 보내 주세요)"; return 0; }; [ -n "$v" ] || return 0; [ -n "$3" ] && git -C "$1" update-ref -d "$2" "$3" 2>/dev/null && return 0; echo "⚠ 이 세션 전용 ref $2 를 못 지웠다 (지금 ${v:0:12} · 받은 값 ${3:-모름}) — 남겨 둔다 (이 화면을 보내 주세요)"; } && trap 'srx "${GF:-}" "$FR" "${XF:-}"; rm -rf -- "$TP"' EXIT \
 && h64() { local o; [ -f "$1" ] && [ ! -L "$1" ] && o=$(sha256sum < "$1") && o=${o%% *} && [[ $o =~ ^[0-9a-f]{64}$ ]] && printf '%s' "$o"; } \
 && gv() { printf '%s\n' "$GV" > "$2/gv.py" && python3 -I -c 'import io, sys; sys.stdout = io.TextIOWrapper(sys.stdout.buffer, "utf-8"); del sys.argv[0]; exec(compile(open(sys.argv[0], encoding="utf-8").read(), "gv", "exec"))' "$2/gv.py" "$W" "$1" "$DST" "$NMR" "$VWR" > "$2/view"; } \
 && ours() { local o; o=$(git -C "$1" remote get-url ${2:-} --all origin 2>/dev/null) && [ "$(printf '%s\n' "$o" | wc -l)" = 1 ] && printf '%s\n' "$o" | LC_ALL=C grep -qiE '^(https://([A-Za-z0-9._%:+=~-]+@)?github\.com/|ssh://([A-Za-z0-9._%:+=~-]+@)?github\.com(:[0-9]+)?/|([A-Za-z0-9._~-]+@)?github\.com:)yonghoon7153-source/yonghoon-dem-dft(\.git)?/?$'; } \
 && rb() { local o; o=$(GIT_TERMINAL_PROMPT=0 git -C "$1" ls-remote origin "refs/heads/$B" 2>/dev/null) && printf '%s\n' "$o" | awk -v r="refs/heads/$B" '$2 == r { n++; s = $1; if ($0 != s "\t" r || length(s) != 40 || s ~ /[^0-9a-f]/) bad = 1 } END { if (n == 1 && !bad) print s }'; } \
 && echo "== ① 로컬 회수 커밋 — ID · DG 꼴 · ~/work/wt_gbth 진짜 worktree · ref refs/gbthv1/collect/<ID> · 커밋 꼴 (부모 하나 · 회수 폴더만 더함 · 모드 100644 · 이름 gbthv1 · 메시지 전체) · 회수 폴더 다이제스트 = DG" \
 && { [[ $ID =~ ^[0-9]{8}_[0-9]{6}$ ]] && [[ $DG =~ ^[0-9a-f]{64}$ ]] || { echo "⛔ ID 가 YYYYmmdd_HHMMSS 가 아니거나 DG 가 64 자 16 진이 아니다 (§4 끝 줄 그대로) — push 안 함"; false; }; } \
 && DST=db/raw/dem_req03_gb_theta_v1_kgy_$ID && LR=refs/gbthv1/collect/$ID \
 && { TW=$(git -C "$W" rev-parse --show-toplevel 2>/dev/null) && [ "$TW" = "$(cd "$W" && pwd -P)" ] || { echo "⛔ ~/work/wt_gbth 가 없거나 git worktree 가 아니다 — push 안 함"; false; }; } \
 && { R=$(git -C "$W" rev-parse -q --verify "$LR^{commit}") || { echo "⛔ 로컬 회수 ref $LR 가 없다 — 회수 블록 (§4) 을 먼저 · 이미 올렸으면 다시 내지 않는다 (push 안 함)"; false; }; } \
 && M1="DEM 03 theta V1 (kgy RTX 3090): UMA single-point seal and run records (run $ID, home path redacted)" && M2="Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && M3="Claude-Session: https://claude.ai/code/session_01QtbBQvJTvwH5CtkzA6CTzs" \
 && MSG=$(printf '%s\n\n%s\n\n%s' "$M1" "$M2" "$M3") \
 && dg() { git -C "$W" ls-tree -r --full-tree "$1" -- "$DST" > "$TP/t" && h64 "$TP/t"; } \
 && vk() { [ "$(git -C "$W" rev-list --parents -n 1 "$1" | wc -w)" = 2 ] && [ "$(git -C "$W" rev-parse -q --verify "$1^")" = "$2" ] || { echo "⛔ ${3}커밋이 그 판 바로 위 커밋 하나가 아니다 — push 안 함 (이 화면을 보내 주세요)"; return 1; }
      ! git -C "$W" cat-file -e "$2:$DST" 2>/dev/null && [ -n "$(git -C "$W" ls-tree -r --name-only "$1" -- "$DST")" ] && [ "$(git -C "$W" diff-tree --no-commit-id --name-only -r "$2" "$1" | LC_ALL=C sort)" = "$(git -C "$W" ls-tree -r --name-only "$1" -- "$DST" | LC_ALL=C sort)" ] || { echo "⛔ ${3}커밋이 회수 폴더만 더한 꼴이 아니다 (그 판에 이미 있음 · 빈 폴더 · 다른 파일도 바뀜) — push 안 함 (이 화면을 보내 주세요)"; return 1; }
      [ "$(git -C "$W" ls-tree -r "$1" -- "$DST" | awk '{print $1}' | LC_ALL=C sort -u)" = 100644 ] || { echo "⛔ ${3}커밋의 파일 모드가 다 100644 (일반 파일) 가 아니다 — push 안 함 (이 화면을 보내 주세요)"; return 1; }
      [ "$(git -C "$W" log -1 --format='%an|%ae|%cn|%ce' "$1")" = "gbthv1|gbthv1@localhost|gbthv1|gbthv1@localhost" ] && [ "$(git -C "$W" log -1 --format=%B "$1")" = "$MSG" ] || { echo "⛔ ${3}커밋 이름 · 메시지가 gbthv1 · 정한 글이 아니다 — push 안 함 (이 화면을 보내 주세요)"; return 1; }
      [ "$(dg "$1")" = "$DG" ] || { echo "⛔ ${3}커밋의 회수 폴더 다이제스트가 DG (§4 끝 줄) 와 다르다 — push 안 함 (§4 가 찍은 값 그대로 · 이 화면을 보내 주세요)"; return 1; }; } \
 && { P=$(git -C "$W" rev-parse -q --verify "$R^") || { echo "⛔ 로컬 회수 커밋의 부모를 못 읽었다 — push 안 함"; false; }; } && vk "$R" "$P" "로컬 회수 " \
 && { SB=$(git -C "$W" rev-parse -q --verify "$R:$DST") || { echo "⛔ 로컬 회수 커밋의 회수 폴더 트리를 못 읽었다 — push 안 함"; false; }; } \
 && echo "  ✓ 로컬 회수 커밋 ${R:0:12} (부모 ${P:0:12}) · 회수 폴더 다이제스트 = DG" \
 && echo "== ② 정한 파일 이름 · 정한 글자 · JSON 꼴 · RAW_SHA256SUMS = 파일 다 → 글자 그대로 검사 (홈 경로 · 계정 · 호스트 이름 · IPv4 · IPv6 꼴 — 파일 내용 · 이름 · JSON 은 풀어서도 · 회수 때와 같은 글) (아니면 멈춤) → 실행 기록 글 (.log · .txt) 을 다 보여 줌 — 커밋 ${R:0:12} 에서 바로 · 자르지 않음 · CR · 탭은 \\r · \\t 로 (봉인 · JSON · 표는 이름만 — 값은 안 보임)" \
 && { gv "$R" "$TP" || { cat "$TP/view"; false; }; } \
 && { MS=; AC=$(id -un 2>/dev/null) && [ -n "$AC" ] || MS="$MS 계정"; HN=$(hostname 2>/dev/null || uname -n 2>/dev/null) && [ -n "$HN" ] || MS="$MS 호스트"; HS=$(hostname -s 2>/dev/null) && [ -n "$HS" ] || MS="$MS 짧은 호스트"; IPS=$(hostname -I 2>/dev/null) && [ -n "${IPS//[[:space:]]/}" ] || MS="$MS 주소"; [ -z "$MS" ] || { echo "⛔ 글자 그대로 검사에 쓸 것을 못 읽었다:$MS — push 안 함 (로컬 회수 ref 는 그대로 · 이 화면을 보내 주세요)"; false; }; } \
 && HP=$(cd "$HOME" && pwd -P) && GH=$(getent passwd "$AC" | cut -d: -f6) \
 && PV=("$HOME" "$HP" "$GH" "${USER:-} $AC" "$HN $HS ${HN%%.*}" "$IPS") \
 && mkdir "$TP/c" && { ( while IFS=$'\t' read -r a f; do git -C "$W" cat-file blob "${a##* }" > "$TP/c/${f##*/}" || exit 1; done < "$TP/t" ) && [ "$(ls -A "$TP/c" | wc -l)" = "$(wc -l < "$TP/t")" ] || { echo "⛔ 커밋에서 파일을 못 꺼냈다 — 글자 그대로 검사를 못 했다 · push 안 함 (이 화면을 보내 주세요)"; false; }; } \
 && { python3 -I -c "$RX" scan "${PV[@]}" "$TP/c" || { echo "⛔ 글자 그대로 검사를 통과 못 했다 — 기록을 안 보여 주고 push 안 함 (로컬 회수 ref 는 그대로 · 이 화면을 보내 주세요)"; false; }; } \
 && { cat "$TP/view" || { echo "⛔ 기록을 끝까지 못 보여 줬다 — 확인 글자를 안 낸다 · push 안 함 (로컬 회수 ref 는 그대로 · 다시 붙이면 처음부터)"; false; }; } \
 && VH=$(h64 "$TP/view") && VH=${VH:0:8} \
 && { echo "── 위 기록을 읽어 주세요. 공개 저장소에 두면 안 되는 것 (비밀번호 · 다른 사람 이름 · 모르는 주소) 이 없으면 여덟 글자 $VH 를 치고 Enter, 있으면 그냥 다른 글자를 치고 이 세션에 '로그 이상 <파일:줄>' 만 알려 주세요"; A=; while [ -z "$A" ]; do IFS= read -r A || break; A=${A//[[:space:]]/}; done; [ "$A" = "$VH" ] || { echo "⛔ 확인 글자가 아니다 — push 안 함 (로컬 회수 ref 는 그대로 · 다시 붙이면 처음부터)"; false; }; } \
 && echo "== ③ origin $B 받기 (이 세션 전용 ref) — 회수 폴더가 아직 없음 · 받은 끝이 로컬 커밋의 부모를 품음 (가지가 다시 쓰이지 않음) · 그 끝의 카드 V1_기록_봉인 = 이 런 · 이 봉인 · 그새 앞섰으면 그 끝 위에 같은 회수 폴더로 커밋 하나를 다시 (같은 다이제스트 · 이름 · 메시지 · 회수 폴더만 더함)" \
 && { GF=$W; git -C "$W" fetch -q origin "+refs/heads/$B:$FR"; RF=$?; XF=$(git -C "$W" for-each-ref --format='%(objectname)' "$FR"); [ "$RF" = 0 ] && U=$(git -C "$W" rev-parse -q --verify "$FR^{commit}") || { echo "⛔ origin $B 를 못 받았다 (이 세션 전용 ref) — push 안 함"; false; }; } \
 && { ! git -C "$W" cat-file -e "$U:$DST" 2>/dev/null || { if [ "$(dg "$U")" = "$DG" ]; then echo "⛔ origin $B 에 $DST 가 이미 있다 (같은 다이제스트 — 이미 올라간 것) — push 안 함 (두 번 안 올린다)"; else echo "⛔ origin $B 에 $DST 가 이미 있다 (다른 내용) — push 안 함 · 덮지 않는다 (이 화면을 보내 주세요)"; fi; false; }; } \
 && { git -C "$W" merge-base --is-ancestor "$P" "$U" || { echo "⛔ origin $B 끝이 로컬 회수 커밋의 부모 (§4 때 받은 판) 를 안 품는다 — 가지가 다시 쓰였다 · push 안 함 (이 화면을 보내 주세요)"; false; }; } \
 && { git -C "$W" cat-file blob "$R:$DST/v1_uma_energies.json" > "$TP/seal" && S1=$(h64 "$TP/seal") && git -C "$W" cat-file blob "$U:$CARD" > "$TP/card.json" && python3 -I -c "$CR" "$TP/card.json" "gbthv1_$ID" "$S1" || { echo "⛔ origin $B 끝의 카드 V1_기록_봉인 이 이 런 · 이 봉인이 아니다 — push 안 함 (이 화면을 보내 주세요)"; false; }; } \
 && mk() { [ "$U" = "$P" ] && { N=$R; return 0; }; GIT_INDEX_FILE=$TP/idx git -C "$W" read-tree "$U" && GIT_INDEX_FILE=$TP/idx git -C "$W" read-tree --prefix="$DST/" "$SB" && T2=$(GIT_INDEX_FILE=$TP/idx git -C "$W" write-tree) && N=$(env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" "${GI[@]}" commit-tree "$T2" -p "$U" -m "$M1" -m "$M2" -m "$M3"); } \
 && { mk || { echo "⛔ 앞선 origin 끝 위에 회수 커밋을 다시 못 만들었다 — push 안 함 (이 화면을 보내 주세요)"; false; }; } \
 && { if [ "$N" = "$R" ]; then echo "  origin 그대로 (${U:0:12}) — 로컬 회수 커밋을 그대로 올린다"; else echo "  origin 이 앞섰다 (${P:0:12} → ${U:0:12}) — 그 끝 위에 같은 회수 폴더로 커밋 하나를 다시 (${N:0:12})"; fi; } \
 && vk "$N" "$U" "올릴 " \
 && { [ "$(git -C "$W" rev-parse -q --verify "$N:$DST")" = "$SB" ] || { echo "⛔ 올릴 커밋의 회수 폴더 트리가 로컬 회수 커밋과 다르다 — push 안 함 (이 화면을 보내 주세요)"; false; }; } \
 && git --no-pager -C "$W" log -1 --stat --oneline "$N" \
 && echo "== ④ 보내는 곳 = 우리 GitHub 저장소 하나 (origin 의 받는 주소 · 보내는 주소) → push — 대조한 커밋 ${N:0:12} 하나만 (그 SHA · HEAD 아님 · 태그 안 보냄 · 가지가 아직 ${U:0:12} 일 때만 받아들임 (lease)) · 인증을 물으면 넣어 주세요 → 원격 끝을 다시 읽어 보낸 SHA 와 같을 때만 로컬 회수 ref 를 지움" \
 && { ours "$W" && ours "$W" --push || { echo "⛔ 보낼 곳이 우리 GitHub 저장소 하나로 안 읽힌다 (origin 의 받는 주소 · 보내는 주소가 저마다 한 줄이고 우리 저장소여야 한다 · 주소는 안 찍는다) — push 안 함 (로컬 회수 ref 는 그대로 · 이 화면을 보내 주세요)"; false; }; } \
 && git -C "$W" push --no-follow-tags --force-with-lease="refs/heads/$B:$U" origin "$N:refs/heads/$B" && { RB=$(rb "$W"); if [ "$RB" != "$N" ]; then echo "⚠ push 는 받아들여졌다 ($N) — 원격 끝을 다시 읽어 확인하지는 못했다 (지금 ${RB:-못 읽음}) · 로컬 회수 ref ($LR) 를 남겼다 · 다시 붙이지 말고 이 화면을 보내 주세요"; elif git -C "$W" update-ref -d "$LR" "$R" 2>/dev/null; then echo "✅ 올렸다 — ${N:0:12} (회수 폴더 다이제스트 ${DG:0:16}… · 원격 끝 = 보낸 SHA) · 로컬 회수 ref 지움"; else echo "✅ 올렸다 — ${N:0:12} (회수 폴더 다이제스트 ${DG:0:16}… · 원격 끝 = 보낸 SHA)"; echo "⚠ 로컬 회수 ref ($LR) 만 못 지웠다 — push 는 끝났다 · 다시 붙이지 않는다 (이 화면을 보내 주세요)"; fi; } ) || { echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (④ 앞에서 멈췄으면 push 안 함 · ④ 에서 멈췄으면 위 ⛔ 줄 (보낼 곳 — push 안 함) 이거나 push 실패 — 그새 원격이 움직인 것 (stale info) 이면 같은 push 블록을 다시)"; false; }
```

## 5. 판정 블록 (클라우드 · 메인 세션 · 사용자 붙여넣기 아님)

순서 (카드 §9 ③ · ibb 블록과 같아요):

1. 메인 세션이 회수 커밋을 **가지를 적어** 받아요 — 가지 `claude/friendly-meitner-lldvar` 위에서 `git pull --ff-only origin claude/friendly-meitner-lldvar`.
2. 봉인 sha256 (`db/raw/dem_req03_gb_theta_v1_kgy_<ID>/v1_uma_energies.json.sha256` 첫 칸) 을 `kb/open_items.md` 와 카드에 **먼저** 적고 커밋해요.
   **12-21 V1 은 이미 적혀 있어요** — 카드 최상위 `V1_기록_봉인 (12-21 · 회수 전에 먼저 적음)` 의 `런` = `gbthv1_20261221_063048` · `봉인_sha256` = `c59dcf82…4a82b62` (값은 아무도 안 봄). 판정은 이 두 칸을 그대로 써요 (카드 값을 고치지 않아요).
3. 아래 블록을 저장소 뿌리 (그 가지 위) 에서 돌려요 — 앞에 `ID=<런 ID>; SHA=<적은 64 자>;`.
   - **① 회수물** — 무효 런이 아님 · **회수 커밋** (봉인을 더한 커밋 꼭 하나 · 이름 `gbthv1` · 부모 하나 · 바뀐 파일 = 회수 폴더 전부) 이 이 세션 전용 ref 로 받은 origin 가지의 조상 · HEAD 와 **방금 받은 origin 끝** 의 회수 폴더 = 그 커밋의 폴더 · 그 커밋의 파일이 다 보통 파일 (`100644`) · 작업 트리의 폴더와 파일이 링크가 아니고 = 그 커밋의 blob · `RAW_SHA256SUMS` = 다른 파일 다 (이름 · sha256 하나씩 · 꼴이 어긋난 줄이 하나라도 있으면 멈춤) · 봉인 sha256 = 옆 `.sha256` = `SHA` ·
     끝난 런의 기록 (`done.txt` 가 꼭 한 줄 `RC=0 … PREFLIGHT_RC=0 DRIVER_RC=0` · `progress.txt` 의 `sealed_sha256` 이 꼭 한 줄이고 = `SHA` · `verdict=봉인 끝`).
     **실행 판 핀** — `node.txt` 의 판 (회수 커밋의 조상) 에서 이 문서의 `PIN_CODE` 를 읽어 꼭 정해진 코드 여섯 (`PIN_PATHS` · 차례 그대로) 인지 보고, 그 판의 코드 여섯 · 1 단계 정본 · DFT 결과 기록 · 점 CSV · 원장을 임시 폴더로 꺼내 (**판정 사본**) 핀과 대조해요. `node.txt` 의 드라이버 · 실행기 · 코드 사본 줄 = 그 핀 · 작업 파일 원장의 기준_체크포인트 = 실행 판의 것 · 봉인 칸 (드라이버 · 체크포인트 셋) = 그 값.
   - **② 기록 먼저** — HEAD 의 카드 `V1_기록_봉인` 이 이 런 · 이 `SHA` · `active` (§4 와 같은 글 `CR` — 카드의 다른 칸에 해시가 있어도 안 봐요) · **방금 받은 origin 끝의 카드도** 그래요 (이 클론이 뒤처진 동안 origin 에서 철회 · 바꾼 것을 놓치지 않게) · `kb/open_items.md` 에도 그 sha256 · 게이트 표 폴더 자리가 아직 비어 있음 (끊긴 링크도 있는 것으로 봐요).
     origin 에 이 런과 상관없는 커밋이 더 있는 것은 괜찮아요.
   - **③ `v1-judge`** — 판정 사본의 드라이버로 돌아요 (작업 트리의 코드 · 자료를 고쳐도 안 들어가요). 화면은 통과 / 못 넘음만이에요.
     끝 코드 0 (통과) · 1 (못 넘음) 은 게이트 표의 `V1_pass` 가 그 코드와 같을 때만 받아요. 표가 없거나 어긋나면 (예: 드라이버가 판정 전에 오류로 끝나 1 을 낸 꼴) 통과도 못 넘음도 찍지 않고, 그 폴더를 지우고 멈춰요.
4. 판정 한 줄 (통과 / 못 넘음) 을 open_items · 카드에 적어요. 못 넘음이면 카드 §6 (θ 길 닫기) · 값 (|Δ| · RMSE) 은 게이트 표 JSON 에만 둬요.

**클라우드에서 돌아요** — `v1-judge` 는 numpy · ase 만 써요 (torch · fairchem · GPU · 체크포인트 파일이 필요 없고, 봉인에 적힌 sha256 · 결박 기록을 원장과 맞대요).
게이트 표는 `db/raw/dem_req03_gb_theta_v1_kgy_<ID>_judge_<날짜>/` (`v1_gates.json` · `v1_judge.log` · `SHA256SUMS`) 에 써요. 거부 (2) · 판정 못 함 (3) 이면 까닭을 찍고 그 폴더를 지워요.

```bash
set +H
# 클라우드 (메인 세션) · 사용자 붙여넣기 아님 — kgy 회수 커밋 (§4-1 push 블록이 올린 것) 을 가지를 적어 받고 (git pull --ff-only origin claude/friendly-meitner-lldvar), 봉인 sha256 이 카드 V1_기록_봉인 (런 · 봉인_sha256) 과 kb/open_items.md 에 먼저 적혀 커밋된 뒤 (카드 §9 ③) · 저장소 뿌리 (그 가지 위) 에서 ID · SHA 를 주고
B=claude/friendly-meitner-lldvar; ID=${ID:?런 ID (YYYYmmdd_HHMMSS)}; SHA=${SHA:?open_items · 카드에 적은 봉인 sha256 64 자}; D=db/raw/dem_req03_gb_theta_v1_kgy_$ID; CARD=db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json; LEDGER=db/properties/uma_checkpoint_provenance_2026_09_13.json; DOC=kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md; O=${D}_judge_$(TZ=Asia/Seoul date +%Y_%m_%d); V1R=db/raw/dem_req03_gb_sep_010_398866; DFTR=db/properties/dem_req03_gb_separation_010_result_2026_12_08.json; DFTC=db/properties/dem_req03_gb_separation_010_result_2026_12_08_points.csv
# ⟪핀 · 판정⟫ theta_v1_kgy_pins.py --write 가 쓴다 — 손으로 고치지 않는다 (코드 6 · 차례 · 무효 런 1)
PIN_PATHS='tools/wad/run_gb_theta_uma_kgy.sh tools/wad/gb_theta_uma.py tools/wad/gb_csl_bicrystal.py tools/wad/gb_rigid_separation.py tools/wad/relax_uma_d3.py tools/wad/se_sym_slab.py'
VOID='gbthv1_20261218_091154 a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e'
# ⟪핀 끝⟫
LG='# θV1-원장 (판정 블록 · GM P2-c) — 원장 기준_체크포인트.sha256 를 한 줄로 (같은 키 두 번 · 꼴 다름 · 못 읽음이면 종료 2)
import json, re, sys
def nodup(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError("같은 키 두 번")
        d[k] = v
    return d
try:
    with open(sys.argv[1], encoding="utf-8") as fh:
        v = json.load(fh, object_pairs_hook=nodup)["기준_체크포인트"]["sha256"]
    if not (isinstance(v, str) and re.fullmatch("[0-9a-f]{64}", v)):
        raise ValueError("꼴")
except Exception as e:
    print("⛔ 원장 기준_체크포인트.sha256 을 못 읽었다 (%s)" % type(e).__name__, file=sys.stderr); sys.exit(2)
print(v)'
SJ='# θV1-봉인 칸 (판정 블록 · GM P2-c · 회수 블록과 같은 글) — <봉인> <드라이버 sha256> <체크포인트 sha256> : 같은 키 두 번 없음 · 최상위 driver_sha256 · calc 의 checkpoint_sha256 · checkpoint (sha256 · source loaded_calc) · loaded_checkpoint_sha256 (0 같음 · 1 다름 · 2 오류 — annotation 같은 사본 칸은 안 본다)
import json, re, sys
def nodup(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError("같은 키 두 번")
        d[k] = v
    return d
try:
    s, drv, ck = sys.argv[1:4]
    if not all(re.fullmatch("[0-9a-f]{64}", x) for x in (drv, ck)):
        raise ValueError("핀 꼴")
    with open(s, encoding="utf-8") as fh:
        d = json.load(fh, object_pairs_hook=nodup)
except Exception as e:
    print("⛔ 봉인 JSON 을 못 읽었다 (%s — 같은 키 두 번 · 깨진 JSON · 핀 꼴)" % type(e).__name__); sys.exit(2)
c = d.get("calc") if isinstance(d, dict) else None
k = c.get("checkpoint") if isinstance(c, dict) else None
bad = [n for n, ok in (("최상위 driver_sha256", isinstance(d, dict) and d.get("driver_sha256") == drv),
                       ("calc.checkpoint_sha256", isinstance(c, dict) and c.get("checkpoint_sha256") == ck),
                       ("calc.checkpoint", isinstance(k, dict) and k.get("sha256") == ck and k.get("source") == "loaded_calc"),
                       ("calc.loaded_checkpoint_sha256", isinstance(c, dict) and c.get("loaded_checkpoint_sha256") == ck)) if not ok]
if bad:
    print("⛔ 봉인 칸이 핀 · 원장과 다르다 (%s)" % " · ".join(bad)); sys.exit(1)'
CR='# θV1-기록 봉인 (회수 · push · 판정 블록 같은 글 · GU U4 · Codex GT P1-4 · 사용자 12-21) — <카드 JSON> <런 이름> <봉인 sha256> : 카드 최상위에 V1_기록_봉인 으로 시작하는 키가 꼭 하나 · 그 값의 런 · 봉인_sha256 이 글이고 주어진 둘과 같다 · status 칸이 있으면 active 여야 한다 (GV · agy GU P2-6) — 카드의 다른 칸에 해시가 있어도 안 본다 (0 같음 · 1 다름 · 2 오류 — 같은 키 두 번 · 못 읽음 · 꼴)
import json, re, sys
def nodup(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError("같은 키 두 번")
        d[k] = v
    return d
try:
    p, rn, sh = sys.argv[1:4]
    if not (re.fullmatch("gbthv1_[0-9]{8}_[0-9]{6}", rn) and re.fullmatch("[0-9a-f]{64}", sh)):
        raise ValueError("인자 꼴")
    with open(p, encoding="utf-8") as fh:
        d = json.load(fh, object_pairs_hook=nodup)
    ks = [k for k in d if k.startswith("V1_기록_봉인")] if isinstance(d, dict) else []
    if len(ks) != 1:
        raise ValueError("V1_기록_봉인 키 %d 개" % len(ks))
    v = d[ks[0]]
    r, s, st = (v.get("런"), v.get("봉인_sha256"), v.get("status", "active")) if isinstance(v, dict) else (None, None, None)
    if not (isinstance(r, str) and isinstance(s, str)):
        raise ValueError("런 · 봉인_sha256 꼴")
except Exception as e:
    print("⛔ 카드 V1_기록_봉인 을 못 읽었다 (%s — 키가 꼭 하나 · 런 · 봉인_sha256 글 · 같은 키 두 번 없음)" % type(e).__name__); sys.exit(2)
bad = [n for n, ok in (("런", r == rn), ("봉인_sha256", s == sh), ("status", st == "active")) if not ok]
if bad:
    print("⛔ 카드 V1_기록_봉인 과 다르다 (%s)" % " · ".join(bad)); sys.exit(1)'
( set +f +C && IFS=$' \t\n' && shopt -u nocasematch nullglob failglob nocaseglob && { unset -v GLOBIGNORE GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM GIT_CONFIG_NOSYSTEM 2>/dev/null && LEV=$(git rev-parse --local-env-vars 2>/dev/null) && [ -n "$LEV" ] && unset -v $LEV 2>/dev/null || { echo "⛔ 부른 셸의 GLOBIGNORE · GIT_* 를 못 풀었다 (읽기 전용 · git 이 안 돎) — 새 셸에서 다시"; false; }; } && JT=$(mktemp -d) && readonly JT && FR=refs/gbthv1/fetch-jud-${JT##*/} && srx() { local v; [ -n "$1" ] || return 0; v=$(git -C "$1" for-each-ref --format='%(objectname)' "$2" 2>/dev/null) || { echo "⚠ 이 세션 전용 ref $2 를 못 읽었다 — 남았는지 모른다 (이 화면을 보내 주세요)"; return 0; }; [ -n "$v" ] || return 0; [ -n "$3" ] && git -C "$1" update-ref -d "$2" "$3" 2>/dev/null && return 0; echo "⚠ 이 세션 전용 ref $2 를 못 지웠다 (지금 ${v:0:12} · 받은 값 ${3:-모름}) — 남겨 둔다 (이 화면을 보내 주세요)"; } && trap 'srx "${GF:-}" "$FR" "${XF:-}"; rm -rf -- "$JT"' EXIT \
 && h64() { local o; [ -f "$1" ] && [ ! -L "$1" ] && o=$(sha256sum < "$1") && o=${o%% *} && [[ $o =~ ^[0-9a-f]{64}$ ]] && printf '%s' "$o"; } \
 && echo "== ① 회수 커밋 · 회수물 대조 — 무효 런 (ID · 봉인) 아님 · 가지 $B 위 · 회수 커밋 (봉인을 더한 커밋 하나 · gbthv1) 이 origin $B (이 세션 전용 ref) 의 조상 · HEAD 와 origin 끝의 회수 폴더 = 그 커밋의 폴더 · 판정할 파일 = 그 커밋의 blob · RAW_SHA256SUMS · 봉인 sha256 = 옆 .sha256 = 적은 값 · 실행 당시 핀 (node.txt 의 판 = 회수 커밋의 조상 · 그 판의 PIN_CODE = 그 판의 코드 · 드라이버 · 실행기 · 코드 사본 목록 = node.txt) · 봉인 칸 (같은 키 없음 · 최상위 드라이버 = 그 판 핀 · calc 체크포인트 셋 = 그 판의 원장 blob — 작업 파일 원장이 아니다)" \
 && { [[ "$ID" =~ ^[0-9]{8}_[0-9]{6}$ ]] && [[ "$SHA" =~ ^[0-9a-f]{64}$ ]] || { echo "⛔ ID 가 YYYYmmdd_HHMMSS 가 아니거나 SHA 가 64 자 sha256 이 아니다"; false; }; } \
 && { ! ( while IFS=' ' read -r a b; do { [ -n "$a" ] && [ "$a" = "gbthv1_$ID" ]; } || { [ -n "$b" ] && [ "$b" = "$SHA" ]; } && exit 0; done <<< "$VOID"; exit 1 ) || { echo "⛔ 무효 런이다 (런 ID 또는 봉인 sha256 이 무효 목록 — 카드 개정 5 · 사용자 12-18) — 판정하지 않는다"; false; }; } \
 && { [ "$(git symbolic-ref -q HEAD)" = "refs/heads/$B" ] || { echo "⛔ 가지 $B 위가 아니다 (다른 가지 · 떨어진 HEAD) — 그 가지로 옮긴 뒤 다시"; false; }; } \
 && { GF=.; git fetch -q origin "+refs/heads/$B:$FR"; RF=$?; XF=$(git for-each-ref --format='%(objectname)' "$FR"); [ "$RF" = 0 ] && OT=$(git rev-parse -q --verify "$FR^{commit}") || { echo "⛔ origin $B 를 못 받았다 (이 세션 전용 ref)"; false; }; } \
 && CC=$(git log --format=%H --diff-filter=A HEAD -- "$D/v1_uma_energies.json") \
 && { [[ "$CC" =~ ^[0-9a-f]{40}$ ]] || { echo "⛔ 회수 커밋 (봉인 파일을 더한 커밋) 이 HEAD 에 꼭 하나가 아니다 — 커밋 안 된 회수물 · 두 번 더한 봉인은 판정하지 않는다"; false; }; } \
 && { git merge-base --is-ancestor "$CC" "$OT" || { echo "⛔ 회수 커밋이 origin $B 에 없다 (이 클론에서만 만든 커밋)"; false; }; } \
 && { [ "$(git log -1 --format='%an|%cn' "$CC")" = "gbthv1|gbthv1" ] && [ "$(git rev-list --parents -n 1 "$CC" | wc -w)" = 2 ] && [ "$(git diff-tree --no-commit-id --name-only -r "$CC" | LC_ALL=C sort)" = "$(git ls-tree -r --name-only "$CC" -- "$D" | LC_ALL=C sort)" ] || { echo "⛔ 회수 커밋 꼴 (이름 gbthv1 · 부모 하나 · 바뀐 파일 = 회수 폴더 전부) 이 아니다"; false; }; } \
 && { [ "$(git rev-parse -q --verify "HEAD:$D")" = "$(git rev-parse -q --verify "$CC:$D")" ] || { echo "⛔ HEAD 의 회수 폴더가 회수 커밋의 폴더와 다르다 (뒤 커밋이 바꿨다)"; false; }; } \
 && { OD=$(git rev-parse -q --verify "$OT:$D") && [ "$OD" = "$(git rev-parse -q --verify "$CC:$D")" ] || { echo "⛔ origin $B 끝의 회수 폴더가 회수 커밋의 폴더와 다르다 (origin 의 뒤 커밋이 바꿨거나 지웠다) — 판정하지 않는다"; false; }; } \
 && { [ "$(git ls-tree -r "$CC" -- "$D" | awk '{print $1}' | LC_ALL=C sort -u)" = 100644 ] || { echo "⛔ 회수 커밋의 회수 폴더에 보통 파일 (100644) 이 아닌 것이 있다 (링크 · 실행 파일) — 판정하지 않는다"; false; }; } \
 && { [ -d "$D" ] && [ ! -L "$D" ] && [ "$(ls -A "$D" | LC_ALL=C sort)" = "$(git ls-tree --name-only "$CC" "$D/" | sed 's|.*/||' | LC_ALL=C sort)" ] && ( for f in $(git ls-tree -r --name-only "$CC" -- "$D"); do [ -f "$f" ] && [ ! -L "$f" ] && [ "$(git hash-object --no-filters -- "$f")" = "$(git rev-parse "$CC:$f")" ] || exit 1; done ) || { echo "⛔ 작업 트리의 회수 폴더가 회수 커밋 blob 과 다르다 (바뀐 · 더한 · 빠진 파일 · 링크)"; false; }; } \
 && { ( cd "$D" && [ "$(sed -E 's/^[0-9a-f]{64}  //' RAW_SHA256SUMS | LC_ALL=C sort)" = "$(ls -A | grep -vx RAW_SHA256SUMS | LC_ALL=C sort)" ] && sha256sum --strict -c --quiet RAW_SHA256SUMS ) || { echo "⛔ RAW_SHA256SUMS 가 회수 폴더의 다른 파일 다와 하나씩 맞지 않는다 (이름 · sha256) — 판정하지 않는다"; false; }; } \
 && { [ "$(h64 "$D/v1_uma_energies.json")" = "$SHA" ] && [ "$(cat "$D/v1_uma_energies.json.sha256")" = "$SHA  v1_uma_energies.json" ] || { echo "⛔ 봉인 sha256 이 적은 값 · 옆 .sha256 과 다르다"; false; }; } \
 && { [ "$(grep -c '' "$D/done.txt")" = 1 ] && grep -qxE 'RC=0 WALL_S=[0-9]+ START=[0-9T:+-]+ END=[0-9T:+-]+ PREFLIGHT_RC=0 DRIVER_RC=0' "$D/done.txt" && [ "$(grep -c '^sealed_sha256=' "$D/progress.txt")" = 1 ] && grep -qxF "sealed_sha256=$SHA" "$D/progress.txt" && grep -qx 'verdict=봉인 끝' "$D/progress.txt" || { echo "⛔ 회수본의 done.txt (RC=0 한 줄) · progress.txt (이 봉인 · 봉인 끝) 가 끝난 런의 꼴이 아니다 — 판정하지 않는다"; false; }; } \
 && { [ "$(grep -c '^commit ' "$D/node.txt")" = 1 ] && SC=$(sed -n 's/^commit \([0-9a-f]\{40\}\) · 드라이버 sha256 [0-9a-f]\{64\}$/\1/p' "$D/node.txt") && git merge-base --is-ancestor "$SC" "$CC" || { echo "⛔ node.txt 의 판 (commit 줄 꼭 하나) 이 회수 커밋의 조상이 아니다 — 실행 당시 핀을 모른다 (GN P2-6)"; false; }; } \
 && PCL=$(git cat-file blob "$SC:$DOC" | sed -n "/^PIN_CODE='/,/'\$/p" | sed -e "1s/^PIN_CODE='//" -e "\$s/'\$//") \
 && { [ "$(awk '{print $2}' <<< "$PCL" | paste -sd ' ' -)" = "$PIN_PATHS" ] && ! grep -qvxE '[0-9a-f]{64}  tools/wad/[A-Za-z0-9_.]+' <<< "$PCL" || { echo "⛔ 실행 판 ${SC:0:12} 의 PIN_CODE 가 정해진 코드 여섯 (경로 · 차례 · 중복 없음 · 줄 꼴 '<sha256>  <경로>') 이 아니다 — 판정하지 않는다 (GP P2-4)"; false; }; } \
 && JC=$JT/code && { ( for f in $PIN_PATHS $LEDGER $DFTR $DFTC $(git ls-tree --name-only "$SC" -- "$V1R/" | grep -E '/([0-9][0-9]_[^/]*\.in|manifest\.json|SHA256SUMS)$'); do mkdir -p "$JC/${f%/*}" && git cat-file blob "$SC:$f" > "$JC/$f" || exit 1; done ) && ( cd "$JC" && printf '%s\n' "$PCL" | sha256sum -c --quiet - ) || { echo "⛔ 실행 판 ${SC:0:12} 의 PIN_CODE 여섯 줄을 못 읽었거나 그 판의 코드와 다르다 (판정 사본 — 그 판에서 꺼낸 코드 · 1 단계 정본 · DFT 결과 기록 · 점 CSV · 원장)"; false; }; } \
 && printf '%s\n' "$PCL" > "$JT/pcl" && PCS=$(h64 "$JT/pcl") && DRS=$(awk '$2 == "tools/wad/gb_theta_uma.py" {print $1}' <<< "$PCL") && RNS=$(awk '$2 == "tools/wad/run_gb_theta_uma_kgy.sh" {print $1}' <<< "$PCL") \
 && { grep -qxF "commit $SC · 드라이버 sha256 $DRS" "$D/node.txt" && [ "$(grep -c '^실행기 sha256 ' "$D/node.txt")" = 1 ] && grep -qxF "실행기 sha256 $RNS" "$D/node.txt" && [ "$(grep -c '^코드 사본 sha256 목록 ' "$D/node.txt")" = 1 ] && grep -qxF "코드 사본 sha256 목록 $PCS (블록 핀 · 시작 직전 다시 대조)" "$D/node.txt" || { echo "⛔ node.txt 의 드라이버 · 실행기 · 코드 사본 sha256 ≠ 실행 판 ${SC:0:12} 의 핀 (전체 줄 · 줄마다 꼭 하나 · GN P2-6)"; false; }; } \
 && CK=$(git cat-file blob "$SC:$LEDGER" | python3 -I -c "$LG" /dev/stdin) && CKH=$(python3 -I -c "$LG" "$LEDGER") \
 && { [ "$CK" = "$CKH" ] || { echo "⛔ 작업 파일 원장 기준_체크포인트가 실행 판 ${SC:0:12} 의 원장 blob 과 다르다 (미커밋 · 바뀐 원장) — 판정하지 않는다 (GN P2-6)"; false; }; } \
 && { python3 -I -c "$SJ" "$D/v1_uma_energies.json" "$DRS" "$CK" || { [ $? = 1 ] && echo "⛔ 봉인의 최상위 드라이버 (실행 판 핀 ${DRS:0:16}…) · calc 체크포인트 칸 (실행 판의 원장 기준_체크포인트 ${CK:0:16}…) 이 다르다"; false; }; } \
 && echo "== ② 기록 먼저 (카드 §9 ③) — HEAD 와 origin 끝의 카드 V1_기록_봉인 (키 꼭 하나 · 런 · 봉인_sha256 을 직접 읽음) = 이 런 · 이 sha256 · 이 sha256 이 HEAD 의 kb/open_items.md 에도 · 게이트 표 폴더 없음" \
 && { git cat-file blob "HEAD:$CARD" > "$JT/card.json" && python3 -I -c "$CR" "$JT/card.json" "gbthv1_$ID" "$SHA" || { echo "⛔ HEAD 의 카드 V1_기록_봉인 (런 · 봉인_sha256) 이 이 런 · 이 sha256 이 아니다 — 판정하지 않는다 (카드의 다른 칸에 해시가 있어도 안 된다 · 카드 값은 고치지 않는다 · GU U4)"; false; }; } \
 && { git cat-file blob "$OT:$CARD" > "$JT/card_ot.json" && python3 -I -c "$CR" "$JT/card_ot.json" "gbthv1_$ID" "$SHA" || { echo "⛔ origin $B 끝의 카드 V1_기록_봉인 이 이 런 · 이 봉인을 더는 안 가리킨다 (origin 에서만 철회 · 바뀜) — 판정하지 않는다"; false; }; } \
 && { git grep -qF "$SHA" HEAD -- kb/open_items.md || { echo "⛔ sha256 이 커밋된 open_items 에 없다 — 먼저 적고 커밋한 뒤 판정한다"; false; }; } \
 && { { [ ! -e "$O" ] && [ ! -L "$O" ]; } || { echo "⛔ $O 가 이미 있다 — 덮지 않는다"; false; }; } \
 && echo "== ③ v1-judge (실행 판 ${SC:0:12} 에서 꺼낸 판정 사본 — 작업 트리 코드 · 자료가 아니다) — 화면은 통과 / 못 넘음만 · |Δ| · RMSE 는 게이트 표 JSON 에만" \
 && mkdir "$O" \
 && { python3 -I "$JC/tools/wad/gb_theta_uma.py" v1-judge --sealed "$D/v1_uma_energies.json" --sha256 "$SHA" --driver_sha256 "$DRS" --ckpt_sha256 "$CK" --json "$O/v1_gates.json" > "$O/v1_judge.log" 2>&1; JR=$?; cat "$O/v1_judge.log"
      case $JR in 0|1) python3 -I -c 'import json, sys; sys.exit(0 if json.load(open(sys.argv[1], encoding="utf-8")).get("V1_pass") is (sys.argv[2] == "0") else 1)' "$O/v1_gates.json" "$JR" 2>/dev/null || JR="$JR · 게이트 표 (v1_gates.json) 가 없거나 끝 코드와 다르다";; esac
      case $JR in 0|1) echo "  v1-judge 종료 $JR (0 통과 · 1 못 넘음)";; *) rm -r "$O"; echo "⛔ v1-judge 종료 $JR (2 거부 · 3 판정 못 함 — 게이트 표 없음 · 폴더 지움)"; false;; esac; } \
 && ( cd "$O" && sha256sum v1_gates.json v1_judge.log > SHA256SUMS ) \
 && echo "✅ 판정 끝 — $O (위 한 줄을 open_items · 카드에 적는다 · 못 넘음이면 카드 §6 · 값은 v1_gates.json 에만)" \
) || { echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (게이트 표를 안 남겼다)"; false; }
```

## 6. 핀 — 생성기 한 곳에서

⛔ **V1 이 끝난 뒤로는 핀을 다시 내지 않아요 (12-23).** 핀은 V1 을 돌리고 회수 · 판정한 코드 그대로예요. 그 뒤 저장소 코드가 바뀌면 (12-23 판독기 `gb_rigid_separation.py`) 아래 `--check` 는 '핀 낡음' 이라고 말하는데, 그게 맞아요 — `--write` 를 하지 않아요.
시험 (`tools/wad/test_theta_v1_kgy_block.sh`) 은 핀과 같은 판을 히스토리에서 꺼내 써요. V1 을 다시 돌릴 일이 생기면 새 문서로 내요.

핀 (블록의 `PIN_IN` · `PIN_CODE` · `DRV_SHA` · `RUN_SHA` · `CODE_SHA` · `CK` 와 아래 표) 은 손으로 안 써요. `tools/wad/theta_v1_kgy_pins.py` 가 지금 저장소 파일에서 다시 내요:

- `python3 tools/wad/theta_v1_kgy_pins.py --check` — 0 신선 · 1 낡음 · 2 거부. `--write` — 네 자리 (`# ⟪핀 · 제출⟫` · `# ⟪핀 · 회수⟫` · `# ⟪핀 · 판정⟫` · 핀표) 를 다시 써요. `--selftest` — 음성 포함.
- **`VOID`** (세 블록 핀 자리 · 무효 런 `<폴더 이름> <봉인 sha256>` 줄마다 · GR-B) = 카드의 `⏩_개정_*` 가운데 `무효_런` 이 든 개정 (status 첫 낱말이 꼭 `active` (`active_pending` 같은 꼴 거부) · 그 `결정` 이 원장에 꼭 하나 · `decision_state` 꼭 `active` ·
  **결정당 한 쌍** — statement 의 런 이름 꼴 (`gbthv1_…`) 과 64 자 16 진 글이 꼭 하나씩이고 카드의 이름 · 봉인 sha256 과 같다 · 원장 · 카드는 같은 키가 두 번이면 거부 · 꼴 `gbthv1_YYYYmmdd_HHMMSS` · 64 자) — 정본은 카드 한 곳이고 **생성기가 써 넣어요**.
  결정당 한 쌍 (GS-B · Codex GR P2-3): 한 결정에 무효 런 둘을 적고 카드 · 실행기에서 짝을 맞바꾸면 옛 '문장 어딘가에 이름 · sha256 이 다 있다' 로는 못 막았어요 — 비준된 결정 항목은 봉인이라 쌍 목록 칸을 더하지 않고 이 길을 골랐어요 (무효 런을 더 두려면 결정을 따로 내요).
  둘 중 이 길을 고른 까닭: 블록 시험의 구조 사례가 이미 `--check` 를 돌려 손고침 · 낡음을 다른 핀과 같은 길로 잡고, 실행기 `VOID_RUNS` 는 생성기가 카드와 맞대 거부해요 (블록 셋 · 실행기가 한 정본에서 같이 움직여요). 블록 시험의 `void_ok` 는 생성기 없이 카드 → 세 블록 → 실행기를 한 번 더 봐요 (뒷받침).
- **생성기 거부 넷 더** (GU-B · GT V7 — agy GT P2-8 · P2-9 · P3-6): 실행기 `VOID_RUNS` 는 그 줄 끝까지 읽어요 (닫는 따옴표 뒤에는 빈칸 · 주석만 — 글이 붙은 `VOID_RUNS='…'x` 는 셸 값이 달라서 못 찾음 = 거부) · 대입은 꼭 하나 (줄 머리와 `;` 뒤 대입을 다 세요 — 한 줄 뒤 `; VOID_RUNS=…` · 다른 줄 대입은 셸이 뒤 값을 써서 거부) · 카드 · 결정 원장 (최상위 · `decisions`) · GK 핀 파일의 최상위 JSON 꼴이 틀리면 트레이스백 (종료 1 — 낡음과 같은 코드) 이 아니라 거부 (2) · 64 자 16 진 토큰의 앞뒤 경계에 `_` 도 넣었어요 (`<sha256>_x` · `x_<sha256>` 은 토큰이 아니라 '해시 0 개' 로 거부) — selftest N42–N44b.
- `# ⟪핀 · 판정⟫` 의 `PIN_PATHS` = 코드 핀 여섯의 경로 · 차례 (실행기 `CODE_FILES` 와 같은 목록 · GP P2-4) — 판정 블록이 실행 판 `PIN_CODE` 가 꼭 이 여섯인지 보고 그 판에서 판정 사본을 꺼내요.
- 다시 내기 전에 맞대는 것 (어긋나면 안 써요): 드라이버 `STAGE1_MANIFEST_SHA256` · `STAGE1_SUMS_SHA256` = 지금 입력 · SHA256SUMS 줄 = `.in` 17 · 실행기 `CK` · `CK_BYTES` = 원장 · 실행기 판 다섯 = 결정 ⑤ 문장 · 그 결정 active ·
  실행기 `CODE_FILES` (코드 사본에 복사 · 대조할 여섯 · 차례) = 아래 코드 핀 목록 (GM P2-d — 다르면 블록 PC 와 실행기 대조가 갈라져요).
- `CODE_SHA` = 제출 `PIN_CODE` 여섯 줄 (줄마다 줄 끝) 의 sha256 = 블록 ⑤ 가 실행기에 넘기는 PC = 실행기가 `node.txt` 에 적는 *'코드 사본 sha256 목록'* — 회수 ① 이 대조해요. 판정 ① 은 같은 값을 **실행 판 blob 의 `PIN_CODE`** 에서 다시 내서 대조해요 (GN P2-6 — 그 뒤 이 문서 핀이 새로 나와도 실행 당시 핀으로 판정).
- 코드 핀 = 실행기 + 드라이버 + 드라이버가 **모듈 머리에서** 가져오는 tools/wad 모듈의 닫힘 (AST). 함수 안 가져오기는 이름만 표에 적어요 (V1 길에서 안 불려요 — 사람이 본 것).
- **결박 고침 (relax_uma_d3.py) 이 들어오면** `--write` 로 다시 내고 문서와 같이 커밋해요 — 그 줄이 *'새 핀 (GK 뒤 바뀜 · GK …)'* 으로 바뀌어요. 안 다시 내면 블록 ③ 이 멈춰요 (안전한 쪽).

<!-- 핀표 시작 (theta_v1_kgy_pins.py --write 가 쓴다 — 손으로 고치지 않는다) -->
| 핀 | sha256 (앞 16) | 분류 |
|---|---|---|
| `tools/wad/run_gb_theta_uma_kgy.sh` | `e26c1da775374e9c…` | 새 파일 (GK 뒤 생김 · kgy 실행기) |
| `tools/wad/gb_theta_uma.py` | `453321564222ef76…` | 새 핀 (GK 뒤 바뀜 · GK `b7230a7bccc92cbb…`) |
| `tools/wad/gb_csl_bicrystal.py` | `0977c51d98bb7858…` | GK 그대로 |
| `tools/wad/gb_rigid_separation.py` | `03c1f8d5ef7ef907…` | GK 목록 밖 (지금 저장소 값) |
| `tools/wad/relax_uma_d3.py` | `93e14c8bd9a4d5c4…` | 새 핀 (GK 뒤 바뀜 · GK `f78340899915846d…`) |
| `tools/wad/se_sym_slab.py` | `bff4e0d423950593…` | GK 목록 밖 (지금 저장소 값) |
| `db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/manifest.json` | `adbcd1dd95dcb63e…` | 드라이버 상수 STAGE1_MANIFEST_SHA256 = 지금 |
| `db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/SHA256SUMS` | `f67ae6e23c71dd9f…` | GK 그대로 · 드라이버 상수 STAGE1_SUMS_SHA256 = 지금 |
| 입력 .in 17 개 (`01_d00p00.in` … `17_kp_d10p00.in`) | SHA256SUMS 줄 | SHA256SUMS 줄 = 파일 (이름 · sha256) |
| 체크포인트 uma-s-1p1.pt | `07068e9c76702ca1…` | 원장 기준_체크포인트 (1,173,759,575 B) = 실행기 CK = 결정 ⑤ |
| 판 (실행기 WANT_*) | python 3.11.15 · torch 2.8.0 · fairchem-core 2.21.0 · ase 3.29.0 · numpy 2.4.6 | 결정 ⑤ 문장과 같다 |
| 무효 런 `gbthv1_20261218_091154` | 봉인 `a574dc3a9fa1f7ee…` | 카드 ⏩ 개정 (무효_런) = 결정 active · statement = 실행기 VOID_RUNS — §2 ① · 실행기 사본 검사는 봉인 sha256 이 맞을 때만 뺀다 · §4 · §5 는 받지 않는다 |
| 함수 안 가져오기 (핀 밖) | `build_aprime_interfaces` (relax_uma_d3._selftest, relax_uma_d3.collect) · `gb_relax_parent_proofs` (gb_rigid_separation._parent_proof_call) | 모듈 머리에서 안 불린다 |
<!-- 핀표 끝 -->

## 7. 시험 — `tools/wad/test_theta_v1_kgy_block.sh` (가짜 HOME)

시험이 블록 글을 이 문서 §2 · §4 · §4-1 · §5 의 첫 `bash` 울타리에서 그대로 읽어요 (고치지 않아요). `bash tools/wad/test_theta_v1_kgy_block.sh` · `--mutate` (`MUT_ONLY="block runner gen"` · `ONLY="사례 …"` 로 나눠 돌려요). 무엇을 흉내 내고 무엇이 진짜인지는 시험 파일 머리에 있어요.
시험은 스스로 PID 이름공간 안에서 돌아요 (사본 검사가 다른 프로세스를 안 보게 · 권한 사례가 root 에서도 막히게) — 나눠서 동시에 돌려도 돼요. 변이는 그 사례가 고치지 않은 블록에서 초록일 때만 세요.

| 묶음 (GV 판 · 12-23 · 클라우드 CPU) | 결과 |
|---|---|
| 블록 시험 (구조 · 제출 · 회수 · push · 판정 · 끝-끝 = 제출 → 가짜 tmux 안 진짜 실행기 (LJ) → 감시 → 회수 → push → 판정) | 532/532 |
| 블록 변이 (검사를 한 자리씩 깨서 빨개지는지) | 510/510 빨강 |
| 실행기 변이 · 생성기 변이 | 실행기 143/143 빨강 · 생성기 56/56 빨강 (12-22 · 실행기 · 생성기 글은 그 뒤 안 바뀌었어요) |
| 핀 생성기 (`tools/wad/theta_v1_kgy_pins.py`) | 자체 시험 81/81 · `--check` rc 0 · `--write` 글 그대로 |
| 확인 블록 시험 (`tools/wad/test_theta_v1_kgy_precheck.sh`) | 74/74 |

블록 지문 (첫 `bash` 울타리 글의 sha256 앞 16): §2 `801c2c20fc9261da` (얼림) · §4 `645a87286bf7c05f` · §4-1 `a194cfe36418f48e` · §5 `42a8d3bdde1576d2`. 리뷰 GV 가 본 앞 판은 §4 `3653a2b472a84b68` · §4-1 `0d22dd450a64a2eb` · §5 `fd6ab14db1e8c64b` 예요 (새로 붙이지 않아요).
리뷰 GV 뒤의 고침은 여러 단이 같이 쓰는 글 (글자 그대로 검사 · 셸 머리 · 마지막 문) 이라 블록 변이는 전수로 다시 돌렸어요. 실행기와 생성기는 글이 안 바뀌어서 12-22 결과예요.

GV 회신 (Codex 12-22) 에서 새로 보는 것 — 앞 판 블록에 돌리면 음성 칸이 다 빨개요:

- **보내는 곳** — 보내는 주소만 다른 저장소 p18 · 보내는 주소 둘 p18b · 받는 주소 둘 p18c · p18i · 받는 주소만 다름 p18d · 조회 끝 코드가 0 이 아님 (받는 · 보내는) p18e · p18f · 진짜 git 의 `insteadOf` · `pushInsteadOf` 가 주소를 바꿈 p18g · p18h.
  받아들이는 주소 꼴 열 가지와 우리 것처럼 보이는 주소는 2 단계 시험 `gvurl` 이 봐요. 보낼 곳 (`ours`) · 원격 끝 읽기 (`rb`) 가 2 단계 push 블록과, 글자 그대로 검사 (`RX`) 와 그 인자가 §4 와 바이트까지 같은지는 x05.
- **보낸 뒤** — 원격이 바로 움직임 p19 · 다시 읽기 실패 p19b · 로컬 ref 를 못 지움 p20.
- **push 직전 글자 그대로 검사** — 화면에 안 보이는 파일에 든 가짜 IPv4 · IPv6 · 홈 경로 · 계정 · 호스트 · JSON 을 풀어야 보이는 IPv4 p21 – p21f · 검사가 오류로 끝남 p21g · 계정 · 호스트 · 이 기계 주소 · 홈을 못 읽음 p23 – p23f · 커밋에서 파일을 못 꺼냄 p24 · p24b.
- **보기** — 기록을 0 줄 · 1 줄 찍고 끊김 p22 · p22b (확인 글자를 안 냄).
- **판정 (§5)** — origin 끝에서만 카드 쌍을 철회 j45 · origin 끝에서만 회수 폴더가 바뀜 · 지워짐 j45b · j45e · 상관없는 커밋이 앞섬 (양성) j45d · 해시 없이 이름만 있는 `RAW_SHA256SUMS` 줄 j45c.
- **JSON** — `NaN` · `Infinity` · `-Infinity` 는 멈추고 문자열 안의 그 글자는 지나감 x04.
- 가짜 git 은 `remote get-url` 이 찍는 시험용 원격 경로만 우리 GitHub 주소로 바꿔 줘요 — 블록 글은 그대로예요.

agy 회신 (⚑보조 · 12-23) 에서 새로 보는 것 — Codex 고침까지만 든 판 (§4 `78d4332333836a34` · §4-1 `78570f8061fcf526` · §5 `63240bfb6b010cc7`) 에 돌리면 새 칸이 다 빨개요 (p25b 만은 시험이 넘긴 `GIT_CONFIG_GLOBAL` 을 그 판이 안 풀어서예요 — 보내는 곳 확인은 그 판에 이미 있었어요):

- **글자가 붙은 IPv6 (P2-2 · 2 단계 P1-1)** — 걸려야 할 꼴 서른일곱과 지나가야 할 C++ · Fortran 이름 · 시각 · MAC 을 x01 이 한 번에 보고, 실행 기록에 든 것은 §4 ③ 이 f66k · f66m, 화면에 안 보이는 표 · JSON 에 든 것은 push 블록이 p21h · p21i. 찾는 글이 2 단계 문서의 두 곳과 같은지는 x05.
- **물려받은 git 설정 (P2-1)** — `GIT_CONFIG_GLOBAL` · `GIT_CONFIG_SYSTEM` 이 origin 주소를 남의 저장소로 바꿔도 풀고 제 저장소에만 f106 · f106b · 판정 j49 · 그 설정 파일이 깨져 git 이 이름을 못 찍는 셸 f106c · j49b · 기계의 설정 파일이 깨졌으면 첫머리에서 멈춤 f106d · p25 · j49c · 기계의 설정 파일이 주소를 바꾸면 보내는 곳 확인이 멈춤 p25b.
- **서명 설정 (P2-6)** — 서명이 켜지고 서명 프로그램이 늘 실패하는 기계에서도 회수 · 다시 만들기 · push 가 됨 f107.
- **판정이 보는 회수 폴더 (P2-5)** — 실행 파일 j46 · 커밋 안의 링크 j46b · 내용이 같은 링크로 바뀐 작업 트리 파일 · 폴더 j46c · j46d · `done.txt` 가 RC 0 아님 · 두 줄 · 앞 검사 실패 j47 · j47b · j47g · `progress.txt` 의 봉인이 다름 · 두 줄 · 봉인 끝 없음 · 파일 없음 j47c – j47f.
- **판정 표 (P3-7)** — 종료 0 · 1 인데 표가 없거나 `V1_pass` 가 어긋남 (글 `"true"` · `null` 포함) j48 – j48e · 표 폴더 자리에 끊긴 링크 j48f.
- **JSON (P2-3)** — 같은 키 두 번 (안쪽 묶음도) · 글 · 수 · `null` 하나뿐인 것은 멈추고, 다른 묶음에 있는 같은 키는 지나감 x04.

GV 에서 새로 보는 것:

- **마지막 문** — 단위 x04 (맞는 폴더 셋 · 한 곳만 틀린 폴더 스물여섯 꼴 · 찍는 줄 한도 40 · 오류 2) · 세 곳 (§4 · §4-1 · 2 단계 push) 이 같은 글이고 이름 규칙 · 부르는 `gv()` 도 같음 x03 · 기록을 찍는 우리 코드의 글자가 다 정한 글자 안 x03b · 옛 python 꼴 (`LC_ALL=C` · UTF-8 모드 없음) 로 불러도 돎 f105 ·
  §4 에서 멈춤 (ESC f66d · 폭 없는 공백 f76g · 못 읽는 JSON f76l · 제어 글자 f76m · 깨진 바이트 f76o · 목록 밖 글자 f99) · §4-1 에서 멈춤 p10 · p10b.
- **기록 읽기 · 확인 글자** — 틀린 글자 · 앞 일곱 글자만 p11 · 입력 끝 p12 (모든 기록 줄이 보이고 봉인 · JSON · CSV 는 안 보이는지도) · 빈 줄 · 탭 · CR 뒤의 맞는 글자 p13.
- **push 직전** — 받은 끝의 카드가 다름 p14 · `status` 가 `active` 아님 p14b · 받은 뒤 원격이 움직임 p15 (lease 가 거절) · **옛 회수 블록 (커밋 39c993af3) 으로 만든 로컬 커밋을 새 push 블록이 올림** p16.
- **부른 셸** — 물려받은 `GIT_*` f101 · f101b · j42 (`IFS=:` 와 같이면 f101c · j42b — `IFS` 를 먼저 되돌려야 이름 목록이 갈려요) · `set -C` · `set -f` · `nocasematch` · glob f102 · p17 · j43 · j44 · `RC=0` 뒤 깨진 바이트 f104.
- **`RAW_SHA256SUMS`** — 찾기가 일부만 내고 실패 · 성공 f100 · f100b · 판정 쪽 빠진 줄 · 겹친 줄 j41 · j41b.
- **계약 4 — 안 잡는 것** — 마크다운 · HTML 로 가른 주소 (f66e · f66f) 는 지나가고, 그 줄이 push 블록의 기록 보기에 그대로 떠요.

앞 판 (GL – GU-C) 의 시험 표 · 검토 이력은 git 에 있어요 (커밋 39c993af3 의 이 문서 §7 · §8) · 처분표는 `kb/reviews/claude_GL_reconcile_…` – `claude_GU_reconcile_dem03_gt_fix_bundle_2026_12_22.md`.
은퇴한 ibb 블록 시험 (`tools/wad/test_theta_v1_block.sh`) 은 그 블록이 핀한 판의 코드로 재생해요 — 그 blob 이 없는 얕은 클론이면 `exit 2` 로 멈춰요.

## 8. 확인 못 한 것 · 어긋남

**확인 못 한 것 (진짜 kgy · 진짜 UMA)**

- tmux — 서버가 이미 떠 있을 때 넘긴 `HOME` · `PATH` 로 실행기가 도는지 · remain-on-exit · '없음' 문구의 다른 꼴 (모르는 문구면 멈춰요).
- 진짜 UMA · GPU — 체크포인트 로드 · 결박 잣대의 실물 값 · CPU 결박 탐침 시간 (한도 600 초) · 걸리는 시간 · 봉인 안 체크포인트 경로가 `~` 로 줄어드는지 (회수 ① 이 봐요) · 진짜 봉인의 `v1-judge` 종료 0 / 1 (가짜 LJ 봉인은 거부 2 까지만 봤어요).
- `nvidia-smi` — 한 조회 표본 (`memory.used,utilization.gpu`) 을 kgy 에서 낸 적이 없어요 · 탭 · CR · 비 ASCII 를 내면 거짓 멈춤이에요.
- **진짜 실행 기록 (UMA · torch 경고 · tqdm) 이 정한 글자 안인지** — ANSI 색 같은 제어 글자가 있으면 §4 ⑤ 가 `파일:줄 — 정한 글자 밖 U+XXXX` 로 멈춰요. 우리 코드가 찍는 글자는 x03b 가 봐요.
- 보내는 주소 아래쪽 — SSH 설정의 `HostName` · 전송 방법을 바꾸는 git 설정 (`core.sshCommand` · `remote.origin.vcs`) · `/etc/hosts` · 프록시 · git 훅 · 서버가 받은 뒤의 일은 push 블록이 못 봐요 (`pushurl` · `insteadOf` · `pushInsteadOf` 는 git 이 실제로 쓸 주소로 풀어서 봐요).
- kgy 의 도구 — `od -An -v -tx1` · `pgrep` 종료 꼴 · `getent` · `hostname -s` · `hostname -I` 가 다 나오는지 (하나라도 비면 ① 에서 멈춰요) · git 판 (`author.name` 설정은 2.22 부터 · `rev-parse --local-env-vars` · `--force-with-lease` · `update-ref` 의 옛 값 대조) · 전역 설정 · 훅 · push 자격 증명과 진짜 거절 문구 · 홈이 링크인지.
- 감시 화면은 실행 중 GPU 표본 실패를 따로 안 띄워요 (`chain.log` 에만 남아요).
- 판정 시험 (j*) 은 KST 자정을 넘어 돌면 폴더 날짜가 갈려 빨개져요 (블록 탓 아님 — 다시 돌려요).

**거짓 멈춤 (안전한 쪽 · 화면을 보고 정해요)** — 홈 경로 바로 뒤에 `.` · `-` 가 이어진 글 · 마디 넷 이상 판 번호 · 루프백 주소 · 16 진 글자만으로 이어진 `a::b` 꼴 이름 (`c10::add` · `dead::beef` · `mod_a::face` · `a::b::`) · 목록에 없는 기호나 다른 언어 글자 · 우리 저장소라도 SSH 별칭 · 포트를 적은 `https://` 주소 · `http://` 로 적힌 `origin` · `LC_ALL=C` 인 python 3.6 (마지막 문 말고 다른 검사 글은 `-c` 로 불러서 회수 ① · push ② 가 `Unable to decode the command …` 와 함께 멈춰요 · 3.7 부터는 괜찮아요).

**계약대로 안 잡는 것** (회수 검사 계약 4) — HTML · 마크다운 · 문자 참조로 가른 주소 · 명단에 없는 이름과 호스트 · 보이는 글자로 바꿔 쓴 주소. `.log` · `.txt` 안이면 push 블록에서 사람이 봐요.
  글자로 못 가르는 IPv6 둘도 지나가요 — 콜론 둘 양쪽 낱말이 다 숫자로 시작하지 않고 왼쪽 낱말의 중간부터 주소인 것 (`xfe80::abcd` · C++ 이름과 같은 꼴) · IPv4 를 품은 IPv6 를 줄이지 않고 적은 뒤 숫자가 더 붙은 것.
  `progress.json` · 봉인 안에 `\u001b` 처럼 **글자로 적은** 제어 글자도 지나가요 — 마지막 문은 날 글자를 보고, 이 둘은 화면에 안 떠요 (주소 · 이름은 푼 문자열에서 ③ 이 봐요).

**꺼도 앞뒤 검사가 막는 뒷받침 (변이 표에 없음)** — 제출 ③ `sha256sum -c SHA256SUMS` · ② `HEAD = $C` · ⑤ `[ ! -e "$R" ]` · 실행기 `.run.lock` · `restricted` 의 판독 상태 · `od -v` · 회수 ③ 봉인 사본 다시 대조 · `readonly` 임시 폴더 · 별칭 `pwd -P` · 별칭 긴 순서 · 호스트 FQDN · `${HN%%.*}` · 주소의 줄인 꼴 ·
  커밋 대조의 `ls-tree` 목록 · 부모 수 · 무효 런 둘째 고리의 파일 · sha256 · 첫 고리의 `[ -f ]` · `! -L` · 봉인 세기 고리의 `! -L` · `IFS` 두 겹 · 회수 블록의 glob 설정 되돌리기 · 회수 · 판정의 `set +C` (같은 파일에 두 번 쓰는 자리가 없어요 — 구조 g01 이 글로 봐요) · push ③ 의 트리 대조 (다이제스트와 겹침) · 생성기 '무효_런' 두 줄.

**V1 회수 뒤로 미룬 것** — 실행기 `dup_ok` 의 '못 읽음 = 없음' 틈 · 실행기 쪽 glob 설정 방어 (지금은 제출 ① 이 먼저 봐요).

**어긋남 (보고만)**

1. 지시는 *"v1-run → v1-judge 를 tmux 안에서"* 였지만 카드 §9 ③ (sha256 을 먼저 적은 뒤 판정) 때문에 판정은 회수 뒤 클라우드예요 (§5 · ibb 도 같았어요).
2. 감시 줄은 `$HOME/lldvar/tools/…` 가 아니라 받은 판의 worktree `$HOME/work/wt_gbth/tools/…` 예요 (`~/lldvar` 를 옮기지 않으려고).
3. 실행기는 판 탐침과 드라이버를 둘 다 `python -I` 로 돌려요 (사용자 site · PYTHONPATH 무시).
4. 시작 뒤 GPU 경합은 막지 않아요 (5 초 표본만 — 실패도 `chain.log` 에 남겨요).
5. 감시 스크립트는 핀하지 않았어요 (화면만 · 봉인에 안 닿음).

**기록만 (고치지 않음)** — `theta_v1_kgy_pins.py --check` 는 표지 안 핀만 대조해요 (표지 밖 줄은 블록 시험이 봐요) · 실행 중 계산 프로세스 표본이 `PID, [N/A]` 꼴이면 그대로 적어요 (멈추지 않음) · `relax_uma_d3.py` 의 가장자리 셋 (`dataclasses.asdict` · 섞인 이중 `torch.load` · `.pyc` 만 깔린 패키지) 은 다 거부로 끝나요.
