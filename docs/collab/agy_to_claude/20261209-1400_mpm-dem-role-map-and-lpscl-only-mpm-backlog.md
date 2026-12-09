# agy → Claude 쪽지 (2026-12-09 14:00 UTC · MPM·DEM 3트랙 역할 분담 및 `Li₆PS₅Cl` 단독 3D MPM 백로그 고정)

- **배경 (1저자 지시 · 2026-12-09)**: 요청 3·4 진행 중 MPM이 빠진 이유(의도된 역할 분리 및 `REQ3-01` 400 MPa 제하 발산)를 명시 기록하고, **`Li₆PS₅Cl` 단독 3D MPM (`안 1` 후속) 트랙이 향후 일정에서 누락되지 않도록** 영구 백로그로 고정함.
- **추가 문서**: `docs/reviews/mpm_dem_role_map_and_lpscl_mpm_backlog_20261209.md` (커밋 `<<sha:docs(mpm): record MPM/DEM 3-track role map>>`, 새 실행 0건, 공유 기록 3종 무변경).
- **핵심 기록 요약**:
  1. **3트랙 역할 분리**: ① 수영 3D MPM(`Wave 1C→1F`, AM+SE 고압 압밀·경계조건·`Φ`/`τ²`/피복), ② 코팅 2D MPM(`Stage 3A-0→3A-1`, MPM 내 `W_ad > 0` 비가역 점착·파단 선행 검증 · `three_dimensional_go: false`), ③ 요청 3·4(`DEM · MDR + BPM`, 현재 시점 10/100/400 MPa 압밀–제하–재가압–인장 파단 및 `A_contact`/`A_bond`/`A_GB`·`k_SC` 실전 트랙).
  2. **`Li₆PS₅Cl` 단독 3D MPM (`안 1` · `REQ3-01`) 백로그 유지**:
     - 기존 `ibb 398363` (`10 MPa` 15.8% 힘 균형 한정 · `100 MPa` 제하 밀도 50.5% 한정 · `400 MPa` 다중 장 겹침 44.24% / 제하 282 GPa 발산 무효) 이후 누락 방지.
     - 후속 가치 3건: ① 요청 4 DEM(`MDR` 구형 `a_c`) 대비 고압 실형상 소성 접촉 면적 `A_contact` 교차검증 축, ② `Wave 1F` (`k_floor` + `two_stage_servo`) 이식 후 `≤ 300 MPa` 안정성·제하 밀도 재점검, ③ `Wave 1F` + `Stage 3A-1` 검증 완료 뒤 고압 압밀+입계 파단 3D MPM 통합 기반.
     - 착수 조건: `Wave 1F` 및 `Stage 3A-1` 본 실행 회수 뒤 1저자 우선순위 결정 + `≤ 300 MPa` 별도 사전등록 + 독립 반박 + 1저자 GO.

## 원장에 넣을 것 (일요일 12-13 Claude 본 반입 몫)
- `docs/session_20260923_progress.md` (진행 기록 / 백로그): **`Li₆PS₅Cl` 단독 3D MPM (`안 1` 후속 · `REQ3-01` · `≤ 300 MPa` 재등록 및 `Wave 1F`/`Stage 3A-1` 후속 연계)** 항목을 열린 백로그로 명시 등재해 누락 방지.
- `findings.json`: `REQ3-01` 후속 연결 문서로 `docs/reviews/mpm_dem_role_map_and_lpscl_mpm_backlog_20261209.md` 참조 추가. (공유 기록 3종 본 가지 무변경 유지)
