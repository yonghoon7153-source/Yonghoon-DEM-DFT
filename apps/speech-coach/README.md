# 리허설 랩 (발표 교정 앱 프로토타입)

개인용 PWA. 설계 문서는 `docs/` (01 사업계획서 · 02 PRD · 04 관계 · 05 이벤트 · 06 마스코트 · 뮤즈 요청서).

```
npm install                 # MediaPipe wasm·모델을 public/ 에 받는다
npm run dev:https           # 폰에서 https://<PC IP>:5173 (자체 서명 인증서 허용)
npm run bridge              # 선택: 심층 리뷰(Codex CLI · Claude API) + 용순이 목소리(Typecast)
npm test                    # 호감도 · 점수 · 대사 가드레일 · 이벤트 형식 · 음성 표기
npm run voice:prebuild      # 고정 대사 음성 목록 (실제 생성은 -- --go --limit 2)
```

다리 서버 설정은 `bridge/.env.local.example` 을 `bridge/.env.local` 로 복사해 채운다. Claude 는 `ant auth login` (또는 ANTHROPIC_API_KEY).
다리 서버가 꺼져 있어도 앱은 돈다: 리뷰는 규칙 기반만, 목소리는 기기 기본 음성 또는 글만.
