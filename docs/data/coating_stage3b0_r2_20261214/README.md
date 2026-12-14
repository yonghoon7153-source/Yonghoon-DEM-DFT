# 코팅 Stage 3B-0 r2 (7 원판 · W_ad = 0 기준선 · v3.2 R2-A) — 회수 원자료 + 읽기 전용 재확인

> **표지**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R2-C1` · "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정".
> **이 폴더의 지위**: 서브 세션이 1저자가 올린 회복 묶음을 받아 리포 평가기로 **다시 계산만** 한 기록이다.  문턱 · 정의를 바꾸지 않았다.  실무 = 이 Claude 세션 (1저자 12-14 *"지금 실무는 여기서 하니까"*) · 반박 = Codex · agy 두 창 — 원인 판독 · 다음 설계의 입력이 이 폴더다.

## 1. 출처
- 등록: `docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md` (v3.2 · 실행기 `docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh` · Codex COAT3B0-R2IMPL5-1213 = 블록 GO).
- 잡: 클러스터 CPU 파티션 · 잡 `406840` (`s3b0r2_7d`) · `sacct` `COMPLETED 0:0` · 경과 `07:30:37` · 끝 12-14 05:31 KST (1저자 화면 12-14).  12-13 밤에 이미 투입돼 있었다 (12-14 오전 포메이션의 "투입 여부 미확인" 은 그 시점 정보 부족).
- 회수 (1저자 12-14 · 등록 실행기):
  - `bundle` = 핀 21/21 맞음 → 내용 검사에서 멈춤 `BAD:recomputed_G3B0_R2_L_not_true` (아래 §2 · 완전 검증 묶음은 L 관문이 참이어야 한다 [관찰 · 코드 읽기 `s3b0_r2_run.sh` 의 `do_bundle` 내용 검사]).
  - 등록 회복 경로 `bundle-partial` = `BUNDLED_PARTIAL file=stage3b0_r2_partial_receipt.tgz class=partial_or_unverified verdict=3B0_R2_HOLD arms=7/7` · tgz sha256 `2a8ef4cad1bc8de7e8d4a5f1325a8e8a45254eb300429dc20835f2230fa03640` (받은 파일 = 같은 해시).
  - 묶음 안 `SHA256SUMS.txt` 전수 OK · 위생 = 개인 경로 · 호스트 별칭 · IP 0 건 · CR 0.
  - ⚠ 운영 메모: 첫 `status` · `bundle` 은 1저자 창에 다른 트랙 폴더로 export 돼 있던 `RUN_DIR` 를 읽어 엉뚱한 폴더를 봤다 (쓰기 없음) → 변수를 모두 명시해 다시 돌렸다.
- `return_406840/` = 회복 묶음을 그대로 푼 것 (바이트 그대로 · 팔 영수증 7 · 요약 · 환경 · 해시 목록).

## 2. 재확인 (`recheck_20261214.json`)
- 평가기 = 리포 `scripts/coating_mpm_stage3b_r2.py` (sha256 `ab689901…` = 실행기 핀과 같음) 의 `evaluate_stage3b0_r2_suite` · 요약 대조 `verify_stage3b0_r2_summary_consistency`.
- **판정 = `3B0_R2_HOLD`** (다시 계산 = 실행 요약과 같음) · 관문 `G3B0-R2-L` **거짓** · `G3B0-R2-NEG` 참 · `G3B0-R2-C` **거짓** · 7 팔 모두 `COMPLETE`.
- 등록대로 `3B-1 r2` 진입은 자동 차단 (`G3B0-R2-PREREQ`).

### 2-1. L (에너지 장부) — 세 팔이 '정확히 0' 조건 하나에서 걸림
| 팔 | 걸린 조건 | 값 | 다른 잔차 (등록 ≤ 1e-12) |
|---|---|---|---|
| `S3B0R2_C36_MU50_DT36H_S202` | `sum_pos_subproj_nonzero` | 1.69e-22 | 최대 1.61e-13 |
| `S3B0R2_C36_MU50_DT36_S101` | `sum_pos_subproj_nonzero` | 1.51e-23 | 최대 1.46e-13 |
| `S3B0R2_C24_MU50_DT24_S202` | `sum_pos_subproj_nonzero` | 6.84e-22 | 최대 9.36e-14 |
- 등록 문면 = 이 합이 **정확히 0 · 문턱 0 완화 없음** → 등록대로 실패다.  나머지 네 팔은 정확히 0.0 · 이탈 에너지 `cum_E_exit` 7 팔 모두 0.
- 크기: 그 팔들의 `max_w_b` (6.9e-05–9.7e-05) 의 배정밀도 한 칸 (≈ 2.2e-16 × 7e-05 ≈ 1.5e-20) 보다 작다 [우리 산술] → **반올림 크기로 보인다 [추정]**.  이것을 통과로 바꾸려면 결과를 본 뒤의 개정이라 표지가 필요하다 (1저자 · 코팅 주인).

### 2-2. C (정적 압착 하중 수렴 · 사후 개정 G3B0-R2-C1)
- 비영 압착: **7 팔 모두 통과** (`P_bar_W > 0` · `P_dwell > 0` · `n_pinched_dwell_end` 2–3) — v2.3 (`3B0_HOLD` · 7 팔 모두 `P_dwell = 0`) 와 다른 점.
| 비교 | 양 | 값 (기준 · 세밀) | 상대 차 | 등록 (≤ 0.05) |
|---|---|---|---|---|
| dt36 쌍 (36c · dt vs dt/2) | `P_bar_W` | 0.4702 · 0.4901 | 4.06 % | 통과 |
| dt36 쌍 | `P_dwell` | 0.4663 · 0.4919 | **5.20 %** | **실패** |
| dt24 쌍 (24c) | `P_bar_W` | 0.5326 · 0.5494 | 3.05 % | 통과 |
| dt24 쌍 | `P_dwell` | 0.4777 · 0.4955 | 3.59 % | 통과 |
| 격자 18 → 24 → 36c (GC-1) | `P_bar_W` | d1 −0.0203 · d2 −0.0489 | d2 10.39 % · R 0.416 | **실패** |
| 격자 18 → 24 → 36c (GC-1) | `P_dwell` | d1 −0.0062 · d2 −0.0222 | d2 4.76 % · R 0.277 | **실패** (포화 · 차수 증명 없음) |
- 진단 (관문 아님): 36c 두 시드 `P_dwell` = s202 0.466 · s101 0.293.  창 폭 민감도 (`P_bar_W_half / P_bar_W / P_bar_W_double`) 는 recheck JSON.

## 3. 다음 (이 폴더 밖)
- 이 판독의 독립 반박 = Codex · agy 두 창 같은 요청서 `docs/reviews/rebuttal_coating3b0r2_hold_request_20261214.md` (COAT3B0R2-HOLD-1214 · 1저자 12-14 *"codex, agy한테 각각 같이 반박"*).
- 원인 판독 · 다음 설계 (L 의 정확히-0 조건 처리 · 격자 비수렴) = 이 세션 실무 → 두 반박 뒤 1저자.  L 조건을 바꾸는 것은 결과를 본 뒤의 개정이다.
- `SELF-232` (동결 시험의 주소 접두) = 3B-0 r2 봉인 뒤 다음 도구 판 (1저자 12-14 Q3) — 이 회수로 그 조건이 섰다.
