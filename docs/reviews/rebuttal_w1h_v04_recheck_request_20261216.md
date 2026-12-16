# 좁은 재확인 요청 (Codex · agy 두 창) — 수영 3D Wave 1H 도구 v0.4 + 등록 §8-A A-7 (W1H-V04-RECHECK-1216)

- 리뷰 핀 = 이 요청서를 담은 커밋 — sha 는 프롬프트에 적음 (가지 `claude/stoic-knuth-NObVQ-backup`).
- **요청 ID** = W1H-V04-RECHECK-1216 · **지난 회차** = W1H-FIX2-RECHECK-1216 (리뷰 핀 `5c14c273d` · 요청서 `docs/reviews/rebuttal_w1h_fix2_recheck_request_20261216.md` · 판정 `docs/reviews/codex_review_w1h_fix2_recheck_20261216.md` (HOLD) · `docs/reviews/agy_review_w1h_fix2_recheck_20261216.md` (GO · Antigravity 표지) · 대조 · 고침 계획 `docs/reviews/rebuttal_compare_w1hfix2_20261216.md` §4 G1–G4 · 1저자 12-16 *"권고대로해"*).
- **고친 것** (본 세션 조수 · 시험 먼저 · 커밋 제목 앞 낱말로 적음 — 반입하면 번호가 바뀐다):
  - 'Tests first: Wave 1H tool v0.4 …' — 새 시험 test_50–54 (빠른 5) · 기존 시험 · 고정물 무변경 (시험 파일 285 줄 더함 · 0 줄 지움).  v0.3 도구에서 Ran 59 · 실패 5 · 오류 0 · 건너뜀 2.
  - 'Wave 1H tool v0.4: …' — `scripts/suyoung_3d_wave1h.py` sha256 `7979f812668d450f91f5f2a7f501f5d9f11db04851f6d65adda868bf40fdd474` (v0.3 = `800eca66…`) · 시험 sha256 `2916b45752b3dc9f3db89ee916a6c7921d249b5aa3aee64ce666e1dfdf209e5f` (변이 시험 보탬 넷 포함 · 증거 README §3).
  - 'Registration 8-A A-7: …' — 등록 `preregistration_draft.md` 에 2 줄 더함 · 0 줄 지움 (발사 뒤 · 결과 전 세 번째 개정 · 문턱 · `τ²_geom16` 정의 · 판정표 · 우선순위 무변경).
  - 증거 `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v04_fix_evidence_20261216/README.md` (시험 수 · 변이 시험 · 두 창 증거 스크립트 앞 · 뒤 표 · 요청 밖 확인).
- **지금 상황**: 14c 결과 열람 0 건 (요청자 기준 · 리포에 14c 수치 없음).  v0.3 으로 낸 CPU 단계 결과는 채택하지 않는다 (지난 회차 Codex HOLD · 등록 §8-A A-7).  GPU 두 팔의 현재 상태는 요청자가 보지 않았다 [미확인].  이 재확인이 GO 면 1저자 GO 뒤 서버 블록 v0.4 (리포 밖) 로 CPU 단계 넷 + 평가를 새 폴더 `post_v04/` 에 v0.4 하나로 낸다 (A-6 절차 그대로).
- **반박 창** = Codex · agy 두 창에 같은 요청서.  이번 회차의 다른 창 판정문은 열어 보지 않는다 (지난 회차 판정은 배경으로 읽어도 됨) · agy = Antigravity 표지.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| 각 창의 **지난 회차 새 지적**이 v0.4 · A-7 로 닫혔는가 — Codex H2F-P101 (원장 W1HGC-P101 · HF-P101 잔여) · H2F-P201 (W1HGC-P201) / agy W1HFX2-P2-01 (W1HGA-P201) · W1HFX2-P3-01 (W1HGA-P301) (닫힘 · 부분 · 열림) | 다른 창 지적의 처분 · 대조 |
| v0.4 가 **새것을 들여왔는가** (정상 입력 거부 · 판정표 · 우선순위 변화 · 동결 함수 우회 · 열람 경계 위반 · 허용 목록 밖으로 새는 입력 문자열 · 숫자 · 새 출력 꼴에 경로 · 숫자) | GPU 두 팔 · 서버 블록 v0.4 (리포 밖 · GO 뒤) · 실제 14c 상태 파일 · CUDA 커널 |
| 남긴 것 (§2) 의 처분이 받아들일 만한가 | 문턱 · 정의 · 판정표 (바꾸지 않음) · VRAM 사전 점검 (W1HPA-P201) · Windows 이식 (W1HPC-P203) · 지난 회차에 닫힌 항목 (새 반례가 없으면) |

## 1. 지적 → 고친 자리

| 원장 (바깥 ID) | 무엇 | 고친 자리 (v0.4) · 시험 |
|---|---|---|
| W1HGC-P101 (Codex H2F-P101 · P1) · W1HFC-P101 · W1HPC-P101 잔여 | JSON 원문 `4.5899999999999998` (저장 자릿수 4 를 넘음) 을 로더가 float `4.59` 로 바꿔 v0.3 자릿수 검사 통과 → 두 시드 `GO/GO` (원문 정수 검산 = 문턱 미달) · API 에 `Decimal('4.5900000000000001')` 도 같은 길 | `EVAL_W1H`: JSON 입력마다 바이트 한 번 · 같은 글을 두 번 풂 (`load_json_strict_twin_w1h` = float 객체 + 십진 쌍둥이 `parse_float=Decimal`) · 쌍둥이의 관통 · 수렴 행 (`t16` offsets · 수신 `voxel_load` · 12c 재계산 포함) 에서 `τ²` · `φ` · `σ` 소수 자릿수 (말단 0 제외 · 지수 표기 허용) > 4 · 5 · 6 = 그 역할의 입력 오류 `row_storage_raw_off_precision` (양 관문 `TECH_ERROR`) · 그 파일은 더 가지 않음 · 십진으로 담지 못하는 토큰 = `json_decimal_out_of_range` · API: `Decimal` = 제 자릿수 (float 변환 전) · `str` · `Fraction` = 저장 수 아님 · 통과한 행만 동결 수송 계산으로 (`raw_rows_off_precision_w1h` · `_stored_digits_ok_w1h` · `_eval_pair_w1h`) · test_50 (Codex 처방 그대로) · test_51 |
| W1HGC-P201 (Codex H2F-P201 · P2) · W1HPC-P203 잔여 (stderr) | 출력 상위 경로가 일반 파일이면 `RUN_TAU2_16` · `EVAL_W1H` 가 rc 1 · stdout 빔 · stderr 에 traceback 과 경로 | `main()` 최외곽에서 쓰기 실패 (기록 · 상세 기록 · 콘솔) = 고정 코드 기록 하나 (`status OUTPUT_WRITE_FAILED` · `output_write_failed[:<형>]` · rc 2) · stderr 비어 있음 (콘솔 자체가 실패하면 그 기록만 stderr) · `EVAL_W1H` 상세 기록 먼저 · `RUN_TAU2_16` 거부 표지 먼저 · 예외 이름 목록에 `FileExistsError` · test_52 (stderr 도 시험) |
| W1HGA-P201 (agy W1HFX2-P2-01 · P2) | API `adopted_tools` 의 Wave 1H 도구 sha 가 형식 (64-hex) 만 맞으면 통과 → `'0' * 64` 로 `GO/GO` | API 의 채택 도구 sha = 실행 중인 도구 파일 sha256 (CLI `verify_manifest_w1h` 와 같은 대조) · 아니면 `adopted_tools_not_running_tool:wave1h_tool_sha256` (`adopted_tools_errors_w1h` · 평가 · 결속 모두) · test_53 |
| W1HGA-P301 (agy W1HFX2-P3-01 · P3) | 14c `w1h_window["rule"] = "intersect"` 가 `GO/GO` | `rule == "own_window_each_arm"` 정확히 · 아니면 `window_chain:w1h_window_rule_not_own` (`check_window_chain_w1h`) · test_54 |

사유 허용 목록: 범위 17 그대로 · 코드 654 → 702 (새 코드 6 · `output_write_failed:<형>` 38 · 기존 네 꼴에 `FileExistsError` 4).  계획 sha256 (`--check-w1h`) = `1e015cefaa0867b24faaff6dc261e0d680275d5e6ffeb4e7c9940b50da3e7142`.

## 2. 남긴 것 (알려진 한계 · 처분)

| 항목 | 처분 |
|---|---|
| CLI 에서 원문 자릿수가 어긋난 파일 | 받지 않음 (그 파일에서 숫자를 만들지 않음) → 그 시드는 상태 파일을 읽지 않고 `check_scope = PARTIAL_NPZ_NOT_CHECKED` · 판정 `TECH_ERROR` (중복 키 같은 다른 입구 오류와 같은 꼴) = Q1 |
| 원문 자릿수 규칙의 범위 | 관통 · 수렴 행의 `τ²` · `φ` · `σ` 만.  다른 전정밀도 칸 (압력 · `Φ` · `f_AM` · `KE` · 집계 `tau2_geom16`) 의 원문은 보지 않음 = Q2 |
| 출력 쓰기 실패 | rc 2 (`TECH` 와 같은 수) · 같은 경로의 옛 파일은 지우지 않음 (A-6 · A-7 = 실행마다 새 폴더) · stdout 이 쓰는 도중 끊기는 파이프는 시험 안 함 [미시험 · 닫힌 stdout 은 시험함] = Q3 |
| API 의 `str` · `Fraction` 값 · 통과 못 한 행 | 저장 수 아님 (v0.3 도 `str` 은 거부 · `Fraction` 은 v0.3 에서 동결 수송 계산의 `Decimal(str())` 이 예외) · 통과 못 한 행이 있으면 그 짝의 수송 계산을 하지 않음 (상세 기록에도 `rel` 없음) = Q4 |
| 서버 블록 v0.4 | 리포 밖 · 이 재확인 GO 뒤 — 리포 안에 Wave 1H 블록 없음 |
| `PREFLIGHT_RAM` · `PREFLIGHT_VRAM` · `HYGIENE_CHECK` 출력 | 바꾸지 않음 (콘솔 쓰기 실패 처리만 같이 받음) |
| API 를 run id 없이 부를 때 (`NOT_CHECKED`) · W1HPA-P201 · W1HPC-P202 · W1HPC-P203 (Windows) · W1HPA-P206 | 지난 회차 처분 그대로 |

## 3. 요청자가 돌린 것 (요청자 보고 · 이 컨테이너)

- 시험: v0.4 = Ran 59 · OK · 건너뜀 2 (Python 3.11.18 · NumPy 2.4.6 과 3.13.18 · 2.5.3 — 서버 판 3.10.20 · 1.26.4 는 이 컨테이너에 없음) · `W1H_HEAVY=1` Ran 59 · OK (97.652 s · 3.11.18 판에서 한 번) · 동결 1G 20/20 (두 판) · `--check-w1h` = `CHECK_W1H_OK` · `v0.4` · 계획 sha256 `1e015cef…` (두 판 같음) · pyflakes 경고 0.  고치기 전 (v0.3) 같은 시험 = 실패 5 (test_50–54 · 각자 첫 반례에서).
- 변이 시험 (새 관문 하나씩 끄기): 1 회 17 중 13 · 못 잡은 넷에 'mutation-test addition' 보탬 · 2 회 17 중 17.
- 두 창 증거 스크립트 (리포 밖 사본 · 원 출력은 커밋 안 함 · 앞 · 뒤 표 = 증거 README §4):
  - Codex `boundary.py`: 먼저 고치지 않고 v0.3 사본에서 돌려 판정 증거와 바이트 같음 (51 행).  v0.4 = 사본 두 곳 고침 (`public_ok` 의 판 낱말 `v0.3` → `v0.4` · 도구 고정 낱말 `PARTIAL_NPZ_NOT_CHECKED` 더함) · rc 0 · 51 행 · stderr 0 B · 두 번 같음.  45 행 같음 · 다른 6 행 = 2 (API `Decimal` `GO/GO` → `TECH/TECH`) · 13 (코드 654 → 702) · 45 (`…9990` `TECH` 유지 · 사유 코드 · 범위) · **46 (`…9998` `GO/GO` → `TECH/TECH`)** · **49 · 51 (쓰기 실패 rc 1 · traceback · 표식 → rc 2 · 고정 코드 · 없음)**.
  - Codex `integer_check.py`: 사본 (입력 경로 · v0.3 결함을 단언하던 끝 줄만 고침) · rc 0 · 정수 같음 · `…9998` 보고 판정 `GO` → `TECH_ERROR`.
  - agy `verify_w1h_fix2_recheck.py`: 사본 (리포 경로 · 지문 두 줄 · 판 낱말 · 계획 sha · 허용 목록 크기 654 → 702 · v0.3 결함을 단언하던 S3 두 줄 → 출력) · rc 0 · `VERIFY_W1H_FIX2_RECHECK_ALL_OK` · 두 번 같음 · S3 W1HFX2-P2-01 · P3-01 = `GO/GO` → `TECH/TECH` · S0 · S1 은 판 값만 바뀜 (지문 · `v0.4` · 계획 sha · 빠른 시험 59 · 코드 702) · S2 · S4 같음.
  - 지난 회차 Codex `verify.py` (고치지 않고 그대로): rc 0 · 27 행 모두 Codex 의 v0.3 출력 (`posix/legacy.stdout`) 과 같음.
- 요청 밖 확인 (리포 밖 스크립트 · 증거 README §5): 봉인 1F 128 · 1G 54 행을 원문 십진으로 = 어긋남 0 · 원문 `123456789012345678.1234` (4 자리 · float 가 자릿수를 잃음) = `TECH/TECH` (구간 규칙) · 말단 0 5,000 개 = `GO/GO` · 기계 관문 경계 44 곳 주변 원문 토큰 179,916 개 = float `GO` · 원문 `HOLD` 0 [⛔ 정정 12-16 — 엄격 `<` 경계만 · 포괄 하한 `0 ≤ KE` 누락 · 두 창 반례 `-1e-324` · `-1e-400` = `GO/GO` · `SELF-244` · 대조표 `docs/reviews/rebuttal_compare_w1hv04_20261216.md`] · 닫힌 stdout = rc 2 · 기록은 stderr.
- 잠긴 생산자 3 · 동결 1G · Wave 1F / 1G 봉인 자료 바이트 변경 0.  지난 핀 `5c14c273d` 부터 `scripts/` 변경 = 도구 · 시험뿐 · `docs/data/` 변경 0.  그 앞 핀 `ab735a239` 부터 `docs/data/` 변경 = 다른 트랙 (코팅 C-0 회수 `docs/data/coating_stage3b0_c0_diag_20261215/` 13 파일 더함) 뿐이고 이 요청 밖이다.

## 4. 돌릴 명령 (서버 없이 · 읽기만)

```bash
python3 scripts/test_suyoung_3d_wave1h.py                 # 57 통과 + 2 건너뜀 (요청자 보고)
W1H_HEAVY=1 python3 scripts/test_suyoung_3d_wave1h.py     # 59/59
python3 scripts/test_suyoung_3d_wave1g.py                 # 20/20
python3 scripts/suyoung_3d_wave1h.py --check-w1h          # CHECK_W1H_OK · v0.4 · plan_sha256 1e015cef…
sha256sum scripts/suyoung_3d_wave1h.py scripts/test_suyoung_3d_wave1h.py scripts/suyoung_3d_wave1g.py scripts/suyoung_3d_am_benchmark.py scripts/suyoung_3d_stage4_dev.py scripts/additives.py
git diff --stat 5c14c273d HEAD -- scripts docs/data      # 도구 · 시험뿐 · docs/data 0
git diff --name-status ab735a239 HEAD -- docs/data        # 코팅 C-0 회수 13 파일뿐 (이 요청 밖)
git diff 5c14c273d HEAD -- docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md   # A-7 · 2 줄 더함 · 0 줄 지움
python3 -B -W default docs/reviews/codex_w1h_fix_recheck_evidence_20261215/verify.py   # 지난 회차 Codex (그대로 · 27 행)
```

지난 회차의 두 창 스크립트 (`docs/reviews/codex_w1h_fix2_recheck_evidence_20261216/boundary.py` · `integer_check.py` · `docs/reviews/agy_w1h_fix2_recheck_evidence_20261216/verify_w1h_fix2_recheck.py`) 는 v0.3 판 낱말 · 지문 · 개수를 고정하거나 v0.3 결함을 단언하므로 그대로는 멈춘다 — 요청자가 고친 곳은 증거 README §4 첫머리에 한 줄씩 적었다 (리포 밖 사본에서).

## 5. 질문

- **Q1** CLI 가 원문 자릿수가 어긋난 입력 파일을 받지 않아 (숫자를 만들지 않음) 그 시드가 `PARTIAL_NPZ_NOT_CHECKED` 로 적히는 꼴이 받아들일 만한가.  권고 = 받아들임 (판정은 양쪽 `TECH_ERROR` · 고정 코드 · 다른 입구 오류와 같은 꼴 · 고침 계획 G1 '통과한 값만 기존 계산 경로로').
- **Q2** 원문 자릿수 규칙을 행 (`τ²` · `φ` · `σ`) 에만 거는 것으로 이 부류가 닫히는가.  권고 = 닫힘 — 근거: 다른 칸의 관문은 등록 상수 · 5 자리 봉인 12c 값과 한 칸씩 비교하므로 경계가 짧은 십진이고, 가장 짧은 표기 (float 를 읽는 방식) 는 그 경계를 넘지 못한다 [추론 · 요청 밖 확인 179,916 토큰 0] · 짝 평균 압력은 한 칸 관문들이 통과하면 따라 통과 [추론] · 여러 행이 곱해지는 수송만 경계가 길다 (H2F-P101).  다른 칸에서 뒤집힘을 찾으면 그 칸도 같은 규칙에 넣는다.
- **Q3** 쓰기 실패를 rc 2 로 (판정 `TECH` 와 같은 수) · `EVAL` 상세 기록 먼저 · 거부 표지 먼저 · 옛 파일은 지우지 않음 (새 폴더 규칙) 이 '고정 코드 · 비영 종료' 요구를 채우는가.  권고 = 채움.
- **Q4** API 에서 `str` · `Fraction` 을 저장 수가 아닌 것으로 거부하고, 통과 못 한 행이 있으면 그 짝의 수송 계산을 하지 않는 것 (상세 기록에도 수송 숫자 없음) 이 '직접 API 도 float 변환 전에 같은 검사 · 통과한 값만 기존 경로로' 를 채우는가.  권고 = 채움 (JSON 읽기는 `Decimal` 만 만든다).

## 6. 지킬 것

- 서버 접속 · 잡 · 새 시뮬레이션 런 없음 (CPU 시험 · 작은 합성 반례만).
- 문턱 · 정의 · 판정 · 숫자를 바꾸지 않는다 · 잠긴 생산자 · 동결 1G 도구 · 봉인 자료 0 바이트 무변경.
- 열지 말 것 (제한 자료): Rint ② σ `verdict_results.json` · W_ad 23 런 ③ 판정 · 트랙 B 12-07 54 런 결과 · Stage 2B 결과 · `docs/reviews/w_ad_req04_order_estimate_20261208.md` · Wave 1H 14c 결과 (리포에 없음).
- 판정문 · 증거에 서버 주소 · 포트 · 계정 · 개인 경로 · 노드 이름 · 서버 별칭 · 개인 이름을 쓰지 않는다.
- HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계).
