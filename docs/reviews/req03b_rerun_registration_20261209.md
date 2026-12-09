# 요청문_03 트랙 B — 재실행 결과 전 등록 (REQ03B rerun · 2026-12-09 · v2 결과 전 개정)

> **`[결과 전 개정 v2 · 2026-12-09 · REQ03B-RR-1209 (HOLD) 처분 · 1저자 "권고대로"]`**: agy 독립 반박 `REQ03B-RR-1209` (판정문 `docs/reviews/agy_review_req03b_rr_20261209.md` · Antigravity 판정 · Codex verified 아님) 가 고정 LAMMPS 바이너리(sha256 228499ff3f0e7efa6c12d0d0a7026bcd087cb0adb643d4549e89235969e6bb67) 상류 `BondBPMRotational::single()` 의 주기 경계 `minimum_image` 누락 (`REQ03B-RR-P1-01`, 0 걸음부터 주기 결합 `engpot` 10^7–10^9 배 폭발) 을 직접 재현으로 발견해 HOLD 판정을 내렸다. 1저자 12-09 *"권고대로"* 결정에 따라 **결과 0 건 · 실행 전** 상태에서 다음을 개정한다 (상세 표 §14): (1) **안 A 채택** — 문법 점검(`run_grammar_fixture`)에 0 걸음 `max(engpot) == 0` · `|sum(engpot) − trace_pe|` 검증 및 `all_zero` 거부를 넣어 상류 버그를 `pbc_corrupt` 로 fail-closed 차단하고, Q3 자동 폴백으로 1 단계 54+2 런을 `with_engpot=False` 로 실행한다(`G_GB_reg_Jm2 = N/A`, `G_GB_reg_reason = upstream_single_pbc_bug`); 보조 `AUX_zeta0` 2 런은 주기 경계 포함 정확한 고스트 이미지 `compute pe` (`trace.txt pe`) 로 `E_release_from_pe_fJ = W_ext − ΔKE − ΔPE` (`ledger_reg.status = pe_release_only`) 를 직접 산출한다. (2) `REQ03B-RR-P2-01..04` · `P3-01..04` · `SELF-229` · `SELF-230` 을 시험 먼저(`<<sha:wad-b: add tests-first>>`, 고치기 전 러너 7 실패 · 블록 4 실패 → 고친 뒤 `<<sha:wad-b: close REQ03B-RR-P1-01>>` 러너 39/39 · 블록 11/11 · 매핑 6/6 · 실 `lmp_serial` 문법 점검 2 건 검증)로 닫고 `ibb_block.txt` 를 다시 만들었다. (3) 아래 §1–§13 의 옛 v1 원문은 개정 표시와 함께 보존하며, `start` 는 좁은 재확인 `REQ03B-RR2-1209` (`docs/reviews/agy_req03b_rr2_request_20261209.md`) 및 1저자 실행 GO 뒤에만 친다.
> **상태** = **1저자 12-09 비준 + v2 결과 전 개정 · 결과 0 건 · 실행 전** (*"다 권고대로"* + *"권고대로"* = §13 Q1–Q12 및 §14 `REQ03B-RR-1209` 처분 안 A) · 재실행 54+2 런 0 · 서버 접속 0 · `start` (1저자 GO) = `REQ03B-RR2-1209` 좁은 재확인 뒤.  결과는 나와도 **봉인 전 개발 자료**다.
> **근거** = 수정 계획 `docs/reviews/req03b_xchk_fix_plan_20261208.md` (1저자 12-08 *"권고대로하고"* = Q1–Q10 권고대로) · agy 판정 `docs/reviews/agy_review_req03b_xchk_20261208.md` · agy 판정 `docs/reviews/agy_review_req03b_rr_20261209.md` (모두 Antigravity 판정 · Codex verified 아님) · 덧붙임 `docs/reviews/w_ad_req03_trackB_amendment_posthoc_20261208.md` §4-5 · 등록 초안 r2 `docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md`.
> **순서 (수정 계획 §3 · §13 Q12 · §14)** = v1 러너 · 등록 → agy 반박 `REQ03B-RR-1209` (HOLD · P1-01) → **v2 시험 먼저 · 러너 · 블록 · 등록 개정 (이 문서)** → agy 좁은 재확인 `REQ03B-RR2-1209` → 1저자 GO → 실행.
> **러너** = `scripts/req03_trackb_pellet_runner.py` v2 (sha256 e28abed0f3db94354dd0bd57ee64b8032a8c6a43c3ca2f3ea3bad3e0f5c7a2f4 · 시험 먼저 `<<sha:wad-b: add tests-first>>` · 고침 `<<sha:wad-b: close REQ03B-RR-P1-01>>` · 옛 v1 커밋 `b080d1049` · `af8d55e77` · `caa35ec51`) · 시험 = `scripts/test_req03b_rerun_runner.py` (39/39 OK · 가짜 LAMMPS · 경고 0) + `scripts/test_req03b_rerun_ibb_block.py` (11/11 OK) + 실 `lmp_serial` 245 구 문법 점검 검증 (`with_engpot=True` → `engpot_pbc_corrupt`, `with_engpot=False` → `ok` · `eeff_window=ok` · `lateral_reg=ok` · 동역학 3/3 바이트 일치).
> **이 문서를 쓰며 열지 않은 것** = 54 런 팔별 강도 · 에너지 값 · CSV (sha256 만 셈) · 요약 JSON · dt 점검 JSON 의 값 (sha256 · 칸 이름 · 꼴만 확인 · 값 출력 0) · 원자료 ZIP.  ⚠ 이탈 하나: 결과 README 머리 1–11 행을 열었다 (7 · 11 행에 집계 E_eff · 속도 절반 차가 있다) — 이 문서 · 코드 · 시험 어디에도 쓰지 않았다.
> `[정정 12-09]` 첫 판 (커밋 `c3afb4483`) 의 dt 핀 sha256 은 손으로 옮기다 한 글자가 빠진 63 자였다.  이 판에서 고쳤다 — 블록 · 시험은 그 값을 파일에서 계산하므로 영향 없음.  손으로 적은 고정값 넷 (dt 핀 · 옛 CSV · ZIP · 바이너리) 을 원천 (파일 · agy 증거 스크립트 · B3 결과 문서) 과 기계로 다시 대조 = 4/4 같음.

---

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (이 등록) | 닫지 않는 것 |
|---|---|
| 1 단계 재실행 (기록만 바꿈 · 동역학 = `d94c55861` 판) 의 런 표 · 산출 정의 · QC 규칙 · 기술 실패 · 멈춤 · 끝 기준 · 값 여는 순서 | 실행 (1저자 GO 뒤) · 결과 · 판정 |
| P1-01 고친 횡 점검 규칙 (E_eff 창 잠금 · 고정 2 MPa · 침대 부피 · 앞 · 뒤 두 줄) | 2 단계 동역학 고침 (vz_lin 분모 · 제어기 침대 부피) 의 등록 — 1 단계 결과 뒤 (Q3 (가)) |
| 같은 궤적 대조 (옛 54 ↔ 새 54) · 결정성 쌍 (SENS_LEFM ↔ SENS_W2p0) 의 방법 · 해석 | 요청자 문장 · 원고 숫자 (1저자) |
| ibb cpu-60 실행 블록의 내용 (§11) | 두 입자 러너의 원 출력 남김 (P3-02 ③ 일부 · 이번 범위 밖) |

---

## 1. 무엇을 돌리나

- **1 단계 = 기록만 바꾼 재실행** (수정 계획 Q3 (가)).  [관찰] 러너의 기본 모드는 `d94c55861` 덱 · pellet.data · JSON 과 바이트 같다 (시험 `test_default_mode_equals_d94c55861` · git show 대조).  재실행 모드 (`--rerun-record`) 는 그 덱에 **기록 줄 다섯만** 더한다 (시험 `test_record_deck_keeps_dynamics_lines`):
  - `compute bl2 all bond/local dist engpot`
  - `dump dbon100 all local 100 bond100.dump c_bprop[1] c_bprop[2] c_bl2[1] c_bl2[2]` · `dump_modify dbon100 format float %.15g`
  - `dump dposf all custom 200 posfine.dump id x y z` · `dump_modify dposf sort id format float %.15g`
- **같게 두는 것** (덧붙임 §4-5 ④):
  - 런 표 = `build_54_matrix()` 그대로 (기하 3 × 12 + 민감도 16 + 속도 절반 1 + 부하–제하 1 = 54).
  - 기하 = agy 원자료 ZIP AGY_REQ03B-TRACES-1208 안의 캐시 4 (go_s101_L12 · go_s202_L12 · go_s303_L12 · go_s101_L24).  ZIP sha256 = 0d66f1cc509561d263e165d12f8be0ebbbb78b8a6aa7c0d263d9f218c9a065d7 · 캐시마다 ZIP 안 SHA256SUMS.txt 로 대조.  ZIP 에서 기하 말고 다른 파일은 읽지 않는다.  **새 충전을 만들지 않는다** (캐시가 없으면 멈춤).
  - LAMMPS 바이너리 = lmp_serial sha256 228499ff3f0e7efa6c12d0d0a7026bcd087cb0adb643d4549e89235969e6bb67 (B3 · 12-07 54 런과 같은 판 [agy METADATA 기록]).
  - dt = 옛 점검 파일 `docs/data/req03_trackb_pellet_20261207/dt_energy_precheck.json` (sha256 0cac32cce1d34dbd47643ad6615f20ae03d74a2529372ea939085acaa8bff221) 의 chosen 값을 **그대로** 쓴다.  같은 점검을 이 바이너리에서 다시 돌려 (§3-8) 같지 않으면 멈춘다.
  - 부하–제하 런의 당김 변형 = 옛과 같은 규칙 (S101_Cmean_A1 의 결과로 AUTO).
- **더하는 런** (54 와 섞지 않는다):
  - 문법 점검 1 런 (245 구 격자 · 0.002 당긴 뒤 제하 · 2,000 걸음 · `rate_scale = 35.0` · `E_GPa = 44.12` [`v2`: v1 의 `800 걸음 / rate_scale 87.5 / E_GPa 22.06` 에서 1-ULP `eeff_window` 탈락과 6.12 GPa `lateral_reg N/A` 를 해소해 두 경로를 실제로 밟음]) — 이 바이너리에서 기록 줄 · 제하 블록 · 0 걸음 `engpot` 대조 · `eeff_window` · `lateral_reg` 파서가 도는지만 본다.  결과 아님.  `with_engpot=True` 가 `engpot_pbc_corrupt` 로 떨어지면 자동으로 `fixture_no_engpot` (`with_engpot=False`) 를 돌려 통과 여부를 확인한다 (§6 · §14).
  - 보조 2 런 (zeta_damp = 0 · S101_Cmean_A1 · S101_A1_a1 꼴) — 장부 대조 (P2-03) · Q2.
- **결정성 쌍** (수정 계획 §2-1 (가) · Q6 (가)): SENS_LEFM_A1 ↔ SENS_W2p0_A1 · SENS_LEFM_Cmean ↔ SENS_W2p0_Cmean 은 LAMMPS 입력이 같다 (12 자리 계수 글자까지 · 수정 계획 §1-1 4).  run_id 는 그대로 두고 (옛 대조 때문) 역할을 **결정성 대조**로 적는다 (registered JSON `role`).  보고에서 "LEFM 줄 = W ×2 줄과 같은 런" 한정을 단다.

---

## 2. 팔

| 묶음 | run_id | 수 | 동역학 | 역할 |
|---|---|---|---|---|
| 기하 3 × 팔 12 | S101_* · S202_* · S303_* | 36 | `d94c55861` | 주 |
| 민감도 8 손잡이 × 2 | SENS_{W0p5 · W2p0 · E27p4 · rs0p5 · rs2p0 · LEFM · KnEd · Box2x}_{A1 · Cmean} | 16 | 같음 | 주 (LEFM 둘 = 결정성 대조) |
| 속도 절반 · 부하–제하 | SENS_rateHalf_Cmean · SENS_unload_Cmean | 2 | 같음 | 주 |
| 보조 (Q2) | AUX_zeta0_S101_Cmean_A1 · AUX_zeta0_S101_A1_a1 | 2 | 결합 감쇠 0 (그것만 다름) | 장부 대조 |
| 문법 점검 | FIXTURE_grammar (따로 폴더) | 1 | 작은 격자 | 기술 점검 |

- 동역학 켜기 옵션 (`--vz-lin-height H_free` · `--ctrl-volume bed`) 은 **끈다** (1 단계).  [관찰] 끄면 덱이 같고, 켜면 그 줄만 바뀐다 (시험 `TestDynamicsOptions`).

---

## 3. 산출 정의 (결과 전 · 등록)

출력 자리: 주 JSON `<out>/<run_id>.json` = **실행 정의 그대로** (옛 칸 · 같은 궤적 대조용 · 판정에 안 씀) · 등록 정의 = `<out>/registered/<run_id>.json` · 원 출력 = `<out>/raw/<run_id>/`.

### 3-1. E_eff 창 · 높이 셋 (P2-02 · P3-01 · Q5)

- 줄 = 하중 구간 trace 의 걸음마다 마지막 줄 (post · 실행 정의와 같은 계열).
- 창 = 0 번 줄 → min(첫 파단 줄 − 1, ε ≤ 3 × 10⁻⁴ 인 마지막 줄) · ε = 러너 변형률 dz / H_eff (실행 정의 창과 **같은 줄**).
- **4 점 미만이면 N/A** — 옛 L743 은 4 점을 강제해 첫 파단 뒤 줄이 맞춤에 들어갈 수 있었다 (P3-01 ①).
- E_eff = σ_zz–ε 1 차 맞춤 기울기 · σ_zz = 0.5 (fz_top + fz_bot) / L0² (실행 정의와 같음).
- 높이 셋 (같은 줄 · 같은 맞춤 · 높이만 다름 · E(H) = E(H_eff) × H / H_eff):
  - H_eff = Lz_bed − 1 µm (실행 정의)
  - **H_free = z_top_cut − z_bot_cut = Lz_bed − 2 µm (주 · 수정 계획 Q5 (가))**
  - H_c2c = 위 그립 입자 평균 z − 아래 그립 입자 평균 z (agy 판정 §1-2 정의)

### 3-2. 횡 제어 — P1-01 고친 규칙 (`lateral_control_unmet_reg`)

- 창 = §3-1 의 E_eff 창 걸음.  **런마다 움직이는 하한 없음.**  첫 파단이 창 뒤인 런은 모두 같은 줄을 본다.
- 줄 = 그 걸음의 trace 줄 **전부** — change_box 앞 줄 (pre) · 뒤 줄 (post) · 한 줄뿐 (single).  (P2-01)
- 작은 변형 빼기 = **σ_zz(그 줄) ≥ 2 MPa 인 줄만** (모든 런 · 모든 줄에 같은 고정 문턱 · 수정 계획 Q4 (가) · Q4 = 숫자 확인).
- 분모 = **침대 부피** — σ_xx,bed = c_pvir[1] × (Lz_bed + 6) / H_bed(t) · H_bed(t) = Lz_bed + 윗판 변위 (그 줄의 걸음) · σ_yy 같음.  [관찰] LAMMPS 상자 z 높이 = Lz_bed + 6 (zlo −2 · zhi Lz_bed + 4) 이라 lx · ly 는 약분된다.
- 비 (줄마다) = max(|σ_xx,bed|, |σ_yy,bed|) / |σ_zz|.
- 판정:

  | 경우 | 판정 |
  |---|---|
  | E_eff 창 N/A | N/A (통과 아님) |
  | 고른 걸음 < 3 | N/A (통과 아님) |
  | 고른 줄의 비가 유한하지 않음 | N/A |
  | max 비 > 0.01 | `lateral_control_unmet_reg` = 참 (Song 대조에서 뺀다 · 등록 r2 §3-1) |
  | max 비 ≤ 0.01 | 거짓 (횡 제어 통과) |

- 줄마다 비를 다 남긴다 — `<out>/raw/<run_id>/lateral_rows.csv` (ε ≤ 3 × 10⁻⁴ 범위의 모든 줄 · `in_window` · `checked` 표지 · 침대 · 상자 두 분모).  다른 문턱도 다시 셀 수 있다.
- 보고만 (판정 아님): 1 MPa · 3 MPa 문턱 · post 줄만 · pre 줄만 · 상자 부피 분모.  `[v2 · REQ03B-RR-P2-04]` 주 판정이 `steps_checked < 3` 으로 `N/A` 일 때도 `lateral_sensitivity` (1 MPa · 3 MPa 등) 를 빈 `{}` 로 버리지 않고 채워 출력한다.
- 옛 칸 `sigma_lat_max_frac` · `lateral_control_unmet` 은 주 JSON 에 실행 정의 (사후) 그대로 남는다.  판정에 안 쓴다.
- [우리 산술 · `v2` 정정 (`REQ03B-RR-P2-04`)] 표준 런 (`75,000` 걸음 · `eps_max = 0.10` · `ctrl_every = 20`) 의 `ε ≤ 3 × 10⁻⁴` 창은 `k = 0..11` (최대 `2.9333 × 10⁻⁴`) 이며, `≥ 3` 걸음 (`k = 9, 10, 11`) 이 `σ_zz ≥ 2 MPa` 를 넘으려면 선형 구간에서 **`E_eff(H_eff) ≥ 8.333333 GPa`** (`H_free` 기준 L12 `7.4756 GPa`; `SENS_rateHalf_Cmean` 은 `7.500000 GPa`) 가 필요하다. 결과 전 예상 E 9.31–15.52 GPa (등록 r2 §3-5 아핀 상한) 이면 창 끝 σ_zz ≈ 2.7–4.6 MPa → 창 12 걸음 가운데 고른 걸음 **3–7** (v1 의 "3–6" 은 `15.52 GPa` 기준 `k = 5..11 = 7` 걸음 오산 정정). `KnEd` 아핀 Voigt 상한 (`Z = 6`: `8.79 GPa`) 은 `8.333 GPa` 절벽과 5.5 % 여유뿐이라 비아핀 이완으로 8.33 GPa 아래로 내려가면 횡 제어가 양호해도 `N/A` 가 될 수 있다(1저자 Q4 비준 고정 2 MPa 유지 · 알려진 한계 · `lateral_rows.csv` 와 `lateral_sensitivity` 로 투명 보고).
- [관찰 · `v2` 범위 한정 (`REQ03B-RR-P3-02`)] **두 런 모두 첫 파단이 `ε = 3 × 10⁻⁴` 창 뒤에서 일어날 때**, 같은 파단 전 궤적의 두 런은 같은 판정을 받는다 (시험 `test_same_trajectory_same_verdict` · agy 반례 `test_window_locked_to_eeff_window_agy_counterexample`). 한 런이 창 안에서 먼저 파단하면 창 끝이 달라 판정이 갈릴 수 있다.

### 3-3. 일 (P2-01)

- W_z · W_lat = trace 줄을 **파일 순서로 이은** 사다리꼴.  상자는 change_box 에서만 바뀌므로 W_lat 은 그 걸음의 pre → post 쌍만 모으고, W_z 는 post(k−1) → pre(k) (윗판이 움직이는 구간) 만 모은다.
- 옛 W_lat (post → post 쌍 · `W_lateral_Jm2`) 은 주 JSON 에 그대로.

### 3-4. 100 걸음 결합 기록 · 압축 파단 · engpot · 분리 · 장부 (등록 r2 §3-4 · P2-03 · REQ3-03)

- 파단 = 앞 기록에 있고 이번 기록에 없는 결합 · 파단 걸음 = 이번 기록 걸음 · **압축 = 앞 기록의 dist < r0**.  옛 400 걸음 dump 는 그대로 (옛 칸).
- 칸: `n_broken` · `n_broken_compression` · `frac_broken_compression` · `first_break_compression` (`[v2 · REQ03B-RR-P3-02]` 같은 100 걸음 구간에 복수 결합이 끊기면 `bond100.dump` 줄 순서 첫 결합 기준 — 동시 구간 세부 시간 순은 미분해, 알려진 한계) · `reappearing_bonds` (BPM 결합은 다시 생기지 않는다 → 0 이 기대 · 0 이 아니면 기술 표지 · 보고 · 러너가 막지는 않는다) · `sigma_init_tension_only_reg_MPa`.
- engpot 상태 = `missing` (열 없음) · `nonfinite` · **`pbc_corrupt`** (`[v2 · REQ03B-RR-P1-01]` 0 걸음 `max(engpot) > 1e-6 fJ` 또는 `|sum(engpot) − trace_pe| > max(1e-3, 0.05 |trace_pe|)`) · `all_zero` · `ok`.  `run_grammar_fixture(with_engpot=True)` 는 `engpot_status != "ok"` (`pbc_corrupt` · `all_zero` 포함 · `SELF-229` 해소) 이면 모두 `technical_failure` 로 차단한다.
- **분리 (등록)** = `[v2 · REQ03B-RR-P3-02]` **하중 구간 (`step <= n_steps`)** 정점 뒤 첫 100 걸음 기록에서 위 ↔ 아래 결합 경로 0 ∧ σ_zz(그 걸음 pre 줄) < 1 % σ_peak.  (실행 정의는 런 끝 결합으로 경로를 봤다. 부하–제하 런의 제하 구간 분리를 하중 분리와 섞지 않도록 `step <= n_steps` 가드를 명시.)
- **G_GB_reg** = Σ (분리까지 파단한 결합의 앞 기록 engpot) / A_proj · engpot `ok` ∧ 분리 `ok` 일 때만 · 아니면 `N/A` (사유 칸 `G_GB_reg_reason`).  **`[v2 · 안 A · REQ03B-RR-P1-01]`**: 고정 바이너리 (`228499ff…` · 상류 `BondBPMRotational::single()` `domain->minimum_image` 누락) 에서 `with_engpot=True` 문법 점검은 0 걸음 `engpot` 폭발 (`pbc_corrupt`) 로 자동 차단되고, Q3 폴백이 1 단계 54+2 런을 `with_engpot=False` 로 돌린다 → 1 단계 모든 런의 `G_GB_reg_Jm2 = None (N/A)`, `G_GB_reg_reason = "upstream_single_pbc_bug"`, `engpot_recorded = False`.  실행 정의 G_GB (Σ W_sep · A_b = 입력 에너지의 메아리) 는 "G_GB" 라 부르지 않는다 (덧붙임 §4-2).
- **장부 (등록)** = 분리 걸음 pre 줄에서 W_ext = W_z + W_lat · ΔKE = KE(t) − KE(0) · ΔPE = PE(t) − PE(0) · **`E_release_from_pe_fJ = W_ext − ΔKE − ΔPE`** (`G_release_from_pe_Jm2 = E_release_from_pe_fJ / A_proj × 10⁻³`) — 고스트 이미지를 써서 주기 경계까지 정확한 `compute pe` (`trace.txt pe`) 기반.  `engpot` 이 유효할 때는 `status = "ok"`, 잔차 = `W_ext − E_gb − ΔKE − ΔPE`; **`[v2 · 안 A]` `with_engpot=False` 폴백 시 `status = "pe_release_only"`**, `E_gb_fJ = None`, `residual_fJ = None`, `E_release_from_pe_fJ` · `G_release_from_pe_Jm2` 를 보고한다.  감쇠 런의 잔차/방출 에너지는 감쇠 손실을 포함 → **보고만 · 판정 아님**.  옛 '장부 잔차 < 2 %' (항등식 · REQ3-03) 는 쓰지 않는다.
- 보조 2 런 (zeta 0): 같은 칸.  `[v2 · 안 A]` 감쇠가 0 이고 `compute pe` (`BondBPMRotational::compute()`) 는 주기 경계 고스트 이미지를 정확히 쓰므로(`REQ03B-RR-1209` 4 입자 직접 재현), `E_release_from_pe_fJ = W_ext − ΔKE − ΔPE` 가 상류 `single()` 버그 없이 총 파단 방출 에너지의 직접 측정값이 된다 (적분 오차 포함 · 판정 아님 · 결과 뒤 해석).
- `[v2 확인 완료 · REQ03B-RR-P1-01]` v1 의 `engpot` `[미확인]` 은 해소됐다: 고정 바이너리 (`228499ff…` · git HEAD `098ffdefa525`) 의 `BondBPMRotational::single()` 은 내부 결합에는 4 모드 탄성 에너지를 주나 `domain->minimum_image` 누락으로 주기 경계 결합(실 G-O 침대 4.26–8.66 %)이 0 걸음부터 `10^8–10^10 fJ` 로 폭발한다.  문법 점검 런이 이를 0 걸음 `sum(engpot)` vs `trace_pe` 로 직접 검출하고 안 A 폴백(`fixture_no_engpot`)으로 넘긴다.

### 3-5. 판독 넷 (등록 r2 §3-4 · 덧붙임 §4-4)

- 위치 기록 = 200 걸음 (`posfine.dump` · Q6).  옛 2,000 걸음 pos.dump 그대로 (옛 칸 둘).
- 시점: σ_init (실행 정의 σ_init 걸음) · σ_peak · 분리 (§3-4) · 제하 끝 (제하 런만) → 가장 가까운 200 걸음 기록 (같은 거리면 앞 기록) · 그 걸음의 활성 결합 = 100 걸음 기록으로 그때까지 끊기지 않은 결합.
- 칸: 비결합 관통 (`n_nb_overlap_never` · `n_nb_overlap_broken` · `max_nb_pen_never_nm`) · 균열 닫힘 (`max_closure_over_dc`) · `rho_omitted_max` · 등급 (none / qualified / pure_bond_network · 등록 r2 §3-4 한정 규칙 그대로) · `dump_step` · `offset_steps`.

### 3-6. 속도 열 (P3-01 ②)

- `plate_speed_m_per_s` (= µm/µs) · `strain_rate_per_s_H_eff` · `strain_rate_per_s_H_free` · `n_steps_load` · `eps_max_load` (제하 런 = 그 런의 당김 변형) · `dt_us` · `rate_scale`.

### 3-7. 원 출력 남김 (REQ3-06 · P3-02)

- `<out>/raw/<run_id>/` = in.pellet · pellet.data · trace.txt (pre · post 줄 모두) · bond.dump.gz · bond100.dump.gz · pos.dump.gz · posfine.dump.gz · log.lammps · stdout.txt · stderr.txt · lateral_rows.csv · SHA256SUMS.
- gzip = 이름 없음 · mtime 0 (같은 내용 = 같은 바이트).  압축 전 내용 sha256 = registered JSON `raw_content_sha256`.
- `-log none` → `log.lammps`.  **`thermo 0` 은 그대로 둔다** (Q8) — [추정] `run N every 20` 묶음마다 처음 · 끝 thermo 줄이 찍히고, trace 가 20 걸음마다 같은 양을 담는다 · 바꾸면 덱 글자가 바뀐다.
- dt 점검 = `<out>/raw/_dt_precheck_<K_n 규약>/` (덱 · echeck · log 남김).  기하 생성 = 하지 않는다 (캐시만).  두 입자 러너 = 이번 범위 밖.
- 런 진행 줄 = 값 없음 (`[DONE] <run_id> rerun_record (<초>s)`) · 끝 줄 = 완료 수 · 결정성 수만.

### 3-8. dt 핀 점검

- K_n 규약마다 (flat_punch · bpm_E_over_d) 옛 chosen (div · dt_us) 을 읽고, 같은 점검을 이 바이너리에서 다시 돌린다.
- 통과 = 다시 돈 점검에서 **옛 div 의 시도가 요동 ≤ 10⁻³** ∧ **그 div 의 dt 가 옛 dt_us 와 비트로 같음** (T_b,min 재현 = 기하 · 매핑 · numpy 쪽 입력 생성이 같다는 일부 증거).  `[v2 · REQ03B-RR-P3-03]` 옛 핀 `fluct` 와의 차이 (`fluct_diff`) · 비트 일치 여부 (`fluct_bitwise_equal`) 도 `dt_pin_check.json` 에 **보고 전용**으로 함께 기록해 교차 기계 `libm` 표류를 조기 진단한다 (멈춤 게이트는 아님).
- 하나라도 아니면 **런을 시작하지 않는다** (§7).  결과 = `<out>/registered/dt_pin_check.json`.

---

## 4. 같은 궤적 대조 (옛 12-07 54 ↔ 새 54)

- 언제 = 끝 기준 (§8) 뒤 · 값을 열기 전 (§9).
- 도구 = `python3 scripts/req03_trackb_pellet_runner.py --out-dir <가져온 out> --compare-legacy-csv docs/data/req03_trackb_pellet_20261207/req03_trackB_pellet.csv --legacy-csv-sha256 00ab25854b859acd03fe20667df0b185f9cd28028fbdf8643d2f58c359c93e1e`.
- 방법 = 새 주 JSON 을 옛 CSV 와 같은 글쓰기 (csv.DictWriter) 로 칸마다 글자 대조 · `elapsed_s` 만 뺀다 · 출력 = 칸마다 같음 · 다름 · 빠짐 **수만** (값 출력 0 · 시험 `test_compare_legacy_csv_counts_only`).
- 칸 갈래 (결과 전 등록): **맞춤 칸** = `E_eff_GPa` · `nu_eff` · `sigma_secant1pct_MPa` · `n_broken_at_secant1pct` (numpy polyfit 기울기를 거친다 · python · numpy 판이 다르면 끝자리가 바뀔 수 있다 [추정]) · **직접 칸** = 나머지 (trace · dump 에서 같은 코드의 산술로 온다).
- 해석 (등록):
  - **54 런 × 모든 칸 같음** → "같은 궤적 확인" → 등록 정의 값 = 12-07 런의 **다시 셈** (표지: 다시 셈 · 봉인 전 개발 자료).
  - **직접 칸은 다 같고 다름이 맞춤 칸에만** → "같은 궤적 · 맞춤 칸 환경 차 [추정]" (다시 셈 표지 유지 · 맞춤 칸은 새 값으로 보고).  단 SENS_unload_Cmean 은 S101_Cmean_A1 의 맞춤 칸 (E_eff_GPa) 으로 당김 변형을 정하므로, 그 한 런의 직접 칸 차는 '의존 차' 로 따로 적는다.
  - **직접 칸이 하나라도 다름** (위 의존 차 말고) → 새 결과 (표지: 새 런 · 옛 54 와 다른 궤적) · 옛 값을 대체하지 않는다 · 다른 칸 이름과 수를 보고 · 원인 = 1저자 · 다음 (Q7).
  - [관찰] 도구는 칸마다 수를 낸다 (`fields_with_diff` 목록) · 이 갈래 나눔은 그 목록으로 사람이 한다 (도구가 나누지는 않는다).
- `[v2 정정 · REQ03B-RR-P3-02]` 기록 줄 (compute bond/local · dump) 이 동역학을 바꾸지 않는다는 점은 실 `lmp_serial` 문법 점검 런 (기록 줄 유/무 `trace.txt` · `bond.dump` · `pos.dump` 3/3 바이트 일치) 과 이 §4 대조 (옛 54 ↔ 새 54) 가 확인한다.  (§5 결정성 쌍은 두 런 모두 기록 줄이 켜져 있어 기록 줄 유무의 영향을 분리하지 못하며, 같은 기계 안 비결정성 유무만 확인한다 — v1 의 "§5 결정성 쌍이 확인한다" 오기 정정.)

## 5. 결정성 대조 (SENS_LEFM ↔ SENS_W2p0 · 수정 계획 Q6 (가))

- 비교 = 두 쌍의 원 출력 내용 sha256 (in.pellet · pellet.data · trace.txt · bond.dump · bond100.dump · pos.dump · posfine.dump) · log · stdout · stderr 는 뺀다 (시간 기록).
- 기대 = 두 쌍 모두 **identical**.
- inputs_differ (입력부터 다름) = 사상 · 생성 코드 쪽 결함 → 기술 표지 · 보고.
- outputs_differ (입력 같고 출력 다름) = 이 기계의 비결정성 → **§4 대조의 "다름" 을 동역학 차이로 읽지 않는다** (어느 쪽인지 가를 수 없다) · 보고 · 1저자.
- 결과 = `<out>/registered/determinism_check.json`.

## 6. 기술 실패

| 무엇 | 처리 |
|---|---|
| 런 하나의 LAMMPS rc ≠ 0 · trace 파싱 실패 · 원 출력 빠짐 · 러너 예외 | `<out>/registered/<run_id>.failed.json` (사유만) · 다른 런은 계속 · 끝 표지 = RERUN_PARTIAL.json |
| 다시 제출 (`start`) | 끝난 런은 건너뛴다 (주 JSON + registered + SHA256SUMS 셋 다 존재하고 JSON 파싱이 정상일 때만 끝 · `[v2 · REQ03B-RR-P2-03]` 원자적 임시파일+교체 쓰기) · 기존 부분 결과의 `engpot` 모드나 동역학 옵션이 이번 실행과 다르면 즉시 `RERUN STOP code=resume_mode_mismatch` (rc 2) 로 중단 · 실패 런만 다시 |
| 같은 런이 두 번 실패 (두 번째 `start` 뒤) | 더 제출하지 않는다 · 보고 (1저자) — [관찰] 러너는 실패 횟수를 세지 않는다 · 이 규칙은 절차다 |
| 문법 점검 실패 | `[v2 · 안 A]` 0 걸음 `engpot` 대조(`pbc_corrupt`) · `all_zero` · `nonfinite` · `missing` · `eeff_window` · `lateral_reg` 실패 시 engpot 을 빼고 `fixture_no_engpot` 로 한 번 다시 (Q3) → 통과면 54+2 런을 engpot 없이 (`G_GB_reg = N/A` · `engpot_recorded` 거짓 · `engpot_omitted_reason = upstream_single_pbc_bug`) · 또 실패면 멈춤 |
| 결정성 쌍 다름 | 런은 끝까지 · §5 처리 |
| 부하–제하 런의 바탕 런 (S101_Cmean_A1) 실패 | 부하–제하 런 = 의존 실패로 적고 돌리지 않음 |

## 7. 멈춤 조건 (런을 시작하지 않는다)

1. check · preflight 실패: 바이너리 없음 · sha256 다름 · BPM 패키지 없음 (`-h`) · ZIP sha256 다름 · ZIP 안 기하 파일 빠짐 · 그 sha256 다름 · dt 핀 sha256 · 꼴 다름 · 디스크 여유 < 60 GB (Q9) · 이미 끝 표지 (RERUN_DONE.json) 있음.
2. 같은 이름 잡 (`rr_req03b`) 이 큐에 있음 · qos cpu-60 계정 CPU (큐에 있는 몫 + 이 잡 16) > 60 · `sinfo` 또는 `squeue` 실패 (빈 큐로 읽지 않는다) · `[v2 · REQ03B-RR-P2-03]` 기존 부분 결과와 `engpot` / 동역학 모드 불일치 (`resume_mode_mismatch`).
3. dt 핀 재현 실패 (§3-8).
4. 문법 점검이 engpot 있이 · 없이 모두 실패.
5. 1저자 GO 기록 없음 — `start` 를 치지 않는다.

## 8. 끝 기준

- `<out>/registered/RERUN_DONE.json` (주 54/54 · 보조 2/2 · 실패 0) · `<out>/registered/determinism_check.json` · `<out>/registered/dt_pin_check.json` · `<out>/registered/node_env.json` (`[v2]` arch · python · CPU 모델 · `ldd` 소네임 · 경로 제외) · `<out>/fixture/grammar_fixture_result.json` 및 (폴백 시) `<out>/fixture_no_engpot/grammar_fixture_result.json` · 런마다 `<out>/raw/<run_id>/SHA256SUMS` (56 개).
- `bundle` 로 만든 작은 묶음 (rr_receipt.tgz · 원 덤프 제외) 의 sha256 을 기록 → 리포 반입 (자리 = 1저자 · Q10).
- 원 덤프는 ibb 에 둔다 (보관 기간 = 1저자).
- 등록 r2 §3-5 구현 확인 (같은 기하 · 배치만 다른 팔의 E_eff 차 ≤ 0.5 %) = 원 요약 칸 `E_eff_invariance_pass_le_0p5pct` 그대로 셈 · 넘으면 구현 결함 표지 (보고 · 1저자 · 값은 §9 순서대로 연다).

## 9. 값 여는 순서

1. 기술 (값 아님): 완료 수 · 실패 · dt 핀 · 문법 점검 · 결정성 · SHA256SUMS.
2. 같은 궤적 대조 (§4) — 칸마다 수만.
3. 등록 횡 판정 수 (참 · 거짓 · N/A) — 팔마다.
4. 나머지 등록 값 (E_eff 높이 셋 · 압축 파단 · G_GB_reg · 장부 · 판독 넷).
5. 강도 값 (주 JSON) — §4 가 "같음" 이면 12-07 값과 같다.
- 단계마다 무엇을 열었는지 적는다.  요청자 문장은 1저자가 읽은 뒤에만.

---

## 10. 시간 · 코어 · 디스크 어림 [추정 · 실측 전]

- 12-07 런 시간 합 ≈ 9.3 h · 런당 376–3,662 s (원 기계 · 상태 문서 §1 · 기술 기록).  기록 · 후처리 더함 = +20–50 % [추정] (100 걸음 결합 기록 파싱 · 판독 넷의 O(N²) 분석 · gzip).
- ibb 코어 속도 ↔ 원 기계 = [미확인].
- 코어 = 16 (일꾼 16 · 런마다 직렬 LAMMPS 1 개) · qos cpu-60 한도 60 안 (check 가 큐 몫을 센다).  큰 상자 · 속도 절반 런부터 (LPT) → 벽시간 ≈ 가장 긴 런 × 1.2–1.5 ≈ 1.3–2.5 h [추정] + 점검 몇 분.  잡 시간 한도 24 h.
- 디스크 [추정 · 우리 산술]: 결합 100 걸음 기록 ≈ 27 GB · 400 걸음 ≈ 4 GB · 위치 200 걸음 ≈ 4 GB (압축 전) → gzip 뒤 ≈ 10–12 GB 남음 · 돌 때 최고 ≈ 25–30 GB → 여유 문턱 60 GB (Q9) · ibb 할당량 [미확인].
- 메모리 = 48 GB 요청 [추정 · 큰 상자 런의 파이썬 후처리 ≈ 1 GB · LAMMPS 런당 수백 MB].

## 11. 실행 블록 (ibb cpu-60 · `[v2]` 갱신)

- 생성기 = `scripts/make_req03b_rerun_ibb_block.py` (sha256 804f74828b7dfbac0ac40b046fdc06c45d67e0db4aced9796ea54efc168a1100 · `--check` = 커밋된 블록이 소스와 다르거나 lint 가 깨지면 rc 1 · Windows / Linux 양쪽 이식 통과) · 블록 = `docs/reviews/req03b_rerun_20261209/ibb_block.txt` (183,444 B · md5 f58564667b79148cee689900247f5b54 · sha256 14f0d3ccb2ae56f9042cc8e68d6da2f6887b3e7bba117597c2294f31d8141d0f) · 시험 = `scripts/test_req03b_rerun_ibb_block.py` (가짜 HOME · 가짜 sinfo / squeue / sbatch / sacct · 가짜 LAMMPS · 11/11).
- 블록 = 집 꼴: 첫 줄 `set +H` · 느낌표 문자 없음 · 파일 넷 (잡 스크립트 · 러너 · 매핑 · dt 핀) 을 쓰고 **md5 넷이 맞을 때만 `check`** (제출 없음) · 제출 = `start` 한 줄 따로.
- 잡 하위 명령 = `check` · `start` (감시 줄 `watch -n 30 'squeue -u "$USER"; bash ~/req03b_rerun_20261209/rr_job.sh status'` 출력) · `status` (완료 수 · 끝 표지 sha256 · `dt_pin_check` · `fixture` / `fixture_no_engpot` · `SHA256SUMS` 수 · `legacy_compare_counts` · 감시 줄 · 가져올 줄 자리 표시) · `bundle` (원 덤프 및 `fixture*/raw` 원 로그 뺀 작은 묶음 `rr_receipt.tgz` — `fixture_no_engpot/` 요약 · `node_env.json` 포함 · sha256 · 서버 절대경로 0).
- [관찰] 커밋된 블록 (진짜 고정값) 은 가짜 입력을 거부한다 · 시험 빌드 (가짜 고정값 · `--smoke-test`) 는 check 통과 → start 한 번 제출 → 잡 (`chk_code` · `-h` BPM · `node_env.json` 기록) → 끝 표지 → 두 번째 start 거부 · 같은 이름 잡 · `sinfo`/`squeue` 실패 · cpu-60 몫 초과 · 깨진 붙여넣기 = 제출 0 · `fixture_no_engpot/` 묶음 포함 · 실패 시 절대경로 마스킹 확인.
- `check` = 코드 sha256 3 · python · numpy 판 · 러너 preflight (바이너리 · ZIP · dt 핀 · 디스크 · `-h` BPM) · `sinfo` (`cpu` 파티션) · 같은 이름 잡 · cpu-60 몫 · 끝 표지.
- 잡 = partition cpu · qos cpu-60 · `-N 1 -n 1 --cpus-per-task=16` · 48 GB · 24 h · 러너 `--rerun-record --aux-zeta0 --grammar-fixture --min-free-gb 60` (`--no-engpot` 은 안 넘김 — `fixture` 가 `pbc_corrupt` 증명을 남긴 뒤 자동으로 `fixture_no_engpot` 폴백).
- 1저자가 놓을 것 = 바이너리 (`bin/lmp_serial`) · ZIP (`in/AGY_REQ03B-TRACES-1208.zip`) — 주소 · 포트 · 계정은 리포에 쓰지 않는다.

## 12. 알려진 한계 · 미확인

- `[v2 해소]` 1 단계 LAMMPS 문법 (`compute bond/local … dist` · `dump_modify … format float %.15g` · 제하 블록 · trace 같은 걸음 2 줄 = 99 걸음, 3 줄 이상 = 0) 및 `BondBPMRotational::single()` 의 주기 경계 `engpot` 버그 (`REQ03B-RR-P1-01`) 는 로컬 고정 바이너리(`228499ff…`) 문법 점검 런으로 직접 확인 완료. 2 단계 옵션의 `xcm(gtop,z)` 는 여전히 2 단계 등록 전 `[미확인]`.
- [미확인] ibb 에서 228499ff 바이너리가 도는지 (공유 라이브러리) — check 와 `do_job` 의 `-h` 가 본다.  안 돌면 Q1.
- `[v2 추가 · REQ03B-RR-P3-03]` [미확인] `lmp_serial` 이 `libm.so.6` · `libstdc++.so.6` 에 동적 링크돼 있어 원 기계 ↔ ibb 의 glibc/CPU 차이에 따른 ULP 표류가 파단 뒤 직접 칸 차이로 번질 수 있다 → `do_job` 이 `registered/node_env.json` (`ldd` 소네임 · CPU 모델) 을 남기고, `dt_pin_check.json` 이 핀 `fluct` 와의 차이(`fluct_diff` · `fluct_bitwise_equal`, 보고 전용) 를 기록해 조기 진단한다.
- `[v2 추가 · REQ03B-RR-P2-04 · P3-03]` [알려진 한계] 고정 2 MPa + 최소 3 걸음의 선형 N/A 절벽은 표준 런 `E_eff(H_eff) = 8.333 GPa` (`rateHalf` `7.500 GPa`) 이며, `KnEd` 아핀 Voigt 상한 (`Z = 6`: `8.79 GPa`) 과 5.5 % 여유뿐이다. 비아핀 이완으로 8.33 GPa 아래로 내려가는 팔은 `N/A` 가 날 수 있으나 1저자 Q4 고정 2 MPa 를 유지하고 `lateral_rows.csv` + `lateral_sensitivity` (1 MPa · 3 MPa 등) 를 항상 기록한다.
- `[v2 추가 · REQ03B-RR-P3-02 · P3-04]` [알려진 한계] (1) `compression_reg.first_break_compression` 은 같은 100 걸음 구간 복수 파단 시 `bond100.dump` 줄 순서 첫 결합 기준. (2) `registered_lateral_qc` 에서 같은 걸음 3 줄 이상 (`mid` 위상) 은 주 판정에는 들어가나 `pre_rows_only`/`post_rows_only` 민감도에서는 제외(실 LAMMPS `trace_steps_with_more_rows == 0` 확인).
- [미확인] 12-07 런의 python · numpy 판 — dt 핀 점검이 T_b,min 재현과 `fluct` 대조(보고 전용)를 본다.  나머지는 §4 대조가 본다.
- [관찰] 단위 시험은 가짜 LAMMPS (`39/39` · `11/11`) 로 돌았고, 문법 점검 245 구 2,000 걸음 런은 로컬 실 `lmp_serial` (`228499ff…`) 로 직접 검증했다 (54+2 본 런은 1저자 GO 뒤 ibb 에서 처음 돈다).
- [관찰] agy 증거 스크립트 (`docs/reviews/agy_req03b_xchk_evidence_20261208/verify_req03b_xchk.py`) 는 러너 줄 번호를 리뷰 핀 `3b19eb197` 에 고정한다 → 고친 러너에서는 그 줄 확인이 실패한다.  그 핀에서 돌린다.
- [추정] 보조 2 런의 `E_release_from_pe_fJ` 크기 · 판독 넷의 200 걸음 거리 (≤ 100 걸음) 가 판독을 바꾸는 크기 — 결과 뒤.

---

## 13. 1저자에게 묻는 것 — ✅ 1저자 12-09 답 = 모두 권고대로

> ✅ **1저자 12-09 *"다 권고대로"* = Q1–Q12 모두 권고대로** (서브 세션에서 받음 · 인계 `docs/handoff_to_subsession_20261209.md` §3-1).  답 = 아래 표 오른쪽 칸.  본문 §1–§12 는 이미 권고대로 적혀 있어 **바뀐 정의 · 숫자 없음** · 결과 0 건 · 실행 전.
> Q12 → agy 반박 요청서 `docs/reviews/agy_req03b_rerun_request_20261209.md` (요청 ID `REQ03B-RR-1209` · 리뷰 핀 = 그 요청서가 들어간 작업 가지 커밋) → 판정 반입 → 1저자 GO → `start`.  `start` 전에 바꿀 것이 나오면 이 문서의 개정 (결과 전 · 표지) 으로 한다.
> `[12-09 서브 세션 · 관찰 · 고치지 않음]` 답 ↔ 블록 · 러너 인자 대조: 인자는 답과 같다 (잡 줄 `--aux-zeta0` · `--grammar-fixture` · `--min-free-gb 60` · `REG_DEFS` = 2 MPa · 3 걸음 · H_free · 200 걸음 · 덱 `thermo 0` 그대로 · 동역학 옵션 둘 = 꺼짐).  다만 둘을 요청서 질문으로 보냈다 — ① Q3: 러너의 문법 점검 (`run_grammar_fixture`) 은 engpot 이 `missing` · `nonfinite` 일 때만 실패로 보고 `all_zero` 는 통과로 둔다 — §3-4 의 *"열 존재 · 유한 · 0 아님을 먼저 본다"* 와 다르다 (끝 G_GB_reg = N/A 는 같고, 런은 0 만 든 열을 달고 돌며 끝 표지 `engpot_recorded` 는 참으로 남는다 · §6 은 거짓을 적는다) ② Q1: '원 기계' 쪽 실행 블록 · 명령은 아직 없다 (그 길로 가면 따로 만든다).

| Q | 묻는 것 | 권고 (한 줄) | 1저자 답 (12-09) |
|---|---|---|---|
| Q1 | 기계 — ibb cpu-60 (블록 준비됨) · 같은 바이너리 (228499ff) 가 ibb 에서 안 돌면? | ibb 에 같은 바이너리를 옮겨 check 로 본다 · 안 돌면 원 기계 (같은 바이너리) — ibb 새 빌드면 §4 가 '다른 바이너리 = 새 결과' 로만 읽힌다 | ✅ 권고대로 — 같은 바이너리를 ibb 로 옮겨 check · 안 돌면 원 기계 |
| Q2 | 보조 zeta 0 두 런을 같이 돌리나 | 예 — 2 런 · 장부 대조 (P2-03) · 54 와 섞지 않는다 | ✅ 권고대로 — 같이 · 54 와 섞지 않음 |
| Q3 | 문법 점검이 실패하면 engpot 을 빼고 한 번 다시 → 통과면 engpot 없이 진행 | 예 — G_GB_reg 만 N/A · 횡 QC (P1-01) 는 그대로 선다 | ✅ 권고대로 — engpot 없이 진행 · G_GB_reg 만 N/A |
| Q4 | 작은 변형 빼는 고정 문턱 2 MPa · 최소 고른 걸음 3 | 예 — 지금 러너 값 · 1 · 3 MPa 는 보고만 · 줄마다 비가 남는다 | ✅ 권고대로 — 고정 문턱 2 MPa · 최소 3 걸음 |
| Q5 | E_eff 창 = 실행 정의 줄 (러너 변형률 ≤ 3 × 10⁻⁴) 그대로 · 주 높이 = H_free | 예 — 옛 E_eff · agy 분석과 같은 줄 · 높이는 셋 다 보고 | ✅ 권고대로 — 주 높이 H_free |
| Q6 | 판독 넷 위치 기록 간격 200 걸음 | 200 — 판독 거리 ≤ 100 걸음 · 디스크 ≈ 4 GB 더 (압축 전) | ✅ 권고대로 — 200 걸음 |
| Q7 | §4 대조가 "다름" 이면 | 새 결과로 보고 (옛 값 대체 안 함) · 원인은 다음 | ✅ 권고대로 — 새 결과로 보고 · 옛 값은 그대로 둠 |
| Q8 | `thermo 0` 유지 (agy P3-02 ① 은 해제 권고) | 유지 — 덱 글자 그대로 · 같은 양이 trace 에 있다 · log.lammps 는 남긴다 | ✅ 권고대로 — 유지 |
| Q9 | 디스크 여유 문턱 60 GB | 60 GB — 어림 최고 ≈ 25–30 GB · 할당량을 모른다 | ✅ 권고대로 — 60 GB |
| Q10 | 리포 반입 = 작은 묶음 (rr_receipt.tgz · 원 덤프 제외) · 원 덤프 = ibb 보관 | 예 · 보관 기간 = 1저자 | ✅ 권고대로 — 리포엔 작은 묶음만 · 원 덤프는 ibb 보관 (보관 기간 · 리포 자리 = 아직 안 정함) |
| Q11 | 2 단계 (vz_lin H_free · 제어기 침대 부피) 는 1 단계 결과 뒤 따로 등록 | 예 — 수정 계획 Q3 (가) 그대로 | ✅ 권고대로 — 1 단계 결과 뒤 따로 등록 |
| Q12 | GO — 이 초안 그대로 `start` 를 쳐도 되나 | 반박 리뷰 (Codex · agy 반박 창 중 하나) 를 먼저 받을지 = 1저자 · 받으면 이 문서 + 러너 diff 를 요청서로 | ✅ 권고대로 — GO 전에 이 등록 · 러너 diff 를 agy 반박으로 (요청자에게 갈 결과 · P1-01 을 고친 러너) |

---

## 14. 결과 전 개정 v2 요약 (`REQ03B-RR-1209` 처분 · 2026-12-09 · 1저자 *"권고대로"*)

| 지적 ID | 등급 | v2 처분 (코드 · 블록 · 등록) | 검증 근거 |
|---|---|---|---|
| `REQ03B-RR-P1-01` | P1 (HOLD) | **안 A**: 0 걸음 `max(engpot) == 0` · `|sum(engpot) − trace_pe|` 검증 → `pbc_corrupt` 차단 + Q3 자동 폴백 (`with_engpot=False`, `G_GB_reg_reason = upstream_single_pbc_bug`) + 고스트 이미지 `compute pe` 기반 `ledger_reg` (`status = pe_release_only`, `E_release_from_pe_fJ = W_ext − ΔKE − ΔPE`, `G_release_from_pe_Jm2`) | 실 `lmp_serial` (`228499ff…`): `with_engpot=True` → `engpot_pbc_corrupt` (`step0_max 1.353e9 fJ`, `trace_pe 0.0`), `with_engpot=False` → `status=ok`, 동역학 3/3 바이트 일치 · 단위 시험 39/39 |
| `REQ03B-RR-P2-01` · `SELF-229` | P2 | `run_grammar_fixture` 가 `engpot_status != "ok"` (`all_zero` · `pbc_corrupt` 포함) 및 `eeff_window`/`lateral_reg != "ok"` 를 모두 거부 · `rate_scale = 35.0`, `E_GPa = 44.12` 로 1-ULP 탈락 및 6.12 GPa 절벽 해소 | 실 `lmp_serial` `fixture_no_engpot`: `eeff_window=ok` (8 점), `lateral_reg=ok` (4 걸음) · 시험 `test_fixture_rejects_all_zero_and_pbc_corrupt` |
| `REQ03B-RR-P2-02` | P2 | 재실행/keep_dir 모드에서 상대경로 `-in in.pellet` / `-in in_dt_{div}.lmp` (기본 모드는 `d94c55861` 54/54 바이트 일치 유지) + `_sanitize_error` 경로 마스킹 + `do_bundle` 에서 `fixture*/raw` 원 파일 대신 `SHA256SUMS` · `lateral_rows.csv` 만 포함 | 시험 `test_failed_fixture_and_run_do_not_leak_abs_paths` · 54/54 기본 모드 대조 |
| `REQ03B-RR-P2-03` | P2 | `_main_rerun` 재개 시 기존 `registered/*.json` 과 `engpot` / 동역학 불일치 시 `resume_mode_mismatch` (rc 2) 중단 + `_write_json_atomic` 원자적 쓰기 + `_done()` JSON 무결성 확인 | 시험 `test_resume_mode_mismatch_stops_closed`, `test_truncated_json_is_not_done_and_reruns` |
| `REQ03B-RR-P2-04` | P2 | 고정 2 MPa 유지 (Q4) + 주 판정 `N/A` 때도 `lateral_sensitivity` 5 키 채워 출력 + 등록 §3-2 `3–7` 정정 · `8.333 GPa` 절벽 명시 | 시험 `test_lateral_sensitivity_populated_even_on_na` |
| `REQ03B-RR-P3-01` · `SELF-230` | P3 | `ibb_block.txt` 에 `sinfo`, `watch -n 30`, `fixture_no_engpot/` 묶음, `do_status` 요약, `do_job` `chk_code`/`-h`/`node_env.json`, Windows `--check` 이식 추가 | Windows · WSL `--check` 2/2 OK · 블록 시험 11/11 |
| `REQ03B-RR-P3-02` | P3 | `separation_reg` 에 `step <= n_steps` 가드 + 등록 §3-2 전칭 범위 한정 · §4 L147 오기 정정 · `first_break_compression` 동시 구간 한계 명시 | 시험 `test_separation_reg_ignores_unload_phase` |
| `REQ03B-RR-P3-03` | P3 | `dt_pin_check.json` 에 `fluct_diff` · `fluct_bitwise_equal` (보고 전용) 추가 + 등록 §12 미확인 3 항목 보강 (`findings.json` 죽은 해시 정정은 일요일 Claude 원장 반입 몫) | 시험 `test_dt_pin_check_reports_fluct_diff` |
| `REQ03B-RR-P3-04` | P3 | `test_req03b_rerun_runner.py` (39 시험 · 열린 파일 2 건 닫아 `ResourceWarning` 0) · `test_req03b_rerun_ibb_block.py` (11 시험) 보강 | `-W default` 39/39 + 11/11 + 6/6 OK (경고 0) |

---

## 15. 1저자 발사 GO 봉인 (`REQ03B-RR2-1209` GO 뒤)

- **1저자 발사 GO**: `2026-12-09` · `"권고대로"` (좁은 재확인 `REQ03B-RR2-1209` GO — `docs/reviews/agy_review_req03b_rr2_20261209.md`, P1=0 · P2=0 · P3=3 · Antigravity 표지 · Codex verified 아님 — 반입 뒤, 러너 sha256 `e28abed0f3db94354dd0bd57ee64b8032a8c6a43c3ca2f3ea3bad3e0f5c7a2f4` · 블록 `docs/reviews/req03b_rerun_20261209/ibb_block.txt` md5 `f58564667b79148cee689900247f5b54` 무변경 그대로 1 단계 `ibb cpu-60` 54+2 재실행 `start` 승인 · 위 §1–§14 문턱 · 규칙 변경 없음).
