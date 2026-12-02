# 수영 3D MPM · Phase 0+0B 실측 완료 및 Phase 1 다중장 접촉 사전등록·구현 Codex 감사 요청

- **작성 시각**: 2026-12-03 01:05 KST · **브랜치**: `agy/suyoung-1130`
- **고정 라벨**: `DEVELOPMENT_DATA_ONLY` (`physics_result: false`, `stage3_go: false`, `three_dimensional_go: false`)
- **대상 검토 범위**:
  1. **Phase 0 + Phase 0B GPU 교차검증 완료 판정** (`docs/reviews/suyoung_3d_phase0_gpu_crosscheck_20261202/results.md`)
  2. **Phase 1 사전등록서 + 3D `K=8` 다중장 일방향·쿨롱 접촉 구현 + 순수 NumPy 단위시험 `14/14 PASS`** (`docs/reviews/suyoung_3d_phase1_multifield_20261203/preregistration.md`, `scripts/suyoung_3d_stage4_dev.py`, `scripts/test_suyoung_3d_stage4_dev.py`)
  3. **야간 3-GPU 탐색 런(`PRE_CODEX_PHASE1`) 감사 준비**: Codex 토큰 대기 중 공용 `rtx3090-3` 3장 임시 개방 창을 활용해 선행 실행한 결과가 회수되면 본 코드 핀·사전등록서와 대조하여 일괄 감사 가능.
- **불변 경계 확인**: `scripts/mpm3d_compaction.py`, `scripts/additives.py`, 2D 원천 7종 파일, Rint ② 파일 모두 **수정 0바이트**.

---

## 1. Phase 0 + Phase 0B 실측 완료 요약 (RTX 3090 24 GB · Taichi 1.7.3)

- **원시 아카이브 SHA-256**:
  - Phase 0 (`phase0_results.tar.gz`): `6890969b35c7a08d4291e83d8260e3988783942c4db3cdf7f8891f1dd40c66f6` → `docs/reviews/suyoung_3d_phase0_gpu_crosscheck_20261202/phase0_vram_kcolor_summary.json`
  - Phase 0B (`phase0b_all.tar.gz`): `ec7fd51e3d675581abe9aa09611e332013c7bf6a3d04b1ac50f94ca9bb08ab5b` → `docs/reviews/suyoung_3d_phase0_gpu_crosscheck_20261202/phase0b_results_summary.json`
- **사전등록 합격 기준 3항목 결과**:
  1. **`P0-A` (레거시 `mpm3d_compaction.py` 무수정 교차검증)**:
     - `--selftest` (`additives.py` 포함): **`160/160 PASS`**
     - CPU vs CUDA (`n_grid=96, frames=60, --platen-mach 0.01`): 양쪽 동일 `por=76.349%`, `wall_z=0.5754` (차이 `0.000%`)
     - 준정적 `n_grid=256` (`--platen-mach 0.01 --frames 2000`): 프레임 `1,128` 수렴, `final_stress=0.2979 GPa` (`settled/target=0.9931`), `porosity_settled=15.673%`, `quasistatic_ok=true` *(고속 대조 `--allow-fast-platen --frames 400`은 `por=0.00%` 과압착으로 자체 게이트 `RC=1` 거부 정직 기록; 원장 `CL-94`에 따라 외부 실험 앵커 인용 금지)*.
  2. **`P0-B` (3D 일방향 `U8/U4` 실하중 300 MPa + 탈압)**:
     - `U8_3D_UNIT` CUDA: **`U8_3D_UNIT_PASS`** (`faster_downward: v=-2.0, J=0.0`; `unload_lift: v=0.0, J=0.0` vs 양방향 음성 대조 `J=-1.0`).
     - `P0B-S` (`S-soft 1.53 GPa, ν=0.49`, `15.23M` pts): 32,740스텝 `p_top=0.3076 GPa` / `p_bot=0.3065 GPa` (힘 평형 `0.37%`), `por 58.50%→39.46%`, 4,000스텝 탈압 `307.6→55.9 MPa` (`springback +5.48%`, `u4_neg=0`, `nonfinite=0`, `1,896 MiB`, 24.4분).
     - `P0B-R` (`S-real 22.06 GPa, ν=0.36`, `15.23M` pts): 14,360스텝 `p_top=0.3230 GPa` / `p_bot=0.3044 GPa` (힘 평형 `5.77%`), `por 58.50%→44.94%`, 4,000스텝 탈압 **`0.00000 GPa` 완전 분리** (`springback +5.74%`, `por→47.84%`, `u4_neg=0`, `nonfinite=0`, `1,896 MiB`, 25.8분).
  3. **VRAM & `K_safe` 확정**: `25×25×15 8c K=8` = `2,440 MiB (9.9%)` @ `35.18 step/s`, `25×25×30 8c` = `3,720 MiB (15.1%)`, `25×25×15 12c` (`51.6M` pts) = `5,544 MiB (22.6%)`, OOM `0`건 → **`K_safe = 8`** 확정.

---

## 2. Phase 1 구현·검증 요약 (`3D K=8` 다중장 일방향·쿨롱 접촉 + 자동 분리 탈압)

- **핵심 구현 (`scripts/suyoung_3d_stage4_dev.py`)**:
  - `bspline_grad_w_node_1d` + P2G `grid_grad`: 노드 좌표 기준 2차 B-스플라인 질량 기울기 누적 (`d_ab = grad_b/m_b - grad_a/m_a`, `a→b` 법선).
  - `_make_node_contact_func` (공유 `@ti.func`) & `multifield_contact_node_3d` (1:1 순수 NumPy 기준 구현): `n_act == 2` 1회 정확 닫힌해, `n_act ≥ 3` `max_sweeps = 8` 쌍별 일방향·3D 등방 쿨롱 가우스-자이델 투영 (`Σ m_f v_f` 정확 보존, 매 쌍 `ΔKE ≤ 0` 수학적 보장, 2체 vs 3+체 활성 노드 수 분리 로깅).
  - `color_spheres_k(..., cutoff_extra=0.5 µm)`: `25×25×15` (`7,220`구) 및 `25×25×30` (`15,884`구) 양쪽 모두 `colors_used = 8 ≤ K = 8` 초기 무충돌 강제(초과 시 fail-closed `RuntimeError`).
  - `U9_CONTACT_UNIT`: GPU에서 5종 노드 단위시험(2체 접근 `μ=0`, 분리 비점착 `J=0`, 3D 쿨롱 고착/미끄럼, 3체 중첩) + 실제 2구 3D P2G 법선·접촉 실증.
  - `auto_detach`: `p_top_frame ≤ 1e-4 GPa` 20프레임 연속 달성 후 500스텝 추가 상승 (`S-soft` 잔류접촉 해소), `max_p_top_frame_gpa` 와 `max_p_top_substep_gpa` 분리 기록.
- **로컬 단위시험**: `python3 -m unittest -v scripts/test_suyoung_3d_stage4_dev.py` → **`14/14 PASS (0.137 s)`**, `py_compile OK`, `HYGIENE_HITS = 0`.

---

## 3. Codex 집중 반박·감사 요청 항목 (5건)

1. **3+체 노드 접촉 근사 오차**: `contact_nodes_3p_frac_at_target` 실측 비율을 보고, 쌍별 가우스-자이델 투영이 충분한지 아니면 Phase 2에서 2D `suyoung_multicontact_dev.py` 식 누적 다체 LCP 교차검증이 필요한지 판정 요청.
2. **대변형 중 색 앨리어싱(동일 색 비인접 구의 사후 접촉) 위험**: 초기 `cutoff_extra = 0.5 µm` (`K=8`) 무충돌 색칠이 `por 58% → ~35–40%` 압밀 후 동일 색 구끼리 접촉할 빈도·영향 평가 및 필요 시 동적 재색칠 또는 `K=12/16` 민감도 시험 권고 요청.
3. **물리 예측 P1·P2·P3 판정**: 야간 `PRE_CODEX_PHASE1` 결과가 도착하면 `por(F00) < por(S)` (P1), `por(F00) ≤ por(F25)` (P2), `15 vs 30 µm` 및 `8c vs 12c` 차이 `≤ 3 %p` (P3)를 냉정히 반증 판정 요청.
4. **Phase 0+0B 종료 선언 가능 여부**: Phase 0 사전등록 3항목 충족에 대한 독립 판정(`GO` / `HOLD` / 보완 조건).
5. **불변 경계 및 지위 경계 감사**: 레거시 `mpm3d_compaction.py` 무수정 및 `DEVELOPMENT_DATA_ONLY / PRE_CODEX_PHASE1` 라벨 엄수 확인.
