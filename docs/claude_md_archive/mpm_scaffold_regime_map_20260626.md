# MPM scaffold porosity 신뢰성 regime map — CLAUDE.md 에서 발췌한 전문

> CLAUDE.md 의 컨텍스트 예산을 위해 본문을 옮긴 것.
> 구속력 있는 줄은 CLAUDE.md 에 원문 그대로 남아 있다.
> 발췌: 줄 · 조각 단위 남김 목록 (블록 B 제안 A) 으로 — `scripts/context_budget.py` 는 빈 줄 없는 절을 문단으로 못 나눠 거부했다.

### ★ MPM scaffold porosity 신뢰성 regime map + AM-freeze 근거 (2026-06-26) ★
Full record: docs/mpm_scaffold_reliability_and_am_freeze.md + docs/data/mpm_dem_porosity_reliability.csv
(105 cases).  계기: input_1mAh_100_15 (10:0, SE-poor, thin) scaffold MPM이 porosity 0% (비물리,
DEM 32.8%) → "다른 MPM porosity 믿을 수 있나 / porosity lock은 신뢰성 있나" 의문.
- **AM을 freeze하는 4 근거** (=AM에 물리 주면 안 되는 이유): ① frame[5] AM load-bearing은 rigid 접촉망
  현상 = DEM 영역, 연속체 MPM은 rigid 점접촉 표현 불가; ② mobile-rigid AM 넣으면 force-chain over-shielding
  36–41% (반대 비물리); ③ AM-as-material CFL/OOM blow-up (n_grid≥384); ④ DEM AM이 이미 검증된 300MPa 골격
  → 움직이면 drift.
- **신뢰성: 105 중 80개(76%) DEM↔MPM cross-validated (|gap|≤4%p)** = 신뢰 (real_14 16.7↔15.6↔exp anchor).
  실패는 **양 끝 두 corner에 국한, 반대 방향**: (a) **mono-large(10:0)+thin(1–2mAh)** → MPM 과압축
  [COLLAPSE(MPM<3,→DEM) 또는 BRACKET(target 도달했지만 MPM 하한/DEM 상한, anchor 없음, 진실 사이)];
  (b) **SE-rich(SE/sol≳50%)** → DEM ε_sphere 과압축(overlap artifact) → MPM 신뢰.  ★대조: 같은 SE/sol라도
  8mAh mono-large는 gap~0(일치), thin만 분기 → 두께(AM-obstruction)+DEM-loose가 판별.
- **porosity lock/clamp = 신뢰성 0 (조작).**  정답은 clamp가 아니라 **regime-gate**(옳은 모델 선택)+
  **DEM↔MPM 일치(|gap|≤4)를 validity 증명서로 노출**.  gap 부호로 어느 모델이 무너졌는지 진단.
  ★★ **정정 2026-08-12 — "일치 = validity 증명서" 는 hold 시대에 성립하지 않는다** (플래튼 정본
  rev6 §31, §8 "왜 지금까지 안 보였나").  **씨앗이 정답을 인코딩한다**: SE 씨앗은 `atom_2060000`
  = DEM 압축이 **끝난** 좌표이고 `solid_vol` 은 그 시점에 고정된 상수다.  스트로크가 갭+슬랙
  규모라 **운동학적 정지도 DEM ±1 %p 에 착지**한다 — 반례가 P:S 1차 런 자신(운동학 정지 확정인데
  |gap| ≤ 0.7 %p).  ⇒ **일치를 증명서로 쓰면 순환**이다.  `clamp 금지`·`regime-gate` 는 유지하되,
  증명서 역할은 **판별력 있는 검사**로 옮긴다: 갭-예측 정지 프레임 N · **정착 wallP vs target** ·
  속도 사다리 수렴.  (servo 양방향 경로는 정지 근방 왕복으로 자기보정하므로 이 진단의 직접
  사정권 밖 — 등급이 다르다.)
- **트랜드**: 중간 robust; SE-poor/mono-large 끝은 DEM 트랜드(Furnas rebound), SE-rich 끝은 MPM.  raw-MPM
  전구간 사용 금지(mono-large rebound를 과압축이 지움).  ★정정: a9_50 p10 MPM 9.31%는 over-compression
  CONFOUND → frame[3] "plastic erases dip"의 깨끗한 증거는 standalone 2D champion이지 scaffold p10 아님
  (docs/a9_50_ps_sweep_vs_bimodal266.md §발견3 caveat).
- **FIX (진행중): Tabor식 wallP 조건부** (`docs/mpm_wallP_conditional_troubleshooting.md`, mpm3d_compaction.py
  `--am-load-frac`, commit 70fd236).  frozen AM이 wallP에 기여 0인 걸 DEM AM 하중분담 f_AM으로 보정: SE servo가
  `wallP_SE ≥ target·(1−f_AM)`에서 정지(SE는 자기 몫만).  DEM-rock clamp 아님(MPM이 보정된 BC서 porosity 계산 =
  Tabor가 area를 cap하듯).  f_AM v0(von Mises)은 **SE-rich서 결함**(Eshelby, percolation gating 없음) → 폐기.
  ★★ 정정 2026-08-11 (Codex 적대리뷰 Q2/Q6): "v1 production = Love-Weber AM-AM 확정"은 **과한 서술**이었다.
  두 **운용 규약**이 있고 어느 쪽도 정확한 플래튼 반력 분율로 검증되지 않았다 — (a) contact-network-only
  `σzz^AM-AM/σzz^total`(SE-rich 자동 ~0 = 퍼콜 게이팅), (b) symmetric phase-virial `Σ_AM σzz_p/Σ_all`
  = **(a) + 0.5·share_AM-SE**(4압력 실측 항등식 ±0.0005; 분산 AM 응력집중 포함 → **자동 게이트 아님**).
  둘 사이는 **운용상 민감도 구간**(엄밀 상·하한 아님).  ★ "DEM 재실행 불필요(overlap→Hertz 재구성)"도 **철회**:
  Hertz 추정기는 4압력에서 실측 대비 **1.30–1.36× 과대**(이력의존 hooke/hysteresis를 정적 스냅샷으로 재구성)
  → 사용 금지.  실측엔 **contact dump**(`pair/gran/local`, AM-AM 규약) 또는 **atom dump c_strs[3]**(phase 규약)이
  필요.  실측 4점: AM-AM 0.517/0.598/0.675/0.620 · phase 0.726/0.768/0.794/0.763 (P=100/200/300/600).
  corner에만 적용(production bimodal은 f_AM=0).  _10 corner 런은 **0 / AM-AM / phase 세 팔**로 검증 대기.

