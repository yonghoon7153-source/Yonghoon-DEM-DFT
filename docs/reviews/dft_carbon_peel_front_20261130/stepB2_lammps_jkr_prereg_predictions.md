# Step B2 사전등록 — LAMMPS `pair_style granular` `jkr` 두 구 변위 제어 떼기 예측 및 허용폭 (런 전 선커밋 · 개발 자료)

- **지위**: **개발 자료 · 런 전 사전등록 (B2 실행 전 봉인)**. Step B0/B1(`LIGGGHTS-PUBLIC` 핀 `3d5c00f` `hertz + sjkr`)과 동일한 `(R*, E*, W, v, v/2)` 조합을 상류 **LAMMPS (`stable_30Sep2026_update1`, 상류 핀 `098ffdefa525`, `GRANULAR` · `RIGID` · `MOLECULE` 패키지)** `pair_style granular` `jkr` (`GranSubModNormalJKR`)로 시험하기 전에 소스 판독 해석식과 허용폭을 고정한다.
- **참고 문서**: `docs/collab/claude_to_agy/20261130-1021_dft-carbon-peel-addendum-work.md` §2 · §5 (`Q7` 결정).

---

## 1. 컴파일된 LAMMPS `GranSubModNormalJKR` 소스 판독 결과 (`098ffdefa525`)

런 전 정적 소스 판독(`src/GRANULAR/gran_sub_mod_normal.cpp`, `gran_sub_mod.cpp`, `gran_sub_mod_damping.cpp`)으로 다음 구현 규약을 확인했다:

1. **표면에너지 규약 ($\gamma = W/2$)**:
   - `pair_coeff i j jkr E damp nu gamma` 의 4번째 인자 `cohesion` (`:325`)은 단일 표면에너지 $\gamma$ 이며 점착일 $W = 2\gamma$ 이다 (`:429–431`: $F_{ne} = \frac{4}{3}E^*\frac{a^3}{R^*} - 2\pi a^2\sqrt{\frac{4\gamma E^*}{\pi a}}$, $F_{\text{pulloff}} = 3\pi\gamma R^* = 1.5\pi R^* W$).
2. **유효 탄성률 (`Emix = E*`)**:
   - `gran_sub_mod.cpp:87-92`: `mix_stiffnessE(E1, E2, nu1, nu2)` $= \left(\frac{1-\nu_1^2}{E_1} + \frac{1-\nu_2^2}{E_2}\right)^{-1} = E^*$ (LIGGGHTS `Yeff` 및 Step B0/B1 과 동일).
   - 명시적 이종 쌍 `pair_coeff 1 2 jkr E_in damp nu gamma` 에서는 `mixed_coefficients == 0` 이므로 `:329` 에서 `mix_stiffnessE(E_in, E_in, nu, nu)` $= E_{\text{in}}/(2(1-\nu^2))$ 가 적용된다. 따라서 목표 $E^*$ 를 정확히 주려면 $E_{\text{in}} = 2(1-\nu^2)E^*$ 를 입력한다.
3. **음의 겹침($\delta < 0$) 인장 목 및 이탈점 규약 (핵심 확인 사항)**:
   - `touch()` (`:357-375`): 접촉 전(`gm->touch == false`)에는 기하 접촉($r < r_i + r_j$, 즉 $\delta > 0$)에서만 접촉이 켜진다. 한 번 접촉한 뒤(`gm->touch == true`)에는 중심거리가 $r < r_i + r_j + \delta_{\text{pulloff}}$ 인 동안 $\delta < 0$ 에서도 접촉이 유지된다.
   - `pulloff_distance` (`:45, :367, :388`):
     $$\delta_{\text{pulloff,LAMMPS}} = \left(\frac{3\pi^2}{16}\right)^{1/3}\left(\frac{R^*\gamma^2}{E^{*2}}\right)^{1/3} = \left(\frac{3\pi^2}{64}\right)^{1/3}\left(\frac{R^* W^2}{E^{*2}}\right)^{1/3} \approx 0.77341693\,\left(\frac{R^* W^2}{E^{*2}}\right)^{1/3}$$
   - **중요**: 이 거리는 고정 변위(displacement-controlled) JKR 이탈점 $|\delta(a_c)| = \left(\frac{27\pi^2}{64}\right)^{1/3}\left(\frac{R^* W^2}{E^{*2}}\right)^{1/3} \approx 1.60877205\,(R^* W^2 / E^{*2})^{1/3}$ ($a_c = a_0 / 36^{1/3}$, 힘 $-(5/6)\pi R^* W$) 가 **아니라**, **힘 제어(force-controlled) 최대 인장력 지점** $|\delta(a_F)|$ ($a_F = a_0 / 4^{1/3}$, 힘 $-1.5\pi R^* W$, $|\delta(a_F)|/|\delta(a_c)| = 0.480750$) 이다. 즉, LAMMPS `jkr` 은 최대 인장력 $-1.5\pi R^* W$ 에 도달하는 순간 접촉을 끊는다(`doc/src/pair_granular.rst` 와 일치).
4. **감쇠 호환성**:
   - `gran_sub_mod_damping.cpp:128`: `damping tsuji` 및 `damping coeff_restitution` 은 `allow_cohesion = 0` 이라 `jkr` 과 조합 불가. `jkr` 에는 `damping none` 또는 `damping viscoelastic` (`F_nd = -eta_n0 * m_eff * a * v_n`, 기본) 등을 사용한다.

---

## 2. 정량 예측 및 합격 허용폭 (런 전 고정)

무하중 평형 접촉 반지름 $a_0 = \left(\frac{9\pi W R^{*2}}{2 E^*}\right)^{1/3}$, 무하중 평형 겹침 $\delta(a_0) = \frac{a_0^2}{R^*} - \sqrt{\frac{2\pi W a_0}{E^*}} \approx 1.94888854\,(R^* W^2 / E^{*2})^{1/3}$ 에서 일정 속도 $v$ 로 변위 제어 인장할 때의 해석 적분은 다음과 같다:

- **고정 변위 JKR 떼는 일** ($a_0 \to a_c$, 덧붙임 쪽지 §2 정의):
  $$W_{\text{sep,JKR,fg}} = \int_{a_c}^{a_0} (-F(a))\frac{\mathrm{d}\delta}{\mathrm{d}a}\,\mathrm{d}a = 11.69458594\,\frac{W^{5/3} R^{*4/3}}{E^{*2/3}}$$
- **힘 제어 절단 JKR 떼는 일** ($a_0 \to a_F$, LAMMPS `pulloff_distance` 절단):
  $$W_{\text{sep,JKR,fc}} = \int_{a_F}^{a_0} (-F(a))\frac{\mathrm{d}\delta}{\mathrm{d}a}\,\mathrm{d}a = 8.10499194\,\frac{W^{5/3} R^{*4/3}}{E^{*2/3}} = \mathbf{0.693055}\,W_{\text{sep,JKR,fg}}$$

| ID | 예측 항목 | 정량 예측값 | 합격 허용폭 |
|---|---|---|---|
| **P1** | 최대 인장력 $F_{\text{pull,LAMMPS}} / (1.5\pi R^* W)$ (`damping none` 전 12건, `30 nm, E=2 GPa` 연질 나노입자 포함) | **`1.0000`** (`sjkr` 처럼 유한 겹침 `Acont` 저하 없음) | `±0.2%` (`[0.998, 1.002]`) |
| **P2a** | $\delta < 0$ 인장 목 유지 및 이탈 거리 $|\delta_{\text{detach}}| / \delta_{\text{pulloff,LAMMPS}}$ | **`1.0000`** ($= 0.480750\,|\delta(a_c)|$) | `±0.5%` (또는 1스텝 `v·dt` 이내) |
| **P2b** | 이탈 직전 인장력 $F_{\text{detach}} / (1.5\pi R^* W)$ 및 이탈 직후 힘 | 직전 **`1.0000`** (고정 변위 끝점 `5/9 = 0.5556` 이 아님), 직후 **`0.0 N`** | 직전 `±0.2%`, 직후 정확히 `0` |
| **P2c** | 접촉 이력(hysteresis): 사전 접촉 없이 $\delta = -0.5\,\delta_{\text{pulloff,LAMMPS}}$ 배치 시 힘 | **`0.0 N`** (접촉 미형성) | 정확히 `0` |
| **P3a** | 떼는 일 대 힘 제어 JKR ($W_{\text{sep,LAMMPS}} / W_{\text{sep,JKR,fc}}$) | **`1.0000`** | `±0.5%` (`[0.995, 1.005]`) |
| **P3b** | 떼는 일 대 덧붙임 §2 고정 변위 JKR ($W_{\text{sep,LAMMPS}} / W_{\text{sep,JKR,fg}}$) | **`0.6931`** (`0.693055`, 크기·강성·$W$ 무관 상수) | `±0.5%` (`[0.6896, 0.6965]`) |
| **P4a** | 초기 누름 깊이 독립성 (`2δ(a_0)`, `5δ(a_0)`) 및 무감쇠 `v/2` 속도 독립성 | `eq_unloaded` 기준과 힘·일·이탈거리 동일 | `±0.2%` |
| **P4b** | 유한 점탄성 감쇠(`damping viscoelastic`) 에서 `v → v/2 → v/10` | 무감쇠 대비 힘·일 초과분이 $v$ 에 선형 비례(절반 · 1/10) | 선형비 `±5%` |

---

## 3. 시험 행렬 (총 20건 · Step B1 과 동일 `(R*, E*, W)` 포함)

1. **`B2_1` 기본 쌍 · 크기 · $W$ (8건, `E = 20 GPa, ν = 0.30`, `damping none`, `eq_unloaded`)**:
   - `C–C` `0.03, 0.1, 0.3, 1.0 µm` (`W = 0.332` DFT 2체) + `0.1 µm` (`W = 0.370` Wang 2015 실험)
   - `Ag–C` `0.03/0.10 µm` · `0.10/0.30 µm` (`W = 0.493` 흑연 3층) + `0.03/0.10 µm` (`W = 0.449` 그래핀 — **「끝점 검사 미통과 · k 미검증」** 라벨)
2. **`B2_2` 강성 연화 `E = 2 GPa` (4건, `damping none`, `eq_unloaded`)**:
   - `C–C` `0.03, 0.1, 1.0 µm` (`W = 0.332`), `Ag–C` `0.03/0.10 µm` (`W = 0.493`) — `sjkr` 의 `-15.4%` 저하와 직접 대조.
3. **`B2_3` 초기 누름 · 이력 검증 (4건, `C–C 0.1 µm, E = 20 GPa, W = 0.332`)**:
   - `compressed_2deq`, `compressed_5deq`, `start_0p1deq_then_pull` (작은 양의 겹침에서 출발해 $\delta < 0$ 목 진입), `no_prior_touch_neg0p5dpull` (사전 접촉 없는 $\delta < 0$ 배치).
4. **`B2_4` 속도 절반 및 유한 감쇠 (4건, `C–C 0.1 µm, E = 20 GPa, W = 0.332`)**:
   - `damping none` `v/2`, 및 `damping viscoelastic` ($\eta_{n0}$ 를 이탈 직전 감쇠력이 $F_{\text{pull}}$ 의 약 `1%` 가 되도록 설정) `v`, `v/2`, `v/10`.

- **공통 제약**: 작은 상자 본 계산 미실행 · $W$ 보정 금지 · `0.449` 행 **「끝점 검사 미통과 · k 미검증」** 라벨 유지 · `W_sep_dem`, `W_sep_jkr` (고정 변위 §2 기준 및 힘 제어 기준 병기), `W_sep_ratio`, `start_state` CSV 열 포함.
