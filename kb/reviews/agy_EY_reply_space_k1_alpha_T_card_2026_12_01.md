---
title: "EY 회신 (agy · ⚑보조) — 우주 K1 LPSCl 열팽창 α(T) 카드 §1–3 · GO (조건부 · P1 여섯 + 추가 하나)"
date: 2026-12-01
updated: 2026-12-01
tags: [review, space-battery, thermal-expansion, md, npt, agy, reply, letter]
letter: EY
track: space-battery
channel: agy
kind: reply
status: 받음 2026-12-01 (사용자 반입 · ⚑보조 — agy 한 곳 · Codex 에는 안 보냄)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: external
effort: medium
claimType: mixed
evidenceScope: single-source
---

요청: `kb/reviews/agy_EY_prompt_space_k1_alpha_T_card_2026_12_01.md`

> ⚑보조 — agy 회신 원문 (인계 ZIP `AGY_space_k1_thermal_expansion_review.zip` · SHA-256 `B5E7EDBAE324E69911CF43BC2DA8D0569BF7285F7E73D19E49A5848521CB744D` · 안의 REVIEW.md 그대로). agy 는 저장소를 못 보고 요청서 글만 봤다. 처분 = `claude_EY_reconcile_space_k1_alpha_T_card_2026_12_01.md`.

---

[AGY 독립 리뷰] space_k1_thermal_expansion — GO (conditional)
요청: kb/reviews/<미제공 — 채팅 원문("[Space battery · K1 · thermal expansion] ...") 직접 검토>

## 핵심 영향 요약 (먼저 확인한 사항)
전반적으로 **통계역학·사전등록 설계 완성도가 매우 높으며 P0 결함은 없습니다**(물리량과 비교가 명확히 정의되었고 결과 엿보기 방지 규칙도 탄탄함). 다만 계산 착수 전 카드에 잠가 두어야 결과 왜곡이나 사후 해석 여지를 막을 수 있는 **P1 보완 6건**이 있습니다: (1) G8 무가중 DFT–UMA 압력 차에 **같은 스냅샷에서 무료로 계산되는 1차 볼츠만 공분산 재가중항 $-\beta\,\text{Cov}_{\text{UMA}}(P_{\text{UMA,pot}}, \Delta U)$과 앙상블 겹침 진단 $\sigma(\beta\Delta U)$** 추가(Q7), (2) G6 NVT 열압력 경로의 고정 부피를 $V_0$가 아닌 **$\langle V \rangle_{\text{NPT}}(293\text{ K})$**로 명시하고 253 K NHC 종별 에너지 등분배 검사 추가(Q2), (3) 293 K 유연 셀 대조군의 **기각/재명명 임계값 사전 고정**(Q3), (4) 고온단 호핑 감시를 **케이지 간(inter-cage) 도약**으로 한정(Q5), (5) $R(T)$의 1,248개 모드 교차 오류를 피하는 **동역학 행렬 섭동 $\gamma_i$ 식**과 허수 모드 미정의 임계값 설정(Q6), (6) G7 3×3×3 비교 기준선(`2×2×2` 배열 타일링 불가) 및 `dt=1 fs` 통과 기준 명시(Q8). 위 조건 반영 시 **조건부 GO**입니다.

---

## 항목별 검토 (Q1–Q8)

### Q1 — OK · P2
* **판정 / 근거**: `OK` (`P2`) · 근거: `요청서 원문 대조` + `추론` (§1 Reported quantity, Temperature grid, Comparison quantity).
* **사유 및 판정에 미치는 영향**: 등간격 5점(253.15–333.15 K)에서 $\ln\langle V \rangle_{c,T}$의 가중 선형 기울기 $\bar{\alpha}_V$는 2점 끝값 대비 통계 효율이 높고(SE 12% 절감), 2차 곡률($\ln V = a + b(T-\bar{T}) + c(T-\bar{T})^2$)이 존재할 때도 대칭 구간에서 정확히 구간 평균 열팽창률 $\frac{1}{\Delta T}\ln\frac{V(333)}{V(253)} = b$와 일치합니다. 2차 항이 $2\sigma$ 유의할 때만 양 끝 $\alpha_V(T)$를 병기하고, 열변형 불일치 $\Delta\varepsilon_{\text{th}}$를 동일 방법 파트너 카드(후속)로 분리한 결정도 혼합 방법 편향을 막는 올바른 설계입니다.
* **최소 수정 (Concrete change)**: $2\sigma$ 2차 항 판정은 **배열 평균된 7점 2차 계수**(블록평균 SE 전파 기준)에 적용하고, 양 끝 $\alpha_V(253), \alpha_V(333)$는 7점 2차 미분 $b + 2c(T-\bar{T})$로 산출하며, $\Delta\varepsilon_V = \bar{\alpha}_V\Delta T$를 파생 기록으로 병기할 것.

### Q2 — change · P1
* **판정 / 근거**: `change` (`P1`) · 근거: `요청서 원문 대조` + `문헌 대조` + `추론` (§1 Ensemble, G2, G3, G6; ASE `IsotropicMTKNPT`).
* **사유 및 판정에 미치는 영향**: 등방 `IsotropicMTKNPT`(Nosé–Hoover 체인)은 정적 평형 부피 평균과 요동 분포를 정확히 샘플링하며, 평형 정적 관측량에서는 NHC(NPT)와 Langevin(NVT)의 주변 분포가 동일하므로 다른 MD 트랙의 Langevin 관례와 충돌하지 않습니다(오히려 G6의 독립성 강화). 다만 두 가지 잠재 함정이 있습니다. 첫째, G6의 NVT 열압력 경로 $\alpha_V = (\partial\langle P\rangle/\partial T)_V / B_T$에서 고정 부피 $V$를 0 K DFT 부피 $V_0$로 잡으면 $B' \approx 4\text{–}5$ 때문에 $B_T$와 기울기가 5–10% 어긋납니다. 반드시 **293 K NPT 평형 부피 $\langle V \rangle_{\text{NPT}}(293\text{ K})$**에서 평가해야 합니다. 둘째, 233–253 K의 급랭 결정에서 강성 `PS4` 내부 신축 모드($400\text{–}600\text{ cm}^{-1}$)가 NHC에서도 저주파 음향 모드와 느리게 열평형할 수 있으므로 전역 $T_{\text{kin}}$ 1% 외에 종별 등분배 확인이 필요합니다.
* **최소 수정 (Concrete change)**: (1) G6의 고정 NVT 부피와 $\pm 1\%$ $B_T$ 중심 부피를 **$\langle V \rangle_{\text{NPT}}(293\text{ K})$**로 명시. (2) G2에 **원소종별 운동온도 등분배 검사**($T_{\text{Li}}, T_{\text{P}}, T_{\text{S}}, T_{\text{Cl}}$ 각 $\pm 3\%$ 이내)를 추가하고, `dt = 1 fs` 대조에서 확장 해밀토니안 드리프트를 점검할 것.

### Q3 — change · P1
* **판정 / 근거**: `change` (`P1`) · 근거: `요청서 원문 대조` + `추론` (§2.1 Shape fixed, not flexible).
* **사유 및 판정에 미치는 영향**: 단일 정렬 Li 배열의 잔류 편차응력 때문에 유연 셀이 인위적 전단 다형(또는 UMA의 가짜 분지)으로 무너지는 상황에서, 정육면체 형상을 고정한 $\alpha_{V,\text{iso}} = \frac{1}{V}(\partial V/\partial T)_{P=0,\text{cubic}}$은 잘 정의된 제약 열역학 물리량입니다. 그러나 293 K 유연 셀 대조군의 기각·재명명 임계값을 사전에 정하지 않으면 결과 확인 후 임의 해석 여지가 남고, $\langle \sigma_{\text{dev}}\rangle(T)$가 온도창에서 열압력 $\Delta P_{\text{th}} = B_T \bar{\alpha}_V \Delta T \approx 0.1\text{–}0.2\text{ GPa}$ 수준으로 크게 변하면 고정 형상 제약이 $\bar{\alpha}_V$를 편향시킬 수 있습니다.
* **최소 수정 (Concrete change)**: 293 K 유연 셀 대조군의 사전 임계값을 지금 고정할 것: **격자각 편차 $|\theta - 90^\circ| > 1.5^\circ$**, **축 길이 이방성 $\max/\min - 1 > 1.5\%$**, 또는 **부피 차 $|V_{\text{flex}} - V_{\text{iso}}|/V_{\text{iso}} > 1.0\%$**(또는 분지 이탈) 중 하나라도 발생하면 주 결과를 “형상 제약 정렬 모델(정육면체 계량 불안정)”로 재명명하고, 추가로 $|\Delta\langle\sigma_{\text{dev}}\rangle| \ll B_T \bar{\alpha}_V \Delta T$를 기록·확인할 것.

### Q4 — OK · P2
* **판정 / 근거**: `OK` (`P2`) · 근거: `요청서 원문 대조` + `추론` (§1 Statistics, G4, G5).
* **사유 및 판정에 미치는 영향**: 설계에는 요동 공식을 쓰고 결과 오차는 블록평균으로 산출하며 $\max(\sigma_{\text{within}}, \sigma_{\text{between}})$을 취하는 구조는 $n_c = 3$(자유도 2)에서 $\sigma_{\text{between}}$의 우연한 과소추정을 막는 보수적이고 합리적인 선택입니다. 절대 목표 $\sigma(\bar{\alpha}_V) \le 5\times 10^{-6}\text{ K}^{-1}$은 $\text{Li}_6\text{PS}_5\text{Cl}$ 문헌 범위($\alpha_V \sim 6\text{–}15\times 10^{-5}\text{ K}^{-1}$) 대비 5–10% 정밀도로 적절하며, 단일 온도 파일럿의 잡음 특성($\tau_V, \sigma_V$)만 사용해 길이를 정하는 규칙과 $\chi^2$($p < 0.01$) 기반 $n_c = 3 \to 5$ 확장은 평균 $\bar{\alpha}_V$를 엿보지 않으므로 통계적으로 정당합니다.
* **최소 수정 (Concrete change)**: 단일 온도 파일럿 온도를 요동이 가장 큰 **333 K**로 명시하고, 결과표에 $\bar{\alpha}_V$와 함께 개별 3개 배열의 $\alpha_c \pm \sigma(\alpha_c)$를 항상 병기해 $\sigma_{\text{between}}$의 자유도($\text{df}=2$)를 투명하게 드러낼 것.

### Q5 — change · P1
* **판정 / 근거**: `change` (`P1`) · 근거: `요청서 원문 대조` + `추론` (§2.2 Quenched-configuration vibrational α, §3 Q5).
* **사유 및 판정에 미치는 영향**: 정렬 음이온 격자 위 급랭 Li 배열의 진동 열팽창률은 K1의 내부 모델 기준값으로서 잘 정의되어 있으며, 50% 음이온 무질서(anti-site)군은 333–353 K에서 Li 케이지 간 확산이 빨라져 ‘급랭 진동’이 아닌 ‘배열+진동’ 혼합 영역이 되므로 주 결과에 섞지 않고 별도 기록군으로 두는 것이 옳습니다. 다만 **호핑 횟수 감시 규칙에 치명적 모호성**이 있습니다: 정렬 $\text{Li}_6\text{PS}_5\text{Cl}$에서도 `4d` S²⁻ 주위의 **케이지 내(intra-cage) `48h↔48h` 도약**은 장벽이 낮아($\sim 0.10\text{–}0.15\text{ eV}$) 253–333 K에서도 빈번히 일어나며 이는 무해한 국소 평형입니다. 이를 케이지 간(inter-cage) 도약과 구분하지 않으면 정상 실행이 모두 오탐 탈락합니다.
* **최소 수정 (Concrete change)**: 호핑 감시 규칙을 **케이지 간(inter-cage) Li 도약 횟수**로 명시적으로 한정하고(케이지 내 `48h↔48h` 도약 제외), 333·353 K에서 허용할 케이지 간 도약 상한을 사전 고정할 것. 50% 음이온 무질서군은 별도 비교군으로 유지.

### Q6 — change · P1
* **판정 / 근거**: `change` (`P1`) · 근거: `요청서 원문 대조` + `추론` (§1 G9, §2.3 Classical, not quantum).
* **사유 및 판정에 미치는 영향**: $R(T) = \sum \gamma_i c_{V,i}(T) / (k_B \sum \gamma_i)$를 주 결과에 곱하지 않고 편향 진단치로만 기록하는 결정과, 동결된 고주파 모드의 $\gamma_i > 0$일 때 고전 MD가 저온단에서 과대평가되고 $\alpha(T)$가 평탄해진다는 편향 방향 진술은 정확합니다(단, `PS4` 내부 모드가 음의 $\gamma_i$를 가지면 반대 부호도 가능하므로 실제 계산된 $R(T)$ 부호를 그대로 보고). 416원자 `2×2×2` 초격자의 $\Gamma$-점 유한변위(1,248개 모드)는 적분량 $R(T)$에 충분합니다. 그러나 두 가지 기술적 결함이 남습니다: (1) 1,248개 모드에서 3개 부피 간 주파수 순번으로 단순 매칭하면 **모드 교차(mode crossing)** 때문에 $\gamma_i$가 망가집니다. (2) 허수 모드 발생 시 $R(T)$ 미정의 기준이 비어 있습니다.
* **최소 수정 (Concrete change)**: (1) $\gamma_i$를 순번 매칭 대신 모드 교차에 무관한 **동역학 행렬 섭동식** $\gamma_i = -\frac{V}{2\omega_i^2}\mathbf{e}_i^\dagger \frac{D(1.01V_0) - D(0.99V_0)}{0.02V_0}\mathbf{e}_i$로 계산할 것. (2) 3개 병진 음향 모드를 제외한 $3N-3$개 모드 중 허수 진동수($> 0.3\text{ THz} \approx 10\text{ cm}^{-1}$) 비율이 **$> 1\%$**(또는 음이온 골격 허수 모드 1개 이상)이면 $R(T)$를 **미정의(undefined)**로 선언할 것.

### Q7 — change · P1
* **판정 / 근거**: `change` (`P1`) · 근거: `요청서 원문 대조` + `추론` (§1 G1, G8; 열역학 섭동론 1차 누적전개).
* **사유 및 판정에 미치는 영향**: G1(동일 구조·프로토콜 정적 EOS)과 52원자 NPT 스냅샷 기반 G8은 비용 대비 매우 영리한 설계입니다—특히 NPT 스냅샷을 쓰면 $\Delta P(333) - \Delta P(253)$이 열압력 편향 $(\partial \Delta P/\partial T)_V$과 체적탄성계수 편향 $-\alpha_V \Delta B_T$를 정확한 1차 조합으로 함께 포착합니다. **그러나 G8의 “무가중 1차 추정(no reweighting)”은 열역학 섭동론상 1차 항의 절반을 누락합니다.** $\Delta U = U_{\text{DFT}} - U_{\text{UMA}}$, $\Delta P = P_{\text{DFT,pot}} - P_{\text{UMA,pot}}$라 할 때 정확한 1차 누적전개는
  $$\langle P_{\text{DFT}} \rangle_{\text{DFT}} - \langle P_{\text{UMA}} \rangle_{\text{UMA}} = \langle \Delta P \rangle_{\text{UMA}} - \beta\,\text{Cov}_{\text{UMA}}(P_{\text{UMA,pot}}, \Delta U) + O(\Delta^2)$$
  이며, 두 번째 **볼츠만 공분산 재가중항**도 엄연히 1차 항입니다. 더구나 이 항은 이미 계산하는 동일 DFT 단일점의 에너지 $U_{\text{DFT}}$로 **추가 DFT 비용 0**으로 계산할 수 있습니다. 또한 무가중 근사가 깨지는 조건은 스냅샷 간 에너지 오차 분산 $\sigma(\beta \Delta U) \gtrsim 2$(52원자 300 K 기준 $\sim 1\text{ meV/atom}$ 수준의 위상공간 겹침 상실)로 직접 판별할 수 있습니다.
* **최소 수정 (Concrete change)**: G1과 52원자 NPT 스냅샷 설계는 유지하되, G8에 (1) 동일 스냅샷에서 무료로 산출되는 **1차 볼츠만 공분산 항 $-\beta\,\text{Cov}_{\text{UMA}}(P_{\text{UMA,pot}}, \Delta U)$**의 온도 차 기여를 합산(및 개별 보고)하고, (2) **위상공간 겹침 진단 $\sigma(\beta\Delta U)$**를 기록해 $\sigma(\beta\Delta U) > 2$이거나 공분산 항 포함 시 $|\delta\alpha| > 1\times 10^{-5}\text{ K}^{-1}$이면 G8을 “비섭동적 UMA–DFT 불일치(1차 검증 불가)”로 판정할 것.

### Q8 — change · P1
* **판정 / 근거**: `change` (`P1`) · 근거: `요청서 원문 대조` + `추론` (§1 G-mode, G7, dt control, cost cap).
* **사유 및 판정에 미치는 영향**: 운동항 포함 전체 압력, G-mode(0.002 GPa 온도 독립성 = $\sim 1\times 10^{-6}\text{ K}^{-1}$ 이하), 7점 그리드 및 $4\sigma$ 불연속 감시는 모두 견고합니다. 다만 세 가지 사후 해석 틈을 막아야 합니다. 첫째, **G7(`3×3×3`, 1,404원자)**은 `2×2×2` 급랭 Li 배열을 `3×3×3`으로 정수 타일링할 수 없으므로 서로 다른 Li 배열이 됩니다—따라서 단일 쌍 비교가 아니라 `2×2×2`의 $\bar{\alpha}_V$($\sigma_{\text{between}}$ 포함)와 비교해야 합니다. 둘째, `dt = 1 fs` 대조(최고온 353 K)의 정량 통과 기준이 비어 있습니다. 셋째, 비용 상한 조기 종료 순서에서 **G6(NVT 경로 검증)와 G8(DFT 동적 검증)이 생략되면** 비준 헤드라인 자격을 줄 수 없음을 명시해야 합니다.
* **최소 수정 (Concrete change)**: (1) G7의 `3×3×3` 대조는 동일 600 K 어닐링으로 생성해 $\sigma_{\text{between}}$을 포함한 $\bar{\alpha}_V$와 $2\sigma$ 비교함을 명시. (2) `dt = 1 fs` 대조의 통과 기준(353 K에서 $\langle V \rangle$가 $2\sigma_{\text{comb}}$ 이내 일치)을 고정. (3) 비용 상한 조기 종료 시 G6·G8 미완료 결과는 “미완결/잠정(비준 불가)”로 강등할 것을 명시.

---

## Q1–Q8 외 추가 P0/P1 사항
* **[P1] `20 ps` NPT 평형화 폐기 구간의 초기 과도응답 확인 (§1 Ensemble)**: 0 K DFT 부피 $V_0$에서 333–353 K로 시작할 때 `taup = 2 ps` 조건에서 초기 열팽창·바로서탯 진동·케이지 내 Li 재배열이 20 ps를 넘길 수 있으므로, 단일 온도(333 K) 파일럿에서 초기 부피 과도응답이 20 ps 내에 소멸함을 확인하고 필요 시 전 실행의 평형화 폐기 길이를 균일 연장하는 규칙을 명시할 것.

---

## 검토 메타데이터
* **검토 대상 버전**: 채팅 원문(`[Space battery · K1 · thermal expansion] Volumetric thermal expansion of an argyrodite solid electrolyte from classical machine-learned-potential NPT MD over −20 … 60 °C`). 저장소 코드·정본 방법론 문서는 본 세션에 미제공.
* **실행한 검증**: 수치 계산 미실행(요청 지시 준수). 통계역학 앙상블·열역학 섭동론(1차 누적전개) 유도, 준조화 격자동역학 $R(T)$ 분석, ASE `IsotropicMTKNPT` 및 `Li6PS5Cl` 열팽창 문헌 대조.
* **확인하지 못한 범위**: `disorder_ensemble_diffusion.py`, `melt_quench_uma.py`, `computational_methods_canonical.md` §3-1 실제 내용 및 설치된 ASE 버전의 `IsotropicMTKNPT` 세부 API.

---

**Final Verdict**: **GO (conditional)** for ratification.
(비준 전 잠금 조건 6건: ① Q7 G8에 1차 볼츠만 공분산 재가중항 $-\beta\,\text{Cov}(P_{\text{UMA,pot}}, \Delta U)$ 및 $\sigma(\beta\Delta U)$ 겹침 진단 추가, ② Q2 G6 고정 부피를 $\langle V \rangle_{\text{NPT}}(293\text{ K})$로 명시 및 G2 원소종별 등분배 검사 추가, ③ Q3 293 K 유연 셀 기각/재명명 임계값 사전 고정, ④ Q5 호핑 감시를 케이지 간(inter-cage) 도약으로 한정, ⑤ Q6 동역학 행렬 섭동 $\gamma_i$ 식 및 허수 모드 $> 1\%$ 미정의 임계값 고정, ⑥ Q8 G7 3×3×3 비교 기준선·`dt=1 fs` 통과 기준·비용 상한 시 G6/G8 비생략 규칙 명시.)
