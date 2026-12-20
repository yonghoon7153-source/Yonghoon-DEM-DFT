# batch 250 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · 후보 표 N-191)

대상: `therrien2026_obelix_li_sse_experimental_rt_conductivity_cif_dataset_ml_benchmark` · N-191 (1저자 12-18 업로드 D1 · 정식본으로 카드 · arXiv 판과 차이 · csv · CIF 로 주장 확인 · DFT / DEM 나눠 쓰기 · SI 누락 보고 요청) · 본문 9 쪽 + SI 6 쪽
서지: F. Therrien, J. Abou Haibeh, … , H. Guo, A. Hernández-García, H. Shin, *OBELiX: a curated dataset of crystal structures and experimentally measured ionic conductivities for lithium solid-state electrolytes*, *Digital Discovery* 5, 910–918 (2026) · DOI 10.1039/d5dd00441a

문헌 실험값을 모은 데이터셋 + ML 벤치마크 논문이다 — DFT · MD · DEM · MPM · FEM 계산 0 · 압력 · 기공 자료 0.  쪽 = 인쇄 쪽 (p.910–918 = PDF 쪽 + 909) · SI 쪽 = PDF 쪽.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (OBELiX 에 펠릿 밀도 · 압력 열 없음 · 저자 한계 p.917)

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

## g — 2D → 3D 전이

이 배치에 없음

## h — DEM 에서 FE · MPM 으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음

## j — 카드가 스스로 적은 한계 가운데 가압 · 탈압 계산과 닿는 것

- [j] therrien2026_obelix_li_sse_experimental_rt_conductivity_cif_dataset_ml_benchmark | 측정 σ 는 측정 조건 (주파수 · **압력** · 장치 · 전극) · 미세구조 (입도 · **기공** · 상순도) · 공정 (소결 · **냉 / 열간 압착**) 에 달렸고 데이터에 없다 — "may have important effects on the measured ionic conductivity. The absence of these factors in OBELiX sets a bound to the performance of the models" | 카드 §7-2 · 논문 p.917 §5 · `txt_p8_limitations_measurement_microstructure.png` | 원문 문장 | 실험 σ 를 재료 상수로 쓰지 말라는 근거일 뿐 · 수치 0

## k — DEM 의 한계

말 없음 (DEM 을 쓰지 않음)

## l — 소성변형이 왜 어려운가

말 없음

## m — 받아들일 통찰

- [m] therrien2026_obelix_li_sse_experimental_rt_conductivity_cif_dataset_ml_benchmark | 실험 σ_RT 의 '같은 물질 반복 측정 산포' log10 RMSD 0.63 · MAD 0.41 (48 묶음 · 122 개) 를 결과 전 대조의 실험 쪽 허용 띠로 미리 적는다 | 자리: 결과 전 대조 항목 · 흐름 밖: MLIP-MD σ 검증 | 근거: 카드 §3-1 · §9-1 · 논문 p.914 · csv 재셈 0.630 · 0.408 [자료 셈] | 함정: Li6PS5Cl 한 조성 안에서도 2.05 ↔ 0.033 mS/cm (62 배 · 카드 §3-6)
- [m] therrien2026_obelix_li_sse_experimental_rt_conductivity_cif_dataset_ml_benchmark | 데이터 위생 점검표 — 검열값 (<1E-10) 은 숫자 칸과 분리 · CIF 조성 ↔ 표 조성 기계 대조 (Li 자리 일반 위치 오입력 · Li · H 빠짐) · σ 종류 (총 / 벌크) 열 · 한 행 DOI 여럿 표시 | 자리: 흐름 밖: 우리 σ · 구조 자료 묶음 (db/properties) 과 MLIP 학습 자료 | 근거: 카드 §3-6 · §9-2 · §10-3 · §10-10 (OBELiX csv 26 CIF 조성 어긋남 · 아지로다이트 9yt Li 45.9 대 24 / 셀 · 검열값 37 · 그중 36 이 CIF 항목)
- [m] therrien2026_obelix_li_sse_experimental_rt_conductivity_cif_dataset_ml_benchmark | 누출 막는 분할 (같은 논문 · 같은 조성은 한 쪽) + 학습 중앙값 예측 기준선 + 실험 산포 선을 함께 보고하는 벤치마크 꼴 | 자리: 흐름 밖: σ 대리 모형 · ML 평가 | 근거: 카드 §5-1 · §9-3 · 논문 p.914 · Fig. 4 · 'GNN 이 중앙값 수준' (SI Table S1 2.52–3.08 대 2.81)
- [m] therrien2026_obelix_li_sse_experimental_rt_conductivity_cif_dataset_ml_benchmark | 공개 CIF (잡음 N(0, 0.01) 분수좌표 · 10 Å 셀이면 좌표당 0.1 Å) 를 DFT · MD 출발 구조로 쓰지 않고 ICSD ID 로 원본을 받는다 | 자리: 흐름 밖: DFT · MLIP 검증 셀 준비 | 근거: 카드 §3-1 · §9-4 · 논문 p.913

## n — 논문 에이전트 후보

- [n] F. A. Laskowski, D. B. McHaffie and K. A. See, *Energy Environ. Sci.*, 2023, 16, 1264–1276 | OBELiX 출발 자료 (1346 σ_RT + ICSD 344) · m 의 '실험 σ 산포' 를 더 큰 집합으로 볼 원전 · 카드 §14 | litdb 확인: papers/ 에 laskowski* 카드 없음 (chang2026_performance… · jain2026_ml_pipelines… 가 이름만 언급)
- [n] D. B. McHaffie, Z. W. Iton, J. M. Bienz, F. A. Laskowski and K. A. See, *Digital Discovery*, 2025, 4, 1518–1533 | 경쟁 데이터셋 571 · OBELiX 와 256 겹침 · 카드 §14 | litdb 확인: mchaffie* 없음
- [n] C. J. Hargreaves, M. W. Gaultois, L. M. Daniels, E. J. Watts, V. A. Kurlin, M. Moran, Y. Dang, R. Morris, A. Morscher, K. Thompson, et al., *npj Comput. Mater.*, 2023, 9, 9 | LiIon 820 개 · 온도별 σ (서지 일부만 — 원문 목록이 'et al.') · 카드 §14 | litdb 확인: hargreaves* 없음
- [n] J. Qi, S. Banerjee, Y. Zuo, C. Chen, Z. Zhu, M. H. Chandrappa, X. Li and S. P. Ong, *Mater. Today Phys.*, 2021, 21, 100463 | 계산 σ 와 실험 σ 의 차이를 메우는 규약 — 우리 MD σ 대조 (m 첫 항목) 와 직결 · 카드 §14 | litdb 확인: 카드 없음 (lee2024_multicomponent… · phuthi2026_mlip… 가 인용만)

## 카드 문제

없음 (2 차 인용 대조: jain2026_ml_pipelines… L201 '~600 · 약 절반 CIF' · phuthi2026_mlip_ssb_perspective L60 'OBELiX (실험 σ)' — 원문과 맞음)
