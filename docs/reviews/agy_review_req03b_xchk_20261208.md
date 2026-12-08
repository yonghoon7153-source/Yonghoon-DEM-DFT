[AGY 독립 리뷰] REQ03B-XCHK-1208 — HOLD
요청: docs/reviews/agy_req03b_xchk_request_20261208.md
독립성 한정 (트랙 B 를 agy 실무가 만듦 · 같은 앱의 다른 창)

---

## 0. 결론 · 독립성 한정 · 검토 범위

- **독립성 한정**: 트랙 B 54 런 실행과 원자료 묶음(`AGY_REQ03B-TRACES-1208.zip`)은 agy 실무가 만들었다. 본 검토는 **같은 앱(Antigravity)의 다른 창**이 수행한 반박 교차검증이며 `Codex verified` 가 아니다(원장에는 `agy` 표지로 기록).
- **리뷰 핀**: `claude/stoic-knuth-NObVQ-backup` @ `3b19eb197d34d4293f7264b8491eef0438eab985` · 정본 `litdb` 대조: `claude/friendly-meitner-lldvar` @ `fa865da24ebf78038bb171cd25e71fc8dcbe5503` (`61d2bc408` 과 `litdb/papers/` 차이 0 파일 확인).
- **전체 판정**: **`HOLD`** — 새 **P1 1 건** (`REQ03B-XCHK-P1-01`) · 새 **P2 3 건** (`REQ03B-XCHK-P2-01`–`P2-03`) · 새 **P3 2 건** (`REQ03B-XCHK-P3-01`–`P3-02`).
  - **HOLD 근거 (주장 · 판정 변경)**: 덧붙임(`docs/reviews/w_ad_req03_trackB_amendment_posthoc_20261208.md`) §4-1(92–94행)과 §5-3(146행)은 침대 부피 환산으로 `35/54` 를 실패(`> 1%`)로 빼고 나머지 **`19/54` 를 "`lateral_control_unmet` 이 아닌 런 · Song 대조 적격"** 으로 판정했다. 그러나 코드 분석과 허용 QC 칸 대조 결과, 실행 횡 창 `m_lat` (`L750–757`) 이 `E_eff` 맞춤 창(`ε ≤ 3×10⁻⁴`, `L742–743`)과 분리·배제되어 있으며, 파단 전 동일 탄성 궤적 증명(허용 QC 칸만 사용 · 금지 값 열람 0)에 의해 그 **`19/54` 중 `13` 런(3 시드 기본 `L0=12` 전 런 포함)** 이 실제로 동일 궤적에서 **`1.258–1.278 % (> 1 %)`** 를 겪었음이 확정된다. 결과적으로 등록 §3-1 기준 침대 부피 횡 제어 실패는 **`35/54` 가 아니라 최소 `48/54` 확정 실패**, 나머지 **`6/54` 는 `N/A (미확인)`**, 통과 확인 런은 **`0/54`** 이다. 덧붙임 §4-1·§5-3 및 `REQ3-02` 를 고치지 않으면 기업 과제 요청자에게 틀린 숫자(`19/54 통과`)와 잘못된 Song 대조 적격 주장이 나간다.
  - **범위별 세부 판정**:
    - **HOLD**: `Q3` · 덧붙임 §4-1(93–94행) · §5-3(146행) · `REQ3-02` (`19/54 통과 · Song 대조 적격` 주장 철회 및 `48/54 확정 실패 · 6/54 N/A · 0/54 통과` 정정 필요).
    - **새 P1 없음 (일치 확인)**: `Q1–Q2` (실행 창 침대 부피 환산 `0/54 → 35/54`, 최대 `0.9544% → 1.4888%`, 상한 성질 및 대안 분모 단조 강화), `Q6` (`REQ3-03` 항등식 판정 — 단, 고침 계획 보완 P2-03), `Q9–Q10` (`§5 표 v2` 값 무손실 · 59 칸 변경 · 정본 `litdb` 카드 12/12 대조 완전 일치), `Q11–Q12` (DFT UBER `δ_c99 = 6.638 l`, `1/18.0`, `W/(2e²) ≈ 0.068 W`, 1저자 Q8 규칙 일 보존 정확).
    - **조건부 일치 (P1-01·P2-02 한정어 연동 필요)**: `Q7` (덧붙임 §2 표 5 행은 커밋과 일치하나 `trace.txt` 마지막 줄 선택이 §2-1 에 오분류됨 · P2-01, 아핀 초기 속도 불연속 및 게이지 높이 모호성 · P2-02), `Q8` (`REQ3-06` 핵심 뼈대는 적절하나 `-log none`/`thermo 0` 해제 · pre/post `trace.txt` 보존 · 두 입자 러너 포함 등 보완 · P3-02), `Q13` (`2.7×` · Voigt `2.0–3.3×` 산술과 `frame[4]` 정합성은 맞으나, `19/54 통과` 전제 대신 `0/54 횡 제어 통과 확인` 한정어 및 `H_eff`/`H_free` `+11.5%` 정의 민감도 병기 필요).
    - **요청 범위 밖 (미답변)**: `Q4–Q5` (`G_GB` · 압축 파단 다시 셈 및 재실행 궤적 동일성 — 요청서 §0·§2-2 명시에 따라 답하지 않음).
- **증거 산출물**:
  - 재현 스크립트(순수 Python 표준라이브러리 · QC 칸만 허용 · 타임스탬프/절대경로 0): `docs/reviews/agy_req03b_xchk_evidence_20261208/verify_req03b_xchk.py`
  - 리포 트리 단독 재현 출력(2회 바이트 동일): `docs/reviews/agy_req03b_xchk_evidence_20261208/verify_req03b_xchk_output.txt`
  - 원자료 ZIP QC 전용 재현 출력(2회 바이트 동일 · 금지 칸 0): `docs/reviews/agy_req03b_xchk_evidence_20261208/verify_req03b_xchk_zip_qc_output.txt`

---

## 1. 새 지적 (P1 · P2 · P3)

### 1-1. P1 (HOLD — 보고 숫자 · 주장 · 판정 변경)

#### `REQ03B-XCHK-P1-01` — 실행 횡 점검 창 `m_lat` (`L750–757`) 의 `E_eff` 창 분리·배제 결함 및 동일 탄성 궤적 반례: 덧붙임 §4-1·§5-3 의 `"19/54 통과 · Song 대조 적격"` 주장이 틀림 (`48/54` 확정 실패 · `6/54` `N/A` · `0/54` 통과 확인) `[직접 재현]` `[원자료 대조]`

- **위치**:
  - `scripts/req03_trackb_pellet_runner.py` L691–694, L740–757, L379–446 (`scripts/req03_trackb_bpm_mapping.py` L161–192)
  - `docs/reviews/w_ad_req03_trackB_amendment_posthoc_20261208.md` §2 #4(59행), §4-1(92–95행), §5-3(146행)
  - `docs/reviews/findings.json` (`REQ3-02`)
- **결함 구조 (코드 대수 증명)**:
  1. `E_eff` 맞춤 창(`L742–746`)은 `eps_l <= 0.00030` (`3 × 10⁻⁴`) 으로 상한이 잘린다(`i_e_end = max(3, min(idx_first - 1, max(3, idx_cap)))`). 20 걸음 간격(`Δε = 0.10 / 3750 = 2.6667 × 10⁻⁵`)에서 `idx_cap = 11` (`ε = 2.933 × 10⁻⁴`), DFT 회신 §6(164행)에 기재된 펠릿 `E_eff = 12.56–12.75 GPa` 기준 `E_eff` 맞춤 창 끝 응력은 `σ_zz(i_e_end) = 3.68–3.74 MPa` 뿐이다.
  2. 반면 실행 횡 점검 창 `m_lat` (`L750–753`)은 끝점을 `i_e_end` 가 아닌 **첫 파단 직전 전체**(`i_lat_end = max(i_e_end, idx_first - 1)`)로 확장한 뒤, 하한 절단선 `sig_cut = max(2.0, 0.30 * sig_l[i_lat_end])` 이상인 점만 남긴다.
  3. **배제 반례**: 선형 탄성 구간에서 첫 파단 직전 응력이 `σ_zz(idx_first - 1) > 3.74 / 0.30 = 12.47 MPa` 만 넘으면 `sig_cut > σ_zz(i_e_end)` 가 되어 **`|E_eff_window ∩ m_lat| = 0` (`E_eff` 맞춤 창 점 0% 포함 · 100% 배제)** 이 된다. 첫 파단이 더 일찍 나더라도 `2.0 MPa` 바닥선 때문에 `E_eff` 창 하단 50% 이상(`k = 0..5`)이 항상 버려진다.
  4. 여기에 `d94c55861` (`L691–694`) 이 같은 걸음 두 줄 중 `change_box` 직후 **마지막 줄(순간 최소값)** 만 골라 20 걸음 동안 쌓인 `change_box` 직전 횡응력 정점을 숨기는 하향 편향(`P2-01`)이 겹친다.
- **동일 파단 전 탄성 궤적 반례 (54 런 허용 QC 칸 직접 대조 · 금지 값 열람 0)**:
  - `scripts/req03_trackb_bpm_mapping.py` L161–192 및 `scripts/req03_trackb_pellet_runner.py` L379–446 에서 모든 결합 강성(`k_r, k_s, k_t, k_b`), 감쇠(`gr, gs, gt, gb`), 질량, `dt_run`, `vz`, `H_eff`, `K_lat_est` 는 `(E_GPa, nu, R, a_bin, rho, Kn_law, zeta_damp)` 만의 함수이며 **`W_Jm2`, `W_scale`, `r_s`, `law_form`, `arm` 에 대한 의존도가 정확히 0 (`max_rel_diff = 0.0`)** 이다. `smooth no` 는 첫 파단 전까지 순수 선형 탄성이므로, 같은 `(geom_seed, L0_um, E_GPa, Kn_law, rate_scale, unload_eps)` 탄성 부류에 속한 모든 런은 첫 파단이 가장 먼저 일어나는 시점까지 **완전히 같은 탄성 궤적 `(σ_zz(t), σ_xx(t), σ_yy(t))`** 을 밟는다.
  - 허용 QC 칸(`sigma_lat_max_frac` × 침대 배율)을 동일 탄성 부류별로 묶으면, 덧붙임 §5-3 이 통과(`≤ 1%`)로 분류한 **`19/54` 중 `13` 런**이 정확히 같은 파단 전 탄성 궤적에서 이미 **`1.258–1.278 % (> 1 %)`** 를 겪었음이 직접 증명된다:
    - `s101_L12_E22.06_flat_punch_rate1` (총 22 런 · 직접 `> 1%` 14 런, `≤ 1%` 8 런): 궤적 최대 **`1.2776 %`** (`SENS_W0p5_A1/Cmean`, `SENS_rs0p5_A1/Cmean`, `S101_A1/A2+` 등 10 런 동일 값). 같은 궤적인데도 첫 파단이 늦어 `sig_cut` 이 오른쪽으로 밀린 **`8` 런**(`S101_Cmean_A1` `0.9885%`, `S101_Cbulk`/`SENS_LEFM_A1`/`SENS_W2p0_A1`/`SENS_rs2p0_Cmean` `0.8885%`, `S101_Cmean_A3` `0.8082%`, `SENS_LEFM_Cmean`/`SENS_W2p0_Cmean` `0.7413%`)이 이산 20 걸음 계단(`1.2776 → 1.1155 → 0.9885 → 0.8885 → 0.8082 → 0.7413 %`, 인접 계단 비 `1.1453, 1.1285, 1.1125, 1.0994, 1.0902` ≈ 조화 수열 `8/7, 9/8, 10/9, 11/10, 12/11` `[추론]`)을 따라 `1%` 아래로 떨어졌을 뿐이다.
    - `s202_L12_E22.06_flat_punch_rate1` (총 12 런 · 직접 `> 1%` 11 런, `≤ 1%` 1 런): 궤적 최대 **`1.2687 %`** · `S202_Cmean_A3` (`0.9846%`, **`1` 런**) 확정 실패(계단 비 `1.1438, 1.1265`).
    - `s303_L12_E22.06_flat_punch_rate1` (총 12 런 · 직접 `> 1%` 8 런, `≤ 1%` 4 런): 궤적 최대 **`1.2577 %`** · `S303_A2minus_a1/a2`, `S303_Cbulk`, `S303_Cmean_A3` (`0.9753%`, **`4` 런**) 확정 실패(계단 비 `1.1441, 1.1271`).
    - `s101_L12_E27.4` (2 런): 2/2 직접 `> 1%` (`1.4888%`, `1.1202%`).
  - **최종 재분류**: `35/54` (실행 창 직접 `> 1%`) + `13/54` (동일 파단 전 탄성 궤적 확정 `> 1%`) = **`48/54` 확정 실패** (3 시드 기본 `L0=12` 46/46 전 런 + `E27p4` 2/2). 나머지 **`6/54`** (`SENS_Box2x_A1/Cmean` `0.8886%`, `SENS_KnEd_A1/Cmean` `0.8318%`, `SENS_rateHalf_Cmean` `0.5561%`, `SENS_unload_Cmean` `0.0652%`)도 `m_lat` 의 `sig_cut` 배제·post-`change_box` 표집·`trace.txt` 부재 때문에 통과를 입증할 수 없으므로 **`N/A (미확인)`** 이며, **통과 확인 런은 `0/54`** 이다. (덧붙여 `change_box` 제어식 `L662–663` 도 빈 z 여유가 들어간 `c_pvir` 를 그대로 써서 `L12` 에서 실제 침대 응력 대비 유효 이득이 `0.55 / 1.56 = 0.353` 으로 약화됐다.)
- **재현 명령**:
  ```bash
  python3 docs/reviews/agy_req03b_xchk_evidence_20261208/verify_req03b_xchk.py
  python3 docs/reviews/agy_req03b_xchk_evidence_20261208/verify_req03b_xchk.py --traces-zip <AGY_REQ03B-TRACES-1208.zip>
  ```
- **기대값 vs 실제값**:
  - **기대값 (덧붙임 §4-1 93행 · §5-3 146행 주장)**: 침대 부피 환산 기준 `35/54` 실패, 나머지 `19/54` 는 상한 평가로 `≤ 1%` 확정 통과(`lateral_control_unmet = False`) → Song `E_eff` 대조 적격.
  - **실제값**: 실행 창 직접 실패 `35/54`, 동일 파단 전 탄성 궤적 확정 실패 **`48/54`**(19 런 중 13 런 반증 · 3 시드 기본 `L0=12` 전수 실패), 미확인 `N/A` **`6/54`**, 통과 확인 **`0/54`**.
- **필요한 조치 (HOLD 해제 조건)**:
  1. 덧붙임 §4-1(92–95행), §5-3(146행), 원장 `REQ3-02` 에서 `"아래쪽은 상한이라 그대로 1% 아래다"` 와 `"Song 대조에 쓰는 런 = 19/54"` 문장을 철회하고, `35/54` (실행 창 직접) · `48/54` (동일 탄성 궤적 확정 실패) · `6/54` (`N/A`) · `0/54` (통과 확인) 으로 정정한다.
  2. Song `E_eff` (`4.7 GPa`) 대조 문구에는 `"54 런 중 침대 부피 · E_eff 창 기준 1% 횡응력 제어가 확인된 런은 0 건"` 한정어를 명시한다.
  3. 후속 재실행 등록에서는 `m_lat` 을 실제 `E_eff` 맞춤 창에 잠그고(극저변형 배제 규칙은 결과 전 명시), 제어기와 QC 모두 침대 부피(`V_bed`) 기준으로 통일하며 `change_box` 직전/직후 두 행을 모두 평가한다.

---

### 1-2. P2 (알려진 한계 · 문서/계획 정정 권고)

#### `REQ03B-XCHK-P2-01` — `d94c55861` 의 `trace.txt` 마지막 줄 선택(`L691–694`)이 덧붙임 §2-1 에 `"동역학에 영향 · 정의 표 밖"` 으로 오분류됨 (실제는 #6 측정 정의 변경 · 횡 비 하향 편향) `[직접 재현]` `[원자료 대조]`

- **위치**: `scripts/req03_trackb_pellet_runner.py` L682, L691–694, L730–732 · 덧붙임 §2-1(65행, 70행).
- **반례**: `L691–694` 는 LAMMPS 실행(`L687`)이 끝난 **후처리** 파이썬 코드다. `adbeb7b8d` 의 첫 줄 선택(`seen_st`, `change_box` 직전 20 걸음 누적 정점)을 `d94c55861` 의 마지막 줄 선택(`tr_by_st`, `change_box ... remap` 직후 순간 최소)으로 바꾼 것은 LAMMPS 동역학을 단 한 걸음도 바꾸지 않으며, 오직 보고되는 `sigma_lat_max_frac` 를 하향 편향시키고 `W_lat_fJ` (`L732`) 에 `(sxx_{k-1}^post, sxx_k^post)` 쌍을 쓰게 만든다(실제 점프 일은 `(sxx_k^pre, sxx_k^post)`).
- **재현 명령**: `python3 docs/reviews/agy_req03b_xchk_evidence_20261208/verify_req03b_xchk.py` (`S3` `trace_first_to_last_row`).
- **기대값 vs 실제값**: 덧붙임 §2-1 은 `"정의 표 밖 · 동역학에 영향"` 으로 분류 → 실제는 동역학 영향 0 인 **측정 정의 변경 (#6)** 이므로 §2 표로 옮겨 적어야 한다.

#### `REQ03B-XCHK-P2-02` — 아핀 초기 속도 `vz_lin` (`L651`) 분모 불일치로 인한 `gtop` 경계 속도 불연속(`10.3 %` / `5.0 %`) 및 게이지 높이(`H_eff` vs `H_free`) `+11.5 %` 정의 민감도 `[직접 재현]` `[원자료 대조]`

- **위치**: `scripts/req03_trackb_pellet_runner.py` L577–581, L651–654, L715 · 덧붙임 §2-1(67행) · §5-3(145행).
- **반례**: `z_bot_cut = 1.0`, `z_top_cut = Lz_bed - 1.0` 으로 아래·위 `1.0 µm` 씩 처방 그립층을 두었으므로 자유 변형 구간은 `H_free = z_top_cut - z_bot_cut = Lz_bed - 2.0` 이다. 그러나 `L579`·`L651`·`L715` 는 `H_eff = Lz_bed - 1.0` 을 분모로 쓴다:
  - `go_s101_L12` (`Lz_bed = 10.715574 µm`): `H_eff = 9.7156`, `H_free = 8.7156`, 실제 그립 중심간 거리 `H_c2c = 9.4976 µm`. `z = z_top_cut` 에서 `vz_lin / vz = 8.7156 / 9.7156 = 0.8971` 로 `t = 0` 에 **`10.29 %` 속도 불연속**이 발생한다(`s202` `10.26%`, `s303` `10.28%`, `s101_L24` `4.97%` — L650 주석 `"removes step-function startup elastic shock"` 과 불일치).
  - 동시에 변형률 `ε = dz / H_eff` 와 `ε_free = dz / H_free` 사이에 `H_eff / H_free = 1.1147` (`L12`: **`+11.5 %`**, `L24`: **`+5.2 %`**) 차이가 생겨 `E_eff` 가 게이지 높이 정의에 따라 `~11.5 %` (및 `L12 ↔ L24` 간 `~6 %` 겉보기 크기 효과) 움직인다. (Song `4.7 GPa` 와의 `2.7×` 격차 결론 자체를 뒤집지는 않으므로 P2.)
- **재현 명령**: `python3 docs/reviews/agy_req03b_xchk_evidence_20261208/verify_req03b_xchk.py --traces-zip <AGY_REQ03B-TRACES-1208.zip>` (`S3`, `S7`).
- **기대값 vs 실제값**: 연속 아핀 시작(`jump = 0%`) 및 일관된 게이지 높이 기대 → 실제 `10.26–10.29 %` (`L12`) / `4.97 %` (`L24`) 속도 점프 및 `H_eff / H_free = 1.115` (`L12`).

#### `REQ03B-XCHK-P2-03` — `REQ3-03` (에너지 장부) 다음 등록 고침안(`"결합 감쇠 소산 별도 적분"`)의 세 가지 기술 누락 `[직접 재현]`

- **위치**: `scripts/req03_trackb_pellet_runner.py` L643, L726–732, L834–845 · 요청서 §2-3 Q6 · `findings.json` `REQ3-03`.
- **반례 및 누락**:
  1. **혼합모드 파단 탄성 에너지 ≠ `W_sep · A_b`**: `bpm/rotational` 의 선형 파괴 포락선 `|F_r|/f_rc + |F_s|/f_sc = 1` (`scripts/req03_trackb_twosphere.py` L476)에서 `ν = 0.356` (`k_s/k_r = 0.783455`), `r_s = 1.0` 일 때 파단 순간 실제 탄성 저장 에너지 `E_el / (W A_b)` 는 순수 인장 `1.0000`, 순수 전단 **`1.2764 (+27.6%)`**, 50/50 혼합 **`0.5691 (-43.1%)`**, 포락선 최소 **`0.5607 (-43.9%)`** 이다(`r_s = 0.5` 민감도 팔은 순수 전단 `0.3191`, 최소 `0.2419` = **`-75.8%`**). 따라서 감쇠 소산을 따로 적분하더라도 `E_gb` 는 입력 `Σ W_sep A_b` 가 아니라 반드시 **파단 직전 실제 `engpot`** 이어야 장부가 닫힌다.
  2. **상류 LAMMPS 감쇠 소산 출력 부재**: `bond_style bpm/rotational` 은 결합별 감쇠 소산 적분 출력을 기본 제공하지 않는다(`compute bond/local` 은 `dist`, `engpot` 등). 독립 잔차를 검증하려면 ① 사용자 계측(또는 `bond.dump` 상대속도 기반 별도 적분)을 구현하거나, ② `zeta_damp = 0` 무감쇠 보조 검증 런으로 `W_ext = E_gb + ΔE_rem` 을 직접 확인하는 2단 검증이 필요하다.
  3. **초기 운동에너지 `KE(0)` 및 이산 `change_box` 적분 오차**: 아핀 초기 속도(`L651–654`)는 `KE(0) > 0` 을 넣으나 `L841` 은 `ΔKE = KE(t) - KE(0)` 가 아닌 `KE(t)` 를 쓰며, `W_lat_fJ` (`L732`) 는 `post/post` 행을 적분한다.
- **재현 명령**: `python3 docs/reviews/agy_req03b_xchk_evidence_20261208/verify_req03b_xchk.py` (`S2`).
- **기대값 vs 실제값**: 감쇠 소산 별도 적분만으로 장부 완결 기대 → `engpot` 기반 `E_gb` · `ΔKE` 기준 · 상류 출력 부재 대응(`zeta=0` 보조 검증 또는 별도 계측)이 함께 명세되어야 함.

---

### 1-3. P3 (세부 보완 사항)

#### `REQ03B-XCHK-P3-01` — `L743` 조기 파단 하한 클램프 및 덧붙임 §2-1 제하 런 속도 배율 표기 오차 `[직접 재현]`

- **위치**: `scripts/req03_trackb_pellet_runner.py` L585–587, L743, L963 · 덧붙임 §2-1(68행).
- **내용**:
  1. `L743` (`i_e_end = max(3, min(idx_first - 1, max(3, idx_cap)))`): 만약 `idx_first ≤ 3` 인 극조기 파단이 생기면 `max(3, ...)` 가 첫 파단 이후 점을 `E_eff` 적합에 강제 포함한다(`min(idx_first - 1, idx_cap)` 뒤 `< 2` 면 `N/A` 가 안전).
  2. 덧붙임 §2-1(68행)은 `"걸음 120,000 → 75,000 (제하 런 60,000 → 35,000) → 판 속도 약 2.67 배"` 로 묶어 적었다. 일반 런은 `(0.10/75000)/(0.06/120000) = 2.6667× (8/3)` 이 맞지만, 제하 런(`unload_eps` 고정)의 속도 배율은 `60,000 / 35,000 = 1.7143× (12/7)` 이다. 또한 `SENS_unload_Cmean` 은 `eps_max = unload_eps ≪ 0.10` 을 35,000 걸음에 당기므로 실제 판 속도가 일반 `rate_scale = 1.0` 런보다 훨씬 느린데도 JSON `rate_scale` 은 `1.0` 으로 기록된다(이 때문에 `SENS_unload_Cmean` 만 `lat_bed = 0.0652%` 로 극단적으로 낮다).
- **재현 명령**: `python3 docs/reviews/agy_req03b_xchk_evidence_20261208/verify_req03b_xchk.py` (`S3`).

#### `REQ03B-XCHK-P3-02` — `REQ3-06` (원 출력 보존 계획) 의 구현 전 보완 5 항목 `[원자료 대조]`

- **위치**: `scripts/req03_trackb_pellet_runner.py` L207, L249, L463, L502, L507, L592, L680, L687 · `scripts/req03_trackb_twosphere.py` L47, L139, L157, L346, L358, L462, L564, L567 · 요청서 §2-3 Q8.
- **빠진 세부 명세**:
  1. opt-in 보존 ON 일 때 `-log none` 및 `thermo 0` (`pellet_runner.py` L502/507/680/687, `twosphere.py` L47/139/346/564)을 반드시 해제해야 실제 `log.lammps` 가 남는다.
  2. `trace.txt` 는 `change_box` 직전(pre)과 직후(post) 행을 모두 보존하거나 명시적 위상 열(`pre`/`post`)을 기록해야 `P2-01` 편향을 재감사할 수 있다.
  3. 두 입자 러너(`req03_trackb_twosphere.py`, 4 곳 `TemporaryDirectory` + L47 `-log none`)와 펠릿 러너의 `generate_go_geometry` (L207) · `run_dt_energy_precheck` (L463) 도 opt-in 대상에 포함해야 한다.
  4. 54 런 × 100 걸음 `bond.dump` (~20–25 GB 상한) + `pos.dump` + `L24` (82k 결합) 에 대비한 디스크 여유 사전 검사, 선택적 압축(`.gz`/`.zst`), 런별 `SHA256SUMS` 매니페스트 생성, `ctrl_every = 20` 과 `bl_every = 100` 배수 정렬 검증을 넣어야 한다.
  5. OFF 모드 바이트 동일 JSON 회귀시험에서 비결정적 `elapsed_s` 필드를 제외하고 비교하는 규칙을 명시하고, 같은 시험 묶음에 `V_bed` 분모·`m_lat`/`E_eff` 창 일치(`P1-01`) 검증을 포함한다.

---

## 2. 질문별 답변 (`Q1–Q3`, `Q6–Q13` · `Q4–Q5` 는 범위 밖)

### Q1. 침대 부피 환산이 실행 창 상한이 맞는지 · 35/54 및 최대값 재현 `[직접 재현]` `[원자료 대조]`

- **판정**: **예 — 실행 창 기준 환산식·상한 성질·숫자 모두 요청자와 소수점 4째 자리까지 완전 일치한다.** (단, Q3·`P1-01` 에서 보듯 이 숫자는 **실행 창 `m_lat` 기준 하한**이며, `≤ 1%` 인 19 런이 통과했음을 뜻하지 않는다.)
- **대수 확인**: `boundary p p f` (`L616`), `zlo = -2.0`, `zhi = Lz_bed + 4.0` (`L412`) 이므로 LAMMPS 상자 높이는 `Lz_box = Lz_bed + 6.0 µm` 로 상수다. `σ_xx,lmp = Σ_vir,x / (lx · ly · (Lz_bed + 6))`, `σ_xx,bed = Σ_vir,x / (lx · ly · H_bed(t))` 이므로 `lx · ly` 가 정확히 약분되어 `ratio_bed(t) = ratio_box(t) × (Lz_bed + 6) / H_bed(t)`. 인장 중 `H_bed(t) = Lz_bed + dz(t) ≥ Lz_bed` 이므로 처음 높이 `Lz_bed` 를 넣은 환산은 **수학적 상한**이며 상대 과대추정은 `dz(t) / Lz_bed ≤ ε_first_break` 이하로 유계다. (`σ_zz` 분모는 공칭 `L0_xy²` 를 써서 실제 단면 `lx·ly` 와 약 `< 0.2%` 차이이나 결론 불변.)
- **직접 재현 수치** (`verify_req03b_xchk.py --traces-zip`, 허용 QC 6 칸 + 기하 캐시 4 개만 사용):
  - 배율 `(Lz_bed + 6)/Lz_bed`: `s101_L12` (`10.715574 µm`) = **`1.559933`**, `s202_L12` (`10.745530`) = **`1.558372`**, `s303_L12` (`10.728549`) = **`1.559255`**, `s101_L24` (`21.106708`) = **`1.284270`**.
  - 보고 상자 부피 (`Lz+6`): `> 1%` = **`0/54`**, 최대 = **`0.9544 %`** (`SENS_E27p4_A1`).
  - 침대 부피 (`Lz_bed`): `> 1%` = **`35/54`**, 최대 = **`1.4888 %`** (`SENS_E27p4_A1`), `> 1%` 최소 = **`1.0993 %`** (`S303_A3_a2`, `S303_Cmean_A1`), `≤ 1%` 최대 = **`0.9885 %`** (`S101_Cmean_A1`).
  - 경계 불변성: `1.0993%` 를 `1%` 아래로 내리려면 창 끝 변형률이 `> 9.93%` (첫 파단 전 불가능)여야 하므로 `H_bed(t)` 높이 보정으로 `35/54` 실행 창 분류는 바뀌지 않는다.

### Q2. 분모 `V_bed = lx · ly · H_bed` 의 물리적 타당성 및 대안 분모 민감도 `[직접 재현]` `[원자료 대조]`

- **타당성**: `gbot`/`gtop` 는 `fix setforce NULL NULL 0.0` 으로 `x, y` 운동이 자유롭고 `change_box all ... remap` 으로 전체 침대와 함께 횡변형하므로, 그립층 안 결합도 `compute pvir all` 에 기여한다. 거시 연속체 응력 `σ_zz = F_z / A_proj` 와 짝을 이루는 일관된 거시 체적은 전체 입자 침대 부피 **`V_bed = lx · ly · H_bed`** 다.
- **대안 분모 검증 결과** (모두 `V_bed` 보다 작아 `35/54 > 1%` 결론을 **더 강하게** 만들 뿐 뒤집지 않는다):
  - `H_eff = Lz_bed - 1 µm` (러너 게이지 높이): `> 1%` = **`41/54`**, 최대 **`1.6420 %`** (`> 1%` 최소 `1.0756%`, `≤ 1%` 최대 `0.9800%`).
  - `H_free = Lz_bed - 2 µm` (자유 내부 높이): `> 1%` = **`47/54`**, 최대 **`1.8304 %`**.
  - `V_solid = (1 - φ) V_bed` (`φ = 11.47–11.67 %` 고체상 응력 — 거시 응력 정의와는 다름): `> 1%` = **`47/54`**, 최대 **`1.6825 %`**.

### Q3. 등록 창 값이 없을 때 실행 창 + 침대 분모로 `lateral_control_unmet` 을 매길 수 있는가, `N/A` 로 둬야 하는가 `[직접 재현]` `[원자료 대조]`

- **판정**: **비대칭 판정이 정답이며, 덧붙임 §4-1·§5-3 이 나머지 `19/54` 를 통과(`False`)로 매긴 것은 틀렸다 (`REQ03B-XCHK-P1-01`, HOLD).**
  1. **실패 방향 (`True`)**: `m_lat ⊆ [0, idx_first - 1]` (부분집합 단조성) + `post-change_box ≤ pre-change_box` 이므로, 실행 창에서 이미 `> 1%` 인 **`35/54`** 는 등록 창(`0 → 첫 파단 전`)에서도 확정 실패(`lateral_control_unmet = True`)다. 더 나아가 파단 전 동일 탄성 궤적 증명에 의해 `19/54` 중 **`13` 런**도 같은 궤적에서 `1.258–1.278 % (> 1%)` 를 겪었음이 확정되어 총 **`48/54` 확정 실패**다.
  2. **통과 방향 (`False` 불가 → `N/A`)**: 나머지 **`6/54`** (`SENS_Box2x_*`, `SENS_KnEd_*`, `SENS_rateHalf_Cmean`, `SENS_unload_Cmean`) — 그리고 만약 동일 궤적 증명을 적용하지 않더라도 `19/54` 전체 — 는 `m_lat` 의 `sig_cut = max(2.0, 0.30 σ_first)` 가 `E_eff` 맞춤 창(`≤ 3.74 MPa`)의 50–100% 를 잘라 버리고 `post-change_box` 최소값만 표집했으므로, `ratio_bed ≤ 1%` 가 등록 §3-1 통과는커녕 **실행 `E_eff` 창 통과조차 보증하지 못한다**. 따라서 통과로 판정할 수 있는 런은 **`0/54`** 이며, 미반증 **`6/54` 는 반드시 `N/A (미확인)`** 으로 둬야 한다.

### Q4–Q5. `G_GB` · 압축 파단 다시 셈 및 재실행 궤적 동일성

- **요청 범위 밖 — 미답변** (요청서 §0·§2-2 명시에 따라 원 출력 보존 재실행 뒤 별도 검토로 보류).

### Q6. `REQ3-03` 에너지 장부 잔차 항등식 판정 및 고침안 평가 `[직접 재현]`

- **항등식 판정 확인**: **맞다.** `scripts/req03_trackb_pellet_runner.py` L842–844 는 `G_out = G_eff_raw - G_GB - E_rem/A`, `ledger_res = |W_ext - (E_gb + E_rem + max(0, G_out·A))| / |W_ext|` 로 정의되어 있어 **`G_out ≥ 0` 인 모든 입력에서 항등적으로 `ledger_res == 0.0`** 이다(합성 반례 `W_ext = 10⁵, E_gb = 0, E_rem = 0 → ledger_res = 0.000000000000`; `E_gb + E_rem > W_ext` 인 `G_out < 0` 일 때만 0 이 아님 — 예: `10⁴, 1.1×10⁴, 1.5×10³ → ledger_res = 0.25`). 등록 초안 r2 §3-4(212–213행)도 `G_out = G_eff - G_GB - E_rem` 으로 차감 정의를 적어 같은 항등식 구조를 가진다. 따라서 `"장부 잔차 < 2% 통과"` 를 품질 근거로 쓸 수 없다는 덧붙임 §5-5 판정은 정확하다.
- **다음 등록 고침안(`결합 감쇠 소산 별도 적분`) 평가 (`P2-03`)**: 방향은 맞으나 **충분하지 않다.** ① `E_gb` 를 `Σ W_sep A_b` 대신 **파단 직전 실제 `engpot`** 으로 복원해야 하고(혼합모드에서 `E_el` 이 `0.56–1.28 W A_b` 로 `W A_b` 와 크게 다름), ② 상류 `bpm/rotational` 에 결합별 감쇠 소산 출력이 없으므로 별도 계측 또는 `zeta_damp = 0` 무감쇠 보조 검증 런을 병행해야 하며, ③ `E_rem` 에 아핀 초기 운동에너지 `KE(0)` 차감(`ΔKE`)과 `change_box` 이산 점프 일 보정을 포함해야 진짜 독립 에너지 보존 검사가 된다.

### Q7. 덧붙임 §2 표 5 행 정확성 및 `adbeb7b8d ↔ d94c55861` 누락/오분류 감사 `[직접 재현]` `[원자료 대조]`

- **§2 표 5 행 검증**: `git diff adbeb7b8d d94c55861 -- scripts/req03_trackb_pellet_runner.py` 직접 대조 결과, #1(압축 파단 `100 → 400`, `d94c55861`), #2(`G_GB` `engpot → W_sep·A_b`, `d94c55861`), #3(`E_eff` 창 `ε ≤ 3×10⁻⁴`, `d94c55861`), #4(횡 점검 창 `adbeb7b8d` 뒤 2/3 → `d94c55861` `L750–757`), #5(판독 시점 `4 → 2`, `adbeb7b8d`) **다섯 행의 등록·실행 내용과 바뀐 커밋 귀속은 모두 정확하다.**
- **빠졌거나 오분류된 항목**:
  1. **측정 정의 변경 #6 누락 (`P2-01`)**: `trace.txt` 중복 걸음 파싱 `첫 줄 → 마지막 줄` (`L691–694`) 이 §2-1(70행)에 `"정의 표 밖 · 동역학에 영향"` 으로 오분류됐다. 동역학에 영향 없는 후처리 측정 정의 변경이며 `sigma_lat_max_frac` 를 하향 편향시킨다.
  2. **#4 행의 치명적 효과 누락 (`P1-01`)**: `i_lat_end = max(i_e_end, idx_first - 1)` 과 `sig_cut = max(2.0, 0.30 σ_first)` 조합이 `E_eff` 맞춤 창을 50–100% 배제하고 동일 탄성 궤적의 13 런을 통과로 오분류하는 점이 #4 에 드러나지 않았다.
  3. **아핀 초기 속도 분모 불일치 (`P2-02`)**: `d94c55861` 의 `vz_lin` (`L651`) 이 `H_free` 대신 `H_eff` 를 써서 `gtop` 경계에 `10.3%` (`L12`) / `5.0%` (`L24`) 속도 점프가 남는다.
  4. **세부 2 건 (`P3-01`)**: `L743` 의 `max(3, ...)` 조기 파단 클램프, §2-1(68행) 제하 런 속도 배율 `1.71×` (`2.67×` 아님).

### Q8. `REQ3-06` 원 출력 보존 고침 계획 점검 `[원자료 대조]`

- **총평**: opt-in 폴더 · OFF 시 동일 JSON · 시험 먼저 구조는 타당하다. 구현 전 보완할 5 항목은 `REQ03B-XCHK-P3-02` 에 정리했다: ① opt-in ON 시 `-log none` · `thermo 0` 해제(펠릿 L502/507/680/687, 두 입자 L47/139/346/564), ② `trace.txt` pre/post 두 행 모두 기록, ③ `req03_trackb_twosphere.py` 및 `generate_go_geometry`/`run_dt_energy_precheck` 포함, ④ 디스크 여유 체크 + 선택 압축 + 런별 `SHA256SUMS` + `ctrl_every`/`bl_every` 정렬 확인, ⑤ OFF 회귀시험에서 `elapsed_s` 제외 + `P1-01` (`V_bed` · `m_lat` 창) 회귀 검증 포함.

### Q9. `§5 표 v2` 의 수정 칸(59 칸)과 정본 `litdb` 카드 대조 `[직접 재현]` `[원자료 대조]`

- **판정**: **새 P1/P2/P3 없음 — 100% 일치 확인.**
- **무손실 diff 직접 재현 (`verify_req03b_xchk.py` `S4`)**:
  - CSV (`11 × 28`): 변경 칸 **`59`** (`C1-01:7, C1-02:8, C1-03:7, C2-01:6, C2-02:5, C2-03:4, C2-04:7, C3-01:12, R1-01:1, R1-02:1, R1-03:1`), `v1` 숫자 누락 **`0`**.
  - MD: `v1` 고유 숫자 `150` 개 → `v2` `252` 개, `v1` 숫자 누락 **`0`**.
- **정본 카드(`claude/friendly-meitner-lldvar` @ `fa865da24` = `61d2bc408` 동일) 항목별 직접 대조**:
  - **Song 2025 (`song2025_porous_argyrodite_modulus_fracture_toughness`)**: 원판 CT + 2D FE J 적분 + 혼합모드 보정(`K_I = 0.11–0.23`, `K_II = 0.00–0.03 MPa·√m`, 순수 Mode I 아님), `E = 4.7 ± 1.1 GPa`, `ν = 0.37` (Deng 2016 인용 FE 입력값 · 측정 아님), `K_Ic = 0.17 ± 0.03`, `G_c = 6.15` (저자 평면응력) / `5.31` (카드 산술 평면변형), 기공 `13 ± 2%`, `360 MPa + 60 °C 2 h`, `"부분 소결 혼재"` 카드에 없음 → **전부 일치**.
  - **C3-01 (`perera2024_fracture_toughening_solid_electrolytes_thesis`)**: SPS 400 °C (>97%) FIB 미세 외팔보 변위 제어 아임계 피로(`R = 0.5`, `≤ 1000` 회, 강성 `0.1%` 개시 / `1%` 전파, 단발 `160 ± 117 MPa` (`n = 4`), `N 43 MPa (0.27×)`, `M 80 MPa (0.50×, 9 회 파괴)`, `"slow crack growth is not occurring"` p.176), `ΔK_th` · `da/dN` · 펠릿 피로만 문헌 미보고 → **전부 일치**.
  - **Xie 2024 (`xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`)**: 정본 slug 정확(`prereg_draft` 머리의 옛 긴 이름과 구분됨). ICSD 259200 · Table S1 `"disordered"`, 쌍정형 180° 비틀림, `W_f = 0.43`, `W_ad^min = 0.11`, `K_Ic = 0.038 / 0.105` (PBE `W` + PBEsol Deng `E 22.1, ν 0.37`), Table S3 11 행 전부 일치. 입방 `{110}` · `θ_GB` · `Σ` · `Σ1` 극성 반전 · 음이온 정렬 `Cl 4a / S 4c` · 슬랩 대비 면적 차 `−1.3 ~ −6.4%` · Table S3 미등재 저장소 `(130)` 종결 `0.076` 은 정본 카드에 없음 → **`[미확인 · agy 판독]` 표지 및 `v1` `"저장소 미등재"` 정정 모두 정확**.
  - **Yu & Siegel 2018**: `litdb/papers/` 799 편 전수 검사 결과 독립 카드 **`0` 편**(`xie2024` 등 다른 카드 본문 인용만 존재) → **`[미확인]` 정확**.
  - **Var 2026 (`var2026_sulfide_se_mechanical_properties_local_indentation_pellet`)**: `0.68 / 0.73 / 0.78` (`1.87` 분모) → `0.775 / 0.832 / 0.889` (`1.64` 카드 산술), **`~10 µm` 분말 펠릿 한정**, `H 545 → 665 MPa`, `E_r 15.3 → 24.0 GPa`, `2 mN 120 s` 크리프 `≈350 → 482 nm (+38%)` → **전부 일치**.
  - **Deng 2016 · Torii 2025 · Pustorino 2025 · Kim 2024**: 4 편 모두 정본 slug 존재 및 인용 수치·표지 완전 일치.

### Q10. `v2 §6` 다섯 카드 값 및 `C3-01` Perera 값 대조 `[원자료 대조]`

- **판정**: **5/5 카드 + `C3-01` 모든 수치·조건·한정어가 정본 카드와 완전 일치한다.**
  1. `ning2023_dendrite_initiation_propagation_li_ssb`: `D50 ≈ 10 µm`, `400 MPa / 300 °C 20 min`, `σc = 91.1 ± 14.5 MPa` (미세 외팔보 3 개 · 입계 귀속 간접), `K_IC = 0.69 ± 0.12`, `E = 28.0 ± 1.8 GPa`, `H = 921 ± 196 MPa` — 일치.
  2. `perera2024_fracture_toughening_solid_electrolytes_thesis`: 조밀 SPS `"99% dense"` `K_IC = 0.669 ± 0.033`, `E = 37.8 ± 0.8 GPa`, `H = 1.62 ± 0.04 GPa`; 냉간 압축 `83.8%` `E = 14.0 GPa`, `H = 571 MPa`, `K_IC` 입자 경계 파괴로 측정 불가; 미세 외팔보 단발 `160 ± 117 MPa` 및 `C3-01` 피로 수치 전부 — 일치.
  3. `damore2022_lpscl_symmetry_breaking_surface_energy_wulff_pbe0`: PBE0/TZVP `γ (111) 0.297 · (001) 0.344 · (110) 0.291` → 두 면 합 `0.594 / 0.688 / 0.582 J/m²` — 일치.
  4. `jung2026_sio2_cosubstitution_mechanical_argyrodite`: `D50 = 1.60 µm`, AFM PF-QNM `E = 16.6 GPa` ↔ 나노압입(`ν = 0.30`) `E = 28.6 GPa` (`28.6/16.6 = 1.72×`), `H = 1.34 GPa`, PBE `B₀ = 23.66 GPa` — 일치.
  5. `papakyriakou2021_mechanical_behavior_inorganic_li_solid_electrolytes_nanoindentation`: 열간 가압 `240 °C / 360 MPa / 2 h / 91%`, `E_r 42.1 (−40 °C) → 29.4 GPa (300 °C)` [인쇄], `25 °C E_r = 33.8 ± 5.7`, `H = 1.87 ± 0.37 GPa` [그림 판독] — 일치.

### Q11. DFT UBER `δ_c99 = 6.638 l` 와 DEM 선형-취성 `δ_c = T/K` 비교 `[직접 재현]`

- **판정**: **완전히 다른 물리량이며 요청자 산술(`1/18.0`)이 정확하다.**
  - UBER `ΔE/A = W [1 - (1 + δ/l) e^(-δ/l)]` 에서 `ΔE/A = 0.99 W` 즉 `(1 + x) e^(-x) = 0.01` 을 이분법으로 풀면 `x = 6.638352068` (`δ_c99 = 6.638 l`, 반올림 일치).
  - UBER 의 최대 인장 `T_n,max^int = W / (e l)` 과 초기 강성 `K_n^int = W / l²` 의 비는 `T_n,max^int / K_n^int = l / e = 0.367879 l`.
  - 두 양의 비는 `δ_c99 / (l/e) = 6.638352 × e = 18.044912` → `l/e = δ_c99 / 18.0` 정확 일치.

### Q12. UBER 쌍 동시 입력 시 선형-취성 일 `W/(2e²)` vs 1저자 Q8 규칙 일 보존 `[직접 재현]`

- **판정**: **둘 다 정확하다.**
  - UBER 쌍 `(T_n,max^int, K_n^int)` 을 둘 다 선형-취성 법칙에 넣으면 일 `½ T² / K = ½ (W/(el))² / (W/l²) = W / (2 e²) = 0.06766764 W ≈ 0.068 W` 로 **분리 에너지의 `93.233 %` 가 사라진다**.
  - 1저자 12-08 Q8 규칙(DEM 입력 = `W` 하나, `K_n` = 결정 탄성, `T_n,max = √(2 K_n W)`)을 `scripts/req03_trackb_bpm_mapping.py:map_bpm_bond` 로 `W ∈ {0.11, 0.28, 0.317, 0.43, 0.56, 1.02} J/m²` 에 적용하면 `½ T_n,max δ_c = W` 가 부동소수점 정밀도(`max_rel_err = 2.52 × 10⁻¹⁶`)로 정확히 보존된다.

### Q13. 1저자 Q7 (`K_n` = 결정 탄성 · Song `4.7 GPa` = 검증 대조만 · `~2.7×` 차 = 모델 한계) 과 `frame[4]` 및 등록 §3-5 Voigt 예상과의 정합성 `[직접 재현]` `[원자료 대조]`

- **산술 및 방법론 정합성**: **적절하며 과하지 않다.**
  - `12.56–12.75 GPa / 4.7 GPa = 2.672–2.713×` (`≈ 2.7×`), 등록 §3-5 결과 전 아핀 Voigt 상한(`Z = 6, 8, 10` → `9.31 / 12.42 / 15.52 GPa`) 대 Song 비는 `1.981 / 2.643 / 3.302×` (`2.0–3.3×`).
  - 등록 초안 §2-4 3(158행)의 `frame[4]` 원칙("Song 펠릿 값은 기공·접촉·균열 굴절을 품은 거시 유효값이므로 단일 입계 입력에 넣지 않고 검증 대조 표적으로만 쓴다")과 정확히 맞으며, 비조정(`uncalibrated`) 아핀-근접 구형 접촉 모델의 `2.7×` 과대예측을 `K_n` 보정으로 숨기지 않고 모델 한계로 보고하는 결정은 과학적으로 타당하다(단, 결과 전 예측이 `2.0–3.3×` 였다는 점은 "방향·크기 일치"로만 적고 "기구 검증 완료"로 과장하지 않아야 한다).
- **필수 연동 한정어 (`P1-01` · `P2-02`)**:
  - `12.56–12.75 GPa` 대조 자체는 `frame[4]` 와 맞지만, 덧붙임 §5-3(146행)이 `"Song 대조에 쓰는 런 = 19/54 (lateral_control_unmet 이 아닌 런)"` 으로 정당화한 부분은 **`P1-01` 로 기각**됐다(`48/54` 확정 실패 · `6/54` `N/A` · `0/54` 통과 확인). 따라서 `~2.7×` 보고에는 ① 침대 부피·`E_eff` 창 기준 `≤ 1%` 횡 제어가 확인된 런이 `0/54` 라는 한계와, ② `H_eff` vs `H_free` 게이지 높이 정의에 따른 `~11.5%` 민감도(`2.7× → ~2.4×`)를 함께 적어야 한다.

---

## 3. 값 열람 범위 기록 (블라인딩 준수 감사 로그)

| 구분 | 파일 / 항목 | 열람 여부 | 비고 |
|---|---|---|---|
| **열람함 (허용)** | `CLAUDE.md`, `.claude/skills/relay/SKILL.md` | 열람 | 규칙·인계 규약 확인 |
| **열람함 (허용)** | `docs/reviews/agy_req03b_xchk_request_20261208.md`, `docs/reviews/w_ad_req03_trackB_amendment_posthoc_20261208.md`, `docs/reviews/w_ad_req03_status_20261208.md`, `docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md` | 열람 | 요청서·덧붙임·상태·등록 초안 r2 |
| **열람함 (허용)** | `docs/collab/received/20261208_dft_req03_trackA_card/dft_to_dem_req03_trackA_card_status_20261208.txt` | 열람 | DFT 카드 상태·UBER 식·§6 `E_eff` 인용 문구 |
| **열람함 (허용)** | `scripts/req03_trackb_pellet_runner.py` (`adbeb7b8d` ↔ `d94c55861` diff 포함), `scripts/req03_trackb_bpm_mapping.py`, `scripts/req03_trackb_twosphere.py` | 열람 | 러너 코드·매핑 식·감시선 확인 |
| **열람함 (허용)** | `docs/data/req03_sec5_fracture_properties_20261207/` (`v1`/`v2` MD·CSV), `docs/reviews/findings.json` (`REQ3-01`–`06` · `RQ3B2-P201` 항목만) | 열람 | §5 표 diff 및 원장 대조 |
| **열람함 (허용)** | 정본 `litdb/papers/` 카드 12 편 (`song2025`, `xie2024`, `deng2016`, `torii2025`, `pustorino2025`, `kim2024`, `var2026`, `perera2024`, `ning2023`, `damore2022`, `jung2026`, `papakyriakou2021`) 및 `litdb/papers/` 파일명 목록 | 열람 | `origin/claude/friendly-meitner-lldvar` @ `fa865da24` |
| **열람함 (허용 QC 만)** | `AGY_REQ03B-TRACES-1208.zip` 안 `SHA256SUMS.txt`, `METADATA.json` (비결과 메타), `scripts_reference/*`, `pellet_54/geometries/*.json` (4 개), `pellet_54/per_run_json/*.json` (54 개 중 **허용 6 칸 `sigma_lat_max_frac` · `lateral_control_unmet` · `P_fab_MPa` · `compression_basis` · `geom_seed` · `L0_um` + `run_id` 만**) | 제한 열람 | 스크립트 `ALLOW_QC_FIELDS` 화이트리스트로 강제 |
| **열람 안 함 (금지 준수)** | 54 런 팔별 강도·에너지 값 (`sigma_init_*`, `sigma_first_break_*`, `sigma_secant1pct_*`, `sigma_peak_*`, `E_eff_GPa`, `nu_eff`, `G_eff_*`, `G_GB_*`, `G_out_*`, `W_lateral_*`, `ledger_residual_frac`, `n_broken_*`, `rho_omitted_*`, 요약 중앙값, 쌍 비, `pellet_54/req03_trackB_pellet.csv`, `pellet_54/req03_trackB_pellet_summary.json`, `stdout`) | **열람 0** | 일절 열거나 출력하지 않음 |
| **열람 안 함 (금지 준수)** | `AGY_REQ03B-TRACES-1208.zip` 안 `HANDOFF_NOTE.md`, `verdict_results.json` (Rint σ), `W_ad` 23 런 재확정 ③ 판정 지표, 타 검토자 판정문 | **열람 0** | 일절 열지 않음 |

---

## 4. 닫힌 항목 / 안 닫힌 항목

| 항목 | 상태 | 근거 / 남은 일 |
|---|---|---|
| `Q1–Q2` 침대 부피 환산 (`0/54 → 35/54`, `0.954% → 1.489%`) 및 대안 분모 민감도 | **닫힘 (일치 확인)** | `verify_req03b_xchk.py --traces-zip` `S7` |
| `Q3` `lateral_control_unmet` 재판정 및 덧붙임 §4-1·§5-3 `"19/54 통과"` | **안 닫힘 (HOLD · `REQ03B-XCHK-P1-01`)** | `48/54` 확정 실패 · `6/54` `N/A` · `0/54` 통과로 덧붙임·`REQ3-02` 정정 필요 |
| `Q4–Q5` `G_GB` · 압축 파단 및 재실행 궤적 동일성 | **범위 밖 (보류)** | 원 출력 보존 재실행 뒤 별도 요청 |
| `Q6` `REQ3-03` 장부 잔차 항등식 판정 | **판정 닫힘 · 고침안 보완 필요 (`P2-03`)** | `engpot` 기반 `E_gb` · `ΔKE` · `zeta=0` 보조 검증 또는 별도 감쇠 계측 명세 |
| `Q7` 덧붙임 §2 표 5 행 · `adbeb7b8d ↔ d94c55861` diff | **5 행 닫힘 · 누락/오분류 보완 필요 (`P1-01`, `P2-01`, `P2-02`, `P3-01`)** | `trace.txt` 마지막 줄 선택을 §2 #6 으로 이동 · `vz_lin` 불연속 및 제하 속도 `1.71×` 기록 |
| `Q8` `REQ3-06` 원 출력 보존 계획 | **뼈대 닫힘 · 구현 세부 보완 필요 (`P3-02`)** | `-log none`/`thermo 0` 해제 · pre/post `trace` · 두 입자 러너 포함 등 5 항목 |
| `Q9–Q10` `§5 표 v2` 값 무손실 · 표지 · 정본 `litdb` 카드 12 편 대조 | **닫힘 (새 지적 0)** | CSV 59 칸 / 누락 0, MD 누락 0, 정본 카드 12/12 + `Yu & Siegel` 0 편 완전 일치 |
| `Q11–Q12` DFT UBER `δ_c99` (`1/18.0`), `W/(2e²)`, 1저자 Q8 일 보존 | **닫힘 (새 지적 0)** | `verify_req03b_xchk.py` `S5` |
| `Q13` 1저자 Q7 (`~2.7×` · Voigt `2.0–3.3×` · `frame[4]`) | **산술 닫힘 · 한정어 연동 필요 (`P1-01`, `P2-02`)** | `0/54` 횡 제어 통과 확인 및 `H_eff`/`H_free` `+11.5%` 민감도 병기 |

---

## 5. 실행한 명령 (요약 · 서버 접속 0 · LAMMPS 실행 0)

1. `git fetch origin claude/stoic-knuth-NObVQ-backup claude/friendly-meitner-lldvar` 및 `git checkout -b agy/review-req03b-xchk-1208 3b19eb197d34d4293f7264b8491eef0438eab985`
2. `git diff adbeb7b8d d94c55861 -- scripts/req03_trackb_pellet_runner.py`
3. `git merge-base --is-ancestor 61d2bc408 origin/claude/friendly-meitner-lldvar` 및 `git diff --name-only 61d2bc408 origin/claude/friendly-meitner-lldvar -- litdb/papers/`
4. `python3 docs/reviews/agy_req03b_xchk_evidence_20261208/verify_req03b_xchk.py` (2회 연속 실행 → 바이트 동일 `sha256: 675c6f13a7bce7d16ec652c50811c2f656579677aa087b1b576103128e4c2b30`)
5. `python3 docs/reviews/agy_req03b_xchk_evidence_20261208/verify_req03b_xchk.py --traces-zip <AGY_REQ03B-TRACES-1208.zip>` (2회 연속 실행 → 바이트 동일 `sha256: d17034a153160ef1d02a2e14947021a9a231a82413a5be04061ed20a4eb0bed2` · 허용 QC 6 칸만 열람)
