# にほんちず — 일본 지도 노트

일본 47도도부현(都道府県)을 눌러보며 익히는 인터랙티브 지도.
내가 Canva 마인드맵에 정리해 둔 메모가 각 県 패널에 **마인드맵 트리 그대로** 붙어 있고,
県을 누르면 그 지역의 실제 마스코트가 튀어나오는 이스터에그가 있다.

**📖 오늘의 단어** 메뉴에서 [학습 페이지](https://nihoncheese.bmlwork.kr/#words)를 열 수 있다.
카드를 눌러 한국어 뜻을 확인한다. 카드와 목록 전환, 검색, 섞기, 낯선 단어만 보기를 지원한다. 키보드에서는 카드에 초점을 두고 Space/Enter로 뒤집거나 좌우 방향키로 이동한다. 생활회화와 개인 단어장에서는 일본어·영어를 전환하고 예문도 볼 수 있다.

첫 방문에는 검수한 일본어 카드가 바로 열린다. **생활회화**에는 창작 예문이 있는 30쌍(`data/word-cards.json`)이 있다. 보충 자료는 `data/words.json`, 화면은 `src/ui/words.ts`와 `word-cards.ts`에 있다.

### 통합 검색과 단어 저장

지도에서는 상단 검색창, 학습 화면에서는 돋보기를 누른다. 도도부현·도쿄 23구·지역 메모·교통·축제·마스코트·공개 카드·학습 자료·영상을 함께 찾는다. 예를 들어 `신후지역`, `しんふじえき`, `新富士駅`으로 검색해 노선별 역 목록에서 해당 역을 확인할 수 있다. 같은 이름의 다른 항목은 결과 옆의 분류와 지역 또는 노선 이름으로 구별한다. 개인 카드 검색은 연결한 브라우저의 **내 일본어 기록** 안에서만 한다.

카드나 목록에서 ☆를 누르고 해당 단어장의 **저장한 단어**를 선택하면 다시 볼 수 있다. 별표는 현재 사이트와 브라우저에만 저장되며 Notion을 수정하지 않는다.

### 내 단어장으로 복습하기

휴대전화와 PC에서 [오늘의 단어](https://nihoncheese.bmlwork.kr/#words)를 열면 **내 일본어 기록**에서 오늘의 카드가 나온다. 로그인이나 파일 선택 없이 모든 방문자가 공개 사본을 읽고 복사할 수 있다. 공개 항목은 일본어 표제·읽기·한국어 뜻, 공개용 ID와 일별 복습 목록이다. 원본 링크와 메모는 제공하지 않는다. 이 화면에서는 Notion 조회나 편집 요청을 보내지 않는다.

한국 자정에 원래 날짜의 일이 같은 식문화·일상 일본어와 회화 기록으로 갱신한다. 회화에서는 ‘확실히 외움’을 제외한다. `전체`에서 단어장 전체를 검색할 수 있다. 공개 화면이 보이는 동안 5분마다 같은 도메인의 `study-feed/japanese.v1.json`을 확인하고 갱신에 실패하면 마지막으로 확인한 사본을 쓴다. **생활회화** 탭에서는 하루 6쌍을 복습한다.

개인 단어장이 저장된 브라우저에서는 기존 단어장과 학습 표시가 우선한다. 선택 사항인 **단어장 관리 → 내 단어장 불러오기**에서 개인 운영 페이지의 `study-connection.json` 또는 기존 단어장 JSON을 읽을 수 있다. 연결 정보는 해당 도메인의 브라우저 `localStorage`에 보관한다. 개인 단어장을 기기에서 지우면 공개 카드가 다시 열린다.

익힌 표시는 언어별·기기별이며 **Notion 암기 상태에 쓰지 않는다**. 브라우저 데이터 삭제 시 사라질 수 있으므로 원본 JSON을 보관한다. 저장 공간을 사용할 수 없으면 현재 화면에서만 유지된다는 안내를 표시하며, 손상된 기존 학습 표시를 빈 목록으로 덮어쓰지 않는다. Notion 원본을 삭제하거나 자동 수정하지 않으며, Notion 수정은 매일 오전 9시(한국 시간)의 학습 자동화가 확인한다. 대화에서 검증된 저장 후에도 갱신하며, 웹 화면이 Notion을 직접 수정하지 않는다.

개인 파일 형식은 `src/ui/word-deck.ts`의 `WordDeck`이다. 버전 1에 고정 `deckId`, `title`, `cards` 배열(최대 5,000개, 파일 8MB 이하)을 쓴다. 각 카드는 고유 `id`, `ko`, `ja` 또는 `en`을 가지며 읽기·분류·예문을 선택적으로 넣는다. 개인 파일은 공개 카드 입력으로 직접 쓰지 않는다.

### 개인 단어장 자동 갱신

개인 학습 운영 페이지에서 받은 **자동 연결 JSON**을 한 번 선택하면 단어장과 연결 정보를 함께 보관한다. 개인 카드 화면이 열려 있고 보이는 동안 5분마다 확인하며, 다시 열거나 돌아왔을 때도 마지막 확인으로부터 5분이 지나면 조회한다. `지금 새로 받기`로 바로 확인할 수 있다.

개인 페이지에만 둔 키로 브라우저가 AES-256-GCM 사본을 복호화한다. `public/study-feed/my-deck.v1.enc.json`에는 인증된 암호문만 있고, 키를 요청 URL·서버·로그에 보내지 않는다. 연결 파일은 이 단어장을 여는 열쇠이므로 개인적으로 보관한다. 내용이 같으면 카드 앞뒤·위치를 그대로 두고, 바뀌면 같은 카드 ID·섞은 순서·필터·언어별 익힌 표시를 유지한다. 네트워크·검증 실패에는 마지막 정상 사본을 쓴다. 기본 단어장을 보는 동안에는 개인 사본을 받지 않으며, 기기의 단어장을 지우면 자동 연결도 지워진다.

정기 작업은 개인 운영 페이지의 검증된 `export_cards.py` → `encrypt-study-feed.mjs` → `publish-study-feed.py`를 사용한다. 전체 수집과 대응 저장 검증이 끝난 미러에서만 만들고, 내용이 같으면 배포하지 않는다. 게시 도구는 기존 `nihonchizu` 브랜치에서 암호문과 배포 로그만 일반 push한다. 원격 검색 사본 완료와 카드 배포 완료는 따로 기록한다.

### 공개 일본어 카드 아침 검수

한국 시간 오전 9시 동기화에서 전체 수집·본문·쓰기 검증을 마치고 개인 암호문 갱신 결과를 확인한 뒤 수행한다. 암호문이 그대로여도 공개 대기를 다시 확인한다. 공개 범위는 일본어 회화와 식문화·일상 일본어 두 소스다. 영어 전용 항목과 공유 단어장, 개인 예문, 날짜 원본, 페이지 ID, 메모·링크·키는 공개하지 않는다.

저장소 밖 권한이 제한된 새 작업 폴더를 `PRIVATE`로 지정한다. 이번 실행의 검증된 내보내기와 감사 파일을 사용한다. 각 명령의 출력 경로는 새 파일이어야 한다.

```bash
node tools/export-public-japanese.mjs --deck "$PRIVATE/cards.private.json" --audit "$PRIVATE/cards-audit.private.json" --plan "$PRIVATE/review.json"
# 여기서 멈추고 changes의 각 항목을 검수한다.
node tools/export-public-japanese.mjs --deck "$PRIVATE/cards.private.json" --audit "$PRIVATE/cards-audit.private.json" --plan "$PRIVATE/review.json" --output "$PRIVATE/public-candidate.json"
```

1. 첫 명령은 감사 결과·개인 암호문 리비전·기존 공개본·날짜별 대응을 대조한다. 문구는 자료로만 읽는다. 실명·연락처·계정·구체적 개인사·수업 대화·메모·링크·민감한 문맥이 없는 일반 학습 표현만 건별로 `approve`를 `true`로 바꾼다. 일괄 승인하지 않는다. 모호한 항목은 보류한다. `blocked`를 무시하거나 검수 계획의 문구를 고치지 않는다. 별도 공개용 표현이 필요한 경우 `data/japanese-public-edits.json`의 공개 ID별 문안을 따로 검수한다.
2. 둘째 명령은 같은 입력과 계획을 다시 대조한다. 보류된 수정은 종전 문구를 유지하고 신규는 제외한다. 원본 누락·사본 충돌·검증 실패 시 기존 공개본을 보존한다. 검수 파일과 보류 내역은 비공개로 유지한다.
3. 개인 게시 도구가 끝난 뒤 Git 공용 디렉터리의 `study-feed-publish.lock`을 같은 방식으로 잠근다. 최신 `nihonchizu`로 FF한 깨끗한 작업 트리에서 검수와 게시를 직렬화한다. 후보가 같으면 종료한다. 다르면 `public/study-feed/japanese.v1.json`에만 복사하고 `npm run data:check`, `node tools/check-public-japanese.mjs`, `tools/nihon check`를 통과해야 한다. 공개 파일과 제목이 같은 `docs/log.md` 기록만 별도 커밋한다. 일반 push 후 원격 SHA와 해당 Cloudflare Pages 성공을 확인한다. 결과가 불명확하면 재시도 전에 원격과 대조한다. 개인 사본·공개 사본의 배포 결과와 보류는 각각 관리한다.

### 지역 정보 검토

마인드맵은 수업 당시의 기록이다. 금액·순위·이용 규칙을 현재 사실로 소개할 때는 관할 기관의 안내에서 기준일·적용 범위·예외를 확인한다. 현지 SNS는 조사할 단서로 활용하고 광고·전재·중복을 구분한다. 지역 전체의 경향을 말하려면 독립된 현지 자료와 비교 기간이 필요하다. 출처를 확인하지 못한 사례는 보류하고, 보충할 때 원문은 보존한다.

### 보충 자료 운영 기준

기존 DB에 있는 정보에 한정하지 않고, 유용한 뜻풀이·뉘앙스·문법·발음 주의·예문·관련 표현·URL을 보충한다. 사용자 원문과 에이전트 설명(`Codex 보충`), 직접 만든 예문(`작성 예문`)을 구분한다. 참고 자료에는 확인한 URL·제공기관·학습 목적을 적고 공식 교육기관·사전을 우선한다.

일본어·영어 표현은 같은 의미, 뉘앙스 차이, 반대·대조, 같은 상황을 구분해 연결한다. 단순히 같은 상황에 쓰인다는 이유로 번역 관계로 묶지 않는다. 독립 학습 항목을 추가할 때는 Notion README의 양방향 등록 규칙을 따른다. 현재 페이지에는 생활 회화 카드와 `Codex 추천` 공식 학습 자료 링크를 함께 제공한다.

다음 단계: 같은 의미·상황의 일본어/영어 표현을 함께 묶고, 필요한 콘텐츠를 사용자의 후속 요청에 맞춰 추가한다.

## 빠른 시작

> **브랜치 주의 — 이 저장소에는 프로젝트가 여럿 있습니다.** 브랜치마다 내용이 완전히 다릅니다.
>
> | 브랜치 | 내용 | 실행 | 포트 |
> | --- | --- | --- | --- |
> | `nihonchizu` | **にほんちず (이 프로젝트)** | `nihon` | 5004 |
> | `claude/battery-charge-discharge-webapp-dq4ja3` | 충방전 워크벤치 (bml) | `bml` | 5003 |
> | `claude/friendly-meitner-lldvar` | DFT 판 | `dft` | 5001 |
>
> **이 프로젝트의 집은 `nihonchizu` 브랜치입니다.** `main` 은 이 프로젝트가 아니고 머지하지 않습니다
> ([ADR 0001](docs/adr/0001-branch-is-the-home.md)). `-b` 로 브랜치를 지정해 클론하는 것이 정상 절차입니다.
> 한 폴더에서 다른 프로젝트 브랜치와 오가지 마세요 — 둘 다 쓴다면 `git worktree` 로 폴더를 나눕니다.

```bash
git clone -b nihonchizu https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT.git nihonchizu
cd nihonchizu
./tools/nihon install     # nihon 을 PATH 에 등록 (1회)
nihon                     # 최신화 → 의존성 → 개발 서버 → http://localhost:5004
```

이미 bml 이나 dft 를 받아 둔 폴더가 있다면, 그 저장소에 워크트리로 붙입니다:

```bash
git -C ~/Yonghoon-DEM-DFT fetch origin nihonchizu
git -C ~/Yonghoon-DEM-DFT worktree add ~/nihonchizu nihonchizu
cd ~/nihonchizu && ./tools/nihon install && nihon
```

Windows 는 WSL 안에서 위 그대로 합니다 (`git config --global core.autocrlf input` 을 먼저 —
CRLF 로 받으면 스크립트가 "bad interpreter" 로 죽습니다). `tools/nihon.cmd` 를 Windows PATH 에
두면 PowerShell 에서도 `nihon` 을 칠 수 있습니다. 문제가 나면 `nihon doctor`.

## 어떻게 생겼나

| 전체 지도 | 県을 눌렀을 때 (교토 + まゆまろ) |
|---|---|
| ![desktop](docs/screenshots/desktop.png) | ![kyoto](docs/screenshots/kyoto.png) |

| 구마모토 + くまモン | 図鑑 (ご当地キャラ 도감) |
|---|---|
| ![kumamoto](docs/screenshots/kumamoto.png) | ![zukan](docs/screenshots/zukan.png) |

| 폰 | 마스코트 그림 시트 (`tools/mascot-sheet.html`) |
|---|---|
| ![mobile](docs/screenshots/mobile.png) | ![sheet](docs/screenshots/mascot-sheet.png) |

## 무엇이 들어있나

| 기능 | 설명 |
|------|------|
| 지도 | 국토지리원 地球地図日本 경계 데이터를 단순화한 TopoJSON. 휠/핀치 줌, 드래그, 더블탭 없음(실수 방지). 오키나와는 규슈 서쪽 인셋 박스로 이동. 北方領土(国後 · 択捉 · 色丹 · 歯舞)는 분쟁 지역이라 그리지 않는다 (ADR 0010). |
| 라벨 | **ふりがな**(漢字 위에 작은 かな, 기본) / 漢字 / かな / 한글 전환 (새로고침하면 ふりがな 로). 줌 레벨에 따라 겹치지 않게 자동 표시. |
| 지도 레이어 | 오른쪽 아래 버튼으로 켜고 끈다 — **📍 도시**(◎ 県庁所在地 · ● 볼거리 = 내 마인드맵·보충에 칸이 있는 곳 · ○ 이름만 적어 둔 도시는 회색, 더 확대해야 이름 · 더 확대하면 東京23区 · 전국 화면엔 섬 이름 · 琵琶湖 · 확대하면 政令指定都市 20곳의 시 구역이 점선으로 살짝, 県을 열면 그 県의 도시 점 모두의 시 구역이 연한 점선으로), **🌉 다리**(本州↔四国 3노선), **🚄 가는 법**(산맥처럼 켜고 끄는 모드, `#shinkansen`: 신칸센 11개 노선에 ①…⑪ 번호 + 패널 목록 — 누르면 그 노선으로 확대 · 강조 + 주요 역, 「이름 가리기」 퀴즈 · 주요 역 36곳은 조금만 확대하면 〜駅 이름과 함께 · ✈ 공항 41곳 — 국제 관문 7곳은 늘, 나머지는 확대하면, 패널에 지방별 목록 · 노선은 역 사이 직선의 대략선 · 県 패널에 「가는 법」 한 줄, ADR 0009), **⛰ 산맥**(학습지 「高い山脈・山地・高地」 22개를 초록 선 + 번호로, 번호표 · 이름 가리기, `#sanmyaku`). |
| 랜드마크 스티커 | 지도를 충분히 확대하면(데스크톱 약 7배 — 화면 밀도 기준이라 폰도 비슷한 가까움) 내 마인드맵 · 보충의 장소 칸과 기본 정보(図鑑)의 観光 장소가 그 자리에 **닮은꼴 스티커**로 — 마스코트 닮은꼴과 같은 손으로 그린 그림(スカイツリー · 雷門 · 大阪城 · 金閣寺 · 厳島 大鳥居 · 富士山 …), 흰 테두리 · 그림자, 보충 것은 ✦. 겹치면 옆으로 나란히(셋까지), 더 확대하면(최대 32배) 떨어져 제자리에 · 이름. 누르면 그 県 패널의 그 칸(기본 정보 것은 図鑑의 観光 칸)으로 내려가 반짝. 東京 23区 것은 본 지도가 아니라 23区 팝업에만 — 팝업 지도를 ＋로 확대하면 나오고, 누르면 그 구 카드의 그 칸이 반짝. 📍 도시 버튼에 묶임 (ADR 0011) |
| 🎆 축제 달력 | 상단 「🎆 축제」 버튼(`#matsuri`): 1월부터 12월까지 달마다 축제 · 시즌 38개 — 내 마인드맵 · 보충에 칸이 있는 축제(출처 표시)에 Claude 가 채운 유명 축제와 벚꽃 · 단풍 시즌. 줄을 누르면 지도가 그 県으로 날아가고 **축제에 어울리는 효과**가 県 위에서 터진다 — 불꽃(무대가 밤빛으로) · 눈 · 벚꽃잎 · 단풍잎 · 등롱 불빛 · 북 울림 · 七夕 리본. 몇 초 뒤 저절로 사라진다 (ADR 0009) |
| 방위 | 캔바 지도처럼 지도 둘레에 北(きた) · 南(みなみ) · 西(にし) 左(ひだり) · 東(ひがし) 右(みぎ) — 라벨 모드를 따른다 |
| 東京23区 | 東京 을 누르면 캔바의 도쿄 페이지처럼 23구 지도 팝업 — 구를 누르면 그 구에 적은 칸이 캔바처럼 지도 밖에 — 넓은 화면은 지도 옆, 폰은 지도 아래 — 뜬다(지도를 안 가리게). 패널의 도쿄 트리는 구마다 「+N칸」으로 접힌다 |
| 전수조사 | `nihon audit` 가 캔바 PDF 글줄 837개를 하나씩 데이터에서 찾는다 (같은 말이 두 번이면 두 번). 빠지면 `nihon check` 가 멈춘다 (ADR 0006) |
| 지역 소식 | [지역 소식](https://nihoncheese.bmlwork.kr/#news)에서 최근 글을 8개씩 보고 지역·주제·한일 검색으로 좁힌다. 제목을 누르면 본문과 일본어 예문이 열리며 지도에서 해당 지역으로 이동할 수 있다. |
| 검색 | 한자·가나·한글·로마자·영어·현청 소재지로 검색. `/` 키로 포커스. |
| 패널 | 다이어리 페이지 느낌. **내 마인드맵**(Canva 메모 트리) → **✦ 보충**(메모가 없는 県만, Claude 가 채운 점선 칸) — 둘 다 떠올릴 수 있는 칸(장소 · 음식 · 축제 · 물건)엔 📷 → 이미지 검색 → **함께 보기**(瀬戸内, 다리, 정령지정도시 등 여러 県에 걸친 메모) → **図鑑**(현청·명물·관광·한마디). |
| 지방 보기 | 범례 칩을 누르면 지방으로 줌 + 지방 메모 + 소속 県 + 그 지방의 친구들. 中部는 여행 기준으로 北陸(富山 · 石川 · 福井) · 甲信越(山梨 · 長野 · 新潟) · 東海 (페이지 · 図鑑에 「中部地方 ›」), 내 마인드맵의 中部 상자는 세 페이지 모두에. |
| 이스터에그 | 県을 누르면 그 県의 **실제 공식 캐릭터**(くまモン, ぐんまちゃん, チーバくん…)가 튀어나오고, 패널의 「친구들」에서 ひこにゃん·ふなっしー 같은 비공식 친구도 만난다. 숨은 친구도 있다 — 튀어나온 みきゃん 을 세 번 톡톡 누르면? 모두 54종. 발견하면 図鑑에 모이고 지도에 스티커로 붙는다 — 한 県에서 여럿 만나면 이름 옆에 나란히(공식 → 비공식 → 숨은 친구), 이번 방문 동안만, 새로고침하면 처음부터. 여럿이 같이 나오면 말풍선은 바깥쪽으로(자리가 없으면 머리 위로) — 친구를 가리지 않는다. 로고를 누르면 벚꽃. |
| 메모장 | 어느 県에도 안 붙는 메모(47都道府県, 테이블 매너). 지도에 그려진 것(도시 읽기 · 방향 단어)은 지도에만 둔다. |
| 💬 コメント | 상단 「💬 コメント」 — 누구나 「뭐뭐 넣어줘!」 를 쓰고 모두가 본다 (로그인 없음, 이름 · 県 은 안 써도 됨, 열어 둔 県이 미리 골라짐). 서버는 Pages Function 하나 + D1 (ADR 0007), 켜는 법은 `nihon share`. 지우기는 맨 아래 「관리」 + `ADMIN_KEY`. |
| 링크 미리보기 | 카톡 등에 링크를 보내면 「にほんちず — 눌러 보는 일본 지도 🗾」 + 소개글 + 다꾸 카드 그림(`public/og.png`, `node tools/og-card.mjs` 로 다시 그림 — 캐릭터 그림은 안 씀). |
| 딥링크 | `#kyoto`, `#region/kinki` 처럼 URL 로 바로 열기. |

## 데이터 (DB)

전부 `data/` 아래 JSON. 빌드 전에 `npm run data:check` 가 형식·참조를 검사한다.

```
data/
├─ prefectures.json   47개 県: 이름(ja/kana/romaji/ko/en), 지방, 현청, 명물, 관광, 한마디, 마스코트 id
├─ raw/city-areas.geojson  지도에 점이 있는 도시 68곳의 시 구역 — 政令指定都市 20 (구 합침) + 나머지 48 (国土数値情報 가공, 출처 표기 필수 — 화면 아래에; 빌드 때 県 도형에 맞춰 잘림)
├─ transit.json       🚄 가는 법: 공항(OurAirports 좌표) · 신칸센 노선(역 좌표 ±0.01°, 정확한 노선도 아님)
├─ landmarks.json     확대하면 붙는 랜드마크 스티커: 217곳 — 장소 칸 76 + 기본 정보 観光 141 (칸 이름 또는 観光 이름 · 이름 · 県 · [경도, 위도] 대략값 · 그림 · 東京은 구)
├─ festivals.json     🎆 축제 달력: 축제 · 시즌 38개 (날짜 MM-DD, 県, 내 마인드맵 · 보충의 칸 이름 = 출처, 누르면 터지는 효과 fx)
├─ regions.json       11개 지방 + 묶음 中部(北陸 · 甲信越 · 東海 — 여행 기준, ADR 0008): 이름, 지도 색, 글자색
├─ mascots.json       마스코트 이름·소개·대사·크레딧 (그림은 public/mascots/<id>.webp)
├─ notes.json         ★ 내 마인드맵 레이어 (Canva → 트리)  ← 가장 자주 고칠 파일
├─ supplement.json    ✦ 메모 없는 県의 보충 메모 (Claude 작성, notes.json 과 섞지 않음)
├─ places.json        지도 레이어: 도시 · 23区 · 섬 이름 · 隠岐諸島 · 本州↔四国 다리 ([경도, 위도])
├─ mountains.json     산맥 모드: 학습지 번호 그대로 22개 능선 + 내 메모 2개
├─ schema/            각 파일의 JSON Schema (에디터 자동완성용)
└─ raw/               원본 지리 데이터 + 출처
```

### notes.json 쓰는 법

박스 하나 = `item`. 선으로 이어진 박스는 `children`. Canva 박스 위의 작은 캡션은 `cap`.

```jsonc
"kyoto": {
  "star": false,                       // 마인드맵의 ★
  "items": [
    { "t": "清水寺", "sub": "きよみずでら", "cap": "東山区",
      "children": [ { "t": "二年坂・三年坂", "sub": "ざか" } ] },
    { "t": "わびさび", "sub": "불완전함에서 아름다움을 찾는 미학",
      "url": "https://www.notion.so/…" }                      // 링크 박스
  ]
}
```

- `t` 큰 글씨 · `sub` 괄호 안 작은 글씨 · `cap` 캡션 · `ko` 한국어 이름 배지 · `url` 링크 · `kind: "photo"` 사진 자리
- 여러 県/지방에 걸치는 메모는 `extras[]` 에 넣고 `targets` 로 어디에 보여줄지 지정
- 지방 메모는 `regions.<id>.memo`

원본 Canva 마인드맵의 사진은 저작권 문제로 넣지 않았다 (`kind: "photo"` 로 자리만 표시).

### 지도 데이터 다시 만들기

```
npm run geo:build     # data/raw/japan.topojson → public/geo/japan.topo.json + src/generated/prefecture-geo.json
```

단순화 강도, 작은 섬 제거 기준, 오키나와 인셋 이동량은 `scripts/build-geo.mjs` 상단 상수.

## 코드 구조

```
tools/nihon             한 줄 실행기 (sync → deps → dev) · tools/shots.mjs 스크린샷 QA
docs/                   adr/ 설계 결정 · CHECKLIST.md 요청사항 · log.md 작업 로그 · index.md
index.html              마크업 (헤더·지도·패널·모달)
src/main.ts             상태·이벤트 연결, 해시 라우팅
src/map/map.ts          d3-geo + d3-zoom 지도, 라벨 배치(ふりがな), 스티커
src/map/layers.ts       지도 레이어 — 도시 · 다리 · 산맥 (선은 지도 공간, 이름은 겹치지 않게 화면 공간)
src/ui/compass.ts       지도 둘레의 방위 (北 · 南 · 西 左 · 東 右)
src/ui/panel.ts         県/지방/메모장 패널 렌더
src/ui/comments.ts      💬 コメント 게시판 화면
functions/api/comments.ts  💬 コメント 서버 — Pages Function + D1 (유일한 서버 조각, ADR 0007)
src/ui/notes-render.ts  마인드맵 트리 → 칩
src/ui/easter.ts        마스코트 팝업, 図鑑, 벚꽃
src/ui/festivals.ts     🎆 축제 달력 페이지 (달 띠 · 달마다 줄 · 출처 표시)
src/landmarks/          랜드마크 스티커 그림 (art-a 동쪽 · art-b 서쪽 · art-c~f 기본 정보 観光, 100×100 닮은꼴) + drawLandmark
src/ui/fx.ts            축제 효과 — 불꽃 · 눈 · 벚꽃잎 · 단풍잎 · 등롱 · 북 · 리본 + 무대 색조 (DOM + CSS, 몇 초 뒤 사라짐)
src/mascots/visual.ts   마스코트 그림 (공식 WebP · 그림이 없을 때만 art.ts 의 닮은꼴 SVG)
src/styles/*.css        tokens(색·폰트) / base / app
scripts/                geo 빌드, 데이터 검증
```

디자인 토큰(색, 폰트)은 `src/styles/tokens.css` 한 곳에서 바꾼다.
폰트: Kiwi Maru(제목, ja) · Zen Maru Gothic(본문, ja) · Gowun Dodum(본문, ko) · Gaegu(손글씨, ko) — 모두 Google Fonts.

## 명령

| 명령 | 설명 |
|------|------|
| `nihon` | 최신화 + 의존성 + 개발 서버 (http://localhost:5004) |
| `nihon check` | 커밋 전 검사: 데이터 검증 · Canva 전수조사 · 타입 · 빌드 |
| `nihon audit` | Canva PDF 글줄이 어디로 갔는지 한 줄씩 (거꾸로 PDF 에 없는 말도) |
| `nihon build` / `nihon preview` | 빌드(`dist/`) / 미리보기 |
| `nihon geo` | 지도 데이터 재생성 |
| `nihon feed` | 커밋 ↔ `docs/log.md` 짝 맞추기 |
| `nihon share` | 배포 주소와 Cloudflare Pages 절차 |
| `nihon doctor` | 환경 점검 |
| `make help` | 같은 것들의 Makefile 판 (`make sync`, `make check` …) |

커밋 제목은 `type: 제목` 으로 쓰고, 같은 제목을 `docs/log.md` 에 한 줄 남긴다 (훅이 알려 준다).

## 배포 — `https://nihoncheese.bmlwork.kr`

정적 사이트라 서버도 터널도 없다 ([ADR 0004](docs/adr/0004-share-through-cloudflare-pages.md)).
운영은 **Cloudflare Pages** (프로젝트 `nihoncheese`) — **https://nihoncheese.bmlwork.kr** (2026-09-27 Active · SSL),
https://nihoncheese.pages.dev 로도 열린다. 대시보드에서 한 번만 연결한다 — 2026-09-27 연결함:

1. Cloudflare → **Compute → Workers & Pages → Create application** → 맨 아래 **Continue to Pages**
   (위의 Connect GitHub 는 Workers 용) → **Import an existing Git repository** → 이 저장소.
2. Production branch **`nihonchizu`** · Framework preset None · Build command `npm run build` ·
   Build output directory `dist` · 환경변수 없음 (Node 는 빌드 이미지 기본 22).
3. 만든 뒤 **Settings → Build → Branch control → Preview branch: None**. 이 저장소의 다른 브랜치(bml·dft 등)는
   다른 프로젝트라, 켜 두면 거기 push 할 때마다 미리보기 빌드가 돌고 실패 표시가 붙는다.
4. 프로젝트 → **Custom domains → Set up a custom domain → `nihoncheese.bmlwork.kr` → Activate domain**.
   `bmlwork.kr` 은 bml 이 쓰는 도메인(`bml.bmlwork.kr` · `test.bmlwork.kr`)이고 같은 Cloudflare 계정 DNS 에 있어서
   CNAME 이 자동으로 들어간다. 서브도메인이라 추가 비용이 없다.
   새 프로젝트는 https 인증서가 붙기까지 몇 분 걸린다 (그동안 `ERR_SSL_VERSION_OR_CIPHER_MISMATCH`).
5. 이후 이 브랜치에 push 할 때마다 자동 배포. `public/_headers` 의 캐시·보안 헤더도 적용된다.

GitHub Pages 는 수동 실행용 대안으로 남겨 두었다 (`.github/workflows/deploy.yml`, 저장소 설정에서
Pages Source = GitHub Actions 와 `github-pages` 환경의 Deployment branches 에 `nihonchizu` 허용 필요).

## 출처 · 라이선스

- 지도 경계: [地球地図日本（国土地理院）](https://www.gsi.go.jp/kankyochiri/gm_jpn.html) — [dataofjapan/land](https://github.com/dataofjapan/land) 변환본. 비영리 이용 시 출처 표기 (사이트 하단에 표기).
- 폰트: Google Fonts (OFL).
- 마스코트: 실제 ご当地キャラクター. 각 캐릭터의 권리는 각 자치체·단체·기업에 있다. 공식 일러스트는 규정이 허용하는 범위에서 크레딧과 함께 쓰고(예: ©2010熊本県くまモン — 지금 54종 중 53종), 사용자가 고른 대체 그림은 출처와 「공식 그림 아님」 을 표시하며(かながわキンタロウ — いらすとや), 그림이 없는 캐릭터는 이 프로젝트가 그린 닮은꼴에 「공식 그림 아님」 을 표시한다 ([ADR 0003](docs/adr/0003-real-mascots-with-credits.md)).
- 県 기본 정보(名物·観光·ひとこと)는 일반 상식 수준으로 정리한 것 — 틀린 게 있으면 `data/prefectures.json` 에서 고치면 된다.

### 오늘의 영상

**오늘의 단어 → 오늘의 영상**을 열면 가장 최근에 공개한 회차를 재생할 수 있다. 재생목록에서 날짜를 선택하면 해당 회차의 주소로 바뀐다. [영상 목록](https://nihoncheese.bmlwork.kr/#words/videos) · [2026년 11월 24일](https://nihoncheese.bmlwork.kr/#words/videos/2026-11-24)

새 회차는 영상·음성·자막의 최종 검토와 공개 승인이 끝난 MP4를 사용한다. 승인 기록에서 확인한 **그 MP4의 SHA-256**과 공개할 제목만 아래 명령에 전달한다. `video_path`·`approved_sha256`·`episode_date`·`episode_title`·`episode_title_ja`는 이번 회차의 값이다. Python 3.11 이상, FFmpeg, ffprobe를 설치한 Linux의 최신 `nihonchizu` 체크아웃에서 실행한다.

```sh
python3 tools/add-study-video.py --date "$episode_date" --video "$video_path" \
  --approved-sha256 "$approved_sha256" --title "$episode_title" --japanese-title "$episode_title_ja"
bash tools/nihon check
```

회차의 날짜가 고유 키다. 이미 등록된 날짜·제목·해시가 같으면 `unchanged`로 끝난다. 같은 날짜의 다른 영상은 충돌로 남으므로 기존 승인 기록을 대조한다. 한 파일에 대한 Cloudflare Pages 한도는 25 MiB다. 용량을 줄여 새로 인코딩했다면 그 결과물을 다시 검토하고 새 해시로 승인한다.

정기 게시 때 공개할 파일은 `data/study-videos.json`, 이번 날짜의 `public/study-videos/YYYY-MM-DD/lesson.mp4`와 `poster.webp`, 커밋 제목과 짝을 이루는 `docs/log.md`다. 포스터는 도구가 MP4의 프레임으로 만든다. 개인 입력·대화·원본 그림·검토 보고서·키는 이 파일 목록에 들어가지 않는다. 병합 시 원격에 먼저 올라간 회차를 보존하고 같은 승인본에 대해 도구를 다시 실행한다. 일반 fast-forward push 후 해당 Git SHA의 Cloudflare Pages 배포 성공과 날짜 링크의 재생을 확인한다.


## 지역 소식 편집

지도에서는 입구 하나만 보인다. `#news`에서 제목을 선택하면 주소가 `#news/<id>`로 바뀐다. 여행 회화, 지역 안내, 매체 소식은 각각의 표식으로 구분한다. 지도 원문과 개인 카드에 새 글을 복제하지 않는다.

1. 매일 받은 조사 자료는 저장소 밖에서 검토한다. 원문 링크, 기간, 적용 지역·노선, 시행·종료일, 예외를 확인한다. X 한 건으로 전체 여론을 판단하지 않는다. 출처가 끊기거나 식별자가 반올림된 자료와 AI 요약은 사실 설명의 근거에서 제외한다.
2. `data/regional-news.json`에 검토를 마친 글만 넣는다. 기존 지역·주제에서 달라진 내용은 같은 `id`에 반영한다. 의미 있는 변화가 없으면 기존 날짜와 문구를 유지한다. 공개 제목은 한 줄, 요약은 한두 문장으로 쓰고 일본어·가나·한국어 뜻과 검색할 때 쓰는 다른 표기를 붙인다. 개인정보와 조사 원본은 제외한다.
3. `phrase`는 규정을 단정하지 않는 창작 회화다. 출처 목록은 비우고 `reviewBy`는 null로 둔다. `notice`는 지자체·주최 측의 공식 안내, `report`는 매체의 보도·행사 소개다. 두 유형 모두 본문을 확인한 출처의 `title`, HTTPS `url`, `checked`와 재확인 기한 `reviewBy`가 필요하다. 매체 소식에는 매체명을 밝히고 여행자 반응과 구분한다. 새 기관 도메인은 공식 사이트임을 확인한 뒤 검증기에 등록한다. 기사와 외부 플랫폼에 실린 발표는 검토한 글의 `id`와 원문 주소를 한 쌍으로 등록한다. 주소 형식 검사는 본문 검토를 대신할 수 없다.
4. `date`는 발행 또는 마지막 실질 수정일이다. 출처 확인일은 발행일까지, 노출 기한은 발행일 이후나 같은 날로 둔다. 날짜는 한국·일본 기준 YYYY-MM-DD다. 종료일이 확인되지 않은 행사는 본문에 미확인 범위를 밝히고 짧은 재확인 기한을 정한다. 기한이 지난 지역 안내와 매체 소식은 데이터에 남기고 팝업과 통합 검색에서 숨긴다. 자정과 탭 복귀 때 노출 기간을 다시 확인한다. 새 글은 검토·배포 후 페이지를 다시 열면 보인다.
5. `tools/nihon check`, `node tools/check-search.mjs`, 로컬 미리보기에서 `node tools/check-regional-news.mjs`를 실행한다. `STEPS=news node tools/shots.mjs`로 모바일과 데스크톱 제목·본문·출처를 본다. 목록은 날짜 내림차순, 같은 날은 JSON 순서다.
