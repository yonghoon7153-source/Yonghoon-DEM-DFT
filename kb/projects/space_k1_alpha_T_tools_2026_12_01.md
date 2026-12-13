---
title: 우주 K1 α(T) 결과 전 도구 — 드라이버 NPT 경로 · 계획 · 환경 지문 · 판독 · 게이트 (계산 0 건)
date: 2026-12-01
updated: 2026-12-09
tags: [우주배터리, space-battery, K1, thermal-expansion, npt, mtk, uma, results-before, tools]
status: 도구 결과 전 커밋 (카드 §8 2 단계) · 개정 3 (열린 선택 일곱 + Q23 · Q14 규칙 · 두 번 다 떨어지면 캠페인 멈춤) · 개정 4 (FD 반영 — 과도 판정 W 30 ps · 기준 구간 10 ps 고정 블록 · Student-t · 파일럿 20 + 120 ps · 봉인 전 합성 문 · G-mode 293.15 K NVT · 남은 15 결정) 반영 · 실제 MD 0 건 · 0 단계 전 · 미정 0
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: single-source
---

# 우주 K1 α(T) 결과 전 도구

> 카드 `db/properties/space_k1_lpscl_alpha_T_estimand_2026_12_01.json` (결정 `D-2026-12-01-space-k1-lpscl-alpha-t` · active) §8 2 단계.
> 2026-12-01 저녁 개정 3 (`⏩_개정_3_열린_질문_일곱_2026_12_01`) — 사용자 '권고대로' 로 Q1 · Q2 · Q3 · Q5 · Q12 · Q14 · Q21 결정 (Q14 는 미리 정한 규칙) ·
> 그때 도구의 결정 id 핀이 틀린 것을 잡았다 (줄인 id `D-2026-12-01-space-k1-alpha-t` <!-- lint-skip-path --> 를 쓰고 있었다 · 원장에 없다) → 원장 id 로 고치고 봉인 전 결속 검사를 넣었다
> (id 가 순서 시드 · 속도 시드의 소금이라 섞은 순서가 바뀌었다 · 런 0 건이라 영향 없음).
> 같은 저녁 고침 (`⟲_고침_2026_12_01_저녁` · 사용자 '권고대로' · 개정 3 비준 전): Q14 읽기를 '333.15 K 런만 결측으로 건너뜀' 에서
> **α(T) 캠페인 전체 멈춤** 으로 (파일럿 뒤의 어떤 잡도 시작하지 않는다 · 기록 'campaign stopped — pilot transient not settled (Q14)' · 다음은 새 사용자 결정) ·
> 새 Q23 (과도 판정의 SE = 끝 창 블록 SE) 을 결정으로 더했다.
> 두 번째 고침 (`⟲_고침_2_2026_12_01_저녁` · 사용자 '권고대로'): Q23 문턱 = **|Δ| ≤ 2√2 × SE_끝** (두 평균의 차에 2 SE · 지시 문구 '2 ×' 를 사용자가 2√2 로 확인) ·
> 파일럿 생산 60 → **80 ps** (20 + 80 = 100 ps · 10,001 줄 · 버림 40 뒤 6,000 점 = 창 최소 4,000 + 여유 2,000 · 봉인 전에 여유를 검사한다).
> 2026-12-01 개정 4 (`⏩_개정_4_FD_반영_2026_12_01` · 결정 `D-2026-12-01-space-k1-lpscl-alpha-t-amend4` active · 사용자 '권고대로해' ·
> 처분표 `kb/reviews/claude_FD_reconcile_space_k1_alpha_T_amend3_2026_12_01.md`) — 개정 3 의 Q23 · 파일럿 길이 · §4 G-mode 프레임 온도를 덮는다:
> 과도 판정 = 버림 뒤 **첫 창 대 끝 창 (W 30 ps)** · 잣대 SE 는 첫 창 뒤 기준 구간 [D + W, 끝] 을 **10 ps 고정 블록** (끝에 맞춤 · 앞 나머지 버림) 으로 ·
> **t_{0.975, K−1} · √2 · SE_W** · K < 4 → 창이 모자라다 · 파일럿 **20 + 120 ps** (14,001 줄) · 두 번째 판정도 같은 궤적 (Q14 그대로) ·
> 봉인 전 **합성 문** (τ_V 2 ps 거짓 멈춤 ≤ 3 % · 1.5 % 경사 첫 판정 통과 ≤ 3/30 · 못 내면 봉인 거부) · G-mode 부피 고정 NVT **253.15 · 293.15 · 333.15 K** ·
> 남은 열린 선택 15 를 권고값 그대로 결정 · 봉인 전에 원장의 결정 셋 (본 · 개정 3 · 개정 4) 이 active 인지 본다.
> 카드 원문과 덮어쓰는 다섯 키 (`⏩_개정_1_EY_반영` · `⏩_사용자_결정` · `⏩_개정_2_FA_반영` · `⏩_개정_3_열린_질문_일곱` · `⏩_개정_4_FD_반영`) 를 코드로 옮겼다. 충돌하면 카드가 이긴다.
> **계산 0 건** — UMA · fairchem 이 이 컨테이너에 없어서 시험은 전부 합성 자료 · 가짜 QE 출력 · **조화 상자 계산기** 위에서 돌았다
> (카드 G0 ② 가 말한 '싼 계산기 · 조화 결정'). EMT 는 Li · P · S · Cl 을 못 받고, LJ 는 G3 에 필요한 등온 B_T 를 식으로 주지 않아서
> 시험에 쓰지 않았다 (드라이버는 `--calc lj` 도 받는다).

## 1. 파일

| 파일 | 하는 일 | sha256 (커밋 시점) |
|---|---|---|
| `tools/space/k1_alpha.py` (새 파일 · 개정 4 반영) | 봉인 계획 (실행 목록 · 섞은 (T, 배치) 순서 · 멈춤 순서 ①② · 상한 450 GPU-h · 속도 시드 규칙 · 비용 어림) · 봉인 전 검사 (원장 결정 셋 active · 카드 개정 3 · 4 결속 · 파일럿 여유 · 합성 문) · 환경 지문 · 판독 (블록 평균 · 가중 최소제곱 · σ 규칙 · 곡률) · 과도 판정 (FD) · G1–G9 · 유연 셀 · 상한 멈춤 · 잠정 기록 | `699ae43fb96bf47ccb871dda616632841ad627fcc8b811fadd9b0691c0a46ca9` |
| `tools/modelc_v3/disorder_ensemble_diffusion.py` (확장) | `--k1 queue · run` — 등방 MTK NPT (`--ensemble npt_mtk_iso`) · 전체 셀 MTK (`npt_mtk_full` · C4) · Langevin NVT (C2 · G-mode) · thermo · 결정적 속도 시드 · 잡마다 지문 대조 · 0 단계 잡 (G1 EOS · G9 포논 · G-mode 입력 · 담금질) · G2 재시도 · 연장 · 상한 멈춤 · 큐 잠금. 옛 경로 (Langevin · MSD · 아레니우스) 는 그대로 — 옛 selftest 15 개 그대로 통과. 개정 4: G-mode 묶음 → 런 표를 `k1_alpha.GMODE_SOURCES` 에서 읽는다 (NVT 세 온도 + 파일럿 · 판독과 같은 표) | `88d31fe22e78af544d3c41a5bf584fc38975e0e313a1e47e772d2350eb9fdcb7` |
| `tools/space/k1_alpha_mutations.py` (새 파일) | 깨기 (변이) 시험 — 게이트 줄을 하나씩 끄고 selftest 가 빨개지는지 (개정 4 뒤 판독 132 · 드라이버 19) | `3477b1970c999768938be9a6c65aaa5f88e1efe56f479fc824ea79b0e7a6417e` |
| `tools/modelc_v3/fit_bm_eos.py` (작은 분리) | `fit_bm3()` 를 main 에서 떼어 냈다 — G1 이 '같은 BM3 맞춤기' 로 부른다. 자유 맞춤 경로의 화면 출력 · JSON 은 떼기 전과 **바이트까지 같다** (합성 8 점으로 대조). 떼면서 고친 것 하나: `--b0p_fixed` 경로는 옛 main 에서 R² 줄의 `popt` 가 정의되지 않아 **늘 죽었다** (재현함) — 그 경로로 나간 숫자는 없다 | `9186dc4eb79b1840bcccddc58eea1e2ac32f57e7efceb722b43410904b20bc87` |

재사용 (고치지 않음): 케이지 = `tools/ionic/tetra_site_occupancy.py` 의 `build_frame` 이상 음이온 틀 '4d' 자리 (둘레 P 4 개 = Morgan 4c ·
comp1 2×2×2 에서 Li 모두 자기 4d 에서 2.32–2.52 Å · 둘째 4d ≥ 5.09 Å · 케이지마다 6 · 32 케이지) · QE 판독 = `tools/doping/generate_dft_inputs.py`
의 `parse_pw_out` · `parse_pw_stress` · 담금질 = 드라이버의 `anneal_relax_config` · `identify_free_anions` · `make_disordered` ·
UMA 체크포인트 기준 = `db/properties/uma_checkpoint_provenance_2026_09_13.json` · G1 의 DFT 값과 8 부피 = `db/properties/eos.json` comp1_v3
(`data_source` 의 `v{096…106}` 을 읽는다 · 손으로 안 적는다) · G8 DFT 입력 = `runs/static_ab/a/scf.in` 승계 (구조 · prefix 만 바꾼다).
블록 평균은 기존 도구에 없어서 새로 썼다 (Flyvbjerg–Petersen + Jonsson 2018 자동 고원 · `tools/ionic/msd_diffusive_check.py` 의
`tau_int_geyer` 는 순수 파이썬 O(n²) 이라 60,000 점 thermo 에 못 쓴다).

## 2. 게이트 → 함수 → 시험

| 카드 | 함수 (`k1_alpha.py`) | 음성 시험 (빨간불 확인) |
|---|---|---|
| G0 ① 운동 항 | `pressure_column_problem` · `g2_run` 압력 | 조화 상자 MTK 궤적에서 virial 만 넣으면 둘 다 잡는다 |
| G0 ② Berendsen | `g3_check` · `settings_problems` | 같은 계산기의 NPTBerendsen 궤적 → B_fluct 수십만 GPa → G3 실패 · 동역학 클래스로도 뺀다 |
| G0 ③ 계단 | `stationarity` (G2) | 0.3 % 계단 → 실패 |
| G0 ④ 아는 기울기 | `wls_line` · `aggregate` | 5×10⁻⁵ K⁻¹ 를 2σ 안에서 12 번 중 ≥ 10 |
| G0 ⑤ 짝 깨짐 | `check_pairing` | 한 배치에 구조 해시 둘 → 판독 멈춤 |
| G0 ⑥ 설정 · 판 | `settings_problems` | 모드 · dt · 바로스탯 감쇠 · 사슬 · 지문 · 속도 시드가 다르면 뺀다 |
| G0 ⑦ 파일럿 ⟨V⟩ | `pilot_readout` | 출력 열쇠 · 글자에 ⟨V⟩ 가 없다 |
| G2 | `g2_run` · `hop_stats` · `hop_flag` | 운동 온도 ±1 % · 원소별 ±3 % · 정상성 · 압력 · PS₄ · 음이온 MSD · 폭주 각각 · 홉 > 문턱 → 표지만 (기울기에서 안 뺀다) · 1.5 ps 이탈은 홉 아님 · 골격 COM 표류를 뺀다 · 333 K 배치 둘 > 20 % → 'partially mobile at 333 K' |
| 결측 · §3 ⑦ | `alpha_per_config` · `campaign_readout` | 창 3 점 → α_c 없음 · 창 한 온도가 배치 둘에서 빠지거나 정상성이 떨어지면 α̅_V 보류 |
| G3 | `g3_check` | 위 ② |
| G4 · 연장 | `extension_decision` | σ_within > 목표 → 연장 (최대 600) → c4 · c5 → '해상도 부족' |
| G5 | `g5_check` | 엇갈림 → c4 · c5 → '배치 의존' + 머리값 σ = σ_between |
| G6 | `g6_check` | NVT 길 1.6 배 → 보류 · 중심 부피 = ⟨V⟩_NPT(293 K) (결정 `c2_volume_A3`) |
| G7 | `g7_check` | σ_between 포함 2σ 밖 → '크기 미수렴' 표지 |
| G8 | `g8_grid` · `g8_choose_M` · `g8_dft_input` · `g8_table` · `g8_evaluate` | σ(βΔU) > 2 → 'non-perturbative mismatch (inconclusive)' · 겹침 유지 + 공분산 항을 넣은 \|δα\| > 1e-5 → 'G8 fail (UMA bias exceeds threshold)' (다른 이름표) · M < 20 · 간격 < 4 ps · 간격 < 2τ_V → 판정 안 함 · 좌표 · 설정 · SCF 미수렴 → 멈춤 · 부트스트랩 1000 · 시드 고정 |
| G9 | `g9_evaluate` | 아는 γ 에서 R(253) 를 0.0002 안 · 허수 > 1 % → 미정의 · 골격 (S) 허수 하나 → 미정의 · R(253) < 0.9 → 차가운 끝 한 줄 |
| 곡률 · 불연속 | `curvature_rule` | \|c̄\| < 2σ_c → 양 끝 없음 + '판정 안 함' 문장 · 잔차 > 4σ 가 배치 둘 → 보류 |
| 유연 셀 (C4) | `flex_cell_check` | 각 2° → 이름 바꿈 (보고는 한다) · 2σ 유의 아니면 안 넘음 · PS₄ 깨짐 · \|ΔV\|/V 6 % → 머리값 보류 |
| C5 (dt) | `c5_check` | 353 K ⟨V⟩ 0.1 % 차 → 보류 |
| 과도 판정 (개정 2 Q1 · 개정 3 Q14 · 개정 4 FD Q1 · Q2 · Q4 — 개정 3 Q23 을 덮는다) | `transient_check` · `transient_rule` · `transient_tau_flag` · `pilot_readout` · `pilot_apply` · `resolve_run` · `campaign_readout` · 드라이버 `k1_execute` | FD Q1: 정상 궤적 (두 창 평균 같음) → 지남 · 기준 구간 [50, 140] ps K 9 · ν 8 · t 2.306 · SE_ref = sd(블록 평균, ddof 1)/√K · SE_W = SE_ref·√(K·B/W) (손셈과 같은 값 — ddof · 축척 · 끝 맞춤 변이를 잡는다) · 기준 구간 앞 나머지 500 점 (0.01 튐) 을 블록이 안 본다 · \|Δ\| = 3.23 SE_W → 지남 · 3.29 → 떨어짐 (문턱 t·√2 = 3.26 — 정규 2 (2.83) · ν = K (3.20) 를 가른다) · 버림 뒤 60 ps → K 3 → '창이 모자라다' · NaN → 지나지 않음 (다른 까닭) · FD Q2: 140 ps 파일럿 버림 40 뒤 10,000 점 K 7 · ν 6 · 끝 줄 하나 모자라면 K 6 (앞 999 점 버림) · 100 ps 파일럿 버림 40 뒤 K 3 → '창이 모자라다' · 30 ps 까지 남는 1.5 % 경사 (140 ps · 시드 0–29) → 첫 통과 0 · 둘째 28 · 멈춤 2 (처분표 V2 와 같다) · τ̂_V > 2.5 ps (τ_V 8 ps 합성 → τ̂ 4.4) → 기록만 (판정 블록 10 ps 그대로 · 계획 `transient_tau_flag` · 판독 flags · 머리값 그대로) · Q14 (그대로): 과도 없음 → 버림 20 · 40 ps 까지 남는 과도 → 버림 두 배 한 번 (40 ps) 뒤 통과 · 모든 런 eq 40 · 끝까지 가는 과도 → 두 번 다 실패 → 캠페인 멈춤 (세 번째 판정 · 더 늘리기 없음) · 멈추면 계획에 `campaign_stop` 만 (버림 · t_prod 없음) · 파일럿 뒤 잡을 하나도 안 푼다 · 판독은 α 숫자 없이 'campaign stopped …' · 큐는 장부 · 런 폴더를 안 건드리고 `k1_stop.json` · 버림이 두 배면 τ_V · σ_V 를 40 ps 뒤에서 잰다 |
| 합성 문 (개정 4 FD_합성_문 · 봉인 전) | `synthetic_gate` · `seal_plan` · CLI `synth-gate` | 과도 없는 140 ps 파일럿 1,000 번 (τ_V 2 ps · σ 0.1 % · 시드 = 개정 4 결정 id sha256 앞 8 자리) 캠페인 멈춤 8 (0.8 %) · 경사 0 · 28 · 2 → 지남 (≈ 0.4 s) · 기준 구간 블록 2 ps 판정이면 멈춤 10.2 % → 못 지남 · 경사 0 (과도 없는 30 번) → 첫 통과 26/30 → 못 지남 · 문이 떨어진 결과 → 봉인 거부 |
| G-mode (§4 · 개정 3 Q12 · 개정 4 FD Q5) | `gmode_decide` · `GMODE_SOURCES` · `build_roster` · 드라이버 `k1_job_gmode` | 네 묶음 (부피 고정 NVT 253.15 · 293.15 · 333.15 K + 파일럿 333.15 K · 묶음마다 프레임 10) · 293 묶음 없음 → 모드 안 정함 · 293 은 두 끝이 아니다 (묶음 평균 0.003 달라도 두 끝 차 0 → turbo) · 293 프레임 하나 0.02 → default (최대 규칙에 든다) · 봉인 목록에 NVT 세 런 (DFT V₀ × 8 · 5 + 5 ps · 담금질 전) · 드라이버 큐 G-mode NVT 셋 · gmode_eval 40 행 |
| 결속 · 봉인 전 검사 (개정 3 · 4) | `decision_binding_problem` · `decisions_binding_problems` · `card_amend_problem` · `card_fd_text_problem` · `pilot_margin_problem` · `seal_plan` | 옛 줄인 결정 id → 원장에 없음 → 봉인 거부 · 개정 4 결정이 proposed · 원장에 없음 · amends 에 본 결정 없음 → 봉인 거부 · 미정 하나 → 봉인 거부 (결과 뒤 손잡이) · 카드 (개정 3 ∪ 4) 에 없는 Q 를 결정 → 문제 · 개정 4 칸 값 글자 ≠ 도구 값 → 봉인 거부 · 개정 3 · 4 가 같은 Q → 문제 · 'FD_…' 규칙 키 (FD_Q24_…) 는 Q 로 안 센다 · FD 글자 (W = 30 ps · G-mode 세 온도) 가 도구 상수와 갈라짐 → 문제 · G8 이름표 넷이 카드 문구와 글자 그대로 · 100 ps 파일럿 → '파일럿이 짧다' (카드 글자 핀보다 먼저) · 여유 경계 20 + 90 ps (K 4) 지남 · 20 + 89.99 ps (K 3) 막음 |
| 상한 멈춤 | `cap_check` · `campaign_readout` · `canonical_path_guard` | 누적 + 견적 > 450 → 새 런 없음 · ① 미완이면 α̅_V 없음 · '미완결 · 잠정 (비준 불가 · 머리값 아님)' · `canonical_registry.json` 이면 어디든 안 쓴다 |
| 환경 지문 (FA Q7) | `collect_fingerprint` · `check_or_init_reference` | ASE · torch · 체크포인트 · 드라이버 sha 가 첫 잡과 다르면 거부 · 첫 잡을 밝히지 않으면 기준을 안 만든다 · 체크포인트가 원장과 다르면 · 도구가 커밋된 판이 아니면 (UMA 본 런) 거부 · 큐가 도는 사이 바뀌면 다음 잡에서 거부 |
| MTK 클래스 | `require_mtk` | IsotropicMTKNPT 를 지운 ASE → 아무 잡도 시작 안 함 (장부 비어 있음) |

드라이버 쪽 시험 (조화 상자 · 52 원자 · 아주 짧은 길이로 줄인 계획): 큐가 봉인 순서대로 · 담금질 검사 (PS₄ · 음이온 MSD · FIRE 수렴 · 시도 수) ·
thermo 총압 = P_pot + 2E_kin/(3V) · 등방 MTK 셀 모양 유지 · 같은 (run_id, attempt) → thermo 바이트 같음 · G2 실패 → 새 시드 한 번 → 결측 ·
`--ensemble` 불일치 · 순서 밖 · ① 전 ② 블록 · 봉인과 다른 계산기 · 옛 경로에 NPT · 같은 루트에 두 번째 큐 → 거부 · 죽은 연장은 덧붙은 줄을 잘라 내고 잇는다 · 드라이버 출력 (EOS · 포논 npz · G-mode ·
run_summary) 을 판독 함수 · CLI 가 그대로 읽는다.

## 3. 실제 단계 순서 (봉인 순서 그대로 · 기계 중립)

봉인 순서 (`plan seal` · 시드 = 결정 ID sha256 앞 8 자리 = 958228948 · Q19 · 개정 3 때 id 를 원장 id 로 고쳐 바뀌었다 · 개정 4 는 293.15 K NVT 런 하나를 0 단계에 더했을 뿐 섞은 순서는 그대로):

- **① (최소판)** G1 EOS → G9 포논 → G-mode NVT 253.15 · 293.15 · 333.15 K (개정 4 FD Q5) → 담금질 c1 · c2 · c3 → **파일럿 c1 333.15 K (20 + 120 ps · 개정 4 FD Q2)** → G-mode 판독 (NVT 세 온도 + 파일럿 · 프레임 각 10) →
  주 창 15 런 (섞은 순서: c3 333 → c3 313 → c2 273 → c1 273 → c1 293 → c3 293 → c3 273 → c2 333 → c1 333 → c1 253 → c2 293 → c2 313 → c1 313 → c3 253 → c2 253) →
  G8 UMA 253 · 333 (52 원자) → G8 DFT (외부 · QE GPU) → C1 ±0.2 GPa → C2 네 런
- **②** 바깥 6 런 (c3 233 → c1 233 → c2 233 → c2 353 → c1 353 → c3 353) → 담금질 3×3×3 → C3 두 런 → C4 → C5 → 담금질 c6 → C6 두 런

카드 §4c 의 '0 단계 → 담금질 → 주 창' 과 다른 곳 하나: 파일럿이 c1 을 쓰므로 담금질이 파일럿보다 앞선다 (G-mode NVT 는 DFT V₀ × 8 이라 담금질 전).

비용 어림 (도구 `cost_estimate` · 봉인 계획의 `cost_estimate_gpu_h` · §4c 가운데 35 ps/h · t_prod 300 ps · 버림 20 ps · 판정 · 상한 검사에 안 쓴다 —
큐는 잡마다 `estimate_gpu_h` 로 다시 잰다): 0 단계 3.06 (G1 0.5 · G9 1.5 · G-mode 판독 0.2 · G-mode NVT 세 런 각 0.29) · 파일럿 4.00 · 담금질 4.29 ·
① 185.6 · ② 138.4 · 합 324.0 GPU-h. 개정 4 가 더한 몫 = 파일럿 +40 ps (≈ +1.14) · 293.15 K NVT 10 ps (≈ +0.29) ≈ +1.4 GPU-h (상한 450 의 약 0.3 %).

단계 사이의 결정 (큐는 결정이 없으면 멈춘다 · `k1_alpha.py plan decide` 또는 판독의 `--apply`):

| 언제 | 결정 열쇠 | 무엇으로 |
|---|---|---|
| G1 EOS 뒤 | `g1` | `k1_alpha.py g1 --points <R>/g1/eos_points.json --apply` — 떨어지면 MD 를 던지지 않는다 (카드 개정) |
| 파일럿 뒤 | `t_prod_ps` · `discard_ps` · `throughput_ps_per_h_416` · (`transient_tau_flag` · `campaign_stop`) | `k1_alpha.py pilot --run_dir <R>/runs/pilot_c1_T333.15 --apply` — 개정 3 Q14 · 개정 4 FD Q1: 첫 판정 (버림 20 · 첫 창 [20, 50] · 기준 구간 [50, 140] ps) 이 떨어지면 같은 파일럿 궤적에서 버림 40 ps 로 한 번 더 · 그래도 떨어지면 `campaign_stop` 만 적는다 (버림 · t_prod 를 안 쓴다 · 큐는 파일럿 뒤의 어떤 잡도 시작하지 않는다 · 다음은 새 사용자 결정) · τ̂_V > 2.5 ps 면 `transient_tau_flag` (기록만) |
| G-mode 판독 뒤 | `inference_mode` | `k1_alpha.py gmode --eval <R>/gmode/gmode_eval.json --apply` (네 묶음 — NVT 253.15 · 293.15 · 333.15 K + 파일럿) |
| 주 c1 293.15 K 뒤 | `c2_volume_A3` | `k1_alpha.py c2-volume --apply` |
| G8 UMA 뒤 | (DFT 입력) | `g8-inputs --probe` → DFT 5 장 → `g8-table` · `g8 --choose_M` → `g8-inputs --M 20 또는 40` → DFT → `g8-table` → `ledger-add --run_id g8_dft` |
| 판독 | — | `k1_alpha.py readout` → `<R>/k1_readout_provisional.json` (citable false · 정본 레지스트리에 안 쓴다) |

(`<R>` = 캠페인 루트 · 모든 명령에 `--root <R>`.) 기계: 카드 확인 칸 ④ = gabia 하나. 사용자가 새 학교 GPU 서버 (RTX 3090 셋) 로 옮기면
**새 결정** · 새 캠페인 루트 · 그 기계에서 첫 잡 (`--k1_first_job`) 부터 (지문 기준이 기계 · 판을 묶는다 · G1 · G-mode 도 그 기계에서 다시).
도구는 경로를 박지 않는다 — 체크포인트 캐시가 기본 자리 (`~/.cache/fairchem` · `~/.cache/huggingface`) 밖이면 `K1_UMA_CHECKPOINT=<파일>` 로 준다.
서버 붙여넣기 블록은 아직 쓰지 않았다.

## 4. 시험 결과 (커밋 시점)

- `python3 tools/space/k1_alpha.py --selftest` → **221/221** (개정 4 뒤 · ≈ 10 s · 1 스레드 BLAS · 합성 문 포함 — 개정 3 두 번째 고침 뒤에는 185/185)
- `python3 tools/modelc_v3/disorder_ensemble_diffusion.py --selftest` → **48/48** (옛 15 그대로 + K1 33 · ≈ 8 s · 개정 4 뒤에도 48 — 큐 순서 (G-mode NVT 셋) · gmode_eval 40 행 · 묶음 = `GMODE_SOURCES` 로 두 줄을 고쳤다)
- `python3 tools/space/k1_alpha_mutations.py --selftest` → **6/6** (대상이 정확히 한 번씩 · 문법 · 낡은 · 겹친 · 문법 깨진 변이 음성 셋) · 변이 → **94/94 빨강** (판독 78 · 드라이버 16).
  경과: 전수 1 회 (판독 77 · 드라이버 13) 에서 **89/90** — 남은 하나 '계획 계산기' 는 시험이 다른 방어 (환경 지문의 calc 칸) 의 거부로도
  초록이 됐다 → 시험이 그 거부 문장 ('봉인됐다') 을 보게 좁혔다. 그 뒤 더한 것 (큐 잠금 · 죽은 연장 잘라 내기 · 쓸 수 있는 시도 고르기 ·
  ② 블록 순서) 은 새 방어 · 연결이라 **닿는 변이만** 다시 돌렸다 (드라이버 16 전부 — k1_main 길을 감쌌기 때문 · 판독 1 · 마지막 고침 뒤 4):
  전부 빨강. 판독 게이트 77 의 대상 함수는 전수 뒤에 안 바뀌었다 (CLAUDE.md 2026-11-24 변이 범위 규칙 · 줄인 판단을 여기 적는다).
  개정 3 (P2 · 결정 반영 + Q14 + 결속): 새 변이 12 + 고친 함수 (`resolve_run` · `pilot_readout` · `campaign_readout` · `g8_evaluate` 이름표 ·
  드라이버 `k1_execute`) 에 닿는 기존 23 만 다시 → **35/35 빨강** · 하네스 목록은 판독 89 · 드라이버 17 = 106.
  개정 3 같은 저녁 고침 (P2 · Q14 캠페인 멈춤 + Q23 끝 창 SE): 새 변이 12 (판독 10 · 드라이버 2) + 고친 함수 (`transient_check` · `transient_rule` ·
  `pilot_readout` · `resolve_run` · `campaign_readout` · 결속 · 드라이버 `k1_execute`) 에 닿는 기존 29 만 다시 → 결과는 아래 줄 · 하네스 목록은 판독 96 · 드라이버 18 = 114.
  → **41/41 빨강** (새 12 전부 · 기존 29 전부). '버림 한 번만 늘림' 변이는 Q14 시험보다 앞의 ⑦ 파일럿 고정물 (정상 AR1 · τ ≈ 1 ps) 에서 먼저 깨졌다 —
  그 고정물이 이 판에서 두 판정 다 떨어져 멈춤으로 가기 때문이다 (첫 판정 nse 7.8 · 둘째는 고정물이 8000 줄이라 버림 40 뒤 3999 점 < 4000 → '창이 모자라다'.
  드라이버 파일럿은 0 스텝 줄까지 8001 줄 → 4000 점 · 딱 문턱이다 → 두 번째 고침에서 파일럿을 늘려 풀었다). 전수는 안 돌렸다 (P2 · CLAUDE.md 2026-11-24 변이 범위 규칙).
  개정 3 두 번째 고침 (P2 · Q23 문턱 2√2 + 파일럿 80 ps + 봉인 전 여유 검사): 새 변이 3 + 다시 겨눈 2 (`과도 판정` · `Q23 2√2 × SE_끝`) + 닿는 기존 14
  (`transient_check` · Q14 판정 · 파일럿 판독 · `t_prod` · 결속 · 열린 선택) 만 다시 → **19/19 빨강** ('파일럿 생산 80 ps' 변이는 봉인 전 여유 검사가 selftest 첫 봉인에서 막아 crash 로 빨강) · 드라이버 코드는 안 바뀌어서 드라이버 변이는 안 돌렸다 (selftest 48/48 만) ·
  하네스 목록은 판독 99 · 드라이버 18 = 117.
  개정 4 (FD 반영 — 판정 문 (과도 판정 · 합성 문 · 봉인 전 검사) 을 바꿨다 = P0 · P1 범위 → CLAUDE.md 2026-11-24 변이 범위 규칙대로 **전수**):
  옛 Q23 변이 셋 (끝 창 SE · 첫 창 SE · 2√2) 은 그 코드가 없어져 FD 변이로 바꿨고 · '과도 판정' · '파일럿 생산 80 → 120 ps' · '파일럿 여유' ·
  '카드 개정 3 결속 → 개정 3 ∪ 4' 는 새 줄로 다시 겨눴다 (넷) · 새 변이 = 판독 36 (FD 판정 11 · Q23 값 4 · 카드 · 원장 결속 8 · 봉인 2 ·
  합성 문 4 · G-mode 3 · τ̂_V 기록 4) + 드라이버 1 (G-mode 묶음 표) → 하네스 목록 판독 132 · 드라이버 19 = 151 · 결과: 전수 1 회 (21 분 · 1 코어) **150/151 빨강** — 남은 하나 'G9 허수 비율' (옛 변이) 은 시험이 약해진 탓이었다: 파일럿 고정물이
  140 ps 로 길어져 selftest 난수 흐름이 바뀌었고 · G9 의 허수 모드 고유벡터가 (무작위 회전으로) 골격 무게 > 0.5 가 되어 골격 규칙이 같이 막았다
  (HEAD 판 도구에 같은 변이를 넣으면 184/185 빨강 — 개정 4 전에는 잡았다). 시험을 Li 만의 모드로 바꿔 비율 규칙만 보게 했고
  (n_framework_imag 0 · 비율 > 1 % 를 같이 본다) · 바뀐 시험이 닿는 G9 변이 넷만 다시 → **4/4 빨강** ⇒ 151/151 (selftest 한 줄 · G9 절만 바뀌었다 — G9 밖 변이의 결과는 그 시험에 안 기대므로 전수를 다시 돌리지 않았다 · 줄인 판단을 여기 적는다). 빨강 가운데 28 은 crash 다 —
  대부분 selftest 첫 봉인에서 봉인 전 검사 (카드 글자 핀 · 파일럿 여유 · 합성 문) 가 거부한 것이다 (예: 'FD 자동 고원 블록' → 합성 문 멈춤 5.5 % ·
  'FD 첫 창 SE 합침' → 경사 첫 통과 30/30 · 'Q23 값' 넷 · 'G-mode 세 온도' → 카드 글자 핀).
- `python3 tools/convention_check.py` → **0 위반** (드라이버의 K1 하위 파서는 `required=True` 를 쓰지 않는다 — 셸 러너 대조가 옛 러너의 필수 인자로 읽어서 · 손으로 거부한다)
- 이 컨테이너는 작은 고유값 문제에서 BLAS 스레드 경합으로 100 배 느렸다 (eigh 156×156 8 번: 2.9 s → 1 스레드 0.03 s). 변이 시험은
  `OPENBLAS_NUM_THREADS=1` 로 돈다 (결과는 같다).
- 별도 탐침 (selftest 아님 · 한 번): 같은 조화 상자 27 원자 30,000 스텝 — MTK B_fluct 19.19 GPa (참 20 · −4 %) · Berendsen 2×10⁶ GPa.

## 5. 결정된 선택 (열린 질문 없음 — 개정 3 여덟 · 개정 4 열다섯)

번호는 `k1_alpha.OPEN_CHOICES` 와 같다. 개정 4 (`⏩_개정_4_FD_반영_2026_12_01` · agy FD Q6 '결과 뒤 손잡이' · P1) 로 남은 15 개
(Q4 · Q6–Q11 · Q13 · Q15–Q20 · Q22) 를 **권고값 그대로** '결정' 으로 올렸다 — 값은 바뀌지 않았다 (카드 개정 4 의 'Q<번호>_' 칸 글자 =
'결정 (권고 그대로) — ' + json(도구 값) + ' · ' + 도구 까닭 · 도구가 봉인 전에 글자 그대로 대조한다). 판독 기록의 `open_choices_pending` 칸은
남지만 비어 있다 · 미정이 하나라도 생기면 봉인하지 않는다 (`card_amend_problem`). 새 선택은 카드 개정 뒤에만 넣는다.

1. **Q1 G8 이름표 (개정 3)** · 개정 2 문구 글자 그대로 (점 추정 > 1e-5 → 'G8 fail (UMA bias exceeds threshold)') · 나머지 둘은 §4 G8 원문 그대로 · 2σ 유의 여부는 따로.
2. **Q2 G8 의 B_T (개정 3)** · C2 의 NVT B_T (G6 과 같은 값).
3. **Q3 대조 런 길이 (개정 3)** · C1 · C3 20 + 200 · C2 20 + 140 · C4–C6 20 + t_prod · G8 UMA 20 + 200 (20 = 버림 · Q14 로 두 배면 같이).
4. **Q4 C5 감쇠 (개정 4)** · 시간 고정 (200 fs · 2 ps) · dt 만 바꾼다.
5. **Q5 C3 · C6 담금질 (개정 3)** · 50 ps.
6. **Q6 C6 온도 (개정 4)** · 창 두 끝 253.15 · 333.15 K.
7. **Q7 G2 재시도 자리 (개정 4)** · 떨어진 런 바로 뒤.
8. **Q8 §3 ⑦ 정상성 셈 (개정 4)** · 재시도로 통과한 시도까지 센다 (보수).
9. **Q9 불연속 셈 (개정 4)** · 잔차 > 4σ 점이 하나라도 있는 배치 수 ≥ 2 (보수).
10. **Q10 골격 허수 모드 기준 (개정 4)** · 고유벡터 무게 Σ_골격 |e|² > 0.5.
11. **Q11 G9 V₀ · 이완 · 변위 · q (개정 4)** · DFT V₀ (구조 파일) · fmax 0.005 eV/Å · 변위 0.01 Å · 2×2×2 에 맞는 q 8 개.
12. **Q12 G-mode 파일럿 프레임 (개정 3)** · 333.15 K — 개정 4 FD Q5 가 빠졌던 가운데 온도를 293.15 K 부피 고정 NVT 런으로 되살렸다 (G-mode = NVT 253.15 · 293.15 · 333.15 K + 파일럿 333.15 K · 판정식 그대로).
13. **Q13 연장 길이 (개정 4)** · t·(σ_within/σ_target)² 를 100 ps 로 올림 (최대 600).
14. **Q14 과도 판정이 떨어지면 (개정 3 · 미리 정한 규칙 · 12-01 저녁 읽기 고침 · 개정 4 FD Q4 그대로)** · 버림을 한 번만 두 배 (20 → 40 ps · 모든 런) · 같은 판정을 한 번 더 (같은 파일럿 궤적 · 새 MD 없음) · 그래도 떨어지면 **α(T) 캠페인 전체 멈춤** — 파일럿 뒤의 어떤 잡도 시작하지 않는다 (주 · 바깥 · G8 · C1–C6 · C3 · C6 담금질 · G-mode 판독) · 기록 'campaign stopped — pilot transient not settled (Q14)' · 다음은 새 사용자 결정 · 더 늘리지 않는다. (옛 읽기 — 333.15 K 런만 결측으로 건너뜀 — 는 카드 ⟲ 줄에 남겼다 · agy 의 '독립 둘째 파일럿' 대안은 넣지 않았다 — 처분표 합성 재현에서 τ_V 1 · 2 ps 에 6.9 · 12.1 %.)
15. **Q15 NVT 런 정상성 (개정 4)** · 같은 규칙을 P_total 에.
16. **Q16 G1 이완 문턱 (개정 4)** · 0.01 eV/Å (미수렴 점이 있으면 G1 판정 불가).
17. **Q17 G8 스냅숏 격자 (개정 4)** · 5 ps (≥ 2τ_V) 격자 40 점 · M = 20 이면 짝수 번째 · 탐침 5 장은 8 번째마다 (두 집합에 다 든다).
18. **Q18 담금질 다시 뽑기 시드 (개정 4)** · c + 1000·k (c3x3 은 33 · c6 은 6 · 스왑 시드는 결정 규칙).
19. **Q19 섞는 순서 시드 (개정 4)** · 결정 ID sha256 앞 8 자리 (사람이 고르지 않는다).
20. **Q20 연장 이어 돌리기 (개정 4)** · 위치 · 운동량 · 셀만 잇고 Nosé–Hoover 사슬 · 바로스탯 운동량은 0 에서 다시 · 버림 없음.
21. **Q21 GPU 셋 (개정 3)** · RTX 3090 × 3 이어도 처음에는 직렬 큐 하나 (잠금).
22. **Q22 '드라이버 판' (개정 4)** · FA Q7 의 '드라이버' 를 MD 드라이버 sha256 과 NVIDIA 드라이버 판 둘 다로 읽었다 (둘 다 대조).
23. **Q23 과도 판정의 통계 (개정 3 에서 정함 · 개정 4 FD Q1 · Q2 가 규칙을 덮었다)** — 지금 규칙 (`transient_check`):
    버림 D 뒤 ln V 에서 **첫 창 (W = 30 ps) 평균 대 끝 창 (W = 30 ps) 평균** · 잣대 SE 는 첫 창 뒤 **기준 구간 [D + W, 끝]** 을
    **폭 B = 10 ps 고정 블록** (끝에 맞춰 K = ⌊구간/B⌋ · 앞 나머지 버림) 으로 — SE_ref = sd(블록 평균, ddof 1)/√K · SE_W = SE_ref · √(K·B/W) ·
    **지남 ⇔ |Δ| ≤ t_{0.975, K−1} · √2 · SE_W** (양측 95 %) · 창 둘이 안 남거나 K < 4 → '창이 모자라다' (지나지 않음) · 첫 창의 SE 는 안 쓴다.
    파일럿 20 + 120 ps (14,001 줄) → 첫 판정 첫 창 [20, 50] · 기준 구간 [50, 140] ps (K 9 · t 2.306 · 문턱 3.26 SE_W) · 두 번째 판정 첫 창 [40, 70] ·
    기준 구간 [70, 140] ps (K 7 · t 2.447 · 문턱 3.46 SE_W). B = 10 ps 는 카드 §3b 사전값 τ_V 상한 2 ps × 4 위 — 파일럿 τ̂_V (`tau_from_block`) 가
    2.5 ps 를 넘으면 (B < 4 τ̂_V) 판독 · 계획에 기록만 한다 (`transient_tau_flag` · 판정은 거짓 멈춤 쪽으로 기울 뿐 · B 를 안 바꾼다).
    옛 판 (개정 3 · 20 ps 창 둘 · |Δ| ≤ 2√2 × 끝 창 블록 SE · 20 + 80 ps) 은 합성 AR1 에서 캠페인 멈춤 τ_V 0.1 · 1 · 2 ps → 2.8 · 11.4 · 18.3 % 였다 (기록값).

**합성 문 (개정 4 `FD_합성_문` · 봉인 전 · selftest)** — `synthetic_gate` 가 이 도구의 `transient_rule` 을 합성 AR(1) (Δt 10 fs · σ 0.1 % ·
φ = (2τ/Δt − 1)/(2τ/Δt + 1)) 위에서 그대로 돌린다. ① 과도 없는 140 ps 파일럿 1,000 번 · τ_V 2 ps → 캠페인 멈춤 ≤ 3 % ② 30 ps 까지 남는
1.5 % 경사 (selftest 의 경사 그대로 · φ 0.9 · 시드 0–29) → 첫 판정 통과 ≤ 3/30. 못 내면 `plan seal` 이 봉인을 거부한다. 잴 때 숫자 (12-01 · 합성만 · MD 0 건):

| 무엇 | τ_V 0.1 ps | 1 ps | 2 ps (문) | 1.5 % 경사 30 번 |
|---|---|---|---|---|
| 도구 문 (시드 = 개정 4 결정 id sha256 앞 8 자리 · `synth-gate --tau 0.1,1,2`) | 0.4 % (4) | 0.7 % (7) | **0.8 % (8) ≤ 3 %** | 첫 통과 **0** · 둘째 28 · 멈춤 2 |
| 처분표 난수 흐름 재현 (rng 7 · τ 0.1 → 1 → 2 차례 · 도구 `transient_rule`) | 1.1 % | 1.1 % | 1.2 % | 0 · 28 · 2 |
| (참고) 기준 구간 블록 2 ps 로 바꾸면 (selftest 음성) | — | — | 10.2 % → 못 지남 | — |
| (참고) 첫 창 SE 를 합치면 (변이 'FD 첫 창 SE 합침') | — | — | 1.9 % | 첫 통과 30 → 못 지남 |
| (참고) agy 안 글자 그대로 (자동 고원 블록 · ν = 블록 수 − 1 · 변이) | — | — | 5.5 % → 못 지남 | 0 · 27 · 3 |

처분표 재현 줄은 처분표 V2 (`kb/reviews/claude_FD_reconcile_space_k1_alpha_T_amend3_2026_12_01.md` · 1.1 · 1.1 · 1.2 % · 0 · 28 · 2) 와 같은 숫자다 —
도구 판정 = V2. 걸린 시간: 문 하나 (1,000 + 30 번) ≈ 0.36–0.39 s (1 CPU · 1 스레드 BLAS) · `plan seal` 전체 ≈ 1.4 s (scipy 읽기 포함).
같은 프로세스에서 다시 부르면 ① 의 셈은 규칙 상수를 열쇠로 담아 둔 것을 쓴다 (문턱 비교는 다시 한다).

## 6. 이 도구들이 못 하는 것

- MD · DFT 를 대신 판정하지 않는다 — 판독 기록은 늘 잠정 (provisional · citable false) 이고 머리값 칸은 모든 보류 이유가 비었을 때만 채운다.
  마감 기록 (카드 §8 5 · `space_k1_lpscl_alpha_T_closed_<날짜>.json`) 은 사람이 비준 뒤 쓴다.
- ASE MTK 사슬은 3N 자유도로 데운다 — 질량 중심 운동량을 0 에서 시작하므로 내부 온도는 T·3N/(3N−3) (416 원자 +0.24 % · 52 원자 +1.9 %).
  thermo 의 T 는 3N 으로 재서 목표와 같다. MTKNPT 는 구속을 안 받아 고칠 수 없다 — 기록만.
- ASE 3.28+ 는 Langevin `fixcm=True` 가 NVT 분포를 엄밀히 표본하지 않는다고 경고한다 (작은 계에서 두드러짐). C2 · G-mode 는 카드대로
  관례 Langevin 을 그대로 쓴다 — 416 원자에서 α_NVT 에 주는 몫은 0.2 % 아래로 어림한다 (어림 · 측정 아님).
- 블록 평균 SE 는 고원이 없으면 하한이다 (`se_warn`). 케이지 틀은 시작 구조에서 한 번 세운다 — 유연 셀이 크게 비틀리면 약해진다.
- 파일럿 과도 판정 (개정 4 FD Q1) 의 거짓 멈춤 ≤ 3 % 는 합성 AR(1) (σ 0.1 % · τ_V 2 ps) 위의 비율이다 — 실제 UMA 파일럿에서 잰 값이 아니다.
  τ̂_V 가 2.5 ps 를 넘으면 10 ps 블록이 짧아 SE 가 작게 나오고 거짓 멈춤 쪽으로 기운다 (기록만 · B 를 안 바꾼다). 작은 과도를 보는 힘은
  실제 잡음 크기에 달렸다 (경사 시험은 σ 0.1 % · φ 0.9 하나뿐) — 잡음이 크면 어떤 규칙이든 작은 과도를 못 본다 (처분표 한계와 같다).
- 비용 어림 (`cost_estimate`) 은 §4c 가운데 가정 (35 ps/h · t_prod 300 ps) 의 어림이다 — 상한 검사는 큐가 잡마다 파일럿 처리량으로 다시 잰다.
- GPU-h 는 벽시계 × `--k1_gpu_share` 다 (공유 점유를 재지 못한다 · 기본 1 = 보수).
- 실험 · 문헌 α 와 대조하지 않는다 (카드 5b · 5c).

관련: `kb/reviews/claude_EY_reconcile_space_k1_alpha_T_card_2026_12_01.md` · `kb/reviews/claude_FA_reconcile_space_k1_alpha_T_card_r2_2026_12_01.md` ·
허브 `kb/projects/space_battery_track_2026_11_29.md` §8.

## ibb 시작 조건 ③ — G0 · VRAM 드라이런 블록 (12-06 · 개정 5)

- ⏹ **12-06 개정 6 으로 이 절은 쓰지 않는다** — ibb 잡 395909 는 자리 대기 (예상 시작 12-08) 라 취소 · 기계 = kgy · 아래 'kgy 시작 조건 ③' 절.
- 기계 배정 = 사용자 위임 12-06 (*'마음대로 하고 … ibb, kgy 쓰겠습니다~ 라고 프롬프트만 주면돼'*) — ibb 는 K1 · kgy 는 ③.
- 잡 `tools/space/k1_g0_vram_ibb.sbatch` (sha256 `289c2838…` · rtx3090 1 장 · CPU 4 · 1 시간) = G0 selftest 둘 (k1_alpha 221 · 드라이버 48 · 다 통과해야 다음) → VRAM 드라이런 `tools/space/k1_vram_dryrun.py` (416 · 1,404 원자 × default · turbo · 10 스텝 · 봉인 함수를 그대로 부른다 · selftest 15/15 · 변이 4 빨강) → `judge` (결과 전 규칙: 416 OOM = ⛔ ibb 불가 · 1,404 OOM = G7 은 gabia (개정 5 미리 선언) · 카드 최대 > 90 % = ⚠).
- 코드 = ibb `~/work/k1_wt` (tools · db · runs/static_ab 만 꺼낸 worktree — k1_alpha selftest 가 `runs/static_ab/a/scf.in` (G8 DFT 틀) 을 읽는다 · tools · db 만이면 FileNotFoundError 로 멈춘다 · 12-06 확인) · 커밋 고정 — 첫 잡 (`--k1_first_job`) 도 이 커밋으로.
- 감시 `tools/space/watch_k1_g0_vram_ibb.sh <JOBID>` (selftest 21/21 · 변이 3 빨강).
- 이 세션 시험: 제출 블록 가짜 HOME (sbatch · squeue 대역) 양성 1 · 음성 2 (worktree 있음 · 같은 이름 잡) · 잡 파일을 CPU 로 끝까지 (G0 실제 통과 · UMA 없음 → VRAM 네 칸 오류 → 판정 '판정 안 함') · 감시가 그 폴더를 읽음.
- ⏭ 다음: 판정 회수 → 개정 5 '남은_시작_조건' 갱신 → 새 캠페인 루트 `plan seal` → 첫 잡 (`--k1_first_job`) · c1–c3 담금질 구조 반입 방법은 그때 정한다 (개정 5 '입력으로 다시 쓴다' · 큐의 담금질 잡을 건너뛰는 길이 아직 없다).

```bash
set +H
R=$HOME/work/Yonghoon-DEM-DFT; W=$HOME/work/k1_wt; B=claude/evac-2026-12-02; J=$HOME/work/ibb_jobs; SB=tools/space/k1_g0_vram_ibb.sbatch
( echo "== ① K1 worktree $W (tools · db · runs/static_ab 만 · 커밋 고정 — 첫 잡도 이 커밋으로)" \
 && git -C $R fetch -q origin $B \
 && { [ ! -e $W ] || { echo "⛔ $W 가 이미 있다 — 지우지 않고 멈춘다"; false; }; } \
 && git -C $R worktree add -q --no-checkout --detach $W FETCH_HEAD && git -C $W checkout -q HEAD -- tools db runs/static_ab \
 && git -C $W log --oneline -1 && echo "  꺼낸 파일 $(cd $W && find tools db runs -type f | wc -l) 개" \
 && echo "== ② 잡 파일 지문 = 검수본" \
 && [ "$(sha256sum $W/$SB | cut -c1-64)" = 289c28382a1c50c3474a20fd1b7023ec21e3fcd422c7cfc219119f5413d911d4 ] && echo "  ✓ 289c2838…" \
 && echo "== ③ 같은 이름 잡이 큐에 없음" \
 && { [ -z "$(squeue -h -u $USER -n k1_g0_vram -o %i 2>/dev/null)" ] || { echo "⛔ k1_g0_vram 이 이미 큐에 있다"; false; }; } && echo "  ✓" \
 && echo "== ④ 제출 (rtx3090 1 장 · CPU 4 · 1 시간 상한 · α 안 냄)" \
 && mkdir -p $J && cd $J && JID=$(sbatch --parsable ${ACCT:+-A $ACCT} $W/$SB) && echo "  제출 JOBID=$JID" \
 && echo "  감시: watch -n 30 'bash \$HOME/work/k1_wt/tools/space/watch_k1_g0_vram_ibb.sh $JID'" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

## kgy 시작 조건 ③ — G0 · VRAM 드라이런 블록 (12-06 · 개정 6)

- 개정 6 (`D-2026-12-06-space-k1-lpscl-alpha-t-amend6-kgy` · 카드 키 `⏩_개정_6_기계_kgy_2026_12_06`) — 사용자 12-06 *'그게 나을듯'* (기계 배정 위임) · ibb 8 장이 다른 사용자 잡으로 차 1 시간짜리 점검이 12-08 까지 밀렸고 kgy 는 ③ 마감으로 비었다. 보고량 · 게이트 · 판정 규칙 · 상한 그대로 · α 런은 kgy 한 기계 · 한 판.
- 잡 = 같은 파일 `tools/space/k1_g0_vram_ibb.sbatch` 를 Slurm 없이 bash 로 (sha256 `559ed810…` · `K1_JOBDIR` · `K1_MACHINE=kgy` · `env_record.json` (시작 조건 ② · ibb Phase 6 과 같은 꼴) · `gpu_at_start.txt`) · 판정 `k1_vram_dryrun.py judge --machine kgy` (selftest 16 · 변이 1 빨강) · 감시 tmux 꼴 `K1_TMUX` (selftest 34 · 변이 2 빨강). K1 봉인 도구 (k1_alpha `699ae43f…` · 드라이버 `88d31fe2…`) 는 안 바뀌었다 — 개정 6 이 붙은 카드로 k1_alpha selftest 221/221.
- 판정 (결과 전 · 개정 5 규칙 그대로 · 기계 이름만): 416 OOM → ⛔ K1 을 kgy 에서 못 돌린다 · 1,404 OOM → G7 은 gabia · 카드 최대 > 90 % → ⚠ — kgy 카드 표본은 다른 사람 화면 앱 몫 (≈ 3.8 GB) 을 포함한다 (그대로 판정 · 돌릴 때의 실제 여유).
- 시작 조건 ① (보정) 은 해당 없음 — kgy 가 A_s3 기준값을 낸 기계다. 담금질 c1–c3 도 새 루트의 큐가 만든다 (개정 5 의 'kgy 에서 끝난 0 단계 기록' 은 저장소에서 찾지 못했다 — 카드 개정 6 '⚠_개정_5_문구_대조').
- 이 세션 시험 (가짜 HOME · nvidia-smi 대역 · 짧은 소켓 tmux · 로컬 저장소 = origin): 양성 1 — 띄움 → G0 실제 통과 (221 · 48) → fairchem 없음 → VRAM 넷 오류 → '판정 안 함' · env_record machine kgy · 끝나면 창 닫힘 · 음성 3 — GPU 9,500 MiB (①) · worktree 있음 (②) · 잡 파일 지문 다름 (③) 에서 각각 멈춤.
- ⏭ 판정 회수 → 카드 개정 6 시작 조건 갱신 (env_record → 첫 잡 런 장부 첫 줄) → kgy 새 캠페인 루트 `plan seal` → 첫 잡 (`--k1_first_job` · 직렬 하나).

```bash
set +H
B=claude/evac-2026-12-02; MAIN=$HOME/lldvar; W=$HOME/work/k1_wt; D=$HOME/work/runs/k1_g0_vram_kgy; SB=tools/space/k1_g0_vram_ibb.sbatch; WT=tools/space/watch_k1_g0_vram_ibb.sh; PY=/home/kgy/apps/miniforge3/envs/uma/bin/python
( echo "== ① kgy 지금 — GPU 메모리 (다른 사람 화면 앱 옆 · 8,000 MiB 넘으면 큰 잡이 있는 것이라 멈춘다) · tmux · 폴더" \
 && GQ=$(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits) && GU=${GQ%%,*} && echo "  GPU ${GU} / ${GQ#*, } MiB" \
 && { [ "$GU" -le 8000 ] 2>/dev/null || { echo "⛔ GPU 메모리가 이미 ${GU} MiB"; nvidia-smi | sed -n '/Processes:/,$p'; false; }; } \
 && { ! tmux has-session -t k1_g0 2>/dev/null || { echo "⛔ tmux k1_g0 이 이미 있다"; false; }; } \
 && { [ ! -e $D ] || { echo "⛔ $D 가 이미 있다 — 새 시험이 아니다"; false; }; } && echo "  ✓" \
 && echo "== ② K1 worktree $W (tools · db · runs/static_ab 만 · sparse 안 씀 · 커밋 고정 — 첫 잡도 이 커밋)" \
 && { [ "$(git -C $MAIN config --get core.sparseCheckout)" != true ] || { echo "⛔ 공용 git 설정에 core.sparseCheckout=true 가 남아 있다"; false; }; } \
 && { [ ! -e $W ] || { echo "⛔ $W 가 이미 있다 — 지우지 않고 멈춘다"; false; }; } \
 && git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --no-checkout --detach $W FETCH_HEAD \
 && git -C $W checkout -q HEAD -- tools db runs/static_ab && git -C $W log --oneline -1 \
 && echo "  꺼낸 파일 $(cd $W && find tools db runs -type f | wc -l) 개" \
 && echo "== ③ 잡 · 감시 · 드라이런 · K1 도구 · 드라이버 지문 = 검수본" \
 && ( cd $W && printf '%s\n' "559ed810fb9733f11fb1c5ae1c5046eb6f83f54bee37cd1590f847c4560d5f9a  $SB" \
      "9f37d0b47e4ad7eb28e4c07be7e9291640a971f6da2d40197898aa21da7a6fce  $WT" \
      "c9f2f9d681309aff473b609b5358749b42fa292fa0a2052af48321b3542942e2  tools/space/k1_vram_dryrun.py" \
      "699ae43fb96bf47ccb871dda616632841ad627fcc8b811fadd9b0691c0a46ca9  tools/space/k1_alpha.py" \
      "88d31fe22e78af544d3c41a5bf584fc38975e0e313a1e47e772d2350eb9fdcb7  tools/modelc_v3/disorder_ensemble_diffusion.py" | sha256sum -c --quiet - ) \
 && echo "  ✓ 다섯" \
 && echo "== ④ 띄우기 — tmux k1_g0 (GPU 1 장 · CPU 4 · G0 둘 → VRAM 넷 → 판정 · α 안 냄 · 끝나면 창이 닫힌다)" \
 && mkdir -p $HOME/work/runs && tmux new -d -s k1_g0 "K1_WT=$W K1_JOBDIR=$D K1_MACHINE=kgy PY=$PY bash $W/$SB > $D.log 2>&1" \
 && echo "  20 초 뒤 첫 화면" && sleep 20 && K1_TMUX=k1_g0 K1_JOBDIR=$D bash $W/$WT kgy \
 && echo "✅ 띄움 — 감시: watch -n 30 'K1_TMUX=k1_g0 K1_JOBDIR=\$HOME/work/runs/k1_g0_vram_kgy bash \$HOME/work/k1_wt/$WT kgy'" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

ibb 쪽 (사용자 · 대기 중인 잡 취소 · 계산 0):

```bash
set +H
scancel 395909; sleep 2; sacct -j 395909 -X -n -o JobID,State | head -1; squeue -h -u $USER -o '%i %j %T' | grep -w 395909 && echo "⛔ 395909 가 아직 큐에 있다" || echo "✅ 395909 큐에 없음"
```

## kgy 봉인 · 첫 잡 블록 (12-07 · 개정 6 · 시작 조건 ②③ 끝 뒤)

- 시작 조건 ②③ 은 카드 키 `⏩_개정_6_시작_조건_②③_kgy_2026_12_07` (G0 221 · 48 · env_record `b160fbc9…` · VRAM 416 · 1,404 fits · 카드 최대 98 % ⚠).
- 코드는 시작 조건 ③ 을 지난 worktree `~/work/k1_wt` 그대로 (`2b87799e` · 바꾸지 않는다 — 봉인의 카드 해시가 이 판의 카드를 묶는다). 감시만 `~/work/runs/watch_k1_queue.sh` 로 따로 받는다 (`tools/space/watch_k1_queue.sh` `44f53041…` · selftest 29 · 변이 3 빨강 · 부피 · 압력 · 에너지 값은 안 낸다).
- 순서: ① GPU · tmux · 새 루트 → ② worktree 판 · 지문 셋 → ③ 감시 받기 → ④ 지문 미리 보기 (UMA 체크포인트가 하나로 찾아지고 원장 기준 `07068e9c…` 와 같아야 · torch · fairchem · 도구 커밋 — 큐가 시작 때 하는 검사를 봉인 전에 먼저) → ⑤ `plan seal` · `plan check` → ⑥ 첫 잡 `--k1 queue --k1_first_job` (tmux `k1_q` · 로그 `<루트>/logs/queue_first.log`).
- 첫 잡이 하는 일: G1 EOS → G9 포논 → 첫 MD (G-mode NVT 253.15 K) 앞에서 'G1 통과 결정이 없다' 로 스스로 멈춘다 (resolve_run · MD 는 G1 결정 뒤). 그다음 = `k1_alpha.py g1 --root <루트> --points <루트>/g1/eos_points.json --apply` (결과 전 규칙) → 큐 다시 (`--k1_first_job` 없이).
- 이 세션 시험 (가짜 HOME · 2b87799e worktree · nvidia-smi 대역 · 짧은 소켓 tmux): 양성 — 봉인 실제 (해시 · 카드 해시 맞음) · 큐는 UMA 가 없어 '환경 지문 문제' 로 스스로 거부 → 감시 끝 줄에 그 이유 (④ 를 넣기 전 판) · 음성 — `~/work/runs` 없음 (③ 에서 멈춤 → 블록에 mkdir 를 넣음) · 루트 있음 (①) · 지문 문제 (④ — 봉인 · tmux 전).

```bash
set +H
W=$HOME/work/k1_wt; R=$HOME/work/runs/k1_alpha_kgy_2026_12_07; MAIN=$HOME/lldvar; B=claude/evac-2026-12-02; PY=/home/kgy/apps/miniforge3/envs/uma/bin/python; WS=$HOME/work/runs/watch_k1_queue.sh
( echo "== ① kgy 지금 — GPU 메모리 (8,000 MiB 넘으면 큰 잡이 있는 것이라 멈춘다) · tmux k1_q 없음 · 새 루트" \
 && GQ=$(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits) && GU=${GQ%%,*} && echo "  GPU ${GU} / ${GQ#*, } MiB" \
 && { [ "$GU" -le 8000 ] 2>/dev/null || { echo "⛔ GPU 메모리가 이미 ${GU} MiB"; nvidia-smi | sed -n '/Processes:/,$p'; false; }; } \
 && { ! tmux has-session -t k1_q 2>/dev/null || { echo "⛔ tmux k1_q 가 이미 있다"; false; }; } \
 && { [ ! -e $R ] || { echo "⛔ $R 가 이미 있다 — 새 루트가 아니다"; false; }; } && echo "  ✓" \
 && echo "== ② 코드 = 시작 조건 ③ 을 지난 worktree 그대로 (2b87799e · 바꾸지 않는다) · 봉인 도구 · 드라이버 · V0 지문" \
 && [ "$(git -C $W rev-parse HEAD)" = 2b87799e05f312e31b0a8b150bf2de1057e4a8a5 ] && [ -z "$(git -C $W status --porcelain --untracked-files=no -- tools db)" ] \
 && ( cd $W && printf '%s\n' "699ae43fb96bf47ccb871dda616632841ad627fcc8b811fadd9b0691c0a46ca9  tools/space/k1_alpha.py" \
      "88d31fe22e78af544d3c41a5bf584fc38975e0e313a1e47e772d2350eb9fdcb7  tools/modelc_v3/disorder_ensemble_diffusion.py" \
      "9754324ccf5961d8cf71a4033dd141d74e3e28b9ab629ba785e094a210826332  db/structures/comp1_V0_k444.xyz" | sha256sum -c --quiet - ) && echo "  ✓ 2b87799e · 지문 셋" \
 && echo "== ③ 감시 스크립트 받기 (worktree 는 그대로 두고 ~/work/runs 에)" \
 && mkdir -p $HOME/work/runs && git -C $MAIN fetch -q origin $B && git -C $MAIN show FETCH_HEAD:tools/space/watch_k1_queue.sh > $WS \
 && [ "$(sha256sum $WS | cut -c1-64)" = 44f53041d270df85ae8723f95c705ef27b9306659c7bba9912be7d2d5dc811cd ] \
 && WT=$(bash $WS --selftest | tail -1) && echo "  44f53041… · $WT" && [ "$WT" = "selftest 29/29" ] \
 && echo "== ④ 지문 미리 보기 (검사용 · run 아님 · 몇 초) — UMA 체크포인트 = 원장 기준 (07068e9c…) · torch · fairchem · 도구 커밋" \
 && ( cd $W && HF_HUB_OFFLINE=1 $PY -c "import sys; sys.path.insert(0, 'tools/space'); import k1_alpha as k; fp = k.collect_fingerprint('uma', driver_path='$W/tools/modelc_v3/disorder_ensemble_diffusion.py'); q = k.fingerprint_problems(fp, 'uma'); print('  체크포인트', (fp.get('uma_checkpoint_sha256') or '없음')[:16], '· 파일', len(fp.get('uma_checkpoints') or []), '· torch', fp.get('torch'), '· fairchem', fp.get('fairchem_core'), '· GPU', fp.get('gpu_name')); print('  ⛔ ' + ' · '.join(q) if q else '  ✓ 지문 문제 없음'); sys.exit(1 if q else 0)" ) \
 && echo "== ⑤ 봉인 — 새 루트 (CPU 몇 초 · 검사 · run 아님)" \
 && mkdir -p $R/logs && ( cd $W && $PY tools/space/k1_alpha.py plan seal --root $R && $PY tools/space/k1_alpha.py plan check --root $R ) \
 && echo "== ⑥ 첫 잡 — tmux k1_q (GPU 1 장 · 직렬 하나 · 첫 잡 지문 기준을 만든다 · G1 EOS → G9 포논 → 첫 MD 앞 'G1 결정' 에서 스스로 멈춘다)" \
 && tmux new -d -s k1_q "cd $W && HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 PYTHONUNBUFFERED=1 $PY tools/modelc_v3/disorder_ensemble_diffusion.py --k1 queue --k1_root $R --k1_first_job > $R/logs/queue_first.log 2>&1" \
 && echo "  30 초 뒤 첫 화면" && sleep 30 && K1_TMUX=k1_q bash $WS $R \
 && echo "✅ 띄움 — 감시: watch -n 30 'K1_TMUX=k1_q bash \$HOME/work/runs/watch_k1_queue.sh \$HOME/work/runs/k1_alpha_kgy_2026_12_07'" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```


## kgy G8 DFT 탐침 블록 (12-09 · 큐가 G8 DFT 앞에서 멈춘 뒤)

- 큐 (tmux `k1_q`) 는 G8 UMA 둘 뒤 밖 잡 `g8_dft` 앞에서 스스로 멈췄다 (12-07 · 감시 화면 'G8 DFT [멈춤]') — 이 블록이 그 밖 잡의 첫 반 (탐침 10 점) 이다.
- 코드는 봉인한 worktree `~/work/k1_wt` 그대로 (`2b87799e` · 지문 넷: `k1_alpha.py` 699ae43f… · `run_force_check_scf.sh` e2d6f728… · `watch_force_check.sh` ccd77252… · DFT 틀 `runs/static_ab/a/scf.in` bfcc640c… — 넷 다 지금 브랜치와 같다).
- 하는 일: ① 큐 멈춤 · GPU ≤ 8,000 MiB · 새 폴더 → ② 판 · 지문 → ③ `g8-inputs --probe` (CPU 몇 초 · 입력만) · 점 10 인지 → ④ 실행기 DRY_RUN (GPU 빌드 · 랭크 1 · 유사포텐셜 · 설정 균일) → ⑤ tmux `k1g8` (GPU pw.x · 점 하나씩 · 점 앞마다 VRAM 여유 12,000 MiB · 락은 이 잡 전용 `g8_dft.lock`) → 30 초 뒤 첫 화면 · 실행기가 물러났으면 멈춤.
- 비용 어림: 틀 SCF 기록 = 점마다 ≈ 8 분 (52 원자 · k 36 · 견적 10.28 GB) → 탐침 10 점 ≈ 1.5 h.
- 이 세션 시험 (가짜 HOME · 가짜 pw.x · ldd · nvidia-smi · 전용 tmux 소켓 · 커밋 해시와 python 경로만 바꿈): 양성 1 (10 점 만들고 다 돎) · 음성 9 (k1_q 살아 있음 · k1g8 있음 · GPU 9,000 MiB · 폴더 있음 · worktree 더러움 · 커밋 다름 · G8 UMA 못 씀 · 유사포텐셜 빠짐 · 실행 때 VRAM 여유 부족) — 다 그 단계에서 멈춤.
- 끝나면 (감시 '완료 10 / 10 · 문제 0'): `g8-table` → `g8 --choose_M` → `g8-inputs --M 20 또는 40` → 같은 실행기 (끝난 점은 건너뜀) → `g8-table` → `ledger-add --run_id g8_dft --gpu_h <합> --status done` → 큐 다시. 그 블록은 탐침이 끝난 뒤 낸다 (M 에 따라 갈린다).

```bash
set +H
W=$HOME/work/k1_wt; R=$HOME/work/runs/k1_alpha_kgy_2026_12_07; D=$R/g8_dft; PY=/home/kgy/apps/miniforge3/envs/uma/bin/python; FC=$W/tools/doping/run_force_check_scf.sh; WF=$W/tools/doping/watch_force_check.sh
( echo "== ① kgy 지금 — K1 큐 (tmux k1_q) 멈춤 · tmux k1g8 없음 · GPU 메모리 8,000 MiB 이하 · G8 DFT 폴더 없음 (새로)" \
 && { ! tmux has-session -t k1_q 2>/dev/null || { echo "⛔ tmux k1_q 가 살아 있다 — 큐가 멈춘 뒤에 낸다"; false; }; } \
 && { ! tmux has-session -t k1g8 2>/dev/null || { echo "⛔ tmux k1g8 가 이미 있다"; false; }; } \
 && GQ=$(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits) && GU=${GQ%%,*} && echo "  GPU ${GU} / ${GQ#*, } MiB" \
 && { [ "$GU" -le 8000 ] 2>/dev/null || { echo "⛔ GPU 메모리가 이미 ${GU} MiB"; nvidia-smi | sed -n '/Processes:/,$p'; false; }; } \
 && { [ ! -e $D ] || { echo "⛔ $D 가 이미 있다 — 새 폴더가 아니다"; false; }; } && echo "  ✓" \
 && echo "== ② 코드 = 봉인한 worktree 그대로 (2b87799e · 바꾸지 않는다) · 지문 넷 (k1_alpha · SCF 실행기 · 감시 · DFT 틀)" \
 && [ "$(git -C $W rev-parse HEAD)" = 2b87799e05f312e31b0a8b150bf2de1057e4a8a5 ] && [ -z "$(git -C $W status --porcelain --untracked-files=no -- tools db runs/static_ab)" ] \
 && ( cd $W && printf '%s\n' "699ae43fb96bf47ccb871dda616632841ad627fcc8b811fadd9b0691c0a46ca9  tools/space/k1_alpha.py" \
      "e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh" \
      "ccd77252444a910c2b2c48ab6b1953ef93d6c928a01205ed4418fcf336371d68  tools/doping/watch_force_check.sh" \
      "bfcc640cbe4de4b46c10223025ff02522f7e56e532118bbb8757aa5ed7fcc141  runs/static_ab/a/scf.in" | sha256sum -c --quiet - ) && echo "  ✓ 2b87799e · 지문 넷" \
 && echo "== ③ G8 DFT 입력 — 탐침 5 장 × 253.15 · 333.15 K (검사용 · CPU 몇 초 · 입력 만들기만 · run 아님)" \
 && ( cd $W && $PY tools/space/k1_alpha.py g8-inputs --probe --root $R --dft_root $D ) \
 && N=$(ls $D/k1g8_*/scf.in 2>/dev/null | wc -l) && echo "  점 $N (10 이어야)" && [ "$N" = 10 ] \
 && echo "== ④ SCF 실행기 점검 (DRY_RUN · 계산 안 함) — GPU 빌드 · 랭크 1 · 유사포텐셜 · 설정 균일" \
 && { DRY_RUN=1 LOCK=$R/g8_dft.lock bash $FC $D > $R/logs/g8_dft_dry.log 2>&1; rc=$?; grep -a "GPU 빌드\|MPI 를\|유사\|균일\|DRY_RUN\|⛔" $R/logs/g8_dft_dry.log | sed 's/^/  /'; [ $rc = 0 ] && grep -aq "DRY_RUN — 계산은 하지 않았다" $R/logs/g8_dft_dry.log; } \
 && echo "== ⑤ 띄움 — tmux k1g8 (GPU pw.x · 점 하나씩 · 점마다 ≈ 10 분 · 점 앞마다 VRAM 여유 12,000 MiB 아래면 물러남)" \
 && tmux new -d -s k1g8 "MIN_FREE_MIB=12000 LOCK=$R/g8_dft.lock bash $FC $D > $R/logs/g8_dft_probe.log 2>&1" \
 && echo "  30 초 뒤 첫 화면" && sleep 30 && bash $WF $D \
 && { ! grep -aq "물러난다\|이미 도는 인스턴스" $R/logs/g8_dft_probe.log || { echo "⛔ 실행기가 시작하지 않았다:"; grep -a "물러난다\|이미 도는" $R/logs/g8_dft_probe.log | tail -2; false; }; } \
 && echo "✅ 띄움 — 감시: watch -n 30 'bash \$HOME/work/k1_wt/tools/doping/watch_force_check.sh \$HOME/work/runs/k1_alpha_kgy_2026_12_07/g8_dft; tmux has-session -t k1g8 2>/dev/null && echo tmux k1g8 도는 중 || echo tmux k1g8 끝남; nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader'" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

## kgy G8 DFT 탐침 블록 — 고친 판 (12-09 · 서브 · 유사포텐셜 밑줄 이름 · ④ 에서 멈춘 뒤)

- **위 블록의 사용자 출력 (12-09 12:09 KST)**: ① ✓ (GPU 3,995 / 24,576 MiB) · ② ✓ `2b87799e` · 지문 넷 · ③ 입력 10 점 생성 (`g8_dft/k1g8_*/scf.in`) ·
  ④ DRY_RUN — GPU 빌드 → 랭크 1 · MPI = `~/apps/openmpi-4.1.6` · **⛔ 유사포텐셜 없음 넷** (`~/work/pseudo/{cl_pbe_v1_4_uspp_F,li_pbe_v1_4_uspp_F,P_pbe-n-rrkjus_psl_1_0_0,s_pbe_v1_4_uspp_F}.UPF`) → 시작 안 함 · tmux k1g8 안 띄움 · **계산 0**.
- **원인**: DFT 틀 `runs/static_ab/a/scf.in` 이 `pseudo_dir = ~/work/pseudo` (kgy 절대경로) 와 **밑줄 표기** 이름을 쓴다 (`k1_alpha.py g8-inputs` 는 틀을 그대로 승계 · pseudo 를 안 건드린다).
  `runs/static_ab/manifest.json` `pp_sha256_reference` 는 *"기준은 내용 해시 · 파일명은 기계에서 맞춘다 — scf.in 은 고치지 않는다"* 인데, kgy 에 그 밑줄 이름 파일을 만든 적이 없다.
  점 표기 사본은 kgy `~/work/pseudo_wadu` (12-01 S0 블록 · sha256 대조) · `~/work/pseudo_b2o3s9` (11-23 · md5) · 원본 gabia `/data/work/pseudo` 에 있다.
  실행기 (`run_force_check_scf.sh:318`) 는 파일이 **있는지만** 본다 (내용 해시 안 봄) → 해시는 블록이 본다.
- **고친 것 (① · ③ · ④ 의 로그 이름만 · ② ⑤ 는 위 블록 그대로)**:
  ① '새 폴더' 대신 **있는 입력 10 점 · 한 번도 안 돎** — `$D` 에 `k1g8_*/scf.in` 10 · `frame.json` 10 · `scf.out` 0 · `.fc_run_started` 없음 (입력 지문 = 열 scf.in 을 이어 붙인 sha256 앞 16 자를 찍는다).
  ③ `g8-inputs` 대신 **유사포텐셜 넷 (검사용 · CPU 몇 초 · 복사 · 해시만 · run 아님)** — scf.in 의 `pseudo_dir` 가 `$HOME/work/pseudo` 하나이고 ATOMIC_SPECIES 가 밑줄 넷 그대로인지 본 뒤 이름마다:
    밑줄 파일이 **있으면** 해시만 본다 — 다르면 **덮지 않고 멈춘다** (공유 폴더 · 남의 잡일 수 있다) /
    **없으면** 점 표기 사본을 `pseudo_wadu` → `pseudo_b2o3s9` 순으로 보고 **해시가 맞는 첫 사본**을 `cp -n` (해시 다른 사본은 '안 쓴다' 한 줄) →
    둘 다 없거나 다르면 gabia 에서 임시 이름 (`.<이름>.part`) 으로 받아 해시가 맞을 때만 `mv -n` → 그래도 없으면 멈춘다 (해시 틀린 파일은 공유 폴더에 남기지 않는다) ·
    끝에 넷 다 `sha256sum -c` (`pp_sha256_reference.files` 값 그대로 · 아래 시험이 manifest 와 대조) · 새 coreutils 의 `cp -n` 경고 ('non-portable') 한 줄은 걸러 낸다 (복사 결과는 바로 뒤 해시 검사가 본다).
  ④ 로그를 `g8_dft_dry2.log` 로 (12:09 의 `g8_dft_dry.log` 를 덮지 않는다) · 대기 점이 10 인지 센다.
- 비용 어림 그대로: 점마다 ≈ 8 분 (52 원자 · k 36 · 견적 10.28 GB) → 탐침 10 점 ≈ 1.5 h.
- **시험 (가짜 HOME · 12-09 서브 · `bash tools/space/test_k1g8_block.sh` — 이 절의 블록을 문서에서 그대로 읽어 돌린다)**: **87/87** —
  구조 7 (첫 줄 `set +H` · `bash -n` · PP 해시 넷 = 봉인 커밋의 `runs/static_ab/manifest.json` · 지문 넷 = 봉인 커밋 파일의 sha256 · li · s 진짜 UPF = 기준 해시 · P · Cl 기준 해시가 두 번씩 · 봉인 clone 깨끗함) ·
  양성 5 (pseudo_wadu 넷 → 띄움 · 실행기가 10 점 다 돎 '완료 10 · 건너뜀 0 · 실패 0' · 섞임 = wadu 의 P 해시 다름 → '안 쓴다' 뒤 b2o3s9 · gabia 넷 (`.part` 안 남음) · 밑줄 파일이 이미 있음 (scp 안 부름) · ③ 에서 멈춘 뒤 사본을 채워 다시 붙임 → 앞서 복사한 li 는 '있던 것') ·
  음성 20 (k1_q 살아 있음 · k1g8 있음 · GPU 9,000 MiB · `$D` 없음 · scf.in 9 · frame.json 9 · scf.out 있음 · `.fc_run_started` 있음 · worktree 더러움 (지문 밖 파일) · 커밋 다름 ·
  pseudo_dir 다름 · 점마다 다름 · ATOMIC_SPECIES 에 O 하나 더 · 사본 해시 다름 · 밑줄 파일 해시 다름 (덮지 않음 · 해시 불변) · gabia 사본 해시 다름 · 띄울 때 VRAM 여유 5,000 < 12,000 · GPU pw.x 없음 · 한 점 설정 다름 ·
  `$D` 에 k1g8 아닌 점 폴더 → 실행기 대기 11) — 다 그 단계 (①–⑤) 에서 멈추고, 공유 폴더에 해시 틀린 파일 · `.part` 를 남기지 않는다.
  변이 (`--mutate` · 블록의 검사 한 줄씩 끔) **17/17 빨강** — 처음 돌렸을 때 둘이 초록으로 남아 고쳤다: worktree 깨끗함 검사는 더럽힌 파일이 지문 파일이라 지문 검사가 먼저 잡았다 (→ 지문 밖 파일로) · '대기 10' 은 겨눌 경우가 없었다 (→ k1g8 아닌 점 폴더 경우를 새로).
  가짜 = HOME · nvidia-smi · ldd · pw.x · mpirun · scp · sleep (3 초 상한) / 진짜 = bash · git (봉인 커밋 shared clone) · tmux (전용 서버) · 봉인 판 실행기 · 감시. li · s 는 진짜 UPF 와 진짜 기준 해시, P · Cl 은 저장소에 그 UPF 가 없어 가짜 파일로 기준 해시 둘만 바꿨다.
  못 본 것: 진짜 QE · GPU · kgy 파일 시스템 · gabia 접속 · 터미널 붙여넣기 줄 나눔 · kgy 의 coreutils 판.
- 끝나면 (감시 '완료 10 / 10 · 문제 0'): 위 절 '끝나면' 그대로 — `g8-table` → `g8 --choose_M` → `g8-inputs --M 20 또는 40` → 같은 실행기 (끝난 점은 건너뜀) → `g8-table` → `ledger-add --run_id g8_dft --gpu_h <합> --status done` → 큐 다시.
- **사용자 출력 12-09 12:56 KST — ✅ 띄움** (아래 블록 그대로): ① GPU 3,953 / 24,576 MiB · 입력 10 · frame.json 10 · scf.out 0 · 입력 지문 `f4290f2fae9df163` ·
  ② ✓ `2b87799e` · 지문 넷 · ③ `pseudo_dir = ~/work/pseudo` · PP 넷 다 `~/work/pseudo_wadu` 의 점 표기 사본에서 (해시 맞음 · 'non-portable' 경고 없음) · 넷 다 sha256 = manifest 기준값 ·
  ④ GPU 빌드 → 랭크 1 · MPI = `~/apps/openmpi-4.1.6/lib/libmpi.so.40` · 설정 균일 ✓ (10 점 · key 070d5476) · 대기 10 · ⑤ tmux `k1g8` · 30 초 뒤 '완료 0 / 10 · 진행 1 · 문제 0' (첫 점 `k1g8_T253.15_s12500`).
  점 이름 = `k1g8_T{253.15,333.15}_s{12500,32500,52500,72500,92500}` · 어림 10 점 ≈ 1.5 h (점마다 ≈ 8–10 분) → 감시 '완료 10 / 10 · 문제 0' 을 받으면 위 '끝나면' 순서.

```bash
set +H
W=$HOME/work/k1_wt; R=$HOME/work/runs/k1_alpha_kgy_2026_12_07; D=$R/g8_dft; FC=$W/tools/doping/run_force_check_scf.sh; WF=$W/tools/doping/watch_force_check.sh; G=root@121.78.116.27
( echo "== ① kgy 지금 — K1 큐 (tmux k1_q) 멈춤 · tmux k1g8 없음 · GPU 메모리 8,000 MiB 이하 · G8 DFT 입력 10 점 그대로 (12-09 블록 ③ 이 만든 것 · 한 번도 안 돎)" \
 && { ! tmux has-session -t k1_q 2>/dev/null || { echo "⛔ tmux k1_q 가 살아 있다 — 큐가 멈춘 뒤에 낸다"; false; }; } \
 && { ! tmux has-session -t k1g8 2>/dev/null || { echo "⛔ tmux k1g8 가 이미 있다"; false; }; } \
 && GQ=$(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits) && GU=${GQ%%,*} && echo "  GPU ${GU} / ${GQ#*, } MiB" \
 && { [ "$GU" -le 8000 ] 2>/dev/null || { echo "⛔ GPU 메모리가 이미 ${GU} MiB"; nvidia-smi | sed -n '/Processes:/,$p'; false; }; } \
 && { [ -d $D ] || { echo "⛔ $D 가 없다 — 12-09 블록 ③ 이 만든 입력이 있어야 한다"; false; }; } \
 && NI=$(ls $D/k1g8_*/scf.in 2>/dev/null | wc -l) && NJ=$(ls $D/k1g8_*/frame.json 2>/dev/null | wc -l) && NO=$(ls $D/*/scf.out 2>/dev/null | wc -l) \
 && echo "  입력 $NI · frame.json $NJ (둘 다 10 이어야) · scf.out $NO (0 이어야) · 입력 지문 $(cat $D/k1g8_*/scf.in 2>/dev/null | sha256sum | cut -c1-16)" && [ "$NI" = 10 ] && [ "$NJ" = 10 ] && [ "$NO" = 0 ] \
 && { [ ! -e $D/.fc_run_started ] || { echo "⛔ $D/.fc_run_started 가 있다 — 실행기가 이미 돈 적이 있다"; false; }; } && echo "  ✓" \
 && echo "== ② 코드 = 봉인한 worktree 그대로 (2b87799e · 바꾸지 않는다) · 지문 넷 (k1_alpha · SCF 실행기 · 감시 · DFT 틀)" \
 && [ "$(git -C $W rev-parse HEAD)" = 2b87799e05f312e31b0a8b150bf2de1057e4a8a5 ] && [ -z "$(git -C $W status --porcelain --untracked-files=no -- tools db runs/static_ab)" ] \
 && ( cd $W && printf '%s\n' "699ae43fb96bf47ccb871dda616632841ad627fcc8b811fadd9b0691c0a46ca9  tools/space/k1_alpha.py" \
      "e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh" \
      "ccd77252444a910c2b2c48ab6b1953ef93d6c928a01205ed4418fcf336371d68  tools/doping/watch_force_check.sh" \
      "bfcc640cbe4de4b46c10223025ff02522f7e56e532118bbb8757aa5ed7fcc141  runs/static_ab/a/scf.in" | sha256sum -c --quiet - ) && echo "  ✓ 2b87799e · 지문 넷" \
 && echo "== ③ 유사포텐셜 넷 — 검사용 (CPU 몇 초 · 복사 · 해시만 · run 아님) · 밑줄 이름이 없으면 해시 맞는 점 표기 사본을 cp -n (pseudo_wadu → pseudo_b2o3s9 → gabia) · 있던 파일은 덮지 않는다" \
 && PD=$(grep -ah "pseudo_dir" $D/k1g8_*/scf.in | sed "s/.*=\s*'\([^']*\)'.*/\1/" | sort -u) && echo "  pseudo_dir = ${PD/#$HOME/\~}" \
 && { [ "$PD" = "$HOME/work/pseudo" ] || { echo "⛔ scf.in 의 pseudo_dir 가 \$HOME/work/pseudo 하나가 아니다"; false; }; } \
 && SP=$(awk 'FNR==1{c=0} /^ATOMIC_SPECIES/{c=1; next} /^(CELL_PARAMETERS|ATOMIC_POSITIONS|K_POINTS)/{c=0} c && NF==3 {print $3}' $D/k1g8_*/scf.in | LC_ALL=C sort -u | tr '\n' ' ') \
 && { [ "$SP" = "P_pbe-n-rrkjus_psl_1_0_0.UPF cl_pbe_v1_4_uspp_F.UPF li_pbe_v1_4_uspp_F.UPF s_pbe_v1_4_uspp_F.UPF " ] || { echo "⛔ ATOMIC_SPECIES 가 밑줄 넷이 아니다: $SP"; false; }; } \
 && mkdir -p $PD && for e in "li_pbe_v1_4_uspp_F.UPF li_pbe_v1.4.uspp.F.UPF 02cc4b3810e28a43b570277840d9631ca24f634d922928200c047b72c0a86bf5" \
      "P_pbe-n-rrkjus_psl_1_0_0.UPF P.pbe-n-rrkjus_psl.1.0.0.UPF 2d112dfec2e2d9b75a971574d9116aa92249988177791659bbcd2ba15f23c20c" \
      "s_pbe_v1_4_uspp_F.UPF s_pbe_v1.4.uspp.F.UPF 84ad731864187f416f714e961c3ad2f04dcbf811618e724d277885c18cb470df" \
      "cl_pbe_v1_4_uspp_F.UPF cl_pbe_v1.4.uspp.F.UPF 5b1ebdea1e5ba743fba0100806206287e1f7f00460c7e6f19791446beaee0655"; do
      set -- $e; t=$PD/$1; s=""
      if [ -e $t ]; then [ "$(sha256sum < $t | cut -c1-64)" = $3 ] || { echo "⛔ ${t/#$HOME/\~} 가 이미 있는데 해시가 다르다 — 덮지 않는다 (공유 폴더 · 남의 잡일 수 있다)"; exit 1; }; echo "  ✓ $1 (있던 것 · 해시 맞음)"; continue; fi
      for c in $HOME/work/pseudo_wadu/$2 $HOME/work/pseudo_b2o3s9/$2; do [ -f $c ] || continue; [ "$(sha256sum < $c | cut -c1-64)" = $3 ] && { s=$c; break; }; echo "  ⚠ ${c/#$HOME/\~} 해시가 다르다 — 안 쓴다"; done
      if [ -n "$s" ]; then cp -n $s $t 2>&1 | grep -av "non-portable"; else scp -q -o BatchMode=yes $G:/data/work/pseudo/$2 $PD/.$1.part && [ "$(sha256sum < $PD/.$1.part | cut -c1-64)" = $3 ] && mv -n $PD/.$1.part $t && s=gabia; rm -f $PD/.$1.part; fi
      [ -n "$s" ] && [ "$(sha256sum < $t | cut -c1-64)" = $3 ] || { echo "⛔ $1 — 해시 맞는 사본을 못 구했다 (pseudo_wadu · pseudo_b2o3s9 · gabia /data/work/pseudo)"; exit 1; }
      echo "  ✓ $1 ← ${s/#$HOME/\~}"
    done \
 && ( cd $PD && printf '%s\n' "02cc4b3810e28a43b570277840d9631ca24f634d922928200c047b72c0a86bf5  li_pbe_v1_4_uspp_F.UPF" \
      "2d112dfec2e2d9b75a971574d9116aa92249988177791659bbcd2ba15f23c20c  P_pbe-n-rrkjus_psl_1_0_0.UPF" \
      "84ad731864187f416f714e961c3ad2f04dcbf811618e724d277885c18cb470df  s_pbe_v1_4_uspp_F.UPF" \
      "5b1ebdea1e5ba743fba0100806206287e1f7f00460c7e6f19791446beaee0655  cl_pbe_v1_4_uspp_F.UPF" | sha256sum -c --quiet - ) && echo "  ✓ 넷 다 sha256 = runs/static_ab/manifest.json 기준값" \
 && echo "== ④ SCF 실행기 점검 (DRY_RUN · 계산 안 함) — GPU 빌드 · 랭크 1 · 유사포텐셜 · 설정 균일 · 대기 10" \
 && mkdir -p $R/logs && { DRY_RUN=1 LOCK=$R/g8_dft.lock bash $FC $D > $R/logs/g8_dft_dry2.log 2>&1; rc=$?; grep -a "GPU 빌드\|MPI 를\|유사\|균일\|DRY_RUN\|⛔" $R/logs/g8_dft_dry2.log | sed 's/^/  /'; NW=$(grep -ac " 대기$" $R/logs/g8_dft_dry2.log); echo "  대기 점 $NW (10 이어야)"; [ $rc = 0 ] && grep -aq "DRY_RUN — 계산은 하지 않았다" $R/logs/g8_dft_dry2.log && [ "$NW" = 10 ]; } \
 && echo "== ⑤ 띄움 — tmux k1g8 (GPU pw.x · 점 하나씩 · 점마다 ≈ 10 분 · 점 앞마다 VRAM 여유 12,000 MiB 아래면 물러남)" \
 && tmux new -d -s k1g8 "MIN_FREE_MIB=12000 LOCK=$R/g8_dft.lock bash $FC $D > $R/logs/g8_dft_probe.log 2>&1" \
 && echo "  30 초 뒤 첫 화면" && sleep 30 && bash $WF $D \
 && { ! grep -aq "물러난다\|이미 도는 인스턴스" $R/logs/g8_dft_probe.log || { echo "⛔ 실행기가 시작하지 않았다:"; grep -a "물러난다\|이미 도는" $R/logs/g8_dft_probe.log | tail -2; false; }; } \
 && echo "✅ 띄움 — 감시: watch -n 30 'bash \$HOME/work/k1_wt/tools/doping/watch_force_check.sh \$HOME/work/runs/k1_alpha_kgy_2026_12_07/g8_dft; tmux has-session -t k1g8 2>/dev/null && echo tmux k1g8 도는 중 || echo tmux k1g8 끝남; nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader'" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```


## kgy G8 DFT 탐침 10점 완료 · 표 만들기 · M 고르기 블록 (12-09 · 검사용 · run 아님)

- **탐침 10 점 완료 실측 (12-09 17:31:12 KST · 사용자 화면):** `완료 10 / 10 · 진행 0 · 문제 0` · 10 점 모두 16–18 회 SCF 수렴 · `점당 평균 31분 (10점 기준 · 직렬 연속차)` · `tmux k1g8 끝남` · GPU `3903 / 24576 MiB`.
- **하는 일 (CPU 몇 초 · 검사용 · run 아님):** ① `tmux k1_q · k1g8` 없음 · `$D` 안 `k1g8_*` 10 폴더 (다른 폴더 0 · `scf.in` · `frame.json` · `scf.out` 각 10) · `watch_force_check.sh` `'완료 10 / 10 · 진행 0 · 문제 0'` 확인 → ② 봉인 worktree `~/work/k1_wt` (`2b87799e`) · 지문 다섯 (`k1_alpha.py` · `run_force_check_scf.sh` · `watch_force_check.sh` · `generate_dft_inputs.py` · `runs/static_ab/a/scf.in`) · `plan check` → ③ `g8-table` (템플릿 균일 · 좌표 1e-6 Å 일치 · 수렴 · JOB DONE 검증 · `$R/g8_table.json` 10 행 = 253.15 K 5 · 333.15 K 5) → ④ `g8 --choose_M` (`M = 20` 또는 `40`) · 두 온도 `g8_grid` `enough=True` · 탐침 5/5 겹침 · `PWSCF WALL` GPU-h 합계 · 본 런 추가 점 수 (`2M − 10`) · 어림 시간 출력 (원시 압력 · 에너지 값은 화면에 안 찍음).
- **가짜 HOME 시험 (`tools/space/test_k1g8_choose_block.sh`):** 구조 + 양성 2 (`M = 20` · `M = 40`) + 음성 12 (`k1_q` 살아 있음 · `k1g8` 살아 있음 · `$D` 없음 · 9 점 · 여분 폴더 · 미수렴/오류 점 · worktree 다른 커밋 · worktree 더러움 · `plan check` 깨짐 · `scf.in` 설정 다름 · 좌표 어긋남 · `prod_ps` 격자 부족) + `--mutate` 전수 빨강.
- **다음:** 출력의 `M` (20 = 추가 30 점 ≈ 15.5 h / 40 = 추가 70 점 ≈ 36 h) 을 받아 `g8-inputs --M <M>` + 같은 SCF 실행기 (끝난 10 점은 자동 건너뜀) 블록을 시험 뒤 낸다.

```bash
set +H
# 검사용 · run 아님 (kgy CPU 몇 초 · K1 G8 탐침 10점 표 만들기 + M=20/40 고르기 · GPU 안 씀)
W=$HOME/work/k1_wt; R=$HOME/work/runs/k1_alpha_kgy_2026_12_07; D=$R/g8_dft; PY=/home/kgy/apps/miniforge3/envs/uma/bin/python; WF=$W/tools/doping/watch_force_check.sh
( echo "== ① kgy 지금 (검사용 · run 아님) — tmux k1_q · k1g8 없음 · 탐침 10점 완료 · 문제 0" \
 && { ! tmux has-session -t k1_q 2>/dev/null || { echo "⛔ tmux k1_q 가 살아 있다"; false; }; } \
 && { ! tmux has-session -t k1g8 2>/dev/null || { echo "⛔ tmux k1g8 가 아직 살아 있다"; false; }; } \
 && { [ -d $D ] || { echo "⛔ $D 폴더가 없다"; false; }; } \
 && NI=$(find $D -maxdepth 2 -mindepth 2 -name scf.in | wc -l) && NF=$(find $D -maxdepth 2 -mindepth 2 -name frame.json | wc -l) \
 && NO=$(find $D -maxdepth 2 -mindepth 2 -name scf.out | wc -l) && ND=$(find $D -maxdepth 1 -mindepth 1 -type d -name 'k1g8_*' | wc -l) \
 && NA=$(find $D -maxdepth 1 -mindepth 1 -type d | wc -l) \
 && echo "  탐침 폴더 k1g8_*=$ND (전체 폴더 $NA) · scf.in=$NI · frame.json=$NF · scf.out=$NO" \
 && { [ "$NI" = 10 ] && [ "$NF" = 10 ] && [ "$NO" = 10 ] && [ "$ND" = 10 ] && [ "$NA" = 10 ] || { echo "⛔ 탐침 점 수가 10/10/10/10/10 이 아니다"; false; }; } \
 && WO=$(bash $WF $D) && echo "$WO" | grep -a "완료 \|문제 " | sed 's/^/  /' \
 && { grep -aq "완료 10 / 10 · 진행 0 · 문제 0" <<< "$WO" || { echo "⛔ 미완 또는 문제 점이 있다 — 빼고 판정하지 않는다"; false; }; } \
 && echo "== ② 봉인 worktree (2b87799e · 바꾸지 않는다) · 지문 다섯 · plan check" \
 && [ "$(git -C $W rev-parse HEAD)" = 2b87799e05f312e31b0a8b150bf2de1057e4a8a5 ] && [ -z "$(git -C $W status --porcelain --untracked-files=no -- tools db runs/static_ab)" ] \
 && ( cd $W && printf '%s\n' "699ae43fb96bf47ccb871dda616632841ad627fcc8b811fadd9b0691c0a46ca9  tools/space/k1_alpha.py" \
      "e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh" \
      "ccd77252444a910c2b2c48ab6b1953ef93d6c928a01205ed4418fcf336371d68  tools/doping/watch_force_check.sh" \
      "758e05ca4191448c99626e6f1356f1a987ce76b4b3a80a7e8c0d7b53a770ce83  tools/doping/generate_dft_inputs.py" \
      "bfcc640cbe4de4b46c10223025ff02522f7e56e532118bbb8757aa5ed7fcc141  runs/static_ab/a/scf.in" | sha256sum -c --quiet - ) \
 && ( cd $W && $PY tools/space/k1_alpha.py plan check --root $R ) \
 && echo "== ③ G8 탐침 표 만들기 (g8-table · 템플릿 균일 · 좌표 1e-6 Å · 수렴 · JOB DONE 검증)" \
 && ( cd $W && $PY tools/space/k1_alpha.py g8-table --root $R --dft_root $D ) \
 && $PY -c 'import json,sys; d=json.load(open(sys.argv[1])); c={}; [c.__setitem__(round(float(r["T_K"]),2),c.get(round(float(r["T_K"]),2),0)+1) for r in d["rows"]]; print("  표 행수", d["n"], "· 온도별", sorted(c.items())); sys.exit(0 if d["n"]==10 and c=={253.15:5,333.15:5} else 1)' "$R/g8_table.json" \
 && echo "== ④ M 고르기 (g8 --choose_M) · 격자 enough 확인 · 탐침 GPU 시간 집계 (원시 값은 안 찍는다)" \
 && MOUT=$(cd $W && $PY tools/space/k1_alpha.py g8 --root $R --choose_M) && echo "  $MOUT" \
 && M=$(awk '{print $3}' <<< "$MOUT") && { [ "$M" = 20 ] || [ "$M" = 40 ] || { echo "⛔ M=$M (20 또는 40 이어야)"; false; }; } \
 && ( cd $W && $PY -c 'import re,sys,pathlib; sys.path.insert(0,"tools/space"); import k1_alpha as k
R,D,M=pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]),int(sys.argv[3]); ok=True
for T,(d,summ,rec) in sorted(k._g8_runs(R).items()):
  sp=rec["spec"]; g=k.g8_grid(sp["eq_ps"],sp["prod_ps"],summ["tau_V_ps"],M)
  ov=len(set(g["probe_times_ps"])&set(g["times_ps"]))
  tv,sp_,nt,en=summ["tau_V_ps"],g["spacing_ps"],len(g["times_ps"]),g["enough"]
  print(f"  T={T:.2f} K · tau_V={tv:.3f} ps · 간격={sp_} ps · 격자={nt}/{M} · enough={en} · 탐침겹침={ov}/5")
  ok = ok and bool(g["enough"]) and ov == 5
def wall_s(txt):
  m=re.findall(r"PWSCF\s*:.*?CPU\s+([^\n]+?)\s+WALL",txt)
  if not m: return None
  u={"d":86400,"h":3600,"m":60,"s":1}
  toks=re.findall(r"([\d.]+)\s*([dhms])",m[-1])
  return sum(float(v)*u[k_] for v,k_ in toks) if toks else None
ws=[wall_s(p.read_text(errors="replace")) for p in sorted(D.glob("k1g8_*/scf.out"))]
tot_h=sum(x for x in ws if x is not None)/3600.0; n_ok=sum(x is not None for x in ws)
add=2*M-10; avg_m=(tot_h*60/n_ok) if n_ok else 0.0
print(f"  탐침 PWSCF WALL 합 = {tot_h:.2f} GPU-h ({n_ok}/10 점 · 점당 평균 {avg_m:.1f} 분) · 본 런 추가 {add} 점 (전체 {2*M} 점 · 어림 ≈ {add*avg_m/60:.1f} h)")
sys.exit(0 if ok else 1)' "$R" "$D" "$M" ) \
 && echo "✅ 확인 끝 (M=$M) — 위 출력을 그대로 붙여 주시면 다음 블록 (g8-inputs --M $M + GPU 실행) 을 드립니다" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```


## kgy G8 DFT 본 런 블록 (M = 20 · 추가 30점 · 전체 40점 · 12-09)

- **탐침 10 점 표 · `M` 결정 실측 (12-09 17:45 KST · 사용자 실행):**
  - `plan check`: 봉인 해시 · 카드 해시 맞음 (`9e32fdda404b64e5…` · 결정 5 건).
  - `g8-table`: 10 행 (`253.15 K` 5 · `333.15 K` 5 · 템플릿 균일 · 좌표 1e-6 Å · 수렴 · JOB DONE 통과).
  - **`g8 --choose_M`: `M = 20 (개정 2 Q3)`** (`T=253.15 K` `tau_V=0.052 ps` · `T=333.15 K` `tau_V=0.067 ps` · 간격 5.0 ps · 격자 `20/20` · `enough=True` · 탐침 겹침 `5/5`).
  - 탐침 `PWSCF WALL` 합 = **4.53 GPU-h** (10/10 점 · 점당 평균 **27.2 분**) → 본 런 추가 **30 점** (전체 40 점 · 어림 ≈ **13.6 h** · 누적 예상 ≈ 71.4 / 450 GPU-h).
- **하는 일:** ① `tmux k1_q · k1g8` 없음 · GPU ≤ 8,000 MiB · 탐침 10점 완료 · 문제 0 · `g8_table.json` 확인 → ② 봉인 worktree `2b87799e` · 지문 다섯 · `plan check` · PP 해시 넷 · `M = 20` 재확인 → ③ `g8-inputs --M 20` (CPU 몇 초 · 기존 탐침 10점 `scf.in` / `scf.out` sha256 무변경 검증 · 40점 = 253.15K 20 + 333.15K 20 확인) → ④ `DRY_RUN=1` (`GPU 빌드` · `랭크 1` · `유사포텐셜` · `40점 균일` · `완료(건너뜀) 10` · `대기 30`) → ⑤ `tmux k1g8` 띄움 (`MIN_FREE_MIB=12000` · `LOCK=$R/g8_dft.lock` · 로그 `$R/logs/g8_dft_m20.log`) · 30 초 뒤 첫 화면 · 물러남 없음 확인.
- **가짜 HOME 시험 (`tools/space/test_k1g8_m20_block.sh`):** 구조 + 양성 1 (실제 `g8-inputs --M 20` → 탐침 10점 무변경 · 40점 생성 · DRY_RUN 10 건너뜀 / 30 대기 · tmux 시작) + 음성 14 (`k1_q` · `k1g8` · GPU > 8,000 · 탐침 9점 · 문제 1 · worktree 다른 커밋 · 더러움 · `plan check` 깨짐 · PP 해시 불일치 · `choose_M` = 40 · 기존 탐침 덮어쓰기/불일치 · 실행기 설정 불균일 · GPU pw.x 없음 · 실행 때 VRAM 여유 부족) + `--mutate` 전수 빨강.
- **12-09 19:38 KST 띄움 실측 (사용자):** ①–⑤ 통과 (GPU `3967 / 24576 MiB` · `plan check` `9e32fdda…` · `M=20` · 40점 생성 · 기존 10점 sha256 무변경 · `DRY_RUN` `설정 균일성 ✓ (40점 동일 · key 070d5476)` · 건너뜀 10 · 대기 30 · `tmux k1g8` 시작 · 첫 새 점 `k1g8_T253.15_s102500` · `완료 10 / 40 · 진행 1 · 문제 0` · 예상 완료 ≈ 12-10 09:15 KST).
- **끝나면 (`완료 40 / 40 · 문제 0`):** `g8-table` (40 행) → `ledger-add --run_id g8_dft --gpu_h <합> --status done` → 큐 (`tmux k1_q`) 재개 블록 (C3 · G7 확인 뒤).

```bash
set +H
W=$HOME/work/k1_wt; R=$HOME/work/runs/k1_alpha_kgy_2026_12_07; D=$R/g8_dft; PD=$HOME/work/pseudo; PY=/home/kgy/apps/miniforge3/envs/uma/bin/python; FC=$W/tools/doping/run_force_check_scf.sh; WF=$W/tools/doping/watch_force_check.sh
( echo "== ① kgy 지금 — tmux k1_q · k1g8 없음 · GPU ≤ 8,000 MiB · 탐침 10점 완료 · g8_table.json 있음" \
 && { ! tmux has-session -t k1_q 2>/dev/null || { echo "⛔ tmux k1_q 가 살아 있다"; false; }; } \
 && { ! tmux has-session -t k1g8 2>/dev/null || { echo "⛔ tmux k1g8 가 이미 있다"; false; }; } \
 && GQ=$(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits) && GU=${GQ%%,*} && echo "  GPU ${GU} / ${GQ#*, } MiB" \
 && { [ "$GU" -le 8000 ] 2>/dev/null || { echo "⛔ GPU 메모리가 이미 ${GU} MiB"; nvidia-smi | sed -n '/Processes:/,$p'; false; }; } \
 && { [ -d $D ] && [ -s $R/g8_table.json ] || { echo "⛔ $D 또는 g8_table.json 이 없다"; false; }; } \
 && NI=$(find $D -maxdepth 2 -mindepth 2 -name scf.in | wc -l) && NF=$(find $D -maxdepth 2 -mindepth 2 -name frame.json | wc -l) \
 && NO=$(find $D -maxdepth 2 -mindepth 2 -name scf.out | wc -l) && ND=$(find $D -maxdepth 1 -mindepth 1 -type d -name 'k1g8_*' | wc -l) \
 && NA=$(find $D -maxdepth 1 -mindepth 1 -type d | wc -l) \
 && { [ "$NI" = 10 ] && [ "$NF" = 10 ] && [ "$NO" = 10 ] && [ "$ND" = 10 ] && [ "$NA" = 10 ] || { echo "⛔ 탐침 상태가 10/10/10/10/10 이 아니다 (NI=$NI NF=$NF NO=$NO ND=$ND NA=$NA)"; false; }; } \
 && WO=$(bash $WF $D) && { grep -aq "완료 10 / 10 · 진행 0 · 문제 0" <<< "$WO" || { echo "⛔ 탐침 10점 완료 · 문제 0 이 아니다"; false; }; } && echo "  ✓ 탐침 10/10 완료 · 문제 0" \
 && echo "== ② 봉인 worktree (2b87799e · 바꾸지 않는다) · 지문 다섯 · plan check · PP 해시 넷 · M=20 재확인" \
 && [ "$(git -C $W rev-parse HEAD)" = 2b87799e05f312e31b0a8b150bf2de1057e4a8a5 ] && [ -z "$(git -C $W status --porcelain --untracked-files=no -- tools db runs/static_ab)" ] \
 && ( cd $W && printf '%s\n' "699ae43fb96bf47ccb871dda616632841ad627fcc8b811fadd9b0691c0a46ca9  tools/space/k1_alpha.py" \
      "e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh" \
      "ccd77252444a910c2b2c48ab6b1953ef93d6c928a01205ed4418fcf336371d68  tools/doping/watch_force_check.sh" \
      "758e05ca4191448c99626e6f1356f1a987ce76b4b3a80a7e8c0d7b53a770ce83  tools/doping/generate_dft_inputs.py" \
      "bfcc640cbe4de4b46c10223025ff02522f7e56e532118bbb8757aa5ed7fcc141  runs/static_ab/a/scf.in" | sha256sum -c --quiet - ) \
 && ( cd $W && $PY tools/space/k1_alpha.py plan check --root $R ) \
 && ( cd $PD && printf '%s\n' "02cc4b3810e28a43b570277840d9631ca24f634d922928200c047b72c0a86bf5  li_pbe_v1_4_uspp_F.UPF" \
      "2d112dfec2e2d9b75a971574d9116aa92249988177791659bbcd2ba15f23c20c  P_pbe-n-rrkjus_psl_1_0_0.UPF" \
      "84ad731864187f416f714e961c3ad2f04dcbf811618e724d277885c18cb470df  s_pbe_v1_4_uspp_F.UPF" \
      "5b1ebdea1e5ba743fba0100806206287e1f7f00460c7e6f19791446beaee0655  cl_pbe_v1_4_uspp_F.UPF" | sha256sum -c --quiet - ) \
 && MOUT=$(cd $W && $PY tools/space/k1_alpha.py g8 --root $R --choose_M) && echo "  $MOUT" \
 && { grep -qx "M = 20 (개정 2 Q3)" <<< "$MOUT" || { echo "⛔ choose_M 결과가 M = 20 이 아니다"; false; }; } && echo "  ✓ 지문 · plan · PP 넷 · M=20" \
 && echo "== ③ 본 런 입력 생성 (g8-inputs --M 20 · CPU 몇 초) — 40점 확인 · 탐침 10점 scf.in/scf.out 무변경 검증" \
 && PRE=$(mktemp) && trap 'rm -f "$PRE"' EXIT \
 && ( cd $D && find . -maxdepth 2 -mindepth 2 \( -name scf.in -o -name scf.out \) | LC_ALL=C sort | xargs sha256sum > "$PRE" ) \
 && ( cd $W && $PY tools/space/k1_alpha.py g8-inputs --root $R --dft_root $D --M 20 ) \
 && { ( cd $D && sha256sum -c --quiet "$PRE" ) || { echo "⛔ 기존 탐침 10점의 scf.in 또는 scf.out 이 바뀌었다"; false; }; } \
 && NI=$(find $D -maxdepth 2 -mindepth 2 -name scf.in | wc -l) && NF=$(find $D -maxdepth 2 -mindepth 2 -name frame.json | wc -l) \
 && NO=$(find $D -maxdepth 2 -mindepth 2 -name scf.out | wc -l) && ND=$(find $D -maxdepth 1 -mindepth 1 -type d -name 'k1g8_*' | wc -l) \
 && NA=$(find $D -maxdepth 1 -mindepth 1 -type d | wc -l) \
 && N253=$(find $D -maxdepth 1 -mindepth 1 -type d -name 'k1g8_T253.15_*' | wc -l) \
 && N333=$(find $D -maxdepth 1 -mindepth 1 -type d -name 'k1g8_T333.15_*' | wc -l) \
 && echo "  전체 폴더 $NA (253.15K=$N253 · 333.15K=$N333) · scf.in=$NI · frame.json=$NF · 기존 scf.out=$NO" \
 && { [ "$NI" = 40 ] && [ "$NF" = 40 ] && [ "$NO" = 10 ] && [ "$ND" = 40 ] && [ "$NA" = 40 ] && [ "$N253" = 20 ] && [ "$N333" = 20 ] || { echo "⛔ 40점 입력 수가 기대값과 다르다"; false; }; } \
 && echo "== ④ SCF 실행기 점검 (DRY_RUN · 계산 안 함) — GPU 빌드 · 랭크 1 · 유사포텐셜 · 40점 균일 · 건너뜀 10 · 대기 30" \
 && mkdir -p $R/logs && { DRY_RUN=1 LOCK=$R/g8_dft.lock bash $FC $D > $R/logs/g8_dft_m20_dry.log 2>&1; rc=$?; grep -a "GPU 빌드\|MPI 를\|유사\|균일\|DRY_RUN\|⛔" $R/logs/g8_dft_m20_dry.log | sed 's/^/  /'; NS=$(grep -ac " 완료(건너뜀)$" $R/logs/g8_dft_m20_dry.log); NW=$(grep -ac " 대기$" $R/logs/g8_dft_m20_dry.log); echo "  완료(건너뜀) $NS (10 이어야) · 대기 $NW (30 이어야)"; [ $rc = 0 ] && grep -aq "DRY_RUN — 계산은 하지 않았다" $R/logs/g8_dft_m20_dry.log && grep -aq "설정 균일성 ✓ (40점 동일" $R/logs/g8_dft_m20_dry.log && [ "$NS" = 10 ] && [ "$NW" = 30 ]; } \
 && echo "== ⑤ 띄움 — tmux k1g8 (GPU pw.x · 추가 30점 직렬 · 약 13.6 h · 점 앞마다 VRAM 여유 12,000 MiB 아래면 물러남)" \
 && tmux new -d -s k1g8 "MIN_FREE_MIB=12000 LOCK=$R/g8_dft.lock bash $FC $D > $R/logs/g8_dft_m20.log 2>&1" \
 && echo "  30 초 뒤 첫 화면" && sleep 30 && bash $WF $D \
 && { ! grep -aq "물러난다\|이미 도는 인스턴스" $R/logs/g8_dft_m20.log || { echo "⛔ 실행기가 시작하지 않았다:"; grep -a "물러난다\|이미 도는" $R/logs/g8_dft_m20.log | tail -2; false; }; } \
 && echo "✅ 띄움 (M=20 · 완료 10 건너뜀 + 추가 30점 시작) — 감시: watch -n 30 'bash \$HOME/work/k1_wt/tools/doping/watch_force_check.sh \$HOME/work/runs/k1_alpha_kgy_2026_12_07/g8_dft; tmux has-session -t k1g8 2>/dev/null && echo tmux k1g8 도는 중 || echo tmux k1g8 끝남; nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader'" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```
## kgy G8 DFT 40점 완료 · 표 · 장부 기록 · C2 부피 · 큐 블록 ① 재개 블록 (12-10)

- **40 점 완료 실측 (12-10 09:17:07 KST · 사용자 화면):** `완료 40 / 40 · 진행 0 · 문제 0` · 40 점 모두 16–18 회 SCF 수렴 · `점당 평균 26분 (30점 기준 · 직렬 연속차)` · `tmux k1g8 끝남` · GPU `3853 / 24576 MiB`.
- **왜 `--k1_block 1` 로 재개하나:**
  - `g8_dft` 뒤 블록 ① (최소판) 에 남은 런은 `C1 ±0.2 GPa` (2 런) + `C2` (4 런 · NVT) **6 런**뿐이며 전부 416 원자 `turbo` (카드 41 %) 라 kgy 에서 안전하게 돈다.
  - 블록 ② (`바깥 6 런 → 담금질 3×3×3 → C3 1,404 원자 turbo 98 % ⚠`) 에 들어가기 전에 멈춤 순서 ① 끝에서 자동으로 멈춘다 (비준 카드 `최소판 (멈춤 순서 ①) 이 끝나면 보고` · `⏩_개정_6_파일럿_G-mode_판정_kgy_2026_12_07` `⚠_1404_turbo`).
  - `C2` 를 돌려면 `c2_volume_A3` (개정 1 Q2: `⟨V⟩_NPT(293 K) of c1`) 결정이 필요하므로 이 블록에서 `k1_alpha.py c2-volume --apply` 를 함께 반영한다 (원시 부피 값은 화면에 찍지 않는다).
  - 블록 ① 이 끝나면 `C2` 의 `B_T_NVT_GPa` 가 생겨 `k1_alpha.py g8` 최종 판정과 블록 ① `readout` 을 바로 돌릴 수 있다.
- **하는 일:**
  - ① `tmux k1_q · k1g8` 없음 · GPU ≤ 8,000 MiB · `$D` 40 폴더 (`253.15K=20 · 333.15K=20` · `scf.in/frame.json/scf.out` 각 40 · 여분 0) · `watch_force_check.sh` `'완료 40 / 40 · 진행 0 · 문제 0'`
  - ② 봉인 worktree `~/work/k1_wt` (`2b87799e`) · 지문 여섯 (`k1_alpha.py` · `disorder_ensemble_diffusion.py` · `run_force_check_scf.sh` · `watch_force_check.sh` · `generate_dft_inputs.py` · `runs/static_ab/a/scf.in`) · `watch_k1_queue.sh` (`44f53041…`) · `plan check` · UMA 환경 지문 (`k1_env_reference.json` 대조)
  - ③ (장부 · 계획 변경 전 검사) `g8-table` 40 행 (`253.15K=20 · 333.15K=20` · 유한값 · 원시 값 미출력) · 40 점 `PWSCF WALL` GPU-h 합 · `g8_dft` 중복 `done` 없음 · `k1_stop.json` 없음 · `c2-volume` 사전 검사 (쓰기 없이 `main_c1_T293.15` 가용 확인)
  - ④ `ledger-add --run_id g8_dft --gpu_h <합> --status done` · `c2-volume --apply` (미결정일 때) · `plan check` (결정 6 건)
  - ⑤ `tmux k1_q` 띄움 (`--k1 queue --k1_root $R --k1_block 1 > $R/logs/queue_4_b1.log`) · 30 초 뒤 감시 화면 + 오류/멈춤 없음 확인.
- **가짜 HOME 시험 (`tools/space/test_k1g8_finish_block.sh`):** 구조 1 + 양성 2 (`c2_volume_A3` 미결정 · 기결정) + 음성 19 + `--mutate` 18/18 전수 빨강.

```bash
set +H
W=$HOME/work/k1_wt; R=$HOME/work/runs/k1_alpha_kgy_2026_12_07; D=$R/g8_dft; PY=/home/kgy/apps/miniforge3/envs/uma/bin/python; WF=$W/tools/doping/watch_force_check.sh; WS=$HOME/work/runs/watch_k1_queue.sh
( echo "== ① kgy 지금 — tmux k1_q · k1g8 없음 · GPU ≤ 8,000 MiB · G8 40/40 완료 · 문제 0" \
 && { ! tmux has-session -t k1_q 2>/dev/null || { echo "⛔ tmux k1_q 가 살아 있다"; false; }; } \
 && { ! tmux has-session -t k1g8 2>/dev/null || { echo "⛔ tmux k1g8 가 아직 살아 있다"; false; }; } \
 && GQ=$(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits) && GU=$(echo "${GQ%%,*}" | tr -d ' ') && echo "  GPU ${GU} / ${GQ#*, } MiB" \
 && { [ "$GU" -le 8000 ] 2>/dev/null || { echo "⛔ GPU 메모리가 이미 ${GU} MiB"; nvidia-smi | sed -n '/Processes:/,$p'; false; }; } \
 && { [ -d $D ] || { echo "⛔ $D 폴더가 없다"; false; }; } \
 && NI=$(find $D -maxdepth 2 -mindepth 2 -name scf.in | wc -l) && NF=$(find $D -maxdepth 2 -mindepth 2 -name frame.json | wc -l) \
 && NO=$(find $D -maxdepth 2 -mindepth 2 -name scf.out | wc -l) && ND=$(find $D -maxdepth 1 -mindepth 1 -type d -name 'k1g8_*' | wc -l) \
 && NA=$(find $D -maxdepth 1 -mindepth 1 -type d | wc -l) \
 && N253=$(find $D -maxdepth 1 -mindepth 1 -type d -name 'k1g8_T253.15_*' | wc -l) \
 && N333=$(find $D -maxdepth 1 -mindepth 1 -type d -name 'k1g8_T333.15_*' | wc -l) \
 && echo "  폴더 $NA (253.15K=$N253 · 333.15K=$N333) · scf.in=$NI · frame.json=$NF · scf.out=$NO" \
 && { [ "$NI" = 40 ] && [ "$NF" = 40 ] && [ "$NO" = 40 ] && [ "$ND" = 40 ] && [ "$NA" = 40 ] && [ "$N253" = 20 ] && [ "$N333" = 20 ] || { echo "⛔ 40점 파일 수가 기대값과 다르다"; false; }; } \
 && WO=$(bash $WF $D) && echo "$WO" | grep -a "완료 40 \|문제 " | sed 's/^/  /' \
 && { grep -aq "완료 40 / 40 · 진행 0 · 문제 0" <<< "$WO" || { echo "⛔ 미완 또는 문제 점이 있다 — 빼고 판정하지 않는다"; false; }; } \
 && echo "== ② 봉인 worktree (2b87799e · 바꾸지 않는다) · 지문 여섯 · 감시 · plan check · UMA 환경 지문" \
 && [ "$(git -C $W rev-parse HEAD)" = 2b87799e05f312e31b0a8b150bf2de1057e4a8a5 ] && [ -z "$(git -C $W status --porcelain --untracked-files=no -- tools db runs/static_ab)" ] \
 && ( cd $W && printf '%s\n' "699ae43fb96bf47ccb871dda616632841ad627fcc8b811fadd9b0691c0a46ca9  tools/space/k1_alpha.py" \
      "88d31fe22e78af544d3c41a5bf584fc38975e0e313a1e47e772d2350eb9fdcb7  tools/modelc_v3/disorder_ensemble_diffusion.py" \
      "e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh" \
      "ccd77252444a910c2b2c48ab6b1953ef93d6c928a01205ed4418fcf336371d68  tools/doping/watch_force_check.sh" \
      "758e05ca4191448c99626e6f1356f1a987ce76b4b3a80a7e8c0d7b53a770ce83  tools/doping/generate_dft_inputs.py" \
      "bfcc640cbe4de4b46c10223025ff02522f7e56e532118bbb8757aa5ed7fcc141  runs/static_ab/a/scf.in" | sha256sum -c --quiet - ) \
 && { [ -f $WS ] && [ "$(sha256sum $WS | cut -c1-64)" = 44f53041d270df85ae8723f95c705ef27b9306659c7bba9912be7d2d5dc811cd ] || { echo "⛔ watch_k1_queue.sh 없거나 해시가 다르다"; false; }; } \
 && ( cd $W && $PY tools/space/k1_alpha.py plan check --root $R ) \
 && ( cd $W && HF_HUB_OFFLINE=1 $PY -c 'import pathlib,sys; sys.path.insert(0,"tools/space"); import k1_alpha as k
W,R=pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2])
fp=k.collect_fingerprint("uma",driver_path=str(W/"tools/modelc_v3/disorder_ensemble_diffusion.py"))
ref=k.check_or_init_reference(R,fp,first_job=False)
print("  ✓ UMA 환경 지문 첫 잡 기준 일치 ("+ref["fingerprint_sha256"][:16]+"…)")' "$W" "$R" ) \
 && echo "== ③ G8 40점 표 (g8-table) · PWSCF WALL 합 · 중복 장부 없음 · c2-volume 사전 검사 (원시 값 미출력)" \
 && ( cd $W && $PY tools/space/k1_alpha.py g8-table --root $R --dft_root $D ) \
 && $PY -c 'import json,math,sys; d=json.load(open(sys.argv[1])); rows=d["rows"]; c={}; ok=(d.get("n")==40 and len(rows)==40)
for r in rows:
  T=round(float(r["T_K"]),2); c[T]=c.get(T,0)+1
  for k in ("P_uma_pot_GPa","U_uma_eV","P_dft_GPa","U_dft_eV"): ok=ok and math.isfinite(float(r[k]))
print("  표 행수",d.get("n"),"· 온도별",sorted(c.items())); sys.exit(0 if ok and c=={253.15:20,333.15:20} else 1)' "$R/g8_table.json" \
 && GPUH=$( $PY -c 'import re,sys,pathlib
D=pathlib.Path(sys.argv[1])
def wall_s(txt):
  m=re.findall(r"PWSCF\s*:.*?CPU\s+([^\n]+?)\s+WALL",txt)
  if not m: return None
  u={"d":86400,"h":3600,"m":60,"s":1}
  toks=re.findall(r"([\d.]+)\s*([dhms])",m[-1])
  return sum(float(v)*u[k_] for v,k_ in toks) if toks else None
outs=sorted(D.glob("k1g8_*/scf.out"))
ws=[wall_s(p.read_text(errors="replace")) for p in outs]
n_ok=sum(x is not None and x > 0 for x in ws)
if len(outs)!=40 or n_ok!=40:
  sys.stderr.write(f"⛔ PWSCF WALL 파싱 실패 ({n_ok}/{len(outs)})\n"); sys.exit(1)
tot_h=sum(ws)/3600.0
sys.stderr.write(f"  PWSCF WALL 합 = {tot_h:.3f} GPU-h (40/40 점 · 점당 평균 {tot_h*60/40:.1f} 분)\n")
print(f"{tot_h:.3f}")' "$D" ) \
 && { [ -n "$GPUH" ] || { echo "⛔ GPUH 가 비었다"; false; }; } \
 && { [ ! -e $R/k1_stop.json ] || { echo "⛔ k1_stop.json 이 있다 — 먼저 확인한다"; false; }; } \
 && ( cd $W && $PY -c 'import pathlib,sys; sys.path.insert(0,"tools/space"); import k1_alpha as k
rows=k.read_ledger(pathlib.Path(sys.argv[1])); st=k.run_state(rows,"g8_dft")
print("  g8_dft 현재 장부 상태:",st); sys.exit(0 if st!="done" else 1)' "$R" ) \
 && ( cd $W && $PY tools/space/k1_alpha.py c2-volume --root $R ) \
 && echo "== ④ 장부 기록 (ledger-add g8_dft) · C2 중심 부피 결정 (c2-volume --apply) · plan check" \
 && ( cd $W && $PY tools/space/k1_alpha.py ledger-add --root $R --run_id g8_dft --gpu_h "$GPUH" --status done --note "M=20 40pts (10 probe + 30 main) kgy GPU" ) \
 && ( cd $W && $PY -c 'import pathlib,sys; sys.path.insert(0,"tools/space"); import k1_alpha as k
R=pathlib.Path(sys.argv[1]); rows=k.read_ledger(R); plan=k.load_plan(R)
st=k.run_state(rows,"g8_dft"); cum=k.cumulative_gpu_h(rows); cap=plan["sealed"]["cap_gpu_h"]
print(f"  ✓ 장부 g8_dft={st} · 누적 {cum:.2f} / {cap:.1f} GPU-h"); sys.exit(0 if st=="done" else 1)' "$R" ) \
 && ( cd $W && $PY -c 'import pathlib,subprocess,sys; sys.path.insert(0,"tools/space"); import k1_alpha as k
R=pathlib.Path(sys.argv[1]); plan=k.load_plan(R)
if k.latest_decision(plan,"c2_volume_A3") is None:
  subprocess.check_call([sys.executable,"tools/space/k1_alpha.py","c2-volume","--root",str(R),"--apply"])
else:
  print("  c2_volume_A3 이미 결정됨 (유지)")
plan2=k.load_plan(R); sys.exit(0 if k.latest_decision(plan2,"c2_volume_A3") is not None else 1)' "$R" ) \
 && ( cd $W && $PY tools/space/k1_alpha.py plan check --root $R ) \
 && echo "== ⑤ 큐 재개 — tmux k1_q (--k1_block 1 · 최소판 남은 6 런: C1 둘 + C2 넷 · ② C3 1,404 원자 앞에서 자동 멈춤)" \
 && mkdir -p $R/logs && { [ ! -e $R/logs/queue_4_b1.log ] || { echo "⛔ $R/logs/queue_4_b1.log 가 이미 있다 — 덮지 않는다"; false; }; } \
 && tmux new -d -s k1_q "cd $W && HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 PYTHONUNBUFFERED=1 $PY tools/modelc_v3/disorder_ensemble_diffusion.py --k1 queue --k1_root $R --k1_block 1 > $R/logs/queue_4_b1.log 2>&1" \
 && echo "  30 초 뒤 첫 화면" && sleep 30 && K1_TMUX=k1_q bash $WS $R \
 && { tmux has-session -t k1_q 2>/dev/null || { echo "⛔ tmux k1_q 가 30 초 안에 끝났다 (로그 확인):"; tail -n 12 $R/logs/queue_4_b1.log 2>/dev/null; false; }; } \
 && { ! grep -aqE "⛔|Traceback|RefuseStart" $R/logs/queue_4_b1.log || { echo "⛔ queue_4_b1.log 에 오류가 있다:"; grep -aE "⛔|Traceback|RefuseStart" $R/logs/queue_4_b1.log | tail -5; false; }; } \
 && { [ ! -e $R/k1_stop.json ] || { echo "⛔ 큐가 k1_stop.json 으로 멈췄다"; false; }; } \
 && echo "✅ 띄움 (G8 40점 표 · 장부 기록 · C2 부피 · 큐 블록 ① C1+C2 재개) — 감시: watch -n 30 'K1_TMUX=k1_q bash \$HOME/work/runs/watch_k1_queue.sh \$HOME/work/runs/k1_alpha_kgy_2026_12_07'" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

- **실행 실측 (12-10 09:44:09 KST · 사용자 출력):** ①–⑤ 통과 · `g8-table` 40행 (`253.15K=20 · 333.15K=20`) · `PWSCF WALL 합 = 17.979 GPU-h` (40/40 · 점당 27.0분) · `ledger-add g8_dft done` (누적 `71.27 / 450.0 GPU-h` · 장부 31행) · `c2-volume --apply` (`결정 6 건` · 마지막 `c2_volume_A3`) · UMA 지문 일치 (`3ab6f56c7ab07df2…`) · `tmux k1_q` (`--k1_block 1` · `queue_4_b1.log`) 기동 (`C1 0/2 [진행]` · 지금 `c1_c1_T293.15_P+0.20 · md` · 예상 완료 ≈ 12-10 23시–12-11 01시 KST · ② `C3` 앞 자동 정지).

- **블록 ① 완료 실측 (12-11 07:19:12 KST · 사용자 watch):** `tmux k1_q` 정상 종료 (`[K1] 봉인 순서 끝 (이 블록)`) · `C1 2/2 · C2 4/4` 완료 (블록 ① 34/34 결측 0 · 누적 **`87.57 / 450.0 GPU-h`** · 장부 39행 · GPU `3.8 / 24 GB`) · 블록 ② (`main_c3_T233.15` 앞) 자동 정지 · 판독 미실행 (`results_seen = false` 유지) · `C3 · G7` (1,404원자 `turbo` 98% ⚠) 사용자 결정 대기.
## kgy K1 블록 ② 실행 블록 (바깥 6 · C3 · C4 · C5 · C6 · 14런 · 12-11)

- **사용자 결정 (12-11 07:38 KST · *'ㅇㅇ 가 권고대로 하자'* · 1저자 = 사용자 · 판독 전 `results_seen = false`):**
  - `C3 · G7` (1,404 원자 `turbo` · 12-07 kgy 드라이런 `fits` 23,984 / 24,576 MiB = 98 % · 현재 kgy GPU `3.8 / 24 GB` 동일) 을 포함해 **봉인 판 `2b87799e` 그대로 `--k1_block 2` 14런 전체**를 실행한다 (카드 · 코드 무변경 · 만약 `C3` 에서 실제 OOM 이 나면 앞선 바깥 6런과 `anneal_c3x3` 를 보존한 채 그때만 대안 개정).
- **순서 (14런 · 어림 ≈ 60–75 GPU-h → 전체 누적 ≈ 150–165 / 450 GPU-h):**
  `바깥 6런 (233 · 353 K · 416원자 turbo)` → `anneal_c3x3 (1,404원자 default)` → `C3 2런 (253.15 · 333.15 K · 1,404원자 turbo)` → `C4 (유연 셀 · 416원자)` → `C5 (dt 1 fs · 416원자)` → `anneal_c6 (d=0.5 · 416원자 default)` → `C6 2런 (416원자 turbo)`.
- **하는 일:** ① `tmux k1_q · k1g8` 없음 · GPU ≤ 8,000 MiB · `k1_stop.json` 없음 → ② 봉인 worktree (`2b87799e`) · 지문 셋 · `watch_k1_queue.sh` (`44f53041…`) · `plan check` · UMA 환경 지문 (`k1_env_reference.json` 일치) → ③ 블록 ① 34/34 완료 (`block1_complete=True`) · 결정 ≥ 6 (`c2_volume_A3` 있음 · `campaign_stop` 없음) · 블록 ② 미완(>0) · 상한 여유 확인 (원시 값 미출력) → ④ `queue_5_b2.log` 중복 방지 · `tmux k1_q` (`--k1_block 2`) 기동 · 30 초 뒤 감시 화면 + 조기 종료/오류/`k1_stop.json` 없음 확인.
- **가짜 HOME 시험 (`tools/space/test_k1_block2_block.sh`):** 구조 1 + 양성 1 + 음성 14 + `--mutate` 14/14 전수 빨강.

```bash
set +H
W=$HOME/work/k1_wt; R=$HOME/work/runs/k1_alpha_kgy_2026_12_07; PY=/home/kgy/apps/miniforge3/envs/uma/bin/python; WS=$HOME/work/runs/watch_k1_queue.sh
( echo "== ① kgy 지금 — tmux k1_q · k1g8 없음 · GPU ≤ 8,000 MiB · k1_stop.json 없음" \
 && { ! tmux has-session -t k1_q 2>/dev/null || { echo "⛔ tmux k1_q 가 살아 있다"; false; }; } \
 && { ! tmux has-session -t k1g8 2>/dev/null || { echo "⛔ tmux k1g8 가 살아 있다"; false; }; } \
 && GQ=$(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits) && GU=$(echo "${GQ%%,*}" | tr -d ' ') && echo "  GPU ${GU} / ${GQ#*, } MiB" \
 && { [ "$GU" -le 8000 ] 2>/dev/null || { echo "⛔ GPU 메모리가 이미 ${GU} MiB"; nvidia-smi | sed -n '/Processes:/,$p'; false; }; } \
 && { [ ! -e $R/k1_stop.json ] || { echo "⛔ k1_stop.json 이 있다 — 먼저 확인한다"; false; }; } \
 && echo "== ② 봉인 worktree (2b87799e · 바꾸지 않는다) · 지문 셋 · 감시 · plan check · UMA 환경 지문" \
 && [ "$(git -C $W rev-parse HEAD)" = 2b87799e05f312e31b0a8b150bf2de1057e4a8a5 ] && [ -z "$(git -C $W status --porcelain --untracked-files=no -- tools db)" ] \
 && ( cd $W && printf '%s\n' "699ae43fb96bf47ccb871dda616632841ad627fcc8b811fadd9b0691c0a46ca9  tools/space/k1_alpha.py" \
      "88d31fe22e78af544d3c41a5bf584fc38975e0e313a1e47e772d2350eb9fdcb7  tools/modelc_v3/disorder_ensemble_diffusion.py" \
      "9754324ccf5961d8cf71a4033dd141d74e3e28b9ab629ba785e094a210826332  db/structures/comp1_V0_k444.xyz" | sha256sum -c --quiet - ) \
 && { [ -f $WS ] && [ "$(sha256sum $WS | cut -c1-64)" = 44f53041d270df85ae8723f95c705ef27b9306659c7bba9912be7d2d5dc811cd ] || { echo "⛔ watch_k1_queue.sh 없거나 해시가 다르다"; false; }; } \
 && ( cd $W && $PY tools/space/k1_alpha.py plan check --root $R ) \
 && ( cd $W && HF_HUB_OFFLINE=1 $PY -c 'import pathlib,sys; sys.path.insert(0,"tools/space"); import k1_alpha as k
W,R=pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2])
fp=k.collect_fingerprint("uma",driver_path=str(W/"tools/modelc_v3/disorder_ensemble_diffusion.py"))
ref=k.check_or_init_reference(R,fp,first_job=False)
print("  ✓ UMA 환경 지문 첫 잡 기준 일치 ("+ref["fingerprint_sha256"][:16]+"…)")' "$W" "$R" ) \
 && echo "== ③ 블록 ① 34/34 완료 · 결정 확인 · 블록 ② 대기 런 · 상한 여유 (원시 값 미출력)" \
 && ( cd $W && $PY -c 'import pathlib,sys; sys.path.insert(0,"tools/space"); import k1_alpha as k
R=pathlib.Path(sys.argv[1]); plan=k.load_plan(R); rows=k.read_ledger(R)
b1=k.block1_complete(plan,rows); ids2=plan["sealed"]["stop_order"]["2"]
pend2=[i for i in ids2 if k.run_state(rows,i) not in ("done","missing")]
cum=k.cumulative_gpu_h(rows); cap=plan["sealed"]["cap_gpu_h"]
c2v=k.latest_decision(plan,"c2_volume_A3"); mode=k.latest_decision(plan,"inference_mode"); cs=k.campaign_stop_record(plan)
print(f"  블록 ① 완료={b1} · 블록 ② 대기={len(pend2)}/{len(ids2)} · 누적={cum:.2f}/{cap:.1f} GPU-h · mode={mode}")
ok = b1 and len(pend2)>0 and cum<cap and (c2v is not None) and (mode is not None) and (cs is None)
if not ok:
  sys.stderr.write("⛔ 블록 ② 시작 전제 미충족\n"); sys.exit(1)' "$R" ) \
 && echo "== ④ 띄움 — tmux k1_q (--k1_block 2 · 14런: 바깥 6 → C3 → C4 → C5 → C6 · 어림 ≈ 60–75 GPU-h)" \
 && mkdir -p $R/logs && { [ ! -e $R/logs/queue_5_b2.log ] || { echo "⛔ $R/logs/queue_5_b2.log 가 이미 있다 — 덮지 않는다"; false; }; } \
 && tmux new -d -s k1_q "cd $W && HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 PYTHONUNBUFFERED=1 $PY tools/modelc_v3/disorder_ensemble_diffusion.py --k1 queue --k1_root $R --k1_block 2 > $R/logs/queue_5_b2.log 2>&1" \
 && echo "  30 초 뒤 첫 화면" && sleep 30 && K1_TMUX=k1_q bash $WS $R \
 && { tmux has-session -t k1_q 2>/dev/null || { echo "⛔ tmux k1_q 가 30 초 안에 끝났다 (로그 확인):"; tail -n 12 $R/logs/queue_5_b2.log 2>/dev/null; false; }; } \
 && { ! grep -aqE "⛔|Traceback|RefuseStart" $R/logs/queue_5_b2.log || { echo "⛔ queue_5_b2.log 에 오류가 있다:"; grep -aE "⛔|Traceback|RefuseStart" $R/logs/queue_5_b2.log | tail -5; false; }; } \
 && { [ ! -e $R/k1_stop.json ] || { echo "⛔ 큐가 k1_stop.json 으로 멈췄다"; false; }; } \
 && echo "✅ 띄움 (블록 ② 14런 시작 · 바깥 6 → C3 → C4 → C5 → C6) — 감시: watch -n 30 'K1_TMUX=k1_q bash \$HOME/work/runs/watch_k1_queue.sh \$HOME/work/runs/k1_alpha_kgy_2026_12_07'" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

- **실행 실측 (12-11 07:57:02 KST · 사용자 watch):** `tmux k1_q` (`--k1_block 2` · `queue_5_b2.log`) 정상 기동 · `② 바깥 0/6 [진행]` (`main_c3_T233.15 · t 2.3 ps · eq · T 235 K`) · 누적 `87.57 / 450.0 GPU-h` · GPU `15.4 / 24 GB` (바깥 6런 ≈ 18 h → 12-12 새벽 `C3` 진입 예상 · 전체 블록 ② ≈ 60–75 h).

## kgy K1 잠정 판독 · 원시 진단 · 정식 보류 마감 (2026-12-13)

- **블록 ② 완료 실측 (12-13 18:50:33 KST · 사용자 watch):** 봉인 런 **48/48** 완주 (`done 47` · `missing 1`: `c6_c6_T253.15` · `undone 0` · `C3` 1,404원자 `turbo` OOM 없이 2/2 완료 · 누적 **`144.73 / 450.0 GPU-h`** · 장부 57행 · `kgy` GPU `3.8 / 24 GB` 비어 있음).
- **잠정 판독 (12-13 18:55 KST · 봉인 worktree `2b87799e` 무변경 · CPU · `g9` → 1차 `readout` → `g8` → 최종 `readout`):**
  - 원자료 지문 앞16: `k1_readout_provisional.json` `643b95f466e8049f…` · `g8_result.json` `7799ca41016d892b…` · `g9_result.json` `69fc525898a25eae…` · `k1_ledger.jsonl` `c34f68b57041cf4b…` · `k1_plan.json` `624d7efd2f6a1495…` · `g9/phonons.npz` `a45770ce77f858bc…`.
  - **판정:** **`headline = null` (머리값 보류 · `withheld` · `citable = false`)** — 사전등록 보류 사유 2건: ① `창 293.15 K 정상성이 배치 ['c1', 'c2'] 에서 떨어졌다 (§3 ⑦ · Q8 모든 시도)` (1차 시도 실패 · 2차 시도 통과), ② `G6 — NPT 와 NVT 길이 2σ_comb 밖` (`4.49 σ_comb` · `α_NPT(c1)` 대 `α_NVT(C2)` · `B_T_NVT = 18.067 ± 0.183 GPa`).
  - **나머지 게이트:** `G1` · `G-mode(turbo)` · `G3`(`rel +2.05%`) · `G4`(`σ 2.28e-6`, 연장 `none`) · `G5`(`p = 0.101`) · `G7`(`3×3×3` 통과) · `C4`(유연 셀 통과) · `C5`(`dt 1 fs` 통과) 전부 통과 · `G8`(40점 DFT) 라벨 `'G8 fail (UMA bias exceeds threshold)'` (`significant_beyond_2sigma = false` · `delta_alpha_no_cov = +2.71e-6` · `δα = +8.71e-5` · `2σ_boot = 1.53e-4` · `σ(βΔU) = 0.93 · 0.71 ≤ 2`) · `G9` `R(253 K) = 0.837` (`cold_caveat`) · 7점 음의 곡률(`|c|/σ_c = 2.11`, 불연속 0건) · `C6`(`d = 0.5`) `253 K` 1·2차 정상성 실패(`missing` · `f_hop = 0.193 / 0.172`), `333 K` `f_hop = 0.453` (`configuration changed`).
- **원시 진단 (12-13 19:09 KST · 새 계산 0건 · CPU 읽기 전용):** `c1–c3` 의 1차 G2 실패 7건 모두 `stationarity` 단독 실패(`nse 3.76–8.91`)이며 **`f_hop = 0.0` (`n_ev = 0`)**. 바로스탯이 없는 부피 고정 NVT(`c2_c1_T253.15_Vfix`)에서도 같은 `~0.02–0.04 GPa` 느린(`50–100 ps`) 압력 요동이 확인돼, 바로스탯 버그나 Li 확산이 아닌 **느린 집단 호흡 모드 대비 짧은 `140–200 ps` 창과 짧은 블록 SE 한계**가 `Q8` 과 `G6` 4.49σ 불일치의 직접 원인으로 규명됐다.
- **정식 보류 마감 (사용자 12-13 비준 *'권고대로 하고'*):** 마감 기록 `db/properties/space_k1_lpscl_alpha_T_closed_2026_12_13.json` · 결정 `D-2026-12-13-space-k1-lpscl-alpha-t-closed` (`active`) · 카드 `db/properties/space_k1_lpscl_alpha_T_estimand_2026_12_01.json` 마감 포인터 · 우주 허브 `kb/projects/space_battery_track_2026_11_29.md` §8 · `kb/open_items.md` 갱신 완료.
