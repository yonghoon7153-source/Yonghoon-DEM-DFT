# 코팅 r3 도구 v2.3 독립 재확인 — 증거 (12-17 · 개발 자료 · 판정 아님)

- **누가**: 독립 조수 (Codex 아님 · agy 아님 · 12-17 서브 세션).  판정을 `out/judgments_before_readme.txt` 에 먼저 적고 (UTC 14:00:10Z), 실행 README §15 · `v23/` · 커밋 본문은 그 뒤에 읽었다.  읽은 뒤 바뀐 것 = 보고 §5 끝 (A2 · A3 을 README §15-5 3 (다) 의 정직 시각으로 다시 분류 · 단계 calls 합 제안을 {n−1, n} 으로 · RC3-02 · RC3-04 를 새로 더함).
  - 알림 (보고 머리): 13:59Z 무렵 동결 대조용 `git diff --name-only` 출력에 `v23/` 아래 파일 이름이 보였다 (내용은 열지 않음).
- **대상**: v2.3 = 본 가지 `117be3532` (도구 sha256 `376d6dc4…`) ↔ v2.2 = `2c36dde3c` (`1ba3292b…`).  재확인 작업 트리 = `117be3532` (세션 기록 커밋 `6216406b6` 이전).
- **결론 (보고 머리)**: v2.3 이 새로 만든 결함 = P1 0 · P2 0 · P3 3 (RC3-01 · RC3-02 · RC3-04) + v1 부터 있던 P3 하나 (RC3-03 = 실행 README §15-5 2 · README 를 읽기 전 따로 찾음).  RC2-01 = 정직 꼴 닫힘 · 면제가 넓음 (RC3-01) · RC2-02 = 닫힘 · 정직 회귀 0 · RC2-03 = 변화 없음 (알려진 한계) · RC2-04 = 닫힘.
- **보고** = 같은 폴더 `REPORT.md` (반입 때 짧은 경로 `v23/…` 열한 곳에 리포 경로 앞머리만 붙임 · 뜻 무변경 · 받은 그대로의 sha256 `e0c24ee962c65ee9e1bdc96d4790aaa7a27d13c0212f6ff5e7fd4705e32f9402` · §1 항목 판정 · §2 정직 기록 · 바이트 · 동결 · §3 새 지적 · §4 변이 · §5 실행 기록 대조 · §6 명령) · **스크립트** = 같은 폴더 `scripts/` (반례 하네스 15 · 변이 `mut_run.py` · `extra_mut_timing.py` · 안의 scratch 경로는 그대로 · v2.2 재확인 반입과 같은 처리) · **출력** = 같은 폴더 `out/`.
- **뺀 것**: 두 판 사본 (조수 폴더 copies · 68 MB).  보고 §6 의 `git archive` 를 `2c36dde3c` · `117be3532` 와 `docs/reviews/coating_stage3b0_r3_run_20261216/v23/recheck_rerun/paths.txt` 의 12 경로로 풀면 같다.
- **RC3-04 대응 (커밋 표기)**: `docs/reviews/coating_stage3b0_r3_run_20261216/v23/checks/frozen_blob_compare_v23.txt` 2 줄의 "HEAD at the time = 59b2e2be2" 는 고친 조수의 임시 가지 커밋이다 — 본 가지에서는 `c473c8820` (같은 변경 · `cherry-pick -x` · 그 커밋 본문 끝 줄이 옛 번호를 가리킴).  증거 파일은 만들어진 그대로 둔다.  실행 README §15 머리와 `docs/reviews/coating_stage3b0_r3_run_20261216/v23/recheck_rerun/README.md` 의 옛 번호는 세션 기록 커밋 `6216406b6` 에서 이미 본 가지 번호로 고쳤다 (이 재확인의 작업 트리는 그 전 핀).  `docs/reviews/coating_stage3b0_r3_run_20261216/v23/session_verify_20261217.md` 의 임시 가지 번호에는 대응 괄호를 더했다 (paths.txt 12 경로 blob = 본 가지 `117be3532` 와 같음 · 세션 대조).

## 세션 직접 재현 (12-17 · 조수 사본 그대로 · Python 3.13 · 수치 스레드 1 · `python3 -B`)

- 하네스 셋 × 두 판 (`cx_v23_attack` · `cx_v23_pinch_pair` · `cx_v22_rc01_suite`) = 6/6 rc 0 · stderr 0 B · `out/` 과 바이트 같음.
- RC3-01 핵심 줄 (`cx_v23_attack`): 정직 실행이 낼 수 없는 꼴 A1 (PRE_STEP + 호출 수 61645) · A4 (자리 어긋남) · B1 · B2 (호출 수 없음 · −1 · 10^13) · B4 (호출 수 위조) = v2.2 `TECH_TOOL` · `FIX_TOOL_NEW_PIN` → v2.3 `TECH_RESOURCE` · `RERUN_ONCE`.  정직 대조 A0 (IN_STEP · steps_done = 호출 수) · A7 (`KeyboardInterrupt`) · C2 (외톨이 `w_blade` +inf + 유한 합) · D0 (잘린 최대의 ULP 비) = v2.3 `TECH_RESOURCE` (맞음).  B3 (호출 수 형 틀림) = 두 판 `TECH_TOOL` (`OBSERVER_INT_TYPE`).
- 나머지 (하네스 12 · 변이 · 가벼운 시험 · 시험 먼저 · 동결 대조) 는 다시 돌리지 않았다 — 조수 보고 §2 · §4 의 숫자 (하네스 13 출력 = 고친 사람 출력 13/13 바이트 같음 · 변이 M01–M34 33/34 · M35–M54 20/20 · 가벼운 시험 95 OK · 건너뜀 1 · 하위 실패 24) 는 [조수 보고].

## 원장 (세션 판정 · Codex 재확인 전)

- 새 항목: `R3R3-P201` (RC3-01 · **P2** — 조수 등급 P3 · 세션 P2: 등록 L350 (모순 → TECH-도구) 단계를 건너뛰는 부류이고 `R3R2-P201` 의 거울 · 틀린 숫자는 통과하지 않음) · `R3R3-P301` (RC3-02 · P3 · 시험 공백) · `R3R3-P302` (RC3-04 · P3 · claimed_fixed `6216406b6` + 이 반입의 대응 줄).
- RC3-03 = 기존 `R3FX-P301` (note 에 따로 찾음을 더함).  `R3R2-P201` · `P202` · `P203` · `P301` note 에 이 재확인 결과를 더함 (상태 그대로).
- 처분 (세션 · 1저자 12-17 계획 'v2.3 → 짧은 재확인 → Codex 한 창' 대로): 새 P1 0 → Codex 한 창 요청 (v2.3 + 알려진 한계 · 해석 질문) · `R3R3-P201` · `P301` 고침은 Codex 판정과 함께 한 묶음 (v2.4).
