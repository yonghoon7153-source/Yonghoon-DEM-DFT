# 좁은 재확인 요청 (Codex 한 창) — 수영 3D Wave 1H 도구 v0.7 + 등록 §8-A A-10 (W1H-V07-RECHECK-1216)

- 리뷰 핀 = 이 요청서를 담은 커밋 — sha 는 프롬프트에 적음 (가지 `claude/stoic-knuth-NObVQ-backup`).
- **요청 ID** = W1H-V07-RECHECK-1216 · **지난 회차** = W1H-V06-RECHECK-1216 (리뷰 핀 `3dcd5d45f` · 요청서 `docs/reviews/rebuttal_w1h_v06_recheck_request_20261216.md` · 판정 Codex `docs/reviews/codex_review_w1h_v06_recheck_20261216.md` (HOLD · 새 P1 1) · agy `docs/reviews/agy_review_w1h_v06_recheck_20261216.md` (GO · Antigravity 표지) · 처분표 `docs/reviews/rebuttal_w1h_v06_disposition_20261216.md` §3 FIX-1–5 · 1저자 12-16 *"권고대로해"* = §4 Q1 FIX-1–5 모두 · Q2 (가)).
- **반박 창 = Codex 한 창** (agy 토큰 소진 · 1저자 12-16).  원장 ID (`W1HJC-*` · `W1HJA-*`) = 처분표 §2 — 본 세션이 원장에 넣는다.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| 지난 회차 새 지적이 v0.7 · A-10 으로 닫혔는가 — Codex H6-P101 (W1HJC-P101 · P1) · H6-P201 (W1HJC-P201) · H6-P202 (W1HJC-P202) · H6-P301 (W1HJC-P301) / agy W1HV06-P2-01 (W1HJA-P201) · W1HV06-P2-02 (W1HJA-P202) · W1HV06-P3-01 (W1HJA-P301) (닫힘 · 부분 · 열림) | agy 창 (이번 회차 없음) · agy 지적의 agy 쪽 재확인 |
| 재개방 넷의 잔여가 위 고침으로 닫혔는가 — W1HIC-P102 (H5-P102) · W1HIC-P202 (H5-P202) · W1HHC-P101 (H4-P101) · W1HHC-P201 (H4-P201) | GPU 두 팔 · 서버 블록 v0.7 (리포 밖) · 실제 14c 상태 파일 · CUDA 커널 |
| v0.7 이 **새것을 들여왔는가** (정상 생산자 출력 · 정상 JSON 입력의 판정 · 판정표 · 우선순위 · 동결 함수 우회 · 허용 목록 밖으로 새는 글 · 숫자 · 출력 꼴 · 기록 들여다보기의 비용) | 문턱 · 정의 · 판정표 (바꾸지 않음) · VRAM 사전 점검 (W1HPA-P201) · Windows 이식 (W1HPC-P203) · 지난 회차에 닫힌 항목 (새 반례가 없으면) |
| 남긴 것 (§2) 의 처분 · A-10 의 CPU 다시 돌리기 문장이 받아들일 만한가 | 14c 결과 · CPU 다시 돌리기 산출 (열지 않음) |

## 1. 고친 것 · 지금 상황

- **고친 것** (본 세션 조수 · 시험 먼저 · 커밋 제목 앞 낱말 — 반입하면 번호가 바뀐다):
  - 'Tests first: Wave 1H tool v0.7 …' — 새 시험 test_66–69 (빠른 4) · 기존 시험 · 고정물 무변경 (지운 줄 0).  v0.6 도구에서 Ran 74 · 실패 4 · 건너뜀 2 (각자 첫 반례에서).
  - 'Wave 1H tool v0.7: …' — `scripts/suyoung_3d_wave1h.py` sha256 `fcfa559fead96bd88b6beea67652a695c54a4f2063683b0c546976b6dbe99654` (v0.6 = `074ed2ce…`) · 시험 sha256 `9506ab057ea9c6d8104a5367687627c5a862f0f68ff993e4fc855aee53ccdbf6` (같은 부류 하위 사례 하나 · 변이 시험 보탬 포함 · 증거 README §1 · §4) · 계획 sha256 `9854bf4d195f7fffcbca86d7cc26a94575773e0fdd1d993e56296aa791e8bd56`.
  - 'Registration 8-A A-10: …' — 등록 `preregistration_draft.md` 에 2 줄 더함 · 0 줄 지움 (발사 뒤 · 결과 전 여섯 번째 개정).
  - 증거 `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v07_fix_evidence_20261216/README.md` (시험 수 · 하위 사례 v0.6 ↔ v0.7 · 변이 시험 · 두 창 증거 다시 돌림 · 지난 회차 증거 · HOLD 부류 대조 · 실제 Python 3.14.5 하네스).
- **지금 상황**: 14c 결과 열람 0 건 (요청자 기준 · 리포에 14c 수치 없음).  v0.2–v0.6 으로 낸 CPU 단계 산출은 없다 (1저자 12-16 sacct 의 Wave 1H 잡 = v0.1 발사 블록 일곱뿐 · v0.3–v0.6 블록은 만든 적이 없고 v0.2 블록은 돌린 적이 없다) · v0.1 CPU 산출 (12c 재계산 둘) 은 채택하지 않는다 (지우지 않고 그대로 둠 · A-7).  1저자 12-16 sacct (상태만): 14c GPU 팔 s101 (412123) COMPLETED 0:0 · s202 (412124) RUNNING · v0.1 12c 재계산 둘 COMPLETED 0:0 · v0.1 후처리 둘 · 평가 하나 PENDING JobHeldUser.
- **CPU 다시 돌리기 = 이 재확인과 같은 때** (1저자 12-16 Q2 (가) · 등록 A-10): 서버 블록 v0.7 (리포 밖) 이 맨 앞에서 위 일곱 잡을 다시 읽어 다르면 멈추고, 보류된 v0.1 잡 셋만 번호 · 이름 · 상태를 확인한 뒤 취소하고 (도는 GPU 팔은 건드리지 않음), CPU 단계 넷 (r101 · r202 · t16 h1 · t16 h2) 을 새 폴더 `post_v07/` 에 v0.7 하나로 낸다 (run id 하나 · t16 h2 = afterok 그 GPU 잡 · 산출은 열지 않음).  평가 (`EVAL_W1H`) = 이 재확인 GO 와 1저자 GO 뒤 따로 한 줄 · 14c 결과 열람 = 그 뒤.  **이 재확인이 CLI 경로에 닿는 새 P1 을 내면 `post_v07/` 산출은 채택하지 않는다** (v0.3–v0.5 와 같은 처리 · A-10).

### 1-1. 지적 → 고친 자리

| 원장 (바깥 ID) | 무엇 | 고친 자리 (v0.7) · 시험 |
|---|---|---|
| W1HJC-P101 (Codex H6-P101 · P1) · 재개방 W1HIC-P102 · W1HHC-P101 | 숫자 칸의 tuple 하위 형 (`__float__` 가 있는 NamedTuple) 을 컨테이너로 걸은 뒤 동결 검사가 숫자로 읽음 — KE `Reading('-1e-400')` GO/GO (상태 파일 넷 · `FULL`) · 수송 동률 `Printed('4.5900000000000001')` GO/GO | API 기록의 값을 **컨테이너를 들여다보기 전에** `type()` 으로 읽음 (`_value_kind_w1h` · `isinstance()` 는 객체 제 `__class__` 를 묻는다) — dict · list · tuple 은 정확히 그 형만 들여다봄 · 그 밖 (tuple · list · dict 하위 형 · `__class__` 흉내 · 정확히 str 이 아닌 dict 열쇠 · 제 안에 든 컨테이너) = `raw_number_type` → 그 짝은 더 가지 않음 · 보통 tuple · list 의 필수 칸 · 저장 자릿수 코드 그대로 · test_66 (+ 12c 결속: v0.6 은 C1R 의 tuple 하위 형이 **결속됨** · v0.7 TECH) |
| W1HJC-P201 (Codex H6-P201 · P2) · W1HJA-P301 (agy W1HV06-P3-01 · P3) | 거부한 형을 다시 읽음 — float 하위 형에 `float()` 3 · 2 번 · object 배열 `OverflowError` · 상태 · 꾸림 해시 배열 `ValueError` (API 가 기록을 못 돌려줌) | 형이 거부된 값은 더 읽지 않음 (`_stored_digits_ok_w1h` · `_gate_digits_ok_w1h` 가 종류를 먼저 봄 · 관문 칸 = 형 코드만 · 수송 행 = '저장 값 아님') · 거부된 기록은 정확한 dict · list 로만 들여다봄 · 반환용 완료 분류 = 분류기가 읽는 칸이 이름 붙은 형일 때만 (아니면 · 분류기가 예외면 `TECH_ERROR`) · 보고 전용 탈압 상태 · 시드 교차 검사 = 이름 붙은 형의 값만 · 동결 검사 안의 예외 = 그 짝 `TECH_ERROR` (`unhandled_eval_exception:<형>`) · 기록 걸음 = 크기에 선형 · test_67 |
| W1HJC-P202 (Codex H6-P202 · P2) · W1HJA-P201 (agy W1HV06-P2-01 · P2) · 재개방 W1HIC-P202 · W1HHC-P201 | 사용법 오류 + 읽는 쪽이 닫힌 stderr 파이프 = 버퍼 rc 120 (비버퍼 rc 2 · agy 3.14.10 은 둘 다 120) | 처음 실패한 표준 스트림을 실패와 함께 넘김 (`_OutputWriteFailed.stream`) · 고정 기록은 그 스트림에 다시 쓰지 않음 · 실패한 스트림 모두 조용히 함 → rc 2 (버퍼 · 비버퍼) · test_68 |
| W1HJA-P202 (agy W1HV06-P2-02 · P2) | 시작 전에 닫힌 표준 스트림: `1>&-` 에서 도움말이 stderr 로 · rc 0 (무인자 1) / `2>&-` 에서 사용법 줄이 stdout 에 고정 기록과 섞임 | 해석기의 글은 제 스트림으로만 (`_print_message` 의 다른 스트림 대체 없앰 · `error()` 는 stderr 이 없으면 argparse 의 stdout 대체 전에 멈춤) · 제 스트림이 닫혔으면 고정 기록 (step `CLI` · rc 2 · `output_write_failed:AttributeError`) 만 다른 스트림에 · test_69 |
| W1HJC-P301 (Codex H6-P301 · P3) | 요청서 W1H-V06 §3 "scripts/ 변경 = 도구 · 시험뿐" 이 넓음 | 문장 (아래 §3 그대로) |

사유 허용 목록: 범위 17 · 코드 723 그대로 (새 코드 없음).

## 2. 남긴 것 (알려진 한계 · 처분)

| 항목 | 처분 |
|---|---|
| 글 칸의 str 하위 형 (`np.str_` 등) | A-9 · A-10 그대로 글로 받는다 (A-9 의 "다른 NumPy 스칼라" = "숫자 칸의 NumPy 스칼라" 로 좁힘 · Codex Q2) — 그 형이 고친 비교 · 해시 · 글 메서드는 그 형의 것: 동결 검사가 부르다 예외면 그 짝 `TECH_ERROR` · 예외 없이 다른 답이면 그 답대로 (신원 · 상태 글 칸) · 숫자 칸에는 못 들어감 (필수 칸 · 저장 자릿수가 글을 거부) |
| API 호출자 문맥 인자 (`reuse_binding` · `reuse_inputs` · `input_errors` · `adopted_tools` · 경로 · RAM 덮어쓰기 · `detail_sink`) | 기록이 아니라 호출자가 만든 값 (CLI 는 스스로 만든다) — 형 규칙 밖 · 잘못된 형이면 예외일 수 있음 (짝 안에서 읽는 것은 짝 그물이 `TECH_ERROR` 로 받음) |
| 수송 행의 형 거부 칸 | 행 코드 `row_storage_off_precision` 이 함께 적힌다 — 처분표 FIX-2 의 '자릿수 검사를 건너뛴다' 는 '값을 읽지 않는다' 로 구현 (이유 = test_51 이 v0.4 이래 `Fraction` 행에 그 코드를 단언) · 관문 칸 = 형 코드만 |
| A-9 의 H5-P301 문안 "반환용 완료 분류는 수행한다" | 분류기가 읽는 칸이 이름 붙은 형일 때 (그 칸이 형 거부면 분류기 호출 없이 `TECH_ERROR` · A-10) |
| 형 거부 팔의 보고 전용 탈압 상태 | `UNLOAD_FV_UNKNOWN_REPORT_ONLY` (기록이 dict 가 아니면 v0.6 처럼 `MISSING`) — TECH 이면 공개 기록에 실리지 않음 |
| Python 3.14 | 실제 3.14.5 하네스 (NumPy 대역 · 해석기 · 콘솔만) 와 흉내 시험 (test_58 · test_65) 만 · 3.14 + NumPy 공식 시험 = [미확인] |
| 저장 자릿수 규칙의 범위 · 범위 밖 지수로 쓴 0 · `PARTIAL_NPZ_NOT_CHECKED` 설명 · 12c 재계산의 `w1h_window` 가 없을 때 · 출력 쓰기 실패 (rc 2 · 옛 파일 안 지움) · 입력 경로 정규화 · 사용법 오류 = argparse 그대로 (쓸 수 있으면) · API 를 run id 없이 부를 때 · W1HPA-P201 · W1HPC-P202 · W1HPC-P203 · W1HPA-P206 | 지난 회차 처분 그대로 |

## 3. 요청자가 돌린 것 (요청자 보고 · 이 컨테이너)

- **Wave 1H 관련 변경은 도구와 시험뿐이며 잠긴 생산자와 동결 1G 는 동일하다.**  (바탕 `4934665d8` 부터: 도구 322 줄 더함 · 83 줄 지움 · 시험 540 줄 더함 · 0 줄 지움 · 등록 A-10 2 줄 더함 · 증거 README · 이 요청서 · `docs/data/` 변경 0 · 생산자 셋 `76d0cf3a…` · `3556aa8f…` · `e2278250…` · 동결 1G `2ed364ec…` = 바탕과 sha256 같음.)
- 시험: v0.7 = Ran 74 · OK · 건너뜀 2 — Python 3.10.20 · NumPy 1.26.4 (서버 판 · 리포 밖 가상 환경) · 3.11.18 · 2.4.6 · 3.13.18 · 2.5.3 세 판 · `W1H_HEAVY=1` Ran 74 · OK (3.11.18 · 229.2 s · 최종 도구 · 시험 · 경고 0) · 동결 1G 20/20 (세 판) · `--check-w1h` = `CHECK_W1H_OK` · `v0.7` · 계획 sha256 `9854bf4d…` (세 판 같음) · pyflakes 경고 0.  고치기 전 (v0.6) 같은 시험 = 실패 4 (test_66–69 · 각자 첫 반례).
- 변이 시험 (새 검사 하나씩 끄기 · 리포 밖 거울 사본 · 빠른 시험 전체): 1 회 28 중 20 → 보탬 (test_67 · test_68) + 도구 한 곳 (통과한 기록의 행 검사는 v0.6 그대로 읽음) → 2 회 28 중 27 (남은 하나 = 닫힌 스트림을 건너뛰지 않고 시도 = 같은 방식으로 실패 · 같은 결과 = 동등) (증거 README §4).
- 하위 사례 v0.6 ↔ v0.7 (증거 README §3): 공식 입력 넷의 KE 여섯 꼴 GO/GO → TECH · 수송 동률 tuple 하위 형 GO/GO · GO/HOLD → TECH · 12c 결속 tuple 하위 형 결속됨 → TECH · 평가기 예외 (`ValueError` · `OverflowError` · `RuntimeError`) 여러 꼴 → TECH 기록 · 제 안에 든 기록 (끝나지 않음) → TECH · 사용법 오류 깨진 stderr 버퍼 rc 120 → 2 · `1>&-` 도움말 rc 0 · 1 → 2 · `2>&-` 섞인 stdout → JSON 하나 · 대조 (0 · `Decimal` · 보통 tuple · 4.59 · NumPy float64) 판정 같음.
- 두 창 증거 스크립트 (증거 README §5 · 원 출력 커밋 안 함): Codex `api.py` 23 줄 중 12 줄 다름 (반례 줄 · 판 줄) · `cli.py` 28 줄 중 3 줄 (깨진 stderr 버퍼 rc 120 → 2) · `audit.py` = 리뷰 핀 지문 단언에서 rc 1 (기대대로) · agy `verify_w1h_v06_recheck.py` 사본 (리포 밖 · 13 곳) 30 줄 중 5 줄 다름 (지문 · 판 · P2-01 · P2-02 · P3-01 · 끝 줄).
- 지난 회차 증거 그대로 (증거 README §6): Codex v0.5 `numeric_cases.py` 42 줄 중 3 줄 (코드 목록만 · 판정 같음) · `streams.py` · `prior.py probe` · `boundary` (사본: 판 낱말) · 지지난 회차 `verify.py` = 모두 같음 · `binding.py` · `compare.py` = 판 줄만 · v0.5 증거 `count_boundaries.py` · `trace_gate_reads.py` = 첫 줄 (판) 만 (경계 토큰 225,016 · 받아들인 뒤집힘 0).
- HOLD 부류 직접 대조 (증거 README §7): NaN · inf · 넘침 · 빈 · 중복 · 검사 전 정규화 · 유니코드 숫자 · 공백 · 하위 형 · 다른 판본 · 크기 (20 만 겹 · 백만 원소 = 0.5 · 0.6 초).
- 실제 Python 3.14.5 하네스 (증거 README §8): 깨진 stderr 버퍼 rc 120 → 2 · `1>&-` 도움말 rc 0 → 2 · `2>&-` 섞인 stdout → 기록만.

## 4. 돌릴 명령 (서버 없이 · 읽기만)

```bash
python3 scripts/test_suyoung_3d_wave1h.py                 # 72 통과 + 2 건너뜀 (요청자 보고)
W1H_HEAVY=1 python3 scripts/test_suyoung_3d_wave1h.py     # 74/74
python3 scripts/test_suyoung_3d_wave1g.py                 # 20/20
python3 scripts/suyoung_3d_wave1h.py --check-w1h          # CHECK_W1H_OK · v0.7 · plan_sha256 9854bf4d…
sha256sum scripts/suyoung_3d_wave1h.py scripts/test_suyoung_3d_wave1h.py scripts/suyoung_3d_wave1g.py scripts/suyoung_3d_am_benchmark.py scripts/suyoung_3d_stage4_dev.py scripts/additives.py
git diff --stat 4934665d8 HEAD -- scripts docs/data      # 도구 · 시험뿐 · docs/data 0
git diff 4934665d8 HEAD -- docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md   # A-10 · 2 줄 더함 · 0 줄 지움
python3 -B -W default docs/reviews/codex_w1h_v06_recheck_evidence_20261216/api.py    # 지난 회차 Codex (그대로 · 반례 줄 11 + 판 줄이 바뀜)
python3 -B -W default docs/reviews/codex_w1h_v06_recheck_evidence_20261216/cli.py    # 지난 회차 Codex (그대로 · 깨진 stderr 버퍼 셋 rc 120 → 2)
python3 -B docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v05_fix_evidence_20261216/count_boundaries.py   # 첫 줄 (판) 만 저장 출력과 다름
python3 -B docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v05_fix_evidence_20261216/trace_gate_reads.py   # 첫 줄 (판) 만 다름
python3 -B -W default docs/reviews/codex_w1h_v05_recheck_evidence_20261216/numeric_cases.py   # 코드 목록 세 줄만 바뀜
```

지난 회차 agy 스크립트는 v0.6 지문 · 판 · 계획 sha 와 v0.6 결함 (rc 120 · 도움말 rc 0 · `ValueError`) 을 단언하므로 그대로는 멈춘다 — 요청자가 고친 곳은 증거 README §5 에 적었다 (리포 밖 사본에서).

## 5. 질문

- **Q1** FIX-1 — API 값을 컨테이너를 들여다보기 전에 `type()` 으로 읽고 (dict · list · tuple 은 정확히 그 형만) 그 밖을 `raw_number_type` 으로 하는 것이 H6-P101 (과 재개방 W1HIC-P102 · W1HHC-P101) 을 닫는가.  권고 = 닫힘 — 근거: 공식 입력 넷 (상태 파일 · run id · manifest) 의 KE 여섯 꼴 · 수송 동률 여섯 꼴 · 12c 결속 셋 모두 TECH · 대조 판정 같음 · 보통 tuple 의 필수 칸 코드 보존 (test_66 · `api.py` 재실행) · CLI (JSON) 는 이런 형을 만들지 못한다 (JSON 판정 = `cli.py` 25 줄 · `numeric_cases.py` 39 줄 같음).  숫자로 읽히는 다른 길을 찾으면 그 칸 · 형을 적어 달라.
- **Q2** FIX-2 — 거부된 값을 더 읽지 않고 (특수 메서드 호출 0) 완료 분류 · 탈압 상태 · 교차 검사를 이름 붙은 형의 값에만 · 동결 검사 안의 예외를 그 짝 `TECH_ERROR` 로 하는 것이 H6-P201 · W1HV06-P3-01 을 닫고 받아들일 만한가.  권고 = 닫힘 · 받아들임 (A-9 의 완료 분류 문장 좁힘 · 수송 행의 '저장 값 아님' 코드 = §2).
- **Q3** FIX-3 · FIX-5 — 처음 실패한 스트림을 기억해 조용히 함 · 닫힌 스트림에 글을 돌리지 않음이 H6-P202 · W1HV06-P2-01 · W1HV06-P2-02 (와 재개방 W1HIC-P202 · W1HHC-P201) 를 닫는가.  권고 = 닫힘 (버퍼 · 비버퍼 · 주 · 하위 해석기 · 둘 다 닫힘 · 3.14.5 하네스) — 실제 3.14 + NumPy 는 요청자 [미확인].
- **Q4** FIX-4 문장 (§3 첫 줄) · §2 처분 (글 하위 형 · 호출자 문맥 인자 · 수송 행 코드) · A-10 의 CPU 다시 돌리기 문장 (CPU 넷 = 이 재확인과 같은 때 · 평가 = GO 뒤 · 새 P1 이면 `post_v07/` 불채택) 이 받아들일 만한가.  권고 = 받아들임.

## 6. 지킬 것

- 서버 접속 · 잡 · 새 시뮬레이션 런 없음 (CPU 시험 · 작은 합성 반례만).
- 문턱 · 정의 · 판정 · 숫자를 바꾸지 않는다 · 잠긴 생산자 · 동결 1G 도구 · 봉인 자료 0 바이트 무변경.
- **열지 말 것 (제한 자료 · 검색 명령 안에서도 경로를 뺀다)**: Rint ② σ `verdict_results.json` · W_ad 23 런 ③ 판정 · 트랙 B 12-07 54 런 결과 (`docs/data/req03_trackb_pellet_20261207/`) · Stage 2B 결과 · `docs/reviews/w_ad_req04_order_estimate_20261208.md` · Wave 1H 14c 결과 (`out_w1h/*.json` · `post/t16_w1h_*` · `post/eval_w1h.json` · 평가 stdout · 감시 판정 · 상세 기록 `*.detail.json` — 리포에 없음).
- 판정문 · 증거에 서버 주소 · 포트 · 계정 · 개인 경로 · 노드 이름 · 서버 별칭 · 개인 이름을 쓰지 않는다.
- HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계).

## 끝. 첫 프롬프트 (1저자가 앱에 붙여넣는 것 · relay 스킬 §5-1 + §5-2 꼴 · `<PIN>` = 이 요청서를 담은 커밋 · Claude 가 채워 드린다)

### Codex 반박 창

```
너는 1저자의 GitHub 리포 yonghoon7153-source/Yonghoon-DEM-DFT 에서 일한다.
1. 처음 한 번, 새 폴더에 clone 한다 (줄끝을 바꾸지 않게 · 다음부터는 git fetch 로 받기만):
   git clone --config core.autocrlf=false https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT <폴더>
   git fetch origin claude/stoic-knuth-NObVQ-backup
   그리고 claude/stoic-knuth-NObVQ-backup 의 <PIN> 에서 네 가지 codex/review-w1h-v07-recheck-1216 을 만든다.
2. 시작 전에 CLAUDE.md 와 .claude/skills/relay/SKILL.md 를 읽는다. CLAUDE.md 가 앞선다.
3. 가지: Claude 작업 가지 = claude/stoic-knuth-NObVQ-backup (리뷰 핀 <PIN>) · 본 가지 = claude/stoic-knuth-NObVQ · 최신 인계 = docs/handoff_return_to_stoic_knuth_20261214.md.
   이 가지들과 claude/rint2-seal-20261118 에는 쓰지 않는다. 네 가지에만 로컬 커밋하고, GitHub 에 push 하지 않는다.
   넘긴 커밋은 rebase · amend 로 고치지 않는다 (고칠 것은 새 커밋). 결과는 Claude 인계 ZIP 으로 만들고, 1저자가 Claude 세션에 올려 반입시킨다.
4. 리포는 공개다: 서버 주소 · 포트 · 계정 · 홈 경로 · 동료 이름 · 메일을 리포에 쓰지 않는다.
5. 계산 서버 (CPU 큐 · GPU) 에 접속하지 않고, 잡을 발사 · 취소하지 않는다. Rint σ (verdict_results.json) 를 열어 보지 않는다.
6. 답은 한국어로 짧게. 확인 안 된 것은 [미확인], 추정은 [추정] 으로 적는다.

할 일 = 좁은 재확인 (반박 리뷰 · 이번 회차는 Codex 한 창). 요청서 docs/reviews/rebuttal_w1h_v07_recheck_request_20261216.md
(요청 ID W1H-V07-RECHECK-1216 · 리뷰 핀 = claude/stoic-knuth-NObVQ-backup 의 <PIN>) 를 읽고,
고친 사람의 설명이 아니라 diff · 시험 출력 · 네가 직접 만든 작은 반례로 판정한다.
범위 = 요청서 §0 · §1 — 지난 회차 지적 (Codex H6-P101 · H6-P201 · H6-P202 · H6-P301 · agy W1HV06-P2-01 · P2-02 · P3-01) 과
재개방 넷 (H5-P102 · H5-P202 · H4-P101 · H4-P201) 의 잔여가 닫혔는가 + v0.7 이 새것을 들여왔는가.
지난 회차 네 판정문 docs/reviews/codex_review_w1h_v06_recheck_20261216.md 과 증거 스크립트, 처분표 docs/reviews/rebuttal_w1h_v06_disposition_20261216.md 는 배경으로 읽어도 된다.
판정문 하나 = docs/reviews/codex_review_w1h_v07_recheck_20261216.md
  - 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 그 범위 (특히 CLI 경로에 닿는 새 P1 이 있는가 — 등록 A-10: 있으면 CPU 다시 돌리기 산출을 채택하지 않는다)
  - 지난 회차 지적 · 재개방 항목마다 닫힘 · 부분 · 열림
  - 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대값과 실제값)
  - 요청서 Q1–Q4 답 · 닫힌 항목 · 닫지 않은 것 · 네가 돌린 명령
증거는 docs/reviews/codex_w1h_v07_recheck_evidence_20261216/ 에 바이트 그대로 둔다.
열지 말 것 = 요청서 §6 의 제한 자료 — 검색 명령 안에서 경로를 뺀다.
ZIP 이름 = CODEX_W1H-V07-RECHECK-1216_review.zip · 그 안 REVIEW.md 첫 줄 = [CODEX 독립 리뷰] W1H-V07-RECHECK-1216 — <판정> · 둘째 줄 = 요청: docs/reviews/rebuttal_w1h_v07_recheck_request_20261216.md.
근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
시작 전에 1저자에게 추론 강도를 묻는다. '좁은 재확인' 이니 요청서가 정한 범위만 본다.
HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계로 적는다).
끝나면 네 가지에 커밋하고 Claude 인계 ZIP 을 만든다 — 반입할 커밋의 패치 (git format-patch <PIN>..codex/review-w1h-v07-recheck-1216) · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋).
그리고 1저자에게 ZIP 이름 · 판정 한 줄을 알린다.
```
