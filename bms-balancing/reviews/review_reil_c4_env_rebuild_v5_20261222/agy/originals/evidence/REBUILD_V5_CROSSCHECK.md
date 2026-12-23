# REIL-C4ENV-REBUILD-v5 독립 정적 대조 기록 (대상 커밋 `8857ebcd3d95fc2704289655ab297c3bee977d5d`)

## 1. 대상 파일 식별 및 무결성 대조

| 경로 | 바이트 | 줄 | SHA-256 | 비고 |
|---|---:|---:|---|---|
| `bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v5_20261222.md` | 42,537 | 206 | `19cc0b8ae670aa477fbc1e0c92c666bc17873e819a9176816159c428a4433224` | §199 기록 일치 |
| `bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v4_20261221.md` | 35,622 | 177 | `b1e7cf18ae4493dda88d78ef24119508f5d9ce6c407bfbdf3038f423f0543634` | 보호 파일 일치 |
| `bms-balancing/scripts/reil_c4_env_rebuild_run.py` | 165,034 | 2034 | `d3366812723a2d86cda4b3ee9cd6c11ad515fa51b2accccdcab23ae5cf65825a` | v5 §C · §E-2 일치 |
| `bms-balancing/scripts/reil_c4_env_rebuild_harness.py` | 30,982 | 475 | `6e811441b6b5ef1bc3426c62887228d863b08b314d585854bd4b7da660a063ae` | v5 §C · §E-2 일치 |
| `bms-balancing/scripts/reil_c4_env_reseal_check.py` (K) | 35,438 | 583 | `b7458055261fe0f67df9a95957dc30c85264abe73465f7bb027f57e59735e787` | 무수정 일치 |
| `bms-balancing/scripts/reil_c6_profile.py` (Pf) | 15,915 | 260 | `408afc4bb5eb1069583b955e0eb6215bf48dd9259ad474c230549d1b3642df5d` | 무수정 일치 |
| `bms-balancing/scripts/reil_c4a_env_gate.py` (G) | 21,268 | 450 | `ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9` | 무수정 일치 |
| `degradation-degeneracy/tools/env_profile.py` | 22,333 | 417 | `83b0d8365d039d75050d087fe980ad7b64818686b699e5d06da1c0ad63148563` | 무수정 일치 |

## 2. 보호 목록 · diff · AST · 울타리 대조

- **`protected_trees`**: **19 / 19** 일치 (불일치 `0`).
- **`protected_files`**: **18 / 18** 일치 (불일치 `0` · v4 요청서 포함).
- **기존 보호 경로 diff (`90a915c8..8857ebcd`)**: **`0`건**.
- **`foreign_git_env` 및 공유 상수 AST 대조**: 실행기(`:377–388`) ↔ 하네스(`:100–111`) 본문 AST 완전 일치(`true`), 공유 상수(`GIT_ENV_KNOWN` · `GIT_ENV_PAIR` · `GIT_KEY_KNOWN` · `DEADLINE_ENV`) AST 완전 일치(`true`).
- **v4(`90a915c8`) 대비 diff 바이트 일치**:
  - `rebuild_run_vs_v4.diff`: `49,856` B · sha256 `84f6ef7e0d154d40905deb2ae29857f1c49e7f19e911900892f03928d82103dc` · `+150 −50` (머리 제외) · `exact_byte_match = true`.
  - `rebuild_harness_vs_v4.diff`: `12,520` B · sha256 `867fb9cd371c5f6b52b19d77c7bf1359629fc8024f72f883a04ce88274303340` · `+58 −18` (머리 제외) · `exact_byte_match = true`.
- **원장 승인 울타리 문자열 (`A13`)**: 정확 일치 줄 `0` · 부분 문자열 `0` · `git log -S` 커밋 `[]` (`0`건).
- **`.gitattributes` v5 `-text` 규칙**: `selftest_v5_20261222/**`, `send_v5_20261222/**`, `review_reil_c4_env_rebuild_v5_20261222/**` 3건 모두 존재.
- **`v5 §E-2` 승인 블록 템플릿 검증**: 11키 일치 · `request` 2키 일치 · `request.path == request_rel` · 6개 고정 sha256 전부 일치 · `approved_target` 문안 일치 · 비밀값 패턴 히트 `0`.
- **인용 줄 번호 대조**: `v5 §A` · `§E-2`의 실행기 · 하네스 함수 줄 번호(`foreign_git_env`, `Run.git`, `child_env`, `find_approval`, `require_plain_repo`, `checks`, `precheck_record_problems`, `publish_text`) 100% 일치.

## 3. 합성 시험 · 변이 증명 · 탐침 독립 재계수 (`evidence/reil_c4_env_rebuild_selftest_v5_20261222/`)

- **폴더 무결성**: 추적 파일 **`54 / 54`** · 합계 `1,227,630` B · 링크 `0` · README §9 표 전수 대조 **53 / 53** (+ README = 54) 일치.
- **재현 · 합성 · 탐침 로그 대조**:
  - `red_repro_v4`: `2 / 33 PASS` (`rc=1`, `stderr=0 B`, 대조 `R5-B1e` · `R5-B2e`만 PASS, 31 FAIL)
  - `green_repro_new`: `33 / 33 PASS` (`rc=0`, `stderr=0 B`)
  - `selftest_runner`: `279 / 279 PASS · FAIL 0 · UNREACHED 0 · 예외 0` (`rc=0`, `stderr=0 B`, 16조각 모두 `rc=0`)
  - `probe_git_facts`: `다른 것 0` (`rc=0`, `stderr=0 B`, 34가지 git 2.43.0 사실 확인)
  - `probe_own_config`: `기대대로 (서명 도구 한 번만)` (`rc=0`, `stderr=0 B`, `precheck` 0 · `run` `signer: 1`)
- **변이 증명 4조각 요약 JSON 독립 재계수**:
  - 조각 1 (`quick=false`): 변이 `81` · 잡힘 `81` · 기대 `147` (`147` FAIL + `0` UNREACHED) · 덤 변이 `19` (사례 `602`) · 대조군 `279/279` (`rc=0`)
  - 조각 2 (`quick=false`): 변이 `81` · 잡힘 `81` · 기대 `156` (`156` FAIL + `0` UNREACHED) · 덤 변이 `23` (사례 `650`) · 대조군 `279/279` (`rc=0`)
  - 조각 3 (`quick=false`): 변이 `81` · 잡힘 `81` · 기대 `146` (`146` FAIL + `0` UNREACHED) · 덤 변이 `27` (사례 `183`) · 대조군 `279/279` (`rc=0`)
  - 조각 4 (`quick=false`): 변이 `80` · 잡힘 `80` · 기대 `141` (`141` FAIL + `0` UNREACHED) · 덤 변이 `20` (사례 `449`) · 대조군 `279/279` (`rc=0`)
  - **합계**: 변이 **`323`** (고유 `323`) · 잡힘 **`323/323`** · 기대 **`590 = 590 FAIL + 0 UNREACHED + 0 그 밖`** · 대조군 **`4 / 4`** · 덤 변이 **`89`** (사례 **`1884`**, UNREACHED **`0`**) · 예외 `0` · 표지 `0` · stderr `0` B.
- **9개 `.meta.txt` 저장소 불변 대조**: **9 / 9** 모두 시작 `repo_head = d867abdd06d5bb4d4d1ef02a1902fffaae1c4e3b`, `repo_start == repo_end` (`.git/index sha256 eee964732fbd919dd26d6cab8cd7055cb0503b604b93ef492e1c044b5d0c9ed4 · git status 줄 0`), `repo_code_same: 시작 = 끝 (두 파일)`, `stderr = 0 B`, 실행기(`d3366812…`) · 하네스(`6e811441…`) sha 일치 (끝 시점 `repo_head_end` 줄 미기록만 `CH-N1`).
