# batch 191 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-126)

대상: `ozkan2010_vgcnf_mechanical_properties_tensile` — 흐름 밖: VGCF 강성 입력·리포 SI 각주.  
서지: Tanil Ozkan; Mohammad Naraghi; Ioannis Chasiotis. Mechanical properties of vapor grown carbon nanofibers. *Carbon* 48 (2010) 239–244. DOI `10.1016/j.carbon.2009.09.011` [인쇄 PDF p.1]. 이하 p.는 PDF 쪽.

## a — 순수 SE의 압력별 기공·진밀도 기준

이 배치에 없음

## b — 탈압 뒤 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프 및 일축 항복 환산

이 배치에 없음

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·다물체·강체 결합 및 해상도

이 배치에 없음

## g — 2D에서 3D로 옮길 때의 근거

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음

## j — 가압·탈압 계산에 닿는 직접 한계

이 배치에 없음

## k — DEM의 한계를 직접 말한 근거

이 배치에 없음

## l — 입자 소성변형 계산의 난점·우회·비용

이 배치에 없음

## m — 받아들일 통찰

- [m] `ozkan2010_vgcnf_mechanical_properties_tensile` | **흐름 밖: VGCF 강성 SI 각주**에 PS 180 ± 60 GPa / HHT-LD 245 ± 52 GPa를 ‘직선화 후 단섬유 축 인장, 등급별 평균’으로 기록하고 OX는 비워 둔다. | 카드 §0-1·3-1·10 / p.1 초록, p.2 Table 1, p.5 | [인쇄] | 모든 VGCF의 최솟값–최댓값이 아니며 LPSCl·NCM 또는 망 유효 강성이 아니다.
- [m] `ozkan2010_vgcnf_mechanical_properties_tensile` | **결과 전 대조 항목·흐름 밖: 섬유망 응답**에서는 초기 굴곡 구간과 펴진 뒤의 기울기를 나누어 보고한다. 예시 곡선의 302.5 GPa는 후자에 적합한 값이다. | 카드 §3-2·6·9 / p.2 Fig. 1b·§2, p.5 §3 | [인쇄] | 정렬만으로 직선화가 보장되지 않는다. 이 예시의 등급 및 공통 전환 변형률은 미확인이다.
- [m] `ozkan2010_vgcnf_mechanical_properties_tensile` | **단계 0의 정의 고정·흐름 밖: 섬유 파단력 대조**에서 외경 원판/중공 벽 중 어느 단면으로 나누는지 미리 명시한다. \(D_i/D_o\approx1/2\)이면 같은 힘에 대해 \(\sigma_{\rm wall}/\sigma_{\rm nom}=1/[1-(D_i/D_o)^2]\approx4/3\). | 카드 §6–9 / p.2 §2, p.3 §3 | [인쇄: 약 ½·약 33%] [카드 산술: 단면비] | 일부 섬유에서 확인한 내경이다. 압밀 기공의 측정·보정값이 아니다.
- [m] `ozkan2010_vgcnf_mechanical_properties_tensile` | **흐름 밖: 탄소 보강재 파단 통계**에는 평균·Weibull 특성강도·형상모수를 따로 기록한다. HHT-LD → OX에서 표 평균은 2.35 → 2.40 GPa지만 특성강도는 2.85 → 2.75 GPa, \(m\)은 7.3 → 4.4다. | 카드 §3-1·6·11 / p.2 Table 1·Eq. (1), p.3 Fig. 2 | [인쇄] | 산화 뒤 ‘강도 감소’는 통계량을 지정해야 한다. 인장 파단을 압축 항복으로 환산하지 않는다.

## n — 참고문헌에서 추가로 볼 후보

- [n] Uchida T, Anderson DP, Minus ML, Kumar S. Morphology and modulus of vapor grown carbon nano fibers. J Mater Sci 2006;41:5851–6. | m: VGCNF 형태·탄성률 비교에서 시험 모드와 단면 정의 확인. 카드 §12, p.1 §1·p.5 ref [4]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] Naraghi M, Chasiotis I, Kahn H, Wen Y, Dzenis Y. Novel method for mechanical characterization of polymeric nanofibers. Rev Scientific Instrum 2007;78(8):085108-1–7. | m: 게이지 신장과 로드셀 처짐을 분리하는 MEMS·DIC 실험 대조법. 카드 §4-1·12, p.2 §2·p.6 ref [7]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] Naraghi M, Chasiotis I. Optimization of comb-driven devices for mechanical testing of polymeric nanofibers subjected to large deformations. J Microelectromech System 2009. doi:10.1109/JMEMS.2009.2026944. | m: 추적 가능한 로드셀 힘 교정 절차의 원 출처. 카드 §4-1·12, p.2 §2·p.6 ref [9]; 서지 일부만(권·쪽 미기재). | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] McCarty A, Chasiotis I. Description of brittle failure of non-uniform MEMS geometries. Thin Solid Films 2007;515(6):3267–76. | m: 작은 표본의 Weibull 모수 적합과 확률점 추정법 확인. 카드 §4-2·6·12, p.2–3 §2–3·p.6 ref [11]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]

## 카드 문제

- **이웃 인용:** 후보 표가 `lawrence2008_single_vgcnf_elastic_modulus_morphology` L315·L325에 귀속한 **180–245 GPa**의 두 중심값은 원문과 일치한다. ‘PDF 미확보’였던 근거를 **p.2 Table 1의 등급별 인장 평균**으로 보완할 수 있다. 해당 줄 전문·동년 카드 중복은 **정본 확인 못 함 (API)**. → 메인 세션: 중복 카드 없음 (papers/ 목록 · DOI · ‘Ozkan’ 검색 — 인용 카드 endo2001 · lawrence2008 만). lawrence2008 L315 · L325 = Ozkan 값 ‘[미확인]’ · ‘PDF 미확보 그대로’ — 이 카드로 해소 [메인 세션 대조 2026-11-30].
- **원문 내부 불일치 — 특성강도:** Table 1의 PS/HHT-LD/OX **3.35/2.85/2.75 GPa**와 p.3 본문의 **3.34/2.84/2.74 GPa**는 각각 표 − 본문 **+0.01 GPa** [인쇄·카드 산술]. p.1 초록은 본문 범위를 따른다.
- **원문 내부 불일치 — Fig. 2의 보이는 점과 Table 1 평균:** 각 사각형에 같은 가중치를 주면 HHT-LD는 **31.83/12 ≈ 2.65 GPa** [판독·카드 산술, p.3 Fig. 2b; 가로 약 ±0.04 GPa]로 표 평균 **2.35 GPa** [인쇄 p.2]와 약 **0.30 GPa** 다르다. PS·OX를 포함한 판독 목록과 식은 카드 §3-3·11. 원시 표본 대응을 확인하지 못해 표를 고치지 않는다.
- **원문 내부 표현 차이 — 산화 후 강도:** p.5의 소폭 감소는 특성강도 차 **−0.10 GPa**와 맞지만, Table 1 평균의 차는 **+0.05 GPa**다 [카드 산술, p.2 Table 1]. OX의 \(E\)는 표에서 ‘–’이므로 결론의 포괄적 서술로 보충하지 않는다.
- **n 후보 정리 [메인 세션 대조 2026-11-30]:** 원문 ref [5] Endo 2001 (*Carbon* 39, 1287) 은 n 목록에 없었으나 정본에 카드 있음 (`endo2001_vgcf_basic_properties_battery_applications`) → 🔗 연결. ref [3] Lawrence 2008 은 이미 🔗.
- **메인 세션 대조 [메인 세션 대조 2026-11-30]:** p.1–6 쪽 렌더로 약 45 값 — Table 1 (E · 평균 강도 · 특성강도 · Weibull 계수 세 등급) · 150 nm · 600 / 2800 °C · 3.34 / 2.84 / 2.74 GPa 본문값 · Fig. 2 점 · 날짜 · 참고문헌 [1]–[14] — 틀린 값 0. 오기 ‘排向만으로는’ → ‘정렬만으로는’. 원문의 *tortuosity* 는 섬유의 처음 굴곡 (p.5) 이라 τ 명명 고칠 곳 없음 — 카드에 그 뜻을 한 줄 적음.
- **🔗 [메인 세션 연결 2026-11-30]:** `endo2001_vgcf_basic_properties_battery_applications` (ref [5]) · 역링크 = `endo2001_vgcf_basic_properties_battery_applications` §14 · `lawrence2008_single_vgcnf_elastic_modulus_morphology` §13 한 줄씩.
