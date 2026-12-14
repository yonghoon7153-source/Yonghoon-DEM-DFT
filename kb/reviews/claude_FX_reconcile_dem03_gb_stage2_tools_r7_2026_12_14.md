---
title: "FX 처분표 — DEM 요청문 03 2단계 Σ1 이완 FU 7차 재확인 (Codex FX · b20cbf1c7 / 8d29cfe45) 대조 및 처분 계획"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, reconcile, letter]
letter: FX
track: wad
channel: claude
kind: reconcile
status: agy 정리 2026-12-14 (⚑ Claude 본 브랜치 반입 시 재검 · ZIP 175/175 검증 & 반례 6/6 재현 일치 · Q2 통과 · P0 2 + P1 2 + P2 4 처분 대기)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FX_prompt_dem03_gb_stage2_tools_r7_2026_12_13.md`
회신 (Codex · 12-14 · `b20cbf1c7` / `8d29cfe45` · **010 공식 인계 NO-GO · 현 §19 111→110 NO-GO · Q2 통과 · `402147` 완주 유지**): `kb/reviews/codex_FX_reply_dem03_gb_stage2_tools_r7_2026_12_13.md`
증거: `kb/reviews/codex_FX_evidence_2026_12_14/` (`SHA256SUMS` 38/38 OK · 원본 ZIP sha256 `692625920342d845…` · `verify.py` 175/175 OK)

> **⚑ agy 정리 — 본 브랜치 반입 시 재검.** (⛔ 본 문서에 `W` 수치 미기재)
> - 기존 FU 반례 전원 차단 · 실패 단계 `.postcheck` 해제 · Q2 완전 통과(`534/534` · `188/188` · `194/194` · 변이 `88/88` RED · 1단계 3/3 · R0 4/4 · `fm_joint` PASS) · `402147` 완주 유지.
> - 최소 재승인 조건이 명확히 분리됨: ① `010` 직접 판독 = `P0-1`, ② `111`·`110` 최초 제출 = `P1-1` + §19 핀 동기화, ③ 실패 후 재시도 승계 = `P0-2` + `P1-2` (P2 4건도 함께 정리 권고).

## 1. FX 지적 대조 및 처분표

| 항목 | 심각도 | 적용 시점 | 처분 (최소 수정) |
|---|---|---|---|
| **① `End final coordinates` 뒤 힘 블록 우선 채택 (`fb_after_fin[-1]`) → R2 역전** (`gb_rigid_separation.py:2505–2517,3955–3960`) | **P0-1** | **010 직접 판독 전** | 고정셀 `relax` 는 마지막 SCF 내부의 완전한 힘 블록 1개만 허용하고 최종 좌표 뒤 힘 블록 거부 (4 SCF · 2 BFGS steps 양성 대조 유지) |
| **② 실패 부모 첫 SCF+첫 이동 삭제 시 둘째 SCF를 첫 힘으로 오채택** (`gb_rigid_separation.py:1715–1723,2341–2342,2466–2501,3921–3933`) | **P0-2** | 재시도 승계 전 | 실패 부모에서도 관측된 `number of scf cycles` 카운터가 1부터 연속인지 발급·판독 양쪽에서 검증 |
| **③ 실행기·감시기 03 단계 무효 출력 승인 (후행 에너지/총계 누락·0/중복 수렴/카운터 불일치)** (`run_gb_relax_ibb.sbatch:222–224,283–294`, `watch_qe_chain_ibb.sh:29–31,90–101`) | **P1-1** | **111·110 제출 전** | 두 셸의 고정셀 `relax` 주기 완결·BFGS 총계·후행 기록·카운터 검사를 Python R1 과 일치시키고 양면(111/110) 03 거부·04 미호출 시험 + §19 실행기 SHA 3곳 동기화 |
| **④ 첫 단계(`01`) 실패(선행 성공 0건) 시 부모 `STOPPED.txt` 모순·성공 영수증 공존 미검사** (`gb_rigid_separation.py:1717–1723,2931–2964,3787–3935`) | **P1-2** | 재시도 승계 전 | 선행 성공 건수와 무관하게 실패 태그와 일치하는 `STOP` 1줄 및 해당 단계 성공 영수증 부재를 발급·판독 양쪽에서 강제 |
| **⑤ P2 4건** (CLI 입력/증명/출력 충돌 보호 · 재봉인 자식 좌표와 부모 `verified_carry` 재대조 · 재개 거부 시 기존 `done.txt` 보존 · 1 SCF+`BFGS Geometry Optimization` 제목 단독 오거부 분리) + **P3 문구 정정** (19음성 중 15건 R1·셸 동시 거부, 4건 후단 거부) | **P2 / P3** | 동시 정비 | P0·P1 수정 시 함께 정리하고 8차 프롬프트에 P3 정정 반영 |

## 2. 다음 순서
- 사용자 진행 승인 시 P0 2 + P1 2 + P2 4 일괄 수정 및 §19 핀 동기화 후 8차 재확인.
