# 리허설 랩 (발표 교정 앱 프로토타입)

개인용 PWA. [용순이 바이블 v0.2](docs/08_yongsuni_bible.md) · [표정과 오버레이](docs/06_mascot_overlay.md) · [이벤트](docs/05_event_system.md) · [Drive 영상 저장 설계](docs/09_drive_video.md)

```
npm install                 # MediaPipe wasm·모델을 public/ 에 받는다
npm run dev:https           # 폰에서 https://<PC IP>:5173 (자체 서명 인증서 허용)
npm run bridge              # 선택: 심층 리뷰(Codex CLI · Claude API) + 용순이 목소리(Typecast)
npm test                    # 호감도 · 점수 · 대사 가드레일 · 이벤트 형식 · 음성 표기
npm run check:mascot        # V4 파츠, 정적 컷, 이벤트 그림 경로
npm run build               # 타입 검사와 배포본 빌드
npm run voice:prebuild      # 고정 대사 음성 목록 (실제 생성은 -- --go --limit 2)
```

다리 서버 설정은 `bridge/.env.local.example` 을 `bridge/.env.local` 로 복사해 채운다. Claude 는 `ant auth login` (또는 ANTHROPIC_API_KEY).
다리 서버가 꺼져 있어도 앱은 돈다: 리뷰는 규칙 기반만, 목소리는 기기 기본 음성 또는 글만.

설정의 **표정 미리보기**에서 옷과 표정을 바꿀 수 있다. 움직임 줄이기를 켜면 같은 포즈의 정적 컷으로 전환한다. 영상은 계속 기기에만 저장된다. Drive 모듈은 인터페이스와 순수 함수만 제공한다.

## Cloudflare Pages 연결

[니혼치즈의 운영 설정](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/aa7e775f2c82ec64d26cb3c6f19b10517a91becf/README.md)과 같은 [Git 연동 Pages](https://developers.cloudflare.com/pages/get-started/git-integration/)를 사용한다. 저장소 한 개에 별도 프로젝트를 만들고 각 프로젝트의 운영 브랜치를 분리한다. Wrangler 설정이나 터널, 배포 키는 필요 없다.

1. 기존 `bmlwork.kr` 계정의 **DNS → Records**에서 `speech-coach`를 검색한다. **Workers & Pages**에서도 같은 도메인이나 프로젝트가 이미 쓰이고 있으면 중단한다. 기존 레코드 교체에 동의하지 않는다.
2. **Workers & Pages → Create application → Continue to Pages** (또는 **Get started**) **→ Import an existing Git repository**에서 `yonghoon7153-source/Yonghoon-DEM-DFT`를 고른다. 기존 GitHub 연결을 사용한다.

| 입력란 | 값 |
| --- | --- |
| Project name | `speech-coach-bmlwork` |
| Production branch | `claude/friendly-meitner-lldvar` |
| Framework preset | None |
| Root directory (advanced) | `apps/speech-coach` |
| Build command | `npm run build:pages` |
| Build output directory | `dist` |
| Build system / 환경 변수 | v3 기본값 / 추가 없음 |

3. **Save and Deploy** 후 **Settings → Build → Branch control → Preview branch**를 **None**으로 저장한다. Deployments에서 브랜치와 커밋을 확인하고 발급된 `*.pages.dev` 주소로 앱을 연다. 다른 앱이 사용하는 `speech-coach.pages.dev`를 연결하지 않는다.
4. [Custom domains → Set up a custom domain](https://developers.cloudflare.com/pages/configuration/custom-domains/)에 `speech-coach.bmlwork.kr`을 입력한다. 기존 DNS가 비어 있고 새 CNAME이 방금 발급된 주소를 가리키는지 확인한다. **Activate domain**을 누르면 같은 계정에서 DNS를 자동 생성한다. Pages 편집과 해당 영역의 DNS 편집 권한이 필요하다.
5. **Active** 후 두 HTTPS 주소의 `/`와 `/practice/rehearsal/`을 열고 새로고침한다. 제목은 **리허설 랩**이다. [Pages의 기본 SPA 처리](https://developers.cloudflare.com/pages/configuration/serving-pages/)로 앱이 열리며 화면 이동은 앱 내부 상태로 관리한다. 폰에서 **연습**을 열고 권한을 허용한 뒤 짧게 녹화해 **기록**에서 재생한다. 기록은 접속 주소별로 따로 저장된다.

배포 빌드는 모델과 WASM을 확인하고 자산 경로를 사이트 루트에 맞춘다. `dist`만 공개한다. 개인용 이름·주제·발표일 기본값은 제외한다. 다리 서버를 설정하지 않으면 기기 분석과 브라우저 음성 또는 자막을 사용하고 `/api` 요청을 보내지 않는다. PC용 서버와 비밀값은 Pages에 올리지 않는다.

## 로컬 회귀 검사

Node 24에서 확인했다. 설치 후 `npm test`, `npm run check:mascot`, `npm run build`를 차례로 실행한다. 브라우저 검사는 Playwright와 Chromium이 있는 환경에서 `node tests/app.browser.cjs`로 실행한다. 시스템 Chromium을 쓸 때는 `TEST_CHROMIUM`에 실행 파일 경로를 지정한다. 테스트는 하위 경로에 있는 빌드 결과와 합성 입력을 사용하며 외부 요청을 차단한다.

모바일 검사는 같은 빌드에서 Playwright의 Chromium과 WebKit을 준비한 뒤 `node tests/mobile.browser.cjs`를 실행한다. 폭 320~1024px, 글자 100%·200%, 노치 여백, 탭 크기, 권한 조합, 화면 전환과 재연결을 검사한다. Chromium에서는 가상 장치와 실제 녹화기로 구간별 저장·재생까지 확인한다. `TEST_SHOTS`가 있으면 해당 폴더에 검사 화면을 저장한다.

폰에서는 HTTPS로 열고 시작을 누른다. 카메라와 마이크는 탭할 때만 요청한다. 다른 앱으로 이동하거나 장치가 끊어지면 멈추며 ‘이어서 하기’로 다시 연다. 브라우저가 탭을 종료하기 전에 ‘끝내기’를 눌러야 이 기기에 기록을 남길 수 있다. 기기 없이 연습하면 시간·질문만 사용하고 측정 기록을 저장하지 않는다. 실기기에서는 iOS Safari·Android Chrome·삼성 인터넷의 권한 대화창, 기기별 MP4/WebM 지원, 회전·잠금·통화 중단 후 재개를 확인한다.
