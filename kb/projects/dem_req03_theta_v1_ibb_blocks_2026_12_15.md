---
title: "DEM 03 θ 카드 V1 단독 — ibb 블록 (제출 · 감시 · 회수) 과 클라우드 판정 · 2026-12-15"
date: 2026-12-15
updated: 2026-12-15
tags: [dem, w_ad, grain-boundary, theta, uma, ibb, block]
status: ⛔ 다시 쓰지 않음 — 412113 이 UMA 결속 거부 (rc 2 · fairchem 2.21.0 패키지 보조 파일) 로 멈췄고 V1 기계는 kgy 로 옮겼어요 (θ 카드 개정 4 · D-2026-12-15-dem-req03-gb-theta-uma-amend4-v1-kgy) · 새 블록은 kgy 판 · 이 문서의 핀 gb_rigid_separation.py 는 12-15 고침 판으로 맞춤 (시험 그물 유지)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: multi-source-primary
---

# DEM 03 θ 카드 V1 단독 — ibb 블록과 클라우드 판정

> ⛔ **은퇴 · 핀 낡음 (12-17)** — GL 고친 묶음 (12-16 · 에이전트 A · B) 뒤 드라이버 · relax · grs 지문이 바뀌어 본문에 박힌 핀 (드라이버 세 곳 · grs 두 곳) 은 옛 값이에요. 블록으로 쓰지 않아요 — V1 은 kgy 블록 `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md` (본문은 기록으로 그대로 둬요).

트랙 = W_ad (DEM-DFT) · DEM 요청 03 갈래 A (θ UMA 길) · 1저자 = 사용자.
Codex GK (12-15) 가 **GO** 를 줬어요 — *"ibb GPU 1장의 θ V1 단독 v1-run → v1-judge 실행을 승인합니다"*
(`kb/reviews/codex_GK_reply_dem03_gb_theta_v1_r12_2026_12_15.md` · 마지막 코드 커밋 `a01e4a64d` · 핀 `kb/reviews/codex_GK_evidence_2026_12_15/pins.json`).
이 문서는 블록 셋과 판정 기준만 담아요. 허브 (`kb/projects/dem_request03_lpscl_gb_2026_12_07.md`) · `kb/open_items.md` · 카드 · 결정 원장 · 도구는 안 고쳤어요 — 기록은 메인 세션 몫이에요.

## 0. 흐름 한눈에

| 차례 | 누가 · 어디서 | 하는 일 | 절 |
|---|---|---|---|
| ① 제출 | 사용자 · ibb | 큐 (θ 잡 없음) → worktree 깨끗함 · 판 받기 → 입력 · 코드 sha256 → uma python · 체크포인트 · 경로 → `sbatch` · JOBID | §2 |
| ② 감시 | 사용자 · ibb | `watch -n 30` (값 없음 · 진행 · 봉인 ✓) | §3 |
| ③ 회수 | 사용자 · ibb | 봉인 · 옆 `.sha256` (바이트 그대로) + 잡 기록 (홈 경로 가림) → 커밋 · push | §4 |
| ④ 기록 먼저 | 메인 세션 · 클라우드 | 봉인 sha256 을 `kb/open_items.md` · 카드에 적고 커밋 (카드 §9 ③) | §5 |
| ⑤ 판정 | 메인 세션 · 클라우드 | `v1-judge` → 통과 / 못 넘음 한 줄 · 게이트 표 JSON | §5 |

- **쓰는 곳**: θ 전용 worktree `~/work/wt_gbth` (허브에 θ 쪽 worktree 이름이 없어서 새로 정했어요) · 계산 폴더 `~/work/ibb_jobs/gbthv1_<JOBID>` (실행기가 만들어요) · 판은 `claude/friendly-meitner-lldvar` 끝이에요.
- **안 건드리는 것**: 돌고 있는 `402147` (gbrlx010) 의 worktree — 12-15 19:55 KST 무렵까지 써요. 블록 셋은 그 이름을 아예 안 써요 (시험이 블록 글에서 확인해요).
  메인 저장소 `~/work/Yonghoon-DEM-DFT` 는 `fetch` · `worktree add` 만 하고 체크아웃을 안 바꿔요. `wt_gbth` 가 이미 있으면 받기와 체크아웃을 그 worktree 안에서 해요 (FETCH_HEAD 는 worktree 마다 따로).
- **장**: RTX 3090 1 장 · CPU 4 · 한도 2 시간 (실행기 머리의 6 일을 제출 줄에서 줄여요 · 단일점 15 개는 몇 분) · qos `rtx3090-5` 안. 다른 잡이 장을 다 쓰고 있으면 PENDING 으로 기다려요.
- **판정은 ibb 에서 안 해요** — 실행기는 V1 을 판정하지 않고 (머리말 '못 하는 것'), 카드 §9 ③ 이 sha256 을 먼저 적으라고 해서 판정은 회수 · 기록 뒤 클라우드에서 해요 (§5).

## 1. 결과 전 판정 기준 — 카드 원문 그대로

카드 `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json` (sha256 `bb4877e2…` = GK 핀) · 결정 `D-2026-12-08-dem-req03-gb-theta-uma`.
개정 1–3 · 12-11 문구 정리가 모두 V1 문턱을 *'안 바뀌는 것'* 에 적었어요. 아래는 키와 원문이에요 — 새 기준을 더하지 않았어요 (`…` 은 줄임).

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
- **§6 [3]** — V1 이 먼저 걸리면 (1 단계 판독 때) Σ3 (112) · Σ5 (210) 훑기를 멈춘다 (장 아낌) · V3 DFT 는 계속 (DFT 결과로 · V1 실패를 표지에 적는다).
- **12-11 문구 정리 `Q10_V1_단독_선행_범위`** — V1 은 1단계 정본 입력 17개 (manifest.json + SHA256SUMS) 및 실제 로드된 단일 체크포인트 파일 SHA-256 1개 결속을 강제한다 (gb_theta_uma.py 반영). …

도구에서 이 기준이 사는 곳: `tools/wad/gb_theta_uma.py` 의 `V1_TOL` · `V1_RMSE_MAX` (둘 다 카드 문턱 그대로) ·
`v1-judge` 종료 0 = 통과 · 1 = 못 넘음 · 2 = 거부 · 3 = 판정 못 함 (1 단계 G3 가 통과가 아니면 3 = 카드 `판정_못_함`).
화면에는 *"V1 ① 통과/못 넘음 · ② … → V1 …"* 한 줄만 나오고 |Δ| · RMSE 는 `--json` 게이트 표에만 들어가요.

## 2. 제출 블록 (ibb · 사용자 붙여넣기 · gbthv1)

- 하는 일:
  - ① **큐 먼저** — 큐에 θ 잡 (이름이 `gbth` 로 시작 · `gbthv1` 포함) 이 없어야 해요 (squeue 가 실패해도 멈춤). 같은 이름만이 아니라 앞머리로 보는 까닭은, `wt_gbth` 를 쓰는 잡이 큐에 있는 동안 ② 가 판을 옮기면 그 잡이 다른 코드로 돌 수 있어서예요. 봉인된 `gbthv1_*` 폴더도 없어야 해요 (봉인은 한 번).
  - ② `~/work/wt_gbth` 가 깨끗한지 보고 `claude/friendly-meitner-lldvar` 끝으로 (없으면 메인에서 받아 새 worktree).
  - ③ **봉인 대조** — 1 단계 정본 입력 폴더 `db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25` 의 `manifest.json` · `SHA256SUMS` sha256 = 핀 + `sha256sum -c` (17 `.in`) · 실행기 · 드라이버 · 드라이버가 읽는 모듈 넷 sha256 = 핀.
  - ④ uma python 있음 · UMA 체크포인트 `uma-s-1p1.pt` 가 `~/.cache/fairchem` 에 있고 실제 경로가 홈 안 · `~/work/ibb_jobs` 의 실제 경로 = `$HOME/work/ibb_jobs` (아래 '왜').
  - ⑤ `sbatch --parsable` (`-p rtx3090 --qos=rtx3090-5 -N 1 -n 1 -c 4 --gres=gpu:rtx3090:1 -t 02:00:00` · `--export=MODE=v1-run,SRC,REPO,PY,HOME` 만 — `ALL` 금지는 실행기 FP P1-1 · HOME 은 12-15 더함: ALL 없이 내면 Slurm 판에 따라 잡에 HOME 이 안 넘어와 실행기 37 줄 (`set -u`) 에서 바로 멈춘다 · 402147 · R0 탐침은 ALL 로 내서 이 꼴은 ibb 에서 아직 안 돌았다) → JOBID · 감시 줄.
- 핀 — 모두 지금 저장소 실측이에요. GK 목록에 있는 것은 GK 핀과 같고, 없는 둘 (드라이버가 `import` 하는 모듈) 은 지금 저장소 값이에요 (`a01e4a64d` 뒤 바뀜 0).

| 파일 | sha256 (앞 16 자) | 출처 |
|---|---|---|
| `010_0.25/manifest.json` | `adbcd1dd95dcb63e…` | 드라이버 `STAGE1_MANIFEST_SHA256` |
| `010_0.25/SHA256SUMS` | `f67ae6e23c71dd9f…` | 드라이버 `STAGE1_SUMS_SHA256` · GK 핀 |
| `tools/wad/run_gb_theta_uma_ibb.sbatch` | `73ab9b9db29f78e5…` | GK 핀 |
| `tools/wad/gb_theta_uma.py` | `b7230a7bccc92cbb…` | GK 핀 |
| `tools/wad/relax_uma_d3.py` | `f78340899915846d…` | GK 핀 |
| `tools/wad/gb_csl_bicrystal.py` | `0977c51d98bb7858…` | GK 핀 |
| `tools/wad/gb_rigid_separation.py` | `472621e6d43b3abb…` | 지금 저장소 (GK 목록 밖 · 12-15 구 러너 부모 · 가린 회수 고침 판 · 전 판 `d9fd4699…`) |
| `tools/wad/se_sym_slab.py` | `bff4e0d423950593…` | 지금 저장소 (GK 목록 밖) |

- **왜 ④ 에서 경로를 보나** — 드라이버는 봉인 안 경로를 `$HOME` 글자만 `~` 로 줄여요 (`_home_scrub`). 실행기는 계산 폴더를 `pwd -P` (실제 경로) 로 잡고, 체크포인트 경로도 실제 경로로 적혀요.
  홈 · `~/work/ibb_jobs` · 캐시가 링크면 봉인에 계정이 든 경로가 남고, 봉인은 sha256 때문에 나중에 가릴 수 없어요 → 그럴 땐 내기 전에 멈춰요. **ibb 는 홈이 링크예요 (12-15 실측)** — 그때는 블록을 고치지 않고 **실제 경로를 `HOME` 으로 둔 셸**에서 같은 블록을 내요 (§2-1).
- 한도 2 시간 = R0 탐침 블록 (허브 §16) 과 같은 값이에요.
- 화면: `== ①` … `== ⑤` 줄이 차례로 나오고, 끝에 `✅ 냈다 (gbthv1 <JOBID>) — 감시: watch -n 30 '…'` 한 줄이 나와요. 멈추면 마지막 `==` 줄이 멈춘 단계예요.
  `sbatch` 응답이 이상하면 (종료 11) 접수 여부를 모르는 거라 squeue 로 먼저 보고, 큐에 있으면 다시 내지 않아요.

```bash
set +H
# DEM 03 θ 카드 V1 단독 (UMA 단일점 15 · RTX 3090 1 장 · 몇 분) — Codex GK GO 12-15 · 판정은 회수 뒤 클라우드 v1-judge (sha256 을 open_items · 카드에 먼저 적은 뒤)
B=claude/friendly-meitner-lldvar; MAIN=$HOME/work/Yonghoon-DEM-DFT; W=$HOME/work/wt_gbth; S=$W/db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25; PY=$HOME/apps/miniforge3/envs/uma/bin/python
( echo "== ① 큐 · 계산 폴더 — θ 잡 (gbth…) 없음 · 봉인된 V1 폴더 없음 (판을 옮기기 전에 본다 · 봉인은 한 번)" \
 && { SQ=$(squeue -u "$USER" -h -o "%j") || { echo "⛔ squeue 조회 실패 — 큐 확인 불가"; false; }; } \
 && { ! printf '%s\n' "$SQ" | grep -q '^gbth' || { echo "⛔ θ 잡 (gbth…) 이 이미 큐에 있다 — 다시 내지 않는다 (그 잡이 ~/work/wt_gbth 를 쓰는 동안 판을 옮기지 않는다)"; false; }; } \
 && { [ -z "$(ls -d "$HOME"/work/ibb_jobs/gbthv1_*/out/v1_uma_energies.json 2>/dev/null)" ] || { echo "⛔ 봉인된 V1 폴더가 이미 있다 — 다시 내지 않는다 (봉인은 한 번)"; false; }; } && echo "  ✓ 큐 · 계산 폴더" \
 && echo "== ② 판 받기 — worktree ~/work/wt_gbth 깨끗함 확인 · $B 끝으로 (다른 worktree · 메인 체크아웃은 안 바꾼다)" \
 && { ! git -C "$W" rev-parse --git-dir >/dev/null 2>&1 || [ -z "$(git -C "$W" status --porcelain)" ] || { echo "⛔ ~/work/wt_gbth 에 커밋 안 된 변경이 있다"; false; }; } \
 && { if git -C "$W" rev-parse --git-dir >/dev/null 2>&1; then git -C "$W" fetch -q origin "$B" && git -C "$W" checkout -q --detach FETCH_HEAD; else git -C "$MAIN" fetch -q origin "$B" && git -C "$MAIN" worktree add -q --detach "$W" FETCH_HEAD; fi; } \
 && git --no-pager -C "$W" log -1 --format='  판 %h %s' | cut -c1-80 \
 && echo "== ③ 봉인 대조 — 1 단계 정본 입력 17 (manifest · SHA256SUMS · 사본 대조) · 실행기 · 드라이버 · 드라이버가 읽는 모듈 넷" \
 && ( cd "$S" && printf '%s\n' "adbcd1dd95dcb63e21a7be34ac1bfaddfb091a54e4239ec015c2e871ddd3c1f4  manifest.json" "f67ae6e23c71dd9f70883bc3067fc4d9ef685f800a86afc54e165cec5c2c1873  SHA256SUMS" | sha256sum -c --quiet - && sha256sum -c --quiet SHA256SUMS ) \
 && ( cd "$W" && printf '%s\n' "73ab9b9db29f78e588a8384e4235530083d5e4404fb3cd81cfb667d73e3eb8b1  tools/wad/run_gb_theta_uma_ibb.sbatch" "b7230a7bccc92cbbd9a8aa0075990d8f7b0c046075c7da21dda72c51d4f060a2  tools/wad/gb_theta_uma.py" "f78340899915846db2dfb9b7cfae779eb3ea7227bc017f02d305287412b6b907  tools/wad/relax_uma_d3.py" "0977c51d98bb7858d55d461d89786e0a14b5054ffbc809b0f96b1cf756841b5a  tools/wad/gb_csl_bicrystal.py" "472621e6d43b3abb40c98b2b527ebc08d2da93dbc2dfdcf13b692b08865015f9  tools/wad/gb_rigid_separation.py" "bff4e0d423950593612bf708b9010fccdb589a8fcb23f8a54541e458ddf96e8d  tools/wad/se_sym_slab.py" | sha256sum -c --quiet - ) && echo "  ✓ 입력 17 · 실행기 · 드라이버 · 모듈 넷" \
 && echo "== ④ uma python · UMA 체크포인트 · 계산 폴더 실제 경로 (봉인 안 경로가 ~ 로 줄어드는지)" \
 && { [ -x "$PY" ] || { echo "⛔ uma python 이 없다 (~/apps/miniforge3/envs/uma/bin/python)"; false; }; } \
 && { CK=$(find "$HOME/.cache/fairchem" -name uma-s-1p1.pt 2>/dev/null); [ -n "$CK" ] || { echo "⛔ UMA 체크포인트 uma-s-1p1.pt 가 ~/.cache/fairchem 에 없다 (잡은 HF_HUB_OFFLINE=1 이라 받지 않는다)"; false; }; } \
 && { for c in $CK; do [ -f "$c" ] && case "$(readlink -f "$c")" in "$HOME"/*) true;; *) false;; esac || { echo "⛔ 체크포인트가 깨졌거나 실제 경로가 홈 밖이다 (봉인에 ~ 로 안 줄어든다)"; exit 1; }; done; } \
 && mkdir -p "$HOME/work/ibb_jobs" && { [ "$(cd "$HOME/work/ibb_jobs" && pwd -P)" = "$HOME/work/ibb_jobs" ] || { echo "⛔ ~/work/ibb_jobs 의 실제 경로가 \$HOME/work/ibb_jobs 가 아니다 (링크) — 봉인에 계정 경로가 남는다"; false; }; } \
 && echo "  ✓ uma python · 체크포인트 · 계산 폴더 경로" \
 && echo "== ⑤ 제출 — gbthv1 (V1 단일점 15 · RTX 3090 1 장 · CPU 4 · 한도 2 시간)" \
 && J_RAW=$(sbatch --parsable ${ACCT:+-A $ACCT} -J gbthv1 -p rtx3090 --qos=rtx3090-5 -N 1 -n 1 -c 4 --gres=gpu:rtx3090:1 -t 02:00:00 --export=MODE=v1-run,SRC="$S",REPO="$W",PY="$PY",HOME="$HOME" "$W/tools/wad/run_gb_theta_uma_ibb.sbatch") \
 && J=${J_RAW%%;*} && { JRE='^[0-9]+(;[A-Za-z0-9_.-]+)?$'; [[ "$J_RAW" =~ $JRE ]] || { echo "⛔ sbatch 응답 비정상 ($J_RAW) — 접수 여부 미확인 · squeue 로 먼저 본다 (큐에 있으면 다시 내지 않는다)"; exit 11; }; } && echo "  JOBID gbthv1 $J" \
 && echo "✅ 냈다 (gbthv1 $J) — 감시: watch -n 30 'bash \$HOME/work/wt_gbth/tools/wad/watch_gb_theta_uma_ibb.sh $J'" \
) || { RC=$?; if [ "$RC" = 11 ]; then echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (접수 여부 미확인 · 큐 확인 뒤 판단)"; else echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (제출 안 함)"; fi; false; }
```

## 2-1. 홈이 링크인 기계 (ibb) — 실제 경로 셸에서 같은 블록

- 12-15 ibb 실측: 제출 블록 ① ② ③ 통과 (판 `fd3d65c78`) · ④ 에서 '체크포인트가 깨졌거나 실제 경로가 홈 밖' 으로 멈춤 (제출 안 함) → 읽기만 하는 진단 블록:
  홈의 실제 경로 ≠ `$HOME` 글자 · `~/.cache` · `~/.cache/fairchem` · `~/work` · `~/work/ibb_jobs` 다 그 실제 경로 아래 · 체크포인트 `uma-s-1p1.pt` 는 진짜 파일 (링크 아님) ⇒ **홈 자체가 링크**예요 (캐시 · 체크포인트는 멀쩡).
- 길 — 블록은 그대로 두고 셸의 `HOME` 만 실제 경로로:
  1. `HOME="$(cd ~ && pwd -P)" bash` — 새 셸 (원래 셸은 그대로 남아요).
  2. §2 블록을 그대로 붙여요 → ④ 가 통과하고 (`readlink -f` · `pwd -P` 가 `$HOME` 글자와 같아짐) `--export` 의 `SRC` · `REPO` · `PY` · `HOME` 이 다 실제 경로로 잡에 가요 →
     실행기 계산 폴더 (`pwd -P`) = `$HOME` 글자 · 드라이버 `_home_scrub` 이 그 글자를 `~` 로 줄여서 봉인에 홈 글자가 안 남아요.
  3. 감시 줄은 어느 셸에서 돌려도 같아요 (`$HOME` 글자로 폴더를 찾고 `~` 로 찍음) · 끝나면 `exit` 로 원래 셸로.
- 회수 (§4) 는 원래 셸 · 실제 경로 셸 어느 쪽이든 돼요 (블록이 `$HOME` 과 `pwd -P` 둘 다 `~` 로 가려요 · 시험 `e03` · `e03p`).
- 이 셸은 θ V1 제출 · 감시에만 써요 — 다른 블록은 원래 셸에서 시험했어요.
- 진짜 UMA 체크포인트 경로 (봉인 안) 가 `~` 로 줄어드는지는 LJ 시험이 못 봐요 (체크포인트를 안 읽음) → 진짜 잡에서는 회수 블록 ① 의 '봉인 안 계정 · 홈 경로' 검사가 봐요 (남아 있으면 멈춤 · 봉인은 못 고치니 그때 묻는다).

## 3. 감시 줄 · 화면

`watch -n 30 'bash $HOME/work/wt_gbth/tools/wad/watch_gb_theta_uma_ibb.sh <JOBID>'`

제출 블록 끝 줄이 JOBID 를 채워 이 줄을 그대로 찍어요. 인자는 JOBID 하나예요 (계산 폴더 `~/work/ibb_jobs/*_<JOBID>` 를 스스로 찾아요).

화면 — 값 · 에너지 · 힘은 안 찍고, 경로는 `~` 로 줄여요:

- 머리 `══ θ UMA V1 단일점 · 잡 <JOBID> · <월-일 시:분:초> ══` — 드라이버의 `progress.txt` 가 생기기 전에는 `θ UMA 잡`.
- `Slurm  gbthv1 RUNNING · 경과 … / 한도 2:00:00 · <노드>` — 큐에서 빠지면 `Slurm  큐에 없음 · sacct: COMPLETED …`.
- `폴더   ~/work/ibb_jobs/gbthv1_<JOBID>` — 잡이 시작하기 전에는 `폴더   아직 없음 — 잡이 시작하면 생긴다`.
- `단계   V1 단일점[대기|진행|끝|멈춤] 봉인[…]` — 드라이버 전 (입력 대조 · uma env 가져오기 · preflight) 에는 `단계   드라이버 시작 전 (…)`.
- `진행   V1 단일점 · n/15 · 지금 V1 단일점 · 단일점 n (이 잡 h:mm:ss) · 벽시계 h:mm:ss` (끝나기 전만).
- `개수   탐침 2/2 = 주 점 기하 (좌표 대조 · 단일점 안 함)`.
- `GPU    지금 x GB · 최대 y GB / 24` (끝나면 최대만).
- `⚠ …` — 멈춤 (`STOPPED.txt` 첫 줄) · 진행 파일이 10 분 넘게 그대로 · 큐에 없는데 `done.txt` 없음 · 로그의 고정 상태 코드.
- `끝     RC=0 WALL_S=…`.
- `판정   V1 봉인 ✓ · 단일점 15/15 · sha256 <앞 16 자>… · 게이트 (V1 ① · ②) 는 v1-judge 로 (sha256 을 open_items · 카드에 먼저 적은 뒤)` — 이 줄이 나오면 §4 회수예요.
  봉인이 없으면 `판정   봉인 없음 — 멈춤 (위 ⚠ · run.log)` → 회수 블록을 내지 말고 화면을 보내 주세요. 다시 내지 않아요 (봉인은 한 번 · 큐에서 사라진 잡을 다시 내지 않는다).

⚠ 감시기는 GK 범위 밖이에요 (GK Q3 *"sweep·5점 적합·V3b·감시기는 별도입니다"*) · FP 지적 6 *"감시 화면은 인계 증명으로 쓰지 마세요"* → 회수 블록이 `done.txt` · `STOPPED.txt` · 봉인 sha256 을 따로 다시 봐요.

## 4. 회수 블록 (ibb · 잡이 끝난 뒤 · 검사용 · run 아님)

- 하는 일:
  - ① 봉인된 `gbthv1_*` 폴더가 꼭 하나 (JOBID 는 폴더 이름에서 읽어요 — 블록을 고쳐 쓸 필요 없음) · 큐에 그 잡도, 다른 θ 잡 (`gbth…`) 도 없음 · `STOPPED.txt` 없음 · `done.txt` `RC=0` ·
    봉인 sha256 = 옆 `.sha256` = `progress.txt` 의 `sealed_sha256` · 잡 `in/` 의 manifest · SHA256SUMS = 핀 + 17 `.in` 대조 · `node.txt` · 봉인의 드라이버 sha256 = 핀 ·
    봉인 안에 홈 경로 · 계정 이름 없음 (봉인은 가리지 않아요 — 가리면 sha256 이 바뀌어요).
  - ② `~/work/wt_gbth` 깨끗함 → 그 안에서 받기 → 목적 폴더 `db/raw/dem_req03_gb_theta_v1_<JOBID>/` 가 없어야 해요.
  - ③ 임시 폴더에 봉인 · 옆 `.sha256` 은 바이트 그대로 · `done.txt` · `node.txt` · `chain.log` · `run.log` · `preflight.log` · `progress.txt` (+ 있으면 `gpumem.csv` · `progress.json`) 는 홈 경로 → `~` · 홈 경로 · 계정 누출 0 · `RAW_SHA256SUMS`.
  - ④ 커밋 (`-c user.name=ibb`) → 마지막 줄 = 받기 · 그 위로 올리기 (`rebase` — 그새 메인 세션이 push 했을 때) · `git push` (인증 줄 뒤에 다른 줄 없음).
- 398866 회수와 같은 꼴이에요 (작은 파일 · 홈 경로 가림 · 누출 검사 · `RAW_SHA256SUMS` · 커밋 · push 는 사용자). 다른 점은 봉인 두 파일을 바이트 그대로 옮기는 것뿐이에요.
- push 만 실패했으면 (인증 · 그새 원격이 움직임) 이 한 줄만 다시:
  `git -C "$HOME/work/wt_gbth" fetch -q origin claude/friendly-meitner-lldvar && git -C "$HOME/work/wt_gbth" -c user.name=ibb -c user.email=ibb@localhost rebase -q FETCH_HEAD && git -C "$HOME/work/wt_gbth" push origin HEAD:refs/heads/claude/friendly-meitner-lldvar`

```bash
set +H
# 검사용 · run 아님 (θ V1 gbthv1 잡이 끝난 뒤 — 봉인 · 잡 기록을 저장소로 · 홈 경로 가림 · claude/friendly-meitner-lldvar 커밋 · push)
B=claude/friendly-meitner-lldvar; W=$HOME/work/wt_gbth; HP=$(cd "$HOME" && pwd -P)
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
{ ( echo "== ① V1 잡 끝 확인 — 봉인된 gbthv1 폴더 하나 · 큐에 그 잡 · θ 잡 없음 · RC=0 · 봉인 = 옆 .sha256 = progress · 입력 17 · 드라이버 핀 · 봉인 안 경로" \
 && { ls -d "$HOME"/work/ibb_jobs/gbthv1_*/out/v1_uma_energies.json 2>/dev/null | grep -c . | grep -qx 1 || { echo "⛔ 봉인된 gbthv1 폴더가 하나가 아니다 (0 = 아직이거나 멈춤 — watch 화면의 판정 · ⚠ 줄을 보내 주세요 · 2 이상 = 봉인이 둘)"; false; }; } \
 && JD=$(dirname "$(dirname "$(ls -d "$HOME"/work/ibb_jobs/gbthv1_*/out/v1_uma_energies.json)")") && J=${JD##*_} \
 && { [[ "$J" =~ ^[0-9]+$ ]] || { echo "⛔ 잡 번호를 못 읽었다"; false; }; } && echo "  잡 $J · ~/work/ibb_jobs/${JD##*/}" \
 && { SQ=$(squeue -u "$USER" -h -o "%i %j") || { echo "⛔ squeue 조회 실패 — 큐 확인 불가"; false; }; } \
 && { ! printf '%s\n' "$SQ" | awk -v j="$J" '$1 == j || $2 ~ /^gbth/' | grep -q . || { echo "⛔ 잡 $J 또는 다른 θ 잡 (gbth…) 이 큐에 있다 — 끝난 뒤 다시 (~/work/wt_gbth 를 쓰는 잡이 있는 동안 판을 옮기지 않는다)"; false; }; } \
 && { [ ! -e "$JD/STOPPED.txt" ] || { echo "⛔ STOPPED.txt 가 있다 — 회수하지 않는다 (watch 화면을 보내 주세요)"; false; }; } \
 && { grep -q '^RC=0 ' "$JD/done.txt" 2>/dev/null || { echo "⛔ done.txt 가 RC=0 이 아니다"; false; }; } \
 && S1=$(sha256sum < "$JD/out/v1_uma_energies.json" | cut -c1-64) \
 && { [ "$(cat "$JD/out/v1_uma_energies.json.sha256" 2>/dev/null)" = "$S1  v1_uma_energies.json" ] || { echo "⛔ 봉인 sha256 ≠ 옆 .sha256"; false; }; } \
 && { grep -qx "sealed_sha256=$S1" "$JD/out/progress.txt" && grep -qx 'verdict=봉인 끝' "$JD/out/progress.txt" || { echo "⛔ progress.txt 가 이 봉인을 가리키지 않는다"; false; }; } \
 && ( cd "$JD/in" && printf '%s\n' "adbcd1dd95dcb63e21a7be34ac1bfaddfb091a54e4239ec015c2e871ddd3c1f4  manifest.json" "f67ae6e23c71dd9f70883bc3067fc4d9ef685f800a86afc54e165cec5c2c1873  SHA256SUMS" | sha256sum -c --quiet - && sha256sum -c --quiet SHA256SUMS ) \
 && { grep -qF ' · 드라이버 sha256 b7230a7bccc92cbbd9a8aa0075990d8f7b0c046075c7da21dda72c51d4f060a2' "$JD/node.txt" && grep -qF '"driver_sha256": "b7230a7bccc92cbbd9a8aa0075990d8f7b0c046075c7da21dda72c51d4f060a2"' "$JD/out/v1_uma_energies.json" && grep -q '^MODE=v1-run ' "$JD/node.txt" || { echo "⛔ node.txt · 봉인의 드라이버 sha256 (또는 MODE) 이 핀과 다르다"; false; }; } \
 && { ! grep -qF "$HOME" "$JD/out/v1_uma_energies.json" && ! grep -qF "$HP" "$JD/out/v1_uma_energies.json" && ! grep -qwF "$USER" "$JD/out/v1_uma_energies.json" || { echo "⛔ 봉인 안에 홈 경로 · 계정 이름이 있다 — 봉인은 고치지 않는다 (sha256 이 바뀐다) · 커밋 안 함 · 이 화면을 보내 주세요"; false; }; } \
 && echo "  ✓ 봉인 sha256 ${S1:0:16}… · RC=0 · 입력 17 · 드라이버 핀 · 봉인 안 경로 ~" \
 && echo "== ② worktree ~/work/wt_gbth 깨끗함 · $B 끝으로 · 목적 폴더 없음" \
 && DST=db/raw/dem_req03_gb_theta_v1_$J \
 && { [ -z "$(git -C "$W" status --porcelain)" ] || { echo "⛔ ~/work/wt_gbth 에 커밋 안 된 변경이 있다"; false; }; } \
 && git -C "$W" fetch -q origin "$B" && git -C "$W" checkout -q --detach FETCH_HEAD \
 && { [ ! -e "$W/$DST" ] || { echo "⛔ $DST 가 이미 있다 — 덮지 않는다"; false; }; } \
 && echo "== ③ 복사 — 봉인 · 옆 .sha256 은 바이트 그대로 · 잡 기록은 홈 경로 가림 · 누출 검사 · RAW_SHA256SUMS" \
 && cp "$JD/out/v1_uma_energies.json" "$JD/out/v1_uma_energies.json.sha256" "$TMP/" && ( cd "$TMP" && sha256sum -c --quiet v1_uma_energies.json.sha256 ) \
 && for f in done.txt node.txt chain.log run.log preflight.log out/progress.txt gpumem.csv out/progress.json; do
      if [ -f "$JD/$f" ]; then sed -e "s|$HP|~|g" -e "s|$HOME|~|g" "$JD/$f" > "$TMP/${f#out/}" || exit 1
      else case $f in gpumem.csv|out/progress.json) ;; *) echo "⛔ 파일 없음: $f"; exit 1;; esac; fi
    done \
 && { ! grep -rqF "$HOME" "$TMP" && ! grep -rqF "$HP" "$TMP" || { echo "⛔ 홈 경로 남음"; false; }; } \
 && { ! grep -rqwF "$USER" "$TMP" || { echo "⛔ 계정 이름 남음 ($(grep -rlwF "$USER" "$TMP" | xargs -n1 basename | tr '\n' ' '))"; false; }; } \
 && ( cd "$TMP" && find . -maxdepth 1 -type f ! -name RAW_SHA256SUMS -printf '%f\n' | LC_ALL=C sort | xargs sha256sum > RAW_SHA256SUMS && sha256sum -c --quiet RAW_SHA256SUMS ) \
 && echo "  ✓ $(ls "$TMP" | wc -l) 파일 · 가림 · 누출 0 · RAW_SHA256SUMS" \
 && echo "== ④ 커밋 ($B) — 아래 git push (인증을 물으면 입력 · 이 줄 뒤엔 아무 줄도 없음)" \
 && mkdir -p "$W/$DST" && cp "$TMP"/* "$W/$DST/" \
 && git -C "$W" add "$DST" \
 && git -C "$W" -c user.name=ibb -c user.email=ibb@localhost commit -q -m "DEM 03 theta V1: UMA single-point seal and job records (job $J, home path redacted)" \
 && git --no-pager -C "$W" log -1 --stat --oneline
) || { echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (push 안 함)"; false; }; } && git -C "$W" fetch -q origin "$B" && git -C "$W" -c user.name=ibb -c user.email=ibb@localhost rebase -q FETCH_HEAD && git -C "$W" push origin HEAD:refs/heads/$B
```

## 5. 판정 블록 (클라우드 · 메인 세션 · 사용자 붙여넣기 아님)

순서 (카드 §9 ③):

1. 메인 세션이 회수 커밋을 받아요 (`git pull`).
2. 봉인 sha256 (`db/raw/dem_req03_gb_theta_v1_<JOBID>/v1_uma_energies.json.sha256` 첫 칸) 을 `kb/open_items.md` 와 카드에 **먼저** 적고 커밋해요.
   이 문서를 쓴 에이전트는 두 파일을 고칠 수 없어서 (지시 범위) 메인 세션 몫이에요.
3. 아래 블록을 저장소 뿌리에서 돌려요 — 앞에 `J=<JOBID>; SHA=<적은 64 자>;`. ② 가 HEAD 의 open_items · 카드에서 그 sha256 을 못 찾으면 판정하지 않아요.
4. 판정 한 줄 (통과 / 못 넘음) 을 open_items · 카드에 적어요. 못 넘음이면 카드 §6 (θ 길 닫기) · 값 (|Δ| · RMSE) 은 게이트 표 JSON 에만 둬요.

**클라우드에서 돌아요.** `v1-judge` 는 numpy · ase 만 써요 — torch · fairchem · GPU 가 필요 없고, 체크포인트 파일도 열지 않고 봉인에 적힌 sha256 · 결박 기록만 대조해요 (`require_exists=False`).
이 컨테이너 실측: python 3.13.18 · numpy 2.5.3 · ase 3.30.0 · torch 없음. 기준 파일은 저장소에 있어요 — 1 단계 정본 `db/raw/dem_req03_gb_sep_010_398866` · DFT 결과 기록 `db/properties/dem_req03_gb_separation_010_result_2026_12_08.json` · 점 CSV (`…_points.csv`).
게이트 표는 `db/raw/dem_req03_gb_theta_v1_<JOBID>_judge_<날짜>/` (`v1_gates.json` · `v1_judge.log` · `SHA256SUMS`) 에 써요 — 1 단계 판독 폴더 (`db/raw/dem_req03_gb_sep_010_398866_read_2026_12_08`) 와 같은 꼴이에요.
`v1-judge` 가 거부 (2) · 판정 못 함 (3) 으로 끝나면 화면에 까닭을 찍고 그 폴더를 지워요 (게이트 표가 없는 폴더를 남기지 않아요 · 고친 뒤 같은 블록을 다시 돌릴 수 있게).

```bash
set +H
# 클라우드 (메인 세션) · 사용자 붙여넣기 아님 — ibb 회수 커밋을 받고, 봉인 sha256 을 kb/open_items.md · 카드에 먼저 적어 커밋한 뒤 (카드 §9 ③) · 저장소 뿌리에서 J · SHA 를 주고
J=${J:?잡 번호 (JOBID)}; SHA=${SHA:?open_items · 카드에 적은 봉인 sha256 64 자}; D=db/raw/dem_req03_gb_theta_v1_$J; CARD=db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json; O=${D}_judge_$(TZ=Asia/Seoul date +%Y_%m_%d)
( echo "== ① 회수물 대조 — RAW_SHA256SUMS · 봉인 sha256 = 옆 .sha256 = 적은 값" \
 && { [[ "$SHA" =~ ^[0-9a-f]{64}$ ]] || { echo "⛔ SHA 가 64 자 sha256 이 아니다"; false; }; } \
 && ( cd "$D" && sha256sum -c --quiet RAW_SHA256SUMS ) \
 && { [ "$(sha256sum < "$D/v1_uma_energies.json" | cut -c1-64)" = "$SHA" ] && [ "$(cat "$D/v1_uma_energies.json.sha256")" = "$SHA  v1_uma_energies.json" ] || { echo "⛔ 봉인 sha256 이 적은 값 · 옆 .sha256 과 다르다"; false; }; } \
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

## 6. 시험 — `tools/wad/test_theta_v1_block.sh` (가짜 HOME)

`bash tools/wad/test_theta_v1_block.sh` (기본) · `--mutate` (블록의 검사를 한 자리씩 끄고 빨개지는지) · `ONLY=` · `KEEP=1` · `SCREENS=<폴더>` (끝-끝 감시 화면 두 장을 남김).
블록 글은 이 문서 §2 · §4 · §5 의 첫 `bash` 울타리에서 그대로 읽어요 — 문서를 고치면 시험이 고친 글을 돌려요.

- 가짜: HOME · bare origin (`claude/friendly-meitner-lldvar` · 저장소 파일 그대로 복사) · squeue · sacct · sbatch · uma python (시스템 python3 + LJ · CPU) · nvidia-smi · hostname · UMA 체크포인트 (HF 캐시 꼴 링크) · 판정 흐름 사례의 python3.
- 진짜: git · sha256sum · 실행기 · 드라이버 (`v1-run` · `v1-judge`) · 감시 스크립트. 끝-끝 사례는 제출 블록이 넘긴 `--export` 그대로 실행기를 돌리고, 제출 블록이 찍은 watch 줄을 `sh -c` 로 돌려요.
- 사례마다 돌고 있는 잡의 worktree (`wt_gbsep` 꼴 · 커밋 안 된 표지 파일) 와 메인 체크아웃이 그대로인지 봐요.

| 묶음 | 점검 | 사례 |
|---|---|---|
| 구조 (블록 글 · 문서) | 15 | `set +H` · `bash -n` · 판 이름 · 핀 = 지금 저장소 = 드라이버 상수 = GK `pins.json` · push 는 회수 블록 마지막 줄에만 · sbatch 줄 · 감시 줄 · 돌고 있는 잡의 worktree 이름 안 씀 · 주소 · 홈 경로 · 값 꼴 없음 · §1 인용 = 카드 글자 그대로 |
| 제출 §2 | 25 | 양성 3 (새 worktree · 있는 worktree · `--parsable` 클러스터 꼬리) · 음성 19 — 홈이 링크 · 원래 셸 (`s21` · ibb 12-15 그대로) · worktree 더러움 · 판 없음 · 입력 + SUMS 바뀜 · `.in` 만 바뀜 · 실행기 바뀜 · 모듈 바뀜 · uma python 없음 · 체크포인트 없음 / 홈 밖 / 링크 깨짐 · `ibb_jobs` 링크 · 같은 이름 잡 (`gbthv1`) 큐에 · 다른 θ 잡 (`gbth111`) 큐에 · squeue 실패 · 봉인 폴더 이미 있음 · sbatch 실패 / 빈 응답 / 비정상 응답 |
| 끝-끝 | 15 | `e01` 6 — 제출 → 실제 실행기 (LJ · CPU) → 감시 (도는 중 · 끝) → 회수 → 판정 (진짜 `v1-judge` 가 LJ 봉인을 거부 · 종료 2 · 폴더 안 남김) · `e02` 1 — HOME 없이 넘긴 꼴 → 실행기 `set -u` 멈춤 · `e03` · `e03p` 8 — 홈이 링크 · §2-1 길 (실제 경로 셸에서 제출 → 넘긴 `--export` 그대로 실행기 → 봉인 안 홈 글자 0 → 감시 두 셸 → 회수 원래 셸 / 실제 경로 셸) |
| 회수 §4 | 25 | 양성 4 (기본 · commit 뒤 원격이 앞섬 → rebase · 홈이 링크 · 선택 기록 없음) · 음성 20 (큐 · 멈춤 · RC · 봉인 · 옆 `.sha256` · progress · 입력 · 드라이버 핀 · 봉인 안 계정 / 홈 경로 · 봉인 0 / 2 · worktree · 목적 폴더 · 기록 누출 · 필수 기록 없음) |
| 판정 §5 | 12 | 양성 2 (종료 0 · 1) · 음성 9 — sha256 안 적음 · open_items / 카드가 작업 트리에만 · 다른 sha256 · 게이트 폴더 있음 · 종료 3 · 빈 게이트 표 · 회수물 바뀜 · 64 자 아님 |

결과 (12-15):

- 기본 **82/82** 통과 · `--mutate` **59/59 빨강**.
- 12-15 HOME 넘김 (`e02`) 뒤 **83/83** · 변이 **61/61**. 12-15 §2-1 길 (`s21` · `e03` · `e03p`) 뒤 **92/92** · 변이 61/61 (블록 글은 안 바뀜) — 실행기에 논리 홈을 넘기게 일부러 깨 보면 `e03` ② · ④ 빨강 (봉인에 실제 경로가 남고 회수가 멈춤).
- 일부러 깨 보기 — §2 의 `[ -x "$PY" ] ||` 를 `true ||` 로 바꿈 → **81/82** (`s09` uma python 없음 ✗ · 종료 1) → 백업에서 되돌림 (sha256 이 깨기 전과 같음) → 다시 **82/82**.
- 끝-끝 감시 화면 (가짜 잡 520001) 은 §3 설명과 같았어요 — 끝 화면 여덟 줄 (머리 · `Slurm  큐에 없음 · sacct: …` · `폴더   ~/work/ibb_jobs/gbthv1_520001` · `단계   V1 단일점[끝] 봉인[끝]` · 개수 · `GPU    최대 …` · `끝     RC=0 …` · `판정   V1 봉인 ✓ · 단일점 15/15 · sha256 …`) · 도는 중 화면은 `진행` · `GPU    지금 …` 이 있고 `판정` 이 없어요 · 두 화면 다 값 · 홈 경로 없음.

## 7. 확인 못 한 것 · 어긋남 (보고만 · 안 고쳤어요)

확인 못 한 것:

- 진짜 Slurm — 명시 `--export` 목록으로 HOME · PATH 가 잡에 오는지 (gbrlx010 `402147` 이 같은 꼴 `--export=NGPU=…,SRC=…,REPO=…` 로 ibb 에서 돌았어요) · 큐 · 시간 한도 · 장 배정.
- 진짜 UMA · GPU · 체크포인트 로드 · 걸리는 시간 (시험은 LJ · CPU).
- ~~ibb 의 홈 · `~/work/ibb_jobs` · 캐시가 링크인지~~ → 12-15 확인: **홈이 링크** (§2-1 길) · 진짜 UMA 체크포인트 경로 줄임은 회수 블록 ① 이 봐요.
- 진짜 UMA 봉인의 `v1-judge` 종료 0 / 1 — 가짜 LJ 봉인은 거부 (2) 까지만 봤고, 0 / 1 길은 가짜 python3 로 블록 흐름만 봤어요.
- push 자격 증명 · ibb 의 git (conda 안에만 있으면 `node.txt` 의 commit 칸이 '없음' — 회수 블록은 그 칸을 안 봐요).
- 계정 이름이 봉인 글에 흔한 낱말이면 (예: `uma`) 회수 블록 ① 이 거짓으로 멈춰요 (안전한 쪽).
- `kb/index.md` 재생성은 메인 세션 몫이에요 (지금 lint 오류 2 = 낡은 index · 다른 문서의 깨진 경로 — 이 문서 것은 없음).

어긋남 (고치지 않음):

1. 카드 §9 ③ (sha256 을 open_items · 카드에 먼저) 을 실행기 · `v1-judge` 는 강제하지 않아요 — §5 판정 블록 ② 만 HEAD 에서 확인해요.
2. GK `pins.json` 에 `010_0.25/manifest.json` · `gb_rigid_separation.py` · `se_sym_slab.py` · 감시 스크립트가 없어요 — 블록은 manifest 를 드라이버 상수로, 모듈 둘을 지금 저장소 값으로 묶었어요 (`a01e4a64d` 뒤 바뀜 0). 감시 스크립트는 안 묶었어요 (GK 범위 밖 · 인계 증명 아님).
3. GK `pins.json` 의 판 이름은 `agy/evac-2026-12-09` 인데 블록은 지시대로 `claude/friendly-meitner-lldvar` 를 받아요 — 묶은 파일 내용은 같고, ③ 핀이 실행 때 다시 봐요.
4. 실행기 머리 `-t 6-00:00:00` ↔ 제출 줄 `-t 02:00:00` (일부러 줄임).
5. GK 는 코드를 봤고 이 붙여넣기 블록은 안 봤어요.
6. `kb/open_items.md` ibb 줄의 qos 는 `rtx3090-3` 인데 CLAUDE.md · 지시는 `rtx3090-5` — 블록은 `rtx3090-5`.
7. 봉인 sha256 을 카드에 적으면 카드 sha256 (GK 핀 `bb4877e2…`) 이 바뀌어요 — 카드 §9 ③ 이 요구하는 것이지만, 카드 지문을 묶은 도구 · 원장이 있으면 메인 세션이 같이 봐요.
8. 제출 블록 ④ 는 체크포인트를 `~/.cache/fairchem` 에서만 찾아요 (드라이버는 HF 캐시도 봐요) — 거기에만 있으면 블록이 멈춰요 (안전한 쪽).
