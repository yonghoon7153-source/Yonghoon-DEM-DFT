# 코팅 3B-0 r3 도구 v2 — 독립 사전 공격 리뷰 기록 (2026-12-17 · Codex 아님 · agy 아님)

- **무엇**: 인계 `docs/handoff_to_subsession_20261217.md` §3 · §6 의 다음 단계 — Codex 한 창 재확인 전 독립 사전 공격 (diff 만 · 보장마다 작은 반례).  독립 조수 하나 · 근거 = 비준 등록 v0.4 · v1 두 창 판정문 · 대조표 · 코드 diff · 고친 사람 설명 (v2 계획 · 실행 README §12 · 실행 폴더 `v2/`) 은 읽지 않음 · 대상 = 도구 v2 (`5e49b91a4`) · 시험 (`dc7c6889d`) · 작업 트리 `f45918319`.
- **결과**: **P1 1 · P2 2 · P3 6** — 전문 = `REPORT.md` (조수 원문 그대로) · 반례 스크립트 `scripts/` · 출력 `out/` · v1 두 창 프로브 재실행 `v1_probe_rerun/` · 변이 기록 `mut/` (변이 사본 트리 33 MB 는 넣지 않음).
- **세션 재현 (12-17)**: PA-P1-01 의 아홉 팔 판정을 세션이 직접 다시 돌림 (`scripts/cx_records3.py`) — R3 `P_bar_W` 기록 (저장값 유한 0.4900950242573405) → `3B0_R3_HOLD` (C 관문 · `DETERMINISTIC_TECH_ARM_REPEAT`) · R8 `n_attached` 기록 (저장값 0) → `3B0_R3_HOLD` (NEG 관문) · 둘 다 `--verify-out` rc 0 · 등록 기대 = `3B0_R3_TECH_HOLD` (§6-4 기록 결함 = TECH-도구 · FAIL 로 바꾸지 않음).  리포 루트에서 다시 돌리기 = `WT=$(pwd) python3 -I -B docs/reviews/coating_stage3b0_r3_v2_preattack_20261217/scripts/cx_records3.py` (합성 영수증 · 1 초 안 · MPM 0 걸음).
- **원장**: PA-P1-01 = `R3PA-P101` (P1) · PA-P2-01 / 02 = `R3PA-P201` / `R3PA-P202` (P2) · PA-P3-01–06 = `R3PA-P301`–`R3PA-P306` (P3) = open · 실행 우선 (11-16 Q2) = 알려진 한계 · 고칠지 (v2.1) = 1저자 Q1 (권고 = v2.1 로 P1 · P2 둘 + 쉬운 P3 셋을 시험 먼저 고친 뒤 고친 곳만 짧은 독립 재확인 → Codex 한 창 요청서 · 프롬프트).
- **못 본 것** (`REPORT.md` §0): 무거운 시험 (test_39) · Codex `mutant.py` · 실제 SLURM · 실제 서버 환경 바꿈.
