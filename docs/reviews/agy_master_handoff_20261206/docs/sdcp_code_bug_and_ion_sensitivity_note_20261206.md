# 코드 버그 발견 및 이온전도도 가정 민감도 감사 메모 (2026-12-06)

> **목적**: `2026-12-05~06` SDCP 시뮬레이션 코드·입력 대조 과정에서 확인된 **실코드 결함 1건**과 **이온전도도 `1/3` 가정의 기원·민감도 기록**을 Claude 원장에 정확히 인계하기 위한 기술 메모.  
> **위생 원칙**: 미공개 원고 텍스트(Wiley docx/pdf) 및 원시 `R_j` 수치 미포함; 저장소 코드 및 `ion_3bed_summary.json` 검증 사실만 기재.

---

## 1. 실코드 결함 발견 — `CA coverage` 계산에 절연 PTFE(`phase=4`) 혼입
- **위치**: `scripts/mpm3d_compaction.py` L3770–3772 (봉인 파일이므로 **현재 Rint ② 핀에서는 수정 금지** — 후속 세대/원장 백로그 등재 대상).
- **현상**:
  - `SE coverage` (`deformed_coverage()` in `scripts/mpm_webapp_payload.py` L193–241): AM 표면 400 Fibonacci 표본점 기준 `0.26 µm + r_pt` 반경 내 SE 점 피복률(MPM에 Tabor 공식 미사용).
  - **`CA coverage` (`mpm3d_compaction.py` L3770–3772)**: `add_occ = _occ_of(~_is_se)` 로 계산되어, 전도성 첨가제(VGCF `phase=3` + SDCP `phase=5`)뿐 아니라 **절연 바인더 PTFE (`phase=4`)** 까지 함께 포함됨.
- **권고 (Claude 원장 조치)**:
  - 봉인 32파일 지문(`0e78e953bf79…`) 보호를 위해 현 세대 코드 수정은 금지하고, **알려진 결함(known code defect)** 으로 원장 및 `post3d_mpm_ptfe_microstructure_backlog.md`에 기록한 뒤 차세대 3D MPM에서 `add_occ`를 전도성 상(`phase in {3, 5}`) 전용으로 분리.

---

## 2. `σ_ion(SDCP) = 1/3 × σ_ion(LPSCl)` 기원 및 민감도 범위 기록
- **기원 (`scripts/mpm_webapp_payload.py` L1646–1653, `docs/reviews/table_s3_data_20260827.md` L423, `docs/reviews/rint2_three_bed_ion_registration_20261129.md` L116)**:
  - 최초 솔버 기본값에서 LPSCl 벌크 기준을 `3.0 mS/cm` (`0.003 S/cm`), SDCP를 미보정 자릿수 가정치(`UNCALIBRATED F1 hook`) `1.0 mS/cm` (`0.001 S/cm`)로 설정한 `3 : 1` 비율이 출발점.
  - 이후 Bazzoun et al. SBE 복합양극 EIS (`0.137 mS/cm`)에 맞춰 SBE 3원점 평균 `f_mean3 = 0.184873` 기준으로 일괄 스케일링(`× 0.247016`)하면서 `σ_ion,eff(LPSCl) = 7.4105 × 10⁻⁴ S/cm` (`Calibrated`), `σ_ion,eff(SDCP) = 2.4702 × 10⁻⁴ S/cm` (`Assumed`, 정확히 `1/3`)이 됨.
  - D13 9:1 펠릿 EIS (`3.57 → 2.86 mS/cm`, Bruggeman 희석 `2.82 mS/cm` = `1.02×`) 역보정치(`0.62 mS/cm`) 및 PTFE 피복 노브(`0.17 µm`)는 `pellet_calib_freeze_20260825.md` §14-3 / Codex R7에서 전극 이식 금지 처분되어 미사용.
- **민감도 스윕 실측 (`ion_3bed_summary.json`, `SBE = 0.1370 mS/cm` 기준)**:
  - `I1-DBE` (`σ_SDCP = 0`, 완전 절연 하한): `f_geom = 0.181275` → **`0.1343 mS/cm` (`−2.0%`, `DBE < SBE`)**
  - `I0-DBE` (`σ_SDCP = 1/3 × σ_SE`, 기본 가정): `f_mean3 = 0.186147` → **`0.1379 mS/cm` (`+0.7%`, `DBE > SBE`)**
  - `I3-DBE` (`σ_SDCP = 1 × σ_SE`, 상한): `f_geom = 0.189739` → **`0.1406 mS/cm` (`+2.6%`, `DBE > SBE`)**
- **해석 규율**:
  - `DBE` SDCP 셀 `388,910`개 중 `265,258`개(`68.2%`, SE 셀의 `1.23%`)가 래스터 우선순위상 SE 자리를 덮어쓰므로 `σ_SDCP = 0`과 `1/3` 사이에서 `DBE − SBE` 부호가 바뀜.
  - 따라서 절대 이온전도도 "증가"를 주장하지 않고, **`0`~`1× LPSCl` 극단 스윕 범위 `−2.0% ~ +2.6%`에 근거해 양 전극의 이온 수송이 동등하게 유지됨(`comparable`)** 으로만 서술.

---

## 3. 로컬 감사 문서 색인 (미공개 원고 작업용 — 본 ZIP 미동봉)
- `<AGY_LOCAL_ROOT>/claude_handoff/sdcp_methods_equations.md`
- `<AGY_LOCAL_ROOT>/claude_handoff/sdcp_audit_q1_q16_response.md`
- `<AGY_LOCAL_ROOT>/claude_handoff/sdcp_audit_followup_q1_q7_response.md`
- `<AGY_LOCAL_ROOT>/claude_handoff/sdcp_ion_dbe_and_tables2_reply_20261206.md`
