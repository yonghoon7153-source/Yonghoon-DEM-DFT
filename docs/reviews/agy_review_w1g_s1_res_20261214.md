[AGY 독립 리뷰] W1G-S1-RES-1214 — 판독 GO (Stage 1 SCIENTIFIC_HOLD 확정 지지 · Stage 2 및 14c/16c 중지 유지)
요청: docs/reviews/rebuttal_wave1g_stage1_request_20261214.md
표지: Antigravity 독립 반박 (Codex verified 아님 · 리뷰 핀 claude/sdcp-dem-manuscript-si-pqwtv8 @ d3f201e9415c2c211f32c4174e44936ee04f62ac · Codex·agy 두 창 병렬 반박 중 agy 반박 창 단독 작성)

> **필수 범위 표지 (원문 그대로 유지)**: `DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `contact_area_role: diagnostic_only` (`contact_area_gated: false`).

---

## 0. 결론 및 적용 범위

- **결론**: **`판독 GO`** — **`docs/data/suyoung_3d_wave1g_stage1_20261214/` 의 `EVAL_STAGE1` 판독(`mechanical_verdict = SCIENTIFIC_HOLD`, `transport_verdict = SCIENTIFIC_HOLD`, `stage2_eligible = false`, 원인 시드 `s202` 단독 실패) 확정 지지 · Stage 2 (`G4–G6`) 및 `14c/16c` 중지 유지** (`새 P1 = 0건 · P2 = 5건 · P3 = 3건`).
- **오독 방지 명시**: 여기서 **`판독 GO`** 는 문턱·정의·Wave 1F 봉인 자료·동결 도구를 0 바이트도 바꾸지 않고 리포 내 `return_406783/` JSON 과 봉인 Wave 1F G0 자료에서 도출한 **`SCIENTIFIC_HOLD` 판독의 수치·절차 정합성을 승인**한다는 뜻이다. **Stage 1 `GO/GO` 승인, Stage 2 진입 승인, 문턱 사후 완화 승인, 또는 3D 물리 결과 주장이 절대 아니다.**
- **범위 및 외부 `.npz` 경계**:
  - 리포 내 27개 파일(`return_406783/`), `SHA256SUMS.txt` · `RAW_SHA256_BEFORE_MASK.txt`, 봉인 Wave 1F `G0` 자료(`w1f_m3_mu25_v0025_10c_s101.json` · `tau2_geom16_all8.json`), 동결 도구 `scripts/suyoung_3d_wave1g.py` (sha256 2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a), 실행기 `w1g_run.sh`, 등록서 `preregistration_draft.md` (v2.2) 에 대한 읽기 전용 독립 재계산·반례 검증까지 수행했다. 새 GPU/CPU 런 0건, 문턱·정의·봉인 자료 0 바이트 무변경 `[직접 재현]`.
  - 상태 파일(`.npz`)은 리포 밖에 있으므로, `.npz` 원 바이너리 해시(`G1–G3`), `.npz` 입자 기반 `SE+AM` 바닥 검산(`G1–G3`), 및 `.npz` 로부터 `RUN_TAU2_16` / `C1R` 재계산은 리포만으로 재현할 수 없는 **`[외부 아카이브 · 미확인]`** 경계로 명시 유지한다(단, `G0` 의 `g0_c1r_and_floor_evidence.json` 및 클러스터 잡 `407917` 의 `post1.sbatch` 인자·`tech_reasons = []` 영수증은 대조 확인했다 `[원자료 대조]`).
- **핵심 요약**:
  1. **W1 (판독 전수 재현 `[직접 재현]`)**: `return_406783/SHA256SUMS.txt` 27/27 OK · `RAW_SHA256_BEFORE_MASK.txt` 비가림 21/21 일치 · `done/*.done` `json_sha256` ↔ `RAW_SHA256_BEFORE_MASK.txt` 3/3 일치 · `w1g.run_self_check() = CHECK_W1G_OK` (잠긴 생산자 3파일 핀 일치). 리포 JSON 만으로 `assemble_w1g_stage1.assemble()` 을 재실행하면 `eval_in_*.json` 3/3 바이트 일치하고, 동결 평가기 `evaluate_w1g_refine_stage1` 을 재실행하면 `eval_stage1.json` 과 **딕셔너리 100% 완전 일치**하며, 순수 파이썬 정확 `Decimal`/`Fraction` 재계산도 `s101` (`d_phi = 0.00781`, `rel_tau2 = 8.7345%`, `GO/GO`) · `s202` (`d_phi = 0.01080`, `rel_tau2 = 12.3393%`, `SCIENTIFIC_HOLD/SCIENTIFIC_HOLD`) 에서 **0.00e+00 오차**다.
  2. **W2 (`assemble_w1g_stage1.py` 안전성 및 도구 공백)**: 현 Stage 1 자료에서 판정을 바꿀 여지는 0이다(`EVAL_STAGE1` 이 16오프셋·원점 대조·`C1R`·정확 분수 비교를 전부 독립 재계산함). 다만 `assemble` 이 필요했던 실제 원인은 `bundle` 위생 거부 때문만이 아니라 `suyoung_3d_wave1g.py` 자체에 `G1–G6` 용 등록 `ATTACH_TAU2` CLI 가 없었기 때문이며, `assemble_w1g_stage1.py:40` 은 Python `bool` `False == 0.0` 우회 여지가 있다(`P2-03`).
  3. **W3 (`README §4 L33` 사실 오기 적발)**: `README §4 L33` 은 `"eval_stage1.json 안의 입력 지문은 가리기 전 원본 기준이다"` 라고 적었으나, 실제 **`eval_stage1.json` 안에는 입력 해시 필드가 0개**다(`hex64_count = 0`). 가리기 전 `json_sha256` 을 담고 있는 파일은 **`out_wave1g/done/*.done`** (3/3 일치)이다(`P2-01`).
  4. **W4 (`w1g_run.sh` 내재 결함 적발)**: `README §1 L9` 및 원장 `W1GS1-01` 은 위생 거부를 `"투입 때 RUN_DIR 를 절대 경로로 줘서"` 로 적었으나, 실제로 **`w1g_run.sh` L19/L21 (`$(pwd)`) 및 L276/L278 (`${SLURM_SUBMIT_DIR:-$PWD}`) 의 자체 기본값이 항상 절대 경로**를 만들어 `--save-state` 에 넘기도록 설계되어 있다(`P2-02`).
  5. **W5 (`RUN_CPU_DECOMP` 실행 전 함정 사전 적발)**: 등록 §3-3 의 `RUN_CPU_DECOMP` 진입 및 두 시드 짝(`s101: G0↔G1`, `s202: G2↔G3`)은 등록 문면과 정확히 맞다. **그러나 `suyoung_3d_wave1g.py:3756` 기본값 `--common-window-mode require_match` (`tol = 1e-4`) 로 실행하면 `s101` (`|Δz_top| = 0.005461`, `54.6× tol`) 과 `s202` (`|Δz_top| = 0.007032`, `70.3× tol`) 둘 다 즉시 `rc = 2 (REFUSED_WINDOW_MISMATCH)` 로 거부된다** — 블록 준비 시 반드시 **`--common-window-mode intersect`** 를 명시해야 한다(`P2-04`).
  6. **W6 (`README §2 L25` 관찰 문장 시드 혼선)**: Wave 1F 의 `8c→10c` `11.711%` 는 **`s101`** 값인데, `s101` 은 `10c→12c` 에서 `8.734%` (`GO`, `R = 1.519` 축소) 로 줄었고, 반대로 **`s202`** 는 `8c→10c` `6.746%` 에서 `10c→12c` `12.339%` (`R = 0.586`, **1.71배 확대**) 로 커졌다. 두 시드를 섞어 비교한 표현을 정밀화해야 한다(`P2-05`).

---

## 1. 새 지적 목록 (P1 0건 · P2 5건 · P3 3건) 및 고칠 문장 제안

### 1-1. P1 (판정 · 보고 숫자 · 주장을 뒤집는 결함)

- **없음 (0건)**. `EVAL_STAGE1` 판독(`SCIENTIFIC_HOLD / SCIENTIFIC_HOLD`, `stage2_eligible = false`, `s101 GO/GO`, `s202 SCIENTIFIC_HOLD/SCIENTIFIC_HOLD`), 모든 수치·사유 문자열, Wave 1F 봉인 자료 무변경, 동결 도구 무변경이 100% 검증됐다 `[직접 재현]`.

### 1-2. P2 (사실 정정 · 근본 원인 보정 · 다음 단계 함정 예방 — 5건)

#### `W1GS1-P2-01` (W3) — `README §4 L33` 사실 오기: `eval_stage1.json` 에는 입력 해시 지문이 0개이며, 실제 가리기 전 지문은 `out_wave1g/done/*.done` 에 있음
- **위치**: `docs/data/suyoung_3d_wave1g_stage1_20261214/README.md` §4 L33.
- **근거**: `[직접 재현 · 원자료 대조]` (`verify_w1g_s1_res.py [S1]·[S5]`, `eval_stage1.json` L1–127, `out_wave1g/done/*.done`).
- **기대값 vs 실제값**:
  - `README L33`: `"eval_stage1.json 안의 입력 지문은 가리기 전 원본 기준이다."`
  - **실제 `eval_stage1.json`**: 127줄 전체에 `sha256` / 입력 파일 해시 키가 **0개**다(`eval_stage1_sha_or_input_keys = []`, `hex64_count_in_eval_stage1 = 0`).
  - **실제 가리기 전 해시 위치**: 3개 원 팔 JSON 의 가리기 전 해시(`b661d282…`, `61f195cb…`, `a472a50a…`)를 담고 있는 파일은 **`return_406783/out_wave1g/done/*.done` 의 `json_sha256=` 줄**이며, 3/3 모두 `RAW_SHA256_BEFORE_MASK.txt` (L5–7) 와 정확히 일치한다.
  - **가리기 검증 경계**: 리포 사본 6파일에서는 `save_state_path` 한 곳에만 `~/` 가 있고 `eval_in_<arm>.json` 에서 `tau2_geom16` 만 빼면 `out_wave1g/<arm>.json` 과 3/3 완전 일치한다 `[직접 재현]`. 다만 가리기 전 원 파일 바이트 자체는 위생상 공개 리포 밖에 있으므로, `save_state_path` 외 바이트가 전혀 변하지 않았다는 주장의 암호학적 원바이트 대조는 `[요청자 보고 · 미확인]` 으로 표지해야 정확하다.
- **재현 명령**:
  ```bash
  python docs/reviews/agy_w1g_s1_res_evidence_20261214/verify_w1g_s1_res.py
  # [S1] done_json_sha256_eq_RAW_BEFORE_MASK = 3/3 및 [S5] hex64_count_in_eval_stage1 = 0 확인
  ```
- **고칠 문장 제안** (`README.md` §4 L32–33):
  > `- 리포 사본 = 받은 묶음을 푼 파일 27 개. 그중 6 개(팔 JSON 3 · 평가 입력 JSON 3)는 save_state_path 의 개인 홈 절대 경로 1 곳을 '~/' 로 바꿨다(값 · 판정 무관 · 리포 내 6 파일 모두 '~/' 1 곳씩 및 eval_in ↔ out_wave1g 내용 일치 확인 [직접 재현] · 가리기 전 원 파일 바이트는 위생상 리포 밖에 있어 바이트 단위 차분은 [요청자 보고 · 미확인]).`
  > `- return_406783/SHA256SUMS.txt = 리포 사본의 해시(27/27) · return_406783/RAW_SHA256_BEFORE_MASK.txt = 가리기 전 원본 해시(비가림 21/21 일치 · '(가림)' 6 파일). 참고: eval_stage1.json 자체에는 입력 파일 해시 필드가 없으며, 원 팔 JSON 3 개의 가리기 전 해시는 out_wave1g/done/*.done 의 json_sha256 (3/3 일치) 에 남아 있다.`

#### `W1GS1-P2-02` (W4) — `README §1 L9` 및 원장 `W1GS1-01` 의 위생 거부 원인 과소 귀속 (`w1g_run.sh` 자체 기본값이 항상 절대 경로)
- **위치**: `docs/data/suyoung_3d_wave1g_stage1_20261214/README.md` §1 L9, §5 L37; `docs/reviews/findings.json` (`W1GS1-01`); `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_run.sh` L19, L21, L276, L278, L512, L549.
- **근거**: `[원자료 대조 · 직접 재현]` (`verify_w1g_s1_res.py [S6]`).
- **기대값 vs 실제값**:
  - `README L9` 및 `W1GS1-01` 은 `"투입 때 RUN_DIR 를 절대 경로로 줘서 OUT_DIR 가 절대 경로가 됨"` 이라 적고 `W1GS1-01` 처분 제안도 `"실행기 투입 관문에서 절대 RUN_DIR 거부"` 로 적었다.
  - **실제 `w1g_run.sh` 코드**:
    - L19: `RUN_DIR="${RUN_DIR:-$(cd "$(dirname "$0")" && pwd)}"` → 사용자가 `RUN_DIR` 을 아예 주지 않아도 **자체 기본값이 항상 절대 경로(`pwd`)** 다!
    - L276: `RUN_DIR="${RUN_DIR:-${SLURM_SUBMIT_DIR:-$PWD}}"` → sbatch 내부도 **항상 절대 경로**다!
    - L21 / L278: `OUT_DIR="${OUT_DIR:-$RUN_DIR/out_wave1g}"` → 따라서 `OUT_DIR` 도 기본값부터 절대 경로이며, L512/L549 가 그 절대 경로(`$N`)를 그대로 `--save-state "$N"` 으로 잠긴 생산자에 넘겨 팔 JSON(`save_state_path`)과 팔 로그에 홈 경로가 반드시 기록되게 만든다.
  - 즉 투입 관문에서 절대 `RUN_DIR` 만 거부하면 **`w1g_run.sh` 자체 기본 실행까지 깨지며**, 진짜 고칠 곳은 다음 3곳이다(동결 도구·잠긴 생산자는 이번 회차 무변경, 다음 도구 판 제안):
    1. **`w1g_run.sh` (`run_lane` L512/L549)**: 워커 실행 직전 `cd "$RUN_DIR"` (또는 `cd "$OUT_DIR"`) 뒤 `--out` · `--save-state` 에 **상대 경로**(`out_wave1g/$a.json`, `out_wave1g/$a.npz`)만 전달.
    2. **`scripts/suyoung_3d_wave1g.py` (`build_arm_cli_args` L417–418)**: `out_dir.is_absolute()` 인 경우 거부 또는 상대 경로 강제 가드 추가 + 실행 전 건식 `U10`/모의 `save_state_path` 에 대한 조기 `HYGIENE_CHECK` 도입.
    3. **`scripts/test_suyoung_3d_wave1g.py`**: 임시 모의 홈 경로 구조 아래에서 실행기→모의 생산자→`HYGIENE_CHECK` E2E 회귀 시험 추가.
- **고칠 문장 제안** (`README.md` §1 L9 및 §5 L37):
  > L9: `- **등록 묶기 거부**: 실행기 bundle = BUNDLE_REFUSED_HYGIENE (위반 12 = 팔 JSON 3 · 팔 로그 3 × 트리 · 멤버). 팔 JSON 의 save_state_path 와 팔 로그에 개인 홈 절대 경로가 1 곳씩 들어갔다. 근본 원인 = w1g_run.sh L19/L21/L276/L278 기본값 자체가 RUN_DIR(pwd/SLURM_SUBMIT_DIR) 로부터 절대 OUT_DIR 를 만들어 L549 --save-state 에 그대로 넘기는 구조 결함이다 → 원장 W1GS1-01 (§5).`
  > L37: `- 원장 W1GS1-01 (open · P2 · 범위 보정 권장): w1g_run.sh 자체 절대 RUN_DIR/OUT_DIR → --save-state 절대 경로 전달 결함(투입 인자 문제가 아닌 실행기 구조 결함) + 아래 §3 의 G1–G6 등록 ATTACH_TAU2 서브커맨드 부재를 함께 기록하고, 다음 판에서 워커 내 상대 경로 전달 · build_arm_cli_args 절대 경로 차단 · 조기 위생 회귀 시험으로 보강한다.`

#### `W1GS1-P2-03` (W2 · W4) — `assemble_w1g_stage1.py` 필요 사유 정정(`suyoung_3d_wave1g.py` 에 `G1–G6` `ATTACH_TAU2` CLI 자체가 없음) 및 `r_gb=False` 우회 반례
- **위치**: `docs/data/suyoung_3d_wave1g_stage1_20261214/README.md` §3 L28; `return_406783/post_stage1/assemble_w1g_stage1.py` L40.
- **근거**: `[직접 재현 · 원자료 대조]` (`verify_w1g_s1_res.py [S2]·[S4]`, `scripts/suyoung_3d_wave1g.py` L3676–3763).
- **기대값 vs 실제값**:
  1. **필요 사유 정정**: `README §3 L28` 은 `"등록 실행기의 bundle 이 위생으로 거부돼, 새 팔 셋의 RUN_TAU2_16 출력을 원 영수증에 붙이는 단계를 서브 세션이 따로 썼다"` 라고 적었다. 그러나 `scripts/suyoung_3d_wave1g.py` 의 11개 CLI 서브커맨드(`L3676–3763`)에는 `G0` 전용 `attach_g0_tau2_from_w1f_aggregate` 만 있을 뿐 **`G1–G6` 의 `RUN_TAU2_16` 출력을 원 영수증에 붙이는 등록 서브커맨드가 애초에 존재하지 않았다.** 즉 `bundle` 위생 통과 여부와 무관하게 도구에 조립 진입점이 비어 있었다.
  2. **`assemble_w1g_stage1.py` 경계 반례 (`L40`)**: `t2.get("r_gb") != 0.0` 는 Python 에서 `False == 0.0` 이 `True` 이므로 `t2["r_gb"] = False` 입력을 통과시킨다(`counterexample_r_gb_bool_False: assemble_rc=0`).
  3. **판정 안전성 검증 (`[직접 재현]`)**: 현 Stage 1 자료(`G1–G3`)에서는 `r_gb = 0.0` (float) 이며 `assemble()` 재실행이 `eval_in_*.json` 3/3 을 바이트 단위로 재현하고, W1G-01 비관통 일치 합성 반례에서도 `assemble` → `EVAL_STAGE1` 이 `TECH_ERROR` 가 아닌 `SCIENTIFIC_HOLD` 를 정확히 반환한다(`counterexample_W1G01_nonperc: assemble_rc=0, origin_parity=SCIENTIFIC_HOLD, eval_trans=SCIENTIFIC_HOLD, eval_tech=[]`). 또한 `EVAL_STAGE1` 이 16오프셋·원점 대조·`C1R` 을 전부 독립 재계산하므로 이 단계가 판정을 왜곡할 여지는 없다. 다만 `README L28` 의 scratch 단위 시험 기록은 리포에 없으므로 `[요청자 보고 · 미확인]` 으로 표지해야 한다.
- **고칠 문장 제안** (`README.md` §3 L28):
  > `- **조립 단계 하나**: 동결 도구 suyoung_3d_wave1g.py 에 G0 전용 attach_g0_tau2_from_w1f_aggregate 만 있고 G1–G6 용 등록 ATTACH_TAU2 CLI 가 비어 있어(bundle 위생 거부와 별개의 도구 공백), 새 팔 셋의 RUN_TAU2_16 출력을 원 영수증에 붙이는 단계를 서브 세션이 따로 썼다(return_406783/post_stage1/assemble_w1g_stage1.py · sha256 07cde733308f9eb3a60fa7c90ee695a32201c32a8c1f0850d9dee4af298fc0aa). 동작은 attach_g0_tau2_from_w1f_aggregate 와 같은 꼴이며 EVAL_STAGE1 이 16오프셋·원점 대조·C1R 을 전부 독립 재계산해 판정 변경 여지는 없다(다만 L40 r_gb != 0.0 의 bool False 허용 경계 및 scratch 단위 시험 미수록 [요청자 보고 · 미확인] 은 차기 등록 서브커맨드 통합 시 함께 닫는다).`

#### `W1GS1-P2-04` (W5) — 등록 §3-3 `RUN_CPU_DECOMP` 실행 전 함정: 기본값 `--common-window-mode require_match` (`tol = 1e-4`) 는 `s101` · `s202` 둘 다 즉시 거부 (`rc = 2`)
- **위치**: `docs/data/suyoung_3d_wave1g_stage1_20261214/README.md` §5 L38; `scripts/suyoung_3d_wave1g.py` L2952–2953, L3020–3030, L3756.
- **근거**: `[직접 재현 · 원자료 대조]` (`verify_w1g_s1_res.py [S7]`).
- **기대값 vs 실제값**:
  - `RUN_CPU_DECOMP` CLI (`suyoung_3d_wave1g.py:3756`) 의 기본값은 `--common-window-mode require_match` (`window_tol_box = 1e-4`) 이다.
  - 그러나 실제 Stage 1 의 `10c` 와 `12c` 최종 가압 창 `[z_floor_box, z_after_load_box]` 는 두 시드 모두 `tol = 1e-4` 를 수십 배 초과한다:
    - **`s101` (`G0` vs `G1`)**: `[0.025000, 0.554103]` vs `[0.025000, 0.548642]` → **`|Δz_top| = 0.005461`** (`0.1092 µm`, **`54.6× tol`**) → `require_match` 시 즉시 `rc = 2 (REFUSED_WINDOW_MISMATCH)`!
    - **`s202` (`G2` vs `G3`)**: `[0.025000, 0.535360]` vs `[0.025000, 0.528327]` → **`|Δz_top| = 0.007032`** (`0.1406 µm`, **`70.3× tol`**) → `require_match` 시 즉시 `rc = 2 (REFUSED_WINDOW_MISMATCH)`!
  - 따라서 다음 CPU 블록은 **반드시 `--common-window-mode intersect` 를 명시**해야 실행되며, 교집합 창(`min(zt10, zt12)`)은 더 높은 `10c` 침대 상단을 `0.11–0.14 µm` 절단하므로 분해 결과의 `T(10, 10)` 이 Stage 1 미절단 `G0`/`G2` `τ²_geom16` 과 다를 수 있음을 결과 보고에 함께 적어야 한다.
  - 또한 `s202` 는 수송(`12.339%`)뿐 아니라 **역학 `d_phi = 0.01080 >= 0.01`** 도 실패했으므로, `T(p, v)` 수송 분해만으로 역학 압밀 높이 차(`Δz_top = 0.141 µm`, `d_phi = 0.01080`) 원인이 전부 닫히지 않음도 함께 명시해야 한다.
- **재현 명령**:
  ```bash
  python docs/reviews/agy_w1g_s1_res_evidence_20261214/verify_w1g_s1_res.py
  # [S7] 출력 확인: s101 54.6x tol, s202 70.3x tol -> default_require_match_refuses=True
  ```
- **고칠 문장 제안** (`README.md` §5 L38 보강):
  > `- **등록 §3-3 (Stage 1 HOLD 때 미리 정한 대응)**: 문턱 10 % 완화 없음 · Stage 2 (G4–G6) 와 14c · 16c GPU 런 중지 · 이미 있는 10c · 12c 상태 파일로 두 시드 짝(s101 = G0↔G1 · s202 = G2↔G3) 경로별 조건부 CPU 분해 진단(GPU 0 · 보고 전용 · RUN_CPU_DECOMP · T(10,10)→T(12,10)→T(12,12) + 보조 T(10,12)). 단, 두 시드 모두 |Δz_top| (s101 0.00546 · s202 0.00703) > 1e-4 이므로 실행 블록에 --common-window-mode intersect 를 명시하고(기본 require_match 는 즉시 rc=2 거부), 교집합 절단에 따른 T(10,10) 차 및 s202 의 역학 d_phi = 0.01080 실패가 수송 분해 밖 요인임을 함께 기록한다. CPU 블록 준비(1저자 GO 전).`

#### `W1GS1-P2-05` (W6) — `README §2 L25` 관찰 문장의 시드 혼선 비교(`s101` 8c→10c vs `s202` 10c→12c) 및 과일반화 보완
- **위치**: `docs/data/suyoung_3d_wave1g_stage1_20261214/README.md` §2 L25.
- **근거**: `[직접 재현 · 원자료 대조]` (`verify_w1g_s1_res.py [S3]`, Wave 1F 봉인 `tau2_geom16_all8.json`).
- **기대값 vs 실제값**:
  - `README L25`: `"두 시드 모두 12c 에서 τ² 가 줄고 φ 가 올랐다 (같은 방향). Wave 1F 의 8c → 10c 수송 차 11.711 % 와 비슷한 크기 — 10c → 12c 에서도 격자 수렴을 보이지 못했다."`
  - **실제 시드별 다격자 궤적 (`[직접 재현]`)**:
    - **`s101`**: `6c 8.4973 → 8c 6.3294 → 10c 5.5881` (`8c→10c` **11.711%**) → `12c 5.1000` (`10c→12c` **`8.734% < 10%`, `d_phi = 0.00781 < 0.01`, `GO/GO`**, `R(8→10→12) = 1.519` 로 격차가 줄어듦!).
    - **`s202`**: `8c 4.7737` (Wave 1F ⑤) → `10c 4.4517` (`8c→10c` **`6.746%`**) → `12c 3.9024` (`10c→12c` **`12.339% ≥ 10%`, `d_phi = 0.01080 ≥ 0.01`, `SCIENTIFIC_HOLD/SCIENTIFIC_HOLD`**, `R(8→10→12) = 0.586` 로 **격차가 오히려 1.71배 확대**!).
  - 따라서 Wave 1F 의 `11.711%` (`s101` 값) 를 `s202` 의 `12.339%` 와 한 줄로 묶어 "비슷한 크기 — 10c→12c 에서도 격자 수렴을 보이지 못했다" 라고 쓰면, `s101` 이 `< 10%` 통과하며 축소한 사실과 `s202` 가 오히려 1.71배 확대된 사실이 모두 가려진다.
- **고칠 문장 제안** (`README.md` §2 L25):
  > `- **관찰 (판정 아님)**: 두 시드 모두 12c 에서 τ² 가 줄고 φ 가 올랐다(같은 방향). 다만 시드별 궤적은 갈렸다 — s101 은 8c→10c 11.711 % (Wave 1F) 에서 10c→12c 8.734 % (R = 1.519 · 두 관문 GO) 로 줄어든 반면, s202 는 8c→10c 6.746 % 에서 10c→12c 12.339 % (R = 0.586 · 격차 1.71배 확대 · dφ = 0.01080) 로 커져 등록한 2시드 AND 격자 수렴 기준을 충족하지 못했다.`

### 1-3. P3 (위생 표기 · 외부 아카이브 경계 · 수치 완전성 — 3건)

#### `W1GS1-P3-01` (W4) — `README.md` 의 클러스터 별칭 노출(동결 위생 스캐너 1건 적발) 및 64자 sha256 백틱 3건
- **위치**: `docs/data/suyoung_3d_wave1g_stage1_20261214/README.md` L5, L8, L10–12, L28, L34, L38.
- **근거**: `[직접 재현]` (`verify_w1g_s1_res.py [S6]`).
- **내용**: `return_406783/` 27개 파일은 동결 `scan_archive_and_tree_hygiene` 결과 **`HYGIENE_OK (0 violations)`** 로 완벽히 깨끗하다. 반면 `README.md` 자체에는 클러스터 별칭이 여러 곳에 남아 있어 전체 폴더 스캔 시 `HYGIENE_VIOLATION (n_violations=1)` 이 뜨며(`W1F-06` 비식별 원칙과 어긋남), L5·L12·L28 에 64자 sha256 이 백틱으로 감싸져 있다(`bt64_count = 3`). 공개 문서 정돈 시 클러스터 별칭을 `클러스터 GPU/CPU 파티션` 으로 바꾸고 64자 해시의 백틱을 제거할 것을 권고한다.

#### `W1GS1-P3-02` (W1 · W3) — 외부 `.tgz` (`w1g_post_stage1.tgz`) 및 외부 `.npz` 검산의 `[요청자 보고 · 외부 아카이브]` 표지 명시
- **위치**: `docs/data/suyoung_3d_wave1g_stage1_20261214/README.md` §1 L8, L11–12.
- **근거**: `[원자료 대조]` (`verify_w1g_s1_res.py [S1]·[S2]`).
- **내용**: `sacct` 경과(`20:35:27`), 종료 시각(`09:40:28 KST`), 리포 밖 `.tgz` 해시(`0027e843…`), `G0` `.npz` 실물 크기(`520,283,381 B`), 및 `G1–G3` `.npz` 기반 바닥·`RUN_TAU2_16` 검산은 리포 안 JSON 27개(`SHA256SUMS.txt` 27/27 `[직접 재현]`)와 달리 외부 아카이브/클러스터 화면 출처이므로 `[요청자 보고 · 외부 아카이브]` 표지를 붙여 구분하면 더 투명하다.

#### `W1GS1-P3-03` (W1) — `README §2 L24` 손 계산 보완 (`d_f_am`, `steps_load`, `C1R` 원정밀도 잔차 병기)
- **위치**: `docs/data/suyoung_3d_wave1g_stage1_20261214/README.md` §2 L22–24.
- **근거**: `[직접 재현]` (`verify_w1g_s1_res.py [S3]`).
- **내용**: §2 표와 L24 에 `d_f_am_top_hold_end` (`s101: 0.7915 → 0.8098, d = 0.01830 < 0.05`; `s202: 0.5318 → 0.5300, d = 0.00180 < 0.05`), `steps_load` (`G0 204,560`, `G1 245,940`, `G2 225,220`, `G3 263,460`, 전원 상한 `600,000` 대비 2.3–2.9배 여유), 및 4팔 `C1R` 원정밀도 잔차(`2.58e-15`–`9.11e-14 ≤ 1e-6`)를 함께 적으면 기계·수송 완결 요약이 된다.

---

## 2. 독립 재계산 대조표 (리포 JSON + 봉인 Wave 1F G0 기준 · `.npz` 미사용 · `[직접 재현]`)

| 칸 (지표) | 리포 값 (`eval_stage1.json` / `README`) | agy 독립 재계산 값 | 차이 | 허용폭 | 판정 |
|---|---|---|---|---|---|
| `return_406783/SHA256SUMS.txt` | 27 파일 | 27/27 OK (`bad=[]`) | 0건 | 정확 일치 | 일치 `[직접 재현]` |
| `RAW_SHA256_BEFORE_MASK.txt` | 비가림 21 · 가림 6 | 비가림 21/21 일치 · `done/*.done` 3/3 일치 | 0건 | 정확 일치 | 일치 `[직접 재현]` |
| `suyoung_3d_wave1g.py` 핀 & 자체 점검 | `2ed364ec…` | `CHECK_W1G_OK` · 잠긴 생산자 3/3 일치 | 0건 | 정확 일치 | 일치 `[직접 재현]` |
| Wave 1F 봉인 `G0` 핀 (영수증 · 집계) | `496f5f2c…` · `1c00450f…` | 2/2 정확 일치 (`sealed_g0_load_errors=[]`) | 0건 | 정확 일치 | 일치 `[직접 재현]` |
| `assemble_w1g_stage1.py` 재실행 | `eval_in_*.json` 3파일 | `rc=0`, 3/3 **바이트 완전 일치** | 0 B | 정확 일치 | 일치 `[직접 재현]` |
| `EVAL_STAGE1` 전체 출력 딕셔너리 | `eval_stage1.json` | `recomputed_eval == saved_eval` (`True`) | 0건 | 정확 일치 | 일치 `[직접 재현]` |
| 종합 판정 (`mech` / `trans` / `stage2`) | `SCIENTIFIC_HOLD` / `SCIENTIFIC_HOLD` / `false` | `SCIENTIFIC_HOLD` / `SCIENTIFIC_HOLD` / `False` | 없음 | 정확 일치 | 일치 `[직접 재현]` |
| `s101`: `d_phi_deformed_j_load` | `0.00781` (`0.7408 → 0.74861`, `GO`) | `0.00781` (`< 0.01: True`) | `0.00e+00` | `< 0.01` | GO 일치 `[직접 재현]` |
| `s101`: `d_f_am_top_hold_end` | `0.0183` (`GO`) | `0.01830` (`0.7915 → 0.8098`, `< 0.05: True`) | `0.00e+00` | `< 0.05` | GO 일치 `[직접 재현]` |
| `s101`: `rel_tau2_geom16` (`G0→G1`) | `0.08734484593370252` (`8.734%`, `GO`) | `8.7345%` (`5.588108 → 5.100015`, 정확 `<10%: True`) | `0.00e+00` | `< 10%` | GO 일치 `[직접 재현]` |
| `s202`: `d_phi_deformed_j_load` | `0.0108` (`s202:d_phi=0.010800>=0.01`) | `0.01080` (`0.76781 → 0.77861`, `< 0.01: False`) | `0.00e+00` | `< 0.01` | HOLD 일치 `[직접 재현]` |
| `s202`: `d_f_am_top_hold_end` | `0.0018` (`GO`) | `0.00180` (`0.5318 → 0.5300`, `< 0.05: True`) | `0.00e+00` | `< 0.05` | GO 일치 `[직접 재현]` |
| `s202`: `rel_tau2_geom16` (`G2→G3`) | `0.12339290674817922` (`12.339%`, `HOLD`) | `12.3393%` (`4.451720 → 3.902409`, 정확 `<10%: False`) | `0.00e+00` | `< 10%` | HOLD 일치 `[직접 재현]` |
| 4팔 `origin_parity` / `C1R` / `unload_fv` | 4/4 `OK` · `WITHIN_TOL_FULL_F64` · `OK` | 4/4 `diff=0.0` · `rel≤9.11e-14` · `fv_converged=True` | `0.00e+00` | 등록 규약 | 일치 `[직접 재현]` |
| 다격자 진단 `s101` (`8→10→12c`) | Wave 1F `11.711%` → `8.734%` | `R = 1.519` (축소) | 없음 | 보고 전용 | 확인 `[직접 재현]` |
| 다격자 진단 `s202` (`8→10→12c`) | *(README 미기재)* | `6.746%` → `12.339%`, `R = 0.586` (1.71배 확대) | — | 보고 전용 | 신규 확인 `[직접 재현]` |

---

## 3. 질문 W1–W6 항목별 판정 및 답변

### W1. 리포 자료만으로 `EVAL_STAGE1` 판정과 사유를 재현할 수 있는가
- **판정**: **예 — `.npz` 없이 검증 가능한 전 범위에서 100% 정확 재현 (P1 없음 · `P3-02`, `P3-03`)**.
- **근거 `[직접 재현]`**:
  - 동결 도구 `scripts/suyoung_3d_wave1g.py` 의 `_load_and_verify_sealed_g0_for_cli` + `evaluate_w1g_refine_stage1(..., g0_npz=None..g3_npz=None)` 를 리포 내 `eval_in_*.json` + `g0_c1r_and_floor_evidence.json` + 봉인 Wave 1F `G0` 에 직접 실행한 결과 `recomputed_eval == saved_eval` (`True`), `mechanical_verdict = SCIENTIFIC_HOLD`, `transport_verdict = SCIENTIFIC_HOLD`, `stage2_eligible = False`, `mech_reasons = ["s202:d_phi=0.010800>=0.01"]`, `transport_reasons = ["s202:rel_tau2_geom16=0.123393>=0.1"]`, `tech_reasons = []`, `g0_evidence_errors = []` 가 완전히 재현됐다.
  - 순수 파이썬 정확 `Decimal`/`Fraction` 재계산에서도 `s101` (`d_phi = 0.00781`, `d_f_am = 0.01830`, `rel_tau2 = 8.7345%`) 및 `s202` (`d_phi = 0.01080`, `d_f_am = 0.00180`, `rel_tau2 = 12.3393%`) 모두 차이 `0.00e+00` 이다.
  - **`.npz` 부재로 미확인인 경계**: `G1–G3` 의 `.npz` 원 바이너리 재해싱, `.npz` 입자 `SE+AM` 바닥 허용치 재검산(클러스터 잡 `407917` `post1.sbatch` L23 에서 통과 기록), 및 `.npz` 로부터 `RUN_TAU2_16`/`C1R` 원시 재실행은 `[외부 아카이브 · 미확인]` 이다.

### W2. 조립 단계(`assemble_w1g_stage1.py`)와 동결 함수 · `W1G-01` 처분표 정합성
- **판정**: **현 Stage 1 판정에는 무영향이며 `W1G-01` 통과 경로와 정합; 다만 도구 공백(원인 정정) 및 `r_gb=False` 경계 반례 존재 (P1 없음 · `P2-03`)**.
- **근거 `[직접 재현 · 원자료 대조]`**:
  - `assemble_w1g_stage1.py` 는 `attach_g0_tau2_from_w1f_aggregate` (`suyoung_3d_wave1g.py:1160–1169`) 와 동일한 3단계(`t2["origin_parity"] = evaluate_origin_cpu_gpu_parity(offs[0], rec["voxel_load"])`, `rec["tau2_geom16"] = t2`, 원 영수증 읽기 전용)를 수행하며, 리포 자료 재실행 시 `eval_in_*.json` 3/3 을 바이트 단위로 재현한다.
  - `W1G-01` 비관통 일치(`SCIENTIFIC_HOLD`) 합성 반례를 `assemble()` → `evaluate_w1g_refine_stage1()` 에 통과시킨 결과 `origin_parity = SCIENTIFIC_HOLD`, `transport_verdict = SCIENTIFIC_HOLD`, `tech_reasons = []` 로 등록 처분표와 정확히 일치했다.
  - 더 중요하게, `EVAL_STAGE1` (`_check_arm_tau2_w1g` L1866–1925) 이 16오프셋 좌표·집계·원점 대조·`C1R`·정확 분수 비교를 전부 독립 재계산하므로, `assemble` 이 판정을 바꿀 구조적 여지는 없다.
  - 단, ① `assemble` 이 필요했던 실제 원인은 `bundle` 위생 거부가 아니라 `suyoung_3d_wave1g.py` 에 `G1–G6` 용 등록 `ATTACH_TAU2` CLI 가 없었기 때문이고, ② L40 `t2.get("r_gb") != 0.0` 은 Python `bool` `False` 를 통과시키며(`counterexample_r_gb_bool_False: rc=0`), ③ scratch 시험 파일이 리포에 없으므로 차기 판에서 동결 도구 내부 정식 서브커맨드로 편입하는 편이 옳다(`P2-03`).

### W3. 가린 6파일의 변경 범위 및 `RAW_SHA256_BEFORE_MASK.txt` ↔ `eval_stage1.json` 관계 설명
- **판정**: **리포 사본 6파일의 구조·수치 무결성은 확인되나, `README §4 L33` 의 `eval_stage1.json` 입력 지문 설명은 사실과 다름 (P1 없음 · `P2-01`)**.
- **근거 `[직접 재현]`**:
  - **`README §4 L33` 사실 오기**: `eval_stage1.json` 안에는 입력 해시 필드가 **0개**다(`eval_stage1_sha_or_input_keys = []`, `hex64_count = 0`). 가리기 전 원 팔 JSON 3개의 해시는 **`out_wave1g/done/*.done` 의 `json_sha256`** 에 들어 있으며 `RAW_SHA256_BEFORE_MASK.txt` (L5–7) 와 3/3 일치한다.
  - **가린 6파일 대조**: ① 6파일 모두 `save_state_path` 1곳씩만 `~/` 로 시작(`tilde_hits = (raw:1, eval_in:1)`), ② `eval_in_<arm>.json` 에서 `tau2_geom16` 만 빼면 `out_wave1g/<arm>.json` 과 3/3 완전 일치, ③ 비가림 21파일은 `SHA256SUMS.txt` ↔ `RAW_SHA256_BEFORE_MASK.txt` 21/21 일치.
  - **경계 명시**: 가리기 전 원 파일 바이트는 위생상 공개 리포에 없으므로, `save_state_path` 문자열 외 1바이트도 바뀌지 않았다는 암호학적 차분은 `[요청자 보고 · 미확인]` 이나, `done/*.done` 3/3 해시 일치와 `EVAL_STAGE1` 100% 재현으로 판정·수치 무변동은 확인된다.

### W4. `BUNDLE_REFUSED_HYGIENE` 원인 · 원장 범위 · 고칠 곳 제안
- **판정**: **위생 거부 자체는 정당한 fail-closed 작동이나, `README §1 L9` 및 원장 `W1GS1-01` 의 원인·고칠 곳 서술이 실제 코드 결함(`w1g_run.sh` 기본값)을 놓침 (P1 없음 · `P2-02`, `P2-03`, `P3-01`)**.
- **근거 `[원자료 대조 · 직접 재현]`**:
  - `w1g_run.sh` L19 (`$(cd "$(dirname "$0")" && pwd)`) 와 L276 (`${SLURM_SUBMIT_DIR:-$PWD}`) 은 사용자가 `RUN_DIR` 을 넘기지 않아도 **기본값부터 절대 경로**를 만들고, L21/L278 이 `OUT_DIR="$RUN_DIR/out_wave1g"` 로 절대 경로를 이어받아 L549 `--save-state "$N"` 으로 잠긴 생산자에 그대로 넘긴다. 따라서 `W1GS1-01` 처럼 `"투입 관문에서 절대 RUN_DIR 거부"` 만 하면 실행기 기본 실행 자체가 막힌다.
  - **고칠 곳 제안 (동결 파일 무변경 · 차기 판용)**:
    1. `w1g_run.sh` (`run_lane` L512/L549): `cd "$RUN_DIR"` 뒤 `--out "out_wave1g/$a.json" --save-state "out_wave1g/$a.npz"` 등 상대 경로만 전달.
    2. `scripts/suyoung_3d_wave1g.py`: ① `build_arm_cli_args` (L417–418) 에서 절대 `out_dir` 차단/경고, ② `G1–G6` 용 정식 `ATTACH_TAU2` 서브커맨드 추가(`P2-03`), ③ 건식 실행 직후 조기 `HYGIENE_CHECK` 수행.
    3. `scripts/test_suyoung_3d_wave1g.py`: 임시 모의 홈 경로 구조 아래에서 실행기→모의 생산자→`HYGIENE_CHECK` 회귀 시험 추가.
  - 부수 확인(`P3-01`): `return_406783/` 27파일은 `HYGIENE_OK (0)` 이나 `README.md` 본문에 클러스터 별칭과 64-hex 백틱 3건이 남아 있어 정돈을 권고한다.

### W5. 등록 §3-3 `RUN_CPU_DECOMP` 진행 및 두 시드 짝 정합성
- **판정**: **등록 §3-3 절차 및 두 시드 짝(`s101 = G0↔G1`, `s202 = G2↔G3`)은 등록 문면과 정확히 맞음 — 단, 기본 `--common-window-mode require_match` 로 돌리면 두 시드 모두 즉시 `rc = 2` 거부되므로 반드시 `intersect` 를 명시해야 함 (P1 없음 · `P2-04`)**.
- **근거 `[직접 재현 · 원자료 대조]`**:
  - `preregistration_draft.md` §3-3 (L190–199) 은 어느 한 시드라도 `rel_tau2_geom16 ≥ 10.0%` 이면 ① 문턱 완화 금지 · `SCIENTIFIC_HOLD` 봉인, ② Stage 2 및 `14c/16c` 중지, ③ 기존 `10c`·`12c` `.npz` 로 `RUN_CPU_DECOMP` (GPU 0 · 보고 전용 · `T(10,10)→T(12,10)→T(12,12) + T(10,12)`) 진입을 명시하고 있어 `README §5 L38` 과 100% 부합한다.
  - 두 시드 짝 `s101` (`G0` `pack 60db4631…` ↔ `G1` `pack 60db4631…`) 및 `s202` (`G2` `pack 99f8d360…` ↔ `G3` `pack 99f8d360…`) 도 등록 §1-1 및 §3-1 과 정확히 일치한다.
  - **필수 주의 (`P2-04`)**: `suyoung_3d_wave1g.py:3756` 기본값 `require_match` (`tol = 1e-4`) 는 `s101` (`|Δz_top| = 0.005461 = 54.6× tol`) 과 `s202` (`|Δz_top| = 0.007032 = 70.3× tol`) 를 모두 즉시 거부한다. 따라서 CPU 블록은 반드시 `--common-window-mode intersect` 를 명시하고, 교집합 상단 절단(`0.11–0.14 µm`) 효과 및 `s202` 의 역학 `d_phi = 0.01080` 실패를 함께 보고해야 한다.

### W6. `README §2 L25` 관찰 문장이 판정을 넘는 주장인가
- **판정**: **방향 사실과 2시드 종합 비수렴 결론 자체는 맞으나, `s101` 의 Wave 1F `11.711%` 와 `s202` 의 `12.339%` 를 섞어 서술해 시드별 반대 경향(`s101` 축소 `GO` vs `s202` 1.71배 확대 `HOLD`)을 가림 (P1 없음 · `P2-05`)**.
- **근거 `[직접 재현]`**:
  - `s101` (`6c 8.4973 → 8c 6.3294 → 10c 5.5881 → 12c 5.1000`) 은 `8c→10c` `11.711%` 에서 `10c→12c` `8.734%` (`R = 1.519`, 축소 · 두 관문 `GO`) 로 줄었다.
  - 반면 `s202` (`8c 4.7737 → 10c 4.4517 → 12c 3.9024`) 는 `8c→10c` `6.746%` 에서 `10c→12c` `12.339%` (`R = 0.586`, **1.71배 확대** · 역학 `d_phi = 0.01080` 동시 실패) 로 커졌다.
  - 따라서 `README L25` 를 `"s101 은 8.734% (GO · 축소) 인 반면 s202 가 6.746%→12.339% (1.71배 확대 · dφ 0.01080) 로 실패해 등록한 2시드 AND 격자 수렴 기준을 충족하지 못했다"` 로 고치면 판정 범위와 원자료에 100% 정확히 맞는다(`P2-05`).

---

## 4. 닫힌 항목 · 닫지 않은 것

| 구분 | 항목 |
|---|---|
| **닫힌 항목 (이번 반박)** | ① `return_406783/` 27/27 해시·`RAW_SHA256_BEFORE_MASK.txt` 비가림 21/21·`done/*.done` 3/3·도구/생산자/Wave 1F G0 핀 검증 `[직접 재현]`. ② `assemble_w1g_stage1.py` 3/3 바이트 재현 + `EVAL_STAGE1` 딕셔너리 100% 일치 + 순수 파이썬 정확 `Decimal`/`Fraction` 재계산으로 `SCIENTIFIC_HOLD / SCIENTIFIC_HOLD` (`s202` 단독 실패 · `stage2_eligible = false`) 확정 검증 `[직접 재현]`. ③ `W1G-01` 비관통 통과 확인 + `r_gb=False` 반례 + `suyoung_3d_wave1g.py` 의 `G1–G6` `ATTACH_TAU2` CLI 공백 식별(`P2-03`). ④ `README §4 L33` 의 `eval_stage1.json` 입력 지문 오기 정정(`P2-01`). ⑤ `w1g_run.sh` L19/21/276/278/549 내재 절대 경로 결함 규명 및 수정 지점 제안(`P2-02`). ⑥ `RUN_CPU_DECOMP` 기본 `require_match` 즉시 거부 함정(`54.6× / 70.3× tol`) 사전 적발(`P2-04`). ⑦ `s101`/`s202` 다격자 궤적 분리 확인 및 `README §2 L25` 정밀화(`P2-05`). |
| **닫지 않은 것 (범위 밖 · 외부 아카이브 · 1저자 결정)** | ① 외부 `.npz` 원 바이너리 해시(`G1–G3`), `.npz` 입자 `SE+AM` 바닥 검산(`G1–G3`), `.npz` 원시 `RUN_TAU2_16`/`C1R` 재계산, 리포 밖 `w1g_post_stage1.tgz` 해시 및 가리기 전 6파일 원바이트 차분(`[외부 아카이브 · 요청자 보고 · 미확인]`). ② 등록 §3-3 `RUN_CPU_DECOMP` (`--common-window-mode intersect`) 실행 블록 작성·1저자 GO·결과 판독. ③ Stage 2 (`G4–G6`) 및 `14c/16c` (등록상 중지 유지) · 3D 물리 주장(없음) · `REQ3-01` 우선순위 결정(1저자). ④ 원장 `W1GS1-01` 문구 보정 및 Codex 병렬 반박과의 대조표 정리. |

---

## 5. 값 열람 범위 기록 및 실행 명령

- **열람한 자료 (요청 범위 내 읽기 전용)**:
  - `docs/reviews/rebuttal_wave1g_stage1_request_20261214.md`
  - `docs/data/suyoung_3d_wave1g_stage1_20261214/` (`README.md`, `return_406783/` 27개 파일 및 `SHA256SUMS.txt` · `RAW_SHA256_BEFORE_MASK.txt`)
  - `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md` (v2.2), `w1g_run.sh`
  - `scripts/suyoung_3d_wave1g.py`
  - 봉인 Wave 1F G0 참조 자료: `docs/data/suyoung_3d_wave1f_20261211/return_402802/out/w1f_m3_mu25_v0025_10c_s101.json`, `docs/data/suyoung_3d_wave1f_20261211/tau2_geom16_all8.json`
  - `docs/reviews/findings.json` (`W1GS1-01` 항목만)
- **열람하지 않은 제한 자료 (0건 열람)**:
  - Codex 또는 다른 리뷰어의 판정문: **미열람**
  - `Rint σ` (`verdict_results.json`): **미열람**
  - `W_ad` 23런 재확정 ③ 판정 지표: **미열람**
  - 트랙 B 12-07 54런 팔별 결과값: **미열람**
  - 외부 서버 접속 · 잡 발사/취소 · 신규 GPU/CPU 시뮬레이션 실행: **0건**
- **재현 스크립트 및 증거**:
  - `docs/reviews/agy_w1g_s1_res_evidence_20261214/verify_w1g_s1_res.py`
  - `docs/reviews/agy_w1g_s1_res_evidence_20261214/verify_w1g_s1_res_output.txt` (2회 연속 실행 바이트 동일성 `RUN1 == RUN2`, 5,193 B 확인 `[직접 재현]`)
- **돌린 명령 (리포 루트 기준)**:
  ```bash
  git fetch origin claude/sdcp-dem-manuscript-si-pqwtv8
  git checkout -b agy/review-w1gs1-1214 d3f201e9415c2c211f32c4174e44936ee04f62ac
  python docs/reviews/agy_w1g_s1_res_evidence_20261214/verify_w1g_s1_res.py
  # 2회 연속 실행해 stdout 바이트 동일성(RUN1 == RUN2) 확인 후 verify_w1g_s1_res_output.txt 저장
  ```
