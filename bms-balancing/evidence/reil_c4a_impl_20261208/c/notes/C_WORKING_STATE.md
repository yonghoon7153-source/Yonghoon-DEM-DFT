# C4-A 단계 c — 작업 상태 (2026-12-08 · 정본은 이 파일 · 커밋 · 원장)

## 커밋
- 7706d58 — 골격 기준 (b0 바이트 + GREEN 준비물 run_c · judge_c · mutation_judge_c)
- af8b54d — WIP h.py (I3 구현 7c614cd1…)
- 406f013 · a8b087f · da39db3 — WIP run.py (33095683…) · launcher (2840e4d3…) · 초안 셋 (outer 609dbc46… · judge 9682e301… · end writer bfe8c3f3…)

## 구현자 노트 (scratchpad c4a_c/notes/)
IMPL_H_NOTES.md · IMPL_R_NOTES.md · IMPL_L_NOTES.md — 끝나면 evidence/reil_c4a_impl_20261208/c/notes/ 로 바이트 그대로 옮긴다.

## 독립 정적 검토 (넷 · 모두 WOULD_FAIL_GREEN 0)
| 검토 | 범위 | 확신 | 파일 |
|---|---|---|---|
| H | h.py I3 · T11 · T12 판정 · 0b1/0b2 회귀 | ~90% | REVIEW_H.md |
| R1 | run.py 계획 · 결속 · 무결성 · 게시 · 판정 · prepare/run/main | ~95% | REVIEW_R1.md |
| R2 | run.py StopRule_A · RunnerA · execute_a | ~90% | REVIEW_R2.md |
| L | launcher · v3 초안 셋 · run.py 대응점 9 | ~90% | REVIEW_L.md |

## GREEN 전 고침 (fix batch — 구현자에게 보냄)
- run.py: R-A IDENTITY 에 ledger · section · request sha (§4-2 4 · R1-1 · L-F8) · R-B 감시의 디스크 표본 중지 (①) → P6 실패 · 유효성 false (§5-1 · R1-3 · R2-1) ·
  R-C RULE_A 에 wave 별 P4 · P5 (I4 198 · R2-2) · R-D _finite 가 예외 없음 (R2-4) · R-E SUPERVISOR 줄 쓰기 실패 문구 → END_RECORD (R2-3) ·
  R-F prepare_a / run_a 의 resolve · JSON 오류 → C4AStop (R1 NIT)
- launcher · judge v3: L-A v6 identity_link 이식 (L-F1) · L-B judge v3 경로 정규화 (L-F2)
- 고친 뒤: 같은 검토자 (R1 · R2 · L) 에게 차이만 다시 검토 → 확정 커밋 → c 직전 RES-IF1 → run_c.py → judge_c.py → mutation_judge_c.py → 원장

## 결과 검토 (d) 에서 밝힐 것 (고치지 않음)
- LIMITS_A rss_gap 5.0 · disk_gap 15.0 — v4 에 값 없음 · E 선례 (reil_c4e_run.py 78–79) · 실행 요청의 결속 블록에서 묶는다
- judge v3 MAX_CALLS["phase_a"] = 5 (6,600 × 5 = 33,000 ≥ 28,860) · phase_a 의 00_overall.json (쓰는 쪽은 이 범위 밖 — wrapper)
- FRAME_RELPATHS 넷 (v4 §4-1 의 wrapper 는 아직 없음) (L-F4)
- §8 조건 t_a0 − S0 ≤ 300 을 launcher 가 확인 · 기록하지 않음 (S0 는 외곽 · wrapper 의 값) (L-F6)
- 확인 ④ · ⑤ 가 증거 폴더 전체 (전부터 있던 파일 포함) 를 센다 — 보수적 (L-F7) · SECTION 정규식 `$` (L-F5)
- T15 의 phase_a 판정은 빈 fixture 만 — 모두 참 경로는 시험 없음 (L-F3)
- h: 키 상한 뒤 모르는 옵션 경고의 원문이 중지 traceback 에 없음 · surrogatepass · numpy 형 n_eval = 형식 오류 · 경고 str() 예외 시 중지 시점
- h: solver_error 제외의 reason None · 20 개 넘는 경고의 `warnings` = 처음 본 20 개 정렬 (예전 = 알파벳 작은 20)
- run: 기록 이름 집합 12 · D_rec 넘으면 STORE_A 게시 안 함 · 유효성이 요청서보다 엄격 (계획 unit 누락 · 입력 변화) · E 로더 두 벌 복사 (reil_c4e_run import 피함) ·
  wave 신원의 workers → worker_assignment · RULE_A 의 tick 요약 (판정 입력 전부가 아니라 요약) · NaN 토큰 (mon._dump 과 같음) · os.link 게시 (ext4)
- run (R1 NIT): sources_a sha = 잰 값 · FRAME 경로를 결속 블록에서 읽음 · SOURCES_A 에 reil_c6_profile.py 없음 (E 와 같음) · counts 항등식이 늘 참 ·
  partial 행의 경고 미집계 · 배열 폴더의 여분 파일 미확인 · plan_a 의 P0 sha 고정 · out 을 거부 확인 전에 만듦
- b2 판정 도구 1 차 결함 (fnmatch) · 판단 (§156)
- A7 (v4 457 목록 밖 자체 검증 프로그램) · 폰트 캐시 단계 (§153–§155) · ARRAYS.json 의 옛 C6 sha 기록만 (check_arrays_a)
