# REIL C4-A 구현 결과 — 정정 기록 (결과 검토 `IMR-IF1` · 안 A) · 2026-12-08

> 근거: 결과 검토 `REIL-C4A-IMPL-RESULT` 의 agy 회신 (`[agy · 대조 중]` `ACCEPT_IF` · 조건 `IMR-IF1` · 보존 `reviews/review_reil_c4a_impl_result_20261208/agy/`) ·
> 대조 원장 §161 · 1저자 원문 "권고대로" (원장 §162).
> 정정 대상: 결과 보고서 `docs/REIL_C4A_IMPL_RESULT_20261208.md` (20,799 B · sha256 `193a4cba801268ddb71e6353a44d4fdea30b83d9ad41bf8c41b6540f5298fde8`) — **보고서 바이트는 그대로 둔다**
> (검토자가 읽은 바이트). 이 기록이 아래 자리를 바로잡는다. 구현 · 시험 · 봉인 목록의 변경은 0 이다 (코드 · 재시험 · 재봉인 0).

## 1. 정정 — 보고서의 자리 → 바른 내용

| 보고서 자리 | 원문 | 정정 |
|---|---|---|
| §7 "실행 요청 단계로 넘기는 것" (119–120 행) | "… `00_overall.json` … 을 읽는다 — 쓰는 쪽 (wrapper) 은 이 구현 범위 밖이고 아직 없다 · FRAME 은 넷 (v4 §4-1 의 wrapper 는 아직 없음) …" | FRAME 은 넷으로 **확정**이다. wrapper 는 파일이 아니다 — E1 의 선례대로 **실행 요청서의 셸 줄이 wrapper** 다 (launcher `scripts/reil_c4a_launch.py` 73 행 주석 "wrapper 는 파일이 없다 (E1 의 선례 = 띄우는 셸 줄) · 넷 그대로" · E1 승인 요청서 v3 `docs/REIL_C4E_E1_1_3_APPROVAL_REQUEST_v3_20261104.md` 143 · 146 · 157 · 164 행). `00_overall.json` 은 그 셸 줄이 쓴다 (아래 2). |
| §8 "다음" (141 행) | "… U2 선택 · wrapper 와 `00_overall.json` · …" | "U2 선택 · wrapper 셸 줄 (`00_overall.json` 쓰기 · 복사본 배치 · 외곽을 띄우는 줄) · …" — 파일을 더하는 일이 아니다. |
| §9 Q5 (149 행) | "… FRAME 에 wrapper 를 더하는 일은 실행 요청 단계에서 하면 됩니까?" | 질문의 전제가 틀렸다. FRAME 에 wrapper 를 더하지 않는다 — 더하면 launcher (77–78 · 230–232 · 832–839) · 외곽 v3 (82–83 · 237–238) · 판정기 v3 (94–95 · 312–315) 가 경로 집합의 정확 일치에서 시작을 거부하고, `FRAME_RELPATHS` 를 고치면 GREEN 이 시험한 바이트 (`c/IMPL_FINAL.json`) 와 달라진다. |

## 2. FRAME · wrapper 계약 (안 A — 실행 요청서가 따를 것)

1. **SOURCES_A_FRAME 정본** = `evidence/reil_c4a_impl_20261208/d/sources/SOURCES_A_FRAME.json`
   (`bf873b2d158de2fa224fe4b06bb9734ae54ea16c42db027e5e02999082404278` · 4 파일 — launcher `69f996ae…` · 외곽 v3 `609dbc46…` · 판정기 v3 `7ba6551e…` · 끝 기록 작성기 v3 `bfe8c3f3…`).
   실행 요청서의 `c4a-binding` 블록 `sources_a_frame` 은 이 목록의 path · sha256 을 그대로 묶는다. SOURCES_A 정본 = `d/sources/SOURCES_A.json` (`a2f7169e5b3eb789d20b8b9878bd776826d87f83fa1b45c512f70ce3d3c5953e`).
2. **wrapper = 실행 요청서의 셸 줄** (E1 승인 요청서 v3 의 b7 · c1 / e1 / f1 꼴). 파일이 아니므로 FRAME 에 없고, 그 신원은 실행 요청서 본문이 준다 (승인 § 의 `c4a-approval` 블록이 그 요청서의
   sha256 을 묶는다).
3. **셸 줄이 쓰는 `00_overall.json`** (외곽 v3 14–15 · 195–202 행의 계약 · 배타 쓰기 `set -C`):
   `{"kind": "REIL_C4A_OVERALL", "section": "§N", "T_a": <정수>, "T_end": <T_a + 36,000>, "R": 1800, "execution_request": {"path": <절대>, "sha256": …},
   "sources_a": {"path": <절대>, "sha256": …}, "sources_a_frame": {"path": <절대>, "sha256": …}}`.
4. **복사본** — 증거 폴더의 `00_outer.py` · `00_judge.py` · `00_end_writer.py` 는 FRAME 의 v3 초안 바이트 그대로 (외곽 v3 85–86 행 `FRAME_COPIES` 가 대조) · 배치 순서 · 시작 조건
   (`시작 + 감시 여유 ≤ T_end − R`) · 외곽을 띄우는 줄 (`setsid nohup /usr/bin/python3.11 -I <E>/00_outer.py start phase_a <E> §N …`) 은 실행 요청서에서 고정한다.
5. 코드 · 시험 · 재봉인 0 — GREEN 이 시험한 바이트와 봉인 목록 둘은 그대로다.

## 3. 비차단 지적 (기록 — 고치지 않음)

- **`IMR-N1` (판정기 v3 의 방어 심화):** `phase_a.section_unchanged` 가 HEADER · IDENTITY 의 `section_sha256` 을 한 목록으로 모아 한쪽 키가 없어도 다른 쪽이 맞으면 통과한다 ·
  `phase_a.validity_separate` 는 형만 본다 · `phase_a.handoff` 는 `phase_a_complete` 를 참으로 둔다 · T15 에 phase_a 양성 fixture 가 없다 (run-a + launcher 사슬은 fail-closed).
  → 실자료 사후 검토에서 `END_RECORD.validity.valid` · HEADER · IDENTITY **양쪽**의 `section_sha256` · STORE_A 의 완료 기록을 함께 확인한다 · 판정기 개정 때 셋을 보강한다.
- **`IMR-N2` (실행 요청서에 명시할 것):** U2 ↔ `TIMES_S` · `ALLOW_S["phase_a"]` · `TOTAL_S_A` · `MAX_CALLS["phase_a"]` (v4 §8 의 28,800 s 안이 아니면 구현 정정 · 재봉인) ·
  실자료 단계 직전 RES-IF1 확인 1 회 + `SP/c4e1/data` 연속성 확인 · `t_a0 − S0 ≤ 300 s` 의 사후 교차 확인 (외곽의 시작 기록 · launch_epoch ↔ `run/HEADER.json`).
- **`IMR-N3`:** 결과 보고서 §7 의 경계 항목 기록 보존.

## 4. 수용 (1저자 · 원장 §162)

- 1저자 원문 "권고대로" — `IMR-IF1` 안 A 와, agy 한 창의 판정 (`[agy · 대조 중]` · 규율 8) 으로 구현 결과를 수용한다: 구현 (`c/IMPL_FINAL.json` `0c315fe8…` · 커밋 `1896b42`) ·
  봉인 목록 SOURCES_A `a2f7169e…` · FRAME `bf873b2d…` 를 실행 요청서 결속 블록의 정본으로 쓴다.
- 이 수용은 실행 요청서 · 실자료 실행 · C4-B 의 승인이 아니다. U2 · U4 · U5 미채택 · COMSOL 보류 그대로.
