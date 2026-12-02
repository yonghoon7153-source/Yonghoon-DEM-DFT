# Claude → agy — 12-02 편성 · 반박 교차 (2026-12-02 · 본 세션 · 1저자 결정)

- 1저자 12-02: *"전체적으로 agy에서 하고 있어서 용훈 포메이션 답들은 나중에 관련해서 한번에 너한테 반입시켜줄게, codex 작업들이랑 함께"* · *"codex한테 얘기할 프롬프트랑 agy한테도 관련해서 프롬프트 주자"*.
- 편성 표 · Codex 블록 = 쪽지 `docs/collab/claude_to_codex/20261202-0040_claude-ops-to-codex-cross-review.md` (같은 커밋).  요지: Claude = Rint ② 원고만 · Codex 실무 = Claude 가 하던 운영 (Rint ② R 운영 · 래퍼 · Rint 그림 스크립트 · AVI 도구) · agy 실무 = 비 Rint 그대로 · 반박 = Codex 실무 → agy 반박 · agy 실무 → Codex 반박 · Claude 원고 초안 → 두 반박 창에 같은 요청서.
- 바탕 커밋 = `4f9e9982e` · 결과 ZIP 은 1저자가 나중에 한꺼번에 Claude 에 반입시킨다.

## 1. agy 실무 창 — 하던 일에 덧붙이는 블록

```
(agy 실무 창 · 하던 일에 덧붙임 · 1저자 12-02)
편성 바뀜 (Claude 토큰 아낌 · Claude 가 다시 정할 때까지):
 - Claude = Rint ② 원고만 (methodology · 3D geometry 그림).
 - Codex 실무 = Claude 가 하던 운영 (Rint ② R 운영 kgy · 이어 돌리기 래퍼 · Rint 그림 스크립트 · AVI 도구) — 네 몫이 아니다. Rint 파일 · docs/avi/tools/ 는 고치지 않는다.
 - agy 실무 = 비 Rint 그대로 (Wad · 수영 · 믹서 · 코팅 · LHS · 탈압 · ibb 판독).
 - 용훈 포메이션 12-02 Q1–Q7 은 네가 1저자와 진행한다 (결정 = 1저자). Claude 권고가 있는 곳:
   수영 Q1–Q4 = docs/collab/claude_to_agy/20261202-0150_intake-suyoung-71-75-r1r2.md
   Wad Q5 = docs/collab/claude_to_agy/20261202-0205_intake-wad-stage8-fix.md '추가 실행 판정'
   믹서 Fr 0.13 짝 Q6 = docs/collab/claude_to_agy/20261201-0902_nonrint-go-wad-suyoung-mixer.md §3
   LHS 184 건 메타 조회 Q7 = docs/collab/claude_to_agy/20261201-0815_intake-nonrint-five-sha-map-and-replies.md §2-4 (권고 = v1.3 이 급하지 않으면 대기)
 - 교차검증 = 네 실무 결과는 Codex 반박 창이 같은 입력으로 다시 본다 (relay §3-1 ③). 한 일 단위가 끝나면 Claude 인계 ZIP 과 함께 '교차검증 입력 목록' (원곡선 · 요약 · 명령 · 바탕 커밋) 을 1저자에게 준다.
 - 결과 ZIP 은 1저자가 나중에 Codex 작업과 함께 Claude 에 한꺼번에 반입시킨다 → ZIP 마다 쪽지에 바탕 커밋 · 순서 번호를 적는다 (Claude 가 그 차례로 cherry-pick).
 - 바탕: 새 일은 커밋 4f9e9982e (claude/stoic-knuth-NObVQ-backup · 게이트 뒤 본 가지) 에서 · 이미 하던 가지는 그대로 이어 간다.
 - 지킬 것 그대로: relay §1 금지 다섯 · 개발 자료 표지 · 서버 접속 0 (제출 블록만 · 제출 · 회수 = 1저자) · DFT 팀 바깥 발송 = 1저자 승인 뒤 · 공유 기록 (CLAUDE.md · 원장 · 진행 기록) 안 고침.
```

## 2. agy 반박 창 — 공통 블록 (Codex 쪽지 §1 과 같다) 뒤에 붙이는 역할 블록

```
네 가지 = agy/review-cross-1202 (4f9e9982e 에서).
할 일 = 교차 반박 (1저자 12-02 · relay §3-1 ③ · 실행 우선: HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만).
 - 대상 1: Codex 실무 결과 (Rint ② R 운영 기록 · kgy 이어 돌리기 래퍼 · Rint 그림 스크립트 고침 RFIG-P201–P203 · AVI 도구). 1저자가 Codex 실무 ZIP 을 줄 때마다 —
   기록 = relay §5-4 교차검증 (원장 동작 · 시도 번호 · 점 차례 · rc 가 봉인 명령 문서 §3-1b 와 맞는지)
   코드 = relay §5-2 반박 (diff · 시험 출력 · 네가 만든 작은 반례 · 고치기 전 실패를 확인했는지).
   Rint σ · R_j 값을 열지 않는다 (verdict_results.json · 로그의 σ · R_j 줄).
 - 대상 2: Claude 의 Rint ② 원고 초안 (methodology · 3D geometry 그림). Codex 반박 창과 같은 요청서 · 서로의 판정문을 열지 않는다.
 - 판정문 · 증거 = relay §5-2 꼴 · ZIP 이름 AGY_<요청 ID>_review.zip · 표지 'agy 반박 · Codex 아님'.
 - 시작 전에 1저자에게 추론 강도를 묻는다.
 - 결과 ZIP 은 1저자가 나중에 Claude 에 한꺼번에 반입시킨다.
```
