[AGY 독립 리뷰] REIL-C4ENV-REBUILD-v2 — ACCEPT_IF · 추론 최상(XHigh)

## 독립성 · 검토 조건 · 식별 확인

- **요청 ID / 브랜치 / 커밋**: `REIL-C4ENV-REBUILD-v2` · `claude/14-gate-code-review-9qkx05` · `f66aa5dd28cc65ffd2f33aa764bcca3f01771bf9`
- **대상 식별 (원자료 대조)**:
  - `docs/REIL_C4_ENV_REBUILD_REQUEST_v2_20261215.md`: `8,072` B · sha256 `5ac9a109141053bfcaa6fc480edce322328d6f030cfba6592a58e0119d894640`
  - `docs/REIL_C4_ENV_REBUILD_REQUEST_v1_20261215.md`: `61,931` B · sha256 `eff01804d9f069e62e3e5e476f47e45bceb1e0439efb8b39ade548cd3a477de7` (`eff01804…` 일치)
  - `scripts/reil_c4_env_rebuild_run.py`: `69,412` B · sha256 `8f8262b7e928a092dbcd3410970cd231f1fa23150418f82249a671fde615e8f5` (`8f8262b7…` 일치)
  - `scripts/reil_c4_env_rebuild_harness.py`: `13,951` B · sha256 `19c3e75233fdeec8ffbfa124dbde3c34e892339af3f662dd24b9d0147f868ee8` (`19c3e752…` 일치)
  - 보호 목록 전수 대조: `protected_trees` **19 / 19** · `protected_files` **15 / 15** · v3 대비 diff **2 / 2** 바이트 일치 · 근거 폴더 **41 / 41** 추적 · 기존 보호 경로 diff **0** 확인.
- **독립성 경위**: 대상 커밋 f66aa5dd28cc65ffd2f33aa764bcca3f01771bf9 는 1저자가 로컬 저장소에 미리 준비한 커밋 객체로, 검토자는 네트워크(git fetch/pull) 0 · 작업 트리 변경(checkout/pull) 0 상태에서 git archive로 읽기 전용 스냅샷만 추출해 대조했다. 저장소 스크립트(새 실행기 · 하네스 · 대조기 · 게이트 · 프로필 스크립트 · evidence/*/ 시험/도구 포함) 실행/import 0, 설치 · venv · pip 0, 실자료(LFP_Data.xlsx · util_LFP.py 및 사본) 개봉 0, COMSOL 실행 0, 대상 커밋 이후 커밋 · 다른 검토자 회신 열람 0을 지켰다.
- **보존 상태 (이번 검토로 승인되지 않는 것)**: 재구축 실행(precheck · run · venv · 내려받기 · pip · 설치 · emit · check · 게이트), 재봉인, 옵션 변경, 자료 복원, C4-B, `util_LFP.py` 읽기, COMSOL(사용자 안내 전 보류).

---

## ① 판정 및 요약

- **판정**: **`ACCEPT_IF`** (조건 2건 `CE-IF1`–`CE-IF2`를 실행 승인 요청 전 요청서 v2 보강/운용 체크에 반영하면 실행 승인 요청의 기준으로 수용 — 실행기 · 하네스 코드 수정 불필요, 실행 승인 아님).
- **차단 기준 (a)–(d) 점검**:
  - **(a) 옛 봉인과 다른 환경 채택 (fail-open)**: **충족** (`S0`–`S9d` 사슬 및 실제 `K`/`Pf`/`G` CLI·JSON 인터페이스 정적 100% 일치; `run.py:469` `git diff rc HEAD` rc 미검사는 이중 방어가 있어 비차단 `CE-N1`).
  - **(b) 저장소 · 옛 봉인 · 옛 기록 변경**: **충족** (`19` tree · `15` 파일 보호, `S7` 저장소 밖 `PR`, `S8` 읽기만, `S10` `E2` 전용 커밋, `W1` `--no-optional-locks`).
  - **(c) 옵션 · 경로의 승인 밖 변경**: **조건부 충족 (`CE-IF1`)** — 코드의 옵션 변경 0 장치(`Pf` sha 사전 대조 + `COBYQA_OPTIONS.json` `0317d11b…`/`"1.0"`/4파일 대조)와 무-폴백 경로 규칙은 견고하나, `v1 §3-7` 실행 승인 문안이 아직 자리표시자 상태이고 4번째 도구(`env_profile.py`)와 `A1`/`A2`(`precheck` 첫 쓰기 · 실패 시 재시도 불가)를 빠뜨려 v2 §A와 불일치함.
  - **(d) 실행의 구조적 막힘**: **조건부 충족 (`CE-IF2`)** — 현재 원장의 승인 울타리 문자열은 0건이나 검토 반입 커밋에서 오염되면 `git log -S`가 2건 이상이 되어 실행이 막히며, `SP₀` 부모 비-링크 확인을 사전에 고정해야 함.

---

## ② 주장(E1–E4) 평가 및 질문별 답변 (`Q1`–`Q12`)

- **주장 E1–E4**: `E1` [추론 · 타당 — 실제 34 RECORD 재현은 실행 후 확인], `E2` [원자료 대조 · 확인], `E3` [원자료 대조 · 확인(미세 `CE-N1` 제외)], `E4` [원자료 대조 · 합성 로그/변이 구조 확인].

| 질문 | 핵심 답 | 근거 수준 |
|---|---|---|
| **Q1** | **같은 세대의 재구축으로 볼 수 있다.** interpreter(`3.11.18`, `ca969be9…`) · deb 3 · `dpkg -V` · ensurepip · glibc 2.39가 11월과 같고, `S0`/`S4`/`S8`/`S9a–S9d`가 어느 하나라도 다르면 fail-closed로 멈추므로 다른 세대가 `SP₀`로 채택될 수 없다. `SP₀` 부모 쓰기 허용 · 하네스 정리 위험은 자동 `(B)` 전환 금지와 `G` 지속 감시로 관리한다 (`CE-IF2`, `CE-N2`). | 원자료 대조 + 정적 추론 |
| **Q2** | **충분하다 (fail-open 틈 0).** `bundled` · `wheels` · `records`+34 RECORD 바이트+D5 · `seal` · `Pf check NS` · `PR↔NS` 11파일+옵션 장치 · `G` 8항목이 실제 `K`/`Pf`/`G`와 정적 100% 일치한다. `S9b`는 `S8`·`S9c`와 일부 겹치나 `<0.3 s`로 10월 기준 연결을 제공해 유지 무난, 보고 파일 바이트 같음(`00_bundled_check`·`09a`)은 관측만이 맞다. | 원자료 대조 |
| **Q3** | **맞다.** `(A)`에서 `K` v3의 고정 상수가 3.11.18 세대와 일치하므로 `K`·`Pf`·`G` 무수정 호출이 판정 독립성을 지키며, 새 울타리 · 보호 확장(19 tree · 15 파일) · `S10` `E2` 전용 커밋 범위가 타당하다. | 원자료 대조 |
| **Q4** | **빈 곳이 없다.** `(가)-호스트`는 봉인/설치 바이트 밖으로 한정되고 `child_env`가 비밀/CA/`PIP_*`(`PIP_CERT` 제외)/`PYTHON*`을 제거하며 `PIP_CERT` 파일 존재를 S0에서 확인한다. CPU 차이로 Sobol·COBYQA가 달라지면 `S8`·`S9c`에서 멈춘다. | 원자료 대조 |
| **Q5** | **맞다.** `(A)`에서는 2a 기존 파일 변경이 0이고, `(B)/(C)`라도 2a 안에서 `G`·launcher를 고치면 판정 도구 identity가 움직이고 2b 옵션 v2 갱신과 중복된다. | 원자료 대조 |
| **Q6** | **충분하다.** 2a 도구 전체에 `LFP_Data.xlsx`·`util_LFP.py` 참조가 없고(`Pf:11` 설명 주석 제외), `checks()`(`run.py:525`)가 `SP₀` 내 항목을 `c4env18r_outer` 하나로 제한하며 S0–S10 어디에서도 `c4e1`/`c4a`를 만들지 않는다. | 원자료 대조 |
| **Q7** | **부딪히지 않는다.** 정정 기록 :52–54 · `G:13`은 승인 없는 재설치를 막는 규칙이고 2a는 같은 문서가 요구한 '새 C4-ENV 승인'이며 `S9d` 통과는 결과 검토의 근거이지 자동 채택이 아니다. `D6`의 `S8 check` 1회 인정도 3단계 전까지로 적절히 한정된다. | 원자료 대조 |
| **Q8** | **예 — `ACCEPT_IF`로 판정한다.** 조건 2건(`CE-IF1`, `CE-IF2`)은 코드 변경 없이 v2 문서 보강 · 승인 커밋 운용 체크로 닫을 수 있으며 `(B)` 전환은 지금 불필요하다. | 원자료 대조 |
| **Q9** | **`A1`·`A2`·`A3`·`A13` 설계 자체는 모두 맞다.** 다만 `v1 §3-7` 승인 문안이 아직 자리표시자이고 4번째 도구 `env_profile.py`와 `A1`/`A2`(`precheck` 첫 쓰기 · 실패 시 재시도 거부)를 반영하지 못해 v2 보강이 필요하다 (`CE-IF1`, `CE-IF2`). | 원자료 대조 |
| **Q10** | **`v1 §3–§4` · `A1`–`A14`를 충실히 구현했다.** 차단급 fail-open은 없으나 `run.py:469` `git diff rc HEAD`의 `returncode` 미검사(V3-N2 패턴 · 이중 방어 존재), `harness.py:77/199` `sp.parent` 링크/`mkdir` `OSError` 처리, `run.py:690` `bool` 주의, `run.py:66` 11월 `TRAILER` URL을 비차단 보강(`CE-N1`)으로 남긴다. | 원자료 대조 |
| **Q11** | **충분하다.** `v2 §B`의 미덮음 5건은 동치 변이(`restype c_int`) · 도달 불가/경쟁 방어 갈래로 실행 전 차단 틈이 아니며, 합성 시험이 안 닿은 `S9a–S9d` 실제 도구 인터페이스도 정적 일치 확인을 마쳤다(`run.py:469` 변이/시험은 다음 세대 권고). | 원자료 대조 |
| **Q12** | **맞다 (`CE-N3`).** `.git/index` stat 캐시 갱신은 blob·트리·HEAD 내용을 바꾸지 않으므로 11월 precheck의 추론 정오(기록만 · 내용 변화 0)로 남기고 새 세대에서 `--no-optional-locks` · `R-W1` · `N28`로 차단한 처리가 정확하다. | 원자료 대조 |

---

## ③ 지적 목록 (`CE-` 접두사)

### 조건 (`CE-IF1`–`CE-IF2`)

#### `CE-IF1` [조건 · 기준 (c)] `v1 §3-7` 실행 승인 문안 ↔ `v2 §A` (`A1`–`A4`) 불일치 해소
- **근거 위치**: `docs/REIL_C4_ENV_REBUILD_REQUEST_v2_20261215.md:3–4,13–16,28–33`; `docs/REIL_C4_ENV_REBUILD_REQUEST_v1_20261215.md:164,244–260,398`; `scripts/reil_c4_env_rebuild_run.py:64,94–98,440–447`
- **차단 여부**: 조건 (`ACCEPT_IF` — 코드 수정 불필요 · 실행 승인 요청 전 문서 보강으로 해결)
- **내용 (원자료 대조)**: `v2:3–4`는 `v1 §3-7` 문안으로 실행 승인을 받는다고 적었으나, `v1 §3-7`은 `<요청서 v<k> 경로>` · `<64 hex>` · `<D1>` · `<sha>` 자리표시자 상태이고, `L252`에 고정 도구 3개(`K`·`Pf`·`G`)만 남아 `A3`와 실행기 `BLOCK_SHA_KEYS`(`:64, :98`)의 4번째 필수 도구 `degradation-degeneracy/tools/env_profile.py`(`83b0d836…`)가 빠졌으며, `A1`–`A2`(하네스 `precheck`가 `SP₀`/`c4env18r_outer/precheck/`를 처음 쓰고 실패 시 자동 정리·재시도 없이 멈춤)가 빠져 `v1 §3-1 P5`(`:164`) · `§7 D8`(`:398`)의 "precheck 쓰기 0" 서술과 어긋난다.
- **고칠 것**: 요청서 v2(같은 파일명 `docs/REIL_C4_ENV_REBUILD_REQUEST_v2_20261215.md` 유지 → 실행기 `request_rel` 및 코드·시험 sha 불변)에 확정된 §3-7 실행 승인 문안(v2 경로 · 확정 sha · `D1=(A)` · 실행기 `8f8262b7…` · 하네스 `19c3e752…` · 고정 도구 4개 `K`/`Pf`/`G`/`env_profile` sha · `A1`/`A2` `precheck` 첫 쓰기/무재시도 규칙)과 승인 블록 필수 11키 명세를 수록한다.
- **확인 방법**: 보강된 v2의 확정 §3-7에 자리표시자 0건 · 도구 4개 64자 sha · `A1`/`A2` 반영이 확인되고, 실행기(`8f8262b7…`) · 하네스(`19c3e752…`) · `selftest` 폴더가 무변화임이 sha256으로 확인된다.

#### `CE-IF2` [조건 · 기준 (d)] `A13` 원장 울타리 오염 방지 및 `SP₀` 부모 비-링크 사전 확인
- **근거 위치**: `docs/REIL_C4_ENV_REBUILD_REQUEST_v2_20261215.md:25`; `scripts/reil_c4_env_rebuild_run.py:62,453–456,519`; `scripts/reil_c4_env_rebuild_harness.py:77`
- **차단 여부**: 조건 (`ACCEPT_IF` — 승인 커밋 운용 체크)
- **내용 (원자료 대조)**: `f66aa5dd` 시점 원장에 승인 울타리 문자열은 0건(`git log -S` 빈 목록)이나, 검토 반입(§187–§188 등)에 백틱 울타리 문자열 그대로 적으면 실행기 `:453`의 `git log -S`가 2건 이상을 반환해 실행이 구조적으로 막힌다. 또 `harness.py:77`과 `run.py:519`는 `sp.parent.is_dir()`만 보며 심볼릭 링크 여부를 검사하지 않는다.
- **고칠 것**: (1) 승인 커밋 전 원장 기록에서 정확한 울타리 문자열을 쓰지 않고 승인 커밋에서 정확히 1회 도입(이후 개수 불변), (2) 실행 승인 요청/사전 확인에 `SP₀` 부모(`b881d255-…`)가 심볼릭 링크가 아닌 실제 디렉터리임을 `stat`/`readlink`로 확인하는 항목을 명시.
- **확인 방법**: 승인 커밋 직전 `git log -S` 0건 · 승인 커밋 직후 1건 확인 및 `SP₀` 부모 비-링크 확인 기록.

---

### 비차단 지적 (`CE-N1`–`CE-N3`)

- **`CE-N1` [비차단 · Q10/Q11] 실행기 · 하네스 미세 보강 4건 (다음 세대 개정 시 반영)**:
  1. `scripts/reil_c4_env_rebuild_run.py:469` `git diff --name-only rc HEAD -- *guarded *protected_trees`의 `returncode != 0` 미검사(V3-N2 패턴 · `:451` `merge-base`, `:444–447` 도구 sha, `:486–489` 보호 tree/파일, `:481` `status rc`로 이중 방어되어 이번 실행 비차단; `:472, :805` `porcelain` rc 및 `:438, :465` `--no-optional-locks` 통일 포함).
  2. `scripts/reil_c4_env_rebuild_harness.py:77,199` `sp.parent` 심볼릭 링크 검사 및 `cfg["sp"].mkdir()`의 `OSError` 포착(`PermissionError` 시 traceback `rc 1` 대신 통제된 거부 `rc 2`).
  3. `scripts/reil_c4_env_rebuild_run.py:690` `if k != 0:` → `type(k) is not int or k != 0` 및 `rr.get("allowed_only") is True` 병행 확인.
  4. `scripts/reil_c4_env_rebuild_run.py:65–66` `TRAILER`에 11월 세션 URL(`session_0157zrP6GFu6cJF5x8CwZaEm`) 잔존.
- **`CE-N2` [비차단 · Q1/Q4/Q6] `(A)` 외부 운용 위험 관리**: `SP₀` 부모(이전 세션 하네스 폴더)의 쓰기 허용 및 세션 중 정리 여부는 실행 전 미확인 — 실패 시 자동 `(B)` 전환 금지, 2a 통과 뒤 2b·3·4단계 착수 전마다 `G` 실행, 3단계에서 `(C)` 고정 뿌리 재판단.
- **`CE-N3` [비차단 · Q12] `W1` 11월 정오 처리 확인**: `.git/index` stat 캐시 갱신은 내용 변화 0으로 11월 봉인 무결성 무영향 — 추론 정오(기록만) + 새 세대 `--no-optional-locks` 처리가 정확함.

---

## ④ 미확인 · 미실행 범위 (`NOT_RUN` / `NOT_EVALUATED`)

- `S9a–S9d` 실제 도구(`K` · `Pf` · `G`)의 실환경 실행 결과 (`NOT_RUN` — CLI/JSON 정적 대조만 완료).
- 실제 PyPI 도달 · 동일 28+4 wheel 제공 · 실제 `SP₀` 생성 허용 · 실제 venv 34 RECORD / 11 봉인 파일 바이트 재현 · CPU 무영향 (`NOT_RUN`).
- `LFP_Data.xlsx` · `util_LFP.py`(사본 포함) · COMSOL (`NOT_EVALUATED` — 금지 및 보류).

세부 전수 대조 표는 `evidence/REBUILD_CROSSCHECK.md`, 전체 파일/트리 해시 목록은 `evidence/TARGET_IDENTITIES.json`에 수록했다.
