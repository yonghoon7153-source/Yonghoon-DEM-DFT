<!-- digest 2026-12-01 · Claude API (litdb-curator 절차) — 단일 호출 · 파일 · 도구 · 인터넷 없음.
     크롭 14 장 (그림 13 · 표 1) · 실행기 자동 크롭 (tools/litdb/extract_figures.py) · 손 크롭 없음 · 다시 자름 0.
     첨부로 본 그림 13 장: fig_1 · fig_2 · fig_3 (TLM · 단면 · 에너지 도식) · fig_4 (SEM 4 장 + 전도 경로 도식) · fig_5 – fig_13 (정량 그래프 9 장 · 패널 29 개 전부 판독).
     안 본 그림: tab_1 (Table 1) — 크롭 이미지는 안 봤다. 값은 PDF 글 층 (PDF p.7 = 1198) 으로 읽고, 위첨자 (참고문헌 번호) 는 쪽 그림으로 갈랐다.
     쪽 그림으로만 본 것 (크롭 아님): PDF p.1 초록 그림 (TOC) — Fig. 13a 와 같은 그래프.
     판독은 눈 판독이다 (화소 측정 도구 없음). 기본 오차: 선형 축 ± 눈금 간격의 10 % · 로그 축 ± 0.05 decade (≈ ± 12 %). 다르면 그 자리에 적는다.
     쪽 표기: PDF p.n ↔ 인쇄 p.(1191 + n) — PDF p.1 = 1192 … PDF p.10 = 1201. SI · 부속 없음.
     우리 값은 [D] 기준선 (comp1 / modelc) 에서 계 간 대조로만 언급했다 — 이 논문과 같은 물성 축이 없다. -->

# Statistical Analysis of Intertube Tunneling Contacts in the Macroscopic Electrical Conductivity of Carbon Nanotube Fibers — Wang, Banerjee & Zhang (*ACS Appl. Electron. Mater.* **2025**, 7, 1192–1201)

> slug `wang2025_intertube_tunneling_contacts_cnt_fiber_conductivity` · DOI `10.1021/acsaelm.4c02092` · type `model (2D 전송선 모형 TLM + Simmons 터널링 자기일관 접합 · 직·병렬 저항망 · 가우시안 표본) · 실험 0 (실험값은 ref 8 · 9 · 49 에서 소환) · 원자 단위 계산 0` · PDF `litdb/inbox/rint_junction_20261201/2. Statistical analysis of intertube tunneling contacts in the macroscopic electrical conductivity of carbon nanotube fibers.pdf` (본문 10 pp = 1192–1201 · SI 없음) · digested `2026-12-01` · status ✅ · 태그 **[외부]**
> elements: C
> methods: —  (해당 없음 — 목록 기법 0 · 2D TLM + Simmons 터널 전류식 · 직병렬 저항망 · 가우시안 몬테카를로 표본 · KDE · 실험 0)
> 작성: Claude API (모델 claude-opus-5-5 · 추론 xhigh) · 2026-12-01 · 메인 세션 대조 2026-12-01 (독립 조수가 원문 PDF · SI 와 대조 · 뜻이 바뀌는 오류 0 · 고친 곳 = 배치 README)

> **저자**: Bingqing Wang (1) · Sneha Banerjee (2) · Peng Zhang\* (1, 3). 소속: 1 = Department of Nuclear Engineering and Radiological Sciences, University of Michigan, Ann Arbor · 2 = Sandia National Laboratories, Albuquerque · 3 = Department of Electrical and Computer Engineering, Michigan State University, East Lansing. 교신 = Peng Zhang (ORCID 0000-0003-0606-6855). 이해충돌 없음 (PDF p.9 = 1200).
> 접수 2024-11-21 · 수정 2024-12-13 · 수리 2024-12-18 · 출판 2025-01-15 (PDF p.1) · © 2025 American Chemical Society · 자금: AFOSR Award Nos. FA9550-22-1-0523 · FA9550-20-1-0409 (Sandia 운영 계약 DE-NA-0003525 언급) · 자료 · 코드 공개 문장 없음 [미확인 — 원문에 data/code availability 절이 없다].
> Jeff Sakamoto 는 저자가 아니다 (참고문헌 52 편에도 없다).
>
> **계보 (원문 참고문헌 그대로)**: 접합 모형 원전 = ref 19 (Banerjee, Luginsland, Zhang, *Sci. Rep* 2019, 9, 14484 — 2D 터널링 저항 TLM) · 같은 그룹 계열 ref 22–25 (Banerjee · Zhang 의 2D 재료 · 원형 나노 접촉 · 계면 공학) · ref 40 (Zhang & Lau, *Appl. Phys. Lett.* 2014, 104, 204102 — TLM 과 정확 해 비교) · ref 42–43 (자기일관 터널 전류). 실험 비교 원천 = ref 8 (Tsentalovich et al., *ACS Appl. Mater. Interfaces* 2017, 9, 36189−36198) · ref 49 (Tsentalovich et al., *Macromolecules* 2016, 49, 681−689) · σCNF = 8×10⁵ S/m 의 출처 = ref 9 (Zhang, Lu, Zhou, Li, *Adv. Mater.* 2020, 32, 1902028). 참고문헌 권 · 쪽 · 연도는 PDF p.9–10 글 층과 쪽 그림을 대조했다 — 어긋남 없음.
> 이 편이 인용한 · 이 편을 인용한 litdb 카드: [미확인 — INDEX · 다른 digest 를 볼 수 없다 · 메인 세션 확인].
> 🎤 관련 발표: [미확인 — talks 인입 대기열을 볼 수 없다 · 메인 세션 grep].
> ⚠ **이름 주의**: 이 논문의 'CNF' 는 **CNT fiber (정렬된 CNT 를 습식 방사한 거시 섬유)** 다. 초록 첫 문장은 "macroscopic carbon nanofibers (CNFs)" 라 쓰지만, 본문 전체 (RCNF · ρmCNF · LCNF · DCNF) 는 CNT 섬유를 뜻한다. **VGCF 류 '탄소나노섬유' 가 아니다.**

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

**목적 (실행 목록)**: Rint ② 탄소 섬유 접합 저항 — 황화물 전고체 복합 양극 (VGCF + SDCP + PTFE) · 복셀 유한체적 전도도에 접합 저항 R_j · '긴 접촉 = 길이 비례 접합'. 이 논문에서 가져올 것은 다섯 가지다: 접합 · 접촉 저항 모델 (식 · 매개변수 값과 출처) · 크기 (값 · 단위 · 조건) · 접촉 길이 의존 · 망 규모 전도도 스케일링.

**결론 먼저**
1. 접합 모형 = 평행 · 부분 겹침 두 관 사이 **2D TLM (Eq. 1a–1c) + 국소 Simmons 터널 전류 (Eq. 4) 의 자기일관 해** · 접촉 저항 Rc = V0/Itot = Rsh1·Lc/(α·weff) (Eq. 3) [인쇄 PDF p.2–3].
2. '길이 비례 (Rc ∝ 1/Lc)' 는 **갭 D ≥ 0.7 nm (접합이 매우 저항적인 쪽) 에서만** 성립한다 — Rc·Lc 가 Lc 100 → 200 nm 에서 ± 1 % 안 [카드 산술 ← 판독 Fig. 8a]. **D = 0.5 nm 에서는 Lc ≳ 150 nm 부터 Rc 가 ≈ 43 kΩ 에서 포화**한다 [판독 Fig. 8a].
3. 망 스케일링 = 직렬 ⟨n⟩ 개 관 · 병렬 N/⟨n⟩ 경로 (Eq. 5–8). 접합 지배 극한에서 정리하면 **σCNF ≈ φ·(l − Lc)²/(A·l·Rc)** — 이 꼴로 저자의 '겹침 역설' 최소점 (Fig. 8c) 이 재현된다 [카드 산술 · 원문에 이 식은 없다].
4. VGCF · 고체 전해질 · 바인더가 메운 갭 · 교차 (비평행) 접합 · 온도 · 압력 의존은 **원문에 없음**. 모든 숫자는 1.1 nm SWCNT · 진공 갭 · W = 4.5 eV 기준이다.
5. '실험과 일치' 는 **갭 D 를 맞춤 변수로 고른 결과**다 (저자 명시, PDF p.7). 기준 RCNF(experiment) = 3183 Ω 은 σCNF = 8×10⁵ S/m 를 20 µm × 0.1 µm 모형 섬유로 환산한 값과 정확히 같다 [카드 산술].

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| ① 접합 저항 모형 — 어떤 식인가 | 두 관을 '시트 저항 Rsh1 · Rsh2 인 두 도체 + 사이의 얇은 절연층 (진공)' 으로 보는 2D TLM. 국소 비접촉 저항률 ρc(x) 는 상수가 아니라 국소 전압 강하 Vg(x) 에서 Simmons 식으로 계산한다 (ρ̄c = V̄g/J̄c). Eq. 1a–1c (Kirchhoff) · 경계 조건 Eq. 2a–2c · 미지수 α = Itot/I0 를 자기일관으로 푼다. 관이 원통이라 횡방향 갭이 고르지 않다 → 유효 폭 weff = Iztot/Jz0, Iztot = ∫₋R^R Jc(z)dz (R = dcnt/2). 결과: **Rc = V0/Itot = Rsh1·Lc/(α·weff)** (Eq. 3). | [인쇄] PDF p.2 (1193) Eq. 1–2 · p.3 (1194) Eq. 3–4 · Fig. 1–3 |
| ② 모형 매개변수 값 · 출처 | ρL (SWCNT 선저항) = 20 kΩ/µm (ref 44) · Rsh1 = Rsh2 = ρL·dcnt · W1 = W2 = 4.5 eV (ref 45) · 전자 친화도 χ = 0 · φ0 = W − χ · d = 1.1 nm (ref 8, 49) · μ(lCNT) = 0.4 µm (ref 8, 49) · ρmCNT = 1.8 g/cm³ (본문 ref 48 · Table 1 은 ref 46) · ρmCNF = 1.3–1.5 g/cm³ (ref 46) · σCNT = 1.7×10⁷ ∼ 2×10⁷ S/m (ref 36) · σCNF = 8×10⁵ S/m (ref 9) · LCNF = 20 µm · DCNF = 0.1 µm (가정) · N = 3.2×10⁵ · 갭 하한 dvdW = 0.34 nm · 상한 dcutoff = 1.4 nm (ref 29, 36, 40, 41). DWCNT 는 Table 1 (ρL 13.9 · ρm 2.1 · W 4.8 eV · d 2.2 nm · l 4.5–11.86 µm). Rsh = 20 kΩ/µm × 1.1 nm = **22 Ω/□** (Fig. 10 의 μ(Rsh) = 22 Ω/□ 와 같다). | [인쇄] PDF p.3 · p.4 (1195) · Table 1 (p.7 = 1198) · [카드 산술] Rsh |
| ③ 계산에 쓴 편향 V0 · weff 값 · 상 전하 매개변수 λ̄ · 갭 유전율 | **원문에 없음.** Fig. 2 도식에 'V1 = 1V · V2 = 0V' 가 적혀 있을 뿐, Fig. 6–13 계산의 V0 는 밝히지 않는다. Simmons 식은 비선형이라 Rc 는 V0 에 따라 달라진다. weff 의 수치 · λ̄ 의 정의 · 결론이 말하는 'gap permittivity' 의 값도 없다. 저자는 공간 전하가 "around or larger than 1 V in a 1 nm gap" 에서 중요해진다고 썼다 — Fig. 2 의 1 V 는 그 경계다. | [미확인] · Fig. 2 (PDF p.3) · PDF p.3 본문 |
| ④ Rc 크기 — 값 · 단위 · 조건 | 단일 CNT–CNT 접합, 진공 갭, 평행 겹침, kΩ 단위: D = 0.5 nm 일 때 Lc 50 → 200 nm 에서 ≈ 85 → 43 kΩ · D = 0.6 ≈ 490 → 150 · D = 0.7 ≈ 3.4×10³ → 8.8×10² · D = 0.8 ≈ 2.4×10⁴ → 6.3×10³ · D = 0.9 ≈ 1.8×10⁵ → 4.9×10⁴ kΩ. 분포 꼭대기는 D = 0.5 · μ(Lc) = 60 / 80 / 100 nm 에서 ≈ 73 / 59 / 51 kΩ. **같은 D = 0.5 · Lc = 70 nm 를 Fig. 10–11 은 16–18 kΩ 으로 준다 (≈ 4 배 차 · 원문 내부 불일치 §14).** | [판독] Fig. 8a (로그 축 ± 12 %) · Fig. 6a,c,e · [인쇄] 16–18 kΩ PDF p.8 (1199) |
| ⑤ 접촉 길이 의존 — 길이 비례인가 | 관측: Rc 는 Lc 가 길수록 작다 (모든 D). 기울기 d ln Rc / d ln Lc (Lc 100 → 200 nm): D 0.5 ≈ −0.27 · 0.6 ≈ −0.79 · 0.7 ≈ −0.99 · 0.8 ≈ −0.99 · 0.9 ≈ −1.03. 선 접촉 저항 r_c = Rc·Lc (Lc 100 / 200 nm): D 0.7 ≈ 175 / 176 kΩ·µm · 0.8 ≈ 1250 / 1260 · 0.9 ≈ 1.0×10⁴ / 0.98×10⁴ (일정) · D 0.5 ≈ 5.2 / 8.6 (일정하지 않음). 저자 설명: "the local voltage drop across the contact interface decreases and the total current in the contact structure increases with Lc". 전이 길이 (transfer length) 라는 말은 원문에 없다 — 포화를 '전류 몰림' 으로 읽는 것은 우리 해석이다. | [판독] Fig. 8a · [카드 산술] 기울기 · r_c · [인쇄] 인용 PDF p.8 |
| ⑥ 갭 의존 | Rc 는 D 가 0.1 nm 늘 때마다 ≈ 6–8 배 (Fig. 8b Lc = 70: 0.5 → 0.9 nm 에서 ≈ 68 → 1.4×10⁵ kΩ = 3.3 decade). Simmons 지수 (영상력 무시) 상한 = e^(1.025·√4.5) ≈ 8.8 배/Å. 섬유 저항도 D 에 더 민감하다: "more sensitive to the gap distance D than the overlap length Lc". | [판독] Fig. 8b · 11a · [카드 산술] 지수 · [인쇄] PDF p.8 |
| ⑦ 관 (시트) 저항 의존 | Rsh 22 ± 1 Ω/□ 표본: Rc 16–18 kΩ · RCNF 1880–1900 Ω. Rsh1 18–26 Ω/□ 를 훑어도 Rc · RCNF 변화는 ≈ ± 10 % — "minimal". | [인쇄] PDF p.8 · [판독] Fig. 10–11 |
| ⑧ 망 구조 (직렬 · 병렬 · 이웃 수) | 관 하나는 같은 경로의 **바로 왼쪽 · 오른쪽 이웃과만** 연결된다 (가장 작은 갭으로만 터널링). 1 차원 직렬 사슬 ⟨n⟩ 개가 섬유 단면에서 N/⟨n⟩ 개 병렬로 놓인다. 경로 저항 Eq. 5 · 길이 관계 Eq. 6 · 섬유 저항 Eq. 7 · 관 개수 Eq. 8. 교차 · 다중 이웃 · 경로 간 전류 나눔은 없다 (저자도 한계로 인정, PDF p.9). | [인쇄] PDF p.3–4 · Fig. 4e |
| ⑨ 망 규모 스케일링 | (a) RCNF ∝ 1/ρmCNF — 경로 수가 밀도에 비례한다 (Fig. 9: ρ × RCNF 가 일정 ± 1 %). (b) 겹침 Lc: RCNF 는 μ(Lc) ≈ 100–150 nm 에서 최소, 그보다 길면 다시 증가한다 ('역설' · Fig. 8c). 최소점은 D = 0.5 에서 ≈ 90–100 nm, D ≥ 0.7 에서 ≈ 120–150 nm. (c) 관 길이 · 종횡비: σCNF 는 종횡비에 거의 선형이다 (Fig. 13a · 이론 기울기 log–log ≈ 1.0–1.1 [판독]). ρCNF 는 μ(lCNT) 0.3 → 4.5 µm 에서 SWCNT 가 ≈ 1.3–2.8×10⁻⁶ → 1.0–1.5×10⁻⁷ Ω·m (Fig. 13b). (d) 우리 정리 (접합 지배 극한): σCNF ≈ φ(l − Lc)²/(A·l·Rc), Rc ∝ Lc⁻ᵐ 이면 최적 Lc\* = m·l/(m + 2) → m = 1, l = 400 nm 에서 133 nm (Fig. 8c 의 120–150 nm 와 맞다). | [판독] Fig. 8c · 9 · 13 · [카드 산술] 식 (d) · [인쇄] PDF p.8 |
| ⑩ 분포 · 통계 | D 가 가우시안이면 Rc 는 "an approximate log-normal distribution" (KDE). 단일 변수만 흔든 Fig. 6–11 은 RCNF 분포가 넓다 (Fig. 7 은 수 decade). 세 변수를 동시에 흔든 Fig. 12 (표본 300) 는 RCNF 가 ± 0.2–0.7 % 로 좁고 "similar to a normal distribution". σ 를 두 배로 하면 꼭대기 RCNF 가 6190 → 9000 Ω, 3890 → 5560 Ω (×1.43–1.45). 이 증가는 직렬 산술 평균의 Jensen 효과 (log-정규 평균 인자 exp(k²σ²/2), k ≈ 18–20 nm⁻¹) 로 ≈ 1.4 배가 재현된다 [카드 산술]. Fig. 6–11 이 섬유 한 개 안의 접합을 모두 같게 놓았는지 독립 표본했는지는 **원문에 없음**. 분포 폭으로 보면 '섬유 한 개 = 접합 값 하나' 로 보인다 (우리 추론). | [인쇄] PDF p.7–8 · [판독] Fig. 6–7 · 12 · [카드 산술] Jensen |
| ⑪ 실험 대조 — 무엇과 얼마나 | 기준 RCNF(experiment) = 3183 Ω (ref 8, 49 인용). 이 값은 σCNF = 8×10⁵ S/m (ref 9) 를 LCNF 20 µm · DCNF 0.1 µm 로 환산한 값과 같다: 20×10⁻⁶ / (8×10⁵ × π·(0.05×10⁻⁶)²) = 3183 Ω. '가장 가까운' 계산: Fig. 6b ≈ 2.5 kΩ (−21 %) · Fig. 7b ≈ 2 kΩ (−37 %) · Fig. 12b 3890 Ω (+22 %). Fig. 13a 는 Tsentalovich (ref 8) 의 SWCNT · DWCNT 섬유 전도도가 계산 띠 안에 든다고 주장한다 — 갭 D 를 0.56–0.68 nm 에서 골라 맞췄다. | [인쇄] PDF p.4 · 7 · 8 · [카드 산술] 3183 · 비율 |
| ⑫ VGCF (기상 성장 탄소나노섬유) · 고체 전해질 · 바인더 (PTFE) 가 메운 갭 · 다른 장벽 높이 | **원문에 없음.** 갭은 'CNT-vacuum-CNT' 이고 장벽은 φ0 = W − χ = 4.5 eV 다. 'CNF' 라는 약어는 CNT 섬유를 뜻한다 (머리말 ⚠). | [미확인] · PDF p.3 |
| ⑬ 교차 · 비평행 접합 · 접촉 각도 · 퍼콜레이션 | **원문에 없음** — "we assume all the CNTs in the fiber are aligned" (PDF p.2). 결론은 다중 이웃 연결을 "require a more careful evaluation" 이라 적었다 (PDF p.9). | [인쇄] PDF p.2 · 9 |
| ⑭ 온도 · 압력 · 변형 의존 | **원문에 없음.** '변형 · 이상 평면에서의 벗어남' 은 Rsh 산포 (22 ± 1 Ω/□) 로만 다뤘다. 변형이 갭 D 를 바꾸는 효과 (지배 변수) 는 다루지 않았다. | [미확인] · PDF p.8 |

---

## 1. 한 줄 요약

정렬된 CNT 섬유의 거시 전기 저항을 '국소 Simmons 터널링을 자기일관으로 넣은 2D 전송선 접합 (Rc) → 직렬 사슬 · 병렬 경로 저항망 → 겹침 길이 Lc · 갭 D · 관 길이 lCNT 의 가우시안 표본' 으로 계산했다. 결과의 핵심은 셋이다. 섬유 저항은 Lc 보다 **갭 D 에 훨씬 민감하다** (0.1 nm 당 접합 ≈ 6–8 배). 일정 밀도에서 **겹침을 늘리면 접합은 낮아져도 섬유 저항은 Lc ≳ 100–150 nm 부터 다시 오른다** (경로당 접합 수 ↑ · 경로 수 ↓). σCNF 는 CNT 종횡비에 거의 선형이다. 실험 대조는 갭을 맞춤 변수로 고른 보정이고, 같은 명목 조건의 숫자가 그림마다 2–4 배 어긋난다 (§14).

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| Bingqing Wang · Sneha Banerjee · Peng Zhang\* | *ACS Appl. Electron. Mater.* 2025, 7, 1192−1201 | 10.1021/acsaelm.4c02092 | C (SWCNT · DWCNT 섬유) | 모형 · 수치 (실험 0 · DFT 0) |

**동기 (서론, PDF p.1–2)**
- 개별 CNT 의 전기 성질이 거시 섬유에서 "not exceeding 10%" 만 쓰인다 (ref 5, 9).
- 기존 3D 저항망 모형은 계산 비용이 크다. 또 접합을 '저항 0 의 완전 접촉' 이나 '전압 · 전류가 균일하다고 본 점 터널 접촉 (Simmons)' 으로 지나치게 단순화한다.
- 부분 겹침 평행 접촉에서는 접촉면을 따라 전압 · 전류가 비선형으로 크게 변한다 (ref 19).
- Tsentalovich et al. (ref 8) 은 섬유 전도도가 주로 CNT 종횡비로 정해진다고 보고했다.

**질문**: 개별 CNT 의 내재 변수 (겹침 Lc · 갭 D · 길이 lCNT · 시트 저항 Rsh · 지름) 가 거시 섬유 저항과 어떻게 이어지는가? 간단한 설계 도구로 예측할 수 있는가?

**답 (저자 주장)**: 섬유 저항은 갭 D 가 주로 정한다. 일정 밀도에서 겹침을 늘리면 오히려 저항이 오를 수 있다. 긴 CNT 가 유리하다. 실험과 "good agreement" / "excellent agreement" (서론 PDF p.2 는 'excellent', 초록 · 결론은 'good').

## 3. 핵심 수치 총정리 ★

### 3a. 입력 매개변수 — 값 · 출처 · 쓰인 곳

| 매개변수 | 값 | 출처 (원문 ref) | 쓰인 곳 | 표지 · 위치 |
|---|---|---|---|---|
| SWCNT 선저항 ρL | 20 kΩ/µm | ref 44 | Rsh = ρL·dcnt (TLM) | [인쇄] PDF p.3 |
| 같은 값, Table 1 | 20 '[Ω nm]' (단위 표기 §14) | ref 44 | Table 1 | [인쇄] PDF p.7 |
| DWCNT 선저항 | 13.9 '[Ω nm]' | ref 50 | Fig. 13 | [인쇄] Table 1 |
| 시트 저항 Rsh1 = Rsh2 | ρL·dcnt = 22 Ω/□ (d = 1.1 nm) | — | Eq. 1, 3, 4 | [카드 산술] 20 Ω/nm × 1.1 nm · Fig. 10 μ = 22 [인쇄] |
| 일함수 W1 = W2 | 4.5 eV (SWCNT) · 4.8 eV (DWCNT) | ref 45 · ref 51, 52 | φ0 = W − χ | [인쇄] PDF p.3 · Table 1 |
| 전자 친화도 χ | 0 (진공 갭) | — | φ0 | [인쇄] PDF p.3 |
| CNT 지름 d | 1.1 nm (본문) · 1 nm (Table 1 SWCNT) · 2.2 nm (DWCNT) | ref 8, 49 · ref 49 | Ai · N · Rsh | [인쇄] PDF p.4 · Table 1 |
| CNT 길이 μ(lCNT) | 0.4 µm (기본) · SWCNT 0.4–4.11 µm · DWCNT 4.5–11.86 µm | ref 8, 49 · ref 49 | Eq. 5–6, 8 · Fig. 13 | [인쇄] PDF p.4 · Table 1 |
| CNT 질량 밀도 ρmCNT | 1.8 g/cm³ (SWCNT) · 2.1 (DWCNT) | 본문 ref 48 · Table 1 ref 46 | Eq. 8 | [인쇄] PDF p.4 · Table 1 |
| 섬유 질량 밀도 ρmCNF | 1.3–1.5 g/cm³ (Fig. 9 는 1.1–1.7 을 훑음) | ref 46 | Eq. 8 | [인쇄] PDF p.4 · [판독] Fig. 9 축 |
| 단일 CNT 전도도 σCNT | 1.7×10⁷ ∼ 2×10⁷ S/m | ref 36 | Eq. 5 (겹치지 않은 관 구간) | [인쇄] PDF p.4 |
| 섬유 전도도 (실험) σCNF | 8×10⁵ S/m | ref 9 | 비교 기준 | [인쇄] PDF p.4 |
| 모형 섬유 길이 · 지름 | LCNF = 20 µm · DCNF = 0.1 µm (SWCNT) · DWCNT 섬유 200 µm × 0.1 µm | 가정 | Eq. 6–8 | [인쇄] PDF p.4 · Table 1 |
| 섬유 속 CNT 개수 N | 3.2×10⁵ | Eq. 8 | Eq. 7 | [인쇄] PDF p.5 (1196) |
| 갭 하한 · 상한 | dvdW = 0.34 nm · dcutoff = 1.4 nm | ref 29, 36, 40, 41 | D 범위 | [인쇄] PDF p.7 |
| Table 1 겹침 μ(Lc) | SWCNT 70–90 nm · DWCNT 200–700 nm | — | Fig. 13 | [인쇄] Table 1 |
| Table 1 갭 μ(D) | SWCNT 0.55–0.6 nm · DWCNT 0.55–0.7 nm | — | Fig. 13 | [인쇄] Table 1 |
| 표본 수 | 500 (Fig. 5 · 6 · 7 · 10) · 300 (Fig. 12 · 13 오차 막대) | — | — | [인쇄] 캡션 · PDF p.7–8 |
| 계산 편향 V0 | — | — | Eq. 4 (A, φ̄0 = φ0/eV0) | [미확인] (Fig. 2 도식만 V1 = 1 V) |
| 유효 폭 weff 수치 | — | — | Eq. 3 | [미확인] |
| 상 전하 매개변수 λ̄ · 갭 유전율 | — | — | Eq. 4 | [미확인] (정의 · 값 없음) |
| Fig. 8–9 · 11c,d 의 분포 σ | — | — | '분포 꼭대기' 값 | [미확인] |
| 가우시안 절단 (D < 0.34 nm · Lc < 0 제외) 여부 | — | — | 표본 | [미확인] |

### 3b. 단일 접합 저항 Rc

**Rc (kΩ) 대 μ(Lc) · D** — [판독] Fig. 8a (y 로그 10² · 10³ · 10⁴ · 10⁵ 눈금 보간 · ± 12 %)

| μ(Lc) [nm] | D = 0.5 nm | 0.6 | 0.7 | 0.8 | 0.9 |
|---|---|---|---|---|---|
| 50 | ≈ 85 | ≈ 490 | ≈ 3.4×10³ | ≈ 2.4×10⁴ | ≈ 1.8×10⁵ |
| 100 | ≈ 52 | ≈ 260 | ≈ 1.75×10³ | ≈ 1.25×10⁴ | ≈ 1.0×10⁵ |
| 150 | ≈ 44 | ≈ 185 | ≈ 1.15×10³ | ≈ 8.5×10³ | ≈ 6.5×10⁴ |
| 200 | ≈ 43 | ≈ 150 | ≈ 8.8×10² | ≈ 6.3×10³ | ≈ 4.9×10⁴ |
| Rc(50)/Rc(200) [카드 산술] | 2.0 | 3.3 | 3.9 | 3.8 | 3.7 |

**선 접촉 저항 r_c = Rc·Lc** [카드 산술 ← 위 판독] — 길이 비례 접합이면 일정해야 한다.

| D | Lc 100 nm | Lc 200 nm | 판정 |
|---|---|---|---|
| 0.5 nm | 5.2 kΩ·µm | 8.6 kΩ·µm | 일정하지 않음 (포화) |
| 0.6 nm | 26 kΩ·µm | 30 kΩ·µm | 거의 (−0.79 기울기) |
| 0.7 nm | 175 kΩ·µm | 176 kΩ·µm | 일정 |
| 0.8 nm | 1.25×10³ kΩ·µm | 1.26×10³ kΩ·µm | 일정 |
| 0.9 nm | 1.0×10⁴ kΩ·µm | 0.98×10⁴ kΩ·µm | 일정 |

**그 밖의 Rc 값**

| 조건 | Rc | 표지 · 위치 |
|---|---|---|
| D = 0.5 · μ(Lc) = 60 / 80 / 100 nm · σ(Lc) = 10 nm | 분포 꼭대기 ≈ 73 / 59 / 51 kΩ | [판독] Fig. 6a,c,e (로그 축 · ± 10 %) |
| Lc = 70 · σ(D) = 0.05 · μ(D) = 0.5 / 0.6 / 0.7 | KDE 꼭대기 ≈ 55 / 350 / 2.7×10³ kΩ | [판독] Fig. 7a |
| Lc 70 · μ(D) 0.5 → 0.9 (Rc 대 μ(D)) | ≈ 68 → 1.4×10⁵ kΩ (0.1 nm 당 ×5.9 · 6.8 · 7.0 · 7.4) | [판독] Fig. 8b · [카드 산술] 비 |
| D = 0.5 · Lc = 70 · Rsh 22 ± 1 Ω/□ | 16–18 kΩ | [인쇄] PDF p.8 · Fig. 10a |
| Rsh 쌍 5 개 · D 0.5 / 0.7 / 0.9 | ≈ 13–19 / 480–720 / 2.7–4.2×10⁴ kΩ | [판독] Fig. 11a |
| 'D · Lc 변화가 Rc 를 움직이는 폭' | "at least 10 kΩ" | [인쇄] PDF p.8 |

### 3c. 섬유 저항 RCNF · 전도도 σCNF · 저항률 ρCNF

| 조건 | 값 | 표지 · 위치 |
|---|---|---|
| D = 0.5 · μ(Lc) 60 → 100 nm (Fig. 6) | 꼭대기 "around 2.5 kΩ to 2.3 kΩ" | [인쇄] PDF p.7 |
| D = 0.5 · μ(Lc) = 60 (Fig. 6b) | "ranges from 2.25 kΩ to 3.25 kΩ" · 꼭대기 "∼2.5 kΩ" | [인쇄] PDF p.8 |
| D = 0.5 · μ(Lc) = 80 (Fig. 6d) | 꼭대기 ≈ 2.37 kΩ | [판독] Fig. 6d (선형 축 · ± 0.03 kΩ) |
| Lc = 70 · μ(D) = 0.5 (Fig. 7b) | "from 2 kΩ to 10⁶ kΩ" (위첨자 '6' = 쪽 글자 bbox 로 확인 · 메인 세션 12-01) · 꼭대기 "∼2 kΩ" | [인쇄] PDF p.8 |
| Rsh 22 ± 1 (Fig. 10b) | 1880–1900 Ω | [인쇄] PDF p.8 |
| Fig. 12a / 12b / 12c / 12d 꼭대기 | 6190 / 3890 / 9000 / 5560 Ω | [인쇄] PDF p.8 |
| 실험 기준 | RCNF(experiment) = 3183 Ω | [인쇄] PDF p.7, 8 |
| Fig. 8c 최소 RCNF (D 0.5 / 0.6 / 0.7 / 0.8 / 0.9) | ≈ 0.87 / 3.7 / 23 / 170 / 1.29×10³ kΩ (최소 위치 ≈ 90–100 / 120 / 120–150 / 120–150 / 150 nm) | [판독] Fig. 8c |
| Fig. 9b · ρmCNF 1.1 → 1.7 · μ(Lc) 50 / 150 nm | ≈ 2.54 → 1.65 / 1.73 → 1.12 kΩ | [판독] Fig. 9b |
| Fig. 13a SWCNT 이론 σ (종횡비 ≈ 4×10² → 4.5×10³) | ≈ 0.38–0.78 → 6.8–10 MS/m | [판독] Fig. 13a (로그 · ± 15 %) |
| Fig. 13a DWCNT 이론 σ (종횡비 ≈ 2×10³ → 5.4×10³) | ≈ 0.9–6.6 → 2.3–10 MS/m | [판독] Fig. 13a |
| Fig. 13b SWCNT ρCNF (μ(lCNT) ≈ 0.3 → 4.5 µm) | ≈ 1.3–2.8×10⁻⁶ → 1.0–1.5×10⁻⁷ Ω·m | [판독] Fig. 13b |
| Fig. 13b DWCNT ρCNF (μ(lCNT) ≈ 4.5 → 11.8 µm) | ≈ 1.5–11×10⁻⁷ → 0.98–4.4×10⁻⁷ Ω·m | [판독] Fig. 13b |
| 'D · Lc 변화가 RCNF 를 움직이는 폭' | "at least 250 Ω" | [인쇄] PDF p.8 |

### 3d. 같은 명목 조건 (D = 0.5 nm · Lc ≈ 60–70 nm · lCNT = 0.4 µm · Rsh = 22) 에서 그림마다 다른 값 — 원문 내부 불일치

| 그림 | 원문 조건 | Rc | RCNF |
|---|---|---|---|
| Fig. 6a,b | D 0.5 · μ(Lc) 60 · σ(Lc) 10 | ≈ 73 kΩ [판독] | 2.5 kΩ [인쇄] |
| Fig. 7a,b | Lc 70 · μ(D) 0.5 · σ(D) 0.05 | ≈ 55 kΩ [판독] | ∼2 kΩ [인쇄] |
| Fig. 8a–d | D 0.5 · μ(Lc) 60 / 70 (σ 미기재) | ≈ 75 / 65 kΩ [판독] | ≈ 0.95 / 0.92 kΩ [판독] |
| Fig. 9b | D 0.5 · μ(Lc) 70 · ρmCNF 1.4 | — | ≈ 1.89 kΩ [판독] |
| Fig. 10 | D 0.5 · Lc 70 · Rsh 22 ± 1 | 16–18 kΩ [인쇄] | 1880–1900 Ω [인쇄] |
| Fig. 11 | D 0.5 · Rsh 18–26 (Lc 미기재) | ≈ 13–19 kΩ [판독] | ≈ 1.9 kΩ [판독] |
| 우리 근사 (Eq. 5 · 7 · 8 + 사슬식 · ρmCNF 1.4 · σCNT 2×10⁷ 또는 1.7×10⁷) | Rc = 65 kΩ 를 넣으면 | — | ≈ 0.88–0.91 kΩ [카드 산술] |
| 같음 | Rc = 17 kΩ 를 넣으면 | — | ≈ 0.35–0.37 kΩ [카드 산술] |

→ 원문 식 (Eq. 5–8) 과 스스로 맞는 것은 **Fig. 8 계열뿐**이다. Fig. 6 · 7b · 9b · 10 · 11 의 RCNF (1.9–2.5 kΩ) 는 그 그림의 Rc 로 재현되지 않는다. Fig. 10–11 의 Rc 는 Fig. 8 보다 ≈ 4 배 낮다 (§14).

### 3e. 카드 산술 검산 (원문 값만 사용)

1. **Rsh** = ρL·dcnt = 20 Ω/nm × 1.1 nm = 22 Ω/□ — Fig. 10 의 μ(Rsh) = 22 Ω/□ 와 같다 ✓.
2. **N (Eq. 8)**: V = π·(0.05 µm)²·20 µm = 0.1571 µm³ · v = π·(0.55 nm)²·400 nm = 380.1 nm³ → V/v = 4.13×10⁵. ρmCNF/ρmCNT 을 곱하면 1.3 → 2.98×10⁵ · 1.4 → 3.21×10⁵ · 1.5 → 3.44×10⁵. **N = 3.2×10⁵ 은 ρmCNF ≈ 1.4 g/cm³ 이고 v = 지름 1.1 nm 의 꽉 찬 원기둥**일 때 나온다 ✓ (d = 1 nm 를 쓰면 3.89×10⁵ — 맞지 않음).
3. **사슬당 관 수 ⟨n⟩ · 경로 수**: n·l − (n − 1)·Lc = LCNF 로 풀면 ⟨n⟩ = (LCNF − Lc)/(l − Lc) → Lc 50 / 70 / 90 / 100 / 150 nm 에서 57.0 / 60.4 / 64.2 / 66.3 / 79.4. 경로 수 = N/⟨n⟩ (ρ 1.4) = 5640 / 5320 / 5010 / 4850 / 4050 — Fig. 9a 판독 ≈ 5640 / 5350 / 5030 / 4870 / 4060 와 ± 1 % 로 맞다 ✓. ρ 1.1 · Lc 50 → 4430 (판독 ≈ 4420) · ρ 1.7 · Lc 150 → 4920 (판독 ≈ 4940) ✓. **인쇄된 Eq. 6** (Σ_{i=1}^{n−1}(lCNTi + lCNT(i+1) − Lci)) 을 그대로 쓰면 (n − 1)(2l − Lc) = 20 µm → ⟨n⟩ ≈ 28.4 (Lc 70) → 경로 ≈ 1.13×10⁴ ✗.
4. **3183 Ω** = LCNF/(σCNF·πDCNF²/4) = 20×10⁻⁶ m / (8×10⁵ S/m × 7.854×10⁻¹⁵ m²) = 3183 Ω ✓. 실험 '저항' 은 ref 9 의 전도도를 모형 섬유 치수로 환산한 값이다.
5. **ρL ↔ σCNT**: 1/(σCNT·A), A = π(1.1 nm)²/4 = 0.950 nm² → σ 2×10⁷ 에서 52.6 Ω/nm · 1.7×10⁷ 에서 61.9 Ω/nm. ρL = 20 Ω/nm 와 **2.6–3.1 배** 다르다 (TLM 의 관 저항과 Eq. 5 의 관 저항이 다른 값).
6. **B 상수 615**: Simmons 전류 앞 인자 e²/(2πh·(1 Å)²) = (1.602×10⁻¹⁹)² / (2π × 6.626×10⁻³⁴ × 10⁻²⁰) = 6.16×10¹⁴ A m⁻² V⁻¹. 정규화 J̄c = Jc·Lc²·Rsh1/V0 에서 Lc 를 µm 로 쓰면 ×10⁻¹² → 616 ✓. 따라서 B 식의 'L' 은 Lc 다.
7. **갭 감쇠**: A·Δȳ·√φ̄ = 1.025·Δs[Å]·√φ[eV]. φ = 4.5 eV 이면 Å 당 e^(1.025×2.121) = e^2.17 = **8.8 배** (영상력 무시 상한). Fig. 8b · 11a 의 0.1 nm 당 ≈ 6–8 배와 같은 크기다.
8. **충전 기하**: 부피 분율 φ = ρmCNF/ρmCNT = 1.3/1.8 – 1.5/1.8 = 0.72–0.83. 같은 원기둥을 갭 D 로 육방 배열한 최대 분율은 0.9069·(d/(d + D))² → D 0.34 nm 에서 0.53 · D 0.5 nm 에서 0.43 (= ρmCNF ≤ 0.95 · 0.77 g/cm³). 분율 0.78 (ρ 1.4) 이 요구하는 평균 갭은 1.1·(√(0.9069/0.778) − 1) = **0.088 nm** — 원문이 정한 갭 하한 0.34 nm 보다 작다. Fig. 9 의 ρ 1.7 → φ 0.944 > 0.907 (육방 최밀 충전 한계 초과).
9. **Fig. 12 의 σ 효과 (Jensen)**: 직렬 접합 평균 ⟨Rc⟩/Rc(⟨D⟩) ≈ exp(k²σD²/2). k ≈ 18.4 nm⁻¹ (Fig. 8b 의 D 0.55–0.6 구간 ≈ 6.3 배/0.1 nm) 이면 σD 0.025 → 1.11 · 0.05 → 1.53 → 비 1.37. 1/Lc 볼록성 (σ/μ 5/60 → 10/60: 1.007 → 1.028) 을 곱하면 ≈ 1.40. 원문 비 9000/6190 = 1.454 · 5560/3890 = 1.429 와 맞다.
10. **망 스케일링 근사 (우리 유도 · 원문에 없음)**: 접합이 경로 저항을 지배하면 RCNF = ⟨n⟩²Rc/N 이고 N = φ·A_f·LCNF/(A·l) 이다. 따라서 σCNF = LCNF/(RCNF·A_f) ≈ **φ·(l − Lc)²/(A·l·Rc)**. l ≫ Lc 이면 σ ∝ l/Rc (종횡비 선형). Rc ∝ Lc⁻ᵐ 이면 d/dLc = 0 에서 **Lc\* = m·l/(m + 2)** → l = 400 nm 에서 m = 1 → 133 nm · m = 0.7 (D 0.5 의 50–100 nm 구간) → 104 nm. Fig. 8c 최소 (D 0.5 ≈ 90–100 nm · D ≥ 0.7 ≈ 120–150 nm) 와 맞다.
11. **Fig. 8c 재현 (점검)**: D 0.5 · Lc 70: 접합 59.4 × 65 kΩ = 3.86 MΩ. 겹치지 않은 관 20000 − 59.4×70 = 15,840 nm × 52.6–61.9 Ω/nm = 0.83–0.98 MΩ. 경로 저항 4.69–4.84 MΩ / 5320 경로 = **0.88–0.91 kΩ** (판독 ≈ 0.92 ✓). D 0.5 · Lc 100 → 0.85 kΩ · Lc 150 → 0.98 kΩ (판독 0.87 · 1.0 ✓).
12. **종횡비 범위**: SWCNT 0.4–4.11 µm / 1 nm = 400–4110 · DWCNT 4.5–11.86 µm / 2.2 nm = 2045–5391 — Fig. 13a 의 주황 띠 x ≈ 2×10³ – 5.4×10³ 와 맞다.
13. **Fig. 12b ↔ Fig. 13a**: 3890 Ω → σ = 20×10⁻⁶/(3890 × 7.854×10⁻¹⁵) = 6.5×10⁵ S/m. 같은 [70 nm, 0.58 nm] 인 Fig. 13a 초록 첫 점 (종횡비 ≈ 450) 판독 ≈ 0.68 MS/m ✓.
14. **실험 대비 오차**: Fig. 6b 2.5/3.183 = 0.785 (−21 %) · Fig. 7b 2/3.183 = 0.63 (−37 %) · Fig. 12b 3890/3183 = 1.222 (+22 %).
15. **DWCNT 시트 저항**: p.3 정의 Rsh = ρL·dcnt 를 그대로 쓰면 13.9 × 2.2 = 30.6 Ω/□ > SWCNT 22 Ω/□ (§14 참조).
16. **가우시안 꼬리**: μ(D) 0.5 · σ 0.1 → P(D < 0.34) = Φ(−1.6) ≈ 5.5 %. μ(Lc) 60 · σ 30 → P(Lc < 0) = Φ(−2) ≈ 2.3 %. 절단 여부는 원문에 없다.

## 4. 모형 & 방법 — 같은 계산을 흉내 낼 때 필요한 조건 전부

### 4a. 단일 접합 — 2D 전송선 모형 (PDF p.2 = 1193 · Fig. 1)
- 도식 (Fig. 1): 아래 관 1 (Rsh1) 로 x = 0 에서 들어온 전류가 겹침 구간 0 ≤ x ≤ Lc 에서 갭 D 를 건너 위 관 2 (Rsh2) 로 옮겨 가고, x = Lc 에서 나간다. V1(x = 0) = V0 · V2(x = Lc) = 0 · 폭 w · 전류 밀도 Jc(x) · 관 전류 I1(x), I2(x).
- 정규화: x̄ = x/Lc · I0 = wV0/(Rsh1·Lc) · V0 = V1(x = 0) · ρ0 = V0·w·L/I0 (인쇄에는 'L' — Lc 로 읽힌다) · J̄c = Jc·Lc·w/I0 · R̄sh2 = Rsh2/Rsh1 · ρ̄c = ρc/ρ0 · V̄g = V̄1 − V̄2.
- 지배 방정식 (Eq. 1a–1c):
  - ∂²V̄1/∂x̄² = J̄c(x̄)
  - ∂²V̄g/∂x̄² = (1 + R̄sh2)·J̄c(x̄)
  - ρ̄c·∂²Ī1/∂x̄² + (∂ρ̄c/∂x̄)(∂Ī1/∂x̄) − (1 + R̄sh2)·Ī1 + α·R̄sh2 = 0
- 경계 조건 (Eq. 2a–2c): V̄1(0) = 1 · V̄1′(0) = −α · V̄1(1) = V̄g(1) · V̄g′(0) = −α · V̄g′(1) = α·R̄sh2 · Ī1(0) = α · Ī1(1) = 0. 미지 상수 α = Itot/I0.
- 접촉 저항 (Eq. 3): **Rc = V0/Itot = Rsh1·Lc/(α·weff)**.
- 수치 해법 (격자 · 반복 · 수렴 판정) · 코드: [미확인 — 원문에 없음].

### 4b. 국소 터널 전류 — Simmons (PDF p.3 = 1194 · Fig. 3)
- 가정: 절연막이 충분히 얇아 전하 포획을 무시하고 (ref 41), 두께가 균일하다. 슈뢰딩거–푸아송 자기일관 모형 (ref 42, 43) 은 쓰지 않는다. 공간 전하는 "around or larger than 1 V in a 1 nm gap" 에서만 중요하다고 본다.
- Eq. 4: J̄c(x̄) = B·[φ̄I·e^(−AΔȳ√φ̄I) − (φ̄I + V̄g)·e^(−AΔȳ√(φ̄I + V̄g))].
  - A = 1.025·√(eV0[eV])·D[Å]
  - B = 615·L²[µm]·Rsh1[Ω/square] / (D²[Å]·(ȳ2 − ȳ1)²)
  - Δȳ = ȳ2 − ȳ1
- φ̄I = φ̄0 − (ȳ1 + ȳ2)·V̄g/2 − (1.15λ̄/Δȳ)·ln[ȳ2(1 − ȳ1)/(ȳ1(1 − ȳ2))].
- V̄g ≤ φ̄0 일 때: ȳ1 = 1.2λ̄/φ̄0 · ȳ2 = 1 − 9.2λ̄/(3φ̄0 + 4λ̄ − 2V̄g) + ȳ1.
- V̄g > φ̄0 일 때: ȳ1 = 1.2λ̄/φ̄0 · ȳ2 = (φ̄ − 5.6λ̄)/V̄g. 분자 φ̄ 의 아래첨자 '0' 은 쪽 그림에서 확인하지 못했다.
- φ̄0 = φ0/(eV0) · φ0 = W − χ.
- λ̄ (영상력 매개변수) 의 정의 · 갭 유전율 값: [미확인 — 원문에 없음].
- 국소 ρ̄c(x̄) = V̄g(x̄)/J̄c(x̄) 를 Eq. 1 에 넣어 자기일관으로 푼다.
- 값: 'CNT-vacuum-CNT' · ρL = 20 kΩ/µm (ref 44) · Rsh1 = Rsh2 = ρL·dcnt · W1 = W2 = 4.5 eV (ref 45) · χ = 0.

### 4c. 횡방향 — 유효 폭 (PDF p.2–3 · Fig. 2)
- 원통 두 개가 z = 0 에서 가장 가깝다 (d(z = 0) = Dgap). 바깥으로 갈수록 갭이 커져 Jc(z) 가 줄어든다.
- Iztot = ∫₋R^R Jc(z)dz (R = dcnt/2) · weff = Iztot/Jz0 (Jz0 = z = 0 의 전류 밀도) → weff < dcnt.
- 저자 주석: "the effective width is relevant only to the contact region and does not influence the intrinsic resistivity or sheet resistance of the CNT itself" (PDF p.3).
- weff 의 수치 · 횡방향 갭 꼴 d(z) 의 식: [미확인].
- Fig. 2 도식 글자: 위 관 'W = 4.5 eV, V2 = 0V' · 아래 관 'W = 4.5 eV, V1 = 1V' [인쇄 Fig. 2].

### 4d. 거시 섬유 — 저항망 (PDF p.3–4 · Fig. 4e)
- 정렬 섬유 (SEM: Fig. 4a–d · ref 1, 8, 46). 관 하나는 같은 직렬 경로의 **좌우 두 이웃과만** 연결된다. 이유: 갭이 Å 단위로만 커져도 터널 저항이 수 decade 커진다 (ref 29, 36, 42, 43, 47).
- 경로 사이에는 병렬 회로 (Fig. 4e). 저자는 습식 방사에서 CNT 가 피브릴로 뭉치고 피브릴이 섬유를 이룬다는 선행 결과 (ref 1, 6) 와 맞는 가정이라 본다.
- Eq. 5: R_l = Σ_{i=2}^{n} (1/σCNT)·[(lCNT1 − Lc1)/A1 + (lCNTi − Lc(i−1) − Lci)/Ai] + Σ_{i=1}^{n−1} Rci, Ai = (π/4)di². 인쇄된 꼴에서는 첫 관 항이 합 기호 안에 있다 (§14).
- Eq. 6: LCNF = Σ_{i=1}^{n−1} (lCNTi + lCNT(i+1) − Lci) (인쇄 그대로 · §14).
- Eq. 7: 1/RCNF = Σ_{i=1}^{N/⟨n⟩} 1/R_li.
- Eq. 8: N = MCNF/mCNT = ρmCNF·V/(ρmCNT·v) → N = 3.2×10⁵.

### 4e. 통계 표본 (PDF p.4 · 6–8)
- 기하 변수는 섬유 안에서 무작위이므로 가우시안 f(x) = (1/(σ√(2π)))·e^(−(x−μ)²/2σ²) 를 따른다고 가정하고 난수로 만든다.
- Fig. 5: Lc 500 개, μ = 100 nm, σ = 10 nm (예시).
- Fig. 6: Lc 500 개 · μ(Lc) 60 / 80 / 100 · σ(Lc) 10 / 20 / 30 nm · D = 0.5 nm · μ(lCNT) = 0.4 µm.
- Fig. 7: D 500 개 · μ(D) 0.5 / 0.6 / 0.7 · σ 0.05 / 0.1 nm · Lc = 70 nm · lCNT 동일.
- Fig. 10: Rsh1 · Rsh2 500 개 · μ 22 · σ 1 Ω/□ · D 0.5 nm · Lc 0.07 µm · lCNT 0.4 µm.
- Fig. 12: Lc · D · lCNT 를 동시에 정규 분포로 · 표본 300.
- Fig. 13: 점마다 표본 300 · 오차 막대 = 표준편차.
- "All distributions in calculating Figures 6-11 were considered under conditions wherein only a single variable was altered while all other factors remained constant" (PDF p.8).
- 난수 씨앗 · 절단 · '분포 꼭대기' 를 정하는 방법 (KDE 대역폭 · 히스토그램 bin): [미확인].

### 4f. 실험 비교 자료
- RCNF(experiment) = 3183 Ω (ref 8, 49 인용 · §3e-4 산술). Tsentalovich et al. (ref 8) 의 SWCNT · DWCNT 섬유 전도도 대 종횡비 (Fig. 13a 빨강 원 · 파랑 네모).
- 실험 측정 조건 (온도 · 4 단자 여부 · 섬유 치수): [미확인 — ref 8 원문을 보지 않았고 이 논문에 없다].

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5.1 접합 모형 도식 (`Fig. 1` · `Fig. 2` · `Fig. 3` · PDF p.2–3)
- **Fig. 1 (본 것)**: 파란 두 관이 노란 겹침 구간 (길이 Lc) 에서 갭 D 를 두고 평행하게 놓였다. 화살표가 아래 관에서 위 관으로 갭을 건넌다. 화살표는 양 끝 (x = 0 · x = Lc) 가까이 촘촘하고 가운데는 성기다 — 전류 몰림을 그린 것이다. 글자: V1(x = 0) = V0 · x = 0 · V2(x = Lc) = 0 · x = Lc · I1(x) · I2(x) · Jc(x) · Rsh1 · Rsh2 · w · D.
- **Fig. 2 (본 것)**: 같은 지름 dcnt 의 두 원이 위아래로 거의 닿아 있다. 갭 d(z = 0) = Dgap · z = ±dcnt/2 · Jc 화살표. 원 안에 'W = 4.5 eV, V2 = 0V' (위) · 'W = 4.5 eV, V1 = 1V' (아래).
- **Fig. 3 (본 것)**: 에너지 도식. 갭 장벽 φI (영상력으로 둥글어진 곡선), 오른쪽 도체 준위가 eVg(x) 만큼 어긋난다. J1(x) 위로 · J2(x) 아래로 · 알짜 Jc = J1 − J2.
- 정량 값 없음 (도식).

### 5.2 섬유 구조 · 전도 경로 (`Fig. 4` · PDF p.3–4)
- **Fig. 4a,b (본 것 · Behabtu, ref 1)**: 축 방향으로 정렬된 CNT 다발. 'A' 고배율 · 'B' 저배율 · 축척 막대 1 µm.
- **Fig. 4c (Lekawa-Raus, ref 46)**: ×5,000 · 1 µm 막대 · 정렬된 다발 섬유.
- **Fig. 4d (Tsentalovich, ref 8)**: 섬유 단면 · 5 µm 막대. 단면 지름 ≈ 20 µm [판독: 막대 길이의 ≈ 4 배 · ± 30 %] — 모형 섬유 DCNF = 0.1 µm 보다 지름이 ≈ 200 배 크다 [카드 산술].
- **Fig. 4e (도식)**: 주황 원기둥 (섬유) 안에 파란 CNT 가 엇갈려 이어진 'Single Electrical Path'. 갭 D1–D5 (노랑) · 겹침 Lc1–Lc4 · 관 길이 lCNT1–lCNT4 · 섬유 길이 LCNF. 위쪽에 경로 밖의 다른 겹침 한 쌍도 그려져 있다 (다른 병렬 경로).

### 5.3 표본 예시 (`Fig. 5` · PDF p.4)
- **관측 (본 것)**: x = Lc [µm], 눈금 0.08 · 0.10 · 0.12. y = Counts (눈금 숫자 없음). 히스토그램은 ≈ 0.072 – 0.130 µm 에 걸친다 [판독 ± 0.002]. 빨간 가우시안 곡선 꼭대기 = 0.10 µm. 최고 막대는 0.096 · 0.100 µm 부근에서 곡선보다 높고, 0.098 · 0.116 부근에 곡선보다 낮은 막대가 있다 (500 개 표본 요동). 표본 범위는 μ ± ≈ 3σ 다.

### 5.4 겹침 Lc 분포 → Rc · RCNF 분포 (`Fig. 6` · PDF p.5–7)
조건: D = 0.5 nm · μ(lCNT) = 0.4 µm · σ(Lc) = 10 / 20 / 30 nm (파랑 / 주황 / 초록 · 선 = KDE). 왼쪽 Rc [kΩ] 로그 축 (10² · 10³ 표시) · 오른쪽 RCNF [kΩ] 선형 2.00–3.50.

| 패널 | 판독 (± 로그 10 % · 선형 ± 0.03 kΩ) |
|---|---|
| 6a μ(Lc) 60 · Rc | 파랑 꼭대기 ≈ 73 kΩ (막대 ≈ 78 개) · 주황 KDE ≈ 68 kΩ (≈ 37) · 초록 ≈ 65 kΩ (≈ 27) · 왼쪽 끝 ≈ 44 kΩ · 초록 꼬리 ≈ 10³ kΩ 까지 |
| 6b μ(Lc) 60 · RCNF | 파랑 막대 ≈ 2.45–2.52 (≈ 85), KDE 꼭대기 ≈ 2.52 (≈ 67) · 파랑 범위 ≈ 2.33–2.75 · 주황 · 초록 KDE 는 ≈ 15–16 개 높이로 거의 평평하게 축 전체 (2.0–3.5) 에 걸친다 · 초록 막대 ≈ 2.15–3.25 |
| 6c μ(Lc) 80 · Rc | 파랑 ≈ 59 kΩ (≈ 77) · 주황 ≈ 57 (≈ 38) · 초록 ≈ 54 (≈ 28) · 왼쪽 끝 ≈ 44 |
| 6d μ(Lc) 80 · RCNF | 파랑 꼭대기 ≈ 2.37 (막대 ≈ 90 · KDE ≈ 73) · 범위 ≈ 2.2–2.55 · 주황 ≈ 2.38 (≈ 38) · 초록 ≈ 2.35 (≈ 22) · 초록 범위 ≈ 2.0–3.35 |
| 6e μ(Lc) 100 · Rc | 파랑 ≈ 51 kΩ (≈ 80) · 주황 ≈ 51 (≈ 40) · 초록 ≈ 50 (≈ 26) · 꼬리 ≈ 3×10² kΩ |
| 6f μ(Lc) 100 · RCNF | 파랑 꼭대기 ≈ 2.29 (막대 ≈ 77 · KDE ≈ 68) · 범위 ≈ 2.15–2.45 · 주황 ≈ 2.30 (≈ 39) · 초록 ≈ 2.28 (≈ 22) · 외톨이 ≈ 3.25 |

- **관측 (저자 문장)**: "Both single contact resistance Rc and CNT fiber resistance RCNF show right-skewed distributions" · σ 가 크면 분포가 넓어지고 오른쪽으로 끌리는 정도가 RCNF 에서 더 크다 (PDF p.6). μ(Lc) 60 → 100 에서 Rc 꼭대기가 작아지고 RCNF 꼭대기는 "around 2.5 kΩ to 2.3 kΩ" (PDF p.7).
- **저자 해석**: Rc 감소는 "due to larger contact area at the CNT-CNT junction" · RCNF 의 오른쪽 끌림은 "since the RCNF is an effective sum of the Rc" (PDF p.7).
- **우리 판독 주석**: 6b 의 주황 · 초록 KDE 가 막대 높이 (≈ 25–30) 보다 훨씬 낮고 평평하다. 6d · 6f 와 모양이 달라 KDE 대역폭이 패널마다 다른 것으로 보인다 (원문 설명 없음). Rc 꼭대기 (73 / 59 / 51) 는 Fig. 8a 의 Lc 60 / 80 / 100 (≈ 75 / 60 / 52) 과 맞지만, RCNF (2.5 / 2.37 / 2.3) 는 Fig. 8c (≈ 0.95 / 0.89 / 0.87) 와 ≈ 2.6 배 다르다 (§3d).

### 5.5 갭 D 분포 → Rc · RCNF 분포 (`Fig. 7` · PDF p.5 · 7)
조건: Lc = 70 nm · lCNT 동일 · D 500 개 · μ(D) 0.5 / 0.6 / 0.7 nm (파랑 / 주황 / 초록).

| 패널 | 판독 (로그 축 · ± 0.1 decade) |
|---|---|
| 7a σ(D) 0.05 · Rc | 파랑 KDE 꼭대기 ≈ 55 kΩ (≈ 113 개) · 범위 ≈ 20–600 kΩ · 주황 ≈ 350 kΩ (≈ 86) · 범위 ≈ 10²–10⁴ · 초록 ≈ 2.7×10³ kΩ (≈ 81) · 범위 ≈ 3×10² – 5×10⁴ kΩ |
| 7b σ(D) 0.05 · RCNF | 파랑 첫 막대 ≈ 2.2 kΩ (≈ 305 개) · 범위 ≈ 2–6 kΩ · 주황 KDE ≈ 4 kΩ (≈ 93) · 범위 ≈ 2–50 · 초록 ≈ 25–35 kΩ (≈ 60) · 범위 ≈ 3–600 kΩ · 축 왼쪽 끝 ≈ 1.8 kΩ |
| 7c σ(D) 0.1 · Rc | 파랑 첫 막대 ≈ 15–20 kΩ (≈ 85), KDE ≈ 30–40 kΩ (≈ 74) · 주황 ≈ 2–4×10² kΩ (≈ 47) · 초록 ≈ 2–3×10³ kΩ (≈ 42) · 꼬리 ≈ 3×10⁵ kΩ |
| 7d σ(D) 0.1 · RCNF | 파랑 첫 막대 ≈ 2.2 kΩ (≈ 222) · KDE ≈ 2.3 (≈ 160) · 주황 ≈ 3 kΩ (≈ 68) · 초록 ≈ 8–200 kΩ 에 넓게 (≈ 35) · 꼬리 ≈ 10⁴ kΩ |

- **관측 (저자)**: Rc 분포는 "an approximate log-normal distribution" · RCNF 분포는 "more compact" · μ(D) 0.5 → 0.7 에서 꼭대기가 높은 쪽으로 옮겨 간다 · σ 가 크면 범위가 넓어지고 μ 간 겹침이 커진다 · 갭 변화가 겹침 변화보다 꼭대기 이동 · 산포가 "more obvious" (PDF p.7).
- **방법 고지 (저자)**: "The values of gap distance in our calculations are chosen such that the overall fiber resistance is close to the experimental measurements" (PDF p.7) — 갭은 맞춤 변수다.
- **우리 판독 주석**: 7b 의 μ(D) = 0.7 RCNF 는 ≈ 3 → 600 kΩ (2 decade) 에 퍼진다. 섬유 한 개가 3.2×10⁵ 개 관 · ≈ 5000 경로 · 경로당 ≈ 60 접합을 평균하는 구조라면, 접합을 섬유 안에서 독립 표본했을 때 이런 폭이 나올 수 없다 (Fig. 12 의 ± 0.7 % 와 대조). Fig. 6–7 은 '섬유 한 개 = 한 표본값을 모든 접합에 줌' 으로 보인다 (우리 추론 · 원문 명시 없음). 본문의 Fig. 7b 범위 "from 2 kΩ to 10⁶ kΩ" (위첨자 확인 · 메인 세션 12-01) 는 μ(D) 0.5 계열 (≈ 2–6 kΩ) 과도, 축 끝 (≈ 600 kΩ) 과도 맞지 않는다.

### 5.6 실험 대조 (PDF p.7–8)
- 저자: μ(Lc) = 60 nm · D = 0.5 nm (Fig. 6b) 또는 μ(D) = 0.5 nm · Lc = 70 nm (Fig. 7b) 가 RCNF(experiment) = 3183 Ω 에 "the closest" (lCNT 0.4 µm). 그 분포는 각각 2.25–3.25 kΩ (꼭대기 ∼2.5 kΩ) · 2 kΩ – 10⁶ kΩ (위첨자 확인 · 꼭대기 ∼2 kΩ).
- 저자 해석: "These distributions clarify the influence of uncertainties of intrinsic CNT properties on the range of variations on the macroscopic fiber resistance."
- 우리: 3183 Ω 은 측정 저항이 아니라 σCNF 환산값이다 (§3e-4). '가장 가까움' 도 −21 % · −37 % 다 (§3e-14).

### 5.7 분포 꼭대기의 Lc · D 의존 (`Fig. 8` · PDF p.5 · 8)
네 패널 모두 y 로그 · 삼각형 = D 계열 (8a, c) · 원 = Lc 계열 (8b, d). 값은 §3b · §3c 표.

| 패널 | 판독 특징점 |
|---|---|
| 8a Rc 대 μ(Lc) | 모든 D 에서 단조 감소 · D 0.5 는 Lc ≳ 150 nm 에서 ≈ 43–44 kΩ 로 포화 · D ≥ 0.7 은 200 nm 까지 거의 1/Lc · 교차 없음 · 5 곡선 간격 ≈ 0.8–0.9 decade |
| 8b Rc 대 μ(D) | 5 곡선 모두 거의 직선 (로그–선형) · Lc 50: 0.5 → 0.9 에서 ≈ 88 → 2.0×10⁵ (3.36 decade) · Lc 200: ≈ 45 → 4.9×10⁴ (3.04 decade) · Lc 200 (자홍) 이 언제나 가장 낮다 · Lc 70: 0.5 ≈ 68 · 0.6 ≈ 400 · 0.7 ≈ 2.7×10³ · 0.8 ≈ 1.9×10⁴ · 0.9 ≈ 1.4×10⁵ |
| 8c RCNF 대 μ(Lc) | 모든 D 에서 U 자 · 최소 ≈ 0.87 kΩ @ 90–100 nm (D 0.5) · ≈ 3.7 @ 120 (0.6) · ≈ 23 @ 120–150 (0.7) · ≈ 170 @ 120–150 (0.8) · ≈ 1.29×10³ @ 150 (0.9) · Lc 200 에서 D 0.5 는 1.35 kΩ (최소의 1.55 배) · D 0.9 는 1.5×10³ (1.16 배) |
| 8d RCNF 대 μ(D) | Lc 50: 0.5 ≈ 1.05 · 0.6 ≈ 5.3 · 0.7 ≈ 35 · 0.8 ≈ 265 · 0.9 ≈ 2.0×10³ kΩ (0.1 nm 당 0.70 · 0.82 · 0.88 · 0.88 decade) · D 0.5 에서는 Lc 200 (자홍 ≈ 1.35) 이 가장 높고, D 0.9 에서는 Lc 50 (파랑) 이 가장 높다 — 곡선 순서가 바뀐다 (0.55 부근 교차) |

- **관측 (저자)**: Rc 는 Lc ↑ 에 감소 · D ↑ 에 증가. RCNF 는 작은 μ(Lc) 에서는 같은 경향이나 "when μ(Lc) ≳ 100−150 nm, ... increases as Lc increases". 이 경향은 작은 D 에서 먼저 시작된다. RCNF 는 Lc 보다 D 에 더 민감하다. μ(D) > 0.7 nm 에서 D 의존이 더 세다 (PDF p.8).
- **저자 해석 (인과)**: Rc 감소는 "because the local voltage drop across the contact interface decreases and the total current in the contact structure increases with Lc" (ref 19). RCNF 증가는 "as the number of CNTs along the electrical path increases significantly per unit length which in turn increases the number of contacts". 작은 D 에서 먼저 나타나는 이유는 그때 Rc 가 작고 "relatively less sensitive to Lc" 라 접합 수 증가가 쉽게 이기기 때문이다. Lc < 150 nm 에서는 "the reduction in contact resistance ... becomes the dominant factor".
- **우리 산술**: §3e-10 · 11 — 최소 위치와 절대값이 Eq. 5–8 + 사슬식으로 재현된다. 8d 의 '0.7 nm 이후 더 센 의존' 은 0.1 nm 당 0.82 → 0.88 decade 로 차이가 작다. 작은 D 에서 곡선이 눕는 것은 겹치지 않은 관 저항 (D 0.5 · Lc 70 에서 경로 저항의 ≈ 18 %) 이 바닥으로 작용하기 때문으로 읽힌다 [카드 산술: 0.83 / 4.69 MΩ].
- 8a · 8c 의 '분포 꼭대기' 를 만든 분포의 σ: [미확인].

### 5.8 섬유 밀도와 경로 수 (`Fig. 9` · PDF p.6 · 8)
| 패널 | 판독 (선형 축 · 9a ± 50 · 9b ± 0.02 kΩ) |
|---|---|
| 9a 경로 수 대 ρmCNF (1.1–1.7 g/cm³) | 모두 원점을 지나는 직선 (∝ ρ) · Lc 50: 4420 → 6840 · 70: 4200 → 6500 · 90: 3940 → 6100 · 100: 3820 → 5920 · 150: 3200 → 4940 · 교차 없음 · Lc 가 길수록 낮다 |
| 9b RCNF 대 ρmCNF | 모두 ∝ 1/ρ (ρ·R ≈ 일정 ± 1 %) · μ(Lc) 50: 2.54 → 1.65 kΩ · 70: 2.40 → 1.56 · 90: ≈ 2.31 → 1.50 · 100: 2.25 → 1.46 · **150: 1.73 → 1.12 (언제나 가장 낮다)** |

- **관측 · 해석 (저자)**: "When the mass density ρmCNF of the CNT fiber increases, the CNT fiber resistance reduces, which is attributed to the increase of parallel conduction paths" — 조건 "for fixed contact length Lc = 0.07 μm, gap distance D = 0.5 nm and CNT length lCNT = 0.4 μm" (PDF p.8). 그런데 그림은 Lc 50–150 nm 를 훑는다 (§14). 덧붙여 "the free space volume within the CNT fiber contributes to its mass density but is unrelated to the gap distance for tunneling contact".
- **우리 산술**: 9a 는 §3e-3 으로 ± 1 % 재현된다. **9b 는 일정 밀도에서 μ(Lc) = 150 nm 가 가장 낮은 저항**을 준다. 같은 D = 0.5 · lCNT 0.4 인 Fig. 8c (Lc 100 ≈ 0.87 → 150 ≈ 1.0 kΩ, 증가) 와 반대 방향이고, 초록 · 결론의 '역설' 주장과도 어긋난다 (§10). 9b 의 경로 저항 (R × 경로 수) 은 Lc 50 → 150 에서 ≈ 11.3 → 5.5 MΩ 으로 반이 된다. 이는 Rc 비 ≈ 3.1 을 뜻해 Fig. 8a 의 D 0.5 비 (85/44 ≈ 1.9) 와 맞지 않는다 [카드 산술].

### 5.9 시트 저항 산포 · 의존 (`Fig. 10` · `Fig. 11` · PDF p.6 · 8)
| 패널 | 판독 |
|---|---|
| 10a Rc 분포 (Rsh 22 ± 1) | 범위 ≈ 15.5–18.5 kΩ · 꼭대기 ≈ 17.0–17.1 kΩ (막대 ≈ 65 · KDE ≈ 63) · 15.6 kΩ 에 작은 혹 (≈ 3) |
| 10b RCNF 분포 | 범위 ≈ 1872–1912 Ω · 꼭대기 ≈ 1891 Ω (막대 ≈ 66 · KDE ≈ 62) |
| 11a Rc 대 D (Rsh 쌍 5 개) | 0.5 ≈ 13–19 · 0.6 ≈ 75–105 · 0.7 ≈ 480–720 · 0.8 ≈ 3.5–5.3×10³ · 0.9 ≈ 2.7–4.2×10⁴ kΩ · 쌍 간 ± ≈ 20 % · 5 선 평행 (교차 없음) · 0.1 nm 당 ≈ 5.5 → 7.8 배 |
| 11b Rc 대 Rsh1 (18–26) | 거의 평평 · D 0.5 ≈ 16–18 (Rsh1 = 20 에서 ≈ 15.5 로 꺼짐) · 0.6 ≈ 88–100 · 0.7 ≈ 600–700 · 0.8 ≈ 4.4–5.0×10³ · 0.9 ≈ 3.3–3.7×10⁴ kΩ · 모든 D 에서 Rsh1 = 20 에 같은 꺼짐 |
| 11c RCNF 대 μ(D) | 0.5 ≈ 1.9 · 0.6 ≈ 2.6–2.9 · 0.7 ≈ 8–10 · 0.8 ≈ 48–62 · 0.9 ≈ 350–450 kΩ · 0.5–0.6 에서 꺾임 (아래로 눕는 바닥 ≈ 1.9 kΩ) |
| 11d RCNF 대 μ(Rsh1) | 평평 · 0.5 ≈ 1.9 · 0.6 ≈ 2.7–2.8 · 0.7 ≈ 8.2–9.3 · 0.8 ≈ 49–58 · 0.9 ≈ 370–420 kΩ · Rsh1 = 20 에서 같은 꺼짐 |

- **관측 (저자)**: "contact resistance Rc ranges from 16 kΩ to 18 kΩ and the CNT fiber resistance RCNF spans from 1880 Ω to 1900 Ω as the sheet resistance varies from 20 to 24 Ω/square" · "the impact of sheet resistance on these values is minimal compared to the influence of the gap distance D and contact length Lc" (PDF p.8).
- **저자 해석 (추론)**: "the impact of deformations and deviations from the ideal plane can be considered minimal ... due to the limited influence of sheet resistance".
- **우리 판독 주석**: 11b · 11d 의 Rsh1 = 20 꺼짐은 그 점의 짝 Rsh2 = 18 (가장 낮은 Rsh2 · 11a 범례) 때문으로 읽힌다. 따라서 x 축은 '쌍' 을 따라간다 (원문 설명 없음). Rc 의 D 의존 기울기는 Fig. 8b 와 같은데 절대값은 ≈ 4 배 낮다 (11a 0.9 nm ≈ 3.5×10⁴ vs 8b Lc 70 ≈ 1.4×10⁵) — 곱셈 상수 차이다. 11c 의 RCNF 는 8d 보다 큰 D 에서 3–4 배 낮고 D = 0.5 에서는 2 배 높다 (§14a 표에는 이 짝 행이 없다 — 이 주석이 그 기록이다). Fig. 11 의 Lc: [미확인].

### 5.10 세 변수 동시 표본 (`Fig. 12` · PDF p.6 · 8)
위 줄: σ(Lc) 5 nm · σ(D) 0.025 nm · σ(lCNT) 10 nm. 아래 줄: σ(Lc) 10 · σ(D) 0.05 · σ(lCNT) 20 nm. 왼쪽 열: μ(Lc) 60 · μ(D) 0.6 · μ(lCNT) 450 nm. 오른쪽 열: μ(Lc) 70 · μ(D) 0.58 · μ(lCNT) 500 nm. 표본 300.

| 패널 | 판독 (선형 축 · ± 1 Ω) | 인쇄 꼭대기 |
|---|---|---|
| 12a | 범위 ≈ 6176–6204 Ω (± 0.23 %) · 최고 막대 ≈ 6189 Ω (22 개) · 둘째 무리 ≈ 6186 · 6196 | 6190 Ω |
| 12b | 범위 ≈ 3882–3900 Ω (오른쪽 끝 3900 에 3 개 — 축 밖으로 잘렸을 수 있음) · 최고 ≈ 3892–3893 Ω (21) | 3890 Ω |
| 12c | 범위 ≈ 8945–9052 Ω (± 0.6 %) · 최고 ≈ 9001 Ω (20) · 8957 에 외톨이 무리 (8) | 9000 Ω |
| 12d | 범위 ≈ 5518–5590 Ω (± 0.65 %) · 최고 막대 ≈ 5549 Ω (19) · 5555–5562 에 17–18 막대 | 5560 Ω |

- **관측 (저자)**: 분포가 정규 분포와 비슷하다. (b) 가 3183 Ω 에 가장 가깝다. μ(D) 증가 → 저항 급증 (Fig. 8c, d 와 일치). σ 증가 → 저항 증가. 꼭대기가 6190 → 9000 Ω, 3890 → 5560 Ω 으로 오른다 (PDF p.8).
- **저자 해석**: σ 효과는 "because the contact resistance has a large dependence on gap distance D especially when D is large with a larger spread of distributions". lCNT 분포 변화가 섬유 속 CNT 개수를 바꿔 분포를 바꾼다.
- **우리 산술**: σ 효과의 크기 (× 1.43–1.45) 는 직렬 산술 평균의 Jensen 인자로 ≈ 1.40 재현된다 (§3e-9). 절대값은 Fig. 8 기반 근사의 ≈ 1.4 배다 (12a 근사 ≈ 4.4 kΩ · 12b ≈ 2.7 kΩ) — 분포 σ · 밀도 설정이 적혀 있지 않아 더 가르지 못한다. 분포 폭이 ± 0.2–0.7 % 로 좁은 것은 접합 ≈ 1.4×10⁵ 개 (≈ 46–51 × ≈ 5,600 경로) 의 평균화로 설명된다 [카드 산술: ⟨n⟩ = (20000 − Lc)/(l − Lc) · 경로 수].

### 5.11 종횡비 스케일링 · DWCNT 대 SWCNT (`Fig. 13` · `Table 1` · PDF p.7–9)
**Fig. 13a** (x = CNT Aspect ratio 로그 5e2 – 1e4 · y = Electrical Conductivity [MS/m] 로그 10⁰ · 10¹). 삼각형 = SWCNT 이론 (주황 [70 nm, 0.57 nm] · 초록 [70, 0.58] · 파랑 [70, 0.62]). 별 = DWCNT 이론 (회색 [200, 0.68] · 갈색 [700, 0.68] · 빨강 [400, 0.62] · 분홍 [200, 0.58] · 보라 [300, 0.56]). 빨간 원 = SWCNT 실험 · 파란 네모 = DWCNT 실험. 실선 = 실험 맞춤선. 하늘 띠 = SWCNT 이론 범위 · 살구 띠 = DWCNT 이론 범위.

| 계열 | 판독 (x ± 15 % · y ± 0.05 decade) |
|---|---|
| SWCNT 주황 (0.57) | 종횡비 ≈ 420 → 0.78 · 700 → 2.0 · 2000 → 5.5 · 2700 → 7.3 · 4500 → ≈ 10 MS/m |
| SWCNT 초록 (0.58) | 0.68 · 1.75 · 5.0 · 6.8 · 9.3 |
| SWCNT 파랑 (0.62) | 0.38 · 0.88 · 2.9 · 4.1 · ≈ 6.8 |
| DWCNT 회색 [200, 0.68] | 종횡비 ≈ 2045 → 0.9 · 2800 → 1.3 · 3700 → 1.65 · 5390 → 2.3 |
| DWCNT 갈색 [700, 0.68] | 2.0 · 2.8 · 3.5 · 5.4 |
| DWCNT 빨강 [400, 0.62] | 3.8 · 4.9 · 6.3 · 7.5 |
| DWCNT 분홍 [200, 0.58] | 4.6 · 5.7 · 6.8 · 8.0 |
| DWCNT 보라 [300, 0.56] | 6.6 · 7.6 · 8.9 · 10 |
| SWCNT 실험 (빨간 원) | ≈ (450, 0.8) · (1400, 2.8) · (2500, 4) · (3000, 2.3) · (4500–5000, 6–7) |
| DWCNT 실험 (파란 네모) | ≈ (2700, 4.1) · (2900, 4.9) · (4300, 6.2) · (4600, 8.2) · (5200, 3.3) |
| 맞춤선 기울기 (log–log) | SWCNT 실험 (빨강) ≈ 0.8 · DWCNT 실험 (파랑) ≈ 1.4 · SWCNT 이론 주황 ≈ 1.08 [카드 산술 ← 판독 · ± 0.2] |

DWCNT 별은 첫 자리 (≈ 2045 와 ≈ 2150) 에 두 점이 붙어 있다 — lCNT ≈ 4.5 · 4.7 µm 두 값 (Fig. 13b 에서도 같다).

**Fig. 13b** (x = μ(lCNT) [µm] 0–12 · y = ρCNF [Ω·m] 로그 10⁻⁷ · 10⁻⁶).

| 계열 | 판독 |
|---|---|
| SWCNT 파랑 (0.62) | x ≈ 0.3 → 2.8×10⁻⁶ · 0.7 → 1.1×10⁻⁶ · 1.9 → 3.3×10⁻⁷ · 2.6 → 2.4×10⁻⁷ · 4.45 → 1.5×10⁻⁷ |
| SWCNT 초록 (0.58) | 1.5×10⁻⁶ · 5.4×10⁻⁷ · 1.95×10⁻⁷ · 1.45×10⁻⁷ · 1.07×10⁻⁷ |
| SWCNT 주황 (0.57) | 1.3×10⁻⁶ · 4.7×10⁻⁷ · 1.75×10⁻⁷ · 1.35×10⁻⁷ · 1.0×10⁻⁷ |
| DWCNT 회색 | x ≈ 4.5 → 1.1×10⁻⁶ · 6.2 → 7.8×10⁻⁷ · 8.1 → 6.0×10⁻⁷ · 11.8 → 4.4×10⁻⁷ |
| DWCNT 갈색 | 5.0×10⁻⁷ · 3.5×10⁻⁷ · 2.85×10⁻⁷ · 1.85×10⁻⁷ |
| DWCNT 빨강 | 2.6×10⁻⁷ · 2.0×10⁻⁷ · 1.6×10⁻⁷ · 1.35×10⁻⁷ |
| DWCNT 분홍 | 2.2×10⁻⁷ · 1.75×10⁻⁷ · 1.47×10⁻⁷ · 1.27×10⁻⁷ |
| DWCNT 보라 | 1.5×10⁻⁷ · 1.3×10⁻⁷ · 1.12×10⁻⁷ · 0.98×10⁻⁷ |

- 13a 와 13b 는 σ = 1/ρ 로 서로 맞다 (예: 회색 4.5 µm 1.1×10⁻⁶ Ω·m ↔ 0.91 MS/m · 주황 4.45 µm 1.0×10⁻⁷ ↔ 10 MS/m) [카드 산술].
- 같은 D = 0.68 nm 에서 갈색 (Lc 700) 이 회색 (Lc 200) 보다 저항률이 ≈ 2.2–2.4 배 낮다 — 큰 D 에서는 겹침 증가가 이긴다 (Fig. 8c 의 'D 가 클수록 역설이 늦게 온다' 와 같은 방향).
- **관측 (저자)**: "The experimental conductivity values fall within the range of calculated results for various mean overlap lengths and gap distances. Both demonstrate a linear scaling with aspect ratio." (PDF p.8). ρCNF 는 μ(lCNT) 가 늘수록 크게 준다.
- **저자 해석**: DWCNT 는 같은 종횡비에서 접촉 저항이 SWCNT 보다 낮다 — "attributed to their larger traverse dimension and lower effective sheet resistance". 이 이점은 "the lower packing density" 로 일부 상쇄된다. 긴 CNT 는 "fewer CNT contact junctions per unit fiber length".
- **우리 판독 주석**: SWCNT 실험점 하나 (≈ 3000, ≈ 2.3 MS/m) 는 SWCNT 이론 띠 (그 자리 아래 경계 ≈ 4 MS/m) 아래, DWCNT 띠 안에 놓여 보인다 — 'fall within' 과 어긋날 수 있다 (판독 오차 ± 0.1 decade 안팎이라 단정하지 않는다). DWCNT 의 접촉 저항 값 자체는 어느 그림에도 없다 [미확인]. 오차 막대는 각 점의 빨간 짧은 가로 표지로 보이며 기호 크기보다 작다 — 캡션 "The standard deviation values are small compared with the conductivity values in all cases" 와 맞다.

**Table 1 (PDF 글 · 쪽 그림 p.7)**: 값은 §3a 에 옮겼다. Fig. 13 캡션: "All the other parameters follow those in Table 1." DWCNT 섬유의 질량 밀도 · Fig. 13 에 쓴 지름 (SWCNT 1 nm 인지 1.1 nm 인지): [미확인].

### 5.12 결론 · 저자 한계 (PDF p.9 = 1200)
- 주장: 모형이 "barrier height and gap permittivity, alignment, and numbers of the CNTs" 와 접촉 기하를 넣었다 · 실험과 좋은 일치 · 갭이 "the main effect" 이며 "could be associated with the alignment of the CNTs in the real manufacture" · 겹침 역설 · 긴 CNT 가 유리하다.
- 저자가 인정한 한계: 단순 평행 접촉 가정 (실제 섬유 · 고분자 복합체는 더 복잡) · 정렬 · 변형을 유효 시트 저항으로만 다룸 · TLM 은 2D 접촉의 단순 근사로 "the effects of the transverse dimension are neglected" · Simmons 식은 공간 전하 · 교환-상관 (ref 42) 을 무시 · 한 CNT 가 여러 이웃과 병렬 연결되는 효과는 "require a more careful evaluation".

## 6. 기전 종합 — 계산 결과 (관측) 와 저자 해석 · 인과 주장

| 계산에서 나온 것 (관측) | 저자 해석 · 인과 주장 | 우리 판정 |
|---|---|---|
| Rc 가 Lc ↑ 에 감소 (Fig. 8a) | "because the local voltage drop across the contact interface decreases and the total current ... increases with Lc" (PDF p.8) · "due to larger contact area" (PDF p.7) | 모형 안에서 타당하다. 다만 D 0.5 의 포화 수준 (≈ 43 kΩ) 은 ρL 20 Ω/nm 의 관 저항 (200 nm 에 ≈ 4 kΩ) 으로는 선형 TLM 에서 설명되지 않는다. 비선형 (편향 의존) ρc 나 정규화 폭 (w ↔ weff) 이 원인일 수 있으나 V0 · weff 가 없어 가를 수 없다 [미확인] |
| RCNF 가 Lc ≳ 100–150 nm 에서 증가 (Fig. 8c) | "as the number of CNTs along the electrical path increases significantly per unit length which in turn increases the number of contacts" | Fig. 8c 안에서는 §3e-10 산술로 뒷받침된다. **Fig. 9b 는 반대** (§10) |
| 역설이 작은 D 에서 먼저 | "for smaller D, CNT-CNT contact resistance is smaller and is relatively less sensitive to Lc" | Rc ∝ Lc⁻ᵐ 의 m 이 작을수록 Lc\* = m·l/(m+2) 가 작다 — 같은 결론 [카드 산술] |
| RCNF ∝ 1/ρmCNF (Fig. 9) | "attributed to the increase of parallel conduction paths" | 9a 재현 ✓. 단 ρ 1.3–1.7 은 갭 0.5 nm 와 기하적으로 함께 설 수 없다 (§3e-8) |
| Rsh 변화의 영향 작음 (Fig. 10–11) | → "the impact of deformations and deviations from the ideal plane can be considered minimal" | **논리 비약**: 변형은 지배 변수인 갭 D 를 바꾼다. Rsh 만 흔든 계산으로 '변형 영향 작음' 을 끌어낼 수 없다 |
| σ ↑ → RCNF ↑ (Fig. 12) | "because the contact resistance has a large dependence on gap distance D especially when D is large" | Jensen 효과로 크기까지 맞는다 (§3e-9) |
| σCNF 가 종횡비에 대략 선형 (Fig. 13a) | "Both demonstrate a linear scaling with aspect ratio" | 이론은 σ ∝ l/Rc 극한과 맞다. 실험 맞춤선 기울기는 SWCNT ≈ 0.8 · DWCNT ≈ 1.4 [판독] — '둘 다 선형' 은 느슨하다 |
| DWCNT 이점 | "attributed to their larger traverse dimension and lower effective sheet resistance" | DWCNT Rc 값이 원문에 없다. p.3 정의로는 DWCNT Rsh 가 더 크다 (§3e-15) — 검증 불가 |
| 갭이 주된 효과 | "could be associated with the alignment of the CNTs in the real manufacture" | 정렬은 모형에 없다 (모두 정렬 가정) — 추측 |
| 긴 CNT 가 유리 | "due to a smaller number of parallel junctions, which reveals that the presence of contact resistances is the main influence" | 본문 (p.8) 은 '단위 길이당 접합 수 감소' (직렬) 로 설명한다. 결론의 'parallel junctions' 는 표현이 어긋난다 |

## 7. 우리 DFT 대비 (comp1 / modelc) → `our_dft_baseline.md`

이 논문은 탄소 (CNT) 의 전자 터널 전도 모형이고, 우리 기준선은 Li₆PS₅Cl (comp1) · Li₅.₄PS₄.₄Cl₁.₆ (modelc) 의 이온 · 산화 · 기계 · 전자구조다. **같은 물성 축이 없다** — 값 비교는 n/a.

| 항목 | 이 논문 | 우리 | 차이 / 이유 |
|---|---|---|---|
| 대상 계 | SWCNT · DWCNT 섬유 (C) | Li₆PS₅Cl · Li₅.₄PS₄.₄Cl₁.₆ | 다른 재료 — 비교 없음 |
| 전자 전도 | 관 내부 σCNT 1.7–2×10⁷ S/m (소환) · 접합 Rc 수십 kΩ – 10⁵ kΩ (계산) | 전자 전도도 값 없음 · PBE gap 2.066 / 2.099 eV | 우리 SE 는 'wide-gap insulator' 수준으로만 말한다 (PBE 과소 · 무질서 민감). 복합 양극의 전자 경로는 탄소가 맡는다 — 이 논문은 그 탄소 접합 쪽 모형 원전이다 |
| 터널 장벽 | 진공 갭 φ0 = W − χ = 4.5 eV (χ = 0) | VBM / CBM 고유값 (예: modelc 2.445 / 4.544 eV) | 우리 고유값은 진공 준위 기준이 아니다 → 탄소–SE–탄소 장벽 높이로 쓸 수 없다. SE · PTFE 가 메운 갭의 장벽은 이 논문에도 우리 db 에도 없다 |
| Ea · D · ESW · 탄성 | 없음 | 있음 | n/a |
| 방법 | 연속체 회로 (TLM) + 반고전 터널 식 · 원자 단위 계산 0 | DFT · MLIP-MD · LOBSTER · grand-potential | 방법 축 겹침 없음 |

→ `comparison_vs_ours.md` 물성 4축 표에 넣을 점 없음. 🔧 방법 원전 블록 후보 (Rint ② 접합 저항 모형).

## 8. DFT / 계산 방법 ★

- **code / version**: [미확인 — 원문에 소프트웨어 · 언어 · 해법 언급 없음]
- **functional · vdW · pseudo · k-points · ecut · supercell · DFT+U**: 해당 없음 (전자구조 계산 0)
- **AIMD · MLIP**: 해당 없음
- **모형 사슬**: (1) 단일 접합 = 2D TLM (Eq. 1–2) + 국소 Simmons 터널 전류 (Eq. 4) 자기일관 → Rc (Eq. 3, weff 로 원통 단면 보정) · (2) 경로 = 직렬 n 관 (Eq. 5, 겹치지 않은 관 구간은 σCNT · Ai 로 계산) · (3) 섬유 = N/⟨n⟩ 병렬 (Eq. 7) · N 은 질량 밀도에서 (Eq. 8) · (4) 통계 = Lc · D · lCNT · Rsh 를 가우시안 표본 (500 또는 300) → 분포 · KDE · 꼭대기
- **'무질서' 처리**: 기하 산포를 가우시안 표본으로 · Fig. 6–11 은 한 변수만 · Fig. 12 는 세 변수 동시 · 섬유 안 접합 간 독립 여부 미기재
- **매개변수 출처**: 모두 문헌 소환 (§3a) · 갭 D 는 실험 RCNF 에 맞춰 고른 맞춤 변수
- **특이사항 · 빠진 것**: V0 · weff · λ̄ · 갭 유전율 · 분포 σ (Fig. 8–9, 11c,d) · 절단 · 수치 해법 미기재

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나) | 우리 활용 |
|---|---|---|
| 1 | 평행 부분 겹침 접합의 2D TLM 도식 (V0 → 0 · Jc(x) · Rsh1 · Rsh2 · D · Lc · w) | R_j 를 '선 접촉 + 두 관 선저항' 으로 놓는 기본 회로 — 복셀 사이 긴 접촉을 이 꼴로 쓸지 판단하는 그림 |
| 2 | 원통 두 개의 횡단면 · z = 0 최소 갭 Dgap · W = 4.5 eV · V1 = 1 V / V2 = 0 V | 원통 접촉의 유효 폭 weff 개념 · 도식의 1 V 가 계산 편향일 수 있다는 단서 (원문 미기재) |
| 3 | 국소 터널 에너지 도식 (φI · eVg · J1 − J2) | Simmons 식 변수 정의 확인용 |
| 4a–d | 정렬 CNT 섬유 SEM (Behabtu · Lekawa-Raus · Tsentalovich 단면, 단면 지름 ≈ 20 µm 판독) | '정렬 · 밀집' 가정의 근거 — 우리 VGCF 복합 양극 (무작위 배향) 과 다르다는 대조 |
| 4e | 직렬 경로 도식 (D1–D5 · Lc1–Lc4 · lCNT1–4 · LCNF) | 직렬 사슬 · 병렬 경로 망 구조 · Eq. 5–6 변수 정의 |
| 5 | Lc 500 개 가우시안 표본 (μ 100 · σ 10 nm) | 표본 예시 |
| 6a–f | μ(Lc) 60 / 80 / 100 · σ(Lc) 10 / 20 / 30 nm 에서 Rc · RCNF 분포 (D 0.5) | Rc ≈ 73 / 59 / 51 kΩ 꼭대기 · 꼬리 모양 · RCNF 값은 Fig. 8c 와 2.6 배 불일치 (§14) |
| 7a–d | μ(D) 0.5 / 0.6 / 0.7 · σ(D) 0.05 / 0.1 nm 에서 Rc · RCNF 분포 (Lc 70) | Rc 로그정규 꼴 · 갭 산포가 R_j 를 수 decade 퍼뜨림 → R_j 분포 입력 꼴 |
| 8a,b | 분포 꼭대기 Rc 대 μ(Lc) (D 0.5–0.9) · 대 μ(D) (Lc 50–200) | ★ 접촉 길이 의존 — Rc·Lc 일정 (D ≥ 0.7) vs 포화 (D 0.5) · 0.1 nm 당 ≈ 6–8 배 |
| 8c,d | 분포 꼭대기 RCNF 대 μ(Lc) · μ(D) | ★ 망 규모 역설 — 최소 ≈ 100–150 nm · Eq. 5–8 과 스스로 맞는 유일한 계열 |
| 9a,b | 경로 수 · RCNF 대 섬유 밀도 1.1–1.7 g/cm³ (Lc 50–150) | 경로 수 ∝ 밀도 (재현됨) · 9b 의 Lc 순서는 8c 의 역설과 반대 (§10) |
| 10a,b | Rsh 22 ± 1 Ω/□ 표본의 Rc (16–18 kΩ) · RCNF (1880–1900 Ω) 분포 | 관 선저항 산포 영향은 작다 · Rc 절대값은 Fig. 8 과 ≈ 4 배 불일치 |
| 11a–d | Rc · RCNF 대 D · Rsh1 (Rsh 쌍 5 개) | Rsh ± 20–40 % 에도 R_j ± 10–20 % — R_j 에서 관 저항은 2 차 변수 (진공 터널 · 1.1 nm SWCNT 조건) |
| 12a–d | Lc · D · lCNT 동시 표본 (300) 의 RCNF 분포 · σ 두 배 → 꼭대기 ×1.43–1.45 | ★ 섬유 안 접합을 독립 표본하면 분포가 ± < 1 % 로 좁아짐 · 평균은 Jensen 으로 오름 — 복셀 모형 R_j 평균화 규칙 |
| 13a | σCNF 대 종횡비 · SWCNT · DWCNT 이론 띠와 Tsentalovich 실험 | 종횡비 선형 스케일링 · 실험 대조는 갭 맞춤 (보정) |
| 13b | ρCNF 대 μ(lCNT) (13a 와 같은 자료) | 관 길이가 길면 저항률 급감 · 큰 D 에서는 긴 겹침이 유리 |
| Table 1 | SWCNT · DWCNT 매개변수 (선저항 · 밀도 · 일함수 · Lc · D · l · d · 섬유 치수) | 매개변수 출처 정리 · 단위 '[Ω nm]' · d 1 vs 1.1 불일치 주의 |

## 10. 비판 — 이 논문의 약한 곳 ★

1. **'실험과 일치' 는 보정이다.** 갭 D 를 "chosen such that the overall fiber resistance is close to the experimental measurements" (PDF p.7). D 는 0.1 nm 당 ≈ 6–8 배를 바꾸는 변수라 어떤 실험값도 맞출 수 있다. 기준 3183 Ω 은 측정 저항이 아니라 σCNF = 8×10⁵ S/m (ref 9) 를 20 µm × 0.1 µm 가상 섬유로 환산한 값이다 (§3e-4). 그 '가장 가까운' 결과도 −21 % · −37 % · +22 % 다.
2. **'일정 밀도의 겹침 역설' 을 일정 밀도 그림 (Fig. 9b) 이 지지하지 않는다.** 초록 · 결론은 "for a given constant CNF mass density" 를 명시한다. 그런데 밀도를 고정한 Fig. 9b 에서는 모든 밀도 (1.1–1.7) 에서 μ(Lc) = 150 nm 가 가장 낮은 RCNF 를 준다 (≈ 1.36 kΩ vs Lc 100 ≈ 1.77 kΩ @ ρ 1.4). 역설은 Fig. 8c 에서만 보인다. 두 그림 모두 D 0.5 · lCNT 0.4 로 적혀 있다.
3. **같은 명목 조건의 숫자가 그림마다 2–4 배 다르다** (§3d). RCNF: Fig. 6b 2.5 · Fig. 7b ∼2 · Fig. 9b · 10b ≈ 1.89 · Fig. 8c ≈ 0.92 kΩ. Rc: Fig. 6–8 ≈ 55–75 · Fig. 10–11 ≈ 17 kΩ. 원문 식으로 스스로 맞는 것은 Fig. 8 계열뿐이다. 어느 그림의 절대값을 인용하느냐에 따라 결론의 숫자가 바뀐다.
4. **식 인쇄 오류**: Eq. 6 을 인쇄된 그대로 쓰면 사슬 길이를 거의 두 배로 센다 (⟨n⟩ 28 vs 60). Fig. 9a 는 올바른 사슬식 n·l − (n − 1)·Lc = LCNF 로만 재현된다. Eq. 5 는 첫 관 항이 합 기호 안에 있고, i = n 의 Lcn 이 정의되지 않는다.
5. **기하 자기모순**: N 을 '빽빽한 꽉 찬 원기둥' 으로 계산해 부피 분율 0.72–0.83 을 썼다. 이 분율은 평균 갭 ≈ 0.09 nm 를 뜻하는데, 원문 스스로 하한을 0.34 nm (vdW) 로 두고 접합 갭으로 0.5–0.7 nm 를 쓴다 (§3e-8). 저자는 "free space volume ... is unrelated to the gap distance" 라 적었지만, 갭 0.5 nm 로 육방 배열하면 최대 ρmCNF ≈ 0.77 g/cm³ 다. Fig. 9 의 1.7 g/cm³ 는 최밀 충전 한계를 넘는다.
6. **관 저항 두 값**: TLM 의 Rsh 는 ρL = 20 Ω/nm 에서, Eq. 5 의 관 구간은 σCNT = 1.7–2×10⁷ S/m 에서 온다. 지름 1.1 nm 로 환산하면 52.6–61.9 Ω/nm 로 2.6–3.1 배 다르다 (§3e-5).
7. **핵심 입력이 빠졌다**: 계산 편향 V0 (Simmons 는 비선형이라 Rc 가 편향에 따라 변한다) · weff 수치 · λ̄ 정의 · 갭 유전율 · Fig. 8–9 의 분포 σ · 가우시안 절단. 재현이 불가능하다. Fig. 2 도식의 V1 = 1 V 를 계산 편향으로 썼다면, 저자 스스로 공간 전하가 중요해진다고 한 경계 ("around or larger than 1 V in a 1 nm gap") 에 서 있고, 실제 섬유의 접합당 전압 (경로당 ≈ 60 접합) 과도 동떨어진 비선형 영역이다.
8. **통계 처리의 모호함**: Fig. 6–7 의 RCNF 분포 폭 (수 decade) 은 섬유 한 개 안 수만 개 접합의 독립 표본으로는 나올 수 없다. 사실상 '섬유 전체에 접합 값 하나' 를 넣은 민감도 사상이다. Fig. 12 만 진짜 망 평균이다. 이 차이를 밝히지 않아 'statistical analysis' 의 뜻이 그림마다 다르다.
9. **가우시안 꼬리**: μ(Lc) 60 · σ 30 은 2.3 % 가 Lc < 0 · μ(D) 0.5 · σ 0.1 은 5.5 % 가 D < 0.34 nm (원문 하한 아래) 다. 절단했는지 밝히지 않았다.
10. **망 위상이 1 차원 사슬 다발**이다. 이웃 두 개 · 경로 간 전류 나눔 없음 · 교차 접합 없음. 실제 섬유 (Fig. 4d 지름 ≈ 20 µm) 와 무작위 망에는 다중 이웃 · 우회 경로가 있다 (저자도 인정). 모형 섬유 지름 0.1 µm 는 피브릴 크기다. '거시' 는 전도도가 크기 불변이라는 가정으로 얻은 것이다.
11. **결론의 과장**: "alignment" · "gap permittivity" 를 모형에 넣었다고 쓰지만, 정렬은 고정 가정이고 유전율 값은 없다. "deformations ... minimal" 은 Rsh 만 흔든 결과에서 끌어낸 것이다 (변형 → 갭 변화를 무시). 결론의 "the effects of the transverse dimension are neglected" 는 본문의 weff 처리 (p.2–3) 와 맞지 않는다.
12. **DWCNT 주장 미검증**: DWCNT 의 낮은 접촉 저항을 말하지만 그 Rc 값이 없다. p.3 정의 Rsh = ρL·dcnt 로는 DWCNT 시트 저항이 더 크다 (30.6 vs 22 Ω/□).

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독

- **논문**: 가우시안 난수 표본 (500 · 300) → 히스토그램 + KDE (Fig. 6, 7, 10) → '분포 꼭대기' (KDE 최대로 보임 · 정의 미기재) 를 변수 대비 그림 (Fig. 8, 9, 11) 으로. Fig. 5 는 히스토그램 위에 가우시안 f(x) 곡선. Fig. 13 은 점마다 표본 300 의 표준편차를 오차 막대로. 로그 축은 "Due to the large variations in resistance values" 때문에 쓴다 (PDF p.7).
- **우리 (이 digest)**: 첨부 크롭 13 장을 눈으로 판독했다 (로그 축 ± 0.05 decade · 선형 축 ± 10 % 눈금). 원문 식 · 값만으로 검산했다 (§3e). (a) N · 경로 수 재현 (Fig. 9a ± 1 %) · (b) Fig. 8c 절대값 재현 (± 10 %) · (c) 3183 Ω ↔ σCNF · (d) Simmons 상수 B · A · (e) Jensen 인자 (Fig. 12) · (f) 기하 충전 한계 · (g) 망 스케일링 근사식 σ ≈ φ(l − Lc)²/(A·l·Rc) 와 최적 겹침 Lc\*. 화소 측정 도구는 쓰지 못했다.

## 12. 적용 인사이트 ★ (Rint ② 탄소 섬유 접합 저항 · 복셀 유한체적)

1. **'긴 접촉 = 길이 비례 접합 (R_j = r_c/L)' 은 조건부다.** 이 논문 계산에서 Rc·Lc 가 일정한 것은 접합이 관에 비해 매우 저항적인 D ≥ 0.7 nm 뿐이다. 접합이 덜 저항적인 D = 0.5 nm 에서는 Lc ≳ 150 nm 부터 Rc 가 포화한다 (Fig. 8a · §3b). 우리 VGCF 에 이 가정을 쓰려면 'VGCF 선저항 × 접촉 길이' 와 '접합 저항' 의 크기 비 (전이 길이 조건) 를 우리 값으로 따져야 한다. VGCF 의 지름 · 선저항 · 갭 매질 값은 이 논문에 없다. 판정 기준 (접촉이 길어질 때 R_j·L 이 일정한가) 만 가져온다.
2. **R_j 는 갭에 지수적으로 민감하다** (0.1 nm 당 ≈ 6–8 배 · Simmons 상한 8.8 배/Å @ 4.5 eV). 갭 산포가 있으면 R_j 분포는 로그정규에 가깝다 (Fig. 7a). 직렬로 쌓이는 경로에서는 **중앙값이 아니라 산술 평균**이 효과값이다. σ(D) 0.025 → 0.05 nm 에서 평균이 ≈ 1.4 배 오른다 (Fig. 12 · §3e-9). 복셀 모형에 R_j 를 넣을 때 분포의 중앙값을 쓰면 과소 평가한다.
3. **망 스케일링 꼴**: 접합 지배 극한에서 σ_net ≈ φ·(l − Lc)²/(A·l·R_j) (우리 유도 · §3e-10). 탄소 부피 분율 φ 와 섬유 길이 l 에 선형이고 R_j 에 반비례한다. 겹침에는 최적 Lc\* = m·l/(m + 2) 가 있다. 복셀 FV 결과를 이 식과 견주면 '접합이 지배하는지 관이 지배하는지' 를 진단할 수 있다.
4. **망 위상 차이**: 이 논문은 정렬 · 이웃 2 개 · 1 차원 사슬 다발이다. 우리 복합 양극의 VGCF 는 무작위 배향 · 교차 접합 · 다중 이웃 · 퍼콜레이션이므로, 이 논문의 망 식 (Eq. 5–8) 을 그대로 옮기지 않는다. 접합 한 개의 물리 (Eq. 1–4) 와 평균화 규칙 (2) 만 가져온다.
5. **숫자 이식 금지**: Rc (kΩ) · RCNF 값은 1.1 nm SWCNT · 진공 갭 · W 4.5 eV · χ 0 · 편향 미기재 조건이다. VGCF–VGCF 접촉은 SE (SDCP) · PTFE 가 갭을 메울 수 있어 장벽 높이 · 유전율이 다르고, 진공 W − χ 를 쓸 수 없다. 우리 DFT 의 VBM / CBM 도 진공 기준이 아니라 장벽으로 못 쓴다 (§7).
6. **검증 화법**: 갭 (또는 R_j) 을 맞춤 변수로 실험 전도도를 맞추는 것은 '보정' 이지 '검증' 이 아니다 (§10-1). 우리도 R_j 를 셀 전자 전도도에 맞추면 그렇게 적는다. 독립 검증에는 맞추지 않은 두 번째 관측 (예: 탄소 함량 · 길이를 바꾼 전도도 경향) 이 필요하다.
7. **통계 설계**: 섬유 · 전극 하나에 접합 표본이 수만 개면 분포가 ± < 1 % 로 좁아진다 (Fig. 12). 셀 간 산포는 접합 표본이 적은 곳 (얇은 전극 · 소수 경로 · 병목) 에서만 크게 남는다. 복셀 모형의 표본 수 · 영역 크기를 정할 때 쓴다.

## 13. 인용 가능 문장 (원문 그대로 · PDF 쪽 = 인쇄 쪽)

1. "Our calculation suggests that while increasing the contact overlap length diminishes individual CNT-CNT contact resistance, it could paradoxically increase macroscopic CNT fiber resistance for a given constant CNF mass density" (PDF p.1 = 1192 · 초록)
2. "which is due to that fact that a larger overlap length allows more CNTs to pack along an electrical conduction path per unit length, leading to more tunneling contact junctions connected in series and thus less number of parallel conduction paths within the fiber cross section." (p.1 = 1192)
3. "Increasing tunneling gap distance increases both individual contact and overall fiber resistance." (p.1 = 1192)
4. "However, the inherent electrical properties of individual CNTs are not fully realized at a macroscopic scale for CNT fibers, with utilization of these properties not exceeding 10%." (p.1 = 1192)
5. "Another major problem of these existing models is the oversimplifications in modeling the CNT-CNT junction, which assumes either perfect contact with zero resistance, or point-like tunneling contact based on Simmons formula, where both the voltage and current are assumed uniform across the contact area." (p.2 = 1193)
6. "However, it is found that voltage and current across the contact interface nonlinearly vary spatially to a large extent, thus exhibiting a spatial variance in specific contact resistivity, especially for partially overlapped parallel contacts." (p.2 = 1193)
7. "In this work, we model the CNT-CNT contacts by integrating the TLM equations with the tunneling current in a self-consistent way, which considers the variation of potential barrier height (due to the voltage drop variations) and tunneling current along the contact length." (p.2 = 1193)
8. "in this work, for simplicity, we assume all the CNTs in the fiber are aligned, as evident in the electron microscope images of the highly aligned and densely packed CNT fibers." (p.2 = 1193)
9. "We further assume that electrical contacts between CNTs are formed parallelly with partial overlapping of the tubes along the current conduction path, and the current flowing across different CNTs are through quantum tunneling via a small gap between the CNTs." (p.2 = 1193)
10. "It is important to note that the effective width is relevant only to the contact region and does not influence the intrinsic resistivity or sheet resistance of the CNT itself." (p.3 = 1194)
11. "it is found that space charge effects becomes important only when the contact voltage is sufficiently high (e.g., around or larger than 1 V in a 1 nm gap)." (p.3 = 1194)
12. "current conduction path through tunneling contact occurs primarily across the smallest gap distance only, this is because tunneling junction contact resistance increases by orders of magnitude even when the gap distance increases at the angstrom level." (p.3 = 1194)
13. "Based on this behavior, we assume that each CNT is electrically connected only to the adjacent CNTs immediately to its left and right, forming a serial current conduction pathway along the length of the fiber." (p.3 = 1194)
14. "It is obvious the values of the geometric factors are random inside a fiber, so we assume that they are in accordance with Gaussian distributions." (p.4 = 1195)
15. "Since we assumed that all CNTs are compact and parallelly arranged inside the CNT fiber, the total number of CNTs inside the CNT fiber N can be calculated from the mass density" (p.4 = 1195)
16. "Both single contact resistance Rc and CNT fiber resistance RCNF show right-skewed distributions indicating that lower values are more common with occasional higher values." (p.6 = 1197)
17. "As the mean value of contact length increases from 60 to 100 nm, the CNT-CNT contact resistance Rc at the peak of the distribution becomes smaller due to larger contact area at the CNT-CNT junction for current transport." (p.7 = 1198)
18. "The values of gap distance in our calculations are chosen such that the overall fiber resistance is close to the experimental measurements." (p.7 = 1198)
19. "The minimum gap distance should be no less than the van der Waals separation distance dvdW = 0.34 nm due to the Pauli exclusion principle and it cannot be larger than dcutoff = 1.4 nm to ensure the tunneling effects occurring between neighboring CNTs." (p.7 = 1198)
20. "The trends of distributions of single contact resistance Rc by the kernel density estimations show an approximate log-normal distribution for different mean values of gap distances." (p.7 = 1198)
21. "However, when μ(Lc) ≳ 100−150 nm, macroscopic resistance of CNT fiber RCNF increases as Lc increases, as the number of CNTs along the electrical path increases significantly per unit length which in turn increases the number of contacts." (p.8 = 1199)
22. "The macroscopic resistance of CNT fiber is also more sensitive to the gap distance D than the overlap length Lc." (p.8 = 1199)
23. "It is important to note that the free space volume within the CNT fiber contributes to its mass density but is unrelated to the gap distance for tunneling contact, as gap distance has to be kept less than 1 nm to ensure electrical conduction via tunneling." (p.8 = 1199)
24. "This observation suggests that the impact of deformations and deviations from the ideal plane can be considered minimal (as compared to that of the gap distance or contact overlap length) due to the limited influence of sheet resistance." (p.8 = 1199)
25. "All distributions in calculating Figures 6-11 were considered under conditions wherein only a single variable was altered while all other factors remained constant." (p.8 = 1199)
26. "An increase in the standard deviation also results in an increase in the fiber resistance because the contact resistance has a large dependence on gap distance D especially when D is large with a larger spread of distributions." (p.8 = 1199)
27. "The experimental conductivity values fall within the range of calculated results for various mean overlap lengths and gap distances. Both demonstrate a linear scaling with aspect ratio." (p.8 = 1199)
28. "The double-walled carbon nanotubes (DWCNTs) exhibit lower contact resistance than single-walled carbon nanotubes (SWCNTs) for a given CNT aspect ratio, which is attributed to their larger traverse dimension and lower effective sheet resistance (see Figure 1)." (p.8 = 1199)
29. "The corresponding CNT fiber resistivity in Figure 13(b) decreases significantly as mean CNT length increases since longer CNTs are expected to lead to fewer CNT contact junctions per unit fiber length." (p.8 = 1199)
30. "The effect of the gap distance between individual CNTs is the main effect of the overall electrical conductivity which could be associated with the alignment of the CNTs in the real manufacture." (p.9 = 1200)
31. "The transmission line model is a simplified approximation of the 2D electrical contacts, where the effects of the transverse dimension are neglected. The effects of space charge and exchange-correlation inside the tunneling gap are ignored in the Simmons' formulation." (p.9 = 1200)
32. "Despite the good agreement of the modeling results with experiments, the effects of possible parallel connection of a CNT with multiple surrounding CNTs require a more careful evaluation." (p.9 = 1200)

인용 안의 참고문헌 위첨자 번호는 뺐다 (예: 7 번 'self-consistent way' 뒤 ref 19 · 31 번 'exchange-correlation' 뒤 ref 42). 글 층의 줄바꿈 하이픈 ('CNTCNT') 은 쪽 그림대로 'CNT-CNT' 로 적었다.

**랩 표기 초안 (우리 말 · 숫자는 표지와 같이 쓴다 · 인용 규율 §14)**
- "정렬 CNT 섬유의 2D TLM + Simmons 터널 모형에서, 평행 접합 저항은 갭이 0.1 nm 늘 때마다 ≈ 6–8 배 커진다 (Wang 2025, Fig. 8b · 11a [판독] · 진공 갭 · W 4.5 eV · d 1.1 nm SWCNT)."
- "같은 모형에서 접합 저항이 겹침 길이에 반비례 (Rc·Lc ≈ 일정) 하는 것은 갭 ≥ 0.7 nm 일 때뿐이다. 갭 0.5 nm 에서는 Lc ≳ 150 nm 에서 Rc 가 ≈ 43 kΩ 로 포화한다 (Fig. 8a [판독] · Rc·Lc 는 우리 산술)."
- "Wang 2025 의 실험 일치는 갭을 맞춤 변수로 고른 보정이다 (원문 p.1198) — 독립 검증으로 인용하지 않는다."
- "섬유 저항의 겹침 길이 최소점 (μ(Lc) ≈ 100–150 nm) 은 Fig. 8c 에만 나타나고, 같은 조건으로 적힌 Fig. 9b 에는 나타나지 않는다."

## 14. 주의 / 한계 (인용 규율 · 원문 내부 불일치)

### 14a. 원문 내부 불일치 (확인한 산술과 함께)

| # | 어디 ↔ 어디 | 내용 | 확인한 산술 |
|---|---|---|---|
| 1 | Eq. 6 (PDF p.4) ↔ Fig. 9a | 인쇄된 Eq. 6 은 이웃 두 관 길이를 합마다 더해 사슬 길이를 거의 두 배로 센다. | Eq. 6 그대로: (n − 1)(2l − Lc) = 20000 nm → l 400 · Lc 70 에서 n − 1 = 20000/730 = 27.4 → ⟨n⟩ = 28.4 → 경로 = 3.21×10⁵/28.4 ≈ 1.13×10⁴. 사슬식 n·l − (n − 1)Lc = LCNF: ⟨n⟩ = 19930/330 = 60.4 → 경로 ≈ 5315. Fig. 9a (ρ 1.4 · Lc 70) [판독] ≈ 5350 → 사슬식만 맞다 |
| 2 | Eq. 5 (PDF p.4) | 첫 관 항 (lCNT1 − Lc1)/A1 이 Σ_{i=2}^{n} 안에 있어 n − 1 번 더해지고, i = n 항의 Lcn 은 정의되지 않는다 (마지막 관은 오른쪽 겹침이 없다). | 해석만 — 우리 Fig. 8c 재현 (§3e-11) 은 첫 관을 한 번 · 마지막 관은 왼쪽 겹침만 빼서 계산했다 |
| 3 | 본문 p.8 ↔ Fig. 9 | 본문: "for fixed contact length Lc = 0.07 μm, gap distance D = 0.5 nm and CNT length lCNT = 0.4 μm". 그림: Lc (또는 μ(Lc)) 50 · 70 · 90 · 100 · 150 nm 다섯 계열. | 그림 범례 [인쇄] 대 본문 [인쇄] |
| 4 | 초록 · 결론 ↔ Fig. 9b ↔ Fig. 8c | 초록 · 결론: 일정 밀도에서 겹침을 늘리면 섬유 저항이 오를 수 있다. Fig. 9b (밀도 고정): μ(Lc) 150 nm 가 모든 밀도에서 가장 낮다. Fig. 8c: Lc 150 > Lc 100. | ρ 1.4: Fig. 9b Lc 100 ≈ 1.77 · Lc 150 ≈ 1.36 kΩ (150 이 23 % 낮음) [판독]. Fig. 8c D 0.5: Lc 100 ≈ 0.87 · Lc 150 ≈ 1.0 kΩ (150 이 15 % 높음) [판독] |
| 5 | Fig. 10–11 ↔ Fig. 6–8 | 같은 D 0.5 · Lc 70 · Rsh 22 의 단일 접합 Rc 가 ≈ 4 배 다르다. | Fig. 10a 꼭대기 ≈ 17.05 kΩ [판독] (본문 16–18 kΩ [인쇄]) vs Fig. 8a Lc 70 ≈ 65 · Fig. 8b ≈ 68 kΩ [판독] → 65/17 = 3.8 · 68/17 = 4.0. Fig. 11a D 0.9 ≈ 3.5×10⁴ vs Fig. 8b Lc 70 ≈ 1.4×10⁵ → 4.0 |
| 6 | Fig. 6b · 7b · 9b · 10b ↔ Fig. 8c | 같은 D 0.5 · Lc 60–70 · lCNT 0.4 의 섬유 저항이 그림마다 다르다. Fig. 9b 와 Fig. 10b 는 서로 맞고 (≈ 1.89 kΩ), Fig. 8c 만 원문 식과 맞는다. | Fig. 6b 2.5 kΩ [인쇄] / Fig. 8c Lc 60 ≈ 0.95 [판독] = 2.6 · Fig. 10b 1.891 / Fig. 8c Lc 70 ≈ 0.92 = 2.05 · Eq. 5–8 + Rc 65 kΩ → 0.88–0.91 kΩ [카드 산술 §3e-11] · Rc 17 kΩ 를 넣으면 0.35–0.37 kΩ → Fig. 10b 의 1.89 kΩ 를 재현하지 못함 |
| 7 | Table 1 ↔ 본문 p.3 | 선저항 단위 '[Ω nm]' (저항 × 길이). 본문은 20 kΩ/µm (= 20 Ω/nm, 길이당 저항). 값 20 은 Ω/nm 로 읽어야 맞다. | 20 kΩ/µm = 2×10⁴ Ω / 10³ nm = 20 Ω/nm · Rsh = 20 Ω/nm × 1.1 nm = 22 Ω/□ (Fig. 10 μ 와 일치) |
| 8 | Table 1 ↔ 본문 p.4 · Eq. 8 | SWCNT 지름: 본문 1.1 nm · Table 1 '1' nm. N = 3.2×10⁵ 는 1.1 nm 로만 나온다. | d 1.1 · ρ 1.4 → 3.21×10⁵ · d 1.0 · ρ 1.4 → 3.89×10⁵ (§3e-2) |
| 9 | Table 1 ↔ 본문 p.4 | ρmCNT = 1.8 g/cm³ 의 출처: 본문 ref 48 (Laurent) · Table 1 위첨자 ref 46 (Lekawa-Raus). | 쪽 그림 위첨자 대조 (PDF p.4 · p.7) |
| 10 | Table 1 ↔ Fig. 13 캡션 | SWCNT 갭 범위: Table 1 '0.55–0.6' nm · Fig. 13 의 SWCNT 계열은 0.57 · 0.58 · **0.62** nm. | 0.62 > 0.6 — 파랑 계열 하나가 표 범위 밖 |
| 11 | 본문 p.3 ↔ 본문 p.4 | 관 저항 두 값: TLM 의 ρL = 20 Ω/nm · Eq. 5 의 σCNT 1.7–2×10⁷ S/m. | 1/(σ·πd²/4), d 1.1 nm: 52.6–61.9 Ω/nm → 2.6–3.1 배 (§3e-5) |
| 12 | 본문 p.4–5 (N 계산) ↔ 본문 p.7 (갭 하한) · Fig. 9 | '빽빽한 꽉 찬 원기둥' 으로 N 을 세면 부피 분율 0.72–0.83 이다. 이 분율은 평균 갭 ≈ 0.09 nm 를 뜻해 원문 갭 하한 0.34 nm 보다 작다. Fig. 9 의 ρ 1.7 은 육방 최밀 한계를 넘는다. | 0.9069·(1.1/(1.1 + 0.5))² = 0.43 (D 0.5 최대 분율) · 1.7/1.8 = 0.944 > 0.907 (§3e-8) |
| 13 | 본문 p.8 ↔ Fig. 8c | 겹침 역설의 문턱: "μ(Lc) ≳ 100−150 nm" 와 "RCNF decreases with Lc when μ(Lc) < 150 nm". Fig. 8c 의 D 0.5 최소는 ≈ 90–100 nm. | Fig. 8c [판독] §3c |
| 14 | 본문 p.8 ↔ Table 1 · p.3 정의 | DWCNT 의 "lower effective sheet resistance". p.3 정의 Rsh = ρL·dcnt 를 Table 1 값에 쓰면 DWCNT 가 더 크다. | 13.9 × 2.2 = 30.6 Ω/□ vs 20 × 1.1 = 22 Ω/□ (§3e-15) |
| 15 | 결론 p.9 ↔ 모형 p.2–3 | 결론: TLM 에서 "the effects of the transverse dimension are neglected". 모형 절: 원통 단면을 weff = Iztot/Jz0 로 넣었다. | 문장 대조 |
| 16 | 결론 p.9 ↔ 본문 p.8 | 긴 CNT 가 유리한 이유: 결론 "a smaller number of parallel junctions" · 본문 "fewer CNT contact junctions per unit fiber length" (직렬). | 문장 대조 |
| 17 | 본문 p.8 ↔ Fig. 10 | 본문 범위 Rc 16–18 kΩ · RCNF 1880–1900 Ω · Rsh "from 20 to 24". 히스토그램은 더 넓다. | Fig. 10a ≈ 15.5–18.5 kΩ · Fig. 10b ≈ 1872–1912 Ω [판독] · Rsh 22 ± 2σ = 20–24 (± 2σ 바깥 표본 ≈ 4.6 % 는 본문 범위에서 빠짐) |
| 18 | 서론 p.2 ↔ 초록 · 결론 | 일치 정도의 말: 서론 "excellent agreement" · 초록 · 결론 "good agreement". | 문장 대조 |
| 19 | 초록 ↔ 본문 | 'CNF' 를 초록 첫 문장은 "carbon nanofibers (CNFs)" 로 풀고, 본문 기호 (RCNF · LCNF · ρmCNF) 는 CNT fiber 를 뜻한다. | 머리말 ⚠ 와 같음 |

Fig. 7b 범위 상한 (본문 p.8 "from 2 kΩ to 10⁶ kΩ") 은 메인 세션이 12-01 에 쪽 글자 bbox 로 위첨자 '6' 을 확인했다 (10⁶ kΩ). 이 상한은 Fig. 7b 의 μ(D) 0.5 계열 (≈ 2–6 kΩ) 과 맞지 않는다 — 원문 내부 불일치로 둔다.

### 14b. 인용 규율
- **조건을 같이 쓴다**: 이 논문의 모든 Rc · RCNF 는 SWCNT d 1.1 nm (DWCNT 2.2 nm) · 진공 갭 · W 4.5 eV (DWCNT 4.8) · χ 0 · 평행 부분 겹침 · 이웃 2 개 사슬 조건의 **계산값**이다. 측정값이 아니다.
- **그림 번호를 같이 쓴다**: 같은 명목 조건의 절대값이 그림마다 2–4 배 다르다 (14a-5 · 6). 'Wang 2025 의 Rc ≈ 17 kΩ' 처럼 그림 없이 쓰지 않는다. 식과 스스로 맞는 계열은 Fig. 8 이다.
- **판독값은 판독으로**: Fig. 8 의 Rc · RCNF 는 그림에 인쇄되지 않았다. 로그 축 눈 판독 (± 12 %) 이다.
- **'실험과 일치' 를 검증으로 쓰지 않는다** — 갭 맞춤 보정이다 (원문 p.7 = 1198).
- **'겹침 역설' 은 Fig. 8c 기준으로 쓴다** — Fig. 9b 가 반대 방향이다 (14a-4).
- **우리 유도식 (σ ≈ φ(l − Lc)²/(A·l·Rc) · Lc\* = m·l/(m + 2)) 은 우리 산술**이다. 원문 식으로 인용하지 않는다.
- **VGCF · SE · PTFE 계로 숫자를 옮기지 않는다** (§12-5). 가져가는 것은 접합 물리의 꼴 · 판정 기준 · 평균화 규칙이다.
- **우리 DFT 값과 섞지 않는다** (§7) — 물성 축이 겹치지 않는다.
- 3183 Ω 은 '실험 저항' 이 아니라 σCNF 8×10⁵ S/m (ref 9) 의 모형 섬유 환산값이다 (§3e-4). 인용할 때는 원천 전도도로 쓴다.

## 15. 기법 용어 미니사전

| 용어 | 뜻 (이 논문에서) |
|---|---|
| TLM (transmission line model, 전송선 모형) | 접촉을 '두 도체의 직렬 저항 사다리 + 사이의 분포 누설 (접촉) 저항' 으로 놓는 회로 모형. 전류가 겹침 구간 양 끝에 몰리는 현상을 담는다 (ref 37–39). |
| 2D TLM | 접촉 저항률 ρc(x) 가 접촉 길이를 따라 변하도록 허용한 TLM 확장 (ref 19, 22–24). 이 논문의 Eq. 1a–1c. |
| 비접촉 저항률 ρc (specific contact resistivity) | 접촉면 단위 넓이당 저항 [Ω·m²]. 여기서는 국소값 ρ̄c(x̄) = V̄g/J̄c 로 Simmons 식에서 얻는다. |
| 시트 저항 Rsh [Ω/□] | 얇은 도체의 두께를 묶은 2D 저항. 여기서는 Rsh = ρL·dcnt (관 선저항 × 지름) 로 정의한다. |
| 선저항 ρL [Ω/길이] | 관 하나의 길이당 저항. SWCNT 20 kΩ/µm (ref 44). |
| Simmons 식 | 얇은 절연막을 건너는 터널 전류 밀도의 반고전 (WKB) 식 (ref 31–33). 평균 장벽 φI · 영상력 보정 (λ) · 장벽 폭 Δy 로 쓴다. 이 논문 Eq. 4. |
| 영상력 (image force) · λ̄ | 전극 표면 근처 전자의 거울상 전하 인력으로 장벽이 낮고 둥글어지는 효과. Eq. 4 의 λ̄ (값 · 정의는 원문에 없음). |
| 자기일관 (self-consistent) | 국소 터널 전류가 국소 전압 강하에 의존하고, 전압 강하는 다시 전류 분포에 의존한다. 이 둘을 함께 풀어 α = Itot/I0 를 정한다. |
| 유효 폭 weff | 원통 두 개의 접촉에서 갭이 단면을 따라 커져 전류가 가운데 몰리는 효과를 폭으로 환산한 값. weff = Iztot/Jz0 < dcnt. |
| 전이 길이 · 전류 몰림 (transfer length · current crowding) | 접촉이 관 저항에 비해 덜 저항적이면 전류가 접촉 끝 일부 길이 안에서만 건너고, 그보다 긴 접촉은 저항을 더 줄이지 못한다. 원문은 이 말을 쓰지 않는다 — §0 ⑤ · Fig. 8a 포화를 읽는 우리 틀이다. |
| 선 접촉 저항 r_c = Rc·Lc [Ω·m] | 접합 저항이 길이에 반비례할 때 일정한 양. 우리 산술 (§3b) 에서 '길이 비례 접합' 판정에 썼다. |
| 직렬 사슬 · 병렬 경로 | 이 논문의 망: 관 ⟨n⟩ 개가 겹침 접합으로 직렬 연결된 사슬 하나가 경로, 경로 N/⟨n⟩ 개가 섬유 단면에서 병렬 (Eq. 5–7). |
| KDE (kernel density estimation) | 히스토그램을 부드러운 확률 밀도 곡선으로 바꾸는 방법. Fig. 6 · 7 · 10 의 선. 대역폭은 원문에 없다. |
| 로그정규 분포 | ln X 가 정규 분포인 분포. 갭 D 가 정규 분포이고 Rc ∝ e^(kD) 이면 Rc 는 로그정규가 된다 (Fig. 7a). |
| Jensen 효과 | 볼록 함수 f 에 대해 평균의 함수보다 함수의 평균이 크다 (E[f(X)] ≥ f(E[X])). 직렬 접합의 평균 저항이 평균 갭의 저항보다 크다 — Fig. 12 의 σ 효과 (§3e-9). |
| 종횡비 (aspect ratio) | CNT 길이 / 지름. SWCNT 400–4110 · DWCNT 2045–5391 (Table 1 · 우리 산술 §3e-12). |
| vdW 간격 · 차단 거리 | 이 논문의 갭 범위 하한 0.34 nm (흑연 층간 · Pauli 배타) · 상한 1.4 nm (터널링 한계). |
| 습식 방사 (wet spinning) | CNT 를 산 용액에서 액정으로 정렬해 섬유로 뽑는 공정. CNT → 피브릴 → 섬유 위계를 만든다 (ref 1, 6). |
| SWCNT · DWCNT | 단일벽 · 이중벽 탄소나노튜브. |
| 퍼콜레이션 | 무작위 망에서 전도 경로가 처음 이어지는 문턱 현상. 이 논문은 정렬 섬유라 다루지 않는다 — 우리 VGCF 복합 양극에는 필요하다 (§12-4). |

## 16. 인용 카드에 돌려줄 답 (남의 카드는 고치지 않았다 · 메인이 반영)

- 이 API 호출에서는 INDEX · 다른 digest · talks 를 볼 수 없다. 이 편을 인용하거나 이 편이 인용한 litdb 카드는 [미확인] 이다.
- 메인 세션이 확인할 것:
  - (1) Rint ② (탄소 섬유 접합 저항) 묶음 (`litdb/inbox/rint_junction_20261201/`) 의 다른 편이 이 편의 Rc · RCNF 절대값을 인용하는지. 인용한다면 그림 번호와 '진공 · SWCNT 1.1 nm · 계산값' 조건이 붙었는지, Fig. 8 계열 값인지 (§14a-5 · 6).
  - (2) ref 19 (Banerjee, Luginsland, Zhang, *Sci. Rep* 2019, 9, 14484) 가 litdb 에 있으면, 이 편의 TLM–Simmons 식 원전으로 교차 링크할 것.
  - (3) ref 8 (Tsentalovich 2017) · ref 9 (Zhang 2020) 카드가 있으면 3183 Ω ↔ σCNF 8×10⁵ S/m 환산 (§3e-4) 을 그쪽 값과 대조할 것.
- 다른 카드에 돌려줄 정정 후보: 다른 카드가 이 편을 근거로 '긴 접촉 → 길이 비례 접합 저항' 을 일반 원칙처럼 썼다면, 갭 ≥ 0.7 nm 조건에서만 성립하고 D 0.5 nm 에서는 포화한다는 점 (Fig. 8a · §3b) 을 덧붙이도록 제안한다.

<!-- 끝 보고
slug: wang2025_intertube_tunneling_contacts_cnt_fiber_conductivity
크롭 14 장 (본 것 13: fig_1–fig_13 / 안 본 것 1: tab_1 — Table 1 은 PDF 글 층 + 쪽 그림 p.7 위첨자로 읽음)
핵심 값:
  ① 단일 접합 Rc (D 0.5 nm · Lc 50 → 200 nm) ≈ 85 → 43 kΩ 이고 Lc ≳ 150 nm 에서 포화. D ≥ 0.7 nm 는 Rc·Lc ≈ 일정 (D 0.7 ≈ 175 kΩ·µm). 모두 [판독] Fig. 8a + [카드 산술].
  ② 갭 0.1 nm 당 Rc ×≈ 6–8 ([판독] Fig. 8b · 11a · Simmons 상한 8.8 배/Å [카드 산술]).
  ③ 섬유 저항 최소 겹침 μ(Lc) ≈ 100–150 nm (Fig. 8c) · 실험 기준 3183 Ω = σCNF 8×10⁵ S/m 의 20 µm × 0.1 µm 환산.
원문 내부 불일치:
  Eq. 6 인쇄식이 사슬 길이를 두 배로 셈 (Fig. 9a 는 사슬식으로만 재현).
  Fig. 9b (Lc 150 이 최저) ↔ Fig. 8c · 초록의 겹침 역설.
  Rc: Fig. 10–11 ≈ 17 kΩ vs Fig. 8 ≈ 65–68 kΩ (≈ 4 배).
  RCNF: Fig. 6b · 9b · 10b (1.9–2.5 kΩ) vs Fig. 8c (≈ 0.9 kΩ).
  Table 1: 단위 '[Ω nm]' · d 1 vs 1.1 nm · ρmCNT 출처 ref 46 vs 48 · SWCNT D 0.62 가 표 범위 0.55–0.6 밖.
  본문은 Fig. 9 를 'fixed Lc 0.07 µm' 이라 하나 그림은 50–150 nm.
  충전 분율 0.72–0.83 ↔ 갭 하한 0.34 nm (기하 모순).
  σCNT ↔ ρL 2.6–3.1 배 · DWCNT Rsh 30.6 > 22 Ω/□.
남은 [미확인]: 계산 편향 V0 · weff 수치 · λ̄ / 갭 유전율 · Fig. 8–9 · 11c,d 분포 σ와 가우시안 절단 여부 · 코드 / 수치 해법.
못 한 것:
  tab_1 크롭 이미지는 안 봄 (글 층으로 대체).
  화소 측정 도구 없이 눈 판독만 함.
  INDEX · talks 인입 대기열 · 다른 digest 를 볼 수 없어 역링크 · Jeff Sakamoto 표시 확인 못 함 (원문 저자에는 없음).
  ref 8 · 9 · 44 원문 대조 못 함.
INDEX 행 제안: | wang2025_intertube_tunneling_contacts_cnt_fiber_conductivity | **[외부]** CNT 섬유 전도도의 접합 모형 — 2D TLM + Simmons 터널 자기일관 접합 Rc (평행 부분 겹침 · 진공 갭) → 직렬 사슬 · 병렬 경로 → 가우시안 표본 · Rc 는 갭 0.1 nm 당 ×6–8 · Rc·Lc 일정은 D ≥ 0.7 nm 만 · 섬유 저항 최소 겹침 ≈ 100–150 nm (Fig. 8c · Fig. 9b 와 모순) · 실험 일치는 갭 맞춤 보정 · Rint ② 방법 원전 | ACS Appl. Electron. Mater. 2025 | model | C | ✅ |
comparison_vs_ours 에 넣을 점: 없음 (물성 4축 A–D 값 없음 · 탄소 전자 터널 모형). '🔧 방법 원전' 블록에 Rint ② 접합 저항 모형 원전으로만 등록 제안 — 길이 비례 접합 판정 기준 (Fig. 8a) · 직렬 평균은 산술 평균 (Jensen · Fig. 12).
-->
