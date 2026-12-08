# [agy 반박 요청] MXB2-READ-1208 — 믹서 B2 다중 시드 n = 3 판독 블록 (등록 관측기 확인 + 블록 · 시험)

- 요청 ID = `MXB2-READ-1208` · 받는 쪽 = agy 반박 창 (독립) · 짧은 반박 (1저자 12-08 *"이것도 agy 반박 받고 해도되고"*).
- 리뷰 핀 = 이 요청서를 넣은 커밋 (가지 `claude/stoic-knuth-NObVQ-backup` · 번호는 1저자가 첫 프롬프트에 적는다).
- HOLD = 판독 숫자 · 판정 · 자격을 바꾸는 새 P1 만.  P2 · P3 = 알려진 한계로 적는다.
- 개발 자료.  **이 블록은 아직 한 번도 실제 자료에 돌지 않았다 — 실제 혼합도 · 군집 · 접촉 값 0 건.**  리뷰도 실제 값을 열지 않는다 (리포에도 없다).  시험은 SYNTHETIC 프레임뿐이다.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| 블록이 쓰는 판독기가 **등록 관측기** (사전등록 7 번 줄의 sha256) 그대로인가 · 바뀐 두 곳 (MIXER_B2_* 케이스 결속 · 재개 팔의 로그 규칙 RLC-1) 이 그 둘에만 한정되는가 | 실제 판독 결과 (1저자 실행 뒤 · 값은 그때 처음 연다) |
| 팔마다 판독 자격 (회수 기록 · 묶음 해시 · 정확한 234 프레임 · 입력 · 재개 기록) 과 시드 짝 (U/C · 같은 시드) 이 빈틈없이 막는가 | 세 규칙의 선택 (`--b2s3c` · `--resumed-log` · `--count-rule` · 1저자) — 리뷰는 정의 · 구현 · 권고만 본다 |
| 산술 (정수 분자 · 정확한 C−U · n = 3 평균 · 표준편차 · t 4.30265 구간 · 두 방향 규칙) 이 등록 §3 · `ladder.md` §3 과 같은가 | 보조 n = 4 · 비행 상태 (`fr.md` §1) · 혼합지수 M — 이 블록 밖 |
| 화면에 값이 안 나오는가 · 출력에 서버 경로가 없는가 · 실패 때 조용히 틀린 집계가 나오지 않는가 | ibb 환경 (`myenv` 의 numpy · scipy) · 실제 묶음 안 로그 꼴 [미확인] |

## 1. 대상

- 블록 폴더 `docs/reviews/mixer_b2_multiseed_20261202/readout_block/` — `README.md` (§1 관측기 확인 · §3 자격 표 · §4 RLC-1 · §5 규칙 셋 · §8 확인 못 한 것) · `mixer_b2_readout.py` (도구) · `mb2read.sh` · `make_block.py` · `block.txt`
- 시험 `scripts/test_mixer_b2_readout.py` (SYNTHETIC · 76 검사)
- 등록 · 규칙: `docs/reviews/mixer_b2_multiseed_20261202/preregistration.md` (한글 깨짐 · 원장 `MXB2P-01`) · 읽기 사본 `docs/reviews/mixer_b2_multiseed_20261202/preregistration_redecoded_20261208.md` · 판정 문턱 원문 `docs/reviews/mixer_b2_prereg_20261124/ladder.md` §3 · 덧붙임 (재개) `docs/reviews/mixer_b2_multiseed_20261202/amendment_resume_draft_20261208.md` §3–§6
- 관측기 · 선례: `scripts/mixer_precal_observe.py` (`_load` · `_log_contract` · `_frozen_plan` · `qualify_arrays`) · `scripts/mixer_contact_reader.py` (`frame_quantities` · `bin_summary`) · `scripts/mixer_precal_prepare.py` (`validate_case` = 첫 8 PRECAL 케이스만) · 11-24 단일 시드 짝 `docs/reviews/mixer_b2_pair_return_20261124/read_return.py` · `docs/reviews/mixer_b2_prereg_20261124/preregistered_pair.py` · 11-24 시드 짝 설계 `docs/reviews/mixer_b2_seed_pairs_20261124/readback.py` · 사다리 결속 `docs/reviews/mixer_ladder_pair_20261124/observer_binding.py`
- 영수증: `docs/data/mixer_b2_resume_return_20261208/` (재개 세 팔) · `docs/reviews/agy_supp_20261206/04_mixer_b2/` (fresh 세 팔 · release) · `docs/data/mixer_e0_pilot_20261116_return/receipt.json` (승인 B 관측기 9 파일 값)

## 2. 질문

1. **등록 관측기 신원.**  사전등록 7 번 줄은 `scripts/mixer_precal_observe.py` (sha256 bb2f322987fa6eb2e49159e6cc1447f5264036fc9cd84b3f4d59a60ffbc63710) 만 이름한다.  블록은 관측기 + 승인 B 의존 8 개를 보낸다 (지금 `scripts/make_mixer_resume.py` 는 12-08 판 2 라 다르다 → 커밋 `974181de3` 의 승인 바이트).  관측기는 MIXER_B2_* 이름을 모른다 → `_load` 의 `validate_case` 만 바꾼 사본으로 부른다 (PRECAL_R1_B2_<U·C> 기준 결속 + 팔 시드 · 덱 / 메타 = release 자산 sha256 · 메타 seed = 팔 시드).  이것이 *실질적으로* 등록 판독기인가.  결속을 바꾼 것이 케이스 신원 밖 (덱 계획 · t0 · 창 · D13 · 접촉 판정) 에 새는 곳이 있는가.  덱을 다시 만들어 대조하지 못하는 한계 (다중 시드 `fr_pair.py` 가 리포에 없음 · README §8-3) 가 P1 인가.
2. **재개한 팔의 프레임 자격.**  덧붙임 §4 · §5 = 주 판독 프레임은 회수 묶음 `post/` 234 장 (체크포인트까지 원 잡 · 그 뒤 재개 잡) · 겹침 대조는 보고만.  블록이 이 234 장을 정확히 (정준 이름 · 같은 step 둘 · post 밑 다른 파일 거부) 읽고 `post_pre_resume_*` 를 섞지 않는가.  재개 팔의 자격 (재개 잡 COMPLETED 0:0 · 재개 러너 rc 0 · W9 LIVE · 재개 표지 · 시험 PASS · 원 묶음 TECH_MISSING_TIMEOUT · in.resume · resume_receipt sha) 이 §5 표와 같은가.
3. **RLC-1 (README §4).**  등록 §2 의 `log.liggghts` 계약 (`run 1 / 560606 / 560606 / 6595382`) 을 재개 팔의 두 로그에 나눠 적용한 규칙이다 — 덧붙임 §5 가 다루지 않은 빈칸이라 1저자 비준 대상이다.  (가) 원 로그 = 넷째 표 앞까지 등록 계약 그대로 + 잘린 넷째 표 (행만 · 원자 수 고정 · Loop 없음 · 개행 없는 마지막 조각 버림) (나) 재개 로그 = RESUME_STEP = 체크포인트 · `read_restart` 메아리 하나 · 표 하나 (체크포인트 → 7,716,595) · Loop 하나 · 원자 수 같음 (다) 원 로그가 체크포인트 앞에서 끝나는 구간을 로그로 다시 보지 않음 (덤프 · restart 머리 · 시험 잡이 맡음).  빠진 조건 · 거짓으로 막는 조건 (실제 LIGGGHTS 3.8 재개 로그에서 표 안에 나올 줄) · 버리는 조각 줄이 위험한가.
4. **U/C 짝.**  짝 = 같은 시드의 U (0.1) · C (1.0) 가 둘 다 자격 · 역할 · 비 · 시드 일치 · 같은 100 step · 같은 관측기 다이제스트.  팔 이름 · 폴더 · 회수 기록 · 묶음을 바꿔 놓는 어떤 꼴이 통과하는가 (시험 S1–S4 · 회수 기록 한 칸만 다른 경우 포함).
5. **화면에 나오는 것.**  `check` · `start` · 잡 `slurm.out` · `status` · `show` 는 완료 줄 · 상태 코드 · 자격 코드 · sha256 · 정수 (잡 번호 · 장 수 · MB) 만 찍는가.  예외 문구가 값을 실어 나를 길이 있는가 (팔 이유 문구 · traceback).  집계의 `aggregate` 상태 (`THREE_SEED_PAIRS` · `NEED_THREE_VALID_SEEDS`) 를 화면에 내는 것이 값을 미리 여는 것인가.
6. **실패 처리.**  팔마다 TECH · 시드 짝 MISSING · 셋이 안 되면 구간 없음 · 자동 재시도 없음 · 두 번째 start 거부 (`--again` = 새 시도 폴더) · 팔마다 5 시간 15 분 한도 · 잡 한도 6 시간.  조용히 틀린 집계 (예: 한 팔이 부분 결과로 OK) 가 나올 길이 있는가.
7. **B2S3C · `--b2s3c na`.**  (나) 를 "B2S3C 에만 · RECOVERY_ONLY · post_runtime_matches = true · 그 밖 조건 (COMPLETED 0:0 · rc 0 · 234 · 정확한 이름 · 오류 없음) 그대로 · 분류 TECH_MISSING · return_ready false 는 W9 의 결과라 무시" 로 구현했다.  덧붙임 §5 (나) 와 같은가.
8. **입자 수 규칙 `--count-rule`.**  사전등록 14 · 27 번 줄의 (SE 99,158 · AM_P 134 · AM_S 708) 는 개발 시드의 관측 값이고 계획 값은 (99,158 · 143 · 699) 다 (`docs/reviews/mixer_b1_pair_return_20261122/README.md` 12 번 줄 · 블록 `selfcheck`).  등록이 이 세 수를 문턱 (같지 않으면 미결) 으로 정한 것으로 읽어야 하는가, 기술로 읽어야 하는가.  권고 (`observer` = 관측기 D13 + 모든 장 SE 수 같음 · 세 수는 보고) 가 맞는가.
9. **산술.**  정수 분자 복원 (`round(x·n)` · 정확성 · 군집 분자 = SE − 외톨이) · 정확한 분수 C−U · 시드 값 평균 · 표준편차 (분모 2) · t = 4.30265 (등록 §3 에 찍힌 값 · 정확한 분위수 구간도 함께) · 두 방향 규칙 (`≤ −2.0` · `≥ +2.0` 동시) · 범주 (practical · direction_only · includes_zero · opposite) 가 `ladder.md` §3 · 사전등록 §3 과 같은가.  사전등록 40 번 줄의 군집 문턱 숫자가 복원판에서 잃어 있다 (`▯.0%p`) — `ladder.md` §3 원문을 따른 것이 맞는가.
10. **위생 · 블록.**  출력 (`out/` · `out.tgz`) 에 `$HOME` 경로 · 사용자 이름 · `resume_receipt.json` 의 `run_dir` 이 들어가지 않는가 (`plan.json` 은 out 밖).  블록: 첫 줄 `set +H` · 느낌표 없음 · 세 파일 + 아홉 모듈 md5 게이트 뒤에만 `check` · 파일 전달 (413 KB).

## 3. 재현 명령 (로컬 · 서버 접속 없음)

```bash
git fetch origin claude/stoic-knuth-NObVQ-backup
git checkout <리뷰핀>
python3 scripts/test_mixer_b2_readout.py                       # 기대 76/76 (SYNTHETIC)
python3 scripts/test_mixer_b2_readout.py --python <python3.8>  # 기대 76/76 (도구를 3.8 로)
python3 docs/reviews/mixer_b2_multiseed_20261202/readout_block/make_block.py --check   # 기대 fresh
# 블록을 임시 HOME 에 설치해 데이터 없는 selfcheck (check 는 팔이 없어 STOP 이 정상 · USER 가 없으면 env 도)
T=$(mktemp -d) && HOME=$T MB2READ_PY=$(command -v python3) bash docs/reviews/mixer_b2_multiseed_20261202/readout_block/block.txt
HOME=$T python3 -I -B $T/mixer_b2_readout_20261208/mixer_b2_readout.py selfcheck   # 기대 SELFCHECK_OK
MB2READ_TEST_KEEP=1 python3 scripts/test_mixer_b2_readout.py --only G         # 합성 출력 폴더를 남겨 직접 열어 보기
```

- 시험 먼저 커밋 (도구 없음) = 0/34 → 도구 뒤 76/76 (3.11 · 3.8).  변이 8 개 (정준 이름 · `ga` 규칙 · 묶음 해시 · 회수 기록 · 화면 값 · 다른 팔 RECOVERY_ONLY · t 값 · 덱 자산 두 곳) = 8/8 잡힘 (요청자 보고 · README §7).
- 근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.

## 4. 판정문 · 증거 · ZIP

- 판정문 = docs/reviews 폴더의 파일 이름 agy_review_mixer_b2_readout_block_20261208.md (아직 없음 · 맨 위: 결론 GO / 조건부 GO / HOLD 와 범위 · 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대 · 실제) · 닫힌 것 · 닫지 않은 것 · 돌린 명령)
- 증거 = docs/reviews 폴더의 폴더 이름 agy_mixer_b2_readout_block_evidence_20261208 (아직 없음 · 바이트 그대로)
- ZIP = `AGY_MXB2-READ-1208_review.zip` · 안 `REVIEW.md` 첫 줄 = `[AGY 독립 리뷰] MXB2-READ-1208 — <판정>` · 둘째 줄 = `요청: docs/reviews/agy_mixer_b2_readout_block_request_20261208.md`
- 끝나면 네 가지에 커밋 → Claude 인계 ZIP (반입할 커밋의 패치 · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋)) → 1저자에게 ZIP 이름 · 판정 한 줄.

## 5. 붙여 넣을 프롬프트 (relay §5-1 + §5-2 · `<리뷰핀>` = 1저자가 채움)

```
너는 1저자 (용훈) 의 GitHub 리포 yonghoon7153-source/Yonghoon-DEM-DFT 에서 일한다.
1. 처음 한 번, 새 폴더에 clone 한다 (줄끝을 바꾸지 않게 · 다음부터는 git fetch 로 받기만):
   git clone --config core.autocrlf=false https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT <폴더>
   그리고 claude/stoic-knuth-NObVQ-backup 의 <리뷰핀> 에서 네 가지 agy/review-mxb2read-1208 을 만든다.
2. 시작 전에 CLAUDE.md 와 .claude/skills/relay/SKILL.md 를 읽는다. CLAUDE.md 가 앞선다.
3. 가지: Claude 작업 가지 = claude/stoic-knuth-NObVQ-backup (리뷰 핀이 있는 곳) · 본 가지 = claude/stoic-knuth-NObVQ · 최신 인계 = docs/handoff_return_to_stoic_knuth_20261208.md.
   이 가지들과 claude/rint2-seal-20261118 에는 쓰지 않는다. 네 가지에만 로컬 커밋하고, GitHub 에 push 하지 않는다.
   넘긴 커밋은 rebase · amend 로 고치지 않는다 (고칠 것은 새 커밋).  결과는 Claude 인계 ZIP 으로 만들고, 1저자가 Claude 세션에 올려 반입시킨다.
4. 리포는 공개다: 서버 주소 · 포트 · 계정 · 홈 경로 · 동료 이름 · 메일을 리포에 쓰지 않는다.
5. 서버 (kgy · gabia · ibb) 에 접속하지 않고, 잡을 발사 · 취소하지 않는다. Rint σ (verdict_results.json) 를 열어 보지 않는다.
6. 답은 한국어로 짧게. 확인 안 된 것은 [미확인], 추정은 [추정] 으로 적는다.

할 일 = 반박 리뷰. 요청서 docs/reviews/agy_mixer_b2_readout_block_request_20261208.md (리뷰 핀 = claude/stoic-knuth-NObVQ-backup 의 <리뷰핀>) 를 읽고,
고친 사람의 설명이 아니라 diff · 시험 출력 · 네가 직접 만든 작은 반례로 판정한다.
실제 믹서 판독 값은 리포에 없고 열지 않는다 (B2 다중 시드 판독은 아직 0 건) — 반례는 SYNTHETIC 으로 만든다.
판정문 하나 = docs/reviews/agy_review_mixer_b2_readout_block_20261208.md
  - 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 그 범위
  - 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대값과 실제값)
  - 닫힌 항목 · 닫지 않은 것 · 네가 돌린 명령
증거는 docs/reviews/agy_mixer_b2_readout_block_evidence_20261208/ 에 바이트 그대로 둔다.
다른 리뷰어의 판정문이 리포에 있어도 열어 보지 않는다.
ZIP 이름 = AGY_MXB2-READ-1208_review.zip · 그 안 REVIEW.md 첫 줄 = [AGY 독립 리뷰] MXB2-READ-1208 — <판정> · 둘째 줄 = 요청: docs/reviews/agy_mixer_b2_readout_block_request_20261208.md.
근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
시작 전에 1저자에게 추론 강도를 묻는다. '좁은 재확인' 이면 요청서가 정한 범위만 본다.
HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계로 적는다).
끝나면 네 가지에 커밋하고 Claude 인계 ZIP 을 만든다 — 반입할 커밋의 패치 (git format-patch <리뷰핀>..agy/review-mxb2read-1208) · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋).
그리고 1저자에게 ZIP 이름 · 판정 한 줄을 알린다.
```
