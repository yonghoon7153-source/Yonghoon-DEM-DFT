# litdb 누적 묶음 — 취성 파괴 · DEM-DFT (Claude API · lab · 2026-12-07~)

- **목록**: `litdb/_curation/api_litdb_list_fracture.json` — 키 = 12-07 읽기 목록 번호 (`wishlist.md` '취성 파괴 · DFT' 절) · slug · 제목 · 서지 · 읽는 목적 · `dir = litdb/inbox/batch_fracture`.
  **키 1–14 전부** 1저자가 이 세션에 올린 PDF 1 쪽으로 서지를 채웠다 (12-07 · TODO_ slug 0). 1저자 lab 원본 폴더 = `C:\Users\Administrator\Downloads\DEM-DFT 관련 논문\` (이름이 이미 '<키>. …' 꼴).
- **엔진은 Claude API 하나** (1저자 12-07 *'확실하게 claude api로만'*): `run_lab.sh` 가 `ENGINE=anthropic` · `MODEL=claude-opus-5-5` 를 고정하고 (셸에 남은 값을 덮는다) `OPENAI_API_KEY` 를 지운다 ·
  편마다 장부 (`_api_runs/anthropic_ledger.tsv`) 의 model 열이 `claude-` 로 시작하지 않으면 그 digest 를 치우고 멈춘다.
- **넣는 법 (누적)**: PDF 를 lab `~/wt_litdb_gaps/litdb/inbox/batch_fracture/` 에 — 본문 `<키>. <제목>.pdf` · SI `<키>. Sup) <제목>.pdf` (`Sup1)` · `Sup2)` 도 된다).
  업로드식 이름 (`3._Sup1_…`) 은 ⓪ 이 고친다. 영상 (`.mp4`) 은 넣어도 되지만 API 는 안 보고 digest 에 '영상 · 안 봄' 으로만 적힌다 (키 3 · 9 · 키 4 영상은 1저자가 안 받음).
- **돌리는 법**: `bash litdb/_curation/batch_fracture/run_lab.sh` — 본문 PDF 가 있고 digest 가 없는 키만 (`litdb/papers/` · 지난 `_api_runs/out_*/` 둘 다 본다) · 편마다 ·
  출력 상한이면 그 편만 이어 쓰기 최대 2 번 · **보류 (배포 제한 표지 후보) 는 그 편만 건너뛰고 다음 편** · 그 밖의 실패는 그 편에서 멈춘다 · ZIP `~/claude_batch_fracture_<시각>.zip` (PDF 없음) ·
  끝난 digest · 크롭은 `_api_runs/out_<시각>/` 로 옮기고 그림 추출이 고친 `_sources.json` 은 (옛 항목이 그대로일 때만) 사본을 두고 되돌린다 — 다음 판 올리기와 안 부딪히게.
  진행 화면 `bash …/run_lab.sh --status` (키 · 돈 없이 · 실행기가 편마다 쓰는 `_api_runs/batch_fracture_state.json` 의 pid 로 '진행' · '멈췄다' 를 가른다 —
  상태 파일이 없는 옛 판은 그 편 파일 시각으로 '진행?' 어림 · 12-07 첫 판은 `.extract.log` 가 본 로그보다 새것이라 도는 편을 '대기' 로 보였다) · `TEST=1` = 키 없이 DRY.
  셸에 남은 실행기 변수는 시작할 때 지운다 (12-07 lab: 12-06 때 쓴 `LIST_JSON` 이 남아 12-06 목록을 읽었다 · 시험 3/19).
- **mark_ok** (표지 검사 면제 · 걸린 곳을 보고 적은 이유): 키 2 (p7 표 · p9 본문의 'proprietary' = MatterSim 학습 자료 설명 · OA CC BY 4.0) ·
  키 13 (p2 'the proprietary GNoME model' · 'proprietary MatterSim models' = 남의 모델 설명 · ACS 출판본). 둘 다 12-07 DRY 에서 보류로 걸렸다.
- **분류 · 용훈 포메이션**: 모든 키의 읽는 목적 끝에 같은 꼬리 — 【분류】 litdb W_ad (DEM-DFT) 갈래 '🔨 취성 파괴 · 벽개 · 입계 분리' 절 (DFT · MLIP 의 2γ · W_sep · W_ad 와 실측 G_c · K_IC 는 부류 표지 · 같은 줄 금지) ·
  【용훈 포메이션】 digest 끝 '## 용훈 포메이션 — 트랙별로 이 논문이 닿는 곳' 표 (트랙 (1저자) | 이 논문이 주는 것 | 우리 쪽 위치 (경로만) | 다음 / 사용자 결정) · 【값 규율】 우리 값은 위치만.
  키 14 는 셀 사이 온도 차 → 균열 방향 · 덴드라이트 결과가 있어 우주배터리 (극한 열환경) 칸을 따로 적게 했다.
- **코드 · 자료 저장소**: 키 2 · 7 은 이 세션이 저장소를 직접 읽었다 → `github_notes.md` (병합 때 digest 의 '## 코드 저장소 대조' 절로 · 논문 내용과 섞지 않는다).
  키 13 은 Zenodo 10.5281/zenodo.11391989 `models.zip` (344 MB · 1저자 lab Downloads) — 목록 · 작은 글 파일 · xyz 장 수만 뽑아 받는다 (병합 때 같은 꼴로).

## 시험 (12-07 · 이 세션)

- 가짜 실행기 시험 `test_run_lab.sh` **19/19** (돈 · 키 · 네트워크 없음): 이름 정리 · TODO_ · 지난 out_ 건너뛰기 · 보류 뒤 다음 편 · mark_ok 는 그 키에만 · 이어 쓰기 ·
  실패 멈춤 · 셸에 OpenAI 값이 남아도 Claude 고정 · 장부 모델 검사 · out_ 이동 · 색인 되돌림 + 음성 (옛 항목이 바뀌면 안 되돌림) · `--status`.
  변이 6 개 전부 빨강 (보류 continue 뺌 13/19 · mark_ok 무시 17/19 · 엔진 고정 뺌 3/19 · 모델 검사 뒤집음 18/19 · 색인 늘 되돌림 18/19 · 보류를 대기로 표시 18/19).
- 실제 PDF 로 DRY (안 보냄): 14 키 선택 · 실행기 selftest 69/69 · 엔진 70/70 · 요청 2.4–26.3 MB (키 6 SI 23.0 → 6.5 MB 그림만 줄임 · 글 층 같음) ·
  키 8 학위논문 229 쪽 > 100 쪽 → 쪽 그림 대신 글 층 + 크롭 16 장 · 보류 2 건 (키 2 · 13) → mark_ok.
  ⚠ 처음 DRY 에서 실행기 selftest 가 66/69 였다 — 고정한 `ENGINE` · `MODEL` 을 selftest 가 물려받았다 → selftest 는 그 변수를 지운 환경에서 돈다 (lab 셸에 남은 값도 같이 막는다).
- 어림: 편당 $2.4–5.4 (12-06 실측 · 이어 쓰기 포함) → 14 편 약 $40–75 · 실행기 `CAP_USD` 120 · 편당 15–40 분 → 5–9 시간.

## 실행 기록

| 실행 | 키 | 결과 | 어림 |
|---|---|---|---|
| (lab 에서 돌린 뒤 ZIP 반입 때 채운다) | | | |

## 반입

- (ZIP 받은 뒤: 해시 · 숫자 표본 대조 · INDEX '🔨' 절 · comparison · `_sources.json` · `pdf_map.tsv` · INDEX_DEM · wishlist ✅ · 코드 저장소 대조 절 · 용훈 포메이션 표 있는지)
