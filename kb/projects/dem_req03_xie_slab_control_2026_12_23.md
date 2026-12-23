---
title: "DEM 03 대조 계산 gbxslab — Xie 의 떼어 낸 판 둘을 우리 설정으로 SCF 한 번씩 · 한 장 · 바로 · 2026-12-23"
date: 2026-12-23
updated: 2026-12-23
tags: [dem, w_ad, grain-boundary, ibb, block]
status: 붙일 수 있는 판 — 사용자 12-23 실행 지시 (16:48 '걸어둬봐' · 16:58 '바로 해도 될듯') · 아직 제출 확인 전
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: multi-source-primary
---

# DEM 03 대조 계산 gbxslab — Xie 의 떼어 낸 판 둘

허브 `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` §31 · 결정 `D-2026-12-23-dem-req03-xie-slab-control` (**active**) · 카드 개정 8.
사용자 12-23 16:48: 실행 질문을 통째로 인용하고 *'근데 지금 dem에서 쓰고 있어서 dependency로 걸어둬봐'* → 16:58 큐 화면 (도는 잡은 110 하나 · 네 장) 과 함께 *'아니다 지금 자리남았으니까 2개 … 바로 해도 될듯'*.
⇒ 결정 ⑤ 의 시작 조건 (도는 GPU 잡 가운데 먼저 끝나는 것 뒤) 은 DEM 잡이 먼저 끝나 이미 찼다. 그래서 앞 잡을 걸지 않고 바로 낸다. 판 둘은 한 장에서 차례로 돈다 (우리 몫 다섯 장 가운데 110 이 네 장을 써서 남은 것이 한 장이다).

## 1. 붙일 줄 (ibb 로그인 노드 · 한 번)

```bash
set +H; M=$HOME/work/Yonghoon-DEM-DFT; S=$HOME/work/submit_gbxslab.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/wad/submit_gbxslab_ibb.sh > $S && echo "50cf538cf049e7c04d8da92eb921a6d0e4f8a9cdab2543bd9e1bee53fa89e197  $S" | sha256sum -c --quiet - || { echo "⛔ 제출 스크립트를 못 받았거나 지문이 다르다 — 내지 않았다"; false; } && ACCT="${ACCT:-}" bash $S
```

- 하는 일: 큐 · 한도 확인 → 필요한 파일만 받기 (`~/work/gbxslab_tools`) → 지문 → `sbatch`. 다른 잡이 쓰는 폴더는 건드리지 않는다.
- 앞 잡은 없다. 한 장이 비어 있으면 바로 시작하고, 그새 자리가 찼으면 Slurm 이 세워 뒀다가 한 장이 나는 대로 저절로 시작한다.
- 한 장 · CPU 4 · 시간 한도는 파티션 최대 · 실행기는 1 단계 것 그대로 (`b1bf2a2df76de076`).
- 다시 붙여도 된다: 큐에 있거나 이미 돈 폴더가 있으면 내지 않는다. 다만 'sbatch 응답이 이상하다' 가 나오면 다시 붙이지 않고 화면을 보낸다.

끝나면 `✅ 냈다 (gbxslab = 잡 …)` 와 감시 줄이 나온다:

```bash
watch -n 30 'squeue -u "$USER"; KIND="Xie 판 대조" VERDICT=none bash $HOME/work/gbxslab_tools/tools/electronic/watch_qe_chain_ibb.sh <JOBID>'
```

## 2. 무엇을 재나

| 면 | 판 (저자 구조 · 우리 설정으로 새로) | 입계 (이미 있는 우리 값 · 저자 구조 그대로) | 저자 총에너지로 다시 낸 W_ad |
|---|---|---|---|
| 111_0.45 | `01_xie_slab_111` · 78 원자 (면내 a/2 로 반 줄임 · 두 짝의 차 0.03 Å 안) · k 3 2 1 · c 39.50 Å | 412183 `03_gb_relax` 의 첫 SCF | 0.113 J/m² |
| 010_0.25 | `02_xie_slab_010` · 78 원자 (그대로) · k 2 3 1 · c 43.10 Å | 398866 `01_d00p00` | 0.282 J/m² |

- W_ctrl = [2 E(판) − E(입계)] / (2A) — 저자의 W_ad = 2γ − σ 와 같은 식이다. 같은 구조끼리라 상태 차이가 지워지고 설정 차이만 남는다.
- **읽는 규칙 (결과 전)**: 면마다 |W_ctrl − W_ad(저자 총에너지)| ≤ 0.05 J/m² → 그 면의 설정은 맞다 (설정 점검이 걸린 까닭 = 이완 상태) · 하나라도 넘으면 설정 문제 → 셋 다 멈추고 묻는다.
- 통과해도 설정 점검의 문턱 (0.10 J/m²) 이나 보고량은 안 바뀌고, DEM 에 넘기는 것도 아니다 (stress R4 등이 남는다).

## 3. 만들고 읽는 도구

- 입력: `python3 tools/wad/gb_xie_slab_control.py prepare --src db/inputs/dem_req03_gb_xslab_2026_12_23/source --out <새 폴더>` → `db/inputs/dem_req03_gb_xslab_2026_12_23/run` (봉인 `4631ab932e916e7c` · 다시 만들어도 같은 글자). 저자 판 JSON 둘과 MIT 라이선스 글은 `source/` 에 있다.
  만들 때 보는 것: 저자 JSON 의 지문 · 면내 셀과 계산 설정 줄이 입계 입력과 같은지 (글자로) · 짝이 되는 입계 입력이 저자 구조 그대로인지 · 조성 2 : 1 · 진공 15 Å 이상.
- 판독: `python3 tools/wad/gb_xie_slab_control.py read --dir <회수 폴더> --input db/inputs/dem_req03_gb_xslab_2026_12_23/run --json <새 파일>` — 화면에는 통과 여부만, 값은 JSON 에만.
- 힘은 재지 않는다 (`tprnfor` 없음 — 한 장에서 힘 할당이 넘칠 수 있고 이 규칙에는 에너지만 쓴다).

## 4. 한계

- 차이가 0.05 를 넘으면 까닭 (유사퍼텐셜 · 컷오프 · k) 까지는 못 가른다.
- 110 은 없다 (판 104 원자 · 한 장에 안 든다). 110 의 설정 점검이 걸리면 따로 정한다.
- 끝난 뒤 회수하는 줄은 아직 없다 — 잡이 끝나기 전에 만들어 이 문서에 적는다.
