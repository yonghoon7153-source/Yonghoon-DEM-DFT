# [AGY 독립 리뷰] RINT2-PV3-1129 — HOLD

- **판정**: **`HOLD`** (새 P1 3건: 문서 3 그림 파이프라인 설계 2건 [`PV3-P1-01`·`PV3-P1-02`] 미보완 시 구현 불가/거짓 실패, 문서 1 §3-3 기공률 산술 분모 오류 1건 [`PV3-P1-03`] 보고 수치 18.2% 왜곡; 문서 2 는 P1 없음 — P2 보완 조건부 GO)
- **요청**: `docs/reviews/agy_rint2_post_verdict_design_request_20261129.md`
- **리뷰 기준 커밋**: `5666c096b` (`claude/sdcp-dem-manuscript-si-pqwtv8` · 동결 가지 `claude/stoic-knuth-NObVQ = 49f60159a` · 봉인 가지 `claude/rint2-seal-20261118` 무변경)
- **대상 문서 (결과 0건 설계 셋)**:
  1. 문서 1: `docs/reviews/rint2_appendix_arms_manuscript_design_20261129.md`
  2. 문서 2: `docs/reviews/rint2_three_bed_ion_registration_20261129.md`
  3. 문서 3: `docs/reviews/rint2_current_density_figure_design_20261129.md`
- **강도**: 표준 반박 리뷰 (요청 범위 코드·원자료 전수 대조 + 손 계산 가능한 정확 유리수(`fractions.Fraction`) 합성 반례 구축)
- **범위 및 봉인 준수**: 봉인 `Rint σ`·`R_j`·`verdict_results.json` 미열람 · 외부 리뷰어 판정 문서 미열람 · 서버 미접속 · 잡 미발사 · 로컬 가지 `agy/review-rint2pv3-1130` 에만 커밋 (GitHub 미푸시)
- **증거 폴더**: `docs/reviews/agy_rint2_post_verdict_design_evidence_20261130/` (`verify_rint2_pv3_1129.py` · `verification_stdout.txt` · `verification_summary.json`)

> 증거 표지: `[직접 재현]` · `[원자료 대조]` · `[요청자 보고]` · `[추론]` · `[미확인]`

---

## 1. 핵심 요약 (판정 근거)

1. **문서 3 (`rint2_current_density_figure_design_20261129.md`) — `HOLD` (`PV3-P1-01`·`PV3-P1-02`)**:
   - `PV3-P1-01` `[원자료 대조]` `[직접 재현]`: §2-1 의 `solve_sigma_z(..., return_field=True)` 포착 설계와 §3(f) 합성 시험은 `cjunc` 활성화 시 **`scripts/carbon_junction.py:2334–2335` 에서 CG 시작 전 `ValueError` 로 즉시 거부**된다. 또한 §2-2 의 `dof -> 셀 = cond C 순서` 가정은 다중 섬유 교차 셀(`SBE off_sid3 ge2=91,279`, `DBE off_sid3 ge2=90,030`) 의 추가 멤버십 DOF 와 부유 DOF 가지치기 때문에 성립하지 않으며, `out['_cjunc']['sys']` (`scripts/step3_sigma.py:2421–2423`, `scripts/carbon_junction.py:2817–2818`) 는 `pos_dof`·`cells_lin`·`rep`·`kept`·`new` 를 내보내지 않아 `solve_sigma_z` 래핑만으로는 간선→3D 복셀 좌표를 복원할 수 없다.
   - `PV3-P1-02` `[원자료 대조]` `[직접 재현]`: §2-3 검사 2 (*"모든 z 단면의 간선 전류 합 = 판 전류 · 하나라도 실패면 그림 없음"*) 는 `p2-occupied-surface-first` 의 비평면 판 접촉(`k_first[i,j]`, `k_last[i,j]`) 때문에 판 접촉 대역 단면에서 **수학적으로 거짓**이다. 2열×4층 정확 유리수 반례에서 정확한 해임에도 `z = 0.5` 단면 전류가 `1/4 != I_bot = 7/12` (57.1% 차이) 로 fail-closed 거짓 실패를 일으키며, 다층 점프 `vv_junction` 간선(DBE `apart = 4,217`) 역시 부호 포함 다중 단면 계수가 필요하다.
2. **문서 1 (`rint2_appendix_arms_manuscript_design_20261129.md`) — `HOLD` (`PV3-P1-03`)**:
   - `PV3-P1-03` `[원자료 대조]` `[직접 재현]`: §2 의 S0 기하 숫자 11종은 원자료 JSON 과 바이트 수준으로 모두 일치한다. 그러나 §3-3 기공률 차 산술은 실제 침대 부피 `50.0² × 72.534 = 181,335.0 µm³` (`scripts/mpm3d_compaction.py:1948,1950,2028,3063,3261`, `scripts/cbd_contacts_per_am.py:25–26`) 대신 MPM 단위 상자 축척 `um_box_um = 54.3478` 을 제곱한 `214,242.5 µm³` 를 분모로 사용해 모든 보고 백분율이 **18.15% 과소**(`SDCP 1.019% → 1.204%`, `arm2 VGCF 0.021% → 0.025%`, `arm2−DBE 1.040%p → 1.229%p`, `SBE−DBE 0.417%p → 0.493%p`) 로 적혔고, 그 결과 존재하지 않는 `[미확인]` 잔차(`0.19 / 0.075 %p`) 가 생겼다(참 분모 적용 시 잔차 `0.0019 / -0.0006 %p` 로 해소). 문서 2 §2 도 이 §3-3 산술을 인용하므로 함께 정정해야 한다.
3. **문서 2 (`rint2_three_bed_ion_registration_20261129.md`) — 새 P1 없음 (P2 보완 조건부 GO)**:
   - 이온 `face_alpha` 면 수·면적·SBE vs DBE 셀 차이는 원자료 S0 JSON 과 모두 일치하며 `[원자료 대조]`, D13 `apply_ptfe_blocking` 제외와 앵커 `(가)` 권고도 코드·물리 규약과 부합한다. 다만 §7 단조 판정 띠를 *"수렴 잔차에서 정한 상대 오차"* 로 적은 점은 `step3_conv_cert.target_bracket` (`arm_band`) 과 불일치하며(잔차 대비 판 전류 오차 10⁶배 증폭 반례, `PV3-P2-01`), `face_alpha` 이온 채널의 누락 몫(`plate_rule = v0-not-applied`, `off_grid_ptfe_point_cells` SE 155,779/75,527셀, `PV3-P2-02`) 과 앵커 `(가)` 의 SDCP 3:1 동반 재척도 한계(`PV3-P2-06`) 를 보완해야 한다.

---

## 2. 새 결함 목록 (P1 · P2 · P3)

### 2-1. P1 (HOLD 유발 — 보고 수치·주장 변경 또는 설계대로 구현 불가)

#### `PV3-P1-01` — 문서 3 §2-1·§2-2·§3(e)–(f): `return_field=True` + `cjunc` 즉시 거부, `dof -> cell` C-순서 가정 불성립, `out['_cjunc']` 의 DOF→셀 매핑 미노출 `[원자료 대조]` `[직접 재현]`

- **대상**: 문서 3 §2-1 (L26), §2-2 (L36), §3(e)–(f) (L54–55) · 요청 Q2, Q3.
- **기대 (문서 3 설계)**:
  1. `step3_sigma.solve_sigma_z` 를 감싸 `return_field=True` 로 부르면 접합 + `face_alpha` 전자 해를 얻어 §3(f) 비트 일치 시험을 통과한다.
  2. `dof -> 셀 대응 = cond 셀의 C 순서 (return_field 의 P[cond] = phi 와 같은 가정)` 로 `sys['u'], sys['v']` 를 3D 복셀에 대응시킬 수 있다.
  3. 봉인 파일을 고치지 않고 `solve_sigma_z` 반환 dict (`out['_cjunc']`) 만 붙잡아 단면 |J| · `am-final-sid-ledger-v1` 을 계산할 수 있다.
- **실제 (코드 및 S0 원자료 대조)**:
  1. **`return_field=True` 즉시 거부 (CG 0)**: `scripts/carbon_junction.py:2334–2335` (`cjunc_require_quantitative`, `scripts/step3_sigma.py:2023–2024` 에서 호출):
     ```python
     if return_field:
         raise ValueError('cjunc v0 = σ_e 전용 — 장 · je · 분담 · Joule 진단은 원장을 읽기 전이라 거부 (return_field · 설계 §3-3 · §7 LEAN 4)')
     ```
     실제로 `scripts/mpm_webapp_payload.py:2540–2542` 도 이 거부 때문에 `return_field=(_cj_prep is None)` 으로 호출한다. 따라서 문서 3 §2-1 과 §3(f) 는 실행 즉시 `ValueError` 로 중단된다.
  2. **`dof -> cell` 은 `cond` C-순서가 아님 (일대다 + 가지치기)**: `CjuncAssembler.__init__` (`scripts/carbon_junction.py:2555–2562`) 은 다중 섬유 교차 셀마다 추가 멤버십 DOF (`self.n_cells + np.arange(len(extra))`) 를 생성하고, `build()` (`scripts/carbon_junction.py:2765–2818`) 는 `R_j = 0` 축약(`rep`) 과 판 도달 성분 가지치기(`new[kept] = np.arange(n_kept)`) 를 수행한다. 실제 침대 S0 원자료 `ledger.crossing_cells.off_sid3` 에서 교차 셀 수는 **SBE `ge2 = 91,279` (`ge3 = 2,564`), DBE `ge2 = 90,030` (`ge3 = 2,520`)** 이다. 따라서 모든 실제 침대에서 `len(phi_dof) != int(cond.sum())` 이거나(형상 불일치 크래시) 우연히 길이가 같더라도 DOF 인덱스가 완전히 다른 셀을 가리킨다.
  3. **`out['_cjunc']` 에 DOF→셀 역매핑 부재**: `scripts/step3_sigma.py:2421–2423` 은 `out['_cjunc'] = {..., 'phi_dof': phi, 'sys': _cjs.sys, ...}` 만 반환하며, `_cjs.sys` (`scripts/carbon_junction.py:2817–2818`) 에는 `{u, v, G, CAT, SA, SB, IA, IB, Ab, gb, At, gt, n}` 만 들어 있고 `pos_dof`, `cells_lin`, `rep`, `kept`, `new` 는 없다. 봉인 파일 무변경 조건에서 `solve_sigma_z` 만 감싸서는 간선 끝점의 3D `(i, j, k)` 좌표를 복원할 수 없다.
- **합성 반례 (`verify_rint2_pv3_1129.py` `dof_counterexample`)**:
  - *사례 1 (교차 1셀 · 부유 0)*: 도체 셀 `lin = [0, 1, 2]` (`int(cond.sum()) = 3`), 셀 1 에 섬유 A·B 교차(추가 DOF 3) → `n_kept = 4 != 3` → `P[cond] = phi` 형상 불일치 `ValueError`.
  - *사례 2 (교차 1셀 · 부유 1셀)*: 도체 셀 `lin = [0, 1, 2, 3]` (`int(cond.sum()) = 4`), 셀 1 에 추가 DOF 4, 셀 3(부유)은 가지치기됨 → `kept = [0, 1, 2, 4]`, `n_kept = 4 == int(cond.sum())`. `cond` C-순서를 가정하면 `phi_dof[3]` (실제 = 셀 1 의 섬유 B 전위) 이 조용히 부유 셀 3 으로 오배치된다.
- **재현 명령**:
  ```bash
  python docs/reviews/agy_rint2_post_verdict_design_evidence_20261130/verify_rint2_pv3_1129.py
  ```
- **최소 수정안 (봉인 파일 무변경 유지)**:
  1. 전자 (`cjunc`) 그림 런은 `return_field=False` 를 유지하고(이온 전용 `face_alpha` 솔브에서만 `return_field=True` 사용 — `mpm_webapp_payload.py:3027` 과 동일), §3(f) 는 `cjunc` 에 대해 `return_field=False` 상태의 래핑 비트 일치 시험으로 고친다.
  2. 새 래퍼 모듈에서 `solve_sigma_z` 와 함께 같은 프로세스 안의 `carbon_junction.CjuncAssembler.build` 를 훅하여 조립 직후 `cells_lin`, `pos_dof`, `rep`, `kept`, `new` 로부터 정확한 다대일 매핑 `dof_to_cell_lin` (및 `dof_to_fid`) 을 함께 포착한다.
  3. §2-2 의 `cond` C-순서 가정을 삭제하고, 교차 셀의 다중 DOF 면 전류 합산 규칙(같은 셀에 속한 각 섬유 DOF 의 면 전류를 셀 단위로 어떻게 집계할지) 과 `R_j = 0` 축약 클러스터(존재 시) 처리 규칙을 명시한 뒤 §3(e) 를 교차 셀 ≥1 + 부유 셀 ≥1 합성 시험으로 대체한다.

#### `PV3-P1-02` — 문서 3 §2-3 검사 2: `p2-occupied-surface-first` 비평면 판 접촉에서 "모든 z 단면 전류 합 = 판 전류" 수학적 불성립 및 다층 점프 접합 간선 처리 누락 `[원자료 대조]` `[직접 재현]`

- **대상**: 문서 3 §2-3 검사 2 (L40, L43) · 요청 Q9(b).
- **기대 (문서 3 설계)**:
  - *"검사 (그림 전 · 하나라도 실패면 그림 없음) ... 2. z 단면마다 그 단면을 지나는 간선 전류 합 = 판 전류 (모든 단면 · 접합 간선 포함)."*
- **실제 (코드 대조 및 정확 유리수 반례)**:
  - `scripts/step3_sigma.py:2128–2148, 2297–2316` 의 `p2-occupied-surface-first` 는 각 `(i, j)` 열마다 해당 열의 첫 점유층 `k_first[i, j]` (`band_bot` 내부) 와 마지막 점유층 `k_last[i, j]` (`band_top` 내부) 에 판을 결합하므로, 아래·위 판 접촉 셀은 여러 `k` 층에 걸쳐 분포한다.
  - 반공간 `{z <= k + 0.5}` 에 대한 키르히호프 전류 법칙은 `I_plane(k + 0.5) = sum_{bot, k_e <= k} I_bot,e - sum_{top, k_e <= k} I_top,e` 이므로, `k < max(k_bot)` 또는 `k >= min(k_top)` 인 단면에서는 **정확한 해에서도 `I_plane(k + 0.5) != I_bot`** 이다. fail-closed 규칙 (*"모든 단면 ... 하나라도 실패면 그림 없음"*) 그대로 구현하면 실제 침대 전부가 거짓 거부된다.
  - 또한 DBE S0 `junction_census.census.port_relation` 에서 `apart = 4,217`, `corner = 6,925`, `edge = 29,978` (SBE `apart = 4,313`, `corner = 7,056`, `edge = 30,592`) 이므로 `vv_junction` 간선은 `|z_v - z_u| >= 2` 층을 건너뛸 수 있다. 단면 `k + 0.5` 를 지나는 모든 간선 `min(z_u, z_v) <= k < max(z_u, z_v)` 에 부호 `sgn(z_v - z_u)` 를 곱해 합산해야 한다.
- **손 계산 가능 정확 유리수 반례 (`verify_rint2_pv3_1129.py` `counterexample_q9b_z_plane_conservation`)**:
  - 2열(`x = 0, 1`) × 4층(`k = 0, 1, 2, 3`), `G_face = 1`, `g_bot = g_top = 2`, `ΔV = 1`. 열 `x = 0` 은 `k = 0..3` 점유(`k_bot = 0, k_top = 3`), 열 `x = 1` 은 `k = 0` 빈 셀·`k = 1..3` 점유(`k_bot = 1, k_top = 3`).
  - *Part A (면 간선만)*: 정확 해 `I_bot = I_top = 7/12`. 단면 `z = 0.5` 에서 `I_all(0.5) = 1/4 != 7/12` (**57.1% 불일치 → 거짓 실패**). 반면 일반화 키르히호프 식 `I_gen(k+0.5) = I_all(k+0.5) + sum_{bot, k_e > k} I_bot,e - sum_{top, k_e <= k} I_top,e` 는 `z = 0.5, 1.5, 2.5` 모두 정확히 `7/12 == I_bot` (오차 0). 내부 단면 `z = 1.5, 2.5` (`max(k_bot) <= k < min(k_top)`) 에서는 `I_all == 7/12`.
  - *Part B (2층 점프 `vv_junction` 간선 `(0, 5)`, `k = 0 → k = 2`, `G_j = 1` 추가)*: 정확 해 `I_bot = I_top = 68/105`. 내부 단면 `z = 1.5` 에서 면 간선만 합하면 `I_face_only = 10/21 != 68/105`, 부호 포함 접합 간선을 더하면 `I_all = 68/105 == I_bot`, 그리고 판 대역 `z = 0.5` 에서는 `I_all = 2/5 != 68/105` 이나 `I_gen = 68/105 == I_bot` (오차 0).
- **재현 명령**:
  ```bash
  python docs/reviews/agy_rint2_post_verdict_design_evidence_20261130/verify_rint2_pv3_1129.py
  ```
- **최소 수정안**:
  - 문서 3 §2-3 검사 2 를 모든 단면 `k = 0 .. nz - 2` 에 대한 일반화 키르히호프 항등식
    `I_plane(k + 0.5) + sum_{bot: k_e > k} I_bot,e - sum_{top: k_e <= k} I_top,e == I_bot`
    (내부 단면 `max(k_bot) <= k < min(k_top)` 에서는 `I_plane(k + 0.5) == I_bot`) 으로 고치고, `I_plane(k + 0.5)` 를 `min(z_u, z_v) <= k < max(z_u, z_v)` 인 모든 `sys` 간선(접합 포함)의 부호 합 `sgn(z_v - z_u) * G_e * (phi_u - phi_v)` 으로 명시한다. (또한 `R_j > 0` 전용임을 명시해 `R_j = 0` 축약 클러스터 내부의 암묵적 z-이동 누락 가능성을 차단한다.)

#### `PV3-P1-03` — 문서 1 §3-3 (문서 2 §2 인용): 기공률 차 산술의 상자 부피 분모 오류(`um_box_um² × 두께` vs 실제 `50² × 두께`) 로 보고 백분율 18.2% 과소 및 가짜 `[미확인]` 잔차 유발 `[원자료 대조]` `[직접 재현]`

- **대상**: 문서 1 §3-3 (L69) · 문서 2 §2 (L32) · 요청 Q1, Q7.
- **기대 (문서 1 §3-3 원문)**:
  - *"산술: SDCP 명목 부피 2183.52 µm³ = 상자 (214,242.5 µm³) 의 1.019 % · `arm2` 의 VGCF −0.531 % 몫 0.021 % → 합 1.040 %p (관측 `arm2` − DBE = 1.231 %p) · SBE − DBE 고체 −893.26 µm³ → +0.417 %p (관측 +0.492 %p) — 남는 0.19 · 0.075 %p 는 기공률이 세는 고체 부피의 정의를 확인하기 전 [미확인]"*
- **실제 (MPM 코드 및 S0 원자료 대조)**:
  - `scripts/mpm3d_compaction.py:1948,1950,2028,3063,3261` 및 `scripts/cbd_contacts_per_am.py:25–26` 에서 `um_box_um = 54.3478` 은 MPM 정규화 단위 1 의 축척(`µm/unit`) 일 뿐이며, 실제 침대 가로 폭은 `WIDTH = 0.92` (`0.92 × 54.3478 = 50.0 µm`, S0 `raster.box_hi_um[0:2] = [49.999976, 49.999976]`) 이다. 기공률 공식 `por = (1 - solid_vol / (area * height)) * 100` (`area = WIDTH²`) 의 물리 분모는 `50.0² × 72.534 = 181,335.0 µm³` 이다(`214,242.5 / 181,335.0 = 1.1815`배 오차).
  - 참 분모 `181,335.0 µm³` 로 다시 계산하면:

| 항목 | 문서 1 §3-3 (오류 분모 `214,242.5 µm³`) | 정정 값 (참 분모 `181,335.0 µm³`) | 관측 기공률 차 | 정정 후 잔차 |
|---|---:|---:|---:|---:|
| SDCP 명목 부피 (`2,183.52 µm³`) | 1.019 % | **1.204 %** | — | — |
| `arm2` VGCF −0.531 % 몫 (`45.22 µm³`) | 0.021 % | **0.025 %** | — | — |
| `arm2` − DBE 예측 합 | 1.040 %p (잔차 +0.191 %p) | **1.229 %p** | +1.231 %p | **+0.002 %p** |
| SBE − DBE 고체 차 (`−893.26 µm³`) | +0.417 %p (잔차 +0.075 %p) | **+0.493 %p** | +0.492 %p | **−0.0006 %p** |

- **재현 명령**:
  ```bash
  python docs/reviews/agy_rint2_post_verdict_design_evidence_20261130/verify_rint2_pv3_1129.py
  ```
- **최소 수정안**: 문서 1 §3-3 의 상자 부피 분모를 `50.0² × 72.534 = 181,335.0 µm³` 로 바꾸고 4개 백분율(`1.204 %`, `0.025 %`, `1.229 %p`, `+0.493 %p`) 을 정정하며 `[미확인]` 잔차 문구를 반올림 오차 이내(`≤ 0.002 %p`) 로 닫는다. (질적 주장 *"기공률 차 = 같은 두께에서 시딩된 고체 부피 차"* 는 오히려 잔차 소멸로 완전히 입증된다.)

---

### 2-2. P2 (알려진 한계 / 설계 보완 권장)

#### `PV3-P2-01` — 문서 2 §7: 단조 판정 띠의 "수렴 잔차에서 정한 상대 오차" 표기 불일치 (`step3_conv_cert.target_bracket` 과 다름) `[원자료 대조]` `[직접 재현]`

- **대상**: 문서 2 §7 (L80) · 요청 Q5, Q9(a).
- **문제**: 문서 2 §7 은 *"판정 꼴 = 부록 팔 등록 개정 1 §4 와 같다 ... 띠 = 그 풀이의 수렴 잔차에서 정한 상대 오차"* 라 적었다. 그러나 `scripts/rint2_middle_arm.py:610` 과 `scripts/step3_conv_cert.py:440–594` 의 실제 `arm_band` 는 단순 CG 잔차 `||r||/||b||` 가 아니라 **쌍대 가능 흐름 하한(`target_lo`) 과 원시 디리클레 에너지 상한(`target_hi`)** 의 엄밀한 변분 구간(`scale * target_lo .. scale * target_hi`) 이다.
- **정확 유리수 반례 (`verify_rint2_pv3_1129.py` `naive_residual_band_counterexample`)**: `G_plate = 10⁶`, `G_neck = 1` 인 2노드 수동 저항 사슬에서 `phi_0` 를 `5×10⁻⁷` 섭동하면 상대 잔차 `||r||_2 / ||b||_2 = 5.000×10⁻⁷` 이지만 판 전류 상대 오차 `|I_bot − I_exact| / I_exact = 0.5000` (50%, **1,000,001배 증폭**) 이 된다. 따라서 단순 잔차를 전도도 띠로 쓰면 정상 해에서도 거짓 `MONO_VIOLATION` 이 날 수 있다.
- **권장 보완**: 이온 솔브에서도 `step3_sigma.CONV_CERT = True` 를 켜고(`scripts/step3_sigma.py:2367–2382` 는 `cjunc` 없이도 `step3_conv_cert.certify` 를 실행함 `[원자료 대조]`), 문서 2 §7 의 띠 정의를 `step3_conv_cert.target_bracket` (`arm_band`) 으로 통일한다. (참고: 수동 저항망에서 `alpha: 0 → 1` 은 레일리 단조성 `f(I2) >= f(I0)` 을 엄밀히 만족하며 `scripts/step3_sigma.py:2128–2148` 의 판 접촉 `bot_m/top_m` 이 `face_alpha` 에 무관하므로 E1·E2·E3 단조성 자체는 수학적으로 건전하다 `[원자료 대조]` `[직접 재현]`.)

#### `PV3-P2-02` — 문서 2 §3·§6·§9·§10: `face_alpha` 이온 채널의 누락 물리 몫 및 `capture_raster_inputs` 의 3-origin 구현 세부 미명시 `[원자료 대조]`

- **대상**: 문서 2 §3 (L39–40), §6 (L71), §9 (L93), §10 (L102) · 요청 Q4.
- **확인된 사실**:
  1. D13 `apply_ptfe_blocking` 제외는 타당하다(`scripts/ptfe_face_alpha.py:857–858`, `scripts/run_contract.py:1292–1293` 이 `face_alpha` 와 `ptfe_block_um > 0` 동시 사용을 금지: `off` 격자에는 PTFE 셀이 0개라 조용한 no-op 이며, 중복 차단을 막는다 `[원자료 대조]`).
  2. **`face_alpha` 이온 채널이 놓치는 3가지 몫 (문서 2 §10 보강 필요)**:
     - `plate_rule = "v0-not-applied"` (`scripts/ptfe_face_alpha.py:659, 772`): 판 인접 면의 PTFE 차단이 적용되지 않는다.
     - `off_grid_ptfe_point_cells` (S0 원자료 `[원자료 대조]`): **SBE SE `155,779` 셀 (SE 의 0.72%)**, **DBE SE `75,527` 셀 (0.35%) + SDCP `1,441` 셀 (0.37%)** 에 PTFE 점이 들어 있으나 `off` 격자에서 셀 자체는 SE/SDCP 로 유지되어 벌크 부피 희석이 0 으로 처리된다. 이에 따라 §6 의 `φ_SE,grid` 도 PTFE 부피를 빼지 않은 `off` 격자 분율이므로 `tau2 = φ_SE,grid / f` 정의에 이 한정을 한 줄 병기해야 한다.
     - `capsule_union_um3 = None` (`not_computed_v0`, `scripts/ptfe_face_alpha.py:733–734`): `0.643 / 0.633` 은 겹침·굽힘 미차감 명목 튜브 부피 비이며, `dia_law = 'rope'` (`DIA_UNCHECKED`) 규약에 의존한다.
  3. **§9 `capture_raster_inputs` 3-origin 주의**: `scripts/ca_s0_census.py:1253–1295` 는 `argv` 한 번에 대응하는 단일 origin 의 `rasterize` 입력만 포착한다. `arm 0·1·2` (`rint_r_chain.origins_for(0.15)`) 를 돌릴 때는 `scripts/mpm_webapp_payload.py:2538` 처럼 `origin_shift` 에 맞춰 `box_lo`, `z_bot_um`, `z_top_um` 을 함께 이동시키거나 `argv` 에 `--step3-origin` 을 넘겨 포착해야 하며, 이를 §9 시험 (e) 에 3-origin 일치 검증으로 포함해야 한다.

#### `PV3-P2-03` — 문서 3 §4: 공동 선형 `max(p99.8)` 색 천장의 저대비 압착 및 `p99.8` 모집단 미명시 `[직접 재현]` `[원자료 대조]`

- **대상**: 문서 3 §4 (L62) · 요청 Q9(c).
- **문제**:
  1. 두 침대 중 한 침대에만 0.3% 수준의 좁은 핫스팟 꼬리(`J/<J> = 100`) 가 있으면, 공동 선형 천장 `max(p99.8) = 100` 이 다른 침대의 실제 3배 공간 대비(`[0.5, 1.5]`) 를 선형 컬러바의 **1.0%** (`[0.005, 0.015]`) 로 납작하게 압착한다(`verify_rint2_pv3_1129.py` `counterexample_q9c_common_p998` `[직접 재현]`).
  2. §4 L62 는 *"전수 (부분추출 전) p99.8"* 만 적고 모집단이 전체 복셀인지, `cond` 도체 셀인지, `sel_sids & cond` (`scripts/step3_sigma.py:3058–3066`) 인지 명시하지 않았다. 빈 셀(0) 을 포함하면 기공률·상 분율에 따라 `p99.8` 이 흔들린다.
- **권장 보완**: 모집단을 `sel_sids & cond` (전자는 AM+탄소 `{1,2,3,4,5} & cond`, 이온은 SE+SDCP `{5,6,8} & cond`) 로 명시하고, 공동 `max(p99.8)` 천장을 유지하되 **로그(`log10`) 색척도** (같은 반례에서 Bed B 의 3배 대비가 컬러바의 **15.90%** 로 보존됨 `[직접 재현]`) 를 기본 또는 병기 패널로 채택한다.

#### `PV3-P2-04` — 문서 1 §5: 12-05 전 `check-mono` 실행 시 `--record` 외부 JSON 에 DBE 봉인 `R_j,0` σ 띠 기록 위험 `[원자료 대조]`

- **대상**: 문서 1 §5 (L85–96), §6 Q1 (L100) · 요청 Q8.
- **확인된 사실**: `scripts/rint2_middle_arm.py:613, 851–863, 934–941, 974–977` 대조 결과, `--dbe`·`--arm1`·`--record` 3인자, 리포/git 트리 밖 강제(`record_path`), 화면 판정 낱말 전용 출력, 단위 시도 4(`P0_c0_R_j0`)·16(`P1_c0_R_j0`) 짝 선정 및 넘침 시도 19·20 제외 근거는 모두 코드와 일치한다 `[원자료 대조]`.
- **보완점**: 다만 `--record` JSON 에는 **DBE 봉인 `R_j,0` 의 `σ_lo`·`σ_hi` 띠 값**이 기록된다(`RECORD_SEAL`, `rint2_middle_arm.py:613`). 12-05 전 실행을 선택하더라도 `--record` 파일을 12-05 전까지 열람 금지로 봉인하고 화면 판정 낱말(`PASS`/`MONO_VIOLATION`) 만 읽는 운영 규칙을 명시해야 한다. 또한 시도 4 또는 16 에서 일부 팔이 `SOLVE_FAILED`/`NOT_COMPUTED` 로 남아 넘침 시도 19·20 에서만 복구된 팔이 있다면, 시도 4·16 기준 `check-mono` 는 해당 팔을 `MISSING` 으로 돌려줄 수 있으므로 그 해석을 한 줄 덧붙여 두는 편이 안전하다.

#### `PV3-P2-05` — 문서 1 §4 `(다)` `arm3`: `--arm 2 --kit2` 실행 가능성 코드 확인 결과 및 이온 `I4` 와의 물리적 비대칭 `[원자료 대조]`

- **대상**: 문서 1 §4 (L79) · 요청 Q10.
- **코드 확인 결과 (문서 1 의 `[미확인]` 해소)**:
  1. `scripts/rint2_middle_arm.py:449–475, 550–555` 와 `scripts/rint_r_chain.py:1704–1715` (`kit_bed`) 대조 결과, `--arm 2 --kit2 <새 킷>` 경로는 조리법이나 SDCP 유무를 하드코딩 검사하지 않으며(`s0_grid = None`, `s0_census = None`, `ARM_SV_CF_OFF = (2,)` 로 `CJUNC_SV_CF` 자동 해제), **`ca_s0_census.kit_input_record` 가 인식하는 유효 킷 디렉터리 구조를 갖추면 `arm3` 를 `--arm 2 --kit2` 로 실행할 수 있다** `[원자료 대조]`.
  2. **필수 불변량 (킷 변형 도구 주의)**: `se_dump.npy`, `phase.npy`, `fibre.npy`, `fibre_kind.npy`, `fibre_dia.npy` 모두를 **동일한 `phase != 5` 마스크**로 절단해야 하며(길이 불일치 시 `mpm_webapp_payload.py:1972` 가 `--phase` 를 조용히 무시하거나 `L2484` `NO_CENTRELINE` 종료), `mpm_metrics.json` (`um_box_um`, `thickness_um`, `additives.PTFE.vol_um3`) 및 `run_mpm.sh`/`mpm_done.marker` 가 `kit_input_record` 규칙을 만족해야 한다 `[원자료 대조]`.
  3. **이온 `I4` 와의 물리적 차이 (해석 주의)**: 이온 `I4` 는 벌크 `sid` 와 `face_alpha` 면만 바뀌지만, 전자 `arm3` 는 **탄소 접합 원장 자체가 바뀐다** — DBE 에서 SDCP 에 덮여 실현되지 못했던 VGCF–VGCF 접합 **2,137건** (`junction_census.census.n_unrealized_by_reason.covered_SDCP`, S0 원자료 `[원자료 대조]`) 이 `arm3` 에서 **새로 실현**되어 `R_j,0` 간선으로 부활하고, 동시에 SDCP 경유 다리 5,050 성분이 사라진다. 따라서 `DBE c0 − arm3` 는 순수 벌크 대조가 아니라 *"고정된 SE·AM·VGCF·PTFE 배치에서 SDCP 존재 전체(벌크 + SV 다리 + 2,137개 VGCF 접합 피복) 의 순효과"* 로 정의해야 하며, `(나)` `arm1′` (`SVORDER`) 은 *"VGCF 덮어쓰기 29,212셀을 제거한 상태의 순수 SDCP 벌크 기여"* 로 역할이 서로 다르다.

#### `PV3-P2-06` — 문서 2 §4: 앵커 `(가)` 권고 지지 + SDCP `3:1` 가정의 SBE-`face_alpha` 동반 재척도 한정 보강 `[원자료 대조]` `[직접 재현]`

- **대상**: 문서 2 §4 (L48–54) · 요청 Q6.
- **확인**: `docs/reviews/sdcp_sigma_e_dcp_anchor_registration_v2_20261019.md` §3-D (L66–77) 대조 결과, `0.137 / 0.18395 = 7.4477×10⁻⁴ → 7.45×10⁻⁴ S/cm`, SDCP `2.48×10⁻⁴ S/cm` 산술은 정확하다 `[직접 재현]`. 새 세대 `face_alpha` 에서 `(나)` 를 쓰면 SBE `σ_ion` 이 `0.137 × (f_SBE,new / 0.18395)` 로 드리프트해 원고의 보정 문장과 모순되므로 **`(가)` 권고가 타당**하다.
- **보완점**: `(가)` 에서도 `σ_SDCP,ion = (1/3) σ_SE` 는 Table S2 의 `"Assumed"` 비이므로, SBE 복합 EIS 1점(VGCF·PTFE·SDCP 없음, 400 vs 300 MPa) 으로 구한 새 세대 `face_alpha` 배수 `0.137 / f_SBE,new` 가 DBE 의 절대 `σ_SDCP,ion` 까지 함께 움직인다. 따라서 §4·§8 에 *"주 모형 출력 = 무차원 기하 인자 `f`, `tau2`, 침대 비, 고정 기하 대조 몫(`I1`·`I2`·`I3`·`I4`); 절대 `σ_ion` 은 SBE 1점 앵커 및 SDCP 3:1 가정에 종속된 보조 환산값"* 을 명시한다.

---

### 2-3. P3 (표현·명명·추적성 다듬기)

- **`PV3-P3-01` (문서 1 §3-3 · 요청 Q7)** `[원자료 대조]`: *"하지 않을 말"* 표에 `arm1` 을 *"SDCP 없는 침대"* 로 부르는 금지 문장을 명시적으로 한 줄 추가한다(§2 에 내용은 있으나 §3-3 금지표에는 누락).
- **`PV3-P3-02` (문서 1 §3 · 문서 2 §11 · 요청 Q7)** `[원자료 대조]`: 본문/SI 표에서 전자 대조 `arm1` (`σ_SDCP,e = 0`) 과 이온 대조 `I1` (`σ_SDCP,ion = 0`) 의 기호를 혼용하지 않도록(예: 문서 2 §11 Q3 의 *"이온 축의 arm1"* 은 설계 메모로만 남기고 원고 표는 `arm1` / `I1` 로 분리) 고정한다.
- **`PV3-P3-03` (문서 3 §1 L18 · 요청 Q2)** `[원자료 대조]`: `PTFE_STAMP=face_alpha = LEAN 2·3 만` 의 실제 강제 위치는 `scripts/sdcp_gain_vox015_8arm.sh` 가 호출하는 `scripts/run_contract.py:1274–1278` 및 `scripts/ptfe_face_alpha.py:850–854` / `scripts/mpm_webapp_payload.py:1871–1874` 이다. 정확한 파일·함수를 병기하면 감사 추적성이 좋아진다.

---

## 3. 요청 질문 Q1–Q10 항목별 판정 요약

| 질문 | 대상 | 결론 | 근거 표지 | 관련 ID |
|---|---|---|---|---|
| **Q1** | S0 숫자·분모·`off` 격자 | §2 및 문서 2 §2·§10 의 S0 기하 숫자 전부 원자료와 일치(`388,910`, `68.21%`, `18.44%`, `7.51%`, `5.84%`, `1.28%`, `1.23%`, `15,522`, `30,463`, `19.75%`, `29,946`, `5,050`, `25,847`, `2,137`, 이온 면·면적, 캡슐 비 `0.643/0.633`, SBE−DBE 셀 차). **단, 문서 1 §3-3 기공률 분모 `214,242.5 µm³` 는 오류(참 `181,335.0 µm³`).** | `[원자료 대조]` `[직접 재현]` | `PV3-P1-03` |
| **Q2** | 문서 3 §1 코드 주장 | `_fa_refuse` 4함수(`L2515, 2568, 2973, 3050`), `face_alpha` LEAN 2·3 제한(`run_contract.py:1274–1278`, `ptfe_face_alpha.py:850–854`), `face_alpha` → `cjunc` 순서(`step3_sigma.py:2277, 2282`) 모두 사실. | `[원자료 대조]` | `PV3-P3-03` |
| **Q3** | 문서 3 §2 포착·읽기 | **불가(P1)**: `cjunc` 에서 `return_field=True` 즉시 `ValueError`(`carbon_junction.py:2334–2335`), `dof -> cell` ≠ `cond` C-순서(교차 셀 9만+개), `out['_cjunc']['sys']` 에 DOF→셀 역매핑 없음. | `[원자료 대조]` `[직접 재현]` | `PV3-P1-01` |
| **Q4** | 이온 `face_alpha` & D13 제외 | D13 제외 타당(중복 차단 방지·no-op 금지). 다만 `plate_rule = v0-not-applied`, `off_grid_ptfe_point_cells`(SE 155,779/75,527셀), 명목 튜브 부피 상한 및 `capture_raster_inputs` 3-origin 처리 명시 필요. | `[원자료 대조]` | `PV3-P2-02` |
| **Q5** | 문서 2 E1·E2·띠 | 수동 저항망 레일리 단조성 자체는 성립(`bot_m/top_m` 이 `face_alpha` 무관). 단 §7 *"수렴 잔차에서 정한 상대 오차"* 는 부적절(10⁶배 증폭 반례) → `CONV_CERT=True` + `target_bracket`(`arm_band`) 로 통일 필요. | `[원자료 대조]` `[직접 재현]` | `PV3-P2-01` |
| **Q6** | 문서 2 §4 앵커 `(가)` vs `(나)` | `(가)` 권고 타당(`(나)` 는 새 세대 `f_SBE,new` 에서 0.137 mS/cm 과 불일치). `σ_SDCP,ion` 3:1 가정의 동반 재척도 한계 명시 보강. | `[원자료 대조]` `[직접 재현]` | `PV3-P2-06` |
| **Q7** | 문서 1 §3 · 문서 2 §8 문장 | 핵심 인과/참고 구분과 `CONTACT_FREE`·Codex S4b 한정은 잘 서술됨. §3-3 기공률 분모 정정, `arm1` 금지 문구 추가, `arm1`/`I1` 기호 분리 권장. | `[원자료 대조]` | `PV3-P1-03`, `PV3-P3-01`, `PV3-P3-02` |
| **Q8** | 문서 1 §5 `check-mono` | 시도 4·16 짝·넘침 19·20 제외·3인자·화면 판정 전용·리포 밖 강제 모두 코드와 일치. 12-05 전 실행 시 `--record` 의 DBE `R_j,0` 띠 파일 미열람 봉인 규율 및 `MISSING` 팔 해석 보강 필요. | `[원자료 대조]` | `PV3-P2-04` |
| **Q9** | 합성 반례 3종 `(a)(b)(c)` | `(a)` E1 단조성 성립 확인 + 잔차 띠 10⁶배 증폭 반례; `(b)` `p2-occupied-surface-first` z-단면 57.1% 불일치 + 2층 점프 접합 간선 반례(P1); `(c)` 공동 선형 `p99.8` 의 Bed B 1.0% 압착 vs log10 15.90% 반례. | `[직접 재현]` | `PV3-P1-02`, `PV3-P2-01`, `PV3-P2-03` |
| **Q10** | 문서 1 §4 `(나)` vs `(다)` `arm3` | `--arm 2 --kit2` 로 `arm3` 실행 가능함을 코드로 확인(5개 배열 동일 `phase != 5` 마스크 절단 + `kit_input_record` 호환 필수). 전자 `arm3` 는 이온 `I4` 와 달리 미실현 VGCF 접합 2,137건이 부활하므로 `arm1′`(`SVORDER`) 과 물리적 역할이 다름을 명시. | `[원자료 대조]` | `PV3-P2-05` |

---

## 4. 닫은 것 / 못 닫은 것 / 돌린 명령

### 닫은 것
- 문서 1·2·3 의 모든 S0 기하 수치·이온 면 수치·기공률 산술·앵커 산술 전수 대조 완료 (`[원자료 대조]` `[직접 재현]`).
- `step3_sigma.py`·`carbon_junction.py`·`ptfe_face_alpha.py`·`run_contract.py`·`mpm_webapp_payload.py`·`rint2_middle_arm.py`·`rint_r_chain.py`·`step3_conv_cert.py`·`ca_s0_census.py`·`mpm3d_compaction.py` 코드 계약 대조 완료 (`[원자료 대조]`).
- Q3(`dof -> cell`)·Q9(a)(잔차 띠)·Q9(b)(비평면 판 접촉 + 다층 점프 접합 간선)·Q9(c)(공동 `p99.8` 압착) 손 계산 가능 정확 유리수/수치 반례 구축 및 증거 저장 완료 (`[직접 재현]`).
- 문서 1 §3-3 `[미확인]` 기공률 잔차 원인(분모 `um_box_um²` vs `WIDTH²`) 및 §4 `arm3` `--arm 2 --kit2` 실행 가능성 `[미확인]` 해소 (`[원자료 대조]` `[직접 재현]`).

### 못 닫은 것
- `[미확인]` `numpy`/`scipy` 가 설치된 런타임에서 실제 `step3_sigma.solve_sigma_z` 함수 자체를 합성 배열로 직접 호출하는 실행(로컬 리뷰 환경은 Python 3.13 표준 라이브러리 전용; 대신 정확한 코드 경로·행 번호 대조와 정확 유리수 솔버 반례로 동등 사실을 증명함).
- `[미확인]` 새 침대 ② (`arm2`) 의 실제 `mpm_metrics.json` 원 파일 및 S0 이온 면 수(리포 밖 생성 침대; 본 리뷰에서는 `docs/collab/agy_to_claude/20261127-0436_rint2-r-merge1-exp12-and-bed2-pass.md` §3 의 보고 수치 `8.599 %`, `VGCF −0.531 %` 를 `[요청자 보고]` 로 대조).
- `[미확인]` 봉인 `Rint σ`·`R_j`·`verdict_results.json` 값(봉인 준수로 의도적 미열람).

### 돌린 명령 (재현 기록)
1. `git clone --config core.autocrlf=false https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT <local_clone>` 및 `git checkout -b agy/review-rint2pv3-1130 5666c096b`
2. `python docs/reviews/agy_rint2_post_verdict_design_evidence_20261130/verify_rint2_pv3_1129.py` (원 출력 → `docs/reviews/agy_rint2_post_verdict_design_evidence_20261130/verification_stdout.txt` 및 `verification_summary.json`)
3. 공개 리포 위생 검사(IP·포트·계정·홈 경로·메일·봉인 값 패턴 정규식 전수 검사 → `HYGIENE_HITS=0`)
