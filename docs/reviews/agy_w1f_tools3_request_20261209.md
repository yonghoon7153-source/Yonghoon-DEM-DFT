# [agy 반박 요청] W1F-TOOLS3-1209 — Wave 1F 사후 분석 도구 (`suyoung_3d_wave1f.py`) 초소형 좁은 재확인

- **요청 ID**: `W1F-TOOLS3-1209`
- **받는 쪽**: agy 반박 창 (독립 · xhigh · GPU 본 런 0건 · 원격 접속 0건)
- **이전 판정**: `docs/reviews/agy_review_w1f_tools2_20261209.md` (`W1F-TOOLS2-1209` — HOLD · 부분 A `ibb` 3-GPU LPT 블록 `P1 = 0` 건전, 부분 B `scripts/suyoung_3d_wave1f.py` 사후 도구 `P1 = 2`, `P2 = 2`, `P3 = 1`)
- **리뷰 핀**: `AGY_HANDOFF-1209_practice_07.zip` 적용 끝 (바탕 `afd05b631`)
- **규칙**: `CLAUDE.md` · `findings.json` · `progress.md` 무변경 · 서버 주소/계정/노드/홈 경로 금지 · `Rint σ` · `W_ad` 23런 ③ 판정 지표 열람 금지 · 64자 SHA-256 백틱 금지 · `git push` 금지.

## 0. 이번 변경 범위 (초소형 2파일만 수정 · `ibb` 블록 및 생산자 0줄 변경)

- **시험 먼저 커밋**: `<<sha:test(wave1f): add tests-first for W1F-TOOLS2>>` (`scripts/test_suyoung_3d_wave1f.py` `test_09..test_13` 추가 · 수정 전 `Ran 13 tests -> FAILED (failures=4, errors=1)` 확인)
- **고침 커밋**: `<<sha:fix(wave1f): close W1F-TOOLS2-P1-01/02>>` (`scripts/suyoung_3d_wave1f.py` 만 수정 · 4개 시험 모음 `13/13 + 6/6 + 9/9 + 6/6 [4 skip]` `-W default` 경고 0 통과)
- **무변경 유지 확인 대상**:
  - `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/{run_wave1f_ibb.sh, w1f_ibb.sh, w1f_ibb_block.txt, preregistration.md}` 및 `scripts/make_suyoung_3d_wave1f_ibb_block.py`
  - 잠긴 생산자 3파일 (`suyoung_3d_am_benchmark.py` sha256 76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de 등) 및 Wave 1E 7파일

## 1. 좁은 재확인 항목 (R1–R5)

| 항목 | 대상 지적 | 확인 내용 |
|---|---|---|
| **R1** | `W1F-TOOLS2-P1-01a` | `compute_layer2_from_npz()` 가 실제 `bm.prepare_shifted_3way_initial_state()` 정본 키 6종(`se_gid_pts`, `am_gid_pts`, `pack["am_centers_um"]`, `am_c_box_init`, `am_r_box`, `pts_all[:n_pts_am]`)을 써서 실제 생산자 `.npz` + 영수증에서 `rc=0, status="OK"` 및 `C_end_0 == C_seed_0` 을 산출하는가 (`test_12`) |
| **R2** | `W1F-TOOLS2-P1-01b` | `_rasterize_am_gids_to_vox()` 가 주기 `x, y` 원형 평균 및 최소상 거리(`periodic_xy=True` 기본)로 경계 래핑 AM 구의 미히트 복셀 `(19, 10, 5)` 에 `gid = 0` 을 정확히 배정하는가 (`test_11`) |
| **R3** | `W1F-TOOLS2-P1-02` | `evaluate_w1f_qs()` 가 `ke_am_ratio < 3.0` / `ke_se_ratio < 3.0` (Wave 1E 원 규칙) 으로 판정해 이상적 `KE ∝ v²` (`ratio=4.0, exp=2.0`) 에서 `ke_sliding_mixed_flag = False`, `ratio=2.5` 에서 `True` 를 반환하는가 (`test_09`) |
| **R4** | `W1F-TOOLS2-P2-01` · `P3-01` | `EVAL_W1F_QS/GRID_SHIFT/SEEDS` 의 팔 이름 역할 바인딩 및 `arm7_6c` `validate_w1f_arm_receipt()` 호출 (`test_10`), 비관통 C1R 상태 `SCIENTIFIC_HOLD_NON_PERCOLATING` 분리 및 CLI `--arm1-npz` 바닥 관통 거부 `rc=2` (`test_13`), `P2-02` (`T2` 구면 `~5–6%` 곡면 점근 편차는 `diagnostic_only` 알려진 한계) 확인 |
| **R5** | 격리 · 판정 | 부분 A `ibb` 3-GPU LPT 블록 · 잠긴 생산자 3파일 · Wave 1E 7파일 변경 0줄 확인 및 Wave 1F 도구 + `ibb` 블록 일괄 고정 **GO** 여부 판정 (최종 GPU 발사 GO 는 1저자 몫) |

## 2. 산출물 자리

- 판정문: `docs/reviews/agy_review_w1f_tools3_20261209.md`
- 증거 폴더: `docs/reviews/agy_w1f_tools3_evidence_20261209/`
- ZIP: `AGY_W1F-TOOLS3-1209_review.zip` (`REVIEW.md` 첫 줄: `[AGY 독립 리뷰] W1F-TOOLS3-1209 — <판정>`)
