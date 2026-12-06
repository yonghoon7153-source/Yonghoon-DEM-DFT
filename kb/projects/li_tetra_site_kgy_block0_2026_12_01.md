---
title: ③ Li 사면체 자리 체류 — kgy 블록 0 (점검만 · 계산 없음) — 도구 판 · selftest · 분석 env · uma env · 옛 modelc 궤적 기록 계보
date: 2026-12-01
updated: 2026-12-06
tags: [ionic, md, site-analysis, argyrodite, kgy, block0, tetra-site, provenance]
status: ⏹ 마감 2026-12-06 — 모든 온도 '못 함' (G5 · modelc 옛 궤적 아홉이 G1b · G1 에서 멈춤) · 마감 기록 db/properties/li_tetra_site_occupancy_closed_2026_12_06.json
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: prescriptive
evidenceScope: multi-source-primary
---

# ③ Li 사면체 자리 체류 — kgy 블록 0 (2026-12-01 · 점검만)

트랙: 우리 DFT 기준선 (1저자 = 사용자). 카드 `db/properties/li_tetra_site_occupancy_estimand_2026_12_01.json`
(원 결정 `D-2026-12-01-li-tetra-site-occupancy` active · 개정 1 = 카드 키 `⏩_개정_1_EW_반영_2026_12_01` ·
결정 `D-2026-12-01-li-tetra-site-occupancy-amend1` **proposed**) · 처분표
`kb/reviews/claude_EW_reconcile_li_tetra_site_occupancy_card_tool_2026_12_01.md`.
이 블록은 **값을 내지 않는다** (p_k · q · G6 β 0 건) — 환경 · 지문 · 옛 궤적 전송과 기록 대조만 한다.

## 0. ⏩ 12-06 개정 3 — 다시 kgy (이 블록을 그대로 쓴다)

카드 키 `⏩_개정_3_기계_kgy_2026_12_06` · 결정 `D-2026-12-06-li-tetra-site-occupancy-amend3-kgy` (사용자 12-06 기계 배정 위임 · active).
개정 2 (12-02 · 기계 ibb · Slurm 감싸기) 의 기계 칸을 덮는다 — DEM-MPM 이 끝나 kgy 가 비었고, ibb 8 장은 12-06 18:17 에 다른 사용자 잡으로 다 차 있었다.
이 문서의 블록에서 바뀐 것 둘 (12-06):
- 브랜치 `B` = 이 대피 세션 브랜치 `claude/evac-2026-12-02` (대피 규칙 — 원격 블록의 fetch 도 세션 브랜치).
- ② 의 드라이버 지문 = 새 값 `88d31fe2…` — 12-01 뒤 K1 커밋이 K1 경로만 덧붙였다 (옛 Langevin NVT 경로 그대로 · 드라이버 selftest 48/48 · 대조 근거는 카드 개정 3 `드라이버_지문`). 나머지 여덟 지문은 12-06 대조에서 그대로 맞다.
- ⚠ 12-06 첫 실행이 ① 에서 멈췄다: kgy 의 git 이 새 worktree 안에서 `sparse-checkout init` 을 못 한다 (`…/.git/worktrees/wt_tetra_occ/info/sparse-checkout.lock: No such file or directory`).
  그 판의 git 은 init 이 실패하기 전에 공용 설정 (`/home/kgy/Yonghoon-DEM-DFT/.git/config`) 에 `core.sparseCheckout = true` 를 쓸 수 있다 →
  고친 블록 (채팅 12-06) 은 ⓐ 그 줄이 있고 어느 worktree 에도 sparse 파일이 없을 때만 되돌리고 ⓑ 반쯤 만든 worktree 를 지운 뒤
  ⓒ sparse 없이 `git -C $W checkout -q HEAD -- tools db` 로 두 폴더만 꺼낸다 (②–⑤ 는 아래 블록 그대로). 아래 (a) 블록의 ① 세 줄은 이 꼴로 읽는다.

- ⚠ 12-06 둘째 실행 (고친 블록) 은 ①–③ 을 넘고 ④ selftest 에서 멈췄다: `카드 개정은 1 하나 — … 개정 2 가 생기면 이 도구를 그것과 먼저 대조한다`.
  도구가 '카드 개정은 1 하나' 를 문턱으로 박아 뒀는데 개정 2 (12-02 · ibb) 가 붙을 때 대조를 안 했다 (그 뒤 selftest 를 카드가 있는 곳에서 안 돌렸다).
  12-06 대조: 개정 2 · 3 은 기계만 바꾼다 (카드 '바뀌지_않는_것' = 보고량 · 게이트 G0–G6 · 판정 규칙 · 분석 env) → 도구가 옮길 것 없음.
  고침 = 문턱은 두고 대조한 개정만 더함 (`MACHINE_AMENDS` · 카드 키 · 결정 원장 `amends` 둘 다 · 음성 2 · 개정 2 · 3 active 확인) —
  도구 지문 `69fa3485…` → **`49321ebc…`** · selftest **333 → 336** (Python 3.12.3 · site-analysis 1.11.0 · numpy 2.5.5 · 이 세션) ·
  변이 3 빨강 (키 읽기 무력화 · 원장 읽기 무력화 · 개정 3 을 대조 목록에서 뺌). 판독 0 건 · 결과 전이라 버릴 판독이 없다.
  다시 실행 블록 (a') 는 채팅 12-06 (아까 만든 `~/wt_tetra_occ` 를 HEAD 0c4b4bb5 일 때만 지우고 새로 꺼낸다 · ③ env 는 이미 있음).

## 1. 도구 판 (결과 전 커밋 `c03ef69e1`)

| 파일 | sha256 | 무엇 |
|---|---|---|
| `tools/ionic/tetra_site_occupancy.py` | `49321ebc2a139a3e2d6a5addc9b62fd0b36e9882489d1b69f5327eb660f2edd6` | 카드 + 개정 1 (frame · occupancy · settings · g6 · readout) |
| `tools/modelc_v3/run_highT_reseed.sh` | `2e11e3c717a377907310d79b96c9e4e1b224e54ded8104d2b9f5641b75a00259` | comp1 가드 (600 K = 200 ps · 800 / 1000 K = 100 ps · 한 호출에 안 섞음) · 호출마다 `T<K>/run_meta.json` 사본 |
| `tools/ionic/aimd_jump_stats.py` | `46eff8d348cb564188bfa1563e2a5e8c81b9afcfe35c6e17e97c69bc4381b360` | 궤적 리더 (`read_traj`) |
| `tools/ionic/msd_diffusive_check.py` | `a6bbbc4dbc3dcc26bb71048b52cf5d0d41cb0e98621d37bdd4b3e4ce1d4768ce` | G6 (`framework_split`) |
| `tools/modelc_v3/aimd_mlip.py` | `087880265631c2674411353a0859841252680662cfe3b12fec7f66359275b404` | G6 종별 MSD |
| `tools/comp1_v3/b2o3_all_bond_lengths.py` | `5b0d3b8e149c54c378e844a4d88669d133cfe56f8d884ca29eac1b950138bbc1` | G6 결합 S · 자유 S 가르기 |
| `tools/modelc_v3/disorder_ensemble_diffusion.py` | ~~`c3e2d358…`~~ → **`88d31fe22e78af544d3c41a5bf584fc38975e0e313a1e47e772d2350eb9fdcb7`** (12-06 개정 3 · K1 경로만 덧붙음) | MD 드라이버 (블록 1 comp1 런) |
| `db/structures/comp1_V0_k444.xyz` · `db/structures/modelc_V0_k663.xyz` | `9754324ccf5961d8cf71a4033dd141d74e3e28b9ab629ba785e094a210826332` · `dc0f8c0c12df6ef6a034e78a9b489b09fd8d472b01f1d9b02e8c860f6410a1e6` | V0 |

시험 (이 세션 · 합성 자료만 · 실제 궤적 0): selftest **333** (음성 192) · 변이 **전수 250/250 빨강 (도구 231 · 러너 19 · 첫 판의 생존 1 = settings 가 계를 고정한 변이 → 새 시험으로 잡음)**.
분석 env 판 = 그 시험 env 와 같게 고정한다 (Python 3.12.3 · site-analysis 1.11.0 · numpy 2.5.5 · scipy 1.18.1 · pymatgen-core 2026.10.31).

## 2. 블록 0 — 하는 것 · 안 하는 것

- 한다: (a) 새 worktree `~/wt_tetra_occ` (sparse: `tools` · `db` · `~/lldvar` 의 체크아웃은 안 바꾼다 — kgy 의 지금 작업이 그 폴더를 쓸 수 있다) ·
  도구 지문 · 분석 env (없을 때만 만든다) · selftest · uma env 확인 · (b) gabia 의 옛 modelc 궤적 9 개 받기 · sha256 대조 · 카드 설정 대조 (`settings` — 기록만 · 계산 없음).
- 안 한다: GPU (`nvidia-smi` 는 읽기만) · MD · `occupancy` · `g6` · `readout`.
- 인증을 묻는 줄 없음 (`git fetch` · ssh/scp `BatchMode` — kgy → gabia 는 비밀번호 없이 된다 · 10-30 실측).
- ⚠ 블록은 이 커밋이 `origin claude/evac-2026-12-02` 에 올라간 뒤에만 돈다 (② 지문이 다르면 멈춘다 · 12-06 개정 3 — 처음엔 friendly).

## 3. 붙여넣기 블록 (kgy)

### (a) 소스 · 지문 · 분석 env · selftest · uma env

```bash
# 검사용 (계산 없음 · run 아님 · GPU 안 씀) — CPU 파이썬 selftest ≈ 2 분 · 분석 env 가 없으면 conda/pip 로 한 번 만든다
B=claude/evac-2026-12-02; MAIN=$HOME/lldvar; W=$HOME/wt_tetra_occ
CONDA=/home/kgy/apps/miniforge3/bin/conda; SA=/home/kgy/apps/miniforge3/envs/sa312/bin/python; UMA=/home/kgy/apps/miniforge3/envs/uma/bin/python
( echo "검사용 (계산 없음 · run 아님 · GPU 안 씀)" \
 && echo "== ⓪ kgy 지금 (기록만)" && nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader | sed 's/^/  GPU /' \
 && df -BG $HOME | awk 'NR==2{print "  디스크 남음 "$4" ("$6")"}' && $CONDA env list | grep -v '^#' | sed 's/^/  env /' \
 && echo "== ① 소스 — 새 worktree $W (sparse tools · db · ~/lldvar 에서 fetch · 같은 worktree 의 FETCH_HEAD)" \
 && { [ ! -e $W ] || { echo "⛔ $W 가 이미 있다"; false; }; } \
 && git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --no-checkout --detach $W FETCH_HEAD \
 && git -C $W sparse-checkout init --cone && git -C $W sparse-checkout set tools db && git -C $W read-tree -mu HEAD \
 && git -C $W log --oneline -1 \
 && echo "== ② 도구 지문 (도구 · 러너 · 리더 · G6 도구 셋 · 드라이버 · V0 둘)" \
 && ( cd $W && printf '%s\n' "49321ebc2a139a3e2d6a5addc9b62fd0b36e9882489d1b69f5327eb660f2edd6  tools/ionic/tetra_site_occupancy.py" \
      "2e11e3c717a377907310d79b96c9e4e1b224e54ded8104d2b9f5641b75a00259  tools/modelc_v3/run_highT_reseed.sh" \
      "46eff8d348cb564188bfa1563e2a5e8c81b9afcfe35c6e17e97c69bc4381b360  tools/ionic/aimd_jump_stats.py" \
      "a6bbbc4dbc3dcc26bb71048b52cf5d0d41cb0e98621d37bdd4b3e4ce1d4768ce  tools/ionic/msd_diffusive_check.py" \
      "087880265631c2674411353a0859841252680662cfe3b12fec7f66359275b404  tools/modelc_v3/aimd_mlip.py" \
      "5b0d3b8e149c54c378e844a4d88669d133cfe56f8d884ca29eac1b950138bbc1  tools/comp1_v3/b2o3_all_bond_lengths.py" \
      "88d31fe22e78af544d3c41a5bf584fc38975e0e313a1e47e772d2350eb9fdcb7  tools/modelc_v3/disorder_ensemble_diffusion.py" \
      "9754324ccf5961d8cf71a4033dd141d74e3e28b9ab629ba785e094a210826332  db/structures/comp1_V0_k444.xyz" \
      "dc0f8c0c12df6ef6a034e78a9b489b09fd8d472b01f1d9b02e8c860f6410a1e6  db/structures/modelc_V0_k663.xyz" | sha256sum -c - ) \
 && echo "== ③ 분석 env (Python 3.12 · site-analysis 1.11.0 — 없으면 만든다 · 있으면 건드리지 않는다)" \
 && { [ -x $SA ] || { $CONDA create -y -q -n sa312 python=3.12 pip \
      && $SA -m pip install -q "site-analysis==1.11.0" "numpy==2.5.5" "scipy==1.18.1" "pymatgen-core==2026.10.31"; }; } \
 && $SA -c "import sys, importlib.metadata as m; print('  python', sys.version.split()[0], *[f'· {k} {m.version(k)}' for k in ('site-analysis', 'numpy', 'scipy', 'pymatgen-core')])" \
 && echo "== ④ selftest (분석 env · CPU · ≈ 2 분 · 합성 자료만)" && ST=$($SA $W/tools/ionic/tetra_site_occupancy.py --selftest | tail -1) \
 && echo "  $ST" && [ "$ST" = "selftest PASS (336)" ] \
 && echo "== ⑤ uma env (g6 · 블록 1 러너가 쓸 파이썬)" \
 && $UMA -c "import sys, ase, numpy, importlib.util as u; sys.path.insert(0, '$W/tools/ionic'); import tetra_site_occupancy as T, msd_diffusive_check as M; print('  uma python', sys.version.split()[0], '· ase', ase.__version__, '· numpy', numpy.__version__, '· fairchem', bool(u.find_spec('fairchem')), '· g6 경로', T.SCHEMA_G6, callable(M.framework_split))" \
 && [ "$(PATH=/home/kgy/apps/miniforge3/envs/uma/bin:$PATH command -v python3)" = /home/kgy/apps/miniforge3/envs/uma/bin/python3 ] \
 && echo "  러너의 python3 = uma env (PATH 앞단에 둘 때)" \
 && echo "✅ (a) 끝 — 다음은 (b)" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

### (b) 옛 modelc 궤적 9 개 — gabia → kgy · sha256 · 카드 설정 대조 (기록 계보 · 계산 없음)

```bash
# 점검 (계산 없음 · GPU 안 씀) — 받기 + 대조만 · 값 (p_k · q · β) 은 안 낸다
W=$HOME/wt_tetra_occ; R=$HOME/work/runs/tetra_site_2026_12_01; SA=/home/kgy/apps/miniforge3/envs/sa312/bin/python
G=root@121.78.116.27; GM=/data/work/runs/highT_reseed_traj/modelc; RC=5fcea55e6feadb8269638faa0d3667fb4496f7c2
L=$(for s in 2 3 4; do for T in 600 800 1000; do for f in traj.xyz aimd_results.json msd.json; do echo s$s/d0.00_cfg0/T$T/$f; done; done; done)
( echo "== ⑥ gabia: run_meta.json 이 아무 데도 없는가 (개정 1 Q5 옛 런 조건 · 읽기만)" \
 && RM=$(ssh -o BatchMode=yes $G "find $GM -name run_meta.json") \
 && { [ -z "$RM" ] || { echo "⛔ run_meta.json 이 있다 — 옛 런 조건이 아니다 (멈추고 알린다):"; echo "$RM"; false; }; } && echo "  없음 ✓" \
 && echo "== ⑦ gabia: 27 파일 sha256 (읽기만)" && mkdir -p $R && { [ ! -e $R/modelc ] || { echo "⛔ $R/modelc 가 이미 있다"; false; }; } \
 && ssh -o BatchMode=yes $G "cd $GM && sha256sum $(echo $L)" > $R/modelc_gabia.sha256 \
 && [ "$(wc -l < $R/modelc_gabia.sha256)" = 27 ] && echo "  27/27" \
 && echo "== ⑧ gabia → kgy ($R/modelc · 드라이버 배치 s<N>/d0.00_cfg0/T<K> 그대로 · ≈ 40 MB)" \
 && for s in 2 3 4; do for T in 600 800 1000; do d=s$s/d0.00_cfg0/T$T; mkdir -p $R/modelc/$d \
      && scp -q -o BatchMode=yes $G:$GM/$d/{traj.xyz,aimd_results.json,msd.json} $R/modelc/$d/ || { echo "⛔ scp 실패 $d"; exit 1; }; done; done \
 && echo "== ⑨ kgy 사본 = gabia (sha256 27/27)" && ( cd $R/modelc && sha256sum -c --quiet $R/modelc_gabia.sha256 ) && echo "  27/27 OK" \
 && echo "== ⑩ 카드 설정 대조 (settings · 옛 런 = aimd_results · 경로 s<N> · 러너 git 판 ${RC:0:9})" \
 && $SA $W/tools/ionic/tetra_site_occupancy.py settings --system modelc --runner_commit $RC --out $R/modelc_settings_block0.json \
      --traj $(for s in 2 3 4; do for T in 600 800 1000; do echo $R/modelc/s$s/d0.00_cfg0/T$T/traj.xyz; done; done) \
 && echo "✅ (b) 끝 — 출력을 그대로 붙여 주세요 (값은 없다)" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

## 4. 읽는 법

- ② FAILED → 이 커밋이 아직 origin 에 없다 (push 뒤 `git -C ~/lldvar worktree remove --force ~/wt_tetra_occ` 하고 다시).
- ③ 이 pip 에서 멈추면 그 판이 kgy 에서 안 깔린다 → 출력을 붙여 준다 (판을 조용히 바꾸지 않는다 · 카드 G0 고정은 Python 3.12 · site-analysis 1.11.0).
- ④ 기대 `selftest PASS (336)` — 다르면 그 줄 (`selftest FAIL: …`) 을 붙여 준다.
- ⑥ 에 `run_meta.json` 이 나오면 옛 런 조건 (개정 1 Q5 '러너가 쓰는 자리 `s*/run_meta.json` 없음') 이 깨진 것이다 → 멈추고 알린다.
- ⑩ 기대: 9 줄 모두 `일치 … 출처 provenance_verified (pre-run_meta) · T 600.0 / 800.0 / 1000.0 · 시드 2 / 3 / 4 ·
  프레임 2000 / 1000 / 1000` + `설정 대조 9/9 일치 — modelc · 러너 … @ 5fcea55e6fea (읽음) · 값은 안 냈다`.
  하나라도 `⛔ 다름` 이면 그 줄의 까닭이 카드 §6 의 제외 사유다 (aimd_results 값이 카드와 다르면 그대로 제외 · 다시 돌리지 않는다).

## 5. 옛 modelc 런 — 카드가 요구하는 기록 계보와 이 블록이 보는 곳

| 항목 (개정 1 Q5 옛 런) | 출처 | 블록 단계 |
|---|---|---|
| T · dt · 생산 · 저장 | 궤적 옆 `aimd_results.json` (600 K = 200 ps · 2,000 프레임 · 800 / 1000 K = 100 ps · 1,000 프레임 · 개정 1 Q7) | ⑩ (`settings`) |
| 시드 | 경로 `s<N>` (2 · 3 · 4) | ⑩ |
| 평형 · friction · UMA 판 (model · task) | 러너 `tools/modelc_v3/run_highT_reseed.sh` 의 git 판 고정값 (`--runner_commit`) | ⑩ |
| 옛 런 조건 (run_meta 없음) | gabia 트리 전체 `find` | ⑥ |
| 궤적 = gabia 원본 | sha256 27/27 | ⑦ ⑨ |
| 결과 표지 | `provenance_verified (pre-run_meta)` (도구가 런 기록에 단다) | ⑩ · 뒤의 `occupancy` |

⚠ 러너 git 판: 이 저장소의 git 기록은 2026-10-20 (`5fcea55e6`) 에서 시작해 08-25 런 당시의 판은 git 에 없다.
그래서 블록은 git 에서 가장 이른 판 `5fcea55e6` 을 준다 — 드라이버 줄은 그 뒤 모든 판에서 같다 (8c1a48f47 은 comp1 줄 · 가드만 더했다 ·
도구 selftest 18 · 19 가 지금 판의 드라이버 줄 = 카드 값을 본다). 그 판이 08-25 에 실제로 돈 파일인지는 도구가 못 본다 (§7 질문).
원장 `db/properties/md_run_ledger.json` 의 `modelc_framework_gate_2026_08_26` 은 같은 UMA (uma-s-1p1 omat) · dt 2 fs · friction 0.02 를 적고 있다
(그 줄의 '200 ps' 는 800 · 1000 K 에 틀렸다 — 개정 1 새 사실).

## 6. 다음 (kgy 가 빈 뒤 · 사용자 비준 뒤)

1. 사용자: 개정 1 비준 (+ §7 의 셋).
2. 블록 1 (GPU · comp1 새 런 · kgy 가 빈 뒤): 러너를 `REPO=$HOME/wt_tetra_occ` · `PATH=<uma env bin>:$PATH` · `SYSTEMS=comp1 TEMPS=600 PROD_PS=200
   SEEDS='2 3 4' OUTROOT=$HOME/work/runs/highT_reseed_traj_comp1` 로 (단계 1) → 단계 2 = `TEMPS='800 1000' PROD_PS=100` (같은 OUTROOT ·
   러너가 600 K 의 호출 기록을 `T600/run_meta.json` 으로 남긴다) · `--runner_commit` = 그때 `~/wt_tetra_occ` 의 커밋.
3. 런마다 `g6` (uma env) · `occupancy` (분석 env) → `readout` 한 번 (도구 sha256 이 다르면 판독 거부 — 도구를 고치면 처음부터).

## 7. 사용자가 정할 것 (권고)

- **G6 정의** — 카드 글의 명령 `msd_diffusive_check.py --framework --from_traj` 는 원소별 검사 (`framework_check` · P · S · Cl · 원자 8 개 미만 종은
  판정에서 뺀다) 이고 결합 S · 자유 S 를 가르지 않는다. 개정 1 의 'P · 결합 S · 자유 S · Cl 묶음을 다 본다' 는 `framework_split` 에만 있다.
  도구는 네 묶음 모두 β < 0.3 (8 개 미만 묶음도 · comp1 P · 자유 S · Cl = 4 개씩 · modelc 자유 S = 2 개) 으로 판정한다.
  권고: 이대로 (개정 1 글 그대로 · 더 엄한 쪽 · 결과 전) — 원소별 판정으로 바꾸려면 지금 (G6 를 재기 전) 정한다.
- **옛 런의 러너 판** — 08-25 판은 git 에 없다 → `5fcea55e6` (가장 이른 판 · 드라이버 줄 같음) 을 '그때 러너 판' 으로 받을까.
  권고: 받는다 (§5 · 원장 계보와 맞다) · 결과 기록에 그 한계를 같이 적는다.
- **G1b 1.5 Å 와 1000 K** — 열 진동 꼬리만으로 넘을 수 있다 (합성 1000 K 꼴 · 자유 음이온 σ 0.32 Å/성분 · modelc 1,000 프레임 → 최대 1.594 Å ·
  회전 · 바꿈 0). 도구는 진동과 홉을 못 가르고 넘은 원자-프레임 수 · 가장 긴 연속만 진단으로 적는다.
  권고: 카드 값 그대로 (결과 전 · 1000 K 가 G1b 로 멈추면 그 T 는 G5 '못 함' — 개정 1 Q7 의 '600 K 만 비교' 길과 같다).

## 8. 결과 · 블록 1 (12-06)

- **블록 0 끝 (12-06 · kgy)** — (a') ①–⑤ 통과 (도구 지문 `49321ebc…` · selftest 336 · 분석 env sa312 = Python 3.12.16 · site-analysis 1.11.0) · (b) ⑥ run_meta 없음 ✓ · ⑦ gabia 27/27 · ⑨ kgy 사본 27/27 · ⑩ 설정 대조 **9/9 일치** (`provenance_verified (pre-run_meta)` · 600 K 2,000 · 800 · 1000 K 1,000 프레임 · 러너 `5fcea55e6`) → `~/work/runs/tetra_site_2026_12_01/modelc_settings_block0.json` · 값은 안 냈다.
- **블록 1 = 단계 1 만** (카드 '4': comp1 600 K 시드 3 런 → G6 · G4 → 단계 2) · 세 시드를 tmux 셋에 나란히 (카드 어림은 '둘씩' · kgy 가 비어 셋 · 52 원자 UMA 한 런 ≈ 2 GB) · 시드마다 락 (`/tmp/highT_reseed_comp1_s<N>.lock`) · 로그 `<OUT>/logs/run_s<N>.log` · worktree 커밋을 `<OUT>/logs/worktree_commit.txt` 에 (새 런 settings 의 `--runner_commit`).
- 감시 = `tools/ionic/watch_tetra_c1_kgy.sh` (서버매니저 ⑤ 꼴 · selftest 29/29 · 음성 포함 · 변이 4 빨강) — 끝 판정 (결과 전): 런마다 msd.json + aimd_results (T · prod 200 · dt 2 · save 100 · 프레임 2,000) + traj 프레임 2,000 + T600/run_meta.json 사본 → '완주 3/3' → g6 · occupancy · D 는 안 읽는다.
- 블록은 이 세션에서 가짜 HOME (nvidia-smi · tmux · sleep 대역) 으로 먼저 돌렸다: 양성 (띄움 명령 셋 · 첫 화면) · 음성 GPU 사용 중 → 멈춤 · 음성 런 폴더 있음 → 멈춤.

- ⚠ 12-06 첫 실행은 ① 에서 멈췄다 — GPU 에 다른 사람 화면 앱 (twin 둘 · Xorg · gnome-shell) 과 작은 python 둘 (306 MiB 씩) · 합 3,861 MiB · 29 % · 그리고 kgy 는 프로세스별 조회가 막혀 있다 (`Process-level GPU information is restricted` · rc 1) — 그 줄이 0 이 아니어서 이유를 찍기 전에 멈췄다 (가짜 시험의 대역이 늘 0 을 줘서 못 잡았다). 사용자 12-06 *'난 안쓰고 있어서 그냥 돌리면돼'* → 확인을 'GPU 메모리 ≤ 8,000 MiB' 로 바꾸고 시작 때 표를 `<OUT>/logs/gpu_at_start.txt` 에 남긴다 · 감시는 조회가 막히면 표의 Processes 칸을 읽는다 (selftest 31/31). 아래가 고친 블록이다.

```bash
set +H
W=$HOME/wt_tetra_occ; MAIN=$HOME/lldvar; B=claude/evac-2026-12-02; O=$HOME/work/runs/highT_reseed_traj_comp1; UB=/home/kgy/apps/miniforge3/envs/uma/bin; WS=$HOME/work/runs/watch_tetra_c1_kgy.sh
( echo "== ⓪ 감시 스크립트 받기 (worktree 는 그대로 두고 ~/work/runs 에)" \
 && mkdir -p $HOME/work/runs && git -C $MAIN fetch -q origin $B && git -C $MAIN show FETCH_HEAD:tools/ionic/watch_tetra_c1_kgy.sh > $WS \
 && WT=$(bash $WS --selftest | tail -1) && echo "  $(sha256sum $WS | cut -c1-16) · $WT" && [ "$WT" = "selftest 31/31" ] \
 && echo "== ① 띄우기 전 확인 — GPU 메모리 (다른 사람 화면 앱 옆 · 사용자 12-06 '그냥 돌리면돼') · 같은 이름 tmux · 런 폴더 · 지문" \
 && GQ=$(nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader,nounits) && GU=${GQ%%,*} \
 && echo "  GPU 지금 ${GU} MiB / ${GQ#*, } (MiB · %)" \
 && { [ "$GU" -le 8000 ] 2>/dev/null || { echo "⛔ GPU 메모리가 이미 ${GU} MiB — 8,000 을 넘으면 큰 잡이 있는 것이라 멈춘다"; nvidia-smi | sed -n '/Processes:/,$p'; false; }; } \
 && echo "  8,000 MiB 이하 ✓ (우리 셋 ≈ 6 GB 를 더해도 24 GB 안)" \
 && { [ -z "$(tmux ls 2>/dev/null | grep '^tetra_c1_s')" ] || { echo "⛔ tetra_c1_s* tmux 가 이미 있다"; false; }; } \
 && { [ ! -e $O/comp1 ] || { echo "⛔ $O/comp1 이 이미 있다 — 새 런이 아니다"; false; }; } \
 && ( cd $W && printf '%s\n' "2e11e3c717a377907310d79b96c9e4e1b224e54ded8104d2b9f5641b75a00259  tools/modelc_v3/run_highT_reseed.sh" \
      "88d31fe22e78af544d3c41a5bf584fc38975e0e313a1e47e772d2350eb9fdcb7  tools/modelc_v3/disorder_ensemble_diffusion.py" \
      "9754324ccf5961d8cf71a4033dd141d74e3e28b9ab629ba785e094a210826332  db/structures/comp1_V0_k444.xyz" | sha256sum -c --quiet - ) \
 && echo "  러너 · 드라이버 · V0 지문 ✓" \
 && mkdir -p $O/logs && git -C $W rev-parse HEAD > $O/logs/worktree_commit.txt && nvidia-smi > $O/logs/gpu_at_start.txt \
 && echo "  worktree $(cut -c1-9 $O/logs/worktree_commit.txt) (뒤에 새 런 settings 의 --runner_commit)" \
 && echo "== ② 띄우기 — comp1 600 K · 생산 200 ps · 시드 2 3 4 를 tmux 셋에 나란히 (시드마다 락 · 로그 따로)" \
 && for S in 2 3 4; do tmux new -d -s tetra_c1_s$S "cd $W && export REPO=$W PATH=$UB:\$PATH SYSTEMS=comp1 TEMPS=600 PROD_PS=200 SEEDS=$S OUTROOT=$O LOCK=/tmp/highT_reseed_comp1_s$S.lock && bash tools/modelc_v3/run_highT_reseed.sh 2>&1 | tee -a $O/logs/run_s$S.log" \
      || { echo "⛔ tmux s$S 를 못 띄웠다"; exit 1; }; done \
 && echo "  띄움 — 1 분 기다린 뒤 첫 화면" && sleep 60 && bash $WS $O \
 && echo "✅ 블록 1 띄움" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

## 9. ⏹ 마감 (12-06 · 사용자 '카드대로 닫기')

- **게이트 큐** (kgy tmux `tetra_gate` · `tools/ionic/tetra_site_gate_queue_kgy.sh` 404b21efc · 23:13:26 KST 끝 · 기록 12/12) — comp1 600 K 시드 2 3 4 = G0–G6 (G1b 포함) 통과 · 설정 대조 3/3 · modelc 옛 아홉 = occupancy 멈춤 (G1b 여덟 · 1000 K 시드 2 는 G1 + G6 못 지남). G1b 최대 거리 600 K 1.60–1.71 · 800 K 1.72–1.94 · 1000 K 1.90–2.11 Å (게이트 기록 · 이 도구는 진동 꼬리와 회전 · 홉을 못 가른다).
- **사용자 결정 (12-06 · AskUserQuestion)** — '카드대로 닫기 (Recommended)': 단계 2 (comp1 800 · 1000 K) 안 돌림 · 새 G1b 정의 카드 안 만듦 · kgy 는 다른 일로.
- **판독 (한 번 · 23:53 KST)** — 런 12 (비교에 듦 3) · 600 · 800 · 1000 K 모두 '⛔ 못 함 (G5 — 통과 시드 < 2)' · 값 없음 · 판독 기록 `~/work/runs/tetra_site_2026_12_01/readout_2026_12_06.json` (sha256 앞16 `8b02960852bfc9ce`).
- **기록** — 마감 `db/properties/li_tetra_site_occupancy_closed_2026_12_06.json` (허용 · 금지 서술 · 재개 조건 없음 · 교훈) · 결정 `D-2026-12-06-li-tetra-site-occupancy-closed` (active) · 카드 키 `⏹_마감_2026_12_06`. kgy 자료는 지우지 않는다.
- **교훈** — '최대 ≤ 문턱' 게이트는 표본 수에 민감하다: 결과 전 합성 시험은 1000 K 꼴 하나였는데 600 K (2,000 프레임) 에서도 넘었다. 다음 카드는 결과 전에 모든 온도 · 실제 프레임 수로 넘을 확률을 재거나 문턱을 표본 수와 묶는다.
