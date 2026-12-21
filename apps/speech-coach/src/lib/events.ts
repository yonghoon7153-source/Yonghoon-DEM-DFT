// 이벤트 장면 시스템 — 형식 · 검사 · 트리거 판정 · 우선순위 (설계 = docs/05_event_system.md)
// 실제 대본은 외부 스크립트가 public/events/*.json 으로 넣는다. 여기에는 형식과 엔진만 있다.
// 못 하는 것: 라이브(발표 중)에는 판정하지 않는다 — 호출하는 쪽이 홈 진입 · 리포트 끝에서만 부른다.

import { EMOTIONS, type Emotion } from "./types.ts";
import { FORBIDDEN } from "../data/yongsuni.ts";
import { EXTERNAL_TO_V4 } from "./mascotKeys.ts";
import type { Temperature } from "./habit.ts";
import { BANMAL_EVENT } from "./relationship.ts";

export const EVENT_FORMAT_VERSION = 1;

export type TriggerType =
  | "comeback"
  | "stage_reached"
  | "perf_milestone"
  | "streak"
  | "affinity_milestone"
  | "season"
  | "time_of_day"
  | "weather"
  | "anniversary"
  | "manual";

export const DEFAULT_PRIORITY: Record<TriggerType, number> = {
  comeback: 100,
  stage_reached: 90,
  perf_milestone: 80,
  streak: 70,
  affinity_milestone: 65,
  season: 50,
  time_of_day: 30,
  weather: 55,
  anniversary: 85,
  manual: 0,
};

export const FX = ["none", "sparkle", "hearts", "petals", "confetti", "rain", "nightglow"] as const;
export type Fx = (typeof FX)[number];

export interface EventLineSay {
  type?: "say";
  label?: string;
  speaker: "yongsuni" | "narration" | "user";
  emotion?: Emotion;
  text: string;
  casual?: string; // 동의와 관계 단계가 모두 맞을 때만 사용한다.
  voice?: string; // 음성용 글 (없으면 text) · 표기 = bridge/voice.mjs 머리말
  typing?: "none" | "fast" | "normal" | "slow";
  scene?: number;
  goto?: string; // label · "end"
}
export interface EventChoiceOption {
  label: string;
  affinity?: number; // −5 … +5 로 자름
  setFlag?: string;
  goto?: string;
}
export interface EventLineChoice {
  type: "choice";
  label?: string;
  prompt?: string;
  options: EventChoiceOption[];
}
export type EventLine = EventLineSay | EventLineChoice;

export type Sky = "clear" | "clouds" | "rain" | "snow";
export interface MemoryFilm { cover: string; clip: string }

export interface EventScript {
  film?: MemoryFilm;
  keepsake?: boolean;
  id: string;
  formatVersion: number;
  title: string;
  trigger: { type: TriggerType; params?: Record<string, number | string> };
  conditions?: {
    point?: "home" | "report";
    minStage?: number;
    minPractice?: number;
    maxStage?: number;
    temperature?: Temperature[];
    requiresUnlocked?: string[];
    requiresSeen?: string[];
  };
  repeat?: { mode: "once" } | { mode: "cooldown"; cooldownDays: number };
  priority?: number;
  stage?: { mode?: "scene" | "overlay"; scenes?: string[]; fx?: Fx; zoom?: number; dim?: number };
  lines: EventLine[];
  rewards?: { affinity?: number; unlock?: string[]; memoryFact?: string };
}

/** 형식 검사 — 오류 목록 (빈 배열 = 통과). 조용히 버리지 않고 호출자가 화면에 남긴다. */
export function validateEvent(e: unknown): string[] {
  const err: string[] = [];
  const ev = e as EventScript;
  if (!ev || typeof ev !== "object") return ["JSON 객체가 아님"];
  if (typeof ev.id !== "string" || !/^evt_[a-z0-9_]+$/.test(ev.id)) err.push("id 는 evt_ 로 시작하는 소문자·숫자·밑줄");
  if (ev.formatVersion !== EVENT_FORMAT_VERSION) err.push(`formatVersion 은 ${EVENT_FORMAT_VERSION}`);
  if (typeof ev.title !== "string" || !ev.title) err.push("title 없음");
  if (ev.film && (!/^m[a-f0-9]{14}\.webp$/.test(ev.film.cover) ||
      ev.film.clip !== ev.film.cover.slice(0,-5) + ".mp4")) err.push("앨범 미디어 경로 오류");
  if (ev.keepsake && !ev.film) err.push("앨범 미디어 없음");
  if (!ev.trigger || !Object.prototype.hasOwnProperty.call(DEFAULT_PRIORITY, ev.trigger.type)) err.push("trigger.type 이 알 수 없는 값");
  if (!Array.isArray(ev.lines) || ev.lines.length === 0) err.push("lines 가 비었음");
  const labels = new Set<string>();
  for (const l of ev.lines ?? []) if (l.label) labels.add(l.label);
  (ev.lines ?? []).forEach((l, i) => {
    if (l.type === "choice") {
      if (!Array.isArray(l.options) || l.options.length < 2 || l.options.length > 3) err.push(`lines[${i}] 선택지는 2–3개`);
      for (const o of l.options ?? []) if (o.goto && o.goto !== "end" && !labels.has(o.goto)) err.push(`lines[${i}] goto '${o.goto}' 없는 label`);
    } else {
      if (typeof l.text !== "string") err.push(`lines[${i}] text 없음`);
      if (!["yongsuni", "narration", "user"].includes(l.speaker)) err.push(`lines[${i}] speaker 값`);
      if (l.emotion && !EMOTIONS.includes(l.emotion) && !Object.prototype.hasOwnProperty.call(EXTERNAL_TO_V4, l.emotion)) err.push(`lines[${i}] 알 수 없는 표정 '${l.emotion}'`);
      if (l.goto && l.goto !== "end" && !labels.has(l.goto)) err.push(`lines[${i}] goto '${l.goto}' 없는 label`);
      for (const bad of FORBIDDEN) if (l.text?.includes(bad) || l.casual?.includes(bad) || l.voice?.includes(bad)) err.push(`lines[${i}] 금지 낱말 '${bad}'`);
    }
  });
  if (ev.stage?.fx && !FX.includes(ev.stage.fx)) err.push("stage.fx 값");
  if (ev.conditions?.point && !["home", "report"].includes(ev.conditions.point)) err.push("conditions.point 값");
  if (ev.rewards?.affinity !== undefined && (ev.rewards.affinity < 0 || ev.rewards.affinity > 20)) err.push("rewards.affinity 는 0–20");
  return err;
}

export interface EventContext {
  now: Date;
  stage: number;
  temperature: Temperature;
  unlocked: string[];
  seen: Record<string, string>; // id → YYYY-MM-DD
  daysAway: number | null; // 홈 진입 시
  newStageReached: number | null; // 이번에 처음 도달한 단계
  streak: number;
  affinity: number;
  milestones: Record<string, number>; // first_session · first_full_talk · mission_met_count · qa_answers · critique_met:<id>
  point: "home" | "report";
  canAskBanmal?: boolean;
  sky?: Sky;
  practiceDays?: number;
  sinceFirstPractice?: number;
  collectionOpen?: boolean;
  reserved?: string[];
}

const HOME_TRIGGERS: TriggerType[] = ["comeback", "season", "time_of_day", "stage_reached", "weather", "anniversary"];
const REPORT_TRIGGERS: TriggerType[] = ["stage_reached", "perf_milestone", "streak", "affinity_milestone"];

function mmdd(d: Date): string {
  return `${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}
function dayDiff(a: string, b: Date): number {
  return Math.floor((b.getTime() - new Date(a + "T00:00:00").getTime()) / 86400000);
}

export function isEligible(e: EventScript, c: EventContext): boolean {
  const t = e.trigger.type;
  if (t === "manual") return false;
  if (e.keepsake && (c.collectionOpen === false || c.reserved?.includes(e.id))) return false;
  if (e.conditions?.minPractice && (c.practiceDays ?? 0) < e.conditions.minPractice) return false;
  if (e.id === BANMAL_EVENT && c.canAskBanmal !== true) return false;
  if (e.conditions?.point && c.point !== e.conditions.point) return false;
  if (t === "season") {
    if (c.point !== (e.conditions?.point ?? "home")) return false;
  } else if (!(c.point === "home" ? HOME_TRIGGERS : REPORT_TRIGGERS).includes(t)) return false;
  // 반복
  const seenAt = c.seen[e.id];
  const rep = e.repeat ?? defaultRepeat(t);
  if (seenAt) {
    if (rep.mode === "once") return false;
    if (dayDiff(seenAt, c.now) < rep.cooldownDays) return false;
  }
  // 공통 조건
  const k = e.conditions ?? {};
  if (k.minStage && c.stage < k.minStage) return false;
  if (k.maxStage && c.stage > k.maxStage) return false;
  if (k.temperature && !k.temperature.includes(c.temperature)) return false;
  if (k.requiresUnlocked && !k.requiresUnlocked.every((u) => c.unlocked.includes(u))) return false;
  if (k.requiresSeen && !k.requiresSeen.every((id) => c.seen[id])) return false;
  // 트리거별
  const p = e.trigger.params ?? {};
  switch (t) {
    case "comeback":
      return c.daysAway !== null && c.daysAway >= Number(p.minDaysAway ?? 4);
    case "stage_reached":
      return c.stage >= Number(p.stage) && (c.newStageReached === Number(p.stage) || (c.point === "home" && !seenAt && c.stage >= Number(p.stage)));
    case "streak":
      return c.streak >= Number(p.days);
    case "affinity_milestone":
      return c.affinity >= Number(p.points);
    case "perf_milestone": {
      const key = String(p.metric) === "critique_met" ? `critique_met:${p.critique}` : String(p.metric);
      return (c.milestones[key] ?? 0) >= Number(p.n ?? 1);
    }
    case "season": {
      const from = String(p.from), to = String(p.to), d = mmdd(c.now);
      return from <= to ? d >= from && d <= to : d >= from || d <= to;
    }
    case "weather":
      return c.sky !== undefined && c.sky === p.sky;
    case "anniversary":
      return c.sinceFirstPractice != null && c.sinceFirstPractice >= Number(p.days)
        && c.sinceFirstPractice < Number(p.days) + Number(p.span ?? 1);
    case "time_of_day": {
      const h = c.now.getHours(), f = Number(p.fromHour), to = Number(p.toHour);
      return f <= to ? h >= f && h < to : h >= f || h < to;
    }
  }
  return false;
}

function defaultRepeat(t: TriggerType): { mode: "once" } | { mode: "cooldown"; cooldownDays: number } {
  if (t === "comeback") return { mode: "cooldown", cooldownDays: 14 };
  if (t === "season") return { mode: "cooldown", cooldownDays: 300 };
  if (t === "time_of_day") return { mode: "cooldown", cooldownDays: 7 };
  return { mode: "once" };
}

export function priorityOf(e: EventScript): number {
  return e.priority ?? DEFAULT_PRIORITY[e.trigger.type];
}

/** 동시 발동 — 우선순위 내림차순 · 같으면 id 사전순. 첫 번째만 보여 주고 나머지는 대기열. */
export function pickEvents(events: EventScript[], c: EventContext): { show: EventScript | null; queue: EventScript[] } {
  const cands = events.filter((e) => isEligible(e, c)).sort((a, b) => priorityOf(b) - priorityOf(a) || a.id.localeCompare(b.id));
  return { show: cands[0] ?? null, queue: cands.slice(1) };
}

export function clampChoiceAffinity(n: number | undefined): number {
  return Math.max(-5, Math.min(5, n ?? 0));
}

/** public/events/index.json 을 읽어 검사 통과한 이벤트만 돌려준다 (오류는 따로) */
export async function loadEvents(base = "./events/"): Promise<{ events: EventScript[]; errors: string[] }> {
  const errors: string[] = [];
  const events: EventScript[] = [];
  try {
    const res = await fetch(base + "index.json");
    if (!res.ok) throw new Error();
    const idx = await res.json();
    if (!Array.isArray(idx.files)) throw new Error();
    // Fetch the small scripts together. No poster or media bytes for locked cuts.
    const files: string[] = [...idx.files, ...(idx.collection ? [idx.collection] : [])];
    const packs = await Promise.all(files.map(async (f, i) => {
      try {
        if (!/^[a-z0-9_-]+\.json$/i.test(f)) throw new Error();
        const response = await fetch(base + f);
        if (!response.ok) throw new Error();
        const body = await response.json();
        return Array.isArray(body) ? body : [body];
      } catch {
        errors.push("장면 묶음 " + (i+1) + "을 읽지 못했어요.");
        return [];
      }
    }));
    const ids = new Set<string>();
    for (const e of packs.flat()) {
      try {
        if (validateEvent(e).length || ids.has(e.id)) throw new Error();
        ids.add(e.id);
        events.push(e);
      } catch {
        errors.push("장면 하나를 불러오지 못했어요.");
      }
    }
  } catch {
    errors.push("events/index.json 을 못 읽음");
  }
  return { events, errors };
}
