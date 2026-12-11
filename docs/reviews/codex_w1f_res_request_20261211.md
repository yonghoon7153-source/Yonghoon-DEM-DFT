# Codex 독립 숫자 교차검증 리뷰 요청서 `W1F-RES-1211` — Suyoung 3D MPM Wave 1F (`job 402802` · 9팔 · `w1f_route_ii_bc_v2`) 봉인 결과 검산

- **요청 ID**: `W1F-RES-1211`
- **작성일**: 2026-12-11
- **리뷰 성격**: **독립 숫자 교차검증 (`R1–R6`)** — `docs/data/suyoung_3d_wave1f_20261211/` 에 봉인된 Wave 1F (`job 402802` · 9팔 `AM_3WAY_PASS`) 원시 영수증·사후 분석 JSON 9종·`README.md` 표 전수 및 사전등록 문턱(`docs/reviews/suyoung_3d_wave1f_20261209/preregistration.md` v2) 준수 여부를 독립 재계산으로 검증하고 봉인 확정(`GO / HOLD`)을 판정하라.
- **독립성**: 실무 = AGY 실무 창 (`AGY_HANDOFF-1209_practice_19.zip`) · 반박 = Codex 독립 리뷰 창 (다른 모델 · 독립 환경).
- **바탕 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` afd05b6315a028ad68cbb7a9ecd34b26ff18227c 위에 `AGY_HANDOFF-1209_practice_19.zip` 전 패치(103개)를 적층한 끝 커밋.
- **불변 표지**: `DEVELOPMENT_DATA_ONLY / WAVE1F_M3_8C_ROUTE_II_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `contact_area_role: diagnostic_only` (`contact_area_gated: false`) · 문턱 사후 완화 금지 · 신규 GPU 실행 0건 · 원격 접속 0건 · GitHub push 금지.

---

## 0. 봉인 대상 요약 (`d7f398297` · `docs/data/suyoung_3d_wave1f_20261211/`)

- **잠긴 코드 무변경 확인**:
  - 생산자 3파일 (`return_402802/out/code_manifest.sha256` 3/3 일치): `scripts/suyoung_3d_am_benchmark.py` (sha256 76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de), `scripts/suyoung_3d_stage4_dev.py` (sha256 3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22), `scripts/additives.py` (sha256 e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a).
  - 동결 사후 도구 (`W1F-TOOLS3-1209` GO): `scripts/suyoung_3d_wave1f.py` (sha256 5f69e3a26345e9e5565ef5256740de697a06e5ea7ce3c59a4754aba1105b3a82) 0줄 무변경.
  - Wave 1E 봉인 자산(`docs/data/suyoung_3d_wave1e_ibb_20261208/`), 공유 기록 3종(`CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`), 코팅 Stage 3A/3B 자산 전부 0줄 무변경.
- **공식 3관문 실측 요약 (`README.md` §1)**:
  - **`EVAL_W1F_QS`** (① `8c v0025` vs ② `8c v00125`): 역학 **`GO`** / 수송 **`GO`** (`|ΔΦ| = 0.00276`, `|Δf_AM| = 0.0234`, `rel_τ²_geom16 = 4.784%`, 압력 동등성 최대 `2.997%`; 진단 표지 `ke_sliding_mixed_flag = true`).
  - **`EVAL_W1F_GRID_SHIFT`** (① `8c` vs ③ `10c` vs ④ `8c_shxy` + ⑦ `6c` 보조): 역학 **`GO`** / 수송 **`SCIENTIFIC_HOLD`** (`shift_xy_0125`: `|ΔΦ| = 0.00027`, `|Δf_AM| = 0.0016`, `rel_τ²_geom16 = 1.070%`; `refinement 8c↔10c`: `|ΔΦ| = 0.00809`, `|Δf_AM| = 0.0282`, **`rel_τ²_geom16 = 11.711% ≥ 10.0%`**; 3격자 비 `R = 2.925`).
  - **`EVAL_W1F_SEEDS`** (① `s101` · ⑤ `s202` · ⑥ `s303`): 역학 **`GO`** / 수송 **`GO`** (`Φ = 0.74311 ± 0.01180`, `f_AM = 0.6468 ± 0.1278`, `τ²_geom16 = 5.4255 ± 0.8079`, 기하평균 `5.3868 ×/÷ 1.1564`, 3/3 16오프셋 관통).
- **외부 `.npz` 아카이브 범위 한정**: 8개 M3 `.npz` 상태 파일(`2,238,172,372 B` ≈ `2.08 GiB`)은 git 용량 정책상 리포 밖에 보관되며 `npz_external_manifest.json` 에 8/8 SHA-256 · 9종 BC 일치 · 바닥 관통 0 검산 결과를 기록했다. 본 리뷰에서 원시 `.npz` 바이너리로부터의 `τ²_geom16` · 계층 2 · `r_gb` 재구성은 **`[미확인 · 외부 아카이브]`** 로 표기하고, 리포 내 봉인된 원시 영수증 9건 + 16오프셋 결과 표 + 사후 JSON 9종 간 산술·관문·무결성 일관성을 전수 교차검증하라.

---

## 1. 독립 교차검증 항목 (`R1–R6`)

1. **`R1` (무결성 · 위생 · 코드 핀 · 격리)**:
   - `docs/data/suyoung_3d_wave1f_20261211/SHA256SUMS.txt` **52/52** `sha256sum -c` 일치(자기 해시 제외 확인), `return_402802/out/SHA256SUMS` 47건 중 리포 내 비-`.npz` **38/38** 일치 + `npz_external_manifest.json` 8/8 해시가 `out/SHA256SUMS`·`BRING_BACK.txt`·각 영수증 `state_npz_sha256` 과 1:1 일치.
   - `return_402802/out/code_manifest.sha256` 3/3 vs 리포 내 생산자 3파일 일치, 동결 `suyoung_3d_wave1f.py` 및 Wave 1E / 코팅 / 공유 기록 3종 무변경.
   - 53파일 전수 CR/BOM/개인 경로/계정/IP/금지 문구 0건.
2. **`R2` (`tau2_geom16_all8.json` 순수 산술 재집계 & `W1ES0-P201`)**:
   - `suyoung_3d_wave1f.py` 미사용 순수 산술로 8팔 × 16오프셋 `offsets[*].tau2_bulk_fv` 에서 `tau2_geom16` (기하평균), `tau2_single` (오프셋 0), `cv_pct` (`sd/mean`), `n_percolating`, `n_converged` 를 재계산해 `tau2_geom16_all8.json` 의 `results` 및 `derived` 와 오차 확인.
   - 오프셋 0 (`offsets[0].tau2_bulk_fv`) vs `return_402802/out/w1f_m3_*.json` 의 `voxel_load.tau2_bulk_fv` 8/8 `0.0` 일치 확인, `C1R` (`rel_tau2_diff == 0.0`), `verify_w1f_receipt_integrity` `rc == 0` 재확인.
3. **`R3` (3관문 순수 산술 + 동결 `suyoung_3d_wave1f.py` 독립 재평가)**:
   - 원시 영수증 9건(`return_402802/out/w1f_*.json`) + `tau2_geom16_all8.json` 에서 ① `validate_w1f_arm_receipt` 9/9 오류 0, ② `_check_arm_mechanical` 8/8 오류 0 (목표 도달·유지 말기 25% 압력 오차, `w_ext_hold_over_load` 범위), ③ `EVAL_W1F_QS`, `EVAL_W1F_GRID_SHIFT`, `EVAL_W1F_SEEDS` 를 **순수 산술**과 **동결 `suyoung_3d_wave1f.py` 직접 호출** 양쪽으로 재산출해 봉인된 `eval_w1f_*.json` 3종과 1:1 일치 확인.
   - 특히 `EVAL_W1F_GRID_SHIFT` 의 `ref:rel_tau2_geom16 = 0.11711 >= 0.1` → `SCIENTIFIC_HOLD`, `shift_xy_0125` `rel_tau2_geom16 = 0.01070`, `report_only_6c_R` (`2.7837 / 3.1667 / 2.9247`), `EVAL_W1F_SEEDS` 평균/SD/기하평균/기하표준편차 인자 일치 확인.
4. **`R4` (보고 전용 진단 4종 재검산)**:
   - `arm0_gpu_bitcheck_vs_w1e.json`: 원시 `return_402802/out/w1f_gpu_bitcheck_legacy_8c_s101.json` vs Wave 1E 봉인 `docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/out/w1e_m3_mu25_v0025_8c_s101.json` 직접 대조(`tau2_rel_diff_pct = 0.272461%`, `pack_sha256` 일치).
   - `arm8_mu00_and_q2_lid_diag.json`: 원시 `trace` 에서 `analyze_lid_spikes_split(..., n_perm=2000, rng_seed=0)` 재실행해 9/9 팔 Q2 수치 및 `arm8_vs_arm1` 차이 재현 확인.
   - `layer2_coverage_interface_all8.json` Layer 1 항목 vs 원시 영수증 `voxel_load/unload` 일치 및 `contact_area_role == "diagnostic_only"`, `contact_area_gated == False` 표지 확인; `analyze_state_rgb_12cases.json` 12건 관통·수렴·`r_gb=0` 대조.
5. **`R5` (`README.md` 표·산술·규약 문구 전수 대조)**:
   - `README.md` 의 실행 시간 합(`109,663 s`, `30.46 GPU-h`, `sacct` `57,327 s`, `1.91×`), 9팔 표 전 셀, 12건 `r_gb` 표, 계층 1/2 표, Q2 표, 본문 범위 숫자 전수 일치 확인.
   - 필수 한정 표지(`DEVELOPMENT_DATA_ONLY`, `physics_result: false`, `stage3_go: false`, `three_dimensional_go: false`, `z_alignment_tested: false`, `contact_area_role: diagnostic_only`, 2D SEM 직접 비교 금지, `SCIENTIFIC_HOLD` 문턱 무변경) 누락 0건 확인.
6. **`R6` (봉인 확정 판정 및 차기 Wave 1G 검토 메모)**:
   - `docs/data/suyoung_3d_wave1f_20261211/` 봉인 확정(`GO / HOLD`)을 판정하고, 차기 수송 수렴 단계(예: `10c` 기준 + `12c` 1팔 확인)로 넘어가기 전 기록해야 할 알려진 한계(P2/P3)를 정리하라.

---

## 2. 금지 및 산출물 규칙

- **절대 미열람**: `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 트랙 B 12-07 54런 결과.
- **실행 범위**: 읽기 전용 무결성·숫자 교차검증 및 동결 도구 재평가만 수행(신규 GPU 실행 금지 · 원격 접속 금지 · 실무 원본 리포 무변경 · GitHub push 금지).
- **인계 ZIP**: `CODEX_W1F-RES-1211_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) — 저장소 밖 폴더에 저장하고 전체 절대 경로·크기·SHA-256·`stable patch-id`·판정 한 줄을 회신한다.
