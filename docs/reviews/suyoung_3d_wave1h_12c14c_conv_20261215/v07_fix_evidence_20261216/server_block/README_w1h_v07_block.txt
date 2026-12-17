Wave 1H (12c <-> 14c) 서버 블록 v0.7 — CPU 단계 넷을 도구 v0.7 로 다시 내고, 평가는 GO 뒤 한 줄로 따로 내는 블록 (등록 §8-A A-10 · 결과 전)
등록: docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md §8-A A-10
도구 v0.7: scripts/suyoung_3d_wave1h.py sha256 = code_v07/scripts/suyoung_3d_wave1h.py 의 sha256 (9 절 · 반입 뒤에는 같은 파일을 sha256 으로 확인)
리포 밖 파일이다.  주소 · 포트 · 계정 · 노드 이름 · 홈 경로 글자는 어디에도 없다 — 접속은 1저자가 이미 한 셸에 붙여 넣는다.
지위: 서버에서 돌린 적 없다 (이 컨테이너의 가짜 Slurm 건식 시험만 · 8 절).  CPU 단계 넷 = 1저자 12-16 Q2 (가) (Codex 좁은 재확인과 같은 때) ·
      평가 = Codex GO 와 1저자 GO 뒤 (블록 4) · 14c 결과 열람 = 그 뒤 (§8-A).

00. 서버의 Wave 1H 잡 일곱 = v0.1 발사 블록의 잡 (1저자 12-16 sacct · 상태만 · 결과 미열람)
   v0.3–v0.6 블록은 만든 적이 없다 (A-6–A-9 마다 "블록 = 재확인 GO 뒤" 였고 GO 가 없었다) · v0.2 CPU 다시 돌리기 블록은 만들었으나 돌린 적
   없다 (그 이름 = w1h2_*).  아래 일곱은 v0.1 발사 블록 (w1h_submit.sh · 12-15 20:11 KST · jobs_w1h.txt) 의 이름 · 번호 · 의존 그대로다:
     412123 w1h_h1      GPU 팔 s101   COMPLETED 0:0 (1-01:32:21)      → t16 h1 은 의존 없이
     412124 w1h_h2      GPU 팔 s202   RUNNING                         → t16 h2 = afterok:412124 · 이 블록은 이 잡을 건드리지 않는다
     412125 w1h_r101    12c 재계산    COMPLETED 0:0 (05:14:36)        → 옛 판 (v0.1) 산출 · 채택하지 않음 · 지우지 않고 그대로 (A-7: CPU 단계도 새 판으로)
     412126 w1h_r202    12c 재계산    COMPLETED 0:0 (03:47:30)        → 같음
     412127 w1h_t16_h1  14c 후처리    PENDING JobHeldUser (12-15 20:51 보류 · 의존 afterok:412123)  → 블록 3 이 확인 뒤 scancel
     412128 w1h_t16_h2  14c 후처리    PENDING JobHeldUser (의존 afterok:412124)                        → 블록 3 이 확인 뒤 scancel
     412129 w1h_eval    평가          PENDING JobHeldUser (의존 afterok 넷)                            → 블록 3 이 확인 뒤 scancel
   블록 2 · 3 은 맨 앞에서 이 일곱을 sacct (이름으로 · 12-15 부터) 와 squeue (보류 사유) 로 다시 읽고, 다르면 멈춘다 (아무것도 취소 · 제출하지
   않음).  허용하는 변화는 둘: 412124 가 COMPLETED 0:0 로 끝남 (그러면 t16 h2 도 의존 없이 · done 표지 필요) · 보류 잡이 이미 취소됨 (CANCELLED).
   그 밖 (어느 잡이든 FAILED · TIMEOUT · 다른 이름 · 보류가 풀림 · 큐에서 사라졌는데 sacct 에 없음 · 12-15 이후 다른 Wave 1H 잡) = 멈춤.

0. 앞선 블록과 달라진 것
   - 평가를 CPU 단계 넷과 함께 내지 않는다.  CPU 넷 (r101 · r202 · t16 h1 · t16 h2) 만 지금 낸다 (블록 3).  평가 (EVAL_W1H) 는
     Codex 좁은 재확인 GO 와 1저자 GO 뒤에 블록 4 의 한 줄로 낸다 — 큐에 남은 CPU 단계는 afterok 로 기다리고, 이미 끝난 단계는
     .out 의 'TASK=<단계> RC=0' 표지만 본다.  Codex 가 CLI 경로에 닿는 새 P1 을 내면 post_v07/ 산출은 채택하지 않는다 (v0.3–v0.5 와 같은 처리 · A-10).
   - run id 하나: 블록 3 이 post_v07/run_id.txt 에 한 번 쓰고 (w1h7_<UTC 시각>), CPU 넷과 평가가 모두 그것을 쓴다 (도구 v0.3 이래 필수).
   - 새 산출 폴더 = post_v07/ · 새 잡 이름 = w1h7_r101 · w1h7_r202 · w1h7_t16_h1 · w1h7_t16_h2 · w1h7_eval · 잡 기록 = jobs_w1h_v07.txt.
     앞선 판의 산출 (post/ · post_v02/ … 이 있으면) 은 읽지도 옮기지도 않는다 (A-1 2 꼴 격리 · 회수에서도 빠진다).
   - 보류된 v0.1 잡 셋 (412127 · 412128 · 412129) 은 블록 3 이 취소한다 — 잡마다 번호 · 이름 · 상태 (PENDING) · 보류 사유 (JobHeldUser) ·
     파티션 (cpu) 을 취소 직전에 다시 읽고 모두 맞을 때만 (하나라도 다르면 아무것도 취소하지 않고 멈춤 · 이미 없으면 건너뜀).  취소 목록은 이
     세 번호뿐이다 — 도는 GPU 팔 412124 와 다른 잡 (DFT 잡 등) 은 어떤 경로로도 취소하지 않는다.  취소 기록 = post_v07/cancelled_v01_held.txt.
   - 같은 이름 (w1h7_*) 잡이 있으면 멈춘다.  GPU 팔은 다시 내지 않는다 (이 블록에 GPU 스크립트 없음 · 등록 §2-4 = 1저자).
   - t16 의존은 제출 직전에 다시 읽는다: 그 팔의 GPU 잡이 큐에 있으면 afterok:<그 잡> · 끝났으면 sacct 의 COMPLETED 0:0 + done 표지 +
     상태 파일일 때만 의존 없음 · 끝난 잡 번호에는 afterok 를 걸지 않는다 (컨트롤러에서 지워진 잡이면 의존 오류) · 그 밖이면 멈춤.
   - 판정 · 결과 값을 화면에 찍지 않는다: 도구의 표준출력 · 표준오류 = post_v07/logs/ 파일 · 잡 .out = 'TASK=… RC=…' 표지만 ·
     감시 = 큐 · 표지 · 종료값만.

1. 파일
   README_w1h_v07_block.txt            이 파일
   w1h_v07_block_1_prepare.txt         붙여 넣기 1 — 실행 폴더에 스크립트 7 + manifest 1 을 쓰고 md5 확인 → W1H_V07_FILES_OK
                                       (제출 · 취소 · 결과 파일 열람 · 이동 없음 · 고정 코드 4 개를 code/scripts/ 에서 code_v07/scripts/ 로 복사)
   w1h_v07_block_2_check.txt           붙여 넣기 2 — 점검 → W1H_V07_CHECK_OK
   w1h_v07_block_3_submit_cpu.txt      붙여 넣기 3 — CPU 단계 넷 제출 (점검을 다시 돈 뒤) → W1H_V07_CPU_SUBMITTED …
   w1h_v07_block_4_eval_after_go.txt   붙여 넣기 4 (한 줄) — 평가 제출 · Codex GO 와 1저자 GO 뒤에만 → W1H_V07_EVAL_SUBMITTED eval=<번호>
   w1h_v07_block_5_collect.txt         붙여 넣기 5 — 회수 (평가까지 끝난 뒤) → W1H_V07_COLLECT_OK <바이트> bytes sha256 <해시>
   block/                              블록 1 이 쓰는 8 파일 원본 (같은 바이트)
   code_v07/scripts/suyoung_3d_wave1h.py   서버에 손으로 넣을 새 도구 (3 절)

2. 기본값 (w1h_env_v07.sh)
   실행 폴더 = $HOME/wave1h_run_20261215   (발사 때와 같은 폴더)
   PY        = $HOME/gpu-venv/bin/python   — 서버에서 다르면 붙여 넣기 전에 알려 주세요 (블록을 새로 만든다 · export 로 바꾸지 않는다)
   W1G_OUT   = $HOME/wave1g_run_20261213/out_wave1g   (12c 원 수신 · 상태 파일)
   코드      = code_v07/scripts/   · manifest = w1h_manifest_v07.sha256 (7 줄 = 잠긴 생산자 3 · 동결 Wave 1G 도구 · v0.7 도구 · 봉인 12c t16 둘 ·
               sha256 값은 앞선 판 manifest 와 도구 한 줄만 다르다 · 경로 머리 code_v07/ 는 판마다)
   산출      = post_v07/   · run id = post_v07/run_id.txt   · 잡 기록 = jobs_w1h_v07.txt
   판 관문   = Python 3.10.20 · NumPy 1.26.4 · Taichi 1.7.3 (Taichi 는 설치 기록만 읽고 import 하지 않는다) — 아니면 멈춘다.

3. 손으로 넣을 것 (평소 길 = 연구실 PC 경유 · 블록 2 가 sha256 으로만 확인)
   code_v07/scripts/suyoung_3d_wave1h.py  <- v0.7 도구 (이 묶음의 같은 이름 파일)
   나머지 코드 4 개는 블록 1 이 발사 때의 code/scripts/ 에서 복사한다 (블록 2 의 manifest 가 바이트를 확인).
   inputs/ 의 봉인 12c t16 둘과 12c 원 수신 둘은 발사 때 넣은 그대로 쓴다 (원 수신이 없으면 점검이 W1G_OUT 에서 복사).

4. 붙여 넣는 순서
   ① 블록 1 → W1H_V07_FILES_OK   (두 번 붙여 넣어도 OK)
   ② 3 절의 새 도구 넣기
   ③ 블록 2 → W1H_V07_CHECK_OK
      확인 항목: 판 관문 · manifest 7 줄 · --check-w1h (v0.7) · 12c 재사용 핀과 상태 파일 (npz_checked true · 해시 약 1.8 GB) ·
      Wave 1H 잡 일곱 = 00 절의 12-16 상태 (sacct · squeue) · 두 팔의 t16 의존 (s101 = 의존 없음 · s202 = afterok:412124) ·
      보류 셋의 번호 · 이름 · 상태 · 사유 · 파티션 · 같은 이름 (w1h7_*) 잡 없음 · jobs_w1h.txt (v0.1 기록) 가 일곱을 같은 번호 · 이름으로 담음 ·
      jobs_w1h_v07.txt · post_v07/run_id.txt 없음 · 디스크 >= 5 GiB · cpu 파티션 up · 빈 CPU (sinfo %C 한 줄) · cpu-60 사용 CPU + 16 <= 60
   ④ 블록 3 (1저자 12-16 Q2 (가) · Codex 좁은 재확인을 보내는 때) → 일곱 잡 줄 (OK / STOP) → 점검 → "cancelled the held v0.1 jobs: 412127 412128 412129"
      → W1H_V07_CPU_SUBMITTED r101=… r202=… t16_h1=…(none) t16_h2=…(afterok:412124) run_id=…
   ⑤ 감시:  watch -n 30 bash w1h_watch_v07.sh   (큐 · 표지 · 종료값만)
   ⑥ Codex GO 와 1저자 GO 뒤에만: 블록 4 (한 줄) → W1H_V07_EVAL_SUBMITTED eval=<번호> after=<기다리는 잡 | none>
   ⑦ 평가 잡까지 큐에서 빠지면 블록 5 → W1H_V07_COLLECT_OK … → w1h_return_v07.tgz 를 연구실 PC 로 (열람은 그 뒤 · §8-A)

5. 잡과 끝 판정 기준 (제출 전에 정한 것)
   w1h7_r101 / w1h7_r202   CPU 4 · 64G · 1-12:00:00 · 의존 없음 · 12c 결속 재계산 (RUN_TAU2_16 · 봉인 12c 상태 파일)
                           끝 = .out 'TASK=r101 RC=0' + post_v07/t16_recompute_<12c 팔>.json
   w1h7_t16_h1 / _h2       CPU 4 · 96G · 1-12:00:00 · 그 팔의 GPU 잡 (412123 · 412124) 이 큐에 있으면 afterok:<그 잡> · 끝났으면 sacct
                           COMPLETED 0:0 + done 표지 + 상태 파일일 때만 의존 없음 · 그 밖이면 아무것도 내지 않고 멈춘다 ·
                           12-16 기준 = t16 h1 의존 없음 · t16 h2 afterok:412124 · 기대 해시 = done 표지의 npz_sha256
                           끝 = .out 'TASK=h1 RC=0' + post_v07/t16_<14c 팔>.json
   w1h7_eval (블록 4)      CPU 4 · 64G · 큐에 남은 CPU 단계에 afterok · 끝난 단계는 'RC=0' 표지가 있어야 낸다 (없으면 멈춤 = 1저자) ·
                           --manifest · --run-id 를 준다
                           끝 = post_v07/eval_w1h.json + .out 'TASK=eval RC=0' (GO 또는 HOLD) · RC=2 (TECH)
   RC=3 reason=env_gate / manifest / run_id = 판 · 지문 · run id 가 달라 계산하지 않음
   의존 잡은 모두 --kill-on-invalid-dep=yes (앞 잡이 실패하면 기다리던 뒤 잡이 자동 취소)

6. 실패 때 (자동으로 다시 내지 않는다 · 1저자)
   CPU 단계가 RC≠0 로 끝남: 평가 블록 4 가 멈춘다 (아무것도 내지 않음) · 표지 (TASK / RC) 만 본 세션에 전한다.
   RC=2 의 거부 기록 (post_v07/<산출>.refused.json) 은 사유 코드뿐이다 (수치 없음 · 경로 없음).
   평가가 RC=2 (TECH): 그 사유 코드는 콘솔 사본 (post_v07/logs/stdout_eval.json) 에 고정 코드로만 있다 — 판정 낱말 · 수치는 없다.
     공개 기록 eval_w1h.json 은 TECH 이면 비교 수치를 싣지 않는다 (도구 v0.3 이래) · 세부 기록 eval_w1h.detail.json 은 결과 파일과 같게 다룬다 (A-6).
   Taichi · 메모리 부족 → 다시 내지 않는다 · 다른 매개변수로 바꾸어 내지 않는다.

7. 지킬 것
   블록 맨 앞 set +H · 주소 · 포트 · 계정 · 노드 이름 · 홈 경로는 리포 · 메시지 어디에도 쓰지 않는다.
   열람 경계 (등록 §8-A A-1 · A-6 · A-10): 평가 결과를 받기 전에는 out_w1h/*.json · post*/t16_* · post_v07/eval_w1h*.json ·
     post_v07/logs/ 의 표준출력 · 표준오류 사본 · 생산자 로그 · done 표지의 수치 칸을 열지 않는다.  진행은 w1h_watch_v07.sh 로만 본다.
     이미 봤으면 그 사실을 사후 정정으로 적고 판정을 보존한다 (A-1 4).
   회수 묶음에 넣지 않는 것: 앞선 판 CPU 산출 (post/ 의 t16 · 평가 · post_v02 …) · 상태 파일 .npz · 생산자 실행 로그 · 12c 원 수신 ·
     post_v07/logs/ 의 표준출력 · 표준오류 사본.

8. 이 컨테이너에서 확인한 것 (가짜 sbatch / squeue / sinfo / sacct / scontrol · 실제 v0.7 도구 · Python 3.10.20 · NumPy 1.26.4)
   건식 시험 = dryrun/ 기록 (9 절의 판정 줄 수) · 묶음:
   - 블록 1: FILES_OK · 8 파일이 원본과 바이트 같음 · 고정 코드 4 복사 · post/ · post_v02/ · logs/ · out_w1h/ · done/ · inputs/ 바이트 그대로 · 제출 없음 ·
     두 번 붙여도 OK · 실행 폴더가 없으면 아무것도 안 씀
   - 가짜 큐 · sacct = 00 절의 12-16 상태 (+ 같은 계정의 DFT 잡 하나):
   - 점검: 셸이 다른 PY 를 export 해도 파일의 PY 로 판 관문 통과 · 가짜 12c 상태 → 재사용 FAIL 둘만 · 일곱 잡 OK · t16 h1 의존 없음 ·
     t16 h2 afterok:412124 · 보류 셋 = 블록 3 이 취소 · 빈 CPU 줄 · cpu-60 12 + 16 <= 60
   - 판 관문 음성: taichi 1.7.3 이 없는 venv → W1H_ENV_BAD
   - CPU 제출: GO 없음 · 점검 실패 → 멈춤 (취소 0 · 제출 0 · run id 없음) · 점검을 성공 흉내로 바꾸어 (12-16 상태): 맨 앞 일곱 잡 줄 ·
     scancel 한 번 = 정확히 '412127 412128 412129' · 412124 와 DFT 잡은 큐에 그대로 · 취소 기록 · 잡 넷의 이름 · 메모리 · 의존 (t16 h1 없음 ·
     t16 h2 afterok:412124) · export · 잡 기록 4 줄 · run id 한 줄 · 옛 v0.1 r101 · r202 산출 (post/) · post_v02 · GPU 기록 바이트 그대로 ·
     두 번째 실행 거부
   - 12-16 상태와 다르면 맨 앞에서 멈춤 (취소 0 · 제출 0 · run id 없음): s101 FAILED 1:0 · s202 TIMEOUT · s202 가 큐에도 sacct 에도 없음 ·
     보류 평가 잡이 풀려 RUNNING · 보류 t16 잡이 풀려 PENDING Dependency · 다른 이름의 보류 잡 · 12-15 이후 다른 Wave 1H 잡 (v0.2 이름) ·
     같은 이름 (w1h7_*) 잡
   - 허용한 변화: s202 가 COMPLETED 0:0 + done 표지 → t16 h2 도 의존 없음 (sbatch 에 afterok 0) · s202 COMPLETED 0:0 인데 done 표지 없음 →
     취소 · 제출 전에 멈춤 · 보류 셋이 이미 CANCELLED → scancel 없이 넷 제출
   - CPU 배치 스크립트: 셸 PY 무시 · 가짜 12c 상태 거부 (RC=2 · 사유 코드 · 경로 없음 · post_v07 에만) · 가짜 14c 상태 RC=2 · .out 표지만 ·
     run id 없음 · 꼴이 틀린 run id → RC=3 run_id · 나쁜 venv → RC=3 env_gate · 도구 바뀜 → RC=3 manifest
   - 평가 블록: GO 둘 없으면 멈춤 · CPU 넷이 큐에 있으면 afterok 넷 · 넷이 RC=0 로 끝났으면 의존 없음 · 하나가 RC=2 면 멈춤 (제출 0) ·
     두 번째 평가 거부 · CPU 넷을 낸 적 없으면 멈춤 · 평가 배치 = 거부된 입력에서 TECH (RC=2 · v0.7 manifest 와 run id 수용 · 경로 없음) ·
     앞선 폴더에 쓰지 않음
   - 감시: 큐 · 표지 · TASK/RC 만 (결과 · 생산자 로그 · done 파일의 수치 없음)
   - 회수: 잡이 큐에 있으면 · 평가를 낸 적 없으면 멈춤 · 정상이면 OK (post_v07 산출 · GPU 기록 · GPU 와 w1h7 .out 포함 / 앞선 산출 · post_v02 ·
     표준출력 사본 · 12c 원 수신 · 생산자 로그 · .npz 제외) · 심어 둔 GPU UUID · .out 본문의 홈 경로 · 실제 홈 폴더 글자 · 계정 이름 → 묶음 안 만듦
   - 붙여 넣기 파일 자체 (블록 2–5 · 블록 3 = 보류 셋 취소 + 넷 제출) · 모든 블록 첫 줄 set +H · 블록 파일에 홈 경로 · 계정 글자 없음 ·
     모든 건식 상태에서 scancel 에 나온 번호 = 412127 · 412128 · 412129 뿐 · scontrol 호출 0
   한계: 제출 논리는 점검을 성공 흉내로 바꿔서 봤다 (가짜 12c 상태는 진짜 점검을 통과하지 못한다) · taichi 는 설치 기록만 있는 가짜 ·
         호스트 이름 글자 검사는 시험하지 않았다 · ★ 실제 서버에서 돌린 적 없다 (squeue · sinfo 출력 꼴 · cpu 노드의 venv 는 서버에서 처음 확인된다) ·
         서버의 지금 상태는 1저자 12-16 sacct (00 절) 만 안다 — done 표지 · 상태 파일 · 산출 폴더 = [미확인] (점검이 그대로 보여 준다).

9. 건식 시험 결과 · 지문
   dryrun/dryrun_final.log: DRYRUN_RESULT pass=89 fail=0 (14 묶음 · Python 3.10.20 · NumPy 1.26.4 · 가짜 Slurm)
   md5 (블록 1 이 확인하는 8 파일):
   efca323bf71267b65412042bfc23f7c8  w1h_env_v07.sh
   e030fa2077c69898be1cdca5d005dc6c  w1h_check_v07.sh
   220536dfe45b668c0a29c10805e9e66c  w1h_cpu_v07.sbatch
   8b055d7f26338bc66d9b7deeb5a19cf6  w1h_cpu_submit_v07.sh
   b9180a748163e9347a5d8cc1b2c4f4cc  w1h_eval_v07.sh
   a1f9655d354094e292291871e7ca7be3  w1h_watch_v07.sh
   caf54a624c04bfc7332822cecfe49b0e  w1h_collect_v07.sh
   df8955d0e7f663dc069d08d6fca31c4d  w1h_manifest_v07.sha256
   sha256 (붙여 넣기 블록 · 새 도구):
   dc55f2dcec22db9a1b2da1c7293bf361948f4b1240e9940a4fa6f9a37d9428f7  w1h_v07_block_1_prepare.txt
   b7593795366c83853292fea4e97a593f47fc34e9b086f9481e4e0619a4e6aa83  w1h_v07_block_2_check.txt
   079114cfd986b8f21b88934de3a746477f7300fa81e1c194493badaa42d23bdc  w1h_v07_block_3_submit_cpu.txt
   64c6d1aeb6c9c3c945fa4efae2d0cf25b5657cf4f487afec3febcd395a99c9b6  w1h_v07_block_4_eval_after_go.txt
   709dcaf149224333e0aaad7f78fdbb3bf6b8a61de987306e19dab6fef277707a  w1h_v07_block_5_collect.txt
   fcfa559fead96bd88b6beea67652a695c54a4f2063683b0c546976b6dbe99654  code_v07/scripts/suyoung_3d_wave1h.py
