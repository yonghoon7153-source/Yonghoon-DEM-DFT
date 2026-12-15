REIL C4-ENV 재구축 (REIL-C4ENV-REBUILD · 2a) — 새 실행기 · 하네스 세대의 합성 시험 근거 폴더 (2026-12-15 · 원장 §184 D2 · D3 · D7 · 요청서 v1 §3-5)
(제안 이름 evidence/reil_c4_env_rebuild_selftest_20261215/ — D9. 지금은 세션 스크래치에만 있다 · 주 세션이 옮긴다)

이 폴더의 시험은 모두 합성이다: 임시 git 저장소 (샌드박스) · 가짜 단계 명령 (/usr/bin/python3.11 -I -c …) · 가짜 11 월 RECORD · 저장소 밖 임시 폴더.
venv · pip · 내려받기 · 설치 · emit · check · 게이트 실행 · precheck · 재구축 실행 · 네트워크 · REIL 자료 · util_LFP · COMSOL 은 0 이다.
진짜 SP₀ (/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad) 는 만들지 않았다 — 하네스는 늘 샌드박스 cfg 로만 불렀고
(sandbox_lib.harness 가 cfg 의 sp · outer 가 샌드박스 뿌리 아래인지 확인), 모든 시험 함수 · 하네스 호출 앞뒤로 SP₀ 가 없는지 보고 생기면 즉시 멈추게 했다 (os._exit 99 · 한 번도 없었음).
저장소는 읽기만 했다 (거울 사본 · 고정값 대조 · HEAD). 저장소에 새로 둔 것은 실행기 · 하네스 두 파일뿐 (미커밋). 샌드박스 git 은 로컬 commit.gpgsign=false
(전역 설정의 서명 도구를 부르지 않음). 진짜 환경 변수 값은 파일에 옮기지 않았다 (자식 env = PATH · HOME · LANG + 가짜 시험 값 · meta 에는 이름만).
해석기: /usr/bin/python3.11 (CPython 3.11.18 · -I -B · 시험 출력 머리줄에 isolated 1 · dont_write_bytecode True). S0 의 읽기 대조 (interpreter · dpkg-query ·
dpkg -V · ensurepip 묶음 · 소스 sha) 와 대조기 bundled 모드는 v3 시험처럼 진짜 시스템을 읽기만 한다 — 이 컨테이너 값이 운영 고정값과 같아 샌드박스 precheck 가 통과한다.

대상 코드 (이 시험의 기록 실행은 모두 HEAD 4b16d8f0 에서 시작 · 그때는 미커밋 작업트리 파일):
  bms-balancing/scripts/reil_c4_env_rebuild_run.py      sha256 8f8262b7e928a092dbcd3410970cd231f1fa23150418f82249a671fde615e8f5 (69,412 B · 954 줄)
  bms-balancing/scripts/reil_c4_env_rebuild_harness.py  sha256 19c3e75233fdeec8ffbfa124dbde3c34e892339af3f662dd24b9d0147f868ee8 (13,951 B · 243 줄)
  (변이 증명이 도는 동안 2026-12-15T12:33:43Z 에 이 시험 밖에서 커밋 54b4d17f — "wip(bms): … 작업 중 사본 … 보존용 … 실행 승인 아님" · 부모 4b16d8f0 · 이 두 파일만 —
   가 생겼다. 그 커밋의 두 blob 의 sha256 = 위 값 (최종 코드와 바이트가 같다). 이 시험은 git 쓰기를 하지 않았다 · 작업트리 바이트는 그 커밋으로 바뀌지 않았다.)
바탕 (고치지 않음): v3 실행기 5641fb00… · v3 하네스 40936220… · 부르는 고정 도구 K b7458055… · Pf 408afc4b… · G ad0e38d5… · env_profile 83b0d836… (각 meta 에 전체 sha).

1. RED — 재현 시험을 먼저 쓰고 고치기 전 코드 (v3 실행기 · 하네스의 샌드박스 사본) 로 돌림 (CLAUDE.md 규율 2 · /finding)
   - red_repro_v3.*   : repro_v3_findings.py 첫 판 (063b77c2… = red_repro_v3_repro_v3_findings.py) --target v3 → 0 / 7 PASS (rc 1) — R-N1 · R-N2a–d · R-N3a–b 모두
                        이름 붙은 FAIL (예외 0 · 사유는 각 줄 끝): 덮어쓰고 커밋 · protected_changed 칸 없음 · index 못 읽어도 precheck rc 0 · S0 통과 뒤 S10 의 add 에서야 멈춤 ·
                        첫 원인 'git add rc 128' · 재사용 pid 에 TERM 안 감 · argtypes None.
   - red_repro_v3_b.* : W1 (아래 4) 의 재현 시험 R-W1 을 더한 판 (232c3c67… = 지금 판) --target v3 → 0 / 8 PASS (rc 1) — R-W1 = precheck 뒤 '.git' · '.git/index' 바뀜.
   - red_repro_v3_repro_v3_findings.py 는 지금 판에서 편집을 거꾸로 되살린 사본이다 — meta 의 sha (063b77c2…) 와 바이트까지 같을 때만 두었다 (같음).
   - (기록 밖 개발 실행: 같은 입력으로 --target v3 1 회 — 결과는 red_repro_v3 과 같은 7 FAIL · 그 원문은 두지 않았다.)

2. 고침 — 새 파일 두 개 (v3 파일은 고치지 않음): rebuild_run_vs_v3.diff · rebuild_harness_vs_v3.diff (+ .meta.txt · 두 입력의 sha · 줄 수 · 출력 sha).
   요청서 §3-5 의 1–6: 경로 (R = SP₀/reil_env18 · PR = R/probe_emit · 하네스 출력 SP₀/c4env18r_outer · E2 · 봉인 쓰기 0) · 새 울타리 ```c4env-rebuild-approval
   (kind C4ENV_REBUILD_EXECUTION · 칸 = 요청서 · 요청 커밋 · 실행기 · 하네스 · K · Pf · G · env_profile sha · 사용자 원문 · 11 월 울타리는 세지 않음) · 보호 목록 더함 ·
   S7 → PR · S8 → 옛 봉인 · S9a (K records + RECORD 34 ↔ 11 월 원문 바이트 · D5) · S9b (K seal --new PR) · S9c (PR ↔ 옛 봉인 11 파일 바이트 + 옵션 장치) ·
   S9d (게이트 rc 0 + 보고 대상 8) · S10 add = E2 만 · 옵션 변경 0 장치 (S7 · S8 시작 전 Pf sha · S9c 의 COBYQA_OPTIONS sha · planned "1.0" · 구현 파일 넷) ·
   SP₀ 부모 있음 / SP₀ 없음 확인을 첫 쓰기 전에 (하네스 precheck) · V3-N1–N3.

3. GREEN (최종 코드)
   - green_repro_new.*   : repro_v3_findings.py --target new → 8 / 8 PASS (rc 0).
   - selftest_runner.*   : 샌드박스 자체 시험 74 / 74 PASS (rc 0 · stderr 0 B · 약 92 s) — v3 사례 가운데 적용되는 것 (새 계획) + 요청서 §3-5 시험 항목 + 재현 시험 8 (새 대상).
   - (기록 밖 개발 실행: repro --target new 1 회 7 / 7 (실행기 87cb3a89…) · selftest 2 차 74 / 74 (실행기 4761fffc… — 아래 5 의 S8 조건 다듬기 전) · 원문은 두지 않았다.)

4. 개발 실행 1 차가 찾은 것 — W1 (V3-N1–N3 밖 · v3 에도 같은 경로):
   - dev1_selftest_runner.* : 실행기 87cb3a89… (= dev1_reil_c4_env_rebuild_run.py · 되살린 사본 · sha 같음) 로 72 / 73 — T45 만 FAIL. 실행기 precheck 가 거부 (rc 2 ·
     sp_parent_missing) 는 맞게 했지만 샌드박스 스냅숏이 달라졌다: `git status` 가 index 의 stat 캐시를 다시 써 .git/index 를 바꾼다 (기록 파일은 0 이지만
     '저장소 안 쓰기 0' 은 아님). meta 는 사후 작성 (그 실행은 기록 틀 밖).
   - 처리: 재현 시험 R-W1 을 먼저 더해 v3 에서 RED (red_repro_v3_b) → 실행기의 git 을 `--no-optional-locks` 로 (add · commit 의 필수 잠금은 그대로) → GREEN · 변이 N28.

5. 자체 검토로 다듬음 (GREEN 전): S8 실패 기록 (07_probe_diff) 은 S8 이 실제로 돌았고 check OK 가 아닐 때만 쓴다 (시작 전 배정 소진 · check OK 뒤 사후 초과에는 쓰지 않음).

6. 변이 증명 — mutation_proof_runner.* : 66 / 66 기대대로 (rc 0 · stderr 0 B · 2026-12-15T12:25:39Z → 13:15:30Z · --jobs 2)
   - RM0 대조군 74 / 74 PASS (혼자 먼저). 변이 65 / 65 잡힘 (rc 1 · 기대 사례 모두 FAIL): v3 변이를 새 세대 같은 자리에 M01–M27 (27 · RM26 은 T27 의 고정값 변이
     N29–N38 로 대신) · 재구축에서 더하거나 바꾼 장치 N01–N38 (38 — 승인 울타리 · kind · 도구 칸 · 도구 sha 대조 · 하네스 SP₀ 부모 · SP₀ 있음 · run 출력 폴더 ·
     실행기 SP₀ 안 · 부모 · 옵션 장치 넷 · S9c · S9a · D5 · 07_probe_diff · S9d 보고 · add 집합 · V3-N2 다섯 · V3-N3 둘 · V3-N1 · W1 · 운영 고정값 아홉 · 비밀값 검사 대상).
   - 변이마다 표지 프로세스 이름에 세 자리 salt (변이 번호) · 앞뒤로 자기 표지를 찾아 끝냄 — 모든 변이에서 앞 [] · 뒤 [] (남은 표지 0).
   - 기대보다 더 잡힌 사례 (모두 설명됨): M01 (-B 를 빼면 샌드박스 scripts 에 pyc → 보호 경로 더러움 → 줄줄이 멈춤 · v3 RM1 과 같음) · M03 → T8 · T28 · M11 · M12 → T28 (v3 와 같음) ·
     M07 · N04 → T51 (T51 은 승인 블록의 profile_sha256 문제를 요구) · M10 → R-N3a (실행기만 치는 정리는 대본 /proc 에서도 아무에게도 안 보냄) · M16 · N36 → R-N2a
     (R-N2a 의 전제 — 작업트리 변경 · 비밀값 멈춤 — 가 사라짐) · M18 → T9b · N03 → T27 · N20 → R-N2d · N01 · N19 · N32 · N35 → 여러 사례 (모든 실행 경로가 지나는 자리).

7. 시험 사례 ↔ 요청서 §3-5 의 시험 항목
   - 새 울타리만 셈 · 11 월 울타리 무시 : T30 (11 월 + 새 울타리 → rc 0 · 새 kind) · T31 (11 월 울타리만 → (0)) · T32 (새 울타리 + 11 월 kind) · T33 (도구 칸 없음) · T34 (Pf sha 틀림)
   - 봉인 폴더 쓰기 0 (add 집합 = E2)     : T1b (커밋 파일 전부 E2 · 옛 봉인 tree · 작업트리 그대로 · 커밋 1) · T50 · T60 (정지 기록도 E2 만) · T1h (PR 은 저장소 밖)
   - S8 실패 → 첫 원인 + 07_probe_diff     : T60 (rc 1 · 다른 파일 사본 · README 봉인 아님 · S9 시작 0) · T61 (rc 0 · check OK 없음 → 표 · 사본 0)
   - S9c 불일치 → 멈춤                     : T65 (.npy 바이트) · T66 (파일 하나 더) · T52–T54 (옵션)
   - S9d rc ≠ 0 → 멈춤                     : T67 (rc 1) · T68 (rc 0 인데 보고의 대상 하나 다름) · T69 (대상 7)
   - SP₀ 부모 없음 / 있음 → rc 2 · 쓰기 0  : T40 (부모 없음) · T41 (빈 SP₀ 있음) · T42 (링크) · T2a (precheck 없이 run) · T44 (precheck 뒤 c4e1 생김 → S0) · T45 (실행기만 · 부모 없음)
   - 옵션 변조 → 멈춤                      : T52 (planned '0.1') · T53 (models.py) · T54 (바이트만) · T50 (실행 중 Pf 변경 → S7 시작 전) · T51 (precheck 전 Pf 변경)
   - D5 RECORD 밖 파일 → 멈춤              : T63 (실행 경로와 무관 1) · T64 (채택 보류 표지 — v3 T13 대체 · 11 월은 멈춤 아님)
   - S9a RECORD 34 바이트                  : T62
   - V3-N1–N3 · W1 재현                    : R-N1 · R-N2a–d · R-N3a–b · R-W1 (RED = red_repro_v3*.*)
   - v3 에서 옮긴 것                       : T1a–T1g · T14 · T2 · T3 · T4 · T5 · T6 · T7 · T8 · T9 · T9b · T10 · T11 · T11b · T11c · T12 · T15 · T16 · T17 · T18 · T18b · T19 ·
                                            T20 · T21 · T23 · T24 · T25 · T25b · T26 · T27 (운영 고정값 = 재구축 요청서 값) · T28 · + T27b (하네스 고정값) · T29 (시험 스위치 없음)
     바뀐 것: T2 (하네스가 먼저 거부 → T2a 와 실행기 쪽 T2 로 나눔) · T11 · T11c (run 은 precheck 가 만든 출력 폴더가 있어야 함 → pre_outer) · T13 → T64 (D5).

8. V3-N1 가운데 시험할 효과가 없는 것 (밝힘): 낡은 주석 둘 (단계 표의 '요청서 v2 §2-2' · check_budget 의 '절대 반환은 하네스') 은 동작이 없다.
   00_porcelain_start · 00_runner.py · 00_harness.py · 00_runner_vs_v3.diff · 00_approval.json 의 x 모드는 방금 만든 E2 (mkdir · 있으면 실패) 바로 뒤라
   앞서 있을 수 없다 (도달 불가). x 모드의 효과가 있는 자리는 S10 의 10_porcelain_end 하나 — R-N1.

9. 변이로 끌 수 없는 자리 (시험 없음 · 밝힘): v3 그대로 — 블록 커밋 = 요청 커밋 거부 (도달 불가) · add 뒤 스테이지 집합 대조 (경쟁 대비) · ok 판정의 changed_files_match 항 ·
   pidfd 시작 시각 재대조 · precheck 배정 · 호출별 timeout · S10 의 du 순서. 재구축에서 더함 — add 뒤 `git diff --cached` rc 확인 (add 와 그 사이에 index 를 망가뜨릴 수 없음) ·
   S8 조건의 'check OK 뒤 사후 초과' 갈래 · S9a 의 '11 월 원문 0' · S9c 의 '옛 봉인 0' 갈래 (NE · NS 는 보호 tree — 방어) · restype c_int (진짜 기본값과 같아 변이가 동치).
   시험을 두지 않은 방어 (끌 수는 있음 · 밝힘): 승인 블록 대조에서 도구 파일이 작업트리에 없을 때 is_file 로 통제된 거부 (없으면 traceback — 어느 쪽이든 rc ≠ 0 · 쓰기 0 ·
   guarded 작업트리 대조도 같은 경우를 잡는다).

10. 요청서 v1 과 다른 점 (밝힘 · 요청서 v2 에서 정할 것)
   a. SP₀ 를 만드는 자리: 요청서 §3-3 S0 은 'SP₀ 부재 확인 → mkdir SP₀ R R/tmp E2' 지만, §3-4 의 하네스 출력 (SP₀/c4env18r_outer/precheck/) 이 SP₀ 아래이고
      precheck 가 run 보다 먼저라 S0 때 SP₀ 는 반드시 있다. 그래서 'SP₀ 부모 있음 · SP₀ 없음' 확인과 SP₀ 한 단계 mkdir 을 절차 전체의 첫 쓰기인 하네스 precheck
      로 옮겼다 (어긋나면 쓰기 0 · rc 2). S0 (과 실행기 precheck) 은 SP₀ 가 링크 아닌 디렉터리 · 안이 c4env18r_outer 하나뿐 · R · E2 없음을 본다. 하네스 run 은
      precheck 가 만든 SP₀ · 출력 폴더가 있어야 하고 출력 폴더를 만들지 않는다 (v3 는 parents=True 로 만들었다).
   b. 승인 블록의 고정 도구 sha 를 넷 (K · Pf · G + env_profile) 으로 — 요청서 §3-5 의 2 는 셋 (작업 지시는 넷).
   c. request_rel = docs/REIL_C4_ENV_REBUILD_REQUEST_v2_20261215.md (아직 없는 파일 · 승인될 판의 이름이 정해지면 실행기 sha 고정 전에 이 한 줄을 고친다).
   d. 보호 파일에 재구축 요청서 v1 (eff01804…) 을 더함 (v3 가 v1 · v2 재봉인 요청서를 보호한 것과 같은 꼴 · 요청서 목록 밖).
   e. S0 의 diff 바탕 = v3 실행기 (00_runner_vs_v3.diff · NE 는 00_runner_vs_oct.diff).
   f. W1 (--no-optional-locks) · V3-N2 를 git status rc 까지 · V3-N1 은 문구를 좁히지 않고 코드를 문구 (모두 x 모드) 에 맞춤 · V3-N3 의 기록 꼴 [pid, 시작 시각].
   g. 기록 이름 (실행기가 정함): 09a_records_vs_nov.json (S9a 바이트 · D5 수) · 09c_probe_vs_seal.json · 09d_env_gate.json · 07_probe_diff/ (README.txt · 07_probe_diff.json · files/).
   h. S9d 는 rc 0 에 더해 보고의 ok · 대상 8 (이름 집합) 모두 같음 · 옵션 장치는 S7 · S8 시작 전 Pf sha 도 · D5 는 K records 보고의 RECORD 밖 수 (science · test_tools) = 0.

11. 파일
   - sandbox_lib.py        : 공통 틀 (코드 거울 · 샌드박스 · WRAPPER · KILL_DROP · 가짜 단계 · harness() · 스냅숏 · SP₀ 감시)
   - repro_v3_findings.py  : 재현 시험 8 (--target v3 | new) · red_repro_v3_repro_v3_findings.py = 첫 RED 때의 판 (7)
   - selftest_runner.py    : 샌드박스 자체 시험 74 (재현 시험 8 을 새 대상으로 포함)
   - mutation_proof_runner.py : 변이 증명 (대조군 + 변이 65)
   - make_diffs.py         : rebuild_*_vs_v3.diff 를 만든 스크립트
   - run_logged.py         : 기록 틀 (*.stdout.log · *.stderr.log · *.meta.txt — argv · cwd · TMPDIR 표지 · 시각 · HEAD · 입력 sha · rc)
   - dev1_*                : 개발 실행 1 차 (W1 을 찾음) · 그때의 실행기 사본
   실행 (이 폴더에서): /usr/bin/python3.11 -I -B selftest_runner.py --repo /home/user/Yonghoon-DEM-DFT
                       /usr/bin/python3.11 -I -B repro_v3_findings.py --target v3|new --repo /home/user/Yonghoon-DEM-DFT
                       /usr/bin/python3.11 -I -B mutation_proof_runner.py --repo /home/user/Yonghoon-DEM-DFT --jobs 2
   (저장소의 근거 폴더로 옮긴 뒤에도 --repo 로 저장소 뿌리를 주면 같다 — 시험은 저장소를 읽기만 하고 사본으로 돈다.)
