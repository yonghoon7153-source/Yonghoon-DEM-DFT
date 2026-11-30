# batch 188 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-123)

대상: `klingele2015_fib_sem_tomography_artifacts_transport_parameters` · 측정·수송 (f 간접, m 직접) · 단계 0·7 / 결과 전 대조 항목.  
서지: Matthias Klingele, Roland Zengerle, Simon Thiele, “Quantification of artifacts in scanning electron microscopy tomography: Improving the reliability of calculated transport parameters in energy applications such as fuel cell and battery electrodes,” *Journal of Power Sources* 275 (2015) 852–859. DOI `10.1016/j.jpowsour.2014.11.053` [인쇄 PDF p.1].

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 되돌아옴과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음

## e — 큰 변형의 점접촉 한계와 대안

이 배치에 없음

## f — MPM 접촉·해상도와 수치 오차 추정

- [f] `klingele2015_fib_sem_tomography_artifacts_transport_parameters` | **오차 추정만 간접**: 고체 완전 연결 \(300^3\) voxel 기준 12개에서 z 절편을 \(d_c=3,5,\ldots,31\) voxel로 성기게 취하고 같은 σ 풀이를 반복. 원본–조대화본 차이로 방향별 영상 표본화 편향을 분리한다. | 카드 §3-1·4-2·6 / p.3 §2, p.4 Fig. 4, p.7 Table 1 | [인쇄] | MPM 접촉·속도장·지름당 셀 규칙이 아니며, 형상을 고정한 PDE 풀이 격자 수렴도 아니다.

## g — 2D에서 3D로 옮길 때의 근거·경고

- [g] `klingele2015_fib_sem_tomography_artifacts_transport_parameters` | 수직 단면 두 장의 grain 크기 분포로 등방성 여부를 먼저 보고, **명목상 등방이고 구 기반인 재료의 평균 grain 크기**에 한해 2D 평균으로 3D \(d_s\)를 추정한다. 저자는 자기 가상 구조에서 확인했다고 명시했다. | 카드 §4-3·6 / p.7 §4.1 | [인쇄] | 2D 전도도·접촉면·압밀 결과의 3D 전이 근거가 아니다. 타원체와 섬유에는 적합식을 주장할 수 없다고 구분한다(p.7 §4.3).

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — AM + SE 복합 양극의 압력별 기공

이 배치에 없음

## j — 가압·탈압 해석과 닿는 자기 한계

- [j] `klingele2015_fib_sem_tomography_artifacts_transport_parameters` | 압밀 **후 구조를 읽는 단계에만 간접 해당**. “For other materials with different characteristic structures, such as ellipsoids or even fibers, no substantiated statement can be made.” 구형 단봉 구조의 적합식을 눌려 편평해진 입자·다상 접촉에 그대로 적용할 수 없다. | 카드 §6·10–11 / p.7 §4.3, p.8 §5 | [인쇄 · 적용은 카드 판정] | 이 논문이 가압이나 탈압 계산에서 겪은 수치 한계는 아니다.

## k — DEM 한계를 직접 말한 근거

이 배치에 없음

## l — 입자 소성 변형이 어려운 이유·우회·비용

이 배치에 없음

## m — 바로 받아들일 통찰

- [m] `klingele2015_fib_sem_tomography_artifacts_transport_parameters` | **단계 0·7:** 고립 고체/전체 부피와 SVF를 기록하되, 이를 σ 수렴 판정으로 대신하지 않는다. 고립 고체 <3%이고 SVF가 거의 일정해도 모사 60 nm·40% SVF·15 nm 절편에서 \(\sigma_z\)는 +51%, \(\sigma_x\)는 +26%였다. | 카드 §0·3-2·3-3 / p.1, p.3–5 Fig. 3–4, p.8 | [인쇄] | 처음부터 고체 완전 연결인 가상 구조다. 실제 SE 퍼콜레이션 오차의 상한이 아니다.
- [m] `klingele2015_fib_sem_tomography_artifacts_transport_parameters` | **단계 7:** 알려진 기준 복셀 구조에서 면내 간격은 유지하고 절편 누락·반복만 바꾸어 방향별 σ를 다시 푼다. 이후 같은 형상에서의 풀이 격자 수렴과 따로 보고한다. | 카드 §4-2·9 / p.3 §2, p.4 Fig. 4 | [인쇄 · 두 시험의 분리는 제안] | 절편 편향은 분할·정렬·접촉저항 오차와 별개다.
- [m] `klingele2015_fib_sem_tomography_artifacts_transport_parameters` | **단계 7·결과 전 대조:** \(r=d_c/d_s\)와 적합 가능 구간을 먼저 적고 자기 구조에서 보정을 검증한다. 구형계 σ의 선례는 원본·두 배·세 배 간격의 이차 적합, \(r\le1/3\), 가상 기준 평균 편차 z 1.6% / x 1.2%. 목표는 유한한 **면내 해상도**, 무한 해상도가 아니다. | 카드 §6 / p.6 Fig. 7a, p.7 §4.3 Table 1 | [인쇄] | \(q\)는 미지 실험 구조의 신뢰구간이 아니다.
- [m] `klingele2015_fib_sem_tomography_artifacts_transport_parameters` | **흐름 밖: 영상 수송 검증:** 촬영 법선과 물리 축을 분리하고 간격 불확도에 따른 방향 순위까지 보고한다. 기존 CL(\(r=0.21\))에서는 보정 후 x–z 차이가 작아지고 부호도 바뀌었다. | 카드 §3-5·9 / p.6 Fig. 7b, p.7–8 §4.4 | [인쇄] | 보정 후에도 실제 이방성과 간격 추정 오차가 모두 가능한 설명이다.

## n — 원문 확인할 참고문헌 후보

- [n] S. Thiele, T. Fürstenhaupt, D. Banham, T. Hutzenlaub, V. Birss, C. Ziegler, R. Zengerle, J. Power Sour. 228 (2013) 185. (서지 일부만) | m: Fig. 7b 실제 PEMFC CL 검증 자료의 입도·절편·형태 조건 확인. 카드 §3-2·12, 원문 [5]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] T. Hutzenlaub, J. Becker, R. Zengerle, S. Thiele, ECS Electrochem. Lett. 2 (2013) F14–F17. (서지 일부만) | f 간접·m: 법선 절편과 구분할 측면 조대화의 효과 및 검증 자료. 카드 §4·12, 원문 [11]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] N.S.K. Gunda, H.W. Choi, A. Berson, B. Kenney, K. Karan, J.G. Pharoah, S.K. Mitra, J. Power Sour. 196 (2011) 3592. (서지 일부만) | m: p.2에서 인용한 분할·평활화에 따른 기공률 오차의 분모와 비교 조건 확인. 카드 §11–12, 원문 [10]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] T. Prill, K. Schladitz, D. Jeulin, M. Faessel, C. Wieser, J. Microsc. 250 (2013) 77. (서지 일부만) | m: 분할 결과의 형태 정확도를 어떤 기준으로 정했는지 확인. 카드 §11–12, 원문 [9]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] L. Zielke, T. Hutzenlaub, D.R. Wheeler, I. Manke, T. Arlt, N. Paust, R. Zengerle, S. Thiele, Adv. Energy Mater. 4 (8) (2014). (서지 일부만) | m: 배터리 CBD 형태·전도·수송을 잇는 실제 소재 쪽 조건 확인. 카드 §12, 원문 p.4 §3.2 [19]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]

## 카드 문제

- **가리킨 카드**: N-123 행의 저자·제목·저널·권·쪽·해는 p.1과 일치한다. DOI 미기재는 `10.1016/j.jpowsour.2014.11.053`으로 보완 가능. `park2019_electrode_design_methodology_assb_3d` L469의 2차 인용 문장·수치는 제공되지 않아 오류를 단정하지 않는다. 중복·동년 카드는 정본 확인 못 함 (API). → 메인 세션: 중복 카드 없음 (papers/ 목록 · DOI · ‘Klingele’ 검색 — 인용 카드 park2019 만). park2019 L469 = 참고 [28] · [29] 서지 행 (ConductoDict 관행 확인 후보 · 카드 ‘없음’) — 2차 수치 없음 · 서지 일치 [메인 세션 대조 2026-11-30].
- **원문 내부 불일치 — 가능 조건**: p.7 §4.1 *sufficiently high* ↔ §4.2–4.3·Table 1의 **상한**. 이차 적합의 최종점 \(3r\le1\)이므로 시작 \(r\le1/3\) [카드 산술].
- **원문 내부 불일치 — 보정 편차**: p.7의 “Deviations higher than 3.4% are not observed”는 물성별 최저 \(q\)를 택할 때에만 맞는다. Table 1 전체 행의 최대 \(q=\max(4.5,3.6,4.2,\ldots)=4.5\%\) [인쇄 · 카드 산술].
- **원문 내부 불일치 — 평균 기공경**: p.6의 “maximal error … 11%”는 p.8의 최대 **과소**로 한정한다. Fig. 6b의 큰 구·70% 계열 양의 편향 예는 \((18.1/15.3-1)\times100\approx+18\%\)(판독 폭 약 ±5%p)여서 전 구간 절대 상한으로 읽기 어렵다 [판독 · 카드 산술, 카드 §3-4·11].
- **원문 내부 불일치 — 오차막대**: p.8은 보정값의 변화를 *horizontal error-bars*라 하지만 Fig. 7b의 조대화점에는 가로 간격 막대, 보정점에는 세로 σ 폭이 보인다. 간격 1 nm의 불확도와 보정 물성의 반응을 분리해서 읽는다 [인쇄 p.8 · Fig. 7b 크롭 관찰].
- **카드 판독 정정 [메인 세션 대조 2026-11-30]:** §3-5 Fig. 6a 의 \(d_s=30\) 계열 \(r\approx1\) 범위 ‘약 25–28.5’ → ‘약 24.5–28.5’ voxel — SVF 40 % 점이 500 dpi 렌더에서 25 눈금 바로 아래 (≈24.4) 에 있다 (낮은 SVF 가 아래라는 카드 서술과 같은 방향).
- **메인 세션 대조 [메인 세션 대조 2026-11-30]:** p.1–8 쪽 렌더로 약 40 값 — Table 1 의 q 전부 · 접수 · 승인 날짜 · 3–10 µm³ · 192 재구성 · σ 편향 25 / 51 / 61 % · 13 / 26 / 33 % · 2 / 4 / 6 % · 7 / 14 / 17 % · 27 % · 11 % · 18 % / 6 % · 참고문헌 [5] · [9]–[11] · [19] — 틀린 값 1 (위 Fig. 6a 범위). 카드에 τ 표기 없음 (수송량은 σ 와 Laplace 확산 D 로만) — τ 명명 고칠 곳 없음.
- **🔗 [메인 세션 연결 2026-11-30]:** `choi2018_fibsem_3d_composite_cathode_microstructure_tpb_pore_decomposition` · `zhang2023_pfib_multiscale_imaging_4d_thick_cathode` · `landesfeind2018_tortuosity_impedance_vs_tomography` · 역링크 = `park2019_electrode_design_methodology_assb_3d` (참고 [29] 줄 뒤 한 줄).
