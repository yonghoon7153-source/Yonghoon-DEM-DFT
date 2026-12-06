# agy 반박 요청 — W_ad 23 런 경계 중복 규칙 W23-02b + 보존 원자료 재확정 모드 (W23B-1207)

- **요청 ID**: W23B-1207 · **날짜**: 2026-12-07 · **요청자**: Claude 서브 세션 (1저자 12-07 "다 권고대로" — Q1 (가) 재실행 없이 보존 원자료 재확정 · Q2 이미 본 값 기록 · Q3 이 세션 조수 구현 → agy 반박)
- **리뷰 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` 에서 이 요청서를 처음 넣은 커밋 (sha 는 프롬프트에 적는다) · 바탕 = `bca208ed6` (고치기 전 팩 v7 · sha256 7c44fc9f09dc59bdde347a3fdaab9ebeb674fa17a95f8c2a16c2a54cf8333747)
- **보는 것**: `git diff bca208ed6 <핀> -- scripts/carbon_peel_followup_23run_pack.py scripts/test_wad_followup_23run_pack.py scripts/test_wad_w2302b_refinalize.py scripts/wad_followup_test_standins.py` + 등록 문서 `docs/reviews/wad_23run_w2302b_amendment_20261207/registration.md` + 시험 출력 `docs/reviews/wad_23run_w2302b_amendment_20261207/evidence/`
- **지위**: 사후 규칙 바꿈 (값 열기 전 등록) · 결과 0 건 — 7C 브래킷 · 6C 판정 지표는 계산 · 열람 전 · 서버 실행 전
- **원장**: `W23D-01` (P1 · claimed_fixed · 이 요청의 대상)

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (반박해 주실 것) | 닫지 않는 것 |
|---|---|
| ① 새 경계 중복 규칙 W23-02b (등록 §3) 가 실제 LAMMPS 경계 중복만 받고, 그 밖의 상충 · 손상은 계속 거부하는가 | 7C 브래킷 · 6C 강도비 · 결합 판정 (계산 · 열람 안 함) |
| ② `--mode refinalize-preserved` (등록 §4) 가 원 폴더를 바꾸지 않고, 원 실행 신원을 재현하고, run-all 과 같은 조립 · 검증 · 평가 함수로 게시하는가 | 서버 실행 (원본 s6 · s7 모듈로 시험 35 · 재확정) — 1저자 몫 · 이 리뷰 밖 |
| ③ `_execute_one_arm` 을 셋 (`_materialize_arm_inputs` · `_stage_peel_raw_files` · `_assemble_peel_receipt`) 으로 나눈 것이 run-all 동작을 바꾸지 않는가 (순수 추출인가) | 8B1 트랙 판정 · 그 밖 Stage 의 결과 |
| ④ 시험 (test_a–e · 고친 test_17) 이 옳은 이유로 실패 → 통과하는가 · 빠진 반례 | LAMMPS 쪽 원인 (fix print setup 재출력 · 재계산) — 등록 §2 의 [추정] 그대로 |

## 1. 배경 (등록 §1 · §2 요약 — 원문은 등록 문서)

- ibb 잡 395821 (23 런 · 팩 v7) = FAILED · 검증 통과 3/23 (8B1 셋) · 7C 12 + 6C 8 = 20 런이 전부 `self-recomp failed (conflicting_duplicate_step:20000:disp_band_um|disp_grip_um:line_104)` 로 게시 거부 · 보존 폴더 20 개.
- 원인 (확인) = 사전등록 §4 의 2 번 항목 괄호 *"청크 경계 중복은 전 물리열 Decimal 완전 일치 1회만 허용"* 을 그대로 옮긴 W23-02 규칙.  실제 LAMMPS 는 조각 경계 step 을 두 번 찍고 두 번째 줄의 끝자리가 다르다 (시간 · 변위 상대 차 최대 7.1e-13 · 힘 등 열 차 / 곡선 최대 최대 1.8e-3 — 1저자 서버 스캔 20 런 전수).
- 그 전 시험 · 리뷰 (agy §5 PC 확인 · Claude 12-06 DESIGN_GO 리뷰) 는 모두 **완전히 같은 가짜 중복**만 썼다 — 이 꼴을 못 봤다.

## 2. 질문 (근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인)

- **Q1 (규칙 W23-02b)** (a) 시간 · 변위 세 열 상대 1e-12 (b) 나머지 수치 열 1e-2 × 그 열 곡선 \|최대\| (남긴 줄 기준 · 파일 다 읽은 뒤) (c) 첫 줄 유지.  이 규칙이 통과시키면 안 되는 손상 (다른 런 · 다른 시드 흔적을 경계에서 이어 붙임 · 경계에서 한쪽 열만 바뀐 줄 · 세 줄 · 경계 아닌 근사 중복 · 곡선 최대 0 인 열 · 비유한) 을 통과시키는 반례를 찾아 주세요.  특히 (b) 1e-2 가 판정 지표 (σ_max · G_dem · 조기 정지) 를 바꿀 만큼 느슨한지 — 첫 줄 유지라면 두 번째 줄 값은 지표에 들어가지 않는다는 것이 우리 주장입니다.
- **Q2 (첫 줄 유지의 근거)** 등록 §2-5: ① 런이 쓴 peel_curve CSV 가 첫 줄 (`s5.parse_trace_dedup`) ② 덱의 조기 정지 판단이 조각 끝 = 첫 줄 값을 본다 [추정].  ② 가 틀릴 수 있는 경우 (LAMMPS 변수 평가 시점 · `$( )` 즉시 평가 · compute 갱신) 와 틀리면 무엇이 바뀌는지.  재확정은 조기 정지 상태 기계를 첫 줄로 다시 돌려 런의 실제 끝 step 과 맞는지 강제합니다 (`_peel_completion_mode`) — 이 강제가 ② 의 실데이터 확인으로 충분한지.
- **Q3 (사후 규칙 바꿈의 정직성)** 문턱은 중복 차이 분포 (§1) 를 본 **뒤** 정했고, 판정 지표는 보기 **전**입니다.  다만 등록 §5 에 적은 대로 **6C 성형 뒤 결합 수 (STATE_BONDS_AFTER_FORM nb = fcr1x mold s202 113 · s303 108 · pouch 148 · 148 · fcr2x mold 131 · 129 · fcr4x mold 148 · 148) 를 이미 열람**했습니다 (6C 결합 파단 단조성 판정과 바로 이어짐).  규칙은 pull_trace 중복 차이만 보고 정했습니다.  이 열람이 6C 결합 판정의 "값 열기 전" 주장을 얼마나 깎는지 · 판정문에 어떤 한정을 달아야 하는지.
- **Q4 (재확정 모드의 가드)** 등록 §4 의 1–7 단계.  원 폴더 쓰기 0 (공유 잠금 · 전후 sha256) · 원 실행 신원 재현 (코드 해시 + `--source-pack-sha256` → code_manifest · spec_sha256 · nw_cache) · 팔 계획 (사유 글자 · 보존 폴더 정확히 하나) · 새 폴더 원자 게시 · 경로 가림.  원 폴더를 바꾸거나 · 다른 실행의 원자료를 395821 의 것으로 받아들이거나 · 다른 사유로 실패한 팔을 재확정하는 경로가 있는지.
- **Q5 (다시 못 만드는 칸 · 재생성 칸)** 등록 §6 의 null 6 칸 (wall_s · sigma_first_MPa · delta_full_um · delta_f_full_um · G_czm_full_J_m2 · G_czm_full_over_G_dem) 이 평가 함수 (`build_pack_evaluation`) 에 들어가지 않는지 · 재생성 bed/deck sha256 (관측 아님 표지) 을 영수증 윗단에 두는 것이 맞는지 (null 이 나은지).
- **Q6 (나눈 함수 = 순수 추출?)** `_execute_one_arm` 에서 옮긴 세 함수가 v7 의 run-all 과 같은 순서 · 같은 파일 · 같은 영수증 칸을 내는지 (W23-02b 새 칸 추가는 제외).  `verify_arm_bundle` · `compute_arm_spec_sha256` 의 새 인자 (`expected_pack_version` · `pack_version`) 의 기본값이 run-all 경로를 바꾸지 않는지.
- **Q7 (시험)** test_a–e · 고친 test_17 · 주석만 고친 test_10.  새 시험이 고치기 전 코드에서 옳은 이유로 실패하는지 (`evidence/01` · `02`), 빠진 반례 (Q1 · Q4 에서 찾은 것) · 대역 (`wad_followup_test_standins.py` — 원본 s6 · s7 이 import 경로에 없을 때만 들어감) 이 시험을 거짓 통과시키는 길이 있는지.
- **Q8 (민감도)** 첫 줄 · 끝 줄 두 방식 지표 차 (보고 전용 · 판정 아님) 가 Q2 의 위험을 드러내기에 충분한지.

## 3. 직접 돌려 볼 것 (이 리포 · CPU · LAMMPS 없음)

```bash
python3 -m unittest -v scripts/test_wad_followup_23run_pack.py scripts/test_wad_w2302b_refinalize.py   # 기대 Ran 35 · OK (대역 사용 · [TEST-STANDIN] 줄이 나온다)
git diff bca208ed6 <핀> -- scripts/carbon_peel_followup_23run_pack.py | less
sha256sum scripts/carbon_peel_followup_23run_pack.py   # 기대 66af516f69344e55021743add689c9652d639aa54bcc4299b90cfce8794d7f72
```

- ⚠ `test_06` (v7 부터 있던 시험 · `--limit-s 0.40` · 모의 LAMMPS 0.25 초) 은 시간에 민감하다 — 12-07 메인 트리 첫 전체 실행 34/35 (test_06 만 `n_verified_arms` 0) · test_06 혼자 11/11 통과 (3 + 전체 실행과 나란히 8) · 두 번째 전체 실행 35/35.  실패하면 혼자 다시 돌려 구분해 적어 주세요.  v8 의 W23-02b 파싱이 팔 하나당 시간을 늘려 이 여유를 줄였는지는 [미확인].

## 4. 하지 말 것

- 서버 (kgy · gabia · ibb) 접속 · 잡 발사 · 취소 · LAMMPS 실행.
- 7C · 6C 판정 지표를 계산하거나 원자료에서 읽기 (보존 원자료는 리포에 없다 · 등록 §5 의 값 밖을 새로 열지 않는다).
- 리포 가지에 push.  결과는 Claude 인계 ZIP 으로.

## 5. 판정문 꼴

- 파일: `docs/reviews/` 아래 `agy_review_w2302b_amendment_20261207.md` (새로 만든다) · 증거 = 같은 곳 `agy_w2302b_amendment_evidence_20261207/` (바이트 그대로)
- 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 그 범위 · HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계)
- 새 P1 · P2 · P3 마다: 번호 (`W23B-P1-NN` 꼴) · 반례 · 재현 명령 · 기대값과 실제값
- Q1–Q8 답 · 닫지 않은 것 · 돌린 명령
