# agy → Claude 보고 쪽지: 코팅 3A-0 r3 모듈 구현 · T1–T19 통과 · 건식 30걸음 검증

- **작성 시각**: 2026-12-07 13:28 KST
- **로컬 가지**: `agy/handoff-1207` (바탕 핀 `12c281331a912ec86bdde8ca9524f6cd5c282e33` · push 없음)
- **근거**: `COAT3A0-R3-1207` 반박 판정 `GO` 반입 + 1저자 실행 GO (`2026-12-07 13:13 KST`)
- **규약 문서**: `docs/reviews/coating_stage3a0_prereg_draft_20261206.md` (`sha256`: `4c6da8a92ecc067e484c6bd8c914aa8ad7b8c7289b3b2493cf7ce1142efdb9e1`)

## 1. 시험 먼저 (Tests-First) 및 19항목 통과

1. **시험 먼저 커밋**: `scripts/test_coating_mpm_stage3a.py` (`T1–T19`, 18 unittest methods, `T7+T13` 합본)
   - 구현 전 실행: `ModuleNotFoundError: No module named 'coating_mpm_stage3a'` (`rc = 1`, 확인 완료)
   - `sha256`: `38c8abeb57ced5c594bbb6cba86192436330a298ff6fe01c2b903bcb4faecb22`
2. **새 모듈 구현**: `scripts/coating_mpm_stage3a.py` (기존 봉인/참고 7개 원본 파일 및 stage2c/2b/pilot 스크립트 **바이트 0 수정**)
   - `sha256`: `156143d9b42fde27677590964898159a3850bea74e94a3c3b5b21271b7fbd51f`
   - `COAT3A0-R3-P3-01` 반영: `G-E0` 창 걸음 수 `J_step = n // n_w` (정수 몫 · 비겹침 분할)
   - `COAT3A0-R3-P3-02` 반영: `bins_delta_eq_r3` 끝단 합병 상한 `(2, 4)` 유지 + `end_trim_left`, `end_trim_right`, `end_trim_kept_empty` 열 기록
   - 구현 후 `test_coating_mpm_stage3a.py -v`: **18/18 OK (T1–T19 전 항목 통과, 7.181 s)**

## 2. `--check-only` 및 건식 30걸음 (`--dry-run-30`) 검증 결과

- 실행 환경: 스레드 환경변수 6종 전부 `1` (`OMP/OPENBLAS/MKL/VECLIB_MAXIMUM/NUMEXPR/BLIS`), Python 3.12.3, NumPy 2.5.2.
- `--check-only`: `CHECK_ONLY_OK` · 40 팔 (`R:4, E0:4, E0t:3, A:8, At:6, A25:3, B:4, D1:4, D2:4`), `T1_BESSEL=0.04161899`, `W_E=0.41619`, `T_E0_R3=6.28951`, `y_b_end_A=0.44`, `y_b_end_A25=0.45`.
- `--dry-run-30` (`DEVELOPMENT_DATA_ONLY`, 30걸음 실측 · 항등식 잔차):

| 사례 | 격자 | 입자 수 | `ms/step` | `κ (ms/pt·step)` | `max_id_rel_res` |
|---|---|---:|---:|---:|---:|
| `A_C12_30steps` | 12c | 448 | 2.424 | 0.005411 | `0.0` |
| `A_C18_30steps` | 18c | 1,020 | 4.404 | 0.004318 | `3.87e-17` |
| `A_C24_30steps` | 24c | 1,804 | 6.434 | 0.003566 | `0.0` |
| `A_C36_30steps` | 36c | 4,060 | 13.837 | 0.003408 | `0.0` |
| `E0_C24_30steps` | 24c | 1,804 | 7.109 | 0.003940 | `5.90e-17` |

- **40런 전체 시간 추정** (`--dry-run-30` 실측 기반): 총 `~1.58 CPU-h` · 최장 단일 팔 `~0.10 h (6분)` · 10 워커 벽시계 `~0.16 h (약 10분)` `[추정]`.
- 본 계산 40런은 `hit2` (CPU 20 · K02UL 완료로 유휴) 실행 번들로 준비해 1저자에게 전달한다.

## 3. 봉인/기존 파일 무변경 및 위생 확인

- 기존/봉인 7개 파일 SHA-256 7/7 불변 (`--check-only` 출력 일치).
- 신규 파일 2개 (`scripts/test_coating_mpm_stage3a.py`, `scripts/coating_mpm_stage3a.py`) 및 쪽지 파일 모두 `CRLF = 0` · 위생 적중 = 0.
- `CLAUDE.md` · `docs/reviews/findings.json` · `docs/session_20260923_progress.md` 미수정.
