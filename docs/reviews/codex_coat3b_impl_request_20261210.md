# Codex 독립 반박 리뷰 요청서 `COAT3B-IMPL-1210` — Stage 3B v2.1 7원판 구현 (`T_3B1..T_3B8`) 및 비식별 `3B-0` 실행 블록 검증

- **요청 ID**: `COAT3B-IMPL-1210`
- **작성일**: 2026-12-10
- **리뷰 성격**: **구현 · 단위시험 · 실행 블록 독립 반박 리뷰** — 1저자 비준 완료된 Stage 3B v2.1 사전등록 (`docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md`, Codex `COAT3A1-3BV21-1210` **`GO`** [`5/5 CLOSED`]) 에 따라 시험 먼저(`f3cc42638`) → 구현(`9bbdbdb57`)으로 작성한 7원판 클러스터 솔버·평가기·비식별 `3B-0` 실행 블록의 **Stage 3B-0 (7팔) 본 발사 준비 적합성**을 독립 반박·검증한다.
- **독립성**: 실무 = AGY 실무 창 (`AGY_HANDOFF-1209_practice_14.zip`) · 반박 = Codex 독립 리뷰 창 (다른 모델·독립 환경).
- **바탕 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` `afd05b6315a028ad68cbb7a9ecd34b26ff18227c` 위에 `AGY_HANDOFF-1209_practice_14.zip` 전 패치(84개)를 적층한 끝 커밋.
- **불변 표지**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · Stage 3A-0 `3A0_HOLD (NOT_MET)` · Stage 3A-1 11팔 `3A1_PASS` · Stage 3A-1 보강 `3A1_SUPP_HOLD` 무변경 보존 · `C3-11` 실물 `W_ad` 환산 `[미확인]` · 신규 7원판 생산 실행 0 건 · 원격 접속 0 건 · GitHub push 금지.

---

## 0. `practice_13` (`bdbf960cf`) 이후 변경 내역 (커밋 5건 · 잠긴 상류 코드/봉인 데이터/공유 기록 3종 0줄 무변경)

1. **`ec4d03b9f`** — Codex 종결 재확인 리뷰 **#18/18** `COAT3A1-3BV21-1210` (`GO` · `5/5 CLOSED`) 반입 (`CODEX_COAT3A1-3BV21-1210_review.zip`, sha256 ff9dde8c35e7b02a40465a2a33ae84c72b6d0360286d3778120f3b3935150b9a, `stable patch-id` fb5f7cf24b5ec9a0929d4ee4abb16a7018dc2388 보존).
2. **`37c47dc59`** — `docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md` 에 1저자 `3B-Q1..Q5` 비준 완료 (`2026-12-10 · "비준 · 권고대로"`) 및 직전 Codex 비차단 정정(`G3B0-FAIL` → `3B0_PASS` 표기 통일) 반영.
3. **`f3cc42638`** — **시험 먼저** 커밋 `scripts/test_coating_mpm_stage3b.py` (`T_3B1..T_3B8`; 구현 전 실행 시 `T_3B1..T_3B7` 7건 `ModuleNotFoundError`, `T_3B8` 잠긴 상류 무변경 1건 `ok` 확인).
4. **`9bbdbdb57`** — Stage 3B v2.1 구현 + 테스트 픽스처 3건 보정 + 비식별 `3B-0` 실행 블록:
   - `scripts/coating_mpm_stage3b.py` (sha256 0aaa57076e54dd5296d0c3dcb64935c00b0c3fc6ae4c5821a5c2be5beebbc2e7):
     - `build_stage3b_cluster_geometry(seed, cells)`: `AM_CENTER = (0.50, 0.220)`, `x_shift_phys = 0.0`, `dy_lift = +0.0030`, 원판별 독립 정수 4-이웃 `∂Ω_0,d`, `18/24/36c` `s202/s101` `t = 0` AM/날 `1.5h` 헤일로 `0`, `φ_b = 0.0`, 21쌍 거리 불변.
     - `build_stage3b_phases(dt_eff)`: 단계별 `ceil(T_k / dt_eff)` (`34,656 / 69,310 / 23,105 / 46,208 / 103,965`).
     - `_run_multifield_7disk_core`: Stage 2C `F` 다중장 + `legacy_node` SE–AM + `C3-07` **P2G 약형(weak-form) 계면 점착력 전달**(`mom_p += weights * dt * f_coh`, `W_ad = 0` 시 Stage 2C `F` 12c 100걸음 `trace_sha256` 비트 완전 일치) + 확장 장부(`w_se_se` 포함 `sum_pos_subproj == 0`, `id_res ≤ 1e-12`, `cum_E_exit`) + `RELEASE/HOLD_FREE` 개별 원판 격리(`ΔE_exit,d = KE_apic,d + U_el,d + E_coh,d`, 아핀 이중계산 `0`) & `PINCH/DWELL` 이탈 시 즉시 `DOMAIN_EXIT_PINCH/DWELL` 중단 + 원형 `±180°` 이음매 병합 `compute_occupied_angular_coverage_deg` + `5 T_1` 꼬리 창 중앙값 `bar_θ_react_total` + `am_jn_node` vs `j_bn` 분리 + `C3-09` 고정 창 `W = 10 T_1` (`W/2, W, 2W`).
     - `check_c307_section3_6_normals` (`C3-07 §3-6` · `V2-B01`): 원/평면 해석 법선 `0.0°`, 12c 정지 2원판 `GapProjector` 질량 기울기 법선 오차 `max = 2.4374° ≤ 5.0°` (`0/22.5/30/45°`), `μ = 0` 대칭 접선 비율 `≤ 8.06e-16` 및 이격 시 충격량 `0.0`, 전원 `dKE ≤ 0`.
     - `check_c307_section3_5_uniaxial_block` (`C3-07 §3-5`): 동일 P2G 약형 점착 전달을 사용한 3격자(`12/18/24c`) 일축 인장 블록(`σ → 0.85 σ_c`)에서 내부 응력 요동 `std/mean` 단조 감소(`0.00394 → 0.00212 → 0.00185`), 이웃 간격 `0.5024 h ≤ 2h`, 내부 빈 셀 `0`, 그리고 `1.35 σ_c` 파단 시험에서 계면 단독 파단(`100%` 바닥 파단 · 내부 간격 `≤ 2h` · 빈 셀 `0`) 확인.
     - `build_stage3b0_specs` (7팔) · `build_stage3b1_specs` (9팔, `max n_sub = 2`, 조건부 `W1e4` `n_sub = 3`) · `evaluate_stage3b0_suite` (`3B0_PASS ⇔ G3B0-L ∧ G3B0-NEG ∧ G3B0-C`, `|x_DT2|` 분모) · `evaluate_stage3b1_suite` (전면 `NaN`/`None`/미지 범주 fail-closed · `allow_nan=False`) · `run_stage3b_dry_timing` (`V2-B02` 2단계 비접촉+접촉 건식 벤치마크).
   - `scripts/test_coating_mpm_stage3b.py` 픽스처 3건 정정: `T_3B1` (`n_steps_override=25` → 4단계 합 정확 100걸음 · `trace_sha256` 일치), `T_3B3` (450걸음 압입·250걸음 해제·180걸음 자유유지로 실제 `contacted > 0`, `active_coh > 0`, `cum_D_coh > 0` 실구동), `T_3B7` (최우측 원판 수평 `+15.0` 추진으로 날 충돌 없이 `RELEASE` 부분 이탈·`PINCH` 중단 검증) 및 `T_3B6` 금지 별칭 비문자열 생성.
   - `scripts/make_coating_stage3b0_block.py` 및 `docs/reviews/coating_stage3b0_run_20261210/{s3b0_run.sh, s3b0_block.txt, README.md}` (`V2-A02` 완전 비식별 — `RUN_MODE=local|slurm`, `HOST_ROLE=cpu_workstation|cpu_cluster`, `env_host.json`, `SHA256SUMS.txt` 자기 해시 제외, 21개 파일 SHA-256 핀, `s3b0_block.txt` md5 `435bd25193ab41a0b01ab9ab2c0e65dc`, 본문 `!` 0건 · 장비 별칭 0건).
   - 실무 검증 요약: 전체 코팅 테스트 스위트 **`87/87 OK` (`-W default` 경고 `0`)** + 가짜 Slurm E2E (`check`, `start`, `sbatch` 문법, `cpu-60` 쿼터 초과 `rc = 2`) 통과.
5. 본 요청서 및 27번째 UTC 인계 메모 커밋.

---

## 1. 독립 반박 핵심 질문 (`I1–I6`)

- **`I1` (비회귀 · 시험 먼저 · 잠금 무결성)**:
  1. 잠긴 7개 상류 소스 + `coating_mpm_stage3a.py` (`4a06dcd7...`) + `coating_mpm_cluster_stage2c.py` + `coating_mpm_cluster_stage2b.py` + 봉인 데이터(`coating_stage3a0_20261207/`, `coating_stage3a1_20261210/`, `coating_stage3a1_supp_20261210/`) + 공유 기록 3종이 0 바이트 무변경인가?
  2. 시험 먼저 커밋(`f3cc42638`)과 후속 픽스처 보정(`9bbdbdb57`)의 타당성, 그리고 `T_3B1` (Stage 2C `F` 12c 100걸음 비트 완전 일치) 및 기존 코팅 단위시험 전원 통과를 직접 재현 확인하라.
- **`I2` (P2G 약형 점착력 전달 · `C3-07 §3-5` & `§3-6` 물리 건전성)**:
  1. Stage 3B 가 채택한 P2G 약형 점착력 전달(`mom_p += weights * dt * f_coh`)이 `W_ad = 0` 에서 1비트도 영향을 주지 않으면서, `W_ad > 0` 에서 확장 에너지 장부(`id_res ≤ 1e-12`, `D_xfer ≥ 0`, `D_pl ≥ 0`, `D_coh ≥ 0`, `sum_pos_subproj == 0`)와 `C3-07 §3-5` 3격자 일축 인장 안정성(`std/mean` 단조 감소 · 계면 단독 파단)을 진정으로 만족하는지 감사하라. *(특이 사항·잠재 한계: Stage 3A-1 단일 원판의 post-G2P 점착 전달과의 차이나, 격자 질량 확산에 따른 실효 점착 강성·`T_coh` 보수성 여부, 또는 `W_ad > 0` 1-DOF/단일원판 당김 일 보존 여부도 비판적으로 점검하라.)*
  2. `check_c307_section3_6_normals` 가 `V2-B01` 요구사항(해석 법선 · 12c 정지 2원판 질량 기울기 `≤ 5°` · `μ = 0` 무접선 이동 · 6° 반례 거부)을 실질적으로 검증하며 빈틈이 없는지 점검하라.
- **`I3` (부분 `DOMAIN_EXIT` 개별 원판 격리 · `E_exit` 장부 · `GapProjector` 경계 슬라이싱)**:
  - `_isolate_exited_disks()` 가 `RELEASE/HOLD_FREE` 중 1개 이상 원판 이탈 시 `se_ids`, `boundary` (`owners`, `positions`, `groups`), `coh_*`, `active_pairs` 를 정확히 슬라이싱·재매핑하고, `ΔE_exit,d = KE_apic,d + U_el,d + E_coh,d` (아핀 이중계산 `0`) 로 `id_res ≤ 1e-12` 를 유지하며, `PINCH/DWELL` 이탈 시 즉시 중단하는지 다중 이탈/전원 이탈/점착 활성 상태 이탈 등 엣지 케이스까지 반박 점검하라.
- **`I4` (관측량 · `evaluate_stage3b0_suite` · `evaluate_stage3b1_suite` fail-closed 감사)**:
  - `compute_occupied_angular_coverage_deg` (원형 이음매 · 다중 군집 · 360° 극단), `L_c^jn_total` / `L_c^θ_total` / `Λ_jn` / `Λ_θ`, `p_bn` 정규화(`sigma_y * D_SE * 3.0`), `C3-09` 고정 창 `W = 10 T_1`, `evaluate_stage3b0_suite` (`L ∧ NEG ∧ C` · `|x_DT2|` 분모 · `NaN`/`None`/미지 상태 거부), `evaluate_stage3b1_suite` (`G3B1-LEDGER/SIGMA/DT36/MONO`, `T_coh/dt_eff ≥ 20`, 조건부 `W1e4` 플래그) 에 우회·누락·크래시 구멍이 있는지 변이 반례로 감사하라.
- **`I5` (비식별 `3B-0` 실행 블록 `s3b0_run.sh` · `s3b0_block.txt` · `V2-A02` 위생)**:
  - `make_coating_stage3b0_block.py --check` / `--make-code-tgz`, `local` 및 가짜 Slurm `slurm` 모드 E2E (`check`, `start` 2플래그 거부, `sbatch` 생성·문법, 쿼터 초과 거부, `bundle` → `SHA256SUMS.txt` 자기 제외 `sha256sum -c` 통과, `env_host.json` 비식별 `host_role` + `nproc_count` + `os_cpu_count`), 그리고 신규 파일 전체의 `V2-A02` 위생(장비 별칭·사적 경로·금지어 `0` 건)을 확인하라.
- **`I6` (발사 준비 판정)**:
  - Stage 3B-0 (7팔 `W_ad = 0`) 실행 블록의 **`cpu_cluster` 또는 `cpu_workstation` 건식 실측(`dry-bench`) + 1저자 발사 `GO` 진입** 적합성을 `GO / 조건부 GO / HOLD` 로 판정하고(최종 발사 승인 및 DFT 사전 알림은 1저자 몫), `3B-1` 진입 전 보완 사항이 있다면 `3B-0` 차단 여부와 분리해 명시하라.

---

## 2. 금지 및 산출물 규칙

- **절대 미열람**: `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 트랙 B 12-07 54런 결과.
- **실행 범위**: 단위시험 · 반례/변이 스크립트 · 짧은 12c/dry-bench 검증 및 가짜 Slurm/로컬 샌드박스 E2E 만 수행한다(신규 7원판 생산 본 런 금지 · 원격 서버 접속 금지 · 실무 리포 무변경 · GitHub push 금지).
- **인계 ZIP**: `CODEX_COAT3B-IMPL-1210_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) — 저장소 밖 폴더에 저장하고 전체 절대 경로·크기·SHA-256·`stable patch-id`·판정 한 줄을 회신한다.
