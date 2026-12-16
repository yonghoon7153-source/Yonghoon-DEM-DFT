# 마스코트 제작 요청서 (뮤즈용) — 발표 교정 앱 마스코트 "용순이"

> ⛔ **레퍼런스 이미지 첨부 필수** — 모든 생성 호출에 사용자가 준 2D 캐릭터 원본 1장 (검은 포니테일 · 갈색 눈 · 흰 가운 · 파란 셔츠/넥타이 · 회색 태블릿 · 떠 있는 결정 구조) 을 이미지 레퍼런스로 같이 넣습니다. 글 설명만으로 뽑은 결과는 랭킹에 넣지 않습니다.
> (v4 · 2026-12-16 감독 리뷰 반영: 포즈 우선 규칙 · negative 조건 · 랭킹 기준 · 검수 규격 · 이름 '용순이' · 표정 키 통일 · **두 모드 분리**)
>
> ## 요청은 두 갈래로 나뉩니다
> | 갈래 | 앱에서 | 요청 단위 | 이 문서 |
> |---|---|---|---|
> | **A. 무배경 모드 (일상)** | 앱 옆 상반신 누끼 오버레이 · 코드로 호흡/깜빡임/표정 교체 | **표정 단위** (12 + 선택 판) | §0–§2.1 · §4–§5 |
> | **B. 배경 모드 (이벤트 장면)** | 이벤트 때 풍경 배경이 있는 풀 일러스트 | **장면 단위** (이벤트 id 별) | §2.2 |
> 이 문서를 그대로 뮤즈에게 주고, 다른 AI 들과 오케스트레이션해서 **표정별 1등만** 골라 돌려주면 앱이 바로 씁니다.
> 앱은 아래 파일 이름 그대로 `public/mascot/` 에서 읽습니다 (없으면 자리 그림으로 대체 — 앱은 안 깨집니다).

## 0. A 갈래 공통 규칙 (무배경 · 모든 표정 장에 같이 넣기)

```
Character consistency sheet. Same character as the reference image: young Korean female researcher,
black glossy hair in a high side ponytail with loose side bangs, warm brown eyes with soft highlights,
light blush, white lab coat over a blue collared shirt with a thin blue tie, a dark-grey tablet as her signature prop
(hold it only when the per-expression pose below allows it).
Soft anime illustration style matching the reference: clean thin dark-grey line art, soft cel shading,
pastel palette (ice blue #DCEBF5, lab white, navy #2F4A8A accent). Upper body, centered, facing viewer,
same camera distance and same head size in every image. TRANSPARENT background (PNG with alpha),
no floor shadow, no text, no watermark, no frame. 1024x1024.
```

**Negative (모든 장에 같이 넣기)**
```
Negative: extra fingers, missing fingers, fused or twisted fingers, malformed hands or arms, extra limbs,
asymmetric or misaligned eyes, distorted face, second character, crowd, background scenery, floor, cast shadow,
any text, letters, logos, watermark, signature, speech bubble, frame or border, cropped head or cropped hands
at the frame edge, changed hair color, changed outfit, glasses (she does not wear glasses), photorealistic style,
3D render, heavy outlines, harsh contrast.
```

- 머리 크기 · 위치를 모든 장에서 같게 (앱에서 표정만 바꿔 끼우면 튀지 않게).
- 배경 투명 필수. 결정 구조 소품은 `idle` · `thinking` 에만 작게 (다른 표정은 소품 없이).
- ⭐ **포즈 우선 규칙** — 표정별 문장 (아래 표) 이 공통 규칙의 소품 문장보다 **앞선다**. 표정 문장이 양손을 쓰면 (예 `cheer` 양팔 환호 · `question` 손 들기) 태블릿은 한 손에 들거나 빼도 됨 — 공통 문장 때문에 손을 억지로 늘리지 않음.
- 옷 · 머리 색 · 얼굴 생김은 절대 바꾸지 않음.
- `professor` 의 '안경 올리기' 는 **안경 없이** 손가락을 콧등 근처로 올리는 시늉 (캐릭터는 안경을 안 씀).

## 1. 표정 12종 (파일 이름 = 앱의 감정 키)

| 파일 | 앱에서 언제 | 프롬프트 끝에 붙일 문장 |
|---|---|---|
| `idle.png` | 홈 · 대기 | calm gentle smile, holding tablet against chest, small floating crystal lattice beside her |
| `listening.png` | 발표 듣는 중 (가장 오래 보임) | attentive listening pose, slight head tilt, eyes focused on viewer, one hand lightly on chin, lips closed |
| `nod.png` | 좋은 구간 (속도·시선 OK) | small approving nod, soft closed-eye smile, tablet lowered |
| `praise.png` | 칭찬 (목표 달성) | bright open smile, one hand giving a small thumbs-up |
| `cheer.png` | 세션 완주 · 기록 경신 | joyful, both arms raised, tablet in one hand, sparkles around (sparkles inside the 1024 frame) |
| `thinking.png` | 분석 중 (Codex/Claude 대기) | looking up thoughtfully, index finger on cheek, tiny glowing molecule floating above head |
| `worried.png` | 말이 빠름 · 필러 많음 · (오래 쉬었을 때) 보고 싶었어요 | mild worried expression, eyebrows slightly raised in the middle, small sweat drop, hand raised palm-out as if saying "slow down" |
| `surprised.png` | 긴 침묵 · 갑자기 끊김 | surprised, eyes wide, mouth small "o", leaning back slightly |
| `question.png` | 전문가가 질문 던질 때 | raising one hand like asking a question in a seminar, curious serious face |
| `professor.png` | 교수 모드 핵심 지적 | serious professorial look, one finger raised near the bridge of her nose as if adjusting glasses (no glasses visible), tablet held like a clipboard in the other hand |
| `encourage.png` | 점수 낮을 때 격려 | warm encouraging smile, fist pump at chest height, "you can do it" vibe |
| `sleepy.png` | 단조로운 톤 · 늘어짐 · (2–3 일 쉬었을 때) 조금 심심 | drowsy half-closed eyes, small yawn covered by hand, comedic but cute |

### 1.1 호감도 단계별 같은 표정의 '거리감' (선택 · P1)

앱은 호감도 Lv.1–5 에 따라 같은 표정 키라도 **거리감이 다른 판** 을 쓸 수 있습니다. 만들 여력이 되면 `lv1_<키>.png` (정중 · 몸을 약간 뒤로 · 미소 작게) 와 `lv5_<키>.png` (친근 · 몸을 앞으로 · 미소 크게 · 손짓 큼) 두 판을 `praise · cheer · encourage · worried · idle` 5 키에 대해 추가해 주세요. 없으면 앱은 기본판을 씁니다.

| 판 | 프롬프트 끝에 더할 문장 |
|---|---|
| lv1_ | polite reserved distance, slightly formal posture, small restrained smile, hands close to body |
| lv5_ | warm close friendship, leaning slightly toward viewer, big relaxed smile, open expressive gesture |

### 1.2 모션용 선택 판 (있으면 앱이 더 살아 움직임 · 없으면 코드 대체 연출)

| 파일 | 내용 | 규격 |
|---|---|---|
| `<키>_blink.png` | 같은 그림에서 **눈만 감은** 판 (12 키 모두 또는 idle · listening · nod · praise 4 개만이라도) | 기본 판과 **픽셀 단위로 같은 위치** — 눈 외에는 한 픽셀도 바뀌지 않게 (겹쳐서 교체) |
| `<키>_talk.png` | 같은 그림에서 **입만 벌린** 판 (말풍선 나올 때 입 개폐) | 같음 |

- 프롬프트 끝에 더할 문장: `identical image, only the eyes are closed (natural blink)` / `identical image, only the mouth is slightly open as if speaking`. 생성 모델이 다른 곳까지 바꾸면 → 기본 판에서 눈/입 부분만 잘라 붙이는 편집으로 만드는 것을 권장.

## 2. 작은 크기용 (선택)

- 같은 12종을 **얼굴만 (bust · 어깨 위)** 512×512 로 → `face_<키>.png` (실시간 화면 구석 동그라미 아바타용, 48–64 px 로 줄여도 표정이 읽혀야 함 — 선을 조금 굵게).

## 2.1 A 갈래 — 호감도 해금 의상 컷아웃 (무배경 · 표정 단위)

의상판은 **`idle` · `praise` · `cheer` 세 표정** 만 (나머지 표정은 기본 가운으로 보임). 규격 · 크롭은 기본 표정과 같음 (투명 배경).

| 해금 단계 | 파일 | 프롬프트 끝에 더할 문장 |
|---|---|---|
| Lv.2 익숙해짐 | `outfit_cardigan_<키>.png` | lab coat replaced by a soft cream knit cardigan over the same blue shirt, no tie, relaxed off-duty look |
| Lv.3 썸 | `outfit_conference_<키>.png` | navy blazer and light blue blouse with a conference lanyard badge (blank badge, no text) |
| Lv.4 가까워짐 | `pose_coffee_idle.png` · `pose_coffee_praise.png` | holding a warm coffee mug with both hands instead of the tablet, cozy smile |
| Lv.5 특별한 사이 | `outfit_graduation_<키>.png` | doctoral graduation gown and cap, proud happy look (no text on anything) |

- 반짝이 · 밤 조명 · 꽃잎 같은 **효과는 앱이 코드로** 그립니다 (이미지 요청 없음).

## 2.2 B 갈래 — 배경 모드 장면 일러스트 (이벤트 장면 단위)

이벤트 대본은 외부 스크립트로 들어옵니다. 장면 그림은 **이벤트 id 별로** 따로 요청합니다 (이 문서는 슬롯 규격만 · 대본 내용은 이벤트 파일의 `title` · 줄 내용을 보고 정함).

| 항목 | 규격 |
|---|---|
| 파일 | `public/scenes/<이벤트id>_<n>.webp` (n = 0, 1, 2 … 이벤트 파일 `stage.scenes` 순서) · png/jpg 도 됨 |
| 크기 | **세로 1080×1920** (폰 기준) · sRGB · ≤ 600 KB (webp 품질 85 권장) |
| 구도 | 용순이 얼굴이 위에서 **25–45 %** 높이 · **아래 35 % 는 말풍선이 덮는 구역** (중요한 것 두지 않음) · 가로 화면에서는 가운데 1080×1080 만 보이므로 인물 · 핵심 소품은 그 안에 |
| 그림체 | A 갈래와 같은 캐릭터 · 같은 화풍 (레퍼런스 첨부 필수) · 배경 있음 (풍경 · 실내) |
| negative | A 갈래 negative 에서 'background scenery · floor · cast shadow' 만 빼고 그대로 (글자 · 로고 · 둘째 인물 금지는 유지 — 이벤트 대본이 둘째 인물을 요구할 때만 예외) |
| 요청 꼴 | `[장면] <이벤트id>_<n> · 이벤트 제목 · 장소 · 시간대 · 용순이 표정(12 키 중) · 의상 · 분위기 한 줄` |

- 장면 그림이 없어도 이벤트는 돕니다 (A 갈래 누끼 + 앱 효과로 fallback) — 장면은 우선순위 높은 이벤트부터 천천히 채우면 됩니다.

## 3. Live2D 로 갈 경우 (선택 · 나중)

```
Live2D-ready layered character sheet of the same character, front view, neutral expression,
separated parts on transparent background: back hair, ponytail, side bangs, front bangs, face base,
left eye white / iris / eyelid upper / eyelid lower, right eye (same), eyebrows L/R, mouth open/closed
variants, blush, neck, body (lab coat), left arm, right arm holding tablet, tablet.
Parts must not overlap; leave hidden areas painted (under bangs, under arms). 2048x2048 PSD-style layout.
```
- 앱은 지금 PNG 교체 방식이고, Live2D 모델 (`.model3.json`) 을 받으면 같은 감정 키로 모션을 매핑하도록 자리를 열어 둡니다.

## 4. 랭킹 기준 (오케스트레이션 때 표정마다 1등 고르기)

| 기준 | 비중 (제안 · 바꿔도 됨) | 보는 것 |
|---|---|---|
| 캐릭터 일관성 | 35 % | 레퍼런스와 같은 사람으로 보이나 (머리 모양 · 눈 · 옷 · 비율) · 12 장끼리 같은 사람인가 |
| 미감 | 25 % | 선 · 채색 · 표정의 귀여움과 자연스러움 · 레퍼런스 화풍과 맞나 |
| 감정 전달 | 15 % | 표 의 '언제' 상황이 한눈에 읽히나 |
| 투명 배경 품질 | 15 % | 가장자리 헤일로 · 흰 테두리 · 남은 배경 얼룩 없음 |
| 작은 크기 가독성 | 10 % | 64 px · 48 px 로 줄였을 때 표정이 읽히나 (face_ 판은 필수) |

- 해부학 오류 (손가락 · 팔) · 둘째 인물 · 글자 가 하나라도 있으면 **점수와 관계없이 탈락**.

## 5. 검수 규격 (앱에 넣기 전 통과 조건)

- PNG · RGBA (알파 채널 있음) · sRGB · 1024×1024 (face_ = 512×512).
- **크롭 · 여백 통일**: 캐릭터 경계 상자 기준 위 여백 6–10 % · 좌우 가운데 정렬 (중심 x 오차 ≤ 2 %) · 아래는 허리선에서 잘림 (모든 장 같은 높이 ±2 %). 정수리가 잘리면 탈락.
- 머리 (정수리–턱) 높이가 장끼리 ±3 % 안 — 앱이 표정만 바꿔 끼울 때 튀지 않게.
- 가장자리: 알파 0 인 구역에 색 잔여 없음 · 반투명 테두리 폭 ≤ 2 px.
- 파일 이름 = 표의 키 그대로 (소문자). 크기 ≤ 400 KB (필요하면 무손실 압축).
- 앱 쪽 점검 스크립트 `apps/speech-coach/tools/check_mascot.mjs` 가 위 수치를 자동으로 봅니다 (알파 · 크기 · 경계 상자 · 머리 높이 근사).

## 6. 돌려줄 때

- A 갈래: 표정별 1등 PNG 12장 (+ 선택 `_blink` · `_talk` · face_ · lv1_/lv5_) · 해금 의상 컷아웃 · 파일 이름 위 표 그대로 → `public/mascot/`.
- B 갈래: 이벤트가 들어올 때마다 장면 단위로 → `public/scenes/`.
- 랭킹 근거 한 줄씩 (어느 모델 · 몇 표) 이 있으면 좋습니다 — 앱 쪽 10 점 표에 같이 적습니다.
