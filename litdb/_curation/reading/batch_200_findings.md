# batch 200 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-30 · 후보 표 N-161)

대상: `sakuda2017_assb_electrode_sheets_slurry_coating_sulfide` · 후보 표 밖 `p3_wishlist #5` · 새 카드 · digested 2026-11-30  
서지: Atsushi Sakuda, Kentaro Kuratani, Mari Yamamoto, Masanari Takahashi, Tomonari Takeuchi, Hironori Kobayashi — *All-Solid-State Battery Electrode Sheets Prepared by a Slurry Coating Process*. *Journal of The Electrochemical Society* **164 (12)**, A2474–A2478 (2017). DOI `10.1149/2.0951712jes`.

## a — 순수 SE의 압력별 기공 곡선

- [a] sakuda2017_assb_electrode_sheets_slurry_coating_sulfide | **순수 SE 곡선은 없음.** 인접 자료는 Li₃PS₄:SBS = 97:3 질량비 코팅 시트: as-coated 상대밀도 61%, 330 MPa 후 80%, 410 MPa 후 85%. \(100-D_\mathrm{rel}(\%)\)로 명목 공극 39/20/15%. 두 성형압 시트의 25 °C σ는 각각 0.1/0.2 mS cm⁻¹ | 카드 §0-1, §3-1 / p.2 Experimental | [인쇄] 상대밀도·성형압·σ; [카드 산술] 여수·단위 환산 | 진밀도 분모·밀도 측정법·측정 하중 미상. as-coated를 0 MPa 계측점으로 볼 수 없다. 무결합제 분말 펠릿은 σ만 있고 압력별 기공 자료 없음.

## b — 탈압·되돌아옴

이 배치에 없음

## c — 항복·경도·크리프

이 배치에 없음

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음

## e — 큰 변형에서의 점접촉 한계·대안

이 배치에 없음

## f — MPM 다물체 접촉·해상도·수치 오차

이 배치에 없음

## g — 2D→3D 전이 근거

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음

## j — 가압·탈압 해석과 닿는 저자 한계

- [j] sakuda2017_assb_electrode_sheets_slurry_coating_sulfide | 저자는 결합제가 실온 가압 소결을 방해해 충전밀도를 낮춘다고 해석하지만 “Binder effects are complex, and further detailed studies will be required on these.”라고 한정한다. | 카드 §3-1, §4-2, §10 / p.3 | [인쇄] 저자 해석 | 입자 소성·재배열·결합제의 전도 차단 기여를 분리하지 않았다.
- [j] sakuda2017_assb_electrode_sheets_slurry_coating_sulfide | 상압에서 셀 작동이 가능했지만 최적 성능에는 높은 압력이 필요하다고 명시. 10사이클 후 단면도 층 내부 활물질·SE 분포가 여전히 불균일하다. | 카드 §3-5, §10–11 / p.5–6, Fig. 7b·8 | [인쇄] | 최적 운전압 수치·압력 해제 직후 기공·회복량은 주지 않는다.

## k — DEM 한계를 직접 말한 근거

이 배치에 없음

## l — 입자 소성 계산의 난점·우회·비용

이 배치에 없음

## m — 받아들일 통찰

- [m] sakuda2017_assb_electrode_sheets_slurry_coating_sulfide | **단계 0·7 / 결과 전 대조:** 제조압–상대밀도–σ를 한 묶음으로 등록한다. Li₃PS₄:SBS 97:3에서 (330 MPa, 80%, 0.1 mS cm⁻¹)와 (410 MPa, 85%, 0.2 mS cm⁻¹), 25 °C. 그래야 밀도 방향과 수송 방향을 함께 견줄 수 있다. | 카드 §3-1, §7–9 / p.2 | [인쇄] 및 [카드 산술] 단위 환산 | 측정압 별도 미상. 순수 LPSCl의 모델 맞춤값·연속 σ(P)로 쓰지 않는다.
- [m] sakuda2017_assb_electrode_sheets_slurry_coating_sulfide | **흐름 밖: 양극 계면·수송 실험.** 무결합제 펠릿 분리층을 고정하고 양극 결합제만 달리한 계열에서 \(R_\mathrm{SE}\)와 \(R_\mathrm{PE}\)를 나눠 보고한다. SEBS의 큰 원호와 SBS의 작은 원호는 양극 가역용량 121/158 mAh g⁻¹-NCM 차이와 방향이 맞는다. | 카드 §3-2–3-4, §9 / p.3–5, Fig. 4–5 | [인쇄]·[판독] | 결합제 종류 사이에서는 용매도 heptane/anisole로 바뀜. 이 EIS를 자립 SE 시트의 σ 시험으로 인용하지 않는다.
- [m] sakuda2017_assb_electrode_sheets_slurry_coating_sulfide | **흐름 밖: 입도·코팅 설계.** 최대입도 < 목표 SE층 두께의 절반이라는 설계 기준과 실제 체 통과 수율을 같이 기록한다. 같은 25 µm 체에서 건식 수율 <10%, 최적화한 습식 약 90%. | 카드 §4-1, §9 / p.3–4, Fig. 2 | [인쇄] | 평균 입도나 명목 체 개구를 측정된 최대입도·시트 두께로 대체하지 않는다.
- [m] sakuda2017_assb_electrode_sheets_slurry_coating_sulfide | **단계 6·7 / 관측 상태 구분:** 건조막, 가압·박리 후 자립 시트, 10사이클 후 전 셀 단면을 서로 다른 상태로 저장한다. Fig. 7b의 SE층은 국소 약 66±6 µm지만 제조압별 σ를 역산할 길이가 아니다. | 카드 §3-5, §6, §9 / p.2–4, p.6 Fig. 7b | [인쇄] 공정·사이클 / [판독] 100 µm 바 대비 층 경계 간 거리 | 스프링백과 독립 시트의 두께를 주지 않는다.

## n — 추가 원문 확인 후보

- [n] A. Sakuda, A. Hayashi, and M. Tatsumisago, Sci. Rep., 3, 2261 (2013). | a·j·m: 황화물의 실온 가압 소결과 냉간 가압 펠릿의 저항을 연결한 원출처. 카드 §3-1·§12, p.3–4의 ref. 18. | 정본 확인 못 함 (API)
- [n] A. Sakuda, A. Hayashi, T. Ohtomo, S. Hama, and M. Tatsumisago, J. Power Sources, 196, 6735 (2011). | m: 미세 SE 입도·분산이 조밀한 복합전극 형성에 미치는 실험 근거 확인. 카드 §12, p.3·6의 ref. 9. | 정본 확인 못 함 (API)
- [n] A. Sakuda, T. Takeuchi, and H. Kobayashi, Solid State Ionics, 285, 112 (2016). | m: SE 분산·활물질 피복과 균질 전극 형성의 근거 확인. 카드 §12, p.6의 ref. 19. | 정본 확인 못 함 (API)

## 카드 문제

- **원문 내부 불일치:** p.5 본문 흑연 초기 추출 **289 mAh g⁻¹** [인쇄] 대 Fig. 6 사이클 삽입도 첫 가역점 **약 275±7 mAh g⁻¹** [판독]. [카드 산술] 중심값 차 약 14 mAh g⁻¹. 동일 런 여부가 없어 서로 대체하거나 오기로 단정하지 않는다.
- **2차 인용·서지:** [F]의 330/410 MPa ↔ 0.1/0.2 mS cm⁻¹는 원문과 일치하고 서지 메모 차이도 없다. `hayakawa2022`·`zhang2021` 카드 전문은 제공되지 않아 두 카드가 제조압을 측정압과 구분했는지는 정본 확인 못 함 (API).
