# batch 343 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-24 · N-259)

대상: `zhou2025_superionic_surface_li_transport_lithiated_ketjen_black_carbon` · N-259 (1저자 12-24 업로드) · 본문 8 쪽 + SI 52 쪽 (그림 S1–S36 · 표 S1–S4 · Note 1–3)
서지: Jianbin Zhou … Chunsheng Wang, Shyue Ping Ong, Yan Yao, Ping Liu, *Superionic Surface Li-Ion Transport in Carbonaceous Materials*, *Nano Letters* 2025, 25 (34), 12876–12883 · DOI 10.1021/acs.nanolett.5c02729

리튬화 탄소 (특히 Ketjen black) 의 표면 Li 수송 실험 + LiC₆ 판 CI-NEB — DEM 0 · MPM 0 · FEM 0. 쪽 = PDF 쪽.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (LPSCl 200 mg 을 30 → 360 MPa 로 누르지만 두께 · 밀도 · 기공률 미기재 · 카드 §3b)

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D 결과를 3D 로 옮길 때

이 배치에 없음 (DFT 판의 덮임 의존이 셀 모양 (na = 1) 과 겹친다는 '모형 크기' 경고만 · 카드 §8 ③ — 2D/3D 문제는 아님)

## h — DEM 에서 FE · MPM 으로 넘긴 선례

이 배치에 없음

## i — 복합 양극 (AM + SE) 의 압력별 기공

이 배치에 없음 (양극 NMC811 : LPSCl : CNF = 60 : 40 : 3 · 200 MPa · 기공 미기재 · 카드 §3b)

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것

- [j] `zhou2025_superionic_surface_li_transport_lithiated_ketjen_black_carbon` (Zhou 2025 *Nano Lett.*) | 운전 적층압 · 셀 수 · 탄소별 두께가 없다 · 같은 4–5 mg 를 같은 ≈60 µm 로 적어 흑연이면 기공 ≈70–77 % 가 되는 어색함 | SI p.4 · 카드 §3b · §8 ⑭ | [미확인 · 카드 산술] | 압력을 바꾼 시험 없음

## k — DEM 의 한계

말 없음 (DEM 을 쓰지 않음)

## l — 소성변형이 왜 어려운가

말 없음

## m — 받아들일 통찰

- [m] `zhou2025_superionic_surface_li_transport_lithiated_ketjen_black_carbon` (Zhou 2025 *Nano Lett.*) | 두께를 바꿔 계면을 빼는 DC 층 저항 측정은 '층 저항 ÷ 셀 저항' 몫을 먼저 본다 — 이 논문 KB 는 60 µm 층 하나 0.25 Ω · 두 층 0.5 Ω = 셀 ≈91 Ω 의 0.55 % 이고 기울기가 한 자리 유효숫자 (0.5) 라 반올림만으로도 σ 가 16.4–20.1 mS/cm 로 흔들리고, 점 하나의 오차 (≈±2.5 Ω) 는 두께 신호 (1 Ω) 보다 크다 | 흐름 밖: 탄소 중간층 · 혼합 전도체 수송 측정 설계 | SI p.5–6 · Fig. S11 a · 카드 §6b · §8 ② | [판독 · 카드 산술] | 셀 수 [미확인]
- [m] `zhou2025_superionic_surface_li_transport_lithiated_ketjen_black_carbon` | 장벽 ↔ 활성화 에너지 일치를 기전 근거로 쓰려면 대조군 Ea 와 층간 장벽을 같이 놓는다 — 같은 Table S3 에서 흑연도 0.165 eV (KB 0.173 · SP 0.147) 라 층간 (0.44) 은 배제되지만 KB 고유의 길은 못 가린다 | 흐름 밖: 계산–실험 대조 보고 | p.3 · Table S3 · 카드 §8 ① | [카드 산술] | 세 탄소 모두 다공 압분체 유효값
- [m] `zhou2025_superionic_surface_li_transport_lithiated_ketjen_black_carbon` | 판 위 흡착 원자 NEB 의 '덮임' 은 셀 크기 이름이라 na = 1 판으로 줄어드는 자리에서 장벽이 계단처럼 떨어지면 주기 상 효과와 갈라야 한다 (1/24 2 × 2 ≈0.22 → 1/18 1 × 3 ≈0.15–0.16 eV) | 흐름 밖: 탄소 면 · 계면 Li 이동 DFT 설계 | Fig. 2 c · SI p.7 · 카드 §8 ③ | [판독 · 카드 해석] | 셀 크기 수렴 시험 없음
- [m] `zhou2025_superionic_surface_li_transport_lithiated_ketjen_black_carbon` | 비대칭 NEB 의 라벨이 어느 끝에서 잰 장벽인지 밝힌다 — Fig. S8 라벨 270 · 331 meV 는 봉우리 ≈205 · ≈268 meV + 끝점 낮아짐 ≈62–65 meV | 흐름 밖: NEB 보고 방식 | SI p.15 · 카드 §5b · §8 ⑥ | [판독] | —

## n — 논문 에이전트 후보

- [n] Persson, K.; Sethuraman, V. A.; Hardwick, L. J.; Hinuma, Y.; Meng, Y. S.; Ven, A. D.; Srinivasan, S.; Kostecki, R.; Ceder, G. Lithium Diffusion in Graphitic Carbon. *J. Phys. Chem. Lett.* 2010, 1 (8), 1176−1180. | m (덩어리 LiC₆ 장벽 비교 기준 · 카드 §5b · ref 37) | litdb 확인: papers/ 에 persson2010 없음 · 제목 grep 없음
- [n] Wang, Z., Selbach, S. M. & Grande, T. Van der Waals density functional study of the energetics of alkali metal intercalation in graphite. *RSC Adv.* 4, 3973-3983 (2014). | m (optPBE-vdW 를 고른 근거 · 카드 §5a · SI ref 8) | litdb 확인: 제목 grep 없음
- [n] Ye, L.; Li, X. A dynamic stability design strategy for lithium metal solid state batteries. *Nature* 2021, 593 (7858), 218−222. | m (흑연 중간층 · SI Table S4 'Li/G' · ref 26) | litdb 확인: 제목 grep 없음
- [n] Chen, Y.; Wang, Z.; Li, X.; Yao, X.; Wang, C.; Li, Y.; Xue, W.; Yu, D.; Kim, S. Y.; Yang, F.; Kushima, A.; Zhang, G.; Huang, H.; Wu, N.; Mai, Y.; Goodenough, J. B.; Li, J. Li metal deposition and stripping in a solid-state battery via Coble creep. *Nature* 2020, 578 (7794), 251−255. | m (탄소 관 안 Li 이동 · ref 20) | litdb 확인: chen2020 카드 없음 (다른 카드가 인용만)
- [n] Huggins, R. A. Simple method to determine electronic and ionic components of the conductivity in mixed conductors a review. *Ionics* 2002, 8, 300−313. | m (MIEC 전도도 측정법 · ref 40) | litdb 확인: 제목 grep 없음

## 카드 문제

없음 (원문 문제 16 건은 카드 §8 에 적음 · 17 줄 중 ⑤ 는 문제 아님)
