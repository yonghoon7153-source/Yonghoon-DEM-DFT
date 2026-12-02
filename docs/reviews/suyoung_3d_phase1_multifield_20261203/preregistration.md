# 수영 3D MPM · Phase 1 사전등록서 (`3D K=8 다중장 일방향·쿨롱 접촉 F00/F25 vs 단일장 S 대조 + 높이/해상도 수렴`)

- **작성일**: 2026-12-03 · **브랜치**: `agy/suyoung-1130` · **고정 라벨**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · **Phase 1 결과 0건 (실행 전 잠금)**
- **선행 근거**:
  - Phase 0 + 0B 실측 완료 보고서: `docs/reviews/suyoung_3d_phase0_gpu_crosscheck_20261202/results.md` (`K_safe = 8`, `15.23M` 입자 `2.44 GB`, `33.5M` 입자 `3.72 GB`, `51.6M` 입자 `5.54 GB`, `U8_3D_UNIT_PASS`, 실하중 300 MPa `U4` 무인장 확인)
  - 2D 선행 발견: `docs/reviews/suyoung_planA_step2_3b_rigid_se_20261202/results.md` (2D 단일장 `S` 의 다중장 `F` 대비 `+27–57%` 응력 과대예측 → 3D에서 `S` vs `F00` / `F25` 정량 비교 필수)
  - 2D 다중장 접촉 기준 구현: `scripts/suyoung_multicontact_dev.py` (질량 기울기 법선 + 일방향 비점착 + 쿨롱 마찰 + 정확 운동량 보존)
- **자원 배분 준수**: 공용 `rtx3090-3` 3장 임시 개방 창(DFT 양해: `--time` 2–3일 이내, 필요 시 2장 반환)에서 **독립 1-GPU 잡 3건 × `--time 10:00:00`** (예상 2–4시간 완료 후 즉시 반환, 총 `~8–12 GPU·h`)으로 한정한다.
- **불변 경계**: `scripts/mpm3d_compaction.py` 및 2D 원천 7종 파일은 **단 1바이트도 수정 금지**.

---

## 1. 3D `K`-색 다중장 일방향 + 등방 쿨롱 접촉 연산자 (수식 잠금)

### 1-1. 격자 질량 기울기 및 3D 접촉 법선 (Bardenhagen 2001 / Nairn 2013 · 2D `suyoung_multicontact_dev.py` 의 3D 확장)
각 구 입자는 그래프 색칠(`color_spheres_k`, `cutoff_extra = 0.5 µm` = `4 dx` 스텐실 여유, `25×25×15` · `25×25×30` 양쪽 상자 모두 필요 색 `8색 ≤ K = 8`, 초기 색 충돌 `0` 강제 검증)로 서로 인접한 구끼리 다른 속도장 색 `f ∈ {0, …, K−1}` 을 배정받는다. P2G 단계에서 각 노드 `I = (i, j, k)` 와 색 `f` 에 대해 질량 `m_f`, 운동량 `p_f`, 그리고 **노드 좌표 기준 2차 B-스플라인 질량 기울기**를 동시에 누적한다:
$$\nabla_{x_I} m_{f,I} = \sum_{p \in f} m_p \nabla_{x_I} w_{Ip}, \qquad \frac{\partial w(s)}{\partial x_I} = \begin{cases} +(1.5 - f_x)/\Delta x & (i_{\text{off}}=0)\\ +2(f_x - 1.0)/\Delta x & (i_{\text{off}}=1)\\ -(f_x - 0.5)/\Delta x & (i_{\text{off}}=2) \end{cases}$$
*(부호 검증: 입자가 노드 오른쪽에 있을 때 `+x` 방향 기울기가 양수이므로 $\nabla_{x_I} m_f$ 는 입자 내부를 향한다.)*

동일 노드 `I` 에서 두 활성 색장 `a < b` (`m_a > m_cut`, `m_b > m_cut`, `m_cut = 1e-12`)가 공존할 때, `a → b` 단위 접촉 법선은:
$$\mathbf{d}_{ab} = \frac{\nabla m_b}{m_b} - \frac{\nabla m_a}{m_a}, \qquad \mathbf{n}_{ab} = \frac{\mathbf{d}_{ab}}{\|\mathbf{d}_{ab}\|} \quad (\|\mathbf{d}_{ab}\| \ge 10^{-12})$$

### 1-2. 3D 일방향 비점착 + 등방 쿨롱 원뿔 접촉 (쌍별 가우스-자이델 투영, 무레지스터-스필 GPU 구현)
한 노드에서 활성 색 수 `n_act ≥ 2` 일 때, 격자 운동량 정규화(`v_f = p_f / m_f`) 직후 및 상·하판 일방향 경계조건 직전에 모든 활성 쌍 `(a < b)` 에 대해 쌍별 일방향·쿨롱 투영을 수행한다 (`n_act == 2` 일 때 `1`회 정확 닫힌해; `n_act ≥ 3` 일 때 `max_sweeps = 8` 회 순차 가우스-자이델 스윕):
1. 상대속도 $\mathbf{v}_{\text{rel}} = \mathbf{v}_a - \mathbf{v}_b$, 접근속도 $v_n = \mathbf{v}_{\text{rel}} \cdot \mathbf{n}_{ab}$.
2. **일방향 비점착 조건**: $v_n \le 0$ (분리 또는 평행)이면 충격량 `0` (인공 점착 불가).
3. $v_n > 0$ 일 때 환산 질량 $m^*_{ab} = m_a m_b / (m_a + m_b)$, 법선 충격량 $J_n = m^*_{ab} v_n > 0$.
4. **3D 등방 쿨롱 원뿔 투영** ($\mu \ge 0$): 접선 미끄럼 $\mathbf{v}_t = \mathbf{v}_{\text{rel}} - v_n \mathbf{n}_{ab}$ 에 대해
   $$J_t = \min\!\big(m^*_{ab}\|\mathbf{v}_t\|,\; \mu J_n\big), \qquad \mathbf{J} = J_n \mathbf{n}_{ab} + J_t \frac{\mathbf{v}_t}{\|\mathbf{v}_t\|}$$
5. **대칭 충격량 적용**:
   $$\mathbf{v}_a \leftarrow \mathbf{v}_a - \frac{\mathbf{J}}{m_a}, \qquad \mathbf{v}_b \leftarrow \mathbf{v}_b + \frac{\mathbf{J}}{m_b}$$
- **보존 법칙 및 안정성 증명**: 매 쌍 투영마다 선운동량 $\sum_f m_f \mathbf{v}_f$ 가 기계 정밀도로 정확히 보존되며, 상대운동에너지 변화 $\Delta KE = -\tfrac{1}{2} m^*_{ab}\big(v_n^2 + (1-(1-\alpha)^2)\|\mathbf{v}_t\|^2\big) \le 0$ ($\alpha \in [0, 1]$) 이 무조건 성립하여 수치 에너지 주입(발산)이 원천 불가하다.
- **2체 vs 3+체 진단 투명성**: 모든 실행 JSON에 `contact_nodes_2_at_target` (정확 닫힌해 2체 노드 수)와 `contact_nodes_3p_at_target` (3체 이상 다중접촉 노드 수 및 비율)를 별도 기록한다. 만약 `3+`체 비율이 유의미하면 Phase 2에서 2D `suyoung_multicontact_dev.py` 식 누적 다체 LCP 해법과 교차 검증한다.

### 1-3. Phase 0B 공학 개선 2건 고정 반영
1. **프레임 평균 `wallP` 공식 판독**: `max_p_top_frame_gpa` (20-서브스텝 프레임 평균)와 `max_p_top_substep_gpa` (단일 서브스텝 격자면 통과 스파이크)를 분리 기록.
2. **자동 완전 분리 탈압 (`auto_detach`)**: 탈압 중 `p_top_frame ≤ 1e-4 GPa` 가 **20프레임 연속** 달성된 뒤 `500` 스텝 추가 상승하여 종료(`S-soft` · `S-real` 모두 `p_top = 0.000 GPa` 완전 분리 보장, 상한 `max_unload_steps = 16,000`).

---

## 2. Phase 1 실행 매트릭스 (3-GPU 병렬 · `--time 10:00:00`)

| GPU 슬롯 | `case_id` | 재료 (`E, ν, σ_y`) | 상자 (µm) · 격자 | 접촉 모델 (`K, μ`) | 목적 |
|---|---|---|---|---|---|
| **GPU 1** | `U9_3D_CONTACT_GPU` | 단위시험 | — | `K=8` CUDA 커널 | 3D 다중장 접촉(접근·분리 비점착·쿨롱·운동량보존) GPU 실증 |
| **GPU 1** | `P1_S_REAL_15_8C_K1` | `S-real` (`22.06, 0.36, 0.30`) | `25×25×15` · `8c` | 단일장 `K=1` | `S-real` 단일장 완전 탈압 기준선 |
| **GPU 1** | `P1_F00_REAL_15_8C_K8` | `S-real` (`22.06, 0.36, 0.30`) | `25×25×15` · `8c` | **다중장 `K=8, μ=0.00`** | **핵심 대조**: 3D 단일장 vs 무마찰 다중장 (`S` vs `F00`) |
| **GPU 1** | `P1_F25_REAL_15_8C_K8` | `S-real` (`22.06, 0.36, 0.30`) | `25×25×15` · `8c` | **다중장 `K=8, μ=0.25`** | 3D 입자간 마찰 민감도 (`F00` vs `F25`) |
| **GPU 2** | `P1_S_SOFT_15_8C_K1` | `S-soft` (`1.53, 0.49, 0.30`) | `25×25×15` · `8c` | 단일장 `K=1` | `S-soft` 완전 분리 탈압 기준선 (Phase 0B 잔류접촉 해소) |
| **GPU 2** | `P1_F00_SOFT_15_8C_K8` | `S-soft` (`1.53, 0.49, 0.30`) | `25×25×15` · `8c` | **다중장 `K=8, μ=0.00`** | `S-soft` 단일장 vs 다중장 대조 (`S-soft` vs `S-real` 교차 비교) |
| **GPU 2** | `P1_F25_SOFT_15_8C_K8` | `S-soft` (`1.53, 0.49, 0.30`) | `25×25×15` · `8c` | **다중장 `K=8, μ=0.25`** | `S-soft` 마찰 민감도 |
| **GPU 3** | `P1_S_REAL_30_8C_K1` | `S-real` (`22.06, 0.36, 0.30`) | **`25×25×30`** · `8c` | 단일장 `K=1` | 축소 판정 상자 높이 수렴 (`15 → 30 µm`) |
| **GPU 3** | `P1_F00_REAL_30_8C_K8` | `S-real` (`22.06, 0.36, 0.30`) | **`25×25×30`** · `8c` | **다중장 `K=8, μ=0.00`** | 축소 판정 상자 `30 µm` 다중장 확인 |
| **GPU 3** | `P1_S_REAL_15_12C_K1` | `S-real` (`22.06, 0.36, 0.30`) | `25×25×15` · **`12c`** | 단일장 `K=1` | 격자 해상도 수렴 (`8c → 12c`, `51.6M` 입자) |

---

## 3. 사전등록 예측 및 반증·게이트 기준 (실행 전 잠금)

1. **게이트 G1 (단위시험·보존·무충돌 색칠)**: 로컬 순수 NumPy 단위시험(`14/14`), 초기 그래프 색칠 무충돌(`color_collision_free_init = true`, `colors_used ≤ K`), 및 GPU `U9_3D_CONTACT_GPU` (노드 단위 + 2구 3D P2G 법선 실증) 전수 PASS (선운동량 보존 오차 `≤ 1e-6`, 분리 시 충격량 `0.0`, 쿨롱 원뿔 `||J_t|| ≤ μ J_n`).
2. **게이트 G2 (실하중·완전 탈압·U4)**: 전 9개 본런 모두 `reached_target = true` (`P_top ≥ 0.30 GPa`), `detached = true` (`p_top_unload_end ≤ 1e-4 GPa`), `u4_neg_top_steps = 0`, `nonfinite_count = 0`, `V/c_P ≤ 0.01`, `V/c_S ≤ 0.04`.
3. **물리 예측 P1 (3D 단일장 과대강성 검증)**: 동일 `300 MPa` 에서 다중장 `F00 (μ=0)` 는 단일장 `K=1` 의 인공 격자 고착(sticking)을 제거하므로 더 낮은 공극률(더 큰 입자 재배열·압밀)을 보일 것으로 예측한다 (`por(F00) < por(S)`). 반대로 `por(F00) ≥ por(S)` 이면 3D 재배열 억제 또는 접촉 법선 결함으로 반증 처리한다.
4. **물리 예측 P2 (마찰 단조성)**: `por(F00, μ=0) ≤ por(F25, μ=0.25)` (입자간 마찰 증가 → 재배열 저항 증가 → 동일 300 MPa에서 공극률 증가).
5. **물리 예측 P3 (높이·해상도 경계)**: `15 → 30 µm` 및 `8c → 12c` 의 공극률 차이를 편향 없이 기록하며, 차이가 `> 3 %p` 이면 유한 크기·해상도 미수렴을 정직하게 플래그한다.
6. **지위 경계**: Codex 독립 리뷰 전까지는 모든 Phase 1 산출을 `DEVELOPMENT_DATA_ONLY / PRE_CODEX_PHASE1` 로 표기하며, Codex 독립 GO 없이 `three_dimensional_go` 또는 논문 본문 인용을 금지한다.
