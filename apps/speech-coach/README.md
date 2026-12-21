# 리허설 랩

[발표 연습 열기](https://speech-coach.bmlwork.kr) · [용순이 바이블 v0.2](docs/08_yongsuni_bible.md) · [표정](docs/06_mascot_overlay.md) · [이벤트](docs/05_event_system.md) · [Drive 저장과 복구](docs/09_drive_video.md) · [영상 분석](docs/11_local_vision.md)

## 폰에서 쓰기

- **연습**에서 첫 문장을 고르고 시작을 누르면 카메라와 마이크를 요청해요. 권한이 없어도 수동 연습은 가능해요. 발표 중 용순이는 소리 없이 듣고 끝낸 뒤 피드백을 전해요.
- **기록 → 영상 파일 분석**에서 기기의 동영상을 고르거나 연습 리포트에서 녹화를 다시 분석해요. 자세·시선·미소·손동작은 이 기기에서 계산해요.
- **설정 → 용순이 → Typecast 하은**에서 서버 연결을 확인하고 직접 들어볼 수 있어요. 소리를 켜면 이름이나 연습 수치가 포함된 코칭 대사가 Typecast로 전달돼요. 녹음·영상은 이 경로로 보내지 않아요. 서버 합성이나 재생 실패 시 선택에 따라 기기 음성이나 자막으로 이어져요.
- **설정 → Google Drive**에서 계정을 선택한 뒤 대본, 리포트, 녹음, 녹화를 파일별로 저장해요. 기본은 기기 보관이에요. 연결하지 않아도 분석·녹화·내려받기를 계속 쓸 수 있어요. 주소마다 기기 저장소가 다르니 같은 주소로 접속하세요.

## 운영 환경

[Cloudflare Pages Git 연동](https://developers.cloudflare.com/pages/get-started/git-integration/)을 사용해요. 기존 프로젝트와 DNS를 유지해요. [기본 주소](https://speech-coach-bmlwork.pages.dev)와 커스텀 주소의 빌드는 같아요.

| 입력란 | 값 |
| --- | --- |
| Project name | `speech-coach-bmlwork` |
| Production branch | `claude/friendly-meitner-lldvar` |
| Framework preset | None |
| Root directory (advanced) | `apps/speech-coach` |
| Build command | `npm run build:pages` |
| Build output directory | `dist` |
| Build system / 환경 변수 | v3 · 아래 설정은 Production에만 추가 |

### 운영자가 한 번 설정할 항목

1. [Cloudflare 대시보드](https://dash.cloudflare.com)에서 **Workers & Pages → speech-coach-bmlwork → Settings → Variables and Secrets → Production**으로 가요. 프로젝트에 대한 Pages 편집 권한이 필요해요.
2. **Add → Secret**에 `TYPECAST_API_KEY`를 등록해요. 기존 키를 관리하는 담당자가 직접 등록하고 저장해요. 클라이언트 환경변수나 저장소에 복사하지 마세요. 서버는 [Typecast API](https://typecast.ai/docs/llms.txt)의 음성 목록에서 한국어 이름이 정확히 하은인 목소리만 사용해요. 동명이인이 있으면 [API 음성 라이브러리](https://studio.typecast.ai/developers/api/voices)에서 하은의 API용 음성 ID를 확인해 `TYPECAST_VOICE_ID`에 고정해요. 스튜디오 배우 코드는 사용할 수 없어요.
3. [Google Cloud](https://console.cloud.google.com/)에서 대상 프로젝트의 **API 및 서비스 → 라이브러리 → Google Drive API → 사용**을 선택해요. **Google 인증 플랫폼**에서 브랜딩과 대상(Audience)을 설정해요. 외부 테스트 모드라면 **대상 → 테스트 사용자**에 사용할 계정을 추가해요. **데이터 액세스**에서 `https://www.googleapis.com/auth/drive.file`만 요청해요.
4. **클라이언트 → 클라이언트 만들기 → 웹 애플리케이션**에서 승인된 JavaScript 원본에 `https://speech-coach.bmlwork.kr`, `https://speech-coach-bmlwork.pages.dev`를 각각 추가해요. 이 브라우저 팝업 방식은 리디렉션 URI나 클라이언트 보안 비밀을 사용하지 않아요. 공개용 웹 클라이언트 ID만 1번 화면의 **Text** 변수 `GOOGLE_DRIVE_CLIENT_ID`로 저장해요.
5. [변수 적용](https://developers.cloudflare.com/pages/functions/bindings/#environment-variables) 후 **Deployments → 최신 프로덕션 배포 → ⋯ → Retry deployment**를 실행해요. 같은 브랜치의 원하는 커밋이 Success가 됐는지 확인해요. 대시보드에서 키 값을 복사해 로그나 채팅에 공유할 필요가 없어요.

### 동작 확인

- `GET /api/tts`는 과금 합성 없이 인증과 하은 모델 지원을 확인해요. 키가 없으면 503, 동명이인이나 모델 오류도 해당 사유를 표시해요. 설정의 **하은 목소리 듣기**는 합성 사용량이 드는 실제 재생이에요. 이때 같은 출처의 `POST /api/tts` 응답이 오디오인지 확인해요. 기기 음성 재생은 서버 합성 성공으로 세지 않아요.
- [서버](server/tts.mjs)는 JSON의 `text`, `emotion`, `stage`만 받고 원문은 표기 포함 640자, 본문은 8192바이트로 제한해요. 목소리·속도는 서버가 선택해요. 클라이언트가 붙이는 쉼·톤 표기를 [공식 합성 요청](server/speech.mjs)으로 변환해요. 응답은 공유 캐시에서 제외하고, 현재 탭에서만 최대 12개·6MiB까지 재사용해요. 공개 서비스에서는 출처 확인과 인스턴스 단위 연타 제한만으로 전체 사용료 상한이 보장되지 않으니 공급자 사용량도 확인하세요.
- `GET /api/config`에서는 웹 클라이언트 ID만 공개해요. Drive 연결 후 짧은 대본을 저장하고 목록에서 불러온 뒤 Drive 휴지통으로 옮겨 보세요. 기기 대본은 유지돼요. 실제 Google 팝업·권한 거부·재연결·분할 전송은 대상 계정으로 확인해야 해요.
- PC용 Codex·Claude 심층 리뷰는 **설정 → 고급 · PC 심층 리뷰 연결**에서 따로 켜요. 음성·드라이브·기기 분석을 위해 PC 서버를 켤 필요는 없어요.

## 로컬 개발과 검사

```sh
npm ci
npm test
npm run check:mascot
npm run build
node tests/app.browser.cjs
node tests/mobile.browser.cjs
npm run build:pages
node tests/practice.browser.cjs
npx wrangler pages dev dist --ip 127.0.0.1 --port 8797 --local-protocol https
```

`npm run build:pages`는 공개용 빌드예요. 내 연구·모임 이야기가 든 대사(`src/data/personal.ts`)는 개인 판에만 들어가고, 공개 묶음에 개인 이야기나 내부 문서 이름이 섞이면 `tools/check_pages.mjs`가 빌드를 실패시켜요. 막을 말의 목록도 그 파일에 있어요.

Node 22 이상과 개발용 Playwright의 Chromium·WebKit을 사용해요. 브라우저 테스트에서 시스템 Chromium은 `TEST_CHROMIUM`으로 지정할 수 있어요. `tests/practice.browser.cjs`는 공개용 빌드로 첫 연습, 2분 기준, 연습 중 한 줄 안내, 질문 읽기, 기록 지키기, iPhone 받아쓰기를 닫은 화면을 확인해요. 마이크 소리와 받아쓰기는 모의라 실제 기기 시험을 대신하지 못해요. Wrangler 실행 중 다른 터미널에서 `node tests/cloud.browser.cjs`를 실행하면 실제 결제·계정 연결 없이 서버 음성 재생과 Google 응답을 모사해요. 같은 상태에서 `node tests/voiceFlow.browser.cjs`를 실행하면 합성 대신 앞뒤 무음이 있는 테스트 오디오로 줄 사이 간격, 자막과 표정 전환, 예약 취소와 재시도를 확인해요. 이 검사는 공급자의 실계정 동작을 보장하지 않아요. 일반 개발은 `npm run dev:https`, 선택 사항인 PC 심층 리뷰는 `npm run bridge`를 사용해요.

폰에서는 HTTPS로 열고 시작을 누른다. 카메라와 마이크는 탭할 때만 요청한다. 다른 앱으로 이동하거나 장치가 끊어지면 멈추며 ‘이어서 하기’로 다시 연다. 브라우저가 탭을 종료하기 전에 ‘끝내기’를 눌러야 이 기기에 기록을 남길 수 있다. 기기 없이 연습하면 시간·질문만 사용하고 측정 기록을 저장하지 않는다. 실기기에서는 iOS Safari·Android Chrome·삼성 인터넷의 권한 대화창, 기기별 MP4/WebM 지원, 회전·잠금·통화 중단 후 재개를 확인한다.

## ZIP 인수인계 규칙

- 받을 때는 별도 작업 폴더에 안전하게 압축을 풀고, 작업 전에 모든 파일의 상대 경로와 실제 크기(바이트)를 확인해요. 목록에 없는 파일은 포함됐다고 가정하지 않아요.
- 보낼 때는 ZIP 옆에 `manifest.csv` 또는 `manifest.json`을 함께 제공해요. 각 파일의 상대 경로, 용도, 압축 전 크기(바이트), 가능하면 SHA-256 체크섬을 기록해요. 전달 직전에 최종 ZIP의 내용과 목록을 대조해요.
