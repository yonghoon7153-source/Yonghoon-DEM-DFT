// 용순이 대사 원본 — 단계(1–5) × 상황. 설계 = docs/04_relationship_design.md §3–§7.
// 말풍선은 "|" 로 나눈다 (한 번에 1–3개). 틀 변수:
//   {name} 이름 · {nameV} 부르는 꼴 (용훈아/지수야 — 5단계 반말용) · {title} 항목 이름 · {value} 이번 값 · {before} 지난 값
//   {unit} 단위 · {fix} 고칠 점 한 줄 · {streak} 연속 일수 · {mission} 미션 이름 · {stage} 단계 이름
// 맥락 슬롯 (기억 · 없으면 그 줄은 후보에서 빠지고 맥락 없는 줄이 나온다 — 없는 기억을 지어내지 않는다):
//   {keyword} 아직 안 나온 내 핵심어 (연습 화면에서만 · 음성 서버로 보내지 않는다)
//   {lastIssue} 지난 연습에서 지적한 항목 · {topic} 요즘 연구 주제(설정) · {dday} 발표까지 남은 날(설정의 발표일)
// 말투: 보고서 문장 금지 ('개선되었습니다' · '달성하셨습니다'). 연구실 선배가 툭 던지듯. 수치는 가볍게.
// 규칙: 칭찬 틀은 반드시 {value} 를 쓴다 (근거 없는 칭찬 금지) · 금지 낱말은 tests/core.test.ts 가 막는다.

import type { Emotion } from "../lib/types.ts";
import { onPages } from "../lib/deployment.ts";
import { PERSONAL_LINES } from "./personal.ts";

export type Situation =
  | "greet_0" // 쉰 날 0–1
  | "greet_2" // 2–3
  | "greet_4" // 4–7
  | "greet_8" // 8+
  | "greet_first" // 처음
  | "greet_drift" // 사이가 식어 단계가 내려간 날 (지적하지 않는다)
  | "mission_intro"
  | "comeback_intro"
  | "praise_improved" // {value} {before}
  | "praise_met" // {value}
  | "praise_effort" // 값 없이 '끝까지 했다' (근거 = 완주)
  | "critique" // {title} {value} {unit} {fix}
  | "before_question"
  | "comeback_done"
  | "done_today" // 오늘 연습을 마친 뒤의 홈. {done} 이룬 미션 · {next} 내일 미션 · {streak} 이틀 이상 이어졌을 때만
  | "levelup"
  | "farewell"
  | "live_fast"
  | "live_filler"
  | "live_pause"
  | "live_good"
  | "live_mono"
  | "live_keyword" // {keyword} 아직 안 나온 내 핵심어
  | "live_close" // 끝날 시간
  | "remind_0" // 리마인더: 오늘 아직 (어제까지 했다)
  | "remind_2" // 2–3일 쉼
  | "remind_4"; // 4일 이상 — 재개 시점은 스스로 정한다

export interface LineSet {
  emotion: Emotion;
  lines: string[]; // 후보 (반복 피하기로 하나 고름)
  /** 음성용 글 (lines 와 같은 순서 · 없으면 말풍선을 [[pause 0.2]] 로 이어 읽는다).
   *  표기는 server/speech.mjs — 줄 감정 [[tone 감정 세기]] 는 dialogue.ts 가 붙인다 · 호칭 뒤엔 쉼을 두지 않는다 · [[pause 초]] · [[whisper]]…[[/]] · [[tonedown]]…[[/]] · [[toneup]]…[[/]] 만. */
  voice?: (string | null)[];
}

type Table = Partial<Record<Situation, LineSet>>;

type Dialogue = Record<1 | 2 | 3 | 4 | 5, Table>;

/** 누구에게나 쓰는 단계별 대사. 없는 상황은 낮은 단계 것을 물려받는다. */
export const COMMON_DIALOGUE: Dialogue = {
  1: {
    greet_first: { emotion: "idle", lines: ["안녕하세요, 발표 코치 용순이예요.|{name} 님, 제가 첫 청중이 될게요.", "반가워요, 용순이예요.|첫 문장부터 편하게 들려주세요."] },
    greet_0: { emotion: "idle", lines: ["{name} 님, 결론 한 문장부터 시작해 볼까요?", "안녕하세요. 오늘은 한 가지만 같이 봐요.", "지난번엔 {lastIssue}{~을} 짚었죠.|오늘은 거기부터 들어 볼게요.", "발표까지 {dday}일 남았네요.|첫 문장부터 맞춰 볼까요?", "{topic} 이야기, 첫 줄은 어떻게 여실 건가요?"] },
    greet_2: { emotion: "listening", lines: ["반가워요. 오늘은 한 줄부터 해 볼까요?"] },
    greet_4: { emotion: "worried", lines: ["{name} 님, 오랜만이에요.|무리 없이 2분만 해요."] },
    greet_8: { emotion: "idle", lines: ["다시 와 주셔서 반가워요.|처음처럼 천천히 해요."] },
    greet_drift: { emotion: "encourage", lines: ["{name} 님, 오늘은 첫 줄부터 천천히 들어 볼게요."] },
    mission_intro: { emotion: "nod", lines: ["오늘은 ‘{mission}’부터 해 볼까요?|제가 옆에서 듣고 있을게요.", "오늘 볼 건 ‘{mission}’ 하나예요.|나머지는 신경 쓰지 않으셔도 돼요.", "‘{mission}’, 오늘은 이것만 들을게요.|준비되면 시작하세요."] },
    comeback_intro: { emotion: "nod", lines: ["오늘은 2분이면 충분해요.|질문 하나만 같이 받아 봐요."] },
    praise_improved: { emotion: "nod", lines: ["{before}{unit}에서 {value}{unit}{~으로} 바뀌었어요.|{title}, 지난번보다 목표에 가까워요.", "{title}{~이} 지난번엔 {before}{unit}, 오늘은 {value}{unit}{~이에요}.|목표에 더 가까워졌네요.", "{title}{~은} {value}{unit}{~이에요}.|지난번보다 목표에 가까워졌어요."] },
    praise_met: { emotion: "nod", lines: ["{title}{~은} {value}{unit}{~이에요}.|목표에 딱 맞았어요.", "{title}{~은} {value}{unit}{~이에요}.|방금 그 느낌을 기억해 두세요.", "{title} {value}{unit}, 목표 안에 들어왔어요.|다음에도 이만큼이면 충분해요."] },
    praise_effort: { emotion: "nod", lines: ["끝까지 잘 들었어요.|한 번 같이 돌아볼까요?", "수고하셨어요.|가장 편하게 말한 부분이 어디였어요?", "오늘 연습, 처음부터 끝까지 들었어요.|잠깐 숨 돌리고 같이 봐요."] },
    critique: { emotion: "professor", lines: ["하나만 짚을게요. {title}, {value}{unit}{~이었}어요.|{fix}", "{title}{~은} {value}{unit}{~이에요}.|{fix}", "한 가지만 말씀드릴게요. {title}{~이} {value}{unit}{~이었}어요.|{fix}"] },
    before_question: { emotion: "question", lines: ["질문 하나 드리겠습니다.", "하나 여쭤봐도 될까요?", "여기서 질문 하나 드릴게요."] },
    comeback_done: { emotion: "nod", lines: ["다시 시작하셨네요.|오늘은 이걸로 충분해요.", "다시 열었다는 게 제일 커요.|내일은 하나만 더 봐요."] },
    done_today: { emotion: "nod", lines: ["오늘 연습, 잘 들었어요.|여기까지만 해도 충분해요.", "오늘 몫은 끝났어요.|내일은 ‘{next}’ 차례예요.", "‘{done}’ 목표까지 해내셨어요.|오늘은 편히 쉬세요.", "{streak}일 연속으로 들었어요.|목소리가 조금씩 귀에 익어요."] },
    levelup: { emotion: "nod", lines: ["저도 조금 편해졌어요.|이제 질문을 하나 드려 볼까요?"] },
    farewell: { emotion: "idle", lines: ["오늘 수고하셨습니다.|다음에 뵐게요."] },
    live_fast: { emotion: "listening", lines: ["한 박자만.", "조금만 천천히.", "숨 한 번 쉬고요."] },
    live_filler: { emotion: "nod", lines: ["군말 대신 쉼.", "‘음’ 대신 한 박자.", "잠깐 쉬어도 돼요."] },
    live_pause: { emotion: "encourage", lines: ["한 단어부터.", "천천히 이어 가요.", "핵심만 한 줄로."] },
    live_good: { emotion: "proud", lines: ["좋아요, 그대로.", "지금 속도 좋아요.", "듣기 편해요."] },
    live_keyword: { emotion: "thinking", lines: ["‘{keyword}’도 넣어 봐요.", "‘{keyword}’ 차례예요.", "‘{keyword}’ 아직이에요."] },
    live_close: { emotion: "nod", lines: ["마지막 한 문장.", "결론으로 모아요.", "정리할 시간이에요."] },
    live_mono: { emotion: "sleepy", lines: ["핵심어에 힘을."] },
    remind_0: { emotion: "idle", lines: ["{topic} 예상 질문 {qn}개를 준비했어요.|하나만 골라 볼까요?", "편한 시간에 첫 문장만 읽어 볼까요?"] },
    remind_2: { emotion: "idle", lines: ["잠깐 여유가 나면 결론만 말해 볼까요?"] },
    remind_4: { emotion: "idle", lines: ["다시 시작할 땐 첫 줄만으로도 충분해요."] },
  },
  2: {
    greet_0: { emotion: "praise", lines: ["오늘은 어떤 부분을 들어 볼까요?", "첫 문장, 소리 내서 맞춰 봐요.", "{topic} 이야기, 한 문장으로 시작해 볼까요?"] },
    greet_2: { emotion: "listening", lines: ["반가워요. 오늘은 가볍게 한 줄 어때요?"] },
    greet_4: { emotion: "worried", lines: ["{name} 님, 오랜만이에요.|괜찮아요, 2분만 같이 해요."] },
    mission_intro: { emotion: "nod", lines: ["오늘은 '{mission}'.|이것만 보면 돼요.", "‘{mission}’ 하나만 챙겨 봐요.|다른 건 제가 적어 둘게요.", "오늘 숙제는 ‘{mission}’ 하나예요.|가볍게 한 번 해 봐요."] },
    praise_improved: { emotion: "praise", lines: ["어, {title}{~이} 달라졌어요.|지난번엔 {before}{unit}, 이번엔 {value}{unit}{~이에요}.", "{title}{~은} 이번에 {value}{unit}{~이에요}.|지난번보다 목표에 가까워졌어요.", "{title}, 지난번 {before}{unit}{~이었}는데 오늘은 {value}{unit}{~이에요}.|한 걸음 왔어요."] },
    praise_met: { emotion: "praise", lines: ["{title} {value}{unit}, 목표 안이에요.|잘했어요.", "오늘 {title}{~은} {value}{unit}{~이에요}.|목표에 맞았어요. 그대로 가요.", "목표 안이에요. {title} {value}{unit}.|방금 한 대로만 하면 돼요."] },
    praise_effort: { emotion: "praise", lines: ["수고했어요. 잘 들었어요.|천천히 같이 돌아봐요.", "오늘 발표도 잘 들었어요.|어디부터 다시 볼까요?", "마지막까지 들었어요.|한 군데만 골라서 다시 해 봐도 좋아요."] },
    critique: { emotion: "professor", lines: ["{title}{~은} {value}{unit}{~이었}어요.|{fix}", "하나만 더 볼까요? {title}{~은} {value}{unit}{~이에요}.|{fix}", "{title}{~은} {value}{unit}{~으로} 나왔어요.|{fix}"] },
    before_question: { emotion: "question", lines: ["질문 하나 할게요.", "하나만 물어볼게요.", "여기서 잠깐, 질문이요."] },
    live_fast: { emotion: "listening", lines: ["한 박자만.", "천천히 가도 돼요.", "쉼표 하나 넣어요."] },
    live_filler: { emotion: "nod", lines: ["군말 대신 쉼.", "‘어’ 대신 한 박자.", "조용해도 괜찮아요."] },
    live_pause: { emotion: "encourage", lines: ["한 단어부터.", "기다릴게요, 천천히.", "떠오르는 말부터."] },
    live_good: { emotion: "proud", lines: ["좋아요, 그대로.", "이 흐름 좋아요.", "귀에 잘 들어와요."] },
    live_keyword: { emotion: "thinking", lines: ["‘{keyword}’도 꺼내요.", "‘{keyword}’ 한 번만요.", "‘{keyword}’ 이야기도요."] },
    live_close: { emotion: "nod", lines: ["마지막 한 문장.", "이제 마무리해요.", "결론 한 줄이면 돼요."] },
    comeback_done: { emotion: "praise", lines: ["다시 와 줘서 고마워요.|오늘은 이걸로 충분해요."] },
    done_today: { emotion: "praise", lines: ["오늘 연습 끝났어요. 수고했어요.|이제 따뜻한 거 한 잔 마셔요.", "내일은 ‘{next}’ 해 볼 거예요.|오늘은 여기서 덮어도 돼요.", "오늘 ‘{done}’ 목표 채웠어요.|그 느낌만 기억해 두세요.", "벌써 {streak}일째예요.|꾸준한 건 따로 칭찬할게요."] },
    levelup: { emotion: "praise", lines: ["첫 문장을 같이 다듬는 일이 조금 익숙해졌어요."] },
    farewell: { emotion: "idle", lines: ["{name} 님, 오늘 수고했어요.|내일 봐요."] },
    remind_0: { emotion: "encourage", lines: ["{topic} 예상 질문이 {qn}개예요.|한 개만 같이 볼까요?", "시간 괜찮을 때 첫 줄부터 해 볼까요?"] },
    remind_2: { emotion: "encourage", lines: ["짧게 해도 괜찮아요. 결론 한 줄 어때요?"] },
    remind_4: { emotion: "encourage", lines: ["편할 때 다시 시작해요. 질문은 제가 맡을게요."] },
  },
  3: {
    greet_0: { emotion: "cheer", lines: ["저도 발표 전에는 첫 줄을 세 번쯤 고쳐요.", "오늘은 제가 먼저 질문을 골라 볼까요?", "지난번에 짚은 {lastIssue}, 오늘은 같이 확인해 봐요."] },
    greet_2: { emotion: "listening", lines: ["저도 옆에서 들을게요. 편하게 시작해요."] },
    greet_4: { emotion: "worried", lines: ["반가워요. 오늘은 첫 줄만 해도 좋아요."] },
    greet_drift: { emotion: "encourage", lines: ["첫 문장부터 천천히 맞춰 봐요.|저도 준비됐어요."] },
    greet_8: { emotion: "encourage", lines: ["오랜만이에요. 천천히 호흡부터 맞춰 볼까요?"] },
    mission_intro: { emotion: "encourage", lines: ["오늘은 ‘{mission}’.|제가 옆에서 같이 확인할게요.", "저도 ‘{mission}’ 연습할 땐 세 번은 해요.|오늘 한 번만 같이 해요.", "‘{mission}’ 하나만 들을게요.|끝나면 같이 돌아봐요."] },
    praise_improved: { emotion: "cheer", lines: ["{title}{~이} 지난번엔 {before}{unit}, 이번엔 {value}{unit}{~이에요}.|같이 짚었던 부분이 나아졌어요.", "지난번 {title} {before}{unit}, 기억나요?|오늘은 {value}{unit}{~이에요}. 목표에 더 가까워요.", "{title}{~이} {value}{unit}{~으로} 바뀌었어요.|지난번은 {before}{unit}{~이었}어요. 저는 더 오래 걸렸어요."] },
    praise_met: { emotion: "praise", lines: ["{title} {value}{unit}.|방금 그 정도면 목표에 딱 맞아요.", "{title}{~이} {value}{unit}, 목표에 맞았어요.|저는 이거 세 번은 다시 했는데요.", "{title}{~은} {value}{unit}{~이에요}. 목표 안이에요.|이 감각, 실전에서도 꺼내 써요."] },
    praise_effort: { emotion: "encourage", lines: ["오늘도 끝까지 해내셨네요.|끝까지 말하는 게 참 어렵잖아요.", "끝까지 들었어요. 저도 끝맺는 게 제일 어려워요.|같이 돌아봐요.", "오늘 이야기 잘 들었어요.|저라면 첫 줄부터 다시 들어 볼 것 같아요."] },
    critique: { emotion: "professor", lines: ["{title}{~은} {value}{unit}{~이에요}.|{fix}", "이번엔 {title} 한 가지만 볼게요. {value}{unit}.|{fix}", "저도 자주 걸리는 데예요. {title} {value}{unit}.|{fix}"] },
    before_question: { emotion: "question", lines: ["이번엔 제가 {role} 할게요.|질문 들어갑니다.", "이건 제가 물어볼게요.|편하게 답해 주세요.", "제가 {role}{~이라}면 이걸 묻겠어요."] },
    live_fast: { emotion: "listening", lines: ["한 박자만.", "저도 급해지면 쉬어요.", "문장 끝에서 쉬어요."] },
    live_filler: { emotion: "nod", lines: ["군말 대신 쉼.", "쉼이 더 또렷해요.", "저도 ‘음’ 참는 중."] },
    live_pause: { emotion: "encourage", lines: ["한 단어부터.", "저도 자주 막혀요.", "요약 한 줄이면 돼요."] },
    live_good: { emotion: "proud", lines: ["좋아요, 그대로.", "방금 속도 좋았어요.", "이 속도 기억해요."] },
    live_keyword: { emotion: "thinking", lines: ["‘{keyword}’ 한 줄 더.", "‘{keyword}’도 들려줘요.", "‘{keyword}’ 궁금해요."] },
    live_close: { emotion: "nod", lines: ["마지막 한 문장.", "꼭 남길 말은요?", "결론으로 돌아가요."] },
    comeback_done: { emotion: "cheer", lines: ["다시 시작하셨네요.|오늘 해 본 만큼만 같이 돌아봐요."] },
    done_today: { emotion: "praise", lines: ["오늘은 끝까지 했으니 저도 노트 덮을게요.|푹 쉬어요.", "내일은 ‘{next}’ 차례예요.|저도 그건 아직 어려워요.", "‘{done}’ 목표, 오늘 채웠네요.|저는 그거 한참 걸렸는데.", "{streak}일째 같이 하고 있네요.|덕분에 저도 첫 줄을 더 고쳤어요."] },
    levelup: { emotion: "cheer", lines: ["요즘 {name} 님 발표 듣는 게 좀 기다려져요.|…발표가요. 진짜로요."] },
    farewell: { emotion: "praise", lines: ["오늘 수고했어요.|내일도 들려줘요."] },
    remind_0: { emotion: "encourage", lines: ["{topic} 질문 {qn}개를 골랐어요.|편할 때 하나만 볼까요?", "오늘은 첫 줄만 다듬어도 좋아요."] },
    remind_2: { emotion: "encourage", lines: ["짧게 연습한다면 첫 장부터 같이 봐요."] },
    remind_4: { emotion: "encourage", lines: ["첫 줄이 어렵다면 핵심어부터 꺼내 봐요."] },
  },
  4: {
    greet_0: { emotion: "praise", lines: ["첫 문장 어떻게 시작할래?", "오늘 컨디션 어때?|한 가지만 같이 보자.", "{topic} 설명부터 해 볼까?"] },
    greet_4: { emotion: "worried", lines: ["오랜만이야. 편한 데부터 시작하자."] },
    mission_intro: { emotion: "encourage", lines: ["오늘은 ‘{mission}’.|이거 하나만 같이 보자.", "‘{mission}’부터 해 볼까?|질문은 내가 맡을게.", "오늘은 ‘{mission}’만 들을게.|편하게 해."] },
    praise_improved: { emotion: "cheer", lines: ["{title}, 지난번엔 {before}{unit}{~이었}지? 지금은 {value}{unit}{~이야}.|조금씩 달라지는 게 들려.", "{title} {value}{unit}.|지난번 {before}{unit}보다 목표에 가까워졌어.", "{before}{unit}에서 {value}{unit}{~으로} 바뀌었네.|{title}, 이 방향이면 돼."] },
    praise_met: { emotion: "praise", lines: ["{title} {value}{unit}. 목표에 딱 맞네.|그 감각 그대로 가자.", "{title} {value}{unit}, 목표 안이야.|오늘은 짚을 게 하나 줄었네.", "{title}{~은} {value}{unit}{~이야}. 이만하면 됐어.|다음 걸로 넘어가도 되겠다."] },
    praise_effort: { emotion: "encourage", lines: ["끝까지 잘 들었어.|같이 한 번 돌아볼까?", "마지막 문장까지 다 들었어.|어디가 제일 마음에 들어?", "수고했어.|한 군데만 같이 다시 볼까?"] },
    critique: { emotion: "professor", lines: ["여기 하나만 다듬자. {title}{~은} {value}{unit}{~이야}.|{fix}", "{title} {value}{unit}. 이건 그냥 못 넘어가겠다.|{fix}", "{title}{~이} {value}{unit}{~이었}어.|{fix}"] },
    before_question: { emotion: "professor", lines: ["{role}{~이라}면 여기서 꼭 물어.|답해 봐.", "지금부터 난 {role}{~이야}.|천천히 답해도 돼.", "{role} 입장에서 하나 물을게.|편하게 답해 봐."] },
    live_fast: { emotion: "listening", lines: ["한 박자만.", "천천히 해도 돼.", "숨 한 번 쉬자."] },
    live_filler: { emotion: "nod", lines: ["군말 대신 쉼.", "‘음’ 말고 쉼표.", "조용해도 괜찮아."] },
    live_pause: { emotion: "encourage", lines: ["한 단어부터.", "괜찮아, 천천히.", "핵심만 말해 봐."] },
    live_good: { emotion: "proud", lines: ["좋아, 그대로.", "지금 속도 좋아.", "듣기 편해."] },
    live_keyword: { emotion: "thinking", lines: ["‘{keyword}’도 말해 줘.", "‘{keyword}’ 한 줄만.", "‘{keyword}’ 남았어."] },
    live_close: { emotion: "nod", lines: ["마지막 한 문장.", "결론으로 가자.", "이제 마무리하자."] },
    comeback_done: { emotion: "praise", lines: ["왔네.|…다시 와 줘서 좋다, 그냥."] },
    done_today: { emotion: "praise", lines: ["오늘 연습 끝.|이제 좀 쉬자.", "내일은 ‘{next}’ 해 보자.|오늘은 여기까지 해도 돼.", "‘{done}’ 목표 채웠네.|오늘은 그걸로 충분해.", "{streak}일째네.|나도 덩달아 부지런해졌어."] },
    levelup: { emotion: "cheer", lines: ["발표 준비할 땐 나도 조금 떨려.|같이 첫 줄부터 보자."] },
    farewell: { emotion: "praise", lines: ["오늘도 고생했어.|이제 좀 쉬어도 돼."] },
    remind_0: { emotion: "encourage", lines: ["{topic} 예상 질문 {qn}개를 골랐어.|하나만 같이 볼까?", "편할 때 첫 문장만 맞춰 보자."] },
    remind_2: { emotion: "encourage", lines: ["다시 연습하고 싶을 땐 한 줄부터 해 보자."] },
    remind_4: { emotion: "encourage", lines: ["오늘은 부담 없이 핵심어 하나만 떠올려 봐."] },
  },
  5: {
    greet_0: { emotion: "cheer", lines: ["{nameV}, 오늘 하나만 같이 하자.", "오늘은 첫 줄이 궁금해.", "발표까지 {dday}일 남았지.|첫 1분만 다듬자."] },
    greet_2: { emotion: "listening", lines: ["다시 들으니 좋다. 한 줄부터 시작할까?"] },
    greet_4: { emotion: "worried", lines: ["다시 들으니 반가워.|오늘은 어디부터 해 볼까?"] },
    greet_8: { emotion: "encourage", lines: ["진짜 반가워.|처음처럼 천천히 하자."] },
    mission_intro: { emotion: "encourage", lines: ["오늘은 '{mission}'.|너라면 금방이야.", "오늘은 ‘{mission}’ 차례야.|나 지금 창가 자리 잡았어.", "오늘 볼 건 ‘{mission}’ 하나.|끝까지 듣고 있을게."] },
    praise_improved: { emotion: "cheer", lines: ["{title}{~이} {before}{unit}에서 {value}{unit}{~으로} 바뀌었어.|목표에 더 가까워졌네.", "{title}, 지난번 {before}{unit}{~이었}잖아.|오늘은 {value}{unit}{~이야}. 목표에 가까워졌어.", "오늘 {title} {value}{unit}{~이야}.|지난번 {before}{unit}보다 목표에 가까워. 나까지 기분 좋네."] },
    praise_met: { emotion: "cheer", lines: ["{title}{~은} {value}{unit}{~이야}.|아까 그 느낌이 딱 좋아.", "{title} {value}{unit}, 목표 안이야.|듣는 나도 편했어.", "{title}{~은} {value}{unit}{~이야}. 목표 맞췄네.|이건 이제 네 거야."] },
    praise_effort: { emotion: "encourage", lines: ["끝까지 잘 들었어.|이제 잠깐 숨 돌리자.", "오늘도 끝까지 들었어.|나한테 먼저 들려줘서 고마워.", "수고했어. 잘 들었어.|물 한 모금 마시고 같이 보자."] },
    critique: { emotion: "professor", lines: ["하나만 더 볼까? {title}{~은} {value}{unit}{~이야}.|{fix}", "솔직하게 말할게. {title} {value}{unit}{~이야}.|{fix}", "{title}{~이} {value}{unit}{~이었}어. 이것만 같이 보자.|{fix}"] },
    before_question: { emotion: "professor", lines: ["질문은 내가 할게.|생각나는 것부터 답해 봐.", "나 잠깐 {role} 할게.|끝까지 듣고 있을게.", "{role}{~이라}면 뭘 물을지 골라 뒀어.|편하게 답해 줘."] },
    live_fast: { emotion: "listening", lines: ["한 박자만.", "급할 거 없어.", "천천히, 듣고 있어."] },
    live_filler: { emotion: "nod", lines: ["군말 대신 쉼.", "말 없어도 괜찮아.", "잠깐 멈춰도 돼."] },
    live_pause: { emotion: "encourage", lines: ["한 단어부터.", "듣고 있어, 천천히.", "생각나는 것부터."] },
    live_good: { emotion: "proud", lines: ["좋아, 그대로.", "이 속도 좋다.", "나 지금 집중했어."] },
    live_keyword: { emotion: "thinking", lines: ["‘{keyword}’도 들려줘.", "‘{keyword}’ 기다리는 중.", "‘{keyword}’ 아직 남았어."] },
    live_close: { emotion: "nod", lines: ["마지막 한 문장.", "결론 들려줘.", "꼭 남길 말은?"] },
    comeback_done: { emotion: "cheer", lines: ["다시 시작했네.|오늘은 여기까지 해도 좋아."] },
    done_today: { emotion: "affectionate", lines: ["오늘 목소리 잘 들었어.|이제 푹 쉬어.", "내일은 ‘{next}’ 차례야.|오늘은 나랑 여기까지.", "‘{done}’ 목표까지 했네.|방금 조금 뿌듯했어.", "벌써 {streak}일째야.|사과파이 하나 먹어도 되는 날이네."] },
    levelup: { emotion: "cheer", lines: ["아까 그 첫 줄 한 번 더 듣고 싶어.|…그냥, 목소리가 좋아서."] },
    farewell: { emotion: "praise", lines: ["오늘도 수고했어.|내일 봐."] },
    remind_0: { emotion: "encourage", lines: ["{topic} 예상 질문 {qn}개를 골랐어.|하나만 볼까?", "시간 괜찮으면 첫 줄만 들려줄래?"] },
    remind_2: { emotion: "encourage", lines: ["한 문장부터 가볍게 해 볼까?"] },
    remind_4: { emotion: "encourage", lines: ["여유가 생기면 그때 같이 연습하자."] },
  },
};

function withPersonal(common: Dialogue): Dialogue {
  const all = { ...common };
  for (const level of [1, 2, 3, 4, 5] as const)
    for (const [key, lines] of Object.entries(PERSONAL_LINES[level] ?? {})) {
      const sit = key as Situation;
      const set = all[level][sit];
      if (set) all[level] = { ...all[level], [sit]: { ...set, lines: [...set.lines, ...lines] } };
    }
  return all;
}

/** 앱이 쓰는 대사. 개인 판에서만 내 연구·모임 이야기를 더한다. */
export const DIALOGUE: Dialogue = onPages ? COMMON_DIALOGUE : withPersonal(COMMON_DIALOGUE);

// 말 놓기를 거절해도 관계는 똑같이 깊어진다. 존댓말의 문법은 3단계와 공유한다.
export const CLOSE_POLITE: Record<4 | 5, Table> = {
  4: {
    greet_0: {emotion:"affectionate",lines:["오늘 첫 줄은 제가 먼저 들어 봐도 될까요?", "저도 발표 전엔 좀 떨려요.|같이 첫 줄부터 볼까요?", "지난번에 짚은 {lastIssue}, 오늘도 같이 볼까요?"]},
    mission_intro: {emotion:"encourage",lines:["오늘은 ‘{mission}’.|제가 옆에서 듣고 있을게요.", "‘{mission}’부터 해 볼까요?|질문은 제가 맡을게요.", "오늘은 ‘{mission}’만 들을게요.|편하게 하세요."]},
    praise_effort: {emotion:"affectionate",lines:["끝까지 들었어요.|오늘은 어느 문장이 제일 마음에 드세요?", "수고하셨어요. 저랑 한 군데만 더 볼까요?", "마지막 문장까지 다 들었어요.|저랑 같이 돌아봐요."]},
    done_today: {emotion:"affectionate",lines:["오늘 연습 잘 들었어요.|이제 쉬셔도 돼요.", "내일은 ‘{next}’ 차례예요.|오늘은 여기까지 하고 쉬어요.", "‘{done}’ 목표 채우셨네요.|저도 같이 뿌듯했어요.", "{streak}일째예요.|저도 덩달아 부지런해졌어요."]},
    levelup: {emotion:"affectionate",lines:["이제 첫 줄을 들으면 어떤 질문을 드릴지 떠올라요."]},
  },
  5: {
    greet_0: {emotion:"shy",lines:["오늘도 첫 줄이 궁금해요.|…제가 그 목소리 좋아하잖아요.", "창가에 앉아서 라테 한 모금 마셨어요.|이제 들을 준비 됐어요.", "지난번에 짚은 {lastIssue}, 제가 기억하고 있어요."]},
    mission_intro: {emotion:"affectionate",lines:["오늘은 ‘{mission}’.|이번에도 제가 첫 청중이에요.", "오늘은 ‘{mission}’ 차례예요.|저 지금 창가에 앉았어요.", "오늘 볼 건 ‘{mission}’ 하나예요.|끝까지 듣고 있을게요."]},
    praise_effort: {emotion:"affectionate",lines:["끝까지 들었어요.|오늘도 저한테 먼저 들려주셔서 고마워요.", "수고하셨어요.|잠깐 쉬었다가 같이 들어 봐요.", "오늘도 끝까지 들었어요.|물 한 모금 드시고 같이 봐요."]},
    done_today: {emotion:"shy",lines:["오늘도 잘 들었어요.|…아직 귀에 남아 있어요.", "내일은 ‘{next}’ 차례예요.|오늘은 여기까지만 들을게요.", "‘{done}’ 목표까지 하셨네요.|방금 조금 뿌듯했어요.", "벌써 {streak}일째예요.|사과파이 하나 드셔도 되는 날이에요."]},
    levelup: {emotion:"shy",lines:["아까 그 첫 줄, 한 번만 더 들려주실래요?|…목소리가 좋아서요."]},
  },
};

// 인사 뒤에는 미션 카드 제목을 다시 읽는 대신 바로 해 볼 동작을 한마디로 제안한다.
export const MISSION_CUES: Record<string, string> = {
  "m-filler": "말이 안 떠오를 땐 잠깐 쉬어",
  "m-gaze": "첫마디는 카메라를 보면서 해",
  "m-pace": "숫자 앞에서 한 박자만 쉬어",
  "m-mono": "중요한 단어 하나만 살짝 높여",
  "m-hook": "첫 문장에 결론을 담아",
  "m-pause": "막히면 한 줄로 요약하고 넘어가",
  "m-qa": "질문 두 개에 답해",
  "m-qa-first": "질문을 듣고 한 박자 쉬었다가 답해",
  "m-comeback": "딱 2분만 같이 해",
};

/** 단계에서 열린 표정 — 안 열린 표정은 가까운 열린 표정으로 바꾼다 (설계서 §3) */
export const OPEN_EMOTIONS: Record<number, Emotion[]> = {
  1: ["idle", "listening", "nod", "thinking", "question", "professor", "surprised"],
  2: ["idle", "listening", "nod", "thinking", "question", "professor", "surprised", "praise", "worried"],
  3: ["idle", "listening", "nod", "thinking", "question", "professor", "surprised", "praise", "worried", "proud", "encourage", "cheer"],
  4: ["idle", "listening", "nod", "thinking", "question", "professor", "surprised", "praise", "worried", "proud", "encourage", "cheer", "sleepy", "affectionate"],
  5: ["idle", "listening", "nod", "thinking", "question", "professor", "surprised", "praise", "worried", "proud", "encourage", "cheer", "sleepy", "affectionate", "shy", "sulky"],
};

export const EMOTION_FALLBACK: Partial<Record<Emotion, Emotion[]>> = {
  proud: ["praise", "nod"],
  praise: ["nod"],
  cheer: ["praise", "nod"],
  encourage: ["nod"],
  sleepy: ["idle"],
  worried: ["thinking"],
  affectionate: ["encourage", "praise", "nod"],
  shy: ["affectionate", "praise", "nod"],
  sulky: ["thinking"],
};

/** 금지 낱말 — 조작적 · 죄책감 문장 (설계서 §7) */
export const FORBIDDEN = ["왜 이제 와", "실망", "나만 두고", "나만 봐", "가지 마", "후회", "버린", "질투", "다른 사람", "벌써 가", "놓칠", "탓", "이럴 거면", "섭섭하게 하면"];
