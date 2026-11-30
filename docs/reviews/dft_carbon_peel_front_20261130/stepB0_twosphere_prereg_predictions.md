# Step B0 — 두 구 떼기 (`sjkr` ↔ JKR) 결과 전 예측 및 허용폭 등록 (런 전 고정 · 결과 0건)

- **지위**: 개발 자료 · **결과 전 사전등록 (B1 실행 전 커밋)**. 이 문서의 예측식·허용폭은 B1 시뮬레이션 결과를 본 뒤 수정하지 않는다.
- **대상**: LIGGGHTS-PUBLIC (`3d5c00f`, `cohesion sjkr` + `model hertz` 및 `model hooke/hysteresis`) 로컬 직렬 빌드(`lmp_serial`) 두 구 변위 제어 떼기 시험.

---

## 1. 해석식 기준 (결과 전 정리)

유효 반경 $R^* = \frac{r_1 r_2}{r_1 + r_2}$, 유효 탄성률 $E^* = \left(\frac{1-\nu_1^2}{E_1} + \frac{1-\nu_2^2}{E_2}\right)^{-1}$, 면적당 점착일 $W$ (`J/m²`, 고정 입력) 에서:

### 1-1. Hertz + `sjkr` (소겹침 근사 $A_{\text{cont}} \approx 2\pi R^*\delta$ · Claude 산술 · 확인 전 표지 유지)

| 양 | 식 | 비고 |
|---|---|---|
| 무하중 평형 겹침 ($F=0$) | $\delta_{\text{eq}} = \left(\dfrac{3\pi\sqrt{R^*}\,\text{CED}}{2E^*}\right)^2$ | `scripts/make_mixer_deck.py` `overlap_for_ced` 와 동일 |
| 최대 인장 겹침 | $\delta^* = \left(\dfrac{\pi\sqrt{R^*}\,\text{CED}}{E^*}\right)^2 = \dfrac{4}{9}\delta_{\text{eq}}$ | 믹서 R-4 `4/9` 와 동일 |
| 떼는 힘 (최대 인장력) | $F_{\text{pull}} = \dfrac{2}{3}\dfrac{\pi^3 R^{*2}\text{CED}^3}{E^{*2}}$ | 탄성·무감쇠 극한에서 출발 겹침 $\delta_0 \ge \delta^*$ 이면 $\delta_0$ 무관 |
| 평형 인력 / 떼는 힘 | $27/4 = 6.75$ | 믹서 R-4 `6.75` 배와 동일 |
| 떼는 힘 맞춤 점착 에너지 밀도 (`force_matched`) | $\text{CED}_{\text{JKR}} = \left(\dfrac{9 W E^{*2}}{4\pi^2 R^*}\right)^{1/3}$ | $F_{\text{pull}} = \frac{3}{2}\pi R^* W$ 기준 |
| 접촉 하나 떼는 일 ($\delta_{\text{eq}} \to 0$) | $W_{\text{sep,sjkr}} = \displaystyle\int_0^{\delta_{\text{eq}}} \left(\text{CED}\cdot 2\pi R^*\delta - \frac{4}{3}E^*\sqrt{R^*}\delta^{3/2}\right)d\delta = \frac{1}{5}\pi R^*\text{CED}\,\delta_{\text{eq}}^2 = \frac{81}{80}\frac{\pi^5 R^{*3}\text{CED}^5}{E^{*4}}$ | 주 정의: 무하중 평형($F=0$) → 끊김($\delta=0$) 인장 구간 넓이 |

### 1-2. 변위 제어 JKR 떼는 일 및 `sjkr` ↔ JKR 동시 불일치 비 (Claude 산술 · 확인 전 / agy 수치 적분 사전 검산 일치)

- 변위 제어 JKR (무하중 평형 접촉반경 $a_0 = \left(\frac{9\pi W R^{*2}}{2 E^*}\right)^{1/3}$ 에서 변위 제어 이탈점 $d\delta/da = 0$, $a_c = \left(\frac{\pi W R^{*2}}{8 E^*}\right)^{1/3}$, $F_c = -\frac{5}{6}\pi R^* W$ 까지의 인장력–변위 적분):
  $$W_{\text{sep,JKR}} = \int_{a_c}^{a_0} (-F_{\text{JKR}}(a))\frac{d\delta_{\text{JKR}}}{da}\,da \approx 11.694586 \left(\frac{W^5 R^{*4}}{E^{*2}}\right)^{1/3}$$
- **`force_matched` ($\text{CED} = \text{CED}_{\text{JKR}}$, $F_{\text{pull}} = 1.5\pi R^* W$)**:
  $$\frac{W_{\text{sep,sjkr}}}{W_{\text{sep,JKR}}} = 2.254053 \approx 2.2541 \quad (\text{크기 } R^*, \text{ 강성 } E^*, \text{ } W \text{ 무관})$$
- **`work_matched` ($\text{CED}_W = \text{CED}_{\text{JKR}}\cdot 2.254053^{-1/5}$, $W_{\text{sep,sjkr}} = W_{\text{sep,JKR}}$)**:
  $$\frac{F_{\text{pull}}}{1.5\pi R^* W} = 2.254053^{-3/5} = 0.614075 \approx 0.6141 \quad (\text{크기 } R^*, \text{ 강성 } E^*, \text{ } W \text{ 무관})$$
- **유한 겹침 교정 (`cohesion_model_sjkr.h:98` 정밀 교차원 면적)**: 실제 LIGGGHTS 코드는 $2\pi R^*\delta$ 대신 정확한 교차원 면적 $A_{\text{cont}}(r) = -\frac{\pi}{4}\frac{(r-r_1-r_2)(r+r_1-r_2)(r-r_1+r_2)(r+r_1+r_2)}{r^2} = 2\pi R^*\delta - O(\delta^2)$ 를 쓰므로, 강성 $E$ 를 낮춰 $\delta_{\text{eq}}/R^*$ 가 커질수록 소겹침 근사보다 $O(\delta_{\text{eq}}/R^*)$ 만큼 낮아진다. 따라서 B1 에서는 소겹침 해석식과 정밀 $A_{\text{cont}}(r)$ 수치 적분을 둘 다 대조한다.

---

## 2. B1 실험 행렬 (런 전 고정)

- **기하·구동**: 구 1 중심 $(0, 0, 0)$ 고정, 구 2 중심 $(0, 0, r_1 + r_2 - \delta_0)$ 에서 출발해 `+z` 방향으로 일정 속도 $v$ (`fix move linear 0 0 v`) 로 변위 제어 분리, 매 스텝 구 2 의 법선 인장력 $F_t = -f_{z,2}$ 및 겹침 $\delta = r_1 + r_2 - z_2$ 기록 (`δ > 0` 구간 사다리꼴 적분으로 $W_{\text{sep,dem}}$ 산출).
- **쌍·반지름 (자리 표시 · 요청자 답 전)**:
  - 동일 구 (`C–C`): $r_1 = r_2 \in \{0.03, 0.10, 0.30, 1.00\}\ \mu\text{m}$ ($R^* = 0.015, 0.050, 0.150, 0.500\ \mu\text{m}$)
  - 이종 크기 쌍 (`Ag–C` 꼴): $(r_1, r_2) = (0.03, 0.10)\ \mu\text{m}$ ($R^* = 0.023077\ \mu\text{m}$), $(0.10, 0.30)\ \mu\text{m}$ ($R^* = 0.075\ \mu\text{m}$)
- **$W$ 시나리오 (고정 입력)**: `0.332` (DFT C–C 2체), `0.37` (실험 C–C), `0.493` (Ag–C 흑연 3층 기본), 및 민감도 `0.449 J/m²` (**라벨: 「끝점 검사 미통과 · k 미검증」**).
- **강성 $E$ 두 수준 ($\nu = 0.30$)**: 실제 급 `E = 20 GPa` ($E^* = 10.989\ \text{GPa}$) · 낮춘 값 `E = 2 GPa` ($E^* = 1.0989\ \text{GPa}$).
- **법선 모델**:
  1. `hertz` (저감쇠 준정적 `e = 0.9999` 기준 + 유한 감쇠 `e = 0.5` 속도 대조 $v$ vs $v/2$)
  2. `hooke/hysteresis` (`kn2k2Max = 5`, `kn2kc = 0`, `phiF = 0.05` + `cohesion sjkr`, 압축 이력 의존성 검증)
- **출발 상태 (`start_state`)**:
  - `eq_unloaded`: $\delta_0 = \delta_{\text{eq}}$ (무하중 평형 $F=0$ — 주 정의)
  - `compressed_0p5dstar` ($\delta_0 = 0.5\delta^* < \delta^*$), `compressed_2dstar` ($\delta_0 = 2.0\delta^*$), `compressed_5dstar` ($\delta_0 = 5.0\delta^*$) — 별도 행으로 분리 기록.
- **매핑 모드**: `force_matched` ($\text{CED}_{\text{JKR}}$) 및 `work_matched` ($\text{CED}_W$).
- **속도 대조**: 준정적 기본 속도 $v = \delta_{\text{eq}} / (2000\cdot\Delta t)$ (또는 최소 2,000 스텝) 및 절반 속도 $v/2$ 비교.

---

## 3. 결과 전 예측 및 합격 허용폭 (런 전 고정)

| # | 예측 항목 | 조건 | 기대값 | 사전 고정 허용폭 |
|---|---|---|---|---|
| **P1-F** | `hertz + sjkr` 최대 인장력 | `force_matched`, `eq_unloaded` · `compressed_2dstar` · `compressed_5dstar`, 저감쇠 `v/2` | $F_{\text{pull,dem}} / F_{\text{exact,Acont}} = 1.000$ (소겹침 $\delta_{\text{eq}}/R^* < 0.01$ 에서 $F_{\text{pull,dem}} / (1.5\pi R^* W) = 1.000$) | 정밀 $A_{\text{cont}}$ 대비 **`±0.5%`** (소겹침 식 대비 `±1.5%`, $\delta_{\text{eq}}/R^* \ge 0.01$ 은 유한 겹침 교정량과 `±0.5%`) |
| **P1-H** | `hertz + sjkr` 누름 독립성 및 $\delta_0 < \delta^*$ 절단 | 동일 $(R^*, E^*, W)$ 에서 `eq_unloaded` · `2δ*` · `5δ*` vs `0.5δ*` | `eq_unloaded`·`2δ*`·`5δ*` 의 $F_{\text{pull}}$ 일치; `0.5δ*` 는 $F_t(0.5\delta^*) < F_{\text{pull}}$ 로 감소 | `eq_unloaded`/`2δ*`/`5δ*` 간 편차 **`≤ 0.5%`**; `0.5δ*` 는 해석 $F_t(0.5\delta^*)$ 대비 **`±1.0%`** |
| **P1-W** | `force_matched` 떼는 일 비 (`W_sep_ratio`) | `hertz + sjkr`, `force_matched`, **`eq_unloaded`** | $W_{\text{sep,dem}} / W_{\text{sep,JKR}} = \mathbf{2.2541}$ (소겹침 극한) | 소겹침 ($\delta_{\text{eq}}/R^* < 0.01$) 에서 **`2.2541 ± 0.035`** (`±1.5%`); 정밀 $A_{\text{cont}}$ 적분 대비 **`±0.5%`** |
| **P2-W** | `work_matched` 떼는 일·떼는 힘 비 | `hertz + sjkr`, `work_matched`, **`eq_unloaded`** | $W_{\text{sep,dem}} / W_{\text{sep,JKR}} = \mathbf{1.000}$, $F_{\text{pull,dem}} / (1.5\pi R^* W) = \mathbf{0.6141}$ | `W_sep_ratio` **`1.000 ± 0.015`**, `F_ratio_jkr` **`0.6141 ± 0.010`** (정밀 $A_{\text{cont}}$ 대비 `±0.5%`) |
| **P3-V** | 속도 절반 준정적 확인 (`v` vs `v/2`) | `hertz + sjkr`, `e = 0.5` 및 `e = 0.9999` | $v$ 와 $v/2$ 의 $F_{\text{pull}}$·$W_{\text{sep,dem}}$ 일치 | 저감쇠 **`≤ 0.2%`**, 유한 감쇠(`e = 0.5`) **`≤ 1.0%`** (초과 시 더 느린 속도 추가 확인) |
| **P4-Hys** | `hooke/hysteresis + sjkr` 누름 의존성 | `eq_unloaded` vs `compressed_2dstar` vs `compressed_5dstar` | 제하 강성 $k_2(\delta_{\max}) > k_n$ 이므로 잔류 소성 겹침 $\delta_p > 0$ 에서 법선 반력이 0이 되어 인장력이 `δ_max` 증가에 따라 단조 증가하며 탄성 $F_{\text{pull}}$ 식과 불일치 | `compressed_5dstar` 가 `eq_unloaded` 대비 $F_{\text{pull}}$ 및 $W_{\text{sep,dem}}$ 모두 **`+10% 이상 증가`** (부호·비일치 확인) |

- **출력 CSV 고정 칸**: `case_id, R1_m, R2_m, Rstar_m, Estar_Pa, W_Jm2, W_label, CED_Jm3, normal_model, mapping_mode, start_state, precomp_overlap_m, velocity_mps, F_pull_dem_N, delta_at_Fpull_m, F_pull_analytic_N, F_pull_exact_Acont_N, F_jkr_1p5piRW_N, F_ratio_jkr, W_sep_dem_J, W_sep_exact_Acont_J, W_sep_jkr_J, W_sep_ratio`.
