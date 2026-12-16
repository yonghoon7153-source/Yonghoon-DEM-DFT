# 좁은 재확인 요청 (Codex · agy 두 창) — 수영 3D Wave 1H 도구 v0.3 + 등록 §8-A A-6 (W1H-FIX2-RECHECK-1216)

- 리뷰 핀 = 이 요청서를 담은 커밋 — sha 는 첫 프롬프트에 적음 (가지 `claude/stoic-knuth-NObVQ-backup`).
- **요청 ID** = W1H-FIX2-RECHECK-1216 · **지난 회차** = W1H-FIX-RECHECK-1215 (리뷰 핀 `ab735a239` · 요청서 `docs/reviews/rebuttal_w1h_fix_recheck_request_20261215.md` · 판정 `docs/reviews/codex_review_w1h_fix_recheck_20261215.md` · `docs/reviews/agy_review_w1h_fix_recheck_20261215.md` · 대조표 · 고침 계획 `docs/reviews/rebuttal_compare_w1hfix_20261216.md` §4 F1–F7 · 1저자 12-16 *"다 권고대로해"*).
- **고친 것** (본 세션 조수 · 시험 먼저 · 커밋 제목 앞 낱말로 적음 — 반입하면 번호가 바뀐다):
  - 'Tests first: Wave 1H tool v0.3 …' — 새 시험 test_38–49 (빠른 12) · test_16b (무거운 1) · 고정물 (등록 높이 · `bytes_after` · 14c `w1h_window`) · test_25 마지막 경우 (숫자를 상세 기록에서 읽음).  v0.2 도구에서 Ran 54 · 실패 10 · 오류 3 · 건너뜀 2.
  - 'Wave 1H tool v0.3: …' — `scripts/suyoung_3d_wave1h.py` sha256 `800eca66d93dac7647714bf0bf67044c26e901d236c222b6e11df73ebc926352` (v0.2 = `6da7bd13…`) · 시험 sha256 `14aed867b74dc00b9a28ccdddcc5090ce381a3b298405b1592a52a839c862e91`.
  - 'Registration 8-A A-6: …' — 등록 `preregistration_draft.md` 에 8 줄 더함 · 0 줄 지움 (발사 뒤 · 결과 전 두 번째 개정 · 문턱 · `τ²_geom16` 정의 · 판정표 · 우선순위 무변경).
  - 증거 `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v03_fix_evidence_20261216/README.md` (시험 수 · 변이 시험 · 두 창 증거 스크립트 다시 돌린 앞 · 뒤 표).
- **지금 상황**: 14c 결과 열람 0 건 (요청자 기준 · 리포에 14c 수치 없음).  v0.2 로 낸 CPU 단계 결과는 채택하지 않는다 (등록 §8-A A-6).  GPU 두 팔의 현재 상태는 요청자가 보지 않았다 [미확인 · 고침 계획 §5 = 12-16 저녁 끝 예상].  이 재확인이 GO 면 1저자 GO 뒤 서버 블록 v0.3 (리포 밖) 으로 CPU 단계 넷 + 평가를 `post_v03/` 에 v0.3 하나로 낸다.
- **반박 창** = Codex · agy 두 창에 같은 요청서.  이번 회차의 다른 창 판정문은 열어 보지 않는다 (지난 회차 판정은 배경으로 읽어도 됨) · agy = Antigravity 표지.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| 각 창의 **지난 회차 지적**이 v0.3 · A-6 으로 닫혔는가 — Codex HF-P101 · HF-P102 · HF-P201 · H-P201 잔여 / agy W1HFX-P2-01 · 02 · 03 · 04 · P3-01 / SELF-240 (닫힘 · 부분 · 열림) | 다른 창 지적의 처분 · 대조 |
| v0.3 이 **새것을 들여왔는가** (정상 입력 거부 · 판정표 · 우선순위 변화 · 동결 함수 우회 · 열람 경계 위반 · 사유 허용 목록 밖으로 새는 입력 문자열 · 숫자) | GPU 두 팔 · 서버 블록 v0.3 (리포 밖 · GO 뒤) · 실제 14c 상태 파일 · CUDA 커널 |
| 남긴 것 (§2) 의 처분이 받아들일 만한가 | 문턱 · 정의 · 판정표 (바꾸지 않음) · VRAM 사전 점검 (W1HPA-P201) · Windows 이식 (W1HPC-P203) |

## 1. 지적 → 고친 자리

| 원장 (바깥 ID) | 무엇 | 고친 자리 (v0.3) · 시험 |
|---|---|---|
| W1HFC-P101 (HF-P101) | 저장 자릿수 밖의 한 칸 (4.5762 → 4.57620001) 으로 수송 HOLD → GO | 관통 · 수렴 행의 `τ²` · `φ` · `σ` = `Fraction(str(v)) × 10^d` 정수 (d = 4 · 5 · 6) 인지 구간 검사 전에 · 아니면 양 관문 `TECH_ERROR` (`row_storage_off_precision`) · 반올림 채택 · `φ/σ` 대체 없음 · 말단 0 · 지수 표기 허용 · 자릿수 상수는 잠긴 생산자 `compute_voxel_metrics_and_tau2` 를 무작위 작은 침대 여섯에 직접 돌려 대조 (test_38 · 39) |
| W1HFC-P102 (HF-P102) · W1HFA-P203 (W1HFX-P2-03) | 같은 148 층의 다른 창 (상태 · 추가 창 0.026 / t16 0.025) · 영수증 `floor_plane_box` ↔ `k_exp/nx` 미대조 (0.10 통과) | 14c: 상태 파일 원정밀도 양 끝 = `t16` 양 끝 = `w1h_window` 양 끝 (정확히 같음 · `w1h_window` 필수) · 수신 `floor_plane_box` = 등록 `k_exp/nx` (`1e-6`) · 층 수 검사 유지 · 봉인 12c 새 칸 요구 없음 (test_40 · 41) |
| W1HFC-P201 (HF-P201) · W1HFA-P202 (W1HFX-P2-02) · SELF-240 · W1HPC-P203 잔여 | 사유 문자열에 입력 숫자 (0.061390) · 문자열 (CANARY) · TECH 때 비교 수치 잔류 · `RUN_TAU2_16` 계산 뒤 오류에 `tau2_geom16` · offsets 잔류 | 공개 사유 = 유한 허용 목록 (`WAVE1H_REASON_SCOPES` 17 · `WAVE1H_REASON_CODES` 654 · 계획 sha256 에 들어감) 의 고정 코드 · 목록 밖 머리 = `unlisted_reason` · `TECH_ERROR` 공개 평가 기록 = 비교 수치 · 기계 · 수송 사유 없음 · `RUN_TAU2_16` · `EVAL_W1H` 콘솔과 `<out>.refused.json` = 코드만 (평가 콘솔에 판정 낱말 없음 · GO 와 HOLD 모두 rc 0) · 숫자 · 원문 = `<기록>.detail.json` (A-6: 결과 파일처럼 다룸) · 출력 전체 검사 (실수 0 · 정수는 rc 만 · 문자열은 고정 낱말 또는 허용 코드 · CANARY 0) (test_42 · 43 · 44) |
| W1HFA-P201 (W1HFX-P2-01) | API 빈 `adopted_tools={}` 가 `None == None` 으로 통과 | 주어진 채택 묶음 = manifest 코드 5 줄 (키 셋 · 이 도구 hex · 등록 1G 핀 · 등록 생산자 핀) · API · CLI 같은 검사 · 결속도 (test_45) |
| W1HFA-P204 (W1HFX-P2-04) | `.out` · `.err` CR · BOM 미검사 · 손상 tgz `ReadError` | `tree_cr` · `tree_bom` · `member_cr` · `member_bom` · `tgz_unreadable:<형>` (예외 없음 · 트리 결과 유지) (test_46) |
| W1HFA-P301 (W1HFX-P3-01) | `grid[2] > 0` 만 · 선택 키 삭제 통과 | `grid[2]` = 등록 높이 (12c 232 · 14c 269 · 무거운 test_16b 가 잠긴 생산자 초기 상태에서 네 팔 확인) · `load_target_nz_expected` · `voxel_load.tau_grid` · `bytes_after` (정수 = `bytes`) 필수 (test_47 · 16b) |
| W1HPC-P201 잔여 (H-P201) | 실패 재시도 뒤 옛 성공 파일 · 거부 기록 공존 | `RUN_TAU2_16 --run-id` → 결과에 `w1h_run` {run id · 도구 sha256} (없음 · 형식 밖 = 계산 전 `REFUSED_RUN_STAMP`) · `EVAL_W1H --run-id` (없음 = `TECH_ERROR`) = 14c `t16` · 12c 재계산 (결속) 모두 그 표지 · 입력 옆 `<입력>.refused.json` = `TECH_ERROR` · 블록 쪽 (새 폴더 `post_v03/` · `afterok` · run id 하나) = 등록 A-6 (test_48 · 49) |

## 2. 남긴 것 (알려진 한계 · 처분)

| 항목 | 처분 |
|---|---|
| API 를 run id 없이 부를 때 | 표지 대조를 하지 않고 `run_stamp_scope = NOT_CHECKED` 로 적음 (상태 파일 없을 때 `PARTIAL_NPZ_NOT_CHECKED` 와 같은 꼴) · CLI 두 명령은 run id 필수 — 받아들일 만한가 = Q1 |
| 허용 목록 밖의 사유 머리 | `unlisted_reason` (원문은 상세 기록) — 정보는 줄고 입력은 새지 않음 = Q2 |
| 상세 기록 `<기록>.detail.json` | 숫자 · 원문 사유 · 입력 파일 이름을 담음 → A-6: 결과 파일과 같게 다룸 (첫 비교 수치 열람 전에는 열지 않음 · 회수 묶음에 함께 들어가도 같음) = Q3 |
| 서버 블록 v0.3 | 리포 밖 · 이 재확인 GO 뒤 (고침 계획 §4 · §5) — 리포 안에 Wave 1H 블록 없음 |
| `PREFLIGHT_RAM` · `PREFLIGHT_VRAM` · `HYGIENE_CHECK` 출력 | 바꾸지 않음 (기계 메모리 숫자 · 파일 이름 = 결과 수치 아님) |
| W1HPA-P201 (VRAM) · W1HPC-P202 · W1HPC-P203 (Windows) · W1HPA-P206 | 지난 회차 처분 그대로 |

## 3. 요청자가 돌린 것 (요청자 보고 · 이 컨테이너)

- 시험: v0.3 = Ran 54 · OK · 건너뜀 2 (Python 3.11.18 · NumPy 2.4.6 과 3.10.20 · 1.26.4) · `W1H_HEAVY=1` 54/54 (103.374 s · 3.11.18 판에서 한 번) · 동결 1G 20/20 (두 판) · `--check-w1h` = `CHECK_W1H_OK` · `v0.3` · 계획 sha256 `d1e5f40b…` (두 판 같음).  고치기 전 (v0.2) 같은 시험 = 실패 10 · 오류 3.
- 변이 시험 (새 관문 하나씩 끄기): 20 개 중 20 개 잡힘.
- 두 창 증거 스크립트 (리포 밖 사본 · 원 출력은 커밋 안 함 · 앞 · 뒤 표 = 증거 README §4):
  - Codex `verify.py` = 고치지 않고 그대로 · rc 0 · 27 행 · 두 번 돌려 바이트 같음.  반례 행 19 · 22 · 25 = `GO/GO` → `TECH/TECH` · 16 · 17 = 사유에 숫자 · CANARY 없음 · TECH 행 (12–15 · 24 · 26 · 27) = rel `null` · 나머지 (정상 · 정수 구간 기준 10,240 · 봉인 1F 128 / 1G 54 · 결속 124 · 중복 키 · 필수 칸 320 · HOLD 대조) 같음.
  - agy `verify_w1h_fix_recheck.py` = v0.3 에서 돌리려고 고친 사본 (지문 두 줄 · 판 낱말 · S3 다섯 단언 → 출력 · S4 에 run id 와 표지) · rc 0.  S1 실제 생산자 호환 오류 0 · S2 정상 `GO/GO` · CE-1 … CE-14 그대로 (CE-1 코드 8 = 7 + `registered_grid:receipt_grid_z`) · S3 다섯 탐침 모두 거부 쪽 · S4 CLI `FULL GO` rc 0.
- 잠긴 생산자 3 · 동결 1G · Wave 1H · 1G 자료 바이트 변경 0 — 같은 구간 (ab735a239 → 핀) 의 `docs/data/` 변경은 다른 트랙 (코팅 C-0 회수 `docs/data/coating_stage3b0_c0_diag_20261215/` 13 파일) 뿐이고 이 요청 밖이다.

## 4. 돌릴 명령 (서버 없이)

```bash
python3 scripts/test_suyoung_3d_wave1h.py                 # 52 통과 + 2 건너뜀 (요청자 보고)
W1H_HEAVY=1 python3 scripts/test_suyoung_3d_wave1h.py     # 54/54
python3 scripts/test_suyoung_3d_wave1g.py                 # 20/20
python3 scripts/suyoung_3d_wave1h.py --check-w1h
sha256sum scripts/suyoung_3d_wave1h.py scripts/test_suyoung_3d_wave1h.py scripts/suyoung_3d_wave1g.py scripts/suyoung_3d_am_benchmark.py scripts/suyoung_3d_stage4_dev.py scripts/additives.py
git diff --stat ab735a239 HEAD -- scripts docs/data   # Wave 1H 로 바뀐 코드 = scripts/suyoung_3d_wave1h.py · 그 시험뿐 (다른 트랙 커밋의 파일은 이 요청 밖 · docs/data 변경 = 코팅 C-0 회수 13 파일뿐)
git diff ab735a239 HEAD -- docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md   # 삭제 0 줄
python3 -B -W default docs/reviews/codex_w1h_fix_recheck_evidence_20261215/verify.py   # Codex 지난 증거 (그대로 돌아감)
```

## 5. 질문

- **Q1** API 를 run id 없이 부르면 `run_stamp_scope = NOT_CHECKED` 표지만 남기는 것 (CLI 는 필수) 이 W1HFA-P201 과 같은 'API 우회' 부류로 보이는가.  권고 = 받아들임 (표지 · CLI 필수 · 블록은 CLI 만 씀).
- **Q2** 허용 목록 밖 머리를 `unlisted_reason` 으로 내는 꼴이 '고정 코드만' 요구를 채우는가.  권고 = 채움 (출력은 두 유한 목록에서만 나옴).
- **Q3** 상세 기록을 결과 파일과 같은 열람 경계 안에 두는 처분 (A-6 · 첫 비교 수치 열람 전에는 열지 않음) 이 §8-A A-1 과 맞는가.  권고 = 맞음.
- **Q4** `grid[2]` 등록 높이 (14c 269) 를 상수로 두는 것 — 근거 = 등록 §2-1 직접 산출 + test_16b (잠긴 생산자 초기 상태 네 팔).  권고 = 받아들임.

## 6. 지킬 것

- 서버 접속 · 잡 · 새 시뮬레이션 런 없음 (CPU 시험 · 작은 합성 반례만).
- 문턱 · 정의 · 판정 · 숫자를 바꾸지 않는다 · 잠긴 생산자 · 동결 1G 도구 · 봉인 자료 0 바이트 무변경.
- 열지 말 것 (제한 자료): Rint ② σ `verdict_results.json` · W_ad 23 런 ③ 판정 · 트랙 B 12-07 54 런 결과 · `docs/reviews/w_ad_req04_order_estimate_20261208.md`.
- 판정문 · 증거에 서버 주소 · 포트 · 계정 · 개인 경로 · 노드 이름 · 서버 별칭 · 개인 이름을 쓰지 않는다.
- HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계).
