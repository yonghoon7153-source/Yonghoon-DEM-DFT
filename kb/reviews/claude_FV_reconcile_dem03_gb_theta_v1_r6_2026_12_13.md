---
title: "FV 처분표 — DEM 요청문 03 θ V1 단독 FS 6차 재확인 (Codex FV · 7b6e3f5f8 / cb9ee792e) 대조 및 처분 계획"
date: 2026-12-13
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, reconcile, letter]
letter: FV
track: wad
channel: claude
kind: reconcile
status: agy 정리 2026-12-13 (⚑ 일요일 Claude 재검 · R6 Python 2파일 수정 완료 b20cbf1c7 · 러너 무변경 73ab9b9d… · 93/344/142/158 · 변이 41+8 RED · 7차 FY 프롬프트 발송 준비 끝)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FV_prompt_dem03_gb_theta_v1_r6_2026_12_13.md`
회신 (Codex · 12-13 · `7b6e3f5f8` / `cb9ee792e` · **V1 단독 NO-GO · 러너 완전 통과 · Python 2파일 3건**): `kb/reviews/codex_FV_reply_dem03_gb_theta_v1_r6_2026_12_13.md`
증거: `kb/reviews/codex_FV_evidence_2026_12_13/` (`SHA256SUMS` 27/27 OK · 원본 ZIP sha256 `50ee9b8271df7322…` · `verify.py` 88/88 OK)

> **⚑ agy 정리 — 일요일 Claude 재검.** (⛔ 본 문서에 `W`·`σ̄` 수치 미기재)
> - **러너(`run_gb_theta_uma_ibb.sbatch`) 완전 통과 ✅:** 16+35건 통과 · 셸 변이 32/32 검출 · 추가 차단 결함 0건 — **다음 재승인에서는 러너를 다시 열 필요 없음!**
> - 남은 범위는 **`relax_uma_d3.py` · `gb_theta_uma.py` 2파일의 딱 3건(`P0-1`, `P1-1`, `P1-2`) + `P2` 1건**뿐.

## 1. FV 지적 대조 및 처분표

| 항목 | 심각도 | 위치 | 처분 (최소 수정) |
|---|---|---|---|
| **① `state_dict` 실패 시 `named_parameters()` 부분집합 폴백 · 등록 버퍼 불일치 · 평가 중 파라미터 변경** | **P0-1** | `relax_uma_d3.py:381–510`, `gb_theta_uma.py:465,644–660,807–818` | `named_parameters()` 부분집합 폴백 제거, 체크포인트 모든 대상 키(버퍼 포함 · 실행 전용 버퍼만 명시 예외) 전수 대조 및 공통 키 불일치 즉시 거부, **봉인 직전 활성 모델 재검증**, 판독기에서 부분집합 옛 증거 거부 |
| **② 고정 `.tmp` 임시 파일(`--sealed G.tmp --json G` / 심링크 `G.tmp` / 별칭 `.sha256`) 원본 훼손** | **P1-1** | `gb_theta_uma.py:292–296,700–701,765–769,898–902` | `tempfile.NamedTemporaryFile(dir=..., delete=False)` / `O_EXCL` 고유 임시 파일 배타 생성 후 자신이 만든 파일만 원자 교체, 봉인의 지정 경로·실제 경로 양쪽 `.sha256` 보호 |
| **③ 축약형 옵션(`--seal`/`--jso`)·중복 지정 시 파싱 오류 원본 삭제/옛 JSON 잔류** | **P1-2** | `gb_theta_uma.py:730–740,4693–4724` | `ArgumentParser(allow_abbrev=False)` 적용 + 중복 옵션 거부, 정상·오류 경로 동일 식별자 사용 및 모호 시 삭제 금지 |
| **④ 판독기 미등록 변환명·`single_param` 개수 불일치 통과** | **P2** | `gb_theta_uma.py:813–818` | 허용 변환명 집합 및 변환별 개수 정합성(`single_param → count == 1` 등) 검증 |

## 2. 다음 순서
- ✅ **R6 수정 완료 (a85874935 · 통합 코드 기준 `b20cbf1c7`)**: Python 2파일(`relax_uma_d3.py`, `gb_theta_uma.py`)만 수정(`run_gb_theta_uma_ibb.sbatch` `73ab9b9d…` 바이트 동일·무변경 유지) — `93/93` · `344/344` · `142/142` · 러너 `158/158` · 변이 41+8 RED · `fv_live`/`fv_paths` 43/43(손상 0)/`fv_consumer` 30/30/`fv_judge`/`fv_fp`/`fv_fm`/`fv_shell` 전건 통과 → 7차 좁은 재승인 프롬프트 `kb/reviews/codex_FY_prompt_dem03_gb_theta_v1_r7_2026_12_13.md` 작성.
