# batch 271 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · Zn 트랙 Zn-2)

대상: `choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn` · Zn-2 (Zn 배터리 축 1 순위 6 편 가운데 2 번 · 요청 PPT 'Na⁺ · Zn²⁺ · Al³⁺ 와 H₂O · –OH · –COOH · –COO⁻ 결합 · 물–리간드 교환 에너지')
서지: Choi, Abraham, Jang, Sang, Kim (Young-Hoon), Lim (Hyung-Kyu), Yeom, *3D Interconnected Zn-Ion Pathways Through Anionic Nanochannels Surrounding Bacterial Cellulose Nanofibers by Repetitive Interfacial Assembly for Aqueous Zn-Ion Battery Separators*, *Adv. Energy Mater.* 16 (2026) e70929 · DOI 10.1002/aenm.70929

실험 + DFT 분자 덩어리 (NWChem B3LYP/def2-TZVPP/SMD) + DFT 슬랩 (VASP PBE) + 고전 MD (LAMMPS) — DEM 0 · MPM 0 · 가압 0. 질문 a–l 은 DEM · 가압 계획용이라 해당 없음 · m · n 은 '흐름 밖: Zn 트랙' 으로 적는다.

## a — 순수 SE의 압력별 기공 곡선
이 배치에 없음 (고체전해질 · 가압 없음).

## b — 탈압 때 되돌아오는 양과 측정법
이 배치에 없음.

## c — 항복·경도·크리프와 환산
이 배치에 없음 (젖은 분리막 인장 영률 RIA6 5.0 MPa 뿐 · 카드 §3-7 · 그림 S3 · 고체전해질 아님).

## d — 단단한 입자와 무른 입자의 하중 분담·재밍
이 배치에 없음.

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안
이 배치에 없음.

## f — MPM 접촉·강체 결합·해상도
이 배치에 없음.

## g — 2D → 3D 전이
이 배치에 없음.

## h — DEM → FE · MPM 넘김 선례
이 배치에 없음.

## i — 복합양극의 압력별 기공
이 배치에 없음.

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것
이 배치에 없음.

## k — DEM의 한계
이 배치에 없음 (DEM 을 쓰지 않음 · 말 없음).

## l — 소성변형이 왜 어려운가
이 배치에 없음.

## m — 받아들일 통찰
- [m] choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn (Choi 2026 Adv. Energy Mater.) | 교환 정의가 우리 Zn 트랙 §2 ① 과 같다 ([M(H₂O)ₙ] + L → [M(H₂O)ₙ₋₁L] + H₂O · Zn²⁺ n = 6 · SMD) → 같은 수준 재현 점 (B3LYP/def2-TZVPP/SMD · ΔE · 프로판산 음이온 −0.44 eV) 을 우리 첫 묶음에 결과 전 대조 항목으로 | 흐름 밖: Zn 트랙 §2 ① | 카드 §3-1 · §9 ① · 그림 6b · S16 · p.9 | [인쇄] · figure-read (리간드 모양)
- [m] choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn | 같은 논문 안 결합 (맨 이온 −2.77 ~ −4.83 eV) 과 교환 (−0.44 eV) 이 한 자릿수 차 — '결합보다 교환' 을 한 논문 두 값으로 보일 수 있다 · 저자도 "강한 결합만으로는 설명 안 된다" (p.9) | 흐름 밖: Zn 트랙 §2 ① | 카드 §0 · §8-3 | [인쇄]
- [m] choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn | 함정: 덩어리 (프로판산 음이온) 와 슬랩 (아세트산 음이온) 이 한 논문 안에서 다른 리간드 대리 · 0 근처 교환 (COOH · OH) 을 '±0.1 eV 안' 으로만 인쇄 → 0 근처 값은 숫자 · ΔG · 배좌 오차를 같이 | 흐름 밖: Zn 트랙 §2 ① · §3 조각 크기 | 카드 §10 · comparison_vs_ours_Zn §2 | [인쇄] · figure-read
- [m] choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn | MD 보고 꼴 (COOH/COO⁻ 두 계 · 첫 껍질 조성 · 체류 비) 은 가져오되, 상자 · 자름 · 체류 정의가 빠져 숫자 재현은 안 됨 → 우리 MD 길 (가) 를 고르면 그 칸을 결과 전에 적는다 | 흐름 밖: Zn 트랙 §2 MD | 카드 §4-5 · 그림 S18 · SI p.7–8 | [인쇄]

## n — 논문 에이전트 후보
- [n] C. Yang, P. Woottapanit, S. Geng, et al., "A Multifunctional Quasi-Solid-State Polymer Electrolyte With Highly Selective Ion Highways for Practical Zinc Ion Batteries," Nature Communications 16 (2025): 183, https://doi.org/10.1038/s41467-024-55656-2 (원문 ref 52 · 표 S1 (S4) PAAS/LMS/나노셀룰로스 t 0.89) | COO⁻ 부분 탈용매화 근거 [52–54] · PAA 염 계열 → Zn 트랙 2 순위 (PAA · 카복실 Zn 음극) | litdb 확인: papers/ 에 DOI · 'woottapanit' 없음 (12-21)
- [n] J. Teychené, H. R. de Balmann, L. Maron, and S. Galier, "Investigation of Ions Hydration Using Molecular Modeling," Journal of Molecular Liquids 294 (2019): 111394, https://doi.org/10.1016/j.molliq.2019.111394 (원문 ref 51) | 이온 수화 껍질 계산법 → Zn 트랙 ② 탈용매화 · 덩어리 n 선택 | litdb 확인: 없음
- [n] J. Zhou, H. He, F. Xing, Y. Long, T. Mo, J. Mol. Liq. 2024, 403, 124923 (SI ref 14) | OTf⁻ 고전 역장 출처 → Zn 트랙 MD 길 (가) | litdb 확인: 없음
- (참고) 원문 ref 54 = Liu 2026 NML 18, 59 (DOI 10.1007/s40820-025-01921-y) 는 Zn-1 로 이미 진행 중 — 후보에서 뺌.

## 카드 문제
- 원문 문제 20 건은 카드 §10 에 적음 (가장 큰 것: ΔE 만 · 분산 · BSSE · 배좌 · 덩어리 전하 미기재 · 슬랩 · MD 매개변수 전무 · 그림 6c 막대 9 개가 글 값보다 +1.1 – +1.4 mS/cm · 그림 3e 축 단위 S/cm 이어야 맞음 · RIA4 12.7 ↔ 12.0 · 이온화 63 % · 56 % 산술 59.7 · 54.6 % · 'Figure S13 사진' 은 S14 · 그림 S5 (e) ↔ (f) · 황산염 EIS 두께 미기재 · XRD 조건 두 말 · MD 체류 PAA 0.92 ↔ '≈1.0').
- 카드 자체 문제: 없음 (크롭 53 장 전부 봄 · 다시 자름 7).
