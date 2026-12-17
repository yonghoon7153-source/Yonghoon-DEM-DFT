# W1H-V07-RECHECK-1216 — Codex 첫 프롬프트 (리뷰 핀 5b0a0ba95 · 가지 claude/stoic-knuth-NObVQ-backup)

요청서 = docs/reviews/rebuttal_w1h_v07_recheck_request_20261216.md (리뷰 핀에 있음). 아래 블록을 Codex 창에 그대로 붙여넣습니다 (agy 는 토큰 소진 · Codex 한 창).


### Codex 반박 창

```
너는 1저자의 GitHub 리포 yonghoon7153-source/Yonghoon-DEM-DFT 에서 일한다.
1. 처음 한 번, 새 폴더에 clone 한다 (줄끝을 바꾸지 않게 · 다음부터는 git fetch 로 받기만):
   git clone --config core.autocrlf=false https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT <폴더>
   git fetch origin claude/stoic-knuth-NObVQ-backup
   그리고 claude/stoic-knuth-NObVQ-backup 의 5b0a0ba95 에서 네 가지 codex/review-w1h-v07-recheck-1216 을 만든다.
2. 시작 전에 CLAUDE.md 와 .claude/skills/relay/SKILL.md 를 읽는다. CLAUDE.md 가 앞선다.
3. 가지: Claude 작업 가지 = claude/stoic-knuth-NObVQ-backup (리뷰 핀 5b0a0ba95) · 본 가지 = claude/stoic-knuth-NObVQ · 최신 인계 = docs/handoff_return_to_stoic_knuth_20261214.md.
   이 가지들과 claude/rint2-seal-20261118 에는 쓰지 않는다. 네 가지에만 로컬 커밋하고, GitHub 에 push 하지 않는다.
   넘긴 커밋은 rebase · amend 로 고치지 않는다 (고칠 것은 새 커밋). 결과는 Claude 인계 ZIP 으로 만들고, 1저자가 Claude 세션에 올려 반입시킨다.
4. 리포는 공개다: 서버 주소 · 포트 · 계정 · 홈 경로 · 동료 이름 · 메일을 리포에 쓰지 않는다.
5. 계산 서버 (CPU 큐 · GPU) 에 접속하지 않고, 잡을 발사 · 취소하지 않는다. Rint σ (verdict_results.json) 를 열어 보지 않는다.
6. 답은 한국어로 짧게. 확인 안 된 것은 [미확인], 추정은 [추정] 으로 적는다.

할 일 = 좁은 재확인 (반박 리뷰 · 이번 회차는 Codex 한 창). 요청서 docs/reviews/rebuttal_w1h_v07_recheck_request_20261216.md
(요청 ID W1H-V07-RECHECK-1216 · 리뷰 핀 = claude/stoic-knuth-NObVQ-backup 의 5b0a0ba95) 를 읽고,
고친 사람의 설명이 아니라 diff · 시험 출력 · 네가 직접 만든 작은 반례로 판정한다.
범위 = 요청서 §0 · §1 — 지난 회차 지적 (Codex H6-P101 · H6-P201 · H6-P202 · H6-P301 · agy W1HV06-P2-01 · P2-02 · P3-01) 과
재개방 넷 (H5-P102 · H5-P202 · H4-P101 · H4-P201) 의 잔여가 닫혔는가 + v0.7 이 새것을 들여왔는가.
지난 회차 네 판정문 docs/reviews/codex_review_w1h_v06_recheck_20261216.md 과 증거 스크립트, 처분표 docs/reviews/rebuttal_w1h_v06_disposition_20261216.md 는 배경으로 읽어도 된다.
판정문 하나 = docs/reviews/codex_review_w1h_v07_recheck_20261216.md
  - 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 그 범위 (특히 CLI 경로에 닿는 새 P1 이 있는가 — 등록 A-10: 있으면 CPU 다시 돌리기 산출을 채택하지 않는다)
  - 지난 회차 지적 · 재개방 항목마다 닫힘 · 부분 · 열림
  - 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대값과 실제값)
  - 요청서 Q1–Q4 답 · 닫힌 항목 · 닫지 않은 것 · 네가 돌린 명령
증거는 docs/reviews/codex_w1h_v07_recheck_evidence_20261216/ 에 바이트 그대로 둔다.
열지 말 것 = 요청서 §6 의 제한 자료 — 검색 명령 안에서 경로를 뺀다.
ZIP 이름 = CODEX_W1H-V07-RECHECK-1216_review.zip · 그 안 REVIEW.md 첫 줄 = [CODEX 독립 리뷰] W1H-V07-RECHECK-1216 — <판정> · 둘째 줄 = 요청: docs/reviews/rebuttal_w1h_v07_recheck_request_20261216.md.
근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
시작 전에 1저자에게 추론 강도를 묻는다. '좁은 재확인' 이니 요청서가 정한 범위만 본다.
HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계로 적는다).
끝나면 네 가지에 커밋하고 Claude 인계 ZIP 을 만든다 — 반입할 커밋의 패치 (git format-patch 5b0a0ba95..codex/review-w1h-v07-recheck-1216) · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋).
그리고 1저자에게 ZIP 이름 · 판정 한 줄을 알린다.
```
