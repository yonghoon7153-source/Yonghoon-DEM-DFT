# 배치 436 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-30 · 듀엣3 · N-352)

카드 = `yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration` (원문 = 출판사 PDF 12 쪽 = 표지 + 인쇄 p.1–11 · Fig. 1–12 · Table 1 · 식 (1)–(17) · SI 없음 · 크롭 49 = 그림 12 + 표 1 + 식 17 + 근거 문단 19 · 판독 959 행 · 공개 원자료 없음).
서지 = Yoshitomi H., Yano T., Ohsaki S., Nakamura H., Watano S., *Numerical Analysis of Consolidation and Agglomerate Disintegration Behavior of Bimodal-Sized Particles Under Compression and Shear Application*, J. Chem. Eng. Jpn. 59(1) (2026) 2696146, DOI 10.1080/00219592.2026.2696146.
⚠ 저자의 "압축 : 전단" 은 판의 속도비다 (z 25 mm/s 고정). 결과값은 거의 다 그림에서 읽었다. 밀도는 모두 누른 채의 값이고, 상대밀도와 기공은 카드가 셈한 진밀도 2.683 g/cm³ 로 바꾼 것이다. 쪽 = 인쇄 쪽 (= PDF 쪽 − 1).

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (순수 SE 계산 없음).

## b — 탈압 되돌아옴
이 배치에 없음 (판을 되돌리는 계산 없음 · *unload* · *release* · *recovery* 0 건).

## c — 항복 · 경도 · 크리프
이 배치에 없음 (탄성 접촉뿐).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
- [d] yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration | 50 MPa 언저리에서 AM 하나의 압축력 0.443–0.470 N, SE 하나 0.0317–0.0349 N → 힘의 비 13–14 (저자 *"one-tenth"*), 단면적비 16 으로 나눈 응력의 비 AM ÷ SE 0.83–0.89 | p.8 · Fig. 9 | [판독] · [카드 산술] | 힘의 정의가 없다 · AM 은 고체의 28 vol% 이고 AM 끼리 거의 닿지 않는 조성 (AM 하나에 AM 0.8) · 두 상의 영률 71 ↔ 21.5 GPa · 전단에 따른 0.3–4 % 차는 Fig. 9 의 압력이 Fig. 7 의 사진만큼 (48.5–53.8 MPa) 다르다면 압력 차와 가를 수 없다

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음 (JKR 을 고른 까닭으로 *"does not demand excessive computation time"* 만 든다 p.3).

## f — MPM 접촉 · 해상도
이 배치에 없음 (DEM).

## g — 2D → 3D
이 배치에 없음 (3D · 2D 언급 없음).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
- [i] yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration | 무작위 배치 · 누른 채: 1 MPa 1.569 · 10.3 MPa 1.675 · 25 MPa 1.849 · 49.4 MPa 1.927 g/cm³ → 기공 41.5 · 37.6 · 31.1 · 28.2 % (압축만 ≈ 1 : 1 · 뒤의 둘은 세 조건이 겹침) | p.5 · Fig. 3 | [판독 ±0.003–0.006] · [카드 산술] | 진밀도 2.683 g/cm³ 는 입력 밀도에서 셈한 값 · 키운 탄성 구 · 원문은 기공률을 적지 않는다
- [i] yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration | 1 : 5 로 옆으로 끌면 같은 밀도까지의 압력이 1.60 g/cm³ 4.6 → 2.2 (각 ±0.8), 1.65 9.2 → 8.1, 1.70 11.3 → 10.7 MPa 로 줄고 1.85 부터는 같다 (밀도 차로는 1–10 MPa 에서 ≈0.02 g/cm³) | Fig. 3 · 카드 §4-B | [판독] | 저자의 말은 *"slightly higher"* · *"below 15 MPa"* · 힘이 걸린 뒤의 명목 전단 변형 ≤1.3 [카드 산술] · 두 번 계산의 흩어짐은 안 실림

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration | 판–입자 마찰 · 점착, 아래 판의 조건, 층의 속도 단면이 없어 옆으로 끈 거리가 층에 얼마나 전해졌는지 모른다 → 전단 변형은 상한으로만 쓴다 | p.3–5 · Table 1 · 카드 §4-C | [미확인] | 전단응력 · 응력비도 없음
- [j] yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration | 층 배치에서 50 MPa 에 AM 의 94–96 % (AM 위) · 87 % (SE 위) 가 처음 쪽에 남고 1 : 5 를 걸어도 2 %p 안쪽으로 같다. 같은 압력의 AM–SE 접촉만 조금 는다 (AM 위 1–49 MPa +3–9 % · SE 위 5–17 MPa +3–4 % · Fig. 6b). 저자: 롤 프레싱 같은 늘임 공정은 *"could not disperse the coarse and fine particles"* | p.8 · Fig. 8 | [판독] · [본문] | *"suggest"* 라고 적음 · 롤도 바인더도 넣지 않은 계산 · 층이 AM 지름의 2.2 배뿐 (50 MPa [카드 산술])

## k — DEM 의 한계
- [k] yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration (Yoshitomi 외 2026, J. Chem. Eng. Jpn. 59, 2696146) | *"we adopted a simple particle size scaling approach that emphasizes qualitative comparison of mechanical behavior, while explicitly acknowledging limitations in absolute force magnitudes and contact-level quantitative accuracy"* | p.2 | [본문] | 크기 · 강성 · 점착 눈금의 한계다. 모양이 변하지 않는다는 한계는 말하지 않는다
- [k] yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration (Yoshitomi 외 2026, J. Chem. Eng. Jpn. 59, 2696146) | *"appropriate scaling of contact stiffness and cohesive forces is indispensable in addition to particle size enlargement"* | p.2 | [본문] | 저자가 남의 연구를 요약한 말이고 이 논문은 그렇게 하지 않았다

## l — 소성변형이 왜 어려운가
- [l] yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration (Yoshitomi 외 2026, J. Chem. Eng. Jpn. 59, 2696146) | 말 없음 (앞선 연구에서 입자 소성이 배위수와 기공을 바꿨다고만 적는다 p.2)

## m — 받아들일 통찰
- [m] 전단 가압의 세기를 판의 속도비가 아니라 층이 받은 전단 변형과 판의 옆 힘으로 적는다 · 단계 5 · R2 · 근거 = 1 : 5 에서도 힘이 걸린 뒤 (1.5 g/cm³ 부터) 의 명목 전단 변형은 1.3 이 상한이고 60 % 넘게는 판 압력이 거의 0 일 때 끝난다 (카드 §4-C [카드 산술] · 미끄럼 없다고 봄)
- [m] 전단과 1축을 압력 기준과 밀도 기준 두 가지로 견준다 · 단계 0 · 단계 5 · 근거 = 같은 압력이면 전단 쪽이 치밀하고 (≈+0.02 g/cm³ · 1–10 MPa) 같은 밀도면 전단 쪽의 접촉이 적다 (AM–SE −8 → −3 %) (Fig. 3 · 4 [판독] · 무작위 배치 · 탄성 구). 같은 압력이면 AM–SE · SE–SE 접촉 수가 3 % 안에서 같으니 (1–50 MPa) 한 사실의 두 얼굴이다
- [m] 전단 가압은 입자 사이 미끄럼을 푸는 표현에서만 뜻이 있다 · 단계 3 · R2 · 근거 = 소성이 없는 이 계산에서 전단의 밀도 이득은 입자가 자리를 옮긴 데서 왔다 [카드 해석]
- [m] SE 덩어리 한 개 시험을 침대에 더하고 AM–SE 접촉 ↑ 와 SE–SE 접촉 ↓ 를 짝으로 본다. 점착은 γ/d 로 맞춘다 · 믹싱 · 단계 5 · 근거 = 강한 덩어리는 AM–SE 가 108 → 294 로 늘어도 SE–SE 는 3 % 만 준다 (Fig. 12 [판독]) · 두 시험점의 γ/d 4 × 10³ 과 4 × 10⁵ J/m³ [카드 산술]
- [m] 섞임과 덩어리 풀기는 가압 앞 단계의 몫으로 둔다 · 믹싱 · 근거 = *"their disintegration is necessary in advance"* (p.9 [본문] · 가설 셋 뒤에 이은 제안 · 까닭은 압축으로 풀려도 그 뒤에 고르게 섞기 어렵다는 것) · SE 선코팅은 시험하지 않았다

## n — 논문 에이전트 후보
- [n] Kondo S, Kume Y, Kobashi M, Kanetake N. 2014. Densification behavior of different metal powders by compression and shear combined loading. Procedia Manuf. 81:1175–1179. https://doi.org/10.1016/j.proeng.2014.10.284 | i · 단계 5 — 압축 + 전단 치밀화의 실험 (금속 가루) | 카드 없음 확인
- [n] Sakai M, Koshizuka S. 2009. Large-scale discrete element modeling in pneumatic conveying. Chem Eng Sci. 64(3):533–539. https://doi.org/10.1016/j.ces.2008.10.003 | k · 후보 D0 — 입자를 키울 때 힘을 맞추는 법 | 카드 없음 확인
- [n] Di Renzo A, Napolitano E, Di Maio F. 2021. Coarse-grain dem modelling in fluidized bed simulation: a review. Processes. 9(2):279. https://doi.org/10.3390/pr9020279 | k — 같은 문제의 총설 | 카드 없음 확인
- [n] Jin X, Shen Y. 2024. Current progress of experimental and simulation work of mixing processes in particulate systems. KONA. 41(0):151–171. https://doi.org/10.14356/kona.2024015 | 믹싱 — 섞임 지표의 총설 | 카드 없음 확인

## 카드 문제
- 그림이 모두 래스터라 겹친 곡선 (압축만 ↔ 1 : 1) 은 갈라 읽지 못한 구간이 있다. 비워 두었다.
- Fig. 12(c) 의 1 : 5 (회색) 곡선은 ≈0 MPa 에서 세로축과 겹쳐 SE–SE 의 처음 값을 "≥5,000" 으로만 적었다. 압축만 · 1 : 1 의 처음 값은 회색에 가려 보이지 않는다.
- 접촉 수가 상자 전체의 수라는 것, Fig. 9 의 힘이 입자마다의 값이라는 것은 크기로 미루어 읽은 것이다 (원문에 정의 없음).
