# Step B3 실측 결과 — LAMMPS `BPM` (`bond_style bpm/rotational`) 2구 결합 파단 · `granular jkr` 중첩 6건 (개발 자료)

- **실행 바이너리**: 상류 LAMMPS `stable_30Sep2026_update1` (상류 핀 `098ffdefa525`, 패키지 `MOLECULE BPM GRANULAR RIGID`).
  - 바이너리 해시: `lmp_serial` SHA-256 `228499ff3f0e7efa6c12d0d0a7026bcd087cb0adb643d4549e89235969e6bb67`, `lmp_mpi` SHA-256 `f70c809ba7ef42d36bc886934633d87c6924ae0b4e5c83a60a209d15aba4466a`.
- **사전등록 선봉인**: `docs/reviews/dft_carbon_peel_front_20261130/stepB3_lammps_bpm_prereg_predictions.md`.
- **재현 스크립트 · 데이터**: `scripts/carbon_peel_twosphere_b3_bpm.py` · `stepB3_lammps_bpm_results.csv` (`6`건) · `stepB3_lammps_bpm_summary.json`.

---

## 1. 핵심 소스 발견 — 나노입자 `BPM` 에서는 반드시 `units micro` 사용

실행 과정의 1차 진단에서 상류 LAMMPS `src/BPM/bond_bpm_rotational.cpp:37, 330, 859` 에 고정 상수 `EPSILON = 1e-10` 이 들어 있음을 발견했다:
- `units si` (미터)에서 나노입자($R \sim 10^{-7}\ \text{m}$)가 `1 nm` 전단 변위할 때 `|r_i × r_c| ~ 10⁻¹⁶ m² << EPSILON = 1e-10` 이 되어 **전단력(`Fs_elastic_mag`)이 조용히 `0` 으로 건너뛰어지는 함정**이 있다.
- **`units micro` (`µm`, `pg`, `µs`, 힘 `nN = pg·µm/µs²`, 압력 `kPa = pg/(µm·µs²)`, 표면에너지 `1 J/m² = 10³ pg/µs²`)** 로 전환하면 `|r_i × r_c| ~ 10⁻⁴ >> 1e-10` (6자릿수 여유) 이 되어 상류 소스 수정 없이 전단·굽힘·인장·JKR 중첩이 모두 배정밀도로 정확히 작동한다.

---

## 2. 사전등록 예측 (`B3-1`–`B3-6`) 대조 판정 — 6/6 전항목 PASS (`units micro`)

| `case_id` | 시험 내용 | $F_{\max}$ 비 | $u_{\text{break}}$ 비 | $W_{\text{break}}$ 비 | 파단 후 / 재접근 검증 | 판정 |
|---|---|---:|---:|---:|---|---|
| `B3_1_tension_nosmooth` | 순수 인장 (`smooth no`) + 재접근 | `0.999000` | `0.999000` | `0.998001` | 파단 후 `0.0`, 재접근 `0.0` (영구 파단) | **PASS** |
| `B3_2_tension_smooth` | 순수 인장 (`smooth yes`, $w=1-B^4$) | **`1.000000`** (`F_max/f_rc=0.534992`) | `0.999000` | **`0.999991`** | 파단 후 `0.0` | **PASS** |
| `B3_3_shear_nosmooth` | 순수 전단 (`smooth no`, `units micro`) | `0.997517` | `0.997500` | `0.995015` | 파단 후 `0.0` (`SI` 함정 완전 해소) | **PASS** |
| `B3_4_combined_tension_shear` | 인장 + 전단 조합 ($B = f_r/f_{rc} + |f_s|/f_{sc}$) | `B = 1.001489` | `0.999000` | `f_r/f_rc = 0.49950` (`f_s/f_sc = 0.50199`) | 파단 후 `0.0` | **PASS** |
| `B3_5_jkr_bpm_overlay` | **`granular jkr` + `bpm/rotational overlay/pair yes`** | **`1.000000`** (파단 전 $F_{\text{JKR}}+F_{\text{bond}}$) | `0.999702` | **`1.000000`** (2차 당김 순수 JKR) | 파단 후 JKR **`1.000000`**, 2차 당김 결합 수 **`0`** | **PASS** |
| `B3_6_tension_v0p5` | 속도 절반 (`v/2`, 무감쇠 `smooth no`) | `0.999750` | `0.999750` | `0.999500` | `B3-1` 대비 차 `< 0.15%` (`1`스텝 격자) | **PASS** |

- **실무 결론**: `atom_style bpm/sphere` + `units micro` + `newton on off` + `special_bonds lj/coul 1.0 1.0 1.0` + `pair_style granular jkr` + `bond_style bpm/rotational overlay/pair yes` 조합이 Stage 1(`binder=none`, CNF 구 사슬) 및 Stage 2(`binder=bonds`, SBR/PVDF 영구 파단 결합제 다리) 모두에 완전히 작동함을 입증했다.
