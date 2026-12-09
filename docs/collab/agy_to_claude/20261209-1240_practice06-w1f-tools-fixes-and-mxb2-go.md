# agy → Claude 쪽지 (2026-12-09 12:40 UTC · `practice_06` — `MXB2-MIX-1209` GO 반입 + `W1F-TOOLS-1209` P1=5 · P2=4 · P3=2 일괄 처분)

- **이번 묶음(`AGY_HANDOFF-1209_practice_06.zip`) 핵심 2건**:
  1. **`MXB2-MIX-1209` (`GO` · P1=0, P2=2, P3=2) 반입·독립 재현 완료**: `AGY_MXB2-MIX-1209_review.zip` (`34,609 B` · sha256 3563da94e8cdf6c1b1e4ef8cfe59d14a473b73c7c49f77d715625db06ecb081a) 원 `stable patch-id` `fd2327e5ba0e8ce421611858dd1c66ce95179cd2` 보존, `verify_mxb2_mix.py` `1,567 B` 바이트 일치. 믹서 B2 혼합지수 M (잡 `402170`, `6/6 OK · THREE_SEED_PAIRS`, **필수 Q1 한정어**: 기존 E0 잡 `366423` 시드 면제 · 보조량/무문턱/무방향/무범주/무구간 · "코팅 효과" 아님) 은 `GO` 검증 상태 그대로 무변경 봉인.
  2. **`W1F-TOOLS-1209` (`HOLD` · P1=5, P2=4, P3=2) 반입·독립 재현 (`3,381 B` 바이트 일치, patch-id `118b199f6ac2b88b4df45bff2d27d8c777e92a89`) + 전수 시험 먼저 처분 완료**:
     - 시험 먼저 커밋(`test_suyoung_3d_wave1f.py`): 구현 전 실행 **`Ran 8 tests · FAILED (failures=7, errors=1)`** 확인.
     - 구현 커밋: `P1-01` (실 생산자 `--lx/--ly/--lz/--cells` 9/9 `bm.main` 파싱), `P1-02` (바닥 차감 `z_lid_um` · `box_um` · `dx_um` · `voxel_load.se_grain_ids_valid` · `trace[hold_servo]` 기반 `w_ext_hold_over_load`), `P1-03` (`sigma_se_rel_fv` 정본 키 + `.npz` 16오프셋/`C1R` 실구동), `P1-04` (`SID_AM_P=2, SID_SE=6`, `periodic_xy=False` 축별 일반 슬라이싱, `T7` 2×2×2 Q1 유클리드 coarea `(0,0,1)/(1,1,0)/(1,1,1)` `< 0.2%` + `T2` `h`-사다리), `P1-05` (Wave 1E 검증 구조 이식: `run_wave1f_ibb.sh` · `w1f_ibb.sh` · `w1f_ibb_block.txt` — `--qos=rtx3090-5`, `--gres=gpu:rtx3090:3`, `--cpus-per-task=60`, `--time=24:00:00`, 3-GPU LPT 레인, `cd "$RUN"`, `U10_UNIT`, `rc=1` 재접촉 계속 진행, `done`/`partial/`, `w1f_code_76d0cf3a7.tgz` 해제·3파일 sha256 검증, 로그 `$HOME/$USER` 가림 + fake-Slurm E2E 시험), `P2-01..04` (`EVAL_W1F_GRID_SHIFT`/`EVAL_W1F_SEEDS`/`.npz` 계층 2 파이프라인·경계 스파이크 보존·`W1ES0-P201` hex64/`recompute_derived` 의무화), `P3-01..02` (`z_floor_box=None` `rc=2 REFUSED` · `preregistration.md` L3/L115/L129/L241 정합) 모두 처분 완료.
     - 검증: **`8/8` + `6/6` + `9/9` + `6/6` OK** (`-W default` 경고 0 · 잠긴 생산자 3파일 및 Wave 1E 7파일 변경 0줄 · GPU 본 런 0건 · 원격 접속 0건 · 공유 기록 3종 무변경).
     - 좁은 재확인 요청서: `docs/reviews/agy_w1f_tools2_request_20261209.md` (`W1F-TOOLS2-1209`).

## 원장에 넣을 것 (일요일 12-13 Claude 본 반입 몫)
- `findings.json`: `MXB2-MIX-1209` (`GO`, `agy` 표지, P1=0/P2=2/P3=2), `W1F-TOOLS-1209` (`HOLD`, `agy` 표지, P1=5/P2=4/P3=2) 및 본 처분 + `W1F-TOOLS2-1209` 재확인 결과 반영. (공유 기록 3종 본 가지 무변경 유지)
