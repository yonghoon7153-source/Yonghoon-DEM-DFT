# 배치 374 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-290)

카드 = `nakamura2023_sulfide_se_wet_milling_coalescence_dry_coating_ncm` (원문 = 출판본 PDF 8 쪽 · 본문 일본어 · Fig. 1–12 · Table 1–2 · 번호 붙은 식 없음 · SI 없음 · 크롭 34 = 그림 12 + 표 2 + 근거 문단 20 · 판독 원자료 1079 행).
서지 = H. Nakamura, T. Masuyama, S. Ohsaki, S. Watano, *Wet Milling of Sulfide Solid Electrolyte Powder for All-Solid-State Batteries and Its Application to Dry Coating of Cathode Active Material with Solid Electrolyte*, J. Soc. Powder Technol., Japan 60 (2023) 559–566, DOI 10.4164/sptj.60.559.
⚠ 재료 = 비정질 Li₃PS₄ + LiNbO₃ 입힌 NCM111 · LPSCl 아님 · 실험만 (계산 없음).  쪽 = PDF 쪽 (1–8).

---

## a — 순수 SE 압력별 기공
- [a] nakamura2023_sulfide_se_wet_milling_coalescence_dry_coating_ncm | 비정질 Li₃PS₄ 펠릿 상대밀도 0.94 (원료) · 0.91 (습식 충격) · 0.96 (다환 매체) @ 360 MPa 한 점 | p.4 (카드 §2 · §3-2) | [본문] | 분모 진밀도 · 누른 채인지 · 유지 시간 [미확인] · 압력 곡선 없음

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
이 배치에 없음 ("비교적 무르고 소성 변형성이 크다" 는 서술과 인용뿐 · p.2).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
- [d] nakamura2023_sulfide_se_wet_milling_coalescence_dry_coating_ncm | LPS 로 덮이지 않은 NCM 끼리 닿아 눌림 때 응력이 몰려 깨졌다는 풀이 (숫자 없음) | p.7 · Fig. 12c (카드 §3-4) | [본문 · 저자 풀이] | 응력 측정 · 계산 없음

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
말 없음 (단면 SEM 만).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
- [i] nakamura2023_sulfide_se_wet_milling_coalescence_dry_coating_ncm | 360 MPa 전극 단면: 고른 막 (3.4 µm 손님) 보다 낱알 피복 (1.2 µm 손님) 에 빈틈이 비교적 많다 (정성) | p.5 · Fig. 12a · b (카드 §3-6) | [본문] | 기공 숫자 없음 · 압력 하나

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] nakamura2023_sulfide_se_wet_milling_coalescence_dry_coating_ncm | 상대밀도를 언제 쟀는지 (누른 채 · 뺀 뒤) 와 운전 압력이 적혀 있지 않다 | 카드 §17 | [미확인] | —

## k — DEM 의 한계
말 없음 (계산이 없는 실험 논문).

## l — 소성변형이 왜 어려운가
- [l] nakamura2023_sulfide_se_wet_milling_coalescence_dry_coating_ncm (Nakamura 2023, J. Soc. Powder Technol., Japan 60, 559) | 계산의 어려움은 말하지 않는다.  합일의 실험 서술 (충격식 SEM): *"大粒子表面に微粒子が埋没しており，微粒子が大粒子と合一していた"* (큰 입자 겉에 가는 입자가 파묻혀 합일해 있었다) | p.3 · Fig. 5d (카드 §3-1) | [본문] | 습식 충격 200 MPa 토출 · 변형량 측정 없음

## m — 받아들일 통찰
- [m] SE–SE 의 "붙음" (표면 힘 · 떨어질 수 있음) 과 "합일" (한 덩이 · 떨어지지 않음) 을 접촉 기록에서 따로 둔다 · 후보 D0 · 조건 R3 · 근거 = 원문이 두 낱말을 갈라 쓰고 본 것은 합일뿐이다.  벽 부착으로 순 LPS 가 준 것은 붙음의 간접 자료 (저자 풀이 · 크기 없음) (카드 §3-1 · §4-6 · [본문 낱말 셈])
- [m] 입도는 부피 기준인지 개수 기준인지 적고 맞춘 뒤 견준다 · 단계 0 · 근거 = 같은 NCM 이 부피 5.4 ↔ 개수 4.7 µm 로 적혀 있다 (카드 §2 · [이웃 카드 값])
- [m] 코팅 뒤 순 조성을 재고 모델 조성도 순 값으로 둔다 · 단계 5 · 흐름 밖: 코팅 실험 · 근거 = 넣은 15 wt% 가 10.8–16.8 wt% 로 갈림 (Table 2 · [본문])
- [m] 셀 용량 비는 전류와 회차를 붙여 적는다 · 흐름 밖: 실험 대조 · 근거 = 같은 두 시료의 차가 15 → 45 % (카드 §3-5 · [판독])

## n — 논문 에이전트 후보
없음 (필요한 앞 논문은 카드가 있거나 이미 목록에 있다: [4] Geldart 1973 은 wishlist, [8] Hayakawa 2022 (103470) 은 받을 논문 62번).

## 카드 문제
- 고칠 곳 없음 (연 줄에서만 봤다).
- 더 적어 두면 좋을 자리: `kawaguchi2017_…` 은 부피 기준 D50, `nakamura2020_…` · `kawaguchi2023_…` · `hayakawa2022_…` · `hayakawa2023_…` 은 개수 기준 중앙값이다.  같은 NCM 이 5.4 와 4.7 µm 로 적혀 있으니 크기비를 견줄 때 기준을 맞춘다.
