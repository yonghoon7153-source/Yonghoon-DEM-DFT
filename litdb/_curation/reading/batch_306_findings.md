# batch 306 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-22 · N-241)

대상: `shanbhag2026_zn_incorporation_li6ps5x_argyrodite` · N-241 (1저자 12-22 업로드 · Zn 전지 아님 · SE·DFT 축) · 본문 15 쪽 + SI 16 쪽 (그림 S1–S10 · 표 S1–S8)
서지: Dhanush Shanbhag, Virginie Viallet, Florian Strauss, Elodie Salager, Laura Albero-Blanquer, Florencia Marchini, Christopher T. Davies, Jean-Noël Chotard, Emmanuelle Suard, Houssny Bouyanfif, Andrey D. Poletayev, M. Saiful Islam, Christian Masquelier, "Effect of Zinc Incorporation on the Structure, Conductivity and (Electro)chemical Stability of Li6−2xZnxPS5X (X = Br, Cl, I) Argyrodite Solid Electrolytes", Chem. Mater. 2026, 38, 10672–10686 · DOI 10.1021/acs.chemmater.6c01878

이종 원자가 치환 argyrodite 의 실험 + MLIP-MD 논문 — DEM 0 · MPM 0. 쪽 = PDF 쪽 (본문 인쇄 = 10671 + N · SI = S 번호).

## a — 순수 SE의 압력별 기공 곡선

- [a] `shanbhag2026_zn_incorporation_li6ps5x_argyrodite` (Shanbhag, Viallet, Strauss 외, Islam, Masquelier, 2026, *Chem. Mater.* 38, 10672–10686) | 곡선은 없고 한 점: Li₆₋₂ₓZnₓPS₅X 분말 200 mg · 10 mm · **625 MPa** 냉간 → 상대밀도 85–87 % (결정 밀도 기준 · 두께 ≈ 1.4 mm) | p.3 · 카드 §3 | [본문] | 압력 하나 · 뺀 뒤로 읽히나 원문에 말 없음 · 입도 없음 · LPSCl 만이 아니라 Br · Cl · Zn 조성을 뭉뚱그린 범위

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D → 3D 경고·증거

이 배치에 없음

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

이 배치에 없음 (NMC622 70 : SE 30 wt% · 20–22 mg → ≈ 88 µm 한 점뿐 · 기공 값 없음 · p.3).

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

- [j] 같은 카드 | EIS 를 잴 때의 셀 압력이 원문에 없다. 25 MPa 를 누른 CCD 셀의 전체 면저항 (≈ 157 Ω·cm²) 이 EIS σ 로 센 SE 저항 (≈ 430 Ω·cm²) 보다 작다 → 압력 · 온도 · 시료 가운데 무엇 때문인지 못 가른다 | p.3 · Fig. S4a · 카드 §5-4 | [판독] · [카드 산술] | 두께는 상대밀도 86 % 로 어림 · CCD 온도 [미확인]

## k — DEM의 한계

- [k] `shanbhag2026_zn_incorporation_li6ps5x_argyrodite` (Shanbhag, Viallet, Strauss 외, Islam, Masquelier, 2026, *Chem. Mater.* 38, 10672–10686) | **말 없음** (DEM 을 쓰지도 인용하지도 않는다) | — | [본문] | —

## l — 소성변형이 왜 어려운가

- [l] `shanbhag2026_zn_incorporation_li6ps5x_argyrodite` (Shanbhag, Viallet, Strauss 외, Islam, Masquelier, 2026, *Chem. Mater.* 38, 10672–10686) | **말 없음** (입자 변형 계산 0 · *"mechanical softness"* 를 장점으로만 언급 p.1) | — | [본문] | —

## m — 받아들일 통찰

- [m] `shanbhag2026_zn_incorporation_li6ps5x_argyrodite` (Shanbhag, Viallet, Strauss 외, Islam, Masquelier, 2026, *Chem. Mater.* 38, 10672–10686) | 도펀트가 음이온 자리 섞임을 같이 바꾸면 σ 변화를 도펀트의 것으로 못 읽는다 — MD 를 섞임만 · 도펀트만 · 빈자리만 · 같이 네 벌로 돌리면 부호가 갈린다 (+83.9 · −57.7 · −92.9 % · 같이 넣으면 +39 %) · 흐름 밖: DFT · MLIP 도펀트 거르기 | Fig. S9 · Fig. 6d · 카드 §5-7 | [SI] · [판독] | 요인은 곱해지지 않는다 (0.78 대 1.39 [카드 산술]) · MD 온도 미기재 · Br 계만
- [m] 같은 카드 | 섞임 효과의 부호는 라그 ≈ 1–2 ns 에서 바뀌고 조성 순위는 ≈ 3 ns 에서 뒤집힌다 → 수십 ps MSD 창으로 도펀트 순위를 정하지 않는다 · 흐름 밖: MD 확산 판독 | Fig. S9a · Fig. 6d · 카드 우리 DFT 대비 | [판독] | 온도가 다르면 뒤집히는 시간도 달라진다
- [m] 같은 카드 | '녹는 한계' 라벨은 넘친 조성까지 만들어 둘째 상을 본 경우 (Br 0.3 → ZnS) 와 시도가 거기서 끝난 경우 (Cl 0.2) 를 나눠 적는다 · 흐름 밖: 도펀트 지도 라벨 | p.4–5 · Table 1 · 카드 HTCS 절 | [본문] | 초록은 둘을 같은 말로 적는다
- [m] 같은 카드 | MLIP 검증은 위원회 분산 (0.010 eV/Å) 이 아니라 DFT 대조 (힘 MAE 0.061 · 빈자리 묶음 0.130 eV/Å · 에너지 51 meV/atom) 로 보고, 결론이 걸린 구조 종류 (빈자리) 를 따로 재야 한다 · 흐름 밖: MLIP 깔때기 | Fig. S5 · Table S8 · 카드 §4-2 | [SI] | 캡션이 *initial model validation* 이라 최종 모형 오차인지 [미확인]

## n — 논문 에이전트 후보

- [n] Zhang, Z.; Zhang, J.; Jia, H.; et al. J. Power Sources 2020, 450, No. 227601 | Al³⁺ 를 Li₆PS₅Br 의 Li 자리에 (m · 도펀트 지도 라벨) | 참고 26 · 카드 관련 카드 줄 | 같은 묶음에서 카드가 생김 → `zhang2020_al_substitution_li6ps5br_argyrodite` (N-245)
- [n] Gao, L.; Xie, Y.; Tong, Y.; et al. Sci. China Technol. Sci. 2023, 66, 2059−2068 | Al³⁺ 가 Li₆PS₅I 의 섞임을 늘린다는 주장 — 이 논문의 Zn · I 실패와 대조 (m) | 참고 27 · 카드 §13 | 카드 없음
- [n] Chen, T.; Zhang, L.; Zhang, Z.; et al. ACS Appl. Mater. Interfaces 2019, 11, 40808−40816 | ZnO 공치환 — Zn 만 넣은 이 논문의 짝 (m) | 참고 30 · 카드 §13 | 카드 없음
- [n] Payne, B. T.; Juelsholt, M.; Pérez-Osorio, M. A.; et al. Energy Environ. Sci. 2025, 18, 8876−8888 | 4a–4d 단거리 질서가 수송을 바꾼다 — 무질서 셀 만드는 법의 근거 (m) | 참고 41 · 카드 §13 | 카드 없음
- [n] Gautam, A.; Sadowski, M.; Ghidiu, M.; et al. Adv. Energy Mater. 2021, 11, No. 2003369 | 냉각으로 Li₆PS₅Br 섞임 조절 — 바탕 섞임이 도핑 효과를 정한다는 읽기의 원전 (m) | 참고 43 (= 66) · 카드 §13 | 카드 없음

## 카드 문제

- 원문 안의 어긋남 (카드 §7): 생산 MD 온도 없음 · MD 시간 20–60 ns ↔ 라그 ≈ 114 ns [판독] · Table S5 Li₅.₄Zn₀.₃PS₅Br ↔ 본문 · Fig. 7 Li₅.₆Zn₀.₂PS₅Br · 습도 39–42 ↔ 42–45 / 37–42 % · Fig. 1e Rwp 3.53 ↔ Table S1 4.30 % · 검증 그림 번호 S4 ↔ S5 · Li₅.₆Zn₀.₂PS₅Br 25 °C 저항 Fig. 5a ↔ Fig. S10d 1.7 배 · 'S 반응 %' 가 10 L 용기를 빼먹은 값으로 보임 · Cl 계 빈자리 설명 ↔ Br 계 MD 의 빈자리 효과.
- 다른 카드와 어긋난 곳: `jang2023_zno_cosubstitution_argyrodite` §6c 의 *"이가 이상의 양이온을 Li 자리에 넣으면 σ 는 내려간다"* 와 §7f 의 Li 예산 ↔ σ 부호 표에 이 논문이 **반례** 다 (Zn 만 · x ≤ 0.1 에서 σ 증가 [본문 p.7]). 그 카드의 숫자는 틀리지 않았다 — 일반화한 문장만 걸린다. 고치지 않고 알린다.
- 저장소 kb · db 의 도펀트 지도 초안은 이 논문을 *초록* 으로 옮겨 "Li₆PS₅Cl 에 0.2 까지" 라고 적었다. 원문 확인: 0.2 는 시도한 최댓값이라 "≥ 0.2" 가 맞다. Br 은 0.2 XRD 단상 · 0.3 에서 ZnS. 고치지 않고 알린다.
- 비교 단계 보강 (12-22 · jang2023 · jang2025 와 견줌): 카드에 저자 말 넷 (∼100 cm⁻¹ 아래 vDOS · Br 분극 까닭 · σ_e 문헌 범위 · 회절 없이 섞임 보기) 과 `Table S7` 작은 봉우리 둘을 더하고, 빠져 있던 적용 인사이트 절을 넣었다. 틀린 값은 찾지 못했다.
