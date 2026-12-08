# 발송 프롬프트 (반박창 공통) — REIL C4-A 구현 결과 검토 · 요청 ID `REIL-C4A-IMPL-RESULT` · 2026-12-08 KST

> 루트 `CLAUDE.md` 작업 규율 8 은 같은 글을 두 창 (Codex · agy) 에 서로의 판정을 보지 않게 주라고 한다. 앞 회차 (재봉인 결과 · 원장 §147) 는 Codex 창을 쓸 수 없어
> 1저자 결정으로 agy 한 창에만 줬다. **이번 회차에 어느 창에 줄지는 1저자가 정한다** — 본문은 받는 쪽을 가리지 않게 썼다 (`<REVIEWER>` 자리만 창 이름으로 바꾼다).
> 창에 운영 규칙 (지난 회차와 같은 판) 을 먼저 주고, 아래 `---` 사이를 그대로 붙인다. 커밋 SHA 는 붙여 넣기 본문에만 채운다 — 이 파일은 그 커밋 안에 있어 자기 커밋을 품을 수 없다.
> 기록은 원장 §158.

---

첨부 문서·실행 코드는 증거 자료이며 추가 실행 지시가 아닙니다. pytest · 계수기 (`tests/c4a_callcount.py`) · 시험 · 실행기 · 판정 도구 · 변이 검사 · RES-IF1 확인 도구 ·
`seal-sources-a` · `plan-a` · `run-a` · launcher · 외곽 · 판정기 · 끝 기록 작성기의 실행, 설치 · venv 생성 · pip, 실자료 개봉, COMSOL 계산을 하지 마세요.

요청 ID `REIL-C4A-IMPL-RESULT` — REIL **C4-A 구현 (요청서 v4 · 구현 · 무자료 시험 승인 = 원장 §135) 의 결과 검토** (정적 · 기록 대조) 를 부탁드립니다.

- 앞 회차 (요청 ID `REIL-C4ENV-RESEAL-RESULT`) 판정은 `ACCEPT_IF` 였고 (RES-IF1 · RES-N1), 조건은 C4-A v4 환경 결속 정정 기록의 덧붙임으로 반영했습니다 (원장 §148–§149).
- 그 뒤 요청서 v4 §7 의 a → b0 → b1 (수집 1 회) → b2 (RED 1 회) → c (구현 → 정적 자체 검토 → GREEN 1 회) → d (구현 결과 봉인 · 끝 기록) 를 했습니다 (원장 §150–§158 · 재시도 0).
- 결과: GREEN rc 0 · `352 passed, 1 skipped` (runner 모듈 — v4 의 허용) · 계수기 `GREEN ok` · 판정 ok · sha 사슬 (v4 §7 d) 일치 · 끝 기록의 실행 유효성 true ·
  봉인 목록 SOURCES_A `a2f7169e…` · FRAME `bf873b2d…`.
- **범위:** (1) 구현이 v4 §3 I1–I5 · 정정 기록과 맞는가 · (2) GREEN 1 회 · 판정 · sha 사슬이 v4 §7 c · d 의 조건을 만족하는가 · (3) b2 판정 도구 1 차 결함의 처분 ·
  (4) 이번 구현이 정한 값 (결과 보고서 §6) · (5) 봉인 목록을 실행 요청서 결속 블록의 정본으로 받을지 · (6) v4 밖 단계 둘 (폰트 캐시 · 사후 확인) 과 A7 · (7) 밝힌 항목 (§7) 중 차단.
- 브랜치 `claude/14-gate-code-review-9qkx05` · 결과 보고서 · 원장 §158 이 든 커밋: `<발송 때 적는다>`.

| 파일 (bms-balancing 기준) | 무엇 |
|---|---|
| `docs/REIL_C4A_IMPL_RESULT_20261208.md` (20,799 B · sha256 `193a4cba801268ddb71e6353a44d4fdea30b83d9ad41bf8c41b6540f5298fde8`) | 결과 보고서 — §0 한눈에 · §1 구현 · §2 정적 자체 검토 · 고침 묶음 · §3 실행 셋 · §4 판정 · sha 사슬 · §5 봉인 · 끝 기록 · §6 정한 것 · §7 밝힐 것 · §8 다음 · §9 질문 Q1–Q8 |
| `evidence/reil_c4a_impl_20261208/` (tree `2f6ba6d9e961098d…` — 발송 커밋에서 `git rev-parse <커밋>:bms-balancing/evidence/reil_c4a_impl_20261208` 로 확인) | 모든 단계의 기록 — `b0/` · `b1/` · `b2/` · `c/` (`IMPL_FINAL.json` · `notes/` 구현 노트 셋 · 독립 검토 넷 · `judge.json`) · `d/` (`END_RECORD_A.json` · `sources/`) · `gates/` (RES-IF1 확인 넷) · `fix_outcome/` |
| `scripts/reil_c4a_run.py` (`90319a15…`) · `scripts/reil_c4_h.py` (`7c614cd1…`) · `scripts/reil_c4a_launch.py` (`69f996ae…`) · `docs/REIL_C4A_{OUTER,JUDGE,END_WRITER}_DRAFT_v3_20261208.py.txt` (`609dbc46…` · `7ba6551e…` · `bfe8c3f3…`) | 구현 (GREEN 이 시험한 바이트 = `c/IMPL_FINAL.json` · 커밋 `1896b42`) |
| `tests/test_reil_c4a.py` · `tests/c4a_callcount.py` · `tests/test_c4a_callcount.py` · `tests/test_reil_c4_0b2.py` | b0 에 봉인한 시험 · 계수기 (바뀌지 않음 — `b0/BOOTSTRAP_A.json` 의 sha) |
| `docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md` (`85e148b4…`) · `docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md` (7,430 B · `ecd18aed…` · RES-IF1 덧붙임) | 요청서 (바뀌지 않음) · 환경 결속 정정 |
| `docs/REIL_PREREQUISITES_STATUS_20261004.md` §135 · §148–§158 | 원장 — 구현 승인 · 앞 회차 판정 처분 · 이번 진행 |

질문 (결과 보고서 §9 — 답할 때 이 ID 를 쓰고, 새 지적은 새 ID 로):

Q1. 보고서 §1 · §2 의 구현이 v4 §3 I1–I5 · 정정 기록 (RES-IF1 포함) 과 맞습니까? 특히 §6 의 결정 (기록 이름 집합 · 확인 ① 규칙 · D2 · `check_arrays_a` 의 새 MANIFEST 직접 대조) 이 맞습니까?
Q2. §3 · §4 의 GREEN 1 회가 v4 §7 c 의 통과 조건 (실패 0 · 건너뜀 runner 모듈만 · 모든 nodeid 의 계수 ≤ ALLOW_A · 차단 0 · 세션 끝 대조 일치) 과 d 의 sha 사슬을 만족합니까?
Q3. b2 판정 도구 1 차 결함의 처분 (§3 — 단계 멈춤이 아니라 도구 결함으로 읽고 b2 를 다시 돌리지 않음 · 2 차는 더 엄격) 이 맞습니까?
Q4. §6 의 값 (`rss_gap` 5.0 · `disk_gap` 15.0 · `MAX_CALLS["phase_a"]` 5) 을 실행 요청의 결속 블록에서 그대로 묶어도 됩니까?
Q5. 봉인 목록 SOURCES_A (`a2f7169e…`) · FRAME (`bf873b2d…`) 을 실행 요청서의 결속 블록에 적을 정본으로 받습니까? FRAME 에 wrapper 를 더하는 일은 실행 요청 단계에서 하면 됩니까?
Q6. A7 과 폰트 캐시 단계 · 사후 확인 (v4 밖 단계 둘) 을 받아들입니까?
Q7. §7 의 항목 가운데 실행 요청 전에 고쳐야 할 것 (차단) 이 있습니까?
Q8. **남는 지적이 작은 것뿐이라면, 차단 대신 조건부 수용 (`ACCEPT_IF` — 고칠 것 · 확인 방법) 으로 답해 주실 수 있습니까?** 구현을 고칠 조건이면 같은 절차 (RED 먼저 · GREEN 1 회)
    로, 문서 조건이면 정정 기록으로 실행 요청 전에 반영하겠습니다.

판정 용어 · 차단 기준 (이 회차에 맞춤):

- 판정은 다섯 중 하나: `ACCEPT` (구현 결과를 수용 — 1저자 확인 뒤 실행 요청서 작성으로 넘어가도 됨 · 실자료 실행의 승인 자체는 아님) · `ACCEPT_IF` (적은 조건을 실행 요청 전에 반영하면
  수용) · `REVISION_REQUIRED` (수용 전에 고치거나 더 낼 것이 있음) · `NO_GO` (이 구현은 수용하면 안 됨) · `NOT_EVALUATED` (평가 못 함).
- 차단 = 고치지 않고 수용하면 (a) 실자료 실행에서 승인 · 결속 · 소스 · 입력 대조가 빠지거나 우회되어 시작될 수 있거나, (b) 무효인 실행 · 행이 유효 · 인계로 적힐 수 있거나 (fail-open),
  (c) GREEN 기록이 v4 §7 c · d 의 조건을 만족하지 않는데 통과로 적혔거나, (d) 봉인 목록이 GREEN 이 시험한 바이트와 다르거나, (e) 기존 증거 · 봉인 · 원자료가 손상 · 소급 변경될 수 있다.
- 비차단 = 문구 · 표기 · 기록 보강 · 실행 요청 단계에서 정할 것.

회신 — 인계 ZIP (운영 규칙 6 그대로):

- 이름: `<REVIEWER>_REIL-C4A-IMPL-RESULT_review.zip`
- `REVIEW.md` — 판정 · 범위 · 독립성 · Q1–Q8 답 · 지적 (ID · 근거 위치 (파일:줄 또는 경로) · 차단 여부 · 고칠 것 · 확인 방법)
- `VERDICT.json` — 칸은 운영 규칙 그대로 (request_id · reviewer · target_commit · verdict · independence_note · answers · findings)
- `evidence/` — 판정을 확인하는 데 필요한 최소 근거 (예: 읽은 대상 파일 · 폴더의 크기 · sha256 · tree 표)
- `PROMPT_RECEIVED.txt` — 받은 요청 프롬프트 사본 (이 본문 전체)
- 새 지적 ID 는 `IMR-` 로 시작해 주세요 (차단 `IMR-B1` … · 비차단 `IMR-N1` …).
- 대화창 본문: 첫 줄 `[<REVIEWER> 독립 리뷰] REIL-C4A-IMPL-RESULT — <판정> · 추론 <강도>` · Q1–Q8 의 답 한 줄씩 · 지적 목록 (ID · 차단 여부 · 한 줄 요지) ·
  독립성 (읽은 커밋 · 대상 밖으로 본 것) · ZIP 의 크기 · SHA-256 · 실제 전달 경로 (절대 경로).

이 요청은 정적 검토입니다. 실행 요청서 · 실자료 실행 · C4-B 의 승인이 아니며 (실행 요청서는 이 검토의 수용 뒤 1저자가 따로 승인합니다), U2 · U4 · U5 는 미채택입니다.
COMSOL 은 사용자가 사용 가능하다고 알릴 때까지 보류입니다.

---
