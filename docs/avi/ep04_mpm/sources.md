# ep04 — S1 자료 원장 (화면 · 말의 숫자마다 출처)

> 12-09 · 대본 조수 · S2 초안 (`build_scenes.py`) 과 같은 판.  **규칙** (스킬 §3-3 · CLAUDE.md 규율 ⑥): 문헌 숫자 = litdb 정본 카드 (`origin/claude/friendly-meitner-lldvar` 끝 7044ddf6c 에서 카드 원문을 다시 열어 대조) 에 있는 값만 · 저희 계산 숫자 = 리포 기록 (경로 · 줄) 에 있는 값만 · 카드 · 기록에 없는 숫자는 대본에 넣지 않았다 (빼거나 개념 그림).  [인쇄] 원문에 적힌 값 · [판독] 그림에서 읽은 값 · [재계산] 카드가 원문 표로 다시 계산한 값 · [산술] 이 원장이 기록 값으로 계산한 값 · [관찰] 그림을 눈으로 본 것.
> 12-07 출처 표 (리포 밖 · 같은 카드 · de0ce24dc) 의 "고칠 문장" 을 반영했다 — Doux = JMCA 한 편만 · Shi 2026 은 이 편에서 뺐다 (Li 계면 · 사이클 뒤 영전류 = 이 편의 물음 밖) · Nezamabadi = 스냅숏 0.97 (곡선 끝 0.99 는 판독이라 쓰지 않음) · Sulsky 1994 는 'MPM' 이름을 쓰지 않았다 → "출발점으로 꼽히는 연구".

## 1. 문헌 숫자 (litdb 정본 카드)

| 장 | 화면 · 말 | 카드 (slug) · 자리 | 카드 값 | 떼지 않은 한정어 (화면 출처 줄 · 말) | 판정 |
|---|---|---|---|---|---|
| s01 | 2026년 · 300 MPa · 고체전해질 펠릿 약 1.6 % · 활물질 (NMC622) 펠릿 약 7.9 % 되돌아옴 | miss2026_insitu_conductivity_porosity_pressure_compaction · 표 S2 (SI p.6) · 카드 §3-2 | SE (µc-Li₅.₅PS₄.₅Cl₁.₅) **+1.62 %** (0.5880 → 0.5975 mm) · pc-NMC622 **+7.90 %** (0.2769 → 0.2988 mm) [재계산 · 표 S2 인쇄 두께] · 본문 SE "0.3−2.8 %" [인쇄] p.32832 | 단일상 펠릿 (복합 전극 아님) · 다이 안 · 최소압 110 kPa 로 놓은 뒤 · 활물질 값은 위 끝 (시료–피스톤 틈이 섞였을 수 있음 · 카드 §10) · 말 = "약" · 화면 = 1.6 · 7.9 (반올림) | OK |
| s01 | "저자들은, 고체전해질이 눌린 만큼은 대부분 남는다고 봤어요" | 같은 카드 §3-7 | *"the major fraction of the densification of μc-LPSCl is irreversible, while a significant fraction of the densification of pc-NMC622 is reversible"* [인쇄] p.32834 | 저자 판단으로 말함 ("봤어요") | OK |
| s03 | 2020년 · 50 MPa → 68.3 % · 250 MPa → 75.4 % (상대밀도 · 놓은 뒤) | doux2020_pressure_effects_sulfide_se_jmca · p.5051 · 그림 3a | 68.3 · 75.4 % [인쇄] p.5051 | 순수 Li₆PS₅Cl (NEI) 펠릿 · 성형압을 뺀 뒤 · 진밀도 분모 · 측정 때 압력 미인쇄 (출처 줄 "진밀도 분모 미인쇄") · 다른 Doux 2020 (AEM) 과 섞지 않음 · 우리 랩 표준 기공 (진밀도 1.64) 과 나란히 두지 않음 | OK |
| s03 | 약 3.8 GPa 에서 약 1.1 GPa 까지 감압 · 탄성 변형 되돌아감 · 결함으로 보이는 흔적 대부분 남음 | thompson2026_high_pressure_densification_lps_lpscl_xrd_tomography · p.6 §4.1 · 그림 5 | *"Upon decompression, the peak shift is reversible, in line with elastic lattice strain, whereas the broadening appears largely irreversible, suggesting the development of permanent microstructural defects or disorder."* [인쇄] · 감압 ≈1.1–1.8 GPa 까지 | 순수 Li₆PS₅Cl · 준등방 고압 셀 (일축 다이 아님) · 감압은 0 이 아니다 · "결함" = 저자의 해석 ("suggesting") → 말 = "결함으로 보이는 흔적" | OK |
| s04 | 이력 접촉 — 누를 때와 뗄 때 기울기가 다름 (그래프는 개념 그림 · 숫자 없음) | walton1993_chute_flow_hysteretic_normal_3d_tangential_contact_dem · p.240 §2.1 | F_N = K₁α (loading) · K₂(α − α₀) (unloading) · K₂ > K₁ [인쇄] | 접촉 하나의 법칙 (침대 탈압 계산 아님) · 그래프 = 개념 | OK |
| s04 | 변형 20 % 넘으면 점 접촉으로 못 봄 | nguyen2017_mpm_bpm_deformable_particle_compaction · p.3 | *"Above 20% of deformation, the particles are so much deformed that the contacts can no more be modeled as point contacts."* [인쇄] | 2D 원판 · 일반 무른 입자 (E 10 MPa · ν 0.45 · mm 급) | OK |
| s04 | 3차원 · 찌그러지는 입자 계산과 견주면 구슬 계산은 압력이 높아질수록 벗어남 (선은 개념 그림) | cardenasbarrantes2022_soft_spheres_3d_compaction_nscd · p.315 §3.1 · 그림 3a | *"…correctly reproduces the compaction evolution … close to the jammed state but diverges for high values of pressure due to the inability of the particles to truly deform."* [인쇄] | 3D 탄성 구 (ν 0.495 · 구 50 · 100 개) · 비교 상대 = 찌그러지는 입자 계산 (NSCD + FE · 실험 아님) · 벗어나는 자리의 숫자는 쓰지 않음 (카드 판독뿐) | OK |
| s05 | 1994년 · 소성 같은 이력은 점에 실어 둔다 | sulsky1994_mpm_particle_method_history_dependent_materials · p.180 | *"…history-dependent variables, such as plastic strain and strain-hardening parameters, can be associated with the material point…"* [인쇄] | 원문에 'MPM' 이름 0 회 → "이 방법의 출발점으로 꼽히는 연구" · 작은 변형 · 2D 예 | OK |
| s06 | 하중을 빼도 남는 소성 변형 (개념 그림 · 재료값 없음) | 같은 카드 · p.191 | *"residual plastic strains can prevent the elastic strain (and stress) from achieving a zero state even in the unloaded condition"* [인쇄] | 그래프 = 교과서 꼴 개념 (숫자 · 재료값 없음 · Codex 판의 1 % · 2 % 예시는 카드가 없어 뺐다) | OK |
| s07 | 2000년 · 알갱이마다 속도장을 따로 · 닿을 때만 밀고 미끄러지게 | bardenhagen2000_mpm_granular_multibody_frictional_contact · p.531 | *"Because the velocity field is single-valued, interpenetration of material is precluded, and also no-slip contact between impinging bodies is automatic."* [인쇄] · 알갱이마다 격자 속도장 · 마찰 접촉 · 자유 분리 | 2D · 압밀 계산 없음 | OK |
| s07 | 2017년 · 속도장이 하나면 붙어 버린다는 경고 | homel2017_mpm_field_gradient_partitioning_fracture_self_contact · §1 | *"A single velocity-field MPM solution can produce artificial 'welding' of material interfaces…"* [인쇄] | 원문 = 웹 페이지 캡처 (쪽 번호 없음 · 절로 인용) · 소성 · 압밀 없음 | OK |
| s07 | 2차원 무른 원판 300 개 · 면적 채움 0.78 → 0.97 · 마찰 0 · E 10 MPa · 항복 0.4 MPa | nezamabadi2022_mpm_cd_plastic_particle_compaction · 그림 2 · p.3–5 | Φ0 = 0.78 (그림 2a) → 스냅숏 0.97 (그림 2) [인쇄] · *"no friction is introduced"* · E 10 MPa · ν 0.45 · σ_y 0.4 MPa | 2D 면적 분율 · 일반 무른 입자 (배터리 재료 아님) · 실험 검증 없음 · 곡선 끝 0.985–0.991 은 판독이라 쓰지 않음 | OK |
| s11 | 앞선 연구 범위 0.94–1.00 (마찰 0 · 무른 원판만) | 저희 등록 기준 `docs/reviews/suyoung_planA_step2_3b_rigid_se_20261202/preregistration.md` 77 행 (CB20 κ = 1 정합 띠) ← cardenasbarrantes2020_rigid_deformable_mixture_compaction_nscd · 그림 5 | 띠 [0.94, 1.00] (등록) · 카드: κ 1.0 · μ 0 φmax 0.994 [판독 · 벡터 그림 5] | 2D 초탄성 원판 (소성 아님) · 범위 = 저희 등록이 그 논문에서 잡은 띠 (출처 줄에 둘 다) | OK |

## 2. 저희 계산 숫자 (리포 기록 · 모두 개발 자료 · 판정 · 논문 숫자 아님)

| 장 | 화면 · 말 | 기록 (경로 · 줄 · 칸) | 기록 값 | 화면 · 말 값 · 한정어 | 판정 |
|---|---|---|---|---|---|
| s08 | 원판 하나 · 두 판 사이 · 개발용 재료 E 10 MPa · 항복 0.4 MPa (LPSCl 아님) | `docs/reviews/suyoung_next_registrations_20261125/reg1_contact_mini_20261125.md` 45 행 | 재료 P = E 10 MPa · ν 0.45 · 단축 항복 0.4 MPa · 경화 0 | 출처 줄 그대로 · 원판 클립 = 12-08 다시 돌린 렌더 (누름 부분 궤적 = 11-26 기록과 바이트 같음 · 판 올림 = 그림용으로 더함 · 검증 전 — 출처 줄) | OK |
| s08 | 격자 16 ↔ 32칸 14.9 % · 24 ↔ 48칸 18 % (화면 18.0 %) · 미리 정한 기준 5 % | `docs/reviews/suyoung_contact_mini_return_20261126/README.md` 5 행 | 14.8866 % · 18.0018 % · 등록선 5 % · 50 팔 완료 | 반올림 14.9 · 18 (말) / 18.0 (화면) · "기준을 넘었다" (판정 이름은 쓰지 않음) | OK |
| s08 | 힘이 잡히기 전 약 4 % · 3 % (화면 4.1 · 3.0 %) · 잡힌 뒤에만 커짐 | `docs/reviews/suyoung_plate_operator_20261126/readback_a.md` 5 · 15 · 16 행 | 검출 전 최대 4.11 · 2.97 % → 뒤 14.89 · 18.00 % | 반올림 · "판의 힘을 읽는 방식 · 닿기 시작하는 순간을 먼저 의심" = 그 기록의 다음 진단 (같은 README 7 행) | OK |
| s09 | 출발점부터 흔들림 → 질문 하나로 줄임 | `docs/reviews/suyoung_planA_step1_unload_u7u8_20261202/preregistration.md` 3 · 17–25 행 (12-02 슬림 계획 · 원판 하나에서 이미 15–18 % → 촘촘한 사다리 생략) | — | 숫자 없음 | OK |
| s10 | 원판 49개 · 누른 뒤 판 올림 · 한 덩어리의 되돌아온 양 = 늘 붙는 가짜와 소수 여덟째 자리까지 같음 · 알갱이별 (마찰 0.5) 보다 −20.2 % (격자 16칸) · −18.9 % (24칸) · 말 = "약 19–20 % 작게" | `docs/reviews/suyoung_planA_step1_unload_u7u8_20261202/results.md` 17 행 | S ↔ C2 되튐 e 와 분리 걸음이 소수 8 자리까지 일치 (16칸 V0 의 m2 압력 한 칸만 197.69302 ↔ 197.69408 MPa) · S 는 F② 대비 −20.2 % · −18.9 % | "되돌아온 양이" 로 한정 (다른 칸 하나는 끝자리가 다르다) · 표지 "2차원 상대 비교 · 실제 펠릿 값 아님" (같은 기록 `not_physical_pellet_springback: true`) · 막대 높이 = 비 0.7977 [산술] | OK |
| s11 | 무른 원판 64개 · 바닥 압력 비 1.18–1.63 배 (말 = 약 1.2–1.6 배) · 18번 모두 1보다 큼 · 막대 18 개 | `docs/reviews/suyoung_2d_k10g24_k02unload_decision_20261206.md` 35 행 · `docs/reviews/agy_master_handoff_20261206/results_summaries/stepA2c_offline_analysis.json` `analysis.k10_analysis.pressure_ratios_S_over_F05` | 18/18 > 1 · 범위 1.179–1.628 (격자 12 · 16 · 20 × 채움 0.86 · 0.90 × 출발 배치 셋) | 막대 = JSON 18 값 그대로 · 말은 "약" 으로 반올림 | OK |
| s11 | 같은 압력에서 채움 순서 (알갱이별 마찰 0 > 마찰 0.5 > 한 덩어리) 9 경우 모두 | 같은 결정안 34 행 · 같은 JSON `g20_per_seed_ordering` | 9/9 (격자 3 × 출발 배치 3) | — | OK |
| s11 | 마찰 0 알갱이별 채움 (격자 20칸) 0.947 · 0.954 · 0.954 → 범위 안 · 말 = "가장 촘촘한 격자에서" | 같은 결정안 36 행 · JSON `g20_f00_cb20_per_seed` | g20 = 0.94736 · 0.95351 · 0.95412 (3/3 안) · g16 3/3 · g12 1/3 | 점 셋 = 그 값 · 말이 격자 20칸으로 한정 | OK |
| s11 · s12 | 격자를 늘릴 때마다 값은 계속 움직임 (수렴 전) · 순서 · 방향은 그대로 · 2D 를 마침 · 24칸 미측정 | 결정안 37 · 49–52 행 · `docs/weekly_report/draft_lines_20261207.md` 259 행 | "격자를 늘리면 값은 계속 움직여 아직 수렴은 아니지만 순서와 방향은 그대로라, 2D는 여기서 마치고 …" | 1저자 12-08 Q-A1 *"권고대로"* = 문장 "2D 를 마쳤다 (순서 · 방향 확인 · 값은 수렴 전)" · "통과" 라 하지 않는다 | OK |
| s12 | 넓이의 80 % 가 단단한 활물질 (κ 0.2) · 출발 배치 셋 → 방향을 가를 수 없었다 (둘 = 오차 범위 안 · 하나 = 판정 미룸) | `docs/data/suyoung_2d_k02ul_20261207/README.md` 14 행 · 각 팔 result.json `kappa_target` 0.2 | 묶음 판정 = 한쪽이 큼 0 · 반대 0 · 밴드 안 2 · 미정 1 | "같다는 뜻이 아니다" 를 말로 · 방향 문장 없음 | OK |
| s12 (클립) | 이 배치 하나의 값: 한 덩어리 되튐 11.1 % · 알갱이별 14.8 % · 활물질 51 + 전해질 13 · 마찰 0.5 · 격자 16칸 | `docs/data/suyoung_2d_k02ul_20261207/K02UL_A05_g16_s303/result.json` · `docs/data/suyoung_2d_k02ul_20261207/K02UL_F05_g16_s303/result.json` `e_springback` | 0.11124 · 0.14813 · `n_se_disks` 13 | 클립 안 글 = "이 배치 하나의 값 · 개발 자료 · 2D 상대 비교 · 실제 펠릿 값 아님 · 자격 검사 전 값" · 말 = "달라 보입니다" 까지 (방향 아님) | OK |
| s13 | 상자 20 × 20 × 18 µm · 활물질 16 개 (지름 6 µm) · 전해질 2555 개 (지름 1 µm) · 300 MPa · 칸으로 센 빈틈 27.8 % (눌린 상태) → 34.7 % (판 올린 뒤) | `docs/data/suyoung_3d_wave1d_ibb_20261207/w1d_m3_mu25_v0025_8c.json` `box_um` · `n_am` · `d_am_um` · `n_se` · `d_se_um` · `target_gpa` · `voxel_load.eps_voxel` · `voxel_unload.eps_voxel` | 20 · 20 · 18 · 16 · 6.0 · 2555 · 1.0 · 0.3 GPa · 0.2783 · 0.34663 | 빈틈 = 상자 전체 칸 (활물질 포함) · 반올림 · 표지 "판정에 쓰지 않는 개발 자료" (같은 폴더 README '1저자 판정' 절 = 완결 6 팔의 값 = 개발 자료 · 판정에 쓰지 않음) | OK |
| s13 | 전해질 알갱이는 아직 거의 동그라미 · 찌그러져 틈을 메운 단면 = 아직 없음 | s20 데이터 장면 (12-08 · 같은 팔의 상태 파일 · sha256 5a36f7adc004cda1615be88edb6707c577fc0837a68c4baa3f2cf27412c7eb38 = 위 JSON `state_npz_sha256`) · `docs/reviews/dem_redesign_direction_20261109/seminar_feedback_20261113.md` 10 · 23 행 (완료 기준 = 한 모델이 계산한 변형된 단면) | — | [관찰] 단면 그림을 눈으로 본 것 (모양 지표 숫자는 쓰지 않음) | OK |
| s14 | 같은 3D 계산을 바둑판에 대해 반 칸 옮김 → 수송 tortuosity 약 6 % 차이 (화면 6.0 %) · 미리 정한 기준 5 % | `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/hold_diagnosis_20261208.md` §1 표 (`shift_rel_tau2` 0.05971) · `docs/data/suyoung_3d_wave1e_stage0_20261209/README.md` 49 행 (이동 0.0597) · 문턱 = `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/plan_after_hold_v2_20261208.md` 34 행 (이동 τ² 0.05) | 0.05971 = \|7.3205 − 6.8834\| ÷ 7.3205 | 수송 tortuosity = φ·σ₀/σ_eff (문헌의 tortuosity factor · 제곱근 아님) — 화면 정의 줄 · 구불구불한 경로를 그리지 않음 · 기하학적 tortuosity 와 섞지 않음 | OK |
| s14 | 세 몫: 재는 창의 자리 48 % · 칸에 칠하는 위치 −17 % (반대쪽) · 계산이 다르게 흘러감 69 % · 합 100 % | `docs/data/suyoung_3d_wave1e_stage0_20261209/README.md` '몫 나눔' 표 | Δ_total −0.4371 · 창 −0.2085 (\|창\|/\|Δ\| = 0.477) · 복셀화 +0.0722 (반대 부호) · 동역학 −0.3008 | 48 % = 기록 0.477 · −17 % = +0.0722 ÷ −0.4371 = −0.165 [산술] · 69 % = −0.3008 ÷ −0.4371 = 0.688 [산술] · 합 = 항등식 (같은 README) · 한정 = "한 짝 · 저장 상태 여덟 · 보고용 값 (판정 아님)" (출처 줄 · 등록 §12 일반화 아님) | OK |
| s14 | 반 칸 옮긴 계산에서 재는 창은 반 칸 올라갔는데 실제 아래판은 그대로 | 계획 v2 §1 표 (P1-01 · "④ 에는 z 창 오프셋이 실제로 있다") · `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/hold_diagnosis_20261208.md` [정정 12-08 · P1-01] (④ 의 z 이동은 실제 바닥을 옮기지 못했다 · 명목 바닥 · 복셀 창만 +0.5 dx) | — | 숫자 없음 · "아래판" = 기록의 바닥 (뚜껑 = 윗판) | OK |
| s14 | 미리 정한 규칙: 창의 몫 ≥ 절반이면 계산기부터 고친다 · 48 % 라 규칙으로 못 정함 → 고치는 쪽을 고름 · 다음 = 시험 먼저 → 아래판 · 윗판 처리 고침 → 새로 등록 · 다시 계산 | `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/stage0_registration_20261208.md` §6 (창 몫 ≥ ½ → (ii)) · 단계 0 README '길 규칙 제안' (행 4 = 1저자) · 계획 v2 머리 12-09 결정 줄 (길 (ii) · 시험 먼저 → 고침 → 비트 증명 → 새 등록 → GO) | — | 규칙이 낸 것은 '제안' · 결정 = 1저자 (말 = "저희는 고치는 쪽을 골랐습니다") · 비트 증명 단계는 줄여 말함 · 내부 이름 (길 · 행 · 웨이브 이름) 은 쓰지 않음 | OK |
| s15 | 검증 사다리 (원판 하나 ✓ · 2D 여러 알갱이 ✓ · 3D … · 단면 그림 · 실험 비교 = 다음) | 위 기록들 · 12-08 스토리라인 v2 (M8) · 세미나 피드백 (완료 기준) | — | ✓ = "그 단계에서 본 것" (통과 판정 아님 · 2D = 순서 · 방향 · 값은 수렴 전) | OK |

## 3. 화면에만 있는 숫자 (데이터 아님)

- 장 번호 표지 `NN / 16` · 끝 화면 "4편" (시리즈 순서 · `docs/avi/series_plan.md`) · 출처 줄의 날짜 · 권 · 쪽 · 그림 번호.
- s04 · s06 · s13a · s16 의 그림 = 개념 그림 (화면 머리 · 출처 줄에 '개념 그림' 표지 · 숫자 없음 · 알갱이 수는 줄여 그림).

## 4. 자산 sha256 (리포 밖 · `prep_assets.py` 가 대조)

- 원본 sha256 = `brief.md` §5 표 · `prep_assets.py` 의 `EXPECTED` (둘이 같다).
- 데이터 장면 셋 · 원판 렌더 = 12-07 · 12-08 산출물 (리포 밖) — 그 장면 안 글의 숫자는 위 §2 의 기록 값과 같다 (s14 = 활물질 51 · 전해질 13 · s17 = 위 s12 클립 줄 · s20 = 위 s13 줄 + 칸 0.125 µm = JSON `dx_um` · 지름당 8 칸 = `cells_per_d_se`).
- ⚠ s20 장면 오른쪽 위 표지 "판단 대기" = 12-08 기록 ("판정에 쓰지 않음") 과 낱말이 어긋남 → 이 초안은 그 아래에 "판정에 쓰지 않는 개발 자료" 표지를 렌더러로 얹었다 · 장면 다시 렌더 = brief.md Q8.

## 5. 읽는 꼴 (말) — 읽는 법 사전 후보 (사전 자리 = docs/avi/pronunciation.md · 아직 없음)

| 글 | 읽는 꼴 (`say`) | 메모 |
|---|---|---|
| MPa | 메가파스칼 | |
| µm | 마이크로미터 | |
| DEM · MPM | 디이엠 · 엠피엠 | `korean_text.LATIN` 과 같음 |
| tortuosity | 토투오시티 | ⬜ 1저자 확인 (화면 = 영어 그대로 · 정의 줄) |
| 2D · 3D | 이차원 · 삼차원 | 화면 = 2차원 · 3차원 |
| 64개 · 49개 · 18번 · 16개 | 예순네 개 · 마흔아홉 개 · 열여덟 번 · 열여섯 개 | 개 · 번 = 고유어 수 |
| 2555개 | 이천오백오십오 개 | 화면 = 2555 (천 단위 쉼표 없음 · 보고자료 원칙) |
| Codex 판 읽기 문제 후보 (공극 · 반력 · 변위 · 영구 · 선례 · APIC · 질량) | 대본에서 그 낱말을 쓰지 않음 | 빈틈 · 판이 받는 힘 · 판이 내려간 거리 … |
