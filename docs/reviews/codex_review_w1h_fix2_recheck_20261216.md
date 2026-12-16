[CODEX 독립 리뷰] W1H-FIX2-RECHECK-1216 — HOLD
요청: docs/reviews/rebuttal_w1h_fix2_recheck_request_20261216.md

**[추론] Wave 1H v0.3의 CPU 후처리·평가 결과 채택을 보류한다.** 저장 자릿수 밖의 JSON 숫자가 읽는 과정에서 4자리 값으로 바뀌어 두 시드가 모두 GO로 채택되는 P1이 한 건 남았다. GPU 두 팔의 유효성·취소·재실행은 판정 범위 밖이다.

[원자료 대조] 핀 `5c14c273d606ed040047ab451c7d3336bd6ee376`, 직전 `ab735a2394df58dc0169d24860b2b9183f6e50c6`. H·G는 각각 `scripts/suyoung_3d_wave1h.py`·`scripts/suyoung_3d_wave1g.py`의 현 핀 행 번호다. 등록서 §3과 §8-A A-6을 적용했다.

[직접 재현] `DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014` · `physics_result=false` · `stage3_go=false` · `three_dimensional_go=false` · `z_alignment_tested=false` · `contact_area_role="diagnostic_only"` · `contact_area_gated=false`.

## 새 P1 한 건 · H2F-P101 · HF-P101 부분 종결

[직접 재현] `python3 -B -W default "$D/boundary.py"`의 `raw_decimal` 42–47행. D는 아래 증거 폴더다. 정수곱이 10% 경계에 가까워지도록 고른 합성 H1에서 비원점 `offsets[1].tau2_bulk_fv`의 마지막 **한 바이트**만 0에서 8로 바꿨다. 두 입력 모두 4자리로 정확히 쓸 수 없다. 집계·다른 15행·영수증·NPZ·실행 표지는 그대로다.

| JSON 원문 | 로더가 넘긴 값 | 기대 | 실제 기계 / 수송 | rc |
|---|---|---|---|---|
| `4.5899999999999990` | `4.589999999999999` | 양쪽 TECH_ERROR | TECH_ERROR / TECH_ERROR | 2 |
| `4.5899999999999998` | `4.59` | 양쪽 TECH_ERROR | **GO / GO** · both_go=true | 0 |
| `4.5900`, `459e-2`, `4.59` | `4.59` | 양쪽 GO | GO / GO | 0 |
| `4.5899` 별도 정상 대조 | `4.5899` | 수송 SCIENTIFIC_HOLD | GO / SCIENTIFIC_HOLD | 0 |

[직접 재현] 공식 시험의 `_cli_full_setup`으로 봉인 G1·G3 t16을 그대로 쓰고, 외부 상태 대신 작은 4개 NPZ를 만들었다. 시험 안에서 12c 영수증·상태의 크기와 지문 핀을 이 사본에 맞추고 가용 RAM을 모의했다. 14c 두 팔은 합성이며 실제 평가 진입점 `main(EVAL_W1H)`을 호출했다. `FULL / THIS_RUN`은 이 시험의 파일과 실행 표지를 확인했다는 뜻이다. 실제 실험에서 같은 오류가 났는지는 [미확인]이다.

[직접 재현] 독립 검산은 `python3 -B -W default "$D/integer_check.py"`로 한다. 봉인 G1의 16개 τ² 곱을 A, 합성 H1의 곱을 B라 하면 A > B다. 통과 조건은 `10^16 B − 9^16 A > 0`이다. 원문을 십진 정수로 올려 비교한 차이는 두 번째 행에서 **음수**이고 로더 통과 후에는 **양수**다. 정확한 정수는 `integer_check.stdout`에 있다. 저장 형식부터 거부해야 하며, 그 검사를 빼더라도 원문은 수송 문턱을 넘지 못한다.

[원자료 대조] H336–340·362–364가 JSON 실수를 먼저 float로 바꾼다. H560–577은 `Fraction(str(float(val)))`을 써서 이미 소실된 자릿수를 볼 수 없다. G1967–1973은 전달받은 값의 문자열로 정확한 곱을 비교한다. [직접 재현] 별도 API 대조 1–3행에서도 5.1000 대 4.5900 동률에서 한 행에 `Decimal('4.5900000000000001')`을 넣으면 자릿수 위반 목록이 비고 수송 HOLD가 GO로 바뀐다. 이는 부분 NPZ 확인 시험이다.

[추론] 최소 수정은 관통·수렴 행의 τ²·φ·σ 세 칸을 JSON 원문 십진값으로 먼저 검사하는 것이다. 예를 들어 한 번은 `parse_float=Decimal`로 읽고 값의 소수 자릿수에서 말단 0을 제외해 각각 4·5·6자리를 넘으면 양쪽 TECH_ERROR로 보낸다. 직접 API도 float 변환 전에 같은 검사를 한다. 통과한 값만 기존 계산 경로에 넘긴다. 지수 표기와 말단 0은 유지하고 문턱·동결 G·생산자는 그대로 둔다. 위 두 비정규 입력의 거부와 정상 대조 보존을 시험에 넣는다.

## 새 P2 한 건 · H2F-P201 · 오류 출력 한계

[직접 재현] `boundary.py`의 `write_error` 48–51행. `RUN_TAU2_16`과 `EVAL_W1H`에서 출력 경로의 상위 항목을 가상 이름 CANARY의 일반 파일로 만들었다. 보통 경로의 잘못된 입력은 고정 코드·rc 2다. 쓰기 실패 시 기대는 원문 없는 오류 코드와 비영 종료다. 실제 두 명령은 rc 1, 빈 stdout, stderr에 traceback과 CANARY를 남겼다. 시험은 경로 원문을 저장하지 않고 표식 검출 여부만 기록한다.

[원자료 대조] H2449–2462는 오류 처리에서도 같은 목적지에 쓰며 H2563–2571은 쓰기 예외를 밖으로 보낸다. [추론] 최외곽에서 쓰기 실패를 고정 코드로 알리고 stderr도 시험한다. 이 경우 비교 숫자나 GO 노출은 관찰되지 않아 비차단이다. 새 P3는 없다.

## 기존 지적과 Q1–Q4

| 항목 | 처분과 근거 |
|---|---|
| HF-P101 | **부분**. [직접 재현] 직전 4.57620001 및 4.59022는 모두 양쪽 TECH_ERROR다. 위 새 정밀도 반례가 남았다. |
| HF-P102 | **닫힘**. [직접 재현] 148층의 0.026 대 0.025를 거부했다. 창 상·하단을 한 ULP씩 t16만·추가 기록만·둘 다 바꾼 6/6도 거부했다. 정합한 148.5층 직전·동률·직후는 148/148/149로 통과했다. |
| H-P201 · Q1 | **CLI 닫힘, API 한정 수용**. [직접 재현] 네 입력 각각 표지 누락·옛 ID·도구 SHA 불일치·거부 기록 공존 16/16, CLI ID 생략·개행, 실패 재시도 뒤 옛 성공 파일 모두 차단했다. 복원 후 GO다. API에서 옛 ID에 이번 ID를 지정하면 TECH, 생략하면 NOT_CHECKED로 계산한다. [추론] 생략은 진단 전용이다. 채택에는 CLI의 FULL·THIS_RUN과 성공 상태를 모두 확인한다. THIS_RUN만으로 성공을 판별할 수 없다. |
| HF-P201 · SELF-240 · Q2 | **구조화 출력 닫힘**. [직접 재현] 범위 17개·코드 654개, 미등록 머리는 `unlisted_reason`이다. TECH 공개 기록에서 두 시드 비교값과 기계·수송 사유가 사라졌다. 가상 입력은 상세에만 남았다. 정상 GO와 과학 HOLD의 콘솔은 동일했다. [추론] 정보 축소를 수용한다. stderr 예외는 위 P2다. |
| Q3 | **문서 수용**. [원자료 대조] A-6이 상세 파일도 A-1의 열람 제한에 넣고 구판 격리·새 폴더·단일 7줄 목록·공통 ID·선행 정상 종료를 명시한다. [추론] 첫 비교 수치 전에는 상세·결과·원문 로그를 열지 않는다. 이미 봤다면 A-1에 따라 기존 판정을 보존하고 사후 정정한다. |
| Q4 | **수용**. [직접 재현] 등록 §2-1의 초기 높이 h와 생산자 3525–3526의 식 `max(18c+12, ceil(h·c + c/2 + 5)+4)`을 대조했다. 두 시드와 높이 ±0.000005 µm에서 12c 232, 14c 269다. test_16b도 초기 상태 4건을 확인했다. |

## 명령과 증거

[직접 재현] 로컬 CPU, Python 3.12.3, NumPy 2.5.5. 시험 선행 `a76bb545`의 v0.2 도구·새 시험을 별도 사본에 놓아 실패 10·오류 3·건너뜀 2를 재현했다. 구현 `bd483b59`에서 시험 바이트 불변이다. 최종 기본 52 통과·2 건너뜀, 전체 **54/54**, 동결 G **20/20**, `CHECK_W1H_OK`이며 시험 경고는 없었다. 무거운 시험은 초기화 직전에 멈췄다.

```sh
D=docs/reviews/codex_w1h_fix2_recheck_evidence_20261216
git diff --stat ab735a239 5c14c273d -- scripts
git diff --name-status ab735a239 5c14c273d -- docs/data
git diff ab735a239 5c14c273d -- docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md
sha256sum scripts/suyoung_3d_wave1h.py scripts/test_suyoung_3d_wave1h.py scripts/suyoung_3d_wave1g.py scripts/suyoung_3d_am_benchmark.py scripts/suyoung_3d_stage4_dev.py scripts/additives.py
python3 -B -W default scripts/test_suyoung_3d_wave1h.py
W1H_HEAVY=1 python3 -B -W default scripts/test_suyoung_3d_wave1h.py
python3 -B -W default scripts/test_suyoung_3d_wave1g.py
python3 -B -W default scripts/suyoung_3d_wave1h.py --check-w1h
python3 -B -W default docs/reviews/codex_w1h_fix_recheck_evidence_20261215/verify.py
python3 -B -W default "$D/boundary.py"
python3 -B -W default "$D/integer_check.py"
```

[직접 재현] `D/posix/`에 시험과 점검 원출력, `red_summary.txt`에는 경로를 제외하도록 구판 stderr의 ERROR·FAIL·Ran·FAILED 행만 바이트 그대로 담았다. `legacy.stdout` 27행과 `boundary.stdout` 51행은 각각 두 번 연속 바이트가 같았다. 직전 증거에서 정수 구간 10,240건 불일치 0, 봉인 1F 128·1G 54행 통과, 두 시드 결속 124칸씩, 필수칸 변조 320건 거부를 확인했다.

[원자료 대조] `D/audit.json`과 `D/posix/pins.sha256` 참조. H 지문 `800eca66d93dac7647714bf0bf67044c26e901d236c222b6e11df73ebc926352`. 등록 8행 추가·삭제 0, 코드 변경은 H와 시험뿐이다. 자료 변경은 범위 밖 코팅 13개 경로뿐이다. 동결 G의 추정·기계·압력·수송·합성 호출식 7개의 구문 트리가 일치했다. [추론] 점검한 정상 대조에서 거짓 거부나 판정표·우선순위 변경은 찾지 못했다.

[요청자 보고] 14c 결과 미열람, 별도 두 환경 시험과 변이 시험 20/20. [미확인] 실제 상태 파일·열람 이력·현장 블록·해당 환경과 변이 시험. 다른 리뷰어의 판정과 요청서 제한 자료는 열지 않았다. 계산 서버 접속·잡 조작·신규 시뮬레이션·push는 없었다.
