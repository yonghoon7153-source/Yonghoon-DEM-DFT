[AGY 독립 리뷰] W1E-S0-1209 — GO
요청: docs/reviews/agy_w1e_s0_request_20261209.md
독립성 한정: 단계 0 설계는 agy W1E-HOLD-1208 지적(W1EH-P101·P102·Q13)을 바탕으로 했고, hit2 실행 Python은 agy가 쓰던 venv(Python 3.14.4 · numpy 2.5.5)임 — 도구·생산자 바이트는 등록 SHA-256으로 고정됨(원장 표지 agy · Codex verified 아님).

## 1. 결론과 범위

- **판정**: **GO** — 새 **P1 0건** · **P2 2건** · **P3 2건** (`HOLD` 기준 = 보고 숫자 · 기술 관문 통과 · 길 규칙 행을 바꾸는 새 P1 만; P2 · P3 는 알려진 한계 및 문서 · 도구 보강 권고로 남김).
- **1저자 길 `(ii)` 결정(`66c2349de`)에 닿는 사항 한 줄**: **길 `(ii)` 결정을 바꿀 만한 결함은 없다** — 모든 기술 관문이 실제로 통과했고, 모든 보고 숫자와 행 4(`ROUTE_I_OR_II_FIRST_AUTHOR`)가 독립 재현되며, ④ 역순 · Shapley 분해에서도 행 4 와 동역학 몫(`−0.3008`) 우세가 그대로 유지된다 (`[직접 재현 · 원자료 대조]`).
- **범위 및 리뷰 핀**: `claude/stoic-knuth-NObVQ-backup` @ `d295f1465c0c2bf05cffea8fdf938c76c4943286` · 대상 = `docs/data/suyoung_3d_wave1e_stage0_20261209/` (`README.md`, `labpc/stage0_labpc_receipt.json`, `ibb/stage0_ibb_receipt.json`, `stage0_report.json`) + `stage0_registration_20261208.md` + `plan_after_hold_v2_20261208.md` + `scripts/suyoung_3d_wave1e_stage0.py` + `scripts/suyoung_3d_am_benchmark.py`(읽기) + Wave 1E 원 회수 `docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/` (`out/*.json`, `eval_all_399839.json`).
- **추론 강도**: `xhigh` (1저자 지정).
- **숫자 독립성 원칙**: `scripts/suyoung_3d_wave1e_stage0.py` 를 **import 하지 않고** 두 영수증의 `results[]` 와 Wave 1E 원 회수 `return_399839/out/*.json` · `eval_all_399839.json` 에서 직접 작성한 `docs/reviews/agy_w1e_s0_evidence_20261209/verify_w1e_s0.py` 로 `ARMS` 표 재구성 · C0 8/8 · 몫 나눔 · `tau2_by_rule` · `pairs` · `c1` · `seeds` · `mu00` · `3-level` 을 전부 독립 재산출했고, 별도로 CLI `REPORT` 를 재실행해 `stage0_report.json` 바이트 동일성을 확인했다 (`[직접 재현]`).

### 값 열람 및 안전 경계 기록
- **열람**: 위 대상 파일 및 `docs/reviews/findings.json`(원장 대조), `git diff` / `git show` 이력.
- **미열람 · 미실행**: Rint σ (`verdict_results.json`), 타 리뷰어 판정문, 리포 밖 `npz` 8개(`RUN` 미재실행), 원격 서버(`kgy` · `gabia` · `ibb` · `hit2`) 접속 및 잡 발사 · 취소 0회.

---

## 2. 새 P1 · P2 · P3 목록

> `HOLD` 기준: 보고 숫자나 판정(기술 관문 통과 · 길 규칙 행)을 바꾸는 새 P1 만. 아래 P2 2건 · P3 2건은 실제 영수증 2건과 `stage0_report.json` 의 수치 · 관문 · 행 4 를 바꾸지 않아 알려진 한계로 기록한다.

| ID | 등급 | 요약 | 근거 표지 |
|---|---|---|---|
| `W1E-S0-P2-01` | **P2** | `derive_report()` (`scripts/suyoung_3d_wave1e_stage0.py:770-837`) 가 6개 무결성 거부 검사(`TEST_ONLY_NOT_STAGE0`/`registry_overridden`, 양측 동일 변조 `tool_sha256`, `case_plan_sha256`, `producer_sha256`, `inputs[].sha256_after`, `derived` 재계산)를 누락 — 변조 입력 6/6 이 `rc=0, status=OK` 통과 | `[직접 재현]` (`V6`) |
| `W1E-S0-P2-02` | **P2** | `README.md:43-46` 이 `(x, y)` 복셀화 몫 `+0.0722` 를 무조건 `"반대 부호"`, 창 몫을 `0.477` 로 기술하나 ④ 역순 분해(1칸 굴림 동치 가정)에서는 `(x, y)` 몫이 `−0.0672` (같은 부호)로 뒤집히고 창 몫이 `0.158` 로 축소(순수 ④ `창×xy` 상호작용 `−0.1394`) — 순서 의존성 미표기 | `[직접 재현 · 추론]` (`V4`) |
| `W1E-S0-P3-01` | **P3** | `_write_json_atomic()` (`scripts/suyoung_3d_wave1e_stage0.py:250`) 의 `newline="\n"` 누락으로 Windows 에서 `REPORT` 실행 시 CRLF 602줄 생성(SHA-256 `d6f27b1c...` ≠ Linux/커밋 `a0a7a84a...`; Linux 및 LF 정규화 시 바이트 동일) | `[직접 재현]` (`V1`) |
| `W1E-S0-P3-02` | **P3** | `README.md` 소소한 표기 정밀화 3건: L48 `창 몫 < ½` (정확히는 `\|창 몫\| / \|Δ_total\| < ½`), L28 `최대 RSS 7.8 GB` (self `7.84 GB`, C4 자식 `7.86 GB`), L29 `C0 ↔ C4 --r-gb 0 4/4 같음` (`ANZ_EXTRA_KEYS` 4키 제외 정규 JSON 일치) | `[원자료 대조]` (`V3`) |

### `W1E-S0-P2-01` — `derive_report()` 의 영수증 무결성 거부 누락 및 `derived` 무재계산 신뢰
- **위치**: `scripts/suyoung_3d_wave1e_stage0.py:26-27, 770-837`
- **반례**: 실제 `stage0_labpc_receipt.json` · `stage0_ibb_receipt.json` 사본에 아래 6가지 변조를 각각 가해 `REPORT` CLI 를 실행하면 **6/6 모두 `rc=0, status="OK", refusal=[]`** 로 수락된다:
  1. `label = "TEST_ONLY_NOT_STAGE0"`, `registry_overridden = True` (`registry_sha256` 은 `ARMS` 와 동일) — 도구 머리 주석 L26–27 (*"labels the receipt TEST_ONLY_NOT_STAGE0 and REPORT refuses such receipts"*)과 모순.
  2. 양쪽 영수증 `tool_sha256` 을 모두 실행 도구와 다른 `"0"*64` 로 변경 (`lab.tool_sha256 != ibb.tool_sha256` 만 비교하고 실행 중인 도구 자체의 `sha256_file(__file__)` 과 비교하지 않음).
  3. `case_plan_sha256` 을 `"f"*64` 로 변경(미검사).
  4. `producer_sha256["suyoung_3d_am_benchmark.py"]` 를 `"a"*64` 로 변경하되 `producer_ok = True` 유지(불리언만 신뢰).
  5. `inputs[0]["sha256_after"]` 를 `"b"*64` 로 변경(입력 4/4 해시 전후 일치 미검사).
  6. `lab["derived"]["shares"]` 를 `route_label = "ROUTE_II_LEAN"`, `window_share = -0.9999` 로 변조하되 `results[]` 는 그대로 둠(`derive_report` 가 `results[]` 에서 재계산하지 않고 `derived` 를 그대로 복사).
- **재현 명령**: `python3 docs/reviews/agy_w1e_s0_evidence_20261209/verify_w1e_s0.py` (`[V6]`)
- **기대값 vs 실제값**: 기대 = 6건 모두 `rc=2, status="REFUSED"`; 실제 = 6건 모두 `rc=0, status="OK", refusal=[]` (`[직접 재현]`).
- **P2 판정 사유**: 실제 커밋된 두 영수증에서는 위 6항목이 모두 정상(`registry_overridden=False`, `tool_sha256` 일치, `case_plan_sha256` 일치, `producer_sha256 == PRODUCER_SHA256`, `inputs` 8/8 `sha256 == sha256_expected == sha256_after`)이고, `results[]` 로부터의 독립 재계산이 `derived` 와 100% 일치해 이번 `stage0_report.json` 의 숫자 · 판정에 영향이 없다.

### `W1E-S0-P2-02` — `README.md` L43–46 몫 나눔 해석의 순서 의존성 미표기
- **위치**: `docs/data/suyoung_3d_wave1e_stage0_20261209/README.md:43-46`
- **반례**: `stage0_report.json` 에 이미 있는 ④ 의 `C1` `(0.5, 0.5)` 값(`T4x = 6.9506`)을 사용해(④ 에 대한 1칸 굴림 동치 `(-0.5, -0.5) ≡ (+0.5, +0.5)` 가정 명시 — C1R 은 ① 에서만 실측) ④ 에서 **(x, y) 위상을 먼저 맞추고 z 창을 나중에 맞추는 역순(순서 B)** 으로 분해하면:
  - `(x, y)` 복셀화 몫: `+0.0722` (순서 A, 반대 부호) → **`−0.0672`** (순서 B, `Δ_total` 과 **같은 부호**!)
  - 창 몫: `−0.2085` (`47.7%`, 순서 A) → **`−0.0691`** (`15.8%`, 순서 B; Shapley 평균 `−0.1388` `31.8%`, ① 확인 값 `−0.0094` `2.2%`)
  - 순수 ④ 내부 2원 `(창 × xy)` 상호작용: `win_A − win_B = −0.1394` (`|Δ_total|` 의 `31.9%`, 단일 단계 `xy` 몫의 약 2배)
  - 반면 **동역학 몫 `−0.3008` (`68.8%`)** 과 **길 규칙 행 4 (`ROUTE_I_OR_II_FIRST_AUTHOR`)** 는 순서 A · 순서 B · Shapley 모두에서 불변이다.
- **재현 명령**: `python3 docs/reviews/agy_w1e_s0_evidence_20261209/verify_w1e_s0.py` (`[V4]`)
- **기대값 vs 실제값**: 기대 = L43–46 에 `창 몫 0.477` 과 `(x, y) 몫 +0.0722 (반대 부호)` 가 등록 순서(`창 → xy`) 특이적이며 큰 `창×xy` (`−0.1394`) 및 `창×팔` (`−0.1991`) 상호작용이 있음을 명시(동역학 몫 `−0.3008` 우세만 순서 불변); 실제 = L44 에 무조건 `"반대 부호"`, L46 에 상호작용을 `"보고만"` 으로만 축약 (`[직접 재현 · 원자료 대조]`).
- **P2 판정 사유**: 등록 §6 의 고정 공식(순서 A) 숫자 · 행 4 제안 · 1저자 길 `(ii)` 결정은 어느 순서에서도 바뀌지 않는다.

### `W1E-S0-P3-01` — `_write_json_atomic` 의 `newline="\n"` 누락 (Windows CRLF)
- **위치**: `scripts/suyoung_3d_wave1e_stage0.py:250`
- **반례**: `tmp.write_text(..., encoding="utf-8")` 에 `newline="\n"` 이 없어 Windows 에서 `REPORT` CLI 를 실행하면 602줄이 `\r\n` 으로 저장돼 SHA-256 이 `d6f27b1c309e9c4c34e7947e693cb3de755a17255f657b5823f194863fa97eeb` 가 된다. Linux/WSL 실행 및 `\r\n → \n` 정규화 시 커밋된 `stage0_report.json` (`a0a7a84a0dc57891adfc6d8bb303ba85a2ff7b11f9a071b82758ca8120e4d16e`) 과 100% 바이트 일치한다.
- **재현 명령**: `python3 docs/reviews/agy_w1e_s0_evidence_20261209/verify_w1e_s0.py` (`[V1]`) + Linux/Windows `REPORT` 실행 (`[직접 재현]`).

### `W1E-S0-P3-02` — `README.md` 소소한 표기 정밀화 3건
- **위치**: `docs/data/suyoung_3d_wave1e_stage0_20261209/README.md:28, 29, 48`
- **반례**: (a) L48 `창 몫 < ½` 는 엄밀히 `|창 몫| / |Δ_total| < ½` (`0.477 < 0.5`; `창 몫` 자체는 `−0.2085`); (b) L28 `최대 RSS 7.8 GB` 는 `peak_rss_mb_self = 7838.7 MB` (`7.84 GB`) 기준이며 C4 자식 프로세스 최대 RSS 는 `7856.8 MB` (`7.86 GB` · `7.67 GiB`); (c) L29 `C0 ↔ C4 --r-gb 0 4/4 같음` 은 CLI 전용 메타 4키(`state_loaded`, `grid_origin_shift_dx`, `pack_sha256`, `am_model`)를 제외한 정규 JSON 일치이다 (`[원자료 대조]`).

---

## 3. 독립 숫자 교차검증 표 (Q1 · Q4 · Q6 · Q7)

- **방법**: `docs/reviews/agy_w1e_s0_evidence_20261209/verify_w1e_s0.py` (`suyoung_3d_wave1e_stage0.py` 미import · 두 영수증 `results[]` + `return_399839/out/*.json` + `eval_all_399839.json` 에서 독립 재계산 · `[직접 재현]`).
- **허용폭**: `Decimal` 정확 산술 및 JSON 반올림 저장 칸 = **차이 `0`**; `README.md` 반올림 보고치 = 표시 끝자리 **`±0.5 ULP`**.

### 3-1. 몫 나눔 항등식 · 확인 값 · 상호작용 · 순서 민감도 (① ↔ ④ · τ²)

| 칸 | 우리 값 (`stage0_report.json` / `README`) | 네 값 (`verify_w1e_s0.py`) | 차이 | 허용폭 | 판정 |
|---|---|---|---|---|---|
| `T1` (`C0__8c_s101`, `[4.00, 90.00]`) | `7.3205` | `7.3205` | `0` | `0` | 일치 `[직접 재현]` |
| `T4` (`C0__8c_sh05`, `[4.50, 90.50]`) | `6.8834` | `6.8834` | `0` | `0` | 일치 `[직접 재현]` |
| `T4w` (`C2__sh05→s101`, `[4.00, 90.00]`) | `7.0919` | `7.0919` | `0` | `0` | 일치 `[직접 재현]` |
| `T4wx` (`C2X__sh05→s101`, `(-0.5,-0.5)`) | `7.0197` | `7.0197` | `0` | `0` | 일치 `[직접 재현]` |
| `T1w` (`C2__s101→sh05`, `[4.50, 90.50]`) | `7.3111` | `7.3111` | `0` | `0` | 일치 `[직접 재현]` |
| `T1x` (`C1__s101`, `(+0.5,+0.5)`) | `7.421` (`7.4210`) | `7.4210` | `0` | `0` | 일치 `[직접 재현]` |
| `Δ_total = T4 − T1` | `-0.4371` | `-0.4371` | `0` | `0` | 일치 `[직접 재현]` |
| `창 몫 = T4 − T4w` (순서 A) | `-0.2085` | `-0.2085` | `0` | `0` | 일치 `[직접 재현]` |
| `(x, y) 복셀화 몫 = T4w − T4wx` (순서 A) | `+0.0722` | `+0.0722` | `0` | `0` | 일치 `[직접 재현]` |
| `동역학 몫 = T4wx − T1` (순서 A · B 공통) | `-0.3008` | `-0.3008` | `0` | `0` | 일치 `[직접 재현]` |
| 항등식 합 `창 + xy + 동역학` | `-0.4371` | `-0.4371` (`sum_eq=True`) | `0` | `0` | 일치 `[직접 재현]` |
| `\|창 몫\| / \|Δ_total\|` (순서 A) | `0.477008` (`README 0.477`) | `0.477008` | `0` | `0` / `±0.0005` | 일치 `[직접 재현]` |
| 확인 값 `창 (T1w − T1)` / `xy (T1x − T1)` | `-0.0094` / `+0.1005` | `-0.0094` / `+0.1005` | `0` | `0` | 일치 `[직접 재현]` |
| 상호작용 `창` / `xy` (`몫 − 확인 값`) | `-0.1991` / `-0.0283` | `-0.1991` / `-0.0283` | `0` | `0` | 일치 `[직접 재현]` |
| *(참고 · 순서 B · ④ 1칸 굴림 가정 `T4x=6.9506`)* | *(미기재)* | `창 -0.0691 (0.158087)` · `xy -0.0672` · `동역학 -0.3008` · `행 4` | 순서 A 대비 `±0.1394` | — | `W1E-S0-P2-02` `[직접 재현 · 추론]` |

### 3-2. ibb 표 · 보고 전용 수치 · Wave 1E 평가기 대조

| 칸 | 우리 값 (`stage0_report.json` / `README`) | 네 값 (`verify_w1e_s0.py`) | 차이 | 허용폭 | 판정 |
|---|---|---|---|---|---|
| ⑤ `8c s202` 영수증 / `C3 내림` / `실제 바닥` | `5.738` / `5.7554 (+0.30%)` / `= 영수증 창` | `5.738` / `5.7554 (+0.3032%)` / `5.738` | `0` | `0` / `±0.005%` | 일치 `[직접 재현]` |
| ⑥ `8c s303` 영수증 / `C3 내림` / `실제 바닥` | `5.8096` / `5.8376 (+0.48%)` / `= 영수증 창` | `5.8096` / `5.8376 (+0.4820%)` / `5.8096` | `0` | `0` / `±0.005%` | 일치 `[직접 재현]` |
| ⑦ `6c s101` 영수증 / `C3 내림` / `실제 바닥(C2P)` | `10.1295` / `10.1765 (+0.46%)` / `10.0664 (−0.62%)` | `10.1295` / `10.1765 (+0.4640%)` / `10.0664 (−0.6229%)` | `0` | `0` / `±0.005%` | 일치 `[직접 재현]` |
| ⑧ `μ0 8c s101` 영수증 / `C3 내림` / `실제 바닥` | `5.9897` / `6.032 (+0.71%)` / `= 영수증 창` | `5.9897` / `6.032 (+0.7062%)` / `5.9897` | `0` | `0` / `±0.005%` | 일치 `[직접 재현]` |
| `C1` 16오프셋 τ² CV (① · ④ · ② · ③) | `1.2708 · 1.0172 · 1.2017 · 1.0691 %` (`README 1.27 · 1.02 · 1.20 · 1.07 %`) | `1.2708 · 1.0172 · 1.2017 · 1.0691 %` | `0` | `0` / `±0.005%` | 일치 `[직접 재현]` |
| `labpc_pairs` 영수증 (`QS / 정련 / 이동`) | `0.071674 / 0.095539 / 0.059709` (`README 0.0717 / 0.0955 / 0.0597`) | `0.071674 / 0.095539 / 0.059709` | `0` | `0` / `±0.00005` | 일치 `[직접 재현]` |
| `labpc_pairs` 실제 바닥 `이동` | `0.031227` (`README 0.0312`) | `0.031227` | `0` | `0` / `±0.00005` | 일치 `[직접 재현]` |
| `seeds` CV (영수증 / 위끝 내림 / 위끝+1 / 실제 바닥) | `14.21 / 13.972 / 13.667 / 14.21 %` (`README 14.21 / 13.97 %`) | `14.21 / 13.972 / 13.667 / 14.21 %` | `0` | `0` / `±0.005%` | 일치 `[직접 재현]` |
| `mu00_vs_mu25` `rel_tau2` (영수증 / 위끝 내림 / +1) | `0.181791 / 0.176013 / 0.17454` | `0.181791 / 0.176013 / 0.17454` | `0` | `0` | 일치 `[직접 재현]` |
| `three_level` 영수증 `d68 / d810 / R / rel68 / rel810` | `-2.809 / -0.6384 / 4.400063 / 0.383717 / 0.095539` (`README R 4.400`) | `-2.8090 / -0.6384 / 4.400063 / 0.383717 / 0.095539` | `0` | `0` / `±0.0005` | 일치 `[직접 재현]` |
| `three_level` 실제 바닥 `d68 / d810 / R / rel68 / rel810` | `-2.7459 / -0.6384 / 4.301222 / 0.375097 / 0.095539` (`README R 4.301`) | `-2.7459 / -0.6384 / 4.301222 / 0.375097 / 0.095539` | `0` | `0` / `±0.0005` | 일치 `[직접 재현]` |
| `eval_all_399839.json` 직접 대조 (9개 항목) | `receipt_rule_matches_evaluator` 전부 `true` | `9/9 True` (`seeds_log` 포함) | `0` | `0` (짝 5dp 반올림) | 일치 `[직접 재현 · 원자료 대조]` |

---

## 4. 질문 Q1–Q8 항목별 답

### Q1. REPORT 재현 및 거부 조건
- **두 영수증 SHA-256 및 `REPORT` 바이트 재현**: `stage0_labpc_receipt.json` (`294b6350...`) · `stage0_ibb_receipt.json` (`bc335b87...`) · `stage0_report.json` (`a0a7a84a...`) 모두 `README` 와 일치한다 (`[직접 재현]`, `V1`; ibb · hit2 화면 끝 줄 일치 자체는 `[요청자 보고 · 미확인]`). WSL Linux(Python 3.14.10 · NumPy 2.5.4)에서 `REPORT` CLI 를 재실행해 `docs/reviews/agy_w1e_s0_evidence_20261209/stage0_report.json` 에 저장한 결과 커밋된 `stage0_report.json` 과 **바이트 단위 완전 동일(`a0a7a84a0dc57891adfc6d8bb303ba85a2ff7b11f9a071b82758ca8120e4d16e`)** 이다 (`[직접 재현]`). Windows 에서는 `_write_json_atomic` 의 `newline="\n"` 누락으로 CRLF 가 붙어 원시 바이트가 달라지므로 `W1E-S0-P3-01` 로 기록했다.
- **영수증 `results[]` 로부터의 독립 재계산**: `derived.shares`, `derived.tau2_by_rule`, `derived.pairs`, `derived.c1` 및 교차 사이트 `seeds` · `mu00_vs_mu25` · `three_level_tau2` 를 두 영수증의 `results[]` 에서(`same_as` 링크 직접 해석) 전부 새로 계산한 결과 두 영수증의 `derived` 및 `stage0_report.json` 과 **전 항목 차이 `0`** 으로 일치한다 (`[직접 재현]`, `V4`–`V5`).
- **`REPORT` 거부 조건 감사**: `derive_report()` (`scripts/suyoung_3d_wave1e_stage0.py:775-793`) 는 `schema`, `site`, `status`/`rc`, `registry_sha256`, `producer_ok`, `c0_reproduction`, `lab.tool_sha256 == ibb.tool_sha256` 만 검사하며, `TEST_ONLY_NOT_STAGE0`/`registry_overridden`, 실행 도구 자체의 `tool_sha256`, `case_plan_sha256`, `producer_sha256` 딕셔너리, `inputs[].sha256_after`, `derived` 재계산 검사가 빠져 있다 → **`W1E-S0-P2-01`** (`[직접 재현]`, `V6`).

### Q2. `C0` 재현 (등록 §5-2 · K2)
- **(가) 코드 ↔ 등록 §5-2 대조**: `C0_EXACT_KEYS` 13칸(`vox_grid`, `tau_grid`, `phi_se_voxel`, `phi_am_voxel`, `eps_voxel`, `eps_z_10bins`, `se_percolating`, `fv_converged`, `se_grain_ids_valid`, `n_se_vox_gid_bspline_filled`, `downsample_used`, `r_gb`, `dx_um`), `C0_TAU2_ABS_TOL = Decimal("0.0001")`, `C0_SIGMA_ABS_TOL = Decimal("0.000001")`, `full_canon_match` 보고 전용, 실패 시 `Refused("c0_reproduction_failed")` → `rc=3` (`STOPPED_C0`) 중단이 등록 §5-2 · K2 와 정확히 일치한다 (`[원자료 대조]`).
- **(나) `ARMS` 박힌 영수증 값 ↔ Wave 1E 원 회수**: `docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/out/<팔>.json` 8개 파일만으로 8팔의 `ARMS` 딕셔너리(13칸 + `tau2`, `sigma`, `voxel_load_canon_sha256`, `state_npz_sha256`, `z_floor_box`, `z_after_load_box`, `k_floor_f32`, `nz_receipt`, `nz_top_floor`, `nz_real_floor`)를 처음부터 재구성해 `canon_sha256` 을 구한 결과, 등록 §2 및 두 영수증의 `registry_sha256` (`95551af220120dea2613294a4439d6a83f4208f2df3f5a4febb7e4f343a5c058`) 과 **암호학적으로 완전 일치**한다 (`[직접 재현]`, `V2`).
- **(다) 두 영수증 `C0__<팔>` ↔ 원 회수 `voxel_load` 및 NumPy 판 차 설명**: 8팔 모두 원 회수 `voxel_load` 와 직접 대조 시 13칸 일치, `tau2_d = 0`, `sigma_d = 0`, `full_canon_match = True` (`8/8`) 이다 (`[직접 재현]`, `V2`). hit2(NumPy `2.5.5`) 와 원 회수(ibb NumPy `1.26.4`) 간 정규 JSON 까지 일치하는 것은 자연스럽다 (`[원자료 대조 · 추론]`): `scripts/suyoung_3d_am_benchmark.py:1240, 1255-1282` 에서 모든 부동소수 출력이 3–8자리(`tau2` 4자리, `eps_z` 4자리, `phi` 5자리, `sigma`/`flux_imb` 6자리, `rel_res` 8자리)로 반올림 저장되므로, float64(`~1e-16` ULP) 합산 순서 차가 경계 반올림 중점이나 복셀 경계에 정밀히 걸리지 않는 한 3–8자리 반올림에서 흡수되기 때문이다.

### Q3. `C1R` · `C0 ↔ C4` · 입력 · 경우마다 · `C4 12/12` (등록 §5-3 – §5-6 · K3)
- **(가) `C1R`**: `roll_check()` (`scripts/suyoung_3d_wave1e_stage0.py:570-595`) 는 `np.roll(np.roll(vox0, sx, axis=0), sy, axis=1)` (`sx=1, sy=1`) 과 비교하며, `EXACT` (`n_mismatch == 0` & `tau2_diff == 0` & `sigma_diff == 0`) / `WITHIN_TOL` (`mismatch_frac <= 0.00001`, `tau2 <= 0.0001`, `sigma <= 0.000001`) / `FAIL` 이 등록 §5-3 · K3 그대로다 (`[원자료 대조]`). 실제 hit2 영수증 결과는 ① `(1, 1)`, `0 / 2,201,600` 불일치, `tau2_diff = 0.0`, `sigma_diff = 0.0`, `status = "EXACT"` 다 (`[원자료 대조]`, `V3`).
- **(나) `C0 ↔ C4 rgb0`**: 도구 코드 L1130–1135 는 `C4` 출력 `analysis` 에서 CLI 전용 4키(`ANZ_EXTRA_KEYS = ("state_loaded", "grid_origin_shift_dx", "pack_sha256", "am_model")`)를 뺀 딕셔너리의 `canon_sha256` 을 `C0__<팔>` `metrics` 의 `canon_sha256` 과 비교한다 (`[원자료 대조]`). 영수증 원 데이터로 직접 재대조한 결과 ①–④ **4/4 일치**한다 (`[직접 재현]`, `V3`).
- **(다) 입력**: 두 영수증 총 8개 `inputs` 모두 `sha256 == sha256_expected == sha256_after`, `sha256_ok = True`, `n_name_matches = 1`, `n_sha256_matches = 1`, `registry_overridden = False` 이며 등록 §1 해시 8/8 과 일치한다 (`[직접 재현]`, `V2`–`V3`).
- **(라) 경우마다**: hit2 계산 `72` + `same_as` `8` (4팔 × `C1 (0,0)` + ① `C3 top_floor` `nz=86` + ④/②/③ `C3 top_floor_plus1` `nz=86/86/107`) = `80` 경우 + `C4` `12` = 84단계; ibb 계산 `9` + `same_as` `4` (⑤–⑧ `C3 top_floor_plus1` `nz=85/86/66/85`) = `13` 경우 = 9단계로 등록 §3-1 · §3-2 표와 정확히 일치한다 (`[직접 재현]`, `V3`). `FV` 수렴 `72/72` · `9/9`, 예외 `0`, 경고 `0`, `technical_flags = []`, `stop_codes = []`, `rc = 0`, `status = "DONE"` 이다 (`[직접 재현]`, `V3`).
- **(마) `C4 12/12 rc 0` (`R_ASR 1.0 S/m 10c` 포함)**: 생산자 CLI `ANALYZE_STATE` (`scripts/suyoung_3d_am_benchmark.py:5110`) 는 `return 0 if res["fv_converged"] else 1` 을 반환하므로 `rc = 0` 은 곧 `fv_converged = True` (`rel_res <= 1e-5` AND `flux_imb <= flux_tol`, L811)와 동치다 (`[원자료 대조]`). 실제 12건 전수 확인 결과 **12/12 모두 `fv_converged = True`, `se_percolating = True`, `fv_rel_res <= 1.0e-6`, `fv_flux_imbalance <= 4.9e-4`** 이며 **단 한 건도 `maxiter = 5,000` 에 닿지 않았다**(`fv_iters` 범위 `963 .. 3,396`; 가장 무거운 `R_ASR 1.0 S/m 10c` (`r_gb = 30.0`) 도 `3,396` 회에서 `rel_res = 9.9e-7` 로 수렴 · `tau2 = 53.9401`, `[직접 재현]`, `V3`). 따라서 `README` L29 문장은 정확하다.

### Q4. 몫 나눔 항등식 · 숫자 (등록 §6)
- 여섯 경우 `window_box` 확인 (`[직접 재현]`, `V4`): `T1` `[4.0, 90.0] nz=86`, `T4` `[4.5, 90.5] nz=86`, `T4w` `[4.0, 90.0] nz=86`, `T4wx` `[4.0, 90.0] nz=86 shift=(-0.5,-0.5)`, `T1w` `[4.5, 90.5] nz=86`, `T1x` `[4.0, 90.0] nz=86 shift=(0.5,0.5)` — 모두 등록 §3-1 · §3-2 와 일치.
- `Decimal` 독립 재산출 결과는 **§3-1 표** 참조: `Δ_total = −0.4371`, `창 몫 = −0.2085`, `복셀화 몫 = +0.0722`, `동역학 몫 = −0.3008` (`합 = −0.4371` 정확 일치), `|창 몫| / |Δ_total| = 0.477008`, 확인 값 `−0.0094 · +0.1005`, 상호작용 `−0.1991 · −0.0283`, 부호 규약(`④ 쪽 − ① 쪽`) 전부 `stage0_report.json` · `README` 표와 일치한다 (`[직접 재현]`).

### Q5. 길 규칙 (등록 §6 행 1–4 · K1) · 결과 전 고정
- **(가) 행 1 기술 표지 목록**: `route_relevant_flags()` (L756–760) + `shares_and_route()` (L632–667) 는 `roll_check_fail`, `npz_changed_during_run:*`, `c0_vs_analyze_state_rgb0_differs:*`, 여섯 경우(`T1, T4, T4w, T4wx, T1w, T1x`)의 `case_error`/`fv_not_converged`/`missing` 및 `delta_total_zero` 를 모두 `NO_DECISION_TECH` 로 차단한다(`C0` 실패는 `rc=3` 으로 선중단, `C4` 의 `rasr*` 실패는 비차단). 등록 §6 행 1 · §9 의 뜻과 일치하며 빠지거나 넘친 것은 없다 (`[원자료 대조]`). (단 `derive_report` 가 이를 재검증하지 않는 점은 `W1E-S0-P2-01`.)
- **(나) 행 2–4 부등호 및 순서**: `abs(swin) >= Decimal("0.5") * abs(dtot)` → `ROUTE_II_LEAN`, `elif abs(sxy) > abs(sdyn)` → `ROUTE_I`, `else` → `ROUTE_I_OR_II_FIRST_AUTHOR` (행 1 → 2 → 3 → 4 순서)가 등록 §6 · K1 그대로다 (`[원자료 대조]`).
- **(다) 행 4 판정 및 경계(칼날) 평가**: `|창 몫| = 0.2085 < 0.5 × |−0.4371| = 0.21855` 이고 `|0.0722| < |−0.3008|` 이므로 **행 4 (`ROUTE_I_OR_II_FIRST_AUTHOR`)** 가 맞다 (`[직접 재현]`, `V4`). `½ |Δ_total|` 까지의 여유는 **`0.01005` τ² 단위**로, `C0` 허용폭(`0.0001`) 의 **100.5배**이므로 수치 반올림 경계는 아니지만, ④ 의 `C1` 16오프셋 퍼짐(`0.2687`, `6.8834..7.1521`) 의 **`1/26.7`**, ① 의 퍼짐(`0.3973`, `7.1911..7.5884`) 의 **`1/39.5`** 에 불과해 **복셀 위상 변동 대비 물리적으로는 칼날**에 가깝다 (`[직접 재현 · 추론]`).
- **(라) 결과 전 고정 타임라인**:
  - `046fddd79` (`2026-12-08T17:05:03Z` 커밋 · `scripts/suyoung_3d_wave1e_stage0.py` 및 `stage0_registration_20261208.md` 확정): `d295f1465` 까지 도구 diff **`0`줄**, 등록 문서는 기록 3줄(§2 반입 줄 · §11 결정 줄 · §12 정정 줄)만 추가되고 §1 · §3–§10 **무변경**이며 두 영수증의 `tool_sha256` 도 일치한다 (`[직접 재현]`, `V1`, `V7`).
  - 실행 시각 vs `6e34606d0` (`17:29:26Z` K1–K5 기록 커밋): `ibb` 실행 `[17:20:45Z .. 17:31:54Z]`, `hit2` 실행 `[17:25:01Z .. 22:14:39Z]`. `6e34606d0` 은 실행 시작보다 4–8분 뒤에 커밋됐으나, **(i)** K1–K4 규칙은 이미 실행 시작 15–20분 전 커밋 `046fddd79` 의 불변 코드에 고정돼 있었고, **(ii)** `6e34606d0` (`17:29:26Z`) 은 가장 먼저 끝난 `ibb` 영수증 완료(`17:31:54Z`) 보다도 **2분 28초 이전**(첫 결과 생성 전)이므로 **"결과 전 고정" 을 해치지 않는다** (`[원자료 대조]`, `V7`).

### Q6. 상호작용 읽기 (`README.md`)
- **(가) 등록 §6 준수 여부**: 등록 §6 L117 이 상호작용 2개를 *"보고만"* 으로 두도록 명시했으므로, 상호작용을 길 규칙 공식에 넣지 않은 것 자체는 등록과 일치한다 (`[원자료 대조]`).
- **(나) 분해 순서 민감도 검증 (`[직접 재현 · 추론]`, `V4`)**:
  - `stage0_report.json` 에 이미 존재하는 `T4x = C1(④, (0.5, 0.5)) = 6.9506` 을 쓰고 **④ 에 대해 1칸 굴림 동치 `(-0.5, -0.5) ≡ (+0.5, +0.5)` 를 가정**하면(※ `C1R` 은 ① 에서만 실측됐으므로 ④ 적용은 명시적 가정):
    - **순서 A (등록: ④ 창 먼저 → xy 나중)**: 창 `−0.2085` (`47.7%`), xy `+0.0722` (반대 부호), 동역학 `−0.3008` (`68.8%`) → **행 4**.
    - **순서 B (역순: ④ xy 먼저 → 창 나중)**: xy **`−0.0672`** (**부호 반전 · 같은 부호!**), 창 **`−0.0691`** (**`15.8%`**), 동역학 `−0.3008` (`68.8%`) → **행 4**.
    - **Shapley 평균 (④ 내부)**: 창 `−0.1388` (`31.8%`), xy `+0.0025` (`0.6%`), 동역학 `−0.3008` (`68.8%`) → **행 4**.
    - **① 출발 확인 값**: 창 `T1w − T1 = −0.0094` (`2.2%`), xy `T1x − T1 = +0.1005`.
  - 즉 ④ 자체 내부의 2원 `(창 × xy)` 상호작용이 **`−0.1394`** (`|Δ_total|` 의 `31.9%`), 팔 간 `창 × 팔` 상호작용이 **`−0.1991`** (`45.6%`) 로 매우 크다. 그 결과 **창 몫 크기(`47.7%` ↔ `15.8%`)와 `(x, y)` 몫 부호(`+0.0722` ↔ `−0.0672`)는 분해 순서에 강하게 의존**하며, **오직 동역학 몫(`−0.3008`, `68.8%`, "셋 가운데 가장 크다")과 행 4 (`ROUTE_I_OR_II_FIRST_AUTHOR`) 만 순서에 불변**이다.
- **(다) README 수정 필요성 및 길 `(ii)` 결정 영향**: `README` L43–44 의 `"반대 부호"` 와 `0.477` 은 등록 순서(창 → xy)에 기댄 서술이므로 순서 의존성과 큰 상호작용(`−0.1394` · `−0.1991`)을 병기하도록 보완을 권고한다(`W1E-S0-P2-02`). 그러나 모든 순서에서 행 4 (`ROUTE_I_OR_II_FIRST_AUTHOR`) 와 동역학 몫 우세가 유지되고, `W1EH-P101`(바닥 BC) · `W1EH-P102`(뚜껑 BC) 해결 동기는 변함없으므로 **1저자의 길 `(ii)` 결정에는 닿지 않는다** (`[직접 재현 · 추론]`).

### Q7. 보고 전용 숫자 · 평가기 대조 · 등록 표지
- **보고 전용 숫자 전수 재산출**: **§3-2 표** 와 같이 ibb 표(⑤–⑧ `τ²` · `C3 내림` 백분율 `+0.30 / +0.48 / +0.46 / +0.71 %` · ⑦ `C2P` `2.00 dx` 부터 `10.0664` `−0.62 %` · 나머지 `= 영수증 창`), hit2 실행 메타(`12-09 02:25 → 07:14 KST`, `17,378.4 s`, `peak_rss_mb_self 7838.7 MB` / `children 7856.8 MB`, `Python 3.14.4`, `NumPy 2.5.5`, `CPU 20`), 보고 전용 줄(16오프셋 CV 4개, 짝 `rel_tau2` 4개, 시드 CV 2개, `6c→8c→10c` `R` 2개)이 **전부 정확히 일치**한다 (`[직접 재현]`, `V3`, `V5`).
- **`EVALUATOR_RECEIPT_VALUES` ↔ `eval_all_399839.json` 직접 대조**: `scripts/suyoung_3d_wave1e_stage0.py:188-193` 의 상수 8항목이 `eval_all_399839.json` 과 **전부 일치**하며(`V5`), `receipt_rule_matches_evaluator` 는 `eval_all_399839.json` 파일을 런타임에 읽지 않고 이 하드코딩 상수와 비교한다 (`[원자료 대조]`). 반올림 규약: `labpc_pairs` 는 도구 6자리 값을 **5자리 반올림**(`round(val, 5)`)해 평가기 5자리(`0.07167 · 0.09554 · 0.05971`)와 대조하고, `three_level` · `mu00` 은 6자리, `seeds_tau2` 는 평가기 `_stats` (`mean/std/min/max` 5자리, `cv_pct` 3자리) 그대로 대조한다 (`seeds.receipt.log_stats` 는 플래그 항목엔 없으나 `eval_all_399839.json` 과 역시 완전 일치 · `[직접 재현]`).
- **등록 §7 · §12 표지 점검**: `README` 에 `"개발 자료 · 판정 아님"`(L1), `"Wave 1E 공식 기록 (세 관문 SCIENTIFIC_HOLD) 은 그대로다"`(L3), `"보고 전용 값 (등록 §7 · 길 규칙에 들지 않음 · 판정 아님)"`(L14), `"보고 전용"`(L49), `"단일 짝 · 저장 상태 여덟만 본다 — 일반화가 아니다 (등록 §12)"`(L50) 가 **모두 들어 있다** (`[원자료 대조]`).

### Q8. `README.md` 문장 전수 대조 표

| 줄 | 문장 / 항목 | 근거 | 표지 | 판정 |
|---|---|---|---|---|
| L1 · L3 | 개발 자료 · 판정 아님 · 등록 결과 0건 · K1–K5 = §11 끝 줄 · Wave 1E 공식 기록(`SCIENTIFIC_HOLD`) 그대로 | `stage0_report.json` (`physics_result/stage3_go/three_dimensional_go = false`), `046fddd79` diff (`V7`) | `[직접 재현 · 원자료 대조]` | **맞음** |
| L4 | 영수증 정제 없이 그대로 · 절대 경로 · 계정 · 주소 없음 · 검색 0건 | `V1` (`files=4, CR=0, HYGIENE_HITS=0`) | `[직접 재현]` | **맞음** |
| L10 | ibb 영수증 파일 sha256 `bc335b87...` (`= ibb 화면 끝 줄 · status 줄`) | 파일 sha256 일치(`V1`); ibb 화면 출력은 리포 밖 | `[직접 재현 · 요청자 보고]` | **맞음** (화면 줄 `[미확인]`) |
| L11 | ibb 잡 `partition cpu · qos cpu-60 · CPU 2 · COMPLETED 0:0 · 00:11:09 (669 s) · 최대 RSS 4.0 GB · python 3.10.20 · numpy 1.26.4` | 영수증 `17:20:45Z..17:31:54Z = 669 s (668.9 s)`, `4043.5 MB ≈ 4.0 GB`, `3.10.20 / 1.26.4` (`V3`); Slurm `CPU 2 / COMPLETED 0:0` 은 블록 · 보고(노드 `cpu_count=152`) | `[원자료 대조 · 요청자 보고]` | **맞음** |
| L12 | ibb 기술 관문 (`DONE · rc 0 · 멈춤 0 · 기술 표지 0 · 코드/표 sha256 · 덮어쓰기 없음 · npz 4/4 전후 · C0 4/4 정규 JSON 일치 · 계산 9 (나머지 4 = 같은 창이라 C0 으로 이음) · FV 9/9`) | `V1`–`V3`: `registry_overridden=False`, `same_as=4` (`C3 top_floor_plus1` 4팔 = `C0`), `C0 4/4 full_canon=True`, `fv_conv=9/9` | `[직접 재현 · 원자료 대조]` | **맞음** |
| L14–21 | ibb 보고 전용 표 (⑤–⑧ 영수증 창 · `C3 내림` · 백분율 · ⑦ `C2P` `2.00 dx` · 나머지 `= 영수증 창`) | `V5`, §3-2 표 전 수치 · 백분율 반올림 일치 | `[직접 재현]` | **맞음** |
| L27 | hit2 영수증 파일 sha256 `294b6350...` (`= hit2 화면 끝 줄`) | 파일 sha256 일치(`V1`); 화면 줄 리포 밖 | `[직접 재현 · 요청자 보고]` | **맞음** (화면 줄 `[미확인]`) |
| L28 | hit2 실행 `12-09 02:25 → 07:14 KST (도구 17,378 s) · 최대 RSS 7.8 GB · python 3.14.4 · numpy 2.5.5 · CPU 20` | `V3`: `17:25:01Z..22:14:39Z = 17,378 s (17378.4 s)`, `3.14.4 / 2.5.5 / 20`; 단 `rss_self = 7838.7 MB (7.84 GB)` · `rss_children = 7856.8 MB (7.86 GB)` | `[원자료 대조]` | **맞음** (`W1E-S0-P3-02` 소소한 주석) |
| L29 | hit2 기술 관문 (`DONE · rc 0 · 멈춤 0 · 기술 표지 0 · 코드/표 sha256 · npz 4/4 · C0 4/4 (numpy 판이 달라도 τ²·σ_rel 차 0) · C1R EXACT 0/2,201,600 · C0 ↔ C4 --r-gb 0 4/4 같음 · 계산 72 (나머지 8 = C0) · FV 72/72 · C4 12/12 rc 0 (R_ASR 1.0 S/m 10c 포함)`) | `V1`–`V3`: 전부 확인; `C4 12/12` 전원 `fv_converged=True`, `max_iters=3,396 < 5,000`; `C0 ↔ C4 rgb0` 는 `ANZ_EXTRA_KEYS` 4키 제외 정규 JSON 일치 | `[직접 재현 · 원자료 대조]` | **맞음** (`W1E-S0-P3-02` `ANZ_EXTRA_KEYS` 주석) |
| L33 | `stage0_report.json` sha256 `a0a7a84a...` · `REPORT` 명령 | WSL Linux 재실행 바이트 동일(`V1`; Windows 는 `W1E-S0-P3-01` CRLF) | `[직접 재현]` | **맞음** |
| L34 | 영수증 규칙 행 = Wave 1E 평가기 값 다시 냄 (전부 참) | `V5`: `eval_all_399839.json` 직접 대조 `9/9 True` (짝 5dp 반올림) | `[직접 재현 · 원자료 대조]` | **맞음** |
| L36–42 | 몫 나눔 표 머리 및 `T1`, `T4`, `Δ_total = −0.4371` | `V4`, §3-1 표 | `[직접 재현]` | **맞음** |
| L43–44 | `창 몫 = −0.2085 (\|창 몫\|/\|Δ_total\| = 0.477, ½ 미만)` · `(x, y) 복셀화 몫 = +0.0722 (반대 부호)` | 등록 순서 A 수치는 맞으나, ④ 역순 분해 시 `xy = −0.0672` (같은 부호) · `창 = −0.0691` (`0.158`) 로 바뀌는 순서 의존성 미표기 | `[직접 재현 · 추론]` | **고칠 것** (`W1E-S0-P2-02`) |
| L45 | `동역학 몫 = −0.3008 (셋 가운데 가장 크다)` | 순서 A · 순서 B · Shapley 모두에서 `\|−0.3008\|` 이 최대 (`V4`) | `[직접 재현]` | **맞음** |
| L46 | `확인 값 −0.0094 · +0.1005 · 상호작용 −0.1991 · −0.0283 (보고만)` | 수치와 등록 §6 ("보고만") 맞으나 큰 상호작용으로 인한 순서 민감도 해석 누락 | `[직접 재현 · 원자료 대조]` | **고칠 것** (`W1E-S0-P2-02`) |
| L48 | `길 규칙 제안 = ROUTE_I_OR_II_FIRST_AUTHOR — 창 몫 < ½ 이고 \|복셀화 몫\| < \|동역학 몫\| → 행 4 · 기술 이유 0 · 제안일 뿐 결정은 1저자` | `V4`: 행 4 · `route_tech_reasons=[]` · `proposal_only=true` 맞음; `창 몫 < ½` 는 `\|창 몫\| / \|Δ_total\| < ½` 축약 표기 | `[직접 재현 · 원자료 대조]` | **맞음** (`W1E-S0-P3-02` 축약 표기) |
| L49 | 보고 전용 줄 (16오프셋 CV 4개 · 짝 `rel_tau2` 4개 · 시드 CV 2개 · `6c→8c→10c` `R` 2개) | `V5`, §3-2 표 전 수치 정확 반올림 일치 | `[직접 재현]` | **맞음** |
| L50 | 단일 짝 · 저장 상태 여덟만 · 일반화 아님 (등록 §12) | 등록 §12 L186 | `[원자료 대조]` | **맞음** |

---

## 5. 닫힌 항목 · 닫지 않은 항목

| 닫힌 항목 (이번 리뷰로 확인) | 닫지 않은 항목 (범위 밖 · 열림 유지) |
|---|---|
| `REPORT` Linux 바이트 동일 재현 · 두 영수증 및 도구 · 생산자 · 경우 표 · 등록 표 SHA-256 일치 · 위생 `HYGIENE_HITS = 0` (Q1) | `RUN` 재실행 (`npz` 8개 리포 밖) · 복셀 값 재산출 |
| `C0` 8/8 직접 대조(`return_399839/out/*.json` 및 `ARMS` 표 재구성 `registry_sha256` 일치) · `C1R EXACT` · `C0 ↔ C4 rgb0` 4/4 · `C4 12/12` `fv_converged=True` (`max_iters=3,396`) (Q2, Q3) | 1저자 길 `(ii)` 결정 자체 · 생산자 고침(바닥 · 뚜껑) · Wave 1F 등록 |
| 몫 나눔 항등식 · 확인 값 · 상호작용 · 길 규칙 행 4 · 결과 전 고정 타임라인 (`046fddd79` diff 포함) · 순서 민감도 분석 (Q4, Q5, Q6) | Wave 1E · 1D · 1C 공식 판정 · 등록 문턱 · 원장 `W1EH-P101`–`P302` 닫기 |
| 보고 전용 숫자 전부 · `eval_all_399839.json` 직접 대조 `9/9` · `README` 전수 대조 (Q7, Q8) | 12c · 단계 1 · ⑤–⑧ 의 `C1` · 단일 짝 밖으로의 일반화 · 리포 밖 화면 출력 `[미확인]` |

---

## 6. 실행 명령 기록 (로컬 전용 · 서버 접속 0회 · RUN 미실행)

1. `REPORT` 재실행 (WSL Linux Python 3.14.10 · NumPy 2.5.4 → 커밋된 `stage0_report.json` 과 바이트 동일 `a0a7a84a0dc57891adfc6d8bb303ba85a2ff7b11f9a071b82758ca8120e4d16e`):
   - `python3 -B scripts/suyoung_3d_wave1e_stage0.py REPORT --labpc docs/data/suyoung_3d_wave1e_stage0_20261209/labpc/stage0_labpc_receipt.json --ibb docs/data/suyoung_3d_wave1e_stage0_20261209/ibb/stage0_ibb_receipt.json --out docs/reviews/agy_w1e_s0_evidence_20261209/stage0_report.json`
2. 독립 교차검증 · 변조 반례 스크립트 실행 (Windows venv Python 3.13 및 WSL Linux Python 3.14 2회 — **3회 출력 SHA-256 `5e2efab980e9d9a17869e054a015899ed98a570923f5afb481301b5f6e9030a4` 바이트 동일**):
   - `python3 docs/reviews/agy_w1e_s0_evidence_20261209/verify_w1e_s0.py`
   - 저장 증거: `docs/reviews/agy_w1e_s0_evidence_20261209/stage0_report.json`, `docs/reviews/agy_w1e_s0_evidence_20261209/verify_w1e_s0.py`, `docs/reviews/agy_w1e_s0_evidence_20261209/verify_w1e_s0_output.txt`
3. 등록 · 도구 diff 및 커밋 이력 대조:
   - `git diff 046fddd79 d295f1465c0c2bf05cffea8fdf938c76c4943286 -- docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/stage0_registration_20261208.md scripts/suyoung_3d_wave1e_stage0.py`
   - `git show --no-patch --format="%h | A:%ad | C:%cd | %s" --date=iso-strict 2429786d1 046fddd79 8defa7c5c 6e34606d0 9a5a9a0bf 082ed2d4e 66c2349de d295f1465c0c2bf05cffea8fdf938c76c4943286`
