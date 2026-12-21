import type { AppData } from "./store.ts";
import type { Emotion } from "./types.ts";

export const BANMAL_EVENT = "evt_banmal_moment";
export const BIRTHDAY_EVENT = "evt_pi_day";
export type SpeechMode = "polite" | "ask" | "casual";
export type Opening = "question" | "conclusion";

type Preferences = Pick<AppData, "settings" | "flags" | "seenEvents">;

// 예전 기본값 true와 자동으로 열린 lines:banmal은 명시적인 허용이 아니다.
export function speechMode(d: Preferences): SpeechMode {
  if (!d.settings.banmal || d.flags.banmal_later) return "polite";
  if (d.flags.banmal_ok) return "casual";
  return d.seenEvents[BANMAL_EVENT] ? "polite" : "ask";
}

export function speechOptions(d: Preferences) {
  const banmal = speechMode(d) === "casual";
  return { banmal, allowVocative: banmal && !!d.settings.allowVocative };
}

export function changeSpeech(d: AppData, mode: SpeechMode): AppData {
  const ok = mode === "casual";
  return {
    ...d,
    settings: { ...d.settings, banmal: mode !== "polite", allowVocative: ok && !!d.settings.allowVocative },
    flags: { ...d.flags, banmal_ok: ok, banmal_later: mode === "polite" },
    habit: { ...d.habit, unlocked: d.habit.unlocked.filter((u) => u !== "lines:banmal") },
  };
}

// 기존 호감도 경계와 보상은 그대로 둔다. 연습 준비에서만 쓰는 한 줄.
type Beat = { phase: string; face: Emotion; polite: string; casual?: string };
export const OPENING_BEATS: Record<number, Beat> = {
  1: { phase: "낯가림", face: "listening", polite: "저… 첫 문장부터 들어 봐도 될까요?" },
  2: { phase: "익숙해짐", face: "nod", polite: "첫 줄, 오늘은 어떻게 열어 볼까요?" },
  3: { phase: "신뢰", face: "encourage", polite: "저도 첫 줄만 세 번 고쳐요. 같이 줄여 봐요." },
  4: { phase: "신뢰", face: "affectionate", polite: "첫 줄만 들으면 어떤 질문을 할지 떠올라요.", casual: "첫 줄부터 들려줘. 질문은 내가 맡을게." },
  5: { phase: "애정", face: "shy", polite: "첫 줄, 또 듣고 싶어요. …그 목소리가 좋아서요.", casual: "첫 줄, 또 들려줄래? …나, 그 목소리 좋아하거든." },
};

export function openingCue(d: AppData, level: number, choice?: Opening): { text: string; emotion: Emotion } {
  const beat = OPENING_BEATS[level] ?? OPENING_BEATS[1];
  const casual = level >= 4 && speechOptions(d).banmal;
  if (choice === "question") return { emotion: "listening", text: casual ? "좋아. 질문 뒤에 한 박자 쉬어 보자." : "좋아요. 질문 뒤에 한 박자 쉬어 볼까요?" };
  if (choice === "conclusion") return { emotion: "nod", text: casual ? "좋아. 결론이 먼저 들리는지 볼게." : "좋아요. 결론이 먼저 들리는지 볼게요." };
  const memory = d.settings.rememberPractice === false ? undefined : d.openingMemory;
  if (level >= 2 && memory && memory.sessionId === d.sessions[d.sessions.length - 1]?.id &&
      (memory.kind === "question" || memory.kind === "conclusion")) {
    const how = memory.kind === "question" ? "질문으로" : "결론부터";
    return { emotion: "listening", text: `지난번처럼 ${how} 시작해 ${casual ? "볼까?" : "볼까요?"}` };
  }
  return { text: casual && beat.casual ? beat.casual : beat.polite, emotion: beat.face };
}

// A reviewer listens for the claim and evidence. Respect the existing speech consent.
export function reviewerCue(d: AppData, level: number, choice?: Opening): {text:string; emotion:Emotion} {
  const casual=level>=4 && speechOptions(d).banmal;
  if(choice==="question")return {emotion:"question", text:casual?"첫 질문이 연구의 핵심과 어떻게 이어질까?":"첫 질문이 연구의 핵심과 어떻게 이어질까요?"};
  if(choice==="conclusion")return {emotion:"thinking", text:casual?"그 결론을 뒷받침하는 근거에 집중해 볼게.":"그 결론을 뒷받침하는 근거에 집중해 볼게요."};
  return {emotion:"professor",text:casual?"기존 연구와 다른 점을 한 문장으로 들려줘.":"기존 연구와 다른 점을 한 문장으로 들려주세요."};
}
