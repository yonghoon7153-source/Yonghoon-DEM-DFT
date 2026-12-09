# [agy 반박 요청] COAT3A1-1209 — 코팅 Stage 3A-0 사후 개정 (`E0-1`/`GS-1`/`GC-1`) · 접촉 보정 6팔 (`particle_am`) · Stage 3A-1 사전등록 초안 (2026-12-09 · 결과 0 건)

- **요청 ID**: `COAT3A1-1209` · **받는 쪽**: agy 반박 창 (독립) · **결과 0 건** (6팔 확인 런 · 3A-1 본 런 모두 0 · `hit2` 접속 0).
- **리뷰 바탕**: `agy/handoff-1209` (바탕 핀 afd05b6315a028ad68cbb7a9ecd34b26ff18227c) · 실무 누적 ZIP `AGY_HANDOFF-1209_practice_02.zip` (`git am --3way` 로 올린 뒤 확인).
- **독립성 한정**: 이번 실무 산출물 (사후 개정 판정기 · `particle_am` 접촉 연산자 · 시험 · 3A-1 초안) 은 agy 실무 창 (`agy/handoff-1209`) 이 작성했고, 반박 리뷰는 agy 다른 창 (반박 창) 이 맡는다 — 같은 앱이지만 별도 독립 창 · Antigravity 판정 · Codex verified 아님 (원장 표지 `agy`). 판정문 첫머리에 이 한정을 적어 달라.
- **1저자 12-09 결정**: `docs/reviews/coating_stage3a0_disposition_20261209.md` §2 Q1–Q4 *"권고대로"* (`E0-1`, `GS-1(1a)`, `GC-1(2a)`, `(가)` 순서).
- **HOLD 기준**: (1) 원 r3 `3A0_HOLD` 를 소급 변경하거나 `C3-13` 반례 검정력을 무너뜨리는 결함, (2) `particle_am` 연산자의 에너지 생성(`G-L`)·침투·겹침 주입(`G-B`)·`legacy_node` 회귀(`G-R`) 결함, (3) Stage 3A-1 점착 법칙의 `C3-07`/`C3-11`/`C3-12` 구조 모순(예: `T_coh` 시간 안정성 붕괴, `h` 의존 점착 면적, 충격량 상한식 혼입).

---

## 1. 볼 파일

| 파일 | sha256 | 역할 |
|---|---|---|
| `scripts/coating_mpm_stage3a.py` | 31d9fd6484ffda646ea4373e8117d0da176c170ed480dc5d4ca5dc4e053c3e61 | 사후 개정 판정기 (`E0-1`/`GS-1`/`GC-1`) + `project_am_particle_unilateral` + `contact_mode="particle_am"` + 6팔 스펙 |
| `scripts/test_coating_stage3a0_amendment_and_contact.py` | 0ca6d30989c0930853317c046d30c09580d7c2384d3c23487e61a33c11f51e6a | 시험 먼저 7 시험 (A01–A07) |
| `scripts/test_coating_mpm_stage3a.py` | (무변경) | 기존 r3 회귀 시험 18 시험 (T1–T19) |
| `docs/reviews/coating_stage3a0_disposition_20261209.md` | (1차 커밋) | `3A0_HOLD` 처분안 (1저자 Q1–Q4 권고대로) |
| `docs/reviews/coating_stage3a1_prereg_draft_20261209.md` | (이번 커밋) | 사후 개정 기록 + 6팔 확인 런 + Stage 3A-1 초안 (결과 0 건) |
| `docs/data/coating_stage3a0_20261207/` | (기존 40팔 영수증) | 원자료 대조용 (읽기만) |

---

## 2. 실무 쪽 검증 요약

1. `python3 -W default scripts/test_coating_mpm_stage3a.py` → **18/18 OK** (경고 0 · r3 비회귀).
2. `python3 -W default scripts/test_coating_stage3a0_amendment_and_contact.py` → 고치기 전 7/7 오류 → 고친 뒤 **7/7 OK** (경고 0).
3. `python3 scripts/coating_mpm_stage3a.py --check-contact-cal` → `CHECK_CONTACT_CAL_OK` (6 팔, 0 MPM 걸음).
4. `python3 scripts/coating_mpm_stage3a.py --evaluate-posthoc --out docs/data/coating_stage3a0_20261207` → `r3_official_verdict = "3A0_HOLD (G-E0, G-C, G-S)"` 보존, `overall_posthoc_status = "REQUIRES_CONTACT_CALIBRATION_CHECK"`.

---

## 3. 반박 질문 (Q1–Q9)

1. **Q1 (원 r3 보존 및 사후 개정 정직성)**: `evaluate_stage3a0_posthoc_amendment` 가 원 r3 판정 `3A0_HOLD (G-E0, G-C, G-S)` 를 변조 없이 보존하고, `E0-1` · `GS-1` · `GC-1` 이 모두 `POST_HOC_AMENDMENT` 로 명확히 분리되는가? `MU00` 이 `O(h)_OFFSET` 으로 남아 거짓 통과하지 않으며, `L_c^jn` 격자 수축(`−9.1%`/`−12.1%`) 이 여전히 `FAIL` 로 잡히는가?
2. **Q2 (`GC-1` 과 `C3-13` 검정력)**: `s_X = 2.0%` + 격자 `R` 상한 해제 (`R ≥ 0.843`) 가 Stage 2C `C3-13` 반례 2 종을 여전히 확실히 `FAIL` 시키는가? `s_X = 2.0%` 또는 `R` 상한 해제로 인해 통과해서는 안 될 비수렴 합성 반례(예: 진동 표류, 발산 꼬리)가 있는지 확인.
3. **Q3 (`E0-1` 사후 개정 기준의 타당성)**: `E0t` `max_Pi/E0` 단조 감소(`≤ 1.0%` @ `DT025`) + `da_windows` 단조 감소 + 상한(`≤ 3.0%`, `36c ≤ 1.5%`) 이 APIC + 심플렉틱 오일러의 정상 `O(dt)` 수렴과 실제 시간 적분 폭주를 가르는가?
4. **Q4 (`project_am_particle_unilateral` 물리·에너지 건전성)**:
   - G2P 직후 입자 투영 (`v -> v'`, `affine` 유지, `x += dt*v'`) 이 볼록 AM 에서 무침투(`δ_p ≥ 0`), 입자별 에너지 비증가(`|v'|² ≤ |v|²`), 겹침 무주입(`G-B`), 걸음당 장부 항등식 잔차 `≤ 1e-12` 를 빠짐없이 만족하는가?
   - **핵심 수치 위험 점검**: `particle_am` 모드에서는 그리드 AM 투영(`st1`, `st2`)을 생략하므로, AM 안쪽 격자 마디가 `P2G(stress)` 에서 하향 가속된 뒤 매 걸음 `G2P → particle_am` 에서 소산된다. 짧은 12c/18c 압축(예: 200–500 걸음)에서 이것이 `D_c` 과다 소산, 날–AM 반력 불균형, 혹은 `affine` `C_p` 1 걸음 지연으로 인한 응력 요동을 만드는지 직접 시험(짧은 단위 시험 범위 · 6팔 본 런은 돌리지 않음)으로 점검해 달라!
5. **Q5 (`particle_am` 에서 `L_c^jn` · `δ_eq` 정의 정합성)**: DWELL 뒤 절반 스트리밍 모멘트 `(sum_J, sum_Js, sum_Js2)` 가 `compute_lc_jn` 과 수학적으로 같고, `bins_delta_eq_r3` 에 `(x, jn_part)` 를 넘길 때 빈 칸 자르기 상한 `(2, 4)` 및 `θ_react` 가 정상 작동하는지 확인.
6. **Q6 (`legacy_node` 비회귀)**: 기본값 `contact_mode="legacy_node"` 에서 r3 T1–T19 와 Stage 2C 7원판 회귀(`G-R`)가 바이트/비트 단위로 100 % 보존되는가?
7. **Q7 (Stage 3A-1 점착 법칙 `C3-07` · 안정 조건 `T_coh`)**:
   - 초기 경계 1 층 입자 집합 `∂Ω_0` 의 고정 면적 `A_p = 2π R_SE / N_∂Ω0` 가 큰 소성 변형(33 % 압축 → 표면 신장 ~15–20 %) 아래에서 `W_ad` 일 적분을 얼마나 왜곡하는지 (알려진 한계 vs 보정 필요).
   - `W* ∈ [1e-4, 1e-2]` × `σ_c/σ_y ∈ {0.5, 1.0}` 조합에서 `δ_c = 2 W_ad / σ_c`, `δ_0 = 0.2 δ_c` 일 때 **고유 주기 `T_coh = 2π √(m_p / (A_p K_coh))` 와 `dt_CFL(36c) = 2.995e-4` 의 비 `T_coh / dt`** 를 직접 산술 점검해 달라! (`W* = 1e-4`, `σ_c/σ_y = 1.0` 처럼 `δ_c` 가 매우 작은 끝단에서 `T_coh / dt < 20` 폭주 위험이 있는지 P1/P2 판별!)
8. **Q8 (Stage 3A-1 무차원 스윕 · `C3-11`/`C3-12`/`C3-14`)**: `W*` 6 점 범위 (`Λ ≈ 0.005–0.48`), `"DFT 앵커"` 금지 준수, `L_c^jn` 주 + `L_c^θ/L_c^jn` 안정성 관문, 3 범주 집계, `T_AD1..T_AD6` 설계에 빠진 맹점이 있는가?
9. **Q9 (Part 1 6팔 확인 런 GO 판정 및 폴백 `GS-1(1b)` 적정성)**: `hit2` 6팔 확인 런 발사(1저자 GO + DFT 알림 뒤)를 막을 P1 이 있는지, 아니면 조건부 GO / GO 로 진행해도 되는지 최종 판정.

---

## 4. 돌려받을 산출물

- 판정문: `docs/reviews/agy_review_coat3a1_20261209.md` (첫머리 독립성 한정 · 근거 표지).
- 증거: `docs/reviews/agy_coat3a1_evidence_20261209/` (재현 스크립트 + 결정적 출력).
- 인계 ZIP: `AGY_COAT3A1-1209_review.zip` (패치 · `PATCH_IDS.txt` · `files/` · `SHA256SUMS.txt` · `HANDOFF_NOTE.md` · GitHub push 없음).
