# ep04 S11 공개판 r6 — 꾸러미 · 판 대조 · 공개 검사 · 화면 확인 (2026-12-16)

> **무엇** — 1저자 12-16 *"ㅇㅇ 승인이야 이거 webapp에 추가해서 넣어줘 고생했어"* (r6 MP4 를 듣고 · 본 세션 전달) = 승인 ① (들은 MP4) + 승인 ② (공개 지시) — `DECISIONS.md` 12-16 두 줄.  스킬 `.claude/skills/avi-generate/SKILL.md` §13-1 (S11 → 공개판) 순서대로 했다.
> **누가** — 음성 / 렌더 조수 (r6 렌더를 한 조수) · 본 세션 지시.  1저자는 꾸러미 sha256 을 보기 전에 공개를 지시했다 — 꾸러미 내용은 승인 ① 의 r6 공개 투영이고 새 글이 없다.
> **자리** — 꾸러미 · 임시 등록 · 캡처 = 작업 폴더 (리포 밖).  리포 = 이 기록 · `DECISIONS.md` 두 줄.  MP4 · ZIP · 음성은 리포에 넣지 않았다.

## 1. 꾸러미 (공개판 · 같은 MP4 · 같은 빌드)

```
python3 -I scripts/avi_package_episode.py <작업 폴더>/ep04_mpm --id ep04_mpm --video <작업 폴더>/ep04_final_r6.mp4 -o <작업 폴더>/ep04_mpm.zip
```

- 공개판 (`--internal` 아님) · 편 id = 편 폴더 이름 ep04_mpm (소문자 · 숫자 · 밑줄 규칙 · 편 번호 = ep 뒤 숫자 4 · 같은 시리즈 '전고체 배터리 연구 노트' 의 ep01_mixer 와 같은 꼴 → 바꾸지 않음) · 갱신 2026-12-16 · 꾸린 때 21:53 KST · 종료 코드 0.
- 글 = 그 MP4 를 렌더한 작업 폴더 편 폴더 (같은 빌드) — 장면 파일 74938f08… (= 리포 r6 `scenes.json`) · 시간표 ff1a92b0… · 자막 a749151b… (둘 다 실제 음성 판 · `final_check_r6.md` §4 의 값) · 썸네일 d5562f4e… (r1 그대로).
- **꾸러미 = 작업 폴더 ep04_mpm.zip · sha256 `4663e135c58876349a4dab34b45e57950b31d34a6888fd53120574cc41ed3008` · 36,309,551 B · 멤버 8.**

## 2. 판 대조 다섯 (`episode.json` build_check · 판 build_check/2 · 허용 0.5 s · 미측정 0)

| 대조 | 값 | 결과 |
|---|---|---|
| MP4 길이 ↔ 시간표 끝 | 601.8 s (ffprobe) ↔ 601.79 s | 통과 |
| 자막 수 ↔ 시간표 자막 수 | 297 ↔ 297 | 통과 |
| 자막 마지막 줄 ↔ 시간표 마지막 자막 | 596.791 ↔ 596.791 s | 통과 |
| 자막 마지막 줄 ≤ MP4 길이 | 596.791 ≤ 601.8 s | 통과 |
| 장면 문장 (id · 글) ↔ 시간표 문장 | 120 ↔ 120 | 통과 |

- 꾸러미의 MP4 sha256 (`episode.json` files) = `31e8112166e646705d980622fd85f06a6aea8f7ab93456730916ca4461cefead` = 승인 ① 의 값과 같다.

## 3. 공개 안전 검사 · 출처 대조 · 손 확인

- **공개 안전 검사** (`episode.json` public_check) = 통과 — 규칙 9 (IP 주소 · 루프백 · 주소:포트 · 홈 경로 · 내부판 파일 이름 · 잡 번호 · 제작 표지 · 철회값 42 패턴 · git 커밋 식별자) · 글 파일 5 · 걸림 0 · 내부 숫자 목록 = 없음 (공개판 편 · 저희 계산 값 화면 · 말 가능 = `brief.md` Q1 · 작업 폴더에 internal 폴더 없음).
- **출처 대조** (source_check) = 통과 — 화면 출처 줄 27 · 문헌 인용 14 · 참고 문헌 11 · 목록에 없는 인용 0 · 문헌 인용 없는 출처 줄이 있는 샷 9 (s08a · s08b · s10b · s11b · s11c · s12b · s13a · s14b · s14c = 모두 '저희 계산 …' 줄 · 기록만).
- **손 확인** (스킬 §13-4 · 기계가 못 잡는 꼴) — 시청자 대본 전부 읽음 (장면 제목 16 · 문장 120 · 참고 문헌 11 · 제작 표지 · 읽는 꼴 · 메모 없음) · 공개 장면 = 머리 여덟 칸 + 장면 (id · 제목 · 문장 id · 글 · 자막 · 샷 id · from) · 시간표 = 문장 (id · 글 · 읽는 꼴 · 장면 · 시각 · 쉼) · 자막 · 샷 · 요약 — 둘 다 경로 · 음성 파일 이름 · 목소리 ID 없음 · MP4 메타 = 부호기 이름 (Lavf · libx264) 뿐 · 썸네일 1280×720 · PNG 글 칸 없음.

## 4. 들어간 파일 (공개판 역할만)

| 파일 | 역할 | 크기 (B) | sha256 |
|---|---|---|---|
| ep04_final_r6.mp4 | video | 35,926,815 | 31e8112166e646705d980622fd85f06a6aea8f7ab93456730916ca4461cefead |
| thumbnail.png | thumbnail | 344,195 | d5562f4ee5da5cd3f2db1d3d725abe4943782fe97655c3607b6cdf4f08909467 |
| ep04.srt | subtitles | 20,436 | a749151b0de7c83e378a52b200a5c90c56cc5dbd14441d2a8133f11e0d1b343c |
| script.md | script (시청자 대본) | 14,199 | 804ef07fd72d65db3a0b778f320bbff36aa248a18ce74c82dd322379f19d3709 |
| scenes.json | scenes (공개 장면) | 36,897 | 02ee868d97f547e50324aac227bab8421314c58da5f4c8c697832ad5970a8aaa |
| timeline.json | timeline | 77,867 | ff1a92b0e1d2712b00fc2aa1f7230c5c81562dc23a94f81b797df362e55a0ea5 |
| episode.json | (꾸러미 기록) | 3,291 | da5de91028196ab544d01268e4153cbc72b107a7afbb72ec0794368bbd72666b |
| SHA256SUMS | (꾸러미 기록) | 552 | 50a0c1d5d006b707bee234050c9f3b1150b58d0ebd2d37c75fdaa484f6ba936c |

- 만든 두 파일 (`episode.json` derived) — 시청자 대본 ← 장면 파일 74938f08… (참고 문헌 ← 제작 대본 a85e8a7b… · viewer_script/1) · 공개 장면 ← 장면 파일 74938f08… (public_scenes/1 · 뺀 칸 14 종 = caption_max_chars · end_card_s · lines.emotion · lines.emphasis · lines.memo · lines.pause_after · lines.say · lines.speed · overlay_clips · script_shot_from · shots.elements · shots.pre · thumb · voice_model).
- 넣지 않음 13 (역할 밖 · 꾸러미 출력) — DECISIONS.md · brief.md · build_scenes.py · prep_assets.py · preview_overlay.py · preview_silent_base.mp4 (`--video` 로 다른 영상을 골랐다) · script_header.md · sources.md · TTS 시트 넷 · voice_audition.txt (출력의 '그 밖 1 개').  제작 기록 역할 (QC · 기준표 · README) 은 작업 폴더 편 폴더 맨 위에 없어 `excluded` = 0.
- 풀어서 SHA256SUMS 대조 = 7/7 OK.

## 5. 이 컨테이너 임시 등록 · 화면 확인

- **등록** — `WEBAPP_VIDEO_FOLDER=<임시 폴더> python3 -I scripts/avi_register_episode.py <작업 폴더>/ep04_mpm.zip` → "등록 ep04_mpm — 공개판 · 파일 6 개" · registration.json (via cli · 꾸러미 sha256 = §1 의 값).
- **웹앱** — 이 가지의 `webapp/app.py` 를 루프백 포트 5077 · 임시 등록 폴더 · 임시 자료 폴더로 띄움 → 확인 뒤 내림 · 임시 폴더 지움 (5001 · 5002 안 씀).
- **보는 도구** — Playwright 1.63 (Node) + Google Chrome (헤드리스) · 데스크톱 1440×900 · 폰 390×844 (모바일 흉내) · 루프백 밖 요청은 막고 기록 = 바탕 틀의 웹 글꼴 요청 4 (막음) · 콘솔 오류 = 데스크톱 · 폰 각 2 (모두 'Failed to load resource' · 막은 글꼴 요청 수와 같음).

| 무엇 | 무엇으로 봤나 | 결과 (따로 적지 않으면 데스크톱 · 폰 같음) |
|---|---|---|
| `/videos` 첫 화면 | 응답 · 캡처 | 200 · 이 편이 첫 편으로 열림 (편 화면과 같은 그림 · 로딩 표시 자리만 다름) |
| 재생기 | video 요소 (controls · poster · source) · 준비 상태 · 길이 · 크기 | controls · poster = 썸네일 · 준비 상태 4 · 601.8 s · 1920×1080 · 오류 없음 |
| 자막 track | track 요소 · 브라우저가 읽은 큐 · VTT 주소 | 한국어 subtitles · 기본 꺼짐 (화면에 구운 자막과 겹치지 않게) · 큐 297 (첫 0.54 s "전고체 배터리 양극은" · 끝 596.791 s "시청해 주셔서 감사합니다") · VTT 200 · text/vtt · WEBVTT · 큐 297 · 켜서 본 캡처 = 구운 자막과 같은 글 |
| 챕터 | 단추 16 의 시각 ↔ 시간표 (장면 첫 문장 − 0.7 s) · 둘을 누름 | 16/16 같음 (±0.05 s) · 6:43 누름 → 재생 위치 403.70–403.71 s (단추 403.7) · 9:29 → 569.41–569.42 s (569.4) · 누른 뒤 그 시각 그림 캡처 |
| 받기 셋 | 링크 · 실제 받기 (attachment · 크기 · sha256) | mp4 · 자막 srt · 대본 md = 200 · attachment (등록 이름) · 크기 · sha256 = 등록 값 (§4) |
| 재생 Range | Range bytes=0-1023 | 206 · bytes 0-1023/35926815 |
| 토글 일곱 | details 칸 · 다 열어 캡처 | 챕터 (기본 열림 · 16) · 대본 = 시청자 대본 · 장면 목록 16 장면 · 참고 문헌 11 · QC 요약 = "이 편에는 QC 파일이 없습니다." · 10 점 기준표 = "이 편에는 기준표 파일이 없습니다." · 파일 해시 6 = 모두 같음 |
| 배지 | 배지 · 안내 상자 | "공개판 · 공개 안전 검사 통과" 하나 · 공개 보류 배지 · 안내 0 · 내부용 배지 0 |
| 재생목록 판 | 시리즈 · 위치 · 항목 | 전고체 배터리 연구 노트 · 1 / 1 · 이 편 강조 (▶ · aria-current) · 썸네일 · 10:01 · 다른 시리즈 0 |
| 배치 | 상자 위치 · 문서 폭 | 데스크톱 = 재생목록 오른쪽 · 폰 = 재생목록이 재생기 · 토글 아래 · 가로 넘침 없음 (문서 폭 = 창 폭 · 토글 다 연 캡처도 390) · 폰의 파일 해시 표 '대조' 칸 = 표 안 가로 밀기 (화면 틀 그대로) |
| 거부 | 모르는 역할 · 모르는 편 · 경로 꼴 주소 | 404 · 404 · 404 |

- 캡처 (작업 폴더 webapp_check · PNG) — videos_index · videos_ep04 (데스크톱 · 폰) · videos_ep04 토글 다 연 판 (데스크톱 · 폰) · 챕터 누른 뒤 재생기 (자막 켬 · 데스크톱 · 폰) · 잘라 본 셋 (대본 토글 머리 · 아래 토글들 · 폰 아래) · 대조 결과 check_result.json.

## 6. 못 본 것 · 남은 것

- 소리 (귀 · 1저자 청취가 승인 ①) · 실제 휴대폰 기기 (폰 폭 = 브라우저 흉내) · 재생 단추로 이어 보기 (탐색 뒤 그림까지만) · 다른 컴퓨터 (루프백이 아닌 요청) 의 화면 · 바깥 웹 글꼴 (막음).
- 같은 시리즈의 다른 편 (ep01_mixer) 과 함께 보기 — 이 컨테이너에 ep01 꾸러미가 없어 못 봄.  웹앱 순서 = 공개판 먼저 · 시리즈 · 편 번호 · id (`webapp/video_library.py`) → 1저자 컴퓨터에서는 ep01 다음 ep04 = '2 / 2' 로 보일 것 [코드 읽음 · 확인 전].
- 1저자 컴퓨터 등록 = `/videos` 의 "꾸러미 올리기" 또는 등록 명령 (`scripts/avi_register_episode.py`) · 같은 편 (ep04_mpm) 이 이미 등록돼 있으면 거부 → `--replace` (옛 판 = 등록 폴더 안 .replaced 보관).
- 바깥 공개 (유튜브 등) = 1저자.
