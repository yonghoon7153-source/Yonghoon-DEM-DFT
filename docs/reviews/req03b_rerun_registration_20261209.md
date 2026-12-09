# 요청문_03 트랙 B — 재실행 결과 전 등록 (REQ03B rerun · 2026-12-09 · 1저자 12-09 비준)

> **상태** = **1저자 12-09 비준 · 결과 0 건 · 실행 전** (*"다 권고대로"* = §13 Q1–Q12 권고대로) · 런 0 · 서버 접속 0 · `start` (1저자 GO) = agy 반박 `REQ03B-RR-1209` (요청서 `docs/reviews/agy_req03b_rerun_request_20261209.md` · §13 Q12) 판정을 반입한 뒤.  결과는 나와도 **봉인 전 개발 자료**다.  `[12-09 비준]` 첫 판 표지 = 초안 · 1저자 GO 전 — 본문 정의 · 숫자는 바뀌지 않았다 (답이 모두 권고 = 이미 적힌 값).
> **근거** = 수정 계획 `docs/reviews/req03b_xchk_fix_plan_20261208.md` (1저자 12-08 *"권고대로하고"* = Q1–Q10 권고대로) · agy 판정 `docs/reviews/agy_review_req03b_xchk_20261208.md` (Antigravity 판정 · Codex verified 아님) · 덧붙임 `docs/reviews/w_ad_req03_trackB_amendment_posthoc_20261208.md` §4-5 · 등록 초안 r2 `docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md`.
> **순서 (수정 계획 §3 · §13 Q12)** = 러너 고침 (시험 먼저) → **이 등록** (✅ 1저자 12-09 비준) → agy 반박 `REQ03B-RR-1209` → 판정 반입 → 1저자 GO → 실행.  이 문서 = 둘째 칸.
> **러너** = `scripts/req03_trackb_pellet_runner.py` 고친 판 (커밋 `b080d1049` · 시험 먼저 `af8d55e77` · `caa35ec51`) · 시험 = `scripts/test_req03b_rerun_runner.py` (고치기 전 32 중 29 실패 → 고친 뒤 32/32 · 가짜 LAMMPS).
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
  - 문법 점검 1 런 (245 구 격자 · 0.002 당긴 뒤 제하 · 800 걸음) — 이 바이너리에서 기록 줄 · 제하 블록 · 파서가 도는지만 본다.  결과 아님.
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
- 보고만 (판정 아님): 1 MPa · 3 MPa 문턱 · post 줄만 · pre 줄만 · 상자 부피 분모.
- 옛 칸 `sigma_lat_max_frac` · `lateral_control_unmet` 은 주 JSON 에 실행 정의 (사후) 그대로 남는다.  판정에 안 쓴다.
- [우리 산술] 결과 전 예상 E 9.31–15.52 GPa (등록 r2 §3-5 아핀 상한) 이면 창 끝 σ_zz ≈ 2.7–4.6 MPa → 창 12 걸음 가운데 고른 걸음 3–6.  E 가 그보다 낮으면 고른 걸음이 3 아래가 되어 N/A 가 날 수 있다.
- [관찰] 같은 파단 전 궤적의 두 런은 같은 판정을 받는다 (시험 `test_same_trajectory_same_verdict` · agy 반례 `test_window_locked_to_eeff_window_agy_counterexample`).

### 3-3. 일 (P2-01)

- W_z · W_lat = trace 줄을 **파일 순서로 이은** 사다리꼴.  상자는 change_box 에서만 바뀌므로 W_lat 은 그 걸음의 pre → post 쌍만 모으고, W_z 는 post(k−1) → pre(k) (윗판이 움직이는 구간) 만 모은다.
- 옛 W_lat (post → post 쌍 · `W_lateral_Jm2`) 은 주 JSON 에 그대로.

### 3-4. 100 걸음 결합 기록 · 압축 파단 · engpot · 분리 · 장부 (등록 r2 §3-4 · P2-03 · REQ3-03)

- 파단 = 앞 기록에 있고 이번 기록에 없는 결합 · 파단 걸음 = 이번 기록 걸음 · **압축 = 앞 기록의 dist < r0**.  옛 400 걸음 dump 는 그대로 (옛 칸).
- 칸: `n_broken` · `n_broken_compression` · `frac_broken_compression` · `first_break_compression` · `reappearing_bonds` (BPM 결합은 다시 생기지 않는다 → 0 이 기대 · 0 이 아니면 기술 표지 · 보고 · 러너가 막지는 않는다) · `sigma_init_tension_only_reg_MPa`.
- engpot 상태 = missing (열 없음) · nonfinite · all_zero · ok.
- **분리 (등록)** = 정점 뒤 첫 100 걸음 기록에서 위 ↔ 아래 결합 경로 0 ∧ σ_zz(그 걸음 pre 줄) < 1 % σ_peak.  (실행 정의는 런 끝 결합으로 경로를 봤다.)
- **G_GB_reg** = Σ (분리까지 파단한 결합의 앞 기록 engpot) / A_proj · engpot ok ∧ 분리 ok 일 때만 · 아니면 N/A (사유 칸).  실행 정의 G_GB (Σ W_sep · A_b = 입력 에너지의 메아리) 는 "G_GB" 라 부르지 않는다 (덧붙임 §4-2).
- **장부 (등록)** = 분리 걸음 pre 줄에서 W_ext = W_z + W_lat · ΔKE = KE(t) − KE(0) · ΔPE = PE(t) − PE(0) · 잔차 = W_ext − E_gb − ΔKE − ΔPE.  감쇠 런의 잔차 = 감쇠 손실 + 적분 오차 → **보고만 · 판정 아님**.  옛 '장부 잔차 < 2 %' (항등식 · REQ3-03) 는 쓰지 않는다.
- 보조 2 런 (zeta 0): 같은 칸.  [추정] 감쇠가 없어 잔차가 작을 것이다 · 다만 100 걸음 앞 engpot 은 파단 순간보다 작아 E_gb 를 낮게 잡을 수 있다 → 크기는 결과 뒤 · 판정 아님.
- [미확인] bpm/rotational 에서 `compute bond/local … engpot` 이 결합 탄성 에너지를 주는지 — 이 컨테이너에 LAMMPS 가 없다.  문법 점검 런이 열 존재 · 유한 · 0 아님을 먼저 본다 (§6 · Q3).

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
- 통과 = 다시 돈 점검에서 **옛 div 의 시도가 요동 ≤ 10⁻³** ∧ **그 div 의 dt 가 옛 dt_us 와 비트로 같음** (T_b,min 재현 = 기하 · 매핑 · numpy 쪽 입력 생성이 같다는 일부 증거).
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
- [추정] 기록 줄 (compute bond/local · dump) 은 동역학을 바꾸지 않는다 — 이 대조와 §5 결정성 쌍이 확인한다.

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
| 다시 제출 (`start`) | 끝난 런은 건너뛴다 (주 JSON + registered + SHA256SUMS 셋 다 있을 때만 끝) · 실패 런만 다시 |
| 같은 런이 두 번 실패 (두 번째 `start` 뒤) | 더 제출하지 않는다 · 보고 (1저자) — [관찰] 러너는 실패 횟수를 세지 않는다 · 이 규칙은 절차다 |
| 문법 점검 실패 | engpot 을 빼고 한 번 다시 (Q3) → 통과면 54 런을 engpot 없이 (G_GB_reg = N/A · `engpot_recorded` 거짓) · 또 실패면 멈춤 |
| 결정성 쌍 다름 | 런은 끝까지 · §5 처리 |
| 부하–제하 런의 바탕 런 (S101_Cmean_A1) 실패 | 부하–제하 런 = 의존 실패로 적고 돌리지 않음 |

## 7. 멈춤 조건 (런을 시작하지 않는다)

1. check · preflight 실패: 바이너리 없음 · sha256 다름 · BPM 패키지 없음 (`-h`) · ZIP sha256 다름 · ZIP 안 기하 파일 빠짐 · 그 sha256 다름 · dt 핀 sha256 · 꼴 다름 · 디스크 여유 < 60 GB (Q9) · 이미 끝 표지 (RERUN_DONE.json) 있음.
2. 같은 이름 잡 (`rr_req03b`) 이 큐에 있음 · qos cpu-60 계정 CPU (큐에 있는 몫 + 이 잡 16) > 60 · squeue 실패 (빈 큐로 읽지 않는다).
3. dt 핀 재현 실패 (§3-8).
4. 문법 점검이 engpot 있이 · 없이 모두 실패.
5. 1저자 GO 기록 없음 — `start` 를 치지 않는다.

## 8. 끝 기준

- `<out>/registered/RERUN_DONE.json` (주 54/54 · 보조 2/2 · 실패 0) · `<out>/registered/determinism_check.json` · `<out>/registered/dt_pin_check.json` · `<out>/fixture/grammar_fixture_result.json` · 런마다 `<out>/raw/<run_id>/SHA256SUMS`.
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

## 11. 실행 블록 (ibb cpu-60)

- 생성기 = `scripts/make_req03b_rerun_ibb_block.py` (`--check` = 커밋된 블록이 소스와 다르거나 lint 가 깨지면 rc 1) · 블록 = `docs/reviews/req03b_rerun_20261209/ibb_block.txt` · 시험 = `scripts/test_req03b_rerun_ibb_block.py` (가짜 HOME · 가짜 squeue / sbatch / sacct · 가짜 LAMMPS · 9/9).
- 블록 = 집 꼴: 첫 줄 `set +H` · 느낌표 문자 없음 · 파일 넷 (잡 스크립트 · 러너 · 매핑 · dt 핀) 을 쓰고 **md5 넷이 맞을 때만 `check`** (제출 없음) · 제출 = `start` 한 줄 따로.
- 잡 하위 명령 = `check` · `start` · `status` (완료 수 · 끝 표지 sha256 · 가져올 줄의 자리 표시) · `bundle` (원 덤프 뺀 작은 묶음 rr_receipt.tgz · sha256).
- [관찰] 커밋된 블록 (진짜 고정값) 은 가짜 입력을 거부한다 · 시험 빌드 (가짜 고정값 · `--smoke-test`) 는 check 통과 → start 한 번 제출 → 잡 → 끝 표지 → 두 번째 start 거부 · 같은 이름 잡 · squeue 실패 · cpu-60 몫 초과 · 깨진 붙여넣기 = 제출 0.
- `check` = 코드 sha256 3 · python · numpy 판 · 러너 preflight (바이너리 · ZIP · dt 핀 · 디스크 · `-h` BPM) · 같은 이름 잡 · cpu-60 몫 · 끝 표지.
- 잡 = partition cpu · qos cpu-60 · `-N 1 -n 1 --cpus-per-task=16` · 48 GB · 24 h · 러너 `--rerun-record --aux-zeta0 --grammar-fixture --min-free-gb 60`.
- 1저자가 놓을 것 = 바이너리 (`bin/lmp_serial`) · ZIP (`in/AGY_REQ03B-TRACES-1208.zip`) — 주소 · 포트 · 계정은 리포에 쓰지 않는다.

## 12. 알려진 한계 · 미확인

- [미확인] LAMMPS 문법: `compute bond/local … engpot` (bpm/rotational) · `dump_modify … format float` · 2 단계 옵션의 `xcm(gtop,z)` — 이 컨테이너에 LAMMPS 가 없다.  1 단계는 문법 점검 런이 잡 안에서 먼저 본다.
- [미확인] ibb 에서 228499ff 바이너리가 도는지 (공유 라이브러리) — check 의 `-h` 가 본다.  안 돌면 Q1.
- [미확인] 12-07 런의 python · numpy 판 — dt 핀 점검이 T_b,min 재현만 본다.  나머지는 §4 대조가 본다.
- [미확인] 실제 trace 에 같은 걸음 두 줄이 찍히는지 — [관찰] 러너 주석 (`adbeb7b8d` · `d94c55861`) 이 그렇게 적는다.  한 줄이면 single 로 읽고 판정은 그대로 선다.  문법 점검이 두 줄 걸음 수를 기록한다.
- [관찰] 시험은 가짜 LAMMPS 로만 돌았다 (시험 안 파이썬 · 덱을 읽어 꾸민 출력).  실제 출력 꼴은 문법 점검 런이 처음 본다.
- [관찰] agy 증거 스크립트 (`docs/reviews/agy_req03b_xchk_evidence_20261208/verify_req03b_xchk.py`) 는 러너 줄 번호를 리뷰 핀 `3b19eb197` 에 고정한다 → 고친 러너에서는 그 줄 확인이 실패한다.  그 핀에서 돌린다.
- [추정] 보조 2 런의 장부 잔차 크기 · 판독 넷의 200 걸음 거리 (≤ 100 걸음) 가 판독을 바꾸는 크기 — 결과 뒤.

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
