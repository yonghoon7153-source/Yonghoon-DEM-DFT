# Wave 1H 도구 v0.8 독립 사전 공격 리뷰 (Codex 요청 전 · 개발 자료 · 판정 아님)

**결론: CLI 경로 새 P1 없음 · 직접 API 새 P1 없음 · 새 P2 없음 · 새 P3 8 건.**
CLI 44 사례 (+ 고친 사람 하네스의 CLI 스크립트) 가 v0.7 과 판 · sha 줄 말고 바이트 같다. 직접 API 에서는 기록 값만으로 만든 반례 가운데 v0.7 보다 위험한 쪽 (GO · 숫자 공개) 으로 바뀐 것이 등록 규칙 ("같은 글의 보통 기록과 같은 판정") 밖에서는 0 건이다.
⚠ 코디네이터가 볼 것 둘:
- (1) 직접 API 에서 v0.7 TECH → v0.8 GO (숫자 공개) 로 바뀌는 꼴이 하나 있다 (PA8-03 · 글 메서드가 거짓말하는 str 하위 형). 규칙 안의 변화라 P3 (목록 누락) 로 두었다.
- (2) 호출자 인자 코드로 평가 중 기록을 바꾸면 GO 가 나는 꼴 (PA8-05) 은 v0.7 과 같다. 선언된 범위 밖이라 새 P1 로 세지 않았다.

- 대상: 분리 HEAD 작업 트리 `/tmp/claude-0/s/185331330936/scratchpad/wt_w1h_v08_pa` (= `def215969` · 추적 파일 변경 0 · `git status --porcelain` 0 줄). 비교 사본은 리포 밖 `git archive` 사본이다 (`/tmp/claude-0/s/185331330936/scratchpad/w1h_v08_preattack_out/trees/{v07,v08,red}` · `docs` = 작업 트리 docs 로 가는 심볼릭 링크).
- 환경: Python 3.13.18 · NumPy 2.5.3 · 스레드 변수 1 · `python3 -B` · `W1H_HEAVY` 안 씀 · 서버 · GPU · 망 접속 0 · 14c 결과 열람 0.
- 순서: 판정은 고친 사람 README · 커밋 본문을 읽기 **전에** 정했다 (`/tmp/claude-0/s/185331330936/scratchpad/w1h_v08_preattack_out/out/judgments_before_readme.txt` · 09:55:12 UTC). README 를 읽은 뒤 판정을 바꾼 것은 없다. 차이는 §7 에 적었다.

## 1. 반례 · 발견 (새 것 = PA8-NN · 등급 · 근거 표지)

`O=/tmp/claude-0/s/185331330936/scratchpad/w1h_v08_preattack_out` · 직접 API 시험의 cwd 는 `$O/trees/<v07|v08>` 이다.

| # | 등급 | 무엇 | 재현 명령 | 기대 | 실제 | 근거 |
|---|---|---|---|---|---|---|
| PA8-01 | P3 (문서 과장) | 탈압 단어 보존 주장. 도구 `_unload_fv_status_w1h` 설명의 *"The words are those of v0.7 for every value v0.7 returned a word for"* 와 README §2 FIX-2 의 *"v0.7 이 단어를 준 값에서는 단어 같음"* 이 틀린 경우가 있다 | `python3 -B $O/scripts/attack_api.py B D` → `B22-voxel_unload-record-text-get` · `D-unload-record-ok` · `D-unload-record-nonconv` | v0.7 과 같은 단어 | v0.7 은 `Record` 자신의 `get` 으로 단어 OK · NONCONVERGED 를 준다. v0.8 은 둘 다 `UNLOAD_FV_MISSING_REPORT_ONLY` 를 준다. 판정은 두 판 모두 GO/GO (보고 전용) | 직접 재현 (`$O/out/api_VB_v0{7,8}.jsonl` · `api_CDEF_v0{7,8}.jsonl`) |
| PA8-02 | P3 (문서 · 코드 이름 틀림) | A-11 과 README §7 은 *"v0.8 의 CLI 는 v0.7 manifest 를 `adopted_tools_not_running_tool:wave1h_tool_sha256` 로 거부"* [코드 읽기] 라고 적었다. 거부 자체는 맞지만 그 코드는 CLI 에서 나오지 않는다 | `cd $O/trees/v08 && python3 -B $O/scripts/attack_cli.py v07-manifest-only $O/out/cli_cases/v08/v07-manifest-only` (· `v07-manifest`) | 등록의 코드 | rc 2 · 공개 `['manifest:manifest_tool_mismatch']` · 세부 `manifest:manifest_tool_mismatch:suyoung_3d_wave1h.py`. 도장까지 v0.7 로 바꾼 꼴에서는 여기에 `s101_12c:reuse_binding_not_ok` · `s101_14c:run_stamp_tool_differs` · `s101_14c:t16_tool_not_adopted:wave1h_tool_sha256` (s202 같음) 가 붙는다. `adopted_tools_not_running_tool` 은 0 건이다. 까닭: `verify_manifest_w1h` (572 행) 가 오류일 때 살아 있는 지문을 돌려주므로 `_cli_eval` (3271 행) 의 adopted = 실행 중인 도구가 되고, 1740 행 검사는 직접 API 가 다른 집합을 줄 때만 걸린다. RUN_TAU2_16 + v0.7 manifest 는 `REFUSED_MANIFEST_MISMATCH` (`manifest_mismatch` · `manifest_tool_mismatch`) 다. 서버 블록 1 도 `sha256sum -c` 와 `"tool_version": "$TOOL_VERSION"` 확인으로 따로 막는다 (두 겹) | 직접 재현 + 코드 읽기 |
| PA8-03 | P3 (바뀌는 사례 목록 누락 · ⚠ 직접 API TECH→GO) | `name` · `pack_sha256` 가 str 하위 형이고 글자는 맞는데 자기 `__str__` · `__format__` · `__repr__` 가 `"OTHER"` 를 준다 | `python3 -B $O/scripts/attack_api.py B` → `B13-name-pack-own-str-format-repr` | 등록 A-11 의 "바뀌는 사례 = v0.7 의 GO · OK · 예외 → …" 목록 안 | v0.7 = TECH `s101_14c:arm_role_name_mismatch` (그 형의 `__str__` 호출 1) → v0.8 = **GO/GO · 숫자 공개** (호출 0). 같은 글자의 보통 기록 · CLI 와 같은 판정이라 규칙 안이다. 다만 'v0.7 의 보통 검사 TECH → GO' 꼴은 A-11 문장과 README §3 표에 없다 (README 의 test_67 행은 예외 → 보통 판정 꼴) | 직접 재현 |
| PA8-04 | P3 (자원 모서리 · 문서) | 입구 사본이 짝 그물 밖에 있다. 고리가 든 공유 (DAG) 기록에서 사본이 경로마다 고리 부분을 실제로 만든다 | `cd $O/trees/v07 && python3 -B $O/scripts/dag_probe.py 18 300` 과 같은 명령을 v08 에서 · 제한 없이 `dag_probe_rss.py 14/16/18/20` | v0.7 처럼 기록 반환 (v0.7 FIX-2 설명의 *"a record of any shape gives a returned record instead of an exception"*) | RLIMIT_AS 300 MB: v0.7 은 **기록을 반환**한다 (s101 TECH `unhandled_eval_exception:MemoryError` · 13.2 s). v0.8 은 **`MemoryError` 가 평가기 밖으로** 나가고 기록이 없다 (4.7 s). 450 MB: v0.7 은 28.7 s 에 반환하고, v0.8 은 600 s 안에 반환하지 않아 `timeout` 으로 끝났다 (원인 [미확인]). 제한 없을 때는 두 판 판정 · 세부 오류 수 (2^(n+1)) 가 같고, v0.8 최고 RSS 는 1.5–1.7 배 (n=18: 284 / 188 MB · n=20: 960 / 575 MB) · 시간은 1.1–1.6 배다. CLI 는 JSON 이라 공유가 없어 닿지 않는다 | 직접 재현 (`$O/out/dag_probe_rlimit.txt` · `dag_probe_nolimit.txt`) |
| PA8-05 | P3 (한정 문장 권고 · **기존 = v0.7 같음**) | 사본은 스냅숏이 아니다. 바뀐 것이 없으면 원본 그 객체이고, 바뀐 부분도 바뀌지 않은 하위를 공유한다 (E15: 최상위 새 객체 · `offsets` · `w1h_provenance` 는 원본과 같은 객체). 그래서 걸음 뒤에 도는 호출자 인자 코드가 원본을 바꾸면 검사 값 ≠ 소비 값이 된다 | `python3 -B $O/scripts/attack_api.py E F` → `E15` · `F1`–`F4` | 범위 밖 (A-10 · A-11 = 호출자 인자는 기록 아님) | F1: npz 경로의 `__fspath__` 가 걸음 뒤 최상위 KE 를 `Decimal('-1e-400')` 로 바꾸면 **GO/GO** (같은 값을 처음부터 주면 TECH `raw_number_underflow`) · F2 = 같은 꼴 + `np.str_` · F4: `adopted_tools` dict 하위 형의 `.get` 이 재계산 C1R 을 바꾸면 결속 **OK** (대조 TECH). v0.7 · v0.8 결과가 같다. 다른 스레드가 바꾸는 꼴도 같은 부류다 [추론 · 안 돌림] | 직접 재현 |
| PA8-06 | P3 (겉모습) | v0.8 도구의 `--help` 머리글이 `Suyoung 3D Wave 1H (12c <-> 14c) tool — v0.7` 이다 (3414 행 · v0.7 의 3259 행과 같은 글) | `cd $O/trees/v08 && python3 -B scripts/suyoung_3d_wave1h.py --help \| sed -n 3p` | v0.8 이거나 한정 문장 | v0.7. 도움말 바이트를 v0.7 과 같게 두려는 의도일 수 있는데, 그렇다면 한정 문장이 필요하다 [추정] | 직접 재현 |
| PA8-07 | P3 (시험 빈틈) | 새 지킴 변이 가운데 단위 시험이 못 잡는 둘 | `python3 -B $O/scripts/mutate2.py` (M31 · M32) | 잡힘 | **M31** (탈압 그물의 짝 실패 기록에 결속 대신 `None` → `reuse_binding_status`) 생존 · 동결 분류기는 보통 dict · None 에서 예외를 낼 수 없어 패치 없이는 닿지 않는 길이다. **M32** (그물 뒤로 옮긴 `tech_all +=` 를 시드 역순으로) 생존 · 두 시드가 다 TECH 인 경우의 사유 순서를 단위 시험이 고정하지 않는다. CLI 바이트 대조로는 잡힌다: M32 변이로 `both-ds-text` 를 돌리면 공개 사유 순서가 `s202… , s101…` 로 v0.7 과 달라짐을 직접 확인했다 | 직접 재현 (`$O/out/mutants2.jsonl`) |
| PA8-08 | P3 (문서 · 작음) | A-11 DOC-1 ① 문장 *"닫힌 표준 스트림 … 쓰기 실패 = 고정 기록 · rc 2"* 에 '두 스트림이 다 닫히면 기록 없이 rc 2' 가 빠졌다 (README §6 에는 있음) | `$O/out/evid_v08/pipes.stdout` 의 `closed both` 행 | — | 8 행 모두 `2 empty` (v0.7 과 바이트 같음) | 원자료 대조 |

기존 관찰 (v0.7 과 같음 · 이번 diff 밖 · 새 발견 아님):
- ① CLI 에서 dict 자리 (`voxel_load`) 에 JSON 글을 주면 형 코드가 아니라 `s101:unhandled_eval_exception:AttributeError` 가 나온다 (`voxel_load-text` · `both-voxel_load-text`).
- ② CLI 에서 900 겹 · 5000 겹 중첩이면 기록 전체가 `unhandled_eval_exception:RecursionError` 다 (`deep-900` · `deep-5000` · 조립기의 `copy.deepcopy` 로 [추정]).
- ③ 잘못 돌린 v0.8 RUN_TAU2_16 이 대기 런과 같은 `--out` 을 쓰면 `<out>.refused.json` 이 남는다. 그러면 v0.7 EVAL 이 `refusal_record_beside_input` 로 멈춘다 (닫힌 쪽 · 방해는 가능) [추론 · 대기 런 꼴로는 안 돌림].

## 2. 보장마다 판정

| 보장 (처분표 FIX-1 · FIX-2 · DOC-1 · 등록 A-11) | 판정 | 근거 |
|---|---|---|
| (a) 두 입구에서 검사 값 = 소비 값 | **조건부** — 기록 값 범위에서는 성립한다. 호출자 인자 코드나 다른 스레드가 바꾸면 깨진다 (PA8-05 · v0.7 같음) | 아래 다섯 묶음 + 그룹 G 18 사례 (비 str 열쇠 6 종 · 스스로 열쇠를 지우는 값 포함 · 두 판 모두 `raw_number_type` TECH · 호출 0) |
| (b) 최상위 실제 형 먼저 · `__class__` 조회 0 · 분류기에는 dict · None 만 · 분류기 예외 → 그 짝 TECH + 반환 기록 | **섬** — 다만 마지막 항목은 패치한 분류기로만 닿는다. 보통 dict 열쇠는 정확한 str 이고 값 비교가 `is` 라 실제로는 예외가 날 수 없다 | `B9`–`B12` · `E8` 호출 0 · 탈압 30 꼴 (그룹 D) 에서 v0.8 분류기가 받은 형 = `dict` · `NoneType` 뿐 (v0.7 = list · tuple · str · `str_` · int · Decimal · float · `float64` · bool · TextMap · Record · SpyMap 도 받음) + test_71 의 12 꼴 · 분류기를 패치해 한 팔에서 예외를 내면 (`$O/scripts/net_probe.py` · 네 팔 각각): v0.8 = 그 시드만 `unhandled_eval_exception:RuntimeError` TECH · 다른 시드 사유 없음 · 결속 상태 `OK` 유지 · 그 팔의 탈압 단어 = UNKNOWN · 기록 반환. v0.7 = 네 번 모두 `RuntimeError` 가 밖으로 나감 (`$O/out/net_probe_v0{7,8}.txt`) · 변이 M03–M07b · M16 · M22–M24 · M30 · M33 잡힘 |
| (c) 정직한 JSON 기록 = 같은 객체 · 판정 v0.7 과 같음 | **섬** | CLI 가 만든 평가 인자 넷 · 결속 인자 넷의 `_normalized_record_w1h(x) is x` 가 모두 참 · CLI 44 사례 같음 |
| (d) CLI 경로 출력 = v0.7 과 판 · sha 줄 말고 바이트 같음 | **섬** (돌린 사례 범위) | 내 CLI 44 사례 (rc · stdout · stderr · out.json · detail.json) 44/44 같음. 두 시드가 다 TECH 인 4 사례로 사유 순서도 같음을 확인했다. 하네스는 cli · numbers · streams · verify · probe · boundary · pipes 7 개가 같고, count · trace 는 Codex 저장 v0.7 출력과 판 줄만 다르다 (§7-⑦) |
| (e) 계획 sha256 `9854bf4d…` 그대로 · v0.7 manifest 거부 | 계획 = **섬**. 거부 = **섬** 이지만 등록이 적은 코드 이름이 틀렸다 (PA8-02). 도움말 판 글 = PA8-06 | `--check-w1h` 두 판 `plan_sha256` 같음 · v0.8 `tool_version` v0.8 · `WAVE1H_PLAN_TOOL_VERSION` = v0.7 (M15 · M21 잡힘) |
| (f) 동결 1G · 생산자 셋 · 서버 블록 무변경 | **섬** | `git diff 55fb4ba53 def215969` 이 도구 · 시험 두 파일만 바꿈 · 1G `2ed364ec…` · 1G 시험 20/20 |
| (g) DOC-1 문장 | ① **섬** (PA8-08 작은 누락) · ② 걸음 = **섬**, 입구 사본 비용은 적히지 않았다 (PA8-04) | pipes 46 행 두 판 같음 · Codex v0.7 저장 출력과도 같음 · DAG 측정 |

(a) 의 묶음 (v0.7 → v0.8 · 직접 재현 · `$O/out/api_*`):
- **v0.7 구멍이 닫힘 (GO/OK → TECH · 호출 0)**: B1 · B4 · B5 · B6 · B18 · B21 · E1–E5 · E11–E13.
- **같은 TECH, 코드만 바뀜**: B2 · B3 · B9 · E8. B3 의 `unhandled_eval_exception:AttributeError` 는 같은 JSON 의 CLI (`voxel_load-text`) 와 같다.
- **예외 → GO** (보고 전용): `D-unload-textmap` · `D-unload-spymap`.
- **같음**: 공유 · 고리 · 50,000 겹 · 같은 객체 h1=h2 (C1–C7 · 세부 경로 글까지 같음) · 하위 형 · metaclass (B7 · B7b · B8 · B8b · B14 · B16 · B17 · B19 · B20). B10–B12 · B15 는 판정 · 코드가 같고 기록 코드 호출만 0 이 됐다.
- **어휘**: 범위 17 · 코드 723 · 정렬 목록 sha 앞 16 자리 두 판 같음 (`4e85222d19a03946` · `b39a601281ed4a92`) = 새 코드 없음.

## 3. 변이 시험 (리포 밖 사본 · 변이마다 새 사본 · test_67 + `TestV08ApiEntryCopy`)

- **37 개 가운데 35 개 잡힘 · 2 개 생존 (M31 · M32 = PA8-07)**.
- 결과 파일: `$O/out/mutants.jsonl` (23) · `$O/out/mutants2.jsonl` (14). 첫 회차 파서의 줄별 정규식이 0 건을 잡은 것은 파서 문제다. 잡은 시험 목록은 `why` 칸 (FAIL · ERROR 본문) 이고 rc 는 모두 1 이다.
- 잡은 시험:

| 시험 | 잡은 변이 (한 변이를 여러 시험이 잡을 수 있음) |
|---|---|
| test_70 | M01 · M02 · M02b · M08 · M13 · M25 · M26 · M26b · M29 |
| test_71 | M03 · M04 · M05 · M06 · M07 · M07b · M13 · M16 · M22 · M23 · M23b · M24 · M30 · M33 |
| test_72 | M08 · M09 · M10 · M11 · M12 · M13 · M14 · M17 · M18 · M19 · M20 · M27 · M28 |
| test_73 | M15 · M21 |
| test_67 | M01 · M08 · M13 · M14 · M24 · M25 · M26b |

- 변이 뜻 (요지): M01 · M02 · M02b · M25 · M26 · M26b · M29 = 입구 사본 끔 (전부 · 일부 기록) · M03 · M04 · M22 · M23 · M23b = 최상위 `isinstance` 로 되돌림 · M05 · M06 · M07 · M07b · M16 · M24 · M30 · M31 · M33 = 탈압 함수 · 그물 · 단어 · M08–M14 · M17–M20 · M27 · M28 = 사본 함수 내부 (str 하위 형 · `str()` · 열쇠 확인 · 메모 · 고리 표지 · 재구성 · tuple · list · 열쇠 순서) · M15 · M21 = 계획 판 · 도구 판 · M32 = 사유 합치는 시드 순서 (변이 원문 = `$O/scripts/mutate.py` · `mutate2.py`).

## 4. 숫자 · 전칭 대조 (A-11 · 증거 README ↔ 다시 돌린 출력)

| 주장 | 다시 돌린 값 | 일치 |
|---|---|---|
| 도구 v0.8 `62ed52e1…52a86` · v0.7 `fcfa559f…99654` | `sha256sum` 같음 | ✓ |
| 시험 `24a2c087…4096` · 시험 먼저 커밋 `c70c3559…` · v0.7 시험 `9506ab05…` | 같음 (`git show <커밋>:파일 \| sha256sum`) | ✓ |
| 계획 `9854bf4d195f…8bd56` 그대로 | 두 판 `--check-w1h` 같음 | ✓ |
| 1G `2ed364ec…` · 생산자 `76d0cf3a…` · `3556aa8f…` · `e2278250…` · 서버 블록 · `docs/data` 무변경 | diff 없음 (`docs/data` 트리 id `f2f47e3c…` 같음) | ✓ |
| 도구 +172 / −17 · 시험 +544 / −7 · 고침 커밋 안 시험 +68 / −3 | `git diff --numstat` 같음 | ✓ |
| v0.8 + 최종 시험 Ran 78 OK (건너뜀 2) | Ran 78 · OK · skipped 2 · 40.5 s | ✓ |
| v0.7 + 최종 시험 Ran 78 · 실패 3 · 오류 2 | 같음 (실패 67 · 70 · 73 · 오류 71 · 72) | ✓ |
| v0.8 + v0.7 시험 파일 Ran 74 · 실패 1 (test_67) | 같음 | ✓ |
| 동결 1G 시험 20/20 · `ast.parse(feature_version=(3,10))` · pyflakes 0 | 같음 (pyflakes 4.1.0) | ✓ |
| `W1H_HEAVY=1` Ran 78 OK · Python 3.10.20 / NumPy 1.26.4 | 안 돌림 | [미확인] |
| 범위 17 · 코드 723 · 새 코드 없음 | 같음 | ✓ |
| README §5 줄 수 (check 25 · cli 28 · pipes 46 · numbers 42 · streams 24 · probe 113 · boundary 51 · verify 27 · binding 28 · compare 13 · count 15 · trace 231 · api 23 · fields 27 · nested 12/5) | 모두 같음 | ✓ |
| README §5 "CLI 경로 바이트 같음 · 다른 줄 = 직접 API" | 하네스 + 내 44 사례 | ✓ (count · trace 는 §7-⑦) |
| README §5 "이 컨테이너 v0.7 출력 = Codex 저장 출력 (해석기 판 줄 말고)" | cli · numbers · streams · probe · boundary · pipes · check · compare · fields · nested · verify (legacy) 같음 · api · binding 은 해석기 줄만 다름 | ✓ |
| README §6 20 만 겹 사본 0.39 s · 2**40 공유 0.01 s | 0.450 s (신원 유지) · 0.0001 s | ✓ (자릿수) |
| A-11 "v0.7 manifest = `adopted_tools_not_running_tool:wave1h_tool_sha256` 로 거부" | `manifest:manifest_tool_mismatch` | ✗ (PA8-02) |
| 도구 설명 · README "v0.7 이 단어를 준 값에서는 단어 같음" | Record-with-get 에서 OK → MISSING | ✗ (PA8-01) |
| README §4 변이 25/29 → 8/8 | 그 변이 집합은 안 돌림. 내 독립 37 개 = 35 잡힘 | [미확인] · 독립 결과 = PA8-07 |

## 5. 돌린 명령 (요지 · 모두 `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -B`)

- 사본: `git archive def215969 scripts` · `git archive 55fb4ba53 scripts` → `$O/trees/{v08,v07}`. `red` 사본은 v0.7 도구 + v0.8 시험이다.
- 시험:
  - `python3 -B -W default -m unittest test_suyoung_3d_wave1h` (v08 · red · v0.7 시험을 v08 도구에) · `-m unittest test_suyoung_3d_wave1g`.
  - 로그: `$O/out/suite_v08.log` · `suite_red_full.log` · `suite_v08_with_v07tests.log` · `suite_w1g_v08tree.log` · `red_v07_newtests.log`.
- 고친 사람 하네스 복사본: `bash $O/scripts/run_evidence_copy.sh <tree> <out> <ver>` → `$O/out/evid_v0{7,8}/` (16/16 rc 0).
- 직접 API:
  - `python3 -B $O/scripts/attack_api.py [V B C D E F]` → `$O/out/api_VB_*` · `api_CDEF_*`.
  - `python3 -B $O/scripts/attack_keys.py` → `$O/out/api_G_*`.
  - `python3 -B $O/scripts/net_probe.py` → `$O/out/net_probe_v0{7,8}.txt`.
  - 모두 v07 · v08 두 트리에서 돌렸다.
- CLI: `bash $O/scripts/run_cli_cases.sh <v07|v08> <case…>` → `$O/out/cli_cases/<tree>/<case>/` · 대조 `python3 -B $O/scripts/cmp_cli.py` (44/44 같음).
- DAG: `$O/scripts/dag_probe.py <n> [MB]` · `dag_probe_rss.py <n>`.
- 변이: `$O/scripts/mutate.py` · `mutate2.py`. M32 CLI 확인은 사본 `trees/mut32` 에서 `both-ds-text` 를 돌렸고, 끝난 뒤 지웠다.
- 그 밖: `git diff --stat/--numstat 55fb4ba53 def215969` · `sha256sum` · `--check-w1h` · `--help` · pyflakes · `ast.parse`.

## 6. 내 증거의 정정 (README 대조 중 발견 · 판정 불변)

- **⑦ count · trace**: 고친 사람 하네스의 `count_boundaries.py` · `trace_gate_reads.py` 는 `Path(__file__).resolve().parents[4]/scripts` 로 도구를 찾는다. 내 사본은 `docs` 가 작업 트리로 가는 심볼릭 링크라서, **v07 사본에서 돌린 이 둘도 v0.8 도구를 읽었다** (출력 첫 줄 `tool v0.8`). 그래서 내 "count · trace 두 판 같음" 은 v0.8 끼리의 비교였다.
- **대신 확인한 것**: Codex 저장 v0.7 출력 (`codex_w1h_v07_recheck_evidence_20261216/posix/count.stdout` · `trace.stdout`) 과 내 v0.8 출력은 판 줄 1 행만 다르다. 그래서 README §5 의 주장은 그대로 선다.
- **영향 없는 것**: 다른 스크립트 · 내 공격 스크립트는 cwd 상대 `scripts` 를 쓴다 (CLI 사례 info 의 도구 sha = v07 44 건 `fcfa559f` · v08 46 건 `62ed52e1`). 고친 사람은 `git archive` 사본 (docs 실파일) 이라 해당 없다 [추론].

## 7. 판단 뒤 읽은 README · 커밋 본문과의 차이

- ① **manifest 거부 코드** (README §7 · A-11 [코드 읽기]): `adopted_tools_not_running_tool:wave1h_tool_sha256` 이라고 적었다. 실제 CLI 에서는 `manifest:manifest_tool_mismatch` 가 나온다 (+ 도장 · t16 코드). 결론 '끼어들 길 없음' 은 다른 코드와 서버 블록의 두 겹으로 성립한다 → PA8-02.
- ② **탈압 단어** (README §2 · 도구 설명): 'v0.7 이 단어를 준 값에서는 같음' 이라고 했다. 그러나 v0.7 이 `Record` 자신의 `get` 으로 OK · NONCONVERGED 를 준 값이 v0.8 에서 MISSING 이 된다. README §3 표에 없다 → PA8-01.
- ③ **바뀌는 사례 표** (README §3): test_67 (예외 → 보통 판정) · GO → TECH 꼴은 있다. 그러나 'v0.7 보통 검사 TECH (그 형의 `__str__`) → v0.8 GO' 꼴 (B13) 은 없다 → PA8-03.
- ④ **비용** (README §6): '입구 사본 = 걸음과 같은 펼친 비용' 은 자릿수로 맞다. 빠진 것 = 최고 메모리 1.5–1.7 배 (n = 18 · 20) · 사본이 짝 그물 밖이라 `MemoryError` 가 API 밖으로 나감 (v0.7 은 짝 TECH 로 반환) · 450 MB 에서 600 s 안 반환 없음 → PA8-04.
- ⑤ **호출자 인자** (README §8): '호출자 문맥 인자 = 사본 밖' 은 적혀 있다. 그러나 '사본이 바뀌지 않은 부분의 신원을 지켜서 호출자 인자 코드가 걸음 뒤 기록을 바꿀 수 있다 (F1 · F2 · F4 = GO/OK)' 는 결과가 적혀 있지 않다. v0.7 과 같다 → PA8-05.
- ⑥ **변이** (README §4): 25/29 → 8/8 (모두 잡힘) 이라고 했다. 내 독립 37 개는 생존 2 (M31 · M32) 다. README 의 M22 (그물 전에 사유 합침) 는 내 M32 (순서 뒤집기) 와 다른 변이다 → PA8-07.
- ⑦ **README 에 없는 것**: 도움말 머리글 v0.7 (PA8-06). 반대로 README §6 에는 있고 A-11 에는 없는 것: '두 스트림 다 닫힘 = 기록 없이 rc 2' (PA8-08).
- ⑧ **README 와 같은 것**:
  - 보통이 아닌 열쇠의 dict = 들여다보지 않고 걸음이 거부 (내 그룹 G · 스스로 열쇠를 지우는 값도 호출 0 · TECH).
  - bad-root 코드 변화 (`raw_number_type` → `invalid_receipt_type` · 결속 `*_invalid`).
  - `str-scalar` 신원 두 칸.
  - CLI 바이트 같음.
  - §1 시험 수 전부.
- ⑨ **커밋 본문** (`09c033b4b` · `39a1518eb` · `7672602ca` · `def215969`): 내용이 README 와 같고, 위 ①–⑦ 과 겹치는 새 주장은 없다. `def215969` 의 'Ledger … claimed_fixed' 는 원장이라 확인하지 않았다 (쓰기 금지 범위 · 읽기도 하지 않음).
