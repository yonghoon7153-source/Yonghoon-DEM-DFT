---
title: "Ag–C 리튬 확산 (태영) — 리튬이 든 탄소와 Li–Ag 합금 곁에서 Li 가 움직이는 길 (2026-12-23 개설)"
date: 2026-12-23
updated: 2026-12-23
tags: [ag-c, Ag–C 리튬 확산, lithiated-carbon, lic6, li-ag, neb, uma, dft, interlayer, anode-free, track]
status: 계획 · 카드 초안 (proposed) · 반박 GY (Codex · agy) 보내는 단계 — 에너지 계산 0 건 · 1저자 확인 대기 · 기계 = kgy
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-mixed
---

# Ag–C 리튬 확산 (태영) — 계획

> **트랙 = Ag–C 리튬 확산 · 요청 = 태영 (W_ad 요청자) · 1저자 = 태영으로 보고 적는다 (사용자 확인 대기)** · 사용자 = 계산 담당 · 계산 쪽 결정은 '사용자' 로 적는다 (CEI · Zn 배터리와 같은 꼴).
> 용훈 포메이션 절 제목: `Ag–C 리튬 확산 (1저자 = 태영 · 확인 대기)` — W_ad 와 **따로** 둔다 (사용자 12-23 *'용훈 포메이션에 또 별도로 넣으면 좋을듯'*).
> 카드 = `db/properties/agc_li_diffusion_estimand_2026_12_23.json` · 결정 = `D-2026-12-23-agc-li-diffusion` (**proposed** — 아직 비준이 아니다) · 도는 곳 = kgy (사용자 12-23 *'이 시뮬 관련해서는 그럼 kgy에서 하면 될듯'*).

## 1. 요청 (12-23 · 사용자가 옮긴 카톡)

> 태영: *"결과 나온거 있나? 그리고 carbon interface에서 리튬 diffusivity 구할수 있나?"* · *"카본이라 함은 lithiated carbon이야"* · *"동석이 논문에서 했던거랑 비슷하게?"* · *"실버 분율이랑 lithiation정도에 따른 경향성 맞는 결과 있으면 좋을듯?"* · *"low temperature~로 시작하는 nat.comm. 논문에 drt기반 diffusivity … 그거 비슷하게 가면될듯?"*
> 사용자: *"관련해서 확인해보고 이것도 계획을 짜보고 codex, agy 리뷰 받고 진행해보자 용훈 포메이션에 또 별도로 넣으면 좋을듯"*

'결과 나온거 있나' 는 W_ad (Ag–C | Li 점착) 쪽 물음이다. UMA 단계는 12-02 에 대조 하나를 빼고 끝났고, 값은 DFT 확인 전이라 아직 내지 않는다 (`db/properties/wad_agc_li_interfaces_estimand_2026_12_01.json`).

## 2. 본보기 논문이 실제로 한 것

| 논문 | DFT 로 낸 것 | '확산 계수' 는 | 우리에게 |
|---|---|---|---|
| Yuan 2026 *Energy Storage Mater.* (`litdb/papers/yuan2026_flux_matching_coble_creep_nanoporous_bi_c_interlayer.md`) | 장벽 셋 — LiC₆ 표면 · Li₃Bi 표면 · 둘이 맞닿은 면 (길 하나씩 · 셀과 변형 미기재) | GITT 로 잰 값 (장벽과 이어지지 않는다) | 그림의 꼴을 빌린다 (은으로 바꿔서) · 값은 재현 표적이 아니다 |
| Kim 2026 *Nat. Commun.* (`litdb/papers/kim2026_agc_anodeless_lowtemp_pouch.md`) | 덩어리 Li–Ag 합금의 장벽 (3–11 원자 셀) | 없다 — 이 논문에는 DRT 도 임피던스도 없다 | 'drt' 는 DFT 를 적은 것으로 읽는다 (확인 대기) |
| Zhou 2025 *Nano Lett.* 25, 12876 (10.1021/acs.nanolett.5c02729 · arXiv 2405.16835 로 읽음 · litdb 에 아직 없다) | LiC₆ 표면의 Li 장벽을 덮임별로 | 리튬이 든 카본 블랙의 이온 전도를 쟀다 (활성화 에너지 0.17 eV) | 탄소 면이 빠른 길이라는 실험 근거 · 덮임이 높을수록 장벽이 낮다 |
| Park 2025 *Adv. Energy Mater.* (`litdb/papers/park2025_li_kinetics_agc_porous_interlayer_reservoir_free.md`) | — | GITT: 은을 넣은 층이 탄소만 있는 층보다 3.6 배 · 7.1 배 | 은 분율 경향의 **방향** 만 견준다 |

우리 것: 동석 논문 때 낸 LiC₆(0001) 위 Li 한 홉 (`db/properties/diffusion.json`) 과 그래핀 위 · 그래핀 틈의 Li 한 홉 (`db/properties/vgcf_hbn_neb.json`) 이 있다. 앞의 것은 Yuan 의 같은 표면과 맞는다.

## 3. 계획 — 한 장

**묻는 것**: 리튬이 탄소 면을 따라 · 합금 면을 따라 · 둘이 맞닿은 틈을 따라 갈 때 드는 에너지가 얼마나 다른가, 리튬화가 깊어지면 그 순서가 바뀌는가.

| 리튬화 상태 | 탄소 면 | 합금 면 | 맞닿은 틈 | 합금 속 (참고) |
|---|---|---|---|---|
| 중간 | LiC₁₂ (두 면) | LiAg | LiC₁₂ · LiAg | LiAg |
| 끝 | LiC₆ | Li₃Ag | LiC₆ · Li₃Ag | Li₃Ag |
| 리튬 석출 | LiC₆ (위와 같다) | Li | LiC₆ · Li | Li |

- **먼저 끝낼 셋 = '끝' 줄의 LiC₆ 면 · Li₃Ag 면 · 맞닿은 틈** — Yuan 의 그림과 같은 꼴이라 태영에게 가장 먼저 보여 줄 수 있다.
- **방법**: UMA 로 자리와 길을 빠짐없이 찾고 (어디로 가는가), DFT 로 높이를 확인한다 (얼마나 높은가). DFT 는 24 GB 카드에 드는 작은 셀에서 UMA 가 틀리는 만큼을 재는 데 쓴다.
- **값 두 개**: E_m (움직일 리튬이 이미 있을 때의 장벽 · 논문 그림과 같은 축) 과 Q (움직일 리튬이나 빈자리를 새로 만드는 에너지까지). 순서를 조건 없이 말하는 것은 둘이 같은 순서일 때만이다.
- **순서 문턱 0.10 eV** (상온에서 약 50 배). 그보다 작으면 '구별되지 않는다'.
- **차례**: 도구 넓히기 → 0 단계 대조 (UMA 가 우리 DFT 와 문헌 DFT 를 맞히나) → '끝' 세 모형 → 나머지 → 판정. 못 넘으면 멈추고 묻는다.
- **비용 상한 320 GPU 시간** (kgy 약 두 주 · 첫 그림은 시작 뒤 5–7 일). 어림의 근거와 셀 목록은 `db/inputs/agc_li_diffusion_2026_12_23/cells_check.json`.

## 4. 은 분율에 대해 미리 말해 둘 것

장벽만으로는 '은이 많을수록 빨라진다' 는 곡선이 나오지 않는다. 은은 부피로는 적다. Ag:C 1:3 (질량) 이면 합금이 고체 부피의 6 % (처음) – 17 % (리튬화 끝) 이고, 은 입자가 서로 떨어져 있으면 은 쪽이 아무리 빨라도 층 전체는 1.2–1.6 배쯤에서 멈춘다 (같은 json 의 `silver_share` · 고르게 흩어진 층의 Maxwell 식). 실측 3.6 – 7.1 배는 이보다 크다. 그래서 은 분율의 경향은 **합금끼리 이어지는가, 은이 탄소 쪽 길을 바꾸는가** 에 달렸을 수 있다. 우리는 세 길의 값에 은 부피 몫을 넣어 위아래 한계의 **띠**로 보여 주고, 예측이라고 부르지 않는다.

## 5. 태영에게 물을 것

1. 견줄 Ag:C 비율 (질량비) 2. 리튬화 정도를 무엇으로 재나 (용량 · 전압) 3. 탄소 종류와 입자 크기 · 은 입자 크기 4. 탄소 면을 따라가는 이동인가 · 층을 가로지르는 이동인가 5. 쓰는 곳 · 온도 · 시기 6. 'drt기반' 이 DFT 를 말한 것인가.

답이 오면 카드의 세 상태와 은 분율 띠의 가로축만 바뀐다. 0 단계와 '끝' 세 모형은 답을 기다리지 않아도 된다.

## 6. 기록

- **12-23** 요청 받음 → 논문 넷과 우리 옛 계산을 읽음 → 카드 초안 · 결정 (proposed) · 반박 요청서 GY. 카드에 들어간 셀 · 메모리 · 부피 몫은 `db/inputs/agc_li_diffusion_2026_12_23/cells_check.py` 가 다시 셈한다 (에너지 0 건).
- **12-23** 셀을 고르다가 W_ad 때 만든 셀 맞춤 도구가 후보 일부를 빠뜨리는 것을 찾았다 → `db/properties/wad_agc_li_matcher_gap_2026_12_23.json` (W_ad 에서 이미 고른 셀은 유효 · 새 카드는 온전한 목록을 쓴다).
- **⏭** 두 회신 (Codex · agy) → 대조표 → 카드 개정 → **사용자 비준 뒤에만** 도구 · 0 단계.
