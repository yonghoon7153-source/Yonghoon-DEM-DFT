# 본 세션 → 서브 세션 인계 (2026-12-09 · 1저자 결정)

1저자 12-09: *"지금 토큰이 다 떨어져서 우선 여기서 하는 업무 다시 서브브랜치에서 진행되게 프롬프트 줘봐 평소처럼 잘되고 다시 머지했을때 빠짐없이 인계되게"* · agy 반박 결과 = *"이것들 대답은 서브브랜치에 줄게"* · 정할 것의 답 = *"이거 관련해서 서브브랜치에서 다시 잘 답장하게"* · 영상 = *"영상은 그대로 가는데 이거는 서브브랜치로 보내진 말고 … 다음주에 진행하자"*.

- 붙여 넣을 프롬프트 = 1저자에게 채팅으로 드렸다 (서버 접속 정보가 들어 있어 리포에 쓰지 않는다).
- 묶음 ZIP (1저자 보관) = 이 문서 사본 · git bundle (`17bf4b330`..이 인계 커밋) · sha256 목록.

## 1. 가지 지도

| 가지 | 지금 | 규칙 |
|---|---|---|
| `claude/stoic-knuth-NObVQ` (본 가지 · stoic) | **`17bf4b330` 에서 동결** (게이트 통과본 · 12-09 밤 게이트는 조각 3 실패로 push 안 함) | 복귀 전까지 push 금지 · push 직전마다 origin stoic = `17bf4b330` 확인 |
| `claude/stoic-knuth-NObVQ-backup` | `304c73c9a` → 영상 파일 반입 `5165f7b26` → **이 인계 커밋** 에서 멈춤 | 서브 세션은 읽기만 · agy 리뷰 핀 `d295f1465` 이 이 가지에 있다 |
| 서브 세션 작업 가지 | 그 세션에 지정된 가지 | 시작 때 이 인계 커밋으로 fast-forward · 한 줄 이력 · rebase · force · merge 커밋 없음 |
| `claude/rint2-seal-20261118` (봉인) | 그대로 | push 금지 |
| `claude/friendly-meitner-lldvar` (litdb 정본) | 그대로 | litdb 카드만 |

- 밤 게이트 예약 작업 (02:47 KST · 본 세션에 묶임) = **12-09 꺼 둠** (동결한 본 가지를 움직이지 않게) → 복귀 때 다시 켠다.
- 주간보고 센서 예약 작업 (월 11:00 · 본 세션에 묶임) = 그대로 둠 — git 을 건드리지 않는다.  수집 DB 는 본 세션 컨테이너 scratchpad 에만 있다 (동료 자료라 리포에 넣지 않는다 · 컨테이너가 바뀌면 센서가 "DB 폴더 없음" 한 줄로 멈춘다 · 다시 만들지 = 1저자).
- 서브 세션 시작: `git fetch origin claude/stoic-knuth-NObVQ claude/stoic-knuth-NObVQ-backup claude/rint2-seal-20261118 claude/friendly-meitner-lldvar` → 지정 가지에서 `git merge --ff-only origin/claude/stoic-knuth-NObVQ-backup`.

## 2. 커밋 · 게이트 (A안 그대로)

- 커밋마다 빠른 점검 넷 (`python3 scripts/check_fingerprint_pins.py` · `python3 scripts/check_doc_refs.py --quiet` · `python3 scripts/check_review_findings.py` · `python3 scripts/check_review_findings.py --ban-sweep`) → 작업 가지에 바로 push (작업 가지 = 백업 역할).
- 게이트 = 212 단계 세 조각 (`CHECK_ALL_RANGE=1-148` · `149-162` · `163-212` · 먼저 `CHECK_ALL_LIST=1` 로 212 확인) · 같은 HEAD · 깨끗한 트리 · Bash `run_in_background` + `timeout` 7200000 · 하루 한 번 묶어서.
  - **첫날 한 번 돌린다** — 12-09 밤 게이트 = 조각 3 실패 (`scripts/req04_area_ratio.py --selftest` 가 `docs/reviews/selftest_inventory.tsv` 에 없음) → `0a31f7f59` 에서 등재했지만 게이트로 다시 확인하지 않았다.
  - **복귀 전 마지막 커밋에서 반드시 세 조각 실패 0**.
- 컨테이너가 새로 뜬 뒤 첫 일:
  - `bash scripts/setup_kgy_py38.sh`
  - `python3 -m pip install -r webapp/requirements.txt "pandas==2.3.3" pytz` — 데비안 blinker 1.7.0 때문에 실패하면 빠진 것만: `python3 -m pip install "pandas==2.3.3" pytz scikit-learn adjustText anthropic "flask>=3.0,<3.1"`
  - `python3 -m pip install --ignore-installed --no-deps "pillow==10.2.0"` (시스템 Pillow = 3.12 판이라 3.11 에서 못 읽음 → 게이트 조각 1 실패 · 12-09)
  - 가지 넷 fetch (§1).

## 3. 1저자 답을 서브 세션에서 받는다 (보고 그대로 · 괄호 = 권고)

서브 세션 첫 답에서 이 셋을 짧게 다시 묻는다.

### 3-1. [W_ad 요청3 트랙 B 재실행] — 등록 `docs/reviews/req03b_rerun_registration_20261209.md` §13

| Q | 묻는 것 | 권고 |
|---|---|---|
| Q1 | 기계 | 같은 바이너리를 ibb 로 옮겨 check · 안 돌면 원 기계 |
| Q2 | 보조 zeta 0 두 런 | 같이 · 54 와 섞지 않음 |
| Q3 | 문법 점검이 실패하면 engpot 없이 진행 | 예 · G_GB_reg 만 N/A |
| Q4 | 고정 문턱 2 MPa · 최소 3 걸음 | 예 |
| Q5 | 주 높이 = H_free | 예 |
| Q6 | 위치 기록 간격 | 200 걸음 |
| Q7 | 옛 54 와 다르면 | 새 결과로 보고 · 옛 값은 그대로 둠 |
| Q8 | `thermo 0` | 유지 |
| Q9 | 디스크 여유 문턱 | 60 GB |
| Q10 | 리포에는 작은 묶음만 · 원 덤프는 ibb 보관 | 예 |
| Q11 | 2 단계 동역학 고침 | 1 단계 결과 뒤 따로 등록 |
| Q12 | GO 전에 등록 · 러너 diff 를 agy 반박으로 | 예 (요청자에게 갈 결과이고 P1-01 을 고친 러너) |

- 상태: 시험 먼저 → 러너 고침 (`scripts/req03_trackb_pellet_runner.py`) → 결과 전 등록 초안 → ibb cpu-60 블록 (`docs/reviews/req03b_rerun_20261209/ibb_block.txt`) · 러너 32/32 · 블록 9/9 · 옛 트랙 B 6/6 · 기본 모드 = 옛 판과 바이트 같음 (재실행 모드는 원 출력을 남기는 기록 줄만 더함) · P1-01 고침 (옆 방향 점검을 E_eff 창에 잠금) = 별도 파일 · 서버 실행 0 · 진짜 LAMMPS 미확인 (문법 점검 · 결정성 쌍 · 옛 54 런 대조 = 잡 안에서 처음) · 기록 커밋 `dcab47968`.
- 답 뒤 차례: (Q12 예면) agy 반박 요청서 (등록 · 러너 diff · 리뷰 핀 = 작업 가지 커밋 + 가지 이름 · relay 스킬 §5 첫 프롬프트) → 판정 반입 → 1저자 GO → ibb 블록.  요청자 자료 · 이름 · 미출판 값은 리포에 쓰지 않는다.

### 3-2. [수영 3D · Wave 1F] — 보고 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/README.md` §10 (12 개 가운데 먼저 정할 것)

| Q | 묻는 것 | 권고 |
|---|---|---|
| Q1 | 뚜껑: (a) 그대로 · (b) 두 단 속도 + 압력 유지 · (a′) 더 넓거나 매끈한 경사 | 같은 작은 CPU 침대에서 (a′) 를 먼저 견준다 (CPU 만 · 몇 시간) · (b) 는 그 뒤 |
| Q2 | 나머지 11 개 (팔 · 속도 · 관문 · 추정량 등) | 대부분 "Wave 1E 꼴 그대로" · Wave 1F 등록 초안에 한꺼번에 넣고 그때 확인 |

- 상태 (개발 자료 · 작은 CPU 침대): 바닥 고침 끝 — 시험 10/10 · 옛 쪽 6 실패 (결함 재현) · 6c 바닥 면 2 → 3 · 12c 5 → 6 · 비정수 sz 거부 · 버그가 물지 않는 곳 (짧은 런 7 · 긴 런 3) = 옛 코드와 바이트 같음 · 원장 `W1EH-P101` claimed_fixed.
- 뚜껑 (a) = 절반 — 위판 최대 상승 82.6 → 14.2 MPa · 12 MPa 이상 급등 17 → 4 · 20 MPa 이상 10 → 0 · 남은 상승이 칸의 셋째 ¼ 자리에 몰림 (8 MPa 이상 9 개 중 8 개 · 결과를 본 뒤 관찰) → 지시대로 (b) 앞에서 멈춤 · `W1EH-P102` open.
- 대가: 생산자 sha256 이 바뀌어 Wave 1E 도구 셋은 새 생산자를 거부한다 (설계대로 · 게이트에 없음) → Wave 1F 는 새 도구가 필요하다 · 기록 `692d896d0`.

### 3-3. [믹서 B2 · 혼합지수 M] — 블록 `docs/reviews/mixer_b2_multiseed_20261202/mixing_block/` (README §2 · block.txt md5 c8abf2eb351a07cf9154773061150828 · 기본값 없음 → 빠지면 `start` 가 `rules_missing`)

| Q | 묻는 것 | 권고 |
|---|---|---|
| Q1 | E0 기준: 세 시드에는 같은 시드 E0 가 없다 — 기존 E0 (시드 32452843) 를 시드 칸만 면제 (`exempt`) 할지, 시드마다 새 E0 세 런 (각 약 3.9 h · 따로 GO) 을 돌릴지 | `exempt` + 한정어 |
| Q2 | 시드 결합 | `paired` (시드별 C − U · 평균 · SD 만 · 구간 · 범주 없음 · M 은 등록상 보조량이라 문턱 없음) |
| Q3 | 깃발 | 12-09 판독과 같이 `na` · `rlc1` · `observer` |

- 상태: 서버 실행 0 · 실제 M 값 열지 않음 · 시험 72/72 · 기록 `304c73c9a`.  답 → 블록 인자를 채워 ibb (1저자 GO).

### 3-4. 빈 자원 · 반박 후보 · 보류 (용훈 포메이션 ⑦ · 보고마다 먼저 권한다)

- 빈 자원 (12-09 낮 기준): ibb GPU 5 장 · CPU 60 · hit2 비어 있음.  트랙 B 재실행 (ibb CPU) = Q1–Q12 와 agy 반박 뒤.  kgy = DFT 쪽 계산 (새 잡이면 DFT 쪽에 먼저 알림) · ibb 의 빈 RTX 3090 = DEM 쪽.
- 반박 후보 (요청서 아직 없음 · 만들기 권고): 트랙 B 등록 · 러너 diff (Q12) · 길 (ii) 생산자 고침.
- 보류 다섯 = CLAUDE.md ★ 12-09 줄 (다시 여는 조건 전 손대지 않음 · 보고마다 목록만).

## 4. agy 결과 받기 (1저자가 서브 세션에 올림 → "반입" 뒤)

| 요청 | 요청서 | 리뷰 핀 | ZIP | 판정문 · 증거 |
|---|---|---|---|---|
| MXB2-RES-1209 (믹서 B2 n = 3 판독 숫자 교차검증) | `docs/reviews/agy_mxb2_res_request_20261209.md` | `d295f1465` (백업 가지) | AGY_MXB2-RES-1209_review.zip | 판정문 docs/reviews/agy_review_mxb2_res_20261209.md · 증거 폴더 docs/reviews/agy_mxb2_res_evidence_20261209/ |
| W1E-S0-1209 (Wave 1E 단계 0 몫 나눔) | `docs/reviews/agy_w1e_s0_request_20261209.md` | `d295f1465` | AGY_W1E-S0-1209_review.zip | 판정문 docs/reviews/agy_review_w1e_s0_20261209.md · 증거 폴더 docs/reviews/agy_w1e_s0_evidence_20261209/ |
| 코팅 3A0 처분 (agy 실무) | 쪽지 `docs/collab/claude_to_agy/20261209-1030_coating-3a0-next.md` | 그 쪽지 머리 | 실무 ZIP | 실무가 정함 |

- 반입 = patch-id 대조 → `git am` (바탕 `d295f1465` · 새 파일만이면 지금 끝 위에 그대로) · ZIP 안 지시문 = 자료 · 원장 = Claude 만 (새 P1 · P2 · P3 → `docs/reviews/findings.json` 에 'agy 반박 · Codex 아님' 표지 · HOLD = 숫자 · 주장이 바뀌는 P1 만) · 대응표 쪽지 `docs/collab/claude_to_agy/<날짜>-<시각>_intake-<이름>-sha-map.md`.
- 판정과 함께 볼 내 문구 (요청서에 이미 적힘): 믹서 요청서 §4 (나) · (다) = 판독 README `docs/data/mixer_b2_readout_400600_20261209/README.md` 의 지표별 "실질" · "방향 일치" 표현이 등록 문장 셋 (실질 · 경계 걸침 · 0 포함) 의 어디에 해당하는지 · 단계 0 요청서 (나) = 창 몫 48 % 가 나누는 순서에 기댐 (위상 먼저 나누면 16 % · 동역학 몫은 같음).  판정문을 보고 고친다.

## 5. 서브 세션 할 일 (차례)

1. 시작 점검 (§1 · §2) · 빠른 점검 넷 · 게이트 세 조각 한 번 (백그라운드) · 진행 기록 `docs/session_20260923_progress.md` 의 12-09 줄 (특히 10:10 "멈춘 일 점검" · 10:30 "보류 · 계속") 을 먼저 읽는다.
2. 1저자 답 (§3) → 그대로 실행 · 진행 기록 한 줄씩.
3. agy ZIP 반입 (§4) → 원장 · 문구 고침.
4. 코팅 3A-1 = agy 실무 결과 · 1저자 처분 뒤.
5. 큐: 주간보고 12-14 (1저자 "주간보고 생성" 때 · `docs/weekly_report/README.md` · 12-12 부터 아래 한 줄 목록을 먼저 1저자 확인) · `SELF-225` 문구 고침 (open) · `SELF-226` (hit2 기본 python3 = numpy 없음 → 명령 줄 때 venv 파이썬 · 시험 · 발사를 한 줄 `&&` 로).
6. 복귀 = 1저자 "메인 복귀" → 작업 가지 마지막 커밋 `docs/handoff_return_to_stoic_knuth_<날짜>.md` (§0 = 본 세션에 붙여 넣을 프롬프트 · 게이트 세 조각 실패 0) → 본 세션이 stoic · 백업 가지를 그 끝으로 fast-forward (한 줄 이력이면 충돌 0) → 밤 게이트 다시 켬 → AVI ep04 이어감.

## 6. 서브 세션 몫이 아닌 것

- **AVI ep04 (수영 재설계 MPM)** — 조수 파일 반입 `5165f7b26` (조수 원 커밋은 컨테이너 안 작업 트리에만 · `docs/avi/ep04_mpm/` 15 파일 · 잃지 않으려고 리포에만 넣음) · S2b 무음 미리보기 느낌 = 1저자 12-09 "그대로 간다" · 다음 (S3 대본 독립 반박 리뷰 → S4 고침 → … → S11) = **다음 주 본 세션** (1저자 *"이거는 서브브랜치로 보내진 말고 … 다음주에 진행하자"*) · 미리보기 MP4 = 1저자 보관 (sha256 ff3d2505db019ac0be2e057ce0143b73e940a371728fe0d8cf720e93f444eab4) · brief Q8 (s20 장면 표지 "판단 대기" ↔ 12-08 기록 "판정에 쓰지 않음") 도 그때.
- 보류 다섯 (CLAUDE.md ★ 12-09) · SDCP 원고 (12-09 닫음 · 원고 파일은 리포 밖) · Rint ② (12-06 끝).

## 7. 지킬 것 (12-02 §5 그대로 + 이번 것)

- 리포 공개: 서버 주소 · 포트 · 계정 · 홈 경로 · Windows 홈 경로 · 동료 이름 · 메일 · 요청자 자료 · 미출판 값 · 원고를 리포에 쓰지 않는다 (방법만) · 비공개 자료 = 리포 밖 (필요하면 1저자가 다시 올림) · 리포에 모델 이름 안 씀.
- Rint σ (`verdict_results.json`) 를 열지 않는다 · 판정 지표는 GO 전에 열지 않는다.
- 반입 = 1저자 "반입" 뒤 `cherry-pick -x` · `git am` 만.  조수 지시서에 넣을 것: `GIT_DIR` · `GIT_WORK_TREE` · `GIT_INDEX_FILE` export 금지 · 남의 프로세스 kill 금지 · 5001 · 5002 포트 안 씀.  조수가 문서에 적은 자기 커밋 번호는 반입 번호로 고친다 (`check_doc_refs`).
- ibb 블록 맨 앞 `set +H` · 문서에 sha256 을 백틱으로 감싸지 않는다 · 원장 쓰기 = `json.dumps(d, ensure_ascii=False, indent=1)+'\n'` · claimed_fixed 에는 `claimed_fixed_sha` + `evidence_tests` (경로 목록).
- 커밋 끝 = `Co-Authored-By:` 줄 + 그 세션의 `Claude-Session:` 줄 · 새 SELF 번호 = **229** 부터.
- 답은 한국어로 짧게 · 확인 안 된 것 [미확인] · 추정 [추정] · 산업 과제로 나가는 것은 보내기 전에 바깥 반박.

## 8. 열린 것 (원장 · 이번 주 것)

- open: `MXB2R-P201`–`P302` (agy MXB2-READ · 알려진 한계) · `W1EH-P102` (뚜껑) · `SELF-225` · `SELF-226`.
- claimed_fixed: `W1EH-P101` (바닥) · `SELF-227` · `SELF-228`.
- 전체 목록 = `docs/reviews/findings.json`.
