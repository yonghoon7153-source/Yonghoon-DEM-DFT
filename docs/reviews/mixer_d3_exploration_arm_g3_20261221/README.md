# 믹서 precal 지도 — D3 탐색 팔 관문 G3 · R1_B3 짝 정적 계약 (2026-12-21)

**DEVELOPMENT_DATA_ONLY · NOT_A_VERDICT** — 개발 자료 · 런 0 · 결과 0 · 등록 전 · 실행 승인 아님 · 새 GO 아님.
기반 = 커밋 `d58b777b6`.  관문 = 등록 초안 v2 `docs/reviews/mixer_d3_exploration_arm_prereg_draft_v2_20261221.md` §8 G3 (L229) · 범위 = 1저자 12-21 Q2 (가) *"R1_B3 짝 2 팔만"* (같은 파일 L240 · L245).
대상 = 11-09 후보 `docs/reviews/mixer_inactive_preparation_20261109/candidate/candidate_assets/` 의 `PRECAL_R1_B3_U` · `_C` (`in.mixer` · `deck_meta.json` · G2 = 오늘 재생성과 10/10 바이트 같음 · `docs/reviews/mixer_d3_exploration_arm_g2_g4_20261221/README.md` §1).
칸 = SE–SE Bo_code 212.44 (지도 최고 B) · ρ_비코팅 0.1 · γ_W/γ_SE 0.00256 · U γ_AM/γ_SE 0.1 · C 1.0 (`docs/reviews/mixer_precal_map_draft_evidence_20261104/proposed_cells.tsv` L6 · L7).

## 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| R1_B3 짝의 정적 계약 — 생성기 선행 검사 · 혼합쌍 · 벽 정적 천장 (soft 영률 · 경화 영률) · 실행 덱 되읽기 · 고정 레시피 · 짝 대조 (§1 · §2) | 동적 계약 (런 뒤 전 프레임 겹침 · §3) · r 0.35 (R2) · r 0.50 (R3) 칸 = Q2 로 범위 밖 (덱 없음 · 계산 안 함) · 발사 묶음 · G5 · G6 · 등록 · 판독 값 |

## 1. 검사 자리 — 기존 코드 · 새 문턱 없음

줄 번호 = 이 작업의 `scripts/` (make_mixer_deck sha256 dc253bc8… = 후보 메타 `generator_sha256` · readback 791f72e9… · diff 3642fd8b… · prepare 6e2eb695… · 전체 값 = `check_g3_output.txt` 머리).  문턱은 코드에 있는 것만 적었다.

| # | 검사 | 자리 (파일 · 함수 · 줄) | 식 · 조건 | 문턱 · 거부 | U | C |
|---|---|---|---|---|---|---|
| A1 | 밀도 세대 | `scripts/make_mixer_deck.py` `dens_table` L49–L57 · 표 L42–L45 | 등록된 세대 이름만 | 모르는 이름 = SystemExit | lab20261014 (AM 4.85 · SE 1.64) PASS | PASS |
| A2 | D2 팔 입력 | 같은 파일 `gm_arm` L520–L549 · `_gm_num` L499–L509 · `gm_wall_from_ncm` L492–L495 | γ 키 = 도는 상 · γ_SE = 1 · γ_W · Bo 명시 · 유한 양의 정규 float · γ_W = 0.0256 × ρ 정확히 같음 (L542–L543) · NCM γ 모두 ρ 또는 모두 1 (L546–L547) | 어기면 SystemExit | γ 0.1 / 0.1 / 1 · γ_W 0.00256 · Bo 212.44 PASS | γ 1 / 1 / 1 · 같은 벽 PASS |
| A3 | 팔 등록 | `register_arm` L552–L561 | 이름 꼴 · 덮어쓰기 없음 · gm_arm 사전만 | SystemExit | PASS | PASS |
| A4 | SE 경화 영률 | `stiffened_e` L744–L764 | E_SE × 20 = 2e8 Pa 가 덱 인쇄 `.4g` 와 정확히 같음 (L760) | 다르면 SystemExit | 2e+08 PASS | PASS |
| A5 | **쌍별 정적 천장 · soft** | `ced_matrix` L462 → `ced_matrix_geomean` L588–L625 → `_assert_ceiling_pairwise` L575–L585 (호출 L624) · 식 `pair_overlap` L564–L572 | 벽 포함 모든 쌍 (벽–벽 제외) δ₀/min r = (3π·CED·√R\*/(2E\*))² / min r · R\* = r_i r_j/(r_i + r_j) (벽 = r_입자 · L647–L655) · E\* = [(1−ν_i²)/E_i + (1−ν_j²)/E_j]⁻¹ (벽 = 선언된 벽 E · ν · L642–L644) · E = `E_PHASE` (SE 1e7) | `OVL_CEILING` 0.01 (L162 · *"DEM 연질구 관례 1 %"*) × (1 + 1e-9) (L584) · 넘거나 비유한 = SystemExit | 최대 SE–SE 0.352415 % PASS | 최대 SE–SE 0.352415 % PASS |
| A6 | **쌍별 정적 천장 · 경화** | `ced_for_deck` L997–L1020 → `hold_bo_pairwise_matrix` L663–L686 → `_assert_ceiling_pairwise` (L1016–L1017) | CED_new = CED_soft · (E\*_new/E\*_soft)^(2/3) (쌍별 F₀ 보존) · 같은 δ₀/min r · E = 덱 영률 (SE 2e8) · 경화를 hold 없이 주면 거부 (L1010–L1013) | A5 와 같음 | 최대 SE–SE 0.047830 % · F₀ 비 1 (1e-15 안) PASS | 최대 SE–SE 0.047830 % PASS |
| A7 | 삽입 시드 | `_insert_seed` L911–L938 (호출 L1199 · L1201) · `_next_prime` L887–L892 | ASCII 양의 정수 · 1…2³¹−1 (L908) · 소수 · insB = `_next_prime(seed + 2)` | SystemExit | insA 32452843 · insB 32452867 PASS | PASS |
| A8 | D2 덱 = 새 밀도 세대 | `_require_dens_gen` L1104–L1116 (호출 L1202) | 세대 명시 · wall_rule = hare2026_x_rho_uncoated_ncm · ρ 있음 · gm_arm 다시 | SystemExit | PASS | PASS |
| A9 | dt 인자 | `_dt_k` L709–L722 | 1/X 정수 · 0 < X ≤ 1 | SystemExit | k = 1 PASS | PASS |
| A10 | 층상 삽입 높이 | `deck` 안 L1260–L1275 | z_hi − z_lo > 4·d_SE (L1275 assert) | AssertionError | 15.096349 mm > 0.605600 mm (24.928 배) · 덱 `region ins_hi` 토큰 −0.00528143 · 0.00981492 와 같음 PASS | 같음 PASS |
| A11 | 회전 세기 | `resolve_rpm` L220–L229 | rpm 을 주면 Fr 밴드 (0.055, 0.086) (L209) 검사 · 레시피는 Fr 0.0827 에서 rpm 을 유도 → 밴드 검사 안 돈다 | — | rpm 76.67653377936789 (= 메타) · Fr 0.0827 (밴드 안 · 참고) | 같음 |
| B | 고정 레시피 | `scripts/mixer_precal_prepare.py` `validate_case` L146–L186 (`_generate` L71–L105) | 메타 ↔ 덱 sha256 · 바이트 · 덱 = 오늘 재생성 (L159) · 메타 = 재생성 (형 엄격 · L160) · `read_d2` PASS (L164) | ValueError | STATIC_VALID | STATIC_VALID |
| C | 실행 덱 되읽기 (인쇄 토큰) | `scripts/mixer_deck_readback.py` `read_d2` L1472– | 인쇄 SE Bo = F₀_SS/W_SE (L1579 · 상대 `D2_FORCE_REL` 2e-5 · L951) · 쌍별 기하평균 힘 (L1592 · `TOL` f0_ratio 3e-5 · L80) · 쌍별 정적 겹침 (2πR\*·CED / ((4/3)E\*√R\*))² / min r (L1593 · 같은 식의 다른 구현) | 겹침 ≤ 0.01 × (1 + 2e-5) (L1594) | PASS · Bo 212.43987014429692 · 최대 SE–SE 0.047830 % | PASS · 같은 Bo · 최대 SE–SE 0.047830 % |
| D | 짝 대조 | `scripts/mixer_deck_diff.py` `diff_d2_decks` L169–L207 | 두 덱 read_d2 PASS · 메타 축 같음 · 같은 ρ · Bo · 방향 비코팅 ρ → 코팅 1 (L192) · CED 밖 명령 토큰 같음 (L195) · 쌍별 F₀ 비 C/U = √((γC_i/γU_i)(γC_j/γU_j)) (L202 · 상대 3e-5) | FAIL | 짝 PASS · 최대 상대 차 8.679e-06 | (짝) |

합계 = **27/27 PASS** (팔마다 A1–A11 · B · C = 13 × 2 + 짝 D 1 · `check_g3_output.txt` 끝 줄).  관측기 폴더 꼴 (§4) 로도 27/27 · 출력은 resume sha256 줄 · modules 표지 줄 말고 같다.

## 2. 쌍별 정적 겹침 δ₀/min r (%)

soft = 생성기 `E_PHASE` (SE 1e7 · A5) · 경화 = 덱 영률 (SE 2e8 · A6) · 인쇄 = `read_d2` 가 덱 토큰으로 다시 낸 값 (C) — 경화와 소수 여섯째 자리까지 같다.  덱 머리 주석 L34–L42 (생성기 산술 · % 소수 넷째 자리) 와도 같다.

| 쌍 | U soft | U 경화 = 인쇄 | C soft | C 경화 = 인쇄 |
|---|---:|---:|---:|---:|
| AM_P–AM_P | 0.000811 | 0.000811 | 0.003764 | 0.003764 |
| AM_P–AM_S | 0.001552 | 0.001552 | 0.007204 | 0.007204 |
| AM_P–SE | 0.126179 | 0.019197 | 0.271844 | 0.041360 |
| AM_P–WALL | 0.000268 | 0.000268 | 0.000578 | 0.000578 |
| AM_S–AM_S | 0.001392 | 0.001392 | 0.006463 | 0.006463 |
| AM_S–SE | 0.121321 | 0.018458 | 0.261378 | 0.039767 |
| AM_S–WALL | 0.000460 | 0.000460 | 0.000992 | 0.000992 |
| SE–SE | **0.352415** | **0.047830** | **0.352415** | **0.047830** |
| SE–WALL | 0.038436 | 0.005651 | 0.038436 | 0.005651 |

- 가장 큰 값 = SE–SE soft 0.352415 % (두 팔 같음 · SE–SE 는 γ_SE = 1 · Bo 212.44 가 정한다) = 천장 1 % 의 0.35 배 [우리 산술 1/0.352415 = 2.8376].  혼합쌍 최대 = C AM_P–SE soft 0.271844 % · 벽 최대 = SE–WALL soft 0.038436 %.
- AM–AM · AM–벽 쌍은 SE 경화와 무관해 soft = 경화 (E\* 가 같다 · `hold_bo_pairwise_matrix` 배수 정확히 1).
- 이 수치는 판정 지표가 아니다 — 생성기가 쓰기 전에 거부하는 기준의 값이다.

## 3. 없는 검사 · [미확인]

- **동적 계약 — 정적 계약 밖.**  기존 도구 = `scripts/check_contact_validity.py` `--contract` (L19–L22 · 정착 끝 t₀ 부터 마지막 덤프까지 전 프레임 · 입자–입자 + 벽 (39 각형 드럼 · 회전각) 최대 δ/r ≤ `CONTRACT_MAX_OVL` 0.01 · L148) — 런 반환이 있어야 돈다.  생성기 스스로 *"모든 팔은 돌린 뒤 `check_contact_validity.py` 로 확인한다.  식은 사다리를 고르는 도구이지 유효성의 증명이 아니다"* (`scripts/make_mixer_deck.py` L159–L160) · *"천장 1 % 는 관례다"* (L377).
  - [미확인] 이 도구가 `lab20261014` · D2 (기하평균) 덱을 읽는지 — 도구 안에 `lab20261014` · `dens_gen` · `geomean` · `mixer_deck_meta` 0 건 [관찰 · grep].  E0 선례 = *"이 팔의 판정에는 넣지 않는다 — 재려면 보고 전용 항목으로 따로 등록 (도구의 새 밀도 세대 지원은 원장 `MXD2-01` open)"* (`docs/reviews/mixer_e0_pilot_registration_20261113/registration_candidate.md` L696 · Q10 ✅ 권고대로).
  - [관찰] 지도 B1 · B2 짝 · N0 · 사다리 반환 README 여섯 (`docs/reviews/mixer_b1_pair_return_20261122/README.md` · `docs/reviews/mixer_b2_pair_return_20261124/README.md` · `docs/reviews/mixer_n0_return_20261120/README.md` · `docs/reviews/mixer_ladder_readback_20261126/README.md` · `docs/reviews/mixer_ladder_readback_20261130/README.md` · `docs/reviews/mixer_b1_pair_20261120/README.md`) 에 이 도구 실행 기록을 찾지 못했다 (그 파일만 검색).
  - G4 판독 도구 (`scripts/mixer_precal_map_readout.py`) · 관측기 (`scripts/mixer_precal_observe.py`) · 접촉 판독기 (`scripts/mixer_contact_reader.py`) 에 `check_contact_validity` · 겹침 천장 이름이 없다 [관찰 · grep] (`wall_contact` = 판독기 없음 · G2 · G4 README §2-2).
  - ⇒ 문턱을 새로 짓지 않는다 · 11-04 L30 *"동적 계약은 아직 확인하지 않았다"* 그대로 → 등록 초안 v3 `docs/reviews/mixer_d3_exploration_arm_prereg_draft_v3_20261221.md` §9 Q11 (1저자 질문).
- **r 0.50 (R3) · r 0.35 (R2) 벽 천장 — 범위 밖.**  Q2 = 다음 런 후보 R1_B3 짝만 · 그 칸 덱 = 준비 경로 없음 (G2 뒷절) · 이 작업은 그 칸 값을 계산하지 않았다.
- **천장 값 자체** — 1 % 는 코드 주석이 *"관례"* 라 부르는 값이다 (L162 · L377).  이 작업은 바꾸지도 정당화하지도 않는다.
- 없는 생성기 검사는 찾지 못했다 — 11-04 L30 의 *"혼합쌍/벽 정적 천장"* 은 지금 생성기에 있다 (A5 · A6 · 혼합쌍 반례 = 셀프테스트 MXD03 · 모든 쌍 = GM⑨ · §5).

## 4. 다시 돌리는 법 · 산술 다시 계산

```bash
set +H
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
# 기본 = 오늘 scripts/ (출력 = check_g3_output.txt · rc 0 = 27/27)
python3 -B docs/reviews/mixer_d3_exploration_arm_g3_20261221/check_g3.py
# 관측기 폴더 꼴 (G2 · G4 README §2-3 · scripts/ 8 + 커밋 974181de3 의 resume)
OBS=<빈 새 폴더>; mkdir -p "$OBS"
for m in mixer_precal_observe mixer_precal_prepare mixer_contact_reader measure_mixing_index measure_bed_aspect make_mixer_deck mixer_deck_readback mixer_deck_diff; do cp "scripts/$m.py" "$OBS/"; done
git show 974181de3:scripts/make_mixer_resume.py > "$OBS/make_mixer_resume.py"
python3 -B docs/reviews/mixer_d3_exploration_arm_g3_20261221/check_g3.py --modules "$OBS" --label observer
```

덱 인쇄 토큰 (U 덱 L19 · L24 · L25 · L36 · L41 · L42 · C 덱 L19 · L36 · `region ins_hi` L168) 만으로 다시 낸 값 — 모듈 없이:

```bash
python3 -B - <<'EOF'
import math
ov = lambda ced, rs, es, rmin: (3*math.pi*ced*math.sqrt(rs)/(2*es))**2/rmin*100
r = 7.57e-05                                   # r_SE (덱 L113)
print(ov(721245, 3.785e-05, 1.0989e+08, r), ov(97888, 3.785e-05, 5.49451e+06, r))       # SE–SE 경화 · soft
print(ov(568251, 6.813e-05, 1.8335e+08, r), ov(86456.3, 6.813e-05, 1.08809e+07, r))     # U AM_P–SE
print(ov(834078, 6.813e-05, 1.8335e+08, r), ov(126900, 6.813e-05, 1.08809e+07, r))      # C AM_P–SE
print(ov(308864, 7.57e-05, 1.93616e+08, r), ov(45411.2, 7.57e-05, 1.09153e+07, r))      # SE–WALL
print(1/0.352415, (0.00981492 + 0.00528143)/(4*2*7.57e-05), 14*234/60, (0.04/0.25)**2*0.1)
EOF
```

결과 (2026-12-21) = 0.047830 · 0.352414 / 0.019197 · 0.126179 / 0.041360 · 0.271843 / 0.005651 · 0.038436 (%) — 표 §2 와 인쇄 여섯 자리 반올림 안에서 같다 · 2.8376 · 24.928 · 54.6 (h · 초안 v2 Q3 의 14 분/장 × 234 장) · 0.00256.

## 5. 기존 시험 · 음성 대조

| | 결과 |
|---|---|
| `scripts/make_mixer_deck.py --selftest` | 158/158 PASS (2.2 s) · GM⑨ (모든 쌍 δ₀/min r · Bo_SE 1e6 거부 · L2577–L2590) · MXD03 (혼합쌍 AM_P–SE 천장이 ρ 10 · Bo 800 을 거부 · L2872–L2877) 포함 |
| `scripts/test_mixer_d2_consumers.py` | 34/34 OK (24.9 s) · `test_ceiling_and_ced_meta_rebinding` = `read_d2` 가 CED × 100 덱 (Bo 다시 묶음) 을 *"static pair overlap"* 으로 거부 |
| 음성 대조 (스크래치 사본 · 리포 파일 안 고침) | U 덱 SE–SE CED 721245 → 72124500 · 메타 sha256 다시 묶음 → `check_g3.py` rc 2 · 24/27 (B · C · D FAIL · 첫 거부 = 인쇄 Bo) |

Python 3.13.18 · 스레드 1 · 파일 쓰기 · 신호 · 망 없음 · `__pycache__` 없음.  런 · 제출 · 원격 접속 없음.
