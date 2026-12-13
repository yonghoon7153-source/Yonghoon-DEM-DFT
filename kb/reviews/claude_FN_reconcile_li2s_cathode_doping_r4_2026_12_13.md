---
title: "FN 처분표 — Li₂S 양극 도핑 FK 4차 재확인 (Codex FN NO-GO · 987bf17d1 / 73697f0f5) 대조 및 단계별 처분 계획"
date: 2026-12-13
updated: 2026-12-13
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, reconcile, letter]
letter: FN
track: li2s-cathode-doping
channel: claude
kind: reconcile
status: agy 정리 2026-12-13 (⚑ 일요일 Claude 재검 · R4 봉인·0단계 6건 수정 완료 81433d283 / 20ebe864c · 5차 재확인 FQ 발송 준비 끝)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FN_prompt_li2s_cathode_doping_r4_2026_12_13.md`
회신 (Codex · 12-13 · `987bf17d1` / `73697f0f5` · **NO-GO**: 30칸 미봉인 초안 GO · 봉인/0단계 보류): `kb/reviews/codex_FN_reply_li2s_cathode_doping_r4_2026_12_13.md`
증거: `kb/reviews/codex_FN_evidence_2026_12_13/` (`SHA256SUMS` 23/23 OK · 원본 ZIP sha256 `c30a25bd185bd9c9…`)

> **⚑ agy 정리 — 일요일 Claude 재검.**
> - **독립 재현 (`73697f0f5` · `/tmp/venv_agy_theta`)**: `pins.json` 8/8 SHA-256 & 42/42 Git 객체 일치 ✓ · 5개 FN 스크립트(`fn_g0` · `fn_manifest` · `fn_qe` · `fn_rank` · `fn_shell_count`) **JSON 5/5 완전 일치 재현** ✓ · `extract_gap.py` 원본 `30d0933b…` 유지 ✓.
> - **단계 분리 (Codex 명시)**: ① **봉인·0단계 진입 차단**: P0 4건 + 봉인 필수 입력 검증(P1-1) + 생산 `e4_gap_record` 봉인 필수화(P1-2) / ② **후속 순위 전(0단계 착수 비차단)**: P1 3건(`4b+4V` 홉 0 예외 · 실패 탈출 프로필/Se 기준 일치 · G4 승인/재계산 항목 목록 누락).

## 1. FN 지적 대조 및 처분표

| 항목 | 심각도 | 단계 | 우리 재현 (`73697f0f5`) | 처분 (최소 수정) |
|---|---|---|---|---|
| **① D07·D08 역할 중복(Zr 4b↔8c 교체) 및 `positions_dft` 누락 공통좌표 대체** (`li2s_screen.py:2240–2359`) | **P0** | 0단계 | **재현됨** (`fn_g0.json`) | 역할별 원소·자리·공공 수(`8c+3V`, `4b+4V`) 실배치 대조 · 양립 불가 역할 간 동일 구조 거부 · UMA/DFT 양쪽 좌표·순서 각각 필수화 |
| **② G0④ Cu/I 옛 `E2` 요약 불일치 통과** (`li2s_screen.py:2391–2402`) | **P0** | 0단계 | **재현됨** (`fn_g0.json`: `stale_CuI_E2` vs `derived_CuI_E2`) | 동일 `C*`·`released` 원행 ID에서 각 방법 `E2` 직접 산출 및 요약 불일치 거부 |
| **③ `dgap_record` 차분 시 도핑 구조 지문 소실 → 동일 E4 두 자리 재사용** (`li2s_screen.py:301–311,2019–2036,2479–2509`) | **P0** | 0단계 | **재현됨** (`fn_g0.json`: `duplicate_after_e4_dgap*`) | `dgap_record` 에 도핑 쪽 `site`·구조 지문·원출력 식별자·G0 부모 보존(무도핑 기준 분리) 및 양쪽 실존·상이성 필수 검사 |
| **④ 미세 변위 합성 구조 QE 점군 오인 (2개 → 48개, 24점 거부/8점 허용)** (`li2s_screen.py:1625–1774,1890–1893`) | **P0** | 0단계 | **재현됨** (`fn_qe.json`: `slight_*`) | 허용 오차를 QE 출력 정밀도·입력 대칭 기준으로 엄격화하고 모호 시 추가 공간대칭 미인정(실제 24점 통과·8점 거부) |
| **⑤ 봉인 30칸 필수 입력 타입·의미 미검증(`a_conv_A=0`, PP 해시 `0`, 공백/16자리 해시, `entries=false`, `selected⊈all`)** (`li2s_screen.py:667–863`) | **P1** | 봉인 | **재현됨** (`fn_manifest.json`) | 30칸별 타입·양수 격자·원시셀 정합·64-hex 해시·지정 PP·계별 `selected ⊆ all` 검증 |
| **⑥ 생산 `e4_gap_record(manifest=None)` 잘못된 3³ 격자 통과** (`li2s_screen.py:1969–2031`) | **P1** | 0단계 | **재현됨** (`fn_qe.json`: `null_manifest_wrong_grid`) | 생산 `e4_gap_record` 에서 봉인된 `manifest` 필수 강제 |
| **⑦ 후속 순위 전용 P1 3건** (첫 껍질 공공 있으나 허용 홉 0인 `4b+4V` 배치 보류 · 실패 탈출 프로필/Se 기준 행 일치 · G4 승인/재계산 항목 목록 누락) | **P1** | 순위 | **재현됨** (`fn_shell_count.json` · `fn_rank.json`) | 공공 유무와 홉 수 분리(공공 있음+홉 0은 보류), 프로필 완결성·Se 원행 도출, 승인/재계산 항목 집합 덮개 필수화 |
| **⑧ P2 경계·시험 4건** (UMA 차 0 동률 · 공백 포함 save 경로 · 정본 템플릿 deepcopy · `manifest-check` 봉인 후 해시 대조 · 변이 예외 0 종료코드 옵션) | **P2** | 도구 | **확인됨** | 단계별 수정 시 함께 반영 (`li2s_screen.py` / `li2s_doping_mutations.py`) |

## 2. R4 병목 집중 수정 완료 및 검증 결과 (2026-12-13 · 커밋 `81433d283` / 합동 기준 `20ebe864c`)
- **사용자 승인(가) 반영 범위**: 봉인·0단계 진입 차단 6건(`P0-1`..`P0-4`, `P1-1`, `P1-2`) + P2 공백 경로/변이 분리 마감 (`tools/doping/li2s_screen.py` · `tools/doping/li2s_doping_mutations.py` 2파일만 수정 · `tools/sei/extract_gap.py` `30d0933b…` 바이트 불변).
- **의도적 분리(Codex FN Q3 준수)**: 후속 순위 전용 P1 3건(`4b+4V` 홉 0 예외 · 실패 탈출 프로필/Se 기준 행 일치 · G4 승인/재계산 항목 목록 누락)은 0단계 이후 순위 진입 전 마감으로 유지.
- **교차 검증 (`20ebe864c`)**: 7종 selftest 전원 통과(`40/40` · `137/137` · `34/34` · `140/140` · `extract_gap PASS` · `45/45` · `20/20`) · 표적 FN+FK 변이 **72/72 빨강(`expected_fail=72, exception=0`)** · `fn_g0` 10/10 차단(`control_opposite_gaps` `True / user_decision`) · `fn_qe` (`slight_group=2`, `slight_actual=ok`, `slight_cubic=failed`, `null_manifest_wrong_grid=refused`, 공백 경로 통과/차단) · `fn_manifest` 14/14 불량 차단(`verified_cases=['canonical']`, `tamper_after_seal rc=2`) · `fk_qe_probe` 17/17 · `replay_fe` 12/12 · `validate_canonical` ✅ · `convention_check` 0 위반.

## 3. 다음 순서
- 5차 좁은 재승인 프롬프트 **`FQ`** (`kb/reviews/codex_FQ_prompt_li2s_cathode_doping_r5_2026_12_13.md`) Codex 병렬 발송 → GO 시 30칸 봉인 후 0단계 진입.
