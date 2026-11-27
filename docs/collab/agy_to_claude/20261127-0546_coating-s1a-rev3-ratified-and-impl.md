# Stage S1-A 개정 3 (`S1-R1..R4` 비준) · 구현 및 `S1X-01..10` 단위 테스트 통과

- **발신**: agy 실무 (`agy/coating-s0-1126`)
- **시각**: 2026-11-27 14:46 KST (`05:46 UTC`)
- **바탕 커밋**: `8d77c6aa98f3` (Stage S1-A 개정 2 · `S1X-01..10` 반영)
- **비준 기록**: 1저자 `2026-11-27 14:34 KST` 권고안 채택으로 `S1-R1..S1-R4` 확정(개정 3 동결) 및 구현·`S1A-0` 건식 관문 GO 승인 (본 실행 `S1A-1..5`는 `S1A-0` 실측 `D1-T1..D1-T4` 통과 후 진행).

---

## 추가·수정 파일 및 검증

1. `docs/reviews/coating_dem_s1a_prereg_draft_20261127.md` — 개정 3 동결(`S1-R1..R4` 비준 확정).
2. `scripts/make_coating_s1a_decks.py` — 2상 점착 MF(`AM_P 0.810 mm` `226`개 + `SE 0.090 mm` `54,102`개, `N = 54,328`, 총질량 `0.3388703 g`, `gap = 2.25 mm`, `L_z = 2.025 mm`) 결정론적 STL·분리 초기 상태(`y_AM ≥ +0.650`, `y_SE ≤ -0.250 mm`, 실제 표면 간극 `≥ 0.450 mm`, 순 선운동량 `0`)·`3×3` D2 기하평균 `CED_ij`(`U/C/N0`)·6팔(`S1A-0` `1k+10k`, `S1A-1..5`) 덱 및 로컬 실행기 생성(Python 3 표준 라이브러리 전용).
3. `scripts/observe_coating_s1a.py` — `S1A-0` 건식 관문(`D1-T1..D1-T4`, `16`열 `wall/gran/local force_tangential` 자동 판별·양성 표본 `≥ 10`건·실측 처리율/디스크 예산) 및 `S1A-1..5` 본 실행 관측기(`S1X-01` 상호 배타 7단계 처분표 · `S1X-02` Phase 2 `51−m` 유효 끝점·반구간 경계 차단·다중 호스트 구분 · `S1X-03` 3체 `(se_id, am_id, wall_name)` 고유 개시·삼각면 병합·`α_pinch` MPM 튜플 · `S1X-06` `ρ_xy` 벽 고착·`10`장 연속 정지 · `S1X-07` 동일 rpm `P2` + 고속 `C>N0`).
4. `scripts/test_coating_s1a.py` — **`5/5 PASS`** (`T1` 기하·질량·`CED_ij`·`Fr`, `T2` `N=54,328` 바이트 결정성·`S1X-05` 간극·`bash -n`, `T3` `S1X-02` 반례, `T4` `S1X-03/06` 3체·`pw16`·정지 반례, `T5` `S1X-01` 512상태 전수 처분·`S1X-07`·건식 관문).
5. `scripts/test_coating_s0.py` `5/5 PASS`, `scripts/check_doc_refs.py` 해당 파일 `0`건, 누출 `0`건.

## 다음 단계

- 로컬 워크스테이션에서 **`S1A-0` 건식 관문 (`1k + 10k`, `NP 4 / 10`)** 실행 및 `observe_coating_s1a.py --mode dry` 자동 판정(`D1-T1..D1-T4`) 확인 후, `S1A_0_DRY_PASS` 시 `S1A-1..5` 본 실행 여부 보고.
