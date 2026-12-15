---
title: "Codex GK 회신 — DEM 요청문 03 θ V1 단독 GJ 12차 재확인 (a01e4a64d · a199865ad) — ✅ V1 단독 최종 GO (잔여 P0–P3 0건 · 추가 재승인 불필요)"
date: 2026-12-15
updated: 2026-12-15
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, codex, reply, letter]
letter: GK
track: wad
channel: codex
kind: reply
status: 수령 2026-12-15 (✅ V1 단독 최종 GO — 잔여 P0–P3 0건 · 추가 수정/재승인 불필요 · 기존 256건 + 신규 19+80건 오봉인 0건 · ZIP 155/155 & gk_extra/gk_read 재현 100% 일치)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GK_prompt_dem03_gb_theta_v1_r12_2026_12_15.md`
증거: `kb/reviews/codex_GK_evidence_2026_12_15/` (`SHA256SUMS` 12/12 OK · 원본 ZIP `codex_GK_evidence_2026_12_15.zip` sha256 `2a3ce2fcea07f602…` · ZIP 155/155 OK · 원본 MD sha256 `c9e7c2299162a06c…` · `gk_extra` 19건 & `gk_read` 80건 `a01e4a64d` 독립 재현 100% JSON 일치)
처분표: `kb/reviews/claude_GK_reconcile_dem03_gb_theta_v1_r12_2026_12_15.md`

---

**GK 판정 — GO. ibb GPU 1장의 θ V1 단독 `v1-run` → `v1-judge` 실행을 승인합니다.**

**V1 범위 잔여 P0–P3 없음.**

### Q1. GJ 해제조건

P0-1과 P2 두 건 모두 해제합니다. 보관 시험 256건에서 오봉인 0건입니다. GJ에서 잘못 통과한 6건 모두 평가 0회, 종료코드 2, 미봉인으로 바뀌었습니다.

- **P0-1** — 양쪽의 접두어 제거 후 키 충돌, 이름 변경, 입증되지 않은 버퍼 변환을 차단합니다. 버전 정보만 생략하는 예외와 양쪽 버전 불일치의 거부도 확인했습니다.
- **P2-1** — 루트와 내부 모두 `()`와 `(1,)`을 구분합니다. 기존 `scalar_none`은 실제로 형상을 바꿔 거부되는 것이 맞습니다. 같은 형상을 유지한 네 대조는 통과했습니다.
- **P2-2** — 메타데이터만 읽으면 봉인하지 않습니다. 메타데이터를 먼저 보고 올바른 가중치를 읽는 `meta_peek_none`은 정상 통과합니다.

### Q2. 지문과 회귀시험

코드 `a01e4a64d` · 문서 `a199865ad`. 요청문 및 지정 8파일 SHA-256 일치. θ 도구·실행기·셸 시험은 GB·GE·GH·GJ와 바이트 동일합니다.

이완 도구 187/187, θ 355/355, CSL 142/142, 셸 158/158, 사전검사 rc=0, 변이 57/57 검출입니다. 추가 상태 대조 19건과 메타데이터 조회 80건도 기대대로 동작했습니다. 구판 보조 스크립트 `fv_live`와 `fy_eval`의 과거 기대식은 rc=1이며, 두 스크립트의 JSON 11건을 현행 기준으로 별도 확인했습니다.

### Q3. 승인 범위

V1 단독 실행에 추가 선행 수정은 없습니다. 실제 계산 결과의 합격 여부는 실행 후 `v1-judge`에서 결정합니다. sweep·5점 적합·V3b·감시기는 별도입니다. CPU 모의 시험만 수행했으며 실제 ibb 제출·생산 계산·저장소 변경은 없습니다.
