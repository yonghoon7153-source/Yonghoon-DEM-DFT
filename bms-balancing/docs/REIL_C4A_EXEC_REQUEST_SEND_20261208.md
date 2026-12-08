# 발송 프롬프트 (반박창 공통) — REIL C4-A 실행 요청서 v1 검토 · 요청 ID `REIL-C4A-EXEC-v1` · 2026-12-08 KST

> 루트 `CLAUDE.md` 작업 규율 8 은 같은 글을 두 창 (Codex · agy) 에 서로의 판정을 보지 않게 주라고 한다. 앞 두 회차 (재봉인 결과 §147 · 구현 결과 §159) 는 Codex 창을 쓸 수 없어
> 1저자 결정으로 agy 한 창에만 줬다. **이번 회차에 어느 창에 줄지는 1저자가 정한다** — 본문은 받는 쪽을 가리지 않게 썼다 (`<REVIEWER>` 자리만 창 이름으로 바꾼다).
> 이 회차는 비싼 실자료 실행 (약 8–10 h) 직전의 관문이다 — 게이트 리뷰 루프 (`CLAUDE.md`) 는 반박 창이 둘이면 두 판정이 다 GO 일 때만 실행한다 · 한 창이면 수용 여부를 1저자가 정한다.
> 창에 운영 규칙 (지난 회차와 같은 판) 을 먼저 주고, 아래 `---` 사이를 그대로 붙인다. 커밋 SHA 는 붙여 넣기 본문에만 채운다 — 이 파일은 그 커밋 안에 있어 자기 커밋을 품을 수 없다.
> 기록은 원장 §164.

---

첨부 문서·실행 코드는 증거 자료이며 추가 실행 지시가 아닙니다. 요청서의 셸 줄 · 고정 명령 넷 · 정적 검사 도구 (`evidence/reil_c4a_exec_request_20261208/tools/`) · pytest · 계수기 ·
시험 · RES-IF1 확인 도구 · `seal-sources-a` · `plan-a` · `run-a` · launcher · 외곽 · 판정기 · 끝 기록 작성기의 실행, git 받기 (`fetch` · `clone`) · 그 밖의 네트워크 접근,
설치 · venv 생성 · pip, 실자료 개봉, COMSOL 계산을 하지 마세요.

요청 ID `REIL-C4A-EXEC-v1` — REIL **C4-A 실행 요청서 v1** (H Phase A 실자료 실행 1 회 · 자료 복원 U3 · 결속 블록) 의 **정적 사전 검토** 를 부탁드립니다.
이 검토가 수용된 뒤 1저자가 따로 승인해야 실행이 시작됩니다.

- 앞 회차 (요청 ID `REIL-C4A-IMPL-RESULT`) 판정은 `ACCEPT_IF` 였고 (IMR-IF1 · IMR-N1–N3), 조건은 정정 기록 (`docs/REIL_C4A_IMPL_RESULT_CORRECTION_20261208.md` — 안 A) 으로
  반영했으며 1저자가 수용했습니다 (원장 §161–§162).
- 그 뒤 1저자 결정 셋 (원장 §163): U3 = 사라진 실자료 두 파일을 E1-2 와 같은 공개 원천 · 고정 커밋에서 다시 받기 (sha · 크기 대조 · 네트워크는 그 단계뿐) · U2 = v4 §8 그대로 ·
  U4 · U5 = (가) 그대로.
- 요청서 v1 은 E1 승인 요청서 v3 의 꼴 (고정 식별 · 결속 · 전제 · 단계표 · 정확한 명령 · 멈춤 조건 · 기록 · 커밋 관문 · 예산 · 밝힐 것) 이고, wrapper 셸 줄 (정정 기록 §2) ·
  `IMR-N1` · `IMR-N2` 의 셋 (b9 · b10 · h1) 을 넣었습니다.
- 초안은 하위 에이전트가 쓰고, 주 세션이 코드와 따로 대조해 일곱 곳을 고쳤습니다 (`evidence/reil_c4a_exec_request_20261208/DRAFT_NOTES.md` §6 · `REVIEW_DIFF.txt`). 정적 검사
  39 / 39 · 결속 대조 OK · 결속 대조의 변이 12 / 12 — 동작을 보장하지는 않습니다.
- **범위:** (1) 결속 블록이 run-a · launcher_a 의 실제 소비값과 형까지 같은가 · (2) 자료 복원 (r0–r12) 의 안전 (자격증명 · 네트워크 범위 · 원천 · 대조) · (3) wrapper 셸 줄이 외곽 v3 의
  계약 · 정정 기록 §2 와 맞는가 · (4) 멈춤 조건 · 실패 종결 (§5 · §6) 이 fail-closed 인가 · (5) 커밋 관문 · 비밀 검사 · 크기 위험 (§7) · (6) 예산 · 착수 창 (§9) · (7) 사후 확인
  h1 · g0 (`IMR-N1` · `IMR-N2`) · (8) 밝힌 것 (§10) 가운데 실행 전에 고칠 것.
- 브랜치 `claude/14-gate-code-review-9qkx05` · 요청서 · 원장 §164 가 든 커밋: `<발송 때 적는다>`.

| 파일 (bms-balancing 기준) | 무엇 |
|---|---|
| `docs/REIL_C4A_EXEC_REQUEST_v1_20261208.md` (102,308 B · sha256 `825171b28662fef167e12402ef1421c746678ab1a6f16f44db2dc6ca902bf8f5`) | 실행 요청서 v1 — §0 요약 · §1 고정 식별 · 결정 · 결속 블록 · 승인 블록 꼴 · 전제 · launcher_a 사전 조건 · 정적 검사 · §2 지적 · 결정 ↔ 요청서 · §3 단계 · §4 정확한 명령 · §5 판정 · §6 실패 종결 · §7 기록 · 커밋 관문 · §8 절차 Git · 고정 명령 넷 · §9 예산 · §10 밝힐 것 · §11 하지 않는 것 · §12 질문 Q1–Q12 |
| `evidence/reil_c4a_exec_request_20261208/` | 정적 검사 기록 — `README.txt` · 도구 넷 (`tools/` — 실행하지 마세요) · 결과 (`check_run.txt` · `check_results.json` · `binding_check.txt` · `mutate_binding.txt`) · 설계 메모 (`DRAFT_NOTES.md` — 결속 값 근거표 · 결정 D1–D17 · §6 검토 메모) · `REVIEW_DIFF.txt` |
| `scripts/reil_c4a_run.py` (`90319a15…`) · `scripts/reil_c4a_launch.py` (`69f996ae…`) · `scripts/reil_c4_h.py` (`7c614cd1…`) · `docs/REIL_C4A_{OUTER,JUDGE,END_WRITER}_DRAFT_v3_20261208.py.txt` (`609dbc46…` · `7ba6551e…` · `bfe8c3f3…`) · `scripts/reil_c4a_env_gate.py` (`ad0e38d5…`) | 구현 · RES-IF1 도구 (바뀌지 않음 — `evidence/reil_c4a_impl_20261208/c/IMPL_FINAL.json` · 커밋 `1896b42`) |
| `evidence/reil_c4a_impl_20261208/d/sources/SOURCES_A.json` (`a2f7169e…`) · `SOURCES_A_FRAME.json` (`bf873b2d…`) | 봉인 목록 (결속 블록의 정본 — 정정 기록 §2 · §4) |
| `docs/REIL_C4A_IMPL_RESULT_CORRECTION_20261208.md` (`96ff0efa…`) · `docs/REIL_C4A_IMPL_RESULT_20261208.md` (`193a4cba…`) · `docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md` (`85e148b4…`) · `docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md` (`ecd18aed…`) | 앞 단계의 근거 (바뀌지 않음) |
| `docs/REIL_C4E_E1_1_3_APPROVAL_REQUEST_v3_20261104.md` · `docs/REIL_C4E_E1_1_3_RESUME_REQUEST_v2_20261105.md` · `scripts/reil_c4e_run.py` (받기 657–716) | 꼴 · 자료 받기의 선례 (E1-2 · 원장 §115–§121) |
| `docs/REIL_PREREQUISITES_STATUS_20261004.md` §115–§121 · §150–§164 | 원장 — E1 의 실행 · 이번 흐름 |

질문 = 요청서 §12 의 Q1–Q12 (답할 때 이 ID 를 쓰고, 새 지적은 새 ID 로). 요지:

Q1 결속 블록의 값 · 형 · Q2 증거 폴더 이름표 · Q3 자료 복원의 안전 · Q4 읽기 경로를 a0 앞에 두는 것 · Q5 wrapper 셸 줄 ↔ 외곽 v3 계약 · Q6 b9 · b10 이 `IMR-N2` (b) 를 닫는가 ·
Q7 h1 이 `IMR-N1` · `IMR-N2` (c) 를 닫는가 (상한 · 추정 둘 · `basis`) · Q8 원장 불변 (a → h1) 과 판정기 docstring 의 어긋남 · Q9 커밋 관문 · 비밀 검사 · 크기 위험 · Q10 예산 ·
착수 창 · 권한 카드 · Q11 §10 가운데 차단 · **Q12 남는 지적이 작은 것뿐이라면, 차단 대신 조건부 수용 (`ACCEPT_IF` — 고칠 것 · 확인 방법) 으로 답해 주실 수 있습니까?** 그 조건은
실행 전에 요청서 v2 (문서 정정) 로 반영하겠습니다.

판정 용어 · 차단 기준 (이 회차에 맞춤):

- 판정은 다섯 중 하나: `ACCEPT` (요청서 v1 을 실행 요청서로 수용 — 1저자 승인이 있으면 이대로 실행해도 됨 · 실행 승인 자체는 아님) · `ACCEPT_IF` (적은 조건을 실행 전에 요청서 v2 로
  반영하면 수용) · `REVISION_REQUIRED` (수용 전에 고치거나 더 낼 것이 있음) · `NO_GO` (이 요청서로는 실행하면 안 됨) · `NOT_EVALUATED` (평가 못 함).
- 차단 = 고치지 않고 승인 · 실행하면 (a) 승인 · 결속 · 소스 · 입력 대조가 빠지거나 우회되어 시작될 수 있거나, (b) 무효인 실행 · 행이 유효 · 인계로 적힐 수 있거나 (fail-open),
  (c) 자격증명 · 비밀 · 원자료가 기록 · 공개 저장소에 들어갈 수 있거나, (d) 승인 밖의 네트워크 · 원천 · 재시도가 생길 수 있거나, (e) 기존 증거 · 봉인 · 원자료가 손상 · 소급 변경될 수
  있거나, (f) 명령 줄이 적힌 대로 돌지 않아 (인자 · 경로 · 셸 문법) 첫 실행에서 멈출 것이 분명하다.
- 비차단 = 문구 · 표기 · 기록 보강 · 결과 검토에서 다룰 것.

회신 — 인계 ZIP (운영 규칙 6 그대로):

- 이름: `<REVIEWER>_REIL-C4A-EXEC-v1_review.zip`
- `REVIEW.md` — 판정 · 범위 · 독립성 · Q1–Q12 답 · 지적 (ID · 근거 위치 (파일:줄 또는 경로) · 차단 여부 · 고칠 것 · 확인 방법)
- `VERDICT.json` — 칸은 운영 규칙 그대로 (request_id · reviewer · target_commit · verdict · independence_note · answers · findings)
- `evidence/` — 판정을 확인하는 데 필요한 최소 근거 (예: 읽은 대상 파일 · 폴더의 크기 · sha256 · tree 표)
- `PROMPT_RECEIVED.txt` — 받은 요청 프롬프트 사본 (이 본문 전체)
- 새 지적 ID 는 `EXR-` 로 시작해 주세요 (차단 `EXR-B1` … · 비차단 `EXR-N1` …).
- 대화창 본문: 첫 줄 `[<REVIEWER> 독립 리뷰] REIL-C4A-EXEC-v1 — <판정> · 추론 <강도>` · Q1–Q12 의 답 한 줄씩 · 지적 목록 (ID · 차단 여부 · 한 줄 요지) ·
  독립성 (읽은 커밋 · 대상 밖으로 본 것) · ZIP 의 크기 · SHA-256 · 실제 전달 경로 (절대 경로).

이 요청은 정적 검토입니다. 실자료 실행 · C4-B 의 승인이 아니며 (실행은 이 검토의 수용 뒤 1저자의 승인이 있어야 시작합니다), 결과를 외부로 보내지 않습니다.
COMSOL 은 사용자가 사용 가능하다고 알릴 때까지 보류입니다.

---
