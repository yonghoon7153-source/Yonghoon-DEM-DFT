# S9c 바깥 반박 리뷰 요청 (Codex · agy 두 창) — ep04 「판을 올린 뒤, 가루에는 무엇이 남을까」 r5 (EP04-R5-S9C-1216)

- **요청 ID** = EP04-R5-S9C-1216 · **리뷰 핀** = 이 요청서를 담은 커밋 (가지 `claude/stoic-knuth-NObVQ-backup` · sha 는 첫 프롬프트의 <PIN>) · **단계** = AVI 스킬 S9c (`.claude/skills/avi-generate/SKILL.md` 맨 앞 표 S9c 행 · §9-1 · §10).
- **반박 창** = Codex · agy 두 창에 같은 요청서 (1저자 12-15 · `docs/avi/ep04_mpm/DECISIONS.md` Q7 바뀜) · 이번 회차의 다른 창 판정문은 열지 않는다 · agy 판정 = Antigravity 표지 (Codex verified 아님) · 두 판정은 Claude 가 대조표로 묶는다.

## 0. 이번에 보는 것 / 보지 않는 것

| 보는 것 (판정 범위 = 스킬 S9c 행 그대로) | 보지 않는 것 |
|---|---|
| **내용** — 과학 주장 · 한정어 · 화면 · 말의 숫자 ↔ 출처 카드 (litdb 정본) · 리포 기록 · 사실 / 해석 / 모름의 구분 | 목소리의 좋고 나쁨 (높낮이 · 세기 · 숨 · 자연스러움) — 귀 = 1저자 (S11 · 이미 한 번 들음).  다만 받아쓰기 어긋남이 **숫자 · 이름 · 용어** 를 바꾸는지는 본다 (C8) |
| **흐름** — 첫 질문 · 기승전결 · 끝이 첫 질문의 답으로 닫히는가 · 전환 | 저희 계산 자체의 옳고 그름 (등록 · 판정은 트랙 몫) — 이 영상이 그 기록을 **바르게 옮겼는가** 만 |
| **공개 안전** — 화면 · 말 · 자막의 내부 표지 · 사람 · 기계 이름 · 미공개 자료 · 철회값 · 값 옆 표지 | 바깥 공개 (유튜브) 여부 · 설명란 · 썸네일 (S11 뒤 · 1저자) |
| 이미 정한 다듬기 (§3) 를 그대로 둬도 되는가 | 다른 편 · 다른 트랙 · AVI 도구 코드 |
| 꾸러미 생성물 (장면표 · 화면 글 표 · 숫자 표 · 카드 경로 · 한정어 목록 · 프레임 색인) 이 정본과 맞는가 (C9) | 새 렌더 · 새 음성 · 새 계산 |

## 1. 판 · 꾸러미 · 들을 MP4

- **편** = `docs/avi/ep04_mpm/` · 공개판 편 (1저자 12-08 *"값들 다 나와도 돼"* = 저희 계산 값을 화면 · 말에 넣어도 됨 · 값 옆 표지와 '하지 않는 말' 은 지킨다 · `docs/avi/ep04_mpm/brief.md` §1 · §4) · 시리즈 4 편 (재설계 물질점법 트랙).
- **판** = r5 — 대본 `docs/avi/ep04_mpm/script.md` (sha256 67192775a1b6d1c9042eaa7168018a65bda8d03650e07c18f23e50bf758905e7) · 장면 `docs/avi/ep04_mpm/scenes.json` (sha256 27ee38d8876692e152feebca8013c1a59c151b92b5f01d89baf4ab18c5658ea2) · 문장 120 · 자막 295 · 장 16 · 샷 41.  바탕 = 본 가지 커밋 `164c71716` + S9b r5 판정 파일 (`docs/avi/ep04_mpm/review/final_flow_review_r5.md`) — 리뷰 핀 = 그 위의 이 요청서 커밋.
- **들을 MP4** (꾸러미에 없음 · 1저자가 원하면 따로 보냄) = ep04_final_r5.mp4 · sha256 5c0b839c0f2867b18194afa36b0f2e1d9decd6f97ed5bc6ca9ce812f8017c595 · 599.167 s (9:59.2) · 17,975 프레임 · 1920×1080 · 30 fps · AAC 48 kHz · 받으면 sha256 부터 대조 (꾸러미 00_listen/ 에 같은 값).
- **꾸러미** = EP04_R5_S9C_bundle.zip (1저자가 두 창에 첨부) · **sha256 c83b20f15efc268d8de55fcbcba20b7f0ce5a951c6212678cd538162279dee10** · 31,115,955 바이트 (29.7 MiB) · 파일 1,252 (MANIFEST.sha256 + 그 목록 1,251) · MANIFEST.sha256 의 sha256 36ea13f0465baf80e29132801ab46615efc4b5340577544e27fb3228169e10b0 · 받으면 ① ZIP sha256 ② 풀어서 `sha256sum -c MANIFEST.sha256` (전부 OK) 부터.

| 꾸러미 폴더 | 무엇 |
|---|---|
| 00_listen | 들을 MP4 의 sha256 |
| 01_script | 대본 (`script.md` · 리포와 바이트 같음 · 그 안 시각 = 말 빠르기 모형 어림) · 자막 295 (MP4 시각 · `ep04_r5.srt`) |
| 02_scenes | `scenes.json` (화면 개체 전부) · `timeline_r5.json` · `audio_timing_r5.json` (MP4 시각) · `scene_table_r5.md` (장 · 샷 · 문장 · MP4 시각 · 그 샷의 프레임 파일) |
| 03_numbers | `sources.md` (S1 자료 원장 = 화면 · 말 숫자 ↔ 카드 · 기록 · 한정어 · 판정 — **숫자 표의 정본**) · `screen_numbers_r5.md` (숫자가 든 화면 글 89 · 숫자가 든 말 39 · 데이터 클립 5 의 MP4 시각) · `screen_text_r5.tsv` (화면 글 전수 251) |
| 04_cards | `card_paths.md` — litdb 정본 카드 11 장 (가지 `claude/friendly-meitner-lldvar` · 대조 판 `7044ddf6c` = 12-16 가지 끝 `cf132d10e` 와 카드 blob 같음) + 리포 기록 25 경로 (본 가지 `164c71716` 에 모두 있음) |
| 05_qualifiers | `qualifiers.md` — 한정어 목록 (`sources.md` 칸 글 그대로 · 문헌 14 행 · 저희 계산 24 행 + `brief.md` §4 '말하는 것 · 말하지 않는 것' 그대로) |
| 06_reviews | S3 · S4 (고침 r1 · r2 · r4 · r5 · 재리뷰 r1–r5) · S9b r4c3 · S9b r5 · 앞 판 전체 S9b (`final_flow_review_r2.md` = 리포 `docs/avi/ep04_mpm/review/final_flow_review.md` · 저자가 받아들인 P2-3 의 출처 · 시각 = r2 판 MP4) |
| 07_rubric | 10 점 기준표 v5 (`rubric_ep04_v5.md`) · S8 r5 기록 (`final_check_r5.md`) |
| 08_frames_0p5s | 0.5 s 간격 전부 1,199 장 (`t<초>.jpg` · 프레임 번호 n = 15 의 배수 · 시각 = n ÷ 30 · 960×540 JPEG · 출처 줄이 읽히는 크기) · `_index.tsv` (프레임 → 장 · 샷 · 말하는 문장 · 화면 자막) · `_sheets_1s/` (1 s 간격 대조표 20 장 · 훑어보기용) |
| 09_watch | watch-video 보고서 `evidence.md` (장면 · 자막 · 소리 · 받아쓰기 대조 · 리포 도구 `docs/avi/tools/avi_watch.py` · 로컬 받아쓰기) · `transcript.md` (받아쓰기 전문) · `cer.json` (대본 ↔ 받아쓰기 어긋남 35 곳 전부 · 숫자를 읽는 꼴로 맞춘 CER 1.48 %) |

- 생성물 (장면표 · 숫자 표 · 화면 글 표 · 카드 경로 · 한정어 목록 · 프레임 색인 · 대조표) = 꾸러미를 만들며 기계로 뽑은 색인 — 값 · 문장은 정본에서 옮김 · 시각은 리포 도구 (`docs/avi/tools/avi_timeline.py` 의 build + `docs/avi/tools/scene_check.py` 의 schedule = 렌더러와 같은 시각 규칙) · 재현 대조 = 문장 · 자막 · 샷 시각 차이 0 (꾸러미 README §2).
- watch-video 는 이 꾸러미를 위해 r5 MP4 에 다시 돌렸다 — S8 r5 기록 때의 실행과 같은 값 (받아쓰기 전문 바이트 같음 · CER 1.48 %) · 로컬 경로 접두만 바꿈 (README §3).
- 만든 쪽의 공개 범위 훑기 = 꾸러미 글 파일 전부 · 새로 만든 파일에 개인 경로 · 주소 · 포트 · 메일 · 잡 번호 · 제한 자료 0 · 사람 · 기계 이름은 리포 기존 경로 (기록 디렉터리 이름) 안에서만 · 시청자 쪽 글 여덟 파일 (자막 · 대본 · 장면 · 장면표 · 화면 글 표 · 숫자 표 · 받아쓰기 · 보고서) 의 철회값 스윕 (`docs/avi/tools/ban_sweep_files.py` · 등록 42) 걸림 0 (README §5).

**지금 상황** — 1저자가 이 판을 S9b r5 · S9c 전에 먼저 들었다 → **승인 ① (조건부)**: S9b r5 · S9c 두 창이 고칠 곳을 내지 않고 최종 MP4 sha256 이 위 값과 같을 때만 그대로 선다 (`docs/avi/ep04_mpm/DECISIONS.md` S11 줄).  S9b r5 = P1 0 · P2 0 · P3 4 → 1저자 12-16 *"ㄱㄱ"* = 고치지 않고 S9c (§3 K1–K4).  이 반박이 새 P1 을 내면 고친 곳만 짧은 재확인 · P2 · P3 를 고칠지는 1저자 (고치면 스킬 §4-1 '승인 뒤 바뀌는 대본' → 바뀐 단계부터 다시 · 새 MP4 를 1저자가 듣고 승인 ①).

## 2. 등급 · 판정

- **P1** = 숫자 · 주장 · 공개 안전이 바뀌는 지적 (화면 · 말의 숫자가 출처와 다름 · 한정어가 떨어져 주장이 커짐 · 출처가 그 문장을 받치지 않음 · 내부 표지 · 사람 이름 · 미공개 자료 · 철회값이 화면 · 말 · 자막에 있음) → **HOLD**.
- **P2** = 더 나은 흐름이 있음 · 듣기 · 이음 · 화면이 걸림 (숫자 · 주장 그대로) · **P3** = 다듬기 — 둘 다 고칠지 = 1저자 (안 고치면 알려진 한계로 기록).
- 판정 = **GO** (새 P1 0) · **조건부 GO** (P1 0 · 꼭 볼 P2 가 있음) · **HOLD** (새 P1).  P2 · P3 만으로는 HOLD 하지 않는다.
- 지적 꼴 = 번호 · 등급 · MP4 시각 · 장 / 샷 / 문장 / 개체 id · 근거 (카드 줄 · 리포 기록 줄 · 꾸러미 파일 이름) · 지금 → 고칠 문안 (같은 숫자 · 같은 출처 · 같은 한정어) · 근거 표지 (직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인).  생성물 결함은 영상 결함과 나눠 적는다.

## 3. 이미 정한 것 (알려진 다듬기 · 받아들인 한계 — 다시 보되, P1 · P2 로 올릴 까닭이 있을 때만 올린다)

| # | MP4 시각 (r5) | 자리 | 무엇 | 처분 |
|---|---|---|---|---|
| K1 | 7:12.6–7:23.8 | s12_l07 → s12_l09 → s13_l01 | S9b r5 P3-1 — 2D → 3D 장 넘김 컷이 짧은 쉼 (0.52 s · 7:16.03) 에 있고, 긴 쉼 1.28 s (7:20.75–7:22.03) 는 같은 3D 상자 위 · '3차원' 소개 두 번 · s13 장 번호 '13 / 16' 은 7:22.07 (S4 재리뷰 r5 P3-2 처분) · 대안 = 두 쉼 맞바꾸기 | 그대로 (1저자 12-16 *"ㄱㄱ"* · S9c 가 다른 고칠 곳을 내면 그때 함께) |
| K2 | 8:40.4–8:43.0 | s15a · s15_l02 | S9b r5 P3-2 — 첫 질문 그림 되부름이 사라진 뒤 첫 문헌 표지까지 2.6 s 성긴 화면 · 대안 = 첫 표지 닻 '대부분' → '눌린' | 그대로 (같은 결정) |
| K3 | 4:58.9 | s09_l02 | S9b r5 P3-3 = S4 재리뷰 r5 P3-1 — 문장 머리 '그런데' 가 약 61 s 안 세 번째 | 그대로 (1저자가 정한 문장) |
| K4 | 0:25.5–0:28.2 | s01c · s01_l07 | S9b r5 P3-4 — 첫 질문이 거의 빈 화면에서 시작 · '?' 는 0:28.17 (r2 S9b 빈 화면 2 · r4c3 S9b 와 같은 자리) | 그대로 |
| K5 | 4:25.8–4:31.2 | s08_l03b | S9b r4c3 P3-1 — '개발 자료' 공통 알림이 시험 설명 → 목적 사이에 끼임 | 그대로 (1저자 12-16) |
| K6 | 4:03–7:20 | s07_l07 · s09_l03 · s09_l05 · s10_l05 · s11_l05 · s12_l09 | S9b r4c3 P3-3 — 알갱이마다 속도장을 두는 방식의 이름이 넷 ('알갱이마다 따로' · '하나하나 따로' · '알갱이별' · '알갱이마다 속도장을 두는 방식') | 그대로 (1저자 12-16) |
| K7 | 0:28–1:00 | s01c ↔ s02b | 앞 판 전체 S9b P2-3 — '자리 · 모양' 두 그림과 같은 물음이 첫 1 분 안에 두 번 | 저자가 받아들임 (1저자 12-16 Q3 · 알려진 한계) |
| K8 | 5:11.1–5:16.7 | s09_hl0 (s09b) | '한 덩어리' 쪽을 두르는 점선 상자가 데이터 클립에 약 1.36 s 가려짐 (앞 판부터) | 그대로 (클립을 다섯 조각으로 얹어야 해 하지 않음 · 본 세션 12-16) |

- 목소리 쪽 남은 것 (큰 높이 뜀 하나 · 숨 기록과 소리가 다름 · 문장 이득) = 1저자 귀 몫 (S11) — 이 리뷰 범위 밖 (07_rubric/rubric_ep04_v5.md 목소리 칸).

## 4. 질문 (답마다 P1 · P2 · P3 또는 '지적 없음')

| # | 질문 | 볼 자리 |
|---|---|---|
| C1 | **숫자 ↔ 출처** — 화면 · 말의 숫자마다 카드 · 리포 기록의 값 · 반올림 · 단위 · 조건과 맞는가.  특히 s01 (1.6 · 7.9 %) · s03 (68.3 · 75.4 % · 약 3.8 → 1.1 GPa) · s04 (20 %) · s07 (0.78 → 0.97 · 원판 300 · E 10 MPa · 항복 0.4 MPa) · s08 (14.9 · 18.0 · 4.1 · 3.0 % · 기준 5 %) · s10 (−20.2 · −18.9 · −29.4 %) · s11 (1.18–1.63 배 · 18 · 9/9 · 약 0.95 · 띠 0.94–1.00 · 앞선 연구 ≈ 0.97) · s12 (11.1 · 14.8 % · 51 + 13) · s13 (20 × 20 × 18 µm · 16 · 2555 · 27.8 → 34.7 %) · s14 (6.0 · 4.4 % · 48 · −17 · 69 %) · 데이터 클립 안의 숫자 | 03_numbers/sources.md · 03_numbers/screen_numbers_r5.md · 04_cards/card_paths.md (카드 원문 · 리포 기록) · 08_frames_0p5s/ |
| C2 | **한정어** — 05_qualifiers/qualifiers.md 의 한정어가 화면 (출처 줄 · 표지) 이나 말에 살아 있는가 · 떨어지거나 약해진 곳.  특히 '개발 자료 · 판정에 쓰지 않음' (s13) · '2D 상대 비교 · 실제 펠릿 값 아님' (s10 · s12) · '미리 정한 순서의 값' (s14 의 48 · −17) · '저희가 미리 정한 띠' (s11) · '같다는 뜻 아님' (s12) · '값은 수렴 전' (s11 · s15) · 사방에서 누름 · 감압은 0 아님 (s03) · 단일상 펠릿 · 다이 안 · 활물질 값은 위 끝 (s01) · 판 올림 = 그림용 · 검증 전 (s08) | 05_qualifiers · 03_numbers/screen_text_r5.tsv · 02_scenes/scene_table_r5.md · 프레임 |
| C3 | **과학 주장** — 사실 / 해석 / 모름이 말로 갈리는가 · 디커플링 안 한 기전 단정 · 최상급 · `brief.md` §4 '말하지 않는 것' 위반 ("2D 통과" · "수렴" · '가를 수 없었다' → '같았다' · 2D 값을 실제 펠릿처럼 · 몫 나눔 일반화 · 규칙의 제안을 '결정' 으로).  특히 s04_l05–l06 (구슬 계산의 단면) · s09_l05b (다리 문장 = 해석) · s13_l06–l07 (동그라미 = 관찰) · s15_l02–l03 (문헌 근거 → '둘 다로 봅니다') · s15_l02b (단면 사진 — 카드가 받치는가) · s16_l02–l03 (끝 문장의 세기) | 01_script/script.md · 02_scenes/scene_table_r5.md · 카드 |
| C4 | **용어 · 인용** — 수송 tortuosity 의 정의 (고체전해질 몫 × 고유 전도도 ÷ 실제 전도도 · 제곱근 아님 · 기하학적 tortuosity 와 섞지 않음 · 값에 맞춘 경로 그림 없음) · 문헌 문장이 카드의 인쇄 문장과 뜻이 같은가 (Sulsky 1994 = '출발점으로 꼽히는 연구' · Homel 2017 경고의 조건 · Bardenhagen 2000 · Cárdenas-Barrantes 2022 · Thompson 2026 '결함으로 보이는 흔적') · 처음 나온 약어를 말로 푸는가 | s05 · s07 · s14 · 카드 |
| C5 | **흐름** — 첫 30 s 안에 질문 하나 · 기승전결 · 끝이 첫 질문의 답으로 닫히는가 · s08–s14 (저희 계산 · 약 4 분 20 초) 이 진행 보고처럼 들리는가 · 전환마다 늦음 · 이름 · 자리 | 02_scenes/scene_table_r5.md · 08_frames_0p5s/_sheets_1s/ · 06_reviews/final_flow_review_r5.md |
| C6 | **공개 안전** — 화면 · 말 · 자막 · 데이터 클립에 내부 표지 (잡 번호 · 기계 · 서버 이름 · 가지 · 커밋 · 원장 번호 · 내부 단계 코드 · 시드 번호 · 팔 이름) · 사람 이름 · 미공개 랩 실측 · 원고 · 철회값 (`docs/reviews/claims.json` 의 quotation_ban) 이 없는가 · 저희 계산 값이 공개 허락 범위 (공개판 편 · 값 옆 표지와 함께) 안인가 · 꾸밈 그림 표지 ('일러스트 (AI 생성)') | 프레임 전부 · 03_numbers/screen_text_r5.tsv · 01_script/ep04_r5.srt · 09_watch/transcript.md |
| C7 | **이미 정한 것** (§3 K1–K8) 을 그대로 둬도 되는가 — 올려야 할 까닭이 있으면 그 등급과 까닭 | §3 · 06_reviews |
| C8 | **받아쓰기 어긋남 35 곳** 가운데 숫자 · 이름 · 용어를 바꿀 수 있는 곳 (예 '아홉' → '구' · '셋 · 둘' · '점' → '전' · '엠피엠' → 'npm' · '투오' → '토') — 읽는 꼴 (03_numbers/screen_numbers_r5.md §2 · 01_script/script.md) 이 화면 숫자와 맞는가 · 귀 판정은 1저자 (TTS 잘못 읽음 ↔ 받아쓰기 잘못 들음은 가르지 않아도 된다) | 09_watch/cer.json · 09_watch/evidence.md §6 |
| C9 | **꾸러미 생성물** 이 정본 (`scenes.json` · `sources.md` · 카드 · 리포 기록 · 프레임) 과 어긋나는 곳 | 02_scenes · 03_numbers · 04_cards · 05_qualifiers · 08_frames_0p5s/_index.tsv |

## 5. 돌려받을 것

- **판정문 하나** — Codex = docs/avi/ep04_mpm/review/external_review_codex_r5.md · agy = docs/avi/ep04_mpm/review/external_review_agy_r5.md (둘 다 새로 만들 파일)
  - 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 그 범위 · 받은 꾸러미 ZIP sha256 과 MANIFEST 대조 결과 · MP4 를 받았으면 그 sha256 · agy 는 '[AGY 독립 반박 · Antigravity · Codex verified 아님]' 표지
  - 새 P1 · P2 · P3 (§2 꼴) · C1–C9 답 · 본 것 (꾸러미 파일 · 프레임 범위 · 카드 · 리포 기록) · 못 본 것 · 돌린 명령
- **증거** — Codex = docs/reviews/codex_ep04_s9c_r5_evidence_20261216/ · agy = docs/reviews/agy_ep04_s9c_r5_evidence_20261216/ (바이트 그대로 두는 자리) — 네가 만든 표 · 스크립트 · 출력만.  꾸러미 파일 (프레임 · 받아쓰기 · 대본 사본) 은 다시 넣지 말고 이름으로 부른다.
- **Claude 인계 ZIP** (relay 꼴) — CODEX_EP04-R5-S9C-1216_review.zip · AGY_EP04-R5-S9C-1216_review.zip — 반입할 커밋의 패치 (git format-patch <PIN>..네 가지) · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋) · 안의 REVIEW.md 첫 줄 = '[CODEX 독립 리뷰] EP04-R5-S9C-1216 — <판정>' 또는 '[AGY 독립 리뷰] EP04-R5-S9C-1216 — <판정>' · 둘째 줄 = '요청: docs/avi/ep04_mpm/review/external_review_request_r5.md'.

## 6. 지킬 것

- 고치지 않는다 — 대본 · 장면 · 음성 · 렌더 · `docs/avi/ep04_mpm/` 의 기존 파일 · 원장 (`docs/reviews/findings.json`) · 진행 기록 · CLAUDE.md.  고칠 문안은 판정문에만.
- 보내지 않는다 — MP4 · 프레임 · 받아쓰기 · 꾸러미를 다른 서비스 · 사람에게 보내거나 올리지 않는다 · TTS · 새 렌더 · 새 계산 · 서버 접속 · 잡 없음.
- **열지 말 것** (다른 트랙 제한 자료 · 검색 명령 안에서도 경로를 뺀다): Rint ② σ `verdict_results.json` · `docs/data/req03_trackb_pellet_20261207/` · `docs/reviews/w_ad_req04_order_estimate_20261208.md` · Stage 2B 결과 · Wave 1H 14c 결과 (리포에 없음).
- 판정문 · 증거에 서버 주소 · 포트 · 계정 · 개인 경로 · 사람 이름 · 메일을 쓰지 않는다 (리포 공개).
- 이번 회차 다른 창의 판정문이 리포에 있어도 열지 않는다.
- HOLD = §2 의 새 P1 만.

## 7. 확인 명령 (읽기만)

```bash
sha256sum EP04_R5_S9C_bundle.zip                      # c83b20f15efc268d8de55fcbcba20b7f0ce5a951c6212678cd538162279dee10
unzip -q EP04_R5_S9C_bundle.zip -d <리포 밖 폴더>
cd <리포 밖 폴더>/EP04_R5_S9C_bundle && sha256sum -c MANIFEST.sha256 | grep -vc ': OK$'   # 0
git fetch origin claude/friendly-meitner-lldvar
git show 7044ddf6c:litdb/papers/<slug>.md             # 카드 원문 (blob = 04_cards/card_paths.md)
git show <PIN>:docs/avi/ep04_mpm/sources.md | sha256sum   # = 꾸러미 03_numbers/sources.md (991fbe55…)
python3 -I docs/avi/tools/ban_sweep_files.py <꾸러미의 글 파일 …>   # 철회값 (docs/reviews/claims.json quotation_ban)
```

## 끝. 첫 프롬프트 (1저자가 앱에 붙여넣는 것 · relay 스킬 §5-1 + §5-2 꼴 · <PIN> = 이 요청서를 담은 커밋 · Claude 가 채워 드린다 · 꾸러미 ZIP 을 같이 첨부)

### Codex 반박 창

```
너는 1저자의 GitHub 리포 yonghoon7153-source/Yonghoon-DEM-DFT 에서 일한다.
1. 처음 한 번, 새 폴더에 clone 한다 (줄끝을 바꾸지 않게 · 다음부터는 git fetch 로 받기만):
   git clone --config core.autocrlf=false https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT <폴더>
   git fetch origin claude/stoic-knuth-NObVQ-backup
   그리고 claude/stoic-knuth-NObVQ-backup 의 <PIN> 에서 네 가지 codex/review-ep04-s9c-r5-1216 을 만든다.
2. 시작 전에 CLAUDE.md · .claude/skills/relay/SKILL.md · .claude/skills/avi-generate/SKILL.md (맨 앞 표 S9c 행 · §3 · §9) 를 읽는다. CLAUDE.md 가 앞선다.
3. 가지: Claude 작업 가지 = claude/stoic-knuth-NObVQ-backup (리뷰 핀 <PIN>) · 본 가지 = claude/stoic-knuth-NObVQ · 최신 인계 = docs/handoff_return_to_stoic_knuth_20261214.md.
   이 가지들과 claude/rint2-seal-20261118 에는 쓰지 않는다. 네 가지에만 로컬 커밋하고, GitHub 에 push 하지 않는다.
   넘긴 커밋은 rebase · amend 로 고치지 않는다 (고칠 것은 새 커밋). 결과는 Claude 인계 ZIP 으로 만들고, 1저자가 Claude 세션에 올려 반입시킨다.
4. 리포는 공개다: 서버 주소 · 포트 · 계정 · 홈 경로 · 동료 이름 · 메일을 리포에 쓰지 않는다.
5. 계산 서버 (CPU 큐 · GPU) 에 접속하지 않고, 잡을 발사 · 취소하지 않는다. Rint σ (verdict_results.json) 를 열어 보지 않는다.
6. 답은 한국어로 짧게. 확인 안 된 것은 [미확인], 추정은 [추정] 으로 적는다.

할 일 = 영상 반박 리뷰 (AVI S9c). 요청서 docs/avi/ep04_mpm/review/external_review_request_r5.md
(요청 ID EP04-R5-S9C-1216 · 리뷰 핀 = claude/stoic-knuth-NObVQ-backup 의 <PIN>) 를 읽는다.
먼저 첨부한 꾸러미 ZIP 을 sha256 으로 확인한다 (EP04_R5_S9C_bundle.zip = c83b20f15efc268d8de55fcbcba20b7f0ce5a951c6212678cd538162279dee10).
다르면 멈추고 1저자에게 알린다. 같으면 리포 밖 폴더에 풀어 MANIFEST.sha256 으로 전부 대조한다.
MP4 를 같이 받았으면 sha256 (5c0b839c0f2867b18194afa36b0f2e1d9decd6f97ed5bc6ca9ce812f8017c595) 도 먼저 대조한다.
범위 = 요청서 §0 · §4 전부 — 내용 (과학 주장 · 한정어 · 화면 · 말의 숫자 ↔ 출처 카드 · 리포 기록) · 흐름 · 공개 안전.
제작 쪽 설명이 아니라 카드 원문 · 리포 기록 · 꾸러미 프레임 · 네가 직접 한 대조로 판정한다.
판정문 하나 = docs/avi/ep04_mpm/review/external_review_codex_r5.md
  - 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 그 범위 · 꾸러미 ZIP · MANIFEST 대조 결과
  - 새 P1 · P2 · P3 (번호 · MP4 시각 · 장 / 샷 / 문장 id · 근거 · 지금 → 고칠 문안)
  - 요청서 C1–C9 답 · 본 것 · 못 본 것 · 네가 돌린 명령
증거는 docs/reviews/codex_ep04_s9c_r5_evidence_20261216/ 에 바이트 그대로 둔다 (꾸러미 파일은 다시 넣지 않고 이름으로 부른다).
이번 회차 agy 판정문이 리포에 있어도 열어 보지 않는다.
열지 말 것 = 요청서 §6 의 제한 자료 — 검색 명령 안에서 경로를 뺀다.
ZIP 이름 = CODEX_EP04-R5-S9C-1216_review.zip · 그 안 REVIEW.md 첫 줄 = [CODEX 독립 리뷰] EP04-R5-S9C-1216 — <판정> · 둘째 줄 = 요청: docs/avi/ep04_mpm/review/external_review_request_r5.md.
근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
시작 전에 1저자에게 추론 강도를 묻는다. 좁은 재확인이 아니라 요청서 범위 전부를 본다.
HOLD = 숫자 · 주장 · 공개 안전이 바뀌는 새 P1 만 (P2 · P3 = 고칠지 1저자 · 알려진 한계로 적는다).
끝나면 네 가지에 커밋하고 Claude 인계 ZIP 을 만든다 — 반입할 커밋의 패치 (git format-patch <PIN>..codex/review-ep04-s9c-r5-1216) · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋).
그리고 1저자에게 ZIP 이름 · 판정 한 줄을 알린다.
```

### agy 반박 창 (Antigravity)

```
너는 1저자의 GitHub 리포 yonghoon7153-source/Yonghoon-DEM-DFT 에서 일한다.
1. 처음 한 번, 새 폴더에 clone 한다 (줄끝을 바꾸지 않게 · 다음부터는 git fetch 로 받기만):
   git clone --config core.autocrlf=false https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT <폴더>
   git fetch origin claude/stoic-knuth-NObVQ-backup
   그리고 claude/stoic-knuth-NObVQ-backup 의 <PIN> 에서 네 가지 agy/review-ep04-s9c-r5-1216 을 만든다.
2. 시작 전에 CLAUDE.md · .claude/skills/relay/SKILL.md · .claude/skills/avi-generate/SKILL.md (맨 앞 표 S9c 행 · §3 · §9) 를 읽는다. CLAUDE.md 가 앞선다.
3. 가지: Claude 작업 가지 = claude/stoic-knuth-NObVQ-backup (리뷰 핀 <PIN>) · 본 가지 = claude/stoic-knuth-NObVQ · 최신 인계 = docs/handoff_return_to_stoic_knuth_20261214.md.
   이 가지들과 claude/rint2-seal-20261118 에는 쓰지 않는다. 네 가지에만 로컬 커밋하고, GitHub 에 push 하지 않는다.
   넘긴 커밋은 rebase · amend 로 고치지 않는다 (고칠 것은 새 커밋). 결과는 Claude 인계 ZIP 으로 만들고, 1저자가 Claude 세션에 올려 반입시킨다.
4. 리포는 공개다: 서버 주소 · 포트 · 계정 · 홈 경로 · 동료 이름 · 메일을 리포에 쓰지 않는다.
5. 계산 서버 (CPU 큐 · GPU) 에 접속하지 않고, 잡을 발사 · 취소하지 않는다. Rint σ (verdict_results.json) 를 열어 보지 않는다.
6. 답은 한국어로 짧게. 확인 안 된 것은 [미확인], 추정은 [추정] 으로 적는다.

할 일 = 영상 반박 리뷰 (AVI S9c). 요청서 docs/avi/ep04_mpm/review/external_review_request_r5.md
(요청 ID EP04-R5-S9C-1216 · 리뷰 핀 = claude/stoic-knuth-NObVQ-backup 의 <PIN>) 를 읽는다.
먼저 첨부한 꾸러미 ZIP 을 sha256 으로 확인한다 (EP04_R5_S9C_bundle.zip = c83b20f15efc268d8de55fcbcba20b7f0ce5a951c6212678cd538162279dee10).
다르면 멈추고 1저자에게 알린다. 같으면 리포 밖 폴더에 풀어 MANIFEST.sha256 으로 전부 대조한다.
MP4 를 같이 받았으면 sha256 (5c0b839c0f2867b18194afa36b0f2e1d9decd6f97ed5bc6ca9ce812f8017c595) 도 먼저 대조한다.
범위 = 요청서 §0 · §4 전부 — 내용 (과학 주장 · 한정어 · 화면 · 말의 숫자 ↔ 출처 카드 · 리포 기록) · 흐름 · 공개 안전.
제작 쪽 설명이 아니라 카드 원문 · 리포 기록 · 꾸러미 프레임 · 네가 직접 한 대조로 판정한다.
판정문 하나 = docs/avi/ep04_mpm/review/external_review_agy_r5.md
  - 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 그 범위 · 표지 = Antigravity 독립 반박 (Codex verified 아님) · 꾸러미 ZIP · MANIFEST 대조 결과
  - 새 P1 · P2 · P3 (번호 · MP4 시각 · 장 / 샷 / 문장 id · 근거 · 지금 → 고칠 문안)
  - 요청서 C1–C9 답 · 본 것 · 못 본 것 · 네가 돌린 명령
증거는 docs/reviews/agy_ep04_s9c_r5_evidence_20261216/ 에 바이트 그대로 둔다 (꾸러미 파일은 다시 넣지 않고 이름으로 부른다).
이번 회차 Codex 판정문이 리포에 있어도 열어 보지 않는다.
열지 말 것 = 요청서 §6 의 제한 자료 — 검색 명령 안에서 경로를 뺀다.
ZIP 이름 = AGY_EP04-R5-S9C-1216_review.zip · 그 안 REVIEW.md 첫 줄 = [AGY 독립 리뷰] EP04-R5-S9C-1216 — <판정> · 둘째 줄 = 요청: docs/avi/ep04_mpm/review/external_review_request_r5.md.
근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
시작 전에 1저자에게 추론 강도를 묻는다. 좁은 재확인이 아니라 요청서 범위 전부를 본다.
HOLD = 숫자 · 주장 · 공개 안전이 바뀌는 새 P1 만 (P2 · P3 = 고칠지 1저자 · 알려진 한계로 적는다).
끝나면 네 가지에 커밋하고 Claude 인계 ZIP 을 만든다 — 반입할 커밋의 패치 (git format-patch <PIN>..agy/review-ep04-s9c-r5-1216) · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋).
그리고 1저자에게 ZIP 이름 · 판정 한 줄을 알린다.
```
