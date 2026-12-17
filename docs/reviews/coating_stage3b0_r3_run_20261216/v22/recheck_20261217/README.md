# 코팅 r3 도구 v2.2 독립 재확인 — 증거 (12-17 · 개발 자료 · 판정 아님)

- **누가**: 독립 조수 (Codex 아님 · agy 아님 · 12-17 서브 세션).  판정을 `out/judgments_before_readme.txt` 에 먼저 적고 (UTC 10:58:57), 실행 기록 README §14 · `v22/` · 커밋 본문은 그 뒤에 읽었다.  읽은 뒤 바뀐 판정은 1 건 = RC2-04 의 변이 생존 넷 → 셋 (M20 을 직접 탐침해 같은 동작으로 확인 · 보고 §5).
- **대상**: v2.2 = 임시 가지 끝 (본 가지에는 `d1e7727d8` – `aa6842c98` (다섯 커밋 · 양 끝 포함) 로 옮김 · patch-id 5/5 같음) ↔ v2.1 = `55fb4ba53`.
  - 파일 sha256 (v2.2 ↔ v2.1): 도구 `1ba3292b…` ↔ `22ca8ce1…` · 시험 `b870aa59…` ↔ `14fad4a9…` · 러너 `05cd57c5…` ↔ `8b2793d3…` · 블록 `3f03ccc2…` ↔ `9e811b8a…`.
  - 조수 사본의 이 네 파일 = 본 가지 `aa6842c98` · `55fb4ba53` 의 파일과 sha256 같음 (세션 대조 12-17).
- **보고** = 같은 폴더 REPORT.md (§1 항목 판정 · §2 정직 기록 회귀 없음 · §3 새 지적 RC2-01–04 · §4 변이 34 · §5 실행 기록 대조).
- **스크립트** = 같은 폴더 scripts (반례 하네스 14 · 변이 하네스 `mut_run.py` · 안의 scratch 경로는 그대로) · **출력** = 같은 폴더 out.
- **뺀 것**: 두 판 사본 (조수 폴더 copies · 65 MB).  보고 §6 의 `git archive` 경로를 `55fb4ba53` · `aa6842c98` 에서 풀면 위 네 파일은 같다.  동결 · 의존 16 + 등록 초안은 보고 §2 의 blob 대조 (17/17) 를 본다.

## 세션 직접 재현 (12-17 · 같은 사본 · Python 3.13 · 수치 스레드 1)

- 반례 하네스 12 개 × 두 판 + `cx_v22_m20probe` (v2.2) = rc 0 · stderr 0 B.
  - 하네스 = `cx_records` · `cx_suite` · `cx_env` · `cx_misc` · `cx_extra` · `cx_observer` · `cx_observer_loops` · `cx_v22_env2` · `cx_v22_comv` · `cx_v22_smoke` · `cx_v22_rc01_suite` · `cx_v22_chain`.
  - 24 출력 중 22 개와 탐침 출력 = out 과 바이트 같음.
- 다른 둘 = `cx_v22_chain` 두 판.  다시 돌린 출력에 한 줄이 더 있다:
  - `F4s_suite_kernel_sums_NaN_observed_finite_no_step_record` = 묶음 `3B0_R3_HOLD` · `--verify-out` rc 0 · 두 판 같음.
  - out 의 사본은 그 줄을 스크립트에 더하기 전에 저장한 것으로 보인다 [추정].  그 줄은 RC2-03 (나) 의 묶음 꼴이다.
  - 다시 돌린 출력 = 같은 폴더 rerun_cx_v22_chain_v21.txt · rerun_cx_v22_chain_v22.txt.
- 변이 하네스 다시 = `out/mutations_v22.json` 바이트 같음 (34 중 잡힘 30 · 생존 M14 · M15 · M17 · M20 · 대조 OK).  다른 것은 걸린 시간 줄뿐 (58.2 s ↔ 60.7 s).
- 가벼운 시험은 이번에 다시 돌리지 않았다 (v2.2 반입 때 본 가지 트리에서 89 OK · 건너뜀 1).  무거운 test_39 · r2 회귀는 돌리지 않았다 [미확인].
- 직접 확인한 핵심 줄 (두 판):
  - N1 이름 붙은 반례 B1a · B2a: v2.1 `3B0_R3_HOLD` · rc 0 → v2.2 `3B0_R3_TECH_HOLD` · rc 2.
  - RC2-01 (`cx_v22_rc01_suite`): 신호로 끊긴 팔 = v2.1 TECH_RESOURCE · `RERUN_ONCE` → v2.2 TECH_TOOL · `FIX_TOOL_NEW_PIN` (묶음은 두 판 TECH_HOLD).
  - RC2-02 (`cx_v22_chain` C1 · C2): ATTACHED 원판의 `separation_ke` · `separation_time` 반환 기록 = 두 판 TECH_ARM → 결정론 FAIL · 묶음 HOLD rc 0.  같은 원판의 `separation_step` · `separation_com_v` = v2.2 TECH_TOOL.
  - RC2-03 (`cx_v22_chain` F3–F5 · F4s · B6): 원인 기록 없는 합 NaN = 두 판 TECH_ARM → 결정론 FAIL · 묶음 HOLD rc 0.  대조 F6 (커널 `cum_D_c` 만 NaN · 정직 가능) = TECH_ARM.
- 등록 확인: 등록 초안 (`docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md`) L343 = TECH-자원 (`TIME_LIMIT` · 메모리 · 노드 중단 · 잡 취소) → 그 팔만 같은 입력으로 한 번 다시.  RC2-01 의 기대 (신호 = TECH-자원 · `RERUN_ONCE`) 와 맞다.

## 원장 (세션 판정 · Codex 재확인 전)

- N1 = `R3RC-P101` · `R3PA-P101` → 부분 → 재개방 (claimed_fixed_sha 유지).  이름 붙은 반례 (B1a · B1b · B1c · B2a · B2b · B3 · B4) 는 TECH_HOLD · rc 2 로 닫힘.  남은 칸 = `R3R2-P202` · `R3R2-P203`.
- 새 항목:
  - `R3R2-P201` (P2 · RC2-01) — 조수 등급 P3 (N3 선례) → 세션 P2: v2.2 가 만든 회귀이고, 등록 L343 의 정직한 흐름 (신호 = TECH-자원 · 한 번 다시) 을 막는다.
  - `R3R2-P202` (P2 · RC2-02) — 모 항목 N1 (P1) 의 부류지만 정직한 도구가 쓸 수 없는 기록으로만 닿는다 (커널 L1609–1616 · L1757–1781 · `separation_time` = 고정 dt 의 합).
  - `R3R2-P203` (P2 · RC2-03) — 같은 이유.  (다) 외톨이 `w_blade` 는 실행 README §14-5 6 의 경계로 이미 적혀 있다.
  - `R3R2-P301` (P3 · RC2-04) — 변이 생존 셋 (M14 · M15 · M17) = 시험 공백 · 도구 동작은 맞음.
- N2 · N4 · N5 · N6 · (e) = 닫힘 (내부 재확인 · 상태 claimed_fixed 그대로 · Codex 재확인 전).
- 처분 = ⬜ 1저자 (진행 기록 12-17 저녁 줄).
