<!-- digest (paper-level STANDALONE) · 2026-11-29 litdb-curator · 대피 세션 (claude/evac-2026-11-25) 에서 작성 — 공유 표 (INDEX · comparison · _curation) 는 메인 세션이 합친다.
     그림: 크롭 3 장 (그림 3 · 표 0 · 손 크롭 0 · 도구 '번호 공백' 0) 전부 실독.
     Fig. 2 · Fig. 3 은 PDF 에 박힌 래스터 원본 (1799×1770 · 2084×887 px) 을 꺼내 칸 숫자 · 막대 높이 · 색막대 점선을 눈금 보정 화소로 읽었다 (figure-read).
     우주배터리 트랙 절차 3c — 아래 '우주 임무 관점' 절에서 V29 를 원문과 직접 대조. 코드 저장소 (각주 1) 는 안 봤다. -->

# Hot AI in Cold Space: Thermal-Crosstalk-Aware Scheduling for Sustainable Orbital AI Clusters — Chen et al. (*arXiv*:2606.26150v2, 2026 · SUSTech · Univ. Thessaly)

> slug `chen2026_hot_ai_cold_space_thermal_scheduling` · arXiv `2606.26150v2` [cs.DC] (v2 = **2026-06-30**, PDF 옆띠 표기) · 쪽 바닥글 "ACM SIGENERGY Energy Informatics Review · Volume 6 Issue 2, July 2026" (DOI · 쪽 번호 · 접수/게재일 없음) · type `position paper + 개념 증명 모의 (집중 열 노드 모델 + 시간 진행 열–연산 공동 모의 · 소재 · DFT · 실험 0)` · PDF `litdb/inbox/space_archive/arxiv_2606.26150_hot_ai_cold_space.pdf` (7 pp = 본문 6 + 참고문헌 1 · 그림 3 · 표 0 · 식 9 · 참고문헌 34) · digested `2026-11-29` · status ✅
> 태그 **[외부] · [우주]** · 우주배터리 읽기 목록 key `chen2026_proximity_thermal_paradox` (space-mission · 시나리오 A,B · 가설 H6 · 주장 V29)
<!-- space: scenario=A · hyp=H6 · claim=V29 -->

> elements: (없음 — 화학 · 소재 0 인 궤도 데이터센터 연산 노드 열 · 작업 배분 모의 논문 · 원소 선언을 비워 토큰스캔을 끈다)
> methods: (없음 — 목록 기법 0 · 실제로 쓴 것은 집중 열용량 노드 모델 · 시간 진행 공동 모의 · 아레니우스형 MTTF 비 · 비례 배분 휴리스틱 — 본문 4 장)

> **저자**: **Shuyi Chen** · Zhengchang Hua · **Georgios Theodoropoulos** (교신 — 감사의 글 p.6) — Southern University of Science and Technology (SUSTech, 선전) · **Nikos Tziritas** — University of Thessaly (그리스 Lamia). 지원: RITAS (Research Institute of Trustworthy Autonomous Systems) · 선전시 과학기술 프로그램 (GJHZ20210705141807022) · 광둥성 혁신 · 창업 팀 프로그램 (2017ZT07X386).
>
> ⚠ **제목이 읽기 목록 · 기획 bib 와 다르다.** 읽기 목록 · 기획 아틀라스의 "The Proximity-Thermal Paradox in Orbital AI Constellations" 는 **원문 어디에도 없다** — 제목 · 부제 · 장/절 제목 (1–6 장 · 2.1–5.3 절) 어느 것도 아니다. PDF 1 쪽 제목 = PDF 메타데이터 Title = **"Hot AI in Cold Space: Thermal-Crosstalk-Aware Scheduling for Sustainable Orbital AI Clusters"**. 기획 제목의 조각은 이렇게 나온다: **'Proximity-Thermal Paradox'** = 논문이 정의하는 **용어** (초록 따옴표 · §1 이탤릭 · 기여 1 · 본문 모두 8 회) · **'orbital AI'** = 제목 ("Orbital AI Clusters") + 본문 5 회 · **'constellation'** = 본문 4 회 (p.2 · p.3 × 2 · p.6). 그 문자열에 가장 가까운 문장은 기여 1 *"We define the Proximity-Thermal Paradox in ODCs"* (p.2) 다. arXiv 번호 (옆띠 `arXiv:2606.26150v2`) · 파일 이름 · 등록부가 적은 '81.3 → 80.2 °C / 84.1 → 80.8 °C' 는 모두 이 원고와 맞는다 — 기획이 본 원고는 이것이고 bib 제목만 다르다. slug 는 지시대로 둔다.
>
> **판 (version)**: 이 PDF 는 **arXiv v2 (2026-06-30, [cs.DC])** 다 (PDF 생성 2026-07-01 · arXiv GenPDF). 번호 2606 = 2026-06 투고 · **v1 은 안 봤다** · v1 과 무엇이 다른지 원문에 없음. 쪽마다 바닥글이 "ACM SIGENERGY Energy Informatics Review · Volume 6 Issue 2, July 2026" 이지만 DOI · 쪽 번호 · 접수일이 없어 **게재판인지 투고 서식인지 PDF 로는 모른다** (같은 학술지 5 권 2 호를 [15] · [23] 으로 인용한다). 논문 스스로 **"position paper"** 라고 부른다 (초록 · §4.2).
>
> **이웃 문헌**: [33] = Agüera y Arcas et al. arXiv:2511.19468 (Swarm 구조의 본보기 'Google's Project Suncatcher concept') — digest 있음 `papers/arcas2025_suncatcher.md` · [3] = Feilden · Oltean · Johnston "Why we should train AI in space" (Lumen Orbit, 2024 · Monolithic 의 본보기 'Starcloud-4') — 같은 inbox 에 `starcloud_wp.pdf` 가 있다 (같은 문서인지 대조 안 함) · [23] Ohs et al. "Dirty Bits in Low-Earth Orbit" (발사 내재 탄소) · [28] Tithi et al. arXiv:2506.15006 (sub-10 μs 텐서 병렬 지연의 출처).
>
> 🎤 talk 역링크: 해당 없음 (litdb/talks 인입 대기열에 없음) · Jeff Sakamoto 공저 아님.

---

## 0. 이 digest 를 읽는 법 — 우주배터리 트랙의 읽기축

이 논문은 **배터리 논문이 아니다.** 궤도 데이터센터 (ODC) 에서 **AI 연산 노드 (GPU 칩) 끼리 열이 서로 간섭**하는 문제를 정의하고, 냉각이 좋은 노드에 일을 더 주는 소프트웨어 스케줄링 (TLB) 을 장난감 규모 모의로 보여 주는 7 쪽 position paper 다. 우리 트랙이 이 논문을 읽는 이유는 하나다 — 기획 주장 **V29** 가 '이 논문은 식 (eclipse) 저온 방치 (Cold-Soak) 논문이 아니다' 라고 바로잡은 것이 원문과 맞나.

> 🔑 **결론부터**: 맞다. 원문 7 쪽에 **battery · soak · storage · night 는 0 회**이고, 'cold' 는 냉각수 (*cold coolant* · *coldest fluid*) 와 제목 · `Fig. 1` 라벨뿐이다 — 제목의 'Cold Space' 는 **복사 방열을 받아 주는 차가운 심우주**를 가리키는 수사다. 식은 **모의에서 뺐다고 명시**한다 (p.3 §3.2). 다만 §4.3 (p.5) 설계 서술에 'orbital eclipses' 가 느린 열 변화의 예로 한 번 더 나온다 (모의는 안 했다).
> **V29 판정 = 지지** — 등록부의 네 온도 (81.3 → 80.2 °C · 84.1 → 80.8 °C) 는 p.5 §5.2 와 `Fig. 2` 에 그대로 있다. 단서: 그 값은 **시험 조건이 아니라 모의 출력** (저자 공동 모의기의 '반복 평균 노드 칩 온도') 이고, 배터리 셀 온도도 외부 환경 온도도 아니다 (아래 '우주 임무 관점' (c)).

> **본 digest 에서 실제로 본 그림 (2026-11-29)**: `Fig. 1` · `Fig. 2` · `Fig. 3` — **3 장 중 3 장** (원문에 표는 없다 · SI 없음). 도구가 놓친 그림 · 번호 공백 없음 (`figures.json` `missing_labels: []`). 안 본 것: 없음 (코드 저장소는 그림이 아니라 범위 밖 · 안 봤다).
> `Fig. 2` 는 칸마다 온도가 인쇄돼 있어 칸 숫자를 그대로 옮겼다 (0.1 K · 원본 래스터 확대로 다시 확인) · `Fig. 2` 색막대의 'Soft threshold' 점선과 `Fig. 3` 막대 높이는 PDF 에 박힌 래스터 원본을 꺼내 **눈금 위치로 보정한 화소**로 읽었다 — 그림에서만 읽은 값은 **`figure-read ≈`** 로 표시했다.
> **본문 서술과 어긋난 그림 1 건 + 본문이 그림을 좁게 · 세게 말한 곳 2 건** (§10): ① `Fig. 3` 오른쪽 — 본문은 Swarm 에서 TLB 가 *"entirely flat"* · *"perfectly equalizing the computation time across all 36 nodes"* 라는데, 그림의 TLB 막대는 ≈6.92 – ≈7.39 tick 이고 **4 노드가 ≈7.39 tick 으로 혼자 높다** (그 4 노드가 걸음 시간을 정한다 · Baseline 최댓값 ≈7.41 과 거의 같다). ② `Fig. 2` — 본문의 'periphery 344.5 K' · 'edge 351.9 K' 는 **네 모서리만의** 값이다 (모서리가 아닌 가장자리 16 노드는 Baseline 350.1–350.6 · TLB 353.4–353.5 K). ③ `Fig. 2` 의 가장 높은 평균 온도도 색막대의 T_soft 점선 (figure-read ≈358.2 K ≈ 85 °C) 아래인데 본문은 하류 줄을 *'thermal saturation'* 이라고 쓴다.

---

## 1. 한 줄 요약

동기식 분산 LLM 학습 (특히 텐서 병렬) 은 sub-10 μs 통신을 요구해 궤도 데이터센터를 극단적으로 밀집시키고 (예: '3 m 근접'), 그 밀집이 **열 누화 (thermal crosstalk)** 를 부른다는 것이 저자들의 **'Proximity-Thermal Paradox'** 다 — 공유 냉각수 관을 쓰는 **Monolithic** 구조에서는 상류가 데운 냉각수 때문에 **하류 노드가**, 밀집 편대 **Swarm** 에서는 이웃이 우주 쪽 시야를 가려 **중심 노드가** 열 함정이 되고, All-Reduce 장벽 때문에 가장 뜨거워 스로틀링된 노드 하나가 전체 걸음을 늦춘다. 해법으로 노드의 냉각 여유 (관 위 위치 · 유효 시야 인자) 에 비례해 마이크로배치를 나누는 **TLB (Thermal-Load Balancing)** 를 내고, 장난감 모의 (64 노드 · 36 위성) 에서 가장 뜨거운 노드의 반복 평균 칩 온도를 **354.4 → 353.3 K** (Monolithic) · **357.2 → 353.9 K** (Swarm) 로 낮추고 MFU 를 **75.1 → 82.7 %** · **90.0 → 90.2 %** 로, 아레니우스 MTTF 를 가장 뜨거운 노드에서 **+1.71 %** · **+6.15 %** 늘렸다고 보고한다 (`Fig. 2` · `Fig. 3` · p.5–6). 환경은 '시간 평균 정상 심우주' 로 고정하고 **식 · 태양 직사 · 지구 IR · 알베도 · 3D 자세는 모의에서 뺐다** (p.3).

⚠ **배터리 · 에너지 저장 · 저온 방치는 원문 전체에 0 회.** 열은 전부 **연산 칩** 이야기다 — 우주배터리 트랙에는 '이 논문을 배터리 · 식 근거로 쓰지 말라' 는 음성 근거로 걸린다 (아래 '우주 임무 관점').

---

## 2. 메타 / 동기 / 질문

| 항목 | 내용 |
|---|---|
| 무엇 | 궤도 데이터센터 (ODC) 의 동기식 분산 AI 학습에서 생기는 노드 간 열 누화를 '1 차 스케줄링 자원' 으로 다루자는 **position paper** (초록 · §4.2) + 개념 증명 모의 (§5) |
| 출발 논리 (p.1) | 지상 AI 학습 = 에너지 · 물 위기 → ODC = *'zero operational carbon'* 대안 [5, 21] · 그러나 발사의 내재 탄소 (*embodied carbon*) [23] 를 갚으려면 **수명 동안의 MFU** 를 최대로 하고 조기 고장을 피해야 한다 |
| 문제 = 역설 (p.1) | 텐서 병렬의 sub-10 μs 지연 [28] → 극단 밀집 (*'e.g., 3-meter physical proximity'*) → 열 누화 → 열 스로틀링된 '낙오자 (straggler)' 하나가 *'the entire gigawatt-scale cluster'* 를 멈춘다 [10, 15] + 열 피로 → 수명 단축 → *'space e-waste'* |
| 두 구조 (p.1 · p.3 · `Fig. 1`) | **Monolithic Structures** — MW–GW 급 단일 구조물 · 중앙 액체 냉각 · 외부 대형 라디에이터 · 태양전지 (*'similar to conceptual tether-based orbital space stations (Starcloud-4)'* [3]) → **Thermal-Fluid Crosstalk** (하류 열 함정). **Proximity Swarms** — 자유 비행 위성의 밀집 편대 · 위성마다 태양전지 · 라디에이터 · 간격 수백 m – 수 km · FSO 링크 (*'similar to Google's Project Suncatcher concept'* [33]) → **Thermal-Radiative Crosstalk** (시야 가림 · 상호 가열 → 중심 열 함정) |
| 명제 (thesis) | **Thermal-Aware Heterogeneity Thesis** — 균일 부하 분배를 버리고 공간 · 시간 냉각 차이를 *'a primary, schedulable computational resource'* 로 다룬다 (p.1) |
| 해법 | **TLB** — 열 원격측정 → 능력 점수 w_i → 비대칭 마이크로배치 (닫힌 고리 · §4) · 개념 증명은 **비례 휴리스틱** (식 7–9) + 이중 고리 (거친 재분배 + 사건 구동 안전망) |
| 기여 (p.2 원문 4 개) | ① 역설 정의 ② 이질성 명제 ③ TLB 틀 ④ 밀집 다노드 그물 평가 방법 — *'TLB restores MFU and extends hardware lifespans by reducing cyclic thermal stress, thereby amortizing the embodied carbon of ODCs'* |
| 성공 척도 (p.6) | 지상은 순간 처리량 (MFU) · ODC 는 ***'hardware survivability'*** (태양광이라 *'energy is abundant, but hardware lifespan is strictly finite'*) — 처리량은 '부산물' |
| 저자가 그은 선 | 비례 휴리스틱은 *'a baseline feasibility demonstration, not a terminal algorithmic solution'* · 경계 안전의 수학적 보장 없음 (p.4) · 환경 추상화는 *'intentional, conservative baseline'* (p.3) · 궤도역학 · 3D 광선 추적은 *'immediate trajectory for future work'* (p.3) |
| 하지 않은 것 | 배터리 · 전력 저장 · 식 운전 · 방사선 · 실제 하드웨어 측정 · 본문에 매개변수 값 · 온도 시계열 · 매개변수 민감도 · 안전망 작동 모의 결과 |

---

## 3. 핵심 수치 총정리 ★

> 숫자 표기: **본문** = 본문 명시값 · **`Fig. 2` 칸** = 그림 칸에 인쇄된 숫자 (본문에 없는 칸 · 0.1 K) · **figure-read ≈** = 화소 판독 · **우리 산수** = 우리가 원문 값으로 계산한 것.

### 3a. 시스템 · 모의 구성

| 항목 | 값 | 출처 | 비고 |
|---|---|---|---|
| 통신 지연 요구 | sub-10 μs (텐서 병렬) | 본문 p.1 · p.2 · [28] | 우리 산수: 빛은 10 μs 에 ≈3.0 km 간다 — '3 m 근접' 은 지연 예산에서 유도되지 않는다 (§10-⑥) |
| 밀집 예 | *'3-meter physical proximity'* | 본문 p.1 | 어느 구조의 값인지 · 근거 없음 |
| Swarm 노드 간격 (구조 설명) | 수백 m – 수 km | 본문 p.3 §3.1 | 모의 격자의 간격 · 라디에이터 크기는 없음 |
| Monolithic 규모 (구조 설명) | MW – GW | 본문 p.3 §3.1 | 모의 노드 전력 (W) 없음 |
| Monolithic 모의 | **64 노드 = 액체 냉각 관 8 × 관당 8 노드** (데이지 체인) | 본문 p.5 §5.1 | `Fig. 2` 에서 Node X = 관 · Node Y = 관 위 위치 (Row 7 = 하류 출구) |
| Swarm 모의 | **36 위성 · 6 × 6 평면 격자** · 복사 시야 인자 모델 (서로 열 그림자) | 본문 p.5 §5.1 | ρ_i 값 없음 |
| 정책 둘 | **Baseline (Uniform)** — 전역 마이크로배치를 균등 분할 (PyTorch DDP 흉내) · **TLB (Proportional)** | 본문 p.5 §5.1 | α 값 없음 |
| 추적량 | 순간 하드웨어 온도 · 동적 처리 속도 (스로틀링) · 전역 걸음 동기 지연 | 본문 p.5 §5.1 | 시계열 그림 없음 |
| 작업 대리 모델 | **데이터 병렬 (DP) 이 텐서 병렬 (TP) 의 대리** — *'both rely on strict barrier synchronization, the straggler penalty induced by thermal throttling is structurally isomorphic'* | 본문 p.4 §3.4 | 가정 (§10-⑩) |
| 수명 모델 | 아레니우스 MTTF ∝ exp(E_a / k_B T) · **E_a 0.685 eV** (*'e.g.'* p.3 · *'apparent activation energy'* p.6) | 본문 p.3 · p.6 | 0.685 eV 의 출처 인용 없음 |
| 코드 | 각주 1 `https://github.com/Sukiiichan/sdc-sim` | 본문 p.5 | **이 digest 는 저장소를 안 봤다** |

### 3b. 온도 지도 — `Fig. 2` ★ (V29 의 원전)

**본문이 말한 값** (p.5 §5.2 · 전부 '반복 평균 노드 칩 온도' · 모의):

| 구성 | 위치 | Baseline | TLB | Δ | 출처 |
|---|---|---|---|---|---|
| Monolithic | 하류 (Row 7) — 최고 | **354.4 K (81.3 °C)** *'thermal saturation'* | **353.3 K (80.2 °C)** *'maximum temperature'* | −1.1 K | 본문 p.5 · `Fig. 2` 위 두 판 |
| Swarm | 중심 (*core*) — 최고 | **357.2 K (84.1 °C)** *'severe heat traps'* | **353.9 K (80.8 °C)** | −3.3 K | 본문 p.5 · `Fig. 2` 아래 두 판 |
| Swarm | *'periphery'* / *'edge'* (= 네 모서리) | **344.5 K (71.4 °C)** | **351.9 K (78.8 °C)** | **+7.4 K** | 본문 p.5 · `Fig. 2` |

- °C 환산은 K − 273.15 를 0.1 °C 로 반올림한 값이다 (우리 검산 6 쌍 모두 일치).

**`Fig. 2` 칸 숫자 — Monolithic** (한 줄의 8 칸이 모두 같은 값):

| Node Y (관 위 위치) | 0 (상류) | 1 | 2 | 3 | 4 | 5 | 6 | 7 (하류) |
|---|---|---|---|---|---|---|---|---|
| Baseline (K) | 342.7 | 345.4 | 347.7 | 349.7 | 351.3 | 352.6 | 353.6 | 354.4 |
| TLB (K) | 347.7 | 348.9 | 349.9 | 350.7 | 351.5 | 352.1 | 352.7 | 353.3 |
| Δ (K, 우리 산수) | +5.0 | +3.5 | +2.2 | +1.0 | +0.2 | −0.5 | −0.9 | −1.1 |

**`Fig. 2` 칸 숫자 — Swarm** (6 × 6 · 행 = Node Y 0–5 · 열 = Node X 0–5):

```
Baseline                                   TLB
344.6 350.2 350.6 350.6 350.2 344.6        351.9 353.4 353.5 353.5 353.4 351.9
350.2 356.9 357.1 357.1 356.9 350.2        353.4 353.7 353.8 353.8 353.7 353.4
350.6 357.1 357.2 357.2 357.1 350.6        353.5 353.8 353.9 353.9 353.8 353.5
350.6 357.1 357.2 357.2 357.1 350.4        353.5 353.8 353.9 353.9 353.8 353.5
350.1 356.9 357.1 357.1 356.9 350.1        353.4 353.7 353.8 353.8 353.7 353.4
344.5 350.1 350.4 350.4 350.1 344.5        351.9 353.4 353.5 353.5 353.4 351.9
```

| 대칭 묶음 (노드 수) | Baseline (K) | TLB (K) | Δ (K, 우리 산수) |
|---|---|---|---|
| 모서리 (4) | 344.5–344.6 | 351.9 | **+7.3 – +7.4** |
| 가장자리 · 모서리 아님 (16) | 350.1–350.6 | 353.4–353.5 | +2.9 – +3.3 |
| 안쪽 4 × 4 (16) | 356.9–357.2 | 353.7–353.9 | −3.2 – −3.3 |

**우리 산수** (`Fig. 2` 칸 숫자에서):

| 지표 | Monolithic Baseline | Monolithic TLB | Swarm Baseline | Swarm TLB |
|---|---|---|---|---|
| 최고 − 최저 (K) | 11.7 | **5.6** | 12.7 | **2.0** |
| 노드 평균 (K) | 349.68 | 350.85 (**+1.18**) | 352.69 | 353.43 (**+0.74**) |
| TLB 가 데운 / 식힌 노드 | — | **40 / 24** (Row 0–4 / Row 5–7) | — | **20 / 16** (가장자리 전부 / 안쪽 전부) |

- **T_soft = figure-read ≈358.2 K (≈85.0 °C)** — `Fig. 2` 공유 색막대의 검은 점선 (범례 *'-- Soft threshold'*). 원본 래스터에서 눈금 360 K (851.5 px) · 355 K (949.5 px) 사이 887.5 px 에 있다 → 358.16 K. **본문에는 T_soft · T_hard 값이 없다.** 네 판의 모든 칸이 이 점선 아래다 (최고 357.2 K 도 ≈1 K 아래).
- Swarm **Baseline 만** 위아래 0.1–0.2 K 비대칭이다 (Row 0 모서리 344.6 대 Row 5 344.5 · (3,5) 350.4 대 (2,5) 350.6) — TLB 판은 완전 대칭. 원문 설명 없음.
- 색막대 눈금 345–370 K · 양끝 확장 삼각형 · 색지도는 YlOrRd 꼴 (원문에 도구 언급 없음).

### 3c. 처리량 · 지연 — `Fig. 3` ★

| 구성 | 정책 | MFU (본문 · 그림 글상자) | 노드 계산 시간 (tick) — figure-read ≈ | 최댓값 × MFU (우리 산수) |
|---|---|---|---|---|
| Monolithic (64) | Baseline | **75.1 %** | 8 계단 × 8 노드: 3.94 · 4.07 · 4.21 · 4.35 · 4.49 · 4.65 · 4.82 · **5.00** | ≈3.75 |
| Monolithic (64) | TLB | **82.7 %** | 8 계단 × 8 노드: 4.25 · 4.30 · 4.36 · 4.41 · 4.43 · 4.48 · 4.51 · **4.53** | ≈3.75 |
| Swarm (36) | Baseline | **90.0 %** | 6.66–6.67 (4 노드) · 6.77–6.80 (16) · 7.33–**7.41** (16) | ≈6.67 |
| Swarm (36) | TLB | **90.2 %** | 6.92 (4) · 6.93 (8) · 6.94 (4) · 7.02 (8) · 7.03 (8) · **7.39 (4)** | ≈6.67 |

- x 축 = *'Node Rank (Fastest to Slowest)'* — 정책마다 따로 정렬했으므로 **같은 순위의 파랑 · 주황 막대는 같은 노드가 아니다.** y 축은 0 에서 시작하지 않는다 (≈3.9 · ≈6.65) — 차이가 커 보인다. 'tick' 은 단위 없는 모의 시간 (초 환산 없음).
- 판독 방법: 원본 래스터 (2084×887) 에서 y 눈금 (왼쪽 판 5.0–4.0 · 오른쪽 판 7.4–6.7) 화소에 직선을 맞추고, C0 파랑 · C1 주황 막대의 윗변 화소를 막대마다 읽었다. 순위 0 막대 (와 Monolithic Baseline 순위 1) 는 같은 화소 열에 범례 견본이 있어 자동 판독에서 빠졌다 — 확대해 눈으로 보면 이웃 막대와 같은 높이다 (같은 계단).
- **MFU 정의는 본문에 없다** — 두 정책 모두 '최댓값 × MFU' 가 같은 값 (Monolithic ≈3.75 · Swarm ≈6.67 tick) 이라 **MFU ≈ (이상 계산 시간) ÷ (가장 느린 노드 시간)** 꼴로 보인다 (우리 추정). 두 이상 시간의 비 3.75 / 6.67 ≈ 0.563 = 36 / 64 → 두 구성이 **같은 전역 배치를 64 · 36 노드로 나눴다**는 뜻으로 읽힌다 (우리 추정).
- Monolithic 개선 비 82.7 / 75.1 = 1.101 ≈ 최댓값 비 5.00 / 4.53 ≈ 1.103 (우리 산수) — MFU 개선은 전부 **가장 느린 노드의 단축**에서 온다.
- Swarm Baseline 의 4 · 16 · 16 묶음은 `Fig. 2` 의 모서리 · 가장자리 · 안쪽 4 × 4 와 수가 같다 (차가운 순 = 빠른 순 · 우리 대응).
- **Swarm TLB 의 묶음 크기 4 · 8 · 4 · 8 · 8 · 4** 는 6 × 6 격자의 대칭 묶음 (모서리 4 · 모서리 옆 가장자리 8 · 가운데 가장자리 8 · 안쪽 모서리 4 · 안쪽 가장자리 8 · 중심 4) 크기와 맞는다. 가장 느린 4 노드 (≈7.39) 가 어느 묶음인지 그림은 말하지 않는다 — 식 (9) 가 시야 인자가 가장 큰 노드에 일을 가장 많이 주므로 **모서리**일 가능성이 크다 (우리 추정).
- Monolithic 은 가장 빠른 노드 (≈3.94) 도 MFU 가 함의하는 이상 시간 ≈3.75 보다 ≈5 % 느리다 — 평균 342.7 K (T_soft 보다 ≈15 K 아래) 인 가장 차가운 줄도 스로틀링됐다는 뜻이다. Swarm 가장자리 (평균 350.1–350.6 K) 도 이상보다 ≈1.5–2 % 느리다. **반복 평균 온도 (`Fig. 2`) 가 순간 최고 온도를 크게 가린다**는 흔적이다 (우리 해석 · 원문에 시계열 없음).

### 3d. 수명 — 아레니우스 (§3.3 p.3 · §5.3 p.6)

| 노드 | 본문 MTTF 증가 | 우리 재현 (식 (5) · E_a 0.685 eV · E_a/k_B = 7949 K · `Fig. 2` 값) | 본문 값이 나오려면 |
|---|---|---|---|
| Swarm 중심 (357.2 → 353.9 K) | **+6.15 %** | **+23.1 %** | ΔT ≈0.96 K 이거나 E_a ≈0.20 eV |
| Monolithic 하류 출구 (354.4 → 353.3 K) | **+1.71 %** | **+7.2 %** | ΔT ≈0.27 K 이거나 E_a ≈0.17 eV |

- **재현 안 됨** — 원문은 MTTF 에 어느 온도 (순간 시계열 · 최고 · 반복 평균) 를 넣었는지 안 밝힌다. 위 '우리 재현' 은 `Fig. 2` 반복 평균을 넣은 값이다. (1 − MTTF_base/MTTF_TLB 로 정의를 바꿔도 18.7 % · 6.8 % 라 안 맞는다.)
- **본문은 가장 뜨거운 노드 둘만 보고한다.** 같은 식 · 같은 평균값 (우리 재현 방식) 으로 TLB 가 **데운** 노드를 셈하면:

| 노드 (우리 산수) | ΔT | MTTF 변화 |
|---|---|---|
| Swarm 모서리 344.5 → 351.9 K | +7.4 K | **−38 %** |
| Swarm 가장자리 350.1–350.6 → 353.4–353.5 K | +2.9 – +3.3 K | −17 – −19 % |
| Monolithic Row 0 342.7 → 347.7 K | +5.0 K | **−28 %** |
| Monolithic Row 4 351.3 → 351.5 K | +0.2 K | −1.3 % |
| (대조) Monolithic Row 5–6 | −0.5 · −0.9 K | +3.3 · +5.9 % |

- 크기는 방법 (평균 대 시계열) 에 따라 달라지지만 **방향은 견고하다** — 데워진 노드의 수명은 같은 모델로 준다. 클러스터 수명을 '첫 고장' 으로 볼지 '고장 총수' 로 볼지 원문은 정의하지 않는다 (§10-④).

### 3e. 원문에 **수치가 없는** 것 — 우리 트랙에서 제일 중요한 칸

| 무엇 | 상태 |
|---|---|
| T_soft · T_hard · S_min | 값 없음 (T_soft 만 색막대 점선 figure-read ≈358.2 K) |
| P_idle · P_max · γ (식 1) · C_i · η (식 2) | 없음 |
| ρ_i 분포 · α · T_amb · 냉각수 입구 온도 · 유량 | 없음 |
| B_global · 마이크로배치 · 시간 걸음 · 모의 길이 · 반복 수 · 'tick' 의 실제 시간 | 없음 |
| MFU 정의 | 없음 (§3c 추정) |
| 노드 전력 (W) · 라디에이터 면적 · 모의 위성 간격 · 궤도 | 없음 |
| 온도 진동 폭 (ΔT) · 사이클 수 · 시계열 | 없음 (*'relentless temperature oscillation'* 은 서술만 · p.6) |
| 안전망 작동 · 동적 배치 오버헤드 | 모의 결과 없음 (서술만 · p.4–5) |
| **배터리 · 전력 저장 · 식 운전** | **0** |

---

## 4. 모델 · 방법 ★ (DFT 0 — 템플릿의 DFT 칸은 전부 n/a)

- code / version: 저자 **시간 진행 열–연산 공동 모의기** (각주 1 · GitHub `Sukiiichan/sdc-sim` · 안 봤다) · functional · pseudo · k-points · ecut · DFT+U · AIMD · MLIP · 무질서 처리: **n/a**.

### 4a. 노드 · 열 모델 (§3.1–3.2, p.3)
- 노드 i: 열용량 C_i · 전력 한계 (P_idle, P_max) · 최대 처리 속도 S_max.
- **식 (1)** P_in = P_idle + (P_max − P_idle)(S_instant / S_max)^γ — 연산 부하 → 발열 (비선형 · γ 값 없음).
- 과도 상태는 순 열류 P_in − P_out 이 정한다 (본문 문장 · C_i dT/dt = P_in − P_out 꼴로 읽힌다 — 우리 해석).
- **Monolithic (Thermal-Fluid Crosstalk)**: **식 (2)** T_fluid⁽ⁱ⁾ = T_fluid⁽ⁱ⁻¹⁾ + η P_out⁽ⁱ⁻¹⁾ (상류가 냉각수를 데운다) · **식 (3)** P_out⁽ⁱ⁾ ∝ T_instant⁽ⁱ⁾ − T_fluid⁽ⁱ⁾ (대류 · 선형) → 하류 열 함정.
- **Swarm (Thermal-Radiative Crosstalk)**: **식 (4)** P_out ∝ T_instant⁴ − T_amb⁴ (Stefan–Boltzmann) 에 **유효 시야 인자 ρ_i ∈ (0, 1]** (가장자리 높음 · 중심 *'significantly lower'*). 이웃이 직접 쏘는 상호 가열 항은 식에 없다 (§3.1 *'Warmer nodes may also radiate waste heat directly toward their neighbors'* 서술만).
- **환경 추상화 (p.3 — V29 의 핵심 문단, 원문 그대로)**: *"Note that our current formulation employs a time-averaged, steady-state deep space environment abstraction. We deliberately isolate the endogenous thermal crosstalk (heat generated strictly by the AI payload and throttled by topological proximity) from exogenous orbital thermodynamics. Highly transient space environment factors, including direct solar flux, Earth infrared emissions, albedo effects, orbital eclipse cycles, and complex 3D spacecraft attitude geometries, are thus abstracted out of this proof-of-concept simulation. This abstraction is an intentional, conservative baseline. Exogenous variables introduce severe high-frequency thermal transients that will inevitably exacerbate the thermal variance across the cluster."*

### 4b. 스로틀링 · 수명 모델 (§3.3, p.3)
- T_instant > T_soft 이면 S_instant 가 S_max 에서 선형으로 줄고, T_hard 에서 최소 안전 속도 S_min 에 묶인다.
- **식 (5)** MTTF ∝ exp(E_a / k_B T) · E_a *'e.g., 0.685 eV'* — *'even minor reductions in peak operating temperatures yield disproportionately large extensions in hardware lifespan'*. ⚠ 사이클 피로 모델 (Coffin–Manson 류 · ΔT 와 횟수) 은 **없다** — 아레니우스는 온도 체류만 본다 (§10-⑤).

### 4c. 작업 모델 (§3.4, p.4)
- 데이터 병렬: 모든 노드가 모델 전체 복제본 · 전역 배치 B_global 을 노드마다 마이크로배치 b_i 토큰으로 나눈다 · 계산 시간 ∝ b_i / S_i(T).
- **식 (6)** t_step = max_i ( t_comp(i) + t_comm ) — 장벽 동기 (All-Reduce) 라 **가장 느린 노드 하나**가 걸음을 정한다 ('max' 연산 = 역설의 귀결).
- 텐서 병렬 대신 DP 를 쓰는 이유: 마이크로초 광 라우팅 + 거시 열역학 모의는 *'computationally intractable'* · 둘 다 장벽 동기라 낙오 벌점이 *'structurally isomorphic'*.

### 4d. TLB (§4, p.4–5)
- **4.1 틀**: 열 원격측정 (순간 실리콘 온도 · 냉각수 예열 정도 · 동적 시야 가림) → **능력 점수 w_i** (실시간 열 여유) → 비대칭 작업 분할 (DP 마이크로배치). 결정 엔진은 볼록 최적화부터 심층 강화학습까지 끼울 수 있다고 쓴다.
- **4.2 개념 증명 = 비례 휴리스틱**: **식 (7)** b_i = 1 + ⌊(B_global − |N|) · w_i / Σ_k w_k⌋ (모두 최소 1 단위 · 반올림 나머지는 점수 높은 노드에) · **식 (8)** Monolithic w_i = 1.0 + α (L_pipe − idx_i) (상류 우선 · L_pipe = 관 위 노드 수 · idx_i = 0 부터) · **식 (9)** Swarm w_i = 1.0 + α ρ_i (가장자리 우선) · α = '공격성 배수' (값 없음). 저자: *'a baseline feasibility demonstration'* · *'a necessary diagnostic probe'*.
- ⚠ 식 (8)–(9) 는 **관 위치와 시야 인자 (기하) 만** 쓴다 — 온도 입력이 없다. 본문도 p.5 에서 *'static proportional heuristic'* 이라고 부른다. 초록의 *'dynamically migrates … based on instantaneous fluid temperatures or absorbed radiation'* 은 모의된 것이 아니다 (§10-①).
- **4.3 AI 스택 통합**: 하드웨어 쪽은 *'standard space-grade baseboard management controllers'* 로 실리콘 온도 · 냉각수 상태를 읽는다 · 응용 쪽은 PyTorch DDP · Megatron-LM 에 *'Thermal-Aware Data Sampler'* 를 끼운다 · 배치 크기 변경 오버헤드 (메모리 재할당 · 그래프 재컴파일) 는 `torch.compile` 동적 모양 또는 미리 컴파일한 배치 크기 묶음으로 *'near-zero software overhead'* (측정 없음) · **이중 고리**: ① 재분배는 *'coarse-grained intervals (e.g., epoch boundaries) to handle slow-moving thermal dynamics like orbital eclipses'* ② 사건 구동 안전망 — 노드가 T_soft 에 빠르게 다가가면 비동기 즉시 작업 대피 · *'This completely prevents catastrophic threshold violations'* (모의 · 시험 근거 없음).

### 4e. 모의 설정 (§5.1, p.5)
- 시간 진행 열–연산 공동 모의기 (각주 1) · DP 작업 · Monolithic 64 노드 (관 8 × 8) · Swarm 36 위성 (6 × 6 평면) · 정책 Baseline 대 TLB · 순간 온도 · 속도 · 걸음 지연 추적. **재분배 주기 (매 걸음 대 epoch) · 안전망 포함 여부 · 모의 길이는 적혀 있지 않다.**

### 4f. Post-processing ★
- **무엇**: ① 반복 평균 노드 칩 온도 열지도 (`Fig. 2` — 칸 인쇄값 · 공유 색막대 · T_soft 점선) ② 노드 계산 시간 정렬 막대 + MFU 글상자 (`Fig. 3`) ③ 아레니우스 MTTF 비 (본문 숫자 둘).
- **도구**: 원문에 없음 (모양은 matplotlib 기본 — C0 파랑 · C1 주황 · YlOrRd · 우리 읽기).
- **우리 판독**: PyMuPDF 로 PDF 의 래스터 원본을 꺼내 눈금 화소에 직선을 맞추고 막대 윗변 · 점선 행을 읽었다 (§3b · §3c) · 아레니우스 · 평균 · 최고−최저는 `Fig. 2` 칸 숫자로 셈 (우리 산수).

---

## 5. 결과 — 섹션별 상세 (그림 실독 포함)

### 5.1 서론 (§1, p.1–2) — 역설의 정의
- ODC 가 *'zero operational carbon'* 이어도 발사 내재 탄소를 갚으려면 **수명 MFU** 를 최대로 해야 한다는 틀에서 출발한다.
- 동기 학습의 *"All-or-Nothing"* 동기 (All-Reduce) 아래 열로 막힌 낙오자 하나가 전체를 멈추고, 지속되는 열 정체가 열 피로 → 수명 단축 → 'space e-waste' 를 낳는다.
- 두 구조 (Monolithic · Swarm) 와 두 누화 (유체 · 복사) 를 짝짓고, 명제 (Thermal-Aware Heterogeneity) 와 TLB 를 낸다. 기여 4 개는 §2 표.

### 5.2 관련 연구 (§2, p.2–3)
- **2.1 ODC 분산 연산**: 궤도 처리 · 원격탐사 오프로딩 [8, 9, 13] 은 주로 **비동기** 작업 · 동기 LLM 학습을 FSO 로 하려면 극단적으로 촘촘한 위상이 필요 [12] · 그 열 결과는 간과됐다.
- **2.2 우주선 열관리**: 복사 주력 + 전도 · 유체 고리 · PCM · 코팅 [16–18, 30] · 전통 설계는 우주 시야가 열려 있고 내부 발열이 고립됐다고 가정 · 지상 HPC 의 펌프 액체 고리 열 축적 [7] · 단순 편대의 복사 상호 가열 [24] 은 있지만 GW 급 단일 구조 · 밀집 편대의 다중 규모 동적 열 혼잡은 없다 · 하드웨어 과잉 설계는 질량 → 내재 탄소 [23] · 기계적 재배치는 추진제를 쓴다 · 연산 부하가 만드는 빠른 주기 열 피로는 거의 다루지 않았다 → *'A software-defined approach to thermal management is highly desirable but remains underexplored.'*
- **2.3 기존 부하 분산**: 지상은 처리량 · 메모리 · 대역 최적화 [10, 19, 34] · 열 인지 배치 [1, 14] 는 공랭 · HVAC 에 묶인 냉각 에너지 (운영 탄소) 최적화라 ODC 로 옮길 수 없다 · ODC 는 태양광이라 **전기료가 아니라 열 스트레스 · 수명**을 최적화해야 한다 · 균등 분산은 냉각 여유가 작은 노드를 T_hard 로 몰아 낙오 문제 [10, 11] 를 만든다.

### 5.3 ODC 두 구조 — `Fig. 1` (§3.1, p.1 · p.3)
- `Fig. 1` (실독): 개념도라 수치가 없다. 왼쪽 **Monolithic** 은 4 줄 × 4 노드 (모의의 8 × 8 이 아니라 도식) · 각 줄 왼쪽 *'Coolant Inlet (Cold)'* → 오른쪽 *'Coolant Outlet (Hot)'* · 노드 색이 흐름 방향으로 파랑 → 강청 → 연분홍 → 빨강. 오른쪽 **Swarm** 은 4 × 4 격자 · **네 모서리만 파랑** (*'High Radiative Cooling'* 라벨 4 개) · 나머지 가장자리 연분홍 · **안쪽 2 × 2 진빨강** (*'Thermal Trap'*) · 물결 화살표 (우주로 복사) 는 **바깥 줄 노드의 바깥쪽에만** 있고 이웃 사이에는 양방향 화살표 (상호 복사). 아래 색막대 *Cold → Hot · 'Temperature'*.
- 그림의 Monolithic 냉각수는 **가로 (줄 방향)** 로 흐르지만 `Fig. 2` 의 열지도는 **세로 (Node Y)** 가 관 위 위치다 — 도식과 결과 그림의 방향이 다를 뿐 모순은 아니다.
- 우리 읽기: 도식은 복사가 **편대 평면 안 (옆)** 으로 나가서 이웃에 막히는 그림이다 — 라디에이터가 평면 밖 (우주 쪽) 을 보면 같은 평면 이웃의 가림은 거의 없다. 원문은 라디에이터 방향을 적지 않는다 (§10-⑥).

### 5.4 열 모델 + 환경 추상화 (§3.2, p.3) ★ 우리 트랙의 핵심 쪽
- 식 (1)–(4) 는 §4a. 이 절이 V29 의 '식 제외' 근거다 — 식 · 태양 직사 · 지구 IR · 알베도 · 3D 자세를 *'abstracted out of this proof-of-concept simulation'*.
- 저자의 정당화: ① 내생 열 누화 (AI 탑재체가 만든 열) 를 외생 궤도 열역학과 *'deliberately isolate'* ② 외생 변수는 변동을 *'inevitably exacerbate'* 할 뿐 역설의 기본 역학을 부정하지 않고 오히려 소프트웨어 열 조율의 필요를 *'amplify'* 한다 → *'intentional, conservative baseline'*. **이 주장에 정량 근거는 없다** — 식 · 태양을 넣은 대조 모의가 없다.
- 향후 과제: 고충실도 동적 궤도역학 · 3D 광선 추적을 공동 모의기에 넣기.

### 5.5 스로틀링 · 수명 · 작업 모델 (§3.3–3.4, p.3–4)
- §4b · §4c. 핵심 논리는 식 (6) 의 'max' — 중심 (Swarm) · 하류 (Monolithic) 노드의 S_i(T) 저하가 곧 클러스터 MFU 붕괴.

### 5.6 TLB (§4, p.4–5)
- §4d. 휴리스틱이 '최적 해가 아니라 진단 탐침' 이라는 자기 규정과, 안전망이 *'absolute physical backstop'* 이라는 강한 문장이 함께 있다 — 후자는 모의 · 시험 근거가 없다.

### 5.7 열 함정 해소 — `Fig. 2` (§5.2, p.5) ★
- **본문 서술**: Baseline 에서 역설이 *'manifests rapidly'* — Monolithic 은 냉각 고리를 따라 열이 쌓여 하류 (Row 7) 가 *'thermal saturation (up to 354.4 K / 81.3°C)'*, Swarm 은 중심이 복사 시야 가림으로 *'severe heat traps reaching 357.2 K (84.1°C)'* · 가장자리 위성은 *'significantly cooler (344.5 K / 71.4°C)'*. TLB 는 상류 · 가장자리로 무거운 일을 옮겨 Monolithic 최고 353.3 K (80.2 °C) · Swarm 중심 353.9 K (80.8 °C) · 가장자리 351.9 K (78.8 °C) 로 *'effectively eliminating spatial heat traps'*.
- **그림 실독 (§3b 표)**: 본문 값 6 개가 모두 칸 숫자와 맞는다. 그림에서 더 보이는 것:
  - Monolithic 은 **줄마다 8 칸이 같은 값** — 관 8 개가 똑같이 행동하는 대칭 모의다. Baseline 은 상류→하류 +11.7 K 단조 증가 · TLB 는 +5.6 K 로 기울기가 반이 됐지만 **사라지지 않았다** — 최고는 1.1 K 만 내렸고 상류는 5.0 K 올랐다.
  - Swarm Baseline 은 '모서리 (344.5–344.6) · 가장자리 (350.1–350.6) · 안쪽 4 × 4 (356.9–357.2)' **세 층**이다 — 본문의 'periphery 344.5 K' 는 모서리 4 개뿐이고, 가장자리 대부분 (16 개) 은 안쪽보다 6.3–7.1 K 낮을 뿐이다.
  - Swarm TLB 는 최고 − 최저 2.0 K 로 거의 평평 — 그러나 '평평' 은 **가장자리를 데워서** 얻었다 (모서리 +7.4 K · 가장자리 +2.9–3.3 K · 안쪽 −3.2–3.3 K).
  - 노드 평균은 TLB 가 **더 높다** (Monolithic +1.18 K · Swarm +0.74 K · 우리 산수) — 식 (1) 의 γ > 1 이면 빠르게 돌수록 토큰당 에너지가 커지므로 스로틀링이 풀리면 총 발열이 늘 수 있다 (우리 해석 · γ 값 없음). 본문은 평균 상승을 말하지 않는다.
  - 모든 칸이 T_soft 점선 (figure-read ≈358.2 K) 아래 — '포화' · '심한 열 함정' 은 평균으로는 문턱 1–4 K 아래다 (순간 최고는 문턱에 닿을 수 있다 · §3c 마지막 줄).

### 5.8 수명 · 처리량 — `Fig. 3` (§5.3, p.6) ★
- **수명 (본문)**: Baseline 의 중심 노드는 *'relentless temperature oscillation and sustained peak temperatures (e.g., 357.2 K)'* 로 열 피로를 겪어 실리콘 다이 · 솔더 접합이 빨리 상한다 → TLB 는 경사를 펴고 최고를 묶어 *'cyclical throttling regimes'* 를 막는다 · 아레니우스 (E_a 0.685 eV) 로 **Swarm 중심 +6.15 % · Monolithic 하류 출구 +1.71 %** MTTF · *'This tangible extension of physical durability is the primary mathematical pathway to achieving sustainable orbital AI.'* → §3d: **재현 안 됨** · 데워진 노드는 보고 안 함 · 사이클 피로를 말하면서 체류 (아레니우스) 만 셈.
- **처리량 (본문)**: Swarm MFU 90.0 → 90.2 % 는 *'marginal'* 이지만 오히려 명제를 받친다 — Swarm 은 총 연산력이 모자라서가 아니라 국부 스로틀링의 구조적 지연 편차 때문에 실패한다 · Monolithic 은 *'severe step-like latency variance capping the MFU at 75.1% (which TLB decisively improves to 82.7%)'* · Swarm 에서 TLB 의 진짜 기여는 *'perfectly equalizing the computation time across all 36 nodes, indicated by the entirely flat TLB latency distribution'* · 0.2 % 는 *'merely a secondary mathematical byproduct'* · *'The primary objective of averting hardware destruction via thermal load balancing has been successfully achieved.'*
- **그림 실독 (§3c 표)**:
  - Monolithic Baseline 은 8 노드씩 8 계단 (≈3.94 → ≈5.00 tick · 최대/최소 ≈1.27) — 8 줄 (관 위 위치) 과 대응. TLB 는 ≈4.25 → ≈4.53 (≈1.07) 로 줄었지만 **역시 8 계단**이다.
  - **Swarm TLB 는 평평하지 않다** — 32 노드가 ≈6.92–7.03 tick (폭 ≈1.6 %) 에 모이고 **4 노드가 ≈7.39 tick 으로 혼자 높다**. 그 4 노드가 식 (6) 의 'max' 이고, Baseline 최장 ≈7.41 tick 과 거의 같아서 MFU 가 0.2 %p 만 오른다. 즉 0.2 % 는 '완전 균등의 부산물' 이 아니라 **TLB 가 만든 새 낙오 묶음의 흔적**이다 (§10-②).
  - Swarm Baseline 은 ≈6.66 (4) · ≈6.77–6.80 (16) · ≈7.33–7.41 (16) — `Fig. 2` 의 세 층과 수가 같다.
- '0.2 %' 는 정확히는 0.2 **%p** (상대 0.22 %) 다.

### 5.9 논의 · 결론 · 열린 과제 (§6, p.6)
- 결론: ODC 로 가면 불지속성의 뿌리가 운영 탄소에서 **발사 내재 탄소 + 우주 전자폐기물**로 옮겨 간다 · 소프트웨어로 수명을 늘리는 것은 *'the indispensable prerequisite for amortizing the embodied carbon of space-based AI'* · 장벽 동기가 걸린 모든 과학 작업으로 확장된다고 주장.
- 열린 과제 셋: ① **Dynamic Network-Thermal Co-design** — 편대 안 FSO 링크 재구성은 기계 · 광학 조향이 필요하고 노드 자세 · 복사 시야 인자를 즉시 바꾼다 ② **The E-Waste vs. Carbon Trade-off** — *'orbital chips currently cannot be repaired'* · '운영 탄소 0' 이 '일회용' 고급 가속기를 정당화하나 → 수명주기 평가 · 궤도 재활용 설계 ③ **Federated Thermal Telemetry** — 여러 제조사 · 다중 임차 편대에서 칩 설계를 드러내지 않고 '열 여유' 를 공유할 표준.

---

## 6. 논증 흐름 종합 — 어디가 두껍고 어디가 비었나

```
지상 AI = 에너지 · 물 위기 → ODC (운영 탄소 0 · 발사 내재 탄소) (p.1)
  └─ 동기 학습 (TP) sub-10 μs → 극단 밀집 ('3 m' 예) → Proximity-Thermal Paradox (p.1)
       ├─ [중간] 두 구조 · 두 누화: Monolithic 공유 냉각수 → 하류 열 함정 · Swarm 시야 가림 → 중심 열 함정 (Fig. 1 · 식 2–4)
       ├─ [얇음] 열 모델 매개변수 · ρ_i · 간격 · 전력 (식만 · 값 0)
       ├─ [중간] 해법: TLB (식 7–9 고정 기하 비례 배분 · 이중 고리 · 안전망은 서술)
       ├─ [중간] 모의: 최고 −1.1 K · −3.3 K (Fig. 2) · MFU 75.1→82.7 % · 90.0→90.2 % (Fig. 3)
       ├─ [얇음] 수명: 아레니우스 +6.15 % · +1.71 % (가장 뜨거운 노드만 · 우리 재현 안 됨)
       ├─ [없음] 사이클 피로 모델 · 온도 시계열 · 안전망 작동 · 오버헤드 측정 · α 민감도 · 실측
       └─ [제외] 식 · 태양 직사 · 지구 IR · 알베도 · 3D 자세 (p.3 '보수적 기준선' — 정량 근거 없음)
```

- 주장의 무게중심은 **'균등 분배는 ODC 에서 틀렸다'** 는 정성 명제이고, 모의는 그 방향을 보여 주는 장난감이다. 수치 결과는 작다 (최고 온도 1.1–3.3 K · Swarm MFU 0.2 %p) — 큰 것은 Monolithic MFU (+7.6 %p) 하나다.
- 우리 트랙에 걸리는 셋 (배터리 · 식 · 열 환경) 은 전부 **[없음] 또는 [제외]** 칸에 있다.

---

## 우주 임무 관점

> 정의는 기획 원문 `kb/projects/space_battery/v3_1_final/knowledge/` — 가설 `00_RESEARCH_CHARTER.md` §3 · 시나리오 `02_MISSION_SYSTEM_MODEL.md` §1 · 계산 게이트 `03_DOE_AND_COMPUTE_GATES.md` §3. 기획 원문은 고치지 않았다.
> 판정은 **이 PDF (arXiv v2 · 7 pp) 를 직접 본 것만** 쓴다. 기획 주장의 상태 (VERIFIED 등) 는 기획이 매긴 것이고 우리 판정이 아니다.
> 읽기 목록 주석 값: `scenario=A,B · hyp=H6 · claim=V29` (목록 그대로 · 이견은 (e)).

### (a) 어디에 걸리나 — 시나리오 · 가설 · 계산 게이트

| 축 | 기획 정의 (요약) | 원문으로 본 연결 | 우리 판단 |
|---|---|---|---|
| **시나리오 A** | 지속 일조 근접 LEO DC (Dawn-Dusk SSO) · 배터리 = 피크 셰이빙 · 기동 · 짧은 계절성 식 · 저온 노출 낮음 | 원문은 **궤도를 정하지 않는다** (LEO · SSO · dawn-dusk · 고도 0 회 — 'LEO' 1 회는 참고문헌 [13] 제목). Swarm 의 본보기로 Suncatcher [33] (= `arcas2025_suncatcher` · dawn-dusk SSO 구상) 를 든다 · 환경은 '시간 평균 정상 심우주' — 식 · 태양 없음 (p.3) | **모의 단순화가 A 의 '식 없음' 쪽에 가깝다** — 궤도 선택으로서가 아니라 추상화로서. A 의 배터리 역할 · 식 길이는 원문에 없음 |
| **시나리오 B** | 주기적 일식 LEO DC (30–36 분 식) · 식 중 연산 유지 또는 스로틀링 + OISL/버스 유지 | **식을 모의에서 뺐다** (p.3) · TLB 바깥 고리가 '느린 열 변화 (예: 식)' 를 다룰 것이라는 설계 문장 (p.5) · 외생 변수가 변동을 키울 것이라는 정성 서술 (p.3) | **제외 · 향후 과제로만** 걸린다 — B 의 핵심 (식 중 전력 · 배터리 · 전력 제한 스로틀링) 은 0. 여기 '스로틀링' 은 **열** 스로틀링이지 전력 스로틀링이 아니다 |
| **H6** | 넓은 온도 허용범위 → 특정 임무의 열관리 질량 · 에너지 순절감 (ΔA_rad · ρ_rad + Δm_PPR + Δm_heater − Δm_restraint − Δm_cell-pack) | 전제는 같은 방향: *'Hardware over-provisioning adds prohibitive mass, severely exacerbating the embodied carbon footprint'* (p.2) → 하드웨어 대신 **소프트웨어로 열 여유를 쓴다**. 그러나 대상은 **연산 칩** · H6 의 항 (방열판 면적 · 히터 · 배터리 팩 · 구속 장치 질량) 수치 0 | **전제만 · 대상이 다르다 (GPU 노드)** — 기획 02 §2.2 '배터리 노드 ≠ GPU 노드' 의 **GPU 쪽** 문헌이다. H6 의 근거로 쓰지 않는다 |
| K0 (DFT) · K1–K2 (MLIP) · K3 (DEM/FEM) | LPSCl 구조 · 계면 / 온도 의존 물성 / 비등온 접촉 손실 | 소재 · 셀 · 압력 · 온도 이력 입력 **0** | **넣을 경계조건 없음** — 방법 교훈만 ((d)) |
| K4 · K5 | 후보 스크리닝 · PKA 방사선 | 해당 없음 (전리 방사선 0 회 — 'radiation' 3 회는 모두 열복사: *absorbed radiation* × 2 · *deep-space radiation*) | — |

### (b) 기획 주장 등록부 V29 행 — 기획이 이 논문으로 주장한 것 (`05_CLAIM_REGISTER.csv` 30 행, 원문 그대로)

| 칸 | 기획이 적은 것 |
|---|---|
| topic | arXiv:2606.26150 (Chen et al.) 실제 주제 |
| existing_claim | "v1.0 오인(식 Cold-Soak) -> 실제는 Proximity-Thermal Paradox (식 제외)" |
| actual_source | "Chen et al., arXiv:2606.26150v2 (pdfs/arxiv_2606.26150_hot_ai_cold_space.pdf)" |
| doi_or_official_url | https://arxiv.org/abs/2606.26150 |
| page_fig_table_section | "로컬 PDF 보유 및 v2.0 Track A 파싱 기록" |
| actual_test_conditions | "81.3->80.2°C / Swarm 84.1->80.8°C, 식(eclipse) 추상화 제외" |
| what_source_supports | "v2.0 Track A의 오연결 교정 확인" |
| validity_of_prior_interpretation | "2차 스니펫 오류를 원문으로 바로잡은 모범 사례" |
| contradictory_evidence | "없음" |
| revision_recommendation | "VERIFIED 유지; 식 Cold-Soak 근거로 인용 금지" |
| verification_status | VERIFIED (기획 판정) |

### (c) 원문 대조 판정 — V29

**요소별** (우리가 PDF 를 직접 본 것만):

| 요소 | 원문 | 쪽 · 그림 | 판정 |
|---|---|---|---|
| ① 실제 주제 = Proximity-Thermal Paradox | 초록 *'triggering a critical "Proximity-Thermal Paradox."'* · §1 *'triggering a critical Proximity-Thermal Paradox: the spatial compactness required for low-latency synchronization inevitably leads to intense thermal crosstalk.'* · 기여 1 *'We define the Proximity-Thermal Paradox in ODCs'* | p.1 · p.2 (+ p.3 · p.4 × 2 · p.5 · p.6 — 본문 8 회) | **지지** — 문제 정의의 주제어다. 논문의 제안 자체는 'Thermal-Aware Heterogeneity Thesis' + TLB (제목은 'Thermal-Crosstalk-Aware Scheduling') |
| ② 식 Cold-Soak 은 주제가 아니다 | 우리 전수 검색 (7 쪽 · PyMuPDF 텍스트 · 줄바꿈 하이픈 정규화): **battery 0 · soak 0 · storage 0 · night 0** · 'cold' = *cold coolant* (p.3) · *coldest fluid* (p.4) · 제목 · `Fig. 1` 라벨 ('Coolant Inlet (Cold)' × 2 · 색막대 'Cold') · 'eclipse' 2 회 (③) · 그림 3 장도 눈으로 봄 | 전 쪽 | **지지 (재현)** — 제목의 'Cold Space' 는 복사 방열의 차가운 싱크 (식 (4) 의 T_amb) 라는 수사다 |
| ③ 식 (eclipse) 추상화 제외 | *'… orbital eclipse cycles, and complex 3D spacecraft attitude geometries, are thus abstracted out of this proof-of-concept simulation.'* · 그러나 §4.3 *'workload redistribution occurs at coarse-grained intervals (e.g., epoch boundaries) to handle slow-moving thermal dynamics like orbital eclipses'* | p.3 §3.2 · p.5 §4.3 | **지지** — 모의에서 뺐다. 설계 서술 (TLB 바깥 고리) 에 '느린 열 변화' 의 예로 한 번 나온다 (모의 안 함). ⚠ p.3 은 식을 '고주파 열 과도' 묶음에, p.5 는 '느린 변화' 로 넣는다 — 원문 안에서 성격 규정이 갈린다 |
| ④ 81.3 → 80.2 °C | *'pushing the downstream nodes (Row 7) into thermal saturation (up to 354.4 K / 81.3°C)'* → *'For the Monolithic setup, the maximum temperature drops to 353.3 K (80.2°C).'* | p.5 §5.2 · `Fig. 2` 위 두 판 (Row 7 · 8 칸 모두 354.4 → 353.3) | **지지** — 값은 원문 그대로. 단 **Monolithic** (액체 냉각 구조) 의 하류 출구 노드 · 반복 평균 칩 온도 · 모의 출력 (등록부 칸엔 구조 라벨이 없다) |
| ⑤ Swarm 84.1 → 80.8 °C | *'the core nodes become severe heat traps reaching 357.2 K (84.1°C)'* → *'core temperatures reducing to 353.9 K (80.8°C)'* | p.5 §5.2 · `Fig. 2` 아래 두 판 (안쪽 최고 357.2 → 353.9) | **지지** — 같은 단서. 같은 문단의 가장자리 (모서리) 71.4 → 78.8 °C (+7.4 K) 는 등록부에 없다 |

**종합 판정: 지지** — V29 의 주장 본문 (실제 주제 = 근접 열 역설 · 식 Cold-Soak 아님 · 식 제외) 과 시험 조건 칸의 네 온도가 원문에 다 있고, '배터리 · 저온 방치 0 회' 는 우리 검색으로 재현된다.

**등록부 다른 칸에 붙는 단서 여섯** (메인 세션이 `our_check` 에 옮길 때 같이):
1. **actual_test_conditions 의 네 온도는 '시험 조건' 이 아니라 모의 출력이다** — 저자 공동 모의기 (각주 1) 의 *'Average Node Temperatures Over the Iteration'* (`Fig. 2` 제목) · 연산 노드 (GPU) **실리콘** 온도 · 가장 뜨거운 노드 값. 배터리 셀 온도도 외부 환경 온도도 아니다. 반복 평균이라 순간 최고는 더 높을 수 있다 (`Fig. 3` 의 스로틀링 흔적 · §3c). 앞 쌍은 Monolithic 이다.
2. **'식 제외' 는 '모의에서 뺐다' 가 정확하다** — §4.3 (p.5) 설계 서술에 'orbital eclipses' 1 회. 저자는 식 · 태양 · 지구 IR 을 넣으면 변동이 *'inevitably exacerbate'* 될 것이라고만 쓴다 (정량 0 · 대조 모의 0).
3. **page_fig_table_section '로컬 PDF 보유 및 v2.0 Track A 파싱 기록' 에 쪽이 없다** — p.3 §3.2 (추상화) · p.5 §5.2 + `Fig. 2` (온도) · p.5 §4.3 (식 1 회 언급).
4. **제목**: 읽기 목록 · 기획 아틀라스의 'The Proximity-Thermal Paradox in Orbital AI Constellations' 는 원문에 없다 — 원문 제목 'Hot AI in Cold Space: Thermal-Crosstalk-Aware Scheduling for Sustainable Orbital AI Clusters'. 그 문자열은 제목 · 부제 · 장/절 제목 어디에도 없고, 'Proximity-Thermal Paradox' 는 용어로 · 'orbital AI' 는 제목과 본문에 · 'constellation' 은 본문 4 회 따로 나온다.
5. **'v1.0 오인' · 'v2.0 Track A' · '2차 스니펫 오류' 는 기획 내부 이력이다** — 원문으로 확인할 수 없는 칸이다 (판정 대상 아님 · 원문에 없음).
6. **revision_recommendation "식 Cold-Soak 근거로 인용 금지" 는 원문 대조와 맞는다** — 더해서: 이 논문의 온도 (71–84 °C) 를 **배터리 온도창 · 외부 환경 온도 · 실제 ODC 운용 온도** 근거로도 쓰지 않는다. contradictory_evidence '없음' 에는 ③ 의 §4.3 한 문장을 단서로 붙인다.

### 배터리 · 일식 · 열 · 궤도 — 원문이 말하는 것 / 말하지 않는 것

| 주제 | 원문이 말하는 것 (쪽) | 원문에 없음 |
|---|---|---|
| **배터리 · 에너지 저장** | **없다 — 0 회** (battery · storage · BMS · SOC 0). 전력 쪽은 *'ODCs are powered by solar arrays (effectively zero operational carbon)'* (p.2) · *'solar-powered orbital swarms, energy is abundant'* (p.6) · Monolithic 의 외부 대형 라디에이터 · 태양전지 · Swarm 위성마다 *'its own solar panels and heat radiators'* (p.3) | 배터리 유무 · 화학계 · 용량 · 온도창 · 식 중 전력 · 피크 셰이빙 · *'energy is abundant'* 의 근거 (식이 있으면 성립하지 않을 수 있다 — 우리 해석) |
| **일식 (eclipse)** | 2 회: ① *'orbital eclipse cycles'* 를 태양 직사 · 지구 IR · 알베도 · 3D 자세와 함께 **모의에서 뺐다** · 외생 변수는 *'severe high-frequency thermal transients'* 로 변동을 키울 것 (p.3 §3.2) ② TLB 바깥 고리가 *'slow-moving thermal dynamics like orbital eclipses'* 를 epoch 경계 같은 거친 간격으로 다룬다 (p.5 §4.3 · 설계 문장) | 식 길이 · 횟수 · 궤도 · 식 중 온도 · 식 중 연산 운전 · 식 모의 결과. ⚠ ① 은 식을 '고주파 과도' 묶음에, ② 는 '느린 변화' 로 넣는다 (§10-⑫) |
| **열** | 전부 **연산 칩 (실리콘)** 열: 식 (1)–(5) · `Fig. 2` 반복 평균 칩 온도 344.5–357.2 K (71.4–84.1 °C · 모의) · T_soft/T_hard 스로틀링 · 아레니우스 수명 · '열 피로 · 솔더 접합' 서술 (p.6) · BMC 로 *'silicon temperatures and coolant states'* 를 읽는다 (p.4) | 배터리 · 셀 온도 · 외부 환경 온도 값 · T_amb · 냉각수 온도 · 라디에이터 면적 · 열부하 (W) · 열 시험 · 온도 시계열 · 사이클 폭 |
| **궤도** | 'orbit*' 는 일반어로만 (22 회) — Monolithic 은 *'tether-based orbital space stations (Starcloud-4)'* 와 비슷 · Swarm 은 *'Google's Project Suncatcher concept'* 와 비슷 (p.3) · Swarm 간격 수백 m – 수 km (p.3) | LEO · SSO · dawn-dusk · 고도 · 경사각 0 회 — **궤도를 정하지 않는다** |
| **'Cold Space'** | 제목 — 심우주가 복사 방열의 차가운 싱크라는 수사 (식 (4) 의 T_amb) | 저온 방치 · 저온 노출 · 저온 운전 0 |

> 🔑 **우리 해석 (원문 아님 · 표시해 둔다)**: 기획 시나리오 B 처럼 식이 있으면 *'energy is abundant'* 전제 (§5.3 의 '처리량보다 수명' 논리) 가 흔들린다 — 식 중에는 배터리 에너지가 연산을 묶고, 그때의 스로틀링은 열이 아니라 **전력** 제약이다. 원문은 이 경우를 다루지 않는다.

### (d) 셀 온도 대 외부 환경 온도 (기획 원칙 2) · 우리 계산으로 이을 것
- **원문의 온도는 셋이다**: ① 연산 칩 T_instant (모의 · `Fig. 2` 는 그 반복 평균) ② 냉각수 T_fluid (값 없음) ③ 복사 싱크 T_amb (값 · 정의 없음 · '시간 평균 정상 심우주'). **배터리 셀 온도는 0** · 외부 환경 온도는 고정 추상화 (값 없음). ⇒ 80–84 °C 를 배터리 셀 온도로도, 외부 환경 온도로도, 실제 ODC 운용 온도로도 읽지 않는다.
- **K0 · K1–K2 · K3 에 넣을 입력은 없다** (셀 · 소재 · 압력 · 온도 이력 0). 쓸 수 있는 것은 **방법 교훈 둘**이다: ① 사이클 손상과 체류 손상을 가르지 않으면 '열 피로' 주장을 받칠 수 없다 — 이 논문은 사이클 피로를 말하면서 아레니우스 체류만 셈한다. 기획 **H2** (B2 반복 대 B1a/B1b 단회 체류) 의 구분이 바로 그 자리다. ② 평균 온도 지도는 최고 온도를 가린다 — **K3** 비등온 DEM/FEM 에 경계 온도를 넣을 때 시간 평균이 아니라 이력 (최고 · 폭 · 횟수) 을 넣는다.
- 배치 착상 하나 (우리 해석 · 원문에 배터리 없음): Monolithic 처럼 배터리 모듈이 연산 노드와 냉각 고리를 공유하면 고리 위 위치가 배터리 입구 온도를 정한다 — 상류 배치가 배터리 온도창에 유리하다. 기획 수치와 섞지 않으려고 여기서 셈하지 않는다.

### (e) 이견 · 메인 세션에 넘길 것
- 주석은 목록 값 그대로 뒀다 (`scenario=A,B · hyp=H6 · claim=V29`). **가벼운 이견 둘**:
  ① **A 는 '궤도' 가 아니라 '모의 추상화 (식 없음 · 정상 상태)' 로만, B 는 '모의 제외 · 향후 과제' 로만 걸린다.** 그래도 V29 의 쓸모가 바로 'B (식) 근거로 쓰지 말라' 이므로 A,B 를 그대로 두는 데 반대하지 않는다.
  ② **H6 는 '전제 (열관리 = 질량) 만 · 대상이 GPU 노드'** 라는 단서를 `our_check` 에 같이 적기를 권한다 (H6 근거로 인용 금지).
- **`our_check` 제안 문장**: "2026-11-29 digest 원문 대조 (arXiv v2 · 7 pp): V29 **지지** — 실제 주제 = Proximity-Thermal Paradox (용어 · 본문 8 회) · battery · soak · storage 0 회 (재현) · 식은 모의 제외 (p.3 §3.2) · 81.3 → 80.2 °C (Monolithic 하류 출구) · 84.1 → 80.8 °C (Swarm 중심) = p.5 §5.2 · `Fig. 2`. 단서: 네 온도는 시험 조건이 아니라 모의 출력 (반복 평균 연산 칩 온도 · 배터리 · 외부 환경 온도 아님) · §4.3 (p.5) 설계 서술에 'orbital eclipses' 1 회 (TLB 바깥 고리 대상 · 모의 안 함) · 읽기 목록 제목은 원문에 없음 (원문 'Hot AI in Cold Space: …')."
- ⚠ 목록 항목의 `slug` 가 아직 `null` 이라 이 digest 의 space 주석은 시험 (`test_digest_space_marks_agree_with_list`) 에서 '목록 밖' 으로 걸린다 — 메인 세션이 `slug: "chen2026_hot_ai_cold_space_thermal_scheduling"` 를 채우면 풀린다. 목록 · 아틀라스의 `title` 을 원문 제목으로 바꿀지도 메인 세션 판단.

---

## 7. 우리 DFT 대비 (comp1 / modelc) — 비교할 값 없음 (`../our_dft_baseline.md`)

| 항목 | 이 논문 | 우리 | 차이 / 이유 |
|---|---|---|---|
| 이온전도 (축 A) | n/a | — | 소재 · 전해질 0 |
| 산화 안정 (축 B) | n/a | — | 같음 |
| 기계 물성 (축 C) | n/a | — | 같음 |
| 전자구조 (축 D) | n/a | — | 같음 |

→ `comparison_vs_ours.md` 에 넣을 것은 **Reference key 한 행뿐** (물성 4축 행 없음). 이 논문의 숫자 (칩 온도 · MFU · MTTF %) 는 우리 db 어느 값과도 같은 양이 아니다. ⚠ 같은 '아레니우스 · 활성화 에너지' 라는 말을 써도 E_a 0.685 eV 는 **반도체 고장 기구의 겉보기 값**이다 — 우리 이온 수송 Ea 와 같은 축에 놓지 않는다.

---

## 8. 적용 인사이트 (우주배터리 트랙)

- ① **V29 의 교훈 = 제목 · 조각 글로 분류하지 않는다.** 'Hot AI in **Cold** Space' 의 Cold 는 방열 싱크다 — 저온 방치 · 배터리와 0 관계. 이 논문은 우주배터리 근거 목록에서 **'쓰지 말 것' 표지**로만 쓴다.
- ② **ODC 열 환경 문헌의 공백이 그대로 남는다** — 이 논문은 식 · 태양 · 지구 IR 을 뺐으므로, 시나리오 B 의 식 열 과도 (외부 환경 → 위성 내부 → 셀) 는 다른 문헌 · 기획 1 차 모델에서 와야 한다. 배터리 온도 이력에 쓸 수치는 여기 없다.
- ③ **사이클 대 체류 (H2) 를 섞지 않는다** — 이 논문은 '열 피로 · 솔더 접합' 을 말하면서 아레니우스만 셈했고, 그 결과도 우리 재현과 3–4 배 어긋난다. 우리 Pilot (P2 −20↔60 °C 단기 사이클 · B1a/B1b 단회 체류) 결과를 쓸 때 **사이클 수 · ΔT 와 체류 온도–시간을 따로** 싣는다.
- ④ **'균등화' 는 공짜가 아니다** — TLB 는 가장 뜨거운 노드를 식히는 대신 Swarm 20 · Monolithic 40 노드를 데우고 평균 온도를 올렸다 (우리 산수). 배터리 팩에서 셀 · 모듈의 열 여유로 전류를 나누는 착상 (BMS 가지에 넘길 만한 것) 도 같은 맞바꿈을 갖는다 — 가장 뜨거운 셀의 노화를 줄이면 나머지의 노화가 는다 (우리 해석 · 원문에 배터리 없음).
- ⑤ **H6 의 자리 확인** — 이 논문은 GPU 노드의 열 여유를 소프트웨어로 쓰자는 쪽이라, 기획 02 §2.2 '배터리 노드 ≠ GPU 노드' 의 GPU 쪽이다. 배터리 쪽 H6 (넓은 셀 온도창 → 배터리 폐열 방열판 축소) 와 섞지 않는다.

---

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나 · 실독) | 우리 활용 |
|---|---|---|
| 1 | 두 ODC 구조 개념도 (수치 없음). 왼쪽 **Monolithic**: 4 줄 × 4 노드 (도식 · 모의는 8 × 8) · 각 줄 왼쪽 'Coolant Inlet (Cold)' → 오른쪽 'Coolant Outlet (Hot)' · 노드 색이 흐름 방향으로 파랑 → 빨강. 오른쪽 **Swarm**: 4 × 4 격자 · **네 모서리만 파랑** ('High Radiative Cooling') · 나머지 가장자리 연분홍 · 안쪽 2 × 2 진빨강 ('Thermal Trap') · 물결 화살표 (우주로 복사) 는 바깥 줄 노드의 바깥쪽에만 · 이웃 사이 양방향 화살표 (상호 복사) · 아래 색막대 Cold → Hot 'Temperature' | 배터리와 무관. 도식이 복사를 **편대 평면 안 (옆)** 으로 그린다 — 라디에이터가 평면 밖을 보면 이웃 가림은 거의 없다 (우리 읽기 · 원문은 라디에이터 방향을 안 적는다 · §10-⑥). 모서리만 차갑다는 도식은 `Fig. 2` 의 모서리 344.5 K 와 맞다 |
| 2 | '반복 평균 노드 온도' 열지도 4 판 (K · 칸마다 인쇄값) + 공유 색막대 (눈금 345–370 K · 양끝 확장) + 'Soft threshold' 점선 (figure-read ≈358.2 K ≈85 °C). Monolithic 8 × 8 (Node X = 관 · Node Y = 관 위 위치 · 한 줄 8 칸 같은 값) Baseline 342.7 → 354.4 · TLB 347.7 → 353.3. Swarm 6 × 6 Baseline 모서리 344.5–344.6 · 가장자리 350.1–350.6 · 안쪽 356.9–357.2 · TLB 351.9 · 353.4–353.5 · 353.7–353.9. 모든 칸이 점선 아래 · Swarm Baseline 만 위아래 0.1–0.2 K 비대칭 | **V29 의 네 온도의 원전** (Row 7 · 안쪽 최고) — 반복 평균 · 연산 칩 · 모의 값. 우리 산수: 최고 − 최저 11.7 → 5.6 K · 12.7 → 2.0 K · 평균 +1.18 · +0.74 K · TLB 가 Swarm 20 · Monolithic 40 노드를 데움 (§3b). 본문 'periphery 344.5 K' = 모서리 4 개뿐. 배터리 온도 · 외부 환경 온도로 쓰지 않는다 |
| 3 | 'Tail Latency & MFU' — 노드 계산 시간 (tick) 을 정책마다 빠른 → 느린 순으로 정렬한 막대 (파랑 Baseline · 주황 TLB · 같은 순위 ≠ 같은 노드 · y 축 0 아님). Monolithic: Baseline 8 계단 ≈3.94 → ≈5.00 · TLB ≈4.25 → ≈4.53 · MFU 75.1 → 82.7 %. Swarm: Baseline ≈6.66 (4) · ≈6.77–6.80 (16) · ≈7.33–7.41 (16) · TLB ≈6.92–7.03 (32) + **≈7.39 (4)** · MFU 90.0 → 90.2 % (figure-read · 원본 래스터 화소) | 본문 'entirely flat TLB latency distribution' 과 **어긋남** — TLB 가 Swarm 의 낙오를 4 노드 묶음으로 옮겼을 뿐 걸음 시간 (≈7.39) 은 거의 그대로 (§10-②). 최댓값 × MFU ≈3.75 · ≈6.67 tick 일정 → MFU = 이상 시간 ÷ 최장 노드 시간 꼴 (우리 추정). 배터리와 무관 |

---

## 10. 비판 — 이 논문의 약한 곳 ★

- ① **모의된 TLB 는 '동적 · 온도 기반' 이 아니다.** 초록은 *'dynamically migrates these intensive workloads to the coolest available units based on instantaneous fluid temperatures or absorbed radiation'* 이라지만, 평가한 휴리스틱 식 (8)–(9) 는 **관 위치 · 시야 인자 (고정 기하)** 에만 비례한다 — 본문도 *'static proportional heuristic'* (p.5) 이라고 부른다. 원격측정 · 안전망이 모의에 들어갔는지, 재분배 주기가 얼마인지 적혀 있지 않다.
- ② **`Fig. 3` 대 본문 (그림이 본문과 어긋남)**: *'perfectly equalizing the computation time across all 36 nodes, indicated by the entirely flat TLB latency distribution'* — 그림의 Swarm TLB 막대는 ≈6.92 – ≈7.39 tick 이고 **4 노드가 ≈7.39 로 혼자 높다** (figure-read). 그 4 노드가 걸음 시간이고 Baseline 최장 ≈7.41 과 거의 같아 MFU 가 0.2 %p 만 오른다 — '0.2 % 는 완전 균등의 부산물' 이 아니라 **TLB 가 만든 새 낙오 묶음** 때문이다 (모서리일 가능성 — 우리 추정). 식 (9) 가 시야 인자 큰 노드에 일을 과배분한 신호로 읽힌다.
- ③ **MTTF 숫자가 재현되지 않는다**: 식 (5) · E_a 0.685 eV · `Fig. 2` 값이면 Swarm 중심 **+23.1 %** · Monolithic 출구 **+7.2 %** 인데 본문은 +6.15 % · +1.71 % (§3d). 어느 온도를 넣었는지 밝히지 않는다 · E_a 0.685 eV 는 출처 없이 *'e.g.'* 다.
- ④ **수명은 가장 뜨거운 노드만 보고했다**: 같은 모델로 TLB 가 데운 노드 (Swarm 모서리 +7.4 K · 가장자리 +2.9–3.3 K · Monolithic Row 0 +5.0 K) 는 수명이 준다 (우리 재현 방식으로 −38 % · −17–19 % · −28 %). 노드 평균도 올랐다 (+0.74 · +1.18 K). 클러스터 수명을 '첫 고장' 으로 정의하면 균등화가 맞을 수 있지만, 원문은 정의도 맞바꿈도 말하지 않는다.
- ⑤ **'열 피로 · 사이클 열 스트레스 · 솔더 접합' 을 말하면서 사이클 모델이 없다**: 아레니우스는 체류 온도만 본다 · ΔT 폭 · 사이클 수 · Coffin–Manson 류 0 · *'relentless temperature oscillation'* 은 그림 · 수치 없이 서술만이다. 제목급 주장 ('extends hardware lifespans by reducing cyclic thermal stress') 을 받칠 계산이 없다.
- ⑥ **복사 누화의 크기가 근거 없이 크다**: ρ_i 값이 없다. §3.1 의 Swarm 간격 (수백 m – 수 km) 에서는 상호 시야 인자가 작다 — 등가 반경 5 m (≈80 m²) 원판 라디에이터를 가정하면 축 위 시야 인자는 100 m 에서 ≈0.0025 · 200 m 에서 ≈0.0006 (우리 어림) 이고, 3 m 에서야 ≈0.74 다. '중심은 *significantly lower* ρ_i' 는 §1 의 '3 m 근접' 규모에서나 성립하는데, sub-10 μs → 3 m 는 유도되지 않는다 (빛은 10 μs 에 ≈3.0 km · 우리 산수). 평면 격자의 라디에이터 방향도 없다 (평면 밖을 보면 가림 ≈0). Suncatcher 논문 자신은 위성 간 IR 가림을 비케플러 편대의 주의사항으로만 적었다 (`papers/arcas2025_suncatcher.md` §우주 임무 관점 · 그 논문 p.5).
- ⑦ **반복 평균이 최고를 가린다**: 모든 평균이 T_soft (figure-read ≈358.2 K) 아래인데 `Fig. 3` 은 평균 342.7 K 인 가장 차가운 줄도 이상 시간보다 ≈5 % 느리다 — 순간 온도가 문턱에 닿는다는 뜻이다 (우리 해석). 그렇다면 V29 의 네 온도 (반복 평균) 는 순간 최고보다 낮다.
- ⑧ **용어가 그림보다 세다**: 354.4 K 의 *'thermal saturation'* 은 문턱 ≈3.8 K 아래 평균이다 · *'periphery 344.5 K'* · *'edge 351.9 K'* 는 모서리 4 개뿐 (가장자리 16 개는 350.1–350.6 · 353.4–353.5 K) · *'effectively eliminating spatial heat traps'* 는 Monolithic 에서 상류–하류 5.6 K 가 남은 채다.
- ⑨ **매개변수가 하나도 없다**: T_soft · T_hard · S_min · P_idle · P_max · γ · C_i · η · ρ_i · α · T_amb · 냉각수 온도 · B_global · 시간 걸음 · 모의 길이 · MFU 정의 · 'tick' 의 실제 시간 · 노드 전력 (§3e). 재현은 코드 저장소 (각주 1) 에 기대야 한다 — 이 digest 는 저장소를 안 봤다. α 민감도 · 다중 시드 · 오차 막대도 없다.
- ⑩ **DP 를 TP 대리로 쓴 것**: TP 는 층마다 동기하고 DP 는 걸음마다 동기한다 — 낙오 동역학의 시간 규모가 다르다. 역설의 동기 (TP 지연) 와 모의된 작업 (DP) 이 다르다는 것을 저자도 인정하고 *'structurally isomorphic'* 으로 넘긴다.
- ⑪ **강한 운영 문장에 근거가 없다**: 동적 배치 오버헤드 *'near-zero'* · 안전망이 *'completely prevents catastrophic threshold violations'* · *'absolute physical backstop'* — 측정 · 모의 결과 0.
- ⑫ **식의 성격 규정이 갈린다**: p.3 은 식을 *'highly transient'* · *'high-frequency thermal transients'* 묶음에 넣고, p.5 는 *'slow-moving thermal dynamics like orbital eclipses'* 라 부른다. 어느 쪽이든 정량 근거 (식 주기 · 열 시정수) 가 없다.
- ⑬ **규모 수사**: *'stalls the entire gigawatt-scale cluster'* · MW–GW 구조 — 모의는 64 · 36 노드이고 전력 (W) 이 하나도 없다.
- ⑭ **판 · 심사 상태**: arXiv v2 · position paper · 바닥글은 ACM SIGENERGY EIR 6(2) 이지만 DOI 없음 — 게재 · 심사 여부 PDF 로 미확인.

---

## 11. 인용 가능 문장 (영문 초안 · 랩 표기 *arXiv*:2606.26150 (2026) — v2 를 봤다는 것은 본문이나 각주에 적는다)

- "A position paper on orbital data centers defines a 'Proximity-Thermal Paradox'—the physical density required for low-latency synchronous AI training induces thermal crosstalk between compute nodes—and evaluates thermal-aware workload balancing in a time-averaged, steady-state deep-space abstraction that explicitly excludes orbital eclipse cycles, direct solar flux, Earth infrared emission, and albedo."
- "In that proof-of-concept simulation, proportional thermal-aware batching lowered the hottest node's time-averaged chip temperature from 354.4 to 353.3 K (monolithic, 64 nodes) and from 357.2 to 353.9 K (swarm, 36 nodes), while the coolest swarm nodes warmed from 344.5 to 351.9 K."
- "The paper does not address energy storage, batteries, or eclipse operation; its temperatures are simulated compute-chip temperatures, not battery or external environment temperatures."
- ⛔ **쓰지 말 문장**: "Chen et al. studied eclipse cold-soak of orbital data-center batteries." · "Orbital AI hardware operates at 80–84 °C." (모의 · 반복 평균 · 칩) · "Thermal-aware scheduling extends hardware lifetime by 6 %." (재현 안 됨 · 가장 뜨거운 노드만) · "TLB perfectly equalizes computation time." (`Fig. 3` 과 어긋남) · "The Proximity-Thermal Paradox in Orbital AI Constellations (Chen et al., 2026)" (원문에 없는 제목).

---

## 12. 주의 / 한계 (인용 규율)

- 문헌 수치는 소환값이다 — 우리 db 절대값과 섞지 않는다 (애초에 같은 양이 없다).
- 네 온도 (354.4 · 353.3 · 357.2 · 353.9 K) 는 **모의 · 반복 평균 · 연산 칩 실리콘** 온도다 — 시험 조건 · 배터리 · 외부 환경 온도가 아니다.
- 'battery 0 회' 는 **'arXiv v2 7 쪽 안에 없다'** 까지만이다. 저자 · 코드 저장소 · 후속판의 내용은 이 digest 범위 밖이다.
- **기획 수치** (시나리오 A 의 식 10–25 분 · 방열판 면적 · 팩 질량 등) 는 기획의 1 차 모델 값이다 — 이 논문 값이 아니고, 여기서 이 논문 값과 곱하지 않았다.
- `figure-read ≈` 값 (막대 높이 · T_soft 점선) 은 그림 판독이다 — 본문 명시값처럼 인용하지 않는다. `Fig. 2` 칸 숫자는 그림에 인쇄된 값이라 0.1 K 까지 정확하지만 본문 값은 아니다.
- '우리 산수' (평균 · 최고−최저 · MTTF 재현 · 시야 인자 어림) 는 우리 계산이다 — 원문 값으로 적지 않는다. 시야 인자 어림은 라디에이터 크기 가정 (등가 반경 5 m) 에 달려 있다.
- 이 세션에서 arXiv 온라인 이력 (v1 날짜 · v1 제목 · journal-ref) 과 코드 저장소는 확인하지 않았다 — 판 정보는 PDF 옆띠 · 메타데이터 · 바닥글만 근거다.

---

## 13. 기법 용어 미니사전

| 용어 | 뜻 (이 논문에서) |
|---|---|
| **ODC (Orbital Data Center)** | 궤도에 올린 데이터센터 — 여기선 AI 학습용 위성 군집 · 구조물 |
| **Proximity-Thermal Paradox** | 저지연 동기를 위해 노드를 붙일수록 노드끼리 열이 간섭해 성능 · 수명이 떨어진다는 저자들의 문제 정의 |
| **Thermal-Fluid Crosstalk** | 공유 냉각수 관에서 상류 노드가 데운 냉각수 때문에 하류 노드가 덜 식는 것 (식 (2)–(3)) |
| **Thermal-Radiative Crosstalk** | 밀집 편대에서 이웃이 우주 쪽 시야를 가리고 서로 데워 중심 노드가 덜 식는 것 (식 (4) + ρ_i) |
| **유효 시야 인자 ρ_i (Effective View Factor)** | 노드가 심우주로 복사할 수 있는 몫 (0–1) — 가장자리 높음 · 중심 낮음 |
| **Thermal-Aware Heterogeneity Thesis** | 냉각 차이를 없앨 대상이 아니라 스케줄링할 자원으로 보자는 명제 |
| **TLB (Thermal-Load Balancing)** | 열 여유 점수 w_i 에 비례해 일을 나누는 저자의 틀 (식 (7)–(9)) |
| **MFU (Model FLOPs Utilization)** | 하드웨어 최대 연산 대비 실제 모델 연산 비율 — 원문에 식 정의 없음 |
| **straggler (낙오자)** | 장벽 동기에서 가장 늦게 끝나 모두를 기다리게 하는 노드 |
| **All-Reduce · 장벽 동기** | 모든 노드의 기울기를 모아 합치는 집단 통신 — 모두 끝나야 다음 걸음 |
| **데이터 병렬 (DP) · 텐서 병렬 (TP)** | DP = 모델 복제 + 배치 분할 (걸음마다 동기) · TP = 한 층의 텐서를 쪼개 여러 칩에 (층마다 동기 · 지연에 민감) |
| **micro-batch** | 한 노드가 한 걸음에 처리하는 배치 몫 (b_i) |
| **PyTorch DDP · Megatron-LM · torch.compile** | 분산 학습 틀 · 대형 언어모델 병렬 학습 틀 · 그래프 컴파일러 (동적 모양) |
| **BMC (baseboard management controller)** | 서버 보드의 관리 제어기 — 온도 등 원격측정 |
| **T_soft · T_hard** | 스로틀링 시작 문턱 · 최소 속도 고정 문턱 (값 없음 · T_soft figure-read ≈358 K) |
| **열 스로틀링** | 칩이 뜨거워지면 속도를 낮춰 발열을 줄이는 보호 동작 |
| **아레니우스 MTTF** | 평균 고장 시간 ∝ exp(E_a / k_B T) — 온도 체류에 따른 열화 속도 모델 (반도체 신뢰성) |
| **E_a (겉보기 활성화 에너지, 신뢰성)** | 고장 기구의 온도 민감도 (여기 0.685 eV) — 이온 수송 Ea 와 다른 양 |
| **Coffin–Manson** | 열 사이클 피로 수명 ∝ (ΔT)^−n 꼴 모델 — 이 논문이 **안 쓴** 사이클 모델 (대비용) |
| **embodied carbon (내재 탄소)** | 제조 · 발사에 이미 들어간 탄소 — 오래 쓸수록 사용 시간당 몫이 준다 |
| **space e-waste** | 고장 · 퇴역한 궤도 하드웨어 (저자 표현) |
| **FSO (Free-Space Optical)** | 자유공간 광통신 — 위성 간 고대역 링크 |
| **OCS (Optical Circuit Switch)** | 광 회선 교환기 — 지상 AI 클러스터의 동적 망 재구성 |
| **Stefan–Boltzmann** | 복사 방열 ∝ T⁴ − T_amb⁴ |
| **집중 열용량 모델 (lumped)** | 노드 하나를 온도 하나 · 열용량 C_i 로 보는 단순 열 모델 |
| **tick** | 모의기의 단위 없는 시간 |
