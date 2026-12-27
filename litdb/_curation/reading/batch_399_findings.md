# 배치 399 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-315)

카드 = `lewis2021_operando_xct_void_interphase_li_lsps_contact_loss` (원문 = 본문 8 쪽 (인쇄 p.503–510) + 방법 2 쪽 (PDF p.9–10) + SI 19 쪽 (Fig. S1–S21) + 원자료 표 4 개 · 크롭 48 = 그림 26 + 식 2 + 근거 문단 20).
서지 (k · l 인용용) = Lewis J. A., Quintero Cortes F. J., Liu Y., … Mukherjee P. P., McDowell M. T., *Linking void and interphase evolution to electrochemistry in solid-state batteries using operando X-ray tomography*, Nat. Mater. 20 (2021) 503–510, DOI 10.1038/s41563-020-00903-2.
재료 = Li₁₀SnP₂S₁₂ 펠릿과 Li 금속 (Li₆PS₅Cl 은 전압 곡선만).  활물질은 없다.  쪽 = 인쇄 쪽 (SI 는 PDF 쪽).

---

## a — 순수 SE 압력별 기공
- [a] lewis2021_operando_xct_void_interphase_li_lsps_contact_loss | 압력별 기공은 없다.  225 MPa 로 누른 LSPS 의 펠릿 밀도 96.8 ± 0.9 % 하나 | PDF p.9 (카드 §0-4) | [본문] | CT 에서 센 부피 몫 (340 µm 정육면체 열 개) · 화소 1.7 µm 아래 기공은 안 보임 · 진밀도와 사진의 상태 (돌리기 전인지 · 누른 채인지) 는 적혀 있지 않음 · LPSCl 아님 → 우리 10–13 % (질량 기준 · 1.64 g/cm³) 와 나란히 두지 않는다

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
이 배치에 없음.

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
- [g] lewis2021_operando_xct_void_interphase_li_lsps_contact_loss | 3D 부피에서 계면을 평면 지도로 투영해 닿은 넓이를 셈했다.  2D → 3D 에 대한 말은 없다 | PDF p.9 · Fig. S20 (카드 §5) | [본문] | —

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] lewis2021_operando_xct_void_interphase_li_lsps_contact_loss | 접촉 손실은 다 만든 셀에서 Li 를 전류로 빼낼 때의 것이고, 제조압을 뺄 때는 다루지 않는다.  적층압은 토크로 어림했을 뿐 재지 않았다 | 카드 §7-1 · §0-4 | [카드 해석] | —

## k — DEM 의 한계 (서지: Lewis et al., Nat. Mater. 2021, 20, 503)
- [k] lewis2021_operando_xct_void_interphase_li_lsps_contact_loss | **말 없음** (입자 계산을 하지 않는다) | — | — | —

## l — 소성변형이 왜 어려운가
- [l] lewis2021_operando_xct_void_interphase_li_lsps_contact_loss | **말 없음** (역학 계산이 없다) | — | — | —

## m — 받아들일 통찰
- [m] lewis2021_operando_xct_void_interphase_li_lsps_contact_loss | **닿은 넓이와 닿은 조각의 크기를 따로 낸다**: 벗기는 계면에서 0.2 mm² 넘는 조각이 9.25 h 에 이미 없고 (0 h 49 · 4 h 45 → 0 % · 지도 넷), 총 넓이는 그 뒤 0.75 h 에 −47.1 % 로 무너졌다.  잰 넓이만 넣고 꼴은 뺀 예측은 10 h 전압의 1/5 만 냈다.  우리 쪽 = 단계 7 의 활물질 – SE 접촉 출력에 이어진 조각의 넓이 분포를 더한다 | p.506–507 · Fig. 4 · S14 (카드 §4-4 · §7-2) | [본문 · 원자료 · 카드 해석] | 셀 하나 · Li 와 LSPS 의 짝 · 남은 차가 전류 집중이라는 것은 저자의 "probably" 이고 계면층의 산화환원 · 물질 전달도 저자가 함께 든다
- [m] 같은 카드 | **닿음 판정 규칙을 값과 함께 적는다**: 다섯 화소 안의 공극 하나로 안 닿음 (엄함), 화소보다 작은 공극은 닿음 (너그러움).  우리 쪽 = 단계 7 (틈 0 과 1 복셀 사이에서 피복 16 ↔ 49 %) | PDF p.9 · Fig. S20 (카드 §7-2) | [본문 · 카드 해석] | —
- [m] 같은 카드 | **넓이 비를 저항 비로 바꾸지 않는다**: 넓이 −6.6 % 에 전압 2.7 배 (5.5 → 8.75 h), 다시 조여 넓이 2.0 배에 전압 약 0.8 배 (30 분 뒤끼리 0.64 → 0.50 V · 다른 셀).  흐름 밖: 사이클 접촉 손실의 저항 환산 | Fig. 4a · S17 (카드 §3-3 · §9-1) | [원자료 · 판독 · 카드 산술] | 두 전극 전압 · 계면층의 몫이 섞임

## n — 논문 에이전트 후보
- [n] Lewis, J. A. et al. Interphase morphology between a solid-state electrolyte and lithium controls cell failure. ACS Energy Lett. 4, 591–599 (2019). (원문 참고 13 그대로) | 흐름 밖 — 계면층이 자라는 셀의 실패 · 카드 §13 | papers/ 파일 없음 · wishlist 에 없음
- [n] Zheng, B. et al. Unraveling (electro)-chemical stability and interfacial reactions of Li10SnP2S12 in all-solid-state Li batteries. Nano Energy 67, 104252 (2020). (원문 참고 43 그대로) | 흐름 밖 — LSPS 계면층의 성분 · 카드 §13 | papers/ 파일 없음 · wishlist 에 없음
- [n] Mistry, A. & Mukherjee, P. P. Molar volume mismatch: a malefactor for irregular metallic electrodeposition with solid electrolytes. J. Electrochem. Soc. 167, 082510 (2020). (원문 참고 50 그대로) | 흐름 밖 — 부분 몰부피 어긋남의 계산 · 카드 §13 | papers/ 파일 없음 (같은 1저자 성의 2026 편은 다른 논문) · wishlist 에 없음
- [n] Seitzman, N. et al. Toward all-solid-state lithium batteries: three-dimensional visualization of lithium migration in β-Li3PS4 ceramic electrolyte. J. Electrochem. Soc. 165, A3732 (2018). (원문 참고 34 그대로) | 흐름 밖 — 황화물 속 Li 를 CT 로 본 앞선 연구 · 카드 §13 | papers/ 파일 없음 · wishlist 는 같은 날 들어온 `dixit2020_…` 편이 싣는다

## 카드 문제
- 새 카드라 카드 문제는 없다.  원문 문제는 카드 §11 에 무게별로 적었다 (약하게 읽을 것 4 · 값을 옮길 때 조심 6 · 오타 수준 2).
- 다른 카드: 이 논문을 "카드 없음" 으로 적어 둔 자리가 있다 (`sandoval2025_operando_…` 609 줄 · `yadav2021_…` 318 줄 · `sandoval2025_electro_chemo_…` 695 줄은 빈칸).  값을 잘못 옮긴 곳은 찾지 못했다.  `sandoval2025_electro_chemo_…` 208 줄은 필라멘트가 전류 집중에서 시작한다는 리뷰의 문장에 이 논문을 붙여 두었는데, 이 논문의 LSPS 셀에는 필라멘트가 없었다 (LPSCl 셀 둘이 단락했고, 전류 집중이 침투를 부른다는 말은 서론에 인용으로 있다).
