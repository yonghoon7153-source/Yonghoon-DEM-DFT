---
title: "Codex GE 회신 — DEM 요청문 03 θ V1 단독 GB 9차 재확인 (18b9808a2 · d6753bc96) — V1 단독 NO-GO (GB 14/14 통과 · Q2 무변경 3파일·133/355/142/158 통과 · relax_uma_d3 P0 2건)"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, codex, reply, letter]
letter: GE
track: wad
channel: codex
kind: reply
status: 수령 2026-12-14 (V1 단독 NO-GO · GB 14/14 & Q2 무변경 3파일 통과 · relax_uma_d3.py P0 2건 · 원문 보존 · ZIP 114/114 검증 & 반례 4/4 재현 일치)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GE_prompt_dem03_gb_theta_v1_r9_2026_12_14.md`
증거: `kb/reviews/codex_GE_evidence_2026_12_14/` (`SHA256SUMS` 28/28 OK · 원본 ZIP `codex_GE_evidence_2026_12_14.zip` sha256 `65deb4ed6af58fda…` · ZIP 114/114 OK · 4개 GE 반례 `18b9808a2` 재현 4/4 JSON 일치)
처분표: `kb/reviews/claude_GE_reconcile_dem03_gb_theta_v1_r9_2026_12_14.md`

---

**GE 판정 — V1 단독 NO-GO입니다.** GB 원시험 14건은 모두 기대대로였지만, 두 P0 모두 새 합성 사례에서 잘못된 모델 상태로 봉인과 판정을 통과했습니다.

### V1 범위 P0

1. **P0-1 · 실제로 읽은 가중치가 검증에서 빠집니다.** `tools/wad/relax_uma_d3.py:266–295,403–412,915–925,1368–1374`. `nested_model_mismatch`에서 로더는 `model['state_dict']`를 읽는데 검사기는 보조 EMA만 선택하고 `norm.running_mean`을 런타임 버퍼로 제외했습니다. `nested_dict_late`는 EMA를 선택하지 않아도 동일한 문제를 보입니다. 여기서는 `state_dict`를 선택했지만 `norm._extra_state` 사전 속 평가 배열을 건너뜁니다. 두 사례 모두 대조군과 파일·검증 지문이 같고 실제 평가 배열만 달라져 `V1_pass`가 `False → True`로 바뀌었습니다. 추가로 `peek_clone_mismatch`에서는 EMA 유무만 확인하고 사본에서 본체를 읽었는데 EMA가 선택됐습니다. **최소 수정**은 허용할 컨테이너와 순수 메타데이터 형식을 명시하고, 중첩 가중치를 검증할 수 없거나 실제 선택을 입증하지 못하면 거부하는 것입니다.

2. **P0-2 · 선언된 속성의 실패를 저장 사본이 가립니다.** `tools/wad/relax_uma_d3.py:249–263,584,597,1065`. `state_proxy_late`는 평가 전 정상이고 첫 호출부터 활성 파라미터가 달라집니다. 봉인 직전 `state_dict` 프로퍼티가 `AttributeError`를 내도 `getattr`이 `__getattr__`의 저장 사본을 받아 15회 모두 불일치한 결과가 승인됐습니다. 위임이 없는 `state_plain_late`는 봉인을 거부했습니다. **최소 수정**은 선언된 속성 조회에서 자동 위임을 차단하고 조회 오류를 그대로 거부하는 것입니다. 메모리에서만 조회 한 줄을 바꾼 대조시험에서 위임 사례 5건은 차단되고 정상 6슬롯 별칭은 유지됐습니다.

### Q1–Q3

- **Q1 · 두 P0 미해제.** 기존 GB 14건과 FY/FV 대조군은 기대대로입니다. 과거 `fv_live`·`fy_eval`의 비정상 종료는 기록 직후 발생했으며 거부 여부를 JSON으로 확인했습니다. 새 반례는 CPU 모의 로더로 재현했고 실제 ibb 모델이 이 형식을 쓰는지는 미확인입니다.
- **Q2 · 통과.** `gb_theta_uma.py`·실행기·실행기 시험은 GB와 바이트 동일합니다. 자체 시험은 `relax_uma_d3` 133/133, `gb_theta_uma` 355/355, `gb_csl_bicrystal` 142/142, 실행기 158/158입니다. 사전 검사 rc=0, 표적 변이 57/57 검출입니다.
- **Q3 · ibb GPU 1장 V1 단독 NO-GO.** 위 두 경로에서 불일치 시 봉인을 거부하고 기존 양성 대조군을 유지하면 재승인할 수 있습니다. `sweep`·5점 적합·`V3b`·감시기는 보류합니다.

검토 기준은 코드 `18b9808a2`, 요청서 `d6753bc96`이며 요청서 SHA-256과 지정 파일 8개를 대조했습니다. 저장소 수정·생산 계산·클러스터 제출은 없었습니다.
