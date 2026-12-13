---
title: "FK 처분표 — Li₂S 양극 도핑 FH 3차 재확인 (Codex FK NO-GO · 290ed5d8e / b5416097e) 대조 및 최소 수정 계획"
date: 2026-12-13
updated: 2026-12-13
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, reconcile, letter]
letter: FK
track: li2s-cathode-doping
channel: claude
kind: reconcile
status: R3 수정 완료 · 교차 검증 통과 2026-12-13 (⚑ agy 정리 · 일요일 Claude 재검 · 커밋 1a3db024c / 합본 987bf17d1 · 재확인 프롬프트 FN 대기)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FK_prompt_li2s_cathode_doping_r3_2026_12_13.md`
회신 (Codex · 12-13 · `290ed5d8e` / `b5416097e` · **NO-GO**: 30칸 작성 GO · 봉인/0단계 보류): `kb/reviews/codex_FK_reply_li2s_cathode_doping_r3_2026_12_13.md`
증거: `kb/reviews/codex_FK_evidence_2026_12_13/` (`SHA256SUMS` 19/19 OK · 원본 ZIP sha256 `cc50dfb0106ba0cf…`)

> **⚑ agy 정리 — 일요일 Claude 재검.**
> - **독립 재현 (`b5416097e` · `/tmp/venv_agy_theta` · 생산 계산 0건)**:
>   - `pins.json` 8/8 SHA-256 · `dependencies.json` 포함 35/35 Git 객체 완전 일치 ✓ · `tools/sei/extract_gap.py` 원본 `30d0933b…` (`b2o3` `FP_LIST`) 보존 확인 ✓.
>   - 5개 FK 반례 스크립트(`fk_plan_cli` · `fk_seal_extra` · `fk_rank` · `fk_qe_probe` · `fk_qe_full`) 로컬 재실행 **JSON 5/5 완전 일치 재현** ✓.
> - **핵심 진전**: 기존 FE 12/12 + FH 5개 스크립트(`fh_seal` 13/13 · `fh_gap` 23/23 · `fh_g1` 19/19 · `fh_plan` 거부) 및 합성 QE 7.4.1 64점/36점 이중 좌표표는 전부 통과·해소됨.
> - **남은 차단 (합성 변형 반례)**: **P0 4건** (Zr `C*` 2행 직접 차 계산 · D07 국소 힘 좌표/자리표 재계산 · SCF 고유값 `NaN` 유한성 · 36점 역격자 등가점/다중도) + **P1 7건** (봉인 고정 계획 대조 · 양수 `B₀` · G1 미상 자리 추정 제거 · 상대/절대 QE 경로 구분 · `NaN` 이완 좌표 차단 · 후속 순위 후보/상태/탈출항/G3·G4 자료형·후보별 면제 범위) + **P2 1건** (`li2s_doping_mutations.py` 예상 실패 vs 예외 종료 분리).

## 1. FK 지적 12건 대조 및 처분표

| 항목 | 심각도 | 단계 | 우리 재현 (`b5416097e`) | 처분 (최소 수정) |
|---|---|---|---|---|
| **① Zr `C*` 2행과 별도 DFT 차이 불일치** (`li2s_screen.py:1608–1616,1763–1773,1845–1855`) | **P0** | 0단계 | **재현됨** (`fk_rank_results.json`: `g0.zr_8c_minus_4b.dft` 만 변조 시 `user_decision → pass`) | D08 에 따라 G0① 두 `C*` 행에서 UMA·DFT 자리 차이를 직접 산출하고 별도 중복값 불일치 거부 |
| **② Se 국소 힘 집합 축소 + `vacancy_sites` 키 삭제 우회** (`li2s_screen.py:1671–1707,1743`) | **P0** | 0단계 | **재현됨** (`fk_seal_extra.json`: 첫 이웃 제외+`vacancy_sites` 삭제·Li 행 교환 시 G0 탈락→통과) | 양쪽 계산의 원자 순서·좌표·자리표 동일 구조 대조 + 공공 0개도 명시적 `[]` 필수 + 국소 집합 직접 재계산 |
| **③ SCF 금속성 판정 고유값 `NaN` 통과** (`li2s_screen.py:1341–1346,1474–1487,1520–1524`) | **P0** | 0단계 | **재현됨** (`fk_qe_results.json`: 고유값 하나 `NaN` 시 `flagged → ok`) | 고정 `extract_gap.py` 호출 전 모든 고유값 `math.isfinite` 검사 + 반환 띠끝·차이 유한성 검증 (`extract_gap.py` 무변경 유지) |
| **④ 36점 k격자 역격자 등가점 중복·다중도 변조 통과** (`li2s_screen.py:1399–1468,1493–1503`) | **P0** | 0단계 | **재현됨** (`fk_qe_results.json`: 등가점 치환 35고유점·다중도 1/3 변조 통과) | 생산 경로 카드 격자·이동·Gaussian 폭 필수화 + 역격자 정수 이동 정규화 후 고유 k점 집합 및 점별 다중도 대조 |
| **⑤ 봉인 시 고정 계획(Al 4b · NSCF 격자 · 폭) 변경 허용** (`li2s_screen.py:593–697,730–742`) | **P1** | 봉인 | **재현됨** (`fk_plan_cli.json`: Al 4b 삭제·2×2×2·폭 변경 봉인 통과) | 공식 변경 경로를 30칸으로 한정하고 `manifest_missing`/`verify_sealed` 에서 고정 계획을 정본과 일치 대조 |
| **⑥ 음수 `B₀` 봉인 통과** (`li2s_screen.py:2316–2322`) | **P1** | 봉인 | **재현됨** (`fk_seal_extra.json`: 재적합과 일치하는 음수 `B₀` 봉인 통과) | 재적합·저장 `B₀` 및 `V₀` 모두 `math.isfinite` 및 `> 0` 필수화 |
| **⑦ G1 `site` 누락 8c 사본 → 4b 순서 추정** (`li2s_screen.py:1881–1900`) | **P1** | 0단계 | **재현됨** (`fk_rank_results.json`: `site` 삭제된 8c 사본이 4b 로 사용) | 미상 자리 순서 추정 경로 제거 · 명시적 `site` 및 구조 출처 일치 필수화 |
| **⑧ 상대/절대 QE 저장 경로 동일 처리** (`li2s_screen.py:1200–1215,1518–1519`) | **P1** | 0단계 | **재현됨** (`fk_qe_results.json`: `./tmp/si.save` == `/tmp/si.save`) | 작업 디렉터리 기준 정규화 대조 · 기준 미상 시 보류 |
| **⑨ `bfgs converged` 뒤 `NaN` 최종 좌표 반환** (`build_neb_inputs.py:1056–1059,1191–1205`) | **P1** | 0단계 | **재현됨** (`fk_qe_results.json`: `NaN` 좌표 반환) | 최종 좌표 전 성분 `math.isfinite` 검사 필수화 |
| **⑩ 후속 순위 명단·상태·탈출항 `escape_present=null` 우회** (`li2s_screen.py:953–970,1131–1184,2036–2171`) | **P1** | 순위 | **재현됨** (`fk_plan_cli.json` · `fk_rank_results.json`) | 봉인 명단·자리 집합 유일성 + 고정 열거 궤도/`C*` 기하 도출 hop 결속 + `escape_present` 비불리언/미상 시 보류 |
| **⑪ 후속 순위 불완전 응력·문자열 `"false"`·타 후보 G4 면제** (`li2s_screen.py:478–493,2066–2213`) | **P1** | 순위 | **재현됨** (`fk_rank_results.json`) | 유한 6성분/3×3 응력 + 엄격 `bool` (`True`만 허용) + 후보·항목별 면제 범위 및 `results_seen is True` 검증 |
| **⑫ 변이 하네스 예외 종료 vs 예상 실패 미분리** (`li2s_doping_mutations.py:466–473`) | **P2** | 도구 | **확인됨** (`fk_mut42.json`: 42/42 RED 중 4건 단언 전 예외) | 하네스 요약에 예상 검사 실패 수와 예외 종료 수를 분리 집계 |

## 2. R3 수정 완료 및 검증 결과 (2026-12-13 · `1a3db024c` · 합본 기준 `987bf17d1`)

- **수정 커밋**: `1a3db024c` (허용 3파일: `li2s_screen.py` `d2e320fa…` · `li2s_doping_mutations.py` `5a50b192…` · `build_neb_inputs.py` `40306eae…`).
- **원본 보존**: `tools/sei/extract_gap.py` SHA-256 `30d0933be7b29c51cbf29d7baa9d2c61efd233466c6df23e0a72f48d2ef30431` 무변경.
- **자가시험 · 변이**: `li2s_orbits` **40/40** · `li2s_screen` **132/132** · `dissolution_energy` **34/34** · `build_neb_inputs` **140/140** · `extract_gap` PASS · `b2o3_bo_dft_es` **45/45** · `li2s_doping_mutations --selftest` **19/19** · 표적 FK+FH 변이 **78/78 빨강 (`expected_fail=78 · exception=0`)**.
- **Codex 반례 재실행**: `fk_qe_probe` **17/17 (`mismatches=[]`)** · `fk_qe_full` 64·36 100% PASS · `fk_seal_extra` · `fk_plan_cli` · `fk_rank` 결함 전원 차단 · `replay_fe` **12/12**.
- **다음 순서**: Codex 4차 좁은 재확인 프롬프트 **`FN`** (`kb/reviews/codex_FN_prompt_li2s_cathode_doping_r4_2026_12_13.md`) 병렬 발송.
