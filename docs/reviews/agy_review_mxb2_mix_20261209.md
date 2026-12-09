[AGY 독립 리뷰] MXB2-MIX-1209 — GO
요청: docs/reviews/agy_mxb2_mix_request_20261209.md
독립성 한정: 실무 = agy 실무 창 (agy/handoff-1209 · AGY_HANDOFF-1209_practice_04.zip) · 반박 = agy 반박 창 (같은 앱 · 다른 창 · Antigravity 표지 · Codex verified 아님 · 원장 표지 agy)

---

## 0. 결론 및 범위

- **최종 판정**: **`GO`** (**새 `P1 = 0`, `P2 = 2`, `P3 = 2`** · 추론 강도 `xhigh` · 원격 서버 접속 **0 건** · DEM 재실행 **0 건**).
- **승인 범위**:
  - `docs/data/mixer_b2_mixing_402170_20261209/` (믹서 B2 다중 시드 보조량 혼합지수 `M` · `ibb` 잡 `402170` · 3격자 `16×16×4 · 12×12×3 · 8×8×2` · `n = 3` 짝 시드) 의 보고 반입을 승인한다 `[직접 재현 · 원자료 대조]`.
  - 보고 숫자나 주장을 바꾸는 `P1` 결함은 **0 건**이다. 실무 검산 스크립트의 E0 공허 대조(`P2-01`) 와 리포에 없는 시도 1(`402169`) 아카이브의 `[요청자 보고 · 미확인]` 한계(`P2-02`) 및 문구 미세 보강 2건(`P3-01..02`)은 알려진 한계로 기록한다.
- **필수 Q1 한정어 (모든 M 요약 동반)**: 본 반입의 모든 `M` 수치는 **같은 시드 E0 가 아닌 기존 E0(잡 `366423` · 시드 `32452843`)의 시드 칸만 면제(Q1 한정어)** 해 계산한 등록상 **보조량(문턱 없음 · 예측 방향 없음 · 판정 범주 없음 · 95% 구간 없음)** 이며, 격자 간 `M` 절대값 비교·E0 상쇄 주장·"코팅 효과" 해석을 금지한다.
- **닫지 않는 범위**: 주 판독 `400600` 재판정, 같은 시드 E0 신규 실행, 비행 상태 분류, 개발 시드 `32452843` 포함 `n = 4` 보조 M, 리포 미포함 시도 1(`402169`) `out.tgz` 바이트 대조 `[미확인]`.

---

## 1. 리뷰 핀 · 무결성 · 위생 · 결속 검증

- **리뷰 핀**: 상류 `claude/sdcp-dem-manuscript-si-pqwtv8` 의 `afd05b6315a028ad68cbb7a9ecd34b26ff18227c` + `AGY_HANDOFF-1209_practice_04.zip` (`1,629,978 B`, sha256 60ba2c250b0c919a2997b5931e556de81d761a8b41197044f3b905c9a38276da, `SHA256SUMS.txt` 118/118, `PATCH_IDS.txt` 전·후 `stable patch-id` 35/35, `files/` 81/81 일치) → 리뷰 핀 `b608b7df16127075f5aecdb6e16e5bdd2dc10cf1` (`agy/review-mxb2_mix-1209`) `[원자료 대조]`.
- **무결성 · 위생 (`verify_mxb2_mix.py` §1–§2)** `[직접 재현 · 원자료 대조]`:
  - `out/SHA256SUMS`: **9/9 OK**, `out/` 내 실제 파일 집합과 정확히 1:1 일치(총 10개 일반 파일).
  - 공개 리포 위생(`docs/data/mixer_b2_mixing_402170_20261209/` 전체 13파일 + `out/*.json` 심층 패턴 스캔): `CR = 0`, `BOM = 0`, 백틱 64-hex `0`, 서버 주소·포트·계정·노드 이름·홈 경로·메일 **0 건**.
  - 영수증 규칙·해시 핀(`out/receipt.json`): `slurm_job_id = "402170"`, `attempt = 2`, 벽시간 `finished_unix − started_unix = 292.18 s` (`README.md` `292.2 s` 일치), `rules_source = "decided-2026-12-09"`, `decided_match = true`, `rules == decided_rules` (`b2s3c=na, count_rule=observer, e0_seed=exempt, resumed_log=rlc1, seed_summary=paired`).
  - 도구·블록·관측기 핀: `tool_sha256` == `mixing_block/mixer_b2_mixing.py` (df6a741b4a8c6f84ff54e0b4c8e2bbff9edc90898d718ab6040e10f994f2b5c0), `readout_tool_sha256` == `readout_block/mixer_b2_readout.py` == `400600` 영수증 (d7f1b04d29b56b043fd985a069c3231f8f440bc51273b52d4d50ea288b12d4f6), `mixing_block/block.txt` md5 = 02f1fc87421f95ad13d1295353d5c535 일치. 관측기 9모듈 sha256 은 `400600` 영수증 및 `E0 366423` 수령 영수증(`observer_modules_sha256`)과 **9/9 완전 일치** (참고: `make_mixer_resume` 는 동결 `approved_B_pin` `8231f395cda98fed8dbbf5422ccda003b11a8da9` 판 sha256 b0930cd7704fa2298578c147ccdb5f4e38780c867193a221783affc2cd82279e 와 정확히 일치).
  - **E0 기준 분산 `SR` 실제 원자료 대조**: `docs/data/mixer_e0_pilot_20261116_return/receipt.json` 의 **`observation.mixing_grids`** (`raw_variance`) 와 `out/e0.json` (`sr`) 3격자 전부 **차이 `0.000e+00`** 일치 (`<= 1e-12`).
  - **12-09 판독(`400600`) 결속**: `docs/data/mixer_b2_readout_400600_20261209/out/` 대비 6/6 팔 전부 `manifest_sha256`, `used_sha256` (101장 전부), `controls`, `counts.observed`, `archives`, `pointer_sha256`, `readout_1209` 6불리언(`True`) **100% 일치**.

---

## 2. 독립 숫자 교차검증 표 (`recompute_check.py` 미사용 순수 산술 재계산)

`docs/data/mixer_b2_mixing_402170_20261209/out/arms/*.json` 의 원 `s2`, `S0`, `SR`, `am_vol_kept`, `se_vol_kept`, `vol_kept_by_type` 배열에서 `recompute_check.py` · `mixer_b2_mixing.py` · 관측기 코드를 일체 import 하지 않고 직접 재계산해 `out/mixing.json`, `out/e0.json`, `README.md` 와 대조했다 (`verify_mxb2_mix.py` §2–§4 `[직접 재현]`):

| 칸 (항목) | 실무 값 (`mixing.json` / `e0.json` / `README.md`) | 독립 재현 값 (순수 산술) | 차이 | 허용폭 | 판정 | 근거 표지 |
|---|---:|---:|---:|---:|---|---|
| E0 `SR` `16×16×4` (vs E0 `observation.mixing_grids`) | `0.062363317956041` | `0.062363317956041` | `0.000e+00` | `≤ 1e-12` | **일치** | 직접 재현 |
| E0 `SR` `12×12×3` (vs E0 `observation.mixing_grids`) | `0.052227964048852` | `0.052227964048852` | `0.000e+00` | `≤ 1e-12` | **일치** | 직접 재현 |
| E0 `SR` `8×8×2` (vs E0 `observation.mixing_grids`) | `0.013837215777854` | `0.013837215777854` | `0.000e+00` | `≤ 1e-12` | **일치** | 직접 재현 |
| 프레임별 `M = (S0−s2)/(S0−SR)` (6팔×3격자×100장 = 1,800건) | 각 `frames[i].M` (`t0` 제외) | 동일 (`M > 1` 87건, 최대 `1.0982`) | `0.000e+00` | `≤ 1e-14` | **일치** | 직접 재현 |
| 팔별 `M_mean` (18건) · `M_sd` (`ddof=1`, 분모 99) | `mixing.json` · `arms/*.json` | 최대 차 `2.220e-16` / `1.388e-17` | `≤ 2.220e-16` | `≤ 1e-14` | **일치** | 직접 재현 |
| `S0 / SR` (18건) | `2.41–2.70` / `3.39–3.73` / `13.27–13.72` | 동일 | `0.000e+00` | `≤ 1e-14` | **일치** | 직접 재현 |
| `qc_pass` (18건, 원 프레임 부피 재계산 `≥0.9 / ≥0.8`) | `18/18 True` | `18/18 True` (최저 상 부피 `0.863636 ≥ 0.80`) | `≤ 2.220e-16` | `≤ 1e-14` | **일치** | 직접 재현 |
| `16×16×4` `C − U` (`B2S2`, `B2S3`, `B2S4`) | `−0.043127`, `−0.056945`, `−0.033319` | `−0.043127`, `−0.056945`, `−0.033319` | `≤ 2.220e-16` | `≤ 1e-14` | **일치** | 직접 재현 |
| `16×16×4` 시드 평균 · SD (`n=3`, `ddof=1`, Q1 한정어) | `−0.044464` · `0.011869` | `−0.044464` · `0.011869` | `≤ 1.110e-16` | `≤ 1e-14` | **일치** | 직접 재현 |
| `12×12×3` `C − U` (`B2S2`, `B2S3`, `B2S4`) | `−0.016087`, `−0.020559`, `−0.026665` | `−0.016087`, `−0.020559`, `−0.026665` | `≤ 2.220e-16` | `≤ 1e-14` | **일치** | 직접 재현 |
| `12×12×3` 시드 평균 · SD (`n=3`, `ddof=1`, Q1 한정어) | `−0.021104` · `0.005310` | `−0.021104` · `0.005310` | `≤ 1.110e-16` | `≤ 1e-14` | **일치** | 직접 재현 |
| `8×8×2` `C − U` (`B2S2`, `B2S3`, `B2S4`) | `−0.015954`, `−0.017607`, `−0.018497` | `−0.015954`, `−0.017607`, `−0.018497` | `≤ 2.220e-16` | `≤ 1e-14` | **일치** | 직접 재현 |
| `8×8×2` 시드 평균 · SD (`n=3`, `ddof=1`, Q1 한정어) | `−0.017353` · `0.001291` | `−0.017353` · `0.001291` | `≤ 1.110e-16` | `≤ 1e-14` | **일치** | 직접 재현 |
| `frame_mean_of_differences` · `frame_diff_sd` (9건) | `mixing.json` `pairs.*` | 최대 차 `0.000e+00` / `0.000e+00` | `0.000e+00` | `≤ 1e-14` | **일치** | 직접 재현 |
| `README.md` 표·본문 반올림 숫자 (84개 토큰) + `400600` 인용 | 84/84 토큰 + `+4.138 %p` / `−1.753 %p` | 84/84 완전 일치 + `400600` README 일치 | `0` | `0` | **일치** | 직접 재현 |

---

## 3. 새 `P1` · `P2` · `P3` 목록

### 3-1. 새 `P1` (0건)
- 없음. 보고 숫자·무결성·400600 결속·E0 `SR`·규약 문구 중 결론을 바꾸는 결함은 발견되지 않았다.

### 3-2. 새 `P2` (2건 — 알려진 한계 / 비차단 보강 권고)

#### `MXB2-MIX-P2-01` (`recompute_check.py` L45–51 의 E0 `SR` 대조가 미존재 키로 인해 공허 통과 + QC/팔 `mixing.json`/관측기 미재검증) `[직접 재현 · 원자료 대조]`
- **위치**: `docs/data/mixer_b2_mixing_402170_20261209/recompute_check.py` L45–51, L84.
- **반례**: `recompute_check.py` L45 는 `e0_ref_receipt["reference_variances"]` 를 찾지만 `docs/data/mixer_e0_pilot_20261116_return/receipt.json` 에는 그 최상위 키가 없고 실제 `SR` 은 **`observation["mixing_grids"][i]["raw_variance"]`** 에 있다. 따라서 `ref_sr` 이 `None` 이 되어 L49–50 분기가 실행되지 않으며, `e0["sr"]` 을 임의로 `999.0` 으로 변조해도 `max_sr_diff=0.000e+00` 을 출력한다. 또한 L84 는 `g_item["qc"]["pass"] is True` 만 믿고 원 프레임 `am_vol_kept`/`se_vol_kept`/`vol_kept_by_type` 을 재계산하지 않았으며 `mixing.json` 팔별 값 · `S0_over_SR` · `frame_diff_sd` · `observer_sha256` · `400600` 파일 대조를 생략했다.
- **재현 명령**: `python docs/reviews/agy_mxb2_mix_evidence_20261209/verify_mxb2_mix.py` (`P2_01_VACUOUS_E0_SR_CHECK`).
- **기대값 vs 실제값**:
  - 기대값: `recompute_check.py` 가 `observation.mixing_grids` 에서 실제 `SR` 을 읽어 변조 시 실패.
  - 실제값: `ref_sr = None` → 변조 `e0["sr"]` 에도 `max_sr_diff = 0.000e+00`.
- **영향 평가 (비차단)**: 실제 `out/e0.json` 의 `SR` 3값은 본 리뷰의 `verify_mxb2_mix.py` 가 `observation.mixing_grids` 와 직접 대조해 `0.000e+00` 일치함을 증명했으므로 보고 숫자에는 영향이 없다. 차후 `recompute_check.py` 보강 시 `observation.mixing_grids` 경로와 원 프레임 QC 재계산을 반영하면 된다.

#### `MXB2-MIX-P2-02` (시도 1 `402169` 원자료·`out.tgz` 리포 미보존 → 5팔 비트 일치 주장 `[요청자 보고 · 미확인]`) `[원자료 대조]`
- **위치**: `docs/data/mixer_b2_mixing_402170_20261209/README.md` §1 L14–15, `docs/collab/agy_to_claude/20261209-1128_mixer-b2-mixing-402170-intake.md` L6–7.
- **내용**: `README.md` §1 은 시도 1 (`402169`, `out.tgz` `177,000 B`, sha256 f5d5e03b683e8402d4c95dbacf1990200858665f397e1910fd23cf6d35476427, `B2S4C` `post/mix_6232464.liggghts` NFS `stat` 오류) 및 *"시도 1 의 정상 5팔 `mixing` 출력과 비트 100% 일치 확인"* 을 서술하나, 리포 안에 `402169` 산출물이나 비교 로그, 또는 `402170` 외부 `out.tgz` 파일은 저장되어 있지 않다. 따라서 채택된 시도 2 (`402170`) `out/` 9파일과 `attempt = 2` · 벽시간 `292.2 s` 는 `[직접 재현 · 원자료 대조]` 로 확정되나, 시도 1 (`402169`) 세부 수치와 5팔 비트 일치 서술은 **`[요청자 보고 · 미확인]`** 으로 한정한다.

### 3-3. 새 `P3` (2건 — 경미 편집 보강)

- **`MXB2-MIX-P3-01` (`README.md` L50 `±` 표기 명시성)** `[원자료 대조]`: `README.md` L50 의 `−0.0445 ± 0.0119` 표기는 표 §2-2 의 `평균 / 표준편차 (분모 2)` 를 요약한 것이나, 본문만 떼어 인용할 때 신뢰구간으로 오인되지 않도록 `20261209-1128_mixer-b2-mixing-402170-intake.md` L10–12 처럼 `평균 −0.0445 (SD 0.0119)` 로 적는 편이 더 안전하다.
- **`MXB2-MIX-P3-02` (`README.md` §4 `M > 1` 프레임 발생 한정어 누락)** `[직접 재현 · 원자료 대조]`: 실제 `1,800` 평가 프레임 중 **`87` 건**(`12×12×3` 중심, 최대 `1.0982`)에서 `M > 1.0` 이 관측됐고 `mixing.json` `limitations` #7 및 `mixing_block/README.md` §2 Q5 에 명시되어 있으나, `README.md` §4 (6개 항목)에는 빠져 있다. 차후 정리 시 한 줄 보완 권장.

---

## 4. 요청서 질문 (`Q1–Q5`) 개별 답변

1. **Q1 (무결성 · 위생 · 결속)**: **통과** (`recompute_check.py` 의 공허 E0 검사는 `P2-01` 기록) `[직접 재현 · 원자료 대조]`.
   - `out/SHA256SUMS` 9/9 일치, 13파일 위생 0건, `rules_source = decided-2026-12-09` · `decided_match = true`, 도구·판독도구·블록 md5·관측기 9모듈(`400600` 및 `E0 366423` 기준) 9/9 일치, `e0.json` `SR` 3격자 vs E0 수령 영수증 `observation.mixing_grids` 차이 `0.000e+00 <= 1e-12`, 6/6 팔 `400600` 결속(`manifest`, 101프레임 `used_sha256`, `controls`, `counts`, `archives`, `pointer_sha256`, `readout_1209`) 전부 확인.
2. **Q2 (독립 숫자 교차검증)**: **전수 일치 (`≤ 2.220e-16`)** `[직접 재현]`.
   - `recompute_check.py` 미사용 순수 산술 재계산에서 1,800 프레임 `M` (`0.000e+00`), 팔 평균 (`2.220e-16`) · 프레임 SD (`1.388e-17`), `S0/SR` (`0.000e+00`), 원 프레임 기반 `qc_pass` 18/18 (`2.220e-16`, 최저 상 부피 `0.863636 ≥ 0.80`), 시드별 `C − U` (`2.220e-16`), `frame_mean_of_differences` / `frame_diff_sd` (`0.000e+00`), 3시드 평균 (`1.110e-16`) · SD (`1.102e-16`, `ddof=1`), `README.md` 84개 반올림 숫자 전부 일치.
3. **Q3 (규약 · 문구 준수)**: **준수 확인** (`P3-01..02` 소폭 보완 권고) `[원자료 대조]`.
   - Q1 E0 시드 면제 한정어가 `README.md` 머리말(L5), §2(L24·L26), §2-2 요약(L50), §4(L63) 및 인계 노트(L9)와 `mixing.json`/`receipt.json` `limitations` 에 모두 동반됨. 보조량(무문턱·무방향·무범주·무구간), "코팅 효과" 금지, 격자 간 `M` 절대값 비교 금지, E0 상쇄 주장 금지, 프레임 SD ≠ 시드 불확실성 모두 준수.
4. **Q4 (시도 1 `402169` 이력 기록)**: **투명 기재 확인 (리포 미포함 산출물 한계 `P2-02`)** `[원자료 대조 · 요청자 보고]`.
   - `README.md` §1 표 및 인계 노트에 시도 1 (`402169`, `B2S4C` NFS `stat` 흔들림 `TECH`, `pairs_valid = 2`) 과 시도 2 (`402170`, `--decided --again`, `6/6 OK`) 가 투명하게 구분 기재됨. 단 `402169` 아카이브는 리포에 없어 5팔 비트 일치 주장은 `[요청자 보고 · 미확인]` 으로 표지한다.
5. **Q5 (판정)**: **`GO`** `[직접 재현 · 원자료 대조]` — `P1 = 0`, 6/6 팔 무결성·결속·1,800프레임 독립 재계산·Q3 규약 문구 전수 확인 완료.

---

## 5. 닫힌 항목 · 닫지 않은 것

- **닫힌 항목**: 잡 `402170` `out/` 무결성 9/9, 공개 리포 위생 13/13, 도구·관측기 9모듈 핀, E0 `SR` 3격자 원자료 대조(`0.000e+00`), `400600` 6팔 101프레임 결속, 6팔 × 3격자 × 100프레임 `M` · `QC` · `S0/SR` · `C − U` · `n = 3` 시드 평균/SD 독립 숫자 교차검증, Q3 규약 문구 준수 확인.
- **닫지 않은 것 (알려진 한계 / 별도 범위)**: `MXB2-MIX-P2-01` (`recompute_check.py` E0 키 보강 선택), `MXB2-MIX-P2-02` (시도 1 `402169` 리포 미포함 `[요청자 보고 · 미확인]`), `MXB2-MIX-P3-01..02`, 주 판독 `400600` 재판정, 같은 시드 E0 신규 실행, 비행 상태 분류, `n = 4` 보조 M.

---

## 6. 값 열람 범위 · 실행 명령 · 증거 파일

- **값 열람 범위**:
  - **열람·실행함**: `docs/data/mixer_b2_mixing_402170_20261209/` 전체 13파일(이미 12-09 반입·공개된 잡 `402170` M 결과), `docs/reviews/agy_mxb2_mix_request_20261209.md`, `docs/collab/agy_to_claude/20261209-1128_mixer-b2-mixing-402170-intake.md`, `docs/reviews/mixer_b2_multiseed_20261202/mixing_block/{README.md,mixer_b2_mixing.py,block.txt}`, `docs/reviews/mixer_b2_multiseed_20261202/readout_block/mixer_b2_readout.py`, `docs/data/mixer_e0_pilot_20261116_return/receipt.json`, `docs/data/mixer_b2_readout_400600_20261209/{README.md,out/receipt.json,out/arms/*.json}` (결속·해시·인용 대조).
  - **열람·실행 안 함**: 원격 서버(`kgy` · `gabia` · `ibb` · `hit2`) 접속 **0 건**, 잡 발사/취소 **0 건**, Rint σ (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 트랙 B 12-07 54런 값, 타 리뷰어 판정문 일체 **미열람**.
- **실행 명령**:
  1. `python -W default docs/reviews/agy_mxb2_mix_evidence_20261209/verify_mxb2_mix.py` (2회 연속 실행 바이트 완전 일치 `RUN1 == RUN2`)
- **증거 파일 (`docs/reviews/agy_mxb2_mix_evidence_20261209/`)**:
  - `verify_mxb2_mix.py` (`13,830 B`): sha256 5e0012549dce2391d6dbc7b16a8dc843f286381000564d75218d1739e00cca98
  - `verify_mxb2_mix_output.txt` (`1,567 B`): sha256 beff17f43672335953d24e1fa50619ccbf6c3dcc8cd9e9187dcf7d662936c2a0
