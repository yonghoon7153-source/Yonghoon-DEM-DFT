[AGY 독립 리뷰] W1G-DECOMP-1215 — 판독 GO (보고 전용 CPU 분해 봉인 승인 · Stage 1 SCIENTIFIC_HOLD 및 Stage 2 / 14c / 16c 중지 유지)
요청: docs/reviews/rebuttal_wave1g_decomp_request_20261215.md
표지: Antigravity 독립 반박 (Codex verified 아님 · 리뷰 핀 claude/stoic-knuth-NObVQ-backup @ 9547499124b9784ea83e40b064bccf3712f37700 · Codex·agy 두 창 병렬 반박 중 agy 반박 창 단독 작성)

> **필수 범위 표지 (원문 유지)**: `DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `role: diagnostic_only` · `decomposition_type: path_specific_conditional` · 보고 전용 진단.

---

## 0. 결론 및 적용 범위

- **결론**: **`판독 GO`** — **`docs/data/suyoung_3d_wave1g_decomp_isect_20261214/` 의 Wave 1G 등록 §3-3 보고 전용 CPU 분해 봉인(`README.md` · 15개 회수 파일 · `intersect` 공통 창 이탈 기록) 정합성 승인** (`새 P1 = 0건 · P2 = 3건 · P3 = 3건`).
- **오독 방지 명시**: 여기서 **`판독 GO`** 는 보고 전용 분해 숫자·해시·위생·`intersect` 이탈 기록·Stage 1 대조 산술이 원자료 JSON 및 동결 도구 코드와 일치함을 승인한다는 뜻이다. **Stage 1 `SCIENTIFIC_HOLD` 해제, 문턱(`10%`) 완화, Stage 2 (`G4–G6`) · `14c` · `16c` GPU 런 재개, 격자 수렴 주장, 또는 입자/복셀 기전 귀속 승인이 절대 아니다.**
- **검토 범위 및 외부 아카이브 경계**:
  - 리포 안 15개 파일(`docs/data/suyoung_3d_wave1g_decomp_isect_20261214/`), `README.md`, 등록서 §3-3(`docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md` v2.2), 동결 도구 `scripts/suyoung_3d_wave1g.py` (sha256 2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a · `CHECK_W1G_OK`), 잠긴 생산자 `scripts/suyoung_3d_am_benchmark.py`, Stage 1 봉인 자료(`docs/data/suyoung_3d_wave1g_stage1_20261214/`), Wave 1F 봉인 자료(`docs/data/suyoung_3d_wave1f_20261211/`), 및 커밋 이력(`92fd1c6d8` · `94898c0de` · `cfbc98a3f` · `23782719b`)에 대한 읽기 전용 독립 재계산·합성 반례 검증을 수행했다 `[직접 재현 · 원자료 대조]`.
  - 새 GPU/CPU 생산 런 0건, 문턱·정의·Wave 1F/Stage 1 봉인 자료·동결 도구 0 바이트 무변경.
  - 상태 파일(`.npz`) 및 원 묶음(`w1g_decomp_isect.tgz` · 멤버 수정 시각)은 리포 밖에 있으므로, 입력 `.npz` 암호학적 해시 대조·점값(`tau2_geom16` · `sigma_se_rel_fv`) 자체의 `.npz` 재계산·원 `.tgz` 재해싱 및 실행 서버 실제 최대 RSS 는 **`[외부 아카이브 · 미확인]`** 경계로 유지한다(README §1·§6의 경계 표기와 일치).
- **핵심 요약 (`D1–D7`)**:
  1. **`D1` (수치·차·상호작용·창·인용 전수 재현 `[직접 재현]`)**: 두 시드 12개 증분·상호작용 칸이 `points.T_*.tau2_geom16` 에서 Python `float64` **0 ULP 비트 일치** 및 정확 이진 분수(`Fraction`) 오차 **`0.0`** 으로 재현된다. 상호작용 대체식, 주/반대 경로 합(`0.0`), 십진 문자열 산술 최대 차(`6e-16`), `common_window_box = [max, min]`, README §3-1/§3-2 표 수치 및 §5 거부 사유 원문 인용 모두 100% 일치한다.
  2. **`D2` (Stage 1 · Wave 1F 대조 산술 `[직접 재현]`)**: `T_12_12` 는 Stage 1 `G1`/`G3` 의 `tau2_geom16` 및 16위상 `sigma_se_rel_fv` 산술평균(`np.mean`)과 **비트 일치**한다. `T_10_10` ↔ `G0`/`G2` 차(`0.03532284405854291` / `0.008674578825250912`, `G0`/`G2` 분모 기준 `0.632%` / `0.195%`), `total` ↔ `G1−G0`/`G3−G2`, 위끝 차(`0.005461170260873116` = `54.6× tol` = `0.1092 µm` = `1.03%`, `0.007032401603241367` = `70.3× tol` = `0.1406 µm` = `1.38%`) 전량 정확하다. 추가로 이 위끝 절단은 `nz_bed = round((z_top−z_floor)/dx)` 에서 `10c` 이산 복셀 층을 정확히 **1층(`s101 106→105`, `s202 102→101`)** 제거한다(`P2-02`).
  3. **`D3` (`intersect` 이탈 기록 정직성 `[직접 재현 · 원자료 대조]`)**: 두 `decomp.sbatch` 차이는 13·14행 `--common-window-mode intersect` 추가(`+62 B`)뿐이고, 시각 순서(`408038/39` `16:49:16` 거부 → `408040/41` `16:51:25` 시작 → 커밋 `92fd1c6d8` `19:07:26` · `94898c0de` `21:05:55` → 첫 분해 숫자 `408041` `12-15 03:51:17 KST`)와 `"창 값을 본 뒤 · 분해 숫자가 생기기 전에 정해졌다"` 표기가 정직하다.
  4. **`D4` (보고 전용 범위 준수 `[원자료 대조]`)**: 새 판정·문턱 대입·격자 수렴·기전 귀속·일반화 0건. §3-4 관찰 문장(부호 및 `|total| < |각 증분|`)도 수치와 정확히 일치한다.
  5. **`D5` · `D6` (§6 누락 항목 및 동결 도구 반례 `[직접 재현]`)**: 등록 §3-3 의 4점·조건부 증분·원래 `pvol`·16위상·`load`·`r_gb=0`·비관통 `null` 규칙(`CE3` 확인)과 구현이 부합한다. 다만 동결 도구 `run_cpu_decomposition_from_npzs` 의 미구현 방어(`nx10<nx12`/시드/패킹 무검증 `CE1·CE2`, `fv_converged=False` 시 `rc=0` `CE4`, 초기 `ram_kwargs` 재사용 — `P2-01`), 교차 투영 `pvol/h_sub³` 축척·`nz_bed −1층`·`phi_se_voxel`/`C1R` JSON 미수록(`P2-02`), `sacct`/JSON 의 `MaxRSS`/`ru_maxrss`·`Submit`/`Start`·실행 환경 미수록(`P2-03`)은 알려진 한계(P2)로 기록한다(이번 `s101`/`s202` 회수 숫자는 4/4점 `16/16` 수렴·관통이라 수치 오류 없음).
  6. **`D7` (15개 사본 해시 · 짝 일치 · 위생 `[직접 재현]`)**: 15/15 파일 바이트(`12,676 B`)·SHA-256 완전 일치, 4/4 짝(`decomp_*.json == logs/stdout_*.json`) 바이트 일치, 15파일+README 모두 LF (`CR=0, BOM=0`), 동결 위생 검사 `HYGIENE_OK` (위반 `0`).

---

## 1. 독립 수치 · 규약 교차검증 표 (`D1–D7`)

> 재현 스크립트: `docs/reviews/agy_w1g_decomp_evidence_20261215/verify_w1g_decomp.py` (2회 연속 실행 바이트 동일 `3,003 B`, sha256 b9b3bf8c24b5ae319a249029d1e25934192ef3cb7443d2b310e22d65b7047b64).

| 질문 / 항목 | README / 봉인 기록 값 | 반박 독립 재산출 값 | 차이 | 판정 | 근거 |
|---|---|---|---|---|---|
| `S0` 동결 도구 · 생산자 핀 | `scripts/suyoung_3d_wave1g.py` `2ed364ec…` | `run_self_check() = CHECK_W1G_OK`, sha256 `2ed364ec…` 완전 일치 | `0` | 일치 | `[직접 재현]` |
| `D7` 15파일 해시·바이트·짝·위생 | 15파일 `12,676 B`, 짝 4/4 동일, LF, `HYGIENE_OK` | 15/15 해시·바이트 일치(`bad=0`), 4/4 바이트 동일, `CR=0/BOM=0`, `HYGIENE_OK (0)` | `0` | 일치 | `[직접 재현]` |
| `D1` 6개 증분·상호작용 (`s101`, `s202`) | 표 12칸, 0 ULP, 정확 이진 차 0, 십진 최대 `6e-16` | `bit_exact=12/12`, `bin_exact=12/12`, `max_dec_diff = 5e-16 (s101) / 6e-16 (s202)`, 대체식·경로합 `0.0`, 원문 인용·표 글자 전수 일치 | `0 ULP` | 일치 | `[직접 재현]` |
| `D1` `common_window_box` | `[0.025, 0.5486419833252766]` / `[0.025, 0.5283273305355739]` | `[max(zf), min(zt)]` 2/2 정확 일치, 두 제출 `windows_box` 2/2 일치 | `0` | 일치 | `[직접 재현]` |
| `D2` `T_12_12` ↔ Stage 1 `G1`/`G3` | `5.100015176888602` / `3.9024093171446834`, σ `0.0616705` / `0.0841235625` | `tau2_geom16` 2/2 비트 일치, `np.mean(16 offsets sigma)` 2/2 비트 일치 | `0 ULP` | 일치 | `[직접 재현]` |
| `D2` `T_10_10` ↔ `G0`/`G2` · `total` | `s101` 차 `0.03532284405854291` (`0.632%`), `s202` `0.008674578825250912` (`0.195%`); `S1 total -0.48809239… / -0.54931067…` | 동일(`G0/G2` 분모 `0.6321% / 0.1949%`; `max` 분모 `0.6281% / 0.1945%` `P3-01`); `S1 total` 비트 일치 | `0` | 일치 | `[직접 재현]` |
| `D2` 창 위끝 차 · `tol` · `µm` · 10c 높이% | `s101`: `0.00546117…` (`54.6×`, `0.1092 µm`, `1.03%`); `s202`: `0.00703240…` (`70.3×`, `0.1406 µm`, `1.38%`) | `54.6117×`, `0.109223 µm`, `1.0322%` (`nz10 106→105`); `70.3240×`, `0.140648 µm`, `1.3779%` (`nz10 102→101`) | `0` | 일치 (`P2-02`) | `[직접 재현]` |
| `D3` `sbatch` diff · 시각 · 커밋 | 13·14행만 차이(`+62 B`), 시작 `16:49:07` / `16:51:25`, `92fd1c6d8` `19:07:26`, `94898c0de` `21:05:55`, 반입 `20:12:35` | `diff_lines=[13,14]` (`only_intersect_flag=True`), `END−Elapsed` 4/4 정확 일치, 커밋 시각 전수 일치(`94898c0de` author `20:30:53` / committer `21:05:55 KST` `P3-02`) | `0` | 일치 | `[직접 재현 · 원자료 대조]` |
| `D4` 보고 전용 범위 · §3-4 관찰 | 판정/문턱/수렴/기전/일반화 없음; 부호·`\|total\|` 관찰 | `signs_ok=True` (2/2), `abs_total_lt_increments=True` (2/2), 과잉 주장 0 (`z_alignment_tested: false` 누락 `P3-03`) | `0` | 일치 | `[직접 재현 · 원자료 대조]` |
| `D5` · `D6` 등록 §3-3 · 도구 코드 · 반례 | 4점·조건부 증분·`pvol`·`null` 규칙; §6 항목 1–7 | 비관통 `null` 통과(`CE3`), 균일 슬랩 `10c→12c` B-spline 내부 리플 `0.953–1.024`; 단 `CE1/CE2/CE4` 도구 방어 공백(`P2-01`), `pvol/nz/phi/C1R`(`P2-02`), `MaxRSS/Submit`(`P2-03`) | 알려진 한계 | **P2 3건** | `[직접 재현]` |

---

## 2. 새 지적 목록 (P1 0건 · P2 3건 · P3 3건) 및 고칠 문장 제안

### 2-1. P1 (보고 숫자나 주장을 바꾸는 결함 — HOLD 사유)

- **없음 (0건)**. 15개 파일 해시·바이트·위생, 12개 증분·상호작용 비트 재현, Stage 1 / Wave 1F 대조 산술, `intersect` 이탈 기록, 보고 전용 범위 한정 모두 원자료와 일치하며 보고 숫자나 주장을 뒤집는 결함이 없다 `[직접 재현]`.

### 2-2. P2 (알려진 한계 · §6 및 차기 도구 개정 보강 항목 — 3건, 비차단)

#### `W1GDC-P2-01` (D5 · D6) — 동결 도구 `run_cpu_decomposition_from_npzs` 의 입력 대조·실패 종료코드 방어 공백 (`CE1` · `CE2` · `CE4`)
- **위치**: `scripts/suyoung_3d_wave1g.py` L2956–3088 (`run_cpu_decomposition_from_npzs`) 및 `docs/data/suyoung_3d_wave1g_decomp_isect_20261214/README.md` §6 항목 1·6.
- **근거**: `[직접 재현]` (`verify_w1g_decomp.py [S6]`, 합성 `.npz` 반례 `CE1`, `CE2`, `CE4`).
- **반례 · 기대값 vs 실제값**:
  1. **입력 순서 뒤바뀜 / 동일 파일 중복 미거부 (`CE1`, `CE2`)**: `run_cpu_decomposition_from_npzs` 는 `nx10 < nx12`, `pack_sha256` 동일성, `seed` 동일성을 검사하지 않는다. 합성 테스트에서 `--npz-10c` 에 `nx=24`, `--npz-12c` 에 `nx=20` 을 뒤바꿔 넣어도(`CE1`) 또는 같은 파일을 두 번 넣어도(`CE2`) **`rc = 0`** 으로 정상 종료한다(기대값: 차기 도구 개정 시 `nx10 >= nx12` 또는 `pack_sha256` 불일치 시 fail-closed `rc = 2` 거부).
  2. **내부 FV 미수렴(`TECH_ERROR`) 시 `rc = 0` 반환 (`CE4`)**: 내부 호출 `run_tau2_geom16_from_npz_w1g` 가 `fv_converged = False` (`status = "TECH_ERROR"`, `n_converged = 15/16`)를 돌려줘도 `run_cpu_decomposition_from_npzs` L3082 가 무조건 `out["rc"] = 0` 을 설정한다(기대값: `fv_converged == False` 이면 `TECH_ERROR` 표지 및 `rc = 2` 반환, 비관통 `SCIENTIFIC_HOLD` 와 분리).
  3. **초기 `ram_kwargs` 고정 재사용**: L2957 에서 한 번 잰 `ram_kwargs` 를 네 번의 `run_tau2_geom16_from_npz_w1g` 호출에 그대로 넘겨(`ram_preflight_override=ram_kwargs`), 점 실행 사이의 실측 잔여 RAM 변화를 다시 점검하지 않는다.
  - **이번 봉인에 미친 영향**: 실제 회수된 `s101`·`s202` JSON 에서는 4/4 점 모두 `fv_converged = true`, `se_percolating = true`, `n_percolating = 16` 이고, `windows_box` 와 `T_12_12` 가 Stage 1 `G0/G1`, `G2/G3` 와 일치하므로 이번 보고 숫자에는 영향이 없다(동결 도구는 무변경 유지).
- **재현 명령**:
  ```bash
  python docs/reviews/agy_w1g_decomp_evidence_20261215/verify_w1g_decomp.py
  # [S6] CE1_swapped_nx24_nx20, CE2_duplicate_same_npz, CE4_fv_nonconverged_subcall 확인
  ```
- **고칠 문장 제안** (`README.md` §6 항목 1·6 보강):
  > `1. … (덧붙임: 동결 도구 run_cpu_decomposition_from_npzs 자체도 두 입력의 nx10 < nx12 · pack_sha256 · seed 일치 검사나 내부 fv_converged=False 시 비-0 종료코드 반환을 하지 않는다 — 이번 두 JSON 은 4/4점 fv_converged=true · 16/16 관통이라 해당 경로를 밟지 않았다.)`
  > `6. … (초기 1회 측정한 ram_kwargs 를 내부 4점 호출에 재사용하며, 실행 중 프로세스 최대 RSS (ru_maxrss) 는 JSON 에 남지 않는다.)`

#### `W1GDC-P2-02` (D2 · D5 · D6) — `README §3-1` · `§5` · `§6` 에 `pvol` 유지·교차 투영 축척, `10c` 이산 복셀 1층 절단(`nz_bed`), 및 JSON 내 `phi_se_voxel` · `C1R` 누락 미기재
- **위치**: `docs/data/suyoung_3d_wave1g_decomp_isect_20261214/README.md` §3-1 L62, §5 L123, §6 항목 2; `scripts/suyoung_3d_wave1g.py` L2727–2763; `scripts/suyoung_3d_am_benchmark.py` L1123, L1286–1294, L1353–1355.
- **근거**: `[직접 재현 · 원자료 대조]` (`verify_w1g_decomp.py [S3]·[S5]·[S6]`).
- **기대값 vs 실제값**:
  1. **등록 §3-3 `pvol` 및 교차 투영 격자 의미**: `README §3-1 L62` 는 `v = (10c 또는 12c 상태의 nx · ny)` 로만 적었으나, 실제 코드는 등록 §3-3 대로 **입자 파일 `p` 의 원래 `pvol_se_box` · `pvol_am_box`** 를 유지한 채 격자 `v` 의 `nx` 로 `dx = 1/nx`, `nz_bed = max(4, round((z_top−z_floor)/dx))`, B-spline `N_2` 부셀 폭 `h_sub = dx/2` 를 결정한다(`scale = pvol / h_sub³` 이 교차 투영 `T(10,12)` 에서 `1.728×`, `T(12,10)` 에서 `0.5787×` 로 바뀜; 균일 슬랩 합성 시험에서 `10c→12c` 내부 리플 `0.953–1.024` 확인 `[직접 재현]`).
  2. **`10c` 이산 복셀 1층 절단**: `intersect` 창은 연속 높이 `1.03% / 1.38%` 를 자를 뿐 아니라 `nz_bed = round((z_top−z_floor)/dx)` 에서 **`10c` 격자 층 수를 정확히 1층 줄인다(`s101: 106 → 105`, `s202: 102 → 101`)** (`12c` 는 `126`, `121` 불변).
  3. **`phi_se_voxel` · `C1R` 미수록**: `decomp_*.json` 은 점 요약에 `phi_se_voxel` 과 `C1R (+1, +1)` 롤 검증을 싣지 않는다(`τ²_geom16 × σ_rel` 근사치 `s101 0.312–0.315` · `s202 0.321–0.330` 은 거의 일정한 반면 `σ_rel` 이 `2.03×` · `1.79×` 변동; 절단·교차 투영 3점의 `C1R` 불변성은 미실행 `[미확인]`).
- **재현 명령**:
  ```bash
  python docs/reviews/agy_w1g_decomp_evidence_20261215/verify_w1g_decomp.py
  # [S3] nz10=106->105 / 102->101, [S5] approx_phi & sig_T12_10_over_T10_12, [S6] bspline_slab_10on12_interior 확인
  ```
- **고칠 문장 제안**:
  - `README §3-1 L62`: `v = 어느 복셀 격자에 투영하는가 (10c 또는 12c 상태의 nx · ny → dx = 1/nx · nz_bed = round((z_top−z_floor)/dx) · 부셀 폭 h_sub = dx/2 결정; 입자 체적 pvol_se_box · pvol_am_box 는 입자 파일 p 의 원래 값을 유지)`
  - `README §5 L123`: `… (10c 창 높이의 1.03 % · 1.38 % · 10c 이산 복셀 층 nz_bed = 106 → 105 · 102 → 101 로 각 1층 감소 · 우리 산술).`
  - `README §6 항목 2`: `점마다 쓴 복셀 격자 (nx · ny · nz_bed) · 창 · phi_se_voxel · 16 위상 행 · 수렴 수 (n_converged) · C1R 롤 검증(RUN_CPU_DECOMP 는 run_c1r=False 고정) 은 JSON 에 없다.`

#### `W1GDC-P2-03` (D5) — `sacct_w1g_decomp.txt` · JSON 의 실측 최대 메모리(`MaxRSS` / `ru_maxrss`), Slurm `Submit`/`Start`, 및 실행 환경 정보 미수록
- **위치**: `docs/data/suyoung_3d_wave1g_decomp_isect_20261214/sacct_w1g_decomp.txt`, `README.md` §1 · §6 항목 6; 대조 `preregistration_draft.md` §2-2 L114.
- **근거**: `[원자료 대조]` (`sacct_w1g_decomp.txt`, `post_stage1_decomp_isect/decomp_*.json`).
- **기대값 vs 실제값**: 사전등록 §2-2 L114 는 `12c` 작업의 실제 최대 RSS 를 `[실측 전 · 미확인]` 으로 두고 `ru_maxrss` 기록을 요구했으나, `decomp_*.json` 은 실행 전 `ram_preflight` 만 담고 `ru_maxrss` 를 기록하지 않으며, `sacct_w1g_decomp.txt` 도 `JobID · JobName · State · ExitCode · Elapsed` 5열뿐이라 `MaxRSS`, `Submit`, `Start`, `End`, 및 실행 Python/NumPy 판이 남지 않았다(11.0–12.6 h CPU 분해 잡의 실제 최대 RSS = `[미확인]`).
- **고칠 문장 제안** (`README.md` §6 항목 6 보강):
  > `6. 메모리 · 실행 환경: JSON 의 ram_preflight 는 맨 앞 한 번(12c_compacted · 필요 32 GiB · 가용 약 63.96 GiB) 뿐이고 프로세스 실측 최대 RSS (ru_maxrss) 가 남지 않는다. sacct_w1g_decomp.txt 도 MaxRSS · Submit · Start · End 열이 없고 Python/NumPy 판도 묶음에 없다 → 12c CPU 분해 실제 최대 RSS 및 정확한 제출(Submit) 시각 = [미확인].`

### 2-3. P3 (세부 표현 · 라벨 완결성 보완 — 3건, 비차단)

1. **`W1GDC-P3-01` (D2 — `README §3-3 L103` 상대차 분모 표기)**: `T_10_10 ↔ G0/G2` 상대차 `0.632 %` / `0.195 %` 는 Stage 1 값(`G0`/`G2`)을 분모로 쓴 값이다(`0.6321%` / `0.1949%`). Wave 1G 등록 `rel_tau2_geom16` 정의(`max(A, B)` 분모)로는 `0.628%` / `0.195%` 이므로 `(G0 기준 0.632 %)` · `(G2 기준 0.195 %)` 로 분모를 괄호 병기하면 더 정확하다 `[직접 재현]`.
2. **`W1GDC-P3-02` (D3 — `README §5 L122` 인용어 `'결과 전'` 경계 및 커밋 시각 구분)**: `README §5` 본문은 `"창 값을 본 뒤 · 분해 숫자가 생기기 전에 정해졌다"` 로 정직하게 구분했으나, `92fd1c6d8` 인용구 `"결과 보기 전에 정한 이탈"` 뒤에 `(여기서 '결과'는 분해 숫자; Stage 1 및 거부 창 값은 이미 확인함)` 을 덧붙이고, `94898c0de` 의 `author 20:30:53 / committer 21:05:55 KST` 구분과 `END − Elapsed = Start` (`Submit` 미수록) 를 병기하면 완벽하다 `[직접 재현 · 원자료 대조]`.
3. **`W1GDC-P3-03` (D4 · D5 — `z_alignment_tested: false` 표지 누락)**: `preregistration_draft.md` L4 고정 범위 라벨 중 `z_alignment_tested: false` 가 `README.md` L3 머리 표지와 §6 항목 3 누락 JSON 칸 목록에서 빠졌다(16-오프셋 분해도 `(x, y)` 위상만 이동). 두 자리에 `z_alignment_tested: false` 를 함께 넣을 것을 권고한다 `[원자료 대조]`.

---

## 3. 질문 `D1–D7` 항목별 답변

- **`D1` (JSON 독립 재계산 · 공통 창 · README 표/인용 대조)** `[직접 재현]`: **통과 (P1 0)**. 두 시드 12개 증분·상호작용 칸이 `points.T_*.tau2_geom16` 에서 Python `float64` **0 ULP 비트 일치** 및 정확 `Fraction` 차 `0.0` 으로 재현됐다. 상호작용 대체식(`delta_vox_given_pts12 − delta_vox_given_pts10`)도 비트 일치, 주/반대 경로 합 − total = `0.0`, 십진 문자열 산술 최대 차 = `5e-16 (s101)` / `6e-16 (s202)` (`README §3-3` `"최대 6e-16"` 일치). `common_window_box == [max(zf), min(zt)]` (2/2), `README` §3-1·§3-2 표 수치 및 §5 거부 사유 원문 인용 전량 바이트 일치.
- **`D2` (Stage 1 · Wave 1F 대조 산술)** `[직접 재현]`: **통과 (P1 0 · P2-02 · P3-01)**. `T_12_12` 는 Stage 1 `G1`/`G3` 의 `tau2_geom16` (`5.100015176888602` / `3.9024093171446834`) 및 16위상 `sigma_se_rel_fv` 평균(`0.0616705` / `0.0841235625`)과 비트 일치. `T_10_10 ↔ G0/G2` 차(`0.03532284405854291` = `G0` 기준 `0.632%` / `0.008674578825250912` = `G2` 기준 `0.195%`), `total ↔ G1−G0 / G3−G2` (`-0.48809239492063394` / `-0.5493106691361573`), 위끝 차(`0.005461170260873116` = `54.6× tol` = `0.1092 µm` = `1.03%`; `0.007032401603241367` = `70.3× tol` = `0.1406 µm` = `1.38%`) 전량 정확. `10c` 창 절단은 `nz_bed` 1층 감소(`106→105`, `102→101`)를 유발(`P2-02`), 상대차 분모 표기 보강(`P3-01`).
- **`D3` (`intersect` 이탈 기록 · `sbatch` diff · 시각 순서 · `'결과 전'` 정직성)** `[직접 재현 · 원자료 대조]`: **통과 (P1 0 · P3-02)**. 등록 §3-3 은 위끝 불일치 시 공통 창 규칙을 미정했고 도구 기본 `require_match` (`tol=1e-4`)가 두 시드를 `rc=2` 거부했다. 두 `decomp.sbatch` 는 13·14행 `--common-window-mode intersect` 추가(`+62 B`)만 다르다. `END − Elapsed` 시작 시각(`408038/39` `16:49:07→16:49:16`, `408040/41` `16:51:25→12-15 05:27:08 / 03:51:17 KST`)과 리포 커밋(`92fd1c6d8` `19:07:26 KST` · `94898c0de` `committer 21:05:55 KST` · 반입 `cfbc98a3f`/`23782719b` `20:12:35 KST`)이 모두 첫 분해 숫자(`12-15 03:51:17`)보다 7–9시간 앞선다. `README §5` 는 `"창 값을 본 뒤 · 분해 숫자가 생기기 전에 정해졌다"` 고 정직하게 구분했고 git 시각 자기신고 한계도 명시했다(인용구 `'결과'` 범위 병기 권고 `P3-02`).
- **`D4` (보고 전용 초과 주장 여부)** `[직접 재현 · 원자료 대조]`: **통과 (P1 0 · P3-03)**. 새 판정, 문턱(`10%`) 대입, 격자 수렴, 기전 귀속, 시드·격자 쌍 일반화가 0건이다. §3-4 관찰(부호 및 `|total| < |증분|`)은 수치와 100% 맞고, Stage 1 `SCIENTIFIC_HOLD` 및 Stage 2/`14c`/`16c` 중지가 유지됐다(`z_alignment_tested: false` 표지 병기 권고 `P3-03`).
- **`D5` (`README §6` 완결성 및 간접 근거 사용의 정직성)** `[직접 재현 · 원자료 대조]`: **조건부 충족 (P1 0 · P2-01 · P2-02 · P2-03)**. §6 항목 1은 `T_12_12` 비트 일치 및 `window_box` 일치를 `"해시 대조는 아니다 ⇒ 입력 지문 대조 = [미확인]"` 으로 정직하게 선을 그었다(`G0` 위끝 전 자릿수 리포 부재도 `git grep` 으로 사실 확인). 다만 §6 에 빠진 세 한계 — ① 동결 도구 `RUN_CPU_DECOMP` 입력 순서/패킹 미검증·`fv_converged=False` 시 `rc=0`·초기 `ram_kwargs` 재사용(`P2-01`), ② `phi_se_voxel` · `C1R` 롤 미수록 및 `nz_bed −1층`(`P2-02`), ③ `sacct`/`JSON` 의 `MaxRSS`/`ru_maxrss` · `Submit` · Python/NumPy 환경 미수록(`P2-03`) — 를 보강할 것을 권고한다.
- **`D6` (등록 §3-3 및 도구 코드 vs `README §3-1` 정합)** `[직접 재현 · 원자료 대조]`: **통과 (P1 0 · P2-01 · P2-02)**. `scripts/suyoung_3d_wave1g.py` 의 `RUN_CPU_DECOMP` → `run_cpu_decomposition_from_npzs` → `run_tau2_geom16_from_npz_w1g` → `evaluate_w1g_cpu_decomposition` 은 주 경로 3점 + 보조 `T(10,12)`, 경로별 조건부 증분, 입자 파일 `p` 의 원래 `pvol_se_box`/`pvol_am_box`, 16개 `(x, y)` 위상, `state="load"`, `r_gb=0.0`, 비관통 시 `null` 규칙(`CE3` 직접 재현), `tau2_bulk_fv` 4dp 기하평균 및 `sigma_se_rel_fv` 6dp×16 산술평균을 그대로 구현한다. `README §3-1` 에 `pvol` 유지 및 `nz_bed`/`h_sub` 결정 규칙을 한 구절 보강하면 완벽하다(`P2-02`).
- **`D7` (15파일 해시·바이트·짝 일치·위생)** `[직접 재현]`: **통과 (P1 0)**. 15/15 파일 바이트(`12,676 B`)·SHA-256 완전 일치, 짝 파일 4/4 바이트 일치, 15파일+README 모두 LF(`CR=0, BOM=0`), 동결 위생 검사 `HYGIENE_OK` (위반 `0`), 개인 경로·서버 별칭·주소 0건.

---

## 4. 닫힌 항목 · 닫지 않은 항목 · 실행 명령 · 미열람 준수

- **닫힌 항목**: `D1` 12개 증분·상호작용·창·표/인용 전수 재현 · `D2` Stage 1/Wave 1F 대조 산술 · `D3` `intersect` 이탈 기록·`sbatch` diff·시각/커밋 순서 · `D4` 보고 전용 범위 준수 · `D6` 등록 §3-3 및 도구 코드 대조 · `D7` 15개 파일 해시·바이트·짝 일치·위생(`HYGIENE_OK`).
- **닫지 않은 항목 (범위 밖 / 외부 아카이브 / 알려진 한계)**: Stage 1 판정(`SCIENTIFIC_HOLD`) 및 `s202` 기계 HOLD(`d_phi`) 원인 · Stage 2/`14c`/`16c` · 입력 `.npz` 암호학적 해시 대조 및 `.npz` 로부터의 점값 재계산(`[외부 아카이브 · 미확인]`) · 원 `.tgz` 바이트/멤버 수정 시각 재검증(`[외부 아카이브 · 미확인]`) · `12c` CPU 분해 실제 최대 RSS (`[미확인]`) · `P2-01..03` / `P3-01..03` 원장 처분 및 `README` 문구 보강(본 세션/1저자 몫).
- **열지 않은 자료 (엄수)**: 이번 회차 타 리뷰어(Codex) 판정문, 지난 회차 Codex 판정문(자체 독립성 유지), `Rint σ` (`verdict_results.json`), `W_ad` 23 런 재확정 ③ 판정 지표, 트랙 B 12-07 54 런 결과값. 서버 접속 0건 · GPU/CPU 생산 런 0건 · 동결 자산 변경 0건 · GitHub push 0건.
- **실행한 명령**:
  1. `git fetch origin claude/stoic-knuth-NObVQ-backup` 및 `git checkout -b agy/review-w1g-decomp-1215 9547499124b9784ea83e40b064bccf3712f37700`
  2. `git show --stat befe8e714 f8de153dd 4da466256` 및 `git show 92fd1c6d8 -- docs/handoff_return_to_stoic_knuth_20261214.md`
  3. `python docs/reviews/agy_w1g_decomp_evidence_20261215/verify_w1g_decomp.py` (2회 연속 실행 `RUN1 == RUN2`, `3,003 B`, sha256 b9b3bf8c24b5ae319a249029d1e25934192ef3cb7443d2b310e22d65b7047b64 · `VERIFY_W1G_DECOMP_ALL_OK`)
