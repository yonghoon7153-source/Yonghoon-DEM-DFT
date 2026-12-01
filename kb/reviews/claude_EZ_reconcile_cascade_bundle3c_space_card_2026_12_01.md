---
title: "EZ 처분표 — cascade 묶음 3C 카드 2 차 반박 · agy 한 곳 회신 (⚑보조 · GO 조건부) 항목별 점검 · 처분"
date: 2026-12-01
updated: 2026-12-01
tags: [review, cascade, screening, space-battery, bvse, bvlain, reconcile]
letter: EZ
track: cascade
channel: claude
kind: reconcile
status: 처분 끝 — 카드 개정 1 (결과 전) 반영 · 사용자 비준 2026-12-01 (§10 권고대로 · 할라이드 '두 판 다에서 이겨야' · 결정 active)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: single-source
---

요청: `kb/reviews/agy_EZ_prompt_cascade_bundle3c_space_card_2026_12_01.md`
회신: `kb/reviews/agy_EZ_reply_cascade_bundle3c_space_card_2026_12_01.md` (⚑보조 · agy 한 곳)

> 한 곳 처분표 · 칸마다 우리 점검 (카드 `db/properties/cascade_axes_bundle3c_space_estimand_2026_12_01.json` 원문과 대조). agy 는 카드 · bvlain 파일을 못 보고 요청서 글만 봤다. 새 축 ⑦ 계산 0 건 · 값 없음.

| 항목 | agy (⚑보조) | 우리 점검 | 처분 |
|---|---|---|---|
| 1 차 P0 넷 | 모두 풀렸다 | 같다 | — |
| Q1 P2 | ⑦ 계산 전, 묶음 2 문 다섯을 지나는 줄 A 후보 목록 · 개수를 봉인 기록에 | 맞다 — 문 목록은 닫힌 묶음 2 판독에서 기계적으로 나온다 (새 순위 아님) · 먼저 적어 두면 문을 나중에 손볼 틈이 없다 · ④ 호스트 규약 (§10 다섯째) 에 달려 있다 | **반영** — 봉인 기록에 문 통과 목록 · 개수 (⑦ 계산 전) |
| Q2 P1 | §3.4 의 홉 수 검산 Γ = ν₀ exp(−τ/kT) 를 빼라 (bvlain 의 eV 가 물리 장벽 · softBV 와 같은 척도인지 모르는데 지수에 넣으면 253 K 에서 10 자릿수 넘게 틀어진다 · '활성화 에너지 아님' 과 부딪힌다) · bvlain 변수 파일 해시 · 출처 · '내부 eV 척도' 명시 | **맞다** — τ 는 bvlain 0.25.1 내부 eV 척도의 **분류 문턱**이다 · 홉 수 검산 결정 (`D-2026-09-27-barrier-hop-count`) 은 장벽 (Ea) 을 **인용할 때** 거는 줄이라, τ 를 장벽으로 인용하지 않으면 걸리지 않는다 — 카드가 그 줄을 붙인 것이 과잉이었다 · 변수 파일 해시는 이 세션에서 낼 수 있다 (wheel 8c785978… 와 같은 판의 data/anion.pkl 85e265b9… · cation.pkl d5dd61b0… · covalent_radii_softvb.pkl 746a2060… · quantum_n.pkl 66b1c93c… · shannon-radii.json 70c4aded… · core.py 9dc668a8… · potentials.py c54c5157…) · 출처는 bvlain 반경 표 머리말이 적은 Chen, Wong & Adams 2019 만 확인됨 — agy 의 'Adams & Rao (2017)' 는 원문을 못 봐서 싣지 않는다 | **반영** — 홉 수 줄 · τ-L 판의 Γ 어림을 빼고, 'τ · E_3D 를 장벽 · Ea · 홉 속도로 인용하지 않는다' 를 금지 서술에 · 변수 파일 해시를 봉인 기록에 · 'bvlain 0.25.1 내부 eV 척도' 명시 |
| Q3 P2 | 1등 (공동 포함) 에 Li₃P 말고 X 류 상 (H⁻ · 과산화물 · 다황화물 등) 이 있으면 상 이름 · 부피 몫을 결과표에 | 맞다 (φ_X 만 싣던 것을 상 단위로) | **반영** |
| Q4 P1 | LiCl · LiBr · LiI 암염 판을 '기록만' 에 두면 위험 — 호스트 주 산물 LiCl 이 MP 에서 wurtzite (PBE 인공물 · 실험 상은 암염) 라 C/N 판정이 갈리면 호스트 f 가 가짜 다형 몫만큼 흔들린다 → 갈리면 암염 판을 쓰거나 1등이 암염 판에서도 유지돼야 | **맞다** — 둘 중 **어느 길인지는 사용자**: 권고 = '1등은 hull 판 · 암염 판 둘 다에서' (X 류 두 판과 같은 꼴 · 부피 회계는 ⑥ 과 같은 hull 엔트리 그대로 둔다 — 암염 판을 주 판으로 바꾸면 ⑥ 과 다른 부피가 섞인다) | **사용자 결정** |
| Q5 P2 | G3 최소 간격 0.05 → 0.10 eV (한 걸음 s = 간격/4 가 G6 두 셀 허용 0.02 eV 보다 작다) | 맞다 — s 가 셀 잡음보다 작으면 'τ 강건' 표지가 잡음에 묻힌다 · 대가: G3 이 더 엄해져 'C 판정 없음' 으로 닫힐 가능성이 커진다 | **반영** (비준 때 같이 확인) |
| Q6 P2 | k = 200 으로 다시 돌린 뒤에도 k 번째 이웃 < 6 Å 이면 '실행 실패 (모름)' 한 줄 | 맞다 | **반영** |
| Q7 · Q8 | OK | 같다 | — |

## 엇갈림 · 결론

- 엇갈린 칸 없음 · 갈래를 고를 칸 하나 (Q4 할라이드 — 사용자).
- 판정: **GO (조건부) 받아들임** — P1 둘 · P2 넷을 카드 개정 1 (결과 전) 로 적고, 카드 §10 사용자 결정 · Q4 갈래와 함께 비준을 받는다. Codex 는 사용자가 토큰을 열면 같은 요청서로 (반박 두 곳 규칙 · 그 전까지 agy 판정은 ⚑보조).
