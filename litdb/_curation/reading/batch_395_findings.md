# 배치 395 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-311)

카드 = `diallo2024_lps_pellet_density_li_filament_percolating_pores` (원문 = 본문 9 쪽 + SI 17 쪽 (Fig. S1–S13) · 크롭 48 = 그림 18 + 표 2 + 식 8 + 근거 문단 20).
서지 (k · l 인용용) = Diallo M. S., Shi T., Zhang Y., Peng X., Shozib I., Wang Y., Miara L. J., Scott M. C., Tu Q. H., Ceder G., *Effect of solid-electrolyte pellet density on failure of solid-state batteries*, Nat. Commun. 15 (2024) 858, DOI 10.1038/s41467-024-45030-7.
재료 = 75Li₂S–25P₂S₅ 유리 (LPS) 와 Li 금속.  활물질은 없다.  쪽 = 인쇄 쪽 (SI 는 PDF 쪽).

---

## a — 순수 SE 압력별 기공
- [a] diallo2024_lps_pellet_density_li_filament_percolating_pores | LPS 유리 펠릿의 상대밀도 81.8 · 89.2 · 92.3 · 95.3 · 98.6 · 99.9 · 100 % ↔ 200 · 300 · 400 · 500 · 600 · 700 · 1000 MPa = 무게 기공 18.2 · 10.8 · 7.7 · 4.7 · 1.4 · 0.1 · 0 % | Fig. 1a · 2b · 3 (카드 §0-1 · §3-1) | [본문] · [카드 산술] | LPSCl 아님 · 질량 기준 · 분모 1.88 g/cm³ · 누른 채인지 뺀 뒤인지 없음 · 지름은 PEEK 의 소성 변형을 넣어 유한요소로 셈한 값 (1 % = 2 %p) · 유지 시간 · 입경 없음 → 우리 10–13 % (1.64) 와 일치로 적지 않는다
- [a] 같은 카드 | 영상 기공 8.43 · 2.28 · 0.01 % (89.2 · 95.3 · 99.9 %) | Table 1 (카드 §3-3) | [본문] | FIB–SEM 복셀 · 분모 없음 · SI p.9–10 은 81.3 · 89.5 · 100 % 에 붙임

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
- [c] diallo2024_lps_pellet_density_li_filament_percolating_pores | 잰 값 없음.  적층압 8 MPa 에서 충전 없이 저항이 15 h 에 13–23 % 주는 것을 저자는 Li 가 펠릿 속으로 크리프해 들어가는 것으로 풀이한다 | SI p.4 · Fig. S3 (카드 §3-7) | [판독] · 저자의 풀이 | SE 의 크리프가 아니라 Li 의 것 · 펠릿 안의 Li 를 본 자료 없음

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
- [g] diallo2024_lps_pellet_density_li_filament_percolating_pores | 기공 하나의 계산과 셀을 정량으로 견주기 어렵다: 실제 망은 굽고 굵기가 변하고 이어지고 갈라진다 (*"It is challenging to make a quantitative comparison between our simulations and experiments as in reality percolating pore networks are tortuous, have varying radius along the path, and may join and branch"*) | p.5 (카드 §4-4) | [본문] | 계산의 차원은 적혀 있지 않음

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] diallo2024_lps_pellet_density_li_filament_percolating_pores | 상대밀도가 누른 채의 것인지 뺀 뒤의 것인지, 유지 시간이 얼마인지 원문에 없어 압밀 계산의 맞춤 목표로 쓰지 않는다 | 카드 §3-1 · §8 | [미확인] · [카드 해석] | —

## k — DEM 의 한계 (서지: Diallo et al., Nat. Commun. 2024, 15, 858)
- [k] diallo2024_lps_pellet_density_li_filament_percolating_pores | **말 없음** (입자 계산을 하지 않는다) | — | — | —

## l — 소성변형이 왜 어려운가
- [l] diallo2024_lps_pellet_density_li_filament_percolating_pores | **말 없음** (Li 를 굳기 없는 완전 소성 연속체로 둔다 · 식 3 · 항복값은 표에 없음) | p.7 (카드 §5) | [본문] | 전해질 입자의 소성은 다루지 않음

## m — 받아들일 통찰
- [m] diallo2024_lps_pellet_density_li_filament_percolating_pores | **기공률과 따로 "두 면을 잇는 기공 덩어리가 있는가" 를 낸다**: 89.2 와 95.3 % 는 기공률이 8.4 ↔ 2.3 % 인데 가장 큰 덩어리의 몫은 76.8 ↔ 4.88 % 로 갈린다.  다만 가장 큰 덩어리의 몫은 관통을 말해 주지 않고, 95.3 % 는 저자의 글도 "connected" (p.4) 와 "non-percolated" (SI p.4) 로 갈리므로 둘을 따로 센다.  우리 쪽 = 단계 0 · 단계 7 | Table 1 (카드 §3-3 · §4-3 · §9-1) | [본문] · [카드 해석] | 상자 크기와 화소에 매임
- [m] 같은 카드 | **통에서 만든 펠릿의 밀도는 통이 넓어진 만큼 지름을 고쳐야 한다**: PEEK 통의 계산 지름 6.35 → 6.64 (500 MPa) → 6.86 mm (700 MPa).  고치지 않으면 95.3 % 가 104 % 가 된다.  흐름 밖: 실험 표적의 밀도를 받을 때 묻는 항목 | Fig. S2 · SI p.3 (카드 §3-1) | [판독] · [카드 산술] | 셈한 지름의 실측 확인은 없음
- [m] 같은 카드 | **조일수록 단락이 빨라지는 구간이 있다** (200 → 500 MPa 에서 평균 19 → 8 h · 차 11.5 ± 1.6 h (± 는 평균끼리의 표준오차) [카드 산술] · 400 과 500 MPa 는 가려지지 않음).  흐름 밖: 분리막을 이야기할 때 전류 밀도와 재료를 붙인다 | Fig. S4 (카드 §3-2) | [판독] | LPS 유리 · 0.2 mA/cm² · 한 방향 도금

## n — 논문 에이전트 후보
- [n] Tu, Q., Shi, T., Chakravarthy, S. & Ceder, G. Understanding metal propagation in solid electrolytes due to mixed ionic-electronic conduction. Matter https://doi.org/10.1016/j.matt.2021.08.004 (2021). (원문 참고 21 그대로) | 흐름 밖 — 이어지지 않은 기공에 Li 이 생기는 기전 · 카드 §13 | papers/ 파일 없음 · wishlist 에 없음
- [n] Tu, Q., Barroso-Luque, L., Shi, T. & Ceder, G. Electrodeposition and mechanical stability at lithium-solid electrolyte interface during plating in solid-state batteries. Cell Reports Physical. Science 1, 100106 (2020). (원문 참고 28 그대로) | 흐름 밖 — 계산 식의 원전 · 카드 §13 | papers/ 파일 없음 · wishlist 에 없음

## 카드 문제
- 새 카드라 카드 문제는 없다.  원문 문제는 카드 §11 에 무게별로 적었다 (약하게 읽을 것 5 · 값을 옮길 때 조심 11 · 오타 수준 3).
- 다른 카드: 틀린 값은 찾지 못했다.  이 논문을 "카드 없음" 으로 적어 둔 자리는 liu2025 (undecanethiol) · vazquezmercado2026 · schuster2026 · cho2026 · wishlist 다.
