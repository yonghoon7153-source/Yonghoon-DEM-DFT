---
title: "FT 처분표 — Li₂S 양극 도핑 FQ 6차 재확인 (Codex FT · 7b6e3f5f8 / cb9ee792e) 대조 및 처분 계획"
date: 2026-12-13
updated: 2026-12-13
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, reconcile, letter]
letter: FT
track: li2s-cathode-doping
channel: claude
kind: reconcile
status: agy 정리 2026-12-13 (⚑ 일요일 Claude 재검 · R6 수정 완료 b20cbf1c7 · 6도구 144/20/40/140/PASS/34 · 핵심변이 133/133 RED · 7차 FW 프롬프트 발송 준비 끝)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FT_prompt_li2s_cathode_doping_r6_2026_12_13.md`
회신 (Codex · 12-13 · `7b6e3f5f8` / `cb9ee792e` · **30칸 초안 GO · 공식 봉인/0단계 NO-GO**): `kb/reviews/codex_FT_reply_li2s_cathode_doping_r6_2026_12_13.md`
증거: `kb/reviews/codex_FT_evidence_2026_12_13/` (`SHA256SUMS` 24/24 OK · 원본 ZIP sha256 `fc2695940d187a05…` · `verify.py` 60/60 OK)

> **⚑ agy 정리 — 일요일 Claude 재검.**
> - 기존 FQ 반례·P1 명명규칙·P2 3건 전부 차단 확인 · `extract_gap.py` (`30d0933b…`) 불변 · 변이 104/104 검출.
> - 특히 **`P0-5` (`0.10 eV` 십진 부동소수점 뺄셈 경계 오차)** 는 정상 입력에서도 발생하는 실전 버그로 우선 교정 필수(사전등록 문턱 불변 · `Decimal`/정밀 비교 연산만 교정).

## 1. FT 지적 대조 및 처분표

| 항목 | 심각도 | 단계 | 처분 (최소 수정) |
|---|---|---|---|
| **① MP 원본 SHA 유지·다른 시점 `docs`/`selected` 및 JSON `null` 통과** (`li2s_screen.py:929–970,6045`) | **P0-1** | 봉인 전 | 원본 파일 JSON `null`/누락 거부 및 `manifest_shell_sha256` 원본 바이트에서 직접 파싱한 `docs` 와 `entries`·`select_shell(docs, 0.10)` 일치 필수화 |
| **② 비최근접 CuI 이동 · Zr 3공공 동시 이동 · 오껍질 이동 통과** (`li2s_screen.py:2912–2919,3104–3135`) | **P0-2** | 0단계 전 | NEB/탈출 홉 양 끝점의 실제 공공 이동 개수(1개), 최근접/허용 껍질 홉 기하 검증 필수화 |
| **③ 셀 길이 5% 변경 동일 지문 · CuI 에 Zr 부모 지정 통과** (`li2s_screen.py:1723–1756,3226–3235,3353–3361`) | **P0-3** | 0단계 전 | 구조 지문에 셀 행렬/격자 상수 포함 + `CuI` E4 부모는 `CuI_cstar` 해시와 엄격 대조 |
| **④ 공통 무도핑 기준 `metallic` 표지 추가 시 `close → pass` 역전** (`li2s_screen.py:2405–2419,3152–3156`) | **P0-4** | 0단계 전 | 공통 호스트 `metallic` 표지 조작/불일치 거부 및 원출력 기반 `metallic` 판정 일치 확인 |
| **⑤ 정상 십진수 `0.10 eV` 부동소수점 뺄셈 경계 오판 (`G0③`·`G1`)** (`li2s_screen.py:2970–2999,3156,3341`) | **P0-5** | 0단계 전 | 문턱 불변 유지 · `Decimal` 기반 정밀 비교 또는 `round(..., 12)` 경계 비교로 십진수 `0.10` 오차 제거 |
| **⑥ PP 검사기(파일명) vs 생성기(기록 경로) 불일치** (`li2s_screen.py:873–901`) | **P1-1** | 봉인 전 | 기록 경로·디렉터리 실파일 해시·GBRV 이름 규칙을 6종 모두 동일하게 대조 |
| **⑦ 같은 계열 UMA 둘째 구조가 `C*` 보다 낮아도 G0 통과** (`li2s_screen.py:2702–2721`) | **P1-2** | 0단계 전 | `C*` 가 해당 계열 UMA/DFT 최저 에너지임을 명시 검증 |
| **⑧ QE 좌표 출력 소수 7자리 반올림 경계 지문 불일치** (`li2s_screen.py:1710–1755`) | **P2** | 판독 | 셀 크기 확인 후 원소별 주기경계 최소 거리(`<= 1e-5 Å`) 동등성 비교 도입 |

## 2. 다음 순서
- ✅ **R6 수정 완료 (b20cbf1c7 · 통합 코드 기준 `b20cbf1c7`)**: 위 8건(P0 5 + P1 2 + P2 1) 전건 반영 (`extract_gap.py` `30d0933b…` 불변 · `li2s_screen` 144/144 · 핵심 변이 133/133 RED · `ft_seal`/`ft_g0`/`ft_g1`/`ft_bridge` 전건 교정) → 7차 좁은 재승인 프롬프트 `kb/reviews/codex_FW_prompt_li2s_cathode_doping_r7_2026_12_13.md` 작성.
