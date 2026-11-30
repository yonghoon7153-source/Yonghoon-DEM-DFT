# Step A — LIGGGHTS-PUBLIC (`3d5c00f`) 접촉 · 점착 법칙 목록 및 `sjkr` 식 검증 (읽기 전용 · 결과 0건)

- **소스 기준**: 공개 `CFDEMproject/LIGGGHTS-PUBLIC` 핀 `3d5c00f` (`docs/data/liggghts_add_pair_pin.json` 동일 핀 · 작업 트리 변경 0).
- **범위**: 읽기 전용 정적 소스 판독 및 이 PC(Windows + WSL)의 상류 LAMMPS 설치 여부 읽기 전용 확인. 원격 서버에는 접속·확인하지 않았으며, 필요 시 1저자가 서버에서 실행할 확인 명령 1줄을 §4에 둔다.

---

## 1. 접촉 · 점착 · 벽 · 결합 · 강체 법칙 전체 목록 (`3d5c00f`)

| 분류 | 모델 / 스타일 | 있음 · 없음 | 소스 파일:줄 (`LIGGGHTS-PUBLIC` `src/`) | 비고 |
|---|---|---|---|---|
| **법선 (`normal`)** | `hertz` | 있음 | `normal_model_hertz.h:45` | $F_n = \frac{4}{3}E^*\sqrt{R^*}\delta^{3/2} - \gamma_n v_n$ (`:234, :253-255`), `limitForce` 선택(`:258`) |
| 법선 | `hertz/stiffness` | 있음 | `normal_model_hertz_stiffness.h:45` | 직접 강성 입력 Hertz |
| 법선 | `hooke` | 있음 | `normal_model_hooke.h:45` | 선형 스프링–감쇠기 |
| 법선 | `hooke/stiffness` | 있음 | `normal_model_hooke_stiffness.h:45` | 직접 강성 입력 Hooke |
| 법선 | `hooke/hysteresis` | 있음 | `normal_model_hooke_hysteresis.h:45` | 이력(소성) 법선 + 선형 인장 분지 `-kc*deltan` (`:164, :179`); 누른 최대 겹침 `deltaMax` 의존(`:147-186`) |
| 법선 | `luding` | 있음 | `normal_model_luding.h:40` | Luding 이력 법선 + 내장 인장 분지 (`pullOffForce` 등록 `:88`) |
| 법선 | `edinburgh` / `edinburgh/stiffness` | 있음 | `normal_model_edinburgh.h:41`, `normal_model_edinburgh_stiffness.h:40` | EEPA 비선형 이력 법선 + 내장 접착 (`pullOffForce` 등록 `:107`/`:102`) |
| 법선 | `thornton_ning` | 있음 | `normal_model_thornton_ning.h:40` | Thornton–Ning (1998) 탄소성 JKR 계통 법선 (`fc = 1.5*pi*R**gamma_s` `:240`, `-(8/9)fc` `:268`, `-(5/9)fc` `:276`); 단 `surfacesIntersect` (`δ > 0`) 에서만 작동(`:409-422` `surfacesClose` 는 이력 0 초기화) |
| **접선 (`tangential`)** | `history` | 있음 | `tangential_model_history.h:45` | 전단 이력 + 쿨롱 절단 `Ft_friction = xmu * fabs(sidata.Fn)` (`:175`) |
| 접선 | `no_history` | 있음 | `tangential_model_no_history.h:45` | 전단 이력 없음 |
| 접선 | `tan_luding` | 있음 | `tangential_model_luding_tn.h:41` | Luding 접선 |
| **점착 (`cohesion`)** | `sjkr` | 있음 | `cohesion_model_sjkr.h:45` | 교차원 면적 × `cohesionEnergyDensity` (`:94-99`, §2 상세) |
| 점착 | `sjkr2` | 있음 | `cohesion_model_sjkr2.h:45` | `Acont = 2π(2R*)δ = 4πR*δ` (`:98`) — `sjkr` 소겹침 면적의 정확히 **2배** (혼용 금지) |
| 점착 | `easo/capillary/viscous` | 있음 | `cohesion_model_easo_capillary_viscous.h:42` | 액교 모세관 점착 (건식 탄소 박리 대상 아님) |
| 점착 | `washino/capillary/viscous` | 있음 | `cohesion_model_washino_capillary_viscous.h:42` | 액교 모세관 점착 (건식 탄소 박리 대상 아님) |
| **구름 저항 (`rolling`)** | `cdt` · `epsd` · `epsd2` · `epsd3` · `luding` | 있음 | `rolling_model_{cdt:47, epsd:48, epsd2:49, epsd3:48, luding:40}.h` | 5종 모두 등록 (`style_rolling_model.h`) |
| **표면 (`surface`)** | `default` · `multicontact` · `superquadric` | 있음 | `surface_model_{default:45, multicontact:41, superquadric:42}.h` | 기본 구 + 다중접촉 + 슈퍼쿼드릭 (원통 전용 법칙 없음) |
| **벽 (`wall` / `mesh`)** | `fix wall/gran` · `fix mesh/surface` (`planar`) | 있음 | `fix_wall_gran.h:47`, `fix_mesh_surface.h:47-48`, `fix_wall_gran_base.h:181-200` | 평면·원통 primitive 벽 및 삼각 메시 벽 모두 동일 `ContactModels` 호출 |
| **결합 (`bond`)** | `bond_harmonic` · `bond_hybrid` | 분자용만 있음 (**입자 파단 결합 `bond/gran` 없음**) | `style_bond.h:1-2`, `bond_harmonic.h:48`, `bond_hybrid.h:48` | LAMMPS 일반 분자 조화 결합만 존재; 입자 DEM 파단 결합(`bond/gran`)은 이 공개판에 없음 |
| **여러 구 강체** | `fix multisphere` (`nointegration`, `concave`) · `multisphere/break` · `fix rigid` | 있음 | `fix_multisphere.h:44-46`, `fix_multisphere_break.h:44`, `fix_rigid.h:53` | VGCF 다구 강체 사슬 구성 가능 |
| **독립 JKR / DMT (`cohesion`)** | `cohesion jkr` / `cohesion dmt` | **없음** | `style_cohesion_model.h` (`grep` 0건) | 독립 `cohesion` 플러그인으로 JKR·DMT 없음 (`δ < 0` 목(neck) 인장 미지원). JKR 식을 쓰는 것은 법선 모델 `thornton_ning` 뿐이며 이 역시 `δ > 0` 한정 |
| **별도 엔진: LAMMPS `pair_style granular` (`jkr`)** | `pair_style granular` + `pair_coeff * * jkr E damp nu gamma ...` (`GRANULAR` 패키지) | **이 PC(WSL) 설치 · 검증 완료** (`stable_30Sep2026_update1`, 상류 핀 `098ffdefa525` · 서버 설치 스크립트 제공) | 상류 문서 `doc/src/pair_granular.rst` · 컴파일 소스 `src/GRANULAR/gran_sub_mod_normal.cpp:45, 308-441` (`GranSubModNormalJKR`), `gran_sub_mod.cpp:87-92`, `gran_sub_mod_damping.cpp:128` | `gamma = W/2` (`F_pulloff = 3πγR* = 1.5πR*W`), `Emix = E*`, $\delta < 0$ 인장 목 및 접촉 이력(`touch()`) 지원. 단 이탈 거리는 힘 제어 이탈점 $\delta_{\text{pulloff}} = (3\pi^2/16)^{1/3}(R^*\gamma^2/E^{*2})^{1/3} = 0.48075\,|\delta(a_c)|$ (`F_detach = -1.5πR*W`) 이라 고정 변위 JKR 일 대비 `0.6931×` (힘 제어 JKR 일 대비 `1.000×`, Step B2 20건 실측 완료). `damping tsuji`/`coeff_restitution` 는 `allow_cohesion = 0` 으로 조합 불가(`viscoelastic` 등 사용) |
| **별도 엔진: LAMMPS `BPM` 패키지 (끊어지는 결합)** | `bond_style bpm/rotational` · `bpm/spring` · `bpm/spring/plastic` + `atom_style bpm/sphere` + `fix nve/bpm/sphere` (`BPM` 패키지) | **이 PC(WSL) 빌드 활성화 · Step B3 6/6 PASS 완료** (`MOLECULE BPM GRANULAR RIGID` · 서버는 `conda-forge` 설치 경로) | 상류 문서 `doc/src/Howto_bpm.rst` · 상류 소스 `src/BPM/bond_bpm_rotational.cpp:37, 330, 859`, `bond_bpm_rotational.h:16`, `bond_bpm_spring.h:16`, `bond_bpm_spring_plastic.h:16`, `atom_vec_bpm_sphere.h:16`, `fix_nve_bpm_sphere.h:16`, `pair_bpm_spring.h:16` | 영구 파단 결합 + 법선·전단·굽힘·비틀림 전달 + `overlay/pair yes` 로 `granular jkr` 와 동시 중첩(`1.0000×` 실측, Step B3 6/6 PASS). **중요 발견**: `bond_bpm_rotational.cpp:37, 330` 의 `EPSILON = 1e-10` 때문에 `units si` 나노입자 전단(`|r_i×r_c| ~ 10⁻¹⁶`)이 0이 되는 함정이 있어 **반드시 `units micro` (`µm, pg, µs`) 를 사용**해야 함 |

---

## 2. `cohesion sjkr` 정확한 구현 식 및 동작 규약 (`src/cohesion_model_sjkr.h`)

### 2-1. 호출 시점 (언제 켜지는가)
- `src/pair_gran_base.h:356`:
  ```cpp
  if (rsq < radsum * radsum && cmodel.checkSurfaceIntersect(sidata)) {
  ```
  - 두 구의 중심거리 $r < r_i + r_j$, 즉 **겹침 $\delta = r_i + r_j - r > 0$ 일 때만** `surfacesIntersect`가 호출된다.
  - $\delta \le 0$ 이 되면 `surfacesClose` (`src/cohesion_model_sjkr.h:129-133`)가 `CONTACT_COHESION_MODEL` 플래그만 내리고 **어떠한 인력도 가하지 않는다** (진짜 JKR 의 $\delta < 0$ 인장 목 구간이 없다).

### 2-2. 접촉 면적 식 (구–구 · 구–벽)
- `src/cohesion_model_sjkr.h:94-98`:
  ```cpp
  if(sidata.is_wall)
    Acont = (ri*ri-r*r)*M_PI*sidata.area_ratio; //contact area sphere-wall
  else
    Acont = - M_PI/4 * ( (r-ri-rj)*(r+ri-rj)*(r-ri+rj)*(r+ri+rj) )/(r*r); //contact area of the two spheres
  ```
  - **구–구 ($r = r_i + r_j - \delta$, $R^* = \frac{r_i r_j}{r_i + r_j}$)**: 두 구의 정확한 교차원 면적이며, 작은 겹침($\delta \ll R^*$) 극한에서
    $$A_{\text{cont,pp}} = 2\pi R^*\delta + O(\delta^2)$$
    (동일 구 $r_i = r_j = R, R^* = R/2$ 일 때 정확히 $A_{\text{cont,pp}} = \pi R\delta - \frac{\pi}{4}\delta^2 = 2\pi R^*\delta - \frac{\pi}{4}\delta^2$).
  - **구–벽 (`fix_wall_gran_base.h:181, 185` 에서 $r = r_i - \delta$, 기본 `area_ratio = 1.0`)**:
    $$A_{\text{cont,pw}} = \pi(r_i^2 - r^2)\cdot\text{area\_ratio} = \pi\delta(2r_i - \delta)\cdot\text{area\_ratio} \approx 2\pi r_i\delta$$
    (단 `cohesion_model_sjkr.h:96` 과 `:106` 에서 `sidata.area_ratio` 가 **두 번** 곱해지는 구현 특성이 있으며, 단일 평면·메시 면적비 `1.0` 에서는 무영향이다).

### 2-3. 부호 · 힘 적용
- 법선 단위벡터 `sidata.en = (x_i - x_j) / r` (`src/pair_gran_base.h:279-281, 362-364, 399-401`): 입자 $j$ 에서 입자 $i$ 를 향한다.
- `src/cohesion_model_sjkr.h:99, 111-122`:
  ```cpp
  const double Fn_coh = -cohEnergyDens[sidata.itype][sidata.jtype]*Acont;
  ```
  - `Fn_coh < 0` 이므로 `i_forces.delta_F += Fn_coh * en` 은 입자 $i$ 를 $j$ 쪽으로 끌어당기는 **순수 인력(attraction)** 이다 (`j_forces.delta_F -= fx` 작용–반작용 보존).

### 2-4. 감쇠
- `cohesion_model_sjkr.h` 자체에는 **속도 의존 감쇠 항이 전혀 없다.**
- 법선 감쇠 `Fn_damping = -gamman * sidata.vn` 은 법선 모델(`normal_model_hertz.h:253`, `normal_model_hooke_hysteresis.h:188`)에서만 계산되며, 변위 제어 떼기 시 `vn > 0` (멀어지는 방향) 이면 `Fn_damping < 0` (인장 방향 추가 저항) 으로 작용해 **속도가 빠르면 겉보기 떼는 힘이 커질 수 있다** (`limitForce` 가 켜져 있지 않을 때). 따라서 준정적 확인(속도 $v$ 대 $v/2$ 비교)이 필수다.

### 2-5. 접선 모델과의 관계 및 실행 순서
- 호출 순서(`src/contact_models.h:230-237`): `surfaceModel` → `normalModel` → `cohesionModel` → `tangentialModel` → `rollingModel`.
- `cohesion_model_sjkr.h:72, 100`:
  ```cpp
  settings.registerOnOff("tangential_reduce",tangentialReduce_,false);
  ...
  if(tangentialReduce_) sidata.Fn += Fn_coh;
  ```
  - **기본값(`tangential_reduce off`)**: `sidata.Fn` 은 법선 모델 값 그대로 유지되고 점착력은 `delta_F` 에만 더해진다. 따라서 `tangential_model_history.h:175` 의 쿨롱 마찰 한계 `Ft_friction = xmu * fabs(sidata.Fn)` 에 점착력이 들어가지 않는다.
  - **`tangential_reduce on` 주의**: `Fn_coh < 0` 이 더해져 `sidata.Fn` 이 음수(순인장)로 내려가면 `fabs(sidata.Fn)` 때문에 인장 구간에서 마찰 한계가 다시 증가한다.

---

## 3. 유효 탄성률 `Yeff` (`E*`) 규약 확인 (`src/normal_model_hertz.h` · `src/global_properties.cpp`)

- `normal_model_hertz.h:234, 254`: $F_{n,\text{contact}} = \frac{4}{3} Y_{\text{eff}} \sqrt{R^*} \delta^{3/2}$.
- `global_properties.cpp:411` 의 $Y_{\text{eff}} = \left(\frac{1-\nu_i^2}{E_i} + \frac{1-\nu_j^2}{E_j}\right)^{-1} = E^*$ 는 `B0` 해석식 및 `scripts/make_mixer_deck.py` `overlap_for_ced` 의 $E^*$ 와 정의가 일치한다.

---

## 4. (선택) 원격 서버 설치판 핀 및 LAMMPS 설치 확인 명령 (1저자 실행용 · 본 작업에서 미접속)

```bash
set -euo pipefail
# (1) 원격 LIGGGHTS-PUBLIC 핀 대조
git -C ~/LIGGGHTS-PUBLIC rev-parse HEAD
sha256sum ~/LIGGGHTS-PUBLIC/src/cohesion_model_sjkr.h ~/LIGGGHTS-PUBLIC/src/normal_model_hertz.h ~/LIGGGHTS-PUBLIC/src/normal_model_hooke_hysteresis.h
# (2) 로컬(WSL) 또는 서버에 LAMMPS + GRANULAR / BPM 패키지 포함 여부 1줄 확인
tmp_h=$(mktemp); trap 'rm -f "$tmp_h"' EXIT; (command -v lmp_serial || echo ~/src/lammps/src/lmp_serial) | xargs -I{} sh -c '"{}" -h > "$1" 2>/dev/null || echo "LAMMPS_NOT_INSTALLED" > "$1"' _ "$tmp_h"; grep -A 4 "Installed packages" "$tmp_h" || cat "$tmp_h"; grep -iE "\bgranular\b|bpm/rotational|bpm/spring" "$tmp_h" || true
```
