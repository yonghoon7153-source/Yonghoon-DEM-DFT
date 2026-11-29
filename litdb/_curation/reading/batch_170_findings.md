# batch 170 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-101)

대상: `shi2020_assb_cathode_contact_loss_fib_sem_tomography` · 본문 6쪽·SI 7쪽 · 순환 열화 실험, 단계 6과는 간접, 주 활용은 단계 0·7 및 흐름 밖 접촉 손실 분석.

서지: Tan Shi, Ya-Qian Zhang, Qingsong Tu, Yuhao Wang, M. C. Scott and Gerbrand Ceder, “Characterization of mechanical degradation in an all-solid-state battery cathode,” *Journal of Materials Chemistry A* **8** (2020) 17399–17404. DOI `10.1039/D0TA06985J` [본문 p.1].

## a — 순수 SE의 압력별 기공·진밀도

이 배치에 없음. LPS 분리층을 약 100 MPa로 성형했지만 [인쇄 SI p.2] 순수 LPS의 기공률·진밀도·압력 곡선을 보고하지 않았다.

## b — 탈압 되돌아옴과 측정법

이 배치에 없음. 50회 후 300 MPa **재가압**에 대한 용량·저항 응답 [인쇄 p.2, Fig. 1]은 **탈압** 때 되돌아오는 두께·부피 측정이 아니다.

## c — 항복·경도·크리프와 환산

이 배치에 없음.

## d — 경질 입자의 하중 분담·재밍

이 배치에 없음.

## e — 큰 변형에서 점접촉 법칙의 한계와 대안

이 배치에 없음.

## f — MPM 접촉·다물체·강체 결합·해상도

이 배치에 없음.

## g — 2D 결과의 3D 전이

이 배치에 없음. 직렬 절삭 단면을 쌓은 3D 실측 [카드 §4-2–3; p.3, Fig. 2]이지 단일 단면 통계의 3D 전이 검증은 아니다.

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음.

## i — 복합양극의 압력별 기공

압력별 곡선은 이 배치에 없음. 다음은 혼동하기 쉬운 **사이클별** 대조점이다.

- [i] `shi2020_assb_cathode_contact_loss_fib_sem_tomography` | NMC/LPS/CNF 60:35:5 질량비, 양극 성형 약 300 MPa·운전 약 2 MPa. 순환 전/10회/50회 전체 ROI의 공극 **2.87/3.23/9.50 vol%** | 카드 §3-1·4-1; p.2–4, Fig. 3, SI p.2 | [인쇄] | 별도 셀에서 채취한 3D 부피분율. 영상 중 하중 불명, 압력만 변화시킨 실험이 아니다.

## j — 가압·탈압 계산과 닿는 한계

- [j] `shi2020_assb_cathode_contact_loss_fib_sem_tomography` | 300 MPa 재가압 뒤 방전 약 80 mAh g⁻¹, 중주파 저항 3283 → 2755 Ω. 초회 954 Ω로 복귀하지 않음 | 카드 §3-2·7; p.2, Fig. 1 | [인쇄] | 접촉의 부분 회복, 회복되지 않은 접촉, 화학 열화를 단일 저항에서 분리할 수 없다. 재가압 후 복원 면적·탈압 변위 미측정.
- [j] `shi2020_assb_cathode_contact_loss_fib_sem_tomography` | 초기의 작은 균열이 단층영상 분해능 아래에 있다가 합쳐졌을 가능성 및 반응층에 의한 접착 약화 가능성 | 카드 §10–11; p.5 논의 | [저자 해석] | 후기 급락의 원인 후보이지 실측한 박리 개시 변형률이 아니다.

## k — DEM 한계에 대한 직접 근거

이 배치에 없음. Shi et al., 2020, *Journal of Materials Chemistry A*는 실험 논문이다. 단단한 구·점접촉·접촉 독립 가정의 사용 한계를 말하지 않는다.

## l — 소성변형을 계산에 넣기 어려운 이유·우회·비용

- [l] `shi2020_assb_cathode_contact_loss_fib_sem_tomography` · Shi et al., 2020, *Journal of Materials Chemistry A* | **물리적 기전만**: “Because the elastic deformation of a solid electrolyte is extremely small, the only way that the solid electrolyte can accommodate the volume change of the cathode particles is through displacement or irreversible deformation (plastic deformation, cracking, etc.) of particles in the composite.” | 카드 §4-3; p.1, ref. 21 문맥 | [인쇄] | 소성·균열을 고려해야 할 동기다. 이를 **계산하기 어려운 이유**, 쓴 우회 모델, 맞춘 역학값, 검증 범위·계산비용에 관한 근거는 이 배치에 없음.

## m — 받아들일 통찰

- [m] `shi2020_assb_cathode_contact_loss_fib_sem_tomography` | **단계 0·7**: \(V_{\rm void}/V_{\rm ROI}\)와 \(A_{\rm AM|void}/A_{\rm AM,total}\)을 별도 등록. 50회 값은 각각 9.50 vol%와 10.4 면적%. AM–SE 면은 다른 고체 접촉과 별도 집계 | 카드 §3-1·6; p.3–4, Fig. 3–4 | [인쇄 정의·값; 카드 제안] | 10.4%는 초기 AM–SE 면의 전후 감소율이 아니다.
- [m] `shi2020_assb_cathode_contact_loss_fib_sem_tomography` | **단계 7·흐름 밖: 접촉망 수송**: 같은 손실 면적을 한쪽에 모은 입자와 분산시킨 입자의 수송을 비교한다. 원문의 한 입자에서 공극이 한쪽에 몰림 | 카드 §3-1·9; p.4, Fig. 4(f) | [인쇄 관찰·저자 해석; 카드 제안] | 전 입자의 편향 분포도, 수송 거리의 실측값도 아니다.
- [m] `shi2020_assb_cathode_contact_loss_fib_sem_tomography` | **단계 0**: 경계 픽셀에서 회색도 단독 분할이 틀릴 수 있으므로 원영상·4상 마스크·공극 접면 오버레이를 함께 검사한다 | 카드 §3-4·4-2·6; SI p.3, Fig. S2–S3, 본문 Fig. 4(d) | [인쇄 방법; 카드 제안] | 분류 정확도·면적 오차 수치는 미제공. 50 nm는 절삭 두께이지 등방 voxel 크기가 아니다.
- [m] `shi2020_assb_cathode_contact_loss_fib_sem_tomography` | **단계 6 간접·흐름 밖: 열화 판별**: 성형·운전·채취·재가압을 구분하고 재가압 전후 용량과 EIS를 짝지어 기계적 기여를 시험한다 | 카드 §3-2·4-1·9; p.2, Fig. 1, SI p.2–3 | [인쇄 조건; 카드 제안] | 셀 전체 응답이다. 탈압 복원량이나 양극만의 면적 회복으로 환산하지 않는다.

## n — 원문 확인이 필요한 참고문헌 후보

아래 서지는 본문 p.6 목록 그대로이며 제목·DOI는 해당 목록에 없다.

- [n] W. Zhang, D. A. Weber, H. Weigand, T. Arlt, I. Manke, D. Schröder, R. Koerver, T. Leichtweiss, P. Hartmann, W. G. Zeier and J. Janek, ACS Appl. Mater. Interfaces, 2017, 9, 17835–17845. | j·m: 중주파/저주파 영역을 어느 계면 변화의 보조 지표로 쓸 수 있는가. 카드 §3-2·12, 본문 ref. 7 | 정본 카드 없음 (papers/ 목록 · 논문 번호 grep — 인용 카드만 있음) [메인 세션 대조 2026-11-30]
- [n] A. O. Kondrakov, A. Schmidt, J. Xu, H. Geßwein, R. Mönig, P. Hartmann, H. Sommer, T. Brezesinski and J. Janek, J. Phys. Chem. C, 2017, 121, 3286–3294. | j·m: 층상 양극의 부피변화 범위와 실제 측정 조건 확인. 박리 문턱으로 오인되지 않도록 원 출처 구분. 카드 §0-1·12, ref. 19 | 정본 카드 없음 (papers/ 목록 · 논문 번호 grep — 인용 카드만 있음) [메인 세션 대조 2026-11-30]
- [n] R. Weber, C. R. Fell, J. R. Dahn and S. Hy, J. Electrochem. Soc., 2017, 164, A2992–A2999. | j·m: p.1 일반론의 또 다른 출처. 조성·충전 범위별 변형과 임계변형을 구분. 카드 §12, ref. 20 | 정본 카드 없음 (papers/ 목록 · 논문 번호 grep) [메인 세션 대조 2026-11-30]

## 카드 문제

- **가리킨 카드 대조:** b29 `li2026_electrochemomechanical_coupling_asslmb_review` L155를 가리킨 후보 문구의 “접촉 손실 vol %”는 원문 정의와 맞지 않는다. **9.50 vol% = 복합체 공극**, **10.4 면적% = NMC–void 면 / 전체 NMC 면**. 300 MPa 뒤 **약 80 mAh g⁻¹까지** 부분 회복은 맞다. 리뷰 줄의 정확한 문장·숫자는 제공되지 않아 그 줄 자체의 오류로 확정하지 않았다.
- **변형 문턱:** b28 `gandla2026_layered_cathode_degradation_diagnostics_review` L421·L447 관련. 원문에는 이 셀의 임계변형률이 없다. p.1의 “up to 8%”는 refs. 19·20의 일반 부피변화 배경값이다. 리뷰별로 다른 수치가 어디서 왔는지는 메인 세션 원줄 대조가 필요하다.
- **원문 내부 불일치:** 본문 p.2 하한 **1.4 V vs. In**과 SI p.3 하한 **2 V vs. In**은 [카드 산술] `2.0−1.4=0.6 V` 차이. Fig. S1 방전 끝은 약 1.4 V [판독]. Fig. 1 본문 참조는 (b,c) 스펙트럼·(d) 요약이지만 실제는 **(b,d) 스펙트럼·(c) 저항 요약**이다. 10회 MF 인쇄값과 20회 스펙트럼 범례도 구별해야 한다.
- **분모·서지 주의:** p.3 초기 “less than 0.5%”는 [카드 산술] `3.23−2.87=0.36 %p`이지 상대 증가율이 아니다. SI의 “both NMC powders”만으로 별도 입도군을 확정할 수 없다. 첫 쪽 저자는 6인이고 후보 표의 호수는 첫 쪽에 없다. 동년 Shi ref. 26은 다른 논문이다. 정본에 이 논문 중복 카드 없음(파일 목록 · DOI · 17399 — 인용 카드만) [메인 세션 대조 2026-11-30].
- **n 후보 정리 [메인 세션 대조 2026-11-30]:** 정본에 카드 있음 → 🔗 연결 · n 에서 뺌 — McGrogan 2017 *Adv. Energy Mater.* 7, 1602011 (ref. 21 · `mcgrogan2017_compliant_brittle_li2s_p2s5_glass_nanoindentation`) · Shi 2020 *Adv. Energy Mater.* 10, 1902881 (ref. 26 · `shi2019_high_am_loading_particle_size_assb` — 슬러그 연도 2019 = 온라인 판).
- **카드 판독 정정 [메인 세션 대조 2026-11-30]:** 카드 §3-4 Fig. S1 — (b) 34회 75 mAh g⁻¹ 방전 전압 약 **2.8 V**(2.81), (c) 방전 끝 37·38회 약 **98·89 mAh g⁻¹**(38회 = (a) 38회 점 89.2와 같음), (c) 34회 25 mAh g⁻¹ 방전 약 **3.2 V**(3.18) — 크롭 곡선 화소 디지털화. 카드 본문 같은 줄을 고쳤다. 같은 대조에서 Fig. 1 · S2 판독과 인쇄값은 판독 오차 안.
