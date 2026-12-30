# 배치 445 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-30 · 듀엣3 · N-361)

카드 = `guo2026_se_particle_size_cam_fraction_coupling_ncm90_lammps_packing` (원문 = 출판사 PDF 12 쪽 + SI 6 쪽 · Fig. 1–5 · 식 (1)–(3) · 표 없음 · Fig. S1–S5 · 크롭 34 = 그림 11 + 식 3 + 근거 문단 20 · 판독 747 행 · 공개 원자료 없음).
서지 = Guo W., Yu Z., Hua L., Xu J., Wu J., Zhao F., Feng T., Wang Z., Huang G., Cheng J., *Particle Size and Composition Coupling Determine the Interfacial Stability in Sulfide All-Solid-State Battery Composite Cathodes*, ACS Appl. Energy Mater. 9 (2026) 12621–12632, DOI 10.1021/acsaem.6c02527.
⚠ 전도도 · 첫 용량 · 율속은 거의 다 그림에서 읽은 것이고, 유지율 (66.2 · 58.4 %) · 굴곡도 · 기공은 인쇄값이다. 셀 수와 오차가 적혀 있지 않다. 두 분말은 펠릿 전도도도 달라 (4.6 ↔ 6.3 mS/cm [판독]) 크기의 효과와 만든 법의 효과를 가르지 못한다. 수명 · 율속 · DRT · 단면 · XPS 는 가는 SE 하나의 자료다. 쪽 = PDF 쪽 (학술지 쪽 = 12620 + n).

---

## a — 순수 SE 압력별 기공
이 배치에 없음. 순수 SE 는 전도도 막대뿐이다 (가는 4.6 ↔ 굵은 6.3 mS/cm · Fig. 1b · e [판독] · 압력 안 적힘).

## b — 탈압 되돌아옴
이 배치에 없음. 양극을 240 MPa 로 누른 뒤 150 또는 10 MPa 로 두고 쟀다는 절차뿐이다 (p.2).

## c — 항복 · 경도 · 크리프
이 배치에 없음.

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음. Hertz 접촉에 점착을 더해 쓰지만 큰 변형에 대한 말이 없다 (p.2).

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
- [g] guo2026_se_particle_size_cam_fraction_coupling_ncm90_lammps_packing | 모델은 3D 구 충전이고 실물 기공 (9.43 ↔ 18.93 %) 은 2D FIB-SEM 단면이다. 둘을 잇거나 2D 를 3D 로 옮기는 말은 없다 | p.3 · p.9 · Fig. 2 · 5 | [본문] | 상태 (모사 ↔ 사이클 뒤) 와 조성도 달라 나란히 놓지 않는다

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음. LAMMPS 충전에서 굴곡도와 기공만 내고 전도도나 응력 계산으로 넘기지 않는다.

## i — 복합 양극 압력별 기공
- [i] guo2026_se_particle_size_cam_fraction_coupling_ncm90_lammps_packing | 압력별이 아니다. SE 크기별 모사 기공 19.56 (가는) ↔ 35.76 % (굵은) | p.3 | [본문] | 모델의 압력 · 조성 · 겹친 구를 세는 법이 적혀 있지 않고, 저자는 *"after densification"* 의 배치라고 적지만 (p.3) 그림의 상자 높이가 처음 값 (100 µm) 그대로라 누른 뒤의 값인지 확인할 수 없다 [판독] → 240 MPa 로 누른 양극의 기공으로 옮기지 않는다
- [i] guo2026_se_particle_size_cam_fraction_coupling_ncm90_lammps_packing | 사이클 뒤 단면 기공 9.43 (50 vol%) ↔ 18.93 % (60 vol% NCM90) · 가는 SE | p.9 · Fig. 5c · d | [본문] | 사이클 전 값 없음 · 문턱과 장 수 없음 · 조성의 차이지 늘어난 양이 아니다

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] guo2026_se_particle_size_cam_fraction_coupling_ncm90_lammps_packing | 모델의 가압은 z 방향 NPT 0.5 ns (1 fs × 500,000) 이고 압력 값이 없다. 적힌 단위 그대로라면 SE 구 하나의 레일리 시간 (가는 쪽 ≈0.6 · 굵은 쪽 ≈2.2 ns) 보다 짧아 준정적인 압분이 아니다 | p.2 · 카드 §4-E | [카드 산술] | E 24 GPa · ν 0.3 · ρ 1.64 g/cm³ 로 잡음 (저자의 값 없음) · 단위계 말이 없어 fs 가 오기인지는 모른다
- [j] guo2026_se_particle_size_cam_fraction_coupling_ncm90_lammps_packing | 전도도 셀을 누른 압력과 두께가 적혀 있지 않아 σ_eff 를 압력에 붙일 수 없다 | p.2–3 | [미확인] | φσ₀/σ_eff 에 기공을 넣지 못한다

## k — DEM 의 한계
- [k] guo2026_se_particle_size_cam_fraction_coupling_ncm90_lammps_packing (Guo 외 2026, ACS Appl. Energy Mater. 9, 12621–12632) | 말 없음. 시험 조건에 대한 유보만 있다: *"practical cells will need to operate under reduced pressures and higher CAM loadings"* | p.9 | [본문] | 입자 모델을 두고 한 말이 아니다

## l — 소성변형이 왜 어려운가
- [l] guo2026_se_particle_size_cam_fraction_coupling_ncm90_lammps_packing (Guo 외 2026, ACS Appl. Energy Mater. 9, 12621–12632) | 말 없음 (탄성 Hertz 와 점착만 적는다)

## m — 받아들일 통찰
- [m] SE 를 잘게 할 때 이온 쪽 이득과 전자 쪽 손해를 같은 침대에서 함께 낸다 · 단계 7 · 근거 = 50–70 vol% NCM90 에서 가는 쪽 σ_ion 이 1.1–3.5 배, σ_e 가 1/2.9–1/1.6 (EIS 값 · Fig. 1c · f [판독] · 조성마다 값 하나 · 탄소 말 없음 · 두 분말의 펠릿 전도도도 4.6 ↔ 6.3 으로 다름 · 전자 길의 굴곡도는 셈하지 않음)
- [m] 길이 비 굴곡도와 수송 tortuosity (φσ₀/σ_eff) 를 두 칸으로 나눠 싣는다 · 단계 7 · 근거 = 이 논문의 길이 비 3.914 · 6.360 은 자기 측정의 φσ₀/σ_eff 2.0–5.0 (50 · 60 vol% · 기공 무시 [카드 산술]) 과 크기가 맞지 않고, 그림에 그린 길의 투영 길이 비 (1.23 · 1.79 [판독 · 하한 · 저자가 그 길의 값이라고 적지는 않음]) 와도 크게 다르다
- [m] 입자 모델은 압력 · 물성 · 점착 값 · 시간 · 조성 · 입자 수 · 길찾기 규칙 · 상자의 처음과 나중 높이를 표 하나로 싣는다 · 흐름 밖: 보고 꼴 · 근거 = 이 논문에서 이 칸들이 거의 다 비어 되풀이할 수 없다 (카드 §4-E)
- [m] 율속 뒤의 회복 비로 두 셀을 견줄 때는 같은 율의 앞 회차로 나눈다 · 흐름 밖: 실험과의 대조 · 근거 = 0.25C 첫 회로 나누면 65.9 ↔ 43.1 % (인쇄 65.8 · 43.11 · 저자는 65.8 에만 분모를 밝힘), 같은 0.33C 로 나누면 72.2 ↔ 73.9 % (Fig. 4a [판독] · 곡선 하나씩)

## n — 논문 에이전트 후보
- [n] Lee, Y. K.; Shin, H. Modeling and simulation of a composite solid-state battery: The effects of stack pressure on electrochemical and mechanical behavior. J. Energy Storage 2024, 78, 110051 (원문 ref 28) | 단계 5 — 모델의 압력과 탄성률의 근거로 든 문헌 | 카드 없음 확인
- [n] Peng, L.; Yu, C.; Zhang, Z.; Xu, R.; Sun, M.; Zhang, L.; Cheng, S.; Xie, J. Tuning Solid Interfaces via Varying Electrolyte Distributions Enables High-Performance Solid-State Batteries. Energy Environ. Mater. 2022, 6 (2), e12308 (원문 ref 11) | 흐름 밖: 양극 안 SE 의 배치와 크기 | wishlist 에 이미 있음 (카드 없음)
- [n] Ma, T.; Wang, Z.; Wu, D.; Lu, P.; Zhu, X.; Yang, M.; Peng, J.; Chen, L.; Li, H.; Wu, F. High-areal-capacity and long-cycle-life all-solid-state battery enabled by freeze drying technology. Energy Environ. Sci. 2023, 16 (5), 2142–2152 (원문 ref 12) | 흐름 밖: SE 를 고르게 입힌 고담지 양극 | wishlist 에 이미 있음 (카드 없음)

## 카드 문제
- 새 카드의 원문 문제는 카드 §14 에 있다: 결론 (의 세기) 이 바뀜 7 (크기 축에 계면 자료 없음 · 같은 율로 견준 회복 비 · DRT 의 전압 서술 · 굴곡도와 기공의 모델 · 사이클 뒤 기공의 "increase" · 셀 사이의 차 · 전자 길과 "balance") · 값을 옮길 때 조심 9 · 오타 수준 넷.
- 다른 카드에서 본 틀린 곳: `tailored_cathode_microstructure_low_pressure_assb` 48 · 115–117 · 149 · 219 · 266 · 277 행이 100 회 유지율의 차를 "+7.5 / +19.7 / +35.2 %p" 로 적지만, 이 값은 비 (90.3/84.0 · 88.9/74.3 · 85.6/63.3) 에서 1 을 뺀 % 다. %p 로는 6.3 / 14.6 / 22.3 이다. 고치지 않았다.
