# batch 213 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · 후보 표 N-174)

대상: `jeong2026_llzo_lco_lacoo3_secondary_phase_mlp_metadynamics_ssneb` · N-174 (후보 표 밖 · 1저자 12-18 직접 업로드 · 논문 20 · 요청 *"dft, dem 잘 분류해서"*) · 본문 11 쪽 + SI 7 쪽 (그림 S1–S7 · 참고문헌 S1–S2).
서지: Wonseok Jeong, Liwen F. Wan, *Exploring Secondary Phase Formation at the Solid-Electrolyte/Cathode Interface from Machine-Learning-Accelerated Atomistic Simulations*, ACS Nano (2026) ASAP · DOI 10.1021/acsnano.6c20227 · CC-BY 4.0.

분류 한 줄: 계산 전용 (AIMD · DFT+U · MLP · 메타다이나믹스 · SS-NEB) · SE · DFT 축 · EXTERNAL · 방법만 · 산화물 LLZO/LCO · DEM · MPM · FEM 없음 · 'GPa' 는 원자 모델 정수압 (원문: 소결 조건 아님) → `comparison_vs_ours_DEM.md` 행 없음.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (원자 모델 · 기공 없음)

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

## g — 2D→3D 전이

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음 (LCO 는 원자 계면 슬랩으로만 나옴 · 복합 전극 · 압착 없음)

## j — 가압·탈압 계산과 닿는 저자 명시 한계

이 배치에 없음 — 0–4 GPa 는 원자 모델 정수압이고 원문이 "GPa-scale pressures are not intended to reproduce practical sintering conditions directly" (본문 p.6 · `txt_p6_gpa_not_sintering.png`) 라고 밝혔다. 입자 가압 계산의 한계가 아니다.

## k — DEM의 한계를 직접 말했는가

말 없음 — Jeong & Wan, *ACS Nano* (2026) ASAP (DOI 10.1021/acsnano.6c20227) · 이 논문은 DEM 을 쓰지도 언급하지도 않는다.

## l — 입자 소성·큰 변형을 계산하기 어려운 이유와 우회

말 없음 — Jeong & Wan, *ACS Nano* (2026) ASAP (DOI 10.1021/acsnano.6c20227) · 입자 계산 없음.

## m — 받아들일 통찰

- [m] `jeong2026_llzo_lco_lacoo3_secondary_phase_mlp_metadynamics_ssneb` | **흐름 밖: MLIP 결과를 DFT 로 다시 재는 다리의 보고 꼴:** MLP 로 만든 이완 영상을 DFT+U 로 다시 재서 상대 에너지 Pearson r 0.90 · 장벽 순위 Spearman ρ 0.84 · 'MLP 가 장벽을 높게 준다' 를 같이 적는다 → 우리 UMA MLIP-MD 의 Ea · D 를 보고할 때 같은 꼴로 일부를 DFT 로 확인한 수치를 붙인다 | 본문 p.4 · Fig. S5 · `txt_p4_mlp_vs_dftu.png` | [인쇄] | 원문은 La–Co–O 자체 NNP · 우리 계 값 아님
- [m] `jeong2026_llzo_lco_lacoo3_secondary_phase_mlp_metadynamics_ssneb` | **결과 전 대조 항목 (장벽 정규화):** 장벽을 셀당 eV 로 적었는지 원자당 eV 로 적었는지 표 머리에 적는다 — 이 논문은 Fig. 3b · S6 'eV' ↔ Fig. S5 'eV/atom' 로 갈려 PΔV 크기가 137 meV/GPa (20 원자 셀당) 대 6.9 meV/atom/GPa 로 20 배 흔들리고, 홉 수 검산 (ν₀ 10¹³ s⁻¹ 가정) 결과도 1000 K '즉시' 대 500 K '수 개월' 로 갈린다 | Fig. 3b · S5 · S6 · 본문 p.5 `txt_p5_pressure_PdV.png` | [인쇄 · 카드 산술] | 정규화 [미확인]
- [m] `jeong2026_llzo_lco_lacoo3_secondary_phase_mlp_metadynamics_ssneb` | **흐름 밖: 치우친 CV 로 모은 경로 통계를 서술하는 법:** '경로가 있다' 의 증거로만 쓰고 확률 · 속도로 쓰지 않는다 — 원문이 스스로 "not intended to provide an unbiased survey" 라고 단서를 달았다 (2217 → 248 도달은 도달률) | 본문 p.9 · `txt_p9_metadynamics_settings.png` | [인쇄] | 우리 comparison §H 운동학 공백은 그대로
- [m] `jeong2026_llzo_lco_lacoo3_secondary_phase_mlp_metadynamics_ssneb` | **흐름 밖: AIMD 배위 통계로 큰 축소 모델을 짓는 꼴:** 계면 AIMD 마지막 10 ps 의 Co–O · La–O · Co–Co · La–La 배위로 2560 원자 무질서 모델을 Packmol 로 지어 계면 섞임 영역만 따로 오래 돌린다 — 다만 Li · Zr · 변형 · 경계를 빼서 결론이 축소 모델 한정 | 본문 p.6 · `txt_p6_step3_reduced_model.png` | [인쇄] | 압력 결론은 스핀 없는 MLP 값 · DFT+U 재확인 없음

## n — 참고문헌 중 원문 확인 후보

- [n] `jeong2026_llzo_lco_lacoo3_secondary_phase_mlp_metadynamics_ssneb` | Vardar et al., *Chem. Mater.* 30, 6259−6276 (2018) — LLZO/LCO 계면 반응 실험 (본문 ref 1) · litdb 없음 | 본문 참고문헌 | 서지 원문 목록 그대로 | 내용 미확인 · a–m 직접 근거 아님 (계면상 수송 공백 §H 자리)
- [n] `jeong2026_llzo_lco_lacoo3_secondary_phase_mlp_metadynamics_ssneb` | Piaggi & Parrinello, *J. Chem. Phys.* 150, 244119 (2019) — 환경 유사도 CV 원전 · litdb 없음 | 본문 Methods 참고문헌 | 서지 원문 목록 그대로 | 방법 원전 · DEM 질문과 무관
- Kim *ESM* 73, 103842 (2024, ref 11) · Scheld *AFM* 33, 2302939 (2023, ref 10) · Feng *ESM* 73, 103776 (2024, ref 12) · Yao *ESM* 71, 103662 (2024, ref 16) — 카드 §13 에 이름만 (litdb 없음 · ls · grep 확인).

## 카드 문제

- 크롭: 도구 그림 13 장 모두 정상 (원해상도로 한 장씩 봄) · fig_1 도구 캡션이 본문까지 붙어 'phase transformation.' 에서 끊었다 (figures.json `caption_fix`) · fig_2 · 4 · 5 · 6 · S4 · S5 도구 캡션은 900 자 상한에서 잘림 (그대로 둠).
- 근거 문단 13 장은 손 크롭 (`manual_crop` · 300 dpi) — 처음 자른 판에 이웃 줄 조각이 묻어 글 줄 좌표에 맞춰 위아래 3.5 pt 줄여 다시 잘랐다.
- SI 누락 없음: 본문이 부르는 Fig. S1–S7 · SI 방법 문단 전부 SI 7 쪽에 있다.
- 원문 문제 (카드 §10 에 13 건): 장벽 단위 eV ↔ eV/atom · Fig. 3 캡션 '10,000' ↔ 본문 2217 · 'strongest correlation' (r 0.44) ↔ Fig. S6 r 0.52 · 'rigid shift' 아닌 에너지 의존 어긋남 · CI 없는 3 영상 장벽 · 20 원자 셀 = 집단 변환 · 치우친 CV · 수준 섞임 · 궤적 하나 · Fig. 4 시간축 (27.4 ns vs 25 ns) · [104] 셀 368 원자 vs 범위 372–396 · 경쟁 이차상 미대조 · 데이터 · 코드 공개 없음 · 본문 단위 오타 '(0.1−1) mS/cm−1'.
- pdf_map: inbox 파일 이름 (`20. SE cathode secondary phase MLIP.pdf`) 이 숫자 접두로 시작해 한 줄 더했다.
