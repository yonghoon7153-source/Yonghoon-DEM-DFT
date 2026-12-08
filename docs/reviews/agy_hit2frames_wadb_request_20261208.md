# [agy 반박 요청] HIT2F-WADB-1208 — hit2 K02 영상 프레임 블록 + W_ad 요청1 두 문서

- 요청 ID = `HIT2F-WADB-1208` · 받는 쪽 = agy 반박 창 (독립 · 다른 판정문을 보지 않는다).
- 리뷰 핀 = 이 요청서를 넣은 커밋 (가지 `claude/stoic-knuth-NObVQ-backup` · 커밋 번호는 1저자가 첫 프롬프트에 적어 준다). 본 가지 `claude/stoic-knuth-NObVQ` 에는 밤 게이트 뒤에 같은 커밋이 들어간다.
- 1저자 결정 (12-08): *"agy 반박도 받고 진행하자"* — hit2 실행은 이 리뷰 뒤 · W_ad 두 문서도 같은 요청서에 넣는다 (권고대로).
- HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만. P2 · P3 = 알려진 한계로 적는다.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| A. hit2 에서 돌릴 K02 영상 프레임 블록이 (1) 프레임을 끄면 핀 코드와 비트 같은 결과를 내는지 (2) 검사가 하나라도 실패하면 띄우지 않는지 (3) 끝난 뒤 대조가 차이를 놓치지 않는지 | K02 판정 (`K02UL_UNDET`) 자체 · 새 등록 (안 라) · 수영 2D 다른 런 |
| B. W_ad 요청1 두 문서의 숫자 · 단위 환산 · 문헌 대조 · 설명이 맞는지 (요청자 · 교수님께 그대로 전해질 문서) | W_ad 23 런 재확정 ③ 의 판정 지표 (1저자 "판정 열람 GO" 전 · 열지 말 것) · 요청3 (트랙 B) 의 문제 (별도 요청 예정) · 새 런 (B 안 3 런은 등록 전) |

## A. hit2 K02 영상 프레임 블록

- 목적 = AVI A 편 그림용 64 원판 한 쌍의 위치 (개발 자료 · 판정에 쓰지 않음).
- 고른 짝 = `K02UL_A05_g16_s303` + `K02UL_F05_g16_s303` (판정 격자 g16 · 시드 판정 "밴드 안" · 두 팔 SEPARATED).
- 파일:
  - `scripts/suyoung_2d_k02ul_frames.py` — 핀 `7b311b1e5` 의 10 파일을 sha256 으로 확인한 뒤, 핀 드라이버 `run_3b_arm` 을 K02 러너와 같은 인자로 부른다. `--every N` 일 때만 프레임을 남긴다 (기본 끔).
  - `scripts/test_suyoung_2d_k02ul_frames.py` — 고치기 전 `ModuleNotFoundError` → 고친 뒤 29/29 (12-07 묶음이 있을 때 · 없으면 27 + 2 건너뜀).
  - `docs/data/suyoung_2d_k02ul_frames_20261208/` — `k02f.sh` · `make_block.py` · `block.txt` (912 줄 · 46,076 B · md5 `e703c9880cbdcafa45c95f6c3ee3218c`) · `README.md` · `evidence/`.
- 작성자 쪽 한정: 이 컨테이너 (Python 3.11 · numpy 2.4.6) 에서는 2 걸음째 `mean_abs_theta_AM_rad` 가 12-07 과 상대 2.7e-15 다르다 (판 차이). 그래서 블록의 check 가 hit2 에서 띄우기 전에 앞 100 걸음의 비트 일치를 본다. 이 컨테이너에서 블록을 붙여 넣어 보니 check 가 그 차이에서 멈추고 아무것도 띄우지 않았다.

질문:
- **A1.** 프레임을 끄면 (기본) 핀 드라이버를 직접 부른 것과 결과 파일 세 개가 바이트 같은가. 프레임을 켰을 때 쓰는 하위 클래스가 물리 상태 · 난수 소비 · 연산 순서를 바꾸는 길이 있는가.
- **A2.** check 가 하나라도 실패하면 start 가 불리지 않는가 (`check && start`). 아래 검사가 거짓 통과할 길이 있는가:
  - Python 3.14.4 · numpy 2.5.5 판 확인 (예: 3.14.40 같은 접두 일치)
  - 스레드 변수를 numpy 보다 먼저 두는지
  - 핀 10 파일 sha256
  - 디스크
  - 100 걸음 비트 일치 (12-07 원본이 없을 때 건너뛰고 통과하는가)
- **A3.** 끝난 뒤 `verify` 가 trace.csv 18 열을 칸마다 견줄 때 놓치는 차이가 있는가 (NaN · −0.0 · 행 수 · 머리 순서). 원본이 없어 sha256 만 볼 때 그 사실을 분명히 적는가.
- **A4.** 코드 폴더를 `~` 아래에서 내용 (sha256) 으로 찾아 복사하는 방식이 다른 폴더를 잘못 고를 수 있는가.
- **A5.** 리포 파일에 주소 · 계정 · 홈 경로 · 동료 이름이 없는가.
- **A6.** 산출물에 "개발 자료 · 판정에 쓰지 않음" 표지가 붙는가.

재현 (서버 접속 없이):

```bash
python3 scripts/test_suyoung_2d_k02ul_frames.py          # 기대: Ran 29 tests · OK (skipped=2) — 12-07 묶음이 없을 때
python3 docs/data/suyoung_2d_k02ul_frames_20261208/make_block.py --check   # 기대: block.txt is fresh (912 lines, 46076 bytes, md5 e703c988…)
md5sum docs/data/suyoung_2d_k02ul_frames_20261208/block.txt   # 기대: e703c9880cbdcafa45c95f6c3ee3218c
```

- 블록을 직접 붙여 넣어 볼 때는 빈 HOME 을 따로 만들어 (`HOME=$(mktemp -d) bash …`) 한다. 기대 = venv 가 없으므로 check 에서 멈추고 아무것도 띄우지 않는다.

## B. W_ad 요청1 두 문서

- `docs/reviews/wad_binder_screen_answer_20261208.md` — 요청자 질문 "바인더 세기가 문헌과 자릿수가 안 맞는다 · 더 크게 스크리닝할 수 있나" 에 대한 답 (바인더 표현 · 돌린 범위 · 문헌 대조표 · 선택지 A–D · 권고 B).
- `docs/reviews/wad_binder_force_explainer_20261208.md` — 교수님용 설명 (접촉 힘 · JKR · 바인더 다리 · 모형이 담지 않는 것).
- 근거 코드: `scripts/carbon_peel_stage1_run.py` · `scripts/carbon_peel_stage2_run.py` (문서에 파일:줄 표기).
- 문헌 = litdb 정본 카드 (가지 `claude/friendly-meitner-lldvar` 의 `litdb/papers/`) 만 쓴다고 적혀 있다.

질문:
- **B1.** 문서의 숫자가 코드 · 덱의 실제 값과 같은가 (파일:줄 대조). 단위 환산 (MPa · nN · J/m² · MJ/m³) 이 맞는가.
- **B2.** 문헌 값마다 정본 카드와 같은가. 카드를 맞게 골랐는가 (Zhang 2026 카드가 여럿이다). 카드가 없는 값에 [미확인] 표지가 있는가.
  - 찾는 법: `git ls-tree FETCH_HEAD litdb/papers/ --name-only` 와 `git grep -i <낱말> FETCH_HEAD -- litdb/` (INDEX 파일만 보지 않는다).
- **B3.** 같은 양끼리 견줬는가. 특히 "문헌 DEM 결합 강도" · "접점 하나가 버티는 힘" · "계면 겉보기 강도 (상한)" 줄이 과장하지 않는가.
- **B4.** 선택지의 수치 한계가 맞는가:
  - 시간 간격 ∝ 1/√배수
  - 다리가 끊길 때 튀는 속도의 상한 9–91 m/s
  - VGCF 골격이 끊기지 않는다는 가정이 38–61× 에서 결과를 막는다는 산술
- **B5.** 설명 문서가 모형이 실제로 하는 것만 말하는가. JKR 이 어디에 걸리고 바인더 다리와 어떻게 함께 작동하는지가 코드와 같은가. 교수님이 5 분 안에 읽을 수준인가.
- **B6.** 요청자 이름 · 미출판 자료 · 메일이 없는가.
- **B7.** 두 문서가 23 런 재확정 ③ 의 판정 지표 (7C 브래킷 · 6C 강도비 · 결합 판정) 를 담거나 그것으로 유도한 값을 쓰지 않는가.

## 증거 · 판정문 자리

- 판정문 = docs/reviews 폴더에 파일 이름 agy_review_hit2frames_wadb_20261208.md (아직 없음 · agy 가 만든다)
- 증거 = docs/reviews 폴더에 폴더 이름 agy_hit2frames_wadb_evidence_20261208 (바이트 그대로 · 아직 없음)
- ZIP = `AGY_HIT2F-WADB-1208_review.zip` · 그 안 REVIEW.md 첫 줄 = `[AGY 독립 리뷰] HIT2F-WADB-1208 — <판정>` · 둘째 줄 = `요청: docs/reviews/agy_hit2frames_wadb_request_20261208.md`
