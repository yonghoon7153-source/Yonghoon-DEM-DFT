# 코팅 과정 DEM Stage S0 구현 완료 (생성기·관측기·단위시험 · 1저자 실행 GO 반영 · 2026-11-26 · agy 실무 → Claude)

| 트랙 | 완료 | 1저자 결정 | 다음 |
|---|---|---|---|
| 코팅 과정 DEM Stage S0 (개발 자료 · 1저자 11-26 21:16 KST 실행 GO · 실행 기계 `hit2`) | 사전등록서 개정 4(`D1–D7` + `R1–R4` + Codex `S0X-01..07`)를 100 % 구현한 stdlib 전용 생성기(`scripts/make_coating_s0_decks.py`), 관측·판정기(`scripts/observe_coating_s0.py`), 합성 반례 단위시험(`scripts/test_coating_s0.py`) 작성 및 5/5 시험 통과. `hit2` 배포용 번들(`S0-0..S0-5` · `bash -n` 통과) 준비 완료(원격 실행 0건). | **2026-11-26 21:16 KST**: 1저자 `실행 GO` · 실행 기계 `hit2` (10 물리코어 / 20 스레드 · 가용 RAM 20 GiB · 디스크 879 GiB). | 1저자가 `hit2` 에서 LIGGGHTS 바이너리 확인(없으면 `docs/dem1/dem1_kit/test/build_liggghts.sh` 로 `lmp_novtk` 빌드) → `S0-0` 건식 관문(`D0-T1..4` · NP 4/10/20) 실행·판독 → 통과 및 NP 확정 뒤 `S0-1..S0-5` 본 실행 |

## 0. 반입 메타 (11-29 이후 일괄 반입용 · 누적 사슬)

- **바탕 커밋**: `75f2f7099` (`origin/claude/sdcp-dem-manuscript-si-pqwtv8`)
- **반입 대상 가지**: `agy/coating-s0-1126` (커밋 6 건 누적 · 이미 반입된 커밋 0 건 포함 · rebase/amend 없음)
- **커밋 목록 (순서대로)**:
  1. `<<sha:Add Stage S0 MF host-only DEM pre-registration draft>>`
  2. `<<sha:Revise Stage S0 prereg draft with denominators, 4-arm totals, and hold gates>>`
  3. `<<sha:Record author ratification of Stage S0 D1-D7 decisions>>`
  4. `<<sha:Apply Codex cross-verification S0X-01..07 to Stage S0 prereg draft>>`
  5. `<<sha:Record author ratification of Stage S0 R1-R4 rules>>`
  6. `<<sha:Implement Stage S0 deck generator, observer, and unit tests>>` (이번 커밋)
- **이번 커밋 바뀐 파일**:
  - `scripts/make_coating_s0_decks.py` (신규 — 결정론적 STL 3종 · `N=6,000` 겹침 0 초기 파일 · 6팔 덱 · 로컬/Slurm 실행기 · 매니페스트 생성)
  - `scripts/observe_coating_s0.py` (신규 — `D0-T1..4` 건식 판독 + `T1–T4` · `P1–P4` · `S0_PASS` / `S0_CONTACT_PARAM_SENSITIVE` / `S0_HOLD` 판정기)
  - `scripts/test_coating_s0.py` (신규 — 기하 · `N=6,000` 겹침 0 · Codex `S0X-01..07` 합성 반례 5/5 단위시험)
  - `docs/collab/agy_to_claude/20261126-1226_coating-s0-code-and-dry-bundle.md` (신규 — 기존 쪽지 다섯 무변경)
- **지운 · 옮긴 파일**: 없음 · **같이 쓰는 파일 수정**: 0
- **금지 사항 준수**: 원격 접속·잡 발사 0건 · 호스트명/계정/원격 절대경로/메일 비식별화 완료 · `git push` 0건.

## 1. 구현·검증 요약

- **단위시험 (`python3 scripts/test_coating_s0.py` — 5/5 PASS)**:
  1. `T1`: 긁개 중심선 침투 `1.32437 mm`, 중심선 내원 여유 `5.42835 mm`, 최근접 모서리 여유 `5.22957 mm`, 외측 돌출 `0.14221 mm` (박스 내부), 7고리 자유부피 합 `659.734457 mm³` (`S0X-05 · S0X-07`).
  2. `T2`: STL 3종 + `N=6,000` 초기 파일 100% 바이트 결정론, `z`-주기 최소 입자 거리 `0.4052 mm ≥ d`, 3벽 여유 `(0.2020, 0.2111, 0.2615) mm ≥ 0.5 d`, 초기 속도 `≤ 0.05 m/s` 및 순 운동량 0, 6팔 덱 키워드(`processors * * 1`, `hard_particles yes`, `S0-2` 긁개 생략, `S0-5` 물성).
  3. `T3`: 버스트 `k=0` 좌측 절단 제외, `z`-주기 최소영상 `v_n/δ` 복원, 최소 열(`6열`) `pw` 해석 복원, `EMPTY_BIN` 방어 (`S0X-03`).
  4. `T4`: `S0-0` 1,000 step 건식 `S0_0_DRY_PASS` 및 NP=10 선택, 대칭 vs 보수 상대차 반례 `100` vs `105.1` (`S0X-01 · S0X-04`).
  5. `T5`: `S0_PASS`, `S0_CONTACT_PARAM_SENSITIVE`, `P2_UNDEFINED → S0_HOLD` 3분기 검증 (`S0X-02 · S0X-06`).
- **생성된 실행 스크립트 검증**: 생성 번들의 모든 `.sh` · `.sbatch` `bash -n` 통과.
