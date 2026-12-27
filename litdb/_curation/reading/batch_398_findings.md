# 배치 398 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-314)

카드 = `barai2024_phase_field_void_formation_li_se_surface_diffusion_creep` (원문 = 본문 14 쪽 + SI 9 쪽 · 크롭 45 = 그림 18 + 표 2 + 식 6 + 근거 문단 19).
서지 (k · l 인용용) = Barai P., Fuchs T., Trevisanello E., Richter F.H., Janek J., Srinivasan V., *Study of Void Formation at the Lithium|Solid Electrolyte Interface*, Chem. Mater. 2024, 36, 2245–2258, DOI 10.1021/acs.chemmater.3c01708.
재료 = Li 금속 | LLZO · 상장 계산 + 박리 실험.  쪽 = PDF 쪽 (p.1 = 인쇄 2245).  "박리" = Li 를 전류로 벗겨 냄 (stripping).

---

## a — 순수 SE 압력별 기공
이 배치에 없음.

## b — 탈압 되돌아옴
이 배치에 없음 (Fig. S7 의 단 내리기는 운전 적층압이다).

## c — 항복 · 경도 · 크리프
- [c] barai2024_phase_field_void_formation_li_se_surface_diffusion_creep | Li 항복 0.7 MPa · 굳기 계수 2.0 MPa · "viscosity" 0.5 GPa · E 10 GPa · ν 0.42 는 모두 입력값이다.  항복은 문헌 폭 0.7–15 MPa 가운데 15 MPa 로는 7.5 MPa 에서 공극이 없어지는 것을 담지 못해 0.7 로 두었다 | Table 2 · p.9 (카드 §4-3) | [본문] | 이 논문이 잰 값이 아님 · 점성의 단위가 식 19 와 맞지 않음 · LPSCl 의 값이 아니다
- [c] 같은 카드 | 항복 문턱 + 선형 굳음이라 일정한 응력에서 변형이 멈춘다 (폰 미제스 응력 q 에서 (q − 0.7)/2.0).  실제 Li 는 0.2–0.6 MPa 에서도 흐른다 (`masias2019_…`) | 식 18–22 (카드 §3-5) | [카드 산술] · [카드 해석] | 원문은 다루지 않음

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음 (상장 · 계면 두께 0.5 µm 가정 · 격자와 수렴 시험은 적지 않음).

## g — 2D → 3D
- [g] barai2024_phase_field_void_formation_li_se_surface_diffusion_creep | 단면 하나 (10 × 6 µm²) 로 풀었고 차원을 적은 말이 없다.  공극 여럿이 든 더 큰 영역의 계산이 필요하다고 적는다 | p.4 · p.12 (카드 §4-5) | [본문] | 3D 로 옮길 때의 말은 없음

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] barai2024_phase_field_void_formation_li_se_surface_diffusion_creep | 공극을 없애는 적층압이 실험값을 크게 넘는다 (저자).  카드가 `wang2019_…` 와 견주면 0.1–0.4 mA/cm² 에서 6.7–12.5 배다 | p.10 · Fig. 8 (카드 §3-5) | [본문] · [판독 + 카드 산술] | 판정이 다름: 이 논문은 공극이 다 없어지는 압력, 실측은 전위가 치솟는 압력

## k — DEM 의 한계 (서지: Barai et al., Chem. Mater. 2024, 36, 2245–2258)
- [k] barai2024_phase_field_void_formation_li_se_surface_diffusion_creep | **말 없음** | — | — | —

## l — 소성변형이 왜 어려운가
- [l] barai2024_phase_field_void_formation_li_se_surface_diffusion_creep | 입자 이야기는 없다.  Li 의 항복에 대해 *"The existing literature is unclear about the exact yield limit of lithium metal, offering a range of measured values from as low as 0.7 to 15 MPa."*  우회 = 실험에서 본 압력 효과가 나오는 쪽 (0.7) 을 고름 | p.9 (카드 §3-5) | [본문] | 고르거나 가정한 값은 적어도 다섯 (표면 확산 · 항복 · 계면 두께 · 점성 · 처음 공극) · 계산 비용은 적지 않음

## m — 받아들일 통찰
- [m] barai2024_phase_field_void_formation_li_se_surface_diffusion_creep | **맞춘 값 · 맞춤에 쓴 실험 · 남겨 둔 실험을 결과 전에 표로 적는다**: 이 논문은 표면 확산 계수를 시각에 맞춰 골랐는지 적지 않고 (p.7), 공극 모양의 자료는 맞춤과 검증을 함께 돕는다고만 적어 (p.3) 시각과 깊이의 일치를 어느 쪽으로 읽을지 알 수 없다.  우리 쪽 = 단계 4 · R5 (항복 하나를 기공 하나에) | p.3 · p.7 · Fig. 5 (카드 §3-1 · §9-1) | [본문] · [카드 해석] | —
- [m] 같은 카드 | **맞댄 자료가 입력을 가를 수 있는지 먼저 본다**: 표면 확산을 열 배 바꿔도 떨어지는 시각은 1.45 배이고, 같은 전류의 실험끼리는 1.8 배 갈린다.  우리 쪽 = 단계 4 의 감도 셈 | Fig. 3c · 5e · S2 (카드 §3-1 · 3-2) | [판독] | 두 실험 셀의 압력 · 판정 전압이 같은지는 원문에 없음
- [m] 같은 카드 | **넣고 뺀 양을 나란히 센다**: 공극 넓이가 벗긴 Li 의 약 1/3 뿐이라는 셈에서, 고르게 벗긴 몫을 저절로 채워진다고 둔 것으로 읽히는 경계 조건 (식 11) 이 눈에 띄었다.  우리 쪽 = 단계 2 · 6 (판이 밀어낸 부피와 줄어든 기공) | 식 10 · 11 · Fig. 2E · S7 (카드 §3-3) | [판독 + 카드 산술] · [카드 해석] | 원문은 그 까닭을 적지 않음

## n — 논문 에이전트 후보
- [n] Krauskopf, T.; Mogwitz, B.; Rosenbach, C.; et al. Diffusion limitation of lithium metal and Li−Mg alloy anodes on LLZO type solid electrolytes as a function of temperature and pressure. Adv. Energy Mater. 2019, 9 (44), No. 1902568. | 흐름 밖 — 맞댄 실험 세 점의 원전 · 카드 §13 | papers/ 파일 없음
- [n] Krauskopf, T.; Hartmann, H.; Zeier, W. G.; et al. Toward a fundamental understanding of the lithium metal anode in solid-state batteries—an electrochemo-mechanical study on the garnet-type solid electrolyte Li6.25Al0.25La3Zr2O12. ACS Appl. Mater. Interfaces 2019, 11 (15), 14463−14477. | 흐름 밖 — 공극 폭 평균 10 µm 의 원전 · 카드 §13 | papers/ 파일 없음
- [n] Yang, M.; Mo, Y. Interfacial Defect of Lithium Metal in Solid-State Batteries. Angew. Chem. 2021, 133 (39), 21664−21671. | 흐름 밖 — 산화물이 있을 때의 표면 확산 · 카드 §13 | papers/ 파일 없음
- [n] Jäckle, M.; Helmbrecht, K.; Smits, M.; et al. Self-diffusion barriers: possible descriptors for dendrite growth in batteries? Energy Environ. Sci. 2018, 11 (12), 3400−3407. | 흐름 밖 — 표면 확산 장벽 · 카드 §13 | papers/ 파일 없음
- (이미 받을 목록에 있음) Yan 2022 · Zhang, X. 2020 · Shishvan 2021 · 2023 · Roy 2021 · LePage 2019.

## 카드 문제
- 이 카드 안에서 찾은 문제 없음.
- 이웃 카드: 없음 (고치지 않았다).
