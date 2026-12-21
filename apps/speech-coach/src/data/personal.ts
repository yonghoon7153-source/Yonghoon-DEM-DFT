// 개인 판(내 PC에서 다리 서버와 함께 여는 빌드)에만 넣는 이야기.
// 공개 빌드는 이 줄을 담지 않는다. 섞여 들어가면 tools/check_pages.mjs 가 배포 빌드를 멈춘다.
import type { Situation } from "./yongsuni.ts";

type Level = 1 | 2 | 3 | 4 | 5;

/** 단계 → 상황 → 기본 대사 뒤에 붙는 줄 */
export const PERSONAL_LINES: Partial<Record<Level, Partial<Record<Situation, string[]>>>> = {
  1: { greet_0: ["데이너스 첫 모임까지 {meetDays}일이에요.|첫 장부터 볼까요?"] },
  2: { greet_0: ["REIL이나 검사기처럼 낯선 말은 예시를 먼저 들면 어때요?", "데이너스 모임까지 {meetDays}일 남았어요.|도입부부터 볼까요?"] },
  3: { greet_0: ["주간보고라면 요약 한 줄부터 시작해 봐요.", "데이너스 모임까지 {meetDays}일 남았네요.|첫 장을 소리 내 읽어 봐요."] },
  5: {
    greet_0: ["주간보고라면 결론부터 들려줘.", "데이너스 첫 모임, {meetDays}일 남았어.|첫 장만 같이 보자."],
    before_question: ["교수님 모드 들어간다.|질문."],
  },
};

/** 가까운 실제 발표 연습 소재 — 그날 전 1–7일에만 {meetDays} 가 채워진다 (지나면 그 줄은 안 나온다 · {dday} 기준 발표일과 다르다) */
export const MEETUP_DATE = "2026-12-20";
