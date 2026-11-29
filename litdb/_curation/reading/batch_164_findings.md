# batch 164 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-95)

대상: `horst2025_am_morphology_ptfe_fibrillation_dry_electrode_powder_properties` — 실물 건식 전극 혼합·분말 압밀·전단·제막 실험. 황화물 SE 및 입자별 시뮬레이션 없음.  
서지: Marcella Horst, Franziska Beverborg, Lukas Bahlmann, Svenja Schreiber, Julius Gerk, Peter Michalowski, Arno Kwade, “Effect of active material morphology on PTFE-fibrillation, powder characteristics and electrode properties in dry electrode coating processes,” *Powder Technology* 451 (2025) 120451. DOI `10.1016/j.powtec.2024.120451` [인쇄 p.1].

## a — 순수 SE의 압력별 기공률

이 배치에 없음

## b — 탈압 회복량과 측정법

- [b] `horst2025_am_morphology_ptfe_fibrillation_dry_electrode_powder_properties` | \(ER=(V_{OD}-V_{ID})/V_{ID}\). \(V_{ID}\)는 펀치 최소 간격 2 mm에서의 금형 내 체적, \(V_{OD}\)는 탈형 뒤 체적. Gr/LFP/NCM 배합에서 36.85/10.46/13.16%. 각 배합의 최대응력은 51.02/183.69/290.25 MPa로 서로 다름. | 카드 §3-3·§4·§6 / p.3–4 §2.3.2 식 (5), Fig. 3c p.8 | [인쇄] | 같은 압력에서의 회복률이 아니며 기공률 변화 %p도 아님. 탈형 후 측정 시각 [미확인].

## c — 항복·경도·크리프와 환산

- [c] `horst2025_am_morphology_ptfe_fibrillation_dry_electrode_powder_properties` | 벌크 압축의 Heckel 식 \(\ln(1/\varepsilon)=kp+A\)에서 \(P_y=1/k\). Gr/LFP/NCM = 50.86/489.70/355.57 MPa. | 카드 §3-3·§6 / p.4 식 (3), Fig. 3c p.8 | [인쇄] | 단일 AM이나 SE의 일축 소성 항복세기 아님. 일축 항복 환산식·경도·크리프 측정 없음.
- [c] `horst2025_am_morphology_ptfe_fibrillation_dry_electrode_powder_properties` | 링 전단 항복궤적의 \(\sigma_C=9159/14112/6242\) Pa, \(\tau_C=2252/3071/1608\) Pa (Gr/LFP/NCM). | 카드 §3-3·§6 / p.4 §2.3.3, Fig. 4c p.9 | [인쇄] | 비구속 분말 항복강도와 응집 절편. Heckel \(P_y\)나 입자 재료 항복과 별개.

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도와 수치 오차

이 배치에 없음

## g — 2D에서 3D로 전이할 때의 근거

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — AM+SE 복합 양극의 압력별 기공률

이 배치에 없음

## j — 가압·탈압에 닿는 저자 명시 한계

- [j] `horst2025_am_morphology_ptfe_fibrillation_dry_electrode_powder_properties` | 롤 유입 방향의 실제 가압 길이를 모르므로 선하중에서 갭 응력을 바로 얻을 수 없다. Gr 막 약 41%로 등가 응력 6.86 MPa를 정했다. 그 응력에서 LFP 분말 54.62% 대 막 51.95%이며 저자는 미분에 따른 유효 가압 면적 차이를 가능 원인으로 든다. | 카드 §3-5 / §3.3 p.10, Table 6, Fig. S3 SI p.3 | [인쇄] | Gr은 독립 검증이 아니다. 원문의 길이 약 0.97 mm는 인쇄 선하중/응력으로 얻는 \(66.67/6.86\simeq9.72\) mm와 불일치 [카드 산술].

## k — DEM 한계에 관한 직접 인용

이 배치에 없음

## l — 입자 소성변형 계산의 난점·우회·비용

이 배치에 없음

## m — 바로 받아들일 통찰

- [m] `horst2025_am_morphology_ptfe_fibrillation_dry_electrode_powder_properties` | **흐름 밖: 믹싱** — PTFE 전 기준선과 섬유화 구간 \(\Delta E_m\)를 누적값과 함께 기록한다. V 누적값은 NCM이 가장 크지만 III→IV 증가분은 Gr/LFP/NCM 약 129/133/103 kJ/kg이다. | 카드 §3-2·§9 / 식 (1) p.3, Fig. 2a p.8 | [판독] 기호 중심, 주눈금 50 kJ/kg, 점당 약 ±5 kJ/kg; [카드 산술] IV−III, 약 ±10 kJ/kg | 단계의 평균 부하 비교용. 축 토크·국소 전단응력이 아니다.
- [m] `horst2025_am_morphology_ptfe_fibrillation_dry_electrode_powder_properties` | **흐름 밖: 섬유화 종료 판정** — 자유 AM 피크와 큰 응집 피크를 따로 추적하고 같은 채취분의 SEM·비저항으로 확인한다. NCM에서 약 10 µm 피크가 회복되고 약 1000 µm 피크가 줄어 단순한 단조 섬유화 설명이 깨진다. | 카드 §3-2 / p.6 §3.1, Fig. 1 p.7, Fig. 2e p.8 | [인쇄] | PSD는 개별 섬유 길이가 아니며 CA 포획률·절단률은 미측정.
- [m] `horst2025_am_morphology_ptfe_fibrillation_dry_electrode_powder_properties` | **단계 0·6 / R4** — \(V_{ID,\min},V_{OD},\rho_{\rm true}\)를 따로 보관해 하중 중 기공률과 체적 회복을 구별한다. Gr의 최대압축 기공률 15.6%와 회복 36.85%는 서로 다른 분모를 갖는다. | 카드 §3-3·§6 / 식 (2)·(5) p.4, Fig. 3c p.8 | [인쇄] | 전이할 것은 정의이며 PTFE 전극 분말의 회복률 자체가 아니다.
- [m] `horst2025_am_morphology_ptfe_fibrillation_dry_electrode_powder_properties` | **단계 7 / 수송** — 패스별 막 두께·\(R\)·\(RA/s\)를 함께 보고한다. NCM 막이 658→89 µm로 얇아질 때 \(R\)은 123.88→42.65 Ω로 줄지만 비저항은 오른다. | 카드 §3-4·§6 / Fig. 5b p.10, §3.3 p.11, Fig. S4 SI p.3 | [인쇄] 두께·저항, 비저항 증가 방향은 본문·SI 그림 일치 | 두께 방향 전자 측정. \(R\) 감소는 이온 경로나 CA 방출의 독립 증명이 아니다.

## n — 참고문헌 중 원문 확인 후보

- [n] N.A. Armstrong, R.F. Haines-Nutt, Elastic recovery and surface area changes in compacted powder systems, Powder Technol. 9 (1974) 287–290, https://doi.org/10.1016/0032-5910(74)80054-9. | b·m: in-die/out-die 회복 기준과 측정 시점의 원 방법. 카드 §3-3·§6, 식 (5)의 ref [23]. | 정본 확인 못 함 (API)
- [n] J.R. Johanson, A rolling theory for granular solids, J. Appl. Mech. 32 (1965) 842–848, https://doi.org/10.1115/1.3627325. | j·m: 벌크 압축성·벽 마찰에서 롤 유입과 가압을 연결할 때의 전제. 카드 §3-4·§3-5·§6, ref [22]. | 정본 확인 못 함 (API)
- [n] L. Froboese, P. Titscher, B. Westphal, W. Haselrieder, A. Kwade, Mercury intrusion for ion- and conversion-based battery electrodes – structure and diffusion coefficient determination, Mater. Charact. 133 (2017) 102–111, https://doi.org/10.1016/j.matchar.2017.09.002. | m: 기하 기공률과 수은압입 기공 입구 분포의 관측 범위 구별. 카드 §3-6·§4, ref [20]. | 정본 확인 못 함 (API)

## 카드 문제

- (메인 세션 대조) [n] 후보였던 Matthews 2024 (ref [11]) · Tao 2023 (ref [13]) 은 정본에 카드가 있다 → 뺐다 · 카드 🔗 에 연결 [메인 세션 대조 2026-11-30].
- `wolf2026_extruder_vs_batch_mixing_core_shell_dry_sulfide_cathode` L343 이 이 논문을 '토크 · 전력' 근거로 적는데, 이 논문에는 토크 측정이 없다 (공구 전력 적분뿐 · 식 (1) p.3) [메인 세션 대조 2026-11-30].
- 원문 내부 불일치: 펀치 시험 '같은 종말 간격' 이 원문 숫자로 성립하지 않음 (카드 §4 (ii)) · SI Fig. S5c LFP 막 137 µm ↔ Table 4 133–135 µm [메인 세션 대조 2026-11-30].
