[CODEX 독립 리뷰] W1H-V04-RECHECK-1216 — HOLD
요청: docs/reviews/rebuttal_w1h_v04_recheck_request_20261216.md

**[추론] Wave 1H v0.4와 등록 §8-A A-7을 CPU 재평가에 채택하는 일은 보류한다.** Q2에서 기계 관문이 원문상 실패해야 할 입력에 두 시드 종합 GO를 내고 다음 단계 지시까지 바꿨다. 새 P1 1건이 보류 근거다. P2 1건과 P3 1건은 비차단이다. **수송 행의 기존 H2F-P101은 닫혔다.** 실제 14c 결과나 GPU 계산에 대한 판정은 내리지 않았다.

[원자료 대조] 리뷰 핀 `e61f54f08163829ade7f54cc5fb549c69eee6746` · 비교 핀 `5c14c273d606ed040047ab451c7d3336bd6ee376` · 요청 범위 Q1–Q4 · Ultra. 이하 경로는 저장소 기준, 출력 파일은 `docs/reviews/codex_w1h_v04_recheck_evidence_20261216/posix/` 기준이다. 근거는 등록문과 코드 차이, 동결 생산자, 재실행 결과 및 합성 반례다.

## 1. 새 P1 · H4-P101 · Q2 기계 관문의 원문 수가 판정 전에 달라진다

[직접 재현] `python3 -B -W default "$E/probe.py"`의 `mechanical` 70행. 기존 시험의 `_cli_full_setup`으로 봉인 12c 영수증 사본과 두 합성 14c 팔을 조립했다. 작은 상태 파일에 맞춰 12c 시험용 핀과 가용 메모리 조회만 대체했다. 한 번에 합성 영수증 한 칸만 바꿨다. 실제 `main(EVAL_W1H)`과 동결 판정 함수를 거쳐 게시 JSON을 읽고 원문은 별도 유리수로 비교했다. 정상 대조를 앞뒤로 확인했다.

| 합성 H1 원문 | 독립 기대 | 게시된 기계 / 수송 |
|---|---|---|
| `ke_am_over_wext_target=-3e-324` | 음수여서 기계 실패 | `SCIENTIFIC_HOLD / GO` |
| 같은 칸 `-1e-324` | 역시 음수여서 통과 불가 | **`GO / GO`**, `both_go=true` |
| 같은 칸 `-0.0`, `0`, `0.009999` | 모두 통과 | `GO / GO` |
| 같은 칸 `0.0099999999999999999` | 원문은 0.01 미만 | `SCIENTIFIC_HOLD / GO` |
| 같은 칸 `0.01` | 엄격한 상한에서 실패 | `SCIENTIFIC_HOLD / GO` |
| `phi_deformed_j_load=0.7586099999999999999`, G1 = 0.74861 | 차이 0.0099999999999999999 | 0.75861로 읽혀 `SCIENTIFIC_HOLD / GO` |

[직접 재현] 첫 두 입력은 한 글자만 다르다. `-1e-324`는 `-0.0`이 되어 `FULL`, `THIS_RUN`, 사유 없음, rc 0이다. `next_step`이 `stop_report_to_first_author`에서 `separate_12c_qualification_registration_first_author`로 바뀐다. 두 시드 각각의 AM·SE에 한 번씩 넣은 4건 모두 같은 거짓 통과다. 반대 방향은 16건이다. 상한 바로 안쪽의 KE 2종, Φ, f_AM, 압력 4종을 시드별로 시험했다. 이 70행은 v0.3의 `prior_mech.stdout`과 바이트가 같다. **이번에 발견한 잔여 결함이며 도구 변경으로 생긴 회귀는 아니다.**

[원자료 대조] `scripts/suyoung_3d_wave1h.py` 352–356, 421–434, 679–700, 2619–2628행에서 원문 십진 객체를 만든 뒤 수송 행만 확인하고 float 객체를 전달한다. 1699–1704행은 기계 값의 유한성을 확인한다. 2299–2319행과 등록 §4-1이 쓰는 `scripts/suyoung_3d_wave1g.py` 312–313, 1770–1794, 1810–1844행은 읽힌 float를 다시 십진으로 옮긴다. KE 조건은 `0 <= KE/W_ext < 0.01`이다. 1H 2497–2514행에서 시드 AND와 다음 단계를 정한다.

[직접 재현] `python3 -B -W default "$E/sweep.py"`는 두 봉인 기준 벡터의 경계 44곳에 각각 4,089개 원문을 놓은 별도 산술 검사다. 상한·절대차 179,916건 중 원문 실패 → 통과 0건, 통과 → 실패 43,228건이다. **별도 KE 하한** 32건에서는 실패 → 통과 12건이다. 생산자 자릿수로 만든 경계 대조 924건은 불일치 0건이다. 전체 CLI 실행 횟수와 구분한다. [요청자 보고] 앞선 179,916건의 원문 실패 → 통과 0건은 이번 상한 검사와 양립한다. 두 검사에서 개별 토큰까지 같은지는 [미확인]이다.

[추론] 고정된 짧은 십진 상한이 float 왕복 뒤에도 같으면 단조성 때문에 바깥 값이 엄격한 안쪽으로 들어오지는 않는다. 그러나 안쪽 값이 등호에 붙을 수 있고, **0을 허용하는 하한**에서는 아주 작은 음수가 0에 붙는다. 짝 평균 압력차는 두 판의 절대차 평균 이하여서 두 판이 통과하면 함께 통과한다. 집계 `tau2_geom16`은 1G 1871–1879, 1961–1973행에서 행으로 다시 확인하고 곱으로 채점한다. 등록 §3-1의 float64 C1R은 이 지적에 포함하지 않았다.

[원자료 대조] 실제 생산자 `scripts/suyoung_3d_am_benchmark.py` 5266–5274, 5295–5296, 5349–5350행은 Φ와 압력 4종을 5자리, f_AM을 4자리, KE 2종을 6자리로 저장한다. [추론] 반례는 이 규약 밖의 합성 입력이다. 정상 생산 자료에 같은 현상이 발생했다는 증거는 없다. 보류 이유는 손상 입력을 `FULL`에서 과학적 판정으로 채택하고 진행 지시까지 바꾼다는 점이다.

**[추론] 최소 종결안**은 이 8칸의 원문도 동결 함수 호출 전에 생산자 저장 자릿수로 검사하고 어긋나면 고정 코드와 양쪽 `TECH_ERROR`로 거부하는 것이다. API의 Decimal에도 같은 검사를 적용한다. 말단 0과 수치가 같은 지수 표기, 정확한 0은 보존한다. 문턱과 동결 계산은 그대로 두고, 위 반례 및 정상 경계 대조를 함께 고정한다.

## 2. 비차단 한계와 Q1·Q3·Q4

### Q1 · H2F-P101 / W1HGC-P101 CLOSED · H4-P301 (P3) 설명 정정

[직접 재현] `boundary.py` 51행의 v0.3 원출력은 직전 증거와 같다. v0.4에서는 판 이름과 허용 범위 표지만 조정해 실행했다. 달라진 행은 2, 13, 45, 46, 49, 51이다. `integer_check.py`로 확인한 `4.5899999999999998`의 정수 교차곱 차는 원문 음수, float로 읽은 뒤 양수다. v0.4는 이 행을 계산 전에 거부했다. `4.5899`는 수송 HOLD, `4.5900`과 `459e-2`는 GO다. API의 `Decimal('4.5900000000000001')`도 양쪽 TECH다.

[직접 재현] `probe.py`의 `source_row`는 10개 입력 역할 × 3개 칸에 float로는 같은 원문을 넣었다. **30/30 양쪽 TECH, rc 2, 공개 기록에서 비교 수치 제외**다. 요청서 §2의 일괄 `PARTIAL_NPZ_NOT_CHECKED` 설명에는 예외가 있다.

| 조건 | 예상한 설명 | 실제 |
|---|---|---|
| 평가에 직접 쓰는 영수증 또는 t16, 24건 | 해당 짝 검사 생략 | `PARTIAL_NPZ_NOT_CHECKED`, 신원 판독 2회, 해당 짝 상세 rel 없음 |
| 12c 재계산 t16만 불량, 6건 | 동일하게 부분 검사 | `FULL`, 신원 판독 4회, 결속 TECH, 상세 rel 있음 |

[원자료 대조] 1H 2643–2654행에서 재계산본은 결속 확인에만 쓰며 해당 짝의 계산 원천은 원래의 봉인본이다. 1251–1265, 1286–1298행에서 별도로 12c 입력 지문도 대조한다. [추론] 현재 처분을 수용한다. `FULL`은 NPZ 검사 범위다. 설명은 “평가 원본이 빠지면 해당 짝의 상태 검사를 건너뛴다. 재계산본만 거부한 경우 봉인본으로 검사를 계속하되 결속 실패로 두 관문 모두 TECH 처리한다”로 고치면 된다. “한 번 읽기”는 십진·float 두 객체를 만드는 한 호출에 해당한다.

### Q3 · H2F-P201 / W1HGC-P201 원 반례 CLOSED · 전체 쓰기 규약 부분 종결 · H4-P201 (P2)

[직접 재현] `probe.py`의 `path`, `pipe` 및 공식 test_52. 일반 파일을 상위 폴더로 쓴 양 명령은 rc 2, `OUTPUT_WRITE_FAILED`, `output_write_failed:FileExistsError`, 빈 stderr다. EVAL 상세 기록 쓰기가 막히면 공개 기록을 새로 내지 않고, RUN 거부 상세 쓰기가 막히면 거부 표지를 보존한다. 닫힌 콘솔 대조도 통과했다.

[직접 재현] 재현 명령은 `python3 -B scripts/suyoung_3d_wave1h.py RUN_TAU2_16 --arm w1h_m3_mu25_v0025_14c_s101 --npz absent.npz --out .`이다. EVAL과 RUN에서 각각 `--out .` 및 빈 인자 모두 기대한 고정 코드·rc 2 대신 rc 1, stdout 비어 있음, stderr traceback과 도구 경로 노출을 확인했다. 실제 경로는 기록하지 않았다. 별도로 `--check-w1h`의 stdout 파이프를 읽는 쪽이 먼저 닫히면 stderr에 고정 기록은 있으나 종료 시 추가 예외와 rc 120이 남았다. 이때 경로 노출은 없었다.

[원자료 대조] 1H 2012–2016, 2663, 2676, 2787, 2816–2819행에서 이름 없는 경로의 `with_name` 예외가 쓰기 보호 함수 바깥에서 난다. [추론] 출력 이름을 먼저 검사해 고정 코드로 반환하고, 파이프 실패는 종료 시 재시도까지 막은 뒤 프로세스 단위로 시험한다. 일반 쓰기 실패에서 옛 파일을 유지하는 처분은 A-7의 새 폴더·단일 실행 표지·정상 종료 의존 조건에서 수용한다. 두 예외도 비영 종료라 성공으로 진행하지 않는다.

### Q4 · 수용

[직접 재현] `probe.py`의 `api` 6건에서 동결 `_tau2_pair_rel_w1g`를 실제 호출하며 횟수를 관찰했다. 초과 정밀도 Decimal, 정확한 값인 `Fraction(459,100)`, 문자열, bool은 거부되며 정상 s202만 호출된다. s101 상세 rel은 없다. 정확한 Decimal과 float는 양쪽이 호출되고 정확히 10%인 동률은 수송 HOLD다. [추론] API에서 저장 수의 자료형을 제한하고 거부한 행의 계산을 건너뛰는 처분을 수용한다.

## 3. 비회귀 및 실행 기록

- [직접 재현] Python 3.12.3 · NumPy 2.5.5 · Linux CPU. 시험 선행판 `0013569c`은 v0.3 도구와 같은 바이트이며 59건 중 test_50–54만 실패, 2건 건너뜀. 구현판 `4511291f`에서 새 test_50–52에 대조가 추가됐다. 기존 54개 시험 함수의 구문 트리는 같다. v0.4 빠른 시험 57 통과·2 건너뜀, 대형 초기화 포함 **59/59**, 동결 1G **20/20**. 경고 0건. 대형 시험은 초기화 전까지만 진행한다.
- [직접 재현] `CHECK_W1H_OK`, 계획 SHA-256 `1e015cefaa0867b24faaff6dc261e0d680275d5e6ffeb4e7c9940b50da3e7142`, 사유 범위 17·코드 702. 기존 `verify.py` 27행 동일. 1F 128행·1G 54행 호환, 정수 구간 10,240건 불일치 0건. 이번 합성 TECH 공개 출력에서 비교 수치나 주입 표식이 새어나온 사례는 없었다. 출력 경로 예외는 위에 분리했다.
- [원자료 대조] `pins.sha256`, `audit.stdout`. 도구·시험 지문은 A-7과 일치한다. 지난 핀 대비 등록 원문 뒤에 2줄 추가, `scripts/`는 도구·시험만 변경, `docs/data/` 변경 0건이다. 동결 1G와 생산자 3파일은 동일하다. [추론] 등록 문턱·판정표·우선순위 변경이나 통과한 짝의 동결 수송 함수 우회를 찾지 못했다.
- [요청자 보고] 변이 시험 17/17, 14c 결과 열람 전 개정. [미확인] 그 변이 시험 전수, 외부 실행 블록, 서버 환경, 실제 GPU 상태와 14c 수치. [직접 재현] 이번 리뷰는 실측 14c·제한 자료·다른 판정문을 열지 않았고 서버 접속, 잡 실행, 새 시뮬레이션, 원격 쓰기를 하지 않았다.
- [추론] 남은 차단 범위는 H4-P101이다. 타 창 지적의 처분, VRAM, Windows 이식 및 현장 실행 승인은 이번 판정 밖이다. `DEVELOPMENT_DATA_ONLY`, `physics_result=false`, `stage3_go=false`, `three_dimensional_go=false`, 접촉면 진단 전용을 유지한다.

### 재현 명령

[직접 재현] 저장소 최상위에서 실행했다. `python3`는 위 버전의 로컬 인터프리터다. 증거 경로를 `E`로 둔다.

```bash
E=docs/reviews/codex_w1h_v04_recheck_evidence_20261216
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
unset W1H_HEAVY
git diff --stat 5c14c273d e61f54f08 -- scripts docs/data
git diff --name-status ab735a239 e61f54f08 -- docs/data
git diff 5c14c273d e61f54f08 -- docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md
git diff 5c14c273d e61f54f08 -- scripts/suyoung_3d_wave1h.py
git diff 0013569c 4511291f -- scripts/test_suyoung_3d_wave1h.py
sha256sum scripts/suyoung_3d_wave1h.py scripts/test_suyoung_3d_wave1h.py scripts/suyoung_3d_wave1g.py scripts/suyoung_3d_am_benchmark.py scripts/suyoung_3d_stage4_dev.py scripts/additives.py
python3 -B -W default scripts/test_suyoung_3d_wave1h.py
W1H_HEAVY=1 python3 -B -W default scripts/test_suyoung_3d_wave1h.py
python3 -B -W default scripts/test_suyoung_3d_wave1g.py
python3 -B -W default scripts/suyoung_3d_wave1h.py --check-w1h
python3 -B -W default docs/reviews/codex_w1h_fix_recheck_evidence_20261215/verify.py
for f in boundary integer_check probe sweep audit; do python3 -B -W default "$E/$f.py"; done
```

[직접 재현] 적색 시험은 별도 폴더에서 `git show 0013569c:<상대경로>`로 도구·시험과 의존 파일을 복사하고 같은 1F·1G 입력을 썼다. 직접 실행에서 5건 실패를 확인했다. 경로 비공개를 위해 같은 시험 바이트를 아래처럼 상대 파일명으로 컴파일한 두 번째 실행의 출력을 `red0.stdout`·`red0.stderr`에 그대로 보관했다.

```bash
python3 -B -W default -c 'f="scripts/test_suyoung_3d_wave1h.py";__file__=f;import pathlib;exec(compile(pathlib.Path(f).read_bytes(),f,"exec"))'
```

[직접 재현] `before.stdout`은 적색 사본에서 직전 `boundary.py`를 그대로 실행한 결과다. `prior_mech.stdout`은 그 사본에서 이번 `probe.mechanical`을 같은 설정으로 호출한 결과다. `integer_check.py`는 이전 검산의 마지막 단언을 TECH로 바꿨다. v0.4의 `boundary.py` 51행, `probe.py` 113행, `sweep.py` 5행은 각각 2회 출력 바이트가 일치해 한 벌만 실었다. `probe.py`는 관측값을 기록하므로 실행 성공과 제품의 판정 통과를 구별한다.
