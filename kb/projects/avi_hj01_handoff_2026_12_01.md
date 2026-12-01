---
title: AVI hj01 인계 ZIP — 담을 것 목록 (DEM 브랜치 AVI · MCP 스킬 개발용)
date: 2026-12-01
updated: 2026-12-02
tags: [avi, video, handoff, hj01, tts, skill]
status: ✅ 최종 인계 ZIP 보냄 12-02 (sha256 a25b7682… · 212 MB · 915 파일 · ZIP 1 을 대신함) · hj01 최종 r13 · 승인 ① ② 받음
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: user-original
---

# AVI hj01 인계 ZIP — 담을 것 목록

> 사용자 2026-12-01: *"지금 dem 브랜치에서 avi 스킬을 포함한 mcp 스킬을 발전중에 있는데 지금 이 영상을 만들면서 했던 결과물, 피드백,
> 그리고 우리가 독자적으로 했던부분들을 잘 zip으로 해서 최종적으로 인계할거니까 잘 기억해둬줘용"*
> 받는 쪽 = DEM 브랜치 세션 (AVI · MCP 스킬을 고치는 쪽). 스킬 파일은 사용자가 고친다 (*"원래 브랜치에 있는 스킬은 내가 고칠게 · 따로 건들지는 말고"*) —
> 이 ZIP 은 **재료**만 넘긴다. 스킬 수정안은 '제안' 으로만 싣는다.

## 0. 지금 위험 · 순서

- ⚠ 원본이 **클라우드 scratch 에만 있다** — 컨테이너가 회수되면 사라진다. 그래서 한 번에 묶지 않고 둘로 나눈다.
  - **1 차 ZIP**: hj01 최종이 끝나는 대로 바로 묶어 사용자에게 보낸다 (결과물 · 피드백 · 기준 영상 측정).
  - **2 차 ZIP**: 검사 덧붙임 (받아쓰기 · ECAPA · VAD) 과 Qwen3-TTS · MeloTTS 비교가 끝나면 보낸다.
- 리포에는 이 목록만 둔다 (영상 · 음성 · 대본 원본은 리포에 안 올린다).
- scratch 뿌리 = 세션 scratchpad (`…/scratchpad/`). 아래 경로는 그 아래 상대 경로다.

## 1. 결과물 (hj01 · [혁주] 설명 영상)

| 무엇 | 자리 (scratch) | 비고 |
|---|---|---|
| 최종 영상 · 썸네일 · 자막 | `avi_hj/work/hj01_lzo_interface/` 의 `hj01_lzo_interface_r12.mp4` · `thumbnail_r12.png` · `hj01.srt` · `description_draft.md` | 최종 = r12 (637 s · sha256 3a129372…) · 옛 `…_final.mp4` = r9 (828b0d62…) |
| 장면 · 시간표 · 대본 | 같은 폴더 `scenes.json` · `timeline.json` · `script.md` · `script_header.md` · `tts_typecast.tsv` · `tts_plain.txt` · `sources.md` · `brief.md` | `say` 칸 = 읽는 꼴 |
| 음성 장부 · 검사 | `audio_in/typecast_ledger.json` · `qc_report_final.json` (r8 · r9 판도 같이) · `qa/` | 공개판 = Typecast 문정 · smart · 1.0 |
| 점수표 | `rubric_hj01_r9_final.md` + 최종판 점수표 (조수가 낼 것) | 10 점 기준표 |
| 판단 기록 | `DECISIONS.md` (시각 · 1저자 말 원문 · 처분) | 피드백 #1–#6 · r10 승인 · 흐름 검수 |
| 단계별 비용 · 손일 | `COMPARE_LOG.md` (단계 · 걸린 시간 · 다시 한 횟수 · 막힌 곳 → 푼 법 · 쓴 도구 · 손으로 한 일) | ⭐ 조수가 **나중 MCP 판과 같은 칸으로** 쓰고 있다 — 인계의 축 |

## 2. 피드백 (사용자 · 반박 · 검수)

- 사용자 피드백 #1–#6 원문과 처분: `DECISIONS.md` · `review/*_changes.md` (s2b · s4 r2–r5 · r8–r12) · `review/script_review_r1–r3.md` · `review/r11_line_diff.md` · `review/r12_line_diff.md`.
  - #6 (12-01 저녁) 항목: 숨소리 · 쉼 · 1:35 큰 소리 · meV 읽기 · 장 동그라미 · 기승전결 · 질문으로 끝내지 않기 · litdb 근거 · 썸네일.
- 판 스냅숏: `review/frozen_r1 … frozen_r12` + 각 `.sha256` (판마다 무엇이 바뀌었는지 되짚는 근거).
- 바깥 반박 (agy · ⚑보조): 리포 `kb/reviews/agy_EX_prompt_hj01_video_script_2026_12_01.md` · `agy_EX_reply_…` · `claude_EX_reconcile_…`.
- 독립 흐름 검수 (r11 · 흐름 7/10 · '고치면 좋음') 와 사용자 *'권고대로 해'* → r12: `DECISIONS.md` 12-01 22:50 줄.
- 스킬 고칠 거리 초안: `review/skill_fix_s4b_draft.md` (제안 · 스킬 주인이 정한다).

## 3. 우리가 스킬 밖에서 한 것 (독자 작업)

### 3-1. 기준 영상 (ep01 믹서 introduction) 측정

- 원본 · 해시: `mixer_xfer/mixer_intro.mp4` · `mixer_xfer/SHA256SUMS`.
- 보기 · 받아쓰기: `watch_mixer/` (장면 사진 · `sheet_1–4.jpg` · `transcript_fw.txt/json` — faster-whisper 로컬) · `fw_scripts/transcribe_wav.py`.
- 목소리 비교 도구 · 결과: `voice_cmp/` (`measure.py` · `measure2.py` · `sent_level.py` · `sent_rate.py` · `spec.py` · `qc_ref.py` · `spec_compare.png` · `ref_ep/audio/audio_qc_mixer_intro.md/json`).
- 측정에서 나온 것:
  - 목소리 음역이 같다 (중앙값 234 대 232 Hz) — 차이는 **문장 끝 억양 · 문장 사이 높낮이 · 쉼의 다양성 · 무음 틈 없음**이었다.
  - ⭐ 사용자 12-01: *"믹서는 내가 조교를 엄청 해서 그런거야"* — 그 차이는 **사용자가 손으로 튜닝한 몫**이다.
    자동 경로 (voice-auto) 가 따라가야 할 목표로 읽는다 (다른 TTS 엔진이나 복제 때문이 아니다).
  - 측정 중 바로잡은 것 셋 (같은 실수를 막으려고 남긴다):
    - 기준 영상도 문장 사이에 디지털 무음을 넣는다.
    - 문장 안 짧은 쉼은 hj01 이 모자라지 않다 (1.17 대 1.01).
    - whisper 구간으로 문장 끝을 판정하면 치우친다 → 문장부호로 다시 묶었다.
- 앞선 참고 영상 분석: `ref_video/` (`cardfx` · `meas` · `pick` · `run.json`).

### 3-2. hj01 조립 손일

- 판별 조립 · 편집 스크립트: `avi_hj/build_scenes_r0–r6.py` · `avi_hj/edit_r1–r11.py` · `edit_r12_scenes.py` · `r10_lines.txt` · `r10_shots.txt` · `r11_scenes.txt` · `r12_scenes.txt`.
- 반박 꾸러미 만들기: `avi_hj/ext_review/make_package.py` (음성 시험 `neg` 포함).
- 작업 폴더 안 도구: `avi_hj/work/hj01_lzo_interface/tools_local/`.
- 글꼴: Pretendard 1.3.9 (OFL) — ZIP 에는 안 넣고 판 · 출처만 적는다.

### 3-3. 검사 덧붙임 (12-01 사용자 '권고대로' · 카톡 목록에서 가져옴)

스킬 밖 · scratch 분석만 · 로컬만 (내부판 대본도 밖으로 안 나간다). 스킬의 voice-auto 는 테이크를 **이웃 문장과 높이가 덜 튀는 쪽**으로만 고른다.
대본대로 읽었는지 · 목소리가 같은지는 기계가 안 봐서 그 빈칸을 채운다.

| 검사 | 도구 (라이선스) | 보는 것 |
|---|---|---|
| 받아쓰기 왕복 | faster-whisper large-v3 (MIT) | 대본 `say` (읽는 꼴) 와 글자 오류율 — 약어 · 숫자 잘못 읽은 줄 |
| 목소리 같음 | speechbrain ECAPA (Apache-2.0) | 줄마다 목소리 결이 흔들리는지 |
| 말 구간 | Silero VAD (MIT) | 숨 · 쉼을 말과 가르기 (에너지 문턱이 못 가른 것) |

- 걸린 줄 = **들어 볼 후보**다. 판정이 아니다 (받아쓰기도 전문 용어를 틀린다).
- 결과 · 스크립트 자리: `tts_cmp/` (2 차 ZIP).

### 3-4. Qwen3-TTS · MeloTTS 비교 (12-01 사용자 · 별도 실험)

- 사용자: *"qwen3-TTS는 melotts랑 같이 비교로 해보고 typecast 문정은 유지할거야 · 그거랑 별도로 해줘"* — 공개판 목소리는 **Typecast 문정 그대로**다.
  이 비교는 **내부판 로컬 TTS 후보** 비교다.
- 같은 9 문장: r11 오디션 문장 (`qa/r11_audition/smart/scenes.json` 의 `say`) — 문정 smart 녹음이 기준.
- MeloTTS: 스킬 도구 `avi_melo.py lines` 그대로 (MeloTTS-Korean · 고정 판 · 화자 KR · 빠르기 1.2 · 문장 통째).
- Qwen3-TTS: `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice` · 화자 Sohee (한국어 원어민 여성 프리셋 · Apache-2.0).
  남의 목소리를 복제하는 Base 판은 쓰지 않는다 (동의받은 녹음이 있을 때만).
- 내는 것: 문장별 wav · 세 목소리 나란히 듣기 묶음 · 지표 (빠르기 · 높이 · 문장 끝 · 받아쓰기 오류율 · 목소리 일관성 · 만드는 속도) · 10 점 기준표 · 판 · 해시 · 라이선스.
- ✅ **결정 (1저자 12-02)**: *"문정을 기본 내부는 melo로 하면 좋겠네 ㅇㅇ"* — 공개판 = 문정 · 내부판 = Melo (스킬 규칙 그대로) · Qwen3 는 안 쓴다 · 비교 기록 = scratch `tts_cmp/REPORT.md` (2 차 ZIP).
  - 숫자: 받아쓰기 다르게 들은 줄 문정 0 · Melo 1 · Qwen 2–3 · 쉼표 없는 자리 쉼 Qwen 2–3 줄 · 한 목소리 Melo 0.910 · 문정 0.895 · Qwen 0.85.

## 4. 지킨 규칙 (받는 쪽이 알아야 할 것)

- 방법 = 스킬 1 차 완결판 그대로 (2 차 변경은 안 씀) · 스킬 파일 안 고침.
- 공개판 음성 = Typecast 문정 (키 · 결제는 1저자에게 묻는다) · 내부판 대본은 바깥 TTS · 받아쓰기 서버로 안 보낸다.
- 사람 이름 없음 ('요청 문서') · 기업 이름 없음 · 문헌 숫자 없음 · 그림 라벨 영어.

## 5. 묶는 법

- ZIP 안 배치: `A_outputs/` (1 절) · `B_feedback/` (2 절) · `C_independent/` (3 절) · `RULES.md` (4 절) · `MANIFEST.sha256` (파일마다 sha256) · `README.md` (이 목록의 짧은 판).
- 빼는 것: venv · 모델 가중치 · 캐시 · 글꼴 원본 (판 · 출처만).
- 받은 뒤 해시 대조 줄을 같이 준다 (CLAUDE.md §산출물 회수 기본 경로).
- 묶을 때마다 이 문서 `status` 와 아래 기록을 고친다.

## 기록

- 2026-12-01 밤: 목록 작성 (hj01 = r12c 렌더 마무리 중 · 비교 환경 설치 시작).
- 2026-12-02 00:4x: **1 차 ZIP 보냄** — `avi_hj01_handoff_zip1_2026_12_02.zip` · sha256 `ad704c0d36acb960ef9955fdc140c7cc94dca40dc9725520c0bb4dd88dfb4116` · 804 파일 (A 278 · B 197 · C 324) · 뺀 것은 ZIP 안 `SKIPPED.tsv` · hj01 최종 = r12 (`3a129372…` · 637 s) · 빌더 = scratch `handoff_scripts/build_zip1.py` (2 차도 같은 꼴).
- 2026-12-02 01:5x: **최종 인계 ZIP 보냄** — `avi_hj01_handoff_final_2026_12_02.zip` · sha256 `a25b7682ffd94342bdd275c429e6a1dd33baf794b7464afa8197e2e7d24c85b2` · 915 파일 (A 304 · B 223 · C 382 · 뿌리 6) · ZIP 1 을 대신함 · hj01 최종 = r13 (`4037c60d…` · 635.70 s) · 승인 ① (*'이거말고는 괜찮아 수정하고 승인'*) · 승인 ② (*'승인이야'* · 꾸러미 `2a89718e…` · 시청자 대본 `1ee4a597…` · 문헌 넷 더한 판) · 목소리 결정 (공개판 문정 · 내부판 Melo) · 스킬 고칠 거리 여덟 (`SKILL_FIXES.md`) · 빌더 scratch `handoff_scripts/build_final.py`.
- 2026-12-02: **덧붙임 ZIP — 검사 스크립트 여덟** (사용자 요청 · 최종 ZIP 빌더가 `s4_tmp` · `s5_tmp` 를 안 훑어서 빠짐) — `hj01_check_scripts_2026_12_02.zip` · sha256 `ae8549dd30df5f5cb9bf38166a20ab1fe2b22aede5ae215cb6b51758822d38c4` · s5_check · final_sync · three_way · num_scan · s5_strips · sched_dump · integration_r8_extra · thumb_r10 (있는 그대로 · SHA256SUMS · README) · 사람 이름 · 메일 · 계정 경로 0 · ⚠ 일곱 개가 scratch 절대 경로 상수를 박고 있다 (리포 이름 든 경로) · 같은 `s3_tmp` · `s4_tmp` · `s5_tmp` 에 스크립트가 60 개 남짓 더 있다 (안 묶음 · 사용자가 부르면).
