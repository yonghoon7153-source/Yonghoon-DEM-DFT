# batch 199 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-30 · 후보 표 N-160)

대상: `armstrong1974_elastic_recovery_surface_area_compacted_powders` · N-160 (후보 표 밖 · `p3_wishlist` #152) · 새 카드 · 3 순위 DEM 실험 기준.  
서지: N.A. Armstrong and R.F. Haines-Nutt, *Elastic Recovery and Surface Area Changes in Compacted Powder Systems*, *Powder Technology*, 9 (1974) 287–290. DOI 원문 미표기 [미확인]. PDF p.1–4 = 인쇄 287–290; SI 없음.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 압력을 뺄 때 되돌아오는 양과 잰 방법

- [b] `armstrong1974_elastic_recovery_surface_area_compacted_powders` | 유압 프레스에서 부하 중 금형 안 높이 \(H_c\), **탈형 1분 후** 같은 선형 버니어로 두께 \(H\). 축방향 회복률 \(100(H-H_c)/H_c\). 저자는 회복이 1분 내 완료되었다고 보고. | 카드 §3-1·§4·§6 / p.1–2, Method, 무번호 식 | [인쇄] | 금형 내 무하중 중간 높이를 재지 않았다. 압축력 제거 시점과 탈형 시점을 동일시할 수 없다.
- [b] `armstrong1974_elastic_recovery_surface_area_compacted_powders` | 250 MN m⁻²에서 phenacetin **8.0%**, Mg carbonate **4.3%**, NaCl **<2%**. | 카드 §3-1 / p.3 왼쪽 열; 하한 p.2 | [인쇄] | `<2%`는 정량 하한 미만. 재료별 한 압력점이지 압력별 회복 곡선이 아니다.
- [b] `armstrong1974_elastic_recovery_surface_area_compacted_powders` | 전분 과립화한 phenacetin **3.6%**, Mg carbonate **<2%**. | 카드 §3-1·§3-4 / p.3 오른쪽 열, Fig. 3 논의 | [인쇄] | 앞의 압력점과 비교하는 문맥이나 전분군 문장에 압력은 재기재되지 않는다. LPSCl 회복률로 전이 불가.

## c — 항복·경도·크리프와 일축 환산

이 배치에 없음

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙의 범위와 대안

이 배치에 없음

## f — MPM 접촉·다물체·해상도·수치 오차

이 배치에 없음

## g — 2D에서 3D로의 전이

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음

## j — 원문이 명시한 측정 한계

- [j] `armstrong1974_elastic_recovery_surface_area_compacted_powders` | “This method did not permit the measurement of elastic recovery values of less than 2%.” | 카드 §4-1·§10 / p.2, Method | [인쇄] | 작은 회복의 유무나 `<2%`인 두 재료 사이의 순위는 이 실험으로 판별 불가. 계산법의 한계가 아니라 실험 감도다.

## k — DEM의 한계를 직접 말한 근거

이 배치에 없음

## l — 소성변형 계산의 어려움·우회·비용

이 배치에 없음

## m — 받아들일 통찰

- [m] `armstrong1974_elastic_recovery_surface_area_compacted_powders` | **단계 0·6 / 후보 D0 / R4**: 회복률에 분모, 금형 구속, 끝 시각을 붙인다. 금형 내 축력 제거와 탈형 후 회복을 같은 \(h_c\) 분모의 두 항으로 기록하면 합계만 원 실험의 총 회복과 대응한다. | 카드 §6·§8 / p.1–2, Method | [카드 제안·카드 산술], 근거 [인쇄] | 원 논문은 합계만 측정했다. 분담값·재료 상수를 주지 않는다.
- [m] `armstrong1974_elastic_recovery_surface_area_compacted_powders` | **U4 / R2**: 판 접촉이 끊긴 뒤 판 간격은 자유 두께가 아니다. 판 좌표와 시편 상·하단을 따로 기록해 판 후퇴를 회복으로 잘못 세지 않는다. | 카드 §4-3·§6 / p.1–2의 “the thickness was measured again (H)” | [카드 제안], 근거 [인쇄] | 판 분리력이나 허용 잔류 축력의 수치는 원문에 없다.
- [m] `armstrong1974_elastic_recovery_surface_area_compacted_powders` | **단계 7 / 흐름 밖: 압밀 뒤 흡착면과 파쇄의 구별**: 비표면적이 커질 때 별도 입도 측정으로 미세화 가설을 검사한다. 고압 Mg carbonate에서는 흡착면과 붕해 입자의 기하평균 지름이 함께 증가했다. | 카드 §3-2·§3-3·§9 / p.2–3, Fig. 1–2 | [인쇄·판독] | 국소 파쇄 전체를 배제하지 않으며 질소 접근면을 수송 접촉면으로 치환할 수 없다.
- [m] `armstrong1974_elastic_recovery_surface_area_compacted_powders` | **흐름 밖: 결합제 대조 실험**: 강도는 같은 재료·같은 압력에서 결합제 유무를 비교한다. 전분 phenacetin은 무전분보다 강하지만 자기 압력 곡선에서는 약 125–135 MPa, 약 9.0 kg 봉우리 이후 감소한다. | 카드 §3-5 / p.3–4, Fig. 4 | [판독] 가로 100 MPa·세로 2 kg 눈금, 약 ±5 MPa·±0.2 kg | 결합제에 따른 강도 상승과 압력을 올렸을 때의 강도 상승은 다른 주장이다.

## n — 원 참고문헌 중 원문 확인 후보

- [n] T. Anmo, M. Washitake, K. Tatsuo and M. Naritome, Stress - relaxation studies on compaction of powders, Zakuzaigaku, 26 (1967) 267. | b·j: 탈형 후 측정 시점과 회복 완료의 근거; 카드 §4-1·§12, p.2의 ref [5]. | 정본 확인 못 함 (API)
- [n] N.A. Armstrong and R.V. Griffiths, Surface area changes in compacted powder systems, Pharm. Acta Helv., 45 (1970) 583. | b·m: 프레스 및 질소 흡착의 생략된 세부 방법; 카드 §4-1·§4-2, p.1–2에서 직접 가리킨 ref [3]. | 정본 확인 못 함 (API)
- [n] N.A. Armstrong and R.F. Haines-Nutt, The compaction of magnesium carbonate, J. Pharm. Pharmacol., 22 (1970) 85. | m: 붕해 후 입도 측정 절차와 재결합·미세화 설명; 카드 §3-3·§4-2, p.1–2의 ref [2]. | 정본 확인 못 함 (API)
- [n] B.M. Butcher and C.H. Karnes, Dynamic compaction of porous iron, J. Appl. Phys., 40 (1969) 2967. | b·m: 외형 팽창에 드러나지 않는 내부 회복이라는 해석의 원 근거와 적용 조건; 카드 §11·§12, p.3의 ref [7]. | 정본 확인 못 함 (API)

## 카드 문제

- **원문 내부 불일치**: Mg carbonate 입도 논의는 최고 압력을 400 MN m⁻²로 쓴다 [인쇄 p.3]. Fig. 2 마지막 가시 기호는 300–400 눈금 사이 약 0.65 지점 [판독 p.2, 약 ±5 MPa], 즉 \(300+0.65(400-300)\simeq365\) MPa, 차이 약 35 MPa [카드 산술]. 세로 눈금 숫자도 없어 그 지점의 절대 μm는 제시하지 않았다.
- **원문 내부 눈금 표기 주의**: Fig. 3에서 11 위 등간격 눈금은 `13`처럼 보이며 아래의 단위 간격과 다르다 [p.3; 카드 §11]. 위쪽 숫자를 판독 기준에서 제외했다. 원판 오기로 확정하지 않는다.
- `horst2025` §3-3·§6·식 (5) ref [23]은 [F]가 지목한 위치다. Armstrong–Haines-Nutt 원문의 식·분모·탈형 후 1분을 확인했으나 이웃 카드 문면은 미제공이므로 2차 인용 오류로 판정하지 않는다. [F] 서지 메모와 원문 첫 쪽 사이 차이 없음.
