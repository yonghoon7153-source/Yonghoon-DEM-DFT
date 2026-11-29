# Rint ② 세 침대 이온 전도도 (σ_ion) 등록 — SBE · arm2 · DBE + 고정 기하 대조 (결과 0 건 · 2026-11-29)

> 개정 1 (11-30) — agy 반박 RINT2-PV3-1129 처분 · 1저자 11-30 결정 (Q1 · Q3 · Q4 권고대로 · Q2 = 예전 원고 컬러바 규약) · 바뀐 곳 = §2 · §3 · §4 · §6 · §7 · §8 · §9 · §10 · §11 Q3 (수정 계획 `docs/reviews/rint2_pv3_fix_plan_20261130.md` §7)

> 1저자 11-29 19:49 KST (agy 쪽지 `docs/collab/agy_to_claude/20261129-1052_rint2-r-manuscript-framing-arm12-and-ion-solver-plan.md` §2 · `docs/collab/agy_to_claude/20261129-1056_rint2-r-sbe-dbe-current-density-ion-electron-addendum.md` §1) — *이온 전도도 솔버 계산도 논문에 추가 · SBE (PTFE 1.0 · SDCP 0) · arm2 (PTFE 0.5 · SDCP 0) · DBE (PTFE 0.5 · SDCP 0.5) 세 침대 모두*.
> **봉인 R 밖의 별도 등록** — 봉인 코드 (`29643188524f`) · 봉인 등록 · 사슬 · 원장 · GPU 일정 무변경 (실행 = 12-05 주 판정 뒤 · 지연 0 h).  **결과 0 건.**
> ⚠ 한정 — 쓴 사람 (Claude) 과 1저자는 **옛 세대** 이온 비를 봤다 (10-20 최종 16 팔: DBE/SBE σ_ion 비 1.0087 · VGCF 10 GPa 침대 · PTFE centerline · CLAUDE.md 에 적힘).  **새 세대** (VGCF 100 GPa 침대 · face_alpha) 이온 값은 아무도 본 적 없다 — 봉인 R 단위와 부록 팔은 전부 σ_e 전용 (LEAN 2) 이다.  그래도 수치 예측은 적지 않는다 (단조 검사만 · §7).

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (결과 전 고정) | 닫지 않는 것 |
|---|---|
| 침대 · 칸 · 이온 표현 · 격자 · origin 규칙 · 수렴 조건 (§3 · §5) | 실행 (12-05 뒤 · 1저자 GO) |
| 절대값 앵커 규칙 선택지 (§4 · 1저자 Q) | 값 · 해석 |
| 단조 검사 (도구 결함 판정 · §7) · 해석 규칙 (§8) | 이온 쪽 계면 저항 (Rint 는 전자 축만) |
| 실행 경로 · 시험 먼저 목록 (§9) | 구현 (아직 없음) |

## 1. 무엇을 묻나

- 같은 세 침대 · 같은 격자 · 같은 PTFE 연산자 (face_alpha) 에서 **이온 기하 인자** f = σ_ion / σ_SE 와 수송 tortuosity (tau2 = φ_SE / f · 제곱근 아님) 가 침대마다 얼마인가.
- **고정 기하 대조** (§5 I1 · I2 · I4) 로, 같은 침대 안에서 PTFE 의 이온 차단 몫과 SDCP 의 이온 몫이 얼마인가.
- σ_ion 은 탄소 접합 · PTFE–접합 법칙 (P0 · P1) · R_j · c 와 무관하다 (탄소는 이온 절연 · 접합은 전자 축만) — 법칙 · R_j 별로 나누지 않는다.

## 2. 침대 · 기하 (이미 리포에 있는 기하 · 풀이 없음)

| 침대 | PTFE · SDCP wt% | 두께 · 기공률 | SE 점 | face_alpha 이온 면 (S0 · 'off' 격자 · arm 0) |
|---|---|---|---|---|
| SBE (`kit_SBE_vgcf100`) | 1.0 · 0 | 72.534 µm · 7.86 % | 66,044,152 | SE\|SE α<1 면 1,903,165 (그중 α=0 152,876) · 막힌 면적 19,657.1 µm² |
| `arm2` (새 침대 ②) | 0.5 · 0 | 72.534 µm · 8.599 % | 66,044,152 | 미셈 (§9 G0 에서 센다) |
| DBE (`kit_DBE_sdcp1um_vgcf100`) | 0.5 · 0.5 | 72.534 µm · 7.368 % | 66,044,152 | SE\|SE α<1 면 923,565 (그중 α=0 72,544) · 9,489.6 µm² + SDCP\|SE 14,292 (1,112) · 145.7 µm² |

출처: SBE = `docs/data/rint2_s0_sbe_20261108/files/sdcp/ca1_s0_sbe_20261106_memfix/s0_stage1_kit_SBE_vgcf100.json` (`ledger.alpha.faces.ionic`) · DBE = `docs/data/rint2_s0_dbe_20261118/files/a2/s0_stage2_kit_DBE_sdcp1um_vgcf100.summary.json` · `arm2` 두께 · 기공률 · 점 수 = agy 쪽지 `docs/collab/agy_to_claude/20261127-0436_rint2-r-merge1-exp12-and-bed2-pass.md` §3 (② 침대 점검).

- **기공률 차 = 같은 두께에서 시딩된 고체 부피 차** (다짐 차 아님) — [정정 11-30 · PV3-P103] 분모 = 침대 부피 50.0² × 72.534 = 181,335.0 µm³ 로 반올림 안에서 닫힌다 (`arm2` − DBE 예측 1.229 %p ↔ 관측 1.231 %p · SBE − DBE 예측 +0.493 %p ↔ 관측 +0.492 %p · 옛 판의 '남는 차 [미확인]' 은 분모 결함이었다) = 부록 팔 설계 `docs/reviews/rint2_appendix_arms_manuscript_design_20261129.md` §3-3.
- DBE 의 SDCP 셀 388,910 중 265,258 (68.2 %) 은 'SDCP 없을 때' SE 셀이다 (래스터 우선순위 · 없을 때 SE 셀 21,641,435 의 1.23 %) — 이온 축에서는 그 셀이 σ_SE → σ_SDCP,ion (1/3) 으로 낮아진다 · 빈 셀 71,722 은 0 → σ_SDCP,ion 로 열린다 (같은 보고 `ledger.sdcp_cover.off`).
- **관찰 (셀 수만 · 위치 대조 전)**: SBE 'off' 격자와 DBE 'off_nosdcp' 격자 (SDCP 행 뺀 격자) 의 상별 셀 수 차 = SE −1,276 · 빈 셀 +1,473 · AM −165 · VGCF −32 (전체 약 5.47 × 10⁷ 셀).  두 침대의 SE · AM · VGCF 배치가 거의 같을 수도 있다 [추정] — 셀 단위 대조 (§9 G0) 로 확인하면, 침대 사이 차를 첨가제 몫과 나눠 읽는 근거가 된다 (확인 전에는 등록 개정 1 §7 그대로 "따로 다진 침대").

## 3. 이온 표현 (결과 전 고정)

- σ 표 = `step3_sigma.ionic_sigma_table` (생산 규약) · σ_SE = 3.0 × 10⁻³ · σ_SDCP,ion = 1.0 × 10⁻³ S/cm (payload 기본 · 비 3 : 1 = Table S2 의 비 · 등록 v2 §3-D) · AM · 탄소 = 0 · PTFE 는 face_alpha 격자에 셀이 없다.
- **PTFE = face_alpha 이온 면** — 봉인 R 과 같은 연산자 (`s1-face-alpha-v1` · K 8 · rope · 이온 가능 sid {5, 6, 8}) · 같은 계획 함수 (`ptfe_face_alpha.build_plan`, channel = ionic).
  - [정정 11-30 · PV3-P202] 이 표현이 놓치는 몫 셋 (판 결합 면 · 격자 밖 PTFE 점 셀 · 캡슐 합집합 미계산 → 부피 비 = 명목 상한) = §10.
- **쓰지 않는 것**: D13 `apply_ptfe_blocking` (block 0.17 µm = vox 0.12 펠릿 RVE 의 사후 선택 명목값 · Codex R7 = `CALIB_FROZEN_WITH_REPRESENTATION_FAILURE` · `docs/reviews/pellet_calib_freeze_20260825.md` §3 · §4c) — face_alpha 와 같이 쓰면 PTFE 를 두 번 표현한다.  펠릿 SDCP 이온 0.62 × 10⁻³ (RVE 규약 의존 · 상수 이식 금지) 도 쓰지 않는다 (주 값 · 감도 칸 어디에도 · SDCP 이온 σ 의 폭은 I1 (0) · I3 (= σ_SE) 로 본다).
- 격자 = vox 0.15 · 판 규칙 `p2-occupied-surface-first` · 주기 아님 · origin = 사슬 `origins_for(0.15)` 의 arm 0 · 1 · 2 (봉인 R 단위와 같은 셋).
- 수렴 = rtol 1 × 10⁻¹² (봉인 R 계획 `step3_rtol` 과 같음) · `run_contract.conv_ok` · 판 전류 불균형 (위 · 아래) 기록 · 실패 = 결손 (0 으로 세지 않는다).
- [정정 11-30 · PV3-P201] 수렴 증서 = `step3_sigma.CONV_CERT` 켬 (`step3_conv_cert.certify` · 접합 없는 풀이에서도 돈다 · `scripts/step3_sigma.py` L2367–2389 · 증서 실패 = 미수렴 = 결손) — §7 띠의 재료.

## 4. 절대값 앵커 (σ₀,eff) — 1저자 Q1

이온 상을 모두 같은 배수로 바꾸면 σ_ion 은 정확히 비례한다 (등록 v2 §3-D) — f · tau2 · 침대 사이 비 · 고정 기하 몫은 앵커와 무관하다.  절대값만 고른다.

| 안 | 규칙 | 결과 |
|---|---|---|
| **(가)** 새 세대에 다시 맞춤 | σ₀,eff = 0.137 mS/cm / f_SBE,new (등록 v2 §3-D 규칙 그대로 · Bazzoun 2026 CAM 70 wt% 복합 EIS · 400 MPa) · SDCP 이온 = 같은 배수 | SBE σ_ion = 0.137 (맞춘 값) · 모형 출력 = 비 · f · tau2 |
| (나) Table S2 값 고정 | σ₀,eff = 7.45 × 10⁻⁴ S/cm (옛 세대 f_SBE 0.18395 로 정한 값) | SBE σ_ion ≠ 0.137 (세대 차) · Table S2 각주가 옛 세대를 가리킨다 |

- 권고 **(가)** — 원고 문장 "SBE 모형이 복합 EIS 값과 같도록 σ₀,eff 를 정했다" 가 새 세대에서도 참으로 남는다.  어느 쪽이든 풀이는 σ_SE 3.0 × 10⁻³ 한 번 (f 를 얻고) · 절대값 = 산술 (다시 돌리지 않음).
- 한정 (등록 v2 §3-D 그대로): Bazzoun 전극은 VGCF · PTFE 없음 · 400 vs 300 MPa · 반복 ±11 % · 접촉 · 입계 저항을 bulk 유효값에 뭉뚱그린 값 (재료 물성 아님).
- [정정 11-30 · PV3-P206] **주 출력 = 무차원** (f · tau2 · 침대 비 · 고정 기하 몫 I1–I4) · **절대 σ_ion = 보조 환산** — SBE 한 점 앵커 ((가) σ₀,eff = 0.137 mS/cm / f_SBE,new) 와 SDCP 이온 σ = SE 의 1/3 가정 (Table S2 "Assumed") 에 걸린다: 그 앵커가 DBE 의 절대 σ_SDCP,ion (= σ₀,eff / 3) 까지 같이 옮긴다.  (DBE 의 f 도 SDCP 1/3 가정에 걸린다 — 그 폭 = I1 (0) · I3 (= σ_SE) · §5.)

## 5. 칸 (결과 전 고정)

| 칸 | 침대 | 바꾸는 것 (나머지 = §3) | 목적 |
|---|---|---|---|
| I0-SBE · I0-A2 · I0-DBE | 각 침대 | 없음 (주) | f · tau2 |
| I1 | DBE | σ_SDCP,ion = 0 | SDCP 셀을 이온 절연으로 둔 대조 |
| I2-SBE · I2-A2 · I2-DBE | 각 침대 | face_alpha 이온 면 끔 (α = 1 · 같은 sid 격자) | PTFE 이온 차단 몫 (고정 기하) |
| I4 | DBE | SDCP 행을 뺀 격자 ('off_nosdcp' = S0 도구가 이미 만드는 격자) · face_alpha 계획은 그 격자에서 같은 함수로 다시 만든다 | SDCP 없는 같은 기하 (나머지 상 위치 그대로 · SDCP 자리 = 그 아래 상) |
| I3 (선택) | DBE | σ_SDCP,ion = σ_SE | SDCP 이온 σ 가정의 위쪽 끝 |

- 칸마다 팔 셋 (arm 0 · 1 · 2).  **origin 규칙** (봉인 R §3-3 꼴 · 새 숫자 없음): 세 팔 f 의 ln(max/min) ≤ 0.02 → 세 팔 평균 보고 · 넘으면 8 팔 (arm 0–7) 평균 + 표지 `ION_ORIGIN_SENSITIVE` (그 칸의 고정 기하 몫 문장 보류).
- 풀이 수 = (3 + 1 + 3 + 1) × 3 = 24 (+ I3 3) · origin 확장 시 칸당 +5.

## 6. 보고 칸 (판정 아님)

- 칸마다: f (팔 평균 · 팔 산포 · 팔 셋 값) · σ_ion 절대값 (§4 산술 · 보조 환산) · φ_SE,grid (판 사이 SE 셀 분율 · 풀이한 격자와 같은 정의) · tau2 = φ_SE,grid / f (이름 = 수송 tortuosity · 정의 한 줄 병기) · 판 전류 불균형 · 수렴 · face_alpha 이온 면 기록 (행 수 · α=0 · 막힌 면적 · S0 와 같은 함수).
- [정정 11-30 · PV3-P202] φ_SE,grid 한정 — 'off' 격자 (PTFE 를 셀로 찍지 않는 격자) 의 분율이라 PTFE 부피를 빼지 않는다 (격자 밖 PTFE 점이 든 SE 셀도 SE 로 센다 · §10) → tau2 정의 한 줄에 이 한정을 같이 적는다.
- 고정 기하 몫: PTFE 차단 = (f(I2) − f(I0)) / f(I2) (침대마다) · SDCP = f(I0-DBE) − f(I4) (부호 그대로) · SDCP 절연 대조 = f(I0-DBE) − f(I1).
- DBE 의 SDCP 는 이온도 나른다 — tau2 는 SE 만 세고, SDCP 이온 몫은 I1 · I4 로 따로 적는다.

## 7. 단조 검사 (도구 결함 판정 · 결과 전 고정)

- E1: f(I2) ≥ f(I0) — 모든 침대 · 모든 팔 (막힌 면을 여는 것).
- E2: f(I1) ≤ f(I0-DBE) (SDCP 셀 σ 를 0 으로 낮춤).
- E3 (I3 를 돌리면): f(I3) ≥ f(I0-DBE).
- 판정 꼴 = 부록 팔 등록 개정 1 §4 와 같다: 위반 = 작아야 할 쪽의 아래 끝 > 커야 할 쪽의 위 끝 (예: E1 위반 = f_lo(I0) > f_hi(I2)) · 점값 역전인데 두 띠가 겹치면 `MONO_UNDETERMINED` (보고만) · 위반 = 도구 결함 → 멈추고 보고.
- [정정 11-30 · PV3-P201] **띠 = 부록 팔 판정과 같은 함수** — 이온 풀이도 `CONV_CERT` 를 켜고 (§3) 사슬 `arm_band` (`scripts/rint_r_chain.py` L670 · 띠 = [scale · target_lo, scale · target_hi] = 증서 `step3_conv_cert.target_bracket` (L440) 의 판 전류 변분 구간을 σ 로 옮긴 것 · 부록 팔 `check-mono` 와 같은 함수) 로 만든다 · f 띠 = σ 띠 ÷ σ_SE · 이온 팔 기록에도 그 함수가 읽는 증서 칸을 싣는다 (구현 때 · 시험 먼저 §9 (f)).  옛 문장 ("띠 = 수렴 잔차에서 정한 상대 오차") 은 철회 — 잔차 ‖r‖/‖b‖ 는 판 전류 오차를 묶지 못한다 (agy 반례: 판 결합 10⁶ 인 두 마디 사슬에서 상대 잔차 5 × 10⁻⁷ 인데 판 전류 상대 오차 0.5).
- I4 는 단조 검사 대상이 아니다 (SDCP 자리가 그 아래 상으로 바뀌어 σ 가 오를 수도 내릴 수도 있다).

## 8. 해석 규칙 (원고 · 보고)

- [정정 11-30 · PV3-P206] 원고 · 보고의 **주 숫자 = 무차원** (f · tau2 · 침대 비 · 고정 기하 몫 I1–I4) · 절대 σ_ion 은 **보조 환산** (§4 — SBE 한 점 앵커 + SDCP 1/3 가정에 걸림) 으로만 적는다.
- 인과 이름 ("PTFE 이온 차단 몫" · "SDCP 이온 몫") 은 **고정 기하 대조 (I1 · I2 · I4) 에만** 쓴다.
- 침대 사이 (`arm2` − SBE · DBE − `arm2`) = 참고 — 첨가제 배치 · 부피 분모 · 기공률 (= 고체 부피) 이 함께 다르다.  "PTFE 감량 효과" · "SDCP 효과" 라 부르지 않는다.
- I1 의 차에는 SDCP 가 덮은 SE 셀 265,258 (σ_SE → 0) 의 몫이 섞여 있다 — I4 와 나란히 쓴다.
- 이 모형의 σ_ion 은 SE–SE · SE–AM 계면 저항이 없는 **CONTACT_FREE 상한** (CL-81) 이다 — 실험 앵커 대비 절대값 일치를 "검증" 이라 쓰지 않는다 (§4 는 보정 한 점).
- 펠릿 D13 (neat 3.57 · +PTFE 0.97 · +SDCP 2.86 mS/cm) 은 전극이 아니다 — "PTFE 가 SDCP 보다 이온을 훨씬 더 막는다" 는 **방향** 대조로만 SI 에 쓴다 (모형 쪽 = I2 몫 대 I1 · I4 몫).

## 9. 실행 경로 · 시험 먼저 (구현 = 12-05 전 가능 · 실행 = 12-05 뒤)

- **경로 (권고)** = 새 파일 하나 (이온만 · 봉인 파일 무변경): S0 도구 (`scripts/ca_s0_census.py`) 의 `capture_raster_inputs` (생산 payload 를 이 프로세스에서 돌려 `step3_sigma.rasterize` 첫 호출 인자를 잡는다) → 생산 rasterize · 'off' / 'off_nosdcp' 격자 → `ptfe_face_alpha.build_plan` (ionic) → `step3_sigma.solve_sigma_z` (이온 표 · face_alpha) — 접합 없음.
  - 대안: 러너 `PTFE_STAMP=face_alpha LEAN=3` (σ_e + σ_ion) — 이온은 같지만 σ_e (접합 · 칸당 13–17 h) 를 다시 푼다 → 권고 안 함.
- **G0 (CPU · 풀이 없음 · 먼저)**: ① 세 침대 arm 0 격자 지문 · 상별 셀 수 = S0 보고 (SBE · DBE) · `arm2` = 새로 기록 ② SBE 'off' ↔ DBE 'off_nosdcp' · `arm2` 'off' ↔ DBE 'off_nosdcp' 셀 단위 같은 sid 비율 (§2 관찰 확인) ③ `arm2` face_alpha 이온 면 기록.
- **시험 먼저 (합성 · 고치기 전 실패 확인 뒤 구현)**: (a) face_alpha 이온 면 한 개 격자의 손 계산 컨덕턴스 (b) α = 1 이면 face_alpha 없는 풀이와 비트 같음 (c) σ_SDCP,ion = 0 이면 SDCP 셀 빈칸과 σ · n_dof 비트 같음 (d) 판 전류 균형 (e) 생산 침대 arm 0 지문 = S0 보고 (DBE `sid_off_fp` · SBE `sid_off_fp`) (f) E1 · E2 판정 함수 변이 (띠 · 겹침 · 결손 · 띠 = §7 증서 구간).
  - [정정 11-30 · PV3-P202] (e) 에 **3 origin 포착 대조**를 더한다 — `capture_raster_inputs` (`scripts/ca_s0_census.py` L1253) 는 argv 한 번에 origin 하나의 `rasterize` 첫 호출 입력만 잡는다 → arm 0 · 1 · 2 (`rint_r_chain.origins_for(0.15)` · `scripts/rint_r_chain.py` L1138) 마다 argv 에 `--step3-origin-shift` 를 넘겨 따로 잡는다 (생산 payload 는 그 이동에 맞춰 `box_lo` · `z_bot_um` · `z_top_um` 을 함께 옮긴다 · `scripts/mpm_webapp_payload.py` L2339–2357 · L2538 — 잡은 입력을 손으로 옮기지 않는다) · 시험 = 세 origin 의 잡은 입력 · 격자 지문이 같은 argv 로 돈 생산 payload 래스터와 같다.
- 비용 = 첫 런 실측으로 정한다 [어림 없음 · 접합 없음 · 대비 3 : 1 이라 σ_e 풀이보다 훨씬 짧을 것 · 추정] · 기계 = 12-05 뒤 빈 GPU (또는 CPU) · 1저자 GO.

## 10. 한계 · 하지 않을 말

- 세 침대 모두 PTFE 뭉침 · NCM 감쌈 · 둘레 틈이 없다 · 침대마다 한 실현.
- face_alpha 는 PTFE 를 rope 캡슐 면 개구율로 표현한다 (캡슐 부피 = 실제 PTFE 부피의 0.643 (SBE) · 0.633 (DBE) 배 · S0 `ledger.capsule.volume_ratio`) — "PTFE 가 이만큼 이온을 막는다" 는 이 표현 안의 값이다.
- [정정 11-30 · PV3-P202] face_alpha 이온 표현이 놓치는 몫 셋 (agy 코드 · 원자료 대조 · 내가 S0 JSON 에서 다시 셈):
  - **판 결합 면** — 셀 ↔ 판 결합 면에는 α 를 걸지 않는다 (배율 1 · 캡슐이 판 쪽 면을 가로지르는 기둥 수만 기록 · `plate_rule = 'v0-not-applied'` · `scripts/ptfe_face_alpha.py` L59 · L611).
  - **격자 밖 PTFE 점 셀** — 'off' 격자는 PTFE 를 셀로 찍지 않아 PTFE 점이 든 셀이 그 상으로 남는다 (벌크 부피 희석 0 · 면 α 만 걸린다): 이온 상 = SBE SE 155,779 셀 (SE 셀의 0.72 %) · DBE SE 75,527 (SE 셀의 0.35 %) + SDCP 1,441 (SDCP 셀의 0.37 %) (S0 `ledger.alpha.off_grid_ptfe_point_cells` · 분모 = `raster.cells_by_sid.off`).
  - **캡슐 합집합 미계산** — 위 0.643 · 0.633 은 겹침 · 굽힘을 빼지 않은 명목 튜브 부피 비 = **명목 상한** (`capsule_union_um3 = None` · `not_computed_v0` · `scripts/ptfe_face_alpha.py` L733–742) · 지름 = rope Ø0.248 µm 규약 선택 (`DIA_UNCHECKED`).
- σ_SDCP,ion 1/3 = 가정 (Table S2 · "Assumed").
- 이온 쪽 계면 저항 (SE–SE 협착) 없음 — 접촉망 (Holm) 판과 직접 비교하지 않는다.

## 11. 사용자가 정할 것

- **Q1** 절대값 앵커 — 권고: (가) 새 세대에 다시 맞춤.
- **Q2** I3 (SDCP 이온 = σ_SE) 를 돌릴지 — 권고: 돌린다 (싸다 · σ_SDCP,ion 가정 감도).
- **Q3** `arm1` 꼴 이온 대조 (σ_SDCP = 0 · 전자 축 `arm1` 과 짝) = I1 로 충분한지 — 권고: 예 (I1 = 이온 축의 `arm1`).  [정정 11-30 · PV3-P302] "이온 축의 `arm1`" 은 설계 메모 표현이다 — 원고 표 · 문장의 기호는 전자 `arm1` · 이온 `I1` 로 나눠 쓴다 (부록 팔 설계 §3-1).
- **Q4** 실행 경로 — 권고: 새 이온 전용 도구 (S0 가로채기 재사용) · 러너 LEAN 3 안 씀.
