<!-- digest 2026-11-30 · OpenAI API (litdb-curator 절차)
     크롭 10장 = 본문 그림 6장 + 본문 표 4장. 첨부로 본 그림: fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_6.png.
     안 본 크롭: tab_1.png, tab_2.png, tab_3.png, tab_4.png — Table 1–4의 수치·표제·각주는 PDF 글 층에서 읽었다. 식 (1)·(2)의 기호 및 Table 1의 방향 표기는 쪽 그림으로 봄 (크롭 아님). 손 크롭 없음.
     PDF p.1–7 ↔ 인쇄 p.21958–21964 (이하 p.는 PDF 쪽). SI는 로컬 파일명과 p.6의 자료 설명만 제공됨. ZIP 내부 구조 파일과 XLSX 셀은 열람하지 않았다. -->

# Atomic Structure of the Lithium–Lithium Oxide Interface from First Principles — Orlandi et al. (*ACS Applied Materials & Interfaces*, 2025)

> slug `orlandi2025_li_li2o_interface_atomic_structure_dft` · DOI `10.1021/acsami.4c22106` · type `DFT` · PDF `litdb/inbox/c7. Atomic_Structure_of_the_Lithium_Lithium_Oxide_Interface_from_First_Principles.pdf` · digested `2026-11-30`
> elements: Li, O
> methods: DFT, Bader, elastic
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-30 · 메인 세션 대조 2026-11-30 (로컬 PDF 글 층 — Table 4 γ_int 0.644 · 0.194 · 0.449 · Table 3 0.677 J m⁻² 일치 · ⛔ γ_int 는 W_ad 아님 · 부속 zip (계면 구조 9) · xlsx 는 API 에 안 보냄 · 그림 판독은 대조 안 함)

## 0. 읽는 목적 — 이 논문에서 가져올 것

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| 반응 뒤 Li 금속은 어느 상과 접하는가? | 산화물 전해질계에서 **이미 형성된 SEI의 금속 쪽 안층**을 결정질 Li₂O로 놓고, 그 층과 금속 Li 사이를 모델링한다. 전해질이 환원되어 Li₂O가 생기는 과정이나 SEI 전체를 계산한 것이 아니다. 안층 조성의 실험 근거는 선행연구이고, 이 논문의 결과는 주어진 두 상의 접촉 구조다. | [인쇄] p.1 초록, p.2 Introduction·Methods |
| DFT 함수·분산 보정·경계조건은? | VASP, PAW, GGA-PBE, 평면파 500 eV, Gaussian smearing 0.03 eV, 에너지/힘 수렴 \(10^{-4}\) eV / \(10^{-2}\) eV Å⁻¹. Monkhorst–Pack \(k_i\sim30/a_i\); 벌크 Li와 Li₂O는 각각 방향당 20, 15. 전 방향 주기경계, 진공 방향 셀 길이에 >15 Å를 더하고 그 방향 \(k=1\). 기본은 영압 완화. **별도 분산 보정의 종류·사용 여부는 원문에 없음.** | [인쇄] p.2 Methods, p.3 기준 벌크·표면 0 bar. vdW 입력 [미확인] |
| 어떤 셀을 만들고 어디에 변형을 주었나? | BCC Li와 antifluorite Li₂O의 저지수 방향 길이를 정수배 10까지 대조하고, 더 무른 **Li를 Li₂O에 맞추는 초기 변형**을 2% 이내로 선별했다. 네 면쌍 중 산화물 (100)·(111)은 O/Li 종단을 나눠 직접 접촉 후보가 여섯이다. 이들의 면내 길이·방향별 변형·원자수는 §3a. 완화 셀의 면내 탄성 에너지는 두 재료를 모두 고려한다. | [인쇄] p.2 Table 1·Methods, p.3 Table 3·식 (1) |
| 계면 원자 배열은 어떻게 찾았나? | 진공을 둔 슬랩에서 두 결정을 면내 두 방향으로 상대 병진하고 약 0.3 Å 간격으로 이온을 완화했다. 이 \(\gamma\)-surface의 최저점 후보를 셀과 함께 다시 완화하고 슬랩 두께에 대한 에너지 수렴을 검사했다. 이어 직접 접촉에서 보인 **O 바로 위 Li 배열**을 더 잘 실현하도록 strained FCC Li를 의도적으로 넣고, 바깥쪽 BCC Li까지 붙인 구조를 재완화했다. FCC가 매번 자발적으로 핵생성했다는 탐색 결과가 아니다. | [인쇄] p.2–3 Methods, p.3–5 Fig. 1–3 |
| 어느 계면 에너지가 가장 낮고, 변형 보정은 무엇을 바꾸나? | Li-rich, 벌크 BCC Li까지 포함한 후보 중 **Li₂O(110)/Li\(_{\rm FCC}\)(110)/Li\(_{\rm BCC}\)(100)**가 최저다. 면적당 계면 에너지는 변형 포함 **0.644**, 조화 탄성항 차감 후 **0.449 J m⁻²**. 직접 BCC 접촉 중 최저는 Li₂O(110)/Li(111)의 **0.677 / 0.669 J m⁻²**다. O-rich로 바꾸면 비화학량론 종단의 순위가 달라진다. | [인쇄] p.3 Table 3, p.4 Table 4, p.5 Results. 두 수의 순서 = 포함 / 차감 |
| Li–O 결합·배위수의 근거는? | 직접 BCC 접촉에서도 첫 금속 Li층이 첫 산화물 O층 위에 부분적으로 정렬하고, FCC를 두면 이 면내 정렬이 한층 규칙적이다. (110)/FCC에서는 전하밀도 변화가 계면에 집중되며 **산화물 내부**의 층별 Li–O 거리는 (110) 자유 표면의 분포와 거의 같다. O-종단 (100)/BCC에서는 내부 거리도 넓게 갈라진다. **계면 원자별 배위수, 이웃 판정 거리, 배위수 분포는 원문에 없음.** | [인쇄] p.4–5 Fig. 2–6 및 본문. [판독] p.5 Fig. 6의 층별 거리·비율은 §5b. 계면 CN [미확인] |
| 점착 일 \(W_{\rm ad}\)인가? 보고서 §8-2·§8-5에서 우리 고정 기하 분리와 무엇을 대조할 수 있나? | **이 논문은 \(W_{\rm ad}\)를 보고하지 않는다.** 결합 셀에서 벌크·외부 자유 표면·화학 퍼텐셜 기준을 빼서 \(\gamma_{\rm int}\)를 구한다. 우리 질문은 *특정 반응 뒤 구조를 어디에서 잘라 어느 원자를 어느 쪽에 남긴 두 끝점 사이의 일인가*이다. 이 논문은 붙은 상태의 후보와 기준상 선택에는 근거를 주지만, 같은 기하로 떼어낸 총에너지나 분리 끝점은 주지 않는다. | [인쇄] p.2–3 Methods·식 (2), p.4–5 FCC/BCC 복합 구조. 고정 기하 분리 일·거리별 분리 곡선은 원문에 없음 [미확인]. 적용은 §7 |

이하 `[인쇄]`는 이 논문에 적힌 값, `[판독]`은 첨부 크롭의 눈금 보간, `[카드 산술]`은 출발값과 식을 밝힌 재계산이다. 표 머리에 붙인 표지는 해당 열의 모든 수치에 적용한다. `[미확인]`은 **받은 자료에서** 확인할 수 없다는 뜻이며, 미열람 SI에도 없다는 판정은 아니다.

## 1. 한 줄 요약

Li 금속에 접한 Li₂O에서는 **자유 표면 에너지가 가장 낮은 면**과 **금속과 가장 안정하게 맞닿는 면**이 다르다. 저자들의 Li-rich 후보에서는 얇은 FCC Li가 Li₂O(110)의 O 배열과 금속 Li를 맞춰 주어, 더 큰 탄성 비용을 치르고도 BCC Li까지 이어지는 전체 계면 에너지가 낮아졌다. 이는 **붙은 구조의 안정성**에 대한 결과이지 **그 구조를 떼는 일**의 측정값이 아니다.

## 2. 메타 · 동기 · 자료 범위

| 항목 | 내용 |
|---|---|
| 저자 | Giovanni Orlandi · Jun Li · Steven D. Kenny · Enrique Martinez\* |
| 소속 | Orlandi: Clemson University, School of Mechanical and Automotive Engineering. Li·Kenny: Loughborough University, Department of Materials. 교신 Martinez: Clemson University, School of Mechanical and Automotive Engineering and Material Science and Engineering. [인쇄] p.6 |
| 서지 | *ACS Appl. Mater. Interfaces* **17**, 21958–21964 (2025). DOI `10.1021/acsami.4c22106`. 접수 2024-12-16, 수정 2025-03-20, 수락 2025-03-21, 출판 2025-03-28. [인쇄] p.1 |
| 계 · 연구유형 | 금속 Li / 결정질 Li₂O. 별도 표시 없는 Li는 BCC. FCC는 산화물과 BCC 사이에 놓을 수 있는 변형된 금속층이다. 정적 제일원리 계산이며 전지 제작·사이클 시험은 하지 않았다. [인쇄] p.2, p.4–5 |
| 동기 | Hobold et al.을 인용해 여러 산화물 전해질계 SEI에서 Li₂O의 높은 출현 빈도와 Coulombic efficiency와의 관련성을 소개한다. Guo·Gallant의 계면 수송 연구와 달리 여기서 묻는 것은 **Li와 Li₂O가 어느 면과 원자 배열로 만나는가**이다. [인쇄] p.2 Introduction |
| 자료 공개 | 저자 설명은 “POSCAR files for all VASP-relaxed interface configurations (ZIP)”과 “Calculations of bulk, surface, interface, and strain energies (XLSX)”이다. [인쇄] p.6 Associated Content. 이번 목록은 `Sup1) … .zip`, `Sup2) … .xlsx`, `Sup3) … .zip`이다. 두 ZIP의 역할 구분, 실제 좌표와 시트 값은 [미확인]. |
| 지원·이해관계 | Clemson University startup package·Palmetto 계산 자원·Creative Inquiry program. 저자는 경쟁적 금전 이해관계가 없다고 밝혔다. [인쇄] p.6 |

## 3. 핵심 수치 총정리

### 3a. 직접 Li₂O/BCC Li 후보 — 면내 정합과 원자수

방향은 **Li에 가한 초기 길이 변화**의 방향으로, Table 1 표기를 옮겼다. 면적 열의 두 길이는 **선별 단계**의 면내 길이이지 식 (2) 분모의 완화 후 면적을 다시 잰 값이 아니다.

| Li₂O / BCC Li | Li 변형 1 · 2 [인쇄] p.2 Table 1 | 면내 길이 (Å × Å) [인쇄] p.2 Table 1 | 길이의 곱 (Å²) [카드 산술] | 완화 계산 원자수 [인쇄] p.3 Table 3 |
|---|---|---|---:|---|
| (110)/(100) | +0.34% [010], −0.67% [001] | 24.15 × 17.1 | 412.965 | 604 |
| (110)/(111) | +1.38% [112], −0.67% [110] | 17.1 × 24.15 | 412.965 | 564 |
| (111)/(111) | +1.38% [112], +1.38% [110] | 17.1 × 9.87 | 168.777 | O-종단 342 · Li-종단 414 |
| (100)/(100) | +1.38% [010], +1.38% [001] | 13.95 × 13.95 | 194.6025 | O-종단 614 · Li-종단 542 |

Table 3은 (110)/(100)과 (110)/(111) 두 셀 모두에 **상당한 전단 변형**이 있었다고 각주를 단다. 따라서 “초기에 축 길이 불일치가 작았다”와 “완화된 계면이 원래 격자를 거의 유지했다”는 다른 말이다. FCC 삽입 셀의 최종 원자수와 금속층별 원자수는 본문에 대응 표가 없다 [미확인].

### 3b. 자유 표면 에너지 — 식 (2)의 외부 표면 기준

단위 J m⁻². 자체 DFT와 저자들이 Table 2에 실은 **문헌 소환값**은 구분한다. 기준 벌크와 자유 표면은 0 bar에서 계산했다 [인쇄, p.3].

| 자유 표면 | 이 논문 DFT [인쇄] p.3 Table 2 | 선행문헌 범위·근삿값 [인쇄] 같은 표 |
|---|---:|---:|
| Li(100) | 0.440 | 0.46–0.48 |
| Li(110) | 0.486 | 0.49–0.51 |
| Li(111) | 0.532 | 0.54–0.56 |
| Li₂O(100), O-종단 | O-rich 1.85 · Li-rich 6.23 | 각각 ∼1.9 · ∼6.2 |
| Li₂O(100), Li-종단 | O-rich 6.44 · Li-rich 1.89 | 각각 ∼6.2 · ∼1.9 |
| Li₂O(110) | 0.910 | 0.897 |
| Li₂O(111) | 0.523 | 0.481 |

**해석의 열쇠:** 자유 Li₂O에서는 (111)이 (110)보다 낮다. 그렇지만 Li와 붙은 뒤에는 (110)이 유리한 후보를 만든다. 반면 BCC Li 쪽에서는 자유 표면 에너지가 가장 작은 (100)을 FCC/BCC 접속 모델의 바깥 금속 방위로 택했다 [인쇄, p.4]. 자유 표면 순위만으로 양쪽 계면 방위를 정한 것이 아니다.

### 3c. 직접 접촉의 계면 에너지 — 화학 환경과 변형 차감을 분리

단위 J m⁻². 앞 열은 결합 셀에서 벌크·외부 표면 등을 뺀 **변형 포함 계면 에너지**다. 뒤 열은 같은 구조에서 면내 조화 탄성 에너지를 **계산으로 차감한 값**이다. 변형을 없앤 뒤 다시 원자를 완화한 별도 구조가 아니다.

| Li₂O / BCC Li | 화학 환경 | \(\gamma_{\rm int}\) [인쇄] p.3 Table 3 | \(\gamma_{\rm int}-E_{\rm strain}/A\) [인쇄] 같은 표 |
|---|---|---:|---:|
| (110)/(100) | 단일값 | 0.749 | 0.736 |
| (110)/(111) | 단일값 | 0.677 | 0.669 |
| (100)/(100), O-종단 | O-rich | −3.171 | −3.222 |
| 〃 | Li-rich | 1.396 | 1.345 |
| (100)/(100), Li-종단 | O-rich | 5.768 | 5.715 |
| 〃 | Li-rich | 1.211 | 1.158 |
| (111)/(111), O-종단 | O-rich | −1.262 | −1.310 |
| 〃 | Li-rich | 4.288 | 4.240 |
| (111)/(111), Li-종단 | 표에 단일값 | 0.999 | 0.955 |

- **Li-rich:** 직접 접촉끼리는 Li₂O(110)/Li(111)이 최저이고, 다음이 Li₂O(110)/Li(100)이다. 구조가 더 흐트러져 보이는 두 (110) 후보가 질서정연해 보이는 다른 후보보다 낮다 [인쇄, p.3 Table 3·Fig. 1].
- **O-rich:** O-종단 (100)/(100)의 −3.171 J m⁻²가 나온다 [인쇄, p.3 Table 3]. 이는 산소가 풍부한 저장소 기준의 계면 초과 에너지다. **음의 분리 일**이 아니다. “(110)이 최저”라는 결론에는 Li 금속에 접한 **Li-rich 조건**을 붙여야 한다.
- **Table 4가 실은 변형항:** FCC를 포함한 복합 구조 0.194, (111)/(111) Li-종단 0.044, (100)/(100) Li-종단 0.054, (100)/(100) O-종단 0.051, (111)/(111) O-종단 0.048 J m⁻² [인쇄, p.4 Table 4, Li-rich]. 직접 (110) 두 행은 Table 4에 없다. Table 3의 표시값 차이는 각각 \(0.749-0.736=0.013\), \(0.677-0.669=0.008\) J m⁻² [카드 산술, p.3 Table 3]이며, 별도로 인쇄된 전단 에너지로 읽으면 안 된다.

### 3d. FCC를 어디까지 포함하느냐에 따른 에너지

| 계산 대상 | 변형 포함 / 차감 후 (J m⁻²) | 읽는 법 |
|---|---:|---|
| Li₂O(110)/Li\(_{\rm FCC}\)(110) | 0.456 / 0.286 | [인쇄] p.4. 산화물 쪽 경계만 모델링. 바깥 벌크 BCC에 연결하는 비용이 없다. |
| Li\(_{\rm FCC}\)(110)/Li\(_{\rm BCC}\)(100) | 0.280 / 0.265 | [인쇄] p.4. 두 금속 구조 사이의 경계만 모델링. |
| 두 독립 계산의 합 | 0.736 / 0.551 | [인쇄] p.4. 각각 \(0.456+0.280\), \(0.286+0.265\). |
| Li₂O(110)/Li\(_{\rm FCC}\)(110)/Li\(_{\rm BCC}\)(100), 셀 전체 재완화 | **0.644 / 0.449** | [인쇄] p.4 Table 4, p.5 본문. **얇은 중간층의 양쪽 경계가 함께 있는 셀**의 값. |
| 전체 재완화에 따른 합 대비 감소 | 0.092 / 0.102 | [카드 산술] \(0.736-0.644,\ 0.551-0.449\), p.4–5. 저자는 가까운 두 경계의 유리한 상호작용을 제안한다. |
| 최저 직접 BCC 접촉 대비 감소 | 0.033 / 0.220 | [카드 산술] \(0.677-0.644,\ 0.669-0.449\), p.3 Table 3·p.4 Table 4. 변형을 포함해도 순위는 유지되지만 격차는 작아진다. |

가장 작은 숫자 **0.286**을 “벌크 Li 음극까지 포함한 최저 계면 에너지”로 고르면 FCC/BCC 경계를 빠뜨린다. 반대로 복합 셀의 **0.644**를 순수 Li₂O/FCC 경계 하나의 물성으로 배정해도 안 된다. FCC층 수를 체계적으로 바꿔 최적 두께를 정하는 일은 저자들이 후속 과제로 남겼다 [인쇄, p.5].

## 4. DFT · 셀 · 탐색 · 에너지 정의 ★

### 4a. 전자구조 및 완화 조건

| 항목 | 설정과 재현 시 주의 |
|---|---|
| 코드·기저·함수 | VASP, PAW, GGA-PBE, 평면파 cutoff 500 eV [인쇄, p.2]. VASP 버전, PAW 데이터셋 명·원자가 구성, 별도 전하밀도 cutoff, DFT+U 입력, D3 등 분산 보정은 [미확인]. **“PBE 명시, vdW 별도 기재 없음”**이 재인용 가능한 표현이다. |
| 점유·수렴 | Gaussian smearing 폭 0.03 eV, 총에너지 기준 \(10^{-4}\) eV, 원자 힘 기준 \(10^{-2}\) eV Å⁻¹ [인쇄, p.2]. Smearing 폭은 전지의 작동 온도가 아니다. |
| \(k\)-mesh | Monkhorst–Pack, 방향별 \(k_i\sim30/a_i\); 벌크 완화 시 Li \(20\times20\times20\), Li₂O \(15\times15\times15\); 진공 방향 1 [인쇄, p.2]. 각 계면의 반올림 후 면내 정수 mesh는 [미확인]. |
| 기계·경계조건 | 별도 지정이 없으면 영압에서 셀 형상·부피·원자 위치를 허용해 완화. 계면 후보는 모두 외부 자유 표면이 있는 진공법을 사용했다. 셀의 진공 방향 길이에 >15 Å 추가, 전 방향 주기경계 [인쇄, p.2]. 실제 진공과 슬랩의 최종 두께, dipole correction, 원자별 고정 마스크는 [미확인]. |
| 슬랩 두께 수렴 | 자유 표면·계면 에너지가 수렴할 때까지 두께를 늘렸다. 계면 자체의 수렴을 볼 때는 슬랩에 축적되는 변형항을 제거한다 [인쇄, p.3]. 수렴 허용폭·후보별 층수 일람은 본문에 없다. |
| 구조·무질서 | 정렬된 결정 면·종단·측방 배열 후보의 정적 최적화. 완화 후 Li 배열이 어긋나는 것과 조성 무질서를 SQS로 샘플링하는 것은 다르다. SQS, 점유율 열거, 유전 알고리즘, ML 탐색, AIMD·MLIP-MD 궤적은 보고하지 않았다 [p.2–3 Methods]. |
| 재료·공정·실험 | 입력은 BCC/FCC Li와 antifluorite Li₂O 결정 슬랩이다. 분말 제조사·등급·입도, wt%·vol%, 성형압·열처리 시간·적층 이력, 측정 전류·주파수에 해당하는 실험은 없다. 영압 기준 계산을 무가압 실험이나 가압 후 제압 상태와 동일시할 수 없다. |

### 4b. 구조 탐색 순서

1. **선별:** [100], [112], [110], [111] 방향의 단위 길이를 정수배 10까지 대조했다. Materials Project의 강성 텐서에서 Li₂O가 Li보다 뻣뻣하므로 초기 정합은 Li 쪽에 부과했다. 선행 Lowe·Siegel의 1.12%와 변형 에너지의 제곱 의존성을 참고해 초기 상한을 2%로 두었다 [인쇄, p.2]. 이 상한은 후속 FCC 계면 전체의 최종 변형 상한이 아니다.
2. **종단과 셀:** 네 면쌍에서 극성 Li₂O(100)·(111)의 O-종단과 Li-종단을 분리했다 [인쇄, p.2 Table 1 및 본문]. 서로 같은 계면 두 개를 만드는 무진공 주기 셀도 논의하지만, 두 계면 상호작용을 피하려면 두꺼운 셀이 필요하다. 이 연구가 실제 택한 것은 진공을 두고 **남아 있는 외부 자유 표면의 에너지를 명시적으로 빼는** 방법이다.
3. **면내 상대 위치(registry):** 두 슬랩을 계면에 평행하게 두 방향으로 약 0.3 Å씩 상대 병진하고 각 위치에서 이온 완화 → 에너지가 가장 낮은 측방 위치를 골라 원자와 셀 부피까지 완화 [인쇄, p.2–3]. 이것은 **면내** \(\gamma\)-surface 탐색이다. 법선 방향으로 떼면서 그린 에너지–거리 곡선이 아니다.
4. **구조 가설을 보탠 탐색:** Fig. 2의 부분적인 Li-on-O 정렬을 보고 첫 Li층이 O 위치를 그대로 따르는 FCC(110) 후보를 만들었다. 독립 FCC/BCC 경계를 계산한 다음 완화된 산화물 쪽 구조와 조합하여 전체 셀을 다시 완화했다 [인쇄, p.3–5 Fig. 2–3]. 저지수·저변형 후보 안의 최저점과 모든 결정·비정질 배치를 아우르는 전역 최저점은 구별해야 한다.

### 4c. 계면 에너지의 장부 — 무엇을 빼는가

면내 변형의 조화 근사 [인쇄, p.3 식 (1); 쪽 그림으로 봄 (크롭 아님)]:

\[
E_{\rm strain}=\frac{V_0}{2}\sum_{i,j=1}^{6}C_{ij}\epsilon_i\epsilon_j .
\]

\(V_0\)는 각 재료의 초기 부피. BCC Li·FCC Li·Li₂O의 \(C_{ij}\)는 **Materials Project에서 가져왔으며 이 논문의 독립 탄성상수 계산 결과가 아니다**. 계면에 평행한 변형으로 각 재료의 비용을 구하고 면적으로 나눠 비교했다 [인쇄, p.3]. 본문의 `without strain`은 이 항을 차감했다는 뜻이다.

결합 셀의 계면 초과 에너지 [인쇄, p.3 식 (2); 쪽 그림으로 봄 (크롭 아님)]. 원문 표면 에너지 기호를 \(\gamma^{\rm sur}\)로 풀어 쓰면

\[
\gamma_{\rm int}=\frac{1}{A}\left[
 E_{\rm super}-(n+p)E_{\rm Li}^{\rm BCC}-mE_{\rm Li_2O}^{\rm bulk}
 -A_{\rm Li,sur}\gamma_{\rm Li}^{\rm sur}
 -A_{\rm Li_2O,sur}\gamma_{\rm Li_2O}^{\rm sur}
 -\alpha\frac{p}{2}\Delta H_f^{\rm Li_2O}
\right].
\]

| 기호 | 기준 |
|---|---|
| \(E_{\rm super},A\) | **완화된 결합 셀** 총에너지, **완화된 계면** 면적 |
| \(n,m,p\) | 금속 슬랩의 Li 원자 수, 산화물 기준 Li₂O 화학식 단위 수, 그 산화물 기준에 더한 Li 원자 수(제거면 음) |
| \(E_{\rm Li}^{\rm BCC},E_{\rm Li_2O}^{\rm bulk}\) | 영압 벌크 BCC Li 원자당 에너지, antifluorite Li₂O 화학식 단위당 에너지 |
| \(A_{i,\rm sur}\gamma_i^{\rm sur}\) | **비변형 슬랩** 자유 표면의 면적과 해당 표면 에너지의 곱. 결합 셀 바깥에 이미 존재하는 표면 몫이다. 계면을 잘라 새로 드러낸 고정 기하 표면의 에너지가 아니다. |
| \(\alpha,\Delta H_f\) | Li-rich에서 \(\alpha=0\), O-rich에서 \(\alpha=1\); 저자 입력 −6.21 eV/Li₂O [인쇄, p.3]. O-rich에서 추가 Li의 기준에 들어가는 반쪽 항은 \((-6.21)/2=-3.105\) eV/Li [카드 산술, 식 (2)]. 명칭 문제는 §10. |

화학량론이 다른 종단의 셀 총에너지를 그대로 비교하지 않는 이유가 마지막 항에 들어 있다. 반면 **원자 목록이 동일한 한 셀**을 고정 기하로 잘라 두 끝점을 비교할 때 핵심은 어느 원자가 어느 조각으로 가는지와 양 끝점의 총에너지다. 이 두 장부는 같은 면적 단위를 쓴다고 같은 물성이 되지 않는다.

## 5. Figure set ★

| Fig | 내용 — 실제 그림과 원문을 함께 읽은 결과 | 우리 활용 |
|---|---|---|
| Fig. 1 | p.3. 보라색 Li, 빨간색 O. [i] 초기 / [ii] 완화. a (110)/(100), b (110)/(111), c·d (100)/(100) O·Li-종단, e·f (111)/(111) O·Li-종단. a·b의 금속은 완화 후 초기의 규칙적 열에서 크게 벗어난다. | 초기 격자 정합만 남긴 그림과 실제 에너지를 얻은 완화 구조를 함께 보존한다. 시각적 무질서 자체를 높은 계면 에너지로 판정하지 않는다. |
| Fig. 2 | p.4. 산화물 첫 O층과 금속 첫 Li층을 법선 방향으로 투영. a Li₂O(110)/Li(100), b Li₂O(110)/Li(111). 두 경우 모두 O와 Li 표식이 겹치는 자리가 많지만, 비어 보이는 O 자리와 중심에서 어긋난 Li도 있다. | 면내 자리 정합을 보여주는 관측이다. 투영에서 겹친 원자 수를 3차원 결합 수나 CN으로 바꾸지 않는다. |
| Fig. 3 | p.4. a 산화물 → 얇은 FCC형 Li → BCC형 Li. 산화물 밖 금속의 초록은 FCC, 파랑은 BCC, 흰색은 nonbulk 분류. b 계면 두 층만 투영하면 Fig. 2와 달리 빨간 O 위에 보라 Li가 규칙적으로 포개진다. | 결합 셀의 중간층을 표시하고, 분리할 때 **산화물/FCC와 FCC/BCC 중 어느 경계를 끊는지** 명시할 근거다. 흰색은 새 화학종이 아니다. |
| Fig. 4 | p.4. 복합 (110)/FCC/BCC 구조. a Bader 원자 전하 색, b 전하밀도차. b의 양·음 영역이 산화물 끝 O와 맞은편 금속층 부근에 집중된다. | 붙은 상태에서 전자 재배치가 어디에 국한되는지 확인. 색만으로 원자별 이동 전하량을 지정하지 않는다. |
| Fig. 5 | p.4. 비교 대상은 **O-종단** Li₂O(100)/Li(100) [종단 식별: p.5 본문]. Fig. 4와 같은 구성이나 b의 등밀도 영역이 산화물 쪽에도 더 넓게 나타난다. | 같은 시각화 척도에서 국소성과 산화물 내부 변형을 비교한다. 더 크게 보이는 등밀도 영역이 더 안정한 계면을 뜻하지 않는다. |
| Fig. 6 | p.5. Li₂O **안의** 층별 Li–O 거리 분포. a (110)/FCC, b (100)/BCC 계면; c·d는 각각 대응하는 (110)·(100) 자유 표면. a와 c는 거의 겹치고, b는 d에 비해 여러 거리로 분산된다. | 접촉으로 산화물 내부까지 변형되는지 가리는 대조군 설계. 계면을 가로지르는 금속 Li–O 결합 길이 또는 CN 표가 아니다. |
| Table 1 | p.2, PDF 글로 읽음. 정합 후보의 면내 길이와 초기 Li 변형. | 셀 선별 재현, 초기 면적과 완화 후 면적 분리. |
| Table 2 | p.3, PDF 글로 읽음. 자유 표면 자체 계산과 문헌 비교. | 외부 표면 기준·종단·화학 환경 확인. |
| Table 3 | p.3, PDF 글로 읽음. 직접 접촉 원자수, 환경별 계면 에너지, 변형 차감값, 전단 각주. | FCC 삽입 전 대조군. |
| Table 4 | p.4, PDF 글로 읽음. Li-rich에서 FCC 복합 셀과 극성 면 직접 접촉의 탄성 비용. | 다른 열끼리 섞지 않고 포함값 대 포함값으로 비교. |

### 5a. 전하 그림의 범례

Fig. 4a·Fig. 5a의 `charge` 색 눈금은 **−2(파랑)에서 +2(빨강)** [인쇄, p.4 그림 안 글자]이다. 이는 범례 끝값이지 특정 계면 Li 또는 O의 전하값이 아니다. Fig. 4b·Fig. 5b에서는 **초록이 양의 전하밀도차, 파랑이 음의 전하밀도차**다 [인쇄, p.4 Fig. 4 캡션, p.5 비교 설명]. 저자는 두 밀도차 그림에 같은 임의의 크기 인자를 썼다고 명시했다. 수치 등밀도 기준이나 영역별 적분 전하량은 주지 않았다 [미확인].

### 5b. Fig. 6 정량 판독 — 거리 변화와 배위수는 별개

[인쇄, p.5 Fig. 6] 가로축 `Li–O Bond Length (Å)` 1.7–2.1, 주눈금 0.1 Å. 세로축 `Proportion Normalized g(r)` 0–0.5, 주눈금 0.1. 검은 ■ 층 1, 빨간 ● 층 2, 파란 ▲ 층 3, 자홍 ▼ 층 4(a·c만). a·b의 층 번호는 **산화물 자유 표면에서 금속과의 계면 쪽**으로, c·d는 **자유 표면에서 벌크 중심 쪽**으로 증가한다. 범례의 층 1을 금속 바로 옆 층으로 뒤집어 읽지 않는다.

다음은 **[판독] p.5 Fig. 6 크롭**에서 마커 중심을 이웃한 두 주눈금 사이로 보간한 \((r\ {\rm [Å]},\,g)\)이다. 판독 오차는 거리 약 ±0.005 Å(겹친 점은 ±0.01 Å), 세로값 약 ±0.01. 연속 곡선이 아니라 이산 거리별 표식이므로 점 사이의 교차·꺾임은 정의하지 않는다.

| 패널 | 층별 특징점 [판독] | 대조 결과 |
|---|---|---|
| Fig. 6a, (110)/FCC | 층 1 ≈(1.90, 0.26), 층 4 ≈(1.95, 0.25), 층 2·3은 ≈(1.96, 0.25)에 중첩. 가장 짧은 층 1 거리가 세로로는 가장 높다. | 뚜렷한 거리는 좁은 구간에 모인다. 계면 쪽 층 4에서도 긴 꼬리나 새로 갈라진 여러 피크가 보이지 않는다. |
| Fig. 6b, (100)/BCC | 층 1: ≈(1.84, 0.04), (1.86, 0.04), (1.92, 0.04), **(2.00, 0.14)**. 층 2: ≈(1.81, 0.04)에서 시작해 (1.94, 0.04), 1.97–1.99 Å에 \(g\approx0.04\)–0.07인 점들이 모인다. 층 3: ≈(1.76, 0.05), (1.89, 0.04), (1.91, 0.08), (1.97, 0.07), (2.02, 0.07), (2.04, 0.04). 층 2·3 일부는 겹친다. | 전체 최단·최장 쪽 점이 모두 계면 쪽 층 3에 있다. 가장 높은 단일 표식은 층 1의 ≈2.00 Å이고, **높이와 거리 범위가 다른 정보**를 준다. |
| Fig. 6c, (110) 자유 표면 | 층 1 ≈(1.90, 0.26), 층 4 ≈(1.95, 0.25), 층 2·3 ≈(1.96, 0.25)에 중첩. | 판독 오차 안에서 a와 위치·높이가 거의 같다. (110) 산화물 내부의 거리 분포를 크게 바꾸지 않고 접촉할 수 있다. |
| Fig. 6d, (100) 자유 표면 | 층 1 ≈(1.78, 0.38), 층 2 ≈(1.94, 0.32), 층 3 ≈(1.97, 0.31). 층 1이 가장 짧고 표식이 가장 높다. | b와 달리 층별 대표점이 잘 분리된다. 같은 (100)이라도 자유 표면 구조를 접촉 후 산화물 구조의 대용으로 쓰기 어렵다. |

**CN 판정:** 이상적 벌크 antifluorite에서는 Li가 사면체 자리를 점유하므로 Li 중심 O 이웃은 4이고, 결합 끝을 세면 O 중심 Li 이웃은 \(2\times4=8\)이다 [카드 산술: p.2의 **벌크 구조명**과 Li₂O 화학량론에서 얻는 이상 결정 기하]. 이는 **완화된 계면에서 저자들이 측정한 CN이 아니다**. Fig. 6은 정규화한 거리별 비율이고, Fig. 2–3은 평면 투영이다. 둘 중 어느 쪽에도 원자별 이웃 목록이 없어 “FCC 삽입으로 계면 O의 CN이 얼마로 증가했다”는 숫자를 얻을 수 없다.

## 6. Post-processing · 관측과 해석의 경계 ★

| 단계 | 실제로 계산·표시한 것 | 저자 해석 또는 남는 한계 |
|---|---|---|
| 구조 시각화 | OVITO로 초기·완화 구조를 표시 [인쇄, p.3]. Fig. 3a는 금속 원자를 FCC/BCC/nonbulk로 색칠한다. | 얇은 층에 FCC와 유사한 국소 환경이 있다는 구조 모델이다. 분류 알고리즘·허용오차는 [미확인]. 실험에서 FCC상의 두께를 검출한 것이 아니다. |
| 측방 정렬 | 직접 접촉의 Li–O 투영 겹침과 FCC 후보의 규칙적 정렬을 비교 [p.4 Fig. 2–3]. | 저자는 O 위에 금속 Li가 놓이는 결합 환경이 변형 비용보다 중요하다고 해석한다. 결합 하나마다 안정화 에너지를 분해한 결과는 없다. |
| Bader·전하밀도차 | 원자별 Bader 분할, VESTA로 밀도차 시각화 [인쇄, p.4–5 Fig. 4–5]. | (110)/FCC의 변화는 계면에 더 국한된다. (100)/BCC에서 더 깊은 변화는 산화물이 결합을 수용하려고 구조를 바꾼다는 저자 해석이다. Bader 전하를 형식 산화수·결합차수로 치환하지 않는다. |
| 층별 Li–O 거리 | 계면 슬랩과 해당 자유 표면에서 산화물 내부의 거리 분포를 비교 [p.5 Fig. 6]. | 국소성 해석을 전하 그림과 별개로 지지한다. 히스토그램 생성 코드·이웃 절단 거리·절대 이웃 수는 [미확인]. |
| 에너지 분해 | 두 독립 경계의 에너지 합보다 얇은 FCC 복합 셀의 에너지가 낮고, 그 복합 셀의 탄성 비용은 Table 4 중 가장 크다 [p.4–5]. | **관측:** 비용을 차감하지 않아도 복합 구조가 낮다. **해석:** 근접한 두 경계가 유리하게 상호작용하고, Li가 O 위 자리 정합을 얻기 위해 변형 비용을 감수한다. FCC층 두께에 따른 상호작용 함수나 실제 젖음각을 구한 것은 아니다. |

이온전도도·활성화 장벽·확산계수, 밴드갭·DOS, 전기화학 안정창, 계면 저항, 덴드라이트 발생률은 이 계산의 출력이 아니다. NEB·COHP·ELF 분석도 보고하지 않았다. `elastic` 태그는 **빌려온 \(C_{ij}\)로 계면 변형항을 평가**한 작업을 가리킨다.

## 7. 우리 DFT 대비 — 반응 뒤 접촉상과 분리 끝점 ★★

| 축 | Orlandi et al. | 우리 기준선·읽는 목적 | 비교 판정 |
|---|---|---|---|
| 계의 정체 | 산화물계 SEI의 안층을 전제로 한 Li / Li₂O | comp1 = Li₆PS₅Cl, modelc = Li₅.₄PS₄.₄Cl₁.₆. 이번 비교 질문은 반응 뒤 남은 표면과 금속 사이의 점착이다. | **상이 다르다.** 산화물계 안층의 사례를 황화물계의 특정 반응산물이 확인됐다는 근거로 쓰지 않는다. 가져올 것은 접촉상을 명시하는 방법이다. |
| DFT·구조 탐색 | PBE 명시, 별도 vdW 기재 없음. 면·종단·병진·금속 중간층을 바꾼다. | [D]의 벌크 전자구조도 PBE이지만 이 사실만으로 우리 계면의 PAW·분산·\(k\)-mesh·고정층 조건까지 같다고 할 수 없다. | 결합 기하와 에너지 기준이 모두 같아야 수치 대조가 가능하다. |
| 기계 | 외부 \(C_{ij}\)로 계면 셀 면내 변형 비용 평가 | 우리 벌크에서는 comp1 → modelc에서 relaxed-ion \(E_{\rm VRH}\)는 커지고 EOS \(B_0\)는 작아진다 [D]. | 탄성률 변화의 방향 하나로 금속/반응층 계면 에너지나 점착 순위를 예측하지 않는다. |
| 계면 물성 | \(\gamma_{\rm int}\): 벌크·자유 표면·저장소 기준의 초과 에너지 | \(W_{\rm ad}\): [F]의 **고정 기하 분리, 붙은 끝점과 분리 끝점** | 면적당 에너지라는 단위만 같다. **절대값 대조 불가.** [D]에도 이 쌍의 고정 기하 \(W_{\rm ad}\)는 없다. |
| 수송·산화·전자구조 | 정적 계면의 Bader·밀도차·거리 분포 | [D]의 comp1/modelc 수송은 MLIP-MD이며, 두 조성의 벌크 분해 onset 비교도 별도 축이다. | 정적 Li-on-O 정렬은 빠른 Li⁺ 수송이나 산화 onset 변화의 직접 증거가 아니다. |

### 7a. 고정 기하 분리 계산으로 옮길 때의 두 끝점

다음은 **우리 비교를 위한 정의**이며 논문 식 (2)의 변형이 아니다. 결합 셀에서 한 절단면을 정하고 면적을 \(A\)라 하면,

\[
W_{\rm sep}^{\rm frozen}
=\frac{E_{\rm sep}^{\rm frozen}-E_{\rm joined}}{A},\qquad
E_{\rm sep}^{\rm frozen}
=E_{\rm left}^{\rm frozen}+E_{\rm right}^{\rm frozen}
\]

로 기록할 수 있다. 마지막 등식은 두 조각이 상호작용하지 않는 끝점 기준이다. 한 셀에서 거리를 벌리는 방법이라면 충분히 멀리서 에너지가 수렴하는지 따로 확인해야 한다. 논문의 진공 **>15 Å** [인쇄, p.2]는 *결합 슬랩의 외부 진공*이지, 이 분리 끝점을 검증한 값이 아니다.

- **붙은 끝점:** 반응 전 물질명뿐 아니라 실제 접촉상·종단·금속 첫 층·면내 변형·면적을 보존한다. Li₂O/O층에 정렬된 FCC형 Li와 벌크 BCC Li는 서로 바꿀 수 있는 같은 끝점이 아니다.
- **떨어진 끝점:** 결합 셀의 원자 목록을 그대로 분할하고 내부 좌표와 면내 셀을 유지한다. FCC층이 금속 쪽에 남는 **Li₂O/FCC 절단**과 산화물 쪽에 남는 **FCC/BCC 절단**은 다른 계산이다. 떨어진 뒤 표면을 재완화하거나 FCC를 BCC로 바꾸면 그 에너지 이득까지 들어가 고정 기하 분리와 달라진다.
- **정규화:** 나누는 것은 실제로 끊은 면적의 합이다. 원래 결합 모델에 내부 경계가 두 개 등장한다는 이유만으로 한 경계를 끊은 에너지 차를 \(2A\)로 나누지 않는다.
- **표면에너지 관계의 한계:** \(W_{\rm ad}=\gamma_{\rm left}^{\rm new}+\gamma_{\rm right}^{\rm new}-\gamma_{\rm int}\)를 쓰려면 새 표면의 종단·조성·변형·완화·면적 및 계면 기준이 일치해야 한다. Table 2는 영압의 자유 표면이고 Fig. 3의 절단면에는 strained FCC 또는 nonbulk Li가 남을 수 있다. **Table 2의 두 값을 더하고 Table 4의 0.644를 빼서 우리 \(W_{\rm ad}\)를 만들지 않는다.**

### 7b. \(W_{\rm ad}\) 보고서에 넣을 수 있는 문장

- **§8-2 제안 — 반응 뒤 표면:** “산화물계에서는 반응 전 전해질이 아니라 금속에 가까운 Li₂O 안층이 실제 접촉상이 될 수 있다. Orlandi et al.의 정적 DFT에서 이 접촉의 에너지는 산화물 방위뿐 아니라 계면 Li층의 원자 배열에 따라 달라졌다.” 근거: p.2, Fig. 1–3, Table 3–4. **SEI 형성 반응을 이 논문이 시뮬레이션했다는 뜻은 아니다.**
- **§8-5 제안 — 점착의 끝점:** “Li₂O/FCC Li/BCC Li처럼 반응층과 벌크 금속 사이에 구조 전이가 있으면, 같은 붙은 셀에서도 절단 위치에 따라 분리 끝점이 달라진다. 문헌의 계면 초과 에너지는 이 고정 기하 분리 일을 대신하지 않는다.” 근거: 식 (2), Fig. 3, Table 4. **보고서 위치에 대한 제안이며, 기존 보고서 내용이나 우리 원장 수치를 확인한 것은 아니다.**

## 8. 적용 인사이트

1. **최저 불일치 셀 하나에서 멈추지 않는다.** 직접 접촉의 첫 금속층을 법선 방향으로 투영해 표면 음이온 자리와 비교한다. 여러 초기 병진을 완화하고도 같은 국소 정렬이 반복되면, 그 배열을 더 잘 만족시키는 중간층을 별도의 구조 가설로 시험할 근거가 된다.
2. **계면을 만들 때의 비용과 끊을 때의 일을 한 쌍으로 기록한다.** 결합 구조 탐색용 \(\gamma_{\rm int}\), 면내 변형 비용, 같은 구조에서의 절단면별 \(W_{\rm sep}^{\rm frozen}\)을 서로 다른 열에 둔다. 특히 FCC처럼 중간상이 있으면 전체 경계의 안정화와 한쪽 경계의 분리를 분리해 기록한다.
3. **배위 변화가 필요하면 좌표에서 직접 센다.** SI POSCAR 확보 후 금속 기원 Li와 산화물 기원 Li를 구별하고, 같은 이웃 기준에서 계면 O당 양쪽 Li의 수를 따로 센다. 자유 표면과 벌크 대조군도 같은 기준으로 처리한다. 이는 Fig. 6의 재인용이 아니라 새로 수행할 분석이다.

## 9. 인용 가능 문장 — 원문 표현과 쪽

다음은 번역·재구성한 결론이 아니라 원문 영문이다. 에너지 순위에 관한 문장은 Li-rich 및 계산 후보 범위와 함께 인용한다.

| 성격 | 원문 |
|---|---|
| 대상, p.2 | “Despite Li₂O being observed as the innermost component of the SEI, the interface between Li and Li₂O is strikingly understudied.” |
| Li 기준상, p.2 | “Unless otherwise indicated, ‘Li’ refers to BCC Li.” |
| 선별 조건, p.2 | “Orientation combinations of Li and Li₂O are selected on the basis of limiting lattice strain within cell sizes that we can represent with density functional theory (DFT).” |
| 구조 완화, p.2 | “The structures were mainly relaxed to the ground state at zero pressure (deformation of the supercell shape, volume, and atomic positions allowed) unless otherwise specified.” |
| 진공·\(k\), p.2 | “To create a vacuum layer, >15 Å was added to the cell length, and k was set to 1 in the vacuum direction.” |
| 종단, p.2 | “Importantly, the Li₂O(111) and Li₂O(100) surfaces are polar, meaning there are two distinct terminations for each of these surfaces.” |
| 외부 표면의 대가, p.2 | “Introducing a vacuum layer avoids the issue of interface interactions but introduces free surfaces that must be handled appropriately.” |
| 병진 탐색, p.2–3 | “To account for local minima, the minimum energy γ surface is found by translating the Li and Li₂O relative to each other and performing an ionic relaxation with VASP at intervals of ∼0.3 Å in the two directions parallel to the interface.” |
| 최저점 재완화, p.3 | “The minimum energy γ surface is then fully relaxed, allowing the atoms and supercell volume to change.” |
| 두께 수렴, p.3 | “For free surface and interface energies, slab thickness is increased until the energy value converges.” |
| 변형 비용, p.3 | “The strain energies were calculated solely from the strains parallel to the interface and were then normalized by dividing by the interface area to properly compare their contribution to the interface energy.” |
| 환경 기준, p.3 | “Because the energy of adding/removing Li/O in Li₂O is dependent upon the chemical environment, our results will use two limits, Li-rich and O-rich.” |
| 구조와 순위, p.3 | “Despite their more disordered structures compared to other candidates, the two most energetically favorable configurations are ones with a Li₂O(110) surface.” |
| BCC 접속의 필요, p.4 | “However, because the ground-state of Li at SSLB conditions is BCC, an additional interface energy between FCC and BCC Li should be added.” |
| BCC 방위 선택, p.4 | “Li(100) was chosen as it is the lowest energy surface of BCC Li.” |
| 중간층 해석, p.5 | “This suggests that there is a favorable interaction between the two interfaces present in the Li₂O(110)/LiFCC(110)/Li(100) configuration when the FCC slab is thin.” |
| 미완의 최적화, p.5 | “Further optimization of the Li₂O(110)/LiFCC(110)/Li(100) configuration is likely possible, for instance, by changing the number of FCC layers.” |
| 조건 한정, p.5 | “Because we are focusing on the interface between the Li metal anode and Li₂O, only the Li-rich limit interface energies will be used.” |
| 전하 그림 비교 조건, p.5 | “Note that both charge density difference plots have the same arbitrary sizing factor.” |
| (100) 구조 변화 해석, p.5 | “The charge density changes in the bulk Li₂O of Li₂O(100)/Li(100) suggest that the material is forced to alter its structure to accommodate the bonds formed at the interface.” |
| 실험 검증 한계, p.5 | “Due to experimental challenges such as the high reactivity of Li, no studies have captured the orientations of Li and Li₂O at their interface at conditions relevant to SSLBs.” |
| 문헌 기준 차이, p.6 | “It is difficult to compare our values to these, given that we have used only the bulk energies as our reference.” |
| 결론의 범위, p.6 | “This is also reflected in a bond length analysis, which indicates that the most favorable interface localizes change to the interface layer.” |

## 10. 주의 · 한계 · 원문 내부 불일치

| 점검 지점 | 확인 내용과 인용 규율 |
|---|---|
| **원문 내부 불일치 — Table 4의 표시 정밀도** | FCC 복합 셀: \(0.644-0.194=0.450\), 표의 차감 후 값은 **0.449**. (100)/(100) Li-종단: \(1.211-0.054=1.157\), 표는 **1.158** J m⁻² [카드 산술 및 인쇄, p.4 Table 4]. 모두 0.001 J m⁻² 차이로 반올림 전 수치에서 생길 수 있다. **표의 값을 보존**하며 XLSX 원정밀도는 [미확인]. |
| **원문 내부 불일치 — “each”의 범위** | p.5는 Table 4가 이 연구의 각 구조에 대한 변형 에너지를 보인다고 쓰지만, 실제 표는 FCC 복합 셀과 극성 면 네 경우만 싣는다. Table 3에서 전단 각주가 붙은 직접 (110) 두 경우는 없다. 차이는 §3c에서 Table 3의 두 열로만 계산했다. 누락 이유를 저자가 전단 때문이라고 명시하지는 않았다. |
| **원문 내부 용어 — \(\Delta H_f\)** | p.3은 식 (2)의 −6.21 eV/molecule을 반복해서 **“heat of fusion”**이라고 부른다. 그러나 식에서는 용융을 계산하지 않고 \(p\Delta H_f/2\)로 O-rich와 Li-rich 사이의 **화학 퍼텐셜 기준**을 바꾼다. 입력값·부호·\(\alpha\)를 식과 함께 인용하고, 이를 Li₂O의 용융 잠열 측정값으로 전재하지 않는다. |
| **원문 내부 기하 표기 — (111) 면내 방향** | Table 1의 Li(111) 두 행은 [112], [110]으로 인쇄돼 있다 [인쇄, p.2; 쪽 그림으로 봄 (크롭 아님)]. 글자 그대로의 벡터라면 \([111]\cdot[112]=4,\ [111]\cdot[110]=2\)여서 (111) 면 안에 있지 않다 [카드 산술, 입방정 면 법선과 내적]. 대칭적으로 등가인 방향족을 간략히 썼을 가능성이 있다. 실제 부호가 붙은 셀 벡터는 POSCAR 확인 전 [미확인]이다. |
| **‘최저’의 조건** | p.3의 (110) 두 면쌍 우세 서술은 Table 3의 **Li-rich 열**과 맞는다. O-rich까지 섞으면 O-종단의 음수값이 더 낮다. FCC를 포함한 ‘최저’도 벌크 BCC까지 연결한다는 조건과 시험한 결정 후보 안에서의 결론이다. |
| **선행 계산과 같은 이름·다른 기준** | Lepley·Holzwarth의 Li₂O(110)/FCC 근사값 0.417 J m⁻²는 이번 0.286과 0.456 사이에 있다 [인쇄, p.4, 문헌 소환값]. Lowe·Siegel의 O-종단 (111)/(111)은 Li₂O에 stacking fault를 넣고 그 에너지를 빼서 Li-rich −1.11, O-rich −6.44 J m⁻²를 얻었다고 이 논문이 설명한다 [인쇄, p.6, 문헌 소환값]. 이번 Table 3의 같은 종단 **4.288 / −1.262**와의 차이를 곧바로 구조 우열로 읽을 수 없다. |
| **그림에서 확인한 것의 한계** | 첨부 Fig. 1–6에서 본 정렬·전하 국소성·거리 분포는 본문의 정성 서술과 부합한다. 그러나 Fig. 6의 세로값은 배위수가 아니며, Fig. 4–5의 색·등밀도 크기는 결합 에너지가 아니다. FCC층의 실현 확률, 유한 온도 수명, 최적 두께, 이온 투과성, 파괴 경로를 검증하지 않았다. |
| **SI 대조 대기** | 구조 파일에서 셀 벡터·층수·원자 귀속을 확인하고, XLSX에서 면적·원에너지·탄성항의 원정밀도를 확인할 수 있으면 재현성이 높아진다. 현재는 SI와 본문의 일치 여부, 고정 기하 분리 총에너지의 수록 여부를 판정하지 않는다. |

**보고서에 남길 결론:** 이 논문에서 옮길 수 있는 것은 **반응 뒤 실제 접촉상, 면내 정렬, 금속 중간층을 명시한 결합 구조 후보**이다. 옮길 수 없는 것은 **그 후보를 특정 면에서 고정 기하로 절단하는 \(W_{\rm ad}\) 수치**다. 두 결과를 잇는 데 필요한 추가 계산은 새 벌크 기준을 정하는 일이 아니라, **같은 원자 목록을 가진 분리 끝점의 에너지를 구하는 일**이다.

<!-- 끝 보고
slug: orlandi2025_li_li2o_interface_atomic_structure_dft
크롭 10장 (본 것 6: Fig. 1–6 / 안 본 것 4: Table 1–4 크롭, 표 값은 PDF 글로 읽음).
핵심 값: Li-rich Li₂O(110)/FCC(110)/BCC(100) γ_int 0.644 J m⁻², 탄성항 차감 후 0.449 J m⁻² (Table 4); 최저 직접 BCC 접촉 (110)/(111)은 변형 포함 0.677 J m⁻² (Table 3). W_ad 보고값 아님.
원문 내부 불일치: Table 4 표시값 뺄셈 두 곳 0.001 J m⁻² 차이; “each” 서술과 달리 직접 (110) 두 행 미수록; 식 (2) ΔH_f의 “heat of fusion” 명칭과 화학 퍼텐셜 용도; Table 1 (111) 면내 방향의 문자 그대로의 부호 문제.
남은 [미확인]: SI 좌표·XLSX 원정밀도 및 FCC 층수 / vdW 별도 입력 / 계면 원자별 CN 및 고정 기하 분리 끝점 에너지.
못 한 것: SI ZIP·XLSX 열람, 독립 DFT·배위수 재계산, 보고서·공유 원장·talk 대조 및 수정, git 작업.
INDEX 행 제안: | Orlandi et al. (2025) | Li₂O(110)/FCC Li/BCC Li — SEI 안층의 정합·종단·변형을 분리한 DFT; 계면 에너지이며 W_ad 아님 | orlandi2025_li_li2o_interface_atomic_structure_dft | ✅ |
comparison_vs_ours 에 넣을 점: 계면/기계 방법 비교 — 벌크·외부 자유 표면·μ 기준의 γ_int와 동일 원자 고정 기하 분리 일은 다른 양. 반응 뒤 접촉상과 FCC층 귀속·절단면을 명시; comp1/modelc와 절대값 대조 없음.
-->
