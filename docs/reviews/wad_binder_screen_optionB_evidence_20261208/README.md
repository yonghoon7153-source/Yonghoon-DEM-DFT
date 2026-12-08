# 증거 — W_ad 결합제 스크리닝 안 B 코드 (시험 먼저 · 바이트 같음 · 12-08)

- 등록: `docs/reviews/wad_binder_screen_optionB_prereg_20261208.md` (초안 · 결과 0 건)
- 바탕 커밋: `93ad7bf15` (이 위에 시험 먼저 → 구현 → 등록 순서)
- LAMMPS 실행 0 — 이 컨테이너에 LAMMPS 가 없다.  새 덱 명령의 LAMMPS 문법 · 동작은 hit2 의 두 입자 분류기 시험 (등록 §6-4) 과 사전 안정 시험 (§6-2) 이 본 런 전에 확인한다.
- 경로는 `<리포>` · `<임시>` 로 가렸다.

| 파일 | 무엇 |
|---|---|
| `golden_decks_before_change.txt` | 고치기 전 코드로 만든 옛 덱 56 개의 sha256 + 합친 해시 (`scripts/wad_binder_deck_golden.py` 출력) |
| `golden_decks_after_change.txt` | 고친 뒤 같은 것 — 위와 **글자 같음** (diff 빈 출력 · 합친 해시 d0d3a68e… · n = 56) |
| `tests_before_change.txt` | 시험 먼저 커밋에서 `scripts/test_wad_binder_screen_optB.py` 를 돌린 출력 — 32 시험 가운데 31 이 실패 (실패 25 · 오류 6) · G1 (바이트 같음) 만 통과 |
| `tests_after_change.txt` | 구현 뒤 — **33/33 통과** |
| `test_H4_before_keep_stdout.txt` | 준비 출력 보존 옵션 (`keep_stdout`) 은 구현 중 더했다 → 시험 H4 를 먼저 쓰고 고치기 전 Stage 2 파일로 돌려 실패 (`TypeError: … unexpected keyword argument 'keep_stdout'`) 를 확인 |
| `dt_rule_table.py` · `dt_rule_table.txt` | 등록 §6-1 표 — Ag 하나에 다리 N 개 · 배수 s 일 때 규칙이 내는 상한 · m · dt · 보수 변형 · 시간 어림 (`python3 -B docs/reviews/wad_binder_screen_optionB_evidence_20261208/dt_rule_table.py .` · 순수 산술) |

## 1. 바이트 같음 (기본값 = 옛 런)

- 덱을 만드는 옛 길 전부를 LAMMPS 없이 다시 만들었다: 접촉 · 다리 블록 4 (배수 없음 · 0.1 · 1 · 10) · Stage 2 Block 2A 7 · 준비 2 · Block 2B 5 · Stage 5 결합제 10 (당김 덱 · 재정착만 덱 · 실행 함수 셋 다) · Stage 5 결합제 없음 4 (덱 · 실행 함수 둘 다) = **56 개**.
- 실행 함수는 `subprocess.run` 을 덱 파일을 복사하고 rc 1 을 돌려주는 대역으로 바꿔 덱 글자만 받았다 (런 0).
- 고치기 전 · 뒤의 sha256 56 개와 합친 해시가 모두 같다 → 새 키를 주지 않은 호출은 Stage 2–5 가 돌린 덱과 **글자 하나 다르지 않다**.  시험 G1 이 이것을 상주로 지킨다.
- 같이 돌린 기존 시험 (고친 뒤): `scripts/test_wad_w2302b_refinalize.py` 5/5 · `scripts/test_wad_followup_23run_pack.py` 30/30 · `scripts/test_stage8_known_answers.py` rc 0 · Stage 5 `--dry-run` 자기 점검 통과.

## 2. 시험 무리 (33)

| 무리 | 무엇을 막나 |
|---|---|
| G | 옛 덱 56 개 sha256 |
| A | 다리 종류별 배수 (type 4 만 키우기 · 같은 배수 = 균일과 같은 글자 · 잘못된 값 · store/local 만 허용) |
| B | 덱 선택 키 (종류별 배수는 step_mult 필수 · 출력 간격 × m · eq_cycles · 진단 블록 자리 · 간격 검사) · `bond_eq_diag` = 옛 인라인 코드와 같은 값 |
| C | 시간 간격 규칙 — agy `WADB-P3-02` 수치 재현 (5.00 · 2.31 × 10⁻⁶ · 7.30 × 10⁻⁷ µs · 옆밀기 항 뺀 1.07 × 10⁻⁵ · 5.34 × 10⁻⁶ µs) · 작은 침대에서 감쇠 + 강성 상한 · 가장 작은 m · 보수 변형 · data 파일 읽기 |
| D | 끊김 기록 — stale 행 · 중복 · 압축 / 인장 / 미해상 / 기록 없음 · '끊긴 걸음보다 엄격히 앞선 기록' · 시기 사이 중복 · 골격 힘 (참고 1,200 nN 넘음) · 높이 · 그립 몫 |
| E | 팔 이름 · 표지 · 쓸 수 없는 팔 · 스크린 문장 (s* · 비단조 · 판정 안 됨) |
| F | 사전 안정 시험 합격선 (rc · ERROR · nan · ω · v · 끊김 · STATE 줄 · 진단 열) · 두 입자 시험 덱 · 판정 (부호 뒤집기 · rc · 남은 결합 수) |
| H | 원자료 보존 · 덮어쓰기 거부 · 합성 런 폴더 끝-끝 판독 · 팔 설정 · 준비 출력 보존 |
| I | 골격 참고 문턱 = Stage 6 B 입력 상수 · Stage 5 짝 다리 수 599 / 6,594 |

## 3. 파일 sha256 (구현 뒤 · 이 증거를 만든 판)

| 파일 | sha256 |
|---|---|
| scripts/wad_binder_screen_optB.py | 71ad1e42a214f83d2d8211862330ce9ff90282617583115ba0f17501682df3bb |
| scripts/carbon_peel_stage2_run.py | 489ea662548ece6291934b4235b05337d291547357cb2c8f0f17ff8fda3b4671 (고치기 전 7e2156e7bef80f0cacf5c232c6323892f4664df6e360a5fdba3f8dd315a3a216) |
| scripts/carbon_peel_stage5_p1_closure_run.py | fc1474a25f60f21486080c6cfe9365e16bf61431ae45c7f6f3760f0d66176982 (고치기 전 0dc4479eaa4f1ca4bfb075e3cb49c7591f16d95eb651020ee96cd8e16fffce47) |
| scripts/test_wad_binder_screen_optB.py | 7b00d9b5215ef9113d2205e905c2dbe9f4039dce982a241ed370d2cb05e5b29f |
| scripts/wad_binder_deck_golden.py | 81ae72be6279dc77c1245dbb135cad173201931781a0023d517d71903c5212ca |

## 4. 하지 않은 것

- LAMMPS 실행 (두 입자 · 사전 안정 · 본 런) — hit2 에서 등록 §8 순서로.
- `damping_forces` 소스 대조 (발췌에 없다 · 등록 §6-1 [미확인]).
- 원장 `docs/reviews/findings.json` 수정 · push.
