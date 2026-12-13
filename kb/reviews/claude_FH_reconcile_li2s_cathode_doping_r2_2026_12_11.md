---
title: "FH 처분표 — Li₂S 양극 도핑 FE 2차 재확인 (Codex FH NO-GO · 07ba98dae) 대조 및 최소 수정 계획"
date: 2026-12-11
updated: 2026-12-13
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, reconcile, letter]
letter: FH
track: li2s-cathode-doping
channel: claude
kind: reconcile
status: R2 수정 완료 · 교차 검증 통과 2026-12-13 (⚑ agy 정리 · 일요일 Claude 재검 · 커밋 ca18bd181 / 합본 290ed5d8e · 재확인 프롬프트 FK 대기)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FH_prompt_li2s_cathode_doping_r2_2026_12_11.md`
회신 (Codex · 12-11 · `07ba98dae` / `c82d967d3` · **NO-GO**): `kb/reviews/codex_FH_reply_li2s_cathode_doping_r2_2026_12_11.md`
증거: `kb/reviews/codex_FH_evidence_2026_12_11/` (`SHA256SUMS` 13/13 OK · ZIP sha256 `eb0a9e18bf903020…`)

> **⚑ agy 정리 — 일요일 Claude 재검.**
> - **독립 재현 (`07ba98dae` · `/tmp/venv_agy_theta` · 생산 계산 0건)**:
>   - `source_sha256_verified` 8/8 일치 ✓ · `extract_gap.py` 원본 `30d0933b…` (`b2o3` `FP_LIST`) 보존 확인 ✓.
>   - 5개 반례 스크립트(`fh_seal_checks.py` · `fh_gap_probes.py` · `fh_g1_probes.py` · `fh_plan.py` · `replay_fe.py`) 전원 `rc=0` · JSON **5/5 100% 바이트 일치 재현** ✓.
> - **핵심 진전**: 원래 FE 반례 12건은 전부 해소됐고 **30칸 자료 수집·입력은 GO** 로 열렸음. 남은 차단은 `verbosity='high'` 2중 k표 오판독(실제 QE 7.4.1 출력 거부 방지!) 등 **코드 P0 4건 + P1 3건 + 카드 P2 1건**.

## 1. FH 지적 8건 대조 및 처분표

| 항목 | 심각도 | 우리 재현 (`07ba98dae`) | 처분 (최소 수정) |
|---|---|---|---|
| **① `B₀` 봉인 E(V) 재적합 미대조** (`li2s_screen.py:628`) | **P0** | **재현됨** (`fh_seal_checks.json`: 7부피+6에너지 및 저장 `B₀` 2배 변조 모두 봉인·재검증 통과) | `manifest_missing` / `verify_sealed` 에서 유한한 7개 `(V, E)` 쌍을 `fit_b0` 로 재적합해 저장 `B₀` · `V₀` 와 오차 범위 내 일치 강제 |
| **② G0 힘 배열 원자 수·순서·단위 누락** (`li2s_screen.py:1430`) | **P0** | **재현됨** (`fh_seal_checks.json`: 80원자 중 마지막 행 양쪽 삭제 시 실패→통과 · 단위 누락 통과) | 각 역할의 기하에서 기대 원자 수·순서·국소 인덱스 기준을 도출하고 UMA·DFT 힘 행 수·단위(`eV/Å`) 일치 필수화 |
| **③ E4 래퍼 QE 7.4.1 `verbosity='high'` 2중 k표 오판독 + 다른 k경로 허용** (`li2s_screen.py:1229,1258`) | **P0** | **재현됨** (`fh_gap_results.json`: 정상 `high` 2점이 4점으로 거부 · 같은 점 수 다른 k경로 통과) | Cartesian / crystal 두 k표 블록을 분리 파싱하고 실제 고유값 블록의 k 식별자·좌표·가중치 및 목표 격자(`4×4×4 Γ`), SCF Gaussian 금속 검사, NSCF 고정점유 조건을 각각 검증 |
| **④ 양쪽 구조표 누락 허용 & `bfgs failed` 이완 좌표 채택** (`li2s_screen.py:1172,1295`, `build_neb_inputs.py:1044`) | **P0** | **재현됨** (`fh_gap_results.json`: 양쪽 구조표 누락 통과 · `bfgs failed`+`JOB DONE` 좌표 반환) | SCF↔NSCF 양쪽 모두 `nat`개 원소·좌표·셀 축 구조 지문 존재 필수화 (`None == None` 통과 금지) · `relaxed_rows` 에 마지막 세그먼트 `bfgs converged` 양성 표지 필수 + `bfgs failed` / `maximum number of steps` 명시 거부 |
| **⑤ Q6 중복 입력 우회** (`li2s_screen.py:1499,1578,2947`) | **P1** | **재현됨** (`fh_g1_results.json`: G0 가 확인한 Zr 자리 차 `−0.04` 상태에서 G1 중복 필드 생략 시 `user_decision → pass` · `stage2=['Mg']`) | `cmd_readout` · `gate_g1` 이 G0 에서 검증된 Zr `8c−4b` 에너지 차를 직접 소비하고 `dgap_zr_8c` / `dgap_zr_4b` 양쪽을 식별·결속 (근접 시 한쪽 누락이면 미판정) |
| **⑥ 타 트랙 결정 ID · 부분 G4 · 후보 G3 누락 인계** (`li2s_screen.py:445,1779,2951`) | **P1** | **재현됨** (`fh_g1_results.json`: 타 입계 결정 ID + `proceed`, 큰 셀 빠진 G4, G3 응력 누락 후보 모두 `stage2=['Mg']`) | `verify_owner_decision` 에 대상 트랙·행동·판정 맥락 일치 검증 추가 · `readout`/`rank` 에서 G3 응력 및 양쪽 셀(`small`+`big`) G4 원자료 재판독 또는 해당 후보 명시 면제만 허용 |
| **⑦ 후보·홉 예상 ID 목록 선택 입력** (`li2s_screen.py:881,1070`) | **P1** | **재현됨** (`fh_plan.json`: 목록 생략 시 더 낮은 후보/홉 누락해도 `complete=True` · `ok`) | 생산 `pick_cstar` · `e3_summary` 경로에 봉인된 예상 궤도/홉 ID 목록 필수 전달 강제 |
| **⑧ 카드 §2 옛 `"+U로 더 강해질 뿐"` 문구 효력 표지** (`li2s_cathode_doping_screen_estimand_2026_12_08.json:61`) | **P2** | **확인됨** (L61 원문에 폐기 표지 없음) | 개정 2026-12-11 의 PBE 전용 중단 정책에 맞춰 §2 해당 문구에 `[폐기 — 2026-12-11 Q7 개정으로 대체]` 표지 병기 (추가 HSE 없음) |

## 2. R2 수정 완료 및 검증 결과 (2026-12-13 · `ca18bd181` · 합본 기준 `290ed5d8e`)

- **수정 커밋**: `ca18bd181` (허용 5파일: `li2s_screen.py` `e23f5a67…` · `li2s_doping_mutations.py` `b3baf0bb…` · `build_neb_inputs.py` `f2071ba8…` · 카드 `5d3209d3…` · `manifest.json` `814bde23…`).
- **원본 보존**: `tools/sei/extract_gap.py` SHA-256 `30d0933be7b29c51cbf29d7baa9d2c61efd233466c6df23e0a72f48d2ef30431` 무변경 (`b2o3` 개정 7 `FP_LIST` 유지).
- **자가시험 · 변이**: `li2s_orbits` **40/40** · `li2s_screen` **120/120** · `dissolution_energy` **34/34** · `build_neb_inputs` **137/137** · `extract_gap` PASS · `b2o3_bo_dft_es` **45/45** · `li2s_doping_mutations --selftest` **18/18** · 신규+갱신 FH 변이 **42/42 빨강** (전체 233개).
- **Codex 반례 재실행**: `fh_seal_checks` 13/13 · `fh_gap_probes` 23/23 (불일치 0 · 정상 `verbosity='high'` 통과) · `fh_g1_probes` 19/19 · `fh_plan` 누락 차단 · `replay_fe` **12/12 차단**.
- **다음 순서**: Codex 3차 좁은 재확인 프롬프트 **`FK`** (`kb/reviews/codex_FK_prompt_li2s_cathode_doping_r3_2026_12_13.md`) 병렬 발송 → GO 수령 후 30칸 입력·봉인·0단계 착수.
