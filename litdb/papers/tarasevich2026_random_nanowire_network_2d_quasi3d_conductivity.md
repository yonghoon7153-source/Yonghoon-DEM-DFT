<!-- digest 2026-12-01 · Claude API (litdb-curator 절차) · 배치 rint_junction_20261201 #4
     크롭 5 장 (그림 5 · 표 0). 실행기 도구 (`tools/litdb/extract_figures.py`) 로 잘랐고 손 크롭은 없다.
     첨부로 본 그림: fig_1 (`Fig. 1`) · fig_2 (`Fig. 2`) · fig_3 (`Fig. 3a`–`c`) · fig_4 (`Fig. 4`) · fig_5 (`Fig. 5`) — 5 장 전부.
     안 본 그림: 없음. 본문 그림은 5 개뿐이고 표 0 · SI 없음이다.
     판독값은 모두 크롭에서 읽었다. 쪽 그림 (document 블록) 은 글 층에서 빠진 기호 (≫ · ≪ · ⩽ · μ) 와 참고문헌 숫자 확인에만 썼다.
     쪽 표기: PDF 1 = IOP 다운로드 표지 (인쇄 쪽 없음) · PDF 2–6 = 인쇄 51001-p1–p5.
       → 이 digest 의 'p.N' 은 인쇄 51001-pN (= PDF N+1) 이다. 크롭 목록의 'p3' 등은 PDF 쪽이다.
     우리 값은 [D] 기준선에서 계 간 상대 비교로만 쓴다. Rint ② 원장 값은 이 실행에 오지 않아 싣지 않는다. -->

# Electrical conductivity of a random nanowire network: Comparison of two-dimensional and quasi-three-dimensional models — Tarasevich & Eserkepov (*EPL* **2026**, 153, 51001)

> slug `tarasevich2026_random_nanowire_network_2d_quasi3d_conductivity` · DOI `10.1209/0295-5075/ae4d83` · type `theory (평균장 해석식) + 시뮬레이션 (2D 무작위 선분 망 · '기억' 모형) · Q3D 자료는 ref [12] 에서 빌림 · 실험 0 · 원자 단위 계산 0` · PDF `litdb/inbox/rint_junction_20261201/4. Electrical conductivity of a random nanowire network Comparison of two-dimensional and quasi-three-dimensional models.pdf` (6 쪽 = 다운로드 표지 1 + 본문 51001-p1–p5 · SI 없음) · digested `2026-12-01` · status ✅ · 🔧 **방법 원전** (재료 물성값 0)
> elements: —  (화학 원소를 다루지 않는다. 대상은 일반 '금속 나노선 (NW)' 과 '탄소 나노튜브 (CNT)' 를 0 폭 선분 · 원기둥으로 본 모형이고, 재료 · 원소 특정은 원문에 없다)
> methods: —  (목록 기법 해당 없음. 평균장 (MFA) 해석식 [ref 8 의 식] · 2D 무작위 선분 망 몬테카를로 ('memory' 모형) · 망 전도도 시뮬레이션 (풀이 방식은 원문에 없음))
> 작성: Claude API (모델 claude-opus-5-5 · 추론 xhigh) · 2026-12-01 · 메인 세션 대조 2026-12-01 (독립 조수가 원문 PDF 와 대조 · 뜻이 바뀌는 오류 0 · 고친 곳 없음)

> **저자**: Yuri Yu. Tarasevich\* · Andrei V. Eserkepov — Laboratory of Mathematical Modeling, Astrakhan Tatishchev State University, Astrakhan, Russia [인쇄 p.1]. 교신 = Y. Yu. Tarasevich (tarasevich@asu-edu.ru · p.1 각주). 실행 목록의 '저자 [미확인]' 은 원문 p.1 로 확인했다.
> 접수 2026-02-03 · 최종 수락 2026-03-04 · 온라인 2026-03-18 · March 2026 호 [인쇄 p.1]. Copyright © 2026 EPLA. 원문 저작권 표기는 "All rights, including for text and data mining, AI training, and similar technologies, are reserved." (p.1) 이다 — 랩 내부 정리용으로만 쓴다.
> 자금 표기: 원문에 없음. 데이터: "All data that support the findings of this study are included within the article (and any supplementary files)." (p.5). 감사: "YuYuT thanks Avik Chatterjee for pointing out ref. [14] and Irina Vodolazskaya for careful reading of the manuscript and discussions." (p.5).
> Jeff Sakamoto 는 저자가 아니다 (참고문헌에도 없다).
>
> **계보**: 이 편은 같은 저자군의 선행 [8] 의 MFA 식 (2) 에 Q3D 접촉 수를 넣어 본 5 쪽짜리 Letter 다. 식 유도 · MFA 과대 추정의 이유 · '교차 정렬 → 전도도 감소' 결론은 모두 [8] 에 있고 이 편에는 없다.
> · [8] Tarasevich Y. Y., Eserkepov A. V. and Vodolazskaya I. V., *Nanotechnology*, 37 (2026) 045202
> · [9] 같은 3 인, *Phys. Rev. E*, 105 (2022) 044129 — 식 (10) 의 'cf.'
> 🎤 관련 발표: 확인 못 함. 이 실행은 `litdb/talks/*` 를 못 본다 — 메인 세션이 인입 대기열을 grep 한다.

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

읽는 축: **Rint ② 탄소 섬유 접합 저항**. 대상은 황화물 전고체 복합 양극 (VGCF + SDCP + PTFE) 의 복셀 유한체적 전도도에 넣는 접합 저항 R_j 이고, '긴 접촉 = 길이 비례 접합' 을 쓴다.
이 논문은 **2D 면 위의 무작위 NW · CNT 망** 을 다룬다. 3D 부피 복합체 · 황화물 · VGCF 는 원문에 없다.

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| ① 접합 · 접촉 저항 모델 (식) | **모든 교차점에 같은 상수 저항 R_j 를 둔 점 접합 모형**이다. 원문 정의: "Rj is the resistance of each junction (intersection) between any conductors" · R_w = "the electrical resistance of a conductor" (한 가닥 전체).<br>무차원 비 **Δ = R_w/R_j** (3).<br>망 유효 전도도는 MFA 식 (2) + (4)–(8) 로 준다. 식 자체는 ref [8] 결과로 인용만 하고 유도는 없다.<br>μ = 2 + Δ/(⟨N_j⟩+1) 의 Δ/(⟨N_j⟩+1) 는 '접점 사이 도체 토막 저항 R_w/(⟨N_j⟩+1) ÷ R_j' 로 읽힌다. 이것은 우리 해석이고 원문은 이렇게 풀어 쓰지 않는다. | 식 (2)–(8) [인쇄 p.1–2] · 유도 [미확인 — ref 8 에 있다고만 함] |
| ② 매개변수 값과 출처 | **차원 없는 Δ 만 있다**: `Fig. 3a` Δ ≫ 1 · `Fig. 3b` Δ = 1 · `Fig. 3c` Δ ≪ 1 · `Fig. 5` Δ = 10⁻⁶.<br>R_j · R_w 의 Ω 값과 그 값의 측정 · 문헌 출처는 **원문에 없음**. | Δ 값 [인쇄 Fig. 3 패널 글자 · Fig. 5 캡션 p.4] · Ω 값 [미확인] |
| ③ 크기 (값 · 단위 · 조건) | 전도도는 모두 **σ×(R_w+R_j)** 꼴의 정규화 값이다. σ 의 단위 (S · S/□ 등) 는 원문에 없다.<br>기하 값은 두 곳뿐이다:<br>· Q3D 자료 (ref 12): l = 6 ± 3 μm · d = 20 nm · 종횡비 300<br>· 기억 모형 시뮬: L = 32 · l = 1 (단위 없음) · 10 realizations<br>온도 · 압력 · 재료 · 실측 전도도는 **원문에 없음**. | [인쇄 p.2 · Fig. 4 · Fig. 5 캡션 p.4] · 단위 [미확인] |
| ④ 접촉 길이 의존 (긴 접촉 · 선 접촉) | **원문에 없음.** 접점은 0 폭 선분의 '교차' (점) 뿐이고, R_j 는 접촉 길이 · 각도 · 압력과 무관한 상수다.<br>가까운 언급 세 가지:<br>· (i) 식 (2) 는 "a layer of finite but small thickness" 에서도 유효하다고 주장한다 (증명 없음)<br>· (ii) 방향 인자 ⟨cos²α⟩ (4) — 전도도에 들어가는 것은 도체 방향 분포뿐이다<br>· (iii) 직교 2 층 교차 정렬 망에서는 "the differences between the 2D and Q3D models vanish" — 계산 · 그림 없이 주장만 한다<br>'평행 겹침 = 길이 비례 접합' 을 뒷받침하는 근거는 이 편에 0 이다. | [인쇄 p.2 · p.5] |
| ⑤ 망 규모 전도도 스케일링 | **이 편의 핵심이다.**<br>· 2D (0 폭) 에서는 ⟨N_j⟩ = 2nl²/π (8) 로 접촉 수가 밀도에 비례한다.<br>· Δ ≫ 1 (도체 저항 지배): σ(R_w+R_j) = nl²/2 (9) → **n 에 선형**<br>· Δ ≪ 1 (접합 지배): σ(R_w+R_j) = n²l⁴/(12π) (10) → **n 에 이차**<br>· 접촉 수가 포화하면 (Q3D · 실제 망) Δ ≪ 1 에서 σ(R_w+R_j) = (nl²/12)·(⟨N_j⟩²−⟨N_j⟩)/(⟨N_j⟩+1)·⟨cos²α⟩ (11), 균일 방향이면 (nl²/24)·(…) (12) → **이차가 선형으로 바뀐다**.<br>· 2D 와 Q3D 의 전도도 차이는 Δ ≪ 1 에서 가장 크고 "reach two orders of magnitude" 라고 쓴다. 다만 `Fig. 3c` 의 Q3D 점이 식 (12) 와 맞지 않는다 (§14 ①). | 식 (8)–(12) [인쇄 p.2–3] · 차이 [인쇄 p.3] · `Fig. 3` [판독] |
| ⑥ 섬유 (도체) 당 접촉 수 — 복셀 모형 검증 지표 | · Q3D (종횡비 300, ref 12): ⟨N_j⟩ ≈ 1.43 · 2.03 · 3.03 · 3.43 · 3.68 (nl² = 4 · 7.2 · 20 · 40 · 80) → **≈3.7 로 포화**<br>· 분포 폭은 "0 to 9 with a distribution maximum of approximately 3"<br>· 3D 무작위 막대 패킹 (종횡비 > 15): ⟨N_j⟩/2 = 5.4 ± 0.5 (refs 14–16), 압밀이 없으면 ⟨N_j⟩/2 = 4.2 ± 0.2 (ref 17) → ⟨N_j⟩ = 10.8 ± 1.0 · 8.4 ± 0.4<br>· 결론 문구: "several (up to 10) contacts per nanowire" | `Fig. 2` [판독 ±0.05] · p.3–4 [인쇄] · ⟨N_j⟩ 환산 [카드 산술 ×2] |
| ⑦ MFA 의 정확도 (해석식 vs 망 시뮬) | 기억 모형 · Δ = 10⁻⁶ 에서 **MFA 가 시뮬보다 크다.** 끝점 (nl² ≈ 76–78) 의 시뮬/MFA 는 Nm = 3000 · 6000 · 12000 순서로 ≈ 0.41 · 0.77 · 0.87 이다. 접촉 수가 적을수록 과대 추정이 크다. 이유는 "explained in ref. [8]" 이라고만 하고 이 편에는 없다. | `Fig. 5` [판독 · 카드 산술] · p.4 [인쇄] |
| ⑧ 압축 · 접착 · 강성의 영향 | 정성 서술뿐이다. 접촉 수는 "the nature of interaction between conductor, the presence of a compressing (densifying) force" 에 달렸다. 접착을 빼고 중력만 두면 새 도체당 4 접점 ("leading to 4 contacts per newly added conductor") 을 예상한다. 2D = 무한히 부드러운 도체, Q3D = 무한히 단단한 도체의 극한이고 실제 망은 그 사이에 있다.<br>정량 (압력 · 탄성률 값) 은 원문에 없음. | [인쇄 p.3–4] · 정량 [미확인] |

---

## 1. 한 줄 요약

널리 쓰는 2D (0 폭 선분) 무작위 망 모형은 도체당 접촉 수를 ⟨N_j⟩ = 2nl²/π 로 밀도에 비례해 늘린다. 실제처럼 폭이 있는 단단한 막대 (Q3D) 에서는 접촉 수가 ≈3.7 (종횡비 300) 에서 포화한다.
그래서 접합 저항이 지배할 때 (Δ = R_w/R_j ≪ 1) MFA 전도도는 2D 에서 n² 으로, 포화 망에서는 n 으로 커진다. 2D 는 전도도를 크게 (원문: 최대 두 자릿수) 과대 추정한다.
저자들은 접촉 수 포화를 흉내 내는 2D '기억' 모형 (색인 차 j − i ⩽ Nm 일 때만 접합) 을 제안했다.
**Rint ② 에 주는 것** = '점 접합 · 상수 R_j' 모형에서 섬유당 접촉 수가 전도도 스케일링을 정한다는 틀이다. **주지 않는 것** = R_j 의 Ω 값 · 접촉 길이 의존 · 3D 부피 식이다.

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| Yuri Yu. Tarasevich · Andrei V. Eserkepov | *EPL* 153 (2026) 51001 (Letter · 5 pp) | 10.1209/0295-5075/ae4d83 | 없음 — 일반 금속 NW · CNT 를 0 폭 선분 / 유한 폭 원기둥으로 모형화 | 해석 이론 (MFA) + 2D 몬테카를로 시뮬 · Q3D 자료는 문헌 [12] 차용 |

- **동기 (p.1)**: 망의 거시 물성 (전도도) 이 구성 도체의 물성에 어떻게 의존하는지는 실험으로 얻기 어렵다. "it is very difficult, if at all possible, to experimentally obtain dependences of macroscopic physical properties of the system on the properties of its constituent elements" (p.1). 그래서 이론 (차원 해석 [1]) 과 시뮬 [2,3] 을 쓴다.
- **표준 가정 (p.1)**: NW · CNT 의 종횡비가 "on the order of several hundreds (see, e.g., refs. [4,5])" 이므로 0 폭 1D 도체 → 2D 망으로 흔히 근사한다.
- **질문**: 이 2D 근사가 접촉 수를 얼마나 과대 추정하고, 그것이 MFA 전도도에 얼마나 번지나? 그 결함을 2D 틀 안에서 고칠 간단한 방법이 있나?
- **답**:
  - 접촉 수: 2D 는 선형 증가, Q3D 는 포화한다 (`Fig. 2`).
  - 전도도 차이: Δ 가 작을수록 커진다 (`Fig. 3`).
  - 포화 극한식: (11)–(12) 를 얻었다.
  - 2D '기억' 모형: 포화를 재현한다 (`Fig. 4`). MFA 는 시뮬보다 크다 (`Fig. 5`).

## 3. 핵심 수치 총정리 ★

### 3a. 모형 식 (전부 인쇄 · 위치)

| 식 | 내용 | 위치 |
|---|---|---|
| (1) | n = N/L² — 수 밀도 (단위 면적당 도체 수). N 개 동일 0 폭 도체 (길이 l) 를 L × L (L > l) 정사각 영역에 주기 경계로 놓는다 | p.1 |
| (2) | σ(R_w + R_j) = nl² · (1+Δ)/Δ · ⟨cos²α⟩ · [1 − (2/Δ) · (λ₁ − 1)(λ₁^(⟨N_j⟩+1) − 1) / (λ₁(λ₁^⟨N_j⟩ + 1))] — MFA 유효 전도도 (ref [8] 결과) | p.1 |
| (3) | Δ = R_w/R_j | p.1 |
| (4) | ⟨cos²α⟩ = ∫_{−π/2}^{π/2} f_α(α) cos²α dα — 방향 분포 인자 | p.2 |
| (5) | λ₁ = (μ + √(μ² − 4))/2 | p.2 |
| (6) | μ = 2 + Δ/(⟨N_j⟩ + 1) | p.2 |
| (7) | 균일 방향: ⟨cos²α⟩ = 1/2 | p.2 |
| (8) | 균일 방향 2D: ⟨N_j⟩ = 2nl²/π | p.2 |
| (9) | 큰 밀도 · Δ ≫ 1: σ(R_w + R_j) = nl²/2 | p.2 |
| (10) | Δ ≪ 1: σ(R_w + R_j) = n²l⁴/(12π) — "(cf. ref. [9])" | p.2 |
| (11) | Δ ≪ 1 (Δ → 0 극한): σ(R_w + R_j) = (nl²/12) · (⟨N_j⟩² − ⟨N_j⟩)/(⟨N_j⟩ + 1) · ⟨cos²α⟩ | p.3 |
| (12) | (11) + 균일 방향: σ(R_w + R_j) = (nl²/24) · (⟨N_j⟩² − ⟨N_j⟩)/(⟨N_j⟩ + 1) | p.3 |
| (13) | 기억 모형 · Nm ≪ N: ⟨N_j⟩_satur. = 4l²Nm/(πL²) | p.4 |

기호 확인: (8) · (10) · (13) 의 π · 지수, '⩽' · '≪' · '≫' 는 글 층에서 깨져 쪽 그림 (PDF 3–5) 으로 확인했다.

**카드 산술로 확인한 식 사이 관계** (원문에 이 유도는 없다):
- (12) 에 (8) ⟨N_j⟩ = 2nl²/π 를 넣고 ⟨N_j⟩ ≫ 1 로 보내면 (nl²/24)·⟨N_j⟩ = n²l⁴/(12π) → (10) 과 일치한다.
  - nl² = 80 에서 (12) = 163.2, (10) = 169.8 — 근사차 ≈4 %.
- (2) 의 Δ → ∞ 극한 [카드 산술]: σ(R_w+R_j) → nl²⟨cos²α⟩ · (⟨N_j⟩ − 1)/(⟨N_j⟩ + 1).
  - 큰 ⟨N_j⟩ 에서 (9) 가 된다.
  - 유한 ⟨N_j⟩ (Q3D) 에서도 n 에 선형이다.
  - 이 극한식은 `Fig. 3a` 10 점을 모두 재현한다 (§5.4).
- (13) 은 '두 무작위 선분 (길이 l · 균일 방향 · 면적 L²) 이 교차할 확률 2l²/(πL²)' 에 앞뒤 Nm 개씩 2Nm 짝을 곱한 값과 같다 [카드 산술: 2Nm · 2l²/(πL²) = 4l²Nm/(πL²)]. 이 확률은 (8) 을 짝당으로 나눈 것과 같다.

### 3b. 도체당 접촉 수 ⟨N_j⟩

| 항목 | nl² = 4 | 7.2 | 20 | 40 | 80 | 표지 · 위치 |
|---|---|---|---|---|---|---|
| 2D (식 8) | 2.55 | 4.58 | 12.73 | 25.46 | 50.93 | [카드 산술 2nl²/π] |
| Q3D (ref 12 · `Fig. 2` 파란 점) | 1.43 | 2.03 | 3.03 | 3.43 | 3.68 | [판독 `Fig. 2` · y 눈금 2 단위 간 보간 · ±0.05] |
| Q3D — `Fig. 1` 분포의 평균 | 1.42 | 2.00 | 3.04 | 3.40 | 3.68 | [카드 산술 Σ N·f / Σ f · f 는 판독 ±0.005] |
| `Fig. 1` 최빈 N_j | 1 (f ≈ 0.40) | 2 (0.35) | 2 · 3 (0.27 · 0.27) | 3 (0.26) | 3 (0.26) | [판독 `Fig. 1`] |
| 2D / Q3D | 1.8 | 2.3 | 4.2 | 7.4 | **13.8** | [카드 산술] |

- `Fig. 1` 의 각 분포 합은 0.99–1.00 [카드 산술] 이다. 분포 평균은 `Fig. 2` 의 Q3D 점과 ±0.03 안에서 맞는다. 두 그림은 서로 정합이다.
- 2D 직선이 Q3D 포화값 3.7 을 넘는 밀도: nl² = 3.7π/2 ≈ 5.8 [카드 산술]. 그 위에서는 2D 가 모두 과다 계수다.
- 원문 서술: "the number of contacts can vary from 0 to 9 with a distribution maximum of approximately 3" (p.4) [인쇄].
- Q3D 자료의 기하: "rigid cylindrical conductors with length l = 6 ± 3 μm and diameter d = 20 nm [12]. Thus, the aspect ratio was 300." (p.2) [인쇄].
  - 6 μm / 20 nm = 300 [카드 산술 ✓].
  - 길이 ±3 μm 를 반영하면 종횡비는 150–450 [카드 산술].
- 3D 무작위 막대 패킹 (문헌 소환값):
  - ⟨N_j⟩/2 = 5.4 ± 0.5 (종횡비 > 15, refs 14–16) → ⟨N_j⟩ = 10.8 ± 1.0 [인쇄 p.3 → 카드 산술]
  - 압밀이 없으면 ⟨N_j⟩/2 = 4.2 ± 0.2 (ref 17) → ⟨N_j⟩ = 8.4 ± 0.4
  - 원문: Q3D 는 이와 "quite consistent" 하지만 "even smaller" 라고 쓴다.

### 3c. MFA 전도도 σ×(R_w+R_j) — `Fig. 3` (균일 방향 · Q3D ⟨N_j⟩ 는 ref 12)

| 패널 · 계열 | nl² = 4 | 7.2 | 20 | 40 | 80 | 비고 |
|---|---|---|---|---|---|---|
| `Fig. 3a` Δ ≫ 1 · 2D | ≈0.9 | ≈2.3 | ≈8.5 | ≈18.5 | **≈38.5** | [판독 · y 10 단위 간 보간 ±0.3] |
| 〃 · 극한식 nl²/2·(N−1)/(N+1) | 0.87 | 2.31 | 8.54 | 18.49 | 38.46 | [카드 산술 · N = 식 8] |
| `Fig. 3a` Δ ≫ 1 · Q3D | ≈0.4 | ≈1.2 | ≈5.0 | ≈11.0 | **≈23.0** | [판독 ±0.3] |
| 〃 · 극한식 | 0.35 | 1.22 | 5.04 | 10.97 | 22.98 | [카드 산술 · N = `Fig. 2` 판독] |
| `Fig. 3b` Δ = 1 · 2D | ≈0.4 | ≈1.2 | ≈8.3 | ≈23.1 | **≈56.3** | [판독 ±0.5] |
| 〃 · 식 (2) | — | — | 8.34 | 23.08 | 56.24 | [카드 산술] |
| `Fig. 3b` Δ = 1 · Q3D | ≈0.1 | ≈0.4 | ≈2.0 | ≈4.9 | **≈10.7** | [판독 ±0.3] |
| 〃 · 식 (2) | — | 0.35 | 2.03 | 4.87 | 10.80 | [카드 산술] |
| `Fig. 3c` Δ ≪ 1 · 2D | ≈0.2 | ≈0.9 | ≈9 | ≈39 | **≈162** | [판독 · y 20 단위 간 보간 ±1.5] |
| 〃 · 식 (12) | 0.19 | 0.88 | 9.07 | 39.24 | 163.2 | [카드 산술] |
| `Fig. 3c` Δ ≪ 1 · Q3D | ≈0 | ≈0 | ≈0 | ≈0 | **≈0 (≲1.5)** | [판독 — 0 기준선 위 · 눈금 20 단위라 ±1.5] |
| 〃 · 식 (12) | 0.04 | 0.21 | 1.27 | 3.13 | **7.09** | [카드 산술] → §14 ① 원문 내부 불일치 |

- nl² = 80 에서 2D/Q3D 비 [카드 산술]:
  - Δ ≫ 1: 38.5/23.0 = **1.67**
  - Δ = 1: 56.3/10.7 = **5.3**
  - Δ ≪ 1: 그림 값으로 162/≲1.5 ≳ **100** (≈ 두 자릿수), 식 (12) 값으로 163.2/7.09 = **23** (≈1.4 자릿수)
- 원문: "for the values of the number density presented in the figure reach two orders of magnitude" (p.3). 이 '두 자릿수' 는 `Fig. 3c` 의 Q3D 점에 기대고, 그 점이 식 (12) 와 맞지 않는다.
- 기울기 (nl² 40 → 80) [카드 산술 · 판독값에서]:
  - `Fig. 3a`: 2D 0.50 (= 식 9 의 1/2) · Q3D 0.30
  - `Fig. 3b`: 2D 0.83 · Q3D 0.145

### 3d. 2D '기억' 모형 — 조건 · `Fig. 4` · `Fig. 5`

| 항목 | 값 | 표지 · 위치 |
|---|---|---|
| 영역 · 선분 길이 | L = 32 · l = 1 (단위 없음) · 주기 경계 | [인쇄 `Fig. 4` · `Fig. 5` 캡션 · p.4 본문] |
| 선분 개수 ↔ 밀도 | N = nl² · L²/l² = 1024 · nl² → nl² ≈ 77.7 에서 N ≈ 7.96 × 10⁴ | [카드 산술] |
| 방향 | 균일 ("equally probable") | [인쇄 p.4] |
| 기억 깊이 | Nm = 3000 · 6000 · 12000. 조건은 "j − i ⩽ Nm", "1 ⩽ Nm < N" | [인쇄 `Fig. 4` 범례 · p.4] |
| 표본 | 10 independent realizations · "Standard error of the mean is of order of the marker size" | [인쇄 캡션] |
| Δ (`Fig. 5` 시뮬) | 10⁻⁶ | [인쇄 `Fig. 5` 캡션] |
| 포화값 (13) | 3.730 · 7.461 · 14.92 (Nm = 3000 · 6000 · 12000) | [카드 산술 4Nm/(π·1024)] |
| `Fig. 4` 점선 높이 | ≈3.70 · ≈7.43 · ≈14.9 | [판독 ±0.05 — (13) 과 일치] |
| `Fig. 4` 마지막 점 (nl² ≈ 76–78) | ≈3.5 · ≈7.05 · ≈13.4 → 포화값의 0.94 · 0.94 · 0.90 | [판독 ±0.05 · 카드 산술] |
| `Fig. 5` 끝점 시뮬 / MFA (nl² ≈ 76–78) | Nm = 3000: ≈2.6 / ≈6.4 · 6000: ≈12.8 / ≈16.6 · 12000: ≈31.6 / ≈36.4 | [판독 ±0.3] |
| 시뮬/MFA 비 (끝점) | 0.41 · 0.77 · 0.87 | [카드 산술] |
| `Fig. 5` MFA 점선 = 식 (12) 에 `Fig. 4` 의 시뮬 ⟨N_j⟩ 를 넣은 값 | 예: Nm = 12000 · nl² ≈ 75.5 · ⟨N_j⟩ ≈ 13.4 → 36.3 (판독 ≈36.4). 포화값 14.92 를 넣으면 41.1 이 되어 그림과 다르다 | [카드 산술 — 캡션은 '식 (12)' 라고만 씀] |
| 시뮬 풀이 방식 (키르히호프 · 전극 · 측정 방향 · 솔버) | 원문에 없음 | [미확인] |

### 3e. 문헌에서 가져온 값 (소환값 — 이 논문이 계산한 것 아님)

| 값 | 원문 | 출처 |
|---|---|---|
| NW · CNT 종횡비 "several hundreds" | p.1 | refs [4,5] |
| Q3D 접촉 수 분포 · 평균 (`Fig. 1` · `Fig. 2`) · l = 6 ± 3 μm · d = 20 nm | p.2 | ref [12] Daniels & Brown |
| 3D 막대 패킹 ⟨N_j⟩/2 = 5.4 ± 0.5 (종횡비 > 15) | p.3 | refs [14–16] |
| 압밀 없음 ⟨N_j⟩/2 = 4.2 ± 0.2 | p.3 | ref [17] |
| "2D model overestimates the number of contacts between CNTs, even if the number of CNTs is very small" | p.3 | ref [13] |
| 교차 정렬 NW 전극의 광전 성능 > 무작위 · "junction resistance is the key parameter" | p.4 | ref [18] |
| 2D 틀에서 무작위 → 교차 정렬이면 전도도 감소 | p.4 | ref [8] |

## 4. 재료 & 방법 — 같은 축을 흉내 낼 때 필요한 조건 전부 ★

### 4a. 재료
- 재료 · 제조사 · 등급 · 입자 (섬유) 크기 · 조성 (wt% · vol%): **원문에 없음** — 실험 0.
- 기하 값은 ref [12] 의 l = 6 ± 3 μm · d = 20 nm (p.2) 뿐이다.

### 4b. 2D MFA 모형 (p.1–2)
- N 개의 "identical linear zero-width conductors of length l" 를 L × L (L > l) 정사각 영역 D 에 "periodic boundary conditions" 로 놓는다 (p.1).
- 중심 (x, y) 는 "independently and identically distributed within D" 이다. 방향은 일반 분포 f_α(α) 이지만 결과는 모두 균일 방향 (⟨cos²α⟩ = 1/2) 이다.
- 저항 요소는 두 가지뿐이다: 도체 한 가닥 저항 R_w, 모든 교차점에 같은 접합 저항 R_j.
  - 접합 저항의 분포 · 각도 의존 · 접촉 길이 의존 · 압력 의존은 없다.
- 전도도는 MFA 식 (2) 로 계산한다. 유도는 ref [8] 이다.
  - "In a recent work [8], it was shown that, within the mean-field approach (MFA), the effective electrical conductivity of such a random network of conductors is" (p.1)
- 2D 의 ⟨N_j⟩ 는 식 (8) 이다.

### 4c. Q3D 자료 (p.2 · ref 12)
- 도체 = "thin but finite-diameter cylinders or spherocylinders".
- "each wire has a finite diameter and therefore occupies a certain volume in space. This volume is excluded for placing another wire. Wires are deposited sequentially, one by one; the vertical position of each new wire depends on the position of the wires already deposited." (p.2)
- 이 편은 Q3D 시뮬을 **새로 돌리지 않았다.** ref [12] 의 접촉 수 (분포 · 평균, nl² = 4 · 7.2 · 20 · 40 · 80) 를 식 (2) 의 ⟨N_j⟩ 자리에 넣었을 뿐이다.
  - "for the Q3D, it was extracted from ref. [12]" (`Fig. 3` 캡션 · p.3)
- 길이 다분산 (±3 μm) 일 때 nl² 를 어떤 l 로 정의했는지는 원문에 없다 [미확인].

### 4d. 2D '기억' 모형 (p.4)
- L × L 영역 · 주기 경계 · 길이 l 선분을 무작위 · 독립으로 놓는다. 방향은 균일이다.
- 선분에 순번 i = 1 … N 을 매긴다.
- 새 선분 j 가 선분 i 와 교차해도 **j − i ⩽ Nm 일 때만** 접촉 (link) 이 생긴다.
  - "where 1 ⩽ Nm < N plays the role of the memory depth" (p.4)
- 조건 (`Fig. 4`, `Fig. 5` 캡션): L = 32 · l = 1 · 10 realizations · `Fig. 5` 는 Δ = 10⁻⁶.
- 망 전도도 시뮬의 풀이 방식은 원문에 없다 [미확인]: 회로 방정식 · 전극 배치 · 측정 방향 · 솔버.

### 4e. 극한식 (p.3)
- "formulas (5) and (6) should be substituted into (2), after which it is necessary to find the limit (2) as Δ → 0." (p.3) → 식 (11) · (12).

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5.1 도입 — 2D 표준 모형과 MFA 식 (p.1–2)
- 출발점: "the model of one-dimensional conductors is widely used to simulate a random network of NWs or CNTs on an insulating substrate; i.e., it is assumed that conductors have zero width." (p.1)
- MFA 식 (2) 를 ref [8] 에서 가져온다. 두 극한은 큰 밀도 · Δ ≫ 1 의 nl²/2 (9) 와 Δ ≪ 1 의 n²l⁴/(12π) (10) 이다.
- 저자 주장 (증명 없음): "Although formula (2) was derived for a network in which all conductors lie strictly in one plane, it is easy to show that it remains valid even when the conductors form a layer of finite but small thickness; it is only necessary that the inclination of all conductors relative to a certain plane be small, which corresponds to real networks." (p.2)

### 5.2 Q3D 모형과 접촉 수 분포 (`Fig. 1` · p.2)
- 축과 계열 (크롭 실독):
  - x = N_j (정수 0–9 · 눈금 1)
  - y = "fraction" (0.0–0.4 · 주 눈금 0.1)
  - 계열 다섯 개 (범례 [인쇄]): nl² = 80 (파란 □) · 40 (빨간 ●) · 20 (분홍 ▲) · 7.2 (청록 ▼) · 4 (보라 ◆)
- 계열별 특징점 [판독 · 0.1 눈금 간 보간 ±0.005]:
  - nl² = 4: f(0) ≈ 0.22 · **최대 f(1) ≈ 0.40** · f(2) ≈ 0.21 · f(3) ≈ 0.09 · f(4) ≈ 0.06 · f(5) ≈ 0.02 · N_j ≥ 6 에서 0
  - nl² = 7.2: f(0) ≈ 0.12 · f(1) ≈ 0.22 · **최대 f(2) ≈ 0.35** · f(3) ≈ 0.18 · f(4) ≈ 0.08 · f(5) ≈ 0.03 · f(6) ≈ 0.016 · N_j ≥ 7 에서 0
  - nl² = 20: f(0) ≈ 0.04 · f(1) ≈ 0.08 · **f(2) ≈ 0.27 · f(3) ≈ 0.27 (평탄 최대)** · f(4) ≈ 0.17 · f(5) ≈ 0.09 · f(6) ≈ 0.06 · f(7) ≈ 0.02 · N_j ≥ 8 에서 0
  - nl² = 40: f(0) ≈ 0.01 · f(1) ≈ 0.05 · f(2) ≈ 0.23 · **최대 f(3) ≈ 0.26** · f(4) ≈ 0.23 · f(5) ≈ 0.11 · f(6) ≈ 0.07 · f(7) ≈ 0.02 · f(8) ≈ 0.01 · f(9) ≈ 0
  - nl² = 80: f(0) ≈ 0.01 · f(1) ≈ 0.02 · f(2) ≈ 0.22 · **최대 f(3) ≈ 0.26** · f(4) ≈ 0.21 · f(5) ≈ 0.14 · f(6) ≈ 0.07 · f(7) ≈ 0.04 · f(8) ≈ 0.015 · f(9) ≈ 0.006
- 관측:
  - 밀도가 4 → 20 으로 오르면 최빈값이 1 → 2–3 으로 옮겨 간다.
  - 20 → 80 사이에는 최빈값이 3 에 머물고 오른쪽 꼬리만 조금 두꺼워진다.
  - 이것이 포화의 직접 표지다. 분포 평균은 §3b 표에 있다.
- 본문과의 대조: "0 to 9 with a distribution maximum of approximately 3" (p.4) 는 nl² ≥ 20 에서만 맞는다. nl² = 4 · 7.2 의 최빈은 1 · 2 이다.

### 5.3 평균 접촉 수 2D vs Q3D (`Fig. 2` · p.2)
- 축 (크롭 실독): x = nl² (0–80 · 주 눈금 10), y = ⟨N_j⟩ (0–14 · 주 눈금 2).
- 2D 는 빨간 직선 (식 8 · 원점 통과 · 기울기 2/π ≈ 0.637 [카드 산술]) 이다.
  - 그림 상단 14–15 를 nl² ≈ 22–24 에서 벗어난다 [판독]. 식 (8) 로는 ⟨N_j⟩ = 15 에서 nl² = 23.6 [카드 산술 ✓].
- Q3D 는 파란 ● 5 점을 꺾은선으로 잇는다 [판독 ±0.05]:
  - 1.43 (nl² = 4) → 2.03 (7.2) → 3.03 (20) → 3.43 (40) → 3.68 (80)
  - 20 → 80 사이 증가는 0.65 뿐이다. 이 구간에서 2D 는 12.7 → 50.9 로 +38 늘어난다 [카드 산술].
- 원문: "While a linear increase is observed for a network of zero-width conductors, the dependence saturates for rigid conductors of finite width." (p.2)

### 5.4 MFA 전도도 2D vs Q3D (`Fig. 3a`–`c` · p.2–3)
- 축 (크롭 실독):
  - x = nl² (0–80 · 주 눈금 20)
  - y = σ×(R_w+R_j): (a) 0–40, (b) 0–60, (c) 0–160
- 범례: (a) 점선 + 빈 마커, (b) 긴 점선 + 반 채운 마커, (c) 실선 + 채운 마커. 계열은 2D (빨강 □) 와 Q3D (파랑 ○).
- 특징점 전부: §3c 표.
- `Fig. 3a` (Δ ≫ 1):
  - 2D · Q3D 모두 거의 직선이다. 끝점은 ≈38.5 · ≈23.0 [판독] 이다.
  - Δ → ∞ 극한식 nl²/2·(⟨N_j⟩−1)/(⟨N_j⟩+1) [카드 산술] 이 두 계열 10 점을 판독 오차 안에서 재현한다.
  - 따라서 Q3D 도 이 체제에서는 n 에 선형이고, 2D 대비 감소는 (N−1)/(N+1) 인자에서만 온다 (nl² = 80 에서 0.574 vs 0.961).
- `Fig. 3b` (Δ = 1):
  - 2D 는 위로 휘고 (끝점 ≈56.3), Q3D 는 거의 직선이다 (≈10.7).
  - 식 (2) 로 계산한 6 점 (2D 20 · 40 · 80, Q3D 7.2 · 20 · 40 · 80 중 일부) 이 그림과 ±0.1 안에서 맞는다 [카드 산술].
- `Fig. 3c` (Δ ≪ 1):
  - 2D 는 이차로 증가한다: ≈9 (20) → ≈39 (40) → ≈162 (80) [판독]. 식 (12) 와 ±1 안에서 맞는다.
  - Q3D 는 전 구간에서 0 기준선 위에 붙어 있다 (≲1.5 [판독]).
  - 그러나 식 (12) 에 `Fig. 2` 의 Q3D ⟨N_j⟩ 를 넣으면 nl² = 40 · 80 에서 3.13 · 7.09 [카드 산술] 가 나온다. 이 불일치는 §14 ① 에 정리했다.
- 원문 해석: "In the case where contact resistances dominate over conductor resistance, the differences … are most significant and … reach two orders of magnitude. These differences decrease significantly with increasing parameter Δ." (p.3)
  - Δ 가 커질수록 차이가 줄어드는 경향 (비 23–100 → 5.3 → 1.67) 은 그림 · 산술 모두 지지한다.

### 5.5 유연성 · 3D 막대 패킹 문헌 (p.3)
- 두 모형은 극한이다: "both models are only limiting cases of infinitely soft conductors (2D model) and infinitely rigid conductors (Q3D model)". 실제는 그 사이다 (p.3).
- 더 사실적인 모형:
  - ref [10] = 부드러운 껍질 구 원기둥 + 다분절 (물결)
  - ref [13] = 접촉 시 휘는 원기둥
- ref [13] 의 지적 요지 (p.3): 2D 는 망이 과연결되어 percolation 경로가 많다. 연결이 막 저항의 주 기여이므로 2D 는 실제 전기 거동을 못 담는다.
- 3D 막대 패킹 문헌값 5.4 ± 0.5 · 4.2 ± 0.2 (§3e) 를 근거로 "the number of contacts quickly saturates with increasing nanowire concentration and equals several (up to 10) contacts per nanowire" 라고 결론한다 (p.3).

### 5.6 포화 접촉 수의 극한식 (11)–(12) (p.3)
- 접촉 수가 상수로 포화했다고 두고 (2) 를 Δ → 0 으로 보내 (11)–(12) 를 얻는다.
- "Thus, instead of the quadratic dependence of electrical conductivity on the nanowire concentration (9), which is given by the 2D approximation, we have a linear dependence." (p.3)
  - 여기서 이차 의존은 식 (10) 이다. 식 번호 문제는 §14 ② 에 적었다.
- 기울기 인자 g(N) = (N² − N)/(24(N + 1)) [카드 산술]:
  - N = 3.73 → 0.090
  - N = 7.46 → 0.237
  - N = 14.92 → 0.544
  - N 이 크면 ≈ N/24 로, 접촉 수에 거의 비례한다.

### 5.7 상호작용 가정 · 2D 기억 모형 (`Fig. 4` · p.4)
- 정성 예상 (p.4): 접착을 빼고 중력이 크면 새 도체가 가장 낮은 자리 (오목한 곳) 를 차지해 새 도체당 4 접점이 생긴다. 계산은 없다.
- 기억 모형 정의는 §4d 에 있다. Nm ≪ N 이면 식 (13) 으로 포화한다.
- `Fig. 4` 축 (크롭 실독):
  - x = nl² (0–80 · 주 눈금 10)
  - y = ⟨N_j⟩ (0–16 · 주 눈금 2)
  - 계열 셋: Nm = 3000 (빨강 ■) · 6000 (파랑 ●) · 12000 (분홍 ◆)
  - 점선 셋은 식 (13) 의 점근값이다.
- 계열별 특징점 [판독 ±0.05 · x 는 ±1]:
  - Nm = 3000: 시작 nl² ≈ 7.7 에서 ≈1.36 → 12.7 에서 ≈3.05 (꺾임) → 17.7 에서 ≈3.24 → 37.7 에서 ≈3.43 → 끝 77.7 에서 ≈3.5. 점선 ≈3.70 에 닿지 않는다.
  - Nm = 6000: 시작 ≈5.6 에서 ≈1.9 → 10.6 에서 ≈5.35 → 15.6 에서 ≈6.0 (꺾임) → 35.7 에서 ≈6.75 → 끝 75.7 에서 ≈7.05. 점선 ≈7.43 이다.
  - Nm = 12000: 시작 ≈5.6 에서 ≈1.9 (Nm = 6000 과 겹침) → 10.6 에서 ≈6.8 → 15.6 에서 ≈9.3 → 25.7 에서 ≈11.3 → 45.7 에서 ≈12.7 → 끝 75.7 에서 ≈13.4. 점선 ≈14.9 이다.
- 비교 관측 [카드 산술 · 원문은 이 짝지음을 말하지 않음]: Nm = 3000 의 포화값 3.73 은 Q3D (`Fig. 2`) nl² = 80 의 ≈3.7 과 거의 같다.
- 판독상 의문 (불일치로 단정하지 않음): N < Nm 인 밀도에서는 기억 모형이 순수 2D 와 같아 ⟨N_j⟩ = 2nl²/π 여야 한다.
  - 둘째 점 (Nm = 12000 · nl² ≈ 10.6 · N ≈ 10 900 < 12 000) 은 6.8 [판독] 대 6.75 [카드 산술] 로 맞는다.
  - 첫 점 (nl² ≈ 5.6 · N ≈ 5 700 < 6 000) 은 1.9 [판독] 대 3.57 [카드 산술] 로 맞지 않는다.
  - ⟨N_j⟩ = 1.9 는 nl² ≈ 3.0 에 해당한다. 첫 점의 x 를 잘못 읽었는지 원문 쪽 문제인지는 이 판독으로 가를 수 없다 [미확인].

### 5.8 기억 모형 전도도: 시뮬 vs MFA (`Fig. 5` · p.4)
- 축 (크롭 실독):
  - x = nl² (0–80 · 주 눈금 10)
  - y = σ×(R_w+R_j) (0–35 · 주 눈금 5)
  - 범례: 'simul.' 은 실선 + 채운 마커, 'MFA' 는 점선 + 빈 마커. Nm 셋 · 표지 "Δ ≪ 1".
- 계열별 특징점 [판독 ±0.3 · x ±1]:
  - Nm = 12000: 시뮬 ≈3.7 (15.5) → ≈8.4 (25.5) → ≈17.7 (45.5) → ≈31.6 (75.5). MFA ≈4.8 → ≈10.1 → ≈20.6 → ≈36.4.
  - Nm = 6000: 시뮬 ≈1.8 (15.5) → ≈3.7 (25.5) → ≈7.35 (45.5) → ≈12.8 (75.5). MFA ≈2.8 → ≈5.1 → ≈9.7 → ≈16.6.
  - Nm = 3000: 시뮬 ≈0.2 (12.5) → ≈0.75 (27.5) → ≈1.5 (47.5) → ≈2.6 (77.5). MFA ≈0.8 → ≈2.1 → ≈3.85 → ≈6.4.
  - 첫 점 (nl² ≈ 5–8) 은 모든 계열에서 ≈0–0.2 이다.
- 관측:
  - 모든 계열이 nl² ≳ 25 에서 거의 직선이다. 포화 후 선형 스케일링이 시뮬로도 확인된다.
  - 시뮬 기울기 (45 → 76) ≈ 0.46 · 0.18 · 0.037 이다 (Nm = 12000 · 6000 · 3000 · [카드 산술]).
  - 시뮬 직선을 외삽하면 x 절편이 nl² ≈ 7 근처다 [카드 산술: 31.6 − 0.463×75.5 ≈ −3.4 → 절편 ≈ 7.3]. 이 문턱의 뜻을 원문은 말하지 않는다.
- MFA 점선은 식 (12) 에 `Fig. 4` 의 시뮬 ⟨N_j⟩ 를 넣은 값과 일치한다 [카드 산술 3 점 확인 · §3d].
- 시뮬/MFA (끝점) = 0.87 · 0.77 · 0.41 이다. 접촉이 적을수록 MFA 과대 추정이 커진다.
  - 원문은 이유를 다루지 않는다: "The reason for the overestimated electrical conductivity within the MFA was explained in ref. [8]." (p.4)

### 5.9 교차 정렬 전극 논쟁과 결론 (p.4–5)
- ref [18] 은 2D 시뮬로 교차 정렬 NW 전극이 무작위보다 낫다는 실험을 설명하려 했다. "Authors claimed that topology alone does not account for the advantages observed in cross-aligned arrangements, while the junction resistance is the key parameter influencing electrical conductivity." (p.4)
- ref [8] 은 2D 틀에서 무작위 → 교차 정렬이면 전도도가 **감소**해야 한다고 보였다 (p.4).
- 저자 해석: 2D 의 접촉 과다 계수가 그 실험 ↔ MFA 예측의 모순을 설명한다. "provides an explanation for the contradiction between experimental observations and the predictions of mean-field theory" (p.4)
  - 계산으로 보이지 않았다. 교차 정렬 Q3D 계산 · 실험 대조 모두 이 편에 없다.
- 결론 (p.4–5):
  - 유한 폭 막대의 무작위 균일 방향 망은 0 폭 망보다 "significantly lower connectivity" 를 가진다.
  - 직교 2 층 교차 정렬 망에서는 2D ↔ Q3D 차이가 사라진다. 이 둘째 주장은 근거를 보이지 않았다.

## 6. 기전 종합 — 계산한 것 · 빌린 것 · 해석 · 인과 주장

| 층위 | 내용 | 근거 |
|---|---|---|
| **이 편이 계산한 것** | 2D ⟨N_j⟩ (식 8) · MFA 전도도 (`Fig. 3`) · 극한식 (11)–(13) · 기억 모형 ⟨N_j⟩ (`Fig. 4`) · 기억 모형 전도도 시뮬 + MFA (`Fig. 5`) | p.2–4 |
| **빌린 것** | MFA 식 (2) 와 그 유도 (ref 8) · Q3D 접촉 수 (ref 12) · 3D 막대 패킹 값 (refs 14–17) · 2D 과다 계수 지적 (ref 13) · 교차 정렬 실험 · 시뮬 (ref 18) | p.1–4 |
| **수학적 귀결** | 접촉 수가 밀도에 비례하면 (2D) Δ ≪ 1 전도도 ∝ n², 상수로 포화하면 ∝ n. "Fundamentally different dependences of the number of contacts … lead within the MFA to significantly different dependences of electrical conductivity" (p.2) — MFA 안에서의 직접 귀결 | 식 (10) · (12) |
| **저자 해석** | 실제 망은 2D (무한히 부드러움) 와 Q3D (무한히 단단함) 사이 · 실제 NW 는 "several (up to 10)" 접점에서 포화 · 중력만 있으면 새 도체당 4 접점 | p.3–4 · 계산 없음 |
| **인과 주장 (검증 안 됨)** | 2D 의 접촉 과다 계수가 교차 정렬 실험 ↔ MFA 예측 모순을 "provides an explanation" · 직교 2 층 망에서 2D ↔ Q3D 차이 "vanish" · 식 (2) 가 얇은 층에서도 "it is easy to show" | p.2 · p.4–5 · 계산 · 그림 없음 |

## 7. 우리 DFT · 원장과의 대조 ★

### 7a. 항목별 대조 (`our_dft_baseline.md`)

| 항목 | 이 논문 | 우리 (comp1 / modelc) | 차이 / 이유 |
|---|---|---|---|
| 이온전도 (Ea · D) | 없음 (전자 전도 망만) | MLIP-MD Ea · D 있음 | 축이 다르다 — 비교 불가 (n/a) |
| 산화 onset / ESW | 없음 | grand-potential onset (S²⁻-limited) | n/a |
| 기계 (E · B) | 없음. 정성으로 "mechanical properties of the nanowires" · "compressing (densifying) force" 가 접촉 수를 바꾼다고만 함 | SE 벌크 B₀ · E_VRH (comp1 → modelc 방향 반대) | 우리 값은 SE 이고 이 논문은 도체 (섬유) 다. SE 변형이 섬유 접촉 수에 주는 영향은 이 논문 범위 밖이다 |
| 전자구조 | 도체 망이 "insulating substrate" 위에 있다고 가정 | 두 조성 모두 PBE gap ≈2.1 eV 급 (wide-gap · 절대 비교 금지) | 정성으로만: SE 를 전자 절연 매트릭스로 두고 전자 전도를 탄소 망에 맡기는 Rint ② 전제와 어긋나지 않는다 |
| Rint ② 접합 저항 R_j | Ω 값 없음 · 상수 · 점 접합 · Δ 만 | [D] 에 Rint ② 값 없음 | 대조 불가 — 메인 세션이 Rint 원장과 맞춘다 |

### 7b. 층위를 갈라 쓴 결론
- 이 논문은 **재료 물성값이 0 인 방법 원전**이다. `comparison_vs_ours.md` 의 물성 4 축 표에는 넣지 않고 '🔧 방법 원전' 블록 후보로만 둔다.
- 이 논문이 '말하는 것': 점 접합 · 상수 R_j MFA 에서 망 전도도의 밀도 스케일링은 도체당 접촉 수의 밀도 의존이 정한다. 2D 는 이차, 포화 망은 선형이다.
- '말하지 않는 것': R_j 의 크기 · 단위 · 출처, 접촉 길이 · 겹침 길이 의존, 3D 부피 망 식, 황화물 · 고분자 결착제 · VGCF.

### 7c. 우리 계산으로 답할 수 있는 이 논문의 '추정' (제안 · 계산 안 함)
- 복셀 구조에서 섬유당 ⟨N_j⟩ 를 직접 세어, 탄소 함량에 따라 선형 증가 (2D 형) 인지 포화 (Q3D · 패킹형) 인지 본다. 원문 기준선: Q3D ≈3.7 (종횡비 300), 3D 패킹 ⟨N_j⟩ ≈ 8.4–10.8.
- R_j 지배 체제 (R_w 토막 ≪ R_j) 에서 탄소 함량을 바꾸며 유효 전도도가 선형인지 이차인지 본다. 이것은 이 논문의 (10) vs (12) 구분을 3D 복셀 모형에서 시험하는 일이다.
- 점 접합 상수 R_j 와 '길이 비례 접합' 두 설정으로 같은 구조의 전도도를 비교한다. 이 논문에는 길이 의존 근거가 없으므로 그 차이 자체가 우리 쪽 새 결과가 된다.

## 8. DFT / 계산 방법 ★

- **code / version**: 원문에 없음 [미확인] (시뮬 코드 · 언어 · 공개 여부 없음)
- **functional + vdW · pseudo/PAW · k-points · ecut · supercell · DFT+U**: 해당 없음 (원자 단위 계산 0)
- **AIMD · MLIP**: 해당 없음
- **모형**: 0 폭 선분 2D 망 (MFA 식 2) · Q3D 는 ref [12] 자료 · 2D 기억 모형 (Nm = 3000 · 6000 · 12000)
- **영역 · 경계**: L × L (L > l) · 주기 경계. 시뮬은 L = 32 · l = 1
- **무질서 처리**: 중심 i.i.d. 균일 · 방향 균일 · 10 independent realizations 평균 · SEM ≈ 마커 크기 (수치 오차 막대 없음)
- **전도도 시뮬 풀이**: 원문에 없음 [미확인] (키르히호프 행렬 · 전극 · 방향 · 크기 효과 점검 없음)
- **특이사항**: Δ = 10⁻⁶ 을 '접합 지배' 대표값으로 씀 (`Fig. 5`). Q3D 길이 다분산 (±3 μm) 과 단분산 식 (2) 의 짝지음은 설명 없음

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나) | 우리가 참고할 점 |
|---|---|---|
| 1 | Q3D (ref 12 · 종횡비 300) 도체당 접촉 수 N_j 분포. nl² = 4 · 7.2 · 20 · 40 · 80. 최빈 1 → 2 → 3 에서 멈춤 · 범위 0–9 · 분포 평균은 `Fig. 2` 와 일치 | 복셀 구조에서 섬유당 접촉 수 히스토그램을 같은 꼴로 그려 비교할 기준. 최빈 ≈3 · 꼬리 ~9 |
| 2 | ⟨N_j⟩ vs nl²: 2D 직선 2nl²/π vs Q3D 포화 (1.43 → 3.68). nl² = 80 에서 2D/Q3D = 13.8 [카드 산술] | '0 폭 / 점 겹침 모형은 접촉을 과다 계수한다' 는 정량 근거. 우리 복셀 접촉 계수가 어느 꼴인지 진단 |
| 3a–c | MFA 전도도 σ×(R_w+R_j) vs nl², Δ ≫ 1 · Δ = 1 · Δ ≪ 1. 2D/Q3D 비 1.67 → 5.3 → (그림) ≳100. `Fig. 3c` Q3D 점은 식 (12) 와 맞지 않음 (§14 ①) | R_j 지배일수록 접촉 수 모형 선택이 전도도를 크게 바꾼다는 민감도 근거. 절대 배수 (두 자릿수) 는 인용 보류 |
| 4 | 2D 기억 모형 ⟨N_j⟩ vs nl² (Nm = 3000 · 6000 · 12000). 식 (13) 점선 3.73 · 7.46 · 14.92 로 포화 (끝점 90–94 %) | 2D 틀에서 접촉 수 포화를 강제하는 값싼 방법. 다만 Nm 의 물리적 뜻은 없다 |
| 5 | 기억 모형 전도도: 시뮬 vs MFA (식 12), Δ = 10⁻⁶. 모두 선형 · MFA 가 큼 (시뮬/MFA 0.41–0.87) | 접합 지배 + 포화 접촉에서 선형 스케일링의 시뮬 확인. MFA 식만 쓰면 과대 추정한다는 경고 |

## 10. 비판 — 이 논문의 약한 곳 ★

1. **Q3D 를 직접 계산하지 않았다.** Q3D 접촉 수는 ref [12] 한 편 (종횡비 300 · 5 밀도) 에서 빌렸다. 전도도는 그 접촉 수를 2D 평면에서 유도된 MFA 식 (2) 에 넣어 얻었다. Q3D 망의 실제 회로를 풀어 대조한 결과는 없다.
2. **식 (2) 를 Q3D 에 쓰는 정당화가 '얇은 층이면 유효' 라는 한 문장 ("it is easy to show") 뿐이다.** 접점 위치 분포 · 방향 인자가 Q3D 에서도 같다는 가정이 검증되지 않았다.
3. **`Fig. 3c` Q3D 점이 식 (12) 와 맞지 않는다** (§14 ①). '두 자릿수' 주장이 이 점에 걸려 있다.
4. **기억 모형은 물리적 대응이 없다.** 접점 생성 조건이 공간이 아니라 '놓인 순번 차' 다. Nm 을 종횡비 · 강성 · 압력에 잇는 식이 없고, 포화값은 Nm 을 고르면 아무 값이나 된다. Nm = 3000 이 Q3D 포화 ≈3.7 과 수치상 맞는 것도 원문은 말하지 않는다.
5. **R_j 는 모든 교차에서 같은 상수다.** 접촉 길이 · 각도 · 압력 · 분포가 없고 Ω 값 · 출처도 없다. 실제 R_j 산포가 전도도에 주는 영향은 범위 밖이다.
6. **시뮬 방법이 기술되지 않았다.** 전도도 계산 방식 (회로 방정식 · 전극 · 방향) · 크기 효과 (L = 32 하나) · 표본 10 개의 오차가 수치로 없다. "of order of the marker size" 만 있다.
7. **결론부 두 주장에 계산 근거가 없다.** '교차 정렬 2 층에서 2D ↔ Q3D 차이가 사라진다' 와 '과다 계수가 ref [18] 모순을 설명한다' 는 계산도 그림도 없다.
8. **초록의 일반화가 조건을 뺐다.** 초록은 "In the two-dimensional model, the system's electrical conductivity depends quadratically on the conductor density" 라고 쓴다. 그러나 이차는 Δ ≪ 1 (식 10) 에서만이고, Δ ≫ 1 의 2D 는 선형 (식 9) 이다. 초록은 'three-dimensional model', 본문은 'quasi-three-dimensional' 이라 용어도 섞였다.
9. 자기 인용 의존도가 높다 (식 2 · MFA 과대 추정 이유 · 교차 정렬 결론 = [8], 식 10 = [9]). 이 편 하나로는 논증이 닫히지 않는다.

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독

- **논문**:
  - MFA 식 수치 평가 (`Fig. 3` · `Fig. 5` 점선)
  - 기억 모형 ⟨N_j⟩ · 전도도의 10 회 평균 (`Fig. 4` · `Fig. 5`)
  - Δ → 0 극한 해석 (식 11–12)
  - 점근값 (식 13) 을 `Fig. 4` 에 점선으로 그림
- **우리 판독 (이 digest)**:
  - 크롭 5 장을 눈금 보간으로 읽었다 (패널마다 3–10 점 · 오차는 표에 적음).
  - `Fig. 1` 분포 평균을 계산해 `Fig. 2` 와 대조했다 (일치 ±0.03).
  - 식 (2) · (12) · Δ → ∞ 극한식으로 `Fig. 3` 각 점을 재계산했다. (a) · (b) · (c)-2D 는 일치, (c)-Q3D 는 불일치였다.
  - 식 (13) 을 `Fig. 4` 점선과 대조했다 (일치).
  - 식 (12) + `Fig. 4` ⟨N_j⟩ 로 `Fig. 5` MFA 점선을 재현했다 (일치).

## 12. 적용 인사이트 ★ (Rint ② · 복합 양극 탄소 망)

1. **스케일링 진단 틀**: 접합 지배 (R_j ≫ 섬유 토막 저항) 에서는 '섬유당 접촉 수가 함량에 비례하나, 포화하나' 가 전도도 ∝ n² 인지 ∝ n 인지를 가른다 (식 10 vs 12). 우리 복셀 FV 결과를 탄소 함량에 대해 그릴 때 이 두 기준선과 비교할 수 있다. 단, 원문 식은 2D 면 망 (n = 개수/면적) 이라 3D 부피 망의 계수는 따로 세워야 한다 (원문에 없음).
2. **접촉 과다 계수 경고**: 0 폭 · 점 겹침 판정은 접촉을 많이 센다 (nl² = 80 에서 13.8 배 · `Fig. 2`). 이와 비슷하게 복셀화도 가까운 섬유를 '붙은' 것으로 셀 위험이 있다 — 이 부분은 원문에 없는 우리 쪽 추론이다. 복셀 해상도를 바꿔 섬유당 ⟨N_j⟩ 가 수렴하는지 확인할 가치가 있다.
3. **접촉 수 기준선**: 단단한 유한 폭 막대는 Q3D ≈3.7 (종횡비 300), 무작위 3D 패킹은 ⟨N_j⟩ ≈ 8.4–10.8 (종횡비 > 15) 이다. 원문 결론은 "several (up to 10)". 우리 구조의 섬유당 접촉 수가 이 범위를 크게 넘으면 계수 방식을 의심한다.
4. **MFA 해석식만으로 망 전도도를 추정하면 과대 추정**된다 (`Fig. 5`: 시뮬/MFA 0.41–0.87). 접촉이 적을수록 심하다. 복셀 FV 같은 망 풀이를 유지하는 근거가 된다.
5. **'긴 접촉 = 길이 비례 접합' 은 이 논문으로 뒷받침되지 않는다.** 인용한다면 "점 접합 · 상수 R_j 표준 모형 (이 논문) 과 다른 가정" 으로 대비해서만 쓴다.

## 13. 인용 가능 문장 (원문 그대로 · 쪽 = 인쇄 51001-pN)

1. "Although the two-dimensional model of random networks of metallic nanowires or carbon nanotubes is widely used, it significantly overestimates the number of contacts between elements compared to quasi-three-dimensional models." (p.1, Abstract)
2. "This, within the mean-field approximation, leads to overestimates of the electrical conductivity, especially when the main contribution to the system's electrical conductivity comes from the contact resistances between the conductors." (p.1, Abstract)
3. "In the two-dimensional model, the system's electrical conductivity depends quadratically on the conductor density, whereas in the three-dimensional model, this dependence is linear." (p.1, Abstract — 조건 Δ ≪ 1 이 빠짐 · §10-8)
4. "We propose a simple modification of a two-dimensional model, which can capture the saturation effect of the number of contacts per conductor in a real nanowire network." (p.1, Abstract)
5. "it is very difficult, if at all possible, to experimentally obtain dependences of macroscopic physical properties of the system on the properties of its constituent elements." (p.1)
6. "Since, for both NWs and CNTs, the typical aspect ratio (i.e., length-to-width ratio) is on the order of several hundreds (see, e.g., refs. [4,5]), the model of one-dimensional conductors is widely used to simulate a random network of NWs or CNTs on an insulating substrate; i.e., it is assumed that conductors have zero width." (p.1)
7. "Let N identical linear zero-width conductors of length l be placed within a square domain D of size L × L (L > l) with periodic boundary conditions." (p.1)
8. "where Rw is the electrical resistance of a conductor, and Rj is the resistance of each junction (intersection) between any conductors" (p.2)
9. "Although formula (2) was derived for a network in which all conductors lie strictly in one plane, it is easy to show that it remains valid even when the conductors form a layer of finite but small thickness; it is only necessary that the inclination of all conductors relative to a certain plane be small, which corresponds to real networks." (p.2)
10. "In this case, conductors are considered as thin but finite-diameter cylinders or spherocylinders." (p.2)
11. "This arrangement results in some wires that are in contact in a perfectly 2D system being separated vertically in the Q3D system." (p.2)
12. "…computer simulation data for rigid cylindrical conductors with length l = 6 ± 3 μm and diameter d = 20 nm [12]. Thus, the aspect ratio was 300." (p.2)
13. "While a linear increase is observed for a network of zero-width conductors, the dependence saturates for rigid conductors of finite width." (p.2)
14. "In the case where contact resistances dominate over conductor resistance, the differences in electrical conductivities obtained within the 2D and Q3D models are most significant and for the values of the number density presented in the figure reach two orders of magnitude." (p.3 — §14 ① 참고)
15. "These differences decrease significantly with increasing parameter Δ." (p.3)
16. "It is clear that both models are only limiting cases of infinitely soft conductors (2D model) and infinitely rigid conductors (Q3D model)." (p.3)
17. "Real conductors possess some flexibility, so the number of contacts per conductor, network connectivity, and its electrical conductivity should occupy some intermediate position between these two limiting cases." (p.3)
18. "The authors of ref. [13] noted that the 2D model overestimates the number of contacts between CNTs, even if the number of CNTs is very small." (p.3)
19. "since connections actually represent one of the main contributions to the film resistance, the 2D model cannot accurately reflect the real electrical behavior of the network." (p.3)
20. "In the case of a random three-dimensional (3D) packing of long rods, the average number of contacts per rod asymptotically in the limit of large length-to-width ratios (> 15) tends to ⟨Nj⟩/2 = 5.4±0.5 [14–16]." (p.3)
21. "in the case of the absence of compaction of the rod system the number of contacts is even less ⟨Nj⟩/2 = 4.2 ± 0.2." (p.3)
22. "Thus, it can be assumed that when considering nanowires as rigid, elongated objects with a large length-to-thickness ratio, the number of contacts quickly saturates with increasing nanowire concentration and equals several (up to 10) contacts per nanowire." (p.3)
23. "Thus, instead of the quadratic dependence of electrical conductivity on the nanowire concentration (9), which is given by the 2D approximation, we have a linear dependence." (p.3 — 식 번호는 §14 ②)
24. "the dependence of the number of contacts per conductor on the number density of conductors significantly depends on our assumptions about the nature of interaction between conductor, the presence of a compressing (densifying) force, etc." (p.4)
25. "If adhesion is excluded but gravity is considered significant, one can expect that the conductor will tend to occupy the lowest possible position, i.e., the supports will be located in hollows, leading to 4 contacts per newly added conductor." (p.4)
26. "If segment j intersects segment i, then contact (link) between them occurs only if the condition j − i ⩽ Nm is satisfied, where 1 ⩽ Nm < N plays the role of the memory depth." (p.4)
27. "The reason for the overestimated electrical conductivity within the MFA was explained in ref. [8]." (p.4)
28. "Moreover, ref. [8] showed that, within the framework of a 2D model, the transition from a random arrangement of conductors to a cross-aligned one should lead to a decrease in electrical conductivity." (p.4)
29. "The fact that in the case of randomly distributed nanowire networks the 2D model significantly overestimates the number of contacts provides an explanation for the contradiction between experimental observations and the predictions of mean-field theory." (p.4)
30. "Although accurate modeling of the properties of random nanowire networks requires knowledge of the mechanical properties of the nanowires and the details of the technological process of their deposition on the substrate, it is qualitatively clear that a network formed by linear thin conductors (finite-width rods) randomly deposited onto substrate and having uniformly distributed orientations has significantly lower connectivity than a similar network formed by zero-width rods." (p.4–5)
31. "However, in the case of a two-layer network formed by cross-aligned conductors oriented in two mutually perpendicular directions, the differences between the 2D and Q3D models vanish." (p.5)
32. "Simulations were performed for L = 32 and l = 1 and averaged over 10 independent realizations. Standard error of the mean is of order of the marker size." (p.4, `Fig. 4` 캡션)

**랩 표기 초안 (우리 문장)**: "In a mean-field junction-resistance model with identical point junctions, network conductivity scales quadratically with conductor density when contacts per conductor grow linearly (2D zero-width), but linearly once contacts saturate (finite-width rods), with the largest difference in the junction-dominated regime [Tarasevich & Eserkepov, EPL 153, 51001 (2026)]."

## 14. 주의 / 한계 (인용 규율)

**원문 내부 불일치**
- ① **`Fig. 3c` Q3D 점 ↔ 식 (12) + `Fig. 2`.**
  - 같은 그림의 2D 점은 식 (12) 와 맞는다: nl² = 80 에서 163.2 [카드 산술] vs ≈162 [판독].
  - Q3D 를 같은 식에 `Fig. 2` 의 ⟨N_j⟩ (3.43 · 3.68 [판독]) 로 넣으면 nl² = 40 · 80 에서 3.13 · 7.09 [카드 산술: (40/24)(3.43² − 3.43)/4.43 · (80/24)(3.68² − 3.68)/4.68] 이다.
  - 그림의 Q3D 점은 전 구간 0 기준선에 붙어 있다 (≲1.5 [판독 · 눈금 20 단위]).
  - Δ = 1 의 Q3D 는 10.8 (식 2, ≈10.7 판독) 이다. Δ → 0 극한값 7.09 는 이보다 작아 단조 감소 경향과도 맞는다. 그런데 그림 값은 이보다 훨씬 작다.
  - `Fig. 5` 의 MFA 점선은 비슷한 ⟨N_j⟩ ≈ 3.5 · nl² ≈ 77.5 에서 ≈6.4 로 식 (12) 와 일치한다. 같은 식이 `Fig. 5` 와 `Fig. 3c` 에서 다르게 그려진 셈이다.
  - 원인은 원문에서 확인할 수 없다 [미확인].
  - 결과: '두 자릿수' 차이 (p.3) 는 그림 값으로는 ≳100 배, 식 (12) 로는 ≈23 배 (≈1.4 자릿수) 다. 인용할 때는 "1–2 자릿수 (Δ ≪ 1 · nl² = 80)" 로 쓰거나 원문 문장을 그대로 인용하고 이 주석을 단다.
- ② **식 번호**: "the quadratic dependence … (9)" (p.3). 그러나 식 (9) = nl²/2 는 n 에 선형이고, 이차는 식 (10) = n²l⁴/(12π) (p.2) 이다.
- ③ **Δ 부등호**: p.4 본문 "for the case when the junction resistance dominates over the wire resistance (Δ ≫ 1)".
  - 글 층에서는 기호가 빠졌고, 쪽 그림 (PDF 5) 에서 '≫' 로 읽힌다.
  - 정의 (3) Δ = R_w/R_j 로는 접합 지배 = Δ ≪ 1 이다. `Fig. 5` 범례는 "Δ ≪ 1", 캡션은 "Δ = 10⁻⁶" 이다.
  - 쪽 그림 판독이므로 메인 세션의 원문 확대 재확인을 권한다.
- ④ **초록 ↔ 본문**: 초록의 "depends quadratically" 에 Δ ≪ 1 조건이 없다 (본문 식 9 는 선형). 초록 "three-dimensional model" ↔ 본문 "quasi-three-dimensional (Q3D)".

**판독상 의문 (불일치로 단정하지 않음)**
- `Fig. 4` 첫 점 (Nm = 6000 · 12000 겹침 · ⟨N_j⟩ ≈ 1.9 · x ≈ 5.6) 은 N < Nm 이면 2D 값 2nl²/π ≈ 3.57 이어야 한다. x 판독 오차 (nl² ≈ 3 이면 맞음) 인지는 미확인이다.

**인용 규율**
- 이 편의 전도도는 모두 무차원 σ×(R_w+R_j) 다. Ω · S 단위 값으로 옮기지 않는다.
- R_j 크기 · 출처 · 길이 의존은 원문에 없다. 이 편을 R_j 값의 출처로 인용하지 않는다.
- 2D 면 망의 식을 3D 부피 복합체에 그대로 쓰지 않는다. 스케일링 '구조' 만 빌린다.
- 3D 막대 패킹 값 (5.4 ± 0.5 · 4.2 ± 0.2) 은 이 편이 계산한 값이 아니다 (refs 14–17 소환값). 인용할 때는 원 출처를 확인한 뒤 쓴다.
- 참고문헌의 권 · 쪽 · 논문 번호 · 연도는 쪽 그림 (PDF 6 = p.5) 과 대조했고 글 층과 같다. 글 층은 'Forró' · 'Vörös' 의 발음 구별 기호를 깨뜨렸다. 핵심 참고문헌:
  - [8] Nanotechnology 37 (2026) 045202
  - [9] Phys. Rev. E 105 (2022) 044129
  - [12] Daniels R. K. and Brown S. A., Nanoscale Horizons 6 (2021) 482
  - [13] IEEE Trans. Electron Devices 63 (2016) 1346
  - [14] Langmuir 12 (1996) 1127 · [15] Langmuir 12 (1996) 5971
  - [16] Phys. Rev. E 67 (2003) 051301
  - [17] Europhys. Lett. 76 (2006) 1095
  - [18] Nanotechnology 36 (2025) 255204

## 15. 기법 용어 미니사전

- **MFA (mean-field approach)**: 망 전체를 '평균적인 한 도체 + 평균 접촉 수' 로 대표시켜 유효 전도도를 닫힌 식으로 얻는 근사. 이 편에서는 식 (2) (ref 8) 이고, 망 시뮬보다 큰 값을 준다 (`Fig. 5`).
- **R_w · R_j · Δ**: 도체 한 가닥 전체 저항 · 교차점 하나의 접합 저항 · 그 비 Δ = R_w/R_j. Δ ≪ 1 = 접합 지배, Δ ≫ 1 = 도체 지배.
- **⟨N_j⟩**: 도체당 평균 접촉 (교차) 수. 2D 균일 방향에서는 2nl²/π.
- **n · nl²**: 단위 면적당 도체 수 · 무차원 밀도 (도체 길이 제곱 면적에 든 도체 수).
- **⟨cos²α⟩**: 도체 방향 분포 인자 (4). 균일 방향이면 1/2.
- **2D 모형**: 0 폭 선분이 한 평면에 놓여 기하적으로 교차하면 모두 접촉으로 보는 모형. 무한히 부드러운 도체의 극한.
- **Q3D (quasi-three-dimensional) 모형**: 유한 지름 원기둥 · 구 원기둥을 하나씩 얹어 배제 부피를 두는 모형. 위아래로 떨어진 교차는 접촉이 아니다. 무한히 단단한 도체의 극한 (ref 12).
- **spherocylinder (구 원기둥)**: 양 끝이 반구인 원기둥.
- **aspect ratio (종횡비)**: 길이/지름. ref 12 는 300.
- **기억 모형 (2D model with memory) · Nm**: 순번 차 j − i ⩽ Nm 인 교차만 접촉으로 인정하는 2D 모형. Nm = 기억 깊이이고 포화 ⟨N_j⟩ = 4l²Nm/(πL²).
- **주기 경계 (periodic boundary conditions)**: 영역 끝이 반대편 끝과 이어진 경계. 가장자리 효과를 줄인다.
- **realization**: 무작위 배치 한 벌. 이 편은 10 벌 평균.

## 16. 다른 litdb 카드와의 연결 (메인 세션 확인용)

- 이 실행은 INDEX · 다른 digest · talks 를 못 본다. 연결 여부는 메인 세션이 확인한다.
- 같은 배치 (`rint_junction_20261201`) 의 다른 편과 함께, Rint ② 원장에 '점 접합 · 상수 R_j · 접촉 수 스케일링' 의 방법 원전으로 묶을 후보다.
- 후속 읽기 후보 (원문 참고문헌 그대로):
  - [8] Tarasevich et al., *Nanotechnology* 37 (2026) 045202 — MFA 식 유도 · 과대 추정 이유
  - [12] Daniels & Brown, *Nanoscale Horizons* 6 (2021) 482 — Q3D 원자료
  - [13] Colasanti et al., *IEEE Trans. Electron Devices* 63 (2016) 1346 — 휘는 CNT 모형
  - [18] Grazioli, Nicola & Simone, *Nanotechnology* 36 (2025) 255204 — 접합 저항 핵심 매개변수 주장

<!-- 끝 보고
slug: tarasevich2026_random_nanowire_network_2d_quasi3d_conductivity
크롭 5 장 (본 것 5 / 안 본 것 0) — fig_1–fig_5 전부 크롭으로 봄 · 표 0 · SI 없음
핵심 값:
  ① 2D ⟨N_j⟩ = 2nl²/π vs Q3D (종횡비 300) ≈1.43 → 3.68 포화 (nl² 4 → 80, Fig. 2 판독) — nl² = 80 에서 13.8 배
  ② 접합 지배 (Δ ≪ 1) MFA: 2D σ(R_w+R_j) = n²l⁴/(12π) (이차) vs 포화 접촉 (nl²/24)(N²−N)/(N+1) (선형) — 식 10 · 12
  ③ 기억 모형 시뮬/MFA = 0.41 · 0.77 · 0.87 (Nm = 3000 · 6000 · 12000, Fig. 5 판독)
원문 내부 불일치:
  · Fig. 3c Q3D 점 ≈0 (판독) vs 식 (12) + Fig. 2 ⟨N_j⟩ → nl² = 80 에서 7.09 (카드 산술) — '두 자릿수' 주장이 여기에 걸림 (식으로는 ≈23 배)
  · p.3 '이차 의존 (9)' — 이차는 식 (10)
  · p.4 '(Δ ≫ 1)' (쪽 그림 판독) vs 정의 (3) · Fig. 5 범례 Δ ≪ 1 · 캡션 Δ = 10⁻⁶
  · 초록 '이차' 에 Δ 조건 누락 · 3D/Q3D 용어 혼용
남은 [미확인]: R_j · R_w 의 Ω 값과 출처 (원문에 없음) · 망 시뮬 풀이 방식 (전극 · 방향 · 솔버) · Fig. 4 첫 점 x 위치 (1.9 vs 2D 기대 3.57)
못 한 것: ref [8] (식 2 유도 · MFA 과대 추정 이유) 미확인 · talks 인입 대기열 grep · INDEX/comparison 갱신 · p.4 '≫' 기호의 원문 확대 재확인
INDEX 행 제안: | tarasevich2026_random_nanowire_network_2d_quasi3d_conductivity | 🔧 방법 원전 · Tarasevich & Eserkepov, EPL 153, 51001 (2026) · 무작위 NW/CNT 망 2D vs Q3D · MFA 점 접합 상수 R_j · 접촉 수 포화 → 접합 지배 σ∝n (2D 는 n²) · Rint ② | ✅ |
comparison_vs_ours 에 넣을 점: 물성 4 축 표에는 없음. '🔧 방법 원전' 블록 후보 — Rint ② 접합 저항: 점 접합 · 상수 R_j · 섬유당 접촉 수 포화 (Q3D ≈3.7 · 3D 패킹 ⟨N_j⟩ ≈ 8.4–10.8 소환값) 가 접합 지배 체제에서 σ 의 n 스케일링 (n² → n) 을 정함 · 길이 비례 접합 근거는 없음
-->
