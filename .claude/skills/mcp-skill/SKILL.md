---
name: mcp-skill
description: 1저자가 "MCP 스킬" · "커넥터 붙여" · "플러그인 붙여" · "MCP 로 스킬 낫게" · "다른 계정으로 해" · "새 계정에서 시작" 이라고 하면 쓴다. 커넥터 · 플러그인 (MCP) 을 우리 스킬 (AVI · 주간보고 생성 · litdb 논문 에이전트 · 원고 참고문헌) 에 붙인 법과 지킬 것, 다른 계정 · 새 계정 · 다른 조직에서 일을 시작하기 전에 연결 · 설치부터 확인하는 순서, 쓰지 않는 커넥터 · 플러그인 목록이다. 커넥터 없이 되는 일 (게이트 · 시뮬레이션 · 반입 · 원장) 에는 쓰지 않는다.
---

# MCP 스킬 — 커넥터 · 플러그인을 우리 스킬에 붙이는 법 (12-01)

> **정본 관계** — CLAUDE.md 가 이 스킬보다 앞선다 (리포 공개 · 규율 ⑥ · 보고 → 설명 → 비준 → 실행).
> **근거** — 1저자 11-25 *"mcp skill 항목에 관련해서 다른 계정으로 할때 mcp 연결하라고 적어놔줘용"* · 12-01 순서 *"권고대로해"* (③-① AVI → ③-② 참고문헌 확인 → ③-③ 주간보고 → ③-④ litdb · 원고 → ③-⑤ 내부판 음성 → ⑤ 이 문서).
> **자세한 판** — 명령 전문 · 근거 = `docs/mcp/README.md` · 목록 초안 = `docs/mcp/connectors_plugins.md` · 바탕 조사 = `docs/reviews/mcp_skill_survey_20261125/survey.md`.

## 0. 시작 전 — 다른 계정 · 새 계정 · 다른 조직

1. 커넥터 · 플러그인은 claude.ai **계정**에 붙는다 — 리포 · 가지를 옮겨도 따라오지 않는다.
2. 일 시작 전에 `ListConnectors` · `ListPlugins` 로 §1 표의 "쓰는 때" 에 걸린 것이 붙었는지 본다.  없으면 그 계정에서 먼저 연결 · 설치한다 (1저자가 claude.ai 설정에서) — 새로 켠 플러그인은 새 세션부터 보일 수 있다.
3. 계정에 켜져 있어도 클라우드 세션 스킬 목록에 안 실리는 플러그인이 있다 (12-01 확인 = watch-video · Research Desk) → §2 의 로컬 도구로 같은 일을 한다.
4. 권한은 계정마다 다르다 (공유 드라이브 읽기 등) — 처음 한 번 작은 읽기 시험으로 확인한다.

## 1. 쓰는 것 · 쓰지 않는 것

| 종류 | 이름 | 붙인 스킬 | 쓰는 때 | 지킬 것 |
|---|---|---|---|---|
| 커넥터 | Google Drive | 주간보고 생성 (지난주 최종 PDF 읽기) | 주간보고 생성 | 읽기만 (쓰기 · 옮기기 · 공유 0) · 1저자 본인 파일만 (12-08 부터 = 랩 주간보고 폴더의 각 사람 보고도 읽어 참고 DB · §2-2) · 폴더 id · 읽은 내용은 리포에 쓰지 않는다 |
| 커넥터 | SciSpace | litdb 논문 에이전트 · 원고 참고문헌 (후보 찾기) | 문헌 조사 | 보내는 것 = 공개 주제 질문뿐 · 인용은 원문 카드 뒤 |
| 커넥터 | alphaXiv | 같음 (arXiv 프리프린트) | 문헌 조사 | 같음 |
| 커넥터 | Hugging Face | 내부판 음성 (로컬 TTS 모델 찾기) · watch-video 받아쓰기 모델 받기 | 모델 받을 때 | 라이선스 확인 · 대본 · 소리를 HF Inference · Spaces 에 보내지 않는다 |
| 플러그인 | watch-video | 클라우드 세션에 안 실림 → 로컬 `docs/avi/tools/avi_watch.py` (§2-1) | AVI S1 · S8–S9c | 바깥 받아쓰기 길 (Groq · OpenAI) 을 쓰지 않는다 |
| 플러그인 | Research Desk | 안 실림 → 로컬 `docs/mcp/tools/ref_check.py` (§2-4) | 카드 · 원고 참고문헌 확인 | 호스팅 확인 서버 (`reference-lookup-hosted`) 는 연결하지 않는다 |
| 커넥터 | Gmail | 붙이지 않음 (주간보고는 공유 드라이브로 낸다) | — | 쓰는 곳이 생기면 초안만 · 받는 사람 = 1저자 · 보내지 않는다 |
| 커넥터 | Notion | 붙이지 않음 | — | — |

**쓰지 않는 것** — YouTube 커넥터 (서비스 종료) · ~~AI 이미지 · 영상 생성 플러그인 (유료 · 과학 그림에 맞지 않음)~~ (12-08 바뀜 · 아래 줄) · research-superpowers (세션 시작 훅이 세션 동작을 바꿈) · 바깥 서버가 그려 주는 도식 커넥터 (Mermaid Chart 등 · 미공개 내용 유출) · code-review 플러그인 (같은 기능이 있음) · 내부 대본 → 바깥 TTS · 받아쓰기 서버 · Aside · ego lite (AI 브라우저 · macOS · Windows 전용 · Claude 브라우저 기능과 겹침 · 12-08 조사) · ComfyReel (ComfyUI 영상 캔버스 · 인증 없는 MCP · 사용자 노드 공급망 · 비상업 모델 의존 · 12-08 조사).
**AI 이미지 · 영상 생성 (1저자 12-08 *"시드림, 힉스필드 등 활용할 수 있는거는 다 활용하자"* · *"api등 필요하면 얘기하고 결제할태니까"*)** — 쓰는 곳 = AVI 의 일러스트 · 배경 · 장 카드 · 바탕 음악 같은 꾸밈 (데이터 그림 · 수치 그래프 · 시뮬레이션 장면은 우리 자료로만) · 화면 표지 = '일러스트 (AI 생성)' · 내부 자료 (내부 대본 · 미공개 값 · 동료 자료) 는 바깥 생성 서비스에 보내지 않는다 · 연결 = 커넥터 (claude.ai 설정) 또는 키 (세션 자격 증명 양식 · 채팅에 붙이지 않음) · 결제 = 1저자 · 라이선스 · 상업 이용 조건은 편마다 쓰기 전에 확인.  연결 = **힉스필드 커넥터 하나** (1저자 12-08 *"시드림은 힉스필드 안에서 쓸게"*) — claude.ai 설정 → 커넥터 → 사용자 지정 커넥터 URL `https://mcp.higgsfield.ai/mcp` → 힉스필드 계정 인증 (유료 구독 · API 키 없음) · 시드림 = 힉스필드 안의 모델로 · 공식 시드림 MCP 는 없고 남이 만든 패키지는 쓰지 않는다 · 연결 확인 = `ListConnectors`.  (12-08 연결 확인) 디렉터리의 'Higgsfield AI' 커넥터 = **읽기 전용** (잔액 · 모델 목록 · 지난 생성물만 · 생성 못 함) → 생성은 위 사용자 지정 URL 의 '전체 커넥터' 가 따로 필요 · 계정 = Ultra · 이미지 모델 = Seedream 5.5 (힉스필드 안내 = 받은 그림 고치기 · 캐릭터 시트용) · GPT Image 2.6 (글만으로 새 그림의 기본 · SVG 출력) · Nano Banana Pro · Recraft V4.1 (벡터) 등.  (12-08 시험) 전체 커넥터 'Higgsfield MCP' 연결 · 생성 됨 — GPT Image 2.6 (auto) · 16:9 · 1k · low = 그림당 0.75 크레딧 · 무제한 생성은 무료 체험 전용 (유료 플랜은 크레딧) · 결과 그림 서버 `d8j0ntlcm91z4.cloudfront.net` = 환경 허용 목록에 더함 (처음엔 프록시 403) · 시험 셋 (도입 · 장 카드 배경 · 썸네일 배경) = 우리 화면 양식 (미색 · 남보라) 과 맞음.  (12-08 확인) Dreamina (바이트댄스 본진) = Claude 용 공식 MCP 를 찾지 못함 (CapCut 공식 플러그인은 ChatGPT · Codex 용) · 남이 만든 Dreamina MCP 는 쓰지 않는다 · HappyWan (알리바바 Wan 4.0 · 12-07 무렵 공개 · 소리 있는 45 s 영상) = 설명 영상에 쓸 곳이 적어 지금은 안 씀.

## 2. 스킬마다 붙인 법 (요약 — 명령 전문 = `docs/mcp/README.md`)

### 2-1. AVI ← watch-video (③-①)
- 로컬 `python3 -I docs/avi/tools/avi_watch.py <영상> --out-dir <리포 밖> --whisper-python <venv>/bin/python --asr-model <모델 폴더> [--panels] [--script …]` → `evidence.md` · `evidence.json` (장면 바뀜 칸 · 1 s 칸 대조표 · 시각 붙은 받아쓰기 · AVI 측정값).
- 쓰는 곳 = S1 레퍼런스 재기 · S8–S9 우리 렌더 재기 (레퍼런스와 같은 검출기 · 같은 문턱) · S9c 바깥 반박 꾸러미 (우리 편 `evidence.md` 만).
- 처음 한 번 = 리포 밖 venv (faster-whisper) + 받아쓰기 모델 (large-v3-turbo int8 · sha256 대조).  시험 = `--selftest`.
- 받아쓰기는 이 컴퓨터에서만 (도구가 `HF_HUB_OFFLINE=1` 로 돌린다) · 출력 = 리포 밖 · 리포에는 숫자와 짧은 메모만 · 다른 도구의 숫자와 한 표에 섞지 않는다.

### 2-2. 주간보고 생성 ← Google Drive 읽기 (③-③)
- `search_files` 쿼리 `'<폴더 id>' in ancestors and creator = 'me'` · `orderBy` = `modifiedTime desc` · `pageSize` 1–3 · `excludeContentSnippets` = true → 맨 위 PDF 를 `read_file_content` → 지난주 "금주 수행 업무" 칸과 장마다 아래 한 줄 = 이번 주 출발점 (`docs/weekly_report/README.md` 0 단계).
- ⚠ 공유 드라이브는 `owner = 'me'` 가 아니라 `creator = 'me'` 로 고른다.  폴더 id 는 1저자에게 받고 리포에 쓰지 않는다 · PPTX 틀은 여전히 1저자가 준다 · 동료 파일은 열지 않는다 → **12-08 바뀜** (1저자 *"google drive에 들어가서 각각의 사람들꺼 다 관찰한다음에 database로 잘 쌓고 어떤식으로 연구흐름이 되는지 파악하자"* · *"그걸 reference로 우리도 주간보고 만들때 참고"*): 랩 주간보고 폴더의 각 사람 보고를 읽어 참고 DB (사람 · 주 · 구조 · 연구 흐름) 를 만든다 · 읽기만 · DB · 웹 페이지 = 리포 밖 (사람 이름 · 연구 내용은 리포에 쓰지 않는다 · 리포에는 이름 없는 양식 교훈만).

### 2-3. litdb 논문 에이전트 · 원고 참고문헌 ← SciSpace · alphaXiv (③-④)
- **후보 찾기만** — SciSpace `search` (`year:2025-2026` 부터 = 최근 2 년 먼저) → `show_table` (1저자가 고름) · alphaXiv `discover_papers` (`recency`).
- 고른 후보 → 원문 PDF (SI 포함) → litdb 정본 카드 (논문 에이전트) → 그 뒤에만 원고 · 표 · 덱에 인용한다 (규율 ⑥ — 검색 요약 · 초록으로 서지 · 숫자를 채우지 않는다) · 리포에는 후보 제목 · DOI 만.
- 원고 문장 · 미공개 값 · 참고문헌 목록 통째는 보내지 않는다.

### 2-4. 참고문헌 확인 ← 로컬 Crossref (③-② · Research Desk 대신)
- 한 편 = `python3 -I docs/mcp/tools/ref_check.py --doi <DOI> --first-author <성> --year <해>` · 카드 전부 (읽기만) = `--litdb-ref origin/claude/friendly-meitner-lldvar --out-json … --out-md …` · 시험 = `--selftest`.
- 언제 = 카드를 정본에 넣기 전 · 원고 참고문헌을 낼 때 (한 편씩).  결과는 보고만 (카드 · 원고를 자동으로 고치지 않는다 · 고칠 땐 원문 PDF) · NOT_FOUND ≠ 가짜 (DataCite 등) · 첫 대조 = `docs/reviews/litdb_refcheck_20261201/`.
- Crossref 에는 DOI · 짧은 공개 제목만 · 1 초 간격 · 이메일 · 이름을 보내지 않는다.

### 2-5. 내부판 음성 ← 로컬 TTS (③-⑤ · ✅ 12-02 결정)
- 내부 자료 대본은 바깥 TTS · 받아쓰기 서버에 보내지 않는다 → 1저자 PC 로컬에서 후보 모델을 같은 문장으로 비교한다 (Hugging Face 커넥터 = 모델 찾기 · 라이선스 확인만).
- ✅ 결정 (1저자 12-02 *"음성 관련해서 내부는 melo 밖에는 typecast 문정으로 할듯"*) = **내부 자료 편 = MeloTTS (로컬)** · **공개판 편 = Typecast 문정** — AVI 스킬의 기본과 같다 (바꿀 것 없음). 비교 블록의 다른 후보 결과 (모델 · 설정 세부) 는 적지 않는다. 비교 tar 는 반입하지 않는다 (1저자 12-08 · 12-02 결정으로 닫음).
- 후보 (12-08 조사 · 시험 = 1저자 GO 뒤) = **Qwen3-TTS** (Apache-2.0 · 한국어 · 말투 · 빠르기 · 감정을 글로 지시 · 1.7B / 0.6B · 로컬) — MeloTTS 와 같은 공개 문장으로 먼저 청취 비교 · 가중치는 미리 받아 해시 고정 · 오프라인 · 바깥 API (DashScope) 안 씀 · 패키지 코드 먼저 읽기 · 목소리 복제로 실존 인물 · Typecast 목소리를 따라 하지 않는다 · 비교 묶음 후보 = CosyVoice 3 · VoxCPM2 (Apache-2.0).  자막 시각 맞추기 후보 = Qwen3-ForcedAligner (지켜봄 · 지금은 faster-whisper).  → 1저자 12-08 *"오케이 안써용"* = 넷 (Aside · ego lite · Qwen · ComfyReel) 다 지금은 쓰지 않음 · Qwen3-TTS 비교도 하지 않음 (MeloTTS 그대로 · 다시 열 조건 = 1저자가 말할 때).
## 3. 새로 붙일 때 (순서)

1. 붙일 곳 목록 (스킬 · 커넥터 · 무엇이 나아지나 · 바깥으로 보내는 것) → 1저자 확인.
2. 보내는 것 점검 — 리포 공개 · 동료 자료 · 미공개 값 · 원고 문장 · 내부 대본 · 주소 · 계정이 바깥으로 나가지 않는지.
3. 시험 먼저 — 작은 실제 호출 하나로 되는지 본다 · 세션에 안 실리면 로컬 도구로 (§2-1 · §2-4 꼴).
4. 붙인 법을 §2 에 한 절 · `docs/mcp/README.md` 에 명령 전문과 근거 커밋.

## 4. 남은 것 (12-01)

- ✅ ③-⑤ 음성 = 12-02 결정 (내부 MeloTTS · 공개 Typecast 문정) → §2-5.
- ✅ PhotoCraft (그림 자르기 · 크기 · 썸네일 · SEM 사진 정리) = 12-02 1저자 PC 설치 (Windows MSI · 0.23.1 · 해시 대조 · 확인 시험 1–3 통과) · MCP 등록 = 보류 (Windows 에 `claude` 명령 없음 · 최종 산출은 CLI) · `docs/mcp/photocraft_skill/tool_entry_photocraft.md` §4-2 · §6 · §10.
- 1 단계 도구 (vtracer · typecast 자동 태그 · stdio MCP) · 랩 주간 · 연구세미나 자동 정리 (1저자 PC 로컬 · 리포에는 방법만).
- ✅ **마무리 (1저자 12-08 *"다른 mcp 스킬들도 이제 마무리하고"*)** — stdio MCP = **닫음** (우리 도구는 세션이 명령으로 바로 부른다 · MCP 로 감쌀 이득 없음 · 다시 열 조건 = 다른 앱이 같은 도구를 불러야 할 때) · PhotoCraft MCP 등록 = **닫음** (Windows 에 `claude` 명령 없음 · 1저자 PC 설치 · CLI 는 그대로 씀) · vtracer = **쓰는 법만** (우리 래스터 그림 → SVG · 남의 논문 그림 벡터화 금지 · 필요할 때 pip wheel · 도구는 만들지 않음) · typecast-autotag = **AVI 로 옮김** (공개판 편 음성 단계 S6 직전 숫자 · 단위 읽기 점검으로 한 번 시험 · 소스부터 읽고 미리 빌드한 바이너리는 쓰지 않음 · 결과 = 진행 기록) · 랩 주간 · 연구세미나 자동 정리 = 1저자 PC 로컬 (리포에는 방법만 · 지금까지 적은 그대로).  이 스킬의 남은 일 = 없음 (위 다시 열 조건 때만).
