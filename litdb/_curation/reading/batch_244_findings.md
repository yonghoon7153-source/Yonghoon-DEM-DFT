# batch 244 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · 후보 표 N-205)

대상: `jain2011_formation_enthalpies_mixing_gga_ggau_calibration` · N-205 (후보 표 밖 · 1저자 12-18 업로드 S1 · SDCP 원고 새 참고문헌 묶음 · DFT / DEM 나눠 쓰기) · 본문 10 쪽 · SI 없음
서지: Anubhav Jain, Geoffroy Hautier, Shyue Ping Ong, Charles J. Moore, Christopher C. Fischer, Kristin A. Persson, Gerbrand Ceder, *Formation enthalpies by mixing GGA and GGA + U calculations*, *Phys. Rev. B* 84, 045115 (2011) · DOI 10.1103/PhysRevB.84.045115

DFT 방법 논문이다 — 0 K 생성엔탈피 보정 · 실험 0 · DEM · MPM · FEM 0 · 압력 · 입자 · 기공 축 없음.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (SE · 압축 없음)

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음 (기계 물성 0)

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

이 배치에 없음

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

이 배치에 없음 (원문의 한계는 U · O₂ 재맞춤 · 금속당 U 하나 · 황화물 U 따로 — 압력과 무관 · 카드 §11)

## k — DEM의 한계

- [k] `jain2011_formation_enthalpies_mixing_gga_ggau_calibration` (Jain et al., 2011, *PRB*) | **말 없음** (DEM 을 쓰지 않는다 · 원자 수준 0 K 에너지 논문) | — | — | —

## l — 소성변형이 왜 어려운가

- [l] `jain2011_formation_enthalpies_mixing_gga_ggau_calibration` (Jain et al., 2011, *PRB*) | **말 없음** | — | — | —

## m — 받아들일 통찰

- [m] `jain2011_formation_enthalpies_mixing_gga_ggau_calibration` | 혼합 보정 ΔE_M 은 양변이 모두 GGA+U 인 반응에서 상쇄되고, GGA (금속 · 비국재) ↔ GGA+U (TM 산화물) 를 잇는 반응에서만 남는다 → 우리 hull · 계면 반응성에서 '보정이 결과를 바꾸나' 를 반응 양변의 계산 수준으로 먼저 가른다 | p.5 · 식 (6) · `txt_p5_eq6_cancel.png` · `eq_6.png` | [인쇄] · 우리 계 적용은 [추정] | 황화물 · 할로겐화물은 원문 시험 밖
- [m] `jain2011_formation_enthalpies_mixing_gga_ggau_calibration` | ΔE_M 은 그 논문의 U · O₂ 에너지에 딸려 있어 바꾸면 다시 맞춰야 한다 (원문) → MP 에너지를 쓸 때 보정 세대 (2011 혼합 · MP2020) 를 한 줄로 밝힌다 · 이 논문 숫자로 MP2020 hull 을 설명하지 않는다 | p.8 · `txt_p8_refit_singleu.png` | [인쇄] | MP2020 실제 값은 카드가 확인하지 않음
- [m] `jain2011_formation_enthalpies_mixing_gga_ggau_calibration` | SDCP 인용: 혼합 보정 · Dudarev 형식 · O₂ 1.36 eV · U 맞춤 방법은 이 논문으로 뒷받침된다 · Ni 3d U 6.2 eV 는 아니다 (Table I Ni 6.0 / Wang 6.4 · '6.2' 0 건) → 6.2 는 Moore et al. PRM 8, 014409 (2024) | p.2 · Table I · `tab_1.png` | [인쇄] | 새 원고판에서 어느 문장에 붙었는지 미확인
- [m] `jain2011_formation_enthalpies_mixing_gga_ggau_calibration` | 'MAE ≈45 meV/atom' 은 49 산화물 (다중음이온 제외 · 삼원 FM 만 · 2011 U · O₂) 의 값 — MP 형성 에너지 정확도로 일반화해 인용하지 않는다 · Table III 로 다시 세면 44 meV/atom | p.5–6 · Table III · `tab_3.png` · `txt_p6_mae_results.png` | [인쇄] · [카드 산술] | 최대 오차 CuAl₂O₄ 238 meV/atom 행은 실험값이 CoAl₂O₄ 와 같아 옮겨 적기 오류 의심

## n — 논문 에이전트 후보

- [n] L. Wang, T. Maxisch, G. Ceder, "Oxidation energies of transition metal oxides within the GGA+U framework," Phys. Rev. B 73, no. 19 (2006): 195107 | O₂ 1.36 eV 보정 · U 맞춤 방법의 원전 (SDCP 방법 문장의 1차 출처) | 참고 15 | litdb 카드 없음
- [n] A. Jain, G. Hautier, C. J. Moore, et al., "A high-throughput infrastructure for density functional theory calculations," Comput. Mater. Sci. 50, no. 8 (2011): 2295–2310 | 고속 계산 기반 · Fe 황화물 U 1.9 | 참고 18 | litdb 카드 없음 (banerjee2020 카드가 ref 78 로 인용)
- [n] V. L. Chevrier, S. P. Ong, R. Armiento, M. K. Y. Chan, G. Ceder, "Hybrid density functional calculations of redox potentials and formation energies of transition metal compounds," Phys. Rev. B 82, no. 7 (2010): 075122 | HSE06 비용 · 정확도 근거 | 참고 25 | litdb 카드 없음
- [n] S. Lany, "Semiconductor thermochemistry in density functional calculations," Phys. Rev. B 78, no. 24 (2008): 245207 | 0 K 근사 (ΔH²⁹⁸ − ΔH⁰ < 0.03 eV/atom) 근거 | 참고 22 | litdb 카드 없음

(서지 세부는 원문 참고문헌 목록 그대로 · 제목은 카드가 원 논문에서 확인하지 않음)

## 카드 문제

없음 — 원문 쪽 어긋남 (MARE 7.7 ↔ 7.5 % · eV ↔ eV/atom · O₂ 0.166 eV/atom ↔ 표 0.8375 eV/O · CuAl₂O₄ = CoAl₂O₄ 실험값 · Fig. 2 Cu 삼원 점 빠짐 · Fig. 5a 'FeP₂O₅' 라벨) 은 카드 §11 · §3 에 적었다. SI 누락 없음 (본문이 SI 를 부르지 않음).
