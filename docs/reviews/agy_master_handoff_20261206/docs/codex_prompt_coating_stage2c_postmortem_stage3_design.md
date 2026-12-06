# [CODEX 설계·후속 방향 감사 요청] Coating 2D MPM Stage 2C (`387469`) 실측 원인 진단 및 Stage 3 물리 업그레이드 설계 리뷰

## 1. 목적 및 배경
- Coating 2D MPM 트랙(`agy/coating-1130`, 기준 핀 `78f682317`, 직전 `DESIGN_GO` 감사 `audit_prelaunch_coating_stage2c_r3_1204`)의 **Stage 2C 36팔 본 실행(`ibb` Job `387469`)**이 완주·회수·검증 완료(`36/36 VERIFIED`, `stage3_go = False`)되었습니다.
- 본 리뷰는 코드 구현·연산 투입 전 **설계 리뷰(Design Review)**로서 다음 2가지를 독립 검증해 주시길 요청합니다:
  1. **Stage 2C (`36/36`) 원자료 기반 물리 진단 타당성**: `4/4` 격자 트리플렛 `DRIFT_OR_UNCONVERGED`의 원인이 **`S` (단일필드, SE–SE 공유격자 수치 용접)의 `O(h)` 격자 의존성**에 있고, **`F` (다중필드 `GapProjector` 일방향 접촉, `W_ad = 0`)의 `17/18 DOMAIN_EXIT_RELEASE` 및 `theta_cov_final = 0.0°`**가 점착(`W_ad = 0`)·측면 구속 부재 때문이라는 진단이 원시 CSV·요약 JSON과 모순 없이 성립하는지.
  2. **Stage 3 본질 업그레이드 설계 타당성**: 동일 단일필드 `S`를 `36c/48c`로 무작정 정련하는 대신, **① `S`(단일필드 수치 용접)는 격자 비수렴 아티팩트로 퇴역**, **② 기존 다중필드 `F`(`GapProjector`)를 본선으로 삼아 물리적 계면 점착(`W_ad > 0`: SE–AM 점착 및/또는 SE–SE 응집) + 측면 구속/도메인 보강**으로 업그레이드하는 방향이 과학적·수치적으로 최선인지, 그리고 착수 전 반드시 닫아야 할 **설계 차단 항목(P0/P1)**이 무엇인지.

---

## 2. 고정 심사 입력 (읽기 전용 참조)

| 항목 | 위치 / 값 |
|---|---|
| Git 저장소 / 브랜치 / 커밋 | `<Windows 사용자 폴더>\agy\dem-agy` · `agy/coating-1130` · `78f682317` (원 저장소 수정·`git push` 금지) |
| Stage 2C 코드 4종 | `scripts/coating_mpm_cluster_stage2c.py` · `scripts/coating_mpm_cluster_stage2b.py` · `scripts/coating_mpm_cluster_pilot.py` · `scripts/coating_mpm_impact_pilot.py` |
| Stage 2C 사전등록서 | `docs/reviews/coating_mpm_cluster_stage2c_20261204/preregistration.md` |
| Stage 2C 회수 아카이브 (`36/36`) | `<Windows 사용자 폴더>\agy\coating_stage2c_results\coating_stage2c_results.tar.gz` (`69 MB`, SHA-256 `45cfbd406e96a82df19df87b7ae63b912b7e9894d1820804719e839c453e9a18`) |
| Stage 2C 압축해제 요약 | `<Windows 사용자 폴더>\agy\coating_stage2c_results\extracted\out_stage2c\stage2c_summary.json` (`== stage2c_offline_analysis.json`) |
| 3D 다중필드 참조(선택) | `agy/suyoung-1130` (`8ad596c4b`): `scripts/suyoung_3d_stage4_dev.py` (다중필드 일방향 접촉 참조) |
| 고정 범위 라벨 | `DEVELOPMENT_DATA_ONLY` · `physics_result = false` · `stage3_go = false` · `three_dimensional_go = false` |

---

## 3. Stage 2C (`36/36`) 실측 핵심 수치 및 진단 가설 (독립 검증 대상)

### (A) 격자 수렴 (`12c → 18c → 24c`, `h = 1/200 → 1/300 → 1/400`, 4트리플렛)
- **`S` (단일필드, SE–SE 공유격자 용접)**: 4/4 전 트리플렛에서 `I_pinch`·`peak`·`flat_fin`이 격자 정련에 따라 급격히 단조 하락 (`rel_18_24` `28–48%`):
  - `s202_mu00`: `I_pinch` `1.1113 → 0.6600 → 0.4664` (`41.5%`), `peak` `0.5743 → 0.4608 → 0.4330` (`6.4%`)
  - `s202_mu50`: `I_pinch` `1.6122 → 1.0390 → 0.8121` (`27.9%`), `peak` `0.6124 → 0.4761 → 0.3951` (`20.5%`), `flat_fin` `8.72% → 3.49% → 2.44%`
  - `s101_mu00`: `I_pinch` `1.3867 → 0.8404 → 0.6060` (`38.7%`), `flat_fin` `6.16% → 2.90% → 1.20%`
  - `s101_mu50`: `I_pinch` `1.7567 → 1.4791 → 0.9979` (`48.2%`), `flat_fin` `9.78% → 8.37% → 2.92%`
  - 진단 가설: 초기 입자 간 간극 `gap_dd = 0.0025`가 `12c`에서는 `0.5h`(2차 B-spline `1.5h` 스텐실 내부 완전 용접)이지만 `24c`에서는 `1.0h`로 벌어지면서 공유격자 수치 용접 다리가 `O(h)`로 소실됨.
- **`F` (다중필드 `GapProjector`, `W_ad = 0`)**: 격자 안정성은 `S`보다 월등히 우수하나(`s202_mu00 I_pinch`: `0.0795 → 0.0811 → 0.0823` `rel=1.37%`; `s202_mu50 peak`: `0.2332 → 0.3462 → 0.3516` `rel=1.54%`, `max_window_mean`: `0.1758 → 0.2371 → 0.2321` `rel=2.12%`; `s101_mu50 peak`: `0.3565 → 0.3951 → 0.3794` `rel=4.12%`),
  - **17/18 `F` 팔이 `DOMAIN_EXIT_RELEASE`**로 도메인 이탈, 유일한 `COMPLETE` 팔(`s101_c18_mu50`)도 `theta_cov_phys_final_deg = 0.0°`, `flat_fin = 1.168%` (점착·구속 부재로 곡면 AM 왕관에서 즉시 튕겨 이탈).
- **주목할 현상**: `μ = 0.5`에서 `S/F` 피크 비가 `12c → 18c → 24c`로 정련할수록 **`2.63 → 1.38 → 1.12` (`s202`)** 및 **`1.90 → 1.65 → 1.23` (`s101`)**으로 급격히 `1`에 접근.

### (B) 시간 간격 (`dt` vs `dt/2`, `s202`)
- 단일 스텝 스파이크 `peak_p_blade_pinch_over_sy`는 `dt/2`에서 `+26~+46%` 급증하며 `s202_c24_mu50`에서 `S 0.5357 < F 0.5511` 역전(`ORDERING_REVERSED`) 발생.
- 반면 **연속 구간 평균(`max_p_blade_window_mean_over_sy`)**은 `s202_c12_mu00` (`3.8%/2.7%`)·`s202_c24_mu00` (`1.0%/1.8%`)에서 `DT_STABLE_ON_PAIR` 통과, 전 4쌍에서 `S > F` 보존; **적분 임펄스(`pinch_impulse_total`)**도 전 4쌍 `S >> F` 보존.

### (C) 핀치 깊이 (`PF25 / PF40 / PF55`, `s202 12c μ=0.5`)
- 공통 25% 구간 임펄스 `I_c25`가 `S(0.8887/0.8887/0.8887)`, `F(0.1988/0.1988/0.1987)`로 완전 일치하나, **블레이드 후퇴 후 `HOLD_FREE`에서는 `PF55 S`(`flat_fin = 15.21%`)조차 `theta_cov_phys_final_deg = 0.0°`** (`W_ad = 0` 탄성 반발 이탈).

---

## 4. 검토 요청할 Stage 3 물리 업그레이드 설계안 (초안)

1. **아카이빙 선행 (연산 0)**: Stage 2C `36/36` 요약·영수증을 `agy/coating-1130`에 정식 기록하고 `stage3_go = False` 확정.
2. **단일필드 `S` 퇴역 & 다중필드 `F` 중심 전환**:
   - `S`는 격자 의존 `O(h)` 수치 용접으로 수렴 불가하므로 물리 모델에서 제외(필요 시 참고 대조군으로만 명시).
   - **기존 바이트 핀 7종(`driver.py`, `gap_kernel.py` 등)은 1바이트도 변경하지 않고**, Stage 3 전용 신규 모듈에서 다중필드 일방향 접촉 위에 물리적 계면 법칙을 구축.
3. **핵심 물리 추가 2축 (선택/검증 요청)**:
   - **축 1 · 유한 계면 점착/응집 법칙 (`W_ad > 0`, SE–AM 점착 + 선택적 SE–SE 응집)**:
     - 단순 무한 접착(`bilateral=True`)이나 `O(h)` 수치 용접이 아니라, **메시 크기 `h`에 무관한 유한 응집 견인–분리 법칙(finite-range / impulse-limited cohesive law: 최대 인장응력 `σ_c`, 분리일 `W_ad`)**을 `project_disk_se_contact`(SE–AM) 및/또는 다중필드 SE–SE 쌍에 도입.
     - **중요 규율(역보정·날조 금지)**: `LPSCl|CAM`·`SE|SE`의 `W_ad`는 미측정 임의 피팅을 금지하고, **DFT/문헌 앵커 범위(예: 화학량론 `Li₆PS₅Cl` 벽개 `0.37–0.47 J/m²`, `W_ad` 파라미터 스윕 대역 명시)**로 투명하게 매개변수화.
   - **축 2 · 경계/구속 조건 현실화 + 주 관측량 교체**:
     - 비구속 7입자 자유 튐(`17/18 DOMAIN_EXIT_RELEASE`)을 해소하기 위해 (a) 주기/구속 측면 경계 또는 다입자 패드/AM 곡면 구속을 도입할지, 아니면 (b) 단일 클러스터에서 SE–AM `W_ad > 0`만으로 잔류 피복각(`theta_cov_phys_final_deg > 0°`)이 유지되는지 1차 분리 검증.
     - 주 하중 지표에서 `dt`-민감 단일 스텝 `peak_p`를 퇴역시키고 **`max_p_blade_window_mean` + `pinch_impulse_total` + `theta_cov_phys_final_deg` (접촉 반력 기반 잔류 피복 검증 포함)**으로 교체.

---

## 5. Codex 독립 심사 질문 (판정 요청 항목)
1. **Stage 2C 진단 검증**: 위 Section 3의 "`S` = `O(h)` 수치 용접 비수렴, `F` = 격자 안정·비점착 이탈" 진단이 `stage2c_summary.json` 및 `coating_mpm_cluster_stage2c.py`·`coating_mpm_impact_pilot.py` 실제 수식(`gap_dd`, `pad=1.0*h`, `cutoff=R_AM+1.5*h`, `allow=gap/dt`)과 100% 부합하는지, 혹은 우리가 놓친 **제2의 `O(h)`/`O(dt)` 원인**이 있는지 지적해 주세요.
2. **Stage 3 설계 타당성 및 누락 리스크**:
   - `F`(다중필드) + 유한 `W_ad > 0` 응집 접촉을 MPM 격자 노드 투영(`project_disk_se_contact` / `GapProjector`)에 넣을 때 발생할 수 있는 **격자 의존성(mesh-dependent cohesive energy), 에너지 보존/소산 위배, `dt` 민감성, 인장 불안정성(tensile instability)** 위험과 이를 원천 차단할 **수식·단위시험 게이트**를 제시해 주세요.
   - 특히 **"단일 SE–AM 점착 검증(1-disk + `W_ad` 격자/dt 수렴 테스트)"을 7-disk 클러스터(Stage 3)보다 먼저 통과해야 하는지** 단계 분리 필요성을 평가해 주세요.
3. **우선순위 조언**: `36c` 단일필드 `S` 추가 프로브(4팔)가 과학적 가치가 있는지(권장 `SKIP` vs `RUN`), 아니면 즉시 Stage 2C 아카이빙 후 Stage 3A(1-disk `W_ad` 검증)로 넘어가는 것이 맞는지 판정해 주세요.

## 6. 절대 금지 및 산출물 형식
- **금지**: 원 저장소 수정·커밋·`git push`, 원격 SSH/SCP, 본 연산 투입(0건).
- **산출물**: **`STAGE3_DESIGN_GO` / `STAGE3_DESIGN_REVISE`** 판정 + P0/P1 설계 조건·수식 게이트 목록을 `<Windows 사용자 폴더>\Documents\Codex\audit_design_coating_stage3_1204\delivery\REVIEW.md`에 정리해 주세요.
