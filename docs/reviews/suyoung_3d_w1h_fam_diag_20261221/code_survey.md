# 코드 조사 — Wave 1H s202 f_AM 14c 도약 진단 (등록 초안 v0 의 근거 · 12-21)

> **표지**: 개발 자료 · 문서만 · 코드 읽기만 (실행 · 계산 · 서버 접속 0).  등록 초안 = `docs/reviews/suyoung_3d_w1h_fam_diag_20261221/preregistration_draft.md`.
> **판**: 이 작업 가지의 기준 커밋 `3e3314fa0` 의 파일 · 줄 번호도 그 판 기준.  생산자 · 동결 도구 바꾼 바이트 0.
> **읽지 않은 것**: Wave 1H · Wave 1G 팔 영수증 · 추적 (trace) · 후처리 · 평가 출력 · 상태 파일 (값이 든 파일 전부).  아래의 칸 이름은 **생산자 · 평가 도구 코드에서만** 읽었다.
> **표기**: [코드] = 줄을 댈 수 있는 사실 · [산술] = 코드 규칙 + 등록 숫자로 한 손셈 · [추정] = 코드에 근거가 없는 판단 · [미확인] = 열지 못했거나 확인 안 한 것.

---

## 0. 대상 파일 · 지문 (이 조사에서 `sha256sum` 으로 셈)

| 파일 | sha256 | 역할 |
|---|---|---|
| `scripts/suyoung_3d_am_benchmark.py` | `76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de` | 잠긴 생산자 (W1H 평가 기록의 채택 도구 `76d0cf3a…` 와 같다 · `docs/data/suyoung_3d_wave1h_12c14c_20261217/README.md`) |
| `scripts/suyoung_3d_stage4_dev.py` | `3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22` | 잠긴 생산자 보조 (구 색칠 · 점 씨앗) |
| `scripts/additives.py` | `e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a` | 잠긴 생산자 셋째 파일 |
| `scripts/suyoung_3d_wave1g.py` | `2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a` | 동결 Wave 1G 도구 (시드 팩 핀 · 검사 함수) |
| `scripts/suyoung_3d_wave1h.py` | `62ed52e15562b1df7e56f00b5d0989cd799e8d1bcc6f183132c85d17ddb52a86` | Wave 1H 도구 v0.8 (이 작업 트리) — 평가는 v0.7 `fcfa559f…` 로 돌았다 (W1H README) |
| `scripts/suyoung_3d_unload_section.py` | `f6aee854af120f2682b078864d513067d867d6b121984c2186d53d21408bd348` | 같은 꼴 상태 파일을 CPU 로 읽는 12-21 선례 (관문 T7 · T2 · T1) |

---

## 1. 상판 AM 분담 `pt_am` — 어떻게 세나 (질문의 핵심)

### 1-1. 귀속 단위 = 격자 노드의 **필드** (입자가 아니다)

- [코드] 모델 `full_mpm` 에서 필드 수 = `k_am + k_se` (`k_am = max(4, …)` · `n_fields = k_am + k_se` L3481–3482).  AM 점의 필드 번호 = 그 AM 알갱이의 **그래프 색** (`am_fid_list.append(np.full(len(pts_a), int(am_col_raw[a]), …))` L3500) · SE 점 = SE 구의 색 + `k_am` (`fids_all = np.concatenate([…am_fid_list…, (se_fids_local + k_am)…])` L3507).  ⇒ 필드 `0 … k_am−1` = AM 만, `k_am …` = SE 만 (한 필드에 두 상이 섞이지 않는다).
- [코드] P2G 는 점의 질량 · 운동량 (응력 항 포함) 을 **그 점의 필드** 노드에만 뿌린다: `fp_id = fid[p]` (L4374) · `ti.atomic_add(grid_v[fp_id, ii, jj, kk], weight * (mp_p * v[p] + affine @ dpos))` · `ti.atomic_add(grid_m[fp_id, ii, jj, kk], weight * mp_p)` (L4383–4384) · `affine = stress + mp_p * C[p]` (L4373).
- [코드] 상판 충격량을 상으로 가르는 함수 (L4291–4299, 원문):

```python
    @ti.func
    def add_top_impulse(f, imp_t):
        if ti.static(is_full_mpm):
            if f < k_am:
                ti.atomic_add(top_imp_am[None], imp_t)
            else:
                ti.atomic_add(top_imp_se[None], imp_t)
```

### 1-2. 상판 BC (`--lid-bc linear` · W1H 공통 인자)

- [코드] 하위 걸음 (substep) 커널 안에서 **두 번** 건다 — 3 단계 (접촉 전 · L4414–4458) 와 7 단계 (다중 필드 접촉 뒤 최종 · L4658–4702).  둘 사이 4 단계 = 다중 필드 노드 접촉 `resolve_multifield_node(i, j, k)` (L4460–4462 · 함수 L4247–4289 · 필드 둘 이상이 있는 노드에서 운동량을 주고받는다).
- [코드] 두 단계 모두 같은 식 (3 단계 L4442–4446 · 7 단계 L4686–4690, 원문):

```python
                elif ti.static(lid_linear):
                    c_lid = ti.min(ti.max(ti.cast(k, ti.f32) + 0.5 - z_lid * inv_dx, 0.0), 1.0)
                    if c_lid > 0.0 and gv[2] > v_plate_z:
                        add_top_impulse(f, m * c_lid * (gv[2] - v_plate_z))
                        gv[2] = v_plate_z + (1.0 - c_lid) * (gv[2] - v_plate_z)
```

  - 노드마다 · 필드마다 따로 건다 (`for f, i, j, k in grid_m:` · `if m > m_cut_grid:` L4415–4417 · L4659–4661).  `m_cut_grid = float(pvol_se) * 1e-6` (L4224).
  - 무게 `c_lid` = 노드 층 `k` 의 높이 `k·dx` 가 상판 `z_lid` 보다 0.5 dx 아래부터 0.5 dx 위까지 0 → 1 로 선형 [코드 식에서].  `c_lid > 0` 인 노드 = `k·dx > z_lid − 0.5 dx`.
  - 상판보다 **위로 (상대) 움직이는** 노드 속도만 걸린다 (`gv[2] > v_plate_z`) — 내리누르는 상판을 밀어 올리는 운동량 (응력 항 포함) 이 충격량이 된다.
- [코드] 같은 자리에 (a′) 경사 선택지가 있다 — `t_lid = clamp((k + W/2 − z_lid/dx) / W, 0, 1)` (L4433–4440 · `lid_ramp_half = 0.5 * float(lid_ramp_cells)` · `lid_ramp_inv = 1.0 / float(lid_ramp_cells)` L4082–4083) · `W = 1` 이면 선형 (a) 와 같다 (주석 L4434).  W1H 런은 이 선택지를 쓰지 않았다 [코드] — W1H 팔 인자 생성 `build_arm_cli_args_w1h` (`scripts/suyoung_3d_wave1h.py` L1256 · `sv = w1g.WAVE1G_PINNED_SERVO` L1269 · `--lid-bc` L1299 · 경사 인자 없음) · 동결 W1G 고정 서보 = `lid_bc: "linear"` · `lid_ramp_cells: None` (`scripts/suyoung_3d_wave1g.py` L68–72).  경사 칸은 경사를 줄 때만 생긴다 — 영수증 (`make_bc_fix_meta` L254–291 의 L283–285 → `receipt.update(bc_fix_meta)` L5333–5334) · 상태 (L3696–3699).  실제 런 파일의 칸 부재는 실행 관문에서 다시 확인한다 (값 파일 안 봄 · [미확인]).
- [코드 · 산술] **점이 상판 귀속에 닿는 깊이**: 이차 B-스플라인 `base = floor(Xp − 0.5)` · `w = [0.5(1.5−fx)², 0.75−(fx−1)², 0.5(fx−0.5)²]` (L4328–4330) ⇒ 점은 자기 높이 위 **1.5 dx 미만** 까지의 노드에만 질량을 준다.  `c_lid > 0` 노드 = `z > z_lid − 0.5 dx` ⇒ 상판 귀속에 기여할 수 있는 점 = **`z_p > z_lid − 2 dx`** (상판 아래 2 dx 띠).  이 띠 두께 = 10c 0.200 · 12c 0.1667 · 14c 0.1429 µm [산술 · dx = 20 µm / nx].

### 1-3. 걸음 → 프레임 → 영수증 값

- [코드] 하위 걸음마다 (L4740–4747, 원문 일부):

```python
        # 9. Tally pressures
        pt_se = top_imp_se[None] / (dt * box_area)
        pt_am = top_imp_am[None] / (dt * box_area)
        ...
        frame_ptop_se_sum[None] += pt_se
        frame_ptop_am_sum[None] += pt_am
```

  `top_imp_*` 는 하위 걸음 커널 첫머리에서 0 으로 돌린다 (L4318–4319) ⇒ 한 걸음의 두 BC 단계 합.
- [코드] 유지 (hold) 프레임마다 (L4944 · L4964–4968, 원문):

```python
            n_sub_h = min(sub_n, hold_steps_eff - steps_hold_done)
            ...
            pt_se = float(frame_ptop_se_sum[None]) / float(n_sub_h)
            pt_am = float(frame_ptop_am_sum[None]) / float(n_sub_h)
            p_top_hold = pt_se + pt_am
            p_bot_hold = (float(frame_pbot_se_sum[None]) + float(frame_pbot_am_sum[None])) / float(n_sub_h)
            f_am_top_hold = pt_am / max(p_top_hold, 1e-12)
```

  `f_am_top_hold` 는 프레임마다 **덮어쓴다** ⇒ 영수증 `f_am_top_hold_end=round(f_am_top_hold, 4)` (L5274) = **유지 마지막 프레임 하나의 값** (그 프레임의 하위 걸음 평균).
- [코드] 평가기는 영수증의 이 스칼라를 쓴다 — `WAVE1H_REQUIRED_GATE_FIELDS` 에 `f_am_top_hold_end` (`scripts/suyoung_3d_wave1h.py` L337–343) · 저장 자릿수 4 (L369) · 짝 차 `d_f_am_top_hold_end` (L2848).
- ⇒ **정리**: `pt_am` = "상판 아래 0.5 dx 위쪽 노드 층의, AM 필드 노드 운동량 가운데 상판을 위로 미는 몫 (무게 `c_lid`)" 의 하위 걸음 평균.  점 단위 귀속이 아니고, 응력 크기 · 속도 부호 · 다중 필드 접촉의 결과가 함께 들어 있다 [코드].

---

## 2. 유지 시계 · 추적 칸 · 영수증 칸

### 2-1. 시계 (CLI 가 넘기지 않는 기본값)

- [코드] `run_am_3way_benchmark(…, substeps_per_frame=20, …, trace_every_frames=15, …)` (L3978 · L3985).  CLI `RUN_3WAY` 호출 (L5484–5498) 은 둘을 넘기지 않는다 ⇒ 모든 W1H · W1G 런 = 프레임당 20 걸음 · 추적 15 프레임마다.
- [코드] `hold_steps_eff = max(1, int(round(hold_time_phys_target / dt)))` (L3924).  등록 값: 10c `825` · 12c `990` · 14c `1155` (같은 실효 유지 시간 `0.10945819` (= `hold·dt` · 목표 `0.10948748`) · W1G 등록 L88 · W1H 등록 L90). (12-21 v1 고침 · PAFD-15)
- [산술] 유지 프레임 수 = ⌈hold/20⌉ · 마지막 (부분) 프레임 하위 걸음 수 = hold − 20·(프레임−1):

| 격자 | `hold_steps_eff` | 프레임 수 | 마지막 프레임 걸음 | 추적 `hold_servo` 행 (유지 프레임 번호) | `p_top_hold_last25` 프레임 수 ⌈0.25·n⌉ |
|---|---|---|---|---|---|
| 10c | 825 | 42 | **5** | 1 · 15 · 30 · 42 → **4 행** | 11 |
| 12c | 990 | 50 | **10** | 1 · 15 · 30 · 45 · 50 → **5 행** | 13 |
| 14c | 1155 | 58 | **15** | 1 · 15 · 30 · 45 · 58 → **5 행** | 15 |

  - 행 조건 = `hold_fr_idx == 1 or hold_fr_idx % int(trace_every_frames) == 0 or steps_hold_done >= hold_steps_eff` (L4974) · 두 단계 서보일 때만 (`if two_stage_on:` L4969).
  - 영수증 `hold_servo_frames` = `len(hold_servo_ptop_hist)` (유지 프레임마다 하나 덧붙임 L4972 · L5336 · L5347) ⇒ 중단 없으면 42 · 50 · 58.
  - 행의 유지 안 시간 비율 (걸음/hold) [산술]: 10c 0.024 · 0.364 · 0.727 · 1.0 / 12c 0.020 · 0.303 · 0.606 · 0.909 · 1.0 / 14c 0.017 · 0.260 · 0.519 · 0.779 · 1.0 ⇒ **격자마다 같은 번호의 행이 다른 물리 시각**이다.
- [코드] 유지 중 상판은 움직인다 — 프레임 시작에 `v_servo = compute_two_stage_servo_velocity(p_top_prev, target_gpa, v_slow, lid_servo_kp)` (L4951 · 식 L238–251 = `−kp·(목표−p)/목표·v_slow` 를 `±v_slow` 로 자름) · 걸음마다 `z_lid` 갱신 · `substep_kernel(z_lid, v_eff, 2)` (L4953–4959) · 유지 끝 `z_after_load = z_lid` (L4985).

### 2-2. 추적 행 칸 (원문 · 값은 안 봄)

| 행 `phase` | 칸 (자릿수) | 줄 |
|---|---|---|
| `load` (적재 · `fr == 1` 또는 15 의 배수) | `step` · `z_lid_um` (4) · `porosity` (5) · `p_top_gpa` (5) · `p_bot_gpa` (5) · `f_am_top` (4) · `f_am_bot` (4) · `max_vam_over_vw` · `rms_vam_over_vw` · `rms_wamr_over_vw` (4) · `ke_am` · `ke_se` (8) · `lid_stage` (두 단계 서보일 때) | L4882 · L4892–4901 |
| `load_target` (목표 도달 · 한 행) | `step` · `z_lid_um` · `porosity` · `p_top_gpa` · `p_bot_gpa` · `f_am_top` · `f_am_bot` · `ke_am` · `ke_se` | L4920–4925 |
| `hold_servo` (유지) | `step` (= `steps_load_done + steps_hold_done`) · `z_lid_um` (4) · `p_top_gpa` (5) · `p_bot_gpa` (5) · `f_am_top` (4) · `v_servo_over_vslow` (4) | L4974–4980 |

- [코드] `z_lid_um = round((z_lid − z_floor_box) · lx_um, 4)` = 바닥 위 상판 높이 [µm] (L4977).  동결 Wave 1G 검사는 마지막 `hold_servo` 행의 `z_lid_um` 이 `(z_after_load_box − z_floor_box)·lx` 와 2e-4 µm 안에서 같은지 본다 (`scripts/suyoung_3d_wave1g.py` L1484–1502 · `hold_end_trace_mismatch`).
- [코드] 마지막 `hold_servo` 행의 `f_am_top` = 같은 `f_am_top_hold` 를 4 자리로 반올림한 값 ⇒ 영수증 `f_am_top_hold_end` 와 같아야 한다 (같은 변수 · L4979 · L5274).

### 2-3. 진단에 쓸 영수증 칸 (`receipt = dict(` L5198 부터)

| 칸 | 뜻 | 줄 |
|---|---|---|
| `name` · `seed` · `pack_sha256` · `cells_per_d_se` · `grid` · `dx_um` (5) | 팔 신원 · 격자 | L5203 · L5206 · L5213–5216 |
| `z_floor_box` (6) · `z_after_load_box` (6) · `z_lid_load_target_um` (6) | 바닥 · 유지 끝 상판 (상자 단위) · 바닥 위 상판 높이 | L5218 · L5220 · L5221 |
| `n_fields` · `k_am` · `k_se` · `n_points_se` · `n_points_am` | 필드 · 점 수 | L5224–5229 |
| `dt` · `steps_load` · `steps_hold` · `t_hold_phys` | 시계 | L5245 · L5249–5250 · L5254 |
| `p_top_at_target_gpa` (5) · `f_am_top_at_target` (4) | 목표 도달 프레임 값 | L5267 · L5270 |
| `p_top_hold_end_gpa` (5) · **`f_am_top_hold_end` (4)** | 유지 마지막 프레임 값 (등록 추정량) | L5272 · L5274 |
| `ke_decomp_load` | 유지 끝 AM 운동에너지 분해 (병진 · 회전 · 내부) | L5299 (dict 키 L4786–4788) |
| `save_state_path` · **`state_npz_sha256`** | 상태 파일 경로 · 지문 (`_sha256_file_hex(saved_npz_p)` L5170) | L5301–5302 (12-21 v1 고침 · PAFD-12) |
| `am_centers_load_um` (5) | 유지 끝 AM 중심 [µm] | L5315 |
| `trace` | 위 2-2 행 목록 | L5325 |
| `bc_fix_generation` · `floor_bc` · `lid_bc` · (경사 때만 `lid_ramp_cells` · `lid_ramp_shape`) · (두 단계 서보 때 `lid_control` · `lid_slow_trigger_frac` · `lid_slow_factor` · `lid_servo_kp`) | BC 세대 (`make_bc_fix_meta` L254–291) | L5333–5334 (`receipt.update(bc_fix_meta)`) |
| `z_at_target_box` · `z_hold_servo_delta_dx` · `hold_servo_frames` · `hold_servo_max_abs_v_over_vslow` · `p_top_hold_last25_gpa` · `p_bot_hold_last25_gpa` · `hold_pressure_rel_err_end` · `lid_v_slow` | 두 단계 서보 칸 | L5335–5351 |

- [코드] `p_top_hold_last25_gpa` = 마지막 ⌈0.25·n⌉ 프레임 `p_top` 평균 (L5336–5338).  **같은 꼴의 f_AM 칸은 없다** — 유지 중 f_AM 은 추적 `hold_servo` 행 (4–5 개) 과 끝 값뿐이다.
- [코드] `frame_ptop_max_sub` (프레임 안 하위 걸음 최댓값 · L4750–4751) 는 유지 단계 영수증에 쓰이지 않는다 (탈압 끝에서만 읽음 L5053).
- [코드] W1H 평가기는 짝 영수증 (12c · 14c) 에 `WAVE1H_PAIR_COMMON_KEYS` (`scripts/suyoung_3d_wave1h.py` L324–333 · `n_am` · `pack_sha256` · `rho_am_rel` · `lid_bc` 등) 가 **있고 같기** 를 요구한다 (주석 L320–323).  W1H 판정이 `TECH_ERROR` 없이 나왔으므로 (W1H README §2) 네 팔 영수증에 그 칸들은 있었다 [코드 + README 판정 · 값은 안 봄].

---

## 3. 상태 파일 (`.npz`) 칸 — `save_benchmark_state_npz` (L3586–3709)

- [코드] 호출 = 유지 **끝** 에서 뽑은 점 (`am_c_load_box, am_v_load, am_w_load, se_pts_load, am_pts_load, ke_dec_load = extract_am_kinematics()` L4988) 과 `z_after_load` 로 (L5131–5170) · 저장 `np.savez_compressed(sp, **payload)` (L3708).  `am_v_load` · `am_w_load` 는 저장하지 않는다.

| 칸 | 형 · 모양 | 뜻 | 줄 |
|---|---|---|---|
| `se_pts_load` · `se_pts_ul` | f32 · (N_se, 3) | SE 점 위치 (상자 단위) — 유지 끝 · 탈압 끝 | L3635–3636 |
| `se_gids` | int32 · (N_se,) | SE 알갱이 번호 (구 번호 0…n_se−1) | L3637 |
| `se_fids` | int32 · (N_se,) | SE 색 (`k_am` 더하기 **전** 값 · 호출 L5136 `se_fids=se_fids_local`) | L3638 |
| `am_centers_load_box` · `am_centers_ul_box` | f32 · (n_am, 3) | AM 중심 (알갱이 점의 질량 중심 · L4777–4782) | L3639–3640 |
| `am_radii_box` | f32 · (n_am,) | AM 반지름 (상자 단위) | L3641 |
| `z_floor_box` · **`z_after_load`** | f64 · (1,) | 바닥 · **유지 끝 상판 높이** | L3642–3643 |
| `z_bed_ul_um` · `z_bed_load_um` | f64 · (1,) | 층 높이 | L3644 · L3660 |
| `dx` · `lx_um` · `ly_um` · `lz_um` · `nx` · `ny` | f64 / int32 · (1,) | 격자 · 상자 | L3645–3650 |
| `pvol_se_box` · `pvol_am_box` | f64 · (1,) | 점 부피 (질량 규칙 L4340 의 재료) | L3651–3652 |
| `grid_origin_shift_dx` · `seed` · `pack_sha256` · `am_model` · `arm_name` | 여러 | 신원 | L3653–3657 |
| `mu_am_se` · `platen_mach` · `cells_per_d_se` | (1,) | 인자 | L3661–3666 |
| `am_pts_load` · `am_pts_ul` | f32 · (N_am, 3) | AM 점 위치 | L3667–3670 |
| `am_gids` | int32 · (N_am,) | AM 알갱이 번호 (팩 번호 a) | L3671–3672 |
| `sid_vox_load` · `sid_vox_ul` | uint8 · (nx, ny, nz_bed) | 상 지도 (복셀 = dx) | L3673–3676 |
| `vox_se_gid_load` · `vox_se_gid_ul` | int32 | 복셀 SE 알갱이 번호 (빈칸 표지 허용) | L3677–3682 |
| `dens_gen` · `dens_g_cm3_json` · `dens_carried_from_gen1_json` · **`rho_am_rel`** · `se_vol_frac_target` · `se_vol_frac_realized` | 여러 | 밀도 세대 (`dens_meta` 가 있을 때) | L3683–3689 |
| `bc_fix_generation` · `floor_bc` · `lid_bc` · `floor_plane_k` · (경사 때만 `lid_ramp_cells` · `lid_ramp_shape`) · (두 단계 서보 때 `floor_plane_box` · `lid_control` · `lid_slow_trigger_frac` · `lid_slow_factor` · `lid_servo_kp`) | 여러 | BC 세대 | L3690–3707 |

- [코드] **저장하지 않는 것**: 점 속도 `v` · 아핀 `C` · 변형 기울기 `F` (필드 정의 L4162–4167 · 저장 칸에 없음) · 격자 `grid_v` · `grid_m` · `grid_grad` · AM 점의 필드 번호 (`fids_all` · 다시 만들 수는 있다 → §6) · 마지막 프레임의 상판 속도 `v_eff` · 하위 걸음 · 프레임별 충격량 · 프레임별 `p_top` · `f_am`.
- [코드] 같은 칸 목록을 읽는 선례 = `scripts/suyoung_3d_unload_section.py` `_STATE_KEYS` (L288–292) · `np.load(path, allow_pickle=False)` (L276).

---

## 4. 상태만으로 다시 셀 수 있는 것 / 없는 것 → D4 판정

### 4-1. `pt_am` 정확 재계산 = **불가**

| 필요한 것 | 상태에 있나 | 근거 |
|---|---|---|
| 점 속도 `v` · 아핀 `C` (P2G 운동량) | 없음 | L4383 이 `mp_p * v[p] + affine @ dpos` 를 뿌린다 · 저장 칸 없음 (§3) |
| 변형 기울기 `F` (응력 `τ` · `affine` 의 응력 항) | 없음 | L4342–4373 · `compute_deformed_solid_vol_box` 도 `F` 를 쓴다 (L4797–4805) |
| 마지막 프레임의 상판 속도 `v_plate_z` | 없음 (추적 `v_servo_over_vslow` 4 자리 · 프레임 시작 값만) | L4951–4959 · L4979 |
| 마지막 프레임 (10c 5 · 12c 10 · 14c 15 걸음) 각 걸음의 상태 | 없음 (끝 상태 하나) | L4944 · L4988 |
| 다중 필드 접촉 (두 BC 단계 사이) 결과 | 다시 하려면 위 전부 필요 | L4460–4462 |

- 더해서: GPU float32 `atomic_add` 합산 순서 → 같은 입력이라도 비트 재현은 기대하지 않는다 [추정].
- **필요했을 것** (다음 등록 후보 · 이번 범위 밖): ① 유지 끝 점별 `v` (3) · `C` (9) · `F` (9) f32 + 마지막 프레임 `v_eff` · 걸음 수 → NumPy 로 한 하위 걸음을 다시 짜면 **끝 걸음 하나** 의 귀속은 나온다 (프레임 평균은 여전히 아님).  크기 = 점당 84 B → 12c 3.64 GB · 14c 5.80 GB [산술].  ② 더 곧은 길 = 생산자가 유지 중 프레임마다 **필드별 (그리고 AM 알갱이별) 상판 충격량** 을 기록 → 생산자 새 세대 (잠금 변경) + GPU 재실행.

### 4-2. 상태만으로 **셀 수 있는 것** (기하 · 정적)

| 양 | 재료 | 근거 |
|---|---|---|
| 점의 상판 간격 `g_p = (z_after_load − z_p)·lx_um` [µm] | `am_pts_load` · `se_pts_load` · `z_after_load` · `lx_um` | §3 · 점과 상판이 같은 순간 (유지 끝 · L4985 · L4988) |
| 띠 안 알갱이 · 점 · 상별 질량 | 위 + `am_gids` · `se_gids` · `pvol_am_box` · `pvol_se_box` · `rho_am_rel` | 질량 규칙 `mp_p = (rho_am_rel_val * pvol_am) if is_am_p == 1 else pvol_se` (L4340) |
| AM 알갱이 꼭대기 간격 (점 기준 · 강체 기준) | `am_pts_load` + `am_gids` · `am_centers_load_box` + `am_radii_box` | L4777–4782 · L3641 |
| 상판 무게 붙은 노드 질량의 상별 몫 (정적 근사) | 점 z · `dx` · `z_after_load` · 위 질량 | z 방향 B-스플라인 무게 (L4328–4330) × `c_lid` (L4443) · x · y 무게 합 = 1 (분할의 1) [산술] |

- ⚠ 정적 근사는 `pt_am` 이 **아니다**: 속도 부호 문 (`gv[2] > v_plate_z`) · 응력 크기 (AM 과 SE 의 강성 차) · 노드 질량 문턱 `m_cut_grid` · 두 BC 단계 사이 다중 필드 접촉을 모두 뺀다 [코드 대조].  "상판 귀속 층에 어떤 상이 얼마나 있나" 만 말한다.

### 4-3. 시간 정보

- 유지 중 시간 정보 = 추적 `hold_servo` 4–5 행 + 끝 값 + `p_top_hold_last25_gpa` (p 만) + 목표 도달 행 (§2).  유지 중간 상태 파일은 없다 ⇒ 상판 접촉이 **언제** 바뀌었는지는 상태로 알 수 없다 [코드].

### 4-4. 점 격자 (처음 배치 · 간격 치우침)

- [코드] AM 점 = 알갱이 중심 기준 간격 `sub_step = dx / 2.0` (L3486) · 오프셋 `(k + 0.5)·sub_step` (L3491) · 구 안만 (L3493).  SE 점 = `s3d.seed_3d_spheres_points(…, ppc_axis=2, …)` (L3454–3457) → 간격 `dx/ppc_axis` (`scripts/suyoung_3d_stage4_dev.py` L597–599 · "at dx/ppc_axis spacing").
- [산술] 간격 `s = dx/2` 격자에서 알갱이 꼭대기와 맨 위 점의 차 < `s + s²/(4r)` (축에 가장 가까운 기둥의 수평 거리 ≤ `s/√2`).  곡률 항 `s²/(4r)` = AM (r 3 µm) ≲ 2.1e-4 µm · SE (r 0.5 µm) ≲ 1.3e-3 µm ⇒ 치우침 ≈ `dx/2` 이하 (10c 0.050 · 12c 0.0417 · 14c 0.0357 µm).
- [추정] 압밀 뒤에는 점이 변형 · 이동으로 바뀐다 — AM 변형이 작으면 위 한계가 거의 유지된다.  SE 는 크게 변형되므로 "꼭대기" 기준 대신 점 간격 최솟값만 쓴다.

---

## 5. 격자 사이 알갱이 번호 대응 (12c ↔ 14c 같은 시드)

- [코드] 팩 = `generate_composite_3d_packing(lx_um, ly_um, lz_um, d_am_um, d_se_um, am_wt_frac, n_am_target, seed, dens_gen)` (L3430–3433) — 인자에 `cells_per_d_se` 가 **없다** ⇒ 같은 시드면 같은 팩 (W1H README: 같은 `pack_sha256` · s101 `60db4631…` · s202 `99f8d360…`).
- [코드] AM 알갱이 번호 = 팩 순서 `a` (`am_gid_list.append(np.full(len(pts_a), a, …))` L3501) · 점은 알갱이 순서대로 쌓인다 (L3485–3505) ⇒ **AM 번호는 격자와 무관하게 같은 알갱이를 가리킨다**.
- [코드] SE 알갱이 번호 = `np.repeat(np.arange(n_se, dtype=np.int32), int(m_per_se))` (L3465) — 팩의 SE 구 번호 · 구당 점 수 `m_per_se` 만 격자에 따라 다르다.
- [코드] 공통 사양 `WAVE1G_COMMON_SPEC` (`scripts/suyoung_3d_wave1g.py` L112–116): AM 지름 `d_am_um` 6.0 · SE 지름 `d_se_um` 1.0 · `n_am_target` **16** · `n_se_expected` 2555.  동결 W1G 검사가 영수증 `n_am` 을 16 과 대조한다 (L1637–1638).
- [코드] 이 대응은 실행 때 다시 확인할 수 있다 — 선례 `scripts/suyoung_3d_unload_section.py` T2: 영수증 입력으로 `prepare_shifted_3way_initial_state` 를 다시 돌려 `am_gids` · `se_gids` · `se_fids` · `am_radii_box` · `pvol_*` 가 상태와 같은지 본다 (L612–704).
- ⚠ 색 (필드 번호) 은 팩에서 정해지므로 (L3477–3481 · L3442–3445) 격자 사이에도 같다 [코드] — 다만 이 진단의 상별 합에는 필드 번호가 필요 없다 (필드 = 한 상).

---

## 6. 생산자 함수 재사용 (잠긴 생산자 0 바이트 변경)

| 쓸 것 | 함수 · 줄 | CPU (Taichi 없이)? | 선례 |
|---|---|---|---|
| 초기 상태 다시 만들기 (번호 · 색 · 점 부피 대조) | `prepare_shifted_3way_initial_state` (L3396–3583) | 예 — "Pure-NumPy" (docstring L3412) | unload section T2 (L681–704) · W1H 등록 §2-1 (14c 초기 상태 직접 산출 최대 RSS 4.45 GiB · 등록 L98) |
| 상 지도 다시 칠하기 (`sid_vox_load` 대조 · 선택) | `compute_voxel_metrics_and_tau2` 1–3 단계 (L1252–1507) | 예 | unload section T1 (L578–609) |
| B-스플라인 무게 · `c_lid` 식 | 커널 안 식 (L4328–4330 · L4443 · L4435) — 파이썬 함수로는 없다 | 식을 NumPy 로 옮겨 써야 한다 (줄 대응을 시험으로 고정) | — |
| 시드 팩 핀 · 공통 인자 | `WAVE1G_SEED_PACK_SHA256` · `WAVE1G_COMMON_SPEC` (`scripts/suyoung_3d_wave1g.py`) | 예 | unload section `t2_inputs` (L612–622) |
| 12c 영수증 · 상태 핀 | `WAVE1H_REUSE_12C` (`scripts/suyoung_3d_wave1h.py` L229–262: 서버 원본 영수증 · 리포 가림 사본 · `.npz` sha256 · 바이트) | 예 | W1H `VERIFY_REUSE` |
| 파일 sha256 | `sha256_file` (`scripts/suyoung_3d_wave1g.py` L333–338) | 예 | W1H 평가 `state_npz_sha256_file_mismatch` (`scripts/suyoung_3d_wave1h.py` L2635–2639) |

- [코드] 생산자는 `import taichi as ti` 를 함수 안에서만 한다 (L3839 · L4016) ⇒ 모듈 가져오기 · 위 순수 NumPy 함수에 Taichi 가 필요 없다 (선례 `scripts/suyoung_3d_unload_section.py` L98 의 같은 설명).

---

## 7. 크기 어림 [산술 · 점 수 = W1H 등록 L87 · W1G 등록 L85]

| 격자 | 점 SE + AM = 합 | 진단에 필요한 배열 (`*_pts_load` f32×3 + `*_gids` int32) | 점 칸 전체 (load + ul + gids + `se_fids`) | `.npz` (압축) |
|---|---|---|---|---|
| 10c | 10,651,795 + 14,479,360 = 25,131,155 | 0.40 GB | 0.75 GB | G0 520,283,381 B (W1G 등록 L54) · G2 [미확인] |
| 12c | 18,255,475 + 25,020,672 = 43,276,147 | 0.69 GB | 1.28 GB | 895,260,353 B (G1) · 895,010,808 B (G3) (W1H 등록 L53) |
| 14c | 29,293,075 + 39,727,104 = 69,020,179 | 1.10 GB | 2.05 GB | ≈ 1.43 GB 씩 [추정 · W1H 등록 L109] |

- 점당 float64 작업 배열 하나 = 12c 0.35 GB · 14c 0.55 GB [산술].
- 초기 상태 다시 만들기 최대 RSS ≈ 4.45 GiB (14c · 이 컨테이너 직접 산출 스크립트 · W1H 등록 L98) — 서버 값 [미확인].

---

## 8. [미확인] 목록

1. W1H 12c · 14c 상태 파일이 **지금** 서버에 있는가 (W1H README §4 = 12-17 기준 보관) · 10c 둘 (G0 · G2) 은 더 불확실 (W1G 분해 진단 12-14 에 서버에서 읽음 · 지금 [미확인]).
2. 14c 영수증의 `state_npz_sha256` 값 · 14c `.npz` 실제 크기 (정책상 실행 전 열지 않음).
3. G0 (Wave 1F 봉인 10c s101) 영수증의 위치 (이 조사에서 찾지 않았다).
4. W1H **상태 파일** 에 `rho_am_rel` 칸이 실제로 있는가 (`dens_gen` 을 줬으면 있어야 한다 · L3683–3689 · W1H 공통 인자 `--dens-gen lab20261014` · 영수증 칸은 있었다 = §2-3 마지막 줄) · `lid_ramp_cells` 칸이 없는가 (코드상 없어야 한다 = §1-2).
5. 실제 추적에 `hold_servo` 행이 코드대로 5 · 5 · 4 개인가 (중간 중단이 없었다면 그렇다 · 영수증 안 봄).
6. 정적 근사 (§4-2 마지막 행) 와 실제 `pt_am` 의 관계 — 검증된 적 없다 (같은 상태에서 둘을 함께 잴 길이 지금은 없다).
7. 서버 CPU 의 초기 상태 다시 만들기 시간 · RSS · `.npz` 풀기 시간.
8. GPU float32 원자 합산 순서가 프레임 값에 주는 흔들림 크기 (같은 입력 반복 런 없음).
