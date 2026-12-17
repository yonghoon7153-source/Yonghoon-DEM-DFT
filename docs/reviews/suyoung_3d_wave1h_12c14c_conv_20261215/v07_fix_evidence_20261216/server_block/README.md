# Wave 1H v0.7 서버 블록 · Codex 프롬프트 (리포 사본 · 2026-12-17)

- 무엇 · 순서: 본 세션이 12-16 에 만들어 1저자에게 드린 (그때는 리포 밖) Wave 1H v0.7 CPU 재실행 블록 여섯 (블록 README + 붙여 넣기 1–5) 과 Codex 좁은 재확인 프롬프트 W1H-V07-RECHECK-1216 (리뷰 핀 `5b0a0ba95`) 을 바이트 그대로 넣었다 (1저자 12-16 *"인계할때 이거 저쪽 브랜치에 먹여달라고"* · 12-17 서브 세션 · sha256 = 인계 `docs/handoff_to_subsession_20261217.md` §6 과 7/7 같음 · 주소 · 포트 · 계정 · 노드 이름 · 홈 경로 글자 없음 확인) — 붙이는 순서 = 블록 1 → (블록 README 4 절 ② 새 도구를 손으로 넣기 = 이 리포 `scripts/suyoung_3d_wave1h.py` · sha256 `fcfa559f…` = v0.7) → 블록 2 → 블록 3 (맨 앞에서 Wave 1H 잡 일곱의 상태를 sacct · squeue 로 다시 확인 · 12-16 상태와 다르면 아무것도 취소 · 제출하지 않고 멈춤) · 블록 4 (평가) = Codex GO 와 1저자 GO 뒤 · 블록 5 (회수) = 평가 뒤 · 서버에 붙이는 것은 1저자 · 14c 결과는 열지 않는다 (블록 README 7 절 · 등록 §8-A).

```
8cd76da571563fa80f7eb56e92397f19b8e594b1eeb4b25e4fc2e2bf210caff3  W1H-V07-RECHECK-1216_prompt.md
29762017710a6c77b1682dcc3d8816ddaa792280e81bb1995adb6c819c1022d1  README_w1h_v07_block.txt
dc55f2dcec22db9a1b2da1c7293bf361948f4b1240e9940a4fa6f9a37d9428f7  w1h_v07_block_1_prepare.txt
b7593795366c83853292fea4e97a593f47fc34e9b086f9481e4e0619a4e6aa83  w1h_v07_block_2_check.txt
079114cfd986b8f21b88934de3a746477f7300fa81e1c194493badaa42d23bdc  w1h_v07_block_3_submit_cpu.txt
64c6d1aeb6c9c3c945fa4efae2d0cf25b5657cf4f487afec3febcd395a99c9b6  w1h_v07_block_4_eval_after_go.txt
709dcaf149224333e0aaad7f78fdbb3bf6b8a61de987306e19dab6fef277707a  w1h_v07_block_5_collect.txt
```

## fix1 (12-17) — 블록 2 의 거짓 STOP 고침 (`SELF-247`)

- **무엇**: 1저자 12-17 블록 2 = `W1H_V07_CHECK_FAIL 1` — 5 절이 보류 잡 셋 (412127 · 412128 · 412129) 을 "not found in sacct (expected HELD)" 로 멈춤 · 같은 화면 6 절의 squeue 에는 셋 다 PENDING JobHeldUser cpu (기대 그대로) · 412124 = COMPLETED 0:0 (허용된 변화) · 블록 2 는 읽기만 (취소 · 제출 없음).  블록 3 도 같은 검사를 맨 앞에서 부르므로 고치기 전에는 멈춘다.
- **원인** [추정]: Slurm 은 실행 자격 (eligible) 을 얻은 적 없는 보류 잡을 시간 창 조회 (`sacct -S …`) 에서 뺀다 — 블록의 `w1h_expect_check` 는 일곱 잡을 그 조회로만 찾았다.  이 컨테이너의 가짜 Slurm 건식 시험이 "시간 창 조회가 보류 잡을 돌려준다" 고 흉내 내서 못 잡았다.
- **고침** (`w1h_env_v07.sh` 의 `w1h_expect_check` 하나 · 다른 일곱 파일 바이트 같음): ① 일곱을 번호로도 읽는다 (`sacct -j`) ② 기대가 HELD 인데 회계에 줄이 없으면 squeue 줄 (번호 · 이름 · 상태 · 종료 코드 `-`) 로 판정 (보류 사유는 원래도 squeue 에서 읽었다 · COMPLETED · RUNNING 기대에는 대체하지 않음) ③ "12-15 뒤 다른 Wave 1H 잡" 검사에 squeue 의 Wave 1H 이름 잡을 더함 (보류 · 의존 대기 잡도 시간 창 조회에서 빠지는 같은 부류 — 옛 검사는 큐에만 있는 보류 `w1h2_*` 잡이 있어도 통과했다).  판정 규칙 (COMPLETED 0:0 · 412124 RUNNING 또는 COMPLETED 0:0 · HELD = PENDING JobHeldUser 또는 CANCELLED) 은 그대로.
- **파일**: `w1h_v07_block_1_prepare_fix1.txt` (블록 1 전체 · 옛 블록 1 은 위 목록 그대로 둠) · `w1h_env_v07.sh` md5 `efca323b…` → `363ab905…` (블록 끝 md5 줄을 같이 고침 · 블록 README 9 절의 md5 는 옛 블록 1 의 것) · 빈 홈에서 블록 전체를 돌려 `W1H_V07_FILES_OK` (8/8).
- **시험**: `fix1_tests/test_fix1.sh` (가짜 sacct · squeue · 검사 함수만 · 두 블록에서 env 를 꺼내 돌림) = 17/17 — 옛 함수가 서버 화면의 STOP 세 줄을 그대로 재현 · 고친 함수 = 통과 (번호 조회 · 큐 대체 둘 다) · 음성 = 보류 잡 사라짐 · 보류 아닌 대기 · 큐에만 있는 다른 Wave 1H 잡 · 회계의 다른 잡 · COMPLETED 잡 없음 · GPU 팔 실패 · `sacct -j` 실패 · 이름 다름 둘 = 모두 STOP · 고침 일부를 빼거나 바꾼 변이 6/6 을 잡음.
- **붙이는 순서 (다시)**: 고친 블록 1 (다시 붙여도 된다 · 여덟 파일을 다시 쓰고 바뀌지 않은 생산자 넷만 다시 복사 · 손으로 넣은 새 도구 (서버 실행 폴더의 v0.7 사본) 는 건드리지 않음) → 블록 2 (`W1H_V07_CHECK_OK` 이어야) → 블록 3 · 블록 4 = Codex GO 와 1저자 GO 뒤 그대로.  Codex 에는 원 프롬프트 끝에 `W1H-V07-RECHECK-1216_addendum_fix1.md` 의 덧붙임을 붙여 보낸다.

```
5e5f5fd1bc9b7642884342a00c2b49460a25ab392d75cba6b707ddc3a9e73ae3  w1h_v07_block_1_prepare_fix1.txt
f176535ce49e84e3e87aaa3e814c8089fde0234669a29edc2de915fc0ecb861e  fix1_tests/test_fix1.sh
```

- **서버 확인** (1저자 12-17 화면 · 상태만): 고친 블록 1 = sha256 `5e5f5fd1…` · `W1H_V07_FILES_OK` (8/8) → 블록 2 = `W1H_V07_CHECK_OK` — 5 절의 보류 셋이 종료 코드 `0:0` 으로 찍힘 = 번호 조회 (`sacct -j`) 의 회계 줄 (큐 대체였다면 `-`) ⇒ 관찰 = 시간 창 조회에는 없고 번호 조회에는 있다 (왜 빠지는지 = 위 [추정] 그대로) → 블록 3 = `W1H_V07_CPU_SUBMITTED` (보류 셋 취소 · CPU 단계 넷 r101 · r202 · t16 h1 · t16 h2 = 잡 418730–418733 · t16 둘 의존 없음 · run_id `w1h7_20261217T050233Z`) · 14:03 KST 감시 = 넷 RUNNING · 평가 = 내지 않음 (Codex GO 와 1저자 GO 뒤).
- **Codex 붙일 글** (12-17): `W1H-V07-RECHECK-1216_paste_20261217.txt` = 원 프롬프트 (`W1H-V07-RECHECK-1216_prompt.md`) 의 블록 + fix1 덧붙임 (`W1H-V07-RECHECK-1216_addendum_fix1.md`) 의 블록 + 참고 한 줄 (블록 3 은 고친 검사로 이미 붙였다 · Q5 의 답 = 그 발사 전 검사가 옳았는지) · 45 줄 · sha256 `0d308d0a0b5f97eb276930046a68c8876f487c2408fb73faa28266965613bf8d` · 1저자가 Codex 한 창에 그대로 붙인다 (덧붙임 안의 git 조회 = 고침 커밋 `cfbe44e6c` 를 찾음 · 리뷰 핀 `5b0a0ba95` 은 백업 가지에 있고 요청서도 그 핀에 있음 = 여기서 확인).
