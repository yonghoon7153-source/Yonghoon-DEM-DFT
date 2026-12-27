# 배치 370 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-286)

카드 = `diaz2024_lpscl_in_situ_tem_afm_li_plating_crack_threshold_force` (원문 = 본문 11 쪽 + SI 14 쪽 (Fig. S1–S17 · Table S1) + 영상 6 편 · 크롭 46 = 그림 22 + 표 1 + 식 1 + 근거 문단 18 + 영상 장면 4).
서지 (k · l 인용용) = Diaz M., Mohayman Z., Shozib I., Tu H. Q., Kushima A., *Accelerated Li Penetration and Crack Propagation Due to Mechanical Degradation of Sulfide-Based Solid Electrolyte*, Small Methods 8 (2024) 2301582, DOI 10.1002/smtd.202301582.
재료 = Li₆PS₅Cl (TEM 가루 · 펠릿 · 계산 낱칸이 서로 다른 시료) 과 Li 금속.  활물질은 없다.  쪽 = 인쇄 쪽 (SI 는 PDF 쪽).

---

## a — 순수 SE 압력별 기공
- [a] diaz2024_lpscl_in_situ_tem_afm_li_plating_crack_threshold_force | 한 점뿐: 500 MPa 냉간 압축에서 상대밀도 95 % (*"reached a relative density of 95% under the applied fabrication pressure of 500 MPa"*) | p.3 (카드 §0-5) | [본문] | 분모의 진밀도 · 질량 기준인지 · 누른 채인지 뺀 뒤인지 · 유지 시간 없음 → 1.64 기준의 우리 값과 나란히 두지 않는다

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
- [c] diaz2024_lpscl_in_situ_tem_afm_li_plating_crack_threshold_force | 항복 · 경도 · 크리프는 재지 않았다.  계산한 탄성계수 26 GPa (화학량론 · 정의와 변형 범위 없음), [100] 이상 인장 세기 8.74 GPa | p.8 · Fig. 5B · C (카드 §3-6) | [본문 · 판독] | 흠 없는 결정의 값이라 일축 항복 세기로 바꿀 수 없다.  Fig. 5 설명문의 "yield stress" 는 이상 인장 세기다

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
- [g] diaz2024_lpscl_in_situ_tem_afm_li_plating_crack_threshold_force | 투과상은 3D 입자의 투영이다.  시료를 돌려 볼 수 없어 도금된 Li 의 크기와 응력을 정확히 정하기 어렵다고 저자가 적는다 | p.6 (카드 §4-5) | [본문] | 옮기는 방법은 없고, 3D 단층촬영을 다음 일로 꼽는다 (p.9)

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] diaz2024_lpscl_in_situ_tem_afm_li_plating_crack_threshold_force | 균열은 Li 를 도금할 때의 것이고, 누르거나 뺄 때의 손상은 다루지 않는다.  강도 · 파괴 인성 · 입계 강도를 재지 않아 파괴 입력을 채우지 못한다 | 카드 §0 · §7-1 | [카드 해석] | —

## k — DEM 의 한계 (서지: Diaz et al., Small Methods 2024, 8, 2301582)
- [k] diaz2024_lpscl_in_situ_tem_afm_li_plating_crack_threshold_force | **말 없음** (입자 계산을 하지 않는다) | — | — | —

## l — 소성변형이 왜 어려운가
- [l] diaz2024_lpscl_in_situ_tem_afm_li_plating_crack_threshold_force | **말 없음** | — | — | —

## m — 받아들일 통찰
- [m] diaz2024_lpscl_in_situ_tem_afm_li_plating_crack_threshold_force | **판에 걸린 힘과 틈의 벌어짐을 같은 시각에 따로 싣는다**: 깊이 방향 시험에서 탐침의 힘이 0 으로 읽힐 때 (약 4 nN 아래) 균열은 이미 147 nm 열려 있었다.  우리 쪽 = U3 · U4 와 단계 6 의 결과 칸 | Fig. 2H · p.5 (카드 §3-1 · §9-2) | [본문 · 판독] | Li 가 속에서 미는 시험이라 판으로 떼는 하중과 다르다
- [m] 같은 카드 | **문턱은 버틴 값과 깨진 값 둘로 적는다**: "34 nN" 은 24 nN (변화 없음) 다음 점이고 변화는 화소 두세 칸이다.  우리 쪽 = 단위 시험의 판정 기준 | Fig. 3E (카드 §3-2 · §9-3) | [판독 · 카드 산술] | 균열 하나
- [m] 같은 카드 | **하중을 바꾼 뒤의 변화를 말하려면 하중을 그대로 둔 같은 길이의 기다림이 있어야 한다**: 이 논문은 300 초의 자람에 20 초의 대조다 (그 20 초에도 힘은 17 nN 올랐다).  우리 쪽 = 단계 6 에서 압력을 뺀 뒤의 변화와 멈춘 채의 완화를 가르기 | Fig. S9 · 4A (카드 §3-5 · §4-2 · §9-5) | [판독 · 카드 해석] | —
- [m] 같은 카드 | **탄성계수가 줄지 않아도 이상 세기는 절반 아래가 될 수 있다** (Li ±4 % · 탄성계수 −2 % · +19 %).  흐름 밖: SE 조성별 역학을 탄성만으로 줄 세우지 않기 | Fig. 5B · C (카드 §3-6 · §9-4) | [판독] | 낱칸 하나 · 한 방향 · 배치 수 [미확인]

## n — 논문 에이전트 후보
- [n] M. Diaz, A. Kushima, J. Electrochem. Soc. 2021, 168, 020535. (원문 참고 39 그대로) | 흐름 밖 — 같은 장치로 잰 Li 의 성장 응력 · 카드 §13 | papers/ 파일 없음 · wishlist 에 없음
- [n] H. Sun, Q. Liu, J. Chen, Y. Li, H. Ye, J. Zhao, L. Geng, Q. Dai, T. Yang, H. Li, Z. Wang, L. Zhang, Y. Tang, J. Huang, ACS Nano 2021, 15, 19070. (원문 참고 51 그대로) | 흐름 밖 — 무른 탐침 시험의 출처로 적힘 · 카드 §13 | papers/ 파일 없음 · wishlist 에 없음
- [n] N. J. J. de Klerk, M. Wagemaker, ACS Appl. Energy Mater. 2018, 1, 5609. (원문 참고 58 그대로) | 흐름 밖 — 계면 Li 농도가 얼마나 변하나 · 카드 §13 | papers/ 파일 없음 · wishlist 에 없음
- (이미 받을 후보에 있음) Mohayman 2025, ACS Appl. Eng. Mater. 3, 2299 — 같은 그룹의 뒤 논문 · 원문 참고문헌에는 없음.  Ning 2021, Nat. Mater. 20, 1121 — 원문 참고 52.

## 카드 문제
- 새 카드라 카드 문제는 없다.  원문 문제는 카드 §11 에 무게별로 적었다 (결론이 바뀜 2 · 값이나 문장을 옮길 때 조심 11 · 오타 수준 5).
- 다른 카드에서 이 논문을 인용하거나 틀리게 옮긴 줄은 찾지 못했다 (`Diaz` · DOI 로 찾음).
