# Codex 독립 초소형 최종 종결 재확인 리뷰 요청서 `COAT3B-IMPL4-1211` — Stage 3B-0 (`IM-02·05`) + Stage 3B-1 (`IM-03` · 1저자 재비준 `IM07-Q1`) + 비차단 `I3-N01/N02` 전수 마감 (`94/94 OK`)

- **요청 ID**: `COAT3B-IMPL4-1211`
- **작성일**: 2026-12-11
- **리뷰 성격**: **초소형 최종 종결 재확인 (`F1–F6`)** — 직전 Codex Ultra 독립 리뷰 **`COAT3B-IMPL3-1211`** (`7/11 CLOSED`: `IM-01·04·06·08·09·10·11`, 잔여 4 P1: `IM-02·03·05·07` + 비차단 2 P2: `I3-N01·N02`) 에서 지적된 모든 잔여 항목과 2026-12-11 1저자 재비준 결정(`IM07-Q1`: 벡터 변위 사다리꼴 적분 채택 + Codex C5 한정 문구 전면 반영)을 **신규 선형 커밋 3건**으로만 마감했다(기존 커밋 amend·rebase 0건).
  - **분리 판정 요청**: ① **Stage 3B-0 본 발사 준비 (`GO / HOLD`)** (`IM-02 · IM-05` 폐쇄 확인) 와 ② **Stage 3B-1 구현 준비 (`GO / HOLD`)** (`IM-03 · IM-07 [IM07-Q1 재비준 반영]` 폐쇄 확인) 을 각각 독립 판정하라.
- **독립성**: 실무 = AGY 실무 창 (`AGY_HANDOFF-1209_practice_18.zip`) · 반박 = Codex 독립 리뷰 창 (다른 모델 · 독립 환경).
- **바탕 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` afd05b6315a028ad68cbb7a9ecd34b26ff18227c 위에 `AGY_HANDOFF-1209_practice_18.zip` 전 패치(101개)를 적층한 끝 커밋.
- **불변 표지**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · Stage 3A-0 `3A0_HOLD (NOT_MET)` · Stage 3A-1 11팔 `3A1_PASS` · Stage 3A-1 보강 `3A1_SUPP_HOLD` 영구 보존 · `C3-11` 실물 `W_ad` 환산 `[미확인]` · 신규 7원판 생산 실행 0 건 · 원격 접속 0 건 · GitHub push 금지.

---

## 0. `practice_17` (`84a6ecf92`) 이후 신규 선형 커밋 4건 (잠금 자산·공유 기록 3종 0줄 무변경)

1. **`a4bb6793d`** — Codex Ultra 리뷰 **#21/21** `COAT3B-IMPL3-1211` 반입 (`CODEX_COAT3B-IMPL3-1211_review.zip`, sha256 7dbd0f15f585e08726c0be5d4b761e95bfc47f95536d6c89ae43e1c26254a772, `stable patch-id` dae2785b7d6224ae679eb4a3cfc7215b28a8d2b4 보존).
2. **`d6fc57ca2`** — **시험 먼저** `scripts/test_coating_mpm_stage3b.py`: `test_COAT3B_IMPL3_1211_final_closure_counterexamples` (`IM-02` `−0.20·Δt`/`−0.249·Δt` 및 숫자 문자열·`10**310`, `IM-03` `--run-3b1` 선결 `OverflowError`/`ValueError` 및 `bad_lock` 기존 `PASS` 교체, `IM-05` `physics_result=True` / `gates.G3B0-L=False` 번들 차단, `I3-N01`·`I3-N02`, `IM07-Q1` 재비준 단언) 추가(구현 전 **`FAIL`** 확인).
3. **`bc248b6cb`** — **최종 마감 구현 (`v2.3.2` · `94/94 OK` · `-W default` 경고 `0`)**:
   - `docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md` (sha256 43fbf80ab94186aa9c76ae979e6153e4156df042d5776785837d897fd39b450c)
   - `scripts/coating_mpm_stage3b.py` (sha256 b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31)
   - `scripts/test_coating_mpm_stage3b.py` (sha256 d5420c356c7d8ba2b2ca12486859e7069b6ae4c6d32b31ca3b889e89c8b896e6)
   - `scripts/make_coating_stage3b0_block.py` · `docs/reviews/coating_stage3b0_run_20261210/{s3b0_run.sh, s3b0_block.txt (30,024 B, md5 a102367f45fb54b727fed4a92ce48788), README.md}`
4. 본 요청서 `COAT3B-IMPL4-1211` 및 31번째 UTC 인계 메모 커밋. *(참고: 직전 `practice_17` ZIP 외부 `SHA256SUMS.txt` 에서 하위 동명 `SHA256SUMS.txt` 3개가 빠졌던 점도 `practice_18` 패키저에서 최상위 1개만 제외하도록 정정 완료.)*

---

## 1. 잔여 4 P1 + 비차단 2 P2 처분 대조표 및 재확인 항목 (`F1–F6`)

| 항목 | 등급 | 대상 | 핵심 수정 및 실무 재현 결과 | Codex 재확인 (`F1–F6`) |
|---|---|---|---|---|
| **`IM-02`** | P1 | **3B-0** · 공통 | ① `_safe_finite_float` / `_safe_exact_int` 가 변환 전 JSON 숫자형(`int`/`float`, `bool` 제외)만 허용하고 숫자 문자열(`"0.01"`, `"34656"`) 및 `OverflowError`(`10**310`)를 예외 없이 거부.<br>② `TIME_STEP_FP_TOL = 1e-9` 명시 잠금(7팔 순차 누적 `sim_time += dt_ph` 최대 반올림 오차 `1.17027e-11` 대비 `> 85×` 여유, `−0.20·Δt ≈ 5.99e-5`·`−0.249·Δt` 확실 차단). `gate3.py` 변이·`launcher3.py` `postcheck` (`exit_minus_0.2dt`, `exit_minus_1dt`, `numeric_text_v`) 전부 `3B0_HOLD` / 캐시 거부 / `bundle rc = 2`. | **`F1`**: `−0.20·Δt`, `−0.249·Δt`, 숫자 문자열(`com_v`/`time`/`step`), `10**310` 이 캐시·평가·반환에서 전원 거부되고 `±2e-11` 순차 누적 오차는 통과함 확인 |
| **`IM-05`** | P1 | **3B-0** · 블록 | `verify_stage3b0_summary_consistency(summary, recomputed)` 신규 추가 후 `s3b0_run.sh` `do_bundle` 압축 **전·후** 모두 호출: `registration`/`label`/`study_scope`/`design_decision_note`, `physics_result is False`/`stage3_go is False`/`three_dimensional_go is False`, `verdict == recomputed.verdict`, 3관문(`G3B0-L/NEG/C`) 엄격 `bool` 일치, `recomputed.gates["G3B0-L"] is True` 강제. `launcher3.py` 양 환경(`local`/`slurm`) `postcheck` 5/5 (`contradictory_flag`, `contradictory_gates`, `exit_minus_0.2dt`, `exit_minus_1dt`, `numeric_text_v`) 전부 `rc = 2`, 정상 7팔·유효 HOLD `rc = 0`, `quota_matrix` 11/11, 중립 tar·별칭 0·`md5 a102367f45fb54b727fed4a92ce48788`. | **`F2`**: `launcher3.py` 양 환경에서 `physics_result=True` 및 `gates.G3B0-L=False` 단일 변조의 압축 전·후 `rc = 2` 거부 및 정상 7팔/유효 HOLD/부분 반환 유지 확인 |
| **`IM-03`** | P1 | **3B-1** · 공통 | ① `--run-3b1` 의 `base_3b0` 로드 및 선결 `evaluate_stage3b0_suite(base_3b0)` 호출을 `try/except` 안으로 이동 + `_safe_finite_float` 의 `OverflowError` 포착.<br>② `LOCKED_STAGE3A_SHA256` 불일치 시 `--run-3b0`/`--run-3b1` + `--out` 경로에서 기존 `PASS` 를 `3B0_HOLD`/`3B1_HOLD` (`reason = "LOCKED_STAGE3A_SHA256_MISMATCH"`) 로 원자 덮어쓰기 후 `rc = 2`. `gate3.py` `publication` 11/11 전원 `prior_pass_retained = False` · 워커 호출 0회(워커 예외 주입 2건 제외). | **`F3`**: `sweep_prereq_overflow`, `sweep_prereq_exception`, `base_bad_lock`, `sweep_bad_lock` 포함 11/11 게시 경로에서 기존 `PASS` 잔존 `0` 확인 |
| **`IM-07`** | P1 | **3B-1** 한정 | **1저자 `IM07-Q1` 재비준 확정 (`2026-12-11` · `v2.3.2` §4 `T_3B3(a)` & §6 기록)**: 주 보고를 실제 P2G 적용력 기반 **2D 벡터 변위 사다리꼴 적분 `−Σ 0.5·(F_coh_applied^(k) + F_coh_next_reconstructed^(k+1))·v^(k+1) Δt`** (`coh_work_formula = "v232_ratified_vector_trapezoidal_p2g_applied"`, `im07_status = "RATIFIED_IM07_Q1_VECTOR_TRAPEZOIDAL_20261211"`) 로 승격. Codex C5 권고문 4항목 전부 반영: ① 종점력 재구성(`0.0` 차이)·사건 처리 범위(`δ_c=0`, `δ_0`, 제하, `δ_f`, 원판 이탈) 명시, ② Stage 3A `T_AD2` 스칼라 `Δδ` 적분과의 기하 곡률 차이 명시, ③ 제하 항 및 `δ=0` 통과·실제 할선 `ΔT` 기반 5성분 분해 정정, ④ 12c `900 / 1,800 / 3,600` 걸음 결과(`+0.009958% → +0.002787% → −0.000080%`)를 **3수준 오차 감소 확인**으로 엄격 한정(2차 수렴 실증 단정 금지) + L1408 주석 갱신 + 기존 v2.2 좌끝점·평균속도 진단 보존 + 절제 2종 `0.0` / `100%`. | **`F4`**: `v2.3.2` 명세·코드 일치, 12c 3수준 오차 감소(`+0.009958% → +0.002787% → −0.000080%`), 절제 2종 `100%`, Codex C5 한정 문구 반영 확인 |
| **`I3-N01` · `I3-N02`** | 비차단 P2 | 공통 | `I3-N01`: `_verify_finite_gl` 에서 종합 등록 잔차와 `max(step, cum)` 의 **양방향 상대 일치(`1e-12`)** 강제(`9e-13` 상향 및 `8e-16` 하향 모두 `3B0_HOLD`; 참고로 구 `gate3.py` L234 `registered_1e-12` 는 성분은 `2e-16` 둔 채 종합만 `1e-12` 로 바꾼 구픽스처라 이제 정상 거부됨).<br>`I3-N02`: `min_am_jn_node_raw` 존재 시 비음수 및 `min_am_jn_node` 와 상대 `1e-12` 일치 강제(`raw_consistency.py` `inconsistent_alias` → `3B0_HOLD`). | **`F5`**: `aggregate_larger_than_both_components`, `aggregate_smaller_than_one_component`, `raw_consistency.py` 3건 모두 기대 판정 확인 |

- **`F6` (비회귀 · 잠금 보존 · 분리 판정)**: 잠긴 상류 7소스 + Stage 3A/2C/2B + 봉인 데이터 3트리 + 과거 요청서 + 공유 기록 3종 무변경, 전체 **`94/94`** 코팅 회귀(`-W default` 경고 0), `IM-01·04·06·08·09·10·11` 비회귀 확인 후 **Stage 3B-0 본 발사 준비 (`GO / HOLD`)** 와 **Stage 3B-1 구현 준비 (`GO / HOLD`)** 를 독립 판정하라.

---

## 2. 금지 및 산출물 규칙

- **절대 미열람**: `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 트랙 B 12-07 54런 결과.
- **실행 범위**: 초소형 종결 재확인(`F1–F6`), 단위시험 및 반례 스크립트, 가짜 Slurm/로컬 샌드박스 E2E 만 수행(신규 7원판 생산 본 런 금지 · 원격 서버 접속 금지 · 실무 원본 리포 무변경 · GitHub push 금지).
- **인계 ZIP**: `CODEX_COAT3B-IMPL4-1211_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) — 저장소 밖 폴더에 저장하고 전체 절대 경로·크기·SHA-256·`stable patch-id`·분리 판정 한 줄을 회신한다.
