# batch 184 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-121)

대상: `shen2007_tortuosity_diffusion_critical_review` · 3 순위 DEM 카드 · 단계 7 수송 명명 · 정본 확인 못 함 (API) → 메인 세션: 중복 카드 없음 · 🔗 3 [메인 세션 대조 2026-11-30].  
서지: Lihua Shen, Zhangxin Chen, “Critical review of the impact of tortuosity on diffusion,” *Chemical Engineering Science* **62** (2007) 3748–3755. DOI `10.1016/j.ces.2007.03.041` [인쇄 p.1].

## a — 순수 SE 압력별 기공·진밀도·측정 상태

이 배치에 없음

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음

## e — 점접촉 법칙의 유효 범위·대안

이 배치에 없음

## f — MPM 접촉·해상도·수치 오차

이 배치에 없음

## g — 2D 결과를 3D로 옮기는 근거

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음

## j — 가압·탈압 계산과 닿는 원문 한계

- [j] shen2007_tortuosity_diffusion_critical_review | 조밀해진 구조의 **수송 후처리에 한해** 연관: \(\phi>0\)이면 유한한 굴곡도라는 요구가 저공극률의 연결성을 건너뛴다고 명시한다. “This property skips the important topic of connectivity at low porosity.” | 카드 §0·8·11 / p.3 §3.1 식 (3.3) 뒤 | [인쇄] | 가압·탈압 자체의 한계나 관통 임계값을 측정한 것은 아니다.

## k — DEM의 한계에 대한 직접 근거

이 배치에 없음

## l — 입자 소성변형이 어려운 이유·우회·계산 비용

이 배치에 없음

## m — 바로 가져다 쓸 통찰

- [m] shen2007_tortuosity_diffusion_critical_review | **단계 7:** 길이비 \(t_L=\Delta l/\Delta x\)와 제곱 정의 \(T=t_L^2\)를 다른 열로 기록하고 \(d'_m=d_m/t_L^2=d_m/T\)인지 검사한다. 전도도에서 역산한 인자는 산출법을 별도 표기한다. | 카드 §0·3-1·9 / p.2·3·6 식 (3.1), (3.4), (3.14)–(3.15) | [인쇄] · 보고 규칙은 [카드 판정] | 동등성은 두 정의 쌍 사이의 것; 실제 전극의 기하 인자와 수송 인자가 같다는 입증은 없다.
- [m] shen2007_tortuosity_diffusion_critical_review | **단계 7·후보 D0 수송 후처리:** 계수마다 자유상/공극수 농도 기준과 전체 단면 플럭스 기준을 적는다. 후자에는 \(\phi\)가 추가되며, \(n=1\)일 때만 식 (3.7)이 \(T=F\phi\)로 줄어든다. | 카드 §3-1·6 / p.2·4·6–7 식 (2.1), (3.7), (3.13), (4.1) | [인쇄] 및 [카드 산술] \(D_{\rm bulk}=\phi d'_m\) | \(\phi\delta\)를 포함한 식 (3.17)도 있으므로 같은 이름의 계수를 바로 나누지 않는다.
- [m] shen2007_tortuosity_diffusion_critical_review | **단계 0·7:** 전체 분율 외에 방향별 관통 여부를 결과 전에 정하고, 길이·수송 계수를 산출할 수 없는 비관통 상태를 별도로 보고한다. | 카드 §8–9 / p.3 §3.1, Fig. 2–4 | [인쇄] 저자의 연결성 제외 문장; 절차는 [카드 판정] | 논문에서 퍼콜레이션을 계산한 것은 아니다.
- [m] shen2007_tortuosity_diffusion_critical_review | **결과 전 대조 항목:** 단계 7 확산 계산을 정사각형 해석 예로 별도 검산한다. \(c(0)=1\) (초기 농도), 동·서단 \(c=0\), 상·하단 무플럭스, \(T=5000\,\mathrm s\), \(\phi=0.05\)–0.5에서 큰 \(\phi\)일수록 같은 시각 경계 인근 농도가 낮아져야 한다. | 카드 §3-5·4·9 / p.5–6 식 (3.12)–(3.13), Fig. 8 | [인쇄] 조건 · [판독] 프로파일 | 분자확산 연산자 시험이며 기계적 접촉·소성 검증을 대체하지 않는다.

## n — 추가 원문 후보

- [n] Boudreau, B.P., 1996. The diffusive tortuosity of fine-grained unlithified sediments. Geochimica et Cosmochimica Acta 60, 3139–3142. | m·j: 경로비 그림·극한 요건과 로그식 계수의 출처. Shen 본문과 Fig. 7의 로그식 대조 (카드 §3-2·11·12) | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30] — holzer2013 이 [25] 로 인용하지만 카드는 없음
- [n] McDuff, R.E., Ellis, R.A., 1979. Determining diffusion coefficients in marine sediments: a laboratory study of the validity of resistivity techniques. American Journal of Science 279, 666–675. | m: 비저항 기반 \(F\phi\)와 확산의 연결을 실험에서 어떻게 확인했는지 (카드 §3-1·6·12) | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] Boving, T.B., Grathwohl, P., 2001. Tracer diffusion coefficients in sedimentary rocks: correlation to porosity and hydraulic conductivity. Journal of Contaminant Hydrology 53, 85–100. | m: 식 (3.17)의 단면 분율·constrictivity·제곱 길이비 분리 (카드 §3-1·6·12) | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] Iversen, N., Jorgensen, B.B., 1993. Diffusion coefficients of sulfate and methane in marine sediments: influence of porosity. Geochimica et Cosmochimica Acta 57, 571–578. | m: 순간원 tracer의 계수 역산과 Fig. 2·5 실측 범위 (카드 §3-2·4-1·12) | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] Sweerts, J.-P., Kelly, C.A., Rudd, J.W., Hesslein, R., Cappenberg, T.E., 1991. Similarity of whole-sediment molecular diffusion coefficients in freshwater sediments of low and high porosity. Limnology Oceanography 36, 335–342. | m: 일정원 공극수 프로파일에서 whole-sediment 계수 산출, 기준 부피 대조 (카드 §3-2·4-1·12) | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]

## 카드 문제

- **인용 범위:** Ender 식 (2)의 \(\sigma_{\rm eff}=(x/\tau)\sigma_i\)와 식 (5)의 `τ_geom`이 Shen–Chen에 그 번호·형태로 실린 것은 아니다. 명명 근거는 Shen–Chen 식 (3.1)+(3.4), (3.14)+(3.15)이며 전도도 연결은 식 (3.7)의 조건부 해석이다. [F]의 L259 전문이 없어 기존 카드 오기라고 단정하지 않는다. → 메인 세션: 그 카드 L259 전문 = '[13] L. Shen, Z. Chen, Chem. Eng. Sci. 62 (14) (2007) 3748.' · 용도 '식 (2) · (5) 의 출처 — τ 와 τ² 관례가 갈리는 원 논의'. 권 · 해 · 첫 쪽은 원문과 같다. 그 줄은 Ender 원문이 [13] 을 인용한 자리를 적은 것이라 이 논문에 Ender 식 번호 · 형태가 있다는 주장은 아니며, Ender 원문을 대조하지 않았으므로 오기 판정도 하지 않는다 [메인 세션 대조 2026-11-30].
- **원문 내부 불일치:** p.3에서 Table 1이 세 요건을 만족한다고 하지만 \(\phi\to0\)에서 표의 \((3-\phi)/2\to1.5,\ 2-\phi\to2,\ \phi/[1-(1-\phi)^{1/3}]\to3\) [카드 산술, 카드 §11]. 무한대 요건과 어긋난다.
- **원문 내부 불일치:** p.4의 로그식 예 \(1-2\ln\phi\)와 p.6 Fig. 7의 로그 범례 \(1-(\ln\phi)/2\)는 다르다. \(\phi=0.1\)에서 각각 약 5.61·2.15 [카드 산술]; 그림은 약 \(2.2\pm0.1\) [판독]. 같은 곡선으로 인용하지 않는다.
- **서지:** queue의 Title은 DOI 문자열이고 Author는 공란이었다. p.1에서 실제 제목·저자·권·양끝 쪽·DOI를 확인했다. 후보의 호수 (14)는 원문 첫 쪽에 인쇄되지 않았다. → 메인 세션: (14) 는 ender2011 L259 의 표기이고 이 PDF 어디에도 없어 [미확인] 그대로 [메인 세션 대조 2026-11-30].
- **카드 판독 보완 [메인 세션 대조 2026-11-30]:** Fig. 2 해양 측정점 목록에 \((0.65,2.33)\), Fig. 4 호수 측정점 목록에 \((0.90,1.40)\) 이 빠져 있어 넣었다 (두 그림 모두 검은 점 8 개 — 크롭 fig_2 · fig_4 에서 눈금 보간). 나머지 점 좌표와 곡선 읽기는 그대로 맞는다.
- **메인 세션 대조 [메인 세션 대조 2026-11-30]:** Table 1 (9 행의 식 · 비고 · 출처, p.5 쪽 그림) · Table 2 · Table 3 (m = 2.14 ± 0.02, r² 0.54 · B = 3.79 ± 0.10, 0.63 · C = 2.02 ± 0.09, 0.64) · 식 (3.1)–(3.17) 의 분모 · 지수 · φ · δ (쪽 그림) · 측정 하한 φ ≥ 0.275 · ≥ 0.4 · 채취 수심 50 cm–200 m · Fig. 8 조건 (T = 5000 s · d_m = 0.02 · φ 0.05–0.5 간격 0.05) 과 5 m · 10 m · 45 m 농도 읽기 · Fig. 2–7 곡선값 (Table 1 식으로 계산한 값과 같음) · 인용 문장 · 서지 포함 약 130 값 — 틀린 값 0, 빠진 판독점 2 (위).
- **🔗 [메인 세션 연결 2026-11-30]:** 인용 카드 = `holzer2013_constrictivity_effective_transport_porous_layers` ([26] · 식 (3.17) 의 δ 와 Eq. 3 의 τ 지수 차이) · `tjaden2018_tortuosity_review_calculation_approaches` ([25] · Table 1 Bruggemann 행 = α 1.5). 참고문헌 밖 = `landesfeind2016_tortuosity_eis_electrodes_separators` (τ 로 한 번만 나누는 관례). 기존 `ender2011_3d_reconstruction_composite_cathode` 줄은 L259 전문을 확인해 보탰다. 참고문헌 목록 중 정본 카드가 있는 것은 없다 (n 다섯 편 포함 · 파일 목록 · 제1 저자 grep).
