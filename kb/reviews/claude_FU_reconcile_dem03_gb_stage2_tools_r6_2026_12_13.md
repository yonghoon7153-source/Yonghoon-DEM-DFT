---
title: "FU 처분표 — DEM 요청문 03 2단계 Σ1 이완 FR 6차 재확인 (Codex FU · 7b6e3f5f8 / cb9ee792e) 대조 및 처분 계획"
date: 2026-12-13
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, reconcile, letter]
letter: FU
track: wad
channel: claude
kind: reconcile
status: agy 정리 2026-12-13 (⚑ 일요일 Claude 재검 · R6 수정 완료 b20cbf1c7 · 534/534 · 실행기 188/188 · 감시기 194/194 · 변이 88/88 RED · §19 핀 6705e242… · 7차 FX 프롬프트 발송 준비 끝)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FU_prompt_dem03_gb_stage2_tools_r6_2026_12_13.md`
회신 (Codex · 12-13 · `7b6e3f5f8` / `cb9ee792e` · **`111`→`110` 순차 제출 조건부 GO(코드 수정 0건) · `010` 공식 인계 NO-GO · Q2 GO**): `kb/reviews/codex_FU_reply_dem03_gb_stage2_tools_r6_2026_12_13.md`
증거: `kb/reviews/codex_FU_evidence_2026_12_13/` (`SHA256SUMS` 31/31 OK · 원본 ZIP sha256 `a2cff13b56a487ce…` · `verify.py` 157/157 OK)

> **⚑ agy 정리 — 일요일 Claude 재검.** (⛔ 본 문서에 `W` 수치 미기재)
> - **마일스톤 확정:** **`111` (3 GPU) → `110` (4 GPU) 순차 제출은 추가 코드 수정 없이 조건부 GO!** (운영 조건: 전용 작업 폴더 사용 · 실행 중 동기화/복원/동시 재개 금지 · 앞 잡 완료·회수·1저자 확인 후 1건씩 제출 · 현 `010` `402147` 중단 근거 없음.)
> - 기존 FR 7건 반례 전원 차단 · Stage-1 3/3 · R0 4/4 · §19 핀 3/3 · 변이 66/66 · `fm_joint` PASS 확인.

## 1. FU 지적 대조 및 처분표 (`010` 공식 판독 전 항목)

| 항목 | 심각도 | 적용 시점 | 처분 (최소 수정) |
|---|---|---|---|
| **① 첫 SCF 에너지 한 줄 삭제 시 두 번째 SCF 힘 채택 → G1 우회** (`gb_rigid_separation.py:2138–2218,2480–2484,3502–3504,3604–3607`) | **P0** | **010 공식 판독 전** | 첫 이온 이동 전 SCF 구간에서 에너지·수렴·힘을 단일 세그먼트로 묶어 확인하고 BFGS 보고 SCF 횟수와 실제 기록 개수 일치 필수화 |
| **② 재시도 부모 첫 에너지 손상 / `first_scf_from` 누락 시 G1 우회** (`gb_rigid_separation.py`) | **P1** | 재시도 승계 전 | 재시도 manifest 에 `first_scf_from` 필수 및 부모 첫 SCF 구간 무결성 검증 |
| **③ 부모 `STOPPED.txt` 둘째 줄 실패 미판독** (`gb_rigid_separation.py`) | **P1** | 재시도 승계 전 | `STOPPED.txt` 전 줄 검사해 승계 단계 실패 포함 시 거부 |
| **④ 실행기 `rc=7` 실패 종료 시 PP 후검사 생략** (`run_gb_relax_ibb.sbatch:398–420`) | **P1** | 후속 정비 | `pw.x` 비정상 종료(`rc != 0`) 경로에서도 `pp_files_ok` 후검사 및 `.tainted` 기록 수행 |
| **⑤ P2 4건** (에너지 행 0건 성공 표시 · R4 부모 SHA 누락 · 잘못된 CLI 조합 옛 CSV/JSON 잔존 · 실패/오염 R0 사본 `r0-fill` 수락) | **P2** | 후속 정비 | `010` 판독기 수정 시 함께 정리 |

## 2. 다음 순서
- **`111`→`110` 순차 제출:** `010` (`402147`) 완료·회수 후 추가 코드 수정 없이 즉시 투입 가능.
- ✅ **R6 수정 완료 (9a89eab22 · 통합 코드 기준 `b20cbf1c7`)**: 위 P0 1 + P1 3 + P2 4 전건 반영 및 §19 핀 `6705e242db0e…` 동기화 (`534/534` · 실행기 `188/188` · 감시기 `194/194` · 변이 `88/88` RED · `FV`+`FU` 통합 `fm_joint` 100% PASS · `fu_scf`/`fu_direct`/`fu_runner`/`fu_carry`/`fu_replay_carry` 전건 교정 · 직전 `111→110` 조건부 GO 판 `d184a81b…` 는 `d98811057` 에 보존) → 7차 좁은 재승인 프롬프트 `kb/reviews/codex_FX_prompt_dem03_gb_stage2_tools_r7_2026_12_13.md` 작성.
