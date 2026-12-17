# W1H-V07-RECHECK-1216 덧붙임 — fix1 (12-17)

원 프롬프트 (`W1H-V07-RECHECK-1216_prompt.md` · 리뷰 핀 `5b0a0ba95`) 는 바이트 그대로 두고, 그 끝에 아래 블록을 붙여 같은 Codex 창에 보낸다.

```
덧붙임 (12-17 · fix1): 서버 블록 v0.7 의 블록 1 이 한 군데 고쳐졌다.  리뷰 핀 5b0a0ba95 와 네 가지 만들기는 그대로 두고,
고친 파일만 가지 claude/sdcp-dem-manuscript-si-pqwtv8 에서 읽는다:
  git fetch origin claude/sdcp-dem-manuscript-si-pqwtv8
  D=docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v07_fix_evidence_20261216/server_block
  C=$(git log -1 --format=%H --diff-filter=A FETCH_HEAD -- "$D/W1H-V07-RECHECK-1216_addendum_fix1.md")
  git show "$C:$D/README.md"   (fix1 절)  ·  git show "$C:$D/w1h_v07_block_1_prepare_fix1.txt"  ·  git show "$C:$D/fix1_tests/test_fix1.sh"
고친 것 = w1h_env_v07.sh 의 w1h_expect_check 하나 (서버의 sacct 시간 창 조회가 보류 잡 셋을 빼서 블록 2 가 거짓 STOP) ·
시험 = fix1_tests/test_fix1.sh (가짜 sacct · squeue · 17/17 · 결과 파일은 열지 않는다).
Q5: 고친 검사가 1저자 12-16 상태와 다른 잡 상태 (보류가 아닌 대기 · 다른 이름 · 사라진 잡 · 다른 Wave 1H 잡) 를
통과시키는 반례가 있는가.  squeue 대체 줄 (종료 코드 없음 · HELD 기대에만 씀) 이 회계 줄보다 약한 점이 받아들일 만한가.
REVIEW.md 에 Q5 답을 따로 적는다 (판정 = 원 Q1–Q4 와 함께).
```
