---
title: "FM 처분표 — DEM 요청문 03 θ 개정 2·3 FJ 3차 재확인 (Codex FM · 290ed5d8e / b5416097e) 대조 및 최소 수정 계획"
date: 2026-12-13
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, reconcile, letter]
letter: FM
track: wad
channel: claude
kind: reconcile
status: R3 수정 완료 · FL+FM 합동 교차 검증 통과 2026-12-13 (⚑ agy 정리 · 일요일 Claude 재검 · 커밋 987bf17d1 · 재확인 프롬프트 FP 대기)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FM_prompt_dem03_gb_theta_amend2_tools_r3_2026_12_13.md`
회신 (Codex · 12-13 · `290ed5d8e` / `b5416097e` · **V1 단독 조건부 GO / 전체 sweep·V3b·감시기 NO-GO**): `kb/reviews/codex_FM_reply_dem03_gb_theta_amend2_tools_r3_2026_12_13.md`
증거: `kb/reviews/codex_FM_evidence_2026_12_13/` (`SHA256SUMS` 22/22 OK · 원본 ZIP sha256 `ffdafb2ebcfa1bca…`)

> **⚑ agy 정리 — 일요일 Claude 재검.** (⛔ 본 문서에 `W`·`σ̄` 수치 미기재)
> - **독립 재현 (`b5416097e` · `/tmp/venv_agy_theta` · 생산 UMA/DFT·ibb 제출 0건)**:
>   - `pins.json` 25/25 Git 객체 일치 ✓ · 5개 FM 반례 스크립트(`fm_loader` · `fm_sweep` · `fm_sweep_111` · `fm_shell` · `fm_joint`) 로컬 재실행 **JSON 5/5 완전 일치 재현** ✓.
> - **핵심 진전**: V1 은 체크포인트 결속 **1건**만 닫으면 전체 경로를 기다리지 않고 즉시 1 GPU 로 단독 GO 가능. 5면 `build`→`sweep --preflight` · CSV 3/3 바이트 일치 · FI 러너 3영수증/PP/SCF R1/이중 좌표표 결합 반례 전원 해제.
> - **남은 수정 (순수 코드/셸 버그수정 · 과학 정책 변경 0건)**: P0 2건(V1 로더 실제 읽기 교차검증 · 두꺼운 셀 `NaN` 에너지 승격 차단) + P1 4건(캐시 행 해시/누락 해시 · **감시기 실제 키 `①`/`②` 정합** · V3b 입력 격자 면적 재계산/원본 봉인 대조 · 부모 없는 두께 상태 & 0반복/0측정 R0) + P2 3건 + P3 1건.

## 1. FM 지적 10건 대조 및 처분표

| 항목 | 심각도 | 범위 | 우리 재현 (`b5416097e`) | 처분 (최소 수정) |
|---|---|---|---|---|
| **① V1 로더 실제 읽기 바이트 vs `checkpoint_path` 충돌·실패 읽기** (`relax_uma_d3.py:205–238`, `gb_theta_uma.py:376–405,618–625`) | **P0** | **V1 단독** | **재현됨** (`loader_cases.json`: `contradict_torch_attr`, `weightless_aux_only`, `failed_torch_attempt`, `replaced_before_return`, `stale_path_metadata` 모두 rc 0) | 성공한 모델 로딩 파일의 실제 읽은 바이트 SHA 와 경로 속성을 교차 검증 — 충돌·실패·보조 파일만 존재·읽기 중 변경 시 평가 0회/봉인 없음으로 즉시 거부 |
| **② 두꺼운 열린 셀 `NaN` 에너지 → 승격 및 인계 파일 6개 생성** (`gb_theta_uma.py:874–880,1645–1651,1752–1764,1865,1899`, `relax_uma_d3.py:527–542`) | **P0** | sweep | **재현됨** (`fm_sweep_111.json`: 실제 111 425후보에서 양쪽 입계 `ready=True, selected=thick, handoff_count=6`) | 새 이완·캐시·파생량 전수 `math.isfinite` 검증 + 비교 불능 시 승격·인계 차단(`allow_nan=False` JSON 직렬화) |
| **③ 같은 실행 지문 손상 `rigid.jsonl` 키 스왑 & `init.json` 해시 누락 재사용** (`gb_theta_uma.py:1286,1437–1454,1478`) | **P1** | sweep | **재현됨** (`fm_sweep.json`) | 실행·구조·간격·값/제외 근거를 행 해시로 결속 + 겹침 재확인 + 완료 캐시 필수 해시 누락 시 폐기 후 재계산 |
| **④ 감시기 키 불일치 (드라이버 `①`/`②` vs 감시기 긴 키)** (`watch_gb_theta_uma_ibb.sh:97,116–118,233–253,324–344`) | **P1** | watcher | **재현됨** (`fm_shell.json`: `actual_keys=["①","②"]`, `real_hold_stale_progress` 에서 `thick_main=True` 오표시) | 실제 드라이버 키(`①`/`②`)로 봉인 `v3_ready`·`main_cell` 판독 · 봉인 누락/충돌 시 진행 파일로 대체하지 않고 보류 표기 |
| **⑤ V3b 로컬 재봉인 시 면적 음수/과대·순위 충돌 통과** (`gb_theta_uma.py:2317–2343,2381–2384`) | **P1** | V3b | **재현됨** (`fm_joint.json`: `wrong_positive_area`, `negative_area`, `changed_winner_conflicts_rank` 모두 rc 0) | 입력 `.in` 격자에서 양의 면적 직접 재계산 대조 + 승인 원본 봉인 SHA 및 순위↔선택 태그 정합 검증 |
| **⑥ 부모 없는 `null` 두께 상태 · 선택 상태 `NaN` · 0반복/0측정 R0 · PP 목록 부재 통과** (`gb_theta_uma.py:1979–1994,2087–2114`) | **P1** | V3b | **재현됨** (`fm_joint.json`: `null_thick_record_missing_parent`, `nonfinite_selected_energy`, `r0_zero_iter_and_samples`, `r0_contradictory_underestimate`, `r0_absent_pp_list` 통과) | 부모↔두께 실제 대응·유한성, R0 반복/SMI 유효성·원자료 재계산 한도, `PSEUDO_SHA256` 실존 검증 추가 |
| **⑦ `run_gb_theta_uma_ibb.sbatch` 재시작/완료 sweep 재개 시 기존 표지 덮어씀** (`run_gb_theta_uma_ibb.sbatch:54–80`) | **P2** | V1/sweep | **재현됨** (`fm_shell.json`: `v1_requeue`, `resume_finished_sweep` `markers_preserved=False`) | 표지 삭제 전 완료·봉인 여부 선검사 + 거부 기록 시도별 분리 |
| **⑧ `done.txt` 한 줄 중복 RC (`RC=0 ... RC=7`) & 실패 시 옛 `v3b_gates.json` 잔존** (`gb_theta_uma.py:2306–2308,2403–2404,3970–3984`) | **P2** | V3b | **재현됨** (`fm_joint.json`: `same_line_two_statuses_rc=0`, `old_pass_still_exists_after_refusal=True`) | `done.txt` 키 유일성 검사 + 실패/미판정 시 기존 판정 JSON 삭제/무효화 |
| **⑨ V1 에너지 유한·힘 `NaN` 봉인 + `gb_csl_bicrystal.py:1824` 변이 `m37` 구문 오류** | **P2/P3** | V1/도구 | **재현됨** (`loader_cases.json`: `finite_energy_nonfinite_force`) | V1 힘 유한성 검증(또는 명시적 결측 처리) + `m37` 빈 블록 `pass` 보완 및 AST 선검사 |

## 2. R3 수정 완료 및 교차 검증 결과 (2026-12-13 · `987bf17d1`)

- **수정 커밋**: `987bf17d1` (허용 6파일: `gb_csl_bicrystal.py` `0977c51d…` · `gb_theta_uma.py` `d038c58f…` · `relax_uma_d3.py` `dfd06ba8…` · `run_gb_theta_uma_ibb.sbatch` `b1c3b980…` · `test_run_gb_theta_uma_ibb.sh` `e92b8341…` · `watch_gb_theta_uma_ibb.sh` `f0062122…`).
- **자가시험 · 변이 (FL `7a109d63f` 합본 상태)**: `gb_csl_bicrystal` **142/142** (AST 41/41 · 표적 **4/4 빨강**) · `gb_theta_uma` **289/289** (AST 157/157 · 표적 **43/43 빨강**) · `relax_uma_d3` **57/57** · `test_run_gb_theta_uma_ibb` **121/121 (24/24 빨강)** · `watch_gb_theta_uma_ibb` **119/119 (25/25 빨강)**.
- **구조 정본 & Codex 반례 재실행**: `counts` CSV 3/3 바이트 일치 · `fj_fresh_planes` 5/5 실제 면 원문 PASS · `fm_loader` (충돌/보조/실패/교체 전부 `rc=2 · 0 evals · seal=false`, 힘 `NaN` `rc=4`) · `fm_sweep` & `fm_sweep_111` (비유한 `ready=false · selected=null · handoff=0`) · `fm_shell` (실제 키 `①`/`②` · 표지 보존) · `fm_joint` 원문 100% 통과(FL `run_gb_relax_ibb.sbatch` 합동 3/3 영수증).
- **다음 순서**: Codex 4차 좁은 재확인 프롬프트 **`FP`** (`kb/reviews/codex_FP_prompt_dem03_gb_theta_amend2_tools_r4_2026_12_13.md`) 병렬 발송.
