# 활성 트랙 (2026-07-15) — CLAUDE.md 에서 발췌한 전문

> CLAUDE.md 의 컨텍스트 예산을 위해 본문을 옮긴 것.
> 구속력 있는 줄은 CLAUDE.md 에 원문 그대로 남아 있다.
> 발췌: 줄 · 조각 단위 남김 목록 (블록 B 제안 A) 으로 — `scripts/context_budget.py` 는 빈 줄 없는 절을 문단으로 못 나눠 거부했다.

### ★ 활성 트랙 (2026-07-15): SDCP manuscript + STEP 파이프라인 ★
STEP1(DEM)·STEP2(MPM 압밀/payload)·STEP3(복셀 Kirchhoff σ_e/σ_ion + pore-τ +
분산 + collector) = production.  STEP4-v1(저율 선형 BV 반응분포) = payload 탑재.
**STEP4-v2(갈바노/CV 시간전개: 비선형 BV+구형확산, COMSOL 방정식-수준 패리티·selftest 내부검증 — ⚠수치 패리티 런(PyBaMM/COMSOL 매치드-조건) 대기, defense_review_20260720) = 2026-07-15 구현**
(`scripts/step4_dyn.py`, selftest 20/20, 물리·수치 2-agent 리뷰 반영; pybamm 앵커
`scripts/step4_pybamm_anchor.py`; V100 스모크→SBE/DBE rate 비교 진행).
**★ 2C CCCV 충전 완주 (2026-07-21, run_both 직렬)**: delivered CC끝 81.5/83.0(+1.5%p) → CV후
88.9/**89.6**(+0.7%p), CC ΔV 9.3mV=옴4.5+kin4.8 — 방전(7.9mV)과 대칭 = 수송-기원 양방향 확인.
rate-capability 이득(열역학 용량 아님), 원장 §5.5.
**★ R_int 풀셀/사이클 프로젝트 (2026-07-20~21, docs/project_rint_fullcell_cycling.md 정본)**:
Phase0 앵커조사 ✅ + R_int(N) reference 설계(다-항: R_contact[Holm−0.5+R_ct−1]+R_tort[SE이온-τ]+
R_chem(N)+R_collector(N)+Δ_special; defense 수정 반영) ✅ + **Phase1 배선 ✅**(`rint_eis_anchors.csv`
[kim2025 pdf_verified 최고앵커]·킷 `--step4-r-int`·webapp `&s4rint=`·σ_apparent pristine/cycled 분리
=§6.1 MIX 해소) + **A11-② `rint_cycle_traj.py`**(양끝-고정 assumed-form 밴드 + 체크포인트 명령) ✅.
Phase2 진행: DBE 2C R_int={0 ✅ 89.6%, 10 V100 실행중}.  **step4 운전-φ(z) export 추가**(viz phi_z:
φ_e µV-평평 vs φ_i 수십mV 미러 — 새 런부터).  실측 분해: 2C 옴강하 전자 0.01-0.03mV vs 이온 84-90mV.
**백로그 A5~ 일괄 진행(2026-07-21)**: A13 pore-PNM ✅(nearest-seed; watershed_ift 오분할 기각) ·
A7 graded-z ✅(--poro-grad 총량고정 게이트 + cb K=8 설계프로파일) · **A8 NCA ✅스캐폴딩**(★검증이
E=175 배선 차단 — Kang "assumed"+Koerver umbrella, 140 vs 175=출처-방법 artifact; --cam nca는 σ_e만
Amin-태그 배선, docs/nca_material_preset.md) · A10 시간축분업 명문화 ✅.  defense 리뷰 정본:
docs/defense_review_20260720.md (COMSOL-대체 verdict: σ-삼중+미세구조 필드=대체 가능[Bazzoun 입증],
잔여 1조각=STEP4 PyBaMM 패리티 런).
**★ bimodal 준비 (2026-07-21, SDCP 후 직행 예정)**: STEP4 per-particle 전기화학 분리 구현+3각리뷰
20건 반영+커밋 — RadialDiffusion D [n_p]·i0_p(진폭만, 모양 공유)·`--d-s-poly/--d-s-sc/--i0-poly/
--i0-sc/--am-split-um`(반경문턱 3.5µm, 기본 미사용=bitwise 동일 경로·기본값 없음 §F1)·킷
`--step4-ds-*` env override+`_dsP..S..` 태그+생성시점 베드-분리 거부·viz am_electro_split 병기·
selftest +4 전체 PASS.  **SC/PC 앵커 (41건 적대검증 완료)**: `docs/ncm_sc_poly_electrochem_anchors.md`
+CSV — ★핵심: 액체-셀 "PC 1오더 빠름"(Trevisanello)은 균열-전해액 침투 기전 → **ASSB에선 역전**
(Ruess/Jung: SE 침투불가, 5C SC74/PC42%) → poly=Chen2020 4e-15(2차입자-반경 규약)…3e-14(FEM 체인,
현행 기본값=측정 아님 명기), SC=1.5e-15–1e-14 밴드; **i0 SC/PC 정량 부재 확인 → 값 미지정, 스윕 전용.**
**★ A10 v1 구현+실전+리뷰 (2026-07-22)**: `docs/a10_cycle_chemomech_design.md` — 앵커(Bucci
G_c 2.8±1.8·ΔV≈3% 개시·Γ<1000 게이트; Parks poly +19% 팽창=격자 −5.1%와 부호 반대; Kang&Shin
R_int(N) 4.4×/1.5× 검증타깃; **[출처 정정 2026-08-19]** LIGGGHTS ±6% 반경진동 선례 =
`litdb/papers/dem_mechanical_stresses_ssb_electrode_cycling.md` (ESM 2024) — ⚠ 옛 표기의
"Alabdali" 는 `alabdali2023_cgmd_wet_manufacturing_ssb_cathode` (JPS 580, 233427) 로 읽히는데
**그 논문이 아니다**: 그쪽은 LAMMPS 이고 사이클도 ±6%도 응력 출력도 없다).  `scripts/cycle_contact_ledger.py`
(옵션 A 접촉-원장 후처리): 사이클당 AM 수축→접촉 개구 Bucci CZM 판정→f_broken/A_rel/R_ct몫/
σ_rel/Γ* 궤적, CYCLE-STEP 1~5 스텝화.  **첫 실런(WSL 100cyc): mono R_ct 1.05× vs bimodal 1.51×**
(Kang&Shin U-NCA 1.5×/B-NCA 4.4× 방향·즉시파단·Γ* 393vs1100 판별 = 3앵커 동시 정합; 헤드라인 =
"접촉-기계 몫 vs 화학 몫" 분해).  **3각 적대리뷰(wf_60455c5a) 6건 수정**: ①rnm_sigma 고립노드
특이계→연결성분 제한 근본수정(퍼콜 미퍼콜 오진 차단) ②AM-AM 범주오류(δcr=SE-상 cohesive를
강체접촉에 오용)→AM-SE+SE-SE만 CZM·AM-AM 재폐합(σ_e_rel 0.21→**1.000 정정**, 열화=반응면
R_ct만=Yun 정합) ③R* 감쇄반경 프록시 ④forbid/partial/elastic 3-모드 재습윤(§5-4) ⑤Γ* 라벨·가드.
selftest 6/6 PASS.  ⚠ σ_e_rel 재실런 필요(≈1 예상), R_ct·σ_ion·Γ*는 불변.  **메커니즘 확정·스택압↔
재습윤 매핑은 §5 미결(사용자 논의).**
**★ 2회 코드리뷰 + poly-mode 정합 (2026-07-22, code/electrochem/physics 3렌즈)**: bimodal 1.51× 헤드라인은
`--poly-mode shrink-proxy`(v1 COMMON-SHRINK: poly도 수축→계면 debond) 산출 — A-1 MPM(poly 외피 '팽창')과
**부호 상충**.  물리 정정(electrochem#3/물리#1): SC(2µm)=계면 debond / **poly(6µm)=입계 내부 void**(계면 유지).
→ ledger `--poly-mode expand-void` 추가(poly 계면 CZM 제외 + `poly_internal_void_frac` ASSUMED-FORM 별도보고,
σ_e 미결합=앵커 대기; selftest 7/7).  **1.51×의 poly-계면 debond 몫이 물리적으로 잘못** → expand-void 재실행 시
R_ct 성장은 SC-계면 debond 몫만 남고 poly는 내부-void로 이동(Kang&Shin bimodal 4.4× 증폭 후보=poly 내부열화).
**방향(bimodal>mono) 불변, 1.51× magnitude는 shrink-proxy 아티팩트 → 재해석 필요**(GPU A-1 앵커로 void→σ_e
결합 캘리브 후 확정).  docs/real_degrading_electrode_design.md §6 N6-b.
⚠⚠⚠ **아래 SDCP 캠페인 문단은 2026-08-13 부로 HISTORICAL — 인용 금지.**  전자·이온 이득
수치(+45.4 / +5.6 / +52.0 / +51.07 %)는 **전부 vox 0.4 µm 격자의 산물**이고, 격자를 조이면
σ_e 비는 +42.15 → +16.21 → **+8.49 %** 로 계속 내려가며 σ_ion 비는 **부호가 뒤집힌다**
(+7.42 → −0.92 %).  미수렴이라 **대체 수치도 아직 없다**.  현재 상태는 이 파일 맨 위 SR-01
절과 `docs/reviews/claims.json`(CL-24 하향판 · CL-25~28)을 볼 것.  아래는 그 시점의
기록으로만 남긴다 (prereg·실패 이력 보존 목적 — 지우지 말 것).

(⛔ 아래 문단은 철회된 이력이다 — CL-24)
SDCP 캠페인: 3.18mAh base/SBE/DBE 완료(전자 +45.4%/이온 +5.6%/반응면 +18%),
**★σ_SDCP 250 재실행 완료(2026-07-17): σ_e 3.002 = SBE 대비 +52.0% = 새 헤드라인**
(침대 byte-재현, 분담 10→7% 역행 지속, 천장의 82% 실현; 스윕 5점 완성.  같은 날 SBE
재건 1.979 +0.2% 재현.  잔여: DBE-250/SBE step4 그리드 → 본곡선 (SBE/DBE)×(0.5/1C))
**σ_SDCP 스윕 {15/50/150/1500} 완료**(+0.8/+25.8/+45.5/+63.4% — 크기는 σ_SDCP
강의존·최악 무손해·분담 역행=직렬 시그니처; `docs/data/sdcp318_sigma_sdcp_sweep/`),
잔여 = E_bind DFT(gabia).  기록: `docs/manuscript_sdcp_sigma_e_mechanism.md`(최종판)
+ `docs/sdcp_318_base_sbe_dbe_comparison.md`(수치 원장) + `docs/step4_v2_design.md`.
**★ PENDING (2026-07-19; UPDATE 2026-07-20 — webapp+kit 기본 x100=0.9084로 변경 완료, 잔여=실측 OCP앵커·I_1C규약·코퍼스 재run): STEP4 방전창 ASSB vs-Li 재산정** —
x0=0.264 · x100 **기본 0.9084**(NMC811 GITT 실측 max; webapp+kit 2026-07-20, &s4x100=로 override).  옛 x100=0.854는 Chen2020(NMC811‖*흑연* 풀셀 2.5–4.2V) 양극 stoich라, 우리 **NMC-vs-Li
반쪽셀**(=Li-금속 음극 ASSB)에선 x100서 **3.5V 조기종료**(2.5V·깊은 용량 못 뽑음).  버그 아님(창 부적합),
**SBE↔DBE 비교엔 무영향(공유창 상쇄, 3.5V절단=보수적=DBE우위 하한)**.  인프라 준비됨: `--x0/--x100` CLI
override 추가(기본 None, selftest PASS), OCP테이블 0.995·확산 x≤1 지원 → **파라미터 작업**.  재개 시:
음극/offset(Li0/Li-In 0.62V) 확정 → 실측 NMC-vs-Li OCP 앵커(외삽 대신) → x100·v_min 스윕 → I_1C 규약
문서화 → 코퍼스 재-run 범위.  전체: `docs/step4_assb_window_review.md`.

