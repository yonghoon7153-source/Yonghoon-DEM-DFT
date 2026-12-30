# [AGY 독립 리뷰] MPM3D-SHEAR-1230 — HOLD (P1 1건 · 1줄 수정 후 GO 가능)

- **요청서**: `docs/reviews/rebuttal_mpm3d_shear_request_20261230.md` (좁은 재확인)
- **리뷰 핀**: `claude/stoic-knuth-NObVQ-backup` @ `0d557074fdfb0825aeabaeef8694cc3eb8f64392`
- **리뷰 가지**: `agy/review-mpm3d-shear-1230` (로컬 커밋만 · push 없음 · 도구/엔진 무수정)
- **검증 대상 파일 SHA-256 확인** (`원자료 대조`):
  - `scripts/suyoung_3d_shear_dev.py`: `c770ac6322f979f8ae964f727310c3debf0da67ee54c5d3ca6bfce5504aff78a`
  - `scripts/test_suyoung_3d_shear_dev.py`: `88cd2bf0b8f47ccc2b32f2eda983ef778e9eb33e9ef1fef523ac4b112cda8676`
  - `docs/data/suyoung_3d_shear_dev_20261230/README.md`: `8d2ad39539da3e94a3d5f05a87389f79b5f54af1c20bce630e9fe99cc130675f`
  - `scripts/suyoung_3d_engine_v2.py` (읽기 전용): `4ba7bd102d4f0c7c94b6cf37213822f9fa0dfd1021606f8c2d394b83f629414d`
- **표지**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `Antigravity (agy)` 독립 판정 (다른 리뷰어 판정문 미열람 · 요청서 §7 금지 경로 미열람)
- **증거 폴더**: `docs/reviews/agy_mpm3d_shear_evidence_20261230/`

---

## 0. 결론과 범위

**판정: `HOLD` (좁은 P1 1건 수정 및 회귀 시험 1건 추가 후 즉시 `GO` 전환 가능)**

- **HOLD 근거 (§6 기준 ③ — "이어하기가 답을 바꿀 때")**:
  - **`MS30A-P101` (P1)** [`직접 재현`]: `PathSchedule.update()`(`scripts/suyoung_3d_shear_dev.py` L725)가 Stage B 마지막 프레임에서 `super().update()` 이후 `s["phase"] == "hold"` 조건을 검사하는 바람에, 이미 `"unload"`로 전환된 상태에서 `servo_mean_frames > 1` 이동평균(`s["p_last"]`) 갱신이 건너뛰어지고 **마지막 단일 프레임의 원시 하중(`p_mean`)**이 `state_end_stage_B.npz`에 저장된다. 공식 기능(`PathSchedule.restore` `longer=True`)으로 Stage B를 연장 이어하기하면(`--resume ...state_end_stage_B.npz --hold-steps <증가> --allow-change`), 직통 실행과 **정확히 20의 배수 걸음(`100 -> 200`, 프레임 경계 동일)**에서도 재개 첫 프레임의 뚜껑 속도 부호가 반전(`+0.002807` vs `-0.004655`)되고 순간 압력 `+42.9%` 스파이크(`0.3553` vs `0.5078 GPa`), Stage B 평균 하중 **`+11.0%`**(`0.3645` vs `0.4046 GPa`), 최종 `p_lid` **`+73.9%`**(`0.2031` vs `0.3532 GPa`) 변화를 일으킨다. Stage ⑤의 `COMMON`은 `--servo-mean-frames 40`이며 `b_steps_eff = 23,106`(20의 비배수, 마지막 6걸음짜리 프레임)이므로 Stage B 연장 시 원시 6걸음 잡음이 40프레임 이동평균을 덮어쓰고 프레임 경계도 깨진다.
- **통과한 핵심 범위** (`직접 재현`):
  1. **공식 시험**: `scripts/test_suyoung_3d_shear_dev.py` **45/45 PASS** (586.8 s, CPU 1스레드, Taichi 1.7.3) + 핵심 mutant 표본 **8/8 `red` 적발**.
  2. **§6 ① (앞선 10개 항목)**: Stage ⑤의 `PathProgram` 경로에서 고쳤다고 보고한 항목은 모두 해소됨(엔진 미수정 2건 `MB30A-P204`·`MB30C-P101`의 우회도 Stage ⑤ 답 보호 확인; `SideProgram` 후속 hold의 감쇠 회계 잔존은 Stage ⑤ 미사용 경로로 P2).
  3. **§6 ② (네 팔 동등성)**: Arm ①(`smooth`) vs Arm ③(`rough`)은 설정 키 `friction` 1개만 다르고 `n_colours`·`damping_per_step`·`v_wall`·Stage 걸음 수가 모두 동일. Arm ②(`end_load_A` 분기) 및 Arm ④(`end_load_B` 분기)는 처음부터 돌린 실행과 **349/349 프레임 비트 단위 완전 일치**.
  4. **§6 ③ 일반 중단 복구**: 진행 중 일반 중간 프레임 `SIGTERM` 절단 7개 지점(`load A`, `stage A` 활성 전단·프레임 중 전단 종료 전/후·전단 후 유지, `load B`, `stage B` 활성 전단)은 **7/7 비트 단위 완전 일치**, 몰래 바꾼 설정 **19/19 거절**, 종료 단계 변경(`a_gpa`·`a_steps`·`a_shear`)은 `--allow-change`가 있어도 `STAGE_IS_OVER` 거절. (단, 프레임의 마지막 서브스텝 `frame_steps == n`에서 `SIGTERM`이 떨어지는 1/20 확률 경계에서 재개 프레임의 `stage`/`side_v` 메타데이터가 누락되는 **P2 `MS30A-P201`** 발견.)
  5. **§6 ④ (판을 낀 읽기)**: 답을 아는 표준 경우(6칸·8칸 고체 블록, 두 공 나란히/수직 적층, 공유 판 색상 16입자 침대)에서 `lid_height_um`·`porosity`·`solid_fraction`·`share_inside`·`am_share_lid/floor`·`p_inside_gpa` 모두 독립 NumPy 식과 `< 1e-4`, 기하·운동량 보존 `< 0.5%` 이내로 일치(극단 국부 2.4 GPa 6칸 기둥과 3~5칸 얇은 격자 평판의 `E._read_points` 띠 에일리어싱은 Stage ⑤ 80칸 침대에 영향 `< 1.3%`로 P2 기록).

---

## 1. 질문 A — 앞 요청 10개 항목 재검증 표

모든 판정은 선행 `agy_mpm3d_base_evidence_20261230/attack_b_shear_dev.py`의 `at_limit_*` 갱신 재실행(`probe_a_ten_items.py`), `probe_d_clean_followup.py`, 및 공식 45개 시험 재실행(`out_official_tests.txt`)의 직접 수치에 근거한다.

| 원장 ID | 짚은 결함 | 판정 | 근거 표지 | 재현 수치 (종전 → 새 도구) 및 평가 |
|---|---|---|---|---|
| `MB30A-P101` | 300 MPa에서 뚜껑만 밀리고 침대가 밀리지 않음 | **고쳐짐** (`plate_cells=3`, `mu_plate*p >= tau_y` 조건) | `직접 재현` | 공식 8칸 `Plates`: 판 없음 `0.324` (`-0.45`칸) → 3칸 판 **`0.990 / 1.007 / 0.995`** (`-0.45 / 0 / +0.25`칸). 독립 6칸 `probe_a` A1 (서보 0.30 GPa): 판 없음 `0.340 / 0.640 / 0.720` → 3칸 판 **`1.038 / 1.091 / 1.018`**, `tau_lid/tau_y = 0.980–1.010`, `at_limit_lid = 0.000`. 단 `plate_cells=2`는 `0.651–0.875`로 저하(C2, `MS30A-P202`). |
| `MB30A-P102` | 민 뒤 재가압 차례 없음 · 전단량 12% 과대 기록 | **고쳐짐** | `직접 재현` | `PathProgram` 4단계(`load A → stage A → load B → stage B`) 정상 완주(`probe_b` B1/B2). `ShearSchedule` 20% 높이 감소(`0.80 -> 0.64`, `probe_a` A2): 종전 `+11.6%` → 새 도구 `shear_after = 1.000383` vs 참적분 `1.000383` (**오차 `+0.0000%`**). |
| `MB30A-P204` | 감쇠 직접 줄 때 멈춘 판의 힘이 5% 낮음 (엔진 그대로) | **일부만 (우회 유효)** | `직접 재현` | 엔진 미수정(§0 범위 밖). 16입자 복합 침대 `PathProgram` (`damp_hold=0.05`): `hold_steps=600` (`probe_d` D2)에서 Stage B 압축 중 평균 `p_in - p_lid = +7.13%` (무전단) / `+5.95%` (전단), 정착 말미 10프레임 **`+0.15% / -0.76%`** 수렴 (`hold_steps=400` `probe_a` A3에서는 평균 `+10.25% / +8.13%`, 말미 10프레임 `-3.35% / -2.50%`). 서보는 여전히 `p_lid_gpa`를 읽으나 네 팔 모두 동일 세로 감쇠(`upright=True`)이며 비교·판독을 정착 창 `p_inside_gpa` 기준으로 수행하면 ⑤의 답을 지킴. |
| `MB30A-P207` | 마찰 없는 바닥을 `slipping_floor = 1`로 적음 | **고쳐짐** | `직접 재현` | `probe_a` A0 (`mu_floor=0, mu_lid=0.5`): `WallNodes` `s_floor_at_limit = 0.000000` (`s_floor = 1.0`), `ShearEngine.frame()["at_limit_floor"] = None` (종전 `1.0000` 완전 해소). |
| `MB30C-P301` | 한계 도달(`|t|=mu*j`, 미끄럼 0)을 미끄러짐으로 혼동 | **고쳐짐** | `직접 재현` | 필드명을 `at_limit_lid` / `at_limit_floor` ("하중 가운데 마찰 한계에 닿은 몫")로 개명. `probe_a` A0: `|t| < mu*j` → `0.0000`, `|t| = mu*j` (미끄럼 0) → `1.0000`, 미끄럼 발생 → `1.0000`로 새 정의와 정확히 일치. |
| `MB30A-P208` | 옆으로 미는 동안 감쇠 전부 꺼짐 | **고쳐짐** (`PathProgram` 완전; `SideProgram` hold 회귀는 P2) | `직접 재현` | 종전 반례(`mu_lid=0, mu_floor=0.5`, 미세 `side_v = 1e-9*c_p`, `probe_a` A0): 종전 `d_damping = 0.000e+00` → 새 도구 **`+1.1969e-03`**. 공식 `Damping` 시험: 옆 속도 손실 `5.8e-07`, 세로 진동 차 `7.2e-05`. `PathProgram`은 Stage A/B 전 구간 모든 팔에 `upright=True` 고정. |
| `MB30A-P209` | 일의 장부 23% 불일치 | **일부만 (`PathProgram` 고쳐짐 · `SideProgram` hold 잔존)** | `직접 재현` | 정지 블록 400감쇠걸음(`probe_a` A0): `PathProgram` (`upright=True`) `rem_delta = +0.304% of E_el` (공식 `Damping`: `-1.8e-06`), 공식 `Book` 조용한 2구 `-0.50%` (종전 `-23%` 해소). 그러나 **`SideProgram` 전단 종료 후 hold(`upright=False`)**는 여전히 E의 구 감쇠 회계를 써 **`rem_delta = -21.128% of E_el`** (`MS30A-P203`, Stage ⑤ 미사용 경로). 또한 2구 AM+SE 전단 잔차는 속도 의존(`v_side = 0.001/0.002/0.004*c_p` → `drem/dW_shear = +7.66% / +12.84% / +19.79%`, 총일 대비 `-3.24% ~ -2.36%`, README §6 알려진 한계와 부합). |
| `MB30C-P101` | 뚜껑 반 칸 통과 시 판 힘 뜀 (엔진 그대로) | **일부만 (우회 유효)** | `직접 재현` | 엔진 미수정(§0 범위 밖). 공식 `Layer`(판 없음) `-0.0010 / -0.0104`칸. 독립 `probe_a` A3(**3칸 판 포함 8칸 평판** `PathProgram` 하중 제어): 반 칸 위(`frac=0.5223`)·아래(`frac=0.4235`)에서 판 압축 포함 정지 높이 오차 **`+0.0023 / +0.0027`칸**(판 미보정 `-0.0084 / -0.0080`칸). 동적 반 칸 통과(`12.50`) 시 `p_lid`는 일시 요동(`0.322 -> 0.228 -> 0.427 GPa`)하지만 `p_inside`는 단조 증가(`0.277 -> 0.386 GPa`)하고 `servo_mean_frames=40`이 과도 진동을 평활화해 ⑤ 답을 보호함. |
| `MB30C-P204` | 마지막 칸 전단 한계 범위 과소 기재 | **고쳐짐** | `직접 재현` | 공식 `Yield`: 정지 기준 `+0.00`칸 `0.9219`, `-0.45`칸 `0.5557` 확인(도구 독스트링·README `0.92–0.50`과 일치), 3칸 판으로 우회 검증 완료. |
| `MB30C-P205` | 다 민 뒤 유지 중 한 걸음 더 밀림 | **고쳐짐** | `직접 재현` | `probe_a` A2: `ShearSchedule`·`PathSchedule` 모두 `sheared=True` 이후 높이를 상하 변동시켜도 추가 옆 걸음 **`0`회** (`got = 1.000383`, `0.199913`). |

---

## 2. 질문 B1 / B2 / B3 검증

### B1. 네 팔의 같음 (`probe_b_arms_resume_sag.py`)
1. **README `COMMON` 명령 수치 감사** (`원자료 대조` · `직접 재현`):
   - `cells=8, lx=20 µm, sigma_y_se=0.426, mach=0.01, slow_factor=0.25, servo_kp=10, servo_mean_frames=40, stage-a-steps=140000, hold-steps=14000, stage-speed=0.25`:
   - `dt = 1.658457e-4`, `v_wall = 0.060890`, `v_slow = v_side = 0.015222`.
   - 실효 걸음 수: `a_steps_eff = 231,062` (README "약 234,000"과 근사), `b_steps_eff = 23,106` (**20의 배수 아님, 나머지 6걸음**).
   - `SERVO_TOO_FIRM`: `firm = 33.930 < 2*40 - 1 = 79` → 통과.
   - `STAGE_TOO_SHORT`: Stage A(`shear=1.0`)·Stage B(`shear=0.1`) 허용 최대 침대 높이 **`11.667 µm`** (README `11.7 µm`와 일치). 단, 초기 침대 높이 `lz = 18 µm > 11.67 µm`이므로 **Arm ②를 step 0에서 단독 실행하면 `STAGE_TOO_SHORT`로 거절**되며, 설계대로 ③의 `end_load_A` 상태에서 분기해야만 실행 가능하다.
   - Rayleigh 감쇠 `per_step`: 판을 낀 `bed.z_lid0 - bed.z_floor = (18 + 0.75)/20`을 쓰므로 판 없음 대비 `0.9600`배(`1.692e-4` vs `1.762e-4`, `-4.0%`). 네 팔 모두 `--plate-cells 3`으로 동일하므로 팔 간 비대칭은 없다.
2. **네 팔 동등성 및 분기 일치성** (`직접 재현`, 16입자 복합 침대 `3 AM + 13 SE`, `cells=4, plate_cells=3`):
   - **Arm ①(`smooth`, `mu_plate=0`) vs Arm ③(`rough`, `mu_plate=1`)**: 영수증 `settings` 차이 키 = **`['friction']` 1개뿐**. `n_colours` (`[3, 13, 2]`), `damping_per_step`, `v_wall`, `upright=True`, Stage A/B 걸음 수(`2422`, `646`) 모두 완전 동일.
   - **Arm ②(`low`) 분기(`rough.state_end_load_A`) vs 처음부터 실행**: **349/349 프레임 비트 단위 완전 일치 (`EXACT EQUAL = True`)**.
   - **Arm ④(`high`) 분기(`rough.state_end_load_B`) vs 처음부터 실행**: **349/349 프레임 비트 단위 완전 일치 (`EXACT EQUAL = True`)**.
3. **둘째 누름(`load B`) 길이 차이의 영향** (`원자료 대조` · `직접 재현`):
   - `toy_arms_output.txt`에서 `low` `5,080`걸음 vs `rough` `10,180`걸음(`smooth` `6,800`), 본 검증 16입자 침대에서 `smooth` `380`걸음 vs `rough`/`low` `1,220`걸음으로 나타남.
   - 이는 도구 설정 비대칭이 아니라 **Stage A 종료 시점의 침대 높이·치밀도 차이**가 0.1→0.3 GPa 저속 가압 거리를 줄인 물리적 결과다. 다만 `load B`는 `damp=0` 비감쇠 저속 가압이므로, `load B` 길이가 2배 다른 팔 간에는 Stage B 진입 시점의 동적 잔류 운동에너지와 초기 과압(3프레임 연속 `>= 0.3 GPa`) 크기가 달라질 수 있다(`추론`). Stage B 말미 충분히 정착된 창에서 비교하고 `p_inside_gpa` 일치 여부를 함께 점검하면 견줌을 뒤집지 않는다.

### B2. 이어하기 (`probe_b_arms_resume_sag.py`, `probe_d_clean_followup.py`)
1. **정상 중간 절단 (7개 지점)** (`직접 재현`):
   - `load A` 중(fsteps=14), `stage A` 활성 전단 중(10), `stage A` 프레임 중 전단 종료 직전(3) 및 직후(18), `stage A` 전단 완료 후 유지 중(12), `load B` 중(12), `stage B` 활성 전단 중(11) — **7/7 모든 프레임 비트 단위 완전 일치 (`EXACT_ALL_FRAMES = True`)**.
2. **몰래 바꾼 설정 거절** (`직접 재현`):
   - `--allow-change` 없이 `end_load_A`에서 19개 설정(`mu_floor`, `mu_lid`, `mu_plate`, `plate_cells`, `a_gpa`, `a_steps`, `a_shear`, `b_shear`, `stage_speed`, `shear_angle`, `servo_mean_frames`, `servo_kp`, `slow_at`, `slow_factor`, `damp_hold`, `target_gpa`, `hold_steps`, `platen_mach`, `transfer`)을 하나씩 바꿔 재개 시도 → **19/19 전부 거절** (`plate_cells`는 `STATE_OF_ANOTHER_BED`, 나머지 18개는 `STATE_WITH_OTHER_RULES`).
   - `--allow-change "force"`를 주고 `end_load_B`에서 이미 끝난 Stage A 항목(`a_gpa`, `a_steps`, `a_shear`) 변경 시도 → **3/3 `STAGE_IS_OVER`로 거절**. 반면 Stage B에도 걸리는 공유 파라미터(`stage_speed`, `servo_mean_frames`, `mu_plate`)는 사유 기록 후 허용됨.
3. **발견된 이어하기 결함 2건** (`직접 재현`):
   - **`MS30A-P101` (P1 — HOLD)**: Stage B 연장 이어하기(`longer=True`) 시 `servo_mean_frames > 1` 이동평균(`s["p_last"]`)이 마지막 프레임 원시 압력으로 덮어쓰여 궤적·답 변조(§4 상세).
   - **`MS30A-P201` (P2)**: `SIGTERM`이 프레임의 마지막 서브스텝(`frame_steps == n`, 발생 확률 5%)에 도달 시 재개 프레임의 `stage` 누락(`None`), `side_v = [0, 0]`, `nodes_one/two = 0`, `list_use = 0.0` (물리 상태는 일치, §4 상세).

### B3. 하중의 처짐: 편향 방향과 Stage ⑤ 사전 등록 허용폭 권고 (`probe_b` B3, `probe_e`)
1. **편향 방향** (`직접 재현`):
   - 하중 처짐은 전단에 의한 치밀화(기공률 감소)를 **과소평가(보수적·귀무 방향, 기공률을 높게 보이게 함)** 시킨다.
   - 16입자 침대 동일 전단량(`a_shear = 0.12`, Stage A `4,500`걸음, `servo_kp=5, mean=20`):
     - 무전단: `pA_lid = 0.0772`, `porA_end = 0.4627`, `loadB = 1,140`
     - `4× v_slow`: `pA_lid = 0.0773` (**활성 창 `active p_lid = 0.0000`!**), `porA_end = 0.4627` (전단 효과 완전 소실)
     - `2× v_slow`: `pA_lid = 0.0773` (**`active = 0.0000`!**), `porA_end = 0.4629` (`+0.0002`, 무전단보다 오히려 높음)
     - `1× v_slow`: `pA_lid = 0.0773` (`active = 0.0433`), `porA_end = 0.4619` (`-0.0008`)
     - `0.5× v_slow`: `pA_lid = 0.0769` (`active = 0.0694`), `porA_end = 0.4575` (**`-0.0052`, 치밀화 신호 6.5배 증가**, `loadB = 1,060`)
   - **원인 둘**: (i) 활성 전단 중 수직 하중이 꺼지면 수직 압축력뿐 아니라 판-침대 마찰 상한(`mu * p`)까지 줄어 전단 전달 자체가 약화됨(`probe_e` Stage A 전달비 `0.270`), (ii) `servo_mean_frames = 40`은 Stage A 진입 직후 ~40프레임(800걸음) EMA 지연을 일으켜 초기 하중 꺼짐을 증폭(`kp=10, mean=40`에서 `active p_lid`가 `0.0433 -> 0.0141`로 더 깊게 꺼짐).
   - **영수증 함정**: `schedule.stages[k].p_mean_gpa`는 Stage 전체 평균이므로 전단이 Stage 전반부에 일찍 끝나면 `4×` 속도에서도 `pA_lid = 0.0773`으로 무전단(`0.0772`)과 구별되지 않지만 실제 활성 전단 창 평균은 `0.0000 GPa`였다. 따라서 등록 허용폭은 **반드시 활성 전단 창(`|side_v| > 0`)을 따로 잘라** 규정해야 한다.
2. **Stage ⑤ 사전 등록 허용폭 권고(숫자)**:
   - **활성 전단 창(`|side_v| > 0`) 평균 `p_inside_gpa` (및 `p_lid_gpa`)**: 목표 하중 대비 **`±5%`** (Stage A `0.095–0.105 GPa`, Stage B `0.285–0.315 GPa`) 권고, **10% 초과 이탈 시 불합격(`stage_speed` 반감 후 재실행)**. 전단 팔과 무전단 팔(③) 간 활성 창 평균 `p_inside_gpa` 차이 **`<= 5%`**.
   - **심각 처짐·이격 금지**: 진입 천이(처음 40프레임) 이후 활성 전단 프레임 중 `p_lid_gpa < 0.80 * target` 비율 **`<= 2%`**, `p_lid_gpa == 0` 프레임 **`0건`**.
   - **비교 판독 창(Stage A·B 말미 정착 구간, 마지막 10~20% 프레임) 평균 `p_inside_gpa`**: 목표 대비 **`±2%`** (`Stage A: 0.098–0.102`, `Stage B: 0.294–0.306 GPa`), 네 팔 간 차이 **`<= 2%`**.
   - **전단 전달률 보조 기준(`Δbed_shear / Δlid_shear`)**: Stage B(0.3 GPa) **`>= 0.85`**; Stage A(0.1 GPa)는 사전 스모크로 확인하되 **`>= 0.50`** 미만이면 판 헛미끄러짐 경보.

---

## 3. 질문 C1 / C2 검증

### C1. 판을 낀 읽기 (`probe_c_plates_readings_transfer.py`, `probe_e_granular_and_shared.py`)
답을 아는 소형 경우에서 도구 읽기를 독립 NumPy 입자 적분 및 기하·운동량 참값과 대조했다(`직접 재현`):

| 경우 | `h_tool` vs 실제 내측 간격 | `porosity` / `solid_fraction` vs 독립 NumPy | `p_inside` vs `p_lid` (및 독립 NumPy) | `sum(body_lid/flr)` vs `p_lid/flr` | 판정 |
|---|---|---|---|---|---|
| 6칸 고체 SE 블록 + 3칸 판 (`0.3 GPa`) | `-0.166%` (`0.9900` vs `0.9916 µm`) | `por` 일치 (`0.000%`), `phi` `1.00185` vs `1.00185` | `0.3133` vs `0.3132` (`+0.03%`) | `0.3047/0.3058` vs `0.2861/0.2882` (공식 운동량 차 `2.5e-8`) | 통과 |
| 1층 평판 (2/3/4/5/6/8칸) + 3칸 판 | `-0.44%` (2c) ~ `-0.14%` (8c) | `phi = 1.0063` (2c) ~ `1.0016` (8c), NumPy 완전 일치 | **3c `-29.79%`**, **5c `-16.27%`**, 2c `+16.42%`, 6c `+1.96%`, 8c `-3.26%` (원인: `E._read_points`의 이산 입자층 `[0.25, 0.75]` 띠 에일리어싱; NumPy 식 자체와는 `< 1e-4`) | `-2.88% ~ +5.99%` (잔류 탄성파 포함) | 통과 (얇은 층 에일리어싱 = `E` 고유 성질, P2 기록) |
| 공 2개 (AM+SE) 나란히 | `+0.11%` (`0.9000` vs `0.8991 µm`) | `phi = 0.30899` vs `0.30899` | `p_in = 0.2983` vs `0.2983`, `share_in = [0.8983, 0.1017, 0.0]` | `body_lid -3.32%`, `body_flr -0.02%`; `am_lid=0.9051, am_flr=0.8971` | 통과 |
| 공 2개 (AM+SE) 수직 적층 | `+0.38%` (`1.9000` vs `1.8928 µm`) | `phi = 0.24465` vs `0.24465` | `p_in = 0.0381` vs `0.0381`, `share_in = [0.5405, 0.4595, 0.0]` | **`am_lid=1.0000`, `am_flr=0.0000`** (정확). 단 정지 직후 상부 자유 탄성판이 벽에서 미세 반발(`p_lid=0.0` vs `body_lid=0.0316`) | 통과 |
| 공유 판 색상(`n_colours=(3,13,1)`, `plate=[16,16]`) 16입자 0.3 GPa (`probe_e`) | `h = 1.793 µm (7.17c)`, `shared_nodes = 0` | `phi = 0.6144`, 판 항목 `0.0` 확인 | `p_in = 0.2976` vs `p_lid = 0.3046` (`-2.3%`) | `sum_body_lid = 0.3039` (**`-0.25%`**), `sum_body_flr = 0.3036` (**`+0.09%`**) | 통과 |
| 국부 고응력 AM 기둥 (1/9 면적, 국부 `~2.4 GPa`, 높이 6칸) | **`-6.14%`** (`1.3968` vs `1.4882 µm`) | 판 내면 국부 압입 `0.056c + 0.073c = 0.129c` (독스트링 `0.01c`의 **12배**) + `local_gap` 모서리 겹침 `0.236c` | `p_in / p_lid = 1.0767` (`+7.67%`, 짧은 6칸에서 `h_tool` 과소 때문) | `body_lid = 0.2714` vs `p_lid = 0.2684` (`+1.1%`) | 80칸 Stage ⑤ 침대에서는 `< 0.5%` → P2 (`MS30A-P204`) |
| 판 포함 탈압(`stop_after="unload"`, `probe_c` #5) | `h: 1.311 -> 1.878 µm` | `status=OK, detached=True, detach_step=339, recontacts=0` | `final_p_lid=0.000000`, `final_p_in=0.000060` | 정상 이격 완료 | 통과 |

### C2. 판이 넘기는 전단 (`bed_shear / lid_shear`) 붕괴 조건 (`probe_c`, `probe_d`, `probe_e`)
기준선(300 MPa 8칸 고체 SE 블록, `plate_cells=3, mu_plate=1.0`): 공식 `0.990 / 1.007 / 0.995` vs 판 없음 `0.324` (`직접 재현`). 다음 4가지 조건에서 1에서 크게 이탈함을 정량 확인했다(`직접 재현`):

1. **판이 두 칸일 때 (`plate_cells = 2` vs `3` vs `4`, 0.30 GPa 6칸 SE 블록)**:
   - `plate_cells = 2`: **`0.875 (-0.45) / 0.746 (+0.00) / 0.651 (+0.25)`** — **최대 `-34.9%` 손실**! (벽 2차 B-스플라인 지지 영역 1.5–2칸이 2칸 판을 관통해 침대 상단에 벽 구속 누설. `with_plates`가 `cells >= 2`를 허용하지만 2칸은 부적절 → P2 `MS30A-P202`.)
   - `plate_cells = 3`: `1.038 / 1.091 / 1.018` (8칸 공식 `0.990 / 1.007 / 0.995`), `plate_cells = 4`: `1.005 / 1.062 / 0.997`.
2. **판의 마찰이 작을 때 (`mu_plate` 스윕, 6칸 SE 블록, `tau_y = 0.2460 GPa`)**:
   - **0.30 GPa** (고착 임계 `mu_crit = tau_y / p = 0.82`): `mu_plate = 0.1 / 0.2 / 0.5 / 0.8 / 1.0` → 전달비 **`0.045 / 0.088 / 0.228 / 0.503 / 1.079`**. `mu_plate * p < tau_y`이면 판-침대 경계가 쿨롱 한계에서 미끄러져 침대는 탄성 전단(`mu*p/G`)만 받고 멈춤.
   - **0.10 GPa** (`mu_crit = 2.46`): `mu_plate = 0.2 / 0.5 / 1.0` → **`0.028 / 0.049 / 0.066`** (연속체 블록에서는 `mu_plate=1.0`도 미끄러짐; 입상 침대는 입자 간 마찰 `0.5 < 1.0` 및 국부 접촉압 집중으로 재배열 전단이 가능).
3. **판과 닿은 넓이가 작을 때 (0.30 GPa 박스 평균, `mu_plate=1.0, plate_cells=3`)**:
   - 면적비 `100%` 기둥 **`1.019`** → `44%` 기둥 **`0.780`** (`-22%`) → `25%` 기둥 **`0.888`** (`-11%`) → 단일 SE 구 **`0.848`** (`-15%`). 자유 측면 굽힘·기울어짐·국부 접촉 패치 항복으로 `1`에서 11–22% 이탈.
4. **성긴 입상 침대 (`3 AM + 13 SE`, `mu_plate=1.0, plate_cells=3`, `probe_e`)**:
   - Stage A (목표 0.10 GPa, 성긴 `phi = 0.531`, 활성 창 `p_lid = 0.0351 GPa` 처짐 동반): **`ratio = 0.2701`** (`d_bed_sh = 0.0270 / d_lid_sh = 0.1000`, `-73%` 손실).
   - Stage B (목표 0.30 GPa, 조밀 `phi = 0.614`, 활성 창 `p_lid = 0.2654 GPa`): **`ratio = 0.9408`** (`0.0470 / 0.0500`)로 회복. 즉 **성긴 침대 + 하중 처짐**이 결합되면 판이 침대 위에서 헛미끄러진다.

---

## 4. 새 지적 목록 (P1 · P2 · P3)

### `MS30A-P101` [P1 · HOLD] — Stage B 연장 이어하기(`longer=True`) 시 `servo_mean_frames > 1` 이동평균(`s["p_last"]`) 파손 → 답 변조
- **근거**: `직접 재현` (`probe_d_clean_followup.py` D1, `probe_b_arms_resume_sag.py` B2 `cut 9a`)
- **위치**: `scripts/suyoung_3d_shear_dev.py` L725 (`if stay and s["phase"] == "hold" and self.side.servo_mean_frames > 1:`)
- **기대값 vs 실제값**:
  - 기대값: `hold_steps_eff = 100 -> 200` (정확히 20의 배수) 연장 이어하기가 직통 `200`걸음 실행과 비트 단위 일치.
  - 실제값 (순수 `PathSchedule`, `mean=10, kp=2.0`): `p_last = 0.303000` (EMA) vs `0.330000` (원시값) → 재개 첫 프레임 `lid_v` **`+0.000050` vs `+0.000500` (10.00배)**.
  - 실제값 (`run_bed` 4칸 블록+3칸 판, `mean=10, kp=1.0`, 정확히 20의 배수 `eff 100 -> 200`): `saved p_last = 0.116532` (직전 프레임 원시 `p_lid`), 재개 첫 프레임(step 1132) `lid_v` **`+0.002807` vs `-0.004655` (부호 반전)**, `p_lid` `0.3553` vs `0.5078 GPa` (**`+42.9%`**), 최종 `p_lid` `0.2031` vs `0.3532 GPa` (**`+73.9%`**), Stage B 평균 하중 `0.3645` vs `0.4046 GPa` (**`+11.0%`**).
  - 부가 문제 (`cut 9a`): Stage ⑤의 `b_steps_eff = 23,106`처럼 20의 비배수인 Stage B를 연장하면 마지막 부분 프레임(`6`걸음) 때문에 프레임 경계(`step 771` vs `772`)도 어긋남.
- **재현 명령**:
  ```bash
  TI_SKIP_VERSION_CHECK=ON python3 -B docs/reviews/agy_mpm3d_shear_evidence_20261230/probe_d_clean_followup.py
  ```
- **수정 제안**: L725를 `if stay and self.side.servo_mean_frames > 1:`(Stage B 종료 후 `p_last`에도 EMA 유지; Stage A 종료 후 `load B`는 첫 프레임이 `p_last`를 덮어쓰므로 무해)으로 고치고, `Stages.test_what_is_over_cannot_be_changed`에 `mean=5` 연장 일치 시험을 추가한다. 또한 Stage ⑤ `hold-steps`는 `hold_steps_eff`가 20의 배수가 되도록 잡거나 연장 시 프레임 경계 차이를 문서화한다.

### `MS30A-P201` [P2] — 프레임 마지막 서브스텝(`frame_steps == n`) `SIGTERM` 재개 시 프레임 메타데이터(`stage`, `side_v`, 격자 통계) 손상
- **근거**: `직접 재현` (`probe_b_arms_resume_sag.py` B2 `cut 8`)
- **위치**: `scripts/suyoung_3d_engine_v2.py` L1996–2003 + `scripts/suyoung_3d_shear_dev.py` L563–576
- **기대값 vs 실제값**:
  - 기대값: `stopped_step=420 (fsteps=20)`에서 재개 시 frame 20이 직통 실행과 동일.
  - 실제값: `sim.run(20 - 20 = 0)`이 0걸음 실행되어 `PathSchedule.move` 미호출 → frame 20에서 **`stage: 'A' -> None`**, **`side_v: [0.091335, 0.0] -> [0.0, 0.0]`**, `nodes_one: 112 -> 0`, `nodes_two: 96 -> 0`, `list_use: 0.5556 -> 0.0`. 물리 상태(`FINAL_PHYS_EQ=True`)는 동일하나 하류 분석이 `r.get("stage") == "A"`로 필터링할 때 해당 프레임이 탈락한다(Slurm preemption당 1/20 = 5% 확률).
- **재현 명령**: `TI_SKIP_VERSION_CHECK=ON python3 -B docs/reviews/agy_mpm3d_shear_evidence_20261230/probe_b_arms_resume_sag.py`
- **수정 제안**: `PathSchedule.restore()`에서 `self.sim.stage = STAGES[self.half]` 및 직전 `side_v`를 복원하거나, `PathSchedule` 문맥에서 `frame_steps == n`일 때 `stage`가 누락되지 않게 `ShearEngine.frame()`에서 `stage`를 안전하게 채운다.

### `MS30A-P202` [P2] — `with_plates`가 허용하는 최소 두께 `plate_cells = 2`에서 전단 전달비 `0.651–0.875`로 급락
- **근거**: `직접 재현` (`probe_c_plates_readings_transfer.py` C2 #4)
- **위치**: `scripts/suyoung_3d_shear_dev.py` L354 (`if cells < 2:`)
- **기대값 vs 실제값**: 300 MPa SE 블록에서 `plate_cells = 3`은 `1.018–1.091`, `4`는 `0.997–1.062`이나 `plate_cells = 2`는 **`0.875 (-0.45) / 0.746 (+0.00) / 0.651 (+0.25)`** (최대 `-34.9%`). Stage ⑤는 `--plate-cells 3`을 쓰므로 비차단이나, 최소 허용치를 `3`으로 높이거나 2칸 경고를 독스트링에 명시할 것을 권고한다.

### `MS30A-P203` [P2] — `SideProgram` 전단 종료 후 `hold` 구간은 여전히 구 감쇠 회계(`rem_delta = -21.1% E_el`) 사용
- **근거**: `직접 재현` (`probe_a_ten_items.py` A0)
- **위치**: `scripts/suyoung_3d_shear_dev.py` L477 (`self.vertical = self.damping > 0.0 and (self.upright or (self.rough and any(side)))`)
- **기대값 vs 실제값**: `PathProgram` (`upright=True`) 정지 400걸음 `rem_delta = +0.304% of E_el`인 반면, `SideProgram` 전단 종료 후 hold(`upright=False, side=(0,0)`)는 `rem_delta = -21.128% of E_el`. Stage ⑤는 `PathProgram`만 사용하므로 비차단.

### `MS30A-P204` [P2] — 국부 고응력 AM 접촉 시 판 내면 압입이 독스트링 추정(`0.01`칸)보다 약 10배 큼 · 얇은 층 `p_inside` 에일리어싱
- **근거**: `직접 재현` (`probe_c_plates_readings_transfer.py` C1 #2, #4)
- **수치**: (a) 1/9 면적 2.4 GPa AM 기둥에서 판 내면 압입 `0.129`칸(독스트링 균일 300 MPa 추정 `0.01`칸의 12배) + 모서리 겹침 `0.236`칸 → 짧은 6칸 기둥에서는 `h_tool -6.14%`, `p_in +7.67%` (단 80칸 Stage ⑤ 침대에서는 `< 0.5%`), (b) 3칸·5칸 1층 평판에서 `E._read_points` `[0.25, 0.75]` 이산 층 에일리어싱으로 `p_in`이 `-29.8% / -16.3%` 편차(80칸 침대에서는 `< 1.3%`).

### `MS30A-P301` [P3] — Stage A 진입 직후 `servo_mean_frames = 40` EMA 지연으로 초반 800걸음 하중 꺼짐 심화 · `load B` 비감쇠 길이 차이
- **근거**: `직접 재현` (`probe_b_arms_resume_sag.py` B3)
- **수치**: `kp=5, mean=20` 대비 `kp=10, mean=40`에서 진입 직후 40프레임 EMA 지연으로 활성 전단 창 `active p_lid`가 `0.0433 -> 0.0141 GPa`로 더 깊게 꺼짐. Stage A가 `231,062`걸음으로 긴 Stage ⑤에서는 비중이 작으나(`0.35%`), Stage B(`23,106`걸음)에서는 `3.5%`를 차지하므로 스모크 시 초반 50프레임 하중 궤적을 확인해야 함.

---

## 5. 질문 D — ⑤ 등록 전 꼭 돌릴 시험 하나

**권고 시험 1개: `MS30A-P101` 1줄 수정 후, GPU(`arch='cuda'`, `transfer='double'`)에서 실제 8칸 등록 침대(20×20×18 µm, `plate_cells=3`, `n_colours=(8, 18, 1)`)로 `load A → Stage A 초반 3,000–4,000걸음` 짧은 스모크 1회 (`rough` + `low` `stage_speed=0.25` vs `0.125`, + 작은 덩어리 CPU↔GPU 대조)**

- **까닭** (`직접 재현` + `원자료 대조`):
  1. **미확인 GPU·메모리 관문 해소**: README §8이 밝힌 대로 `arch='cuda'`, 다중 스레드, 8칸 판 포함 침대(`nz + 6`, `K = 27`, `transfer='double'`, `list_fraction=0.5`, 판 필드 추가)의 실측 VRAM과 `s/step`이 아직 한 번도 검증되지 않았다(`미확인`). 6.5시간×4팔 본 실행 전 OOM/리스트 부족 여부를 10분 내에 확정할 수 있다.
  2. **Stage A 실제 하중 처짐(`B3`) 및 전단 전달률(`C2`) 실규모 보정**: 소형 16입자 침대(`probe_b` B3, `probe_e`)에서는 `stage_speed=0.25, servo_kp=10, mean=40`에서 Stage A 활성 창 하중이 크게 처지며 `bed_shear/lid_shear`가 `0.270`까지 떨어졌으나, 2,571입자 8칸 등록 침대에서는 입자-높이 비가 훨씬 작아 처짐 폭이 달라진다. 본 등록 전에 Stage A 초반 활성 전단 3,000–4,000걸음만 GPU에서 실측해 **(a) 활성 전단 창 `p_inside_gpa` 처짐이 `<= 5%`인지, (b) `stage_speed=0.25`로 충분한지 `0.125`가 필요한지, (c) `bed_shear / lid_shear`가 충분한지**를 확정해야 네 팔을 통째로 다시 돌리는 위험을 막을 수 있다.

---

## 6. 돌린 명령과 못 본 것

### 돌린 명령 (모두 WSL Python 3.11 + Taichi 1.7.3, `TI_SKIP_VERSION_CHECK=ON`, CPU 1스레드)
1. `python3 -B scripts/test_suyoung_3d_shear_dev.py` → `out_official_tests.txt` (**45/45 OK**, 586.8 s)
2. `python3 -B scripts/test_suyoung_3d_shear_dev.py --mutants 'servo' 'finished' 'damping booked' 'plates counted' 'friction of the plates' 'wall without friction'` → `out_mutants_sample.txt` (**8/8 `red`**)
3. `python3 -u -B docs/reviews/agy_mpm3d_shear_evidence_20261230/probe_a_ten_items.py` → `out_probe_a.txt` (10개 항목 + 선행 `attack_b` 재실행 + 미수정 엔진 2건 우회)
4. `python3 -u -B docs/reviews/agy_mpm3d_shear_evidence_20261230/probe_b_arms_resume_sag.py` → `out_probe_b.txt` (B1 README 감사·4팔 동등성·분기 일치, B2 절단 9종·몰래 변경 19종·종료 단계 보호, B3 하중 처짐 방향)
5. `python3 -u -B docs/reviews/agy_mpm3d_shear_evidence_20261230/probe_c_plates_readings_transfer.py` → `out_probe_c.txt` (C1 고체 블록·얇은 평판·두 공·AM 기둥 압입·탈압, C2 `plate_cells=2/3/4`)
6. `python3 -u -B docs/reviews/agy_mpm3d_shear_evidence_20261230/probe_d_clean_followup.py` → `out_probe_d.txt` (D1 비포화 Stage B 연장 EMA 리셋 P1, D2 `MB30A-P204`, D3 `mu_plate`·소접촉면적 정밀 스윕)
7. `python3 -u -B docs/reviews/agy_mpm3d_shear_evidence_20261230/probe_e_granular_and_shared.py` → `out_probe_e.txt` (입상 침대 Stage A/B 전단 전달비, 공유 판 색상 `n_colours=(3,13,1)` 하중 보존)

### 못 본 것 (`미확인`)
- **GPU(`arch='cuda'`) 및 CPU 다중 스레드 실행 결과** (`미확인`, 로컬 CPU 1스레드만 실행; 서버 미접속)
- **8칸 등록 침대(20×20×18 µm, 2,571입자) 통째 가압·실측 VRAM·실규모 하중 처짐** (`미확인`, 요청서 §5 지침에 따라 등록 침대는 누르지 않음)
- **52개 전체 `--mutants` 전수 실행** (`미확인`, 핵심 8건 표본만 직접 실행; 전체 60/60 `red`는 `docs/data/suyoung_3d_shear_dev_20261230/mutants_output.txt` `요청자 보고`)
