<!-- digest 2026-12-01 · Claude API (litdb-curator 절차) · 배치 rint_junction_20261201 #1 · 공유 파일 (INDEX · comparison · properties · talk · git) 은 메인 세션 몫이다.
     크롭 21 장 = 그림 14 (본문 Fig. 1–12 · SI Fig. S1–S2) + 표 7 (SI Table S1–S7). 모두 도구 (tools/litdb/extract_figures.py) 로 잘랐고 손 크롭은 없다. → ⚠ 메인 세션 12-01: SI 표 7 장 (tab_S1–S7) 은 캡션 경계로 다시 잘랐다 (도구가 캡션을 걸친 표를 하나로 묶어 이웃 표와 섞였다 · tab_S3 = SI p.8–10 · tab_S7 = p.11–12 를 이어 붙임 · 회색 점선 = 쪽 이음 · 영역 = figures.json).
     첨부로 본 그림 (10): fig_1 · fig_2 · fig_3 · fig_4 · fig_5 · fig_6 · fig_7 · fig_10 · fig_S1 · fig_S2.
     안 본 크롭 (11):
       · fig_8 · fig_9 · fig_11 · fig_12 — 크기 상한 6 MB 를 넘어 첨부되지 않았다. 본문 PDF 쪽 그림 (p.10 · p.10 · p.12 · p.13) 으로는 보였다.
         값은 SI 표 (Table S5 · Table S7) 의 [인쇄] 값을 먼저 쓴다. 표가 없는 Fig. 11 과 Fig. 8B 의 80° 점만 '쪽 그림으로 봄 (크롭 아님)' [판독] 으로 적는다.
       · tab_S1–tab_S7 — 크롭은 보지 않았다. SI PDF 글 층과 쪽 그림으로 읽었다.
         ⚠ SI 표 캡션은 표 **아래**에 있다 (예: 'Table S2. Date of Fig. 2' 는 전단–경계 표 밑). 캡션 아래를 자르는 크롭이라면 tab_S2–S7 이 한 칸씩 밀렸을 수 있다. 안 봤으므로 단정하지 않는다 — 메인 확인 필요. → ✅ 메인 확인 12-01: 실제로 섞여 있었다 (tab_S2 = S2 + S3 위 · tab_S4 = S4 + S5 등) · 다시 잘랐다 (위 줄). 카드 값은 SI 글 층에서 가져와 영향 없음.
     추출기 경고 fS3–fS12: SI 는 스스로 'Figures S1 to S2' 라고 적고 (SI p.1 l.18), 본문에 'Fig. S3' 이상의 언급이 없다 → 오탐으로 본다.
     쪽 표기:
       · 본문 PDF 쪽 = 인쇄 쪽 (1–17 · 머리글 'Xu et al. 3' 등).
       · SI 12 쪽에는 인쇄 쪽 번호가 없고 줄 번호 1–232 가 있다 → 'SI p.N l.M' (PDF 쪽 · 줄) 로 적는다.
     기호 글자: 글 층에서 깨진 10⁶ · 10⁻¹⁴ · μm³ · G₀ · d_c · d_t · ξ · 10⁻⁴ · 10⁻⁶ · cos²θ · O(N²) 는 모두 쪽 그림으로 확인한 글자로 적었다.
     우리 값은 [D] (our_dft_baseline) 에 있는 것만, 계 간 상대 비교로만 쓴다. -->

# The discrete-element-method application for the numerical investigation of the carbon nanotube-based polymer composite — Xu et al. (*Polymers and Polymer Composites* **2026**, 34: 1–17)

> slug `xu2026_dem_cnt_polymer_composite_conductivity` · DOI `10.1177/09673911261481109` · type `모형 — 선형 섬유 = 구 요소 사슬 · coarse-grained MD (LAMMPS) 로 형상 생성 · 거리 의존 접합 전도 · 등가 저항망 Jacobi · 실험 0 (비교 실험값 = 제조사 자료표 ref 20) · 원자 단위 계산 0` · PDF `litdb/inbox/rint_junction_20261201/1. The discrete-element-method application for the numerical investigation of the carbon nanotube-based polymer composite.pdf` (본문 17 pp) + `litdb/inbox/rint_junction_20261201/1. Sup) The discrete-element-method application for the numerical investigation of the carbon nanotube-based polymer composite.pdf` (SI 12 pp · Fig. S1–S2 · Table S1–S7 · SI 참고문헌 8) · digested `2026-12-01` · status ✅ · 태그 **[외부]** · **🔧 방법 원전 후보**
> elements: C
> methods: MD  (coarse-grained LAMMPS bead–spring · 원자 단위 MD 아님 · 그 밖 = 등가 저항망 · Kirchhoff · Jacobi 반복 · NetworkX — 목록 밖 기법)
> 작성: Claude API (모델 claude-opus-5-5 · 추론 xhigh) · 2026-12-01 · 메인 세션 대조 2026-12-01 (독립 조수가 원문 PDF · SI 와 대조 · 뜻이 바뀌는 오류 0 · 고친 곳 = 배치 README)

> **저자**: Chensheng Xu (1, 교신) · Wolfgang Verestek (1) · Siegfried Schmauder (1). 소속 1 = Energy-, Process- and Bio-Engineering Faculty, University of Stuttgart, Stuttgart, Germany (p.1).
> - 교신 = C. Xu (Pfaffenwaldring 9, 5. OG, Raum 5.214, 70569 Stuttgart · st153512@stud.uni-stuttgart.de · p.1).
> - ORCID: Xu 0000-0001-7330-7853 · Verestek 0000-0002-5155-0630 (p.14).
> - 기여 (p.14): Xu = 착상 · 방법 · 소프트웨어 · 검증 · 분석 · 조사 · 자료 · 시각화 · 초고 · 수정. Verestek = 착상 · 방법 · 지도 · 수정. Schmauder = 착상 · 지도 · 과제 관리 · 연구비 · 수정. 이해충돌 없음.
>
> **이력 · 공개 · 자금**:
> - 접수 2026-04-08 · 수정 2026-07-22 · 채택 2026-08-09 (p.1) · CC BY 4.0.
> - 자금 (p.14): Friedrich und Elisabeth Boysen-Stiftung BOY-157 · bwHPC · 'Project number 455622343' (bwForCluster NEMO 2). 이 455622343 은 감사 절에서는 DFG, 자금 절에서는 'Deutscher Fondsverband' 로 적혀 있다 (§14a-12).
> - **코드 공개**: https://github.com/ChenshengXU/DEM-ECP (p.14 Data Availability Statement — 원문에 인쇄돼 있다).
>
> **기타**:
> - Jeff Sakamoto 는 저자가 아니다 (본문 참고문헌 58 편 · SI 8 편에도 없다).
> - **계보**: 같은 그룹의 선행 작업 = 본문 ref 1 (Wang YZ, Xu CS, Jahnke T, et al. *ACS Omega* 2022; 7: 28847–28856 · 카본블랙 (CB)/고분자 DEM 전도도). 이 논문은 그 틀을 '점 같은 입자 → 1 차원 섬유' 로 넓힌 것이다. 선행 작업의 FVM · 실험 검증 숫자는 이 논문에 없다.
> - 🎤 관련 발표: 확인 못 함 (talks 대기열을 볼 수 없다 — 메인 세션 grep).
> - **읽기축 = Rint ② 탄소 섬유 접합 저항** (황화물 전고체 복합 양극 · VGCF + SDCP + PTFE · 복셀 유한체적 전도도의 접합 저항 R_j · 긴 접촉 = 길이 비례 접합).

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| ① 접합 · 접촉 저항 모델 — 식 · 매개변수 값 · 출처 | **핵심: 섬유 사이 전도는 표면 간 거리 d_ij 하나의 함수 (3 영역)이고, 접합 하나 = 이산화 구 요소 한 쌍의 집중 저항이다.**<br>**식 (Table S1)**: 접촉 d_ij ≤ d_c → G_ij = G₀ · 터널 d_c < d_ij ≤ d_t → G_ij = G₀ exp[0 − 2(d_ij − d_c)/ξ] (인쇄 그대로 · = G₀ e^(−2(d−d_c)/ξ)) · 절연 d_ij > d_t → G_ij = 0.<br>**값**: G₀ = 10⁻⁴ (보통 10⁻⁴–10⁻⁵ S) · d_c = 0.34 nm ('van der Waals contact between CNT surfaces') · d_t = 1.4 nm (보통 1–2 nm) · ξ = 0.6 nm (보통 0.5–1 nm).<br>**출처**: SI ref (4) = 본문 ref 31, Bartels et al., *J. Compos. Mater.* 2019; 53: 1121–1133.<br>**구조**: 접합 = 구 요소 쌍 사이 저항 (가정 2 · p.3). 섬유 안 저항은 이웃 접점 사이 경로를 따라 직렬로 들어간다 (p.6 · SI l.71–72 · l.115–117).<br>⚠ 같은 세 숫자 0.34 · 0.6 · 1.4 nm 가 Fig. 4 에서는 '터널 · 목 · 고분자 차단 거리' 로, SI 코드에서는 감쇠 상수 두 개 (tau_1 · tau_2) 의 분기점으로 쓰인다. 세 서술이 서로 다르다 (§5.4 · §14a-6). | [인쇄] Table S1 (SI p.3) · SI p.3 l.70–74 · SI p.4 l.75–79 · Fig. 4 (그림 안 글자) · [인쇄] SI p.5 l.123–142 (코드) |
| ② 크기 — 값 · 단위 · 조건 | **핵심: 접촉 접합 하나 = 10 kΩ, 터널 끝 (1.4 nm) = 342 kΩ. 힘 · 압력 의존은 모형에 없다.**<br>**단위**: 단위가 붙은 것은 범위 '10⁻⁴–10⁻⁵ S' 뿐이다. 'here 10⁻⁴' 에는 단위가 따로 없어 같은 S 로 읽는다.<br>**크기**: 접촉 접합 1 개 R = 1/G₀ = **10 kΩ**. d = d_t = 1.4 nm 에서 G = G₀·e^(−3.533) = **2.92×10⁻⁶ S → 342 kΩ** (×34). 0.1 nm 멀어질 때마다 전도 ×0.717.<br>**조건**: CNT 반지름 5 nm · 요소 간격 15 nm (= 3r). 온도 · 압력 · 접촉력 · 매트릭스 종류 의존은 **없다** (모형에 힘이 들어가지 않는다).<br>**검증**: 접합 값을 실험으로 맞추지 않았고, G₀ · ξ · 차단 거리의 민감도 시험도 없다 (원문에 없음). | [인쇄] SI p.3 l.74 · SI p.4 l.75–79 · [카드 산술] R = 1/G₀ · G(d_t)/G₀ = exp(−2(1.4−0.34)/0.6) = 0.0292 · exp(−2×0.1/0.6) = 0.717 |
| ③ 접촉 길이 의존 | **원문에 없음.** Table S1 에는 접촉 면적 · 겹침 길이 · 교차각 항이 없다.<br>**길이가 들어갈 수 있는 유일한 통로 = 이산화**: 섬유가 간격 15 nm 구 요소 사슬이라 나란히 붙은 두 섬유는 요소 쌍 여럿이 d ≤ 1.4 nm 안에 들 수 있다. 쌍마다 G₀ 를 주면 접합 수가 '겹침 길이 / 15 nm' 에 비례하는 **암묵적 길이 비례**가 생긴다. 이것은 우리 해석이고, 원문이 평행 접촉의 요소 쌍을 하나로 합치는지 [미확인] 이다.<br>**저자 서술**: 나란한 섬유는 '교차 (intersections)' 가 줄어 경로가 준다 (p.11). 평행 접촉의 전도 기여는 따로 다루지 않았다.<br>**반지름이 들어간 곳**: SI 코드의 겹침 (−r₁−r₂ < d ≤ 0) 분기와 '목' 분기만 반지름 (r · r³) 을 쓴다. 이 두 분기에는 단위 섞임과 도달 여부 문제가 있다 (§5.4). | [인쇄] p.3 가정 2 · p.4 (간격 = 3r) · p.11 · SI p.5 l.123–140 · [미확인] 평행 접촉 처리 |
| ④ 망 규모 전도도 스케일링 | **식**: σ_eff = ⟨I⟩/ΔU · L/A (Eq. 5) · 주기 경계 + 전위 점프 (Eq. 3) · Kirchhoff C·U = I (Eq. 4) · Jacobi 수렴 허용 1×10⁻⁶.<br>**vol% 곡선** (r 5 nm · AR 300 · 5×5×5 μm³): 0.2 → 2.76×10⁻⁷ · 0.5 → 8.81×10⁻⁴ · 1.0 → 251 · 1.4 → 1.81×10³ S/m · 문턱 ≈0.5 vol%.<br>**원문에 없는 것**: 지수 맞춤 (σ ∝ (φ−φ_c)^t) · RVE 크기 수렴 (대신 '경계 넘는 경로 < 5 %' 판정 · Fig. 2) · 앙상블 (한계 3 · p.13).<br>**배향**: AR 20 직선 섬유 · 2 vol% 에서 최대 1.31 S/m (21.8°).<br>**전단**: 1 vol% CNT 가 전단 0 → 1 사이에 1.53×10⁻⁵ → 1.31 S/m (4.9 자릿수).<br>**생성 절차 의존**: 같은 1 vol% · AR 300 이라도 절차에 따라 **7 자릿수** 차이 (251 vs 1.53×10⁻⁵ S/m). 저자도 절대값은 비교할 수 없다고 적는다 (p.12–13). | [인쇄] Eq. 3–5 (p.6–7) · Table S4 · Table S5 · Table S6 · SI p.6 l.168–169 · [카드 산술] 자릿수 · 지수 예시 (§3c) |
| ⑤ 코드 저장소 https://github.com/ChenshengXU/DEM-ECP | **원문에 인쇄돼 있다** — p.14: "The code used for topology generation and electrical conductivity calculation is available at: https://github.com/ChenshengXU/DEM-ECP".<br>**원문 식과의 연결** (SI 에 실린 조각만 · 저장소는 열지 못했다):<br>(a) GPU 거리 커널 `gpu_add` = 중심 거리 − 반지름 합 = 표면 거리 · `Mu/10` 을 넘으면 10000 으로 채움 (SI p.4 l.101–110) → Table S1 의 d_ij.<br>(b) 저항 분기 (SI p.5 l.123–142) → Fig. 4 · Table S1.<br>(c) Jacobi 병렬 분할 (`used_cores` · `condPP` · `apply_async` · SI p.6–7 l.176–194) → Eq. 4 · SI 의 Jacobi 식.<br>**없는 것**: 변수 값 (`M` · `ConduQuan` · `tau_1` · `tau_2` · `R_in` · `CNTCondu` · `polyCondu` · `pix` · `Mu`) [미확인] — 저장소에서 읽어야 한다. 어느 판 (커밋) 이 이 논문 계산인지도 원문에 없다. | [인쇄] p.14 · SI p.4–7 |
| ⑥ (덧붙임) 섬유 고유 저항과 접합의 비 | **원문**: "intrinsic CNT resistance between neighboring contact points was incorporated along the CNT backbone" (p.6). 고유 전도도 값은 '10⁶ S/m 차수' 만 있다 (p.2).<br>**환산**: σ_f = 10⁶ S/m · 속찬 원기둥 (r 5 nm) 으로 두면 R_j = 10 kΩ 은 CNT **0.79 μm** 의 고유 저항과 같다 (L_eq = R_j σ_f π r²).<br>**해석**: CNT 길이 1.5–3 μm 와 같은 차수 → 접합과 고유 저항이 **둘 다** 효력이 있는 영역이다. d = 1.4 nm 접합이면 L_eq ≈ 27 μm → 접합이 지배한다. | [인쇄] p.2 · p.6 · [카드 산술] (가정: 속찬 원기둥 · σ_f = 10⁶ S/m · 코드의 CNTCondu 값은 [미확인]) |

---

## 1. 한 줄 요약
같은 그룹의 CB/고분자 DEM 전도도 틀을 CNT 같은 1 차원 섬유로 넓혔다.
- **모형**: 섬유 = 구 요소 사슬. 형상 = coarse-grained MD (LAMMPS · LJ + 조화 결합). 섬유 사이 = 표면 거리만의 3 영역 접합 전도 (G₀ = 10⁻⁴ · d_c 0.34 · d_t 1.4 · ξ 0.6 nm, 문헌값 그대로). 해법 = 등가 저항망을 Jacobi 로 푼다.
- **결과**: 문턱 ≈0.5 vol% 인 σ–vol% 곡선을 제조사 자료표 실험값과 비교했고, 배향 범위에 대한 비단조 (최대 ≈20°), 전단 · CB 첨가가 전도 급증을 늦추는 경향을 보였다.

**우리 (Rint ②) 에 주는 것**
- '접합 = 거리만의 집중 저항 · 길이 의존 없음 · 힘 의존 없음' 이라는 출발점과, 10 kΩ 급 CNT 접합 값의 문헌 사슬 (→ Bartels 2019).
- 절대 σ 가 **형상 생성 절차에 7 자릿수** 흔들린다는 경고 — R_j 맞춤보다 망 위상이 먼저다.
- 이 논문은 길이 비례 접합의 근거가 **아니다**.

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| C. Xu · W. Verestek · S. Schmauder (Stuttgart) | *Polymers and Polymer Composites* 34: 1–17 (2026) | 10.1177/09673911261481109 | CNT (r 5 nm · AR 300 또는 20) / 고분자 (종류 미기재) · CNT/CB/고분자 (CB 0.1–0.3 vol% · 크기 미기재) | 계산 (형상 MD + 저항망) · 실험 0 |

**동기 (p.1–2)**
- 기존 예측법은 해석 · 통계 · 유한체적 · 연속체 방법이었다 (refs 1, 6–11).
- 저자의 문제 제기: "many approaches simplify CNTs as idealized straight fibers, statistical objects, or continuum phases, and therefore do not explicitly resolve CNT waviness, local contact topology, and processing-induced morphology evolution" (p.1–2).

**질문**
- (i) 0D (CB) 용 DEM 전도도 틀을 1D 섬유에 쓸 수 있는가.
- (ii) CNT 굴곡 · 배향 · 전단 · CB 혼합이 σ 를 어떻게 바꾸는가.

**저자의 적용 동기**
- 압출 · FFF 3D 프린팅에서 노즐 유동이 섬유를 정렬시켜 전도 이방성을 만든다 (p.2, refs 22, 29, 30).
- 응용: 에너지 저장 · 전기화학 센서 · 유연 바이오전자 (Abstract).

## 3. 핵심 수치 총정리 ★

### 3a. 접합 전도 모형 매개변수 (★ 읽기축 ①②)

| 양 | 값 | 표지 · 위치 | 메모 |
|---|---|---|---|
| 접촉 전도 G₀ | 10⁻⁴ ('typically 10⁻⁴–10⁻⁵ S') | [인쇄] SI p.3 l.74 | 'here' 값에는 단위 표기가 없다 |
| 접촉 임계 거리 d_c | 0.34 nm | [인쇄] SI p.4 l.75–76 | "corresponding to van der Waals contact between CNT surfaces" |
| 터널 차단 거리 d_t | 1.4 nm ('usually 1–2 nm') | [인쇄] SI p.4 l.77–78 | SI l.70–71 "The maximum conductance Cutoff is set at 1.4 nm (4)." |
| 터널 감쇠 길이 ξ | 0.6 nm ('typically 0.5–1 nm') | [인쇄] SI p.4 l.79 | 지수 계수 2/ξ = 3.33 nm⁻¹ [카드 산술] |
| G(d_t)/G₀ | 0.0292 | [카드 산술] exp(−2×1.06/0.6) | d_t 바로 밖에서 G = 0 으로 끊긴다 (불연속) |
| 접합 저항 | 10 kΩ (접촉) → 342 kΩ (1.4 nm) | [카드 산술] 1/G₀ · 1/(G₀×0.0292) | 단위 S 가정 |
| Fig. 4 의 차단 거리 | tunneling cutoff 0.34 nm · neck cutoff 0.6 nm · polymer cutoff 1.4 nm | [인쇄] Fig. 4 (그림 안 글자 · 크롭 봄) | 같은 숫자를 Table S1 과 **다른 역할**로 쓴다 (§14a-6) |
| SI 코드 분기점 | d ≤ 0.34 · d < 0.6 · d ≤ 1.4 · 0 ≤ d ≤ pix · pix ≤ d ≤ (r1+r2)/20 · 그 밖 'Inf' | [인쇄] SI p.5 l.123–142 | 계수 M · ConduQuan · tau_1 · tau_2 · R_in · CNTCondu · polyCondu · pix [미확인] |
| 거리 정의 | 표면 간 거리 ("initial surface-to-surface distance") | [인쇄] SI p.3 l.64–65 · SI p.4 l.107–108 (중심 거리 − 반지름 합) | 본문은 '선분–선분 최소 거리' (p.5) — §14a-8 |
| CNT 고유 전도도 | '10⁶ S/m 차수' | [인쇄] p.2 (refs 16–20) | 계산에 쓴 값 (CNTCondu) [미확인] |
| 고분자 전도도 | '10⁻¹⁴ S/m 근처' → 무시 | [인쇄] p.2 · 가정 3 (p.3) | 다만 Fig. 4 의 IV 영역과 코드의 polyCondu 분기는 고분자 매개 전도를 둔다 (§5.4) |

### 3b. 형상 · 이산화 · 계산 상자

| 양 | 값 | 표지 · 위치 |
|---|---|---|
| CNT 반지름 · 종횡비 (σ–vol% · 전단 · 굴곡) | r = 5 nm · AR 300 | [인쇄] p.8 · p.9 |
| CNT 길이 | 3 μm (AR = L/d 일 때) 또는 1.5 μm (AR = L/r 일 때) | [카드 산술] — 원문은 AR 정의를 적지 않았다 [미확인] |
| 이산화 간격 · 분절 수 · 최대 꺾임 | 간격 = 3 × 반지름 (= 15 nm) · N ≈ 100 · Δθ_max < 1° | [인쇄] p.4 · 15 nm = [카드 산술] |
| 이산화 길이 검산 | N × 15 nm = 1.5 μm → AR = L/r 이어야 N ≈ 100 과 맞는다. AR = L/d 이면 N ≈ 200 이 필요하다. | [카드 산술] (§14a-9) |
| Eq. 1 로 허용되는 총 굴곡 | θ_total ≤ N·Δθ_max ≈ 100° (N = 100 · Δθ_max = 1° 일 때) | [카드 산술] |
| LAMMPS 매개변수 | `pair_style lj/cut 25.0` · `pair_modify shift yes` · `pair_coeff 1 1 0.3 10.0` (ε = 0.3 · σ = 10.0) · `special_bonds lj 0.0 0.0 0.0` · `bond_coeff 1 100.0 15.0` (K = 100 · r₀ = 15.0) · `angle_coeff * 100.0 180.0` · `dihedral_coeff 1 180.0 1 2` (모두 harmonic) | [인쇄] SI p.2–3 l.44–53 |
| LAMMPS 단위 해석 | σ = 10.0 = CNT 지름 (2r) · r₀ = 15.0 = 이산화 간격 (3r) · LJ 차단 25 = 2.5σ → 길이 단위 nm 로 보면 앞뒤가 맞는다 | [카드 산술 · 해석] — `units` 줄이 없다 [미확인] |
| 계산 상자 | 5×5×5 μm³ (Fig. 3 · Fig. 6 · Fig. 7 · Fig. 10) · 2×2×2 μm (Fig. 8 · 원문에 ³ 빠짐) | [인쇄] p.4 · p.8 · p.9 |
| CNT 길이 / 상자 | 0.6 (3 μm) 또는 0.3 (1.5 μm) | [카드 산술] |
| 배향 시험 (Fig. 8) | AR 20 · 2 vol% · 직선 · 이완 없음 · 반지름 미기재 | [인쇄] p.8 · [미확인] r |
| 전단 시험 (Fig. 10) | CNT 1 vol% · AR 300 · CB 0 / 0.1 / 0.2 / 0.3 vol% · '기본 이완 (basic relaxation)' 만 | [인쇄] p.9 · p.12 |
| CB 입자 크기 · LJ 매개변수 | 없음 ('selected particle or aggregate sizes') | [미확인] (p.13 한계 4) |
| 요소 수 (1 vol% · 5 μm 상자) | 약 1×10⁶ (속찬 원기둥 · CNT 5.3×10³ 개 (3 μm) 또는 1.06×10⁴ 개 (1.5 μm)) | [카드 산술] 1.25 μm³ / (π·(5 nm)²·L) · 원문은 개수를 적지 않았다 |
| 실험 굴곡비 범위 | w ≈ 0.25–0.4 | [인쇄] p.5 (ref 36) |
| 국소 굴곡각 (문헌) | 0°–50° | [인쇄] p.3 (인용 번호가 '3336' 으로 깨져 있다) |
| RVE 판정 | 경계 넘는 전도 경로 < 5 % | [인쇄] p.3 · Fig. 2 캡션 |

### 3c. 전도도 결과 (모두 계산값)

**Table S4 = Fig. 7 자료** [인쇄] (SI p.10).

| CNT vol% (Sim) | σ_Sim (S/m) | 앞 점 대비 자릿수 [카드 산술] |
|---|---|---|
| 0.2 | 2.76×10⁻⁷ | — |
| 0.3 | 3.32×10⁻⁷ | +0.08 |
| 0.4 | 4.18×10⁻⁶ | +1.10 |
| 0.5 | 8.81×10⁻⁴ | **+2.32 (가장 가파름)** |
| 0.6 | 1.81×10⁻² | +1.31 |
| 0.7 | 9.14×10⁻¹ | +1.70 |
| 0.8 | 6.89 | +0.88 |
| 0.9 | 1.02×10² | +1.17 |
| 1.0 | 2.51×10² | +0.39 |
| 1.1 | 4.03×10² | +0.21 |
| 1.2 | 7.87×10² | +0.29 |
| 1.3 | 1.10×10³ | +0.15 |
| 1.4 | 1.81×10³ | +0.22 |

- **실험** (ref 20 Nanocyl NC7000 자료표 · Table S4 Exp 열) [인쇄]: 0.159 → 1.01×10⁻⁸ · 0.505 → 5.03×10⁻³ · 0.600 → 1.01×10⁻¹ · 0.670 → 1.04 · 0.840 → 10.3 · 1.01 → 107 S/m.
- **문턱**: ≈0.5 vol% [인쇄] p.8 · Fig. 7 캡션. 표의 가장 가파른 구간이 0.4→0.5 라서 이 값과 맞는다 [카드 산술].
- **병렬 상한 대비** (φ·σ_CNT · σ_CNT = 10⁶ S/m 가정) [카드 산술]: 1.0 vol% → 251 / 10⁴ = 2.5 % · 1.4 vol% → 1810 / 1.4×10⁴ = 13 %. 0.7 vol% 에서는 1.3×10⁻⁴.
- **지수 예시** [카드 산술 · 원문에 지수 맞춤 없음]: 0.6–1.4 vol% 두 끝점으로 t = Δlog σ / Δlog(φ−φ_c) 를 구하면 φ_c 에 크게 흔들린다.
  - φ_c = 0.50 → t ≈ 5.2
  - φ_c = 0.45 → t ≈ 6.2
  - φ_c = 0.55 → t ≈ 4.1
  - 이 자료로는 지수를 정할 수 없다는 뜻으로만 쓴다.

**Table S5 = Fig. 8B 자료** [인쇄] (SI p.10 · 'Rigid linear').

| 방향 범위 (°) | σ (S/m) |
|---|---|
| 5.71 | 0.416 |
| 11.3 | 0.789 |
| 16.7 | 1.25 |
| **21.8** | **1.31 (최대)** |
| 26.6 | 1.17 |
| 31.0 | 1.12 |
| 36.9 | 0.661 |
| 42.0 | 0.457 |
| 50.2 | 0.268 |
| 54.5 | 0.109 |
| 60.9 | 0.0627 |
| 68.2 | 0.0427 |
| 72.6 | 0.0359 |
| 80.0 | **0.228 (표 인쇄값 — Fig. 8B 점은 ≈0.025 · §14a-2)** |
| 90.0 | 0.0258 |

- 최대/최소 비 = 1.31 / 0.0258 = 51 [카드 산술].

**Table S6 = Fig. 10 자료** [인쇄] (SI p.11 · σ in S/m).

| 전단 [-] | 1% CNT | 0.1% CB / 1% CNT | 0.2% CB / 1% CNT | 0.3% CB / 1% CNT |
|---|---|---|---|---|
| 0 | 1.53×10⁻⁵ | 1.31×10⁻⁵ | 1.21×10⁻⁵ | 1.13×10⁻⁵ |
| 1 | **1.31** | 2.36×10⁻⁵ | 2.59×10⁻⁵ | 3.60×10⁻⁵ |
| 2 | 2.57 | **1.21** | 4.00×10⁻⁵ | 4.52×10⁻⁵ |
| 3 | 6.13 | 3.07 | **1.08** | **8.51×10⁻¹** |
| 4 | 8.09 | 7.51 | 3.55 | 2.12 |
| 5 | 12.5 | **15.2** | 10.3 | 12.2 |

- 굵은 글씨 = 급증 직후 값.
- **급증 폭** [카드 산술]: 1% CNT 0→1 = ×8.6×10⁴ (4.93 자릿수) · 0.1% CB 1→2 = ×5.1×10⁴ · 0.2% CB 2→3 = ×2.7×10⁴ · 0.3% CB 2→3 = ×1.9×10⁴.
- **전단 5 에서**: 0.1% CB (15.2) 가 순수 CNT (12.5) 보다 높다 → CB 의 '지연' 은 큰 전단에서 사라진다 [카드 산술].
- **같은 1 vol% · AR 300 · 5 μm 상자에서의 비교** [카드 산술]: Fig. 7 (1.0 vol% · 확대 RVE 분산 → 압축 이완) = 251 S/m vs Fig. 10 전단 0 = 1.53×10⁻⁵ S/m → **7.2 자릿수**. 전단 5 (12.5 S/m) 도 Fig. 7 값의 1/20 이다.

### 3d. 배향 · 경계 · 굴곡 분포

**Table S2 = Fig. 2 자료** [인쇄] (SI p.8 · '경계 넘는 전도 비율 %').

| 전단 [-] | 열 '1% CNT' | 열 '0.1% CB / 1% CNT' |
|---|---|---|
| 0 | 10.0 | 10.0 |
| 1 | 3.30 | 8.35 |
| 2 | 1.97 | 1.98 |
| 3 | 1.39 | 1.38 |
| 4 | 1.05 | 1.05 |
| 5 | 0.844 | 0.832 |

- ⚠ 그림 Fig. 2 의 계열 색과는 뒤바뀌어 있다 (§5.2 · §14a-1).

**Table S7 = Fig. 12 자료 — 고른 값** [인쇄] (SI p.11–12 · 0.1 간격 51 점).

| 전단 | 1% CNT | +0.1% CB | +0.2% CB | +0.3% CB |
|---|---|---|---|---|
| 0.0 | 2.68×10⁻⁴ | 6.55×10⁻⁴ | 1.04×10⁻³ | 1.43×10⁻³ |
| 0.1 | −4.72×10⁻⁶ | 1.01×10⁻³ | 2.02×10⁻³ | 3.04×10⁻³ |
| 1.0 | 0.0442 | 0.0311 | 0.0181 | 0.00506 |
| 2.0 | 0.154 | 0.129 | 0.104 | 0.0787 |
| 3.0 | 0.281 | 0.256 | 0.232 | 0.208 |
| 4.0 | 0.399 | 0.380 | 0.361 | 0.342 |
| 4.9 | 0.490 | 0.490 | 0.476 | 0.459 |
| 5.0 | 0.499 | **0.503** | 0.489 | 0.472 |

- **Fig. 11 (바이올린)** [판독 · 쪽 그림 p.12 (크롭 아님) · ±3°]. 각 범위 0–90° · 계열 하나 (어느 조성인지 캡션에 없음 [미확인]).

  | 전단 | 중앙값 | 상자 (사분위) |
  |---|---|---|
  | 0 | ≈57° | ≈44–72° |
  | 1 | ≈55° | ≈40–72° |
  | 2 | ≈48° | ≈34–65° |
  | 3 | ≈41° | ≈29–57° |
  | 4 | ≈35° | ≈25–49° |

  - 등방 분포 (축과의 각 · 0–90° 접힘) 라면 중앙값 60° · 사분위 41.4–75.5° 이다 [카드 산술: P(θ ≤ x) = 1 − cos x]. 전단 0 은 등방에 가깝지만 조금 좁다.
- **Fig. 3 / Table S3 굴곡비 분포** [인쇄 · 카드 산술] (SI p.8–10 · 0.01 bin 막대).

  | step | 정점 위치 | 정점 높이 (%) | 열 합계 |
  |---|---|---|---|
  | 1 | 0.995 | 100 | 100 |
  | 2 | 0.945 | 91.2 | — |
  | 3 | 0.875 | 73.8 | — |
  | 4 | 0.795 | 81.0 | — |
  | 5 | 0.715 | 63.9 | — |
  | 6 | 0.625 | 47.1 | — |
  | 7 | 0.525 | 38.2 | — |
  | 8 | 0.405 | 34.4 | 100.03 % |
  | 9 | 0.285 | 27.5 | **98.38 %** (§14a-3) |

  - step 9 [카드 산술]: 평균 0.290 · 0.25–0.4 안 비율 96.1 % · 반치폭 ≈0.04 (0.28–0.31).

### 3e. 수치 해법
- **수렴 허용 · 전처리**: 1×10⁻⁶ (상대 오차) · 전처리 행렬 (preconditioning) 없음 [인쇄] SI p.6 l.168–172.
- **Fig. S2 수렴 이력** [판독 · 크롭 봄 · 선형 축 · 1 눈금 = 5×10⁻⁵].
  - 0–≈1.0×10⁴ 반복: 두꺼운 진동 띠 ≈1.3–3.0×10⁻⁵.
  - 1.0×10⁴ 와 2.0×10⁴ 에서 축 위 (>3.0×10⁻⁴) 로 치솟는다.
  - ≈1.07×10⁴ · ≈2.06×10⁴ 에 가는 2 차 봉우리 (≈1.3–1.4×10⁻⁴) 가 있다.
  - 1.0×10⁴ 이후 바닥 ≈(0–3)×10⁻⁶. 1 px ≈ 3×10⁻⁷ 이라 1×10⁻⁶ 도달 여부는 그림으로 판정할 수 없다.
  - 가로축 끝 = 3.0×10⁴.
- **규모 · 가속**:
  - "tens of thousands of interconnected elements" (SI l.161–162).
  - GPU 거리 계산 가속 "one to two orders of magnitude" (SI l.95).
  - 거리 행렬 비용 O(N²) (SI l.80 · l.90).
  - HPC 병렬 (p.7 · bwForCluster NEMO 2 · p.14).

### 3f. 문헌에서 가져온 값 (소환값 — 이 논문이 계산 · 측정한 것 아님)
- CNT σ ≈ 10⁶ S/m · 고분자 ≈ 10⁻¹⁴ S/m (p.2, refs 16–20).
- CB 충전 복합체 문턱 "around 10 vol.% CB" (p.9, refs 1, 19).
- TEM 굴곡비 w ≈ 0.25–0.4 · 국소 굴곡각 0°–50° (p.3, p.5, ref 36 Fisher et al. 2003).
- G₀ 범위 10⁻⁴–10⁻⁵ S · d_t 1–2 nm · ξ 0.5–1 nm (SI p.3–4, SI ref 4 = Bartels 2019).
- 실험 σ–vol% 6 점 (ref 20 = Nanocyl SA, *Technical Data Sheet: NC7000™ V08*, 2016). 매트릭스 고분자 · 공정 · 측정법은 이 논문에 없다 [미확인].

## 4. 재료 & 방법 — 같은 축을 흉내 낼 때 필요한 조건 전부 ★

### 4a. 형상 생성 (Fig. 1 · SI S1-A)
- **흐름** (Fig. 1 · p.3): ① Python 으로 섬유 · 입자를 무작위 배치한다. ② 다음 둘 중 하나를 거친다.
  - MD/LAMMPS 로 분자 상호작용에 의한 이동 (이완 · 전단).
  - Python 으로 '제어 배향' (MD 를 건너뛴다 — Fig. 8 사례).
  - ③ 그 뒤 거리 계산 → 전도 행렬 추출 → 경계 조건이 붙은 등가 회로 → Kirchhoff 해법 (Jacobi).
- **가정 3 개** (p.3, 원문 그대로 · §13):
  - (1) 선형 충전재 = 구 요소 사슬, 분절 수가 기하 해상도를 정한다.
  - (2) 섬유 간 접촉 = 이산화 구 요소 쌍의 접촉.
  - (3) 고분자 매트릭스 전도는 무시한다 (refs 31, 32).
- **비결합 상호작용**: LJ, V_LJ(r) = 4ε[(σ/r)¹² − (σ/r)⁶] (SI p.2 l.29–30). "short-range repulsion upon surface contact and attraction within a defined cutoff distance" (SI l.27–28).
- **결합 상호작용**: 같은 섬유 안 bond (축 강성) · angle (굽힘 · 평형 180°) · dihedral (비틀림) (SI l.30–38 · Fig. S1). 매개변수는 §3b.
- **MD 조건 — 모두 [미확인]**: units · 시간 간격 · 앙상블 · 열욕 · 온도 · 이완 시간 · step 1–9 가 뜻하는 시점 · 전단 구현 (fix deform 등) · 전단 속도 · CB 의 LJ 매개변수 · 고분자 사슬의 명시 여부. SI 의 LAMMPS 조각에는 원자 형 1 하나만 있다 (`pair_coeff 1 1`).
- **경계**: 주기 경계. 경계를 넘는 CNT 는 맞은편으로 다시 들어온다 (p.3).
- **사례별 생성 절차** (p.12):
  - σ–vol% 검증 (Fig. 7): AR 큰 CNT 를 **확대 RVE 에 분산 → 목표 상자로 압축 이완**. 확대 비 [미확인].
  - 배향 (Fig. 8): AR 20 · 직선 · 이완 없음 · 각도 제약 (정의 [미확인]).
  - 전단 (Fig. 10): '기본 이완' 만 한 뒤 전단.
- **굴곡비** W = A/λ (Eq. 2 · p.4). 'step' 별 분포 (Fig. 3). step 9 를 전기 계산에 쓴다 (Fig. 3 캡션).

### 4b. 거리 · 접합 (SI S1-B · Table S1 · Fig. 4)
- **거리**: 본문은 이웃 **선분 사이 최소 거리**라고 한다 (p.5). SI GPU 커널은 **절점** 쌍의 중심 거리 − (r_a + r_b) 를 계산한다 (SI l.105–108). 두 서술의 관계는 원문에 없다 (§14a-8).
- **GPU**: CUDA (CuPy · Numba). 스레드 하나가 쌍 하나를 맡는다. 좌표와 거리 배열을 GPU 메모리에 둔다 (SI l.80–96).
- **저항 구성** (SI l.56–67): 'between-material' (접촉 저항 + 터널 저항) + 'in-material' (한 섬유 · 입자 안 경로).
- **영역 · 값**: Table S1 (§3a). 영역 수는 Table S1 · SI 본문에서 3 개 (l.68–69 "three zones"), Fig. 4 에서 4 개 (I–IV) 다.
- **SI 코드 분기** (SI p.5 l.123–142 · 인쇄 그대로 · 변수 값은 원문에 없음):
  - `if -r1 - r2 < distance <= 0:` `R = R_in * (r1 + r2 + distance) / (r1 + r2) - 3.14 * (0.66 * math.log(100 * r + 1)) ** -2 * (-distance) * CNTCondu`
  - `elif distance <= 0.34:` `conduc = M * ConduQuan * math.exp(-tau_1 * 0.34)` · `R = 1 / conduc + R_in`
  - `elif distance < 0.6:` `conduc = M * ConduQuan * math.exp(-tau_1 * distance)` · `R = 1 / conduc + R_in`
  - `elif distance <= 1.4:` `conduc = M * ConduQuan * math.exp(-tau_2 * distance)` · `R = 1 / conduc + R_in`
  - `elif 0 <= distance <= pix:` `R_inter = 0.1 * (1.5 * distance) ** 2 / (CNTCondu * pix / distance * 0.08 * 4 / 3 * 3.14 * (r1 ** 3 + r2 ** 3))` · `R = R_inter + R_in`
  - `elif pix <= distance <= (r1 + r2) / 20:` `R = 1 / (-np.log(distance / r) * polyCondu * 3.14 * r) + R_in`
  - `else:` `R = 'Inf'`

### 4c. 회로 · 해법 (Fig. 5 · Eq. 3–5 · SI S1-C · S2)
- **노드 · 연결**: 섬유 위 접점이 노드다. 같은 섬유의 연속 접점은 in-material 저항으로, 다른 섬유의 접점은 거리 의존 between-material 저항으로 잇는다 (SI l.113–121 · p.6). 그래프 구성 · 분석은 NetworkX (refs 38, 39 · p.6).
- **경계 조건** (본문 · p.6–7): 주기 경계 + 전도 방향 전위 점프 V(x + L e_x) = V(x) + ΔU (Eq. 3).
- **경계 조건** (SI S2 · l.145–148): RVE '하중 면' 을 지나는 섬유를 둘로 나눠 한쪽을 +극, 다른 쪽을 −극에 잇고 "A known current I is then applied". Fig. 5B 는 +V(DC) 전극과 접지를 그린다 (§14a-7).
- **방정식**: C·U = I (Eq. 4). Jacobi 반복 U_i^(k+1) = (1/C_ii)(b_i − Σ_{j≠i} a_ij U_j^(k)), i = 1, 2, …, n (SI p.6 — 기호 C_ii 와 a_ij 가 섞여 있다).
- **수렴 · 병렬**: 상대 오차 1×10⁻⁶. Python multiprocessing 으로 행을 코어 수만큼 나눈다 (SI l.176–194). Jacobi 근거 = "highly sparse and diagonally dominant" (SI l.153–155).
- **유효 전도도**: σ_eff = ⟨I⟩/ΔU · L/A (Eq. 5). ⟨I⟩ = 주기 경계를 지나는 평균 전류 · L = 전도 방향 RVE 길이 · A = 단면적 (p.7).
- **고립 · 매달린 군집 처리**: Fig. 5B 는 고립 노드 6 과 매달린 가지 2–4 를 다른 색으로 그린다. 계산에서 이것들을 잘라내는지는 [미확인].

### 4d. 분석 지표
- **RVE**: 경계 넘는 전도 경로 비율 (Fig. 2).
- **굴곡**: W = A/λ 막대그림 (Fig. 3).
- **배향**: Herman 배향 인자 f = (3⟨cos²θ⟩ − 1)/2 (Eq. 6 · p.11 · θ = CNT 와 주 전도 방향 사이 각 · f = 1 완전 정렬 · f = 0 무작위). 배향각 바이올린 (Fig. 11).

### 4e. 없는 것 — [미확인] 목록
- 매트릭스 고분자 종류.
- CB 크기.
- CNT 고유 전도도 값.
- 코드 계수.
- MD 조건 (§4a).
- 실험 자료의 시편 조건.
- RVE 크기 수렴 수치.
- 이산화 수렴 수치 ("evaluated through morphology comparison and conductivity validation" 뿐 · p.4).
- 반복 · 앙상블 수 (한계 3 으로 보아 실현 1 개).
- 계산 시간.

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5.1 작업 흐름 (Fig. 1 · p.2 · 크롭 봄)
- 7 개 상자 · 두 갈래 입구로 되어 있다.
  - 'python preprocessing — random distributed fibers and particles' → 'MD/LAMMPS — fiber/particle movement by molecular interaction'.
  - 'python preprocessing — controlled orientation'.
- 두 갈래가 'python-script — fiber/particle distance' 에서 만난다. 이어서 'extraction of conductive matrix' → 'equivalent circuit framework with boundary conditions' → 'Kirchhoff-solver — effective conductance by Jacobi iteration'.
- 그림과 본문 서술 (p.3) 이 맞는다. 제어 배향 경로가 MD 를 건너뛰는 것이 Fig. 8 사례 (이완 없음) 와 맞는다.

### 5.2 RVE 대표성 (Fig. 2 · p.3–4 · 크롭 봄 · Table S2)
- **축**: 세로 = 'Percentage of cross-boundary conductance' (로그 · 1–10 눈금). 가로 = shear deformation [-] 0–5. 계열 둘 — 보라 원 '1 vol.% CNT' · 주황 네모 '0.1 vol.% CB / 1 vol.% CNT'.
- **판독** [판독 · 로그 축 보간 · ±3 %].
  - 보라: 0 → 10 · 1 → **8.4** · 2 → 2.0 · 3 → 1.38 · 4 → 1.05 · 5 → 0.83.
  - 주황: 0 → 10 · 1 → **3.3** · 2 → 2.0 · 3 → 1.38 · 4 → 1.05 · 5 → 0.85.
  - 두 계열은 2 이후 겹친다.
- **표와의 대조**: Table S2 는 shear 1 에서 '1% CNT = 3.30' · 'CB = 8.35', shear 5 에서 0.844 / 0.832 다. **그림 범례와 정반대**다.
  - Fig. 10 에서 순수 CNT 는 shear 1 에 이미 퍼콜레이션 (1.31 S/m) 했고, 0.1% CB 는 shear 2 에서야 한다.
  - 저자 기준 "remains below 5% after conductive network formation" (p.3) 과 맞는 쪽은 **Table S2 의 열 이름**이다 (퍼콜레이션 후 3.30 % · 전 8.35 %) [카드 산술 대조]. 그림 색이 뒤바뀐 것으로 보인다 (단정은 아님 · §14a-1).
- **관측 · 한계**:
  - shear 0 에서는 두 계 모두 10 % 로 5 % 기준을 넘는다. 이 판정은 전단 사례 둘에만 했다. Fig. 7 · Fig. 8 · 0.2/0.3 % CB 계는 판정하지 않았다.
  - 세로축 이름은 '전도 비율', 캡션은 '전도 **개수** 비율', 본문 기준은 'below 5% of the total conductance' 로 서로 다르게 말한다 (개수냐 전도 기여냐).
- **저자 주장 (p.3)**: "Preliminary sensitivity analyses showed that reducing this threshold further produced negligible changes in the effective conductivity" — 그 시험의 숫자는 원문에 없다.

### 5.3 CNT 굴곡 (Fig. 3 · Fig. 6 · p.4–5, p.8 · 크롭 봄 · Table S3)
**Fig. 3 축 · 계열**
- 세로 = Percentage of nanotubes (0–100 · 선형). 가로 = Waviness (w = a/λ). 9 계열 step 1–9.
- **가로축은 로그 (2 배 등간격)** 다: 눈금 0.25 · 0.5 · 1 이 같은 간격이다.
- 정점 위치를 Table S3 과 대조했다 [판독 → 인쇄 대조].
  - step 9 0.285 · step 8 0.405 · step 7 0.525 · step 6 0.625 · step 5 0.715 · step 4 0.795 · step 3 0.875 · step 2 0.945 · step 1 0.995.
  - 판독 위치가 표와 ±0.005 안에서 맞는다. 정점 높이도 표와 같다 (step 9 ≈27.5 % · step 1 = 100 %).
- **음영 띠** = 실험 범위. 왼쪽 끝 0.25 · 오른쪽 끝 ≈0.39 [판독 · 로그 보간 ±0.01]. 본문 '0.25–0.4' 와 거의 같다.
- **step 9 모양**: 정점 0.285 오른쪽에 어깨 (0.295 = 19.2 % · 0.305 = 19.3 %) 가 있다. 가장 넓은 분포다 (반치폭 ≈0.04 [카드 산술]).

**정의와 데이터의 방향** (§14a-3)
- 저자 서술: "Increasing relaxation time leads to progressively curled CNT morphologies and broader waviness distributions" (p.4).
- 그런데 w 값은 이완할수록 **작아진다** (step 1 = 0.995 → step 9 = 0.29). W = A/λ (Eq. 2) 라면 곧은 섬유가 0 이고 굽을수록 커져야 한다. 데이터는 '곧음 비 (straightness)' 처럼 움직인다.
- 'step' 이 MD 의 어느 시점 · 시간인지 [미확인].

**Fig. 6 (크롭 봄)**
- (a) 5 μm 상자 안 굽고 얽힌 사슬 (색 = 섬유별로 보임). 원형 확대 부분에서 구슬 사슬 (이산 구) 이 보인다.
- (b) TEM (ref 36 · 100 nm 막대). 시야 폭 ≈2–3 μm [판독 · 막대 길이 판독 오차 커서 ±50 %].
- 비교는 **눈으로만** 했다. TEM 에서 굴곡비 · 접촉 수를 뽑아 대조하지 않았다.
- TEM 출처 (ref 36 · 2003) 는 Fig. 7 실험값 (ref 20 · NC7000) 과 다른 시료다.
- 저자 문장: "After construction and relaxation, the modeled CNT morphology shows good agreement with transmission electron microscopy (TEM) images" (p.8).

### 5.4 접합 저항 모형 — Fig. 4 · Table S1 · SI 코드 (★ 읽기축 ①–③)

**Fig. 4 (p.6 · 크롭 봄 · 도식 · 세로축에 눈금 없음)**
- **위 그림 셋**: II = 두 입자 사이 파란 다리 (목 · neck) · III = 가까운 두 곡면 사이 빨간 점선 화살표 (터널) · IV = 분홍 띠 (고분자).
- **아래 그래프**: 가로 'surface distance', 세로 'inter-particle resistance'. 눈금 글자 = penetration cutoff (음의 거리) · 0 · **tunneling cutoff 0.34 nm** · **neck cutoff 0.6 nm** · **polymer cutoff 1.4 nm** [인쇄].
  - 영역 이름은 0–0.34 'III' · 0.34–0.6 'II' · 0.6–1.4 'IV' · 음의 쪽 'I'.
  - **I**: 0 에서 penetration cutoff 쪽으로 가며 곡선이 **가로축 아래** (그린 그대로라면 음의 저항) 로 내려간다.
  - **청록 곡선**: 0 에서 올라 0.34 nm 빈 동그라미에서 끊기고, 위로 뛰어 0.6 nm 까지 오른다.
  - **자홍 곡선**: 0 에서 완만히 올라 0.6 nm 빈 동그라미에서 끊기고, 검은 곡선으로 뛴다. 같은 거리에서 자홍 < 청록이다.
  - **검은 곡선 (IV)**: 0.6–1.4 nm 에서 천천히 올라 평탄해지고, 1.4 nm 점선에서 끝난다.
- 캡션 순서: "particle penetration, tunneling conduction, neck formation, and polymer-dominated insulation".

**Table S1 (SI p.3)** — 영역 3 개.
- 접촉 (d ≤ d_c = 0.34) → G₀ 상수.
- 터널 (0.34 < d ≤ 1.4) → G₀ exp[−2(d − d_c)/ξ] · ξ = 0.6.
- 절연 (d > 1.4) → 0.

**세 서술의 충돌** (§14a-6)
- **0.34 nm**: Table S1 에서는 터널이 **시작하는** 거리 (접촉 끝)다. Fig. 4 에서는 터널이 **끝나는** 거리 (tunneling cutoff) 다.
- **0.6 nm**: Table S1 에서는 감쇠 길이 ξ 다. Fig. 4 에서는 '목' 차단 거리다. 코드에서는 tau_1 → tau_2 로 바뀌는 분기점이다.
- **접촉 영역 모양**: Table S1 과 코드는 d ≤ 0.34 에서 전도가 **상수**다. Fig. 4 는 0 부터 저항이 오른다.
- **코드와 Table S1 이 같아지는 조건** [카드 산술]: tau_1 = tau_2 = 2/ξ = 3.33 nm⁻¹ 이고 M·ConduQuan = G₀·e^(0.34×3.33). tau_1 ≠ tau_2 이면 0.6 nm 에서 불연속이다 (Fig. 4 의 자홍 도약과 비슷한 꼴). 실제 값은 [미확인].

**SI 코드 흐름에서 읽히는 것** [카드 산술 · 거리 단위 nm 가정]
- (a) **도달 불가 분기**: `elif distance <= 1.4` 뒤에 오는 '목' 분기 (`0 <= distance <= pix`) 와 '고분자' 분기 (`pix <= distance <= (r1+r2)/20`) 는 d > 1.4 일 때만 닿는다.
  - CNT–CNT (r₁ = r₂ = 5 nm) 는 (r1+r2)/20 = 0.5 nm < 1.4 라서 고분자 분기에 **닿을 수 없다**.
  - 목 분기는 pix > 1.4 일 때만 (1.4, pix] 에서 쓰인다. pix 값 [미확인].
  - 따라서 Fig. 4 의 '목 II (0.34–0.6 nm)' 식은 이 코드 조각으로는 0.34–0.6 nm 에서 쓰이지 않는다.
- (b) **Table S1 과의 차이**: Table S1 은 d > 1.4 에서 G = 0 이다. 코드는 pix > 1.4 이면 (1.4, pix] 에서 유한 저항을 줄 수 있다.
- (c) **단위 섞임**: 겹침 분기는 저항 (R_in 항) 에서 '반지름 함수 × 겹침 깊이 × CNTCondu (전도도)' 를 뺀다. CNTCondu 가 10⁶ 차수이면 R 이 음수가 될 수 있다 — Fig. 4 의 I 영역이 가로축 아래로 그려진 것과 같은 꼴이다.
- (d) **R_in 직렬**: 모든 between-material 저항에 `R_in` 이 직렬로 더해진다. R_in 의 정체 (요소 반지름만큼의 섬유 안 저항?) 와 값은 [미확인].
- (e) **정의 안 된 변수**: 코드에 `r` (r1 · r2 와 별개) · `Mu` 가 정의 없이 나온다.

**길이 의존 (★ 읽기축 ③)**
- 위 어느 서술에도 접촉 길이 · 면적 · 교차각 항은 없다.
- 길이가 들어갈 수 있는 곳은 '요소 쌍마다 접합' 이라는 가정 2 뿐이다 (§0-③).
- 겹침 분기 · 목 분기의 r · r³ 항은 CB (구) 모형에서 온 꼴로 보인다 (해석 · 원문 근거 없음).

### 5.5 등가 회로 (Fig. 5 · p.6–7 · 크롭 봄)
- **(A) 섬유 셋과 접점**: 파랑 · 초록 · 빨강 곡선. 접점 N1 (파랑)–N2 (초록) · N3 (초록)–N4 (빨강) 교차점 · N5 (빨강)–N6 (파랑).
- **(A) 아래 회로 = 6 개 저항의 고리**.
  - 위 가지: N1 –[자홍 점선 상자 = 섬유 간 접촉]– N2 –[초록 실선 상자 = 초록 섬유 안]– N3 –[자홍 점선]– N4.
  - 아래 가지: N1 –[파랑 상자]– N6 –[자홍 점선]– N5 –[빨강 상자]– N4.
  - 접촉 저항 3 · 섬유 안 저항 3 이 번갈아 직렬로 놓인다.
- **(B) 전극 사이 그래프**: 왼쪽 전극 '+V(DC)', 오른쪽 전극 접지 '0'. 노드 1–10.
  - 자홍 간선 (전류 경로): 전극–1 · 1–3 · 3–8 · 3–5 · 8–9 · 9–전극 · 8–10 · 5–10 · 5–7 · 7–10 · 10–전극.
  - 청록 간선 2–5 · 2–4 = 매달린 가지 (전류 0).
  - 노드 6 = 고립 (청록 원).
- **(C-1)–(C-3) 퍼콜레이션 도식**: 끊김 → 부분 연결 → 완전 연결.
  - (C-2) 에서는 + 쪽 청록 군집과 − 쪽 주황 군집이 **접합 하나** (주황 점) 로만 이어진다. 접합 하나가 병목이 되는 상황이다 — 우리 R_j 축에서 볼 만하다.
- **경계 조건 충돌**: 본문 Eq. 3 (주기 전위 점프) 과 Fig. 5B (두 전극) · SI S2 ('known current I') 가 서로 다르다 (§14a-7).

### 5.6 σ–vol% 검증 (Fig. 7 · p.8–9 · 크롭 봄 · Table S4)
- **축**: 세로 σ [S/m] 로그 10⁻⁸–10³ (한 자릿수씩 눈금). 가로 Volume fraction [%] 0.2–1.4. 파란 실선 원 'Sim' · 빨간 점선 마름모 'Exp'.
- **Sim 점**: 그림 위치가 Table S4 와 같다 (0.2 → 2.8×10⁻⁷ … 1.4 → 1.8×10³) → [인쇄] 값만 쓴다.
- **Exp 점 가로 위치** [판독 · 0.1 vol% = 90 px 보간 · ±0.01] ≈ 0.16 · 0.48 · 0.59 · 0.71 · 0.82 · 0.96.
  - Table S4 는 0.159 · 0.505 · 0.600 · 0.670 · 0.840 · 1.01 이다. 0.48 ↔ 0.505 · 0.71 ↔ 0.670 · 0.96 ↔ 1.01 은 판독 오차보다 크다 (최대 ≈0.05 vol% · §14a-4).
  - 세로 값은 표와 맞는다.
- **Sim/Exp 비교** [카드 산술 · 실험값은 이웃 실험점 사이 로그 보간].
  - 0.2 vol%: Sim 이 ≈6 배 높다 (2.76×10⁻⁷ vs ≈4.8×10⁻⁸).
  - 0.4 vol%: Sim 이 ≈1.4–1.7 자릿수 낮다 (4.18×10⁻⁶ vs ≈1–2×10⁻⁴ · 점선 판독).
  - 0.5 vol%: ≈4.7 배 낮다 (0.505 실측점과 바로 대면 5.7 배) · 0.6 vol%: 5.6 배 낮다 [메인 세션 12-01 고침].
  - 0.7 · 0.8 · 0.9 · 1.0 vol%: Sim/Exp = 0.59 · 1.15 · 4.3 · 2.7 (0.9 vol% 가 가장 크다) [메인 세션 12-01 고침 — 처음 판 '×2.5 안' 은 틀렸다].
  - 저자 표현 "Minor deviations are observed near the percolation threshold" 은 0.4 vol% 에서의 1.5 자릿수 차를 'minor' 로 부른 셈이다.
- **문턱 아래 바닥값**: 0.2 → 0.3 vol% 의 σ 가 거의 평평하다 (2.76 → 3.32×10⁻⁷). 고분자 전도를 무시하고 1.4 nm 밖은 G = 0 이라면, 걸치는 경로가 없을 때 σ 는 0 이어야 한다. 이 바닥값의 출처는 원문에 설명이 없다 (§10-10).
- **포화 주장**: 1.0 → 1.4 vol% 에서도 7.2 배 오른다. 기울기가 줄었을 뿐 (0.9→1.0: 0.39 자릿수/0.1 · 1.0→1.4: 평균 0.21 자릿수/0.1 [카드 산술]) 평탄하지는 않다.
  - 저자 문장: "The conductivity approaches saturation at higher CNT contents due to the formation of a fully connected conductive network." (p.8)
  - '완전 연결' 은 연결성 지표 없이 내린 해석이다.

### 5.7 배향 범위 (Fig. 8 · p.8, p.10–11 · 쪽 그림으로 봄 (크롭 아님) · Table S5)
- **(A-1)–(A-3)**: 정렬 정도가 다른 상자 세 개. 캡션 각 5.73° · 31.4° · 68.2°. 'ref. direction' 과 'percolation direction' 화살표.
- **(B) 축**: σ [S/m] 로그 (0.1 · 1 눈금) vs Orientation range [°] 0–90.
- **곡선 모양** [인쇄 값]: ≈20° 까지 오르고 (0.416 → 1.31) 그 뒤 70° 대까지 떨어진다 (0.0359). 80° 와 90° 는 바닥 (0.0258) 이다.
- **80° 점**: 그림에서는 90° 점과 같은 높이 ≈0.025 다 [판독 · 쪽 그림 p.10 · 로그 보간 ±0.003]. Table S5 는 0.228 이다 (§14a-2).
  - 이웃 값 0.0359 (72.6°) · 0.0258 (90°) 사이의 단조 감소와 그림 위치로 보면 0.0228 의 소수점 실수로 보인다.
  - 본문 p.8 은 이 0.228 을 그대로 "approximately 0.228 S/m at nearly random CNT orientations" 로 인용한다.
  - 본문의 '최대 1.25 S/m' 도 표의 최대 (1.31 at 21.8°) 와 다르다.
- **각도 열의 규칙** [카드 산술]: Table S5 각도 13 개가 arctan(0.1 · 0.2 · 0.3 · 0.4 · 0.5 · 0.6 · 0.75 · 0.9 · 1.2 · 1.4 · 1.8 · 2.5 · 3.2) 와 소수 첫째 자리까지 같다. 방향 범위가 '횡/축 성분 비' 로 정해졌을 수 있다. 원문은 'orientation range' (반각인지 · 원뿔인지) 정의를 적지 않는다 [미확인].
- **저자 해석** (p.11): "In highly aligned configurations, CNTs become nearly parallel to each other, which reduces inter-fiber intersections and limits conductive pathway formation despite alignment along the conduction direction."
  - 교차 · 접촉 수 자료는 내놓지 않았다 (해석).
  - 근거로 문헌 "31,41,42" 를 든다 (글 층에서 '3141,42' 로 깨져 있음).
- **조건**: AR 20 · 직선 · 이완 없음. 저자도 이 사례의 σ 가 "substantially lower" 인 이유를 생성 절차로 설명한다 (p.12).

### 5.8 전단 + CB (Fig. 9 · Fig. 10 · p.8–9, p.11–12)
**Fig. 9** (쪽 그림 p.10 · 크롭 아님 · 정성)
- 윗줄: '1 CNT vol.%' · '+0.1 CB vol.%' · '+0.2 CB vol.%' · '+0.3 CB vol.%' 3D 상자. CB 점이 늘어난다.
- 아랫줄: γ = 100 · 200 · 300 · 400 % 투영. 왼쪽 그림에 위 ← · 아래 → 전단 화살표와 + / − 전극 표지가 있다. 줄무늬가 점점 한 방향으로 모여 보인다.
- 오른쪽 도식: 빨간 구 (CB) 위로 구슬 사슬 (CNT) 이 휘어 걸치고, 다른 CNT (초록 선) 가 구를 스쳐 지나간다. "CB-induced local bridging and CNT bending".
- CB 크기 [미확인].

**Fig. 10** (p.11 · 크롭 봄)
- **축**: 세로 σ [S/m] 로그 10⁻⁵–10. 가로 shear deformation 0–5. 계열 넷 (분홍 1% CNT · 빨강 0.1% CB · 주황 0.2% CB · 남색 0.3% CB).
- **그림 점**: Table S6 과 맞는다 → [인쇄] 값 (§3c).
  - 남색 shear 1 점은 그림에서 ≈3.1×10⁻⁵ 로 보인다 (표 3.60×10⁻⁵ · 점 반지름 안의 차이).
- **특징점**:
  - 급증 구간: 순수 CNT 0→1 · 0.1% CB 1→2 · 0.2% · 0.3% CB 2→3.
  - shear 0 바닥 1.1–1.5×10⁻⁵ S/m.
  - shear 5 에서 네 계열이 10–15 S/m 로 모인다.
- **본문 서술과의 대조**:
  - "gradually stabilizes beyond 100% shear strain" (p.9) 은 순수 CNT 에만 맞는다. CB 계는 200–300 % 에서야 급증한다.
  - 순수 CNT 도 100 % → 500 % 에서 ×9.5 (1.31 → 12.5) 오른다.
- **저자 해석** (캡션): "indicating that CB particles hinder the formation of effective long-range CNT conductive pathways at low deformation levels."
- **저자 해석** (p.12): "This explains why excessive CB content delays the rapid increase in electrical conductivity during shear deformation" — 근거로 Fig. 12 를 든다. 이 인과에 대한 우리 검산은 §5.10.

### 5.9 배향각 분포 (Fig. 11 · p.11–12 · 쪽 그림으로 봄 (크롭 아님))
- 전단 0–4 바이올린. 중앙값 ≈57 → 55 → 48 → 41 → 35° 로 내려간다 [판독 ±3°].
- 상자 위 끝 ≈72 → 72 → 65 → 57 → 49°.
- 모든 전단에서 바이올린 끝은 0–90° 를 다 덮는다. 전단 4 에서도 90° 근처 섬유가 남는다.
- **조성 · 축**: 이 그림이 어느 조성인지 캡션 · 본문에 없다 [미확인]. 표 자료도 없다. 세로축 이름은 'Angle range [°]' 지만 내용은 섬유별 배향각 분포다.
- **저자 문장**: "shear deformation progressively reduces the orientation spread of CNTs, supporting the correlation between filler alignment and conductive network evolution" (p.11).

### 5.10 Herman 배향 인자 (Fig. 12 · p.12–13 · 쪽 그림으로 봄 (크롭 아님) · Table S7)
- **곡선**: 네 곡선 모두 shear ≈0.5 까지 0 근처에 있다가 거의 직선으로 오른다. shear 5 에서 ≈0.47–0.50.
- **CB 효과**: CB 가 많을수록 곡선이 오른쪽으로 밀린다.
  - shear 2.0 에서 0.154 / 0.129 / 0.104 / 0.0787.
  - 순수 CNT 대비 0.3% CB 의 밀림 ≈0.6 shear 단위 [카드 산술]. 순수 CNT 가 f = 0.0787 에 닿는 곳은 ≈1.35, 0.208 에 닿는 곳은 ≈2.4 다.
- **예외** [인쇄 대조]:
  - shear ≤ 0.3 에서는 CB 계의 f 가 더 크다 (shear 0: 1.43×10⁻³ > 2.68×10⁻⁴).
  - shear 5.0 에서는 0.1% CB (0.503) > 순수 CNT (0.499) 다.
  - 캡션의 "reduces the overall orientation factor" 는 전 구간에 걸쳐 성립하지 않는다.
- **🔑 인과 검산** [카드 산술 · Table S6 × Table S7] — σ 급증 구간에서의 f 범위:
  - 순수 CNT [0.00027, 0.0442]
  - 0.1% CB [0.0311, 0.129]
  - 0.2% CB [0.104, 0.232]
  - 0.3% CB [0.0787, 0.208]
  - 순수 CNT 의 상한 (0.0442) 이 0.2% CB 의 하한 (0.104) 보다 작다 → σ 급증은 **같은 정렬 수준에서 일어나지 않는다**.
  - 정렬 지연 (≈0.6 shear) 은 전도 지연 (≈2 shear) 보다 훨씬 작다.
  - → 'CB 가 정렬을 억제해서 전도 급증이 늦다' 는 설명만으로는 부족하다. CB 의 다른 효과 (접촉 위상 · 압출된 부피 · 섬유 휨 자체) 가 함께 있어야 한다. 원문은 이 분리를 하지 않았다.

### 5.11 SI 그림 (Fig. S1 · Fig. S2 · 크롭 봄)
- **Fig. S1**: 구 요소 사슬 두 개.
  - 'bond' = 연속 두 요소 거리 · 'angle' = 세 요소 꺾임 · 'dihedral' = 네 요소 비틀림.
  - 'pair' (점선) = 다른 사슬의 요소 사이 LJ 비결합 상호작용.
  - SI 본문 l.30–38 서술과 맞는다.
- **Fig. S2**: Jacobi 상대 오차 vs 반복 (0–3×10⁴). 읽은 값은 §3e.
  - SI 본문은 "converges smoothly to the prescribed tolerance" (l.170–171) 라고 쓴다. 그림은 1.0×10⁴ · 2.0×10⁴ 에서 정확히 축을 넘는 봉우리와 앞 1×10⁴ 반복 동안의 진동 띠를 보여 준다 — '매끄럽지' 않다.
  - 1×10⁴ 의 배수에서 튀는 이유 (재시작 · 경계 갱신 · 병렬 동기화?) 는 원문에 없다.
  - 1×10⁻⁶ 도달은 선형 축 해상도 (≈3×10⁻⁷/px) 로는 확인할 수 없다.
  - 어느 계산의 이력인지 ('a representative simulation') [미확인].

## 6. 기전 종합 — 계산한 것 · 추론한 것

| 내용 | 층위 | 근거 |
|---|---|---|
| 형상: 이완할수록 w 분포가 낮은 값 · 넓은 쪽으로 간다 · step 9 는 96 % 가 0.25–0.4 | 계산 (단, 정의 방향 문제) | Fig. 3 · Table S3 |
| 이 형상이 TEM 과 닮았다 | 육안 비교 | Fig. 6 |
| σ–vol% 문턱 ≈0.5 vol% · 실험과 최대 ≈6 배 (0.4 vol% 만 1.4–1.7 자릿수) | 계산 + 자료표 대조 | Fig. 7 · Table S4 |
| 정렬이 너무 크거나 무작위면 σ↓ · 중간 (≈20°) 최대 | 계산 (AR 20 직선 · 이완 없음 · 실현 1) | Fig. 8B · Table S5 |
| "reduces inter-fiber intersections" (정렬 → 교차↓) | **해석** — 교차 · 접촉 수 미제시 | p.11 |
| "statistically saturated" (무작위 근처) | **해석** | p.11 |
| 전단 → σ 급증 · CB 가 급증을 늦춘다 | 계산 (실현 1) | Fig. 10 · Table S6 |
| 전단 → f↑ · CB → f 곡선 밀림 | 계산 | Fig. 12 · Table S7 · Fig. 11 |
| "This explains why excessive CB content delays …" (정렬 억제 → 지연) | **인과 주장** — 우리 검산으로는 정렬만으로 설명이 안 된다 | p.12 · §5.10 |
| CB 가 이웃 CNT 를 잇는다 (bridging) | 도식 + 문헌 | Fig. 9 · p.11 (refs 21, 42, 44, 45) |
| 큰 CB 가 CNT 를 휘게 한다 | 도식 + 문헌 (ref 47 — 제목상 주제 불일치 · §10-12) | p.11 |
| CNT 문턱이 CB (≈10 vol%) 보다 낮은 것은 높은 AR 때문 ("This behavior originates primarily from the high aspect ratio of CNTs.") | **인과 주장 · 문헌** — 이 논문에서 CB 단독 계산 없음 | p.9 |
| 전단은 압축 이완과 비슷한 효과 ("produces an effect similar to compression-assisted relaxation") | **주장 · 자료 없음** | p.12 |
| 접합 3 영역 값 | **문헌 소환** — 맞춤 · 민감도 없음 | Table S1 |

## 7. 우리 DFT · 원장과의 대조 ★ (`../our_dft_baseline.md`)

### 7a. 항목별 대조
| 항목 | 이 논문 | 우리 ([D]) | 차이 / 이유 |
|---|---|---|---|
| 매트릭스 전자 전도 | 고분자 ≈10⁻¹⁴ S/m → 무시 (가정 3) | SE (comp1 Li₆PS₅Cl · modelc Li₅.₄PS₄.₄Cl₁.₆) PBE gap 2.066 / 2.099 eV → 'wide-gap 절연체' 수준 (절대 gap 비교 금지) | **같은 꼴의 가정** ('매트릭스는 전자 절연') 이 우리 복합 양극에서도 출발점이 된다. 우리 db 에는 SE 의 전자 전도도 값이 없다 → 누설 크기는 말할 수 없다 |
| 매트릭스가 이온 전도체일 때 | 저자가 가정 붕괴 사례로 직접 꼽는다: "ionically conductive matrices … or electrochemical conditions" (p.13) | 우리 SE 는 Li 이온 전도체다 (MLIP-MD Ea 0.253 / 0.224 eV · 단일 궤적) | Rint ② 의 전자 축에서 이온 전도가 DC 전자 경로를 더하지는 않는다. 다만 저자 경고의 '전기화학 조건' 은 우리 쪽에서 실제로 걸린다 (다음 줄) |
| 전기화학 조건 | 다루지 않음 | 산화 onset 2.256 V (grand-potential · S-limited · 층①) | 양극 전위에서 SE 가 분해되면 탄소 섬유 접합 틈의 물질이 바뀐다. 이 논문 모형 (거리만 · 고분자 일정) 밖의 축이다 — 별도로 다뤄야 한다 |
| 접촉 형성 | 거리만 (힘 · 압력 · 탄성 없음 · LJ 형상만) | E_VRH 22.06 / 27.66 GPa · B₀ 26.23 / 21.71 GPa (DFT) | 우리 복합 양극은 가압 성형이라 접촉이 압력 · 탄성에 달린다. 이 논문 모형에는 그 연결이 없다 → 우리 DEM/FE 로 이어야 한다 |
| 'DEM' 의 뜻 | 이산 요소 = 기하 표현 + MD (LJ · 조화 결합) · 마찰 · 접촉 역학 없음 | 우리 DEM (입자 역학) | **이름만 같다** — 접촉 법칙 · 하중 경로를 가져올 것은 없다 |
| 원자 단위 계산 | 없음 (DFT 0) | PBE · MLIP | 비교할 물성 축이 없다 → `comparison_vs_ours` 물성 4 축 표에 넣지 않는다 (🔧 방법 원전) |

### 7b. 🔑 층위를 갈라 쓴 결론 (보고서 · 원고용)
- **값 층**: CNT–CNT 접합 G₀ = 10⁻⁴ S (10 kΩ) 은 **CNT · 반데르발스 간격 0.34 nm · 고분자 매트릭스**의 문헌값이다 (Bartels 2019 경유). 이 논문은 이 값을 맞추거나 검증하지 않았다. VGCF–VGCF · VGCF–SE · PTFE 결합 접합의 값으로 옮기지 않는다.
- **꼴 층**: '거리만의 집중 저항 · 길이 · 힘 의존 없음' 은 이 논문의 선택이다. 우리 '길이 비례 접합' 을 지지하지도 반박하지도 않는다 (근거 0).
- **망 층**: 같은 조성에서 생성 절차로 σ 가 7 자릿수 바뀐다. 접합 매개변수보다 형상 (접촉 망 위상) 이 먼저 지배하는 영역이 있다 — 우리 복셀 FV 에서 R_j 를 실험에 맞출 때 형상을 먼저 고정해야 한다는 경고로 쓴다.

### 7c. 우리 계산으로 답할 수 있는 이 논문의 '추정' (제안 · 계산 안 함)
- **접촉 길이 의존 시험** (우리 복셀 FV): 같은 형상에서 (i) 접점당 R_j 상수 와 (ii) 겹침 길이에 비례하는 전도 g′·ℓ 를 비교한다.
  - 이 논문의 '요소 쌍당 G₀ · 간격 15 nm' 를 길이 비례로 읽으면 g′ = G₀/15 nm = 6.7×10³ S/m 가 된다 [카드 산술 · 원문 미확인 가정 — CNT 값이므로 VGCF 로 옮기지 않는다 · 꼴 비교용].
- **L_eq 진단**: L_eq = R_j · σ_f · A_f 와 섬유 길이를 비교해 접합 지배 · 고유 지배를 가른다 (§0-⑥ 방식). 우리 VGCF σ_f · A_f · R_j 값은 [D] 에 없다.
- **'CB = 정렬 억제' 반증 방식**: 우리 복합 양극에서도 '첨가 입자 (SE · 활물질) 가 섬유 정렬을 바꿔서 σ 가 바뀌는지, 위상만 바꾸는지' 를 같은 f 에서 비교하는 실험 설계로 옮길 수 있다.

## 8. DFT / 계산 방법 ★
- **code / version**: LAMMPS (판 [미확인]) + 자체 Python (NetworkX · CuPy · Numba · multiprocessing). 공개: github.com/ChenshengXU/DEM-ECP (p.14).
- **functional · vdW · pseudo · k-points · ecut · DFT+U**: 해당 없음 (원자 단위 계산 0).
- **MD**: coarse-grained 구슬–용수철.
  - LJ (ε 0.3 · σ 10.0 · 차단 25.0 · shift) · 조화 bond (100 · 15.0) · angle (100 · 180) · dihedral (180.0 1 2) · special_bonds lj 0 0 0.
  - 앙상블 · 온도 · 시간 간격 · 길이 · 전단 속도 [미확인].
- **MLIP**: 없음.
- **무질서 처리**: 무작위 배치 한 번 (앙상블 없음 · 한계 3).
- **크기**: 5×5×5 μm³ (AR 300) · 2×2×2 μm (AR 20). 요소 수는 원문에 없고 [카드 산술] ≈10⁶ (1 vol% · 5 μm 상자).
- **전기 해법**: Kirchhoff + Jacobi (허용 1×10⁻⁶ · 전처리 없음 · HPC 병렬). 주기 전위 점프 (본문) 또는 전극 · 전류 (SI) 경계.
- **특이사항**:
  - 접합 매개변수 = 문헌값 고정.
  - 선행 작업 (ref 1) 의 FVM · 실험 검증에 기대고 "rather than re-evaluating the numerical methodology itself" (p.3).

## 9. Figure set ★
| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1 | 작업 흐름 7 상자: 무작위 배치 → MD/LAMMPS (또는 제어 배향) → 거리 → 전도 행렬 → 등가 회로 + 경계 조건 → Jacobi (크롭 봄) | 우리 복셀 FV 파이프라인 (형상 → 접합 → 망 → 해법) 과 단계 대응표를 만들 때 |
| 2 | 경계 넘는 전도 비율 % vs 전단 (로그 · 1% CNT · 0.1% CB 계). 0 에서 10 % → 5 에서 ≈0.84 %. ⚠ shear 1 에서 계열이 Table S2 와 뒤바뀌어 있다 (크롭 봄) | RVE 판정 지표로 가져올 만하다. 단, 퍼콜레이션 이전에는 기준 (5 %) 미달 · 지표 정의 (개수 vs 전도) 를 우리 쪽에서 분명히 해야 한다 |
| 3 | 굴곡비 분포 step 1–9 (가로 로그). 정점 0.995 → 0.285 · 음영 0.25–≈0.39 (크롭 봄) | 섬유 굴곡 분포를 실험 (TEM · SEM) 범위에 맞추는 방식. ⚠ w 의 정의 방향이 데이터와 반대 |
| 4 | 거리–저항 도식: penetration (I) · tunneling cutoff 0.34 · neck cutoff 0.6 · polymer cutoff 1.4 nm · 세로 눈금 없음 (크롭 봄) | R_j(d) 함수 꼴의 출발점. ⚠ Table S1 · SI 코드와 0.34/0.6 nm 의 역할이 다르다 — Table S1 을 쓰고 이 그림은 개념도로만 |
| 5A–C | 섬유 3 개 접점 N1–N6 → 접촉 3 + 섬유 안 3 저항 고리 · 전극 그래프 (노드 1–10 · 매달린 가지 · 고립 노드) · 퍼콜레이션 3 상태 (C-2 = 접합 하나 병목) (크롭 봄) | 접합 = 집중 저항 · 섬유 = 접점 사이 직렬 저항의 회로 그림. 발표에서 R_j 개념도로 쓸 수 있다 |
| 6a,b | 5 μm 상자 모사 형상 (구슬 사슬 확대) vs TEM (100 nm 막대 · ref 36) — 육안 비교 (크롭 봄) | 정량 비교가 없다는 반면교사 — 우리는 굴곡 · 접촉 수를 영상에서 뽑아 대조해야 한다 |
| 7 | σ–vol% Sim (0.2–1.4 %) vs Exp (자료표 6 점) · 문턱 ≈0.5 % (크롭 봄) | 퍼콜레이션 곡선 검증 사례. 실험 = 자료표뿐 · Exp 가로 위치가 Table S4 와 최대 0.05 vol% 어긋남 |
| 8A-1–3,B | 배향 범위별 형상 · σ vs 배향 범위 (최대 1.31 S/m at 21.8° · 90° 0.0258) (쪽 그림으로 봄 · 크롭 아님) | '중간 정렬 최대' 경향 — 직선 AR 20 · 이완 없음 조건 한정. ⚠ 80° 값: 표 0.228 vs 그림 ≈0.025 |
| 9 | CB 0–0.3 vol% 3D 상자 · γ = 100–400 % 투영 · CB 가 CNT 를 잇고 휘게 하는 도식 (쪽 그림으로 봄 · 크롭 아님) | 첨가 입자 (우리: SE · 활물질) 가 섬유 망을 잇거나 휘게 하는 이중 효과의 도식 |
| 10 | σ vs 전단 (0–5) · CB 0–0.3 % · 급증이 CB 와 함께 1 → 2 → 3 으로 밀림 · 5 에서 10–15 S/m 로 모임 (크롭 봄) | 공정 변형 (우리: 가압 · 혼합) 이 퍼콜레이션 시점을 바꾸는 사례. 실현 1 개 |
| 11 | 배향각 바이올린 (전단 0–4 · 중앙값 ≈57 → 35°) · 조성 미기재 (쪽 그림으로 봄 · 크롭 아님) | 배향 분포 표기법. 등방 기준 (중앙 60° · 사분위 41.4–75.5°) 과 같이 그려야 읽힌다 |
| 12 | Herman f vs 전단 (0–5 · 네 계) · 5 에서 0.47–0.50 (쪽 그림으로 봄 · 크롭 아님) | σ 급증 시점의 f 가 계마다 다르다 (§5.10) → '정렬 억제가 원인' 이라는 인과에 대한 반례로 쓸 수 있다 |
| S1 | bond · angle · dihedral · pair 상호작용 도식 (크롭 봄) | 섬유 = 구 사슬 굽힘 강성 표현 (우리 DEM 섬유 모형 참고) |
| S2 | Jacobi 상대 오차 이력 (0–3×10⁴ 반복 · 1×10⁴ 배수에서 봉우리) (크롭 봄) | 해법 수렴 보고의 반면교사 — 바닥을 로그 축으로 · 봉우리 원인을 적어야 한다 |
| Table S1 | 접합 3 영역 식 · G₀ 10⁻⁴ · d_c 0.34 · d_t 1.4 · ξ 0.6 nm (PDF 글) | ★ R_j(d) 의 정본 식 · 값 (CNT 한정 · 민감도 범위 10⁻⁴–10⁻⁵ S) |
| Table S2 | Fig. 2 자료 (열 이름이 그림 범례와 뒤바뀜) (PDF 글) | RVE 판정 값 |
| Table S3 | Fig. 3 자료 (0.01 bin · step 9 열 합 98.4 %) (PDF 글) | 굴곡 분포 수치 |
| Table S4 | Fig. 7 자료 (Exp 6 점 · Sim 13 점) (PDF 글) | σ–vol% 곡선 수치 |
| Table S5 | Fig. 8 자료 (15 점 · 80° 값 의심) (PDF 글) | 배향 경향 수치 |
| Table S6 | Fig. 10 자료 (4 계 × 6 점) (PDF 글) | 전단–σ 수치 |
| Table S7 | Fig. 12 자료 (4 계 × 51 점) (PDF 글) | f(전단) 수치 · §5.10 검산의 근거 |

## 10. 비판 — 이 논문의 약한 곳 ★
1. **접합 모형이 검증 · 민감도 없이 문헌값이다.** G₀ · ξ · d_c · d_t 를 그대로 썼다. 원문 스스로 G₀ 범위를 10× (10⁻⁴–10⁻⁵ S) 로 적으면서 그 범위에 대한 σ 변화를 보이지 않았다. Fig. 7 '일치' 가 접합 값을 검증한다고 볼 수 없다 (형상 절차 의존이 7 자릿수라서).
2. **같은 모형을 세 가지로 서술했다.** Table S1 (3 영역 · 0.34 = 접촉 끝) · Fig. 4 (4 영역 · 0.34 = 터널 끝 · 0.6 = 목) · SI 코드 (tau_1/tau_2 · 도달 불가 분기 · 단위 섞임) 가 서로 다르다. 원문만으로는 실제 계산이 무엇인지 확정할 수 없다 — 저장소 확인이 필요하다.
3. **검증 자료가 약하다.** 실험 = 제조사 자료표 6 점이고, 매트릭스 · 공정 · 측정이 없다. 실험 범위 밖 (1.01 vol% 초과) 의 Sim 은 비교 대상이 없다. TEM 대조는 육안이다.
4. **실현 1 개 · 오차 막대 없음.** 저자가 한계 3 으로 인정했다. 문턱 근처 (0.4–0.6 vol%) 와 전단 급증점 (정수 전단 간격 1 의 해상도) 은 통계 변동이 가장 큰 곳이다.
5. **RVE 판정이 부분적이다.** Fig. 2 는 전단 두 사례만 다뤘고, 퍼콜레이션 이전에는 10 % 로 기준 미달이다. 크기 수렴은 없다. 판정 지표 정의 (개수 · 전도) 가 문장마다 다르다.
6. **굴곡 지표의 정의 방향이 데이터와 반대다** (W = A/λ 인데 이완할수록 값이 작아진다). 'step' 의 물리 의미가 없다.
7. **MD 조건이 거의 없다.** units · 시간 간격 · 온도 · 열욕 · 전단 속도 · CB 매개변수가 없다. 압축 확대 비 · '기본 이완' 길이도 없다. 재현은 저장소에 전적으로 의존한다.
8. **인과 주장이 자료보다 앞선다.**
   - 'CB → 정렬 억제 → 급증 지연': σ 급증 시점의 f 범위가 계마다 겹치지 않는다 (§5.10).
   - '정렬 → 교차 감소': 접촉 수 자료가 없다.
   - '포화 = 완전 연결': 연결성 지표가 없다.
9. **배향 사례의 일반화가 약하다** (AR 20 · 직선 · 이완 없음 · 2 μm 상자 · 반지름 미기재 · 'orientation range' 정의 없음).
10. **문턱 아래 · 전단 0 의 바닥 σ 가 설명되지 않는다** (≈3×10⁻⁷ · ≈10⁻⁵ S/m). 가정 3 과 Table S1 (d > 1.4 nm 에서 G = 0) 대로라면 0 이어야 한다. 가능한 출처 — 코드의 polyCondu 분기 · 주기 경계의 감김 · 반복 미수렴 — 중 무엇인지 원문으로는 가를 수 없다.
11. **수렴 보고와 그림이 다르다.** Fig. S2 를 'smoothly' 라고 했지만 그림에는 1×10⁴ 배수의 봉우리와 진동 띠가 있다.
12. **인용 문제** (제목 기준 주제 불일치 · 원문 그대로):
    - SI ref 6 = 수문기상 논문 ("A new metric for estimating local moisture cycling …", *J. Hydrometeorol.* 9, 576–588 (2008)) 을 GPU 거리 계산 근거로 들었다 (SI l.82).
    - 본문 ref 2 (CNT · 물 LJ 매개변수) 를 '에너지 응용' 근거로 들었다 (p.1).
    - ref 47 (CFRP 드릴링 온도 · 절삭력) 을 'CB 가 CNT 를 휜다' 근거로 들었다 (p.11).
    - ref 50 (보수된 CFRP 판 진동) 을 생성 절차 차이 근거 (48–52) 로 들었다 (p.12).
    - ref 39 (직사각 저항망 모서리 공식) 를 CNT/CB 연결성 근거로 들었다 (p.11).
    - 본문 · SI 사이 DOI 두 건 불일치 (§14a-11).
13. **SI 를 가리켰는데 SI 에 없다.**
    - "The wettability between fillers and the polymer matrix … Additional details are provided in the Supplementary Material." (p.2–3) — SI 에 젖음성 내용이 없다.
    - '선분–선분 거리' 구현 상세가 SI 에 있다고 했지만 (p.5), SI 커널은 절점 거리다.
14. **편집 흔적**:
    - p.5 "provides impwavinessroved geometrical accuracy" (쪽 그림에도 그대로 인쇄돼 있다).
    - SI 표 캡션 전부 "Date of Fig." (Data).
    - 인용 번호 '3336' · '3141,42' 깨짐.
    - "2×2×2 μm" (³ 없음).
    - p.8 "The electrical conductivity is reported in units of 10⁶ S/m." — 그림 축은 S/m 이다 (§14a-5).
    - SI 의 그림 번호 참조 오류 (RVE 를 'Fig. 1', 회로를 'Fig. 4' 로 가리킴 · SI l.41–42 · l.114 · l.150).
15. **규모 서술이 불분명하다.** 1 vol% · 5 μm 상자는 요소가 ≈10⁶ 개다 [카드 산술]. SI 커널은 전 쌍 (m×n) 결과 행렬을 채운다 — 10⁶ 요소면 10¹² 쌍이다 [카드 산술]. 그런데 이웃 목록 · 블록 처리 서술이 없고, 규모 표현은 'tens of thousands' 다.

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독
- **논문이 쓴 것**:
  - 경계 넘는 전도 비율 (Fig. 2) · 굴곡비 막대그림 (Fig. 3) · Herman 인자 (Eq. 6 · Fig. 12) · 배향각 바이올린 (Fig. 11).
  - NetworkX 그래프 구성 · 분석 · Kirchhoff + Jacobi · σ_eff (Eq. 5).
  - SI 에 그림마다 자료 표 (Table S2–S7) 를 실었다.
  - 그림은 Origin 풍 선 + 점 (Fig. 2, 7, 10, 12) · MATLAB 풍 (Fig. 3) · Excel 풍 (Fig. S2) — 도구는 원문에 없다 [미확인].
- **이 digest 에서 한 판독 · 산술 (저장 안 함)**:
  - Fig. 2 · Fig. 3 · Fig. 7 · Fig. 10 · Fig. S2: 크롭에서 축 눈금 화소로 보간했다 (로그 축은 자릿수당 화소 · Fig. 3 은 로그 2 배 축임을 표 대조로 확인).
  - Fig. 8B (80° 점) · Fig. 11: 쪽 그림으로 판독했다 (오차 큼).
  - Table S3 열 합계 · 평균 · 범위 비율 · Table S4 자릿수 차 · 지수 예시 · Table S6 × S7 급증 시점 f 범위 · 접합 R · L_eq · 요소 수 · Table S5 각도의 arctan 규칙.

## 12. 적용 인사이트 ★ (Rint ② · 탄소 섬유 접합 저항)
- ① **R_j 꼴**: 이 논문은 '접점 하나 = 거리만의 집중 저항' 이다. 우리 '긴 접촉 = 길이 비례 접합' 은 이 논문에서 **근거를 얻을 수 없다**. 인용할 때는 "거리 의존 집중 접합 (길이 의존 없음) 의 대표 사례" 로만 쓴다.
  - 저장소에서 확인할 것 하나: 평행 접촉에서 요소 쌍마다 G₀ 를 주는지 (= 암묵적 길이 비례 · 간격 15 nm) · 하나로 합치는지.
- ② **R_j 값**: 10 kΩ (G₀ 10⁻⁴ S) ~ 100 kΩ (10⁻⁵ S) 는 **CNT (r 5 nm) · 고분자 사이 반데르발스 접촉** 값이다. 우리 VGCF–VGCF · VGCF–SE 접합의 초기값 · 민감도 범위의 '외부 참고' 로만 쓴다. 터널 감쇠 2/ξ = 3.33 nm⁻¹ (0.1 nm 당 −28 %) 는 접합 틈 길이 민감도를 대략 잡는 용도로만 쓴다.
- ③ **형상 먼저**: 같은 조성에서 σ 가 7 자릿수 흔들린다 (§3c). 우리 복셀 FV 에서 R_j 를 실험 σ 에 맞추기 전에 섬유 형상 · 접촉 망 (가압 · 혼합 역사) 을 먼저 고정해야 한다. 아니면 R_j 가 형상 오차를 흡수한다.
- ④ **L_eq 진단**: R_j · σ_f · A_f 를 섬유 길이와 비교하면 접합 지배인지 섬유 고유 지배인지가 한 줄로 갈린다. 이 논문의 CNT 는 L_eq ≈0.8 μm 로 섬유 길이와 같은 차수다 — 둘 다 효력이 있다 [카드 산술].
- ⑤ **RVE 판정**: '경계 넘는 전도 경로 < 5 %' 는 값싼 지표라 우리 FV 에 이식할 만하다. 단 퍼콜레이션 근처에서 기준이 깨지고 · 지표 정의 (개수 · 전류) 를 정해야 한다. 이 논문 사례가 그 반면교사다.
- ⑥ **망 효율 지표**: σ / (φ · σ_f) (병렬 상한 대비) 를 같이 적으면 조성 · 형상이 다른 계를 비교하기 쉽다. 이 논문은 1.0 vol% 에서 2.5 %, 1.4 vol% 에서 13 % 다 [카드 산술].
- ⑦ **첨가 입자의 이중 효과**: CB 가 '잇기 (bridging)' 와 '휘게 하기 · 정렬 방해' 를 함께 한다는 도식 (Fig. 9) 은 우리 계 (SE · 활물질 입자 사이 VGCF) 에서 같은 질문을 세우는 데 쓸 수 있다. 다만 이 논문의 인과 근거는 약하다 (§5.10).
- ⑧ **해법**: Jacobi 는 수렴이 느리고 (≈10⁴ 반복대) 이력이 깨끗하지 않았다. 우리 FV 해법의 수렴은 로그 축 이력 · 전류 보존 (양 전극 전류 차) 으로 보고한다 (방법 제안 · 원문 밖).

## 13. 인용 가능 문장 (원문 그대로 · 쪽)
**도입 · 모형 구성**
1. "This work extends a previously developed discrete element method (DEM)-based conductivity calculation approach from point-like conductive particles to one-dimensional linear fillers, with carbon nanotubes (CNTs) used as the representative filler system." (p.1)
2. "CNTs are represented as chains of connected spherical computational elements, enabling filler curvature, inter-filler contacts, and conductive network topology to be incorporated into the conductivity calculation." (p.1)
3. "However, many approaches simplify CNTs as idealized straight fibers, statistical objects, or continuum phases, and therefore do not explicitly resolve CNT waviness, local contact topology, and processing-induced morphology evolution." (p.1–2)
4. "CNTs exhibit electrical conductivities on the order of 10⁶ S/m, whereas typical polymers show conductivities near 10⁻¹⁴ S/m." (p.2)
5. "… where tunneling, necking, and polymer-mediated transport are considered as distance-dependent conduction mechanisms" (p.2)
6. "The contact between the linear fillers can be approximated by contacting pairs of discretized spherical elements." (p.3 · 가정 2)
7. "The conductance contributed by the polymer matrix is so low that its contribution to the particle linkage system can be neglected." (p.3 · 가정 3)
8. "Therefore, the present study focuses on extending the validated DEM framework from spherical carbon black particles to one-dimensional CNT fillers rather than re-evaluating the numerical methodology itself." (p.3)

**RVE · 이산화 · 거리 · 회로**
9. "A quantitative tolerance criterion was introduced by limiting the contribution of cross-boundary conductive pathways to below 5% of the total conductance." (p.3)
10. "The discretization spacing was selected as three times the CNT radius, corresponding to approximately N = 100 discretization segments and Δθmax < 1°." (p.4)
11. "The inter-fiber distance was evaluated by calculating the minimum distance between neighboring line segments rather than between discretization points." (p.5)
12. "Electrical contacts between neighboring fillers were modeled using distance-dependent conductance relationships based on literature-derived interaction models." (p.6)
13. "… neighboring CNT segments were connected through interparticle contact resistances, while intrinsic CNT resistance between neighboring contact points was incorporated along the CNT backbone." (p.6)

**결과**
14. "The predicted percolation threshold is approximately 0.5 vol.%, estimated from the onset of the sharp conductivity increase in the simulated conductivity-volume fraction curve." (p.8)
15. "The electrical conductivity increased from 0.416 S/m to a maximum value of 1.25 S/m with increasing orientation range and subsequently decreased to approximately 0.228 S/m at nearly random CNT orientations." (p.8 — ⚠ 표 · 그림과 불일치 · §14a-2)
16. "Increasing CB concentration delays the rapid increase in electrical conductivity during shear deformation." (p.9)

**해석 · 논의**
17. "In highly aligned configurations, CNTs become nearly parallel to each other, which reduces inter-fiber intersections and limits conductive pathway formation despite alignment along the conduction direction." (p.11 · 해석)
18. "However, the present simulations also show that this local bridging effect does not necessarily lead to an immediate improvement in macroscopic conductivity." (p.11)
19. "Consequently, increasing CB content promotes local conductive cluster formation while disrupting long-range conductive pathways between the electrodes." (p.12 · 해석)
20. "It should be noted that the conductivity values obtained at similar CNT loading are not directly comparable among the different simulation cases because different morphology-generation protocols and CNT geometries were used for different purposes." (p.12)
21. "The absolute conductivity values are affected by the corresponding CNT loading, CNT aspect ratio, relaxation history, and morphology-generation protocol, whereas the reported trends within each simulation group remain internally consistent." (p.13)

**한계 · 설계 지침**
22. "This assumption may become invalid for intrinsically conductive polymers, ionically conductive matrices, highly plasticized systems, or materials operating under high humidity, high temperature, or electrochemical conditions." (p.13 · 한계 1)
23. "Ensemble averaging over multiple random realizations would further improve the statistical robustness of the predicted conductivity." (p.13 · 한계 3)
24. "The filler orientation state should be controlled carefully, since excessive alignment can reduce inter-fiber contacts, whereas full random orientation can reduce directional conductivity." (p.13)

**SI · 공개**
25. "In both cases, the specific resistance is modeled as a function of the initial surface-to-surface distance between fibers and particles." (SI p.3 l.64–65)
26. "The maximum conductance Cutoff is set at 1.4 nm (4)." (SI p.3 l.70–71)
27. "G₀: Contact conductance (here 10⁻⁴, typically 10⁻⁴–10⁻⁵ S)" (SI p.3 l.74)
28. "A convergence tolerance of 1 × 10⁻⁶ (relative error) was adopted for all simulations." (SI p.6 l.168–169)
29. "The code used for topology generation and electrical conductivity calculation is available at: https://github.com/ChenshengXU/DEM-ECP" (p.14)

**우리 쪽 한 줄 (랩 표기 · 영문 초안)**
- "Xu et al. (2026) model CNT–CNT junctions as lumped, distance-only conductances (G₀ = 10⁻⁴ S for d ≤ 0.34 nm, exponential tunneling decay with ξ = 0.6 nm up to 1.4 nm, taken from Bartels et al. 2019), with no dependence on contact length or contact force."

## 14. 주의 / 한계 (인용 규율)
- 모든 σ 는 **계산값**이다 (실현 1 개). 실험값은 Fig. 7 의 자료표 6 점뿐이다.
- 사례 셋 (σ–vol% · 배향 · 전단) 의 절대값을 서로 비교하지 않는다 (저자 경고 · p.12–13).
- 접합 값 (G₀ · ξ · d_c · d_t) 은 **문헌 소환값**이다. 이 논문이 측정하거나 맞춘 값이 아니다. CNT · 고분자 계 밖으로 옮기지 않는다.
- 0.34 · 0.6 · 1.4 nm 를 인용할 때는 **어느 서술 (Table S1 · Fig. 4 · 코드)** 의 역할인지 같이 적는다.
- '정렬 억제가 CB 지연의 원인' 은 저자 해석이다. 우리 검산 (§5.10) 과 같이 인용한다.

### 14a. 원문 내부 불일치 (확인한 산술 포함)
1. **Fig. 2 ↔ Table S2 계열 뒤바뀜.** shear 1 에서 그림 보라 (1 vol.% CNT) ≈8.4 · 주황 (CB) ≈3.3 [판독]. Table S2 는 '1% CNT' 3.30 · 'CB' 8.35 다. shear 5 에서도 그림 보라 ≈0.83 · 주황 ≈0.85 vs 표 0.844 · 0.832 로 같은 방향으로 뒤바뀐다. Fig. 10 퍼콜레이션 시점 (순수 CNT 1 · CB 2) 및 p.3 의 '< 5 % after network formation' 과 맞는 쪽은 Table S2 열 이름이다.
2. **Fig. 8B ↔ Table S5 ↔ 본문 (80° · 최대값 · 캡션 각).**
   - Table S5 80.0° = 0.228 S/m. 그림의 80° 점은 ≈0.025 [판독 · 쪽 그림 p.10]. 이웃 72.6° = 0.0359 · 90° = 0.0258 이라 0.228 이면 단조가 깨진다.
   - 본문 p.8 은 0.228 을 인용한다.
   - 본문 '최대 1.25 S/m' vs 표 최대 1.31 (21.8° · 1.25 는 16.7°).
   - 캡션 각 5.73° · 31.4° vs 표 5.71 · 31.0.
3. **굴곡비 정의 ↔ 데이터 방향.** Eq. 2 W = A/λ (곧으면 0) 인데, 이완 전 step 1 = 0.995 이고 '더 휜' step 9 = 0.29 다. 또 Table S3 step 9 열 합 = 98.38 % (다른 열 100 % · step 8 = 100.03 %) [카드 산술].
4. **Fig. 7 Exp 가로 위치 ↔ Table S4.** 그림 ≈0.48 · 0.71 · 0.96 vs 표 0.505 · 0.670 · 1.01 [판독 ±0.01]. 세로 값은 일치한다.
5. **단위 문장.** "The electrical conductivity is reported in units of 10⁶ S/m." (p.8) vs Fig. 7 · Table S4 의 단위 S/m (값 10⁻⁸–10³). 아마 CNT 고유 전도도 (ref 20) 를 말하려던 문장이다 (해석).
6. **접합 영역 · 차단 거리.**
   - Table S1: 0.34 nm = 접촉 끝 (터널 시작) · 1.4 nm = 터널 끝 · 0.6 nm = 감쇠 길이 ξ.
   - Fig. 4: 0.34 = 'tunneling cutoff' · 0.6 = 'neck cutoff' · 1.4 = 'polymer cutoff'.
   - SI 코드: 0.34 / 0.6 / 1.4 = 분기점 (tau_1 · tau_2).
   - 영역 수 3 (Table S1 · SI l.68–69 · 본문 p.6) vs 4 (Fig. 4).
   - 코드의 목 · 고분자 분기는 d ≤ 1.4 에서 닿지 않는다. 고분자 분기는 CNT–CNT 에서 (r1+r2)/20 = 0.5 nm < 1.4 라 아예 닿지 않는다 [카드 산술 · nm 가정].
7. **경계 조건.** 본문 Eq. 3 = 주기 전위 점프 (ΔU 부과). SI l.145–148 = 경계면에서 섬유를 + / − 극에 잇고 'known current I' 부과. Fig. 5B = +V(DC) 전극과 접지.
8. **거리 계산.** 본문 p.5 = 선분–선분 최소 거리 vs SI 커널 = 절점 중심 거리 − 반지름 합 (SI l.105–108). 본문은 상세가 SI 에 있다고 한다.
9. **AR ↔ 분절 수.** r = 5 nm · AR 300 · 간격 3r = 15 nm · N ≈ 100 → 100 × 15 nm = 1.5 μm. AR = L/d 이면 L = 3 μm (N ≈ 200) 이라 맞지 않는다. AR = L/r 이면 맞는다. 원문은 정의를 적지 않는다 [카드 산술].
10. **Fig. S2 서술.** "converges smoothly" vs 그림의 1×10⁴ · 2×10⁴ 봉우리 (>3×10⁻⁴) 와 진동 띠.
11. **참고문헌 DOI** (본문 ↔ SI · 원문 그대로).
    - Luo & Sommer (*Comput. Phys. Commun.* 2009; 180: 1382–1391): 본문 ref 57 = 10.1016/j.cpc.2009.01.028 · SI ref 3 = 10.1016/j.cpc.2009.02.012.
    - Wang et al. (*ACS Omega* 2022; 7: 28847–28856): 본문 ref 1 = 10.1021/acsomega.2c01755 · SI ref 5 = 10.1021/acsomega.2c03392.
    - 어느 쪽이 맞는지는 원문만으로 정하지 않는다.
12. **자금 기관명.** 455622343 이 감사 절에서는 'German Research Foundation (DFG)', 자금 절에서는 'Deutscher Fondsverband' 다 (p.14).
13. **전단 '안정' 서술.** "gradually stabilizes beyond 100% shear strain" (p.9) vs Table S6 — CB 계는 200–300 % 에서 급증하고, 순수 CNT 도 100 → 500 % 에서 ×9.5 오른다.
14. **Herman f 서술.** 'CB 가 f 를 낮춘다' vs Table S7 — shear ≤ 0.3 에서는 CB 계가 크고, 5.0 에서는 0.1% CB 0.503 > 순수 0.499 다.

### 14b. 남은 [미확인]
- 코드 변수 값: M · ConduQuan · tau_1 · tau_2 · R_in · CNTCondu · polyCondu · pix · Mu.
- CB 크기 · LJ 매개변수.
- MD units · 시간 간격 · 온도 · 열욕 · 전단 속도 · 'step' 의 의미.
- 압축 확대 비.
- 'orientation range' 정의.
- Fig. 11 조성.
- 매트릭스 고분자.
- 실험 자료 조건.
- 평행 접촉 처리.
- 고립 군집 처리.
- 어느 저장소 판이 이 논문 계산인지.

## 15. 기법 용어 미니사전
- **DEM (이 논문의 뜻)**: 충전재를 구 요소로 나눠 표현하는 틀. 이 논문에서는 접촉 역학 (마찰 · 탄성 접촉력) 없이 MD (LJ · 조화 결합) 로 움직인다. 우리 DEM (입자 역학) 과 다르다.
- **RVE (대표 체적 요소)**: 통계적으로 물질 전체를 대표하는 계산 상자. 여기서는 '경계 넘는 전도 경로 < 5 %' 로 판정했다.
- **PBC (주기 경계)**: 상자 밖으로 나간 섬유가 맞은편으로 들어오는 경계.
- **퍼콜레이션 문턱**: 상자를 가로지르는 연결 경로가 처음 생겨 σ 가 급증하는 충전 비율 (여기 ≈0.5 vol%).
- **접촉 전도 G₀**: 두 섬유 표면이 반데르발스 거리 (d_c) 안일 때의 접합 전도 (여기 10⁻⁴ S).
- **터널 전도 · 감쇠 길이 ξ**: 나노미터 틈을 건너는 전자 전도. G = G₀ exp[−2(d − d_c)/ξ] 로 줄어든다.
- **차단 거리 d_t**: 그 너머에서 접합 전도를 0 으로 두는 거리 (여기 1.4 nm).
- **in-material / between-material 저항**: 한 섬유 안 접점 사이 저항 / 다른 섬유 접점 사이 접합 저항.
- **굴곡비 (waviness) w = A/λ**: 중심선 진폭 / 파장 (이 논문 데이터는 방향이 반대로 보인다 · §14a-3).
- **Herman 배향 인자 f = (3⟨cos²θ⟩ − 1)/2**: 1 = 완전 정렬 · 0 = 무작위.
- **바이올린 그림**: 분포 밀도 윤곽 + 중앙값 (흰 점) + 사분위 상자.
- **Kirchhoff 전류 법칙 · C·U = I**: 각 노드에서 전류 합 0 → 전도 행렬 C 와 노드 전위 U 의 선형계.
- **Jacobi 반복**: 각 노드 전위를 이웃 전위로 독립 갱신하는 정상 반복법. 병렬에 쉽고 수렴은 느리다.
- **LJ 퍼텐셜**: 4ε[(σ/r)¹² − (σ/r)⁶] — 가까우면 밀고 차단 거리 안에서는 당긴다.
- **harmonic bond / angle / dihedral**: 결합 길이 · 꺾임각 · 비틀림각의 평형값에서 벗어나면 에너지가 오르는 결합 퍼텐셜 (Fig. S1).
- **NetworkX**: Python 그래프 라이브러리 (ref 38).
- **CUDA · CuPy · Numba**: GPU 계산 · Python GPU 배열 · JIT 컴파일 도구.
- **FFF (fused filament fabrication)**: 필라멘트 용융 압출 3D 프린팅. 노즐 유동이 섬유를 정렬시킨다.
- **CB (carbon black)**: 구에 가까운 탄소 입자 충전재.
- **AR (aspect ratio)**: 길이 / 지름 (또는 길이 / 반지름 — 이 논문은 정의를 적지 않는다).

## 16. 인용 카드에 돌려줄 답
- 이 실행에서는 다른 litdb digest 를 볼 수 없다. 이 논문을 인용하는 카드 · 이 논문이 인용한 litdb 카드가 있는지 확인하지 못했다 (메인 세션 grep).
- 후보 확인 대상: Bartels et al. 2019 (본문 ref 31 · SI ref 4 — 접합 값의 1 차 출처) · Fisher et al. 2003 (ref 36 — 굴곡비 범위) 의 digest 가 litdb 에 있는지.

<!-- 끝 보고
slug: xu2026_dem_cnt_polymer_composite_conductivity
크롭: 21 장 (본 것 10 = fig_1 · 2 · 3 · 4 · 5 · 6 · 7 · 10 · S1 · S2 / 안 본 것 11 = fig_8 · 9 · 11 · 12 (쪽 그림으로만 봄 · 크롭 아님) + tab_S1–S7 (PDF 글로 읽음)).
  SI 표 캡션이 표 아래에 있어 tab_S2–S7 크롭이 한 칸 밀렸을 수 있다 (확인 필요).
  추출기 경고 fS3–fS12 는 오탐 (SI p.1 'Figures S1 to S2').
핵심 값:
  · 접합 G₀ = 10⁻⁴ (S · 보통 10⁻⁴–10⁻⁵) · d_c 0.34 · d_t 1.4 · ξ 0.6 nm (Table S1 · 출처 Bartels 2019) → 접촉 접합 10 kΩ · 1.4 nm 에서 342 kΩ [카드 산술].
  · 퍼콜레이션 ≈0.5 vol% (r 5 nm · AR 300 · 5 μm 상자) · 1.0 vol% 251 S/m (Table S4).
  · 같은 1 vol% 에서 생성 절차로 7.2 자릿수 차 (251 vs 1.53×10⁻⁵ S/m).
원문 내부 불일치:
  · Fig. 2 ↔ Table S2 계열 뒤바뀜.
  · Table S5 80° 0.228 ↔ Fig. 8B ≈0.025 (본문 p.8 도 0.228) · 본문 최대 1.25 ↔ 표 1.31.
  · waviness 정의 (A/λ) ↔ 데이터 방향 · step 9 열 합 98.4 %.
  · Fig. 4 ↔ Table S1 ↔ SI 코드의 0.34/0.6/1.4 nm 역할 (코드 목 · 고분자 분기 도달 불가).
  · 경계 조건 (주기 전위 점프 vs 전극 · 전류).
  · 거리 (선분 vs 절점).
  · Fig. 7 Exp 가로 위치 ↔ Table S4 (최대 0.05 vol%).
  · p.8 '10⁶ S/m 단위' 문장.
  · Fig. S2 'smoothly' vs 봉우리.
  · 참고문헌 DOI 2 건 (Luo & Sommer · Wang 2022 본문 ↔ SI).
  · 자금 기관명 (DFG vs Deutscher Fondsverband).
  · SI ref 6 수문기상 논문 오인용.
남은 [미확인]:
  · 코드 계수 값 (M · ConduQuan · tau_1 · tau_2 · R_in · CNTCondu · polyCondu · pix · Mu).
  · 평행 (긴) 접촉을 요소 쌍마다 접합으로 세는지 — Rint ② 길이 비례 문제의 열쇠.
  · CB 크기 · MD 조건 (units · 시간 간격 · 온도 · 전단 속도).
못 한 것:
  · GitHub DEM-ECP 저장소 미열람 (원문 p.14 에 주소 인쇄됨 확인).
  · fig_8/9/11/12 크롭 미첨부 (쪽 그림 판독만) · tab 크롭 미열람.
  · talks 대기열 · 다른 digest 대조 못 함.
INDEX 행 제안:
  | xu2026_dem_cnt_polymer_composite_conductivity | ✅ | Xu · Verestek · Schmauder, Polym. Polym. Compos. 34 (2026) — CNT=구 사슬 DEM + LAMMPS 형상 + 거리 3영역 접합 (G₀ 1e-4 S · 0.34/1.4 nm · ξ 0.6 nm) + 저항망 Jacobi · 문턱 ≈0.5 vol% · 🔧 방법 원전 (Rint ② 접합 꼴 · 길이 의존 없음) · 코드 github.com/ChenshengXU/DEM-ECP |
comparison_vs_ours: 없음 (물성 4 축 대상 아님).
  🔧 방법 원전 블록 후보: "탄소 섬유 접합 = 거리만의 집중 저항 (접촉 G₀ = 10⁻⁴ S · 터널 exp(−2(d−0.34)/0.6) · 1.4 nm 차단) · 접촉 길이 · 힘 의존 없음 · 형상 생성 절차가 σ 를 7 자릿수 좌우 → Rint ② R_j 는 형상 고정 후 맞춘다."
-->
