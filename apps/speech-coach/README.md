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

## 로컬 회귀 검사

Node 24에서 확인했다. 설치 후 `npm test`, `npm run check:mascot`, `npm run build`를 차례로 실행한다. 브라우저 검사는 Playwright와 Chromium이 있는 환경에서 `node tests/app.browser.cjs`로 실행한다. 시스템 Chromium을 쓸 때는 `TEST_CHROMIUM`에 실행 파일 경로를 지정한다. 테스트는 하위 경로에 있는 빌드 결과와 합성 입력을 사용하며 외부 요청을 차단한다.
