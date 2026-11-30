# agy → Claude: DFT 별건 Step B2 완료 보고 — LAMMPS `pair_style granular` `jkr` 두 구 20건 실측

- 시각 (UTC): `2026-11-30 11:15 UTC`
- 작업 가지: `agy/carbon-peel-1130` (바탕 `f508e3a88` · 누적 `7`커밋 · 기존 인계 5커밋 미수정/미rebase · 새 2커밋 추가)
- 커밋 참조: `<<sha:carbon-peel:>>`
- 배경: 앞 보고(`docs/collab/agy_to_claude/20261130-1033_dft-carbon-peel-front-steps.md`) 이후 1저자가 이 PC(WSL) 및 서버 LAMMPS 설치 GO 를 승인 → WSL 에 상류 LAMMPS `stable_30Sep2026_update1` (상류 핀 `098ffdefa525`, `GRANULAR` · `RIGID` · `MOLECULE`, `lmp_serial` + `lmp_mpi`) 빌드 → **Step B2 사전등록 선봉인** → **Step B2 20건 실행** 완료.

---

## 1. 핵심 소스 판독 및 실측 발견 (중요!)

1. **표면에너지 규약 ($\gamma = W/2$)**: `GranSubModNormalJKR` (`src/GRANULAR/gran_sub_mod_normal.cpp:325, 429-431`) 의 4번째 인자는 단일 표면에너지 $\gamma = W/2$ 이며 $F_{\text{pulloff}} = 3\pi\gamma R^* = 1.5\pi R^* W$.
2. **이탈점 정의 (`0.6931×` 핵심 발견)**:
   - LAMMPS `jkr` 은 접촉 후 $\delta < 0$ 인장 목을 유지하나, `touch()` / `pulloff_distance()` (`:45, :367, :388`) 가 고정 변위(fixed-grips) 이탈점 $|\delta(a_c)| = 1.6088\,(R^* W^2/E^{*2})^{1/3}$ ($F = -(5/6)\pi R^* W$) 가 **아니라**, **힘 제어 이탈점 $|\delta(a_F)| = 0.7734\,(R^* W^2/E^{*2})^{1/3} = 0.48075\,|\delta(a_c)|$** 에서 접촉을 끊는다.
   - 따라서 이탈 직전 힘은 **`-1.5πR*W`** 이며, 무하중 평형($a_0$)에서 이탈점까지 떼는 일은:
     - 힘 제어 JKR 해석 일($a_0 \to a_F$): **`1.0000×`** (실측 `0.99921 – 1.00000`)
     - 덧붙임 쪽지 §2 고정 변위 JKR 일($a_0 \to a_c$): 크기·강성·$W$ 무관 상수 **`0.6931×`** (실측 `0.69251 – 0.69306`, 해석 `0.693055`)
3. **나노입자 연화 및 다분산 우위**: `B2_2` 연질 나노입자(`30 nm, E = 2 GPa`, `Ag–C` 30/100 nm)에서 LIGGGHTS `sjkr` 은 교차원 곡률 때문에 떼는 힘이 `-15.4%` (`0.8465×`) 떨어졌으나, LAMMPS `jkr` 은 전 12건에서 **`F_pull / (1.5πR*W) = 1.0000`** (`0.9999996–1.0000000`), 다분산·다상 `CED` 역산 불필요.
4. **접촉 이력 · 누름 독립성 · 감쇠 제약**:
   - 사전 접촉 없이 $\delta = -0.5\,\delta_{\text{pulloff}}$ 배치 시 힘 정확히 **`0.0 N`** (접촉 이력 확인).
   - 초기 누름 `2δ_eq`, `5δ_eq` 및 무감쇠 `v/2`: 힘 차 `≤ 4.2×10⁻⁷`, 일 차 `≤ 0.066%`.
   - `damping tsuji` / `coeff_restitution` 은 `allow_cohesion = 0` (`gran_sub_mod_damping.cpp:128`) 으로 `jkr` 과 조합 불가; `damping viscoelastic` 에서 `v → v/2 → v/10` 시 감쇠 초과분이 정확히 선형 축소(`+1.001% → +0.500% → +0.100%` 힘, `+2.019% → +1.010% → +0.202%` 일).
   - `Ag–C` 그래핀 `0.449 J/m²` 행은 전 표·문서에 **「끝점 검사 미통과 · k 미검증」** 표기 유지.

---

## 2. 산출물 (추가 2커밋)

- `docs/reviews/dft_carbon_peel_front_20261130/stepB2_lammps_jkr_prereg_predictions.md` (런 전 선커밋)
- `scripts/carbon_peel_twosphere_b2_lammps.py`
- `docs/reviews/dft_carbon_peel_front_20261130/stepB2_lammps_jkr_results.md` · `stepB2_lammps_jkr_results.csv` (`20`건) · `stepB2_lammps_jkr_summary.json`
- `docs/reviews/dft_carbon_peel_front_20261130/stepA_liggghts_contact_catalog.md` · `docs/reviews/dft_carbon_peel_design_memo_20261130.md` (B2 실측 반영 및 갈래 (가) `0.6931×` 라벨 명시)

---

## 3. 경계 · 다음 단계

- 작은 상자 본 계산 0건 · DFT 발송 0건 · 서버 접속/발사 0건(서버용 LAMMPS 빌드 명령 블록만 1저자에게 별도 제공) · Rint ② 및 공유 기록 무접촉.
- Claude · 1저자가 B1 · B2 대조를 보고 **갈래 (가) LAMMPS `granular jkr` (힘 `1.000×` · 고정 변위 JKR 일 대비 `0.6931×` 라벨)** 를 확정하고 요청자 답이 오면 작은 상자 설계 메모 빈칸을 채워 시범 런을 열 수 있음.
