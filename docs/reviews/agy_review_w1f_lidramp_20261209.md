[AGY 독립 리뷰] W1F-LRP-1209 — 조건부 GO
요청: docs/reviews/agy_w1f_lidramp_request_20261209.md
독립성 한정: 본 묶음(뚜껑 (a′) 단계 1 실행 · 로컬 비트 대조 · 결과 보고 · Wave 1F 등록 초안) 은 agy 실무 창이 작성했고, 본 반박은 agy 다른 창이 수행했다(같은 앱 · 서로 다른 창 · 판정 표지 Antigravity · Codex verified 아님 · 1저자 확인 전 권고 · 원장 처리 = 일요일 Claude).

---

## 1. 결론과 범위

- **판정**: **조건부 GO** — 새 **P1 0건** · **P2 3건** · **P3 3건** (`HOLD` 기준 = 보고 숫자 · G1/G2 1 ULP 원인 판정 · 조건부 `A_PRIME_NO_REMOVAL` 결론 · Wave 1F 등록 초안의 핵심 계약을 뒤집는 새 P1 만; P2 · P3 는 알려진 한계 및 비준 · 구현 전 보완 조건으로 기록).
- **범위별 세부 판정**:
  1. **뚜껑 `(a′)` 단계 1 CPU 비교 결과 (`lidramp_stage1_20261209.json` · `lidramp_stage1_screen_20261209.txt` · `lidramp_local_bitcheck_20261209.json` · `lidramp_stage1_report_20261209.md`)**: **GO** — `lidramp_compare.py` 를 import 하지 않은 독립 재산출에서 7팔 전 지표 · 관문 G1–G3 · 조건부 §11-5 규칙(`A_PRIME_NO_REMOVAL`, 0/4) · 보고서 표 및 화면 로그가 **오차 0** 으로 재현되었고, G1/G2 `±0.01 MPa` (= 1 ULP) 교차-CPU 원인 판정과 `lidramp_compare.py:206,387` `KeyError: 'next'` 버그(`--out` JSON 완결성 무영향)가 원자료 및 코드 AST 로 확인되었다 (`[직접 재현 · 원자료 대조]`). 단, 선택지 `(C)` 에 대한 `Mach^{1/3}` 재집중 경고 누락(`W1F-LRP-P2-03`), 미수록 원 행 표지(`W1F-LRP-P3-01`), H-on 하위 예측 기각 표기(`W1F-LRP-P3-02`)를 한계로 기록한다.
  2. **Wave 1F 사전등록 초안 (`docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md`)**: **조건부 GO** — 코드 세대 격리 · 문턱 무변경 · Q4(`0.5`) vs Q5(`0.125`) 정합 · 16 오프셋 비관통 fail-closed HOLD · `W1ES0-P201` 6종 거부 + `W1ES0-P301` LF 고정 · 보류 ② `diagnostic_only` 격리 · GPU 실행 0건 · 공개 리포 위생이 모두 성립한다 (`[직접 재현 · 원자료 대조]`). 단, **Wave 1F 비준 및 새 도구 코드 구현 전에 아래 P2 3건 (`W1F-LRP-P2-01`–`03`) 을 등록 초안에 반영해야 한다**.
- **1저자 결정 (`W1F-Q1`–`W1F-Q5`) 에 닿는 사항 한 줄**:
  - **`W1F-Q1`**: **`(A)` 뚜껑 `(b)` 권고를 더 강하게 지지** — `R2S` 는 `Mach 0.015 → 0.0025` 감속 시 이중 클램핑 `Mach^{1/3}` 축척으로 90% 위상 폭이 `1.84×` 좁아져 `(C)` 에서도 위상 집중이 사라지지 않고 오히려 날카로워질 물리 예측(`W1F-LRP-P2-03`); 단 `(A)` 채택 시 압력 유지 규약의 `EVAL_W1F_QS` 유지 시간 검사 식을 구현 전 등록에 먼저 잠가야 한다. **`W1F-Q2` `(가)` `0.125 0.125 0.0`** · **`W1F-Q3` `(가)` 0번 GPU 확인 팔** 지지. **`W1F-Q4` `(가)` 계층 1+2 (`diagnostic_only`)** 는 `W1F-LRP-P2-01` (`.npz` 씨앗 재생성 입력 결합 · `T13` 가드 추가 · `se_gids`/`int32` 정정 · `full_mpm` 변형 AM 정의 고정) 반영 후 구현 가능. **`W1F-Q5`** 일괄 확정 지지(`W1F-LRP-P2-02` `k_floor < 2` 거부 시점 · 7:6 경사 키, `W1F-LRP-P2-03` `n ≥ 5` 실효 문턱 반영 조건).
- **리뷰 핀 및 추론 강도**:
  - **추론 강도**: `xhigh` (1저자 지정).
  - **바탕 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` @ `afd05b6315a028ad68cbb7a9ecd34b26ff18227c`.
  - **반입한 실무 묶음**: `AGY_HANDOFF-1209_practice_01.zip` (97,127 B · sha256 988f2ddf6ab81e17909b08fca90669d6a67eded8651828fb199cb2ea0537b6dd · `SHA256SUMS.txt` 14/14 일치 · 3개 패치 `git am --3way` 로컬 반입 끝 커밋 `d0ef08c57dbf75086e387452904c9599a1052ba6`, `stable patch-id` 3/3 일치: 8ac253d5614c93d18d710bd7eb84c7dd4a1c17f3 · 325ac7ffa0e68ef81c2b7bc15693d9816b62f53a · f3347cc9f888688c6687f2b5a8a7821923a90aa7).
- **값 열람 및 안전 경계 기록**:
  - **열람**: `lidramp_stage1_20261209.json`, `lidramp_stage1_screen_20261209.txt`, `lidramp_local_bitcheck_20261209.json`, `lidramp_stage1_report_20261209.md`, `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md`, `docs/collab/agy_to_claude/20261209-0625_wave1f-lidramp-and-prereg.md`, 대조 기준(`bcfix_route_ii_20261209/README.md`, `lidramp_compare.py`, `lidramp_bitcheck_20261209.json`, `plan_after_hold_v2_20261208.md`, `mpm_coverage_interface_design_memo_20261103.md`, `agy_review_w1e_s0_20261209.md`, `CLAUDE.md` L46, `scripts/suyoung_3d_am_benchmark.py`).
  - **미열람 · 미실행**: 패치 1번 코팅 3A-0 처분안 2파일(본 요청 범위 밖 · 미열람), 12-07 트랙 B 54런 값, W_ad 23런 재확정 ③ 판정 지표, Rint σ (`verdict_results.json`), 타 리뷰어 판정문. 원격 서버 접속 · 잡 발사/취소 · GPU/MPM 시간 적분 0회.

---

## 2. 새 P1 · P2 · P3 목록

> `HOLD` 기준: 보고 숫자 · G1/G2 1 ULP 진단 · 조건부 `A_PRIME_NO_REMOVAL` · Wave 1F 핵심 계약을 뒤집는 새 P1 만. 새 P1 은 **0건**이며, 아래 P2 3건은 Wave 1F 비준 · 구현 전에 등록 초안에 반영해야 할 설계/명세 틈이고, P3 3건은 출처 표지 · 표현 정밀화 권고다.

| ID | 등급 | 요약 | 근거 표지 |
|---|---|---|---|
| `W1F-LRP-P2-01` | **P2** | `preregistration.md` §5-2 보류 ② 계층 2 명세의 코드 불일치 4건: `.npz` 에 초기 씨앗 좌표/반경 및 재생성 핵심 인자(`d_se_um`, `am_wt_frac` 등) 부재 · `T13`(씨앗 재생성 가드) 누락 · `.npz` 멤버명/형 오기(`se_grain_id int64` → 실제 `se_gids` / `vox_se_gid_load` `int32`) · `full_mpm` 변형 AM 자유표면 정의 누락 | `[직접 재현 · 원자료 대조]` (`V6`) |
| `W1F-LRP-P2-02` | **P2** | `preregistration.md` §1-1 L40 (`k_floor < 2` 패킹 · Taichi 전 `rc = 2` 거부) 이 고정 생산자 `452af29b...` 와 불일치(`4c · sz = -1` 에서 `import taichi` + 패킹 진입 후 L3967 미포착 `ValueError` `rc = 1`) + §4-1 L136 `영수증 5 vs .npz 4` 표기가 `(B)` `R2S` 의 `7 vs 6` 경사 키 및 `legacy+linear` `floor_plane_k = -1` sentinel 누락 | `[직접 재현]` (`V5`) |
| `W1F-LRP-P2-03` | **P2** | (a) `lidramp_stage1_report_20261209.md` §5 L125 선택지 `(C)` 가 `Mach 0.015 → 0.0025` 감속 시 `R2S` 이중 클램핑 90% 폭이 `1.837×` 좁아지는 `Mach^{1/3}` 재집중을 미경고; (b) `preregistration.md` §4-1 L139 `4 × binom_tail < 0.01, n ≥ 4` 는 `n = 4` 에서 최악 `[4,0,0,0]` 도 `0.015625 > 0.01` 로 수학적 도달 불가(실효 `n ≥ 5`) | `[직접 재현 · 추론]` (`V4`) |
| `W1F-LRP-P3-01` | **P3** | `lidramp_stage1_report_20261209.md` L49–51 최대 상승 원 행(`L0: 3020→3040, 0.04876→0.13137`; `A1/R1L: 2840→2860, 0.09456→0.10875`) 이 커밋된 `lidramp_stage1_20261209.json` 에 미수록(0/8 토큰 — 미커밋 `--work` 영수증 출처 `[요청자 보고]`) | `[원자료 대조]` (`V2`) |
| `W1F-LRP-P3-02` | **P3** | (a) 보고서 L19 · L107 이 H-on 확인을 강조하나 `README §11-5` L216 하위 예측(*"smoothstep 도 같은 ¼"*) 은 `R1S (Q3→Q4)` · `R2S (Q1→Q2)` 2/4 기각(`onset_prediction_held = False`) — 핵심 기전 확인과 하위 예측 기각 분리 필요; (b) `preregistration.md` §4-2 #5 에 `inputs[]` 비공집합 기대 개수/목록 및 `registry_sha256` 대조 명시 권고 | `[원자료 대조]` (`V2`, `V7`) |
| `W1F-LRP-P3-03` | **P3** | `preregistration.md` 소소한 정밀화 3건: §3-1 L109 `0.35 <= \|Δh/dx_8\| <= 0.65` 표지는 `sz = 0.0` 에서 기존 `sz = 0.5` 원인 부재 병기 · §3-2 L120 `C1R` 합격 기준(`EXACT`/`WITHIN_TOL`) 및 §2-2 L97 `--time`/카드 배치 `W1F-Q1` 뒤 확정 명시 · §6 L190 `0.180 → 0.015 GPa` 출처(`L0 0.17973 → A1 0.01485 GPa`) 명기 | `[원자료 대조]` (`V2`, `V5`) |

### `W1F-LRP-P2-01` — 보류 ② 계층 2 사후 `.npz` 모듈 명세와 생산자 `.npz` 페이로드 불일치
- **위치**: `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md:172, 176, 179, 183` vs `scripts/suyoung_3d_am_benchmark.py:3485-3600` · `docs/reviews/mpm_coverage_interface_design_memo_20261103.md:78, 127`
- **반례**: `save_benchmark_state_npz` 를 `full_mpm` 인자로 직접 호출해 생성된 `.npz` (30개 멤버) 와 `prepare_shifted_3way_initial_state` 시그니처를 대조한 결과 4건이 불일치한다 (`[직접 재현]`):
  1. **초기 씨앗 상태 및 재생성 인자 부재**: L172 는 *"Wave 1F `.npz` 상태(초기 씨앗 상태 + 유지 끝 `load` 상태)"* 라고 적었으나, `.npz` 에는 `load` / `ul` 상태만 저장되며 초기 좌표(`init` 키 0건)가 없다. `prepare_shifted_3way_initial_state` 로 씨앗을 결정적 재생성하려면 `d_se_um`, `am_wt_frac`, `n_am_target`, `d_am_um`, `am_clear_um`, `se_clear_um` 이 필요하나 이 6개 키 모두 `.npz` 에 없으므로, 쌍을 이루는 영수증 JSON · 등록 팔 표에서 결합해 재생성하고 `pack_sha256` · `n_pts_se` · `n_pts_am` · `z_floor_box` · `am_centers_init_um` 대조를 강제해야 한다.
  2. **`T13` (씨앗 재생성 가드) 누락**: L183 의 필수 시험 6개(`T1, T4, T5, T7, T12, T14`)에 설계 메모 §5-1 의 **`T13` (번호 다시 붙이기 / 재생성 씨앗 ↔ 저장 끝 점 대응 가드)** 및 `T2` (`h` 사다리 치우침) · `T8` (공극 넘는 거짓 계면 0) 이 빠져 있다.
  3. **멤버명 및 dtype 불일치**: L179 는 `.npz` 의 `se_grain_id (R1-03 int64 불변 할당)` 을 지목하나, 실제 `.npz` 에 `se_grain_id` 키는 없고 점 단위 `se_gids` (L3532) 와 복셀 단위 `vox_se_gid_load`/`vox_se_gid_ul` (L3578) 가 저장되며, `max <= 2^31 - 1` (`n_se = 2,555`) 일 때 둘 다 **`int32`** 로 축소 저장된다.
  4. **변형 가능 `full_mpm` AM 정의 누락**: 설계 메모는 강체 구 AM(50kg DEM)을 전제했으나 Wave 1F `full_mpm` 은 변형하는 MPM AM 점 구름(`am_pts_load`, `am_gids`, `sid_vox_load`)이다. `C_end(0)` 와 AM 자유 표면 분모가 변형 후 `sid_vox_load` / `am_pts_load` 기준인지 강체 근사 구(`am_centers_load_box`, `am_radii_box`) 기준인지 고정되지 않았다.
- **재현 명령**: `python3 docs/reviews/agy_w1f_lidramp_evidence_20261209/verify_w1f_lidramp.py` (`[V6]`)
- **기대값 vs 실제값**: 기대 = `.npz` 단독 입력 여부 · `se_gids`/`vox_se_gid_load` (`int32`) · 영수증 결합 재생성 + `T13` 가드 · `full_mpm` AM 표면 정의가 코드와 1:1 정합; 실제 = `has_init_key=False`, `has_se_grain_id_key=False`, `dtype=int32`, `MISSING_SEED_REGEN_KEYS=['d_se_um', 'am_wt_frac', 'n_am_target', 'd_am_um', 'am_clear_um', 'se_clear_um']`, `T13_present=False` (`[직접 재현]`).
- **P2 판정 사유**: `contact_area_role = "diagnostic_only"`, `contact_area_gated = false` 로 격리돼 Wave 1F 관문 판정 · 숫자에 영향을 주지 않으며, `W1F-Q4` 확정 및 사후 모듈 구현 전 등록 문구 보완으로 해소 가능하다.

### `W1F-LRP-P2-02` — `k_floor < 2` CLI 거부 시점 불일치 및 Q7 `.npz` BC 키 수(`7:6` / `-1`) 누락
- **위치**: `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md:40, 136` vs `scripts/suyoung_3d_am_benchmark.py:97-125, 172-190, 3589-3599, 3895-3973, 5272-5280`
- **반례**: 고정 생산자(`452af29b...`) 의 `RUN_3WAY` CLI 에 두 반례를 직접 실행했다 (`[직접 재현]`):
  1. 비정수 `sz`: `--floor-bc k_floor --grid-origin-shift 0 0 0.5` → `validate_bc_modes` (L5275) 에서 차단돼 `rc = 2`, `events = []` (Taichi · 패킹 진입 전 거부 — 일치).
  2. `k_floor < 2`: `--cells 4 --floor-bc k_floor --grid-origin-shift 0 0 -1` (`z_floor_base_cells = 2`, `sz = -1.0 ∈ [-1, 1]`, `k_floor = 1 < 2`) → `validate_bc_modes` 를 **통과**해 `run_am_3way_benchmark` 로 진입, `import taichi` (L3897) 와 전체 패킹 `prepare_shifted_3way_initial_state` (L3903) 를 수행한 뒤에야 L3967 `resolve_k_floor` 에서 미포착 `ValueError: k_floor=1 < 2` (**`CLI rc = 1`**, `rc = 2` 아님) 로 실패한다.
  3. `.npz` BC 멤버 수: `make_bc_fix_meta` / `save_benchmark_state_npz` 를 3조합으로 직접 호출한 결과, `(a)` (`k_floor + linear`) 는 영수증 **5키** vs `.npz` **4멤버** 이지만, `W1F-Q1 = (B)` (`k_floor + R2S` `--lid-ramp-cells 2.0 --lid-ramp-shape smoothstep`) 는 영수증 **7키** vs `.npz` **6멤버** (`+ lid_ramp_cells, lid_ramp_shape`) 이고, `legacy + linear` 는 영수증 `floor_plane_k = None` 인 반면 `.npz` 는 `floor_plane_k = -1` (`int32` sentinel) 로 기록한다.
- **재현 명령**: `python3 docs/reviews/agy_w1f_lidramp_evidence_20261209/verify_w1f_lidramp.py` (`[V5]`)
- **기대값 vs 실제값**: 기대(L40) = `k_floor < 2` 도 패킹 · Taichi 전 `rc = 2` 거부 및 L136 에 경사 7:6 / `-1` sentinel 명시; 실제 = `kfloor_lt2_4c -> rc=UNCAUGHT (CLI rc=1), events=['IMPORT_TAICHI', 'ENTER_PACKING']`, `kfloor+R2S` `receipt_keys=7 / npz_members=6`, `legacy+linear` `floor_plane_k_npz=-1` (`[직접 재현]`).
- **P2 판정 사유**: Wave 1F 등록 팔은 `6c/8c/10c · sz = 0` (`k_floor = 3, 4, 5 ≥ 2`) 이라 실제 런에서 `k_floor < 2` 에 닿지 않으나, `W1F-Q1 = (B)` 선택 시 무변경 생산자 계약과 L40/L136 문언이 직접 어긋나므로 비준 전 정정(또는 `(A)` 구현 시 `validate_bc_modes` 에 `k_floor < 2` 사전 검사 추가)이 필요하다.

### `W1F-LRP-P2-03` — `R2S` `Mach 0.0025` `Mach^{1/3}` 재집중 미경고 및 Q2 `n ≥ 4` 도달 불가 문턱
- **위치**: `lidramp_stage1_report_20261209.md:125` · `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md:53-54, 139, 203`
- **반례**:
  1. **이중 클램핑 `Mach^{1/3}` 재집중 (선택지 `(C)` 위험 누락)**: `compute_3way_physical_clock_schedule` 로 얻은 부분 걸음당 뚜껑 이동 `dz_15 = 0.002424 dx` (`Mach 0.015`) 와 `dz_25 = 0.000404 dx` (`Mach 0.0025`, 6배 느림) 에 대해 단일 마디 이중 클램핑(`Stage 3 + Stage 7`, 매 걸음 `2c − c²`) 충격 분포를 계산하면, 세 넓은 경사 팔 모두 실측 `mean_phase` 와 `d_onset + pk_M0.015` 의 차가 거의 일정한 `+0.11 dx` 침대 응답 지연(`R15L +0.1076`, `R2L +0.1060`, `R2S +0.1190 dx`)을 보인다 (`[직접 재현]`). 그런데 `R2S` (`W=2 smoothstep`, 시작부 `c(t) ~ 3 t²`) 를 **`Mach 0.015 → 0.0025` 로 6배 늦추면**, 한 칸당 클램핑 횟수가 6배 늘어 90% 충격 구간 폭이 **`0.2278 → 0.1240 dx` (`1.837×` 축소 · 이론 \(6^{1/3} = 1.817\))**, 충격 최댓값 위상이 `0.1503 → 0.0816 dx` 로 **오히려 날카로워지며 Q1 쪽으로 앞당겨진다** (`[직접 재현 · 추론]`). 그럼에도 보고서 L125 는 `(C)` 장점으로 *"실속도 `Mach 0.0025` 에서 `R2S` 의 M6 약잠김이 사라지는지 확인 가능"* 만 적고, M1 진폭은 줄어도 위상 집중(`R`)은 좁아질 수 있다는 물리적 반례 예측을 빠뜨렸다.
  2. **Q2 `4 × binom_tail < 0.01, n ≥ 4` 수학적 불일치**: `n = 4` 에서 최극단 몰림 `[4, 0, 0, 0]` 의 Bonferroni 보정 꼬리 확률은 \(4 \times 0.25^4 = 0.015625 \ge 0.01\) 이므로 **`n = 4` 는 `any_quarter_locked` (`< 0.01`) 를 결코 발동할 수 없다** (실제 `A1` `≥12 MPa` `[0, 0, 4, 0]` 도 `at = 0.015625` 로 비잠김; 실효 최소 건수는 **`n ≥ 5`**, \(4 \times 0.25^5 = 0.003906 < 0.01\); `n = 4` 는 단측 `b3` 만 발동) (`[직접 재현]`).
- **재현 명령**: `python3 docs/reviews/agy_w1f_lidramp_evidence_20261209/verify_w1f_lidramp.py` (`[V4]`)
- **기대값 vs 실제값**: 기대 = `(C)` 선택지에 `Mach^{1/3}` 위상 재집중 위험 병기 및 §4-1 L139 에 `n ≥ 5` (실효; `b3` 는 `n ≥ 4`) 명시; 실제 = `(C)` 위험 미기재 및 L139 `n ≥ 4` 고정 (`[직접 재현 · 추론]`).
- **P2 판정 사유**: Stage 1 실측 숫자와 `A_PRIME_NO_REMOVAL` 결론을 뒤집지 않고 오히려 `(A)` 뚜껑 `(b)` 권고를 보강하며, Q2 지표는 사후 보고 전용 열이므로 P2 로 분류한다.

### `W1F-LRP-P3-01` — 보고서 L49–51 최대 상승 원 행의 커밋 원자료 미수록
- **위치**: `lidramp_stage1_report_20261209.md:49-51` vs `lidramp_stage1_20261209.json`
- **반례**: 보고서 L49–51 이 인용한 걸음 · 압력 원 행 8개 토큰(`3020`, `3040`, `0.04876`, `0.13137`, `2840`, `2860`, `0.09456`, `0.10875`)은 커밋된 `lidramp_stage1_20261209.json` 에 0/8 존재한다 (`[원자료 대조]`, `V2`). 차분값 자체(`0.08261 → 82.61 MPa`, `0.01419 → 14.19 MPa`)는 JSON `max_rise_mpa` 와 일치하나 원 행 출처는 미커밋 `--work` 캐시 영수증이므로 `[요청자 보고 · 커밋 원자료 미수록]` 표지가 적절하다.

### `W1F-LRP-P3-02` — H-on 하위 예측 기각 분리 표기 및 §4-2 #5 공집합 · `registry_sha256` 보강
- **위치**: `lidramp_stage1_report_20261209.md:19, 107` · `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md:149`
- **내용**: (a) `README §11-5` L216 은 *"smoothstep 은 시작이 `t²` 로 더뎌 조금 늦지만 **같은 ¼** 에 몰린다"* 고 예측했으나 실제 `R1S` (`Q3 → Q4`, `mean_phase 0.9088`) 와 `R2S` (`Q1 → Q2`, `0.2693`) 둘 다 다음 사분면으로 넘어가 `onset_prediction_held = False` (2/4) 가 되었다. 보고서 §3-2 표에는 정직하게 `False *(경계 넘김)*` 를 적었으나 L19 · L107 요약 문장에서도 *"초반 클램핑 기전 확인 / 같은 ¼ 하위 예측 기각(2/4)"* 을 분리해 적는 편이 더 공정하다 (`[원자료 대조]`, `V2`). (b) `preregistration.md` §4-2 #5 (`inputs[]` 전 항목 일치) 는 구현 시 `inputs == []` 인 빈 리스트가 `all(...) == True` 로 공허 통과하지 않도록 **비공집합 기대 입력 목록/개수 일치** 및 `registry_sha256` 재계산 대조를 명시하는 편이 안전하다 (`[추론]`).

### `W1F-LRP-P3-03` — `preregistration.md` 소소한 정밀화 3건
- **위치**: `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md:97, 109, 120, 190`
- **내용**: (a) §3-1 L109 의 `0.35 <= |Δh/dx_8| <= 0.65` 표지 식은 Wave 1E `sz = 0.5` 바닥 오프셋 진단에서 온 것이므로 `sz = 0.0` (`(x, y)` 만 이동) 에서는 과거 바닥 오프셋 원인이 없음을 한 줄 밝히는 편이 명확하다; (b) §3-2 L120 의 `C1R` 1칸 굴림 시험 합격 기준(`EXACT`/`WITHIN_TOL`) 및 §2-2 L97 의 `--time` · LPT 카드 배치가 `W1F-Q1` 확정 뒤 고정됨을 명시하면 빈틈이 줄어든다; (c) §6 L190 의 `0.180 → 0.015 GPa` 는 `lidramp_stage1_20261209.json` 의 `L0` (`0.33966 − 0.15993 = 0.17973 GPa`) → `A1` (`|0.30916 − 0.32401| = 0.01485 GPa`) 과 일치하므로 출처 파일명을 괄호로 적으면 추적성이 좋아진다 (`[원자료 대조]`, `V2`).

---

## 3. 독립 숫자 교차검증 표 (Q1 · Q2 · Q3)

- **방법**: `docs/reviews/agy_w1f_lidramp_evidence_20261209/verify_w1f_lidramp.py` (`lidramp_compare.py` **미import** · `lidramp_stage1_20261209.json`, `lidramp_stage1_report_20261209.md`, `lidramp_stage1_screen_20261209.txt`, `lidramp_local_bitcheck_20261209.json`, `lidramp_bitcheck_20261209.json` 직접 판독 · `[직접 재현]`).
- **허용폭**: JSON 정수 · 반올림 저장 칸 · 논리 판정 = **차이 `0`**; 이항 꼬리 부동소수 = **`1e-15`**; 보고서 표 반올림 표시(`p×4` · `R` · `perm_p`) = 표시 끝자리 **`±0.5 ULP` (`< 0.6%` / `1e-4`)**.

### 3-1. 단계 1 7팔 지표 · 관문 G1–G3 · 조건부 §11-5 규칙 독립 재산출

| 칸 | 우리 값 (`lidramp_stage1_20261209.json` / 보고서) | 네 값 (`verify_w1f_lidramp.py`) | 차이 | 허용폭 | 판정 |
|---|---|---|---|---|---|
| `L0` (`steps` · `Φ` · `p_t/p_b` · `M1`) | `[3140,660,1525]` · `0.47734` · `0.33966/0.15993` · `82.61` | `[3140,660,1525]` · `0.47734` · `0.33966/0.15993` · `82.61` | `0` | `0` | 일치 `[직접 재현]` |
| `L0` (`≥4/≥8/≥12` · `M6 R/ph/p` · `lock_any`) | `29[28,1,0,0]` (`1.221e-15`) · `21[21,0,0,0]` (`9.095e-13`) · `17[17,0,0,0]` · `0.9266/0.0997/9.999e-5` · `True` | 동일 (꼬리 최대 오차 `≤ 1.11e-16`) · `True` | `0` (`≤ 1.11e-16`) | `0` / `1e-15` | 일치 `[직접 재현]` |
| `A1` / `R1L` (`steps` · `Φ` · `p_t/p_b` · `M1`) | `[4400,660,2105]` · `0.58396` · `0.30916/0.32401` · `14.19` | `[4400,660,2105]` · `0.58396` · `0.30916/0.32401` · `14.19` | `0` | `0` | 일치 `[직접 재현]` |
| `A1` / `R1L` (`≥4/≥8/≥12` · `M6` · `lock_any`) | `40[5,0,18,17]` (`1.861e-2`) · `9[0,0,8,1]` (`4.272e-4`) · `4[0,0,4,0]` · `0.4986/0.7536/9.999e-5` · `True` | 동일 · `True` | `0` (`≤ 1.11e-16`) | `0` / `1e-15` | 일치 `[직접 재현]` |
| `R15L` (`steps` · `Φ` · `p_t/p_b` · `M1` · `M6 p` · `lock`) | `[4420,660,2085]` · `0.58604` · `0.33787/0.34280` · `18.49` · `9.999e-5` · `True` | 동일 (`≥4: 31[2,25,4,0]`, `5.037e-10`; `≥8: 14[0,14,0,0]`, `1.490e-8`; `R 0.589818, ph 0.4012`) · `True` | `0` (`≤ 1.11e-16`) | `0` / `1e-15` | 일치 `[직접 재현]` |
| `R2L` (`steps` · `Φ` · `p_t/p_b` · `M1` · `M6 p` · `lock`) | `[4340,660,1905]` · `0.57782` · `0.33051/0.32757` · `14.28` · `9.999e-5` · `True` | 동일 (`≥4: 30[26,4,0,0]`, `8.096e-12`; `≥8: 16[15,1,0,0]`, `4.563e-8`; `R 0.589326, ph 0.1545`) · `True` | `0` (`≤ 1.11e-16`) | `0` / `1e-15` | 일치 `[직접 재현]` |
| `R1S` (`steps` · `Φ` · `p_t/p_b` · `M1` · `M6 p` · `lock`) | `[4360,660,2065]` · `0.57985` · `0.31738/0.29288` · `15.69` · `9.999e-5` · `True` | 동일 (`≥4: 51[18,0,8,25]`, `7.338e-4`; `≥8: 31[8,0,2,21]`, `2.666e-6`; `R 0.670289, ph 0.9088`) · `True` | `0` (`≤ 1.11e-16`) | `0` / `1e-15` | 일치 `[직접 재현]` |
| `R2S` (`steps` · `Φ` · `p_t/p_b` · `M1` · `M6 p` · `lock`) | `[4380,660,2045]` · `0.58190` · `0.32218/0.33007` · `9.06` · `0.0002` · `True` | 동일 (`≥4: 24[10,12,2,0]`, `2.880e-2`; `≥8: 2[1,1,0,0]`, `1.000`; `≥12: 0`; `R 0.224857, ph 0.2693`) · `True` | `0` (`≤ 1.11e-16`) | `0` / `1e-15` | 일치 `[직접 재현]` |
| 전 팔 `M5` 사분면 평균 · 보고서 표 · 화면 로그 전수 대조 | 7팔 `quarter_means` · 표 §3-1 · `screen` 7줄 | `screen=7/7` · `report_table=7/7` · `report_M5=7/7` · `mismatches=0` | `0` | `0` / 표시 끝자리 | 일치 `[직접 재현]` |
| 관문 `G1` (`L0`) · `G2` (`A1`) · `G3` (`R1L==A1`) | `G1 FAIL (-0.01)` · `G2 FAIL (+0.01)` · `G3 OK` → `TECH_HOLD` | `G1 FAIL (-0.01)` · `G2 FAIL (+0.01)` · `G3 OK` → `TECH_HOLD` | `0` | `0` | 일치 `[직접 재현]` |
| 조건부 §11-5 규칙 (`R15L · R2L · R1S · R2S`) | `removed=[F,F,F,F]` · `smaller=[F,F,F,T]` · `held=[T,T,F,F]` · `A_PRIME_NO_REMOVAL` (`0/4`) | `removed=[F,F,F,F]` · `smaller=[F,F,F,T]` · `held=[T,T,F,F]` · `A_PRIME_NO_REMOVAL` (`0/4`) | `0` | `0` | 일치 `[직접 재현]` |
| 동일 기계 비트 대조 (`D0 · D1 · D2`) | 컨테이너 `3/3 PASS` · 연구실 PC `3/3 PASS` · 교차 기계 `npz` 불일치 (`5b453155…` vs `a4a0478b…`) | `same_host_ok=True (3/3)` · `cross_host_npz_equal=False (3/3)` | `0` | `0` | 일치 `[원자료 대조]` |

### 3-2. 이중 클램핑 단일 마디 이론 대조 (`Mach 0.015` vs `Mach 0.0025` · `W1F-LRP-P2-03`)

| 팔 (`W`, 모양) | `d_onset` | `M0.015` `pk` / `s90` (`dx`) | `d_on + pk` | 실측 `mean_phase` | 응답 지연 | `M0.0025` `pk` / `s90` (`dx`) | `s90` 축소 비 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `A1` (`1.0`, `linear`) | `0.50` | `0.0339` / `0.0727` | `0.5339` | `0.7536` | `+0.2197` | `0.0141` / `0.0303` | `2.400×` |
| `R15L` (`1.5`, `linear`) | `0.25` | `0.0436` / `0.0897` | `0.2936` | `0.4012` | `+0.1076` | `0.0174` / `0.0372` | `2.413×` |
| `R2L` (`2.0`, `linear`) | `0.00` | `0.0485` / `0.1042` | `0.0485` | `0.1545` | `+0.1060` | `0.0202` / `0.0428` | `2.434×` |
| `R1S` (`1.0`, `smoothstep`) | `0.50` | `0.0945` / `0.1430` | `0.5945` | `0.9088` | `+0.3143` | `0.0517` / `0.0784` | `1.825×` |
| `R2S` (`2.0`, `smoothstep`) | `0.00` | `0.1503` / `0.2278` | `0.1503` | `0.2693` | `+0.1190` | `0.0816` / `0.1240` | **`1.837×`** |

---

## 4. 질문 Q1–Q8 항목별 답

### Q1. 단계 1 원자료 · 표 독립 재산출
- **결과 파일 SHA-256 및 생산자 핀**: `lidramp_stage1_20261209.json` (ba82185b06f0185aa94320934f79f4d007943ca8adc068d49982e64ea9b695b7), `lidramp_stage1_screen_20261209.txt` (4f64179a2ffd5bf0f09ce45cb2bf51ee37e6712f6407c04eafeebbf18a9b1247), `lidramp_local_bitcheck_20261209.json` (c117a2e9c3dda42792cb5fbb142a69c1dc69deaf571a54f92e946df2dd597cb8) 및 생산자 3파일 SHA-256 이 모두 요청서 및 JSON 기록과 완전 일치한다 (`[직접 재현]`, `V1`). `lidramp_compare.py --selftest` 도 `rc=0, LIDRAMP_COMPARE selftest OK (0 problems)` 로 통과한다 (`[직접 재현]`).
- **독립 재산출 및 보고서/화면 대조**: `lidramp_compare.py` 를 import 하지 않고 7팔 전 항목을 재계산한 결과 `recompute_mismatches = 0`, 이항 꼬리 최대 오차 `1.110e-16`, `quarter_means` 합 `n == n_load_rows - 1` 7/7 일치, 조건부 §11-5 규칙 **`A_PRIME_NO_REMOVAL` (`candidates = []`, `0/4`)** 이 정확히 재현되었다 (`[직접 재현]`, `V2`). 프로그램적 파서로 `lidramp_stage1_report_20261209.md` §3-1 표(7/7) · §3-1 M5 사분면 평균(7/7) · `lidramp_stage1_screen_20261209.txt` (7/7) 를 JSON 과 대조한 결과 **오차 0** 이다 (`[직접 재현]`, `V2`). 다만 보고서 L49–51 의 최대 상승 원 행 8토큰은 커밋된 JSON 에 없어 `W1F-LRP-P3-01` 로 기록했다 (`[원자료 대조]`).

### Q2. G1 · G2 `TECH_HOLD` (`0.01 MPa`) 원인 판정 및 도구 버그 확인
- **(가) 교차-CPU 1 ULP 원인 판정**: **증거와 논리적으로 정합한다 (`[원자료 대조 · 추론]`, `V3`)**. `lidramp_bitcheck_20261209.json` ↔ `lidramp_local_bitcheck_20261209.json` 대조에서, Wave 1E 원본 코드 `66c2349de` (수정 0줄, `D0`) 조차 컨테이너(`5b4531558b029496...`) 와 연구실 PC(`a4a0478b0c5f7183...`) 간 `state_npz_sha256` 이 다르고, 반면 같은 기계 안에서는 `D0 · D1 · D2` (짧은 런 600걸음) 와 `G3` (`R1L == A1`, 긴 런 7,165걸음) 가 **100% 바이트 일치**한다. 게다가 `L0` 와 `A1` 의 `steps_load`, `phi_at_target`, `q12`, 사분면 평균까지 모두 일치하고 `max_rise_mpa` 만 `−0.01 / +0.01 MPa` (= `1e-5 GPa`, 5자리 trace 반올림 1 ULP) 다르므로, 코드 회귀가 아니라 동일 소프트웨어 판(Python 3.11.18 · NumPy 2.4.6 · Taichi 1.7.3 LLVM 15.0.4)에서의 교차-CPU 타깃 ISA/FMA 코드 생성 차이로 보는 해석이 가장 설득력 있다. *(남는 대안 가능성 `[추정]`: OS 커널/glibc `libm` 구현 차이 — 역시 코드 회귀가 아닌 호스트 환경 차이에 속하므로 결론을 바꾸지 않는다.)*
- **(나) `TECH_HOLD` 무변경 보존**: **옳다 (`[원자료 대조]`)**. 실행 뒤 `gate_recorded()` 허용폭을 사후 완화해 `TECH_HOLD` 를 지우지 않고 공식 JSON 과 화면 로그를 그대로 보존한 뒤 조건부 규칙 판독을 분리 보고한 처리가 사후 규칙 변경 금지 원칙에 맞는다.
- **(다) `lidramp_compare.py:206,387` `KeyError: 'next'` 버그 및 `--out` 완결성**: **정확히 확인된다 (`[직접 재현]`, `V3`)**. AST 감사 결과 `decide()` L206 의 `TECH_HOLD` 반환 사전 키는 `['candidates', 'reasons', 'status']` 뿐으로 `"next"` 가 없고, `main()` 은 L376 `Path(args.out).write_text(...)` 로 JSON 을 완전히 기록한 뒤 L387 에서 `decision['next']` 를 참조해 `KeyError: 'next'` 를 일으킨다. 따라서 `--out` JSON (`lidramp_stage1_20261209.json`) 의 완결성에는 영향이 없으며, 실무 창이 이를 수정하지 않고 원장 후보(`SELF-231+`)로 넘긴 처리도 적절하다.

### Q3. `R2S` 해석 · H-on 분석 · 1저자 선택지 `(A)/(B)/(C)` 공정성
- **(가) `R2S` 의 `M4` 통과 vs `M6` 잠김**: **README §11-5 규칙 문언과 정확히 일치한다 (`[직접 재현 · 원자료 대조]`, `V2`, `V4`)**. `R2S` 는 `≥4 MPa` 분포가 `[10, 12, 2, 0]` 으로 Q1 · Q2 경계에 반씩 나뉘어 단일 사분면 Bonferroni 꼬리 `4 × binom_tail(12, 24, 0.25) = 0.028799 >= 0.01` (`M4` 통과), `≥8 MPa` `[1, 1, 0, 0]` (`p×4 = 1.00`, `M4` 통과) 이지만, 상반 칸(`Q1 + Q2`)에 `22/24` 가 몰려 `M6` (`R = 0.224857`, `mean_phase = 0.2693`, `perm_p = 0.0002 < 0.01`) 에 걸려 `lock_any = True` (`removed = False`) 가 된다. 이는 `M6` 가 바로 그 반-셀 경계 걸침 사각지대를 잡도록 설계된 취지와 정확히 합치한다.
- **(나) H-on 해석의 공정성**: `R15L` (Q2) · `R2L` (Q1) 은 `d_onset` 이동을 정확히 따랐고, `R1S` (`Q3→Q4`, `+0.155 dx`) · `R2S` (`Q1→Q2`, `+0.115 dx`) 가 `t²` 초반 지연으로 뒤로 밀린다는 물리 해석은 이중 클램핑 이론(§3-2 표)으로 정량 지지된다 (`[직접 재현]`). 다만 `README §11-5` L216 의 구체적 하위 예측(*"smoothstep 은 조금 늦지만 같은 ¼"*) 은 2/4 기각(`onset_prediction_held = False`) 되었으므로, 요약 문장(L19 · L107)에서도 핵심 기전 확인과 하위 예측 기각을 분리 명시하는 편이 더 공정하다 (`W1F-LRP-P3-02`).
- **(다) 단계 2 미실행 및 선택지 `(A)/(B)/(C)` 공정성**: `TECH_HOLD` 와 조건부 `A_PRIME_NO_REMOVAL` (`0/4`) 어느 쪽에서도 후보가 0건이므로 단계 2 를 실행하지 않은 결정은 `README §11-8` 에 정확히 부합한다 (`[원자료 대조]`). 선택지 `(A)/(B)/(C)` 틀 자체는 공정하나, `(C)` (`R2S @ Mach 0.0025`) 설명에서 `Mach 0.015 → 0.0025` 감속 시 `R2S` 의 이중 클램핑 90% 위상 폭이 **`1.837×` 좁아지는 `Mach^{1/3}` 재집중** 위험이 빠져 있어 `W1F-LRP-P2-03` 으로 기록했다 (`[직접 재현 · 추론]`).

### Q4. Wave 1F 사전등록 초안 — 핵심 계약 및 Q4 vs Q5 정합성
- **(가) `README §10` Q2–Q12 및 `plan_after_hold_v2` §4 Q7(가) 반영**: Q2–Q12 열한 항목과 Q7(가) (16 오프셋 기하평균 · 비관통 HOLD · `0.125 dx` 이동 · `C1R`) 가 모두 §1–§4 에 반영되어 있다 (`[원자료 대조]`). 단, Q2 의 `4 × binom_tail < 0.01, n ≥ 4` 는 `n = 4` 에서 수학적으로 도달 불가(`0.015625 > 0.01`)하여 실효 `n ≥ 5` 정정이 필요하다 (`W1F-LRP-P2-03`).
- **(나) Q4 (`0.5`) vs Q5 (`0.125`) 수학적 근거**: **정확히 옳다 (`[직접 재현]`, `V5`)**. 16 오프셋 격자 \(O = \{0, 0.25, 0.5, 0.75\}^2\) 에 대해 \((O + (0.5, 0.5)) \bmod 1 = O\) (완전 자기 사상 · 복셀 위상 불변성 시험 불가)인 반면, \((O + (0.125, 0.125)) \bmod 1 \cap O = \varnothing\) (16개 모두 반-격자점 어긋남) 이므로 **`0.125 0.125 0.0` (`W1F-Q2` `(가)`)** 이 수학적으로 정합하다. 또한 `lab20261014` 3시드(`101/202/303`) `n_se == 2555` 와 `6c/8c/10c/12c` 의 `float(k_floor) * dx == float(z_floor_box)` 정확 일치도 직접 확인되었다 (`[직접 재현]`, `V5`).
- **(다) `W1F-Q1 = (A)` 유지 규약 변경 및 잠금**: `preregistration.md` L46–49 · L106 · L214 에 `W1F-Q1` 확정 전 생산자 SHA-256 · 발사 미잠금, 유지 규약 변경(고정 높이 → 압력 유지)으로 인한 `τ²` 상태 변화, `EVAL_W1F_QS` 유지 시간 검사(`<= 0.5%`)의 구현 전 갱신 요건이 명시되어 있다 (`[원자료 대조]`). 구현 시 `t_hold_phys` 동치 및 목표 압력 유지 수렴 조건을 **결과 전 등록 갱신 커밋**으로 잠근 뒤 코드를 작성하도록 한 줄 더 또렷이 묶으면 완전하다.
- **(라) `Q7` 팔별 기술 관문 및 16 오프셋 비관통 HOLD 구멍 점검**: 16 오프셋 비관통 (`se_percolating == False` 또는 `σ_rel == 0` → `None` · `SCIENTIFIC_HOLD`) 및 미수렴 (`fv_converged == False` → `TECH_ERROR`) fail-closed 규칙은 평균 제외 금지까지 포함해 구멍이 없다 (`[원자료 대조]`). 반면 Q7 과 §1-1 에서 **2건의 코드-문서 틈**이 확인됐다(`W1F-LRP-P2-02`): ① L40 의 `k_floor < 2` 패킹 · Taichi 전 `rc = 2` 거부가 고정 생산자 `452af29b...` 에서 실제로는 패킹 뒤 L3967 `rc = 1` 임; ② L136 의 `영수증 5 vs .npz 4` 표기가 `(B)` `R2S` 선택 시 `7 vs 6` (`+ lid_ramp_cells, lid_ramp_shape`) 및 `legacy+linear` `floor_plane_k = -1` sentinel 을 빠뜨렸다 (`[직접 재현]`, `V5`).

### Q5. `W1ES0-P201` (6종 무결성 거부) 및 `W1ES0-P301` (`newline="\n"`) 1:1 대조
- `docs/reviews/agy_review_w1e_s0_20261209.md` §2 의 `W1E-S0-P2-01` 반례 6건 및 `W1E-S0-P3-01` 과 `preregistration.md` §4-2 (L145–153) 를 1:1 대조한 결과 **7/7 항목 모두 누락이나 약화 없이 수록**되어 있으며(`V7`), 변조 반례 6/6 (`rc = 2, status = "REFUSED"`) + CRLF=0 단위 시험을 도구 구현 전 먼저 작성하도록 강제했다 (`[원자료 대조 · 직접 재현]`). 구현 시 공허 통과를 막기 위해 #5 에 비공집합 기대 `inputs[]` 목록/개수 일치 및 `registry_sha256` 대조를 덧붙이도록 `W1F-LRP-P3-02` 에 권고했다.

### Q6. 보류 ② 피복 · 계면 지표 (`preregistration.md` §5) 점검
- **(가) 설계 메모 §4-1 · Q1–Q8 및 `CLAUDE.md` ★ 12-09 보류 ② 정합성**: 계층 1 (`a_real_over_a_am`, `a_real_voxel_adj_over_a_am`, `am_se_face_dir_um2` 등 생산자 기본 출력) 과 계층 2 (`C_rigid(0)/C_seed(0)/C_end(0)`, `ΔC`, `bias_seed`, `near_b_<µm>`, `F_AM_SE`/`F_SE_SE` 기하 census 전용 · 막 솔브 없음, 결손 상 `None`, 2D SEM 단면 한정어) 의 개념 체계는 `CLAUDE.md` L46 및 설계 메모 §4-1 · Q1–Q8 과 잘 맞는다 (`[원자료 대조]`).
- **(나) `diagnostic_only` 격리 및 `.npz` 코드 대조 (`save_benchmark_state_npz`)**: `contact_area_role: "diagnostic_only"`, `contact_area_gated: false` 격리는 명확하다 (`[원자료 대조]`). 그러나 **`scripts/suyoung_3d_am_benchmark.py:3485-3600` (`save_benchmark_state_npz`) 를 직접 대조한 결과**, `.npz` 는 초기 씨앗 상태를 저장하지 않으며(`has_init_key = False`), `prepare_shifted_3way_initial_state` 재생성에 필요한 6개 인자(`d_se_um`, `am_wt_frac`, `n_am_target`, `d_am_um`, `am_clear_um`, `se_clear_um`)도 `.npz` 에 없다. 또한 `.npz` 멤버명은 `se_grain_id (int64)` 가 아니라 `se_gids` / `vox_se_gid_load` (`int32`) 이고, 필수 시험 목록 L183 에 **`T13` (씨앗 재생성 가드)** 이 빠져 있으며, `full_mpm` 변형 AM 자유 표면 정의도 비어 있다 → **`W1F-LRP-P2-01`** (`[직접 재현]`, `V6`).

### Q7. 격리 · 0-결과 · 문턱 무변경 검증
- `git diff --stat afd05b6315a028ad68cbb7a9ecd34b26ff18227c..d0ef08c57dbf75086e387452904c9599a1052ba6` 실행 결과, 3개 패치 전체가 **신규 파일 9개 추가 (`1,860 insertions(+), 0 deletions(-)`)** 뿐이다 (`[직접 재현]`):
  - 범위 밖 패치 1 (코팅 3A-0, 2파일 · 미열람) + 본 요청 대상 패치 2–3 (7파일: 단계 1 파일 4개 · `preregistration.md` · `agy_w1f_lidramp_request_20261209.md` · 인계 쪽지 1개).
  - Wave 1C · 1D · 1E 자료/README/평가기, `CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`, `bcfix_route_ii_20261209/README.md`, `scripts/` 는 **단 한 줄도 변경되지 않았고**, Wave 1F GPU 결과 0건 · 문턱 무변경 상태임이 확인되었다 (`[직접 재현]`).

### Q8. 문서 문장 대조 및 공개 리포 위생
- 대상 6파일(`lidramp_stage1_report_20261209.md`, `lidramp_stage1_screen_20261209.txt`, `lidramp_stage1_20261209.json`, `lidramp_local_bitcheck_20261209.json`, `preregistration.md`, `20261209-0625_wave1f-lidramp-and-prereg.md`) 전수 점검 결과: 서버 주소 · 포트 · 계정 · 노드 이름 · 홈 경로 · Windows 경로 · 동료 이름 · 메일 · 모델 이름 · **백틱 감싼 64자리 SHA-256** · CRLF (`CR = 0`) · 실무 agy 커밋 SHA(쪽지 안 `<<sha:...>>` 자리표지자만 사용) 모두 **0건** 이다 (`[직접 재현]`, `V7`).

---

## 5. 닫힌 항목 / 닫지 않은 항목

| 구분 | 항목 | 상태 · 근거 |
|---|---|---|
| **닫힘 (이번 리뷰)** | 뚜껑 `(a′)` 단계 1 7팔 숫자 · 관문 G1–G3 · 조건부 §11-5 `A_PRIME_NO_REMOVAL` (`0/4`) 독립 교차검증 | 닫힘 — 오차 0 (`[직접 재현]`, `V1`–`V2`) |
| **닫힘 (이번 리뷰)** | G1/G2 `0.01 MPa` (1 ULP) 교차-CPU 원인 판정 · `TECH_HOLD` 보존 · `lidramp_compare.py:206,387` `KeyError: 'next'` 및 `--out` 완결성 | 닫힘 (`[직접 재현 · 원자료 대조]`, `V3`) |
| **닫힘 (이번 리뷰)** | Wave 1F 초안 핵심 격리(0-결과 · 문턱 무변경 · Wave 1E 무변경 · Q4 vs Q5 `0.125` · 16오프셋 비관통 HOLD · `W1ES0-P201`/`P301` 7/7 · 공개 리포 위생) | 닫힘 (`[직접 재현 · 원자료 대조]`, `V5`, `V7`) |
| **조건부 열림 (비준 · 구현 전 보완)** | `W1F-LRP-P2-01` (보류 ② 계층 2 `.npz` 씨앗 재생성 · `T13` · `se_gids`/`int32` · 변형 AM 정의) · `W1F-LRP-P2-02` (`k_floor < 2` 시점 · `7:6` 경사 키) · `W1F-LRP-P2-03` (`R2S` `Mach^{1/3}` 재집중 경고 · `Q2` 실효 `n ≥ 5`) | 열림 — Wave 1F 비준 · 구현 전 반영 필요 (`[직접 재현]`, `V4`–`V6`) |
| **범위 밖 (닫지 않음)** | 1저자 결정 (`W1F-Q1`–`W1F-Q5`), 뚜껑 `(b)` 구현 · Wave 1F 도구 구현 · GPU 발사, `W1EH-P102` · `SELF-231+` 원장 처분(일요일 Claude), 코팅 3A-0 처분안(미열람), 길 `(ii)` 생산자 고침 자체(`W1E-RII-1209`) | 범위 밖 (`[원자료 대조]`) |

---

## 6. 실행한 명령 및 증거 파일

### 실행한 명령 (모두 로컬 · 원격 서버 접속 0회 · GPU/MPM 시간 적분 0회)
```bash
# 1. 실무 ZIP 무결성 확인 및 로컬 반입
sha256sum -c SHA256SUMS.txt
git checkout -b agy/review-w1flrp-1209 afd05b6315a028ad68cbb7a9ecd34b26ff18227c
git am --3way patches/0001-*.patch patches/0002-*.patch patches/0003-*.patch
git diff --stat afd05b6315a028ad68cbb7a9ecd34b26ff18227c..d0ef08c57dbf75086e387452904c9599a1052ba6

# 2. 요청서 명시 selftest 및 독립 검증 스크립트 2회 실행 (RUN1 == RUN2 바이트 동일 확인)
python3 docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/lidramp_compare.py --selftest
python3 docs/reviews/agy_w1f_lidramp_evidence_20261209/verify_w1f_lidramp.py > /tmp/w1flrp_1.txt
python3 docs/reviews/agy_w1f_lidramp_evidence_20261209/verify_w1f_lidramp.py > /tmp/w1flrp_2.txt
cmp -s /tmp/w1flrp_1.txt /tmp/w1flrp_2.txt && cp /tmp/w1flrp_1.txt docs/reviews/agy_w1f_lidramp_evidence_20261209/verify_w1f_lidramp_output.txt
```

### 증거 파일 (`docs/reviews/agy_w1f_lidramp_evidence_20261209/`)
- `verify_w1f_lidramp.py` (`lidramp_compare.py` 미import · 결정적 독립 검증 `[V1]`–`[V7]` · sha256 2584be575592fb318342474810a43e69342b7a739341c25fb0261f4b8c52bacb)
- `verify_w1f_lidramp_output.txt` (`RUN1 == RUN2` 바이트 고정 원 출력 · sha256 01d2791f2bd3ddaa8b086223747536a1988dcf7f30ac9acb6bfae7a030af35c5)
