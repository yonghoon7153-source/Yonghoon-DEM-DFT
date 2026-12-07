<!-- digest 표준 양식 (paper-level STANDALONE) — digest 2026-12-07 · Claude API (litdb-curator 절차) · 한 번의 호출 · 공유 파일 (INDEX · comparison · properties · talk) 과 git 은 메인 세션이 한다.
     그림 크롭 5 장 (본문 그림 5 · 표 0 · SI 안 받음) · 전부 실행기 도구 (`tools/litdb/extract_figures.py`) 로 잘랐고 손 크롭은 0 장이다.
     첨부로 본 그림 (크롭): Fig. 1 (fig_1.png · p.885) · Fig. 2 (fig_2.png · p.886) · Fig. 4 (fig_4.png · p.887).
     안 본 그림 (크롭 첨부 안 됨 · 크기 상한 6 MB): Fig. 3 (fig_3.png · p.886) · Fig. 5 (fig_5.png · p.889). 이 둘의 값은 본문 글 · 캡션과 본문 PDF document 블록의 쪽 그림 (PDF 4 · 7 쪽) 에서 읽었고, '쪽 그림으로 봄 (크롭 아님)' 으로 표시한다. 해상도가 낮아 정성 판독 또는 거친 판독만 했다.
     SI (그림 S1–S12 · Table S1 · 절 S-I · S-II · S-III) 와 SI 영상 3 편 (Movie SI · SII · SIII) 은 받지 않았고 보지 않았다. 본문이 적은 설명만 옮긴다.
     추출기 경고 `fS7` 은 본문 p.891 의 'Fig. S7 presents …' 문장이다. SI 그림을 가리키는 본문 문장이고 본문 그림이 아니므로 놓친 그림은 없다.
     쪽 표기: 인쇄 쪽 883–893 = PDF 1–11 쪽 (인쇄 = PDF + 882). 본문에서는 인쇄 쪽 (p.885 꼴) 을 쓴다.
     우리 수치 (W · γ · 탄성 · 전도도) 는 싣지 않고 위치만 적는다. -->

# Phase instability-coupled fracture behavior in garnet LLZO solid electrolytes: a machine learning-enabled atomistic study — Yuan et al. (*EES Batteries* **2026**, 2, 883–893)

> slug `yuan2026_llzo_phase_instability_fracture_mlff` · DOI `10.1039/d6eb00053c` · type `MLIP-MD (원자 단위 계산) · DFT/AIMD = 학습 자료 생성에만 (설정은 SI) · 실험 0` · PDF `litdb/inbox/batch_fracture/4. Phase instability-coupled fracture behavior in garnet LLZO solid electrolytes a machine learning-enabled atomistic study.pdf` (본문 11 쪽 = 인쇄 883–893 · SI 안 받음) · digested `2026-12-07` · status ✅
> elements: Li, La, Zr, O
> methods: MLIP, MD, AIMD, DFT, elastic  (목록 밖 기법: adaptive CNA · Li 국부 엔트로피 지문 · Frenkel–Ladd 비평형 열역학 적분 · 원자 virial 응력 · Griffith 환산. DFT · AIMD 는 학습 자료 생성에만 썼고 설정은 SI S-III 에 있다)
> 작성: Claude API (모델 claude-opus-5-5 · 추론 xhigh) · 2026-12-07 · 메인 세션 대조 2026-12-07 — 숫자 (인쇄 줄) 50/50 · 뜻 대조는 안 함

> **저자**: Suyue Yuan\* (a) · Kwangnam Kim (a) · Bo Wang (a, b) · Longsheng Feng (a, c) · Tae Wook Heo (a) · Brandon C. Wood\* (a) · Liwen F. Wan\* (a)
> 소속: a = Laboratory for Energy Applications for the Future (LEAF), Lawrence Livermore National Laboratory, Livermore, California 94550-9234, USA · b = The Pennsylvania State University, University Park, PA 16802, USA · c = Wayne State University, Detroit, MI 48202, USA.
> 교신 (\*) = Yuan · Wood · Wan. 전자우편은 yuan15@llnl.gov · wan6@llnl.gov 두 개만 인쇄돼 있다 (p.883).
> 접수 2026-03-06 · 수락 2026-03-10 · 출판 2026-03-26 · CC-BY 4.0 · 이해충돌 없음 · 자료는 'SI 에 포함' (p.892 · SI 는 받지 않았다).
> 자금: DOE Transportation Technologies Office · LLNL 계약 DE-AC52-07NA27344 · 계산 지원 = DOE (National Laboratory of the Rockies) · LLNL Computing Grand Challenge (p.892).
> Jeff Sakamoto 는 저자가 아니다. 참고문헌 [1] · [3] · [12] · [17] · [27] · [28] · [29] · [33] · [54] · [55] · [58] 에만 나오고, [28] 은 'J. S. Sakamoto' 로 적혀 있다.
> **계보**: MLIP 틀은 같은 그룹의 Kim et al. *J. Chem. Phys.* 2022, 156, 221101 ([66]) 이고, 비정질 · 표면 6 종 slab 은 Dive et al. *Phys. Chem. Chem. Phys.* 2024, 26, 13762–13772 ([46]) 에서 가져왔다. 반대 결론을 낸 선행은 Monismith 계열 ([34] · [47] · [48]) 로, 단축 하중이 일으키는 c→t 변태를 '강인화 (toughening)' 로 봤다.
> 🎤 관련 발표: 이 호출에서는 `litdb/talks/*` 대기열을 볼 수 없었다. 메인 세션이 확인한다.

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

값 표지:
- [인쇄] = 본문 · 캡션 · 그림 안 글자로 인쇄된 값.
- [판독] = 크롭 그림의 화소 위치를 가장 가까운 두 눈금으로 보간한 값 (figure-read ≈ 와 같은 뜻 · 오차를 같이 적는다).
- [판독 · 쪽 그림] = 크롭이 없어 PDF 쪽 그림에서 읽은 값 (해상도가 낮다).
- [카드 산술] = 위 값들로 내가 계산한 값 (식을 같이 적는다).
- [미확인] = 받은 원문 (본문 11 쪽) 에 없는 값. SI 에 있다고 원문이 말한 값도 SI 를 받지 않았으므로 여기에 든다.

부류 표지 (🔨 취성 파괴 절 규칙 — 서로 다른 부류의 값을 같은 줄에 두지 않는다):
- 〔계산 · 이상 표면〕 = MLMD 300 K 표면 에너지 γ.
- 〔계산 · Griffith 환산〕 = γ · E · ν 로 환산한 K_IC.
- 〔계산 · 동역학 MD〕 = 균열 MD 의 정성 순위 · 응력 이력.
- 〔실측〕 = 원문에 실측 G_c · K_IC 값은 없다.

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| **MLIP — 학습 자료** | 선행 [66] 과 같은 틀이다: 신경망 은닉층 2 개 × 20 노드, Behler–Parrinello 동경 · 각 대칭 함수, 같은 최적화 알고리즘. 기존 자료 5466 구조에 표면 자료를 더했다: (001) Li 종단면 1540 개 (300–3000 K) + (111) Zr 종단면 975 개 (800–1600 K) → 총 7981 구조. AIMD 궤적에서 50 fs 이상 간격으로 표본을 뽑았다. 표면 무질서화 · 비정질화 · '밀도의 큰 감소' 를 일부러 포함했다. DFT · AIMD 설정 (범함수 · 컷오프 · k 점) 은 SI S-III 에 있다. | 신경망 구조 · 자료 수 [인쇄] p.890 · 합 5466 + 1540 + 975 = 7981 [카드 산술 · 일치] · DFT 설정 [미확인] (SI S-III) · MLIP 코드 이름 [미확인] (본문에 없다) · 기존 5466 구조에 Li 결핍 배열이 들어 있는지 [미확인] |
| **MLIP — 검증 (에너지 · 힘)** | 100 ps MLMD 궤적에서 1 ps 마다 표본을 뽑아 DFT 와 비교했다 (Fig. S5). 입방 LLZO (2000 K NVT · 1800 K NPT): < 1.6 meV/atom, 0.11 eV Å⁻¹. 비정질 LLZO (3000 K NVT · 2000 K NPT): 4.6 meV/atom, 0.17 eV Å⁻¹. slab 6 종: < 8.4 meV/atom, 0.19 eV Å⁻¹. 학습하지 않은 표면 ((110) 종단 3 종 · (111) Li 종단) 도 안정하게 MD 를 돌렸다 (Fig. S6). 2000 K slab 이 녹아 진공을 채우며 부피가 최대 73.7 % 늘어나는 경우도 예측했다. | RMSE · 73.7 % [인쇄] p.890 · Fig. S5 · S6 [미확인] (SI) |
| **MLIP — 검증 (구조 · 진동 · 확산 · 상전이 · 파괴)** | RDF: 입방 1273 K +3 % 정수압 변형 · 비정질 3000 K +10 % 에서 AIMD 와 거의 같고, 고전 MD (CMD) 는 다르다 (Fig. S7). t↔c 상전이 온도 ≈900 K, 실측 918 K ([67]) (Fig. S8). VDOS · Li 확산도가 AIMD 와 가깝다 (Fig. S9 · S10). 실온 파워 스펙트럼이 실측 Raman ([68]) 과 맞는다 (Fig. S12). 표면 가장자리 균열에서 MLMD 는 날카롭고 매끈하게 진행했고, 고전 퍼텐셜 ([69]) 은 표면이 비정상으로 재구성되고 균열 끝이 무뎌져 진행하지 않았다 (Fig. S11 · Movie SIII). | 900 K · 918 K [인쇄] p.891 · 그림 S7–S12 [미확인] (SI) |
| **탄성 재현** | ML: B 102.6 · G 60.0 · E 150.6 GPa · ν 0.26. DFT ([66]): 114.7 · 65.2 · 164.5 GPa · 0.26. RUS 실측 ([28] · Li6.24La3Zr2Al0.24O11.98 · 298 K): 102.8 ± 0.3 · 59.6 ± 0.1 · 149.8 ± 0.4 GPa · 0.257 ± 0.002. ML 탄성의 계산 조건 (상 · 온도 · 방법) 은 '선행 [66] 참고' 로만 적혀 있다. 정수압 곡선 Fig. 1b 의 초기 할선은 ≈100 GPa 이다. | 값 [인쇄] p.891 · ML/DFT 비 B 0.89 · G 0.92 · E 0.92, ML/RUS 비 1.00 · 1.01 · 1.01 [카드 산술] · 등방 관계 E = 9BG/(3B+G) 는 세 열 모두 맞는다 [카드 산술] · 할선 [판독 + 카드 산술] §3b · ML 탄성의 온도 · 상 [미확인] |
| **표면 에너지 재현** | 정의 γ = (E_surface − E_bulk)/2A. ASE 로 slab 을 만들고, 300 K 에서 NVE + Langevin 열욕으로 0.2 ns 풀었다. 마지막 5 ps 동안 50 fs 마다 에너지를 표본했다. 세 변종의 γ · 방향별 E · ν 는 Table S1 에 있다. **DFT γ 와 ML γ 의 대조는 본문에 없다.** | 프로토콜 [인쇄] p.891 · γ 값 · 면 지수 [미확인] (Table S1) · 5 ps / 50 fs = 100 표본 [카드 산술] · K_IC 에서 거꾸로 구한 γ ≈ 0.85 J m⁻² [카드 산술 · 가정 E = 150.6 GPa · ν = 0.26] §3b |
| **균열 모형 — 셀 · 원자 수** | 셀 78.7 nm (x ∥ [100]) × 39.3 nm (y ∥ [001]) × 1.3 nm (z). 가운데 균열은 2 nm (x) × 0.2 nm (y) 직육면체의 원자를 지워 만들었고, 조성을 보존하며 c · t 에서 같은 원자 묶음을 지웠다. 모든 방향 PBC. 원자 수는 인쇄돼 있지 않다. | 치수 [인쇄] Fig. 1a 그림 글자 · p.891 · 60 × 30 × 1 입방 단위포 [카드 산술 78.7/1.3112 = 60.0 · 39.3/1.3112 = 30.0] · 원자 ≈ 3.46 × 10⁵ [카드 산술 1800 × 192] · 2a/W = 0.025 [카드 산술] |
| **균열 모형 — 하중 · 변형 속도 · 온도 · 시간** | 평형: 0 K 켤레 기울기 → 300 K NPT (Nose–Hoover · 등방 0 압) 40 ps → 균열을 넣고 NPT 100 ps. 하중은 **정적** 부피 팽창 6.4 % (= 축마다 2.1 % 인장) 이고, 변형 속도는 없다 ('eliminating rate effects'). 이어서 NVT 300 K. dt 0.5 fs. 대조 하나 = 0 K c-LLZO. 단축 시험은 [001] · 4 × 10⁸ s⁻¹ · NPT 300 K (옆 두 방향 0 압). 반복 (시드 · 배열 수) 은 언급이 없다. | [인쇄] p.885 · p.891 · 1.021³ = 1.0643 [카드 산술] · 모사 길이 ≥70 ps [판독 Fig. 1c 가로축] · t-LLZO 80 ps 스냅샷 [인쇄 Fig. 2b 그림 글자] · 단축 ±8 % 까지 200 ps [카드 산술 0.08 / 4×10⁸] · 반복 [미확인] |
| **K 또는 응력–변형 판독법** | 원문은 MD 에서 K 를 뽑지 않았다 (J 적분 · 변위장 맞춤이 없다). 판독 방법은 다섯 가지다. ① 전역 σ_xx · σ_yy · σ_zz 시간 이력의 stage I (고원) → stage II (하강) 시점 (Fig. 1c). ② Zr–O 배위 파괴 속도 (Fig. 2). ③ 국부 장 지도 (Fig. 3 · 4). ④ Griffith K_IC = √(2γE/(1 − ν²)) 환산 (Table S1 값 사용). ⑤ 정수압 P–ΔV/V 곡선 (하중 결정 · 곡선 아래 면적 = 흡수한 일) 과 단축 ± 곡선의 고원 (= 상변태 신호). | 방법 [인쇄] p.885–888 · 가한 K_I ≈ 0.31 MPa m^0.5 ≈ 0.6 K_IC(Griffith) [카드 산술 · §3b] — 원문에는 없다 |
| **Li 결핍 → 입방 안정 → 파괴 지연** | Bain 경로 자유 에너지 (Fig. 5a, 300 K): Li7.0 은 정방 (c/a = 0.96) 이 최소이고 입방은 준안정이다 (c→t 장벽 ~2 · t→c ~40 kJ mol⁻¹). Li6.3 은 입방이 최소다. 단축 시험 (Fig. 5b) 에서 Li6.3 은 변태 고원이 없다. 균열 MD 에서는 stage I 가 길고 (Fig. 1c), ZrO6 파괴가 느리며 (Fig. 2c), Li 질서화가 늦다 (Fig. 4a3 · a4 · c2 · Fig. S4). | 장벽 [인쇄] p.888 · 입방 준안정 최소 ≈0.35 eV/f.u. [판독 · 쪽 그림] · stage II 시작 c-LLZO ≈22 ps · Li6.3 ≈31 ps → 지연 ≈5–11 ps (성분마다) [판독 Fig. 1c] · Fig. S4 [미확인] |
| **정방정 도메인의 불일치 변형** | 균열 옆에 생긴 정방 도메인은 '파괴면 법선 방향 격자 수축' 을 갖고, 정합 불일치 변형이 균열 끝에 인장을 더한다 (양의 되먹임). 근거는 **도식 (Fig. 5c) 뿐이다.** 불일치로 생긴 응력 · K · 에너지 해방률의 계산은 원문에 없다. | 300 K 격자상수 [인쇄] p.891 → ε_c = −2.75 % · ε_a = +1.33 % · 변태 부피 −0.14 % [카드 산술] · 정량 기여 = 원문에 없음 |
| **우리 UMA 로 LPSCl 균열 MD 를 짤 때 옮길 설정** | §12 ③–⑥ 에 목록으로 정리했다: 벽개면 3 방위 사전 시험 · 가운데 슬릿 (조성 보존) · 무결함 정수압 곡선의 선형 끝 직전에서 정적 3 축 변형 · NVT · 0 K 대조 · σ_ii(t) · 골격 배위 · 부격자 CNA · 국부 c/a · 부피 변형 · 원자 virial · Li 엔트로피 지문. 고칠 점도 있다: 두께 ≥ 2 단위포, y 높이를 키워 변태 띠가 PBC 에 닿지 않게, 반복 시드. | 원문 설정 [인쇄] p.891 · 고칠 점은 내 제안 (§10) |
| **SI 영상** | **안 봤다.** 본문 설명만 옮긴다. Movie SI = 세 방위 사전 균열 벤치마크 (p.885). Movie SII = Li6.3 의 Li 재정렬 '전체 동역학' (p.888). Movie SIII = 표면 가장자리 균열의 MLMD 대 고전 퍼텐셜 대조 (p.891). | [인쇄] 본문 언급만 |
| **분류** | litdb W_ad (DEM-DFT) 갈래의 '🔨 취성 파괴 · 벽개 · 입계 분리' 절에 넣는다. 부류는 셋으로 가른다: 〔계산 · 이상 표면〕 γ (값 [미확인] · Table S1) · 〔계산 · Griffith 환산〕 K_IC 0.522–0.532 MPa m^0.5 · 〔계산 · 동역학 MD〕 순위 t ≫ Li6.3 > c. 〔실측〕 K_IC · G_c 는 **원문에 없다** (압입 시험 [26]–[31] 을 인용만 하고 값은 적지 않았다). | §3b |

---

## 1. 한 줄 요약

LLZO 전용 MLIP (Behler–Parrinello 신경망 · 표면 + 비정질 학습) 로 약 3.5 × 10⁵ 원자 균열 MD 를 돌렸다. 입방 LLZO (Li7) 에서는 균열 옆의 3 축 (또는 2 축) 응력이 **국부 입방 → 정방 변태 + Li 재정렬** 을 수십 ps 안에 일으키고, 그 정방 도메인의 균열면 법선 방향 수축 (불일치 변형) 이 균열을 더 미는 '양의 되먹임' 을 만든다고 저자들은 주장한다. 이 주장은 Fig. 3 · 4 의 공간 일치와 Fig. 5c 도식에 기댄다.

Li 를 10 % 빼면 (Li6.3) 입방이 자유 에너지 최소가 되어 변태와 파괴가 늦어진다. Griffith 환산 K_IC 는 세 변종 모두 ≈0.52–0.53 MPa m^0.5 로 같은데, 동역학 MD 순위는 t-LLZO ≫ c-Li6.3 > c-LLZO 로 크게 갈린다. 이것이 '선형 탄성 (γ 기반) 가정으로는 LLZO 파괴를 못 맞춘다' 는 논지다. 우리에게는 ① **γ · W 기반 Griffith 환산과 동역학 파괴 저항이 다른 부류라는 사례**, ② MLIP 균열 MD 의 검증 · 설정 · 분석 틀로 값어치가 있다.

---

## 2. 메타 / 동기 / 질문

| 저자 | 저널 / 년 | DOI | 조성 | 연구 유형 |
|---|---|---|---|---|
| Yuan · Kim · Wang · Feng · Heo · Wood · Wan (LLNL) | *EES Batteries* 2026, 2, 883–893 | 10.1039/d6eb00053c | c-Li7La3Zr2O12 · c-Li6.3La3Zr2O12 · t-Li7La3Zr2O12 | MLIP-MD (+ 학습용 DFT / AIMD · SI) |

**동기 (p.883–884)**
- 사용 중 LLZO 의 균열과 Li 덴드라이트 관통이 단락 · 고장을 부른다 ([10]–[13]).
- 양극 부피 변화 ([14]), 계면 산화환원에 따른 아임계 균열 · 피로 ([15] · [16]), 적층압 ([17]–[20]), 입계 Li 축적 등 국부 화학 불균일 ([21]–[23]) 이 겹친다.
- 기존 연구의 범위는 이렇다:
  - 취성의 측정은 압입 시험 ([26]–[31]) 이나 Griffith 모형 ([32]–[34]) 으로 했다.
  - Yu · Siegel 은 입계에서 탄성이 무르게 됨을 보였다 ([35]).
  - Fincher et al. 은 operando 현미경 + 동적 기계 하중으로 단락을 막는 잔류 응력을 정량했다 ([13]).
  - Athanasiou et al. 은 광탄성으로 Ta 도핑 LLZO 의 덴드라이트 끝 응력장을 그렸다 ([36]).
  - 이 연구들의 한계는 원문이 이렇게 적는다: "However, they did not resolve the fundamental atomistic driving forces for fracture initiation, nor did they investigate coupled chemomechanical effects that may critically contribute to crack propagation." (p.884)
- 상 다형성 (p.884):
  - 입방 Ia-3d 는 Li 가 24d (사면체) · 96h (뒤틀린 팔면체) 에 무작위 · 부분 점유하고, 실온 전도도가 10⁻⁴–10⁻³ S cm⁻¹ 이다 ([40] · 소환값).
  - Ga · Al 도핑이나 외부 응력으로는 비중심대칭 입방 I-43d 가 된다 ([38] · [39]).
  - 정방 I41/acd 는 실온에서 열역학적으로 더 안정하다. Li 가 8a · 16f · 32g 를 가득 채우고, ZrO6 골격이 약간 기울며, 전도도는 두 자릿수 낮다.
  - Li 화학량론이 상 안정에 민감하다: 순환 중 국부 Li 고갈 · 축적 ([37]), 볼밀링 · 소결 · 압착에 의한 Li/공공 질서화 ([42]).
- 선행의 대립 (p.884):
  - Monismith et al. 은 단축 하중 c→t 변태가 Li 수송을 해치지만 ([47] · [48]) 다결정 LLZO 의 파괴 저항을 높이는 **강인화 기구** 라고 봤다 ([34]).
  - Hong et al. 은 Li 과잉 상태의 기계 연마가 입방 · 정방 혼합 표면층을 만들고, 이 층이 Li 관통 · 조기 단락에 취약하다고 봤다 ([37]).

**질문**: LLZO 다형 사이의 상대 안정성이 파괴 저항과 화학-기계 결합을 어떻게 지배하나? 변종 셋 (c-Li7 · c-Li6.3 · t) 을 같은 기하 · 같은 균열 · 같은 변형장으로 비교한다 (p.884).

---

## 3. 핵심 수치 총정리 ★

### 3a. 모형 · 셀 · 하중 (균열 MD)

| 항목 | 값 | 표지 · 위치 |
|---|---|---|
| 셀 x × y × z | 78.7 nm × 39.3 nm × 1.3 nm | [인쇄] Fig. 1a 그림 글자 |
| 축 | x ∥ [100] · y ∥ [001] (z = [010] — 남은 축) | [인쇄] Fig. 1a · Fig. 3a 그림 글자 ('Y // [001]', 'X // [100]') |
| 입방 단위포 수 | 60 × 30 × 1 | [카드 산술] 78.7/1.3112 = 60.0 · 39.3/1.3112 = 30.0 · 1.3/1.3112 ≈ 1 (a = 13.112 Å [인쇄] p.891) |
| 원자 수 (c-LLZO) | ≈ 345 600 (균열 자리 ≈45 원자 제외 전) | [카드 산술] 1800 단위포 × 192 (= 8 f.u. × 24) · 균열 자리 = 0.52 nm³ × 85.2 nm⁻³ · 원문 값 [미확인] |
| 원자 수 (c-Li6.3) | ≈ 335 500 | [카드 산술] Li 100 800 의 10 % = 10 080 제거 |
| t-LLZO 셀 | Fig. 1a 는 'c-LLZO, t-LLZO' 를 한 그림에 표기했다. 단위포 수가 같고 c ∥ y 이면 79.7 × 38.3 × 1.33 nm | 표기 [인쇄] · [카드 산술] (60 × 13.287 Å · 30 × 12.751 Å) · 실제 [미확인] |
| 균열 | 가운데 직육면체 2 nm (x) × 0.2 nm (y), z 관통, 조성 보존 | [인쇄] p.891 · Fig. 1a |
| 균열 비 | 2a/W = 0.025 · 반길이 a = 1 nm · 길이/폭 = 10 | [카드 산술] |
| 방위 | {100} 벽개 (사전 시험 3 방위 중 선호면). 표기가 본문과 캡션에서 엇갈린다 (§14-1) | [인쇄] p.885 |
| 경계 | 모든 방향 PBC | [인쇄] p.885 · p.891 |
| 하중 | 정적 부피 팽창 6.4 % = 축마다 2.1 % 인장 | [인쇄] p.885 · p.891 · 1.021³ − 1 = 6.43 % [카드 산술 · 일치] |
| 하중 직후 먼 장 응력 (c-LLZO) | σ_xx ≈ 5.60 · σ_yy ≈ 5.50 · σ_zz ≈ 5.70 GPa | [판독] Fig. 1c1–c3 · 눈금 0.5 GPa · ±0.1 GPa |
| 하중 직후 (t-LLZO) | σ_xx ≈ 5.80 · σ_yy ≈ 5.52 · σ_zz ≈ 5.78 GPa | [판독] Fig. 1c · ±0.05 GPa. x · z 가 같고 y 만 낮다 → t-LLZO 의 c 축 ∥ y (= 균열 법선) 로 추론 [카드 산술 · 추론] |
| 온도 · 앙상블 | 파괴 = NVT 300 K · 대조 = 0 K c-LLZO (방법은 [미확인]) | [인쇄] p.891 · p.886 |
| 평형 | 0 K 켤레 기울기 → NPT 300 K 등방 0 압 40 ps (Nose–Hoover) → 균열을 넣고 NPT 300 K 100 ps | [인쇄] p.891 |
| dt | 0.5 fs | [인쇄] p.891 |
| 모사 길이 | ≥ 70 ps (Fig. 1c 가로축 끝) · t-LLZO 는 80 ps 스냅샷이 있다 | [판독] Fig. 1c · [인쇄] Fig. 2b '80 ps' |
| 변형 속도 (파괴) | 없음 — 정적 단계 변형 | [인쇄] p.885 |
| 반복 | 언급 없음 (변종마다 궤적 하나로 보인다) | [미확인] |

### 3b. 기계 물성 — 부류별로 가름

| 부류 | 물성 | 값 | 조건 | 표지 · 위치 |
|---|---|---|---|---|
| 〔계산 · MLIP 탄성〕 | B · G · E · ν | 102.6 · 60.0 · 150.6 GPa · 0.26 | LLZO (상 · 온도는 [66] 참고 — [미확인]) | [인쇄] p.891 |
| 〔계산 · DFT 탄성 · 소환값〕 | B · G · E · ν | 114.7 · 65.2 · 164.5 GPa · 0.26 | [66] (범함수 [미확인]) | [인쇄] p.891 |
| 〔실측 · RUS · 소환값〕 | B · G · E · ν | 102.8 ± 0.3 · 59.6 ± 0.1 · 149.8 ± 0.4 GPa · 0.257 ± 0.002 | Li6.24La3Zr2Al0.24O11.98 · 298 K ([28]) | [인쇄] p.891 |
| 〔카드 산술〕 | ML/DFT · ML/RUS | B 0.89 · G 0.92 · E 0.92 / B 1.00 · G 1.01 · E 1.01 | — | 나눗셈 |
| 〔카드 산술〕 | 등방 관계 | E = 9BG/(3B+G) → ML 150.6 · DFT 164.4 · RUS 149.8 (모두 일치) · ν = (3B−2G)/(2(3B+G)) → 0.255 · 0.261 · 0.257 | — | 세 열 내부 정합 |
| 〔계산 · 동역학 MD · 정수압 강도〕 | 정수압 인장 최대 | t-LLZO ≈7.75 GPa @ ≈15–16 % · c-LLZO ≈7.6 @ ≈17 % · c-Li6.3 ≈7.4 @ ≈18 % | 무결함 · 300 K | [판독] Fig. 1b · 눈금 1 GPa · 5 % · ±0.1 GPa · ±1 % |
| 〃 | 6.4 % 에서 | t ≈5.85 · c ≈5.6 · Li6.3 ≈5.3 GPa | 〃 | [판독] Fig. 1b · ±0.15 GPa |
| 〃 | 40 % 에서 | t ≈5.6 · c ≈5.5 · Li6.3 ≈5.3 GPa | 〃 | [판독] Fig. 1b |
| 〃 | 초기 할선 | 세 곡선이 ≈4 % 에서 ≈4 GPa 를 함께 지난다 → ≈100 GPa | 〃 | [판독 + 카드 산술] · ±10 % · ML B = 102.6 [인쇄] 과 같은 크기 |
| 〔계산 · 이상 표면〕 | γ (세 변종) | 값 없음 (Table S1) | 300 K MLMD · 면 지수 [미확인] | [미확인] |
| 〔계산 · Griffith 환산〕 | K_IC = √(2γE/(1−ν²)) | c-LLZO 0.525 · c-Li6.3 0.522 · t-LLZO 0.532 MPa m^0.5 | Table S1 의 γ · 방향 E · ν | [인쇄] p.888 (인쇄 단위 표기는 'MPa m−0.5' — §14-4) |
| 〔카드 산술 · Griffith 역산〕 | 2γ · γ | 2γ = K²(1−ν²)/E ≈ 1.71 J m⁻² → γ ≈ 0.85 J m⁻² (c-LLZO) · 같은 E 로 세 변종 0.84–0.88 | **가정** E = 150.6 GPa (ML 등방 평균) · ν = 0.26. 원문이 쓴 '방향 E' 와 다를 수 있다 | 내 계산 · 원문 값 아님 |
| 〔계산 · 동역학 MD〕 | 파괴 저항 순위 | t-LLZO ≫ c-Li6.3 > c-LLZO | 6.4 % 정적 · 300 K · ≤ 80 ps | [인쇄] p.888 |
| 〔카드 산술 · 가한 K〕 | K_I ≈ σ_yy √(πa) | ≈ 0.31 MPa m^0.5 (≈ 0.59 × Griffith K_IC) | σ_yy ≈ 5.5 GPa [판독 Fig. 1c2] · a = 1.0 nm [인쇄 p.891] · 무한판 근사 (2a/W = 0.025 라 유한폭 보정 < 0.1 %) · nm 균열이고 슬릿 폭 0.2 nm 라 LEFM 적용은 거칠다 | 내 계산 · 원문 값 아님 |
| 〔실측〕 | K_IC · G_c | 원문에 없음 (압입 시험 [26]–[31] 인용만) | — | — |

### 3c. 응력–시간 이력 (Fig. 1c · 크롭으로 봄)

판독 방법: 크롭 화소 → 세로 눈금 0.5 GPa · 가로 눈금 10 ps 보간. 오차 ±0.1 GPa · ±2 ps.

| 패널 · 성분 | 계열 | 시작 | 고원 끝 / 하강 시작 | 중간 통과 | 끝 · 특징점 |
|---|---|---|---|---|---|
| c1 σ_xx ([100], 균열 길이 방향) | t-LLZO | ≈5.80 | 하강 없음 (잡음 ±0.02) | — | ≈5.80 |
| | c-LLZO (0K) | ≈5.65 | 하강 없음 | — | ≈5.65 |
| | c-LLZO | ≈5.60 (≈20 ps 에 ≈5.65 로 조금 오름) | ≈22 ps | 4.5 GPa @ ≈35 ps · 어깨 ≈3.45 @ ≈47 ps | 최소 ≈3.18 @ ≈57 ps · 작은 혹 ≈3.3 @ ≈63 ps · ≈3.15 @ 70 ps |
| | c-Li6.3 | ≈5.60 → ≈5.67 @ ≈22 ps | ≈30 ps | 4.5 @ ≈44 ps · 4.0 @ ≈50 ps | ≈3.15 @ ≈67–70 ps (c-LLZO 와 만난다) |
| c2 σ_yy ([001], 균열 법선) | t-LLZO · 0K | ≈5.52 · ≈5.52 (겹침) | 하강 없음 | — | ≈5.52 |
| | c-LLZO | ≈5.50 | ≈22 ps | 4.0 @ ≈33 ps · 3.0 @ ≈37 ps | 축 아래 (2.0) 로 나감 @ ≈42 ps |
| | c-Li6.3 | ≈5.50 → 최대 ≈5.65 @ ≈20–25 ps (원문 'in-plane stress buildup') | ≈31 ps | 4.0 @ ≈43 ps · 3.0 @ ≈48 ps | 2.0 @ ≈57–58 ps |
| c3 σ_zz ([010], 두께 = 균열 앞 방향) | t-LLZO · 0K | ≈5.78 · ≈5.73 | 하강 없음 | — | — |
| | c-LLZO | ≈5.70 | 고원 없이 완만히 하강 (≈5.27 @ 20 ps) — 원문 '[010] 은 단조 감쇠' 와 맞는다 | 4.5 @ ≈32 ps · 3.5 @ ≈40 ps | 최소 ≈2.6 @ ≈56 ps · 혹 ≈2.7 @ ≈63 ps · ≈2.55 @ 70 ps |
| | c-Li6.3 | ≈5.70 | 완만 (≈5.28 @ 20 ps · ≈5.1 @ 30 ps) | 4.5 @ ≈37–38 ps · 3.5 @ ≈44–45 ps | ≈2.55 @ ≈70 ps |

**지연 [카드 산술]** (같은 응력 수준을 지나는 시점의 차):
- σ_xx 4.5 GPa: ≈9–10 ps.
- σ_yy 4.0 GPa: ≈10 ps.
- σ_zz 4.5 GPa: ≈5 ps.
- stage II 시작: c-LLZO ≈22 ps → Li6.3 ≈30–31 ps (≈9 ps).

원문은 지연을 숫자로 적지 않았다.

### 3d. 상 안정 · 자유 에너지 (Fig. 5a · p.888 · 쪽 그림으로 봄 (크롭 아님))

| 항목 | 값 | 표지 · 위치 |
|---|---|---|
| t-LLZO c/a | 0.96 | [인쇄] p.887 · p.888 · 12.751/13.287 = 0.9597 [카드 산술 · 일치] |
| 300 K 격자상수 | 입방 a = 13.112 Å · 정방 a = b = 13.287 Å, c = 12.751 Å | [인쇄] p.891 |
| 변태 고유변형 (입방 기준) | ε_c = −2.75 % · ε_a = +1.33 % (두 축) · 부피 −0.14 % | [카드 산술] 12.751/13.112 − 1 · 13.287/13.112 − 1 · (13.287² × 12.751)/13.112³ − 1 |
| c→t 장벽 (Li7.0) | ~2 kJ mol⁻¹ ≈ 0.021 eV/f.u. | [인쇄] p.888 · 환산 ÷ 96.485 [카드 산술 · mol = f.u. 로 가정] |
| t→c 장벽 (Li7.0) | ~40 kJ mol⁻¹ ≈ 0.41 eV/f.u. | [인쇄] p.888 · [카드 산술] |
| Li7.0 입방 준안정 최소 (검은 점선 포물선) | E ≈ 0.35 eV/f.u. @ c/a ≈ 1.00 (≈ 34 kJ mol⁻¹ — '~40' 과 '~' 범위 안에서 맞는다) | [판독 · 쪽 그림] ±0.03 eV · [카드 산술] 0.35 × 96.485 |
| Li7.0 전역 최소 | c/a ≈ 0.958–0.962 · E = 0 | [판독 · 쪽 그림] |
| Li7.0 끝점 | E ≈ 0.63 @ c/a ≈ 0.932 · ≈ 1.17 @ ≈ 1.033 | [판독 · 쪽 그림] ±0.05 |
| Li6.3 최소 | c/a ≈ 1.00 (≈ 0.998–1.005) · E = 0 · 정방 쪽 곁최소 안 보임 | [판독 · 쪽 그림] |
| Li6.3 끝점 | E ≈ 0.98 @ c/a ≈ 0.952 · ≈ 0.45 @ ≈ 1.037 | [판독 · 쪽 그림] ±0.05 |
| 300 K 열에너지 대비 | RT = 2.49 kJ mol⁻¹ → c→t 장벽 ≈ 0.8 RT (f.u. 당) | [카드 산술] — 4×4×4 셀 전체가 균일하게 넘으려면 512 f.u. × 0.021 ≈ 10.6 eV 라, 균일 변태가 아니라 국부 핵생성이 필요하다 |
| t↔c 전이 온도 | ML ≈ 900 K (Fig. S8) · 실측 918 K ([67]) | [인쇄] p.891 → ML 퍼텐셜에서 300 K 의 c-Li7.0 은 '과냉된 준안정' 상태다 [추론] |

### 3e. MLIP 정확도 (Fig. S5 · p.890 · SI 그림은 안 봄)

| 대상 | 조건 | 에너지 RMSE | 힘 RMSE | 표지 |
|---|---|---|---|---|
| 입방 LLZO | 2000 K NVT · 1800 K NPT | < 1.6 meV/atom | 0.11 eV Å⁻¹ | [인쇄] p.890 |
| 비정질 LLZO | 3000 K NVT · 2000 K NPT | 4.6 meV/atom | 0.17 eV Å⁻¹ | [인쇄] p.890 |
| slab 6 종 ([46]) | — | < 8.4 meV/atom | < 0.19 eV Å⁻¹ | [인쇄] p.890 |
| 학습 밖 표면 | (110) 종단 3 종 · (111) Li 종단 | 안정 MD (Fig. S6) | — | [인쇄] p.890 · 수치 [미확인] |
| 밀도 감소 | 2000 K slab 이 녹아 진공을 채움 · 부피 최대 +73.7 % | — | — | [인쇄] p.890 |

### 3f. 문헌에서 가져온 값 (소환값 — 이 논문이 잰 것 아님)

- 입방 LLZO 실온 전도도 10⁻⁴–10⁻³ S cm⁻¹ ([40] · p.884) · 정방은 '두 자릿수' 낮다 (p.884 · 출처 표기 없음).
- t↔c 전이 918 K ([67] · p.891).
- RUS 탄성 102.8 · 59.6 · 149.8 GPa · 0.257 (Li6.24 Al 도핑 · 298 K · [28] · p.891).
- DFT 탄성 114.7 · 65.2 · 164.5 GPa · 0.26 ([66] · p.891).

---

## 4. 계산 방법 — 같은 축을 흉내 낼 때 필요한 조건 전부 ★

실험 재료 (제조사 · 등급 · 입자 크기) 는 없다 — 순수 계산 논문이다.

### 4a. MLIP 개발 (p.890)

- 틀: 선행 [66] 과 같다. 신경망 은닉층 2 × 20 노드, 최적화 알고리즘 같음, Behler–Parrinello 동경 · 각 대칭 함수.
  - 구현 코드 이름 [미확인].
  - 대칭 함수 컷오프 · 개수 [미확인] (선행 [66] 참고로 미룸).
- 자료:
  - 기존 5466 구조 (구성 [미확인]).
  - (001) Li 종단 slab AIMD 300–3000 K → 1540 구조.
  - (111) Zr 종단 slab AIMD 800–1600 K → 975 구조.
  - 합 7981.
  - 표본 간격 '50 fs 이상'.
- DFT · AIMD (범함수 · PAW · 컷오프 · k 점 · 앙상블 · 길이): SI S-III → [미확인].
- 원문: "The dataset explicitly includes surface disordering and amorphization with a significant decrease in density, which can occur during the process of crack initiation and propagation." (p.890)

### 4b. 검증 (p.890–891)

- 에너지 · 힘 RMSE (§3e): 100 ps MLMD 궤적, 1 ps 마다 표본.
- 전이성: 학습하지 않은 표면 4 종, 녹은 slab 의 밀도 범위.
- RDF (Fig. S7): 입방 1273 K +3 % 정수압 변형 · 비정질 3000 K +10 %. MLMD ≈ AIMD 이고, CMD 는 다르다.
- t↔c 전이 ≈ 900 K (Fig. S8) 대 실측 918 K.
- VDOS · Li 확산도 (Fig. S9 · S10): 입방 · 비정질에서 MLMD ≈ AIMD.
- 탄성 (§3b), 실온 파워 스펙트럼 대 실측 Raman (Fig. S12).
- 파괴 대조 (Fig. S11 · Movie SIII): 표면 가장자리 균열 + 일정 인장 변형.
  - MLMD 는 [100] 방향 · (010) 면을 따라 날카롭고 매끈하게 진행했다.
  - 고전 퍼텐셜 ([69] Klenk & Lai) 은 표면이 비정상으로 재구성되고 균열 끝이 무뎌져 진행하지 않았다.

### 4c. 무결함 시료 (p.891)

- 단위포: 선행 DFT ([66]) 구조.
  - 입방의 Li 부분 점유를 어떻게 정했는지 (배열 · SQS · 열거) [미확인] — 단일 배열로 보인다.
- LAMMPS ([70]) · 0 K 켤레 기울기 → NPT 300 K 등방 0 압 40 ps (Nose–Hoover 열욕 · 압력욕) · PBC · dt 0.5 fs.
- 300 K 격자상수: §3d.

### 4d. 균열 · 파괴 (p.891)

- 가운데 직육면체 (2 nm 길이 × 0.2 nm 폭, x–y 면) 의 원자를 모두 지운다. 조성을 보존하고, c · t 에서 같은 원자 묶음을 지운다.
- NPT 300 K 0 압 100 ps.
- Li6.3: '풀린 c-LLZO 시료' 에서 Li 10 at% 를 무작위로 지운다 (한 배열 · 전하 보상 없음).
- 평형 뒤 6.4 % 부피 팽창 (= 축마다 2.1 %) → NVT 300 K.
- 균열 방위 표기의 불일치는 §14-1.
- 0 K 대조의 실행 방식 (MD 인지 최소화인지) [미확인].

### 4e. 정수압 · 단축 시험

- 정수압 (Fig. 1b): 무결함 c-LLZO · t-LLZO (그림에는 Li6.3 도 있다) 를 등방 팽창 0–40 %.
  - 변형 속도 · 셀 크기 · 앙상블 [미확인] (Methods 에 이 시험 절이 없다).
- 단축 (Fig. 5b · p.891): 무결함 세 변종 · [001] · 공학 변형 속도 4 × 10⁸ s⁻¹ · NPT 300 K, 옆 [100] · [010] 은 0 압, [001] 로 연속 변형.
  - 셀 크기 [미확인].

### 4f. 표면 에너지 (p.891)

- γ = (E_surface − E_bulk)/2A. E_surface = 표면 둘을 가진 slab 의 총 에너지, E_bulk = 완전 주기 bulk, A = 한 면의 넓이.
- ASE ([71]) 로 slab 을 만들고, 300 K NVE + Langevin 열욕으로 0.2 ns 풀었다. 마지막 5 ps 에서 50 fs 마다 표본했다.
- 면 지수 · slab 두께 · 진공 [미확인].

### 4g. 자유 에너지 (p.891)

- 비평형 열역학 적분, Frenkel–Ladd 방식 (Freitas et al. [72]) · '절대 자유 에너지' ([52]).
- Bain 경로: c 를 계통적으로 바꾸고, 단계마다 a · b 를 풀어 총 에너지를 최소화한다.
- 4 × 4 × 4 초격자: Li7.0 12 288 원자 · Li6.3 11 939 원자 (§14-3).
- t_switch = t_equil = 5 ps.
- 300 K 에서 Li 가 확산해 Einstein 결정 기준의 특성 진동수가 하나로 정해지지 않는다. 그래서 각 평형 창의 마지막 0.5 ps MSD 로 유효 용수철 상수를 정했다 (원문 표기 t_total = t_equil + 0.5 × t_switch).
- 오차 막대 · 독립 반복 [미확인].

### 4h. 분석 (§11 에 상세)

- 전역 σ_ii(t).
- Zr–O 배위 (ZrO6/5/4).
- Zr 부격자 adaptive CNA ([49] · [50]).
- 국부 c/a: π_c/a = (1 + ε_yy)/(1 + ε_xx) — Zr 부격자의 원자 탄성 변형 텐서로 구한다 (SI S-I).
- 국부 부피 변형 (순간 격자상수).
- 원자 virial σ_yy (σ_xx · σ_xy 는 Fig. S2).
- Li 국부 엔트로피 지문 ([51] · SI S-II).

---

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5.1 벽개면 사전 시험 (Fig. S1 · Movie SI · p.885 · 그림 · 영상 안 봄)

- c-LLZO 에 세 방위로 사전 균열을 넣었다: (010)[001] · (1̄10)[110] · (01̄1)[111].
- "These dynamical simulations suggest that intragranular fracture in LLZO proceeds via brittle cleavage, with a strong preference for crack opening along the {100} plane." (p.885)
- 세 방위의 정량 비교 (임계 변형 · 시점) 는 본문에 없다 [미확인].

### 5.2 하중 결정과 응력 이력 (Fig. 1 · p.885 · 크롭으로 봄)

**Fig. 1a**
- 셀 78.7 × 39.3 nm, 두께 1.3 nm.
- 확대도: 2 nm × 0.2 nm 슬릿 · Li 보라 · La 하늘 · Zr 초록 · O 빨강.
- 하중 도식 문구: '6.4% volumetric tensile strain, Fully periodic boundary conditions.'

**Fig. 1b** (정수압 인장 – 부피 변화)
- 세 곡선이 ≈4 GPa 까지 겹친다 [판독].
- 6.4 % (점선) 에서 t ≈5.85 · c ≈5.6 · Li6.3 ≈5.3 GPa [판독 ±0.15].
- 최대는 t ≈7.75 @ ≈15–16 % · c ≈7.6 @ ≈17 % · Li6.3 ≈7.4 @ ≈18 % [판독].
- 이후 완만히 내려가 40 % 에서 ≈5.3–5.6 GPa.
- 저자 문장:
  - 6.4 % 는 "slightly below the yield point" 라고 했다. 그런데 그림의 최대는 15–18 % 이므로, 6.4 % 는 '선형 구간 끝' 쯤이다. 'yield point' 의 정의는 없다 (§14-6).
  - "Interestingly, the pristine samples behave nearly identically up to 6.4% volumetric strain, but introducing a crack flaw produces marked divergence." (p.885) — 판독으로는 6.4 % 에서 Li6.3 가 ≈0.3 GPa 낮다. '거의 같다' 는 ±5 % 수준의 표현이다.
  - "Although c-Li6.3La3Zr2O12 appears to absorb less mechanical work under hydrostatic expansion (smaller area under the curve in Fig. 1b), its crack propagation is delayed relative to c-LLZO (Fig. 1c), suggesting improved mechanical stability in the presence of pre-existing cracks." (p.885)

**Fig. 1c1–c3** (§3c 표)
- 관측 (원문): "The tetragonal phase (t-LLZO; blue curve) shows no stress drop over the entire simulation." · "cubic LLZO (c-LLZO; yellow curve) exhibits a two-stage response along [100] and [001]: stress plateaus for ∼20 ps (stage I) and then declines (stage II), whereas along [010] it decays monotonically." (p.885)
- 판독과 맞는다: c1 · c2 는 고원이 ≈22 ps 까지 가고, c3 는 처음부터 단조 감쇠한다.
- c-Li6.3 는 c1 · c2 에서 stage I 중에 응력이 오히려 ≈5.65–5.67 로 오른 뒤 ≈30–31 ps 에 내려간다.
- σ_yy (균열 법선) 만 2 GPa 아래로 풀린다. σ_xx · σ_zz 는 ≈3 · ≈2.6 GPa 에서 멈춘다 — 균열면이 xz 면이라 x · z 하중은 풀리지 않는 것과 맞다 [판독 + 해석].
- 0 K 대조 c-LLZO (청록) 는 c1 ≈5.65 · c2 ≈5.52 · c3 ≈5.73 GPa 수평이다. 70 ps 동안 균열이 나아가지 않는다.

### 5.3 Zr–O 결합 파괴 (Fig. 2 · p.885–886 · 크롭으로 봄)

- 색: ZrO6 (t-LLZO) 노랑 · ZrO6 회청 · ZrO5 빨강 · ZrO4 하늘. 축척 막대 1 nm.
- 개수는 [판독 · 눈으로 센 값 · ±2].

| 패널 | 시점 | ZrO5 | ZrO4 | 공동 모양 |
|---|---|---|---|---|
| (a) c-LLZO | 0 ps | ≈1 (공동 위쪽) | 0 | 처음 슬릿 |
| | 10 ps | ≈4 | ≈2 | 옆으로 넓어진다 |
| | 15 ps | ≈6–8 | ≈2–3 | 들쭉날쭉한 가장자리 · 폭이 처음의 ≈2 배 |
| (b) t-LLZO | 80 ps | 0 | 0 | 모두 노란 ZrO6 · 처음 슬릿 크기 유지 |
| (c) c-Li6.3 | 0 ps | ≈2 | 0 | 처음 슬릿 |
| | 10 ps | ≈2–3 | 0 | 거의 그대로 |
| | 15 ps | ≈3 | 0 | 거의 그대로 |
| | 25 ps | ≈9–10 | ≈1–2 | 폭이 ≈2 배 |

- 원문:
  - "ZrO6 octahedra at the crack surface progressively convert into ZrO5 and then ZrO4, with the bond-breakage front propagating from the crack sides toward the tips." (p.885)
  - "t-LLZO (Fig. 2b) retains the ZrO6 coordination environment throughout, underscoring its superior lattice resilience to crack propagation." (p.885)
  - Li6.3: "the rate at which ZrO6 octahedra break down is markedly slower than that in c-LLZO." (p.885)
- 판독과 맞는다: Li6.3 의 25 ps 가 c-LLZO 의 15 ps 와 비슷한 상태다.
- 주의: c-LLZO 는 **10–15 ps 에 이미 배위 파괴 · 공동 확장** 이 보인다. 이 시점은 Fig. 1c 의 stage I 고원 (≈22 ps 까지) 안이다 (§10-10).

### 5.4 이온 비탄성 해석과 0 K 대조 (p.886)

- 관측: Zr–O · La–O 부격자에서 면 미끄럼 · 전위가 없었다. 분석 결과 그림은 없다.
- 저자 해석: "we propose that the deteriorated fracture resistance of c-LLZO and c-Li6.3La3Zr2O12 relative to t-LLZO arises from transient disorder in the Li sublattice and its stress-driven dynamics." (p.886)
  - stage I 고원 = Li 의 'ionic anelasticity' 이다 — 응력이 이끄는 Li 재분배 · 도약으로 생기는, 시간에 의존하지만 대체로 되돌릴 수 있는 변형이다.
  - "This relaxation is thermally activated and operates on picosecond–nanosecond timescales relevant to our simulations." (p.886)
- 0 K 대조: "a comparable c-LLZO fracture simulation at 0 K sustains high stress without crack advance (green curves in Fig. 1(c1–c3)), confirming that thermally activated processes degrade fracture resistance in the cubic polymorphs." (p.886) — 대조의 한계는 §10-9.
- 다음 단계로 넘어가는 문장: "Nevertheless, Li mobility or near-crack bond rupture alone cannot explain the anisotropic stress evolution observed in stage I of the cubic polymorphs in Fig. 1(c1–c3)." (p.886)

### 5.5 국부 구조 · 변형 · 응력 (Fig. 3 · p.886–887 · 쪽 그림으로 봄 (크롭 아님))

- 그림 안 글자 [인쇄]:
  - 열 (a) 'body-centered based ●' (파랑) / 'broken symmetry ○' (회색).
  - (b) π_c/a 색막대 0.9–1.1.
  - (c) 부피 변형 −1 – 4 %.
  - (d) 원자 virial σ_yy −3 – 12 GPa.
  - 행 0 · 10 · 20 · 30 ps · 축척 10 nm · 'Y // [001]', 'X // [100]'.
- 관측 [쪽 그림 · 정성]:
  - (a) 균열 (회색) 을 빼면 전 영역이 체심 (BCC/BCT) 대칭을 유지한다. 균열 길이는 20 ps 에 셀 폭의 ≈1/10, 30 ps 에 ≈1/3 이다.
  - (b) 10–20 ps 에 균열 끝에서 X 자 날개가 생긴다. 30 ps 에는 균열 위아래로 진한 파랑 (π_c/a < 1) 의 모래시계 띠가 **셀 위아래 끝까지** 뻗고, 균열 끝에는 붉은 점 (π > 1) 이 있다.
  - (c) 30 ps 에 균열 끝은 붉은 (큰 양의) 부피 변형이고, 균열 옆은 낮다. 분홍 표지는 해상도 때문에 식별하지 못했다.
  - (d) 30 ps 에 균열 끝은 진한 빨강 (인장 집중) 이고, 균열 위아래는 파랑 (압축) 의 모래시계다.
- 원문 논리 (세 단계):
  1. "regions where πc/a > 1 appear at the crack tip and its adjacent wing-shaped regions, whereas πc/a < 1 emerges along the crack sides due to local biaxial tension." 그리고 탄성 변형과 상변태의 구분은 "inconclusive" 라고 스스로 적는다. (p.887)
  2. "Surprisingly, negative volumetric strain pockets appear along the crack flanks" → "Following a pure linear-elastic response theory under tensile loading, one would expect positive volume dilation, and therefore these localized volume contractions indicate a potential phase evolution." (p.887)
  3. σ_yy: 균열 끝에 인장이 모이고 균열면 옆에 압축 영역이 있으며, 그 영역이 음의 부피 변형과 겹친다 → "This spatial overlap confirms a local c-to-t phase transformation of LLZO that is directly accompanied by crack propagation." (p.887)
- 관측과 해석 사이의 비약 ('indicate a potential' → 'confirms') 은 §10-6 에서 다룬다.

### 5.6 Li 재정렬 (Fig. 4 · p.887–888 · 크롭으로 봄)

**방법**
- Li–Li RDF 적분을 원자마다 투영한 구성 엔트로피 지문 ([51] · SI S-II).
- "The resulting entropy values are always negative, with more negative values indicating greater local order/crystallinity and less negative values indicating more disordered/liquid-like atomic distributions." (p.887)

**Fig. 4a1–a4** (색막대 'Li local entropy (a.u.)' −10 (파랑) – −2 (빨강) [인쇄 그림 글자])
- 균열 길이는 붉고 흰 고엔트로피 띠로 쟀다. 패널 폭 = 셀 x ≈ 80.4 nm (78.7 × 1.021) [카드 산술] 로 환산했고, 오차는 ±2 nm.

| 패널 | 균열 길이 (판독) | 저엔트로피 (파랑) 분포 |
|---|---|---|
| a1 c-LLZO 20 ps | ≈10 nm | 균열 위아래로 좁은 세로 띠가 조금 |
| a2 c-LLZO 30 ps | ≈25–29 nm | 균열 길이만 한 폭의 진한 파랑 띠가 셀 위아래 끝까지 (모래시계) · 균열 끝에서 대각 X 날개가 희미하게 |
| a3 Li6.3 20 ps | ≈4 nm | 파랑 띠 없음 |
| a4 Li6.3 30 ps | ≈7–8 nm | 균열 아래 작은 파랑 조각 · 희미한 X |

**균열 속도 (끝 하나)** [카드 산술 · 판독에 기댐 · 오차 큼]
- c-LLZO (20 → 30 ps): (25–29 − 10)/2/10 ps ≈ 0.75–0.95 nm ps⁻¹ (≈0.8–1 km s⁻¹).
- Li6.3: ≈0.15–0.2 nm ps⁻¹.
- 기준으로 c_s = √(G/ρ) ≈ 3.5 km s⁻¹ 를 쓴다. G = 60.0 GPa [인쇄], ρ ≈ 4.95 g cm⁻³ 는 a = 13.112 Å · Z = 8 · 표준 원자량에서 구했다 [카드 산술].
- 결과 → c-LLZO 균열은 ≈0.2–0.3 c_s 의 동적 균열이다.

**Fig. 4b** (색막대 'Local entropy' −21 – −6 [인쇄])
- 맨 위 행 (t-LLZO 자리별):
  - 8a 진보라 ≈ −20 – −21 · 16f 초록 ≈ −8 – −10 · 32g 노랑 ≈ −6 – −7 [판독 · viridis 색 대조 · ±1.5].
  - "Li atoms at the 8a positions showing the lowest entropy values" (p.888) 와 맞는다.
  - 단위포당 8a 8 + 16f 16 + 32g 32 = 56 Li = 8 f.u. × 7 [카드 산술 · 일치].
- 가운데 행 'selected Li in t-LLZO': 청록 · 진청 (≈ −12 – −17) 원자가 세로줄 7 개로 정렬해 있다.
- 아래 행 'selected Li in c-LLZO': 흩어진 청록 원자, 정렬 없음.
- 문턱 서술의 엇갈림은 §14-5.

**Fig. 4c1 · c2** (문턱 −10 아래 Li · 파랑 = 체심 대칭 8a 형 · 회색 = 대칭 없음 · 분홍 타원 = 균열)
- c1 (c-LLZO 30 ps): 분홍 타원 ≈24 nm. 그 위아래로 파랑 원자 기둥 띠가 **셀 위아래 경계까지** 닿는다. 띠 안에 회색 섬이 남아 있다 — 원문 "isolated regions lacking body-centered order" 와 맞는다.
- c2 (Li6.3 30 ps): 분홍 타원 ≈8 nm. 균열 바로 위아래에 파랑 원자가 몇 줄뿐이다.

**원문 주장**
- "Applying the same threshold to the fracture simulation results reveals a body-centered Li arrangement along the crack sides in c-LLZO as the crack extends (Fig. 4c1)." (p.888)
- Li6.3 은 '시작이 늦을 뿐 같은 거동'. 균열 끝 · 옆 엔트로피의 정량 비교는 Fig. S4 에 있다 [미확인].
- "This allows the c-to-t transformation to proceed on tens-of-picoseconds timescales, distinct from typical diffusive phase transformations that involve slow, long-range ion migration." (p.888)
- "We thus propose that this rapid, local Li rearrangement before crack propagation is primarily responsible for the stage-I stress plateau in Fig. 1(c1–c3)." (p.888)

**한계 (저자 인정)**
- 더 긴 확산 시간 규모의 Li 재분배는 모형에 넣지 않았다.
- "We also note that finite-size, finite-time atomistic simulations cannot fully capture slow nucleation pathways that may operate at much lower driving forces or across microstructural length scales." (p.888)

### 5.7 Bain 경로 자유 에너지 (Fig. 5a · p.888 · 쪽 그림으로 봄 (크롭 아님))

- 축: 'E (eV/f.u.)' 0–1.2 · c/a 0.94–1.04. 계열: 'Li-7.0 300 K' (빨강 +) · 'Li-6.3 300 K' (파랑 +) · 검은 점선 포물선 (Li7.0 입방 준안정 우물). 각 곡선은 자기 최소를 기준으로 그렸다.
- 판독 값은 §3d.
- 원문:
  - "For stoichiometric LLZO, the tetragonal polymorph (c/a = 0.96) lies at the global energy minimum, whereas the metastable (dashed parabolas) cubic configurations reside at higher-energy states." (p.888)
  - 장벽 비대칭 (2 대 40 kJ mol⁻¹) 에서 "Such an asymmetric energy landscape implies that modest axial stresses can readily trigger c-to-t transformations during fracture." 를 끌어낸다.
  - "By comparison, Li-deficient c-Li6.3La3Zr2O12 exhibits the cubic polymorph as its lowest-energy phase, confirming that Li vacancies can indeed stabilize the cubic lattice and thereby enhance resistance to the stress-induced c-to-t phase transition." (p.888)
- 판독 주의: 2 kJ mol⁻¹ (≈0.02 eV/f.u.) 장벽은 그림의 점 간격 · 흩어짐 (≈0.02–0.05 eV/f.u.) 과 같은 크기라, 그림에서 분해되지 않는다. 오차 막대가 없다 (§10-7).

### 5.8 단축 ± 시험 (Fig. 5b · p.888 · 쪽 그림으로 봄 (크롭 아님 · 해상도 낮음))

- 축: '(+-) Stress (GPa)' 0–6 (절댓값) · 'Engineering strain' −0.08 – 0.08.
- 화살표 표지: 'c-to-t' (압축 쪽 ≈ −0.02) · 't-to-c' (인장 쪽 ≈ +0.045) [인쇄 그림 글자 · 위치는 판독].
- 판독은 [쪽 그림 · 오차 ±0.3 GPa · ±0.005]:

| 계열 | 압축 쪽 | 인장 쪽 |
|---|---|---|
| c-LLZO | ≈0.4–0.5 GPa 고원 (≈ −0.015 – −0.028, 'c-to-t') → 가파르게 올라 6 GPa @ ≈ −0.065 | ≈ +0.02 에서 ≈0.5 GPa 로 낮다 → 이후 거의 직선 · ≈5.7 GPa @ +0.08 |
| t-LLZO | 6 GPa @ ≈ −0.043 (가장 가파르다) | 최대 ≈2.1 GPa @ ≈ +0.02 → 떨어져 ≈1.1–1.2 GPa 고원 (≈ +0.03 – +0.055, 't-to-c') → ≈3.7 GPa @ +0.08 |
| c-Li6.3 | 고원 없음 · 6 GPa @ ≈ −0.058 | 고원 없음 · 거의 직선 · ≈5.4 GPa @ +0.08 |

- 겉보기 기울기 [카드 산술 · 쪽 그림 판독]: t-LLZO 압축 ≈140 · 인장 (최대까지) ≈105 GPa · Li6.3 압축 ≈105 · 인장 ≈68 GPa · c-LLZO 인장 초기 ≈25–40 GPa.
  - 이 값들이 ML 등방 E = 150.6 GPa [인쇄] 보다 낮게 보인다. 크롭으로 다시 확인해야 한다 (§10-11).
- 원문:
  - "In c-LLZO under compression and in t-LLZO under tension, pronounced stress plateaus (indicated by arrows in Fig. 5b) imply energy dissipation via a phase-transition mechanism." (p.888)
  - "Moreover, the c-LLZO curve deviates from perfect linear elasticity at tensile strains as low as ∼2%, likely related to early activation of Li diffusion between the interstitial sites and incipient c-to-t lattice distortions inherent to the metastable cubic polymorph." (p.888)
- 정수압 쪽 응력 상태와 연결:
  - "Under ideal, flaw-free conditions, LLZO experiences uniform hydrostatic stresses, which are not likely to drive a c-to-t transformation." (p.888)
  - 균열이 자유 표면을 만들어 응력이 3 축으로 바뀌고 → "Such triaxial stresses are capable of triggering the c-to-t transformation, accounting for the anisotropic stress response seen in stage I." (p.888)

### 5.9 논의 — 세 특징 (p.888–889)

**① Li 부격자의 비탄성 → 선형 탄성 파괴에서 벗어남**
- Griffith K_IC 는 c 0.525 · Li6.3 0.522 · t 0.532 (Table S1 값 사용).
- "In contrast, our dynamic MLMD simulations rank fracture resistance as t-LLZO ≫ c-Li6.3La3Zr2O12 > c-LLZO, underscoring the insufficiency of the linear-elastic assumption for LLZO." (p.888)

**② 상변태가 만드는 인장–압축 비대칭이 국부장을 바꾼다 (Fig. 5c 도식)**
- 균열 옆의 (2) 축 인장이 국부 c→t 를 일으키고, 새 정방상은 파괴면 법선 방향 격자상수가 작다.
- "This results in coherent misfit strain that induces additional tensile stress at the crack tip, effectively adding to the driving force for crack propagation in a positive feedback cycle. This process stands in stark contrast to transformation-toughened mechanisms, where stress-induced phase changes at the crack tip absorb strain energy and impede crack growth." (p.889)

**③ Li 점유에 대한 민감도**
- Li 결핍은 입방을 안정시켜 변태 유도 불일치 변형을 줄인다.
- 다만 "In practice, however, Li stoichiometry is unlikely to remain spatially uniform near defects." (p.889)
- 균열 끝 정수압 인장이 Li/공공 재분배를 치우치게 한다. 농화든 고갈이든, 경계 조건 · 결함 화학에 따라 c–t 경계까지의 거리가 바뀐다.

### 5.10 함의 · 완화 전략 (p.889–890)

- 도핑은 입방을 안정시키는 수단이다 ([44] · [54]–[56]). 그러나 소결 · 휘발 보상이 도펀트를 불균일하게 해 '덜 도핑된 영역' 을 남기고 ([37] · [57]), 그 영역은 기공 · 미세균열 주변 3 축 인장에서 c→t 에 취약하다 — 저자 추론.
- 계면: 공간 전하 · 도펀트 편석 · 반응 생성물이 Li 비화학량론 영역을 만든다 (크기와 부호가 계면 화학 · 분극에 따라 다르다).
- "because higher Li content favors the tetragonal phase, current-density hotspots during cycling can induce local Li enrichment, promoting a c-to-t transformation that amplifies stress accumulation surrounding defects." (p.890 · [55] · [58])
- 공정으로 조절할 수 있는 서술자 셋:
  - (i) 기공 · 미세균열 밀도 (응력 집중의 밀도 · 예리함).
  - (ii) 결정립 크기 · 집합조직 (방위 의존 응력 분배 · 입계 · 3 중점의 변태 변이 불일치).
  - (iii) 도펀트/공공 균질도 · 화학 부식 ([59] · [60]) · 입계 편석.
- "Therefore, the mitigation strategies should consider minimizing flaw populations and maximizing chemical/defect uniformity." (p.890)
- 구체 수단: 응력 공학 ([61]) · 결정 집합조직 또는 단결정에 가까운 조대립 ([40] · [62]) · 비정질 코팅 ([63]–[65]).
- **어느 것도 이 논문에서 계산하지 않았다.**

### 5.11 결론 (p.890)

- "We show that the highly triaxial stress state at crack flanks can trigger a local c-to-t transformation that is accompanied by significant Li-ion rearrangement." (p.890)
- 설계 지침: 도펀트 · Li 를 균질하게 분포시킬 것, 순환 중 Li 농화 핫스팟을 줄일 것.

---

## 6. 기전 종합 — **관측한 것 · 해석한 것** 가름

| # | 관측 (그림 · 쪽) | 저자 해석 · 인과 주장 (원문 단어) | 근거 강도 (내 평가) |
|---|---|---|---|
| 1 | t-LLZO 는 ≥70 ps 동안 응력이 안 떨어지고 ZrO6 가 유지된다 (Fig. 1c · 2b) | "superior lattice resilience" (p.885) | 관측은 확실하다. 다만 하중 하나 · 시간이 유한하고, 가한 K_I ≈ 0.31 < Griffith 0.53 이라 **Griffith 로도 진행하지 않을 하중** 이다 (§3b). 't-LLZO 가 특별히 강하다' 기보다 '입방이 Griffith 보다 약하다' 로 읽는 것이 정확하다 |
| 2 | 입방 c1 · c2 의 ≈20 ps 고원 (Fig. 1c) | "reflects the ionic anelasticity of Li" (p.886) → 뒤에서 "rapid, local Li rearrangement … is primarily responsible for the stage-I stress plateau" (p.888) | 두 해석이 이어 붙어 있다. 직접 증거는 Fig. 4 의 엔트로피 시간차뿐이다 |
| 3 | 0 K c-LLZO 는 진행하지 않는다 (Fig. 1c 청록) | "confirming that thermally activated processes degrade fracture resistance" (p.886) | 약하다. 0 K 에서는 아임계 하중의 균열이 원래 안 나아간다. t · Li6.3 의 0 K 대조가 없다 |
| 4 | 균열 옆 π_c/a < 1 · 끝 π > 1 (Fig. 3b) | 탄성인지 변태인지 "inconclusive" (p.887) | 저자 스스로 유보 |
| 5 | 균열 옆의 음의 부피 변형 + 압축 σ_yy 가 공간적으로 겹친다 (Fig. 3c · d) | "confirms a local c-to-t phase transformation … directly accompanied by crack propagation" (p.887) | 비약이다. 변태 고유변형의 부피 변화는 −0.14 % 에 불과하다 [카드 산술]. 음의 부피 주머니는 균열 옆 하중 풀림 · 압축과 같이 설명된다. 부피 변형의 기준 상태가 본문에 없다 (SI S-I) |
| 6 | 균열 옆 Li 엔트로피 감소 · 체심 8a 형 Li 기둥 (Fig. 4a2 · c1) | 정방상 (I41/acd) 형 Li 질서화 = c→t 의 확증 (p.888) | 가장 강한 증거다. 다만 문턱 서술이 엇갈리고 (§14-5), 변환된 띠가 PBC 에 닿는다 |
| 7 | Li6.3 은 모든 지표가 늦다 (Fig. 1c · 2c · 4a3–a4 · c2) | Li 공공이 입방을 안정시켜 변태 · 파괴를 늦춘다 (p.888) | 정합적이다. 다만 궤적 하나 · 배열 하나이고, 전하 보상 없이 Li 를 제거했다 |
| 8 | Bain 경로: Li7 정방 최소 · 입방 준안정, Li6.3 입방 최소 (Fig. 5a) | "modest axial stresses can readily trigger c-to-t" (p.888) | 정성적으로 그럴듯하다. Frenkel–Ladd 를 확산하는 Li 에 임시 처방으로 적용했고, 2 kJ mol⁻¹ 장벽은 그림 분해능 이하다 · 오차 막대 없음 |
| 9 | 단축 ± 곡선의 고원 (Fig. 5b) | "imply energy dissipation via a phase-transition mechanism" (p.888) | 정성적으로 지지한다. 고원 위치의 구조 분석은 본문에 없다 |
| 10 | — (계산 없음) | 정합 불일치 변형이 "induces additional tensile stress at the crack tip … positive feedback cycle" (p.889) | **도식 (Fig. 5c) 뿐이다.** 변태 유도 K · J · 에너지 해방률을 계산하지 않았다. Monismith ([34]) 의 강인화 결론과 반대인데, 변태 변이 방위 (c ∥ 균열 법선) 하나만 나타났다 |
| 11 | Griffith K_IC 가 세 변종에서 ±1 % 로 같다 (p.888) | "insufficiency of the linear-elastic assumption" | 논지로는 맞다. γ · 방향 E · ν 값 (Table S1) 은 못 봤다 |

---

## 7. 우리 DFT · 원장과의 대조 ★ (`litdb/our_dft_baseline.md`)

이 논문은 **산화물 가넷 LLZO** 이고 우리 기준선은 **황화물 아지로다이트 LPSCl** (comp1 · modelc) 이다. 수치를 직접 비교할 항목은 없다. 방법 · 틀 · 부류만 대조하고, 우리 수치는 싣지 않는다 (위치만).

| 항목 | 이 논문 | 우리 (위치만) | 차이 / 이유 |
|---|---|---|---|
| 계 | c-Li7La3Zr2O12 · c-Li6.3 (전하 보상 없이 Li 제거) · t-LLZO | comp1 = Li₆PS₅Cl · modelc = Li₅.₄PS₄.₄Cl₁.₆ (`litdb/our_dft_baseline.md`) | 산화물 대 황화물 — 수치 비교 금지 |
| 힘장 | 자체 BP 신경망 (2 × 20) · LLZO 전용 · 표면 + 비정질 + 밀도 감소 학습 (7981 구조) | UMA-s-1p1 (omat) · 범용 (`our_dft_baseline.md` 머리 주석 — Ea · D 는 MLIP-MD) | 우리 쪽 LPSCl 표면 · 비정질 · 저밀도 구간의 DFT 대비 RMSE 가 이 논문 수준으로 있는지 이 호출에서는 확인하지 못했다 [미확인] |
| 탄성 | ML · DFT · RUS 3 열 (p.891) · ML 이 DFT 보다 ≈8–11 % 무르다 | `db/properties/elastic.json` · `our_dft_baseline.md` (E_VRH relaxed-ion · B₀ EOS) | 형식만 가져온다. 이 논문의 RUS 시료는 Al 도핑 Li6.24 라 조성이 다르다 — 우리도 실측 조성 · 온도를 같은 줄에 밝혀야 한다 |
| 표면 에너지 | 300 K MLMD 의 내부 에너지 차 (Table S1 · 못 봄) | `litdb/papers/pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md` (γ 대조) · `db/properties/adhesion.json` | 부류가 다르다: 유한 온도 MD 에너지 차 대 0 K 정적 DFT. 같은 줄에 두지 않는다 |
| 파괴 저항 | Griffith 환산 (계산) 과 동역학 MD 순위가 어긋난다 | 우리 균열 MD 없음 [미확인] | 우리 W_ad/γ → Griffith 환산 값에도 '〔계산 · Griffith 환산〕' 부류 표지가 필요하다 |
| Li 부격자 | 300 K c-LLZO 의 Li 확산 → 이온 비탄성 (해석) | MLIP-MD D · Ea (`our_dft_baseline.md` · ⚠ 온도당 단일 궤적) | 같은 '빠른 Li 부격자' 계열이다. 균열 저항에 주는 영향은 우리 자료로 모른다 |
| Li 함량 축 | Li7.0 대 Li6.3 — 원자를 빼기만 했다 (도펀트 · 전하 보상 없음) | comp1 대 modelc — Cl 치환으로 전하 보상된 Li 감소 | 우리 축이 물리적으로 더 깨끗하다. 같은 균열 MD 를 두 조성에 돌리면 '조성 → 기계 고장' 비교가 된다 (제안 · §12) |
| 상 불안정 | c/t 다형 · Bain 경로 | LPSCl 의 응력 유도 상 불안정 — 우리 자료에 없다 [미확인] | 검사 제안: 균열 옆 Li 엔트로피 지문 · 음이온 부격자 CNA |

방법 의존성 경고: 이 논문의 '변종 간 차' 는 모두 **같은 MLIP · 같은 셀 · 궤적 하나** 안의 상대 비교다. 우리 쪽에 옮길 때도 절대값이 아니라 '같은 힘장 안의 조성 · 상 대비' 로만 쓴다.

---

## 8. DFT / 계산 방법 ★

- **code / version**:
  - MD = LAMMPS ([70] · 판 [미확인]).
  - slab 만들기 = ASE ([71]).
  - CNA = Stukowski 알고리즘 ([49] · [50] · 도구 이름 [미확인]).
  - MLIP 코드 [미확인].
  - DFT 코드 [미확인] (SI S-III).
- **functional + vdW**: [미확인] (SI S-III).
- **pseudo / PAW**: [미확인].
- **k-points / ecut / supercell / nat**:
  - DFT 쪽 [미확인].
  - MLMD 균열 셀 60 × 30 × 1 입방 단위포 ≈ 3.46 × 10⁵ 원자 [카드 산술].
  - 자유 에너지 4 × 4 × 4 = 12 288 (Li7.0) · 11 939 (Li6.3) 원자 [인쇄].
  - 단축 · 정수압 · slab 셀 [미확인].
- **DFT+U**: [미확인].
- **AIMD (학습용)**: (001) Li 종단 300–3000 K · (111) Zr 종단 800–1600 K · 50 fs 이상 간격 표본 · 앙상블 · 길이 [미확인].
- **MLMD**:
  - 평형 NPT 300 K (Nose–Hoover) 40 ps + (균열 뒤) 100 ps.
  - 파괴 NVT 300 K · dt 0.5 fs · 정적 6.4 % 부피 변형.
  - 단축 NPT 300 K · 4 × 10⁸ s⁻¹.
  - slab NVE + Langevin 0.2 ns.
  - TI t_switch = t_equil = 5 ps.
- **MLIP**: Behler–Parrinello 대칭 함수 + 신경망 2 × 20 · 자료 7981 구조 · 검증 §3e.
- **무질서 처리**:
  - 입방의 Li 부분 점유는 선행 DFT 구조 하나 (단일 배열로 보인다 · 방법 [미확인]).
  - Li6.3 는 무작위 10 % 제거 한 배열.
  - SQS · 열거 · 배열 평균은 없다.
- **특이사항 / 튜닝**:
  - 확산하는 Li 를 위해 Einstein 결정 용수철 상수를 MSD 로 정했다.
  - 균열 제거 시 조성을 보존했다.
  - 파괴 하중을 정적으로 줘서 속도 효과를 없앴다.
  - 0 K 대조.

---

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나) | 우리 활용 |
|---|---|---|
| 1a | 균열 셀 기하 78.7 × 39.3 × 1.3 nm · 2 nm × 0.2 nm 가운데 슬릿 · x ∥ [100], y ∥ [001] · 6.4 % 부피 인장 · 전 방향 PBC (크롭으로 봄) | UMA LPSCl 균열 셀 설계의 원형. 두께 1 단위포는 따라 하지 않는다 (§10-4) |
| 1b | 무결함 c · Li6.3 · t 의 정수압 인장–부피 변화 0–40 %. 최대 ≈7.4–7.75 GPa @ 15–18 %. 6.4 % 점선 (크롭으로 봄) | '선형 끝 직전' 정적 하중을 고르는 절차. 할선 ≈100 GPa 를 B 로 검산 |
| 1c1–c3 | σ_xx · σ_yy · σ_zz 의 시간 이력 (c · Li6.3 · t · 0 K c). 입방은 stage I 고원 ≈22 ps → stage II, Li6.3 는 ≈9 ps 늦다, t · 0 K 는 수평 (크롭으로 봄) | 성분별 σ_ii(t) 로 '개시 시점' 을 읽는 방법. 우리 판독 표 §3c |
| 2a–c | 균열 주변 ZrO6 → ZrO5 → ZrO4 배위 변화. c-LLZO 0 · 10 · 15 ps, t-LLZO 80 ps (모두 ZrO6), Li6.3 0 · 10 · 15 · 25 ps (크롭으로 봄) | 골격 배위 세기 (우리는 P–S · PS4) 를 파괴 진행 지표로 쓰는 방법 |
| 3a–d | c-LLZO 0–30 ps: Zr 부격자 CNA (체심 유지) · 국부 π_c/a (0.9–1.1) · 부피 변형 (−1–4 %) · 원자 virial σ_yy (−3–12 GPa). 30 ps 에 균열 옆 모래시계 띠 (π < 1 · 압축) · 끝 인장 집중 (**크롭 안 봄 · 쪽 그림으로 정성만**) | 국부 장 지도 4 종 세트. 부피 변형의 기준 상태를 정의하고 쓸 것 |
| 4a1–a4 | Li 국부 엔트로피 지도 (−10–−2): c-LLZO 20 · 30 ps 에 균열 옆 저엔트로피 띠, Li6.3 는 늦고 약하다 (크롭으로 봄) | Li 질서화를 원자마다 보는 지문. LPSCl 의 Li 재정렬 검사에 바로 쓸 수 있다 |
| 4b | t-LLZO 자리별 엔트로피 (8a ≈ −21 · 16f ≈ −9 · 32g ≈ −6 · 판독), 문턱 −10 아래 Li 가 t 에서는 정렬 · c 에서는 흩어짐 (크롭으로 봄) | 자리 분해 문턱법. 문턱 서술 불일치 주의 (§14-5) |
| 4c1–c2 | 문턱 아래 Li: c-LLZO 30 ps 에 체심 8a 형 기둥 띠가 셀 위아래 끝까지, Li6.3 는 균열 근처 몇 줄 (크롭으로 봄) | 변환 띠가 PBC 에 닿는다는 증거 → 우리 셀 높이 설정 |
| 5a | Bain 경로 자유 에너지 (300 K · eV/f.u. · 자기 최소 기준): Li7.0 정방 최소 @ 0.96 · 입방 준안정 ≈0.35 eV/f.u. · Li6.3 입방 최소 (**크롭 안 봄 · 쪽 그림**) | 조성 → 상 안정 지형의 표현. 확산하는 Li 의 TI 처방 (MSD 용수철) 참고 |
| 5b | 무결함 [001] 단축 ± 응력–변형 (4 × 10⁸ s⁻¹): c 압축 고원 'c-to-t' · t 인장 고원 't-to-c' · Li6.3 고원 없음 (**크롭 안 봄 · 쪽 그림**) | ± 비대칭과 고원으로 상변태를 잡는 시험. 초기 기울기 의문 (§10-11) |
| 5c | 도식: 입방이 안정하면 벽개만, 균열 옆 c→t 가 생기면 법선 수축 + 정합 불일치로 균열을 여는 화살표 (**크롭 안 봄 · 쪽 그림**) | 양의 되먹임 주장의 유일한 그림 — 정량 없음 |
| S1 | 세 방위 사전 균열 벤치마크 → {100} 벽개 (안 받음) | 우리도 벽개면부터 정한다 |
| S2 | c-LLZO σ_xx · σ_xy 지도 (안 받음) | — |
| S3 | 상별 Li 통계 분포 (안 받음) | — |
| S4 | 균열 끝 · 옆 Li 자리 엔트로피 정량 c 대 Li6.3 (안 받음) | 지연의 정량 근거 — 확보 요청 |
| S5 | 에너지 · 힘 RMSE (입방 · 비정질 · slab 6 종) (안 받음) | UMA 검증 표 형식 |
| S6 | 학습 밖 표면 · 저밀도 비정질 전이성 (안 받음) | 〃 |
| S7 | RDF MLMD 대 AIMD 대 CMD (안 받음 · 추출기 경고 fS7 은 본문 참조) | 〃 |
| S8 | t↔c 전이 ≈900 K (안 받음) | — |
| S9 · S10 | VDOS · Li 확산도 (안 받음) | — |
| S11 | 표면 가장자리 균열 MLMD 대 고전 퍼텐셜 (안 받음 · Movie SIII) | '고전 퍼텐셜 대비 파괴 재현' 검증 항목 |
| S12 | 실온 파워 스펙트럼 대 Raman (안 받음) | — |
| Table S1 | Griffith 입력 γ · 방향 E · ν (세 변종) (안 받음) | ★ 확보하면 🔨 절의 〔계산 · 이상 표면〕 행 |

---

## 10. 비판 — 이 논문의 약한 곳 ★

1. **궤적 하나 · 배열 하나.** 변종마다 반복이 언급되지 않았다. Li6.3 의 무작위 공공 배열도 하나다. '지연 ≈ 5–11 ps' (내 판독) 가 확률적 흩어짐보다 큰지 판단할 수 없다.
2. **Li6.3 = 전하 보상 없는 원자 제거.** 실제 Li 결핍 LLZO 는 Al · Ga · Ta 같은 이가 도펀트로 보상된다. 원문이 대조에 쓴 실측 시료도 Li6.24 Al 도핑이다 (p.891). MLIP 는 전하를 모르므로, 'Li 결핍 효과' 에는 '도펀트 없는 공공' 이라는 비물리적 화학이 섞여 있다. 학습 자료에 Li 결핍 배열이 있는지도 [미확인] 이다. 그런데도 결론은 'tuning Li content · dopant homogeneity' 로 실무에 옮겨졌다.
3. **c-Li7.0 은 300 K 에서 과냉된 준안정 상태다.** ML 전이 온도가 ≈900 K 이고 (p.891), 원문도 정방이 실온 안정상이라고 적는다 (p.884). 그래서 실용 입방 LLZO 에 가까운 것은 Li6.3 쪽이다. 'c-LLZO 가 가장 약하다' 는 결론은 실제로는 존재하기 어려운 조성 · 상태에 관한 것이다.
4. **두께 1 단위포 (1.3 nm) 와 PBC.**
   - 균열 앞이 사실상 2 차원이라 3 차원 균열 앞 거동과 변태 변이 선택이 제한된다.
   - Fig. 4c1 · Fig. 3b (30 ps) 의 변환 띠가 **셀 y 경계까지** 닿는다 — 도메인이 자기 상과 상호작용하는 크기 효과다.
   - t-LLZO 는 한 방위 (c ∥ 균열 법선 · 내 추론) 만 시험했다.
5. **하중 하나 · 시간 ≤ 80 ps.**
   - 먼 장 응력 ≈5.5–5.8 GPa (3 축) — 원문도 운전 응력이 아니라고 밝힌다.
   - 내 산술로 가한 K_I ≈ 0.31 MPa m^0.5 ≈ 0.6 × Griffith K_IC 다. **t-LLZO 가 버틴 것은 Griffith 예측 그대로이고, 입방 두 변종이 Griffith 아래에서 아임계 성장한 것이 핵심이다.**
   - 원문은 가한 K 를 계산하지 않아 't-LLZO ≫' 를 K 로 정량하지 못했다.
6. **'confirms' 로의 비약 (p.887).**
   - 변태 고유변형 자체의 부피 변화는 −0.14 % 다 (300 K 격자상수 · [카드 산술]).
   - Fig. 3c 의 음의 부피 주머니는 균열 옆 하중 풀림 + 압축으로도 설명되고, 부피 변형의 기준 상태가 본문에 정의돼 있지 않다 (SI S-I).
   - 공간 겹침 하나로 'confirms' 라고 쓴 것은 과하다. Fig. 4 의 Li 질서화가 더 나은 근거인데, 그쪽도 문턱 서술이 엇갈린다 (§14-5).
7. **자유 에너지의 신뢰도.**
   - Frenkel–Ladd 는 원자가 매여 있는 Einstein 기준을 전제한다. 확산하는 Li 에 MSD 기반 용수철을 쓴 것은 실용적인 임시 처방이고 오차가 제시되지 않았다.
   - t_switch 5 ps 는 짧다.
   - 2 kJ mol⁻¹ 장벽은 Fig. 5a 점들의 흩어짐 이하다.
   - 균일 Bain 경로 장벽은 국부 핵생성 장벽이 아니다.
   - 그림 세로축은 'E' 인데 본문은 자유 에너지라 부른다.
8. **양의 되먹임은 도식뿐이다.** 정합 불일치가 균열 끝 K 를 얼마나 올리는지 (고유변형 FE · J 적분 · 에너지 해방률) 계산하지 않았다. Monismith ([34]) 의 강인화 결론과 반대인데, 차이 (단결정 · 3 축 · 변이 방위 대 다결정 · 단축) 를 검증하지 않았다.
9. **0 K 대조는 약한 대조다.** 0 K 에서는 아임계 하중의 균열이 원래 나아가지 않는다 (격자 포획). t · Li6.3 의 0 K, 또는 온도 쓸기가 있어야 '열활성이 입방만 약화' 를 말할 수 있다.
10. **stage I = '균열 진행 전 Li 재정렬' (p.888) 서술과 Fig. 2a 의 어긋남.** c-LLZO 는 10–15 ps (stage I 안) 에 이미 ZrO5/ZrO4 가 늘고 공동이 넓어진다. stage I 은 '균열 정지' 가 아니라 '전역 응력이 아직 안 풀린 구간' 으로 읽어야 한다.
11. **Fig. 5b 초기 기울기 (쪽 그림 판독).** c-LLZO 인장 초기 기울기가 ≈25–40 GPa, Li6.3 인장이 ≈70 GPa 로 보여 ML E = 150.6 GPa 와 크게 다르다. 해상도가 낮아 단정하지 않는다 — fig_5 크롭으로 다시 확인해야 한다. 4 × 10⁸ s⁻¹ 의 빠른 변형과 압력욕 동역학의 영향도 논의가 없다.
12. **'전위 없음' 은 분석을 보이지 않은 주장이다** (p.886 — DXA 같은 결과 그림이 없다).
13. **Fig. 1b 와 Fig. 1c 의 Li6.3 응력이 맞지 않는다** (판독 수준 · §14-7).
14. **파괴 특화 검증의 공백.** 표면 · 비정질 RMSE 는 좋다. 그러나 ML γ 대 DFT γ, 분리 (traction–separation) 곡선 대 DFT 같은 파괴 직결 양의 대조가 본문에 없다. 파괴 검증은 고전 퍼텐셜과의 정성 대조뿐이다.
15. **탄성 '일치' 의 성격.** ML 은 DFT 보다 ≈8–11 % 무르다. RUS 와의 1 % 일치는 조성 (Al 도핑 Li6.24) · 온도 (298 K) 가 다른 시료와의 비교이고, ML 탄성의 계산 조건도 [미확인] 이라 일치의 의미가 제한된다.

---

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독

**논문**
- 전역 응력: σ_xx · σ_yy · σ_zz 의 시간 이력 (Fig. 1c) · 정수압 P–ΔV/V (Fig. 1b) · 단축 ± 응력–변형 (Fig. 5b). '곡선 아래 면적' 을 흡수한 일로 비교한다 (p.885).
- 골격 배위: Zr 둘레 O 수 → ZrO6 · ZrO5 · ZrO4 색 구분 (Fig. 2). 배위 컷오프 [미확인].
- 대칭: Zr 부격자 adaptive CNA → 체심 (BCC/BCT) 대 '좌절' 구조 (Fig. 3a).
- 국부 c/a: Zr 부격자 원자 탄성 변형 텐서로 π_c/a = (1 + ε_yy)/(1 + ε_xx) (a ∥ x, c ∥ y · SI S-I).
- 국부 부피 변형: 순간 격자상수에서 (Fig. 3c · 기준 상태 [미확인]).
- 원자 virial 응력: σ_yy 지도 (Fig. 3d) · σ_xx · σ_xy (Fig. S2). 원자 부피 정의 [미확인].
- Li 국부 엔트로피 지문: Piaggi–Parrinello ([51]) · Li–Li RDF 적분을 원자마다 · 색막대 −10–−2 (지도) / −21–−6 (자리) · 자리 분해 (8a · 16f · 32g) · 문턱 −10.
- 열역학: Bain 경로 비평형 TI (Frenkel–Ladd) · eV/f.u. · 자기 최소 기준.
- Griffith 환산: K_IC = √(2γE/(1 − ν²)) (Table S1).
- 검증: RMSE · RDF · VDOS · D · Raman 파워 스펙트럼 · 상전이 온도 · 탄성.

**우리 판독 (이 digest)**
- Fig. 1b · 1c · 4a · 4b 는 크롭 화소를 가장 가까운 두 눈금으로 보간했다 (오차는 표에 적었다).
- Fig. 2 는 다면체를 눈으로 셌다 (±2).
- Fig. 3 · 5 는 쪽 그림으로 정성 · 거친 판독만 했다.
- 산술:
  - 단위포 수 · 원자 수.
  - 변태 고유변형.
  - 장벽 단위 환산.
  - 가한 K_I.
  - Griffith 역산 γ.
  - 균열 속도 · c_s.
  - 탄성 등방 관계.
  - Li6.3 원자 수 검산.

---

## 12. 적용 인사이트 ★

① **가장 날카로운 점 — 부류 분리의 실례.** γ · E · ν 로 환산한 Griffith K_IC 는 세 변종에서 ±1 % 로 같지만, 동역학 MD 파괴 거동은 정성적으로 갈렸다. 우리 W_ad · 2γ (DFT) → Griffith → DEM 결합 강도의 사슬에서도 환산 값은 '〔계산 · Griffith 환산〕 · 이상 벽개' 부류로만 적어야 한다. Li 부격자가 움직이는 고체 전해질에서는 환산 값이 실제 저항을 **과대평가** 할 수 있다는 근거로 인용할 수 있다 (단 LLZO · 계산 · nm 균열).

② **이 논문을 K 로 다시 쓰면**: 가한 K_I ≈ 0.31 MPa m^0.5 ≈ 0.6 K_IC(Griffith) 에서 입방 균열이 자랐다 [카드 산술]. '입방 LLZO 는 Griffith 값의 약 60 % 에서 아임계 성장 (MLMD · 300 K · 수십 ps)' 이 이 논문의 정량 요지다. 원문에는 없는 정리이므로 인용할 때는 우리 산술로 밝힌다.

③ **UMA 로 LPSCl 균열 MD 를 짤 때 옮길 설정** (원문 p.885 · p.891 을 우리 계에 맞게):
   - 먼저 벽개면 3 방위 사전 시험 → 선호면을 정한다.
   - 가운데 슬릿 (길이 ≈ 셀 폭의 1/40 · 조성 보존 · 같은 원자 묶음) → NPT 0 압 평형.
   - 무결함 정수압 P–ΔV/V 곡선을 그려 선형 끝 직전의 부피 변형을 정적으로 준다 → NVT.
   - σ_xx · σ_yy · σ_zz (t) 를 기록하고 stage 시점을 읽는다.
   - 0 K 대조는 모든 변종에 넣는다.

④ **고칠 점**:
   - 두께 ≥ 2 단위포.
   - y 높이를 늘려 변환 · 질서화 띠가 PBC 에 닿지 않게 한다.
   - 시드 3 개 이상 (우리 원장 규칙 — modelc 3-seed 와 같은 결).
   - 가한 K 를 계산해 적는다 (σ√(πa)).
   - 온도 2–3 점.

⑤ **분석 도구 이식**:
   - 골격 배위 (PS4 사면체의 P–S 수) 로 결합 파괴 진행을 본다.
   - 음이온 · P 부격자 CNA 로 대칭 유지를 확인한다.
   - Li 국부 엔트로피 지문으로 응력 유도 Li 재정렬을 본다.
   - 원자 virial 지도를 그린다.
   - 부피 변형은 기준 상태를 명시한다.

⑥ **조성 축 실험 설계**: comp1 대 modelc 는 '전하 보상된 Li 감소' 비교다. 이 논문의 Li7 대 Li6.3 (보상 없는 제거) 보다 깨끗하므로, 같은 균열 MD 를 두 조성에 돌리면 '조성 → 파괴 거동' 축이 생긴다 (제안 · 계산 안 함).

⑦ **MLIP 검증 목록 (원문 p.890–891 형식)**:
   - 에너지 · 힘 RMSE (bulk · 비정질 · slab · 고온).
   - 학습 밖 표면.
   - 저밀도 (부피 +70 % 급).
   - RDF · VDOS · D 를 AIMD 와 비교.
   - 탄성 3 열 (MLIP · DFT · 실측, 조성 · 온도 명시).
   - γ 의 MLIP 대 DFT — 이 논문에는 없는 항목이므로 우리는 넣는다.

---

## 13. 인용 가능 문장 (영문 원문 · 쪽 표기)

1. "Our results demonstrate that triaxial stresses at crack flanks trigger a localized cubic-to-tetragonal phase transformation, which is accompanied by Li-ion rearrangement." (p.883)
2. "The emergent tetragonal domains feature lattice contraction normal to the fracture plane, imposing coherent misfit strains that provide an additional driving force for further crack propagation." (p.883)
3. "Crucially, introducing Li deficiencies stabilizes the cubic phase, postponing the phase transition and thereby delaying fracture initiation." (p.883)
4. "However, they did not resolve the fundamental atomistic driving forces for fracture initiation, nor did they investigate coupled chemomechanical effects that may critically contribute to crack propagation." (p.884)
5. "In contrast, the tetragonal phase (space group I41/acd), which is thermodynamically more stable at room temperature, evidences an ordered Li ion arrangement with lowered symmetry" (p.884)
6. "These dynamical simulations suggest that intragranular fracture in LLZO proceeds via brittle cleavage, with a strong preference for crack opening along the {100} plane." (p.885)
7. "A static volumetric expansion of 6.4%, which is slightly below the yield point of c-LLZO and t-LLZO, determined from hydrostatic expansion tests on their pristine samples (Fig. 1b), was imposed to drive steady-state crack growth while eliminating rate effects." (p.885)
8. "Note that the imposed far-field loading is not intended as a direct proxy for a macroscopic “operating stress” in a full cell." (p.885)
9. "The tetragonal phase (t-LLZO; blue curve) shows no stress drop over the entire simulation." (p.885)
10. "During fracture of c-LLZO (Fig. 2a), ZrO6 octahedra at the crack surface progressively convert into ZrO5 and then ZrO4, with the bond-breakage front propagating from the crack sides toward the tips." (p.885)
11. "Since no plane slip, glide, or dislocation activity was observed in the Zr–O (or La–O) sublattices of any variant, we propose that the deteriorated fracture resistance of c-LLZO and c-Li6.3La3Zr2O12 relative to t-LLZO arises from transient disorder in the Li sublattice and its stress-driven dynamics." (p.886)
12. "This relaxation is thermally activated and operates on picosecond–nanosecond timescales relevant to our simulations." (p.886)
13. "Consistent with the thermal origin of Li mobility and anelasticity, a comparable c-LLZO fracture simulation at 0 K sustains high stress without crack advance (green curves in Fig. 1(c1–c3)), confirming that thermally activated processes degrade fracture resistance in the cubic polymorphs." (p.886)
14. "One might initially map any deviation from πc/a = 1 to a tetragonal domain (πc/a = 0.96 for t-LLZO), but it remains inconclusive whether these distortions arise solely from elastic deformation of the cubic lattice or are indeed associated with the phase evolution from cubic to tetragonal." (p.887)
15. "Following a pure linear-elastic response theory under tensile loading, one would expect positive volume dilation, and therefore these localized volume contractions indicate a potential phase evolution." (p.887)
16. "This spatial overlap confirms a local c-to-t phase transformation of LLZO that is directly accompanied by crack propagation." (p.887)
17. "This allows the c-to-t transformation to proceed on tens-of-picoseconds timescales, distinct from typical diffusive phase transformations that involve slow, long-range ion migration." (p.888)
18. "We also note that finite-size, finite-time atomistic simulations cannot fully capture slow nucleation pathways that may operate at much lower driving forces or across microstructural length scales." (p.888)
19. "The energy barrier for c-to-t transformation is relatively small (∼2 kJ mol−1), whereas the backward t-to-c transformation requires significantly higher energy (∼40 kJ mol−1)." (p.888)
20. "Moreover, the c-LLZO curve deviates from perfect linear elasticity at tensile strains as low as ∼2%, likely related to early activation of Li diffusion between the interstitial sites and incipient c-to-t lattice distortions inherent to the metastable cubic polymorph." (p.888)
21. "Under ideal, flaw-free conditions, LLZO experiences uniform hydrostatic stresses, which are not likely to drive a c-to-t transformation." (p.888)
22. "In contrast, our dynamic MLMD simulations rank fracture resistance as t-LLZO ≫ c-Li6.3La3Zr2O12 > c-LLZO, underscoring the insufficiency of the linear-elastic assumption for LLZO." (p.888)
23. "This results in coherent misfit strain that induces additional tensile stress at the crack tip, effectively adding to the driving force for crack propagation in a positive feedback cycle." (p.889)
24. "This process stands in stark contrast to transformation-toughened mechanisms, where stress-induced phase changes at the crack tip absorb strain energy and impede crack growth." (p.889)
25. "In practice, however, Li stoichiometry is unlikely to remain spatially uniform near defects." (p.889)
26. "Therefore, the mitigation strategies should consider minimizing flaw populations and maximizing chemical/defect uniformity." (p.890)
27. "The dataset explicitly includes surface disordering and amorphization with a significant decrease in density, which can occur during the process of crack initiation and propagation." (p.890)
28. "In contrast, the same system simulated with the classical potential undergoes abnormal surface structural reconfigurations, and within the simulation time frame, the applied strain could not drive crack propagation due to crack tip blunting, which is not realistic." (p.891)
29. "It is worth noting that Li ions in cubic LLZO diffuse at 300 K; therefore, the Einstein-crystal reference lacks a single characteristic frequency." (p.891)
30. "After equilibration, each variant introduced with the crack was uniformly strained to 6.4% volumetric expansion, equivalent to a 2.1% tensile strain along each Cartesian axis." (p.891)

**랩 표기 초안 (우리 문장 · 원문 아님)**: "MLIP-MD of garnet LLZO (300 K, ~10⁵-atom pre-cracked cells) shows that Griffith estimates from computed surface energies (K_IC ≈ 0.52–0.53 MPa m^0.5) fail to rank the dynamic fracture resistance of cubic vs tetragonal polymorphs, attributed by the authors to stress-induced cubic-to-tetragonal transformation and Li reordering at crack flanks (Yuan et al., EES Batteries 2026)."

---

## 14. 주의 / 한계 (인용 규율)

**인용 규율**
- 모든 수치는 **LLZO · MLIP (자체 BP 신경망) · 300 K · nm 균열 · GPa 하중 · 궤적 하나** 조건의 계산값이다. LPSCl 이나 실측 K_IC 와 같은 줄에 두지 않는다.
- K_IC 0.52–0.53 은 〔계산 · Griffith 환산〕 이다. 실측 파괴 인성으로 인용하지 않는다.
- '정방 LLZO 가 더 질기다' 를 실무 권고로 옮기지 않는다 — 정방은 전도도가 두 자릿수 낮다 (p.884). 원문도 정방을 쓰자고 하지 않고 입방을 균질하게 안정시키자고 한다.
- 'Li 결핍이 파괴를 늦춘다' 는 전하 보상 없는 공공 모형의 결과다. '도핑으로 Li 를 줄이면 질겨진다' 로 바로 옮기지 않는다.
- 양의 되먹임 기구는 도식 수준의 주장이다 (정량 없음).
- Fig. 3 · 5 판독값은 쪽 그림 기반이다 — 인용 전에 크롭을 확인한다.

**원문 내부 불일치** (확인한 산술 포함)
1. **균열 방위 표기.**
   - p.885 본문은 '(010)[001] crack', Fig. 1 캡션은 '(001) [001] center crack', p.887 은 'crack propagation along the (001) plane' 이다.
   - Fig. 1a · 3a 그림 글자는 y ∥ [001] · x ∥ [100] 이고, Fig. 3b 캡션은 'a∥x, c∥y' 다. 그러면 균열 법선 ∥ y ∥ [001] 이다.
   - 캡션의 '(001)[001]' 은 면 · 앞 방향 표기로는 성립하지 않는다 (앞 방향은 면 안에 있어야 한다).
   - 입방에서는 {100} 이 동등해 물리는 같다. 정방에서는 c 축 방위가 중요한데, 내 판독 (Fig. 1c 의 t-LLZO σ_yy 만 낮다) 으로는 c ∥ y 다 (추론).
2. **응력 방향 나열 순서.** p.885 본문 '[100], [010], and [001]' 과 캡션 '[100], [001], and [010]' 이 다르다. 캡션 순서가 c1–c3 = σ_xx · σ_yy · σ_zz · y ∥ [001] 과 맞는다. 본문 뒷문장 ('two-stage along [100] and [001] … [010] decays monotonically') 도 캡션 순서와 맞으므로, 첫 나열만 순서가 다르다 — 사소하다.
3. **Li6.3 원자 수.**
   - 12 288 − 0.1 × 3 584 (Li7.0 의 Li 수 = 64 × 56) = 11 929.6 이 예상인데, 인쇄값은 11 939 다 (p.891).
   - Li 3 235 개 → Li/f.u. = 3 235/512 = 6.318 [카드 산술]. Δ = 9 원자로 작지만 맞지 않는다.
4. **K 단위.** p.888 의 'MPa m−0.5' 는 쪽 그림에서도 위첨자가 '−0.5' 로 보인다. 그러나 차원상 √(J m⁻² · Pa) = Pa m^0.5 이므로 MPa m^0.5 이어야 한다.
5. **엔트로피 문턱 서술.**
   - p.888 본문은 "Setting an entropy threshold excludes the 8a-site Li contribution" 이라고 한다.
   - Fig. 4 캡션은 문턱 (−10 아래) 이 남긴 원자를 "aligned atom sites denote 8a-site Li in body-centered symmetry" 로, c 패널의 파랑을 "8a-site Li" 로 부른다.
   - 8a 가 가장 낮은 엔트로피 (본문 p.888 · Fig. 4b ≈ −21 판독) 이므로 '−10 아래' 문턱은 8a 를 **남긴다**. 본문의 'excludes' 와 맞지 않는다.
   - 또 Fig. 4b 가운데 행의 선택 원자 색 (≈ −12 – −17) 이 맨 위 행 8a 색 (≈ −21) 과 달라, 선택된 원자가 어느 자리인지 그림만으로 정할 수 없다.
6. **'yield point'.** p.885 는 6.4 % 가 항복점 '조금 아래' 라고 하지만, Fig. 1b 의 최대는 ≈15–18 % 다 [판독]. 6.4 % 는 선형 구간 끝 부근이다. 정의가 없는 용어다.
7. **Fig. 1b 와 1c 의 Li6.3 응력 (판독 수준).**
   - Fig. 1b 의 6.4 % 에서 Li6.3 는 ≈5.3 GPa [판독 ±0.15].
   - Fig. 1c 의 Li6.3 초기 평균은 (5.60 + 5.50 + 5.70)/3 ≈ 5.6 GPa [판독].
   - c-LLZO 는 두 그림이 ≈5.6 으로 맞고 t-LLZO 도 ≈5.85 대 ≈5.7 로 가깝다. Li6.3 만 ≈0.3 GPa 어긋나 판독 오차를 넘는다.
   - 원인 (예: 변형의 기준 부피) 은 [미확인].
8. **'triaxial' 과 '(bi)axial'.** 초록 · 결론은 균열 옆 응력을 'triaxial' 로, p.887 · p.889 는 'local biaxial tension' · '(bi)axial tensile stress' 로 적는다 — 용어가 일관되지 않는다.
9. **Fig. 1a 의 공통 치수.** 'c-LLZO, t-LLZO' 에 78.7 × 39.3 × 1.3 nm 를 함께 적었다. 정방 격자상수 (p.891) 로 같은 단위포 수면 79.7 × 38.3 nm 가 된다 [카드 산술]. 정방 셀을 어떻게 맞췄는지 [미확인].
10. **오탈자.** Fig. 3 캡션 'atomic viral stress' (virial 이어야 한다). Fig. 1b 캡션의 'dashed lines' 는 그림에서 점선 하나다. 수치 영향은 없다.

**일치 확인 (불일치 아님)**
- 5466 + 1540 + 975 = 7981.
- 1.021³ = 1.0643.
- c/a 12.751/13.287 = 0.9597 ≈ 0.96.
- 탄성 세 열의 등방 관계.
- 56 Li/단위포 = 8a + 16f + 32g.
- t→c ~40 kJ mol⁻¹ 과 Fig. 5a 입방 우물 ≈0.35 eV/f.u. (≈34 kJ mol⁻¹, '~' 범위).

---

## 15. 기법 용어 미니사전

- **MLMD**: 기계학습 원자간 퍼텐셜로 힘을 계산하는 MD. 이 논문은 Behler–Parrinello 대칭 함수 + 신경망.
- **Behler–Parrinello 대칭 함수**: 원자 주변 환경을 동경 · 각 함수로 부호화해 신경망 입력으로 쓰는 기술자.
- **CMD**: 고전 (경험식) 퍼텐셜 MD. 이 논문의 대조군 ([69]).
- **adaptive CNA**: 이웃 결합 위상으로 국부 결정 구조 (FCC · BCC · HCP …) 를 판별한다. 이웃 컷오프를 원자마다 자동으로 정한다 (Stukowski).
- **π_c/a**: 원자 탄성 변형으로 정의한 국부 정방성 지표 (1 + ε_yy)/(1 + ε_xx). 1 = 입방, 0.96 = 정방 LLZO.
- **원자 virial 응력**: 원자마다 나눈 운동 · 힘 기여 응력. 원자 부피 정의에 따라 크기가 달라진다.
- **국부 엔트로피 지문 (Piaggi–Parrinello)**: 원자 주변 RDF 로 만든 2 체 엔트로피 근사를 원자마다 계산한 값. 음수가 클수록 질서.
- **Wyckoff 자리 (8a · 16f · 32g / 24d · 96h)**: 공간군 안의 대칭 동등 자리 묶음. 정방 LLZO 의 Li 는 8a · 16f · 32g 를 채우고, 입방에서는 24d · 96h 를 부분 점유한다.
- **Bain 경로**: 입방 → 정방을 c 축 하나의 균일 변형으로 잇는 경로.
- **Frenkel–Ladd 비평형 열역학 적분**: Einstein 결정 (해석적 자유 에너지) 에서 실제 퍼텐셜로 해밀토니안을 바꿔 가며 일을 적분해 절대 자유 에너지를 구한다 (Freitas et al.).
- **이온 비탄성 (ionic anelasticity)**: 응력이 이동성 이온의 자리 재분배를 이끌어 생기는, 시간 의존적이고 대체로 회복 가능한 변형.
- **정합 불일치 변형 · 고유변형 (eigenstrain)**: 격자가 이어진 채 상이 바뀔 때 생기는 무응력 변형. 주변 기지가 구속하면 응력이 생긴다.
- **변태 강인화**: 균열 끝에서 응력 유도 변태가 에너지를 흡수하거나 압축 차폐를 만들어 균열을 막는 기구 (지르코니아가 고전 예). 이 논문은 그 반대 방향을 주장한다.
- **Griffith 기준**: K_IC = √(2γE/(1 − ν²)) — 새 표면 에너지 2γ 와 탄성 에너지 해방의 균형 (선형 탄성 · 평면 변형).
- **응력 3 축성**: 세 주응력이 모두 큰 상태. 이 논문은 균열이 정수압을 3 축 (비정수압) 으로 바꾼다고 본다.
- **RUS (공명 초음파 분광)**: 시편의 고유 진동수로 탄성 상수를 재는 실측법.

---

## 16. 인용 카드 · 공유 파일에 돌려줄 것

- 이 호출에서는 INDEX · 다른 digest 를 볼 수 없어 인용 · 피인용 카드 대조를 하지 못했다.
- 메인 세션이 확인할 참고문헌: [13] Fincher (Joule 2022, 6, 2794–2809) · [32] Monismith (Adv. Energy Mater. 2024, 14, 2303567) · [34] Monismith (J. Mech. Phys. Solids 2022, 160, 104791) · [35] Yu & Siegel (ACS Appl. Mater. Interfaces 2018, 10, 38151–38158) · [36] Athanasiou (Matter 2024, 7, 95–106) · [37] Hong (Adv. Energy Mater. 2025, 15, 2402666) · [47] Monismith & Qu (J. Phys. Chem. C 2021, 125, 10777–10785) · [48] (Extreme Mech. Lett. 2022, 52, 101671) · [66] Kim (J. Chem. Phys. 2022, 156, 221101) · [72] Freitas (Comput. Mater. Sci. 2016, 112, 333–341). litdb 에 카드가 있으면 이 편과 교차 링크한다.
- 🎤 talk 대기열 확인 (§[A] 5) 은 메인 세션이 한다.

---

## 용훈 포메이션 — 트랙별로 이 논문이 닿는 곳

| 트랙 (1저자) | 이 논문이 주는 것 (쪽 · 그림 · 표 · 식 번호) | 우리 쪽 위치 (파일 경로만) | 다음 / 사용자 결정 (권고 한 줄) |
|---|---|---|---|
| ① W_ad (DEM-DFT · 점착 · 1저자 사용자) | 유한 T 표면 에너지 프로토콜 γ = (E_surface − E_bulk)/2A (300 K MLMD · p.891). Griffith K_IC = √(2γE/(1−ν²)) 환산값 0.522–0.532 (p.888) 이 동역학 MD 순위와 어긋나는 사례. γ 값 Table S1 [미확인] | `kb/projects/wad_*` · `db/properties/adhesion.json` | 🔨 절에 〔계산 · Griffith 환산〕 행으로만 넣고, 실측 K_IC · G_c 와 같은 줄에 두지 않는다. Table S1 을 받으면 γ 를 〔계산 · 유한 T MLMD〕 로 추가 |
| ② DEM (입자 파괴 · bonded-particle · 1저자 사용자) | 원자 단위 파괴 저항이 Griffith (γ 기반) 아래일 수 있다는 정성 경고 (p.888 · 가한 K ≈ 0.6 K_IC [카드 산술]). 공정 서술자 3 종: 결함 밀도 · 결정립 · 도펀트 균질도 (p.890) | `litdb/INDEX_DEM.md` · `litdb/comparison_vs_ours_DEM.md` §I | DEM 결합 강도 보정에 이 K 값을 쓰지 말 것 — §I 에 '방법 원전 · 정성 경고' 한 줄만 |
| ③ 우리 DFT 기준선 (탄성 · 표면 에너지 · 1저자 사용자) | MLIP · DFT · 실측 3 열 탄성 대조 형식 (p.891). MLIP 검증 목록 (Fig. S5–S12 · p.890–891). γ 정의식 (p.891) | `db/properties/elastic.json` · `litdb/our_dft_baseline.md` · `litdb/papers/pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md` | UMA 로 LPSCl 탄성 · γ 를 같은 3 열 (UMA · 우리 DFT · 실측 + 조성 · 온도) 로 대조하는 표를 먼저 만들 것을 권고 |
| ④ [혁주] LZO 코팅 NCA \| Li₆PS₅Cl 계면 (1저자 혁주 · 사용자 = 계산) | LZO 는 이 논문의 계 (LLZO) 가 아니다 (원문에 LZO 없음). 옮길 수 있는 것은 Zr–O 배위 (ZrO6 → ZrO5 → ZrO4) 세기 방법 (Fig. 2) 과 '비정질 코팅이 응력 집중을 줄인다' 는 언급 (p.890 · [63]–[65] · 계산 아님) 정도다 | `kb/projects/hyeokju_lzo_interface_2026_11_16.md` | 낮은 우선. 코팅 균열을 계산할 때 Zr–O 배위 세기만 재사용 |
| ⑤ 우주배터리 (극한 열환경 · 열 사이클 균열 · 1저자 사용자) | 300 K 만 계산했다. 0 K 대조 '열활성이 입방 파괴 저항을 낮춘다' (p.886) · ML t↔c ≈900 K (p.891). 온도 쓸기 균열 MD 는 원문에 없다 | `kb/projects/space_battery_track_2026_11_29.md` | 우주 읽기 목록 밖 — 표지를 달지 않는다. '온도 축 균열 MD' 를 계산 아이디어로만 메모 |
| ⑥ CEI (Nd 계면 · 1저자 실험 쪽) | — | — | — |
| ⑦ Ag–C 인터레이어 과제 (균열) | '전류 밀도 핫스팟 → 국부 Li 농화 → c→t → 결함 주변 응력 증폭' (p.890 · 저자 추론 · 계산 안 함 · LLZO 한정) | [미확인] (이 호출에서 경로를 받지 못했다) | 황화물 SE 에 같은 고리가 있다는 증거는 없다. 인용한다면 '산화물 LLZO 계산 가설' 로만 |

<!-- 끝 보고
slug: yuan2026_llzo_phase_instability_fracture_mlff
크롭 5 장 (본 것 3: fig_1 · fig_2 · fig_4 / 안 본 것 2: fig_3 · fig_5 — 6 MB 상한으로 첨부 안 됨 · 본문 PDF 쪽 그림으로 정성 · 거친 판독만)
핵심 값:
  · Griffith K_IC 0.525 / 0.522 / 0.532 MPa m^0.5 (c-LLZO / c-Li6.3 / t-LLZO · 계산 · p.888)
  · 동역학 MLMD 순위 t ≫ Li6.3 > c (p.888)
  · Bain 경로 300 K 의 c→t ~2 · t→c ~40 kJ mol⁻¹ (Li7.0 · p.888)
  · ML 탄성 B/G/E/ν 102.6/60.0/150.6 GPa/0.26 (p.891)
  · 우리 산술: 가한 K_I ≈ 0.31 MPa m^0.5 ≈ 0.6 K_IC
원문 내부 불일치:
  (1) 균열 방위 표기 (p.885 '(010)[001]' · Fig. 1 캡션 '(001)[001]' · p.887 '(001) plane' · 그림 축 y ∥ [001])
  (2) Li6.3 원자 수 11 939 대 예상 11 930 (Li/f.u. 6.318)
  (3) K 단위 'MPa m−0.5'
  (4) 엔트로피 문턱이 8a 를 '제외' 한다는 본문 대 캡션 '8a 표시'
  (5) Fig. 1b 와 1c 의 Li6.3 응력 ≈0.3 GPa 차 (판독)
  (6) 'yield point' (6.4 %) 대 최대 15–18 %
남은 [미확인]: Table S1 (γ · 방향 E · ν) · DFT/AIMD 설정 (SI S-III) · MLIP 코드명 · 파괴 셀 원자 수 (산술로만 ≈3.46×10⁵) · 반복 수 · 부피 변형 기준 상태 (SI S-I)
못 한 것: SI 전부 · SI 영상 3 편 · Fig. 3 · Fig. 5 크롭 판독 (특히 Fig. 5b 초기 기울기 의문 확인 필요) · 공유 파일 · git · talk 대기열
INDEX 행 제안: | yuan2026_llzo_phase_instability_fracture_mlff | LLZO (c-Li7 · c-Li6.3 · t) 균열 MLMD (~3.5×10⁵ 원자 · 300 K) — 균열 옆 국부 c→t 변태 + Li 재정렬이 불일치 변형으로 균열을 민다 (주장) · Li 결핍이 입방을 안정시켜 파괴 지연 · Griffith K_IC ≈0.52 (계산) 는 동역학 순위를 못 맞춤 | EES Batteries 2026 | MLIP | ✅ |
comparison_vs_ours 에 넣을 점: C 축 (기계) 의 '🔧 방법 원전' 블록 — γ 기반 Griffith 환산과 동역학 MD 파괴 거동이 어긋나는 사례 (이동성 Li 부격자 · 상 불안정) + MLIP 균열 MD 검증 · 설정 목록 (벽개면 3 방위 · slab/비정질 RMSE · 탄성 3 열 · 0 K 대조 · 가한 K 기록). 계가 LLZO 라 물성 4 축 값 표에는 넣지 않는다.
-->
