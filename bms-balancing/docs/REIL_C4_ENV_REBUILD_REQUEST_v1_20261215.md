# REIL C4-ENV 재구축 요청서 v1 — 새 컨테이너에서 봉인 venv 재구축 · 옛 C6 봉인 (`reil_c6_rebuild_20261124` · SciPy 1.17.1) 그대로 확인 · 옵션 변경 0 (요청 ID `REIL-C4ENV-REBUILD-v1`) · 2026-12-15

> 초안은 하위 에이전트 (읽기만 · 실행 0 · 근거 `evidence/reil_c4_env_rebuild_request_20261215/DRAFT_NOTES.md`) · 주 세션이 핵심 사실을 다시 대조했다 (원장 §183 — 옛 세션 폴더는 있고 `scratchpad/` 만 없음 · `K:559–560` · v3 실행기 `:72` · `:337–339` · `:410–412` · `:453–455` · 원장 :708 · 요청서 v3 :164 · 정정 기록 :30 · :52–54 · 실행 요청서 v2 :150–152 · `G:13` · `:333–334`).
> 기준 커밋 HEAD `d1b161e6` (원장 709,601 B · `d90f6c44…` · §182 까지). 아래 `path:line` 은 모두 그 커밋의 바이트다 (경로는 `bms-balancing/` 기준 · 아니면 저장소 뿌리 기준으로 적는다).
> **근거:** 원장 §182 (1저자 "ㅇㅇ ㄱㄱ" — 옵션 요청서 v2 정정 효력 · 2a 착수) · `docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v2_20261215.md` (`4c87812c…`) §6 의 2 (2a) · §5-3 (가).
> **승인 경계:** 이 문서는 어떤 실행의 승인도 아니다 — venv · 내려받기 · pip · 설치 · emit · check · 게이트 · precheck · 재구축 · 실행기 / 하네스 작성 · 자료 복원 0. 실행은 §3-7 문안과 원장의 승인 블록 (별도 커밋) 으로만 받는다.
> **표지:** `[관측 12-15]` = 이 초안을 쓰며 새 컨테이너에서 읽기만 한 값 (precheck 를 대신하지 않는다) · `[추론]` = 저장소 코드 · 기록을 읽고 끌어낸 것 (실행으로 확인 안 됨) · `[추정]` = 근거가 약한 짐작 · `[미확인]` = 저장소 · 읽기로 정할 수 없음.
> 줄임: `SP₀` = `/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad` (요청서 v3 §1-3 · 정정 기록 :61 의 문자열) · `SPn` = `/tmp/claude-0/s/949229781174/scratchpad` (새 컨테이너의 이 세션 스크래치패드) ·
> `NS` = 옛 C6 봉인 `reil_c6_rebuild_20261124/` · `NE` = 11 월 실행 기록 `evidence/reil_c4_env_20261124/` · `OE` = 10 월 기록 `evidence/reil_c4_env_20261013/` · `K` = 대조기 v3 `scripts/reil_c4_env_reseal_check.py` ·
> `G` = 환경 게이트 (RES-IF1) `scripts/reil_c4a_env_gate.py` · `Pf` = `scripts/reil_c6_profile.py`.

## §0 요약

- **왜:** 2026-12-15 세션이 새 컨테이너로 옮겨져 이전 스크래치패드 `SP₀` 가 통째로 없다 — 봉인 venv `SP₀/reil_env18/venv` · 시험 도구 `SP₀/reil_env18/pytest_t` · wheel · REIL 자료 사본 `SP₀/c4e1/data` (원장 §177 :4707–4710).
  C4-A v4 의 환경 결속 (정정 기록 `docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md` :30 · :52–54) 은 "환경이 다시 바뀌면 이 결속은 무효이고 새 C4-ENV 승인이 필요하다" 다.
  C4-A 실행 요청서 v2 :150–152 도 "SP 가 지워졌거나 venv 가 바뀌었으면 멈춘다 — 재설치 · 재봉인 · 고치기는 하지 않는다 (새 C4-ENV 승인 필요)" 라고 적었다. **이 요청이 그 새 C4-ENV 승인 요청이다.**
- **2a 가 하는 일:** 같은 interpreter 에 옛 lock 의 30 배포판 (같은 판 · 같은 wheel) 과 시험 도구 4 를 다시 깔고, 옛 C6 봉인 `NS` (MANIFEST `44e7900e…` · SciPy 1.17.1 · COBYQA 옵션 표 `0317d11b…` · Sobol 6) 이
  그 환경에서 **바이트 그대로 다시 만들어지는지** (`Pf check NS`) · RECORD 34 가 11 월 보존 원문과 같은지 · RES-IF1 게이트가 고친 데 없이 통과하는지 확인한다 (옵션 요청서 v2 §5-3 (가)).
- **2a 가 하지 않는 일:** 옵션 변경 (`initial_tr_radius` 는 1.0 그대로 — 0.1 은 2b · 3 단계 · 옵션 요청서 v2 §6) · 새 봉인 (저장소에 봉인 폴더를 만들지 않음) · 기존 파일 수정 (도구 · 봉인 · 기록 · 정정 기록) ·
  자료 복원 · pytest · C4-A · Phase A v2 · C4-B · COMSOL.
- **가장 큰 갈림 — 경로 (D1 · §7):**
  - **(A) 옛 경로 문자열 재현 (권고):** venv 를 정확히 `SP₀/reil_env18/venv` 에 다시 만든다. interpreter 가 11 월과 같으므로 `[관측 12-15]`, wrapper 첫 줄 · RECORD · lock 이 11 월과 바이트로 같아질 것으로 본다 `[추론]` →
    기대 차이 0 · 기존 판정 도구 (`K` · `Pf` · `G`) 를 **고치지 않고** 그대로 부른다 · 기존 파일의 경로 고정값 변경 0.
  - **(B) 새 스크래치패드:** venv 를 `SPn/reil_env18/venv` 에. wrapper 13 행의 해시 · 크기 (첫 줄 119 / 123 B → 69 / 73 B) · RECORD 6 · lock 의 record-sha 4 칸 · MANIFEST 1 칸이 달라진다 `[추론]` →
    `Pf check NS` 는 설계상 `check FAIL (2)` · `K records` 는 사용 오류 (rc 2) · `G` 는 다름 (rc 1). 새 대조기 세대와 게이트 개정이 먼저 필요하다.
- **4(d) 의 답 (새 봉인 없이 옛 봉인 대조가 기존 도구로 되는가):** **(A) 일 때만 된다.** (B) · (C) 에서는 게이트 · launcher 가 새 기록 · 새 고정값 (사실상 새 봉인 세대) 뒤에만 venv 를 받는다. 어느 안이든
  실행 순서를 맡는 실행기 · 하네스는 그대로 못 쓴다 (v3 실행기의 승인 블록 · 출력 폴더 · 보호 규칙 — §2-3) → **새 실행기 · 하네스 세대 (새 파일)** 가 필요하다.

## §1 무엇이 남았고 무엇이 사라졌나

### 1-1. 저장소에 그대로 있는 것 (커밋된 바이트 · `[관측 12-15]` sha256 · git tree 를 다시 셈)

| 대상 | 식별 | 쓰임 |
|---|---|---|
| 옛 C6 봉인 `NS` (11 파일) | tree `26ddf79ad449…` · MANIFEST `44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e` · lock `d550457a…` · PROFILE `4fd9d29e…` · COBYQA_OPTIONS `0317d11b…` · SOBOL `88765472…` · `.npy` 6 | 2a 의 대조 기준 (읽기만) |
| 11 월 실행 기록 `NE` | tree `c3360890de50…` · 1,358,260 B · `00_s0_precheck.json` `c213840f…` · `09a_records.json` `73fad19d…` · `09_records/` 30 · `09_test_tool_records/` 4 | 기대값의 원천 (게이트 PINS · `G:34–35`) |
| 11 월 커밋 뒤 관측 `evidence/reil_c4_env_20261124_after/` | tree `a549bace0d81…` · README · `11_after_commit.json` · 하네스 출력 사본 | 관측 경계의 선례 |
| 10 월 기록 `OE` | tree `df74b0e340c2…` · `04_artifacts_science.json` `5bacb312…` · `04_artifacts_test.json` `82b4271a…` · `09_records/` 30 · `10_test_tool_records/` 4 | `K` 의 기준 (wheel 기대 · RECORD 규칙) |
| 설치 고정 목록 `evidence/reil_p0_20261006/01_venv_constraints.txt` | `db63333b…` (28 줄) | `pip -c` |
| 대조기 v3 `K` | 35,438 B · `b7458055…` (= 게이트 PIN · `G:36`) | bundled · wheels · records · seal |
| 프로필 스크립트 `Pf` · `degradation-degeneracy/tools/env_profile.py` | `408afc4b…` · `83b0d836…` | emit · check (lock 머리줄의 env_profile sha) |
| 환경 게이트 `G` | 21,268 B · `ad0e38d5…` (원장 §150 :4123) | RES-IF1 다섯 대상 확인 |
| v3 실행기 · 하네스 | `scripts/reil_c4_env_reseal_run.py` `5641fb00…` · `…_harness.py` `40936220…` | 새 세대의 바탕 (diff) — 그대로는 못 씀 (§2-3) |
| v3 합성 시험 기록 `evidence/reil_c4_env_reseal_v3_selftest_20261130/` | tree `dfa1a21a6b1d…` (selftest · mutation proof · 샌드박스 시험 틀) | 새 세대 시험의 바탕 |

### 1-2. 사라진 것 (`SP₀` 아래 · 원장 §177 :4707–4709 · §163 :4354)

| 대상 | 무엇이었나 | 2a 와의 관계 |
|---|---|---|
| `SP₀/reil_env18/venv` · `…/pytest_t` | 봉인 venv (CPython 3.11.18 · lock 30) · 시험 도구 4 (`--target`) | **2a 가 다시 만든다** |
| `SP₀/reil_env18/wheels` · `wheels_test` · `tmp` | 내려받은 wheel 28 + 4 · 임시 | 2a 가 다시 받는다 (네트워크 · §3-6) |
| `SP₀/reil_env18/11_after_commit.json` · `SP₀/c4env18_outer/` | 11 월 커밋 밖 기록 · 하네스 출력 | 사본이 `…_after/` 에 있다 (잃은 것 없음) |
| `SP₀/c4e1/data` | REIL 자료 사본 (`LFP_Data.xlsx` · `util_LFP.py`) | **2a 와 무관** — §6 |
| `SP₀/c4a` | C4-A 작업 폴더 | 무관 |
| `SP₀/reil_c4env/` | 10 월 (3.11.17) 세대 venv — §163 때 이미 없음 | C4 에 쓰지 않는다 (원장 §149 :4110) |
| 창 운영 규칙 파일 · 보조 스크립트 | 스크래치에만 있던 것 | 보조 둘은 §177 :4709–4710 에서 다시 만듦 |

### 1-3. 새 컨테이너에 있는 것 (`[관측 12-15]` · 읽기만 — precheck 가 다시 잰다)

| 항목 | 지금 | 11 월 S0 기록 (`NE/00_s0_precheck.json`) | 같음? |
|---|---|---|---|
| `/usr/bin/python3.11` | 일반 파일 · 6,644,312 B · `ca969be9adfbddc0a593745da84da0348a4c2baf849daae18806a344708934c4` · `3.11.18 (main, Oct 26 2026, 15:28:55) [GCC 13.3.0]` | 같은 값 (:85–100) | 같음 |
| deb | `python3.11-minimal` · `libpython3.11-stdlib` · `python3.11-venv` = `3.11.18-1+noble1` (`libc6 2.39-0ubuntu8.12`) | 같은 셋 (:16–20 · libc6 deb 판은 기록 없음) | 같음 |
| `dpkg -V python3.11-venv` | `??5??????   /usr/lib/python3.11/ensurepip/_bundled/pip-24.0-py3-none-any.whl` 한 줄 | 같음 (:21–24) | 같음 |
| ensurepip 묶음 | pip `9c51d6ad…` 2,106,360 B · setuptools `e147c054…` 1,256,281 B | 같음 (`K:44–53`) | 같음 |
| ensurepip · venv 소스 | `0f4e3b95…` · `8671bc58…` | 같음 (:115–118) | 같음 |
| libc · 기계 | glibc 2.39 · x86_64 | 같음 | 같음 |
| 커널 | `6.18.44-fc-v1782` | (판정 밖 · 재시작마다 바뀜 — 정정 기록 :45) | 기록만 |
| CPU | `Intel(R) Xeon(R) Processor @ 2.30GHz` · 4 | 11 월 기록 없음 | 기록만 (§4-1) |
| `PIP_CERT` 파일 (경로는 적지 않음) | 184,024 B · `a58aeb8d…` | 186,636 B · `acf32680…` (:102–106) | **다름** — 판정 밖 (§4-1) |
| 환경 변수 이름 (값 0) | CA `CURL_CA_BUNDLE` · `REQUESTS_CA_BUNDLE` · `SSL_CERT_FILE` · PIP `PIP_CERT` · `PIP_CONFIG_FILE` · 프록시 `HTTPS_PROXY` · `https_proxy` · `NO_PROXY` · `no_proxy` · PYTHON* 는 `PYTHONUNBUFFERED` 뿐 (뺄 넷 0) | CA · PIP 같은 셋 (:26–35) · `PYTHONUNBUFFERED` 는 11 월에도 넘김 (`NE/07_emit.meta.json`) | 같음 — 단 이 칸의 이름만 비교했다 (프록시 류 · 비밀 형태 이름의 전체 목록 (:36–72 의 꼴) 은 precheck 가 다시 센다) |
| `~/.netrc` | 없음 | 없음 | 같음 |
| 여유 디스크 | 59,712,737,280 B | 25,768,771,584 B | 시작 조건 (≥ 4,000,000,000) 충족 |
| `SP₀` 의 부모 `/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/` | **있다** (root · `drwx------` · 안에 하네스의 `started` · `tasks/`) · `SP₀` (`scratchpad/`) 는 **없다** | — | (A) 의 전제 (§3-2) |

- 결론 `[관측 12-15]`: interpreter · deb · ensurepip · 소스가 11 월 S0 과 같다. 옵션 요청서 v2 §5-3 (가) 가 예상한 "해석기 위치" 차이는 관측되지 않았다. 남는 컨테이너 차이는 경로 (`SP₀` → `SPn`) · `PIP_CERT` 파일 · 커널 · 디스크다.

## §2 이전 재봉인 (원장 §135–§149) 과 이번에 다시 쓰는 것

### 2-1. 11 월 절차 요약

| § | 일 | 결과 · 고정된 것 |
|---|---|---|
| §135 :3697–3708 | C4-A 착수 전 환경 확인 — venv 없음 · interpreter 3.11.17 → 3.11.18 | 단계 a 전에 멈춤 · 재봉인 요청 권고 (§38 의 "환경이 바뀌면 별도 C4-ENV 승인") |
| §136 :3712–3737 | 요청서 v1 · 새 대조기 (이 세대 전용 상수) · 자체 시험 52 / 52 · 변이 13 / 13 | ensurepip pip wheel 이 deb 뒤 바뀜 (`cacert.pem` 한 행) 발견 |
| §137 :3742–3779 | Codex 사전 검토 `REVISION_REQUIRED…` | ENV18-N1 (CA 는 `PIP_CERT` 하나로) · N2 (`10_end` / `11_after_commit` 분리) · **Q4 실행기 · 바깥 하네스를 실행 승인 전에 고정해 정적 검토** |
| §138–§139 :3783–3814 | 1저자 "권고대로해요" (A 안 잔여 위험 수용) → v2 · 대조기 v2 · 실행기 · 하네스 · 샌드박스 시험 22 / 22 · 변이 11 / 11 | 승인 블록 방식 (원장에 하나 · 실행기는 sha 를 품지 않음) |
| §140–§141 :3818–3891 | 두 창 (Codex · agy) 같은 본문 → 둘 다 `REVISION_REQUIRED` | index · 하네스 종료 · 승인 본문 변경 · S10 보호 재검사 등 |
| §142–§143 :3895–3939 | 1저자 "다 권고대로 해줘" → v3 (재현 시험 먼저) · 대조기 63 / 63 · 19 / 19 · 실행기 38 / 38 · 31 / 31 | v3 고정값: 실행기 `5641fb00…` · 하네스 `40936220…` · 대조기 `b7458055…` · 요청서 v3 `d5e2c18b…` |
| §144 :3943–3975 | agy 한 창 `ACCEPT` (Codex 불가 · 1저자 회차 한정 결정) | 비차단 P3 셋 ENV18-V3-N1–N3 = "다음 세대 개정 때" |
| §145 :3979–3999 | 실행 승인 "요청서 v3 §6 대로 실행 승인" · 승인 블록 (커밋 `0e0e914`) | 범위: precheck 1 · run 1 · emit 1 · check 1 · 1,800 s · 2,000,000,000 B · 재시도 · fallback 0 |
| §146 :4003–4023 | precheck rc 0 (1.628 s) · run rc 0 (38.776 s) · 대조 다섯 모두 `allowed_only` | 새 봉인 `NS` · 실행기 커밋 `1b0ce10` (97 파일) · 디스크 556,220,297 B · 자동 채택 없음 |
| §147–§148 :4027–4096 | 결과 보고서 · v4 결속 정정 기록 · agy 한 창 → `ACCEPT_IF` (RES-IF1 · RES-N1) | RES-IF1 = C4-A b1 · b2 · c 직전마다 읽기 전용 확인 (fail-closed) |
| §149 :4100–4117 | 1저자 "궝고" → 정정 기록 덧붙임 (`ecd18aed…`) · 새 봉인 채택 · C4 연결 | C4 환경 = `NS` + `SP₀/reil_env18/venv` + `pytest_t` · ENV-P2-01 OPEN 유지 · R6 (RECORD 밖 0 · 0 기준선 · 처분 나누기) 를 다음 세대에 |
| §150 :4123–4135 | 게이트 `G` 작성 (RED 0 / 43 → GREEN 45 / 45 · 변이 32 / 32) · 실환경 0 회차 rc 0 (14.569 s · 해시 행 7,657 · 읽은 바이트 334,320,440) | 게이트의 운영 선례 |

### 2-2. 11 월 venv 를 만든 방법 (요청서 v3 §1-3–§1-7 · §2-2 · 실행기 `production_plan` `scripts/reil_c4_env_reseal_run.py:51–144`)

- interpreter `/usr/bin/python3.11` (`-I`) 의 `venv` + ensurepip 묶음 (pip 24.0 · setuptools 79.0.1 · A 안 — 묶음을 그대로 쓰고 `cacert.pem` 한 행만 선언 · v3 §1-8 :242 · §7 Q3 :566).
- 과학 wheel 28: `pip download --index-url https://pypi.org/simple --only-binary=:all: -c 01_venv_constraints.txt` + 최상위 7 (`numpy==2.4.6 scipy==1.17.1 pandas==3.0.5 openpyxl==3.1.5 matplotlib==3.11.2 seaborn==0.13.2 pymoo==0.6.2` · run :64) →
  S4 에서 `OE/04_artifacts_science.json` 과 이름 · 크기 · sha256 정확 집합 대조 → `pip install --no-index --find-links` (설치 단계 네트워크 0).
- 시험 도구 4 (`pytest==9.1.1 pluggy==1.6.0 iniconfig==2.3.0 pygments==2.21.0` · run :65): `--no-deps` 로 받아 `--target pytest_t` (과학 venv 밖 · lock 30 불변 · v3 §1-4 :174–176).
- 해시 고정 설치 (`--require-hashes`) 는 쓰지 않았다 — 무결성은 설치 **전** S4 의 sha 대조가 맡는다 (v3 §1-5 :199).
- 자식 env 규칙 (v3 §1-5 :182–192): 비밀 형태 이름 · `PIP_CERT` 밖의 `PIP_*` · CA 넷 · PYTHON* 넷을 뺀다 · `PIP_CONFIG_FILE=/dev/null` · `--no-cache-dir --disable-pip-version-check`.
- 판정 도구 (identity · old→new):
  - `K bundled` (ensurepip 묶음 ↔ 10 월 설치 RECORD · 선언 1 행 · `K:341–401`) · `K wheels` (`K:404–421` · 인자로만 정함) · `K records` (RECORD 30 + 4 ↔ 10 월 원문 · wrapper 규칙 · 설치 바이트 · `K:262–336`) ·
    `K seal` (10 월 봉인에서 정해진 자리만 바꾼 기대 바이트 ↔ 새 봉인 · `K:453–509`).
  - `Pf emit` (`Pf:222–234` · 빈 폴더에만) · `Pf check` (`Pf:237–250` · MANIFEST 대조 + 임시 폴더에 emit 을 다시 + 파일마다 바이트 대조 · 봉인 폴더에 쓰기 0).
  - 채택 뒤 읽기 전용 확인 = `G` (11 월 기록 · 봉인 기준 · `G:146–366`).
  - 10 월 도구 `scripts/reil_c4_env_compare.py` (`eff94d3d…`) 는 알려진 약점 넷 (원장 §38 :695–703 · ENV-P2-02) 때문에 부르지 않는다 (v3 §1-8 :276 · 보호만).

### 2-3. 이번에 그대로 쓰는 것 · 바꿔야 하는 것 (근거 `path:line`)

| 도구 | 옛 SP 고정 | (A) 에서 | (B) 에서 |
|---|---|---|---|
| `K bundled` | 없음 (인자 · `BUNDLED` 상수 `K:44–57`) | **그대로** — 기대: 11 월 `00_bundled_check.json` (`c74c312f…`) 과 같은 보고 `[추론]` | 그대로 |
| `K wheels` | 없음 (인자 · `K:404–421`) | **그대로** (`--expect OE/04_artifacts_*.json` · 11 월 = 10 월 기록 · §146) | 그대로 |
| `K records` | **있음** — CLI 가 `--venv` · `--target` = `NEW_VENV` · `NEW_TARGET` (`SP₀/reil_env18/…`) 이 아니면 사용 오류 rc 2 (`K:33–35` · `:64` · `:559–560`) | **그대로** (경로가 같음) — 10 월 기준 + 11 월 허용 규칙 (`K:561–563`) | **못 씀** (rc 2) — 새 대조기 세대 필요 (11 월 기준 · 새 경로 상수 · 선언 행 0) |
| `K seal` | `OLD_SEAL` = 10 월 봉인 (`K:37` · `:565`) · `--new` 는 인자 | **그대로** — 비교용 출력 (§3-3 S7) 을 `--new` 로 | 못 씀 (기대 lock 이 다름) |
| `Pf emit` · `check` | 없음 (`REPO` 는 `__file__` · `Pf:28` · 출력은 argv) | **그대로** — `check NS` 의 기대 `check OK` `[추론]` | 그대로 부를 수 있으나 기대 = `다름: MANIFEST.json` · `다름: REIL_C6.lock.txt` · `check FAIL (2)` `[추론]` |
| `G` (RES-IF1) | **있음** — `G:31` → `:56` venv · target | **그대로** — 기대 rc 0 (대상 8 같음) `[추론]` | 못 씀 — 디스크 RECORD ≠ 보존 원문 (`G:245–250`) · 설치 바이트 ≠ 행 (`G:303–304`) → rc 1. `SP` · PINS (`G:34–35`) 개정 + 새 기록 뒤에만 |
| v3 실행기 | **있음** (`run:53`) | **못 씀** — ① 승인 블록이 원장에 "정확히 하나" 여야 하는데 그 하나는 v3 의 것 (`run:337–339` · §145) ② 출력 `NE` · `NS` 가 이미 있음 → `path_exists` (`run:453–455`) ③ 요청 커밋 `6b86fd4` 뒤 `scripts/` 가 바뀜 (`reil_c4_h.py` · `reil_c4a_env_gate.py` · `reil_c4a_launch.py` · `reil_c4a_run.py` — `git diff --name-only 6b86fd4 HEAD`) → 보호 경로 변경 (`run:410–412`) ④ 요청서 경로가 v3 로 고정 (`run:72` · `:382–383`) | 같음 |
| v3 하네스 | **있음** (`harness:38`) · 실행기 경로 고정 (`:40`) | **못 씀** — 새 실행기를 부를 수 없음 | 같음 |

- 그래서 2a 에는 **새 실행기 · 하네스 세대 (새 파일)** 가 필요하다 (§3-5). (A) 에서는 그것만 새 코드이고, 판정 도구 셋 (`K` · `Pf` · `G`) 은 바이트 그대로 부른다 — 승인 블록에 그 sha 를 적는다.
- 대조기 v3 는 "이 세대 전용 · 범용 자동 복원 검사기가 아니다" (v3 §8-2 :621–622). (A) 는 같은 세대 (같은 interpreter · 같은 경로 · 같은 10 월 기준) 를 같은 상수로 대조하는 것이라 그 범위 안이라고 본다 `[추론]` — 검토 질문 Q3.

### 2-4. 다시 쓰는 절차 · 기준 (11 월 그대로)

- 자식 env 규칙 (v3 §1-5) · 시간 원점 · 단계 배정 · 사후 초과 탐지 · 디스크 표본 · S10 의 순서 (PRE_COMMIT · 비밀값 검사 · 5 s 보호 · add 전 index · 스테이지 집합 · 변경 집합) · 커밋 밖 `11_after_commit.json` (v3 §1-9 :279–341).
- 중지 조건 1–15 (v3 §3 :489–507) · "멈춤이 아닌 것" (`adoption_hold`) 은 2a 에서 바꾼다 (D5 · §4-3).
- 결과 제출 7 조건 + 복원 규칙 6 항 (v3 §4 :513–526 · §8-3 :624–633 · 원장 §38 :707–716) · 자동 채택 없음.
- 보존 규칙 커밋을 바이트보다 먼저 (`bms-balancing/.gitattributes:299–317` 의 `-text` 선례) · 재현 시험 먼저 (`/finding`) · 합성 샌드박스 시험 (가짜 명령 · 임시 git 저장소 · 저장소 밖) · 변이 증명.
- 하네스는 Bash 도구가 부른다 — precheck 전경 (도구 timeout 300,000 ms) · run 배경 (2,400,000 ms) (v3 §2-1 :360–361).

### 2-5. 11 월 기록 폴더의 구성 (`NE` · `…_after` — 파일 이름 · 무엇인가 · 2a 의 `E2` 가 같은 꼴을 잇는다)

| 기록 | 무엇 |
|---|---|
| `NE/00_approval.json` | 원장 승인 블록 사본 (§145) · 블록 커밋 · t0 (결과 보고서 §1 :27) |
| `NE/00_precheck_before_t0/` (`outer_return.json` · `stdout.log` · `stderr.log`) | 하네스 precheck 원문을 S0 이 복사한 것 |
| `NE/00_s0_precheck.json` (`c213840f…` = 게이트 PIN `G:34`) | S0 읽기 대조 — interpreter · deb · `dpkg -V` · 소스 sha · `PIP_CERT` 크기 / sha · 이름 갈래 넷 · 보호 tree 14 · 파일 7 · 여유 · HEAD |
| `NE/00_porcelain_start.txt` · `10_porcelain_end.txt` | 시작 (0 줄) · 끝 (69 줄) 작업트리 원문 (결과 보고서 :38–40) |
| `NE/00_runner.py` · `00_harness.py` · `00_runner_vs_oct.diff` | 고정 실행기 · 하네스 사본 · 10 월 실행기 대비 diff (`c382ee7a…`) |
| `NE/00_bundled_check.*` (`.json` · `.meta.json` · `.stdout.log` · `.stderr.log`) | S0 의 `K bundled` 보고 · 호출 기록 |
| `NE/01_venv.*` · `02_download_science.*` · `03_download_test.*` · `05_install_science.*` · `06_install_test.*` · `07_emit.*` · `08_check.*` | 단계마다 meta (argv · cwd · 넘긴 / 뺀 env 이름 · 실행기가 넣은 값 · 시각 · rc · timeout · 정리 표지) + stdout / stderr 원문 (결과 보고서 :36) |
| `NE/04a_wheels_science.json` · `04b_wheels_test.json` (+ meta / log) | S4 의 `K wheels` 보고 (28 · 4) |
| `NE/09_records/` (30) · `09_test_tool_records/` (4) | 새 RECORD 원문 보존 (S9a) — 게이트 · 2a 의 바이트 대조 기준 |
| `NE/09a_records.json` (`73fad19d…` = 게이트 PIN `G:35`) · `09b_seal.json` (+ meta / log) | S9a `K records` · S9b `K seal` 보고 |
| `NE/10_end.json` | 커밋 전 기록 (PRE_COMMIT · S10 PENDING · du 표본 · 보호 대조) |
| `…_after/README.txt` · `11_after_commit.json` · `harness_precheck/` · `harness_run/` · `bash_tool_run_output.txt` | 커밋 밖 기록 (커밋 rc · SHA · S10 · 전체 · 디스크 판정) · 하네스 출력 원문 · Bash 도구 배경 출력 (README 의 파일 표 · 크기 · sha) |

## §3 2a 절차 (명령은 적기만 한다 — 실행 0)

### 3-1. 전체 순서

| # | 무엇 | 승인 | 실행 |
|---|---|---|---|
| P0 | 이 요청서 v1 (문서) | — | 0 |
| P1 | 1저자 결정 D1–D9 (§7) · 특히 D1 경로 · D3 코드 작성 시점 | 1저자 원문 (원장 §) | 0 |
| P2 | 새 실행기 · 하네스 세대 작성 (v3 대비 diff) · 보존 규칙 커밋 먼저 · 재현 시험 먼저 → 합성 샌드박스 시험 · 변이 증명 | 1저자 원문 ('작성 · 합성 시험' 범위 — §138 선례) | 합성 시험만 (venv · pip · 네트워크 0) |
| P3 | 요청서 v2 (코드 sha 고정 · v1 검토 반영) → 두 창 (Codex · agy · 같은 본문 · 규율 8) → 대조표 → 엇갈림은 1저자 | — | 0 |
| P4 | 실행 승인 (§3-7 문안) → 원장에 승인 블록 하나 (별도 커밋 · 새 이름 · §3-5) → push | 1저자 원문 + 블록 | 0 |
| P5 | 하네스 precheck 1 회 (읽기만 · 쓰기 0) → 문제 0 이면 run 1 회 (S0–S10) | P4 | **이때만** |
| P6 | 커밋 뒤 관측 (재실행 없이 문서 커밋) · 결과 보고서 (11 월 → 12 월 차이표) → 결과 검토 (두 창) | — | 0 |
| P7 | 1저자 확인 → 재결속 기록 (원장 §) — 재구축 venv 를 2b 의 환경으로 · 그 전에는 쓰지 않음 | 1저자 원문 | 0 |
| → | 2b (구현 요청 · 옵션 v2 · 고정값 갱신) — 이 요청 밖 | 따로 | — |

- D3 를 "같이" 로 정하면 P2 를 P3 앞에 끝내 v1 + 코드를 한 회차로 보낸다 (11 월은 v1 에 실행기가 없어 §137 Q4 로 한 회차가 더 들었다).

### 3-2. 경로 (D1)

| | (A) 옛 경로 문자열 재현 — 권고 | (B) 새 스크래치패드 | (C) 세션과 무관한 고정 뿌리 |
|---|---|---|---|
| 뿌리 `R` | `SP₀/reil_env18` (11 월과 같은 문자열) | `SPn/reil_env18` | 예: `/opt/reil/reil_env18` 등 (이름은 1저자) |
| 만드는 것 | `SP₀` 한 단계 (부모는 있어야 함 · 없으면 멈춤 — 만들지 않음) · `R` · `R/tmp` | `R` · `R/tmp` | 뿌리 · `R/tmp` |
| wrapper 첫 줄 | 11 월과 같음 (119 / 123 B · v3 §1-3 :161) | `#!SPn/reil_env18/venv/bin/<python\|python3.11>` 69 / 73 B (−50 B) `[추론 · 길이 셈]` | 뿌리 길이에 따라 |
| 기대 차이 (봉인 · RECORD) | 0 `[추론]` | wrapper 13 행 (해시 · 크기) · RECORD 6 (cffi · fonttools · numpy · pip · pygments · pytest) · lock record-sha 4 칸 (cffi · fonttools · numpy · pip) · MANIFEST lock 항목 1 `[추론]` | (B) 와 같은 꼴 |
| 판정 도구 | `K` · `Pf` · `G` 그대로 | 새 대조기 세대 + 게이트 개정 필요 | 같음 |
| 기존 고정값 변경 | 0 | 필요 (§5) — 2b 로 | 필요 · 다음 컨테이너부터는 0 |
| 복원 규칙 1 (§38 :708 "기존 절대 경로 고정") | 맞음 — "같은 세대의 재구축" 으로 낼 수 있다 | 다름 → 새 세대 (v3 §8-3 :628 "경로 · 계수가 다르면 같은 복원이 아니다") | 다름 → 새 세대 |
| 남는 위험 | 이 세션의 지정 스크래치패드 밖 쓰기 · 샌드박스가 막는지 `[미확인]` · 하네스 소유 폴더 아래 · 경로만 보고 11 월 / 12 월 venv 를 가를 수 없음 (기록 · 시각 · 폴더 이름으로 가른다) | 2a 판정이 무거움 · 컨테이너마다 반복 | 이번엔 (B) 만큼 무거움 |

- (A) 의 표기 규칙: 기록 · 보고서에 "`SP₀` 는 **다시 만든 경로 문자열**이다 — 이전 컨테이너의 파일이 아니다" 를 적는다. (A) 에서 막히면 (`SP₀` 부모 없음 · `SP₀` 이미 있음 · mkdir 실패) S0 에서 첫 원인으로 멈추고 묻는다 — **(B) 로 자동 전환하지 않는다** (v3 §3 :510 "새 경로 fallback" 금지).
- 링크 (`SP₀` → `SPn` 심볼릭 링크) 안은 기각: venv 의 `sys.executable` · 첫 줄이 링크 경로 · 실제 경로 중 무엇이 될지 이 초안에서 확정하지 못했고 `[미확인]`, 게이트의 링크 규칙 (`G:292–294`) 과 부딪힐 수 있다.

### 3-3. 단계 (A 기준 · cwd `/home/user/Yonghoon-DEM-DFT` · 줄임은 머리말 + `V` = `R/venv/bin/python` · `P` = `/usr/bin/python3.11 -I -B` · `C` = 설치 고정 목록 · `E2` = `evidence/reil_c4_env_rebuild_20261215` (D9) · `PR` = `R/probe_emit` · `X` · `I` = v3 §2-2 :468 그대로)

| 단계 | 명령 (적기만 함) | 배정 s | 네트워크 | 기대 (A) |
|---|---|---|---|---|
| S0 | precheck 바깥 반환 확인 · 승인 블록 (새 이름 · §3-5) · HEAD · index 스테이지 0 · 보호 tree / 파일 (§3-5) · interpreter · deb · `dpkg -V` · 소스 sha (= `NE/00_s0_precheck.json` 의 값) · `PIP_CERT` 있음 (크기 · sha 만 기록) · 이름 기록 · 부재 확인 (`SP₀` · `R` · `E2` · 하네스 출력) · `SP₀` 부모 있음 · 여유 ≥ 4,000,000,000 B → `mkdir SP₀ R R/tmp E2` (있으면 실패) → 시작 기록 → `P K bundled --bundled /usr/lib/python3.11/ensurepip/_bundled --out E2/00_bundled_check.json` | 60 | 0 | `allowed_only` · 보고 바이트 = `NE/00_bundled_check.json` (관측 · 판정 밖 `[추론]`) |
| S1 | `/usr/bin/python3.11 -I -m venv R/venv` | 120 | 0 | rc 0 |
| S2 | `V -I -m pip download X I --only-binary=:all: --dest R/wheels -c C numpy==2.4.6 scipy==1.17.1 pandas==3.0.5 openpyxl==3.1.5 matplotlib==3.11.2 seaborn==0.13.2 pymoo==0.6.2` | 480 | **PyPI** | rc 0 · `Downloading` 줄 모두 이름 꼴 |
| S3 | `V -I -m pip download X I --only-binary=:all: --no-deps --dest R/wheels_test pytest==9.1.1 pluggy==1.6.0 iniconfig==2.3.0 pygments==2.21.0` | 120 | **PyPI** | rc 0 |
| S4 | a `P K wheels --wheels R/wheels --expect OE/04_artifacts_science.json --out E2/04a_wheels_science.json` · b 시험 도구 (`OE/04_artifacts_test.json` → `E2/04b_wheels_test.json`) | 30 | 0 | 28 · 4 정확 집합 · `allowed_only` (설치 전 · 다르면 멈춤) |
| S5 | `V -I -m pip install X --no-index --find-links R/wheels -c C` (최상위 7) | 300 | 0 | rc 0 |
| S6 | `V -I -m pip install X --no-index --find-links R/wheels_test --no-deps --target R/pytest_t` (넷) | 120 | 0 | rc 0 |
| S7 | `V bms-balancing/scripts/reil_c6_profile.py emit R/probe_emit` (env `TMPDIR=R/tmp` · `PYTHONDONTWRITEBYTECODE=1`) — **저장소 밖 비교용 출력 · 봉인 아님** | 180 | 0 | `emit OK` · 11 파일 |
| S8 | `V bms-balancing/scripts/reil_c6_profile.py check bms-balancing/reil_c6_rebuild_20261124` (같은 env) — 옛 봉인은 읽기만 (`Pf:237–250`) | 180 | 0 | **`check OK` · rc 0** |
| S9a | `P K records --venv R/venv --target R/pytest_t --records-out E2/09_records --test-records-out E2/09_test_tool_records --out E2/09a_records.json` → 실행기가 `E2/09_records/*` ↔ `NE/09_records/*` (30) · 시험 4 를 바이트 대조 | 120 (S9 합) | 0 | `allowed_only` · **34 / 34 바이트 같음** · 보고 sha = `73fad19d…` (관측 · 판정 밖 `[추론]`) |
| S9b | `P K seal --new R/probe_emit --new-records E2/09_records --records-report E2/09a_records.json --out E2/09b_seal.json` | (S9) | 0 | `allowed_only` (10 월 봉인에서 다시 끌어낸 기대 = 11 월 봉인 · S8 · S9c 와 겹침 — 뺄지는 Q2) |
| S9c | 실행기 (stdlib): `PR` 11 파일 ↔ `NS` 11 파일 바이트 · 크기 · sha 표 | (S9) | 0 | **11 / 11 같음** |
| S9d | `P bms-balancing/scripts/reil_c4a_env_gate.py --out E2/09d_env_gate.json` (`G` 그대로 · 읽기만) | (S9) | 0 | **rc 0 · 대상 8 같음** (해시 행 7,657 · RECORD 밖 0 / 0 · MANIFEST `44e7900e…`) |
| S10 | 커밋 전 기록 (`E2/10_end.json` PRE_COMMIT) · 보호 경로 끝 대조 (작업트리 포함 · `NS` tree 그대로) · 비밀값 검사 (`PIP_CERT` 경로 · 프록시 값 포함) · 남은 몫 ≥ 5 s 일 때만 add 전 index 확인 → `git add -f E2` (**봉인 폴더 없음**) → 스테이지 blob = 디스크 · 집합 = `E2` 파일 → 로컬 커밋 → 변경 집합 대조 → (커밋 밖) `R/11_after_commit.json` | 90 | 0 | 커밋 1 (E2 만) |

- 합계 1,800 s (v3 §2-2 와 같은 배정 · S9 120 s 안에 S9a–S9d — 11 월 S9a 1.32 s · S9b 0.265 s · 게이트 0 회차 14.569 s · 원장 §146 · §150). push 는 한도 밖 · 기록만.
- emit 1 (S7) + check 1 (S8) = 합성 COBYQA 2 회 · Sobol 경로 2 벌 (v3 §1-7 :233–236 과 같은 셈 · REIL 자료 0).
- (B) 를 고르면 S8 의 기대가 `check FAIL (2)` 로 바뀌고 S9a · S9b · S9d 는 지금 도구로 할 수 없다 — v2 에서 새 대조기 세대 (11 월 기준 · `SPn` 상수 · 선언 행 0 · wrapper 의 크기 변화) 를 설계해야 한다. 이 v1 은 (B) 를 설계하지 않는다.

### 3-4. 출력 위치

| 무엇 | (A) 위치 | 커밋 |
|---|---|---|
| venv · 시험 도구 · wheel · 임시 · 비교용 emit · 커밋 밖 기록 | `R/venv` · `R/pytest_t` · `R/wheels` · `R/wheels_test` · `R/tmp` · `R/probe_emit` · `R/11_after_commit.json` | 안 함 (저장소 밖) |
| 하네스 출력 | `SP₀/c4env18r_outer/precheck/` · `…/run/` (11 월의 `c4env18_outer` 와 이름을 가른다 · `r` = rebuild) | 안 함 → 사본을 `E2_after` 로 |
| 실행 기록 | `E2` = `bms-balancing/evidence/reil_c4_env_rebuild_20261215/` (00_* · 단계 meta / log · 04a / b · 09_records 30 · 09_test_tool_records 4 · 09a · 09b · 09c 표 · 09d 게이트 보고 · 10_end) | S10 이 커밋 |
| 커밋 뒤 관측 | `bms-balancing/evidence/reil_c4_env_rebuild_20261215_after/` | 사후 문서 커밋 (재실행 0) |
| S8 이 다르다고 할 때만 | `PR` 의 다른 파일 사본 → `E2/07_probe_diff/` (README: "봉인 아님 · 비교용") | S10 이 커밋 |
| 새 봉인 | **없음** — 저장소에 봉인 폴더를 만들지 않는다 | — |

### 3-5. 새 실행기 · 하네스 세대 (P2 · 작성은 따로 승인 · 이름은 제안)

- 새 파일 `scripts/reil_c4_env_rebuild_run.py` · `scripts/reil_c4_env_rebuild_harness.py` — v3 (`5641fb00…` · `40936220…`) 를 바탕으로 한 최소 diff · `rebuild_vs_v3.diff` 를 근거 폴더에 둔다. v3 파일은 고치지 않는다 (11 월 실행 증거 · `NE/00_runner.py` 와 짝).
- 바꿀 자리 (`[제안]`):
  1. 경로: `R` = D1 의 뿌리 · 하네스 출력 `SP₀/c4env18r_outer` · `E` = `E2` · `N` 없음 (봉인 쓰기 0) · `PR` = `R/probe_emit`.
  2. 승인 블록: **새 울타리 이름** ```` ```c4env-rebuild-approval ```` · `kind` `C4ENV_REBUILD_EXECUTION` · 칸 = 요청서 경로 · sha · 요청 커밋 · 실행기 · 하네스 sha + **부르는 고정 도구 셋의 sha** (`K` `b7458055…` · `Pf` `408afc4b…` · `G` `ad0e38d5…`) · 사용자 원문. 11 월 울타리 (```` ```c4env-reseal-approval ```` · §145) 는 세지 않는다.
  3. 보호 목록에 더함: `NS` (tree `26ddf79a…`) · `NE` (tree `c3360890…`) · `…_after` (tree `a549bace…`) · v3 근거 폴더 (tree `dfa1a21a…`) · v1–v3 요청서 sha · v3 실행기 · 하네스 · 대조기 sha · `G` · `Pf` · `env_profile.py` · 정정 기록 (`ecd18aed…`) · 옵션 요청서 v2 (`4c87812c…`) · C4-A v1 기록 `evidence/reil_c4a_20261208/` (tree `a0e845ce…`) · 10 월 것 (v3 목록 그대로).
  4. S7 출력 = `PR` · S8 대상 = `NS` · S9a–S9d 추가 (§3-3) · S10 의 add 대상 = `E2` 만.
  5. 옵션 변경 0 장치 (§4-4) · `SP₀` 부모 있음 / `SP₀` 없음 확인 · 처음 쓰기 전 거부.
  6. v3 의 비차단 P3 셋을 고친다 (D7 · §144): V3-N1 (낡은 주석 · `x` 모드 문구) · V3-N2 (`11_after_commit` 의 `protected_changed` 를 일찍 대입 · `git diff --cached` rc 검사) · V3-N3 (하네스 sweep 의 (pid, 시작 시각) 키 · `prctl` argtypes).
- 시험 (재현 시험 먼저 · 합성 · 저장소 밖 · `[제안]` 새 사례): 새 울타리만 셈 · 11 월 울타리 무시 · 봉인 폴더 쓰기 0 (add 집합 = `E2`) · S8 실패 → 첫 원인 + `07_probe_diff` · S9c 불일치 → 멈춤 · S9d rc ≠ 0 → 멈춤 ·
  `SP₀` 부모 없음 / `SP₀` 있음 → rc 2 · 쓰기 0 · 옵션 변조 (비교용 `COBYQA_OPTIONS.json` 의 planned 1.0 이 아님 · `Pf` sha 다름) → 멈춤 · V3-N2 · N3 재현. 바탕 = `evidence/reil_c4_env_reseal_v3_selftest_20261130/` 의 `selftest_runner.py` · `mutation_proof_runner.py` 틀.
- 근거 폴더 (제안) `evidence/reil_c4_env_rebuild_selftest_20261215/` · 보존 규칙 (`-text`) 커밋을 바이트보다 먼저.

### 3-6. 네트워크 · 시간 · 디스크

- **네트워크는 S2 · S3 뿐:** `pypi.org` (`--index-url https://pypi.org/simple`) · wheel 파일 호스트 (11 월 관측 = pip 이 처리한 Link 의 호스트 `files.pythonhosted.org` · 독립 감사 아님 · 원장 §146 :4018–4019). 에이전트 프록시 경유 · CA 는 `PIP_CERT` 하나 (v3 §1-5 :193–200).
  - **이 초안은 도달 가능 여부를 시험하지 않았다** `[미확인]`. 막혀 있으면 S2 가 rc ≠ 0 → 첫 원인 · 멈춤 · 재시도 0 → 1저자에게 환경 설정을 묻는다.
  - PyPI 의 같은 판에 그 뒤 새 wheel (다른 태그) 이 올라왔으면 pip 이 다른 파일을 고를 수 있다 `[추정 — 위험 낮음]` → S4 에서 설치 전에 멈춘다 (fail-closed).
  - push (결과 커밋) 는 run 밖 · 기록만 (v3 §1-9 :281–282).
- **시간:** 전체 1,800 s (S10 포함 · t0 = S0 첫 명령 직전) · precheck 실행기 60 s · 하네스 90 s · run 하네스 1,860 s (종료 시도 시작 시각) · 11 월 실측 38.776 s + 게이트 약 15 s `[추론]`.
- **디스크:** 2,000,000,000 B (`R` · `E2` · 하네스 출력 · 비교용 emit 합산 · 표본 최대 · 연속 peak 아님) · 11 월 표본 최대 556,220,297 B · 시작 조건 여유 ≥ 4,000,000,000 B (`[관측 12-15]` 59,712,737,280 B).

### 3-7. 실행 승인 문안 (초안 · 자리표시 `<…>` 는 P2 · P3 뒤 채움)

> 이 문서 (`<요청서 v<k> 경로>` · sha `<64 hex>`) 의 고정 표와 범위로 C4-ENV 재구축 1 건만 승인합니다. 경로는 `<D1 의 결정>` 이며 fallback 은 없습니다.
>
> 확인된 interpreter (`/usr/bin/python3.11` · `ca969be9…`) 에 옛 C6 봉인 lock 의 30 배포판을 같은 판으로, 10 월 기록과 이름 · 크기 · SHA256 이 같은 wheel 로만 준비하고, 시험 도구 넷을 `--target` 으로 둡니다. ensurepip pip wheel 의 출처 미확인은 남는 위험으로 압니다 (원장 §138).
>
> 옛 C6 봉인 `reil_c6_rebuild_20261124` (MANIFEST `44e7900e…`) 은 읽기만 하고 고치지 않으며, 새 봉인을 만들지 않습니다. COBYQA 옵션은 바꾸지 않습니다 (`initial_tr_radius` 1.0 그대로).
>
> 실행은 요청 커밋에 고정된 실행기 (`<sha>`) · 하네스 (`<sha>`) 와, 고치지 않은 대조기 v3 (`b7458055…`) · 프로필 스크립트 (`408afc4b…`) · 환경 게이트 (`ad0e38d5…`) 로만 하며, 원장에 승인 블록 하나를 넣은 뒤 precheck 1 회 → run 1 회만 부릅니다.
>
> emit 1 회 (저장소 밖 비교용 · 봉인 아님) 와 check 1 회 (옛 봉인 대상) 만 허용하며, check 내부를 포함해 합성 COBYQA 2 회 · Sobol 경로 2 벌임을 수용합니다. pytest · 변이 시험 · C5 재측정은 포함하지 않습니다. 네트워크는 S2 · S3 의 PyPI 뿐입니다.
>
> 전체 1,800 초 · 디스크 2,000,000,000 B 를 한도로 합니다. 예상 밖 차이 · 실패 · 한도 초과는 첫 원인과 확보된 기록을 남기고 멈춥니다. 재시도 · 판 완화 · 다른 interpreter · 새 경로 fallback · 코드 수정은 하지 않습니다.
>
> old (11 월 기록) → new 차이표와 게이트 보고를 제출하고 멈춥니다. 결과 검토 수용과 1저자 확인 전에는 재구축 venv 를 C4 · 2b 환경으로 쓰지 않습니다.
>
> REIL 원자료 · `util_LFP.py` · 자료 복원 · C4-A · Phase A v2 · 옵션 v2 · C4-B · COMSOL 은 승인하지 않습니다.

## §4 기대 차이와 판정 (fail-closed)

### 4-1. 범주

| 범주 | 뜻 | 처리 |
|---|---|---|
| **(가)-0 같아야 함** | 봉인 · RECORD · wheel · interpreter 처럼 11 월과 바이트로 같아야 하는 것 | 하나라도 다르면 첫 원인 · 멈춤 · 채택 안 함 |
| **(가)-호스트** | 컨테이너가 바뀌어 달라지는, 봉인 · 설치 바이트에 닿지 않는 값 — 커널 · 부팅 시각 · CPU · `PIP_CERT` 파일 크기 / sha · 환경 변수 이름 집합 · 여유 디스크 · 이 세션의 스크래치패드 경로 `SPn` · 시각 · 디스크 표본 | 판정 밖 · **기록만** (이름 · 크기 · sha · 값 없음) |
| **(가)-경로** | (B) · (C) 에서만 — 경로 문자열이 바뀌어 생기는 정확히 정해진 차이 | (A) 에는 없다. (B) 를 고르면 v2 에서 허용 집합을 정확 바이트로 고정 (§3-3 끝) |
| **그 밖** | 위에 없는 모든 차이 · 설명 안 된 차이 | **멈춤** (옵션 요청서 v2 §5-3 "설명 안 된 차이가 있으면 보류") |

- (나) 의도한 차이 (옵션 v2 · `COBYQA_OPTIONS.json` · 구현 파일 5 · MANIFEST) 는 **2a 에 없다** — 3 단계 (옵션 요청서 v2 §5-3 (나) · §6 의 4). 2a 에서 (나) 꼴의 차이가 보이면 "그 밖" 이다.

### 4-2. old (11 월) → new (2a) 차이표의 꼴 (결과 보고서에 이 표를 채운다)

| # | 항목 | old (기록 · sha) | (A) 기대 | (B) 기대 `[추론]` | 범주 · 판정 단계 |
|---|---|---|---|---|---|
| 1 | interpreter (경로 · 링크 · 크기 · sha · 판 · 빌드 · 컴파일러 · 구현 · 시스템 · 기계 · libc) | `NE/00_s0_precheck.json` :85–100 | 같음 (`[관측 12-15]` 같음) | 같음 | (가)-0 · precheck · S0 |
| 2 | deb 3 · `dpkg -V` 한 줄 · ensurepip / venv 소스 sha | 같은 파일 :16–24 · :115–118 | 같음 | 같음 | (가)-0 · S0 |
| 3 | ensurepip 묶음 2 (`K bundled`) | `NE/00_bundled_check.json` `c74c312f…` (`allowed_only`) | `allowed_only` · 보고 바이트 같음 (관측) | 같음 | (가)-0 · S0 |
| 4 | 과학 wheel 28 · 시험 wheel 4 (이름 · 크기 · sha) | `OE/04_artifacts_*.json` (= 11 월 · 원장 §146 :4008) | 정확 집합 · 차이 0 | 같음 | (가)-0 · S4 (설치 전) |
| 5 | RECORD 원문 30 + 4 | `NE/09_records/` · `NE/09_test_tool_records/` (13,398 행) | **바이트 같음 34 / 34** | 6 다름 (wrapper 13 행만) | (A) (가)-0 · (B) (가)-경로 · S9a |
| 6 | 해시 있는 행 = 설치 바이트 | 7,657 행 (`NE/09a_records.json`) | 7,657 모두 같음 | 같은 수 (wrapper 는 새 바이트와) | (가)-0 · S9a · S9d |
| 7 | RECORD 밖 파일 (site-packages · `pytest_t`) | 0 · 0 (원장 §149 :4114 의 기준선) | 0 · 0 | 0 · 0 | (가)-0 · S9a · S9d (D5) |
| 8 | `REIL_C6.lock.txt` | `d550457a…` (4,117 B) | 같음 | record-sha 칸 4 (cffi · fonttools · numpy · pip) 만 다름 | (A) (가)-0 · (B) (가)-경로 · S8 · S9c |
| 9 | `PROFILE.json` (판 · 빌드 · 플랫폼 · 패키지 · BLAS / LAPACK · COBYQA 구현) | `4fd9d29e…` · 경로 칸은 wheel 빌드 경로 (`/opt/_internal/…` · `/project/…`) 뿐 — 설치 위치와 무관 | 같음 | 같음 | (가)-0 · S8 · S9c |
| 10 | `COBYQA_OPTIONS.json` (옵션 8 · `initial_tr_radius` planned `"1.0"` · 구현 파일 4 sha · 합성 호출 bool) | `0317d11b…` (`NS/COBYQA_OPTIONS.json:35–40`) | 같음 — **옵션 변경 0** | 같음 | (가)-0 · S8 · S9c · §4-4 |
| 11 | `SOBOL_PHASE_A.json` · `.npy` 6 | `88765472…` · `916ac373…` 외 5 | 같음 | 같음 | (가)-0 · S8 · S9c |
| 12 | `MANIFEST.json` | `44e7900e…` | 같음 | lock 항목 1 만 다름 | (A) (가)-0 · (B) (가)-경로 |
| 13 | `Pf check NS` | 11 월 `08_check` = `check OK` (자기 봉인 대상) | `check OK` · rc 0 | `다름: MANIFEST.json` · `다름: REIL_C6.lock.txt` · `check FAIL (2)` | S8 |
| 14 | 게이트 `G` 대상 8 (pins · interpreter · deb · libc · records · installed · unlisted · seal) | 원장 §150 :4133 (0 회차 rc 0) | rc 0 · 8 같음 | 쓰지 못함 (rc 1 이 설계상 나옴) | (가)-0 · S9d |
| 15 | 경로 문자열 `SP₀/reil_env18/…` | 11 월 | 같음 (다시 만든 문자열 · 표기 규칙 §3-2) | `SPn/reil_env18/…` | (A) 기록 · (B) (가)-경로 |
| 16 | 호스트 (커널 · 부팅 · CPU · `PIP_CERT` · 이름 집합 · 여유 디스크 · `SPn`) | 11 월 S0 · meta | 기록만 (`PIP_CERT` 는 이미 다름 `[관측 12-15]`) | 같음 | (가)-호스트 |
| 17 | 시간 · 디스크 · 단계 rc · 바깥 반환 | 11 월 §146 표 | 한도 안 | 한도 안 | v3 §1-9 · §4 조건 5 |

- 보고 파일 바이트 같음 (행 3 · S9a 의 `09a` sha = `73fad19d…`) 은 `[추론]` 이라 **관측으로만** 적는다 (판정은 도구 판정 + 행 5 · 8–12 의 직접 바이트 대조). 판정에 넣을지는 검토 질문 Q2.
- CPU 가 11 월과 다를 수 있다 (11 월은 CPU 를 적지 않았다). 봉인은 "같은 판의 다른 기계에서도 같아야 하는 것만" 담는다 (`Pf:12`) — 그래도 Sobol · 합성 COBYQA 의 결과가 다르면 (가)-호스트로 설명하지 않고 **멈춘다**.

### 4-3. 중지 조건 (v3 §3 :489–507 의 1–15 그대로 + 2a 덧붙임)

16. `SP₀` 의 부모가 없음 · `SP₀` 가 이미 있음 · `mkdir` 실패 (A) — S0 · 쓰기 전 (rc 2) 또는 첫 쓰기에서 첫 원인.
17. S8 이 `check OK` 가 아님 (A) — 다른 파일 사본을 `E2/07_probe_diff/` 에 두고 S10 기록까지.
18. S9a 의 RECORD 34 중 하나라도 11 월 보존 원문과 바이트가 다름 (A) · S9c 의 11 파일 중 하나라도 다름.
19. S9d 게이트 rc ≠ 0.
20. 옵션 변경 0 장치 (§4-4) 의 어느 하나라도 어긋남.
21. RECORD 밖 파일이 하나라도 있음 (D5 — 11 월의 "멈춤이 아닌 것 (`adoption_hold`)" 을 2a 에서는 멈춤으로 바꾼다 · 게이트 `G:333–334` 와 같은 기준).

하지 않는 것: 임의 재시도 · 판 완화 · 다른 interpreter · 새 경로 fallback (특히 A → B 자동 전환) · 코드 수정 · ensurepip 묶음 우회. 실패 뒤 다음 걸음은 1저자에게 다시 묻는다.

### 4-4. 옵션 변경 0 을 지키는 장치

- 실행기 보호 파일: `Pf` = `408afc4b…` (옵션 상수 `Pf:32–33` · `initial_tr_radius` 1.0) · 옵션 요청서 v2 = `4c87812c…` · `NS` tree `26ddf79a…`.
- S9c: 비교용 `COBYQA_OPTIONS.json` = `0317d11b…` (바이트) · 구현 파일 목록 = 넷 (`models.py` 없음 — 다섯은 3 단계의 것).
- S10: 커밋 집합 = `E2` 만 · `scripts/` · 봉인 폴더 변경 0 (보호 경로 끝 대조 · 작업트리 포함).

### 4-5. 결과 제출 · 재결속

- 결과 보고서 (제안 `docs/REIL_C4_ENV_REBUILD_RESULT_<날짜>.md`) = v3 §4 의 조건 1–5 꼴 + §4-2 의 표 + 게이트 보고 + 복원 규칙 6 항 대응 (원장 §38 :707–716).
- 결과 검토 (두 창) 수용 + 1저자 확인 뒤에만 재결속: "2b 의 환경 = 재구축 venv (`R/venv` · `R/pytest_t`) + 옛 봉인 `NS`" 를 원장 § 에 적는다 (D6). 정정 기록 (`ecd18aed…`) 은 고치지 않는다.
- 게이트 통과 자체는 재결속이 아니다 — 정정 기록 :54 · `G:13` 의 "통과시키려고 다시 설치 … 하지 않는다" 는 승인 없는 재설치를 막는 규칙이고, 2a 는 따로 승인받는 재구축이다. 이 구분을 결과 검토에서 확인받는다 (Q7).
- RES-IF1 의 적용 범위는 "C4-A 의 b1 · b2 · c" 로 적혀 있다 (정정 기록 :40 · 원장 §172 의 `C4BS-N4`). 2b 단계 직전에 같은 확인을 쓰려면 2b 요청서가 범위를 넓혀 적어야 한다 — 2a 밖.

## §5 경로 고정값 (옛 `SP₀` 문자열 · `b881d255-9513-5adc-9b14-3c0be18d7ad6` 전수 · HEAD `d1b161e6`)

### 5-1. 살아 있는 코드 (`scripts/` · 6 파일 · 앞으로 부를 수 있음)

| 파일:줄 | 고정값 | 이어진 줄 | 상태 |
|---|---|---|---|
| `scripts/reil_c4_env_reseal_check.py:33` | `SP = "<SP₀>"` | `:34` `OLD_VENV` (`reil_c4env`) · `:35` `NEW_VENV` (`reil_env18/venv`) · `:64` `NEW_TARGET` · CLI 경로 고정 `:559–563` · 그 밖 `:36–39` (`OLD_E` · `OLD_SEAL` · 판) | 게이트가 sha 로 고정해 함수를 씀 (`G:36` · `:80–87`) — 바꾸면 게이트 PIN 도 |
| `scripts/reil_c4_env_reseal_harness.py:38` | `sp = Path("<SP₀>")` | `:40` 출력 `c4env18_outer` · 실행기 경로 | 11 월 실행에 쓰임 · 보호 |
| `scripts/reil_c4_env_reseal_run.py:53` | `sp = Path("<SP₀>")` | `:54` `R` · `:57` `V` · `:69` · 단계 argv `:115–138` | 11 월 실행에 쓰임 · 보호 |
| `scripts/reil_c4a_env_gate.py:31` | `SP = "<SP₀>"` | `:56` venv · target · `:32` `INTERP` · `:34–37` PINS (s0 · 09a · 대조기 · MANIFEST) · `:53` `E` · `:59` 봉인 | RES-IF1 · C4-A 기록에 sha `ad0e38d5…` 결속 (실행 요청서 v1 · v2 · `BOOTSTRAP_A` · `ALLOW_A_TABLE`) |
| `scripts/reil_c4a_launch.py:46` | `SP = Path("<SP₀>")` | `:47` `WORK` · `:48` `DATA` (`c4e1/data`) · `:49` `VENV` · `:50` `PY` · `:51–54` 봉인 · MANIFEST · lock · `:57–59` `EXTRA_EXECUTED` (`Pf` `408afc4b…`) · `:60–61` `DATA_FILES` | Phase A 실행기 · sha `69f996ae…` 가 실행 요청서 · C4-A 기록에 결속 |
| `scripts/reil_c4e1_launch.py:73` | `SP = Path("<SP₀>")` | `:74` `WORK` · `:75` `VENV` = `reil_c4env` (3.11.17 세대) · `:77–81` 10 월 봉인 | E1 실행기 v6 — "바꾸지 않는다" (`reil_c4a_launch.py:10`) · 그 세대는 C4 에 쓰지 않음 (원장 §149 :4110) |

### 5-2. 시험 (`tests/` · 1)

- `tests/test_reil_c4e1_launch.py:48` (`SP = "<SP₀>"` · 쓰임 `:474–475` · `:492–504` — E1 launcher argv 기대 문자열). `reil_c4e1_launch.py:73` 과 짝으로만 바뀐다.

### 5-3. `docs/*.py.txt` 초안 (29 파일 · 각 1 줄)

- **살아 있는 초안 (Phase A):** `docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt:35` (쓰임 `:53` `WORK` · `:54` `WORK_A`). 판정기 · 끝 기록 v3 초안에는 `SP₀` 가 없다.
- **E1 시기 초안 (지난 판 · 역사):** `REIL_C4E1_E113_OUTER_DRAFT_20261104.py.txt:38` · `…_v2_20261104.py.txt:45` · `REIL_C4E1_LAUNCHER_CONTROLS_DRAFT_20261015.py.txt:26` · `_v2_20261020:32` · `_v3_20261021:35` · `_v4_20261021:36` · `_v5_20261027:36` · `_v6_20261030:38` · `_v7_20261030:43` · `_v8_20261103:48` ·
  `REIL_C4E1_LAUNCHER_DRAFT_20261015.py.txt:47` · `_v2_20261020:52` · `_v3_20261021:58` · `_v4_20261021:61` · `_v5_20261027:62` · `_v6_20261030:73` · `REIL_C4E1_LAUNCHER_SKELETON_DRAFT_20261015.py.txt:27` · `_v2_20261020:27` · `_v3_20261021:27` · `_v4_20261021:27` · `_v5_20261027:27` ·
  `REIL_C4E1_STEP_RUNNER_DRAFT_20261020.py.txt:34` · `_v3_20261021:43` · `_v4_20261021:52` · `_v5_20261027:53` · `_v6_20261030:54` · `_v7_20261030:55` · `_v8_20261103:56` (모두 `docs/` 아래 · 줄임 표기의 파일 이름은 앞 이름 + `_vN_날짜.py.txt`).

### 5-4. 근거 폴더의 도구 (`evidence/**.py` · 32 파일 · 각 1 줄 · 모두 실행된 도구의 사본 또는 지난 단계의 보조 — 고치지 않는다)

| 묶음 | 파일:줄 |
|---|---|
| C4-0 · C4-E (10 월) | `evidence/reil_c4_0a_20261013/00_step_runner.py:19` · `reil_c4_0a_fix_20261013/…:19` · `reil_c4_0b1_20261013/…:19` · `reil_c4_0b1_fix_20261013/…:19` · `reil_c4_0b1_fix2_20261014/…:19` · `reil_c4_0b2_20261014/…:23` · `reil_c4_0b2_fix_20261014/…:23` · `reil_c4e0_20261014/00_step_runner.py:23` · `reil_c4e0_fix_20261014/…:23` |
| E1 (10–11 월) | `reil_c4e1_0_20261030/00_step_runner.py:53` · `reil_c4e1_0b_20261103/…:55` · `reil_c4e1_0b_a2_20261104/…:56` · `reil_c4e1_20261105/00_outer.py:45` · `reil_c4e1_20261106/00_outer.py:45` |
| C4-ENV 재봉인 | `reil_c4_env_20261013/00_runner.py:22` · `reil_c4_env_20261124/00_harness.py:38` · `reil_c4_env_20261124/00_runner.py:53` · `reil_c4_env_reseal_v2_selftest_20261124/run1_reil_c4_env_reseal_run.py:44` · `reil_c4_env_reseal_v3_selftest_20261130/dev1_reil_c4_env_reseal_run.py:51` · `…/run1_reil_c4_env_reseal_run.py:51` |
| C4-A 구현 · 실행 (12 월 · 옛 옵션) | `reil_c4a_20261208/00_outer.py:35` · `reil_c4a_exec_request_20261208/tools/binding.py:22` · `…/tools/check_request.py:27` · `…/v2/check_request_v2.py:27` · `reil_c4a_impl_20261208/b1/run_b1.py:15` · `…/b2/run_b2.py:18` · `…/c/run_c.py:24` · `…/d/run_seal.py:17` · `…/env_gate/dev1_gate.py:30` · `…/mpl_cache/make_mpl_cache.py:16` · `reil_c4a_run_tools_20261208/build_ledger167.py:47` (문서 문자열) · `…/expand.py:17` |

(모두 `bms-balancing/evidence/` 아래.) 도구 밖 기록 (`*.meta.json` · `*.txt` · `10_end.json` 등) 의 문자열은 그때의 관측이라 고정값이 아니다 (예: `NE/07_emit.meta.json:3` · `NE/10_end.json:10–86`).

### 5-5. 문서 안의 기계 결속 (참고 · `.md`)

- `docs/REIL_C4A_EXEC_REQUEST_v2_20261208.md:103` (`c4a-binding` 의 `paths.work` · `paths.data`) · `:150–152` (SP 상수 · 멈춤 규칙) · v1 도 같은 꼴. Phase A v1 실행 (끝남) 의 결속이다 — Phase A v2 는 새 실행 요청서가 다시 고정한다 (옵션 요청서 v2 §6 의 5).
- `docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md:61` (RES-N1 의 문자열 병기 — 문자열 그대로는 이 한 줄) · `:8` · `:13` · `:44` · `:46–47` (`SP` 줄임으로 가리킴). `docs/` 의 `.md` 16 개 (위 둘 포함) · `evidence/**.md` 3 · `reviews/` 사본 ·
  다른 프로젝트 (`degradation-degeneracy/docs/22p_gap/…` · `wiki/raw/…`) 는 서술 · 사본이라 고정값이 아니다
  (`degradation-degeneracy` 의 RUN_SCOPE (`src/ tools/ configs/ scripts/ run.sh requirements*.txt`) 에는 이 문자열이 없다 — 루트 CLAUDE.md 하드룰 3 영향 0).

### 5-6. 언제 · 어떻게 바꾸나 (제안)

- **(A) 를 고르면: 2a 에서 기존 파일의 고정값 변경 0.** 문자열이 그대로 맞기 때문이다. 새 실행기 · 하네스 (새 파일) 만 같은 문자열을 하나 더 갖는다.
- **옵션 v2 때문에 바뀌는 고정값** (launch `:51–54` · `:57–58` · gate `:34–37` · 외곽 초안 `:50` · 판정기 초안 · 소스 목록) 은 **2b** 에서 — 옵션 요청서 v2 §5-2 의 결속 갱신표 (:118–131 · "이름 · 줄은 구현 요청에서 확정") 그대로.
- **(B) · (C) 를 고르면: 경로 고정값 변경이 필수지만 2b 로 미룬다.** 이유 셋:
  1. 2a 의 판정 도구 (`K` · `G`) 의 바이트가 2a 안에서 바뀌면, 그 도구로 낸 판정의 identity 가 판정 대상과 함께 움직인다 — 2a 는 고정된 도구로 재구축을 재는 단계다.
  2. `G` · launcher 의 sha 는 C4-A 기록 · 실행 요청서 · `BOOTSTRAP_A` · `ALLOW_A_TABLE` 에 결속돼 있다 (`git grep ad0e38d5` · `69f996ae`). 어차피 2b · 3 이 옵션 v2 로 같은 파일을 고친다 — 한 번 바꾸고 한 번 검토한다.
  3. (B) 에서 2a 에 필요한 것은 새 대조기 세대 (새 파일) 이지 기존 파일의 수정이 아니다.
- **코드 identity:** `bms-balancing/` 은 `degradation-degeneracy` 의 RUN_SCOPE 밖이라 그 게이트 identity 는 움직이지 않는다 (루트 CLAUDE.md 하드룰 3). REIL 안에서는 sha 결속 (게이트 PINS · launcher `EXTRA_EXECUTED` · 실행 요청서 결속 블록 · 승인 블록) 이 identity 이므로 위 1–2 가 그 영향이다.
- **2b 의 선택 제안 (2a 밖):** `SP₀` 같은 경로 문자열이 여러 파일에 흩어진 것 (§5-1–§5-4) 을 한 곳에서 대조하는 검사 (예: `scripts/` 의 경로 상수가 하나의 고정값과 같은지 보는 시험) — 루트 CLAUDE.md 규율 6 의 "지키게 하는 건 코드로".

## §6 자료 복원의 경계

- **2a 는 REIL 자료가 필요 없다** (코드 읽기로 확인):
  - `Pf` 는 REIL xlsx · pkl · 노트북 · P0 를 재지 않는다 (`Pf:11`). 합성 COBYQA 의 함수는 `sum((x - 0.3)**2)` (`Pf:170` · `NS/COBYQA_OPTIONS.json:61`).
  - `K` · `G` · v3 실행기 · 하네스 · `env_profile.py` 에 `xlsx` · `util_LFP` · `c4e1` 참조가 0 이다 (`grep` · `Pf:11` 의 "재지 않는 것" 한 줄 밖).
  - 자료를 쓰는 것은 launcher (`reil_c4a_launch.py:48` `DATA` · `:60–61` `DATA_FILES`) 와 Phase A 실행이고, 둘 다 2a 밖이다.
- **이 요청은 자료 복원을 승인하지 않는다.** 복원 절차는 원장 §163 :4357–4360 의 U3 (원천 REIL-UConn · 고정 커밋 `1188c371…` · 두 파일 · sha · 크기 다르면 멈춤 · 네트워크는 그 단계뿐 · 실행 승인 뒤) 와 C4-A 실행 요청서 v2 의 r4–r12 꼴이며, Phase A v2 실행 요청서 (옵션 요청서 v2 §6 의 5) 에서 다시 정한다.
- (A) 에서 `SP₀` 를 다시 만들어도 2a 는 `SP₀/c4e1` · `SP₀/c4a` 를 **만들지 않는다** (실행 요청서 v2 :153 의 "없어야 하는 것" 을 미래 실행 요청서가 다시 확인할 수 있게).
- `util_LFP.py` 와 그 모든 사본 · `LFP_Data.xlsx` 는 이 요청 · 실행기 · 시험 어디서도 열지 않는다.

## §7 1저자가 정할 것 (권고는 결정이 아니다)

| # | 정할 것 | 선택지 | 권고 |
|---|---|---|---|
| D1 | 재구축 경로 | (A) `SP₀` 문자열 재현 · (B) `SPn` · (C) 고정 뿌리 | **(A)** — 기대 차이 0 · 판정 도구 셋 그대로 · 고정값 변경 0 · 복원 규칙 1 과 맞음. 막히면 S0 에서 멈추고 다시 묻는다 (자동 B 없음). (C) 는 3 단계 (최종 봉인 · 어차피 새 봉인) 때 다시 판단 |
| D2 | 실행 도구 | 새 파일 세대 (v3 대비 diff) · v3 파일 직접 개정 · 수동 Bash 절차 | **새 파일 세대** — 11 월 실행 증거의 바이트 보존 · 승인 블록 이름 분리 · 관측 경계 (ENV-P2-01) 유지. 수동 절차는 기각 (argv · 시각 · rc · 한도의 기록이 약해진다) |
| D3 | 코드 작성 시점 | v1 만 먼저 검토 → v2 에 코드 · v1 발송 전에 코드 + 합성 시험 | **같이** — §137 Q4 의 요구를 첫 회차에 채운다. 이를 위해 지금 '새 실행기 · 하네스 작성 · 합성 시험 (실행 0)' 승인이 필요 |
| D4 | 검토 창 | 두 창 (같은 본문) · agy 한 창 | **두 창** (규율 8 · Codex 는 §178–§179 에서 오프라인 자료로 회복). Codex 기기에 대상 커밋이 없을 때를 위해 오프라인 자료 빌더 (`evidence/reil_cobyqa_opts_offline_20261215/build_offline.py` 의 꼴) 를 미리 준비 |
| D5 | RECORD 밖 파일 (R6 · 원장 §149 :4114) | 실행 경로 관련 = 실패 · 그 밖 = (i) 실패 (ii) 채택 보류 | **둘 다 실패 (멈춤)** — 기준선 0 · 0 이고 게이트 `G:333–334` 가 이미 하나라도 다름으로 본다 |
| D6 | 결과 뒤 결속 · check 인정 | 재결속 기록 (원장 §) · S8 check 1 회를 이 환경의 자기점검 1 회분으로 인정 | **둘 다** — 효력은 2b 의 옵션 v2 봉인 전까지 (3 단계에서 새 check). 정정 기록은 고치지 않음 |
| D7 | v3 비차단 P3 셋 (V3-N1–N3) | 새 세대에서 고침 · 그대로 | **고침** (재현 시험 먼저 · §144 의 "다음 세대 개정 때") |
| D8 | 네트워크 사전 탐침 | 없음 · precheck 에 도달 탐침 | **없음** — precheck 는 쓰기 · 네트워크 0 을 지킨다. S2 실패 = 첫 원인 · 멈춤 · 환경 설정 질문 |
| D9 | 근거 폴더 이름 | `evidence/reil_c4_env_rebuild_20261215/` (+ `_after/` · `reil_c4_env_rebuild_selftest_20261215/`) | 그대로 (요청일 날짜 · 11 월 선례) |

## §8 검토 질문 (두 창 같은 본문 · 서로의 판정문은 보지 않음)

> 지적 ID 는 `CE-` 로 시작한다 — 차단 `CE-B<n>` · 조건 `CE-IF<n>` · 비차단 `CE-N<n>`. 두 창이 같은 번호를 쓸 수 있으므로 반입 때 [C] · [A] 로 가른다 (원장 §180 의 선례).
> 판정은 다섯 중 하나 — `ACCEPT` · `ACCEPT_IF` · `REVISION_REQUIRED` · `NO_GO` · `NOT_EVALUATED` (요청서 v3 발송문 :61–62 와 같은 뜻). 차단 기준 (a)–(d) 도 같다 (:63–65).

| # | 질문 | 우리 안 |
|---|---|---|
| Q1 | (A) 옛 경로 문자열 재현이 원장 §38 :708 의 복원 규칙 1 ("기존 절대 경로 고정") · 요청서 v3 §1-3 :164 ("같은 경로 문자열을 두 세대에 쓰지 않는다") 과 맞는가 — interpreter · 묶음이 같다는 관측 (§1-3) 위에서 "같은 세대의 재구축" 으로 볼 수 있는가, 새 세대로 다뤄야 하는가 | 같은 세대의 재구축 — 하나라도 다르면 멈추므로 다른 세대가 같은 경로로 채택될 길이 없다 |
| Q2 | 판정 사슬 (bundled · wheels · records (10 월 기준 + 11 월 규칙) · seal (비교용) · `check NS` · 비교용 ↔ `NS` 바이트 · RECORD 34 ↔ 11 월 원문 바이트 · 게이트) 이 "옛 C6 봉인이 재구축 환경에서 그대로" 를 충분히 보이는가 · 빠진 것 · 겹쳐서 뺄 것 · 보고 파일 바이트 같음을 판정에 넣을지 | 충분하다고 본다 · 보고 바이트는 관측만 (§4-2) |
| Q3 | 판정 도구 셋을 고치지 않고 부르고 (`K` `b7458055…` · `Pf` `408afc4b…` · `G` `ad0e38d5…`) 실행기 · 하네스만 새 세대로 하는 범위가 맞는가 — 대조기 v3 의 "이 세대 전용" (§8-2 :621–622) 안인가 · 새 울타리 이름 · 보호 목록 · 봉인 쓰기 0 | 맞다고 본다 |
| Q4 | §4 의 범주 — (가)-호스트 (커널 · 부팅 · CPU · `PIP_CERT` 파일 · 이름 집합 · 디스크 · `SPn`) 를 판정 밖 기록으로 두고, 그 밖은 모두 멈춤으로 하는 규칙에 빈 곳이 있는가 | 없다고 본다 · CPU 차이로 Sobol / COBYQA 가 달라지면 멈춤 |
| Q5 | 기존 파일의 경로 고정값 (§5) 을 2a 에서 바꾸지 않고 2b 로 미루는 것이 맞는가 — (A) 에서 변경 0 · (B) · (C) 에서도 2b (코드 identity · C4-A 결속 · 옵션 v2 결속표 §5-2 와의 관계) | 맞다고 본다 |
| Q6 | 2a 가 REIL 자료를 전혀 필요로 하지 않는다는 정적 확인 (§6) 의 범위가 맞는가 · `SP₀` 를 다시 만들 때 `c4e1` · `c4a` 를 만들지 않는 규칙이 충분한가 | 맞다고 본다 |
| Q7 | 재결속 (결과 검토 + 1저자 확인 → 2b 환경) 이 정정 기록 :52–54 · `G:13` 의 "통과시키려고 다시 설치하지 않는다" 와 부딪히지 않는가 · S8 check 1 회 인정 (D6) 의 조건이 맞는가 | 부딪히지 않는다 — 2a 는 승인된 새 C4-ENV 절차 · 게이트 통과는 근거이지 재결속이 아니다 |
| Q8 | 남는 지적이 작으면 조건부 수용 (`ACCEPT_IF` — 고칠 것 · 확인 방법) 으로 답할 수 있는가 · (B) 가 필요하다고 보면 그 허용 집합의 꼴을 적어 줄 수 있는가 | 조건은 실행 승인 요청 전 문서 정정 1 회로 반영하고 기록을 결과 검토 묶음에 넣는다 |

## §9 승인하지 않는 것

- venv 생성 · 내려받기 · pip · 설치 · emit · check · 게이트 실행 · precheck · 재구축 실행 · 새 실행기 / 하네스 작성 · 합성 시험 (D3 의 따로 승인 전).
- 기존 파일 수정 — 대조기 · 게이트 · launcher · 프로필 스크립트 · v3 실행기 / 하네스 · 옛 봉인 (`NS` · `reil_c6_rebuild_20261013`) · 기록 (`NE` · `OE` · `…_after` · C4-A 기록) · 정정 기록 · 원장의 앞 § · 초안 (`docs/*.py.txt`).
- 새 봉인 · 옵션 변경 (`initial_tr_radius` 0.1 · 구현 파일 5 · 옵션 v2 emit / check — 2b · 3) · seal-sources-a · 경로 고정값 변경 (§5-6).
- 자료 복원 (§163 U3) · REIL 원자료 · `util_LFP.py` 와 모든 사본 · pickle · 노트북 · 맞춤 · pytest · 변이 시험 · C5 재측정 · C4-A · Phase A v2 · C4-B.
- 네트워크 (S2 · S3 의 PyPI 밖) · `SP₀/c4e1` · `SP₀/c4a` 생성 · 경로 fallback (A → B 자동 전환 포함).
- COMSOL — 사용자가 사용 가능하다고 알릴 때까지 보류 (루트 CLAUDE.md 규율 5).
