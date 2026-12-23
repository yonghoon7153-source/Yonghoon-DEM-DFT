---
title: "DEM 03 대조 계산 gbxslab — Xie 의 떼어 낸 판 둘을 우리 설정으로 SCF 한 번씩 · 한 장 · 바로 · 2026-12-23"
date: 2026-12-23
updated: 2026-12-23
tags: [dem, w_ad, grain-boundary, ibb, block]
status: 끝 — 잡 436754 완료 · 회수 · 판독 (12-23) · 111 · 010 둘 다 기준 (0.05 J/m²) 안 → 설정은 맞다
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: multi-source-primary
---

# DEM 03 대조 계산 gbxslab — Xie 의 떼어 낸 판 둘

> ✅ **끝났다 (12-23 밤).** 잡 436754 가 51 분 만에 정상으로 끝났고, 111 · 010 둘 다 결과 전에 정한 기준 (0.05 J/m²) 안이다 → **우리 설정은 맞다.** 111 의 설정 점검이 걸린 까닭은 이완 상태의 차이다 (§5). 아래 줄들은 다시 붙이지 않는다.

허브 `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` §31 · 결정 `D-2026-12-23-dem-req03-xie-slab-control` (**active**) · 카드 개정 8.
사용자 12-23 16:48: 실행 질문을 통째로 인용하고 *'근데 지금 dem에서 쓰고 있어서 dependency로 걸어둬봐'* → 16:58 큐 화면 (도는 잡은 110 하나 · 네 장) 과 함께 *'아니다 지금 자리남았으니까 2개 … 바로 해도 될듯'*.
⇒ 결정 ⑤ 의 시작 조건 (도는 GPU 잡 가운데 먼저 끝나는 것 뒤) 은 DEM 잡이 먼저 끝나 이미 찼다. 그래서 앞 잡을 걸지 않고 바로 낸다. 판 둘은 한 장에서 차례로 돈다 (우리 몫 다섯 장 가운데 110 이 네 장을 써서 남은 것이 한 장이다).

## 1. 붙일 줄 (ibb 로그인 노드 · 한 번)

```bash
set +H; M=$HOME/work/Yonghoon-DEM-DFT; S=$HOME/work/submit_gbxslab.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/wad/submit_gbxslab_ibb.sh > $S && echo "50cf538cf049e7c04d8da92eb921a6d0e4f8a9cdab2543bd9e1bee53fa89e197  $S" | sha256sum -c --quiet - || { echo "⛔ 제출 스크립트를 못 받았거나 지문이 다르다 — 내지 않았다"; false; } && ACCT="${ACCT:-}" bash $S
```

- 하는 일: 큐 · 한도 확인 → 필요한 파일만 받기 (`~/work/gbxslab_tools`) → 지문 → `sbatch`. 다른 잡이 쓰는 폴더는 건드리지 않는다.
- 앞 잡은 없다. 한 장이 비어 있으면 바로 시작하고, 그새 자리가 찼으면 Slurm 이 세워 뒀다가 한 장이 나는 대로 저절로 시작한다.
- ✅ **낸 잡 = 436754** (12-23 19:10 시작 · gpu02 · 한 장). 파티션 최대 (14 일) 로 내서 계정 한도 (잡 하나 7 일) 에 막혀 있던 것을 7 일로 줄이자 시작했다. 메모리를 안 적어 노드 전체를 잡고 있다 (실제 쓴 것 4.1 GB · 12-23 19:35) — 도는 잡은 못 줄이고, 다음에 내는 잡부터 7 일과 메모리를 적는다.
- 한 장 · CPU 4 · 시간 한도는 파티션 최대 (→ 7 일 · 위 줄) · 실행기는 1 단계 것 그대로 (`b1bf2a2df76de076`).
- 다시 붙여도 된다: 큐에 있거나 이미 돈 폴더가 있으면 내지 않는다. 다만 'sbatch 응답이 이상하다' 가 나오면 다시 붙이지 않고 화면을 보낸다.

끝나면 `✅ 냈다 (gbxslab = 잡 …)` 와 감시 줄이 나온다:

```bash
watch -n 30 'squeue -u "$USER"; KIND="Xie 판 대조" VERDICT=none bash $HOME/work/gbxslab_tools/tools/electronic/watch_qe_chain_ibb.sh <JOBID>'
```

### 끝난 뒤 — 결과 올리기 (한 번 · 맨 끝에 GitHub 아이디와 토큰을 묻는다)

감시 화면에 두 판이 다 끝난 것이 보이면 (또는 큐에서 사라지면) 붙인다. 다시 붙여도 된다 (같은 내용이면 아무것도 안 한다).

```bash
set +H; M=$HOME/work/Yonghoon-DEM-DFT; C=$HOME/work/job_collect.py; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/lib/job_collect.py > $C && echo "542c25c817d5858cad9e6c8f452bc69a4185aee3286249c07d1ff6d56f824dcb  $C" | sha256sum -c --quiet - && python3 -I $C --src $HOME/work/ibb_jobs/gbxslab_*/ --dest db/raw/dem_req03_gb_xslab_2026_12_23 --seal 4631ab932e916e7cd366229586827c6ed67deab52fd97a01e912927f85386e56 --repo $M || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (계산 결과는 그대로 있다)"
```

- 도구 `tools/lib/job_collect.py`: 끝났는지 (done.txt · 큐) 와 입력 봉인을 보고 → 출력을 골라 홈 폴더 · 계정 · 컴퓨터 이름 · IP 를 가리고 → 따로 짠 누출 검사 → 가지 끝에 새 폴더 하나만 더한 커밋을 만들어 올린다. 저장소 사본의 작업 폴더는 안 건드린다.
- 자리: `db/raw/dem_req03_gb_xslab_2026_12_23/gbxslab_<JOBID>/` (입력 봉인 SHA256SUMS 는 글자 그대로 · 원본 지문 = RAW_SHA256SUMS · 올린 글 지문 = COLLECT.json). 잡이 멈췄어도 올라간다 (Slurm 기록을 같이 담는다).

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

## 5. 결과 (12-23 밤)

| 면 | 기준 (결과 전) | 판정 |
|---|---|---|
| 111_0.45 | 저자 총에너지의 W_ad 와 0.05 J/m² 안 | ✅ 안 |
| 010_0.25 | 같음 | ✅ 안 |

- 잡 436754: 19:10:11 → 20:01:39 (51 분) · 두 판 다 SCF 수렴 · 정상 종료 · GPU 최대 24,042 MiB (한 장에 거의 꽉 찼다 — 이보다 큰 판은 한 장으로 안 된다).
- 원자료 `db/raw/dem_req03_gb_xslab_2026_12_23/gbxslab_436754` (`a6af35f84`) · 판독 폴더 `db/raw/dem_req03_gb_xslab_2026_12_23/gbxslab_436754_read_2026_12_23` (값은 `read.json` 에만).
- 뜻: 저자의 구조를 그대로 넣으면 저자의 값이 기준 안에서 되살아난다. 코드 · 유사퍼텐셜 · 컷오프 · k 의 차이는 문제가 아니다. 111 의 설정 점검이 걸린 까닭은 이완 상태의 차이로 적는다.
- 뜻이 아닌 것: 111 · 010 의 W 를 DEM 에 넘겨도 된다는 뜻은 아니다. 응력 (R4) 이 남았고, 넘길지는 그 뒤에 따로 정한다.
