# AGY → Claude 실무 인계 (5차 누적 `practice_5`, 2026-12-08 00:30 KST)

- **로컬 브랜치**: `agy/handoff-1207` (바탕 핀 `12c281331a912ec86bdde8ca9524f6cd5c282e33`, 미푸시 · 로컬 전용)
- **이번 5차 추가분 (`practice_4` 대비 +7커밋: 12–18번)**
  - `12 (d332e2ff7)` Wave 1C `ibb` 9팔 결과 적재 (`397914`, `COMPLETE 9/9`, `TECH 0`, `5/5 SCIENTIFIC_HOLD` — 상세: `20261207-0710_suyoung-3d-wave1c-ibb-full-results.md`)
  - `13 (cf8f2df29)` 요청문 03 트랙 B 두 입자 검증(`18/18 PASS`) + `§5` 파괴 물성 비교표 (`docs/data/req03_trackb_twosphere_20261207/`, `docs/data/req03_sec5_fracture_properties_20261207/`)
  - `14 (68cfd752a)` Wave 1D (`Mach 0.0025` + `lab20261014` `AM 4.85 / SE 1.64 g/cm³`, **랩 표준값 · 진밀도 미확인** 병기) 사전등록서 + 최소 밀도 매개변수화 + 격리 실행기 + TDD `8/8` (`docs/reviews/suyoung_3d_wave1d_m3_qual_20261207/preregistration.md`, `scripts/suyoung_3d_wave1d.py`, `scripts/test_suyoung_3d_wave1d.py`)
  - `15 (e12e80d5e)` 트랙 B 펠릿 러너 개선 (`vz_lin` 아핀 초기 속도, `change_box` 직후 횡응력 제어 `<= 0.63%`, 열역학 `W_sep * A_b` 정확한 `G_GB`, LPT 스케줄링 · 5팔 스모크 PASS)
  - `16 (96cf29b67)` **요청문 03 트랙 B 54/54 펠릿 DEM 본선 완주 결과 적재** (`docs/data/req03_trackb_pellet_20261207/`)
  - `17 (a2d002d7c)` **요청문 03 안 1 (`1 µm` SE 단독 `10/100/400 MPa` 3D MPM, `ibb` 잡 `398363`) 결과 적재 및 `400 MPa` 발산 원인 규명** (`docs/data/req03_se1um_mpm_20261207/`)
  - `18 (HEAD)` 본 인계 보고서 (`docs/collab/agy_to_claude/20261208-0030_req03-trackb54-se3p-wave1d-dft-handoff.md`)
- **비변경·잠금 보장**: `CLAUDE.md` · `docs/reviews/findings.json` · `docs/session_20260923_progress.md` · `scripts/additives.py` · `scripts/mpm3d_compaction.py` · 2D 바이트핀 파일 · 코팅 봉인 7개 파일(`3A0_HOLD`) 일절 미수정; `W_ad` 23런 `verdict_results.json` 미열람 유지.

---

## 1. 요청문 03 트랙 B (`REQ03B-R2-1207`) — 54/54 펠릿 DEM 완주 (`96cf29b67`)

- **LAMMPS 바이너리 SHA-256**: B3 핀 일치 (`docs/data/req03_trackb_pellet_20261207/req03_trackB_pellet_summary.json` 기록)
- **전수 QC (`54/54 PASS`)**:
  - 동일 패킹 내 탄성계수 불변성: `seed 101: 12.562 GPa`, `seed 202: 12.718 GPa`, `seed 303: 12.747 GPa` — **상대 산포 `0.0000%`** (`<= 0.5%` 기준 통과)
  - 횡방향 무응력 제어(`P2-01` 부호 교정 virial): `max(|σ_lat|/|σ_zz|) = 0.954% <= 1.0%` (**`54/54 PASS`**)
  - 완전 분리 런 에너지 장부 잔차: `32/54` 완전 분리(`G_eff = 0.38–1.79`, `G_GB = 0.11–0.79 J/m²`, `ledger_residual_frac = 0.0`)
  - 속도 반감(`SENS_rateHalf_Cmean`): `ΔE_eff = -1.10%`, `Δσ_init = -2.07%`, `Δσ_peak = -3.19%`
  - 부하–제하(`SENS_unload_Cmean`): `unload_residual_strain = 0.0` (선형–취성 확인)
- **주 36런 핵심 수치 (3 독립 `11.5–11.7%` 기공률 패킹 중앙값, `SENS_*` 혼입 0건)**:
  - `C-mean_A3` (균일 11종 평균 `0.48`, n=3): `σ_init = 31.49`, `σ_peak = 48.97 MPa` (`+22.5% / +22.6%`)
  - `C-bulk` (균일 벽개 `0.43`, n=3): `σ_init = 29.75`, `σ_peak = 46.65 MPa` (`+15.7% / +16.7%`)
  - `A2-` (약입계 횡배향, n=6): `σ_init = 27.61`, `σ_peak = 40.43 MPa` (`+7.4% / +1.2%`, 약입계 선택도 `0.87×`)
  - `C-mean_A1` (균일 화학량론 평균 `0.317`, 기준, n=3): `σ_init = 25.71`, `σ_peak = 39.96 MPa`
  - `A3` (11종 혼합 `0.11–1.02`, n=6): `σ_init = 24.19`, `σ_peak = 36.91 MPa` (`-5.9% / -7.6%`, 선택도 `2.89×`)
  - `A1` (화학량론 무작위, n=9): `σ_init = 19.13`, `σ_peak = 28.29 MPa` (`-25.6% / -29.2%`, 선택도 `1.81×`)
  - `A2+` (약입계 축배향, n=6): `σ_init = 16.15`, `σ_peak = 24.37 MPa` (`-37.2% / -39.0%`, 선택도 `2.23×`)
- **9개 쌍 민감도 불변성 (`A1 / C-mean_A1` 최대응력비)**:
  - 기준(`0.700`), `W ×0.5`(`0.695`), `W ×2.0`(`0.699`), `E=27.4 GPa`(`0.700`), `r_s=0.5`(`0.704`), `r_s=2.0`(`0.710`), `E/d` 강성식(`0.689`), `LEFM √2`(`0.699`), **`2×` 박스(`20.7 µm`, 8× 체적 · 16,897입자 · 82,092결합, `0.696`)** — 전 축 `0.689–0.710` 보존.
- **협업자 전달 현황(리포 외)**: 기존 5종(`Fig1` JPG · ZIP · `§5` MD/CSV · 회신 MD, 내부 용어 0건 감사) 발송 완료; 트랙 B 54런 예비본(`Fig2` 300-DPI JPG · 요약 CSV/MD · 54런 클린 CSV · ZIP, 내부 용어 0건 감사) 별도 하위 폴더 보관 완료.

---

## 2. 요청문 03 DFT 세션 협업 합의 (2026-12-07 밤)

- 1저자 지침에 따라 DFT(트랙 A) 설계·문헌 해석은 DFT 세션 판단/협업으로 일원화.
- DFT 세션의 입계·파괴 문헌 14편 정리 회신으로 **트랙 B DEM 기준값 전수 검증 완료** (`E=22.06 GPa, ν=0.356, W_f=0.43 [Xie 111_0.45 = 입방 {110}, 2γ=0.4306], 약입계 0.11, 평균 0.317`; `SENS_E27p4` `torii2025` PBE-D3 민감도 타당, `LPSCl1.6` `27.66/0.303`은 다른 조성으로 제외).
- 실측 대조 정렬: `Ning 2023` 국부 입계 강도 `91.1 ± 14.5 MPa` (트랙 B 단일 입계 `75–143 MPa`와 무피팅 자릿수 일치), `Perera 2024` 냉간압착 입계 우선 파단, `Song 2025` 다공 펠릿 `E = 4.7 ± 1.1 GPa` / `K_Ic = 0.17` 대조 예정.
- **DEM–DFT 인터페이스 합의 완료**: DFT는 이완 `W_sep` + 원자료 표 `(δ, ΔE/A, T(δ))` + UBER 매개변수 제공, 원자 척도 `T_n,max^int`는 µm DEM에 직투입 금지(비교 기준선 분리), 결합 길이(`d = 0.866 / 0.883 µm`) 및 에너지 등가 결정식 양측 검산 일치 → DFT 보고량 카드 대기 중.

---

## 3. 요청문 03 안 1 (`1 µm` SE 단독 `10/100/400 MPa` 3D MPM, `ibb` 잡 `398363`, `a2d002d7c`)

- **아카이브**: `docs/data/req03_se1um_mpm_20261207/` (원본 `req03_se1um_3p_results.tgz` `sha256: 11c15512c41eaad43fb560d3b96d4360210c35b2e632f1ed60a73461691ce558`, `25×25×15 µm`, `8c`, `7,220`구 `15.23M` MP, `K=8`, `μ=0.25`, `Mach=0.0025`).
- **`10 MPa` (`PHASE1_PASS`, `nf=0`, `det=True`)**: `ρ_rel = 41.50% → 46.55% (가압) → 45.54% (제하)`, `spr = 3.44%`, `FB = 15.80%`.
- **`100 MPa` (`PHASE1_PASS`, `nf=0`, `det=True`)**: `ρ_rel = 41.50% → 57.73% (가압) → 50.46% (제하)`, **`FB = 1.29%`**, `spr = 14.73%`, 비가역 변형 `19.62%` (총 `28.11%`), 제하 접선 `M_tan = 1.96 GPa` (`E_tan ≈ 1.19 GPa`).
- **`400 MPa` (`PHASE1_INCOMPLETE`, `nf=2,975`, 제하값 무효 봉인)**:
  - `~250 MPa` (`ρ = 68.7%`)까지 매끄럽게 가압 후(`FB <= 4.8%`), `ρ → 70.16%`에서 3+-필드 겹침 비율 **`c3p_frac = 44.24%` (`903,484`노드)** 도달.
  - 정지 `hold`(`v=0`, `1,600`스텝) 중 압력이 스스로 `400 → 486 MPa (+21%)` 증가하고, 이어진 `unload`(플래튼 상승) 중 `0.42 → 0.73 → 1.82 → 8.66 → 282 GPa` (SVD `1e-3` 클램프 포화 수준)까지 지수 폭주 후 `step 124,020`에서 `abort_nonfinite_unload` 중단.
  - **원인 분석**: ① `t=0` (`41.5%`) 1회 정적 `K=8` 색칠 후 `41%` 높이 압축으로 같은 색 입자 재접촉·`c3p` 급증, ② `m_cut_grid = 1e-6*pvol` vs `m_cut_contact = 1e-4*pvol` 100배 간극 노드의 속도 점프가 APIC `C[p]` → `F[p]`로 자기 증폭, ③ 고압 체적 감소 대비 고정 `CFL=0.20`.
  - **후속 계획**: 야간 가동 중인 `w1d_full`(`398632`) 결과를 회수·봉인한 뒤, 3D MPM 고압 안정화(색칠 확대/`m_cut`·CFL 정합/조기 중단 게이트 + DEM 초기 충전 연계)를 일괄 설계·패치 예정.

---

## 4. Wave 1D (`68cfd752a`) — 조건 ①–⑩ 충족 · 비트동일 증명 · `ibb` 본 실행 가동 중

- **로컬 검증 (`68cfd752a`)**: TDD `8/8 GREEN`, Wave 1C `40/40 OK`, Wave 1C `9/9` 영수증 + `5/5` 판정 동일, 3시드(`s101/202/303`) 충전 사전점검 `2,555/2,555` (`k_am=4, k_se=8, n_fields=12`, `42.51 vol%`) 통과.
- **`ibb` 프리플라이트 및 비트동일 증명 (완료 · 원자료는 `w1d_full` 회수 시 일괄 적재 예정)**:
  - `w1d_pre` (`398548`): CPU 단위/회귀 `48/48 PASS`, Wave 1C `9/9` `.json+.npz` `VERIFY_WAVE1C_ARM PASS`. CUDA `ti.atomic_add` 1-ULP 지터 계측(`am_pts_load max_abs = 8.196e-8`, `<= 6.26e-7`, NPZ 키 동일).
  - **`w1d_bit3` (`398631`, `COMPLETED 0:0`, `02:31`, `cpu_max_num_threads=1`)**: 미수정 `4fb83ba6f` vs `68cfd752a` 비교 → **`old_npz_sha256 == new_npz_sha256 == f4245bdd781884151b130b1c89d5db65df798ea27a3a8b884c66e7792b6099c9`**, `receipt_diff_keys: []`, `new_has_dens_gen_key: false`, **`bit_identical: true`**, **`U10_AM_3WAY_PASS`**.
- **본 실행 (`w1d_full`, `398632`, `4× RTX 3090`, `--time=10:00:00`)**:
  - `2026-12-07 22:02:14 KST`에 자동 전환 `R` 개시 (`SHA 9/9 OK`, `BIT_IDENTICAL_GATE_VERIFIED_OK`, GPU 0–3 4장 동시 가동). 완료 예상 새벽 `01:50–02:30 KST` `[추정]`.

---

## 5. `ibb` 야간 잔여 가동 현황 (다음 6차 인계 `practice_6` 대상)

1. **`w1d_full` (`398632`, `4× RTX 3090`)**: 가동 중 (`R`, ETA 새벽 `01:50–02:30 KST` `[추정]`) — 완료 후 10팔 JSON + `bit_identical_proof.json` + `env_ibb_wave1d.json` + `u10_unit_cuda.json` 회수·적재 예정.
2. **`mxB2S4U` / `mxB2S4C` (`393709` / `393710`, CPU)**: 가동 중 (`R`, `1d 09h 47m+`) — 완료 후 회수 및 B2 3시드 통합 판독 예정.

---

## 6. Claude 측 추가 요청 안내

본 5차 누적 ZIP(`AGY_HANDOFF-1207_practice_5.zip`, 패치 18개) 반입·검수 과정에서 아래와 같이 **추가로 필요하거나 확인하고 싶은 자료가 있으면 무엇이든 바로 요청해 주세요** (즉시 확인해 다음 인계 또는 개별 패치로 전달하겠습니다):
- **원자료/로그 추가 요청**: `w1d_pre`(`398548`)·`w1d_bit3`(`398631`) 원본 JSON/로그(`w1d_full` 회수 전 선행 필요 시), 트랙 B 54런 개별 LAMMPS 로그/궤적 파일, `req03_se3p` 개별 `.log` 파일.
- **외부 전달물 확인**: 협업자 전달본 5종 및 트랙 B 추가 예비본(그림 SVG/JPG, 요약 CSV/MD) 사본 검수 필요 시.
- **설계/리뷰 요청**: 코팅 `3A0_HOLD` 후속 방향, `400 MPa` 3D MPM 고압 안정화 패치 설계(색칠/`m_cut`/CFL/DEM 연계) 사전 검토, `W_ad` 23런 `판정 열람 GO` 시점 등.
- **문서·원장 반영**: 본 인계는 공유 기록(`CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`)을 비변경 원칙대로 건드리지 않았으므로, Claude 정본 반입 시 원장/진행기록 갱신에 필요한 세부 수치·해시가 추가로 필요하면 바로 알려 주세요.
