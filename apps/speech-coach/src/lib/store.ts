// 기기 저장 (localStorage) — 서버로 보내지 않는다. 지우기 = 기록 화면 · 설정.

import { LIVE_SIZES, toOutfit, type Outfit } from "./mascotKeys.ts";
import { onPages } from "./deployment.ts";
import { PLACEHOLDER_NAME } from "./dialogue.ts";
import type { SessionRecord } from "./types.ts";
import { initialHabit, type HabitState } from "./habit.ts";
import { PACE } from "./pace.ts";
import { recheckRates } from "./score.ts";

export interface Settings {
  name: string;
  paceMin: number;
  paceMax: number;
  useStt: boolean;
  useCamera: boolean;
  sendFrames: boolean; // 심층 리뷰에 대표 프레임 보내기 (기본 꺼짐)
  engine: "codex" | "claude" | "mock" | "off";
  bridgeUrl: string; // 기본 = 같은 출처 /api (Vite 프록시)
  collectMoments?: boolean;
  skyToday?: { date: string; value: import("./events.ts").Sky };
  rememberPractice?: boolean; // 첫 문장 방식과 직전 지표를 대사에서 회상
  banmal: boolean; // 제안 허용 여부. 실제 동의는 flags.banmal_ok
  allowVocative?: boolean;
  clearedContext?: Partial<Record<"researchTopic" | "talkDate", boolean>>;
  reduceMotion: "system" | "on" | "off";
  fastTyping: boolean;
  mascotSize: keyof typeof LIVE_SIZES;
  mascotOutfit: Outfit; // 이전 백업과의 호환 전용. 화면에서는 wardrobe.ts의 배정만 사용한다.
  mascotHidden: boolean;
  researchTopic: string; // 맥락 슬롯 {topic} — 비우면 그 대사는 안 나온다
  talkDate: string; // YYYY-MM-DD · {dday}
  remindOn: boolean; // 용순이 리마인더 (하루 1회 이하)
  remindHour: number; // 이 시각 이후 (0–23)
  saveVideo: boolean; // 연습 영상을 기기에 저장 (기본 켬 · 기기 밖으로는 '보내기' 를 눌러야)
  voiceOn: boolean; // 용순이 목소리 (Typecast 하은 · 같은 출처)
  voiceVolume: number; // 0–1
  deviceVoiceConsent?: 1;
  voiceBrowserFallback: boolean; // 서버 음성 실패 시 브라우저 기본 음성
}

export const DEFAULT_SETTINGS: Settings = {
  name: onPages ? PLACEHOLDER_NAME : "용훈",
  paceMin: PACE.min,
  paceMax: PACE.max,
  useStt: false,
  useCamera: false,
  sendFrames: false,
  engine: "off",
  bridgeUrl: "",
  rememberPractice: true,
  collectMoments: true,
  banmal: true,
  reduceMotion: "system",
  fastTyping: false,
  mascotSize: "m",
  mascotOutfit: "labcoat",
  mascotHidden: false,
  researchTopic: onPages ? "" : "전고체 건식 양극 DEM·DFT", // 설정에서 바꾸거나 비울 수 있다
  talkDate: onPages ? "" : "2026-12-29", // {dday} 기준 발표일
  saveVideo: true,
  remindOn: true,
  remindHour: 20,
  voiceOn: false,
  voiceVolume: 0.8,
  voiceBrowserFallback: false,
};

/** 브라우저에 기록을 지우지 말라고 부탁한 마지막 답. record 는 그때 저장한 측정 연습. */
export interface KeepAnswer { at: string; kept: boolean; app: boolean; record?: string }

export interface AppData {
  keep?: KeepAnswer;
  prepMemo?: string;
  manualLog?: {date:string; seconds:number; questions:number}[];
  visualReports?: { id: string; date: string; visual: import("./types.ts").VisualSummary }[];
  draft?: string; // 발표 대본은 기기에 보관하고 명시적으로 저장할 때만 Drive로 보낸다.
  openingMemory?: { kind: import("./relationship.ts").Opening; sessionId: string };
  settings: Settings;
  sessions: SessionRecord[];
  habit: HabitState;
  seenEvents: Record<string, string>;
  eventQueue: { id: string; queuedAt: string }[];
  memoryFacts: { text: string; uses: number; at: string }[];
  recentLines: string[];
  homeLines?: { date: string; keys: string[] }; // 그날 홈에서 한 말. 상황이 같으면 다시 고르지 않는다.
  lastGreetDate: string | null;
  flags: Record<string, boolean>;
  eventErrors: string[];
  prep?: import("./loop.ts").DailyPrep | null;
  lastRemindDate?: string | null; // 밤 준비 (다리 서버에서 받아 둔 것)
}

const KEY = "rehearsal-lab/v1";

/** 저장된 설정 + 기본값 · {topic}·{dday} 는 비어 있으면 기본값으로 (예전에 빈 값으로 저장된 기기 마이그레이션) · 비어 있지 않은 값은 그대로 */
export function mergeSettings(saved: Partial<Settings> | null | undefined): Settings {
  const m: Settings = { ...DEFAULT_SETTINGS, ...(saved ?? {}) };
  // Previously true by default: an old saved value was not an opt-in.
  m.voiceBrowserFallback = saved?.deviceVoiceConsent === 1 && saved.voiceBrowserFallback === true;
  for (const k of ["researchTopic", "talkDate"] as const) {
    if (typeof m[k] !== "string" || !m[k].trim()) m[k] = m.clearedContext?.[k] ? "" : DEFAULT_SETTINGS[k];
  }
  m.mascotOutfit = toOutfit(m.mascotOutfit);
  if (!Object.prototype.hasOwnProperty.call(LIVE_SIZES, m.mascotSize)) m.mascotSize = DEFAULT_SETTINGS.mascotSize;
  return m;
}

export function load(): AppData {
  const base: AppData = {
    settings: { ...DEFAULT_SETTINGS },
    sessions: [],
    habit: initialHabit(),
    seenEvents: {},
    eventQueue: [],
    memoryFacts: [],
    recentLines: [],
    lastGreetDate: null,
    flags: {},
    eventErrors: [],
  };
  try {
    const raw = typeof localStorage !== "undefined" ? localStorage.getItem(KEY) : null;
    if (!raw) return base;
    const d = JSON.parse(raw);
    return { ...base, ...d,
      sessions: Array.isArray(d.sessions) ? d.sessions.map(recheckRates) : [],
      eventQueue: Array.isArray(d.eventQueue) ? d.eventQueue.filter((v: {id?:string; queuedAt?:string}) =>
        v && typeof v.id === "string" && typeof v.queuedAt === "string") : [],
      settings: mergeSettings(d.settings), habit: { ...initialHabit(), ...(d.habit ?? {}) } };
  } catch {
    return base;
  }
}

export function save(d: AppData): boolean {
  try {
    localStorage.setItem(KEY, JSON.stringify(d));
    return true;
  } catch {
    return false;
  }
}

export function wipe(): void {
  localStorage.removeItem(KEY);
  localStorage.removeItem("rehearsal-lab/own-kw");
}

export function exportJson(d: AppData): string {
  return JSON.stringify(d, null, 2);
}
