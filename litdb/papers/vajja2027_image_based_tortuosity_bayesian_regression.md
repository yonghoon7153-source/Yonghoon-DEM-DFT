<!-- digest 2026-12-06 · Claude API (litdb-curator 절차) — 표준 digest (paper-level STANDALONE · 병렬 실행 · 공유 파일은 메인 세션이 합친다).
     그림 크롭 18 장 (본문 그림 13 + 본문 표 5) · 전부 도구 (tools/litdb/extract_figures.py) · 손 크롭 없음 · SI 없음 (원문에 부속 자료 언급 없음).
     첨부로 본 그림 13 장: fig_1 · fig_2 · fig_3 · fig_4 · fig_5 · fig_6 · fig_7 · fig_8 · fig_9 · fig_10 · fig_11 · fig_12 · fig_13.
       정량 그림 (Fig. 2 · 5 · 6 · 7 · 8 · 9 · 10 · 11 · 13) 은 패널마다 [판독] 으로 읽었고, 정성 그림 (Fig. 1 · 3 · 4 · 12) 은 보이는 것만 적었다.
     안 본 크롭 5 장: tab_1 · tab_2 · tab_3 · tab_4 · tab_5 — 표 숫자는 PDF 글 층으로 읽고 쪽 그림 (p.3 · p.4 · p.7 · p.8 · p.10) 으로 숫자를 한 번 더 대조했다 (쪽 그림으로 봄 · 크롭 아님).
     쪽 표기: PDF 쪽 = 인쇄 쪽 (1–11 · 논문 번호 126092 · p.1 에는 쪽 번호가 인쇄되지 않고 p.2–11 은 아래에 인쇄).
     우리 값은 [D] 기준선 표와 [F] 에 적힌 서술 외에는 싣지 않는다 — DEM · 복셀 · LHS ML 의 우리 숫자는 이 실행에서 볼 수 없다. -->

# Image-based prediction of tortuosity in lithium-ion battery electrodes using Bayesian regression — Vajja et al. (*J. Energy Storage* **2027**, 187, 126092)

> slug `vajja2027_image_based_tortuosity_bayesian_regression` · DOI `10.1016/j.est.2026.126092` · type `영상 기반 대리 모형 (ML · Bayesian 선형 회귀) + 복셀 정상 확산 (TauFactor) · 실험 = 공개 X-ray CT 자료 재사용 · 원자 단위 계산 0` · PDF `litdb/inbox/dem_api_20261206/1. Image-based prediction of tortuosity in lithium-ion battery electrodes using Bayesian regression.pdf` (본문 11 pp · SI 없음) · digested `2026-12-06` · status ✅ · 태그 **[외부]**
> elements: Li, Ni, Mn, Co
> methods: —  (해당 없음 — 목록 기법 0 · TauFactor 복셀 정상 확산 (Laplace · 유한 차분) · PoreSpy RSA 부분 겹침 구 채움 · ImageJ 3D Suite 3D watershed · PCA / Truncated SVD / Gaussian random projection · PyMC Bayesian 선형 회귀 (NUTS) · Ridge / ElasticNet / Random Forest / Gradient Boosting · Bruggeman 기준선)
> 작성: Claude API (모델 [가림] · 추론 xhigh) · 2026-12-06 · 메인 세션 대조 2026-12-06 (반입 조수가 원문 PDF 와 [인쇄] 값 약 85 개를 대조 · 다름 0 · 카드 산술 표본 다시 셈 = 같음 · 고친 곳 = 배치 README)

> **저자**: Jaya Vikeswara Rao Vajja (a) · Brian Chuanyu Chang (a) · Meghana Sudarshan (a) · Allen L. Garner (b, c) · Vikas Tomar\* (a) — a = School of Aeronautics and Astronautics Engineering, Purdue University · b = School of Nuclear Engineering, Purdue University · c = Elmore Family School of Electrical and Computer Engineering, Purdue University (모두 West Lafayette, IN 47907, USA). 교신 = V. Tomar. [인쇄] p.1
> 접수 2026-06-21 · 수정본 2026-11-06 · 수락 2026-11-26 · 온라인 2026-12-03 · *Journal of Energy Storage* 187 (2027) 126092 · 'Research Papers' 란 · © 2026 Elsevier Ltd. "All rights are reserved, including those for text and data mining, AI training, and similar technologies." (OA 아님) [인쇄] p.1
> 자금: Office of Naval Research NEPTUNE Program (Grant No. N00014-25-1-2206) · Purdue School of Aeronautics and Astronautics [인쇄] p.11. 자료: "Data will be made available on request." · 코드 공개 언급 없음 [인쇄] p.11. 이해충돌 없음 (원문).
> CRediT (원문 p.10): Vajja = 초안 · 검토 · 시각화 · 검증 · 소프트웨어 · 방법 · 조사 · 형식 분석 · 자료 정리 · 구상 / Chang = 초안 · 시각화 · 소프트웨어 · 방법 · 조사 · 형식 분석 · 자료 정리 · 구상 / Sudarshan = 초안 · 검토 · 시각화 · 검증 · 방법 · 형식 분석 / Garner = 검토 · 시각화 · 검증 · 자원 · 조사 · 자금 · 형식 분석 / Tomar = 검토 · 시각화 · 검증 · 지도 · 자원 · 과제 관리 · 조사 · 자금 · 형식 분석 · 구상.
> Jeff Sakamoto 는 저자가 아니고 참고문헌 40 편에도 없다 (p.11 쪽 그림으로 확인).
> 🎤 관련 발표: 이 실행에서는 `litdb/talks/*` 인입 대기열을 볼 수 없다 — 메인 세션이 grep 한다.
> 자료 출처 계보: 실측 7 부피 = NREL Battery Materials Library 의 Toda NMC532 자료 (Usseglio-Viretta et al. [23] *J. Electrochem. Soc.* 165 (2018) A3403–A3426 · [24] *ECS Trans.* 77 (2017) 1095–1118 · [26] 웹 자료) · τ 계산 = TauFactor (Cooper et al. [18] *SoftwareX* 5 (2016) 203–210) · 생성기 = PoreSpy (Gostick et al. [27] *J. Open Source Softw.* 4 (2019) 1296) · 회귀 = PyMC (Salvatier et al. [31] *PeerJ Comput. Sci.* 2 (2016) e55). 서지는 p.11 그대로.

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

(1저자 12-06 저녁 요청 네 질문. 값 표지: [인쇄] 원문 인쇄 · [판독] 그림 판독 (눈금 · 오차 같이) · [카드 산술] 인쇄·판독값으로 계산 · [미확인] 원문 전체에 없음.)

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| ①-1 그들의 'tortuosity' 는 어느 양인가 — 식 그대로 | Eq. (1) `∇²C = 0` (C = 무차원 농도장) · Eq. (2a) `F_p = −A_cv D (ε/τ) (ΔC/L_cv)` · Eq. (2b) `F_cv = −A_cv D (ΔC/L_cv)` · Eq. (3) `τ = ε F_cv / F_p`. 원문: "Taking the ratio of these fluxes and rearranging yields the commonly used expression for tortuosity". ⇒ 계산한 τ 는 `D_eff/D = ε/τ` 에 들어가는 **tortuosity factor (수송 · 제곱 쪽)** 다. 경로 길이 비 (제곱근 쪽) 가 아니다. | [인쇄] p.2 Eq. 1–3 |
| ①-2 같은 규약의 σ 꼴 · 표 값 검산 | p.4 "The relation between tortuosity and porosity is given by τ = σ_bulk ε σ_eff^−1." (σ_eff/σ_bulk = ε/τ · 같은 규약). Table 2 의 `D_rel` 이 7 행 모두 ε/τ 와 맞는다: 1CAL 0.368/2.07 = 0.178 · 2CAL 0.376/2.21 = 0.170 · 3CAL 0.365/2.2 = 0.166 · 4CAL 0.336/2.47 = 0.136 · 1UNCAL 0.491/1.56 = 0.315 (인쇄 0.314) · 2UNCAL 0.518/1.47 = 0.352 (인쇄 0.353) · 3UNCAL 0.474/2.02 = 0.235 (인쇄 0.234). 끝자리 차는 τ 의 반올림 (±0.005) 안이다. | [인쇄] p.4 · Table 2 · [카드 산술] |
| ①-3 말로 한 정의는 경로 비 | p.1 "Tortuosity, defined as the ratio of the actual ion transport path to the shortest straight path" · p.2 "tortuosity may be expressed as the ratio of a representative transport-path length through the pore network to the straight-line distance across the electrode in the direction of transport [25]". 말 정의 = 경로 비 (기하), 계산 = factor. 원문은 둘을 가르지 않고 같은 기호 τ 를 쓴다. 기하 경로 비 τ_geo 는 계산하지 않았다 — 원문에 없음. | [인쇄] p.1 · p.2 |
| ①-4 Bruggeman 식과 그린 곡선이 다르다 | Eq. (8) "τ = ε^−α" · 고정 α = 1 · 훈련 보정 α = 1.1002 [인쇄]. Fig. 8 의 두 곡선은 고정 = τ ≈ ε^−0.50 · 보정 = τ ≈ ε^−0.55 를 따른다 (ε = 0.325 에서 곡선 ≈1.75 · ≈1.85 [판독 ±0.01]; Eq. 8 그대로면 0.325^−1 = 3.08 · 0.325^−1.1002 = 3.44). holdout RMSE 0.1999 (고정) 도 ε^−0.5 쪽 크기이고 τ = 1/ε 이면 오차가 ≈1 수준이 된다. ⇒ 실제로 쓴 식은 τ = ε^−α/2 꼴 (= `D_eff/D = ε^(1+α/2)` · α = 1 이면 고전 Bruggeman ε^1.5). §14 원문 내부 불일치 ①. | [인쇄] p.7 Eq. 8 · [판독] Fig. 8 · [카드 산술] |
| ①-5 우리 τ 규약과 대조 | 그들 τ ↔ 우리 **tau2 (수송 tortuosity)** 쪽. **τ_geo (기하) 와 짝짓지 않는다.** 그들 τ 범위 = 실측 1.47–2.47 [인쇄 Table 2] · 합성 ≈1.47–1.99 [판독 Fig. 8 ±0.01]. 다만 전도 상이 다르다 (그들 = 기공 · 전해액 상 / 우리 = SE 상) — ④ 참조. | [인쇄] Table 2 · [판독] Fig. 8 |
| ②-1 '다공도만 ≈ 영상' 결론 문장 | Abstract: "Cross-validated ablation showed limited incremental predictive benefit from incorporating image features compared with porosity only inputs." · p.10: "Cross-validated ablation showed no material improvement from adding image features to porosity for Ridge regression in the present dataset." | [인쇄] p.1 · p.10 |
| ②-2 잠근 holdout (n = 32 = 합성 30 + 실측 2) | Bayesian (PCA 15 + 다공도) RMSE 0.1677 · MAE 0.0849 · R² 0.0372 / **훈련 보정 Bruggeman (다공도만 · α 1 개)** RMSE 0.1648 · MAE 0.0833 · R² 0.0699 / ElasticNet 0.1675 · 0.0846 · 0.0396 / Ridge 0.1678 · 0.0850 · 0.0363 / Gradient Boosting 0.1682 · 0.0785 · 0.0319 / Random Forest 0.1699 · 0.0703 · 0.0114 / 고정 α = 1: 0.1999 · 0.1200 · −0.3684. Bayesian − 보정 Bruggeman = +0.0029 RMSE (+1.8 %). | [인쇄] Table 5 p.10 · Abstract · [카드 산술] |
| ②-3 개발 CV ablation (Ridge · 같은 fold) | 다공도만 0.0938 ± 0.0226 (R² 0.0526 ± 0.2217) · 영상만 0.0960 ± 0.0207 (R² 0.0133 ± 0.0819) · 영상 + 다공도 0.0944 ± 0.0211 (R² 0.0412 ± 0.1697). 다공도만이 결합보다 0.0006 낮다 = fold SD (≈0.021) 의 ≈3 %. 영상만은 다공도만보다 0.0022 높다 (≈0.1 SD). | [인쇄] Table 3 p.7 · p.7 본문 · [카드 산술] |
| ②-4 '거의 같다' 의 실체 = 둘 다 설명력 ≈ 0 | R² 가 CV 0.01–0.06 · holdout 0.04–0.07 [인쇄]. 합성 holdout: RMSE 0.0761 · R² 0.0065 [인쇄 Table 4] → 합성 holdout τ 의 (모집단) 표준편차 = 0.0761/√(1−0.0065) ≈ 0.076 = 평균만 찍어도 같은 오차 [카드 산술]. Fig. 9 의 예측값은 1.69–1.77 범위 (≈0.08 폭) 인데 관측은 1.56–2.47 [판독 · 축 0.25 간격 보간 ±0.01]. | [인쇄] Table 4 · [카드 산술] · [판독] Fig. 9 |
| ②-5 pooled 오차의 주인 | MSE_pooled = (30 × 0.0761² + 2 × 0.6026²)/32 = 0.02812 → √ = 0.1677 (인쇄값 재현). **실측 2 개가 MSE 의 81 %** (0.7263/0.9000). holdout 분산 = MSE/(1−R²) ≈ 0.0292 가 Table 5 의 일곱 행에서 모두 같게 나와 (0.02920–0.02921) 표 안 숫자들은 서로 맞는다. | [카드 산술] Table 4 · Table 5 |
| ②-6 다른 축 (축소기 · 해상도 · 성분 수) | PCA 15 0.0944 ± 0.0211 · Truncated SVD 0.0948 ± 0.0205 · Gaussian random projection 0.1013 ± 0.0139 (R² −0.1503 ± 0.2573) · 해상도 128 × 128 0.0934 ± 0.0214 · 200 × 200 0.0937 ± 0.0213 · 300 × 300 0.0944 ± 0.0211 (낮은 해상도가 근소하게 낫다) [인쇄]. Fig. 7a: 5–25 성분 RMSE ≈0.0944–0.0960 · 30–50 성분 ≈0.097–0.101 [판독 ±0.0007] — 15 가 최저지만 차는 SD 의 1/10 이하. | [인쇄] Table 3 · p.5 · [판독] Fig. 7 |
| ②-7 영상 특징이 왜 비는가 — 그림에서 본 것 | Fig. 5: PC1 ≈0.0134 · PC2 ≈0.0091 → PC50 ≈0.0078 (거의 평평) · 50 성분 누적 ≈0.42 · 15 성분 누적 ≈0.13–0.14 [판독 ±0.0002 · ±0.005]. 개발 125 개 기준 성분당 평균 1/(125−1) = 0.0081 과 같은 크기 [카드 산술] = 영상 사이에 공통 저차원 구조가 거의 없다 (우리 해석). Fig. 10 교차 판독: 같은 ε ≈ 0.426 의 합성 holdout 세 개가 관측 τ 1.565 · 1.585 · 1.97 인데 예측은 셋 다 ≈1.69 — 영상이 띠 위 이상 실현 (τ +0.4) 을 못 잡는다. | [판독] Fig. 5 · Fig. 10 · [카드 산술] |
| ②-8 저자의 원인 가설 (검증 안 함) | 합성 다수 · 2D 외면 6 장의 한계 · PCA 가 수송 무관 분산을 보존 · 구 채움의 형상 한계 — 저자 스스로 "These are plausible explanations rather than individually verified causes." | [인쇄] p.7 |
| ②-9 우리와 견줄 점 | 우리 LHS ML (194 행 · porosity–σ–CN 재적합) · d_h 접힘은 '한두 기술자로 접히는가' 를 묻는 같은 꼴의 질문이다. 이 논문은 '1 매개 다공도 기준선이 영상 ML 과 동률 이상' 의 사례지만 R² ≈ 0 이라 검정력이 약하다. 우리 쪽에 옮길 대조 규칙: (a) 다공도-only 기준선 (보정 Bruggeman 꼴) 을 같은 fold 에 반드시 두고 (b) 차이를 fold SD 와 함께 쓰고 (c) R² 가 0 근처면 '동률' 이 아니라 '둘 다 설명 못 함' 으로 쓴다. 우리 쪽 수치는 [D] 에 없음. | 우리 해석 |
| ③-1 자료 구성 | 합성 150 (PoreSpy RSA · clearance −1 voxel · 300 × 300 × 300 복셀 중앙 자름 · 목표 입자 수 15,000–25,000 연속 층화 · NMC532 입도 분포를 '경미하게' 재표집) + 실측 NMC532 7 (NREL · Toda NMC532 · Argonne CAMP 제작 · UCL X-ray CT). | [인쇄] p.2–3 · Table 1 |
| ③-2 원천 통제 holdout | "a fixed source-controlled final holdout created before any learned preprocessing" · 합성 30 + 실측 2 = 32 잠금 · 개발/훈련 = 합성 120 + 실측 5 = 125. 영상 척도 · PCA · 다공도 척도 · 보정 Bruggeman α 모두 holdout 없이 맞추고 holdout 에는 한 번 적용. | [인쇄] p.2 · p.5 · p.6 |
| ③-3 반복 원천 층화 CV | 개발 집합 안에서만: PCA 성분 수 (5–50) · ablation · 축소기 · 해상도 · 결정론 기준선. 각 fold 에서 scaler · 축소기를 fold-훈련에 맞추고 fold-검증엔 그대로 적용. **fold 수 · 반복 수 · 층화 규칙 세부 · holdout 실측 2 개 고른 방식 · Ridge α · ElasticNet · RF · GB 초매개 = [미확인]**. | [인쇄] p.5 · p.6 · [미확인] |
| ③-4 우리 중첩 CV 와의 차 | 원문은 중첩이 아니다: 한 층 CV 로 고르고 (선택 편향이 CV 15 성분 값 0.0944 에 남음) 잠근 holdout 1 회로 보고. 중첩 CV 는 선택까지 바깥 fold 로 감싸 모든 표본이 한 번씩 시험값이 되지만, 원문은 시험값이 32 개 (실측 2) 뿐이고 holdout 지표에 구간 · bootstrap 이 없다. Fig. 7 의 선택 모형은 Ridge 다 (본문 p.5 의 15 성분 CV 값 0.0944 ± 0.0211 · R² 0.0412 ± 0.1697 이 Table 3 의 'Image + porosity (Ridge)' 행과 같은 숫자). | [인쇄] p.5 · Table 3 · [카드 산술] · 우리 해석 |
| ③-5 실측 2 개 holdout 의 한계 | 실측 RMSE 0.6026 · MAE 0.5884 [인쇄] → 두 잔차 (둘 다 양수) 연립 = 0.718 · 0.458 [카드 산술] — Fig. 10a 판독 ≈0.72 · ≈0.46 과 같다. (ε, τ) ≈ (0.336, 2.47) · (0.365, 2.20) [판독 Fig. 9 · 10] = Table 2 의 **4CAL · 3CAL** (원문은 이름을 밝히지 않음). 둘 다 캘린더 · 저다공도 · 4CAL 의 τ 2.47 은 개발 실측 최대 2.21 (2CAL) · 합성 최대 ≈1.99 를 넘는 외삽. 둘 다 95 % 예측 구간 밖 (위 끝 ≈1.93 · ≈1.945 [판독]). 예측 SD 는 합성과 같은 ≈0.096 · ≈0.098 [판독 Fig. 10c,d] — 모형이 '모른다' 고 표시하지 않는다. | [인쇄] Table 4 · [카드 산술] · [판독] Fig. 9 · 10 |
| ③-6 저자가 인정한 것 | "However, with only two real volumes in the holdout set, statistically robust conclusions regarding real electrode predictive accuracy and generalization cannot yet be established." | [인쇄] p.10 |
| ④-1 옮길 수 있는 것 — 수송 문제의 꼴 | 복셀 위 정상 확산 Laplace (Eq. 1) · 마주 보는 두 면 Dirichlet (C = 0 · C = 1) + 나머지 네 면 Neumann (zero flux) · `τ = ε F_cv/F_p` · `D_rel = ε/τ` 검산 · through-plane (z) 한 방향. 우리 SE 상 복셀 수송도 같은 꼴로 쓸 수 있다 (전도 상만 바꿈). | [인쇄] p.2 · p.3 |
| ④-2 옮길 수 있는 것 — 평가 설계 | (a) 1 매개 보정 Bruggeman 을 훈련에서만 맞춰 같은 holdout 에 대는 기준선 (b) 원천 (합성 / 실측) 별 지표 분리 (c) 학습된 전처리 전에 holdout 고정 (d) in-sample Bayesian R² 와 시험 R² 를 다른 이름으로 부르기. | [인쇄] p.6 · p.7 · p.8 |
| ④-3 옮길 수 있는 것 — 합성 → 실측 간격의 크기 감 | 부분 겹침 구 채움의 τ 는 거의 Bruggeman 띠 (띠 자체 ≈ ε^−0.46) 에 붙고, 같은 ε 의 실측 캘린더 전극은 띠보다 1.20–1.40 배 높다 (UNCAL 1.06–1.35 배). 구 채움만으로 학습하면 실측 τ 를 낮게 본다. | [판독] Fig. 8 (±0.02) · [카드 산술] |
| ④-4 옮기면 안 되는 것 — 상 | 그들 전도 상 = 기공 (전해액이 채움) · 입자 (NMC) = 비전도. 우리 SE 상은 **입자 쪽이 전도 상** — 연결이 입자 사이 접촉 목에 매이는데, 원문 생성기의 목은 'clearance −1 voxel' 이 정한 복셀 겹침이다 (원문은 이를 "particle contact and local agglomeration" 의 표현이라고만 함). 기공 상 결과 (τ–ε 띠 · α) 를 SE 상 τ 에 쓰지 않는다. | [인쇄] p.3 · 우리 해석 |
| ④-5 옮기면 안 되는 것 — 숫자 | τ 1.47–2.47 · α = 1.1002 · RMSE 들은 NMC532 기공 상 · ε 0.33–0.52 · 복셀 298/398 nm · z 방향 조건의 값 — 우리 db 값과 섞지 않는다. | [인쇄] Table 2 · p.7 |
| ④-6 옮기면 안 되는 것 — '영상 무용' 의 일반화 | 이 결론은 (a) 외면 6 장 (내부 단면 아님) (b) 화소 PCA (c) R² ≈ 0 인 자료에서 나왔다 — '2D 영상 기술자는 쓸모없다' 로 옮기지 않는다. 저자도 "transport-informed descriptors" 를 다음 과제로 둔다 (p.7). | [인쇄] p.7 |
| ④-7 우리 접촉망 기술자와의 접점 | 원문 생성기 기술자 = 다공도 · 입도 둘뿐 · "connectivity, constriction factor, and triple-phase boundary density" 는 넣지 않았다 (p.10). 배위수 (CN) 같은 접촉망 기술자는 원문에 없음. | [인쇄] p.10 |

**질문별 한 줄 답**
- ① 그들의 τ 는 `D_eff/D = ε/τ` 의 **tortuosity factor** (우리 tau2 쪽) 다. 말 정의 (경로 비) 와 계산 (factor) 이 섞여 있고, Bruggeman Eq. 8 은 그린 곡선 · RMSE 와 지수가 2 배 어긋난다 (곡선 = ε^−α/2).
- ② 근거 = holdout RMSE 0.1677 (Bayesian) vs 0.1648 (보정 Bruggeman) · CV 0.0944 (영상 + 다공도) vs 0.0938 (다공도만). 그러나 모든 R² 가 0–0.07 이고 holdout MSE 의 81 % 가 실측 2 개라, '동률' 은 '둘 다 거의 설명 못 함' 의 동률이다.
- ③ 원천 통제 holdout + 한 층 반복 원천 층화 CV (중첩 아님 · fold/반복 수 [미확인]). 실측 holdout 2 개 (판독상 4CAL · 3CAL) 는 둘 다 예측 구간 밖이고 예측 SD 는 합성과 같다.
- ④ BC · τ 정의 · 평가 설계 · 합성→실측 간격 크기는 옮길 수 있다. 기공 상 τ 수치 · α · '영상 무용' 결론은 SE 상 (고체 · 접촉 목 지배) 으로 옮기지 않는다.

---

## 1. 한 줄 요약

NREL 의 실측 NMC532 양극 X-ray CT 부피 7 개와 그 입도 통계로 만든 부분 겹침 구 채움 합성 부피 150 개에서 TauFactor 로 기공 상 through-plane **tortuosity factor** 를 구하고, 다공도 + 외면 2D 영상 6 장 (PCA 15 성분) 으로 이를 예측하는 Bayesian 선형 회귀 대리 모형을 만들었다 — 잠근 holdout 32 개에서 RMSE 0.1677 · 시험 R² 0.0372 로 Ridge · ElasticNet 과 같고 **다공도만 쓰는 1 매개 보정 Bruggeman (RMSE 0.1648) 보다 근소하게 나쁘며**, 영상 특징은 다공도에 더해 주는 것이 없고 실측 holdout 2 개의 RMSE 0.6026 이 합성 0.0761 의 8 배라, 저자는 기여를 '점 예측 개선' 이 아닌 '불확실성을 내는 대리 모형 + 평가 틀' 로 낮춰 말한다. 우리 판독으로는 그 불확실성도 실측 (형상 영역 밖) 을 표시하지 못한다.

---

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| J. V. R. Vajja, B. C. Chang, M. Sudarshan, A. L. Garner, V. Tomar (Purdue) | *J. Energy Storage* 187 (2027) 126092 · 온라인 2026-12-03 | 10.1016/j.est.2026.126092 | NMC532 양극 (Toda) 기공 상 · 정성 시험에 NMC · LCO SEM | 영상 기반 ML 대리 모형 + 복셀 정상 확산 (TauFactor) · 공개 CT 자료 재사용 · 원자 단위 계산 0 |

**동기 (서론 · p.1–2)**
- τ 측정 방법마다 한계: EIS 는 "relies heavily on assumptions, such as minimal electronic resistance, which may not always hold [4]" · X-ray 단층은 "limited resolution of nanoscale features and are subject to reconstruction uncertainties [12–14]" · 계산은 "often yield higher impedance than experimental methods because applying precise boundary conditions is difficult [11]" · polarization-interrupt · blocking-electrolyte 는 젖음 · 누액 문제 [16]. [인쇄] p.2
- Bruggeman 관계는 "oversimplify the complexity of real-world electrode microstructures and fail to provide uncertainty estimates" · TauFactor 는 정확하지만 3D 고해상도 스캔이 필요하고, 3D 자료 (X-ray CT · FIB-SEM) 획득이 "major bottleneck". [인쇄] p.2
- 그래서: 실험 기술자 (다공도 · 입도) 로 합성 구조를 대량 생성하고, 2D 영상 6 장 + 다공도로 τ 를 예측하는 Bayesian 선형 회귀 — "built-in uncertainty quantification". [인쇄] p.2

**질문 (저자 틀)**: 2D 직교 영상 6 장과 다공도만으로 기공 상 τ 를 예측할 수 있나, 그리고 그 예측에 믿을 만한 불확실성을 붙일 수 있나.

**답 (원문이 내린 것)**: 점 예측은 표준 회귀 · 보정 Bruggeman 과 같은 수준이고 영상은 다공도에 더하는 것이 없다. 실측 전이가 주 한계. 기여 = "an uncertainty-aware image/porosity surrogate and an evaluation framework" (p.8).

---

## 3. 핵심 수치 총정리 ★

### 3a. 실측 NMC532 7 부피 — Table 1 + Table 2 병합 (★ 질문 ① · ③)

| 표본 | 캘린더 | ε Table 1 (%) | ε Table 2 (%) | 활물질 면밀도 (mg/cm²) | 부피 (복셀) | 복셀 (nm) | 크기 (μm) | τ | D_rel | ε/τ 검산 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1UNCAL | No | 49.1 | 49.1 | 29.78 | 581 × 613 × 367 | 398 | 231 × 244 × 146 | 1.56 | 0.314 | 0.315 |
| 1CAL | Yes | 36.8 | 36.8 | 29.78 | 600 × 604 × 256 | **298** | 179 × 180 × 76.3 | 2.07 | 0.178 | 0.178 |
| 2UNCAL | No | 51.8 | 51.8 | 24.65 | 621 × 646 × 212 | 398 | 247 × 257 × 84.4 | 1.47 | 0.353 | 0.352 |
| 2CAL | Yes | **37.5** | **37.6** | 24.65 | 627 × 607 × 171 | 398 | 250 × 242 × 68.1 | 2.21 | 0.17 | 0.170 |
| 3UNCAL | No | 47.4 | 47.4 | 20.40 | 635 × 607 × 146 | 398 | 253 × 242 × 58.1 | 2.02 | 0.234 | 0.235 |
| 3CAL | Yes | **36.6** | **36.5** | 20.40 | 451 × 532 × 131 | 398 | 179 × 212 × 52.1 | 2.2 | 0.166 | 0.166 |
| 4CAL | Yes | **33.5** | **33.6** | 8.25 | 562 × 555 × **52** | 398 | 224 × 221 × 20.7 | 2.47 | 0.136 | 0.136 |

출처: Table 1 (p.3 · NREL Battery Materials Library 에서 "reproduced") · Table 2 (p.4 · "TauFactor-derived") [인쇄] · 마지막 칸 [카드 산술]. 굵은 다공도 = 두 표가 0.1 pp 다른 칸 (§14 ③).

- 요약 [인쇄] p.7: "porosity ranged from 33.6% to 51.8%, with a mean of 41.8% (standard deviation 7.3%), while tortuosity ranged from 1.47 to 2.47". Table 2 로 재계산: 평균 41.83 % · 표본 SD (n−1) 7.33 % [카드 산술] — 본문과 맞는다 (모집단 SD 면 6.79).
- 크기 칸 = 복셀 수 × 복셀 크기가 21 개 칸 모두 맞는다 (예: 4CAL 52 × 0.398 = 20.70 μm · 1CAL 256 × 0.298 = 76.29 μm) [카드 산술].
- 캘린더 효과 (같은 면밀도 쌍): 1 쌍 ε −12.3 pp · τ 1.56 → 2.07 (+0.51) / 2 쌍 ε −14.2 pp · τ 1.47 → 2.21 (+0.74) / 3 쌍 ε −10.9 pp · τ 2.02 → 2.2 (+0.18) [카드 산술 · Table 2]. 4CAL 은 짝 (UNCAL) 이 없다.
- holdout 실측 2 개 = 4CAL (ε 33.6 · τ 2.47) · 3CAL (ε 36.5 · τ 2.2) — 원문은 이름을 안 밝힘. 근거: Fig. 9 관측 τ ≈2.20 · ≈2.47 · Fig. 10b,c 다공도 ≈0.336 · ≈0.365 [판독 ±0.003] 이 Table 2 와 맞음 (2CAL 은 ε 0.376 이라 0.365 와 0.011 떨어짐).
- through-plane z 길이: 4CAL 은 **52 복셀 (20.7 μm)** 뿐이다. Fig. 2 평균 반경 ≈6.4 복셀 (§3b) 을 쓰면 z 가 평균 지름 (≈12.8 복셀) 의 ≈4 배 [카드 산술 · Fig. 2 가 398 nm 표본 기준이라는 가정 — 어느 표본인지 [미확인]]. 가장 높은 τ 를 가진 표본이 가장 얇은 표본이다.

### 3b. 합성 라이브러리 · 입도 (Fig. 2 판독)

**생성 조건** [인쇄] p.3: PoreSpy RSA · clearance −1 voxel (부분 겹침 허용) · 150 개 독립 seed · 목표 입자 수 15,000–25,000 "stratified continuously" · 매 실현마다 NMC532 입도 분포를 "mildly resampled around its empirical probabilities" · 300 × 300 × 300 복셀로 중앙 자름 · 실현 다공도 · seed · 목표 입자 수 · 입도 가중치를 메타자료로 저장. 다공도는 "by adjusting the total particle count" 로 바꿨다 (p.10).

**Fig. 2 — 입도 히스토그램 (중앙 거리 to surface, 복셀)** [판독 · 막대 중심이 정수 (3–17) · y 눈금 20 간격 보간 · 오차 ±1]

| 반경 (복셀) | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 빈도 | ≈5 | ≈48 | ≈32 | ≈29 | ≈22 | ≈22 | ≈10 | ≈3 | ≈7 | ≈4 | ≈2 | ≈2 | ≈1 | 0 | ≈1 |

- 합계 ≈188 입자 · 최빈 4 복셀 · 중앙값 6 복셀 · 평균 ≈6.4 복셀 · 최대 17 복셀 [카드 산술 · 판독값으로]. 오른쪽 꼬리가 긴 분포.
- 물리 크기 환산은 표본이 정해져야 한다 — 398 nm 면 최빈 ≈1.6 μm · 평균 ≈2.5 μm · 최대 ≈6.8 μm (반경) / 298 nm 면 ≈1.2 · ≈1.9 · ≈5.1 μm [카드 산술 · 어느 표본을 분할했는지 [미확인]]. 합성 부피의 복셀 물리 크기도 [미확인] (300 복셀 = 89.4 μm (298 nm) 또는 119.4 μm (398 nm)).
- 히스토그램 합 ≈188 개는 실측 부피 하나 (예: 581 × 613 × 367 복셀) 에 들어갈 입자 수보다 훨씬 적다 — 부분 부피에서 셌는지 원문에 없음 [미확인].
- 생성 부피 크기: 평균 입자 부피 ≈ (4/3)π · E[r³] = (4/3)π · 409 ≈ 1.7 × 10³ 복셀 [카드 산술 · Σn·r³/Σn = 76,970/188] → 15,000–25,000 개면 2.6–4.3 × 10⁷ 복셀 (겹침 무시) 로 300³ = 2.7 × 10⁷ 을 넘는다 → 중앙 자르기 전 생성 부피는 300³ 보다 컸어야 한다. 자르기 전 크기 [미확인].

**합성 다공도 · τ 범위** [판독 Fig. 8 · x 눈금 0.025 · y 눈금 0.2 보간]: ε ≈0.328–0.495 (±0.003) · τ ≈1.47–1.99 (±0.01). 띠 (대다수 점) 는 (0.328, 1.775) → (0.40, 1.65) → (0.495, 1.47) — 두 끝점으로 지수 ln(1.775/1.47)/ln(0.495/0.328) ≈ 0.46 (±0.03) [카드 산술]. 띠에서 +0.1 이상 위로 뜬 점 ≈15 개 (±3).

### 3c. 특징 · 모형 설정

| 항목 | 값 | 표지 · 위치 |
|---|---|---|
| 영상 입력 | 3D 부피마다 외면 6 장 (top · bottom · left · right · front · back) | [인쇄] p.3 |
| 최종 면 해상도 | 300 × 300 (Table 3 의 '300 × 300' 행 = 'PCA (15 components)' 행 = 본문 선택값) | [인쇄] Table 3 · [카드 산술 — 같은 숫자로 추론] |
| 특징 벡터 길이 | 6 × 300 × 300 = 540,000 화소 | [카드 산술] |
| 축소 | PCA 15 성분 (scikit-learn · 성분 수 상한 = 특징 행렬의 작은 쪽 차원) | [인쇄] p.5 |
| 회귀 입력 | PCA 15 + 다공도 = 16 차원 → β ∈ ℝ¹⁶ + β₀ + σ = 18 매개 | [카드 산술] |
| 사전 분포 | β ~ N(0, 10² · I) · β₀ ~ N(0, 10²) · σ ~ HalfNormal(1) · "weakly informative" | [인쇄] p.6 |
| 추론 | PyMC · NUTS · 4 사슬 · 사슬당 1000 tuning + 1000 draws (= 4000 draws) | [인쇄] p.6 · [카드 산술] |
| 수렴 | 최대 R-hat 1.0027 · 최소 bulk ESS 3217.3 (= 4000 의 80 %) | [인쇄] p.6 · [카드 산술] |
| 반응 변수 척도 (y 표준화 여부) | — | [미확인] |

### 3d. 개발 집합 CV — Table 3 · Fig. 7

**Table 3** (p.7 · 개발 집합 · 같은 원천 층화 fold · holdout 안 씀) [인쇄]

| 분석 | 설정 | CV RMSE (mean ± SD) | CV R² (mean ± SD) |
|---|---|---|---|
| Feature ablation | Porosity only (Ridge) | 0.0938 ± 0.0226 | 0.0526 ± 0.2217 |
| Feature ablation | Image only (Ridge) | 0.0960 ± 0.0207 | 0.0133 ± 0.0819 |
| Feature ablation | Image + porosity (Ridge) | 0.0944 ± 0.0211 | 0.0412 ± 0.1697 |
| Reducer | PCA (15 components) | 0.0944 ± 0.0211 | 0.0412 ± 0.1697 |
| Reducer | Truncated SVD | 0.0948 ± 0.0205 | 0.0304 ± 0.1804 |
| Reducer | Gaussian random projection | 0.1013 ± 0.0139 | −0.1503 ± 0.2573 |
| Resolution | 128 × 128 | 0.0934 ± 0.0214 | 0.0635 ± 0.1703 |
| Resolution | 200 × 200 | 0.0937 ± 0.0213 | 0.0566 ± 0.1701 |
| Resolution | 300 × 300 | 0.0944 ± 0.0211 | 0.0412 ± 0.1697 |

- 가장 낮은 CV RMSE 는 표 전체에서 '128 × 128' 0.0934 · 그다음 '다공도만' 0.0938 [인쇄]. 최종 파이프라인은 그 어느 쪽도 아닌 300 × 300 + PCA 15 + 다공도 (0.0944).
- R² 의 fold SD (0.08–0.26) 가 평균 (−0.15–0.06) 보다 크다 — 모든 설정이 '0 과 구별 안 됨'.

**Fig. 7 — PCA 성분 수 민감도** [판독 · (a) y 눈금 0.01 간격 ±0.0007 · (b) y 눈금 0.2 간격 ±0.01 · 15 성분은 [인쇄] p.5]

| 성분 수 | 5 | 10 | **15** | 20 | 25 | 30 | 35 | 40 | 45 | 50 |
|---|---|---|---|---|---|---|---|---|---|---|
| RMSE 평균 (a) | ≈0.0957 | ≈0.0960 | **0.0944** | ≈0.0957 | ≈0.0948 | ≈0.0980 | ≈0.0973 | ≈0.0998 | ≈0.0987 | ≈0.1009 |
| RMSE 막대 범위 | ≈0.075–0.117 | ≈0.074–0.118 | 0.0733–0.1155 | ≈0.075–0.116 | ≈0.073–0.117 | ≈0.076–0.120 | ≈0.075–0.120 | ≈0.077–0.123 | ≈0.078–0.119 | ≈0.077–0.125 |
| R² 평균 (b) | ≈0.015 | ≈0.011 | **0.0412** | ≈0.010 | ≈0.037 | ≈−0.034 | ≈−0.017 | ≈−0.080 | ≈−0.061 | ≈−0.105 |
| R² 막대 범위 | ≈−0.13–0.16 | ≈−0.15–0.18 | −0.128–0.211 | ≈−0.17–0.19 | ≈−0.10–0.17 | ≈−0.22–0.15 | ≈−0.21–0.17 | ≈−0.31–0.15 | ≈−0.25–0.13 | ≈−0.36–0.15 |

- 꺾임: 25 성분 이후 RMSE 가 오르고 R² 가 0 아래로 내려감 (과적합 신호). 5–25 성분 사이 차 (≤0.0016) 는 SD (≈0.021) 의 ≈1/13.
- 15 성분 막대 범위는 0.0944 ± 0.0211 · 0.0412 ± 0.1697 로 계산한 값 [카드 산술].

### 3e. 잠근 holdout — Table 4 · Table 5 · Bayesian R²

**Table 4** (p.8 · 원천별) [인쇄]

| 부분 | n | RMSE | MAE | R² |
|---|---|---|---|---|
| Pooled | 32 | 0.1677 | 0.0849 | 0.0372 |
| Synthetic | 30 | 0.0761 | 0.0514 | 0.0065 |
| Real NMC532 | 2 | 0.6026 | 0.5884 | Not interpreted (n = 2) |

검산 [카드 산술]: MSE (30 × 0.005791 + 2 × 0.363127)/32 = 0.028125 → 0.1677 ✓ · MAE (30 × 0.0514 + 2 × 0.5884)/32 = 0.0850 (인쇄 0.0849 · 반올림 안) ✓ · 실측 몫 = MSE 의 80.7 % · 실측 잔차 연립 (합 1.1768 · 제곱합 0.72626) → 0.718 · 0.458.

**Table 5** (p.10 · 같은 holdout) [인쇄] + 우리 검산

| 모형 | RMSE | MAE | R² (held-out) | MSE/(1−R²) [카드 산술] |
|---|---|---|---|---|
| Bruggeman calibrated (training only) | 0.1648 | 0.0833 | 0.0699 | 0.02920 |
| ElasticNet | 0.1675 | 0.0846 | 0.0396 | 0.02921 |
| Bayesian | 0.1677 | 0.0849 | 0.0372 | 0.02921 |
| Ridge | 0.1678 | 0.0850 | 0.0363 | 0.02922 |
| Gradient Boosting | 0.1682 | **0.0785** | 0.0319 | 0.02922 |
| Random Forest | 0.1699 | **0.0703** | 0.0114 | 0.02920 |
| Bruggeman fixed α = 1 | 0.1999 | 0.1200 | −0.3684 | 0.02921 |

- 마지막 칸 (holdout τ 의 모집단 분산) 이 일곱 행에서 같다 → 표 숫자는 같은 32 표본 · 같은 R² 정의로 서로 맞는다 (holdout τ SD ≈ 0.171).
- **MAE 로 줄 세우면 순서가 다르다**: Random Forest 0.0703 < Gradient Boosting 0.0785 < 보정 Bruggeman 0.0833 < ElasticNet 0.0846 < Bayesian 0.0849 < Ridge 0.0850 < 고정 0.1200 [인쇄 값 정렬]. 원문은 RMSE 순위만 논의한다 (p.8).
- RMSE 최고 − 최저 (고정 제외) = 0.1699 − 0.1648 = 0.0051 (3.1 %) [카드 산술].

**Bayesian R² · 표본 밖 R²** [인쇄] p.8 · p.10
- 훈련 사후 Bayesian R²: 중앙 0.2801 · 95 % ≈ [0.172, 0.390] ("in-sample model diagnostic").
- holdout 의 사후 평균 예측으로 낸 보통 R²: 0.0372.
- 표본 밖 R² 의 사후 분포: 중앙 0.0332 · 중앙 95 % ≈ [−0.100, 0.091].
- 훈련 0.28 → 시험 0.03–0.04 [카드 산술: 약 1/8].

**예측 구간 적중 (원문은 수치로 보고하지 않음)** [판독 Fig. 9 · 10 → 카드 산술]: 합성 30 중 95 % 구간 밖 1 개 (잔차 +0.275 > 1.96 × 0.099 = 0.194) · 실측 2 중 2 개 밖 → 전체 29/32 = 90.6 % · 합성 29/30 = 96.7 % · 실측 0/2.

### 3f. 문헌에서 가져온 값 (소환값 — 이 논문이 잰 것 아님)

| 값 | 원문 서술 | 위치 |
|---|---|---|
| Bruggeman 편차 최대 100 % | "Ebner and Wood [37] reported deviations of up to 100% when applying the Bruggeman relation to electrodes with nonspherical particles." | [인쇄] p.7 |
| NMC 다공도 18–46 % | "typically between 18% and 46%, as reported in [40]" | [인쇄] p.10 |
| NMC τ 문헌 범위 | "These values fall within the range reported for NMC cathode microstructures in the literature [23]." — 범위 숫자는 안 적음 | [인쇄] p.7 · 숫자 [미확인] |
| SEM 정성 시험의 기준값 | "the available literature references are Bruggeman-derived" — 값 · 출처 번호 안 적음 | [인쇄] p.8 · 값 [미확인] |

---

## 4. 재료 & 방법 — 같은 축을 흉내 낼 때 필요한 조건 전부 ★

### 4a. 실측 자료 (NREL NMC532)
- 출처: NREL Battery Materials Library [26] · Usseglio-Viretta et al. [23, 24] 의 자료에서 NMC532 양극 7 부피. 제작 = Argonne National Laboratory CAMP (Cell Analysis, Modeling, and Prototyping) · 촬영 = University College London X-ray computed tomography. 활물질 = Toda NMC532 (Table 1 캡션 "Toda NMC532 dataset"). [인쇄] p.3
- 전극 배합 (활물질 · 도전재 · 결착제 wt%) · 전해액 · 집전체 · 캘린더 압력/간극 · CT 장비 · 에너지 · 분할 (이진화) 방법 = 원문에 없음 [미확인] (원문은 [23, 24] 로 넘긴다).
- 상: 이진 (고체 / 기공). 탄소-결착제 영역을 따로 두지 않는다 — Discussion p.8 이 합성에 대해 "do not reproduce ... explicit carbon-binder domains" 라고 적고, 실측 부피에서 결착제를 어느 상으로 분할했는지는 [미확인]. → 단서: §3a 의 ε 33.5–51.8 % 는 자료 원전의 배합 기공 (결착제 뺀 값) 과 같고, 기공 + 결착제로 가른 46.7–61.7 % 가 아니다 → 결착제가 고체 쪽에 들어간 판으로 보인다 [카드 해석] (`usseglioviretta2018_tortuosity_factor_xct_cbd_correction_macromodel_blocking_electrolyte` · 원전 Table I · III).
- 표본 · 부피 · 복셀: §3a 표. 1CAL 만 298 nm · 나머지 398 nm. [인쇄] Table 2
- "The voxel resolutions are sufficiently fine to resolve particle level geometric details" (p.3) — 해상도 민감도 (τ 계산 쪽) 는 시험하지 않았다 (Table 3 의 해상도 시험은 회귀 입력 영상의 해상도).

### 4b. 합성 생성
- 입도 추출: ImageJ 3D Suite (참고문헌 [29] = TANGO) 의 3D watershed 로 입자 분리 → 입자별 "median distance to the surface" (반경 근사) → 정수 복셀로 이산화 → 합성 구 반경 집합. [인쇄] p.3
- 채움: PoreSpy [27] RSA · clearance −1 voxel → "partially overlapping sphere packings" · "This controlled overlap represents particle contact and local agglomeration while preserving a simple, reproducible geometry." [인쇄] p.3
- 150 seed · 목표 입자 수 15,000–25,000 · 입도 가중치 경미 재표집 (재표집 폭 [미확인]) · 300³ 중앙 자름 (자르기 전 크기 [미확인]) · 메타자료 저장 (공개 여부: 자료 '요청 시'). [인쇄] p.3 · p.11
- 생성에 쓴 기술자는 다공도 · 입도 둘뿐 (p.10). GAN 등은 "beyond the scope of this study" (p.3).

### 4c. τ 계산 (TauFactor)
- 방정식 · BC: §0 ①-1 · ④-1. through-plane z · 전도 상 = 기공 상 · 모든 구조에 같은 방향. [인쇄] p.2–4
- 실측 = TauFactor "standard graphical interface" (MATLAB) · 합성 = "Python TauFactor implementation" 일괄 · 각 3D TIFF · 출력 "Tau1" 과 다공도를 결과 표에 기록. 두 구현 사이 교차 확인은 원문에 없음. [인쇄] p.4
- 수렴 기준 · 반복 수 · 고립 기공 처리 · 계산 시간 = [미확인]. "Tau1" 이 무엇의 1 번인지 원문 설명 없음 [미확인].
- 실측 부피마다 TauFactor 보고서 (수렴 이력 · 스칼라 flux 지도 · 부피분율 · 깊이별 부피분율 · 확산계수 변화) 를 만들었다고 적지만 그림으로 싣지 않았다 (p.7).

### 4d. 영상 특징
- 3D 부피마다 외면 6 장 (top · bottom · left · right · front · back) "to capture anisotropic surface features" · 다공도는 부피에서 직접. [인쇄] p.3
- 실측 영상은 "resized to match the model's input format" (Fig. 4 캡션) — 자르기인지 비율 변경인지 · 보간 방식 · 재이진화 여부 [미확인]. 합성은 300³ 이므로 300 × 300 이면 크기 바꿈 불필요 [카드 산술].
- 6 장의 화소값을 이어 붙여 하나의 고차원 벡터 → 표준화 → PCA. 표준화 · PCA 는 fold-훈련 (최종은 개발 125) 에만 맞춤. [인쇄] p.5

### 4e. Bayesian 회귀
- 모형 Eq. (5) `y = xᵀβ + β₀ + η, η ~ N(0, σ²)` · Eq. (6) 사후 ∝ 가능도 × 사전 · Eq. (7) `y_i ~ N(x_iᵀβ + β₀, σ²)` · 사전 · NUTS 설정: §3c. [인쇄] p.6
- 사후 예측 검사 (PPC): "sampling synthetic tortuosity values from the posterior predictive distribution and comparing their histogram and summary statistics to the measured values" — 그림 · 숫자 없음 [미확인]. 잔차 정규성 검정 값 없음 [미확인]. [인쇄] p.6–7

### 4f. 평가 설계
- holdout: §0 ③-2. CV: §0 ③-3. 지표: holdout RMSE · MAE · 보통 R² (점 예측) / Bayesian R² (사후 draw · in-sample) / 사후 예측 구간. 원천별 보고. [인쇄] p.6
- 강건성 세 가지: ablation (다공도만 · 영상만 · 결합) · 표준 회귀 (Ridge · ElasticNet · RF · GB) · 해상도 (128 · 200 · 300). [인쇄] p.6
- Bruggeman 세 경우: 고정 α = 1 (맞춤 없음) · 개발 집합으로 보정한 α (= 1.1002) · 문헌 방향별 지수 (정성 SEM 에만 · 정량 비교에 안 섞음). [인쇄] p.7

### 4g. SEM 정성 시험
- 문헌 SEM 두 장 (NMC · LCO) — 출처 참고문헌 번호 없음 [미확인]. 손 임계값 이진화 → 크기 바꿈 → 한 장을 6 칸에 복제. 기준값 = Bruggeman 유래 문헌값 (값 [미확인]). 정량 표에 넣지 않음. [인쇄] p.8 · p.9

### 4h. 원문에 없는 조건 (재현에 필요하나 [미확인])
CV fold 수 · 반복 수 · holdout 실측 2 개 선정 규칙 · 합성 복셀 물리 크기 · 자르기 전 생성 부피 · 입도 재표집 폭 · Ridge/ElasticNet 정규화 세기 · RF/GB 초매개 · y 표준화 · TauFactor 수렴 기준 · 실측 영상 크기 바꿈 방식 · 소프트웨어 판 (PyMC · scikit-learn · PoreSpy · TauFactor) · SEM 출처 · Fig. 2 를 만든 표본.

---

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5.1 실측 7 개의 τ–ε (p.7 첫 두 문단 · Table 2 · Fig. 8 실측 점)
- 관측 [인쇄] p.7: "The data show the expected inverse relationship between porosity and tortuosity, with lower-porosity samples generally exhibiting higher transport resistance."
- 예외: 3UNCAL (ε 47.4 % · τ 2.02) 은 1CAL (ε 36.8 % · τ 2.07) 와 τ 가 거의 같다 [인쇄 Table 2] — 다공도만으로 실측 τ 가 정렬되지 않는다.
- 저자 서술 (그림 없음): "Flux maps generated using TauFactor revealed heterogeneous transport behavior, with some volumes exhibiting pronounced anisotropy characterized by channel-like regions of elevated local flux density." — flux 지도 · in-plane τ 가 실리지 않아 '이방성' 을 숫자로 확인할 수 없다.

### 5.2 입도 · 합성 · 영상 (Fig. 2 · Fig. 3 · Fig. 4)
- Fig. 2: §3b 판독. 오른쪽 꼬리 (10–17 복셀) 에 ≈20 개.
- Fig. 3a: X-ray CT 재구성 NMC532 부피의 3D 렌더 (빨간 테두리 · 축 눈금 '100' · '200' 인쇄 · 단위 없음) — 어느 표본인지 [미확인]. Fig. 3b: watershed 분할 2D 단면 — 흰 입자 사이 가는 검은 분할선이 붙은 입자를 가른다 (본 것).
- Fig. 4a (실측 외면 6 장 · 본 것): front · back · left · right 는 흰 바탕에 세로로 길게 늘어난 검은 무늬, bottom · top 은 둥근 흰 입자가 빽빽한 모습. 우리 해석: 옆면은 x 또는 y (451–646 복셀) × z (52–367 복셀) 의 직사각형인데, 정사각으로 크기를 바꾸면 z 방향이 x/z = 1.6 (1UNCAL) – 10.8 (4CAL) 배 상대적으로 늘어난다 [카드 산술 · 면 전체를 정사각으로 바꿨다는 가정 — 방식 [미확인]]. 합성 옆면 (Fig. 4b) 에는 이런 늘어남이 없다 → 실측 · 합성 영상 사이에 형상과 무관한 차가 하나 더 들어간다.
- Fig. 4b (합성 외면 6 장 · 본 것): 검은 바탕에 크기가 다른 흰 원 (겹친 원 포함) — 여섯 면 모두 같은 질감.
- Fig. 1 의 'Synthetic Microstructure' 칸 그림은 흰 바탕에 검은 덩어리로 Fig. 4b 의 합성 외면 (검은 바탕 · 흰 구) 과 모양이 다르다 — 모식도라 숫자 영향은 없다.

### 5.3 PCA (Fig. 5 · Fig. 6 · Fig. 7)
- Fig. 5a [판독 · y 눈금 0.0025 간격 ±0.0002]: PC1 ≈0.0134 (유일하게 튐) · PC2 ≈0.0091 · PC10 ≈0.0087 · PC20 ≈0.0085 · PC30 ≈0.0082 · PC40 ≈0.0080 · PC50 ≈0.0078 — PC2 이후 거의 평평한 완만한 감소.
- Fig. 5b [판독 · y 눈금 0.1 간격 ±0.005]: 1 성분 ≈0.013 · 10 ≈0.09 · 20 ≈0.18 · 30 ≈0.26 · 40 ≈0.34 · 50 ≈0.42 — 꺾임 없는 직선. 15 성분 ≈0.13–0.14 (0.0134 + 14 × ≈0.0088 = 0.137 [카드 산술]).
- 우리 해석: 표본 n 개를 중심화한 PCA 의 성분은 최대 n−1 개이고 분산비 합은 1 이다. 개발 125 개면 성분당 평균 1/124 = 0.0081 [카드 산술] — Fig. 5a 막대 (0.0078–0.0091) 가 바로 이 값이다. 즉 영상 집합에 '많은 표본이 공유하는 큰 변동 방향' 이 거의 없고, 각 성분은 대체로 표본 몇 개의 고유 질감을 담는다. 원문 p.5 의 "PCA can effectively handle high-dimensional data while preserving most of the dataset's variance" 와 달리, 고른 15 성분은 화소 분산의 ≈13–14 % 만 담는다. Fig. 5 를 어느 집합 (개발 125 · 전체 157) 에 맞췄는지는 [미확인].
- Fig. 6 [판독 · x 눈금 100 간격 · y 눈금 100 간격 · 색 = TauFactor τ, 색막대 ≈1.47–2.47 · 눈금 1.6–2.4]: 주 군집 PC1 ≈ −90…+115 · PC2 ≈ −150…+160 · 중심 ≈(20, 0). 왼쪽 떨어진 점 ≈12 개 (PC1 ≈ −355 … −72) — 대부분 짙은 보라 (τ ≈1.5–1.6) 와 청록 (≈1.85–2.0) 3–4 개 · 최상단 (−305, 291) 청록. τ ≈2.4 이상 노란 점은 하나 · 군집 한가운데 ≈(28, 0) — Table 2 에서 τ > 2.3 인 표본은 4CAL (2.47) 하나다 [카드 산술]. 초록 (τ ≈2.1–2.2) 점들도 군집 안 여기저기. 관측: **PC1–PC2 평면에서 τ 색의 기울기가 보이지 않는다.** 원문은 점의 원천 (실측 · 합성 · holdout) 을 표시하지 않는다.
- 원문 p.5 는 "Truncated SVD and Gaussian random projection are evaluated using the same development-set folds (Fig. 6)" 라 적지만 Fig. 6 은 PCA 점수 그림이다 — 축소기 비교는 Table 3 에 있다 (§14 ⑤).
- Fig. 7: §3d 표.

### 5.4 Ablation · 모형 비교 (§3.1 · Table 3)
- 관측: §3d Table 3.
- 저자 결론 [인쇄] p.7: "The feature-ablation analysis indicates that the PCA-derived image descriptors do not provide a measurable predictive advantage over porosity alone for the present Ridge-regression benchmark (Table 3)."
- 저자 가설 네 개 [인쇄] p.7 (모두 검증 안 됨 · 저자 명시):
  1. "First, the dataset is dominated by 150 synthetic volumes and contains only seven real NMC532 volumes; much of the variation in the synthetic library is generated by changing particle count and size statistics, which may cause porosity to explain a large fraction of the available variation in tortuosity."
  2. "Second, six 2D surface views cannot fully represent the three-dimensional connectivity, constrictions, dead-end pores, and directional transport pathways that govern effective diffusion."
  3. "Third, PCA preserves directions of large pixel-intensity variance rather than features selected specifically for sensitivity to tortuosity, so subtle transport-relevant descriptors may be diluted during dimensionality reduction."
  4. "Finally, the partially overlapping sphere-packing generator does not reproduce the irregular particle shapes, binder domains, or complex pore topology of real electrodes."
- 가설 1 과 숫자의 긴장: 다공도만 Ridge 의 CV R² 도 0.0526 이다 — '다공도가 변동의 큰 몫을 설명' 하는 상황이 아니라 다공도도 거의 설명 못 한다. 우리 판독으로는 띠 위 이상 실현 (≈15 개 · τ +0.1…+0.3) 과 실측 5 개 (τ 1.47–2.21) 가 개발 집합 분산의 큰 몫을 차지하고, 그 몫은 다공도 · 영상 어느 쪽으로도 설명되지 않는다 (§5.7 의 ε ≈ 0.426 사례).

### 5.5 Bruggeman 분석 (§3.2 · Fig. 8)
- 인쇄: 보정 α = 1.1002 (개발 집합만) · holdout 보정 RMSE 0.1648 · MAE 0.0833 · R² 0.0699 / 고정 α = 1 RMSE 0.1999 · MAE 0.1200 · R² −0.3684. [인쇄] p.7
- Fig. 8 판독 [x 눈금 0.025 · y 눈금 0.2 보간 · ±0.003 · ±0.01]:
  - 고정 곡선 (파란 점선): (0.325, 1.75) · (0.40, 1.58) · (0.518, 1.39) → 지수 0.498 · 0.501 [카드 산술: ln τ / ln(1/ε)] = **ε^−0.5**.
  - 보정 곡선 (주황 실선 · 범례 "α=1.10"): (0.325, 1.85) · (0.40, 1.66) · (0.518, 1.435) → 지수 0.547 · 0.549 = **ε^−0.55 = ε^−1.1002/2**.
  - 합성 띠: (0.328, 1.775) → (0.40, 1.65) → (0.495, 1.47). ε ≤ 0.38 에서 띠는 고정 곡선보다 ≈+0.03 · 보정 곡선보다 ≈−0.07, ε ≥ 0.40 에서 보정 곡선과 겹친다. 띠의 기울기가 보정 곡선보다 완만하다 (지수 ≈0.46).
  - 띠 위 이상점 ≈15 개 (ε 0.338–0.486 · τ 1.72–1.99).
  - 실측 7 개 (주황 사각) = Table 2 값 [인쇄]. 2CAL (0.376, 2.21) 은 범례 상자에 반쯤 가려 흐리게 보인다 (본 것).
  - 실측 / 같은 ε 의 합성 띠: 4CAL 2.47/≈1.76 = 1.40 · 3CAL 2.2/≈1.73 = 1.27 · 1CAL 2.07/≈1.725 = 1.20 · 2CAL 2.21/≈1.71 = 1.29 · 3UNCAL 2.02/≈1.50 = 1.35 · 1UNCAL 1.56/≈1.475 = 1.06 · 2UNCAL (ε 0.518) 은 합성 범위 (≤≈0.495) 밖 [카드 산술 · 띠 판독 ±0.02].
- 저자 해석 [인쇄] p.7–8: "These findings in Fig. 8 align with prior studies demonstrating that while the Bruggeman equation performs well for idealized spherical particles, it deviates for more complex structures with anisotropy, particle shape heterogeneity, or carbon-binder domains [4,10,36]" · "The results reinforce these limitations, as the synthetic volumes feature overlapping and clustered particles that deviate from ideal packings." — 그림에서는 합성 띠가 두 Bruggeman 곡선 사이 (고정 곡선 +0.03 안쪽) 에 붙어 있고 크게 벗어나는 것은 실측이다. '합성이 이상 채움에서 벗어나 Bruggeman 한계를 보인다' 는 문장은 띠 위 이상점 ≈15 개에만 맞는다.

### 5.6 잠근 holdout 예측 (Fig. 9 · Table 4)
- Fig. 9 판독 [x = 관측 τ (눈금 0.25 간격) · y = 예측 τ (눈금 0.2 간격) · ±0.01 · 막대 = 95 % 사후 예측 구간 · 초록 점선 = 1:1]:
  - 합성 30: 관측 1.565–1.97 · 예측 ≈1.69–1.77. 대표: (1.565, 1.69 · 구간 ≈1.49–1.895) · (1.585, 1.69) · (1.635, 1.735) · (1.725, 1.645 · 구간 ≈1.42–1.87 — 가장 넓은 막대) · (1.90, 1.745 · 구간 ≈1.56–1.935) · (1.97, 1.69 · 구간 ≈1.50–1.88 → 관측이 구간 밖).
  - 실측 2: (2.20, 1.74 · 구간 ≈1.555–1.93) · (2.47, 1.75 · 구간 ≈1.55–1.945) → 둘 다 구간 위로 밖.
  - 합성 구간 반폭 ≈0.19–0.20 = 1.96 × 예측 SD (0.094–0.102 · Fig. 10c,d) 와 맞는다 [카드 산술].
- 관측: 예측이 거의 상수 (≈1.73 ± 0.04) 다. 관측 범위 (0.9) 의 ≈1/10 만 움직인다.
- 저자 결론 [인쇄] p.8: "These source-specific results show that the pooled metric is dominated by synthetic samples and that transfer to real NMC532 volumes remains the principal limitation of the present model (Table 4, Fig. 9)." — 표본 수로는 합성이 지배하지만 MSE 로는 실측 2 개가 81 % 를 차지한다 (§3e).

### 5.7 잔차 · 불확실성 진단 (Fig. 10)
- Fig. 10a 잔차 vs 예측 τ [판독 · x 눈금 0.05 · y 눈금 0.2 · ±0.003 · ±0.01]: 합성 대부분 ≈−0.06…+0.03 에서 예측이 커질수록 잔차가 ≈−0.05 (1.72) → ≈+0.01 (1.767) 로 오르는 얕은 기울기. 이상점 (1.645, +0.08) · (1.69, +0.275) · (1.692, −0.125) · (1.694, −0.105) · (1.742, +0.155). 실측 (1.738, +0.46) · (1.752, +0.72).
- Fig. 10b 잔차 vs 다공도 [판독 · x 눈금 0.05]: 띠 점들의 잔차가 ε 0.328 (≈+0.01) → 0.399 (≈−0.08) 로 곧게 내려간다. 합성 양수 잔차는 ≈5 개뿐 (나머지 ≈24 개 음수). ε ≈0.426 에 세 점 (+0.275 · −0.105 · −0.125) · ε 0.481 에 +0.08. 실측 (0.336, +0.72) · (0.365, +0.46).
  - 띠 기울기 대조 [카드 산술 · 판독 ±30 %]: 관측 띠 −1.8 per ε (1.775 → 1.65 / 0.07) vs 예측 ≈−0.5 per ε (잔차를 빼면 1.765 → 1.73) → **모형이 다공도 기울기를 ≈1/3–1/4 로 눌러 쓴다**. 우리 해석: 띠 위 이상점 · 실측 훈련점이 다공도 기울기를 흐린다.
- Fig. 10c 예측 SD vs 다공도 [판독 · y 눈금 0.005 · ±0.0005]: U 자 — 최소 ≈0.094 (ε ≈0.39) · ε 0.33 쪽 ≈0.0985 · ε 0.426 세 점 0.0992 · 0.1008 · 0.1019 · ε 0.481 에서 최대 ≈0.116. 실측 (0.336, ≈0.0978) · (0.366, ≈0.0959).
- Fig. 10d 예측 SD vs 관측 τ: 합성 (1.565, 0.1019) · (1.585, 0.1008) · (1.725, 0.116) · (1.90, 0.0961) · (1.97, 0.0992) · 나머지 1.62–1.78 에 0.094–0.098. 실측 (2.20, ≈0.0959) · (2.47, ≈0.0978).
- 교차 일치 (네 패널 + Fig. 8 · 9): 예측 1.645 · 잔차 +0.08 · ε 0.481 · SD 0.116 · 관측 1.725 가 한 점이다 (Fig. 8 에 (0.481, 1.725) 합성 점 · Fig. 9 의 가장 넓은 막대). ε ≈0.426 의 세 점은 관측 1.565 · 1.585 · 1.97 · 예측 ≈1.69 · SD 0.1019 · 0.1008 · 0.0992 로 Fig. 8 의 (0.426, ≈1.565 · ≈1.585 · ≈1.965) 와 맞는다 [판독 + 카드 산술].
- 관측 정리: (1) 예측 SD 는 다공도가 극단일 때만 커진다 (입력 공간 외삽). (2) **실측 2 개의 SD 는 합성 무리와 같은 크기** — 형상 영역 밖이라는 신호가 불확실성에 나타나지 않는다. (3) SD 바닥 ≈0.094 는 CV RMSE (≈0.094) 와 같은 크기 → 예측 SD 대부분이 잡음 항 σ 에서 온다 (우리 추정 · σ 사후값은 [미확인]).
- 원문 [인쇄] p.8: "Fig. 10 is interpreted conservatively; with a small number of real holdout samples, visual clustering around zero is not sufficient to establish homoscedasticity or normal residuals." · "Predictive posterior standard deviation is additionally plotted against porosity and tortuosity to test whether model uncertainty increases for microstructures that are less well represented by the training distribution." — 이 '시험' 의 결과를 원문은 글로 적지 않는다. 그림으로는 '실측 쪽으로는 커지지 않는다' 가 답이다.

### 5.8 Bayesian R² (Fig. 11)
- 판독 [x 눈금 0.1 · y 눈금 2 · ±0.005 · ±0.2]: 히스토그램 범위 ≈0.11–0.46 · 꼭대기 밀도 ≈7.6 (≈0.28) · 점선 = 중앙 0.280 (범례 [인쇄]) · 거의 대칭. 인쇄 95 % ≈[0.172, 0.390] 와 그림 꼬리가 맞는다.
- x 축 글자 "Bayesian R² (training posterior diagnostic" 은 닫는 괄호가 잘려 있다 (그림 편집 흔적 · 숫자 영향 없음).
- 원문 p.8 은 표본 밖 R² 분포 (중앙 0.0332 · [−0.100, 0.091]) 도 "(Fig. 11)" 로 가리키지만 Fig. 11 에는 훈련 Bayesian R² 하나만 있다 (§14 ⑥).

### 5.9 모형 비교 (Table 5 · Fig. 13 · Discussion)
- Fig. 13 = Table 5 RMSE 막대 (x 0–0.2 · 본 것). 위에서부터 고정 Bruggeman ≈0.20 · RandomForest · GradientBoosting · Ridge · Bayesian · ElasticNet · 보정 Bruggeman ≈0.165 — 값은 Table 5 [인쇄]. x 축이 0 부터라 0.1648–0.1699 막대 여섯 개가 눈으로 구별되지 않는다.
- 저자 [인쇄] p.8: "The locked-holdout comparison shows that Bayesian regression is competitive with the standard regressors but is not the most accurate point predictor in this dataset." · "The Bayesian formulation is therefore justified here by posterior predictive uncertainty and interpretable probabilistic diagnostics rather than by a claim of superior point accuracy."
- 우리 산수 (가정 둘을 밝힌 추정): 보정 곡선을 ε^−0.55 로, holdout 실측을 4CAL · 3CAL 로 놓으면 보정 Bruggeman 의 실측 잔차 = 2.47 − 0.336^−0.55 (= 1.822) = 0.648 · 2.2 − 0.365^−0.55 (= 1.741) = 0.459 → 실측 제곱합 0.631 (Bayesian 0.726). 나머지 합성 쪽 제곱합 = 32 × 0.1648² − 0.631 = 0.238 → 합성 RMSE ≈0.089 (Bayesian 0.0761). **즉 합성에서는 Bayesian 이 낫고, 보정 Bruggeman 의 pooled 우위는 4CAL 한 점에서 ≈0.07 덜 틀린 데서 나온다** [카드 산술 · 추정].

### 5.10 SEM 정성 시험 (§3.3 · Fig. 12)
- Fig. 12 (본 것): (a) NMC SEM — 둥근 밝은 입자 · 고운 질감의 회색 바탕 · 군데군데 검은 틈. (b) 손 이진화 — 흰 입자 / 나머지 (회색 바탕 + 틈) 검정. (c) LCO SEM — 모난 · 불규칙 입자. (d) 이진화 — 입자 경계가 들쭉날쭉하고 작은 조각이 많다. 축척 막대 없음.
- 우리 해석: 회색 바탕 (원문은 정체를 말하지 않음) 이 이진화에서 검정 = 비고체 쪽으로 들어가, 이 영상에서 낸 다공도가 크게 나올 수 있다. 원문은 분할 오차를 정성으로만 인정: "Since the SEM images were manually thresholded, segmentation artifacts, particularly in the LCO image, where overlapping particles are more prevalent, may lead to incorrect representations of pore boundaries and particle shapes." (p.9)
- 예측값 · 기준값 · 오차 숫자는 원문에 없음 [미확인]. "For these reasons, no quantitative accuracy claim is made from the SEM examples." (p.8)

### 5.11 적용 범위 · 한계 (Discussion · p.8–10)
- "The model is most defensible for NMC-like cathode microstructures within the morphology and porosity range represented by the training data." (p.9–10)
- "Direct transfer to strongly different architectures, such as irregular lithium iron phosphate (LFP) particles or flake-like graphite anodes, is not supported by the present results." (p.10)
- 생성기 한계: 기술자 두 개 (다공도 · 입도) · 연결 · 수축 · 삼상 경계 · 입자 연신 · 나노 기공 · 표면적 없음 (p.10). 개선 방향 = 기술자 추가 · 심층 생성 모형 · "physics-informed simulations" (p.10).

---

## 6. 기전 종합 — 측정한 것 · 추론한 것

| 주장 | 근거 종류 | 원문 근거 | 우리 판정 |
|---|---|---|---|
| 157 부피의 기공 상 τ (factor) · 다공도 | 계산 (TauFactor · 복셀 셈) | Table 2 · Fig. 8 | 계산값 · D_rel = ε/τ 7 행 검산 일치 |
| 영상이 다공도에 더하는 예측력이 없다 | CV ablation (Ridge) | Table 3 · p.7 | 관측과 맞음 — 다만 다공도도 R² ≈0.05 라 '둘 다 거의 0' |
| Bayesian 은 점 예측에서 표준 회귀와 비슷 | holdout 1 회 | Table 5 | 관측과 맞음 — RMSE 차는 실측 1–2 점이 정함 (§5.9) · 구간 없음 |
| 보정 Bruggeman 이 최저 RMSE | holdout 1 회 | Table 5 | RMSE 로만 참 · MAE 로는 RF 가 최저 (0.0703) |
| 실측 전이가 주 한계 | 실측 2 개 | Table 4 · Fig. 9 | n = 2 · 둘 다 저다공도 캘린더 · 4CAL 은 τ 외삽 |
| "the pooled metric is dominated by synthetic samples" | 저자 해석 | p.8 | 표본 수로는 참 · MSE 로는 실측이 81 % |
| "confirming that increasing synthetic sample count alone does not eliminate morphology-domain mismatch" | 인과 표현 · 실측 2 개 | p.8 | 합성 수를 바꾼 실험이 없다 — 실측 오차가 크다는 관측에서 나온 추론 |
| Bayesian 의 값 = 불확실성 | 저자 주장 | p.8 · p.10 | 구간 적중 · 영역 밖 표시를 수치로 보이지 않음 — 그림으로는 실측 SD 가 합성과 같고 둘 다 구간 밖 |
| 합성 구조가 이상 채움에서 벗어나 Bruggeman 한계를 보인다 | 저자 해석 | p.7–8 | Fig. 8 에서 합성 띠는 ε^−0.5 곡선 +0.03 안에 붙음 · 크게 벗어나는 것은 실측 |
| flux 지도에서 이방성 · 통로 | 저자 서술 | p.7 | 그림 · 숫자 없음 — 확인 불가 |
| ablation 실패 원인 네 가지 | 가설 | p.7 | 저자 스스로 "not individually verified" |
| SEM 분할 오차가 오차를 키웠다 | 저자 해석 | p.9 | 오차 숫자 없음 |

---

## 7. 우리 DFT · 원장과의 대조 ★★ (`../our_dft_baseline.md` · [F] 의 우리 계열)

### 7a. 항목별 대조

| 항목 | 이 논문 | 우리 | 차이 / 이유 |
|---|---|---|---|
| τ 정의 | `D_eff/D = ε/τ` 의 tortuosity factor · 기공 상 · through-plane z (Eq. 2a · 3) | tau2 = 수송 tortuosity · τ_geo = 기하 ([F] 규약) | 그들 τ ↔ 우리 tau2. τ_geo 와 같은 줄에 놓지 않는다 |
| Bruggeman 꼴 | Eq. 8 τ = ε^−α 로 인쇄 · 실제 곡선은 ε^−α/2 | — | 우리 문서에서 Bruggeman 을 쓸 때 지수가 τ 에 붙는지 D_eff/D 에 붙는지 식으로 적는다 (이 논문이 반면교사) |
| 전도 상 | 기공 (전해액) · 입자 비전도 | SE 상 (복셀 · 접촉망) | 위상이 반대 — 고체 상 연결은 접촉 목 지배 (우리 해석) · 수치 이식 금지 |
| 구조 생성 | PoreSpy RSA · 겹침 −1 복셀 (기하 규칙) | DEM 접촉망 ([F]) | 그들 '접촉' 은 기하 겹침 규칙 · 역학 없음 |
| 기술자 | 다공도 + 외면 6 장 PCA 15 | porosity–σ–CN (LHS ML 194 행 재적합) · d_h 접힘 ([F]) | 그들 결과 = 다공도-only 1 매개 기준선이 영상 ML 과 동률 이상 — 우리 ML 보고에도 같은 기준선을 둔다 |
| 검증 | 한 층 반복 원천 층화 CV + 잠근 holdout 1 회 · holdout 구간 없음 | 중첩 CV ([F]) | 우리 쪽이 선택 편향에 강함. 그들 holdout 은 실측 2 개라 실측 일반화 판단 불가 |
| 표본 수 | 개발 125 (실측 5) · holdout 32 (실측 2) | LHS 194 행 ([F]) | 우리 수치 (오차 · R²) 는 [D] 에 없음 — 메인 세션이 채운다 |
| DFT 축 (gap · E · B₀ · Ea · D · ICOHP · ESW) | 없음 | [D] comp1 / modelc | 교차점 없음. 접점은 꼴 하나: 복합체 유효 확산 = D_bulk × ε/τ (원문 Eq. 2a 꼴). [D] 의 comp1 → modelc D(600 K) 2.6 배 는 벌크 비이고, 같은 미세구조면 ε/τ 가 두 조성에 같이 곱해져 비는 그대로다 — 그들 기공 상 τ 를 곱하는 것은 아니다 |

### 7b. 🔑 층위를 갈라 쓴 결론 (보고서 · 원고용)
1. **정의 층**: 이 논문의 'tortuosity' 는 tortuosity factor (우리 tau2 쪽) 다. 경로 비 문장 (p.1 · p.2) 을 인용해 τ_geo 근거로 쓰지 않는다.
2. **기술자 층**: '외면 2D 영상 + 화소 PCA 는 다공도에 더하는 것이 없다' 는 NMC532 기공 상 · R² ≈ 0 조건의 관측이다. '2D 기술자는 쓸모없다' 는 일반 명제로 인용하지 않는다.
3. **평가 층**: 다공도-only 1 매개 기준선 (보정 Bruggeman) 이 영상 ML 을 RMSE 로 이긴 사례 — 우리 ML 이 기준선을 둬야 하는 이유로 인용할 수 있다.
4. **전이 층**: 구 채움 합성 → 실측 캘린더 전극에서 τ 가 1.2–1.4 배 커지는 간격은 기공 상 · NMC532 의 판독값이다. SE 상 간격으로 옮기지 않는다.

### 7c. 우리가 계산으로 답할 수 있는 이 논문의 '추정' (제안 · 계산 안 함)
- (K-a) 우리 복셀 SE 상에서 원문과 같은 BC (두 면 Dirichlet · 네 면 Neumann) 로 tau2 를 내고, 다공도-only 보정 Bruggeman (훈련에서만 지수 맞춤) 과 우리 ML 을 같은 바깥 fold 에서 비교 — 차이를 fold SD 와 함께.
- (K-b) 겹침 깊이 (그들의 clearance 에 해당) 를 바꿔 SE 상 (입자 쪽) tau2 가 얼마나 움직이는지 — 기공 상보다 민감할 것이라는 우리 해석을 숫자로 확인.
- (K-c) 우리 ML 의 예측 구간 적중률을 영역 안 / 영역 밖 (다른 생성 규칙 · 다른 압력) 으로 갈라 보고 — 이 논문이 비워 둔 칸.
- (K-d) 내부 단면 (외면 아님) 의 수송 기술자 (수축 · 연결) 를 추가했을 때 다공도-only 대비 이득 — 저자가 다음 과제로 둔 "transport-informed descriptors".

---

## 8. DFT / 계산 방법 ★

- **code / version**: DFT 없음. 쓴 도구 = TauFactor (MATLAB GUI = 실측 · Python 구현 = 합성) · PoreSpy · ImageJ 3D Suite · scikit-learn (PCA · Truncated SVD · Gaussian random projection · Ridge · ElasticNet · Random Forest · Gradient Boosting) · PyMC (NUTS). 판 (version) 전부 [미확인].
- **functional / vdW / pseudo / k-points / ecut / DFT+U**: 해당 없음.
- **AIMD / MLIP**: 해당 없음.
- **연속체 수송**: 복셀 유한 차분 정상 확산 (Laplace) · Dirichlet C = 0 / 1 (마주 보는 두 면) · Neumann zero flux (네 면) · τ = ε F_cv / F_p · through-plane z. 수렴 기준 [미확인].
- **'무질서 처리' 에 해당하는 것**: 합성 = 150 개 독립 seed 실현 (입도 경미 재표집 · 목표 입자 수 15,000–25,000 층화) · 실측 = 표본당 부피 하나 (반복 · 부분 부피 통계 없음).
- **통계 모형**: Bayesian 선형 회귀 · 16 입력 · 사전 N(0, 10²) · HalfNormal(1) · 4 사슬 × (1000 + 1000) · R-hat ≤1.0027 · ESS ≥3217.3.
- **특이사항**: 실측과 합성의 τ 를 서로 다른 구현으로 계산 · 실측 영상만 크기 바꿈 · 선택 (PCA 수 · 해상도 · 축소기) 은 Ridge 로 하고 최종은 Bayesian.

---

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나) | 우리가 참고할 점 |
|---|---|---|
| 1 | 작업 흐름: 실측 NMC532 3D (NREL) → 2D 영상 · 입도 · 다공도 → 합성 생성 → 전처리 (PCA · τ 계산) → Bayesian 회귀 ← 검증 (NMC · LCO SEM · 문헌 Bruggeman 지수) | 검증 칸의 'reported Bruggeman Exponents' 값은 본문에 없다. 합성 칸 그림 모양이 Fig. 4b 와 다름 (모식도) |
| 2 | 3D watershed 로 분할한 NMC532 입도 히스토그램 (중앙 거리 to surface · 복셀) — 최빈 4 · 평균 ≈6.4 · 최대 17 복셀 · 합 ≈188 [판독] | 합성 구 반경의 원천. 어느 표본 · 물리 크기인지 [미확인] — 우리 DEM 입도 입력과 단위 맞춰 볼 때 주의 |
| 3a,b | (a) X-ray CT NMC532 3D 렌더 (b) watershed 분할 2D 단면 (분할선 보임) | 분할 품질의 정성 예시. 표본 [미확인] |
| 4a,b | (a) 실측 외면 6 장 (옆면 세로 늘어남 · 위아래 둥근 입자) (b) 합성 외면 6 장 (검은 바탕 흰 원) | 실측 옆면 크기 바꿈 왜곡 (x/z 1.6–10.8 배 · 방식 [미확인]) — 실측/합성 영상 차의 형상 외 원인 |
| 5a,b | PCA 분산비 (PC1 ≈0.0134 · PC2–50 ≈0.0091→0.0078) · 누적 (50 성분 ≈0.42 · 15 성분 ≈0.13–0.14) [판독] | 평평한 스펙트럼 = 1/(n−1) 수준 = 공통 구조 없음. 화소 PCA 기술자의 실패 진단 그림으로 쓸 만함 |
| 6 | PC1–PC2 점수 · τ 색 (1.47–2.47) — 주 군집 + 왼쪽 이상점 ≈12 · τ 기울기 안 보임 · 노란 점 (≈4CAL) 이 군집 중심 [판독] | 원천 표시가 없어 실측/합성 분리 여부를 못 본다. 우리 그림엔 원천 마커를 넣는다 |
| 7a,b | PCA 5–50 성분 CV RMSE · R² (mean ± SD) · 15 에 점선 — 5–25 평평 · 30 이후 악화 [판독] | 선택 차가 SD 의 1/10 이하일 때의 '최저값 고르기' 예시 · 선택 모형 = Ridge |
| 8 | τ vs ε: 합성 150 · 실측 7 · 고정 Bruggeman (곡선 = ε^−0.5) · 보정 (곡선 = ε^−0.55 · α 1.1002) [판독] | Eq. 8 (τ = ε^−α) 과 곡선 지수 불일치. 합성 띠 ≈ε^−0.46 · 실측은 1.06–1.40 배 위 — 합성→실측 간격의 크기 |
| 9 | holdout 관측 vs 예측 (95 % 구간) — 예측 ≈1.69–1.77 거의 상수 · 실측 2 개 구간 밖 [판독] | '평균만 찍는 모형' 의 전형. 우리 패리티 그림에도 원천별 색 · 구간을 넣는다 |
| 10a–d | holdout 잔차 vs 예측 τ · 다공도 / 예측 SD vs 다공도 · 관측 τ — 띠 잔차 기울기 · SD U 자 (0.094–0.116) · 실측 SD ≈ 합성 [판독] | 불확실성이 입력 외삽 (다공도 극단) 에만 반응하고 형상 영역 밖 (실측) 에는 반응 안 함 — Bayesian 선형 회귀의 한계 근거 |
| 11 | 훈련 Bayesian R² 사후 히스토그램 · 중앙 0.280 · 범위 ≈0.11–0.46 | in-sample 0.28 vs 시험 0.03–0.04 — 두 R² 를 이름으로 가르는 관례는 따를 만함 |
| 12a–d | NMC · LCO SEM 과 손 이진화 (6 칸 복제용) — 회색 바탕이 검정으로 들어감 | 정성만. 출처 · 예측값 [미확인] — 인용 금지 |
| 13 | holdout RMSE 막대 (Table 5) | 값은 Table 5 [인쇄] |
| Table 1 | 실측 7 개: 캘린더 · ε · 활물질 면밀도 (NREL 재수록) | ε 가 Table 2 와 0.1 pp 다른 칸 셋 |
| Table 2 | 실측 7 개: 부피 · 복셀 · 크기 · τ · D_rel · ε (TauFactor) | D_rel = ε/τ 검산 일치 — τ 규약 근거 · 4CAL z 52 복셀 |
| Table 3 | 개발 CV: ablation · 축소기 · 해상도 | '다공도만 0.0938 vs 결합 0.0944' 의 원천 |
| Table 4 | holdout 원천별 RMSE · MAE · R² | pooled MSE 81 % = 실측 2 개 (우리 산수) |
| Table 5 | holdout 모형 7 개 비교 | RMSE 순위 ≠ MAE 순위 (RF 최저 MAE) |

---

## 10. 비판 — 이 논문의 약한 곳 ★

1. **제목과 결론의 엇갈림.** 'Image-based prediction' 이 제목이지만 결과는 영상이 다공도에 더하는 예측력이 없다는 것이다 (Table 3). 서론의 "reduce dependence on time consuming 3D imaging" (p.2) 약속은 '다공도만 알면 된다' 로 이뤄진 셈이고, 그 다공도도 3D 에서 쟀다.
2. **설명력이 거의 0 인 자료에서의 '동률'.** 모든 R² 가 0–0.07 · 합성 holdout R² 0.0065 · 예측값 범위 ≈0.08 (관측 0.9). 영상 · 다공도 · 모형 비교 모두 검정력이 낮은 상태의 비교다. p.10 "performed well on synthetic holdout samples" 는 RMSE 가 작은 것이 합성 τ 분산 자체가 작아서 (SD ≈0.076) 임을 놓친 표현이다.
3. **실측 2 개가 지표를 정한다.** pooled MSE 의 81 % 가 실측 2 개 · 보정 Bruggeman 의 RMSE 우위도 4CAL 한 점에서 나온다 (§5.9 추정). holdout 지표에 bootstrap · 구간이 없고, 실측 2 개 (판독상 4CAL · 3CAL) 를 어떻게 골랐는지 없다 · 4CAL 은 τ 외삽 · 가장 얇은 표본.
4. **불확실성 주장의 근거 부족.** 기여를 'uncertainty-aware' 로 바꿔 말하지만 구간 적중률 · 보정 (calibration) 곡선 · 영역 밖 표시 시험의 결과를 숫자로 보이지 않는다. 그림으로는 실측 2 개의 예측 SD 가 합성과 같고 둘 다 95 % 구간 밖이다 — 불확실성이 정작 필요한 곳에서 커지지 않는다. 선형 회귀의 예측 분산은 입력 공간 거리만 보므로 형상 영역 이동을 잡을 구조가 없다.
5. **식 · 정의 불일치.** Eq. 8 과 Fig. 8 곡선 · RMSE 의 지수 2 배 불일치 · 말 정의 (경로 비) 와 계산 (factor) 의 혼용 (§14).
6. **영상 입력의 설계.** 내부 단면이 아니라 외면 6 장 — 그중 위 · 아래 두 장은 Dirichlet 경계를 놓는 면 자체다. 실측 옆면은 정사각 크기 바꿈으로 z 가 크게 늘어나는 것으로 보인다 (Fig. 4a · 방식 [미확인]). 화소 PCA 스펙트럼이 평평해 (Fig. 5) 15 성분이 분산 ≈13 % 만 담는다.
7. **구현 · 해상도 일관성.** 실측은 MATLAB GUI · 합성은 Python 으로 τ 를 계산했고 두 구현의 교차 확인이 없다. τ 계산의 복셀 해상도 민감도 (최빈 반경 4 복셀) · 얇은 표본 (4CAL z 52 복셀 ≈ 평균 지름 4 개) 의 대표 부피 문제를 다루지 않는다.
8. **합성 생성기.** 결착제 · 불규칙 입자 · 입자 내 기공이 없어 합성 τ 가 Bruggeman 띠에 붙는다 (≈ε^−0.46). 합성으로 학습한 모형은 실측 τ 를 체계적으로 낮게 본다 — 저자도 인정. p.10 의 "spanning a range that matches ... 18% and 46%" 는 그림 범위 (≈33–50 %) 와 다르다.
9. **선택과 최종 모형의 분리.** PCA 수 · 해상도 · 축소기를 Ridge 로 고르고 최종은 Bayesian 으로 보고한다. 해상도는 128 × 128 이 CV 로 근소하게 나았는데 300 × 300 을 썼다.
10. **그림 없는 주장.** flux 지도 이방성 (p.7) · 사후 예측 검사 (p.6–7) · 잔차 정규성 검토 (p.7) · SEM 시험 오차 (p.9) 가 그림 · 숫자 없이 서술만 있다.
11. **문헌 일반화.** "Recent studies in micromechanics and battery materials show that Bayesian regression consistently achieves better statistical interpretability and robustness in parameter estimation than traditional techniques [32,34,35,39]." (p.8) — 이 논문 자체의 결과가 이를 지지하지 않는다.
12. **재현성.** 자료 '요청 시' · 코드 공개 언급 없음 · CV fold/반복 수 · 초매개 · 판 정보 없음.

---

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독

**논문이 쓴 것**
- TauFactor: τ · 다공도 · D_rel · (서술만) flux 지도 · 깊이별 프로필.
- ImageJ 3D Suite: watershed 분할 · 입자별 중앙 거리 to surface.
- scikit-learn: 표준화 · PCA (분산비 그림) · 축소기 비교 · 결정론 회귀.
- PyMC: NUTS · R-hat · bulk ESS · Bayesian R² · 사후 예측 구간 · 표본 밖 R² 사후 분포.
- 지표: RMSE · MAE · 보통 R² (holdout) · CV mean ± SD.

**우리가 이 digest 에서 한 것** (scratchpad · 저장 안 함)
- 표 검산: Table 2 D_rel = ε/τ (7 행) · 크기 = 복셀 × 복셀 크기 (21 칸) · 다공도 평균 · 표본 SD · Table 4 pooled RMSE · MAE 재현 · 실측 잔차 연립 · Table 5 의 MSE/(1−R²) 일치 (7 행).
- 그림 판독 (눈금 보간): Fig. 2 막대 15 개 · Fig. 5 분산비 · 누적 · Fig. 6 군집 · 이상점 · 색 · Fig. 7 성분 10 점 × 2 패널 · Fig. 8 곡선 · 띠 · 이상점 · 실측 · Fig. 9 점 · 구간 · Fig. 10 네 패널 · Fig. 11 분포.
- 교차 판독: Fig. 8 · 9 · 10a–d 의 같은 점 (ε 0.481 · ε 0.426 세 점 · 실측 두 점) 을 서로 맞춰 holdout 실측 = 4CAL · 3CAL 로 좁힘.
- 곡선 지수 역산: Fig. 8 두 곡선 → ε^−0.50 · ε^−0.55.
- 구간 적중률 · 띠 기울기 대 예측 기울기 · 보정 Bruggeman 의 원천별 분해 (가정 명시).

---

## 12. 적용 인사이트 ★

- ① **다공도-only 기준선을 먼저.** 이 논문에서 1 매개 보정 Bruggeman 이 16 입력 Bayesian · 트리 모형과 RMSE 로 동률 이상이다. 우리 LHS ML · d_h 접힘 보고에 같은 fold 의 다공도-only (또는 보정 Bruggeman 꼴) 기준선을 반드시 둔다.
- ② **'동률' 과 '둘 다 0' 을 가른다.** R² · 예측값 분산 · 관측 분산을 같이 적는다. 예측값 범위가 관측 범위의 1/10 이면 그 모형은 평균을 찍고 있다 (Fig. 9).
- ③ **원천별 지표 + MSE 몫.** 소수 원천 (실측 2 개) 이 오차의 81 % 를 낼 수 있다. 우리도 원천 (생성 규칙 · 압력 조건) 별 RMSE 와 MSE 몫을 같이 보고한다.
- ④ **불확실성은 적중률로 말한다.** 예측 구간 적중률을 영역 안 / 밖으로 갈라 보고하고, 영역 밖에서 SD 가 커지는지 숫자로 본다. 선형 Bayesian 은 입력 공간 거리만 보므로 형상 영역 이동을 못 잡는다 (Fig. 10c,d).
- ⑤ **τ 규약은 식으로 적는다.** `D_eff/D = ε/τ` 인지 `ε/τ²` 인지, Bruggeman 지수가 τ 에 붙는지 D_eff 에 붙는지 식으로 적고 표 하나로 검산한다 (이 논문은 Table 2 는 맞고 Eq. 8 은 그림과 어긋남).
- ⑥ **합성 구 채움 → 실측 간격.** 기공 상에서 구 채움은 Bruggeman 띠에 붙고 실측 캘린더 전극은 1.2–1.4 배 높다. 우리 SE 상 합성 (DEM) 에서도 '합성이 실측보다 낮게 나오는가' 를 같은 방식으로 본다 — 수치는 이식하지 않는다.
- ⑦ **2D 기술자를 쓴다면** 외면 · 화소 PCA 대신 내부 단면의 수송 기술자 (수축 · 연결 · 병목) 를, 크기 바꿈으로 종횡비가 바뀌지 않게 쓴다.

---

## 13. 인용 가능 문장 (원문 그대로 · 쪽 표기)

1. "Tortuosity, defined as the ratio of the actual ion transport path to the shortest straight path, is a fundamental descriptor of transport in a LiB electrode's porous media." (p.1)
2. "Cross-validated ablation showed limited incremental predictive benefit from incorporating image features compared with porosity only inputs." (p.1, Abstract)
3. "The Bayesian formulation is therefore primarily useful for uncertainty-aware prediction rather than improved point-prediction accuracy." (p.1, Abstract)
4. "However, EIS relies heavily on assumptions, such as minimal electronic resistance, which may not always hold [4]." (p.2)
5. "The simulation imposes Dirichlet boundary conditions on two opposing faces of the volume (C = 0 and C = 1) to create a concentration gradient while applying Neumann (zero flux) conditions on the remaining four faces." (p.2)
6. "This formulation captures how pore-space geometry impedes ion transport relative to a straight path through a fully open volume." (p.2)
7. "This study used TauFactor to calculate the through-plane tortuosity of both real and synthetic microstructures along the z-axis." (p.3)
8. "A clearance value of −1 voxel was used; because a negative clearance permits partial overlap, the structures are described as partially overlapping sphere packings." (p.3)
9. "The distribution of median distances was discretized to whole voxel values and used to define the set of radii for generating synthetic spheres." (p.3)
10. "For the real NMC microstructures, tortuosity was calculated using the TauFactor standard graphical interface. For the synthetic dataset, the same pore-phase transport problem is evaluated in batch using the Python TauFactor implementation on each 3D TIFF volume." (p.4)
11. "The final holdout is created before image standardization or PCA fitting." (p.5)
12. "Within this development set cross validation (Fig. 7), fifteen components gave the lowest mean cross-validated RMSE among the tested settings (0.0944 ± 0.0211) with mean R2 = 0.0412 ± 0.1697." (p.5)
13. "The maximum R-hat was 1.0027 and the minimum bulk effective sample size was 3217.3, indicating satisfactory MCMC convergence." (p.6)
14. "Bayesian R2 is computed from posterior draws as a variance-based measure of in-sample model fit and is labeled explicitly as such; it is not presented as the test-set R2." (p.6)
15. "Performance is also reported separately for synthetic and real NMC532 holdout samples to prevent the synthetic-dominated pooled metric from being interpreted as real-electrode accuracy." (p.6)
16. "The data show the expected inverse relationship between porosity and tortuosity, with lower-porosity samples generally exhibiting higher transport resistance." (p.7)
17. "The feature-ablation analysis indicates that the PCA-derived image descriptors do not provide a measurable predictive advantage over porosity alone for the present Ridge-regression benchmark (Table 3)." (p.7)
18. "Second, six 2D surface views cannot fully represent the three-dimensional connectivity, constrictions, dead-end pores, and directional transport pathways that govern effective diffusion." (p.7)
19. "Third, PCA preserves directions of large pixel-intensity variance rather than features selected specifically for sensitivity to tortuosity, so subtle transport-relevant descriptors may be diluted during dimensionality reduction." (p.7)
20. "These are plausible explanations rather than individually verified causes." (p.7)
21. "A calibrated Bruggeman exponent is fitted on the development/training set only; the resulting exponent is α = 1.1002 and is then evaluated unchanged on the locked holdout." (p.7)
22. "For example, Ebner and Wood [37] reported deviations of up to 100% when applying the Bruggeman relation to electrodes with nonspherical particles." (p.7)
23. "These source-specific results show that the pooled metric is dominated by synthetic samples and that transfer to real NMC532 volumes remains the principal limitation of the present model (Table 4, Fig. 9)." (p.8)
24. "Fig. 10 is interpreted conservatively; with a small number of real holdout samples, visual clustering around zero is not sufficient to establish homoscedasticity or normal residuals." (p.8)
25. "A single segmented SEM image is replicated six times to match the model input dimension, so the six inputs are not independent orthogonal views." (p.8)
26. "The locked-holdout comparison shows that Bayesian regression is competitive with the standard regressors but is not the most accurate point predictor in this dataset." (p.8)
27. "The two real NMC532 holdout volumes exhibit much larger error than the synthetic holdout, confirming that increasing synthetic sample count alone does not eliminate morphology-domain mismatch." (p.8)
28. "As both tortuosity and porosity were derived from the segmented images, inaccuracies in binarization directly affected both the input features and the comparison metric, compounding the error in this qualitative test." (p.9)
29. "Direct transfer to strongly different architectures, such as irregular lithium iron phosphate (LFP) particles or flake-like graphite anodes, is not supported by the present results." (p.10)
30. "The model should therefore be viewed as a rapid surrogate within a defined microstructural domain rather than as a universal electrode tortuosity predictor." (p.10)
31. "For instance, descriptors such as connectivity, constriction factor, and triple-phase boundary density are critical for understanding ion and electron transport but were not included in the present generation process because of computational complexity or a lack of direct access to synthetic structures." (p.10)
32. "However, with only two real volumes in the holdout set, statistically robust conclusions regarding real electrode predictive accuracy and generalization cannot yet be established." (p.10)

**우리 덱 · 원고용 한 줄 (영문 초안 · 랩 표기 · 원문 숫자만)**
- "For NMC532 pore-phase tortuosity factors, a single-parameter Bruggeman baseline calibrated on training data (RMSE 0.1648) matched or outperformed image-feature regressors (Bayesian 0.1677) on a 32-sample locked holdout (Vajja et al., J. Energy Storage 2027)."
- "In that study, two real held-out electrodes accounted for ~81% of the pooled squared error (our arithmetic from their Table 4)."

---

## 14. 주의 / 한계 (인용 규율 · 원문 내부 불일치 포함)

**인용 규율**
- τ 는 tortuosity factor 로 인용한다 (`D_eff/D = ε/τ`). 경로 비로 인용하지 않는다.
- 숫자는 NMC532 기공 상 · through-plane · 복셀 298/398 nm 조건으로만. 우리 SE 상 · DEM · LHS ML 숫자와 같은 표에 섞지 않는다.
- '영상 무용' 은 이 자료 · 이 특징 (외면 + 화소 PCA) · 이 모형 범위로 한정해 인용한다.
- 실측 일반화 · 불확실성 보정에 관한 주장의 근거로 쓰지 않는다 (실측 holdout 2 개 · 적중률 미보고).
- SEM (Fig. 12) 결과는 정성 · 숫자 없음 — 인용 금지.

**원문 내부 불일치 (확인한 산술과 같이)**
- ① **Eq. 8 ↔ Fig. 8 곡선 · holdout RMSE.** Eq. 8 은 τ = ε^−α (α = 1 · 1.1002) 인데, Fig. 8 곡선은 ε = 0.325 에서 ≈1.75 · ≈1.85 · ε = 0.518 에서 ≈1.39 · ≈1.435 [판독] → 지수 0.50 · 0.55 [카드 산술]. Eq. 8 그대로면 ε = 0.325 에서 3.08 · 3.44, ε = 0.518 에서 1.93 · 2.06. holdout RMSE 0.1999 (고정) 도 ε^−0.5 쪽 크기 (τ = 1/ε 이면 합성 holdout 오차만 ≈0.4–1.3). 곡선과 RMSE 는 τ = ε^−α/2 를 쓴 것으로 보이고 인쇄된 식만 다르다.
- ② **말 정의 ↔ 계산 양.** p.1 · p.2 의 '경로 길이 비' 정의와 Eq. 2a–3 의 tortuosity factor (D_rel = ε/τ 로 Table 2 검산 일치) 가 같은 기호 τ 로 쓰인다.
- ③ **Table 1 ↔ Table 2 다공도.** 2CAL 37.5 vs 37.6 · 3CAL 36.6 vs 36.5 · 4CAL 33.5 vs 33.6 (%). Table 1 = NREL 재수록 · Table 2 = TauFactor 복셀 셈 — 출처 차로 보이나 원문은 설명하지 않는다. 본문 요약 (33.6–51.8 % · 평균 41.8 %) 은 Table 2 를 따른다 (Table 1 평균은 41.81 %).
- ④ **p.10 다공도 범위 ↔ 그림.** "spanning a range that matches porosity distributions observed in actual NMC samples (typically between 18% and 46%, as reported in [40])" 인데 합성 ε 는 ≈0.328–0.495 [판독 Fig. 8 · Fig. 10b,c] — 18–33 % 가 비고 46–50 % 가 넘친다.
- ⑤ **p.5 '(Fig. 6)' ↔ Fig. 6.** 축소기 (Truncated SVD · Gaussian random projection) 비교를 Fig. 6 으로 가리키지만 Fig. 6 은 PCA 점수 그림이고 비교는 Table 3 에 있다.
- ⑥ **p.8 '(Fig. 11)' ↔ Fig. 11.** 표본 밖 R² 사후 분포 (중앙 0.0332 · [−0.100, 0.091]) 를 Fig. 11 로 가리키지만 Fig. 11 은 훈련 Bayesian R² (중앙 0.280) 하나뿐이다.
- ⑦ **p.5 PCA 서술 ↔ Fig. 5.** "preserving most of the dataset's variance" 인데 Fig. 5b 에서 50 성분 누적 ≈0.42 · 고른 15 성분 ≈0.13–0.14 [판독].
- ⑧ **p.7–8 해석 ↔ Fig. 8.** "the synthetic volumes feature overlapping and clustered particles that deviate from ideal packings" 로 Bruggeman 한계를 '강화' 한다고 쓰지만 합성 띠는 ε^−0.5 곡선 +0.03 안에 붙고 크게 벗어나는 것은 실측이다 (해석과 그림의 긴장 · 산술 불일치는 아님).

**확인하지 못한 점 (불일치로 단정하지 않음)**
- Table 2 의 z 길이가 전극 전체 두께라면 같은 면밀도 쌍의 두께 비는 (1−ε_UNCAL)/(1−ε_CAL) 이어야 한다: 1 쌍 0.805 vs z 비 76.3/146 = 0.52 (크게 다름) · 2 쌍 0.772 vs 0.807 · 3 쌍 0.828 vs 0.897 [카드 산술]. z 가 전체 두께인지 잘라낸 부분인지 원문에 없어 판단 보류 (1CAL 만 복셀 298 nm 인 것도 관련될 수 있음).
- "pooled metric is dominated by synthetic samples" (p.8) 는 표본 수로는 참 · 오차 몫으로는 실측 81 % — 뜻을 무엇으로 썼는지 원문에 없다.

---

## 15. 기법 용어 미니사전

- **tortuosity factor (τ)**: `D_eff/D = ε/τ` 로 정의되는 수송 저항 인자. TauFactor 가 Eq. 3 으로 낸다. 기하 경로 비 (τ_geo) 와 다른 양 (원문은 τ_geo 를 계산하지 않음).
- **D_rel (relative / normalized diffusivity)**: D_eff/D₀ = ε/τ (Table 2).
- **σ 꼴**: τ = σ_bulk ε / σ_eff (원문 p.4). 우리 용어로 σ_bulk/σ_eff = τ/ε 는 MacMullin 수 꼴 (원문엔 이 이름 없음).
- **Bruggeman 관계**: 다공도만으로 τ (또는 D_eff) 를 거듭제곱으로 근사. 원문 Eq. 8 τ = ε^−α · 그린 곡선은 τ = ε^−α/2 (§14 ①).
- **TauFactor**: 복셀 영상에서 정상 확산 Laplace 를 유한 차분으로 풀어 tortuosity factor 를 내는 공개 프로그램 (MATLAB · Python) [18].
- **Dirichlet / Neumann 경계**: 값 고정 (C = 0 · 1) / 법선 flux 0.
- **through-plane**: 전극 두께 방향 (여기선 z).
- **RSA (random sequential addition)**: 구를 무작위로 하나씩 넣는 채움 (PoreSpy [27]). **clearance**: 구 사이 최소 간격 — 음수 (−1 voxel) 면 겹침 허용.
- **3D watershed**: 거리 지도의 분수령으로 붙은 입자를 가르는 분할. **median distance to surface**: 입자 내부 복셀에서 표면까지 거리의 중앙값 — 반경 근사로 씀.
- **PCA / Truncated SVD / Gaussian random projection**: 화소 벡터의 차원 축소 (분산 최대 방향 / 중심화 없는 SVD / 무작위 투영).
- **Ridge / ElasticNet**: L2 / L1+L2 정규화 선형 회귀. **Random Forest / Gradient Boosting**: 나무 앙상블 회귀.
- **Bayesian 선형 회귀**: 계수 · 절편 · 잡음에 사전 분포를 두고 사후 분포를 구하는 선형 모형 (Eq. 5–7).
- **NUTS**: Hamiltonian Monte Carlo 의 적응형 표본기. **R-hat**: 사슬 간 수렴 진단 (1 에 가까울수록 좋음). **bulk ESS**: 유효 표본 수.
- **Bayesian R²**: 사후 draw 마다 계산한 설명 분산 비 — in-sample 진단 (원문이 시험 R² 와 구분).
- **사후 예측 구간 (posterior predictive interval)**: 새 표본 y 의 사후 예측 분포 구간 (Fig. 9 막대 = 95 %).
- **원천 통제 holdout (source-controlled)**: 실측 / 합성 원천을 정해진 개수로 넣어 학습된 전처리 전에 잠근 시험 집합.
- **원천 층화 CV (source-stratified)**: fold 마다 원천 비율을 맞춘 교차 검증. **중첩 CV**: 모형 선택까지 바깥 fold 로 감싸 선택 편향을 없애는 CV (원문은 쓰지 않음).
- **ablation**: 입력 일부를 빼고 성능 변화를 보는 시험.

---

## 16. litdb 연결 (메인 세션 확인용 · 이 실행에서는 INDEX 를 볼 수 없다)

- 원문이 인용한 것 중 litdb 카드가 있을 법한 편 (있으면 상호 링크 · 없으면 무시): Cooper et al. 2016 TauFactor [18] · Usseglio-Viretta et al. 2018 [23] (NMC532 자료 원전 · P. P. Mukherjee 공저) · Nguyen et al. 2020 'electrode tortuosity factor' [11] · Landesfeind et al. 2016 [4] · 2018 [38] · Ebner & Wood 2015 [37] · Chung et al. 2013 Bruggeman 타당성 [21] · Tjaden et al. 2016 [36] · 2018 [25] · Gayon-Lombardo et al. 2020 GAN 재구성 [28] · Norris et al. 2024 Bayesian CNN (Vishnugopi · Mukherjee 공저) [34].
- comparison_vs_ours: 물성 4 축 표 (A 이온 · B 산화 · C 기계 · D 전자) 에 넣지 않는다 — 🔧 방법 원전 블록 후보 (다공도-only 기준선 · τ 규약 · 원천 통제 holdout).
- 우리 원장 쪽 연결 후보: tau2 / τ_geo 규약 문서 · LHS ML (194 행) 보고 · d_h 접힘 — 위치는 메인 세션이 단다.

<!-- 끝 보고
slug: vajja2027_image_based_tortuosity_bayesian_regression
크롭 18 장 (본 것 13 = fig_1–fig_13 / 안 본 것 5 = tab_1–tab_5 · 표는 PDF 글 층 + 쪽 그림으로 읽음)
핵심 값: ① 잠근 holdout 32 — Bayesian RMSE 0.1677 · R² 0.0372 vs 훈련 보정 Bruggeman (다공도만 · α 1.1002) RMSE 0.1648 · R² 0.0699 (Table 5) ② 개발 CV (Ridge) 다공도만 0.0938 ± 0.0226 vs 영상 + 다공도 0.0944 ± 0.0211 (Table 3) ③ 실측 holdout 2 개 RMSE 0.6026 · 합성 0.0761 — 실측이 pooled MSE 의 81 % (카드 산술)
원문 내부 불일치: Eq. 8 τ = ε^−α ↔ Fig. 8 곡선 · RMSE 는 ε^−α/2 (α=1 → ε^−0.5) · 말 정의 (경로 비) ↔ Eq. 3 (tortuosity factor) · Table 1 ↔ Table 2 다공도 0.1 pp (2CAL · 3CAL · 4CAL) · p.10 '18–46 %' ↔ 합성 ε ≈0.33–0.50 · p.5 '(Fig. 6)' ↔ 축소기 비교는 Table 3 · p.8 표본 밖 R² '(Fig. 11)' ↔ Fig. 11 은 훈련 R² 만 · p.5 'preserving most of the dataset's variance' ↔ Fig. 5b 50 성분 ≈0.42
남은 [미확인]: CV fold 수 · 반복 수 · holdout 실측 2 개 선정 규칙 (판독상 4CAL · 3CAL) · 합성 복셀 물리 크기 · 자르기 전 생성 부피 · 실측 영상 크기 바꿈 방식 · 회귀 초매개 · TauFactor 수렴 기준 · SEM 출처 · Fig. 2 표본
못 한 것: flux 지도 · 사후 예측 검사 그림은 원문에 없어 확인 불가 · 화소 단위 영상 측정 (Fig. 4 흑백 비율) 안 함 · INDEX / comparison / properties / talk / git 은 메인 세션
INDEX 행 제안: vajja2027_image_based_tortuosity_bayesian_regression · J. Energy Storage 187 (2027) 126092 · NMC532 기공 상 tortuosity factor (TauFactor) 를 다공도 + 외면 2D 6 장 PCA 15 로 Bayesian 선형 회귀 — 보정 Bruggeman (다공도만) RMSE 0.1648 ≤ Bayesian 0.1677 · 영상 이득 없음 · 실측 holdout 2 개 RMSE 0.60 · ✅
comparison_vs_ours 에 넣을 점: 🔧 방법 원전 블록 — (a) 다공도-only 1 매개 기준선이 영상 ML 과 동률 이상 (우리 LHS ML 보고에 기준선 의무화 근거) (b) τ 규약: 이 논문 τ = tortuosity factor = 우리 tau2 쪽 · τ_geo 와 비교 금지 (c) 불확실성 구간이 형상 영역 밖 (실측) 에서 커지지 않음 — 물성 4 축 표에는 넣지 않음
-->
