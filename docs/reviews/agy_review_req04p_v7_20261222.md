[AGY 독립 리뷰] REQ04P-V7-1222 — GO
요청: docs/reviews/rebuttal_req04p_v7_request_20261222.md

## 0. 결론 · 범위 · 실행 환경

- **결론**: **`GO`** (Antigravity 독립 판정 · `Codex verified` 아님 · 이번 회차 Codex 판정문 미열람).
- **결론 범위**: 펠릿 등록 초안 v7 `docs/reviews/w_ad_req04_pellet_prereg_draft_v7_20261222.md` (1,027줄 · sha256 `055119a729c525f6a58e378dee38520054d80a0853f08eaaffe6dc51a06a9a35`), 참고 모듈 `scripts/req04_weak_boundary.py` (1,277줄 · sha256 `b7bba0df98d7e3be568594e2fc9acf92b2bb5169d443cf243c7907b934b76869`), 시험 `scripts/test_req04_weak_boundary.py` (1,891줄 · 101시험 · sha256 `182f3c23144d4880068a7de121c3d2d88eecf3ee2e8c64101ba64df3b74846fe`), v7 지도 `docs/reviews/w_ad_req04_pellet_v7_changes_20261222.md` (260줄 · sha256 `a9c4db16692ffe5910df78f4395b238c660680915aaa3d9ac1fdad30bf78c328`)의 좁은 재확인 통과 `[직접 재현 · 원자료 대조]`.
- **HOLD 미적용 근거 (요청서 §4)**: 등록대로 잰 정상 입력에서 틀린 값·틀린 판정·나가면 안 되는 파일이 나오는 새 P1 반례는 **0건**이다 `[직접 재현]`. 지난 회차 agy 자기 지적 A2 10건은 **10/10 닫힘**, A3 19건은 **17/19 닫힘 · 2/19 부분**(`PA7-03`·`PA7-07`의 잔여 몫은 비정상/변조 입력 P2)이며 P1 둘(`PA7-01`·`PA7-02`)은 모두 닫혔다 `[직접 재현 · 원자료 대조]`. 새로 찾은 P2 4건(`R4V7A-P201`–`P204`)과 P3 1건(`R4V7A-P301`)은 모두 비정상 입력 방어·사본 단독 검증·문장 표지 보완 항목이므로 요청서 §4 기준에 따라 알려진 한계/실행기 전 소폭 정비 권고로 남기고 GO 판정한다.
- **리뷰 핀 및 가지**: `claude/stoic-knuth-NObVQ-backup` 커밋 `a70064b382778a76004b7b140a6cb893ad7c5227` · 로컬 리뷰 가지 `agy/review-req04p-v7-1222` (로컬 커밋 전용 · push 없음 · 기존 파일 무변경) `[직접 재현]`.
- **동결 자산 무변경 확인**: `scripts/req03_trackb_pellet_runner.py` (sha256 `e28abed0f3db94354dd0bd57ee64b8032a8c6a43c3ca2f3ea3bad3e0f5c7a2f4`) 및 `scripts/req03_trackb_bpm_mapping.py` (sha256 `7769c6e93a41352df4f0b0b19663469293a18e7ef01500032e9597232602eff8`)는 0바이트 무변경이며, v6 원본 `docs/reviews/w_ad_req04_pellet_prereg_draft_v6_20261221.md` (836줄 · sha256 `6fd30783887a4834c8f6a6dc4570726366297021ce6a86da3ca1abcd78f06a28`)는 지난 리뷰 핀 `733e1ea63` 대비 §11-6 머리 줄 끝 비준 표지 1줄만 더해졌다 `[직접 재현 · 원자료 대조]`.
- **돌린 Python 판과 판 의존성 표지**:
  - **Python `3.14.10`** (NumPy `2.5.4` 포함): 공식 시험 **101/101 통과**, 틀린 구현 27종 `docs/reviews/w_ad_req04_pellet_v7_preattack_20261222/after_fix/a18_after_fix.py` **27/27 잡음** (커밋 출력 `docs/reviews/w_ad_req04_pellet_v7_preattack_20261222/after_fix/a18_after_fix.txt` 4,110 B와 바이트 일치), 손 예제 39줄 sha256 `57fe6b1df6b131ab12938bf59cfce740bd38a5ae075b02eb6cf1539f43b421f6` (v7 지도 §4 일치), 독립 증거 스크립트 2회 실행 바이트 일치 `[직접 재현]`.
  - **Python `3.12.3`** (표준 라이브러리 전용): 공식 시험 **100 통과 · 1 건너뜀** (NumPy 의존 `test_linear80_is_the_runner_rule`), 손 예제 39줄 sha256 `57fe6b1df6b131ab12938bf59cfce740bd38a5ae075b02eb6cf1539f43b421f6` 일치, 독립 증거 스크립트 출력이 Python `3.14.10`과 4,184 B 바이트 일치 `[직접 재현]`.
  - **Python 판 의존 출력 표지**: 증거 출력 §2의 `v6_q_area` 비교(`k = 10, 50, 90` 모두 `0.5`로 뒤집힘)는 **[Python 3.12+ 내장 `sum` 의존]** 출력이다(`k = 50, 90`은 Python 3.12 이상의 보상 합산 내장 `sum`에서만 뒤집힌다). 반면 v7 모듈의 `area_quantiles`·손 예제 39줄·독립 증거 출력 전체는 정수 공통 눈금과 `decimal`을 써서 Python `3.12.3`과 `3.14.10`에서 바이트까지 같다 `[직접 재현]`.
- **제한 자료 준수**: 요청서 §5의 열지 말 것 목록(순서 추정 문서, 12-07 트랙 B 54런 결과, 12-09 대조 수, 요청3 현황 결과 행, W_ad 23런 ③ 판정, Rint σ 판정 JSON, 코팅 2B 결과, Wave 1H/1G/1F 회수 폴더, 이번 회차 Codex 판정문)은 열지 않았고 검색·이력 명령에서도 제외했으며 `docs/data`·`docs/reviews` 재귀 검색을 하지 않았다. 원장 `docs/reviews/findings.json`은 이번 요청 ID 29건만 선택 조회했다. 서버 접속·DEM 실행 0건 `[직접 재현]`.

---

## 1. Part A — 지난 지적의 닫힘 판정

### A1 (Codex 지적 `R4V6C-P101`–`P302`, `R04VC-P106`)
- **범위 밖 (Codex 반박 창 Part A1 몫)** — 이번 리뷰는 agy 반박 창이므로 A1은 판정하지 않고 열지 않는다 `[원자료 대조]`.

### A2 (agy 자기 지적 10건: **닫힘 10 · 부분 0 · 열림 0**)

| 원장 ID | 등급 | 판정 | 고친 자리 (v7 줄 · 모듈 · 시험) | 확인 내용 및 근거 표지 |
|---|---|---|---|---|
| `R4V6A-P101` | P1 | **닫힘** | v7 L400 (§6-3-6), L444–L449 (§7-3), L485–L486 (§7-4) · 모듈 `TABLE_COLUMNS`(72)·`OUT_TABLE_COLUMNS`(70)·`SENTENCE` · `test_A101_every_required_column_and_the_sentence`, `test_column_lists_are_the_module_lists`, `test_nothing_is_dropped_without_a_reason` | 빠졌던 한정·자격·제외 열 10개 전부 약한 입계 넘김 표에 추가, G-S4-5를 주 넘김과 보고 전용으로 분리, 결과 문장 틀 필수화 및 모듈 자동 생성 확인 `[직접 재현 · 원자료 대조]` |
| `R4V6A-P102` | P1 | **닫힘** | v7 L395–L396 (§6-3-6), L448 (§7-3), L652 (§11 O15), L656 (O19) · 모듈 `area_quantiles`·`canon`·`exact` · `test_A102_exact_shares_at_k10_k50_k90`, `test_A102_face_order_does_not_matter` | 동값 넓이 합산 + 공통 눈금 정수 비교 + `qa_flags` 정의 + 정본 글자 고정. Python `3.12.3`/`3.14.10` 양쪽에서 `v6_q_area`가 `k=10, 50, 90`에서 `0.5`로 뒤집히는 동안(`[Python 3.12+ 내장 sum 의존]`) v7 `area_quantiles`는 정확히 `0.0` (`qa_eq_min`) 반환 `[직접 재현 · 원자료 대조]` |
| `R4V6A-P103` | P1 | **닫힘** | v7 L198 (§4-1), L356 (§6-3-3 (마)), L389·L394·L397 (§6-3-6), L504 (§7-5) · 모듈 `distribution_row`·`COPY_COLUMNS`(39) · `test_A103_same_phi_different_strength`, `test_A103_bonded_row_has_its_own_area` | 줄마다 분모 고정(방위 구간 안쪽 면), `bonded_faces` 자체 넓이 분모 + `dist_na_reason` 4종, 면 사본 39열에 결합별 `bond_ids`·`a_req_um`·`a_used_um`·`F_rc_nN` 및 `sigma_face_MPa` 수록 `[직접 재현 · 원자료 대조]` |
| `R4V6A-P104` | P1 | **닫힘** | v7 L229–L234 (§5), L483 (§7-4), L557 (§8-1), L655 (O18), L659 (O22) · 모듈 `check_radii`·`log_radius_bins` · `test_A104_bad_radius_is_refused_by_name`, `test_A104_grown_radius_changes_nothing_when_mass_is_kept`, `test_log_rule_bound_holds_for_every_bond` | `a_c >= min(R_i, R_j)`(`ac_ge_R`) 및 구간값 `a_used >= min(R_i, R_j)`(`a_used_ge_R`) 이름 붙여 거부, 끌어 옮김 0, 로그 구간 2% 상한 500집합 스트레스 시험 0위반·최소 구간수 검증, 질량보존 `rho_i = 1.64 (R_0/R)^3` 사상 대조 확인 `[직접 재현 · 원자료 대조]` |
| `R4V6A-P201` | P2 | **닫힘** | v7 L388·L390 (§6-3-6), L832 (§12) · 모듈 `phi_area_total_cap1`, `LABELS` `multi_bond` · `test_A201_phi_above_one_is_not_cut`, `test_A201_cut_at_one_is_a_side_column` | `phi_f > 1` (`G_face > W`) 무절삭 유지 + 옆 열 `phi_area_total_cap1` 추가, 다중결합 용량합이 동시 인장 피크보다 25.3–30.0% 큼을 손 예제·한계·`multi_bond` 표지로 명시 `[직접 재현 · 원자료 대조]` |
| `R4V6A-P202` | P2 | **닫힘** | v7 L229 (§5), L484 (§7-4), L515 (§7-5), L574 (§8-2), L658 (O21), L830–L831 (§12) · 모듈 `bond_list_sha256`·`_check_bed` · `test_A202_three_W_runs_share_one_bond_list` | `normal_only` 한정 문구("전단 쪽은 확인 안 됨 · 결합 생존은 네 성분에 다 기댄다")를 두 파일과 문장에 강제, 10 MPa 0회 점검 한계 명시, W 3런 `bond_list_sha256` 일치 강제 확인 `[직접 재현 · 원자료 대조]` |
| `R4V6A-P203` | P2 | **닫힘** | v7 L272, L280–L289 (§5-1 표) | 줄일 후보 ①–⑥마다 줄여도 남길 것 명시(감쇠일 부재 시 `G_eff = N/A`, `(가')`의 `T_n,max` 분포·S3 유효결합 모집단, S5 파단 ID, S6 끝조건, `G_GB`와 `G_face` 분리) `[원자료 대조]` |
| `R4V6A-P301` | P3 | **닫힘** | v7 L303 (§6-2), L442·L449 (§7-3), L611 (§9 E6) · `test_A301_S3_rows_have_fixed_cells` | D3 내부 표 가리킴 수정, S3 행 고정값 명시·시험, E6에 W 0.56 `G_face` 추가, 문헌 가지 카드 3건 git blob 해시 기재(단 본 리뷰 핀 트리에서 카드 본문 자체는 여전히 `[미확인]`) `[직접 재현 · 원자료 대조]` |
| `R04VA-P102` | P1 | **닫힘** | v7 L364, L446 (§7-3), L486 (§7-4) · `test_A101_every_required_column_and_the_sentence` | 약한 입계 넘김 표에 제외 5열(`n_excluded_source`, `n_excluded_geom`, `frac_excluded_geom_S3`, `frac_excluded_geom_S4_increment`, `exclusion_reasons`) 전부 수록 확인 `[직접 재현 · 원자료 대조]` |
| `R04VA-P202` | P2 | **닫힘** | v7 L446 (§7-3), L490 (§7-4), L504 (§7-5) · `test_A101_every_required_column_and_the_sentence` | 약한 입계 넘김 표 및 면 사본 양쪽에 `omitted_repulsion_class` 열 추가 확인(단 문장·`labels` 반영 여부는 C3 `R4V7A-P204`로 별도 기록) `[직접 재현 · 원자료 대조]` |

### A3 (남아 있던 둘 + 내부 사전 공격 17건 = 19건: **닫힘 17 · 부분 2 · 열림 0**)

| ID | 등급 | 판정 | 고친 자리 (v7 줄 · 모듈 · 시험) | 확인 내용 및 근거 표지 |
|---|---|---|---|---|
| `PA7-01` | P1 | **닫힘** | v7 L453–L478, L481–L486 (§7-4), L495–L497 (§7-5), L570, L660, L835 · 모듈 `decide`·`package`·`REASONS`(20) · `test_PA01_*`, `test_G1_*`–`test_G6_*`, `test_all_72_cells_of_a_clean_campaign_are_GO` | 사람 판정 입력 칸 완전 제거, 측정값(`RunInput`, `Tests`)만으로 72칸(+계획 외 런) 판정·전 사유 계산, verdicts.csv 17열 생성 및 GO 칸 전용 파일 생성 확인 `[직접 재현 · 원자료 대조]` |
| `PA7-02` | P1 | **닫힘** | v7 L400 (§6-3-6), L485 (§7-4), L493 (§7-5) · 모듈 `SENTENCE`·`sentences` · `test_PA02_*`, 손 예제 26 | 전 면·결합 있는 면 2행 × 수·넓이 2가중을 항상 함께 담은 고정 틀 `SENTENCE`를 모듈이 __sentences.txt 8줄로 생성하며 v7 본문과 글자까지 일치 `[직접 재현 · 원자료 대조]` |
| `PA4-05` | P1 | **닫힘** | v7 L343, L446 (§7-3), L486 (§7-4) · 모듈 `_end_state` L945–L953 · `test_A101_*`, `test_G6_exclusions_and_survivors` | 제외 5열 주 넘김 표 수록, 결합별 복수 사유 집계 및 출처 사유 우선(`only_geo` 분리, 출처 사유 1건 이상 시 `exclusion_source` HOLD) 확인 `[직접 재현 · 원자료 대조]` |
| `PA4-07` | P2 | **닫힘** | v7 L440 (§7-3), L484 (§7-4 G-S4-4) · 모듈 `wcheck_status` L692–L706 · `test_C104_normal_only_needs_a_normal_that_was_compared` | `normal_only`가 법선 `Fn` 통과를 전제하고 `Fn` 미비교 시 `wcheck_normal_na` / `normal_na`로 분리됨 확인 `[직접 재현 · 원자료 대조]` |
| `PA7-03` | P2 | **부분 (잔여 P2)** | v7 L229, L395, L454, L479 · 모듈 `check_run`·`check_radii`·`_bonds` · `test_PA03_*`, `test_garbage_is_a_technical_hold_not_a_crash` | 불량 반경 사유별 순서무관 집계, `a_used_ge_R`·`ac_not_a_number` 명문화, 넓이 0 면 제외·표지 및 일반 깨진 입력의 `input_defect` HOLD는 닫혔으나, 중복 `bond_id` 및 음수 `bond_id = -1`에서 `package`가 HOLD 대신 미포착 예외로 중단됨 → `R4V7A-P201` (P2) `[직접 재현]` |
| `PA7-04` | P2 | **닫힘** | v7 L484 (§7-4), L654 (O17), L660 (O23) · 모듈 `_check_bed` L990–L1021 · `test_G4_PA04_*`, `test_PA04_the_comparison_arm_follows_the_main_arm` | 짝에 든 무파단 런만 `pass`, 비교 팔이 주 팔의 `wcheck_fail`·`wcheck_tech_hold` 둘 다 추종함 확인 `[직접 재현 · 원자료 대조]` |
| `PA7-05` | P2 | **닫힘** | v7 L337 (§6-3-2), L482 (§7-4) · 모듈 `force_test`·`_sources` · `test_PA05_the_test_of_the_source_that_was_used` | 실제 사용 `force_source`의 시험 짝만 판정(미사용 경로 실패 미혼입) 확인 `[직접 재현 · 원자료 대조]` |
| `PA7-06` | P2 | **닫힘** | v7 L425, L448, L487, L490, L506–L518 · 모듈 `LABELS`(9)·`cell_labels` · `test_PA06_*` | 9종 표지·`pressure_history`·`omitted_repulsion_class`·`area_basis`·`n_bed_GO`가 면 사본과 표 두 파일에 모두 수록됨 확인(추가 표지 누락 여부는 C3 `R4V7A-P204`에서 별도 논의) `[직접 재현 · 원자료 대조]` |
| `PA7-07` | P2 | **부분 (잔여 P2)** | v7 L397, L483, L521, L537 · 모듈 `open_cells`·`_faces`·`read_face_copy` · `test_PA07_*`, `test_G3_PA07_*` | `_faces`의 `open_cells(c.cells, ...)` 검사는 닫혔으나, `read_face_copy` L1250–L1251이 `population == "inner"` 존재 여부만으로 입자 경계 여부를 역추정하므로 경계 입자로만 둘러싸인 안쪽 입자의 z-법선 면 누락을 놓침 → `R4V7A-P203` (P2) `[직접 재현]` |
| `PA7-08` | P2 | **닫힘** | v7 L397 (§6-3-6) · 모듈 `_faces` L848–L849 · `test_G3_numbers_of_the_faces_and_particles`, 손 예제 29 | `_faces`에서 `|n|^2 = 1 +- 1e-12` 이탈 시 `input_defect/normal_not_unit` HOLD 처리 확인(단 `read_face_copy` 단독 검증 시 미검사는 `R4V7A-P203` P2로 기록) `[직접 재현 · 원자료 대조]` |
| `PA7-09` | P2 | **닫힘** | v7 L444, L491, L501 (§7-5) · 모듈 `INSIDE_COLUMNS`·`OUT_TABLE_COLUMNS` · `test_PA09_*`, `test_C106_PA09_*` | 외부 표(70열) 및 문장에서 `n_break_S4_interval`·`n_entry_alive` 제거, 내부 표(72열)에만 유지 확인 `[직접 재현 · 원자료 대조]` |
| `PA7-10` | P2 | **닫힘** | 시험 `test_PA10_*`, `docs/reviews/w_ad_req04_pellet_v7_preattack_20261222/after_fix/a18_after_fix.py` | 등록 글 독립 재계산기 `Text` 대조·수기 검증·101/101 통과 확인. `docs/reviews/w_ad_req04_pellet_v7_preattack_20261222/after_fix/a18_after_fix.py` 직접 재실행 결과 **27/27 잡음**, 커밋 출력 `docs/reviews/w_ad_req04_pellet_v7_preattack_20261222/after_fix/a18_after_fix.txt`와 4,110 B 바이트 일치 `[직접 재현]` |
| `PA7-11` | P3 | **닫힘** | v7 L116, L231, L236, L339, L607, L833 · `test_new_numbers_in_the_text_are_what_the_module_gives`, 손 예제 08·10 | 2% 구간 바깥쪽 1회 반올림 수치(`0.9611–1.0404`, `0.9707–1.0302`, `12.25–13.28`, `24.02–26.01`, `6.55–6.96`) 본문·시험 일치 확인 `[직접 재현 · 원자료 대조]` |
| `PA7-12` | P3 | **닫힘** | v7 L231 (§5) · 모듈 `log_radius_bins` L258–L273 · `test_PA12_edges_of_the_rule`, `test_log_rule_is_the_smallest_number_of_bins`, 손 예제 25 | 구간 수 하한 시작·1씩 증가·동일 반경 1구간·딱 2% 허용·경계 동점 위 구간(`bisect_right`) 글·코드 일치 확인 `[직접 재현 · 원자료 대조]` |
| `PA7-13` | P3 | **닫힘** | v7 L500 (§7-5) · `test_PA13_C102_nothing_of_the_other_state_is_in_the_copy` | 2.5 vs 3.0 바이트 불변 범위 구분 명문화 및 `hold_2p5` HOLD 상황에서 `hold_3p0` 3파일 바이트 불변 재현 확인 `[직접 재현 · 원자료 대조]` |
| `PA7-14` | P3 | **닫힘** | v7 L867 (§13), L885–L906 (§14-7) | §13의 "값이 바뀌는 곳"을 §14-7의 '바뀜' 행 전부와 일치시켜 수정 완료 `[원자료 대조]` |
| `PA7-15` | P3 | **닫힘** | v7 L396 (§6-3-6), L524·L531 (§7-5) · `test_PA15_ordinary_double_arithmetic_differs_only_in_the_last_digit` | 수신측 재계산 허용폭 상대 차 `1e-12` 및 분위 재계산 기준(사본에 적힌 글자) 명문화 확인 `[직접 재현 · 원자료 대조]` |
| `PA7-16` | P3 | **닫힘** | v7 L396 (§6-3-6) · 모듈 `canon`·`bond_list_sha256` · `test_PA16_one_number_has_one_text`, `test_A202_*` | 값당 정본 글자 1개(`0.050`·`5e-2` → `0.05`)·비왕복 25자리 거부·`bond_list_sha256` 표기 불변 확인 `[직접 재현 · 원자료 대조]` |
| `PA7-17` | P3 | **닫힘** | v7 지도 L5 · `test_PA17_the_map_carries_the_fingerprint_of_this_text` | v7 지도 L5의 v7 sha256 `055119a7...`이 실제 파일과 일치하며 시험으로 잠금됨 확인 `[직접 재현 · 원자료 대조]` |

---

## 2. Part B — 새 모듈과 v7 글 질문 답 (`C1`–`C3` · `Q-D`)

### C1 (넘김 사본: 재구성 가능성 및 HOLD 비누출)
- **면 사본만으로 표의 분포 칸 재구성 가능 여부**: **예 (정상 출력에서 오차 0)**. 독립 증거 스크립트에서 주 팔(`P100_s311_W0.28_main__hold_2p5`)과 비교 팔(`P400_s419_W0.11_comp_fixed025__hold_3p0`)의 __faces.csv만 읽어 `read_face_copy` → `distribution_row` 및 `n_bond_S3`/`n_break_cum_since_S3` 합산으로 __table.csv 32행 전수 대조한 결과 불일치 **0건**(`C1_copy_to_table_rebuilt_mismatches=0`)을 확인했다 `[직접 재현]`. 또한 `_cell_files` L1182가 내보내기 직전 `read_face_copy(faces, sha) == recs` 자기 검증을 강제한다 `[원자료 대조]`.
- **HOLD 칸 정보 비누출**: **확인됨**. `package`는 `decide`가 `GO`로 판정한 칸에만 3파일(__faces.csv, __table.csv, __sentences.txt)을 생성하며, 비-GO 칸은 verdicts.csv에 판정·사유·개수·`n_bed_GO`만 남기고 파일·해시 칸을 비운다. `hold_2p5`를 `exclusion_source` HOLD로 만든 합성 반례에서 2.5 파일 생성은 0건이었고, 결합 31이 2.5 구간에서 끊기든 3.0 구간에서 끊기든 `hold_3p0`의 3파일은 바이트까지 동일했다(`C1_hold2p5_emitted_files=0`, `hold3p0_byte_identical_across_2p5_vs_3p0_break=True`) `[직접 재현]`. 외부 표 70열에서 구간 파단 2열(`n_break_S4_interval`, `n_entry_alive`)을 뺀 설계(`PA7-09`)도 2.5 HOLD 칸 역산 누출을 막는다.
- **잔여 P2 (수신측 사본 단독 검증 한계)**: 정상 `package`가 만든 사본 자체는 `_faces`의 완전한 검사를 거치므로 문제없으나, 수신측이 변조·누락된 CSV를 `read_face_copy`로 단독 검사할 때 (a) 경계 입자로만 둘러싸인 안쪽 입자의 z-법선 면 누락, (b) 음수 `n_broken_cum = -1`, (c) `A/2`·`2n`으로 `A*n`을 보존한 비단위 법선을 놓친다 → **`R4V7A-P203` (P2)** `[직접 재현]`.

### C2 (판정: `decide` ↔ §7-4, 파일 누락/오반출, `log_radius_bins` 2% 상한)
- **§7-4 20개 사유 및 조건 반영**: `REASONS` 20개(N/A 11 · HOLD 9)의 이름·종류·뜻이 v7 §7-4 L456–L477과 글자까지 일치하며, `decide`가 G-S4-1–6 조건과 `HOLD > N/A > GO` 결합 규칙을 누락 없이 구현한다 `[직접 재현 · 원자료 대조]`.
- **정상 입력에서 오반출/무사유 누락 없음**: 72개 계획 칸 전부와 계획 외 런(`internal_only`, `not_in_plan`)이 빠짐없이 verdicts.csv에 1줄씩 기록된다. 정상 물리 극단 사례인 **S4 전 결합 100% 파단**(`hold_3p0`에서 S3 결합 8건 전원 파단)에서도 `GO` 판정, `all_faces` `phi_p10 = 0.0`·`ub_broken_count_frac = 4/6 (0.6666666666666666)`, `bonded_faces` `dist_na_reason = no_bonded_face_in_bin;bonded_only_row`로 약한 꼬리를 지우지 않고 정상 반출함을 직접 재현했다 `[직접 재현]`. 비교 팔(`comp_fixed025`)의 `F_rc` 불일치, 열린 칸, 주 팔 `wcheck_fail`, 주 팔 `wcheck_tech_hold`도 모두 HOLD로 차단된다 `[직접 재현]`.
- **`log_radius_bins` 2% 상한**: 무작위 492집합 + 경계/극단 8집합 = **500집합** 스트레스 시험에서 모든 결합의 정확한 분수 상대오차가 `2%` 이하(`bound_violations = 0`)이고, `n_bins >= 2`인 모든 집합에서 `n_bins - 1`은 2%를 못 채움(`non_minimal = 0`)을 확인했다 `[직접 재현]`.
- **잔여 P2 (비정상 입력 방어)**: 일부러 망가뜨린 입력에서 (1) 중복 `bond_id` 또는 음수 `bond_id = -1`이 `package` 미포착 예외(`bond_face_mismatch`)를 일으킴 → **`R4V7A-P201` (P2)**, (2) 비교 팔의 `setup`이 전혀 검사되지 않아 `setup = None`/쓰레기값이어도 GO로 6파일이 나가며 `_setup`이 `mpi = True`(bool)를 허용함 → **`R4V7A-P202` (P2)** `[직접 재현]`.

### C3 (문장 · 표지: W 점검 차례 · O23 · 결과 문장 · 표지 9종)
- **W 점검 처분 차례 및 O23**: `wcheck_status` L692–L706은 `fail` > `wcheck_normal_na` > `normal_only` > `four` 순서를 정확히 따르며 `Fn = na`와 `Fs = exceed`가 동시 발생해도 `('fail', 'normal_na')`로 넘음을 숨기지 않는다 `[직접 재현]`. 비교 팔이 같은 침대 주 팔의 `wcheck_fail`뿐 아니라 `wcheck_tech_hold`까지 따르는 규칙(O23 · 1저자 확인 대기)은 같은 실행 환경·결합 계수 결함이 비교 팔에 전파될 위험을 보수적으로 막아 일관적이다 `[원자료 대조 · 추론]`.
- **결과 문장 (§6-3-6)**: `SENTENCE`가 전 면·결합 있는 면 두 행과 수·넓이 두 가중, 누적 파단 짝, `labels`, `LIMIT_STATEMENT`를 고정 형식으로 출력하므로 행·가중 선택에 따른 오독을 차단한다 `[직접 재현]`. 사소한 표현 정비 2건(경계 행의 `N/A %` 출력, `no_face` 결합만 파단 시 행 수준 `0 / 5`와 런 수준 표지 `파단 1 건`의 범위 구분)은 **`R4V7A-P301` (P3)**에 적는다.
- **표지 9종 (§7-5 `LABELS`)**: `output`, `comparison`, `proxy`, `few_beds`, `no_check`, `normal_only`, `survivors`, `multi_bond`, `zero_area` 9종이 v7 L508–L518과 글자까지 일치한다. 그러나 v7 §7-2 L425가 함께 옮기라고 요구한 `omitted_repulsion_class = pure_bond_network`와 §6-3-6 L388·§12 L832의 주요 기하 경고인 `n_face_phi_gt1 > 0` (`G_face > W`, 손 예제 최대 `3.33 W`)가 9종 `LABELS` 및 __sentences.txt에 빠져 있어, §7-5 L532 안내대로 문장만 그대로 인용하면 두 한정이 누락된다 → **`R4V7A-P204` (P2)** `[직접 재현 · 원자료 대조]`.

### Q-D (일반 점검: v7 지도 §5-2 (가)–(사) · §6 네 읽기 · 실행기 유의점)
- **새 P1 반례 없음 (0건)**: v7의 정의·분모·부호·한정·넘김 자격을 정상 입력에서 뒤집는 P1 반례는 찾지 못했다 `[직접 재현 · 원자료 대조]`.
- **v7 지도 §5-2 (가)–(사) 검토**: (가) 침대별 로그 눈금 차(최대 4% · 최소 반경 상향 2% 이내), (나) `normal_only` 넘김(1저자 비준 Q3), (다) 사본 용량 0.77 GB(gzip 0.13 GB), (라) F0-5 `bond_list_sha256` 대조, (마) 모듈이 알 수 없는 실행기 오류(§12 L835), (바) 다분산 Laguerre 칸 닫힘 `1e-12` 허용폭 미실측(§8 ③ L537에서 F0 전 단위 시험으로 잠금), (사) 한 침대 판정 변경 시 같은 `(arm, P_fab, W, state)` 묶음의 `n_bed_GO`·`n = {n}` 재계산 필요 — 모두 문서에 투명하게 적혀 있으며 추가 모순은 없다 `[원자료 대조]`.
- **v7 지도 §6 모듈이 고른 읽기 4건 검토**: ① 기록 101개 초과 유지도 `(ㄱ)` 불충족, ② `s_0` 앞 미판독 기록 1건도 `(ㄱ)` 불충족, ③ 미기재 `setup`은 `wcheck_tech_hold`, ④ 중복 계획 런은 `duplicate_run` HOLD — 넷 다 보수적이며 정직한 정상 입력을 불필요하게 거절하지 않는다 `[원자료 대조 · 추론]`.
- **향후 실행기(아직 없음) 작성 시 실무 유의점 2건**: (1) `_bonds` L904–L905는 `F_rc_nN`을 `critical_force_nN`의 `%.12e` 출력과 정확히 대조하므로, 실행기는 `bond_coeff`에 기록한 `%.12e` 글자 그대로를 `RawBond.F_rc_nN`에 넘겨야 한다(원시 float64 `repr`을 넘기면 `coefficient_mismatch` HOLD 가능 · §7-5 L502에 부합) `[원자료 대조]`. (2) `settle` L638은 `s_0` 이전 램프 구간까지 포함해 전체 `records`가 100걸음 등간격일 것을 요구하므로, 실행기가 S4 전 구간을 100걸음 간격으로 기록해야 한다 `[원자료 대조]`.
- **미확인 잔여 1건**: v7 L303의 문헌 가지 카드 3건(`perera2024`, `ning2023`, `song2025`)은 git blob 해시가 추가되었으나 리뷰 핀 트리에 파일이 없어 인용 수치 대조는 `[미확인]`이다.

---

## 3. 새 지적 목록 (P1 0건 · P2 4건 · P3 1건)

요청서 §4 등급 기준("등록대로 잰 정상 입력에서 틀린 값·틀린 판정·나가면 안 되는 파일이 나오면 P1 · 입력을 일부러 망가뜨려야만 나오는 것은 P2 이하 · 문장·이름 = P3")을 그대로 적용했다. 아래 5건은 모두 비정상·변조 입력 또는 문장/표지 보완 항목이므로 HOLD 사유가 아니다.

### `R4V7A-P201` [P2 · C2 / `PA7-03` 잔여] 중복 `bond_id` 및 음수 `bond_id = -1` 입력 시 `package`가 HOLD 대신 미포착 예외로 중단
- **자리**: `scripts/req04_weak_boundary.py` L873–L877, L913–L916 (`_bonds`), L1204 (`package`), L1239 (`read_face_copy`).
- **반례**:
  1. 정상 런의 결합 목록에서 두 번째 결합의 ID를 첫 번째 결합과 같은 `31`로 복제(`bond_id` 중복).
  2. 두 결합 `(31, 32)`이 걸린 면에서 결합 `32`가 파단되고 생존 결합 `31`의 ID가 `-1`인 입력.
- **재현 명령**: `python3 -B docs/reviews/agy_req04p_v7_evidence_20261222/verify_req04p_v7.py` (출력 §4 `R4V7A-P201a_dup_bond_id`, `R4V7A-P201b_neg_bond_id`).
- **기대값 vs 실제값**:
  - 기대값: `PA7-03`(v7 L479)대로 깨진 입력은 묶음 전체 크래시 없이 해당 런의 기술 HOLD(`input_defect`)로 판정되고 나머지 정상 칸의 반출은 완료되어야 한다.
  - 실제값: 반례 1은 `decide`가 `HOLD` (`input_defect/bond_pair:1`)를 반환했음에도 `_bonds` L916이 중복 ID가 든 `c.run`을 그대로 만들고 `package` L1204가 HOLD 칸에도 무조건 `face_records(c.run, s)`를 호출해 `WeakBoundaryError: bond_face_mismatch`로 묶음 전체가 중단된다. 반례 2는 `read_face_copy` L1239가 파단 자리 채움용 임시 결합에 `Bond(-1 - m, ...)`을 부여해 생존 결합 `bond_id = -1`과 충돌하면서 같은 예외로 중단된다 `[직접 재현]`.
- **등급 근거**: 정상 LAMMPS 출력은 양의 고유 `bond_id >= 1`을 가지므로 비정상 입력 방어(P2).
- **고칠 제안**: `_bonds`에서 `bond_id <= 0` 및 중복/불량 쌍을 만나면 `bad_bond = True`로 표시해 `c.run` 생성을 생략하고, `read_face_copy` 임시 파단 ID는 `min(0, min_live_id) - 1 - m`처럼 생존 ID와 겹치지 않게 잡는다.

### `R4V7A-P202` [P2 · C2 / C3] 비교 팔(`comp_fixed025`) `setup` 미검사 및 `_setup`의 `mpi = True`(bool) 통과
- **자리**: `scripts/req04_weak_boundary.py` L993–L996 (`_check_bed`), L1029 (`_setup`).
- **반례**:
  1. `comp_fixed025` 런에 `setup = None` 또는 `setup = ("BAD", -1, "nan")`을 넣음.
  2. `comp_fixed025` 또는 `main` 3런 모두에 `setup = (exe_sha, True, "2.5e-05")`(`mpi = True`, Python에서 `isinstance(True, int)`가 참)을 넣음.
- **재현 명령**: `python3 -B docs/reviews/agy_req04p_v7_evidence_20261222/verify_req04p_v7.py` (출력 §4 `R4V7A-P202_*`).
- **기대값 vs 실제값**:
  - 기대값: 실행본 해시·MPI 분할 수·dt가 빠졌거나 형식이 깨진 런은 `input_defect` 또는 `wcheck_tech_hold`로 HOLD되어 파일이 나가지 않아야 하며, `bool`은 정수로 받지 않아야 한다.
  - 실제값: `_check_bed` L993이 `main.values()`의 `setup`만 검사하고 `comp`의 `setup`은 아예 읽지 않아, `comp_fixed025`가 `setup = None`이나 `("BAD", -1, "nan")`이어도 두 유지 모두 **`GO`**로 판정되고 외부 파일 6개가 생성된다. 또한 `mpi = True`는 `main`과 `comp_fixed025` 모두 **`GO`**로 통과한다 `[직접 재현]`.
- **등급 근거**: 정상 실행기는 유효한 `(exe_sha256, int_mpi, dt)`를 기록하므로 비정상 입력 방어(P2).
- **고칠 제안**: `_setup`에서 `not isinstance(mpi, bool)`을 추가하고, `_sources`(또는 `_check_bed`)에서 `comp`의 `_setup(comp.ri.setup)`에 `None`이 있으면 `input_defect`(`bad_setup`)로 HOLD한다.

### `R4V7A-P203` [P2 · C1 / `PA7-07` 잔여] `read_face_copy` 단독 검증 시 경계 둘러싸인 안쪽 입자 면 누락·음수 파단·비단위 법선 미검출
- **자리**: `scripts/req04_weak_boundary.py` L1221–L1254 (`read_face_copy`).
- **반례**:
  1. 8입자 닫힌 합성 침대(입자 1만 `boundary = False` 안쪽 입자, 이웃 2–8은 모두 `boundary = True` 경계 입자)에서 `package`로 만든 정상 CSV에서 입자 1의 z-법선 면 103 `(1, 5)` 행을 삭제하고 새 sha256으로 `read_face_copy` 호출.
  2. 정상 CSV의 2결합 행(`31;32`)을 `n_bond_S3=1, n_alive=2, n_broken_cum=-1`로 변조 후 새 sha256으로 `read_face_copy` 호출.
  3. 정상 CSV의 미결합 행 하나에서 `A_GB_um2`를 절반(`A/2`), `(n_x, n_y, n_z)`를 2배(`2n`, `|n| = 2`, `A*n` 보존)로 변조 후 새 sha256으로 `read_face_copy` 호출.
- **재현 명령**: `python3 -B docs/reviews/agy_req04p_v7_evidence_20261222/verify_req04p_v7.py` (출력 §4 `R4V7A-P203a_*`, `R4V7A-P203bc_*`).
- **기대값 vs 실제값**:
  - 기대값: v7 §7-5 L521("받은 쪽도 같은 함수로 사본 하나를 확인할 수 있다 (줄이 빠지거나 겹치면 거부한다)")대로 세 변조 모두 거부되어야 한다.
  - 실제값: (1) 실제 경계 표시로 `open_cells(cells_8, faces_8_drop)`은 `[1]`을 잡지만, `read_face_copy` L1250–L1251은 `population == "inner"`인 면의 양 끝점만 안쪽 입자로 역추정하므로 입자 1을 경계 입자(`True`)로 오판해 z-성분 닫힘 검사를 건너뛰고 **10/11 면 CSV를 통과**시킨다. (2) `n_broken_cum = -1`도 `n0 == n_alive + dead`(`1 == 2 + (-1)`)만 검사해 통과. (3) `|n| = 2`도 `read_face_copy`가 단위 벡터 검사를 수행하지 않아 통과 `[직접 재현]`.
- **등급 근거**: 정상 2,112입자 침대에서 `package`가 내보내는 사본은 `_faces` 단계에서 실제 `c.cells`와 `|n|^2 = 1`을 이미 검증하므로 정상 출력에 영향 없음(변조 사본 단독 검증 방어, P2).
- **고칠 제안**: `read_face_copy`에 `dead >= 0`·`n_alive >= 0`·`|n|^2 = 1 +- 1e-12`·전역 `bond_id` 고유성·행 간 `run_id`/`state`/`W_Jm2` 일관성 검사를 추가하고, 경계 입자로만 둘러싸인 안쪽 입자 역추정 한계는 §7-5 L521 또는 `read_face_copy` 독스트링에 한 줄 적는다(입자별 `boundary_i`/`boundary_j` 없이는 CSV 단독으로 100% 구분 불가).

### `R4V7A-P204` [P2 · C3] 결과 문장(__sentences.txt)과 9종 `LABELS`에 `omitted_repulsion_class = pure_bond_network` 및 `n_face_phi_gt1 > 0` (`G_face > W`) 누락
- **자리**: `docs/reviews/w_ad_req04_pellet_prereg_draft_v7_20261222.md` §6-3-6 L400, §7-2 L425, §7-5 L506–L518, L532 · `scripts/req04_weak_boundary.py` L1069–L1088, L1133–L1137.
- **반례**: 시험 침대의 GO 칸 `P400_s419_W0.11_comp_fixed025__hold_3p0` (`omitted_repulsion_class = pure_bond_network`, `n_face_phi_gt1 = 2`).
- **재현 명령**: `python3 -B docs/reviews/agy_req04p_v7_evidence_20261222/verify_req04p_v7.py` (출력 §4 `R4V7A-P204_sentence_omissions`).
- **기대값 vs 실제값**:
  - 기대값: §7-5 L532가 "글로 인용할 때는 __sentences.txt의 줄을 그대로 쓴다"고 안내하고 §7-2 L425가 등급(`omitted_repulsion_class`) 동반 표기를 요구하며 §12 L832가 `phi_f > 1` (`G_face > W`)을 주요 한계로 꼽으므로, 두 조건이 켜진 칸은 문장/표지에도 드러나거나 문장 인용 규칙에 병기 안내가 있어야 한다.
  - 실제값: 표와 면 사본의 별도 열에는 값이 기록되지만, `labels` 열과 __sentences.txt에는 `pure_bond_network`도 `phi_f > 1` (`n_face_phi_gt1 = 2`)도 전혀 나타나지 않는다(`pure_bond_network_in_labels=False`, `pure_bond_network_in_sentence=False`, `phi_gt1_in_sentence=False`) `[직접 재현]`.
- **등급 근거**: 두 CSV 파일의 전용 열에는 값이 빠짐없이 들어 있고 문장 틀 자체는 v7 본문과 일치하므로 비차단(P2).
- **고칠 제안**: §7-5 L532 8번에 "문장을 인용할 때 표의 `omitted_repulsion_class`가 `pure_bond_network`이거나 `n_face_phi_gt1 > 0`이면 함께 적는다" 한 줄을 더하거나, 차기 정비 시 `LABELS`에 두 조건부 표지를 추가한다.

### `R4V7A-P301` [P3 · Q-D / C1 / C3] 사소한 경계값·문장 서식 정비 3건
- **자리**: `scripts/req04_weak_boundary.py` L150–L152 (`_value`), L1135·L1160 (`sentences`), L1087 (`cell_labels`).
- **반례 및 재현**: `python3 -B docs/reviews/agy_req04p_v7_evidence_20261222/verify_req04p_v7.py` (출력 §4 `R4V7A-P301_minor`):
  1. `_value` L152가 유한 `float`에 `canon` 범위 검사를 건너뛰어 `area_quantiles([1e-305, 1.0], [1, 99], (90,))`는 `1.0`으로 통과하는 반면 문자열 입력 `["1e-305", "1.0"]`은 `out_of_range`로 거부되며, `[-0.0, 0.0, 1.0]`에서 `Quantile.value`에 `-0.0`(부호 비트 `-1.0`)이 남는다 `[직접 재현]`.
  2. 경계 낀 면의 결과 문장(__sentences.txt 5–8줄)이 `"결합 없는 면 = 수 N/A % · 넓이 N/A %"`처럼 `N/A` 뒤에 `%`를 붙인다 `[직접 재현]`.
  3. `no_face`(또는 `zero_area`) 결합(결합 38)만 파단된 정상 런에서 문장 본문은 행 수준 `S3 뒤 누적 파단 0 / S3 결합 5`(안쪽) · `0 / 2`(경계)를 적고, 같은 문장 괄호 안 `labels`는 런 전체 `생존 결합 한정 (S3 뒤 파단 1 건)`을 적어 0건과 1건이 한 문장에 나란히 보인다(수학적으로는 행 수준 대 런 전체로 모순이 없으나 독자가 오독할 수 있다) `[직접 재현]`.
- **고칠 제안**: (1) `_value`에서 `float(canon(x))` 통일(성능이 필요하면 `abs(x)` 범위와 `x or 0.0`만 추가), (2) 경계 문장 서식에서 `N/A`일 때 `%` 생략, (3) `LABELS`의 `survivors` 문구를 `생존 결합 한정 (런 전체 S3 뒤 파단 {n} 건)`으로 명확화.

---

## 4. 고칠 문장 제안 요약 (비차단 · 선택 정비)

- v7 §7-5 L521 (또는 모듈 `read_face_copy` 독스트링): "단독 사본 검증은 `population == inner`인 면의 끝점만 안쪽 입자로 복원하므로, 경계 입자로만 둘러싸인 안쪽 입자의 z-법선 면 누락은 입자 경계 표가 없는 사본 단독으로는 구분하지 못한다(생성 단계 `_faces`에서는 전체 입자 경계 표로 확인한다)."
- v7 §7-5 L532 8번 끝: "글로 인용할 때는 결과 문장(__sentences.txt)의 줄을 그대로 쓰되, 표의 `omitted_repulsion_class`가 `pure_bond_network`이거나 `n_face_phi_gt1 > 0`이면 함께 적는다."
- v7 §7-5 L516 (`LABELS` `survivors`): `생존 결합 한정 (S3 뒤 파단 {n} 건)` → `생존 결합 한정 (런 전체 S3 뒤 파단 {n} 건)` (`no_face`/`zero_area` 결합만 파단된 경우 행 파단 `0`과의 오독 방지).
- 손상 발생·회피를 노린 강도·물성·문턱 조정 제안: **0건** (요청서 §4 준수).

---

## 5. 닫지 않은 것 (범위 밖)

1. **Codex Part A1** (`R4V6C-P101`–`P302`, `R04VC-P106`) — Codex 반박 창 몫.
2. **1저자 결정 자체** (면마다 한 줄, 무손실 글자, `normal_only` 표지 부착 넘김, 로그 간격 2%, 주 팔 `a_c`, 런 40) 및 **1저자 확인 대기 2건** (O23 비교 팔의 `wcheck_tech_hold` 추종, 승인 뒤 커진 넘김 꼴 39열/70열/문장/판정목록).
3. **봉인 · F0 · 실행 · GO · 실행기 작성 · `R04PC-P101`** (봉인 시 1저자 확인표 고정) 및 **실제 `a_c` 범위·파단 수·다분산 Laguerre 칸 닫힘 오차 실측** (F0 전 단위 시험 몫).
4. **보이드 주변 응력·손상 판정** (연속체 몫) 및 **요청 3 (트랙 B) 러너·사상 변경** (동결).
5. **문헌 가지 카드 3건 본문 대조** (`perera2024`, `ning2023`, `song2025`, v7 L303) — 본 리뷰 핀 트리에서 파일 부재로 `[미확인]`.

---

## 6. 돌린 명령과 결과

| # | 명령 (리포 루트 · 표준 라이브러리 / 로컬 환경 · 서버 0) | Python 판 | 결과 | 표지 |
|---|---|---|---|---|
| 1 | `python -B scripts/test_req04_weak_boundary.py` | `3.14.10` (NumPy `2.5.4`) | `Ran 101 tests in 3.632s — OK` | 직접 재현 |
| 2 | `python3 -B scripts/test_req04_weak_boundary.py` | `3.12.3` (stdlib) | `Ran 101 tests in 3.849s — OK (skipped=1)` | 직접 재현 |
| 3 | `python -B scripts/test_req04_weak_boundary.py --examples` (양 판 모두) | `3.14.10` · `3.12.3` | 39줄 · sha256 `57fe6b1df6b131ab12938bf59cfce740bd38a5ae075b02eb6cf1539f43b421f6` (v7 지도 §4 일치) | 직접 재현 |
| 4 | `python -B docs/reviews/w_ad_req04_pellet_v7_preattack_20261222/after_fix/a18_after_fix.py .` | `3.14.10` | `caught 27 of 27` · `docs/reviews/w_ad_req04_pellet_v7_preattack_20261222/after_fix/a18_after_fix.txt` (4,110 B)와 바이트 일치 | 직접 재현 |
| 5 | `python -B docs/reviews/agy_req04p_v7_evidence_20261222/verify_req04p_v7.py` (2회 + 3.12.3 1회) | `3.14.10` (×2) · `3.12.3` (×1) | 3회 모두 `rc=0`, `stderr=0 B`, 4,184 B 바이트 일치 · sha256 `4fd38c8a9d1199365d7b773b95a9b0343dcdd314e60a8377d0121b73dcd35b61` | 직접 재현 |

- **증거 파일**:
  - `docs/reviews/agy_req04p_v7_evidence_20261222/verify_req04p_v7.py`
  - `docs/reviews/agy_req04p_v7_evidence_20261222/verify_req04p_v7_output.txt` (sha256 `4fd38c8a9d1199365d7b773b95a9b0343dcdd314e60a8377d0121b73dcd35b61`)
