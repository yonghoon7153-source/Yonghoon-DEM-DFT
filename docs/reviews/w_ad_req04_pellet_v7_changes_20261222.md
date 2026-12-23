# W_ad 요청문_04 ③ 펠릿 등록 초안 v7 · v7.1 · v7.2 — 지도 (지적 → v7 줄 → 시험 · 두 창 문안이 다른 곳 · 줄 지도 · 새 숫자 · 산술)

> 몫: 이 지도는 v7 (보이드 연속체가 방전 중 '어느 입계부터 손상되나' 를 답하도록 제작압별 약한 입계 분포를 입계 강도 입력으로 넘기는 등록) 의 바뀐 곳을 찾게 하는 색인이다.  계산 결과 · 판정 없음.

> 짝 = `docs/reviews/w_ad_req04_pellet_prereg_draft_v7_20261222.md` (이하 v7 · 지금 글 = v7.2 · 1094 줄 · sha256 `cb827dd4e28f51dcde3ece727e6dba362db83644fa374bfc80d9a26f22719661` · 두 창이 본 v7.1 = 커밋 `8f36c9efc` · 1069 줄 · sha256 `4c1f8388fd28696d433c283d42bf939d4e357fa493e85fc5ffa3029db80e0dde` · PA71 고침 직후의 글 = 커밋 `ca37a19f8` · 1068 줄 · sha256 `9c694c8bd9864a9625c10c24b0f9f024c9fe3149c2058e46b9a02d9822be5bca` · 내부 공격 검토가 본 v7.1 = 커밋 `7d24b0bbc` · 1057 줄 · sha256 `2781590721f77fadd63b67cbb2c3c607a5919339f7be63a9f6ae6e3c4be7f4d1` · 두 창이 본 v7 = 커밋 `a70064b38` · 1027 줄 · sha256 `055119a729c525f6a58e378dee38520054d80a0853f08eaaffe6dc51a06a9a35`) · 참고 모듈 `scripts/req04_weak_boundary.py` · 시험 `scripts/test_req04_weak_boundary.py` · 바탕 = v6 `docs/reviews/w_ad_req04_pellet_prereg_draft_v6_20261221.md` (지금 트리 = 반입 `8005a515f` + §11-6 머리 줄 끝 비준 표지 · 836 줄 · sha256 `6fd30783887a4834c8f6a6dc4570726366297021ce6a86da3ca1abcd78f06a28` · 바이트 그대로 둔다).  줄 번호 = v7.2 글 (이 커밋 · §1–§12 의 번호도 옮겨 적었다 · 옮긴 만큼 = §10-2 · §11-2 · §12 · §13-2) · v6 는 지금 트리.  §1–§9 는 v7 때의 기록이고 v7.1 · v7.2 에서 달라진 곳은 [v7.1] · [v7.2] 로 적었다 · v7.1 의 표 = §10 – §12 · v7.2 의 표 = §13.  개발 자료 · 결과 0 건 · 봉인 · 반박 · F0 · 실행 승인이 아니다.
> 만든 법 = v6 의 줄마다 네 연산 (R = 줄 통째 바꿈 · S = 줄 안 낱말 바꿈 · B / A = 그 줄 앞 / 뒤에 줄 넣기) 을 리포 밖 스크립트로 적용했다 — R 은 옛 줄 앞머리를, S 는 옛 낱말이 그 줄에 꼭 한 번 있는지를 먼저 확인하고 어긋나면 멈춘다.  R 26 줄 · S 55 줄 (치환 83) · 넣은 덩어리 19 (줄 191) · v6 836 줄 → v7 1027 줄 (→ v7.1 1057 줄 = §10-2 → PA71 고침 뒤 1068 줄 = §11-2 → 1069 줄 = §12 → v7.2 1094 줄 = §13).  연산 전부 = §1-5.
> 결정 = 1저자 12-22 *"권고대로 진행"* (대조표 `docs/reviews/rebuttal_compare_req04pv6_20261222.md` §4 Q1–Q4) · *"문장 맞음"* (v6 머리 '몫' 문장 · L6 · L37 에 글자 그대로) · *"펠릿 셋 권고대로"* (§11-7 Q1–Q3) — 본 세션 지시서와 전언이 전한 말 · 진행 기록 줄 = 이 트리에서 [미확인].

---

## 1. 지적 → v7 자리 → 시험

C-Pnnn = 원장 `R4V6C-Pnnn` (Codex) · A-Pnnn = 원장 `R4V6A-Pnnn` (agy · Antigravity 판정 · Codex verified 아님).  시험 이름 = `scripts/test_req04_weak_boundary.py` 의 함수 · '출력 NN' = §4 의 손 예제 줄.  이 표는 닫힘 판정이 아니다 — 두 창 좁은 재확인과 원장이 정한다.

### 1-1. 새 지적 스물

| 원장 | 등급 | v7 줄 (주 자리 먼저) | 무엇을 고쳤나 | 시험 · 손 예제 |
|---|---|---|---|---|
| `R4V6C-P101` | P1 | L399 (§6-3-6) · L389 · L391 · L496 (§7-4) · §7-5 L498 | 결합마다 반지름 · F_rc 를 남기는 면 표 + 결합 표 · 마지막 생존 결합이 끊긴 면만 '결합 없음' | `test_C101_radii_1_7_and_5_5_are_different_faces` · `test_C101_only_the_last_bond_makes_a_face_unbonded` · `test_C101_shortened_bond_list_or_edited_value_is_refused` · `test_PA10_every_column_of_every_file_is_what_the_text_says` · 출력 11 · 13 |
| `R4V6C-P102` | P1 | §7-5 L498 – L535 · L427 (§7-2) · L490 (§7-4) · L454 | GO 인 런 × 유지마다 파일 한 벌 · 다른 유지의 판독 없음 · 두 근거 열 · 한정 문장 · 그 사본의 해시 | `test_C102_only_GO_states_get_a_file` · `test_PA13_C102_nothing_of_the_other_state_is_in_the_copy` · `test_hash_is_the_hash_of_that_very_copy` |
| `R4V6C-P103` | P1 | L397 · L398 (§6-3-6) · L663 · L667 (§11) | 같은 값의 넓이를 합치고 정수로 비교 · 표지는 합친 묶음에 · 정본 글자 | `test_C103_29_of_290_is_ten_percent` · `test_C103_fifteen_digit_copy_changes_the_answer` · `test_C103_A102_flag_belongs_to_the_merged_value` · `test_C103_an_area_keeps_its_digits_through_the_file` · 출력 01 – 03 |
| `R4V6C-P104` | P1 | L489 (§7-4 G-S4-4) · L442 (§7-3) · L665 · L669 | 짝은 있는데 법선을 못 견주면 그 칸 N/A (`wcheck_normal_na`) · `normal_only` 는 법선 통과가 전제 · 넘은 것은 숨기지 않음 · 비유한 = 중지 | `test_C104_normal_only_needs_a_normal_that_was_compared` · `test_C104_a_pair_is_compared_component_by_component` · `test_G4_C104_no_normal_to_compare` |
| `R4V6C-P105` | P1 | L359 (§6-3-3 (바)) | 환산 = 양의 집중값 × P_op / \|t_f\| (압축에서도 +) | `test_C105_compression_keeps_its_sign` · 출력 14 |
| `R4V6C-P106` | P1 | L379 (§6-3-5 틀) · L360 (사) · L331 (§6-3-1) · L439 · L442 · L448 (§7-3) | 구간 파단 / 구간 진입 생존 과 누적 파단 / S3 결합 을 두 짝으로 | `test_C106_interval_and_cumulative_are_two_pairs` · `test_C106_counts_belong_to_the_row` · 출력 15 |
| `R4V6C-P107` | P1 | L233 · L238 (§5) · L341 (§6-3-2) · L118 (§1) · L618 | 비 · 넓이 · 강도를 계수 반경으로 · (0.25/a_c)² 는 구간 오차가 없을 때의 식 | `test_C107_ratio_uses_the_radius_that_was_calculated_with` · `test_C107_phi_and_strength_use_the_same_radius_as_the_coefficients` · `test_linear80_is_the_runner_rule` · 출력 09 · 10 |
| `R4V6C-P201` | P2 | L366 (표지) · L355 (나) · L379 | '1/B ≤ 1 · 법선 λ 는 따로' · '집중 1' = 같은 숫자의 참조값 | 출력 16 (글) |
| `R4V6C-P202` | P2 | L143 (§3-1) · L620 · L622 (§9) | '약 2.3 × 10⁻⁴' · 끝에서 한 번만 반올림 (0.39 · 0.17 · 21) | 출력 21 · 23 · 24 |
| `R4V6C-P203` | P2 | L396 · L391 (§6-3-6) · L491 (§7-4) · L664 | 결합이 다 끊긴 방위 줄도 0 을 남김 · 결합 없는 면 몫의 분모 = 그 줄 | `test_C203_zero_stays_zero_where_no_bond_is_left` · `test_C203_A103_unbonded_share_is_of_the_row_it_stands_in` · 출력 17 |
| `R4V6C-P301` | P3 | L890 (§13) · 이 지도 §5-4 | 표지 셈을 출현 수와 줄 수로 나눠 적음 | 글 (셈 = §5-4) |
| `R4V6C-P302` | P3 | L828 (§12) · L489 | 0 회의 조건 = 무파단 런이 둘 미만 · 비교 팔은 처음부터 짝 없음 | `test_C302_no_pair_is_not_the_same_as_no_comparison` · 출력 22 |
| `R4V6A-P101` | P1 | L446 · L448 – L451 (§7-3) · L490 · L491 (§7-4) · L402 (§6-3-6) | 빠졌던 열 10 개 · 주 넘김과 보고 전용을 나눈 G-S4-5 · 주 산출 문장 틀을 필수로 | `test_A101_every_required_column_and_the_sentence` · `test_column_lists_are_the_module_lists` · `test_nothing_is_dropped_without_a_reason` |
| `R4V6A-P102` | P1 | L397 · L450 · L663 | 본문 = 셈 (모듈) · 같은 값 합침 · `qa_flags` 정의 | `test_A102_exact_shares_at_k10_k50_k90` · `test_A102_face_order_does_not_matter` · `test_A102_order_and_names_of_faces_do_not_matter` · 출력 04 |
| `R4V6A-P103` | P1 | L399 · L391 · L396 (§6-3-6) · L358 (마) · L200 (§4-1) · L512 | 줄마다 분모 · 결합 있는 면 행의 분모 · 요청 · 계수 반경 두 칸 + σ_face 칸 | `test_A103_same_phi_different_strength` · `test_A103_bonded_row_has_its_own_area` · 출력 12 · 17 · 18 |
| `R4V6A-P104` | P1 | L231 · L233 · L234 · L236 (§5) · L488 (§7-4) · L568 (§8-1) · L666 · L670 | 위쪽 (≥ min(R_i, R_j)) 도 이름 붙여 거부 · 로그 간격 · 끌어 옮김 0 · 사상에 넘기는 R · 밀도 | `test_Q3_weakest_bond_two_rules_side_by_side` · `test_A104_clamp_moves_weak_bonds_only_in_the_old_rule` · `test_A104_bad_radius_is_refused_by_name` · `test_A104_grown_radius_changes_nothing_when_mass_is_kept` · `test_log_rule_bound_holds_for_every_bond` · 출력 06 – 08 |
| `R4V6A-P201` | P2 | L390 · L392 (§6-3-6) · L844 (§12) | 자르지 않은 값 + 절삭판 열 · 용량 합의 한정 | `test_A201_phi_above_one_is_not_cut` · `test_A201_cut_at_one_is_a_side_column` · 출력 19 · 20 |
| `R4V6A-P202` | P2 | L489 · L231 · L842 · L843 (§12) · L585 (§8-2) · L669 | `normal_only` 의 한정 · 10 MPa 에서 점검 0 회 가능 · 결합 목록 해시 | `test_A202_three_W_runs_share_one_bond_list` · 나머지는 글 |
| `R4V6A-P203` | P2 | L282 (§5-1 표) · L274 | 줄일 후보 ①–⑥ 마다 남길 것 (Codex C3 표와 합침) | 글 |
| `R4V6A-P301` | P3 | L444 · L451 (§7-3) · L622 (§9) · L305 (§6-2) | 가리킴 고침 · S3 행 고정값 · W 0.56 의 G_face · 카드 셋의 파일 지문 | `test_A301_S3_rows_have_fixed_cells` · 출력 24 |

### 1-2. 남아 있던 여섯

| 원장 | 등급 | 남은 칸 (12-22 재확인) | v7 줄 | 시험 |
|---|---|---|---|---|
| `R04VC-P106` | P1 | 법선만 못 견준 짝 (= `R4V6C-P104`) | L489 (§7-4 G-S4-4) | `test_C104_normal_only_needs_a_normal_that_was_compared` |
| `PA4-07` | P2 | 같음 | L489 · L442 (§7-3 값 목록) | 같음 |
| `R04VA-P102` | P1 | 새 넘김 표에 뺀 것 열이 없음 (= `R4V6A-P101`) | L448 (§7-3) · L491 (§7-4) · 표지 = L366 | `test_A101_every_required_column_and_the_sentence` |
| `PA4-05` | P1 | 같은 열 (사유 전부 · 출처 우선) | L448 · L491 | 같음 + `test_G6_exclusions_and_survivors` (출처 사유가 있으면 그 칸 HOLD) |
| `R04VA-P202` | P2 | 새 넘김 표에 ρ 등급 열이 없음 | L448 · L495 (§7-4) | `test_A101_every_required_column_and_the_sentence` |
| `R04PC-P101` | P1 | 감쇠 · 제하 창 · 단계 상한 = 봉인 전 필수 | L868 (§13 표) — **봉인을 기다린다**: 값은 §8-1 에 있지만 1저자가 날짜와 말로 고정하기 전에는 닫힘이 아니다 | — |

### 1-3. 1저자 12-22 Q1–Q4 → v7 자리

| 대조표 Q | v7 자리 | 값 |
|---|---|---|
| Q1 면 목록 · 넘김 사본 | L399 · L448 · L490 · L491 · L498 – L535 · L668 | 바뀜 (넘김 꼴) |
| Q2 정확한 넓이 분위 | L397 · L398 · L663 · L667 | 바뀜 (셈 규칙) |
| Q3 (나) 로그 간격 · 2 % · a_c ≥ R 거부 | L231 – L236 · L341 · L488 · L568 · L584 · L666 · L670 | **값 바뀜** (계수 반경) |
| Q4 나머지 문장 | L359 · L360 · L366 · L379 · L489 · L620 · L622 · L828 | 부호 · 분모 |

- 바꾸지 않은 것: v6 §11-6 Q1–Q4 (런 40 = 27 + 9 + 3 + 1 · 팔 · 시드 규칙 · 반지름 규칙의 뜻 · 줄일 후보 처분) · W 셋 · E · ν · 결합 법칙 · 파단 기준 · S4 정착 (ㄱ)–(ㄹ) · 0.5 % 점검선 · F0 의 숫자 · 방위 구간 숫자 · 수 기준 분위법.

### 1-4. 두 창 문안이 다른 곳

v7 L772 (§11-7) 의 둘째 표가 일곱 곳을 두 문안 그대로 적고 권고를 달았다 — 정본 수치의 글자 · 면 강도를 되살리는 길 · 결합 없는 면 몫의 분모 · `normal_only` · 끊긴 결합의 표지 · 반경 오차 상한 · E4 · E6 의 끝자리.  1저자 몫이던 같은 절의 Q1–Q3 은 12-22 *"펠릿 셋 권고대로"* 로 정해졌다.

### 1-5. 연산 전부 (v6 줄 → v7 줄)

- R (줄 통째 · 26 줄): L1→L1 · L3→L3 · L5→L5 · L212→L231 · L307→L341 · L332→L366 · L345→L379 · L356→L390 · L357→L391 · L361→L395 · L362→L397 · L363→L399 · L366→L402 · L410→L446 · L412→L448 · L419→L488 · L421→L490 · L426→L495 · L427→L496 · L504→L622 · L524→L643 · L526→L645 · L544→L663 · L545→L664 · L547→L666 · L669→L828.
- S (줄 안 낱말 · 55 줄 · 치환 83 · 괄호 = 그 줄의 치환 수): L6→L6 (1) · L30→L37 (1) · L44→L63 (1) · L71→L90 (1) · L77→L96 (2) · L99→L118 (2) · L124→L143 (2) · L125→L144 (1) · L159→L178 (1) · L181→L200 (1) · L185→L204 (1) · L213→L232 (1) · L215→L238 (2) · L217→L240 (1) · L218→L241 (1) · L227→L250 (1) · L251→L274 (1) · L266→L300 (1) · L271→L305 (1) · L297→L331 (1) · L305→L339 (1) · L315→L349 (2) · L321→L355 (1) · L324→L358 (1) · L325→L359 (1) · L326→L360 (2) · L336→L370 (2) · L341→L375 (1) · L355→L389 (1) · L358→L392 (2) · L359→L393 (1) · L391→L427 (2) · L403→L439 (2) · L406→L442 (5) · L408→L444 (1) · L415→L454 (1) · L417→L486 (1) · L418→L487 (1) · L420→L489 (7) · L422→L491 (4) · L423→L492 (1) · L431→L548 (2) · L463→L581 (1) · L466→L584 (2) · L467→L585 (1) · L469→L587 (1) · L500→L618 (2) · L502→L620 (1) · L506→L624 (1) · L546→L665 (2) · L642→L767 (1) · L644→L769 (2) · L685→L856 (1) · L707→L895 (1) · L711→L902 (1).
- 넣은 덩어리 (19 · 191 줄): v6 L7 앞 → v7 L9–L13 · v6 L32 앞 → v7 L39–L50 · v6 L213 뒤 → v7 L233–L236 · v6 L257 뒤 → v7 L281–L291 · v6 L361 뒤 → v7 L396–L396 · v6 L362 뒤 → v7 L398–L398 · v6 L412 뒤 → v7 L449–L451 · v6 L415 뒤 → v7 L455–L483 · v6 L427 뒤 → v7 L497–L544 · v6 L450 뒤 → v7 L568–L568 · v6 L519 뒤 → v7 L638–L638 · v6 L547 뒤 → v7 L667–L672 · v6 L645 뒤 → v7 L771–L803 · v6 L682 뒤 → v7 L842–L847 · v6 L695 뒤 → v7 L867–L877 · v6 L702 뒤 → v7 L885–L885 · v6 L704 뒤 → v7 L890–L890 · v6 L711 앞 → v7 L901–L901 · v6 L718 앞 → v7 L951–L974.
- 나머지 755 줄은 v6 와 글자 같다 [우리 확인 · 스크립트 · v7 때 · v7.1 이 고친 줄 = §10-2 · §11-2].

## 2. 값 바꾼 곳 ↔ 안 바꾼 것

| 무엇 | v6 | v7 | 자리 |
|---|---|---|---|
| 결합 계수의 반지름 | 러너의 선형 80 구간 (끌어 옮김 포함 · 등록에 숫자 없음) | 로그 간격 · 상대 오차 2 % 이하 · 끌어 옮김 0 | L233 · L568 |
| 넓이 가중 분위 | 본문 = 합침 · 지도 함수 = 안 합침 · 부동소수 비교 | 합침 · 정수 비교 · 표지 정의 | L397 |
| 면 목록 · 넘김 | 런마다 24 열 한 파일 (세 상태) | 안: 면 표 + 결합 표 · 밖: 판정 목록 하나 + GO 인 런 × 유지마다 면 사본 (39 열) · 표 (16 행 · 70 열) · 결과 문장 (8 줄) | L399 · L498 |
| 판정 (GO · HOLD · N/A) 과 사유 | 사람이 적는 표지 | 모듈이 잰 값에서 셈 · 72 칸 모두 한 줄 · 사유 전부 [PA7-01 · 03] · 사유마다의 수는 안의 목록에만 [v7.1] | L455 · L456 · L500 |
| W 점검의 통과 | 나머지 짝이 통과하면 그 침대 | 그 런이 든 짝이 통과한 런만 · 비교 팔은 주 팔의 `fail` · `wcheck_tech_hold` 를 따름 [PA7-04] | L489 · L665 |
| 결과 문장 | 틀 (행 · 가중을 고르게 둠) | 두 행 · 두 가중을 다 적고 모듈이 씀 [PA7-02] | L402 |
| 빠진 면 · 단위 아닌 법선 | 보지 않음 | 칸이 닫히지 않으면 HOLD · 거부 [PA7-07 · 08] · 면 원목록의 수 · 지문과도 견줌 [v7.1] | L399 |
| 결합 없는 면 몫의 분모 | S3 안쪽 면 전체 | 그 줄의 S3 안쪽 면 | L391 |
| (바) 환산 | × P_op / t_f | × P_op / \|t_f\| | L359 |
| 파단 수의 문장 | 누적 / 구간 진입 (섞임) | 구간 / 구간 진입 · 누적 / S3 | L379 |
| 예상 E4 · E6 | 중간 반올림 (0.40 · 0.18 · 22) | 끝에서 한 번 (0.39 · 0.17 · 21) + 구간 폭 [추정] | L620 · L622 |

- 손상이 나오게 (또는 안 나오게) 고른 값은 없다 — 2 % 는 실제 a_c 범위를 모르는 채 1저자가 정했고 (12-22), F0-4 에서 범위를 본 뒤 바꾸지 않는다 (L584).

## 3. v7 의 새 숫자 · 출처

| 숫자 | v7 자리 | 출처 |
|---|---|---|
| 구간 수 41 · 90 · 108 (2 %) · 214 (1 %) · 207 (0.0001–0.35 µm) · 선형 100 · 850 · 1725 | L233 · L234 · L638 · §11-7 | [우리 산술] 출력 06 · 07 |
| 가장 약한 결합의 φ · F_rc 배수 2.05 · 1.71 / 1.47 · 1.34 / 1.05 · 1.04 (선형 80) ↔ 1.04 · 1.03 (로그) | L234 | [우리 산술] 출력 06 · 러너 L384–L398 의 식 (시험이 러너를 직접 불러 결합마다 k_r · F_rc 를 대조) |
| 0.9611–1.0404 · 0.9707–1.0302 (반경 2 % · 끝값은 바깥쪽 반올림) · 1.040295 | L233 · L341 · L845 | [우리 산술] 출력 08 |
| 25 · 11.18 → 23.80 · 10.77 → 24.04 · 10.86 · 12.25–13.28 · 24.02–26.01 · 6.55–6.96 · 0.667–0.723 · 0.738–0.784 | L238 · L118 · L618 | [우리 산술] 출력 09 · 10 |
| 0.39–11.9 배 (이미 잰 G-O 침대) | L234 | 면적 방법 §7-1 L101 (개발 자료 · 결과 아님) |
| 19.52 ↔ 22.36 · 64.27 ↔ 68.18 MPa · φ 0.707346 | L399 | 두 창 반례 · 출력 11 · 12 |
| 7.46 배 · 1/2 ↔ 1/4 · 1.0989 배 · 2 배 | L391 · L396 | 두 창 반례 · 출력 17 · 18 |
| φ 1.963 · 3.328 · 합 20.70 ↔ 피크 16.52 µN (25.3 %) · 22.01 ↔ 16.94 (30.0 %) | L390 · L392 | agy 반례 · 출력 19 · 20 |
| +1 ↔ −1 · 0.667 · 0/1 · 2/3 · 1.667 | L359 · L379 · L366 | Codex 반례 · 출력 14 – 16 |
| E4 0.39–0.65 · 0.17–0.29 · 바깥 폭 0.38–0.67 · 0.17–0.30 · E6 의 범위 전부 | L620 · L622 | [우리 산술] 출력 23 · 24 · A_GB 중앙 0.322 µm² = 면적 방법 §7 L112 (빌림) · a_c = E1 |
| 상대 차 0.00023111 | L143 | [우리 산술] 출력 21 |
| 면 사본 13.5 MB (gzip 1.9 MB) · 72 벌 0.98 GB (0.14 GB) · 여덟 칸에 32–76 초 (파이썬 3.8 – 3.14 · 다른 계산과 함께 돌린 것까지) [v7.1 · v7 = 10.7 MB · 0.77 GB · 29–37 초] | L534 · L638 | [우리 확인 · 합성 침대 하나 (2,112 점 · 면 15,878 · 결합 10,432)] `docs/reviews/w_ad_req04_pellet_v7_preattack_20261222/after_fix/full_size_bed.py` · 출력 `docs/reviews/w_ad_req04_pellet_v7_preattack_20261222/after_fix/full_size_bed.txt` (v7) · v7.1 = `docs/reviews/w_ad_req04_pellet_v71_checks_20261222/full_size_bed_v71.py` · `docs/reviews/w_ad_req04_pellet_v71_checks_20261222/full_size_bed_v71.txt` |
| 칸 닫힘 3 × 10⁻¹⁵ 이하 (안쪽 2.7 × 10⁻¹⁵ · 경계 칸 x · y 2.6 × 10⁻¹⁵) · \|n\|² − 1 ≤ 4.4 × 10⁻¹⁶ · 가장 작은 면의 몫 1.4 × 10⁻¹¹ | L399 · L672 | 같은 스크립트 (합성 침대 셋 · 면 47,541 · 크기가 같은 무작위 점이라 실제 침대가 아니다) |
| φ p10 0 → 0.390 · σ_face 중앙 0 ↔ 51.3 MPa · φ p10 0 ↔ 0.61 · 0.894 | L399 · L402 | [우리 산술] 출력 26 · 28 · 29 |
| 끝자리가 다른 면 39–59 % | L398 | 사전 공격 `a11_lastdigit.py` (합성 20,000 면) · 우리 트리에서 같은 출력 |
| 880 종류 (러너의 위 끝) | L638 | [코드 읽기] 러너 L398–L401 (구간 80 × W 값 11) |
| 카드 파일 지문 셋 | L305 | `git ls-tree` (커밋 `d30d637c4`) |

## 4. 산술 · 시험 (표준 라이브러리만 · 서버 · DEM 0)

- 손 예제: `python3 -B scripts/test_req04_weak_boundary.py --examples` → 50 줄 (아래 블록 그대로) · 출력 sha256 `f45108a7f9b39cdbeea3f62c1f111282ea928c14f9ea19cb2b29a147db531255` · Python 3.8.20 · 3.11.18 · 3.12.3 · 3.13.18 · 3.14.6 에서 바이트 같음 [우리 확인] · 25 – 29 = 사전 공격의 반례 · 30 – 36 = v7 두 창의 반례 [v7.1] · 37 – 39 = v7.1 두 창의 반례 [v7.2] (v7.1 의 출력 = 46 줄 · `cbc844f140cd9dbbee4f4cf83c8db6930bf38af50030f5d8dc56dd1c36bc0302` · 달라진 옛 줄 = 31 하나 — 한 성분은 결합 전부에 있거나 하나도 없다) (v7 의 출력 = 39 줄 · `57fe6b1df6b131ab12938bf59cfce740bd38a5ae075b02eb6cf1539f43b421f6` · 달라진 옛 줄 = 26 의 문장 하나).  입력 = 두 창 반례의 수 · v6 §3-1 (E · ν) · 사상 식 · v6 §9 E1 의 a_c 어림 · 면적 방법 §7 L112.  F0 · DEM 결과는 쓰지 않았다.
- 시험: `python3 -B scripts/test_req04_weak_boundary.py` (= `--selftest` · 모듈의 `--selftest` 도 같은 것을 부른다).

| 커밋 | 3.8 | 3.11 | 3.12 | 3.13 |
|---|---|---|---|---|
| 두 창 고침 — 빨강 ① (47 시험) | 실패 14 · 오류 30 · 건너뜀 1 | 실패 15 · 오류 30 | 실패 14 · 오류 30 · 건너뜀 1 | 실패 15 · 오류 30 |
| 두 창 고침 — v7 문서까지 (57 시험) | 통과 56 · 건너뜀 1 | 통과 57 | 통과 56 · 건너뜀 1 | 통과 57 |
| 사전 공격 고침 — 빨강 (101 시험 · 옛 모듈 · 옛 글) | 실패 15 · 오류 62 · 건너뜀 1 | 실패 15 · 오류 62 | 실패 15 · 오류 62 · 건너뜀 1 | 실패 15 · 오류 62 |
| 사전 공격 고침 — 모듈 (글과 견주는 시험만 빨강) | 실패 10 · 건너뜀 1 | 실패 10 | 실패 10 · 건너뜀 1 | 실패 10 |
| 사전 공격 고침 — 이 문서까지 | 통과 100 · 건너뜀 1 | 통과 101 | 통과 100 · 건너뜀 1 | 통과 101 |
| v7.1 — 빨강 (125 시험 · v7 모듈 · v7 글 · 커밋 `66a119712` · 3.14.6 = 3.13 과 같음) | 실패 32 · 오류 6 · 건너뜀 1 | 실패 32 · 오류 6 | 실패 32 · 오류 6 · 건너뜀 1 | 실패 32 · 오류 6 |
| v7.1 — 모듈 · 커밋 `a32c6b66c` 까지 (3.14.6 = 통과 125) | 통과 124 · 건너뜀 1 | 통과 125 | 통과 124 · 건너뜀 1 | 통과 125 |
| v7.1 · PA71 — 빨강 (157 시험 · 공격받은 모듈 · 그 글 · 커밋 `5bb221693` · 3.14.6 = 3.13 과 같음) | 실패 43 · 오류 1 · 건너뜀 1 | 실패 43 · 오류 1 | 실패 43 · 오류 1 · 건너뜀 1 | 실패 43 · 오류 1 |
| v7.1 · PA71 — 모듈 · 이 문서까지 (3.14.6 = 통과 159) | 통과 158 · 건너뜀 1 | 통과 159 | 통과 158 · 건너뜀 1 | 통과 159 |
| v7.2 — 빨강 (178 시험 · v7.1 의 모듈 · 글 · 커밋 `9c5c29cb0` · 3.14.6 = 실패 24 · 오류 1 · 건너뜀 1) | 실패 24 · 오류 1 · 건너뜀 1 | 실패 24 · 오류 1 | 실패 24 · 오류 1 · 건너뜀 1 | 실패 24 · 오류 1 |
| v7.2 — 모듈 · 이 문서까지 (3.14.6 = 통과 177 · 건너뜀 1) | 통과 177 · 건너뜀 1 | 통과 178 | 통과 177 · 건너뜀 1 | 통과 178 |

- 건너뜀 1 = 러너를 직접 불러 선형 80 구간을 대조하는 시험 — 러너가 numpy 와 Python 3.10 이상을 요구한다 (3.12 에는 numpy 를 깔지 않았다).  그 판에서도 러너의 식 여섯 줄이 그대로인지는 글자로 본다.
- 시험의 셈은 모듈과 따로다: 시험 파일의 `Text` 가 등록 글만 보고 잰 값에서 판정 · 표 · 사본 · 문장을 다시 세고, 모듈의 파일과 칸마다 견준다.  칸 하나는 손으로 적어 견준다 (`test_PA10_one_cell_written_out_by_hand`).
- 사전 공격이 손으로 만든 틀린 구현 27 (`a18_manual.py` · 옛 시험은 2 만 잡음) 을 고친 모듈에 옮겨 넣고 다시 돌림 (`docs/reviews/w_ad_req04_pellet_v7_preattack_20261222/after_fix/a18_after_fix.py`) → **27 / 27 잡음** (문서 시험까지 든 전체 시험).
- 열마다 (면 사본 39 · 표 70 · 판정 목록 17 · v7 때) '모든 파일에서 한 값으로 굳음' 과 '옆 열과 바뀜' 을 넣음 (`docs/reviews/w_ad_req04_pellet_v7_preattack_20261222/after_fix/column_check.py`) → 바뀜 126 / 126 · 굳음 111 / 126 잡음 — 못 잡은 15 는 나가는 파일에서 늘 한 값인 열이다 (한정 문장 · 근거 · 면적 기준 · 구간 규칙 · 정착 yes · 힘 시험 pass · 뺀 출처 0 · 증가분 0 · GO · 빈 사유).
- 자동 변이 (모듈의 비교 · 셈 · 조건 · 상수 · 줄을 한 곳씩 바꿈 · 글과 견주는 시험은 빼고 돌림 · 스크립트 = 리포 밖): 1879 가지 가운데 168 이 살아남아 시험을 더하고 모듈을 조금 다듬었다 → 살아남았던 것과 그 뒤 고친 함수의 것 820 가지를 다시 돌려 92, 시험을 더해 86 이 남았다 — 하나씩 보았고 뜻이 같은 바꿈 (이미 정본 글자인 값의 `canon` · 이미 정렬된 목록 · 빠르게 하려고 둔 자리) · 시험이 부르지 않는 명령줄 시작점 · 허용폭의 끝자리뿐이다 [우리 확인].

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
08 radius within 2 % (ends rounded outward): phi and G x0.9611-1.0404, F_rc and sigma x0.9707-1.0302 | smallest radius of 0.01-0.35 um: phi x1.040295
09 comparison (0.25) / main (requested 0.05) phi and sigma ratio: requested 25.0000 11.1803 | linear 80 23.7954 10.7738 | log 24.0376 10.8560
10 comparison / main at the requested radius, then its range inside the log bins (ends rounded outward): a_c 0.05: phi 25.000 (24.029-26.010) sigma 11.180 (10.853-11.518) | a_c 0.07: phi 12.755 (12.259-13.271) sigma 6.749 (6.551-6.953) | a_c 0.3: phi 0.694 (0.667-0.723) sigma 0.761 (0.738-0.784)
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
25 radii 1 and 1.04040000000001 (just past 1.02^2): bins 1, used 1.02, largest error 0.020000 | all radii equal: bins 1
26 three equal faces, one bonded (0.25 um, W 0.11): phi p10 all 0 bonded only 0.610 | sigma_face median all 0 bonded only 51.3 MPa
26 보이드 연속체가 방전 중 어느 입계부터 손상되나를 판단할 입력으로, 제작압 10 MPa 침대의 구동압 2.5 MPa 유지 끝 (지지 상태 · 보이드 없음) 결합망의 입계 면 (안쪽 면 · 모든 방위) 에서 결합 몫 φ 의 p10 · 중앙 · p90 = 전 면 3 개 (결합 없는 면의 φ = 0) 0 · 0 · 0.61 (수 기준) · 0 · 0 · 0.61 (넓이 가중) / 결합 있는 면 1 개 0.61 · 0.61 · 0.61 (수 기준) · 0.61 · 0.61 · 0.61 (넓이 가중) · 결합 없는 면 = 수 66.7 % · 넓이 66.7 % · 면 기준 결합 용량 σ_face 중앙 = 전 면 0 (수 기준) · 0 (넓이 가중) / 결합 있는 면 51.3 (수 기준) · 51.3 (넓이 가중) MPa (W 0.11 J/m² · 입력 × 기하 × 생존 · 상한 쪽) · S3 뒤 누적 파단 0 / S3 결합 1 (시드 1 · 반경 규칙 a_c · 계수 구간 = 로그 2 % · 출력 (예비)).  전 접촉 결합과 결정 입계 W 를 가정한 상한 쪽 시나리오다.  냉간 성형체 실측 보정과 펠릿 강도의 엄밀한 상한은 확인하지 않았다.
27 bed with W 0.11 broken, 0.28 and 0.56 not: W 0.11 wcheck_na_breaks na | W 0.28 and 0.56 pass four | comparison arm wcheck_no_pair na
28 unbonded neighbour face left out of the list: phi p10 0 becomes 0.3903; the cell it closed stays open by the share of that face
29 normal (0.4, 0, 0.8) is not a unit vector: as written nz_0.5_0.866 | direction nz_ge_0.866
30 unbonded share in the sentence: 1 of 5001 -> 0.0200 % | 1 of 2112 -> 0.0473 % | 2111 of 2112 -> 99.95 % | 0 of 2112 -> 0 % | 2112 of 2112 -> 100 % | 1 of 2 -> 50.0 %
31 W check of F_s, inner maximum 0.80008, allowed difference 0.0040004: boundary bond off by 0.004000401: exceed | boundary bond off by 0.0040004: pass | F_s of no bond of one run read: na
32 three faces of 0.25, 0.11, 0.05 um2, each narrower than its bond: cut share with exact sums 1.0 | the same with doubles 1.0000000000000002
33 requested 0.1 and 0.104040000000001 um: bins 1, used 0.102, used/requested of the larger 0.980392156862736, 1/1.02 = 0.980392156862745, relative error 2.00 % (largest) and 1.96 %
34 requested 0.1 um in two beds: used 0.102 and 0.0980392778431, apart by 3.96 % of the requested radius, 4.04 % of the smaller used one
35 S3 ends at 5000, the record of 5100 is in the band: all records: hold ends at 15100, (ㄱ) | 5100 lost, start not looked at: hold ends at 15400, settled | 5100 lost: hold ends at 15400, (ㄱ)
36 T_b,min/200 of a bond network whose largest used radius is 0.07 um: 15.48 ps | 0.25 um: 8.19 ps
37 record of step 57700, hold of 10000 steps: ends at 67700 | added in 16 bits 2164
38 cell with five faces of 0.9025 um2 and one of 0.902500000005415: open part over area 9.99999999999e-13 in exact fractions, 1.000000328772e-12 in doubles -> closed
38 cell with five faces of 0.90253 um2 and one of 0.9025300000054152: open part over area 1.00000369332e-12 in exact fractions, 9.99987590921e-13 in doubles -> open
39 bond of 0.25 um on a face of 0.19634954084936204 um2, W 0.28: phi 1.0000000000000002, G_face written 0.28
```

## 5. 찾은 것

### 5-1. 두 창 지적 밖에서 찾은 것 (v7 가 적거나 고친 자리)

- (가) 트랙 B 러너의 `write_text(…, newline=…)` 는 Python 3.10 이상에서만 돈다 (러너 L425 · [우리 확인]) — 이 등록의 실행기를 따로 만들 때 실행 기계의 파이썬 판을 먼저 정한다.  러너 파일은 고치지 않는다 (봉인).
- (나) 이 등록의 실행기 (MDR 압밀 → 결합 → 재가압) 는 리포에 없다 — 로그 구간은 그 실행기가 참고 모듈을 부를 때 비로소 쓰인다 (L235).
- (다) 지금 면적 도구에는 면 넓이의 아래 문턱이 없어, 수 기준 몫 · 분위가 아주 작은 면의 수에 기댄다 → 한계로 적음 (L846).
- (라) v6 §6-3-3 (마) 와 원자료 줄의 분모도 '안쪽 면 전체' 였다 → 같은 묶음에서 줄마다 분모로 맞춤 (L358 · L370).
- (마) v6 G-S4-6 의 '유효 결합 0 = N/A' 를 방위 줄에 쓰면 가장 약한 구간이 지워진다 (C-P203) → 런 전체에만 쓴다고 적음 (L491).
- (바) `n_break_S4` 라는 이름이 v6 에서 구간 · 누적 두 뜻으로 쓰였다 → `n_break_S4_interval` · `n_break_cum_since_S3` 로 나누고 `n_break_S4` 는 런 요약표의 런 전체 수로만 남김 (L439).

### 5-2. v7 가 만든 한계 · 걸리는 점 (두 창 질문 후보)

- (가) 구간 눈금이 침대마다 다르다 [v7.1 · 분모 = 같은 요청값 · 이동 방향은 12 자리 반올림 전의 설명] (L670) — 같은 요청 반경이 침대마다 2 % 안의 다른 계수 반경을 받는다 (두 침대 사이는 4 % 까지) · 침대에서 가장 작은 반경은 늘 위쪽으로 많아야 2 % 옮겨 간다.
- (나) `normal_only` 침대의 주 산출을 넘기는 것은 두 문안이 다른 자리다 (L669 · §11-7 Q3).
- (다) 넘김 파일이 커졌다 (v7.1 에서 표지가 늘어 면 사본 10.7 → 13.5 MB) (L534) · 한정 문장을 줄마다 적기 때문이기도 하다.
- (라) F0-5 에 글자 대조 하나를 더했다 (L585) — F0 의 숫자 기준은 그대로다.
- (마) 참고 모듈이 알아채지 못하는 것 = 유지 전에 끊겨 결합 목록과 파단 사건 둘 다에서 빠진 결합 · 실행기가 잘못 적은 이름과 낱말 (팔 · 제작압 · 시드 · 힘 출처 · 압력 이력 · ρ 등급) · 안쪽 칸을 경계 칸으로 잘못 적은 표시 · 다른 침대의 면 목록 · 면적 도구가 처음부터 잘못 만든 면 목록 [v7.1] · 잘못 잰 값 자체 (L847) → 실행기 시험의 몫.
- (바) 칸 닫힘의 허용폭 10⁻¹² 는 크기가 같은 무작위 침대에서만 재었다 (L672) — 다분산 Laguerre 침대의 오차는 [미확인] 이라 F0 전 단위 시험에서 먼저 본다 (L548).
- (사) 판정 하나를 바꾸면 'n = 2' 같은 표지가 같은 제작압 · W 의 다른 침대 파일에도 들어간다 — 침대 하나의 판정이 바뀌면 그 묶음을 다시 만든다 (L492).

### 5-3. 쓰는 중 스스로 고친 것 (커밋 전 · 이 판)

- 넓이 분위의 손 예제에 '같은 입력의 p50 · p90 이 파이썬 판에 따라 갈렸다' 고 적었다 → 갈린 것은 agy 의 다른 두 반례 (k = 50 · 90) 다.
- 분위를 정확한 분수 (Σ a² / A_GB) 로 묶었다 → 사본에 적히는 글자로 묶게 바꿈 (사본의 세 열과 넓이만으로 같은 분위가 나오게 · 시험 추가).
- 변이 확인을 문서 대조 시험이 든 채로 돌려 모든 변이가 '잡힘' 으로 보였다 → 그 시험을 빼고 다시 돌림 (70 / 70).
- E6 의 바깥 범위를 한 자리 반올림한 값에서 다시 반올림해 69 를 70 으로 적을 뻔했다 → 출력이 끝 자릿수로 한 번만 반올림하게 고침 (C-P202 와 같은 실수).

### 5-4. 낱말 · 표지 셈 (v7 · v7.1 · v7.2 에서 다시 세어도 수는 모두 같다)

| 낱말 | 수 (줄) | v7 가 새로 쓰거나 고친 줄 | 성격 |
|---|---|---|---|
| 버팀 | 7 (7) | 0 | v6 의 이름 바꿈 · 철회 인용 · §14-2 역사 표 그대로 — v7 가 새로 쓰거나 고친 줄에는 없다 |
| 여유 | 24 (22) | 3 | v5 낱말 인용 · agy 원문 낱말 · 역사 줄 — v7 가 고친 줄의 셋 = §0-1 안내 줄 (그 판의 뜻) · D3 줄의 v5 낱말 인용 · §11-7 의 agy 원문 낱말 인용 |
| 안전 | 9 (9) | 0 | '…율 아님' 과 쓰지 않는 결론 낱말 목록 (v6 그대로) — v7 가 새로 쓰거나 고친 줄에는 없다 |
| 열리기 | 0 (0) | 0 | 없음 |

- 'H' 표지 (v4 고침 번호) 셈 — 출현 수 / 든 줄 수: H4 = v4 18 / 14 · v5 19 / 14 · v6 19 / 14 · v7 20 / 15 · H13 = 18 / 17 · 18 / 17 · 14 / 13 · v7 16 / 14.  다른 번호는 네 판에서 두 셈 모두 같다.  v7 에서 늘어난 것은 표지가 아니라 L890 가 H4 · H13 을 이름으로 든 글자다 [우리 확인].
- 12-21 요청서의 'H1–H13 표지 셈 = 같음 · H13 만 18 → 14' 는 출현 수로는 틀리고 (H4 18 → 19 → 19) 줄 수로는 맞다 (H13 만 17 → 17 → 13) — `R4V6C-P301`.

## 6. 결정 밖에서 v7 가 고른 것 (권고 · 1저자 · 두 창 확인 전)

- O19 정본 수치 = 무손실 글자 · O20 면마다 한 줄 + 목록 칸 · O21 `normal_only` 는 표지 달고 넘김 (이 셋 = 1저자 12-22 *"펠릿 셋 권고대로"*) · O22 로그 구간의 세부 (L667 – L670).
- O23 판정을 합치는 규칙과 비교 팔이 따르는 범위 · O24 빠진 면과 법선의 허용폭 · 문장 파일 (L671 · L672) — 사전 공격 뒤에 고른 것 · O23 = ✅ 1저자 12-22 *"모두 권고대로"* · O24 = 1저자 확인 전.
- 구간 값의 유효 숫자 12 자리 · `phi_area_total_cap1` 열 · 런 요약표의 반경 열 여섯과 `bond_list_sha256` · 사본의 39 열과 그 차례 · 판정 목록의 16 열 (v7 은 17 · v7.1 에서 `reason_counts` 를 안의 목록으로) · N/A 사유 이름 넷 (`no_face_in_bin` · `no_bonded_face_in_bin` · `bonded_only_row` · `boundary_row`).
- 등록 글이 정하지 않아 모듈이 고른 읽기 넷: 기록이 101 보다 많은 유지도 (ㄱ) 을 못 채운 것 · s₀ 앞의 기록 하나를 못 읽어도 (ㄱ) (L486) · 적히지 않은 실행본 · MPI 분할 · dt 는 '같다' 로 보지 않는다 = `wcheck_tech_hold` (L489) · 같은 계획 칸의 입력이 둘이면 하나를 고르지 않고 HOLD (`duplicate_run`).

## 7. 연 것 · 열지 않은 것

- 연 것: 지시서 · 두 창 대조표 · 두 판정문과 증거 폴더 둘 · v6 · v6 지도 (전체) · v6 두 창 요청서 (머리 – §4) · 정정 기록 (전체) · 정의 문서 · 목적 문서 · 면적 방법 (§1 – §3 · §7) · 원장 (`R4V6C-*` · `R4V6A-*` · 남은 여섯 · 읽기만) · 진행 기록의 12-22 줄 넷 · 러너 (L1–L110 · L340–L480 · L870–L1010) · 사상 (L1–L240) · `scripts/req04_area_ratio.py` (일부) · 이웃 시험 둘의 머리 · 등재표의 이웃 줄 · 사전 공격 보고와 그 스크립트 · 출력 전부 (§9) · 게이트 스크립트 머리 (읽기만) · 문헌 가지 카드 셋의 인용 줄 (`git show`) · v4 · v5 (표지 셈만).
- 열지 않은 것 (지시서 · 검색 · git 이력에서도): `docs/data/req03_trackb_pellet_20261207/` · 12-09 재실행의 대조 수 파일 · 순서 추정 문서 · 요청 3 현황의 결과 행 · 판정 JSON · Wave 1 회수 폴더 · `docs/data` · `docs/reviews` 재귀 검색 (사전 공격 고침 때 모듈 이름으로 파일 이름만 찾는 검색 한 번이 `docs/` 전체를 지났다 — 나온 것은 이 묶음의 파일 이름 넷뿐이고, 닫아 둔 파일의 내용은 보이지 않았다).  서버 접속 · 잡 · DEM 실행 0.  `scripts/check_all.sh` · 금지 문구 훑기는 돌리지 않았고 고치지도 않았다.

## 8. 본 세션 몫 (이 커밋들은 원장 · 진행 기록 · CLAUDE.md · 게이트를 바꾸지 않음)

- 원장 제안: `R4V6C-P101`–`P107` · `P201`–`P203` · `P301` · `P302` · `R4V6A-P101`–`P104` · `P201`–`P203` · `P301` → claimed_fixed (반입 커밋 · 자리 = §1-1) · `R04VC-P106` · `R04VA-P102` · `R04VA-P202` · `PA4-05` · `PA4-07` → claimed_fixed 를 v7 로 옮김 (§1-2) · `R04PC-P101` = open 그대로 (봉인 때) · `SELF-255` = 1저자 12-22 *"문장 맞음"* 으로 닫을 수 있음 (대조표 §4 Q5) · 새 한계 후보 (P3): 수 기준 값이 아주 작은 면의 수에 기댐 (§5-1 (다)).
- 사전 공격의 지적 PA7-01–17 은 원장에 올리지 않았다 (이 커밋들은 원장을 바꾸지 않는다) — 올린다면 claimed_fixed · 자리 = §9.
- 등재: `docs/reviews/selftest_inventory.tsv` 의 두 줄은 이미 있다 — 비고의 시험 수와 시간만 낡았다 (지금 178 시험 · 약 50–80 초 [v7.2]).
- 이 지도 L5 의 지문은 시험이 지킨다 (`test_PA17_the_map_carries_the_fingerprint_of_this_text`) — v7 를 한 글자라도 고치는 커밋은 지도의 지문도 같이 고쳐야 초록이다.
- 두 창 좁은 재확인 질문 후보 (셋):
  - C1 — 넘김 사본만으로 표의 모든 분포 칸이 다시 나오는가 · HOLD 칸의 정보가 어디로든 새지 않는가 (§6-3-6 · §7-3 · §7-5 · 모듈 `package` · `read_face_copy`).
  - C2 — 판정 규칙이 §7-4 의 조건을 빠짐없이 옮겼는가 · 넘기면 안 되는 칸의 파일이 생기거나 자격 있는 칸이 사유 없이 빠지는 입력이 있는가 (§7-4 사유 표 · 모듈 `decide`) · 로그 구간이 모든 결합에서 2 % 를 지키는가 (§5 · `log_radius_bins`).
  - C3 — W 점검의 처분 차례와 비교 팔이 따르는 범위 (§7-4 G-S4-4 · O23) · 결과 문장이 두 행 · 두 가중을 오해 없이 적는가 (§6-3-6) · 표지가 필요한 한정을 다 담는가 (§7-5).
- 대조표 §5 의 리뷰어 쪽 요청 둘 (agy = 돌린 파이썬 판 표기 · Codex = `--no-lazy-fetch` 없는 명령) 은 그 요청서에 넣는다.

## 9. 내부 사전 공격 (12-22 · 조수) 의 지적 → 고친 자리 → 시험 [PA7]

보고 · 스크립트 · 출력 = `docs/reviews/w_ad_req04_pellet_v7_preattack_20261222/` (`REPORT.md` = 받은 그대로 · 스크립트 = 커밋 `83ff3aa95` 의 모듈로 돌아간다 · 기계 경로만 뺐다 · 그 안의 after_fix = 고친 뒤 우리가 돌린 것).  지적 17 을 모두 우리 트리에서 먼저 재현했다 (보고의 출력 17 과 글자까지 같음 · 자동 변이 1,330 의 출력만 다시 돌리지 않았다) — 틀린 지적은 없었다.  이 표는 닫힘 판정이 아니다.

| ID | 등급 | 바뀐 것 | v7 자리 | 시험 · 손 예제 |
|---|---|---|---|---|
| PA7-01 | P1 | GO · HOLD · N/A 와 사유를 모듈이 잰 값에서 셈 (`decide`) · 칸 72 마다 한 줄 (`verdicts.csv`) · 파일은 그 셈에서만 (`package`) · 판정 글자를 넣을 칸이 없음 | L455 · L456 · L486 – L491 (§7-4) · L500 – L503 (§7-5) · L847 (§12) · L581 (§8-2) · L671 | `test_PA01_no_verdict_can_be_handed_in` · `test_PA01_settling_is_counted_from_the_records` · `test_PA01_reasons_add_up_in_every_combination` · `test_PA01_the_line_of_a_cell_that_stays` · `test_nothing_is_dropped_without_a_reason` · `test_all_72_cells_of_a_clean_campaign_are_GO` · `test_G1_settling` · `test_G2_force_source_and_dumps` · `test_G3_area_source` · `test_G3_requested_radii` · `test_G3_strength_belongs_to_W_and_radius` · `test_G4_W_check` · `test_G6_exclusions_and_survivors` · `test_G6_a_run_with_nothing_to_exclude` · `test_HOLD_wins_over_NA_and_every_reason_is_kept` |
| PA7-02 | P1 | 결과 문장 = 두 행 (전 면 · 결합 있는 면) × 두 가중 (수 · 넓이) 을 늘 다 적음 · 모듈이 써서 셋째 파일로 냄 (방위 4 × 집단 2 = 8 줄) | L402 (§6-3-6) · L490 (§7-4) · L498 (§7-5) | `test_PA02_the_sentence_has_both_rows_and_both_weights` · `test_PA02_every_sentence_says_what_its_table_says` · `test_PA02_the_sentence_is_the_module_sentence` · 출력 26 |
| PA7-03 | P2 | 사유 표에 없는 거부 = `input_defect` = 그 런의 기술 HOLD · 걸린 것을 모두 세어 적음 (순서와 무관) · `a_used_ge_R` · `ac_not_a_number` 를 글에 · 넓이 0 인 면은 빼고 표지 (런을 막지 않음) | L231 (§5) · L397 (§6-3-6) · L456 · L483 (§7-4) | `test_PA03_every_bad_radius_is_counted_in_any_order` · `test_PA01_PA03_the_reasons_are_the_module_reasons` · `test_garbage_is_a_technical_hold_not_a_crash` |
| PA7-04 | P2 | 짝에 든 런만 `pass` · 비교 팔은 같은 침대 주 팔의 `fail` · `wcheck_tech_hold` 를 따름 (한 번 적고 ① 과 O17 이 같은 말) | L489 (§7-4) · L665 · L671 | `test_G4_PA04_only_a_run_that_is_in_a_pair_can_pass` · `test_PA04_the_comparison_arm_follows_the_main_arm` · 출력 27 |
| PA7-05 | P2 | `force_sign_test` = 실제로 쓴 힘 출처의 시험 결과 하나 | L339 (§6-3-2) · L487 (§7-4) | `test_PA05_the_test_of_the_source_that_was_used` |
| PA7-06 | P2 | `labels` 열 (표지 아홉 · v7.1 에서 열둘) · 압력 이력 · ρ 등급 · 면적 기준 · GO 침대 수를 면 사본과 표 두 파일에 | L514 (§7-5) · L427 (§7-2) · L450 (§7-3) · L492 · L495 (§7-4) | `test_PA06_every_label_reaches_both_files` · `test_PA06_the_labels_are_the_module_labels` |
| PA7-07 | P2 | 칸마다 Σ A n = 0 (경계 칸은 x · y) — 아니면 `face_list_open` = HOLD · 사본만 읽을 때도 봄 | L399 (§6-3-6) · L488 (§7-4) · L532 (§7-5) · L548 (§8) | `test_PA07_a_closed_cell_has_no_missing_face` · `test_G3_PA07_every_face_is_missed` · `test_PA07_the_reader_misses_no_line` · 출력 28 |
| PA7-08 | P2 | 법선 = 단위 벡터 · 아니면 거부 (`normal_not_unit`) | L399 (§6-3-6) | `test_G3_numbers_of_the_faces_and_particles` · 출력 29 |
| PA7-09 | P2 | 구간 파단 두 열을 밖의 표에서 뺌 (안의 표에는 그대로) · 밖의 문장에도 누적 짝만 | L509 (§7-5) · L446 (§7-3) · L496 (§7-4) | `test_PA09_a_3p0_file_does_not_tell_what_the_2p5_hold_did` · `test_C106_PA09_the_inside_table_keeps_both_pairs` |
| PA7-10 | P2 | 모든 파일의 모든 열을 등록 글에서 따로 센 값과 견줌 · 값이 0 이거나 서로 같지 않게 시험 침대를 고름 · GO 조건마다 나쁜 값 · 틀린 구현 27 / 27 · 옆 열과 바뀐 열 126 / 126 잡음 | 시험 파일 (§4) | `test_PA10_every_column_of_every_file_is_what_the_text_says` · `test_PA10_the_expected_values_are_not_all_zero_or_alike` · `test_PA10_one_cell_written_out_by_hand` · `docs/reviews/w_ad_req04_pellet_v7_preattack_20261222/after_fix/a18_after_fix.py` |
| PA7-11 | P3 | 2 % 구간의 끝값을 바깥쪽으로 한 번만 반올림 (0.9611–1.0404 · 0.9707–1.0302 · 12.25–13.28 · 24.02–26.01 · 6.55–6.96) | L233 · L238 (§5) · L341 (§6-3-2) · L118 · L618 · L845 | `test_new_numbers_in_the_text_are_what_the_module_gives` · 출력 08 · 10 |
| PA7-12 | P3 | 구간 수의 시작 (내림) 과 늘리는 규칙 · 반경이 모두 같을 때 · 꼭 2 % · 경계 동점 = 위 구간 | L233 (§5) | `test_PA12_edges_of_the_rule` · `test_log_rule_is_the_smallest_number_of_bins` · 출력 25 |
| PA7-13 | P3 | '바이트까지 같다' 의 범위를 2.5 와 3.0 으로 나눠 적음 | L508 (§7-5) | `test_PA13_C102_nothing_of_the_other_state_is_in_the_copy` |
| PA7-14 | P3 | '값 바꾼 곳은 계수 반경뿐' → §14-7 에 '바뀜' 이라고 적은 줄 전부 | L885 (§13) | 글 |
| PA7-15 | P3 | 받은 쪽의 허용폭 = 상대 차 10⁻¹² · 분위는 사본에 적힌 글자로 | L398 (§6-3-6) · L535 (§7-5) | `test_PA15_ordinary_double_arithmetic_differs_only_in_the_last_digit` |
| PA7-16 | P3 | 정본 글자는 값마다 하나 (0.050 → 0.05) → 같은 반경이면 결합 목록 해시도 같음 | L398 (§6-3-6) | `test_PA16_one_number_has_one_text` · `test_A202_three_W_runs_share_one_bond_list` |
| PA7-17 | P3 | 지도 지문을 다시 적고 시험이 지킴 | 이 지도 L5 | `test_PA17_the_map_carries_the_fingerprint_of_this_text` |

## 10. v7.1 — 두 창 좁은 재확인 (REQ04P-V7-1222) 의 지적 열다섯 [v7.1]

C-Pnnn = 원장 `R4V7C-Pnnn` (Codex · HOLD) · A-Pnnn = 원장 `R4V7A-Pnnn` (Antigravity · GO · Codex verified 아님).  이 표는 닫힘 판정이 아니다 — 다음 좁은 재확인과 원장이 정한다.  무엇을 어떻게 고쳤나 · 돌린 것 · 덮지 않는 것 = `docs/reviews/w_ad_req04_pellet_v71_notes_20261222.md`.

### 10-1. 지적 → v7.1 줄 → 시험

| 원장 | 등급 | v7.1 줄 (주 자리 먼저) | 시험 | 출력 |
|---|---|---|---|---|
| `R4V7C-P101` | P1 | L489 (§7-4 G-S4-4) · L848 (§12) | `test_V71C101_an_excess_is_an_excess_whatever_else_is_missing` · `test_V71C101_the_bed_is_held_when_another_bond_could_not_be_read` · `test_V71C101_a_run_that_lacks_a_normal_force_still_shows_its_excess` | 31 |
| `R4V7C-P102` | P1 | L402 (§6-3-6 결과 문장) | `test_V71C102_a_small_share_is_not_written_as_nothing` · `test_V71C102_the_sentence_of_the_bed_with_a_sliver_of_an_unbonded_face` | 30 |
| `R4V7C-P103` | P1 | L500 · L501 · L503 · L505 (§7-5) · L455 · L481 (§7-4) · L536 | `test_V71C103_when_a_bond_broke_does_not_show_outside` · `test_V71C103_the_verdict_list_has_reasons_and_no_counts` | — |
| `R4V7C-P201` | P2 | L491 (§7-4 G-S4-6) · L470 · L505 | `test_V71C201_the_list_of_bonds_is_what_can_be_empty` | — |
| `R4V7C-P202` | P2 | L486 (§7-4 G-S4-1) · L202 (§4-1) | `test_V71C202_the_first_records_are_expected_where_the_stage_begins` | 35 |
| `R4V7C-P203` | P2 | L399 (§6-3-6) · L488 · L473 (§7-4) · L532 (§7-5) · L548 · L672 · L847 | `test_V71C203_a_ring_of_faces_that_cancel_is_missed_by_its_count` · `test_V71C203_the_fingerprint_is_of_the_values_not_of_their_spelling` | — |
| `R4V7C-P204` | P2 | L390 (§6-3-6) | `test_V71C204_the_cut_share_is_never_above_one` | 32 |
| `R4V7C-P301` | P3 | L394 (§6-3-6) · L118 (§1) · L835 (§12) | `test_V71C301_the_contact_area_gives_the_requested_radius_only` | — |
| `R4V7C-P302` | P3 | L233 (§5) · L670 (O22) | `test_V71C302_the_bound_is_checked_on_the_twelve_digits` | 33 · 34 |
| `R4V7C-P303` | P3 | L489 (§7-4 G-S4-4) · L442 · L450 (§7-3) | `test_V71C303_a_failure_names_what_exceeded_and_what_was_not_compared` | — |
| `R4V7A-P201` | P2 | L483 (§7-4) | `test_V71A201_a_bad_id_holds_its_run_and_nothing_stops` | — |
| `R4V7A-P202` | P2 | L489 (§7-4 G-S4-4) · L475 · L665 (O17) | `test_V71A202_the_setup_of_the_comparison_arm` | 36 |
| `R4V7A-P203` | P2 | L532 (§7-5) | `test_V71A203_three_ways_to_spoil_a_copy` | — |
| `R4V7A-P204` | P2 | L524 · L526 (§7-5 표지 표) · L495 · L541 · L543 | `test_V71A204_the_sentences_carry_the_two_conditions` | — |
| `R4V7A-P301` | P3 | L402 (§6-3-6) · L525 · L514 (§7-5) | `test_V71A301_minus_zero_tiny_numbers_and_the_written_NA` | — |

- 그 밖의 새 시험: 제안 문장이 제 조항에 있나 (`test_V71_the_rules_stand_in_the_text`) · 새 숫자 (`test_V71_the_new_numbers_in_the_text_are_what_the_module_gives`) · 배정밀도 수가 내장 `sum` 을 지나지 않음 (`test_V71_no_float_goes_through_the_built_in_sum`) · 217 파일의 지문 하나를 파이썬 판마다 같게 (`test_V71_the_217_files_have_the_same_bytes_on_every_python`).

### 10-2. 줄 지도 (v7 → v7.1 · 이 절의 번호는 PA71 고침 전 글 `7d24b0bbc` 의 것)

- v7 1027 줄 → v7.1 1057 줄 · 고친 줄 42 · 넣은 줄 30 (L7 · L497 · L500–L501 · L520 · L522 · L799 · L843–L844 · L877 · L881 · L888 · L897–L914).
- 밀린 만큼: v7 L7 부터 +1 · v7 L496 부터 +2 · v7 L498 부터 +4 · v7 L516 부터 +5 · v7 L517 부터 +6 · v7 L793 부터 +7 · v7 L836 부터 +9 · v7 L868 부터 +10 · v7 L871 부터 +11 · v7 L877 부터 +12 · v7 L885 부터 +30.
- 고친 줄: L1→L1 · L3→L3 · L5→L5 · L116→L117 · L200→L201 · L231→L232 · L388→L389 · L392→L393 · L397→L398 · L400→L401 · L440→L441 · L448→L449 · L453→L454 · L468→L469 · L471→L472 · L473→L474 · L477→L478 · L479→L480 · L481→L482 · L483→L484 · L484→L485 · L486→L487 · L490→L491 · L495→L496 · L497→L499 · L499→L503 · L506→L510 · L516→L521 · L521→L527 · L523→L529 · L525→L531 · L530→L536 · L532→L538 · L537→L543 · L627→L633 · L654→L660 · L659→L665 · L660→L666 · L661→L667 · L823→L830 · L835→L842 · L873→L884.
- 나머지 줄은 v7 과 글자 같다 [우리 확인 · 스크립트].

## 11. v7.1 — 내부 공격 검토 (12-22) 의 지적 열셋 [v7.1 · PA71]

PA71-nn = 원장 `PA71-nn` (고친 쪽이 아닌 조수의 공격 · 보고 `docs/reviews/w_ad_req04_pellet_v71_attack_20261222/REPORT.md` 의 A71-nn · 13 = A71-13 – 15).  이 표는 닫힘 판정이 아니다 — 두 창 좁은 재확인과 원장이 정한다.  무엇을 어떻게 고쳤고 무엇을 돌렸나 = `docs/reviews/w_ad_req04_pellet_v71_notes_20261222.md` §7.

### 11-1. 지적 → v7.1 줄 → 시험

| 원장 | 등급 | v7.1 줄 (주 자리 먼저) | 시험 |
|---|---|---|---|
| `PA71-01` | P1 | L484 (§7-4 새 줄) · L475 · L671 (O23) · L850 (§12) | `test_PA71_01_a_fault_of_the_bed_is_not_lost_by_a_second_defect` · `test_PA71_01_a_dump_that_is_there_but_cannot_be_compared_holds_the_bed` · `test_PA71_01_defects_of_a_run_that_can_be_compared_stay_its_own` · `test_PA71_01_runs_whose_settings_nobody_knows_are_not_compared` · `test_PA71_01_one_break_reported_twice` · `test_PA71_01_where_the_text_takes_a_run_out_of_the_pairs` · `test_PA71_01_a_run_given_twice` · `test_PA71_01_the_same_bad_list_in_every_run_does_not_stop_the_count` · `test_PA71_01_all_pairs_of_a_small_set_of_defects` |
| `PA71-02` | P1 | L487 (§7-4 G-S4-2) · L204 (§4-1) · L466 · L467 | `test_PA71_02_one_file_in_two_places` |
| `PA71-03` | P1 | L486 (§7-4 G-S4-1) · L200 (§4-1) | `test_PA71_03_the_S3_step_is_a_whole_number` |
| `PA71-04` | P2 | L483 (§7-4) | `test_PA71_04_a_defect_of_the_input_holds_both_holds` |
| `PA71-05` | P1 | L489 (§7-4 G-S4-4) · L501 (§7-5) · L851 (§12) | `test_PA71_05_the_neighbours_say_nothing_about_a_held_run` · `test_PA71_05_a_pass_needs_a_partner_that_leaves` · `test_PA71_05_what_follows_from_the_copy_of_the_other_hold` · `test_PA71_05_what_the_name_survivor_mismatch_says` |
| `PA71-06` | P2 | L483 (§7-4) | `test_PA71_06_a_number_has_at_most_18_digits` · `test_PA71_06_an_area_no_number_can_carry` |
| `PA71-07` | P2 | L489 · L491 (§7-4) · L477 · L476 · L204 (§4-1) | `test_PA71_07_a_living_bond_that_is_not_in_the_dump` · `test_PA71_07_events_and_dump_have_to_agree` |
| `PA71-08` | P2 | L483 (§7-4) | `test_PA71_08_text_that_is_not_a_number` |
| `PA71-09` | P2 | L489 (§7-4 G-S4-4) · L231 (§5) · L399 (§6-3-6) · L665 (O17) · L847 (§12) | `test_PA71_09_the_runs_of_a_bed_have_one_bed` · `test_PA71_09_a_comparison_run_on_its_own_is_compared_with_nothing` · `test_PA71_09_the_comparison_arm_has_the_bonds_of_the_main_arm` |
| `PA71-10` | P2 | L389 (§6-3-6) · L852 (§12) | `test_PA71_10_a_bond_written_twice` · `test_PA71_10_the_comparison_arm_has_one_radius` |
| `PA71-11` | P3 | L529 · L525 · L543 (§7-5) | `test_PA71_11_bonds_without_a_face_are_named_on_every_file` |
| `PA71-12` | P3 | L500 (§7-5) | `test_PA71_12_the_order_of_the_runs_says_nothing` |
| `PA71-13` | P3 | L491 · L478 · L501 · L450 · L455 · L486 · L581 · L533 · L500 | `test_PA71_13_a_dead_bond_without_a_value_is_not_in_the_dump` · `test_PA71_13_the_inside_table_has_what_left` · `test_PA71_13_p_vir_is_read_inside_the_window_only` · `test_PA71_13_the_flags_of_the_area_tool` |

- 그 밖의 새 시험: 결함 없이 덜 찬 입력은 글보다 넓게 막히지 않는다 (`test_PA71_incomplete_but_honest_input_is_not_held_more_widely`) · 규칙이 제 조항에 있다 (`test_PA71_the_rules_stand_in_the_text`).
- 손 예제 블록 (§4) 은 바뀌지 않았다 (46 줄).  판정선 · 물성 · 팔 · 시드 · 파일 수와 열은 그대로다 — 글자가 바뀐 곳 = 면이 없는 S3 결합이 있는 칸의 `labels` (표지 열둘째) 와 그 해시, 사유 이름 하나 (`bond_missing_in_dump` · 사유 스물하나).

### 11-2. 줄 지도 (`7d24b0bbc` 의 v7.1 → `ca37a19f8` 의 글)

- 1057 줄 → 1068 줄 · 고친 줄 36 · 넣은 줄 11 (L476 · L482 · L527 · L848 · L849 · L850 · L918 · L919 · L920 · L921 · L922).
- 밀린 만큼: 옛 L476 부터 +1 · 옛 L481 부터 +2 · 옛 L525 부터 +3 · 옛 L845 부터 +6 · 옛 L912 부터 +11.
- 고친 줄: L1→L1 · L3→L3 · L5→L5 · L7→L7 · L199→L199 · L203→L203 · L230→L230 · L388→L388 · L398→L398 · L449→L449 · L454→L454 · L465→L465 · L466→L466 · L474→L474 · L475→L475 · L476→L477 · L480→L481 · L482→L484 · L483→L485 · L485→L487 · L487→L489 · L496→L498 · L497→L499 · L521→L523 · L528→L531 · L538→L541 · L543→L546 · L576→L579 · L660→L663 · L666→L669 · L799→L802 · L842→L845 · L877→L883 · L881→L887 · L888→L894 · L897→L903.
- 나머지 줄은 그 글과 글자 같다 [우리 확인 · 스크립트].

## 12. v7.1 — 본 세션 재확인 (12-23) 에서 찾은 하나 [v7.1 · SELF-267]

| 원장 | 등급 | v7.1 줄 (주 자리 먼저) | 시험 |
|---|---|---|---|
| `SELF-267` | P2 | L489 (§7-4 G-S4-4) · L484 · L475 · L847 (§12) · L548 (§8 ⑤) | `test_S267_one_bed_under_two_names` · `test_S267_a_bed_that_disagrees_with_itself_does_not_hold_the_other_one` · `test_S267_the_rule_stands_in_the_text` |

- 고치기 전: 10 MPa · 시드 211 의 침대가 시드 223 이나 100 MPa · 시드 307 의 이름으로도 들어오면 (덤프는 다른 파일 · 면 목록은 같음) 72 칸이 모두 GO 이고 `n_bed_GO` = 3 이었다.  고친 뒤 = 그 두 침대 16 칸이 HOLD · 나머지 56 칸 GO.
- 줄 지도 (`ca37a19f8` 의 글 → `8f36c9efc` 의 글): 1068 줄 → 1069 줄 · 넣은 줄 1 (L923) · 고친 줄 열하나 = L3 · L5 · L7 · L471 · L474 · L482 · L486 · L487 · L546 · L579 · L845 · 나머지 줄은 글자 같다.
- 손 예제 블록 (§4) · 파일 수 · 열 · 표지 · 깨끗한 계획의 바이트는 바뀌지 않았다.

## 13. v7.2 — 두 창 판정 (REQ04P-V71-1223) 의 지적 열 [v7.2]

R471C-Pnnn = 원장의 같은 이름 (판정문의 `R4V71C-Pnnn` · Codex · HOLD) · R471A-Pnnn = 원장의 같은 이름 (판정문의 `R4V71A-Pnnn` · Antigravity · GO · Codex verified 아님) · 처분 = 대조표 `docs/reviews/rebuttal_compare_req04p_v71_20261223.md` §2 끝 열 · §3 (1저자 12-23 *"펠릿 셋 권고대로"*).  이 표는 닫힘 판정이 아니다 — 마지막 좁은 확인과 원장이 정한다.  고른 것 · 돌린 것 · 남은 것 = `docs/reviews/w_ad_req04_pellet_v71_notes_20261222.md` §9.

### 13-1. 지적 → v7.2 줄 → 시험

| 원장 | 등급 | v7.2 줄 (주 자리 먼저) | 모듈 | 시험 | 출력 |
|---|---|---|---|---|---|
| `R471C-P101` | P1 | L484 (§7-4 침대 결함의 줄) · L489 · L483 · L475 · L491 · L204 (§4-1) · L548 (§8) · L848 · L847 (§12) | `_end_state` · `compare_pair` | `test_V72C101_a_component_is_there_for_every_living_bond_or_for_none` · `test_V72C101_an_excess_is_not_lost_with_one_value` · `test_V72C101_what_counts_as_there` | 31 |
| `R471C-P102` | P1 | L483 (§7-4 `input_defect` 줄) | `_step` · `settle` · `_settling` · `_bonds` | `test_V72C102_a_step_says_the_same_in_every_integer_type` | 37 |
| `R471C-P103` | P1 | L399 (§6-3-6) · L672 | `open_cells` | `test_V72C103_a_cell_closes_in_exact_fractions` | 38 |
| `R471C-P104` | P1 | L501 (§7-5) · L479 (§7-4 사유 표 · 새 줄) · L491 · L455 · L500 · L536 · L671 · L804 · L849 | `ONE_WORD` · `package` | `test_V72C104_two_faults_do_not_say_that_two_bonds_live` · `test_V72C104_one_word_outside_three_names_inside` | — |
| `R471C-P201` | P2 | L853 (§12 · 새 줄) · L204 (§4-1) · L487 · L466 · L467 | 글만 (`_same_dumps` 의 설명 · 사유 둘의 글자) | `test_V72C201_two_arms_with_the_same_content` | — |
| `R471C-P301` | P3 | L390 (§6-3-6) · L526 · L541 (§7-5) | 글만 | `test_V72C301_G_above_W_before_it_is_rounded` | 39 |
| `R471A-P201` | P2 | L483 · L484 (§7-4) · L548 (§8) | `_step` · `settle` · `_settling` | `test_V72A201_what_is_not_a_step_is_a_defect_of_its_run` | — |
| `R471A-P202` | P2 | L389 (§6-3-6) | `_check_bed` | `test_V72A202_only_radii_that_can_be_read_show_two_bonds` | — |
| `R471A-P203` | P2 | L484 (§7-4 침대 결함의 줄) · L548 (§8) | `_end_state` | `test_V72A203_no_forces_from_a_source_that_failed_its_test` | — |
| `R471A-P301` | P3 | L501 · L532 (§7-5) | `read_face_copy` (나머지는 글) | `test_V72A301_one_pair_twice_in_a_copy` · `test_V72A301_another_W_of_the_bed_shows_a_hold_without_breaks` | — |

- `SELF-271` (P3 · 본 세션의 둘째 읽기 · 12-23) = L489 에 한 문장: 비유한 값이 낀 성분은 견주지 않는다 (모듈은 그대로 · 판정 여덟 칸은 어느 쪽이든 HOLD) → `test_V72_a_component_with_a_value_that_is_not_finite_is_not_compared`.
- 그 밖의 새 시험: 규칙이 제 조항에 있고 옛 규칙이 남지 않았다 (`test_V72_the_rules_stand_in_the_text`) · 글의 새 숫자 (`test_V72_the_new_numbers_in_the_text_are_what_the_module_gives`).
- 새 규칙으로 틀리게 된 옛 시험 열여덟을 고쳤다 (판정을 보는 것 열셋 · 글과 지도를 보는 것 다섯 · 까닭 = 메모 §9-3) — 이름은 그대로다.
- 깨끗한 계획 217 파일 · 섞인 계획 214 파일 · 등록 크기 침대의 여덟 칸은 v7.1 과 바이트까지 같다.  표지 · 열 · 파일 수 · 판정선 · 물성 · 팔 · 시드는 바뀌지 않았다.

### 13-2. 줄 지도 (v7.1 = `8f36c9efc` 의 글 → v7.2)

- 1069 줄 → 1094 줄 · 고친 줄 31 · 넣은 줄 25 (L7 · L479 · L853 · L887 · L892 · L899 · L909–L927).
- 밀린 만큼: v7.1 L7 부터 +1 · v7.1 L478 부터 +2 · v7.1 L851 부터 +3 · v7.1 L884 부터 +4 · v7.1 L888 부터 +5 · v7.1 L894 부터 +6 · v7.1 L903 부터 +25.
- 고친 줄: L1→L1 · L3→L3 · L5→L5 · L9→L10 · L203→L204 · L388→L389 · L389→L390 · L398→L399 · L454→L455 · L465→L466 · L466→L467 · L474→L475 · L481→L483 · L482→L484 · L485→L487 · L487→L489 · L489→L491 · L498→L500 · L499→L501 · L524→L526 · L530→L532 · L534→L536 · L539→L541 · L546→L548 · L669→L671 · L670→L672 · L802→L804 · L845→L847 · L846→L848 · L847→L849 · L890→L895.
- 나머지 줄은 v7.1 과 글자 같다 [우리 확인 · 스크립트].
