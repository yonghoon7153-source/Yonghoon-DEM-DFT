[AGY 독립 리뷰] REQ03B-RR-1209 — HOLD
요청: docs/reviews/agy_req03b_rerun_request_20261209.md
독립성 한정: 바탕 런(12-07 54 런 · 원자료 ZIP AGY_REQ03B-TRACES-1208 · 원 러너 d94c55861)과 원 지적(REQ03B-XCHK-1208)은 agy 쪽, 이번 고침(러너 · 시험 · 등록 · ibb 블록)은 Claude 쪽임 — Antigravity 판정 · Codex verified 아님(원장 표지 agy).

---

## 0. 결론 및 범위

- **판정**: **HOLD** (1 단계 재실행 `start` / 실행 GO 보류)
- **리뷰 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` @ `afd05b6315a028ad68cbb7a9ecd34b26ff18227c` (비교 기준 `d94c55861`)
- **HOLD 사유 (새 P1 1 건)**: **REQ03B-RR-P1-01** — 고정 LAMMPS 바이너리(sha256 228499ff3f0e7efa6c12d0d0a7026bcd087cb0adb643d4549e89235969e6bb67 · 소스 git HEAD `098ffdefa525`)의 `BondBPMRotational::single()` (`src/BPM/bond_bpm_rotational.cpp` L1196) 이 `domain->minimum_image` 를 호출하지 않아, `boundary p p f` 에서 x·y 주기 경계를 가로지르는 모든 결합(실 G-O 침대 전체 결합의 4.26–8.66 % · 840–3,494 개)의 `compute bond/local … engpot` 값이 변형 0 인 0 걸음부터 `5.53e7–2.10e10 fJ` (참 `W·A_b` 의 `1.4e7–8.1e9` 배)로 폭발한다 `[직접 재현 · 원자료 대조]`. 지금 그대로 `start` 하면 `run_grammar_fixture` 가 이를 `status = "ok"`, `engpot_status = "ok"` 로 조용히 통과시키고, 완전 분리되는 모든 주 런과 보조 `AUX_zeta0` 2 런의 `G_GB_reg_Jm2` 가 `~10^7–10^8 J/m^2` 로, `ledger_reg.residual_frac` 이 `~−10^7` 로 붕괴한다 `[직접 재현]`.
- **판정 범위**: 결과 0 건 사전 검증 (재실행 런 0 · 서버 접속 0). 기본 모드 `d94c55861` 바이트 동일성 (54/54), 재실행 모드 5 줄 추가 동역학 불변성 (실 바이너리 문법 점검 런 바이트 일치), P1-01 횡 QC 고침 (E_eff 창 잠금 · 침대 부피 · pre/post 두 줄), `registered_work` 부호·크기, `dt` 핀 비트 일치, `--compare-legacy-csv` 54/54 무값 대조, 결정성 쌍 입력 바이트 일치는 모두 정상으로 확인됐다 `[직접 재현]`.
- **요약 집계**: 새 P1 **1 건** (`REQ03B-RR-P1-01`), 새 P2 **4 건** (`REQ03B-RR-P2-01`..`P2-04`, 알려진 한계 · P1 해소 시 병행 권고), 새 P3 **4 건** (`REQ03B-RR-P3-01`..`P3-04`, 알려진 한계).
- **근거 표지 규칙**: 모든 판정 문장에 `[직접 재현]` · `[원자료 대조]` · `[요청자 보고]` · `[추론]` · `[미확인]` 중 하나 이상을 붙인다.

---

## 1. 새 지적 (P1 · P2 · P3)

### 1-1. P1 (1 건 — 보고 숫자 · 장부 판정 직접 붕괴 → HOLD)

#### `REQ03B-RR-P1-01` [P1] 상류 `BondBPMRotational::single()` 주기 경계 `minimum_image` 누락 → `engpot` 10^7–10^9 배 폭발 → `G_GB_reg_Jm2` · `ledger_reg` 붕괴 (문법 점검 · 시험 32/32 모두 미탐지)

- **근거**: `[직접 재현 · 원자료 대조]`
- **원인 (상류 C++ 소스 · git HEAD `098ffdefa525`)**:
  1. `src/compute_bond_local.cpp` L334 는 `atom2 = atom->map(bond_atom[atom1][i])` 로 상자 안으로 래핑된 로컬 원자 인덱스를 얻고, L350–354 에서 `(dx, dy, dz)` 에만 `domain->minimum_image(FLERR, dx, dy, dz)` 를 적용해 `rsq` (`dist = sqrt(rsq)` = 정상) 를 구한 뒤, L361 에서 `bond->single(btype, rsq, atom1, atom2, fbond)` 를 호출한다 `[원자료 대조]`.
  2. `src/BPM/bond_bpm_rotational.cpp` L1162–1244 `BondBPMRotational::single()` 은 `fix_bond_history` 에서 최소영상 기준 벡터 `ri` 를 읽지만(L1180–1183), L1196 에서 `MathExtra::sub3(x[j], x[i], rf)` 로 바로 좌표 차를 구하며 **`domain->minimum_image` 를 호출하지 않는다** `[원자료 대조]`. 반면 `BondBPMRotational::compute()` (L844–875) 는 `neighbor->bondlist` 의 가장 가까운 주기 고스트 이미지를 사용하므로 `compute pe` (`trace.txt pe`) 와 힘·응력·동역학은 정상이다 `[직접 재현 · 원자료 대조]`.
  3. x 또는 y 주기 경계를 넘는 결합은 `|rf| ≈ L_x − r_0`, 기준 벡터 `ri` 와의 사잇각 `γ ≈ π` 가 되어 L487–490 `ebond = 0.5 * (Kr * (rc_norm - ri_norm)^2 + Ks * rc_norm^2 * gamma^2 + Kt * psi^2 + Kb * theta^2)` 가 **변형 0 인 0 걸음부터 `10^8–10^10 fJ`** 로 폭발한다 `[직접 재현]`.
- **반례 1 (실 `lmp_serial` 4 입자 · 2 결합 — 내부 `(1, 2)` vs x 주기 경계 `(3, 4)` · 동일 물성 `a = 0.25 µm`, `W = 0.43 J/m^2`, 참 `W·A_b = 84.4303 fJ`, 800~900 걸음 동시 파단)**:
  - **기대값**: 0 걸음 두 결합 모두 `engpot = 0.0 fJ`, 800 걸음 두 결합 모두 `engpot = 77.8110 fJ`, 합 `155.6219 fJ == trace_pe(800)`.
  - **실제값**: `[직접 재현]`
    - `trace_pe` (`compute pe`): 0 걸음 `0.000000 fJ` (`7.78e-26`), 800 걸음 `155.621934 fJ`, 900 걸음 `0.000000 fJ` (정확).
    - `bond12_int` (내부): 0 걸음 `dist = 0.9`, `engpot = 0.000000 fJ`; 800 걸음 `engpot = 77.810967 fJ`; 900 걸음 사라짐 (정확).
    - `bond34_per` (x 주기 경계): 0 걸음 `dist = 0.9`, **`engpot = 775,929,005.200377 fJ`**; 800 걸음 **`engpot = 774,479,600.455582 fJ`** (**참값의 `9.95 × 10^6` 배**, 당길수록 오히려 감소).
    - 두 결합 파단 직전 합 `E_gb = 774,479,678.27 fJ` (기대 `155.62 fJ` 의 **`4.98 × 10^6` 배**).
- **반례 2 (실 `lmp_serial` 문법 점검 런 `run_grammar_fixture` · 245 구 · 800 걸음)**:
  - **기대값**: 0 걸음 `sum(engpot) == trace_pe == 0.0 fJ`, 이상 시 문법 점검 실패(`technical_failure`).
  - **실제값**: `[직접 재현]` 0 걸음 `trace_pe = 0.000000 fJ`, 내부 616 결합 `sum_int = 0.000000 fJ`, 주기 70 결합 각 `676,439,224.22553 fJ` (해석식 `0.5*(k_r*4.5^2 + k_s*5.4^2*pi^2) = 676,439,224.21 fJ` 와 상대오차 `2.9e-11` 일치) → **`sum_per = 4.735075e+10 fJ`**. 100–800 걸음 동안 `sum_int == trace_pe` (12 자리 일치), 주기 70 결합만 `4.735e+10 fJ` 오염. 그럼에도 `run_grammar_fixture` (L1732) 는 **`status = "ok"`, `engpot_status = "ok"`** 로 통과시켰다.
- **실 G-O 기하 캐시 4 종 영향 (`AGY_REQ03B-TRACES-1208.zip` 기하 캐시만 · 12-07 값 열람 0)**: `[직접 재현 · 원자료 대조]`
  - `go_s101_L12`: 주기 결합 **840 / 10,081 (8.33 %)** · 0 걸음 오염 `engpot` 중앙 `1.447e+09 fJ`, 최대 `4.785e+09 fJ` (`1.43e+07–9.59e+08 × W·A_b`)
  - `go_s202_L12`: **875 / 10,104 (8.66 %)** · 중앙 `1.415e+09 fJ`, 최대 `4.192e+09 fJ` (`1.41e+07–4.90e+08 × W·A_b`)
  - `go_s303_L12`: **845 / 10,081 (8.38 %)** · 중앙 `1.395e+09 fJ`, 최대 `5.016e+09 fJ` (`1.38e+07–3.27e+08 × W·A_b`)
  - `go_s101_L24`: **3,494 / 82,092 (4.26 %)** · 중앙 `6.177e+09 fJ`, 최대 `2.100e+10 fJ` (`5.84e+07–8.10e+09 × W·A_b`)
  - 완전 분리 균열은 주기 x–y 단면 전체를 가르므로 주기 결합 파단이 필연이며, 1 개만 끊겨도 `G_GB_reg_Jm2` (`~10^7–10^8 J/m^2`) 와 `ledger_reg` (`residual_frac ~ −10^7`, 보조 `AUX_zeta0` 2 런 포함) 가 완전히 붕괴한다. 또한 상류 `bond_bpm.cpp` L237–256 의 `store/local` 은 `id1, id2, time, x, y, z, x/ref, y/ref, z/ref` 만 지원해 `engpot` 대안이 아니다 `[원자료 대조]`.
- **재현 명령**:
  ```bash
  python3 docs/reviews/agy_req03b_rr_evidence_20261209/verify_req03b_rr.py \
    --traces-zip <AGY_REQ03B-TRACES-1208.zip> --lmp <lmp_serial>
  ```
  (출력 S7 `q3_geom(...)` 및 S8 `fixture_b100(...)`, `p1_4atom(...)` 참조)
- **해소 길 (1저자 선택 · 결과 전 등록 개정 + 시험 먼저)**:
  - **(안 A · 권고 — 1 단계 기록만 재실행 유지)**: `run_grammar_fixture` 에 0 걸음 `max(engpot) == 0` 및 `|sum(engpot) − trace_pe|` 검증을 추가해 주기 버그를 fail-closed 로 잡게 하고 (`all_zero` 거부 `SELF-229` 포함), 1 단계는 `engpot` 없이 (`with_engpot=False` · 디스크 ~25–30 % 절감) 실행하며 `G_GB_reg = N/A (upstream_single_pbc_bug)` 로 등록한다. 보조 `AUX_zeta0` 2 런은 감쇠 0 이므로 `trace.txt` 의 정확한 `compute pe` (`ΔPE`) 를 통해 `W_ext − ΔKE − ΔPE` 가 곧바로 총 파단 방출 에너지 `E_gb_total` 의 상류 버그 없는 직접 측정값이 된다.
  - **(안 B — 1 단계에서 결합별 `G_GB_reg` 도 내야 한다면)**: 고정 바이너리를 패치하지 않고 기록 줄에 입자 쿼터니언 (`quati quatj quatk quatw`) 덤프를 추가해(동역학 불변 — 별도 바이트 일치 검증 필수) 파이썬 후처리에서 `minimum_image` 를 적용한 `ebond` 를 재구성한다(디스크·파싱 시간 별도 어림 필요).

---

### 1-2. P2 (4 건 — 알려진 한계 · P1 해소 시 병행 수정 권고)

#### `REQ03B-RR-P2-01` [P2] `SELF-229` 확인 + 문법 점검의 1-ULP `eeff_window` / `lateral_reg` N/A 공백

- **근거**: `[직접 재현 · 원자료 대조]`
- **원인**:
  1. (`SELF-229` 확인) 등록 §3-4 (L108: `"열 존재 · 유한 · 0 아님을 먼저 본다"`) · §6 (L164: `engpot_recorded` 거짓) 와 달리 러너 L1732 는 `res["engpot_status"] in ("missing", "nonfinite")` 만 실패로 보고 `all_zero` 를 `status = "ok"`, `engpot_recorded = True` 로 통과시킨다. 변이 시험 `M6` (`"all_zero"` 를 거부 목록에 추가) 도 32/32 OK 로 통과해 시험 커버리지가 없다 `[직접 재현]`.
  2. (신규 발견) `run_grammar_fixture` (`unload_eps = 0.002`, `rate_scale = 87.5`, `n_steps = 400`) 의 3 번째 tick (step 60) 변형률이 `3.000000000000000279e-4` (`3.0e-4 + 5.42e-20`, +1 ULP) 가 되어 `eeff_window_registered` 의 `bisect_right` (L643) 가 3 점(`0, 20, 40`)만 잡아 `eeff_window.status = "N/A"`, `lateral_reg.status = "N/A"` 로 끝난다 `[직접 재현]`. 즉 문법 점검 런이 실 LAMMPS 출력에서 `E_eff` 와 `lateral_reg` 계산 경로를 전혀 검증하지 못한다.
- **재현 명령**: `python3 docs/reviews/agy_req03b_rr_evidence_20261209/verify_req03b_rr.py` (출력 S3 `fixture_eps_tick3`, S6 `mutation_M6_all_zero_fixture`)
- **기대값 vs 실제값**: 기대 = `all_zero` 실패 + `fixture` 에서 `eeff_window = ok` / `lateral_reg = ok`; 실제 = `all_zero` 통과 + `fixture` `eeff_window = N/A`, `lateral_reg = N/A`.

#### `REQ03B-RR-P2-02` [P2] 공개 반입 묶음 `rr_receipt.tgz` 에 서버 절대경로(계정명 포함) 유출 경로

- **근거**: `[직접 재현 · 원자료 대조]`
- **원인**: `run_single_pellet_arm` L984 와 `run_dt_energy_precheck` L512 가 `cwd=td` 임에도 `-in str(in_p)` (절대경로 `/home/<계정>/req03b_rerun_20261209/out/.../in.pellet`) 를 LAMMPS 에 넘긴다. 실행 실패 시 L990 (`proc.stdout[-800:] + proc.stderr[-800:]`) · L1737 (`fixture/grammar_fixture_result.json`) · L1882–1884 (`registered/<run_id>.failed.json`) 가 예외 문자열 300 자를 그대로 쓰고, `make_req03b_rerun_ibb_block.py` L239 `do_bundle` (`find registered fixture -type f`) 이 이 파일들과 `fixture/raw/FIXTURE_grammar/*` 전체를 `rr_receipt.tgz` 에 묶는다 `[원자료 대조]`.
- **반례**: 실패 가짜 바이너리로 `run_grammar_fixture` 실행 시 `grammar_fixture_result.json["reason"]` 에 임시 절대경로가 그대로 기록됐다 (`failed_fixture_leaks_abs_in_path=True`) `[직접 재현]`. (단, 정상 실행 시 `fixture/raw/FIXTURE_grammar/log.lammps`, `stdout.txt`, `stderr.txt` 에는 절대경로가 찍히지 않았다 `[직접 재현]`.)
- **재현 명령**: `python3 docs/reviews/agy_req03b_rr_evidence_20261209/verify_req03b_rr.py` (출력 S4 `failed_fixture_leaks_abs_in_path=True`)
- **기대값 vs 실제값**: 기대 = 공개 묶음 파일에 절대경로 0; 실제 = 실패 시 `-in` 절대경로·예외 경로가 `grammar_fixture_result.json` 및 `*.failed.json` 에 기록돼 `rr_receipt.tgz` 로 반입됨.
- **권고 고침**: L512 · L984 를 상대경로 `-in in.pellet` / `-in in_dt_{div}.lmp` 로 변경 + 실패 문자열 경로 마스킹 + `do_bundle` 에서 `fixture/raw/` 전체 대신 `SHA256SUMS` · `lateral_rows.csv` 만 포함.

#### `REQ03B-RR-P2-03` [P2] `_main_rerun` 재개(`_done`) 가 `engpot` 모드 · 동역학 불일치 및 비원자적 쓰기를 검사하지 않음

- **근거**: `[직접 재현 · 원자료 대조]`
- **원인**: `_done(rid)` (L1869–1871) 는 `<rid>.json` · `registered/<rid>.json` · `raw/<rid>/SHA256SUMS` 세 파일의 존재만 확인한다.
  1. 1 차 실행에서 일부 런이 `engpot=True` 로 완료된 뒤 2 차 `start` 에서 `engpot=False` 폴백(또는 다른 `--vz-lin-height`/`--ctrl-volume`)으로 재개하면, 기존 완료 런을 건너뛰어 같은 결과 폴더에 `engpot_status = "ok"` 와 `"missing"` 이 뒤섞인 채 `RERUN_DONE.json` (`engpot_recorded: false`) 이 `RC = 0` 으로 종료된다 `[직접 재현]`.
  2. `<rid>.json` (L1280) 은 `SHA256SUMS` (L1483) · `registered/<rid>.json` (L1486) 뒤에 비원자적 `.write_text()` 로 쓰이므로, 24 h Slurm `TIMEOUT` `SIGKILL` 이 쓰기 도중 맞으면 반쯤 쓰인 `<rid>.json` 이 `_done(rid) == True` 를 통과해 재개 시 `json.loads()` 크래시를 일으킨다 `[원자료 대조 · 추론]`.
- **재현 명령**: `python3 docs/reviews/agy_req03b_rr_evidence_20261209/verify_req03b_rr.py` (출력 S4 `mixed_engpot_resume`)
- **기대값 vs 실제값**: 기대 = 모드 불일치 시 중단 또는 재실행; 실제 = `rc=0`, `RERUN_DONE.engpot_recorded=False`, `statuses={'S101_Cmean_A1': 'ok', 'S101_Cbulk': 'missing', 'S101_A1_a1': 'missing'}`.

#### `REQ03B-RR-P2-04` [P2] 등록 §3-2 고정 2 MPa + 최소 3 걸음의 8.333 GPa N/A 절벽 · `3–6` 산술 오기 · N/A 시 `lateral_sensitivity` 누락

- **근거**: `[직접 재현 · 원자료 대조]` (순수 산술 및 합성 시험만 · 12-07 값 0 사용)
- **내용**:
  1. 표준 런 (`75,000` 걸음 · `eps_max = 0.10` · `ctrl_every = 20`) 의 `ε ≤ 3×10^−4` 창은 `k = 0..11` (최대 `eps_11 = 11/37500 = 2.9333e-4`) 이며, `≥ 3` 걸음 (`k = 9, 10, 11`) 이 `σ_zz ≥ 2 MPa` 를 넘으려면 선형 구간에서 **`E_eff(H_eff) ≥ 2.0 / (9/37500) = 8.333333 GPa`** (`H_free` 기준 L12 `7.4756 GPa`; `SENS_rateHalf_Cmean` 은 `7.500000 GPa`) 가 필요하다 `[직접 재현]`.
  2. Song 2025 실험 표적 (`4.7 ± 1.1 GPa` · 상한 `5.8 GPa`) 은 `0` 걸음 (`N/A`), 사전등록 r2 §3-3 `KnEd` Voigt 상한 (`Z = 6`: `8.79 GPa`) 은 `8.333 GPa` 절벽과 5.5 % 여유뿐이므로, 비아핀 이완으로 실 `E_eff` 가 8.33 GPa 아래로 내려가는 팔은 횡 제어가 완벽해도 `N/A` 로 Song 대조에서 탈락한다 `[직접 재현 · 추론]`. (1저자가 Q4 로 고정 2 MPa 를 비준했으므로 규칙 변경이 아닌 알려진 한계로 기록.)
  3. 등록 §3-2 L91 의 `"아핀 상한 9.31–15.52 GPa → 창 12 걸음 가운데 고른 걸음 3–6"` 은 오산: `15.52 GPa` 에서 `k = 5` 가 `σ_zz = 2.069333 MPa ≥ 2.0 MPa` 이므로 `k = 5..11` = **7 걸음 (`3–7`)** 이다 `[직접 재현]`.
  4. 러너 L694 는 `steps_checked < min_steps` 로 주 판정이 `N/A` 일 때 `lateral_sensitivity` (`floor_1MPa` 등) 까지 빈 `{}` 로 반환한다 (`NA_SENS_E5GPa`: `lateral_sensitivity_keys=[]`) `[직접 재현]`. `lateral_rows.csv` 가 남아 재계산은 가능하나 `registered/<run_id>.json` 요약에서 1 MPa 민감도가 빠진다.

---

### 1-3. P3 (4 건 — 알려진 한계)

#### `REQ03B-RR-P3-01` [P3] `SELF-230` 확인 + `ibb_block.txt` (`do_bundle` · `do_status` · `do_job`) 운영 공백 및 Windows `--check` 이식성

- **근거**: `[직접 재현 · 원자료 대조]`
- **내용**:
  1. (`SELF-230` 확인) `ibb_block.txt` 에 `sinfo` 확인 줄과 `watch -n 30` 감시 줄이 없다 (`docs/ibb_gpu_20261203/README.md` §13 규칙 3 · 5) `[원자료 대조]`.
  2. (`SELF-230` 확인) `do_bundle` L239 (`find registered fixture -type f`) 가 `fixture_no_engpot/` 를 빠뜨린다 (`fixture_no_engpot_on_disk=True`, `fixture_no_engpot_in_tgz=False`) `[직접 재현]`.
  3. `do_status` L213–232 가 등록 §8 끝 기준 중 `dt_pin_check.json`, `grammar_fixture_result.json`, `raw/*/SHA256SUMS` 개수 (`56`), `legacy_compare_counts.json` 을 요약 출력하지 않는다 `[원자료 대조]`.
  4. `do_job` L196–207 이 계산 노드에서 `chk_code` (코드 sha256 재확인) · `lmp_serial -h` · `ldd` (공유 라이브러리 소네임) · CPU 모델 기록을 생략한다 `[원자료 대조]`.
  5. `make_req03b_rerun_ibb_block.py --check` L352–363 은 Windows 호스트에서 `shutil.which("bash")` 로 잡힌 WSL bash 에 역슬래시 임시 경로를 넘겨 실패한다(Linux/WSL 에서는 `OK block in sync`, `RC = 0`) `[직접 재현]`.

#### `REQ03B-RR-P3-02` [P3] 등록 문서 논리·전칭 과장 및 경계 정의 세부 불일치 3 건

- **근거**: `[직접 재현 · 원자료 대조]`
- **내용**:
  1. 등록 §4 L147 `"기록 줄은 동역학을 바꾸지 않는다 — 이 대조와 §5 결정성 쌍이 확인한다"`: §5 두 쌍은 둘 다 기록 줄 5 개를 켠 상태로 실행되므로 기록 줄 유무의 영향을 분리하지 못한다 (`Q2 (다)` 확인) `[원자료 대조]`.
  2. 등록 §3-2 L92 `"같은 파단 전 궤적의 두 런은 같은 판정을 받는다"`: 두 런 모두 `ε = 3×10^−4` 뒤에서 첫 파단할 때만 성립한다. 한 런이 창 안에서 먼저 파단하면(`EARLY_IN_CAP`: tick 9 파단 → `i_end = 8`, `unmet = False`, `0.3 %` vs `LATE_AFTER_CAP`: tick 20 파단 → `i_end = 11`, `unmet = True`, `1.5 %`) 반대 판정이 나온다 `[직접 재현]`.
  3. 러너 L1387 `separation_reg` 는 `step <= n_steps` 제한이 없어 부하–제하 런이 제하 구간에서 분리되면 레거시 `sep_idx` (L1130, 부하 구간만) 와 범위가 달라진다. 또한 `compression_reg["first_break_compression"]` (L1411) 은 같은 100 걸음 구간에 복수 결합이 끊길 때 시간 순이 아니라 `bond100.dump` 줄 순서 첫 결합을 택한다 `[원자료 대조]`.

#### `REQ03B-RR-P3-03` [P3] 원장 `findings.json` 죽은 커밋 해시 + 등록 §12 미확인 목록 누락

- **근거**: `[직접 재현 · 원자료 대조]`
- **내용**:
  1. `findings.json` 의 `RQ3BX-P101..P302` · `REQ3-03` · `REQ3-06` 메모가 체리픽 전 보조 가지 해시 `bb05dad6e` · `0e8f9b6ea` · `6c4be25de` 를 그대로 적고 있으며, 이 가지에서는 모두 `git cat-file -t` 실패(`exists=False`)다. 등록 L6 의 실제 커밋은 `b080d1049` · `af8d55e77` · `caa35ec51` (`exists=True`; 커밋 `dcab47968` 이 등록만 갱신하고 원장은 놓침) `[직접 재현]`.
  2. 등록 §12 미확인 목록에 (a) `lmp_serial` 의 `libm.so.6` / `libstdc++.so.6` 동적 링크 판 차이에 따른 교차 기계 궤적 표류, (b) `dt_pin_check` 의 `fluct` 대조 부재, (c) `KnEd` 의 8.333 GPa N/A 절벽 근접성이 빠져 있다 `[직접 재현 · 원자료 대조]`.

#### `REQ03B-RR-P3-04` [P3] 시험 공백 및 사소한 경계 주의점

- **근거**: `[직접 재현 · 원자료 대조]`
- **내용**:
  1. `test_req03b_rerun_runner.py` 는 `M6` (`all_zero` 문법 점검 통과) 을 잡지 못하고, `fake_lmp` 가 `single()` 주기 경계 버그를 모사하지 않아 P1-01 을 놓쳤으며, L554 · L1012 의 미닫힘 파일로 `ResourceWarning` 2 건을 낸다 `[직접 재현]`.
  2. `test_req03b_rerun_ibb_block.py` 는 `fixture_no_engpot/` 묶음 누락, 실패 시 절대경로 유출, `RERUN_PARTIAL` 재개, `sinfo`/`watch` 를 시험하지 않는다 `[원자료 대조]`.
  3. `registered_lateral_qc` L709–710 에서 `mid` 위상 행 (같은 걸음 3 줄 이상) 은 `verdict` 에는 들어가나 `pre_rows_only` / `post_rows_only` 양쪽에서 빠진다(실 LAMMPS 에서는 `trace_steps_with_more_rows == 0`) `[원자료 대조]`.

---

## 2. 요청서 질문 1–13 항목별 판정

| 질문 | 요지 | 판정 · 근거 |
|---|---|---|
| **Q1** | 기본 모드 == `d94c55861` 바이트 같음 | **통과** `[직접 재현 · 원자료 대조]`. (가) `req03_trackb_bpm_mapping.py` diff 0. `req03_trackb_pellet_runner.py` diff `+987 / −11` 의 삭제 11 줄 전수 확인: 기본값 (`keep_dir=None`, `rr=None`, `zeta_damp=0.08`, `vz_lin_height="H_eff"`, `ctrl_volume="box"`) 에서 구 코드와 100 % 동일. (나) `AGY_REQ03B-TRACES-1208.zip` 의 실 기하 캐시 4 종으로 54 런 전체(`SENS_unload_Cmean` 은 고정 합성값 0.004)의 `in.pellet` · `pellet.data` · argv 를 `d94c55861` 과 비교: **54/54 바이트 완전 일치** (`q1_54runs: deck_eq=54/54 data_eq=54/54 argv_eq=54/54`). `run_dt_energy_precheck(keep_dir=None)` 도 `in_dt_{100,200,400}.lmp` · `pellet.data` **4/4 바이트 일치**. 기본 CLI 에서 11 개 재실행 옵션 없이 넘기면 `SystemExit` 로 거부 확인 (`--compare-legacy-csv` 와 `--rerun-record` 동시 전달 시 전자가 먼저 실행·종료되는 점만 소소한 주의). |
| **Q2** | 재실행 모드 = 동역학 불변 + 기록 줄 5 + `-log log.lammps` | **(가)(나)(라) 통과 · (다) 등록 문구 오기 확인** `[직접 재현 · 원자료 대조]`. (가) 54 런 모두 `pellet.data` 54/54 바이트 일치, `in.pellet` 은 `dump dbon` 직후·`thermo 0` 직전에 **정확히 5 줄** (`compute bl2`, `dump dbon100`, `dump_modify dbon100`, `dump dposf`, `dump_modify dposf`) 만 추가 (`engpot=True/False` 모두 54/54 일치), argv 는 `-log log.lammps` 만 다름. (나) 상류 `098ffdefa525` 소스 확인: `ComputeBondLocal` (`velflag=0`, `ghostvelflag=0`) 은 통신·이웃 재구축·원자 재배열을 부르지 않으며, `BondBPMRotational::single()` L1175/L1200 은 지역 복사본 `bondstore[7]` 만 수정해 `fix_bond_history` · 힘 · 좌표를 건드리지 않음; `dump_modify sort id` 는 출력 버퍼만 정렬; `dump_modify format float %.15g` 는 `Dump::DOUBLE` 열만 바꿈 (`dump_local.cpp` L202, `dump_custom.cpp` L283). (다) 등록 §4 L147 `"이 대조와 §5 결정성 쌍이 확인한다"` 는 **논리 오기** (`REQ03B-RR-P3-02`): §5 두 쌍은 둘 다 기록 줄 5 개가 켜져 있어 기록 줄 유무의 영향을 분리하지 못함. (라) 로컬 고정 `lmp_serial` (sha256 228499ff…) 로 245 구 800 걸음 문법 점검 런을 기록 줄 5 개 유/무로 직접 비교: `trace.txt` (11,356 B) · `bond.dump` (27,407 B) · `pos.dump` (4,531 B) **3/3 바이트 완전 일치**. |
| **Q3** | `bpm/rotational` `engpot` 뜻 · `SELF-229` · `compute pe` | **HOLD — 새 P1 (`REQ03B-RR-P1-01`) + `SELF-229` 확인 (`REQ03B-RR-P2-01`)** `[직접 재현 · 원자료 대조]`. (가) `bond_bpm_rotational.cpp` L487–490, L1162–1244 에서 `single()` 은 0 이 아니라 `ebond = ½(k_r Δr^2 + k_s r^2 γ^2 + k_t ψ^2 + k_b θ^2)` 를 반환함(문서 `.rst` L279 와 소스 불일치). **그러나** L1196 `MathExtra::sub3(x[j], x[i], rf)` 에 `domain->minimum_image` 가 빠져 x·y 주기 경계 결합(실 G-O 침대 4.26–8.66 %)의 `engpot` 이 `10^7–10^9` 배 폭발함(`p1_4atom`, `fixture_b100` 직접 재현). (나) `SELF-229` 확인: `run_grammar_fixture` L1732 는 `all_zero` 를 통과시킬 뿐 아니라 0 걸음 `sum(engpot) = 4.735e+10 fJ` (`trace_pe = 0.0`) 폭발도 놓치고 `status = "ok"` 를 냄. (다) `compute pe` (`trace.txt pe`) 는 `BondBPMRotational::compute()` L844–919 가 `neighbor->bondlist` 고스트 이미지를 써서 **주기 경계 포함 완전 정확** (`p1_4atom` 800 걸음 `155.621934 == 2 × 77.810967`). (라) 내부 결합에 한정하면 `ebond` 는 비감쇠·비평활 4 모드 탄성 에너지(`smooth no` 에서 정확), 단 100 걸음 기록 간격 때문에 파단 직전 기록(`t_prev`) 은 실제 파단 순간(`t_break`)보다 최대 100 걸음 앞선 에너지를 잡음. |
| **Q4** | P1-01 고침 (`eeff_window_registered`, `registered_lateral_qc`) | **핵심 고침 정상 · 경계 주의 3 건 (`P2-01` · `P2-04` · `P3-02`)** `[직접 재현 · 원자료 대조]`. (가) agy P1-01 반례(tick 7 `1.27 %`, 늦은 파단 tick 40) 정확 검출 (`unmet=True`, `max_ratio=0.0127`, `step=140`). (나) `idx_first ≤ 3` 시 강제 4 점 클램프 없이 `N/A` 확인; 단 `bisect_right(..., 3.0e-4)` 는 이론상 정확히 `3.0e-4` 에 걸릴 때 +1 ULP 에 취약(`FIXTURE_grammar` tick 3 = `3.000000000000000279e-4` 탈락으로 `eeff_window = N/A` 실측; 실제 54 런 중 `75,000` / `150,000` 걸음 런은 여유 `6.7e-6` 이상 안전, `SENS_unload_Cmean` 은 6 자리 `unload_eps` 에 의존). (다) `_phased` 가 `single` · `pre` · `post` 를 모두 판정에 포함(`mid` 는 `verdict` 포함, `pre_rows_only`/`post_rows_only` 제외 — 실 LAMMPS `mid = 0`). (라) `Lz_box = Lz_bed + 6.0` (`pellet.data` L414 `zlo=-2, zhi=Lz+4`) · `H_bed(t) = Lz_bed + dz_fn(st)` 덱과 일치(창 안 `lx·ly/A0` 차 `< 0.02 %`). (마) `"같은 파단 전 궤적 → 같은 판정"` 은 두 런 모두 `ε = 3×10^−4` 뒤에서 파단할 때만 성립 (`EARLY_IN_CAP` `unmet=False` vs `LATE_AFTER_CAP` `unmet=True` 직접 반례). |
| **Q5** | 고정 2 MPa + 최소 3 걸음의 N/A 위험 (순수 산술 · 12-07 값 0) | **알려진 한계 (`REQ03B-RR-P2-04`)** `[직접 재현 · 원자료 대조 · 추론]`. 표준 런 `≥ 3` 걸음 문턱 = `E_eff(H_eff) ≥ 8.333333 GPa` (`H_free` 기준 L12 `7.4756 GPa`; `rateHalf` `7.500000 GPa`). Song 표적 (`4.7 ± 1.1 GPa`) 은 `0` 걸음 (`N/A`), `KnEd` 아핀 Voigt 상한 (`Z=6`: `8.79 GPa`) 은 절벽과 5.5 % 여유뿐이라 비아핀 이완 시 `N/A` 탈락 위험 있음. 등록 §3-2 `"3–6 걸음"` 은 `15.52 GPa` 기준 **7 걸음 (`3–7`)** 오산. 1저자가 Q4 로 2 MPa 를 비준했고 `lateral_rows.csv` 에 전 줄이 남으므로 주 규칙은 유지하되, (1) `N/A` 일 때도 `lateral_sensitivity` (`floor_1MPa` 등) 를 채워 출력하고 (2) 등록 §3-2 에 `8.333 GPa` 절벽과 `3–7` 정정을 명시할 것 권고. |
| **Q6** | 일(`registered_work`) · 100 걸음 결합 · 압축 · 분리 · `G_GB_reg` · 장부 | **`registered_work`·압축·분리 정상 / `G_GB_reg`·장부는 P1-01 로 무효** `[직접 재현 · 원자료 대조]`. (가) `W_lat` 의 `V_box = lx·ly·(Lz_bed+6)` 은 `c_pvir` 의 `1/V_box` 와 정확히 상쇄(`σ_xx,bed·V_bed == sxx·V_box`). 실 `lmp_serial` 단일 `change_box` 검증에서 `W_lat` 부호·크기가 `ΔPE` 와 상대오차 `2.0e-3` / `3.3e-4` 일치, `zeta=0` 245 구 피크 잔차 `−0.0055 %`. (나) `BondBPM::process_broken()` L453–505 가 파단 결합을 원자 배열에서 삭제하므로 `bond100.dump` 에서 깨끗이 사라짐(`p1_4atom` 900 걸음 `entries={}` 확인). `%.15g` 는 구 `%g` (6 자리 · ~1 nm 반올림) 오차를 없애나, 주기 경계 0 걸음 부동소수 뺄셈(`0.899999999999999 < 0.9`) 주의(실 인장 변형 `~10^−3` 에서는 무관). (다) `first_break_compression` L1411 은 동일 100 걸음 구간 복수 파단 시 `bond100.dump` 줄 순서 첫 결합을 택함 (`P3-02`). (라) 부하–제하 런은 `sep_reg = None` → `N/A` (단 L1387 에 `step <= n_steps` 가드가 없어 제하 중 분리 시 레거시와 범위 차이 가능). (마) `G_GB_reg` 와 `ledger_reg` 의 `E_gb_fJ` 는 **P1-01 로 완전 붕괴**(`W_ext` · `ΔKE` · `ΔPE` 는 정상). |
| **Q7** | 판독 4 시점 · 속도 열 · 3 게이지 높이 | **통과** `[직접 재현 · 원자료 대조]`. `_nearest_frame` (L784) 은 동거리 시 앞 프레임 (`<=`), 끝 초과 시 마지막 배수 프레임 선택. `bond_rec_every=100` 이 `pos_rec_every=200` 을 나누므로 `act` (L1457) 는 해당 프레임의 정확한 활성 결합 집합(400 걸음 지연 없음). `analyze_nonbonded_and_closure` 인자 레거시 L1182 와 동일. `sigma_init` 타깃은 전체 파단 기준 `st_init` (등록 §3-4 주 정의 일치). `posfine.dump` 의 `%.15g` 는 L24 (`~21 µm`) 에서 구 `%g` 의 `~0.05–0.1 nm` 좌표 반올림(`u_c` 의 1–5 %)을 제거. 속도 열 (`plate_speed_m_per_s == vz`, `strain_rate_per_s_H_* = vz/H * 1e6`) 및 3 높이 (`E(H) = E(H_eff)*H/H_eff`, `H_free = Lz_bed − 2`, `H_c2c = mean(z_top) − mean(z_bot)`) 산술 모두 정확. |
| **Q8** | `dt` 핀 점검 · 문법 점검 `dt` 안정성 | **통과 + 진단 보강 권고** `[직접 재현 · 원자료 대조]`. (가) 실 `go_s101_L12.json` 에서 `flat_punch` · `bpm_E_over_d` 모두 `T_b_min_ns` 및 `dt_us` 비트 완전 일치(`diff = 0.0`, `Tb_eq=True`, `dt_bitwise_eq=True`). `div=100` 이 새 기계에서 우연히 통과해도 핀 `div=200` 으로 고정됨(L1834, L1844). (나) `dt_energy_precheck.json` 의 `fluct` 는 54 런 결과값이 아니므로, `dt_pin_check.json` 에 `fluct` 차이와 비트 일치 불값(`fluct_exact`)을 추가 기록(멈춤 게이트는 아님)하면 54 런 전에 교차 기계 `libm` 표류를 조기 탐지할 수 있어 권고. (다) 문법 점검 격자 (`a_max = 0.217945 µm`) 의 `T_b_min_ns = 1.754619 ns` 는 실 L12 (`1.561350 ns`) 보다 **12.4 % 길어** `T_b_min / dt = 224.76` (실제 `200` 보다 안전) · 배위수 `5.6` → `dt` 폭주 위험 없음. 단 1-ULP `eps_cap` 오차(`P2-01`) 로 `eeff_window` 가 `N/A` 가 되므로 `rate_scale` 미세 조정 권고. |
| **Q9** | §4 옛 CSV 대조 · §5 결정성 쌍 | **통과 + `ldd` 기록 권고** `[직접 재현 · 원자료 대조]`. (가) `AGY_REQ03B-TRACES-1208.zip` 의 12-07 런별 주 JSON 54 개를 임시 폴더에 풀어(값 열람·출력 0) `--compare-legacy-csv` 실행: **`RC = 0`, `runs=54 missing=0 runs_with_diff=0 fields_with_diff=0`, `all_same=True`**. (나) `np.polyfit` (LAPACK SVD) 을 거치는 4 개 맞춤 칸 (`E_eff_GPa`, `nu_eff`, `sigma_secant1pct_MPa`, `n_broken_at_secant1pct`) 외에 `in.pellet` 계수(`:.12e`)·`pellet.data` 는 IEEE-754 결정적; 반면 `lmp_serial` 이 `libm.so.6` · `libstdc++.so.6` 에 동적 링크돼 있어 (`ldd` 확인) ibb 의 glibc/CPU 차이에 따른 ULP 표류가 파단 뒤 직접 칸 차이로 번질 수 있음 `[직접 재현 · 추론]`. (다) §4 가 `diff > 0` 일 때 동역학 결함과 `libm` 표류를 가르려면 잡 시작 시 `ldd` (소네임·버전, 경로 제외) 와 CPU 모델명을 기록할 것 권고. (라) `SENS_LEFM_*` ↔ `SENS_W2p0_*` 두 쌍 모두 재실행 모드 `in.pellet` · `pellet.data` **바이트 완전 일치**, 7 개 비교 파일에 시간·경로·run_id 없음, `lmp_serial` 직렬 실행이라 코어 배정 무관. |
| **Q10** | 운영 (`_main_rerun` · `_done` · 재개 · 맹검 · 24 h TIMEOUT) | **재개 결함 1 건 (`REQ03B-RR-P2-03`) · 나머지 정상** `[직접 재현 · 원자료 대조]`. (가) `_done(rid)` 가 `engpot` 모드 · 동역학 일치 · 원자적 쓰기를 확인하지 않아 혼합 `engpot` 재개가 `RC = 0` 으로 통과 (`P2-03` 직접 반례). (나) `S101_Cmean_A1` 선실행 → `SENS_unload_Cmean` `unload_eps` 계산(실패 시 의존 실패 기록, 단 `*.failed.json` 은 안 씀) → LPT (`L0^3 / rate_scale` 내림차순) 16 일꾼 스케줄링 정상. (다) 재실행 모드 stdout/로그 및 `do_status` 화면 출력에 실측값·횡 판정 수 0 확인(맹검 유지). (라) 24 h TIMEOUT 시 미완료 `raw/<rid>/` 는 `_KeepDir` 가 정리 후 재실행되나, `<rid>.json` 비원자적 쓰기만 원자적 `os.replace` 로 보강 권고. |
| **Q11** | ibb 블록 · 공개 묶음 위험 (`ibb_block.txt`) | **경로 유출 (`P2-02`) + `SELF-230` 등 (`P3-01`) · 디스크/벽시간 타당** `[직접 재현 · 원자료 대조]`. (가) Linux/WSL `--check` `RC = 0` (`OK block in sync`), `set +H`/느낌표 0/탭 0/CR 0/payload 3 종 일치/md5 게이트 `check` 만 실행 확인; Windows 호스트 `--check` 만 경로 이식성 실패 (`P3-01`). (나) `squeue` 실패 fail-closed · 동명 잡 차단 · `cpu-60` 60 코어 한도 확인 정상; `sinfo` · `watch -n 30` 누락 (`SELF-230` · `P3-01`). (다) 디스크 산술: 16 일꾼 LPT 동시 실행 시 L24 2 런(`~3.0 GB`×2) + `rateHalf`(`~0.8 GB`) + L12 13 런(`~0.4 GB`×13) 과도 피크 `~18–24 GB`, 최종 gzip `~6–10 GB` → `MIN_FREE_GB=60` 은 2.5–3 배 여유로 충분 `[직접 재현 · 추론]`. (라) `do_job` 에 `chk_code` · `-h` · `ldd` 없음 (`P3-01`). (마) `do_status` 에 `dt_pin_check` · `grammar_fixture_result` · `SHA256SUMS` 개수(56) · `legacy_compare_counts` 요약 없음 (`P3-01`). (바) `do_bundle` 이 `fixture_no_engpot/` 누락 (`SELF-230` · `P3-01`), 실패 시 `-in` 절대경로가 `grammar_fixture_result.json` · `*.failed.json` 을 통해 `rr_receipt.tgz` 로 유출 (`P2-02` 직접 재현). (사) 벽시간 어림: `analyze_nonbonded_and_closure` `O(N^2)` 순수 파이썬 루프 실측 `L12` 1 회 `0.479 s` (54 런×5 회 `~2.1 분`), `L24` 64.03 배 외삽 1 회 `~30.7 s` (2 런×5 회 `~5.1 분`), gzip·파싱 포함 후처리 총 `~15–20 분` (GIL 직렬) → `1.3–2.5 h` 벽시간 어림의 10–25 % 수준이며 `24 h` 한도 안으로 충분 `[직접 재현 · 추론]`. |
| **Q12** | 시험 변별력 · 가짜 LAMMPS 맹점 | **기존 결함 변별력 양호 · 실 LAMMPS 맹점 2 건 (`P1-01` · `P2-01`) + 블록 시험 공백 (`P3-04`)** `[직접 재현 · 원자료 대조]`. (가) 구 러너 `d94c55861` 대상 `test_req03b_rerun_runner.py` 32 시험 실행: **29 실패 직접 재현** (`FAILED (failures=29)`). 고정 러너 변이 시험 6 종 중 `M1` (상자 분모 · 4 실패) · `M2` (pre 줄 탈락 · 2 실패) · `M3` (4 점 클램프 · 1 실패) · `M4` (post-post 일 · 1 실패) · `M5` (KE 대신 ΔKE 누락 · 1 실패) 는 모두 검출, **`M6` (`all_zero` 문법 점검 거부 여부) 만 32/32 OK 통과(미검출)**. (나) `iter_local_dump` (5 줄 스킵 = 총 9 줄 헤더) · `iter_pos_dump` · `format float %.15g` 정수 출력 · 제하 런 2 줄/걸음 구조는 실 `lmp_serial` 출력과 일치 확인; 단 `fake_lmp` 가 `BondBPMRotational::single()` 의 주기 경계 버그를 모사하지 않아 P1-01 이 32/32 를 통과함. (다) `test_req03b_rerun_ibb_block.py` 9/9 통과 확인, 단 `fixture_no_engpot/` 묶음 · 경로 유출 · `RERUN_PARTIAL` 재개 · `sinfo`/`watch` 시험 부재 (`P3-04`). |
| **Q13** | 등록 문장 · 전칭 · §12 누락 · 원장 정합성 | **오기 4 건 + 원장 죽은 커밋 해시 (`P2-04` · `P3-02` · `P3-03`)** `[직접 재현 · 원자료 대조]`. (1) 등록 §3-2 L91 `"3–6 걸음"` → 정확 `3–7 걸음` (`P2-04`). (2) §3-2 L92 `"같은 파단 전 궤적 → 같은 판정"` → `ε = 3×10^−4` 뒤 첫 파단 조건 한정 필요 (`P3-02`). (3) §4 L147 `"§5 결정성 쌍이 확인"` → 삭제/수정 (`P3-02`). (4) §3-4 L108 `engpot` `[미확인]` → 상류 주기 경계 버그 `P1-01` 확인으로 갱신. (5) §12 누락: `libm` 동적 링크 표류 · `dt` `fluct` 대조 · `KnEd` 8.333 GPa 근접성 (`P3-03`). (6) 원장 `findings.json` 의 `RQ3BX-P101..P302` · `REQ3-03` · `REQ3-06` 메모가 없는 해시 (`bb05dad6e`, `0e8f9b6ea`, `6c4be25de`) 를 인용 (`b080d1049`, `af8d55e77`, `caa35ec51` 로 정정 필요 · `P3-03`). |

---

## 3. 기존 원장 항목 상태 (닫힘 · 부분 · 열림) 및 닫지 않은 것

결과 0 건 사전 검증이므로, 코드/등록 차원의 수정 완료 여부와 실제 54 런 실행 뒤 닫힘을 구분해 적는다.

| 원장 ID | 상태 (코드·등록 기준) | 판정 근거 |
|---|---|---|
| `RQ3BX-P101` (P1 · 횡 점검 창) | **부분** (코드 고침 확인 · 재실행 전이라 원장 open 유지) | `eeff_window_registered` + `registered_lateral_qc` 가 agy 반례 · 침대 부피 · pre/post 두 줄을 정확히 구현 `[직접 재현]`. 2 MPa 8.333 GPa 절벽 및 N/A 시 민감도 누락은 `P2-04`. 실제 54 런 재분류는 실행 뒤 닫힘. |
| `RQ3BX-P201` (P2 · trace 마지막 줄 · W_lat) | **부분** (코드 고침 확인 · 재실행 뒤 닫힘) | 등록 횡 QC 와 `registered_work` 가 pre/post 두 줄 모두 사용, `W_lat` 부호·크기 실 LAMMPS 검증 완료 `[직접 재현]`. |
| `RQ3BX-P202` (P2 · vz_lin 분모 · 3 게이지 높이) | **부분** (1 단계 3 높이 보고 구현 · 2 단계 옵션 준비) | `H_eff` · `H_free` (주) · `H_c2c` 3 높이 정확 구현, `--vz-lin-height H_free` 옵션 1 줄 변경 시험 통과 `[직접 재현]`. 2 단계 동역학 고침은 1 단계 뒤 별도 등록. |
| `RQ3BX-P203` · `REQ3-03` (P2 · 에너지 장부 · G_GB) | **열림 (P1-01 차단)** | `ΔKE` · `W_lat` pre/post · `AUX_zeta0` 2 런 구조는 구현됐으나, `G_GB_reg_Jm2` 와 `ledger_reg.E_gb_fJ` 가 **상류 `single()` 주기 경계 버그 (`REQ03B-RR-P1-01`) 로 무효** `[직접 재현]`. 해소 전 닫을 수 없음. |
| `RQ3BX-P301` (P3 · 4 점 클램프 · 제하 속도 열) | **부분** (코드 고침 확인 · 재실행 뒤 닫힘) | `< 4` 점 `N/A` 가드 및 속도·`n_steps_load`·`eps_max_load` 열 구현 확인 `[직접 재현]`. |
| `RQ3BX-P302` · `REQ3-06` (P2/P3 · 원 출력 남김) | **부분** (펠릿 러너 구현 · 3 건 보완 남음) | `raw/<run_id>/` 보존 · gzip `mtime=0` · `SHA256SUMS` · `-log log.lammps` · `dt` 원 출력 남김 구현 `[직접 재현]`. 단 재개 모드 불일치(`P2-03`), `-in` 절대경로 유출(`P2-02`), 두 입자 러너(이번 범위 밖)는 남음. |
| `SELF-229` (P2 · 문법 점검 `all_zero` 통과) | **열림 (확대 → `P1-01` · `P2-01`)** | `all_zero` 통과 및 `M6` 미검출 확인, 더불어 0 걸음 `4.735e+10 fJ` 폭발과 `eeff_window N/A` 까지 미탐지 `[직접 재현]`. |
| `SELF-230` (P3 · `sinfo` · `watch` · `fixture_no_engpot/`) | **열림 (`P3-01`)** | 세 항목 모두 미수정 확인 (`fixture_no_engpot_in_tgz=False` 직접 재현) `[직접 재현 · 원자료 대조]`. |

**이번 리뷰에서 닫지 않은 것**: (1) 54 + 2 런 실제 실행 및 12-07 54 런 결과값의 재분류, (2) 2 단계 동역학 옵션 (`--vz-lin-height H_free`, `--ctrl-volume bed`) 의 실 LAMMPS 물리 검증, (3) 두 입자 러너 (`scripts/req03_trackb_twosphere.py`) 원 출력 보존, (4) ibb 실 서버 환경 (`lmp_serial` 실행 가능성 · 할당량 · 실제 벽시간).

---

## 4. 값 열람 범위 기록 (맹검 준수 확인)

- **열람한 것**:
  - 요청서 · 등록 문서 · 수정 계획 · 사후 덧붙임 · 사전등록 초안 r2 · `ibb_gpu_20261203/README.md` · `findings.json` (해당 ID 만) · `handoff_subsession_to_agy_20261209.md`
  - 코드 · 시험 · 블록 (`scripts/req03_trackb_pellet_runner.py`, `scripts/req03_trackb_bpm_mapping.py`, `scripts/make_req03b_rerun_ibb_block.py`, `scripts/test_req03b_rerun_runner.py`, `scripts/test_req03b_rerun_ibb_block.py`, `docs/reviews/req03b_rerun_20261209/ibb_block.txt`)
  - 고정 `dt` 파일 (`docs/data/req03_trackb_pellet_20261207/dt_energy_precheck.json`) · `req03_trackB_pellet.csv` 의 sha256 과 `--compare-legacy-csv` 무값 수 대조만
  - `AGY_REQ03B-TRACES-1208.zip` (4,310,632 B · sha256 0d66f1cc509561d263e165d12f8be0ebbbb78b8a6aa7c0d263d9f218c9a065d7): 기하 캐시 4 종 (Q1 · Q2 · Q3 주기 결합 수 · Q8) 과 12-07 런별 주 JSON 54 개를 **이름만 추출해 `--compare-legacy-csv` 수 대조에만 사용 (값 열람 · 출력 0)**
  - 로컬 고정 LAMMPS 소스 (`098ffdefa525`: `bond_bpm_rotational.cpp`, `bond_bpm.cpp`, `compute_bond_local.cpp`, `dump_local.cpp`, `dump_custom.cpp`, `dump.cpp`, `bond.cpp`) 및 바이너리 (`sha256 228499ff…` — 245 구 문법 점검 런 · 4 입자/2 입자 최소 반례만 실행; 54 런 · 보조 런 · 결정성 쌍 실행 0)
- **열지 않은 것**:
  - 12-07 54 런의 팔별 강도 · 에너지 · `E_eff` · `nu_eff` · 요약 중앙값 · 쌍 비 · `docs/data/req03_trackb_pellet_20261207/README.md`
  - Rint σ (`verdict_results.json`), `W_ad` 23 런 재확정 ③ 판정 지표, 다른 리뷰어의 판정문

---

## 5. 실행 명령 및 증거 파일

- **기존 시험 실행 (WSL2 Linux · Python 3.14.10 · NumPy 2.5.4 · LAMMPS `30 Sep 2026 - Update 1` / git HEAD `098ffdefa525` · 바이너리 sha256 228499ff3f0e7efa6c12d0d0a7026bcd087cb0adb643d4549e89235969e6bb67)**:
  - `python3 scripts/make_req03b_rerun_ibb_block.py --check` → `OK block in sync` (`RC = 0`)
  - `python3 scripts/test_req03b_rerun_runner.py --selftest` → `Ran 32 tests ... OK` (`RC = 0`)
  - `python3 scripts/test_req03b_rerun_ibb_block.py --selftest` → `Ran 9 tests ... OK` (`RC = 0`)
  - `python3 scripts/test_req03_trackb.py` → `Ran 6 tests ... OK` (`RC = 0`)
- **독립 검증 증거 (`docs/reviews/agy_req03b_rr_evidence_20261209/`)**:
  - `verify_req03b_rr.py` — 리포 단독 모드 (LAMMPS · ZIP 없이 재현 가능) 및 전체 모드 (`--traces-zip` · `--lmp`) 지원, 2 회 반복 실행 바이트 결정성 확인 완료
  - `verify_req03b_rr_repo_output.txt` — 리포 단독 모드 결정적 출력 (S1–S6: 파일 sha256 · Q5 순수 산술 · Q8(다) `dt` 비 · Q4 1-ULP 및 조기 파단 반례 · Q10 혼합 `engpot` 재개 · Q11 경로 유출 및 `SELF-230` · Q1 CLI · Q13 죽은 커밋 해시 · Q12 `29/32` 실패 및 `M6` 미검출)
  - `verify_req03b_rr_full_output.txt` — 전체 모드 결정적 출력 (S1–S8: S7 54/54 `Q1`/`Q2(가)` 바이트 일치 · 실 G-O 4 종 주기 결합 전수 집계 · `Q8(가)` 비트 일치 · `Q9(가)` `54/54 all_same` · `Q9(라)` 결정성 쌍 입력 일치; S8 실 `lmp_serial` 문법 점검 0 걸음 `4.735e+10 fJ` 오염 · `Q2(라)` 5 줄 유/무 3/3 바이트 일치 · `P1-01` 4 입자 주기 경계 파단 반례 · `Q6(가)` 단일 `change_box` `W_lat == ΔPE` 검증)
