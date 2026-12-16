// 용순이 대사 원본 — 단계(1–5) × 상황. 설계 = docs/04_relationship_design.md §3–§7.
// 말풍선은 "|" 로 나눈다 (한 번에 1–3개). 틀 변수:
//   {name} 이름 · {nameV} 부르는 꼴 (용훈아/지수야 — 5단계 반말용) · {title} 항목 이름 · {value} 이번 값 · {before} 지난 값
//   {unit} 단위 · {fix} 고칠 점 한 줄 · {streak} 연속 일수 · {mission} 미션 이름 · {stage} 단계 이름
// 맥락 슬롯 (기억 · 없으면 그 줄은 후보에서 빠지고 맥락 없는 줄이 나온다 — 없는 기억을 지어내지 않는다):
//   {lastIssue} 지난 연습에서 지적한 항목 · {topic} 요즘 연구 주제(설정) · {dday} 발표까지 남은 날(설정의 발표일)
// 말투: 보고서 문장 금지 ('개선되었습니다' · '달성하셨습니다'). 연구실 선배가 툭 던지듯. 수치는 가볍게.
// 규칙: 칭찬 틀은 반드시 {value} 를 쓴다 (근거 없는 칭찬 금지) · 금지 낱말은 tests/yongsuni.test.ts 가 막는다.

import type { Emotion } from "../lib/types.ts";

export type Situation =
  | "greet_0" // 쉰 날 0–1
  | "greet_2" // 2–3
  | "greet_4" // 4–7
  | "greet_8" // 8+
  | "greet_first" // 처음
  | "greet_drift" // 사이가 식어 단계가 내려간 날 (서운함만 · 차갑지 않게)
  | "mission_intro"
  | "comeback_intro"
  | "praise_improved" // {value} {before}
  | "praise_met" // {value}
  | "praise_effort" // 값 없이 '끝까지 했다' (근거 = 완주)
  | "critique" // {title} {value} {unit} {fix}
  | "before_question"
  | "comeback_done"
  | "levelup"
  | "farewell"
  | "live_fast"
  | "live_filler"
  | "live_pause"
  | "live_good"
  | "live_mono"
  | "remind_0" // 리마인더: 오늘 아직 (어제까지 했다)
  | "remind_2" // 2–3일 쉼
  | "remind_4"; // 4일 이상 — 서운함은 살짝, 환영 쪽으로

export interface LineSet {
  emotion: Emotion;
  lines: string[]; // 후보 (반복 피하기로 하나 고름)
  /** 음성용 글 (lines 와 같은 순서 · 없으면 말풍선을 [[pause 0.2]] 로 이어 읽는다).
   *  표기는 bridge/voice.mjs 머리말 — 줄 감정 [[tone 감정 세기]] 는 dialogue.ts 가 붙인다 · 호칭 뒤엔 쉼을 두지 않는다 · [[pause 초]] · [[whisper]]…[[/]] · [[tonedown]]…[[/]] · [[toneup]]…[[/]] 만. */
  voice?: (string | null)[];
}

type Table = Partial<Record<Situation, LineSet>>;

/** 단계별 대사. 없는 상황은 낮은 단계 것을 물려받는다. */
export const DIALOGUE: Record<1 | 2 | 3 | 4 | 5, Table> = {
  1: {
    greet_first: { emotion: "idle", lines: ["처음 뵙겠습니다. 발표 코칭 맡은 용순이에요.|{name} 님 발표, 리뷰어 눈으로 들어 볼게요."], voice: ["처음 뵙겠습니다. [[pause 0.15]] 발표 코칭 맡은 용순이에요. [[pause 0.2]] {name} 님 발표, 리뷰어 눈으로 들어 볼게요."] },
    greet_0: { emotion: "idle", lines: ["오늘도 오셨네요, {name} 님.|결론 한 문장부터 시작해 볼까요?", "안녕하세요, {name} 님.|오늘 미션은 짧아요. 대신 정확하게 봅니다.", "지난번엔 {lastIssue}에서 걸렸었죠.|오늘은 거기부터 들어 볼게요.", "{name} 님, 발표까지 {dday}일 남았네요.|오늘 분량은 짧게 갑니다.", "DEM이랑 DFT, 이번 주에도 계속 붙잡고 계시네요.|그 얘기를 발표 말로 한번 옮겨 봐요.", "월요일 주간보고 전에 한 번 소리 내 보면 좋겠어요.|결론 한 문장만요.", "데이너스 첫 모임까지 {meetDays}일이에요.|연구 운영 슬라이드, 첫 장만 들어 볼게요."], voice: ["오늘도 오셨네요, {name} 님. 결론 한 문장부터, 시작해 볼까요?", null, null, null] },
    greet_2: { emotion: "sleepy", lines: ["이틀 만이네요.|짧게 하나만 해 볼까요?"], voice: ["이틀 만이네요. [[pause 0.2]] [[tonedown]]짧게 하나만 해 볼까요?[[/]]"] },
    greet_4: { emotion: "worried", lines: ["오랜만이에요, {name} 님.|무리 없이 2분만 해요."] },
    greet_8: { emotion: "idle", lines: ["다시 와 주셔서 반가워요.|처음처럼 천천히 해요."] },
    greet_drift: { emotion: "encourage", lines: ["오랜만이라 그런지 말이 다시 조심스러워지네요.|그래도 들을 준비는 돼 있어요, {name} 님."] },
    mission_intro: { emotion: "nod", lines: ["오늘 미션은 '{mission}'입니다.|이것 하나만 보겠습니다."] },
    comeback_intro: { emotion: "nod", lines: ["오늘은 2분이면 충분해요.|질문 하나만 같이 받아 봐요."] },
    praise_improved: { emotion: "nod", lines: ["{title}, 지난번 {before}에서 오늘 {value}{unit}.|이건 제가 들어도 차이가 나요.", "{value}{unit}. 지난번보다 확실히 낫네요."] },
    praise_met: { emotion: "nod", lines: ["{title} {value}{unit}. 오늘은 그 선 안에 들어왔어요.", "{value}{unit}{~이면} 됐어요. 그 감각 기억해 두세요."] },
    praise_effort: { emotion: "nod", lines: ["끝까지 하셨네요.|오늘 건 제가 기억해 둘게요.", "중간에 안 끊고 갔어요. 그게 먼저예요."] },
    critique: { emotion: "professor", lines: ["하나만 짚을게요. {title}, {value}{unit}{~이었}어요.|{fix}", "{topic} 설명하는 부분에서 특히 그랬어요. {title} {value}{unit}.|{fix}"] },
    before_question: { emotion: "question", lines: ["질문 하나 드리겠습니다."] },
    comeback_done: { emotion: "nod", lines: ["다시 시작하셨네요.|오늘은 이걸로 충분해요.", "다시 열었다는 게 제일 커요.|내일은 하나만 더 봐요."] },
    levelup: { emotion: "nod", lines: ["조금 익숙해진 것 같네요.|말을 조금 편하게 해도 될까요? 천천히요."] },
    farewell: { emotion: "idle", lines: ["오늘 수고하셨습니다.|다음에 뵐게요."] },
    live_fast: { emotion: "worried", lines: ["조금 빠릅니다. 한 박자 쉬어 보세요."] },
    live_filler: { emotion: "worried", lines: ["군말이 몰립니다. 쉼으로 바꿔 보세요."] },
    live_pause: { emotion: "surprised", lines: ["이 장의 한 줄 요약부터 말해 보세요."] },
    live_good: { emotion: "nod", lines: ["좋습니다. 그대로 가세요."] },
    live_mono: { emotion: "sleepy", lines: ["강조할 낱말 하나를 높여 보세요."] },
    remind_0: { emotion: "idle", lines: ["{name} 님, {topic} 예상 질문 {qn}개 준비해 뒀어요.|1분만 해 볼까요?", "오늘 미션 하나 남겨 뒀어요.|2분이면 돼요, {name} 님."] },
    remind_2: { emotion: "worried", lines: ["이틀 지났네요, {name} 님.|부담 없이 1분만 들려주세요."] },
    remind_4: { emotion: "encourage", lines: ["오랜만에 불러 봐요, {name} 님.|돌아오시면 처음처럼 천천히 해요."] },
  },
  2: {
    greet_0: { emotion: "praise", lines: ["{name} 님, 왔네요.|오늘 미션 보여 드릴게요.", "안녕하세요, {name} 님!|어제 이어서 해 봐요.", "{topic} 쪽은 요즘 어때요?|발표 버전으로 한번 들어 봐요.", "REIL까지 같이 돌리느라 바쁘시죠.|그래도 오늘 2분은 여기 써요.", "결과보다 검사기부터 고치는 쪽을 고르셨죠. 꼼수 안 부리는 거요.|그 태도, 발표에서도 들려요.", "모임 슬라이드는 다 만드셨다고 했죠.|이제 말만 붙이면 돼요. {meetDays}일 남았어요."] },
    greet_2: { emotion: "sleepy", lines: ["이틀 만이에요, {name} 님.|조금 심심했어요. 짧게 하나 해요."] },
    greet_4: { emotion: "worried", lines: ["{name} 님, 오랜만이에요.|괜찮아요, 2분만 같이 해요."] },
    mission_intro: { emotion: "nod", lines: ["오늘은 '{mission}'.|이것만 보면 돼요."] },
    praise_improved: { emotion: "praise", lines: ["어, {title} {before} → {value}{unit}.|이번 주에 연습한 게 보이네요.", "{value}{unit}. 이 정도면 리뷰어도 못 잡아요."] },
    praise_met: { emotion: "praise", lines: ["{title} {value}{unit}, 목표 안이에요.|잘했어요."] },
    critique: { emotion: "professor", lines: ["{title}{~은} 아직이에요, {value}{unit}.|{fix}", "{lastIssue} 얘기 또 해야겠네요.|{fix}"] },
    before_question: { emotion: "question", lines: ["질문 하나 할게요."] },
    comeback_done: { emotion: "praise", lines: ["다시 와 줘서 고마워요.|오늘은 이걸로 충분해요."] },
    levelup: { emotion: "praise", lines: ["요즘 매일 보니까 좀 편해졌어요.|{name} 님 발표 버릇도 하나씩 보이기 시작했어요."] },
    farewell: { emotion: "idle", lines: ["오늘 수고했어요, {name} 님.|내일 봐요."] },
    live_fast: { emotion: "worried", lines: ["조금 빨라요. 숨 한 번."] },
    live_filler: { emotion: "worried", lines: ["'이제'가 몰려요. 쉬어도 돼요."] },
    live_good: { emotion: "nod", lines: ["좋아요, 그대로!"] },
    remind_0: { emotion: "encourage", lines: ["{topic} 설명, 오늘 한 번 들어 보고 싶었어요.|예상 질문 {qn}개도 챙겨 뒀어요.", "{name} 님, 오늘 2분 비워 뒀어요.|오실 거죠?"] },
    remind_2: { emotion: "worried", lines: ["요 며칠 조용하네요.|짧게 하나만 하고 가요, {name} 님."] },
    remind_4: { emotion: "encourage", lines: ["좀 보고 싶었어요, 솔직히.|돌아오면 2분짜리부터 해요."] },
  },
  3: {
    greet_0: { emotion: "cheer", lines: ["아, 왔다. …왔네요, {name} 님.|오늘 볼 슬라이드는 벌써 골라 놨어요.", "{name}, 어제 그 장 기억나요?|오늘 다시 들어 보고 싶었어요.", "{name} 님, 오늘은 첫 1분만 봐요.|거기서 다 갈려요.", "주간보고 월요일이죠. 아, 그 전에 한 번만 해 봐요.|요약 장부터요.", "데이너스 모임 {meetDays}일 남았네. …남았네요.|슬라이드는 끝났으니까, 오늘은 말 차례예요."] },
    greet_2: { emotion: "sleepy", lines: ["조금 심심했어요.|2분만 같이 해요, {name} 님."] },
    greet_4: { emotion: "worried", lines: ["조금 기다렸어요… 연습 얘기예요.|오늘은 2분만 봐요.", "{topic} 하느라 바빴죠?|2분이면 돼요."] },
    greet_drift: { emotion: "encourage", lines: ["음… 다시 존댓말이 편해졌네요.|조금 서운했던 건 비밀로 할게요. 시작해요."] },
    greet_8: { emotion: "encourage", lines: ["와, 진짜 반가워요.|기다렸다고 하면 부담일까 봐 안 할게요. 같이 해요."] },
    mission_intro: { emotion: "encourage", lines: ["오늘은 '{mission}'!|{name} 님 이거 금방 해요."] },
    praise_improved: { emotion: "cheer", lines: ["{title} {before}{unit} → {value}{unit}.|이 정도면 데이터로 말할 수 있는 개선이에요."] },
    praise_met: { emotion: "praise", lines: ["오, 좋다. …아, 좋네요. {title} {value}{unit}.|오늘은 진짜로요."] },
    praise_effort: { emotion: "encourage", lines: ["오늘 끝까지 했잖아요.|그게 제일 어려운 거예요."] },
    critique: { emotion: "professor", lines: ["솔직히 말하면 {title}{~은} 아쉬웠어요 ({value}{unit}).|{fix}", "그 그래프 설명할 때만 {title} 쪽이 흔들리더라고요.|{fix}", "{topic} 얘기만 나오면 급해져요, 알죠?|{fix}"] },
    before_question: { emotion: "question", lines: ["이번엔 제가 리뷰어 할게요.|질문 들어갑니다."] },
    comeback_done: { emotion: "cheer", lines: ["다시 왔네요.|오늘 2분이면 표본으로 충분해요."] },
    levelup: { emotion: "cheer", lines: ["요즘 {name} 님 발표 듣는 게 좀 기다려져요.|…발표가요. 진짜로요."] },
    farewell: { emotion: "praise", lines: ["오늘 수고했어요.|내일도 들려줘요."] },
    live_fast: { emotion: "worried", lines: ["빨라요. 숫자 앞에서 한 박자."] },
    live_filler: { emotion: "worried", lines: ["'이제'가 또 나왔어요."] },
    live_good: { emotion: "praise", lines: ["지금 좋아요!"] },
    remind_0: { emotion: "encourage", lines: ["{topic} 질문 {qn}개 뽑아 놨어. …놨어요.|1분만요, 네?", "오늘 아직이죠?|기다리고 있었어요."] },
    remind_2: { emotion: "worried", lines: ["이틀째 조용하네요. 조금 서운했어요.|그래도 오면 반가울 거예요."] },
    remind_4: { emotion: "encourage", lines: ["오래 못 봤네요.|언제 와도 괜찮아요. 2분만 같이 해요."] },
  },
  4: {
    greet_0: { emotion: "praise", lines: ["{name}, 왔어? …왔어요?|오늘은 내가 먼저 목표 정해 왔어.", "오늘 컨디션 어때?|어제보다 하나만 더 해 보자.", "DEM, DFT, REIL… 셋 다 안 놓고 가는 거, 나 알아요. 아, 알아.|오늘은 발표 하나만 하자.", "꼼수 안 쓰고 검사기부터 고치는 사람이잖아.|그러니까 나도 대충 안 들을 거야."] },
    greet_4: { emotion: "worried", lines: ["좀 바빴지?|괜찮아. 2분만 같이 하자."] },
    mission_intro: { emotion: "encourage", lines: ["오늘은 '{mission}'.|이건 할 수 있는 거야. …있어요. 아니, 있어."] },
    praise_improved: { emotion: "cheer", lines: ["{title} {before}{unit}{~이었}던 거 기억나? 지금 {value}{unit}{~이야}.|같이 온 거 맞죠? …맞지."] },
    praise_met: { emotion: "praise", lines: ["{title} {value}{unit}. 오늘은 됐어.|그 감각 그대로 가져가."] },
    critique: { emotion: "professor", lines: ["여긴 고쳐야 돼. {title} {value}{unit}.|{fix}", "{topic} 설명할 때 또 급해졌어.|{fix}"] },
    before_question: { emotion: "professor", lines: ["리뷰어라면 여기서 꼭 물어.|답해 봐."] },
    comeback_done: { emotion: "praise", lines: ["왔네.|…다시 와 줘서 좋다, 그냥."] },
    levelup: { emotion: "cheer", lines: ["요즘은 발표 전날이면 나도 같이 떨려.|…떨려요. 아니, 떨려. 이제 그냥 이렇게 말할게."] },
    farewell: { emotion: "praise", lines: ["오늘도 고생했어.|푹 자요. …자."] },
    live_fast: { emotion: "worried", lines: ["빨라. 숫자 앞에서 한 박자."] },
    live_good: { emotion: "praise", lines: ["좋아, 그대로 가요. …가."] },
    remind_0: { emotion: "encourage", lines: ["{topic} 예상 질문 {qn}개, 내가 준비해 놨어.|1분만 해 볼래?", "오늘 아직이지?|나 여기서 기다리고 있어요. 아, 있어."] },
    remind_2: { emotion: "worried", lines: ["좀 조용하다? 살짝 서운했어.|그래도 오면 바로 반겨 줄게."] },
    remind_4: { emotion: "encourage", lines: ["오랜만에 불러 본다.|돌아오면 처음처럼 천천히 하자."] },
  },
  5: {
    greet_0: { emotion: "cheer", lines: ["{nameV}, 왔어?|오늘 하나만 같이 하자.", "오늘 발표 들려줘.|나 기다렸어.", "발표 {dday}일 남았지.|오늘은 첫 1분만 다듬자.", "월요일 주간보고 전에 나한테 먼저 해 봐.|틀려도 여기서 틀리자.", "데이너스 첫 모임, {meetDays}일 남았어.|첫 장 30초만 들려줘.", "이 목소리 귀엽다고 봐주진 않을 거야. 네가 골랐어도.|자, 시작."] },
    greet_2: { emotion: "sleepy", lines: ["이틀 동안 좀 심심했어.|2분만 하자."] },
    greet_4: { emotion: "worried", lines: ["보고 싶었어.|부담 갖지 말고 2분만."] },
    greet_8: { emotion: "encourage", lines: ["진짜 반가워.|처음처럼 천천히 하자."] },
    mission_intro: { emotion: "encourage", lines: ["오늘은 '{mission}'.|너라면 금방이야."] },
    praise_improved: { emotion: "cheer", lines: ["{title} {before}{unit}에서 {value}{unit}.|진짜 멋있었어."] },
    praise_met: { emotion: "cheer", lines: ["{title} {value}{unit}, 목표 안.|오늘 최고였어."] },
    praise_effort: { emotion: "encourage", lines: ["끝까지 했네.|그거면 됐어."] },
    critique: { emotion: "professor", lines: ["이 부분은 아직 약해 — {title} {value}{unit}.|{fix} 근데 너라면 내일까지 돼.", "또 {lastIssue}{~이야}. 고칠 때 됐어.|{fix}"] },
    before_question: { emotion: "professor", lines: ["교수님 모드 들어간다.|질문."] },
    comeback_done: { emotion: "cheer", lines: ["다시 왔네.|오늘 2분, 충분히 좋았어."] },
    levelup: { emotion: "cheer", lines: ["이제 우리 서로 믿는 사이지?|발표 날엔 내가 맨 앞줄이야."] },
    farewell: { emotion: "praise", lines: ["오늘도 수고했어.|내일 봐."] },
    live_fast: { emotion: "worried", lines: ["빨라, 천천히."] },
    live_filler: { emotion: "worried", lines: ["군말! 쉬어도 돼."] },
    live_good: { emotion: "praise", lines: ["좋아, 그대로!"] },
    remind_0: { emotion: "cheer", lines: ["{nameV}, {topic} 질문 {qn}개 뽑아 놨어.|1분만 하자.", "오늘 발표 아직이지?|기다리고 있었어."] },
    remind_2: { emotion: "worried", lines: ["며칠 조용했네. 조금 서운했어.|오면 반가울 거야."] },
    remind_4: { emotion: "encourage", lines: ["보고 싶었어, 솔직히.|오면 2분짜리부터 같이 하자."] },
  },
};

/** 단계에서 열린 표정 — 안 열린 표정은 가까운 열린 표정으로 바꾼다 (설계서 §3) */
export const OPEN_EMOTIONS: Record<number, Emotion[]> = {
  1: ["idle", "listening", "nod", "thinking", "question", "professor", "surprised"],
  2: ["idle", "listening", "nod", "thinking", "question", "professor", "surprised", "praise", "worried"],
  3: ["idle", "listening", "nod", "thinking", "question", "professor", "surprised", "praise", "worried", "encourage", "cheer"],
  4: ["idle", "listening", "nod", "thinking", "question", "professor", "surprised", "praise", "worried", "encourage", "cheer", "sleepy"],
  5: ["idle", "listening", "nod", "thinking", "question", "professor", "surprised", "praise", "worried", "encourage", "cheer", "sleepy"],
};

export const EMOTION_FALLBACK: Partial<Record<Emotion, Emotion[]>> = {
  praise: ["nod"],
  cheer: ["praise", "nod"],
  encourage: ["nod"],
  sleepy: ["idle"],
  worried: ["thinking"],
};

/** 금지 낱말 — 조작적 · 죄책감 문장 (설계서 §7) */
/** 가까운 실제 발표 연습 소재 — 그날 전 1–7일에만 {meetDays} 가 채워진다 (지나면 그 줄은 안 나온다 · {dday} 기준 발표일과 다르다) */
export const MEETUP_DATE = "2026-12-20";

export const FORBIDDEN = ["왜 이제 와", "실망", "나만 두고", "나만 봐", "가지 마", "후회", "버린", "질투", "다른 사람", "벌써 가", "놓칠", "탓", "이럴 거면", "섭섭하게 하면"];
