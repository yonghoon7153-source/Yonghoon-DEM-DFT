[CODEX 독립 리뷰] W1H-V05-RECHECK-1216 — HOLD
요청: docs/reviews/rebuttal_w1h_v05_recheck_request_20261216.md

**[추론] HOLD 범위는 Wave 1H v0.5와 등록 §8-A A-8에 따른 CPU 후처리·평가 채택이다.** 새 P1 두 건이 합성 입력에서 두 관문의 판정 또는 다음 단계 지시를 바꾼다. 공개 CLI는 같은 수의 표기를 바꾸자 결과가 갈렸고, API는 음수 KE를 0으로 읽어 두 관문을 통과시켰다. 새 P2 두 건과 P3 한 건은 비차단이다.

[원자료 대조] 고정 핀 `c969bc0b7a827cd9e7a1365291a8457fb2020ead` · 요청서 §0·§1만 재확인했다. 아래 H는 `scripts/suyoung_3d_wave1h.py`, G는 동결 `scripts/suyoung_3d_wave1g.py`다. 증거 위치는 `docs/reviews/codex_w1h_v05_recheck_evidence_20261216/`이며 출력 행 번호는 그 안의 `posix/` 기준이다.

[직접 재현] `DEVELOPMENT_DATA_ONLY` · `physics_result=false` · `stage3_go=false` · `three_dimensional_go=false` · `z_alignment_tested=false` · `contact_area_role=diagnostic_only` · `contact_area_gated=false`를 확인했다. 문턱·정의·판정표를 바꾸지 않았다. 아래의 GO·HOLD는 합성 시험의 반환값이다. [미확인] 실제 14c 결과 및 서버 작업 상태. 실제 결과에 끼친 영향은 평가하지 않았다.

## 지난 지적

| 항목 | 처분 | 근거 |
|---|---|---|
| H4-P101 | **부분** | [직접 재현] JSON의 `-1e-324`, `-1e-400` 및 API의 `Decimal('-1e-400')`은 TECH로 바뀌었다. 이전 기계 입력 70건 중 변환 전후 판단이 갈리는 20건 전부 거부, 그 밖에 16건 거부, 34건 원문과 일치. 정수와 확장 정밀도 입력에 아래 두 반례가 남는다. |
| H4-P201 | **부분** | [직접 재현] 맨 경로 `.`, `/`, 빈 문자열, `..`는 rc 2 고정 코드다. 깨진 표준 출력의 `--check-w1h`는 버퍼 유무와 무관하게 rc 2로 끝났다. 경로 뒤의 빈 파일명과 명시적 도움말은 별도 한계가 있다. |
| H4-P301 | **닫힘** | [원자료 대조] A-8 344행, 요청서 §2, H:2814–2819·2861–2872의 원본/재계산본 구분이 일치한다. [직접 재현] 수송 행 변조 30건 전부 rc 2. 원본 거부 24건은 상태 신원 검사 2회·`PARTIAL_NPZ_NOT_CHECKED`·해당 짝 상세 상대차 없음. 재계산본만 거부한 6건은 검사 4회·`FULL`·상대차 있음·결속 실패로 두 관문 TECH다. FULL은 검사 범위다. |

## Q1 · 수치 입구가 판정 뒤집힘을 막는가

[추론] 전체 닫힘으로 볼 수 없다. 다음 두 반례의 기준은 A-8과 H:75–86·746–757의 최단 십진 표기 및 저장 자릿수다. `TECH`는 `TECH_ERROR`를 뜻한다.

[직접 재현] 재현 명령은 아래 명령록의 `numeric_cases.py`, `compare.py`다. 공식 시험의 `_cli_full_setup`으로 봉인 12c 영수증·t16의 사본, 소형 상태 파일, 합성 14c 두 팔, 실행 표지를 만들었다. 소형 파일에 맞춰 시험용 12c 핀을 대체하고 RAM 조회를 고정했다. 판정 함수는 실제 코드로 실행했다. 대조군은 `FULL / THIS_RUN / GO·GO`다. `EVAL_W1H`는 파일을 읽는 `main(argv)`로 불렀으며 API에는 대조군에서 받은 평가 인자를 복제해 넣었다.

### H5-P101 · P1 · JSON 정수와 소수의 검사 기준이 다르다

[직접 재현] H1 영수증의 `w_ext_load` 토큰 하나만 바꿨다. 아래 두 값 모두 float64 최단 표기가 `1.0000000000000001e+18`이고, 그 이진수의 정확한 정수값은 `1000000000000000128`이다. 괄호는 rc다. 증거는 `numbers.stdout` 1–18·37–38행, `cmp04.stdout` 및 `cmp05.stdout` 1–5행이다.

| 십진값 | A-8 기대 | 정수 표기 실제 | 끝에 .0을 붙인 실제 | 지수 표기 실제 |
|---|---|---|---|---|
| 1000000000000000100 | 모두 GO/GO | TECH/TECH (2) | GO/GO (0) | `10000000000000001e2` GO/GO (0) |
| 1000000000000000128 | 모두 TECH/TECH | GO/GO (0) | TECH/TECH (2) | `1000000000000000128e0` TECH/TECH (2) |

[직접 재현] v0.4는 정수와 소수 네 경우 모두 GO였다. v0.5에서 두 번째 정수는 `separate_12c_qualification_registration_first_author`로 진행하고, 같은 수에 `.0`을 붙이면 `raw_number_not_float64`로 `stop_report_to_first_author`가 된다. `10^23`의 정수 표기와 `1e23`도 갈린다. 대조군 `1`, `1.00`, `1e0`는 모두 통과하고 `2^53+1`과 그 소수 표기는 모두 거부한다. 큰 값은 자료형 검사용으로 넣었다. 실측 외부 일의 크기라는 주장은 없다.

[원자료 대조] H:435–438·463–477에서 정수는 두 파싱 모두 int다. H:760–777에서 Decimal에는 `Decimal(repr(f)) == val`, 정수에는 `f == i`를 쓴다. H:2355–2357은 양수·유한성을 본다. [추론] 비교 기준을 A-8대로 한 가지로 맞추고 정수 전용 신원·개수의 형식 검사는 별도로 보존한다. 이 두 세쌍을 CLI와 API 양쪽에서 같은 결론으로 확인해야 한다.

### H5-P102 · P1 · API에서 음수 KE와 수송 동률이 통과한다

[직접 재현] `numbers.stdout` 25–34행. H1의 `ke_am_over_wext_target` 한 칸에 0이 아닌 음수 `-1e-400`을 넣었다. 기대값은 원문 거부 또는 지원 밖 자료형 TECH다. Decimal은 기대대로 거부한다. 이 환경에서 가수부 63비트인 `np.longdouble('-1e-400')`과 `np.array(Decimal('-1e-400'))`은 둘 다 `-0.0`으로 좁아져 오류 없이 `FULL / THIS_RUN / GO·GO`와 다음 단계 지시를 낸다. 확장 정밀도 `-1e-6`은 기계 SCIENTIFIC_HOLD다.

[직접 재현] 같은 출력 39–42행. 별도 `_four_receipts` 합성 대조는 NPZ를 넣지 않은 `PARTIAL_NPZ_NOT_CHECKED`다. s101의 5.10 대 4.59는 정확히 10%라 수송 SCIENTIFIC_HOLD다. 14c의 두 번째 오프셋 한 행만 `4.5900000000000001`로 바꾸면 4자리 초과라 TECH여야 한다. Decimal은 TECH, 위 두 자료형은 모두 자릿수 오류가 없고 수송이 GO로 바뀐다. 이 반례는 실제 12c 재계산의 대조 결과와 분리했다.

[원자료 대조] H:778–795·663–666은 NumPy 부동소수에 원문 검사를 생략하고 자릿수 확인 때 float로 변환한다. 0차원 배열은 숫자형 분기 밖에 있지만 G:297–313에서 float 변환된다. G:1963–1973은 행의 `str`로 정확한 유리수 곱을 비교한다. [추론] 허용 자료형을 명시하고 배열은 거부한다. 확장형을 받으려면 축소 전에 원래 표기와 저장 자릿수를 확인하고 행 검증과 최종 비교가 같은 수를 읽게 한다. 동결 1G의 정확 곱을 바꿀 이유는 없다.

## Q2 · 아홉 칸과 수송 행에만 저장 자릿수를 적용해도 되는가

[추론] 범위는 수용한다. 위 두 입구 문제는 공통 숫자 검증에서 고쳐야 한다. [원자료 대조] H:287–307의 관문 아홉 칸은 Φ·압력 넷 5자리, f_AM 4자리, KE 둘 6자리, 외부 일 8자리다. 수송 행은 τ² 4·Φ 5·σ 6자리다.

[직접 재현] `count.stdout`에서 엄격 44·포괄 4 경계 196,324개와 기술 포괄 7 경계 28,692개를 합쳐 225,016개다. 원문과 변환 후 판단 차이 43,240 + 22개 중 수용된 차이는 0개, 생산자 형식 1,008개는 전부 통과했다. SELF-244의 집계 정정은 확인했다. `trace.stdout`의 수 경로 수는 평가 12c 88·14c 94, 결속 재계산 20·봉인 17이다. 두 출력은 각각 핀의 출력과 바이트가 같다.

[직접 재현] `compare.py`의 높이 대조에서 `z_at_target_box=0.554565`, `z_floor_box=0.024999999999999998`, 길이 20, 추적 높이 10.5911이면 오차는 원문 십진 계산으로 0.0002000000000000400, 동결 계산으로 0.00019999999999775753이다. 0.554564와 0.554565는 통과, 0.554566은 거부했다. 두 버전이 같다. [추론] 최단 표기 일치는 입력 변환의 성질이다. G:1475–1482에서 뺄셈과 곱셈까지 정확한 십진 산술이라는 보장으로 넓힐 수 없다. 여섯 자리에도 생기는 기존 한계라 새 차단으로 세지 않았다.

## Q3 · 거부한 짝의 처리와 12c 결속

[직접 재현] `binding.py`의 `previous.stdout` 및 `binding.stdout`에서 두 시드 모두 창 기록 생략과 `own_window_each_arm`은 124항목 비교 후 OK다. v0.5는 `intersect`, 규칙 null, 창 위끝 변조, 마지막 오프셋 변조를 거부한다. 봉인 또는 재계산 사본의 `c1r_roll.rel_tau2_raw=Decimal('1e-400')`은 v0.4의 OK에서 v0.5의 TECH로 바뀌며 비교 항목 수는 0이다. [추론] H:1565–1612의 이 처리는 수용한다. 서로 같은 십진 표기의 행을 한쪽만 Decimal로 바꾸면 일반 동등 비교가 거부하는 현상은 두 버전이 같다. 같은 JSON 수의 표기 문제와 구분한다.

**H5-P301 · P3 · 동결 함수 호출 설명.** [직접 재현] `numeric_cases.py`의 `numbers.stdout` 26행. 요청서 §2를 문자 그대로 적용하면 원문 오류가 난 짝에서 동결 호출은 0회여야 한다. 실제로 잘못된 팔의 기계 비교는 없고 수송 비교는 s202만 실행하며 s101 상세 상대차도 없다. 다만 `completion_read=true`다. [원자료 대조] H:2403–2417에서 짝 비교는 중단하지만 H:2704–2705는 반환용 상태 분류를 호출한다. [추론] 처리는 수용하되 문장은 “해당 짝의 과학 비교와 상태 파일 검사를 생략한다. 반환용 완료 분류는 수행한다”로 좁힌다.

## Q4 · 경로·출력 실패 및 인자 처리

[직접 재현] `prior.py probe`의 경로 6건과 파이프 1건은 모두 rc 2다. `streams.py`에서 표준 출력과 오류가 같은 닫힌 파이프여도 `--check-w1h`는 rc 2, 종료 예외가 없었다. test_58의 색 스위치 모의 시험도 통과했다. [미확인] Python 3.14 실기. [추론] 직전 반례는 닫혔으나 아래 두 예외까지 포괄하는 보장은 보류한다.

**H5-P201 · P2 · 원래 파일명이 사라지는 경로.** [직접 재현] `streams.py`의 `streams.stdout` 5–6·12–13행. 매번 새 임시 폴더에 시험 파일 `marker`를 두고 `--out marker/.` 또는 `--out marker/`를 넘겼다. 기대는 `output_path_without_name`, rc 2, 파일 무변경이다. 실제 `VERIFY_REUSE`는 rc 2이나 그 파일을 TECH 기록으로 덮었다. `RUN_TAU2_16`은 입력을 거부하면서 이웃 파일 두 개를 썼다. [원자료 대조] H:2203–2212·3013·3030·3039에서 Path 변환 뒤에는 마지막 성분을 잃는다. [추론] CLI 문자열에서 파일명 유무를 먼저 검사한다. 평가 숫자는 바뀌지 않았다.

**H5-P202 · P2 · 도움말 출력 실패.** [직접 재현] `streams.stdout` 15–24행. 읽는 쪽을 닫은 파이프에서 `--help`, `EVAL_W1H -h`도 출력 실패 시 rc 2 고정 기록을 기대했다. 버퍼 사용 시 둘 다 rc 120과 종료 예외, 비버퍼에서는 둘 다 rc 0이고 무인자 도움말은 rc 1이다. 고정 기록과 경로 노출은 없었다. [원자료 대조] H:3056–3073의 마지막 flush에 앞서 도움말은 인자 해석 중 종료할 수 있다. [추론] 도움말까지 보장하려면 출력 실패 처리를 통합한다. 평가 명령의 성공으로 해석하지 않는다.

## 실행·비회귀와 남은 일

- [직접 재현] `posix/audit.stdout`에 도구와 시험의 단계별 해시·변경량을 기록했다. `504dbf17`에서 기존 시험 메서드 변경 없이 55–59 추가, v0.4에서 해당 다섯 건 실패·2건 생략. `591295b4`에서 도구 +279/−25행, 시험 +33/−6행으로 56·57 보강. 핀에서 빠른 시험 62 통과·2 생략, 전체 64/64, 동결 1G 20/20, 경고 0건이다. `--check-w1h`는 `CHECK_W1H_OK`, 재사용 2·신규 2, 계획 SHA-256 `54b21c27bc3f1f915ea921da15674ae3632e6b987353eaf476380c0dfb52aebc`다.
- [원자료 대조] v0.4 대비 A-8 +2/−0행, 생산자 3파일과 1G 도구 해시 동일. `516f5b264`부터 허용 범위의 scripts·docs/data에서 H와 시험만 변경됐다. 이전 핀부터 바탕까지 타 트랙은 경로만 대조했다. [직접 재현] 직전 경계 51행 중 13행(허용 코드 702→723, 범위 17 유지), 46행(거부 사유 추가, TECH 유지)만 달랐다. 구 검증기 27행은 바이트 동일. 시험 표식 CANARY는 `numeric_cases.py`의 공개 결과와 콘솔에 나오지 않았다.
- [직접 재현] `prior.py`는 이전 원본을 수정하지 않고 판정 역전을 기대하던 단언 세 개를 현재 판정 검증으로 교체하고 경계 시험의 버전만 맞췄다. [요청자 보고] 다른 환경의 회귀와 변이 27/27. [미확인] 해당 환경과 변이 전수, 외부 실행 블록, 실제 파일·서버·GPU 상태. 이번 회차 타 창의 판정 및 §6 제한 자료는 읽지 않았다.
- [추론] 닫지 않은 두 P1은 정수·소수 표기의 대칭성과 API 원문 보존이다. 두 반례를 보완해 재확인하기 전에는 v0.5 후처리 채택을 보류한다. [원자료 대조] A-7·A-8상 기존 v0.3·v0.4 CPU 산출도 채택하지 않는다.

### 명령록

[직접 재현] 로컬 Linux Python 3.12.3, NumPy 2.5.5. 아래는 리포 루트에서 실행한 명령을 상대 경로로 정리했다. `python3`은 전용 환경 해석기다. 비어 있지 않은 두 출력 흐름은 가공 없이 보관했다. 시간 표기는 실행마다 달라질 수 있다.

```bash
E=docs/reviews/codex_w1h_v05_recheck_evidence_20261216
R=docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215
unset PYTHONUNBUFFERED W1H_HEAVY
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
git diff 516f5b264 c969bc0b7 -- scripts/suyoung_3d_wave1h.py scripts/test_suyoung_3d_wave1h.py
git diff e61f54f08 c969bc0b7 -- "$R/preregistration_draft.md"
sha256sum scripts/suyoung_3d_wave1h.py scripts/test_suyoung_3d_wave1h.py scripts/suyoung_3d_wave1g.py scripts/suyoung_3d_am_benchmark.py scripts/suyoung_3d_stage4_dev.py scripts/additives.py
python3 -B -W default scripts/test_suyoung_3d_wave1h.py
W1H_HEAVY=1 python3 -B -W default scripts/test_suyoung_3d_wave1h.py
python3 -B -W default scripts/test_suyoung_3d_wave1g.py
python3 -B -W default scripts/suyoung_3d_wave1h.py --check-w1h
python3 -B -W default "$R/v05_fix_evidence_20261216/count_boundaries.py"
python3 -B -W default "$R/v05_fix_evidence_20261216/trace_gate_reads.py"
python3 -B -W default docs/reviews/codex_w1h_fix_recheck_evidence_20261215/verify.py
python3 -B -W default "$E/prior.py" probe
python3 -B -W default "$E/prior.py" boundary
python3 -B -W default "$E/numeric_cases.py"
python3 -B -W default "$E/binding.py"
python3 -B -W default "$E/compare.py"
python3 -B -W default "$E/streams.py"
python3 -B "$E/audit.py"
```

[직접 재현] 적색 대조는 `git show 504dbf17:<파일>`로 위 여섯 스크립트, 등록문, 1F의 all8 및 10c s101, 1G Stage 1의 세 영수증과 세 t16만 별도 폴더에 복원했다. 그 폴더에서 아래 시험과 같은 증거의 `binding.py`, `compare.py`를 실행했다. 출력은 각각 `red.*`, `previous.stdout`, `cmp04.stdout`이다. 현 핀 출력은 `quick.*`, `heavy.*`, `frozen.*`, `binding.stdout`, `cmp05.stdout` 등이다. Windows의 별도 Python으로 실행한 `audit.py`는 입력 범위를 지정해 Git 이력과 출력 사본을 대조한다.

```bash
python3 -B -W default -c 'f="scripts/test_suyoung_3d_wave1h.py";__file__=f;import pathlib;exec(compile(pathlib.Path(f).read_bytes(),f,"exec"))'
```
