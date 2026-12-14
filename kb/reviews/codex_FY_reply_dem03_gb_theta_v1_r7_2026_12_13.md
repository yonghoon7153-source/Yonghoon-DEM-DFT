---
title: "Codex FY 회신 — DEM 요청문 03 θ V1 단독 FV 7차 재확인 (b20cbf1c7 · 8d29cfe45) — V1 단독 NO-GO (러너 보존 Q2 통과 · 재승인 필수조건 P0 2건만)"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, codex, reply, letter]
letter: FY
track: wad
channel: codex
kind: reply
status: 수령 2026-12-14 (V1 단독 NO-GO · 러너 보존 Q2 통과 · 재승인 필수조건 relax_uma_d3.py P0 2건만 · 원문 보존 · ZIP 98/98 검증 & 반례 4스크립트 재현 일치)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FY_prompt_dem03_gb_theta_v1_r7_2026_12_13.md`
증거: `kb/reviews/codex_FY_evidence_2026_12_14/` (`SHA256SUMS` 22/22 OK · 원본 ZIP `codex_FY_evidence_2026_12_13.zip` sha256 `640b65ff5e300f5e…` · `verify.py` 98/98 OK · 변이 41+8 · 4개 FY 반례 스크립트 `b20cbf1c7` 재현 일치)
처분표: `kb/reviews/claude_FY_reconcile_dem03_gb_theta_v1_r7_2026_12_14.md`

---

**FY 판정 — V1 단독(ibb GPU 1장, v1-run → v1-judge) NO-GO입니다. 정상 모델이 탈락한 동일 합성 시험에서 불일치 모델이 봉인과 판정을 모두 통과한 경로가 두 가지입니다.**

2026-12-14 KST · agy/evac-2026-12-09 · 요청서 8d29cfe45 · 코드 b20cbf1c7 · FV 수정 a85874935. Python 두 파일의 V1 경로만 심사했습니다. 아래 사례는 계산기가 실제로 사용한 배열과 판정 결과를 함께 기록한 CPU 모의 시험입니다. 실물 ibb 모델이 이 형태인지는 확인하지 않았습니다.

## P0 · 발사 전 해제할 두 경로

**1. 전체 대조 실패 뒤 더 작은 EMA 사전으로 바꾸면 체크포인트에 있는 버퍼가 빠집니다.** `tools/wad/relax_uma_d3.py:251–266,419–425,524–558,641–650`.

- `fy_live.json`의 `dual_bare_control`과 `dual_bare_stale`은 입력·참조·체크포인트 바이트가 같습니다. 전체 state_dict에는 파라미터와 norm.running_mean이 있고 EMA에는 파라미터만 있습니다. 로더는 두 경우 모두 전체 state_dict로 모델을 만듭니다.
- 원래 버퍼에서는 두 키를 대조하고 V1은 탈락합니다. 활성 버퍼만 바꾸면 전체 대조 실패 뒤 한 키짜리 EMA를 선택해 norm.running_mean을 extra_live_buffer_keys로 제외합니다. 15회 평가에 불일치 버퍼를 사용하고도 평가 전·봉인 직전 증명이 모두 참이며 V1_pass가 참입니다. 별도 런타임 버퍼 없이도 재현됩니다. 두 사전이 모두 버퍼를 가진 대조는 0회에서 거부됐습니다.
- **최소 수정**은 로더가 실제로 적용한 가중치 출처를 대조 전에 고정하는 것입니다. 출처가 모호하면 보류하고, 다른 체크포인트 사전에 있는 키가 live-only 예외로 빠지지 않게 하세요. 실제 런타임 전용 버퍼의 정상 대조는 살려야 합니다.

**2. 활성 모델 조회 실패를 저장 사본으로 대체합니다.** `tools/wad/relax_uma_d3.py:328–373,619–656`, `tools/wad/gb_theta_uma.py:504–508,691–698`.

- `fy_eval.json`에서 평가 전에는 실제 모델 상태를 정상 조회합니다. 평가 중 파라미터가 바뀌고 봉인 직전 모델 조회가 실패할 때, 대체 사본 없는 `intermittent_no_backup`은 15회 후 봉인을 거부합니다. predictor에 초기 사본을 반환하는 같은 이름의 메서드가 있으면 `intermittent_saved_callable`은 같은 변경을 놓치고 승인합니다. 두 경로가 모두 module.state_dict로 기록돼 구분할 수 없습니다.
- `fy_live.json`의 `unavailable_stale`은 첫 검증부터 모델 조회가 실패해도 저장 속성으로 승인되는 경우입니다.
- **최소 수정**은 활성 모델의 소유 객체와 조회 경로를 고정하고 양 시점에 같은 대상을 검사하는 것입니다. 해당 모델이 존재하는데 읽지 못하면 즉시 거부하세요. 평가 전 실패는 호출 0회, 봉인 직전 실패는 봉인 0건이 기대 결과입니다.

## P1 · 운영 조건으로 분리할 수 있는 위험

- `gb_theta_uma.py:735–743,765–779,965–974` — 디렉터리 링크와 ..가 섞이면 다른 두 옆 파일을 같은 경로로 간주합니다. 실제 옆 파일의 해시가 틀린 경우 직접 경로는 rc 2, 같은 봉인의 별칭 경로는 새 통과 판정입니다. 다른 시험에서는 중간 링크의 옆 파일을 출력으로 덮었습니다. 존재하는 후보를 모두 검사하거나 samefile로만 중복을 제거하세요. `fy_paths.json`.
- `gb_theta_uma.py:962–974,1101` — 해시 확인 뒤 JSON을 열기 전에 파일 교체를 모의했습니다. 단독으로 거부되는 A의 해시로 정상 B를 판독하고 A의 해시를 적은 통과표가 나왔습니다. 동일한 바이트를 한 번 읽어 해시와 JSON 검증에 쓰세요. 동시 교체가 필요한 사례입니다. `fy_judge.json`.
- `gb_theta_uma.py:369–375,679–687`, `relax_uma_d3.py:1253–1259` — 직접 CLI의 기존 출력 폴더에서 진행 기록용 고정 임시 파일이 입력을 가리키면 심볼릭·하드링크 네 경우 모두 입력을 바꾸고 봉인했습니다. 변경된 입력을 직접 대조하면 거부됐습니다. 두 진행 기록에도 고유 임시 파일을 사용하세요. `fy_paths.json`.

V1 실행 시 링크·.. 없는 직접 경로, 새 빈 전용 출력 폴더, 판독 종료까지 봉인·참조 불변 및 동시 복원 금지를 지키면 위 P1의 재현 조건을 배제할 수 있습니다.

## P2 · P3

- **P2** `relax_uma_d3.py:230–245,559–575` — layer.weight와 module.layer.weight의 값이 같으면 원래 두 키가 하나로 합쳐져 single_param으로 승인됩니다. 서로 다른 값은 거부됐습니다. 정규화 키 충돌을 거부하거나 원키 수를 별도로 확인하세요. 이 사례로 잘못된 수치 승인을 입증하지는 않았습니다.
- **P3** `gb_theta_uma.py:912–939` — 중복 --sealed 또는 --sha256은 rc 2로 거부하고 입력을 보존하되, 별도로 명시된 단일 --json의 이전 판정은 지웁니다. 요청서의 중복 시 일괄 무삭제 설명을 좁히면 됩니다.

## Q1–Q3

| 질문 | 확인 결과 |
|---|---|
| Q1 | **부분 해제**입니다. 기존 양성 all_parameters_control·buffer_control은 각각 15회·두 키 확인·봉인 성공·의도된 판정 탈락입니다. tmp_exact_sealed도 원본 보존·판정 통과입니다. 별칭·불일치·버퍼 오류 3건은 0회, 지연 변경은 15회 뒤 봉인 거부입니다. fv_live 원문은 JSON 기록 후 구버전 결함을 요구하는 132행에서 예상대로 rc 1입니다. 경로 43건 원본 손상 0, 소비자 정상 1·거부 30, judge 12, FP 10, FM 13 및 행 15·입력 17 변조, 추가 증명 오류 20건도 확인했습니다. FV P0-1은 미해제, P1-1은 특수 경로 잔여, P1-2의 축약·중복 거부와 P2의 기존 변환 규칙 검사는 통과했습니다. |
| Q2 | **통과**입니다. 러너 73ab9b9d…와 시험 cca2e66b…는 FV와 바이트 동일하고 셸 시험 158/158입니다. Python 자체시험 93/93·344/344, 구조 도구 142/142, 변이 구문 182/182, 선별 41개와 신규 8개 모두 예외 없이 검출했습니다. |
| Q3 | **V1 단독 NO-GO**입니다. 위 P0 두 경로의 차단과 기존 양성 유지를 재현하고 P1 운영 조건을 적용하면 재승인 대상으로 충분합니다. 러너 재심과 sweep·5점 적합·V3b·감시기 심사는 제외합니다. |

저장소 변경, ibb 제출, 생산 UMA·DFT 실행은 없었습니다. 증거 ZIP의 results 폴더에 결과를 넣었습니다.
