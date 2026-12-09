[AGY 독립 리뷰] W1E-RII-1209 — 조건부 GO
요청: docs/reviews/agy_route_ii_producer_request_20261209.md
독립성 한정: 고침의 계기 = agy W1E-HOLD-1208 의 지적 (원장 W1EH-P101 바닥 · W1EH-P102 뚜껑) · 고침·시험·비트 증명·README = Claude 쪽 · Antigravity 판정 · Codex verified 아님 (원장 표지 agy).

- **판정**: **조건부 GO** (새 **P1 0 건** · **P2 3 건** · **P3 3 건**).  판정 규칙 (`HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 · P2/P3 = 알려진 한계`) 에 따라 **HOLD 사유 없음**.  핵심 주장 네 축 — ① 바닥 고침 (`--floor-bc k_floor`) 의 수식·명목 바닥 일치·B-spline 경계, ② 기본 끔 (`legacy / legacy`) 에서의 옛 바이트 보존 (66c2349de ↔ 662634c3d ↔ afd05b631), ③ 뚜껑 (a) (`--lid-bc linear`) 의 "작아지고 반 칸 옮겨 남음 · `W1EH-P102` open" 읽기, ④ Wave 1E 도구 sha256 핀 거부 ("설계대로") — 은 모두 독립 재현과 로컬 1 스레드 Taichi CPU 교차검증으로 지지된다.
- **조건 (Wave 1F 등록 · GPU 실행 전 반영; 현재 작은 CPU 침대 (a′) 비교 자체는 막지 않음)**:
  1. `W1EH-P101` (`claimed_fixed`) 은 `--floor-bc k_floor` 정수 `sz` 새 세대 런 (CPU 작은 침대 확인 · GPU · 실침대 · 12c 런 미확인) 으로 범위를 유지하고, `W1EH-P102` 는 `open` 유지.
  2. Wave 1F 등록·고정 도구 작성 전에 P2 셋을 정리: (i) `README §1`/`§6`/`§10 Q7` 의 npz 표지를 실제 4 멤버 (`floor_plane_box` 없음 · `floor_plane_k = -1` 센티넬) 에 맞춰 기술 관문 오작동을 방지 (`W1E-RII-P2-02`), (ii) `k_floor < 2` (`4c · sz = -1`) 를 `validate_bc_modes` / CLI `rc = 2` (패킹·taichi 전) 로 당기거나 한계를 명시 (`W1E-RII-P2-01`), (iii) `README §5` 급등 표에 런 길이·면 통과 수 정규화 (`8` vs `11` 회) 를 병기하고, `§10 Q2` 의 `4 × tail < 0.01` 이 `n = 4` 에서 수학적으로 발동 불가임을 고치며, 이중 묶음 (`2c − c²`) 의 `Mach^{1/2}` 날카로워짐을 Wave 1F 전에 반영 (`W1E-RII-P2-03`).
  3. 비트 증명은 CPU 1 스레드뿐이므로 Wave 1F 본격 GPU 실행 전 단일 팔 GPU 재현 확인 (`README §10 Q8`) 유지.
- **1저자 12-09 결정 (길 (ii) · 뚜껑은 작은 CPU 침대 (a′) 먼저, (b) 는 그 뒤) 에 대한 한 줄 평가**: **결정을 바꿀 사유 없음 (유지 타당 · 결정은 1저자 몫)** — 다만 3·7 단계 이중 묶음 (`2c − c²`) 으로 인해 `Mach 0.015` 작은 침대에서 완만해 보이는 경사도 생산 `Mach 0.0025` 에서 `2.4×` (선형 `Mach^{1/2}`) 또는 `1.8×` (`smoothstep` `Mach^{1/3}`) 다시 날카로워지므로, `(a′)` 후보가 CPU 에서 통과하더라도 생산 속도 검증 또는 `(b)` / 물리시간 이완 검토가 필요하다 `[직접 재현 · 추론]`.
- **범위 · 표지**: 리뷰 핀 `claude/sdcp-dem-manuscript-si-pqwtv8 @ afd05b6315a028ad68cbb7a9ecd34b26ff18227c` · 브랜치 `agy/review-w1erii-1209` · 주 리뷰 diff = `66c2349de..662634c3d` (`scripts/suyoung_3d_am_benchmark.py`) · 보조 Q9 diff = `662634c3d..afd05b631` (legacy/(a) 비회귀만; `README §11-1–§11-9` (a′) 물리·지표·계획은 범위 밖) · `DEVELOPMENT_DATA_ONLY` (`physics_result = stage3_go = three_dimensional_go = false`) · Wave 1C/1D/1E 기록·판정 무변경.
- **독립 · 위생 확인**: 서버 접속 0 · 잡 발사/취소 0 · Rint σ (`verdict_results.json`) 및 타 리뷰어 판정문 열람 0 · 공개 리포 위생 위반 0 · 로컬 1 스레드 Taichi CPU 교차검증은 PC 실행 블록 없음 확인 후 수행 (`TI_CPU_MAX_NUM_THREADS=1`, Python 3.11.18, NumPy 2.4.6, Taichi 1.7.3).
- **재현 증거 (바이트 고정 · 순수 Python + NumPy)**:
  - 스크립트: `docs/reviews/agy_route_ii_producer_evidence_20261209/verify_route_ii_producer.py` (비-taichi 환경 2 회 + taichi 환경 1 회 = 3 회 바이트 완전 일치 확인)
  - 보관 출력: `docs/reviews/agy_route_ii_producer_evidence_20261209/verify_route_ii_producer_output.txt` (6,699 B · sha256 8b13480e5bba11ca999ca39dd62faec6355f76611559f32e534535a355f2a4aa)

---

## 1. 새 결함 목록 (P1 · P2 · P3)

### P1 (HOLD 사유 — 0 건)
- 없음.

### P2 (알려진 한계 — Wave 1F 등록 · 고정 도구 전 정리 권고, 3 건)

#### `W1E-RII-P2-01` — `k_floor < 2` (`4c · sz = -1`) 거부가 패킹 · taichi import **뒤**에서 일어나며 CLI 가 `rc = 2` 대신 미처리 예외 `rc = 1` 로 종료
- **근거 표지**: `[직접 재현]` · `[원자료 대조]`
- **위치**: `scripts/suyoung_3d_am_benchmark.py` L97–114 (`validate_bc_modes`), L3895–3971 (`run_am_3way_benchmark`), L5273–5280 (`main` `RUN_3WAY`), `README.md` §1 L19 · L22, `scripts/test_suyoung_3d_bc_fix.py` L266–285 (`test_a5`).
- **반례**:
  - `cells_per_d_se = 4` (`z_floor_base_cells = 2`) 와 음의 정수 이동 `--grid-origin-shift 0 0 -1` (`sz = -1.0`, `[-1, 1]` 안의 정수) 을 `--floor-bc k_floor` 와 함께 넘기면 `k_floor = 2 + (-1) = 1 < 2` 가 된다.
  - 그러나 `validate_bc_modes` 는 `z_floor_base_cells` 를 받지 않아 `sz != math.floor(sz)` 만 검사하고 `('k_floor', 'legacy')` 로 **통과**시킨다.  그 결과 `main()` L5274–5279 의 `try ... except ValueError -> return 2` 를 통과해 `run_am_3way_benchmark` 로 진입, L3897 에서 `import taichi` 를 실행하고 (taichi 없으면 `ModuleNotFoundError`, `rc = 1`), taichi 가 있으면 L3903 에서 `prepare_shifted_3way_initial_state` (전체 RSA 패킹 · 그래프 색칠 · 입자 시딩) 를 끝낸 **뒤** L3967 `resolve_k_floor(2, -1.0)` 에서 미처리 `ValueError` 로 `rc = 1` 종료한다 (`test_a5` 는 `resolve_k_floor(2, -1.0)` 단독 호출만 시험했고 CLI `4c sz = -1` 은 시험하지 않았다).
  - (참고: `main()` L5273 `parse_grid_origin_shift_dx(args.grid_origin_shift)` 도 L5274 `try` 밖에 있어 `[−1, 1]` 밖 이동 역시 `rc = 1` 이나 이는 기존 동작이다.)
- **재현 명령**:
  - `python3 docs/reviews/agy_route_ii_producer_evidence_20261209/verify_route_ii_producer.py` (`[E3]`)
  - `python3 scripts/suyoung_3d_am_benchmark.py RUN_3WAY --name t --am-model full_mpm --arch cpu --cells 4 --lx 2.5 --ly 2.5 --lz 3.0 --d-am 1.2 --n-am 4 --grid-origin-shift 0 0 -1 --floor-bc k_floor`
- **기대값 vs 실제값**:
  - 기대 (`README §1` L19 · L22): 비정수 `sz` 와 `k_floor < 2` 모두 패킹 · taichi 전 거부, CLI `rc = 2` (`RUN_3WAY refused before any work`).
  - 실제: `8c sz = 0.5` 는 `rc = 2` (`refused_before_work_msg=True`), `4c sz = -1` 은 **`rc = 1` (`refused_before_work_msg=False`)** — 비-taichi 환경에서는 `ModuleNotFoundError: No module named 'taichi'`, taichi 환경에서는 패킹 완료 뒤 미처리 `ValueError: k_floor=1 < 2`.
- **영향 · 권고**: `6c/8c/10c/12c` (`z_base = 3..6`) 에서는 `sz = -1` 이어도 `k_floor >= 2` 이며, `4c sz = -1` 에서도 `ti.init()` · MPM 걸음 전에 fail-closed 로 멈추므로 보고 숫자는 바뀌지 않는다 (P1 아님).  Wave 1F 전 `validate_bc_modes` (또는 `RUN_3WAY` `try` 블록) 에서 `z_floor_base_cells` 와 `resolve_k_floor` 를 함께 검사하면 패킹·taichi 전 `rc = 2` 로 닫힌다.

#### `W1E-RII-P2-02` — 영수증 새 키 5 개 vs npz 새 멤버 4 개 (`floor_plane_box` 누락) 및 미문서화 `floor_plane_k = -1` 센티넬 (`README §1` · `§6` · `§10 Q7` 관문 덫)
- **근거 표지**: `[직접 재현]` · `[원자료 대조]`
- **위치**: `scripts/suyoung_3d_am_benchmark.py` L172–190 (`make_bc_fix_meta`), L3589–3598 (`save_benchmark_state_npz`), `README.md` §1 L21 · §4 L62 · §6 L95 · §10 Q7 L135.
- **반례**:
  - `make_bc_fix_meta` 는 영수증에 5 키 (`bc_fix_generation`, `floor_bc`, `lid_bc`, `floor_plane_k`, `floor_plane_box`) 를 쓰지만, `save_benchmark_state_npz` 는 npz 에 **`floor_plane_box` 를 뺀 4 멤버** (`bc_fix_generation`, `floor_bc`, `lid_bc`, `floor_plane_k`) 만 저장한다.
  - 또한 `floor_bc = "legacy"`, `lid_bc = "linear"` 조합 (예: 비트 증명 `N2`) 에서 영수증은 `floor_plane_k = null`, `floor_plane_box = null` 이나 npz 는 **`floor_plane_k = np.array([-1], dtype=np.int32)`** (센티넬 `-1`) 로 인코딩한다.
  - `README §1` L21 (`"floor_plane_k · floor_plane_box (npz 도 같은 표지)"`) 과 `§6` L95 (`"npz 같은 표지"`) 는 같은 문서 `§4` L62 (`"새 키 다섯 … 새 멤버 넷"`) 와 모순되며, `§10 Q7` (`"floor_plane_box = z_floor_box · npz 같은 표지"`) 을 Wave 1F 기술 관문으로 그대로 구현하면 npz 에 없는 `floor_plane_box` 검사로 정상 런을 기술 오류로 거절하는 덫이 된다.
- **재현 명령**: `python3 docs/reviews/agy_route_ii_producer_evidence_20261209/verify_route_ii_producer.py` (`[E3]`)
- **기대값 vs 실제값**:
  - 기대 (`README §1` L21): 영수증 5 키 = npz 5 멤버.
  - 실제: `make_bc_fix_meta` 5 키 (`with_ramp` 7 키) vs `save_benchmark_state_npz` **4 멤버** (`with_ramp` 6 멤버, `floor_plane_box` 부재), `legacy + linear` 시 `npz["floor_plane_k"][0] == -1`.
- **권고**: 코드는 이미 `z_floor_box` · `dx` · `floor_plane_k` 를 npz 에 보존하므로 `README §1` · `§6` · `§10 Q7` 문구를 `"npz 4 멤버 (floor_plane_box 없음 · floor_bc=legacy 시 floor_plane_k=-1)"` 로 정확히 맞춘다 (요청자 자가 지적 ① 확인).

#### `W1E-RII-P2-03` — 뚜껑 (a) 분석 · 기준 3 중 누락: 3·7 단계 이중 묶음 (`2c − c²`) 의 `Mach^{1/2}` 날카로워짐, 면 통과 수 미정규화 표, 및 `README §10 Q2` 의 `n = 4` 발동 불가
- **근거 표지**: `[직접 재현]` · `[원자료 대조]` · `[추론]`
- **위치**: `scripts/suyoung_3d_am_benchmark.py` L4317–4321 · L4561–4565 (`substep_kernel` 3 · 7 단계), `README.md` §5 L79–90 · §10 Q2 L130, `bcfix_measure.py` L50–53.
- **반례 · 원인**:
  1. **이중 묶음 (`2c − c²`) 과 속도 의존 압축 폭 (`s_char ∝ Mach^{1/2}`)** (`[E4]`): `substep_kernel` 이 한 부분 걸음 안에서 3 단계 (접촉 전) 와 7 단계 (최종) 에 `v ← v_p + (1 − c)(v − v_p)` 를 **두 번** (`dt` 스케일 없이) 적용하므로 비간섭 마디의 1 걸음 유효 묶음은 `c_eff = 1 − (1 − c)² = 2c − c²` 이다.  뚜껑이 걸음당 `Δz/dx = v_wall · dt / dx` 로 내려오며 경사에 진입하면 (`s = k + W/2 − z_lid/dx`), 누적 운동학 속도차는 `exp(−s² / (W · Δz/dx))` 로 감쇠한다.  이산 단일 마디 모의 (`[E4]`) 에서 (a) (`W = 1` 선형) 는 `s8_0` (`Mach 0.015`, `Δz/dx = 0.002424 dx/step`) 에서 경사 시작 후 **`0.0339 dx` (`d = 0.534`, 셋째 ¼ 칸 시작) 에서 충격량이 정점**을 찍고 **`0.0727 dx` 안에 90 % 를 소진**한다.  문제는 생산 속도 `Mach 0.0025` (`Δz/dx = 0.000404`, 걸음 수 6 배) 에서는 정점이 **`0.0141 dx`**, 90 % 폭이 **`0.0303 dx` 로 2.40× 더 날카로워진다** (`Mach 0.00125` 에서는 `0.0214 dx`, 3.40×).  `README §5` L90 `[추정]` 은 이 이중 묶음과 `Mach^{1/2}` 날카로워짐을 적지 않았다.
  2. **런 길이 · 면 통과 수 미정규화 (`README §5` 표)** (`[E5]`): `s8_0` legacy 는 가압 `3,140` 걸음 (`157` 행, 이동 `7.6101 dx`, 정수 면 통과 **8 회**) 인 반면 linear (a) 는 `4,400` 걸음 (`220` 행, 이동 `10.6638 dx`, 정수 면 통과 **11 회**, `1.4013×` 길다).  표에 `>= 4 MPa` (`29 → 40`) 가 빠졌고 원수만 실렸으나, 면 통과당으로 나누면 `>= 4 MPa` 는 **`3.625 → 3.636 / 회` (동일)**, `>= 8 MPa` 는 `2.625 → 0.818 / 회` (`3.21×` 감소), `>= 12 MPa` 는 `2.125 → 0.364 / 회` (`5.84×` 감소, 원수 `4.25×` 보다 오히려 큼), `>= 20 MPa` 는 `1.250 → 0` 으로 핵심 결론 ("작아지고 옮겨졌다 · `W1EH-P102` open") 은 흔들리지 않는다 (요청자 자가 지적 ② 확인).
  3. **`README §10 Q2` (`4 × binom_tail < 0.01`) 의 `n = 4` 수학적 사각지대** (`[E5]`): `test_b3` 의 최소 사건 수 `n >= 4` 와 문턱 `0.01` 에 어느 ¼ 칸이든 본페로니 `× 4` 를 얹으면, **`n = 4` 에서 가능한 최소값 (`4/4` 몰림) 이 `4 × (1/4)^4 = 4/256 = 0.015625 > 0.01`** 이 되어 **수학적으로 절대 발동할 수 없다** (`n >= 5` 부터 `4 × 0.25^5 = 0.003906 < 0.01` 로 발동 가능).  실제로 (a) 의 `>= 12 MPa` `[0, 0, 4, 0]` 도 `Q2` 식에서 통과 (`0.015625 >= 0.01`) 하며 `>= 8 MPa` (`8/9`, `4.272e-4`) 에서만 걸린다.
- **재현 명령**: `python3 docs/reviews/agy_route_ii_producer_evidence_20261209/verify_route_ii_producer.py` (`[E4]`, `[E5]`)
- **기대값 vs 실제값**:
  - 기대: `README §5` 표의 공정 비교 · `Q2` 의 `4 × tail < 0.01` 이 `[0, 0, 4, 0]` (`>= 12 MPa`) 등 어느 ¼ 몰림을 포착 · CPU `Mach 0.015` 설명의 생산 외삽 주의.
  - 실제: 통과당 `>= 4 MPa` `3.625 vs 3.636`, `>= 12 MPa` `2.125 vs 0.364` · `4 × binom_tail(4, 4, 0.25) = 0.015625 > 0.01` (발동 불가) · `(a)` 90 % 압축 폭 `0.0727 dx (M0.015) → 0.0303 dx (M0.0025)`.
- **권고**: `README §5` 표에 면 통과 수 (`8` vs `11`) · 통과당 비율 · `>= 4 MPa` 행 · `2c − c²` / `Mach^{1/2}` 단서를 보태고, Wave 1F `b3` 확장 시 `>= 8 MPa` 병행 또는 연속 위상 검정 (Rayleigh / Kuiper) · ¼ 칸 평균 분산분석을 쓴다.

---

### P3 (경미한 문서 · 하네스 흠결 — 3 건)

#### `W1E-RII-P3-01` — `README §3` L52 · `§10 Q11` L139 의 `s8_0` 목표 압력 (`0.340 / 0.160 → 0.309 / 0.324 GPa`, 차 `0.180 → 0.015`) 커밋 원자료 미수록
- **근거 표지**: `[원자료 대조]`
- **위치**: `README.md` §3 L52 · §10 Q11 L139, `bcfix_measure.py` L43–45, `before_tests_20261209.txt` L455, `after_tests_20261209.txt` L171.
- **기대값 vs 실제값**: `bcfix_measure.py` 는 `f6` 에 대해서만 `p_top/p_bot_at_target` (`1.44298/1.13361 → 1.07269/1.04599`) 를 출력하고 `s8_0` 에 대해서는 `steps_load` 와 `phi_at_target` 만 출력한다.  `bcfix_route_ii_20261209/` 폴더 전체에서 `0.340 · 0.160 · 0.309 · 0.324 · 0.180` 은 `README.md` L52 · L139 에만 존재한다 (비커밋 스크래치 영수증 출처 → `[요청자 보고 · 커밋 로그 미수록]`).  `bcfix_measure.py` 에 `s8_0` 의 `p_top/p_bot_at_target` 출력을 더하거나 `README §3` 에 스크래치 출처임을 표시하면 닫힌다.

#### `W1E-RII-P3-02` — `README §7` L105 의 `damp_ul_c · 유지 끝 아래판/위판 비 [미확인]` 표기가 원장 `W1EH-P102` 기록과 충돌
- **근거 표지**: `[원자료 대조]`
- **위치**: `README.md` §7 L105 vs `docs/reviews/findings.json` (`W1EH-P102`).
- **기대값 vs 실제값**: `findings.json` `W1EH-P102` 에서 Claude 스스로 이미 `damp_ul_c` (`c_m·dt = 1.7585e-4`, 대칭, 660 걸음 속도 배율 `0.8904`) 와 `유지 끝 아래판/위판 비` 상관 (`Mach +0.9661` vs `f_am_bot +0.0862`) 을 확인했고, `[미확인]` 은 희박파 기전 · D-3 런으로 한정했다.  `README §7` L105 는 셋을 묶어 `그대로 [미확인]` 으로 적어 원장과 어긋난다.

#### `W1E-RII-P3-03` — 보조 하네스 · 경계 흠결 3 건 (`bitproof_bcfix.py` `new_keys_b` 값 미단언 · `legacy` 1 회용 이터레이터 소진 · Suyoung 3D 시험의 CI 미배선)
- **근거 표지**: `[직접 재현]` · `[원자료 대조]`
- **위치**: `bitproof_bcfix.py` L138–151, `scripts/suyoung_3d_am_benchmark.py` L108 · L3895, `scripts/check_all.sh`, `.github/workflows/discipline.yml`.
- **내용**:
  1. `bitproof_bcfix.py` `P1/P2` 판정 (`ok`) 은 `NEW_KEYS` 를 제거한 뒤 나머지 일치와 `only_b` 이름 4 개만 검사하며 `new_keys_b` 의 실제 **값**은 `ok` 안에서 단언하지 않는다 (JSON 에 기록되고 `test_b4` 및 우리 `[E6]` 에서 `make_bc_fix_meta` 와 완전 일치 확인됨).
  2. `run_am_3way_benchmark` L3895 가 `validate_bc_modes` 안에서 `parse_grid_origin_shift_dx(grid_origin_shift_dx)` 를 먼저 부르고 L3903 `prepare_shifted_3way_initial_state` 에서 다시 부르므로, 호출자가 1 회용 generator/iterator 를 넘기면 `legacy` 모드에서도 두 번째 호출이 `ValueError` 로 실패한다 (`[E3]`; tuple/list/scalar/CLI 에는 영향 0).
  3. `test_suyoung_3d_bc_fix.py` 층 A (0.4 s) · `test_suyoung_3d_lid_ramp.py` (1.4 s) 를 포함해 Suyoung 3D 시험 전체가 `scripts/check_all.sh` 및 `.github/workflows/discipline.yml` 에 배선돼 있지 않다 (`[E1]` hits = 0; `README §6` 기술 자체는 사실이나 자동 회귀 방어가 없다).

---

## 2. 숫자 교차검증 표 (칸 · 우리 값 · 네 값 · 차이 · 허용폭)

| 칸 | 요청자 값 (우리 값) | AGY 독립 값 (네 값) | 차이 | 허용폭 | 표지 |
|---|---|---|---|---|---|
| `66c2349de` 생산자 sha256 (B) | 3b0b47e4… (252,302 B) | 3b0b47e4f43c6e4ee92d045eb506896c163aba6cd3edd92d7d1e07526c726107 (252,302 B) | 0 | 완전 일치 | `[직접 재현]` |
| `662634c3d` 생산자 sha256 (B) | 00940ca1… (259,436 B) | 00940ca190cc92649baba9dbc4398e34dfa25b3fac94ef2cd5beb45c8a7427a0 (259,436 B) | 0 | 완전 일치 | `[직접 재현]` |
| `afd05b631` 핀 생산자 sha256 (B) | 452af29b… (265,670 B) | 452af29b167ca9c5a64759c18519d91b115749c3469ca3ab4f8dbac9524e0e3a (265,670 B) | 0 | 완전 일치 | `[직접 재현]` |
| `stage4_dev.py` sha256 (B) | 3556aa8f… (90,037 B) | 3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22 (90,037 B) | 0 | 완전 일치 | `[직접 재현]` |
| 바닥 `k_floor * dx == z_floor_box` (`lx 20/2.5`, 4c–12c, 정수 `sz`) | 전부 일치 | 28/28 float64 완전 일치 · 28/28 `round(6)` 완전 일치 | 0 | 0 (비트 일치) | `[직접 재현]` |
| legacy float32 바닥 누락 (`lx 20`, 4c–12c, `sz ∈ {-1,0,1}`) | 6c sz0 (2 vs 3) · 12c sz0 (5 vs 6) · 12c sz1 (6 vs 7) | 동일 3 건 (`lx 2.5` 도 동일 3 건 · 합 6 건) | 0 | 완전 일치 | `[직접 재현]` |
| 비정수 `sz` 거부 (`8c`, `0.25/0.5/0.75`) | legacy 모두 면 4 · `k_floor` 거부 (CLI rc 2) | legacy 모두 면 4 · `validate_bc_modes` 30/30 거부 · CLI `rc = 2` | 0 | 완전 일치 | `[직접 재현]` |
| `k_floor < 2` (`4c · sz = -1`) CLI 거부 시점 | `rc = 2` · 포장/taichi 전 (README §1) | `rc = 1` · `validate_bc_modes` 통과 → 패킹/taichi 뒤 실패 (`P2-01`) | rc 2 ≠ 1 | rc 일치 | `[직접 재현]` |
| 짧은 런 600 걸음 뚜껑 이동 (`8c`, `Mach 0.015`) | `1.45` 칸 | `600 × 0.00242364 = 1.4542 dx` (`20` 걸음당 `0.04847 dx`) | `+0.0042 dx` (반올림) | `0.01 dx` | `[직접 재현]` |
| `s8_0` legacy 끝 뚜껑 높이 (`3,140` 걸음) | `20.7250 dx` | `28.3351 − 7.6101 = 20.7250 dx` (면 통과 **8 회**) | `0.0000 dx` | `1e-4 dx` | `[직접 재현]` |
| `s8_0` fixed 끝 뚜껑 높이 (`4,400` 걸음) | `17.6713 dx` | `28.3351 − 10.6638 = 17.6713 dx` (면 통과 **11 회**) | `0.0000 dx` | `1e-4 dx` | `[직접 재현]` |
| `s8_0` 최대 위판 상승 비 (`82.62 → 14.18 MPa`) | 약 `1/6` (`0.1667`) | `14.18 / 82.62 = 0.17163` (`1 / 5.8265`) | `+0.0050` (`2.9 %`) | `±0.02` ("약") | `[직접 재현]` |
| `s8_0` legacy `>= 4/8/12/20 MPa` Q1 이항 꼬리 | `3.053e-16 / 2.274e-13 / 5.821e-11 / 9.537e-07` | `3.053e-16 / 2.274e-13 / 5.821e-11 / 9.537e-07` | `0` | `1e-3` 상대 | `[직접 재현]` |
| `s8_0` fixed `>= 4/8/12 MPa` `4 × max` 이항 꼬리 | `1.861e-02 / 4.272e-04 / 1.562e-02` | `1.861e-02 / 4.272e-04 / 1.5625e-02` | `0` | `1e-3` 상대 | `[직접 재현]` |
| `s8_0` 통과당 급등률 (`>= 4 / 8 / 12 / 20 MPa`) | 미기재 (`P2-03`) | legacy `3.625 / 2.625 / 2.125 / 1.250` → fixed `3.636 / 0.818 / 0.364 / 0.000` (/회) | 신규 산출 | — | `[직접 재현]` |
| 층 A 시험 (`bc_fix` legacy / fixed · `lid_ramp` HEAD / `662634c3d`) | legacy F3/S6 · fixed OK/S4 · ramp 9/9 · ramp@mid E8/F1 | legacy F3/S6 · fixed OK/S4 · ramp 9/9 · ramp@mid E8/F1 | 0 | 완전 일치 | `[직접 재현]` |
| 기존 시험 (`am_benchmark` · `wave1d` · `wave1e` 3 종 on HEAD) | 22 OK · 13 OK · F1 / F27(S1) / F13+E1 | 22 OK · 13 OK · F1 / F27(S1) / F13+E1 | 0 | 완전 일치 | `[직접 재현]` |
| Wave 1E 3 종 시험 (`66c2349de` 생산자 복원 시) | 60 OK · 51 OK(S1) · 40 OK | 60 OK · 51 OK(S1) · 40 OK | 0 | 완전 일치 | `[직접 재현]` |
| 로컬 1 스레드 Taichi 비트 검증 `P4` (`6c` old vs HEAD off) | diff_keys 0 · npz_bytes True · diff_mem 0 | diff_keys 0 · npz_bytes True · diff_mem 0 (`5db3e4cb…` 동일) | 0 | 완전 일치 | `[직접 재현]` |
| 로컬 1 스레드 Taichi 비트 검증 `N1` (`6c` old vs HEAD `k_floor`) | diff_keys 24 · diff_mem 11 · only_b 4 | diff_keys 24 · diff_mem 11 · only_b 4 | 0 | 완전 일치 | `[직접 재현]` |
| 로컬 1 스레드 Taichi 비트 검증 `P3/D0` (`8c` old vs HEAD off) | diff_keys 0 · npz_bytes True · diff_mem 0 | diff_keys 0 · npz_bytes True · diff_mem 0 (`4a57aaa4…` 동일) | 0 | 완전 일치 | `[직접 재현]` |
| 로컬 1 스레드 Taichi 비트 검증 `P1` (`8c` old vs HEAD `k_floor`) | diff_keys 0 · diff_mem 0 · only_b 4 | diff_keys 0 · diff_mem 0 · only_b 4 | 0 | 완전 일치 | `[직접 재현]` |
| 로컬 1 스레드 Taichi 비트 검증 `N2` (`8c` old vs HEAD `linear`) | diff_keys 24 · diff_mem 12 · only_b 4 | diff_keys 24 · diff_mem 12 · only_b 4 | 0 | 완전 일치 | `[직접 재현]` |
| 로컬 1 스레드 Taichi 비트 검증 `D1` (`8c` `662634c3d` (a) vs HEAD (a)) | diff_keys 0 · npz_bytes True · diff_mem 0 | diff_keys 0 · npz_bytes True · diff_mem 0 (`7b0f1c9c…` 동일) | 0 | 완전 일치 | `[직접 재현]` |
| 로컬 1 스레드 Taichi 비트 검증 `D2` (`8c` HEAD (a) vs `W=1 linear`) | diff_keys 0 · diff_mem 0 · only_b 2 | diff_keys 0 · diff_mem 0 · only_b 2 (`lid_ramp_cells/shape`) | 0 | 완전 일치 | `[직접 재현]` |
| 층 B 풀런 (`f6`, `s8_0`, `s8_1`, `s8_h`) · `P2` (`10c`) · 긴 런 3 짝 | 기록값 (`before_tests` · `after_tests` · `bitproof_summary` · `long_legacy_compare`) | 원자료 JSON/로그 대조 완료 (로컬 풀런·10c 미실행) | — | — | `[원자료 대조 · 미확인]` |

---

## 3. 요청서 질문 1–9 답변

### 질문 1. 바닥 고침의 식 · 범위
- **(가) 수식 · 정수 일치** `[직접 재현]`: `resolve_k_floor(z_base, sz)` (`int(z_base) + int(float(sz))`), 커널 `if ti.static(floor_k_on): pin_floor = k <= k_floor_pin` (L4296–4297 · L4540–4541), 호스트 단언 `float(k_floor_pin) * dx != float(z_floor_box)` (L3968–3971) 는 **옳다**.  `lx ∈ {20.0, 2.5}` × `{4c, 6c, 8c, 10c, 12c}` × `sz ∈ {-1, 0, 1}` 유효 28 쌍 전부에서 `float(k_floor) * dx == float(z_floor_box)` 가 IEEE-754 float64 비트 일치 (`28/28`) 하고, legacy float32 누락 6 건 (`6c sz 0`, `12c sz 0`, `12c sz 1` × `lx 20/2.5`) 을 전부 해소한다 (`[E2]`).  `[-1, 1]` 밖 `sz` 는 `parse_grid_origin_shift_dx` (L3290) 가 먼저 거부한다.
- **(나) `z_floor_box` 단일 기준 대조** `[원자료 대조 · 코드 줄 확인]`: 생산자 전체에서 초기화 (`L3350, L3360, L3370, L3427`), 복셀 창 아래끝 (`L1187 z_origin = float(z_floor_box)`, 호출 `L4817, L4939`, 재분석 `L3629, L3661`), Φ 분모 (`L3427 por0`, `L4733 por_fr`, `L4810 phi_def_load`), `z_bed` (`L4827–4832, L4929–4934`), AM 높이 보고 (`L4814, L4927`), 강체 AM 바닥 접촉 (`L4438, L4499`), 영수증 (`L5039–5042`) 및 NPZ (`L3541`) 가 **모두 동일한 `z_floor_box` 하나를 참조**한다.
- **(다) 거부 시점 · 구 호출자 호환** `[직접 재현]`:
  - **비정수 `sz` 거부**: `run_am_3way_benchmark` L3895 (taichi import · 패킹 앞) 와 CLI `RUN_3WAY` L5275 (`try...except ValueError -> return 2`) 양쪽에서 **패킹 · taichi 전 거부** (`rc = 2`) 확인.
  - **`k_floor < 2` 거부 결함 (`W1E-RII-P2-01`)**: `4c · sz = -1` (`k_floor = 1 < 2`) 은 `validate_bc_modes` 를 통과해 `import taichi` (L3897) 와 `prepare_shifted_3way_initial_state` (L3903) 를 **실행한 뒤** L3967 `resolve_k_floor` 에서 미처리 `ValueError` (`rc = 1`, 비-taichi 환경은 `ModuleNotFoundError` `rc = 1`) 로 실패한다.
  - **새 인자를 모르는 호출자**: `floor_bc="legacy", lid_bc="legacy", lid_ramp_cells=None` 기본값이 유지되어 기존 호출자 (Wave 1D/1E 형식 호출) 는 옛 커널·옛 영수증·옛 NPZ 를 그대로 받는다 (`[직접 재현]`).
- **(라) `6c` 한 면 상향 및 `b1` 문턱 (`-0.5 dx - 0.1 dx = -0.6 dx`) 근거** `[직접 재현 · 추론]`:
  - `6c` 에서 `k = 2 → 3` 으로 올리는 것은 명목 바닥 `z_floor_box = 3 dx` 와 일치시키는 유일한 정정 방향이다.
  - 2 차 B-spline 스텐실 (`base = floor(Xp - 0.5)`, 마디 `{base, base+1, base+2}`, L4203 · L4582) 에서 비고정 마디 `k > k_floor` 의 가중치 합 `w_unpinned` 는 `Xp <= k_floor - 0.5` 에서 **정확히 `0.0`** (`Xp = k_floor - 0.5` 일 때 `w = [0.5, 0.5, 0.0]`, `[E2]`) 이다.  따라서 `z_p <= (k_floor - 0.5) dx` 인 입자는 모든 스텐실 마디가 `v_z >= 0` 이라 하향 속도를 가질 수 없고, `k_floor - 0.5` 근방에서도 `w_unpinned = 0.5 · ε² → 0` 이라 단일 CFL 걸음 (`cfl = 0.20`) 침투 여분이 `0.1 dx` 보다 훨씬 작다.  반면 legacy `k = 2` 는 장벽이 `−1.5 dx` 라 `−0.9074 dx` 까지 내려갔고, 고정 `k = 3` 은 `+0.1160 dx` 로 여유 있게 통과했다 (`-0.6 dx` 문턱 타당).

### 질문 2. 바닥 고침의 칼날 · 부수 효과
- **`legacy` 에서 `validate_bc_modes` 선행 호출** `[직접 재현]`: 유효한 tuple/list/scalar/CLI 입력의 `legacy` 동작은 전혀 바뀌지 않으며 잘못된 이동 입력의 `ValueError` 시점만 `import taichi` 앞으로 당긴다.  유일한 미세 예외는 1 회용 generator/iterator 를 직접 함수에 넘길 때 L3895 와 L3903 에서 `parse_grid_origin_shift_dx` 가 두 번 불려 소진되는 경우뿐이다 (`W1E-RII-P3-03`, CLI 에서는 이미 `list` → `tuple` 변환이라 발생 안 함).
- **`floor_plane_box` vs `z_floor_box` 반올림** `[직접 재현]`: L3968 이 `float(k_floor_pin) * dx == float(z_floor_box)` 를 비트 단위로 단언하고, L185 와 L5039 모두 `round(..., 6)` 을 쓰므로 모든 유효 `(lx, cells, sz)` 에서 `round(float(k_floor_pin)*dx, 6) == round(z_floor_box, 6)` 이 항등적으로 같다 (`28/28`, `[E2]`).
- **npz 새 멤버 4 (영수증 5) 와 `README` "같은 표지"** `[직접 재현]`: `W1E-RII-P2-02` 로 등재.  `README §1` L21 · `§6` L95 · `§10 Q7` 을 4 멤버 + `floor_plane_k = -1` 센티넬 규칙에 맞춰 고쳐야 한다.

### 질문 3. 뚜껑 (a) 의 식 · 장부
- **식 · 운동량 보존** `[직접 재현]`: `c_k = clamp(k + 0.5 - z_lid/dx, 0, 1)` 에서 충격량 `imp_t = m * c * (v - v_p)` 와 속도 갱신 `v_new = v_p + (1 - c) * (v - v_p)` 에 대해 대수적으로 `m * (v - v_new) = m * c * (v - v_p) = imp_t` 가 항등 성립한다.  float32 난수 `4,088` 활성 표본 검산 (`[E4]`) 에서 `p99 = 3.88e-6`, `max_rel_err = 1.08e-4` (부동소수 상쇄 구간) 로 float32 정밀도 안에서 일치한다.
- **`c = 1` · 아래 반 칸 · 평균 묶음** `[직접 재현]`: `c = 1` 이면 `imp_t = m*(v - v_p)`, `v_new = v_p` 로 legacy 와 정확히 같다.  마디 `k` 의 대표 셀 `[(k - 0.5)dx, (k + 0.5)dx]` 중 `z >= z_lid` 구간의 길이를 `dx` 로 나눈 몫이 정확히 `clamp(k + 0.5 - z_lid/dx, 0, 1)` 이므로, `z_node ∈ (z_lid - 0.5 dx, z_lid)` 에서 `c ∈ (0, 0.5)` 가 걸리는 것은 "칸의 뚜껑 위 몫" 정의 그대로이며, `z_lid` 에 대한 적분 평균 묶음도 legacy 계단과 같다 (`test_a4` 통과).
- **AM / SE 장 몫 (`add_top_impulse`)** `[원자료 대조]`: L4167–4174 의 `add_top_impulse` 는 `is_full_mpm` 일 때 `f < k_am` → `top_imp_am`, else → `top_imp_se` (비-full_mpm 은 모두 `top_imp_se`) 로 legacy 분기 L4325–4331 · L4569–4575 와 **완전 동일**하다.
- **한 부분 걸음 2 회 적용 (3 · 7 단계) 의 물리적 뜻** `[직접 재현 · 추론]`: 3 단계와 7 단계에서 같은 `c` 로 두 번 당기므로 접촉 미활성 마디의 1 걸음 유효 묶음은 `c_eff = 2c − c²` 이다.  그 결과 `c` 가 작을 때 기울기가 2 배가 되고, 뚜껑이 느려질수록 (`Mach ↓`) 셀당 걸음 수가 `1/Mach` 로 늘어 누적 압축 폭이 `s_char ∝ √(W · Δz/dx) ∝ Mach^{1/2}` 로 좁아진다 (`W1E-RII-P2-03`).  이것이 `d = 0.50 dx` (경사 시작, 셋째 ¼ 칸) 직후에 충격량이 몰리는 정량적 이유다.

### 질문 4. 뚜껑 (a) 시험 `b3` 의 판별력과 읽기
- **"작아지고 옮겨졌다 · `W1EH-P102` open" 읽기** `[직접 재현 · 원자료 대조]`: **정확하고 정직한 읽기**다.  등록된 `b3` (첫 ¼ 칸 몰림) 은 통과했으나 사후에 Q3 (`0.50–0.75 dx`) 몰림 (`>= 8 MPa` `8/9`, `4 × tail = 4.272e-4`; `>= 4 MPa` `[5, 0, 18, 17]`) 을 스스로 보고하고 `W1EH-P102` 를 `open` 으로 유지했다.
- **`README §10 Q2` (어느 ¼ 이든 `4 × tail < 0.01` 사후 표지 추가) 적절성** `[직접 재현]`: 방향은 옳으나 **수식 보완 필요 (`W1E-RII-P2-03`)**.  기존 `b3` (`>= 12 MPa`, `n >= 4`) 에 `× 4` 만 곱하면 `n = 4` 의 최소값 `4 × 0.25^4 = 0.015625 > 0.01` 이라 (a) 의 `[0, 0, 4, 0]` 조차 못 잡는다 (`n >= 5` 부터 발동).  `>= 8 MPa` 기준을 병행하거나 연속 위상 검정으로 보완해야 실질 판별력이 생긴다.
- **`README §5` L90 설명 (`[추정]` · 경사 시작)** `[직접 재현 · 추론]`: 방향은 코드와 맞으나 **불완전** — 단일 층 경사 시작에서의 속도차 최대뿐 아니라 3·7 단계 이중 묶음 (`2c − c²`) 과 다걸음 누적 감쇠 (`exp(-s² / Δz_dx)`) 가 경사 시작 직후 `0.034–0.073 dx` 안에 운동량을 집중시키는 핵심 기전이다.

### 질문 5. "절반 / 약 1/6" 숫자의 공정성
- **면 통과 수 정규화** `[직접 재현]`: `s8_0` legacy (`3,140` 걸음, `7.6101 dx`, **8 회** 통과) vs linear (a) (`4,400` 걸음, `10.6638 dx`, **11 회** 통과, `1.4013×` 김) 로 나누면 (`[E5]`):
  - `>= 4 MPa`: `3.625 → 3.636 / 회` (동일 — 원수 `29 → 40` 증가는 순전히 런 길이 40 % 증가분),
  - `>= 8 MPa`: `2.625 → 0.818 / 회` (`3.21×` 감소),
  - `>= 12 MPa`: `2.125 → 0.364 / 회` (`5.84×` 감소, 원수 `4.25×` 보다 강함),
  - `>= 20 MPa`: `1.250 → 0.000 / 회`,
  - 한 행 최대 상승: `82.62 → 14.18 MPa` (`1 / 5.8265 = 0.1716`, `"약 1/6"` 오차 2.9 %).
  - 결론의 방향 ("큰 급등은 줄고 작은 성분이 Q3 로 옮겨 남음") 은 **면 통과 수로 나눠도 그대로 유지**된다.
- **20 걸음 행 표본화와 ¼ 칸 나눔** `[직접 재현]`: `s8_0` (`Mach 0.015`) 에서 한 행 (`20` 걸음) 의 뚜껑 이동량은 **`0.04847 dx`** (`1` 칸당 `20.63` 행, ¼ 칸당 `5.16` 행) 이다.  ¼ 칸 폭 (`0.25 dx`) 대비 행 간격 (`0.0485 dx`) 은 약 `1/5` 이므로 ¼ 칸 해상도를 흐리지 않으나, 한 번의 면 통과 상승이 `2–3` 개 연속 행에 걸쳐 기록될 수 있다 (실제로 legacy `>= 12 MPa` `17` 건 / `8` 통과 = `2.125` 행/통과).  또한 `z[1:]` 끝점 기준 bin 배정은 경계 `0.50 dx` 부근에서 1 행 (`0.048 dx`) 이동에 따라 Q3/Q4 로 갈릴 수 있으나, Q3+Q4 합 (`35/40`, `9/9`, `4/4`) 자체가 지배적이므로 판정 결이 바뀌지 않는다.
- **범위 표지**: `README §5` L91 (`작은 CPU 침대 한 런 · Mach 0.015 · trace 매 프레임 · 실침대 미확인`) 및 `§7` 에 충분히 적혔다 (`Mach^{1/2}` 날카로워짐만 추가 필요).

### 질문 6. 비트 증명 방법 · 범위
- **휘발 키 6 개 감사** `[원자료 대조]`: `VOLATILE = {run_s, total_s, steps_per_sec, gpu_mem_after_alloc, gpu_mem_end, save_state_path}` (L5122, L5140–5144) 중 결정적 물리값을 숨기는 키는 **0 개**다 (`steps_per_sec` 의 분자 `tot_steps` 는 `steps_load / hold / unload` 세 키가 별도로 완전 비교됨).
- **P1/P2 새 키 제거 비교** `[직접 재현 · 원자료 대조]`: `NEW_KEYS` 5 개 + `state_npz_sha256` 만 제거하고 나머지 ~115 영수증 키와 NPZ 공통 멤버 전부를 바이트 비교하므로 비교 약화는 없다 (단 `bitproof_bcfix.py` `ok` 가 `new_keys_b` 의 값까지 단언하지 않는 점은 `W1E-RII-P3-03`; 기록 JSON 값은 `[E6]` 에서 `make_bc_fix_meta` 와 4/4 일치 확인).
- **범위 표지 · diff 수준 커널 동등성** `[직접 재현 · 추론]`: `README §4` L60–62 · L74 · `§7` L101 이 CPU 1 스레드 · taichi 1.7.3 · 짧은 7 + 긴 3 런 · GPU 미확인 범위를 정확히 적었다.  diff (`66c2349de..662634c3d`, `662634c3d..afd05b631`) 에서 `floor_k_on = False`, `lid_linear = False`, `lid_ramp_on = False` 일 때 Taichi `ti.static` 컴파일 타임 분기 제거 후 남는 커널 연산은 `66c2349de` 와 IR 수준에서 동일하다.
- **AGY 로컬 1 스레드 Taichi CPU 독립 재현** `[직접 재현]`: 동일 기계 · 동일 판 (`TI_CPU_MAX_NUM_THREADS=1`, Python 3.11.18, NumPy 2.4.6, Taichi 1.7.3, 600 걸음 짧은 런 9 회) 으로 **`P4, N1, P3/D0, P1, N2, D1, D2` 7/7 쌍 전부 요청자 기록과 동일한 diff 수 (`0`, `24/11`, `0`, `0/0+4`, `24/12`, `0`, `0/0+2`) 및 npz 바이트 일치**를 직접 재현했다.  (부수 관찰: 동일 소프트웨어 판이라도 기계가 다르면 절대 `npz_sha256` 은 다르므로 `5db3e4cb…` vs `ba537608…`, 같은 기계 안 옛↔새 대조라는 범위 한정이 실증적으로도 정확하다.)

### 질문 7. 시험이 옳은 이유로 실패하는가 (변이 판별력)
- **옛 코드 6 실패 메시지** `[원자료 대조]`: `before_tests_20261209.txt` 의 `a1` (`6c sz 0: 2 vs 3`, `12c sz 0: 5 vs 6`, `12c sz 1: 6 vs 7`), `a2` (`8c sz 0.25/0.5/0.75: fixed plane 4 stays`), `a3` (`clamped layers jump by 1 for 0.015625 dx`), `b1` (`-0.9074 dx < -0.6`), `b2` (`+0.0637 / +0.0433 dx` vs `0.5`), `b3` (`17 [17,0,0,0]`, `5.82e-11 < 0.01`) 모두 해당 결함 그 자체로 실패한다.
- **AGY 수동 변이 시험 4 건 (층 A)** `[직접 재현]` (`[E7]`):
  1. `resolve_k_floor` → `k - 1` (`k < k_floor_pin` 모사): **`test_a1`, `test_a5` 실패** (포착 ✓).
  2. `lid_cover_fraction` → `k - 0.5 - z/dx` (반 칸 부호 뒤집기): **`test_a4` 실패** (포착 ✓; `test_a3` 은 연속성만 보므로 `test_a4` 가 필수).
  3. `validate_bc_modes` 에서 `sz` 정수 검사 제거: **`test_a2`, `test_a5` 실패/오류** (포착 ✓).
  4. `lid_cover_fraction` → legacy 계단 복원: **`test_a3`, `test_a4` 실패** (포착 ✓).
  - (단 `test_a5` 에 CLI `4c sz = -1` 변이/시험이 빠져 있어 `W1E-RII-P2-01` 을 놓쳤다.)

### 질문 8. 대가 · 원장
- **Wave 1E 도구 거부 ("설계대로")** `[직접 재현]`: `suyoung_3d_wave1e.py` (L72–73, L259), `suyoung_3d_wave1e_stage0.py` (L71–72, L903), `make_suyoung_3d_wave1e_stage0_blocks.py` (L38, L80, L126) 모두 Wave 1E 생산자 sha256 (`3b0b47e4…`) 에 고정돼 있으며, HEAD 에서 세 시험은 각각 `F1 / F27(S1) / F13+E1` 으로 거부한다.  임시 복사본에 `git show 66c2349de:scripts/suyoung_3d_am_benchmark.py` 를 되돌려 넣으면 **세 시험 전부 100 % 통과 (`60/60 OK`, `51/51 OK (1 skip)`, `40/40 OK`)** 함을 직접 재현했다.  즉 Wave 1E 기록은 `66c2349de` 에서 그대로 재현 가능하며, Wave 1F 는 새 sha256 핀의 새 도구(시험 먼저)가 필요하다는 `README §6` · `§10 Q10` 결론은 **옳다**.
- **원장 (`docs/reviews/findings.json`)** `[직접 재현]`: `check_review_findings.py` `rc = 0` (`원장 자기일관 ✓`).  `W1EH-P101` (`claimed_fixed`, `claimed_fixed_sha = 662634c3d`, 범위: 새 인자 켠 새 세대 · CPU 작은 침대 · GPU/실침대/12c 미확인 · Codex verified 아님) 과 `W1EH-P102` (`open` + `partial_note` = 작아지고 Q3 로 옮겨짐) 모두 증거와 일치한다.

### 질문 9. (보조) 핀에 더 있는 (a′) 경사 인자가 legacy · (a) 를 바꾸지 않았는가
- **diff · 메타 · npz 감사 (`662634c3d..afd05b631`)** `[직접 재현]`:
  - 커널 3 · 7 단계: `if ti.static(lid_ramp_on): ... elif ti.static(lid_linear): ... else: ...` 로 `(a)` (`elif`) 와 `legacy` (`else`) 분기가 `662634c3d` 와 줄 단위로 동일하다.
  - `make_bc_fix_meta`: `lid_ramp_cells is None` 일 때 키 순서 (5 키) 와 값이 `662634c3d` 와 완전 일치하고, 경사를 켠 경우에만 끝에 `lid_ramp_cells`, `lid_ramp_shape` 를 덧붙인다 (`[E3]`).
  - `save_benchmark_state_npz`: `bc_fix_meta.get("lid_ramp_cells") is not None` 일 때만 npz 에 2 멤버를 추가한다 (`[E3]`).
  - `lid_ramp_fraction(k, z, dx, 1.0, "linear") == lid_cover_fraction(k, z, dx)` 최대 오차 `0.000e+00` (`[E4]`).
  - `test_suyoung_3d_lid_ramp.py`: `662634c3d` 에서 **오류 8 · 실패 1** → HEAD 에서 **9/9 OK** 직접 재현.
  - **로컬 1 스레드 Taichi CPU 직접 재현**: `D0` (`66c2349de` off ↔ HEAD off = 영수증·npz 바이트 완전 일치), `D1` (`662634c3d` `k_floor+linear` ↔ HEAD `k_floor+linear` = 영수증·npz 바이트 완전 일치), `D2` (HEAD `(a)` ↔ HEAD `(a) + W=1 linear` = 경사 키/멤버 2 개 제외 전부 바이트 일치) — **3/3 완전 재현**!
- **[참고 · P 없음 · 범위 밖 (a′) 물리 참고]**: `[E4]` 단일 마디 이중 묶음 계산에 따르면 `W = 2 smoothstep` 도 `Mach 0.015` 의 90 % 압축 폭 `0.2278 dx` 가 생산 `Mach 0.0025` 에서 `0.1240 dx` (`Mach 0.00125` 에서 `0.0984 dx`) 로 줄어든다 (`Mach^{1/3}` 스케일).  작은 CPU 침대 `(a′)` 비교에서 우승 후보가 나오면 생산 `Mach 0.0025` 에서의 재날카로워짐 여부를 한 번 점검하는 것이 안전하다.

---

## 4. `README.md` §0–§9 문장 전수 대조 표 (질문 10)

대상: `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/README.md` §0–§9 (L1–L125).

| 자리 | 문장 / 핵심 표현 | 근거 (diff · 시험 · 증거) | 판정 | 비고 |
|---|---|---|---|---|
| 머리 L1–6 | 작성일·지위 (`Wave 1F 등록 아님`)·`DEVELOPMENT_DATA_ONLY`·`GPU 0 · 서버 0`·표지 규칙 | `README.md` L1–6, `bitproof_summary_20261209.json` | **맞음** | `[원자료 대조]` |
| §0 L8–12 | 닫는 것 (바닥·뚜껑 (a)·기본 끔·시험 먼저·CPU 1 스레드 비트 증명) / 닫지 않는 것 표 | diff `66c2349de..662634c3d`, `[E1]–[E8]` | **맞음** | `[직접 재현]` |
| §1 L14 | `scripts/suyoung_3d_am_benchmark.py` 만 변경 · `stage4_dev.py` 무변경 | `[E1]` (`stage4` sha256 `3556aa8f…` 불변) | **맞음** | `[직접 재현]` |
| §1 L18 | 바닥 BC `k <= k_floor`, 호스트 `k_floor = z_base + sz`, `k_floor·dx = z_floor_box` 단언, 복셀/Φ/z_bed/AM 높이 동일 기준 | L1187, L3350, L3967–3971, L4296–4297, L4540–4541, L4733, L4810–4832, L4927–4939; `[E2]` 28/28 | **맞음** | `[직접 재현]` |
| §1 L19 | 비정수 `sz` 거부 (`ValueError · CLI rc 2 · 포장 · taichi 전`) · `k_floor < 2` 도 거부 | L97–125, L3895–3967, L5274–5279; `[E3]` | **고칠 것** | 비정수 `sz` 는 맞으나 **`k_floor < 2` (`4c sz=-1`) 는 패킹·taichi 뒤 `rc=1`** (`W1E-RII-P2-01`) |
| §1 L20 | 뚜껑 BC `c = clamp(k + 1/2 - z_lid/dx, 0, 1)`, `c = 1` 옛 묶음, 높이 고정 유지 그대로 | L128–133, L4317–4321, L4561–4565, L4797; `[E4]` | **맞음** | `[직접 재현]` (3·7 단계 이중 묶음 `2c-c²` 는 §5 보강) |
| §1 L21 | 영수증 · npz 새 키 다섯 (`… floor_plane_box (npz 도 같은 표지)`) | L172–190 vs L3589–3598; `[E3]` | **고칠 것** | **npz 는 `floor_plane_box` 빠진 4 멤버** + `floor_plane_k=-1` 센티넬 (`W1E-RII-P2-02`, §4 L62 와 자체 모순) |
| §1 L22 | CLI `RUN_3WAY --floor-bc --lid-bc` · 기본 `legacy` · 거부는 `rc 2` | L5200–5215, L5273–5279; `[E3]` | **고칠 것** | `k_floor < 2` (`4c sz=-1`) 및 범위 밖 shift 는 `rc = 1` (`W1E-RII-P2-01`) |
| §1 L24 | 생산자 sha256 셋 (`3b0b47e4… → 00940ca1… → 452af29b…`) · stage-4 (`3556aa8f…`) | `[E1]` | **맞음** | `[직접 재현]` |
| §1 L25 | 호스트 정수 비교로 float32 칼날 제거 · 정수 `sz` 에서 옛 식과 같은 실수 | `[E2]` 28/28 float64 비트 일치 | **맞음** | `[직접 재현]` |
| §2 L29–30 | 두 모드 · 층 A/B · 작은 침대 (`lx=2.5`) 가 생산 격자 float32 바닥 재현 | `test_suyoung_3d_bc_fix.py`, `[E2]` | **맞음** | `[직접 재현]` |
| §2 L32–46 | 시험 표 `a0–a5 · b1–b4` · 셈 (`legacy 6 실패 · fixed 전 9 오류 → 뒤 10/10`) | `[E7]` (층 A 직접 재현), `before_tests`/`after_tests` (층 B 원자료 대조) | **맞음** | 층 A `[직접 재현]` · 층 B `[원자료 대조]` |
| §3 L50–53 | `s8_0` (`3140/0.477/0.340/0.160 → 4400/0.584/0.309/0.324`) · `f6` (`4340/0.762/1.443/1.134 → 3760/0.646/1.073/1.046`) | `before_tests` L454–455, `after_tests` L170–171, `bcfix_measure.py` | **고칠 것** | `f6` 및 `s8_0` 걸음/Φ 는 맞으나 **`s8_0` 의 `0.340/0.160 · 0.309/0.324` 는 커밋 증거에 미수록** (`W1E-RII-P3-01`) |
| §3 L55 | Wave 1E 와 한 표에 두지 않음 (새 코드 세대 · 침대/Mach 다름) | `README.md` L55 | **맞음** | `[원자료 대조]` |
| §4 L59–62 | 도구·환경·600 걸음 = 뚜껑 `1.45` 칸 (`1.4542 dx`) · 휘발 키 6 · 새 키 5 · 새 멤버 4 | `bitproof_bcfix.py`, `[E4]`, `[E6]` | **맞음** | `[직접 재현]` |
| §4 L64–74 | `C0/P1/P2/P3/P4/N1/N2` 표 · **`"바이트 같음"`** · **`"버그도 그대로 남음"`** | `bitproof_summary_20261209.json`, 로컬 1 스레드 Taichi 7/7 재현 (`P4/N1/P3/P1/N2`) | **맞음** | `[직접 재현]` — `"바이트 같음"` 은 CPU 1 스레드·동일 기계·휘발 키 제외 영수증+npz 바이트로 범위가 정확함; `"버그도 그대로 남음"` 도 `P4` 일치 + `N1` 600 걸음 차이 + 긴 `f6` (`-0.9074 dx`) 로 입증됨 |
| §4 L75 | 긴 런 짝 (`f6 7,489`, `s8_0 5,325`, `s8_h 5,965`, `3/3 IDENTICAL`) | `long_legacy_compare_20261209.json`, `[E6]` | **맞음** | `[원자료 대조]` |
| §5 L79–85 | `s8_0` 급등 표 (`17→4`, `10→0`, `21→9`, `82.62→14.18`, Q1–Q4 평균) | `before_tests`, `after_tests`, `bitproof_log`, `[E5]` | **고칠 것** | 숫자는 원자료 일치하나 **런 길이 (`3,140` vs `4,400`) · 면 통과 수 (`8` vs `11`) 정규화 및 `>= 4 MPa` (`29→40`, 통과당 동일) 누락** (`W1E-RII-P2-03`) |
| §5 L87 | 등록 `b3` 통과 · 급등 크기 **`"약 1/6"`** (`82.6 → 14.2 MPa`) | `[E5]` (`14.18 / 82.62 = 0.1716 = 1/5.83`, 오차 2.9 %) | **맞음** | `[직접 재현]` |
| §5 L88–89 | 사후 Q3 몰림 (`8/9`, `4×tail = 4.3e-4`) · **`"위상을 반 칸 옮겼지만"`** · 잠김 미제거 · `(b)` 미구현 | `[E4]`, `[E5]`, `after_tests` L174–179 | **맞음** | `[직접 재현]` — `d = 0.50 dx` 시작 + `2c-c²` 집중으로 반 칸 위상 이동 확인 |
| §5 L90 | `왜 남나 [추정]` (한 층 경사 시작 속도차) | `[E4]` | **고칠 것** | 방향은 맞으나 **3·7 단계 이중 묶음 (`2c-c²`) 과 `Mach^{1/2}` 날카로워짐 누락** (`W1E-RII-P2-03`) |
| §5 L91 | 범위 (작은 CPU 침대 한 런 · Mach 0.015 · 실침대 미확인) | `README.md` L91 | **맞음** | `[원자료 대조]` |
| §6 L95 | 새 코드 세대 · `bc_fix_generation` · `(npz 같은 표지)` | L180–186, L3589–3598 | **고칠 것** | `npz` 는 4 멤버 (`W1E-RII-P2-02` 연동) |
| §6 L96 | Wave 1E 도구 거부 **`"설계대로"`** · 실패 수 (`1`, `27`, `13+1` · 옛 생산자 시 OK) · `22/13 OK` · **`"게이트 (scripts/check_all.sh) 에 걸려 있지 않다"`** | `[E1]` (`check_all.sh` / CI 0 건), `[E8]`, `66c2349de` 복원 재현 (`60/60`, `51/51 (S1)`, `40/40`) | **맞음** | `[직접 재현]` (`ibb_block` 의 `skipped=1` 표기 생략은 경미) |
| §6 L97 | 관문 8 팔 재실행 어림 (`≈ 23.5 GPU-h`, v/2 `≈ 2 배` `[추정]`) | `plan_after_hold_v2_20261208.md` §5-3 | **맞음** | `[원자료 대조]` |
| §7 L101–104 | GPU 비트 · 12c 런 · 실침대 · 뚜껑 (a) 목표 판정 묶임 미확인 | `README.md` L101–104 | **맞음** | `[원자료 대조]` |
| §7 L105 | `damp_ul_c · 유지 끝 아래판/위판 비 · 희박파 읽기 — 그대로 [미확인]` | `docs/reviews/findings.json` (`W1EH-P102`) | **고칠 것** | 원장에서 `damp_ul_c` 및 유지 끝 비 상관은 이미 확인됨 (`W1E-RII-P3-02`) |
| §8 L109–111 | 원장 `W1EH-P101` (`claimed_fixed`) · `W1EH-P102` (`open` + `partial_note`) · 폴더/시험 목록 | `findings.json`, `check_review_findings.py` (`rc = 0`), `[E8]` | **맞음** | `[직접 재현]` |
| §9 L113–124 | 재현 명령 (층 A · 층 B · 비트 증명) | `[E7]`, 로컬 1 스레드 Taichi 실행 | **맞음** | `[직접 재현]` |

---

## 5. 닫힌 항목 · 닫지 않은 것 · 돌린 명령

### 닫힌 항목 / 열린 항목
- **`W1EH-P101` (바닥 BC)**: **조건부 닫힘 (`claimed_fixed` 지지 · 범위 한정)** — `--floor-bc k_floor` 정수 `sz` 새 세대 런의 수식·명목 바닥 일치·B-spline 경계·`6c` 활성화 (`N1`)·`8c` 비변화 (`P1`)·기본 끔 바이트 동일 (`P3/P4/D0`) 모두 `[직접 재현]`.  단 비정수 `sz` 미지원 (z 정렬 범위 밖), `4c sz = -1` 거부 시점 (`W1E-RII-P2-01`), npz 4 멤버 표지 정합 (`W1E-RII-P2-02`), GPU/실침대/12c 런 미확인은 열린 한계로 유지.
- **`W1EH-P102` (뚜껑 BC)**: **열림 (`open` 유지 지지)** — `(a)` 선형 가중은 등록 `b3` (Q1) 를 통과하고 큰 급등을 줄였으나 Q3 (`0.50–0.75 dx`) 에 위상 잠김이 옮겨 남고 생산 `Mach 0.0025` 에서 `2.4×` 재날카로워진다 (`W1E-RII-P2-03`).  `(a′)` 비교 / `(b)` 검토는 후속 범위.
- **새 항목 (모두 열림 · Wave 1F 등록 전 정리 대상)**: `W1E-RII-P2-01`, `W1E-RII-P2-02`, `W1E-RII-P2-03`, `W1E-RII-P3-01`, `W1E-RII-P3-02`, `W1E-RII-P3-03`.

### 돌린 명령 (리포 맨 위 기준 · 서버 접속 0 · GPU 0)
1. `git checkout -b agy/review-w1erii-1209 afd05b6315a028ad68cbb7a9ecd34b26ff18227c`
2. `git diff 66c2349de 662634c3d -- scripts/suyoung_3d_am_benchmark.py` 및 `git diff 662634c3d afd05b631 -- scripts/suyoung_3d_am_benchmark.py`
3. `BCFIX_MODE=legacy python3 scripts/test_suyoung_3d_bc_fix.py -v` (`FAILED: failures=3, skipped=6`)
4. `BCFIX_MODE=fixed python3 scripts/test_suyoung_3d_bc_fix.py -v` (`OK: skipped=4`)
5. `python3 scripts/test_suyoung_3d_lid_ramp.py -v` (`9/9 OK`; 임시 복사본 `662634c3d` 생산자에서는 `errors=8, failures=1`)
6. `python3 scripts/test_suyoung_3d_am_benchmark.py` (`22/22 OK`) · `python3 scripts/test_suyoung_3d_wave1d.py` (`13/13 OK`)
7. `python3 scripts/test_suyoung_3d_wave1e.py` (`F1`), `test_suyoung_3d_wave1e_ibb_block.py` (`F27, S1`), `test_suyoung_3d_wave1e_stage0.py` (`F13, E1`) — 임시 복사본에 `git show 66c2349de:scripts/suyoung_3d_am_benchmark.py` 복원 시 각각 `60/60 OK`, `51/51 OK (S1)`, `40/40 OK`
8. `python3 scripts/check_review_findings.py` (`rc = 0`, `원장 자기일관 ✓`)
9. 로컬 1 스레드 Taichi CPU 교차검증 (`TI_CPU_MAX_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, Python 3.11.18, NumPy 2.4.6, Taichi 1.7.3, 600 걸음 짧은 런 9 회: `66c2349de` / `662634c3d` / `afd05b631` 대조 → `P4, N1, P3/D0, P1, N2, D1, D2` 7/7 일치)
10. `python3 docs/reviews/agy_route_ii_producer_evidence_20261209/verify_route_ii_producer.py` (비-taichi 2 회 + taichi 환경 1 회 = 3 회 바이트 완전 일치, `6,699 B`, sha256 8b13480e5bba11ca999ca39dd62faec6355f76611559f32e534535a355f2a4aa)
