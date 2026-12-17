# 좁은 재확인 요청 (Codex 한 창) — 수영 3D Wave 1H 도구 v0.8 + 등록 §8-A A-11 + 평가 블록 4 GO (W1H-V08-RECHECK-1217)

- 리뷰 핀 = 이 요청서를 담은 커밋 — sha 는 프롬프트에 적음 (가지 `claude/sdcp-dem-manuscript-si-pqwtv8` = 지금의 Claude 작업 가지 · 서브 세션).
- **요청 ID** = W1H-V08-RECHECK-1217 · **지난 회차** = W1H-V07-RECHECK-1216 (리뷰 핀 `5b0a0ba95` · fix1 덧붙임 `cfbe44e6c` · 요청서 `docs/reviews/rebuttal_w1h_v07_recheck_request_20261216.md` · 판정 Codex `docs/reviews/codex_review_w1h_v07_recheck_20261216.md` (HOLD · 새 P1 1 = 직접 Python API 한정 · CLI 경로 새 P1 0) · 처분표 `docs/reviews/rebuttal_w1h_v07_disposition_20261217.md` (1저자 12-17 *"W1H 권고대로"* = §5 Q1 · Q2 (가))).
- **반박 창 = Codex 한 창** (agy 토큰 소진).  원장 ID (`W1HKC-*` 등) = 처분표 §1 · §2 — 본 세션이 원장에 넣는다.
- **이번 요청은 둘을 함께 묻는다** (1저자 12-17 Q2 (가)): ① v0.8 이 지난 회차 지적을 닫았는가 ② 평가 블록 4 (v0.7 평가기 · CLI · 등록 A-10 그대로) 를 내도 되는가.  A-10 의 평가 조건 = Codex GO **와** 1저자 GO — 이 요청은 앞의 것만 묻는다.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| 지난 회차 새 지적이 v0.8 로 닫혔는가 — `W1HKC-P101` (H7-P101 · P1 · 직접 API) · `W1HKC-P201` (H7-P201) · `W1HKC-P301` (H7-P301 · 문서) · `W1HKC-P302` (H7-P302 · 문서) | `W1HKC-P202` (H7-P202) · `W1HKC-P203` (H7-P203) = 알려진 한계 (§2 · 블록 4 는 그 검사를 쓰지 않음) |
| 재개방 넷의 잔여가 같은 고침으로 닫혔는가 — `W1HJC-P101` (H6-P101) · `W1HJC-P201` (H6-P201) · `W1HIC-P102` (H5-P102) · `W1HHC-P101` (H4-P101) | 14c 결과 · CPU 넷 산출 (`post_v07/`) — 열지 않음 |
| v0.8 이 새것을 들여왔는가 — 특히 **CLI 경로** (JSON 파일 · 하위 프로세스 · `main(argv)`) 의 출력이 v0.7 과 판 · sha 줄 말고 바이트 같은가 · 정직한 기록의 판정 · 신원 | GPU 두 팔 · 실제 14c 상태 파일 · CUDA 커널 |
| 등록 A-11 문장 (v0.8 은 대기 중인 평가에 쓰지 않음 · 계획 `tool_version` 칸 = v0.7 · 도구 판 = v0.8) 이 받아들일 만한가 | 서버 판 Python 3.10.20 · NumPy 1.26.4 실제 실행 (요청자 [미확인] · 문법만) |
| 독립 사전 공격이 찾은 문서 오류의 고침이 맞는가 — `W1HLP-P302` (manifest 거부 코드) · `P303` (바뀌는 사례 목록) · `P308` (두 스트림 닫힘) (A-11 · 증거 README · `87ba2815f`) | 사전 공격의 남긴 것 — `W1HLP-P301` (도구 안 설명 문장) · `P304` · `P305` · `P306` · `P307` = 알려진 한계 (§2 · §5 Q5) |
| **블록 4 GO** — `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v07_fix_evidence_20261216/server_block/w1h_v07_block_4_eval_after_go.txt` → `w1h_eval_v07.sh --codex-go --first-author-go` (블록 1 fix1 이 만든 파일 · v0.7 평가기 · CLI) 를 내도 되는가 | 1저자 GO (따로) · 블록 5 (평가 뒤 모으기) · 평가 결과 |

## 1. 고친 것 · 지금 상황

- **고친 것** (본 세션 조수 · 시험 먼저 · 본 가지 커밋):
  - `09c033b4b` 'Tests first: Wave 1H tool v0.8 …' — 새 시험 test_70–72 · test_67 의 하위 사례 하나 바뀜 (v0.7 도구에서 Ran 77 · 실패 2 · 오류 2) · 고침 커밋에서 test_73 (판 · 계획 핀) 과 변이 보탬 → v0.7 도구 + 최종 시험 파일 = Ran 78 · 실패 3 · 오류 2 · 건너뜀 2 (요청자 보고 · 각자 첫 반례).
  - `39a1518eb` 'Wave 1H tool v0.8: …' — `scripts/suyoung_3d_wave1h.py` sha256 `62ed52e15562b1df7e56f00b5d0989cd799e8d1bcc6f183132c85d17ddb52a86` (v0.7 = `fcfa559f…`) · 시험 sha256 `24a2c0872299ecc2f24f7410050a6f4c1b08d9705d5d76ab2629d09394dd4096`.
  - `7672602ca` 'Registration 8-A A-11: …' — 등록 `preregistration_draft.md` 에 A-11 (2 줄 더함 · 0 줄 지움 · 발사 뒤 · 결과 전 일곱 번째 개정) · 증거 `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v08_fix_evidence_20261217/README.md` (시험 수 · 사례 v0.7 ↔ v0.8 · 변이 · CLI 바이트 대조 · DOC-1) · v0.7 증거 README 에 ⛔ 표지 두 곳.
  - `def215969` 기록 — A-11 · 증거 README 의 1저자 말 출처를 원문 (12-17 16:25 진행 기록 줄) 으로 고침 · 원장.
  - `87ba2815f` 독립 사전 공격 반입 — 보고 · 스크립트 · 출력 `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v08_fix_evidence_20261217/preattack_20261217/README.md` · 그 보고가 찾은 문서 오류를 A-11 · 증거 README 에서 고침 (`W1HLP-P301` · `P302` · `P303` · `P304` · `P305` · `P308` · 도구 · 시험 바꿈 없음).
  - 이 요청서 커밋 (= 리뷰 핀) — 원장 `W1HLP-P301`–`P308` · 진행 기록.
- **지금 상황**: CPU 넷 (v0.7 · 12-17 블록 3 · run id `w1h7_20261217T050233Z`) = 1저자 12-17 19:10 감시 화면 (표지 · 큐만): r101 · r202 = 끝 (`TASK=r101 RC=0` · `TASK=r202 RC=0`) · t16 h1 · h2 = 돌고 있음 (5:08 경과 · 한도 36 h) · 평가 = 기다림 · 산출 미열람 · 평가 미제출.  블록 4 는 큐에 남은 단계에 `afterok` 로 걸리므로 h1 · h2 가 도는 동안에도 낼 수 있다 (두 GO 뒤 · §5 Q4).  v0.8 로 낸 산출 없음 (서버에 v0.8 없음).

### 1-1. 지적 → 고친 자리

| 원장 (바깥 ID) | 무엇 | 고친 자리 (v0.8) · 시험 |
|---|---|---|
| `W1HKC-P101` (H7-P101 · P1 · 직접 API) · 재개방 `W1HJC-P101` · `W1HIC-P102` · `W1HHC-P101` | str 하위 형이 `__class__` 로 dict · int 를 흉내 내면 형 검사 (실제 형 순회 = 글) 와 소비 (`isinstance` · `.get` · `.items` · `int()`) 가 갈림 — h1 KE `-1e-400` GO/GO · FULL · 12c `rel_tau2_raw 1e-400` OK · 정수 칸 `"0.9"` GO/GO | 두 API 입구 (`evaluate_w1h_refine_12c_14c` · `check_reuse_binding_w1h`) 에서 실제 형 (`type()`) 으로만 순회해 기록마다 보통 사본 하나 (`_normalized_record_w1h` · 정확한 dict (열쇠가 모두 정확한 str) · list · tuple 만 들여다봄 · str 하위 형 → 보통 `str` 사본 (그 형의 메서드 호출 0) · 그 밖 = 준 그대로 → v0.7 형 걸음) · 모든 검사 · 소비가 그 사본을 읽음 · 정직한 JSON 기록 = 같은 객체 · test_70 · test_72 · test_67 |
| `W1HKC-P201` (H7-P201) · 재개방 `W1HJC-P201` | `voxel_unload` 에 흉내 객체 하나면 `AttributeError` 가 밖으로 (반환 기록 없음) · 최상위 `__class__` 조회 1 | 최상위 = `issubclass(type(x), dict)` (조회 0) · 탈압 분류기에는 보통 dict 또는 `None` 만 · 그 분류기가 그래도 예외면 그 짝 `TECH_ERROR` (`unhandled_eval_exception:<형>` · CLI 와 같은 코드) + 반환 기록 · test_71 |
| `W1HKC-P301` (H7-P301) | 가득 찬 비차단 파이프 · `-u` 모드에서 도움말 · `--check-w1h` = 0 바이트 rc 0 | DOC-1 — 지원 범위 문장 (A-11 · 증거 §6): 호출자는 rc 와 함께 완전한 JSON 기록이 왔는지 확인 |
| `W1HKC-P302` (H7-P302) | 형 걸음 비용 문장 ("고유 객체 수에 선형") 이 틀림 | DOC-1 — "공유를 펼친 입력 크기와 만든 오류 경로 글 총길이에 비례" (A-11 · 증거 §6 · v0.7 증거 README FIX-2 행 ⛔) · 시간 상한 = test_72 |
| (계획) | 처분표 §4 '계획 해시 그대로' | 계획의 `tool_version` 칸 = `WAVE1H_PLAN_TOOL_VERSION = "v0.7"` · 도구 판 `WAVE1H_TOOL_VERSION = "v0.8"` (실행 표지 · 기록 · 콘솔) · 계획 sha256 `9854bf4d195f7fffcbca86d7cc26a94575773e0fdd1d993e56296aa791e8bd56` 그대로 · test_73 |

사유 허용 목록: 새 코드 없음 (A-11).

## 2. 남긴 것 (알려진 한계 · 처분)

| 항목 | 처분 |
|---|---|
| `W1HKC-P202` · `P203` (fix1 잡 검사 = 블록 2 · 3 의 `w1h_expect_check`) | 알려진 한계 (1저자 12-17 Q1) — 서로 다른 조회의 어긋남 · 등록 이름의 배열 꼴 ID · 목록 밖 이름을 못 봄.  블록 4 는 이 검사를 쓰지 않는다 (§4 Q4) · 블록 2 · 3 을 다시 쓸 일이 생기면 그때 고침 · 서버 블록 파일 바꿈 없음 |
| 입구는 둘뿐 | 안쪽 도우미 (`assemble_eval_input_w1h` · `validate_w1h_new_arm_receipt` · `_eval_pair_w1h` · `raw_number_errors_w1h` 등) 를 직접 부르면 인자를 준 그대로 읽는다 (증거 §8) |
| `unload-map` = GO (TECH 아님) | 처분표 FIX-2 의 `TECH_ERROR` = 동결 검사가 예외일 때.  사본 뒤 예외가 없으면 같은 JSON (`"voxel_unload": "u"`) 의 CLI 와 같은 GO (탈압 상태 = 보고 전용 · 증거 §3 · §8) — Q2 |
| `bad-root` 의 사유 코드 | `raw_number_type` → `s101:invalid_receipt_type` (평가기 · 최상위가 dict 가 아닐 때의 v0.7 코드) · 결속 = `recomputed_t16_missing_or_invalid` / `sealed_t16_invalid` · `__class__` 조회 0 |
| `api.py` `str-scalar` 의 신원 두 칸 | 참 → 거짓 (평가기에 준 바로 그 객체를 H1 검사 · 완료 분류가 받았나 — 사본을 읽으므로 거짓 · 판정 · 범위 · 상태 파일 수 같음) |
| A-10 · v0.7 증거 README §10 의 'str 하위 형 = 그 형의 비교 · 해시' | 두 입구 밖 (안쪽 도우미 직접 호출) 에만 남음 (⛔ 표지 · A-11) |
| 계획 `tool_version` = v0.7 | 계획 해시를 지키려고 (판 낱말을 계획에도 올리면 해시가 `4ac7d747…` 로 바뀜 · 요청자 보고) — Q3 |
| 서버 판 실행 | Python 3.10 문법 (`ast.parse(feature_version=(3, 10))`) 만 · 실제 3.10.20 · NumPy 1.26.4 = [미확인] — v0.8 은 서버에서 돌지 않는다 (A-11) |
| 지난 회차 처분 (A-9 · A-10 의 남긴 것 · W1HPA-P201 · W1HPC-P202 · W1HPC-P203 · W1HPA-P206 등) | 그대로 |
| `W1HLP-P301` (사전 공격 PA8-01 · P3) | 탈압 단어 '같음' 주장이 과장 — v0.7 이 흉내 값 (`Record` 꼴) 자신의 `get` 으로 OK · NONCONVERGED 를 준 값이 v0.8 에서 MISSING (판정은 두 판 GO/GO · 보고 전용).  증거 README §2 FIX-2 행 ⛔ 로 고침 · 도구 `_unload_fv_status_w1h` 설명 문장은 그대로 (도구 sha 를 지키려고) |
| `W1HLP-P304` (PA8-04 · P3) | 입구 사본이 짝 그물 밖 — 고리가 든 공유 (DAG) 기록 + 메모리 제한 300 MB: v0.7 = 기록 반환 (s101 TECH `unhandled_eval_exception:MemoryError`) · v0.8 = `MemoryError` 가 평가기 밖으로 · 450 MB 에서 600 s 안 반환 없음 (원인 [미확인]) · 제한 없으면 판정 같음 · 최고 RSS 1.5–1.7 배.  직접 API 만 (CLI = JSON = 공유 없음) · v0.8 은 대기 평가에 안 씀 → 알려진 한계 · 고칠지 = 이번 판정 뒤 (§5 Q5) |
| `W1HLP-P305` (PA8-05 · P3 · v0.7 같음) | 입구 사본은 스냅숏이 아님 — 바뀌지 않은 부분은 원본 그 객체라서 호출자 문맥 인자의 코드 (npz 경로의 `__fspath__` · `adopted_tools` dict 하위 형의 `.get`) 가 검사 뒤 기록을 바꾸면 GO · OK (같은 값을 처음부터 주면 TECH) · 호출자 인자 = 기록 아님 (A-10 · A-11 범위 밖) → 한정 문장 (A-11 · 증거 §8-1) |
| `W1HLP-P306` (PA8-06 · P3) | v0.8 `--help` 머리글 = `… tool — v0.7` (도움말 바이트를 v0.7 과 같게 둔 것으로 보임 [추정]) · 도구 안 바꿈 |
| `W1HLP-P307` (PA8-07 · P3) | 단위 시험이 못 잡는 변이 둘 — M31 (탈압 그물의 짝 실패 기록에서 `reuse_binding_status` · 패치 없이는 닿지 않는 길) · M32 (두 시드 다 TECH 일 때 사유 순서 · CLI 바이트 대조로는 잡힘) |
| 기존 관찰 (v0.7 과 같음 · 이번 diff 밖) | CLI 에서 dict 자리 (`voxel_load`) 에 JSON 글 = `s101:unhandled_eval_exception:AttributeError` (형 코드 아님) · 900 · 5000 겹 중첩 = 기록 전체 `unhandled_eval_exception:RecursionError` · v0.8 RUN_TAU2_16 을 대기 런과 같은 `--out` 으로 잘못 돌리면 남는 `<out>.refused.json` 때문에 v0.7 EVAL 이 `refusal_record_beside_input` 로 멈춤 (닫힌 쪽 · v0.8 은 서버에 없음) [추론] |

## 3. 요청자가 돌린 것 (요청자 보고 · 이 컨테이너 · Python 3.13.18 · NumPy 2.5.3)

- **Wave 1H 관련 변경은 도구와 시험뿐이며 잠긴 생산자와 동결 1G 는 동일하다.**  (바탕 `55fb4ba53` 부터: `scripts/` = 도구 · 시험 둘 · 등록 A-11 2 줄 더함 · 증거 폴더 · v0.7 증거 README ⛔ 두 곳 · `docs/data/` 변경 0 · 서버 블록 파일 변경 0 · 생산자 셋 `76d0cf3a…` · `3556aa8f…` · `e2278250…` · 동결 1G `2ed364ec…` = 바탕과 sha256 같음.)
- 시험 (조수 · 증거 §1): v0.8 = Ran 78 · OK · 건너뜀 2 · `W1H_HEAVY=1` Ran 78 · OK · 동결 1G 20/20 · `--check-w1h` = `CHECK_W1H_OK` · `v0.8` · 계획 sha256 `9854bf4d…` · pyflakes 경고 0 · v0.8 + **v0.7 시험 파일 그대로** = Ran 74 · 실패 1 (test_67 의 API 하위 사례 = 처분대로 바뀐 것) · CLI 에 닿는 시험 통과.
- 세션 다시 돌림 (12-17 · 본 가지 반입 뒤): 빠른 시험 Ran 78 · OK · 건너뜀 2 (41 s) · 동결 1G 20/20 · `--check-w1h` OK · 계획 sha256 같음.
- 변이 (증거 §4): 1 회 29 중 25 → 시험 보탬 → 2 회 8/8.
- CLI 바이트 대조 (증거 §5 · `run_evidence.sh` · 16 스크립트 · 두 판 rc 0): 바이트 같음 = `cli` · `pipes` · `numbers` · `streams` · `probe` · `boundary` · `verify` · 판 줄만 = `binding` · `compare` · `count` · `trace` · `check` = 판 · 도구 sha 줄만 · 다른 줄 = 모두 직접 API (`fields` 7 줄 · `nested` 1 줄 · `api.py` `str-scalar` 신원 두 칸).
- 사례 v0.7 ↔ v0.8 (증거 §3 · `cases/`): `record-tiny` GO/GO · FULL → TECH · 정수 흉내 `'0'` · `'0.9'` · `'-1e-400'` GO → TECH (`int()` 0 회) · `'1.9'` GO → TECH · 12c 결속 다섯 OK → TECH · t16 자리 넷 GO → TECH · `unload-map` 예외 → GO + 기록 · 분류기 예외 주입 → 그 짝 TECH + 기록 · 정직한 대조 = 같음.
- **독립 사전 공격** (조수 · Codex 아님 · 12-17 · 대상 `def215969` · 판정은 고친 사람 README · 커밋 본문을 읽기 **전에** 정함 · 폴더 `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v08_fix_evidence_20261217/preattack_20261217/README.md` · 보고 원문 `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v08_fix_evidence_20261217/preattack_20261217/REPORT.md`): CLI 경로 새 P1 0 · 직접 API 새 P1 0 · 새 P2 0 · P3 8 (`W1HLP-P301`–`P308` · §2) · CLI 44 사례 = v0.7 과 판 · sha 줄 말고 바이트 같음 (rc · stdout · stderr · out.json · detail.json · 두 시드 다 TECH 인 4 사례의 사유 순서 포함) · 직접 API 에서 v0.7 보다 위험한 쪽 (GO · 숫자 공개) 으로 바뀐 꼴 = 등록 규칙 ('같은 글의 보통 기록과 같은 판정') 밖에서는 0 (안에서 하나 = `W1HLP-P303`) · 독립 변이 37 중 35 잡힘 (생존 M31 · M32 = `W1HLP-P307`) · 숫자 · 전칭 대조 = sha256 · 줄 수 · 시험 수 같음 · 틀린 주장 둘 (`W1HLP-P301` · `P302`) → 문서 고침 `87ba2815f`.

## 4. 돌릴 명령 (서버 없이 · 읽기만)

```bash
python3 scripts/test_suyoung_3d_wave1h.py                 # Ran 78 · OK · 건너뜀 2 (요청자 보고)
W1H_HEAVY=1 python3 scripts/test_suyoung_3d_wave1h.py     # Ran 78 · OK
python3 scripts/test_suyoung_3d_wave1g.py                 # 20/20
python3 scripts/suyoung_3d_wave1h.py --check-w1h          # CHECK_W1H_OK · v0.8 · plan_sha256 9854bf4d…
sha256sum scripts/suyoung_3d_wave1h.py scripts/test_suyoung_3d_wave1h.py scripts/suyoung_3d_wave1g.py scripts/suyoung_3d_am_benchmark.py scripts/suyoung_3d_stage4_dev.py scripts/additives.py
git diff --stat 55fb4ba53 HEAD -- scripts docs/data       # 도구 · 시험뿐 · docs/data 0
git diff 55fb4ba53 HEAD -- docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md   # A-11 · 2 줄 더함 · 0 줄 지움
# CLI 바이트 대조 (두 판 트리를 리포 밖에 git archive 로 풀어서): <트리> = 그 판의 뿌리 · <판> = v0.7 / v0.8
bash docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v08_fix_evidence_20261217/run_evidence.sh <트리> <출력 폴더> <판>
# 직접 API 사례 (test_70 · test_71 하위 사례 · 단언 없이 끝까지): <트리>/scripts 에서
python3 -B docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v08_fix_evidence_20261217/cases/probe_cases.py <트리>
python3 -B -W default docs/reviews/codex_w1h_v07_recheck_evidence_20261216/fields.py    # 지난 회차 Codex (v0.8 에서 반례 줄이 바뀜)
python3 -B -W default docs/reviews/codex_w1h_v07_recheck_evidence_20261216/nested.py    # 걸음 부분은 판이 v0.7 일 때만 돈다 (증거 §5)
# 독립 사전 공격 반례 = docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v08_fix_evidence_20261217/preattack_20261217/REPORT.md §1 표의 '재현 명령' 칸 ($O = 리포 밖 작업 폴더 · 두 판 트리 사본은 그 §5 대로 다시 풂)
```

## 5. 질문

- **Q1** FIX-1 — 두 API 입구의 보통 사본 (실제 형으로만 순회 · str 하위 형 → 보통 글 · 그 밖 그대로) 을 모든 검사 · 소비가 읽는 것이 H7-P101 (과 재개방 H6-P101 · H5-P102 · H4-P101) 을 닫는가.  권고 = 닫힘 — 근거: `record-tiny` · 정수 흉내 셋 · `'1.9'` · 12c 결속 다섯 · t16 자리 넷이 같은 글의 보통 기록과 같은 판정 (TECH) · 정직한 JSON 기록은 같은 객체로 돌아옴 (test_70 · test_72) · CLI (JSON) 는 이런 형을 만들지 못한다.
- **Q2** FIX-2 — 최상위 실제 형 먼저 · 탈압 분류기에 보통 dict 또는 `None` 만 · 분류기 예외 = 그 짝 `TECH_ERROR` + 반환 기록이 H7-P201 (과 H6-P201) 을 닫는가 · `unload-map` = GO (같은 JSON 의 CLI 와 같음) 가 받아들일 만한가.  권고 = 닫힘 · 받아들임 (처분표 FIX-2 의 `TECH_ERROR` 는 동결 검사가 예외일 때 · 예외 없는 흉내 글을 TECH 로 하려면 CLI 와 갈라지는 새 규칙이 필요).
- **Q3** DOC-1 · A-11 — 지원 범위 · 비용 문장 · 계획 `tool_version` = v0.7 (도구 판 = v0.8 · 계획 해시 그대로) · "v0.8 은 대기 중인 평가에 쓰지 않음" (v0.8 CLI 는 A-10 의 v0.7 manifest 를 rc 2 · `manifest:manifest_tool_mismatch` 로 거부 — 사전 공격 직접 재현 · 처음 적은 `adopted_tools_not_running_tool:wave1h_tool_sha256` 은 CLI 에서 나오지 않음 = `W1HLP-P302` · 서버 블록 1 의 `sha256sum -c` · `tool_version` 확인이 따로 막음) · 사전 공격 문서 고침 (`W1HLP-P302` · `P303` · `P304` · `P305` · `P308` · `87ba2815f`) 이 받아들일 만한가.  권고 = 받아들임.
- **Q4 블록 4 GO** — `w1h_eval_v07.sh --codex-go --first-author-go` (`w1h_v07_block_1_prepare_fix1.txt` L361–400 · v0.7 평가기 CLI) 를 그대로 내도 되는가.  권고 = GO — 근거: 지난 회차 판정 = CLI 경로 새 P1 0 · A-10 불채택 조건 미발동 (Codex) · v0.8 은 평가 경로에 닿지 않음 (A-11) · 스크립트가 보는 것 = 두 GO 인자 · JOBS 파일 · run id · 같은 이름 평가 없음 (JOBS · 큐) · 평가 출력 없음 · 환경 관문 (`w1h_env_gate`) · manifest `sha256sum -c` · 네 CPU 단계 = 큐에 있으면 `afterok` · 큐를 떠났으면 그 `.out` 의 `TASK=<task> RC=0 END_UTC=…` 줄 (없으면 멈춤 = 1저자) · `--kill-on-invalid-dep=yes` · 화면 = 잡 번호만 · `w1h_expect_check` (W1HKC-P202 · P203) 를 쓰지 않음.
- **Q5** `W1HLP-P304` — 입구 사본을 짝 그물 안으로 옮길 가치가 있나 (직접 API · 고리가 든 공유 기록 · 메모리 제한에서 `MemoryError` 가 평가기 밖으로).  권고 = 지금은 알려진 한계 — CLI (JSON) 는 공유가 없어 닿지 않고 v0.8 은 대기 평가에 쓰지 않는다 · 판정이 P2 이상이면 그때 고친다 (다음 판 · 시험 먼저).

## 6. 지킬 것

- 서버 접속 · 잡 · 새 시뮬레이션 런 없음 (CPU 시험 · 작은 합성 반례만) · 블록 4 를 실제로 내지 않는다.
- 문턱 · 정의 · 판정 · 숫자를 바꾸지 않는다 · 잠긴 생산자 · 동결 1G 도구 · 봉인 자료 0 바이트 무변경.
- **열지 말 것 (제한 자료 · 검색 명령 안에서도 경로를 뺀다)**: Rint ② σ `verdict_results.json` · W_ad 23 런 ③ 판정 · 트랙 B 12-07 54 런 결과 (`docs/data/req03_trackb_pellet_20261207/`) · Stage 2B 결과 · `docs/reviews/w_ad_req04_order_estimate_20261208.md` · Wave 1H 14c 결과 (`out_w1h/*.json` · `post/t16_w1h_*` · `post/eval_w1h.json` · `post_v07/` · 평가 stdout · 감시 판정 · 상세 기록 `*.detail.json` — 리포에 없음).
- 판정문 · 증거에 서버 주소 · 포트 · 계정 · 개인 경로 · 노드 이름 · 서버 별칭 · 개인 이름을 쓰지 않는다.
- HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계).  CLI 경로에 닿는 새 P1 이면 따로 적는다 (A-10: 그때 `post_v07/` 를 채택하지 않는다).

## 끝. 첫 프롬프트 (1저자가 앱에 붙여넣는 것 · relay 스킬 §5-1 + §5-2 꼴 · `<PIN>` = 이 요청서를 담은 커밋 · Claude 가 채워 드린다)

### Codex 반박 창

```
너는 1저자의 GitHub 리포 yonghoon7153-source/Yonghoon-DEM-DFT 에서 일한다.
1. 처음 한 번, 새 폴더에 clone 한다 (줄끝을 바꾸지 않게 · 다음부터는 git fetch 로 받기만):
   git clone --config core.autocrlf=false https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT <폴더>
   git fetch origin claude/sdcp-dem-manuscript-si-pqwtv8
   그리고 claude/sdcp-dem-manuscript-si-pqwtv8 의 <PIN> 에서 네 가지 codex/review-w1h-v08-recheck-1217 을 만든다.
2. 시작 전에 CLAUDE.md 와 .claude/skills/relay/SKILL.md 를 읽는다. CLAUDE.md 가 앞선다.
3. 가지: Claude 작업 가지 = claude/sdcp-dem-manuscript-si-pqwtv8 (리뷰 핀 <PIN>) · 동결 가지 = claude/stoic-knuth-NObVQ (= d4c18ecea) · 최신 인계 = docs/handoff_to_subsession_20261217.md.
   이 가지들과 claude/stoic-knuth-NObVQ-backup · claude/rint2-seal-20261118 에는 쓰지 않는다. 네 가지에만 로컬 커밋하고, GitHub 에 push 하지 않는다.
   넘긴 커밋은 rebase · amend 로 고치지 않는다 (고칠 것은 새 커밋). 결과는 Claude 인계 ZIP 으로 만들고, 1저자가 Claude 세션에 올려 반입시킨다.
4. 리포는 공개다: 서버 주소 · 포트 · 계정 · 홈 경로 · 동료 이름 · 메일을 리포에 쓰지 않는다.
5. 계산 서버 (CPU 큐 · GPU) 에 접속하지 않고, 잡을 발사 · 취소하지 않는다. Rint σ (verdict_results.json) 를 열어 보지 않는다.
6. 답은 한국어로 짧게. 확인 안 된 것은 [미확인], 추정은 [추정] 으로 적는다.

할 일 = 좁은 재확인 (반박 리뷰 · 이번 회차는 Codex 한 창). 요청서 docs/reviews/rebuttal_w1h_v08_recheck_request_20261217.md
(요청 ID W1H-V08-RECHECK-1217 · 리뷰 핀 = claude/sdcp-dem-manuscript-si-pqwtv8 의 <PIN>) 를 읽고,
고친 사람의 설명이 아니라 diff · 시험 출력 · 네가 직접 만든 작은 반례로 판정한다.
범위 = 요청서 §0 — ① 지난 회차 지적 (H7-P101 · H7-P201 · H7-P301 · H7-P302) 과 재개방 넷 (H6-P101 · H6-P201 · H5-P102 · H4-P101) 의 잔여가 v0.8 로 닫혔는가 + v0.8 이 새것을 들여왔는가 (특히 CLI 경로)
② 평가 블록 4 (v0.7 평가기 CLI · 등록 A-10 그대로) 를 내도 되는가 (Codex GO 여부).
지난 회차 판정문 docs/reviews/codex_review_w1h_v07_recheck_20261216.md 과 증거 스크립트, 처분표 docs/reviews/rebuttal_w1h_v07_disposition_20261217.md 는 배경으로 읽어도 된다.
판정문 하나 = docs/reviews/codex_review_w1h_v08_recheck_20261217.md
  - 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 그 범위 — ① v0.8 닫힘 ② 블록 4 GO 를 따로 적는다 (CLI 경로에 닿는 새 P1 이 있으면 등록 A-10 에 따라 CPU 다시 돌리기 산출을 채택하지 않는다)
  - 지난 회차 지적 · 재개방 항목마다 닫힘 · 부분 · 열림
  - 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대값과 실제값)
  - 요청서 Q1–Q5 답 · 닫힌 항목 · 닫지 않은 것 · 네가 돌린 명령
증거는 docs/reviews/codex_w1h_v08_recheck_evidence_20261217/ 에 바이트 그대로 둔다.
열지 말 것 = 요청서 §6 의 제한 자료 — 검색 명령 안에서 경로를 뺀다.
ZIP 이름 = CODEX_W1H-V08-RECHECK-1217_review.zip · 그 안 REVIEW.md 첫 줄 = [CODEX 독립 리뷰] W1H-V08-RECHECK-1217 — <판정> · 둘째 줄 = 요청: docs/reviews/rebuttal_w1h_v08_recheck_request_20261217.md.
근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
시작 전에 1저자에게 추론 강도를 묻는다. '좁은 재확인' 이니 요청서가 정한 범위만 본다.
HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계로 적는다).
끝나면 네 가지에 커밋하고 Claude 인계 ZIP 을 만든다 — 반입할 커밋의 패치 (git format-patch <PIN>..codex/review-w1h-v08-recheck-1217) · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋).
그리고 1저자에게 ZIP 이름 · 판정 한 줄을 알린다.
```
