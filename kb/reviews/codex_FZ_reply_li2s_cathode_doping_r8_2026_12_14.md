---
title: "Codex FZ 회신 — Li₂S 양극 도핑 FW 8차 재확인 (9b17c9c30 · 169a0a2b6) — 30칸 초안 GO · 공식 봉인/0단계 NO-GO (P0 2 · P1 1 · P2 2)"
date: 2026-12-14
updated: 2026-12-14
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, codex, reply, letter]
letter: FZ
track: li2s-cathode-doping
channel: codex
kind: reply
status: 수령 2026-12-14 (30칸 초안 GO · 공식 봉인/0단계 NO-GO · FW 6묶음 전부 차단 · P0 2 · P1 1 · 원문 보존 · ZIP 83/83 검증 & 반례 4/4 재현 일치)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FZ_prompt_li2s_cathode_doping_r8_2026_12_14.md`
증거: `kb/reviews/codex_FZ_evidence_2026_12_14/` (`SHA256SUMS` 33/33 OK · 원본 ZIP `codex_FZ_evidence_2026_12_14.zip` sha256 `8d5f11e6c2aa1a76…` · `verify.py` 83/83 OK · 변이 152/152 · 4개 FZ 반례 스크립트 `9b17c9c30` 재현 일치)
처분표: `kb/reviews/claude_FZ_reconcile_li2s_cathode_doping_r8_2026_12_14.md`

---

**FZ 판정 — 30칸 초안 채움 GO · 공식 봉인 NO-GO · 0단계 생산 진입 NO-GO**

FW 원본 반례는 모두 막혔습니다. 추가 시험에서 원자 수지가 맞지 않는 후보상 목록이 공식 봉인 검사를 통과했습니다. 순방향 셀과 홉 요약값 문제는 각각 실제 `readout` 경로에서 G1 통과까지 재현했습니다. 아래 수치는 합성 시험 입력입니다.

## P0 · 승인 차단

별도 경로가 없는 줄 번호는 `9b17c9c30:tools/doping/li2s_screen.py` 기준입니다.

1. **봉인 시 소수식이 다른 조성으로 읽힙니다.** `752–762,815–856,894–900`과 `tools/cascade/dissolution_energy.py:76–80`. 황 단체상 없이 황 공급원이 Li₂S와 `Li1.9S`뿐이면 Li₅₀ZrS₂₇에 필요한 Li는 최소 27 × 1.9 = 51.3입니다. 입력 검사는 소수를 허용하지만 계수 파서는 `Li1.9S`를 `LiS`로 읽습니다. 모의 원자료로 `mp-fill`, 공식 검사, 공식 봉인, `verify_official_seal`까지 통과했고 같은 조성비의 `Li19S10`은 거부됐습니다. **최소 수정**은 고정된 공용 파서를 유지하고, 봉인 쪽에서 그 파서가 온전히 해석할 수 있는 양의 정수식만 받는 것입니다. 황 단체상 없이도 수지가 맞는 `LiS` 대조는 계속 통과해야 합니다. 근거는 `reference/fz_mp.json`의 `fractional`, `equiv_integer`, `valid_no_S`입니다.
2. **순방향 도핑 셀이 봉인한 UMA 기준과 달라도 통과합니다.** `3293–3304,3489–3511,7649–7652`와 `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json:101`. 순방향 `CuI_cstar` 또는 `Zr4b_second` 한 건만 격자와 좌표를 1% 늘리고 연결 해시를 맞추면 G0가 통과합니다. `cell_A`만 바꿔 `a_conv_A`와 모순되게 해도 통과합니다. 별도 정상 대조에서 순방향 11건만 5% 늘려도 G0 통과와 G1 `pass`가 유지됩니다. **최소 수정**은 `readout`에서 봉인된 `host.uma`도 전달하고 순방향의 격자 선언과 실제 셀을 UMA 기준에 각각 대조하는 것입니다. 역방향과 E4에는 기존 DFT 기준을 유지하세요. 근거는 `reference/fz_physical.json`과 `reference/fz_cli.json`입니다.

## P1 · 0단계 판정

**선택된 홉의 원값이 같아도 요약값 반올림으로 G0⑥이 뒤집힙니다.** `3865–3882`. 선택행 UMA를 `0.4999999996`, DFT를 `0.6` eV로 두었습니다. 상단 UMA에 원값을 넣으면 G0 실패와 G1 `not_evaluated`, 상단만 `0.5`로 반올림하면 G0 통과와 G1 `pass`입니다. 10⁻⁹ 일치 허용폭 안에서 판정 경계를 넘습니다. **최소 수정**은 선택행이 있을 때 그 값으로 직접 십진 비교하고 요약값과 판정이 갈리면 보류하는 것입니다. 경계 자체의 ≤ 조건은 유지하세요. `reference/fz_cli.json`은 단일 홉, `reference/fz_orbit.json`은 다중 홉 대조입니다.

## P2 · 별도 보완

- `929–933`과 `tools/cascade/dissolution_energy.py:106`. `docs.theoretical=false`, `selected.theoretical=0`도 공식 모의 봉인을 통과합니다. 관측 최저상 선택은 `is False`를 사용해 두 표현에서 다릅니다. 중복 필드의 타입과 값을 함께 확인하세요. 현재 정본에서 선택한 ID가 바뀌었다는 증거는 없습니다. `fz_mp.json → selected_observed_zero`.
- `3104–3117,3126–3128,3151–3159`. CuI의 대칭 동등한 `28→6`과 `28→7`은 평면 필드에서 통과하고 `hop_id` 객체 안에 넣으면 거부됩니다. 내부 표기도 펼쳐 초기 구조의 같은 대칭군으로 정규화한 뒤 비교하세요. Zr 두 자리에서도 재현했습니다. `fz_orbit.json → equivalent_notations_*`.

## P3 · 실패 처리

`7595–7600`에서 `mp-fill`은 검증 실패를 반환하기 전에 파일을 씁니다. 중복 화학식이 충돌하는 `selected_conflict`에서는 채움이 코드 2로 끝난 뒤 변경된 MP 원본 해시가 장부에 남고 원본을 넘기지 않은 기본 검사·봉인은 성공합니다. 원본을 대조하는 공식 모드는 거부합니다. 검사가 끝난 뒤에만 저장하고 실패 시 기존 바이트를 유지하세요.

## Q1–Q3

**Q1.** FW의 공통 부분계·정수식 수지, 독립 DFT 셀, 십진 경계와 G0③ 연계, 846개 궤도 제한, 홉·끝점·동률 검사, 중복 화학식의 기존 반례가 모두 기대대로 처리됐습니다. 특히 잘못된 역방향 셀은 G0에서 멈췄고, 이전 G0가 그 셀을 받아들였다고 가정해도 G1 단독 검사가 `incomplete`로 막았습니다. 위 추가 사례 때문에 여섯 항목의 전면 해제는 보류합니다.

요청서 `169a0a2b6`과 코드 기준 `9b17c9c30`을 구분해 검증했습니다. 요청서 및 대상 파일 8종 SHA-256이 일치했고 `extract_gap.py 30d0933b…`와 `dissolution_energy.py 59d0cad6…`는 이전 판과 바이트가 같습니다. 도구 6종 자체 시험과 FE 12/12, FK 17/17을 확인했습니다. 변이 152건 모두 예상 실패로 검출됐고 예외 및 미검출은 0건입니다. ZIP의 별도 사본에서 빠른 검증을 재실행해 참조 JSON 23개와 대조했습니다.

**Q2.** 미봉인 초안 작성은 진행하셔도 됩니다. 현재 코드의 공식 봉인은 P0-1 해제까지 보류합니다. 0단계 생산 진입 전에는 P0-2와 P1도 닫아야 합니다. 순위 전용 세 건은 기존대로 순위 직전까지 유보합니다.

**Q3.** 위 P0 두 건과 P1 한 건의 반례를 막고 각각의 정상 대조를 유지하는 것이 최소 해제조건입니다. P2·P3는 독립적인 발사 차단 사유로 세지 않았습니다.

검사는 저장소 밖 사본에서 수행했습니다. 공식 모드는 로컬 MP 응답과 모의 PP를 썼으며, 실제 원자료의 이상 여부는 판단하지 않았습니다. 생산 UMA·DFT·MP 실행과 저장소 변경은 없습니다. 재현 절차와 과거 시험 두 건의 예상 종료 사유는 ZIP의 `README.md`에 적었습니다.
