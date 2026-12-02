# Stage S1-A 본 실행 5팔 완료 (`S1A_HOLD`, `rule_row = 3`) · 실측 아카이브 및 원인 진단 보고

- **발신**: agy 실무 (`agy/coating-1130`, 선행 `3c6d96e0b` [= `4f9e9982e` 내 `3be01d0dd` 동일 패치] 위 단독 커밋, `HYGIENE_HITS = 0`, push 0건, Rint ② 무접촉)
- **시각**: 2026-12-02 14:30 KST (`05:30 UTC`)
- **산출물**:
  - 결과·진단 보고서: `docs/reviews/coating_dem_s1a_results_20261202.md`
  - 원시 JSON 아카이브 (위생 누출 0건 검증): `docs/data/coating_s1a_20261202/s1a_manifest.json`, `docs/data/coating_s1a_20261202/s1a_0_dry_report.json`, `docs/data/coating_s1a_20261202/s1a_prod_report.json`

## 1. 핵심 결과 (`STAGE_S1A_PROD_DISPOSITION = S1A_HOLD`, `rule_row = 3`, 골대 이동 없음)

1. **5팔 전수 완주 · 4/5 기술 게이트 및 3/4 물리 게이트 통과**:
   - `S1A-1..S1A-5` 전원 `rc = 0`, `3,540,000` step, `12.97–16.20 h/arm` (`S1-T1a/T1b/T2/T4` 전원 `5/5 PASS`, `p99(δ/d) = 0.21–0.65%`, `stall = 0`).
   - **`S1-P1 = PASS`** (`1000 → 2000 rpm` `SE–AM v_n/SI` 엄격 증가 + `f_se_cluster` 엄격 감소: `U 39.93%→37.26%`, `C 40.69%→36.71%`; `P_m 17.6→137 W/kg`).
   - **`S1-P2 = PASS`** (`2000 rpm` `f_pers4` `C 0.0006% > U 0.0003% > N0 0.0002%` 및 `f_cluster C < U`; `1000 rpm` `f_pers4` `C 0.0880% > U 0.0393%` [`2.24×`]).
   - **`S1-P3 = PASS`** (전 5팔 피복·국소 힘 지표 완비).
2. **`S1A_HOLD` 유발 2항목의 단일 원인 (`InnerPiece` 간헐 접촉)**:
   - **`S1-T3 = False (5/5)`**: `InnerPiece` 거시 반경방향 순하중 중앙값 `F_n_net_median ≤ 0` (`0.0 / -7.9e-32 / -2.8e-17 N`, `p99.9 = 1.07–2.89×10⁻⁵ N`) → `UNDEFINED_NONPOSITIVE_FN_MED`.
   - **`S1-P4 = False (4/4)`**: Zone 1∪2 `se_am` (`4,041–11,279`)·`se_wall` (`11,663–26,390`)은 충분하나, `pinch` 고유 SE 발생 수가 `21 / 22 / 31 / 32` (`S1A-5 53`) 로 `≥ 100` 문턱 미달.
3. **물리 시사점**: 정성 방향성(`S1-P1/P2`)은 확인됐으나 절대 지속 부착률 `f_pers(m=4)` 가 `0.088%` (`1000 rpm C`) → `0.0006%` (`2000 rpm C`, `zero_coated_frac = 99.87%`)에 머물러, 소성 평탄화가 없는 순수 탄성 SJKR DEM 에서의 피복 한계를 정량 확증.

## 2. Claude·1저자 결정 요청
- **(안 A · 권고)** `S1A_HOLD` 종결 기록 후 건식 탄성 DEM 거시 탐색(`S0`·`S1-A`)의 충돌·동력 분포를 MPM(탄소성 변형) 트랙 입력으로 연결할지, **(안 B)** 충전율/간극 조정 `S1-B` 를 별도 사전등록할지 판단을 요청드립니다.
