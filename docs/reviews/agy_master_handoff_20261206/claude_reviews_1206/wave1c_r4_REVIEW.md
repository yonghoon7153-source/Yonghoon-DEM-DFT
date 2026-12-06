PRE_GPU_GO

[CLAUDE 독립 리뷰 — independent assistant, not Codex] 핀 `4fb83ba6f` (가지 `agy/suyoung-1130`) 는 R3 지적 셋 (`R3-01` P1 · `R3-02` P1 · `R3-03` P2) 을 패치 판독과 함수 수준 재현 범위에서 닫는다. 새 P1 은 없다. 새 지적은 P2 셋 · P3 둘이다. 이 GO 는 §5 블록의 기대값이 모두 맞을 때만 선다.

## §0 결론과 범위

- 판정: `PRE_GPU_GO` (조건부). 조건 = §5 의 기대값이 전부 맞는다. 특히 5) 생산자 경로 · 6) Wave 1B 실영수증 · 7) 실제 모듈 탐침 `PROBE_EXPECT_FAIL=0`. 하나라도 어긋나면 투입하지 않는다 (HOLD 로 다룬다).
- 근거: R3 원 반례 셋을 그대로 넣으면 바뀐 코드가 모두 막는다 (§2). 정직한 기록은 반올림 최악 모서리까지 통과한다 (120,051 건, 거짓 거부 0 — 패치 docstring 의 생산자 꼴 i 를 가정했을 때).
- 등급 규칙 (1저자 11-16): P1 = 정직한 흐름에서 틀린 숫자·주장이 나가거나, 이 패치가 말한 보장이 쉬운 입력에 깨진다. P2 = 일부러 고쳐야만 닿는 틈, 또는 코드보다 넓은 문서 주장. P3 = 사소.
- 돌린 것: 패치 543 줄을 다 읽었다. 바뀐 함수 둘, NPZ 교차검사 본문, 공통 QC 의 바뀐 줄을 패치 `+` 줄에서 그대로 옮겨 돌렸다. 옮김 자체검사 6/6 일치. 재현은 함수 수준뿐이다.
- 못 돌린 것: 원본 전체 · 번들 · NPZ · git 저장소가 이 리뷰에 없다. 그래서 `unittest` 40/40, 모의 런처 10/10, 실측 NPZ `[64,4,64]→145`, 순열 불변성, `127.5296 / 321.0938`, 27 조건 시계 `0.0625%`, 8 CLI `--help`, `bash -n`, 무인자 가드, 번들 해시, CRLF 는 돌리지 않았다 (요청자 보고). 모두 §5 로 넘긴다.
- R3 판정문 자체는 받지 않았다. R3 지적 내용은 요청서 요약으로만 안다 (요청자 보고).
- 재구성한 것 (diff 에 없음): `_extract_finite_float` · `_dec_num` · `_dec_abs_diff` · `_is_scientific_hold_reason` 앞부분 · `_classify_wave1c_fail_reasons` 본문 · 평가기 4 개의 흐름 · NPZ (배열 dict). 아래에서 "뼈대" = diff 에 보이는 R4 호출 줄만 그대로 두고 나머지를 재구성한 평가기 흐름이다. 뼈대나 재구성 헬퍼에 기대는 결과는 표지에 적었다.

## §1 확인한 것

| 항목 | 결과 | 표지 |
|---|---|---|
| 바뀐 파일 | diff 3 개 (prereg · `suyoung_3d_am_benchmark.py` · `test_suyoung_3d_am_benchmark.py`). 다른 파일 변경 없음 | 코드 판독 (패치) · git 대조는 §5-1 |
| 시험에서 지운 단언 | 0. 시험의 `-` 3 줄은 고정물 값 (`springback_pct=11.05` 2 줄 · NPZ `z_bed_ul_um=12.0` 1 줄) 뿐 | 코드 판독 |
| `_extract_tau2_for_percolation` 연결 | VERIFY_WAVE1C_ARM 새 2278행 · EVAL_GRID_SHIFT 2681·2682행 (`_compare_pair`) · EVAL_M3_QS 2906·2907행 · EVAL_M3_SEEDS 3059행. 요청서의 4 곳과 같다 | 코드 판독 (패치 자동 파싱) |
| `_check_springback_consistency` 연결 | VERIFY 2292행 · GRID 2581·2606행 (strict 이거나 키가 있을 때) · QS 2900·2901행 (조건 없음) · SEEDS 3060행 | 코드 판독 (패치 자동 파싱) |
| 관통 팔 `tau2_bulk_fv` 는 유한 양수 | -1 · 0 · -0.0 · None · NaN · ±inf · `np.float64(-1)` → 모두 None + 기술 사유. 43.0 · `np.float64(43.0)` 통과 | 직접 재현 (함수 수준) |
| 관통 팔 `"1.0"` · `True` | 재구성 strict 판에서는 거부. bool 을 수로 받는 판이면 `True` → 1.0 으로 통과 | 직접 재현 (함수 수준) — 재구성 헬퍼에 기댐 · §5-7 A |
| 비관통 팔 `tau2_bulk_fv` 는 None | None → 사유 없음. 키 없음 · 43.0 · NaN · 0 · -1 → 기술 사유 | 직접 재현 (함수 수준) |
| 지운 HOLD 규칙 | `tau2_nonpositive_or_nonpercolating` · `_tau2_nonpositive(_HOLD)?$` 삭제. 이 사유를 내던 세 곳: GRID · QS 는 `nonpositive:…` 꼴로 바뀜 (헬퍼가 먼저 None 을 내므로 이제 닿지 않는 줄), SEEDS 는 헬퍼로 옮김 | 코드 판독 |
| 새 사유가 HOLD 정규식에 걸리나 | 새 기술 사유 13 꼴 모두 안 걸림. 진짜 HOLD 3 꼴 (`_non_percolating` · `_fv_not_converged` · `_recontact_after_detach`) 만 걸림 | 직접 재현 (함수 수준) — 보이는 정규식만 |
| 공통 QC 비-bool 분리 (3 필드) | 비-bool (필드별로 None · 0 · 1 · 1.0 · `"true"` · `np.bool_` 를 넣음) → `invalid:…`. 진짜 False/True 만 HOLD 사유 | 직접 재현 (함수 수준, 뼈대) · 최종 분류는 안 보이는 앞부분에 기댐 |
| 스프링백 4 모서리 범위 | f(u, l) = 100(u/l − 1) 은 u 에 대해 증가, l 에 대해 단조 → 상자의 최대·최소는 모서리다. 상자 300 개 × 격자 121 점 = 36,300 점에서 벗어남 0 | 추론 (증명) · 직접 재현 (함수 수준) |
| 허용폭 | 높이 `5e-5` = 4 자리 반폭. 스프링백 `5.1e-4` = 3 자리 반폭 + 여유 `1e-5`. NPZ 높이 `5.1e-5`. 요청서 표기와 같다 | 코드 판독 |
| NPZ `z_bed_load_um` | `save_benchmark_state_npz` 가 None 이 아닐 때 float64 로 쓴다. 검증기 필수 키에 들어갔다 | 코드 판독 |
| 생산자 호출 `z_bed_load_um=z_bed_load_um` (새 4697행) | 그 지역 변수가 어디서, 반올림 전 값으로 정의되는지 diff 에 없다 | 미확인 → §5-5 (R4C-01) |
| `z_bed_load_um=None,` 이 `dx,` 앞 (새 3334행) | 키워드 전용 인자일 때만 문법이 맞다 (위치 인자면 SyntaxError — 두 꼴을 컴파일해 확인). 40/40 이 import 를 통과했다면 맞는 것 | 추론 · §5-5 |
| R3-03 정준 라벨 | `LABEL_DEFAULT` = `"DEVELOPMENT_DATA_ONLY / WAVE1_AM_3WAY"`. prereg 새 줄에 같은 문자열. 옛 짧은 라벨 줄은 삭제 | 코드 판독 |
| 요청서의 "§4.0" | 바뀐 줄은 prereg 67–79행 묶음이다. 그 절 번호는 패치로 확인하지 못했다 | 코드 판독 |
| 기존 종결 항목 | 이 패치는 복셀화 · 시계 · 접촉 면적 코드를 건드리지 않는다. 값은 돌리지 못했다 | 코드 판독 · 요청자 보고 → §5-3 |

## §2 R3 반례 재현

| 반례 | 넣은 것 | 결과 | 표지 |
|---|---|---|---|
| R3-01a | 관통 팔 `tau2_bulk_fv` = -1 · 0 · None (+ -0.0 · NaN · ±inf · `np.float64(-1)`) | 헬퍼 None + 기술 사유. QS · GRID · SEEDS 뼈대 모두 `TECH_ERROR`. VERIFY 뼈대 거부 | 직접 재현 (함수 수준, 뼈대) |
| R3-01a 변형 | `"1.0"` · `True` | strict 판 거부. bool·문자열을 받는 판이면 1.0 으로 통과 | 직접 재현 (함수 수준) — 재구성 헬퍼에 기댐 |
| R3-01b | 비관통 · 수렴 · `tau2_bulk_fv=None` | 세 평가기 `SCIENTIFIC_HOLD`, 기술 사유 []. SEEDS `summary=None`. VERIFY 통과 | 직접 재현 (함수 수준, 뼈대) |
| R3-01c | 비관통 + 43.0 · NaN · 0 · -1 · `'x_non_percolating'` · 키 없음 | 모두 `TECH_ERROR`. VERIFY 거부 | 직접 재현 (함수 수준) |
| R3-02a | 높이 12.0000 / 13.3200 그대로, `springback_pct` 11.0 → 21.0 | 옛 R3 식 (패치 `-` 줄 + 재구성한 평균): 3 시드 평균 14.3333 (요청서의 R3 값과 같다). 새 식: SEEDS `TECH_ERROR` · `summary=None` · QS · GRID `TECH_ERROR` · VERIFY 거부 (사유 둘: 높이 재계산 · NPZ 재계산) | 직접 재현 (함수 수준) |
| R3-02b | JSON 만 동시 변조 3 꼴 (적재 높이 + 스프링백 · 제하 높이 + 스프링백 · 셋 다) | NPZ 를 그대로 두면 VERIFY 가 셋 다 거부 (높이 대조). JSON 만 보는 평가기 검사는 셋 다 통과 → R4C-02 | 직접 재현 (함수 수준) |
| R3-02c | 시험 꼴 (11.281249 / 12.528349 → 11.2812 / 12.5283 / 11.055) | 통과. Decimal 두 판 (repr · exact) 같은 답 | 직접 재현 (함수 수준) |
| R3-02c 최악 | 정직한 기록 120,051 건 (실제 범위 6 만 · 높이 반올림 중점 근처 3 만 · 스프링백 반올림 중점 근처 3 만 · 상자 모서리 + 3 자리 잔차 > 4.995e-4 로 만든 51 건) | 생산자 꼴 i 에서 거짓 거부 0 (내부 · NPZ 둘 다). 최대 사용률 0.9803 (= 5e-4 / 5.1e-4). VERIFY (NPZ 대조 포함) 를 통과하는 스프링백 단독 변조는 3 자리 1 칸 (±0.001 %) 까지 — 3 시드 평균에 ±0.0003 % | 직접 재현 (함수 수준) |
| R3-02c 생산자 꼴 | (ii) 스프링백을 반올림 높이로 · (iii) NPZ 에 반올림 높이 · (iv) 둘 다 반올림 · (v) NPZ 제하 높이만 반올림 · (vi) NPZ 제하 높이 float32 | NPZ 스프링백 대조에서 정직한 기록 거부: (ii) 28.6 % · (iii) 40.5 % · (v) 34.7 % · (iv) 0 · (vi) 0 (float32 최악 오차 7.1e-6 % < 여유 1e-5 %) | 직접 재현 (함수 수준) → R4C-01 |
| 0 근처 적재 높이 | `z_bed_load_um` = 1e-5 · 4e-5 · 6e-5 (clamp 가지) | 범위가 1.2e7 % 이상으로 넓어지지만 터무니없는 값 쪽이라 21 % 는 거부. 악용 불가 | 직접 재현 (함수 수준) |
| 높이 이상값 | 0 · -0.0 · 음수 · NaN · +inf · 문자열 · bool | 모두 사유. 문자열 · bool 은 재구성 헬퍼 판에 따라 다르다. 정직한 음의 스프링백 (-5 %) 과 0 % 는 통과 (정상) | 직접 재현 (함수 수준) |
| R3-03 | 정준 라벨 | 상수 · prereg 새 줄 일치 | 코드 판독 |

## §3 새 지적

### R4C-01 (P2) — "정직한 영수증은 통과한다" 가 생산자 경로로 확인되지 않았다
- 반례: NPZ 스프링백 대조 (허용 5.1e-4 %) 는 생산자가 "반올림 전 높이를 NPZ 에 넣고, 같은 반올림 전 높이로 스프링백을 계산한다" (꼴 i) 일 때만 맞다. 꼴 ii · iii · v 이면 정직한 기록의 28.6–40.5 % 가 거부된다 (§2). 3 자리 반폭 5e-4 와 허용 5.1e-4 사이 여유는 1e-5 % 뿐이다.
- 왜: R3-02c 시험은 영수증과 NPZ 를 손으로 만든다 (꼴 i 를 가정한다). 생산자 쪽 새 줄 `z_bed_load_um=z_bed_load_um` (새 4697행) 은 이 패치가 바꾼 시험이 지나지 않는다. 그 지역 변수가 저장 호출 전에 정의되는지, 반올림 전 값인지 diff 에 없다. 요청서는 "실제 4dp/3dp 반올림 영수증 양성 대조" 라고 쓴다. 증거보다 넓다.
- 영향: 틀린 숫자는 나가지 않는다 (거부 쪽으로 닫힌다). 그러나 꼴이 다르면 팔 ⅓ 가량이 VERIFY 에서 떨어져 재실행되고 `PARTIAL_FAILED` 로 GPU 시간을 잃는다. 변수가 저장 호출 뒤에 정의되면 모든 팔이 계산을 마친 뒤 NPZ 저장에서 멈춘다.
- 권고: 투입 전에 §5-5 (AST · grep) 과 §5-6 (Wave 1B 실영수증) 을 본다. 가능하면 CPU 작은 침대로 RUN_3WAY 를 한 번 돌리고 VERIFY_WAVE1C_ARM `verified=True` 를 확인한다.
- 표지: 직접 재현 (함수 수준, 꼴 i–vi) · 코드 판독 · 추론 (실제 생산자 꼴은 미확인)

### R4C-02 (P2) — JSON 만 보는 평가기는 높이 + 스프링백 동시 변조를 받는다
- 반례: `z_bed_unload_um` 13.32 → 14.52 와 `springback_pct` 11.0 → 21.0 을 함께 바꾼다. `_check_springback_consistency` 는 사유 [] 로 통과한다. SEEDS 뼈대는 GO, 스프링백 평균 14.3333.
- 왜: NPZ 결속은 VERIFY_WAVE1C_ARM 에만 있다. 평가기 셋은 같은 JSON 안의 세 값끼리만 맞춰 본다.
- 영향: 런처 흐름에서는 재사용 전에 VERIFY 가 돌아 R3-02 원 시나리오는 닫힌다. 남는 틈은 VERIFY 뒤에 파일을 고치거나 EVAL CLI 를 단독으로 돌릴 때다. 일부러 고쳐야만 닿는다.
- 권고: 알려진 한계로 적는다. 원하면 EVAL CLI 가 NPZ 경로를 받아 같은 교차검사를 하게 한다. 실제 평가기가 다른 검사로 막는지는 §5-7 H 로 본다.
- 표지: 직접 재현 (함수 수준, 뼈대) · 실제 평가기는 미확인

### R4C-03 (P2, 조건부) — VERIFY 가 비-bool `se_percolating` 을 거부하는지 diff 로 보이지 않는다
- 반례: `se_percolating` = 1 · `"true"` · null 에 `tau2_bulk_fv=-1`. `_extract_tau2_for_percolation` 은 사유 없이 None 을 낸다. 그 docstring 은 "TECH_ERROR already emitted by common QC / arm verifier" 라고 쓴다. VERIFY 쪽에서 그 사유를 내는 줄은 diff 에 없다.
- 왜: 평가기는 공통 QC 가 비-bool 을 `invalid:` 로 잡는다. VERIFY 가 공통 QC 나 같은 형식 검사를 부르는지는 원본에 있다.
- 영향: 없다면 그 팔은 재개 때 재사용되고, 평가기에서야 `TECH_ERROR` (rc=1) 가 된다. "1 팔 퇴역·재실행" 대신 `PARTIAL_FAILED` 다. 틀린 숫자는 아니다. 변조나 생산자 형식 버그에서만 닿는다.
- 권고: §5-7 F 의 INFO 세 줄이 `verified=False` 면 닫힌다. `True` 면 VERIFY 에 bool 형식 검사 한 줄을 넣는다.
- 표지: 코드 판독 · 직접 재현 (함수 수준, 공통 QC 를 부르지 않는 뼈대 가정)

### R4C-04 (P3) — 문서·시험 표기
- prereg 새 문장은 NPZ `z_bed_ul_um` ↔ `z_bed_unload_um` 허용을 `<= 6e-5 µm` 로 쓴다. 코드는 5.1e-5 다. prereg 의 NPZ 키 목록에 새 `z_bed_load_um` 이 없고, 적재 높이 결속도 적혀 있지 않다.
- R3-03 문서 대조 시험은 `if prereg_p.is_file():` 안에 있다. prereg 가 없는 사본 (번들일 수 있다) 에서는 조용히 건너뛴다.
- 요청서 표는 R3-01 ③ (비-bool → TECH) 을 새 시험에 대응시킨다. 그러나 새 시험에 비-bool 입력 사례가 없다. 그 동작은 코드 판독으로만 선다.
- 표지: 코드 판독

### R4C-05 (P3, 조건부) — 같은 부류가 두 필드에 남았다
- `detached` · `detach_stabilization_complete` 는 아직 `is not True` 로 본다. 없음 · 비-bool 이 진짜 False 와 같은 사유 (`_not_detached` · `_detach_stabilization_incomplete`) 로 간다.
- 보이는 HOLD 정규식에는 이 둘이 없다. 안 보이는 앞부분이 이 둘을 HOLD 로 잡는다면, 깨진 영수증이 `SCIENTIFIC_HOLD` (rc=0) 가 된다.
- 권고: §5-7 D 의 INFO 두 줄이 False 면 문제 없다. True 면 R3-01 ③ 과 같은 꼴로 바꾼다.
- 표지: 코드 판독 · 조건부

## §4 닫은 것 · 닫지 않은 것

닫은 것 (이 리뷰 범위):
- R3-01 앞 절반 (관통 팔 τ² ≤ 0 이 GO/HOLD 로 새던 것): 네 곳 모두 기술 오류로 막힌다. 직접 재현 (함수 수준) · 코드 판독.
- R3-01 뒤 절반 (수렴 비관통 τ² = null 을 기술 오류로 오분류): `SCIENTIFIC_HOLD`, 기술 사유 []. 직접 재현 (함수 수준).
- R3-01 ③ (비-bool 분리): 코드상 닫힘. 직접 재현 (함수 수준, 뼈대). 이 패치의 시험은 이것을 다루지 않는다 (R4C-04).
- R3-02 원 반례 (11 → 21): 네 곳 모두 막힌다. 동시 변조는 VERIFY 에서 막힌다. 정직한 기록 거짓 거부 0 (꼴 i). 직접 재현 (함수 수준).
- R3-03: 라벨 일치. 코드 판독.

닫지 않은 것:
- 원본·번들이 필요한 것 전부 (§0 목록) → §5.
- R4C-01 – R4C-05.
- 관통 + FV 미수렴 + `tau2_bulk_fv=null` 은 코드상 `TECH_ERROR` 다 (HOLD 사유와 함께 나온다). prereg 는 수렴 미달을 과학 HOLD 로 둔다. 생산자가 미수렴 때 null 을 쓰는지 몰라 등급을 매기지 않았다. 쓴다면 R3-01b 와 같은 부류다. §5-5 grep · §5-7 G.
- 목표 미도달 · 미분리 같은 다른 정직한 HOLD 상태에서 높이·스프링백이 null 이면, 이제 QS · GRID 에서도 기술 오류가 된다 (전에는 VERIFY · SEEDS 만). 생산자 출력을 보지 못했다.
- 높이가 없는 옛 영수증 (Wave 1B 등) 을 QS 로 다시 평가하면 기술 오류가 된다 (QS 의 스프링백 검사는 조건이 없다). Wave 1C 투입과는 무관하다.
- `tau2_bulk_fv` 는 `> 0` 만 강제한다 (0.5 · 1e-300 통과). 이 패치가 말한 보장과는 맞다. 물리 하한은 이 보장 밖이다.
- 런처 수준 주장 (모의 사례 8 · 9 · 10, 재개 9/9 스킵) 은 요청자 보고다.

## §5 투입 전 PC 확인 블록

WSL 에서 읽기만 한다. 원 저장소는 바꾸지 않는다. 3) 의 `python3` 와 7) 의 `python3` 는 같은 환경 (40/40 을 돌리는 그 환경) 이어야 한다.

```bash
# === R4 투입 전 PC 확인 (WSL · 읽기 전용) ===
REPO=<Windows 사용자 폴더>/agy/dem-agy
BUNDLE=<Windows 사용자 폴더>/agy/suyoung_3d_wave1c_kgy_1204/wave1c_4fb83ba6f_bundle.tar.gz
W1B=<Windows 사용자 폴더>/agy/wave1b_f832b80c3_results/extracted/out_wave1b_f832b80c3
PROBE=<Windows 사용자 폴더>/Downloads/r4_review/delivery/pc_probe_r4.py   # 이 리뷰 delivery 를 둔 곳으로 바꾼다
g() { git -c safe.directory="$REPO" -C "$REPO" "$@"; }
F3="docs/reviews/suyoung_3d_wave1c_m3_qual_20261204/preregistration.md scripts/suyoung_3d_am_benchmark.py scripts/test_suyoung_3d_am_benchmark.py"

# 1) 핀 · 부모 · 바뀐 파일
g rev-parse 4fb83ba6f                    # 기대: 4fb83ba6f73ad4c4fda8975309c74ba92c70aa93
g rev-parse HEAD                         # 기대: 같은 값 (다르면 작업 트리는 이 리뷰 대상이 아니다 — 아래는 커밋 기준)
g log -1 --format=%P 4fb83ba6f           # 기대: 8ad596c4b93bc0753117e0cb101b4b5bf284564b (부모 하나)
g diff --name-only 8ad596c4b 4fb83ba6f   # 기대: 정확히 3 줄 = F3

# 2) 이 리뷰가 읽은 패치 = 그 커밋 (blob 앞 9 자리) · CR
for f in $F3; do echo "$f $(g rev-parse 8ad596c4b:$f | cut -c1-9) -> $(g rev-parse 4fb83ba6f:$f | cut -c1-9) CR=$(g show 4fb83ba6f:$f | grep -c $'\r')"; done
# 기대: 2d9664133 -> 36ea7840f · 6689aa8bf -> 2df92078d · cd6122b4d -> 957bfda2d · CR=0 셋

# 3) 깨끗한 사본 · 공식 회귀 · CLI
CLEAN=$(mktemp -d); g archive 4fb83ba6f | tar -x -C "$CLEAN"
(cd "$CLEAN" && python3 scripts/test_suyoung_3d_am_benchmark.py 2>&1 | tail -3)   # 기대: Ran 40 tests ... OK
HLP=$(mktemp); python3 "$CLEAN/scripts/suyoung_3d_am_benchmark.py" --help > "$HLP" 2>&1; echo "help_rc=$?"; head -60 "$HLP"
# 기대: help_rc=0 · 8 CLI 목록 (이 리뷰는 원본이 없어 이름·호출 꼴을 확정하지 못했다 — 목록의 8 개를 하나씩 --help)

# 4) 번들
sha256sum "$BUNDLE"; stat -c %s "$BUNDLE"   # 기대: 5216e3de693311d877615ba6b9d894fdca11166a0f73c1a97bbeeb37f092f8ea · 131861
B=$(mktemp -d); tar -xzf "$BUNDLE" -C "$B"
RUN=$(find "$B" -name run_wave1c_kgy.sh); PRE=$(find "$B" -name kgy_preflight_wave1c.sh); MAN=$(find "$B" -name manifest_4fb83ba6f.sha256)
sha256sum "$RUN" "$PRE" "$MAN"
# 기대: 4ef3d7ce819b05e487a86fe8a1e7eb30b74ff87526f071384f8eea2115cc2078 · 7ba124aa0841f233763a12a6c1231d3673360eaa6efe612b6527ed26be96d569 · 73658ffcdee0506345fe4aeb9f6a734274f01f65b71fd4657eae568620ee2b11
(cd "$(dirname "$MAN")" && sha256sum -c "$(basename "$MAN")")   # 기대: OK 7 줄 · 실패 0
while read -r h p; do p=${p#\*}; p=${p#./}; echo "$p manifest=${h:0:12} git=$(g show "4fb83ba6f:$p" 2>/dev/null | sha256sum | cut -c1-12)"; done < "$MAN"   # 기대: 7 줄 모두 manifest = git
grep -rlI $'\r' "$B" | wc -l                                              # 기대: 0
grep -rIlE '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}' "$B" | wc -l   # 기대: 0
bash -n "$RUN" && bash -n "$PRE"; echo "bash_n_rc=$?"                       # 기대: 0
(cd "$(dirname "$RUN")" && timeout 60 bash "$RUN" </dev/null >/dev/null 2>&1; echo "noarg_rc=$?")   # 기대: 2 (임시 폴더 안 · 아무것도 시작하지 않음)
(T=$(find "$B" -name test_suyoung_3d_am_benchmark.py); cd "$(dirname "$T")" && python3 "$T" 2>&1 | tail -3)   # 기대: Ran 40 tests ... OK
find "$B" -name preregistration.md | wc -l   # 0 이면 번들 사본의 R3-03 문서 대조는 건너뛴 것 (R4C-04)

# 5) 생산자 경로 (R4C-01 · 열린 항목)
python3 - "$CLEAN/scripts/suyoung_3d_am_benchmark.py" <<'EOF'
import ast, sys
src = open(sys.argv[1], encoding="utf-8").read(); L = src.splitlines(); t = ast.parse(src)
fn = next(n for n in ast.walk(t) if isinstance(n, ast.FunctionDef) and n.name == "run_am_3way_benchmark")
nm = lambda node: {x.id for x in ast.walk(node) if isinstance(x, ast.Name)}
asg = sorted(n.lineno for n in ast.walk(fn) if isinstance(n, ast.Assign) and any("z_bed_load_um" in nm(tg) for tg in n.targets))
calls = sorted(n.lineno for n in ast.walk(fn) if isinstance(n, ast.Call) and getattr(n.func, "id", getattr(n.func, "attr", "")) == "save_benchmark_state_npz")
print("assign_lines", asg, "save_call_lines", calls)
for ln in asg: print(" ", ln, L[ln - 1].strip()[:140])
sig = next(n for n in ast.walk(t) if isinstance(n, ast.FunctionDef) and n.name == "save_benchmark_state_npz")
print("z_bed_load_um_keyword_only", "z_bed_load_um" in [a.arg for a in sig.args.kwonlyargs])
EOF
# 기대: assign_lines 에 save_call_lines 보다 앞선 줄이 있다 · 그 대입에 round( 가 없다 · z_bed_load_um_keyword_only True
grep -nE "springback_pct *=|z_bed_(load|unload|ul)_um *=" "$CLEAN/scripts/suyoung_3d_am_benchmark.py" | head -20
# 기대 (눈): 영수증 높이 = round(…, 4) · springback_pct = round(100*(제하 - 적재)/max(적재, 1e-6), 3) 이고, 그 제하·적재가 NPZ 에 넘기는 반올림 전 변수와 같다 (꼴 i)
grep -nE "tau2_bulk_fv *=|\"tau2_bulk_fv\"" "$CLEAN/scripts/suyoung_3d_am_benchmark.py" | head -20
# 기대 (눈): 비관통이면 키를 None 으로 쓴다 · 관통 + 미수렴일 때 None 을 쓰는지 본다 (§4 열린 항목)
grep -c "run_am_3way_benchmark(" "$CLEAN/scripts/test_suyoung_3d_am_benchmark.py"   # 0 이면 생산자 경로를 지나는 CPU 시험이 없다 (R4C-01)
grep -c "tau2_nonpositive" "$CLEAN/scripts/suyoung_3d_am_benchmark.py"             # 기대: 0
grep -n "DEVELOPMENT_DATA_ONLY" "$CLEAN/docs/reviews/suyoung_3d_wave1c_m3_qual_20261204/preregistration.md"   # 기대: 모든 줄이 "DEVELOPMENT_DATA_ONLY / WAVE1_AM_3WAY"

# 6) Wave 1B 실영수증 양성 대조 (R4C-01 · 읽기만)
python3 - "$W1B" <<'EOF'
import sys, json, glob
from decimal import Decimal
import numpy as np
for jp in sorted(glob.glob(sys.argv[1] + "/*.json")):
    try:
        a = json.load(open(jp, encoding="utf-8"))
    except Exception as e:
        print(jp.rsplit("/", 1)[-1], "unreadable", type(e).__name__); continue
    if not isinstance(a, dict) or "springback_pct" not in a:
        continue
    vl = a.get("voxel_load") or {}
    row = {"file": jp.rsplit("/", 1)[-1],
           "types": [type(a.get("recontact_after_detach")).__name__, type(vl.get("se_percolating")).__name__, type(vl.get("fv_converged")).__name__],
           "tau2_key": "tau2_bulk_fv" in vl}
    zl, zu, sb = a.get("z_bed_load_um"), a.get("z_bed_unload_um"), a.get("springback_pct")
    if all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (zl, zu, sb)) and zl > 0:
        D = lambda x: Decimal(repr(float(x))); e = Decimal("0.00005")
        c = [((u - l) / l) * 100 for u in (D(zu) - e, D(zu) + e) for l in (D(zl) - e, D(zl) + e)]
        row["sb_in_window"] = min(c) - Decimal("0.00051") <= D(sb) <= max(c) + Decimal("0.00051")
    else:
        row["sb_in_window"] = "heights_missing"
    try:
        with np.load(jp[:-5] + ".npz", allow_pickle=False) as z:
            row["npz_z_bed_keys"] = [k for k in z.files if k.startswith("z_bed")]
            if "z_bed_ul_um" in z.files and isinstance(zu, (int, float)):
                v = float(np.asarray(z["z_bed_ul_um"]).reshape(-1)[0])
                row["npz_zbu_dtype"] = str(z["z_bed_ul_um"].dtype); row["npz_minus_json_zbu"] = v - float(zu)
    except FileNotFoundError:
        row["npz"] = "none"
    print(json.dumps(row))
EOF
# 기대: types ["bool","bool","bool"] · tau2_key true · sb_in_window true · npz_zbu_dtype float64
#       |npz_minus_json_zbu| ≤ 5.1e-5 이고 여러 팔에서 0 이 아니면 NPZ = 반올림 전 값 (꼴 i)
#       sb_in_window "heights_missing" 이면 실데이터로 꼴을 확인하지 못한 것 → 5) 의 눈 확인만 남는다

# 7) 실제 모듈 탐침 (이 리뷰가 재구성으로만 돌린 것을 진짜 함수로)
OUT=$(mktemp); python3 "$PROBE" "$CLEAN" > "$OUT" 2>&1; tail -1 "$OUT"
# 기대: PROBE_EXPECT_FAIL=0 PROBE_INFO=8   (FAIL 이 하나라도 있으면 투입하지 않는다)
grep '"INFO"' "$OUT"
# 읽는 법: D 두 줄이 false 면 R4C-05 없음 · F 세 줄이 verified=false 면 R4C-03 닫힘
#          G = 관통 + 미수렴 + null 의 분류 · H 의 변조 줄이 GO 면 R4C-02 가 실제 코드에서도 성립
```

## §6 이 리뷰에서 돌린 것

- 입력 무결성: 묶음의 `SHA256SUMS.txt` 로 세 입력 파일 OK. 패치 sha256 `0ae4f5674a92c0993ca1dd3f5b47479c3e64cc546d639043d4064123d7b74c9d`. 패치 · 요청서에 CR 0. 번들 해시 줄은 요청서의 `5216e3de…` 와 같다 (번들 자체는 없음).
- `harness.py` (Python 3.11.18 · numpy 2.4.6 · Decimal 28 자리 · `python3 -I` · 약 21.5 초) → `harness_output.json`.
  - 옮김 자체검사 6/6: 두 헬퍼 · NPZ 교차검사 본문 (패치 182–204 줄) · 공통 QC 의 바뀐 줄 · HOLD 정규식 꼬리 · 시험 `_mk`.
  - 패치 자동 파싱: 호출 위치 (새 파일 줄 번호) · `tau2_nonpositive` 를 담은 지운 줄 4 개 (규칙 1 · 사유 3) · 새 사유 문자열.
  - §2 의 재현 전부. 재구성 헬퍼 판 셋 (strict · bool 받음 · 문자열 받음) 과 Decimal 판 둘 (repr · exact) 로 돌렸다.
  - 키워드 전용 인자 꼴 · 위치 인자 꼴 컴파일 대조.
- `pc_probe_r4.py`: PC 에서 실제 모듈로 돌릴 탐침 (EXPECT 44 · INFO 8). 시험의 `_mk` · `_write_arm` 을 그대로 옮겼다. 여기서는 대역 모듈로 문법·흐름만 돌려 봤다 (rc 0). 그 결과는 판정에 쓰지 않았다.
- 원 저장소 · git · 네트워크 · GPU 는 쓰지 않았다.
- 파일 sha256: `harness.py` `a32878ac1a504ddae7188fb6b25fb3db9c3286d454efeddf7f9c4674f89c36e1` · `pc_probe_r4.py` `72424d555029d5de03fdb0e71ee201f0983d1f02c9ef14a74aac3b78eb765632` · `harness_output.json` `2518fda10d83816fa50b9ce3f618b277b5c35f86d996ff7db39e0ccee7c12e6f`.

## 7. 메인 세션 확인 · 운영 주의 (12-06 · independent assistant, not Codex)

- 하니스 다시 돌림 (`python3 -I harness.py <patch> <out>`) = 조수 출력과 같음 (616 칸 · 시간 · 경로 칸 빼고 차이 0).
- R4C-04 직접 확인: prereg (패치 24 행) = NPZ `z_bed_ul_um` ↔ 영수증 `z_bed_unload_um` `<= 6e-5 µm` · prereg 의 NPZ 키 = `z_bed_ul_um` 만 (`z_bed_load_um` 없음).
- **운영 주의 (판정과 따로)**: 12-06 DFT 쪽 알림 = kgy RTX 3090 한 장을 며칠 쓴다 (Li 자리 MD). 이 9 팔 투입 대상도 kgy GPU 다 → **투입 전에 DFT 쪽에 먼저 알리고 자리 · 시점을 맞춘다** (1저자).
