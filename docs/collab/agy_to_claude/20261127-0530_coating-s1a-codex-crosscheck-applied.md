# Stage S1-A 사전등록 개정 2 — Codex 교차검증 `COATING_S1A_1127` (`S1X-01..10`) 전건 반영

- **발신**: agy 실무 (`agy/coating-s0-1126`)
- **시각**: 2026-11-27 14:30 KST (`05:30 UTC`)
- **바탕 커밋**: `f841c299f7b1` (Stage S1-A 개정 1)
- **Codex 증거 신원**:
  - `CODEX_COATING_S1A_1127_review.zip` (`SHA256: c9038604a02efaab3eed5fbd711adb255e9ce47be6afda65a8180c1214b698e3`)
  - `EVIDENCE.zip` (`SHA256: 3d4babcc0bac6af03beb0628bc3a300affd41c0cee0fa59a5c28375b306de8ac`)
  - `REVIEW.md` (`SHA256: 08baddbbce3931fdb34f8ea849762562a58afff5d19a8b7cbc982c37d9bca958`)
- **수정 파일**:
  - `docs/reviews/coating_dem_s1a_prereg_draft_20261127.md` (개정 2 · `S1X-01..10` 전건 반영 · `S1-R1..R4` 재확인 대기 · 실행 HOLD)
  - `docs/reviews/coating_dem_s0_results_20261127.md` (`S1X-04` `1.117` 서술 정정 · `S1X-08` 출처 구분 · `S1X-09` 6칸 끝자리 및 시점 구분 정정; 공식 `S0_HOLD` 유지)

---

## 요약

1. **수용된 수치 (`S1-D1..S1-D6` 변경 0건)**: `N = 54,328`, 총질량 `0.3388703 g`, 최대 정적 겹침 `0.0072853 %`, 종료 시각 `0.499494 s`, `3×3` `CED_ij`, Hertz 한계 속도·접촉 시간, 초기 배치 존재 증명 전부 Codex 독립 검산 일치.
2. **P1 4건 반영 (`S1X-01..04`)**:
   - `S1X-01`: 7단계 **상호 배타적 전 상태 처분표** 신설 (`S1A_DRY_BUDGET_EXCEEDED` 분리, 기술/결측 최우선, '신호 매몰' 제거).
   - `S1X-02`: 지속 부착 `f_pers(m)` Phase 2 내부 유효 끝점(`51−m`, `m=4` → `47`개 · 반구간 `22`개) 고정, 전역 고유 `SE` vs 호스트별 `Z_i` 구분, `f_pers=0` 유효·`UNDEFINED_ZERO_MEAN_Z`·`BOTH_ZERO` 고정.
   - `S1X-03`: 3체 사건 키 `(se_id, am_id, wall_name)`, `k=0` 제외, 동일 메시 삼각면 병합, 양 쌍 `(v_n, v_t, δ, SI)` + 협착각 `α_pinch` MPM 튜플, 핵심 4팔 각각 `영역 1 ∪ 영역 2` 고유 개시 `≥ 100`건 고정.
   - `S1X-04`: S0 `1.117`을 `w1` 법선 전용 사후 투영값으로 한정 정정(수학적 상한·국소 `5–6`·기하 배제 문구 삭제).
3. **P2 5건 · P3 1건 반영 (`S1X-05..10`)**: 분리 초기 $y_{\text{AM}} \ge +0.650$ / $y_{\text{SE}} \le -0.250\,\text{mm}$ (실제 표면 간극 $\ge 0.450\,\text{mm}$), $\rho_{xy,i}$ 기호·`v_t` 중심 사영·`10`장 `49.9494 ms` 정지·`D1-T2` 양성 표본 `≥10`건, 동일 rpm `P2` + 고속 `C>N0` 필수, 문헌 표지 엄격화·`~8.8 GB` 예상 표지, `5000 rpm` 표현 정정, S0 6칸 반올림 및 `Fr`/`38.2 h` 끝자리 정정.
4. **다음 단계**: 1저자 `S1-R1..R4` 권고안 재확인 및 구현·`S1A-0` 건식 GO 대기(HOLD 유지).
