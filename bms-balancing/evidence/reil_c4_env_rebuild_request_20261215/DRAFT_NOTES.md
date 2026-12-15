# DRAFT_NOTES — `REIL-C4ENV-REBUILD-v1` 초안의 근거 · 가정 · 열린 질문 · 문서 사이 모순

작성: 2026-12-15 · 하위 에이전트 (읽기만 · 실행 0) · 기준 HEAD `d1b161e65f4ad1361a73c6ba4a964c92ac813880` (작업트리 깨끗 · porcelain 0 줄).
초안: `/tmp/claude-0/s/949229781174/scratchpad/c4env_2a/REIL_C4ENV_REBUILD_REQUEST_v1_draft.md`.
경로는 따로 적지 않으면 `bms-balancing/` 기준.

## 1. 읽은 것 (경로 · 줄 범위)

| 파일 | 읽은 범위 | sha256 (HEAD 바이트) |
|---|---|---|
| `/home/user/Yonghoon-DEM-DFT/CLAUDE.md` | 전체 (세션 알림으로 받음) | — |
| `docs/REIL_PREREQUISITES_STATUS_20261004.md` (709,601 B · 4,831 줄) | 머리줄 grep 전체 · :680–724 (§38 일부) · :3690–4118 (§135–§149 전부) · :4119–4158 (§150 · §151 앞) · :4351–4365 (§163) · :4702–4741 (§177–§178) · :4770–4832 (§180–§182) · 4366–4831 의 낱말 grep (`reil_env18` · RES-IF1 · 컨테이너 · SP) | `d90f6c44…` |
| `docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v2_20261215.md` | :1–35 · :108–210 | `4c87812c…` |
| `docs/REIL_C4_ENV_RESEAL_REQUEST_v3_20261130.md` (707 줄) | :1–40 · :72–707 (§0-v2 표 :39–71 만 건너뜀) | `d5e2c18b…` |
| `docs/REIL_C4_ENV_RESEAL_REQUEST_SEND_v3_20261130.md` | :56–70 · grep (판정 용어) | — |
| `docs/REIL_C4_ENV_RESEAL_RESULT_20261201.md` (186 줄) | 전체 | `7474585f…` |
| `docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md` (67 줄) | 전체 | `ecd18aed…` |
| `docs/REIL_C4A_EXEC_REQUEST_v2_20261208.md` | :146–153 · :622–633 · grep 줄 (자료 복원 · fetch · `c4e1/data` · U3 · :103 결속 블록) | — |
| `docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt` | :28–57 | — |
| `scripts/reil_c4_env_reseal_check.py` (583 줄) | 전체 | `b7458055…` |
| `scripts/reil_c6_profile.py` (260 줄) | 전체 | `408afc4b…` |
| `scripts/reil_c4a_env_gate.py` (450 줄) | 전체 | `ad0e38d5…` |
| `scripts/reil_c4_env_reseal_run.py` (706 줄) | :1–174 · :330–464 · grep (`APPROVAL_FENCE` · exists · request_rel) | `5641fb00…` |
| `scripts/reil_c4_env_reseal_harness.py` (209 줄) | :1–60 | `40936220…` |
| `scripts/reil_c4a_launch.py` (1,186 줄) | :1–75 · grep (`C6_LOCK` · `VENV` · `DATA` · `WORK` …) | `69f996ae…` |
| `scripts/reil_c4e1_launch.py` | :60–99 | — |
| `scripts/reil_c5_pilot.py` | :640–704 · grep (:37 · :54 · :60 · :65–66) | `73bee8dc…` (원장 기록값 · 다시 셈 안 함) |
| `scripts/reil_c4_env_compare.py` | :1–40 | `eff94d3d…` |
| `degradation-degeneracy/tools/env_profile.py` | 함수 목록 grep · 자료 참조 grep | `83b0d836…` |
| `evidence/reil_c4_env_20261124/00_s0_precheck.json` | 전체 | `c213840f…` |
| `evidence/reil_c4_env_20261124/00_bundled_check.json` | 전체 | `c74c312f…` |
| `evidence/reil_c4_env_20261124/07_emit.meta.json` | :1–40 · grep | — |
| `evidence/reil_c4_env_20261124_after/README.txt` | 전체 | — |
| `evidence/reil_c4_env_20261124/` · `…_after/` · `evidence/reil_c4_env_20261013/` | 파일 목록 · `09_records` · `09_test_tool_records` 의 wrapper 행 grep · 04a / 09a / 09b 의 경로 칸 grep | tree `c3360890…` · `a549bace…` · `df74b0e3…` |
| `reil_c6_rebuild_20261124/` | MANIFEST · lock 전체 · COBYQA_OPTIONS :1–67 · PROFILE 경로 / 판 grep · 11 파일 sha256 | tree `26ddf79a…` |
| `bms-balancing/.gitattributes` · `.gitignore` | grep (`reil_c4_env` · `*.log`) | — |
| `tests/` | grep (SP · `reil_env18` · env_gate · launch) | — |

## 2. 주장 → 근거

| 초안의 주장 | 근거 |
|---|---|
| 컨테이너 교체로 `SP₀` 의 venv · `pytest_t` · wheel · 자료 사본이 없다 | 원장 §177 :4707–4710 · `[관측]` `/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-…/` 아래 `scratchpad/` 없음 |
| 환경이 바뀌면 결속 무효 · 새 C4-ENV 승인 필요 | 정정 기록 :30 · :52–54 · 실행 요청서 v2 :150–152 · 원장 §38 :716 |
| 2a = 재구축 + 옛 봉인 확인 · 옵션 변경 0 | 옵션 요청서 v2 §6 :142–144 · §5-3 (가) :137 · 원장 §182 :4826–4829 |
| 새 컨테이너의 interpreter · deb · `dpkg -V` · ensurepip · 소스가 11 월 S0 과 같다 | `[관측 12-15]` sha256sum · stat · dpkg-query · dpkg -V (§6 명령) ↔ `NE/00_s0_precheck.json` :16–24 · :85–100 · :115–118 · `K:44–53` |
| `PIP_CERT` 파일이 다르다 (184,024 B · `a58aeb8d…` ↔ 186,636 B · `acf32680…`) | `[관측 12-15]` stat · sha256sum (경로 미출력) ↔ `NE/00_s0_precheck.json` :102–106 |
| `PYTHONUNBUFFERED` 는 11 월에도 자식에 넘겼다 | `NE/07_emit.meta.json` grep 1 건 · `NE/01_venv.meta.json` grep 1 건 |
| wrapper 첫 줄: 옛 119 / 123 B · 새 (`SPn`) 69 / 73 B | v3 §1-3 :161 · `[관측]` bash 문자열 길이 셈 (118 / 122 · 68 / 72 + 줄바꿈 1) |
| lock 의 record-sha 는 RECORD 원문의 sha → wrapper 바이트 (첫 줄 = venv 경로) 가 바뀌면 그 배포판 칸이 바뀐다 | `Pf:130` (`d['record']`) · `K:90–92` (`text_sha`) · 11 월 결과 §2 :58 (경로만 바뀐 10→11 월에 cffi · fonttools · numpy · pip 넷이 바뀜) · `NE/09_records/*` 의 `../../../bin/` 행 |
| `Pf check` 는 MANIFEST 대조 + 임시 폴더 emit + 파일별 바이트 대조 · 봉인 폴더 쓰기 0 | `Pf:237–250` (`tempfile.TemporaryDirectory` :240) |
| PROFILE 의 경로 칸은 wheel 빌드 경로뿐 | `NS/PROFILE.json` :7–8 · :11 · :17–18 · :21 · :30–31 · :34 · :41–42 · :45 (grep) |
| COBYQA 옵션 표의 `initial_tr_radius` planned = `"1.0"` | `NS/COBYQA_OPTIONS.json:35–40` · `Pf:32–33` |
| `K records` 는 고정 경로가 아니면 rc 2 | `K:559–560` (`NEW_VENV` `:35` · `NEW_TARGET` `:64`) |
| `K wrapper_check` 는 옛 · 새 경로 길이가 달라도 논리상 됨 (상수만 문제) | `K:160–173` (되돌린 바이트의 해시 · 크기를 옛 행과 대조) |
| `K seal` 의 옛 봉인은 10 월 고정 | `K:37` · `:565` |
| `K bundled` 보고에는 경로가 없다 → 같은 보고 바이트 기대 | `NE/00_bundled_check.json` 전체 (경로 칸 0) · `K:341–401` |
| `K wheels` 보고의 `dir` 칸은 절대 경로 | `NE/04a_wheels_science.json:3` |
| 게이트는 `SP₀/reil_env18/venv` · `pytest_t` 만 보고 11 월 보존 RECORD 와 바이트 대조 | `G:31` · `:50–60` · `:245–250` · `:303–304` |
| 게이트는 RECORD 밖 파일이 하나라도 있으면 다름 | `G:315–337` (`:333–334`) |
| 게이트 · launcher sha 가 C4-A 기록 · 실행 요청서에 결속 | `git grep -l ad0e38d5678067f7` · `69f996ae81fb1f46` 결과 (실행 요청서 v1 · v2 · `BOOTSTRAP_A.json` · `ALLOW_A_TABLE.json` · `evidence/reil_c4a_20261208/*`) |
| C4-A 의 앞단 identity 는 지금 lock 을 봉인 lock 과 바이트 대조 → 경로가 바뀌면 거부 | `scripts/reil_c5_pilot.py:674–678` |
| v3 실행기는 승인 블록 "정확히 하나" · 출력 폴더 부재 · 요청 커밋 뒤 `scripts/` 변경 0 을 요구 | `run:337–339` · `:453–455` · `:410–412` · `git diff --name-only 6b86fd4 HEAD -- bms-balancing/scripts …` = `reil_c4_h.py` · `reil_c4a_env_gate.py` · `reil_c4a_launch.py` · `reil_c4a_run.py` |
| v3 실행기 · 하네스의 경로 · 출력 · 요청서가 11 월 것으로 고정 | `run:53–61` · `:72` · `harness:37–41` |
| 대조기 v3 는 "이 세대 전용" | v3 §1-8 :275 · §8-2 :621–622 |
| 2a 의 도구는 REIL 자료를 참조하지 않는다 | `grep "xlsx\|util_LFP\|c4e1\|LFP"` → `Pf:11` (재지 않는 것) 한 줄뿐 (`env_profile.py` · `K` · `G` · run · harness 0) |
| 자료 복원 절차는 §163 U3 · 실행 요청서 v2 r4–r12 | 원장 §163 :4357–4360 · 실행 요청서 v2 :70–71 · :257 · :291–296 · :353 |
| 11 월 실측 · 디스크 | 원장 §146 :4005–4017 · 결과 §5 :108–132 |
| 게이트 0 회차 14.569 s · 해시 행 7,657 · 334,320,440 B | 원장 §150 :4133 |
| R6 (RECORD 밖 0 · 0 기준선 · 처분 나누기) 이 다음 세대의 할 일 | 원장 §149 :4114 · 결과 §9 R6 :185 |
| ENV18-V3-N1–N3 = 다음 세대 개정 때 | 원장 §144 :3967–3969 |
| RES-IF1 의 범위 = C4-A 의 b1 · b2 · c | 정정 기록 :40 · 원장 §172 의 `C4BS-N4` (:4580) |
| 판정 용어 다섯 · 차단 기준 | v3 발송문 :59–65 |
| ID 겹침 선례 | 원장 §180 :4778 |

## 3. 4(d) 의 답 — 근거 묶음

- **질문:** "새 봉인을 쓰지 않고 재구축 venv 를 옛 봉인에 대조" 가 기존 도구로 되는가, 아니면 게이트 · launcher 가 새 봉인 뒤에만 venv 를 받는가.
- **답:** 경로에 달렸다.
  - **(A) 옛 경로 문자열 `SP₀/reil_env18` 에 재구축:** 된다 — `Pf check reil_c6_rebuild_20261124` (`Pf:237–250` · 봉인 쓰기 0) · `K bundled` / `wheels` (인자) · `K records` (고정 경로가 맞음 · `K:559–563`) · `K seal --new <비교용>` · `G` (`G:31` · `:56` 가 그대로 맞음) 를 바이트 그대로 부를 수 있다. 기존 파일 수정 0.
  - **(B) 새 스크래치패드 · (C) 다른 고정 뿌리:** 안 된다 — `Pf check` 는 돌지만 lock · MANIFEST 가 설계상 다르다 `[추론]` · `K records` 는 rc 2 (`K:559–560`) · `G` 는 rc 1 (`G:245–250` · `:303–304` · 그리고 `G:31` 의 경로) · launcher (`reil_c4a_launch.py:46–54`) 와 C4-A 앞단 identity (`reil_c5_pilot.py:674–678`) 도 lock 바이트 때문에 거부 → **새 기록 · 새 고정값 (사실상 새 봉인 세대) 뒤에만** venv 를 받는다.
  - **어느 쪽이든:** 실행 오케스트레이션 (v3 실행기 · 하네스) 은 그대로 못 쓴다 (`run:337–339` · `:410–412` · `:453–455` · `:72` · `harness:40`) → 새 파일 세대가 필요하다.
- **확인하지 못한 것:** (A) 에서 RECORD · lock 이 실제로 11 월과 바이트로 같아질지는 실행 전에는 `[추론]` 이다 (같은 interpreter · 같은 wheel · 같은 경로 · pip 의 RECORD 생성이 결정적이라는 가정 — pyc 는 해시 없는 행이라 대조 밖).

## 4. 옛 `SP₀` 고정값 전수 (`b881d255-9513-5adc-9b14-3c0be18d7ad6` · HEAD `d1b161e6`)

- `scripts/` (6): `reil_c4_env_reseal_check.py:33` · `reil_c4_env_reseal_harness.py:38` · `reil_c4_env_reseal_run.py:53` · `reil_c4a_env_gate.py:31` · `reil_c4a_launch.py:46` · `reil_c4e1_launch.py:73`.
- `tests/` (1): `tests/test_reil_c4e1_launch.py:48`.
- `docs/*.py.txt` (29): `REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt:35` · `REIL_C4E1_E113_OUTER_DRAFT_20261104.py.txt:38` · `REIL_C4E1_E113_OUTER_DRAFT_v2_20261104.py.txt:45` ·
  `REIL_C4E1_LAUNCHER_CONTROLS_DRAFT_20261015.py.txt:26` · `…_v2_20261020.py.txt:32` · `…_v3_20261021.py.txt:35` · `…_v4_20261021.py.txt:36` · `…_v5_20261027.py.txt:36` · `…_v6_20261030.py.txt:38` · `…_v7_20261030.py.txt:43` · `…_v8_20261103.py.txt:48` ·
  `REIL_C4E1_LAUNCHER_DRAFT_20261015.py.txt:47` · `…_v2_20261020.py.txt:52` · `…_v3_20261021.py.txt:58` · `…_v4_20261021.py.txt:61` · `…_v5_20261027.py.txt:62` · `…_v6_20261030.py.txt:73` ·
  `REIL_C4E1_LAUNCHER_SKELETON_DRAFT_20261015.py.txt:27` · `…_v2_20261020.py.txt:27` · `…_v3_20261021.py.txt:27` · `…_v4_20261021.py.txt:27` · `…_v5_20261027.py.txt:27` ·
  `REIL_C4E1_STEP_RUNNER_DRAFT_20261020.py.txt:34` · `…_v3_20261021.py.txt:43` · `…_v4_20261021.py.txt:52` · `…_v5_20261027.py.txt:53` · `…_v6_20261030.py.txt:54` · `…_v7_20261030.py.txt:55` · `…_v8_20261103.py.txt:56`.
- `evidence/**.py` (32): `reil_c4_0a_20261013/00_step_runner.py:19` · `reil_c4_0a_fix_20261013/00_step_runner.py:19` · `reil_c4_0b1_20261013/00_step_runner.py:19` · `reil_c4_0b1_fix_20261013/00_step_runner.py:19` ·
  `reil_c4_0b1_fix2_20261014/00_step_runner.py:19` · `reil_c4_0b2_20261014/00_step_runner.py:23` · `reil_c4_0b2_fix_20261014/00_step_runner.py:23` · `reil_c4_env_20261013/00_runner.py:22` · `reil_c4_env_20261124/00_harness.py:38` ·
  `reil_c4_env_20261124/00_runner.py:53` · `reil_c4_env_reseal_v2_selftest_20261124/run1_reil_c4_env_reseal_run.py:44` · `reil_c4_env_reseal_v3_selftest_20261130/dev1_reil_c4_env_reseal_run.py:51` · `…/run1_reil_c4_env_reseal_run.py:51` ·
  `reil_c4a_20261208/00_outer.py:35` · `reil_c4a_exec_request_20261208/tools/binding.py:22` · `…/tools/check_request.py:27` · `…/v2/check_request_v2.py:27` · `reil_c4a_impl_20261208/b1/run_b1.py:15` · `…/b2/run_b2.py:18` · `…/c/run_c.py:24` ·
  `…/d/run_seal.py:17` · `…/env_gate/dev1_gate.py:30` · `…/mpl_cache/make_mpl_cache.py:16` · `reil_c4a_run_tools_20261208/build_ledger167.py:47` (문서 문자열) · `…/expand.py:17` · `reil_c4e0_20261014/00_step_runner.py:23` · `reil_c4e0_fix_20261014/00_step_runner.py:23` ·
  `reil_c4e1_0_20261030/00_step_runner.py:53` · `reil_c4e1_0b_20261103/00_step_runner.py:55` · `reil_c4e1_0b_a2_20261104/00_step_runner.py:56` · `reil_c4e1_20261105/00_outer.py:45` · `reil_c4e1_20261106/00_outer.py:45` (모두 `evidence/` 아래).
- `*.sh` 는 0. 기록 (`*.txt` 19 · `*.json` 등) · `.md` (docs 16 · evidence 3 · reviews 사본) 의 문자열은 고정값이 아닌 서술 · 관측이다. 기계 결속인 `.md` 한 자리: `docs/REIL_C4A_EXEC_REQUEST_v2_20261208.md:103` (v1 도 같은 꼴 · Phase A v1 의 끝난 결속).
- 저장소 밖 프로젝트: `degradation-degeneracy/docs/22p_gap/…` · `wiki/raw/…` 에 서술 · 사본만 (RUN_SCOPE 0).

## 5. 가정

| # | 가정 | 왜 필요한가 | 틀리면 |
|---|---|---|---|
| A1 | 2a 의 범위 = 옵션 요청서 v2 §6 의 2 + §5-3 (가) + 원장 §182 :4829 (새 봉인 · 옵션 변경 0) | 범위 정의 | 범위를 다시 그린다 |
| A2 | 2a 의 "old" = 11 월 기록 · 봉인 (`NE` · `NS`) · 10 월 기록은 `K` 의 내장 규칙으로만 쓰임 | 차이표의 기준 | — |
| A3 | interpreter sha 가 같으면 같은 세대 (저장소에 세대의 형식 정의 없음 · v3 §0 :74–76 은 interpreter 차이로 새 세대를 정함) | (A) 를 "같은 세대 재구축" 으로 부를 근거 | 새 세대로 다뤄야 함 → (A) 의 이점 일부 사라짐 (Q1) |
| A4 | PyPI 의 같은 파일 이름 = 같은 바이트 (재업로드 불가) · 같은 판에 새 wheel 이 더해지지 않음 | S4 기대 | S4 에서 멈춤 (fail-closed) |
| A5 | pip 의 RECORD · wrapper 생성은 같은 wheel · interpreter · 경로에서 결정적 · pyc 는 해시 없는 행 | (A) 의 "차이 0" 기대 | S9a · S9d 에서 멈춤 |
| A6 | 보고 파일 바이트 같음 (`00_bundled_check` · `09a`) 은 추론 | 관측으로만 씀 | 판정에 쓰지 않으므로 영향 없음 |
| A7 | `SP₀` 아래 쓰기가 이 세션에서 허용됨 | (A) 의 S0 | S0 에서 멈춤 → 1저자 질문 (B 자동 전환 없음) |
| A8 | 봉인 (Sobol · 합성 COBYQA bool) 은 CPU 에 무관 (`Pf:12` 의 설계 의도) | (가)-호스트 분류 | S8 · S9c 에서 멈춤 |

## 6. 이 초안을 쓰며 실행한 명령 (밝힘)

- 읽기 전용 셸: `git branch` · `git log` · `git rev-parse` · `git diff --name-only` · `git grep` (계수 · 파일 이름) · `ls` · `wc` · `sha256sum` · `stat` · `du -sb` · `df -B1` · `mount` · `find /tmp/claude-0/-home-user-…` (깊이 3) · `grep` · `sed -n` · `awk` (원장 줄 고르기).
- 시스템 정보 읽기: `dpkg-query -W` · `dpkg -V python3.11-venv` · `ldd --version` · `uname -r` · `uname -m` · `/proc/cpuinfo` 의 model name · `nproc` · `compgen -e` (환경 변수 **이름만**) · `PIP_CERT` 가 가리키는 파일의 크기 · sha256 (경로 · 값은 출력하지 않음) · `~/.netrc` 유무.
- **해석기 호출 2 회 (저장소 스크립트 아님 · 쓰기 0):** `/usr/bin/python3.11 -c 'import sys;print(sys.version)'` 1 회 (판 문자열) · 명령 실수로 생긴 빈 입력의 `python3 -` 1 회 (실행한 코드 0). 둘 다 지시의 허용 목록 (ls · wc · sha256sum · git 읽기) 밖이라 적어 둔다.
- 쓰기: `mkdir -p /tmp/claude-0/s/949229781174/scratchpad/c4env_2a` 와 이 폴더의 두 파일뿐.
- **하지 않은 것:** 저장소 스크립트 · 시험 · 근거 도구 실행 0 · venv · pip · 설치 0 · 네트워크 0 · git fetch / pull / commit / push 0 · 저장소 파일 수정 0 · `LFP_Data.xlsx` · `util_LFP*` 열기 0 · COMSOL 0.
- **밝힘:** `git grep -c b881d255 -- bms-balancing/reviews` (일치하는 파일 수만 셈 — 출력 342) 는 `reviews/` 의 모든 추적 파일 내용을 검색했으므로 그 안의 `util_LFP` 사본도 검색 대상이었다. 내용은 출력되지 않았고 열어 읽지 않았다. 그 밖의 내용 검색은 `!*util_LFP*` 를 빼거나 `scripts/` · `tests/` · `docs/` · `evidence/` 로 좁혔다 (저장소의 사본은 모두 `reviews/` 아래 — 원장 §178 :4729).

## 7. 열린 질문 (저장소 · 읽기로 정할 수 없음)

1. `SP₀` (= `/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-…/scratchpad`) 아래 쓰기를 이 세션의 샌드박스가 허용하는가 `[미확인]` · 그 부모 (하네스의 `started` · `tasks/`) 를 하네스가 세션 중에 정리하는가 `[미확인]`.
2. 새 컨테이너의 네트워크 규칙이 `pypi.org` · `files.pythonhosted.org` 를 허용하는가 `[미확인 · 시험 안 함]`.
3. PyPI 가 지금도 같은 28 + 4 파일을 같은 pip 선택으로 내는가 (판마다 뒤에 더해진 wheel 이 없는가) `[추정: 같음]`.
4. CPU 가 11 월과 다른가 (11 월은 CPU 를 기록하지 않음) — 봉인이 정말 CPU 무관인가 `[추정: 무관]`.
5. 2a 결과의 재결속을 원장 § 만으로 할지, 짧은 결속 기록 문서를 둘지 (D6 의 꼴).
6. 2b 에서 RES-IF1 확인의 적용 범위를 "C4-A b1 · b2 · c" 밖 (옵션 v2 구현 시험) 으로 넓히는 문구 — 2a 밖이지만 2b 요청서가 다뤄야 함.
7. (B) 를 고르면 11 월 → 12 월 대조기 세대의 상수 (옛 = `NE` · `NS` · `SP₀` · 새 = `SPn` · 선언 행 0 · 판 같음) 와 게이트 개정 (`G:31` · PINS `G:34–35`) 의 설계 — v1 은 설계하지 않음.
8. (A) 를 계속 쓸 때, 세션 ID 가 바뀐 다음 컨테이너에서는 `SP₀` 의 부모가 없을 수 있다 — 그때 `mkdir -p` 를 허용할지 (이번 v1 은 "부모 없으면 멈춤").

## 8. 문서 사이 모순 · 긴장

| # | 내용 | 자리 | 초안의 처리 |
|---|---|---|---|
| M1 | 게이트의 옛 경로를 언제 고치나 — 원장 §180 은 "재구축 때 고친다", 옵션 요청서 v2 §5-2 는 "이름 · 줄은 구현 요청에서 확정" (= 2b), 결속 갱신표의 게이트 행은 "새 경로 · 재봉인 기록 · v2 MANIFEST" | 원장 :4798 · 옵션 요청서 v2 :118 · :128 | (A) 면 고칠 것 없음 · (B) · (C) 면 2b (§5-6 · Q5) |
| M2 | 옵션 요청서 v2 §5-3 (가) 는 "컨테이너 차이 (경로 · 해석기 위치)" 를 전제하지만, 관측상 해석기 위치 · sha 는 같고 경로 차이는 (A) 로 피할 수 있다 | 옵션 요청서 v2 :137 · `[관측 12-15]` | §1-3 · D1 |
| M3 | "같은 경로 문자열을 두 세대에 쓰지 않는다" — (A) 는 같은 세대일 때만 이 원칙과 맞는데, 세대의 형식 정의가 없다 | v3 §1-3 :164 · v3 §0 :74–76 | 가정 A3 · Q1 |
| M4 | 정정 기록 · 게이트의 "통과시키려고 다시 설치 · 고치기 · 다른 경로로 바꾸는 일은 하지 않는다" ↔ 2a 의 재설치 + 게이트 실행 | 정정 기록 :54 · `G:13` | 승인된 새 절차 · 게이트 통과 ≠ 재결속 (§4-5 · Q7) |
| M5 | 정정 기록 :8 은 "`SP` = 요청서 v3 §1-3 의 세션 스크래치" 라 적었는데, 컨테이너 교체 뒤 이 세션의 스크래치는 `SPn` 이다 — 문서의 `SP` 는 "지금 세션의 스크래치" 가 아니라 :61 의 **문자열 그대로** 로 읽어야 한다 | 정정 기록 :8 · :61 · 실행 요청서 v2 :150 | 머리말 줄임에 `SP₀` 를 문자열로 정의 |
| M6 | 실행 요청서 v2 :150 은 SP 상수를 가진 프로그램을 셋 (launcher_a 46 · 외곽 v3 35 · RES-IF1 도구 31) 이라 적었지만, 게이트가 sha 로 적재하는 대조기 `K:33` 에도 있다 (게이트는 `K` 의 경로 상수를 쓰지 않으므로 기능 결함은 아님 · 목록이 불완전) | 실행 요청서 v2 :150 · `K:33` · `G:80–87` | §5-1 에 모두 적음 |
| M7 | RECORD 밖 실행 경로 관련 파일: 재봉인 대조기 규칙은 "멈춤이 아님 (채택 보류)", 게이트는 "하나라도 있으면 다름 (rc 1)" — 두 기준이 같이 있다 | v3 §1-8 :266 · v3 §3 :508 · `G:333–334` | D5 — 2a 는 게이트 쪽 (멈춤) 으로 통일 제안 |
| M8 | 원장 §177 은 "C4-ENV 재구축 · 재봉인 (선례 §135–§149)" 이 필요하다고 적었지만, 옵션 요청서 v2 §6 은 2a 를 재구축 + 옛 봉인 확인 (새 봉인 없음) 으로, 최종 봉인을 3 단계로 나눴다 — 낱말 차이 | 원장 :4709 · 옵션 요청서 v2 :143–146 | 초안은 v2 §6 (나중 · 1저자 확인 §182) 을 따른다 |
| M9 | (사소) 원장 §146 의 파일 호스트 문구 ↔ v3 §1-5 | 원장 :4018–4019 · v3 :204–205 | 이미 §147 :4051–4052 에서 정정 — 살아 있는 모순 아님 |
| M10 | (사소) 지시문은 "`docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt:35`" 를 고정값으로 들었는데, 같은 초안의 `:53` · `:54` (`WORK` · `WORK_A`) 도 그 줄에 기대어 같은 영향을 받는다 | 외곽 초안 :35 · :53–54 | §5-3 에 같이 적음 |

## 9. 제안 절차 요약 (최종 보고용)

1. 1저자: D1 경로 (권고 A) · D3 (실행기 · 하네스를 v1 발송 전에 작성) 등 D1–D9 결정.
2. (승인 뒤) 보존 규칙 커밋 → 새 실행기 · 하네스 (v3 대비 최소 diff · 새 파일 · 새 승인 울타리 `c4env-rebuild-approval`) → 재현 시험 먼저 · 합성 샌드박스 시험 · 변이 증명 (실행 0) · v3 비차단 셋 정정.
3. 요청서 v2 (코드 sha 고정) → Codex · agy 두 창 같은 본문 → 대조표 → 엇갈림 1저자.
4. 실행 승인 문안 + 원장 승인 블록 (별도 커밋) → push.
5. 하네스 precheck 1 회 (쓰기 0) → run 1 회: S0 (`SP₀` 한 단계 만들기 · 대조 · `K bundled`) → S1 venv → S2 · S3 PyPI 내려받기 (네트워크는 여기뿐) → S4 `K wheels` (설치 전) → S5 · S6 설치 → S7 `Pf emit` 저장소 밖 비교용 → S8 `Pf check reil_c6_rebuild_20261124` (`check OK` 기대) → S9a `K records` + RECORD 34 ↔ 11 월 원문 바이트 → S9b `K seal` (비교용) → S9c 비교용 11 ↔ 옛 봉인 11 바이트 → S9d 게이트 `G` (rc 0 기대) → S10 `E2` 만 커밋 (봉인 폴더 0).
6. 커밋 뒤 관측 (재실행 0) · 결과 보고서 (11 월 → 12 월 차이표 · 기대 차이 0 · 호스트 차이는 기록만) → 두 창 결과 검토 → 1저자 확인 → 재결속 (2b 의 환경).
7. 어느 단계든 예상 밖 차이 = 첫 원인 · 멈춤 · 재시도 · fallback (A → B 포함) 0 · 자동 채택 0. 옵션 · 봉인 · 기존 파일 · 자료는 건드리지 않는다.
