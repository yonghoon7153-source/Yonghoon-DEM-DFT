# REIL C4-A 실행 요청서 v2 — H Phase A 실자료 실행 1 회 (`run-a` · launcher_a · 외곽 · 판정기 · 끝 기록 작성기 v3) · 자료 복원 (U3) · 결속 블록 · 2026-12-08

> **v2 = v1 (`docs/REIL_C4A_EXEC_REQUEST_v1_20261208.md` · `825171b2…`) 의 검토 (`REIL-C4A-EXEC-v1` · agy `[agy · 대조 중]` `ACCEPT_IF` · 원장 §166) 의 조건
> `EXR-IF1` 과 비차단 셋 (`EXR-N1`–`N3`) 을 반영한 판.** 바뀐 곳은 §13 과 `evidence/reil_c4a_exec_request_20261208/v2/REVIEW_DIFF_v1_v2.txt` 뿐이고, 결속 블록 · 단계 ·
> 예산 · 멈춤 조건은 v1 그대로다. 처분 규칙은 원장 §165 (1저자 "ㅇㅇ ㄱㄱ" · "만약에 문제가 없다면").
>
> **실행 요청서 다 (이 문서를 쓰는 동안 실행 0).** 요청 ID `REIL-C4A-EXEC-v2`. 근거: 원장 `docs/REIL_PREREQUISITES_STATUS_20261004.md` §150–§166 ·
> 결과 보고서 `docs/REIL_C4A_IMPL_RESULT_20261208.md` (`193a4cba…`) · 정정 기록 `docs/REIL_C4A_IMPL_RESULT_CORRECTION_20261208.md` (`96ff0efa…` — `IMR-IF1` 안 A) ·
> agy 회신 `reviews/review_reil_c4a_impl_result_20261208/agy/originals/REVIEW.md` (`[agy · 대조 중]` `ACCEPT_IF`) · 구현 요청서 v4 `docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md`
> (`85e148b4…`) · 환경 결속 정정 `docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md` (`ecd18aed…` · RES-IF1 덧붙임) · 꼴의 선례 E1 승인 요청서 v3
> `docs/REIL_C4E_E1_1_3_APPROVAL_REQUEST_v3_20261104.md` (`0ffa7291…`) · E1 재개 요청서 v2 (`docs/REIL_C4E_E1_1_3_RESUME_REQUEST_v2_20261105.md`).
> 구현 · 무자료 시험은 끝났고 (GREEN 1 회 · 봉인 · 결과 검토 수용 §162), 1저자가 결정 셋을 내렸다 (§163 — U3 원천에서 다시 받기 · U2 v4 §8 · U4 · U5 (가)).
> 이 요청서는 그 실행 1 회의 정확한 대상 · 명령 · 결속 값 · 멈춤 조건 · 기록 · 예산을 고정한다. **외부 정적 검토 (규율 8) 뒤 1저자가 채팅으로 승인해야
> r0 부터 시작한다** — 그 원문은 a 에서 승인 § (`c4a-approval` 블록 하나) 로 기록하고, 읽기 경로 r0–r3 은 채팅 승인과 a0 사이에 둔다 (§3 · §12 Q4). run-a · launcher_a 는 승인 § 의 `c4a-approval` 블록 하나가 이 요청서 바이트 (sha256) 를 가리키고, 이 요청서의 `c4a-binding` 블록 하나가 두 프로그램의
> 실제 소비값과 같을 때만 시작한다 (fail-closed). 승인되면 첫 예상 밖 결과에서 멈추고 재시도는 없다 (예외: g3 의 push 만 원격 · 네트워크 오류일 때 — §8).

## 0. 요약

- **무엇:** C4-A phase_a 실자료 실행 1 회 — launcher_a (`scripts/reil_c4a_launch.py`) 가 run-a (`scripts/reil_c4a_run.py run-a` · H Phase A 77 unit · 계획 9,856 run ·
  측정 마감 25,800 s) 를 봉인 venv 자식으로 띄우고, 외곽 도구 v3 (`<E>/00_outer.py`) 가 그 launcher 를 떼어 띄워 감시하고, 판정기 v3 (`<E>/00_judge.py`) · 끝 기록
  작성기 v3 (`<E>/00_end_writer.py`) 가 기록을 판정 · 수집한다. 9,856 · 7,040 은 "반환해야 정상" 인 수가 아니다 (v4 §5-1).
- **순서:** r0–r3 **읽기 경로** (a0 앞 · 시계 밖 — 사람의 카드 승인) → a0 · a 승인 기록 § · 보존 규칙 · 커밋 → r4–r12 **자료 복원** (네트워크는 r5–r9 뿐) → b 착수
  검사 · `<E>` · 복사본 셋 · 복원 기록 · `00_overall.json` · `00_start.txt` · **RES-IF1** · **자료 연속성** · 커밋 관문 → c **phase_a** (c1 띄움 · c2 감시 ≤ 5 회 · c3–c6
  잔류 · c7 판정기 · 수동 판정) · 커밋 관문 → g0 사후 RES-IF1 (기록) → g1 끝 기록 → 커밋 관문 → g3 push · 반환 기록 → h1 사후 교차 확인 (기록) → 결과 § · 결과 검토
  발송문 → **멈춤**.
- **wrapper = 이 요청서의 셸 줄** (정정 기록 §2 · E1 b7 / c1 꼴): b6 이 `00_overall.json` 을 배타로 쓰고, b2–b4 가 복사본 셋을 두고, c1 이 기산점을 배타로 쓴 뒤 외곽
  `start` 를 `setsid nohup` 으로 떼어 띄운다. 외곽은 `시작 + 28,800 ≤ T_end − R` 일 때만 launcher_a 를 띄운다.
- **수용:** 판정기 verdict MATCH 와 수동 판정이 같아야 한다. 실행 유효성 (판정기 `execution_validity` · run-a `END_RECORD.validity`) 과 실험 결과 (`experimental_result`)
  는 따로 적고, 실험 결과는 판정하지 않는다. C4-B 인계 목록은 기록만 — C4-B 는 별도 승인이다.
- **예산 (U2 = v4 §8 그대로):** 전체 T_a → g3 의 push 반환 ≤ 36,000 s · 착수 창 T_a → S0 ≤ 5,400 s · 단계 외곽 감시 28,800 s · 종결 reserve R 1,800 s · 재시도 0.
- **승인하지 않는 것:** C4-B · COMSOL (보류) · 코드 · 초안 · 목록 · 봉인 · 시험의 변경 · 설치 · 환경 재구축 · 재봉인 · 실패 뒤 재시도 · 다른 자료 원천.

## 1. 고정 식별 · 결정 · 결속 · 전제 · 정적 검사

### 1-1. 고정하는 바이트 (구현 결과 — 정정 기록 §4 의 수용 · 이 요청서는 바꾸지 않는다)

| 무엇 | 경로 (`bms-balancing/`) | sha256 · bytes | 쓰는 곳 |
|---|---|---|---|
| launcher_a (FRAME 1) | `scripts/reil_c4a_launch.py` | `69f996ae81fb1f469e1f7e1739e7a5f6f298f7c3f3ec62bb6cdd46a95c5c442d` · 74,614 | 외곽이 띄움 (경로 그대로) |
| 외곽 도구 v3 (FRAME 2) | `docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt` | `609dbc4683e05dcdaae1fa48dc34443a492e16d44c558699d4cfe8f5f6405b4c` · 42,583 | `<E>/00_outer.py` (b2) |
| 판정기 v3 (FRAME 3) | `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt` | `7ba6551e58ca0e8a29a8388bf939fe9e1972b1ef2733fad7f0d9ea4f57841564` · 46,813 | `<E>/00_judge.py` (b3) |
| 끝 기록 작성기 v3 (FRAME 4) | `docs/REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt` | `bfe8c3f3448c029bd02293a8f01388a5861c13b8145d432b3de8793ef1dfc2cd` · 11,793 | `<E>/00_end_writer.py` (b4) |
| SOURCES_A_FRAME 목록 | `evidence/reil_c4a_impl_20261208/d/sources/SOURCES_A_FRAME.json` | `bf873b2d158de2fa224fe4b06bb9734ae54ea16c42db027e5e02999082404278` · 1,070 | 결속 블록 · `00_overall.json` · `--frame-sources` |
| SOURCES_A 목록 | `evidence/reil_c4a_impl_20261208/d/sources/SOURCES_A.json` | `a2f7169e5b3eb789d20b8b9878bd776826d87f83fa1b45c512f70ce3d3c5953e` · 1,351 | 결속 블록 · `00_overall.json` · `--sources` |
| RES-IF1 확인 도구 | `scripts/reil_c4a_env_gate.py` | `ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9` · 21,268 | b9 · g0 (시스템 python `-I -B`) |

- **SOURCES_A 의 일곱** (목록 항목 = `c/IMPL_FINAL.json` `0c315fe8…` = 지금 바이트): `reil_c4a_run.py` `90319a15…` · `reil_c4_h.py` `7c614cd1…` · `reil_c4_hb.py`
  `8b847723…` · `reil_c4_monitor.py` `e6ef8ff6…` · `reil_c5_pilot.py` `73bee8dc…` · `reil_p0.py` `793b326e…` · `reil_c4_e3a.py` `33b85537…`.
- **목록 밖 실행 파일 둘** (launcher_a `EXTRA_EXECUTED` 57–59 · 사전 · 사후 대조): `bms-balancing/scripts/reil_c6_profile.py` (`408afc4b…` · 15,915) ·
  `degradation-degeneracy/tools/env_profile.py` (`83b0d836…` · 22,333).
- **C6 봉인** (정정 기록 1): `reil_c6_rebuild_20261124/MANIFEST.json` `44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e` → 그 안의 `REIL_C6.lock.txt` 항목 =
  lock 바이트 `d550457a…` → 머리줄에 env_profile sha (launcher_a 52–54 · 262–287).
- **봉인 venv** (정정 기록 2): `SP/reil_env18/venv` (`bin/python` → `/usr/bin/python3.11` `ca969be9…` · 6,644,312 B) · 시험 도구 `SP/reil_env18/pytest_t` (RES-IF1 의 대상).
- **자료 원천** (E1-2 와 같음 — `scripts/reil_c4e_run.py` 57–62): `https://github.com/REIL-UConn/Multi-Objective-Optimization-for-Lithium-Ion-Battery-Degradation-Diagnostics.git` ·
  커밋 `1188c371e5836df4a7e5f5acf336a34ffd4027e6` · 원천 저장소 최상위의 `LFP_Data.xlsx` (10,841,377 B · `fd50e09542be7adb2270963d65a6e7b5ccae1473a512f68462c2dd419d620ee1`) ·
  `util_LFP.py` (33,754 B · `3c19e45ef8a64ce67cda1f623551e758d4c0f67086bbae02b978428d78de1c76`). 둘을 둘 곳 = `SP/c4e1/data` (launcher_a `DATA` 48 · 저장소 밖 · 커밋하지 않는다).
- E1 의 identity helper (`00_identity_c4.py`) 는 쓰지 않는다 — phase_a 의 복사본은 셋 (외곽 v3 `FRAME_COPIES` 85–86 = 판정기 v3 97–98 = 끝 기록 작성기 v3 `COPIES_A` 33).
  `00_identity_c4.py` 가 외곽 `FIXED_COPIES` (62) 에 남아 있는 것은 `check` 의 `.py` 예외 목록일 뿐이다 (692 행 — phase_a 의 시작 · 판정 · 끝 기록은 그 파일을 읽지 않는다).
- 구현 · 시험 · 봉인 · 결과 보고서 · 정정 기록 · 모든 보존 회신 · E1 의 증거는 지우거나 · 이름을 바꾸거나 · 다시 쓰지 않는다.

### 1-2. 1저자 결정 (원장 §163 — 다시 열지 않는다)

- **U2 = v4 §8 (496–534 행) 그대로 = GREEN 이 시험한 바이트의 상수 (IMR-N2 (a)):** 전체 36,000 s (T_a → g3 의 push 반환) · 착수 창 ≤ 5,400 s (T_a → S0) · 단계 외곽 감시
  28,800 s (S0 → D_stage) · 그 안 S0 → t_a0 ≤ 300 · 준비 900 · 측정 25,800 · 정리 600 · 기록 900 · launcher 사후 300 · 자식 대기 28,500 (t_L0 기준) · R 1,800.
  - **결합:** 이 수들은 run-a `TIMES_S` 66–67 (`PREP_S` 60 · `MEASURE_A` 61 · `CLEAN_S` 62 · `RECORD_S` 63 · `CHILD_WAIT_S` 64 · `UNIT_LIMIT_S` 57 · `MIN_REMAINING_S` 58) = launcher_a
    `TIMES_S` 131–132 · `CHILD_WAIT_S` 130 = 외곽 v3 `ALLOW_S["phase_a"]` 44 (28,800) · `TOTAL_S_A` 59 (36,000) · `RESERVE_S` 60 (1,800) · `SLICE_S_A` 47 (6,600) ·
    `START_WAIT_S` 45 (60) = 판정기 v3 `ALLOW_S` 49 · `TOTAL_S_A` 86 · `RESERVE_S` 71 · `MAX_CALLS["phase_a"]` 51 (5 — 6,600 × 5 = 33,000 ≥ 28,800 + 60) 의 값이다. 착수 창
    5,400 은 상수가 아니라 36,000 − 28,800 − 1,800 이고, 외곽 `start` 322–323 이 강제한다. **U2 를 바꾸려면 이 상수들을 함께 고치고 RED → GREEN → 재봉인 (FRAME · SOURCES_A 의
    sha 가 바뀐다) 이 필요하다 — 이 요청서 안에서는 바꾸지 않는다.**
- **U3 = 원천에서 다시 받기:** 원래의 U3 (§126 — E1-2 로 받은 고정 자료의 재사용) 의 전제가 깨졌다 (§163 — `SP/c4e1/data` · 옛 venv `SP/reil_c4env/venv` 없음 · 원인은
  단정하지 않는다). E1-2 와 같은 공개 원천 · 같은 커밋 · 같은 두 경로에서 두 파일만 다시 받아 `SP/c4e1/data` 에 둔다 (r4–r12) — 고정 sha · bytes 와 다르면 멈춘다. 네트워크는 이
  단계 (r5–r9) 뿐 · 승인 뒤에만.
- **U4 · U5 = (가) — 구현 그대로 (v4 §11):** U4 — 경고 기록기는 키 payload 4,800 B (20 × 240 B) · 보관 객체 개수만 주장 · 계수는 정확 (무제한 정수) · 기록기 전체의 메모리
  바이트 상한은 주장하지 않는다. U5 — 자식 stderr (`<E>/07_phase_a.stderr.log`) 는 쓰기 상한이 없다 · 초과는 확인 사슬 ①–⑤ 로 판정만 한다 (감시의 1 GiB 는 표본 중지
  임계값 · 쓰기 상한 아님 — v4 §9 의 2).
- **FRAME · wrapper 계약 = 정정 기록 §2 (안 A):** FRAME = 4 파일 목록 `bf873b2d…` 그대로 (wrapper 를 더하지 않는다 — launcher_a 77–78 · 832–839 · 외곽 v3 82–83 · 237–238 ·
  판정기 v3 94–95 · 314 가 경로 집합의 정확 일치를 강제). wrapper = 이 요청서의 셸 줄 b2–b4 · b6 · c1 — 그 신원은 이 요청서 바이트가 주고, 승인 § 의 `c4a-approval` 블록이 그
  sha 를 묶는다.

### 1-3. 결속 블록 (`c4a-binding` — 이 요청서 안에 정확히 하나 · 값 = 두 프로그램의 실제 소비값)

```c4a-binding
{"approval_scope": "C4-A phase_a 실자료 실행 1 회",
 "sources_a": {"path": "/home/user/Yonghoon-DEM-DFT/bms-balancing/evidence/reil_c4a_impl_20261208/d/sources/SOURCES_A.json", "sha256": "a2f7169e5b3eb789d20b8b9878bd776826d87f83fa1b45c512f70ce3d3c5953e"},
 "sources_a_frame": {"path": "/home/user/Yonghoon-DEM-DFT/bms-balancing/evidence/reil_c4a_impl_20261208/d/sources/SOURCES_A_FRAME.json", "sha256": "bf873b2d158de2fa224fe4b06bb9734ae54ea16c42db027e5e02999082404278"},
 "inputs": {
  "LFP_Data.xlsx": {"sha256": "fd50e09542be7adb2270963d65a6e7b5ccae1473a512f68462c2dd419d620ee1", "bytes": 10841377},
  "util_LFP.py": {"sha256": "3c19e45ef8a64ce67cda1f623551e758d4c0f67086bbae02b978428d78de1c76", "bytes": 33754},
  "P0_RESULT.json": {"sha256": "3875e65092b38c9b08c907926bd8d1f4ee25674c97c28b5ada935e9027d12a90", "bytes": 127971},
  "C6_MANIFEST.json": {"sha256": "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e", "bytes": 954},
  "ARRAYS_MANIFEST.json": {"sha256": "861c33aceb40befd3f707f2aa0b53fe159031f75766e91fff765666254d8b06c", "bytes": 495},
  "E3A_AGGREGATE.json": {"sha256": "f18f4bd3a571c82dc874f7f2457721b27e55666ebc01bcdffbdacef24da88142", "bytes": 291},
  "E3A_END_RECORD.json": {"sha256": "2cc15f15a85633b63c34ab8765fc04328e9a830b9014e80eb0c499dd53ed9c42", "bytes": 639},
  "E3A_HEADER.json": {"sha256": "da282ecc6c5f015094024b8faafd7613cf5b8ea97f97e91c812db758575306ec", "bytes": 11965},
  "E3A_IDENTITY.json": {"sha256": "ebc34350575a35f31032a7d3651d487a0ed6f108e8be17847cfd34487b7a205e", "bytes": 6997},
  "E3A_OPERATION.json": {"sha256": "8f5194a72b6204ce1b5f4b1ad421800bf8b9646d945dc418ddd1452736c8116c", "bytes": 615},
  "E3A_RESOURCES.json": {"sha256": "f6c4e10cb67cb202f9c459530a834646f444d95389f79b56abf8d0a4ee37db37", "bytes": 172480},
  "E3A_ROWS.json": {"sha256": "2a8e53c981993841ae19aeb8feab4938c52aa53600b891a40b1f61c8a6452aa6", "bytes": 791178},
  "E3A_RULE.json": {"sha256": "ae802272ee99d6fac7ee2fa63b27c0376c9851b076e226bed99e394114aef02c", "bytes": 8904}},
 "limits_a": {"grace": 20.0, "rss": 4294967296, "rss_gap": 5.0, "disk_new": 1073741824, "disk_free": 5368709120, "disk_gap": 15.0},
 "times_s": {"prep": 900.0, "measure": 25800.0, "clean": 600.0, "record": 900.0, "unit": 900.0, "remaining_min": 60.0, "child_wait": 28500.0},
 "n_workers": 4, "tick_s": 1.0, "disk_every_s": 5.0,
 "paths": {"work": "/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad/c4a", "data": "/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad/c4e1/data", "evidence": "/home/user/Yonghoon-DEM-DFT/bms-balancing/evidence/reil_c4a_20261208"}}
```

- **키 = `BINDING_KEYS`** (run-a 109–110 = launcher_a 122–123 = 판정기 v3 103–104) · `approval_scope` = `APPROVAL_SCOPE` (run-a 107 = launcher_a 120 = 판정기 v3 101). 대조는
  키마다 `_canon` (`json.dumps(_plain(v), ensure_ascii=False, sort_keys=True)` — run-a 248–250 · launcher_a 556–558) 이라 **형까지** 같아야 한다 (`20.0` ≠ `20` · `4` ≠ `4.0`).
  블록 안의 키 순서는 대조에 쓰지 않는다 (sort_keys). 블록은 여는 줄 (앞뒤 공백을 뺀 줄이 ```` ```c4a-binding ````) 하나 · 닫힘 · JSON 객체 · 중복 키 거부 (run-a 627–654 ·
  launcher_a 488–527).
- **두 프로그램이 따로 잰다 (시작 때):** launcher_a — `precheck` 952–961 (`measure_inputs` 801–829 · `consumed` 954–958 · `approval_problems` 857–915 — 다르면 문제 · 자식 0) ·
  run-a — `prepare_a` 1714–1725 (`_input_files` 1585–1595 · `_binding_table(files, {})` 567–586 · `consumed` 1718–1722 · `check_approval_a` 657–731 — 다르면 C4AStop · rc 3).
  run-a 는 FRAME 을 인자로 받지 않고 이 블록의 `sources_a_frame.path` 를 읽어 그 파일의 sha 를 잰다 (`_bound_frame_path` 1608–1618 · `_sha_or_none` 1621–1625).
- **값의 근거:** `sources_a` · `sources_a_frame` = 봉인 목록 (§1-1) 의 절대 경로 (외곽 → launcher_a → run-a 가 `Path(인자)` 로 넘기는 문자열과 같은 정규형) · sha. `inputs` 13 =
  이름 규칙 (`INPUT_NAMES` run-a 99 + `E3A_<파일>` 100 = launcher_a 152–157) — 저장소 파일 열하나는 지금 바이트의 sha256 · 크기 (`evidence/reil_p0_20261006/P0_RESULT.json` ·
  `reil_c6_rebuild_20261124/MANIFEST.json` · `reil_c4_arrays_20261013/MANIFEST.json` · `evidence/reil_c4e1_20261106/run/` 의 iterdir 여덟 — 일반 파일 여덟뿐) 이고 run-a 의
  신뢰 기대값 (`P0_RESULT_SHA256` 82 · `SEAL_MANIFEST_SHA256` 84 · `ARRAYS_MANIFEST_SHA256` 86 · `E3A_RUN_FILES` 91–98) 과 같다. **자료 둘은 지금 없어 고정값**
  (launcher_a `DATA_FILES` 60–61 = 판정기 v3 75–76 = run-a `_expected_inputs` 1601 (`p0.SHA_XLSX` · `p0.SIZE_XLSX` · `p0.SHA_UTIL` · `UTIL_BYTES` 90) = 외곽 v3
  `DATA_SHA256` 63–64) 을 적었다 — 복원 (r) 이 같은 바이트를 두지 못하면 r10 · r12 에서 먼저 멈추고, 그래도 두 프로그램이 시작 때 다시 잰다. `limits_a` = `LIMITS_A` (run-a 71 =
  launcher_a 133) · `times_s` = `TIMES_S` (run-a 66–67 — `child_wait` 28,500.0 이 **안에** 있다 = launcher_a `dict(TIMES_S, child_wait=child_wait_s)` 956 · 기본 `CHILD_WAIT_S` 1040) · `n_workers` 4 ·
  `tick_s` 1.0 · `disk_every_s` 5.0 (run-a 54–56 = launcher_a 127–129) · `paths` = launcher_a `WORK` 47 · `DATA` 48 · 이 요청서가 고정하는 `<E>` (run-a 는 `--work` ·
  `--xlsx` 의 부모 · `--evidence` — launcher_a `build_argv` 784–797 이 같은 문자열을 준다).
- **증거 폴더 `<E>` = `BMS/evidence/reil_c4a_20261208` (고정):** `paths.evidence` 가 결속되므로 E1 처럼 T_a 의 날짜로 정할 수 없다. 이름 규칙 `^reil_c4a_20[0-9]{6}$`
  (launcher_a 150 · 외곽 v3 50 · 판정기 v3 85 · 끝 기록 작성기 v3 29) 은 꼴만 보고 날짜를 대조하지 않는다. `20261208` 은 **이 요청서 (v1 · v2 — 같은 날) 의 날짜 이름표** 이고 실행 날짜가 아니다
  (E1 재개의 선례 §120 — "날짜가 아닌 재개 순번 이름표") — 시각의 정본은 T_a (`00_overall.json` · 승인 §). 지금 `evidence/` 에 이 규칙의 이름은 0 이고 (`reil_c4a_impl_20261208` 은
  규칙 밖), b1 이 다시 확인한다. 이 이름은 한 번만 쓸 수 있다 — 다시 하려면 새 이름표의 새 요청서다.

### 1-4. 승인 블록 꼴 (승인 § 에 정확히 하나 — 이 요청서의 sha 는 승인 때 채운다 · 요청서는 자기 sha 를 담을 수 없다)

```c4a-approval
{"kind": "C4A_EXECUTION", "decision": "APPROVED", "scope": "C4-A phase_a 실자료 실행 1 회", "execution_request": {"path": "docs/REIL_C4A_EXEC_REQUEST_v2_20261208.md", "sha256": "<요청서 sha>"}, "user_text": "<1저자 원문>"}
```

- **키 = `APPROVAL_KEYS`** (run-a 108 = launcher_a 121 = 판정기 v3 102) 정확히 다섯 · `kind` `C4A_EXECUTION` · `decision` `APPROVED` · `scope` = `APPROVAL_SCOPE` · `execution_request`
  = 정확히 `{path, sha256}` (path = `bms-balancing` 기준 상대 · `..` 없음 · `BMS/path` 가 인자의 요청서와 resolve 로 같은 파일 · sha256 = 인자 = 이 요청서 바이트) · `user_text` =
  공백만이 아닌 1저자 원문 (있음만 본다 — 누가 썼는지는 인증하지 못한다 · v4 §9 의 8). run-a 687–711 · launcher_a 565–596 · 판정기 v3 532–558.
- **승인 § 의 자르기:** 원장에서 `## §NN ` (끝 공백 포함) 로 시작하는 줄이 정확히 하나 · 그 줄부터 다음 `## §` 로 시작하는 줄 전까지 (없으면 파일 끝까지) 의 바이트 (run-a
  605–624 · launcher_a 842–854 · 판정기 v3 659–676 — 줄 = `\n` 로 끝나는 바이트). 그 안에서 ```` ```c4a-approval ```` 로 시작하는 줄이 정확히 하나여야 한다. `§NN` 은
  `^§[0-9]{2,3}$`.
- **승인 § 의 내용 (E1 §115 · §120 의 꼴):** 제목 줄 `## §NN C4-A phase_a 실자료 실행 승인 — 1저자 원문 "…" · 실행 요청서 v2 (`<요청서 sha 앞 8>…`) · T_a <T_a> (… · 덧붙임 —
  위 §0–§(NN−1) 은 그대로)` · 1저자 원문 · 승인 범위 (§4 의 r0 → g3 · h1 · §7-3 · 결과 § · 결과 검토 발송문 · 첫 예상 밖 결과에서 멈춤 · 재시도 0) · 읽기 경로 결과 (r0–r3 ·
  a0 앞) · 시각 (T_a · T_end = T_a + 36,000 · T_end − R · 착수 상한 T_a + 5,400) · 자리표시자 값 (`§NN` · `<요청서 sha>` · `<E>` · `<R>`) · 보존 규칙 · 실행 방식 (§4 머리) ·
  위 블록 하나.
- **a → h1 사이 원장 바이트 불변 (덧붙임 포함):** run-a (준비) · launcher_a (사전 대조) 가 §NN 원문 sha 를 재고, 판정기 v3 (c7 · `phase_a.section_unchanged` 580–586) 와 h1 이
  같은 규칙으로 다시 잘라 대조한다. §NN 은 a 커밋 때 원장의 마지막 § 이므로 원문이 파일 끝까지다. **뒤에 `\n## §…` 꼴로 새 § 를 덧붙이면 §NN 원문 끝에 빈 줄 하나가 더해져
  sha 가 달라진다** (판정기 v3 681 docstring 의 "뒤에 새 § 를 붙여도 §N 원문은 같다" 는 덧붙임이 빈 줄 없이 `## §` 로 시작할 때만 참 — §10 의 12). 그래서 결과 § 는 h1 뒤에
  쓰고, 실행 뒤의 재절단은 **a 커밋의 원장 바이트** 에서 한다.

### 1-5. 전제 (r0 · r4 · b1 에서 확인 · 다르면 멈춤)

- **이 세션의 스크래치패드:** `SP` = `/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad` 는 상수다 (launcher_a 46 · 외곽 v3 35 ·
  RES-IF1 도구 31). venv · 시험 도구 · 자료 · 작업 폴더가 모두 그 아래다. **이 실행은 이 SP 가 있고 봉인 venv · `pytest_t` 가 그대로인 세션에서만 할 수 있다** (b9 의 RES-IF1
  이 확인). SP 가 지워졌거나 venv 가 바뀌었으면 멈춘다 — 이 요청서 안에서 재설치 · 재봉인 · 고치기는 하지 않는다 (정정 기록 덧붙임의 중지 규칙 · 새 C4-ENV 승인 필요).
- **없어야 하는 것:** `evidence/` 아래 이름 규칙 `^reil_c4a_20[0-9]{6}$` 의 항목 0 · `<E>` · `SP/c4a` (launcher_a 의 작업 폴더 — pycache `SP/c4a/pycache/07_phase_a` 는 새 빈
  폴더여야 · 1069–1071) · `SP/c4e1` · `<R>` = `SP/c4a_restore` · `SP/c4a_read_path.json` · `SP/c4a_commit_*`.
- **있어야 하는 것:** `SP/reil_env18/venv/bin/python` · `SP/reil_env18/pytest_t` · 이 요청서 파일 (`BMS/docs/REIL_C4A_EXEC_REQUEST_v2_20261208.md` · sha = 승인 블록) ·
  §1-1 의 바이트 · `/usr/bin/{timeout, setsid, nohup, sha256sum, git}`.
- **Git:** 작업 트리 변경 0 · HEAD = origin 의 브랜치 (a 전). **c1 → launcher_a 반환까지 이 저장소에 커밋 0** — launcher_a 는 단계 시작 · 끝의 HEAD 가 같아야 한다
  (`_record_problems` 412–413 · 판정기 `meta.head_unchanged`). stop hook 이 커밋 · push 를 요구해도 하지 않는다 (E1 §121 의 밝힘 3).
- **디스크 여유** ≥ 5 GiB (`LIMITS_A` `disk_free`) + 새 산출 ≤ 1 GiB (`disk_new`) — 지금 25,028,505,600 B (b7 의 `00_start.txt` 에 기록).
- **사람:** r1 의 `add_repo` 카드를 1저자가 앱에서 승인해야 한다 (a0 앞). c 동안 (약 8 h) 세션이 살아 있어야 한다 (§10 의 1). **r0 전에 1저자가 이 세션의 권한
  상태를 확인한다** — 셸 · 편집 도구의 호출에 승인 카드가 뜨지 않아야 한다 (a0 뒤 a2 → r4–r12 → b → c1 의 순차 호출 약 20 회가 카드를 기다리면 착수 창 5,400 s 를 잃는다 ·
  `EXR-N3`). 확인하지 못하면 r0 을 하지 않는다.

### 1-6. launcher_a 의 사전 조건 ↔ 이 실행 (읽은 근거 · 줄 번호는 grep 으로 대조)

| 조건 | launcher_a | 이 실행에서 |
|---|---|---|
| 단계 `phase_a` · 절 `^§[0-9]{2,3}$` · sha 인자 셋 소문자 16 진 64 · 경로 인자 셋 절대 | `main` 1159 · 1169–1176 | 외곽 v3 `launch_argv` 211–218 이 `00_overall.json` (b6) 의 값으로 만든다 |
| 증거 폴더 = `BMS/evidence/reil_c4a_YYYYMMDD` · 미리 만든 폴더 · 링크 아님 | 1177–1179 · `EVIDENCE_NAME` 150 | b1 의 `mkdir <E>` |
| 기록 여섯 `<E>/07_phase_a.{precheck.json, meta.json, stdout.log, stderr.log, porcelain_start.txt, porcelain_end.txt}` 없음 (lstat) | 1057 · 1066–1068 · `RECORD_FILES` 151 | 새 `<E>` |
| pycache `SP/c4a/pycache/07_phase_a` 없음 → 새로 (부모 포함) · `SP/c4a/{mpl, tmp}` | 1058 · 1069–1073 | b1 이 `SP/c4a` 없음을 본다 |
| 자식 env — 비밀 형태 · `GIT_SSL_CAINFO` 밖의 `GIT_*` · `SSH_ASKPASS` 를 빼고 MPL · TMP · BLAS · `GIT_TERMINAL_PROMPT` 를 둔다 (이름만 meta) | `_child_env` 373–379 · 144–147 | — |
| 고정 argv (`run-a` · venv · 봉인 · 배열 · `--xlsx` · `--util` = `SP/c4e1/data/…` · 목록 · 요청서 · 절 · `--work SP/c4a` · `--evidence <E>` · `--out <E>/run`) | `build_argv` 784–797 · 1076–1079 | — |
| SOURCES_A 목록 (sha = 인자 · schema · 경로 일곱 정확 · 모듈 바이트) | `precheck` 929–932 · `_load_list` 214–240 · `_check_files` 243–259 | §1-1 · 결속 블록 |
| FRAME (같은 순서 · 네 파일) | 933–934 · `frame_problems` 832–839 | 외곽도 띄우기 전에 같은 대조 (v3 302–316) |
| 목록 밖 실행 파일 둘 | 935–936 · `EXTRA_EXECUTED` 57–59 | §1-1 |
| C6 lock 결속 (MANIFEST → lock 항목 → lock 바이트 → 머리줄의 env_profile sha) | 937–938 · `_seal_lock_problems` 262–287 | 정적 확인 (§1-7) |
| 개별 모듈 가림 0 · `scripts` 네임스페이스 | 939 · `_leaf_shadow_problems` 290–298 | 정적 확인 (§1-7) |
| 해석기 · 플래그 · 실행 스크립트 = 대조한 run-a · `run-a` | 940–944 | — |
| 탐침 (venv python `-I -B -X pycache_prefix` · 플래그 · sys.path 가림 · 적재 선택) | 945–949 · `_probe` 357–370 · 344–347 · 301–336 | venv 가 봉인 그대로 (b9) |
| 자료 둘 = `DATA_FILES` (일반 파일 · resolve 가 자기 자신) | 950–951 · 60–61 · `_read_regular` 195–211 | r4–r12 · b10 |
| 입력 열셋 읽기 실패 0 | 952–953 · `measure_inputs` 801–829 | 결속 블록 `inputs` |
| 실행 승인 결속 (요청서 sha · 승인 블록 · 결속 블록 = 소비값) | 954–961 · `approval_problems` 857–915 | §1-3 · §1-4 |
| 실행 요청서 ≠ 구현 요청서 v4 · `disk_new` 양의 정수 | 962–968 | — |
| 시작 Git 기록 (HEAD · porcelain) 이 성공해야 자식 | 1095–1101 · `_record_problems` 398–414 | — |
| 자식 대기 기한 = t_L0 + 28,500 · 넘으면 그룹 SIGKILL · 정리 공통 기한 20 s | 1055 · 1104 · 1106–1107 · `_run_child` 754–780 · `_cleanup_group` 712–751 | §9 |
| 사후 대조 (목록 둘 · 실행 파일 · 자료 · `identity_link` · pycache 빔 · 그룹 empty · 기한 · 미종료 0 · HEAD 불변) | `postcheck` 984–1025 | **c 동안 커밋 0** · 자료 · 소스 불변 |
| 확인 ④ — 자식 종료 뒤 `<E>` 전체 바이트 ≤ 1 GiB (b 의 파일 포함) | 1124–1128 · `check4` 976–981 | §7-6 |
| 단계 판정 여섯 항 · `handoff_allowed` · meta (배타) · 쓰기 실패 → stderr JSON · rc 4 | 1133–1149 · `stage_verdict` 1028–1033 | — |
| stdout 요약 한 줄 · rc 0 (complete) / 1 · 의도된 거부는 무엇도 만들기 전 SystemExit | 1150–1153 · 1066–1070 · 1169–1179 | 외곽이 `07_phase_a.outer_stdout.txt` · `outer_stderr.txt` 로 받는다 |

- **run-a (자식):** 출력 폴더 = `<E>/run` (`prepare_a` 1711–1712 · 새로 1741–1748) · 기록 열둘 = `STORE_A.json` · `SUPERVISOR_A.jsonl` (runner_a 호출이 있을 때) · `RECORD_FILES_A`
  120–121 의 열 (`HEADER` · `IDENTITY` · `ROWS_A` · `COUNTS` · `ROW_INTEGRITY_A` · `WARNINGS` · `RULE_A` · `RESOURCES` · `OPERATION` · `END_RECORD` — 마지막 쓰기) = 판정기 v3
  `RUN_FILES_A` 90–91. rc 0 = 유효 · 2 = 무효 · 3 = 시작 전 거부 (`main` 2023–2043). 준비 순서 = 승인 결속 → SOURCES_A → 환경 identity (`e3a.identity` → `c5.env_identity`) →
  입력 결속 · 배열 → 출력 폴더 → util 적재 (sha · AST 뒤 — 받은 외부 코드를 venv 자식 안에서 실행) → 자료 적재 · P0 정확 대조 → 옵션 → 게이트 → 배열 (1691–1803).
- **판정기 v3 (c7):** 읽기 = `00_overall.json` · FRAME 목록 · FRAME 의 네 파일 · 복사본 셋 · `07_phase_a.*` (기산점 · 외곽 기록 · 감시 · 잔류 · meta · precheck · stdout.log) ·
  `run/` (END_RECORD · SUPERVISOR_A · COUNTS · ROW_INTEGRITY_A · STORE_A · WARNINGS · HEADER · IDENTITY) · 이 요청서 · 원장 — 파일마다 한 번. 쓰기 = `07_phase_a.judge.json`
  배타 하나. 반환 0 MATCH · 1 STOP · 2 거부 (693–723). phase_a 의 항목 57 (공통 43 · phase_a 14 — §5-4 · §5-5).
- **끝 기록 작성기 v3 (g1):** 읽기 = 복사본 셋 (`COPIES_A`) · launcher_a · `00_overall.json` · `00_start.txt` · `01_probe/` (없음 — 빈 표) · `03_read_path.json` · 디스크 ·
  `07_phase_a` 의 행 (`step_row` 79–132). 쓰기 = `06_end.json` (임시 → link). 반환 0 · 5 (기록 실패) · 2 (거부) (135–203).

### 1-7. 정적 검사 (이 요청서 · 실행 0)

- **결속 블록:** 블록을 run-a · launcher_a 와 같은 규칙 (여는 줄 · 닫힘 · 중복 키 거부) 으로 읽고, 두 프로그램의 `consumed` 를 그 코드 줄 그대로 다시 만들어 키마다 `_canon`
  대조 — 아홉 키 모두 같음 (launcher 쪽 · run-a 쪽 모두). 상수는 AST 로만 읽었다 (대상 코드 import · 실행 0). 저장소 입력 열하나는 sha256 · 크기를 쟀고 run-a 의 신뢰
  기대값과 같다. 자료 고정값은 다섯 파일 (launcher_a · 판정기 · run-a 의 p0 · 외곽 · E 의 run) 에서 같다.
- **명령 줄의 물리 줄 검사:** §4 · §7-3 의 코드 블록은 줄마다 이름표 하나로 시작하는 한 완전한 명령이다 — 줄 연속 (`\`) · here-document · 명령을 잇는 `→` 없음. 조건 ·
  순서는 코드 블록 밖의 글로만 적는다. **결과 (v2):** 명령 줄 43 (§4 37 · §7-3 6 — v1 과 같은 이름표) · §8 고정 명령 다섯 · 이름표 중복 0 · python `-c` 본문 8 개 (펼치기 전 — §4 셋 · 고정 다섯) 와 펼친 줄
  안의 본문 모두 AST 파싱 통과 · 자리표시자를 시험 값으로 펼친 42 줄 (r1 은 세션 도구) 모두 `bash -n` 통과 · 남은 자리표시자 0 · `<확인>` = E1 v3 §8 의 글자 · r3 = E1 d3 의 글자.
  결속 블록 검사의 변이 시험 열둘 (float ↔ int · `child_wait` 뺌 · 측정 몫 · 경로 끝 `/` · sha · bytes · FRAME sha · 입력 하나 뺌 · scope 글자 · 중복 키 · 블록 둘) 을 모두 잡았다.
- **고정 명령의 합성 시험 (스크래치 폴더에서만 · 저장소 · SP 의 실제 대상 0):** `<자료 검사>` — 합성 폴더 (이름 다름 · 크기 다름 · 링크) 에서 rc 1 과 기록 · 기대값만 바꾼 사본으로
  rc 0. `<비밀 검사>` — 원장 · `.gitattributes` · 이 요청서 · E1 증거의 기록 다섯에서 hits 0 · 합성 토큰을 넣은 파일에서 hit (값은 출력하지 않음). `<무자격 git>` — git 을
  부르지 않는 사본 (exec 대신 이름 출력) 으로 뺀 이름 = E1-2 의 규칙 (E1 launcher v6 `child_env` 389–395 = launcher_a `_child_env` 373–379) 의 결과. b6 의 `printf` — 시험 T_a 로
  펼쳐 합성 폴더에 쓴 JSON 이 외곽 v3 `overall` 194–208 의 규칙 (다시 구현) 을 통과하고 세 `{path, sha256}` 이 결속 블록 · 요청서 경로와 같다. h1 — 합성 기록 묶음에서 통과 (`basis` `upper_bound`) · 준비가 길어 상한이 300 s 를 넘는 묶음에서 추정으로 통과 (`basis` `estimate`) ·
  어긋남 넷 (키 하나 없음 · STORE_A sha · 사건 · 시각) 을 각각 잡음 · (v2) `STORE_A.json` 없음 → 예외 없이 기록 · 시계 역행 → `order_ok` false. **v2 의 합성 시험:** `<무자격 git>` —
  남는 `GIT_*` = `GIT_SSL_CAINFO` + 둔 설정 일곱 (값까지 고정값) · stderr 의 `env_set` 일곱 · `<git 사전 확인>` 과 env 조각이 글자까지 같음. `<git 사전 확인>` — 스크래치 폴더의 합성 저장소
  (`<무자격 git>` 으로 `init` · `remote add` — 진짜 git · 원격 접속 0) 에서 rc 0 (원천 = command + local · 유효 출처 = 고정 URL) · 사용자 · XDG 설정에 `insteadOf` · 자격 도우미 · 프록시 ·
  `include` 를 둔 HOME 에서도 rc 0 (설정이 꺼짐) · local 어긋남 여섯 (`insteadOf` · `include.path` · `http.sslVerify=false` · `credential.helper` · `http.extraHeader` · 다른 URL) 을 각각
  rc 1 로 잡음 · 저장소 없음 rc 1 · 출력에 비밀 값 0. `<비밀 검사>` — URL 계정 꼴 hit (값 출력 0) · 계정 없는 URL 넷 hits 0 · `*API_KEY` 값 hit · v2 무늬로 넓은 집합 335 파일 (E1 증거 ·
  C4-A 구현 증거 · 이 요청서의 증거 · 초안 셋 · launcher_a · run-a · RES-IF1 도구 · 원장 · v1 · 이 요청서) hits 0. 결과 57 / 57 (`v2/check_run.txt`).
- **파일 집합 대조:** 판정기 `RUN_FILES_A` = run-a `STORE_A_NAME` · `SUPERVISOR_NAME` · `RECORD_FILES_A` (열둘) · launcher_a `RECORD_FILES` = 외곽 `LAUNCHER_FILES` · §7-1 의 c 목록 =
  외곽 `names()` 의 정상 집합 (임시 · 오류 · 묘비 제외) + 감시 + 잔류 1 + 판정 + `run/` · 판정기 `ABSENT` ⊂ 외곽이 쓰는 이름 · 복사본 셋 = 외곽 `FRAME_COPIES` = 판정기
  `FRAME_COPIES` = 작성기 `COPIES_A` · 상수 (§1-2 의 결합) 일치 · 판정기 항목 57 (AST). 검사 도구 · 결과는 `evidence/reil_c4a_exec_request_20261208/` 에 보존한다 (v2 판 = `v2/` 아래 — `check_request_v2.py` · 결과 · `REVIEW_DIFF_v1_v2.txt` · v1 판 = 그 위의 `tools/` 의 `consts.py` ·
  `binding.py` · `mutate_binding.py` · `check_request.py` · 결과 `check_run.txt` · `check_results.json` · `binding_check.txt` · `mutate_binding.txt` · 설계 메모 `DRAFT_NOTES.md` ·
  초안 → 이 판의 차이 `REVIEW_DIFF.txt` — 만든 곳 `SP/c4a_exec/` · 합성 시험 파일 `fixture/` 는 보존하지 않는다).
  정적 검사 통과는 동작 보장이 아니다.

## 2. 검토 지적 · 결정 ↔ 이 요청서

| 근거 | 이 요청서 |
|---|---|
| **`IMR-IF1` 안 A** (정정 기록 §2 · 원장 §162) | FRAME 4 파일 `bf873b2d…` 그대로 (§1-1 · 결속 `sources_a_frame`) · wrapper = 셸 줄 b2–b4 · b6 · c1 · `00_overall.json` 의 칸 (외곽 v3 14–15 · 194–208) |
| **`IMR-N2` (a)** U2 ↔ 시간 상수 | §1-2 의 결합 문장 · §9 |
| **`IMR-N2` (b)** 실행 직전 RES-IF1 1 회 + `SP/c4e1/data` 연속성 | b9 (rc 0 이어야) · b10 (복원 뒤 r12 와 따로 · 실행 직전) |
| **`IMR-N2` (c)** `t_a0 − S0 ≤ 300 s` 사후 교차 | h1 (`outer_start.epoch` · `launch_epoch` ↔ `run/HEADER.json`) · §5-6 |
| **`IMR-N1`** 사후 검토의 셋 | h1 (`END_RECORD.validity.valid` · HEADER · IDENTITY **양쪽** `section_sha256` · STORE_A 완료 기록) · §5-6 · §10 의 11 |
| **`IMR-N3`** 경계 기록 | §10 의 10 |
| agy Q4 (`MAX_CALLS["phase_a"]` 5 는 U2 = v4 §8 일 때) | §1-2 (U2 = v4 §8) |
| 원장 §163 의 U3 (원천에서 다시 받기 · 네트워크는 그 단계뿐 · 승인 뒤) | r0–r12 · §5-1 · §5-2 · §10 의 3 |
| 원장 §163 의 U4 · U5 (가) | §1-2 · §10 의 9 |
| 결과 보고서 §7 의 넘긴 것 (`00_overall.json` · FRAME 넷 · `t_a0 − S0` · U2 / U4 / U5) | b6 · §1-1 · h1 · §1-2 |
| E1 §116–§117 · 재개 R1 (`add_repo` 카드가 시계 안에서 사람을 기다림) | r0–r3 을 a0 앞에 · §5-1 |
| E1 §120 (이름표 · 날짜 아님) | `<E>` = `reil_c4a_20261208` (§1-3 끝) |
| 템플릿 §7-3 의 비밀 검사 도구 `SP/c4_0a/lint/secret_scan.py` 가 없음 (지금 SP 에 `c4_0a` 없음) | `<비밀 검사>` (§8 · 새 · 검토 대상) |
| E1 §121 의 밝힘 (run 중 커밋은 HEAD 대조를 깨뜨린다) | §1-5 · §6-5 |
| **v1 검토 `EXR-IF1`** (agy `ACCEPT_IF` 의 조건 · 원장 §166) — `<무자격 git>` 이 E1-2 `fetch_env` 와 받기 전 확인을 빠뜨림 | §8 `<무자격 git>` · `<git 사전 확인>` · §4 r7 · §5-2 · §10 의 3 · §13 |
| v1 검토 `EXR-N1` (h1 — `STORE_A.json` 없음 · 시계 역행) | §4 h1 · §5-6 · §13 |
| v1 검토 `EXR-N2` (`<비밀 검사>` URL 계정 · `API_KEY` · g3 반환) | §8 `<비밀 검사>` · §4 g3 · §4 g 의 글 · §13 |
| v1 검토 `EXR-N3` (v1 → v2 경로 여섯 · a0 전 권한 확인) | §1-4 · §1-5 · b1 · b6 · b7 · §5-4 · §1-5 사람 · §13 |

## 3. 단계 · 배정

| # | 단계 | 대상 · 허용 활동 | 시간 | 기대 | 어긋나면 |
|---|---|---|---|---|---|
| r (앞) | **읽기 경로** r0–r3 — 세션 도구 `add_repo` 한 번 (owner `REIL-UConn` · repo `Multi-Objective-Optimization-for-Lithium-Ion-Battery-Degradation-Diagnostics` · access `read`) → `SP/c4a_read_path.json` | 세션 도구 한 번 · 제안된 clone 명령 실행 0 · 저장소 쓰기 0 | **a0 앞 (시계 밖)** · 사람의 카드 승인 | `attached` · `public_served` | 멈춤 (a0 · a · `<E>` 없음 · 결과 § 만) |
| a | a0 T_a → 승인 기록 §NN (§1-4 · T_a · 읽기 경로 결과 · `c4a-approval` 하나) · 보존 규칙 (`evidence/reil_c4a_20261208/** -text`) → 비밀 검사 → 커밋 | 문서 · Git (add · commit) | 착수 창 안 | 비밀 0 | 멈춤 |
| r (뒤) | **자료 복원** r4–r12 — `<R>` 새로 → 무자격 git 다섯 (init · remote · fetch · show 둘 — E1-2 의 단계) → `<R>/blobs` → 대조 → `SP/c4e1/data` 새로 · 복사 → 대조 | **네트워크는 r5–r9 뿐** · SP 쓰기 · 저장소 쓰기 0 · 자료 개봉 0 | 착수 창 안 · git 단계마다 ≤ 240 s · 기대 약 10 s (E1-2 4.6 s) | 두 파일 sha · bytes = 고정값 · 폴더 = 정확히 둘 | 멈춤 (`<E>` 없음 · 결과 § 만) |
| b | 착수 검사 (§1-5) → `<E>` → 복사본 셋 · 복원 기록 → `00_overall.json` → `00_start.txt` (UTC · 디스크 · sha 12) → **RES-IF1** → **자료 연속성** → 확인 → 커밋 관문 | 파일 복사 · 읽기 · Git | 착수 창 안 | sha 일치 · RES-IF1 rc 0 · 자료 ok | 멈춤 (그때 있는 `<E>` 의 파일을 커밋 관문으로 · 결과 §) |
| c | **phase_a** — c1 (기산점 · 외곽 `start` 를 떼어 띄움) → c2 감시 (조각 6,600 s · ≤ 5 회) → c3 잔류 → (c4 · c5 · c6) → c7 판정기 → 수동 판정 → 커밋 관문 | §4 의 c · **c1 → launcher 반환까지 커밋 · 원장 변경 0** | S0 ≤ T_a + 5,400 · 단계 기한 = S0 + 28,800 · 기대 경과 약 7.5–8 h (보증 아님) | §5-4 · §5-5 | 멈춤 → g |
| g | g0 사후 RES-IF1 (기록 · 판정 밖) → g1 끝 기록 `06_end.json` → 커밋 관문 → 작성 저장소 동기화 fetch · push + 반환 기록 (`08_g3_return_<i>.txt`) | 문서 · Git | push 반환 ≤ T_end 일 때만 예산 준수 주장 | 목록 밖 0 | 멈춤 (기록만) |
| h | h1 사후 교차 확인 (기록 · 판정 밖) → 커밋 관문 (반환 기록 포함) → 결과 § → 결과 검토 발송문 → **멈춤** | 읽기 · 문서 · Git | 예산 밖 | — | 기록만 |

- **멈춤** = 다음 실행 단계로 가지 않는다. 재시도 · 수정 · 다른 근거로의 대체 · 이름을 바꾼 재착수 · 다른 원천 · 옛 자료의 재사용을 하지 않는다. c 에서 멈추면 그 단계의 기록을 §7
  대로 커밋하고 g 를 한다 (커밋 관문 · 끝 기록이 실패하면 거기서 멈춘다 — §6-4 · §7-3). r 에서 멈추면 `<E>` 를 만들지 않고 결과 § · 발송문만 쓴다 (도구 출력은 결과 §에 그대로
  · 템플릿 p 의 선례). b 에서 멈추면 그때 있는 `<E>` 의 파일을 커밋 관문 (x = b · 있는 그대로) 으로 커밋하고 결과 § · 발송문을 쓴다 (c · g 없음 · b1 에서 멈추면 `<E>` 가 없고, b2 전에
  멈추면 커밋할 것이 없다 — 빈 `<E>` 는 지우지 않는다).
- **r (앞) 의 멈춤은 a0 전이다** — T_a · 승인 § · `<E>` 가 없고 실행은 시작되지 않았다. 다시 할지는 1저자가 정한다 (자동 재시도 없음). 같은 요청서로 다시 하려면 1저자의 새 승인 원문이
  필요하다 (승인 § 는 a 에서만 쓴다).

## 4. 정확한 명령

`BMS` = `/home/user/Yonghoon-DEM-DFT/bms-balancing` · `SP` = §1-5 의 스크래치패드 · `<E>` = `BMS/evidence/reil_c4a_20261208` (고정) · `<R>` = `SP/c4a_restore` · `<T_a>` = a0
의 출력 (숫자) · `§NN` = 1저자 승인을 기록한 원장 절 · `<요청서 sha>` = 이 요청서 파일의 sha256 (승인 블록의 값) · `<확인>` · `<비밀 검사>` · `<무자격 git>` · `<git 사전 확인>` · `<자료 검사>` = §8
의 고정 명령 · `<브랜치>` = CLAUDE.md 하드 룰 1 의 본진 (지금 `claude/14-gate-code-review-9qkx05` — 실행 때 세션 하네스가 다른 이름을 지정하면 하네스가 우선) · `<i>` = g3 의
시도 번호 (1 부터) · `<x>` · `<목록 x>` = §7-3. 실제 명령은 절대 경로 · 숫자로 풀어 쓰고, 그 밖의 글자는 바꾸지 않는다 (A2_PROC_01). 줄마다 셸 도구의 새 호출 하나이고 cwd 는
저장소 루트 (`/home/user/Yonghoon-DEM-DFT`) 다 — 이 요청서의 줄은 `cd` 를 쓰지 않는다. **실행 방식 (E1 §115 · §120 의 꼴):** 실행 때 SP 에 쓰는 stdlib 펼침 도구가 이 요청서
바이트의 sha = `<요청서 sha>` 를 먼저 대조하고, §4 · §7-3 · §8 의 코드 블록에서 줄을 이름표로 찾아 자리표시자만 바꾼 문자열을 도구 출력에 먼저 남긴 뒤 그대로 `bash -c` 로
실행한다. `git commit …` 의 "…" 은 `-q -m '<제목>' -m $'<세션의 속성 줄>'` 꼴의 한 줄 (§115). 커밋은 모두 §7-3 의 커밋 관문을 거친다 (a 와 결과 § 의 문서 커밋은 a1 · a2 의 꼴).

```
r0  date -u +%Y-%m-%dT%H:%M:%SZ
r1  [세션 도구] add_repo owner="REIL-UConn" repo="Multi-Objective-Optimization-for-Lithium-Ion-Battery-Degradation-Diagnostics" access="read"
r2  date -u +%Y-%m-%dT%H:%M:%SZ
r3  /usr/bin/python3.11 -I -c 'import json, sys; d = {"kind": "REIL_E113_READ_PATH", "utc_before": sys.argv[1], "utc_after": sys.argv[2], "input": {"owner": "REIL-UConn", "repo": "Multi-Objective-Optimization-for-Lithium-Ion-Battery-Degradation-Diagnostics", "access": "read"}, "status": sys.argv[3], "tool_result_summary": sys.argv[4], "clone_command_executed": False}; sys.exit(3) if d["status"] not in ("attached", "public_served", "refused", "declined", "error") else None; open(sys.argv[5], "x", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True) + "\n")' '<r0 의 출력>' '<r2 의 출력>' '<status>' '<요약>' SP/c4a_read_path.json
a0  t=$(date -u +%s); echo "T_a=$t UTC=$(date -u -d @$t +%Y-%m-%dT%H:%M:%SZ)"
a1  <비밀 검사> BMS/.gitattributes BMS/docs/REIL_PREREQUISITES_STATUS_20261004.md
a2  <확인> && git add BMS/.gitattributes BMS/docs/REIL_PREREQUISITES_STATUS_20261004.md && <확인> && git commit …
r4  test ! -e SP/c4e1 && test ! -e <R> && mkdir <R> && mkdir <R>/blobs
r5  set -C; { printf '== r5 begin %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"; timeout 240 <무자격 git> init -q <R>/git; r=$?; printf '== r5 end rc=%s %s\n' "$r" "$(date -u +%Y-%m-%dT%H:%M:%SZ)"; } >> <R>/02_git.txt 2>&1; test "$r" -eq 0
r6  set -C; { printf '== r6 begin %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"; timeout 240 <무자격 git> -C <R>/git remote add origin https://github.com/REIL-UConn/Multi-Objective-Optimization-for-Lithium-Ion-Battery-Degradation-Diagnostics.git; r=$?; printf '== r6 end rc=%s %s\n' "$r" "$(date -u +%Y-%m-%dT%H:%M:%SZ)"; } >> <R>/02_git.txt 2>&1; test "$r" -eq 0
r7  set -C; { printf '== r7 begin %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"; timeout 240 <git 사전 확인> <R>/git && timeout 240 <무자격 git> -C <R>/git fetch --depth 1 --filter=blob:none origin 1188c371e5836df4a7e5f5acf336a34ffd4027e6; r=$?; printf '== r7 end rc=%s %s\n' "$r" "$(date -u +%Y-%m-%dT%H:%M:%SZ)"; } >> <R>/02_git.txt 2>&1; test "$r" -eq 0
r8  set -C; { printf '== r8 begin %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"; timeout 240 <무자격 git> -C <R>/git show 1188c371e5836df4a7e5f5acf336a34ffd4027e6:LFP_Data.xlsx > <R>/blobs/LFP_Data.xlsx; r=$?; printf '== r8 end rc=%s %s\n' "$r" "$(date -u +%Y-%m-%dT%H:%M:%SZ)"; } >> <R>/02_git.txt 2>&1; test "$r" -eq 0
r9  set -C; { printf '== r9 begin %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"; timeout 240 <무자격 git> -C <R>/git show 1188c371e5836df4a7e5f5acf336a34ffd4027e6:util_LFP.py > <R>/blobs/util_LFP.py; r=$?; printf '== r9 end rc=%s %s\n' "$r" "$(date -u +%Y-%m-%dT%H:%M:%SZ)"; } >> <R>/02_git.txt 2>&1; test "$r" -eq 0
r10  <자료 검사> <R>/blobs <R>/02_blobs.json
r11  mkdir SP/c4e1 && mkdir SP/c4e1/data && cp <R>/blobs/LFP_Data.xlsx <R>/blobs/util_LFP.py SP/c4e1/data/
r12  <자료 검사> SP/c4e1/data <R>/02_data.json
b1  /usr/bin/python3.11 -I -c 'import os, re, sys; e = sorted(n for n in os.listdir("BMS/evidence") if re.fullmatch(r"reil_c4a_20[0-9]{6}", n)); print(e); sys.exit(1 if e else 0)' && test ! -e <E> && test ! -e SP/c4a && ! compgen -G 'SP/c4a_commit_*' > /dev/null && test -x SP/reil_env18/venv/bin/python && test -d SP/reil_env18/pytest_t && test "$(sha256sum BMS/docs/REIL_C4A_EXEC_REQUEST_v2_20261208.md | cut -c1-64)" = "<요청서 sha>" && mkdir <E>
b2  cp BMS/docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt <E>/00_outer.py
b3  cp BMS/docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt <E>/00_judge.py
b4  cp BMS/docs/REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt <E>/00_end_writer.py
b5  cp SP/c4a_read_path.json <E>/03_read_path.json && mkdir <E>/02_restore && cp <R>/02_git.txt <R>/02_blobs.json <R>/02_data.json <E>/02_restore/ && cmp SP/c4a_read_path.json <E>/03_read_path.json && cmp <R>/02_git.txt <E>/02_restore/02_git.txt && cmp <R>/02_blobs.json <E>/02_restore/02_blobs.json && cmp <R>/02_data.json <E>/02_restore/02_data.json
b6  set -C; printf '{"kind": "REIL_C4A_OVERALL", "section": "§NN", "T_a": %d, "T_end": %d, "R": 1800, "execution_request": {"path": "BMS/docs/REIL_C4A_EXEC_REQUEST_v2_20261208.md", "sha256": "<요청서 sha>"}, "sources_a": {"path": "BMS/evidence/reil_c4a_impl_20261208/d/sources/SOURCES_A.json", "sha256": "a2f7169e5b3eb789d20b8b9878bd776826d87f83fa1b45c512f70ce3d3c5953e"}, "sources_a_frame": {"path": "BMS/evidence/reil_c4a_impl_20261208/d/sources/SOURCES_A_FRAME.json", "sha256": "bf873b2d158de2fa224fe4b06bb9734ae54ea16c42db027e5e02999082404278"}}\n' <T_a> $((<T_a> + 36000)) > <E>/00_overall.json
b7  set -C; { date -u +%Y-%m-%dT%H:%M:%SZ; df -B1 --output=avail /home/user/Yonghoon-DEM-DFT; sha256sum BMS/docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt BMS/docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt BMS/docs/REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt <E>/00_outer.py <E>/00_judge.py <E>/00_end_writer.py BMS/scripts/reil_c4a_launch.py BMS/evidence/reil_c4a_impl_20261208/d/sources/SOURCES_A.json BMS/evidence/reil_c4a_impl_20261208/d/sources/SOURCES_A_FRAME.json BMS/docs/REIL_C4A_EXEC_REQUEST_v2_20261208.md BMS/docs/REIL_PREREQUISITES_STATUS_20261004.md BMS/scripts/reil_c4a_env_gate.py; } > <E>/00_start.txt
b8  test "$(grep -cE '^[0-9a-f]{64}  /' <E>/00_start.txt)" -eq 12 && test "$(wc -l < <E>/00_start.txt)" -eq 15
b9  set -C; /usr/bin/python3.11 -I -B BMS/scripts/reil_c4a_env_gate.py --out <E>/02_gate.json > <E>/02_gate.stdout.txt 2> <E>/02_gate.stderr.txt; r=$?; printf '%s\n' "$r" > <E>/02_gate.rc.txt; test "$r" -eq 0
b10  <자료 검사> SP/c4e1/data <E>/02_data_launch.json
c1  test ! -e <E>/07_phase_a.launch_epoch.txt && test ! -e <E>/07_phase_a.wrapper_output.txt && set -C && date -u +%s > <E>/07_phase_a.launch_epoch.txt && { setsid nohup /usr/bin/python3.11 -I <E>/00_outer.py start phase_a <E> §NN > <E>/07_phase_a.wrapper_output.txt 2>&1 < /dev/null & } && date -u +%Y-%m-%dT%H:%M:%SZ
c2  /usr/bin/python3.11 -I <E>/00_outer.py wait phase_a <E>
c3  /usr/bin/python3.11 -I <E>/00_outer.py observe phase_a <E> 1
c4  /usr/bin/python3.11 -I <E>/00_outer.py kill phase_a <E>
c5  /usr/bin/python3.11 -I <E>/00_outer.py observe phase_a <E> 2
c6  /usr/bin/python3.11 -I <E>/00_outer.py freeze phase_a <E>
c7  /usr/bin/python3.11 -I <E>/00_judge.py <E> phase_a §NN
g0  set -C; /usr/bin/python3.11 -I -B BMS/scripts/reil_c4a_env_gate.py --out <E>/08_gate_post.json > <E>/08_gate_post.stdout.txt 2> <E>/08_gate_post.stderr.txt; printf '%s\n' "$?" > <E>/08_gate_post.rc.txt
g1  chk=$(<확인>) && /usr/bin/python3.11 -I <E>/00_end_writer.py <E> "$chk"
g3  <확인> && git fetch -q origin <브랜치> && git merge-base --is-ancestor origin/<브랜치> HEAD && <확인> && { git push -u origin <브랜치>; r=$?; t=$(date -u +%s); printf 'attempt=<i> push_rc=%s return_epoch=%s\n' "$r" "$t"; set -C; printf 'attempt=<i> push_rc=%s return_epoch=%s\n' "$r" "$t" > <E>/08_g3_return_<i>.txt; test "$r" -eq 0; }
h1  /usr/bin/python3.11 -I -c 'import hashlib, json, sys, time; from datetime import datetime; from pathlib import Path; E, S, L, O = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), sys.argv[4]; j = lambda p: json.loads((E / p).read_bytes()); er, hd, idn, pc, st, jd, me = j("run/END_RECORD.json"), j("run/HEADER.json"), j("run/IDENTITY.json"), j("07_phase_a.precheck.json"), j("07_phase_a.outer_start.json"), j("07_phase_a.judge.json"), j("07_phase_a.meta.json"); lb = L.read_bytes(); pt = lb.split(b"\n"); ln = [x + b"\n" for x in pt[:-1]] + ([pt[-1]] if pt[-1] else []); hh = ("## " + S + " ").encode(); at = [i for i, x in enumerate(ln) if x.startswith(hh)]; k = next((q for q in range(at[0] + 1, len(ln)) if ln[q].startswith("## §".encode())), len(ln)) if len(at) == 1 else None; sec = hashlib.sha256(b"".join(ln[at[0]:k])).hexdigest() if k is not None else None; su = next((i.get("observed") for i in jd.get("items", []) if i.get("id") == "phase_a.section_unchanged"), None) or {}; ha = hd.get("approval") or {}; sv = {"HEADER.approval.section_sha256": ha.get("section_sha256"), "IDENTITY.section_sha256": idn.get("section_sha256"), "precheck.approval.section_sha256": (pc.get("approval") or {}).get("section_sha256"), "judge.now": su.get("now"), "ledger_slice": sec}; both = "section_sha256" in ha and "section_sha256" in idn; s_ok = both and sec is not None and len(set(sv.values())) == 1; sp = er.get("store_publish") or {}; spth = E / "run/STORE_A.json"; sb = spth.read_bytes() if spth.is_file() else None; last = {}; [last.__setitem__(x.get("key"), x.get("kind")) for x in ((json.loads(sb).get("events") or []) if sb is not None else []) if x.get("kind") in ("phase_a_complete", "phase_a_incomplete")]; ho = (er.get("handoff") or {}).get("units") or []; sha_eq = sb is not None and sp.get("sha256") == hashlib.sha256(sb).hexdigest(); nc = sorted(u for u in ho if last.get(u) != "phase_a_complete"); st_ok = sp.get("ok") is True and sha_eq and not nc; ts = datetime.fromisoformat(hd["start_utc"].replace("Z", "+00:00")).timestamp(); est = ts - hd["prepare_elapsed_s"]; s0 = st["epoch"]; d = est - s0; ub = ts + 0.001 - s0; order_ok = ub >= 0.0 and d >= -1.0; basis = None if not order_ok else ("upper_bound" if ub <= 300.0 else ("estimate" if d + 1.0 <= 300.0 else None)); t_ok = basis is not None; v = er.get("validity") or {}; ok = v.get("valid") is True and s_ok and st_ok and t_ok; rec = {"kind": "REIL_C4A_POSTRUN_CHECK", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "ledger": {"path": str(L), "sha256": hashlib.sha256(lb).hexdigest()}, "validity": {"valid": v.get("valid"), "reasons": v.get("reasons")}, "section": {"values": sv, "both_keys": both, "ok": s_ok}, "store_a": {"present": sb is not None, "publish_ok": sp.get("ok"), "sha256_equal": sha_eq, "handoff_units": ho, "not_complete": nc, "ok": st_ok}, "t_a0_minus_S0": {"S0": s0, "launch_epoch": st.get("launch_epoch"), "header_start_utc": hd["start_utc"], "prepare_elapsed_s": hd["prepare_elapsed_s"], "t_a0_estimate": est, "diff_s": d, "upper_bound_s": ub, "order_ok": order_ok, "basis": basis, "margin_s": 1.0, "bound_s": 300.0, "meta_start_utc": me.get("start_utc"), "child_start_utc": (me.get("child") or {}).get("start_utc"), "ok": t_ok}, "ok": ok}; open(O, "x", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False, indent=1, sort_keys=True) + "\n"); print(json.dumps({"validity": v.get("valid"), "section": s_ok, "store_a": st_ok, "t_a0_minus_S0": round(d, 3), "upper_bound_s": round(ub, 3), "basis": basis, "ok": ok}, ensure_ascii=False)); sys.exit(0 if ok else 1)' <E> §NN BMS/docs/REIL_PREREQUISITES_STATUS_20261004.md <E>/09_postrun.json
```

- **r (앞 · a0 전):** r0 → r1 → r2 → r3. r1 은 셸 명령이 아니라 세션 도구 호출이다 (펼침 도구가 실행하지 않는다). r1 은 사람의 카드 승인을 기다리므로 시계 밖이다 (E1 §116–§117 ·
  재개 R1 · §120). r3 은 E1 d3 의 글자 그대로이고 마지막 인자만
  `SP/c4a_read_path.json` 이다 (E1 재개 R2 의 꼴). `status` · `요약` 은 §7-2 (요약은 비밀 검사 뒤 · 계정 정보 형태가 있으면 적지 않고 그 사실만 · 따옴표는 셸 규칙대로 `'\''`).
  `status` 가 `attached` · `public_served` 밖이면 (거절 `declined` · 접근 오류 `refused` · 카드가 답 없이 닫힘 · 반환 못 받음 `error`) a0 전에 멈춘다 — r1 을 다시 부르지 않는다.
- **a:** a0 의 출력이 T_a 다. 그 뒤 승인 기록 § (§1-4) 와 보존 규칙 한 줄 (`evidence/reil_c4a_20261208/** -text` — `<E>` 의 바이트보다 먼저) 을 쓴다. a1 의 hits 0 일 때만 a2.
  a2 뒤 곧바로 r4 (착수 창이 흐르고 있다).
- **r (뒤):** r4 → r5 → … → r12 순서 · 하나라도 반환 ≠ 0 이면 멈춘다 (`<E>` 를 만들지 않는다). r5–r9 는 셸 도구 timeout 600,000 ms 로 부른다 (git 단계는 `timeout 240` —
  E1-2 `FETCH_TIMEOUT_S` 62). r5–r9 의 기록은 `<R>/02_git.txt` 하나에 차례로 붙는다 (단계마다 begin · `<무자격 git>` 의 뺀 이름 · 둔 설정 · argv 한 줄 · git 의 출력 · end · rc).
  **r7 은 받기 전에 `<git 사전 확인>` 을 먼저 부른다** (원격 접속 0 — 설정 원천 · 금지 키 · 유효 출처 · `EXR-IF1`) — 그 JSON 한 줄이 `02_git.txt` 에 남고, 반환 ≠ 0 이면 받기를 하지 않고
  r7 의 rc 가 그 값이 된다 (멈춤). r8 · r9 는
  git 의 stdout 이 곧 파일 바이트다 (`set -C` 배타 생성 · stderr 는 기록으로). r10 이 ok 일 때만 r11 — 대조한 바이트만 자료 폴더에 둔다. r12 = 복원 뒤 연속성 확인 1.
- **b:** b1 → b2 → … → b10 순서 · 하나라도 반환 ≠ 0 이면 멈춘다. b5 는 복사한 기록 넷을 `cmp` 로 대조한다 (E1 재개 d4 의 꼴 — 그 sha 는 `00_start.txt` 밖). b8 은 sha 행 정확히
  열둘 · 전체 열다섯 (시각 1 · `df` 2 · sha 12) 을 본다. b8 뒤 `00_start.txt` 의 sha 를 §1-1 과
  수동 대조한다 (복사본 셋 = 초안 셋 = FRAME 항목 · launcher_a · 목록 둘 · 이 요청서 = `<요청서 sha>` · RES-IF1 도구 · 원장은 기록만). b9 는 RES-IF1 (반환 0 이어야 — 1 · 2 · 3 이면
  c 에 들어가지 않는다) · b10 은 실행 직전의 자료 연속성 확인 2 (r12 와 따로). 그 뒤 커밋 관문 (x = b) → 곧바로 c1.
- **c (E1 의 c 와 같은 꼴):** c1 은 곧바로 돌아온다 (wrapper 는 떨어져 돈다). 돌아온 직후 c2 를 셸 도구의 배경 실행 (도구 timeout 7,200,000 ms) 으로 띄운다. **c2 를 다시
  띄우는 것은 반환 15 (조각 끝 · 비종결 확인) 를 본 뒤뿐이다** — 많아야 다섯 호출 (판정기 `MAX_CALLS["phase_a"]` 5 · 조각 6,600 s). 그 밖의 반환 · 도구가 끊음은 §6-1. 감시가
  끝 상태로 끝나면 (반환 15 밖) c3 을 한 번 → c3 의 반환 ≠ 0 이면 c4 → c5 → c5 의 반환 ≠ 0 이면 c6 → c7 (판정기) → 수동 판정 (§5) → 커밋 관문 (x = c). 감시가 반환 2 (기산점
  없음 · 형식) 면 멈춘다. **c2 의 도구 반환을 확인하지 못하면** (끊음 · 돌아오지 않음) 끊긴 시점과 무관하게 수동 실패 종결이다 — c2 를 다시 띄우지 않고 §6-1 의 마지막 행대로 한다.
  c2 사이 (조각과 조각 사이) 와 c 동안 저장소에 커밋 · 원장 변경 · 소스 · 자료 · venv 의 변경을 하지 않는다 (§6-5).
- **g:** g0 은 기록이다 — 반환과 무관하게 g1 로 간다 (반환 ≠ 0 은 §5-6 · §10 의 2). g1 의 반환 0 · `06_end.json` 있음일 때만 커밋 관문 (x = g) → g3. g1 의 반환 5 · 그 밖이면
  §6-4. g3 은 §8 · §7-5. g3 줄의 반환 = push 의 반환이다 (v2 — 줄 끝의 `test "$r" -eq 0` · `EXR-N2`) — 그래도 판단은 출력의 `push_rc=` 값과 반환 기록 파일로 한다.
- **h:** h1 은 g3 뒤 · 결과 § 를 쓰기 전 (원장이 a 커밋 그대로일 때) 에 한 번 — `<E>/run/END_RECORD.json` 이 있을 때만 부른다 (없으면 부르지 않고 그 사실을 결과 §에). 반환 ≠ 0 은
  판정 · 실행 유효성의 기록을 바꾸지 않는다 (§5-6). 그 뒤 커밋 관문 (x = r · `<목록 r>` = `08_g3_return_<i>.txt` 들 · `09_postrun.json`) → 결과 § · 결과 검토 발송문 (a1 · a2
  꼴의 문서 커밋) → push (예산 밖 · g3 과 같은 확인 · 반환 기록 없음) → 멈춤.

## 5. 판정 — 첫 예상 밖 결과에서 멈춘다

### 5-1. 읽기 경로 (r0–r3 · 수동 판정 · E1 d 그대로)

- 진행: 도구가 붙였다고 답함 (`attached`) · 또는 "공개 저장소라 읽기는 이미 프록시가 제공" (`public_served` — E1 §120 의 반환 `read_available`). 멈춤: 권한 · 정책 거부 · 사용자 확인
  거절 · 카드가 답 없이 닫힘 · 그 밖의 오류. 재시도 0. 도구가 알려 주는 clone 명령은 실행하지 않는다 (받기는 r5–r9 의 고정 줄만).

### 5-2. 자료 복원 (r4–r12 · 수동 판정)

- **성공 (모두):** r4–r12 반환 0 · `<R>/02_git.txt` 에 r5–r9 의 end 줄 다섯이 차례로 `rc=0` · 단계마다 `<무자격 git>` 의 JSON 줄 (뺀 이름에 `GIT_ASKPASS` · `GIT_CONFIG_*` ·
  `*TOKEN*` 등 · 둔 설정 = §8 의 일곱 · argv = §4 의 글자) · r7 의 `<git 사전 확인>` JSON 의 `ok` true (command 원천 = `http.proxyauthmethod=basic` 하나 · 그 밖은 local 허용 키뿐 ·
  금지 키 · TLS 검증 끔 0 · 유효 출처 = 고정 URL · `problems` []) · `<R>/02_blobs.json` · `<R>/02_data.json` 의 `ok` true (이름 = 정확히 `LFP_Data.xlsx` · `util_LFP.py` · 일반 파일 · bytes · sha256 = §1-1 ·
  폴더가 링크 아님).
- **실패 (그 밖 모두):** 원천의 커밋 · 경로가 없음 · 접근 거부 (403 · 407) · 시간 초과 (rc 124) · 바이트 불일치 · 자료 폴더가 이미 있음 → 멈춘다. 다른 원천 · 다른 커밋 · 옛 사본 ·
  다른 전송 (`curl` · raw URL · 전체 clone) 으로 대체하지 않는다. 남은 `<R>` 는 지우지 않는다.

### 5-3. 착수 (b · 수동 판정)

- b1–b10 반환 0 · `00_start.txt` 의 sha = §1-1 · `00_overall.json` 의 `T_a` = 승인 § 의 값 · `T_end` = `T_a` + 36,000 · `R` 1,800 · 세 `{path, sha256}` = 이 요청서 경로 · `<요청서
  sha>` · 결속 블록의 `sources_a` · `sources_a_frame` · `02_gate.json` 의 `ok` true · `02_gate.rc.txt` = `0\n` · `02_data_launch.json` 의 `ok` true · 커밋 관문 통과.

### 5-4. phase_a 공통 (c · 수동 판정 = 판정기 항목 + 도구 반환 확인 · 판정기 입력 밖)

판정기 (`<E>/00_judge.py` = §1-1 의 `7ba6551e…`) 가 `07_phase_a.judge.json` 을 배타 생성하고 (항목마다 ok · 관측값), 실행자가 같은 위치를 원파일에서 직접 읽어 수동 판정한다.
verdict 와 수동 판정이 다르거나 판정기가 기록을 쓰지 못하면 그 자리에서 멈춘다 — 판정기 출력을 고치거나 다시 돌리지 않는다. 파일 · 키가 없으면 그 항목은 거짓 ("미확인"). null 은
셋만 (`meta.first_error` · `leftover_1.sid_error` · `watch_1.begin.prev_sha256` — 키가 있고 null).

**수동 판정만의 항목 (E113_V2_N1):** c 의 마지막 감시 호출이 셸 도구의 반환 (배경 실행의 끝 알림 · 반환 값) 으로 끝났고 그 값이 0 임을 확인했다. 확인하지 못하면 판정기 verdict
와 무관하게 수동 판정은 실패다 — 판정기가 MATCH 면 불일치이므로 그 자리에서 멈추고, 판정기 원출력은 STOP 으로 고치거나 다시 돌리지 않는다.

- **전체 기한 · 인자 (항목 `overall.values` · `overall.phase_a_args` · `phase_a.frame`):** `00_overall.json` = kind `REIL_C4A_OVERALL` · `section` §NN · `T_a` 정수 (승인 § 의 값 —
  수동) · `T_end` = `T_a` + 36,000 · `R` 1,800 · `execution_request` · `sources_a` · `sources_a_frame` = 각각 정확히 `{path (절대), sha256 (소문자 16 진 64)}` · FRAME 목록 sha =
  `bf873b2d…` · schema · 경로 넷 · 항목 = 저장소 바이트 = 복사본 셋.
- **기산점 · 시작 기록 (`launch.epoch` · `outer.start_*` 여덟):** `07_phase_a.launch_epoch.txt` = `^[0-9]{10}\n$` · `T_a ≤ launch_epoch` · kind `REIL_E113_OUTER_START` (묘비 아님) ·
  step `phase_a` · name `07_phase_a` · `section` · argv (경로는 양쪽 `norm_path`) = `[/usr/bin/python3.11, -I, BMS/scripts/reil_c4a_launch.py, phase_a, --evidence, <E>,
  --approval-section, §NN, --execution-request, BMS/docs/REIL_C4A_EXEC_REQUEST_v2_20261208.md, --execution-request-sha256, <요청서 sha>, --sources, <SOURCES_A>, --sources-sha256,
  a2f7…, --frame-sources, <FRAME>, --frame-sources-sha256, bf87…]` · launcher sha = FRAME 항목 `69f996ae…` · `pid = sid = pgid` · `allow_s` 28,800 · `deadline_epoch` = `epoch` +
  28,800 · `0 ≤ epoch − launch_epoch ≤ 60` · `deadline_epoch ≤ T_end − R` · `T_end` · `R` · `overall_sha256` = `00_overall.json`.
- **끝 기록 · 반환 (`outer.rc` · `outer.end` · `outer.absent.*` 일곱 · `outer.empty.*` 둘 · `outer.stdout_summary`):** `outer_end.json` 의 `start_sha256` = 시작 기록의 sha · `rc` 0 ·
  `epoch ≤ launcher_exit_epoch ≤ end_snapshot_epoch` (순서만) · `outer_rc.txt` = `0\n` · `outer_error.json` · 외곽 임시 넷 · `kill.json` · `leftover_2.json` 없음 · `outer_stderr.txt` ·
  `wrapper_output.txt` 0 B · `outer_stdout.txt` 마지막 줄 = `{"step": "phase_a", "launched": true, "complete": true, "rc": 0, "timed_out": false, "errors": 0, "handoff_allowed": true}`.
- **감시 사슬 (`watch.calls` · `watch.chain` · `watch.published` · `watch.no_tmp`):** 호출 기록 `watch_1 … watch_n.begin.json` 이 이어져 있고 **1 ≤ n ≤ 5** · `begin_1` 의 시각 ≥
  `launch_epoch` · `begin_1.prev_sha256` null · 조각 기록 `slice_1 … slice_(n−1)` 은 `continue` · `begin_sha256` · `start_sha256` 이 맞고 다음 begin 의 `prev_sha256` = 그 조각의 sha ·
  `slice_n` 없음 · 감시 임시 파일 0 · `watch.json` = `published` · `k` = n · `begin_sha256` = `begin_n` 의 sha · `start_sha256` · `end_sha256` = `outer_end.json` 의 sha · `rc` 0 ·
  `deadline_epoch` = 시작 기록 · `end_snapshot_epoch ≤ observed_epoch ≤ deadline_epoch`.
- **잔류 (`leftover.1` · `leftover.not_frozen`):** `leftover_1.json` 의 살아 있는 것 0 · 읽기 오류 0 · `sid` 정수 > 1 = 시작 기록의 `sid` · `sid_error` 키가 있고 null ·
  `frozen_07_phase_a` 없음.
- **launcher_a meta (`meta.*` 열셋):** `step` `phase_a` · `name` `07_phase_a` · `request` = 이 요청서 경로 · `approval_section` §NN · `launcher.sha256` · `launcher.path` ·
  `stage.complete` true 이고 여섯 항 (`precheck_ok` · `child_ok` · `rc_0` · `timeout_false` · `postcheck_ok` · `check4_ok`) 모두 true · `precheck_ok` true · `postcheck.ok` true ·
  `postcheck.problems` [] · `errors` [] · `first_error` 키가 있고 null · `launched` · `child.started` true · `child.rc` 0 · `child.timed_out` false · `child.group.status` "empty" ·
  `child.deadline_hit` false · `child.errors` [] · `records` 의 `head_start` = `head_end` (40 hex).

### 5-5. phase_a 고유 (판정기 v3 의 열넷 · v4 §5-2)

| 항목 | 무엇 (판정기 v3 의 줄) |
|---|---|
| `phase_a.run_files` | `run/` 파일 집합 = `RUN_FILES_A` 열둘 (wave 0 이면 `SUPERVISOR_A.jsonl` 없음 허용) (489–493) |
| `phase_a.counts` | COUNTS 두 항등식 · 미계상 0 · `row_count_mismatch` 0 · END_RECORD `counts_for_validity` (494–503) |
| `phase_a.row_integrity` | ROW_INTEGRITY_A `ok` · 모든 run unit `integrity_ok` · 구조 오류 [] (504–509) |
| `phase_a.store_a` | END_RECORD `store_publish.ok` · sha = `STORE_A.json` 바이트 (510–514) |
| `phase_a.warnings` | 집계 키 ≤ 50 · `keys_overflow` · 잘린 키 표지 · "미집계 (stderr)" (515–522) |
| `phase_a.supervisor_lines` | SUPERVISOR_A 줄 수 = END_RECORD `waves` (523–525) |
| `phase_a.cleanup` | supervise 를 부른 모든 줄의 `owned_alive_after` 0 · `drain_ok` true (526–530) |
| `phase_a.approval_binding` | 요청서 sha · 결속 블록 하나 (키 · scope · 목록 둘 = `00_overall.json`) · 원장 §NN 의 승인 블록 하나 · launcher_a precheck 의 결속 문제 0 (531–558) |
| `phase_a.validity_separate` | END_RECORD `validity` {valid (bool) · reasons} · `experiment` 있음 (559–562) |
| `phase_a.post_checks` | 줄마다 사후 검사 P1–P6 기록 (564–571) |
| `phase_a.check4` | launcher meta 확인 ④ — 상한 1 GiB · 합 ≤ 상한 (572–575) |
| `phase_a.check5` | 판정기 자신의 최종 측정 (`<E>` · `run/` · 겹친 루트 한 번) ≤ 1 GiB (576–579) |
| `phase_a.section_unchanged` | HEADER · IDENTITY 의 `section_sha256` (모은 값이 모두 같음) = launcher precheck = 지금 다시 자른 §NN 원문 (580–586) |
| `phase_a.handoff` | END_RECORD 인계 목록 = 판정기의 재확인 · 유효성 false 면 [] · launcher `handoff_allowed` true (587–606) |

- **실행 유효성** = 판정기 `execution_validity` (57 항목의 AND) 와 수동 판정 · run-a `END_RECORD.validity.valid` (rc 0 ⟺ 유효). **실험 결과** = 판정기 `experimental_result`
  (`run_a_ok` · `experiment` — 범주별 수 · unit 별 완료 / 미완 · 전역 중지 이유 · unit 시간 판정 · UNFIT · `run_a_handoff` · `handoff_excluded` · `unit_p5`) — 판정하지 않고 적는다.
  **인계 목록** (판정기 `handoff` = 유효성 true 일 때만 · unit 마다 무결성 · phase_a 완료 · P4 · P5 `WITHIN_900`) 은 기록만 — C4-B 의 문을 열지 않는다. 두 판정은 독립이 아니다.

### 5-6. 사후 교차 확인 (g0 · h1 · 판정 밖 — 결과 § · 결과 검토의 입력)

- **h1 (`09_postrun.json` · `IMR-N1` · `IMR-N2` (c) · v2 보강 `EXR-N1`):** `run/STORE_A.json` 이 없어도 (게시 실패 · 무효 실행) 기록을 남긴다 (`store_a.present` false → ③ 거짓) ·
  시계 순서 `order_ok` (상한 ≥ 0 · 추정 ≥ −1 s — 같은 호스트 실시계가 S0 와 `start_utc` 사이에 뒤로 뛰지 않았음) 가 거짓이면 ④ 는 `basis` null (거짓). ① `run/END_RECORD.json` `validity.valid` 와 `reasons` (값 그대로) ② `section_sha256` — `run/HEADER.json` 의 `approval.section_sha256`
  과 `run/IDENTITY.json` 의 `section_sha256` 이 **둘 다 있고** (`IMR-N1` — 판정기 581–586 은 한 목록으로 모아 한쪽이 없어도 통과) launcher precheck 의 `approval.section_sha256` · 판정기의
  `now` · 지금 원장 (a 커밋 그대로) 에서 같은 규칙으로 자른 §NN 원문의 sha 와 모두 같음 ③ STORE_A — END_RECORD `store_publish.ok` · sha = 파일 바이트 · 인계 unit 마다 STORE_A
  `events` 의 마지막 완료 사건 = `phase_a_complete` (`IMR-N1` — 판정기 600 은 `phase_a_complete` 를 참으로 둔다) ④ **`t_a0 − S0`** — S0 = `07_phase_a.outer_start.json` 의 `epoch`. run-a 의 t_a0 는 monotonic 이라 직접 비교할 수 없어 둘을 적는다 (HEADER 1787 · 1798):
  (가) **상한** = `epoch(HEADER.start_utc) + 0.001 − S0` — `start_utc` 는 t_a0 뒤에 읽은 실시계 (ms 자름) 라 참값보다 크거나 같다 (같은 호스트의 실시계가 뒤로 뛰지 않는다는 가정만) ·
  (나) **추정** = `epoch(HEADER.start_utc) − HEADER.prepare_elapsed_s − S0` — 참값보다 **작거나 같은 쪽** 으로 기운다 (`start_utc` 는 1787 에서 먼저, `prepare_elapsed_s` 는 1798 에서
  나중에 잰다 — 그 사이 모델 digest 등의 계산 간격 · ms 자름 · 두 시계의 slew 만큼). 조건: 상한 ≤ 300 이면 `basis` = `upper_bound` (증명) · 아니면 추정 + 1 ≤ 300 이면 `basis` =
  `estimate` (1 s 여유가 그 간격 · 자름 · slew 를 덮는다는 **가정** — 증명 아님) · 둘 다 아니면 거짓. 참고로 `launch_epoch ≤ S0 ≤ meta.start_utc ≤ child.start_utc ≤ t_a0` 의 순서.
- **h1 이 거짓이면:** 판정기 · 수동 판정 · 실행 유효성의 기록을 바꾸지 않는다 (사후 확인이다). 결과 §에 거짓인 항목과 값을 적고 결과 검토에서 다룬다. ④ 가 거짓이면 "§8 의 산술 안에서
  끝났다" 를 주장하지 않는다 (그 산술은 `t_a0 − S0 ≤ 300` 을 전제로 launcher 사후 300 s 가 단계 안에 든다고 보인다 — v4 529).
- **g0 (`08_gate_post.*` · v4 · IMR-N2 가 요구하지 않음 · 구현 단계 post_d 의 선례):** 반환 0 = run 뒤에도 봉인 venv · `pytest_t` 의 RECORD 밖 0 · 0 · 대상 8 같음. 반환 ≠ 0 은
  이 실행의 판정을 바꾸지 않는다 — 결과 §에 적고, 다음 실행 (C4-B 포함) 전에 새 C4-ENV 판단이 필요하다는 사실을 적는다.

## 6. 실패 종결 · 잔류 (R1) · F3 · 끝 기록 실패 · c 동안의 금지

### 6-1. `wait` 의 반환 (c2 · 외곽 v3 = v2 의 규칙 · 조각 6,600 s · 호출 ≤ 5)

| 반환 | 상태 | 새로 쓰는 것 | 다음 |
|---|---|---|---|
| 0 | `published` (관측 시각 ≤ 기한) | `watch.json` | c3 (잔류 관측) → 판정 |
| 15 | `continue` (조각 6,600 s 끝 · 비종결 확인) | `07_phase_a.watch_<k>.slice.json` | 같은 c2 를 다시 (호출 k + 1 · 많아야 다섯째까지) — **재진입은 이것 뒤에만** |
| 10 · 17 | `deadline` · `late` (기한 뒤 첫 관측) | `watch.json` | c3 → (잔류) c4 · c5 · c6 → c7 (원출력 그대로) → 수동 판정 실패 → 커밋 관문 → 멈춤 → g |
| 11 · 18 | `malformed` (rc 형식) · `end_invalid` (끝 기록 없음 · 불일치) | `watch.json` | 같음 |
| 12 | `outer_error` (착수 전 실패 — `budget` (착수 창 초과) · `window` · `precheck` (FRAME · 복사본 · launcher sha) · 띄우기 · 게시 실패 · 시작 경로를 못 가짐) | `watch.json` | 같음 |
| 13 · 14 | `start_missing` (묘비 확정 — 그 뒤 wrapper 는 launcher 를 띄울 수 없다) · `start_unreadable` | (묘비) · `watch.json` | 같음 |
| 21 | `watch_error` (관측 중 예상 밖 예외) | `watch.json` | 같음 |
| 19 | 관측했으나 그 기록 (호출 · 조각 · 끝) 의 게시 실패 | (부분 임시 · stdout 에 관측 상태) | 같음 · 미완 |
| 16 | 이전 호출 불명 · 부분 기록 · 소유권 경합 | 없음 | 같음 (정상 재감시 없음) |
| 20 | 끝 기록이 이미 있음 (소비) | 없음 | 회복 · 재개 근거가 아니다 — 정상 절차에서는 나오지 않는다. 나오면 절차 이탈로 적고 실패 종결 |
| 2 | 인자 · 위치 · 기산점 없음 / 형식 | 없음 | 멈춤 |
| (돌아오지 않음 · 도구가 끊음 · 도구 반환 미확인) | 불명 | — | **수동 실패 종결 · 정상 다음 단계 금지** — c2 를 다시 띄우지 않는다 → c3 → (잔류면 c4 · c5 · c6) → c7 (원출력 그대로 · 정상 `watch.json` 이 이미 게시됐다면 MATCH 일 수 있고 그래도 이 중단을 해제하지 않는다) → 수동 판정 실패 → 커밋 관문 → g → 멈춤 · 결과 §에 중단 사실과 원도구 반환 / 오류 (있는 대로 · 없는 것을 만들지 않는다) |

- 감시는 run 에 개입하지 않는다 (신호 · launcher 파일 쓰기 없음). 감시가 없는 동안 (조각 사이) 에도 run 은 계속 돈다 — 조각 사이의 공백이 길면 정상 게시가 기한 뒤에 처음 관측되어
  `late` (17) 가 될 수 있다 (§10 의 6 · 보수적 실패). 다섯째 호출의 조각 끝은 어떤 공백에서도 기한 (S0 + 28,800 ≤ launch_epoch + 28,860) 뒤다 — 그래서 여섯째 호출은 없다.
- 끝 기록이 하나 생기면 두 번째 끝 상태는 없고, 그 뒤의 rc 0 · 잔류 0 은 그것을 바꾸지 못한다.
- **판정기 STOP 의 범위 (E113_V2_N1 · A1 — E1 v3 §6-1 그대로):** 표의 "수동 판정 실패" 는 판정기가 STOP 을 낸다는 보장이 아니다. 끝 상태가 `published` 밖으로 기록된 행 (10 · 17 ·
  11 · 18 · 12 · 13 · 14 · 21) 은 판정기도 STOP 이다. 반환 19 는 항상 수동 실패 종결이다. 16 · 20 · 도구 반환 미확인은 판정기가 MATCH 를 낼 수 있다 — 어느 경우든 수동 판정은 실패이고
  원출력은 그대로 둔다.
- **재호출 · 소비 · 기록:** 반환 15 를 확인하지 않았으면 c2 를 다시 부르지 않는다. 중단 사실과 관측 가능한 원도구 반환 · 오류를 결과 §에 그대로 연결하고, 없는 반환 · 시각을 만들어
  채우지 않는다.

### 6-2. 잔류 처리 (R1 · E1 v3 §6-2 그대로 · 표지만 phase_a)

- 감시가 끝나면 (정상 · 실패 모두) c3 을 한 번 한다 — 표지 = 시작 기록의 세션 id · cmdline 의 `pycache_prefix=SP/c4a/pycache/07_phase_a` (launcher_a 의 자식 · 탐침이 모두 가진다 —
  `_interp` 339–341) · cmdline 의 `<E>` 경로 (외곽 v3 524–525). 시작 기록이 없거나 묘비 · `sid` 가 1 이하 정수가 아니면 `sid_error` 를 적고 반환 1. 감시 종료는 실행 종료가 아니다 —
  자식의 정리 상태는 meta 의 `child.group.status` · `child.deadline_hit` · `child.errors` 가 근거이고, meta 가 없으면 미확인이다.
- 살아 있는 것 (Z 아님) · 읽기 오류 · `sid_error` 가 있으면: c4 — `leftover_1` 의 그룹마다 관측한 구성원 하나의 시작 시각 · 그룹이 그대로일 때만 SIGKILL 한 번 (pgid ≤ 1 · 자기 ·
  조상의 그룹 제외) → c5 → 그 단계는 STOP → 멈춤 → g.

### 6-3. F3 — 종료를 확인하지 못한 작성 주체의 파일 (c6)

- c5 에서도 살아 있는 것 · 읽기 오류가 남으면 c6 을 한 번 한다: 그 단계의 가변 파일 (launcher 기록 여섯 · 외곽 기록 · 기산점 · wrapper 출력 · 감시 기록 · 임시 · `<E>/run/**`) 을
  파일마다 한 번 읽은 그대로 `frozen_07_phase_a/` 에 사본 + 목록 `frozen_07_phase_a.json`. 목록을 게시하지 못하면 stdout 한 줄 · 반환 5 → 미완. 부분 사본은 지우거나 고치지 않고 다시
  하지 않는다.
- 그때 커밋하는 것은 고정 사본 · 목록 · 끝난 기록 (`leftover_1` · `kill` · `leftover_2` · `judge`) 이고, **가변 원본은 최종 봉인된 증거로 다루지 않는다** — 지우지 않고 그 자리에 두며
  커밋하지 않는다. 결과 §에 INCOMPLETE 와 사유를 적는다.

### 6-4. 끝 기록의 쓰기 실패 (g1)

- 작성기는 항목 · 단계의 오류를 사유로 모아 `06_end.json` 의 배타 생성을 **시도한다**. 기록 자체가 실패하면 stdout 한 줄 (`end_written` false · 단계 · 오류 · `final_exists`) · 반환 5 ·
  부분 임시 파일은 그대로 → **미완.** 그때 (반환 5 · 그 밖의 비영 · 파일 없음) g 의 커밋 관문 · g3 으로 가지 않고 멈춘다 — 도구 반환을 결과 §에 그대로 적고 1저자에게 묻는다 (push 는
  바깥 동작이다). 자동 재시도 · 부분 파일 삭제 / 수정 · 정상 승격은 없다.

### 6-5. c 동안 하지 않는 것 (c1 → launcher_a 반환 · 그 뒤 h1 까지의 원장)

- **커밋 0** — launcher_a 의 시작 · 끝 HEAD 가 같아야 단계가 complete 다 (`_record_problems` 412–413 · `postcheck` 1020). stop hook 이 미푸시 커밋 · 미추적 파일의 커밋 · push 를
  요구해도 하지 않는다 (E1 §121 의 밝힘 3 · C4-A 구현의 WIP 커밋과 다르다). 다른 흐름 (위키 · 브리핑 · 다른 문서) 의 작업도 이 저장소 작업 트리에서 커밋하지 않는다.
- **원장 바이트 0 변경 (a → h1)** — §1-4 끝. **소스 · 목록 · 초안 · 자료 · 입력 · venv 의 변경 0** — launcher_a 의 사후 대조 · run-a 의 끝 식별 재해시 · 판정기가 다시 본다.
- **SP 의 정리 0** — `SP/c4a` · `SP/c4e1` · `<R>` · `SP/reil_env18` 를 지우거나 옮기지 않는다.
- **이 세션은 감시 (c2) · 읽기만 한다** — c 동안 `<E>` (감시 기록 밖) · 저장소 작업 트리 · SP 에 쓰지 않는다. 작업 트리의 변경은 launcher_a 의 porcelain 기록 (시작 · 끝 · 판정 밖) 에
  남을 뿐이지만, 원장 · 소스 · 목록 · 입력의 변경은 단계를 깨뜨린다.
- **상태의 정본은 파일이다 (CLAUDE.md 의 컨텍스트 관리):** c 동안 대화 맥락이 압축되거나 끊긴 뒤 이어 받아도 새 상태 파일을 쓰지 않는다 — 다음 할 일은 이 요청서 (단계 · 명령) ·
  원장 §NN (T_a · 승인 · 읽기 경로 결과) · `<E>` 의 기록 (`00_overall.json` · 마지막 `07_phase_a.watch_<k>.begin.json` 의 k · 조각 기록) · 배경 실행의 반환 알림이 정한다. 반환을
  확인하지 못한 감시 호출은 §6-1 의 마지막 행이다.

## 7. 기록 · 커밋 관문 · 공개 검사

### 7-1. 증거 폴더와 커밋 단위 (정상 경로)

| 커밋 | 파일 (`<E>/` 안 · `<목록 x>`) | 수 |
|---|---|---:|
| a | 원장 §NN · `.gitattributes` (문서 커밋 · 관문 밖 — a1 · a2) | 2 |
| b | `00_outer.py` · `00_judge.py` · `00_end_writer.py` · `03_read_path.json` · `02_restore/02_git.txt` · `02_restore/02_blobs.json` · `02_restore/02_data.json` · `00_overall.json` · `00_start.txt` · `02_gate.json` · `02_gate.stdout.txt` · `02_gate.stderr.txt` · `02_gate.rc.txt` · `02_data_launch.json` | 14 |
| c | `07_phase_a.{precheck.json, meta.json, stdout.log, stderr.log, porcelain_start.txt, porcelain_end.txt}` · `07_phase_a.{launch_epoch.txt, wrapper_output.txt, outer_start.json, outer_end.json, outer_rc.txt, outer_stdout.txt, outer_stderr.txt}` · `07_phase_a.watch_1 … watch_n.begin.json` · `07_phase_a.watch_1 … watch_(n−1).slice.json` · `07_phase_a.watch.json` · `07_phase_a.leftover_1.json` · `07_phase_a.judge.json` · `run/` 의 열둘 (`COUNTS.json` · `END_RECORD.json` · `HEADER.json` · `IDENTITY.json` · `OPERATION.json` · `RESOURCES.json` · `ROWS_A.json` · `ROW_INTEGRITY_A.json` · `RULE_A.json` · `STORE_A.json` · `SUPERVISOR_A.jsonl` · `WARNINGS.json`) | 27 + 2n (n = 감시 호출 1–5 → 29–37 · wave 0 이면 26 + 2n) |
| g | `06_end.json` · `08_gate_post.json` · `08_gate_post.stdout.txt` · `08_gate_post.stderr.txt` · `08_gate_post.rc.txt` | 5 |
| r (예산 밖) | `08_g3_return_<i>.txt` (push 가 돈 시도마다) · `09_postrun.json` — 그 뒤 결과 § · 발송문의 문서 커밋 | i + 1 |

- 실패 · R1 · F3 · 부분 산출 (묘비 · 임시 · `outer_error` · `kill` · `leftover_2` · `frozen_*` 등) 이면 그때 있는 파일을 있는 그대로 (F3 은 §6-3 대로) `<목록 x>` 에 적어 커밋하고 수를
  결과 §에 적는다 — 정상 수에 억지로 맞추지 않는다. 증거는 `git add -f` 로 넣는다 (`.log` 는 무시 규칙에 걸린다). **커밋하지 않음:** `SP/c4e1/` (자료 · 작업 아님) · `SP/c4a/` (pycache ·
  mpl · tmp) · `<R>` (git 객체 · blobs — 원자료 바이트) · `SP/c4a_read_path.json` (사본은 `<E>/03_read_path.json`) · `SP/c4a_commit_*`.

### 7-2. 읽기 경로 기록 `03_read_path.json` (r3 · E1 d3 의 형식 그대로)

`{"kind": "REIL_E113_READ_PATH", "utc_before": …, "utc_after": …, "input": {"owner": "REIL-UConn", "repo": "Multi-Objective-Optimization-for-Lithium-Ion-Battery-Degradation-Diagnostics",
"access": "read"}, "status": "attached" | "public_served" | "refused" | "declined" | "error", "tool_result_summary": "<도구 반환의 상태 문장 — 비밀 검사 뒤 · 계정 정보 형태가 있으면 적지
않고 그 사실만>", "clone_command_executed": false}` — 끝 기록 작성기 v3 가 `status` 를 고른다 (169 행). `clone_command_executed` 는 "도구가 알려 준 clone 명령을 실행하지 않았다" 는
뜻이다 (받기는 r5–r9 의 고정 줄).

### 7-3. 커밋 관문 (b · c · g · r 의 증거 커밋마다 · E1 v3 §7-3 의 꼴)

```
x1  /usr/bin/python3.11 -I <E>/00_outer.py check <E> - - <목록 x>
x2  <비밀 검사> <목록 x>
x3  <확인> && git add -f <목록 x>
x4  set -C; <확인> && git diff --cached --name-only -z > SP/c4a_commit_<x>.cached && <확인> && git ls-files -s -z --full-name -- <목록 x> > SP/c4a_commit_<x>.index
x5  /usr/bin/python3.11 -I <E>/00_outer.py check <E> SP/c4a_commit_<x>.cached SP/c4a_commit_<x>.index <목록 x>
x6  <확인> && git commit …
```

- `<목록 x>` = 그 커밋에 넣을 파일의 절대 경로 (§7-1 · 실패 경로는 있는 그대로) · 다섯 줄에서 같은 목록 · 같은 순서. `<x>` = b · c · g · r. x1 · x2 · x5 는 셸 도구 timeout 600,000 ms.
- **x1 (규칙 · 외곽 v3 `check` 674–716):** 파일마다 한 번 읽은 버퍼에서 원자료 두 sha 와 같은 바이트 · `.xlsx` · `.py` (b 의 복사본 셋만 예외 — `FIXED_COPIES` 62 · 692 행 · 그 sha 는
  `00_start.txt` 가 묶는다) · 파일 하나 > 50 MiB · URL 계정 형태 · 커밋 합 > 100 MiB 를 본다. 반환 0 일 때만 x2.
- **x2 (비밀 · §8 의 `<비밀 검사>`):** 값은 출력하지 않는다 (무늬 이름 · 변수 이름 · 파일 · 개수만). hits 0 일 때만 x3.
- **x4 → x5 (실제 커밋 집합 = 검사한 목록 · 바이트):** git 이 쓴 staged 이름 집합이 목록과 같고, staged blob 이 x5 가 다시 한 번 읽은 버퍼의 git blob id 와 같고 (stage 0), 그 같은 버퍼가
  x1 의 규칙을 다시 통과해야 반환 0 이다. 반환 0 일 때만 x6.
- **어긋나면:** 그 파일들은 지우지 않고 · 커밋하지 않고 · staged 상태도 그대로 두고 멈춰 1저자에게 묻는다 (다음 커밋으로 가지 않는다).

### 7-4. 끝 기록 `06_end.json` (작성기 v3 · g1)

- 읽기 = 복사본 셋 · launcher_a 의 sha · `00_overall.json` · `00_start.txt` · `01_probe/` (없음 — 빈 표) · `03_read_path.json` · `07_phase_a` 의 기산점 · 외곽 기록 (시작 또는 묘비 · 끝 ·
  반환 · 오류 · 임시) · 감시 기록 · meta 요약 (launched · precheck_ok · check4 · handoff_allowed · request · approval_section 포함) · 판정 기록 (verdict · failed · execution_validity ·
  experimental_result · handoff) · 잔류 · kill · frozen · 디스크 · 시각 · 이름 확인 결과 (이름만). 모을 뿐 판정하지 않는다. push 전 기록이라 g3 의 반환을 담지 않는다 — 그래서 예산
  준수 판정에 쓰지 않는다 (§7-5).

### 7-5. g3 의 반환 기록 (예산 경계)

- g3 의 push 가 돌아온 직후 같은 셸 줄에서 반환과 `date -u +%s` 를 stdout 과 `<E>/08_g3_return_<i>.txt` (`set -C` 배타) 에 남긴다. 이 파일은 r 커밋에 넣는다.
- **준수 주장:** 어떤 시도 i 가 `push_rc=0` 이고 `return_epoch ≤ T_end` 일 때만 "T_a → g3 ≤ 36,000 s (10 h)" 를 적는다. 넘거나 · 모두 실패하거나 · 반환을 확인하지 못하면 **미완 · 준수
  주장 없음** (실제 시각을 그대로).

### 7-6. 커밋 크기 (x1 의 50 MiB · 100 MiB ↔ run-a 의 새 산출 ≤ 1 GiB)

- x1 의 파일 하나 ≤ 50 MiB · 커밋 합 ≤ 100 MiB (외곽 v3 `FILE_MAX` 65 · `COMMIT_MAX` 66) 는 run-a 의 새 산출 상한 1 GiB (`LIMITS_A` `disk_new` — 표본 중지 임계값 · 확인 ④ · ⑤) 보다
  작다 — **유효한 실행의 기록이 관문에 걸릴 수 있다.** 추정 (보증 아님): H 행 하나 ≈ 1.2–2.0 KB (C4-0b1 합성 표본 `evidence/reil_c4_0b1_20261013/05_dryrun/SYNTHETIC_SAMPLE.json` 평균
  1,458 B · 최대 1,979 B · C5 pilot 128 행 평균 1,233 B) + 경고 여섯 필드 → 9,856 행이면 `ROWS_A.json` · `STORE_A.json` 이 각각 약 15–25 MB · c 커밋 합 약 35–60 MB.
- x1 이 크기로 거부하면 그 커밋을 하지 않고 (파일은 그대로 · staged 0) 멈춰 1저자에게 묻는다 — 이 요청서 안에서 상한을 바꾸거나 파일을 나누거나 압축하지 않는다.

## 8. 절차 Git · 고정 명령 다섯

- **고정 명령 (글자 그대로 · 출력 · 반환의 뜻은 아래):**

  ```
  <확인>  /usr/bin/python3.11 -I -c 'import json, os, re, sys; n = sorted(k for k in os.environ if k.startswith("GIT_")); bad = [k for k in n if not re.fullmatch(r"GIT_(ASKPASS|CONFIG_COUNT|CONFIG_(KEY|VALUE)_[0-9]+|EDITOR|SSL_CAINFO|TERMINAL_PROMPT)", k)]; print(json.dumps({"git_env_names": n, "outside_allowlist": bad})); sys.exit(1 if bad else 0)'
  <비밀 검사>  /usr/bin/python3.11 -I -c 'import os, re, sys; F = sys.argv[1:]; P = {"gh_token": rb"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}", "gh_pat": rb"github_pat_[A-Za-z0-9_]{20,}", "openai_like": rb"\bsk-[A-Za-z0-9_-]{20,}", "anthropic_key": rb"sk-ant-[A-Za-z0-9_-]{10,}", "aws_akid": rb"\bAKIA[0-9A-Z]{16}\b", "private_key": rb"-----BEGIN [A-Z ]*PRIVATE KEY-----", "slack": rb"\bxox[abprs]-[A-Za-z0-9-]{10,}", "google_api": rb"\bAIza[0-9A-Za-z_-]{35}\b", "password_assign": rb"(?i)\b(?:password|passwd|pwd)\s*[:=]\s*[\x22\x27]?[^\s\x22\x27]{6,}", "bearer": rb"(?i)\bbearer\s+[A-Za-z0-9._-]{20,}", "url_account": rb"[A-Za-z][A-Za-z0-9+.-]*://[^\s/@:]+:[^\s/@]+@"}; E = {k: v.encode() for k, v in os.environ.items() if re.search(r"TOKEN|SECRET|PASSW|ACCESS_KEY|CREDENTIAL|COOKIE|API_?KEY", k, re.I) and len(v) >= 8}; B = {f: open(f, "rb").read() for f in F}; H = [(k, f, len(re.findall(p, b))) for f, b in B.items() for k, p in P.items()] + [("env:" + k, f, b.count(v)) for f, b in B.items() for k, v in E.items()]; H = [h for h in H if h[2]]; [print("hit", k, "·", f, "·", n) for k, f, n in H]; print("files", len(F), "patterns", len(P), "env_names", len(E), "hits", sum(n for _, _, n in H)); sys.exit(1 if H or not F else 0)'
  <무자격 git>  /usr/bin/python3.11 -I -c 'import json, os, re, sys; s = re.compile(r"TOKEN|SECRET|PASSW|ACCESS_KEY|CREDENTIAL|COOKIE|^GIT_CONFIG_", re.I); rm = sorted(k for k in os.environ if s.search(k) or k == "SSH_ASKPASS" or (k.startswith("GIT_") and k != "GIT_SSL_CAINFO")); e = {k: v for k, v in os.environ.items() if k not in rm}; S = {"GIT_ALLOW_PROTOCOL": "https", "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "http.proxyAuthMethod", "GIT_CONFIG_VALUE_0": "basic"}; e.update(S); sys.stderr.write(json.dumps({"env_removed_names": rm, "env_set": sorted("%s=%s" % kv for kv in S.items()), "argv": ["git", *sys.argv[1:]]}, ensure_ascii=False) + "\n"); sys.stderr.flush(); os.execvpe("git", ["git", *sys.argv[1:]], e)'
  <git 사전 확인>  /usr/bin/python3.11 -I -c 'import json, os, re, subprocess, sys; s = re.compile(r"TOKEN|SECRET|PASSW|ACCESS_KEY|CREDENTIAL|COOKIE|^GIT_CONFIG_", re.I); rm = sorted(k for k in os.environ if s.search(k) or k == "SSH_ASKPASS" or (k.startswith("GIT_") and k != "GIT_SSL_CAINFO")); e = {k: v for k, v in os.environ.items() if k not in rm}; S = {"GIT_ALLOW_PROTOCOL": "https", "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "http.proxyAuthMethod", "GIT_CONFIG_VALUE_0": "basic"}; e.update(S); d = sys.argv[1]; U = "https://github.com/REIL-UConn/Multi-Objective-Optimization-for-Lithium-Ion-Battery-Degradation-Diagnostics.git"; L = {"core.repositoryformatversion", "core.filemode", "core.bare", "core.logallrefupdates", "remote.origin.url", "remote.origin.fetch", "remote.origin.promisor", "remote.origin.partialclonefilter", "extensions.partialclone"}; deny = re.compile(r"^(url\..+\.(insteadof|pushinsteadof)|https?\.proxy|https?\..+\.proxy|core\.gitproxy|core\.sshcommand|credential\.helper|credential\..+\.helper)$"); sv = re.compile(r"^https?\.(.+\.)?sslverify$"); c = subprocess.run(["git", "-C", d, "config", "--list", "--show-scope", "--show-origin"], env=e, capture_output=True, text=True, timeout=60); g = subprocess.run(["git", "-C", d, "ls-remote", "--get-url", "origin"], env=e, capture_output=True, text=True, timeout=60); ent = [((p[0], p[1], p[2].partition("=")[0].strip().lower(), p[2].partition("=")[2]) if len(p) == 3 else ("?", ln, "", "")) for ln in c.stdout.splitlines() for p in [ln.split("\t", 2)]]; P = [] if c.returncode == 0 else ["config rc %s" % c.returncode]; P += [] if sorted((k, v) for a, _, k, v in ent if a == "command") == [("http.proxyauthmethod", "basic")] else ["command 원천이 고정 한 쌍과 다르다"]; P += ["허용 밖 원천 · 키 %s %s" % (a, k) for a, _, k, _ in ent if a != "command" and not (a == "local" and k in L)]; P += ["금지 키 %s %s" % (a, k) for a, _, k, _ in ent if deny.match(k)]; P += ["TLS 검증 끔 %s %s" % (a, k) for a, _, k, v in ent if sv.match(k) and v.strip().lower() in ("false", "no", "off", "0", "")]; P += [] if g.returncode == 0 and g.stdout.strip() == U else ["유효 출처 %r (rc %s) ≠ 고정 URL" % (g.stdout.strip(), g.returncode)]; print(json.dumps({"kind": "REIL_C4A_GIT_PRECHECK", "dir": d, "env_removed_names": rm, "env_set": sorted("%s=%s" % kv for kv in S.items()), "config": [[a, b, k] for a, b, k, _ in ent], "get_url": g.stdout.strip(), "problems": P, "ok": not P}, ensure_ascii=False)); sys.exit(0 if not P else 1)'
  <자료 검사>  /usr/bin/python3.11 -I -c 'import hashlib, json, os, stat, sys, time; d, out = sys.argv[1], sys.argv[2]; W = {"LFP_Data.xlsx": [10841377, "fd50e09542be7adb2270963d65a6e7b5ccae1473a512f68462c2dd419d620ee1"], "util_LFP.py": [33754, "3c19e45ef8a64ce67cda1f623551e758d4c0f67086bbae02b978428d78de1c76"]}; link = os.path.islink(d); names = sorted(os.listdir(d)); st = {n: os.lstat(os.path.join(d, n)) for n in names}; rows = {n: {"path": os.path.join(d, n), "regular": stat.S_ISREG(st[n].st_mode), "bytes": st[n].st_size, "sha256": hashlib.sha256(open(os.path.join(d, n), "rb").read()).hexdigest() if stat.S_ISREG(st[n].st_mode) else None} for n in names}; ok = not link and names == sorted(W) and all(rows[n]["regular"] and rows[n]["bytes"] == W[n][0] and rows[n]["sha256"] == W[n][1] for n in W); open(out, "x", encoding="utf-8").write(json.dumps({"kind": "REIL_C4A_DATA_CHECK", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "dir": d, "dir_is_link": link, "names": names, "files": rows, "expected": W, "ok": ok}, ensure_ascii=False, indent=1, sort_keys=True) + "\n"); print(json.dumps({"dir": d, "names": names, "ok": ok})); sys.exit(0 if ok else 1)'
  ```

- **`<확인>` (E1 v3 §8 의 글자 그대로):** git 환경 이름만 본다 · 목록 밖 이름이 하나라도 있으면 반환 1 → 멈춤. a 부터 g 의 끝 기록까지 절차 Git 은 add · commit (+ log) 과 커밋 관문의
  읽기 둘 (`diff --cached --name-only -z` · `ls-files -s -z --full-name`) 만 한다. 매번 같은 셸 명령 줄에서 `<확인>` 을 앞에 둔다 (`<확인> && git …` · g1 은 `chk=$(<확인>)`). 시점 기록:
  a 는 승인 §에, g 는 `06_end.json` 에 이름만.
- **`<비밀 검사>` (새 · 검토 대상):** 템플릿의 `SP/c4_0a/lint/secret_scan.py` 는 지금 SP 에 없다 (`c4_0a` 폴더 없음) — 그 무늬를 알 수 없어 이 줄로 고정한다. 무늬 열 (스크래치 반입
  도구 `SP/handoff_tools/scan.py` 의 비밀 무늬 열과 같은 식) + URL 계정 꼴 (`url_account` — `<scheme>://<이름>:<비밀>@` · v2 · `EXR-N2`) + 환경의 비밀 형태 이름 (`TOKEN|SECRET|PASSW|ACCESS_KEY|CREDENTIAL|COOKIE|API_?KEY` — `API_KEY` 는
  v2 · `EXR-N2`) 의 값 (8 자 이상) 이 파일 바이트에 나타나는지. a1 · 결과 § 의 문서 커밋은 x1 (외곽 `check` 의 URL 계정 검사) 을 거치지 않으므로 이 줄이 그 몫도 맡는다.
  출력 = 무늬 이름 또는 `env:<변수 이름>` · 파일 · 개수 · 합계 — **값은 출력하지 않는다.** 반환 1 = 하나라도 있음 또는 파일 없음 · 파일을 읽지 못하면 예외 (반환 1) — 모두 멈춤.
- **`<무자격 git>` (새 · r5–r9 에서만 · v2 고침 `EXR-IF1`):** E1-2 의 받기가 실제로 쓴 환경 = 세 겹이다 — ① E1 launcher (`scripts/reil_c4e1_launch.py`) `child_env` 389–395
  (`SECRET` 123 · `GIT_KEEP` 124 · `DROP` 125 — launcher_a `_child_env` 373–379 와 같은 규칙) 의 뺄 이름 ② 그 위에 fetch 단계 전체가 쓴 `fetch_env` 398–406 (FUTURE-01 · 846–847) —
  `GIT_CONFIG*` 를 모두 빼고 `GIT_CONFIG_NOSYSTEM=1` · `GIT_CONFIG_GLOBAL=/dev/null` 로 시스템 · 사용자 · XDG 설정 (그 안의 `include` · `includeIf` 포함) 을 끈 뒤 command line 고정 목록
  `FETCH_GIT_CONFIG` 116 (`http.proxyAuthMethod=basic` — E1 이 사용자 설정에서 한 번 읽은 값 · 2026-12-08 에 사용자 설정의 값이 같은 `basic` 임을 이름 · 값으로 다시 읽음) 만
  `GIT_CONFIG_COUNT` / `KEY_0` / `VALUE_0` 로 넣는다 ③ run 모듈 `fetch` 690 의 `GIT_ALLOW_PROTOCOL=https` · `GIT_TERMINAL_PROMPT=0`. **v1 은 ② 를 빠뜨린 채 "그대로" 라고 적었다**
  (agy `EXR-IF1` · 원장 §166 — 재현됨). 다른 것: MPL · TMP · BLAS 의 여섯 설정 (git 과 무관) 을 두지 않는다 · 뺀 이름 · 둔 설정 일곱 · argv 를 stderr 에 한 줄 남긴다 (`<R>/02_git.txt` ·
  비밀 값 없음) · 그 뒤 `os.execvpe` 로 git 이 같은 프로세스가 된다 (`timeout 240` 의 신호가 git 에 간다). 이 셸 줄이 git 에 자격증명을 주지 않는다 (`GIT_CONFIG_*` · `GIT_ASKPASS` · 토큰
  형태 이름을 빼고 사용자 · 시스템 설정을 끈다) — 프록시 쪽의 동작은 이 요청서가 보증하지 않는다.
- **`<git 사전 확인>` (새 · r7 의 받기 직전에만 · 원격 접속 0 · v2 `EXR-IF1`):** `<무자격 git>` 과 **글자까지 같은** env 조각 (뺄 이름 · 둔 설정 일곱 — 정적 검사가 두 줄의 조각을 대조)
  으로 `git -C <R>/git config --list --show-scope --show-origin` 과 `git -C <R>/git ls-remote --get-url origin` (rewrite 를 적용한 URL 만 내고 원격에 접속하지 않는다) 을 부른다. 통과 =
  command 원천이 고정 한 쌍 (`http.proxyauthmethod=basic`) 정확히 · 그 밖의 줄은 모두 local 원천의 허용 키 (E1 `FETCH_LOCAL_KEYS` 118–119 — `init` · `remote add` · 부분 받기의 키뿐 ·
  `include` · `includeIf` · `extraheader` 등은 허용 밖) · 금지 키 (E1 `GIT_CONFIG_DENY` 128–129 — URL 바꿈 · 프록시 · 자격 도우미) 0 · TLS 검증 끔 (E1 `GIT_SSLVERIFY` 130) 0 ·
  형식이 다른 줄 0 · 유효 출처 = 고정 URL (§4 r6 의 글자). = E1 `fetch_source_precheck` 462–475 의 규칙 (원천 · 금지 키 · `--get-url`) 에 local 허용 키 (E1 `fetch_source_postcheck` 478–504 의
  `config_source_problems(…, local_keys)`) 를 더한 것 — E1 은 `init` 전에, 이 요청서는 `remote add` 뒤에 본다. 출력 = stdout JSON 한 줄 (뺀 이름 · 둔 설정 · 원천 · 출처 파일 · 키 이름 ·
  유효 출처 · 문제 — 설정 값은 적지 않는다) · 반환 0 / 1 (git 을 못 부르면 예외 → 1). **두지 않는 것:** E1 의 사후 확인 (`.git/shallow` = 고정 커밋 · alternates 없음 — 478–504) —
  고정 커밋 경로의 `show` (r8 · r9) 와 r10 · r12 · b10 의 바이트 sha256 · 크기 대조가 그 몫을 맡는다 (agy `EXR-IF1` 의 최소 정정 3).
- **`<자료 검사>` (새):** 폴더 하나의 이름 집합 = 정확히 `LFP_Data.xlsx` · `util_LFP.py` · 둘 다 일반 파일 (lstat) · bytes · sha256 = §1-1 · 폴더가 링크 아님 → 기록 (`x` 배타 · sha ·
  bytes · 이름만 — 자료 바이트는 쓰지 않는다) 과 stdout 한 줄 · 반환 0 / 1. 자료를 해석하지 않는다 (sha 를 위한 바이트 읽기뿐 — 자료 개봉 아님).
- 작성 저장소의 fetch · push 는 g 의 끝 기록 뒤에만 한다 (g3). 기록에는 **"작성 저장소 동기화 fetch"** (이 저장소 `origin` 의 이 브랜치) 로 적어 r7 의 받기 (REIL 저장소의 자료) 와 나눈다.
- **g3 의 재시도 (유일한 재시도 · E1 v3 §8 그대로):** push 가 원격 · 네트워크 오류 (예: `Internal Server Error` · 연결 끊김) 로 실패하면 i 를 늘려 같은 g3 줄을 다시 — 시도 사이 2 · 4 ·
  8 · 16 s · 최대 다섯 시도. `merge-base` 실패 (origin 이 앞섬) · 거부 (non-fast-forward · 정책) 는 재시도하지 않고 멈춰 묻는다.

## 9. 예산 · 시간 (U2 = v4 §8)

| 구간 | 상한 | 근거 |
|---|---|---|
| r0–r3 읽기 경로 | 시계 밖 (a0 앞) · 사람의 카드 승인 | E1 §116–§117 · §120 |
| a0 → S0 (a · r4–r12 · b · 커밋 관문 두 번) | **착수 창 ≤ 5,400 s** — 외곽 `start` 가 `S0 + 28,800 > T_end − R` 이면 launcher_a 를 띄우지 않는다 (v3 322–323 · `outer_error` `budget`) · git 단계마다 ≤ 240 s · 기대 약 5–20 분 (E1-2 받기 4.6 s · RES-IF1 1.2–14.6 s) | v4 §8 504 · 외곽 v3 59 · 60 · 44 |
| c 단계 | 단계 기한 D_stage = S0 + 28,800 (외곽 `ALLOW_S` 44 · 유일한 바깥 강제) · 안쪽: S0 → t_a0 ≤ 300 (조건 · h1) · 준비 900 (D_prep = t_a0 + 900) · 측정 25,800 (D_meas = t_run0 + 25,800) · 정리 600 (D_clean) · 기록 900 (D_rec = D_clean + 900) · launcher 사후 300 · 자식 대기 t_L0 + 28,500 · grace 20 · 정리 공통 기한 20 · kill 10 · 그룹 관측 5 | v4 §8 505–513 · run-a 57–64 · launcher_a 130 · 136–141 |
| 감시 호출 | 조각 6,600 s (셸 도구 배경 실행 상한 7,200,000 ms 안) · 많아야 다섯 호출 · 6,600 × 5 = 33,000 ≥ 28,800 + 60 | 외곽 v3 `SLICE_S_A` 47 · 판정기 v3 `MAX_CALLS` 51 |
| R | 1,800 s (D_stage → T_end): c3–c7 · 수동 판정 · 커밋 c · g0 · g1 · 커밋 g · g3 의 push 반환 | v4 §8 514 · 외곽 v3 `RESERVE_S` 60 |
| 전체 | T_a (a0) → g3 의 push 가 실제로 돌아온 시각 ≤ 36,000 s (10 h) · 예산 변경 0 | `00_overall.json` · `TOTAL_S_A` 59 |

- **산술:** 5,400 + 28,800 + 1,800 = 36,000 · 300 + 900 + 25,800 + 600 + 900 + 300 = 28,800 · 28,800 − 300 = 28,500 · t_a0 − S0 ≤ 300 이면 D_rec ≤ S0 + 300 + 900 + 25,800 + 600 + 900 =
  S0 + 28,500 = D_stage − 300 (v4 526–532). 이 합들은 각 동기 호출의 실제 반환 상한을 증명하지 않는다.
- **착수 창의 뜻:** a2 의 커밋 뒤 r4–r12 · b · 커밋 관문 (b) 을 마치고 c1 이 외곽을 띄워 외곽이 시각을 잰 때 (S0) 가 T_a + 5,400 안이어야 한다. 넘으면 외곽 오류 · launcher 없음 → 그 단계
  미완 → g (E1 §116 이 실제로 겪은 경우). 이 요청서가 아는 사람의 대기 (r1 의 카드) 는 a0 앞으로 옮겼다. 실행 세션의 권한 설정이 셸 · 편집 도구에도 승인 카드를 띄우면 그 대기는 창 안에
  들어온다 — 이 요청서는 그것을 막지 못한다 (실행 전에 1저자가 그 세션의 권한 상태를 확인한다 · §12 Q10).
- 단계가 기한보다 일찍 끝나면 (예: 측정이 다 쓰이기 전에 모든 unit 완료 · 전역 중지) R 밖의 여유가 생긴다. 단계 기한은 관측 상한이지 launcher 가 그 안에 돌아온다는 보장이 아니다. R 은
  정책 값이지 정리 · I/O · 네트워크 · 반환의 물리 상한 증명이 아니다. 통제 밖 I/O 등으로 T_end 를 넘으면 실제 시각과 미완 사유를 남기고 준수를 주장하지 않는다 (§7-5). h1 · 결과 § ·
  발송문은 예산 밖의 기록 · 문서다.

## 10. 밝힐 것 (공개 한계)

1. **F2 — 장시간 관리 (8 h):** 단계를 셸 도구의 호출에서 떼어 놓는 방식은 E1 의 것 (E1 p 탐침 두 번 성공 · E1-3 의 떨어진 launcher 683.7 s) 이고, 8 h 동안의 세션 · 컨테이너 · 셸 도구
   관리자의 수명은 미확인이다. 12-07 · 12-08 에 기계가 두 번 다시 켜졌다 (§150 · §155). run 도중 세션 · 컨테이너 · 기계가 끝나면 run 과 기록을 잃는다 → 멈춤 · 재시도 없음. 짧은 탐침
   (E1 p · 150 s) 은 다시 돌리지 않는다 — 떨어짐 자체는 E1 에서 두 번 확인됐고, 탐침은 8 h 를 보증하지 못한다.
2. **SP 의 휘발성:** SP 는 세 프로그램의 상수다 (§1-5). `SP/c4e1/data` · 옛 venv 가 이미 한 번 사라졌다 (§163 — 원인 미확정). 실행 전에 SP 가 지워지면 RES-IF1 (b9) 이 멈추고, 실행 뒤
   지워지면 원자료 · 작업 폴더 (커밋하지 않는 것) 만 잃는다. g0 의 반환 ≠ 0 은 다음 실행 전 새 C4-ENV 판단이 필요하다는 뜻이다 (이 실행의 판정은 그대로).
3. **자료 복원 = 새 네트워크 접근 (U3):** 원천 · 커밋 · 경로 · 받는 git 단계 (`init` · `remote add origin` · `fetch --depth 1 --filter=blob:none` · `show <커밋>:<경로>`) · 환경 규칙
   (E1 launcher `child_env` + `fetch_env` + run 모듈 `fetch` 의 두 설정 — §8) · 받기 직전의 설정 원천 · 유효 출처 확인 (E1 `fetch_source_precheck` 의 규칙) · 단계 시간 상한 · sha / bytes
   대조는 E1-2 (`reil_c4e_run.py` 57–62 · 665–716 · `reil_c4e1_launch.py` 116 · 398–406 · 462–475 · 846–847 · §121 MATCH) 와 같다. v1 은 `fetch_env` 와 사전 확인을 빠뜨린 채 "같다" 고
   적었다 (agy `EXR-IF1` — v2 에서 고침). **새것 (검토 대상):** launcher · run 모듈 밖의 셸 줄과 `<무자격 git>` · `<git 사전 확인>` · E1 의 사후 확인 대신 바이트 대조 · git 폴더를
   자료 폴더 밖 (`<R>/git` — E1-2 는 `dest/git`) 에 · 받은 바이트를 대조한 뒤에만 자료 폴더에 복사 (E1-2 는 바로 `dest/<이름>`) · 읽기 경로를 a0 앞에 · 기록 꼴 (`02_git.txt` ·
   `02_blobs.json` · `02_data.json` — E1-2 는 launcher 의 meta · stdout). 원천 저장소가 그 커밋을 지웠거나 접근이 막히면 멈춘다 (대체 원천 없음). 받은 git 객체 (원자료 포함) 는 `<R>` 에
   남고 커밋하지 않는다.
4. **외부 코드 실행:** run-a 의 준비는 받은 `util_LFP.py` (고정 sha) 를 venv 자식 안에서 import · 실행한다 (`c5.load_util` — sha · AST 최상위 검사 뒤). sha 대조가 바이트를 묶지만, 그
   코드의 행동을 이 저장소가 검증한 것은 아니다. util 이 `matplotlib.pyplot` 을 import 하므로 그때 `SP/c4a/mpl` (launcher_a 의 `MPLCONFIGDIR`) 에 폰트 캐시가 생기고 matplotlib 이
   `fc-list` 를 하위 프로세스로 부를 수 있다 (§153 의 관찰 · E1-3 과 같음 · 봉인 venv 밖 · 확인 ④ 의 루트 밖).
5. **잔류 식별 · 외곽의 기다림 · 시계 · 파일 시스템:** E1 v3 §10 의 2 · 3 · 10 그대로 — 표지 밖의 프로세스는 보지 않는다 · wrapper 는 launcher 를 기다리기만 한다 · 시작 창 · 기한 · 관측
   시각은 같은 호스트의 실시간 시계 · 시작 경로의 경합 해소는 `link` · `O_EXCL` 의 공개 의미에 기댄다.
6. **보수적 실패 · 관측 시각:** poll 5 s · 조각 사이의 공백 때문에 기한 직전의 게시가 기한 뒤에 처음 관측되면 `late` 다 (§6-1). 감시의 도구 반환을 확인하지 못하면 run 이 정상이어도 그
   단계는 실패 종결된다 — 거짓 수용 대신 거짓 실패를 택한다. `observed_epoch` 는 감시가 자기 기록을 쓰기 전에 찍은 값이다 (E1 v3 §10 의 11 · 12).
7. **두 판정의 관계:** 실행 유효성과 실험 결과는 따로 적지만 독립이 아니다 (§5-5).
8. **승인 블록:** 원장에 블록을 쓴 사람이 1저자인지는 코드가 인증하지 못한다 (v4 §9 의 8) — 원장은 1저자 원문을 인용해 덧붙이는 기록이고, 그 관행과 재검토가 근거다.
9. **U4 · U5 (가) 의 한계:** 경고 기록기의 전체 메모리 바이트 상한은 주장하지 않는다 · 자식 stderr (`07_phase_a.stderr.log`) 의 쓰기 상한은 없다 — 초과는 확인 ①–⑤ 로 판정될 뿐 쓰기를
   막지 않는다. 그 파일이 50 MiB 를 넘으면 §7-6 이다.
10. **결과 보고서 §7 의 넘긴 것 (`IMR-N3` · 고치지 않음):** h — 키 20 개가 찬 뒤 모르는 옵션 경고의 원문은 중지 traceback 에 없다 · 짝 없는 대리 문자는 `surrogatepass` 로 잰다 · numpy 형
    `n_eval` · `np.float32` wall 은 형식 오류 · 경고 `str()` 이 예외면 그 경고에서 중지 · 20 개 넘는 경고는 처음 본 20 개 정렬. run — D_rec 를 넘으면 STORE_A 를 게시하지 않는다 · 유효성이
    요청서보다 엄격한 곳 (계획 unit 이 store 에 없음 · 시작과 끝 사이 입력 변화 · D_prep 초과) · 출력 JSON 에 `NaN` 토큰이 들어갈 수 있다 · STORE_A 배타 게시는 hard link (`os.link`
    없으면 실패 쪽) · RSS 상한 중지는 확인 ① 로 치지 않는다 · 준비 단계의 코드 결함도 rc 3 (문구로만 구별) · `sources_a` sha 는 잰 값 · FRAME 경로를 결속 블록에서 읽는다 · SOURCES_A
    에 `reil_c6_profile.py` 가 없다 (`EXTRA_EXECUTED`) · partial 행의 경고는 집계 밖 · 배열 폴더의 여분 파일은 보지 않는다 · 출력 폴더를 뒤쪽 거부 확인 전에 만든다 · 규칙 tick 도중의
    예외는 상태를 일부만 바꾼다 (P5 를 UNDETERMINED 쪽으로). launcher · 초안 — T15 의 phase_a 판정은 빈 fixture 만 (모두 참 경로는 시험 없음) · `SECTION` 의 `$` 는 끝 줄바꿈을 받는다
    (뒤에서 거부) · 확인 ④ · ⑤ 는 증거 폴더 전체를 센다 (b 의 파일 포함 · 보수적) · launcher 의 다른 JSON 읽기 넷은 RecursionError 를 예외로 기록한다 (거부는 같음) · run-a 는 첫
    문제에서 멈추고 launcher 는 모두 모은다. 절차 — A7 · 폰트 캐시 단계 · b2 판정 도구 1 차 결함 · 사후 RES-IF1 · 하위 에이전트 구현 · WIP 커밋 (구현 단계의 것 · 이 실행과 무관).
11. **`IMR-N1` (판정기 v3 의 방어 심화 — 고치지 않음):** `phase_a.section_unchanged` 는 HEADER · IDENTITY 의 값을 한 목록으로 모아 한쪽 키가 없어도 통과 · `validity_separate` 는 형만 ·
    `handoff` 는 `phase_a_complete` 를 참으로 둔다 · T15 에 phase_a 양성 fixture 없음. run-a + launcher_a 의 사슬이 fail-closed 라 무효 실행이 통과하지 않지만, 셋은 h1 이 사후에 따로 본다.
12. **§ 절단의 덧붙임 민감성:** 판정기 v3 681 의 docstring ("뒤에 새 § 를 붙여도 §N 원문은 같다") 은 원장의 덧붙임 관행 (`\n## §…` — 앞에 빈 줄) 에서는 거짓이다 — 마지막 § 의 원문
    끝에 빈 줄이 더해진다. 그래서 a → h1 동안 원장을 바꾸지 않고, 실행 뒤의 재절단은 a 커밋의 원장 바이트에서 한다 (§1-4). 코드는 고치지 않는다 (판정기 개정 때 함께).
13. **커밋 크기:** §7-6 — 관문의 상한이 run 산출 상한보다 작다.
14. **비밀 검사 도구의 교체:** §8 — 템플릿의 도구가 사라져 무늬가 같은지 알 수 없다. 새 줄은 무늬 열 (v2 에서 URL 계정 꼴 추가) 과 환경의 비밀 값 대조 (v2 에서 `API_KEY` 이름 추가) 를
    한다 (값 출력 0). 환경 값 대조는 이름이 비밀 꼴인
    변수의 값 (8 자 이상) 을 모두 보므로 값이 경로인 변수 (예: 이름에 `TOKEN_FILE`) 도 들어간다 — 그 경로가 기록에 나타나면 거짓 양성으로 멈춘다 (보수적 · 이 요청서를 쓸 때 E1 증거 ·
    C4-A 구현 증거 · 초안 셋 · launcher_a · run-a · RES-IF1 도구 309 파일에서 hits 0).
15. **증거 폴더 이름표:** `reil_c4a_20261208` 은 요청서 v1 의 날짜이고 실행 날짜가 아니다 (§1-3 · E1 §120).
16. **HEAD 고정 8 h:** c 동안 이 작업 트리에서 커밋할 수 없다 (§6-5) — stop hook · 다른 흐름의 커밋 요구를 받아들이면 단계 판정이 false 가 된다.
17. **`t_a0 − S0` 의 사후 확인:** run-a 는 t_a0 를 monotonic 으로만 남기므로 h1 은 상한 (`start_utc + 0.001 − S0` — 참값 이상) 과 추정 (`start_utc − prepare_elapsed_s − S0` — 참값
    이하로 기울고 1 s 여유는 가정) 을 함께 적고 어느 쪽으로 성립했는지 (`basis`) 를 남긴다 (§5-6). 준비가 300 s 넘게 걸리면 상한으로는 보일 수 없고 추정만 남는다. launcher_a 는 이
    조건을 확인 · 기록하지 않는다 (결과 보고서 §7) — 깨지고 run 이 시간 창을 끝까지 쓰면 자식 대기 기한 또는 외곽 감시 기한이 먼저 끊고 유효성 false 다 (v4 531).
18. **커밋 관문의 범위 · 시작 창의 뜻:** E1 v3 §10 의 13 · 14 그대로 — x5 는 git 이 쓴 출력 파일을 읽을 뿐 git 의 다른 상태 (훅 · 설정) 를 보증하지 않는다 · 시작 창 검사는 wrapper 가
    시각을 잰 시점의 비교다.

## 11. 하지 않는 것

C4-B (인계 목록이 있어도 문을 여는 것은 별도 승인) · COMSOL (보류 그대로) · launcher_a · run-a · 외곽 · 판정기 · 끝 기록 작성기 · RES-IF1 도구 · 목록 · 봉인 · 시험 · 다섯 E 모듈의 변경 ·
설치 · 환경 재구축 · 재봉인 · 실패 뒤 재시도 (g3 의 push 만 §8) · 이름을 바꾼 재착수 · 다른 자료 원천 · 옛 자료의 재사용 · 원자료 (`SP/c4e1/data` · `<R>`) 의 커밋 · SP 폴더의 정리 ·
결과의 외부 발송 · c 동안의 커밋.

## 12. 검토 질문 (요청 ID `REIL-C4A-EXEC-v1` — v1 에 보낸 질문 그대로 · 답 = agy 회신 · 원장 §166 · 처분 = §13)

Q1. §1-3 의 결속 블록 값이 run-a (`prepare_a` 1714–1725) 와 launcher_a (`precheck` 952–961) 가 실제로 소비할 값과 **형까지** 같습니까? 특히 자료 둘의 고정값 · `E3A_` 여덟 (폴더의 정확한
    항목) · `times_s` 안의 `child_wait` · float / int · 경로 문자열의 정규형.
Q2. 증거 폴더를 `reil_c4a_20261208` (요청서 v1 의 날짜 이름표 · 실행 날짜 아님) 로 고정하는 것이 맞습니까? 다른 이름이 낫다면 무엇입니까?
Q3. 자료 복원 (r4–r12) 이 E1-2 와 같은 원천 · 커밋 · 경로 · 환경 규칙 · 단계를 지키고, 새 부분 (§10 의 3) 이 안전합니까? `<무자격 git>` 이 자격증명을 넘기지 않습니까? 네트워크가 r1
    (세션 도구) · r5–r9 밖에서 쓰이지 않습니까?
Q4. 읽기 경로 (r0–r3) 를 a0 앞 (승인 § 커밋 전 · 1저자의 채팅 승인 뒤) 에 두는 것 (E1 재개 R1 · §120 의 선례) 이 "네트워크는 승인 뒤에만" 과 맞습니까?
Q5. wrapper 셸 줄 (b2–b4 · b6 · c1) 이 외곽 v3 의 계약 (14–15 · 85–86 · 194–208 · 273–354) 과 정정 기록 §2 에 맞습니까? `00_overall.json` 의 세 `{path, sha256}` 이 결속 블록 · 승인 블록과
    같은 값입니까?
Q6. b9 · b10 (실행 직전 RES-IF1 · 자료 연속성) 과 그 위치 (b 커밋 전 · c1 직전) 가 `IMR-N2` (b) 를 닫습니까?
Q7. h1 의 사후 교차 확인 (§5-6) 이 `IMR-N1` · `IMR-N2` (c) 를 닫습니까? `t_a0` 추정식 · 1 s 여유 · "거짓이면 판정은 그대로 · 결과 §에 적음" 의 처분이 맞습니까?
Q8. §1-4 의 "a → h1 원장 불변 · 실행 뒤 재절단은 a 커밋의 바이트" 와 §10 의 12 (판정기 docstring 과 덧붙임 관행의 어긋남) 가 맞습니까? 차단입니까?
Q9. 커밋 관문 (§7-3) 과 `<비밀 검사>` (템플릿 도구의 대체) 가 충분합니까? §7-6 의 크기 위험 처분 (걸리면 멈춤 · 묻기) 이 맞습니까?
Q10. 예산 (§9 — U2 = v4 §8) · 착수 창 안의 순서 (a2 → r4–r12 → b → c1) · 감시 다섯 호출 · R 1,800 s 가 맞습니까? 실행 세션의 권한 설정이 셸 · 편집 도구에 승인 카드를 띄우면 착수 창을
    잃을 수 있다는 점 (§9) 은 실행 전 확인으로 충분합니까?
Q11. §10 의 밝힐 것 가운데 실행 전에 고쳐야 할 것 (차단) 이 있습니까?
Q12. **남는 지적이 작은 것뿐이라면, 차단 대신 조건부 수용 (`ACCEPT_IF` — 고칠 것 · 확인 방법) 으로 답해 주실 수 있습니까?** 그 조건은 실행 전에 이 요청서의 v2 (문서 정정) 로 반영하겠습니다.

## 13. v1 → v2 (검토 `REIL-C4A-EXEC-v1` 의 처분 · 원장 §165 · §166)

| 지적 | v1 | v2 | 확인 (정적 · 합성 · 실행 0) |
|---|---|---|---|
| **`EXR-IF1`** (조건 · P2 · 재현됨) | `<무자격 git>` = E1 `child_env` 의 뺄 이름 + 두 설정 · "E1-2 의 환경 규칙 그대로" (틀림 — E1-2 는 그 위에 `fetch_env` 와 받기 전 확인을 썼다) | E1 `fetch_env` (FUTURE-01 — `GIT_CONFIG_NOSYSTEM=1` · `GIT_CONFIG_GLOBAL=/dev/null` · command line `http.proxyAuthMethod=basic`) 를 더함 · 새 `<git 사전 확인>` (r7 의 받기 직전 · 원격 접속 0 · 원천 · 금지 키 · TLS · 유효 출처) · §8 · §10 의 3 · §5-2 의 문장 · E1 의 사후 확인 대신 바이트 대조를 밝힘 | env 조각 일치 · 둔 설정 일곱의 값 · 사용자 · XDG 설정 격리 · 어긋남 여섯을 잡음 · 저장소 없음 · 비밀 값 0 (§1-7) |
| `EXR-N1` (P3) | h1 이 `STORE_A.json` 이 없으면 예외로 끝남 · 시계 역행의 하한 없음 | 없으면 `store_a.present` false 로 기록 · `order_ok` (상한 ≥ 0 · 추정 ≥ −1 s) 가 거짓이면 ④ 거짓 | 합성 시험 둘 |
| `EXR-N2` (P3) | `<비밀 검사>` 에 URL 계정 꼴 · `API_KEY` 이름 없음 · g3 줄의 반환 = 마지막 `printf` | `url_account` 무늬 · `API_?KEY` · g3 줄 끝 `test "$r" -eq 0` (판단은 여전히 `push_rc=` · 반환 기록 파일) | 합성 시험 셋 · 넓은 집합 335 파일 hits 0 |
| `EXR-N2` 의 끊어진 링크 | `test ! -e` | **그대로** — 하류 (`mkdir` 의 EEXIST · `set -C` 배타 쓰기 · launcher_a 의 lstat) 에서 막힌다 (agy 의 판단과 같음) | — |
| `EXR-N3` (P3) | 요청서 파일명 v1 (여섯 곳) · 권한 카드는 §9 의 글뿐 | 여섯 곳 v2 (§1-4 승인 블록 · §1-5 · b1 · b6 · b7 · §5-4) · §1-5 사람에 "r0 전 1저자의 권한 상태 확인 · 못 하면 r0 하지 않음" | b6 합성 → 요청서 경로 = v2 · 남은 v1 파일명 0 (이력 언급 밖) |
| 그대로 | 결속 블록 (바이트 같음) · 단계 · 예산 (U2 = v4 §8) · 멈춤 조건 · 기록 · 커밋 관문 · 증거 폴더 이름표 · 승인 블록의 꼴 (경로만 v2) | — | `binding.py check` OK · 변이 12 / 12 (v2 바이트에서 다시) |

- **이 판의 실행 여부:** 원장 §165 규칙 1 의 셋째 — 조건이 명령 줄 (`<무자격 git>` · 새 고정 명령 · r7) 을 바꿨으므로, 1저자가 이 표와 `REVIEW_DIFF_v1_v2.txt` 를 보고 재검토 없이 실행할지
  정한다 (원장 §166 · 결정 대기). 실행하면 승인 블록은 이 v2 의 바이트를 가리킨다.
- v1 의 검토 질문 (§12) 은 그대로 두었다 — 답은 agy 회신 (`reviews/review_reil_c4a_exec_v1_20261208/agy/`) 과 원장 §166 이다.
