# 수영 3D MPM · Phase 0 사전등록서 (`GPU 첫 실행 · 1× 교차검증 + 3D U8/U4 + 24 GB VRAM · K-색 프로파일`)

2026-12-02 · `[DEM 우선 (수영) · 3D 개발 착수]` · **`DEVELOPMENT_DATA_ONLY`** · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · **결과 0 건 · 본 계산 0 건**

- **1저자 권한 기록**: 2026-11-10 결정("3D는 R 뒤")에 대해 **2026-12-02 1저자 명시 승인(개발 검증 예외 GO)** 으로 GPU 클러스터(RTX 3090 `24 GB`, 동시 **1 GPU 슬롯** · `1–2 GPU·h` 이내 · `--time 04:00:00`)에서 Phase 0 검증 런에 한정해 착수한다.
- **자원 배분 경계**: GPU 클러스터 공용 `3 GPU` 한도 중 **1 GPU 슬롯**(CPU 20스레드, 단일 카드 실행)만 사용하며, 타 트랙(DFT) 3장 시험 창에서는 0장으로 양보한다. `384³` 및 `50×50×30 µm` (`~33 GB > 24 GB`) 는 전면 제외한다.
- **선행 정본 및 불변 규율**:
  - `docs/reviews/dem_redesign_direction_20261109/memo_v3_2.md` (§4 단계 4 `25×25×15 µm` 8/12칸 및 `25×25×30 µm` 8칸 축소 상자, `S-실제` `E = 22.06 GPa, ν = 0.36` vs `S-연화` `E = 1.53 GPa, ν = 0.49`)
  - `docs/reviews/suyoung_planA_step2_3b_rigid_se_20261202/results.md` (2D `3b κ = 1.00` 에서 단일장 `S` 의 `+27–57%` 응력 과대예측 발견 → 3D 단계 4 다중장 `F` 색칠장 메모리 한계 `K_safe` 실측 필수)
  - 기존 생산 스크립트 `scripts/mpm3d_compaction.py` 및 2D 바이트 핀 원천 7종은 **단 1바이트도 수정 금지** (읽기 전용 교차검증만 실행).
  - 모든 첫 산출에는 **`개발 자료 · GPU 첫 실행`** 표지를 달며, 기준 교차검증 완료 전까지 타 머신 기존 수치와 나란히 인용하지 않는다.

---

## 1. Phase 0 실행 매트릭스 (총 `1–2 GPU·h`, 단일 RTX 3090 `24 GB`)

### 1-1. `P0-A`: 기존 `mpm3d_compaction.py` 무변경 1× 동일 입력 교차검증
1. `P0-A0`: `python3 scripts/mpm3d_compaction.py --selftest` (순수 NumPy 자가검증 전수 통과 확인).
2. `P0-A1`: `--material SE --n-grid 96 --frames 60 --seed 3 --arch cpu` vs `--arch cuda` (동일 입력 CPU↔CUDA 일치 확인).
3. `P0-A2`: `--material SE --n-grid 256 --sigma-y 0.30 --e-se 1.53 --nu-se 0.49 --target-gpa 0.30 --frames 400 --seed 3 --arch cuda --gpu-mem 16` (`docs/mpm3d_calibration.md` 기록값 `~10.0 %` 와의 1× 동일 입력 기계 교차검증; 원장 `CL-94` 에 따라 외부 실험 앵커가 아닌 기계 재현 기준선으로만 사용).

### 1-2. `P0-B`: 신규 3D 재설계 프로토타입(`scripts/suyoung_3d_stage4_dev.py`) 검증 및 `24 GB` VRAM 실측
- 핵심 구현 차이(기존 `mpm3d_compaction.py` 대비):
  1. **엄밀한 일방향 상부판 (`3D U8` 수정)**: `if gv_z > v_plate: gv_z = v_plate` (양방향 덮어쓰기 금지, 하강 중 더 빠른 노드에 인장 충격량 `0`).
  2. **엄밀한 일방향 탈압 (`3D U4`)**: 상부판 상승(`v_plate > 0`) 중 `min(top_wallP) ≥ 0.0` (인장 스텝 `0`).
  3. **겹침 없는 느슨한 3D 구형 SE 초기 충전(`generate_loose_3d_sphere_packing`)** 및 **그래프 색칠 다중장 `K`-슬롯(`color_spheres_k`)**.
- 실행 항목 (각 항목은 Taichi 메모리 풀 초기화를 위해 독립 서브프로세스로 실행하며, `nvidia-smi` 피크 VRAM · 걸음당 시간 · 유한성 · `U4/U8` 지표를 JSON 영수증으로 기록):
  1. **`U8_3D_UNIT`**: 3D DRD-07 정확 반례(`m = 1, v_plate = −1, v_node = −2` → 일방향 `v_after = −2, J = 0` vs 양방향 음성 대조 `v_after = −1, J = −1`) GPU 커널 확인.
  2. **`S_SOFT_25x25x15_8C`**: `25×25×15 µm`, `8`칸/`D_SE` (`200×200×120` 격자), `S-연화` (`E=1.53, ν=0.49, σ_y=0.30`), `500` 가압 + `200` 탈압 걸음 (`U4` 무인장 확인 + VRAM + `steps/s`).
  3. **`S_REAL_25x25x15_8C`**: `25×25×15 µm`, `8`칸/`D_SE` (`200×200×120` 격자), `S-실제` DFT (`E=22.06, ν=0.36, σ_y=0.30`), `500` 가압 + `200` 탈압 걸음 (CFL 안정성 + `U4` + VRAM + `steps/s`).
  4. **`VRAM_25x25x15_12C`**: `25×25×15 µm`, `12`칸/`D_SE` (`300×300×180` 격자), `50` 걸음 (`24 GB` 안전 여유 실측).
  5. **`VRAM_25x25x30_8C`**: `25×25×30 µm`, `8`칸/`D_SE` (`200×200×240` 격자, 단계 4 축소 판정 상자), `50` 걸음 (`24 GB` 안전 여유 실측).
  6. **`KCOLOR_VRAM_PROBE`**: `25×25×15 µm`, `8`칸/`D_SE` (`200×200×120` 격자)에서 다중장 색 수 `K = 1, 4, 8, 12` 의 실측 VRAM 및 `steps/s` 측정 → Phase 1 `F`-대조용 **`K_safe` 실측 잠금**.

---

## 2. Phase 0 합격 기준 (Phase 1 사전등록 진입 조건)
1. `P0-A0` `--selftest` 전수 PASS, `P0-A1` CPU↔CUDA 정성·정량 정합, `P0-A2` `n_grid=256` 완료 및 VRAM/공극률 영수증 확보.
2. `P0-B` `U8_3D_UNIT` PASS, `S_SOFT` · `S_REAL` 탈압 `U4` 인장 스텝 `0`, 전 항목 비유한값 `0`, OOM `0`.
3. `25×25×15 (8c/12c)` · `25×25×30 (8c)` · `K = 1..12` 실측 VRAM 표 확보 → Phase 1 (`3D 단계 4`) 의 정확한 `GPU·h` 예산과 `K_safe` 를 사후 추정이 아닌 실측으로 확정.
