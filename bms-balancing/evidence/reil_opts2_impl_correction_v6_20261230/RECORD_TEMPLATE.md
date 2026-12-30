# REIL COBYQA 옵션 구현 요청서 v6 — 정정 기록 (Codex 의 차단 셋 · 두 창의 조건 넷과 비차단 셋 · 우리 훑기와 검토) · 2026-12-30

> **초안으로 만들었다 — 이 파일은 스스로 효력을 주장하지 않는다.** 1저자가 이 기록을 본 뒤 구현을 승인하고, 그 승인을 적은 원장의 § 가 이 파일의 sha256 을 가리킬 때부터 효력이 생긴다. 이 파일은 구현의 승인도, 어떤 실행의 승인도 아니다.
> **정정 대상:** `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md` (544,382 B · sha256 `cf352a6a829d21d25ba75bd3534664cc64a3d1ccc72956341bb36f464236c6be`). 요청서와 그 근거 폴더 (`evidence/reil_opts2_impl_request_v6_20261228/`) 의 바이트는 하나도 고치지 않았다.
> **결정:** 원장 §237 (AK1 · AK2 — 1저자 "권고대로 정정 기록"). **근거:** 두 창 회신과 대조표 (원장 §236 · `reviews/review_reil_cobyqa_opts_impl_v6_20261228/`) · 우리 확인 (`evidence/reil_opts2_impl_v6_review_check_20261228/`) · 이 기록의 계산 (`evidence/reil_opts2_impl_correction_v6_20261230/` — 아래에서 '새 폴더').
> **읽는 순서:** 이 기록 → 요청서 v6. 어긋나면 이 기록이 앞선다 — **아래에 적은 자리만이다.** `:446` 처럼 적은 것은 요청서 v6 의 줄이고, '표 3' 처럼 적은 것은 원장 §236 의 대조표의 줄이다.

## 1. 한눈에

**바뀌는 것은 판정기의 새 항목 하나 (`start_match`) 의 규칙 열하나와, 그것을 보는 시험의 기록이다.** 작은 것이 둘 더 있다 — 시험 하나가 한 경우에서 `held` 까지 보고 (표 10), `-B` 를 넣는 자리를 정한다 (표 12). 초기 반경 0.1 · 사전 등록한 봉인 값 · 실행기가 새로 적는 칸 · 옵션 항목의 규칙 · 고치는 파일의 목록 · 단계와 한도 (§7-1{{limit_note}}) 는 요청서 그대로다.

| | 요청서 v6 | 이 기록 |
|---|---|---|
| 확인 | {{old_checks}} = 거부 {{old_refuse}} · 보류 {{old_hold}} | **{{checks}} = 거부 {{refuse}} · 보류 {{hold}}** (새 이름 여섯 — 보류 다섯은 R3 · R4 · R6 · R7 · R9, 거부 하나는 R9. 나머지 규칙은 있던 확인을 고친다) |
| 받아야 하거나 사람에게 넘겨야 하는 정상 기록 | 177 = 받음 83 · 보류 94 · 거부 0 | **{{normals}} = 받음 {{normals_ok}} · 보류 {{normals_held}} · 거부 0** |
| 받지 않아야 하는 기록 | 826 = 거부 723 · 보류 103 · 받음 0 | **{{cases}} = 거부 {{cases_refused}} · 보류 {{cases_held}} · 받음 0** |
| 시험의 이름 | 226 (전체 642) | 그대로 — 새 기록은 이미 있는 시험 안에 들어간다 |

**Codex 의 차단 셋을 닫는 법** (아직 모형에서만 보았다 — 구현은 없다). 나올 수 없는 좌표 (표 3) 는 R1 이, 남을 수 없는 점 (표 4) 은 R2 가 거부한다. 시험이 그 둘을 놓치던 것 (표 5) 은 등록 기록으로 막는다: R1 과 R2 를 보는 새 경우가 {{codex_cases}} 이고, 그 가운데 {{codex_ok_in_old}} 을 요청서 v6 의 규칙은 받는다. 반례의 좌표를 끝자리 하나 옆의, 나올 수 있는 수로 적은 기록은 이 규칙도 받는다 — 그 기록만으로는 거짓인지 가릴 수 없다 (§232 의 한계 그대로).

**두 창의 지적이 아니라 우리가 더한 것이 여섯이다 (R6 – R11).** §237 이 쓰기 전에 하라고 한 훑기와, 이 기록의 초안을 따로 읽은 검토에서 나왔다. 두 창은 아직 보지 않았다.

- **R9 와 R10 이 막는 것은 글자대로면 Codex 의 차단과 같은 종류 ㉠ 이다** (§232 — 우리 판단이다). 요청서 v6 의 규칙은 이런 기록을 받는다 — 두 규칙을 보는 새 경우 {{found_cases}} 가운데 {{found_ok_in_old}} 이 받음이었고, 나머지 {{found_held_in_old}} 는 다른 까닭의 보류였다. R9 는 `util` 이 오류를 낸 바로 그 점에 다른 행이 값을 적은 기록이고, R10 은 돌려받은 뒤에 멈춘 작업의 부분 기록이 그 점에 대해 적은 것 (최적화기가 적은 값 · 다시 계산한 값과 두 성분 · 다시 계산하다 난 오류) 이 같은 점을 말하거나 지나간 다른 행이나 제 칸끼리 어긋나는 기록이다. 어긋난 상대가 다음 단계로 넘기는 J_V · J_D 의 행이면, 그 행의 값이 ρ 의 분모일 수 있다.
- **R11 은 AK2 와 다르다.** AK2 는 표 15 를 "규칙을 더하지 않고 거기에 한 문장을 더한다" 로 받았는데, 그 표에 우리가 적은 문장의 뒤쪽이 틀렸다. "값이 무한인 행이면 평가가 모두 유한하지 않을 때만 남는다" 고 했지만, 평가 2,000 번 가운데 몇이 유한했던 행에서도 남는다 (훑은 것이 평가 열 번과 열한 번뿐이었다). AK2 가 받아들인 한계보다 실제가 넓었던 것이다. 넓은 한계를 적는 대신 정확한 식을 넣어 닫았다. AK2 의 글자대로 두려면 R11 을 빼고 §6 의 첫 줄에 적어 둔 글을 쓴다.
- R6 과 R7 은 답이 보류다. 영향이 작아서가 아니라 줄로 끝까지 보이지 못해서다. 요청서 v6 을 쓸 때의 원칙 (AI3 — 소스의 줄로 늘 성립함을 보인 확인만 더한다) 보다 느슨한 것이라, 이것도 1저자가 넣을지 정한다. R8 은 이미 받아들인 한계 (:847) 의 폭을 좁힌다.
- **R2 에도 표 4 의 처분을 넘는 부분이 있다.** 처분은 "두 좌표가 한 값에서만 나오면 뒤에 얻은 점도 똑같이 어긴 것으로 셈" 이다. 우리는 거기에 더해, 뒤의 점이 아홉의 한 점보다 **더** 어긴 것까지 같은 식으로 보고, 모른다고 보는 폭을 2e-12 에서 2^-48 로 좁혔다.

**1저자는 이 여섯과 R2 의 넓힌 부분을 뺄 수 있다. 권고는 모두 두는 것이다.** R9 나 R10 을 빼면 우리가 아는 ㉠ 이 남은 채 구현으로 간다. 빼면 그 규칙이 막던 기록은 요청서 v6 에서처럼 받고, 새 폴더의 모형과 표를 그 규칙 없이 다시 만들어 이 기록의 수와 해시와 글을 새로 적어야 한다 (규칙의 바꾸기는 `edits_v6.py` 에 하나씩 나뉘어 있다).

**더 알아 둘 것 둘.** 고친 규칙을 구현 앞에 두 창이 다시 보지 않는다 — 규율 8 의 이번 한 번 예외다 (AK1 · §237). 그리고 막지 못하는 것은 그대로 남는다: 값이 적힌 자리를 모두 서로 맞게 고친 기록은 이 규칙들도 받는다 (§232 · §233 에서 받아들인 한계). 더 적는 한계는 §6 에 있다.

## 2. 더하고 고치는 규칙

정본은 새 폴더의 `judge_model_v6.py` 다. 옛 모형에서 무엇을 바꿨는지는 `edits_v6.py` 에 있다 — 규칙을 바꾸는 글은 규칙마다 나뉘어 있고, 등록 기록을 더하는 글은 몇 규칙이 한 묶음이다. 옛 모형의 바이트에 그것을 차례로 넣으면 새 모형의 바이트가 된다 (검사기가 본다).

### 2-1. 두 창의 지적에서 나온 것

| 규칙 | 확인 | 답 | 무엇을 보는가 | 근거 줄 | 지적 |
|---|---|---|---|---|---|
| **R1** | 6 `row_type` '수와 점' · 7 `partial_type` '돌려받은 칸' (있던 확인 둘) | 거부 | 돌려준 좌표마다, 그것을 내는 축척한 좌표가 하나는 있어야 한다. 최적화기는 축마다 [−1, 1] 로 맞춘 좌표 z 에서 일하고, 돌려줄 때 `z × 반폭 + 가운데` 를 상자 안으로 넣는다 (반폭과 가운데도 배정도 실수로 구한다). 이 셈은 z 의 차례를 지키므로 이분 탐색으로 정확히 센다 (`ways_to`) | `cobyqa/problem.py:736–737` · `:1130–1148` · `:1292–1296` · `cobyqa/main.py:1446` · `:1471` | 표 3 · Codex 차단 |
| **R2** | 6 `row_result` '돌려준 점' · 7 `twin_rows` '처음 아홉 점' · 7 `partial_type` '돌려받은 칸' (있던 확인 셋) | 거부 | (가) 아홉 뒤에 평가해 돌려받은 점을 아홉의 점 하나하나와 견준다. d_P 가 그 점보다 크지 않고 d_N 이 작지 않으면 그 점보다 덜 어기지 않은 것이다. d_P 나 d_N 이 그 점과 똑같으면 한 가지를 더 본다 — 그 수가 덜 어긴 쪽의 이웃한 축척한 좌표에서도 나오면 모르는 것으로 둔다 (`closer` · `no_less`). (가) 로 정해지지 않으면 되돌린 좌표에서 잰 어긴 만큼을 (나) 의 폭으로 견준다. 이것을 두 자리에 쓴다 — 아홉이 모두 NaN 이던 목록에 뒤의 점이 들 수 있는가 · 아는 값과 견줄 때 어느 쪽이 덜 어겼는가. (나) 어느 쪽이 덜 어겼는지 모른다고 보는 폭을 2e-12 에서 2^-48 (3.6e-15 쯤) 로 좁힌다 — 반올림을 모두 더해도 두 점의 차이에서 2.0e-15 를 넘지 않는다 (`HAIR`). d_P 는 셋째 좌표, d_N 은 넷째 좌표다 | `cobyqa/problem.py:742–749` · `:809` · `:819–873` · `:1150–1190` · `:1192–1296` | 표 4 · Codex 차단 (NaN 뿐인 아홉은 표 4 의 [우리], 더 어긴 점까지 보는 것과 폭은 이 기록에서 넓힌 것 — §1) |
| **R3** | 7 `twin_rows` '넘친 비' (**새 이름**) | **보류** | 두 성분이 유한한데 ρ 가 유한하지 않으려면 나눈 값이 넘쳐야 한다. '처음 아홉 점' (거부) 은 이제 분모가 무엇이든 넘칠 수 있다고 놓고도 나올 수 없는 것만 막는다. 두 분모가 모두 1e-154 이상이면 넘칠 수 없다고 놓을 때에만 어긋나는 것은 이 보류에 걸린다 | `scripts/reil_c4_h.py:468–471` · `:474–480` | 표 6 · Codex 조건 |
| **R4** | 9 `post_items` '세지 않은 용량 표본' (**새 이름**) | **보류** | 사후 검사의 목록이 다시 지은 것과 다른데, 빠진 것이 `check_1_in_wave_sample` 하나뿐이고 멈춘 까닭이 "디스크 표본:" 으로 시작하지 않는 것. 용량 표본이 수인지 보다가 메모리가 모자라면 실행기가 그 표본을 세지 않고 이어 간다. agy 가 든 나머지 네 자리 (`_n3` · `_judgment` · `_unit_tick` 의 첫 시작과 하한) 는 거부 그대로다 — 이미 실수라서 `math.isfinite` 가 메모리를 쓰지 않는다 (우리 확인의 `memory_v6.py`) | `scripts/reil_c4a_run.py:172–179` · `:954–970` · `:1244–1246` (나머지 넷: `:201` · `:324` · `:800` · `:815` · `:338`) | 표 8 · agy 조건 `[agy · 대조 중]` |
| **R5** | 6 의 나머지 (있던 확인들) | 그 확인의 답 그대로 | 끝자리 좌표에서 재평가만 실패한 행 (보류) 도 나머지 확인을 끝까지 한다. 건너뛰는 것은 다시 계산한 값이 있어야 볼 수 있는 셋뿐이다 — '목적함수의 조각' · '두 번 적힌 수' 의 `fun` = `value` · '끝자리 좌표의 두 수'. 그 행은 두 라벨이 모두 '미확인' 이고 `label_error` 칸이 없으며, 증인은 `invalid:REEVAL_ERROR` 다. 형과 범위는 `fun` 으로 보고, J_V · J_D 의 행이면 '제곱근의 크기' 도 `fun` 으로 본다 | `scripts/reil_c4_h.py:780–803` | 표 9 · agy 조건 `[agy · 대조 중]` |

### 2-2. 우리 훑기와 검토에서 나온 것 (1저자가 뺄 수 있다)

| 규칙 | 확인 | 답 | 무엇을 보는가 | 근거 줄 | 왜 이 답인가 |
|---|---|---|---|---|---|
| **R6** | 6 `row_result` '값이 없던 행' (**새 이름**) | **보류** | 처음 아홉 평가를 마치고도 유한한 값을 하나도 얻지 못한 행 — 돌려받은 행이면 평가 전부가, 오류로 끝난 행이면 그 앞에서 마친 평가 전부가 유한하지 않은 것 | `cobyqa/problem.py:901–905` · `cobyqa/framework.py:1061–1062` · `cobyqa/main.py:785–799` · `:1447` · `scripts/reil_c5_pilot.py:187–194` · `scripts/reil_c4_h.py:868–872` | 최적화기는 유한하지 않은 값을 모두 같은 수 (2^100) 로 받는다. 그래서 그런 행의 길은 목적함수와 상관없이 하나여야 한다 — 시작점과 영역이 같은 두 행이 서로 다르게 끝났다고 적으면 틀린 기록일 것이다 (③ 이 서면). 첫 점이 간격을 지켰으면 (A0 의 시작점 128 가운데 32 · A1 의 64 · 제약이 없는 A2 는 모두) 반경이 줄기만 해서 평가 2,000 번에 닿기 훨씬 앞에서 분류하지 못한 끝으로 끝나고, 그러면 실행 전체가 멈춘다. 그러니 돌아온 완료 행이 이런 것이면 거의 나올 수 없다. **거부가 아니라 보류인 까닭은 셋이다.** ① 보간 식이 거의 풀리지 않는다는 표시 (`cobyqa/models.py:568–571`) 가 이어지지 않는다는 것 ② 첫 점이 간격을 어긴 행도 그렇게 끝난다는 것 ③ 같은 셈이 작업자가 달라도 비트까지 같다는 것을 줄로는 말할 수 없다 |
| **R7** | 6 `row_type` '제곱근의 크기' (**새 이름**) | **보류** | J_V · J_D · J_Vs 의 값과 ρ 의 두 성분은 어떤 배정도 실수의 제곱근이어야 한다 (0 과 유한하지 않은 수는 보지 않는다). 그런 수는 2.2e-162 와 1.4e154 사이에만 있고, 1.5e-154 아래에서는 띄엄띄엄 있다 | `scripts/reil_c4_h.py:468–471` · `:589–590` | J_V 와 J_D 는 배정도로 바꾸는 것이 제곱근을 구한 뒤라, `util` 이 더 넓은 형의 수를 돌려주면 다른 값도 나온다. `util` 은 열지 않았으므로 줄로 말할 수 없다 (R3 과 같은 까닭). J_Vs 는 먼저 배정도로 바꾸지만 Phase A 에서는 그 unit 이 돌지 않아 따로 가르지 않았다 |
| **R8** | 6 `row_result` '끝난 까닭' · '돌려준 점' · 7 `twin_rows` '처음 아홉 점' · 7 `partial_type` '돌려받은 칸' (있던 확인 넷의 폭) | 거부 | 간격 제약을 지켰다고 보는 끝을 바꾼다: 요청서는 최적화기의 폭 1e-12 의 두 배까지 지킨 것으로 보고, 분류하지 못한 끝에서는 절반부터 어긴 것으로 본다. 이제 1e-12 에 2^-48 만 더하고 뺀다 | `cobyqa/main.py:1447–1449` · `cobyqa/problem.py:736–749` · `:1192–1296` | 두 배와 절반은 넉넉히 잡은 것이고, 실제로 다를 수 있는 것은 반올림뿐이다 (R2 의 (나) 와 같은 계산) |
| **R9** | 7 `twin_rows` '오류가 난 점의 값' (**새 이름**) | 거부 | 처음 아홉 평가 가운데 하나에서 `util` 이 오류를 냈으면, 그 점의 값은 같은 자료 행의 J_V · J_D · ρ 의 어느 행도 적을 수 없다 — 재평가까지 된 완료 행이든, 돌려받은 뒤에 멈춘 작업의 부분 기록이든 (뒤의 것은 R10). 오류는 행의 `error` 에서 읽는다 (부분 기록이면 거기 적힌 `error` 이고, 작업을 멈춘 `stop_error` 가 아니다). 돌아온 부분 기록의 `nfev` 가 9 보다 작은 것도 그런 오류다. 아홉 점은 차례가 정해져 있으므로 몇째 평가였는지가 점을 말한다. 시작점이나 영역이 다른 행도 돌려준 점의 비트가 같으면 견준다 (`failed_at`) | `scripts/reil_c4_h.py:712–724` · `:468–471` · `cobyqa/models.py:655–677` | J_V · J_D · ρ 의 행은 모두 `jv_jd` 를 그 점과 자료 행만으로 부른다. 그래서 전제 나 (:852 — 같은 점을 같은 코드로 계산하면 앞에서 무엇을 계산했든 같은 비트가 나오고, 메모리가 모자란 것이 다른 이름의 오류나 값으로 바뀌지 않는다) 에서 곧바로 따라 나온다 |
| **R9** 의 둘째 평가 | 7 `twin_rows` '둘째 평가의 오류가 난 점의 값' (**새 이름**) | **보류** | 같은 관계를 둘째 평가에서 난 오류로 본 것. 견주는 점은 오류의 이름이 `LinAlgError` 면 첫 점과 옮기기 앞의 시작점 둘이고, 다른 이름이면 둘째 점이다. `nfev` 1 로 돌아온 부분 기록이면, 돌려받은 점이 첫 점일 때 둘째 점이고 아니면 첫 점이다 | `cobyqa/main.py:565–576` · `cobyqa/problem.py:1213–1215` | 첫 평가가 선형 계산 오류로 실패하면 최적화기가 그것을 받고, 옮기기 앞의 시작점을 새로 평가한다. 거기서 난 다른 이름의 오류도 '둘째 평가의 오류' 로 적힌다. 그러면 둘째 점은 평가하지 않은 것이라 거기에 값이 있어도 어긋나지 않는데, 기록으로는 가릴 수 없다 |
| **R10** | 7 `twin_rows` '같은 점의 값' · '처음 아홉 점' · '넘친 비' · '오류가 난 점의 값' · '둘째 평가의 오류가 난 점의 값' (있던 확인 둘과 R3 · R9 의 셋을 넓힌다) | 그 확인의 답 그대로 | **돌려받은 뒤에 멈춘 작업의 부분 기록이 그 점에 대해 말하는 것**도, 완료 행이 말하는 것과 똑같이 같은 자료 행의 다른 행과 견준다 (제가 적은 것끼리도 견준다). 말하는 것은 셋이다. ① 최적화기가 적은 값 (`fun`) — 끝자리가 갈리는 좌표에 놓인 점이면 보지 않는다. 최적화기가 값을 얻은 것은 끝자리가 다른 이웃한 점일 수 있다 (평가가 아홉을 넘지 않았으면 본다 — 처음 아홉은 평가한 비트 그대로 돌아온다). ② 재평가의 칸까지 적은 뒤에 멈췄으면 다시 계산한 값 (`value`) 과 ρ 의 두 성분 (`components`) — 늘 바로 그 점의 것이다. ③ 다시 계산하다 `util` 이 오류를 냈으면 (`reeval_error`), 그 점의 값은 같은 자료 행의 J_V · J_D · ρ 의 어느 행도 적을 수 없고, 처음 아홉에서 그 점을 오류 없이 지나간 행도 있을 수 없다 (제 행도 그렇다. 마친 평가가 하나뿐인 행은 뺀다 — 그 하나는 옮기기 앞의 시작점의 것일 수 있다). 이것은 완료 행의 재평가 오류에도 쓴다. 값이 맞는다는 것은 이렇다. J_V · J_D · J_Vs 면 비트까지 같다. ρ 면 그 비가 두 성분을 저마다의 분모로 나눈 것 가운데 큰 쪽이고, 한 성분만 알면 그 몫보다 작지 않으며, 성분 하나라도 유한하지 않으면 NaN 이다 (`rated_ok`). 그 점이 다른 행의 처음 아홉 가운데 하나면, 거기서 두 성분이 유한했다는 것과 비가 허락하는 것보다 크지 않다는 것까지 쓴다 (`at_most`) | `scripts/reil_c4_h.py:712–724` · `:737–748` · `:773–804` · `:854–855` · `:875–877` · `:474–480` | 그 값은 모두 바로 그 점에서 `util` 이 낸 것이고, 오류도 바로 그 점의 것이다 (전제 나). 완료 행에서는 재평가가 그것을 다시 말해서 v6 도 견주는데, 부분 기록의 것은 견주지 않았다 |
| **R10** 의 처음 아홉 | 7 `twin_rows` '처음 아홉 점' (있던 확인) | 거부 | 부분 기록이 **자기** 처음 아홉에 대해 말하는 것도 끝까지 본다. 아홉을 마치기 앞에 돌아온 부분 기록도 마친 점까지는 넣는다 — 돌려받은 것이 그 점들 가운데 가장 나은 것이어야 한다. 그렇게 반복을 시작하기 앞에 돌아온 것 (`nit` 0) 은 **벌점 0** 으로 고른 것이라, 간격을 어긴 점끼리는 더 어겼어도 값이 작은 쪽이 이긴다 (값이 같으면 덜 어긴 쪽이다). 여덟 칸을 적다가 끊겨 `nit` 이 없는 부분 기록이면, 평가가 아홉보다 적을 때만 그렇게 본다. 하나만 마치고 돌아온 것 (`nfev` 1) 은 넣지 않는다: 견줄 다른 점이 없고, 첫 평가가 실패했으면 그 하나는 옮기기 앞의 시작점의 것이다. 작업을 멈춘 오류가 최적화 중에 `util` 안에서 난 것이면 마지막 평가는 마치지 못한 것으로 센다 (`finished`) | `cobyqa/main.py:525–576` · `cobyqa/problem.py:1192–1296` · `scripts/reil_c4_h.py:823–831` · `:655–676` | 요청서 (:472) 가 앞의 것을 뺀 까닭은 시작점이 같은 행끼리의 말이다 — 뒤의 행은 돌지 않았고, 앞의 행이 있으면 '처음 아홉 평가' 가 거부한다. 시작점이 다른 행도 그 점의 값을 말할 수 있다. 뒤의 것에서, 유한하지 않은 값은 평가를 마친 뒤에 센다 |
| **R11** | 6 `row_result` '돌려준 점' · 7 `twin_rows` '처음 아홉 점' · '넘친 비' · 7 `partial_type` '돌려받은 칸' (있던 확인 셋과 R3 의 것) | 그 확인의 답 그대로 | 목록에 처음 드는 값까지 본 정확한 식이다. **NaN 뿐이던 목록에 처음 드는 값의 점은 그 앞의 모든 점보다 덜 어긴 점이다. 그 값이 돌려받은 값보다 나쁘지 않으면, 돌려받은 점은 그 점보다도 — 따라서 그 앞의 모든 점보다도 — 덜 어겨야 한다.** 앞의 점 가운데 하나에라도 그렇지 않다고 말할 수 있으면 그 길은 없다. 요청서의 식은 이 비교를 하나씩 따로 해서, 함께 놓으면 참일 수 없는 행도 받았다 (표 15) | `cobyqa/problem.py:819–873` | 목록에 드는 차례에서 그대로 따라 나온다. **행 하나의 갈래에서는** 이 식이 나올 수 있는 것을 거부하지도, 나올 수 없는 것을 받지도 않는다 — 점과 값의 갈래를 모두 놓아 견준 계산이다 (§8 의 `filter_v6.py`). 값을 아는 점이 여럿일 때 그것들을 한 벌점으로 함께 설명할 수 있는지는 전처럼 보지 않는다 (:472) |

R1 · R2 · R8 · R11 은 부분 기록이 돌려받은 점에도 같은 함수로 쓰인다 (7 `partial_type` '돌려받은 칸'). 다만 그 작업을 멈춘 오류가 메모리 부족이면, 그 확인의 답은 요청서에서처럼 거부가 아니라 보류 '메모리 오류로 끊긴 칸' 이다. 그런 부분 기록도 7 `twin_rows` '처음 아홉 점' 에는 들어가므로, 거기서까지 어긋나면 멈춘 오류가 무엇이든 거부다.

## 3. 요청서에서 고쳐 읽는 글

'지금 글' 은 그 줄에 글자 그대로 있는 토막이다. 수만 바뀌는 줄은 §4 에 있다.

| 자리 | 지금 글 | 이것으로 읽는다 | 규칙 |
|---|---|---|---|
| :25 · :84 · :1730 · :1734 | "**같은 아홉 점을 평가한 행들이 함께 나올 수 없음** (7 `twin_rows`)" · "같은 아홉을 평가한 행끼리도 함께 나올 수 있어야 한다 (거부)" · "같은 아홉을 평가한 행끼리도 함께 나올 수 있을 것" · "같은 아홉을 평가한 행들이 함께 나올 수 없다 (7 `twin_rows`)" | 거부다. 다만 분모가 보통의 크기인데 나눈 값이 넘쳤다고 놓으면 풀리는 어긋남은 거부가 아니라 보류다 (7 '넘친 비') | R3 |
| :39 · :79 · :1748 · :1778 | "그럴 수 있는 자리를 아홉 찾았다" · "(자리 아홉)" · "우리가 찾은 것은 아홉이다" · "아홉 자리 밖에서" | **열이다.** 열째는 용량 표본이 수인지 보는 자리다 (`reil_c4a_run.py:964` — `_check1_disk` 가 `_finite` (`:172–179`) 를 부른다). 정수를 실수로 바꾸는 데 메모리가 든다 | R4 |
| :1748 | "(7 `entry_task` · 7 `twin_rows` · 8 `handoff_list` · 9 `rule_record` · 9 `resources_copy` · 9 `stop_text`)" · "예외를 삼키는 자리가 여섯 더 있지만" | 앞의 목록에 9 `post_items` 를 더한다. 뒤의 여섯은 **다섯**이다 — `_check1_disk` 가 거기서 나와 위의 열째가 된다 | R4 |
| :39 · :79 | "나머지 둘 (7 `twin_rows` 의 '불리지 않음' · 9 `resources_copy` 의 '표본의 요약') 은 확인의 답을 보류로 바꿨다" · "'불리지 않음' 과 '표본의 요약' 은 답이 보류다" | **셋이다** — 9 `post_items` 의 '세지 않은 용량 표본' 을 더한다 | R4 |
| :43 · :220 · :1760 | "나머지 21 은 빼도 답이 달라질 수 없는 것이다" · "앞의 partial_eval_bound 가 그런 평가 수를 먼저 막는다" | **나머지는 {{group_left}} 이다.** 7 `partial_eval_count` 의 여섯 무리는 겹치지 않는다 — 까닭은 아래의 :1760 과 같다 | 표 7 |
| :194 · :454 · :1764 | "그 153,544 가 식이 받는 결과와 하나도 다르지 않다" · "그래서 나올 수 없는 결과만 거부하고 받는 결과는 모두 나올 수 있어야 한다" · "나올 수 있는 결과와 받는 결과가 똑같음을 보이는 계산과" | **그때 놓아 본 꼴에서만 그랬다.** 뒤에 평가한 점이 아홉의 한 점과 d_P · d_N 이 같거나 아주 조금 다른 꼴은 놓아 보지 않았고, 거기에는 나올 수 없는데 받는 결과가 있었다 (표 4 · 표 15). 새 `filter_v6.py` 는 그 꼴까지 놓는다. 고친 식에서는 나올 수 있는데 거부하는 것도, 나올 수 없는데 받는 것도 0 이다 | R2 · R11 |
| :393 | "간격 제약에서 보는 1e-12 의 두 배와 절반도 적어 두지만" | 1e-12 에 2^-48 을 더한 것과 뺀 것이다. 그 뒤에 이어지는 까닭 (돌려준 점에서 다시 잰 것과의 차이는 반올림뿐이다) 은 그대로 맞다 | R8 |
| :394 | "성분을 나눈 값이 넘칠 수 있는 분모의 끝 1e-154" | 그 끝은 두 성분이 배정도 실수의 제곱근일 때에만 선다. 그래서 이 끝에만 기대는 어긋남은 거부가 아니라 보류다. 여기에 적어 두는 상수에 2^-48 (`HAIR`) 을 더한다 — 우리가 고른 폭이 아니라 반올림의 끝이다 | R3 · R2 |
| :443 · :470 | "`row_result` — 여섯을 본다" · "여기서는 다섯을 본다" | `row_result` 는 **일곱**이다 — '값이 없던 행' (보류) 을 더한다. `twin_rows` 는 **여덟**이다 — '넘친 비' (보류) · '오류가 난 점의 값' · '둘째 평가의 오류가 난 점의 값' (보류) 을 더한다 | R3 · R6 · R9 |
| :444 | "`label_error` 하나만 더 있을 수 있고 (돌려받은 행에서만)" | 재평가가 실패한 행에는 그 칸도 없고 두 라벨이 '미확인' 이다 — 라벨 함수를 부르지 않는다 | R5 |
| :446 | "돌려준 점이 간격 제약 (A0 와 A1 에서 셋째 좌표가 넷째보다 1e-4 이상 크다) 을 2e-12 넘게 어기지 않는다" · "그것은 축척한 좌표에서 재고 우리는 돌려준 점에서 다시 재므로 두 배까지 봐준다" | 1e-12 + 2^-48 을 넘게 어기지 않는다. 축척한 좌표와 돌려준 점의 차이는 반올림뿐이다 | R8 |
| :447 | "어긴 만큼이 2e-12 안에서만 다른 두 점은 어느 쪽이 덜 어겼는지 모르는 것으로 보고 둘 다 놓아 본다" · "어긴 만큼이 똑같다고 보는 것은 지킨 점끼리와, 간격을 정하는 셋째와 넷째 좌표가 비트까지 같은 두 점뿐이다" | **두 문장은 아홉 안의 두 점끼리에서만 맞고, 폭은 2^-48 이다.** 뒤에서 평가해 돌려받은 점은 R2 의 (가) 로 먼저 본다 — 두 좌표가 비트까지 같아도 모를 수 있고, 달라도 덜 어기지 않았다고 말할 수 있다 | R2 |
| :447 | "돌려준 점은 2e-12 까지 어긴 것을 지킨 것으로 보고" | 1e-12 + 2^-48 까지 | R8 |
| :448 | "그래서 그동안 들어온 점은 앞의 어느 점보다도 덜 어긴 것이고, 들어오지 못한 점은 그렇지 않은 것이다." | 그대로 맞고, 하나를 더 따른다. NaN 뿐이던 목록에 처음 드는 **값**의 점도 그렇게 들어온 점이라, 그 앞의 모든 점보다 덜 어겼다. 그 값이 돌려받은 값보다 나쁘지 않으면 돌려받은 점은 그 점보다도 덜 어겨야 하고, 그러면 그 앞의 모든 점보다도 덜 어겨야 한다 | R11 |
| :451 | "그 점이 아홉의 어느 점보다도 덜 어겼거나" | 아홉 모두보다 덜 어길 수 있어야 한다. 아홉 가운데 하나에라도 R2 의 (가) 로 '그보다 덜 어기지 않았다' 가 나오면 그럴 수 없다 (뒤에 이어지는 '다른 점이 길을 열었다' 는 그대로다) | R2 |
| :455 | "뒤의 행은 6 의 나머지 (끝난 까닭 · 칸의 이름 · `row_type` · `row_witness`) 를 보지 않는다" | 뒤의 행도 끝까지 본다 (R5 에 적은 셋만 빼고) | R5 |
| :458 | "돌려준 점은 **상자 안의** 실수 넷이고" | 거기에 더해, 좌표마다 그것을 내는 축척한 좌표가 있다 (R1). 값과 성분에는 R7 이 붙는다 | R1 · R7 |
| :462 | "증인의 분류는 거기서 따라온다 (오류로 끝남 · 유한하지 않은 값 · 허용 밖 · `valid`)" | 하나를 더한다 — 재평가가 실패한 행은 `invalid:REEVAL_ERROR` 다 | R5 |
| :467 | "여기 적은 칸 말고 다른 칸이 부분 기록에 더 있는지는 보지 않는다 (셈에도 인계에도 들어가지 않는다)." | **셋은 본다** — `value` · `components` · `reeval_error` 가 있으면, 그것이 그 점의 값에 대해 말하는 것을 7 `twin_rows` 가 같은 점의 다른 행과 견준다 (제가 적은 것끼리도 견준다). 그 셋이 멈춘 단계와 맞는지, 그리고 나머지 재평가 칸이 무엇인지는 전처럼 보지 않는다 (§6 의 '새로 적는 것 4') | R10 |
| :468 | "다른 것은 둘이다" | **셋이다.** 셋째 — 6 의 '값이 없던 행' 과 '제곱근의 크기' 는 부분 기록에 쓰지 않는다 (§6 의 '새로 적는 것 4') | R6 · R7 |
| :468 | "`fun` 이 유한하지 않거나 돌려준 점이 간격 제약을 5e-13 이상 어겼다 (최적화기의 폭 1e-12 의 절반 — 6 의 '수렴' 이 두 배까지 받는 것과 같은 까닭이다)" | `fun` 이 유한하지 않거나 1e-12 − 2^-48 이상 어겼다 | R8 |
| :472 | "둘 다 유한하면 유한하다. 다만 분모 둘 가운데 하나가 1e-154 보다 작으면 나눈 값이 넘칠 수 있다" · "(성분은 제곱근이라 1.4e154 를 넘지 않는다" | 둘 다 유한해도 넘칠 수 있다고 놓고 거부할지 본다. 두 분모가 모두 1e-154 이상이면 넘칠 수 없다고 놓을 때에만 어긋나면 보류다. 성분이 1.4e154 를 넘지 않는다는 것은 배정도 실수의 제곱근일 때의 말이다 — 배정도로 바꾸는 것은 제곱근을 구한 뒤다 | R3 |
| :472 | "그 점의 값을 같은 자료 행의 다른 칸이 말하고 있으면 (돌려준 점이 바로 그 점인 행의 `value` 와 ρ 의 성분) 그 값으로 놓는다." | 돌려받은 뒤에 멈춘 작업의 부분 기록이 적은 값과 두 성분도 그런 칸이다 (끝자리가 갈리는 좌표에 놓인 점의 `fun` 만 빼고 — 평가가 아홉을 넘지 않았으면 그것도 넣는다). ρ 의 비만 알면 그 비로 놓는다 — 비가 유한하면 두 성분도 유한하고, 다른 칸이 말하지 않은 성분은 비에 그 분모를 곱한 것보다 크지 않다 (나눗셈과 곱셈의 반올림만큼 넉넉히 본다 — 그냥 곱하면 참인 성분보다 끝자리 하나가 작을 수 있다) | R10 |
| :472 | "어디서 끊겼는지를 적지 못한 부분 기록이면 마지막 하나는 마쳤을 수도 아닐 수도 있다." · "결과를 돌려받았지만 아홉을 마치지 못한 부분 기록 (7 의 ①) 만은 넣지 않는다." | 앞의 것에 하나를 더한다 — 작업을 멈춘 오류가 최적화 중에 `util` 안에서 난 것이면 마지막 하나는 마치지 못했다. 뒤의 것은 **하나만 마치고 돌아온 것만 넣지 않는다**로 읽는다. 둘 이상 마쳤으면 마친 점까지 넣는다. 뒤에 이어지는 까닭은 시작점이 같은 행끼리의 말이고, 시작점이 다른 행도 그 점의 값을 말할 수 있다 | R10 |
| :472 | "값도 어긴 만큼도 돌려준 점보다 나쁘지 않은 점이 (둘 다 같으면 먼저 평가한 점이) 그 아홉 안에 있으면 그 행은 나올 수 없다." | 그대로 맞고, 하나를 더한다. 반복을 시작하기 앞에 돌아온 부분 기록 (`nit` 0 — 그 칸을 적기 앞에 끊겼으면 `nfev` 가 9 보다 작은 것) 은 벌점 0 으로 고른 것이다. 그래서 간격을 어긴 점을 돌려받았으면, 마친 점 가운데 값이 더 작은 점이 있기만 해도 (더 어겼어도) 나올 수 없다 | R10 |
| :474 | "자료 행이 같고 돌려준 점이 비트까지 같으면 다시 계산한 J_V · J_D (ρ 의 성분까지) · J_Vs 와 외삽 라벨도 같다." | 거기에 더해, 돌려받은 뒤에 멈춘 작업의 부분 기록이 적은 값과 다시 계산한 값 · 두 성분도 그 점의 값이다. J_V · J_D · J_Vs 면 같고, ρ 면 두 성분을 저마다의 분모로 나눈 것 가운데 큰 쪽이다 (성분이 하나라도 유한하지 않으면 NaN). 최적화기가 적은 값은 끝자리가 갈리는 좌표에 놓인 점이면 견주지 않는다 (평가가 아홉을 넘지 않았으면 견준다) | R10 |
| :474 | "같은 목적함수의 행이면 재평가의 오류도 같다 (한 행만 실패할 수 없다)." | 그대로 맞고, 하나를 더한다. 다시 계산하다 `util` 이 오류를 낸 점이면, 목적함수가 다른 행도 (J_V · J_D · ρ) 거기서 값을 얻었을 수 없다 — 완료 행이든 부분 기록이든 (7 '오류가 난 점의 값'). 처음 아홉에서 그 점을 오류 없이 지나간 행도 있을 수 없다 | R10 |
| :498 | "용량 재측정이 예외로 끝난 글 하나만 적힌 대로 받는다" | 거부가 아닌 것이 하나 더 있다 — 빠진 것이 `check_1_in_wave_sample` 하나뿐이고 멈춘 까닭이 디스크 표본이 아니면 보류다 | R4 |
| §4-7 의 6 · 7 · 9 | (없음) | 확인의 이름 여섯을 더한다: 6 `row_result` '값이 없던 행' · 6 `row_type` '제곱근의 크기' · 7 `twin_rows` '넘친 비' · '오류가 난 점의 값' · '둘째 평가의 오류가 난 점의 값' · 9 `post_items` '세지 않은 용량 표본'. 차례는 새 모형의 것이다 | R3 · R4 · R6 · R7 · R9 |
| :557 · :1291 | "사실 넷은 바탕 기록이 그대로 두어도 보류다" · "바탕 기록이 그대로 두어도 보류인 사실 넷" | **다섯이다** — '완료 행의 값이 유한한가' 를 더한다. 두 기록 가운데 유한하지 않은 쪽이 평가 2,000 번이 모두 유한하지 않은 행이라 6 '값이 없던 행' 에 걸린다. 다른 넷과 같이, 거기서는 그 보류만 걸린 기록을 '받은 것' 으로 센다 | R6 |
| :165 · :1567 | "처음 아홉 점에서 드물지만 나올 수 있는 결과를 돌려받은 행 열여섯" | **열다섯**이다 — 하나는 나올 수 없는 행이라 뺐다 (§5-3) | — |
| :1567 | "가장 작은 값이 1e-160 이라" | 바로 옆의, 배정도 실수의 제곱근인 수 (9.99994433575849e-161) 다 (§5-3) | R7 |
| :720 | "일부만 함께 바꾸어 받은 것은 2 — 완료 행의 `n_nonfinite` 와 `nit` 이고, 그대로 둔 것은 멈춘 작업의 부분 기록의 수다." | **다섯이다** — 완료 행이 최적화 중에 만난 오류의 이름 · 글 · 추적 줄이 는다. 그대로 둔 것은 멈춘 작업이 다른 점을 다시 계산하다 만난 오류이고, 글이 같을 뿐이다 (새 정상 기록 `stopped_after_the_value_was_recalculated` 에서 나왔다) | — |
| :721 | "남은 것은 아래의 갈래에 하나씩 든다." | 갈래가 하나 는다 — '멈춘 작업이 돌려받은 점에 대해 적은 것'. 실행기가 그 점에서 셈해 적은 칸 (증인 · 외삽 라벨 · 오류의 단계) 이고, 부분 기록에서는 세 사본이 같은지만 본다 (§6 의 '새로 적는 것 4'). 다시 계산하다 만난 오류의 이름 · 글 · 추적 줄은 '행에 적힌 관측' 에 든다 | — |
| :827 | "라벨이 '미확인' 인 행에 빈 `label_error` 를 더한 것도 받는다" | 재평가가 실패한 행에 더한 것은 이제 거부다 (6 '칸의 이름'). 다른 '미확인' 행에서는 그대로 받는다 | R5 |
| :831 | "점은 상자 안인지, 잔차 · 등급 · 닿은 경계 · 증인과 맞는지를, 수는 형과 범위 (평가 9 ≤ `nfev` ≤ 9 + 2 × `nit`) 를 본다 (6)" | 거기에 더해, 점은 축척한 좌표에서 나오는 수인지를 (R1), 값과 성분은 제곱근일 수 있는 크기인지를 (R7) 본다 | R1 · R7 |
| :832 | "끝나지 않은 작업의 값이라 다음 단계는 읽지 않는다" | 그 말은 맞지만 까닭으로는 모자랐다. 부분 기록의 값은 다음 단계가 읽지 않아도, 어긋난 상대는 다음 단계가 읽는 행일 수 있다. 이제 부분 기록이 그 점의 값이라고 적은 것 (`fun` · `value` · `components`) 과 다시 계산하다 난 오류는 같은 점의 다른 행과 견준다 (제가 적은 것끼리도 견준다). 같은 점을 말하는 행이 없으면 전처럼 모른다. 받는 칸으로는 재평가와 라벨의 칸 열여섯이 는다 — 열넷은 세 사본이 같은지만 보고, 두 성분은 같은 점을 말하는 행이 있을 때만 견준다 (하나가 빠진 것은 모른다) | R10 |
| :853 | "둘은 예외다" | **넷이 예외다** — 6 '제곱근의 크기' 와 7 '넘친 비' 를 더한다. `util` 이 돌려주는 수의 형을 모르므로, 유효한 실행이 걸린다고도 걸리지 않는다고도 말하지 못한다 | R3 · R7 |
| {{changed_lines}} · §4-12 의 표 | 표 전체 | 새 폴더의 `CHECKS_v6.json` 으로 읽는다. 있던 행 가운데 바뀐 것은 이 {{changed_rows}} 이고 (까닭과 근거 줄 — 답은 그대로다), 나머지는 새 이름의 행이다 | 모두 |
| :1287 | "보류는 `held` 전부를 자리까지 본다" | **거부 경우 하나에서도 `held` 전부를 본다** — `processor_time_held_beside_a_wrong_edge` 는 거부 (6 `row_witness`) 이고, `held` 에 6 `row_type` '프로세서 시간' 하나가 남아 있어야 한다. 다른 거부 경우에서는 지금처럼 답 · 번호 · 이름 · 자리만 본다 | 표 10 |
| :1325 | "행 3 – 10 의 ρ 의 `run_id` 69 인 행" · "`a1` 넷 — 상자와 시작점이 같아 처음 아홉 평가를 함께 하는 `J_V\|A1\|5` 와 `J_V\|A2\|5` 의 짝을 본다" | 새로 더하는 것 가운데 몇은 자리가 다르다. `later_value_never_seen` 은 자료 행 9 의 run 70 (J_D 와 ρ) 이고 (`a2_value_never_seen` 과 함께 기록을 처음부터 다시 지은 것이다), `a1` 의 다섯째 (`a1_worse_than_its_own_start_in_the_other_region`) 는 `J_V\|A1\|0` 과 `J_V\|A2\|0` 의 run 59 다. R9 의 셋도 기록을 처음부터 다시 지은 것이다 — 한 시작점의 행들이 모두 함께 오류로 끝나야 하기 때문이다 | R2 · R6 · R9 |
| :1604 | "격리한 자식을 띄우는 열 줄에 `-B` 를 더함 (AE3)" | `-B` 는 **`-I` 의 바로 뒤에** 같은 따옴표로 넣는다 (그 시험 파일의 44 째 줄만 작은따옴표다). 앞에 넣으면 미리 정한 바이트 (`60b3e4aa…`) 가 되지 않는다 | 표 12 |
| :1730 | "돌려준 점이 상자 안이고 그 0 이 음의 0 이 아닐 것" · "같은 점의 값이 같고 한 행만 재평가가 실패하지 않을 것" | 거기에 셋을 더한다: 돌려준 좌표마다 그것을 내는 축척한 좌표가 있을 것 (R1) · 처음 아홉 평가 (둘째만 빼고) 에서 `util` 이 오류를 낸 점의 값을 같은 자료 행의 다른 행이 적지 않았을 것 (R9) · 돌려받은 뒤에 멈춘 작업의 부분 기록이 그 점의 값에 대해 적은 것이 저희끼리도 같은 점의 다른 행과도 맞고, 다시 계산하다 오류가 난 점의 값을 어느 행도 적지 않았고 처음 아홉에서 그 점을 지나가지도 않았을 것 (R10) | R1 · R9 · R10 |
| :1736 | "유효한 실행도 걸릴 수 있는 것" | 넷을 더한다: 유한한 값을 한 번도 얻지 못한 행 (6 '값이 없던 행') · 둘째 평가에서 오류가 난 자리의 값 (7 '둘째 평가의 오류가 난 점의 값') · 제곱근일 수 없는 크기의 값 (6 '제곱근의 크기') · 분모가 보통의 크기인데 넘친 비 (7 '넘친 비'). 뒤의 둘은 유효한 실행이 걸리는지 말하지 못해서 보류다 (위의 :853). R4 의 것은 ⑫ 에 든다 (위의 :1748) | R3 · R6 · R7 · R9 |
| :1760 | "나머지 11 은 다른 확인이 같은 것을 본다" | **나머지는 {{alone}} 이다.** 7 `partial_eval_count` 는 겹치지 않는다 — 감시가 본 평가 수가 2,000 이고 부분 기록의 수가 2,001 이면 이 확인만 거부한다. 2,000 (받음) 과 2,001 (거부) 의 짝을 등록했다 (`stopped_in_the_last_evaluation` · `partial_of_one_evaluation_too_many`). 전체 크기에는 2,001 의 거부만 둔다 (`a2` · `later` 하나씩) — 거기서 보는 것은 표 밖의 unit 에서도 확인이 도는가이고, 받는 쪽은 줄인 표에서 본다 | 표 7 |

`judge_model_v6.out.txt` 의 '모두 같다' 는 문장도 고쳤다 (표 11 — 이은 표에서 `last_row_of_a_slow_unit_made_up` 하나는 걸린 확인이 하나 더 있다. :1288 의 글은 처음부터 맞다).

## 4. 바뀌는 수

왼쪽 수가 요청서의 어디에 나오든 오른쪽 수로 읽는다. '나오는 줄' 은 검사기가 요청서를 훑어 찾은 것 전부다. 이 표와 아래의 글과 §3 에 없는 수는 그대로다.

{{table_counts}}

- **새 정상 {{new_normals}} 와 새 경우 {{new_cases}} 의 이름은 §6-1 의 목록 (:1360 – :1583) 에 더한다.** 이름과 기대 답은 §5 에 있다. 시험의 함수 57 · 이름 226 (전체 642) · 옵티마이저를 부르는 횟수의 상한 371 은 그대로다 — 새 기록은 모두 이미 있는 시험 안에서 돈다.
- **그 목록에서 자리를 옮기는 이름은 열이다** — §5-3 의 첫 표에 있는 것. 일곱은 7 `twin_rows` 의 거부 (:1481) 에서 보류의 새 줄 '넘친 비' 로, 둘은 같은 줄에서 6 `row_result` 의 거부로, 정상 하나는 받음 (:1567) 에서 보류 (:1568) 로 옮긴다.
- **고정하는 바이트 (:112) 는 새 폴더의 같은 이름 파일로 바꾼다** — 크기와 sha256 은 §8 에 있다. `loop_v6.py` 는 옛 것과 바이트까지 같다. `copies_v6.py` 는 바꾸기가 둘이다 — 새 정상 기록이 가져온 묶음의 까닭이다 (§3 의 :720 · :721). `facts_v6.py` 도 바꾸기가 둘이다 — 사실 하나의 바탕 기록과, 그 기록이 늘 걸리는 보류를 적는 줄이다 (§3 의 :557). 요청서가 옛 폴더의 파일을 가리키는 다른 자리도 새 폴더의 같은 이름 파일로 읽는다. `check_request.py` · `numbers_v6.py` · `against_v5.py` · `TEMPLATES_v6.json` 은 요청서 v6 자신을 보는 것이라 옮기지 않았다.
- **근거의 셈을 적은 나머지 자리** ({{other_lines}}) 는 새 폴더의 출력에서 다시 읽는다. 판정기나 시험이 지킬 것이 아니라 근거로 잰 결과를 적은 글이다. 위의 표에 있는 줄에 함께 적힌 다른 셈도 그렇다. 요청서를 채우던 도구로 새 출력을 읽어, 다시 채우면 달라지는 줄을 모두 찾은 것이다 (검사기가 본다).
- :190 과 :201 (정상 177 과 경우 826 을 v5 의 규칙에 넣은 것) 은 그대로 둔다. 요청서를 쓸 때의 기록으로 잰 것이다.
- **보류인 확인 {{hold}} 가운데 정상 기록이 덮는 것은 {{hold_covered}} 이다** (:165 · :1568). 남는 것은 {{hold_uncovered}} 다. 넷 다 받지 않아야 하는 경우로는 등록되어 있다. '제곱근의 크기' 와 '넘친 비' 에 정상 기록을 두지 않은 것은, `util` 이 돌려주는 수의 형을 몰라 유효한 실행이 거기 걸린다고 말할 수 없어서다 (걸리지 않는다고도 말하지 못한다).
- **시간 (:1333 – :1340):** 여섯 묶음을 다시 쟀다. 합은 {{cost_sum}} s 다 (요청서 6,639 s). :1340 의 셈을 그대로 하면 {{cost_all}} s 이고, M8 의 상한 14,400 s 는 {{cost_word}}.

## 5. 새 기록과 기대 답

'v6 의 규칙' 은 같은 기록을 요청서 v6 의 판정 모형에 그대로 넣은 답이다 (`against_v6.py`). 받음이라고 적힌 것이 요청서 v6 이 놓치던 것이다. 답 뒤의 이름은 걸린 확인이다 — 거부는 먼저 걸린 것, 보류는 걸린 것 전부.

### 5-1. 정상 기록 {{new_normals_word}} (`accepts`)

| 이름 | 무엇인가 | 답 | v6 의 규칙 | 규칙 |
|---|---|---|---|---|
| `returned_beside_a_number_that_nothing_gives` | 가장 작은 값의 행이 d_N = 0.12500000000000006 을 돌려받았다. 바로 아래의 실수 (0.12500000000000003) 는 어느 축척한 좌표에서도 나오지 않지만 이 수는 나온다 | {{now:returned_beside_a_number_that_nothing_gives}} | {{was:returned_beside_a_number_that_nothing_gives}} | R1 |
| `start_returned_by_two_objectives` | 간격을 어긴 시작점을 J_V 의 행과 ρ 의 행이 모두 그대로 돌려받았고, 값도 서로 맞는다 | {{now:start_returned_by_two_objectives}} | {{was:start_returned_by_two_objectives}} | R2 |
| `evaluated_again_a_little_closer` | 처음 아홉이 모두 간격을 어긴 시작점 넷. 셋에서는 J_V 의 행이 돌려받은 점의 d_P · d_N 이 아홉의 다른 한 점과 비트까지 같은데, 그 수가 조금 덜 어긴 축척한 좌표에서도 나온다 — 하나는 값이 더 작은 첫 점 대신 둘째 점을, 둘은 아홉이 모두 NaN 이던 뒤에 평가한 점의 NaN 을 돌려받았다. 넷째 시작점에서는 뒤의 점이 아홉째보다 1e-13 만큼 덜 어겼다 | {{now:evaluated_again_a_little_closer}} | {{was:evaluated_again_a_little_closer}} | R2 |
| `stopped_in_the_last_evaluation` | 2,000 번째 평가 안에서 멈춘 부분 기록 | {{now:stopped_in_the_last_evaluation}} | {{was:stopped_in_the_last_evaluation}} | 표 7 |
| `disk_sample_over_the_limit_left_uncounted` | 늦어서 멈춘 첫 디스크 표본의 빈 자리가 한도보다 1 바이트 작은데 사후 검사에 적히지 않았다. 실행기는 유효하다고 적고 인계 목록도 그대로 적는다. 판정기는 보류라 자동 인계는 0 이다 | {{now:disk_sample_over_the_limit_left_uncounted}} | {{was:disk_sample_over_the_limit_left_uncounted}} | R4 |
| `rows_that_never_saw_a_value` | 시작점 하나에서 네 행이 유한한 값을 하나도 얻지 못했고, 넷이 같은 점에서 같은 수로 끝났다 | {{now:rows_that_never_saw_a_value}} | {{was:rows_that_never_saw_a_value}} | R6 |
| `values_beside_the_points_that_failed` | 오류가 난 점의 바로 곁의 값 여섯 — 하나하나 나올 수 있다: 같은 점의 다른 자료 행 · 첫 좌표가 끝자리 하나만큼 다른 점 · 평가를 마친 뒤 최적화기 자신이 오류를 낸 점 둘 (넷째와 아홉째) · 둘째 점에서 오류가 난 행의 첫 점 · 첫 점에서 선형 계산 오류가 난 행이 평가하지 않은 둘째 점 | {{now:values_beside_the_points_that_failed}} | {{was:values_beside_the_points_that_failed}} | R9 |
| `reevaluation_failed_at_a_point_that_had_failed` | 여섯째 점에서 `util` 이 오류를 냈는데, 시작점이 다른 행이 바로 그 점을 돌려받아 재평가도 같은 오류로 끝났다. 끝자리가 갈리는 좌표라, 그 행이 값을 얻은 것은 끝자리가 다른 이웃한 점이다 | {{now:reevaluation_failed_at_a_point_that_had_failed}} | {{was:reevaluation_failed_at_a_point_that_had_failed}} | R9 |
| `value_at_a_second_point_that_was_never_evaluated` | 한 시작점의 행들이 둘째 평가에서 다른 이름의 오류로 끝났고, 다른 시작점의 행이 그 둘째 점의 값을 적었다. 첫 점에서 선형 계산 오류가 난 뒤 옮기기 앞의 시작점에서 그 오류가 났다면 둘째 점은 평가하지 않은 것이다 — 기록으로는 가릴 수 없다 | {{now:value_at_a_second_point_that_was_never_evaluated}} | {{was:value_at_a_second_point_that_was_never_evaluated}} | R9 |
| `converged_a_hair_over_the_tolerance` | '수렴' 한 행의 점이 간격 제약을 1e-12 보다 1.0e-16 만큼 더 어겼다. 최적화기가 축척한 좌표에서 잰 것은 1e-12 를 넘지 않는다 | {{now:converged_a_hair_over_the_tolerance}} | {{was:converged_a_hair_over_the_tolerance}} | R8 |
| `stopped_a_hair_inside_the_tolerance` | 분류하지 못한 끝으로 멈춘 부분 기록의 점이 1e-12 보다 1.1e-17 만큼 덜 어겼다 | {{now:stopped_a_hair_inside_the_tolerance}} | {{was:stopped_a_hair_inside_the_tolerance}} | R8 |
| `partials_that_came_back_to_the_points_of_other_rows` | 둘째 ρ wave 의 네 작업이 돌려받은 뒤 라벨을 세다 멈췄고, 저마다 다른 행이 말하는 점을 돌려받았다: 두 성분을 아는 점의 큰 쪽 (J_D 의 몫) · J_D 의 몫보다 큰 비 (거기서 J_V 의 몫이 더 컸을 수 있다) · J_V 의 몫보다 끝자리 하나만큼 작은 비 (끝자리가 갈리는 좌표에 놓여, 최적화기가 평가한 것은 이웃한 점일 수 있다) · 다른 자료 행에서만 `util` 이 오류를 낸 점의 비 | {{now:partials_that_came_back_to_the_points_of_other_rows}} | {{was:partials_that_came_back_to_the_points_of_other_rows}} | R10 |
| `stopped_where_other_rows_had_a_value` | 멈춘 작업 셋. 하나는 첫 평가의 `util` 안에서 메모리가 모자라 멈췄는데, J_V 의 행이 바로 그 시작점의 값을 적었다 — 멈춘 까닭은 그 점의 것이 아니다. 하나는 J_D 의 값이 있는 점에서 NaN 을 돌려받았다 — 거기서 J_V 가 유한했는지는 아무도 말하지 않는다. 하나는 두 성분을 아는 점에서 큰 쪽 (이번에는 J_V 의 몫) 을 적었다 | {{now:stopped_where_other_rows_had_a_value}} | {{was:stopped_where_other_rows_had_a_value}} | R9 · R10 |
| `linear_algebra_failed_in_the_second_evaluation` | 첫 wave 의 한 작업이 첫 점에서 값을 얻은 뒤, 둘째 평가의 `util` 안에서 선형 계산 오류가 나 첫 점을 그대로 돌려받고 멈췄다. 이 시작점은 첫 점과 옮기기 앞의 시작점이 비트까지 같다. 그래도 오류가 난 곳은 둘째 점이다 — 첫 평가가 그렇게 실패했으면 같은 점을 새로 평가해 같은 오류가 다시 났을 것이다 | {{now:linear_algebra_failed_in_the_second_evaluation}} | {{was:linear_algebra_failed_in_the_second_evaluation}} | R9 |
| `better_value_than_the_ninth_that_was_closer` | A0 의 한 행 (시작점 83) 이 첫 점과 간격을 똑같이 어긴 뒤의 점에서 3.5 를 돌려받았다 (평가 2,000 번 · 유한하지 않은 평가 일곱). 시작점이 다른 세 행은 이 행의 첫째 · 넷째 · 아홉째 점을 돌려받아 거기서의 값을 NaN · NaN · 5.0 이라고 말한다. 아홉째는 앞의 점 모두보다 분명히 덜 어겨 목록에 먼저 들지만, 3.5 가 더 작아서 이 점도 들고 남을 수 있다 | {{now:better_value_than_the_ninth_that_was_closer}} | {{was:better_value_than_the_ninth_that_was_closer}} | R11 |
| `stopped_after_the_value_was_recalculated` | 둘째 ρ wave 의 세 작업이 재평가와 라벨의 칸까지 적은 뒤에 메모리가 모자라 멈췄다. 앞의 둘에서는 다시 계산한 비와 두 성분이 같은 점을 돌려받은 다른 행 (ρ · J_V) 과 맞는다 — 둘째 것은 끝자리가 갈리는 좌표에 놓여, 최적화기가 적은 비는 다시 계산한 값보다 끝자리 하나만큼 작다. 셋째 것도 그런 좌표에 놓였는데 다시 계산하다 `util` 이 오류를 냈고, 바로 그 점의 값은 아무 행도 말하지 않는다 | {{now:stopped_after_the_value_was_recalculated}} | {{was:stopped_after_the_value_was_recalculated}} | R10 |
| `linear_algebra_failed_before_the_better_value` | 첫 wave 의 한 J_V 작업이 네 점을 마치고, 다섯째 평가의 `util` 안에서 난 선형 계산 오류로 첫 점의 1.011 을 돌려받은 뒤 멈췄다. 시작점이 다른 두 행은 이 시작점의 셋째 점과 일곱째 점의 값을 3.5 와 0.5 라고 말한다. 셋째는 더 나쁘고, 더 나은 일곱째에는 닿지 못했다 | {{now:linear_algebra_failed_before_the_better_value}} | {{was:linear_algebra_failed_before_the_better_value}} | R10 |
| `linear_algebra_failed_where_a_closer_point_was_worse` | 처음 아홉이 모두 간격을 어긴 시작점에서 첫 wave 의 한 J_V 작업이 다섯 점을 마치고, 여섯째 평가의 `util` 안에서 난 선형 계산 오류로 다섯째 점의 1.5 를 돌려받은 뒤 멈췄다. 시작점이 다른 행은 이 시작점의 첫 점의 값을 3.5 라고 말한다. 간격은 첫 점이 덜 어겼지만, 반복을 시작하기 앞에 돌아올 때는 벌점이 0 이라 값이 작은 다섯째가 이긴다 | {{now:linear_algebra_failed_where_a_closer_point_was_worse}} | {{was:linear_algebra_failed_where_a_closer_point_was_worse}} | R10 |
| `ratio_of_a_partial_that_multiplies_back_to_less_than_its_part` | 둘째 ρ wave 의 한 작업이 넷째 점의 비 1.2 / 0.57 을 돌려받은 뒤 라벨을 세다 멈췄다. 0.57 은 그 자료 행의 가장 작은 J_V 이고, 같은 시작점의 J_V 의 행은 값이 똑같이 1.2 인 둘째 점을 돌려받았다. 배정도로는 그 비에 0.57 을 곱한 것이 1.2 보다 끝자리 하나가 작다 — 반올림의 몫을 빼고 곱하기만 하면 이 기록을 거부하게 된다 | {{now:ratio_of_a_partial_that_multiplies_back_to_less_than_its_part}} | {{was:ratio_of_a_partial_that_multiplies_back_to_less_than_its_part}} | R10 |

### 5-2. 받지 않아야 하는 경우 {{new_cases}} (`refuses` · 전체 크기는 `test_f8_the_judge_refuses_full_size_records`)

| 이름 | 무엇을 꾸몄나 | 답 | v6 의 규칙 | 규칙 |
|---|---|---|---|---|
| `smallest_value_at_a_number_that_nothing_gives` | Codex 의 반례: ρ 의 분모를 정하는 가장 작은 값의 행이 d_N = 0.12500000000000003 을 돌려받았다 — 어느 축척한 좌표에서도 나오지 않는 수다 | {{now:smallest_value_at_a_number_that_nothing_gives}} | {{was:smallest_value_at_a_number_that_nothing_gives}} | R1 |
| `returned_number_that_nothing_gives` | 같은 수를 분모와 상관없는 행에 | {{now:returned_number_that_nothing_gives}} | {{was:returned_number_that_nothing_gives}} | R1 |
| `returned_number_that_nothing_gives_in_a_partial` | 같은 수를 부분 기록이 돌려받은 점에 | {{now:returned_number_that_nothing_gives_in_a_partial}} | {{was:returned_number_that_nothing_gives_in_a_partial}} | R1 |
| `a2_number_that_nothing_gives` · `later_number_that_nothing_gives` | 같은 꼴을 줄인 표 밖의 unit 의 완료 행에 (전체 크기) | {{now:a2_number_that_nothing_gives}} | {{was:a2_number_that_nothing_gives}} | R1 |
| `ratio_at_the_start_that_broke_the_gap_as_much` | Codex 의 반례: 첫 점과 둘째 점이 간격을 똑같이 어겼는데 J_V 의 행은 둘째 점의 3.5 를 돌려받았고, ρ 의 행은 첫 점의 J_V 가 3.0 이었다고 말한다 | {{now:ratio_at_the_start_that_broke_the_gap_as_much}} | {{was:ratio_at_the_start_that_broke_the_gap_as_much}} | R2 |
| `value_lost_where_the_ninth_broke_the_gap_as_much` | 우리가 더 찾은 꼴: 처음 아홉이 모두 NaN 이던 행이 뒤의 점의 NaN 을 돌려받았는데, 그 점의 d_P · d_N 이 가장 덜 어긴 아홉째 점과 같다 (그 두 수를 내는 축척한 좌표는 하나씩이다) | {{now:value_lost_where_the_ninth_broke_the_gap_as_much}} | {{was:value_lost_where_the_ninth_broke_the_gap_as_much}} | R2 |
| `value_lost_where_the_ninth_was_already_the_closest` | 같은 꼴 — d_N 을 내는 축척한 좌표가 셋이지만 아홉째 점의 것이 그 가운데 가장 덜 어겼다 | {{now:value_lost_where_the_ninth_was_already_the_closest}} | {{was:value_lost_where_the_ninth_was_already_the_closest}} | R2 |
| `value_lost_one_step_beyond_the_ninth` | 같은 꼴 — 두 수가 한 칸씩 더 어긴 쪽이다 | {{now:value_lost_one_step_beyond_the_ninth}} | {{was:value_lost_one_step_beyond_the_ninth}} | R2 |
| `value_lost_a_little_beyond_the_ninth` | 같은 꼴 — 1e-13 만큼 더 어겼다 | {{now:value_lost_a_little_beyond_the_ninth}} | {{was:value_lost_a_little_beyond_the_ninth}} | R2 |
| `value_beside_the_ninth_that_was_already_the_closest` | 값이 있던 행: 아홉째 점과 두 수가 같은 뒤의 점에서 3.5 를 돌려받았는데, ρ 의 행은 아홉째 점의 J_V 가 3.0 이었다고 말한다 | {{now:value_beside_the_ninth_that_was_already_the_closest}} | {{was:value_beside_the_ninth_that_was_already_the_closest}} | R2 |
| `value_a_little_beyond_the_ninth_that_was_smaller` | 같은 꼴 — 뒤의 점이 1e-13 만큼 더 어겼다 | {{now:value_a_little_beyond_the_ninth_that_was_smaller}} | {{was:value_a_little_beyond_the_ninth_that_was_smaller}} | R2 |
| `equal_value_at_the_eighth_point_that_broke_the_gap_more` | 여덟째와 아홉째 점의 값이 같은데 더 어긴 여덟째를 돌려받았다 | {{now:equal_value_at_the_eighth_point_that_broke_the_gap_more}} | {{was:equal_value_at_the_eighth_point_that_broke_the_gap_more}} | R2 |
| `worse_value_a_hair_beyond_the_edge_of_the_gap` | 간격을 3.4e-16 만큼 어긴 (지킨 것으로 보는) 뒤의 점에서 1.7 을 돌려받았는데, 지킨 시작점의 값이 1.004 였다 | {{now:worse_value_a_hair_beyond_the_edge_of_the_gap}} | {{was:worse_value_a_hair_beyond_the_edge_of_the_gap}} | R2 |
| `infinite_value_on_another_edge_beside_finite_ones` · `infinite_value_on_another_edge_at_the_fourth_point` | 끝자리가 갈리는 좌표에 놓인 아홉째 · 넷째 점에서 무한대를 돌려받았는데 나머지 점에는 유한한 값이 있었다. v6 에 있던 같은 꼴 둘이 이제 다른 확인에 먼저 걸려서, 시작점을 바꿔 하나씩 더 둔다 | {{now:infinite_value_on_another_edge_beside_finite_ones}} | {{was:infinite_value_on_another_edge_beside_finite_ones}} | R2 |
| `a1_worse_than_its_own_start_in_the_other_region` | A1 의 행이 둘째 점의 3.5 를 돌려받았는데, 같은 아홉을 평가한 A2 의 행은 시작점의 값이 0.5 였다고 말한다. 두 점은 간격을 똑같이 어겼다 (전체 크기) | {{now:a1_worse_than_its_own_start_in_the_other_region}} | {{was:a1_worse_than_its_own_start_in_the_other_region}} | R2 |
| `partial_of_one_evaluation_too_many` · `a2_partial_one_evaluation_too_many` · `later_partial_one_evaluation_too_many` | 부분 기록의 평가 수가 2,001 이다 — 감시가 본 수는 2,000 까지다. 표 안의 unit 하나와 표 밖의 둘 | {{now:partial_of_one_evaluation_too_many}} | {{was:partial_of_one_evaluation_too_many}} | 표 7 |
| `processor_time_held_beside_a_wrong_edge` | 한 행에서 프로세서 시간 (보류) 과 활성 경계 (거부) 가 함께 어긋났다. `held` 에 '프로세서 시간' 이 남는지까지 본다 | {{now:processor_time_held_beside_a_wrong_edge}} | {{was:processor_time_held_beside_a_wrong_edge}} | 표 10 |
| `disk_stop_without_its_check` | 디스크 표본이 한도를 넘어 멈춘 실행의 사후 검사에서 그 항목을 지웠다 — 그 중지의 글이 있으면 실행기는 표본을 세지 못해도 적는다 | {{now:disk_stop_without_its_check}} | {{was:disk_stop_without_its_check}} | R4 |
| `row_without_one_of_its_labels` | 완료 행에 라벨 칸 하나가 아예 없다 | {{now:row_without_one_of_its_labels}} | {{was:row_without_one_of_its_labels}} | R5 |
| `row_failed_again_beside_…` · `ratio_failed_again_beside_…` 스물둘 | 재평가만 실패한 행 (J_V 의 것 · ρ 의 것) 에서 다른 칸도 함께 바꿨다. 이름의 끝이 바꾼 것이다: `five_cells` (agy 의 보기 — 다섯 칸을 한꺼번에) · `point_outside` · `negative_value` · `one_more_evaluation` · `unknown_status` · `one_label` · `other_label` · `no_label` (칸이 없음) · `label_error` · `class` · `witness` | {{now:beside}} | {{was:beside}} | R5 |
| `ratio_found_where_a_part_never_had_a_value` | J_D 의 행은 값을 하나도 얻지 못했는데, 같은 시작점의 ρ 는 아홉 뒤에 값을 얻어 돌아왔다 | {{now:ratio_found_where_a_part_never_had_a_value}} | {{was:ratio_found_where_a_part_never_had_a_value}} | R6 |
| `two_ends_of_one_road` | 값이 하나도 없던 J_V 와 ρ 가 한 자료 행에서 서로 다른 반복 수로 끝났다 (1,200 · 1,201) | {{now:two_ends_of_one_road}} | {{was:two_ends_of_one_road}} | R6 |
| `two_ends_of_one_road_in_two_data_rows` | 자료 행마다 J_V 와 ρ 는 함께 끝났는데 자료 행끼리 반복 수가 다르다 (1,200 · 1,201 · 1,202) | {{now:two_ends_of_one_road_in_two_data_rows}} | {{was:two_ends_of_one_road_in_two_data_rows}} | R6 |
| `two_points_at_the_end_of_one_road` | 그런 두 행이 서로 다른 점을 돌려받았다 | {{now:two_points_at_the_end_of_one_road}} | {{was:two_points_at_the_end_of_one_road}} | R6 |
| `ratio_that_went_on_where_a_part_failed` · `ratio_that_went_on_after_the_ninth` | 값이 하나도 없던 채로 J_D (J_V) 의 행은 오류로 끝났는데, 같은 값만 본 ρ 의 행은 이어 갔다 | {{now:ratio_that_went_on_where_a_part_failed}} | {{was:ratio_that_went_on_where_a_part_failed}} | R6 |
| `value_never_seen_before_a_stop` · `a2_value_never_seen` · `later_value_never_seen` | 값이 하나도 없던 완료 행 — 멈춘 wave 에서 · 줄인 표 밖의 unit 둘에서 (전체 크기) | {{now:value_never_seen_before_a_stop}} | {{was:value_never_seen_before_a_stop}} | R6 |
| `value_too_small_for_a_root` · `value_too_large_for_a_root` · `part_too_small_for_a_root` · `value_between_two_roots` | 가장 작은 값이 1e-200 (자료 행 0 의 J_V 와 1 의 J_D) · J_V 의 값이 1e200 · ρ 의 성분이 1e-200 · 가장 작은 값이 이웃한 두 제곱근의 사이 (1e-160 — 같은 두 자리) | {{now:value_too_small_for_a_root}} | {{was:value_too_small_for_a_root}} | R7 |
| `part_too_small_for_a_root_before_a_stop` · `a2_value_too_large_for_a_root` · `later_part_too_small_for_a_root` | 같은 꼴을 멈춘 wave 의 완료 행과 줄인 표 밖의 unit 둘에 (뒤의 둘은 전체 크기) | {{now:part_too_small_for_a_root_before_a_stop}} | {{was:part_too_small_for_a_root_before_a_stop}} | R7 |
| `converged_beyond_the_tolerance` | '수렴' 한 행의 점이 간격을 1.5e-12 만큼 어겼다 | {{now:converged_beyond_the_tolerance}} | {{was:converged_beyond_the_tolerance}} | R8 |
| `partial_converged_beyond_the_tolerance` | 같은 꼴 — '수렴' 한 뒤 라벨을 세다 멈춘 부분 기록 | {{now:partial_converged_beyond_the_tolerance}} | {{was:partial_converged_beyond_the_tolerance}} | R8 |
| `gap_broken_a_little_from_a_start_that_kept_it` | 간격을 지킨 시작점에서 떠난 행이 1.5e-12 만큼 어긴 점을 돌려받았다 | {{now:gap_broken_a_little_from_a_start_that_kept_it}} | {{was:gap_broken_a_little_from_a_start_that_kept_it}} | R8 |
| `gap_broken_a_little_beside_a_ratio_that_kept_it` | 첫 점이 간격을 어긴 시작점에서 J_V 의 행이 1.5e-12 만큼 어긴 점을 돌려받았는데, 같은 아홉을 평가한 ρ 의 행은 그 가운데 간격을 지킨 두 점 (넷째 · 아홉째) 의 값이 유한했다고 말한다 | {{now:gap_broken_a_little_beside_a_ratio_that_kept_it}} | {{was:gap_broken_a_little_beside_a_ratio_that_kept_it}} | R8 |
| `unclassified_end_inside_the_tolerance` | 분류하지 못한 끝이라고 적었는데 값이 유한하고 간격도 7e-13 만 어겼다 — 1e-12 안이면 '수렴' 이다 | {{now:unclassified_end_inside_the_tolerance}} | {{was:unclassified_end_inside_the_tolerance}} | R8 |
| `value_at_a_start_that_failed` · `value_of_the_second_objective_at_a_fifth_point_that_failed` · `ratio_at_a_ninth_point_that_failed` · `value_at_a_third_point_that_failed_in_the_other_region` | 한 시작점의 행들이 첫째 · 다섯째 · 아홉째 · (A1 에서) 셋째 점에서 `util` 의 오류로 끝났는데, 시작점이 다른 행이 바로 그 점을 J_V 0.5 · J_D 1.0 · ρ · J_V 0.5 의 값과 함께 돌려받았다. 앞의 둘은 그 값이 그 자료 행의 ρ 의 분모가 된다 | {{now:value_at_a_start_that_failed}} | {{was:value_at_a_start_that_failed}} | R9 |
| `value_at_a_point_where_a_partial_failed_in_linear_algebra` · `value_at_a_point_where_a_partial_had_failed` | 같은 꼴 — 오류를 만난 것이 멈춘 작업의 부분 기록이다 | {{now:value_at_a_point_where_a_partial_failed_in_linear_algebra}} | {{was:value_at_a_point_where_a_partial_failed_in_linear_algebra}} | R9 |
| `value_lost_at_a_fourth_point_that_failed` | 같은 꼴 — 이번에 적은 것은 NaN 이다. NaN 도 그 점의 평가가 오류 없이 끝났다는 말이다 | {{now:value_lost_at_a_fourth_point_that_failed}} | {{was:value_lost_at_a_fourth_point_that_failed}} | R9 |
| `a2_value_at_a_point_that_failed` · `later_value_at_a_point_that_failed` | 같은 꼴을 줄인 표 밖의 unit 둘에 (전체 크기) | {{now:a2_value_at_a_point_that_failed}} | {{was:a2_value_at_a_point_that_failed}} | R9 |
| `value_at_a_second_point_that_failed` · `value_at_a_start_that_failed_in_linear_algebra` · `value_at_an_unmoved_start_that_failed_in_linear_algebra` · `value_at_a_start_where_a_partial_failed_in_linear_algebra` · `value_at_a_second_point_where_a_partial_failed_in_linear_algebra` · `later_value_at_a_second_point_that_failed` | 둘째 평가에서 오류가 난 자리의 값 — 둘째 점 · 첫 점 · 옮기기 앞의 시작점, 완료 행에서와 부분 기록에서, 줄인 표 밖의 unit 에서 (전체 크기) | {{now:value_at_a_second_point_that_failed}} | {{was:value_at_a_second_point_that_failed}} | R9 |
| `ratio_of_a_partial_at_a_fourth_point_that_failed` | 둘째 ρ wave 의 한 작업이 돌려받은 뒤에 멈췄고, 그 부분 기록은 비 1.05 를 적었다. 그런데 그 점은 같은 자료 행의 J_V · J_D · ρ 가 넷째 평가에서 `util` 의 오류로 끝난 바로 그 점이다. J_V 와 J_D 의 unit 은 다음 단계로 넘어간다 | {{now:ratio_of_a_partial_at_a_fourth_point_that_failed}} | {{was:ratio_of_a_partial_at_a_fourth_point_that_failed}} | R10 |
| `ratio_of_a_partial_at_a_second_point_that_failed` | 같은 꼴 — 오류가 둘째 평가에서 났다 | {{now:ratio_of_a_partial_at_a_second_point_that_failed}} | {{was:ratio_of_a_partial_at_a_second_point_that_failed}} | R10 |
| `ratio_of_a_partial_below_its_first_part` · `ratio_of_a_partial_below_its_second_part` | 부분 기록이 J_V (J_D) 의 행과 같은 점을 돌려받았는데, 비가 그 값을 분모로 나눈 것보다 작다 | {{now:ratio_of_a_partial_below_its_first_part}} | {{was:ratio_of_a_partial_below_its_first_part}} | R10 |
| `ratio_of_a_partial_above_both_of_its_parts` | ρ 의 행이 두 성분을 다 말하는 점인데, 비가 두 몫의 어느 쪽보다도 크다 | {{now:ratio_of_a_partial_above_both_of_its_parts}} | {{was:ratio_of_a_partial_above_both_of_its_parts}} | R10 |
| `ratio_of_a_partial_lost_where_its_parts_were_not` | 같은 점에서 비가 NaN 이다 — 두 성분은 유한했다 | {{now:ratio_of_a_partial_lost_where_its_parts_were_not}} | {{was:ratio_of_a_partial_lost_where_its_parts_were_not}} | R10 |
| `infinite_ratio_of_a_partial_where_a_part_was_infinite` | 부분 기록의 비가 무한대인데, 같은 점을 돌려받은 J_V 의 행은 거기서 무한대를 얻었다. 성분 하나라도 유한하지 않으면 비는 무한대가 아니라 NaN 이다 (`scripts/reil_c4_h.py:474–480`) | {{now:infinite_ratio_of_a_partial_where_a_part_was_infinite}} | {{was:infinite_ratio_of_a_partial_where_a_part_was_infinite}} | R10 |
| `infinite_ratio_of_a_partial_where_both_parts_were_finite` | 같은 꼴 — 두 성분이 모두 유한하던 점이다. 나누다 넘친 것일 수 있어 거부가 아니라 R3 의 보류다 | {{now:infinite_ratio_of_a_partial_where_both_parts_were_finite}} | {{was:infinite_ratio_of_a_partial_where_both_parts_were_finite}} | R10 · R3 |
| `value_of_a_partial_unlike_the_value_at_the_same_point` | 첫 wave 에서 멈춘 J_V 작업의 부분 기록이, 먼저 끝난 J_V 의 행과 같은 점에 다른 값을 적었다 | {{now:value_of_a_partial_unlike_the_value_at_the_same_point}} | {{was:value_of_a_partial_unlike_the_value_at_the_same_point}} | R10 |
| `value_of_a_partial_unlike_the_second_part_at_the_same_point` | 같은 꼴 — J_D 의 작업이다. 그때까지 끝난 unit 이 있어 요청서 v6 에서도 자동으로 넘기지는 않았다 (AJ1) | {{now:value_of_a_partial_unlike_the_second_part_at_the_same_point}} | {{was:value_of_a_partial_unlike_the_second_part_at_the_same_point}} | R10 |
| `first_part_told_by_a_partial_unlike_the_value_at_the_same_point` · `second_part_told_by_a_partial_unlike_the_value_at_the_same_point` | ρ 의 작업이 재평가의 칸까지 적은 뒤에 멈췄다. 비는 어긋나지 않는데, 다시 계산한 J_V (J_D) 가 같은 점을 돌려받은 J_V (J_D) 의 행의 값과 다르다 | {{now:first_part_told_by_a_partial_unlike_the_value_at_the_same_point}} | {{was:first_part_told_by_a_partial_unlike_the_value_at_the_same_point}} | R10 |
| `part_told_by_a_partial_on_an_edge_unlike_the_value_there` | 같은 꼴 — 끝자리가 갈리는 좌표에 놓인 점이다. 최적화기가 적은 비는 거기서 견주지 않지만, 다시 계산한 것은 늘 바로 그 점의 것이다 | {{now:part_told_by_a_partial_on_an_edge_unlike_the_value_there}} | {{was:part_told_by_a_partial_on_an_edge_unlike_the_value_there}} | R10 |
| `ratio_of_a_partial_unlike_its_own_parts` · `value_of_a_partial_unlike_its_own_recalculation` | 부분 기록이 혼자서 어긋난다 — 다시 계산한 비가 제가 적은 두 성분의 몫과 다르다 · 다시 계산한 J_V 가 최적화기가 적은 값과 다르다 | {{now:ratio_of_a_partial_unlike_its_own_parts}} | {{was:ratio_of_a_partial_unlike_its_own_parts}} | R10 |
| `recalculation_of_a_partial_failed_where_it_had_a_value` · `recalculation_of_a_partial_failed_where_another_row_had_a_value` | 부분 기록이 다시 계산하다 `util` 의 오류를 만났다고 적었는데, 바로 그 점에서 최적화기는 값을 얻었다 (앞) · 끝자리가 갈리는 좌표에 놓인 같은 점에서 J_V 의 행이 값을 얻었다 (뒤) | {{now:recalculation_of_a_partial_failed_where_it_had_a_value}} | {{was:recalculation_of_a_partial_failed_where_it_had_a_value}} | R10 |
| `recalculation_failed_where_another_objective_had_a_value` | 끝자리가 갈리는 좌표의 같은 점을 J_V 의 행과 J_D 의 행이 돌려받았다. J_V 의 행은 다시 계산하다 오류를 만났는데, J_D 의 행은 거기서 값을 얻었다. 둘 다 완료 행이고, 요청서 v6 에서도 앞의 행 때문에 보류였다 | {{now:recalculation_failed_where_another_objective_had_a_value}} | {{was:recalculation_failed_where_another_objective_had_a_value}} | R10 |
| `recalculation_of_a_partial_failed_at_a_point_that_other_rows_had_passed` | 부분 기록이 다시 계산하다 `util` 의 오류를 만났다고 적은 점이, 시작점이 다른 두 행의 여섯째 점이다. 두 행은 여섯째 평가를 오류 없이 마치고 일곱째에서 오류로 끝났다. 거기서의 값을 적은 행은 없지만, `util` 이 오류를 내는 점은 아니다 | {{now:recalculation_of_a_partial_failed_at_a_point_that_other_rows_had_passed}} | {{was:recalculation_of_a_partial_failed_at_a_point_that_other_rows_had_passed}} | R10 |
| `recalculation_of_a_partial_failed_at_a_point_it_had_passed` | 같은 꼴 — 부분 기록이 돌려받은 것이 제 여섯째 점이고, 처음 아홉에서는 거기서 오류가 없었다 | {{now:recalculation_of_a_partial_failed_at_a_point_it_had_passed}} | {{was:recalculation_of_a_partial_failed_at_a_point_it_had_passed}} | R10 |
| `recalculation_failed_at_a_point_it_had_passed` | 같은 꼴 — 완료 행이다. 끝자리가 갈리는 좌표라 요청서 v6 에서도 보류였다 | {{now:recalculation_failed_at_a_point_it_had_passed}} | {{was:recalculation_failed_at_a_point_it_had_passed}} | R10 |
| `value_lost_in_the_evaluation_that_stopped_inside_util` | 첫 평가의 `util` 안에서 멈춘 작업이 유한하지 않은 평가를 하나 세었다 — 그 평가는 마치지 못했다 | {{now:value_lost_in_the_evaluation_that_stopped_inside_util}} | {{was:value_lost_in_the_evaluation_that_stopped_inside_util}} | R10 |
| `value_returned_early_where_the_third_was_better` | J_V 의 작업이 네 점을 마치고 돌아와 첫 점의 1.011 을 적었는데, 시작점이 다른 행은 이 시작점의 셋째 점의 값을 0.75 라고 말한다. 두 점 모두 간격을 지켰으므로 셋째를 돌려받았어야 한다 | {{now:value_returned_early_where_the_third_was_better}} | {{was:value_returned_early_where_the_third_was_better}} | R10 |
| `value_returned_early_where_a_point_further_out_was_better` | 처음 아홉이 모두 간격을 어긴 시작점에서 J_V 의 작업이 다섯 점을 마치고 돌아와 첫 점의 3.5 를 적었는데, 시작점이 다른 행은 이 시작점의 다섯째 점의 값을 1.5 라고 말한다. 다섯째가 간격을 더 어겼지만 벌점이 0 이므로 다섯째를 돌려받았어야 한다 | {{now:value_returned_early_where_a_point_further_out_was_better}} | {{was:value_returned_early_where_a_point_further_out_was_better}} | R10 |
| `value_returned_before_the_first_turn_where_a_point_further_out_was_better` | 같은 꼴 — 이번에는 아홉 점을 다 마친 뒤, 첫 모형을 짓다가 난 선형 계산 오류로 돌아왔다 (`nfev` 9 · `nit` 0) | {{now:value_returned_before_the_first_turn_where_a_point_further_out_was_better}} | {{was:value_returned_before_the_first_turn_where_a_point_further_out_was_better}} | R10 |
| `value_returned_early_in_cells_cut_before_the_turns` | 같은 꼴 — 다섯 점을 마치고 돌아왔는데, 돌려받은 여덟 칸을 적다가 메모리가 모자라 반복 수부터는 없다. 평가가 아홉보다 적으므로 벌점은 0 이다. 끊긴 칸의 보류를 적은 뒤에도 나머지 확인을 끝까지 해야 한다 | {{now:value_returned_early_in_cells_cut_before_the_turns}} | {{was:value_returned_early_in_cells_cut_before_the_turns}} | R10 |
| `value_returned_late_in_cells_cut_before_the_turns` | 같은 자리에서 끊겼지만 평가 2,000 번을 다 쓴 작업이다. 넷째 점의 3.5 를 돌려받았고, 시작점이 다른 행은 간격을 더 어긴 첫 점의 값을 1.5 라고 말한다. 벌점을 모르므로 어긋난 것이 아니다 — 끊긴 칸만 보류다 | {{now:value_returned_late_in_cells_cut_before_the_turns}} | {{was:value_returned_late_in_cells_cut_before_the_turns}} | R10 (이웃) |
| `value_returned_early_on_an_edge_unlike_the_value_there` | J_V 의 작업이 일곱 점을 마치고 돌아와 여섯째 점의 1.5 를 적었다. 그 점은 끝자리가 갈리는 좌표에 놓였지만, 처음 아홉 뒤에 평가한 점이 없으므로 그 값은 바로 그 점의 것이다. 시작점이 다른 행은 거기서의 값을 3.5 라고 말한다 | {{now:value_returned_early_on_an_edge_unlike_the_value_there}} | {{was:value_returned_early_on_an_edge_unlike_the_value_there}} | R10 |
| `first_part_worse_than_the_ratio_of_a_partial_allows` · `second_part_worse_than_the_ratio_of_a_partial_allows` | 부분 기록이 어느 시작점의 비를 1.005 (1.1) 로 적었다 — 앞의 것은 제 시작점이고, 뒤의 것은 ρ 를 아직 돌리지 않은 다른 시작점이다. 그러면 거기서 J_V (J_D) 는 그 비에 분모를 곱한 것보다 크지 않은데, 그 시작점의 J_V (J_D) 행은 뒤의 점에서 그보다 큰 값을 돌려받았다 | {{now:first_part_worse_than_the_ratio_of_a_partial_allows}} | {{was:first_part_worse_than_the_ratio_of_a_partial_allows}} | R10 |
| `ratio_worse_than_the_ratio_of_a_partial_allows` | 부분 기록이 다른 시작점의 비를 1.02 로 적었는데, 그 시작점의 ρ 의 행은 뒤의 점에서 1.04 를 돌려받았다. J_V 와 J_D 의 행은 어긋나지 않는다 | {{now:ratio_worse_than_the_ratio_of_a_partial_allows}} | {{was:ratio_worse_than_the_ratio_of_a_partial_allows}} | R10 |
| `ratio_of_a_partial_at_a_start_that_lost_its_value` | 부분 기록이 어느 시작점의 비를 유한하게 적었는데, 그 시작점의 J_V 와 ρ 는 아홉 점에서 모두 유한하지 않은 값을 얻고 끝났다 | {{now:ratio_of_a_partial_at_a_start_that_lost_its_value}} | {{was:ratio_of_a_partial_at_a_start_that_lost_its_value}} | R10 |
| `infinite_value_that_broke_the_gap_as_much_as_the_fourth` | 뒤의 점에서 무한대를 돌려받았는데 평가 2,000 번 가운데 하나는 유한했다. 그 점은 넷째 점과 간격을 똑같이 어겼다. NaN 뿐이던 목록에 처음 드는 값은 넷째의 것이거나 넷째보다 덜 어긴 점의 것이라 (아홉째가 끝자리만큼 그럴 수 있다) 이 점보다 낫거나 이 점을 들지 못하게 한다. 첫 점부터 값이 있었으면 유한한 값은 어디서 나와도 무한대를 이긴다 — 어느 쪽이든 이 결과는 나오지 않는다 (표 15 가 놓친 꼴) | {{now:infinite_value_that_broke_the_gap_as_much_as_the_fourth}} | {{was:infinite_value_that_broke_the_gap_as_much_as_the_fourth}} | R11 |
| `infinite_value_that_broke_the_gap_a_hair_more_than_the_fourth` | 같은 꼴 — 이 시작점에서는 아홉째 점이 넷째보다 실수의 끝자리만큼 더 어겼고, 돌려받은 점은 넷째보다 3.8e-15 만큼 더 어겼다 (끝자리가 가르는 폭 3.55e-15 의 바로 밖이다). 아홉째와는 그 폭 안이라 어느 쪽이 덜 어겼는지 모른다 | {{now:infinite_value_that_broke_the_gap_a_hair_more_than_the_fourth}} | {{was:infinite_value_that_broke_the_gap_a_hair_more_than_the_fourth}} | R11 |
| `value_that_the_ninth_beat_or_shut_out` | 유한한 값에서도 같다 (평가가 꼭 열 번일 때다): A1 의 한 행 (시작점 59) 이 넷째 점과 간격을 똑같이 어긴 열째 점에서 3.5 를 돌려받았다. 세 행이 그 첫째 · 넷째 · 아홉째 점의 값을 NaN · NaN · 3.0 이라고 말한다. 돌려준 좌표로 재면 아홉째와 넷째는 간격을 똑같이 어겼는데, 최적화기가 재는 셈에서는 끝자리가 갈릴 수 있어 어느 쪽이 덜 어겼는지는 모르는 것으로 둔다. 아홉째가 목록에 들었으면 3.0 이 3.5 를 이기고, 들지 못했으면 목록이 NaN 뿐이라 이 점도 들지 못한다 | {{now:value_that_the_ninth_beat_or_shut_out}} | {{was:value_that_the_ninth_beat_or_shut_out}} | R11 |

### 5-3. 이미 있던 기록에서 바뀌는 것

**기대 답이 바뀌는 것 열** — 정상 기록 하나와 경우 아홉이다.

| 이름 | 요청서 v6 의 답 | 이 기록의 답 | 규칙 |
|---|---|---|---|
| `values_lost_before_the_failures` (정상) | {{was:values_lost_before_the_failures}} | {{now:values_lost_before_the_failures}} | R6 |
| `one_ratio_not_finite_among_nine_evaluations` · `values_lost_in_a_partial_alone` · `values_lost_in_a_returned_partial` · `values_lost_in_a_partial_before_its_fourth_point` · `one_value_too_many_lost_in_a_partial` · `values_lost_in_an_early_partial_alone` · `ratio_after_the_nine_and_none_at_the_start` | {{was:one_ratio_not_finite_among_nine_evaluations}} | {{now:one_ratio_not_finite_among_nine_evaluations}} | R3 |
| `infinite_value_on_an_edge_beside_finite_ones` · `infinite_value_on_an_edge_at_the_fourth_point` | {{was:infinite_value_on_an_edge_beside_finite_ones}} | {{now:infinite_value_on_an_edge_beside_finite_ones}} | R2 |

- 첫 줄은 요청서가 v6 에서 더한 정상 100 을 '받음 14 · 보류 86' 으로 나눈 것 (:165 · :1567 · :1568) 가운데 받음의 하나다. 거기서 받음은 13, 보류는 87 이 된다.
- 둘째 줄의 일곱은 분모가 1 과 2 처럼 보통의 크기일 때에만 어긋난다. 판정기는 `util` 이 돌려주는 수의 형을 모르므로 거부하지 않는다 (R3).

**이름은 그대로인데 기록의 내용이 바뀌는 것** — 정상 기록 {{rebuilt_normals}} ({{rebuilt_names}}) 과 경우 {{rebuilt_cases}} 다 (이름과 까닭은 `against_v6.out.txt`). v6 때 우리가 지어낸 수나 행이, 실행기가 낼 수 없거나 거의 낼 수 없는 것이었다. 까닭은 넷이다. 기록 {{rebuilt_twice}} 에는 앞의 둘이 함께 들었다.

- 돌려준 점의 셋째나 넷째 좌표가 축척한 좌표에서 나오지 않는 수였다 → 바로 옆의 나오는 수 (끝자리만 바뀐다) — R1. 기록 {{rebuilt_edge}}.
- 평가 2,000 번이 모두 유한하지 않았다고 적은 행 → 그 가운데 1,000 번. 나머지에서는 값이 있었지만 돌려받은 점보다 덜 어기지 않았다 — R6. 기록 {{rebuilt_lost}}.
- 0 에 가까운 분모가 어느 배정도 실수의 제곱근도 아니었다 (`ratio_over_a_denominator_near_zero` · `ratio_that_never_overflowed` — 자료 행 0 의 J_V 와 1 의 J_D) → 바로 옆의 제곱근 — R7. 기록 {{rebuilt_root}}.
- 함께 나올 수 없는 행이었다 — 기록 {{rebuilt_rows}} (둘 다 정상 기록이다):
  - `rows_that_came_back_in_rare_ways` 에서 고친 것이 셋이다. 같은 아홉 값을 본 두 행 (J_V 와 ρ) 이 열째에서 서로 다른 점으로 갔다 → 두 행이 본 값을 다르게 했다 (§6 의 '새로 적는 것 1'). 끝자리에서만 갈리는 두 자리의 행 둘은 최적화기의 셈을 그대로 하면 나올 수 없었다 (§7) → 하나는 정말 똑같이 어긴 두 점이 있는 시작점으로 옮기고, 하나는 뺐다.
  - `values_lost_before_the_failures` 는 그대로 '값이 하나도 없던 행' 이고, 같은 길을 걷던 두 행이 함께 끝나게만 고쳤다.
- 그래서 요청서 :1567 의 설명 둘은 이렇게 읽는다. `starts_without_a_value` 의 "어긴 쪽은 J_D 만 끝까지 값을 얻지 못했다" 는 'J_D 의 행만 NaN 을 돌려받았다' 로, `values_lost_before_the_failures` 의 "다른 시작점에서는 J_V 가 아홉 점 모두 유한하지 않은 뒤 저마다 다르게 끝남" 은 '다른 시작점 둘에서는 J_V 가 아홉 점 모두 유한하지 않았고, J_V 와 ρ 의 행이 함께 끝났다 (하나에서는 아홉째 바로 뒤에, 하나에서는 열째 평가 안에서)' 로.

**v6 의 모형이 지은 정상 기록 177 을 고친 모형에 그대로 넣으면** {{old_normals_now}} 이다. 답이 달라지는 다섯이 위의 것들이다: `rows_without_a_witness` 는 거부 (R1) · `partial_with_nan` · `starts_without_a_value` · `values_lost_before_the_failures` 는 보류 (R6) · `ratio_over_a_denominator_near_zero` 는 보류 (R7). `rows_that_came_back_in_rare_ways` 는 여전히 받음이다 — 두 행이 나올 수 없다는 것은 판정기의 폭 (2^-48) 보다 좁은 자리에서 갈리고, 판정기는 거기를 모르는 것으로 둔다.

**고치지 않고 둔 것 하나.** 판정기는 추적 줄에서 꼴 (파일:줄:함수) 과 이름만 보고 줄 번호는 보지 않는다. 그래서 요청서 때의 기록에는 번호가 멈춘 자리와 꼭 맞지 않는 것이 있다 — 예: `memory_error_while_the_cells_were_filled` 는 열여섯 칸을 적던 줄 (`scripts/reil_c4_h.py:861`) 에서 멈춘 것인데 :873 이라고 적는다. 답과 상관없으므로 그대로 둔다. 새 기록의 번호는 맞췄다.

### 5-4. 시험마다 바뀌는 것

시험의 이름과 함수는 그대로다. 아래에 없는 시험은 바뀌지 않는다.

| 시험 (:줄) | 바뀌는 것 |
|---|---|
| `test_t05_judge_direct_cases` (:1287) | `accepts` — 정상 기록 {{normals}}: 받음 {{normals_ok}}, 보류 {{normals_held}} / `refuses` — 경우 {{direct}} (거부 {{direct_refused}} · 보류 {{direct_held}}). 거부 경우에서는 지금처럼 답 · 번호 · 이름 · 자리만 본다 — `processor_time_held_beside_a_wrong_edge` 하나에서만 `held` 전부를 자리까지 견준다 (표 10) / `unreadable` {{broken}} 는 그대로 |
| `test_t05_judge_on_a_longer_table` (:1288) | 정상 {{normals}} · 경우 {{joined_cases}}. 답은 모두 등록한 것과 같고, 걸린 확인이 줄인 표에서와 다른 것은 여전히 `last_row_of_a_slow_unit_made_up` 하나다. `fields` 는 새 칸 표에서 읽는다 (칸 {{far_cells}} · 기록 {{far_changes}}) |
| `test_t05_judge_verdict_has_three_words` (:1289) | 판정기의 `HOLD` 가 새 `CHECKS_v6.json` 의 보류인 확인 {{hold}} 과 글자까지 같다 |
| `test_t05_judge_one_field_changes` (:1290) | 새 `FIELD_TABLE_v6.json` — 모두 {{fields}} |
| `test_t05_judge_partial_changes` (:1291) | 새 `FACTS_v6.json` — {{facts}} |
| `test_t05_judge_copied_values` (:1292) | 새 `COPIES_v6.json` — {{copies}} |
| `test_t05_synthetic_records_match_the_runner` (:1294) | `valid` — 유효한 실행 {{valid}} / `invalid` {{invalid}} 그대로. `disk_sample_over_the_limit_left_uncounted` 에서는 용량 확인 ① (`check_1_in_wave_sample` — P6) 이 그 디스크 표본을 볼 때에만 `_finite` 안의 `math.isfinite` 가 메모리 부족 예외를 내게 한다 (`reil_c4a_run.py:964` — `_finite` 는 그것을 삼키고 '수가 아니다' 를 돌려준다). :1294 가 `sample_missing_from_the_summary` 에서 `_finite` 를 든 것도 이렇게 읽는다 |
| `test_f8_the_judge_refuses_full_size_records` (:1325) | 경우 {{wide}} (거부 {{wide_refused}} · 보류 {{wide_held}}) — `a2` {{wide_a2}} 과 `later` {{wide_later}} 에 표 7 · R1 · R6 · R7 · R9 의 것을 더했고 (R9 의 보류는 `later` 에만), `a1` {{wide_a1}} 에는 R2 의 것 하나를 더했다 (§3 의 :1325). R10 의 것은 넣지 않았다 — 끝까지 간 전체 크기의 기록에는 멈춘 작업이 없고, 완료 행의 재평가 오류를 보는 확인 (7 '오류가 난 점의 값') 은 R9 의 것이 이미 거기서도 도는지 본다 |
| 그 밖의 시험 | 그대로 |

**M1 에서 시험을 쓸 때 지킬 것 셋.** ① 새 규칙의 기대 답은 새 폴더의 모형에서 읽지 않고 §5-1 · §5-2 의 이름마다 시험에 글자로 적는다 (요청서 §6-3 의 규칙 그대로). :1345 는 이 단계의 시험이 근거 폴더의 "기록과, 구현 전에 등록해 둔 기대값" 을 가져온다고 적는다. 거기에 더해, 글자로 적은 답이 근거 폴더의 기대값과 같은지 먼저 본다. ② RED 는 지금 코드에서 난다 — 새 기록 {{new_total}} 는 (시험의 이름이 아니라 기록의 이름이다) 모두 판정기 v4 가 없어 떨어진다. 그것만으로는 규칙이 없는 판정기를 가리지 못하므로, 규칙마다의 RED 는 새 폴더의 `red_green_v6.out.txt` 가 보인다: 요청서 v6 의 규칙에 넣으면 {{red_off}} 이 기대와 다르고, 규칙을 하나 넣을 때마다 그 규칙의 것이 기대대로가 되며, 벗어난 것은 단계마다 0 이다. ③ 요청서 :1653 은 M1 에서 시험을 더할 때 "까닭을 적고, K1 의 합 371 을 올리지 않고, 위의 수를 새 수로 다시 적는다" 고 한다. 더하는 이름의 까닭은 이 기록이고, 시험 이름의 수 (226 · 642) 와 371 은 그대로다. 기대 답과 내용이 바뀌는 것 (§5-3) 과 `held` 를 보는 경우 하나는 더하기가 아니라 바꾸기이므로, 이 기록을 보고 구현을 승인하는 것으로 정한다. 그 밖의 시험을 빼거나 줄이거나 뜻을 바꿔야 하면 멈추고 알린다.

## 6. 한계 — 더 적는 것과 고쳐 적는 것

요청서 §4-10 의 끝에 적은 열하나 (원장 §233 AJ2 에서 받아들인 것) 는 그대로다. 아래는 거기에 더하거나 고쳐 읽는 것이다. 모두 '받음' 으로 남거나, 거짓이라고 말하지 못하는 자리다.

| 자리 | 무엇이 남는가 | 얼마나 |
|---|---|---|
| 끝 3 ⑤ (:827) 에 한 문장을 더하기로 한 것 (표 15 · AK2) | **R11 을 두면 더할 문장이 없다** — 그 꼴이 닫힌다. **R11 을 빼면 이 문장을 더한다:** "어긴 만큼이 실수의 끝자리에서만 갈리는 두 점이 있으면, 판정기는 그런 비교를 하나씩 따로 '모른다' 고 본다. 그래서 함께 놓으면 참일 수 없는 행도 받는 수가 있다. 무한대를 돌려받은 행에서는 평가 2,000 번 가운데 몇이 유한했어도 남고, 유한한 값을 돌려받은 행에서는 시작점이 다른 행들이 그 아홉 점의 값을 여럿 말할 때 남는다." | **표 15 의 글은 절반이 틀렸다.** 무한대를 돌려받은 행은 "평가가 모두 유한하지 않을 때만 남는다" 고 했는데 그렇지 않다. 우리 확인 (`leftover_v6.out.txt`) 이 평가 열 번과 열한 번만 놓아 보고 한 말이다. 지금의 판정기에서 R11 만 빼고 행을 하나씩 놓아 보면 답이 달라지는 꼴이 {{r11_forms}} 이고, 모두 A1 에서 무한대를 돌려받은 행이다 (평가 2,000 번 가운데 유한하지 않은 것 {{r11_lost}} 번). 유한한 값에서는, 평가가 꼭 열 번이고 시작점이 다른 세 행이 아홉 가운데 세 점의 값을 말하는 꼴을 찾아 등록했다 (`value_that_the_ninth_beat_or_shut_out`). 어느 쪽이든 무한대이거나 간격을 크게 어긴 점이라 증인이 아니고, ρ 의 분모는 바뀌지 않는다 |
| 끝 3 ⑤ 의 첫째 (A0 에 89 · A1 에 58) 와 둘째 (A0 에 7) | 그대로다 | |
| 끝 3 ⑤ 의 셋째 — "같은 자료 행에서 한 행을 첫 평가부터 끝까지 NaN 이었다고 적은 것" | R6 이 보류로 낸다. **남는 것은, 돌려받은 점의 값은 NaN 이지만 다른 점에서는 값이 있었다고 적은 것이다** — 그 점이 돌려받은 점보다 덜 어기지 않았으면 최적화기가 정말로 NaN 을 돌려준다 (`cobyqa/problem.py:819–873`) | 같은 아홉을 평가한 다른 행이, 거기서 이 행의 값이 유한했다고 말하면 전처럼 거부다. 그렇게 말하는 행이 없을 때만 남는다 |
| 새로 적는 것 1 | **처음 아홉에서 본 값이 모두 같은 두 행은 열째 점도 같다** (시작점과 영역이 같을 때). 그것이 다르다고 적은 기록은 받는다 — 최적화기의 선형대수를 다시 돌려야 말할 수 있다 | 셋이다. ① 분모가 꼭 1.0 인 자료 행의 J_V 와 ρ (또는 J_D 와 ρ) ② 처음 아홉이 모두 간격을 어긴 시작점에서 그 아홉의 값이 모두 유한하지 않던 행들 — 본 값이 모두 2^100 이라 목적함수도 자료 행도 상관없다. 그 뒤에 유한한 값을 하나라도 만났으면 R6 에도 걸리지 않는다. ①과 ② 의 꼴을 셋 지어 보니 (J_V 와 ρ · J_D 와 ρ · 자료 행 둘의 J_V) 모두 받음이었다 ③ 우연히 같은 값을 본 두 행. 어느 것이든, 그런 행이 열째 바로 뒤에 돌아왔다고 적어야 남는다 — 2026-12-08 의 돌아온 행은 적어도 평가 40 이었다 |
| 새로 적는 것 2 | `util` 안의 "빈 조각" 오류가 한 자료 행에서만 난 것으로 적은 기록. 그래서는 안 된다는 줄이 없다 | 2026-12-08 에는 처음 아홉 평가 안에서 그런 오류가 난 시작점이 86 이고 (A1 · A2 모두), 거기서는 자료 행 열하나가 모두 함께 실패했다 |
| 새로 적는 것 3 | 평가 수와 반복 수의 관계 가운데 판정기가 보지 않는 것 둘. ① **'수렴' 한 행의 평가 수는 반복 수의 두 배에 셋을 더한 것을 넘지 않는다** — 반경의 끝을 줄이는 반복 여섯에서는 많아야 한 번 평가한다 (`cobyqa/main.py:615–643` · `:785–812` · `:831` · `cobyqa/framework.py:1090–1106`). 줄로 따라 나오지만 확인으로 더하지 않았다 ② '수렴' 까지 드는 가장 적은 반복 (열셋쯤) 과 평가 (열일곱쯤). 우리 검토자의 어림이고 확인을 끝내지 않았다. 돌려받은 점이 그 평가 수로 닿기에는 먼 자리여도 모른다 | 끝 4 의 "평가 수와 반복 수의 끝은 느슨하다" (:848) 에 든다. 거짓으로 적어도 인계 목록과 ρ 의 분모는 바뀌지 않는다. ① 은 2026-12-08 의 '수렴' 5,141 행에서 어긋난 것이 0 이다 (그때의 반경 1.0 으로는 두 배에 둘을 더한 것이 끝이고, 179 행이 꼭 그 끝이다) |
| 새로 적는 것 4 | R6 과 R7 은 완료 행만 본다 — 부분 기록이 값을 하나도 얻지 못했다거나, 제곱근일 수 없는 수를 적은 것은 모른다. R10 이 견주는 것은 같은 점을 말하거나 지나간 행이 있을 때뿐이고, 최적화기가 적은 값은 끝자리가 갈리는 좌표에 놓인 점이면 견주지 않는다 (평가가 아홉을 넘지 않은 것만 빼고). **재평가의 칸까지 적은 부분 기록에서는 값 · 두 성분 · 재평가의 오류만 본다** — 증인 · 잔차 · 등급 · 닿은 경계 · 라벨이 무엇인지, 그 칸들이 멈춘 단계와 맞는지, 증인까지 적었는데 값도 오류도 비어 있는지, ρ 의 두 성분 가운데 하나가 빠졌는지는 보지 않는다 (끝 3 의 "부분 기록의 수와 점" — :832). 오류가 났다는 것만 견주고 **무슨 오류인지**는, 부분 기록이거나 목적함수가 다르거나 하나는 처음 아홉에서 난 것이면 견주지 않는다 | 끝나지 않은 작업의 값이라 다음 단계는 읽지 않는다. 어긋나는 상대가 없으면 다음 단계가 읽는 행도 의심할 까닭이 없다. 오류의 이름이 서로 달라도 거기에 값이 없다는 것은 같다 |
| 끝 4 의 간격 제약 (:847) | "최적화기가 스스로 쓰는 폭의 두 배 (판정기가 다시 계산한 어긋남) 와 절반 (돌려준 어긋남) 이 들어 있다" → **1e-12 에 2^-48 을 더하고 뺀 것** (R8). 1e-12 는 최적화기의 상수이고 2^-48 은 반올림에서 나온 것이라, 넘으면 여전히 거부다 | |
| 끝 8 의 전제 넷 (:852) | 넷 그대로다. 나 (같은 점을 같은 코드로 계산하면 같은 비트가 나온다 — 메모리가 모자란 것이 다른 이름의 오류나 값으로 바뀌지 않는 것까지다) 에 기대는 행이 하나 는다 — R9 의 거부다. R10 도 이미 나에 기대던 행 (7 '같은 점의 값' · '처음 아홉 점') 과 R9 의 것을 넓힌 것이라 나에 기댄다 (멈춘 평가를 세지 않는 것만은 실행기의 줄에서 나온다) | 표의 행으로 가 {{premise_a}} · 나 {{premise_b}} · 다 {{premise_c}} · 라 {{premise_d}} |

**1저자가 알아 둘 것 하나 (차단이 아니다).** 오류 없이 돌아온 행이 유한한 값을 한 번도 얻지 못하면 거의 틀림없이 실행 전체가 멈춘다 — 최적화기는 '수렴' 도 '예산' 도 아닌 끝으로 끝나고, 실행기는 그것을 분류하지 못해 구조 중지로 다룬다 (`scripts/reil_c5_pilot.py:187–194` · `scripts/reil_c4_h.py:868–872`). 첫 점이 간격을 지킨 시작점 (A0 에 32 · A1 에 64 · A2 는 모두) 은 줄로 따라갔다. 나머지 (A0 96 · A1 64) 에서도 그럴 것으로 보지만 보이지 못했다 (R6). **`util` 의 오류로 끝난 행은 멈추지 않는다** — 2026-12-08 에는 첫 평가에서 그렇게 끝난 행이 352 였고 실행은 끝까지 갔다. 그때 유한하지 않은 평가는 0 이었다. 실행기를 고칠 일은 아니라고 보고, Phase A v2 의 실행 요청서에 적을 것으로 남긴다.

## 7. 훑기 — 최적화기가 돌려주는 칸마다 원문의 관계가 더 있는가

원장 §237 이 쓰기 전에 하라고 한 것이다. 설치된 SciPy 1.17.1 의 COBYQA 를 글로만 읽었다 (실행하지 않았다). 검토자 둘이 저마다 따로 훑었고, 고친 모형을 셋째가 다시 훑었다 (R9 는 거기서 나왔다). 이 기록의 첫 초안은 넷째가 읽었다. R9 를 넣은 뒤에는 그것을 깨 보는 다섯째와 고친 초안을 읽는 여섯째를 두었다 (R10 과 R11 은 거기서 나왔다). 그 뒤로는 새로 더한 것만 좁게 보게 했다. 일곱째에서 R10 이 재평가의 칸과 아홉을 마치기 앞에 돌아온 부분 기록까지 넓어졌고, 여덟째에서 셋이 더 나왔다 — 반복 앞에 돌아올 때의 벌점 0, 그때는 끝자리가 갈리는 좌표에서도 값이 바로 그 점의 것이라는 것, 처음 아홉에서 오류 없이 지나간 점은 다시 계산해도 오류가 나지 않는다는 것이다. 나온 것은 우리가 하나씩 원문과 기록으로 다시 확인했다. **갈수록 좁은 자리에서 나왔지만, 볼 때마다 나왔다** — 이것으로 다 찾았다고 말하지 않는다.

| 칸 | 원문에서 따라 나오는 것 | v6 이 보던 것 | 처분 |
|---|---|---|---|
| `x` (돌려준 점) | 상자 안의 실수 · 축척한 좌표의 상 (`problem.py:1292–1296`) · 처음 아홉은 정해진 점 (`models.py:33–91`) · 끝자리가 갈리는 좌표 | 상자 · 처음 아홉 · −0.0 · 끝자리 | 축척한 좌표의 상인지를 보지 않았다 → **R1** |
| `x` 와 간격 제약 | 목록에 드는 차례 (`problem.py:819–873`) · 가장 좋은 점을 고르는 차례 (`:1192–1296`) | 처음 아홉과 견줌, 폭 2e-12 | 뒤에 평가한 점이 덜 어길 수 없는 경우를 놓쳤다 → **R2** · 끝자리에서만 갈리는 비교를 하나씩 따로 했다 → **R11** · 폭 → **R8** |
| `fun` | 재평가와 비트까지 같다 · 같은 점의 다른 행과 맞는다 · 간격을 지킨 점들 가운데서는 아홉의 가장 작은 값보다 크지 않다 (어긴 점끼리는 벌점이 가른다) · ρ 는 두 비 가운데 큰 것이다 · J_V · J_D · J_Vs 는 제곱근이다 | 앞의 넷 | 크기를 보지 않았다 → **R7** · 비의 넘침 → **R3** · 부분 기록이 적은 값은 견주지 않았다 → **R10** |
| `status` · `message` · `termination` | 셋이 서로 정해진다 (`main.py:1441–1479`). 돌아온 완료 행에 나올 수 있는 것은 0 · 5 · 6 뿐이다 — 다른 끝은 실행기가 분류하지 못해 실행 전체를 멈춘다 (`reil_c5_pilot.py:187–194` · `reil_c4_h.py:868–872`) | 셋의 짝 · 나올 수 없는 상태 | 더 없다 |
| `nfev` · `nit` | 상태 5 면 평가 수 2,000 · 상태 6 이면 반복 수 4,000 · `nfev` ≤ 9 + 2 · `nit` · 우리가 센 평가 수와 같다 (처음 아홉 안의 예외만 빼고) | 모두 | 더 좁은 끝이 있으나 인계 목록과 ρ 의 분모를 바꾸지 않는 값이다 → §6 의 '새로 적는 것 3' |
| `n_nonfinite` | 처음 아홉에서 유한하지 않은 것의 수와 맞는다 · 유한하지 않은 값은 모두 2^100 이 된다 (`problem.py:901–905`) | 앞의 것 | 값이 하나도 없던 행의 길이 하나인 것을 놓쳤다 → **R6** |
| `maxcv` · `success` | 간격을 지켰는지 (`main.py:1447–1449`) | 기록에 없는 칸 — 돌려준 점에서 다시 계산한다 | 폭 → **R8** |
| `x_first` | 예측한 첫 점과 비트까지 같다 | 그대로 | 더 없다 |
| 재평가가 실패한 행 | 두 라벨이 '미확인' · `label_error` 없음 · 증인이 정해진다 (`reil_c4_h.py:780–803`) | 끝자리 좌표면 나머지를 보지 않았다. 그 점에서 값을 얻었거나 처음 아홉에서 그 점을 지나간 행이 있는지도 보지 않았다 | **R5** · **R10** |
| `error` (`util` 이 낸 오류) | 처음 아홉 안에서 났으면 난 점이 정해져 있고 (둘째 평가만 빼고), 거기에는 값이 있을 수 없다 (`reil_c4_h.py:712–724` · `models.py:655–677`) | 시작점이 같은 행끼리 함께 겪는지만 | 다른 시작점의 행이 그 점의 값을 적은 것을 놓쳤다 → **R9** |
| 같은 시작점의 행끼리 | 자료 행 · 상자 · run 이 같으면 처음 아홉을 함께 평가한다 · 영역까지 같고 아홉에서 본 값이 모두 같으면 열째도 같다 | 앞의 것 | 뒤의 것은 선형대수가 비트까지 같다고 놓아야 한다 → §6 의 '새로 적는 것 1' |
| 부분 기록 | 위의 것을 그때까지의 평가 수로 | 거의 모두 | 평가 수 2,001 의 짝이 없었다 → 표 7 · 폭 → **R8** · 돌려받은 값 · 다시 계산한 값과 두 성분 · 오류가 난 점을 다른 행과 견주지 않았고, 아홉을 마치기 앞에 돌아온 것은 (그때의 벌점은 0 이다) '처음 아홉 점' 에 넣지 않았고, `util` 안에서 멈춘 평가도 마쳤을 수 있다고 봤다 → **R10** |
| 외삽 라벨의 수 (`n_out_PE` · `n_out_NE`) 의 위쪽 끝 · 오류 없이 '미확인' 인 라벨 | — | 보지 않음 | 요청서가 이미 한계로 적은 것 (끝 3 의 ② · :831) |

**우리 정상 기록도 같은 눈으로 봤다.** 정상이라고 등록한 기록에 최적화기가 낼 수 없는 행이 있으면 시험이 틀린 것을 지키게 된다. 최적화기가 제약을 재는 셈을 그대로 해서 정상 기록을 모두 다시 판정해 보니 (`possible_v6.py`), 요청서 v6 의 정상 기록 가운데 둘에 그런 행이 있었다: `rows_without_a_witness` 는 R1 이 찾은 것과 같은 좌표이고, `rows_that_came_back_in_rare_ways` 는 끝자리에서만 갈리는 두 행이다. 둘 다 고쳤다 (§5-3). 이번에 새로 쓴 정상 기록의 초안 둘에도 그런 행이 있어 고쳤고, 다른 초안 하나는 외삽 라벨의 수가 같은 점의 완료 행과 달라 고쳤다. 이 폴더의 {{normals}} 에서는 {{strict_new_odd}} 이다. 이 셈으로 찾은 것은 둘이고, 다른 까닭까지 더하면 고친 정상 기록은 {{rebuilt_normals}} 이다.

2026-12-08 의 실제 기록에 새 규칙을 대면 어긋나는 것이 {{real_wrong}} 이다: {{real}}. **이 수가 근거가 되는 것은 R1 · R7 · R9 의 거부다.** R2 · R3 · R5 · R6 · R8 · R10 · R11 과 R9 의 보류가 보는 자리는 그 실행에 나오지 않았다 — 유한하지 않은 평가 · 재평가의 오류 · 둘째 평가의 오류 · 멈춘 작업이 모두 0 이고, 간격을 가장 크게 어긴 점도 4.8e-15 였다.

## 8. 근거와 확인하지 않은 것

모두 새 폴더 (`evidence/reil_opts2_impl_correction_v6_20261230/`) 에 있다. 시스템 파이썬과 표준 라이브러리로, 커밋된 파일만 읽었다.

| 파일 (출력은 같은 이름의 `.out.txt`) | 본 것 | 나온 것 |
|---|---|---|
| `judge_model_v6.py` | 등록한 기록 모두 · 전체 크기의 정상 다섯 · 깨진 파일 {{broken}} · 더 긴 표 | 정상 {{normals}} 은 받음 {{normals_ok}} · 보류 {{normals_held}} · 거부 0. 경우 {{cases}} 는 거부 {{cases_refused}} · 보류 {{cases_held}} · 받음 0. 모두 적어 둔 답과 같다 |
| `edits_v6.py` | 옛 도구에 바꾸기를 차례로 넣는다 | 도구 여덟이 이 폴더의 바이트가 되고, 셋은 옛 것 그대로다 |
| `red_green_v6.py` | 규칙을 하나씩 넣으며 기록을 모두 다시 돌린다 | 아래 |
| `against_v6.py` | 같은 기록을 요청서 v6 의 모형과 이 모형에 넣어 견준다 | §5 의 답과 'v6 의 규칙' |
| `possible_v6.py` | 정상 기록에 최적화기가 낼 수 없는 행이 있는가 — 간격 제약을 재는 셈을 그대로 해서 (곱하고 더하는 차례 셋으로) 다시 판정한다 | 답이 달라진 기록 — 요청서 v6 의 것 {{strict_old}} 에서 {{strict_old_odd}} · 이 폴더의 것 {{strict_new}} 에서 {{strict_new_odd}} |
| `checks_table_v6.py` · `CHECKS_v6.json` | 확인마다 답 · 까닭 · 근거 줄 | 확인 {{checks}} · 표의 행 {{rows}} · 근거 줄의 토막 {{pieces}} 이 모두 그 자리에 있다 |
| `field_table_v6.py` · `FIELD_TABLE_v6.json` (출력 셋) | 칸을 하나씩 바꿈 · 실제 기록의 칸과 견줌 · 확인을 하나씩 뺌 | {{fields}} |
| `facts_v6.py` · `FACTS_v6.json` (출력 둘) | 여러 곳에 적힌 사실의 일부만 바꿈 | 일부만 바꿔 받음이 된 것 {{facts_passed}}. {{facts}} |
| `copies_v6.py` · `COPIES_v6.json` | 두 곳에 적힌 값의 한 자리만 바꿈 | {{copies}} |
| `filter_v6.py` | 최적화기가 점을 거르고 고르는 두 자리의 식과 견줌 (R2 · R11 의 자리와 R10 의 벌점 0) · 식의 조각을 하나씩 틀리게 바꿔 봄 | 나올 수 있는데 거부한 것 {{f_refused}} · 나올 수 없는데 받은 것 {{f_extra}} (시작점 {{f_starts}} · 꼴 {{f_shapes}} · 갈래 {{f_ways}} · 결과 {{f_results}}). 틀리게 바꾼 조각 {{f_pieces}} 가운데 등록한 기록이 놓친 것 {{f_missed}} (거기에 쓴 기록 {{f_records}}) |
| `random_runs_v6.py` | 무작위 정상 실행과 그 변조 | 정상 {{r_runs}} 가운데 거부 {{r_refused}} (받음 {{r_ok}} · 보류 {{r_held}}) · 변조 {{r_wrong}} 가운데 놓친 것 {{r_missed}} |
| `cases_v6.py` | 경우마다 답 · 바탕 · 바뀐 칸 | §6-1 의 표에 넣을 것 |
| `replay_v6.py` | 2026-12-08 의 실제 기록에 대 봄 | {{real}} |
| `cost_v6.py` | 오래 걸릴 시험 여섯의 시간과 기억 장치 | 아래 |

{{cost_table}}

**규칙마다 되돌려 보기 (`red_green_v6.out.txt`).** 새 기록과 기대 답만 넣고 규칙은 요청서 v6 그대로 두면 {{red_off}} 이 기대와 다르다. 규칙을 하나씩 넣으면 줄어서 마지막에 {{red_end}} 이 된다. 규칙을 넣어서 기대에서 벗어난 기록은 단계마다 {{red_strayed}} 이다.

{{steps}}

**확인을 하나씩 뺀 판정기 (`field_table_v6_checks.out.txt`).** {{leave_one}} (요청서의 :219 와 :1760 은 이 수로 읽는다). 확인 하나에 등록한 기록을 많아야 열여섯까지 대 보는 것은 요청서 v6 때와 같고, 대 보는 차례만 어긋난 확인이 적은 기록부터로 바꿨다 — 앞에서는 R5 의 새 기록들이 먼저 서서, 알아채는 기록까지 가지 못했다.

**파일의 크기와 sha256** (요청서 :112 의 줄을 대신한다):

{{pinned}}

**확인하지 않은 것.**
- **구현도 시험도 하지 않았다.** 실행기 · 판정기 v4 · 시험 파일은 아직 없다. 여기의 판정은 모두 모형의 것이다.
- 최적화기를 돌리지 않았다. R1 · R2 · R8 · R11 의 식과 R10 의 벌점 0 은 설치본의 글을 읽고 분수로 다시 계산한 것이다. 반올림의 끝 (2.0e-15) 은 우리가 손으로 센 것이고, 2^-48 은 그보다 넉넉한 2 의 거듭제곱이다.
- R6 의 '반경이 줄기만 한다' 는 소스의 줄로 따라간 것이다. 첫 점이 간격을 어긴 행도 그렇게 끝난다는 것은 줄로 보이지 못했다 (그래서 보류다).
- `util` 의 파일은 열지 않았다. R3 과 R7 이 거부가 아니라 보류인 까닭이다. R9 의 거부와 R10 은 전제 나에 기댄다 — 같은 점을 같은 코드로 계산하면 앞에서 무엇을 계산했든 같은 비트가 나오고, 메모리가 모자란 것이 다른 이름의 오류나 값으로 바뀌지 않는다는 것이다 (요청서 :852).
- **두 창은 이 규칙들을 아직 보지 않았다.** AK1 대로 구현 결과 검토에서 함께 본다. 이 기록을 쓰는 동안 우리 검토자 여덟이 따로 읽었고, 지적은 우리가 하나씩 다시 확인했다. 우리 검토자는 두 창을 대신하지 않는다.

## 9. 그대로인 것과 다음

- **그대로:** 요청서의 §4-1 – §4-6 · §4-8 · §4-9 · §4-11 (옵션 · 칸 · 실행기 · launcher · 실행기 코드의 관계) · §5 (고치는 파일의 목록) · §6-2 (:1604 의 `-B` 를 넣는 자리만 빼고) · §6-3 · §7 (단계와 한도 · 멈춤{{limit_note}} · 시작 조건은 다음 줄처럼 읽는다) · §8 (통과 조건) · 시험의 이름 수와 옵티마이저 호출의 상한. 요청서 v6 과 그 근거 폴더의 바이트.
- **AK1 (원장 §237) 의 글 전부:** "요청서 v6 에 대한 Codex 의 차단 셋은 사실로 받아들인다. 다음 판은 쓰지 않는다. 이번 한 번, 셋을 구현의 첫 단계에서 시험 먼저로 닫는 조건으로 낮춘다. 닫는 법은 정정 기록에 적고, 1저자가 그것을 본 뒤 구현 승인을 따로 정한다. 요청서 §7-1 의 시작 조건 가운데 '두 창이 이 요청서를 수용하고' 는 이번 한 번 '1저자가 정정 기록을 보고' 로 읽는다. 두 창은 구현 결과 검토에서 정정 기록과 그 구현을 함께 본다. 그 검토와 따로 받는 실행 승인 앞에는 Phase A v2 를 돌리지 않는다. §232 의 '차단' 의 뜻은 바꾸지 않는다."
- **그래서 이번 한 번 예외인 것 둘:** 요청서 §7-1 의 시작 조건과, 구현 앞에 두 창이 고친 규칙을 다시 보는 것 (규율 8). Codex 의 v6 판정은 REVISION_REQUIRED 로 남는다.
- **이 기록이 승인하지 않는 것:** 구현 · 시험 (모으기 · RED · GREEN 까지) · `emit` / `check` · 재구축 환경의 사용 · 최종 봉인 · 자료 복원 · Phase A v2 · C4-A · C4-B · REIL 원자료와 `util_LFP.py` 를 읽는 것 · COMSOL.
- **다음:** 1저자가 이 기록을 보고 구현 승인을 정한다. 그때 요청서 §12 의 AD1 · AD2 · AD3 · AD5 와, 우리 쪽에서 더한 것 (§2-2 의 R6 – R11 과 R2 의 넓힌 자리) 을 넣을지를 함께 정한다. 그 가운데 R11 은 AK2 와 다르다 — AK2 는 표 15 를 "규칙을 더하지 않고" 한계로 적는 것이었다. 빼기로 하면 §6 의 첫 줄에 적은 문장을 더한다. 승인되면 요청서 §7-1 의 M0 부터다. 구현이 끝나면 두 창이 이 기록과 구현을 함께 본다.
