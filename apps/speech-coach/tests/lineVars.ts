// 대사 시험이 함께 쓰는 값과 도구.
import { say, type DialogueCtx } from "../src/lib/dialogue.ts";
import type { Situation } from "../src/data/yongsuni.ts";

/** 모든 틀 변수의 보기 값. 여기 없는 변수를 쓴 줄은 후보에서 빠져 시험을 건너뛰므로 stageLines.test.ts 가 빠진 변수를 잡는다. */
export const LINE_VARS = {
  title: "말 속도", value: "분당 300", before: "분당 380", unit: "음절", fix: "숫자를 말하기 전에 한 박자만 쉬어 볼까요?",
  topic: "황화물 전해질", lastIssue: "말 속도", dday: 5, meetDays: 3, mission: "군말 줄이기", next: "시선 맞추기", done: "군말 줄이기",
  keyword: "운영 시간", role: "학회 리뷰어", qn: 3, stage: "신뢰", streak: 2,
};

/** 무작위로 고르는 say()를 '아직 안 쓴 줄 먼저' 규칙으로 돌려 그 상황의 줄을 빠짐없이 모은다. */
export function everyLine(sit: Situation, ctx: DialogueCtx) {
  const seen = new Map<string, NonNullable<ReturnType<typeof say>>>();
  for (;;) {
    const line = say(sit, { ...ctx, recent: [...seen.keys()] });
    if (!line || seen.has(line.key)) return seen;
    seen.set(line.key, line);
  }
}
