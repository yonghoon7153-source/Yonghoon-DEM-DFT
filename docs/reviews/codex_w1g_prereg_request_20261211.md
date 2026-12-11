# Codex 독립 사전등록 리뷰 요청서 `W1G-PREREG-1211` — Suyoung 3D Wave 1G (`10c ↔ 12c` 수송 수렴 및 `10c` 재자격) 사전등록 v2 검토

- **요청 ID**: `W1G-PREREG-1211`
- **작성일**: 2026-12-11
- **리뷰 성격**: **사전등록 방법론·수치·자원·규약 독립 반박 (`P1–P6`)** — 1저자가 `W1G-Q1`–`W1G-Q5` 를 *"권고대로"* 비준한 Wave 1G 사전등록 v2 (`docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md`) 가 **도구 구현(`scripts/suyoung_3d_wave1g.py`, 시험 먼저) 착수**에 적합한지 독립 검증하고 `GO / HOLD` 를 판정하라. (본 리뷰는 GPU 발사 승인이 아니다.)
- **독립성**: 실무 = AGY 실무 창 (`AGY_HANDOFF-1209_practice_21.zip`) · 반박 = Codex 독립 리뷰 창 (다른 모델 · 독립 환경).
- **바탕 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` afd05b6315a028ad68cbb7a9ecd34b26ff18227c 위에 `AGY_HANDOFF-1209_practice_21.zip` 전 패치(113개 · 기존 리뷰 `24/24` `stable patch-id` 보존)를 적층한 끝 커밋.
- **불변 표지**: `DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `contact_area_role: "diagnostic_only"` (`contact_area_gated: false`) · 신규 GPU 실행 0건 · 원격 접속 0건 · GitHub push 금지.

---

## 0. 심사 대상 및 불변 격리

- **심사 대상**: `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md` (v2 비준본).
- **불변 격리 (0줄 무변경)**: 잠긴 생산자 3파일(`scripts/suyoung_3d_am_benchmark.py` 76d0cf3a..., `suyoung_3d_stage4_dev.py` 3556aa8f..., `additives.py` e2278250...), 동결 `scripts/suyoung_3d_wave1f.py` (5f69e3a2...), Wave 1E/1F 봉인 자료, 코팅 Stage 3A/3B 자산, 공유 기록 3종(`CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`).

---

## 1. 독립 반박 항목 (`P1–P6`)

1. **`P1` (잠긴 생산자 `10c` · `12c` 수치·제약 직접 대조)**:
   - 잠긴 생산자 `scripts/suyoung_3d_am_benchmark.py` (`76d0cf3a...`) 에서 `prepare_shifted_3way_initial_state`, `compute_3way_physical_clock_schedule`, `validate_bc_modes`, `resolve_k_floor`, `estimate_vram_bytes`, `_solve_tau2_fv_numpy` 를 직접 확인해 v2 §2-1 표의 모든 수치(`10c`/`12c` 격자, 입자 수, `k_floor = 5/6`, `z_floor_box = 0.025`, `dt`, `hold_steps_eff = 825/990`, `t_hold_phys` 목표/실효, `max_unload_steps_eff`, `vram_est = 5.234 / 8.991 GB`, `maxiter = 5000`, `pack_sha256` 3종)가 오차 0으로 일치하는지 검증하라.
   - `12c` 에서 잠긴 생산자 코드 내 숨은 결함(예: `int32` 인덱스 오버플로, `gpu_mem_gb = 18.0` 충돌, `k_floor = 6` 부동소수 오차, `r_gb = 10.8 / 36.0` 산술, `max_load_steps = 600,000` 의 궤적 비영향성)이 없는지 확인하라.
2. **`P2` (Wave 1F ③ `G0` 읽기 전용 재사용 3중 SHA-256 핀 및 격리 타당성)**:
   - v2 §1-1 의 Wave 1F ③ (`w1f_m3_mu25_v0025_10c_s101`) 3중 SHA-256 핀(영수증 `496f5f2c...`, `tau2_geom16_all8.json` `1c00450f...`, 외부 `.npz` `0d6edd8d...`)이 실제 봉인본 `docs/data/suyoung_3d_wave1f_20261211/SHA256SUMS.txt` 및 `npz_external_manifest.json` 과 1:1 일치하는지 대조하라.
   - `G0` 가 Wave 1F `label` (`WAVE1F_M3_8C...`) 및 `max_load_steps = 480,000` (실제 `steps_load = 204,560`) 을 가지므로, 평가기 화이트리스트 설계에 재사용으로 인한 누락·위조 구멍이나 GPU 비결정성 편향 리스크가 있는지 반박하라.
3. **`P3` (관문 수식·문턱·AND 규약·실패 대응 완전성)**:
   - `EVAL_W1G_REFINE_10C_12C` (2시드 엄격 AND), `EVAL_W1G_QS_10C`, `EVAL_W1G_SHIFT_10C`, `EVAL_W1G_SEEDS_10C` 의 모든 문턱·열명·분모·`C1R` 적용 대상(`G0–G3` 전 4팔)·`SE+AM` 바닥 허용치(`≥ 바닥면 − 0.6 dx`)·재접촉 규칙 `(나)` 가 Wave 1F (`scripts/suyoung_3d_wave1f.py` `5f69e3a2...`) 및 `W1F-RES-1211` R6 권고와 모순·모호성 없이 일치하는지 검증하라.
   - Stage 1 `SCIENTIFIC_HOLD` 시 즉시 중단 및 `12c` 입자→`10c` 복셀 CPU 분해 진단 규약에 논리적 결함이 없는지 검토하라.
4. **`P4` (시간·디스크·`12c` CPU RAM OOM 예산 타당성)**:
   - Wave 1F 실측(`6c 3,444 s`, `8c 9,597 s`, `10c 23,792 s`, `8c s202/s303/v00125/shxy`)으로부터 v2 §2-2 의 `steps_load` · GPU 시간 · `.npz` 크기 · `12c` CPU RAM (`dx/2` 부셀 + 희소 CG) 예산을 독립 검산하고, Slurm `--time=36:00:00` 및 `--mem` 요구에 과소 추정이 없는지 확인하라.
5. **`P5` (`W1F-05/06` 예방 · 공개 위생 · 격리)**:
   - v2 §4 의 보고 전용 계층 2 수록/미수록 경계(`W1F-05` 예방) 및 비식별 범용 러너 요구사항(`W1F-06` 예방)이 구현 전 계약으로 충분히 명확한지 확인하라.
   - v2 문서 자체의 CR/BOM/별칭/개인 경로/금지 문구 0건 및 잠긴 자산·공유 기록 3종 무변경 확인.
6. **`P6` (최종 판정)**:
   - Wave 1G 사전등록 v2 에 기반해 **시험 먼저 `scripts/suyoung_3d_wave1g.py` + 비식별 실행 블록 구현 착수(`GO / HOLD`)** 를 판정하라 (실제 GPU 발사 승인 아님).

---

## 2. 금지 및 산출물 규칙

- **절대 미열람**: `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 트랙 B 12-07 54런 결과.
- **실행 범위**: 읽기 전용 코드·수치·문서 검토 및 경량 CPU 초기상태/시계 확인만 수행(신규 GPU 실행 금지 · 원격 접속 금지 · 실무 원본 리포 무변경 · GitHub push 금지).
- **인계 ZIP**: `CODEX_W1G-PREREG-1211_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) — 저장소 밖 폴더에 저장하고 전체 절대 경로·크기·SHA-256·`stable patch-id`·판정 한 줄을 회신한다.
