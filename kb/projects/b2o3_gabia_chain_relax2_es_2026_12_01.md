---
title: b2o3 B·O 배치 — gabia 사슬 하나 (2 번 후보 이완 셋 → 12a/12b 셋) · 도구 · 붙여넣기 블록 (결과 전)
date: 2026-12-01
updated: 2026-12-28
tags: [b2o3, bo-placement, gabia, tmux-chain, relax2, stage12, band-gap, dos, results-before]
status: ✅ 끝 (2026-12-28) — 2 번 후보 이완 판정 = 카드 개정 6 의 (a) · 전자구조 판독도 올라와 읽었다 (런로그 `12단계_띠틈_DOS_판독_2026_12_28`) · 이 문서의 줄은 이제 붙이지 않는다
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: multi-source-primary
---

# b2o3 B·O 배치 — gabia 사슬 하나 (개정 6 → 개정 7 · 2026-12-01 · 결과 전)

트랙: b2o3 UMA-MD (B₂O₃ 계산 쪽 · 1저자 = 사용자). 카드 `db/properties/b2o3_bo_placement_estimand_2026_11_09.json`.
비준된 두 단계를 gabia 에서 **tmux 사슬 하나**로 잇는다 — B 자리 2 단계 (tmux `bsite_s2`) 가 끝나고 GPU compute 프로세스가 0 이 되면 스스로 시작한다.
이 문서를 쓸 때 2 번 후보 이완 · 12 단계 결과는 **0 건**이다. 드라이버 · 블록에는 에너지 · 압력 · 띠틈을 읽어 찍는 경로가 없다
(대조 잡은 이미 본 9 단계 판정을 다시 내서 **같은지만** 본다 · 값은 안 찍는다).

> ✅ **2026-12-28**: 원본과 전자구조 판독이 다 올라왔다 ((h) 는 12-28 01:53 에 끝났다). 아래 (a)–(h) 는 기록이다. 값 · 허용 문장은 런로그 `db/properties/b2o3_bo_placement_stage1_runlog_2026_11_09.json` 의 `12단계_띠틈_DOS_판독_2026_12_28 (개정 7 · 원자료 회수)` 에, 그림은 `docs/figures/standard_dos/b2o3_bo_placement_dos_pdos.png` 에 있다.

## 0. 지금 붙여넣는 것 · 나중에 오는 것

| 언제 | 블록 | 하는 일 |
|---|---|---|
| **지금** (이 커밋이 `origin claude/friendly-meitner-lldvar` 에 올라간 뒤) | (a) | gabia worktree `/data/work/wt_b2o3_chain` · 지문 10 · selftest 다섯 · 대조 잡 (gabia 9 단계 폴더) |
| **지금** | (b) | 2 번 후보 입력 셋 만들기 (`$R/s9_relax2`) · 입력 sha256 = 저장소 회수본으로 만든 값 · 실행기 DRY_RUN · 12 단계 입력을 임시 폴더에 미리 만들어 보고 지우기 · 바이너리 · 디스크 |
| **지금** | (c) | 드라이버를 판 고정 사본으로 · DRY_RUN · tmux `b2o3_chain` 걸기 (중복 가드) |
| 아무 때나 | (d) | `watch -n 30` 진행 신호만 (값 없음) |
| **나중** — 2 번 후보 셋이 끝난 뒤 (사슬 로그 `✓ rx_Ffree_cfg0017 완료`) | (e) | 2 번 후보 판독 (`relax2 read` → (a)–(d)) — 12 단계가 도는 중에 붙여넣어도 된다 (CPU 파이썬) |
| **나중** — 사슬이 끝난 뒤 (`DONE`) | (f) | 12 단계 판독 (`es read` → 띠틈 · DOS/PDOS CSV) · 회수 블록은 그 뒤에 따로 |

블록 (e) (f) 는 **지금 붙여넣지 않는다** — 판독은 결과를 보는 일이라 잡이 끝난 뒤에 한다.

## 1. 비준 상태

| 항목 | 상태 | 근거 |
|---|---|---|
| 개정 6 — 2 번 후보 이온 이완 셋 · 가족 값 = 두 후보 중 낮은 것 · 판독 규칙 (a)–(d) · 2³ B 조합 | **active** (11-23 · 결과 전) | 결정 `D-2026-11-23-b2o3-bo-placement-amend6-relax2` · 카드 `개정_6_9단계_2번후보_이완_2026_11_23` |
| 개정 7 — 12a/12b 운영값 · 도구 지문 · 멈춤 규칙 · DFT 합계 상한 **230 GPU-h** · 기계 gabia (원래 순서) | **active** (12-01 · 결과 전) | 결정 `D-2026-12-01-b2o3-bo-placement-amend7-es` · 카드 `개정_7_12a_12b_운영값_2026_12_01` |
| 11b 이어 돌리기 | 없음 — 11b 는 150 h 상한 안에서 끝났다 (11-28 23:26) | 런로그 `db/properties/b2o3_bo_placement_stage1_runlog_2026_11_09.json` `11b_끝_2026_11_29` |
| gabia GPU | B 자리 2 단계 r1 (≈ 36 GB) · 셋 끝 어림 12-09 – 12-18 · W_ad UMA 공존 예외는 **B 자리 옆만** (이 사슬에는 없다) | `db/properties/b2o3_site_dft_runlog_2026_11_23.json` 마지막 키 · 결정 `D-2026-12-01-gabia-uma-coexist-bsite-wad-u` |

kgy 검토 문서 `kb/projects/b2o3_bo_stage12_kgy_2026_12_01.md` 는 기록으로만 둔다 (운영값 근거 · 디스크 어림 · 파동함수 지우기만 빌려 왔다 · kgy 블록은 쓰지 않는다).

## 2. 사슬이 하는 일 (순서)

`tools/doping/run_b2o3_relax2_es_chain.sh` (tmux `b2o3_chain` · 판 고정 사본 `$CH/driver_<sha16>.sh` 를 돌린다 · `CH=/data/work/runs/b2o3_bo_2026_11_09/chain_b2o3`):

1. **기다림** — tmux `bsite_s2` 가 없고 `nvidia-smi --query-compute-apps` 가 프로세스 0 일 때까지 (조회 실패 = 기다림 · fail-closed).
   600 초마다 보고, 상태가 바뀔 때만 (+ 6 시간마다) `chain.log` 에 시각 · 상태 한 줄. **잡마다 다시** 본다 (W_ad UMA 잡이 남아 있으면 그것도 기다린다).
2. **2 번 후보 이완 셋** (개정 6 · 카드 순서) — `rx_FP_cfg0019` → `rx_FB_cfg0015` → `rx_Ffree_cfg0017`.
   슬롯마다 `GPU_EXCLUSIVE=1 MIN_FREE_MIB=45000 bash run_force_check_scf.sh $X/<슬롯>/relax` (9 단계와 같은 실행기 · 같은 문턱 · 기본 잠금).
   끝나면 `b2o3_bo_dft_relax2.py check --job` (판 고정 이완 출력 검사) 가 0 이어야 다음으로 간다.
3. **12 단계 prepare** — 개정 7 결정 active 확인 → `b2o3_bo_dft_es.py prepare --stage9 $R/s9_v6 --pseudo_dir /data/work/pseudo --out_dir $R/s12_es` → `check`.
4. **12a/12b 셋** — `es_FB_cfg0040` → `es_FP_cfg0015` → `es_Ffree_cfg0039` (계획 순서 · 9 단계 대표 이완 구조 그대로).
   잡마다 `es check` → `QE_FROM_LDD=1 PW=QE=/data/apps/qe-7.4.1-gpu/bin/pw.x DOSX=…/dos.x PROJ=…/projwfc.x SEI_MIN_FREE_MIB=45000 WORK=$R/s12_es/es bash run_sei_dft.sh <잡>`
   (01_NONE · 04_NONE 표지 → 02 SCF → 03 nscf → extract_gap → 05 dos.x → 06 projwfc.x). 끝나면 그 잡의 파동함수 (`tmp/<잡>.save/wfc*.dat` · `tmp/<잡>.wfc*`) 만 지운다 (밀도 · xml · 출력은 둔다).
5. **DONE** — `$CH/DONE`. 판독은 하지 않는다 (블록 e · f).

멈춤 규칙 (결과 전 · 카드 · 결정 · 사용자 지시 그대로) — 멈추면 `$CH/STOP` (이유 · 할 일) 을 쓰고 다음 잡을 안 띄운다:

| 상황 | 드라이버 |
|---|---|
| 이완 출력이 판 고정 검사에 걸림 (미수렴 · 메모리 부족 · 끊김 포함) | 멈춤 — 자동 재시도 없음 (카드에 규칙이 없다) · 출력은 그대로 · 다시 걸어도 그 잡을 덮어 돌리지 않는다 |
| 12 — GPU 메모리 부족으로 죽음 (출력의 out of memory · cudaErrorMemoryAllocation · ALLOC_FAILED) | 그 잡을 **한 번** 같은 설정으로 다시 (죽은 출력 `<단계>.out.oom1` 보존 · 표지 `.oom_retry_used`) · 또 죽으면 멈춤 (개정 7) |
| 12 — 02 SCF 가 200 반복 안에 수렴 안 함 | 03 이 돌기 전에 실행기를 세우고 멈춤 (smearing · 믹싱을 바꾸지 않는다 · 사용자 결정 · 개정 7) |
| 12 — 그 밖의 실패 · gap.json · pdos 없음 | 멈춤 |
| 비용 — 누계 + 다음 잡 어림 > 230 GPU-h | 그 잡을 띄우기 전에 멈춤 (개정 7: 넘으면 멈추고 다시 묻는다) |
| 실행기가 pw.x 를 안 띄우고 오류로 끝남 · 계속 물러남 (6 번) · 지문 · 결정 · 디스크 (이완 10 GB · 12 60 GB) | 멈춤 |
| 드라이버가 죽은 사이 남은 고아 QE 프로세스 (잡 폴더가 작업 폴더) | 실패로 읽지 않고 끝나기를 기다린 뒤 다시 본다 · 원장은 그 뒤 센다 |
| 사용자가 `touch $CH/STOP` | 도는 잡은 안 죽이고 그 잡 뒤 (또는 대기 중 다음 확인) 멈춤 |

비용 원장 `$CH/gpu_ledger.tsv` — 잡마다 벽시계 (GPU 한 장 = GPU-h) · 바탕 = 9 단계 실제 100.72 GPU-h (183 + 147 + 5713 분 · 카드 개정 6 `비용`) ·
어림은 이완 49 h (카드 '잡당 15–49 h' 위 끝 · 9 단계 대표 이완 실측 15.4–48.6 h) · 12 10 h (카드 '12 어림 ≤ 30' ÷ 3).
첫 이완 앞 100.72 + 49 = 149.7 ≤ 230 · 그 뒤로는 실제 시간으로 다시 센다 (앞 두 이완이 합 80.3 h 를 넘으면 셋째 앞에서 멈춘다).
도는 잡이 어림보다 길어도 죽이지 않는다 (다음 잡 앞에서 원장으로 멈춘다). 끊긴 잡 (드라이버가 죽은 사이) 은 출력의 마지막 쓰기까지 센다.

값 규율 — 드라이버 · `chain.log` · `state.txt` 에는 시각 · 상태 · 잡 이름 · GPU-h · 디스크만 쓴다. 실행기 로그 `$X/relax_runner.log` · `$E/es_runner.log` 는
실행기가 쓰는 그대로라 실패 꼬리 · 12 의 띠틈 결산 줄 (extract_gap · run_sei_dft.sh 결산) 이 있을 수 있다 — **판독 전에는 열지 않는다** (감시 블록도 안 띄운다).
도구 기록 `$CH/tools.log` 는 relax2 check (숫자 가림) · es prepare/check 출력이고, STOP 파일은 그 꼬리를 숫자를 가려서 싣는다.

## 3. 도구 · 지문 (이 커밋)

| 파일 | sha256 | 무엇 |
|---|---|---|
| `tools/doping/b2o3_bo_dft_relax2.py` (새) | `697d1c01918cc5b1d00d7a4c02abfa8a14784104e3c9722648166ff06fe96657` | prepare · check · control · read · `--selftest` — 판 고정 9 단계 모듈을 import 때 sha256 대조로 불러 쓴다 (`_expected_relax` · `read_stage_outputs` · `out_problems` · `parse_pw_in` · `_commit` · 판독기 `eos_robust` · `eos_correction` · `end_motif`) |
| `tools/doping/run_b2o3_relax2_es_chain.sh` (새) | `c7a50715a0f1a21ba3abcdefbd539255e9b26e41500239bcfd725570c5c5a2a2` | 사슬 드라이버 · `--selftest` · DRY_RUN |
| `tools/doping/b2o3_bo_dft.py` (판 고정 · 안 고침) | `0c3b7f51dbebff7ab9b818e165f0a4cf36a627a93efc878d2db04ff69b08cd0b` | 카드 개정 5 v6 |
| `tools/doping/b2o3_bo_readout.py` (판 고정) | `872d91f7508ad21c3d67f373bee228bd894994b731a77f69525818db3a8967cf` | eos_robust (9 단계 판정이 쓴 판) |
| `tools/doping/run_force_check_scf.sh` (판 고정) | `e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9` | 이완 실행기 (9 단계 그대로) |
| `tools/doping/b2o3_bo_dft_es.py` (판 고정) | `dfdb6e44708da203730629afae5521b4da1a7d87072744ce4d07b511669194f4` | 12a/12b 도구 (개정 7) |
| `tools/sei/run_sei_dft.sh` (판 고정) | `b99c38808f0d7ffcccd840f45b5e5aa0a708972ffa319ac4e2fdb7cd84979750` | 12 실행기 (개정 7) |
| `tools/sei/extract_gap.py` (판 고정) | `30d0933be7b29c51cbf29d7baa9d2c61efd233466c6df23e0a72f48d2ef30431` | 띠틈 판독 (개정 7) |
| `tools/sei/qe_env.sh` (안 고침) | `fa88469a8889af257316a756af887bf2e56fd3f8b850d98cb2a45ffee12e0b2c` | run_sei_dft.sh 가 source — 카드 지문 목록에는 없지만 드라이버가 같이 본다 |

2 번 후보 도구의 결속 — 판독 규칙은 카드 원문 (개정 6) 을 digest `07b532a3…` 로 묶는다 (바뀌면 멈춘다) ·
9 단계 사슬 4 파일을 **박은 sha256** 으로 (relax_verdict `ede4ba08…` · kprobe `fad48783…` · sp `77e38226…` · dft_plan `5224375f…` — 11-22 회수 대조 34/34 와 같은 값) ·
고리 · 만든 도구 · 탐침 발동 안 함 · EOS 생략 판정 · 결정 active · PP = 9 단계 계획 기록 · 2 번 후보 = 가족마다 대표가 아닌 단일점 (카드 대상 · i = 2) ·
기준 셀 기록 = 탐침 판정 · 셀 줄 = 9 단계 이완 입력과 바이트까지 같음 · 슬롯 `q1_FP · q2_FB · q3_Ffree` (실행기를 슬롯마다 불러 카드 순서를 지킨다 —
한 폴더에 셋을 두면 실행기가 이름 순 FB → FP → Ffree 로 돈다).

## 4. 시험 (이 세션 · 결과 0 건)

- **대조 잡 (저장소 회수본 `db/raw/b2o3_bo_stage9_dft_2026_11_20/`)**: `control` 이 9 단계 대표 이완 판정 `relax_verdict.json` (ede4ba08) 을 같은 판독 경로로 다시 내서
  **키 13 개 모두 같다** (rows · eos_input · eos 의 B 조합 8 · corrected_gap_range · relaxed 기록 · 판정 문장 · 전자구조 대상 · 기준 셀 · prev …) · relaxed xyz 바이트 같음 ·
  robust2 (2 번 후보 판독의 2³ 조합) = 판 고정 eos_robust. 다시 안 낸 것: stage10 (8 단계 기록 필요 — 파일 sha256 고정으로만) · 도구 경로. 값은 찍지 않았다.
- **입력 재현**: 저장소 회수본 + 8 단계 구조 (`db/raw/b2o3_bo_stage1_2026_11_13/s8_anneal/`) 로 판 고정 `_expected_relax` 를 돌리니 9 단계 이완 입력 셋이 gabia 것과
  **바이트까지 같다** (3/3 · 탐침 판정 기록 · 디스크 둘 다) → 같은 판으로 만든 2 번 후보 입력 sha256 (블록 b ③ 이 대조):
  `rx_FP_cfg0019` `27d3db46aa666c1d15c191fefec3e104396a16189d73f8ac93480f8e349496fb` ·
  `rx_FB_cfg0015` `ba4bde9ac7c4c9724e31dc380726ffd1ed7eecc9cd67998f908fac5c13eff578` ·
  `rx_Ffree_cfg0017` `f215a37cbc471d9e85d575139b9819929858f6e53bde4eecd5935ba5cfdef7e7`.
- **2 번 후보 도구 selftest 80/80** — 가짜 9 단계는 판 고정 도구의 prepare → read_sp → read_kprobe → read_relax 가 쓴 것 (대조 잡이 순환 시험이 안 되게) ·
  양성 (a) · (b) · (c) · (d 압력) · (d 조합 갈림) · 가족 값 = 두 후보 중 낮은 것 · 결정론 · 음성 (사슬 지문 · 고리 셋 · 만든 도구 · 탐침 발동 · 계약 · EOS 보류 ·
  저장된 판정 8 곳을 바꿈 · relaxed xyz · 9 단계 출력 · 대표 바뀜 · 셀 기록 · 셀 줄 둘 · PP · host · 결정 · 카드 digest · 계획 7 곳 · 디스크 입력 · 누락 · 검사 실패 ·
  crystal 아님 · 1e308 · 덮어쓰기 · 숫자 가림 · 화면에 값 없음).
  **깨기 61/61 빨강** (검사 한 줄씩 끈 사본 · scratch 목록 · 커밋 안 함). 같은 검사가 둘이면 시험이 가르지 못해 겹친 셋은 뺐다
  (판정 덮어쓰기는 판 고정 `_commit` 하나 · 잡 이름 · 기준 순서는 앞 검사가 이미 묶는다).
- **드라이버 selftest 35/35** (가짜 nvidia-smi · tmux · 실행기 · 도구) — 사슬 전체 · 순서 · 원장 · 파동함수 지움 · 로그에 값 없음 · DONE · 건너뜀 · 기다림 (tmux · GPU) ·
  nvidia-smi · tmux 조회 실패 · 대기 중 STOP · 시작 때 STOP (이완이 끝난 판에서도 12 prepare 안 함) · 이완 실패 · STOP 꼬리 숫자 가림 · STOP 있으면 안 돎 · 실패 출력 안 덮음 · 비용 셋 · 끊긴 잡 원장 · 물러남 · 실행기 오류 ·
  OOM 한 번 다시 · OOM 두 번째 · SCF 미수렴 (도는 03 을 세움) · 다른 실패 · 12 물러남 · 결정 7 · 반쯤 폴더 · 디스크 · DRY_RUN 둘 · POLL_S 하한 · 잠금 · 지문 · 고아 pw.x.
  **깨기 30/30 빨강** (가드 한 줄씩 끈 사본 · scratch · 모두 실패한 시험으로 · 시간 초과 0).
- **끝-끝 (scratch · 가짜 QE)**: 진짜 드라이버 + 진짜 relax2 도구 + 진짜 es 도구 + 가짜 실행기 (판 고정 꼴 가짜 출력) — 이완 셋 (카드 순서) → es prepare · check →
  12 셋 → DONE → `relax2 read` · `es read` 둘 다 그 출력을 읽어 판정 파일을 냈다 (가짜 값 · 결과 아님) · 진짜 지문 확인 (FP_CHECK=1) 포함.

## 5. 붙여넣기 블록 (gabia · 사용자가 붙여넣는다)

⚠ 블록은 이 커밋이 `origin claude/friendly-meitner-lldvar` 에 올라간 뒤에만 돈다 ((a) ② 가 지문을 대조한다 — 다르면 멈춘다). 인증을 묻는 줄 (push) 은 없다.

### (a) 지금 — worktree · 지문 · selftest · 대조 잡 (계산 없음 · ≈ 3 분)

```bash
B=claude/friendly-meitner-lldvar; MAIN=/data/work/repo; W=/data/work/wt_b2o3_chain; PY=/data/apps/miniforge3/envs/uma/bin/python; C=/data/work/runs/b2o3_bo_2026_11_09/s9_v6
( echo "== ① 소스 — worktree $W (origin $B · 있으면 그 worktree 에서 fetch · 없으면 메인에서 fetch 해서 만든다)" \
 && if [ -e $W ]; then git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD; else git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --detach $W FETCH_HEAD; fi && git -C $W log --oneline -1 \
 && echo "== ② 지문 10 (새 도구 둘 · 판 고정 일곱 · host 구조)" && ( cd $W && printf '%s\n' "697d1c01918cc5b1d00d7a4c02abfa8a14784104e3c9722648166ff06fe96657  tools/doping/b2o3_bo_dft_relax2.py" \
      "c7a50715a0f1a21ba3abcdefbd539255e9b26e41500239bcfd725570c5c5a2a2  tools/doping/run_b2o3_relax2_es_chain.sh" \
      "0c3b7f51dbebff7ab9b818e165f0a4cf36a627a93efc878d2db04ff69b08cd0b  tools/doping/b2o3_bo_dft.py" \
      "872d91f7508ad21c3d67f373bee228bd894994b731a77f69525818db3a8967cf  tools/doping/b2o3_bo_readout.py" \
      "e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh" \
      "dfdb6e44708da203730629afae5521b4da1a7d87072744ce4d07b511669194f4  tools/doping/b2o3_bo_dft_es.py" \
      "b99c38808f0d7ffcccd840f45b5e5aa0a708972ffa319ac4e2fdb7cd84979750  tools/sei/run_sei_dft.sh" \
      "30d0933be7b29c51cbf29d7baa9d2c61efd233466c6df23e0a72f48d2ef30431  tools/sei/extract_gap.py" \
      "fa88469a8889af257316a756af887bf2e56fd3f8b850d98cb2a45ffee12e0b2c  tools/sei/qe_env.sh" \
      "dc0f8c0c12df6ef6a034e78a9b489b09fd8d472b01f1d9b02e8c860f6410a1e6  db/structures/modelc_V0_k663.xyz" | sha256sum -c - ) \
 && echo "== ③ selftest 다섯 (검사용 CPU 파이썬 · bash · QE 아님 · 가짜 출력 · GPU 안 씀 · ≈ 2 분)" \
 && $PY $W/tools/doping/b2o3_bo_dft_relax2.py --selftest 2>&1 | tail -1 | tee /dev/stderr | grep -q "80/80 PASS" \
 && bash $W/tools/doping/run_b2o3_relax2_es_chain.sh --selftest 2>&1 | tail -1 | tee /dev/stderr | grep -q " 0 실패" \
 && $PY $W/tools/doping/b2o3_bo_dft_es.py --selftest 2>&1 | tail -1 | tee /dev/stderr | grep -q "45/45 PASS" \
 && bash $W/tools/doping/run_force_check_scf.sh --selftest 2>&1 | tail -1 | tee /dev/stderr | grep -q " 0 실패" \
 && bash $W/tools/sei/run_sei_dft.sh --selftest 2>&1 | tail -1 | tee /dev/stderr | grep -q "selftest PASS" \
 && echo "== ④ 대조 잡 — gabia 9 단계 폴더에서 대표 이완 판정을 같은 판독 경로로 다시 낸다 (검사용 CPU 파이썬 · 값은 안 찍는다)" \
 && $PY $W/tools/doping/b2o3_bo_dft_relax2.py control --stage9 $C \
 && echo "✅ (a) 끝 — 다음 (b)" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

읽는 법: ② FAILED = 이 커밋이 아직 origin 에 없거나 worktree 가 다른 판 (push 뒤 다시) · ④ 는 `대조 잡 같음 … 키 13 개 같음` 한 줄 (gabia 의 9 단계 폴더가 회수 때와 같다는 뜻).

### (b) 지금 — 2 번 후보 입력 셋 · sha256 대조 · DRY_RUN · 12 단계 입력 미리 보기 (계산 없음)

```bash
W=/data/work/wt_b2o3_chain; PY=/data/apps/miniforge3/envs/uma/bin/python; R=/data/work/runs/b2o3_bo_2026_11_09; C=$R/s9_v6; X=$R/s9_relax2; H=$W/db/structures/modelc_V0_k663.xyz; BIN=/data/apps/qe-7.4.1-gpu/bin
( echo "== ① 자리 — $X 아직 없음 (prepare 는 덮지 않는다)" && { [ ! -e $X ] || { echo "⛔ $X 가 이미 있다 — 다시 붙여넣는 거면 ① ② 를 빼고 ③ 부터"; false; }; } \
 && echo "== ② 2 번 후보 입력 만들기 (prepare — 검사용 CPU 파이썬 · QE 아님 · 사슬 지문 · 결정 · PP · 대조 잡 · 판 고정 _expected_relax)" \
 && $PY $W/tools/doping/b2o3_bo_dft_relax2.py prepare --stage9 $C --host $H --out_dir $X \
 && echo "== ③ 입력 sha256 = 저장소 회수본으로 만든 값 · 계획 다시 결속" \
 && ( cd $X && printf '%s\n' "27d3db46aa666c1d15c191fefec3e104396a16189d73f8ac93480f8e349496fb  q1_FP/relax/rx_FP_cfg0019/scf.in" \
      "ba4bde9ac7c4c9724e31dc380726ffd1ed7eecc9cd67998f908fac5c13eff578  q2_FB/relax/rx_FB_cfg0015/scf.in" \
      "f215a37cbc471d9e85d575139b9819929858f6e53bde4eecd5935ba5cfdef7e7  q3_Ffree/relax/rx_Ffree_cfg0017/scf.in" | sha256sum -c - ) \
 && $PY $W/tools/doping/b2o3_bo_dft_relax2.py check --plan $X/relax2_plan.json \
 && echo "== ④ 이완 실행기 점검만 (DRY_RUN · 계산 안 함 · 잠금 파일은 따로 — B 자리 실행기의 잠금과 안 겹치게)" \
 && ok=1 && for s in q1_FP q2_FB q3_Ffree; do DO=$(LOCK=/tmp/b2o3_relax2_dry.lock DRY_RUN=1 bash $W/tools/doping/run_force_check_scf.sh $X/$s/relax 2>&1); printf '%s\n' "$DO" | tail -3 | cut -c1-200 | sed "s/^/  [$s] /"; printf '%s' "$DO" | grep -q "DRY_RUN — 계산은 하지 않았다" || ok=0; done && [ $ok = 1 ] \
 && echo "== ⑤ 12 단계 입력 미리 만들기 (임시 폴더 · 검사용 CPU 파이썬 · QE 아님 · 바로 지운다 — 사슬이 나중에 같은 것을 $R/s12_es 에 만든다)" \
 && T=$(mktemp -d /tmp/b2o3_es_dry.XXXX) && $PY $W/tools/doping/b2o3_bo_dft_es.py prepare --stage9 $C --pseudo_dir /data/work/pseudo --out_dir $T/es \
 && $PY $W/tools/doping/b2o3_bo_dft_es.py check --plan $T/es/es_plan.json && rm -rf $T \
 && echo "== ⑥ 12 단계 바이너리 (GPU bin · 실행 파일 · ldd) · 디스크 (12 는 잡마다 ≥ 60 GB 를 본다)" \
 && [ -x $BIN/pw.x ] && [ -x $BIN/dos.x ] && [ -x $BIN/projwfc.x ] && ls -l $BIN/pw.x $BIN/dos.x $BIN/projwfc.x | awk '{print "  "$(NF-2)" "$(NF-1)" "$NF}' \
 && { ! ldd $BIN/pw.x | grep -q "not found"; } && ldd $BIN/pw.x | grep -E "libmpi\.so" | sed 's/^/  /' && df -h $R | tail -1 | sed 's/^/  /' \
 && echo "✅ (b) 끝 — 다음 (c)" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

읽는 법: ② 가 잡 셋 (`1 F_P q1_FP/relax/rx_FP_cfg0019/scf.in … ← sp_FP_2_cfg0019` · 2 F_B · 3 F_free) 과 계획 sha256 을 찍는다 ·
③ 셋 다 OK 여야 (FAILED = gabia 에서 만든 입력이 이 세션의 재현값과 다르다 — 사슬을 걸지 말고 알린다) ·
④ 셋 다 `pw.x=/data/apps/qe-7.4.1-gpu/bin/pw.x` · `rx_… 대기` · `DRY_RUN — 계산은 하지 않았다` ·
⑤ 는 `⚠ 운영값은 제안 (개정 7 비준 전) — GPU run 은 비준 뒤` 한 줄을 찍는다 — 판 고정 도구 (dfdb6e44) 에 남은 **옛 문구**다 (개정 7 이 12-01 에 이 판 그대로 비준했다 · 막는 줄이 아니다) ·
⑥ 의 디스크 여유가 60 GB 아래면 사슬이 12 단계 앞에서 멈춘다 (그 전에 자리를 만든다).

### (c) 지금 — 사슬 걸기 (tmux `b2o3_chain` · 중복 가드 · DRY_RUN 뒤)

```bash
W=/data/work/wt_b2o3_chain; R=/data/work/runs/b2o3_bo_2026_11_09; CH=$R/chain_b2o3
( echo "== ① 중복 가드 — tmux b2o3_chain 없음 · STOP · DONE 없음 · 드라이버 잠금 비어 있음" \
 && { ! tmux has-session -t b2o3_chain 2>/dev/null || { echo "⛔ tmux b2o3_chain 이 이미 있다"; false; }; } \
 && { [ ! -e $CH/STOP ] || { echo "⛔ $CH/STOP 이 있다 — 이유를 본 뒤 (cat $CH/STOP) 사용자 결정"; false; }; } \
 && { [ ! -e $CH/DONE ] || { echo "⛔ 이미 끝난 사슬 (DONE)"; false; }; } \
 && mkdir -p $CH && { flock -n $CH/.lock true || { echo "⛔ 드라이버 잠금이 잡혀 있다 (다른 드라이버가 돈다)"; false; }; } \
 && echo "== ② 드라이버 판 고정 — 이 판을 $CH 에 복사해 그것을 돌린다 (사슬이 도는 동안 worktree 를 바꿔도 도는 스크립트는 안 바뀐다)" \
 && S=$(sha256sum $W/tools/doping/run_b2o3_relax2_es_chain.sh | cut -c1-64) && test "$S" = "c7a50715a0f1a21ba3abcdefbd539255e9b26e41500239bcfd725570c5c5a2a2" \
 && cp $W/tools/doping/run_b2o3_relax2_es_chain.sh $CH/driver_${S:0:16}.sh && echo "  $CH/driver_${S:0:16}.sh" \
 && echo "== ③ 드라이버 점검만 (DRY_RUN — 지문 · 계획 · 잡 상태 · GPU · 디스크 · 원장 · 아무것도 안 돌린다)" \
 && { DO=$(DRY_RUN=1 W=$W bash $CH/driver_${S:0:16}.sh 2>&1); printf '%s\n' "$DO" | tail -12 | cut -c1-180 | sed 's/^/  /'; printf '%s' "$DO" | grep -q "(DRY_RUN) 끝"; } \
 && echo "== ④ 사슬 걸기 — tmux b2o3_chain (bsite_s2 가 끝나고 GPU compute 0 이 되면 스스로 시작 · 600 초마다 본다)" \
 && tmux new -d -s b2o3_chain "W=$W bash $CH/driver_${S:0:16}.sh; sleep 5" \
 && sleep 3 && tmux has-session -t b2o3_chain && tail -3 $CH/chain.log | cut -c1-180 \
 && echo "✅ 걸렸다 — 감시는 (d)" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

읽는 법: ③ 에 `(DRY_RUN) 지금 tmux bsite_s2 있음 — 사슬이면 여기서 기다린다` · `(DRY_RUN) rx_… 대기 — 띄우지 않는다` 셋 · `(DRY_RUN) 12 단계 prepare 는 이완 셋 뒤 사슬이 한다` ·
`(DRY_RUN) 끝` 이 보이면 정상 · ④ 의 마지막 줄은 `대기 — tmux bsite_s2 있음 (다음 rx_FP_cfg0019 · 600 초마다 본다)`.

### (d) 감시 — 진행 신호만 (값 없음 · 아무 때나)

```bash
watch -n 30 'R=/data/work/runs/b2o3_bo_2026_11_09; CH=$R/chain_b2o3; X=$R/s9_relax2; E=$R/s12_es; tmux has-session -t b2o3_chain 2>/dev/null && echo "(사슬 tmux 도는 중)" || echo "(사슬 tmux 없음)"; [ -e $CH/STOP ] && echo "STOP: $(sed -n 2p $CH/STOP | cut -c1-140)"; [ -e $CH/DONE ] && echo "DONE"; cut -c1-150 $CH/state.txt 2>/dev/null; tail -n 3 $CH/chain.log 2>/dev/null | cut -c1-150; for f in $X/q*/relax/*/scf.out; do [ -f $f ] && echo "$(basename $(dirname $f)) · BFGS 걸음 $(grep -ac "number of bfgs steps" $f) · SCF 반복 $(grep -ac "iteration #" $f) · $(grep -aq "bfgs converged" $f && echo 수렴 || echo 도는 중)"; done; for d in $E/es/es_*; do [ -d $d ] && { s=""; for x in 02_scf 03_nscf_gap 05_dos 06_projwfc; do [ -f $d/$x.out ] && { grep -aq "JOB DONE" $d/$x.out && s="$s $x 끝" || s="$s $x 도는 중"; }; done; echo "$(basename $d) ·${s:- 대기}"; }; done; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader; nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader; df -h $R | tail -1'
```

실행기 로그 (`relax_runner.log` · `es_runner.log`) 는 띄우지 않는다 — 실패 꼬리 · 띠틈 결산 줄이 있을 수 있다.

멈추는 법 — 부드럽게 (도는 잡은 끝까지 · 다음 잡 앞에서 멈춤): `touch /data/work/runs/b2o3_bo_2026_11_09/chain_b2o3/STOP` ·
바로 (우리 잡만 · 이름이 아니라 작업 폴더로): `tmux kill-session -t b2o3_chain; for x in $(pgrep -x pw.x; pgrep -x dos.x; pgrep -x projwfc.x); do case "$(readlink /proc/$x/cwd)" in /data/work/runs/b2o3_bo_2026_11_09/s9_relax2/*|/data/work/runs/b2o3_bo_2026_11_09/s12_es/*) kill $x && echo "세움 $x";; esac; done`
(바로 세운 잡의 출력은 끊긴 출력이라 다시 걸면 사슬이 그 잡 앞에서 멈춘다 — 그 잡을 어떻게 할지는 사용자 결정).

### (e) 나중 — 2 번 후보 판독 (셋이 끝난 뒤 · ⛔ 지금 붙여넣지 않는다)

```bash
W=/data/work/wt_b2o3_chain; PY=/data/apps/miniforge3/envs/uma/bin/python; X=/data/work/runs/b2o3_bo_2026_11_09/s9_relax2
( echo "== ① 셋 다 완료 (check --job 종료코드 0 · 숫자 가림)" && ok=1 && for j in rx_FP_cfg0019 rx_FB_cfg0015 rx_Ffree_cfg0017; do $PY $W/tools/doping/b2o3_bo_dft_relax2.py check --plan $X/relax2_plan.json --job $j | tail -1; [ "${PIPESTATUS[0]}" = 0 ] || ok=0; done && [ $ok = 1 ] \
 && echo "== ② read (검사용 CPU 파이썬 · QE 아님 · 대조 잡 → 가족 값 · 2³ 조합 → (a)–(d) → relax2_verdict.json · relaxed/*.xyz)" \
 && $PY $W/tools/doping/b2o3_bo_dft_relax2.py read --plan $X/relax2_plan.json \
 && ( cd $X && sha256sum relax2_plan.json relax2_verdict.json relaxed/*.xyz | cut -c1-16,65- ) \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

화면에는 판정 글자 · 최저 가족 · 깃발 · 지문만 나온다 — 차 · 압력 보정 범위 · 허용 문장은 `relax2_verdict.json` 에 있다 (판독 세션에서 연다).
(b) (c) 면 10 단계 · 11b · 12 결과 서술은 카드의 조건부 문장으로만 쓴다 (사슬이 12 를 먼저 돌려도 서술 규칙은 판독 뒤에 붙는다).

### (f) 나중 — 12a/12b 판독 (사슬 DONE 뒤 · ⛔ 지금 붙여넣지 않는다)

```bash
W=/data/work/wt_b2o3_chain; PY=/data/apps/miniforge3/envs/uma/bin/python; R=/data/work/runs/b2o3_bo_2026_11_09; E=$R/s12_es
( echo "== ① 사슬 DONE · tmux 없음" && [ -e $R/chain_b2o3/DONE ] && ! tmux has-session -t b2o3_chain 2>/dev/null \
 && echo "== ② read (검사용 CPU 파이썬 · QE 아님 · 계획 다시 결속 → 출력 검사 → es_gap.json · es_dos_pdos_origin.csv · es_verdict.json)" \
 && $PY $W/tools/doping/b2o3_bo_dft_es.py read --plan $E/es_plan.json --window -8 0 \
 && ( cd $E && sha256sum es_plan.json es_gap.json es_dos_pdos_origin.csv es_verdict.json | cut -c1-16,65- ) \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

### (g) 사슬이 끝난 뒤 한 줄 — 판독 둘 · 회수 · push (2026-12-27 · (e) 와 (f) 를 따로 붙일 필요가 없다)

판독은 검사용 CPU 파이썬이라 GPU 를 안 써요 (QE 아님). 값은 화면에 안 찍어요. 맨 끝에서 GitHub 아이디와 토큰을 물어요.

```bash
set +H; M=/data/work/repo; F=/data/work/b2o3_chain_finish.py; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/doping/b2o3_chain_finish.py > $F && echo "a120118fb64b94a2392eebdb6edbaa9e69bd10e4067e5aed66f5a91cf122eb60  $F" | sha256sum -c --quiet - && python3 -I $F || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (계산 결과는 그대로 있다)"
```

- 판독은 (e) (f) 와 같은 명령이다 (지문을 박은 도구 그대로). 이미 읽어 뒀으면 건너뛴다.
- 올리는 곳 = `db/raw/b2o3_bo_relax2_es_2026_12_27/`: 계획 · 판정 · 이완 구조 · 입력 · 출력 (1 MiB 넘으면 `.gz`) · 총 DOS · 원소마다 첫 원자의 PDOS · 사슬 기록. 원자마다의 PDOS 는 gabia 에 두고 개수와 지문만 적는다 → **gabia 의 `s12_es/es/<잡>` 폴더를 지우지 않는다**.
- 판독이 출력의 꼴 때문에 멈춰도 원본은 올린다 (이 도구들은 진짜 projwfc 출력을 처음 읽는다). 그때는 저장소에서 꼴을 보고 고친다.
- 다시 붙여도 안전하다 — 같은 내용이 이미 있으면 올리지 않고, 다른 내용이면 덮지 않는다.
- 시험: `python3 tools/doping/b2o3_chain_finish.py --selftest` 21/21 (Python 3.8 로도) · 검사를 하나씩 끈 스무 가지 모두 빨강.

### (h) 전자구조만 다시 읽어 올리는 한 줄 (2026-12-28 · 검사용 CPU 파이썬 · QE 아님 · 몇 분)

```bash
set +H; M=/data/work/repo; F=/data/work/b2o3_chain_finish.py; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/doping/b2o3_chain_finish.py > $F && echo "6b47828432d6ecd9651b0abf7e39e3b776689b955c5a4fb9e4cb36f33c7fa7d2  $F" | sha256sum -c --quiet - && python3 -I $F --es_only || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (계산 결과는 그대로 있다)"
```

**왜 한 번 더인가**
- (g) 에서 이완 셋은 읽혔고 원본도 다 올라왔다 (`db/raw/b2o3_bo_relax2_es_2026_12_27/`). 전자구조 판독만 셋 다 같은 검사에서 멈췄다.
- 멈춘 까닭은 계산이 아니라 **우리 검사의 식**이다. QE 7.4.1 은 띠를 푸는 문턱 (ethr) 을 10⁻¹³ 아래로 내리지 않는다 (소스 `PW/src/setup.f90`: `ethr = MAX(1.D-13, 0.1D0*MIN(1.D-2, tr2/nelec))`). 우리 식에는 그 바닥이 없어서 1.7 × 10⁻¹⁴ 를 기대했고, 세 출력은 모두 10⁻¹³ 을 찍었다.
- 고친 것은 그 식 하나와, 앞 판이 만든 계획을 이어 읽는 자리다. 띠틈을 읽는 법 · 창 · 판정은 그대로다. **값을 보기 전에** 고쳤다 (카드 `⏩_덧_2026_12_28_판독기_꼴`).
- 원소별 DOS 를 더하려면 원자마다의 PDOS 942 개가 필요한데 gabia 에만 있다. 그래서 gabia 에서 읽고 결과 셋만 올린다 → 이 줄이 끝날 때까지 **gabia 의 `s12_es/es` 를 지우지 않는다**.

**하는 일** — 고친 판독기와 딸린 파일 여섯을 저장소에서 임시 폴더로 꺼내 지문을 보고 → 읽고 → 새 폴더 `db/raw/b2o3_bo_es_read_2026_12_28/` 에 띠틈 기록 · 원소별 DOS 표 · 판정 파일 셋을 올린다. 사슬 · 원본 · 작업 폴더의 도구는 안 건드린다. 다시 붙여도 안전하다.

**시험** — 판독기 자체 시험 50/50 (한 줄씩 깨뜨린 여섯 가지 모두 빨강) · 이 도구 30/30 (열 가지 모두 빨강 · Python 3.8 로도) · 올라온 진짜 출력 셋에 새 검사를 걸어 걸리는 것 0 · 가짜 자료로 이 줄을 처음부터 끝까지.

**풀리지 않은 띠에 대해** — nscf 출력마다 k 점 30 개에서 "c_bands: 15 – 21 eigenvalues not converged" 가 찍힌다 (띠 388 개 가운데). 문턱이 10⁻¹³ Ry 로 아주 빡빡해서 여섯 번을 다시 풀어도 몇 띠가 남는다. SCF 와 겹치는 k 점 둘에서 점유 띠 298 개의 고유값은 0.0007 eV 안에서 같다. 빈 띠는 SCF 에 없어 이렇게 못 견준다 — Li₂S 다섯 셀에서 같은 줄이 나왔고, 거기서는 첫 빈 띠도 0.0001 eV 안에서 같았다.

## 6. 확인 못 한 것 · 한계

- gabia 경로는 저장소 기록에서 가져왔다 (원격 접근 없음): pw.x `/data/apps/qe-7.4.1-gpu/bin/pw.x` = B 자리 실행기 DRY_RUN 기록 (11-28) · 9 단계 실행기 줄 ·
  dos.x · projwfc.x = 같은 bin (run_sei_dft.sh 의 gabia 기본 경로 · 08-07 gabia SEI 띠틈 체인이 dos · projwfc 까지 돈 기록 `kb/projects/sei_products_2026_08_06.md`) —
  블록 (b) ⑥ 이 실행 파일 · ldd 를 직접 본다 · uma python · PP 폴더 · 메인 저장소 `/data/work/repo` 는 9 단계 · B 자리 블록 기록 그대로.
- gabia 디스크 여유를 모른다 — (b) ⑥ 이 찍는다 · 12 는 잡마다 ≥ 60 GB 를 본다 (nscf 파동함수 disk_io medium 고점 어림 36–40 GB · `kb/projects/b2o3_bo_stage12_kgy_2026_12_01.md` §5).
- 비용 어림 (이완 49 h · 12 10 h) 은 9 단계 실측 · 카드 어림의 위 끝이지 보증이 아니다 — 이완이 nstep 200 까지 가면 더 길 수 있다 (도는 잡은 안 죽인다).
- 12 의 VRAM 은 실측이 없다 (kgy 어림 19–21 GB) — gabia 는 GPU 혼자라 여유 45,000 MiB 문턱으로 시작한다 · 메모리 부족이면 한 번 다시 (카드).
- 12 의 CBM ≤ VBM 멈춤 규칙은 드라이버가 안 본다 (값을 읽지 않는다) — `es read` 가 멈춘다 · 그래서 셋이 다 돈 뒤에 드러날 수 있다.
- 판 고정 es 도구의 nscf · projwfc 표준출력 꼴은 실측본 없이 QE 소스로 맞췄다 (그 도구 머리) — 첫 실측에서 꼴이 다르면 `es read` 가 값을 읽기 전에 멈춘다.
- 사슬이 도는 동안 `/data/work/wt_b2o3_chain` 를 다른 판으로 바꾸면 다음 잡 앞에서 지문 확인으로 멈춘다 (도는 드라이버 자체는 `$CH` 의 사본이라 안 바뀐다).
- 새 도구는 파이썬 3.9 이상 (dict `|` · `Path.is_relative_to`) — gabia uma env 의 판은 여기서 못 봤다 ((a) ③ selftest 가 그 env 로 돈다).

관련: `tools/doping/b2o3_bo_dft_relax2.py` · `tools/doping/run_b2o3_relax2_es_chain.sh` · `tools/doping/b2o3_bo_dft.py` · `tools/doping/b2o3_bo_dft_es.py` ·
`tools/doping/run_force_check_scf.sh` · `tools/sei/run_sei_dft.sh` · `db/properties/b2o3_bo_placement_estimand_2026_11_09.json` ·
`db/properties/b2o3_bo_placement_stage1_runlog_2026_11_09.json` · `db/raw/b2o3_bo_stage9_dft_2026_11_20/SHA256SUMS`.
