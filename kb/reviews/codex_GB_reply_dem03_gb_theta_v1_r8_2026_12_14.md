---
title: "Codex GB 회신 — DEM 요청문 03 θ V1 단독 FY 8차 재확인 (9b17c9c30 · 169a0a2b6) — V1 단독 NO-GO (FY P1·P2 전부 해제 · 러너 Q2 OK · relax_uma_d3.py P0 2건만)"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, codex, reply, letter]
letter: GB
track: wad
channel: codex
kind: reply
status: 수령 2026-12-14 (V1 단독 NO-GO · FY P1 3건+P2 전부 해제 · 러너 Q2 OK · relax_uma_d3.py P0 2건만 남음 · 원문 보존 · ZIP 105/105 검증 & gb_extra 재현 일치)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GB_prompt_dem03_gb_theta_v1_r8_2026_12_14.md`
증거: `kb/reviews/codex_GB_evidence_2026_12_14/` (`SHA256SUMS` 22/22 OK · 원본 ZIP `codex_GB_evidence_2026_12_14.zip` sha256 `46c7b6f04b0c91d6…` · `verify.py` 105/105 OK · 변이 57/57 · `gb_extra` `9b17c9c30` 재현 일치)
처분표: `kb/reviews/claude_GB_reconcile_dem03_gb_theta_v1_r8_2026_12_14.md`

---

**GB 판정 — θ V1 단독(ibb GPU 1장, v1-run + v1-judge) NO-GO**

## P0–P3

두 원인 모두 합성 대조에서 V1 판정을 뒤집었습니다. 같은 체크포인트 파일과 참조를 유지한 채 실제 평가기가 읽는 두 번째 배열만 바꾸면 대조군의 V1_pass=False가 True로 바뀌었습니다. 실행 전·봉인 전 확인은 모두 참이었고 15회 평가 뒤 봉인과 판독이 성공했습니다. 실제 ibb의 모델이 이 구성을 쓰는지는 확인하지 않았습니다.

### P0-1 · 읽은 전체 가중치가 검사에서 빠지고 EMA가 대신 선택됩니다

`tools/wad/relax_uma_d3.py:232–248,319–328,698–705,1112–1123`

`gb_extra.py`의 `dual_mismatch`는 전체 state_dict와 파라미터만 든 EMA를 제공하면 기대대로 평가 전에 거부됩니다. 전체 state_dict 루트에 비텐서 `_extra_state`를 하나 넣은 `rich_mismatch`는 통과합니다. 모의 로더는 여전히 전체 state_dict를 직접 읽습니다. 검사기는 전체 사전을 해석하지 못해 후보에서 제거하고, 후보가 하나만 남아 실제 키 접근을 추적하지 않습니다. 이때 원본에 있는 `norm.running_mean`을 런타임 버퍼로 제외해 잘못된 값을 놓칩니다. `rich_none`과 `rich_mismatch`는 검사한 지문이 같고 평가에 사용한 배열의 지문은 다릅니다.

**최소 수정**은 사전 해석에 앞서 원래 키와 실제 조회 경로를 기록하고, 선택된 전체 사전을 검증할 수 없을 때 봉인을 거부하는 것입니다. 루트 추가 상태를 지원하면 허용 형식을 명시하고 전체 가중치와 버퍼의 누락을 검사하세요. EMA만 남겨 비교하면 이 사례가 다시 통과합니다.

### P0-2 · predict_unit.model이 계산해도 predictor의 사본으로 인증할 수 있습니다

`tools/wad/relax_uma_d3.py:411–425,447–474,833–844`

`unit_mismatch`와 `alias_mismatch`는 실제 모델 하나만 있거나 두 경로가 같은 객체를 가리켜 불일치를 차단합니다. `legacy_mismatch`는 predictor에 저장 사전, predict_unit에 실제 모델을 둡니다. `split_mismatch`는 두 경로에 서로 다른 모델을 둡니다. 평가기는 predict_unit.model을 사용하지만 검사기는 predictor가 존재하는 순간 predict_unit을 살피지 않습니다. `prop_mismatch`에서는 model 속성 조회가 AttributeError를 낼 때도 저장 사전으로 내려갑니다. 세 경우 모두 판정이 뒤집혔습니다.

**최소 수정**은 predictor와 predict_unit 양쪽 및 calc.model을 모두 확인하고 동일 객체인 경우만 합치는 것입니다. 명시된 모델이 여러 개면 평가 경로를 단일하게 증명하거나 거부하세요. 속성 부재와 선언된 속성의 조회 실패를 구별하고 후자에서는 저장 사전으로 대체하지 마세요. 같은 확인을 평가 전과 봉인 전에 적용하세요.

**추가 P1·P2 없음. P3는 시험 문구 정리입니다.** 원본 `fy_eval.py`의 최종 단언은 봉인이 거부된 `intermittent_control`에 없는 `passed`를 읽어 KeyError로 끝납니다. 원본 `fv_live.py:132`는 수정 전 오승인을 기대해 AssertionError로 끝납니다. 두 시험 모두 직전에 쓴 JSON을 직접 대조했습니다. 두 종료를 성공 종료로 집계하지 않았습니다. 거부 사례는 rc·호출 수·봉인 부재로 단언하면 됩니다.

## Q1–Q3

**Q1 · FY 기존 반례는 차단됐습니다. 두 P0의 전면 해제는 보류합니다.** 원본 `fy_live`의 정상 3건과 `full_pair_control`은 15회 평가·봉인을 유지했습니다. `tmp_exact_sealed`도 정상입니다. 기존 잘못된 가중치와 조회 불가 사례는 평가 전 또는 봉인 전에 멈췄습니다. 경로와 옆 파일 보호, 동일 바이트 해시·판독, 진행 파일 6종, 이름 정규화 충돌 차단도 확인했습니다. FY의 P1 3건과 P2는 해제합니다. 중복 입력 옵션에 독립된 출력 경로가 있으면 기존 출력을 지우고 입력을 보존한다는 정정도 맞습니다.

**Q2 · OK.** 실행기 `73ab9b9d…` 및 시험 파일 `cca2e66b…`은 FV·FY와 바이트가 일치합니다. 기존 러너 시험 158/158, FV 셸 대조 35건, V1 사전 검사 종료 0을 확인했습니다. Python 자체 시험은 112/112·355/355·142/142, 변이 문법 190건, 선택 변이 57건 검출·예외 0건입니다.

**Q3 · V1 단독 NO-GO.** 위 두 원인을 닫고 `rich_mismatch`, `legacy_mismatch`, `split_mismatch`, `prop_mismatch`에서 잘못된 봉인이 생기지 않으며 기존 정상 대조를 유지하는 것이 최소 조건입니다. 러너 재설계는 요구하지 않습니다. sweep·5점 적합·V3b·감시기는 계속 별도입니다.

기준은 `agy/evac-2026-12-09`의 요청서 `169a0a2b6`, 코드 `9b17c9c30`입니다. 요청서 SHA-256 `419c44f4b2add6602c5417a601d27335b45c8960108b636c1a0ffdd10ce48c2f`와 지정 지문 8개를 확인했습니다. CPU 합성 시험만 수행했습니다. 저장소 변경, ibb 제출, 생산 UMA·DFT 실행은 0건입니다. 사례별 관측은 ZIP의 `results/gb_extra.json`에 있습니다.
