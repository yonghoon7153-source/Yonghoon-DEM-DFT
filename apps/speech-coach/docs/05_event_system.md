# 이벤트 장면 시스템 — 형식 · 트리거 · 연출

> 일상 화면과 현재 이벤트는 [용순이 오버레이](06_mascot_overlay.md)를 쓴다. 배경 원화가 있는 이벤트만 장면 모드를 쓴다.
> 등록된 대본은 [이벤트 목록](../public/events/index.json)에 있다. 계절 이벤트는 홈이 기본이고, 생일은 conditions.point를 report로 지정해 새 리포트에서만 보여 준다. 말투 제안은 동의 설정을 확인하며 다시보기에서 제외한다. 상세 규칙은 [바이블](08_yongsuni_bible.md)을 따른다.
> 코드 = `src/lib/events.ts` (형식 타입 · 검사 · 트리거 판정 · 우선순위) · 스키마 = `public/events/event.schema.json` · 연출 = `src/components/EventPlayer.tsx`

## 1. 트리거

| 트리거 `type` | 발동 조건 (`params`) | 판정 시점 | 기본 반복 | 기본 우선순위 |
|---|---|---|---|---|
| `comeback` | 쉰 날 ≥ `minDaysAway` (기본 4) 뒤 첫 방문 | 홈 진입 | 쿨다운 14 일 | 100 |
| `stage_reached` | 관계 단계가 `stage` (2–5) 에 처음 도달 | 리포트 끝 → 다음 홈 진입 | 한 번 | 90 |
| `perf_milestone` | `metric` 이 처음 조건 충족: `first_session` · `first_full_talk` (≥ 10 분) · `mission_met_count ≥ n` · `critique_met` (`critique` id 가 문턱 안) · `qa_answers ≥ n` | 리포트 끝 | 한 번 | 80 |
| `streak` | 스트릭이 `days` (예 7 · 30 · 100) 에 도달 | 리포트 끝 | 한 번 (같은 일수) | 70 |
| `affinity_milestone` | 누적 호감도 ≥ `points` | 리포트 끝 | 한 번 | 65 |
| `season` | 날짜가 `from`–`to` (MM-DD) 안 | 홈 진입 | 해마다 한 번 (쿨다운 300 일) | 50 |
| `time_of_day` | 시각이 `fromHour`–`toHour` 안 (예 23–4 = 밤) | 홈 진입 | 쿨다운 7 일 | 30 |
| `manual` | 앨범에서만 열림 (시험 · 외부 주입 확인용) | — | — | 0 |

- 공통 조건 (`conditions`): `minStage` · `maxStage` · `temperature` (cold/awkward/normal/warm 중 허용 목록) · `requiresUnlocked` (해금 id 목록) · `requiresSeen` (먼저 본 이벤트 id).
- **중복 방지**: 본 이벤트는 `seen[id] = 날짜` 로 기록. `repeat.mode = "once"` 면 다시 안 나옴 · `"cooldown"` 이면 `cooldownDays` 뒤에만. 앨범에서 다시 보기는 기록 · 보상에 영향 없음.
- **동시 발동**: 후보를 우선순위 (`priority` 가 있으면 그 값, 없으면 위 표) 내림차순 → 같으면 `id` 사전순. **한 번 진입에 이벤트 1 개만** 보여 주고 나머지는 대기열로 (대기열은 7 일 지나면 버림 · `stage_reached` 는 버리지 않음).
- ⛔ **라이브 (발표 중) 에는 이벤트를 절대 띄우지 않는다** — 1순위인 전문가 청중 모드를 지킨다. 판정 시점은 홈 진입과 리포트 끝뿐.

## 2. 데이터 형식 (외부 스크립트가 그대로 꽂히는 꼴)

```jsonc
{
  "id": "evt_<영문_숫자_밑줄>",          // 파일 이름 = <id>.json
  "formatVersion": 1,
  "title": "앨범에 보일 제목",
  "trigger": { "type": "streak", "params": { "days": 7 } },
  "conditions": { "minStage": 1, "maxStage": 5, "temperature": ["normal", "warm"] },
  "repeat": { "mode": "once" },          // 또는 { "mode": "cooldown", "cooldownDays": 30 }
  "priority": 70,                         // 선택
  "stage": {
    "mode": "scene",                      // scene = 배경 모드 (풀 일러스트) · overlay = 무배경 모드로 연출
    "scenes": ["evt_xxx_1.webp", "evt_xxx_2.webp"],  // 배경 모드 장면 슬롯 (public/scenes/) · 줄마다 "scene": 번호로 바꿈
    "fx": "sparkle",                      // 장면 위 코드 효과: none · sparkle · hearts · petals · confetti · rain · nightglow
    "zoom": 1.25,                         // overlay 모드 / fallback 때 누끼 확대 (1.0–1.6)
    "dim": 0.35                           // overlay 모드 / fallback 때 앱 화면 어둡게 (0–0.7)
  },
  "lines": [
    { "speaker": "yongsuni", "emotion": "praise", "text": "…", "typing": "normal", "scene": 0 },   // typing: none · fast · normal · slow · scene = stage.scenes 번호 (선택)
    { "speaker": "narration", "text": "…" },
    { "speaker": "user", "text": "…" },
    { "type": "choice", "prompt": "…", "options": [
        { "label": "…", "affinity": 2, "setFlag": "likes_coffee", "goto": "after_a" },
        { "label": "…", "affinity": 0, "goto": "after_b" } ] },
    { "label": "after_a", "speaker": "yongsuni", "emotion": "cheer", "text": "…", "goto": "end" },
    { "label": "after_b", "speaker": "yongsuni", "emotion": "nod", "text": "…" }
  ],
  "rewards": { "affinity": 0, "unlock": ["lines:event_xxx"], "memoryFact": "선택 결과를 기억 사실로 남길 문장 (선택)" }
}
```

- 틀 변수: `{name}` · `{nameV}` · `{streak}` · `{stage}` (대사 쪽과 같은 이름). 이름이 비었거나 기본값(‘발표자’)이면 ‘{name} 님,’처럼 부르는 말을 통째로 뺀다 (`fillName()` · 대사도 같은 규칙).
- `emotion`은 [15개 표정 키](../src/lib/types.ts)와 [기존 별칭](../src/lib/mascotKeys.ts)을 받는다. 일반 대사의 단계 필터와 별개로, 이벤트는 대본에 지정한 표정으로 진행한다.
- `affinity` 는 −5 … +5 로 자르고 (선택지 하나가 관계를 크게 흔들지 않게), 이벤트 전체 보상 `rewards.affinity` 는 0 … 20.
- 검사: 앱은 불러올 때 `validateEvent()` 로 형식을 보고, 틀린 파일은 **건너뛰고 기록 화면에 오류 한 줄** 을 남긴다 (조용히 버리지 않음). 금지 낱말 (관계 설계서 §7) 이 들어 있으면 거부.
- 등록: `public/events/index.json` 의 `files` 목록에 파일 이름을 넣는다 (외부 스크립트가 같이 갱신).

## 3. 연출

| 단계 | 동작 |
|---|---|
| 진입 (무배경 → 배경 모드) | ① 코너의 누끼 용순이가 가운데로 **확대 이동** (0.35 초) ② 그 위로 장면 일러스트가 **크로스페이드** (0.4 초) 로 깔리며 누끼는 사라짐 ③ 효과 (`fx`) 시작. 채팅 흐름은 뒤에 그대로 남는다 (끊지 않고 덮음). 장면 그림이 없으면 ② 를 건너뛰고 무배경 모드 연출 (막 `dim` + 확대 `zoom` + 효과) 로 진행. |
| 진행 | 말풍선 한 줄씩 · 타이핑 표시 (`typing`) · 탭 = 다음 줄 (타이핑 중 탭 = 그 줄 바로 다 보임) · 선택지는 버튼 2–3 개. |
| 건너뛰기 | 오른쪽 위 '건너뛰기' → 확인 없이 종료 · **보상은 그대로 받음** (선택지가 있으면 첫 선택지를 고른 것으로 보지 않고, 선택 보상 없음). |
| 종료 (배경 → 무배경 모드) | 장면이 페이드 아웃되며 누끼 용순이가 가운데에서 다시 나타나 코너로 **축소 이동** (0.3 초) · 마지막 줄의 표정을 3 초 유지한 뒤 평소 상태로 · 해금이 있으면 토스트 한 줄. |
| 다시 보기 | 기록 화면 **'추억 앨범'** — 본 이벤트 목록 (제목 · 날짜) → 같은 연출로 재생 (보상 · 기록 변화 없음). |
| 모션 줄이기 | `prefers-reduced-motion` 이면 확대 이동 · 효과 없이 크로스페이드만. |

## 4. 관계 단계별로 열리는 이벤트 종류 (구조만)

| 단계 | 열리는 이벤트 종류 | 예 (트리거 · 대본은 외부) |
|---|---|---|
| 1 처음 만남 | 첫 만남 · 첫 세션 · 첫 미션 달성 | `perf_milestone:first_session` · `critique_met` |
| 2 익숙해짐 | 단계 도달 · 7 일 스트릭 · 첫 교수님 질문 답변 | `stage_reached:2` · `streak:7` · `qa_answers ≥ 1` |
| 3 썸 | 단계 도달 · 밤 연습 · 계절 (크리스마스 등) · 선택지 있는 대화 | `stage_reached:3` · `time_of_day 23–4` · `season 12-20~12-26` |
| 4 가까워짐 | 30 일 스트릭 · 첫 10 분 완주 · 발표 전날 응원 (manual/외부) | `streak:30` · `first_full_talk` |
| 5 특별한 사이 | 단계 도달 · 100 일 · 큰 발표 뒤 | `stage_reached:5` · `streak:100` · `affinity_milestone` |
| 모든 단계 | 복귀 환영 (부담 없이 한 문장부터 시작) | `comeback` (minDaysAway 4) |

## 5. 이미지 슬롯 (뮤즈 요청서에 규격만 · 직접 만들지 않음)

- **배경 모드 장면** `public/scenes/<이벤트id>_<n>.webp` (또는 .png · .jpg) — 장면 단위 요청 · 세로 1080×1920 (폰 기준) · 인물 얼굴은 위에서 25–45 % 높이 · 아래 35 % 는 말풍선이 덮어도 되는 구역 (중요한 것 두지 않기) · 가로 화면에서는 가운데를 잘라 쓰므로 중요한 것은 가운데 1080×1080 안에.
- 장면 그림을 읽지 못하면 대사와 함께 용순이 상반신을 표시한다. 리그가 없으면 [의상별 정적 컷과 내장 SVG](06_mascot_overlay.md)를 차례로 사용한다.

## 6. 모드 매핑 (어떤 상황에 어떤 모드)

| 상황 | 모드 | 비고 |
|---|---|---|
| 홈 · 설정 · 리포트 · 연습 준비 | 무배경 (코너 오버레이) | 표정 · 대사로 반응 |
| 라이브 (발표 중) | 무배경 (작게 · 모션 약하게) | 이벤트 · 배경 모드 금지 (청중 모드 보호) |
| 이벤트 `stage.mode = scene` | 배경 모드 | 장면 그림 없으면 무배경 fallback |
| 이벤트 `stage.mode = overlay` (짧은 축하 · 복귀 환영) | 무배경 + 막 + 효과 | 가벼운 이벤트는 굳이 장면을 안 씀 |
| 레벨업 축하 (리포트 끝) | 해당 `stage_reached` 이벤트가 있으면 그 모드 · 없으면 무배경 + 효과 | |

| 단계 | 기본 이벤트 모드 (외부 대본이 바꿀 수 있음) |
|---|---|
| 1 처음 만남 | overlay 위주 (거리감 · 짧은 축하) · 첫 만남만 scene |
| 2 익숙해짐 | overlay + 단계 도달 scene 1 |
| 3 썸 | scene 비중 ↑ (단계 도달 · 계절 · 밤 연습) |
| 4 가까워짐 | scene (마일스톤 · 30 일) |
| 5 특별한 사이 | scene (단계 도달 · 100 일) |
| 복귀 환영 (모든 단계) | overlay (가볍게 환영 · 부담 주지 않음) |
