# W_ad 요청문_04 ③ 펠릿 등록 초안 v7 — 지도 (지적 → v7 줄 → 시험 · 두 창 문안이 다른 곳 · 줄 지도 · 새 숫자 · 산술)

> 몫: 이 지도는 v7 (보이드 연속체가 방전 중 '어느 입계부터 손상되나' 를 답하도록 제작압별 약한 입계 분포를 입계 강도 입력으로 넘기는 등록) 의 바뀐 곳을 찾게 하는 색인이다.  계산 결과 · 판정 없음.

> 짝 = `docs/reviews/w_ad_req04_pellet_prereg_draft_v7_20261222.md` (이하 v7 · 976 줄 · sha256 `2a0853c0b144be003e0604a8462b7ce26d201bf3dcc2f2303aa94da2b527b158`) · 참고 모듈 `scripts/req04_weak_boundary.py` · 시험 `scripts/test_req04_weak_boundary.py` · 바탕 = v6 `docs/reviews/w_ad_req04_pellet_prereg_draft_v6_20261221.md` (지금 트리 = 반입 `8005a515f` + §11-6 머리 줄 끝 비준 표지 · 836 줄 · sha256 `6fd30783887a4834c8f6a6dc4570726366297021ce6a86da3ca1abcd78f06a28` · 바이트 그대로 둔다).  줄 번호 = v7 는 이 커밋 · v6 는 지금 트리.  개발 자료 · 결과 0 건 · 봉인 · 반박 · F0 · 실행 승인이 아니다.
> 만든 법 = v6 의 줄마다 네 연산 (R = 줄 통째 바꿈 · S = 줄 안 낱말 바꿈 · B / A = 그 줄 앞 / 뒤에 줄 넣기) 을 리포 밖 스크립트로 적용했다 — R 은 옛 줄 앞머리를, S 는 옛 낱말이 그 줄에 꼭 한 번 있는지를 먼저 확인하고 어긋나면 멈춘다.  R 26 줄 · S 50 줄 (치환 64) · 넣은 덩어리 18 (줄 140) · v6 836 줄 → v7 976 줄.  연산 전부 = §1-5.
> 결정 = 1저자 12-22 *"권고대로 진행"* (대조표 `docs/reviews/rebuttal_compare_req04pv6_20261222.md` §4 Q1–Q4) · *"문장 맞음"* (v6 머리 '몫' 문장 · L6 · L35 에 글자 그대로) — 본 세션 지시서와 전언이 전한 말 · 진행 기록 줄 = 이 트리에서 [미확인].

---

## 1. 지적 → v7 자리 → 시험

C-Pnnn = 원장 `R4V6C-Pnnn` (Codex) · A-Pnnn = 원장 `R4V6A-Pnnn` (agy · Antigravity 판정 · Codex verified 아님).  시험 이름 = `scripts/test_req04_weak_boundary.py` 의 함수 · '출력 NN' = §4 의 손 예제 줄.  이 표는 닫힘 판정이 아니다 — 두 창 좁은 재확인과 원장이 정한다.

### 1-1. 새 지적 스물

| 원장 | 등급 | v7 줄 (주 자리 먼저) | 무엇을 고쳤나 | 시험 · 손 예제 |
|---|---|---|---|---|
| `R4V6C-P101` | P1 | L397 (§6-3-6) · L387 · L389 · L464 (§7-4) · §7-5 L466 | 결합마다 반지름 · F_rc 를 남기는 면 표 + 결합 표 · 마지막 생존 결합이 끊긴 면만 '결합 없음' | `test_C101_radii_1_7_and_5_5_are_different_faces` · `test_C101_only_the_last_bond_makes_a_face_unbonded` · `test_C101_shortened_bond_list_or_edited_value_is_refused` · `test_the_reader_rebuilds_the_table_without_our_module` · 출력 11 · 13 |
| `R4V6C-P102` | P1 | §7-5 L466 – L478 · L425 (§7-2) · L458 (§7-4) · L452 | GO 인 런 × 유지마다 파일 한 벌 · 다른 유지의 판독 없음 · 두 근거 열 · 한정 문장 · 그 사본의 해시 | `test_C102_only_GO_states_get_a_file` · `test_C102_nothing_of_the_other_state_is_in_the_copy` · `test_hash_is_the_hash_of_that_very_copy` |
| `R4V6C-P103` | P1 | L395 · L396 (§6-3-6) · L605 · L609 (§11) | 같은 값의 넓이를 합치고 정수로 비교 · 표지는 합친 묶음에 · 정본 글자 | `test_C103_29_of_290_is_ten_percent` · `test_C103_fifteen_digit_copy_changes_the_answer` · `test_C103_A102_flag_belongs_to_the_merged_value` · `test_C103_an_area_keeps_its_digits_through_the_file` · 출력 01 – 03 |
| `R4V6C-P104` | P1 | L457 (§7-4 G-S4-4) · L440 (§7-3) · L607 · L611 | 짝은 있는데 법선을 못 견주면 그 칸 N/A (`wcheck_normal_na`) · `normal_only` 는 법선 통과가 전제 · 넘은 것은 숨기지 않음 · 비유한 = 중지 | `test_C104_normal_only_needs_a_normal_that_was_compared` |
| `R4V6C-P105` | P1 | L357 (§6-3-3 (바)) | 환산 = 양의 집중값 × P_op / \|t_f\| (압축에서도 +) | `test_C105_compression_keeps_its_sign` · 출력 14 |
| `R4V6C-P106` | P1 | L377 (§6-3-5 틀) · L358 (사) · L329 (§6-3-1) · L437 · L440 · L446 (§7-3) | 구간 파단 / 구간 진입 생존 과 누적 파단 / S3 결합 을 두 짝으로 | `test_C106_interval_and_cumulative_are_two_pairs` · `test_C106_counts_belong_to_the_row` · 출력 15 |
| `R4V6C-P107` | P1 | L231 · L236 (§5) · L339 (§6-3-2) · L116 (§1) · L560 | 비 · 넓이 · 강도를 계수 반경으로 · (0.25/a_c)² 는 구간 오차가 없을 때의 식 | `test_C107_ratio_uses_the_radius_that_was_calculated_with` · `test_C107_phi_and_strength_use_the_same_radius_as_the_coefficients` · `test_linear80_is_the_runner_rule` · 출력 09 · 10 |
| `R4V6C-P201` | P2 | L364 (표지) · L353 (나) · L377 | '1/B ≤ 1 · 법선 λ 는 따로' · '집중 1' = 같은 숫자의 참조값 | 출력 16 (글) |
| `R4V6C-P202` | P2 | L141 (§3-1) · L562 · L564 (§9) | '약 2.3 × 10⁻⁴' · 끝에서 한 번만 반올림 (0.39 · 0.17 · 21) | 출력 21 · 23 · 24 |
| `R4V6C-P203` | P2 | L394 · L389 (§6-3-6) · L459 (§7-4) · L606 | 결합이 다 끊긴 방위 줄도 0 을 남김 · 결합 없는 면 몫의 분모 = 그 줄 | `test_C203_zero_stays_zero_where_no_bond_is_left` · `test_C203_A103_unbonded_share_is_of_the_row_it_stands_in` · 출력 17 |
| `R4V6C-P301` | P3 | L819 (§13) · 이 지도 §5-4 | 표지 셈을 출현 수와 줄 수로 나눠 적음 | 글 (셈 = §5-4) |
| `R4V6C-P302` | P3 | L765 (§12) · L457 | 0 회의 조건 = 무파단 런이 둘 미만 · 비교 팔은 처음부터 짝 없음 | `test_C302_no_pair_is_not_the_same_as_no_comparison` · 출력 22 |
| `R4V6A-P101` | P1 | L444 · L446 – L449 (§7-3) · L458 · L459 (§7-4) · L400 (§6-3-6) | 빠졌던 열 10 개 · 주 넘김과 보고 전용을 나눈 G-S4-5 · 주 산출 문장 틀을 필수로 | `test_A101_every_required_column_and_the_sentence` · `test_column_lists_are_the_module_lists` · `test_GO_that_contradicts_the_conditions_is_refused` |
| `R4V6A-P102` | P1 | L395 · L448 · L605 | 본문 = 셈 (모듈) · 같은 값 합침 · `qa_flags` 정의 | `test_A102_exact_shares_at_k10_k50_k90` · `test_A102_face_order_does_not_matter` · `test_A102_order_and_names_of_faces_do_not_matter` · 출력 04 |
| `R4V6A-P103` | P1 | L397 · L389 · L394 (§6-3-6) · L356 (마) · L198 (§4-1) · L472 | 줄마다 분모 · 결합 있는 면 행의 분모 · 요청 · 계수 반경 두 칸 + σ_face 칸 | `test_A103_same_phi_different_strength` · `test_A103_bonded_row_has_its_own_area` · 출력 12 · 17 · 18 |
| `R4V6A-P104` | P1 | L229 · L231 · L232 · L234 (§5) · L456 (§7-4) · L510 (§8-1) · L608 · L612 | 위쪽 (≥ min(R_i, R_j)) 도 이름 붙여 거부 · 로그 간격 · 끌어 옮김 0 · 사상에 넘기는 R · 밀도 | `test_Q3_weakest_bond_two_rules_side_by_side` · `test_A104_clamp_moves_weak_bonds_only_in_the_old_rule` · `test_A104_bad_radius_is_refused_by_name` · `test_A104_grown_radius_changes_nothing_when_mass_is_kept` · `test_log_rule_bound_holds_for_every_bond` · 출력 06 – 08 |
| `R4V6A-P201` | P2 | L388 · L390 (§6-3-6) · L781 (§12) | 자르지 않은 값 + 절삭판 열 · 용량 합의 한정 | `test_A201_phi_above_one_is_not_cut` · `test_A201_cut_at_one_is_a_side_column` · 출력 19 · 20 |
| `R4V6A-P202` | P2 | L457 · L229 · L779 · L780 (§12) · L527 (§8-2) · L611 | `normal_only` 의 한정 · 10 MPa 에서 점검 0 회 가능 · 결합 목록 해시 | `test_A202_three_W_runs_share_one_bond_list` · 나머지는 글 |
| `R4V6A-P203` | P2 | L280 (§5-1 표) · L272 | 줄일 후보 ①–⑥ 마다 남길 것 (Codex C3 표와 합침) | 글 |
| `R4V6A-P301` | P3 | L442 · L449 (§7-3) · L564 (§9) · L303 (§6-2) | 가리킴 고침 · S3 행 고정값 · W 0.56 의 G_face · 카드 셋의 파일 지문 | `test_A301_S3_rows_have_fixed_cells` · 출력 24 |

### 1-2. 남아 있던 여섯

| 원장 | 등급 | 남은 칸 (12-22 재확인) | v7 줄 | 시험 |
|---|---|---|---|---|
| `R04VC-P106` | P1 | 법선만 못 견준 짝 (= `R4V6C-P104`) | L457 (§7-4 G-S4-4) | `test_C104_normal_only_needs_a_normal_that_was_compared` |
| `PA4-07` | P2 | 같음 | L457 · L440 (§7-3 값 목록) | 같음 |
| `R04VA-P102` | P1 | 새 넘김 표에 뺀 것 열이 없음 (= `R4V6A-P101`) | L446 (§7-3) · L459 (§7-4) · 표지 = L364 | `test_A101_every_required_column_and_the_sentence` |
| `PA4-05` | P1 | 같은 열 (사유 전부 · 출처 우선) | L446 · L459 | 같음 + `test_GO_that_contradicts_the_conditions_is_refused` (출처 사유가 있으면 사본을 만들지 않음) |
| `R04VA-P202` | P2 | 새 넘김 표에 ρ 등급 열이 없음 | L446 · L463 (§7-4) | `test_A101_every_required_column_and_the_sentence` |
| `R04PC-P101` | P1 | 감쇠 · 제하 창 · 단계 상한 = 봉인 전 필수 | L799 (§13 표) — **봉인을 기다린다**: 값은 §8-1 에 있지만 1저자가 날짜와 말로 고정하기 전에는 닫힘이 아니다 | — |

### 1-3. 1저자 12-22 Q1–Q4 → v7 자리

| 대조표 Q | v7 자리 | 값 |
|---|---|---|
| Q1 면 목록 · 넘김 사본 | L397 · L446 · L458 · L459 · L466 – L478 · L610 | 바뀜 (넘김 꼴) |
| Q2 정확한 넓이 분위 | L395 · L396 · L605 · L609 | 바뀜 (셈 규칙) |
| Q3 (나) 로그 간격 · 2 % · a_c ≥ R 거부 | L229 – L234 · L339 · L456 · L510 · L526 · L608 · L612 | **값 바뀜** (계수 반경) |
| Q4 나머지 문장 | L357 · L358 · L364 · L377 · L457 · L562 · L564 · L765 | 부호 · 분모 |

- 바꾸지 않은 것: v6 §11-6 Q1–Q4 (런 40 = 27 + 9 + 3 + 1 · 팔 · 시드 규칙 · 반지름 규칙의 뜻 · 줄일 후보 처분) · W 셋 · E · ν · 결합 법칙 · 파단 기준 · S4 정착 (ㄱ)–(ㄹ) · 0.5 % 점검선 · F0 의 숫자 · 방위 구간 숫자 · 수 기준 분위법.

### 1-4. 두 창 문안이 다른 곳

v7 L712 (§11-7) 의 둘째 표가 일곱 곳을 두 문안 그대로 적고 권고를 달았다 — 정본 수치의 글자 · 면 강도를 되살리는 길 · 결합 없는 면 몫의 분모 · `normal_only` · 끊긴 결합의 표지 · 반경 오차 상한 · E4 · E6 의 끝자리.  1저자 몫 = 같은 절의 Q1–Q3.

### 1-5. 연산 전부 (v6 줄 → v7 줄)

- R (줄 통째 · 26 줄): L1→L1 · L3→L3 · L5→L5 · L212→L229 · L307→L339 · L332→L364 · L345→L377 · L356→L388 · L357→L389 · L361→L393 · L362→L395 · L363→L397 · L366→L400 · L410→L444 · L412→L446 · L419→L456 · L421→L458 · L426→L463 · L427→L464 · L504→L564 · L524→L585 · L526→L587 · L544→L605 · L545→L606 · L547→L608 · L669→L765.
- S (줄 안 낱말 · 50 줄 · 치환 64 · 괄호 = 그 줄의 치환 수): L6→L6 (1) · L30→L35 (1) · L44→L61 (1) · L71→L88 (1) · L77→L94 (1) · L99→L116 (1) · L124→L141 (2) · L125→L142 (1) · L159→L176 (1) · L181→L198 (1) · L185→L202 (1) · L213→L230 (1) · L215→L236 (1) · L217→L238 (1) · L218→L239 (1) · L227→L248 (1) · L251→L272 (1) · L266→L298 (1) · L271→L303 (1) · L297→L329 (1) · L315→L347 (2) · L321→L353 (1) · L324→L356 (1) · L325→L357 (1) · L326→L358 (2) · L336→L368 (2) · L341→L373 (1) · L355→L387 (1) · L358→L390 (1) · L359→L391 (1) · L391→L425 (1) · L403→L437 (2) · L406→L440 (5) · L408→L442 (1) · L415→L452 (1) · L420→L457 (4) · L422→L459 (2) · L431→L490 (1) · L466→L526 (2) · L467→L527 (1) · L469→L529 (1) · L500→L560 (1) · L502→L562 (1) · L506→L566 (1) · L546→L607 (1) · L642→L707 (1) · L644→L709 (1) · L685→L787 (1) · L707→L822 (1) · L711→L827 (1).
- 넣은 덩어리 (18 · 140 줄): v6 L7 앞 → v7 L7–L11 · v6 L32 앞 → v7 L37–L48 · v6 L213 뒤 → v7 L231–L234 · v6 L257 뒤 → v7 L279–L289 · v6 L361 뒤 → v7 L394–L394 · v6 L362 뒤 → v7 L396–L396 · v6 L412 뒤 → v7 L447–L449 · v6 L427 뒤 → v7 L465–L486 · v6 L450 뒤 → v7 L510–L510 · v6 L519 뒤 → v7 L580–L580 · v6 L547 뒤 → v7 L609–L612 · v6 L645 뒤 → v7 L711–L741 · v6 L682 뒤 → v7 L779–L784 · v6 L695 뒤 → v7 L798–L808 · v6 L702 뒤 → v7 L816–L816 · v6 L704 뒤 → v7 L819–L819 · v6 L711 앞 → v7 L826–L826 · v6 L718 앞 → v7 L834–L857.
- 나머지 760 줄은 v6 와 글자 같다 [우리 확인 · 스크립트].

## 2. 값 바꾼 곳 ↔ 안 바꾼 것

| 무엇 | v6 | v7 | 자리 |
|---|---|---|---|
| 결합 계수의 반지름 | 러너의 선형 80 구간 (끌어 옮김 포함 · 등록에 숫자 없음) | 로그 간격 · 상대 오차 2 % 이하 · 끌어 옮김 0 | L231 · L510 |
| 넓이 가중 분위 | 본문 = 합침 · 지도 함수 = 안 합침 · 부동소수 비교 | 합침 · 정수 비교 · 표지 정의 | L395 |
| 면 목록 · 넘김 | 런마다 24 열 한 파일 (세 상태) | 안: 면 표 + 결합 표 · 밖: GO 인 런 × 유지마다 34 열 + 표 16 행 | L397 · L466 |
| 결합 없는 면 몫의 분모 | S3 안쪽 면 전체 | 그 줄의 S3 안쪽 면 | L389 |
| (바) 환산 | × P_op / t_f | × P_op / \|t_f\| | L357 |
| 파단 수의 문장 | 누적 / 구간 진입 (섞임) | 구간 / 구간 진입 · 누적 / S3 | L377 |
| 예상 E4 · E6 | 중간 반올림 (0.40 · 0.18 · 22) | 끝에서 한 번 (0.39 · 0.17 · 21) + 구간 폭 [추정] | L562 · L564 |

- 손상이 나오게 (또는 안 나오게) 고른 값은 없다 — 2 % 는 실제 a_c 범위를 모르는 채 1저자가 정했고 (12-22), F0-4 에서 범위를 본 뒤 바꾸지 않는다 (L526).

## 3. v7 의 새 숫자 · 출처

| 숫자 | v7 자리 | 출처 |
|---|---|---|
| 구간 수 41 · 90 · 108 (2 %) · 214 (1 %) · 207 (0.0001–0.35 µm) · 선형 100 · 850 · 1725 | L231 · L232 · L580 · §11-7 | [우리 산술] 출력 06 · 07 |
| 가장 약한 결합의 φ · F_rc 배수 2.05 · 1.71 / 1.47 · 1.34 / 1.05 · 1.04 (선형 80) ↔ 1.04 · 1.03 (로그) | L232 | [우리 산술] 출력 06 · 러너 L384–L398 의 식 (시험이 러너를 직접 불러 결합마다 k_r · F_rc 를 대조) |
| 0.961–1.040 · 0.971–1.030 (반경 2 %) | L231 · L339 · L782 | [우리 산술] 출력 08 |
| 25 · 11.18 → 23.80 · 10.77 → 24.04 · 10.86 · 12.26–13.27 · 24.03–26.01 · 6.55–6.95 · 0.667–0.723 · 0.738–0.784 | L236 · L116 · L560 | [우리 산술] 출력 09 · 10 |
| 0.39–11.9 배 (이미 잰 G-O 침대) | L232 | 면적 방법 §7-1 L101 (개발 자료 · 결과 아님) |
| 19.52 ↔ 22.36 · 64.27 ↔ 68.18 MPa · φ 0.707346 | L397 | 두 창 반례 · 출력 11 · 12 |
| 7.46 배 · 1/2 ↔ 1/4 · 1.0989 배 · 2 배 | L389 · L394 | 두 창 반례 · 출력 17 · 18 |
| φ 1.963 · 3.328 · 합 20.70 ↔ 피크 16.52 µN (25.3 %) · 22.01 ↔ 16.94 (30.0 %) | L388 · L390 | agy 반례 · 출력 19 · 20 |
| +1 ↔ −1 · 0.667 · 0/1 · 2/3 · 1.667 | L357 · L377 · L364 | Codex 반례 · 출력 14 – 16 |
| E4 0.39–0.65 · 0.17–0.29 · 바깥 폭 0.38–0.67 · 0.17–0.30 · E6 의 범위 전부 | L562 · L564 | [우리 산술] 출력 23 · 24 · A_GB 중앙 0.322 µm² = 면적 방법 §7 L112 (빌림) · a_c = E1 |
| 상대 차 0.00023111 | L141 | [우리 산술] 출력 21 |
| 면 사본 8.4 MB (gzip 1.8 MB) · 72 벌 0.60 GB (0.13 GB) · 7–29 초 | L477 · L580 | [우리 확인 · 합성 15,000 면 (결합 10,432) · 유지 둘 · 이 기계 · 파이썬 3.13 – 3.8] |
| 880 종류 (러너의 위 끝) | L580 | [코드 읽기] 러너 L398–L401 (구간 80 × W 값 11) |
| 카드 파일 지문 셋 | L303 | `git ls-tree` (커밋 `d30d637c4`) |

## 4. 산술 · 시험 (표준 라이브러리만 · 서버 · DEM 0)

- 손 예제: `python3 -B scripts/test_req04_weak_boundary.py --examples` → 33 줄 (아래 블록 그대로) · 출력 sha256 `92b7284d919a37a5efd38e2167f4ea357607260cf7b01d9c2401e4d2e38b9950` · Python 3.8.20 · 3.11.18 · 3.12.3 · 3.13.18 에서 바이트 같음 [우리 확인].  입력 = 두 창 반례의 수 · v6 §3-1 (E · ν) · 사상 식 · v6 §9 E1 의 a_c 어림 · 면적 방법 §7 L112.  F0 · DEM 결과는 쓰지 않았다.
- 시험: `python3 -B scripts/test_req04_weak_boundary.py` (= `--selftest` · 모듈의 `--selftest` 도 같은 것을 부른다).

| 커밋 | 3.8 | 3.11 | 3.12 | 3.13 |
|---|---|---|---|---|
| 빨강 ① — v6 규칙을 적힌 그대로 옮긴 바닥 (47 시험) | 실패 14 · 오류 30 · 건너뜀 1 | 실패 15 · 오류 30 | 실패 14 · 오류 30 · 건너뜀 1 | 실패 15 · 오류 30 |
| 모듈 (50 시험) | 통과 49 · 건너뜀 1 | 통과 50 | 통과 49 · 건너뜀 1 | 통과 50 |
| 빨강 ② — 이 문서들과 글자로 맞추는 시험 넷 (55 시험) | 오류 4 · 건너뜀 1 | 오류 4 | 오류 4 · 건너뜀 1 | 오류 4 |
| v7 문서 (57 시험) | 통과 56 · 건너뜀 1 | 통과 57 | 통과 56 · 건너뜀 1 | 통과 57 |

- 건너뜀 1 = 러너를 직접 불러 선형 80 구간을 대조하는 시험 — 러너가 numpy 와 Python 3.10 이상을 요구한다 (3.12 에는 numpy 를 깔지 않았다).  그 판에서도 러너의 식 여섯 줄이 그대로인지는 글자로 본다.
- 변이: 모듈을 한 곳씩 망가뜨린 70 가지 (등호 · 합침 · 표지 · 글자 자릿수 · 구간 상한 · 클램프 · 거부 조건 · 마지막 결합 · 분모 · N/A · GO 조건 여덟 · 해시 · 부호 …) 를 시험이 모두 잡았다 (문서 대조 시험은 빼고 돌림 · 스크립트 = 리포 밖).

```text
01 area quantile 29/290 k=10: v7 0 [qa_eq_min] | v6 function 1 (100*c 28.999999999999996 < 29.0)
02 area quantile k=50, areas 0.9999999999999999 and 1: registered text 1 [qa_eq_max] | 15-digit text 0 [qa_eq_min]
03 v6 map example k=10/50/90: 0 [qa_eq_min] / 0.5 [-] / 0.6 [qa_eq_max]
04 exact shares k=10/50/90: 0 [qa_eq_min] / 0 [qa_eq_min] / 0 [qa_eq_min]
05 30 % of faces but 9 % of area at zero: count p10 0 [-] | area p10 0.4 [qa_eq_max]
06 a_c 0.005-0.35 um: log bins 108, weakest bond phi x1.0401 F x1.0299 | linear 80: phi x2.0485 F x1.7123 | linear bins for the same 2 %: 1725
06 a_c 0.01-0.35 um: log bins 90, weakest bond phi x1.0403 F x1.0301 | linear 80: phi x1.4702 F x1.3351 | linear bins for the same 2 %: 850
06 a_c 0.05-0.25 um: log bins 41, weakest bond phi x1.0400 F x1.0299 | linear 80: phi x1.0506 F x1.0377 | linear bins for the same 2 %: 100
07 log bins at 2 %: 0.0001-0.35 um 207, 0.001-0.35 um 148, 0.02-0.35 um 73, 0.05-0.35 um 50, 0.001-0.499 um 157 | at 1 %: 0.005-0.35 um 214
08 radius within 2 %: phi and G x0.9612-1.0404, F_rc and sigma x0.9707-1.0301
09 comparison (0.25) / main (requested 0.05) phi and sigma ratio: requested 25.0000 11.1803 | linear 80 23.7954 10.7738 | log 24.0376 10.8560
10 comparison / main at the requested radius, then its range inside the log bins: a_c 0.05: phi 25.000 (24.029-26.010) sigma 11.180 (10.853-11.517) | a_c 0.07: phi 12.755 (12.260-13.270) sigma 6.749 (6.552-6.953) | a_c 0.3: phi 0.694 (0.667-0.723) sigma 0.761 (0.738-0.784)
11 radii (1,7) and (5,5): sum a^2 50 and 50 | capacity 19.5203 and 22.3607
12 radii (0.10,0.25) and (0.190394 twice), A_GB 0.322, W 0.11: phi 0.707346 and 0.707346 | sigma_face 64.2710 and 68.1823 MPa (+6.09 %)
13 two bonds, one lost, then both: S3 bonded phi 0.7073 sigma 64.27 | hold_2p5 bonded phi 0.6098 sigma 51.29 | hold_3p0 broken phi 0.0000 sigma 0.00
14 compression P_op 3, t_f -3, F_n -3, A_GB 1: definition +1 | v7 1*3/|-3| = +1 | v6 1*3/(-3) = -1 ;; P_op 3.0, t_f -0.06, F_n -0.012, A_GB 0.3: definition 0.6667 | v7 0.01333*50 = 0.6667
15 S3 3 bonds, 2 lost up to the 2.5 hold, 0 more up to 3.0: interval 0/1 | since S3 2/3
16 F_n/F_rc 0.6 + F_s/F_sc 0.4: B 1, 1/B 1 | normal ratio lambda 1.6667
17 unbonded area share, one orientation (areas 1,1; one bond lost) next to another (area 2): in the row 0.5 | of all faces 0.25 | isotropic |n_z| >= 0.866 holds 0.134 of the faces -> x7.46
18 sum A_bond / sum A_GB, bonded faces only over all faces: 9 % unbonded area x1.0989 | 50 % x2.0000
19 one 0.25 um bond on a small face (W 0.11): A_GB 0.10: phi 1.963, G_face 1.963 W, sigma 165.2 MPa | A_GB 0.059: phi 3.328, G_face 3.328 W, sigma 279.9 MPa
20 two bonds pulled together (W 0.11): 0.10+0.25 um: sum 20.695 uN, peak 16.517 uN, sum is 25.3 % larger | 0.12+0.25 um: sum 22.010 uN, peak 16.936 uN, sum is 30.0 % larger
21 short form 84.1*sqrt(0.25/a)*sqrt(W/0.11): relative difference 2.3111e-04
22 W pairs for 3, 2, 1, 0 unbroken runs of a bed: 3, 1, 0, 0
23 E4 load/F_rc at 3.0 MPa, requested radius: 10 MPa W 0.11 0.39-0.65 | W 0.56 0.17-0.29 ; 100 MPa W 0.11 0.08-0.14 | W 0.56 0.04-0.06 ; 400 MPa W 0.11 0.04-0.06 | W 0.56 0.02-0.03
23 E4 load/F_rc at 3.0 MPa, used radius within 2 %: 10 MPa W 0.11 0.38-0.67 | W 0.56 0.17-0.30 ; 100 MPa W 0.11 0.08-0.14 | W 0.56 0.04-0.06 ; 400 MPa W 0.11 0.04-0.06 | W 0.56 0.02-0.03
23 E4 load/F_rc at 3.0 MPa, comparison arm 0.25 um: W 0.11 0.06
24 E6 10 MPa, requested radius: phi 0.02-0.05 | W 0.11 sigma 5-8 MPa, G 0.003-0.005 J/m2 | W 0.56 sigma 10-17 MPa, G 0.014-0.027 J/m2
24 E6 100 MPa, requested radius: phi 0.19-0.39 | W 0.11 sigma 21-37 MPa, G 0.02-0.04 J/m2 | W 0.56 sigma 49-83 MPa, G 0.11-0.22 J/m2
24 E6 400 MPa, requested radius: phi 0.56-0.88 | W 0.11 sigma 48-67 MPa, G 0.06-0.10 J/m2 | W 0.56 sigma 109-152 MPa, G 0.31-0.49 J/m2
24 E6 10 MPa, used radius within 2 %: phi 0.02-0.05 | W 0.11 sigma 4-8 MPa, G 0.003-0.005 J/m2 | W 0.56 sigma 10-18 MPa, G 0.013-0.028 J/m2
24 E6 100 MPa, used radius within 2 %: phi 0.18-0.41 | W 0.11 sigma 21-38 MPa, G 0.02-0.04 J/m2 | W 0.56 sigma 47-85 MPa, G 0.10-0.23 J/m2
24 E6 400 MPa, used radius within 2 %: phi 0.54-0.91 | W 0.11 sigma 47-69 MPa, G 0.06-0.10 J/m2 | W 0.56 sigma 106-157 MPa, G 0.30-0.51 J/m2
```

## 5. 찾은 것

### 5-1. 두 창 지적 밖에서 찾은 것 (v7 가 적거나 고친 자리)

- (가) 트랙 B 러너의 `write_text(…, newline=…)` 는 Python 3.10 이상에서만 돈다 (러너 L425 · [우리 확인]) — 이 등록의 실행기를 따로 만들 때 실행 기계의 파이썬 판을 먼저 정한다.  러너 파일은 고치지 않는다 (봉인).
- (나) 이 등록의 실행기 (MDR 압밀 → 결합 → 재가압) 는 리포에 없다 — 로그 구간은 그 실행기가 참고 모듈을 부를 때 비로소 쓰인다 (L233).
- (다) 지금 면적 도구에는 면 넓이의 아래 문턱이 없어, 수 기준 몫 · 분위가 아주 작은 면의 수에 기댄다 → 한계로 적음 (L783).
- (라) v6 §6-3-3 (마) 와 원자료 줄의 분모도 '안쪽 면 전체' 였다 → 같은 묶음에서 줄마다 분모로 맞춤 (L356 · L368).
- (마) v6 G-S4-6 의 '유효 결합 0 = N/A' 를 방위 줄에 쓰면 가장 약한 구간이 지워진다 (C-P203) → 런 전체에만 쓴다고 적음 (L459).
- (바) `n_break_S4` 라는 이름이 v6 에서 구간 · 누적 두 뜻으로 쓰였다 → `n_break_S4_interval` · `n_break_cum_since_S3` 로 나누고 `n_break_S4` 는 런 요약표의 런 전체 수로만 남김 (L437).

### 5-2. v7 가 만든 한계 · 걸리는 점 (두 창 질문 후보)

- (가) 구간 눈금이 침대마다 다르다 (L612) — 같은 요청 반경이 침대마다 2 % 안의 다른 계수 반경을 받는다 (두 침대 사이는 4 % 까지) · 침대에서 가장 작은 반경은 늘 위쪽으로 많아야 2 % 옮겨 간다.
- (나) `normal_only` 침대의 주 산출을 넘기는 것은 두 문안이 다른 자리다 (L611 · §11-7 Q3).
- (다) 넘김 파일이 커졌다 (L477) · 한정 문장을 줄마다 적기 때문이기도 하다.
- (라) F0-5 에 글자 대조 하나를 더했다 (L527) — F0 의 숫자 기준은 그대로다.
- (마) 참고 모듈은 목록이 맞는지는 모른다 (L784).

### 5-3. 쓰는 중 스스로 고친 것 (커밋 전 · 이 판)

- 넓이 분위의 손 예제에 '같은 입력의 p50 · p90 이 파이썬 판에 따라 갈렸다' 고 적었다 → 갈린 것은 agy 의 다른 두 반례 (k = 50 · 90) 다.
- 분위를 정확한 분수 (Σ a² / A_GB) 로 묶었다 → 사본에 적히는 글자로 묶게 바꿈 (사본의 세 열과 넓이만으로 같은 분위가 나오게 · 시험 추가).
- 변이 확인을 문서 대조 시험이 든 채로 돌려 모든 변이가 '잡힘' 으로 보였다 → 그 시험을 빼고 다시 돌림 (70 / 70).
- E6 의 바깥 범위를 한 자리 반올림한 값에서 다시 반올림해 69 를 70 으로 적을 뻔했다 → 출력이 끝 자릿수로 한 번만 반올림하게 고침 (C-P202 와 같은 실수).

### 5-4. 낱말 · 표지 셈 (v7 · 이 커밋)

| 낱말 | 수 (줄) | v7 가 새로 쓰거나 고친 줄 | 성격 |
|---|---|---|---|
| 버팀 | 7 (7) | 0 | v6 의 이름 바꿈 · 철회 인용 · §14-2 역사 표 그대로 — v7 가 새로 쓰거나 고친 줄에는 없다 |
| 여유 | 24 (22) | 3 | v5 낱말 인용 · agy 원문 낱말 · 역사 줄 — v7 가 고친 줄의 셋 = §0-1 안내 줄 (그 판의 뜻) · D3 줄의 v5 낱말 인용 · §11-7 의 agy 원문 낱말 인용 |
| 안전 | 9 (9) | 0 | '…율 아님' 과 쓰지 않는 결론 낱말 목록 (v6 그대로) — v7 가 새로 쓰거나 고친 줄에는 없다 |
| 열리기 | 0 (0) | 0 | 없음 |

- 'H' 표지 (v4 고침 번호) 셈 — 출현 수 / 든 줄 수: H4 = v4 18 / 14 · v5 19 / 14 · v6 19 / 14 · v7 20 / 15 · H13 = 18 / 17 · 18 / 17 · 14 / 13 · v7 16 / 14.  다른 번호는 네 판에서 두 셈 모두 같다.  v7 에서 늘어난 것은 표지가 아니라 L819 가 H4 · H13 을 이름으로 든 글자다 [우리 확인].
- 12-21 요청서의 'H1–H13 표지 셈 = 같음 · H13 만 18 → 14' 는 출현 수로는 틀리고 (H4 18 → 19 → 19) 줄 수로는 맞다 (H13 만 17 → 17 → 13) — `R4V6C-P301`.

## 6. 결정 밖에서 v7 가 고른 것 (권고 · 1저자 · 두 창 확인 전)

- O19 정본 수치 = 무손실 글자 · O20 면마다 한 줄 + 목록 칸 · O21 `normal_only` 는 표지 달고 넘김 · O22 로그 구간의 세부 (L609 – L612).
- 구간 값의 유효 숫자 12 자리 · `phi_area_total_cap1` 열 · 런 요약표의 반경 열 여섯과 `bond_list_sha256` · 사본의 34 열과 그 차례 · N/A 사유 이름 넷 (`no_face_in_bin` · `no_bonded_face_in_bin` · `bonded_only_row` · `boundary_row`).
- GO 라고 적혀 있어도 §7-4 의 조건과 어긋나는 칸이 있으면 사본을 만들지 않는다 (거부 규칙 · §7-5) — 기하 사유의 S4 증가분이 0 이 아닐 때도 같다 (v5 의 '구현 결함 표지 → 1저자' 를 셈에 옮긴 것).

## 7. 연 것 · 열지 않은 것

- 연 것: 지시서 · 두 창 대조표 · 두 판정문과 증거 폴더 둘 · v6 · v6 지도 (전체) · v6 두 창 요청서 (머리 – §4) · 정정 기록 (전체) · 정의 문서 · 목적 문서 · 면적 방법 (§1 – §3 · §7) · 원장 (`R4V6C-*` · `R4V6A-*` · 남은 여섯 · 읽기만) · 진행 기록의 12-22 줄 넷 · 러너 (L1–L110 · L340–L480 · L870–L1010) · 사상 (L1–L240) · `scripts/req04_area_ratio.py` (일부) · 이웃 시험 둘의 머리 · 등재표의 이웃 줄 · 게이트 스크립트 머리 (읽기만) · 문헌 가지 카드 셋의 인용 줄 (`git show`) · v4 · v5 (표지 셈만).
- 열지 않은 것 (지시서 · 검색 · git 이력에서도): `docs/data/req03_trackb_pellet_20261207/` · 12-09 재실행의 대조 수 파일 · 순서 추정 문서 · 요청 3 현황의 결과 행 · 판정 JSON · Wave 1 회수 폴더 · `docs/data` · `docs/reviews` 재귀 검색.  서버 접속 · 잡 · DEM 실행 0.  `scripts/check_all.sh` · 금지 문구 훑기는 돌리지 않았고 고치지도 않았다.

## 8. 본 세션 몫 (이 커밋들은 원장 · 진행 기록 · CLAUDE.md · 게이트를 바꾸지 않음)

- 원장 제안: `R4V6C-P101`–`P107` · `P201`–`P203` · `P301` · `P302` · `R4V6A-P101`–`P104` · `P201`–`P203` · `P301` → claimed_fixed (반입 커밋 · 자리 = §1-1) · `R04VC-P106` · `R04VA-P102` · `R04VA-P202` · `PA4-05` · `PA4-07` → claimed_fixed 를 v7 로 옮김 (§1-2) · `R04PC-P101` = open 그대로 (봉인 때) · `SELF-255` = 1저자 12-22 *"문장 맞음"* 으로 닫을 수 있음 (대조표 §4 Q5) · 새 한계 후보 (P3): 수 기준 값이 아주 작은 면의 수에 기댐 (§5-1 (다)).
- 등재: `docs/reviews/selftest_inventory.tsv` 에 두 줄 — `scripts/req04_weak_boundary.py` · `scripts/test_req04_weak_boundary.py` (둘 다 `--selftest` · 등급 fast · 1 초 안팎 · 표준 라이브러리만 · numpy 가 있으면 러너 대조까지).
- 두 창 좁은 재확인 질문 후보 (셋):
  - C1 — 넘김 사본만으로 표의 모든 분포 칸이 다시 나오는가 · HOLD 칸의 정보가 어디로든 새지 않는가 (§6-3-6 · §7-3 · §7-5 · 모듈 `handover_copies` · `read_face_copy`).
  - C2 — 로그 구간 규칙이 모든 결합에서 2 % 를 지키고 어떤 기계에서도 같은 글자를 내는가 · 거부 사유 넷이 빠짐없는가 (§5 · 모듈 `log_radius_bins`).
  - C3 — W 점검의 처분 차례 (§7-4 G-S4-4) · `normal_only` 의 한정 · 부호와 두 짝의 손 예제가 맞는가.
- 대조표 §5 의 리뷰어 쪽 요청 둘 (agy = 돌린 파이썬 판 표기 · Codex = `--no-lazy-fetch` 없는 명령) 은 그 요청서에 넣는다.
