[AGY 독립 리뷰] W1HHC-1222 — HOLD
요청: docs/reviews/rebuttal_w1h_hold_check_request_20261222.md

- **리뷰어 표지**: Antigravity 독립 검토 (`Codex verified` 아님) · 이번 회차 Codex 판정문 미열람 · `DEVELOPMENT_DATA_ONLY`
- **리뷰 핀**: `claude/stoic-knuth-NObVQ-backup` @ `b7f6c30391d4ab3ca211a387c5ae89ea92fac572` · 로컬 가지 `agy/review-w1hhc-1222`
- **검증 환경**: Python `3.14.10` (NumPy `2.5.4` · 공식 시험 12/12 + 독립 증거 스크립트) · Python `3.12.3` (표준 라이브러리 · 공식 시험 12/12 + `--selftest` 12/12)
- **결과 눈가림 준수**: 회수 폴더(`docs/data/suyoung_3d_wave1h_12c14c_20261217/return_420783/`, `docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/`, Wave 1F 회수 폴더) 및 기타 열람 금지 자료 0 회 열람 · 실영수증 실행 0 회(합성 입력만 사용)
- **증거 산출물**: `docs/reviews/agy_w1hhc_evidence_20261222/verify_w1hhc.py` · `docs/reviews/agy_w1hhc_evidence_20261222/verify_w1hhc_output.txt` (2회 연속 실행 바이트 동일, `rc=0`, `stderr=0 B`)

---

## 결론 및 범위

- **판정**: **HOLD** (새 P1 **2건** · P2 **2건** · P3 **1건(5세부)**)
- **HOLD 범위**: 봉인 및 실영수증 1회 실행 전 아래 P1 2건의 소폭 수정이 필요하다.
  1. **`W1HHCA-01` (P1 · Q3)**: `docs/reviews/suyoung_3d_w1h_hold_check_20261222/registration.md` §2 `MOVES` 행의 주장(*"끝 한 순간의 값으로는 문턱을 가를 수 없다"*)과 다음 후보(*"유지 구간 모든 프레임의 평균"*)가 `max - min >= 0.05`가 증명하는 범위를 넘어선다(초반 완화 후 후반 52 %–100 %가 `0.0581`로 평탄한 반례에서 주장이 거짓이 되며, 전 구간 평균 후보를 쓰면 평탄화된 정상 차이가 `0.03353 < 0.05`로 희석됨).
  2. **`W1HHCA-02` (P1 · Q4)**: `scripts/suyoung_3d_w1h_hold_check.py`에서 대조 `12c_s101`만 sha256이 고정돼 있고 정작 답을 결정하는 `s202` 양팔(`12c_s202`, `14c_s202`)과 `14c_s101`은 모두 `--root` 안의 미고정 파일(`scripts/suyoung_3d_wave1h.py` 및 회수 해시 목록)에 의존하며, 출력 JSON에 영수증 4개 및 해시 목록의 지문을 남기지 않는다. 무변경 도구와 실제 등록 문서 sha256 그대로 합성 `14c_s202`와 대응 회수 해시 목록을 넣어 세 답(`THROUGHOUT`·`MOVES`·`UNDECIDED`) 모두 `rc=0`으로 산출됨을 직접 재현했다.
- **통과 범위 (PASS)**:
  - 핵심 규칙 수학(`answer`의 전사성·단일 답·정확 `Fraction` 비교·문턱 `0.05`/`0.0081` 경계 일치), 공식 시험 12/12 (Python `3.14.10` · `3.12.3`)
  - 생산자 시계 일정 일치(12c `990`걸음 / 14c `1155`걸음, 물리 유지 시간 `990/240 = 1155/280`, 5개 기록 걸음 및 `[300/990, 1]` 매듭 합집합 `TIMES` 6점 무누락)
  - `knife(d)`의 반올림 경계 누락 0건(안전측 보수 과표시만 존재, 답 불변)
  - `try/except` 내부 모든 관문 실패 시 고정 2토큰 `TECH_ERROR <CODE>`만 출력하고 영수증 숫자 미노출

---

## Q1–Q5 검토 답

### Q1 — 한 입력에 답이 하나인가 · 문턱 옆 (`0.05` · `0.0081`) 에서 글과 도구가 같은가
- **판정**: **PASS** (P3 2세부만 존재) `[직접 재현 · 원자료 대조]`
- `docs/reviews/suyoung_3d_w1h_hold_check_20261222/registration.md` §2의 1→2→3 차례(`min(d) >= 0.05` → `THROUGHOUT`, 그 밖 `max(d) - min(d) >= 0.05` → `MOVES`, 그 밖 `UNDECIDED`)와 `scripts/suyoung_3d_w1h_hold_check.py`의 `answer(d)`(`GATE = F(1, 20)`)가 정확 분수 연산으로 1:1 일치한다 `[원자료 대조]`.
- 끝 값이 `0.0581`인 6-원소 입력 `37,768`건(경계 격자 `8^5 = 32,768`건 + `differences()`로 만든 비격자 분수 포함 무작위 `5,000`건)에서 독립 재구현과 불일치 `0`건이며 세 답이 모두 관측됐다 `[직접 재현]`.
- `knife(d)`를 활성 8개 유지 행의 극단 반올림 꼭짓점 `2^8 = 256`개 × 경계 근방 `300`세트(`76,800`회)에서 전수 대조한 결과, 실제 답이 바뀌는데 `knife(d) == False`인 누락(false negative)은 **`0`건**이다 `[직접 재현]`. 다만 `abs(lo - GATE) <= e`와 `abs(spread - GATE) <= 2*e`는 보수적 상계이므로 (i) 닫힌 상한 경계 `lo = 0.0501`(최악 `min(d') = 0.0500 >= 0.05`로 답 불변) 및 `spread = 0.0502`(최악 `spread' = 0.0500 >= 0.05`로 답 불변), (ii) 공통 매듭 `v14[4]`를 `10/17` 가중치로 공유하는 `u = 900/990`과 `u = 1` 쌍(`spread = 0.0498`일 때 실제 최대 꼭짓점 폭은 `849/17000 ≈ 0.049941 < 0.05`로 답 불변)에서 `KNIFE_EDGE`가 보수적으로 켜진다 `[직접 재현]`. `KNIFE_EDGE`는 답을 바꾸지 않는 표지이므로 안전측 거동이다.
- 사소한 코드·시험 정비점(P3, `W1HHCA-05`): `answer` docstring(L95)이 `registration section 3`으로 오기돼 있으며(실제는 `section 2`), 공식 시험 `test_every_input_has_one_answer`·`test_edges_are_exact`(L87–88, L100–105)는 6개가 아닌 5개 원소 리스트를 전달한다(대칭 `min`/`max` 함수라 수학적 오류는 없음) `[원자료 대조]`.

### Q2 — 여섯 시각이 유지의 30 % 부터 끝까지를 정말 대표하는가 (`§1` · `TIMES` · `at`)
- **판정**: **PASS** (해석 정밀화 P3 1세부) `[직접 재현 · 원자료 대조]`
- 잠긴 생산자 `scripts/suyoung_3d_am_benchmark.py`의 `compute_3way_physical_clock_schedule`과 `hold_servo` 루프(L4942–4980)를 `WAVE1G_COMMON_SPEC`으로 직접 실행해 확인했다: 12c는 `nx = 240`, `hold_steps_eff = 990`, 기록 걸음 `[20, 300, 600, 900, 990]`(마지막 창 `10`걸음), 14c는 `nx = 280`, `hold_steps_eff = 1155`, 기록 걸음 `[20, 300, 600, 900, 1155]`(마지막 창 `15`걸음)이며, 물리 유지 시간 비는 대수적으로 정확히 일치한다(`990/240 = 1155/280 = 33/8`, `float64` 상대차 `1.268e-16`) `[직접 재현 · 원자료 대조]`.
- 구간 `[300/990, 1]`에서 12c 매듭과 14c 매듭의 합집합은 정확히 `TIMES = (300/990, 600/1155, 600/990, 900/1155, 900/990, 1)` 6점이다. 인접 두 시각 사이에서 `d(u) = f_14(u) - f_12(u)`는 일차함수이므로, 5개 저장 행의 직선 보간 곡선 위에서 `[300/990, 1]` 구간의 꺾이는 곳 누락은 `0`건이다 `[직접 재현]`.
- 다만 해석상 세 가지 정확성 주석(P3, `W1HHCA-05`)을 명시해 두는 것이 좋다 `[직접 재현 · 원자료 대조]`:
  1. 실제 구간 시작점은 `30.0 %`가 아니라 `300/990 = 10/33 ≈ 30.3030 %`이다.
  2. §1 L20은 *"처음 30 % 는 보지 않는다"*고 적었으나, `u = 300/990`에서 14c 값 `at(v14, 14, 300/990)`은 **14c의 `step 300` 행(`u = 25.97 %`, 처음 30 % 안)에 `5/6`(83.3 %) 가중치**, `step 600` 행에 `1/6` 가중치를 주어 보간한다(가중치가 정확히 `0`인 행은 양쪽 격자의 `step 20` 행뿐이다).
  3. 각 행은 20걸음(마지막은 12c `10`·14c `15`걸음) 평균을 창 끝 걸음으로 표기하므로 창 중앙 대비 지연이 12c `0.9596 %`(끝 `0.4545 %`), 14c `0.8225 %`(끝 `0.6061 %`)이며 두 격자 간 상대 위상차는 `0.14–0.15 %p`로 프레임 간격(26–30 %p) 대비 미미하다. 프레임 사이 비기록 구간의 빠른 변동이 보이지 않는 한계는 §6 L58에 이미 정직하게 적혀 있다.

### Q3 — 답마다의 '말하는 것' 이 재료보다 센가 (특히 `THROUGHOUT` · `MOVES` · 후보 칸)
- **판정**: **HOLD (`W1HHCA-01`, P1)** `[직접 재현 · 원자료 대조]`
- **`MOVES` (P1 · `W1HHCA-01`)**: `docs/reviews/suyoung_3d_w1h_hold_check_20261222/registration.md` §2 L29의 *"끝 한 순간의 값으로는 문턱을 가를 수 없다"*는 주장은 `max(d) - min(d) >= 0.05`가 입증하는 바보다 세다.
  - **반례 A (초반 완화 뒤 후반 평탄화)**: `v12 = [5300]*5`, `v14 = [5300, 5200, 5881, 5881, 5881]`이면 6시각 차이는 `d = [0.00135, 0.0581, 0.0581, 0.0581, 0.0581, 0.0581]`이고 답은 **`MOVES`**(`knife=False`)다. 그러나 유지 52 %부터 100 %까지 후반 전체 4시각이 `0.0581`로 완전히 평탄해 끝 값이 안정 상태를 대표한다 `[직접 재현]`.
  - **반례 B (후반 1회 영구 접촉 재배열)**: `v12 = [5300]*5`, `v14 = [5300, 5300, 5300, 5300, 5881]`이면 `d = [0, 0, 0, 0, 0.03418, 0.0581]`로 답이 **`MOVES`**다. §2 L29 '말하지 않는 것'과 §6 L59가 스스로 인정하듯 `MOVES`는 무작위 요동과 후반 1회 접촉 변화를 가를 수 없는데, 실제 후반 1회 재배열로 최종 압밀 상태가 바뀐 경우라면 끝 값이 무효라고 단정할 수 없다 `[직접 재현 · 원자료 대조]`.
  - **후보 칸 문제**: 같은 행의 후보 *"다음 등록의 판독을 유지 구간 **모든 프레임의 평균**으로 바꿀지"*를 반례 A에 적용하면, 초반 미완화 과도 구간이 섞여 전 구간 적분 평균이 **`0.03353`**, 5프레임 단순 평균이 **`0.03286`**으로 문턱 `0.05` 아래로 내려가 정상화 뒤의 실제 차이를 가릴 수 있다 `[직접 재현]`.
- **`THROUGHOUT` (P3 · `W1HHCA-05`)**: 6시각 중 동시 기록은 `u = 1` 하나뿐이고 나머지 5시각은 한 격자의 기록과 다른 격자의 직선 보간을 비교하므로, *"읽은 모든 시각에"*보다 *"직선 보간으로 맞춘 여섯 시각마다"*가 정확하다. 후보의 `'이 격자에서 미수렴'` 표현도 W1H README의 봉인 문구(*"12c ↔ 14c 에서 s202 의 Δf_AM 이 0.0581 로 문턱 0.05 를 넘었다"*)에 맞춰 단일 시드·단일 쌍 범위로 좁히는 편이 안전하다 `[원자료 대조]`.
- **`UNDECIDED`**: *"위 둘 어느 쪽도 아니다"* / *"진단을 닫는다"*는 재료 범위에 정확히 부합한다 `[원자료 대조]`.

### Q4 — 관문 (지문 · 걸음 · 끝 값 · 4 자리) 구멍 및 오류 문구 숫자 누출
- **판정**: **HOLD (`W1HHCA-02`, P1 · `W1HHCA-03`, P2 · `W1HHCA-04`, P2)** · **오류 문구 영수증 숫자 누출 = 0건 (PASS)** `[직접 재현 · 원자료 대조]`
- **지문 관문 구멍 (`W1HHCA-02`, P1)**: `ARMS`(L29–34)에서 대조 `12c_s101`만 64자리 sha256이 코드에 고정돼 있고, 답을 결정하는 `12c_s202`는 미고정 `scripts/suyoung_3d_wave1h.py`(`@W1H_PIN`), `14c_s101`·`14c_s202`는 미고정 회수 해시 목록(`docs/data/suyoung_3d_wave1h_12c14c_20261217/return_420783/SHA256SUMS.txt`)에서 읽는다. 게다가 출력 JSON(L176–179)에는 `registration_sha256`과 `tool_sha256`만 적히고 4개 영수증 및 회수 해시 목록의 sha256은 전혀 남지 않는다. 실제 등록 문서 sha256(`bdec9ba0ebd842d9ac90605da09bb8774306383d7036b1b0d65bb90b9aef03df`)과 무변경 도구로 합성 `14c_s202`와 대응 해시 목록만 바꾼 합성 루트를 넣으면 `THROUGHOUT`·`MOVES`·`UNDECIDED` 세 답 모두 `rc=0`으로 통과하며 출력 JSON에 입력 해시 흔적이 남지 않음을 직접 재현했다 `[직접 재현]`. (`12c_s202`의 지문 `57e6301db798d4d873a07d51fbd9fa628b58f12446119572ba264f14248d66eb`은 이미 `scripts/suyoung_3d_wave1h.py` L254에 공개돼 있어 미고정으로 둘 이유가 없고, 회수 해시 목록 역시 내용 열람 없이 `sha256sum`으로 봉인 핀을 받을 수 있다 `[원자료 대조]`.)
- **출력 폴더 예외 처리 누락 (`W1HHCA-03`, P2)**: L165 `a.out.exists()`는 POSIX의 깨진 심볼릭 링크에서 `False`를 반환하고, L175–180 `a.out.mkdir(parents=True)`·`write_text(...)`가 `try/except` 밖에 있어 깨진 심볼릭 링크(`FileExistsError`)나 파일 하위 경로(`NotADirectoryError`)에서 `TECH_ERROR OUT_FOLDER`(rc=2) 대신 미처리 예외 traceback(`rc=1`)과 OS 경로가 출력된다. 다만 영수증 숫자는 L181 이전이라 `stdout`이 비어 누출되지 않는다 `[직접 재현]`.
- **보조 스키마 관문 구멍 (`W1HHCA-04`, P2)**: `_strict`·`digits`·`hold_rows`(L42–77)는 (i) `parse_constant`만 막아 비유지 칸의 `1e400`(`float('inf')`)을 통과시키고(§3 *"JSON 의 … 비유한"*과 불일치), (ii) `json.loads`가 먼저 `float64`로 반올림하므로 24자리 소수 토큰 `0.588100000000000000000001`이 4자리 검사를 통과하며, (iii) `cells_per_d_se=14.0`, `seed=202.0`, `steps_hold=1155.0`, `steps_load=-19`, `step=True`(`True - (-19) == 20`), `float` 걸음, 비사전 `trace` 잡음, `abort_nonfinite_load` 행, `nonfinite_count=999`, `verdict="ABORTED_NONFINITE"`를 한 영수증에 모두 넣어도 `rc=0`으로 통과한다 `[직접 재현]`.
- **오류 문구 숫자 누출 검사**: `try/except` 내부 모든 관문 실패와 잘못된 `--registration-sha256` CLI 실행(`python -I -B`)은 고정 2토큰 `TECH_ERROR <CODE>`만 출력하고 `stderr = 0 B`, `--out` 미생성을 확인했다 `[직접 재현]`.

### Q5 — §4 의 '알던 것' 기록이 충분한가
- **판정**: **PASS (대체로 충실 · 보강 권고 P3 `W1HHCA-05`)** `[원자료 대조 · 추론]`
- 공개 끝 값 넷·격자 사다리 차·코드 행 걸음·문턱 `0.05`의 기지 사실, 이번 등록·도구 작성 중 영수증 미열람, 12-14·12-17 본 세션의 과거 영수증 열람 이력과 유지 행 확인 여부 `[미확인]` 경고, 진단 v2 규칙 단순화 사유까지 정직하게 기록돼 있다 `[원자료 대조]`.
- 다만 `docs/data/suyoung_3d_wave1h_12c14c_20261217/README.md` §2–§3에 이미 공개된 (i) 12-17 금지 문구(`CL-33`) 확인 때 `14c s202` 영수증의 `trace[133].max_vam_over_vw` 칸을 직접 확인한 이력, (ii) `p_top_hold_last25` 최대 편차(`5.91 %`) 및 `10c` 끝 값(`0.5318`) 기지 사실, (iii) `SCIENTIFIC_HOLD` 관측 뒤 `s202`를 표적·`s101`을 대조로 고른 사후 눈가림 확인 지위를 한 줄 보강하면 완벽하다 `[원자료 대조 · 추론]`.

---

## 새 지적 목록

| 번호 | 등급 | 위치 | 요약 | 근거 표지 |
|---|---|---|---|---|
| `W1HHCA-01` | **P1** | `docs/reviews/suyoung_3d_w1h_hold_check_20261222/registration.md` §2 L29 | `MOVES` 주장(*"끝 한 순간의 값으로는 문턱을 가를 수 없다"*) 및 후보(*"모든 프레임의 평균"*)가 초반 완화·후반 평탄화 및 후반 1회 접촉 변화 반례에서 재료보다 셈 | `[직접 재현 · 원자료 대조]` |
| `W1HHCA-02` | **P1** | `scripts/suyoung_3d_w1h_hold_check.py` L29–34, L127–147, L176–180 | `s202` 양팔(`12c_s202`, `14c_s202`)과 `14c_s101`의 지문 출처가 미고정이고 출력 JSON에 입력 해시가 없어 무변경 도구+동일 `registration_sha256`으로 세 답 모두 위조 가능 | `[직접 재현 · 원자료 대조]` |
| `W1HHCA-03` | **P2** | `scripts/suyoung_3d_w1h_hold_check.py` L165, L175–180 | `--out`이 깨진 심볼릭 링크 또는 파일 하위 경로이면 `try/except` 밖 `mkdir`에서 미처리 예외(`FileExistsError`/`NotADirectoryError`) 발생(숫자 미노출이나 `TECH_ERROR` 규약 이탈 및 경로 노출) | `[직접 재현]` |
| `W1HHCA-04` | **P2** | `scripts/suyoung_3d_w1h_hold_check.py` L42–77 | 비유지 칸 `1e400`(`inf`), 24자리 소수 토큰(`0.588100000000000000000001`), `float`/`bool` 걸음(`steps_load=-19`, `step=True`), 비사전 `trace` 잡음, `nonfinite_count=999`·`ABORTED_NONFINITE`가 `rc=0` 통과 | `[직접 재현]` |
| `W1HHCA-05` | **P3** | `docs/reviews/suyoung_3d_w1h_hold_check_20261222/registration.md` §1·§2·§4 · `scripts/suyoung_3d_w1h_hold_check.py` L95 · `scripts/test_suyoung_3d_w1h_hold_check.py` L87–105 | docstring `section 3` 오기, 5-원소 시험 입력, §1 `30.30%`·14c `step 300`(`5/6` 가중치) 명시, `THROUGHOUT` 직선 보간·후보 문구 정밀화, §4 `trace[133]`·사후 지위 보강, `knife` 보수 과표시 주석 | `[직접 재현 · 원자료 대조]` |

### `W1HHCA-01` (P1 · Q3) 상세
- **반례**:
  - 반례 A(초반 완화 후 후반 52 %–100 % 평탄): `v12 = [5300, 5300, 5300, 5300, 5300]`, `v14 = [5300, 5200, 5881, 5881, 5881]` → `d = [0.00135, 0.0581, 0.0581, 0.0581, 0.0581, 0.0581]`.
  - 반례 B(후반 1회 재배열): `v12 = [5300]*5`, `v14 = [5300, 5300, 5300, 5300, 5881]` → `d = [0.0, 0.0, 0.0, 0.0, 0.03418, 0.0581]`.
- **재현 명령**: `python -B docs/reviews/agy_w1hhc_evidence_20261222/verify_w1hhc.py` (`[4] Q3_W1HHCA01_MOVES_COUNTEREXAMPLES`)
- **기대와 실제**:
  - 기대: `MOVES`의 '말하는 것'은 `max(d) - min(d) >= 0.05`가 입증하는 범위(유지 중 문턱 이상 변화로 끝 값 하나만으로는 정상 상태 여부를 가르기 어려움)에 머물고, 다음 후보는 초반 미완화 구간을 섞지 않아야 한다.
  - 실제: 반례 A·B 모두 `answer = MOVES`, `knife = False`를 반환하지만, 등록 §2 L29는 *"끝 한 순간의 값으로는 문턱을 가를 수 없다"*고 단정하며, 전 구간 평균 후보를 반례 A에 적용하면 `mean_full_hold_integral = 0.03353`(`mean_5frames = 0.03286`)으로 평탄 구간 `0.0581`을 문턱 아래로 끌어내린다.
- **권고 수정 (봉인 전 2줄)**:
  - `말하는 것`: *"유지의 30 % 이후 두 격자 차이가 문턱(0.05) 이상 변했다 — 끝 값 하나만으로는 유지 중 안정 상태인지 과도·요동인지 가를 수 없다"*
  - `다음 후보`: *"다음 등록에서 유지 후반부 창 평균(예: `hold_last25`) 또는 전 프레임 시계열을 함께 보는 판독을 검토할지 (프레임마다 기록이 필요하다)"*

### `W1HHCA-02` (P1 · Q4) 상세
- **반례**: 무변경 `scripts/suyoung_3d_w1h_hold_check.py`와 실제 등록 문서 sha256(`bdec9ba0ebd842d9ac90605da09bb8774306383d7036b1b0d65bb90b9aef03df`)을 그대로 두고, `--root` 아래 미고정 회수 해시 목록과 `14c_s202` 합성 영수증(및 `scripts/suyoung_3d_wave1h.py`의 `202` 핀)을 맞추면 `c14s202 = [5881]*4` → `THROUGHOUT`, `[5300]*4` → `MOVES`, `[5600]*4` → `UNDECIDED`가 모두 `rc=0`으로 통과한다.
- **재현 명령**: `python -B docs/reviews/agy_w1hhc_evidence_20261222/verify_w1hhc.py` (`[5] Q4_GATES_AND_LEAKAGE`, `W1HHCA-02_forge_*`)
- **기대와 실제**:
  - 기대: 답을 결정하는 `s202` 영수증 지문 출처가 도구 상수 또는 봉인 CLI 인자로 고정되고, 출력 JSON에 실제 검증한 4개 영수증 및 회수 해시 목록의 sha256이 기록돼야 한다.
  - 실제: `ARMS_pins`는 `12c_s101=HARDCODED_64HEX`, `12c_s202='@W1H_PIN'`, `14c_s101=None`, `14c_s202=None`이며, 세 위조 실행 모두 `rc=0`, `reg_sha_eq_real=True`, `extra_sha_keys=[]`로 통과한다.
- **권고 수정**:
  1. `ARMS[12, 202]`에 이미 공개된 `57e6301db798d4d873a07d51fbd9fa628b58f12446119572ba264f14248d66eb`을 직접 고정한다(또는 `scripts/suyoung_3d_wave1h.py` sha256을 고정 검증).
  2. `--return-sums-sha256` 필수 인자를 추가해 실행 시 `docs/data/suyoung_3d_wave1h_12c14c_20261217/return_420783/SHA256SUMS.txt`의 sha256을 대조한다(회수 영수증 내용을 열지 않고 `sha256sum`만으로 봉인 가능).
  3. 출력 JSON에 `return_sums_sha256`과 `receipt_sha256`(4개 팔 전부)을 기록한다.

### `W1HHCA-03` (P2 · Q4) 상세
- **반례**: `--out`이 깨진 심볼릭 링크(`dangling_out -> nonexistent_target`)이거나 일반 파일 아래 경로(`file_blocker/sub`).
- **재현 명령**: `python -B docs/reviews/agy_w1hhc_evidence_20261222/verify_w1hhc.py` (`W1HHCA-03_*`)
- **기대와 실제**: 기대 = `rc=2` 및 `TECH_ERROR OUT_FOLDER` / 실제 = `try/except` 밖 L175에서 미처리 `FileExistsError` / `NotADirectoryError` 발생(`stdout_empty=True`, 영수증 숫자는 미노출).
- **권고 수정**: L165에 `a.out.is_symlink()` 검사를 추가하고 L175–180의 디렉터리 생성·파일 기록을 `try/except` 안으로 옮긴다.

### `W1HHCA-04` (P2 · Q4) 상세
- **반례**: 비유지 칸에 `1e400`, 유지 칸에 24자리 소수 토큰 `0.588100000000000000000001`, `cells_per_d_se=14.0`, `seed=202.0`, `steps_hold=1155.0`, `steps_load=-19`, `step=True`, 비사전 `trace` 항목, `abort_nonfinite_load` 행, `nonfinite_count=999`, `verdict="ABORTED_NONFINITE"`를 동시에 넣은 합성 `14c_s202` 영수증.
- **재현 명령**: `python -B docs/reviews/agy_w1hhc_evidence_20261222/verify_w1hhc.py` (`W1HHCA-04_compound_schema_bypass`)
- **기대와 실제**: 기대 = `rc=2` 및 `TECH_ERROR RECEIPT_JSON`/`ROW_VALUE`/`ARM_IDENTITY`/`HOLD_STEPS`/`ROW_STEPS` / 실제 = `rc=0`, `'ANSWER MOVES tags=none'`.
- **권고 수정**: `_strict`에서 `parse_float=Decimal`로 비유한(`1e400`) 및 4자리 초과 소수 토큰을 원천 차단하고, `hold_rows`에서 `type(x) is int` 및 `steps_load > 0`, `isinstance(trace, list)` 및 전 원소 `dict`, `nonfinite_count == 0`을 확인한다.

### `W1HHCA-05` (P3 · Q1/Q2/Q3/Q5) 요약
1. `scripts/suyoung_3d_w1h_hold_check.py` L95 docstring `registration section 3` → `section 2`; `scripts/test_suyoung_3d_w1h_hold_check.py` L87–105의 5-원소 벡터를 6-원소로 맞추면 가독성 향상.
2. 등록 문서 §1 L19–20에 시작 시각 `300/990 ≈ 30.30 %`와 `u = 300/990`에서 14c `step 300`(`25.97 %`)이 `5/6` 가중치로 기여함을 한 줄 명시.
3. 등록 문서 §2 L28 `THROUGHOUT`에 *"직선 보간으로 맞춘 여섯 시각마다"* 명시 및 후보 `'이 격자에서 미수렴'`을 단일 시드·단일 쌍 표현으로 완화.
4. 등록 문서 §4에 12-17 `CL-33` 확인 시 `14c s202` 영수증 `trace[133]` 확인 이력(W1H README §3), `p_top_hold_last25`·`10c` 끝 값 기지 사실, 사후 눈가림 확인 지위를 한 줄 보강.
5. 등록 문서 §2 L33 `KNIFE_EDGE`에 보수적 상계(반올림 누락 `0`, 경계에서 보수적 켜짐 가능)임을 짧은 괄호 주석으로 명시.

---

## 돌린 명령

| 명령 | 환경 | 결과 | 근거 표지 |
|---|---|---|---|
| `python -B scripts/test_suyoung_3d_w1h_hold_check.py -v` | Python `3.14.10` | `Ran 12 tests ... OK` | `[직접 재현]` |
| `python -B scripts/suyoung_3d_w1h_hold_check.py --selftest` | Python `3.14.10` | `Ran 12 tests ... OK` | `[직접 재현]` |
| `python3 -B scripts/test_suyoung_3d_w1h_hold_check.py -v` | Python `3.12.3` | `Ran 12 tests ... OK` | `[직접 재현]` |
| `python3 -B scripts/suyoung_3d_w1h_hold_check.py --selftest` | Python `3.12.3` | `Ran 12 tests ... OK` | `[직접 재현]` |
| `python -B docs/reviews/agy_w1hhc_evidence_20261222/verify_w1hhc.py` (2회 연속) | Python `3.14.10` (NumPy `2.5.4`) | `RUN1 == RUN2`, `rc=0`, `stderr=0 B`, `W1HHC-1222_EVIDENCE_OK` | `[직접 재현]` |
| `python -B scripts/check_doc_refs.py` (`scan_text` 3개 신규 파일) | Python `3.14.10` | 5개 버킷 모두 `0`건 | `[직접 재현]` |
