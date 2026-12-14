---
title: "FW 처분표 — Li₂S 양극 도핑 FT 7차 재확인 (Codex FW · b20cbf1c7 / 8d29cfe45) 대조 및 처분 계획"
date: 2026-12-14
updated: 2026-12-14
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, reconcile, letter]
letter: FW
track: li2s-cathode-doping
channel: claude
kind: reconcile
status: agy 정리 2026-12-14 (⚑ Claude 본 브랜치 반입 시 재검 · R7 수정 완료 9b17c9c30 · li2s_screen 148/148 · 핵심변이 152/152 RED · 8차 FZ 프롬프트 발송 준비 끝)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FW_prompt_li2s_cathode_doping_r7_2026_12_13.md`
회신 (Codex · 12-14 · `b20cbf1c7` / `8d29cfe45` · **30칸 초안 GO · 공식 봉인/0단계 NO-GO**): `kb/reviews/codex_FW_reply_li2s_cathode_doping_r7_2026_12_13.md`
증거: `kb/reviews/codex_FW_evidence_2026_12_14/` (`SHA256SUMS` 33/33 OK · 원본 ZIP sha256 `1240367dc6140586…` · `verify.py` 74/74 OK)

> **⚑ agy 정리 — 본 브랜치 반입 시 재검.**
> - 기존 FT 8건 중 4건(`P0-4` E4 표지, `P1-1` PP 경로, `P1-2` `C*`·둘째 순서, `P2` QE 반올림) 완전 해제 · `extract_gap.py` (`30d0933b…`) 불변 · 변이 133/133 RED.
> - 남은 4개 P0 중 특히 `P0-2`(무도핑 E4 DFT 셀 분리)와 `P0-3`(Decimal 원값 재분류 + G0③ `tested` 직접 승계)은 실제 과학적 판정에 직결되는 핵심 수정.

## 1. FW 지적 대조 및 처분표

| 항목 | 심각도 | 단계 | 처분 (최소 수정) |
|---|---|---|---|
| **① 공통 MP 부분계 불일치 & 대상 조성 원자 수지 불가 통과** (`li2s_screen.py:813–866,1095–1134`, `dissolution_energy.py:226–247`) | **P0-1** | 공식 봉인 전 | 원소 집합별 공통 부분계의 ID·선택 근거 교차 대조 및 선택 후보상으로 대상 조성 원자 수지 가능성 확인 (`fetch_shell` 부분계 중복 조회 재사용 권장) |
| **② 무도핑 E4 기준이 UMA 격자에 결속 · G0 역방향/QE 동시 팽창 통과** (`li2s_screen.py:3201–3213,3282–3291,3693–3707,7048–7055`) | **P0-2** | 0단계 전 | 무도핑 E4 기준을 봉인 `host.dft` 3×3×3 구조에서 독립 생성·결속하고, G0 역방향과 도핑·무도핑 QE 셀 모두를 그 공통 DFT 셀에 대조 |
| **③ `dgap_record` 저장 float 재사용으로 경계 역전 · G0③→G1 근접 승계 불일치** (`li2s_screen.py:2643–2709,3340–3372,3585–3895`) | **P0-3** | 0단계 전 | 검증된 E4 원값에서 재계산한 `Decimal` 차이로만 G1 분류(저장값과 경계 교차 시 보류) 및 G1 근접 여부를 G0③ `tested` 보수로 직접 연결 |
| **④ Zr 4b `C*`·둘째가 846 검색 궤도 밖이어도 G0 통과** (`li2s_screen.py:3260–3266,6758–6769`) | **P0-4** | 0단계 전 | `parse_and_verify_orbit_id()`(1495–1524행)를 실제 점유에서 구한 `C*`·둘째에 적용하고 내장 양성 예제를 허용 궤도로 교체 (`released` 먼 자리 규칙 유지) |
| **⑤ 모순 홉 표기(`hop_id` vs `from/to`) & Zr 동률 시 NEB 자리 선언 불일치** (`li2s_screen.py:2867–2871,3500–3540`) | **P1** | 0단계 전 | 제공된 모든 홉 표기를 동일 대칭 기준으로 정규화·일치 확인 후 중복·최저 홉 검사, Zr 동률 시 선언 자리와 실제 NEB 끝점 대조 |
| **⑥ `selected` 중복 화학식 필드(`AgCl` 위조) 미대조** (`li2s_screen.py:1116–1134`) | **P2** | 공식 봉인 전 | `selected` 페이로드의 화학식 등 중복 필드를 정본 `docs` 와 대조 |

## 2. 다음 순서
- ✅ **R7 수정 완료 (9b17c9c30 · 통합 코드 기준 `9b17c9c30`)**: 위 6건(P0 4 + P1 1 + P2 1) 전건 반영 (`extract_gap.py` `30d0933b…` · `dissolution_energy.py` `59d0cad6…` 불변 · `li2s_screen` 148/148 · 핵심 변이 152/152 RED · `fw_seal_extra`/`fw_physical`/`fw_decimal`/`fw_hop` 전건 교정) → 8차 좁은 재승인 프롬프트 `kb/reviews/codex_FZ_prompt_li2s_cathode_doping_r8_2026_12_14.md` 작성.
