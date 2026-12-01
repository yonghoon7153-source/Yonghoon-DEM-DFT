---
title: "FA 회신 (agy · ⚑보조) — 우주 K1 LPSCl 열팽창 α(T) 카드 2 차 반박 · GO (조건부 · P1 셋 + P2 다섯)"
date: 2026-12-01
updated: 2026-12-01
tags: [review, space-battery, thermal-expansion, md, npt, agy, reply, letter]
letter: FA
track: space-battery
channel: agy
kind: reply
status: 받음 2026-12-01 (사용자가 채팅에 붙인 글 · 인계 ZIP 없음 · ⚑보조 — agy 한 곳)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: external
effort: medium
claimType: mixed
evidenceScope: single-source
---

요청: `kb/reviews/agy_FA_prompt_space_k1_alpha_T_card_r2_2026_12_01.md`

> ⚑보조 — agy 회신 원문 (사용자가 채팅에 붙인 글 그대로 · 이번엔 인계 ZIP 이 없어 해시가 없다 · 수식 표기가 세 번씩 겹친 것은 붙여넣기 때 렌더 글이 같이 복사된 것 — 그대로 둔다). agy 는 저장소를 못 보고 요청서 글만 봤다. 처분 = `claude_FA_reconcile_space_k1_alpha_T_card_r2_2026_12_01.md`.

---

[AGY 독립 리뷰] space_k1_thermal_expansion_r2 — GO (conditional) 요청: kb/reviews/<미제공 — 채팅 원문("[Space battery · K1 · thermal expansion · second round] ...") 직접 검토>
핵심 영향 요약
1라운드의 P1 6건과 추가 평형화 P1 1건이 모두 구조적으로 충실히 반영되었으며 P0 결함은 0건입니다. 1라운드에서 열어 두었던 호핑 수치 상한을 채우고 2라운드에서 확인된 구체적 P1 3건(Q3 G8 최소 독립 스냅샷 M≥20M \ge 20M≥20·공분산 SE 전파, Q4 333·353 K 케이지 간 도약 수치 상한 기입, Q6 비용 상한 미완결 결과의 정본 레지스트리 미등록·스테이징 보관)만 카드에 기입하면 즉시 비준(GO) 가능합니다.
항목별 검토 (Q1–Q8)
Q1 — change · P2 (`요청서 원문 대조` + `추론`, §2 Amendment 1) 1라운드 P1 7건 중 Q5의 333·353 K 호핑 수치 상한(Q4에서 확정)을 제외한 6건이 모두 실질적으로 폐쇄되었습니다. 새로 생긴 사소한 모호성 3건만 정리하면 됩니다: (1) §2 G8 문장이 `σ(βΔU) > 2`(섭동 검사 불가)와 `σ(βΔU) ≤ 2 & |δα| > 1×10⁻⁵ K⁻¹`(검사는 유효하며 UMA 편향 초과)을 같은 라벨로 묶음, (2) R(T)R(T)R(T)의 `D`가 질량 가중 동역학 행렬임 미명시, (3) 333 K 파일럿 과도응답 소멸 기준 정량화 필요.

* 최소 수정: (1) G8 실패 라벨을 `"non-perturbative mismatch (inconclusive)"` vs `"G8 fail (UMA bias exceeds threshold)"`로 분리. (2) R(T)R(T)R(T)의 `D`를 질량 가중 동역학 행렬, G2 원소별 TkinT_{\text{kin}}Tkin을 생산 구간 시간평균으로 명시. (3) 파일럿 과도응답 소멸 기준(예: 폐기 이후 첫 20 ps와 마지막 20 ps의 ln⁡V\ln VlnV가 2 SE 이내) 명시.

Q2 — OK · P2 (`요청서 원문 대조` + `추론`, §2 Q1 curvature rule) 두 감시 온도(233.15·353.15 K)를 포함해 7점으로 2차 곡률 ccc를 판정하는 것은 지렛대 팔을 넓혀 검정력을 높이는 사전등록 설계이며, 주 헤드라인 αˉV\bar{\alpha}_VαˉV는 항상 창 내부 5점으로 고정되므로 일관적이고 튜닝 여지가 없습니다. 블록평균 SE를 전파한 ∣c∣≥2σc|c| \ge 2\sigma_c∣c∣≥2σc 기준도 끝값 병기 트리거로 적절합니다.

* 최소 수정: ccc와 σc\sigma_cσc가 3개 배열 평균 기준임을 한 어절 명시.

Q3 — change · P1 (`요청서 원문 대조` + `추론`, §2 G8 reweighting, §4 Q3) 52원자 스냅샷에서 `σ(βΔU) > 2`(Neff/N≈e−4≈1.8%N_{\text{eff}}/N \approx e^{-4} \approx 1.8\%Neff/N≈e−4≈1.8%)와 공분산 포함 ∣δα∣≤1×10−5 K−1|\delta\alpha| \le 1\times 10^{-5}\text{ K}^{-1}∣δα∣≤1×10−5 K−1 기준은 모두 물리적으로 타당합니다. 그러나 표본 공분산 Cov(PUMA,pot,ΔU)\text{Cov}(P_{\text{UMA,pot}}, \Delta U)Cov(PUMA,pot,ΔU)는 표본 평균보다 추론 분산이 훨씬 커서, 5장이나 10장으로는 공분산 추정치가 크게 흔들립니다.

* 최소 수정: 온도당 최소 M≥20M \ge 20M≥20장의 독립 스냅샷(간격 ≥2τV\ge 2\tau_V≥2τV, 예: ≥4 ps\ge 4\text{ ps}≥4 ps; 5장 프로브는 20장과 40장 사이 선택용으로만 사용)을 하한으로 고정하고, 스냅샷 부트스트랩(또는 해석적 공분산 SE)으로 공분산 불확실성을 G8의 2σ2\sigma2σ 판정에 전파.

Q4 — change · P1 (`요청서 원문 대조` + `추론`, §2 Q5 hop monitor, §4 Q4) 케이지 경계 열진동 재교차를 거르려면 지속 이탈 시간(≥2 ps\ge 2\text{ ps}≥2 ps)이 필요하며, 416원자 셀(NLi=192N_{\text{Li}} = 192NLi=192)에서 초기 케이지를 지속 이탈한 Li 비율 fhopf_{\text{hop}}fhop을 기준으로 삼는 것이 명확합니다. “플래그만 달고 제외하지 않음”은 G2 정상성이 실제 부피 드리프트 탈락 게이트로 작동하는 한 사후 데이터 삭제 편향을 막는 올바른 정책입니다.

* 최소 수정: 파일럿 전 카드에 고정: 지속 케이지 간 도약 = 초기 케이지 이탈 후 ≥2 ps\ge 2\text{ ps}≥2 ps 유지; 상한 333 K fhop≤5%f_{\text{hop}} \le 5\%fhop≤5%(≤9/192\le 9/192≤9/192), 353 K fhop≤10%f_{\text{hop}} \le 10\%fhop≤10%(≤19/192\le 19/192≤19/192); 초과 시 `"configuration changed"` 플래그(부피 드리프트는 G2가 차단, 단 333 K에서 ≥2\ge 2≥2개 배열이 fhop>20%f_{\text{hop}} > 20\%fhop>20%이면 헤드라인에 `"partially mobile at 333 K"` 라벨 병기).

Q5 — change · P2 (`요청서 원문 대조` + `추론`, §2 Q3, §3 decision 1 & 6, §4 Q5) 절대값 αˉV\bar{\alpha}_VαˉV는 내부 모델 값이며 고정 형상 αV,iso\alpha_{V,\text{iso}}αV,iso는 잘 정의된 제약 열역학 미분이므로, 유연 셀 임계값(`1.5°`, `1.5%`, `1.0%`) 초과 시 새 이름으로 보고하고 보류하지 않는 것이 맞습니다(단, `PS4` 결합 파손이나 부피 차 >5%> 5\%>5% 같은 파국적 붕괴 시에는 보류). 임계값은 셀 크기·길이에 의존하는 요동 크기가 아니라 고정 물리 임계값을 유지하되 2σ2\sigma2σ 통계 유의성을 병행해야 합니다.

* 최소 수정: 고정 임계값(`1.5°`, `1.5%`, `1.0%`, 각각 >2σ> 2\sigma>2σ 유의성 병행) 유지 및 파국적 붕괴(`PS4` 파손 또는 부피 차 >5%> 5\%>5%) 시에만 헤드라인 보류 조항 추가.

Q6 — change · P1 (`요청서 원문 대조` + `추론`, §2 Q8 cap, §3 decision 5, §4 Q6) 숫자가 일단 정본 내부 레지스트리(`db/properties/`)에 기록되면 후속 스크립트나 공동 연구자가 `"provisional"` 라벨을 놓치고 스칼라만 인용할 위험이 큽니다.

* 최소 수정: 비용 상한으로 G6·G8 완료 전 중단된 결과는 정본 내부 레지스트리에 쓰지 말고 별도 스테이징/미비준 아카이브에만 보관하며, G6·G8 완료 후에만 정본으로 승격.

Q7 — change · P2 (`요청서 원문 대조` + `추론`, §3 decision 4, §4 Q7) 수 주에 걸친 실행 중 라이브러리·드라이버가 무심코 갱신될 수 있으므로 매 작업 시작 시 환경 해시 점검이 필요하며, (T,c)(T, c)(T,c) 순서를 교차/무작위화하면 느린 드리프트와 TTT의 상관을 끊고 고온단 이상을 조기 포착할 수 있습니다.

* 최소 수정: 매 작업 시작 시 `(UMA 체크포인트 SHA-256, ASE/PyTorch/CUDA/드라이버 버전)` 기록·일치 검증(불일치 시 중단) 및 333 K 파일럿 이후 (T,c)(T, c)(T,c) 실행 순서 교차/무작위화.

Q8 — OK · P2 (`요청서 원문 대조` + `추론`, §3 decision 5, §4 Q8) Q3·Q4·Q6의 P1 3건 외에 미정의·사후 튜닝 허점은 없습니다.

* 최소 수정: 최소 세트(~200 GPU-h) 및 상한(450 GPU-h)의 사전 선언 중단 순서 목록을 파일럿 전 동결 카드에 명시.

Q1–Q8 외 추가 P0/P1 사항

* 없음.
