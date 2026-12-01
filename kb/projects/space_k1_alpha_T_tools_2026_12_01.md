---
title: 우주 K1 α(T) 결과 전 도구 — 드라이버 NPT 경로 · 계획 · 환경 지문 · 판독 · 게이트 (계산 0 건)
date: 2026-12-01
updated: 2026-12-01
tags: [우주배터리, space-battery, K1, thermal-expansion, npt, mtk, uma, results-before, tools]
status: 도구 결과 전 커밋 (카드 §8 2 단계) · 개정 3 (열린 선택 일곱 + 새 Q23 결정 · Q14 규칙 · 12-01 저녁 고침 둘: 두 번 다 떨어지면 캠페인 멈춤 · Q23 = 2√2 × SE_끝 · 파일럿 생산 80 ps) 반영 · 실제 MD 0 건 · 0 단계 전 · 미정 15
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
> 카드 원문과 덮어쓰는 네 키 (`⏩_개정_1_EY_반영` · `⏩_사용자_결정` · `⏩_개정_2_FA_반영` · `⏩_개정_3_열린_질문_일곱`) 를 코드로 옮겼다. 충돌하면 카드가 이긴다.
> **계산 0 건** — UMA · fairchem 이 이 컨테이너에 없어서 시험은 전부 합성 자료 · 가짜 QE 출력 · **조화 상자 계산기** 위에서 돌았다
> (카드 G0 ② 가 말한 '싼 계산기 · 조화 결정'). EMT 는 Li · P · S · Cl 을 못 받고, LJ 는 G3 에 필요한 등온 B_T 를 식으로 주지 않아서
> 시험에 쓰지 않았다 (드라이버는 `--calc lj` 도 받는다).

## 1. 파일

| 파일 | 하는 일 | sha256 (커밋 시점) |
|---|---|---|
| `tools/space/k1_alpha.py` (새 파일) | 봉인 계획 (실행 목록 · 섞은 (T, 배치) 순서 · 멈춤 순서 ①② · 상한 450 GPU-h · 속도 시드 규칙) · 환경 지문 · 판독 (블록 평균 · 가중 최소제곱 · σ 규칙 · 곡률) · G1–G9 · 유연 셀 · 상한 멈춤 · 잠정 기록 | `f6859750075313a902e15b37fdf387c81f005aea0825ca0a7ef92a38a59dc1fa` |
| `tools/modelc_v3/disorder_ensemble_diffusion.py` (확장) | `--k1 queue · run` — 등방 MTK NPT (`--ensemble npt_mtk_iso`) · 전체 셀 MTK (`npt_mtk_full` · C4) · Langevin NVT (C2 · G-mode) · thermo · 결정적 속도 시드 · 잡마다 지문 대조 · 0 단계 잡 (G1 EOS · G9 포논 · G-mode 입력 · 담금질) · G2 재시도 · 연장 · 상한 멈춤 · 큐 잠금. 옛 경로 (Langevin · MSD · 아레니우스) 는 그대로 — 옛 selftest 15 개 그대로 통과 | `8c530c6bc4face292a7890eadaefadcd786ada3641455cc0f62d303ab5e615c1` |
| `tools/space/k1_alpha_mutations.py` (새 파일) | 깨기 (변이) 시험 — 게이트 줄을 하나씩 끄고 selftest 가 빨개지는지 | `ce28a14d2b512d0586b07e6e70e2291c7d97152f8a305b4308e15187570694a9` |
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
| 과도 판정 (개정 2 Q1 · 개정 3 Q14 · Q23) | `transient_check` · `transient_rule` · `pilot_readout` · `pilot_apply` · `resolve_run` · `campaign_readout` · 드라이버 `k1_execute` | Q23: 정상 궤적 (두 창 평균 같음) → 지남 · \|Δ\| = 2.7 SE_끝 → 지남 · 2.9 SE_끝 → 떨어짐 (문턱 2√2 ≈ 2.83 SE_끝) · 30 ps 까지 남는 1.5 % 경사 과도 (100 ps 파일럿 · 시드 0–29) → 첫 판정 통과 0/30 · 두 번째 통과 27 · 멈춤 3 (옛 판 첫 판정 18/30) · 파일럿 길이: 버림 40 뒤 6,000 점 (여유 2,000) · 옛 20 + 60 ps 는 4,000 점 (여유 0) · thermo 끝 줄 하나 모자라면 새 판 5,999 점 → 지남 · 옛 판 3,999 점 → '창이 모자라다' · Q14: 과도 없음 → 버림 20 · 40 ps 까지 남는 과도 → 버림 두 배 한 번 (40 ps) 뒤 통과 · 모든 런 eq 40 · 끝까지 가는 과도 → 두 번 다 실패 → 캠페인 멈춤 (세 번째 판정 · 더 늘리기 없음) · 멈추면 계획에 `campaign_stop` 만 (버림 · t_prod 없음) · 파일럿 뒤 39 잡을 하나도 안 푼다 · 판독은 α 숫자 없이 'campaign stopped …' · 큐는 장부 · 런 폴더를 안 건드리고 `k1_stop.json` · 버림이 두 배면 τ_V · σ_V 를 40 ps 뒤에서 잰다 |
| 결속 · 봉인 전 검사 (개정 3) | `decision_binding_problem` · `card_amend3_problem` · `pilot_margin_problem` · `seal_plan` | 옛 줄인 결정 id → 원장에 없음 → 봉인 거부 · 도구 '결정' Q 집합 ≠ 카드 개정 3 의 Q 집합 → 문제 · G8 이름표 넷이 카드 문구와 글자 그대로 · 파일럿 20 + 60 ps (두 번째 판정 여유 0 < 2,000 점) → 봉인 거부 |
| 상한 멈춤 | `cap_check` · `campaign_readout` · `canonical_path_guard` | 누적 + 견적 > 450 → 새 런 없음 · ① 미완이면 α̅_V 없음 · '미완결 · 잠정 (비준 불가 · 머리값 아님)' · `canonical_registry.json` 이면 어디든 안 쓴다 |
| 환경 지문 (FA Q7) | `collect_fingerprint` · `check_or_init_reference` | ASE · torch · 체크포인트 · 드라이버 sha 가 첫 잡과 다르면 거부 · 첫 잡을 밝히지 않으면 기준을 안 만든다 · 체크포인트가 원장과 다르면 · 도구가 커밋된 판이 아니면 (UMA 본 런) 거부 · 큐가 도는 사이 바뀌면 다음 잡에서 거부 |
| MTK 클래스 | `require_mtk` | IsotropicMTKNPT 를 지운 ASE → 아무 잡도 시작 안 함 (장부 비어 있음) |

드라이버 쪽 시험 (조화 상자 · 52 원자 · 아주 짧은 길이로 줄인 계획): 큐가 봉인 순서대로 · 담금질 검사 (PS₄ · 음이온 MSD · FIRE 수렴 · 시도 수) ·
thermo 총압 = P_pot + 2E_kin/(3V) · 등방 MTK 셀 모양 유지 · 같은 (run_id, attempt) → thermo 바이트 같음 · G2 실패 → 새 시드 한 번 → 결측 ·
`--ensemble` 불일치 · 순서 밖 · ① 전 ② 블록 · 봉인과 다른 계산기 · 옛 경로에 NPT · 같은 루트에 두 번째 큐 → 거부 · 죽은 연장은 덧붙은 줄을 잘라 내고 잇는다 · 드라이버 출력 (EOS · 포논 npz · G-mode ·
run_summary) 을 판독 함수 · CLI 가 그대로 읽는다.

## 3. 실제 단계 순서 (봉인 순서 그대로 · 기계 중립)

봉인 순서 (`plan seal` · 시드 = 결정 ID sha256 앞 8 자리 = 958228948 · Q19 · 개정 3 때 id 를 원장 id 로 고쳐 바뀌었다):

- **① (최소판)** G1 EOS → G9 포논 → G-mode NVT 253.15 · 333.15 K → 담금질 c1 · c2 · c3 → **파일럿 c1 333.15 K (20 + 80 ps · 개정 3)** → G-mode 판독 →
  주 창 15 런 (섞은 순서: c3 333 → c3 313 → c2 273 → c1 273 → c1 293 → c3 293 → c3 273 → c2 333 → c1 333 → c1 253 → c2 293 → c2 313 → c1 313 → c3 253 → c2 253) →
  G8 UMA 253 · 333 (52 원자) → G8 DFT (외부 · QE GPU) → C1 ±0.2 GPa → C2 네 런
- **②** 바깥 6 런 (c3 233 → c1 233 → c2 233 → c2 353 → c1 353 → c3 353) → 담금질 3×3×3 → C3 두 런 → C4 → C5 → 담금질 c6 → C6 두 런

카드 §4c 의 '0 단계 → 담금질 → 주 창' 과 다른 곳 하나: 파일럿이 c1 을 쓰므로 담금질이 파일럿보다 앞선다 (G-mode NVT 는 DFT V₀ × 8 이라 담금질 전).

단계 사이의 결정 (큐는 결정이 없으면 멈춘다 · `k1_alpha.py plan decide` 또는 판독의 `--apply`):

| 언제 | 결정 열쇠 | 무엇으로 |
|---|---|---|
| G1 EOS 뒤 | `g1` | `k1_alpha.py g1 --points <R>/g1/eos_points.json --apply` — 떨어지면 MD 를 던지지 않는다 (카드 개정) |
| 파일럿 뒤 | `t_prod_ps` · `discard_ps` · `throughput_ps_per_h_416` · (`campaign_stop`) | `k1_alpha.py pilot --run_dir <R>/runs/pilot_c1_T333.15 --apply` — 개정 3 Q14: 첫 판정이 떨어지면 같은 파일럿 궤적에서 버림 40 ps 로 한 번 더 · 그래도 떨어지면 `campaign_stop` 만 적는다 (버림 · t_prod 를 안 쓴다 · 큐는 파일럿 뒤의 어떤 잡도 시작하지 않는다 · 다음은 새 사용자 결정) |
| G-mode 판독 뒤 | `inference_mode` | `k1_alpha.py gmode --eval <R>/gmode/gmode_eval.json --apply` |
| 주 c1 293.15 K 뒤 | `c2_volume_A3` | `k1_alpha.py c2-volume --apply` |
| G8 UMA 뒤 | (DFT 입력) | `g8-inputs --probe` → DFT 5 장 → `g8-table` · `g8 --choose_M` → `g8-inputs --M 20 또는 40` → DFT → `g8-table` → `ledger-add --run_id g8_dft` |
| 판독 | — | `k1_alpha.py readout` → `<R>/k1_readout_provisional.json` (citable false · 정본 레지스트리에 안 쓴다) |

(`<R>` = 캠페인 루트 · 모든 명령에 `--root <R>`.) 기계: 카드 확인 칸 ④ = gabia 하나. 사용자가 새 학교 GPU 서버 (RTX 3090 셋) 로 옮기면
**새 결정** · 새 캠페인 루트 · 그 기계에서 첫 잡 (`--k1_first_job`) 부터 (지문 기준이 기계 · 판을 묶는다 · G1 · G-mode 도 그 기계에서 다시).
도구는 경로를 박지 않는다 — 체크포인트 캐시가 기본 자리 (`~/.cache/fairchem` · `~/.cache/huggingface`) 밖이면 `K1_UMA_CHECKPOINT=<파일>` 로 준다.
서버 붙여넣기 블록은 아직 쓰지 않았다.

## 4. 시험 결과 (커밋 시점)

- `python3 tools/space/k1_alpha.py --selftest` → **185/185** (개정 3 · 두 번째 고침 뒤 · ≈ 12 s · 1 스레드 BLAS)
- `python3 tools/modelc_v3/disorder_ensemble_diffusion.py --selftest` → **48/48** (옛 15 그대로 + K1 33 · ≈ 10 s)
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
- `python3 tools/convention_check.py` → **0 위반** (드라이버의 K1 하위 파서는 `required=True` 를 쓰지 않는다 — 셸 러너 대조가 옛 러너의 필수 인자로 읽어서 · 손으로 거부한다)
- 이 컨테이너는 작은 고유값 문제에서 BLAS 스레드 경합으로 100 배 느렸다 (eigh 156×156 8 번: 2.9 s → 1 스레드 0.03 s). 변이 시험은
  `OPENBLAS_NUM_THREADS=1` 로 돈다 (결과는 같다).
- 별도 탐침 (selftest 아님 · 한 번): 같은 조화 상자 27 원자 30,000 스텝 — MTK B_fluct 19.19 GPa (참 20 · −4 %) · Berendsen 2×10⁶ GPa.

## 5. 열린 질문 (카드가 정하지 않았다 · 권고값으로 돈다 · 판독 기록에 `open_choices_pending` 로 같이 적힌다)

번호는 `k1_alpha.OPEN_CHOICES` 와 같다 (`status` 가 '결정' · '미정'). 개정 3 뒤 결정 여덟 (Q1 · Q2 · Q3 · Q5 · Q12 · Q14 · Q21 · Q23) · 미정 15 — Q4 · Q6 · Q7 · Q8 · Q9 · Q10 · Q11 · Q13 · Q15 · Q16 · Q17 · Q18 · Q19 · Q20 · Q22.
사용자가 정하면 카드 개정 + 도구 상수로 고친다 (결과 전 · 그 뒤 selftest · 변이). 판독 기록은 `open_choices_decided` 와 `open_choices_pending` 을 따로 적는다.

1. **Q1 G8 이름표 — 결정 (개정 3)** · 개정 2 문구 글자 그대로 (점 추정 > 1e-5 → 'G8 fail (UMA bias exceeds threshold)') · 나머지 둘은 §4 G8 원문 그대로 · 2σ 유의 여부는 따로.
2. **Q2 G8 의 B_T — 결정 (개정 3)** · C2 의 NVT B_T (G6 과 같은 값).
3. **Q3 대조 런 길이 — 결정 (개정 3)** · C1 · C3 20 + 200 · C2 20 + 140 · C4–C6 20 + t_prod · G8 UMA 20 + 200 (20 = 버림 · Q14 로 두 배면 같이).
4. **Q4 C5 감쇠** — 권고: 시간 고정 (200 fs · 2 ps) · dt 만 바꾼다.
5. **Q5 C3 · C6 담금질 — 결정 (개정 3)** · 50 ps.
6. **Q6 C6 온도** — 권고: 창 두 끝 253.15 · 333.15 K.
7. **Q7 G2 재시도 자리** — 권고: 떨어진 런 바로 뒤.
8. **Q8 §3 ⑦ 정상성 셈** — 권고: 재시도로 통과한 시도까지 센다 (보수).
9. **Q9 불연속 셈** — 권고: 잔차 > 4σ 점이 하나라도 있는 배치 수 ≥ 2 (보수).
10. **Q10 골격 허수 모드 기준** — 권고: 고유벡터 무게 Σ_골격 |e|² > 0.5.
11. **Q11 G9 V₀ · 이완 · 변위 · q** — 권고: DFT V₀ (구조 파일) · fmax 0.005 eV/Å · 변위 0.01 Å · 2×2×2 에 맞는 q 8 개.
12. **Q12 G-mode 파일럿 프레임 — 결정 (개정 3)** · 333.15 K.
13. **Q13 연장 길이** — 권고: t·(σ_within/σ_target)² 를 100 ps 로 올림 (최대 600).
14. **Q14 과도 판정이 떨어지면 — 결정 (개정 3 · 미리 정한 규칙 · 12-01 저녁 읽기 고침)** · 버림을 한 번만 두 배 (20 → 40 ps · 모든 런) · 같은 판정을 한 번 더 (같은 파일럿 궤적 · 새 MD 없음) · 그래도 떨어지면 **α(T) 캠페인 전체 멈춤** — 파일럿 뒤의 어떤 잡도 시작하지 않는다 (주 · 바깥 · G8 · C1–C6 · C3 · C6 담금질 · G-mode 판독) · 기록 'campaign stopped — pilot transient not settled (Q14)' · 다음은 새 사용자 결정 · 더 늘리지 않는다. (옛 읽기 — 333.15 K 런만 결측으로 건너뜀 — 는 카드 ⟲ 줄에 남겼다.)
15. **Q15 NVT 런 정상성** — 권고: 같은 규칙을 P_total 에.
16. **Q16 G1 이완 문턱** — 권고: 0.01 eV/Å (미수렴 점이 있으면 G1 판정 불가).
17. **Q17 G8 스냅숏 격자** — 권고: 5 ps (≥ 2τ_V) 격자 40 점 · M = 20 이면 짝수 번째 · 탐침 5 장은 8 번째마다 (두 집합에 다 든다).
18. **Q18 담금질 다시 뽑기 시드** — 권고: c + 1000·k (c3x3 은 33 · c6 은 6 · 스왑 시드는 결정 규칙).
19. **Q19 섞는 순서 시드** — 권고: 결정 ID sha256 앞 8 자리 (사람이 고르지 않는다).
20. **Q20 연장 이어 돌리기** — 위치 · 운동량 · 셀만 잇고 Nosé–Hoover 사슬 · 바로스탯 운동량은 0 에서 다시. 권고: 그대로 · 버림 없음.
21. **Q21 GPU 셋 — 결정 (개정 3)** · RTX 3090 × 3 이어도 처음에는 직렬 큐 하나 (잠금).
22. **Q22 '드라이버 판'** — FA Q7 의 '드라이버' 를 MD 드라이버 sha256 과 NVIDIA 드라이버 판 둘 다로 읽었다 (둘 다 대조). 권고: 그대로.
23. **Q23 과도 판정의 SE — 결정 (개정 3 · 12-01 저녁 · 두 번째 고침에서 문턱 확인)** · 두 평균의 차에 대한 2 SE 판정 · 두 창 모두 끝 창 (마지막 20 ps · 정상 구간) 의 블록 SE — **|평균(버림 뒤 첫 20 ps) − 평균(마지막 20 ps)| ≤ 2√2 × SE_끝** (≈ 2.83 SE_끝) · 첫 창의 SE 는 안 쓴다. 1.5 % 경사 과도 (30 ps 까지) 의 첫 판정 통과 18/30 (옛 판) → 0/30.
    확인 끝 (12-01 저녁 · 사용자 '권고대로'): 지시 문구 '2 × SE_끝' 은 2√2 로 · 파일럿은 20 + 80 ps 로. 남는 것 — 과도가 없는 파일럿의 거짓 멈춤: 합성 AR1 (σ 0.1 % · 1,000 번 · 100 ps 파일럿 · 버림 20 · 40) 에서 캠페인 멈춤 τ_V 0.1 · 1 · 2 ps → **2.8 · 11.4 · 18.3 %** (첫 판정 통과 89.8 · 73.3 · 64.2 %) · 2 × SE_끝 (80 ps) 였다면 10.6 · 21.7 · 29.7 %. 카드 §3b 의 τ_V 1–2 ps 에서는 20 ps 창 하나에 독립 표본이 5–10 개뿐이라 블록 SE 가 흔들린다 · 멈춤은 사용자 결정 자리라 결과를 망치지는 않는다.

## 6. 이 도구들이 못 하는 것

- MD · DFT 를 대신 판정하지 않는다 — 판독 기록은 늘 잠정 (provisional · citable false) 이고 머리값 칸은 모든 보류 이유가 비었을 때만 채운다.
  마감 기록 (카드 §8 5 · `space_k1_lpscl_alpha_T_closed_<날짜>.json`) 은 사람이 비준 뒤 쓴다.
- ASE MTK 사슬은 3N 자유도로 데운다 — 질량 중심 운동량을 0 에서 시작하므로 내부 온도는 T·3N/(3N−3) (416 원자 +0.24 % · 52 원자 +1.9 %).
  thermo 의 T 는 3N 으로 재서 목표와 같다. MTKNPT 는 구속을 안 받아 고칠 수 없다 — 기록만.
- ASE 3.28+ 는 Langevin `fixcm=True` 가 NVT 분포를 엄밀히 표본하지 않는다고 경고한다 (작은 계에서 두드러짐). C2 · G-mode 는 카드대로
  관례 Langevin 을 그대로 쓴다 — 416 원자에서 α_NVT 에 주는 몫은 0.2 % 아래로 어림한다 (어림 · 측정 아님).
- 블록 평균 SE 는 고원이 없으면 하한이다 (`se_warn`). 케이지 틀은 시작 구조에서 한 번 세운다 — 유연 셀이 크게 비틀리면 약해진다.
- 파일럿 과도 판정 (20 ps 창 둘 · 개정 2 Q1 · Q23) 은 τ_V 1–2 ps 에서 통계적으로 약하다 — 정상 파일럿도 두 판정이 다 떨어져 캠페인이 멈출 수 있다 (§5 Q23 의 비율 · 합성 시험 · 실측 아님).
- GPU-h 는 벽시계 × `--k1_gpu_share` 다 (공유 점유를 재지 못한다 · 기본 1 = 보수).
- 실험 · 문헌 α 와 대조하지 않는다 (카드 5b · 5c).

관련: `kb/reviews/claude_EY_reconcile_space_k1_alpha_T_card_2026_12_01.md` · `kb/reviews/claude_FA_reconcile_space_k1_alpha_T_card_r2_2026_12_01.md` ·
허브 `kb/projects/space_battery_track_2026_11_29.md` §8.
