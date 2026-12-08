[AGY 독립 리뷰] HIT2F-WADB-1208 — HOLD
요청: docs/reviews/agy_hit2frames_wadb_request_20261208.md

## 0. 판정 및 범위 요약

- **전체 판정**: **`HOLD`** (새 P1 **1건** `WADB-P1-01` — Part B 외부 전달 문서의 물리 파단식·주장 불일치. 보고 숫자나 주장이 바뀌는 새 P1만 `HOLD`, P2/P3는 알려진 한계 규약 적용).
- **파트별 분리 판정 (1저자 실행 판단용)**:
  - **Part A (`hit2 K02 영상 프레임 블록`)**: **P1 없음 — `GO` (실행 가능)**. P2 1건(`HIT2F-P2-01` NaN/Inf 영수증 JSON 크래시, fail-closed 유지)과 P3 4건만 존재하며 hit2 실행을 막는 P1은 없다.
  - **Part B (`W_ad 요청1 두 문서`)**: **`HOLD` (`WADB-P1-01` 1건)**. 새 계산은 **0건** 필요하며, 두 문서의 BPM 파단식(`f_r/f_rc` → `|f_r|/f_rc`, 기본 `frame average` 압축 파단 명시) 2곳 수정 후 발송 가능.
- **리뷰 핀**: `claude/stoic-knuth-NObVQ-backup` @ `10d9f035ff7dc7e85478a0d86f452e55ebeb3046` (로컬 작업 가지 `agy/review-hit2f-wadb-1208`, push 없음).
- **litdb 대조 핀**: `origin/claude/friendly-meitner-lldvar` @ `61d2bc408e7754895ae414b33d6c8fdb9e853e10` (`litdb/papers/` 799장; 요청 문서 작성 시점 `49b9d6fbf` 대비 카드 변경 0건).
- **규율 준수 확인**: 서버(`kgy · gabia · ibb · hit2`) 미접속 · 잡 미발사 · LAMMPS 미실행 · `verdict_results.json` 미열람 · `W_ad` 23런 재확정 ③ 판정 지표(7C 브래킷 · 6C 강도비 · 결합 판정) 및 Stage 6–8 / 7B / 7C 결과 파일 미열람 · 타 리뷰어 판정문 미열람.
- **결정적 증거 묶음**: `docs/reviews/agy_hit2frames_wadb_evidence_20261208/verify_hit2f_wadb.py` 및 바이트 동일 재현 출력 `verify_hit2f_wadb_output.txt`.

---

## 1. 새 P1 · P2 · P3 목록

### P1 (1건 — Part B 외부 전달 차단)

#### `WADB-P1-01` — Part B 두 문서가 실행된 BPM 결합 파단식(`|f_r|/f_rc`, 압축 파단 포함)을 부호 있는 `f_r/f_rc` (인장·전단만)로 오기
- **근거 표지**: `원자료 대조`
- **대상 파일 · 줄**:
  - `docs/reviews/wad_binder_screen_answer_20261208.md` L37: `끊김 규칙 (f_r/f_rc + |f_s|/f_sc + |τ_t|/τ_tc + |τ_b|/τ_bc ≥ 1 이면 영구 파단)`
  - `docs/reviews/wad_binder_force_explainer_20261208.md` L122: `f_r/f_rc + |f_s|/f_sc + |τ_t|/τ_tc + |τ_b|/τ_bc ≥ 1 이면 그 다리는 영원히 끊긴다 ... 그래서 끊김은 사실상 당김과 옆밀기가 정한다 (등록서 표현 '인장 · 전단 파단 지배').`
- **반례 (실코드 ↔ 상류 LAMMPS `098ffdefa525` 동작)**:
  1. Stage 2 · Stage 3 · Stage 5 결합제 런이 호출하는 `scripts/carbon_peel_stage2_run.py:105` (및 `scripts/carbon_peel_stage5_p1_closure_run.py:450`)의 명령은 `bond_style bpm/rotational overlay/pair yes smooth no break yes` 로 **`frame` 키워드가 생략**되어 상류 LAMMPS `098ffdefa525` 기본값 **`frame average`** 로 실행된다.
  2. 이 리포지토리 자체가 상류 소스(`src/BPM/bond_bpm_rotational.cpp:482`)와 2구 순수 압축 시험(`T1c`)으로 이미 확정 기록했듯(`docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md` L327 · L350 · L433 `RQ3BR-P201`; `scripts/req03_trackb_twosphere.py` L115 · L152–208 · L656–658), `frame average` 의 실제 파단 판정은 **`|f_r|/f_rc + |f_s|/f_sc + |τ_t|/τ_tc + |τ_b|/τ_bc ≥ 1`** 이다(상류 매뉴얼 `bond_bpm_rotational.rst:99` 의 절댓값 누락을 `stepB3_lammps_bpm_prereg_predictions.md` §1 이 그대로 옮긴 것).
  3. 두 문서처럼 부호 있는 `f_r/f_rc` 로 적고 `"당김과 옆밀기가 정한다"` 고 설명하면, 요청자와 교수님은 **압축(`f_r < 0`)에서는 다리가 끊기지 않고 전단 파단까지 억제한다**고 읽게 된다. 그러나 실제로 실행된 Stage 2/3/5 모델은 **압축에서도 인장과 대칭으로(`|f_r|/f_rc ≥ 1`, PVDF 1× 기준 5 nm 압축) 다리를 영구 파단**시키며(다리 건 뒤 0 MPa 재정착 및 단축 당김 중 횡방향 압축 포함), Stage 5 출력에서 압축 파단 수는 인장 파단과 분리 기록되지 않았다.
- **재현 명령**:
  ```bash
  python3 docs/reviews/agy_hit2frames_wadb_evidence_20261208/verify_hit2f_wadb.py
  ```
- **기대값 vs 실측값**:
  - 기대값: 문서 파단식이 실행 바이너리의 `|f_r|/f_rc` (대칭 압축 파단 포함) 와 일치하고, 설명 문서 §6 한계에 반영.
  - 실측값: `ans_L37_has_signed_fr=True`, `exp_L122_has_signed_fr=True`, `stage2_L105` = `frame` 미지정(`frame average`), `req03_L433` = `|F_r|/f_rc` 압축 파단 확인.
- **최소 수정안 (새 런 0건)**: `answer` L37 및 `explainer` L122 의 `f_r/f_rc` 를 **`|f_r|/f_rc`** 로 고치고, `"Stage 2–5 는 LAMMPS 기본 frame average 를 써서 압축에서도 대칭으로 끊긴다(상류 설명서 표기와 다름 · Stage 5 에서는 압축/인장 파단을 분리 기록하지 않음)"` 한 문장을 L122 및 `explainer` §6 에 추가한다.

---

### P2 (1건 — Part A 알려진 한계 · fail-closed 유지)

#### `HIT2F-P2-01` — `trace.csv` 에 `nan`/`inf` 셀이 있을 때 `cmd_run --orig` 의 `write_json(allow_nan=False)` 크래시
- **근거 표지**: `직접 재현`
- **대상 파일 · 줄**: `scripts/suyoung_2d_k02ul_frames.py` L411–413 (`compare_traces`), L454 (`write_json`), L549 (`cmd_run`).
- **반례**: 새 `trace.csv` 의 임의 수치 칸이 `"nan"` 또는 `"inf"` 이고 12-07 원본이 유한값(`"1.0"`)일 때, `compare_traces` 는 `fd["abs_diff"] = abs(fx - fy)` (`nan`/`inf`) 와 `fd["rel_diff"]` (`nan`/`inf`) 를 사전에 저장한다. 이후 `cmd_run` L549 가 `write_json(receipt, rc_obj)` (`allow_nan=False`) 를 호출하면 **`ValueError: Out of range float values are not JSON compliant`** 로 크래시(rc 1)해 `receipt.json` 과 `.verdict` 를 남기지 못하고 종료한다.
- **판정 경계 (왜 P1 이 아닌 P2 인가)**: 비정상 종료 `rc 1 != 0` 이므로 `check` 가 `start` 를 차단(fail-closed 유지)하고, 단독 CLI `compare` 도 `rc 4` 를 정상 반환하며, 정상 수치 런의 보고 숫자나 주장을 바꾸지 않는다.
- **재현 명령**: `python3 docs/reviews/agy_hit2frames_wadb_evidence_20261208/verify_hit2f_wadb.py` (`A3_CE_P2_01_NAN`, `A3_CE_P2_01_INF`).
- **기대값 vs 실측값**:
  - 기대값: `DIFFERENT` 영수증 JSON 기록 후 `rc 4` 종료.
  - 실측값: `write_json` 에서 `ValueError: Out of range float values are not JSON compliant: nan` / `inf` 발생(단독 CLI `compare` 는 `rc 4`).
- **권고 수정**: L412 직전에 `if math.isfinite(fx) and math.isfinite(fy):` 가드 2줄 추가.

---

### P3 (8건 — 경미·경계 한계)

| ID | 파트 | 근거 표지 | 내용 · 반례 · 기대 vs 실측 |
|---|---|---|---|
| `HIT2F-P3-01` | A | `직접 재현` | `suyoung_2d_k02ul_frames.py:419` `compare_traces(..., rows=N)` 는 부족 행(`n < int(rows)`)만 검사하고 초과 행(`len(dn) > int(rows)`)을 검사하지 않음. 반례: 3행 `new` vs 2행 `orig`, `rows=2` → `match=True` (`A3_CE_P3_01_EXTRA_ROWS`). 기본 `SMOKE=100` 은 내장 `prefix100_sha256` 이 초과 행을 잡으므로 비-100 사용자 지정 `SMOKE` + `--orig` 에서만 영향. |
| `HIT2F-P3-02` | A | `직접 재현` | `OMP_NUM_THREADS=""` (빈 문자열 export) 시 `k02f.sh:57` `chk_threads` 는 `✅` (`BAD=0`, `BASH_T2_EMPTY_OMP`) 를 찍지만, `suyoung_2d_k02ul_frames.py:39` `os.environ.setdefault` 는 빈 문자열을 `"1"` 로 덮지 않아 뒤이은 `smoke` 단계 `_check_threads()` 에서 실패(fail-closed 유지, `start` 미호출). |
| `HIT2F-P3-03` | A | `직접 재현` | `k02f.sh:246–260` `cmd_verify` 는 ① `orig` 와 `DIFFERENT` (`rc 4`) 이거나 도구 오류여도 종료 코드 **`rc 0`** 반환(`BASH_T6_VERIFY_DIFF`), ② `orig` 가 없을 때 `"원본 trace 없음 → 영수증 (sha256 · 12-07 기록) 로"` 라고 분명히 적되 디스크의 `out/$a/trace.csv` 를 재해시하지 않고 캐시 `.receipt.verdict` 를 그대로 출력(디스크 `trace.csv` 를 손상해도 캐시 `EXACT_MATCH` · `rc 0`, `BASH_T3_VERIFY_NO_ORIG_CORRUPT`). 또한 `block.txt` 마지막 줄이 `; bash k02f.sh status` 로 끝나 `check` 실패 시에도 블록 전체 `rc=0` (`BASH_T1_EMPTY_HOME`; 대화형 붙여넣기에는 무해, `check_ok`/`out`/`pids` 미생성 확인). |
| `HIT2F-P3-04` | A | `직접 재현 · 원자료 대조` | ① `K02F_CODE` 를 잘못된 폴더로 명시 지정해도 `k02f.sh:68–73` `candidates()` 가 `$HOME` 탐색 결과를 덧붙여 다른 일치 폴더로 폴백(`BASH_T5_K02F_CODE_FALLBACK`; 단 10/10 sha256 일치 폴더만 채택하므로 오코드 복사는 불가). ② `make_block.py:86` 이 `subprocess.run(["bash", "-n"], text=True)` 를 써 Windows+WSL 환경에서 CRLF 변환으로 `--check` 가 실패(바이너리 LF 전달 시 `rc=0`; Linux 대상). ③ `test_suyoung_2d_k02ul_frames.py` `D5`/`E*` 는 Linux UTF-8 로케일·`/proc` 전제(Windows cp949 에서 `UnicodeDecodeError`, hit2 는 Ubuntu WSL). ④ `k02f.sh:42` 해석기 부재 시 터미널 안내 줄이 `$0` 절대 경로를 `tilde` 치환 없이 출력(리포/로그 미저장), `k02f.sh:43` `sys.version_info[0:3]` 은 `releaselevel` 미검사. |
| `WADB-P3-01` | B | `원자료 대조` | `wad_binder_force_explainer_20261208.md:156` (§7 근거 표) 가 `"다리 건 뒤 재정착 · 당김 · σ 정의 · 바닥 벽"` 에 `carbon_peel_stage5_p1_closure_run.py L441 · L455 · L472–483 · L504 · L531–548` 을 인용했으나, `L441` 은 `special_bonds lj/coul 1.0 1.0 1.0` (JKR+BPM 중첩), `L531` 은 빈 줄이며 `σ = F/(A_app·1000)` 정의는 **`L550`** (`sig_start`) 및 후처리에 있다(`WADB_P3_01_LINES`). |
| `WADB-P3-02` | B | `직접 재현` | `wad_binder_screen_answer_20261208.md:197` (§c-2 #1) 의 `dt` 상한은 Ag 1구당 4–8 결합 · 굽힘 감쇠 `γ_b = 0.02√s` 만 반영한다. 전단 지렛대 회전 감쇠 `r² γ_s = 0.00135√s` 를 더하면 상한이 4.5–6.8% 타이트해져(`B4_AG`: 1× 8결합 `5.00e-6 µs`, 3× 10결합 `2.31e-6 µs < 2.5e-6 µs`), 권고안 B 의 `×3` (`dt = 2.5e-6 µs`, L186) 에서도 L198 이 예고한 짧은 사전 안정 시험이 필수적이다. |
| `WADB-P3-03` | B | `원자료 대조` | `answer` §b-5 ③ (L157 · L163) 은 Ngandjong 2021 (SJKR) 의 접점 힘(`36 nN`) 계산에 우리 무하중 JKR 접촉 반지름 `a_0 = 12.8 nm` 를 대입했다. SJKR 의 실제 접촉 면적은 기하 겹침 원 `π(2R*δ)` 로 무하중에서는 0 이며 압밀 하중 의존이다(자릿수 판정 `"같은 자릿수"` 자체는 유지되므로 괄호 주석 보완 권고). |
| `WADB-P3-04` | B | `원자료 대조` | `explainer` L40 이 설계 메모 §3 L90 을 인용해 `"Ag 단입자 정본 카드 없음"` 이라 적었으나, `litdb/papers/` 에는 `park2025_li_kinetics_agc_porous_interlayer_reservoir_free.md:143` (Table 1 모형 입력, refs 37–40: `E_Ag = 90 GPa [50 nm] · 70 GPa [200 nm]`, `ν_Ag = 0.37`) 와 `niu2019_fracture_toughness_model_solids.md:562` (벌크 Ag `G=29.6, B=103.8 GPa` → `E=81.1 GPa`) 가 있다. `"Ag 단입자 실측 정본 카드 없음"` 으로 표현을 좁히면 더 정확하다. |

---

## 2. 요청 질문별 명시 답변

### Part A (`hit2 K02 영상 프레임 블록`, A1–A6)

- **A1 (프레임 끔 비트 일치 · 켬 하위 클래스 무교란)** — **통과 (`직접 재현 · 원자료 대조`)**
  - `suyoung_planA_step2_driver.py:1283–1378` (`run_3b_arm`) 은 `CoupledMPMDEMState` 를 1회 생성하고 `state.step(height, ±v_wall)` 만 호출하며 `type(state) is CoupledMPMDEMState` 검사를 하지 않고, 초기 `generate_loose_polydisperse_packing` 이후 전역 난수를 소비하지 않는다.
  - `FrameRecorder` 는 `st.x`, `st.elastic` (`np.linalg.det`), `st.rigid.x`, `st.rigid.theta` 를 읽기·복사만 하며 `finally` 에서 `s2.CoupledMPMDEMState` 를 복원한다.
  - `CODE_FILES` 10/10 파일이 작업 트리 및 핀 커밋 `7b311b1e5` 와 SHA-256 완전 일치(`A1_CODE_FILES_COUNT=10`)하며 `driver.py` 도 같은 7개 엔진 파일만 `$RUN/code` 에서 적재한다.
  - 직접 재현 단위시험 `A1–A6 · B1–B5 · C1–C2 · D1–D4` 18건 중 17건 PASS · 1건 건너뜀(`C3`, 12-07 원본 묶음 부재; `A1_UNITTESTS_A_TO_D4`).
- **A2 (`check && start` 거짓 통과 경로)** — **통과 + 경미 한계 1건 (`직접 재현 · 원자료 대조`)**
  - `block.txt` (912줄 · 46,076 B · LF · md5 `e703c9880cbdcafa45c95f6c3ee3218c`) 는 `make_block.build(tool_text_synced())` 와 바이트 일치, `bash -n` 통과(`rc 0`), 빈 HOME 붙여넣기에서 `check` 실패 후 `start` 미호출(`check_ok=NO · out=NO · pids=NO`, `BASH_T1_EMPTY_HOME`).
  - 판 확인: `k02f.sh:43–45` 는 `K02F_VERSION_PROBE` 출력에 정확 일치(`=`)를 적용해 `3.14.40` · `2.5.50` 접두 공격을 모두 거부(`BASH_T4_VERSION_CHECK`: `py31440_BAD=1`, `np2550_BAD=1`, `exact_BAD=0`).
  - 스레드 변수: `suyoung_2d_k02ul_frames.py:39` 가 `import numpy` (L41) 전에 4변수를 설정한다. 단, 빈 문자열 export 시 `HIT2F-P3-02` 가 있으나 `smoke` 에서 fail-closed 차단된다.
  - 핀 10파일 SHA-256 · 디스크(`df -Pk ≥ 2 GB`) · 앞 100걸음 비트 일치(원본 부재 시 내장 `prefix100_sha256` 대조, 둘 다 없으면 `NO_REFERENCE` rc 3 으로 중단): 모두 거짓 통과 경로 없음 확인.
- **A3 (`verify` 18열 대조 누락 여부 · 원본 부재 표기)** — **P2 1건 + P3 2건 (`직접 재현`)**
  - `−0.0` vs `0.0`: 문자열 비교로 즉시 `DIFFERENT` (`kind=cell`, `abs_diff=0.0`) 탐지.
  - 머리 순서 바뀜: `TRACE_COLUMNS` 정확 리스트 일치 검사로 `kind=header` 탐지.
  - 전체 행 수: `rows=None` 시 `kind=row_count` 탐지. 단 `rows=N` 접두 비교는 초과 행 미검사(`HIT2F-P3-01`).
  - `NaN`/`Inf`: 단독 CLI `compare` 는 `DIFFERENT` (`rc 4`) 를 반환하지만, `cmd_run --orig` 에서는 `write_json(allow_nan=False)` 가 `ValueError` 로 크래시(`HIT2F-P2-01`). 동일 문자열 `nan` vs `nan` 은 일치 처리(12-07 원본에는 NaN 없음).
  - 원본 부재 표기: `k02f.sh:257` 이 `"원본 trace 없음 → 영수증 (sha256 · 12-07 기록) 로: $v"` 로 분명히 알리지만, 디스크 재해시 없이 캐시 `.verdict` 를 출력하며 `cmd_verify` 종료 코드가 항상 `rc 0` 이다(`HIT2F-P3-03`).
- **A4 (`~` 아래 sha256 탐색의 오선택 위험)** — **통과 + P3 1건 (`직접 재현 · 원자료 대조`)**
  - 모든 후보는 10/10 SHA-256 일치 검증(`verify_code`)을 거쳐 그 10파일만 새 `$RUN/code` 로 복사 후 재검증(`copy_code`)하므로 잘못된 코드나 이웃 파일 혼입 불가. 단 명시적 `K02F_CODE` 가 불일치해도 `$HOME` 탐색으로 자동 폴백한다(`HIT2F-P3-04`).
- **A5 (공개 리포 위생)** — **통과 (`직접 재현`)**
  - Part A 12개 파일 전수 검사: `total_CR=0`, 주소 · IP · 포트 · 계정 · 절대 홈 경로 · 동료 이름 실검출 **0건**(`A5_HYGIENE`).
- **A6 (`"개발 자료 · 판정에 쓰지 않음"` 표지)** — **통과 (`원자료 대조`)**
  - `frames_manifest.json` · `receipt.json` (`label="DEVELOPMENT_DATA_ONLY"`, `physics_result=False`, `purpose="VIDEO_FIGURE_ONLY"`, `used_for_verdict=False`, `SCOPE_NOTE`), `k02f.sh` check/status 배너, `block.txt` 머리말, `README.md` 모두 부착 확인(`A6_LABELS`). (개별 `.npz` 배열 파일 자체에는 문자열 라벨이 없고 짝 `frames_manifest.json` 에 수록.)

---

### Part B (`W_ad 요청1 두 문서`, B1–B7)

- **B1 (코드 · 덱 대조 및 단위 환산)** — **숫자·단위 일치, 줄 번호 P3 1건 (`직접 재현 · 원자료 대조`)**
  - 단위 환산(`1 nN = 1 pg·µm/µs²`, `1 kPa = 1 nN/µm²`, `1 MPa·µm² = 1,000 nN`, `1 nN·nm = 1 aJ`) · 시드 101 침대(`3,063`구 = `120` CNF + `1,797` CB + `1,146` Ag, 지름 `250/140/60 nm`, `V_agc_solid = 2.7115 µm³`, PVDF `8.88 vol%`, SBR `45.94 vol%`, 목 반지름 `29.3–36.6 nm`) · JKR 표 5행(`CB–CB 54.8 nN / 12.8 nm / 1.56 nm / 0.62 nm` 등 5/5 반올림 일치) · CNF 빔 강성 4항(`1.9635e7 / 7.5519e6 / 5.8999e4 / 7.6699e4`) · 결합제 `0.1×–100×` 표 · 선택지 D(`1.04% · 0.52 nm · 87,683 nN/µm · 45.6 nN · 11.8 aJ`) · Stage 5 허용 설정 칸(다리 수 파우치 `25–37` · 몰드 `494–599` · Ag–C `6,547–6,888`, 몰드 갈라진 곳 전부 `intralayer_AgC`, `wall_s` 비용 환산): 모두 코드·덱과 일치(`B1_BED`, `B1_JKR_TABLE`, `B1_CNF_BEAM`, `B1_B3_BINDER`, `B1_STAGE5_ALLOWED`).
  - `explainer` §7 L156 줄 번호 1건(`stage5 L441` vs `L550`)은 `WADB-P3-01` 로 기록.
- **B2 (litdb 정본 카드 대조 · Zhang 2026 선택 · `[미확인]` 표지)** — **통과 + P3 1건 (`원자료 대조`)**
  - 인용 15개 카드 전수(`15/15`)가 `origin/claude/friendly-meitner-lldvar` 정본에 존재하고, 인용 줄 번호와 수치(Jeong `18.5 MPa / 7.8% / 1.1 MJ/m³` 단위 오기 정정 · `41 gf/mm = 402 N/m`, Han `3.73 GPa / 31.8% / ≈9 MPa / ≈40 N/m`, de Vasconcelos `0.59→0.27 GPa` · `1.78±0.35 GPa / 0.043 GPa`, Kim 2026 출처 미기재 경고 `2.45 GPa / 55 MPa`, Park 2026 `0.78 / 14.31 MPa · 227 / ≈6 N/m`, Ge `300 MPa / 1.5e14 N/m³ / 1.67 · 0.5`, Zhang 2026 `xct_dem_cathode_calendering_peel_calibration` 정확 선택 및 `36 MPa / 72 kPa / λ=2 / 0.3 GPa / 0.0347 vs 0.17 MPa` 내부 불일치, Ngandjong `2 GPa / 70 MPa`, Sangrós `2e13 N/m² / 6e12 N/m³` → `3.3 m` 비정합 검산 · `1.78–2.78 MPa`, Varkey `2.5e13 / 1.875e13`, Sonzogni `34 / 240 mJ/m²` 1000배 경고, Kim 2026 CNF `14.2 N/m`, Lyu `1.67`) 모두 정본 카드와 일치.
  - 799장 전수 검색에서 SBR 인장강도 UTS 및 `45 °C` PVDF/SBR 결합제 물성 카드는 실제로 0건(`real_45C_binder_hits=0`) → `[미확인]` 표지 정당. Ag 탄성률 표현 1건은 `WADB-P3-04`.
- **B3 (같은 양끼리 비교 · 과장 여부)** — **통과 + P3 1건 (`직접 재현 · 원자료 대조`)**
  - ①–⑦ 바탕 분리가 명확하고, ②·③ 에 µm-입자 보정값 전이 금지(`§b-6`)를 분명히 적었다.
  - ⑥ `"계면 겉보기 강도 (상한)"` (`0.20–0.29 / 3.93–4.76 MPa`) 은 `"계면 다리 수 × f_rc ÷ 4 µm² (동시 순수 당김 상한 · JKR 뺌)"` 로 정의가 투명하다(실제 몰드는 `intralayer_AgC` 가 상한을 낮추고 JKR 피크 `0.5 nm` 와 SBR 피크 `40 nm` 는 변위가 분리됨을 §b-5 ⑥·§c-3 에 함께 제시).
  - ③ 의 Ngandjong SJKR `a_0` 대입 1건만 `WADB-P3-03` 으로 표기.
- **B4 (선택지 수치 한계 산술)** — **통과 + P3 1건 (`직접 재현`)**
  - 시간 간격 `∝ 1/√s` (`I_Ag = 4.271e-7 pg·µm²`, 4–8결합 `γ_b = 0.02√s` → `×3: 3.1–6.2`, `×10: 1.7–3.4`, `×30: 1.0–2.0`, `×100: 0.5–1.1 × 10⁻⁶ µs`), 100× 에서 강성 단독 상한 `> 10⁻⁵ µs` (`dt_kb(8)=3.77e-5`, `dt_kr(8)=3.88e-5`), 튀는 속도 상한 `v = √(2W/m_Ag) = 9.11 / 28.81 / 49.91 / 91.12 m/s`, VGCF `1,200 nN` 도달 배수 `37.7×` (SBR) / `60.9×` (PVDF), 당김 속도비 `600×`: 전부 산술 일치(`B4_AG`, `B4_VGCF_1200`). 전단 지렛대 감쇠 보정 1건은 `WADB-P3-02`.
- **B5 (설명 문서가 실제 모형 동작만 서술하는지 · 5분 가독성)** — **P1 1건 (`원자료 대조`)**
  - JKR 식 · `0.6931×` 힘 제어 절단 · 점탄성 감쇠 `F_d = -η m_eff a v_n` (`carbon_peel_twosphere_b2_lammps.py:170–175` 검증) · Mindlin `NULL 1.0 0.30` · 구름/비틀림 마찰 없음 · `overlay/pair yes` 중첩 · 당김 중 인공 끌림 없음 · 결합제 부피 빈 공간 · §6 11개 한계 및 5분 분량 구성은 모두 실제 코드와 일치하고 가독성도 우수하다.
  - **유일한 치명 불일치 = `WADB-P1-01`**: `answer` L37 과 `explainer` L122 의 파단식 `f_r/f_rc` (압축 비파단·인장+전단 지배 서술) 가 실제 실행 코드의 기본 `frame average` 대칭 압축 파단(`|f_r|/f_rc`) 과 충돌한다.
- **B6 (요청자 이름 · 미출판 자료 · 메일 부재)** — **통과 (`직접 재현`)**
  - 두 문서 모두 이메일 · IP · 포트 · 홈 경로 · 요청자 이름 · 미출판 자료 0건(`B6_B7_ANSWER`, `B6_B7_EXPLAINER`).
- **B7 (`23런 재확정 ③` 판정 지표 미포함)** — **통과 (`직접 재현 · 원자료 대조`)**
  - 두 문서 모두 7C 브래킷 · 6C 강도비 · 결합 판정 및 Stage 6–8 / 7B / 7C 결과 수치 0건(`answer` L17 은 미열람 선언 문장만 포함; `answer` L213 의 12-06 인계 요약 끝 줄 인용은 규칙 5 엄수를 위해 본 리뷰에서 열지 않아 `[미확인]`).

---

## 3. 닫힌 항목 / 안 닫힌 항목

| 닫힌 항목 | 안 닫힌 항목 |
|---|---|
| Part A 핀 10파일 대조 · `block.txt` 재빌드/md5/`bash -n`/빈 HOME fail-closed · 단위시험 A–D4 · NaN/Inf JSON 크래시 반례(`HIT2F-P2-01`) · `k02f.sh` 경계 5건 · 위생/표지(A1–A6) | hit2 실제 환경(`Python 3.14.4 · numpy 2.5.5`) 및 12-07 원본 묶음(`K02F_TEST_BUNDLE`)에서의 `C3`/`E8` 및 100걸음 비트 일치 실측 (서버 미접속 · 로컬 묶음 부재 `[미확인]`) |
| Part B 전체 산술 · 단위 환산 · JKR/CNF/결합제 표 · `litdb` 15장 + 799장 전수 `[미확인]` 검증 · 수치 한계 · 비누출(B1–B7) · BPM `frame average` 압축 파단 불일치(`WADB-P1-01`) 확정 | `WADB-P1-01` 수정 반영 후 Part B 재확인 · `answer` L213 의 12-06 인계 요약 끝 줄 문구 (`[미확인]` — 23런 ③ 격리 규율로 미열람) · 요청자 Q1(문헌 비교 바탕) 및 권고안 B(3런) 등록 |

---

## 4. 실행 명령 요약

- `git fetch origin claude/stoic-knuth-NObVQ-backup claude/friendly-meitner-lldvar`
- `git checkout -b agy/review-hit2f-wadb-1208 10d9f035ff7dc7e85478a0d86f452e55ebeb3046`
- `python3 -I -B -X utf8 docs/reviews/agy_hit2frames_wadb_evidence_20261208/verify_hit2f_wadb.py` (2회 연속 실행 · 바이트 동일 확인)
- 위 스크립트 내장 검증: `unittest` (`A_PinsAndArgs`, `B_Scripted`, `C_RealShortPrefix`, `D_Compare` D1–D4), `make_block.build(tool_text_synced())`, 로컬 `bash -n`, 로컬 빈 HOME `block.txt` 붙여넣기 및 `k02f.sh` 경계 시험(`T1`–`T6`), `carbon_peel_stage1_run.build_stage1_bed(101)`, `git ls-tree`/`git grep` (`origin/claude/friendly-meitner-lldvar` 799장), 전수 위생·CR 스캔.
