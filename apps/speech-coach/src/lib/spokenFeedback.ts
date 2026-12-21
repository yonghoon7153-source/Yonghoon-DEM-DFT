import { fmt } from "./score.ts";
import { PACE, paceState, type PaceRange } from "./pace.ts";

// 분석표의 단위와 설명체 지시문을 그대로 읽지 않는다. 점수·판정·원본 팁은 바꾸지 않는다.
const speech: Record<string, [string, string, string, string]> = {
  "D-PACE": ["말 속도", "분당 ", "음절", "숫자를 말하기 전에 한 박자만 쉬어"],
  "D-FILLER": ["군말", "분당 ", "번", "말이 바로 안 떠오르면 잠깐 입을 닫고 쉬어"],
  "D-PAUSE": ["긴 멈춤", "3분에 ", "번", "막힐 때는 그 장의 핵심만 한 줄로 말해"],
  "D-VOLUME": ["목소리 크기", "", "데시벨", "맨 뒷줄까지 닿도록 또렷하게 말해"],
  "D-MONO": ["목소리 높이의 변화", "", "반음", "핵심 단어 하나만 살짝 높여"],
  "N-GAZE": ["카메라 쪽을 본 비율", "", "퍼센트", "첫 문장을 시작할 때 렌즈를 한 번 보고 말해"],
  "N-FRAME": ["얼굴이 화면에 잡힌 비율", "", "퍼센트", "카메라를 눈높이에 맞춰"],
  "C-KEYWORD": ["인식된 핵심어 비율", "", "퍼센트", "첫 문장에 핵심 단어를 하나 넣어"],
  "C-HOOK": ["첫 1분의 결론 신호", "", "개", "먼저 결론을 한 문장으로 말해"],
  "Q-LEN": ["답변 시간", "", "초", "결론부터 말하고 근거를 한 가지 덧붙여"],
  "Q-FILLER": ["답변 첫머리의 군말", "", "번", "질문을 받으면 잠깐 쉬고 결론부터 말해"],
};
export function spokenMetric(id: string, value: number, casual: boolean, goal: PaceRange = PACE) {
  const item = speech[id];
  if (!item) return null;
  const [title, prefix, unit, tip] = item;
  const action = id === "D-PACE" && paceState(value, goal) === "slow" ? "짧은 단어끼리는 한 호흡에 이어 말해" : tip;
  return {
    title,
    value: prefix + fmt(value).replace(/^-/, "마이너스 "),
    unit,
    fix: action + (casual ? " 볼까?" : " 볼까요?"),
    ...(id === "C-HOOK"
      ? {
          observation:
            (value > 0 ? "첫 1분 안에 결론을 알리는 표현이 들렸" : "첫 1분에는 결론 표현이 잘 안 잡혔") +
            (casual ? "어." : "어요."),
        }
      : {}),
  };
}
