# batch 168 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-99)

대상: `lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model` · 3순위 DEM 카드 · 본문 PDF 15쪽, SI 25쪽·2쪽.  
서지: Dongkyu Lee, Yejin Shim, Eunhyuk Choi, KyungSu Kim, Ji-Sang Yu, Seung Ho Choi, Woosuk Cho, and Dong-Joo Yoo. *Alleviating kinetical delamination induced by localized cathode contact via electrochemo-mechanical modeling in all-solid-state batteries*. *Joule* 9 (2025) 102046. DOI `10.1016/j.joule.2025.102046`.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음. 분리층의 성형압이나 순수 LPSCl 전도도를 기공 곡선으로 쓰지 않는다.

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음. Fig. 6의 하중셀 신호는 스택을 체결해 둔 상태에서의 충방전 압력 변화다.

## c — 항복·경도·크리프와 환산

이 배치에 없음.

## d — 혼합 압밀 시 단단한 입자의 하중 몫·재밍

이 배치에 없음. 두 상의 중력 낙하 배치는 있으나 조밀 압축 중 CAM 하중 몫을 구하지 않았다.

## e — 큰 변형의 점접촉 파탄 범위·대안

이 배치에 없음.

## f — MPM 접촉·다물체·해상도·수치 오차

이 배치에 없음.

## g — 2D 결과를 3D로 옮길 때의 근거

- [g] `lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model` | 저자는 2D DEM이 입도비에 따른 **가압 전 배치**를 평가하는 목적에는 충분하다고 한정한다. 3D 단입자 FEM의 피복은 별도로 처방한 표면적 비이고 실험은 2D 둘레 비다. | 카드 §3-1·4-3·4-4; p.4·7–8, Fig. 3·4·S14 | [인쇄] | 정량 차원 전이식·2D/3D 쌍검증 없음. 가압 후에도 기하의 이점이 남으리라는 문장은 추정.

## h — DEM에서 FE·MPM으로 넘긴 선례와 시점

이 배치에 없음. DEM과 FEM을 모두 쓰지만 평형 입자 좌표나 접촉망을 FEM으로 넘겼다는 기록은 없다.

## i — 복합 양극의 압력별 기공

이 배치에 없음. 압력 조건과 초기/사이클 후 **피복**은 있지만 압력별 기공 **부피 분율**은 없다.

## j — 저자가 밝힌 한계 중 가압·탈압과 닿는 것

- [j] `lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model` | “Although the model simulates the electrode geometry before the pressurization process, the superior traits can be thought to be transferred well to geometries after pressurization.” 저자 스스로 가압 전까지만 모사했다고 명시. 실험의 500 MPa 성형·65 MPa 운전은 그 DEM의 하중 조건이 아니다. | 카드 §4-1·4-3·4-4; p.7·12, Fig. S14 | [인쇄] | 가압 후 순위 보존은 실험 단면과 정성적으로 맞지만 압밀·탈압 경로는 검증하지 않음.

## k — DEM 자체의 한계를 직접 말했는가

- [k] `lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model` · Dongkyu Lee et al., 2025, *Joule* 9, 102046 | **말 없음** — 단단한 구·점접촉·독립 접촉의 파탄 범위나 허용 겹침을 말하지 않는다. 직접 쓸 수 있는 한정문은 “The 2D model is thought to suffice the purpose of assessing the geometry of the electrodes depending on the ratio.” | 카드 §4-3·4-4; p.7, S1 Note 2 p.4 | [인쇄] | 2D 배치의 목적 제한을 고밀도 DEM 접촉법칙의 실패 근거로 바꾸지 않는다.

## l — 소성 형상 변화가 어려운 이유·우회·비용

- [l] `lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model` · Dongkyu Lee et al., 2025, *Joule* 9, 102046 | **이유에 관한 말 없음.** “The Discrete element method (DEM) model was fabricated using python, divided into two parts: random generation of particles with designated particle sizes and free fall of particles to equilibrium state.” 소성의 대체 법칙을 맞춘 것이 아니라 가압 자체를 생략했다. | 카드 §4-2–4-4·13; S1 Note 1 p.2–3, Note 2 p.4; 본문 p.7·13 | [인쇄] | CAM의 선형탄성 화학변형과 SE 압밀 소성은 다른 문제. 수치 계수·맞춘 수·입자 수·계산시간 [미확인].

## m — 바로 받아들일 통찰

- [m] `lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model` | **단계 7:** 면적 50%를 고정한 채 접촉 패치를 분산/국소 배치하는 대조를 둔다. 2C에서 두 군의 급수축 기준 도달은 1,480/1,211 s로 다르다. | 카드 §3-2·9; p.6, Fig. 3 | [인쇄] | 실제 계면 분리가 일어난 시간의 실측치가 아님.
- [m] `lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model` | **단계 0·7:** SEM과 비교할 때는 가상 단면에서도 입자마다 SE 접촉 길이/전체 둘레를 구해 분포·표본 수와 함께 보고한다. 실제 SEM 총 1,164개, 초기 94.8/83.1%, 2C 100사이클 후 78.8/57.2%(Fig. 4F는 57.3%). | 카드 §3-1·6·9; p.7–9, Fig. 4, S1 p.19 Fig. S18 | [인쇄] | 3D 면적 비나 기공률로 치환하지 않고 동일 입자 전후 추적으로도 보지 않음.
- [m] `lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model` | **흐름 밖: 계면 열화 판정.** 전체 기공만 세지 말고 CAM 외곽을 따라 생긴 틈과 SE 영역 기공을 분리한다. 작은 SE 전극에도 기공은 생기지만 CAM 접촉은 더 많이 남았다. | 카드 §3-4·6·9; p.7–8, Fig. 4A–D, Fig. S15–S16 | [인쇄] | 저자가 제안한 응력 전달 경로는 정성 해석이지 직접 측정한 힘 사슬이 아님.
- [m] `lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model` | **흐름 밖: 입도와 수송.** 순수 SE 전도도와 복합전극 율속을 짝지어 본다. 1.4/4.9 µm LPSCl은 1.0/2.5 mS cm⁻¹인데, 전극의 60°C·7C 용량은 반대로 193.1/80.8 mAh g⁻¹이다. | 카드 §3-1·3-5·9; p.7·10, Fig. 5C·S21 | [인쇄] | 복합 유효전도도를 잰 것 아님. 피복·공간 분포·굴곡의 효과는 실험에서 함께 바뀜.

## n — 원문을 더 볼 논문 에이전트 후보

- [n] Shi, T., Zhang, Y.-Q., Tu, Q., Wang, Y., Scott, M.C., and Ceder, G. (2020). Characterization of mechanical degradation in an all-solid-state battery cathode. J. Mater. Chem. A 8, 17399–17404. https://doi.org/10.1039/D0TA06985J. | m: 양극의 입자 파괴·계면 손실을 어떤 관측량으로 분리하는지 확인. 카드 §3-4·12, ref. 21. | 정본 카드 아직 없음 — 후보 표 N-101 로 작업 중 (작업 트리에 `shi2020_assb_cathode_contact_loss_fib_sem_tomography` · 커밋 전) → 커밋되면 🔗 연결 · n 에서 뺌 [메인 세션 대조 2026-11-30]
- [n] Naik, K.G., Jangid, M.K., Vishnugopi, B.S., Dasgupta, N.P., and Mukherjee, P.P. (2025). Interrogating the Role of Stack Pressure in Transport-Reaction Interaction in the Solid-State Battery Cathode. Adv. Energy Mater. 15, 2403360. https://doi.org/10.1002/aenm.202403360. | m·j: 입도·스택압·수송 반응을 분리할 대조 조건 확인. 카드 §3-5·12, ref. 50. | 정본 카드 없음 (papers/ 목록 · DOI · 제목 grep — 인용 카드만 있음) [메인 세션 대조 2026-11-30]

## 카드 문제

- **가리킨 카드:** 제공된 `lee2026_unveiling_ptfe_dry_electrode_digital_twin` L466의 논문 식별과 `lei2026_se_particle_size_effects_review` L129·L279의 2차 수치는 원문 본문과 일치한다. 57.2%를 2차 인용 오류로 정정하지 않는다. 후보 표 제목 누락을 보완했고 queue 문서정보 제목 `JOUL102046_grabs 1..1`은 채택하지 않았다. 동일 저자·동년 중복은 **정본 확인 못 함 (API)**.
- **원문 내부 불일치 — 피복:** p.8 본문 저피복 후기 57.2% 대 Fig. 4F 57.3%. [카드 산술] 초기 83.1%에서 각각 25.9/25.8%p 감소. Fig. 4G는 25.9를 표시한다.
- **원문 내부 불일치 — 기하·표기:** p.6의 75/25% 서술과 달리 Fig. S5–S10의 균일 조건은 78/22%. D50 인쇄값으로 구한 5.0/1.4=3.57, 5.0/4.9=1.02와 저자 λ=3.54/1.01은 반올림 수준 차이 [카드 산술]; 원 입도를 역추정하지 않는다. Fig. S1 마지막 고니켈 기호 약 −6.5%와 본문의 4.3 V 수축 6.9%는 동일 종단 조건인지 불명확하다.
- **원문 내부 불일치 — 시간:** Fig. 2C의 비율을 단순 \((t_{\rm end}-t_{\rm on})/t_{\rm end}\)로 해석하면 100% 피복의 종료가 [카드 산술] 6,063/0.78≈7,773 s, 1,491/0.79≈1,887 s가 된다. Fig. 2D의 CV 끝 앞 표시 8,180/1,950 s보다 이르다. 실제 CV 종료시간·분모를 확정할 수 없어 인쇄된 개시·막대값을 따로 유지했다.
- **원문 내부 불일치 — 방법:** S1 Note 2의 위치 갱신식은 제공 글 층에서 \(r+r\Delta t\)로 차원이 맞지 않는다. Note 1은 SOL 설명에 SOC 식 표기, 초기농도 표 참조가 있지만 받은 SI에는 해당 표가 없다. p.12의 배합 문장은 LPSCl과 SE를 중복 기재한다. S2 보고 양식과 달리 실제 저압 셀에는 Li foil을 썼다. Fig. S19d는 50번째까지이므로 저피복 1C의 100번째 성능은 본문·Fig. 5B를 근거로 한다.
- **n 후보 정리 [메인 세션 대조 2026-11-30]:** 정본에 카드 있음 → 🔗 연결 · n 에서 뺌 — Lee 2024 *Nat. Commun.* 15, 4763 (ref. 31 · `lee2024_shear_force_dry_process_cathode_coverage`) · Shi 2020 *Adv. Energy Mater.* 10, 1902881 (ref. 45 · `shi2019_high_am_loading_particle_size_assb` — 슬러그 연도 2019 = 온라인 판) · Koerver 2018 *Energy Environ. Sci.* 11, 2142 (ref. 29 · `koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb`).
- **카드 판독 정정 [메인 세션 대조 2026-11-30]:** 카드 §3-4 Fig. 4F (저피복 후기) 히스토그램 판독 40–50 % 약 56 → **약 59**, 80–90 % 약 26 → **약 23** (크롭 화소 판독 · 열 막대 합 ≈359 = 인쇄 Count 360). 카드 본문 같은 줄을 고쳤다.
