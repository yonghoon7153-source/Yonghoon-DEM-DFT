---
title: Li₂S 양극 도핑 0 단계 — kgy S0-8 (띠틈 E4 · 다섯 셀 SCF → 고정 점유 nscf · 시작 · watch · 올리기)
date: 2026-12-24
updated: 2026-12-24
tags: [li2s-cathode, li2s-doping, stage0, s0-8, paste-blocks, kgy, qe, gpu, band-gap, nscf, e4, g1]
status: 🟡 준비 끝 · 결과 전 — 비준된 0 단계 카드 (E4) 의 마지막 조각 · G0 여섯 기준 통과 (12-24) 뒤라 열렸어요 · 봉인 0ddb3b2d… · 계획 2343901e… · 상한 10 GPU-h · ⏭ 사용자가 kgy 에 시작 줄 한 번
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: single-source
---

# Li₂S 양극 도핑 0 단계 — kgy S0-8 (띠틈)

트랙 Li₂S 양극 도핑 (1저자 = 재민 · 계산 쪽 결정 = 사용자) · 카드 `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` §2 E4 · §4 G1 (안 고쳤어요) ·
허브 `kb/projects/li2s_cathode_doping_track_2026_12_08.md` · 앞 블록 `kb/projects/li2s_stage0_s067_kgy_blocks_2026_12_23.md` (S0-6 · S0-7 — 끝) · G0 판정 `db/raw/li2s_cathode_doping_stage0_2026_12_24/g0/g0_verdict.json`.
도구 — 구동기 `tools/doping/li2s_stage0_gap.py` · 러너 `tools/doping/run_li2s_stage0_kgy.sh` (`MODE=S08`) · 감시 `tools/doping/watch_li2s_stage0.sh` · 붙이는 줄이 부르는 스크립트 `tools/doping/li2s_gap_kgy.sh`.
새 카드가 아니라 비준된 0 단계 카드에 이미 들어 있던 조각이에요. 카드는 이 계산을 G0 판정 뒤에 돌리게 했고, G0 는 12-24 에 통과했어요.
**결과 전** — 이 노트에는 띠틈 · 에너지 값이 없어요. 아래 '결과 전 기준' 과 '미리 본 답' 은 값을 보기 전에 적었어요.

## 무엇을 하나

도펀트를 넣으면 Li₂S 의 띠틈이 달라지는지 재요. 셀 다섯 개를 같은 설정으로 돌려서 **도핑한 셀의 띠틈에서 도핑 안 한 셀의 띠틈을 뺀 차이**만 써요.

| 차례 | 셀 (3×3×3 · 81 원자 안팎) | 어디서 온 구조 | 쓰임 |
|---|---|---|---|
| 1 | 도핑 안 한 Li₂S | S0-2 입력 그대로 | 빼는 기준 |
| 2 | Zr 가 Li 자리 (8c) + Li 공공 3 | S0-4 에서 DFT 로 이온을 이완한 구조 | G1 |
| 3 | Zr 가 틈새 자리 (4b) + Li 공공 4 | 같음 | G1 |
| 4 | Cu + I + Li 공공 1 | 같음 | G1 |
| 5 | Se 가 S 자리 | 같음 | 기록만 |

셀마다 두 번 돌아요. 먼저 SCF (3×3×3 k 점) 로 전하밀도를 만들고, 그 밀도를 읽어 촘촘한 격자 (4×4×4 · Γ 중심) 에서 띠 에너지만 다시 풀어요 (nscf · 고정 점유). 띠틈은 nscf 의 가장 높은 찬 띠와 가장 낮은 빈 띠의 차예요. DOS 를 눈금으로 읽지 않아요.

## 근거 논문

근거 지도 `kb/methodology/method_literature_basis.md` 에서 가져온 줄이에요 (논문 가지 판 `f2fafc38d`).

| 고른 것 | 문헌 | 논문 | 판정 — 할 일 |
|---|---|---|---|
| 같은 셀 · 같은 설정의 PBE 고유값끼리 뺀다 | 도핑 안 한 Li₂S 의 계산값이 판독법에 따라 3.04–4.2 eV 로 갈려요 | `wang2026_dual_conductivity_li2sexs1x_cathode` · `pang2026_gai3_liga_lii_dual_phase_sei_li_lpscl_anode` · `hong2026_high_valence_cation_lattice_expansion_li2s_cathode` · `li2025_cubr2_dualdoping_argyrodite` · `liyaru_gaf3_codoping_argyrodite` | 문헌끼리 갈림 — 절대값은 논문과 견주지 않고 차이만 써요 |
| 공공으로 전하를 맞춘 중성 셀 | Zr 도핑을 계산한 논문의 셀은 전자가 남는 금속성이에요 (보상 안 함) | `hong2026_high_valence_cation_lattice_expansion_li2s_cathode` | 다름 — 그 논문의 "금속성" 을 우리 셀과 견주지 않아요 |
| 넓어짐 문턱 +0.10 eV | 못 찾았어요 | — | 근거 없음 — 결과 전에 정한 우리 문턱이라고 밝혀요 |
| 3×3×3 셀에 도펀트 하나 | 도핑을 계산한 논문 셋이 셀 크기를 안 적었어요 | — | 근거 없음 — 크기 효과는 말하지 않아요. Matsuda 2024 · Landgraf 2025 를 1 단계 결과 전에 읽어요 |
| 정공이 갇히는 상태 (폴라론) 를 안 다룸 | 라이브러리에 없어요 | — | 근거 없음 — 전자 전도도로 옮기지 않아요. Park 2018 을 먼저 받아요 |

**미리 본 답** (2026-12-24 · 결과 전)
- **Se: 문턱 안.** Se 를 20 % 넣은 계산이 −0.027 eV 예요 (`wang2026_dual_conductivity_li2sexs1x_cathode`). 우리 셀은 S 27 개 중 하나라 더 작을 거예요.
- **Zr 두 자리: 좁아짐.** 논문 그림에서 Zr d 상태가 전도띠 아래, 띠틈 안에 있어요 (`hong2026_high_valence_cation_lattice_expansion_li2s_cathode` · 그림 판독). 우리 셀에서는 그 상태가 비어 있어서 전도띠 바닥 노릇을 할 거예요.
- **Cu/I: 문헌으로는 모름.** 이 도핑을 다룬 논문은 띠틈을 계산하지 않았어요 (`gao2024_cu_i_codoped_li2s_redox_kinetics`). 일반 지식으로는 Cu d 상태가 S p 위에 와서 좁아질 거예요.
- **G1: 통과할 것 같아요.** 다만 G1 은 '둘 다 넓어지면 닫는다' 만 보는 문이라, 통과해도 도핑이 좋다는 뜻은 아니에요.

## 결과 전 기준

**SCF 마다**
- 수렴 · QE 판이 봉인과 같음 · GPU 로 돎 · 원자 목록 · 좌표 · 셀이 입력과 같음.
- 앞 계산과 에너지가 0.01 eV/셀 안에서 같아요 (도핑 안 한 셀 = S0-2 · 도핑한 셀 = S0-4 이완의 마지막). 다르면 같은 구조 · 같은 설정이 아닌 거예요.
- 끝나면 밀도 파일의 지문을 적어 둬요. nscf 는 그 지문이 맞을 때만 돌아요.

**nscf 마다**
- 고정 점유 · 4×4×4 Γ 중심 · 정한 띠 수 · k 점 목록과 가중치가 그 구조의 대칭과 맞음.
- 제 셀의 SCF 밀도를 읽음 · Γ 점의 가장 높은 찬 띠와 가장 낮은 빈 띠가 SCF 와 0.01 eV 안에서 같음.
- 띠가 겹치면 띠틈을 0 으로 두고 '금속' 표지를 달아요. 이건 실패가 아니라 결과예요.

**G1** (카드 §4 · 회수 뒤 저장소에서 · 도구 `g1`) — Zr (0 단계에서 에너지가 낮은 자리) 와 Cu/I 를 봐요.
- 둘 다 +0.10 eV 이상 넓어짐 → 새 도펀트 순위 없이 닫아요.
- 하나만 넓어짐 → 사용자가 정해요. Zr 두 자리의 에너지가 안 갈리는데 판정이 서로 다를 때도 같아요.
- 그 밖 (좁아짐 · 문턱 안 · 금속) → 통과 · 1 단계로 가요.

**안 되풀이하는 것** — QE 오류나 GPU 메모리로 끝난 잡은 다시 돌리지 않고 멈춰요. SCF 가 실패한 셀은 nscf 를 건너뛰고 나머지 셀을 돈 뒤 멈춰요 (사용자 결정).

**비용** — 어림 2–3 GPU-h 예요 (S0-2 · S0-4 의 같은 셀 실측에서 · nscf 는 어림). 상한은 **10 GPU-h** 로 두고, 넘으면 멈춰요. GPU 는 카드 합계 8,000 MiB 이하일 때만 시작하고, 바쁘면 6 시간까지 기다려요. 디스크는 빈 곳이 20 GB 넘어야 시작해요 (한 잡의 파동함수가 많아야 9 GB 쯤이고, 잡이 끝나면 지워요).

## 시작 — kgy 에 한 번

이 줄은 GPU run 을 시작해요 (CPU 는 지문 · 계획 검사만). 끊긴 런이나 잠깐 멈춘 런도 같은 줄로 이어 돌아요.

```bash
set +H; M=$HOME/lldvar; F=$HOME/work/li2s_gap_kgy.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/doping/li2s_gap_kgy.sh > $F && echo "d710f752676910a6fd62e3211782fce0a3fccee52b2c07a694d1ebdb2d2c5157  $F" | sha256sum -c --quiet - && bash $F start || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (시작하지 않았거나 멈췄다)"
```

## watch 한 줄

```bash
watch -n 30 'bash $HOME/work/wt_li2s_s0/tools/doping/watch_li2s_stage0.sh $HOME/work/runs/li2s_s08_kgy_run1'
```

단계표 `CHECK · 잡 · 회수` 가 `[대기|진행|끝|멈춤]` 으로 나오고, 셀마다 SCF · nscf 가 어디까지 갔는지, 지금 잡의 반복 · k 점 · 비용이 나와요. 띠틈 값은 화면에 안 나와요.
끝나면 `판정    S0-8 기준 채움` 이 나오는데, 이건 계산이 다 됐다는 뜻이고 G1 판정이 아니에요.

## 올리기 — 끝나거나 멈춘 뒤 kgy 에 한 번

GitHub 아이디와 토큰을 물어요. 푸시만 실패했으면 같은 줄을 다시 붙이면 돼요 (푸시만 다시 해요).

```bash
set +H; M=$HOME/lldvar; F=$HOME/work/li2s_gap_kgy.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/doping/li2s_gap_kgy.sh > $F && echo "d710f752676910a6fd62e3211782fce0a3fccee52b2c07a694d1ebdb2d2c5157  $F" | sha256sum -c --quiet - && bash $F upload || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (계산 결과는 그대로 있다)"
```

올라가는 곳은 `db/raw/li2s_cathode_doping_stage0_2026_12_24/kgy_s08` 예요. <!-- lint-skip-path -->
올라오면 저장소에서 G1 을 내요 — `python3 tools/doping/li2s_stage0_gap.py g1 --expect-seal <봉인> --raw <그 폴더> --out <판정 파일>`. 이 명령은 올라온 출력을 처음부터 다시 읽어 kgy 의 기록과 같은지 본 뒤에 판정해요.

## 잠깐 멈춤 — 다른 짧은 잡에 kgy 를 내줄 때

```bash
touch $HOME/work/runs/li2s_s08_kgy_run1/PAUSE_NOW && echo "멈춤을 부탁했다 — watch 에 '잠깐 멈춤' 이 뜨면 GPU 가 빈다"
```

도는 잡만 처음부터 다시 돌아요 (nscf 였으면 SCF 는 다시 안 해요). 다시 시작은 위 시작 줄이에요.

## 다시 붙는 법

- **끊김 · 재부팅** (watch 에 `러너가 끝 · 멈춤 표시 없이 사라졌다`) → 시작 줄을 그대로 다시. 기록된 잡은 건너뛰어요.
- **멈춤 CHECK** (GPU 6 시간 안 빔 · pw.x · 봉인 · 계획) → 화면을 보내 주세요. GPU 만 문제였으면 시작 줄을 다시.
- **멈춤 J** (QE 오류 · GPU 메모리 · 비용 상한) · **멈춤 C** (못 읽은 셀) → 올리기 줄. 이어 돌릴지는 사용자 결정이에요.
- **올리기가 누출 검사에서 멈춤** → 올리지 않은 채로 화면만 보내 주세요. 같은 줄을 다시 붙이면 만들다 만 묶음은 옆으로 옮기고 새로 묶어요.

## 시험

가짜 kgy 에서 이 노트의 줄을 그대로 뽑아 붙여 봤어요 (진짜 git · tmux · 도구 · 봉인 · 입력 · 원자료 · G0 판정 / 가짜 pw.x · nvidia-smi · GitHub). 시험은 `tools/doping/test_stage0_s08_kgy_blocks.sh` 예요.

- **57/57 통과** — kgy 의 옛 git 2.25.1 과 Python 3.11 로요. 처음부터 끝까지 (SCF 5 · nscf 5) · GPU 가 바쁠 때 · QE 오류 · GPU 메모리 부족 · 러너가 죽었을 때 · 잠깐 멈춤과 이어 돌기 · 띠가 겹친 셀 · 푸시 실패와 다시 올리기 · 올린 묶음으로 G1 까지예요.
- **일부러 깨기 23/23 빨강** — 시작 스크립트의 검사를 하나씩 빼면 짝이 되는 시험이 걸려요.
- 구동기 `li2s_stage0_gap.py` 의 자체 시험은 62/62, 앞서 한 깨기는 57/57 이에요. QE 7.4 의 진짜 머리말 (CPU · 검사용) 로 다섯 셀의 구조와 k 점 수도 맞춰 봤어요.
- 시험이 잡은 것 둘을 고쳤어요. 다시 시작할 때 '시작했다' 가 첫 잡이 뜨기 전에 나오던 것과, 앞 런의 멈춤 글을 새 런의 것으로 읽던 것이에요.

## 못 본 것

- 진짜 nscf 의 시간 · GPU 메모리 · 수렴은 kgy 에서 처음 봐요. 띠 수가 앞의 SCF 보다 16 % 쯤 많아서 메모리도 그만큼 더 써요.
- 띠 가장자리가 4×4×4 격자 밖에 있으면 못 봐요. 대칭점 Γ · X · L · W 는 다 들어 있어요.
- PBE 띠틈이라 절대값은 실험보다 작아요. 여기서 쓰는 건 같은 셀끼리의 차이예요.
- 도핑한 셀의 띠틈에는 도펀트가 만든 띠틈 안의 상태가 들어가요. 그래서 '좁아졌다' 가 '전자가 잘 흐른다' 는 아니에요. '좁아졌다' 를 문장으로 쓰려면 Zr d · Cu d 에 +U 를 얹은 짝을 따로 재야 해요 (카드 §2 E4).
