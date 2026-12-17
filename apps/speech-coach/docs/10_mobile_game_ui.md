# 리허설 랩 · 민트 소다 연구실

연습 전에는 용순이와 이야기하는 작은 연구실, 연습 중에는 내 얼굴과 녹화 여부가 먼저 보이는 화면으로 구성했다. 주조색은 민트, 가장 먼저 누를 동작은 버터 옐로다. **포켓 캠프의 편안한 공간감**을 중심에 두고 듀오링고처럼 시작 동작을 한눈에 찾게 했다. 발표 전에 긴장을 낮추면서도 시간과 점수는 정확히 읽어야 하기 때문이다.

## 공개 플레이 화면 비교

아래 링크는 각 배급사의 Google Play 한국어 스토어다. 스크린샷의 화면 구성과 서체 인상을 비교했다. 로고·캐릭터·화면 파일·전용 서체는 가져오지 않았다.

| 사례 | 색과 글자 | 버튼·카드·배지와 그림자 | 캐릭터·아이콘과 적용점 |
| --- | --- | --- | --- |
| [동물의 숲 포켓 캠프 컴플리트](https://play.google.com/store/apps/details?id=com.nintendo.zasa&hl=ko) | 민트·크림·살구, 둥글고 부드러운 고딕 | 짙은 청록 알약 버튼과 짧은 밑그림자, 둥근 대화창과 이름표 | 장면 속 캐릭터와 작은 사물 아이콘. 홈에서만 창가 풍경과 말풍선을 함께 사용 |
| [듀오링고](https://play.google.com/store/apps/details?id=com.duolingo&hl=ko) | 밝은 바탕과 하늘색·라임, 굵고 짧은 제목 | 둥근 선택 타일, 두꺼운 밑면이 눌리는 버튼, 가로 진행 막대와 성취 배지 | 단순한 도형의 안내 캐릭터. 미션과 보조 동작에 서로 다른 색과 크기를 배정 |
| [Finch](https://play.google.com/store/apps/details?id=com.finch.finch&hl=ko) | 하늘색·흰색·보라 포인트, 진한 제목과 단정한 본문 | 모서리가 큰 흰 카드와 약한 그림자, 원형 배지, 짧은 상태 막대 | 동반자와 읽을 정보를 분리. 발표 중 카메라 영상 위에 표정·지표를 겹치지 않게 배치 |
| [고양이와 스프](https://play.google.com/store/apps/details?id=com.hidea.cat&hl=ko) | 크림·분홍·세이지, 손글씨 느낌의 제목과 작은 본문 | 종이 같은 둥근 탭, 가는 갈색 선, 원형 소품 버튼과 작은 그림자 | 손그림 소품의 온기만 참고. 플라스크와 실험실 창문을 직접 그리고 터치 영역은 44px 이상 확보 |

## 적용 기준

- `src/styles.css`의 배경 `#DCF7EF`, 카드 `#FFFDF5`, 선택 `#85E2C9`, 주요 동작 `#FFDA68`, 강조 `#D43E62`, 글자 `#203D51`. 배지와 지표는 성공 `#076342`, 주의 `#824510`, 오류 `#A82748`을 쓴다.
- 미리보기는 `#142C3A` 프레임에 비율을 보존한다. 녹화 때는 베리색 타이머에 흰 점·시간과 녹화 상태 문구를 함께 보여준다. 버튼은 짧은 눌림과 밑면 변화로 반응한다. 동작 줄이기에서는 위치가 변하지 않는다.
- [WCAG 2.2 명암비](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)로 카드 본문 11.16∶1, 주요 버튼 8.38∶1, 녹화 시간 6.89∶1이다. 일반 글자는 4.5∶1, 주요 컨트롤 경계와 진행 표시는 3∶1 이상으로 검사한다.
- 제목과 주요 동작은 [주아](https://github.com/google/fonts/blob/main/ofl/jua/OFL.txt) 400, 본문과 숫자는 [SUIT Variable](https://github.com/sun-typeface/SUIT/blob/v2.0.5/LICENSE)이다. 두 서체 모두 SIL Open Font License 1.1이며 웹 임베딩과 앱 동봉을 허용한다. 저작권·라이선스 전문은 `public/fonts/`에 각각 포함했다.
- [@fontsource/jua 5.3.1](https://www.npmjs.com/package/@fontsource/jua/v/5.3.1)의 한국어 WOFF2와 [SUIT v2.0.5](https://github.com/sun-typeface/SUIT/tree/v2.0.5)의 가변 WOFF2를 수정 없이 자체 호스팅한다. 합계 약 970 KiB, 첫 요청은 preload, 재방문은 파일명 해시 기반 캐시를 쓴다. 외부 폰트 서버 연결 없이 swap으로 먼저 표시한다. 실패하면 Apple SD Gothic Neo, Noto Sans KR, 맑은 고딕, 시스템 글꼴 순으로 대체한다.

## 회귀 확인

`npm test`로 색상 조합을 검사한다. `npm run build:pages` 후 Playwright와 Chromium·WebKit이 준비된 환경에서 `node tests/mobile.browser.cjs`로 너비 320~1024px, 가로 회전, 글자 100·200%, 노치 여백, 폰트 차단, 동작 줄이기, 권한·녹화 흐름을 확인한다. `TEST_SHOTS`에 폴더를 지정하면 비교용 화면을 저장한다. 권한은 모의 응답, 녹화는 Chromium 가상 장치를 쓴다. 실제 iOS·Android의 권한 창, 기기별 인코더, 통화·화면 잠금 복귀는 별도 확인 대상이다.
