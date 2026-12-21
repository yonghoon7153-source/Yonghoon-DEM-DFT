import type { Mission } from "../lib/habit.ts";

// The mission id, time limit and scoring all come from pickMission. Only the short
// home wording lives here. Preparation still shows the complete instruction.
const homePractice: Record<string, [string, string]> = {
  "m-filler": ["군말 줄이기", "‘음’ 대신 한 박자 쉬어 보세요."],
  "m-gaze": ["시선 맞추기", "문장을 시작할 때 카메라를 봐요."],
  "m-pace": ["말속도 다듬기", "숫자를 말하기 전에 잠깐 쉬어 봐요."],
  "m-mono": ["핵심 단어 강조하기", "중요한 단어 하나만 천천히 말해요."],
  "m-hook": ["결론부터 말하기", "첫 1분에 가장 중요한 말을 꺼내 보세요."],
  "m-pause": ["막힘 없이 이어 말하기", "말이 막힐 땐 한 줄로 요약해 봐요."],
  "m-qa": ["질문 두 개에 답하기", "결론부터 말하고 근거와 한계를 덧붙여요."],
  "m-qa-first": ["답변 첫마디 연습하기", "질문을 듣고 한 박자 쉰 뒤 대답해 봐요."],
  "m-comeback": ["가볍게 다시 시작하기", "편하게 이야기하고 한 질문에만 답해요."],
};

export function practiceCopy(mission: Mission) {
  const [title, hint] = homePractice[mission.id] ?? [mission.title, mission.how];
  return { title, hint };
}
