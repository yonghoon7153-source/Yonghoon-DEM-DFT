# batch 166 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-97)

대상: `wei2024_ptfe_dry_binder_reduction_high_loading_graphite_anode` · 후보 표 N-97 · 3순위 DEM 자료 중 **흐름 밖: 건식 음극 PTFE 열화**. 연구 방법은 입자 DEM이 아니라 실험 + 분자 DFT다.  
서지: Ziqi Wei, Dewen Kong, Lijiao Quan, Jiarong He, Jingyuan Liu, Ziyuan Tang, Si Chen, Qinqin Cai, Ruiqin Zhang, Haijing Liu, Kang Xu, Lidan Xing, and Weishan Li. “Removing electrochemical constraints on polytetrafluoroethylene as dry-process binder for high-loading graphite anodes.” *Joule* 8 (2024), 1350–1363. DOI `10.1016/j.joule.2024.01.028`. PDF 표지 p.1·본문 첫 쪽 p.2 대조.

## a — 순수 SE의 압력별 기공·진밀도·하중 상태

이 배치에 없음

## b — 탈압 회복량과 측정 방법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음

## d — 단단한 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙의 범위와 대안

이 배치에 없음

## f — MPM 접촉·다물체·강체 결합과 해상도

이 배치에 없음

## g — 2D에서 3D로 전이할 때의 증거·경고

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — AM + SE 복합 양극의 압력별 기공

이 배치에 없음

## j — 가압·탈압 계산에 직접 닿는 저자 명시 한계

이 배치에 없음

## k — DEM 한계에 대한 직접 진술

이 배치에 없음

## l — 입자 소성·큰 변형의 어려움과 우회·비용

이 배치에 없음

## m — 받아들일 통찰

- [m] `wei2024_ptfe_dry_binder_reduction_high_loading_graphite_anode` | **흐름 밖: §8-3 음극 열화의 F 기원 대조.** LiPF₆ 계의 LiF 피크만 인용하지 말고, F 없는 LiClO₄로 바꾼 E-graphite를 1.0 V까지 분극한 뒤 검출된 LiF와 무통전 침지 대조를 함께 인용한다. | 카드 §0, §3-3, §6-2; p.6–8, Fig. 3D–E, Fig. S6–S7 | [인쇄] | 액체계에서 바인더 유래 LiF 경로의 존재를 지지할 뿐, ASSB Li 소모량이나 PVDF 개시 전위는 주지 않는다.
- [m] `wei2024_ptfe_dry_binder_reduction_high_loading_graphite_anode` | **단계 7·후보 D0 후처리:** 기하학적으로 닿은 바인더와 전자 전달에 노출된 바인더를 별도 집계한다. 흑연 피복 후 사이클 시 선택한 두 C 1s 피크 중 생성물 몫이 69%에서 37%로 낮아지지만 남아 있다. | 카드 §3-3–4, §6-2, §8; p.9–10, Fig. 5C–E,H, Fig. S13 | [인쇄]; 후처리 규칙은 카드 제안 | 표면 피크 면적은 3D 접촉 면적, 벌크 분해율 또는 접촉 전도도가 아니다.
- [m] `wei2024_ptfe_dry_binder_reduction_high_loading_graphite_anode` | **결과 전 대조 항목·흐름 밖 계면저항:** 피복량 비교에 ICE, 가역 용량, 국소 두께, `R_f+R_ct`를 함께 둔다. 1.25 → 2 wt%에서 평균 ICE 90.88 → 91.47%지만 저항 23.38 → 29.45 Ω, 평균 되꺼낸 용량 351.45 → 347.00 mAh/g다. | 카드 §3-2, §3-4, §9; Fig. 5B, Fig. S10–S11, Table S1 | [인쇄] | 세 번째 저율 사이클 후 액체 반전지의 피팅 저항. 고체 접점 저항으로 옮기지 않으며, 파우치 E/TE는 코팅만 다른 배합도 아니다.
- [m] `wei2024_ptfe_dry_binder_reduction_high_loading_graphite_anode` | **단계 0의 보고 규칙·흐름 밖 파우치 검증:** 셀 크기, 실측/계산, 정규화 분모, 시험 중 하중을 한 줄에 고정한다. 약 220 mAh급 TE 이층의 유지율은 넷째 사이클 방전량 기준, 25°C·9 psi·C/3에서 저자 보고 1,700회 후 87.3%. 258.7 Wh/kg는 별도 95.6 Ah 적층 설계 계산이다. | 카드 §3-5, §4-1, §11; p.9–10, 13, Fig. 5I, Fig. S1, Fig. S15, Table S3, Table S5 | [인쇄] | S15 색 범례가 본문과 반대. 셀 귀속은 Fig. 5I·본문으로, 유지율 분모는 S15 캡션으로 확인한다.

## n — 원문을 더 볼 논문 후보

- [n] Guobao, L., Rongjian, X., and Chen, L. (1996). The influence of polytetrafluorethylene reduction on the capacity loss of the carbon anode for lithium ion batteries. Solid State Ion 90, 221–225. | m: 초기 흑연 음극 용량 손실 중 PTFE 환원에 귀속한 양과 직접 증거를 확인. 카드 §3-3, §12; p.3, ref. 29. | 정본 카드 없음 · batch_165 [n] 의 G. Li · R. Xue · L. Chen 1996 (lee2023 ref [43]) 과 같은 논문 [메인 세션 대조 2026-11-30]
- [n] Liu, W., Huang, X., Guobao, L., Wang, Z., Huang, H., Zhonghua, L., Xue, R., and Chen, L. (1997). Electrochemical and X-ray photospectroscopy studies of polytetrafluoroethylene and polyvinylidene fluoride in Li/C batteries. J. Power Sources 68, 344–347. | m: PTFE/PVDF 전위와 생성물 비교의 원자료 후보. Wei가 제시하지 않은 PVDF 개시 전위의 측정 유무부터 확인. 카드 §0-1, §12; p.3, ref. 31. | 정본 카드 없음 (papers/ 목록 · 제목 grep) [메인 세션 대조 2026-11-30]
- [n] Tao, R., Steinhoff, B., Uzun, K., La Riviere, B., Sardo, K., Skelly, B., Hill, R., Cheng, Y.-T., and Li, J. (2023). Correlation among porosity, mechanical properties, morphology, electronic conductivity and electrochemical kinetics of dry-processed electrodes. J. Power Sources 581, 233481. | m·단계 7: 건식 전극 기공·형상·전자전도를 어떤 동일 시편에서 함께 측정했는지 확인. ASSB 압밀 자료로 선판정하지 않음. 카드 §12; p.3, ref. 23. | 정본 카드 없음 (`tao2023_dry_mixing_degree…` 는 ref. 22 쪽 · 다른 논문) [메인 세션 대조 2026-11-30]

## 카드 문제

- **원문 내부 불일치 — 파우치 범례·캡션:** Fig. S12·S15 캡션은 TE/TE 중복. S12는 실제로 파우치이나 p.10의 반전지 문단에서 인용. S15의 E/TE 색 귀속은 Fig. 5I·본문과 반대다. Fig. 5I·S15의 ‘4–1500’ 주기와 약 1700까지 이어지는 곡선·본문 1700회도 다르다. 유지율의 100%는 첫째가 아니라 **넷째 사이클**이다.
- **원문 내부 불일치 — 실측/계산·외형:** 표지·요약의 258.7 Wh/kg는 Fig. S1·Table S5에서 **95.6 Ah 설계 계산**이다. 실제 수명 시험 셀은 Table S3–S4의 약 220/224 mAh. [카드 산술] Fig. S1 외형 `580×114×9 mm³ = 595.08 mL` 대 Table S5 `598.88 mL`. 표의 `348.8 Wh/0.59888 L`가 인쇄 VED 582.4 Wh/L와 맞는다.
- **원문 내부 불일치 — 대조군 부하·피크 비:** Fig. S1의 공통 부하 서술과 달리 TE는 4.8/5.2, E는 4.9/5.1 mAh/cm²(Table S3–S4). N/P도 `5.2/4.8 ≈ 1.08`, `5.1/4.9 ≈ 1.04` [카드 산술]. PTFE·도전재 배합도 다르다. Fig. 5D에서 줄어든 것은 **생성물 몫** 69 → 37%; `잔존 PTFE/생성물`은 `31/69 → 63/37`로 오히려 증가한다.
- **귀속 한계:** Fig. 1B의 대표 ICE 차 `90.5−69.5 = 21.0%p`와 Table S1의 평균 비가역 용량 차 `132.29−37.65 = 94.64 mAh/g`는 다른 지표다. [카드 산술] E 배합의 직접 LiF 생성 전하 상한은 모든 F가 반응해도 `2F상수/[3.6 M(CF₂)] × 1.5/97.7 ≈ 16.5 mAh/g_흑연`. 셀 손실 차를 곧바로 PTFE 유래 LiF의 양으로 쓸 수 없다.
- **단위·통계:** p.12–13 단위는 쪽 렌더로 확인 — Cu 8 µm · 코인 분리막 25 µm · 주액 120 µl · 파우치 분리막 20 µm · 이슬점 −45 °C [인쇄](처음 판의 ‘mm/ml와 부호 의심’은 글 층 추출에서 µ·−가 빠진 것 · 원문 문제 아님) [메인 세션 대조 2026-11-30]. 롤의 60 ton은 접촉면적이 없어 MPa 환산 불가. Sup2의 SD 보고 확인과 달리 Table S1–S2에 SD 열 없음. Table S2 TE 방전 평균 265.91 mAh는 표시된 세 값의 산술평균 265.9167 mAh와 마지막 자리 차이.
- **서지·타 카드:** 후보 행과 p.1–2 서지는 일치. b24 L372·b27 L421의 제공 서지 밖 해석 및 같은 저자·해 카드 유무는 **정본 확인 못 함 (API)**. 타 카드의 오류로 확정할 사항 없음.
- **n 후보 정리 [메인 세션 대조 2026-11-30]:** Tao 2023 *J. Power Sources* 580 (ref. 22 · 건식 혼합 정도) = 정본에 카드 있음 (`tao2023_dry_mixing_degree_ptfe_fiberization_dry_nmc622_cathode`) → 🔗 연결 · n 에서 뺌. 그 줄 (카드 §12 [22] 도) 의 논문 번호 (article no.) 233579 는 원문 PDF 참고문헌과 정본 카드 DOI 로는 **233379** → 카드 §12 [22] 도 233379 로 고침 [메인 세션 대조 2026-11-30].
