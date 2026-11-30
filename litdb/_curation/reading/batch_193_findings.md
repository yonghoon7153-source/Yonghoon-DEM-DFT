# batch 193 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-128)

대상: `liu2024_grain_level_chemomechanics_composite_cathode_degradation` · 흐름 밖: 결정립 화학역학 열화 · 조건 R7 간접 근거.  
서지: Chuanlai Liu, Franz Roters & Dierk Raabe. “Role of grain-level chemo-mechanics in composite cathode degradation of solid-state lithium batteries.” *Nature Communications* **15**, 7970 (2024). DOI `10.1038/s41467-024-52123-w`.

## a — 순수 SE 압력별 기공·진밀도·측정 상태

이 배치에 없음

## b — 탈압·되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프 값과 정의

- [c] `liu2024_grain_level_chemomechanics_composite_cathode_degradation` | 1 C 방전 민감도 계산의 **등방 J2 입력 항복강도**: 산화물 2 GPa, 결정성 황화물 450 MPa, 비정질 황화물 200 MPa. 인용된 indentation 범위는 각각 산화물 2–3 GPa, 황화물 200–450 MPa. | 카드 §3-1·3-6·7 / p.8–9, Fig. 6c–f | [인쇄] | 이 논문 자체의 일축 시험 아님. LPSCl 지정·압입에서 일축 항복으로의 환산·분말 Heckel 항복압력 없음.
- [c] `liu2024_grain_level_chemomechanics_composite_cathode_degradation` | NMC811 기저면의 초기/포화 슬립저항 39/86 MPa, 경화 \(h_0=75\) MPa. | 카드 §3-2·4-2 / SI p.8 Table S1, 본문 p.13 식 (15)–(16) | [인쇄] | AM 결정 내 분해전단에 대한 값. 입자 전체 압축 항복·파괴값이나 SE 강도가 아니다.

## d — 혼합 압밀 중 단단한 입자의 하중 몫·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙의 유효범위와 대안

이 배치에 없음

## f — MPM 접촉·다물체·해상도 규칙

이 배치에 없음

## g — 2D에서 3D로 옮기는 근거·경고

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘기는 선례

이 배치에 없음

## i — 복합 양극 압력별 기공

이 배치에 없음

## j — 가압·탈압 연구와 닿는 명시적 한계

- [j] `liu2024_grain_level_chemomechanics_composite_cathode_degradation` | “While the present study uses the maximum principal stress distribution to analyse contact mechanics problems, the current model does not explicitly account for mechanical fracture.” | 카드 §0·4-4·10 / p.3, 재확인 p.8 | [인쇄] | 계면 인장응력은 접촉 상실의 구동력이다. AM 파단이나 탈압 뒤 접촉면적의 근거가 아니다.
- [j] `liu2024_grain_level_chemomechanics_composite_cathode_degradation` | SE는 기본적으로 탄성 연속체. 탄소성 황화물 비교에서 계면응력은 완화되지만 NMC 전단 분포의 변화는 작다. | 카드 §3-6·8 / p.8–9, Fig. 6e,f | [인쇄·판독] | 국소 구성식의 영향과 입상 재배열·공극 채움을 구분해야 한다. 외부 압력 이력 없음.

## k — DEM의 한계를 직접 말했는가

이 배치에 없음. Liu, Roters & Raabe (2024), *Nature Communications*는 FEM 논문이다. 단단한 구·점접촉·독립 접촉 가정의 한계를 뒷받침하는 직접 인용문이나 겹침 상한은 없다.

## l — 소성·큰 변형의 어려움과 선택한 처리

- [l] `liu2024_grain_level_chemomechanics_composite_cathode_degradation` · Chuanlai Liu, Franz Roters & Dierk Raabe (2024), *Nature Communications* | “A thermodynamically consistent chemo-mechanical model is derived within the finite strain framework, which is suitable for addressing the large volume change induced by Li intercalation in Ni-rich NMC cathodes” (p.2, 인용번호 생략). \(F=F_eF_cF_p\), 기저면 슬립·포화 경화, \(\mu_\mathrm{mech}\)를 통한 역학→수송 되먹임. | 카드 §4-2–4-4 / p.12–14 식 (8)–(21), (23)–(27); SI Table S1 | [인쇄] | 분말의 소성 접촉 구현이 어렵다는 증거는 아니다. 하중은 Li 삽입/탈리, 연화 DEM·다접촉 보정 없음.
- [l] `liu2024_grain_level_chemomechanics_composite_cathode_degradation` · Chuanlai Liu, Franz Roters & Dierk Raabe (2024), *Nature Communications* | 200개 무작위 일차립의 3D RVE. GITT·NMR·XRD에 서로 다른 물성 함수를 맞추고, 방전 뒤 국소 전단 12% 초과 문턱은 인용 원자계산과 산소 결핍 분포를 함께 써 선택. PETSc 병렬 FEM, staggered Newton/FGMRES+AMG. | 카드 §3-1·4-3 / p.2–3·13–14, SI Fig. S1–S3 | [인쇄] | 전단 문턱 한 개는 열화 분류용이며 전체 구성식을 한 값으로 맞춘 것이 아니다. 요소 수·CPU 시간·mesh 수렴 미보고.

## m — 받아들일 통찰

- [m] `liu2024_grain_level_chemomechanics_composite_cathode_degradation` | **R7·결과 전 대조 항목:** AM 내부는 표면에서의 거리별 전단, AM–SE 경계는 최대주응력 분포, 실제 파괴·접촉 상실은 독립 관측량으로 등록한다. | 카드 §3-3·6·9 / Fig. 3i,j·5b, p.3·8 | [인쇄·판독에 근거한 제안] | 12% 문턱을 가압 파단 기준으로 옮기지 않는다.
- [m] `liu2024_grain_level_chemomechanics_composite_cathode_degradation` | **흐름 밖: 이력 비교:** 같은 \(\theta\)라도 방전과 충전을 나누어 보고한다. 산화물 계면 평균 378/580 MPa 차이는 상태 하나만 저장할 때 잃는 정보다. | 카드 §3-4·7 / p.6, Fig. 4f | [인쇄] | 스택 압력 또는 탈압량이 아니다.
- [m] `liu2024_grain_level_chemomechanics_composite_cathode_degradation` | **단계 7·흐름 밖: 수송 병목 분리:** 입자 간 접촉망 수송, AM 입계 확산, 계면 인장 지표를 분리한다. 입계 확산을 빠르게 해 용량을 높여도 계면 인장 분포는 남는다. | 카드 §3-6·9 / p.9–10, Fig. 6g–j | [인쇄·판독] | 이 논문에는 접촉망 전도도 자체의 값은 없다.
- [m] `liu2024_grain_level_chemomechanics_composite_cathode_degradation` | **단계 0·검증 설계:** 상 분류에 사용한 공간분포는 보정 자료로 표시하고 독립 검증에서 제외한다. Fig. 5c의 산소 공공과 Mn³⁺, Fig. 5e의 예측 비활성상과 실험 셀 손실도 다른 관측량으로 명시한다. | 카드 §3-5·4-3·6 / p.3·7–8, Fig. 5c,e | [인쇄에 근거한 제안] | 이 원칙은 옮길 수 있지만 문턱·분율의 절대값은 옮길 수 없다.

## n — 추가 원문 후보

- [n] Singh, A. et al. Microstructure-chemomechanics relations of polycrystalline cathodes in solid-state batteries. Extreme Mech. Lett. 69, 102164 (2024). | j·m: 다결정 양극에서 결정립 조직과 명시적 기계 열화의 연결. 카드 §11–12, ref. 43, p.16. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] Shanthraj, P., Liu, C., Akbarian, A., Svendsen, B. & Raabe, D. Multi-component chemo-mechanics based on transport relations for the chemical potential. Comput. Methods Appl. Mech. Eng. 365, 113029 (2020). | l·m: 화학퍼텐셜 독립장과 결합 수송의 수치 절차. 카드 §4-3·12, ref. 46, p.16. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] Athanasiou, C.E. et al. Rate-dependent deformation of amorphous sulfide glass electrolytes for solid-state batteries. Cell Rep. Phys. Sci. 3, 100845 (2022). | c·l: 비정질 황화물의 율 의존 변형과 등방 J2 입력의 차이. 카드 §3-1·12, ref. 75, p.16. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]

## 카드 문제

- **서지:** 후보 표는 `grain-level chemomechanics`, 본문 p.1은 `grain-level chemo-mechanics`. 후보에 없던 DOI `10.1038/s41467-024-52123-w` 확인. queue 서지는 본문과 일치한다. 가리킨 L125에서 가져온 **수치 오류**는 [F] 자료에 없다.
- **원문 내부 불일치 — 강성 상태명:** Fig. 3c의 파랑 `Fully lithiated` 막대 약 280·18 GPa(\(C_{11},C_{33}\))는 SI Table S1 **delithiated** 행 \(2.8\times10^{11},1.8\times10^{10}\) Pa에 대응. 주황은 반대. 표·범례·입력 파일을 구분해야 한다.
- **원문 내부 불일치 — 단위:** Fig. 3a 축 `cm⁻² s⁻¹`, SI Table S1 글 층 `m⁻² s⁻¹`는 확산계수 차원과 맞지 않는다. 식 (31)과 SI 계수를 쓰면 \(D(0.5)=e^{2.61}D_\mathrm{ref}\simeq13.6D_\mathrm{ref}\); 단위의 지수 부호만 고쳐도 그림과 규모가 다르다. 식 (16)의 \(h_0h_{\alpha\beta}\)도 표 글 층대로면 MPa²다. 카드 §11의 산술 참조.
- **원문 내부 불일치 — 수치 비교:** p.10의 입계 확산 5배 시 용량 +20% 대 Fig. 6h 마지막 점 약 0.68→0.93(차 약 0.25, 상대 약 +37%); p.8 큰 입자 총손실 요약 0.2–0.4 대 Fig. 5d의 12 µm·5 C 약 0.48. p.6의 10% 인장 시 공공 형성에너지 0.24 eV 대 SI Fig. S3 막대 약 0.21 eV. Fig. 4f의 산화물 충전 본문값 0.580 GPa 대 마커 약 0.56 GPa는 판독 폭과 함께 보존.
- **재현성:** 공개 태그와 승인 필요 연구 가지의 구분은 p.14–15에서 확인했다. 공개 소스가 첨부되지 않아 식별 가능한 파일·줄에 의한 “같음/닮음/없음” 최종 판정은 보류했다. 공개 태그를 연구 코드라고 인용하거나 공개 태그에 특정 식이 없다고 단정할 근거는 이번 호출에 없다.
- **n 후보 정리 [메인 세션 대조 2026-11-30]:** Papakyriakou 2021 (*J. Power Sources* 516, 230672) = 정본에 카드 있음 (`papakyriakou2021_mechanical_behavior_inorganic_li_solid_electrolytes_nanoindentation`) · Stallard 2022 (*J. Electrochem. Soc.* 169, 040511) = 정본에 카드 있음 (`stallard2022_nmc811_single_crystal_shear_strength_lithiation`) → 🔗 연결 · n 에서 뺌.
- **카드 판독 정정 [메인 세션 대조 2026-11-30]:** §12 · n 의 ref. 75 제목 끝이 잘렸다 — 원문 p.16 은 *Rate-dependent deformation of amorphous sulfide glass electrolytes **for solid-state batteries***. 카드 · 이 파일 둘 다 고침.
- **새 원문 내부 불일치 [메인 세션 대조 2026-11-30]:** p.3 이 상태 의존 기저면 확산을 ‘(Fig. 3c)’ 로 가리키나 Fig. 3c 는 강성 막대 · 확산은 Fig. 3a. 카드 §11 항목 7.
- **메인 세션 대조 [메인 세션 대조 2026-11-30]:** 본문 p.1–18 · SI p.1–10 렌더와 PDF 벡터 좌표 (Fig. 4a · 4f · 5d–f · 6h · 7c) 로 약 150 값 — 날짜 (접수 2024-02-09 · 승인 08-23 · 온라인 09-12) · 393 Wh kg⁻¹ · 7.8 % · Table S1 전부 · 12 % 문턱 · 1.06 → 0.24 eV · 378 → 580 MPa · 0.12 / 0.18 · 2 / 4 / 1.95 % · J2 2 GPa / 450 / 200 MPa · 0.09 → 0.03 · +20 / −8 % · 9 → 4 µm · 8.5 → 16 % · 22.1 → 16.6 % · 47 nm · 카드의 산술 (등방 E 150 / 29.4 / 1.00 GPa · \(D(0.5)=13.6D_\mathrm{ref}\) · 1 C 0.194 mA cm⁻²) · 그림 판독 (Fig. 3a · 3c · 3h–j · 4f · 5d–f · 6h · 7a–c · S2 · S3 · S4) · Code availability (커밋 a987e05f… · 가지) · 참고문헌 43 · 46 · 62 · 74 · 75 · 112 — 틀린 값 1 (ref. 75 제목). Fig. 5f 의 2 · 4 µm 와 1 C 두 점은 벡터 값이 표보다 약 0.01 높다 (판독 폭 경계 · 카드에 벡터 값 병기). 원문에 τ 식 없음 — τ 명명 고칠 곳 없음. DAMASK 저장소는 읽지도 돌리지도 않음 (코드 대조 보류 그대로).
- **🔗 [메인 세션 연결 2026-11-30]:** `stallard2022_nmc811_single_crystal_shear_strength_lithiation` (ref. 112 · SI [6]) · `papakyriakou2021_mechanical_behavior_inorganic_li_solid_electrolytes_nanoindentation` (ref. 74) · `kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review` (ref. 2) · `benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode` (한 방향 결합 3D FEM 짝) · 역링크 = `zhang2026_polymer_electrolyte_modeling_perspective` ([163] 한 줄).
