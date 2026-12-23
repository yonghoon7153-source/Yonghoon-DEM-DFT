[AGY 독립 리뷰] REQ04P-V71-1223 — GO
요청: docs/reviews/rebuttal_req04p_v71_request_20261223.md

## 0. 결론 · 범위 · 실행 환경

- **결론**: **`GO`** (Antigravity 독립 판정 · `Codex verified` 아님 · 이번 회차 Codex 판정문 미열람).
- **결론 범위**: 펠릿 등록 초안 v7.1 `docs/reviews/w_ad_req04_pellet_prereg_draft_v7_20261222.md` (1,069줄 · 330,157 B · sha256 `4c1f8388fd28696d433c283d42bf939d4e357fa493e85fc5ffa3029db80e0dde`), 참고 모듈 `scripts/req04_weak_boundary.py` (1,563줄 · 98,293 B · sha256 `54644c9cb15f0654b7274998eea93dbccc9140e0dd8c808f22a0ad93971a5ada`), 시험 `scripts/test_req04_weak_boundary.py` (3,214줄 · 162시험 · 286,185 B · sha256 `0b863a1b0bba5918a3fb78be8df43e67adf4036a906f432c689dc1c98f564a73`), 지도 `docs/reviews/w_ad_req04_pellet_v7_changes_20261222.md` (346줄 · 56,530 B · sha256 `b11e076a88f234a83566ed25573e673be7ec08061494bdc3c9f0d52c14f416d7`), 고침 메모 `docs/reviews/w_ad_req04_pellet_v71_notes_20261222.md` (184줄 · 30,273 B · sha256 `04a51fcfa431c9854f341ada2aaeb43fc6a2957d34da9952c53dec8a1d18ad80`)의 봉인 전 좁은 재확인 통과 `[직접 재현 · 원자료 대조]`.
- **HOLD 미적용 근거 (요청서 §4)**: 등록대로 잰 정상 입력에서 틀린 값 · 틀린 판정 · 나가면 안 되는 파일이 나오거나 막은 칸의 φ 가 되살아나는 **새 P1 반례는 0건**이다 `[직접 재현]`.
  - Part A1 (Codex `R4V7C-P101`–`P303`): 범위 밖 (Codex 반박 창 몫 · 미판정).
  - Part A2 (agy 지난 회차 자기 지적 5건): **닫힘 5 · 부분 0 · 열림 0** (`R4V7A-P201`–`P204`, `R4V7A-P301` 전원 닫힘) `[직접 재현 · 원자료 대조]`.
  - Part A3 (`PA71-01`–`13` + `SELF-267` = 14건): **닫힘 12 · 부분 2 · 열림 0** — P1 넷(`PA71-01`, `PA71-02`, `PA71-03` 핵심 `S3_step`, `PA71-05`)의 핵심 결함은 모두 닫혔으며, 부분 2건(`PA71-03` 잔여 `Hold.records` 걸음 · `PA71-10` 잔여 비교 팔 `main a_req_um=None`)은 망가뜨린 입력에서만 드러나는 P2다 `[직접 재현]`.
  - 새로 찾은 **P2 3건**(`R4V71A-P201`–`P203`)과 **P3 1건**(`R4V71A-P301`)은 모두 비정상 입력 방어 · 실행기 계약 경계 · 사본 단독 검사 · 문구 보완 항목이므로 요청서 §4 기준("새 P1 이 없으면 1저자 봉인으로 간다 · P2 · P3 = 알려진 한계로 원장에 적고 그대로 간다")에 따라 **GO** 판정한다.
- **리뷰 핀 및 가지**: `claude/stoic-knuth-NObVQ-backup` 커밋 `8f36c9efc644f8c79bc8ac0018c6b4d7c82baaff` (지난 리뷰 핀 `a70064b38` 대비 검증) · 로컬 리뷰 가지 `agy/review-req04p-v71-1223` (로컬 커밋 전용 · push 없음 · 기존 파일 무변경) `[직접 재현]`.
- **동결 자산 무변경 확인**: `scripts/req03_trackb_pellet_runner.py` (2,216줄 · 109,931 B · sha256 `e28abed0f3db94354dd0bd57ee64b8032a8c6a43c3ca2f3ea3bad3e0f5c7a2f4`), `scripts/req03_trackb_bpm_mapping.py` (348줄 · 14,355 B · sha256 `7769c6e93a41352df4f0b0b19663469293a18e7ef01500032e9597232602eff8`), v6 원본 `docs/reviews/w_ad_req04_pellet_prereg_draft_v6_20261221.md` (836줄 · 216,768 B · sha256 `6fd30783887a4834c8f6a6dc4570726366297021ce6a86da3ca1abcd78f06a28`) 모두 지난 리뷰 핀 `a70064b38` 대비 0바이트 무변경 확인 `[직접 재현 · 원자료 대조]`.
- **돌린 도구 판 (요청서 §5 필수 표기)**:
  - **Python `3.14.10`** + **NumPy `2.5.4`**: `scripts/test_req04_weak_boundary.py` **162/162 통과** (`OK`, 24.139 s) · `--examples` 46줄 sha256 `cbc844f140cd9dbbee4f4cf83c8db6930bf38af50030f5d8dc56dd1c36bc0302` (지도 §4 일치) · 독립 증거 스크립트 2회 실행 바이트 일치 (`4,658 B`, sha256 `4ac1f6c20ae52394861bb9a92daa1aad64b7831b34b98ff2016d6c1d9d1433ef`) `[직접 재현]`.
  - **Python `3.12.3`** (표준 라이브러리 전용 · NumPy 미설치): `scripts/test_req04_weak_boundary.py` **161 통과 · 1 건너뜀** (`OK (skipped=1)`, NumPy 의존 `test_linear80_is_the_runner_rule`, 26.120 s) · `--examples` 46줄 sha256 동일 · 독립 증거 스크립트 출력이 Python `3.14.10`과 **4,658 B 바이트 일치** `[직접 재현]`.
  - **git**: 로컬 작업 트리 `git version 2.55.0.windows.3` · 독립 E2E 검증 컨테이너 `git version 2.55.0` `[직접 재현]`.
- **제한 자료 준수 (요청서 §5)**: 순서 추정 문서, 12-07 트랙 B 54런 결과, 12-09 대조 수, 요청3 현황 결과 행, W_ad 23런 ③ 판정, Rint σ 판정 JSON, 코팅 2B 결과, Wave 1H/1G/1F/1E 회수 폴더, 이번 회차 Codex 판정문은 열지 않았고 검색 · 이력 명령에서도 제외했으며 `docs/data` · `docs/reviews` 재귀 검색을 수행하지 않았다. 원장 `docs/reviews/findings.json`은 이번 요청 ID 19건(`R4V7A-P201`–`P301`, `PA71-01`–`13`, `SELF-267`)만 선택 조회해 모두 `claimed_fixed` 상태임을 확인했다. 서버 접속 · DEM 실행 0건 `[직접 재현]`.

---

## 1. Part A — 지난 지적 · 공격 검토 · 재확인 닫힘 판정

### A1 (Codex 지적 `R4V7C-P101`–`P303`)
- **범위 밖 (Codex 반박 창 Part A1 몫)** — 이번 리뷰는 agy 반박 창이므로 A1은 판정하지 않으며 이번 회차 Codex 판정문도 열지 않는다 `[원자료 대조]`.

### A2 (agy 지난 회차 자기 지적 5건: **닫힘 5 · 부분 0 · 열림 0**)

| 원장 ID | 등급 | 판정 | 고친 자리 (v7.1 줄 · 모듈 · 시험) | 확인 내용 및 근거 표지 |
|---|---|---|---|---|
| `R4V7A-P201` | P2 | **닫힘** | v7.1 L481 (§7-4) · 모듈 `_is_id`, `_bonds` (`sound=False` 시 `c.run` 미생성) · `test_V71A201_a_bad_id_holds_its_run_and_nothing_stops` | 중복 `bond_id`, 음수 `bond_id = -1`, `10**18` 초과 ID 입력 모두 `package`가 예외로 멈추지 않고 해당 침대만 HOLD 처리하며 이웃 침대 `s313` 24파일이 정상 출력됨 확인 (`verify_req04p_v71` §2) `[직접 재현 · 원자료 대조]` |
| `R4V7A-P202` | P2 | **닫힘** | v7.1 L487 (§7-4 G-S4-4), L474, L663 (O17) · 모듈 `_setup` (`_is_id`로 `bool` 거부), `_check_bed` L1237–L1240 · `test_V71A202_the_setup_of_the_comparison_arm`, 손 예제 36 | 비교 팔 `setup`의 `None` · 쓰레기값 · `mpi=True`(bool) · `exe`/`mpi` 불일치 모두 `wcheck_tech_hold` (`comparison_*`)로 차단되고, §2 L9에 따른 `comp dt != main dt` 유효 양수 값은 `GO` 통과 확인 `[직접 재현 · 원자료 대조]` |
| `R4V7A-P203` | P2 | **닫힘** | v7.1 L530 (§7-5) · 모듈 `read_face_copy` L1489–L1541 (선택 인자 `n_face`, 음수 파단 · 섞인 유지 · 비단위 법선 · 중복 `bond_id` 거부) · `test_V71A203_three_ways_to_spoil_a_copy` | 음수 `n_broken_cum=-1`(`face_row_range`), 섞인 유지(`face_list_mixed`), `A/2`·`2n` 비단위 법선(`normal_not_unit`), 8셀 경계포위 안쪽 입자 z-면 누락에 `n_face=11` 전달 시(`face_list_count`) 모두 거부 확인. `n_face` 미전달 한계도 v7.1 L530에 투명 기재됨 `[직접 재현 · 원자료 대조]` |
| `R4V7A-P204` | P2 | **닫힘** | v7.1 L522 · L524 (§7-5 표지 표), L493, L539, L541 · 모듈 `LABELS` (9→12종: `no_repulsion`, `phi_gt1` 추가) · `cell_labels` · `test_V71A204_the_sentences_carry_the_two_conditions` | `omitted_repulsion_class`가 `qualified` 또는 `pure_bond_network`일 때 반발력 표지, `phi_f > 1` 면 존재 시 `φ > 1 인 면` 표지가 두 CSV와 결과 문장(P400_s419_W0.11_comp_fixed025__hold_3p0__sentences.txt)에 모두 실림 확인 `[직접 재현 · 원자료 대조]` |
| `R4V7A-P301` | P3 | **닫힘** | v7.1 L401 (§6-3-6), L512 · L523 (§7-5) · 모듈 `_value` (비정규 float `1e-305` 거부 · `-0.0`→`0.0`), `sentences` · `test_V71A301_minus_zero_tiny_numbers_and_the_written_NA` | `1e-305` float 거부(`out_of_range`), `-0.0`의 signbit 양수화(`+1.0`), 경계 행 문장의 `N/A %` 제거, `survivors` 표지의 "런 전체 S3 뒤 파단" 범위 명시 모두 확인 `[직접 재현 · 원자료 대조]` |

### A3 (내부 공격 검토 `PA71-01`–`13` + 본 세션 재확인 `SELF-267` = 14건: **닫힘 12 · 부분 2 · 열림 0**)

P1 네 건(`PA71-01`, `PA71-02`, `PA71-03` 핵심 `S3_step`, `PA71-05`)을 최우선으로 검증했다.

| 원장 ID | 등급 | 판정 | 고친 자리 (v7.1 줄 · 모듈 · 시험) | 확인 내용 및 근거 표지 |
|---|---|---|---|---|
| `PA71-01` | P1 | **닫힘** | v7.1 L482 (§7-4), L474, L669 (O23), L848 (§12) · 모듈 `_forces`, `_end_state`, `_check_bed`, `decide` · `test_PA71_01_*` (9시험) | 확정된 침대 결함이 다른 결함에 묻히지 않도록 런·짝별 독립 집계 및 `c.unseen` 기반 침대 HOLD 적용 확인. 독립 재채점기 `docs/reviews/w_ad_req04_pellet_v71_recheck_20261223/second_reading.py` 무작위 결함 1,500침대(12,000칸) 어긋남 0건 및 `docs/reviews/w_ad_req04_pellet_v71b_checks_20261222/mutants_v71b.py` 10/10 포착 확인 `[직접 재현 · 원자료 대조]` |
| `PA71-02` | P1 | **닫힘** | v7.1 L485 (§7-4 G-S4-2), L203 (§4-1), L465–L466 · 모듈 `_same_dumps` L1167–L1180 · `test_PA71_02_one_file_in_two_places` | 계획 안 런의 S3·2.5·3.0 덤프 지문 중복(같은 침대·다른 침대·같은 런 다른 유지 포함)을 모두 양쪽 덤프 없음 + 주 팔 개입 시 침대 `wcheck_tech_hold`(8/8 HOLD)로 차단 확인 `[직접 재현 · 원자료 대조]` |
| `PA71-03` | P1 | **부분 (핵심 P1 닫힘 · 잔여 P2)** | v7.1 L484 (§7-4 G-S4-1), L199 (§4-1) · 모듈 `_is_step`, `_sources`, `_settling`, `settle` · `test_PA71_03_the_S3_step_is_a_whole_number` | 핵심 P1인 `S3_step`(`nan`, `inf`, `5000.0` 등)은 `_is_step`으로 차단되어 `input_defect` + 침대 8/8 HOLD 확인. 다만 `Hold.records` 각 줄의 걸음과 `Hold.dump_step`은 `_is_step`을 거치지 않아 `float` 걸음이 GO로 통과하고 `nan` 걸음이 `record_order` 검사를 무력화함 → **`R4V71A-P201` (P2)** `[직접 재현]` |
| `PA71-04` | P2 | **닫힘** | v7.1 L481 (§7-4) · 모듈 `Checked.defect` (항상 `HOLDS` 두 유지 모두에 기록) · `test_PA71_04_a_defect_of_the_input_holds_both_holds` | `input_defect`가 어느 유지에서 발생하든 해당 런의 2.5·3.0 두 칸을 함께 HOLD 처리함을 코드 및 시험으로 확인(단 `PA71-03` 잔여로 `nan` 걸음이 `record_order` 자체를 우회하는 경우는 `R4V71A-P201`에 기록) `[직접 재현 · 원자료 대조]` |
| `PA71-05` | P1 | **닫힘** | v7.1 L487 (§7-4 G-S4-4), L499 (§7-5), L849 (§12) · 모듈 `_check_bed` L1217 (`whole = {id(c) for c in clean if not c.why[s]}`) · `test_PA71_05_*` (4시험) | `pass` 상대를 "그 유지에 자기 사유가 하나도 없는 런"으로 제한해 이웃의 `pass`/점검 없음으로 막힌 칸 파단 유무가 새는 P1 경로 폐쇄 확인. 남는 논리적 함의 5종을 L499 ①–⑤에 명시함(교차-W 문구 1건은 `R4V71A-P301` P3) `[직접 재현 · 원자료 대조]` |
| `PA71-06` | P2 | **닫힘** | v7.1 L481 (§7-4) · 모듈 `_is_id` (`< 10**18`), `_faces` (면적 상·하한 검사) · `test_PA71_06_*` (2시험) | `10**18` 이상 ID 및 배정밀도 표현 불가 면적이 묶음 전체를 멈추지 않고 해당 런/침대만 HOLD 처리함 확인 `[직접 재현 · 원자료 대조]` |
| `PA71-07` | P2 | **닫힘** | v7.1 L487 · L489 (§7-4), L475–L476, L203 (§4-1) · 모듈 `REASONS` 21종 (`bond_missing_in_dump` 신설), `_end_state` L1106–L1119 · `test_PA71_07_*` (2시험) | 덤프에 줄이 없는 생존 결합은 `bond_missing_in_dump` + 주 팔 침대 `wcheck_tech_hold`(`wcheck_fail` 오분류 제거), 사건상 끊긴 결합의 값이 덤프에 남은 경우도 `survivor_mismatch` + 주 팔 `events_against_dump` 침대 HOLD 확인 `[직접 재현 · 원자료 대조]` |
| `PA71-08` | P2 | **닫힘** | v7.1 L481 (§7-4) · 모듈 `_number`, `_forces` L908–L914 · `test_PA71_08_text_that_is_not_a_number` | 읽을 수 없는 힘 글자(`unreadable`)는 해당 런 `input_defect` HOLD로 국한되고, `nan`/`inf`/오버플로 큰 정수(`10**400`) 등 비유한 값(`nonfinite`)만 침대 전체 `wcheck_tech_hold`(8/8 HOLD)로 처리됨 확인 `[직접 재현 · 원자료 대조]` |
| `PA71-09` | P2 | **닫힘** | v7.1 L487 (§7-4 G-S4-4), L230 (§5), L398 (§6-3-6), L663 (O17), L845 (§12) · 모듈 `particle_table_sha256`, `_check_bed` L1193–L1200 · `test_PA71_09_*` (3시험) | 네 런(주 3 + 비교 1) 간 입자 표 · 면 목록(재계산 + 원목록) 일치 검사 및 비교 팔 결합 `(bond_id, i, j)` 주 팔 대조 확인 `[직접 재현 · 원자료 대조]` |
| `PA71-10` | P2 | **부분 (주 팔 닫힘 · 잔여 P2)** | v7.1 L388 (§6-3-6), L850 (§12) · 모듈 `_bonds` L1030–L1033, `_check_bed` L1231–L1234 · `test_PA71_10_*` (2시험) | 주 팔의 같은 쌍·같은 요청 반경 중복 결합 차단 및 정상 다중결합 비교 팔 예외 처리는 닫혔으나, `_check_bed` L1231이 `m.ri.bonds`에서 `_text(b.a_req_um)`을 쓰므로 주 팔에 `a_req_um = None`과 `"0.25"`가 섞여 있을 때 `len({"None", "0.25"}) == 2`로 오인해 비교 팔 `bond_twice` 검사를 통과시킴 → **`R4V71A-P202` (P2)** `[직접 재현]` |
| `PA71-11` | P3 | **닫힘** | v7.1 L527 · L523 · L541 (§7-5) · 모듈 `LABELS` 12번째 `no_face`, `cell_labels` · `test_PA71_11_bonds_without_a_face_are_named_on_every_file` | 면 없는 S3 결합(또는 면적 0 면 결합)이 있을 때 세 출력 파일(면 사본 · 표 · 문장) 모두에 해당 수 표지 수록 확인 `[직접 재현 · 원자료 대조]` |
| `PA71-12` | P3 | **닫힘** | v7.1 L498 (§7-5) · 모듈 `decide` (계획 밖 런 이름순 정렬) · `test_PA71_12_the_order_of_the_runs_says_nothing` | 계획 밖 런이 입력 순서와 무관하게 사전순 고정 출력됨 확인 `[원자료 대조 · 직접 재현]` |
| `PA71-13` | P3 | **닫힘** | v7.1 L489, L477, L499, L449, L454, L484, L579, L531, L498 · 모듈 `settle`, `package`, `_is_flag` · `test_PA71_13_*` (4시험) | 값 없는 파단 결합 줄 무시, 내부 표 GO 줄의 표지·사본 이름 수록, 대역 진입 전 `p_vir` 비검사, NumPy 스칼라(`np.int64` · `np.bool_` · `np.float64`) 입력 시 49/49 파일 바이트 일치 및 문서 5곳 정비 확인 `[직접 재현 · 원자료 대조]` |
| `SELF-267` | P2 | **닫힘** | v7.1 L487 (§7-4 G-S4-4), L482, L474, L845 (§12), L546 (§8 ⑤) · 모듈 `decide` · `_check_bed` (`bed_under_two_names`) · `test_S267_*` (3시험) | `docs/reviews/w_ad_req04_pellet_v71_recheck_20261223/one_bed_two_names.py` 직접 재실행 및 독립 검증: `('10','211')`을 `('10','223')` 또는 `('100','307')` 이름으로 중복 투입 시 두 침대 16칸만 `wcheck_tech_hold` 차단되고 나머지 7침대 56칸은 GO 유지됨 확인 `[직접 재현 · 원자료 대조]` |

---

## 2. Part B — 고친 규칙의 타당성 (`B1`–`B4`)

### B1 (넘치게 막나)
- **정직한 정상·미완 입력에 대한 과잉 차단 여부**: 핵심 규칙 전반은 글보다 넓게 막지 않는다 `[직접 재현]`.
  - 독립 재현 확인: (1) 주 팔 `W = 0.11` 1런 누락 시 나머지 3런 6/8칸 GO, (2) 단일 결합 침대의 비교 팔 단독 투입 시 2/2칸 GO, (3) 2.5 유지 `(ㄹ)` 미정착 + 3.0 미실행 시 이웃 3런 6/8칸 GO, (4) 경계 결합 전단 힘 1건 미판독 시 8/8칸 `normal_only` GO, (5) `comp dt != main dt` 유효 양수 값 시 8/8칸 GO `[직접 재현]`.
- **노트 §7-2 (1–6) 및 v7.1 L487 `SELF-267` 평가**:
  1. §7-2 (1) 다중결합 침대의 비교 팔 단독 투입 → `comparison_pair_unconfirmed` HOLD: 비교 팔은 모든 `a_req_um = 0.25`라 주 팔 없이 진짜 다중결합과 중복 기재를 가릴 수 없으므로 합당하다(단일 결합 침대는 GO 유지 확인) `[직접 재현 · 추론]`.
  2. §7-2 (2) `PA71-09` 비교 팔의 입자 표 · 면 목록 불일치 → 침대 전체 HOLD: 주 팔 셋이 잘못된 침대를 함께 읽었을 가능성을 배제할 수 없으므로 보수적 차단으로 일관적이다 `[원자료 대조 · 추론]`.
  3. §7-2 (3)–(4) 파단 런의 견줄 수 없는 덤프 및 `survivor_mismatch` → 주 팔 침대 HOLD: 허위 파단 사건으로 W-누수 초과를 은폐하는 경로를 차단하므로 타당하다 `[원자료 대조 · 추론]`.
  4. §7-2 (5)–(6) 침대 간 덤프 중복 차단(D2·D3 제외) 및 비교 팔 결합 ID·`(i, j)` 대조: S4 덤프에 결합 문턱과 걸음이 담기므로 서로 다른 자리의 동일 sha256은 입력 오류이며, 비교 팔 짝 잠금(§5)과 일치한다 `[원자료 대조]`.
  5. v7.1 L487 `SELF-267` '두 이름' 규칙: 제작압·시드마다 독립 충전(§4-1 S0)되는 정상 침대들은 면 목록 지문이 같을 수 없고, 자체 불일치 침대는 목록에서 제외(`test_S267_a_bed_that_disagrees_with_itself_does_not_hold_the_other_one`)하므로 정직한 이웃 침대를 과잉 차단하지 않는다 `[직접 재현 · 원자료 대조]`.
- **유일한 경계 주의점 (P2)**: 주 팔 `W = 0.11`만 힘 출처 미자격(`㉣`)이면서 유효한 `dump_sha256`과 함께 `forces={}` 또는 `forces=None`을 넘기면, `㉣`에 의해 짝에서 빠지고 이웃 6칸이 GO여야 하는데도 `_end_state`가 `events_against_dump`/`forces_not_compared` 침대 결함을 걸어 8/8칸 전체가 HOLD 된다 → **`R4V71A-P203` (P2)** `[직접 재현]`.

### B2 (빠뜨리나 — v7.1 L482 짝 제외 다섯 경우 ㉠–㉤)
- **㉠–㉤ 타당성 평가**:
  - ㉠ 런 입력 없음 · ㉡ 유지 끝 걸음 덤프 없음 · ㉢ S3 뒤 등록된 꼴의 파단 사건 있음 · ㉣ 힘 출처 시험 미통과 · ㉤ S3 결합 없음 — 다섯 모두 해당 런의 유효한 무파단 탄성 힘이 정의되지 않아 W-쌍 초과를 확정할 수 없는 정당한 제외 사유이며, 그 경우에도 비유한 힘 · 설정/목록 불일치 감시는 그대로 유지된다 `[원자료 대조]`.
- **빠진 후보 검토 (`S4_not_settled` 포함 여부)**:
  - `C-P202`처럼 선두 압력 기록이 빠져 유지 끝 걸음 `end`가 15100에서 15400으로 밀린 경우를 점검했다. 실제 LAMMPS에서 W-누수가 없다면 덤프 걸음은 15100 그대로라 `dump_step != c.end[s]`로 **㉡에 의해 자동 제외**된다. 반대로 덤프까지 15400으로 찍혔다면 같은 침대 다른 W 런(15100)과 `s₀`가 어긋난 실제 W-누수이므로 짝에서 빼면 안 된다. 따라서 `S4_not_settled`를 ㉠–㉤에 넣지 않은 선택이 옳다 `[원자료 대조 · 추론]`.
- **상호작용 주의점**: `㉣` (`force_source_unqualified`)과 `dump_sha256` + `forces={}`/`None` 조합에서 침대 전체가 HOLD 되는 불일치는 **`R4V71A-P203` (P2)**에 기록했다 `[직접 재현]`.

### B3 (새나 — v7.1 L499 ①–⑤ 외 막은 칸 φ · 파단 수 역산 경로)
- **정상 침대 기준 새로운 P1 누출 경로 없음 (0건)**:
  - `PA71-05`(이웃 `pass` 상대를 사유 0건인 반출 런으로 한정) + `C-P103`(외부 verdicts.csv 16열에서 `reason_counts` 제거) + `PA7-09`(외부 표 70열에서 구간 파단 2열 제거)에 의해, 외부 출력 파일에서 막은 칸의 φ 나 파단 수를 새로 역산할 정상 침대 P1 경로는 닫혔다 `[직접 재현 · 원자료 대조]`.
- **L499 ①–⑤ 문구 보완 1건 (P3)**:
  - L499 ①–②는 "같은 런의 3.0 사본"만 언급하나, 같은 침대의 **다른 W 런**(예: `W = 0.28`)은 `bond_list_sha256`을 공유하므로, `W = 0.11`이 2.5에서 `wcheck_normal_na`(파단 0건 확정)이고 3.0 덤프가 없어 **W 0.11 파일이 2.5·3.0 모두 0건**이어도 이웃 `W = 0.28`의 0파단 3.0 GO 사본에서 `W = 0.11` 2.5 칸의 φ 15개 전부를 정확히 복원할 수 있다(`all_15_phi_match=True`) `[직접 재현]`.
  - 정상 하중 침대에서는 `D_n = 0` (`wcheck_normal_na`) 자체가 생기지 않으며(§12 L849) L499 ②가 이미 0파단 추론을 허용 범위로 적고 있으므로 P1 누출이 아닌 문구 보완 **`R4V71A-P301` (a) (P3)**로 분류한다.

### B4 (일반 — 정상 입력의 새 P1 반례 여부)
- **새 P1 반례 0건**:
  - 극단 산술 검증: `_percent`의 `0/100` (`0 %`), `100/100` (`100 %`), `1/5001` (`0.0200 %`), `1/10^12` (`0.000000000100 %`), `(10^12 - 1)/10^12` (`99.9999999999 %`), `1/2` (`50.0 %`) 모두 정확하며 `0 %`/`100 %` 오반올림 0건 `[직접 재현]`.
  - `phi_f = 1 + 1e-15` 경계에서 `phi_area_total_cap1 = 1.0` (`<= 1.0` 엄수) `[직접 재현]`.
  - NumPy 스칼라(`np.int64`, `np.bool_`, `np.float64`)로 전 필드를 감싼 정상 2침대 입력에서 순수 Python 입력 대비 **49/49 파일 바이트 일치** 확인 `[직접 재현]`.
  - 배정밀도 오버플로 큰 정수 힘(`10**400`) 입력 시 예외 중단 없이 주 팔 침대 8/8 HOLD 처리 확인 `[직접 재현]`.
  - 주 팔 빈 결합 목록 + 비교 팔 비어 있지 않은 결합 목록 입력 시 침대 HOLD 처리 확인 `[직접 재현]`.

---

## 3. 새 지적 목록 (P1 0건 · P2 3건 · P3 1건)

요청서 §4 기준에 따라 아래 4건은 모두 비정상 입력 방어 · 실행기 계약 경계 · 사본 단독 검사 · 문구 보완 항목이므로 HOLD 사유가 아니며 알려진 한계로 원장에 적고 봉인으로 갈 수 있다.

### `R4V71A-P201` [P2 · A3 `PA71-03` 잔여] `Hold.records` 걸음 및 `dump_step`의 `_is_step()` 미검사 (`float` 걸음 GO 통과 · `nan` 걸음으로 `record_order` 우회 및 2.5 GO 누출)
- **자리**: `scripts/req04_weak_boundary.py` L636–L645 (`settle`), L918–L941 (`_settling`).
- **원인**: `S3_step`은 `_is_step()`으로 검증하지만(`PA71-03`), `Hold.records` 각 튜플의 `step`과 `Hold.dump_step`에는 `_is_step()` 검사가 없다.
- **반례 3종**:
  1. `Hold.records`의 걸음을 `float`(`5100.0..15100.0`)으로, `dump_step`을 `15100.0`으로 주면 `S3_step = 5000.0`이 HOLD인 것과 달리 **`hold_2p5` · `hold_3p0` 모두 `GO`**로 통과한다.
  2. `hold_3p0.records`의 첫 줄을 `(float('nan'), '1.0', '1.0')`, 둘째 줄을 `(100, '1.0', '1.0')` (`< S3_step = 5000`)으로 넣으면 `nan < 15100`이 `False`로 평가되어 `record_order`가 발동하지 않으며, **`hold_2p5`가 `GO`로 반출**되고 `hold_3p0`도 `input_defect` HOLD가 아닌 `N/A (S4_not_settled)`만 받는다(`PA71-04` 위배).
  3. `hold_2p5.records[-1]`의 걸음을 `float('nan')`으로 넣으면 `before = nan`이 되어 뒤따르는 `hold_3p0`가 걸음 `0`부터 시작해도 `0 < nan`이 `False`가 되어 `record_order`가 침묵하고 두 유지 모두 `N/A`만 받는다.
- **재현 명령**: `python3 -B docs/reviews/agy_req04p_v71_evidence_20261223/verify_req04p_v71.py` (§4 `R4V71A-P201a/b/c`).
- **기대값 vs 실제값**:
  - 기대값: 세 반례 모두 `input_defect` (`record_step` 등)로 해당 런의 `hold_2p5` · `hold_3p0` 두 칸 모두 `HOLD` (파일 0).
  - 실제값: (a) `[('hold_2p5', 'GO'), ('hold_3p0', 'GO')]`, (b) `[('hold_2p5', 'GO', []), ('hold_3p0', 'N/A', ['S4_not_settled'])]`, (c) `[('hold_2p5', 'N/A', ['S4_not_settled']), ('hold_3p0', 'N/A', ['no_hold_end_dump', 'prior_hold_unsettled'])]` `[직접 재현]`.
- **권고 고침**: `_settling`에서 `h.records`의 모든 `step`에 `_is_step(step)`을, `h.dump_step is not None`일 때 `_is_step(h.dump_step)`을 검사해 실패 시 `c.defect("record_step")`을 기록하고 `before` 갱신은 정수 걸음일 때만 수행한다.

### `R4V71A-P202` [P2 · A3 `PA71-10` 잔여] 주 팔 `a_req_um = None`/미판독이 비교 팔 `bond_twice` 검사를 우회시킴
- **자리**: `scripts/req04_weak_boundary.py` L1231–L1234 (`_check_bed`).
- **원인**: `lists = [{b.bond_id: ((b.i, b.j), _text(b.a_req_um)) for b in m.ri.bonds} for m in main if m.digest]`가 미판독/결측 반경(`None`)을 문자열 `"None"`으로 변환해 비교 집합에 포함한다.
- **반례**: 한 침대에 주 팔 `W = 0.11`과 비교 팔 `comp_fixed025`만 있고(`W = 0.28`, `0.56` 누락), 같은 입자 쌍 `(i, j)`에 걸린 두 결합 `31`, `32`에 대해 주 팔 `W = 0.11`이 `bond 31: a_req_um = None`, `bond 32: a_req_um = "0.25"`를 갖는다. 주 팔 `W = 0.11`은 `ac_source_invalid` HOLD(침대 `wcheck_tech_hold` 아님)를 받지만, `lists`가 `{"None", "0.25"}`의 크기를 2로 계산해 비교 팔이 두 서로 다른 유효 반경을 확인한 것처럼 `bond_twice` 검사를 통과한다.
- **재현 명령**: `python3 -B docs/reviews/agy_req04p_v71_evidence_20261223/verify_req04p_v71.py` (§4 `R4V71A-P202_comp_bond_twice_main_a_req_None`).
- **기대값 vs 실제값**:
  - 기대값: 주 팔에서 두 유효 반경이 확인되지 않았으므로 `comp_fixed025` 두 칸이 `wcheck_tech_hold` (`comparison_pair_unconfirmed`) 또는 `input_defect` (`bond_twice`)로 `HOLD`.
  - 실제값: `[('main', 'hold_2p5', 'HOLD', ['ac_source_invalid']), ('main', 'hold_3p0', 'HOLD', ['ac_source_invalid']), ('comp_fixed025', 'hold_2p5', 'GO', []), ('comp_fixed025', 'hold_3p0', 'GO', [])]` `[직접 재현]`.
- **권고 고침**: `lists`를 구성할 때 `_positive(b.a_req_um)`을 통과한 결합(또는 `ac_source_invalid`가 없는 주 팔 런)만 유효 반경 확인 근거로 사용한다.

### `R4V71A-P203` [P2 · B1 / B2] 힘 출처 미자격(`㉣`) 주 팔 런이 유효 `dump_sha256`과 함께 `forces={}`/`None`을 넘기면 침대 8/8칸 전체가 HOLD 됨
- **자리**: `scripts/req04_weak_boundary.py` L1091–L1121 (`_end_state`), L1205–L1217 (`_check_bed`) · v7.1 L482 (`㉣`).
- **원인**: v7.1 L482 `㉣`은 힘 출처 시험 미통과 런을 짝에서 빼고 그것만으로 이웃 칸을 막지 않는다고 적지만, `_end_state`는 `force_source_unqualified` 여부를 확인하지 않고 `dump_sha256`이 유효하면 `forces`를 파단 사건과 대조한다. 그 결과 `forces={}`에서는 `events_against_dump`, `forces=None`에서는 `forces_not_compared` 침대 결함이 발생한다.
- **반례**: 한 침대에서 `W = 0.28`, `W = 0.56`, `comp_fixed025`는 F0-1 통과 출처(`bond_local_force`)를 쓰고 `W = 0.11`만 F0-1 미통과 출처(`dump_rebuild`)를 쓸 때, `W = 0.11`에 유효한 `dump_sha256`과 함께 `forces={}` 또는 `forces=None`을 넘긴다.
- **재현 명령**: `python3 -B docs/reviews/agy_req04p_v71_evidence_20261223/verify_req04p_v71.py` (§4 `R4V71A-P203_unqualified_W011_GO_NA_HOLD`).
- **기대값 vs 실제값**:
  - 기대값: `valid_forces`나 `no_dump_sha`와 일관되게 `W = 0.11`만 `N/A`이고 이웃 3런은 `GO` → `(GO=6, N/A=2, HOLD=0)` (또는 실행기 계약 §8 ⑤에 미자격 출처 런의 입력 형식을 명시).
  - 실제값: `{'valid_forces': (6, 2, 0), 'empty_dict': (0, 0, 8), 'None_forces': (0, 0, 8), 'no_dump_sha': (6, 2, 0)}` `[직접 재현]`.
- **P2 판정 까닭**: 정상 실행에서 F0-1 미통과 출처는 S4 본 실행 전 차단되거나(덤프 없음 → `(6, 2, 0)`), 재구성된 힘 표를 함께 넘기므로(`valid_forces` → `(6, 2, 0)`) 덤프 해시만 넣고 `forces`를 비우는 혼합 입력을 만들 때만 발생한다.
- **권고 고침**: 실행기 계약(v7.1 §8 ⑤)에 "힘 출처 미자격 런에서 힘을 읽지 않았으면 `dump_sha256`도 비운다"고 명시하거나, `_end_state`가 `force_source_unqualified` 런의 `events_against_dump`/`forces_not_compared` 승격을 비유한 값이 없는 한 제외하도록 정비한다.

### `R4V71A-P301` [P3 · B3 / B4] 교차-W `wcheck_normal_na` 문구 보완 및 `read_face_copy` 중복 `(i, j)` 검사
- **자리**: (a) `docs/reviews/w_ad_req04_pellet_prereg_draft_v7_20261222.md` L499 ①–②, (b) `scripts/req04_weak_boundary.py` L1531–L1540 (`read_face_copy`).
- **반례**:
  - (a) `W = 0.11`이 2.5에서 `wcheck_normal_na`이고 3.0 덤프가 없어 `W = 0.11` 파일이 **0건** 나가더라도, 같은 침대 `W = 0.28`의 0파단 3.0 GO 사본이 `bond_list_sha256`을 공유하므로 `W = 0.11` 2.5 칸의 φ 15개가 전부 복원된다(`W011_files=0, all_15_phi_match=True`). 정상 하중 침대에서는 `wcheck_normal_na`가 발생하지 않으며(§12 L849) L499 ②의 연장선이라 P3 문구 보완이다.
  - (b) `read_face_copy`는 `face_id` · `bond_id` 중복과 선택 `n_face`는 검사하지만 `(i, j)` 쌍 중복은 검사하지 않는다. `n_face` 없이 같은 `(i, j)`에 반대 방향 법선을 가진 면 2줄을 추가하면 `open_cells`에서 상쇄되어 17줄이 그대로 통과한다(`read_face_copy_dup_ij_no_nface_accepted=17`).
- **재현 명령**: `python3 -B docs/reviews/agy_req04p_v71_evidence_20261223/verify_req04p_v71.py` (§4 `R4V71A-P301`).
- **기대값 vs 실제값**:
  - (a) L499 ①–②가 같은 침대 다른 W 런의 무파단 사본까지 한 줄로 포괄할 것 / 실제: "같은 런의 3.0 사본"만 명시 `[직접 재현 · 원자료 대조]`.
  - (b) 기대: `face_list_duplicate` 거부 / 실제: `17`행 통과 `[직접 재현]`.

---

## 4. 고칠 문장 · 코드 제안 (물성 · 강도 · 문턱 변경 0건)

요청서 §4에 따라 강도 · 물성 · 문턱을 바꾸는 제안은 하지 않으며, 위 P2/P3에 대한 최소 정비 문안만 제안한다(봉인 차단 요건 아님 — 봉인 후 실행기 구현 단계 또는 원장 한계 등재 시 반영 가능):

1. **v7.1 L484 (G-S4-1 · `R4V71A-P201`)**:
   - 추가 권고 문장: "압력 기록의 모든 걸음과 `dump_step` 도 0 이상의 정수여야 한다 (실수 · NaN · 음수면 `input_defect`)."
2. **v7.1 L499 ①–② (`R4V71A-P301` (a))**:
   - 보완 권고 문장: "② `wcheck_normal_na` = 그 칸 자신이 그 유지까지 파단 0 이었다 (① 의 하나 남은 결합뿐 아니라, 같은 침대 다른 W 런의 0 파단 GO 사본이 있으면 그 결합 목록과 합쳐 2.5 칸의 φ 도 정해진다)."
3. **v7.1 §8 ⑤ (`R4V71A-P203`)**:
   - 추가 권고 문장: "힘 출처 시험을 못 넘은 런에서 힘 표를 추출하지 않았으면 `dump_sha256` 도 비워 넘긴다."
4. **`scripts/req04_weak_boundary.py` 최소 코드 정비 (실행기 착수 전)**:
   - `_settling`: `Hold.records`의 모든 `step` 및 비결측 `dump_step`에 `_is_step()` 검사 추가(`R4V71A-P201`).
   - `_check_bed` L1231: `lists`에서 `_positive(b.a_req_um)`을 통과한 결합만 반경 확인 근거로 사용(`R4V71A-P202`).
   - `read_face_copy` L1532: `if len({(r.face.i, r.face.j) for r in out}) != len(out): raise WeakBoundaryError("face_list_duplicate")` 추가(`R4V71A-P301` (b)).

---

## 5. 닫지 않은 것 (요청서 §0 · §3 범위 밖 및 알려진 한계)

- **A1 (Codex 지적 `R4V7C-P101`–`P303`)**: Codex 반박 창 몫으로 미판정.
- **1저자 결정 자체 및 운영 단계**: 밖의 판정 목록 사유 부류 한정 · 면마다 한 줄 · `normal_only` 표지 부착 넘김 · 로그 간격 2% · 주 팔 `a_c` · 런 40 · 비교 팔의 주 팔 기술 HOLD 추종 자체의 정책 변경은 다루지 않는다. 봉인 · F0 · 실제 DEM 실행 · 실행기 구현 · 실제 `a_c` 범위와 파단 수 · 보이드 주변 국부 응력과 손상 판정(연속체 몫)은 본 회차 범위 밖이다 `[원자료 대조]`.
- **요청서 §3 이미 적은 알려진 한계 (새 지적으로 세지 않음)**: 네 런에 똑같이 들어온 잘못 · 두 침대 이름의 완전 맞바뀜 · 면적 도구 자체 오류 · 결합 목록과 파단 사건에서 함께 빠진 결합 · ㉠–㉤ 제외 런의 미감시 및 유일 상대 제외 시 '점검 없음' · 끝자리만 다른 같은 쌍 요청 반경의 2결합 처리 · 실제 다분산 Laguerre 침대 닫힘 오차(F0 전 단위 시험 몫) · 상한 쪽 시나리오 가정(전 접촉 결합 · 결정 입계 W) `[원자료 대조]`.
- **기존 미확인 1건**: v7.1 L304의 문헌 가지 카드 3건(`perera2024`, `ning2023`, `song2025`) 본문은 리뷰 핀 트리에 없어 인용 수치 대조는 `[미확인]`이다(요청서 §2의 LAMMPS 소스 `bond_bpm.cpp` `process_broken` / `bond_bpm_rotational.cpp` `compute` 내용도 리뷰 핀 트리 밖이므로 `[요청자 보고 · 미확인]`, F0-1 실측 확인 대상).

---

## 6. 내가 돌린 명령과 결과 요약

모든 명령은 리뷰 핀 `8f36c9efc644f8c79bc8ac0018c6b4d7c82baaff`의 로컬 작업 트리에서 서버 접속 0 · DEM 실행 0 · 합성 입력만으로 수행했다 `[직접 재현]`.

| 순서 | 명령 (리포 루트 기준) | 도구 판 | 종료 코드 | 핵심 결과 |
|---|---|---|---|---|
| 1 | `python3 -B scripts/test_req04_weak_boundary.py` | Python `3.14.10` + NumPy `2.5.4` | 0 | `Ran 162 tests in 24.139s` · `OK` |
| 2 | `python3 -B scripts/test_req04_weak_boundary.py` | Python `3.12.3` (stdlib) | 0 | `Ran 162 tests in 26.120s` · `OK (skipped=1)` |
| 3 | `python3 -B scripts/test_req04_weak_boundary.py --examples` | Python `3.14.10` & `3.12.3` | 0 | 46줄 바이트 일치 · sha256 `cbc844f140cd9dbbee4f4cf83c8db6930bf38af50030f5d8dc56dd1c36bc0302` (지도 §4 일치) |
| 4 | `python3 -B docs/reviews/w_ad_req04_pellet_v71_recheck_20261223/second_reading.py . 1 1500` | Python `3.14.10` | 0 | `beds: 1500, cells: 12000, bed held: 889, GO: 3320, HOLD: 7996, N/A: 684 \| different: 0 \| kinds of defects: 55 least used 35` |
| 5 | `python3 -B docs/reviews/w_ad_req04_pellet_v71_recheck_20261223/one_bed_two_names.py .` | Python `3.14.10` | 0 | `clean 216 files` · `('10','211')->('10','223')` 168파일 HOLD 8+8 · `('10','211')->('100','307')` 168파일 HOLD 8+8 · PASS |
| 6 | `python3 -B docs/reviews/w_ad_req04_pellet_v71b_checks_20261222/mutants_v71b.py new 1 10` | Python `3.14.10` | 0 | `new: caught 10 of 10 (1-10 of 83)` |
| 7 | `python3 -B docs/reviews/agy_req04p_v71_evidence_20261223/verify_req04p_v71.py` (3회: Py 3.14 ×2 + Py 3.12 ×1) | Python `3.14.10` & `3.12.3` | 0 (stderr 0 B) | 3회 모두 **4,658 B 바이트 일치** · sha256 `4ac1f6c20ae52394861bb9a92daa1aad64b7831b34b98ff2016d6c1d9d1433ef` → `docs/reviews/agy_req04p_v71_evidence_20261223/verify_req04p_v71_output.txt` |

- **증거 파일 (바이트 그대로)**:
  - `docs/reviews/agy_req04p_v71_evidence_20261223/verify_req04p_v71.py` (표준 라이브러리 전용 결정론적 반례 검증 스크립트)
  - `docs/reviews/agy_req04p_v71_evidence_20261223/verify_req04p_v71_output.txt` (Python `3.14.10` ×2 + `3.12.3` ×1 바이트 동일 출력 4,658 B · sha256 `4ac1f6c20ae52394861bb9a92daa1aad64b7831b34b98ff2016d6c1d9d1433ef`)
