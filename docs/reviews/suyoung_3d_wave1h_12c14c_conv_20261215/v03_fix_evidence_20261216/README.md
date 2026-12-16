# 수영 3D Wave 1H 도구 v0.3 고침 증거 (12-16 · W1H-FIX-RECHECK-1215 → v0.3)

- **지위**: 조수 작성 · 시험 먼저 · 표지 그대로 (`DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014` · `physics_result false` · `stage3_go false` · `three_dimensional_go false`).  14c 결과 열람 0 건 · 서버 접속 0 · 잡 제출 · 취소 0 · 새 시뮬레이션 런 0.
- **근거**: 두 창 판정 (Codex `docs/reviews/codex_review_w1h_fix_recheck_20261215.md` · agy `docs/reviews/agy_review_w1h_fix_recheck_20261215.md`) · 고침 계획 `docs/reviews/rebuttal_compare_w1hfix_20261216.md` §4 F1–F7 (1저자 12-16 *"다 권고대로해"*).
- **바탕** = `4da692a39` (가지 `claude/stoic-knuth-NObVQ`).  커밋 넷 (제목 앞 낱말): 'Tests first: Wave 1H tool v0.3 …' → 'Wave 1H tool v0.3: …' → 'Registration 8-A A-6: …' → 이 문서와 요청서.  반입하면 커밋 번호가 바뀌므로 아래 sha256 으로 확인한다.
- **도구** `scripts/suyoung_3d_wave1h.py` v0.2 `6da7bd138141117c24c1752ad7d36500244c0d981463a25d6e2b36236d0a852e` → **v0.3 `800eca66d93dac7647714bf0bf67044c26e901d236c222b6e11df73ebc926352`** · 시험 `scripts/test_suyoung_3d_wave1h.py` `14aed867b74dc00b9a28ccdddcc5090ce381a3b298405b1592a52a839c862e91` · 계획 sha256 (`--check-w1h`) `d1e5f40b4cc972ba3aeffe16a095162dae2fe5e6b7a95814657bfacfe52b0591` (Python 3.11.18 과 3.10.20 에서 같음).

## 1. 시험 수

| 도구 판 | 환경 | 결과 |
|---|---|---|
| v0.2 + 새 시험 (시험 먼저 커밋) | Python 3.11.18 · NumPy 2.4.6 | Ran 54 · 실패 10 (test_38–47) · 오류 3 · 건너뜀 2 (무거운 둘) |
| v0.3 | Python 3.11.18 · NumPy 2.4.6 | Ran 54 · OK · 건너뜀 2 |
| v0.3 | Python 3.10.20 · NumPy 1.26.4 (서버 판) | Ran 54 · OK · 건너뜀 2 |
| v0.3 `W1H_HEAVY=1` (한 번) | Python 3.11.18 · NumPy 2.4.6 | Ran 54 · OK (103.374 s) |
| 동결 Wave 1G 시험 | 두 환경 | 20/20 |
| `--check-w1h` | 두 환경 | `CHECK_W1H_OK` · `v0.3` · 생산자 핀 참 |

- v0.2 에서 새 시험이 실패한 이유 (옳은 이유인지 본 것): test_38 · 40 · 41 · 45 · 47 = 반례가 `GO` (기대 `TECH_ERROR`) · test_39 = 저장 자릿수 상수 없음 (`None`) · test_42 · 44 = 공개 기록 · 콘솔에 `0.06139` · test_43 = 거부 기록에 `4.321` · test_46 = CR 든 `.out` 이 `HYGIENE_OK` · 오류 셋 = test_25 · 48 (`detail_sink` · `run_id` 인자 없음) · test_49 (`--run-id` 선택지 없음 → argparse 종료 2).
- 기존 시험 39 개 (빠른 것) 는 새 고정물 (등록 높이 232 · 269 · `bytes_after` · 14c `w1h_window`) 로 v0.2 에서도 그대로 통과 — 고정물 변경은 v0.2 판정에 영향이 없다.  test_25 는 마지막 경우만 바뀜: 바꾼 `t16` 창에 맞춘 `w1h_window` 한 줄을 더하고, 사유에서 읽던 숫자 `npz_full_precision=149` 를 이제 상세 기록에서 읽는다 (공개 사유 = 고정 코드 `layers_mismatch`).
- 무거운 test_16b (새): 잠긴 생산자 `RUN_3WAY` 인자 그대로 초기 상태의 `nz` = 14c `s101` 269 · `s202` 269 · 12c `s101` 232 · `s202` 232 (`WAVE1H_REGISTERED_GRID_Z` 와 같음).

## 2. 고침 ↔ 시험 ↔ 원장

| # | 원장 (바깥 ID) | v0.3 | 시험 |
|---|---|---|---|
| F1 | W1HFC-P101 (HF-P101) | 관통 · 수렴 행의 `τ²` · `φ` · `σ` 가 `Fraction(str(v)) × 10^d` 정수 (d = 4 · 5 · 6) 인지 구간 검사 전에 · 어긋나면 `row_storage_off_precision` (`TECH_ERROR`) · 말단 0 · 지수 표기는 같은 수 | test_38 (4.59 → 4.59000001 · 4.59022 · 원점 행 · φ · σ 한 칸) · test_39 (생산자 `compute_voxel_metrics_and_tau2` 무작위 침대 여섯 = round(raw, d) 이고 d ± 1 아님 · 봉인 1F 128 행 · 1G 54 행 통과) |
| F2 | W1HFC-P102 (HF-P102) · W1HFA-P203 (W1HFX-P2-03) | 14c: 상태 파일 원정밀도 양 끝 = `t16` 창 양 끝 = `w1h_window` 양 끝 (정확히) · `w1h_window` 필수 · 수신 `floor_plane_box` = 등록 `k_exp/nx` (6 자리 허용폭 `1e-6`) · 층 수 검사 그대로 · 봉인 12c 에 새 칸 요구 없음 | test_40 (바닥 0.026 · 같은 148 층 · 상단 +1e-9 · `w1h_window` 없음) · test_41 (전체를 바닥 0.10 으로 옮긴 기록 · 0.025 + 2e-6) |
| F3 | W1HFC-P201 (HF-P201) · W1HFA-P202 (W1HFX-P2-02) · SELF-240 · W1HPC-P203 잔여 | 공개 사유 = 유한 허용 목록 (`WAVE1H_REASON_SCOPES` 17 · `WAVE1H_REASON_CODES`) 의 고정 코드 · 머리가 목록에 없으면 `unlisted_reason` · `TECH_ERROR` 공개 평가 기록 = 비교 수치 · 기계 · 수송 사유 없음 · `RUN_TAU2_16` · `EVAL_W1H` 콘솔과 `<out>.refused.json` = 코드만 · 숫자 · 원문 = `<기록>.detail.json` | test_42 (API: Φ 차이 · CANARY 표지 · manifest 입구 오류) · test_43 (`RUN_TAU2_16` 거부 다섯 꼴 + 계산 뒤 삭제 + 성공 콘솔) · test_44 (`EVAL_W1H` 콘솔 · 파일 · 상세 · `VERIFY_REUSE`) |
| F4 | W1HFA-P201 (W1HFX-P2-01) | 주어진 채택 도구 묶음 = manifest 코드 5 줄 (키 셋 정확 · 이 도구 hex · 등록 1G 핀 · 등록 생산자 핀) · API 와 CLI 같은 길 | test_45 (`{}` · 키 빠짐 · 생산자 하나 빠짐 · hex 아님 · 1G 핀 아님 · 키 더함 · 결속 `{}` · manifest 채택 묶음 대조) |
| F5 | W1HFA-P204 (W1HFX-P2-04) | `.out` · `.err` CR · BOM = `tree_cr` · `tree_bom` · `member_cr` · `member_bom` · 읽을 수 없는 묶음 = `tgz_unreadable:<형>` (예외 없음) · 묶음이 깨져도 트리 결과는 남음 | test_46 (CRLF · BOM · 묶음 안 · 손상 · 반쯤 잘림 · 빈 파일) |
| F6 | W1HFA-P301 (W1HFX-P3-01) | 수신 `grid[2]` = 등록 높이 (12c 232 · 14c 269) · `load_target_nz_expected` · `voxel_load.tau_grid` · 출처 `bytes_after` (정수 = `bytes`) 필수 | test_47 (1 · 270 · 280 · 12c 240 · 세 키 삭제 · `bytes_after` 참 / 문자열 · 결속 쪽) · test_16b |
| F7 | W1HPC-P201 잔여 (H-P201) | `RUN_TAU2_16 --run-id` (없음 · 형식 밖 = 계산 전 `REFUSED_RUN_STAMP`) 가 결과에 `w1h_run` {run id · 도구 sha256} · `EVAL_W1H --run-id` (없음 = `TECH_ERROR`) = 14c `t16` 과 (결속을 거쳐) 12c 재계산이 그 표지 · 입력 옆 `<입력>.refused.json` = `TECH_ERROR` · API 에 run id 가 없으면 `run_stamp_scope = NOT_CHECKED` 표지 | test_48 (API) · test_49 (CLI 전 과정: 네 상태 파일 · manifest · run id = `FULL` · `THIS_RUN` · `GO/GO` · rc 0 · 그 뒤 옆 거부 기록 둘 · run id 없음 · 다른 run id = 모두 `TECH_ERROR` · 성공 뒤 거부한 재시도가 옛 성공 파일 옆에 거부 기록을 남기는 순서) |

## 3. 변이 시험 (새 관문 하나씩 끄기 · 리포 밖 사본 · 도구 파일은 매번 원바이트로 되돌림)

20 개 중 20 개를 해당 시험이 잡음: F1 자릿수 · F2 창 사슬 · F2 상태 파일 양 끝 · F2 등록 바닥 · F3 TECH 수치 공개 · F3 원문 사유 공개 · F3 `RUN_TAU2_16` 거부 전체 기록 · F3 `EVAL_W1H` 콘솔 전체 기록 · F4 채택 묶음 · F5 CR / BOM · F5 묶음 예외 · F6 높이 · F6 `tau_grid` · F6 `load_target_nz_expected` · F6 `bytes_after` · F7 표지 대조 · F7 옆 거부 기록 · F7 결속 표지 · F7 run id 형식 · F7 run id 필수.  (17 개는 실패, 3 개는 오류로 잡힘 — 콘솔 전체 기록 · run id 형식 · run id 필수: 바뀐 출력이 시험의 다음 단계를 깨뜨린 꼴.)

## 4. 두 창 증거 스크립트를 v0.3 에 다시 돌림 (리포 밖 사본 · 원 출력은 커밋하지 않음)

먼저 같은 사본에서 v0.2 (바탕 `4da692a39`) 로 두 스크립트를 그대로 돌려 판정문의 기록과 바이트 같음을 확인했다 (Codex 27 행 = `posix/verify.jsonl` · agy 2,731 B = `verify_w1h_fix_recheck_output.txt`).

### 4-1. Codex `docs/reviews/codex_w1h_fix_recheck_evidence_20261215/verify.py` (고치지 않고 그대로 · v0.3 에서 두 번 돌려 바이트 같음 · rc 0 · 27 행)

| 행 | 경우 | v0.2 | v0.3 |
|---|---|---|---|
| 1 | 정수 구간 기준 10,240 | 받음 6,144 · 불일치 0 | 같음 |
| 2 | 봉인 호환 | 1F 128 · 1G 54 | 같음 |
| 3–4 | 결속 재생 (두 시드) | `OK` · 124 칸 · `PARTIAL_OK_NPZ_NOT_CHECKED` | 같음 |
| 5 | 정상 대조 | `GO/GO` · rel 0.039218545426099434 | 같음 |
| 6–7 | 중복 키 (두 순서) | rc 2 · 명시 사유 | 같음 |
| 8–10 | 엄격 loader | 중복 키 · 비유한 | 같음 |
| 11 | 필수 칸 320 | 모두 `TECH_ERROR` | 같음 |
| 12–15 | 등록 상수 넷 | `TECH/TECH` · rel 0.0392… 남음 | `TECH/TECH` · rel `null` (사유 문자열 같음) |
| 16 | technical_metadata | `TECH/TECH` · 사유에 0.061390 있음 | `TECH/TECH` · 없음 |
| 17 | refusal (CANARY 표지) | 사유에 CANARY 있음 | 없음 |
| 18 · 20 | 정밀도 4.5762 | `GO / SCIENTIFIC_HOLD` | 같음 |
| **19** | 정밀도 4.57620001 | **`GO/GO`** · row_check 참 | **`TECH/TECH`** · row_check 거짓 · `s101_14c:row_storage_off_precision:t16_offset` |
| 21 | 집계 다시 4.5902 | `GO / SCIENTIFIC_HOLD` | 같음 |
| **22** | 집계 다시 4.59022 | **`GO/GO`** | **`TECH/TECH`** · `row_storage_off_precision:t16_offset` |
| 23 | 바닥 0.025 (정상) | `GO/GO` | 같음 |
| 24 | 바닥 0.026 (모두) | `TECH/TECH` · 사유에 창 숫자 | `TECH/TECH` · `window_rule:window_box_not_own` (숫자 없음) · rel `null` |
| **25** | 상태 · 추가 창 0.026 / t16 0.025 | **`GO/GO`** | **`TECH/TECH`** · `window_chain:w1h_window_not_t16_window` · `window_chain:npz_window_not_t16_window` |
| 26–27 | 바닥 0.027 | `TECH/TECH` · 사유에 층 수 숫자 | `TECH/TECH` · 고정 코드 (`layers_mismatch` 등) · rel `null` |

### 4-2. agy `docs/reviews/agy_w1h_fix_recheck_evidence_20261215/verify_w1h_fix_recheck.py` (사본을 고쳐 돌림 · rc 0)

고친 곳 (v0.3 에서 돌리기 위한 것만): ① S0 지문 두 줄 (도구 · 시험) 을 v0.3 값으로 ② `tool_version == "v0.2"` → `"v0.3"` ③ S3 다섯 탐침의 '결함 재현' 단언 → 결과 출력 ④ S4 CLI 전 과정에 run id 하나 (`w1h3_agy_rerun`) 와 Wave 1H `t16` 넷의 표지 · `--run-id` (F7 입구 · `FULL GO rc 0` 기대는 그대로) ⑤ 끝 줄 문구.

| 절 | v0.2 (원 출력) | v0.3 (고친 사본) |
|---|---|---|
| S0 | 지문 6 · `CHECK_W1H_OK v0.2` · 빠른 시험 41 (건너뜀 1) · 1G 20 | 지문 6 (v0.3 값) · `CHECK_W1H_OK v0.3` · 빠른 시험 54 (건너뜀 2) · 1G 20 |
| S1 실제 생산자 호환 | 공통 칸 43 오류 0 · 14c 시계 · `bc_fix_meta` 일치 · G1 · G3 다섯 검사 오류 0 | 같음 (v0.3 검사로도 오류 0) |
| S2 정상 | `GO/GO` | `GO/GO` |
| S2 CE-1 | `TECH_ERROR` (7 사유) | `TECH_ERROR` (8 코드 · 더한 하나 = `registered_grid:receipt_grid_z`) |
| S2 CE-2 … CE-14 | 닫힘 · 막힘 · CE-8/9 알려진 한계 | 같음 |
| S3 W1HFX-P2-01 | EVAL `GO/GO` · 결속 `OK` | EVAL `TECH/TECH` · 결속 `TECH_ERROR` |
| S3 W1HFX-P2-02 | TECH 인데 d_phi 0.02 · 계산 뒤 오류에 tau2 4.321 남음 | d_phi `None` · 기록에 0.02 없음 · tau2 `None` · offsets 0 · 4.321 없음 |
| S3 W1HFX-P2-03 | 바닥 0.10 `GO/GO` | `TECH/TECH` · `s101_14c:floor_plane_box_not_registered` |
| S3 W1HFX-P2-04 | CR / BOM `.out` = `HYGIENE_OK` · 손상 tgz = `ReadError` 예외 | `HYGIENE_VIOLATION` (`tree_bom:bom.out` · `tree_cr:crlf.out`) · 손상 tgz = `HYGIENE_VIOLATION` (`tgz_unreadable:ReadError`) · 예외 없음 |
| S3 W1HFX-P3-01 | `grid[2] = 1` `GO` · 키 삭제 층 검사 `[]` | `TECH_ERROR` · `layers:receipt_load_target_nz_expected_missing` · 평가 `TECH_ERROR` |
| S4 | 1G 불변식 · CLI `FULL GO` rc 0 · manifest 없음 rc 2 · 중복 키 rc 2 · 등록 차이 (`4d88d1f3b..ab735a239`) 삭제 0 · 대상 3 파일 위생 0 | 같음 (CLI 는 run id · 표지를 더해) |

## 5. 잠긴 파일 · 바뀐 파일

- 잠긴 생산자 3 · 동결 1G = 바탕과 sha256 같음: `suyoung_3d_am_benchmark.py` `76d0cf3a…` · `suyoung_3d_stage4_dev.py` `3556aa8f…` · `additives.py` `e2278250…` · `suyoung_3d_wave1g.py` `2ed364ec…`.
- 바뀐 파일 (바탕 `4da692a39` 부터) = 도구 · 시험 · 등록 (8 줄 더함 · 0 줄 지움) · 이 문서 · 요청서뿐.  `docs/data/` 변경 0.
- v0.3 7 줄 manifest (블록이 만들 것 · 이 컨테이너에서 `verify_manifest_w1h` 오류 0 · 채택 묶음 오류 0): 생산자 3 · 1G 도구 = 위 값 · 도구 `800eca66…` · 봉인 t16 `bf77851d…` (s101) · `5b82d2e6…` (s202) — v0.2 manifest 와 도구 한 줄만 다르다.

## 6. 남긴 것 · 한계

- API 를 run id 없이 부르면 표지 대조를 하지 않고 `run_stamp_scope = NOT_CHECKED` 로 적는다 (상태 파일 없을 때 `PARTIAL_NPZ_NOT_CHECKED` 와 같은 꼴).  CLI `EVAL_W1H` · `RUN_TAU2_16` 은 run id 가 없으면 거부한다.
- 허용 목록 밖의 사유 머리는 `unlisted_reason` 으로 나간다 (원문은 상세 기록에) — 정보는 줄지만 입력 숫자 · 문자열은 공개 사유에 들어갈 수 없다.
- 상세 기록 (`<기록>.detail.json`) 은 숫자와 원문 사유 · 입력 파일 이름을 담는다 → 등록 A-6 대로 결과 파일과 같게 다룬다 (첫 비교 수치 열람 전에는 열지 않음 · 회수 묶음에 함께 들어가도 같음).
- 리포 안에 Wave 1H 서버 블록이 없다 (등록 §7 · A-5: 블록 = 리포 밖).  F7 의 블록 쪽 (새 폴더 `post_v03/` · `afterok` · run id 하나) 은 등록 A-6 에 적었고, 블록 v0.3 자체는 재확인 GO 뒤 (고침 계획 §4 · §5).
- `PREFLIGHT_RAM` · `PREFLIGHT_VRAM` 출력 (기계 메모리 숫자 · GPU 잡 단계) 과 `HYGIENE_CHECK` 위반 목록 (파일 이름) 은 바꾸지 않았다 — 결과 수치가 아니다.  VRAM 문구 한정 (W1HPA-P201) · Windows 이식 (W1HPC-P203) 그대로.
- 무거운 시험은 Python 3.11.18 / NumPy 2.4.6 에서 한 번만 돌렸다 (3.10.20 판 = 빠른 시험 · 1G 시험 · `--check-w1h`).
- 실제 14c 상태 파일 · GPU / CUDA 실행 · 서버 블록 = [미확인] (이 고침의 범위 밖).
