# Stage S0 건식 기술 관문(`S0-0`) · 벽 접촉 프로브 통과 및 관측기 열 순서 확정

- **발신**: agy 실무 (`agy/coating-s0-1126`)
- **시각**: 2026-11-26 21:44 KST (`12:44 UTC`)
- **기준선**: `7be5b642f9da` (`scripts/make_coating_s0_decks.py`, `scripts/observe_coating_s0.py`, `scripts/test_coating_s0.py`)
- **선행 비준**: 1저자 `D1–D7` (`20:37 KST`), `R1–R4` (`21:10 KST`), 구현·실행 GO (`21:16 KST`), 10코어 워크스테이션 실행 지정 (`21:19 KST`)
- **성격**: 논문 밖 개발 데이터(Stage S0 무점착 호스트 단독 MF) 기술 관문 보고

---

## 1. `S0-0` 건식 기술 관문(`1,000` step · `NP 4 / 10 / 20`) 실측 `[실측]`

- 실행 바이너리: `lmp_auto` (`LIGGGHTS-PUBLIC` 3.8, `ibb` 바이너리와 동일 소스 트리).
- `boundary f f p`, `processors * * 1`, `hard_particles yes`, 3개 STL(`Chamber` · `InnerPiece` · `Scraper`), `dump_modify format "%.17g"`, `compute pair/gran/local` (17열), `compute wall/gran/local` (13열) 모두 네이티브 실행 통과.

| 실행 | `rc` | 최종 step / 입자 | `lost atoms` | `Dangerous builds` | 버스트 프레임 / `pp` birth / `pp` `delta` 최대차 | 전체 wall time (`1,000` step) | `250`-step 루프 (`step/s`) |
|---|---:|---|---:|---:|---|---:|---:|
| **`NP 4`** | `0` | `1,000` / `6,000` | `0` | `0` | `51/51` · `716` · `5.00×10⁻¹³ m` | `1.212 s` | `0.1221 s` (`2,048/s`) |
| **`NP 10`** | `0` | `1,000` / `6,000` | `0` | `0` | `51/51` · `716` · `5.00×10⁻¹³ m` | `1.179 s` | `0.1226 s` (`2,039/s`) |
| **`NP 20`** | `0` | `1,000` / `6,000` | `0` | `0` | `51/51` · `716` · `5.00×10⁻¹³ m` | `26.964 s` | `5.769 s` (`43/s`) |

- `NP 4 / 10 / 20` 3실행의 버스트 통계(`births_pp_total=716`, `duration_frames_median=8.0`, `pp_delta_max_diff=5.00×10⁻¹³ m`)가 비트 단위로 동일함.
- `NP 20`은 10 물리 코어에 대한 하이퍼스레딩 과구독으로 `23–47×` 속도 저하가 실측되어 `D7` 후보에서 제외.

---

## 2. `30,000`-step 벽 접촉 · 열 순서 · 부호 프로브 실측 `[실측]`

`1,000` step (`0.47 ms`) 동안은 초기 벽 간극(`≥ 0.202 mm`) 대비 입자 이동 거리(`0.023 mm`)가 작아 벽 접촉이 `0`건이었으므로, 본 실행 직전 `S0-0` 덱의 선행 구간만 `29,500` step으로 늘린 `30,000`-step (`14 ms`) 프로브를 `NP 4`와 `NP 10`으로 1회 수행했다.

1. **속도 (벽 접촉 포함 `30,000` step, `rc = 0`, `Dangerous builds = 0`)**:
   - `NP 4`: `17.821 s` (`1,683.4 step/s`)
   - `NP 10`: `16.582 s` (`1,809.2 step/s`, `NP 4` 대비 `+7.5 %`에 불과)
   - **`D7` 실행 배치 확정**: 10 물리 코어 워크스테이션에서 **전 5팔(`S0-1..S0-5`) 균일 `NP = 4`** 로 고정하고, 2팔 병렬(`2 × 4 = 8 ≤ 10` 물리 코어, 3파: `S0-1+S0-2` → `S0-3+S0-4` → `S0-5`)로 실행하여 HT 경합 없이 벽시계 시간을 단축한다.
2. **거시 힘·토크 부호 확인 (`forces.txt`, `step 29,300..30,000`)**:
   - 챔버 시계 회전(`axis 0 0 -1`) 조건에서 `f_Chamber[6]` (`tau_z`) 이 전 구간 양수(`+7.67×10⁻⁶ .. +7.04×10⁻⁵ N·m`)로 실측됨 → `fix mesh/surface/stress` 가 **입자가 벽에 가하는 힘·토크**를 출력함이 확인되어, `F_n_net = +f_InnerPiece[2]`, `F_t_net = -f_InnerPiece[1]` 규약과 일치.
   - `Scraper` 접촉 힘(`step 29,300`) 및 `Chamber` 벽 접촉(`step 29,500..29,525`) 정상 기록 확인.
3. **`compute wall/gran/local` 13열 실제 C++ 출력 순서 확정 (핵심 버그 사전 차단)**:
   - 실측 행 검증 결과, CLI 키워드 순서와 무관하게 C++ 고정 순서 **`pos(0..2: x_c,y_c,z_c; 3..5: x_p,y_p,z_p)` → `id(6: mesh_id [0-based], 7: tri_id, 8: atom_id)` → `force_normal(9..11)` → `delta(12)`** 로 출력됨을 확인.
   - 예 (`step 29,500`, 입자 `1596`): `r(x_c, y_c) = 12.499 mm` (`Chamber` 벽면), `r(x_p, y_p) = 12.299 mm` (`R_c - r_p`), `mesh_id = 0`, `tri_id = 31`, `atom_id = 1596`, `delta = 2.59258×10⁻⁷ m`.

---

## 3. 코드 반영 및 검증 (`scripts/make_coating_s0_decks.py` · `scripts/observe_coating_s0.py` · `scripts/test_coating_s0.py`)

1. **`scripts/make_coating_s0_decks.py`**: LIGGGHTS `compute` ID 명명 제약(`c_` 접두사 충돌) 수정 (`compute c_pp`/`c_pw` → `compute pp`/`pw`, 덤프 참조 `c_pp[i]`/`c_pw[i]`).
2. **`scripts/observe_coating_s0.py`**:
   - `D0-T2` `ave/time 1 100 100` 기대 행 수를 실제 출력 규격(`step 100..1,000`, `10`행)으로 정정.
   - `analyze_burst_window` 13열 `wall/gran/local` 파서를 실측 C++ 순서(`xc,yc,zc` = `0..2`, `mesh_id` = `6`, `atom_id` = `8`, `delta` = `12`)로 수정하고, 기하 벽 판별에 벽 접촉점 `(x_c, y_c)` 적용 및 `pw_delta_max_diff_m` · `mesh_id_wall_counts` 자가검증 필드 추가.
   - `evaluate_prod_arm`에 5창 통합 보조 분포(`vn_birth_pp/pw`, `delta_d_active_pp/pw`, `delta_d_birth_all`, `delta_r_*`) 집계 추가(`S0X-03` 병기 완결).
3. **`scripts/test_coating_s0.py`**: 13열 실측 포맷 `wall/gran/local` 및 6열 최소 폴백 회귀 테스트 추가 — 5/5 테스트 통과.
4. **다음 단계**: `S0-1..S0-5` 5팔 본 실행(`NP = 4`, 2팔 병렬 3파) 착수 및 완료 후 `observe_coating_s0.py --mode prod` 자동 판정.
