# REIL-C4ENV-REBUILD-v4 독립 정적 대조 기록 (대상 커밋 `90a915c87419289774d5a79e3773c11f6db5f4b6`)

## 1. 대상 파일 식별 및 무결성 대조

| 경로 | 바이트 | 줄 | SHA-256 | 비고 |
|---|---:|---:|---|---|
| `bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v4_20261221.md` | 35,622 | 177 | `b1e7cf18ae4493dda88d78ef24119508f5d9ce6c407bfbdf3038f423f0543634` | §195 기록 일치 |
| `bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v3_20261216.md` | 30,419 | 143 | `c4581723faca5cce6a5a3ff8df74126867c29d95f784e885966dae51d5f9b6c2` | 보호 파일 일치 |
| `bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v2_20261215.md` | 8,072 | 54 | `5ac9a109141053bfcaa6fc480edce322328d6f030cfba6592a58e0119d894640` | 보호 파일 일치 |
| `bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v1_20261215.md` | 61,931 | 424 | `eff01804d9f069e62e3e5e476f47e45bceb1e0439efb8b39ade548cd3a477de7` | 보호 파일 일치 |
| `bms-balancing/scripts/reil_c4_env_rebuild_run.py` | 152,222 | 1934 | `e6a43431959192dd02c75ef14caac45d5ea5816646b2a289110230fcf5da87a4` | v4 §C · §E-2 일치 |
| `bms-balancing/scripts/reil_c4_env_rebuild_harness.py` | 27,297 | 435 | `c9e7219eafce5a86438995e531ed07f3db2266ef072994624dfac2487499a528` | v4 §C · §E-2 일치 |
| `bms-balancing/scripts/reil_c4_env_reseal_check.py` (K) | 35,438 | 583 | `b7458055261fe0f67df9a95957dc30c85264abe73465f7bb027f57e59735e787` | 무수정 · AST env 0 |
| `bms-balancing/scripts/reil_c6_profile.py` (Pf) | 15,915 | 260 | `408afc4bb5eb1069583b955e0eb6215bf48dd9259ad474c230549d1b3642df5d` | 무수정 · AST env 0 |
| `bms-balancing/scripts/reil_c4a_env_gate.py` (G) | 21,268 | 450 | `ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9` | 무수정 · AST env 0 |
| `degradation-degeneracy/tools/env_profile.py` | 22,333 | 417 | `83b0d8365d039d75050d087fe980ad7b64818686b699e5d06da1c0ad63148563` | 무수정 · AST env 0 |

## 2. 보호 목록 · diff · 울타리 · 11월 RECORD 독립 대조

- **`protected_trees`**: **19 / 19** 일치 (불일치 `0`).
- **`protected_files`**: **17 / 17** 일치 (불일치 `0`).
- **기존 보호 경로 diff (`f66aa5dd..90a915c8` 및 `b447eb7e..90a915c8`)**: **`0`건**.
- **v3(`b447eb7e`) 대비 diff 바이트 일치**:
  - `rebuild_run_vs_v3.diff`: `78,702` B · sha256 `d6494e204453a563a15006495a1117a518bc29170f76a2b5d3a3bd0937c60329` · `+478 −127` (머리 포함) · `exact_byte_match = true`.
  - `rebuild_harness_vs_v3.diff`: `8,890` B · sha256 `ec135cb20f38379fb63c3db11f79a7e1d9e1f1d943a59beafc8751f6a240fd92` · `+30 −5` (머리 포함) · `exact_byte_match = true`.
- **원장 승인 울타리 문자열 (`A13`)**: 정확 일치 줄 `0` · 부분 문자열 `0` · `git log -S` 커밋 `[]` (`0`건).
- **`.gitattributes` v4 `-text` 규칙**: `evidence/reil_c4_env_rebuild_selftest_v4_20261221/**`, `evidence/reil_c4_env_rebuild_send_v4_20261221/**`, `reviews/review_reil_c4_env_rebuild_v4_20261221/**` 모두 존재.
- **11월 보존 34 RECORD(`NE/09_records` + `NE/09_test_tool_records`) ↔ S9e (`CE-B4`) 대조**:
  - 총 `34` 파일 · `13,398` 줄 · 열 오류 `0` · 해시 없는 줄 **`5,741`** = 자기 `RECORD` 줄 `34` + `.pyc` `5,707` · 그 밖 `0` · 영역 밖/비정상 경로 **`0`**.
- **11월 `00_bundled_check.json` ↔ `CF-IF1` 대조**:
  - `pip-24.0-py3-none-any.whl`: `equals_october_sha256 = false` · sha256 `9c51d6ade96c424e64356a9337fe15be2cce412b3ddb962f3efb61f63001d118` · `pip/_vendor/certifi/cacert.pem` 1행 `declared = true`.
  - `setuptools-79.0.1-py3-none-any.whl`: `equals_october_sha256 = true` · sha256 `e147c0549f27767ba362f9da434eab9c5dc0045d5304feb602a0af001089fc51`.
- **`v4 §E-2` 승인 블록 템플릿 검증**: 11키 일치 · `request` 2키 일치 · `request.path` = `request_rel` · 6개 고정 sha256 전부 일치 · `approved_target` 문안 일치 · 비밀값 패턴 히트 `0`.
- **게시 앞 60 s 수학 (`CF-IF2`)**: `update_ref_timeout_s` (10) + 3 × `post_publish_timeout_s` (45) + `du_reserve_s` (3) + `write_reserve_s` (2) = **60 s** = `harness_limits["run"]` (1,860) − `total_s` (1,800). 시작 지연 `δ`에 대해 `harness_left = runner_total_left + (60 − δ)`이므로 `δ ≤ 10 s`면 실행기 10 s 검사가 먼저 걸리고, `δ > 10 s`일 때만 `deadline_guard`가 게시 전(`게시 0`)에 멈춘다.

## 3. 합성 시험 · 변이 증명 독립 재계수 (`evidence/reil_c4_env_rebuild_selftest_v4_20261221/`)

- **폴더 무결성**: 추적 파일 **`77 / 77`** · 합계 `1,280,285` B · 링크 `0` · README §15 표 전수 대조 **38/38 주 세션 + 38/38 하위 작업 + README = 77/77 일치**.
- **하위 작업 ↔ 주 세션 판정 일치 (`5 / 5`)**:
  - `red_repro_v3` vs `main_red_repro_v3`: `0 / 25` PASS (25 FAIL · `exact_status_match = true`)
  - `green_repro_new` vs `main_green_repro_new`: `25 / 25` PASS (`exact_status_match = true`)
  - `red_ms_prev` vs `main_red_ms_prev`: `2 / 9` PASS (7 FAIL · 대조 2 PASS · `exact_status_match = true`)
  - `red_ms4_prev` vs `main_red_ms4_prev`: `2 / 6` 선택 ID PASS (4 FAIL · 대조 2 PASS · 출력 16줄 `exact_status_match = true`)
  - `selftest_runner` vs `main_selftest_runner`: `228 / 228` PASS (`exact_status_match = true`)
- **변이 증명 3조각 요약 JSON 독립 재계수**:
  - 조각 1 (`quick=false`): 변이 `78` · 잡힘 `78` · 기대 `110` (`110` FAIL + `0` UNREACHED) · 덤 변이 `17` (사례 `574`) · 대조군 `RM0` `228/228` (`rc=0`)
  - 조각 2 (`quick=false`): 변이 `78` · 잡힘 `78` · 기대 `161` (`161` FAIL + `0` UNREACHED) · 덤 변이 `20` (사례 `253`) · 대조군 `RM0` `228/228` (`rc=0`)
  - 조각 3 (`quick=false`): 변이 `76` · 잡힘 `76` · 기대 `117` (`117` FAIL + `0` UNREACHED) · 덤 변이 `14` (사례 `328`) · 대조군 `RM0` `228/228` (`rc=0`)
  - **합계**: 변이 **`232`** (고유 `232`) · 잡힘 **`232/232`** · 기대 **`388 = 388 FAIL + 0 UNREACHED + 0 그 밖`** · 대조군 **`3 / 3`** · 덤 변이 **`51`** (사례 **`1155`**, UNREACHED **`0`**) · 예외 `0` · 표지 `0` · stderr `0` B.
- **주 세션 기록 11개 `.meta.txt` 저장소 불변 대조**: **11 / 11** 모두 `repo_head == repo_head_end` (`bd7bb83971e4f75627bafb0161229fd8c8864469`), `repo_start == repo_end` (`.git/index sha256 9158929df8ee5fc19a69a985036045bd87aefb2f5522b14f5cd3223e5cf9dd78 · status 줄 0`), `stderr = 0 B`.
