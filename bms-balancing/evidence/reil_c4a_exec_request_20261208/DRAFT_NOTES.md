# DRAFT_NOTES — C4-A 실행 요청서 v1 초안 (`REIL-C4A-EXEC-v1`) · 2026-12-08

작업 폴더 `SP/c4a_exec/` (`SP` = `/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad`).

- 초안: `SP/c4a_exec/REIL_C4A_EXEC_REQUEST_v1_draft.md` (저장소에 넣을 이름 = `bms-balancing/docs/REIL_C4A_EXEC_REQUEST_v1_20261208.md` — 결속 블록 · 승인 블록 · b1 · b6 · b7 이 그 경로를 쓴다).
- 검사 도구: `SP/c4a_exec/tools/` — `consts.py` (AST 상수 추출) · `binding.py` (결속 값 계산 · 두 프로그램의 소비값 재구성 · 대조) · `mutate_binding.py` (그 대조의 변이 시험) ·
  `check_request.py` (물리 줄 · AST · `bash -n` · 고정 명령의 합성 시험 · 파일 집합 · 상수 · 인용 · § 절단). 산출: `consts.json` · `binding_block.json` · `binding_block_compact.txt` ·
  `check_run.txt` · `check_results.json` · `fixture/` (합성 시험 파일).
- **한 일과 하지 않은 일:** 저장소 코드 (outer · judge · end writer · launcher · run-a · RES-IF1 도구 · 시험 · venv python) 는 한 번도 import · 실행하지 않았다. 네트워크 · `add_repo` ·
  git 쓰기 0. 실자료 파일은 없고 (지금 `SP/c4e1` 없음) 열지 않았다. 쓰기는 `SP/c4a_exec/` 아래뿐. 실행한 것: 시스템 `/usr/bin/python3.11 -I` 의 내 stdlib 도구 · 내가 쓴 고정 명령
  (요청서 §8) 의 합성 사본 실행 (스크래치 파일에만) · `bash -n` (구문만 · 실행 0) · b6 의 `printf` 를 스크래치 폴더로 돌린 것 · `sha256sum` · `stat` · `git status/rev-parse/log/show
  --stat/check-attr/ls-files/config --list` (읽기).

## 1. 결속 블록의 값 — 하나씩

두 프로그램의 소비값: launcher_a `precheck` 954–958 (`consumed`) · run-a `prepare_a` 1718–1722 (`consumed`). 대조: `_canon` = `json.dumps(_plain(v), ensure_ascii=False, sort_keys=True)`
(launcher 556–558 · run-a 248–250) — 형까지. 상수는 `tools/consts.py` 가 AST 로만 읽었다 (`consts.json` 에 줄 번호).

| 키 | 값 | 계산 · 근거 |
|---|---|---|
| `approval_scope` | `"C4-A phase_a 실자료 실행 1 회"` | run-a `APPROVAL_SCOPE` 107 = launcher 120 = 판정기 101 (AST · 글자 같음). 대조 밖이지만 블록 키 · 값 검사 (run-a 719 · launcher 604) |
| `sources_a` | `{"path": "/home/user/Yonghoon-DEM-DFT/bms-balancing/evidence/reil_c4a_impl_20261208/d/sources/SOURCES_A.json", "sha256": "a2f7169e…3d5953e"}` | 봉인 목록 (원장 §158 · 정정 기록 §2-1). launcher: `{"path": str(sources), "sha256": sources_sha256}` (954 · `sources` = argparse `Path`). run-a: `{"path": str(sources), "sha256": _sha_or_none(sources)}` (1718 · 잰 값). `sha256sum` = `a2f7169e…` (binding.py 가 다시 잼) |
| `sources_a_frame` | `{"path": ".../d/sources/SOURCES_A_FRAME.json", "sha256": "bf873b2d…2404278"}` | launcher: `{"path": str(frame_sources), "sha256": frame_sources_sha256}` (955). run-a: 블록 자신의 `sources_a_frame.path` 를 느슨히 읽어 (`_bound_frame_path` 1608–1618) 그 파일을 잰 sha (1719). 그래서 블록의 경로는 launcher 의 `str(Path(...))` 와 같은 정규형이어야 한다 (끝 `/` · `//` 없음) |
| `inputs` (13) | 이름 → `{"sha256", "bytes"}` | 이름 규칙 = run-a `_input_files` 1585–1595 (`INPUT_NAMES` 99 + `E3A_` + `iterdir` 정렬) = launcher `measure_inputs` 801–829 (153–157). run-a 는 `_binding_table(files, {})` 1715 로 잰 `sha256` · `bytes` 를 넣는다 (1720 — bytes 포함) · launcher 는 `_read_regular` 로 잰 값 (읽기 실패면 `why` 키가 생겨 불일치) |
| └ `LFP_Data.xlsx` | `fd50e095…ee1` · 10841377 | **고정값** (지금 파일 없음 — `binding.py` 가 `SP/c4e1/data/LFP_Data.xlsx` 의 FileNotFoundError 를 확인하고 고정값을 씀). launcher `DATA_FILES` 60 = 판정기 75 = run-a `_expected_inputs` 1601 (`p0.SHA_XLSX` 48 · `p0.SIZE_XLSX` 51) = 외곽 `DATA_SHA256` 63 = E `FETCH_FILES` 60. 두 프로그램이 시작 때 재고 다르면 거부 |
| └ `util_LFP.py` | `3c19e45e…c76` · 33754 | 고정값. launcher `DATA_FILES` 61 = run-a (`p0.SHA_UTIL` 49 · `UTIL_BYTES` 90) = E `UTIL_BYTES` 59 |
| └ `P0_RESULT.json` | `3875e650…a90` · 127971 | `sha256sum` · `stat -c %s` `bms-balancing/evidence/reil_p0_20261006/P0_RESULT.json` = run-a `P0_RESULT_SHA256` 82 (bytes 는 run-a 기대값에 없지만 소비값에 있다) |
| └ `C6_MANIFEST.json` | `44e7900e…39e` · 954 | `reil_c6_rebuild_20261124/MANIFEST.json` = run-a `SEAL_MANIFEST_SHA256` 84 = launcher 52 |
| └ `ARRAYS_MANIFEST.json` | `861c33ac…06c` · 495 | `reil_c4_arrays_20261013/MANIFEST.json` = run-a `ARRAYS_MANIFEST_SHA256` 86 |
| └ `E3A_<8>` | AGGREGATE `f18f4bd3…` 291 · END_RECORD `2cc15f15…` 639 · HEADER `da282ecc…` 11965 · IDENTITY `ebc34350…` 6997 · OPERATION `8f5194a7…` 615 · RESOURCES `f6c4e10c…` 172480 · ROWS `2a8e53c9…` 791178 · RULE `ae802272…` 8904 | `evidence/reil_c4e1_20261106/run/` — `ls -A` 8 · 일반 파일 8 · 링크 0 · git 추적 8 · `-text`. 각 sha = run-a `E3A_RUN_FILES` 91–98 |
| `limits_a` | `{"grace": 20.0, "rss": 4294967296, "rss_gap": 5.0, "disk_new": 1073741824, "disk_free": 5368709120, "disk_gap": 15.0}` | run-a `LIMITS_A` 71 = launcher 133 (AST 평가 `4 * 2 ** 30` 등 · 형 int · float 같음). launcher: `dict(limits)` 956 · run-a: `dict(LIMITS_A)` 1721 |
| `times_s` | `{"prep": 900.0, "measure": 25800.0, "clean": 600.0, "record": 900.0, "unit": 900.0, "remaining_min": 60.0, "child_wait": 28500.0}` | run-a `TIMES_S` 66–67 (`float(UNIT_LIMIT_S)` → 900.0) — **`child_wait` 가 안에 있다**. launcher: `dict(TIMES_S, child_wait=child_wait_s)` 956 (기본 `CHILD_WAIT_S` 28500.0 · 1040) → 같은 dict |
| `n_workers` · `tick_s` · `disk_every_s` | `4` · `1.0` · `5.0` | run-a 54–56 = launcher 127–129 (int · float · float) |
| `paths` | `{"work": SP/c4a, "data": SP/c4e1/data, "evidence": BMS/evidence/reil_c4a_20261208}` (절대) | launcher: `str(work)` · `str(data)` · `str(evidence)` (958 · `WORK` 47 · `DATA` 48 · `ev` = argparse `Path`). run-a: `str(work)` · `str(xlsx.parent)` · `str(evidence)` (1722 · launcher `build_argv` 784–797 가 `--work str(WORK)` · `--xlsx str(DATA/LFP_Data.xlsx)` · `--evidence str(ev)` 를 준다) |

- **대조 결과 (`binding.py check`):** 블록 하나 · 여는 줄 하나 · 중복 키 없음 · 아홉 키 모두 launcher 쪽 = run-a 쪽 = 블록 · 블록 = 저장소 바이트로 새로 계산한 값. `sha256sum` · `stat` 로 따로
  잰 열하나도 같다.
- **변이 시험 (`mutate_binding.py`):** 12 / 12 잡힘 — `20.0 → 20` · `4 → 4.0` · `child_wait` 뺌 · `25800.0 → 25801.0` · evidence 끝 `/` · E3A sha 한 자리 · util bytes · FRAME sha 한 자리 ·
  입력 하나 뺌 · scope 글자 · 중복 키 (내 도구는 ValueError 로 끝남 — 프로그램들도 `_unique_pairs` 의 ValueError → 거부) · 블록 둘.
- **형 주의:** JSON 의 `20.0` 은 float · `20` 은 int — `_canon` 은 둘을 다르게 쓴다. `rss` · `disk_new` · `disk_free` 는 int (`4 * 2 ** 30`). `n_workers` 는 int.

## 2. 승인 블록 꼴

- 키 = `APPROVAL_KEYS` (run-a 108 = launcher 121 = 판정기 102) 다섯 · `kind` `C4A_EXECUTION` (105 · 118) · `decision` `APPROVED` · `scope` = `APPROVAL_SCOPE` · `execution_request` =
  정확히 `{path, sha256}` · path = `docs/REIL_C4A_EXEC_REQUEST_v1_20261208.md` (bms 기준 · `..` 없음 · `(BMS/path).resolve() == Path(request).resolve()` — run-a 699–707 · launcher
  580–590) · sha256 = 요청서 바이트 = 인자 (run-a 708 · launcher 591) · `user_text` 비어 있지 않은 문자열 (run-a 710 · launcher 593–595).
- 승인 § 의 자르기: `## §NN ` 로 시작하는 줄 정확히 하나 → 다음 `## §` 줄 전까지 (run-a `_section_bytes` 605–624 = launcher `section_text` 842–854 = 판정기 659–676 — 셋 다 같은
  바이트를 낸다: run-a 는 `split(b"\n")` + 오프셋, 나머지는 줄 보존 분할). 그 안의 ```` ```c4a-approval ```` 여는 줄 정확히 하나 (`_fenced` · `_one_block`).
- 요청서 안의 ```` ```c4a-approval ```` 꼴 블록은 프로그램이 보지 않는다 (요청서에서는 `c4a-binding` 만). 꼴을 그대로 옮겨 쓸 수 있게 같은 태그로 보였다 — 자리표시자 그대로 원장에 들어가면
  sha · 형식에서 거부된다 (fail-closed).

## 3. 설계 결정 (결정 · 근거 · 버린 대안)

| # | 결정 | 근거 | 버린 대안 (까닭) |
|---|---|---|---|
| D1 | 증거 폴더 `reil_c4a_20261208` (요청서 v1 의 날짜 이름표) | `paths.evidence` 결속 → 승인 전에 고정해야 함 · 이름 규칙은 꼴만 (launcher 150 · 외곽 50 · 판정기 85 · 작성기 29) · E1 §120 의 이름표 선례 · 지금 그 규칙의 이름 0 · v2 가 같은 날 · 같은 값이면 그대로 쓸 수 있음 | 실행 예정일 (모름 · 틀리면 결속 불일치) · T_a 의 날짜 (결속 때문에 불가 — 템플릿의 D 는 a0 에서 정했다) |
| D2 | 자료 복원 = 셸 줄 다섯 (`init` · `remote add origin` · `fetch --depth 1 --filter=blob:none` · `show` 둘) + 고정 접두 `<무자격 git>` | E1-2 의 단계 · URL · 커밋 · 경로 · 시간 상한 (`reil_c4e_run.py` 57–62 · 665–716) 과 같음 · E1-2 가 §121 에서 고정 sha 를 냈다 · 저장소 코드 · venv 실행 0 | (a) `reil_c4e_run.py fetch` 를 다시 부르기 — E launcher v6 의 옛 venv 가 없고, 시스템 python 으로 부르면 `reil_c5_pilot` 의 경로 적재 (`reil_c6_profile` 등) 가 함께 돌며 launcher 의 사전 대조 · env 정제가 없다 · (b) `curl` raw URL — 다른 전송 · 다른 원천 경로 (git 객체가 아님) · (c) 전체 clone · checkout — 데이터 많고 필터 (`/etc/gitconfig` 의 lfs) 가 끼어듦 · (d) `add_repo` 가 알려 주는 clone 명령 — E1 규칙 (실행 0) |
| D3 | `<무자격 git>` = E1 launcher v6 `child_env` 의 뺄 이름 규칙 + `GIT_ALLOW_PROTOCOL=https` · `GIT_TERMINAL_PROMPT=0` · 뺀 이름 · argv 를 stderr 한 줄 · `os.execvpe` | E1-2 가 실제로 성공한 환경 규칙 그대로 (거부 목록) · 줄마다 같은 접두라 한 번만 검토 · 기록 (이름만) | 허용 목록 (`env -i` + 이름 몇) — 더 엄격하지만 E1-2 와 다르고 git 이 프록시 · CA 에 필요한 이름을 놓치면 실패 (재시도 0 이라 비쌈) · 이름을 고정 `env -u` 로 — 세션마다 이름이 다름 |
| D4 | git 폴더를 자료 폴더 밖 (`<R>/git`) · `<R>/blobs` 에 받고 대조한 뒤에만 `SP/c4e1/data` 로 복사 · 대조 두 번 (r10 · r12) + 실행 직전 (b10) | 자료 폴더 = 정확히 두 파일 (exact set 검사 가능) · "자료 폴더가 있으면 = 대조된 바이트" · launcher · run-a 의 검사 밖 파일이 없음 | E1-2 처럼 `dest/git` · `dest/<이름>` 에 바로 — 단계가 적지만 자료 폴더에 git 객체가 섞이고 대조 전 바이트가 놓임 |
| D5 | 읽기 경로 (`add_repo`) 를 a0 앞에 | E1 §116–§117 (카드 대기 약 3 h 로 시작 상한을 넘김) · 재개 R1 · §120 의 선례 · 착수 창 5,400 s | a 뒤 (템플릿 v3 의 d 자리) — 카드가 창을 먹는다 · 생략 — 도구 설명상 저장소가 필요할 때 부르는 길이고 E1 의 절차 |
| D6 | 탐침 p 를 다시 돌리지 않음 | 떨어짐은 E1 에서 두 번 (§116 · §121) · E1-3 의 떨어진 launcher 683.7 s · 150 s 탐침은 8 h 를 보증하지 못함 · 착수 창을 아낌 | 다시 돌리기 (끝 기록 작성기의 `01_probe/` 가 비지 않게) — 정보가 적고 창 300 s 를 씀 |
| D7 | RES-IF1 (b9) · 자료 연속성 (b10) 을 b 커밋 전 · c1 직전에 | `IMR-N2` (b) "실행 직전" · 기록을 c 전에 커밋 (launcher 는 단계 중 HEAD 불변만 요구) · 커밋 관문 1 회 | b 커밋 뒤에 따로 커밋 — 커밋 한 번 더 · c 커밋에 넣기 — 8 h 동안 미커밋 |
| D8 | g0 사후 RES-IF1 (판정 밖 · 기록) | 구현 단계 post_d 의 선례 · run 이 venv 에 쓴 것을 드러냄 (C4-B 전 판단) | 생략 — 값싼 정보를 잃음 |
| D9 | h1 사후 교차 확인을 고정 한 줄로 (`09_postrun.json`) | `IMR-N1` · `IMR-N2` (c) 를 기계적으로 · 재현 가능 · 합성 시험 통과 | 손으로 읽기 — 재현성 낮음 |
| D10 | t_a0 추정 = `epoch(HEADER.start_utc) − HEADER.prepare_elapsed_s` · 1 s 여유 | run-a 의 `t_a0` 는 monotonic (1985 · HEADER 의 `t_a0` 도 monotonic) · `start_utc` 는 1787 에서 `prepare_elapsed_s` (1798) 보다 먼저 평가 → 추정은 참값보다 이르거나 같다 (ms 자름 · 평가 순서) · 두 시계의 slew 는 900 s 동안 ≤ 0.45 s | `launch_epoch` · meta `child.start_utc` 만으로 — 그것은 t_a0 의 하한일 뿐 (≤ 300 을 보이지 못함) |
| D11 | a → h1 원장 불변 · 실행 뒤 재절단은 a 커밋의 원장 바이트 | 마지막 § 뒤의 `\n## §` 덧붙임은 §NN 원문에 `\n` 을 더한다 (`check_request.py` X — 실제 원장으로 메모리 안에서) · 판정기 681 docstring 의 주장과 다름 | 승인 § 를 빈 줄로 끝내기 — 다음 덧붙임이 빈 줄 없이 와야 하므로 관행과 어긋나 깨지기 쉬움 |
| D12 | `<비밀 검사>` 를 새 고정 줄로 | 템플릿의 `SP/c4_0a/lint/secret_scan.py` 가 없음 (SP 에 `c4_0a` 없음 · 저장소 · 이력에도 없음) · 값 출력 0 · 무늬 열 (`SP/handoff_tools/scan.py` 의 비밀 무늬와 같은 식) + 환경의 비밀 형태 값 대조 | `SP/handoff_tools/scan.py` 를 그대로 — 맥락 (값 일부) 을 출력 · 봉인 안 됨 · 이메일 같은 개인 정보 무늬까지 거짓 양성 |
| D13 | `00_start.txt` 의 sha 12 (초안 셋 · 복사본 셋 · launcher · 목록 둘 · 요청서 · 원장 · RES-IF1 도구) | 수동 대조 대상만 · launcher 가 나머지 (모듈 일곱 · 실행 파일 둘 · 봉인 · 자료 · 입력) 를 다시 대조하고 precheck 에 남김 | E1 의 20 (탐침 · helper 포함 — 이번엔 없음) |
| D14 | r (뒤) 실패 → `<E>` 를 만들지 않음 · 결과 § 만 | 템플릿 p 의 선례 · 이름표를 쓰지 않음 | `<E>` 를 만들고 실패 기록 커밋 — 이름이 소비됨 · b1 규칙이 복잡해짐 |
| D15 | 기록 이름 `02_*` (복원 · RES-IF1 · 자료) · `03_read_path.json` · `08_*` (사후 RES-IF1 · g3 반환) · `09_postrun.json` | 끝 기록 작성기 v3 가 `00_start.txt` · `01_probe/` · `03_read_path.json` · `06_end.json` (고정 `OUT` 34) 을 읽음 → 그 이름을 지키고 나머지는 겹치지 않게 · `07_phase_a` 는 `STEP_NAME` | E1 처럼 `07_g3_return` — `07_phase_a.*` 와 머리가 겹침 |
| D16 | c 커밋 수 = 27 + 2n (n = 1–5) | launcher 6 + 외곽 · 셸 7 + 감시 2n + 잔류 1 + 판정 1 + `run/` 12 (판정기 `RUN_FILES_A`) | — |
| D17 | 커밋 크기 위험은 "걸리면 멈춤 · 묻기" | 관문 상한 (50 MiB · 100 MiB) < run 산출 상한 (1 GiB) · 추정 35–60 MB · 상한 변경은 이 요청서 밖 | 미리 큰 파일을 나누기 · 압축 · 상한 올리기 — 검토 · 승인 없는 새 규칙 |

## 4. 실행한 정적 검사 · 결과

- `consts.py` → `consts.json`: 다섯 프로그램 (run-a · launcher · 외곽 · 판정기 · 작성기) + RES-IF1 도구 · E run · p0 의 최상위 상수 (AST 평가기 — Constant · 수식 · Name · dict(...)).
  `OUTER_FILES` (생성식) 만 못 풀어 손으로 적었다 (외곽 72–73).
- `binding.py values` → 블록 값 · 근거 줄 · canon sha `8bf55cad…`. `binding.py check` → OK (§1). `mutate_binding.py` → 12 / 12.
- `check_request.py` (결과 `check_run.txt` · `check_results.json`) — **38 / 38 OK**:
  - L: 블록 위치 · 명령 줄 43 (§4 37 · §7-3 6) · 이름표 중복 0 · `\` · here-doc · `→` 0.
  - F · P: 고정 명령 넷 · `<확인>` = 템플릿 §8 글자 · r3 = 템플릿 d3 글자 · python `-c` 본문 7 AST 통과 · 펼친 뒤의 본문도 통과.
  - B: 시험 값으로 펼친 42 줄 `bash -n` 통과 · 남은 자리표시자 0.
  - T: `<자료 검사>` (바이트 다름 rc 1 · 기록 배타 · 여분 항목 rc 1 · 폴더 링크 rc 1 · 기대값만 바꾼 사본 rc 0) · `<비밀 검사>` (원장 · `.gitattributes` · 요청서 · E1 기록 다섯 ·
    이 노트 → hits 0 · 합성 토큰 rc 1 · 값 출력 0 · 합성 환경 값 → `env:<이름>` · 파일 없음 rc 1) · `<무자격 git>` (exec 대신 이름 — 뺀 이름 18 = E1-2 규칙 · 남는 `GIT_*` =
    SSL_CAINFO · ALLOW_PROTOCOL · TERMINAL_PROMPT · stderr 에 값 0) · b6 (외곽 `overall` 규칙 통과 · 목록 둘 = 결속 · 요청서 경로) · launcher 인자 꼴 · h1 (합성 정상 rc 0 ·
    어긋남 넷 각각 rc 1).
  - S: `RUN_FILES_A` = run-a 열둘 · `RECORD_FILES` = `LAUNCHER_FILES` · 복사본 셋 일치 · `FRAME_RELPATHS` 세 곳 + 목록 파일 · `ABSENT` ⊂ 외곽 이름 · c 수 29–37 · U2 ↔ 상수 결합 산술 ·
    판정기 phase_a 항목 57 (AST — 공통 43 · phase_a 14) · 줄 번호 인용 표본 41 개.
  - X: 실제 원장 바이트로 — 마지막 § 뒤 `\n## §` 덧붙임 → 원문 sha 바뀜 · 빈 줄 없는 덧붙임 → 같음 · 원장 끝 = `.\n` (빈 줄 없음).
- 검사 도구의 첫 판 결함 둘 (밝힘): (1) 판정기 항목 수를 셀 때 `ast.unparse` 가 작은따옴표로 내놓아 identity · fetch · run 가지를 빼지 못해 64 로 셈 → 고친 뒤 57. (2) 인용 표본 둘의 줄을
  잘못 골랐다 (launcher 1177 → 1178 · 1069 → 1070 — 요청서의 범위 표기 1177–1179 · 1069–1071 은 맞음).
- 손으로 본 것: launcher 1–1186 · run-a 의 상수 · `prepare_a` · `check_approval_a` · `_finish_a` · `execute_a` · `run_a` · `main` · 외곽 v3 전체 · 판정기 v3 전체 · 작성기 v3 전체 ·
  RES-IF1 도구의 머리 · `main` · E `reil_c4e_run.py` 의 fetch · E1 v3 템플릿 · E1 재개 v2 · 원장 §115 · §116 · §117 · §120 · §121 · §150–§163 · 결과 보고서 · 정정 기록 · agy 회신 ·
  v4 §4 · §7–§11 · 환경 결속 정정.
- 지금 상태 (메타데이터만): `SP/c4e1` · `SP/c4a` · `SP/c4a_restore` · `SP/c4a_read_path.json` · `SP/c4a_commit_*` 없음 · `SP/reil_env18/{venv, pytest_t}` 있음 (`venv/bin/python` →
  `/usr/bin/python3.11`) · `evidence/` 에 `^reil_c4a_20[0-9]{6}$` 0 · 작업 트리 깨끗 · HEAD = origin = `c067b69a…` · 디스크 여유 25,028,505,600 B · `/tmp` · 저장소 경로는 링크 아님
  (`_read_regular` 의 resolve 조건) · C6 lock 사슬 (MANIFEST 항목 = lock sha · 머리줄에 env_profile sha) 성립 · `scripts/` 에 가림 파일 없음 · 템플릿의 `SP/c4_0a/lint/` 없음.

## 5. 못 정한 것 (열린 질문 — 요청서 §12 에도)

1. **증거 폴더 이름표** — `reil_c4a_20261208` 로 했다. 1저자가 실행일 이름을 원하면 결속 블록 · b1 · `00_overall.json` 경로 · 보존 규칙이 함께 바뀐다 (v2).
2. **읽기 경로를 a0 앞 (승인 § 커밋 전) 에** — "네트워크는 승인 뒤에만" 을 채팅 승인으로 읽었다 (E1 §120 과 같음). 검토자가 "승인 § 커밋 뒤" 를 요구하면 a 를 둘로 나눠야 한다 (승인 § 를
   먼저 커밋 · 그 뒤 r0–r3 · 그 뒤 a0 — T_a 는 그때 다른 기록에).
3. **비밀 검사 무늬** — 템플릿 도구의 무늬를 모른다. 새 줄이 그것보다 약한지 강한지 말할 수 없다.
4. **커밋 크기** — 추정 35–60 MB 라 통과할 것으로 보지만 보증 아님. 1저자가 미리 처분 (예: `run/` 의 큰 파일만 따로 규칙) 을 원할 수 있다.
5. **착수 창과 권한 카드** — 실행 세션의 권한 설정이 셸 · 편집 도구에 카드를 띄우는지 모른다. 띄우면 창 5,400 s 를 잃을 수 있다.
6. **8 h 의 세션 수명** — 확인할 방법이 없다 (E1 의 최장 떨어진 실행 683.7 s).
7. **판정기 681 docstring** — 문서 결함으로 적었고 코드는 고치지 않는다. 검토자가 차단으로 볼지.
8. **h1 의 1 s 여유** — 두 시계 차의 상한을 slew 500 ppm 으로 잡았다 (가정). 더 큰 여유를 원하면 바꾼다 (판정 밖이라 영향은 기록뿐).
9. **g0 의 처분** — 반환 ≠ 0 이어도 이 실행의 판정은 그대로 두었다. 검토자가 "실행 유효성 주장 보류" 를 원할 수 있다.
10. **run-a 의 실제 경과** — 측정 25,800 s 를 거의 다 쓸지 모른다 (기대 7.5–8 h 는 추정).
11. **`03_read_path.json` 의 kind** — E1 d3 의 `REIL_E113_READ_PATH` 를 글자 그대로 두었다 (형식 재사용 · 작성기는 `status` 만 고름). C4-A 이름을 원하면 r3 한 글자를 바꾸는 새 줄이 된다.
12. **결과 검토 발송문** — 이 초안 범위 밖 (실행 뒤에 쓴다).

## 6. 검토 메모 (주 세션의 독립 대조 · 2026-12-08) — 초안 → v1 의 고침 일곱

1. **머리말의 어긋남:** "승인 § 가 있어야 r0 부터 시작한다" ↔ §3 · §4 (r0–r3 은 a0 앞 · 승인 § 는 a 에서 쓴다). → "1저자가 채팅으로 승인해야 r0 부터 · 그 원문은 a 에서 승인 § 로 · r0–r3 은
   채팅 승인과 a0 사이" 로 고침.
2. **h1 ④ 의 방향:** 추정 `start_utc − prepare_elapsed_s` 는 참값보다 작거나 같은 쪽으로 기운다 (`start_utc` 는 run-a 1787 에서 먼저, `prepare_elapsed_s` 는 1798 에서 나중에 잰다 —
   그 사이 `c5.model_digest` 등의 계산 간격 · ms 자름 · slew). "≤ 300" 을 보이는 데는 안전하지 않은 방향이고, 초안의 1 s 여유 설명은 그 간격을 빠뜨렸다. → 상한
   `start_utc + 0.001 − S0` (참값 이상 · 실시계가 뒤로 뛰지 않는다는 가정만) 을 더하고 `basis` (`upper_bound` | `estimate` | null) 를 기록. §5-6 ④ · §10 의 17 문장도 고침.
3. **h1 시험:** `check_request.py` 에 준비 400 s 묶음 (상한 410 s > 300 · 추정 10 s → `estimate` · rc 0) 을 더하고 정상 묶음의 `basis` = `upper_bound` 를 확인 → 39 / 39 (`check_run.txt`).
   초안에 돌린 첫 판은 38 / 38 (`check_run_draft.txt`).
4. **§6-5:** 상태의 정본은 파일이다 (맥락 압축 · 이어 받기 때 새 상태 파일을 쓰지 않음 · 요청서 · 원장 §NN · `<E>` 의 기록 · 배경 실행의 반환 알림) 한 줄.
5. **§10 의 14:** 환경 값 대조의 거짓 양성 (값이 경로인 비밀 꼴 이름 — 예: `…TOKEN_FILE`) 과 그 확인 (309 파일 hits 0).
6. **§10 의 17:** "깨지면 … 유효성 false" → "깨지고 run 이 시간 창을 끝까지 쓰면 …" (일찍 끝나면 끊기지 않는다).
7. **§1-7:** 검사 도구 · 결과의 보존 위치 (`evidence/reil_c4a_exec_request_20261208/`).

따로 확인한 것 (읽기 · 이름 · 크기만):
- 결속 블록 — 저장소 입력 열하나의 sha256 · bytes (`sha256sum` · `stat` 로 다시) · 블록 하나 · 승인 본보기 하나 · `limits_a` · `times_s` 의 형 (float / int) · `binding.py check` OK ·
  `mutate_binding.py` 12 / 12 (고친 판에서 다시).
- 세 프로그램의 인자 처리 — 외곽 v3 `main` 732–757 (`start <단계> <E> §NN` · `observe … 1|2` · `wait|kill|freeze` 셋 · `check <E> <cached|-> <index|-> <경로…>`) · 판정기 v3 693–707
  (`<E> <단계> <§NN>`) · 작성기 v3 135–150 (`<E> '<이름 확인 JSON>'`).
- h1 이 읽는 키 — 외곽 시작 기록 `epoch` · `launch_epoch` (324–325) · run-a HEADER `start_utc` · `approval` · `prepare_elapsed_s` (1787–1798) · IDENTITY `section_sha256` (1866–1868) ·
  STORE_A `events` 의 `kind` · `key` (`hb._event` 1002 · `phase_a_complete` / `phase_a_incomplete` 1114 · 1172) · `store_publish` 의 `ok` · `sha256` (1857 · 게시 반환 꼴) ·
  `validity` 의 `valid` · `reasons` (1545) · launcher precheck `approval` (973 — `approval_problems` 의 기록 · `section_sha256` 891) · 판정기 `phase_a.section_unchanged` 의 `now` (586).
- 요청서 안의 `c4a-approval` 본보기 블록은 세 프로그램이 읽지 않는다 — 승인 블록은 원장 § 에서만 (run-a 687 · launcher 898 · 판정기 539) · 결속 블록은 요청서에서 (run-a 716 ·
  launcher 910 · 판정기 537).
- 지금 환경 — `<확인>` rc 0 (목록 밖 이름 0) · git 환경 설정 키 셋 (`credential.interactive` · `url.https://github.com/.insteadOf` 둘 — `<무자격 git>` 이 빼도 https 받기에는 영향
  없음) · 시스템 설정은 lfs 필터뿐 · `<비밀 검사>` 를 E1 증거 · C4-A 구현 증거 · 초안 셋 · launcher_a · run-a · RES-IF1 도구 309 파일에 돌려 hits 0 (값 출력 0).
