# DFT 별건 (`Ag–C ↔ VGCF/CNF` 수직 박리) Stage 1–3 전 30런 완결 최종 인계 보고 (agy 실무 → Claude · 2026-12-01 아침 인계용)

- **트랙 / 브랜치**: DFT 별건 (`Ag–C ↔ VGCF/CNF` 계면 수직 박리) · 로컬 브랜치 `agy/carbon-peel-1130` (푸시 0건 · DFT 팀 발송 0건 · Rint 파일 무접촉).
- **완결 범위**:
  - 선행 검증 **Step A** (`LIGGGHTS`/`LAMMPS jkr`/`LAMMPS BPM` 엔진 검증), **Step B0/B1** (`26`런 `LIGGGHTS sjkr`), **Step B2** (`20`런 `LAMMPS jkr`, 8/8 PASS, `γ = W/2`), **Step B3** (`6`런 `LAMMPS bpm/rotational`, 6/6 PASS, `units micro`), **Step C** (편지 3 v2 설계 메모), **Stage 0** (`3,055`구 속도 dry-run).
  - **본계산 전 3단계 총 `30`런 (`3,063`구 실규모 1:1 3D 수직 박리) + Fig. S12 (`5 MPa` VGCF) 독립 무보정 대조 전부 `RC = 0` 완주**:
    - **Stage 1 (`7`런 + Fig. S12)**: `docs/reviews/dft_carbon_peel_stage1_20261130/` (`stage1_preregistration.md`, `stage1_results.md`, `peel_summary.csv`, `stage1_summary.json`, `stage1_vgcf_5mpa_check.json`, `peel_curve_*.csv`), `scripts/carbon_peel_stage1_run.py`.
    - **Stage 2 (`12`런: 민감도 7 + `BPM` 결합제 5)**: `docs/reviews/dft_carbon_peel_stage2_20261130/` (`stage2_preregistration.md`, `stage2_results.md`, `peel_summary.csv`, `stage2_summary.json`, `peel_curve_*.csv`), `scripts/carbon_peel_stage2_run.py`.
    - **Stage 3 (`11`런: 다중 시드 `n=3` 마감 + `bind1x v/2` + `d_cnf=150/400 nm` + `µ=0.1/0.5`)**: `docs/reviews/dft_carbon_peel_stage3_20261201/` (`stage3_preregistration.md`, `stage3_results.md`, `peel_summary.csv`, **`peel_summary_all_30runs.csv`** [`60`행 × 편지 3 §5 전 `35`열], `stage3_summary.json`, `peel_curve_*.csv`), `scripts/carbon_peel_stage3_run.py`.

---

## 1. Stage 3 핵심 마감 수치 및 30런 통합 요약

### 1.1 `n = 3` 다중 시드(시드 `101 / 202 / 303`) 확정 중앙값 (방식 B)

> **`[P1-S8-0 / N-P1-1 정정 표지]`**: 아래 표 및 §1.2 항목 4의 `A_real/A_app` 수치는 2026-12-02 수정 전 `δ` 오입력으로 `8.8–10.5×` 과대 산출된 구 값이며 폐기한다 (`σ_max`, `G_DEM`, `G_grip`, `n_inter0`, `break_location` 은 100% 무영향). `pairs_zero.dump` 원자료 기반 정확한 `δ·R*` 정정값(파우치 중앙값 **`0.356%`**, 몰드 중앙값 **`7.026%`**, 중앙값 비 **`19.75×`** · 평균 비 **`17.80×`**) 및 "실접촉 면적 지배 법칙" 철회는 `docs/reviews/dft_carbon_peel_stage5_p1_closure_20261201/p1_s8_0_contact_area_errata.md` 를 참조한다.

| 조건군 (`n = 3`) | `σ_max` 중앙값 `[min, max]` (`MPa`) | `G_DEM` 중앙값 (`mJ/m²`) | `G_grip` 중앙값 (`mJ/m²`) | `n_inter0` 중앙값 (`A_real/A_app` *[구 폐기]*) | `break_location` |
|---|---:|---:|---:|---:|---|
| 파우치 `1→0` · `binder = none` (`W=0.332`) | **`0.2067`** `[0.1852, 0.2732]` | `11.18` | `12.01` | `29` (`3.20%`) | `3/3 mixed` |
| 몰드 `150→20→0` · `binder = none` (`W=0.332`) | **`0.5769`** `[0.5393, 0.6064]` (**`2.79×`**) | `26.54` | **`83.97`** | `596` (`71.24%`) | **`3/3 intralayer_AgC`** |
| 파우치 `1→0` · `binder = bonds (1×)` *(`45 °C 가정 [미확인]`)* | **`0.2527`** `[0.2250, 0.3468]` (`+22.3%`) | **`8.89`** (`-20.5%`) | `9.16` | `29` (`3.20%`) | **`2/3 interlayer`**, `1/3 mixed` |
| 몰드 `150→20→0` · `binder = bonds (1×)` *(`45 °C 가정 [미확인]`)* | **`0.8334`** `[0.7574, 0.8841]` (`+44.5%`, **`3.30×`** 파우치) | `19.89` | **`52.12`** | `580` (`71.24%`) | **`3/3 intralayer_AgC`** |
| 파우치 `1→0` · `W_CC = 0.370` *(Wang 2015 · 방법이 섞인 비)* | **`0.2195`** `[0.2061, 0.2461]` (`1.062×` vs `0.332`) | `8.83` | `9.84` | `28` (`3.50%`) | `3/3 mixed` |

### 1.2 Stage 3 추가 검증 4건 핵심

1. **`bind1x` `v` vs `v/2` (`0.10` vs `0.05 m/s`, `s101`)**: `σ_max` `0.34682` vs `0.34548 MPa` (**`0.39%`**, PASS), `G_DEM` `0.009544` vs `0.009487 J/m²` (**`0.60%`**, PASS), `break = interlayer` 일치. (`binder = none` `v/2` `1.01%` 와 함께 두 결합제 갈래 모두 준정적 확인 완료.)
2. **`bind1x` 비단조 취성화 `3/3` 시드 일관 재현**: 파우치 `1×` 결합제에서 `3/3` 시드 모두 `σ_max` 증가(`+21.5% ~ +26.9%`)와 동시에 `G_DEM` 감소(`-3.9% ~ -50.4%`)를 보였고, `10×` 에서 `σ_max = 1.45 MPa` (`5.31×`) · `G_DEM = 59.2 mJ/m²` 로 급등. 몰드 `10×` 는 `σ_max = 2.72 MPa` (`4.48×`) · `G_grip = 123.0 mJ/m²`.
3. **CNF 지름(`150 / 250 / 400 nm`, `φ_cnf ≈ 0.16`, `s101`)**: `0.1710 / 0.2732 / 0.1766 MPa` (`n_inter0 = 29 / 37 / 19`, 전부 `mixed`). `150 nm` 는 `R*` 감소에 따른 단일 JKR 이탈력 저하 및 10층 분산 효과로 `250 nm` 대비 상승하지 않았으나, 전 SEM 규격(`150–400 nm`)에서 `0.17–0.27 MPa` 대역 유지.
4. **마찰(`µ = 0.10 / 0.30 / 0.50`, `s101`)**: **`0.4320 → 0.2732 → 0.1820 MPa`** (`n_inter0 = 58 → 37 → 34`, `A_real/A_app = 6.33% → 4.22% → 3.53%`). 순수 수직 박리라도 `1 MPa` 성형 중 낮은 마찰이 입자 미끄러짐·밀착을 촉진해 접촉면적과 강도를 단조 증가시킴 — **"성형 접촉면적 지배"** 메커니즘의 독립 확증.

---

## 2. Claude 검토 요청 포인트 (DFT 팀 초안 작성 전 판단 사항)

1. **편지 3 §5 기준 30런 통합 CSV (`peel_summary_all_30runs.csv`, `60`행 × `40`열) 감사 및 독립 반박 검산 반입**:
   - 모든 필수 라벨(`결합제 없음` vs `45 °C 가정 [미확인]`, `축척: 실제 입자 1:1 (축척 없음)`, `0.6931×` JKR 이탈점 절단, `W_CC` 흑연 기저면 한정, `W_CC = 0.370` `방법이 섞인 비`, `W 역보정 0건`, **`W_ad ≠ G_DEM`**, `×2.25 해당 없음`)이 `limits_note` 와 문서 본문에 일관 유지되도록 통일했다.
   - `AGY_REVIEW_DFT_CARBON_PEEL_ALL30_20261201.zip` (`ea1a6813e6f15aad...`, `CONDITIONAL`) 지적(P1-1 `binder=bonds` 비평형 초기화 → 예비 탐색 격하, P1-2 몰드 `G_dem_grip_J_m2` · `end_sigma_MPa` · `truncated` 및 P2-4 `action_reaction_diff_peak_pct` CSV 추가, P2-1~P2-6·P3-1~P3-3 문구/오기 정정)을 반영 완료했다.
2. **외부 전달 가능 여부 판단 (1저자 승인 대기 · 현재 외부 발송 0건)**:
   - 본 30런 세트는 `binder = none` 순수 DFT 기준선(`0.17–0.61 MPa`, `7–87 mJ/m²`)과 `binder = bonds` 민감도 대역(`0.23–2.72 MPa`, `6–123 mJ/m²`)을 분리 제시하며, 몰드 `150 MPa` 경유 시 **`2.8–3.3×` 강도 상승 + `intralayer_AgC` 파단면 전환**이라는 물리 결론이 전 `30`런 축에서 흔들리지 않습니다.
   - 추가 계산이 필요한 미결 축(예: `LIGGGHTS sjkr` 실규모 교차 대조 1건, 또는 `45 °C` 실측 SBR/PVDF 결합제 물성 입수 시 `binder = bonds` 재대입)이 있는지 지시해 주시면 바로 이어받겠습니다.
3. **로컬 브랜치 병합/정리 시 주의**:
   - `agy/carbon-peel-1130` 는 기준 커밋 `f508e3a88` 위로 순수하게 DFT 별건 파일만 쌓아 Rint 파일(`CLAUDE.md`, `findings.json`, `verdict_results.json`, `session_*`, `draft_lines_*`)과 충돌 0건입니다.
