# 사전등록 — 수영 2D Step A-2C (`DEVELOPMENT_LOAD_SENSITIVITY` · 19팔 개정판)

- **작성일**: 2026-12-03 (`Codex audit_prelaunch_hit2_1203`의 `A-01`, `A-02`, `A-03`, `X-01` 전수 반영)
- **지위**: **`DEVELOPMENT_DATA_ONLY / DEVELOPMENT_LOAD_SENSITIVITY`**
  - `physics_result = false`, `slim_3b_n64 = true`, `full_memo32_stage3_complete = false`, `stage3_go = false`, `three_dimensional_go = false`
- **선행 고정 근거**:
  - Byte-pinned 7개 원천 + 드라이버 2종 무변경 검증 (`verify_pinned_drivers`):
    - `docs/reviews/suyoung_next_registrations_20261125/driver/driver.py`: `d45c53f5d8dd43e629fa97eb322cb97446ba894d96c900c4e8976514217d3179`
    - `scripts/suyoung_planA_step2_driver.py`: `c2c33832797305891499e252922c643c16e083717adeb5906d96860e456cb9f8`
  - 100-스텝 교차머신 정합 게이트(`REF_S100`, 허용오차 `<= 1e-12`) 통과 후 본팔 실행.

---

## 1. 이 팩이 답할 수 있는 질문과 금지 주장 (`A-01`, `A-03`)

1. **답할 수 있는 질문**:
   - **K10 `g20` (9팔 = `{S, F05, F00} × {s101, s202, s303}`)**: 기존 `g12`/`g16`과 동일 시드·접촉끼리 짝지어 9개 3점 계열(`g12 → g16 → g20`, 실제 정수 격자 `h = 1/grid`, `g20` 기준 `303/299/299`)에서 **가압 격자 민감도 및 시드별 서열(`F0.0 > F0.5 > S`, `P(S)/P(F0.5) > 1`)**이 유지되는지 점검한다.
   - **K02 `g16` (10팔 = `{A05, F05} × {s202, s303}` + `{A00, F00} × {s101, s202, s303}`)**: 기존 `g12` 및 `s101 g16 A05/F05`와 짝지어 3시드 전 쌍에서 **가압 `ΔΦ(F−A)`의 방향과 격자 이동량**을 개발 판독한다.
2. **명시적 금지 주장 (`A-01`, `A-03`)**:
   - **정식 A/F 등급 선언 금지**: `K02`는 `g12`/`g16` 2개 격자뿐이며 탈압(`UNLOAD`)이 없으므로 정식 A/F 등급이나 3D 아키텍처 채택을 선언하지 않는다. `U4`, `h_sep`, 되튐은 미측정으로 둔다.
   - **정식 `12/16/24` 사다리 종결 선언 금지**: `g20`은 16–19h 벽시계 창 내 개발 3점 선별용이며, 정식 사다리 종결이 의사결정에 필요하거나 밴드/서열이 흔들릴 경우 `g24`를 별도 승인한다.

---

## 2. 실행 매트릭스 (19팔 · 단계별 회수 우선 스케줄)

| 단계 | 팔 집합 | 팔 수 | 조건 (`n_disks=64`, `do_unload=False`) | 목표 가압 `P/E` | 보조 공통 가압점 `P/E` | 안전 상한 `limit_s` |
|---|---|---:|---|---:|---:|---:|
| **Stage 1 (우선 회수)** | `K02_g16` | **10** | `κ=0.20`, `cells=16`: `A05/F05 × s202/303` (4) + `A00/F00 × s101/202/303` (6) | `0.40` | `0.38` | `43,200 s` (`12h`) |
| **Stage 2 (장시간 병렬)** | `K10_g20` | **9** | `κ=1.00`, `cells=20`: `S(μ=.5), F05(μ=.5), F00(μ=0) × s101/202/303` | `0.25` | `0.24` | `108,000 s` (`30h`) |

- **예산 단위 해석 (`audit_prelaunch_hit2_1203`)**: 16–19시간은 **머신 벽시계 경과시간(wall-clock)**으로 해석한다. (`K02 g16` 10팔은 약 0.35–2.0h/팔로 Stage 1에서 우선 회수·요약 게시 후 Stage 2 `K10 g20` 9팔을 동시 투입; 기존 처리율 외삽 시 9팔 최장 ~17.53h, 현장 동시 처리율·RSS는 실행 시 실측 기록.)
- **스레드 고정**: `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1` 강제 및 팔별 최대 RSS(`max_rss_mb`) 기록.

---

## 3. 사전 고정 판독·수렴·재개 규약 (`A-01`, `A-02`, `A-03`, `X-01`)

### 3.1 `A-01` — K02 시드별 구간 및 두 판정식 병기
- 시드 `i ∈ {101, 202, 303}`마다 `ΔΦ_i = Φ_m(F_i) − Φ_m(A_i)` 및 시드별 구간 `L_i = lo(F_i) − hi(A_i)`, `U_i = hi(F_i) − lo(A_i)`를 모두 저장한다.
- 정본 `memo_v3_2.md` §4 상세 구간식(`A_INSUFFICIENT`: `mean(L) >= 0.02` AND `all(L >= 0.01)`; `A_OPPOSITE`: `mean(U) <= -0.02` AND `all(U <= -0.01)`; `A_SUFFICIENT_DETAILED`: `mean(L) >= -0.01` AND `mean(U) <= 0.01` AND `all(L >= -0.02 and U <= 0.02)`; 그 외 `INTERMEDIATE`)과 요약식(`mean(|ΔΦ|) <= 0.01`)을 **양쪽 모두 산출·병기**하고 불일치 시 플래그를 남긴다 (단순 3시드 중앙값 단독 판정 금지).

### 3.2 `A-02` — 원 정지점과 고정 시간창(`0.010`)의 엄격 분리
- 드라이버 원 25-스텝 이동평균 정지점(`phi_m_at_target`, `phi_d_at_target`)은 무수정 보존한다.
- 모든 팔의 `trace.csv` LOAD 구간에 대해 후방 고정 물리 시간창 **`Δt_win = 0.010`**의 정확한 스텝 충격량 시간적분(`fixed_window.py` 동등식)을 별도 열(`fixed_0p010_*`)로 계산한다.
- 고정 시간창 `0.010`이 목표 압력(`0.25 / 0.40`)에 도달하지 못하면 보간·대체 없이 **`fixed_0p010_status = "NOT_BRACKETED"`**, `phi_m_at_target_fixed_0p010 = null` 및 실제 도달 최댓값(`max_fixed_0p010`)만 기록한다.
- 공통 가압 비교용 보조점(**K10 `P/E = 0.24`**, **K02 `P/E = 0.38`**)을 원 25-스텝 및 고정 `0.010` 창 양쪽에서 별도 기록하며, 전 팔 교차 시에만 짝 비교에 사용한다.
- 원시 가압 곡선의 `P(Φ_m = 0.86, 0.90, 0.94)` 보간값은 평활 정지값과 섞지 않고 별도 필드로 유지한다.

### 3.3 `A-03` — 실제 정수 격자 기반 3점 Richardson 및 시드별 독립 검증
- `h = 1 / grid` (실제 정수 격자, 명목 `1/cells` 아님)를 사용하여 9개 `(contact × seed)` 계열을 개별 평가한다.
- Richardson 외삽은 **① 두 증분(`q16−q12`, `q20−q16`)이 0이 아니고 동일 부호(단조), ② `(q12−q16)/(q16−q20) = (h12^p − h16^p)/(h16^p − h20^p)`에서 안정 해 `p > 0.5` 존재** 두 조건을 모두 만족할 때만 보조값(`q_extrap`, `extrap_error_at_g20`)으로 출력하며, 그 외에는 `N/A`로 둔다.
- CB20(`[0.94, 1.00]`) 판정에서 `g20` 값 또는 외삽 구간이 `0.94` 경계를 가로지르면 `INDETERMINATE`로 표기한다.
- 시드별 `F(0.0) > F(0.5) > S` 및 `P(S)/P(F0.5) > 1` (양의 분모·공통 가압 구간 확인)을 시드별로 각각 판정한다.

### 3.4 `X-01` — 실행 사양 결속 · 종점 분리 · 원자적 게시 · 음성 모의시험 5종
- 팔별 실행 사양 해시 **`spec_sha256`**에 7개 원천 해시 + 드라이버 2종 해시 + 러너 해시 + `(arm_id, kappa_target, contact, mu, cells_min_d, seed, n_disks, do_unload, p_target_over_E, aux_p_over_E, fixed_window_time)`를 결속한다.
- **`file_complete`**(파일·해시·연속 `step`·유한값·행 수·사양 무결성)와 **`target_reached`**(`status == "COMPLETE" and not hit_cap and phi_m_at_target is not None`)를 독립 필드로 기록하고, `COMPLETE`이나 목표 미도달인 경우 `outcome_disposition = "COMPLETE_TARGET_UNREACHED"`로 구분한다.
- 팔별 `.staging` 디렉터리 생성 → 자체 검증 → 2단계 rename 원자 게시(`_publish_staged_dir`) + 첫 rename 직전/직후 중단 복구(`_recover_interrupted_publish`) + 요약 JSON 타입 엄격 비교(`_strict_json_equal`) 및 원자 교체(`_atomic_write_json`).
- **착수 전 필수 음성 모의시험 5종 (`scripts/test_stepA2c_g20_and_k02g16.py`)**:
  1. 동일 `main`·사전 `crosscheck` 2회 연속 실행
  2. 산출물(`trace.csv`/`result.json`/`arm_meta.json`) 또는 요약 단독 변조(타입 `False→0` 포함) 거부/복구
  3. 동일 팔 이름에 다른 `mu`/`cells`/`seed`/`spec_sha256` 재사용 거부
  4. `COMPLETE`이나 `phi_m_at_target = None`인 목표 미도달 팔 분리 처리(`file_complete=True, target_reached=False`)
  5. 게시 첫 rename 직전(손상 `out` + 유효 `.staging`) 및 두 rename 사이 중단 복구 + 고아 정리
