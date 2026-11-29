# batch 169 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-100)

대상: `lin2024_solid_electrolyte_pore_arrangement_filament_failure` · 3순위 DEM **외부 실험·수송 대조** 카드.  
서지: Lin Lin, Abhinand Ayyaswamy, Yanjie Zheng, Austin Fan, Bairav S. Vishnugopi, Partha P. Mukherjee, and Kelsey B. Hatzell. *Nonintuitive Role of Solid Electrolyte Porosity on Failure*. **ACS Energy Lett. 2024, 9, 2387–2393**. DOI `10.1021/acsenergylett.4c00744` [인쇄 p.1].

## a — 순수 SE의 압력별 기공

- [a] lin2024_solid_electrolyte_pore_arrangement_filament_failure | 순수 LPSCl, 성형압 100/300/500 MPa에서 XCT 기공률 regular(3–5 µm) **17.9/15.4/13.9%**, fine(약 1 µm) **9.5/7.6/6.1%**. 같은 순서 밀도법 regular **17±2/15±2/11±2%**, fine **11±2/10±2/4.9±1.5%**. | 카드 §3-1·4-1; p.2, SI p.1 Table S1·p.6 | [인쇄] | 냉간 일축 3 min 성형 후 별개 펠릿 끝점이다. XCT는 분할 체적, 밀도법은 질량·기하 치수. 사용 진밀도와 치수 측정 하중 미기재; 하중 중 연속 압밀곡선 아님.

## b — 탈압 시 되돌아옴

이 배치에 없음.

## c — 항복·경도·크리프와 환산

이 배치에 없음.

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음.

## e — 큰 변형에서 점접촉이 깨지는 범위·대안

이 배치에 없음.

## f — MPM 접촉·다물체·강체·해상도 규칙

이 배치에 없음.

## g — 2D 결과의 3D 전이

이 배치에 없음. 단층 투영에서 3D를 재구성했지만, 2D 계산 결과를 3D로 옮기는 검증은 아니다.

## h — DEM에서 FE·MPM으로 구조 전달

이 배치에 없음. 수송 해석 입력은 DEM 출력이 아니라 측정 XCT다.

## i — 복합 양극의 압력별 기공

이 배치에 없음.

## j — 가압·탈압 계산의 대조와 닿는 한계

- [j] lin2024_solid_electrolyte_pore_arrangement_filament_failure | 저자 한계: **0.92 µm**보다 작은 기공 미검출, 회색 복셀의 상 판정 모호. fine의 **약 400 µm** 부근 큰 z 편차는 시편 기울어짐에 따른 인공물 가능성. | 카드 §3-2·3-3·11; p.2–3, Fig. 3(a), SI p.6 | [인쇄] | 성형 후 보이는 기공률을 압력 유지 중 총기공률, 모서리 봉우리를 실제 재료 결함으로 곧장 판정할 수 없다.

## k — DEM의 한계를 직접 인용할 수 있는가

이 배치에 없음. Lin et al. (2024, *ACS Energy Letters*)은 압밀 DEM을 쓰지 않으며 점접촉·허용 겹침의 한계를 말하지 않는다. ref. (10)의 제목만으로 한계값을 대입하지 않는다.

## l — 소성변형 계산의 난점·우회·비용

이 배치에 없음. Lin et al. (2024, *ACS Energy Letters*)은 재배열·변형이 치밀화를 도울 수 있다고 서술하지만(p.2), 소성 입자 계산법을 개발하거나 보정·비용을 비교하지 않았다.

## m — 바로 받아들일 통찰

- [m] lin2024_solid_electrolyte_pore_arrangement_filament_failure | **단계 0·4**: XCT와 질량·치수 기공률을 별도 열로 등록. 300 MPa fine에서 **7.6% vs 10±2%**이므로 방법을 생략하면 같은 시편군의 비교 결론도 달라진다. | 카드 §3-1·8; Table S1, p.2 | [인쇄] | 랩 진밀도를 소급 적용하거나 모델 맞춤 목표로 쓰지 않는다.
- [m] lin2024_solid_electrolyte_pore_arrangement_filament_failure | **단계 0·7**: 큰 창의 평균과 작은 블록의 분포를 함께 저장. **460 µm** 변 전체를 **115 µm** 변 블록으로 나누면 fine·100 MPa 전체 기공 **9.5%**와 끝 블록 **약 25%**가 공존한다. 좌표·가장자리 포함 여부도 저장한다. | 카드 §3-2–3-4·6; Table S1, Fig. 3(a), Fig. 4(a,e), Fig. S4 | [인쇄] 크기·평균, [판독] Fig. 4(e) 끝점(10%p 눈금, 약 ±1%p) | 창 대표성 검사는 MPM 격자 수렴이 아님. 기울기 민감도 필요.
- [m] lin2024_solid_electrolyte_pore_arrangement_filament_failure | **단계 7 / 흐름 밖: 수송·열화**: 공극 연결망과 이온 전도상을 구분해 고체상 \(\tau\)와 계면 전류 상위 꼬리를 따로 보고. \(D_{\rm SE}=1,D_{\rm pore}=0\); fine·100 MPa에서 \(J_{\rm app}=1\)에 국소 \(J_{\rm int}=2.4\) mA/cm². | 카드 §3-4·3-5·4-2; p.5, Fig. 5(d), SI 식 (2)–(9), Fig. S8 | [인쇄] | 초기 접촉 93.06%인 계산이다. 전류 지도는 필라멘트 영상이나 측정 CCD가 아니다.
- [m] lin2024_solid_electrolyte_pore_arrangement_filament_failure | **흐름 밖: 실험 대조**: 고정 **2 mAh/cm²**, 스택 **15 MPa**, 조건당 세 셀이라는 절차와 단락 종류를 함께 보관한다. fine·500 MPa 대표 **1.2 mA/cm² soft-short**를 Fig. 2의 반복 통계로 복사하지 않는다. | 카드 §3-1·3-6·4-1; SI p.7, Fig. S5(f), Fig. 2 | [인쇄] | CCD를 고유 강도나 일반 출력 한계로 전이하지 않는다.

## n — 추가로 원문을 확인할 후보

- [n] Garner, S.; Strong, J.; Zavaliangos, A. Study of the die compaction of powders to high relative densities using the discrete element method. *Powder technology* 2018, 330, 357–370. | e·k·l: 조밀 압밀 DEM의 적용 범위와 접촉 보정 확인; 카드 §4-3·12, ref. (10) | 정본 카드 없음 (papers/ 목록 · 제목 grep) [메인 세션 대조 2026-11-30]
- [n] Kodama, M.; Ohashi, A.; Hirai, S. In situ X-ray computational tomography measurement of single particle behavior of sulfide solid electrolyte under high-pressure compression. *Journal of Power Sources Advances* 2020, 4, No. 100019. | a·j·m: 황화물 하중 중 입자 관측과 Lin 성형 후 영상의 조건 차이; 카드 §12, ref. (11) | 정본 카드 없음 — 정본 `kodama2020_high_pressure_insitu_xct_sulfide_se_voxel_simulation` 은 같은 그룹의 다른 논문 (J. Power Sources 462, 228160) [메인 세션 대조 2026-11-30]
- [n] Diallo, M. S.; Shi, T.; Zhang, Y.; Peng, X.; Shozib, I.; Wang, Y.; Miara, L. J.; Scott, M. C.; Tu, Q. H.; Ceder, G. Effect of solid-electrolyte pellet density on failure of solid-state batteries. *Nat. Commun.* 2024, 15, 858. | a·m: 밀도 문턱·연결 공극과 단락의 원 실험; 카드 §11–12, p.2–3 ref. (16) | 정본 카드 없음 (papers/ 목록 · 제목 grep — 인용 카드만 있음) [메인 세션 대조 2026-11-30]
- [n] Singh, D. K.; Henss, A.; Mogwitz, B.; Gautam, A.; Horn, J.; Krauskopf, T.; Burkhardt, S.; Sann, J.; Richter, F. H.; Janek, J. Li6PS5Cl microstructure and influence on dendrite growth in solid-state batteries with lithium metal anode. *Cell Reports Physical Science* 2022, 3, 101043. | a·m: 같은 조성의 기공·밀도 기준과 덴드라이트 근거; 카드 §12, p.2 ref. (24) | 정본 카드 없음 (papers/ 목록 · 제목 grep — 인용 카드만 있음) [메인 세션 대조 2026-11-30]
- [n] Fuchs, T.; Haslam, C. G.; Richter, F. H.; Sakamoto, J.; Janek, J. Evaluating the use of critical current density tests of symmetric lithium transference cells with solid electrolytes. *Adv. Energy Mater.* 2023, 13, No. 2302383. | m: 대칭셀 CCD 절차·실패 판정의 한계; 카드 §3-1·10·12, ref. (27) | 정본 카드 없음 — 정본 `fuchs2023_cu_llzo_anode_free_li_growth_modes` 는 같은 해 다른 논문 (Adv. Energy Mater. 13, 2203174) [메인 세션 대조 2026-11-30]

## 카드 문제

- **서지·이웃 카드**: queue 문서정보 제목 `nz4c00744 1..7`·저자 공란은 원문 서지가 아니다. 첫 쪽으로 정정했다. 후보 표의 Thompson L225 축약 서지와 충돌 없음; Lei L279·L244의 경유 인용에는 대조할 수치가 제공되지 않았다. 남의 카드 수정 없음. 중복·동일 저자/연도·현재 카드 존재 여부는 **정본 확인 못 함 (API)**.
- **원문 내부 불일치 — 계산 재현**: SI p.7의 확산 양단 \(C=0\)이면 [카드 산술] \(\Delta C=0-0=0\); SI 식 (4)의 \(1/L_z\)에는 \(\Delta C=1\)이 필요하다. SI 식 (3)의 적분면/유량과 식 (4)의 유속밀도, SI p.9 측면 `X = Ly` 표기도 주의. 실제 코드 경계값은 단정하지 않았다.
- **원문 내부 불일치 — 지시·장비·축**: p.3 창 통계 `S3` → 실제 **Fig. S4**; p.5 fine·100 `5(e)` → 실제 **Fig. 5(d)**. 본문 synchrotron 총칭과 달리 SI p.6의 fine는 Versa 520. 압축축은 z인데 p.3에 xy를 압축방향처럼 쓴 구절이 있다.
- **원문 내부 불일치 — 결론의 수치 범위**: p.3의 고압 CCD `exceeds 1`과 regular·300의 **약 1.00** [판독 Fig. 2]·**1.0** [인쇄 Fig. S5(b)] 구분. SI p.7의 단락까지 증류(전류 증분) 절차와 달리 Fig. S5에는 개시 후 계단도 보인다. p.5의 fine·100 굴곡도 초과 주장은 일부 면내 극값·국소 변동으로 한정; p.3의 평균은 **fine 1.05–1.13, regular 1.17–1.30** [인쇄]. fine가 두께 방향으로 균일하다는 서술에는 Table S1의 **fine·100 SD 2.81%p** 및 Fig. 3(a) 가장자리 예외를 함께 인용해야 한다.
- **원문 내부 대조 — 기공 정의**: Table S1의 XCT − 밀도법 중심은 regular·500 **13.9−11=+2.9%p**, fine·300 **7.6−10=−2.4%p** [카드 산술]. 두 측정법은 대체 불가하며, Fig. 1의 개수 정규화 빈도는 절대 공극 개수밀도가 아니다.
