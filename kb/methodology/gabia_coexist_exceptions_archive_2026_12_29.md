---
title: "gabia 에서 GPU pw.x 와 UMA 를 같이 돌린 예외의 기록 (2026-09 – 12 · 모두 소멸)"
date: 2026-12-29
updated: 2026-12-29
tags: [harness, gabia, archive]
status: 보관 — 살아 있는 예외 0 건
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: low
claimType: empirical
evidenceScope: single-source
---

# gabia 공존 예외의 기록 (모두 소멸)

> **지금 살아 있는 예외는 0 건이다.** 아래는 `CLAUDE.md` 의 '계산 자원' 에 있던 글을 고치지 않고 옮긴 것이라 '지금 살아 있는 예외는 1건' 같은 말이 그대로 남아 있다 — 그때의 말이다. 지금 지킬 규칙은 `.claude/rules/machine-gabia.md`, 결정의 정본은 `db/governance/decisions.json` 이다.

> 원장에는 셋이 `active` 로 남아 있다 — 예외 (7) `D-2026-10-14-gabia-uma-coexist-pwx-li2s-bmeas-650k` (10-16 세 런이 끝나 소멸) · 한 번짜리 `D-2026-10-19-gabia-nd-elf-coexist-or-pause-li3nd` (그 한 번이 끝남) · 예외 (8) `D-2026-12-01-gabia-uma-coexist-bsite-wad-u` (B 자리 2 단계 `bsite_s2` 가 12-24 11:38 에 끝나 소멸 · `CLAUDE.md` 에는 적힌 적이 없다). 비준 지문이 상태 이력까지 덮어서 원장은 고치지 않는다 — **`active` 라고 살아 있는 것이 아니다. 정해 둔 끝을 본다.**

- ✅ **2026-10-01 탄성 strain_23_m 을 EXIT 로 약 1 시간 세웠다가 재개했다** (`D-2026-10-01-gabia-elastic-pause-wad-uma` · 사용자 *"23_m 을 잠깐 stop했다가 하자"* · 이번 한 번으로 끝남):
  02:27 러너 bash 만 STOP (T) → 감시 `stop23m.sh` 가 BFGS 스텝 끝에서 EXIT → 그동안 W_ad SE 쌍 UMA 8+8 (≈ 49 분 · li2s MD 옆 · 시작 문턱 12,000 · 감시 45,500 발동 0) →
  03:28 얼린 러너 `kill -9` → 새 러너 tmux `el_mc2x_1001` (`stopped` + .bfgs → restart · 새 출력에 *Atomic positions and unit cell read from directory* ·
  *initial density is read from file* · *Starting wfcs from file* 확인 · 첫 SCF 뒤 `number of bfgs steps = 20` — 19 에서 섰으니 이력 승계 ✓). 같은 정지가 다시 필요하면 **새 결정**을 받는다.
  ⚠ 새 출력의 `반복 N회` (watch) 는 **새 파일의 SCF 반복 수**라 이어서 도는지 알려 주지 않는다 — 위 세 줄과 첫 SCF 뒤 `number of bfgs steps` 로 가른다.
- ✅ **2026-10-14 예외 (7) — 2026-10-16 12:48:08 소멸** (gabia 몫 3 런 rc 0 · 각 9.2 h · 가드 발동 0 · 피크 합계 39,351 MiB · 우리 MD 최대 2,096 MiB · 기록 `lpscl_glass_bmeas_650k_runlog_2026_10_14.json` `✅_완주_gabia_2026_10_16`) ⇒ **지금 살아 있는 공존 예외 0 건** · 새 공존은 새 결정 (A 650 K 포함). 아래는 그 예외의 기록이다 (`D-2026-10-14-gabia-uma-coexist-pwx-li2s-bmeas-650k` · 사용자 10-14 *"(나) 카드 하나 더 … 한번 해봐"* → AskUserQuestion '지금 시작 (잠정)' 비준): li2s **B 측정 가능 조건 카드 (잠정) 의 B 650 K · 400 ps gabia 몫 3 런만** (seed2·4·5 · `--seed` 2000 + 시드 · 한 번에 하나) · 곁의 GPU pw.x = Li₃Nd r2 → 그 뒤 재개되는 탄성 · 가드는 예외 (6) 과 같다 · 러너 `tools/ionic/glass_main_queue_gabia.sh` `PRESET=bmeas650` (카드 결정은 **proposed** — `CARD_STATE_OK 'active proposed'` 로 '잠정 실행' 줄을 찍고 돈다 · 예외 결정은 늘 active 여야 한다). 3 런이 끝나면 소멸 · ② 단계 A 650 K · 다른 UMA 런 · 다른 GPU pw.x 잡 · kgy 몫으로 넘어가지 않는다 (A 650 K 는 새 결정). kgy 몫 (seed1·3) 은 공존 예외 대상이 아니다 (`run_600k_kgy.sh` `PRESET=bmeas650` · cascade v7 · Nd 어닐 옆).
- ✅ **2026-10-13 예외 (6) — 2026-10-14 19:47:20 소멸** (gabia 몫 3 런 rc 0 · 가드 발동 0 · 피크 합계 39,351 MiB · 기록 `lpscl_glass_control_li3ps4_runlog_2026_10_05.json` `✅_완주_600K_2026_10_14`) → 10-14 예외 (7) 이 대체 (원장 superseded · 승인 내용 그대로 지문만 다시 냄). 아래는 그 예외의 기록이다 (`D-2026-10-13-gabia-uma-coexist-pwx-li2s-control-600k` · 사용자 10-13 *"저번처럼 gabia, kgy에서 나눠 돌리자"* → AskUserQuestion 비준): li2s **대조 계 B 600 K · 400 ps 의 gabia 몫 3 런만** (seed2·4·5 · 카드 §1b 시드–기계 대응 · 한 번에 하나) · 곁의 GPU pw.x = **Li₃Nd r2** (37.2 GB) → 그 뒤 재개되는 탄성 · 가드는 예외 (5) 와 같다 + **pw.x 작업방 둘 감시** (`PWX_WATCH` = `sei_control/li3nd_mp-976264_p333_r2` · `elastic_modelc_2x` · 하나라도 *.out 이 없으면 시작 거부 14) + `nvidia-smi pmon` 점유 표본 · 러너 `tools/ionic/glass_main_queue_gabia.sh` `SYSTEM=B` (`EXCEPTION_ID`·`CARD_DECISION` 기본값 = 이 예외·카드). 3 런이 끝나면 소멸 · 다른 UMA 런·다른 GPU pw.x 잡 (r1·r3)·kgy 몫으로 넘어가지 않는다. kgy 몫 (seed1·3) 은 공존 예외 대상이 아니다 — 사용자 10-13 *"지금 cascade 옆에서"* (`db/inputs/lpscl_glass_control_li3ps4_2026_10_05/run_600k_kgy.sh`).
- 소멸한 예외 (5) (`D-2026-10-05-gabia-uma-coexist-elastic-li2s-control` · li2s 대조 B 담금질 gabia 몫 3 시드 · 탄성 옆 · pmon 점유 표본): **10-11 19:39:47 소멸** (3 시드 rc 0 · 가드 발동 0) → 10-13 예외 (6) 이 대체 (원장 superseded · 승인 내용 그대로 지문만 다시 냄). 바로 아래 '1건' 줄은 옛 (4) 기록이다.
- ⚠ **지금 살아 있는 예외는 1건 — 범위가 좁다** (`D-2026-09-30-gabia-uma-coexist-elastic-li2s-v2` · 사용자 09-30 *"옛 예외와 같은 조건"*):
  li2s 유리 MD **v2 카드(잠정) 첫 묶음의 gabia 몫 5 런만** (600 K seed2·4·5 · 400 ps · 550 K seed1·3 · 800 ps · `--seed` 1000 + 시드) ·
  조건·가드·러너는 아래 옛 예외(3)와 **같다** (러너 `EXCEPTION_ID` 기본값 = v2). 5 런이 끝나거나 탄성이 끝나면 소멸한다. ⏩ **10-03 16:56:59 소멸** (gabia 몫 5 런 끝 · 가드 발동 0) ⇒ **지금 살아 있는 공존 예외 0 건** — 원장 어휘에 '소멸' 이 없고 비준 다이제스트가 status_history 까지 덮어서 결정 항목은 **안 건드렸다** (`decision_state` active 로 남지만 효력 없음 · 소멸 기록 = `lpscl_smallcell_glass_md_v2_runlog_2026_10_01.json` `✅_완주_2026_10_03`). 새 공존은 새 결정.
  옛 예외(3)는 **2026-09-30 14:47:57 소멸**했고 (gabia 몫 4 런 끝 · 피크 GPU 합계 43,391 MiB) 새 예외가 명시적으로 **대체·재봉인**했다 —
  옛 ID 로는 러너가 결정 검사에서 멈춘다. 아래는 옛 예외(3)의 기록이다
  (`D-2026-09-29-gabia-uma-coexist-elastic-li2s-main` · 1저자 09-29 *"직렬로 하나씩"*):
  li2s 본 런 **gabia 몫 4 런만**(465 K seed5 · 550 K seed3·4·5) 탄성 modelc_2x (GPU pw.x) 옆에서 **한 번에 하나씩** ·
  (⚠ 09-29 원문 '나머지 8 런 · 550 K seed1–5' 는 셈 오류 — 550 K seed1 = 파일럿 P-2 겸용 · 실제 남은 본 런 7 · seed1·2 세 런은 1저자 09-29 저녁 결정으로 **kgy** ·
  기록 `lpscl_smallcell_glass_md_amendment_ch_2026_09_28.json` `✅_본런_2차_배치_kgy_2026_09_29`) ·
  러너 `tools/ionic/glass_main_queue_gabia.sh` 가 건다: GPU 합계 > **46,000** · 우리 MD > **3,500 MiB**(300 s 뒤) · host < 8,192 MiB ·
  탄성 최신 .out 에 새 GPU 메모리 오류 → **우리 MD 만** kill 하고 예외를 닫는다 (큐 정지). 시작은 합계 ≤ 42,500 일 때만.
  ⛔ 다른 UMA 런·다른 GPU pw.x 잡·둘 이상 동시로 **넘어가지 않는다**. gabia 몫 4 런이 끝나거나 탄성이 끝나면 소멸한다 (남은 범위는 쓰이지 않는다).
  ⚠ **탄성 쪽 과학 조건은 09-11 에 이미 조건부다** (`D-2026-09-11-elastic-conv-threshold` 2차 개정 · ratified): 공존 허용 ·
  대신 탄성 잡이 하나라도 OOM·비정상 종료면 **modelc_2x 를 처음부터**. 2026-09-28 에 내가 이 개정을 못 보고 사전등록 원문만 보고
  *'공존하면 탄성 결과가 무효'* 라고 말했다 — **사전등록을 인용할 땐 `amendment` 파일까지 본다.**
  (09-11 개정의 '중단' 은 경합으로 인한 비정상 종료다 — 09-27 23_p 의 EXIT 통제 정지 + BFGS 이력 승계는 해당 안 됨 · 1저자 09-29)
- 소멸한 예외: `D-2026-09-28-gabia-uma-coexist-v4-li2s465` (V4 ↔ 465 K seed3·4 · 3,500 MiB) 는 **쓰이지 않고** 소멸했다 —
  V4 러너 START_MAX 2048 때문에 대기 모드로 떴고, V4 가 끝난 6 초 뒤 단독으로 발사됐다 (09-28 20:36).
- 옛 예외: 2026-09-23 에 준 예외 1건(SE|SE 대조 DFT 5잡 · `D-2026-09-23-gabia-gpu-exception-sese`)은
  **실행 전에 철회했고 쓰인 적이 없다** (1저자 · 같은 날). 6층 슬랩의 CPU 추정치가 50–56 GB 로 48 GB 를 넘었다
  (GPU OOM 실측이 아니다). 4층 SE|SE · CP2K · 다른 GPU pw.x 잡에 **자동으로 넘어가지 않는다** — 필요하면 새 결정을 받는다.
  러너 `tools/wad/run_sese_gpu.sh` 는 `ALLOW_UMA_COEXIST=1` 을 줘도, 원장에서 **active** 인 결정 ID 가 아니면
  시작하지 않는다 (⑧ 게이트 · 철회된 이 ID 가 기본값이라 그대로 켜면 막힌다).

## 옮기면서 고친 한 줄의 원문

`machine-gabia.md` 의 VRAM 실측에서 "단 위 예외 1건만" 을 뺐다 (가리키던 예외가 끝났고, 옮긴 자리에는 '위' 도 없다). 원문:

  ⇒ 탄성 + UMA = 42.5/49 GB 로 **들어는 가지만** 여유 6.5 GB 다. 47/48 사례의 재현이라 **안 한다** — 단 위 예외 1건만 (09-30 옛 (3) 소멸 → (4) v2 5 런)
