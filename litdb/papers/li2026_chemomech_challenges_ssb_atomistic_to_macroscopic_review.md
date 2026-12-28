<!-- digest 표준 양식 (리뷰 카드 · paper-level STANDALONE).  깊이 기준 = papers/hong2026_anode_free_ssb_interfacial_engineering_review.md (리뷰 카드 본보기) ·
     형식 이웃 = papers/li2026_electrochemomechanical_coupling_asslmb_review.md (같은 해 · 같은 주제의 다른 리뷰).
     2026-12-18 첫 카드 (169 줄 · e4e870a7) → 2026-12-18 보강 (내부 검수: 얕음 · 그림 2 장만 원해상도 · eq_19 조각 · txt_p34 끝 줄 잘림).
       보강에서 바꾼 것: 그림 11 장 + Table 1 전부 원해상도로 다시 봤다 (Fig. 9(d)(g)(h) · Fig. 10(c)(h)(i) 는 패널 확대) · 판독값 [판독] 표지 재확인 ·
       eq_19 다시 자름 · 문장 크롭 8 장 다시 자름 (고정 창 → 문장 단위) + 10 장 새로 · 절별 상세 (§4) · Q&A (§16) · 기전 종합 · 용어 · 산술 원장 · 참고문헌 지도 더함 ·
       첫 카드의 오류 1 건 고침: Fig. 10 Shi 공극 패널 이름표 '미사이클 · 첫 충전 · 50 사이클' → 그림 글자대로 '사이클 전 · 10 사이클 뒤 · 50 사이클 뒤'.
     원문 = 본문 36 쪽 + 참고문헌 176 편 (p.37–42) · PDF 42 쪽 · sha256 0345eace…54acdea · SI 없음 · SI 언급도 없음 (본문 · 캡션 · 끝 문단 grep 'Supplementary' · 'ESI' · 'SI').
     쪽 표기 = PDF 쪽 (p.1 … p.42).
     크롭 50 장 = 그림 11 · 표 1 (손 크롭) · 식 20 · 문장 18 (전부 손 크롭 · 글자층 좌표로 첫 줄–끝 줄 · 단 폭 전체).  모든 문장 크롭을 열어 첫 줄 · 끝 줄이 잘리지 않았음을 확인했다
       (같은 줄에 앞뒤 문장 조각이 함께 찍히는 것은 줄 단위로 자르기 때문 — 잘림 아님).
     본 그림: Fig. 1–11 · Table 1 · 식 20 장 · 문장 18 장 전부 원해상도로 봤다.  안 본 것 = 없음.
     값 표지: [인쇄] = 리뷰 본문 · 식 · 캡션 · 표 글자 (⚠ 리뷰가 옮긴 것 — 원 논문 미대조) · [판독] = 그림에서 눈으로 읽은 값 (판독 방법 병기) ·
       [카드 산술] = 이 카드가 인쇄 · 판독값으로 한 계산 (§13) · [우리 대조] = 참고문헌 목록 · 정본 litdb 카드와 맞춰 본 결과 · [추정] · [미확인].
     DFT / DEM 나눠 쓰기 (1저자 12-18 요청 *"dft, dem 잘 분류해서 써줭"*): 주 갈래 = DEM 쪽 (접촉 · 적층압 · 복합양극 = 입자 접촉망) → §7-1 · §15 DEM 줄.
       DFT 쪽은 계면 안정성 2 차 인용 (§3.1.1) 뿐 → §7-2 · §15 DFT 줄 · 두 쪽 문장을 한 문단에 섞지 않았다.
     우리 값은 정독 지시서 · COMMON.md 의 고정값만 (판정 대상 아님) · citation_hazards.json 에 이 값들 걸린 것 없음 · DEM 03 W · ΔW · σ̄ · Li₂S 도핑 값 안 씀. -->
# 고체전지의 **화학-기계 결합** 리뷰 — 응력의 출처 (삽입 변형 · 상변태 · 석출/박리 · 적층압) → 기계 지표 (식 20 개) → 다중 규모 파괴 전파 (접촉 손실 · 수축 저항 · 필라멘트 · 벌크 파괴) → 평가 지표 → 완화 (복합양극 = 입자 접촉망 · 압력 = 시공간 경계조건) · 자체 계산 0 · 새 데이터 0 — H. Li · S. Wang · Y. Tang · S.-H. Bo · Y. Wu (*Mater. Chem. Front.* 2026 · Review)

> slug `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` · DOI `10.1039/d6qm00813e` · type `review (화학-기계 결합 · contact 손실 · constriction 저항 · 적층압 = 시공간 경계조건 · 복합양극 = granular contact network · percolation · tortuosity · porosity 변화 · cohesive / adhesive 파괴 · morphology — 자체 계산 · 모델 0 · 계면 반응 쪽은 2 차 인용만)` · PDF `5. Chemo-mechanical challenges in solid-state batteries.pdf` (inbox · 본문만 · 42 쪽 · sha256 `0345eace…54acdea`) · digested 2026-12-18 · 보강 2026-12-18 · status ✅
> elements: Li, S, P, Cl, O, Si, Ni, Mn, Co (리뷰 전반 · 특정 조성 계산 없음)
> methods: — (리뷰 · 자체 계산 · 측정 없음)
>
> **저자 · 소속**: Huamei Li (a,b) · Shenhao Wang (c) · Yuyao Tang (a) · Shou-Hang Bo (a,d) · **Yifan Wu\*** (a · Global Institute of Future Technology / Future Battery Research Center, Shanghai Jiao Tong Univ.) — 교신 = Wu.
> **서지**: *Mater. Chem. Front.* 2026 · Review · 접수 2026-08-31 · 채택 2026-11-16 · 온라인 2026-12-08 (advance article — 권 · 쪽 [미확인]) · 자금 NSFC (22393902 · 22602174 등) · 상하이 방사광 BL16U2 / BL18B 사용 감사 · 데이터 '새 데이터 없음' [인쇄 p.37].
> **이 절에서의 자리**: 화학-기계 리뷰 무리 (`kalnaus2023` · `li2026_electrochemomechanical_coupling_asslmb_review` · `kang2026_intertwined…`) 의 넷째.  이 리뷰만의 것은 **임피던스 출처 8 줄 표 (Table 1 — contact 와 constriction 을 나눈다)** · **평가 지표 · 보고 항목 목록 (§3.4)** · **'압력 = 시공간 경계조건' 과 '복합양극 = 입자 집합체' 문장 (§4.3)** 이다.  자체 데이터 0.
> **정본 litdb 이웃 (이 리뷰가 인용하고 카드가 이미 있는 것 — 링크만 · 전체 지도는 §14)**: [`shi2020_…`](shi2020_assb_cathode_contact_loss_fib_sem_tomography.md) (= ref 132) · [`minnmann2021_…`](minnmann2021_jes_charge_transport_bottlenecks.md) (= 158) · [`strauss2018_…`](strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation.md) (= 175) · [`koerver2018_…`](koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb.md) (= 36) · [`kasemchainan2019_…`](kasemchainan2019_critical_stripping_current_dendrite_on_plating.md) (= 64) · [`porz2017_…`](porz2017_li_metal_penetration_inorganic_se.md) (= 94) · [`doux2020_…`](doux2020_stack_pressure_assb.md) (= 85) · [`kalnaus2023_…`](kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review.md) (= 2) · [`banerjee2020_…`](banerjee2020_interfaces_interphases_assb_review.md) (= 59) · DFT 쪽: [`richards2016_…`](richards2016_interface_stability_pseudobinary.md) (= 60) · [`zhu2015_…`](zhu2015_esw_grand_potential_origin.md) (= 107) · [`xiao2020_…`](xiao2020_interface_stability_ssb_review.md) (= 108) · [`xiao2019_…`](xiao2019_cathode_coating_screening.md) (= 111).
> **본 그림 (2026-12-18 보강)**: 그림 11 장 · Table 1 · 식 20 장 · 문장 18 장 = 크롭 50 장 전부 원해상도로 봤다 · 패널 확대 = Fig. 6 · 9(a)(d)(f)(g)(h) · 10(c)(e)–(l).  안 본 것 = 없음.

---

## 0. 이 digest 를 읽는 법
- **이 리뷰는 서술 리뷰다** — 새 실험 · 계산 · 데이터 0 (저자 명시 [인쇄 p.37 · 크롭 `txt_p37_no_primary_data`]).  본문 숫자는 Si ~300 % 하나뿐이고, 나머지 숫자는 그림 속 남의 데이터다 → 그림 숫자는 전부 **[판독]** 이고 원 논문 값이 아니라 '리뷰가 옮겨 실은 그림에서 읽은 값' 이다.  인용할 때는 원 논문으로 간다.
- **DFT / DEM 을 나눠 읽는다**: DEM 쪽 (입자 접촉망 · 적층압 · 공칭/국부 압력 · Table 1 의 접촉 · 수축 · 단절 저항) = §3 · §4 · §7-1 · §15 DEM.  DFT 쪽 (계면 반응 열역학) = §4.6 · §7-2 · §15 DFT — 값 · 방법 없는 2 차 인용이다.
- **이 리뷰를 출처로 식 · 그림을 옮기지 않는다** — 식 인용 세 곳 (식 9 · 11 · 13) 과 Fig. 10 캡션 · 인용 번호가 어긋난다 (§10 ①–④).
- 절 순서 = 원문 순서 (§4 = 절별 상세).  우리 계획 이름 (단계 0–7 · D0 · M0 · U0–U6 · R1–R7) 은 §8.  예상 질문은 §16.

## 0-1. ★ 고른 의도 대조
- **후보 표 (S8_candidates.md) 에 이 논문 행이 없다** (검색: 제목 · DOI · 'chemo-mechanical challenges' — 0 건).  1저자가 12-18 에 직접 올린 다섯 편 가운데 다섯째 (N-169) 다.
- 그래서 대조할 '왜' 칸은 1저자 요청 문장 하나다: *"dft, dem 잘 분류해서 써줭"*.

| 요청의 뜻 | 판정 | 원문 위치 | 이 카드의 자리 |
|---|---|---|---|
| DEM 쪽 내용을 DEM 비교 문서로 | **채움** | p.10–11 (§2.1.4 · Fig. 5) · p.24 (Table 1) · p.28 (Fig. 10(h)) · p.31–32 (§3.4) · p.34 (§4.3) | §7-1 · §15 DEM · `comparison_vs_ours_DEM.md` 덧붙임 줄 |
| DFT 쪽 내용을 DFT 비교 문서로 | **채움 (적다 — 값 0)** | p.18–19 (§3.1.1 · 식 17) | §7-2 · §15 DFT · `comparison_vs_ours.md` 덧붙임 한 줄 |
| 섞지 않기 | **채움** | — | 카드 갈래 = DEM (`type` 줄 · `chemomech` 무리) · DFT 쪽은 '2 차 인용' 표지로만 · §7 · §15 를 둘로 나눔 |

## 1. 한 줄 요약
고체전지에서 삽입 변형 · 상변태 · 계면 반응 · Li 석출/박리 · 적층압이 만든 응력이 계면 박리 · 실접촉 면적 손실 · 전류 재분배 · 셀 임피던스 증가로 이어지고 그 손상이 다시 반응 · 수송을 바꾸는 **되먹임 고리**를 원자 → 입자 → 전극 → 셀 규모로 정리하고, 단일 기계 지표로 안정성을 예측할 수 없는 까닭과 압력 · 전류를 '조건에 따른 설계 변수' 로 다루자는 제안을 하는 리뷰.

## 2. 메타 / 동기 / 질문
| 저자 | 저널/년 | DOI | 소재 (SE/CAM) | 연구유형 |
|---|---|---|---|---|
| H. Li, S. Wang, Y. Tang, S.-H. Bo, **Y. Wu\*** (SJTU) | Mater. Chem. Front. 2026 (advance · 권 · 쪽 [미확인]) | 10.1039/d6qm00813e | 황화물 · 산화물 · 할라이드 SE 일반 + 층상 NMC · Si · Li 금속 | 리뷰 (42 쪽 · 참고문헌 176 · 그림 11 · 표 1 · 식 20) |

- **동기** [인쇄 p.2–3]: 고체전지에서는 이온 수송 · 전하 전달이 **기계적으로 유지되는 고체-고체 접촉**에 달려 있어 액체 전지보다 기계의 역할이 직접적이다.  저자들이 내건 질문은 '전기화학 반응과 기계 손상이 결합하는가' 가 아니라 *"how this coupling propagates across length scales"* 이다 (p.2).
- **정의 두 개를 처음에 박는다** [인쇄 p.2–3]: **적층압 (stack pressure)** = 사이클 동안 셀 부품 사이 기계적 접촉을 유지하려고 밖에서 거는 압축 압력 · **접촉 손실 (contact loss)** = 공극 · 박리 · 균열 · 입자 분리 · 계면 층분리로 실제 고체-고체 접촉 면적이 줄어드는 것.  (p.7 에서 **interface** = 두 부품의 기하 경계 · **interphase** = 반응 · 상호확산으로 그 근처에 생긴 바뀐 영역 을 또 나눈다.)
- **주장의 틀** [인쇄 p.2–3]: 화학-기계 결합은 열화 기전만이 아니라 **양방향 되먹임** — 막는 것만이 아니라 *"deliberately regulating the interactions"* (조절) 로 접촉 유지 · 회복 · 균일 반응에 쓸 수 있다.
- **끝 질문 셋** [인쇄 p.36]: ① 화학 · 기계 사건의 인과 순서 ② Li 침투를 좌우하는 기계 성질은 무엇인가 ③ 기계적 수용 (accommodation) 이 언제 이득인가.
- **끝 문단**: 그림 · 본문 틀 제안에 ChatGPT 를 썼고 그림은 손으로 다시 그렸다고 밝혔다 [인쇄 p.37 · 크롭 `txt_p37_ai_use_acknowledgement`].

## 3. 핵심 수치 ★ (이 리뷰에 인쇄된 것 + 그림 판독)
### 3a. 본문 인쇄 수치
| 값 | 내용 | 쪽 | 표지 |
|---|---|---|---|
| ~300 % | Si 리튬화 부피 팽창 (*"approaching approximately 300% at high lithium contents"*) · ref 56 McDowell 2013 | p.6 | [인쇄] |
| 식 20 개 | §2–3 의 정의식 (표는 §5) | p.3–21 | [인쇄] |
| 참고문헌 176 · 그림 11 · 표 1 | — | p.37–42 | [인쇄] |

- **적층압 MPa · 임계전류밀도 · 탄성률 · 파괴인성 숫자는 본문에 하나도 없다** (grep 'MPa' · 'GPa' · 'mA cm' — 본문 0 건).  '압력은 최대화가 아니라 최적화' [인쇄 p.10 · 크롭 `txt_p10_pressure_optimized_not_maximized`] · *"beneficial only within an optimized window"* (p.34 · refs 85 · 168) 처럼 **창은 말하지만 창의 값은 주지 않는다**.

### 3b. Table 1 전사 (p.24 · 글 층 + 손 크롭 이미지로 칸 배치 확인) — "Sources of impedance growth and their feedback to accelerated failure in SSBs"
| 임피던스 출처 | 물리적 기원 | 분극 결과 | 가속되는 실패 경로 |
|---|---|---|---|
| Interphase resistance | 양극/SE · Li/SE 분해 생성물 | 국부 과전압 증가 | 계면상 성장 · 임피던스 상승 가속 |
| Contact resistance | 박리 · 공극 · 젖음 불량 | 남은 접촉으로 전류 몰림 | 국부 반응 · 국부 Li 석출 |
| **Constriction resistance** | **실접촉 면적 감소** | 국부 전류 증폭 | 열점 · 응력 집중 |
| Transport resistance | 굴곡진 이온 경로 · 입자 고립 | 율속 성능 저하 | 양극 활용 부족 · SOC 불균일 |
| Grain-boundary resistance | 입계 열화 · 입계 균열 | 이온 흐름 불균일 | 균열 · Li 침투 우선 경로 |
| Charge-transfer resistance | 느린 계면 반응 속도 | 전압 이력 확대 | 반응 구동력 증가 |
| **Composite cathode disconnection** | **바인더 크리프 · 입자 재배열 · SE 파괴** | **활물질 고립** | 용량 감소 · 연결된 영역 과부하 |
| Li/SSE void resistance | 박리로 생긴 공극 | 석출 전류 집중 | 필라멘트 발생 · 균열 열림 |

- 본문 해설 [인쇄 p.24–25]: **contact 저항 = 물리적 접촉 자체의 손실 · constriction 저항 = 좁아진 접촉을 전류가 지나며 생기는 좁힘 효과** (*"related to, but distinct from"*).  초기에는 계면상 저항, 국부 손상 → 불균일 반응 전환기에는 접촉 · 수축 저항, 나중에는 수송 저항이 주가 될 수 있다 (*"should not be assigned to a single mechanism"*).

### 3c. 그림 판독값 모음 ([판독] · 판독 방법 병기 · 전부 리뷰가 다시 실은 남의 그림 — 원 논문 미대조)
| 그림 · 패널 | 값 | 판독 방법 | 원 출처 (캡션 번호 → 참고문헌) |
|---|---|---|---|
| Fig. 9(a) | 박리 중 공극 성장 프레임 시각 0 · 14 · 23.6 · 24.4 s | 패널 안 시각 글자 | ref 120 Gao 2025 *Sci. Adv.* |
| Fig. 9(d) | 균열 성장 단계 0.2 / 0.4 / 0.6 / 0.8 / 1.0 mAh cm⁻² | 패널 안 글자 · 확대 | ref 18 Ning 2021 *Nat. Mater.* |
| Fig. 9(f) | i_l / i_app 색 막대 1–3 (공극 가장자리에서 국부 전류가 공칭의 최대 ~3 배) | 색 막대 눈금 | ref 119 Lewis 2023 (모사) |
| **Fig. 9(g)** | **집전체에서 본 Li 접촉 면적 44 % / 71 % / 97 % / 98 % at 2 / 5 / 10 / 20 MPa** | 패널 안 인쇄 숫자 · 저해상 확대 (숫자 크기 ~6 px) | ref 124 Park 2025 *ACS Energy Lett.* |
| Fig. 9(h) | 2 / 5 / 10 / 20 MPa 필라멘트 렌더링 — 10 MPa 에서 가장 촘촘 · 20 MPa 에서 성김 | 렌더링 밀도 눈 비교 (정성) | ref 124 (캡션은 '묻힌 덴드라이트 방사광 단층' 으로만 설명) |
| Fig. 10(c) | 양이온 혼합 암염층 두께 ~13 nm 대 ~2 nm | 패널 안 글자 | 캡션 ref 128 |
| **Fig. 10(h)** (캡션 (g)) | **공극 2.87 / 3.23 / 9.50 vol % · 사이클 전 / 10 사이클 뒤 / 50 사이클 뒤 · 재구성 부피 57×33×29 · 66×41×31 · 64×38×36 µm³** | 패널 안 글자 · 확대 | 그림 = Shi 2020 (= ref 132) — 캡션은 131 Nie 2018 로 인용 (§10 ③) · [우리 대조] `shi2020_…` 카드 값과 같음 |
| Fig. 10(i) (캡션 (h)) | 변위 진폭 최대 ~0.8 µm · 광학 흐름 진폭 분포 봉우리 ~1 µm/h · 빠른 입자 ~8 µm/h · 시각 22–29 min | 축 눈금 · 확대 | 캡션 ref 132 → 실제로는 133 Sun 2025 *Science* 로 보임 [추정] |

### 3d. §3.4 평가 지표 목록 ↔ 우리 DEM 이 낼 수 있는가 (p.31–32 [인쇄] · 대응은 [카드 해석])
| 리뷰가 보고하자는 지표 | 우리 DEM (압밀 · 탈압) 이 내나 | 비고 |
|---|---|---|
| 초기 압력 · 압력 변화 · 정하중/정변위 구분 | 냄 (경계조건 자체) | 어느 쪽 (정변위 · 정하중) 으로 걸었는지 보고 줄에 명시 |
| 지그 종류 · 스프링 상수/컴플라이언스 | 해당 없음 (모사의 벽 조건) | 벽 조건 (강체인지 · 컴플라이언스를 넣었는지) 을 그대로 적는다 |
| 접촉 면적 유지율 · 사이클당 접촉 면적 손실 | 일부 (압밀 · 탈압 전후 접촉 면적) | 사이클 없음 → '탈압 전후' 로 바꿔 읽기 |
| 공극 분율 · 기공 변화 · 초기 밀도 | 냄 | 랩 기준 기공 10–13 % 는 판정 대상 아님 |
| 굴곡도 변화 · 이온/전자 퍼콜레이션 손실 | 냄 (후처리) | 단계 7 |
| 전극 두께 변화 | 압밀 중 두께만 | 사이클 두께 변화는 밖 |
| 입자 균열 분율 · 균열 밀도 증가 속도 | 안 냄 | 입자 파괴 모델 없음 |
| 치밀화 응답 · 항복 · 경도 · 파괴인성 | 치밀화 응답만 (Heckel) | 파괴 지표 없음 |
| 임피던스 · CCD · 단락 확률 · 임계 면적용량 | 안 냄 | 전기화학 밖 |
| 로딩 · 활물질 · SE · 탄소 분율 | 냄 (입력) | 입력 표에 같이 적기 |

## 4. 절별 상세 — 원문 순서로 (그림 실독 포함) ★
### 4.1 §1 서론 (p.2–3) · 초록 (p.1)
- 초록 [인쇄 p.1]: 전극 부피 변화 · 계면 반응 · 기계 구속이 균열 · 접촉 손실 · 덴드라이트로 이어지는 경로는 밝혀졌지만 **연결이 덜 이해됐고, 기계 반응이 안정을 돕는 조건은 정의가 안 됐다**.  국부 반응 → 응력 누적 → 계면 박리 → 실접촉 면적 손실 → 전류 재분배 → 셀 임피던스 증가를 잇고, *"why individual mechanical descriptors cannot reliably predict stability"* 를 논한다.
- 결과: 문제 설정 · 정의 (적층압 · 접촉 손실 · interface/interphase) · 리뷰 구성.  숫자 0.

### 4.2 §2.1.1 삽입/탈리 격자 변형 (p.3–6) · `Fig. 1` · `Fig. 2` · 식 1–5
- **본 그림 Fig. 1 (p.4)**: 가운데 원 넷 (격자 변형 · 상변태/부피 변화 · 석출/박리 · 외부 구속/적층압) 을 결과 (균열 · 박리 · 공극 · 덴드라이트 · 임피던스) 가 둘러싼 개념도.  데이터 없음.
- **본 그림 Fig. 2 (p.5)**: SE 입자들에 둘러싸인 양극 입자 하나 — 이방 팽창 → 접촉 손실 · 미세균열.  개념도.
- 식 1 ε_ch = βΔc (refs 37 · 38) · 식 2 σ = C:(ε − ε_ch) — **ε = ε_ch 면 응력 0, 구속이 그걸 막으면 응력** [인쇄 p.4].  복합양극에서 탈리 수축은 실접촉 면적을 줄이고 나노 틈을 만든다 (p.4).
- 식 3 ∂c/∂t = ∇(D∇c) (확산 유도 응력) — 빠른 탈리에서 표면이 먼저 수축 (p.5).  ⚠ 인쇄는 발산 점 없이 ∇(D∇c).
- 층상 Ni-rich: 면내 · 면외 격자 상수가 다르게 변하는 이방 '호흡' → 다결정 2 차 입자에서 입계 부정합 Δε_misfit (식 4 · refs 47–50) → 입계 균열.  **액체 전지에서는 균열이 젖어 이온 접근이 남지만 고체에서는 끊긴다** (p.5).
- 되먹임 한 줄 [인쇄 p.5]: 접촉 손실 → 반응 면적 감소 → 남은 곳에 반응 국부화 → 국부 Li 농도 구배 · 응력 증폭.  *"the solid electrolyte does not simply serve as an ion conductor; it also acts as a mechanical constraint"*.
- 식 5 U = ½ σ:ε_e (탄성 에너지 밀도) → 결함 · 계면 근처 축적 에너지가 파괴 저항을 넘으면 균열 · 틈 (p.5–6).
- 설계 결론 [인쇄 p.6]: 총 부피 변화를 줄이는 것만이 아니라 **변형이 복합전극 안에서 어떻게 분포 · 수용되는가**를 조절해야 — 저변형 · 단결정 · 피복.

### 4.3 §2.1.2 상변태 · 반응 부피 변화 (p.6–8) · `Fig. 3` · 식 6
- 식 6 σ ∼ C(ε − ε\*) (고유변형) [인쇄 p.6].
- **본 그림 Fig. 3 (p.7)**: (1) 입자 안 상경계의 고유변형 · 부피 부정합 → 미세균열 (2) Li/SE 같은 고체-고체 계면의 반응 고유변형 · 박리.  개념도.
- Si: 리튬화 부피 팽창 ~300 % · 결정/비정질 반응 전선 [인쇄 p.6 · ref 56] → 입자 파괴 · 분쇄 · 접촉 손실 · 퍼콜레이션 붕괴 (refs 57 · 58).
- LGPS + Li → Li₂S + Li₃P + Li–Ge (Wenzel · ref 61) — 생성물의 몰 부피 · 강성 · 파괴 저항 · 접착이 달라 압축/인장 응력 [인쇄 p.7].  계면상 성장은 균일하지 않다 (국부 전류 · 화학 퍼텐셜 · 결함 · 거칠기 · 접촉압 차이).
- **양방향**: 응력도 국부 화학 퍼텐셜 · 계면 반응 속도를 바꾼다 (p.8).

### 4.4 §2.1.3 석출/박리 응력 · 공극 (p.8–10) · `Fig. 4` · 식 7
- **본 그림 Fig. 4 (p.9)**: 박리 → 계면 공극 → 다음 석출 때 남은 접촉에 전류 집중 → 필라멘트.  개념도.
- 박리 속도 > Li 크리프 · 소성 · 확산 보충 속도 → 공극 (임계 박리 전류 — Kasemchainan · ref 64 · [`kasemchainan2019_…`](kasemchainan2019_critical_stripping_current_dendrite_on_plating.md)) [인쇄 p.8].
- **식 7 j_local ≈ I / A_real** (refs 71 · 72) — 실접촉 면적이 줄면 남은 접촉이 불균형하게 큰 전류를 진다.  *"Even when the nominal current density is below the critical current density …"* 국부 전류가 필라멘트를 일으킬 수 있다 (p.8).
- 자기 증폭 고리: 공극 → 실면적 ↓ → 국부 전류 ↑ → 불균일 석출 → 응력 · 거칠기 ↑ → 다음 박리 불안정 (p.8–9).  그래서 실패가 한 번의 덴드라이트가 아니라 여러 사이클에 걸쳐 진행된다.
- 적층압의 이중 역할: 적당한 압력 = 접촉 ↑ · 크리프 ↑ · 공극 ↓ (ref 77) · 과도/불균일 압력 = 취성 SE 파괴 · 결함으로 Li 밀어넣기 (p.9).
- **CCD 정의 (이 리뷰의 뜻)** [인쇄 p.9]: 정해진 사이클 조건에서 SE 를 통한 Li 침투와 soft/hard short 가 시작되는 문턱 전류밀도 — 임계 박리 전류와 다른 것.

### 4.5 §2.1.4 외부 구속 · 적층압 (p.10–12) · `Fig. 5` · 식 8 ★ DEM 쪽
- 압력은 *"not merely an assembly parameter; it is an electro-chemo-mechanical variable"* [인쇄 p.10].  식 8 σ ∼ C(ε − ε\*) (refs 71 · 80) — ⚠ 식 6 과 글자 하나 다르지 않게 같다.
- 이득 [인쇄 p.10]: 고체-고체 접촉 유지 (refs 9 · 36 · 81) · 복합양극에서 부피 변화로 인한 접촉 손실 부분 보상 · Li 박리 때 크리프로 공극 억제.
- 해 [인쇄 p.10]: *"Brittle oxide, sulfide, and halide solid electrolytes may fracture under local stress concentration, especially near surface asperities, pores, or hard cathode particles.  In composite cathodes, high pressure can cause particle rearrangement, local densification, active-material cracking, or collapse of transport pathways."* (refs 22 · 83) → *"Therefore, pressure must be optimized rather than maximized."* [크롭 `txt_p10_pressure_optimized_not_maximized`].
- **본 그림 Fig. 5 (p.11)**: (a) 적당한 압력 — 판이 평평 · 전류 균일 · 접촉 유지 (b) 과도한 압력 — 판이 휘고 SE · 활물질 입자에 균열 · 덴드라이트.  개념도 (숫자 · 축 없음).
- 지그 강성 · 하중 경계조건에 따라 응답이 다르다 — **평균 압력이 유지돼도 묻힌 계면의 국부 접촉 응력은 균일하지 않다** (ref 86) [인쇄 p.11].
- 공학 함의 [인쇄 p.11]: 높은 적층압은 랩 셀 성능을 올리지만 지그 질량 · 부피 · 제조 · 신뢰성 벌점 → 목표는 압력 의존을 줄이는 것 (refs 81 · 88) · 압축성/유연 중간층 (refs 14 · 89) · 친리튬 중간층은 압력 감소 기여를 따로 평가해야.

### 4.6 §2.2.1 탄성률 · 경도 · 항복 강도 (p.12–14) · `Fig. 6` · 식 9 · 10
- **본 그림 Fig. 6 (p.12)**: 기계 지표 패널 — 탄성 σ = E/(1 − ν²)·ε < σ_y · G ≥ G_c (G = G_I + G_II + G_III) · J_strip > J_creep → 공극 · 크리프 ε̇_cr = Aσⁿ, ε̇_cr = Aσⁿe^(−Q/RT).  [판독] ⚠ 셋째 패널 제목 *"Li creep closing voids under pressure"* 가 σ_eq ≥ σ_y Li 침입 그림에도 한 번 더 붙어 있다 (제목 중복).
- 식 9 σ ∼ E ε_chem / (1 − ν) [인쇄 p.13] — 고강성은 치수 안정에 도움이지만 양극 팽창 · 계면상 성장의 응력을 키운다.  ⚠ 인용 ref 92 = Griffith 1921 · Fig. 6 은 (1 − ν²) (§10 ①②).
- 전단 탄성률과 Li 침투: Monroe–Newman (ref 93) 예측은 *"conformally contacted"* 계면의 작은 섭동 안정성이고 파괴 · 기존 균열 · 시간 의존 소성을 다루지 않는다 → Porz (ref 94 · [`porz2017_…`](porz2017_li_metal_penetration_inorganic_se.md)) · Han (ref 95) 결과와 **모순이 아니라 조건이 다르다**.  결론: *"high shear modulus alone is insufficient"* [인쇄 p.13].
- 경도 = 돌기 규모 압입 · 접촉 손상 지표 · *"hardness should not be treated as a proxy for fracture resistance"* [인쇄 p.13 · 크롭 `txt_p13_hardness_not_fracture_proxy`] · *"local contact damage must be interpreted through hardness, fracture toughness, flaw size, and pressure distribution together"*.
- 식 10 σ_eq ≥ σ_y (refs 98 · 99) — Li 금속 · 유연 중간층 · 바인더의 소성.  과한 소성 · 이완은 압력 감쇠 · 접촉 재분배 · 전극 치밀화 (p.13).

### 4.7 §2.2.2 접착 · 응집 · 박리 에너지 (p.14–15) · 식 11 · 12
- 실패는 벌크가 아니라 고체-고체 접촉에서 시작되는 일이 많다 · 액체 재젖음 없음 [인쇄 p.14].
- 접착 (이종 재료 결합 — 양극/SE · 피복/SE · Li/SE · 바인더/전극) ↔ 응집 (재료 · 계면상 내부의 결합 — 피복 균열 · 계면상 분쇄 · 입계 분리) ↔ 혼합 파괴.
- 식 11 G ≥ G_c (⚠ ref 93 인용) · 식 12 G = G_I + G_II + G_III (혼합 모드 · refs 98–101) — 전기화학 팽창 · 적층압 · 거친 접촉 미끄럼이 열림 · 미끄럼 · 찢김 성분을 같이 만든다 (p.14).

### 4.8 §2.2.3 점탄성 · 소성 · 응력 이완 (p.15–16) · 식 13–16
- 식 13 Maxwell 이완 σ(t) = σ₀ exp(−t/τ) (⚠ ref 93 인용) · 식 14 De = τ / t_cycle — τ ≪ 사이클 시간이면 하중 지지 상실, 비슷하면 이완과 지지를 같이 (p.15).
- 식 15 σ_eq ≥ σ_y (⚠ 식 10 과 같음 · ref 102) · 식 16 ε̇_cr = Aσⁿ exp(−Q/RT) (refs 71 · 80).
- 이완 → 수축 저항 감소 정의 [인쇄 p.15]: *constriction resistance = 전류 수축으로 생기는 추가 저항*.
- **★ 적층압 = 시간 의존 경계조건** [인쇄 p.15 · 크롭 `txt_p15_stack_pressure_time_dependent_bc`]: *"Stack pressure should be treated as a time-dependent boundary condition rather than a static assembly parameter."*  정변위 조건에서는 점탄 · 소성 변형이 시간에 따라 압력 감쇠를 낸다.
- **★ 황화물** [인쇄 p.15 · 크롭 `txt_p15_sulfide_compliant_yet_brittle`]: 황화물 SE 는 산화물보다 변형 · 치밀화가 쉬워 입자 접촉 · 복합양극 공정에 유리하지만 *"compliance does not necessarily imply damage tolerance.  Sulfide electrolytes can be mechanically compliant yet brittle, meaning that pressure-assisted densification may coexist with crack susceptibility."*
- 반복 하중 · 제하 · 재하 → 피복 · 양극/SE 접촉 피로 (p.16).

### 4.9 §2.3 결합 (p.16–17) · `Fig. 7`
- **본 그림 Fig. 7 (p.17)**: 여섯 마디 고리 — 응력 → 균열/박리/공극 → 접촉 손실 → 전류 집중 → 부반응 → 임피던스 상승 → (다시 응력).  개념도.
- 접촉 연속성이 줄면 전류가 남은 연결 영역으로 재분배 → 국부 전류 · 과전압 ↑ (p.16).  고리는 양방향.

### 4.10 §3 다중 규모 틀 (p.16–17) · `Fig. 8`
- 길이 규모 넷 [인쇄 p.16–17]: 원자/계면상 → 입자/미세구조 → 전극/복합체 → 셀/팩.  규모는 독립 · 순차가 아니라 결합 경로로 이어진다.
- **본 그림 Fig. 8 (p.23)**: nm → m 화살표 · 셀 단면 · 원통형 셀 절개 · 원통형 모듈 그림 [판독] — ⚠ 셀 · 모듈 그림이 기존 리튬이온 원통형 셀 형상이다 (고체전지 셀 아님) · 제목 *"Dendrite, crack,"* 끝에 쉼표가 남은 조판 흔적.

### 4.11 §3.1.1 계면상 열역학 · 속도론 (p.18–19) · 식 17 — **DFT 쪽 (2 차 인용)**
- 식 17 ΔG_rxn < 0 [인쇄 p.18].  *"the practical stability of an SSB is determined by the chemical and electrochemical equilibrium established at specific electrode/electrolyte contacts"* (refs 103 · 104) → 문단 끝 *"Thus, practical stability is an interfacial property rather than a purely bulk material property."* [크롭 `txt_p18_practical_stability_interfacial`].
- 계산 쪽 요약 [인쇄 p.18]: 상평형 · convex hull · grand-potential 상도 · 분해 에너지 · 예측 생성물.  Richards (ref 60 — 많은 SE 가 공칭 안정창 안에서도 Li 금속 · 고전압 양극과 내재적으로 불안정) · Zhu (ref 107 — *"first-principles thermodynamic calculations"* 로 겉보기 안정성이 이웃 전극이 거는 화학 퍼텐셜에 달려 있음) [크롭 `txt_p18_interphase_first_principles`].
- 열역학 불안정 ≠ 연속 열화 — 생성물이 Li 이온 전도 · 전자 차단 · 치밀 · 접착이면 '속도론적 부동태' (p.18).  계면상 성장은 처음엔 반응 장벽, 두꺼워지면 확산 지배 (p.18–19).
- 기계 결합 [인쇄 p.19]: 부동태 계면상도 몰 부피 · 탄성률 · 파괴인성 · 접착 차이로 사이클 중 깨질 수 있다 → **부동태 – 파괴 – 재성장 고리**.  Xiao 2019 (ref 111) 계산 선별 피복.
- 결과: **값 · 방법 세부 0**.  우리 ESW · 계면 분해 카드에 더할 것 없음 (§7-2).

### 4.12 §3.1.2 결함 생성 · 국부 변형 집중 (p.19–20) · 식 18
- 식 18 σ_local = K_t σ_avg (ref 94) [인쇄 p.19].  결함은 수동 결함이 아니라 반응 · 수송 · 응력이 모이는 자리.
- 국부 변형 집중은 기하만이 아니라 탄성률 부정합 · 상/입계 부정합에서도 (p.20).  결함 밀도와 **결함 민감도**를 같이 낮춰야.

### 4.13 §3.2.1 기존 결함과 미세구조 (p.20–21) · 식 19 · 20
- 식 19 K_I = Yσ√(πa) (ref 112 Swamy 2018) · 식 20 K_I ≥ K_IC [인쇄 p.21 · 크롭 `eq_19_…` 다시 자름].
- 결함은 분말 합성 · 밀링 · 혼합 · 코팅 · **캘린더링 · 냉간 가압** · 소결 · 적층 단계에서 생긴다 (p.21).
- **★ 돌기** [인쇄 p.21 · 크롭 `txt_p21_local_asperities_load`]: *"Local asperities bear disproportionately high load, while poorly contacted regions carry little mechanical or electrochemical current."*
- 날카로운 균열 · 길쭉한 기공은 같은 부피 분율의 둥근 기공보다 응력 집중이 크고, 표면과 이어진 결함이 내부 고립 기공보다 위험 (p.21).

### 4.14 §3.2.2 계면 · 입계 균열 시작 (p.22–23)
- 계면 균열은 대개 혼합 모드 (법선 인장 + 접선 부정합 전단) · 양극/SE 계면이 대표 (p.22).
- 입계 대 입내 파괴 경쟁 — 입자 크기 · 입계 강도 · 탄성 이방 · 잔류응력 · 전기화학 활동 (p.22).
- 적층압은 공극을 억제하지만 돌기 · 기공 · 입계 삼중점의 국부 접촉 응력을 키울 수 있다 (p.22).

### 4.15 §3.3 거시 파괴 — 서두 · §3.3.1 접촉 손실 · 임피던스 (p.23–25) · `Table 1` ★ DEM 쪽
- 서두 [인쇄 p.23]: 국부 손상이 곧 실패는 아니다 — 연결 · 확대될 때 셀 규모 실패.  임피던스 상승 · 분극 · 용량 감소 · 압력 변화 · soft/hard short 같은 거시 신호를 **한 기전의 직접 지표로 읽지 말 것**.
- 접촉 손실 → 국부 전류 증폭 → 활동 반응 면적이 줄어든다 (p.23–24).  복합양극의 접촉 손실 원인: 활물질 팽창 · 수축 · 이방 변형 · 피복 파괴 · 양극/SE 박리 · **SE 입자 파괴** · 계면상 성장 · **바인더 크리프** · **적층압 이완** (ref 36) [인쇄 p.24].
- **★ 임피던스 해석** [인쇄 p.24 · 크롭 `txt_p24_contact_area_vs_interphase_impedance`]: *"Two cells with similar interphase chemistry may show very different impedance evolution if their contact-area retention differs.  Conversely, what appears electrochemically as interphase resistance may partly reflect mechanical disconnection."*
- Table 1 → §3b 전사.

### 4.16 §3.3.2 필라멘트 침투 · 단락 (p.25–27) · `Fig. 9` (Li 금속 — 우리 흐름 밖)
- 필라멘트 발생은 결함 많은 곳에서 · 발생과 전파는 기전이 다를 수 있다 (기공 채움 → 균열 연결) · 입계 · 전자 누설이 가속 (p.25).
- **★ 공칭값의 한계** [인쇄 p.25 · 크롭 `txt_p25_nominal_current_pressure_insufficient`]: *"… why nominal current density and nominal stack pressure are insufficient descriptors of operating severity."*
- 단락 감수성 = 고전류 · 고면적용량 · 얇은 SE · 큰 결함 · 접촉 불량 · 전자 누설 계면상 · 과도/불균일 적층압 (p.26).
- **본 그림 Fig. 9 (p.27)** — 패널별 [판독] (값은 §3c):
  - (a) LLZO 결함 계면의 박리 중 공극 핵생성 · 성장 시간 분해 전자현미경 (ref 120).
  - (b) Li 부착 대 확산 경쟁 → 거친/프랙털 석출 (ref 121 Xue 2025 *JACS*).
  - (c) 반응성 Li TEM 시편의 보호 이송 (극저온 · 냉각 홀더 · 불활성 기체) (ref 122 Bai 2026 *Joule*).
  - (d) in situ X선 단층 — 0.2–1.0 mAh cm⁻² 에 걸친 균열 · Li 침입 (ref 18 Ning 2021).
  - (e) ref 123 Golozar 2020 *Sci. Rep.*
  - (f) 위상장/유한요소 모사 — 공극 가장자리 국부 전류 i_l/i_app 1–3 (ref 119 Lewis 2023 *AEM* · ⚠ 캡션 저작권 줄은 'Elsevier' — Wiley 저널).
  - **(g) 2 / 5 / 10 / 20 MPa 에서 집전체 쪽 Li 접촉 면적 44 / 71 / 97 / 98 % · (h) 같은 압력의 필라멘트 렌더링** (ref 124 Park 2025 *ACS Energy Lett.*).  본문은 (g) 를 *"excessive or heterogeneous pressure may intensify local stress and promote mechanically assisted filament growth"* 의 요약으로 쓴다 (p.26).  [판독 · 정성] 접촉 면적은 10 MPa 에서 거의 포화하고, 필라멘트는 10 MPa 에서 가장 촘촘하다.
  - (i) Li/고분자 전해질/Li 파우치 셀 (ref 125 Harry 2015 *JoVE*) · (j) 과방전 뒤 기존 리튬이온 젤리롤 파우치 단면 (ref 126 Bond 2016 *JES*) — ⚠ 둘 다 무기 고체전지가 아니다 (§10 ⑥).

### 4.17 §3.3.3 벌크 파괴 · 용량 감소 (p.26–29) · `Fig. 10` ★ 복합양극
- 고체 매트릭스가 활물질 변형을 구속 → 입내 · 입계 균열 (Ni-rich) · 새 표면 노출 → 황화물 부반응 (p.27–28).  결과는 **점진적 전기화학 고립** — 균열 입자의 전자/이온 연결 상실 · SE 경로 파괴 → 굴곡도 ↑ · 비활성 영역 (p.28).
- 적층압 이중 효과 (p.28) · **★ 압력 분포** [인쇄 p.28 · 크롭 `txt_p28_pressure_distribution_vs_magnitude`]: *"Therefore, optimizing pressure distribution is as important as optimizing its magnitude."*
- **★ 동적 입자망** [인쇄 p.28 · 크롭 `txt_p28_dynamic_granular_networks`]: 광학 흐름 영상 (Fig. 10h — 캡션 글자 기준) 이 *"cathode particles can undergo localized displacement, rotation, and fast motion during cycling, implying that composite electrodes are dynamic granular networks rather than static porous structures."*
- 공정이 초기 미세구조를 정한다 [인쇄 p.28–29]: 습식 슬러리 · 건식 필름 · 테이프 캐스팅 · 전기방사 · 함침 · 열간 가압 (ref 135) → *"Processing determines particle packing, pore connectivity, residual stress, interfacial contact, and solid–electrolyte distribution"* (ref 137).
- **본 그림 Fig. 10 (p.29)** — 그림 패널 글자 기준 [판독] · 캡션과의 어긋남은 §10 ③:
  - (a) 층상 NMC 구조 · Li₃PO₄/NMC 계면 방향 의존 Li 이동 (ref 127).
  - (b) 입내 균열 원자 분해 STEM · 변형 지도 (캡션 ref 50).
  - (c) 사이클 뒤 Ni-rich NCM — 입계 균열 · 암염 표면 재구성 ~13 nm 대 ~2 nm (캡션 ref 128).
  - (d) NMC 2 차 입자 단면 — 전압 의존 입자 내 균열 (캡션 ref 129).
  - (e) **그림** = 복합전극 XCT 원상태 대 4.5 V 충전 (분리막 · 집전체 쪽 보기) → 캡션 (f) 의 설명.
  - (f) **그림** = 입자 #1–8 원상태 / 4.5 V 충전 → 캡션 (e) 의 설명.
  - (g) **그림** = NCM/SE SEM 미사이클 · 첫 충전 · 50 사이클 — 캡션 설명 없음.
  - (h) **그림** = Shi 2020 3D 공극 재구성 2.87 / 3.23 / 9.50 vol % (§3c) → 캡션 (g) 의 설명.
  - (i) **그림** = 광학 흐름 변위 · 속도 분포 → 캡션 (h).
  - (j) **그림** = 구속 모듈 열폭주 전파 → 캡션 (i).  (k) **그림** = 못 관통 X선 → 캡션 (j).  캡션 (k) 파우치 셀 연표 → **그림 패널 없음**.
  - (l) 굽히고 자른 파우치가 온도계 (25 °C 표시) 를 켜는 사진 → 캡션 (l) (refs 136 · 137).
  - 셀 규모 예 (열폭주 · 못 관통) 는 *"not limited to solid-state cathodes"* 라고 저자가 스스로 밝힘 (p.28).

### 4.18 §3.3.4 기계 파괴와 전기화학 반응의 결합 (p.29–31)
- 새 반응 표면의 반복 노출 → 부동태가 연속 부반응으로 바뀜 (refs 143 · 144) · 접촉 손실 → 수축 지점 과전압 → 반응 국부화 (refs 145–147) [인쇄 p.30].
- 양극 쪽: 고전압 양극/황화물 계면 — 피복 파괴 → 산화 분해 CEI → 국부 수송 저항 → 불균일 탈리 (refs 148 · 149).  Li 쪽: 공극 → 계면상 파열 → 국부 석출 → 필라멘트 (refs 95 · 145 · 150).
- **전자 누설**이 기계 결함과 부반응을 잇는 다리 (p.30).  잠복기 뒤 열화가 가속되는 까닭 = 균열 · 계면상 · 전류 집중 · 수송 불균일이 공간적으로 연결되면 (refs 139 · 146).
- 결론 [인쇄 p.31]: *"chemical stability without mechanical resilience is insufficient, and mechanical integrity without electrochemical selectivity is equally incomplete."*

### 4.19 §3.4 평가 지표 · 시험 고려 (p.31–32) ★ DEM 쪽 보고 항목
- CCD 는 프로토콜 민감 — 전류 계단 크기 · 지속 · 계단당 면적용량 · 적층압 · SE 두께 · 거칠기 · 실패 정의 → 같이 보고 · **임계 면적용량**이 더 유익할 때가 많다 [인쇄 p.31].
- 접촉 안정성: 접촉 저항 · 임피던스 증가 속도 · **접촉 면적 유지율** · 공극 분율 · 압력 의존 임피던스 (ref 156) — 사이클 전 · 중 · 실패 뒤 측정.  접촉 손실은 *"may be partially reversible under pressure"* → 압력 조절 임피던스로 기계적 접촉 손실과 화학적 계면상 성장을 가른다 [인쇄 p.31].
- 벌크 기계 지표: 탄성률 · 경도 · 파괴인성 · 굽힘/압축 강도 · 항복 · **치밀화 응답** · 파괴 변형.  복합양극: **입자 균열 분율 · 전극 두께 변화 · 기공 변화 · 굴곡도 변화 · 이온/전자 퍼콜레이션 손실** — SOC 와 함께 [인쇄 p.31].
- 적층압 보고: 초기 압력 · 사이클 중 변화 · 지그 종류 · 스프링 상수/컴플라이언스 · 전극 면적 · **정하중 / 정변위 / 준정압** 구분 — 지그 강성 · 이완 · 접촉 면적 · 열팽창이 달라 압력 값을 바로 비교할 수 없다 [인쇄 p.31].
- 로딩 보고: 면적용량 · 양극 로딩 · 두께 · 활물질 · SE · 탄소 분율 · **기공 · 초기 밀도** — 저로딩 모델 셀과 고로딩 실용 셀을 구분 [인쇄 p.31].
- 정규화 지표 [인쇄 p.32]: 임피던스 증가당 용량 유지 · 면적용량 처리량당 임피던스 증가 · **사이클당 접촉 면적 손실** · 사이클당 압력 감쇠 · 균열 밀도 증가 속도 · 전류 · 면적용량 · 적층압 함수의 단락 확률.

### 4.20 §4 완화 — 서두 · §4.1 정적 재료 설계 (p.32–33)
- 서두 [인쇄 p.32]: 실패는 고립된 사건이 아니라 *"closed-loop electro-chemo-mechanical feedback"* (refs 157–161).  **★** *"Because solid-state batteries are mechanically connected granular solids, electrochemo-mechanical coupling can also be actively regulated through stress-field engineering, pressure-history programming, and dynamic current protocols."* [크롭 `txt_p32_mechanically_connected_granular_solids`].
- 양극: 저부피 변화 · 매끄러운 상전이 · 단결정 (ref 166 · 입내 변형은 남는다) · 농도 구배 · 피복.
- **★ 치밀화 대 기공 맞바꿈** [인쇄 p.32 · 크롭 `txt_p32_densification_vs_porosity_tradeoff`]: *"High electrode density improves initial contact and energy density, but excessive densification may remove deformation-accommodation space and convert reversible particle breathing into irreversible interfacial fracture.  Conversely, excessive porosity may reduce stress but interrupt ionic and electronic percolation."*
- SE: 강성만으로는 부족 (refs 18 · 168) · 산화물 (가넷 — 강성 · 취성 · 젖음 불량) · 황화물 (변형 쉬움 · 화학 불안정) · 할라이드 · 고분자는 우선순위가 다르다 (p.33) · 무음극 (Tian · ref 167) · Na 산염화물 (Lin · ref 169).
- 빈틈 [인쇄 p.33]: 정적 설계는 작동 중 동적 국부화를 막지 못한다.

### 4.21 §4.2 계면 공학 (p.33–34)
- 계면 요건 동시 충족: Li 이온 전도 · 전자 차단 · 부반응 억제 · 접착 · 변형 수용 (p.33).
- 양극 피복은 화학 보호만이 아니다 — 금 간 · 접착 불량 · 불연속 피복은 오히려 국부 열화를 집중 (refs 111 · 166) · 경사 피복/계면상 (p.33).
- Li 쪽: 친리튬 금속 · 합금층 · LiF/Li₃N/Li₃P/LiI · LiPON · 고분자 (p.33) · β-Li₃N (refs 169 · 174 — ⚠ 169 는 Na 산염화물 논문 · §10 ⑦).
- **속도론적 안정화** (ref 170) 가 양 · 음극 계면의 공통 원리 (p.33).  빈틈: 초기 임피던스 · 단기 사이클 · 사후 조성으로만 평가 → 피복 피로 · 접착 손실 · 핀홀 · 계면상 파괴를 못 잡는다.

### 4.22 §4.3 셀 · 적층 설계 — 압력에서 시공간 응력 관리로 (p.34) ★★ DEM 쪽 핵심
- 압력 = 능동 설계 변수 · *"stack pressure is beneficial only within an optimized window"* (refs 85 · 168).
- **★★ 입자 집합체** [인쇄 p.34 · 크롭 `txt_p34_granular_assemblies_nominal_pressure`]: *"Composite cathodes are granular assemblies of active particles, solid electrolyte particles, conductive additives, binders, and residual pores.  Solid–electrolyte separators are often compacted particulate or polycrystalline layers.  Therefore, external pressure is transmitted through discrete particle contacts and mechanically heterogeneous pathways rather than distributed uniformly."* (refs 158 · 175) → 같은 공칭 압력이라도 패킹 · 거칠기 · 기공 · 공정 이력 · 층 평탄도 · 지그 컴플라이언스에 따라 접촉 상태가 다르다.
- **★★ 압력 이력**: 냉간 가압 · 캘린더링 · 적층 · 열간 가압 · 적층 조립 (refs 113 · 157) 이 접촉망과 잔류응력을 다르게 남긴다 → *"Thus, pressure should be understood as a spatiotemporal boundary condition that evolves with the cell, not as a fixed scalar input."* [크롭 `txt_p34_spatiotemporal_boundary_condition`].
- 층간 기계 결합 (양극 팽창이 SE · 음극 쪽 압력 분포를 바꾼다).
- 빈틈 [인쇄 p.34]: 압력 제어 방식 (정하중 · 정변위 · 스프링 · 클램프 · 밀봉 파우치) 이 서로 비교되지 않는다 → *"pressure-aware design maps"* 제안.

### 4.23 §4.4 동적 조절 — 펄스 전류 (p.34–35)
- 고체 골격은 입자 무리 사이로 응력을 전달한다 (액체 전지와 다름) → 연속 전류는 열점 (refs 21 · 173) · 펄스 전류 *"brief yet timely"* 로 이완 시간을 준다 · SOC 인지 (고 SOC Ni-rich) (p.34–35).
- 측정: Raman 응력 지도 · TXM-XANES (refs 18 · 168 · 173 — ⚠ §10 ⑧) · ML 분할 XCT (ref 176).  빈틈: 아직 경험적.

### 4.24 §4.5 통합 전망 (p.35–36) · `Fig. 11`
- 어느 하나로 충분하지 않다 — 맞바꿈 예 [인쇄 p.35]: 피복 균열 · 고밀도 양극의 낮은 변형 내성 · **높은 압력은 Li 공극을 억제하지만 양극 균열을 가속** · 펄스 프로토콜의 SOC 의존.
- 폐회로 진단 + 다중물리 모델 → *"state-aware"* 조절.
- **본 그림 Fig. 11 (p.36)**: 악순환 (j · Δc · η · σ_h 증폭) 대 선순환 (조건 의존 조절) 두 고리 · 3D 접촉 지도 · 다중 규모 모델 필요 [판독 · 정성] — ⚠ *"virtuou s cycle"* 줄바꿈 조판 흔적.

### 4.25 §5 결론 (p.36–37)
- *"No universal failure pathway"* · *"No single descriptor …"* [인쇄 p.36] · 끝 질문 셋 (§2).
- **★ 모델 문장** [인쇄 p.37 · 크롭 `txt_p37_multiscale_models_state_assumptions`]: *"Multiscale models can help connect observations, but their assumptions, parameter uncertainty, and validation range should be stated explicitly."*

## 5. 방법 ★ — DFT / DEM / 계산 (리뷰 자체 0 건) · 리뷰가 쓴 식 (크롭 `eq_01…eq_20`)
| 식 | 내용 | 절 · 쪽 | 인용 | 비고 |
|---|---|---|---|---|
| 1 | ε_ch = βΔc | 2.1.1 · p.3 | 37 · 38 | 선형 화학 변형 |
| 2 | σ = C:(ε − ε_ch) | 2.1.1 · p.4 | 40 · 41 | |
| 3 | ∂c/∂t = ∇(D∇c) | 2.1.1 · p.5 | 38 · 42 | ⚠ 발산 점 없이 인쇄 |
| 4 | Δε_misfit = ε_i − ε_j | 2.1.1 · p.5 | 47–50 | 이웃 결정립 부정합 |
| 5 | U = ½ σ:ε_e | 2.1.1 · p.5 | 37 · 51–53 | 탄성 에너지 밀도 |
| 6 | σ ∼ C(ε − ε\*) | 2.1.2 · p.6 | 37 | 고유변형 |
| 7 | j_local ≈ I / A_real | 2.1.3 · p.8 | 71 · 72 | ★ 실접촉 면적 → 전류 집중 |
| 8 | σ ∼ C(ε − ε\*) | 2.1.4 · p.10 | 71 · 80 | ⚠ 식 6 과 똑같음 |
| 9 | σ ∼ E ε_chem / (1 − ν) | 2.2.1 · p.13 | **92 (Griffith 1921)** | ⚠ 출처 어긋남 · Fig. 6 은 (1 − ν²) |
| 10 | σ_eq ≥ σ_y | 2.2.1 · p.13 | 98 · 99 | |
| 11 | G ≥ G_c | 2.2.2 · p.14 | **93 (Monroe 2005)** | ⚠ 출처 어긋남 |
| 12 | G = G_I + G_II + G_III | 2.2.2 · p.14 | 98–101 | 혼합 모드 |
| 13 | σ(t) = σ₀ exp(−t/τ) | 2.2.3 · p.15 | **93** | ⚠ 출처 어긋남 |
| 14 | De = τ / t_cycle | 2.2.3 · p.15 | 98–101 | |
| 15 | σ_eq ≥ σ_y | 2.2.3 · p.15 | 102 | ⚠ 식 10 과 똑같음 |
| 16 | ε̇_cr = Aσⁿ exp(−Q/RT) | 2.2.3 · p.15 | 71 · 80 | 멱법칙 크리프 |
| 17 | ΔG_rxn < 0 | 3.1.1 · p.18 | — | DFT 쪽 2 차 인용 |
| 18 | σ_local = K_t σ_avg | 3.1.2 · p.19 | 94 | 응력 집중 |
| 19 | K_I = Y σ √(πa) | 3.2.1 · p.21 | 112 (Swamy 2018) | 크롭 다시 자름 |
| 20 | K_I ≥ K_IC | 3.2.1 · p.21 | — | |

- **DEM · FEM · MPM 계산**: 리뷰 안에 0 건.  모델 이야기는 Fig. 9(f) 의 남의 모사 · Fig. 11 · §4.5 의 *"multiphysics models"* · §5 의 위 문장뿐.
- **DFT 계산**: 0 건 · §3.1.1 이 Richards · Zhu · Xiao 를 요약.
- **입자 처리 · 접촉 법칙 · 2D/3D · 하중 제거 (탈압)**: **말 없음** (CURATOR_BRIEF 꼭 넣을 것 (i)–(iv) 해당 없음 — DEM 한계 문장 0 · 소성 · 큰 변형은 재료 (Li · 황화물) 의 성질로만 · 2D/3D 0 · 탈압은 '반복 제하 · 재하 피로' 한 줄 (p.16)).

## 6. Figure set ★
| Fig | 쪽 | 내용 | 그림 종류 | 본 결과 · 우리 활용 |
|---|---|---|---|---|
| Fig. 1 | p.4 | 응력 출처 넷 + 결과 고리 | 개념도 | 발표 도입 개념도 정도 |
| Fig. 2 | p.5 | 구속된 양극 입자 (이방 팽창 · 접촉 손실 · 미세균열) | 개념도 | 개념 |
| Fig. 3 | p.7 | 상경계 고유변형 · 계면 반응 부피 부정합 | 개념도 | 개념 |
| Fig. 4 | p.9 | 박리 공극 → 석출 필라멘트 | 개념도 | Li 금속 쪽 (흐름 밖) |
| Fig. 5 | p.11 | (a) 적당한 압력 (b) 과도한 압력 — 휜 판 · SE · 입자 균열 · 덴드라이트 | 개념도 | ★ '압력 = 최적' 정성 근거 |
| Fig. 6 | p.12 | 기계 지표 패널 (탄성 · G · 공극 · 크리프) | 식 + 모식 | 지표 목록 · ⚠ ν² · 제목 중복 |
| Fig. 7 | p.17 | 여섯 마디 되먹임 고리 | 개념도 | 개념 |
| Fig. 8 | p.23 | nm → m 다중 규모 전파 | 개념도 | ⚠ 원통형 리튬이온 셀 그림 |
| Table 1 | p.24 | 임피던스 출처 8 줄 | 표 (손 크롭) | ★ DEM 출력 ↔ 저항 어휘 (§3b · §7-1) |
| Fig. 9 | p.27 | Li 금속 음극 다중 규모 (a–j) | 남의 영상 · 모사 모음 | (g) 압력별 접촉 면적 [판독] · (i)(j) 고체전지 아님 |
| Fig. 10 | p.29 | 복합양극 다중 규모 (a–l) | 남의 영상 모음 | ★ (h) 공극 · (i) 광학 흐름 [판독] · ⚠ 캡션 · 인용 어긋남 |
| Fig. 11 | p.36 | 악순환 대 선순환 · 조건 의존 조절 | 개념도 | DEM 의 자리 정성 근거 |

## 6b. Post-processing ★
- 리뷰 자체 후처리 없음.
- 우리 쪽: 도구 (`tools/litdb/extract_figures.py --inbox`) 크롭 12 장 (그림 11 + Table 1 — Table 1 은 쪽 전체여서 손으로 다시 자름) · 식 20 장 손 크롭 (eq_19 는 보강 때 위 줄 글자 조각이 섞여 y 122.5–140.5 pt 만 다시 자름) · 문장 18 장 손 크롭 (보강 때 고정 창 8 장을 문장 단위로 다시 자르고 10 장 더함 — 글자층에서 첫 줄 · 끝 줄 좌표를 찾아 단 폭 전체 · 300 dpi).
- 패널 확대: Fig. 9(g) 의 % 숫자는 ~6 px 글자라 4 배 확대로 읽었다 (§3c) · Fig. 10(h) 부피 글자 확대.

## 6c. 문장 크롭 18 장 목록 (전부 손 크롭 · 보강 때 8 장 다시 자름 · 10 장 새로 · 모두 열어 첫 줄 · 끝 줄 확인)
| 크롭 | 쪽 | 갈래 | 한 줄 뜻 |
|---|---|---|---|
| `txt_p10_pressure_optimized_not_maximized` | p.10 | DEM | 과도한 압력의 해 → 압력은 최대가 아니라 최적 |
| `txt_p13_hardness_not_fracture_proxy` | p.13 | DEM | 경도 ≠ 파괴 저항 · 국부 접촉 손상은 경도 · 인성 · 결함 · 압력 분포를 같이 |
| `txt_p15_sulfide_compliant_yet_brittle` | p.15 | DEM | 황화물은 유연하지만 취성 (다시 자름) |
| `txt_p15_stack_pressure_time_dependent_bc` | p.15 | DEM | 적층압 = 시간 의존 경계조건 · 정변위 압력 감쇠 |
| `txt_p18_interphase_first_principles` | p.18 | DFT | Zhu 의 제1원리 열역학 요약 (다시 자름) |
| `txt_p18_practical_stability_interfacial` | p.18 | DFT | 실용 안정성은 벌크 성질이 아니라 계면 성질 |
| `txt_p21_local_asperities_load` | p.21 | DEM | 돌기가 하중을 불균형하게 짐 (다시 자름) |
| `txt_p24_contact_area_vs_interphase_impedance` | p.24 | DEM | 같은 계면상이라도 접촉 면적 유지가 다르면 임피던스가 다르다 |
| `txt_p25_nominal_current_pressure_insufficient` | p.25 | DEM | 공칭 전류 · 공칭 적층압은 가혹도 지표로 부족 |
| `txt_p28_pressure_distribution_vs_magnitude` | p.28 | DEM | 압력 분포 최적화 = 크기 최적화만큼 중요 |
| `txt_p28_dynamic_granular_networks` | p.28 | DEM | 복합전극 = 동적 입자망 (다시 자름 · 인용 번호 밀림) |
| `txt_p32_densification_vs_porosity_tradeoff` | p.32 | DEM | 치밀화 대 기공 맞바꿈 |
| `txt_p32_mechanically_connected_granular_solids` | p.32 | DEM | 고체전지 = 기계적으로 이어진 입자 고체 → 응력장 · 압력 이력 · 전류로 조절 (다시 자름) |
| `txt_p34_granular_assemblies_nominal_pressure` | p.34 | DEM | 복합양극 = 입자 집합체 · 압력은 이산 접촉으로 전달 (다시 자름 · 끝 줄 *"fixture compliance."* 까지) |
| `txt_p34_spatiotemporal_boundary_condition` | p.34 | DEM | 압력 = 시공간 경계조건 |
| `txt_p37_multiscale_models_state_assumptions` | p.37 | 공통 | 모델은 가정 · 불확도 · 검증 범위를 밝혀라 |
| `txt_p37_no_primary_data` | p.37 | 공통 | 새 데이터 · 코드 없음 (다시 자름) |
| `txt_p37_ai_use_acknowledgement` | p.37 | 공통 | 생성형 도구 사용 밝힘 (다시 자름) |

## 7. 우리 대비 ★ — DFT / DEM 나눠서 · 수치 비교는 0 · 어휘 · 틀 · 보고 항목을 준다
### 7-1. DEM 쪽 (주 갈래)
- **관련도 중간**: 값은 없고 **어휘 · 틀 · 보고 항목**을 준다.
- ① **공칭 압력 ≠ 국부 접촉 상태** [인쇄 p.34 · p.11 · p.25] — 우리 DEM 이 공칭 압력과 접촉망 (접촉 수 · 접촉 면적 분포 · 힘 사슬) 을 같이 내는 까닭을 남의 문장으로 말할 수 있다 (*"discrete particle contacts and mechanically heterogeneous pathways"*).
- ② **압력 이력** (냉간 가압 · 캘린더링 · 열간 가압 → 다른 접촉망 · 잔류응력) [인쇄 p.34] — 우리 탈압 (단계 6) · 공정 이력 비교의 정성 근거.  정량 없음.
- ③ **Table 1 의 contact · constriction · composite cathode disconnection 구분** [인쇄 p.24] — DEM 의 '접촉이 끊겼는가 (contact)' · '남은 접촉의 실면적이 줄었는가 (constriction)' · '활물질이 망에서 고립됐는가 (disconnection)' 를 따로 보고하는 틀.  disconnection 의 원인 (바인더 크리프 · **입자 재배열** · SE 파괴) 가운데 입자 재배열은 DEM 이 직접 내는 양이다.
- ④ **복합양극 손상 지표 목록** [인쇄 p.31]: 입자 균열 분율 · 전극 두께 변화 · 기공 변화 · 굴곡도 변화 · 이온/전자 퍼콜레이션 손실 — 우리가 내는 기공 · 굴곡도 · 퍼콜레이션 출력이 이 목록의 절반을 덮는다 (균열 분율 · 사이클 두께 변화는 우리 DEM 밖).
- ⑤ **보고 항목** [인쇄 p.31]: 초기 압력 · 사이클 중 압력 변화 · 지그 종류 · 스프링 상수/컴플라이언스 · 전극 면적 · 정하중/정변위/준정압 구분 · 면적 용량 · 로딩 · SE 분율 · 기공 · 초기 밀도.
- ⑥ **치밀화 대 기공 맞바꿈** [인쇄 p.32] — 기공을 줄이면 접촉 · 에너지밀도 ↑ 대신 변형 수용 공간이 사라진다 · 기공이 많으면 퍼콜레이션이 끊긴다.  우리 랩 기준 순수 SE 기공 10–13 % 와 나란히 놓을 **숫자는 이 리뷰에 없다**.
- ⑦ **Fig. 9(g) 압력별 Li 접촉 면적** [판독 · 남의 그림 · Li 금속/집전체 계면] — 2 → 5 → 10 MPa 에서 44 → 71 → 97 % 로 오르고 10 → 20 MPa 는 +1 %p — '접촉 면적은 어떤 압력에서 포화한다' 는 모양의 정성 예.  ⚠ 재료 · 계면이 다르다 (Li 금속 · 집전체 쪽 · 원 논문 Park 2025 미대조) — 우리 SE/양극 압밀 접촉 면적과 숫자로 견주지 않는다.
- ⑧ **동적 입자망** (Fig. 10(i) 광학 흐름 · p.28) — 사이클 중 입자 변위 ~µm · 회전 [판독] — 우리 DEM 은 압밀 · 탈압만 하고 사이클 호흡은 안 한다 → '정적 압밀 DEM 의 범위 밖' 을 밝히는 문장으로만.
- DEM 한계 문장 · 소성 · 큰 변형 · 2D/3D · 하중 제거: **말 없음**.

### 7-2. DFT 쪽 (보조 — 2 차 인용만)
- §3.1.1 (p.18–19): 계면 반응 열역학 ΔG_rxn < 0 (식 17) · 황화물의 좁은 안정창과 산화물 양극 · Li 금속과의 반응을 Richards 2016 (60) · Zhu 2015 (107) · Xiao 2020 (108) · Wang 2018 JACS (109) · He 2019 AEM (110) · Xiao 2019 코팅 선별 (111) 로 요약 [인쇄].  *"first-principles"* 를 말하지만 **값 · 방법 세부 없음** [크롭 `txt_p18_interphase_first_principles`].
- §2.1.2 (p.7): LGPS + Li 분해의 부피 변화 (ref 61) 를 고유변형 출처로 언급 — 숫자 없음.
- §3.1.2 (p.19): 환원/산화가 공공 · 침입 · 역자리 · 비정질화를 만든다는 정성 서술 — 결함 에너지 없음.
- 우리 ESW · 계면 분해 카드에 **새로 더할 값 · 방법 없음** — 원 논문 카드 (위 DFT 이웃 넷) 로 간다.  우리 Li₂S 도핑 장벽 · 에너지 값과도 견줄 자리가 없다 (쓰지 않음).

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나
(우리 값 = CLAUDE.md · 정독 지시서: DEM 18 배 연화 · E_eff 1.35 GPa · 순수 SE Heckel P_y 138 MPa / MPM E 1.53 GPa · σ_y 0.30 GPa · ν 0.49 / 랩 기준 순수 SE 기공 10–13 % · LPSCl 진밀도 1.64 g/cm³ — 고정 · 판정 대상 아님.  이 리뷰에 나란히 놓을 숫자는 **0** — 아래 '못 주는 것' 칸이 전부 '숫자 없음' 인 까닭)

| 이름 | 이 리뷰가 주는 것 | 못 주는 것 · 한정어 |
|---|---|---|
| **단계 0** (기공 연산자 · 판정 기준 결과 전 등록) | 보고 항목 목록 (§7-1 ⑤) · 정규화 지표 (사이클당 접촉 면적 손실 등 · p.32) — 등록 문서의 '조건' 줄 점검표로 | 숫자 없음 · 실험 보고 규약 |
| **단계 1–3** (3D 메모리 · 2D MPM · 접촉 표현 시험) | Fig. 11 · §4.5 의 '3D 접촉 지도 · 다중 규모 모델' 필요성 · 모델은 가정 · 매개변수 불확도 · 검증 범위를 밝혀라 (p.37) | 방법 · 해상도 · 2D/3D 말 없음 |
| **단계 4** (3D 순수 SE · σ_y 맞춤) | 황화물은 *"compliant yet brittle"* — 가압 치밀화와 균열 감수성 공존 (p.15) · 경도 ≠ 파괴 저항 (p.13) | 맞춤 표적 (σ_y · E) 없음 · 우리 P_y 138 MPa · σ_y 0.30 GPa 와 견줄 값 없음 |
| **단계 5** (3D 복합 압밀) | ★ 복합양극 = 입자 집합체 · 공칭 ≠ 국부 압력 (p.34) · 과도한 압력의 해 (재배열 · 국부 치밀화 · 균열 · 수송 붕괴 — p.10 · Fig. 5b · refs 22 · 83) · 치밀화 대 기공 맞바꿈 (p.32) | 압밀 곡선 · 기공 값 없음 |
| **단계 6** (탈압 · 되돌아옴) | 압력 이력이 잔류응력 · 접촉망을 바꾼다 (p.34) · 접촉 손실이 압력 아래 일부 되돌아갈 수 있다 (p.31) · 정변위에서 압력 감쇠 (p.15) | 되돌아옴 양 · 잔류응력 값 없음 |
| **단계 7** (형상 · 피복 · 수송) | Table 1 의 수송 · 수축 · 단절 줄 · 굴곡도 · 퍼콜레이션 손실 지표 (p.24 · p.31) · 식 7 j_local ≈ I/A_real | 수송 값 없음 |
| **후보 D0** (지금 DEM) | 정성 근거 (접촉망 · 공칭/국부 구분 · 돌기가 하중을 불균형하게 짐 p.21) | 접촉 법칙 · 값 없음 |
| **후보 A′-0 · A · A′ · B · C · C′** | 없음 | — |
| **후보 M0** (균질화 압밀) | 반례 쪽 정성: 압력이 *"rather than distributed uniformly"* 전달된다 (p.34) — 균질화가 놓치는 것의 이름 | 값 없음 |
| **U0–U6** (단위 시험) | 없음 | — |
| **R1–R7** (조건) | **R5 · R7** 쪽 정성 (접촉 손실 → 전류 집중 · 식 7) · R 조건 표에 '정하중/정변위' 구분 줄 (p.31) | 영상 · 값은 남의 것 (Fig. 9 · 10) |
| **결과 전 대조 항목** | 없음 (리뷰 · 값 없음) | — |

- **재료 · 차원 · 조건 차이**: 리뷰는 Li 금속 음극 · Si 를 절반 가까이 다루고, 복합양극은 층상 NMC/황화물 일반이다 · 우리는 황화물 SE + 양극 복합 **압밀** · 3D DEM (사이클 없음).  Fig. 9(g) 의 MPa 는 Li/집전체 계면이다 — 우리 압밀 압력과 같은 축이 아니다.

## 9. 인용 가능 문장 (deck / paper 용 · 영어 · 표지 그대로 · 크롭 이름 병기)
- "Composite cathodes are granular assemblies of active particles, solid electrolyte particles, conductive additives, binders, and residual pores. … Therefore, external pressure is transmitted through discrete particle contacts and mechanically heterogeneous pathways rather than distributed uniformly." [인쇄 p.34 · 원문 인용 158 · 175 · `txt_p34_granular_assemblies_nominal_pressure`]
- "Thus, pressure should be understood as a spatiotemporal boundary condition that evolves with the cell, not as a fixed scalar input." [인쇄 p.34 · `txt_p34_spatiotemporal_boundary_condition`]
- "Because solid-state batteries are mechanically connected granular solids, electrochemo-mechanical coupling can also be actively regulated through stress-field engineering, pressure-history programming, and dynamic current protocols." [인쇄 p.32 · `txt_p32_mechanically_connected_granular_solids`]
- "High electrode density improves initial contact and energy density, but excessive densification may remove deformation-accommodation space … Conversely, excessive porosity may reduce stress but interrupt ionic and electronic percolation." [인쇄 p.32 · `txt_p32_densification_vs_porosity_tradeoff`]
- "… composite electrodes are dynamic granular networks rather than static porous structures." [인쇄 p.28 · `txt_p28_dynamic_granular_networks` · ⚠ 원문 인용 132 는 밀린 번호로 보인다 — §10 ③]
- "Therefore, optimizing pressure distribution is as important as optimizing its magnitude." [인쇄 p.28 · `txt_p28_pressure_distribution_vs_magnitude`]
- "Therefore, pressure must be optimized rather than maximized." [인쇄 p.10 · `txt_p10_pressure_optimized_not_maximized`]
- "Stack pressure should be treated as a time-dependent boundary condition rather than a static assembly parameter." [인쇄 p.15 · `txt_p15_stack_pressure_time_dependent_bc`]
- "Sulfide electrolytes can be mechanically compliant yet brittle, meaning that pressure-assisted densification may coexist with crack susceptibility." [인쇄 p.15 · `txt_p15_sulfide_compliant_yet_brittle`]
- "Local asperities bear disproportionately high load, while poorly contacted regions carry little mechanical or electrochemical current." [인쇄 p.21 · `txt_p21_local_asperities_load`]
- "Two cells with similar interphase chemistry may show very different impedance evolution if their contact-area retention differs." [인쇄 p.24 · `txt_p24_contact_area_vs_interphase_impedance`]
- "… nominal current density and nominal stack pressure are insufficient descriptors of operating severity." [인쇄 p.25 · `txt_p25_nominal_current_pressure_insufficient`]
- "Nevertheless, hardness should not be treated as a proxy for fracture resistance." [인쇄 p.13 · `txt_p13_hardness_not_fracture_proxy`]
- "Multiscale models can help connect observations, but their assumptions, parameter uncertainty, and validation range should be stated explicitly." [인쇄 p.37 · `txt_p37_multiscale_models_state_assumptions`]
- DFT 쪽 (2 차 인용 표지 필수): "Thus, practical stability is an interfacial property rather than a purely bulk material property." [인쇄 p.18 · `txt_p18_practical_stability_interfacial`] · 같은 쪽 "… the practical stability of an SSB is determined by the chemical and electrochemical equilibrium established at specific electrode/electrolyte contacts." [인쇄 p.18 · 크롭 없음]

## 10. 주의 / 한계 — 비판 (over-claim 방지 · 원문 비판)
1. **식 인용 어긋남** [우리 대조]: 식 9 (σ ∼ Eε/(1 − ν)) → ref 92 = Griffith 1921 (취성 파괴 · 이 식의 출처 아님) · 식 11 (G ≥ G_c) 과 식 13 (Maxwell) → ref 93 = Monroe 2005 (Li/고분자 계면 석출 안정성 · 탄성) — 두 식 다 그 논문의 식이 아니다.
2. **식 9 와 Fig. 6 의 ν 항이 다르다**: 본문 (1 − ν) ↔ 그림 E/(1 − ν²) [판독 Fig. 6].  등이축 구속 응력은 (1 − ν) 꼴, 평면변형 단축은 (1 − ν²) 꼴 — 그림이 다른 경계조건의 식을 그렸다 [추정].  같은 그림에서 패널 제목 *"Li creep closing voids under pressure"* 가 두 패널에 붙었다 [판독].  **식 6 = 식 8 · 식 10 = 식 15** 가 글자까지 같다 (중복 번호).
3. **Fig. 10 캡션 ↔ 그림 · 인용 번호** [판독 · 우리 대조]: (e) 부터 패널 순서가 캡션과 다르다 (그림 (e) = 복합전극 XCT ↔ 캡션 (f) · 그림 (f) = 입자 #1–8 ↔ 캡션 (e) · 그림 (g) SEM 은 캡션 설명 없음 · 캡션 (k) 파우치 연표는 그림 패널 없음).  인용 번호도 (g) 부터 하나씩 밀렸다: 캡션 (g) 131 Nie 2018 (리뷰) 이지만 그림은 Shi 2020 (= 132 · 공극 값 · 부피로 확인) · (h) 광학 흐름 132 → 133 Sun 2025 *Science* 가 맞아 보인다 [추정 — 제목으로] · (i) 133 → 134 Aiello 2021 *Batteries* · (j) 134 → 135 Finegan 2017 *JES* · (k) 135 → 136 Wang 2023 *Adv. Mater.* [추정 — 제목으로].  본문 p.28 의 광학 흐름 · 열폭주 · 못 관통 인용 (132 · 133 · 134) 도 같은 밀림.  캡션 저작권 줄도 인용 논문과 안 맞는다 (예: (b) 'Copyright 2016' ↔ ref 50 Yan 2017 *Nat. Commun.* · (d) '2018 Wiley' ↔ ref 129 Daemi 2020 *PCCP*) · (e)(f) 둘 다 ref 130.
4. **첫 카드 (e4e870a7) 의 내 실수** — Shi 패널 이름표를 '미사이클 · 첫 충전 · 50 사이클' 로 적었다.  그림 글자는 'before cycling · after 10 cycles · after 50 cycles' 다 ('첫 충전' 은 옆 (g) SEM 패널의 이름표).  이 보강에서 고쳤다 (§3c).
5. Fig. 9(f) 출처 (ref 119 Lewis 2023 *AEM* — Wiley) 의 저작권 줄이 'Elsevier' [판독] — 사소.
6. **고체전지가 아닌 그림**: Fig. 9(i) Li/고분자/Li 파우치 (JoVE) · Fig. 9(j) 기존 리튬이온 젤리롤 과방전 · Fig. 8 원통형 셀 · 모듈 · Fig. 10(j)(k) 열폭주 · 못 관통 — 저자도 *"not limited to solid-state cathodes"* (p.28) 라고 했다.  '고체전지 다중 규모 파괴' 그림으로 인용하지 않는다.
7. **ref 169 이중 사용**: Lin 2025 *Nat. Mater.* (Na 산염화물) 이 p.33 에서 β-Li₃N 공공 풍부 층 (169 · 174) 에도 인용된다 [우리 대조].
8. **ref 173 의 쓰임**: p.35 *"Raman stress mapping … TXM-XANES"* 에 18 · 168 · 173 을 다는데 173 = Yang 2021 *Nat. Energy* (열 조절 LFP) · 18 · 168 = XCT 논문 — Raman 응력 지도 · TXM-XANES 의 출처가 아니다 [우리 대조].
9. **정량 근거가 거의 없는 서술 리뷰다** — '압력은 최적화해야 한다' 의 창 (MPa) 을 주지 않는다.  창이 필요하면 Doux 2020 (85 · [`doux2020_…`](doux2020_stack_pressure_assb.md)) · Li 2025 *Nat. Energy* (9) · Wu 2024 *eScience* (22) 로 간다.
10. Fig. 9(g) 의 44 / 71 / 97 / 98 % [판독] 는 **~6 px 글자를 확대해 읽은 값**이다 — 원 논문 (Park 2025) 표 · 본문으로 확인하기 전에는 발표에 숫자로 쓰지 않는다.
11. 그림 · 본문 틀에 생성형 도구를 썼다고 밝혔다 (p.37) — 위 ①–⑧ 처럼 조판 · 인용 오류가 많으므로 그림 속 남의 데이터 패널은 원 논문으로 확인한다.

## 11. 기전 종합 — 논지 한 장
```
출처 (§2.1)                    지표 (§2.2)                  전파 (§3)                          완화 (§4)
삽입 격자 변형 ε_ch=βΔc ┐      E·G (식 9)  — 응력 전달     원자: 계면상 ΔG<0 · 결함          정적: 저변형 CAM · 단결정 · 강인 SE
상변태 · 반응 ε*        ├─구속→ H — 돌기 손상 (≠ 파괴)  →  입자: 균열 K_I≥K_IC · 박리 G≥Gc  →  계면: 피복 · 경사 · 속도론적 안정화
Li 석출/박리 공극       │  (SE · 이웃 입자 · 적층압)   σ_y — Li · 바인더 소성     전극: 접촉 손실 → j_local≈I/A_real  셀: 압력 = 시공간 경계조건 · 분포 ≥ 크기
적층압 (식 8)           ┘      G_c · τ · De · 크리프       셀: 임피던스 · 단락 · 용량 감소      동적: 펄스 전류 · SOC 인지
                                                            ↑___________ 되먹임: 부반응 → 계면상 → 응력 ___________|
핵심 문장: 복합양극 = 입자 집합체 → 공칭 압력 ≠ 국부 접촉 (p.34) · 단일 지표로는 예측 불가 (p.1 · p.36) · 모델은 가정 · 검증 범위를 밝혀라 (p.37)
DEM 자리: 접촉망 · 공칭/국부 구분 · 압력 이력 · contact/constriction/disconnection 구분 (정성 — 값 0)
DFT 자리: §3.1.1 ΔG_rxn<0 요약만 (값 · 방법 0)
```

## 12. 분석법 · 용어 미니 사전
| 용어 (원문) | 이 리뷰의 뜻 | 쪽 |
|---|---|---|
| stack pressure | 사이클 중 부품 접촉을 유지하려고 밖에서 거는 압축 압력 | p.2 |
| contact loss | 공극 · 박리 · 균열 · 입자 분리 · 층분리로 실접촉 면적이 주는 것 | p.3 |
| interface ↔ interphase | 두 부품의 기하 경계 ↔ 반응 · 상호확산으로 그 근처에 생긴 바뀐 영역 | p.7 |
| chemical strain / eigenstrain (ε_ch · ε\*) | 조성 · 상 변화가 원하는 무응력 변형 | p.3 · p.6 |
| reaction strain | 몰 부피가 다른 생성물이 만드는 무응력 변형 | p.8 |
| critical stripping current | 박리가 크리프 · 소성 · 확산 보충을 앞서는 문턱 전류 (공극 시작) | p.8 |
| critical current density (CCD) | 정해진 조건에서 Li 침투 · soft/hard short 가 시작되는 문턱 전류밀도 | p.9 |
| contact resistance | 물리적 접촉 자체의 손실 · 열화로 생기는 저항 | p.24 |
| constriction resistance | 좁아진 접촉을 전류가 지나며 생기는 추가 저항 (전류 수축) | p.15 · p.24 |
| composite cathode disconnection | 바인더 크리프 · 입자 재배열 · SE 파괴로 활물질이 망에서 고립 | p.24 |
| Deborah number De | 이완 시간 τ / 사이클 시간 | p.15 |
| kinetic stabilization | 열역학 불안정 계면이 얇고 치밀한 부동태 계면상으로 작동 | p.33 |
| spatiotemporal boundary condition | 셀과 함께 변하는 압력 (고정 스칼라 입력이 아님) | p.34 |
| pressure-aware design map | 압력 제어 방식 · 창을 함께 표시한 설계 지도 (제안) | p.34 |
| critical areal capacity | 정해진 전류 · 압력에서 단락 전 석출 가능한 면적용량 | p.31 |

## 13. 파생 계산 원장 ([카드 산술] — 인쇄 · 판독값에 산술만)
| # | 계산 | 입력 | 결과 | 쓰임 · 한정 |
|---|---|---|---|---|
| C1 | Si 부피 300 % → 등방 선변형 | V/V₀ = 4 → (4)^(1/3) − 1 | ≈ 0.59 (59 %) | 등방 가정 · 비교 감각용 |
| C2 | Fig. 9(g) 접촉 면적 증가 | 44 → 71 → 97 → 98 % [판독] | +27 · +26 · +1 %p (2→5 · 5→10 · 10→20 MPa) | 10 MPa 근처 포화 · Li/집전체 계면 · 원 논문 미대조 |
| C3 | 식 7 로 국부 전류 증폭 (균일 분포 가정) | j_local/j_nom = 1/(A_real/A) · A_real/A = 0.44 · 0.71 · 0.97 · 0.98 [판독 Fig. 9(g)] | ≈ 2.3 · 1.4 · 1.03 · 1.02 | 평균 증폭일 뿐 · 실제 가장자리 집중은 Fig. 9(f) 처럼 ~3 배까지 [판독] |
| C4 | Fig. 10(h) 공극 증가 (Shi 2020) | 2.87 → 3.23 → 9.50 vol % [판독] | +0.36 %p (10 사이클) · +6.27 %p (10→50) · 50 사이클 뒤 3.3 배 | 정본 `shi2020_…` 카드와 같음 · 사이클 전 공극은 '재구성 영역의 공극' — 전극 기공률 아님 |
| C5 | Fig. 10(i) 빠른 입자 속도 | ~8 µm/h [판독] · 진폭 분포 봉우리 ~1 µm/h | 빠른 입자 ≈ 8 배 | 정성 |

## 14. 참고문헌 지도 — litdb 에 있는 것 · 없는 것 (176 편 중 이 카드가 쓴 것)
**litdb 에 카드 있음 (slug 대조 · [우리 대조])**
| ref | 논문 | litdb 카드 | 이 리뷰에서 쓰인 곳 |
|---|---|---|---|
| 2 | Kalnaus 2023 | `kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review` | §1 · §2.2 |
| 14 | Zhou 2025 ACS EL (저압 양극 미세구조) | `tailored_cathode_microstructure_low_pressure_assb` | §1 · §2.1.4 (중간층) |
| 36 | Koerver 2018 | `koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb` | §2.1.1 · §2.1.4 · §3.3.1 |
| 59 | Banerjee 2020 | `banerjee2020_interfaces_interphases_assb_review` | §3.3.4 |
| 60 | Richards 2016 | `richards2016_interface_stability_pseudobinary` | §3.1.1 (DFT) |
| 64 | Kasemchainan 2019 | `kasemchainan2019_critical_stripping_current_dendrite_on_plating` | §2.1.3 |
| 74 | Ning 2023 | `ning2023_dendrite_initiation_propagation_li_ssb` | §3.3.2 |
| 85 | Doux 2020 | `doux2020_stack_pressure_assb` | §2.2 · §4.3 (최적 창) |
| 94 | Porz 2017 | `porz2017_li_metal_penetration_inorganic_se` | §2.2.1 · 식 18 |
| 107 | Zhu 2015 | `zhu2015_esw_grand_potential_origin` | §3.1.1 (DFT) |
| 108 | Xiao 2020 | `xiao2020_interface_stability_ssb_review` | §3.1.1 (DFT) |
| 111 | Xiao 2019 | `xiao2019_cathode_coating_screening` | §3.1.1 · §4.1 · §4.2 (DFT) |
| 132 | Shi 2020 | `shi2020_assb_cathode_contact_loss_fib_sem_tomography` | Fig. 10 (실제 그림 (h)) · ⚠ 캡션은 (h) 광학 흐름에 132 |
| 158 | Minnmann 2021 | `minnmann2021_jes_charge_transport_bottlenecks` | §4.3 입자 집합체 문장 |
| 175 | Strauss 2018 | `strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation` | §4.3 입자 집합체 문장 |

**litdb 에 카드 없음 (우리에게 의미 있는 것만 · 다른 카드 안에 제목만 인용된 것 표시)**
| ref | 논문 (리뷰 목록 서지) | 왜 볼 만한가 |
|---|---|---|
| 9 | Q. Li et al., *Nat. Energy* 2025, 10, 1064 — stack pressure 의 중요성 | 적층압 창 값 |
| 22 | Z. Wu et al., *eScience* 2024, 4, 100247 — 제조압 · 적층압 | 제조압 ↔ 적층압 구분 · 과도한 압력 (p.10) 의 출처 |
| 13 | Randau 2020 | 다른 카드 (puls2024) 에 인용만 |
| 18 | Ning 2021 *Nat. Mater.* | Fig. 9(d) · pei2026 · sandoval2025 카드에 인용 · 이제 카드 있음 `ning2021_plating_induced_cracking_spallation_transverse_lpscl_xct` |
| 21 · 168 | Lewis 2019 · 2021 (operando XCT 공극) | 열점 · 최적 창 인용 · 168 은 이제 카드 있음 `lewis2021_operando_xct_void_interphase_li_lsps_contact_loss` |
| 81 | Zhang 2025 *Adv. Mater.* (저압) | 압력 의존 줄이기 |
| 86 | Chen 2024 *AEM* (압력 제어) | 평균 압력 유지 ≠ 국부 균일 (p.11) · benhadjali2026 카드에 인용만 |
| 113 · 157 | Wang 2021 *Joule* · Janek 2023 | 압력 이력 (p.34) |
| 124 | Park 2025 *ACS Energy Lett.* | Fig. 9(g)(h) 압력별 접촉 면적 · 필라멘트 원 출처 |
| 130 | Parks 2023 | Fig. 10(e)(f) |
| 133 | T. Sun et al., *Science* 2025, 390, 1272 — 층상 양극 전극 변형 동역학 | '동적 입자망' 문장의 실제 출처로 보인다 [추정] |
| — | K. Taghikhani et al., *Electrochim. Acta* 2023, 460, 142585 (argyrodite 속 NMC FEM) · D. Bistri et al., *Meccanica* 2021, 56, 1523 (모델 리뷰) | 첫 카드가 '더 볼 것' 으로 적은 두 편 — 우리 MPM/FEM 비교 후보 (정본 taghikhani2025 와 다른 논문) |

## 15. 트랙별 연결
- **DEM 트랙 (주)**: §7-1 ①–⑧ · 단계 5 · 6 · 7 · R5 · R7 · `comparison_vs_ours_DEM.md` (2026-12-18 줄 + 보강 줄).  쓸 곳 = 서론 · 방법의 '왜 접촉망을 보나' 문단 · 결과 해석의 '공칭 ≠ 국부' 문장.
- **DFT 트랙 (보조)**: §7-2 · `comparison_vs_ours.md` (2026-12-18 한 줄).  쓸 곳 = 없음 (원 논문 카드로).
- **MPM / FEM**: 모델은 가정 · 매개변수 불확도 · 검증 범위를 밝혀라 (p.37) — 방법 절 서술 기준.  값 없음.
- **랩 실험 (적층압 · 셀 조립)**: §3.4 보고 항목 목록 — 셀 시험 보고서 점검표로.

## 우주 임무 관점
- 이 slug 은 space_reading_list 에 없다 (목록 밖).  관련 문장만: 펄스 · 동적 전류 조절 · 열 · 압력 경계조건의 시간 변화 (p.15 · p.34–35) 는 궤도 열 순환 · 발사 하중 조건과 같은 축의 정성 서술이다 — 값 0.

## 16. Q&A — 예상 질문 (이 카드로 답할 수 있는 것)
- **Q1. 이 리뷰에 DEM 계산이 나오나?** — 아니요.  DEM · FEM · MPM 계산 0 · DFT 계산 0 · 새 데이터 0 (p.37).  모델 그림은 Fig. 9(f) 남의 위상장/FE 모사 하나.
- **Q2. DEM 쪽으로 가장 쓸 만한 것은?** — p.34 두 문장 (복합양극 = 입자 집합체 · 압력 = 시공간 경계조건) 과 Table 1 의 contact / constriction / disconnection 구분 (§3b · §7-1).
- **Q3. 적층압 '최적 창' 숫자를 이 리뷰에서 뽑을 수 있나?** — 없다.  본문 MPa 0 건.  창 값은 Doux 2020 (85) · Li 2025 *Nat. Energy* (9) · Wu 2024 (22) 로 간다.
- **Q4. Fig. 9(g) 44 → 98 % [판독] 를 발표에 써도 되나?** — 숫자로는 아직 아니다.  6 px 글자 판독 · Li/집전체 계면 · 원 논문 Park 2025 미대조 (§10 ⑩).  '접촉 면적이 어떤 압력에서 포화한다' 는 정성 예로만.
- **Q5. Fig. 10 공극 2.87 → 9.50 vol % [판독] 는 누구 값?** — Shi 2020 (= ref 132 · 정본 `shi2020_…` 카드).  리뷰 캡션은 131 로 잘못 달았다 → 인용은 Shi 2020 로 직접.  이름표 = 사이클 전 / 10 사이클 뒤 / 50 사이클 뒤.
- **Q6. contact 저항과 constriction 저항은 어떻게 다른가?** — contact = 접촉이 있느냐 (박리 · 공극) · constriction = 남은 접촉이 좁아 전류가 몰리는 추가 저항 (실면적 감소).  DEM 에서는 접촉 수 (끊김) 와 접촉 면적 (좁아짐) 에 각각 대응시킬 수 있다 [카드 해석].
- **Q7. 식 9 를 우리 문서에 쓸 때?** — 이 리뷰를 출처로 달지 않는다 (인용 92 Griffith 는 출처가 아님 · 그림과 ν 항도 다름).  교과서 (등이축 구속 σ = Eε/(1 − ν)) 로 단다.
- **Q8. DFT 쪽에 새로 얻는 것은?** — 없다.  §3.1.1 은 Richards · Zhu · Xiao 요약 — 값 · 방법 0.  우리 ESW · 계면 분해 계산은 원 논문 카드로.
- **Q9. 탈압 (단계 6) 근거가 되나?** — 정성만.  '압력 이력이 접촉망 · 잔류응력을 바꾼다' (p.34) · '접촉 손실은 압력 아래 일부 되돌아간다' (p.31) · '정변위에서 압력 감쇠' (p.15).  되돌아옴 양 0.
- **Q10. 이 리뷰의 신뢰도는?** — 틀 · 어휘는 쓸 만하지만 조판 · 인용 오류가 많다 (§10 ①–⑧) · 생성형 도구 사용 명시.  그림 속 데이터는 원 논문으로 확인하고 인용한다.
- **Q11. SI 가 빠졌나?** — 아니요.  SI 없음 · 언급도 없음 (본문 · 캡션 · 끝 문단 확인).

## [미확인] 목록
- 권 · 쪽 (advance article).
- Fig. 10 캡션 (h)–(k) 의 실제 출처 (133 · 134 · 135 · 136 으로 [추정] — 원문 미확인).
- Fig. 9(g) 접촉 면적 % 의 원 논문 값 (Park 2025 미대조).
- 식 9 · 11 · 13 의 리뷰가 뜻한 원 출처.

## 원문 대조 기록
- 2026-12-18 (첫 카드): 첫 쪽 서지 · 접수/채택/온라인 날짜 · 저자 소속 직접 확인.  SI 언급 0.  참고문헌 176 개 목록을 정본 카드 slug 와 대조 · 중복 카드 없음.  Fig. 10 그림 속 공극 값을 shi2020 카드와 대조 (같음).
- 2026-12-18 (보강): 그림 11 장 · Table 1 원해상도 재열람 → Fig. 9(g) 접촉 면적 · Fig. 9(a)(d)(f)(h) · Fig. 10(c)(i) 판독값 더함 · Fig. 10 패널 ↔ 캡션 대응 전체를 다시 그림 · Shi 패널 이름표 고침 · Fig. 6 제목 중복 · Fig. 8 · 9(i)(j) 의 비고체 셀 그림 · 식 6 = 8 · 10 = 15 중복 · ref 169 · 173 쓰임 새로 기록.  절 제목 · 쪽 (§1 p.2 … §5 p.36) 을 쪽별 글 층에서 확인.  문장 크롭 18 장 전부 열어 첫 줄 · 끝 줄 확인.
- 2026-12-18 (검수): Si ~300 % (p.6) · Table 1 여덟 줄 · 식 9 · 11 · 13 인용 번호 (92 · 93 · 93) · 접수/채택/온라인 날짜 · 인용 문장 15 개의 쪽 · Fig. 9(g) 44 / 71 / 97 / 98 % · Fig. 10(h) 2.87 / 3.23 / 9.50 vol % 를 PDF 와 다시 맞춤 (모두 같음).  식 크롭 5 장 (eq_08 · 10 · 11 · 12 · 17) 맨 위 줄의 윗줄 글자 꼬리 조각을 지우려고 위 가장자리를 0.5 pt 내려 다시 자름 · 남은 판독값 표지 4 곳 ([판독]) 더함.

## 🔗 관련 카드
- 같은 해 다른 화학-기계 리뷰: [`li2026_electrochemomechanical_coupling_asslmb_review`](li2026_electrochemomechanical_coupling_asslmb_review.md) · [`kang2026_intertwined_electrochemo_mechanical_sulfide_assb_review`](kang2026_intertwined_electrochemo_mechanical_sulfide_assb_review.md) · [`kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review`](kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review.md)
- 위상장 · FE 쪽: [`taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode`](taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode.md) · [`pei2026_crack_dendrite_coevolution_phase_field`](pei2026_crack_dendrite_coevolution_phase_field.md) · [`ning2023_dendrite_initiation_propagation_li_ssb`](ning2023_dendrite_initiation_propagation_li_ssb.md)
- 복합양극 기계 열화: [`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`](koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate.md) · [`shi2020_assb_cathode_contact_loss_fib_sem_tomography`](shi2020_assb_cathode_contact_loss_fib_sem_tomography.md)
- 적층압: [`doux2020_stack_pressure_assb`](doux2020_stack_pressure_assb.md)

## 🗨️ Q&A 로그
- (비어 있음 — 1저자 질문이 오면 여기에)
