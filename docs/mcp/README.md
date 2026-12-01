# MCP 스킬 — 초안 모음 (2026-11-25 · 12-01 에 스킬로)

1저자 11-25: MCP (커넥터 · 플러그인) 로 기존 스킬을 낫게 하고, 그 방법을 MCP 스킬 하나에 적어 다른 가지 · 다른 계정에서도 같은 꼴로 붙인다.  시작 = 12-01 (화).
만든 곳 = 본 세션 (11-25) · 리포 반입 = 서브 세션 J27 (11-25 밤 · 인계 `handoff_20261125` 묶음 그대로).  ✅ **12-01 스킬** = `.claude/skills/mcp-skill/SKILL.md` (다른 계정 시작 전 순서 · 쓰는 것 · 쓰지 않는 것 · 스킬마다 붙인 법 요약) — 이 폴더 = 명령 전문 · 근거.

| 파일 | 무엇 |
|---|---|
| `connectors_plugins.md` | 커넥터 · 플러그인 절 초안 — 연결 · 설치할 것 · 쓰지 않는 것 · 확인 · 기존 스킬 올리기 (12-01 할 일) · ★ 다른 계정으로 일할 때는 시작 전에 그 계정에서 커넥터 · 플러그인부터 연결한다 (계정에 붙고 리포 · 가지를 따라오지 않는다) |
| `photocraft_skill/` | 외부 도구 하나 (PhotoCraft · 그림 자르기 · 크기 · 썸네일 · SEM 사진 정리) 의 도구 항목 초안 `tool_entry_photocraft.md` + 도우미 `photocraft_skill/tools/pc_actions.py` · `photocraft_skill/tools/pc_img.py` (표준 라이브러리만 · 문법 검사만) + 예시 `examples/` — **빌드 · 설치 · 실행 0 회** (소스 · 문서를 읽고 쓴 것) · 1저자 정할 것 Q1–Q6 = 12-01 |

- 바탕 조사 = `docs/reviews/mcp_skill_survey_20261125/survey.md` (GitHub 요즘 뜨는 리포 + 세 분야 도구 · 1 단계 도구 목록 · 받은 코드 실행 0).
- 리포 공개 — 이 폴더에는 방법만 둔다.  주간보고 · 연구세미나 자동 정리 같은 랩 자료의 내용 · 결과는 1저자 PC 로컬에서만 다룬다 (리포에 쓰지 않는다).

## 스킬마다 붙이는 법 — AVI (watch-video)

- 무엇: watch-video 플러그인 (ffmpeg 칸 + faster-whisper 받아쓰기 + 마크다운 증거) 은 계정에 켜져 있지만 (12-01 `ListPlugins`) 클라우드 세션의 스킬 목록에는 실리지 않는다.  그 플러그인의 바깥 받아쓰기 길 (Groq · OpenAI) 은 쓰지 않는다.  같은 일을 로컬 도구 `docs/avi/tools/avi_watch.py` 가 한다 — 영상 하나 → 장면 바뀜 칸 · 1 s 칸 대조표 · 시각 붙은 받아쓰기 · AVI 측정 도구의 값 (11-25 레퍼런스와 같은 문턱) → `evidence.md` + `evidence.json`.
- 언제 쓰나:
  - **S1 레퍼런스 재기** — 남의 영상의 장면 리듬 · 자막 · 음량 · 빠르기 · 쉼 · 높이 · 음악 · 장 카드 · 문헌 크롭 배치 (`--panels`).  잰 숫자 · 짧은 양식 메모만 `docs/video_reference/README.md` 로.
  - **S8 · S9 점검** — 우리 렌더를 같은 검출기로 잰다 (레퍼런스와 같은 자로) + `--script <편>/scenes.json --script-timing <편>/audio/timing.json` = 대본 (읽는 꼴) ↔ 받아쓰기 CER 과 어긋난 곳의 시각 (TTS 가 잘못 읽은 곳 후보 · 받아쓰기 오류일 수도 → 귀 확인 = 1저자).
  - **S9c 꾸러미** — 바깥 반박 창에 우리 편의 `evidence.md` (숫자 · 받아쓰기 · 어긋난 곳) 를 같이 낸다.  내부 자료 편은 S0 에서 정한 전송 범위대로 (기본 보내지 않음).  남의 영상 칸 · 받아쓰기는 꾸러미에 넣지 않는다.
- 붙이는 법 (한 번):
  1. 리포 밖 venv: `uv venv <작업 폴더>/venv_whisper && uv pip install --python <작업 폴더>/venv_whisper/bin/python faster-whisper`.
  2. 모델 받기 (네트워크는 이때만): CTranslate2 int8 판 large-v3-turbo (`Zoont/faster-whisper-large-v3-turbo-int8-ct2` · 원본 openai/whisper-large-v3-turbo · MIT · model.bin 814 MB · sha256 `7482f978…`) 를 리포 밖 모델 폴더로.  xet 경로가 막히면 `huggingface.co/<repo>/resolve/main/model.bin` 을 그대로 받고 sha256 을 맞춘다.
  3. 실행: `python3 -I docs/avi/tools/avi_watch.py <영상> --out-dir <리포 밖 폴더> --whisper-python <venv>/bin/python --asr-model <모델 폴더> [--panels] [--script …]` (또는 `AVI_WHISPER_PYTHON` · `AVI_WHISPER_MODEL`).  시험 = `--selftest` (받아쓰기 없이) · `--selftest --with-asr …` (받아쓰기 과정까지).
- 지킬 것: 받아쓰기는 이 컴퓨터에서만 (바깥 받아쓰기 API · HF Inference · Spaces 에 소리 · 영상 · 칸 · 받아쓰기를 보내지 않는다 · 도구가 그 과정을 `HF_HUB_OFFLINE=1` 로 돌린다) · 출력 폴더 = 리포 밖 · 리포에는 숫자와 우리 말로 쓴 짧은 메모만.
- 다른 계정 · 다른 컴퓨터: 플러그인이 실리는 곳이면 플러그인을 써도 된다.  다만 레퍼런스와 견줄 숫자는 이 도구 (같은 검출기 · 같은 문턱) 로 잰 것만 쓴다 — 다른 도구의 숫자를 한 표에 섞지 않는다.

## 스킬마다 붙이는 법 — 주간보고 생성 (Google Drive 읽기)

- 무엇: 1저자가 매주 랩 공유 드라이브 주간보고 폴더에 올리는 최종 PDF 를 읽어, 지난주 "금주 수행 업무" 칸 (이번 주 계획) 과 장마다 아래 한 줄을 이번 주 보고의 출발점으로 쓴다 (손 업로드 대신 · `docs/weekly_report/README.md` §4 의 0 단계).
- 찾는 법: `search_files` 쿼리 `'<주간보고 폴더 id>' in ancestors and creator = 'me'` · `orderBy` = `modifiedTime desc` · `pageSize` 1–3 · `excludeContentSnippets` = true → 맨 위 PDF 의 id 로 `read_file_content`.  ⚠ 공유 드라이브 파일은 소유자가 드라이브라 `owner = 'me'` 가 아니라 `creator = 'me'` 로 고른다 (12-01 확인 — 1저자 판 11-02 ~ 11-30 다섯 장이 나옴).  폴더 id 는 1저자에게서 받고 리포에 적지 않는다.
- 틀 (PPTX): 최근 판은 PDF 만 올라가 있어 (드라이브의 1저자 PPTX 는 1 월이 마지막 · 12-01 확인) `build_weekly.py --template` 의 틀은 여전히 1저자가 준다.
- 지킬 것: 읽기만 (쓰기 · 옮기기 · 공유 0) · 1저자 본인 파일만 (creator = me) — 동료 파일은 열지 않는다 · 읽은 내용 (계획 · 문장 · 사람 이름) 은 리포에 쓰지 않는다 (개요 · 덱은 리포 밖) · 연구실 전체 정리 (구성원별 현황) 는 이 길이 아니라 1저자 PC 로컬 일이다 (12-01 알림 ④).
- 다른 계정 · 다른 컴퓨터: 그 계정에서 Google Drive 커넥터를 먼저 연결한다 (CLAUDE.md MCP 스킬 줄).  공유 드라이브 읽기 권한은 계정마다 다르다.
- Gmail 초안: 주간보고는 메일이 아니라 공유 드라이브로 내므로 이 스킬에는 붙이지 않았다 (12-01 · 쓰는 곳이 생기면 받는 사람은 1저자가 정하고, 초안만 만들고 보내지 않는다).

## 스킬마다 붙이는 법 — litdb 논문 에이전트 · 원고 참고문헌 (SciSpace · alphaXiv)

- 무엇: **후보 찾기만** 한다.  SciSpace `search` (논문 약 2.8 억 편 · 질문 꼴로 묻고 `year:2025-2026` 같은 거르개 = CLAUDE.md "최근 2 년 먼저" 규칙) → `show_table` (1저자가 표에서 고름) · alphaXiv `discover_papers` (arXiv 판 · `prioritize` = `recency` · cond-mat · physics 쪽 프리프린트).
- 이어지는 길: 고른 후보 → 원문 PDF (SI 포함) → litdb 정본 카드 (논문 에이전트) → 그 뒤에만 원고 · 표 · 덱에 인용한다 (규율 ⑥ — 검색 요약 · 초록 · TL;DR 로 서지나 숫자를 채우지 않는다).  카드의 DOI 확인 = ③-② 로컬 참고문헌 확인 도구 `docs/mcp/tools/ref_check.py` (Crossref 만 · 12-01 첫 대조 = `docs/reviews/litdb_refcheck_20261201/`).
- 12-01 시험: SciSpace = Rint ② 원고용 "탄소 섬유 · CNT 접점 저항 모델 (2024–2026)" 후보 15 편 (표 10 편) · alphaXiv = "고체 전지 양극 DEM · 미세구조" 프리프린트 12 편.  둘 다 이 클라우드 세션에서 바로 됨.
- 지킬 것: 보내는 것 = 연구 질문 (공개 주제 말) 뿐 — 원고 문장 · 우리 미공개 값 · 참고문헌 목록 통째는 보내지 않는다 · 호스팅 참고문헌 확인 서버 (Research Desk hosted) 는 쓰지 않는다 · 결과 표는 리포에 넣지 않고, 남길 것은 litdb 후보 목록에 제목 · DOI 만.
- 다른 계정 · 다른 컴퓨터: 그 계정에서 SciSpace · alphaXiv 커넥터를 먼저 연결한다.

## 스킬마다 붙이는 법 — litdb 논문 에이전트 (참고문헌 확인 · Research Desk 대신 로컬)

- 무엇: Research Desk 플러그인은 계정에 켜져 있지만 클라우드 세션 스킬 목록에 안 실린다 · 호스팅 확인 서버는 쓰지 않는다 → 같은 일 (참고문헌이 실재하나 · 첫 저자 · 연도가 맞나) 을 로컬 도구로.
- 쓰는 법: `python3 -I docs/mcp/tools/ref_check.py --doi <DOI> --first-author <성> --year <해>` (한 편) · `--litdb-ref origin/claude/friendly-meitner-lldvar --out-json … --out-md …` (카드 전부 · 읽기만) · `--selftest`.
- 언제: 논문 에이전트가 새 카드를 정본에 넣기 전 (DOI · 첫 저자 · 연도) · 원고 참고문헌 목록을 낼 때 (한 편씩 · 목록 통째를 바깥에 보내지 않음).
- 지킬 것: Crossref 에 DOI · 짧은 공개 제목만 · 1 초 간격 · 이메일 · 이름을 보내지 않음 · 결과는 보고만 (카드 · 원고를 자동으로 고치지 않음 · 고칠 땐 원문 PDF 로 확인 = 규율 ⑥) · NOT_FOUND ≠ 가짜 (DataCite).
