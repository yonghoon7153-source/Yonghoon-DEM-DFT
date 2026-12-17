# 수영 3D Wave 1H 도구 v0.8 고침 증거 (12-17 · W1H-V07-RECHECK-1216 → v0.8)

- **지위**: 조수 작성 · 시험 먼저 · 표지 그대로 (`DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014` · `physics_result false` · `stage3_go false` · `three_dimensional_go false`).  14c 결과 열람 0 건 · 서버 접속 0 · 잡 제출 · 취소 0 · 새 시뮬레이션 런 0 · 네트워크 0.  **v0.8 은 대기 중인 평가에 쓰지 않는다** — 평가 = 등록 A-10 의 v0.7 CLI 그대로 · 서버 블록 바꿈 없음 (등록 A-11).
- **근거**: Codex 판정 `docs/reviews/codex_review_w1h_v07_recheck_20261216.md` (HOLD · 새 P1 1 = 직접 Python API 한정 · CLI 새 P1 0) · 증거 `docs/reviews/codex_w1h_v07_recheck_evidence_20261216/` · 처분표 `docs/reviews/rebuttal_w1h_v07_disposition_20261217.md` §4 FIX-1 · FIX-2 · DOC-1 (1저자 12-17 *"W1H 권고대로"* · 진행 기록 12-17 16:25 줄 (원문 = 그 결정을 받은 서브 세션이 대조)).
- **바탕** = `55fb4ba53` (본 가지의 처분표 반입 커밋 · 조수 임시 가지의 바탕) · 본 가지 반입 = `09c033b4b` · `39a1518eb` · `7672602ca` (cherry-pick · stable patch-id 3/3 같음 · 도구 · 시험 · 이 폴더 트리 = 조수 가지와 같음).  커밋 (제목 앞 낱말): 'Tests first: Wave 1H tool v0.8 …' → 'Wave 1H tool v0.8: …' → 'Registration 8-A A-11: …' (이 문서 · 출력 포함).  반입하면 커밋 번호가 바뀌므로 아래 sha256 으로 확인한다.
- **도구** `scripts/suyoung_3d_wave1h.py` v0.7 `fcfa559fead96bd88b6beea67652a695c54a4f2063683b0c546976b6dbe99654` → **v0.8 `62ed52e15562b1df7e56f00b5d0989cd799e8d1bcc6f183132c85d17ddb52a86`** (172 줄 더함 · 17 줄 지움) · 시험 `scripts/test_suyoung_3d_wave1h.py` v0.7 `9506ab057ea9c6d8104a5367687627c5a862f0f68ff993e4fc855aee53ccdbf6` → 시험 먼저 커밋 `c70c3559485be0f6c1c867aa7cc9f44c3529efbfb31b906a6be37d53d27bf6d6` (478 줄 더함 · 6 줄 지움 = test_67 의 바뀐 하위 사례 · 그 설명 끝 줄) → 고침 커밋 **`24a2c0872299ecc2f24f7410050a6f4c1b08d9705d5d76ab2629d09394dd4096`** (v0.7 시험 파일 기준 544 줄 더함 · 7 줄 지움 · 고침 커밋 안 = 68 줄 더함 · 3 줄 지움, 지운 3 줄 = §1 의 바꾼 검사 셋) · 계획 sha256 (`--check-w1h`) **그대로 `9854bf4d195f7fffcbca86d7cc26a94575773e0fdd1d993e56296aa791e8bd56`** (계획의 `tool_version` 칸 = v0.7 그대로 · 새 상수 `WAVE1H_PLAN_TOOL_VERSION` · 도구 자신의 판 = v0.8 · §2 마지막 행) · 사유 허용 목록 범위 17 · 코드 723 그대로 (새 코드 없음 · `outputs/*/fields.stdout` 의 `vocabulary` 줄 두 판 같음).

## 1. 시험 수 (이 컨테이너 · Python 3.13.18 · NumPy 2.5.3 · `-W default` · 스레드 변수 1)

| 도구 판 · 시험 판 | 결과 |
|---|---|
| v0.7 + 새 시험 (시험 먼저 커밋) | Ran 77 · 실패 2 · 오류 2 · 건너뜀 2 (test_67 · test_70 실패 · test_71 · test_72 오류 · 통과 71 = 그 밖의 v0.7 시험) |
| v0.7 + 최종 시험 (고침 커밋의 시험 파일) | Ran 78 · 실패 3 · 오류 2 · 건너뜀 2 (위 넷이 같은 첫 반례에서 + test_73 = 판 · 계획 핀) |
| v0.8 + 최종 시험 | Ran 78 · OK · 건너뜀 2 (42.9 s) · 경고 0 |
| v0.8 `W1H_HEAVY=1` | Ran 78 · OK (142.1 s) · 경고 0 |
| v0.8 + **v0.7 시험 파일 그대로** | Ran 74 · 실패 1 · 건너뜀 2 — 실패 = test_67 의 API 하위 사례 하나 (처분대로 바뀐 것 · §3) · CLI 에 닿는 시험 23 (원문이나 그 도우미에 `main(` · `subprocess` · `sys.executable` 이 있는 시험 = 01 22 30 34 35 36 43 44 49 50 52 55 57 58 60 63 64 65 66 68 69 + 무거운 16 · 16b) 가운데 빠른 21 통과 · 무거운 둘 = v0.7 시험 파일과 바이트 같은 시험이 위 v0.8 무거운 실행에서 통과 |
| 동결 Wave 1G 시험 | 20/20 |
| `--check-w1h` | `CHECK_W1H_OK` · `v0.8` · 생산자 핀 참 · 계획 sha256 `9854bf4d…` (v0.7 과 같음) |
| 문법 | `ast.parse(feature_version=(3, 10))` 도구 · 시험 통과 · Python 3.11.18 · 3.12.3 컴파일 통과 |
| pyflakes (도구 · 시험) | 경고 0 |

- v0.7 에서 새 시험이 실패한 이유 (각자 첫 반례 · 옳은 이유): test_70 = 공식 CLI 입력 넷 (상태 파일 넷 · run id · manifest) 의 평가기 인자에서 H1 기록만 Codex `Record` 꼴 (`__class__ = dict` 인 str 하위 형 · 조회를 진짜 dict 에 넘김 · KE `Decimal('-1e-400')`) 로 바꾼 API 호출이 GO (기대 TECH) · test_71 = `voxel_unload = _TextMap('u')` 에서 `AttributeError` (도구 2985 → 2774 → 동결 G 1080 행 · 반환 기록 없음) · test_72 = 입구 사본 함수 없음 · test_67 = 자기 비교가 실패하는 str 하위 형 (h1 `status`) 의 짝이 TECH (기대 = 같은 글의 보통 기록 판정 GO).
- 실제 Python 3.10.20 · NumPy 1.26.4 (서버 판) 실행 = **[미확인]** — 이 컨테이너에 그 해석기 · NumPy 1.26 이 없고 네트워크를 쓰지 않았다.  3.10 은 문법 (`feature_version=(3, 10)`) 만 확인했다.
- 시험 파일 정직 기록 (모듈 설명에도 있음): 시험 먼저 커밋 뒤 · 도구 고침 전에 새 시험의 검사 셋을 바꿨다 (v0.7 에서 같은 시험이 같은 첫 반례에서 실패 = 위 둘째 행) — test_67 의 바뀐 하위 사례 · test_70 의 `np.str_` 여분 칸에서 TECH 기록용 '코드만' 검사 (`_scan_public`) 를 뺌 (두 결과 모두 GO 라 수를 싣는다 · test_70 은 그 글이 결과에 없는지만 봄) · test_72 의 2**40 공유 목록 = 30 s → 5 s 안 (메모를 끈 변이에서 메모리를 지키려고).  변이 시험 보탬 = §4.

## 2. 고침 ↔ 자리 ↔ 시험 ↔ 원장 (처분표 §2 · §4)

| # | 원장 (Codex) | v0.8 자리 | 닫는 시험 |
|---|---|---|---|
| FIX-1 | `W1HKC-P101` (H7-P101 · P1 · 직접 API 한정) · 잔여로 넘어온 `W1HJC-P101` · `W1HIC-P102` · `W1HHC-P101` | 새 함수 `_normalized_record_w1h`: 실제 형 (`type()`) 으로만 순회 · 정확한 dict (열쇠가 모두 정확한 str 일 때) · list · tuple 만 들여다봄 · str 하위 형 → `str.__str__` 로 보통 `str` 사본 (그 형의 메서드 호출 0) · 그 밖 = 준 그대로 (v0.7 형 걸음이 판단) · 아래가 바뀐 컨테이너만 새로 만듦 (JSON 기록 = 같은 객체로 돌아옴) · 고리 없는 공유는 한 번만 복사 · 제 안에 든 컨테이너 = 표지 `_LOOP_MARK_W1H` → 형 걸음이 v0.7 과 같은 자리에서 `raw_number_type` · 반복 (재귀 한도 없음).  두 입구의 첫 줄 = `evaluate_w1h_refine_12c_14c` (기록 넷) · `check_reuse_binding_w1h` (봉인 t16 · 재계산 t16) — 그 뒤 모든 검사 · 소비 (`isinstance` 자리 · 동결 검사 앞 정수 검사 · 반환용 완료 분류 · 보고 전용 탈압 상태 · 시드 교차 검사) 가 그 사본을 읽음 | test_70 (record-tiny H1 · R101 · 12c · 14c t16 넷 자리 · 정수 흉내 `'0'` · `'0.9'` · `'-1e-400'` · `downsample_used '1.9'` = `int()` 호출 0 · 12c 결속: 재계산 · 봉인 쪽 C1R = 흉내 글 · 재계산 · 봉인 통째 = 흉내 글 · `bytes_after` 정수 흉내 · 대조: 보통 dict · `np.str_` 상태 · 여분 칸) · test_72 (사본 자체: 메서드 호출 0 · 신원 · 공유 · 고리 다섯 꼴 = v0.7 걸음과 같은 오류 목록 · 글 아닌 열쇠 · str 하위 형 열쇠 = 해시 호출 0 · 20 만 겹 · 2**40 공유) · test_67 (바뀐 하위 사례) |
| FIX-2 | `W1HKC-P201` (H7-P201 · P2) · 잔여 `W1HJC-P201` | 최상위 = `issubclass(type(x), dict)` (`__class__` 조회 0 · `_eval_pair_w1h` · `check_reuse_binding_w1h`) · `_unload_fv_status_w1h` = 동결 분류기에 보통 dict 또는 `None` 만 (v0.7 이 단어를 준 값에서는 단어 같음: 보통 dict → 그 단어 · 보통이 아닌 dict · 형 거부 값 → `{}` 의 단어 (UNKNOWN) · 그 밖 → `None` 의 단어 (MISSING) · ⛔ 12-17 사전 공격 정정 `W1HLP-P301`: v0.7 이 그 형 자신의 `get` 으로 단어 (OK · NONCONVERGED) 를 준 흉내 값 (`Record` 꼴) 은 v0.8 에서 MISSING — '단어 같음' 은 보통 값에만 · 판정은 두 판 GO (탈압 = 보고 전용) · 도구 설명 (`_unload_fv_status_w1h`) 의 같은 문장은 도구 sha256 을 지키려고 고치지 않음) · 평가기는 탈압 상태를 판정 합치기 전에 읽고, 동결 분류기가 그래도 예외면 그 팔의 짝 = `TECH_ERROR` (`unhandled_eval_exception:<형>` · CLI 와 같은 코드 · 짝이 먼저 실패했으면 짝의 것 유지) · 반환 기록 있음 | test_71 (unload-map · 분류기 예외 주입 · v0.7 짝 그물 유지 · 짝 + 탈압 둘 다 예외 · bad-root 평가기 둘 · 결속 둘 = 조회 0 · 탈압 함수 직접 12 꼴 = 분류기가 받는 형은 dict · None 뿐) |
| DOC-1 | `W1HKC-P301` (H7-P301 · P3) · `W1HKC-P302` (H7-P302 · P3) | 도구 설명 (v0.8 절) · 형 걸음 주석 · 이 문서 §6 · 등록 A-11 · v0.7 증거 README §2 FIX-2 행의 비용 문장에 ⛔ 정정 표지 (원문 그대로 둠) | — (비용: test_72 의 시간 상한) |
| 계획 | 처분표 §4 '계획 해시 그대로' | `WAVE1H_PLAN_TOOL_VERSION = "v0.7"` (계획의 `tool_version` 칸) · 도구 판 `WAVE1H_TOOL_VERSION = "v0.8"` (실행 표지 · 기록 · 콘솔) · 계획 스키마 그대로 | test_73 |

## 3. 사례 — v0.7 ↔ v0.8 (직접 API · 출력 = `outputs/` 와 `cases/`)

`cases/probe_cases.py` = test_70 · test_71 의 하위 사례를 단언 없이 끝까지 돌려 결과를 찍는 스크립트 (두 트리의 `scripts/` 에서 `python3 -B <이 파일> <트리>` · 도우미가 v0.8 시험 파일에 있어 v0.7 트리 = v0.7 도구 + 고침 커밋의 시험 파일) · `cases/v07.txt` · `cases/v08.txt` = 그 출력 그대로 (32 줄씩).  '상태 파일' = 평가기가 확인한 14c · 12c 상태 파일 수 (fields `file_count` · 스크립트 `npz`).

| 사례 | v0.7 | v0.8 | 같은 JSON 의 CLI (두 판 같음) |
|---|---|---|---|
| `record-tiny` — H1 기록 = `Record` (str 하위 형 · 조회 = 진짜 dict · KE `Decimal('-1e-400')`) (fields · 스크립트) | **GO/GO · FULL** · 상태 파일 4 · 수 공개 · 완료 분류 h1 TECH | TECH `s101:invalid_receipt_type` · `PARTIAL_NPZ_NOT_CHECKED` · 상태 파일 2 · 수 비공개 = 보통 글 `"carrier"` 와 같음 | `source---h1-receipt` (파일의 KE 원문 `-1e-400`) = rc 2 (`s101:invalid_receipt_type` 포함) |
| 같은 꼴 R101 (스크립트) | **GO/GO · FULL** · 상태 파일 4 | 위와 같은 TECH = 보통 글과 같음 | — |
| t16 자리 넷 (H1 · H2 의 14c t16 · R101 · R202 의 12c t16) = `Record` (스크립트) | **넷 다 GO/GO · FULL** | 넷 다 TECH = 보통 글 `"carrier"` 와 같음 (예: H1 = `s101_14c:window_rule:missing_tau2_geom16` · `t16_not_a_registered_w1h_run` · `t16_invalid`) | — |
| `text-as-int` `TextCount('0')` · `count-fraction` `ReadCount('0.9')` · `count-tiny` `ReadCount('-1e-400')` (`nonfinite_count`) | **GO/GO** · `int()` 0 · 4 · 4 번 | TECH `s101_14c:invalid_type` · `int()` 0 번 | `cli-count-text` · `cli-count-frac` = `s101_14c:invalid_type` rc 2 |
| `ratio` `ReadCount('1.9')` (`voxel_load.downsample_used`) | **GO/GO** · `int()` 2 번 | TECH `s101_14c:voxel_downsample_not_1` · 0 번 | `cli-ratio` = 같은 코드 rc 2 |
| 12c 결속 — 재계산 C1R = `TextMap` (`text-as-record` · EXACT_FULL_F64 · `rel_tau2_raw` 1e-400) · 봉인 C1R = `TextMap` · 재계산 통째 · 봉인 통째 = `Record` · `bytes_after` = `TextCount` (nested · 스크립트) | **다섯 다 OK** | TECH `c1r_missing` · `c1r_missing` · `recomputed_t16_missing_or_invalid` · `sealed_t16_invalid` · `recomputed:t16_input_npz_bytes_after_differs` (모두 보통 글과 같음) | `source---r101-recomputed-t16` (파일의 원문 `1e-400`) = `s101_12c:recomputed_t16:raw_number_underflow` rc 2 |
| `unload-map` — `voxel_unload = TextMap('u')` | **`AttributeError`** (도구 2985 → 2774 → G 1080 · 반환 기록 없음) | GO/GO · 기록 돌아옴 · 탈압 h1 `UNLOAD_FV_MISSING_REPORT_ONLY` (보고 전용) = 보통 글 `"u"` 와 같음 | `cli-map` = GO/GO rc 0 |
| 동결 탈압 분류기가 H1 에서 예외 (주입 · 스크립트 · test_71) | **`RuntimeError` 가 평가기 밖으로** · 기록 없음 | s101 TECH `unhandled_eval_exception:RuntimeError` · `PARTIAL_NPZ_NOT_CHECKED` · s202 사유 없음 · 기록 돌아옴 | — |
| `bad-root` — 최상위 = `__class__` 속성이 dict 를 말하는 객체 (H1 · R101 · 결속 두 쪽) | TECH `s101_14c:raw_number_type` · `s101_12c:raw_number_type` · `recomputed:raw_number_type:` · `sealed:raw_number_type:` · `__class__` 조회 1 씩 | TECH `s101:invalid_receipt_type` (평가기 둘 = 최상위가 dict 가 아닐 때의 v0.7 코드) · `recomputed_t16_missing_or_invalid` · `sealed_t16_invalid` · 조회 0 | — |
| 자기 비교가 실패하는 str 하위 형 (test_67 · h1 `status` / r202 `pack_sha256`) | 그 짝 TECH `unhandled_eval_exception:RuntimeError` (v0.7 시험 파일의 단언) | 보통 기록과 같은 판정 — 그 형의 비교를 부르지 않음 (처분대로 바뀐 것 · v0.7 시험 파일의 그 단언만 v0.8 에서 실패) | — |
| 제 글 메서드 (`__str__` · `__format__` · `__repr__`) 가 `"OTHER"` 를 주는 str 하위 형 · 글자는 맞음 (`name` · `pack_sha256` · 12-17 사전 공격 B13 · `W1HLP-P303`) | TECH `s101_14c:arm_role_name_mismatch` (그 형의 `__str__` 호출 1) | **GO/GO · 숫자 공개** (호출 0) = 같은 글자의 보통 기록과 같음 | 같은 글자의 JSON = 같은 판정 (CLI 에는 str 하위 형이 없다) |
| `api.py` `str-scalar` (`np.str_('CANARY')` 여분 칸) | GO/GO · FULL · 상태 파일 4 · `mechanical_h1` · `completion_h1` = 참 | GO/GO · FULL · 상태 파일 4 · 두 칸 = 거짓 | — |
| 대조 — fields `ok` · `count-one` · `count-string` · `count-np-str` · `unload-text` · `unload-np` · `negative` · `tuple` · `tuple-extra` · CLI 일곱 · 원천 둘 / nested `zero` · `tiny` · `tuple` · 걸음 일곱 / `api.py` 나머지 21 줄 / 스크립트 `control` · 보통 글 · `np.str_` 상태 · `unload-text` · 결속 대조 | — | 두 판 같음 | — |

- `api.py` 의 두 칸은 '평가기에 준 바로 그 객체를 H1 검사 · 완료 분류가 받았나' (신원) 를 묻는다 — v0.8 은 str 하위 형이 든 기록을 사본으로 읽으므로 거짓이 된다.  판정 · 범위 · 상태 파일 수는 같다.
- 정직한 기록 (JSON 꼴 · str 하위 형 없음) 은 입구 사본이 같은 객체를 돌려준다 (test_70 대조 = H1 기계 검사가 준 객체를 받음 · test_72 = 공식 입력 넷 신원 같음).

## 4. 변이 시험 (새 검사 하나씩 끄기 · 리포 밖 거울 사본 · 매번 새 사본 · 빠른 시험 전체 · `mutation/`)

- 1 회 (고침 첫 판의 시험 · 변이 29 = M01–M29): **25 잡힘**.  못 잡은 4 = M03 봉인 t16 쪽 사본 끔 · M11 열쇠 확인을 `isinstance` 로 · M21 짝 실패 위에 탈압 실패를 덮어씀 · M26 계획 `tool_version` = 도구 판.  → 'mutation-test addition' (test_70: 봉인 t16 의 C1R = 흉내 글 · 14c · 12c t16 을 R101 · R202 · H2 자리에서도 / test_71: 짝과 탈압이 둘 다 예외 → 짝의 예외 유지 / test_72: str 하위 형 열쇠 = 그대로 · 해시 호출 0 / test_73: 계획 해시 · 판 핀).
- 2 회 (최종 시험 · 남은 4 + 새 4 = M30–M33 기록 하나씩 사본 끔): **8/8 잡힘**.  1 회에 잡힌 25 는 다시 돌리지 않았다 — 최종 시험은 1 회 시험에 보탠 것뿐이라 잡은 검사가 그대로 있다 [추론].  두 회차 모두 변이 없는 기준 (M00) = Ran 78 OK.

| 변이 | 잡은 시험 |
|---|---|
| M01 평가기 입구 사본 끔 | test_67 · test_70 |
| M02 결속 사본 둘 다 끔 · M04 재계산 쪽만 끔 · M03 봉인 쪽만 끔 (2 회) | test_70 |
| M05 str 하위 형을 그대로 둠 | test_67 · test_70 · test_72 |
| M06 `str()` 로 복사 (그 형의 `__str__` 호출) | test_72 |
| M07 바뀐 것이 없어도 새로 만듦 (신원 깨짐) | test_62 · test_66 · test_67 · test_70 · test_71 · test_72 |
| M08 메모 저장 끔 · M29 메모 조회 끔 · M09 고리 = 원본 그대로 · M12 고리 사본도 메모 · M13 고리 표지 전파 끔 · M10 글 아닌 열쇠 dict 도 들여다봄 · M11 열쇠 확인 `isinstance` (2 회) · M27 tuple 안 들여다봄 · M28 list 안 들여다봄 | test_72 |
| M14 짝 최상위 `isinstance` · M15 결속 최상위 `isinstance` · M16 탈압 함수 v0.7 꼴 · M17 `type(vu) is dict` 갈래 끔 · M18 거부 갈래 끔 · M19 그물 = `ZeroDivisionError` 만 · M20 그물이 짝을 TECH 로 안 함 · M22 탈압 그물 전에 사유 합침 · M21 짝 실패 덮어씀 (2 회) | test_71 |
| M23 짝 최상위를 14c 만 봄 | test_70 · test_71 |
| M24 h1 · h2 만 사본 | test_67 |
| M25 r101 · r202 만 사본 · M31 h1 만 끔 · M32 r202 만 끔 (2 회) | test_67 · test_70 |
| M30 r101 만 끔 · M33 h2 만 끔 (2 회) | test_70 |
| M26 계획 `tool_version` = 도구 판 (2 회) | test_73 |

## 5. CLI 경로 바이트 대조 (v0.7 ↔ v0.8 · 출력 = `outputs/v07/` · `outputs/v08/` · 차이 = `outputs/diff_v07_v08.txt`)

명령 = `run_evidence.sh <트리> <출력 폴더> <판 낱말>` — Codex 판정문 '실행과 증거' 의 명령록을 판마다 그 판의 트리 (리포 밖 `git archive` 사본 · v0.7 = 처분표 반입 커밋 · v0.8 = 고침 커밋 · 두 트리의 차이 = 도구 · 시험 파일 둘뿐) 뿌리에서 · `PYTHONDONTWRITEBYTECODE=1` · `OMP_NUM_THREADS` · `OPENBLAS_NUM_THREADS` · `MKL_NUM_THREADS` = 1 · `W1H_HEAVY` · `PYTHONUNBUFFERED` 뺌 · `python3 -B -W default`.  두 판 모두 rc 0 (16/16) · stderr 0 바이트.

| 스크립트 | 줄 | v0.7 ↔ v0.8 | 다른 줄 |
|---|---|---|---|
| `--check-w1h` | 25 | 판 · sha 줄만 | `tool_version` v0.7 → v0.8 · `wave1h_tool_sha256` `fcfa559f…` → `62ed52e1…` (계획 sha256 같음) |
| Codex v0.6 `cli.py` | 28 | **바이트 같음** | — |
| Codex v0.7 `pipes.py` (보통 · 닫힘 · 끊김 · 가득 찬 비차단 × 버퍼 · `-u`) | 46 | **바이트 같음** | — |
| Codex v0.5 `numeric_cases.py` | 42 | **바이트 같음** | — |
| Codex v0.5 `streams.py` | 24 | **바이트 같음** | — |
| Codex v0.5 `prior.py probe` | 113 | **바이트 같음** | — |
| Codex v0.5 `prior.py` → `boundary` (사본: `v0.5` → 그 판 낱말 · 리포 밖) | 51 | **바이트 같음** | — |
| 12-15 재확인 `verify.py` | 27 | **바이트 같음** | — |
| Codex v0.5 `binding.py` | 28 | 판 줄만 | 1 행 |
| Codex v0.5 `compare.py` | 13 | 판 줄만 | 1 행 |
| v0.5 증거 `count_boundaries.py` | 15 | 판 줄만 | 1 행 (경계 토큰 · 받아들인 뒤집힘 0 그대로) |
| v0.5 증거 `trace_gate_reads.py` | 231 | 판 줄만 | 1 행 (판정 함수가 읽는 수 경로 · 읽는 함수 그대로) |
| Codex v0.6 `api.py` (직접 API) | 23 | 판 줄 + 1 줄 | `str-scalar` 의 신원 두 칸 (§3) |
| Codex v0.7 `fields.py` (직접 API + CLI) | 27 | 판 줄 + API 7 줄 | `text-as-int` · `count-fraction` · `count-tiny` · `ratio` · `unload-map` · `bad-root` · `record-tiny` (§3) · 어휘 줄 · API 대조 9 줄 · CLI 7 줄 · 원천 2 줄 같음 |
| Codex v0.7 `nested.py` (직접 API) | 12 / 5 | 판 줄 + 1 줄 | `text-as-record` OK → TECH · 원본의 걸음 부분은 판이 `v0.7` 일 때만 돈다 → 사본 `nested_walk` (그 판 낱말 · 리포 밖) 으로 두 판 12 줄 대조 = 걸음 7 줄 같음 |
| 공식 시험 (v0.7 시험 파일 그대로 · §1) | — | CLI 에 닿는 23 시험 통과 | 실패 1 = test_67 API 하위 사례 |

- **결론**: CLI 경로 (JSON 파일 · 하위 프로세스 · 콘솔 스트림) 의 출력은 판 · sha 줄 말고 **바이트 같다**.  다른 줄은 모두 직접 API (Python 객체를 넘기는) 사례다.
- 바탕 재현: 이 컨테이너의 v0.7 출력은 같은 이름의 Codex 저장 출력 14 개 (`codex_w1h_v07_recheck_evidence_20261216/posix/`) 와 바이트 같다 — 다른 줄 = `api.py` · `binding.py` 의 해석기 · NumPy 판 줄 (3.13.18 · 2.5.3 ↔ 3.12.3 · 2.5.5) 뿐 · `verify.py` 출력 = Codex `legacy.stdout`.

## 6. DOC-1 — 지원 범위 · 비용 문장 (Codex H7-P301 · H7-P302)

- **콘솔 지원 범위** (P301): 닫힌 표준 스트림과 읽는 쪽이 끊긴 파이프 (버퍼 · `-u` 모두) 그리고 버퍼 모드의 가득 찬 비차단 파이프 = 쓰기 실패가 고정 기록 (`OUTPUT_WRITE_FAILED`) · rc 2 (두 스트림이 다 닫히면 기록 없이 rc 2).  `python -u` 로 읽는 쪽이 열린 채 가득 찬 **비차단** 파이프 = 지원 밖 — 도움말 · `--check-w1h` 가 0 바이트로 rc 0, 사용법 오류가 기록 없이 rc 2 로 끝날 수 있다 (`outputs/v08/pipes.stdout` 끝 6 줄 = 버퍼 셋 · `-u` 셋 · v0.7 과 같음) → 호출자는 rc 와 함께 **완전한 JSON 기록이 왔는지**도 본다.  출력 경로 실패 = `outputs/v08/streams.stdout`.  도구 설명의 같은 문장에 적힌 단말 = 이번에 돌리지 않았다 [미확인].
- **형 걸음 비용** (P302): 걸음은 현재 경로의 컨테이너만 기억하므로 n 개 경로로 닿는 컨테이너는 n 번 걷는다 — 비용은 **공유를 펼친 입력 크기와 만든 오류 경로 글 총길이에 비례** (고유 객체 수에 선형이 아님 · JSON 기록에는 공유가 없다).  v0.8 입구 사본은 고리 없는 공유를 한 번만 복사하고, 고리가 든 부분만 경로마다 다시 만든다 (걸음과 같은 펼친 비용) — 걸음 자체는 v0.7 그대로 (처분 = 문장만).  이 컨테이너에서 한 번 잼: 20 만 겹 중첩 사본 0.39 s · 2**40 공유 목록 사본 0.01 s.  ⛔ 12-17 사전 공격 (`W1HLP-P304`): 고리가 든 공유 기록 (n = 18 · 20) 에서 v0.8 최고 RSS = v0.7 의 1.5–1.7 배 (284 / 188 MB · 960 / 575 MB) · 시간 1.1–1.6 배 · 주소 공간 제한 300 MB = v0.7 은 짝 TECH 기록을 돌려주고 v0.8 은 `MemoryError` 가 평가기 밖으로 · 450 MB = v0.8 이 600 s 안에 돌려주지 않음 (원인 [미확인]) — 직접 API 만 (JSON 에는 공유가 없다).
- v0.7 증거 README §2 FIX-2 행의 '기록 들여다보기 = 기록 크기에 선형' 에 ⛔ 정정 표지를 붙였다.
- ⛔ 12-17 Codex W1H-V08-RECHECK-1217 잔여 (`W1HKC-P302` · P3): 위 **형 걸음 비용** 문장은 출력에서 사라지는 선행 빈 키의 경로 비용을 빠뜨렸다 (Codex 직접 재현: 빈 키를 앞에 둔 깊이 0/256 · 경로 글 658 자와 오류 목록은 같은데 연결 방문 256 → 65,792 회).  바른 문장 = 비용은 **공유를 펼친 입력과, 각 오류 경로에서 선행 빈 키를 지우기 전까지 거친 구성 요소 · 문자열 길이의 합**에 비례.  위 원문은 그대로 둔다.  도구 v0.8 설명의 같은 문장도 그대로다 (v0.8 핀을 바꾸지 않음 · 평가에 쓰지 않음 · 다음 판에서 고침).  처분 = `docs/reviews/rebuttal_w1h_v08_disposition_20261217.md` · 1저자 12-17 Q2.

## 7. 지문 · 잠긴 파일 · 바뀐 파일

- 도구 v0.8 `62ed52e15562b1df7e56f00b5d0989cd799e8d1bcc6f183132c85d17ddb52a86` · 시험 `24a2c0872299ecc2f24f7410050a6f4c1b08d9705d5d76ab2629d09394dd4096` · 계획 `9854bf4d195f7fffcbca86d7cc26a94575773e0fdd1d993e56296aa791e8bd56` (v0.7 과 같음).
- **Wave 1H 관련 변경은 도구와 시험뿐이며 잠긴 생산자와 동결 1G 는 동일하다**: `suyoung_3d_am_benchmark.py` `76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de` · `suyoung_3d_stage4_dev.py` `3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22` · `additives.py` `e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a` · `suyoung_3d_wave1g.py` `2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a` = 바탕과 sha256 같음.
- 바뀐 파일 (바탕부터) = 도구 · 시험 · 등록 (A-11 한 문단) · v0.7 증거 README (⛔ 표지 두 곳) · 이 폴더 (README · `run_evidence.sh` · `outputs/` · `cases/` · `mutation/`).  `docs/data/` 변경 0 · 서버 블록 파일 (`v07_fix_evidence_20261216/server_block/`) 변경 0.
- v0.8 의 CLI 로는 A-10 의 v0.7 manifest 를 쓸 수 없다 (⛔ 12-17 사전 공격 정정 `W1HLP-P302` — 직접 돌리면 rc 2 · `manifest:manifest_tool_mismatch` (세부 `manifest:manifest_tool_mismatch:suyoung_3d_wave1h.py`) · 처음 적은 `adopted_tools_not_running_tool:wave1h_tool_sha256` (도구 1740 행) 은 직접 API 가 다른 집합을 줄 때만 걸리고 CLI 에서는 0 건 (`verify_manifest_w1h` 가 오류일 때 살아 있는 지문을 돌려주기 때문) · 서버 블록 1 도 `sha256sum -c` 와 `tool_version` 확인으로 따로 막음) — v0.8 이 대기 중인 평가에 끼어들 길이 없다 (서버에서 확인 안 함).

## 8. 남긴 것 · 한계

- **`W1HKC-P202` · `P203`** (H7-P202 · H7-P203 · P2) = 알려진 한계 그대로 — fix1 잡 검사 (블록 2 · 3) 가 서로 다른 조회의 어긋남 · 등록 이름의 배열 꼴 ID · 목록 밖 이름을 못 봄.  평가 제출 (블록 4) 은 그 검사를 쓰지 않는다 (처분표 §3).  서버 블록 파일은 바꾸지 않았다.
- **입구는 둘뿐**: `evaluate_w1h_refine_12c_14c` · `check_reuse_binding_w1h` 만 사본을 만든다.  안쪽 도우미를 직접 부르면 (`assemble_eval_input_w1h` · `validate_w1h_new_arm_receipt` · `_eval_pair_w1h` · `raw_number_errors_w1h` 등) 인자를 준 그대로 읽는다.  조립기 `assemble_eval_input_w1h` 는 `isinstance` · `copy.deepcopy` 로 읽고 원점 패리티를 붙인다 — 그 산출은 평가기에 들어갈 때 입구 사본을 지나고, 원점 패리티는 동결 G 가 검증 때 `offsets[0]` · `voxel_load` 로 따로 다시 세어 판정한다 (G 1880–1886 행) [코드 읽기].
- **호출자 문맥 인자** (`reuse_binding` · `reuse_inputs` · `input_errors` · `adopted_tools` · `run_id` · 경로 · `detail_sink`) = 기록이 아니므로 사본 밖 (v0.7 그대로).
- **str 하위 형 = 두 입구에서 보통 글 사본** — A-10 ('str 하위 형 포함 · 그 비교 · 해시는 그 형의 것') 과 v0.7 증거 README §10 첫 항 ('그 형이 고친 비교 · 해시 · 글 메서드는 그 형의 것') 은 두 입구에서는 더 이상 맞지 않는다 (⛔ 표지 · 등록 A-11).  CLI 는 JSON 이라 원래 str 하위 형이 없다.
- **보통이 아닌 열쇠의 dict** = 들여다보지 않고 준 그대로 (다시 만들면 그 열쇠의 해시를 부름) → 형 걸음이 v0.7 처럼 `<key>` 로 거부한다.  그 안의 str 하위 형 값은 사본이 되지 않지만 그 기록은 거부된다.
- **`unload-map` = TECH 가 아니라 GO** — 같은 JSON (`"voxel_unload": "u"`) 의 CLI 와 같은 판정 (탈압 상태는 보고 전용) · 처분표 FIX-2 의 `TECH_ERROR` 는 동결 검사가 예외일 때 (주입 · test_71).  **`bad-root` 의 코드** = `raw_number_type` → `s101:invalid_receipt_type` (평가기) · `recomputed_t16_missing_or_invalid` / `sealed_t16_invalid` (결속) — 최상위가 dict 가 아닐 때의 v0.7 코드 · 조회 0.
- **계획 `tool_version` = v0.7** — 계획 해시를 지키려고 계획 칸만 v0.7 로 둠 (v0.7 은 판 낱말과 계획 스키마를 둘 다 올렸고 그 결과가 `9854bf4d…`).  판 낱말을 계획에도 올리면 해시가 바뀐다 — 다르게 읽어야 하면 1저자 결정 [열린 질문].
- 실제 Python 3.10.20 · NumPy 1.26.4 = [미확인] (§1) · 무거운 시험 = 3.13.18 에서 한 번.

### 8-1. 12-17 독립 사전 공격 (조수 · Codex 아님 · 고친 사람 설명은 판단 뒤 읽음)

- 증거 = `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v08_fix_evidence_20261217/preattack_20261217/REPORT.md` (스크립트 · 출력 같은 폴더).  결론 = CLI 경로 새 P1 0 · 직접 API 새 P1 0 · 새 P2 0 · P3 8 (`W1HLP-P301`–`P308`) · CLI 44 사례 = v0.7 과 판 · sha 줄 말고 바이트 같음 (rc · stdout · stderr · out.json · detail.json) · 독립 변이 37 중 35 잡힘 · 숫자 대조 = §1 · §5 · §7 의 sha256 · 줄 수 · 시험 수 같음 (틀린 주장 = 아래 정정 둘 · `W1HLP-P301` · `P302`).
- 고친 문서 (12-17 · 이 판): `W1HLP-P301` (§2 FIX-2 행 ⛔) · `P302` (§7 ⛔ · 등록 A-11) · `P303` (§3 표 한 행 · A-11) · `P304` (§6 ⛔ · A-11 한정) · `P305` (아래 · A-11 한정) · `P308` (A-11 DOC-1 ①).
- **입구 사본은 스냅숏이 아니다** (`W1HLP-P305` · v0.7 과 같음): 바뀌지 않은 부분은 원본 그 객체 — 호출자 문맥 인자의 코드 (npz 경로의 `__fspath__` · `adopted_tools` dict 하위 형의 `.get`) 가 검사 뒤 기록을 바꾸면 GO · OK 가 날 수 있다 (같은 값을 처음부터 주면 TECH) · 호출자 인자 = 기록 아님 (범위 밖) · 다른 스레드도 같은 부류 [추론].
- **입구 사본은 짝 그물 밖** (`W1HLP-P304`): §6 의 메모리 사례 · 알려진 한계 (고칠지 = Codex 판정 뒤).
- **`--help` 머리글 = `… tool — v0.7`** (`W1HLP-P306`): 도구 판은 v0.8 · 도움말 바이트를 v0.7 과 같게 둔 것으로 보임 [추정] · 알려진 한계.
- **시험이 못 잡는 변이 둘** (`W1HLP-P307`): M31 (탈압 그물의 짝 실패 기록에서 `reuse_binding_status` · 동결 분류기는 보통 dict · None 에서 예외를 낼 수 없어 패치 없이는 닿지 않음) · M32 (두 시드 다 TECH 일 때 사유 순서 — CLI 바이트 대조로는 잡힘) · 알려진 한계.
- **기존 관찰 (v0.7 과 같음 · 이번 diff 밖)**: CLI 에서 dict 자리 (`voxel_load`) 에 JSON 글 = `s101:unhandled_eval_exception:AttributeError` (형 코드 아님) · 900 · 5000 겹 중첩 = 기록 전체 `unhandled_eval_exception:RecursionError` · v0.8 RUN_TAU2_16 을 대기 런과 같은 `--out` 으로 잘못 돌리면 남는 `<out>.refused.json` 때문에 v0.7 EVAL 이 `refusal_record_beside_input` 로 멈춤 (닫힌 쪽 · v0.8 은 서버에 없음) [추론].
