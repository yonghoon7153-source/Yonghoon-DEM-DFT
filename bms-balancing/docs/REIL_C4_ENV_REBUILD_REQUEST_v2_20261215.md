# REIL C4-ENV 재구축 요청서 v2 — v1 + 새 실행기 · 하네스 (코드 결속) · 합성 시험 · 결정 기록 (요청 ID `REIL-C4ENV-REBUILD-v2`) · 2026-12-15

> 문서 · 코드 · 합성 시험만 · 재구축 실행 0. 이 문서는 어떤 실행의 승인도 아니다 — venv · 내려받기 · pip · 설치 · emit · check · 게이트 · precheck · 재구축 · 자료 복원 0. 실행은 이 문서
> (또는 검토 뒤의 판) 의 §3-7 문안 (v1) 과 원장의 승인 블록 (별도 커밋) 으로만 받는다.
> **읽는 순서:** 이 v2 의 §A–§D 가 v1 본문 (`docs/REIL_C4_ENV_REBUILD_REQUEST_v1_20261215.md` · 61,931 B · sha256 `eff01804d9f069e62e3e5e476f47e45bceb1e0439efb8b39ade548cd3a477de7` ·
> §0–§9) 보다 앞선다. v1 은 새 실행기의 보호 목록에 들어 있어 바뀌지 않는다. v1 본문의 줄임 (`SP₀` · `NS` · `NE` · `K` · `G` · `Pf` …) 을 그대로 쓴다.
> 근거: 원장 §183 (v1) · §184 (1저자 결정 D1–D9 · 코드 · 합성 시험 승인) · §185–§186 (구현 · 합성 시험 · 주 세션 재실행).

## §A v1 → v2 (v1 본문보다 앞섬)

| # | v1 | v2 | 까닭 · 근거 |
|---|---|---|---|
| A1 | S0 에서 "`SP₀` 없음 확인 → 한 단계 mkdir" | **하네스 precheck 가 처음 쓰기다** — 부모 있음 · `SP₀` 없음을 확인한 뒤 한 단계 mkdir · 아니면 rc 2 · 쓰기 0. S0 와 실행기 precheck 는 `SP₀` 가 진짜 폴더 (링크 아님) 이고 `c4env18r_outer` 만 있으며 `R` · E2 가 없을 것을 요구 | v1 §3-4 가 하네스 출력을 `SP₀` 아래에 두고 precheck 가 run 보다 먼저라, S0 때 `SP₀` 는 이미 있어야 한다 (구현 중 발견) |
| A2 | — | **precheck 가 실패해 `SP₀` 가 남으면 멈추고 1저자에게 묻는다.** 두 번째 precheck 는 거부된다 (`SP₀` 있음) · `SP₀` 를 지우거나 다시 시도하는 일은 따로 승인 · 자동 정리 0 | fail-closed · 경로 fallback 0 (D1) |
| A3 | 승인 블록의 고정 도구 sha 셋 (`K` · `Pf` · `G`) | **넷** — `K` `b7458055…` · `Pf` `408afc4b…` · `G` `ad0e38d5…` · `degradation-degeneracy/tools/env_profile.py` `83b0d8365d039d75050d087fe980ad7b64818686b699e5d06da1c0ad63148563` (실행기 `BLOCK_SHA_KEYS` :64 · :98) | 실행 경로에서 부르는 도구를 모두 결속 |
| A4 | 승인될 요청서 — 미정 | **이 v2** (`docs/REIL_C4_ENV_REBUILD_REQUEST_v2_20261215.md` — 실행기 `request_rel` :94). 검토로 다음 판이 나오면 실행기의 상수 · sha 를 다시 고정한다 | 11 월 선례 (v3 로 고정) |
| A5 | 보호 목록 (v1 §3-5 3) | v1 요청서 (`eff01804…`) 더함 · v3 합성 시험 폴더 = 보호 tree · 이 세대 근거 폴더 `evidence/reil_c4_env_rebuild_selftest_20261215/` = 감시 (요청 커밋 뒤 바뀌면 멈춤) | 근거 · 문서 결속 |
| A6 | S0 의 diff 기준 (11 월 = 10 월 실행기) | v3 실행기 대비 (`00_runner_vs_v3.diff`) | 직전 세대 |
| A7 | — | **W1 (새 발견 · v3 에도 있음):** precheck 의 `git status` 가 index stat 캐시를 다시 써 `.git` · `.git/index` 가 바뀐다 → git 을 `--no-optional-locks` 로 부른다 · 11 월 precheck 의 "쓰기 0" 은 이 캐시만큼은 엄밀히 0 이 아니었을 수 있다 [추론 · 내용 변화 0 · 원장 §185] | 재현 시험 R-W1 (v3 RED: changed = `.git` · `.git/index`) |
| A8 | V3-N2 = `git diff --cached` rc | `git status` 의 rc 까지 | 같은 종류의 무시 |
| A9 | V3-N1 = 낡은 주석 · `x` 모드 문구 | **모든 기록 파일을 x 모드로** (문구를 좁히는 대신 코드를 문구에 맞춤) | R-N1 (v3 RED: 미리 쓴 `10_porcelain_end.txt` 를 조용히 덮어쓰고 rc 0 커밋) |
| A10 | V3-N3 = sweep 키 · `prctl` argtypes | TERM / KILL 기록에 (pid · 시작 시각) 쌍 | R-N3a · R-N3b |
| A11 | 기록 이름 (v1 §3-3) | `09a_records_vs_nov.json` · `09c_probe_vs_seal.json` · `09d_env_gate.json` · `07_probe_diff/{README.txt · 07_probe_diff.json · files/}` | 구현 |
| A12 | S9d = 게이트 rc 0 | 게이트 보고의 `ok` true · 이름 있는 8 항목까지 · S7 · S8 직전에 `Pf` sha 다시 확인 · D5 = `K` 의 RECORD 밖 수 · `07_probe_diff` 는 S8 이 돌았고 `check OK` 가 아닐 때만 | 덧붙인 검사 |
| A13 | — | **원장 규칙:** 승인 울타리의 문자열을 승인 블록보다 먼저 원장에 쓰지 않는다 (실행기가 도입 커밋을 `git log -S` 로 찾는다) | 구현 |
| A14 | — | **보존 규칙:** E2 · E2_after · 이 세대 근거 폴더의 `-text` 를 바이트보다 먼저 커밋했다 (`49774730`) · S10 은 `git add -f` (실행기 :833 — 루트 `.gitignore` 의 `*.log` 에 걸리지 않음) | S10 의 blob = 디스크 대조 |

## §B 코드 · 합성 시험 결속

| 무엇 | 값 |
|---|---|
| 실행기 | `scripts/reil_c4_env_rebuild_run.py` — 954 줄 · sha256 `8f8262b7e928a092dbcd3410970cd231f1fa23150418f82249a671fde615e8f5` |
| 하네스 | `scripts/reil_c4_env_rebuild_harness.py` — 243 줄 · sha256 `19c3e75233fdeec8ffbfa124dbde3c34e892339af3f662dd24b9d0147f868ee8` |
| v3 대비 diff | 근거 폴더의 `rebuild_run_vs_v3.diff` · `rebuild_harness_vs_v3.diff` (+ `.meta.txt`) |
| 근거 폴더 | `evidence/reil_c4_env_rebuild_selftest_20261215/` — 하위 에이전트의 시험 파일 · 로그 · meta + `rerun_main_session/` (주 세션 재실행) |
| 재현 시험 (RED → GREEN) | v3 0 / 8 (이유마다 이름 · 예외 0) → 새 코드 8 / 8 — R-N1 · R-N2a–d · R-N3a · R-N3b · R-W1 (주 세션 재실행도 같음: v3 rc 1 · 0 / 8 · 새 rc 0 · 8 / 8) |
| 합성 시험 | 74 / 74 (주 세션 재실행 rc 0 · stderr 0 B · 93 s · 실행 전후 실제 저장소 `.git/index` · HEAD · 상태 불변 · `SP₀` 없음) |
| 변이 증명 | 하위 에이전트 66 / 66 (통제 74 / 74 · 변이 65 / 65 잡힘 · 살아남음 0) · 주 세션 재실행: rc 0 · 66 / 66 기대대로 (대조군 74 / 74 · 변이 65 / 65 잡힘 · stderr 0 B · 2 작업자 — `rerun_main_session/mutation_proof_runner.*`) |
| 변이가 덮지 않는 것 (근거 README) | v3 원래 목록 밖 · `add` 뒤 `diff --cached` rc 검사 · S8 probe diff 의 "check OK 뒤 시간 초과" 갈래 · NE / NS 없음 방어 갈래 · `restype` |
| 시험하지 못한 것 | S9a–S9d 에서 실제 도구 (`K` · `Pf` · `G`) 의 동작 (합성만 · 실행 뒤에야 관측) · 실제 PyPI · 네트워크 · 실제 `SP₀` 생성 · 실제 venv |

## §C 결정 기록 (원장 §184 — 1저자 "권고대로")

D1 = (A) 옛 경로 문자열 재현 (막히면 S0 에서 멈추고 다시 묻기 · 자동 전환 0 · (C) 고정 뿌리는 3 단계에서 다시 판단) · D2 = 새 실행기 · 하네스 세대 · D3 = 코드 + 합성 시험을 요청서와 함께 ·
D4 = 두 창 + Codex 용 오프라인 자료 · D5 = RECORD 밖 파일은 멈춤 · D6 = 재결속 기록 + S8 check 1 회 인정 (효력은 3 단계까지) · D7 = V3-N1–N3 고침 · D8 = 네트워크 사전 탐침 없음 ·
D9 = 근거 폴더 이름 (`evidence/reil_c4_env_rebuild_20261215/` · `…_after/` · `evidence/reil_c4_env_rebuild_selftest_20261215/`).

## §D 검토 질문 (v2 — v1 §8 의 Q1–Q8 에 더함 · 새 지적 ID `CE-`)

- Q9. §A 의 바뀐 점 — 특히 A1 (`SP₀` 를 만드는 곳) · A2 (precheck 실패 뒤의 규칙) · A3 (고정 도구 sha 넷) · A13 (원장의 울타리 문자열) — 이 맞는가?
- Q10. 실행기 · 하네스가 v1 §3 (절차 S0–S10) · §4 (판정 · 중지 조건 · 옵션 변경 0 장치) 를 그대로 구현하는가 (v3 대비 diff · 합성 시험 근거로)? 빠진 검사나 열린 (fail-open) 갈래가 있는가?
- Q11. 합성 시험 · 변이 증명의 범위가 충분한가 — §B 의 '덮지 않는 것' 이 실행 전에 막아야 할 틈인가?
- Q12. W1 (A7) 을 11 월 precheck 기록의 정오 (기록만 · 내용 변화 0) 로 남기는 처리가 맞는가?
- (v1 의 Q8 그대로 — 남는 지적이 작으면 조건부 수용 `ACCEPT_IF` 로 답할 수 있는가.)
