# Codex 초단기 종결 재확인 요청서 `COAT3A1-3BV21-1210` — Stage 3B 사전등록 v2.1 (`V2-B01` P1 + `V2-B02/B03/A01/A02` 종결 확인)

- **요청 ID**: `COAT3A1-3BV21-1210`
- **작성일**: 2026-12-10
- **리뷰 성격**: **초단기 좁은 종결 재확인** — 직전 Codex 독립 리뷰 `COAT3A1-SUPP-RES-3BV2-1210` (`docs/reviews/codex_review_coat3a1_supp_res_3bv2_20261210.md`, 부분 A `GO` · 부분 B `HOLD`) 이 제기한 5건(`V2-B01` [P1] · `V2-B02` [P2] · `V2-B03` [P2] · `V2-A01` [P2] · `V2-A02` [P3]) 의 종결 여부와 기존 통과 항목 비회귀만 확인한다(이미 `GO` 받은 부분 A 코드/원자료 및 기하·51개 시험은 재실행/새 조건 추가 불요).
- **독립성**: 실무 = AGY 실무 창 (`AGY_HANDOFF-1209_practice_13.zip`) · 반박 = Codex 독립 리뷰 창 (다른 모델·독립 환경).
- **바탕 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` `afd05b6315a028ad68cbb7a9ecd34b26ff18227c` 위에 `AGY_HANDOFF-1209_practice_13.zip` 전 패치(79개)를 적층한 끝 커밋.
- **불변 표지**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · Stage 3A-0 `3A0_HOLD (NOT_MET)` · Stage 3A-1 11팔 `3A1_PASS` · Stage 3A-1 보강 `3A1_SUPP_HOLD` 무변경 보존 · `C3-11` 실물 `W_ad` 환산 `[미확인]` · 신규 생산 실행 0 건 · 서버 접속 0 건 · GitHub push 금지.

---

## 0. 직전 `practice_12` 이후 변경 내역 (문서·체크섬만 · 코드/원 JSON 0줄 변경)

1. **`4a36a6c8c`** — Codex 반박 리뷰 **#17/17** `COAT3A1-SUPP-RES-3BV2-1210` 반입 (`stable patch-id` `438b25c5247d4b792f7655dd6331757545d3a2e1` 보존).
2. **`abe19e4cf`** — `V2-A01` · `V2-A02` 반영: `docs/data/coating_stage3a1_supp_20261210/README.md` 및 `SHA256SUMS.txt` 만 정밀 보완(원본 6개 파일 `S3A1_*/arm_receipt.json`, `env_hit2.json`, `stage3a1_supp_summary.json`, `stage3a1_supp_summary_hit2_raw.json`, `SHA256SUMS_hit2_raw.txt` **0 바이트 무변경**).
3. **v2.1 커밋 (`coating_stage3b_and_3a2_prereg_draft_20261210.md` + 본 요청서)**:
   - **`V2-B01` [P1 · 차단]**: `T_3B3` 의 `C3-07 §3-6` 면제 문구 삭제 → **`SE–SE` 마찰(`μ = 0.50`) 사용 시 필수 법선 검증**(12c 정지 2원판 질량 기울기 법선 오차 `≤ 5°` · `μ = 0` 법선 당김 접선 이동 `0` · 원/평면 해석 법선) 복원 + `C3-07 §3-5` 4항목(이웃 간격 `≤ 2h`, 빈 셀 `0`, 계면만 분리, 3격자 인장 응력 요동 감소) 연결(경로 A `3A-2` SE–SE 응집 제외는 유지).
   - **`V2-B02` [P2]**: Stage 3A L1585 의 단계별 `ceil(T_phase / dt_eff)` 규칙 및 정확한 걸음 수(`T_tot = 10.379401`, **`34,656 / 69,310 / 23,105 / 46,208`**, 조건부 **`103,965`**), `s202` 평균 `x = 0.483541` 비대칭 명시, `C3-09` 고정 창 `W = 10 T_1` 명시, 시작 30걸음 비접촉 구간 한계 + **접촉 활성 구간 짧은 건식 및 입출력 여유 확인** 의무 추가.
   - **`V2-B03` [P2]**: AM 반력(`am_jn_node / am_jn_tot`)과 날 충격량(`j_bn`) 분리, 원형 이음매(`±180°`) 병합, **`ΔE_exit,d = KE_apic,d + U_el,d + E_coh,d`** (아핀 이중계산 금지 + 영수증 분리 기록), `n_attached` 꼬리 창 연속 분리 판정(단일 점 접촉 오판 방지), **`3B0_PASS ⇔ G3B0-L ∧ G3B0-NEG ∧ G3B0-C`** (`T_3B5` 반례 추가) 및 상대 차 분모 `|x_DT2|` 고정.
   - **`V2-A02` [P3]**: Stage 3B 신규 문서·환경 영수증(`env_host.json`, `host_role: cpu_cluster / cpu_workstation`) 장비 고유 별칭 비식별화 규약 적용 및 v2.1 본문 장비 별칭 0건 제거.

---

## 1. 초단기 종결 확인 질문 (`C1–C5`)

- **`C1` (`V2-B01` [P1] 종결)**: `coating_stage3b_and_3a2_prereg_draft_20261210.md` v2.1 (§0, §1-2, §4 `T_3B3`) 가 `C3-07 §3-6` (`SE–SE` 마찰 법선 오차 `≤ 5°` · `μ = 0` 접선 이동 `0` · 원/평면 해석 법선) 및 `§3-5` 4항목을 누락·면제 없이 복원했는가?
- **`C2` (`V2-B02` [P2] 종결)**: 단계별 `ceil(T_phase / dt_eff)` 총 걸음 수(`34,656 / 69,310 / 23,105 / 46,208 / 103,965`), `T_tot = 10.379401`, 비용 어림(`5.85–7.32 h`, `11.71–14.63 h`, `17.56–21.95 h`), 접촉 구간 건식 요건이 직전 Codex R5 검산과 일치하는가?
- **`C3` (`V2-B03` [P2] 종결)**: AM 반력(`am_jn_node`) vs 날 충격량(`j_bn`), 원형 `±180°` 이음매, `ΔE_exit,d = KE_apic,d + U_el,d + E_coh,d`, `n_attached` 꼬리 창 조건, `3B0_PASS ⇔ L ∧ NEG ∧ C` 및 `|x_DT2|` 분모 고정이 모호함 없이 반영됐는가?
- **`C4` (`V2-A01` · `V2-A02` [P2/P3] 및 비회귀)**: 보강 `README.md` (`13.8445°`, `695/1,390/2,085` 걸음, `ε/2 = −0.0146°`, 2노드 1프레임 `[정적 추론 · 가설]`, `cum_D_coh 5.60×`) · `SHA256SUMS.txt` (8/8 OK) · 원 6파일 무변경 · v2.1 장비 별칭 0건 · `scripts/` 전체 0줄 무변경 · 공유 기록 3종 무변경을 확인하라.
- **`C5` (종결 판정)**: Stage 3B v2.1 사전등록 초안의 **1저자 `3B-Q1..Q5` 비준 및 `T_3B1..T_3B7` 시험 먼저 구현 착수** 적합 여부를 `GO / 조건부 GO / HOLD` 로 판정하라(신규 생산 발사 승인은 구현·검증 뒤 별도 단계).

---

## 2. 금지 및 산출물 규칙

- **절대 미열람**: `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 트랙 B 12-07 54런 결과.
- **실행 범위**: 본 요청은 문서 종결 확인(코드 0줄 변경)이므로 정적 대조 + 선택적 해시/산술 검증 스크립트만으로 충분하다(신규 생산 실행 금지 · 서버 접속 금지 · 실무 리포 무변경 · GitHub push 금지).
- **인계 ZIP**: `CODEX_COAT3A1-3BV21-1210_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) — 저장소 밖 폴더에 저장하고 전체 절대 경로·크기·SHA-256·`stable patch-id`·판정 한 줄을 회신한다.
