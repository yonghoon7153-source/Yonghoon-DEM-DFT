[CODEX 독립 리뷰] W1H-V06-RECHECK-1216 — HOLD
요청: docs/reviews/rebuttal_w1h_v06_recheck_request_20261216.md

**[추론] Wave 1H v0.6 CPU 후처리·평가 도구의 채택을 보류한다.** A-9의 API 숫자 규칙에서 새로 확인한 반례 한 종류가 기계·수송 판정과 다음 단계 지시를 바꾼다. **P1 1건, 비차단 P2 2건·P3 1건**이다. [직접 재현] 같은 음수 원문을 JSON에 넣으면 두 관문 모두 기술 오류로 멈추지만, 숫자로 변환 가능한 튜플로 API에 넣으면 상태 파일 네 개를 확인하고도 두 관문이 모두 GO다. 이 차이는 v0.5에도 있었다. v0.6이 새로 만든 수치 회귀로 세지 않았다.

[원자료 대조] 요청서 §0·§1과 §2의 처분만 검토했다. 백업 가지에서 받은 핀은 `3dcd5d45f96daae8e69b712a0c807bc61938fed9`다. H와 G는 각각 `scripts/suyoung_3d_wave1h.py`와 동결 `scripts/suyoung_3d_wave1g.py`다. 등록 §8-A A-8·A-9는 아래 명령록의 등록문 344·346행이다. 증거는 `docs/reviews/codex_w1h_v06_recheck_evidence_20261216/`에 두었다. 출력 이름은 별도 표시가 없으면 `posix/` 아래다.

[직접 재현] `DEVELOPMENT_DATA_ONLY`, `physics_result=false`, `stage3_go=false`, `three_dimensional_go=false`, `z_alignment_tested=false`, `contact_area_role=diagnostic_only`, `contact_area_gated=false`를 확인했다. 아래 판정값은 합성 시험의 결과다. TECH는 `TECH_ERROR`를 줄여 썼다. [미확인] 실제 14c 결과·서버 상태·외부 실행 블록에 미치는 영향. 이번 회차 타 창 판정문과 §6 제한 자료는 열지 않았다.

## 지난 지적 7건

| 지적 | 처분 | 근거 |
|---|---|---|
| H5-P101 | 닫힘 | [직접 재현] 정수·소수·지수 표기의 두 세쌍, 10²³, 2⁵³+1이 각각 한 결론이다. Q1. |
| H5-P102 | 부분 | [직접 재현] 확장 정밀도와 배열의 원 반례는 TECH다. 변환 가능한 튜플은 수치 검사를 지나간다. H6-P101. |
| H5-P201 | 닫힘 | [직접 재현] 세 명령의 이름 없는 출력 24건은 전부 rc 2이고 변경 파일이 없다. |
| H5-P202 | 부분 | [직접 재현] 도움말·무인자·하위 명령의 깨진 표준 출력은 해결됐다. 사용법 오류의 표준 오류만 끊으면 종료값이 다르다. H6-P202. |
| H5-P301 | 닫힘 | [원자료 대조] A-9와 H 2471–2475행이 과학 비교 생략과 반환용 완료 분류를 구분한다. [직접 재현] 거부된 s101과 정상 s202의 호출을 구별했다. |
| H4-P101 | 부분 | [직접 재현] JSON의 원문 보존, 정수 표기와 지정된 확장형 반례는 해결됐다. H6-P101의 API 경계가 남는다. |
| H4-P201 | 부분 | [직접 재현] 잘못된 출력명과 기존 표준 출력 실패는 닫혔다. H6-P202의 표준 오류 경로만 남겼다. |

## 새 지적

### H6-P101 · P1 · 숫자 칸의 튜플을 컨테이너로 검사한 뒤 숫자로 사용한다

[직접 재현] `python3 -B -W default "$E/api.py"`로 재현한다. `api.stdout` 2–10행과 14–23행, 이전 도구 대조 `api05.stdout` 6·19행을 비교했다. 최소 입력은 아래와 같다. 두 형 모두 보관한 문자열 한 개만 사용한다.

```python
class Reading(NamedTuple):
    text: str
    def __float__(self):
        return float(self.text)

class Printed(NamedTuple):
    text: str
    def __float__(self):
        return float(self.text)
    def __str__(self):
        return self.text
```

| 바꾼 한 칸 | 기대 | 관측 |
|---|---|---|
| H1 `ke_am_over_wext_target = Reading("-1e-400")` | [추론] 숫자 칸의 비허용 형이므로 TECH/TECH, 다음 단계 중단 | [직접 재현] `FULL / THIS_RUN`, GO/GO, 사유 없음, `separate_12c_qualification_registration_first_author` |
| 같은 칸 `Reading("0.0000001")` | [추론] KE 6자리 초과, TECH/TECH | [직접 재현] GO/GO. 0으로의 축소 없이도 통과 |
| H1 두 번째 오프셋의 `tau2_bulk_fv = Printed("4.5900000000000001")` | [추론] 수송 행 4자리 초과, TECH/TECH | [직접 재현] GO/GO. 원래 4.59는 GO/SCIENTIFIC_HOLD |

[직접 재현] 첫 두 행은 공식 `_cli_full_setup`의 12c 사본과 소형 상태 파일에 맞춘 시험용 핀, 고정 RAM 응답, 합성 14c를 썼다. 정상 CLI에서 평가기에 전달된 인자를 복제해 API 한 칸만 바꿨다. 실제 기계·수송 함수는 그대로 실행했다. `Decimal("-1e-400")`은 TECH/TECH, 일반 튜플도 필수값 오류, 숫자 0은 GO/GO다. 원문 그대로인 JSON 수·문자열·배열·객체의 대응 반례는 모두 rc 2였다(`cli.stdout` 11–15행).

[직접 재현] 마지막 행은 test_62처럼 `_four_receipts`를 쓴 별도 부분 검사다. 상태 파일은 없고 `PARTIAL_NPZ_NOT_CHECKED`다. 정확한 유리수로 5.10과 4.59 각각 16개를 곱하면 `4.59^16 × 10^16 = 5.10^16 × 9^16`이다. 한 행만 4.5900000000000001로 바꾸면 왼쪽이 커진다. 같은 값을 Decimal로 주면 비교 전에 거부한다. 튜플로 주면 자릿수 검사가 4.59를 읽고 최종 곱은 더 큰 원문을 읽어 엄격한 10% 경계의 판정을 뒤집는다.

[원자료 대조] H 815–818·859–866행에서 튜플 하위 형을 순회하며 내부 문자열만 통과시킨다. H 838–844행은 `numbers.Number` 밖의 값을 자릿수 검사에서 제외한다. 이후 G 297–313·1791–1794행이 `float`로 읽는다. 수송은 H 684–687·720–721행이 `float`를 거치고 G 1967–1970행이 `Fraction(str(...))`로 읽는다.

[추론] 두 증상은 원인이 같아 한 건으로 묶었다. 수치로 소비할 위치에서는 컨테이너 순회와 별개로 A-9의 정확한 숫자 형을 먼저 확인한다. 허용하지 않은 값은 변환·비교 전에 TECH로 끝내고 일반 컨테이너의 기존 필수값 오류 코드는 유지한다. 위 두 종류의 입력과 정상 0, 정확한 수송 동률을 함께 회귀에 넣기를 권한다. 동결 G의 수식과 문턱을 바꿀 필요는 없다.

### H6-P201 · P2 · 거부한 형을 다시 읽어 고정 응답이 사라진다

[직접 재현] `python3 -B -W default "$E/api.py"`, `api.stdout` 10–12·20–21행. [원자료 대조] A-9의 기대는 비허용 형을 float 변환 전에 `raw_number_type`으로 분류하는 것이다. [직접 재현] 변환 호출만 세는 float 하위 형에서 최종 TECH에도 KE 3회, 수송 행 2회가 호출됐다. H1의 수송 행에 `np.array(10**400, dtype=object)`를 주면 H 2479→1853→735→720→685행과 G 303행에서 `OverflowError`가 났다. H1 `status`에 같은 문자열 두 개의 배열, r101 `pack_sha256`에 문자열 두 개의 배열을 각각 넣으면 H 2774행의 완료 분류 또는 2737행의 시드 비교에서 `ValueError`가 났다. 세 경우 모두 형 코드 자체는 잡았으나 API가 판정 객체를 반환하지 못했다.

[추론] 오판정이 게시된 증거는 없으므로 비차단이다. 비허용 형인 칸은 추가 자릿수 검사를 건너뛰고, 완료 분류와 교차 비교는 안전한 값에만 적용하도록 권한다. 완료 분류의 입력 자체가 깨지면 해당 분류도 TECH로 남긴다.

### H6-P202 · P2 · 사용법 오류에서 표준 오류만 끊긴 경우 종료값 불일치

[직접 재현] `python3 -B -W default "$E/cli.py"`, `cli.stdout` 23–28행. 읽는 끝을 닫은 파이프에 표준 오류만 연결하고 표준 출력은 수집했다. `--bad`, `EVAL_W1H --bad`, 필수 인자 없는 `VERIFY_REUSE` 모두 정상 파이프에서 rc 2다. [원자료 대조] A-9상 쓰기 실패는 고정 기록과 프로세스 rc 2여야 한다. [직접 재현] 표준 출력은 모두 `CLI / OUTPUT_WRITE_FAILED / output_write_failed:BrokenPipeError`와 rc 2를 담았다. 실제 종료값은 버퍼 사용 3/3에서 **120**, 비버퍼 3/3에서 **2**였다.

[원자료 대조] H 2998–3006행에서 처음 실패한 스트림 정보가 사라지고, 2833–2848행은 실패 기록을 표준 출력에 쓰는 데 성공하면 그 즉시 반복을 끝낸다. [추론] 최초로 실패한 표준 오류도 종료 시 다시 쓰지 않게 처리해야 한다. 사용법 오류에서 발생했고 과학 판정을 만들지 않았으므로 비차단이다.

### H6-P301 · P3 · 변경 범위 문장 한정

[원자료 대조] 요청서 §3의 “`scripts/` 변경 = 도구 · 시험뿐”에서 기대한 것은 두 경로다. [직접 재현] `python3 -B "$E/audit.py"`로 이름과 변경 형태만 비교하면 도구·시험 수정 둘 외에 별도 코팅 파일 추가 셋이 있다(`audit.stdout`). 내용은 판정하지 않았다. `docs/data` 트리 객체는 양 핀에서 같다. [추론] “Wave 1H 관련 변경은 도구와 시험뿐이며 잠긴 생산자와 동결 1G는 동일하다”로 좁히면 된다.

## 요청서 답

**Q1 · FIX-1 — 닫힘.** [직접 재현] `numbers.stdout` 1–18·37–38행과 `compare.stdout` 1–5행의 `w_ext_load` 검사에서 `1000000000000000100`은 세 표기 모두 GO, `1000000000000000128`은 모두 TECH였다. 10²³은 정수·지수 모두 GO, 2⁵³+1은 정수·소수 모두 TECH, 1·1.00·1e0은 모두 GO였다. test_60·61의 신원·개수 정수 형 검사와 12c 결속도 통과했다. [직접 재현] 독립 대조는 NumPy의 최단 복원 표기를 기준으로 정수 5,397개를 세 표기씩 대조했다. 16,191건 불일치 0, 절댓값 2⁵³ 미만 표본 1,687개 전부 통과했다. `0`, `-0.0`, `0e-400`은 통과했고 KE 0.01은 기계 SCIENTIFIC_HOLD였다. [추론] 이 검사는 최단 표기의 일치에 한정한다. 높이 뺄셈의 기존 이진 반올림은 `compare.stdout` 6–13행에서 그대로다.

**Q2 · FIX-2 — 정책은 수용, 구현은 부분.** [직접 재현] 지난 확장 정밀도·0차원 배열 반례는 KE와 수송 행 모두 TECH다. NumPy float64 정상값과 정확 동률은 유지하며 글이 다른 인쇄 모드는 test_62에서 거부했다. `np.str_`은 문자열 하위 형이어서 여분의 글 칸에서는 통과했다(`api.stdout` 13행). 공개 결과에는 시험 표식이 없었다. [추론] “다른 NumPy 스칼라 전부”라는 표현은 문자열 하위 형을 구별해야 한다. 숫자 위치에서 H6-P101을 막아야 A-9의 보장이 성립한다.

**Q3 · FIX-3–5 — 이름 검사와 종전 파이프 반례 해결, 오류 출력 일부 잔여.** [직접 재현] `streams.stdout`의 파일 14건과 파이프 10건에서 이전 9행이 달라졌다. 기존 파일이 그대로이고 이웃 파일 생성도 없었다. 추가로 `cli.stdout` 20–22행에서 세 명령 각각 8종의 끝 경로를 거부했다. 정상 도움말 rc 0과 깨진 표준 출력 rc 2, 색을 끈 해석기·형식기의 test_52·58·65가 빠른 시험과 전체 시험에서 모두 통과했다. 표준 오류 단독 실패는 H6-P202다. [미확인] 실제 Python 3.14와 NumPy 조합은 이 환경에서 확인하지 못했다. [요청자 보고] 3.14.5의 대역 시험과 변이 21/21.

**Q4 · FIX-6 및 §2 — 문장 수용, 위 예외 한정.** [직접 재현] `api.stdout` 4·9행에서 거부된 s101의 기계 비교·수송 비교·상태 검사는 생략됐다. s202만 상태 검사 2회와 수송 비교를 했고 H1 완료 분류 호출은 남았다. `binding.stdout`에서 양 시드 모두 창 생략·등록 규칙은 124항목 OK, 다른 창·마지막 오프셋 변조는 TECH, C1R의 1e−400은 비교 0건으로 거부했다. [직접 재현] `cli.stdout` 19행의 입력 파일 뒤 `/.`는 Path 변환으로 정상 입력과 같은 판정이었다. [추론] 입력은 정규화한 파일 기준, 출력은 원문 이름 기준으로 구별하면 수용할 수 있다. 정상 사용법 오류는 argparse 규약으로 둔다. 출력 쓰기 실패 시 남은 과거 파일이나 run id 미검증을 새 성공 근거로 쓰지 않는다. A-9상 v0.3–v0.5 CPU 산출은 채택하지 않으며 재개에는 별도 1저자 결정이 필요하다.

## 검증 범위와 명령록

[원자료 대조] `audit.stdout`에서 시험 선행 `a748e9e70`은 시험 +435/−0행이고 당시 도구는 v0.5였다. 기존 test_58에서 지원하는 해석기에 색 인자를 전달하고 test_60–65를 보탰다. `cefa148dd`는 도구 +164/−50행과 시험 +38/−4행이고 시험 메서드 중 test_62가 보강됐다. `9c0b7bf48`에서 등록문 끝에 A-9 두 줄만 추가했다. 비준 판정표·우선순위·문턱·동결 수송 곱의 변경은 없었다. 도구·시험 SHA-256은 A-9와 일치하고 생산자 셋과 G의 바이트는 이전 핀과 같다.

[직접 재현] Linux 전용 Python 3.12.3·NumPy 2.5.5에서 적색 시험 70건 중 실패 5·오류 1·생략 2가 나왔다. 현 핀 빠른 시험은 68 통과·2 생략, 전체 70/70, 동결 1G 20/20, 경고 0건이었다. 전체 시험의 두 추가 검사는 초기화 직전의 모의 시험이다. `CHECK_W1H_OK`의 계획 SHA-256은 `77b8bf06b609ae9008cd111ed5df73100d71420e4a0bc8805e0d4c25ee6f0bb7`이다.

[직접 재현] 기계·기술 경계 225,016개에서 표기 변환으로 판단이 갈린 43,262개 중 수용 0건, 생산자 형식 1,008건 전부 통과했다. 과거 대조 27행·113행·51행은 바이트 동일했고 허용 범위 17·사유 723은 유지됐다. `numbers.stdout`은 42행 중 12행이 달라졌다. `count.stdout`·`trace.stdout`·`binding.stdout`은 판 행만 달랐다. `api.py`와 `cli.py`의 현 핀 출력은 각각 두 번 실행해 바이트 동일했다. [요청자 보고] 별도 환경의 전체 JSON 133개 결과. [미확인] 그 133개 전체를 독립 재검사하지 않았다. 직접 대조한 봉인 수송 행은 1F 128개와 1G 54개다.

[직접 재현] 다음은 실행한 명령의 상대 경로 표기다. `python3`은 전용 환경을 가리킨다. `audit.py`와 분리 트리 생성은 별도 로컬 Python에서 실행했다. `red_launch.py`는 시험 경로가 개인 경로로 기록되지 않도록 상대 이름으로 컴파일한다. 증거에 개인 경로가 없는 원 출력과 재현 스크립트를 보관했다.

```bash
E=docs/reviews/codex_w1h_v06_recheck_evidence_20261216
P=docs/reviews/codex_w1h_v05_recheck_evidence_20261216
R=docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215
B=$(mktemp -d)
unset PYTHONUNBUFFERED W1H_HEAVY
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
git diff c969bc0b7 3dcd5d45f -- scripts/suyoung_3d_wave1h.py "$R/preregistration_draft.md"
git diff c969bc0b7 a748e9e70 -- scripts/test_suyoung_3d_wave1h.py
sha256sum scripts/suyoung_3d_wave1h.py scripts/test_suyoung_3d_wave1h.py scripts/suyoung_3d_wave1g.py scripts/suyoung_3d_am_benchmark.py scripts/suyoung_3d_stage4_dev.py scripts/additives.py
python3 -B "$E/red_tree.py" "$B/red"
(cd "$B/red" && python3 -B -W default "$OLDPWD/$E/red_launch.py")  # expected rc 1
(cd "$B/red" && python3 -B -W default "$OLDPWD/$E/api.py")
python3 -B -W default scripts/test_suyoung_3d_wave1h.py
W1H_HEAVY=1 python3 -B -W default scripts/test_suyoung_3d_wave1h.py
python3 -B -W default scripts/test_suyoung_3d_wave1g.py
python3 -B -W default scripts/suyoung_3d_wave1h.py --check-w1h
python3 -B -W default "$R/v05_fix_evidence_20261216/count_boundaries.py"
python3 -B -W default "$R/v05_fix_evidence_20261216/trace_gate_reads.py"
python3 -B -W default docs/reviews/codex_w1h_fix_recheck_evidence_20261215/verify.py
for f in numeric_cases streams binding compare; do python3 -B -W default "$P/$f.py"; done
python3 -B -W default "$P/prior.py" probe
sed 's/v0\.5/v0.6/g' "$P/prior.py" > "$B/current.py"
python3 -B -W default "$B/current.py" boundary
python3 -B -W default "$E/api.py"
python3 -B -W default "$E/cli.py"
python3 -B "$E/audit.py"
```

[추론] 채택 보류를 푸는 데 필요한 확인은 H6-P101의 잘못된 숫자 형이 기계·수송에서 모두 TECH로 끝나고 정상 대조가 유지되는지다. P2·P3는 알려진 한계로 분리했다. 서버 작업이나 실제 결과 판독은 수행하지 않았다.
