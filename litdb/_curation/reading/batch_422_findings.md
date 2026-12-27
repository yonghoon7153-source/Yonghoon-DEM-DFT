# 배치 422 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-28 · 듀엣2 · N-338)

카드 = `machida2012_zro2_coated_nmc111_amorphous_li3ps4_cycling_impedance` (원문 = 본문 5 쪽 · 보충 자료 없음 · 크롭 22 = 그림 5 + 근거 문단 17).
서지 (k · l 인용용) = N. Machida*, J. Kashiwagi, M. Naito, T. Shigematsu, "Electrochemical properties of all-solid-state batteries with ZrO2-coated LiNi1/3Mn1/3Co1/3O2 as cathode materials", Solid State Ionics 225 (2012) 354–358, DOI 10.1016/j.ssi.2011.11.026.
재료 = ZrO₂ 코팅 LiNi₁/₃Mn₁/₃Co₁/₃O₂ + 비정질 Li₃PS₄ + Li₄.₄Si (실험).  쪽 = 인쇄 쪽 (354–358).

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (밀도 · 기공을 재지 않음).

## b — 탈압 되돌아옴
이 배치에 없음 (성형 380 MPa · 지름 10 mm 만 적힘 · p.355).

## c — 항복 · 경도 · 크리프
이 배치에 없음.

## d — 단단한 입자의 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 범위와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
이 배치에 없음.

## h — DEM → FE · MPM
이 배치에 없음.

## i — 복합 양극의 압력별 기공
이 배치에 없음 (조성 59 : 39 : 2 질량비 · 담지량 8.35 mg/cm² · 380 MPa 만 적힘 · p.355).

## j — 가압 · 탈압과 닿는 한계
이 배치에 없음.

## k — DEM 의 한계
말 없음 (입자 계산이 없음).

## l — 소성변형이 왜 어려운가
말 없음.

## m — 받아들일 통찰
- [m] machida2012_zro2_coated_nmc111_amorphous_li3ps4_cycling_impedance | 접촉 넓이로 셈한 저항을 실측과 견줄 때 코팅 유무와 회차를 함께 맞춘다 | 단계 7 | 같은 가루 · 같은 380 MPa 에서 첫 충전 뒤 양극 쪽 저항이 670 ↔ 250 Ω·cm² (p.357 [본문]) 이고, 맨 시료만 10 회마다 약 190–250 Ω·cm² 씩 늘어남 (Fig. 5 [판독] · 30 회까지) · 접촉 넓이는 재지 않음 (카드 §3-4)
- [m] machida2012_zro2_coated_nmc111_amorphous_li3ps4_cycling_impedance | 이극 셀의 양극 저항을 적기 전에 SE 셀과 음극 대칭 셀로 두 몫을 먼저 확인한다 | 흐름 밖: 임피던스 배정 | SUS-316 셀 약 70 · Li₄.₄Si 대칭 셀 약 125 Ω·cm² 와 맞았다고 적음 (p.357 [본문] · 대칭 셀의 숫자와 스펙트럼은 안 실림 · 카드 §3-3)
- [m] machida2012_zro2_coated_nmc111_amorphous_li3ps4_cycling_impedance | 코팅은 양을 여러 점으로 바꾸고 점마다 저항까지 싣는다 | 흐름 밖: LZO 코팅 과제 | 0.7 mol% 는 낫고 그 두 배에서 첫 방전이 맨 시료의 절반 (p.356) · 다른 양의 저항이 없어 까닭을 가르지 못함 (카드 §3-1)

## n — 논문 에이전트 후보
- [n] H. Kitaura, A. Hayashi, K. Tadanaga, M. Tatsumisago, J. Electrochem. Soc. 157 (2010) A407. (제목 없음) | 흐름 밖: 고저항층의 인용처 | papers/ 에 카드 없음
- [n] H. Kitaura, A. Hayashi, K. Tadanaga, M. Tatsumisago, Electrochem. Acta 55 (2010) 8821. (제목 없음) | 〃 | papers/ 에 카드 없음
- [n] Y. Hashimoto, N. Machida, T. Shigematsu, Solid State Ion. 175 (2004) 177. (제목 없음) | 흐름 밖: Li₄.₄Si 음극 | papers/ 에 카드 없음

## 카드 문제
- `banerjee2020_interfaces_interphases_assb_review.md` 149 줄: 0.7 wt% → 원문 0.7 mol% · 50 회 용량 120 → 첫 방전 120, 50 회 뒤 115 · 맨 시료 "< 30 %" 는 남은 몫 (약 71 % [판독]) 이 아니라 잃은 몫과 맞음 · 단위 Ω/cm² → Ω·cm². 총설의 글인지 전사인지는 가르지 않음.
- `qi2025_high_voltage_limits_halide_sulfide_assb.md` 553 줄: 그 논문의 표가 이 논문을 근거로 ZrO₂ 의 전자 전도도를 high, 코팅 효과를 poor 로 적음. 원문은 ZrO₂ 가 전자를 통하지 않는다고 적고 0.7 mol% 는 효과가 있음.
- `ito2014_li2o_zro2_coated_nca_li2s_p2s5_graphite_all_solid_state_1ah_cell.md` 91 · 380 줄: Ito 등이 이 논문에 단 "상호 확산" 은 이 원문에 없는 말임 (카드의 옮김은 맞음). 380 줄의 "없음" 은 이 카드로 낡음.
