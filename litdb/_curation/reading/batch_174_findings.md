# batch 174 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-105)

대상: `ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode` · 정독 174 · 메인 세션 대조 전  
서지: Tongtai Ji, Yuxuan Zhang, James Torres, Aleksandar S. Mijailovic, Ya Tang, Xianhui Zhao, Jean-Christophe Bilheux, Jiwei Wang, Brian W. Sheldon, Oluwafemi Oyedeji & Hongli Zhu, “Operando neutron imaging-guided gradient design of Li-ion solid conductor for high-mass-loading cathodes,” *Nature Communications* **16**, 7667 (2025). DOI `10.1038/s41467-025-62518-y`.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음.

## b — 압력을 뺄 때의 되돌아옴

이 배치에 없음.

## c — 항복·경도·크리프와 환산

이 배치에 없음.

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음.

## e — 점접촉 법칙의 한계 범위와 대안

이 배치에 없음.

## f — MPM 다물체 접촉·해상도·수치 오차

이 배치에 없음.

## g — 2D에서 3D로 옮기는 근거

이 배치에 없음.

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음.

## i — 복합 양극의 압력별 기공

- [i] ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode | **압력별 곡선은 없음.** 로딩·측정 두께로 정한 복합층 기공 약 25% 하나, P2D 세 층 모두 0.25. 일반 셀은 층별 10 MPa 예압→300 MPa 치밀화→50 MPa 운전. | 카드 §4-1·4-2·7 / p.10, SI pp.19–20 Table S2 | [인쇄] | 25%가 300 MPa 하중 중 또는 탈압 직후의 기공률이라고 특정할 수 없음. 순수 SE 기준이 아님.

## j — 가압·탈압 계산과 닿는 저자 명시 한계

- [j] ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode | 빔라인 셀 운송 후 체결 토크 저하가 실제 stack 압력을 낮췄을 가능성: “the torque may be lower than what we fixed, which causes a loss of stacking pressure and further affects the performance.” | 카드 §3-3·10 / SI pp.4–5, Discussion 1, Fig. S3 | [인쇄·저자 해석] | 명목 50 MPa와 실제 이력을 구분해야 한다. 압력 손실·전극 복원량의 측정값은 아니다.

## k — DEM 한계를 직접 말한 근거

이 배치에 없음.

## l — 입자 소성을 넣기 어려운 이유와 우회 비용

이 배치에 없음.

## m — 받아들일 통찰

- [m] ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode | 단계 5·7 / 흐름 밖 graded-z: 평균 CAM 75 wt%를 고정하고 막→집전체 SE 33/23.5/14 wt%의 **역순과 균일층까지** 대조한다. 30 mg/cm² NMC811, 2C 정방향은 균일 용량의 171%, 역순은 거의 0. | 카드 §3-5·9 / pp.7–8, Fig. 4 | [인쇄], 역순 끝점 [판독] | 성능 순위는 독립 실험 대조용. CAM·탄소도 함께 재배치되므로 SE만의 미시 기전 확정은 아님. 171%는 저자 보고 비 — Source Data Fig. 4c 블록 평균으로는 176%, 한 규칙으로 재현되지 않으며, 조건마다 한 셀이고 같은 정방향 설계의 다른 셀(S20)은 2C에서 1.32–1.40배 높다 [원자료 판독] [메인 세션 대조 2026-11-30].
- [m] ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode | 단계 7·후보 D0: 동일 접촉망을 비반응 끝–끝 전도 시험과 깊이별 CAM 반응원을 둔 시험으로 따로 평가. 후자에서 막 쪽 이온 전류가 누적되므로 전체 굴곡도 하나로는 층순 효과를 놓친다. | 카드 §3-5·9 / pp.6–7, Fig. 3g,h, 식 (1) | [인쇄·카드 제안] | Fig. 3h는 보존 원리의 도식이며 플럭스 크기의 직접 측정이 아니다.
- [m] ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode | 단계 0·결과 전 대조 항목: pristine 정규화·중앙 ROI·막/집전체 좌표를 먼저 고정. 지름 4 mm 중 폭 1.2 mm만 평균; 33 mg/cm² 충전 약 3 h에 SE 쪽 투과 증가. 방전 23 h 뒤는 ⁶Li 치환과 CAM 리튬화를 분리해 해석. | 카드 §3-2·6 / pp.2–5, Fig. 2, S4, S7, Table S1 | [인쇄·카드 제안] | 투영 신호이지 3D 국소 SOC·기공률이 아니며 박막 대조는 면전류도 절반.
- [m] ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode | 흐름 밖: 후막 운전 상한은 ‘마지막 안정–첫 급락’의 면전류 쌍과 CC 소실로 보고. LCO 30 mg/cm²는 8.44→10.13 mA/cm², 100 mg/cm²는 2.25→5.625 mA/cm². | 카드 §3-7·9 / p.8, Fig. S20–S23 | [인쇄·카드 제안] | 촘촘히 잰 단일 임계값도 단락 CCD도 아니다. 미세 길이척도 불일치는 저자 가설.

## n — 추가 정독 후보

- [n] Bradbury, R. et al. Visualizing lithium ion transport in solid-state Li–S batteries using ⁶Li contrast enhanced neutron imaging. Adv. Funct. Mater. 33, 2302619 (2023). | m: 동위원소 전선과 CAM 반응 전선의 구별; 카드 §3-2·12 ref. 29. | 정본 카드 없음 (papers/ 목록 · 논문 번호 grep — 인용 카드만 있음) [메인 세션 대조 2026-11-30]
- [n] Kim, J. et al. Electrochemical profiling method for diagnosis of inhomogeneous reactions in lithium-ion batteries. Cell Rep. Phys. Sci. 4, 101331 (2023). | m: dQ/dV 피크 변형에서 단순 IR 이동과 비균일 반응을 나누는 근거; 카드 §3-4·12 ref. 34. | 정본 카드 없음 (papers/ 목록 · 논문 번호 grep — 인용 카드만 있음) [메인 세션 대조 2026-11-30]

## 카드 문제

- **원문 내부 불일치 — 영상·배율:** p.4 끝에서 p.5로 이어지는 문장의 “start of the discharge”는 Fig. 2d 충전 구간. p.5 충전 말 3.7 V와 Fig. 2a·S3a의 약 3.8 V 정점(Source Data Fig. 2a 3.8019 V [원자료 판독])도 구분 [메인 세션 대조 2026-11-30]. p.5는 30 mg/cm² 방전 용량 다섯에 배율 넷을 적었다. Fig. 3c와 \(152/199,\ 109/174,\ 80/160,\ 49/141\approx76,\ 63,\ 50,\ 35\%\) [카드 산술]를 대조하면 빠진 배율은 **140 mAh/g의 C/5**다(Fig. 3c 범례에 C/5 인쇄 · Source Data 방전 끝 139.6 [원자료 판독]) [메인 세션 대조 2026-11-30].
- **원문 내부 불일치 — 모델 입력:** p.10 본문 \(\epsilon_e(A/B/C)=0.44/0.35/0.26\), Table S2 전해질 분율은 **0.49/0.38/0.29**; \(0.44^{-2.8}\approx10.0\ne0.49^{-2.8}\approx7.4\). 표의 `Tortuosity` 5/19/42는 본문에서 \(\tau^2\). 표의 세 분율 합은 A 1.00 · B 0.98 · C 0.98이고 `Solid fraction` 0.26/0.35/0.44는 본문 \(\epsilon_e\) 0.44/0.35/0.26을 거꾸로 늘어놓은 수열; 본문 C층 \(0.26^{-2.8}=43.5\) ↔ 인쇄 42 [카드 산술]. 반응속도 상수 단위는 쪽 렌더로 (mol m⁻² s⁻¹)(mol m⁻³)⁻¹·⁵ [메인 세션 대조 2026-11-30]. 표의 두께 행 `3/10/30 mAh/g`는 실험·그림의 로딩 `mg/cm²`와 단위가 다르며 얇은 실험 전극 조성도 표의 B층 가정과 다름.
- **원문 내부 불일치 — 전기화학:** p.5 대칭셀 `<100 mV`는 Fig. S11 마지막 약 0.11–0.12 V 극값까지 포괄하지 못함. Fig. S2b/c의 인쇄 축은 Ω cm²/Ω로 다름. Fig. S23 캡션 29–34 대 패널 29–33·34–38. Fig. 4c와 S20은 단계 이력이 달라 같은 2C 용량으로 합치지 않음(카드 §11). Source Data S2b·S2c에는 #10(3.60 V) 스펙트럼이 같은 숫자로 두 번(축 Ω cm² · Ω) 들어 있다 — 두 단위 가운데 하나는 표기 오류 [원자료 판독] [메인 세션 대조 2026-11-30].
- **원자료 대조 (Source Data xlsx 25개 · 메인 세션) [메인 세션 대조 2026-11-30]:** ① Fig. 3의 30 mg/cm² 기준과 Fig. 4의 균일 대조는 같은 셀의 자료다 — Fig. 3c C/10 = Fig. 4e conventional(1,934 점), Fig. 3c C/20 방전 = Fig. 4d conventional(2,089 점), p.5 값 = Fig. 4c conventional 5·8·11·14·17 사이클 [카드 추론]. ② p.8 비 112–171%는 Fig. 4c의 한 규칙(블록 평균 114–176% · 둘째 사이클 114–170% · 첫 사이클 112–222%)으로 재현되지 않는다. ③ 같은 30 mg/cm² 정방향 NMC 설계의 두 셀(Fig. 4c · S20)이 2C 80.0–83.6 ↔ 110.5–112.1 mAh/g. ④ S20 LCO 1–38 = Fig. 5a 정방향 셀, S21 1–12 = Fig. 5d·5g 정방향 셀 — 고장 시험은 독립 셀이 아니라 연장 [카드 추론]; Fig. 5a 원자료 열 이름은 그림과 반대. ⑤ 100 mg/cm² LCO(Fig. 5h,i) 충전 상한 3.650 V ↔ Methods LCO 3.6 V. ⑥ S10(10 mg/cm² NMC811·LCO, 2C 100회)의 ‘bottom’ 시트는 ‘Top’과 같은 숫자 — LCO 원자료 없음. ⑦ 조건마다 한 셀뿐이라 대표 곡선이 평균인지 극단인지 판정할 수 없다. ⑧ P2D(S25) 충전 용량은 층순 순서는 맞고 1C에서 실측보다 40/57/15%(정/균일/역) 낮다 [카드 산술].
- **외부 카드 [메인 세션 대조 2026-11-30]:** [F] 서지 요지와 Ji의 전선·경사 설계는 일치. 후보의 `no. 1`은 첫 쪽에 없고 **7667은 논문 번호**다. 정본 gandla2026 L420 = 참고문헌 50 줄(‘★★ 카드 없음 — 후막 탈리튬 전선 · SE 함량 경사’) 확인. 후속 카드 kim2026_operando_neutron_thick_nmc811_interior_hotspot L278이 Ji를 ref 20 ‘같은 방법 · 대립 선행’으로 인용 — kim2026 원문은 보지 않음. 정본에 Ji 2025 중복 카드 없음(파일 목록 · DOI · ‘Tongtai’). 타 카드 수정 사항 없음.
- **n 후보 정리 [메인 세션 대조 2026-11-30]:** Bielefeld 2022 (ref. 17 · Bielefeld, A., Weber, D. A., Rueß, R., Glavas, V. & Janek, J. Influence of lithium ion kinetics, particle morphology and voids on the electrochemical performance of composite cathodes for all-solid-state batteries. J. Electrochem. Soc. 169, 020539 (2022) — 원문 p.11 렌더) · Minnmann 2021 (ref. 18) · Stavola 2023 (ref. 21) = 정본에 카드 있음 (`bielefeld2022_li_kinetics_morphology_voids_fem_composite_cathode` · `minnmann2021_jes_charge_transport_bottlenecks` · `stavola2023_thick_nmc111_lpscl_lithiation_gradient_tortuosity`) → 🔗 연결 · n 에서 뺌.
