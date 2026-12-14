---
title: "Codex GH 회신 — DEM 요청문 03 θ V1 단독 GE 10차 재확인 (6463ae555 · dcc92997d) — V1 단독 NO-GO (GE P0-2 해제 · GE 71건/GB 14건/Q2 통과 · relax_uma_d3 P0-1 1건 + 비차단 P2 1건)"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, codex, reply, letter]
letter: GH
track: wad
channel: codex
kind: reply
status: 수령 2026-12-14 (V1 단독 NO-GO · GE P0-2 해제 & GE 71건/GB 14건/Q2 통과 · relax_uma_d3 P0-1 1건만 + 대조시험 검증 완료 · ZIP 126/126 & 반례 5/5 JSON 일치)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GH_prompt_dem03_gb_theta_v1_r10_2026_12_14.md`
증거: `kb/reviews/codex_GH_evidence_2026_12_14/` (`SHA256SUMS` 33/33 OK · 원본 ZIP `codex_GH_evidence_2026_12_14.zip` sha256 `ee38e45af482e37e…` · ZIP 126/126 OK · 5개 GH 반례 `6463ae555` 재현 5/5 JSON 일치)
처분표: `kb/reviews/claude_GH_reconcile_dem03_gb_theta_v1_r10_2026_12_14.md`

---

**GH 판정 — ibb GPU 1장 V1 단독 NO-GO입니다. GE P0-2는 해제됐고, P0-1에서 실제 평가 배열이 검증 대상에서 빠져 모의 판정이 뒤집혔습니다.**

## V1 범위 P0–P3

**P0-1 · 허용 목록 밖의 가중치와 메타데이터에서 변환된 배열이 런타임 버퍼로 제외됩니다.** `tools/wad/relax_uma_d3.py` 기준입니다.

- **590–632, 1048–1058, 1510–1525행** — `gh_read.json`의 `alt_none`과 `alt_mismatch`입니다. 로더는 `ema_state_dict`의 존재만 확인하고 허용 목록 밖의 `weights`에서 본체를 읽습니다. 검사기는 EMA를 출처로 채택하고 `norm.running_mean`을 제외합니다. EMA 조회를 없앤 `alt_nopeek_mismatch`는 차단됩니다. EMA 내부 키까지 읽는 `alt_inner_mismatch`도 오승인되므로 최상위 형식 검사도 필요합니다.
- **241–274, 418–464, 590–616, 872–880, 1247–1255행** — `gh_meta.json`의 `outer_extra_late`는 `state_dict` 옆의 `_extra_state` 안에 든 배열을 놓칩니다. `gh_target.json`의 `pure_late`는 허용된 단일 `state_dict` 안에서도 재현됩니다. 체크포인트의 순수 목록 `norm._extra_state`가 활성 모델에서 같은 이름의 배열로 바뀌면 `extra_live_buffer_keys`로 빠집니다. 첫 평가에서 배열을 바꿔도 봉인됩니다.

각 정상·변형 쌍에서 파일 지문과 검증된 가중치 지문은 같았습니다. 평가 전과 봉인 전 검사는 모두 참이고 15회 평가에 사용한 배열의 지문은 달랐습니다. 합성 `V1_pass`가 `False → True`로 뒤집혔습니다. 실제 ibb의 모델이 해당 구조를 사용하는지는 확인하지 않았습니다.

**P2 · 루트 배열 지원 범위** — 619–626행에서 평탄한 루트는 `torch.Tensor`를 요구합니다. 모의 `root_none`은 평가 전에 거부됐고 같은 ndarray를 `state_dict`에 넣은 `direct_none`은 통과했습니다. 원시 루트의 ndarray 지원 여부를 계약과 일치시키세요. 차단 사유는 P0-1입니다.

## Q1–Q3

**Q1.** GE 원시험 26+27+18건과 GB 14건은 기대대로였습니다. 선언된 속성의 위임 차단은 새 모의 14건에서도 유지됐습니다. P0-2는 해제, P0-1은 미해제입니다. FY/FV 대조 결과도 유지됐습니다. 보존 스크립트 `fv_live`와 `fy_eval`은 JSON 기록 후 과거 기대값에서 각각 AssertionError와 KeyError로 종료해 JSON으로 차단 동작을 따로 확인했습니다.

**Q2.** 요청문 지문과 지정 파일 8개를 대조했습니다. `gb_theta_uma.py`, 실행기 및 실행기 시험은 GB·GE와 바이트 동일합니다. 자체 시험은 `relax_uma_d3` 156/156, `gb_theta_uma` 355/355, `gb_csl_bicrystal` 142/142, 실행기 158/158입니다. 사전 검사 rc=0, 변이 57/57 검출입니다.

**Q3.** V1 단독 재승인에는 최상위 필드와 중첩 메타데이터 속성까지 허용 형식을 검사하고, 실제 내부 가중치 판독이 없는 최상위 조회만으로 출처를 정하지 않으며, 활성 `_extra_state` 배열을 런타임 버퍼 예외에서 제외해야 합니다. 형식 변환을 지원한다면 그 일치를 별도로 검증하세요. 임시 사본의 진단용 검사로 합성 오승인 21건이 모두 평가 전에 거부됐고 GE·GB·FY 대조 96건의 결과가 유지됐습니다. 21건은 같은 결함의 여러 변형입니다. `sweep`·5점 적합·`V3b`·감시기는 별도 보류입니다.

검토 기준은 코드 `6463ae555`, 문서 `dcc92997d`입니다. 공식 저장소를 변경하지 않았고 생산 UMA·DFT 실행과 ibb 제출은 없었습니다.
