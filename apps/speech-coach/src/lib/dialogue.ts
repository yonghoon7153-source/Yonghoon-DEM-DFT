// 용순이 대화 엔진 — 단계 · 온도 · 상황 · 지표로 대사를 고르고 말풍선으로 나눈다.
// 규칙 = docs/04_relationship_design.md §3–§6. 대사 원본 = src/data/yongsuni.ts
// 못 하는 것: 자유 대화 (P1 · 다리 서버 경유 LLM) — 여기는 템플릿만.

import { DIALOGUE, EMOTION_FALLBACK, OPEN_EMOTIONS, type Situation } from "../data/yongsuni.ts";
import type { Emotion } from "./types.ts";
import type { Temperature } from "./habit.ts";

export interface Utterance {
  emotion: Emotion;
  bubbles: string[];
  key: string; // 반복 피하기용
  voice: string; // 음성용 글 (표기 포함)
}

export interface DialogueCtx {
  stage: number; // 1–5
  temperature?: Temperature;
  name: string;
  banmal?: boolean; // 5단계 반말 허용 (설정)
  vars?: Record<string, string | number>;
  recent?: string[]; // 최근에 쓴 key (최근 5개 제외)
}

/** 받침 있으면 '아', 없으면 '야' */
export function vocative(name: string): string {
  const last = name.trim().slice(-1);
  const code = last.charCodeAt(0) - 0xac00;
  if (code < 0 || code > 11171) return name;
  return name + (code % 28 ? "아" : "야");
}

/** 단계에서 안 열린 표정 → 가까운 열린 표정 */
export function gateEmotion(e: Emotion, stage: number): Emotion {
  const open = OPEN_EMOTIONS[Math.max(1, Math.min(5, stage))];
  if (open.includes(e)) return e;
  for (const f of EMOTION_FALLBACK[e] ?? []) if (open.includes(f)) return f;
  return "idle";
}

export function say(sit: Situation, ctx: DialogueCtx): Utterance | null {
  let lv = Math.max(1, Math.min(5, ctx.stage)) as 1 | 2 | 3 | 4 | 5;
  if (lv === 5 && ctx.banmal === false) lv = 4; // 반말 끄면 4단계 말투
  let set = null;
  for (let l = lv; l >= 1 && !set; l--) set = DIALOGUE[l as 1 | 2 | 3 | 4 | 5][sit] ?? null;
  if (!set) return null;
  const recent = new Set(ctx.recent ?? []);
  const options = set.lines.map((t, i) => ({ t, v: set!.voice?.[i] ?? null, key: `${sit}:${lv}:${i}` }));
  const fresh = options.filter((o) => !recent.has(o.key));
  const pickFrom = fresh.length ? fresh : options;
  const o = pickFrom[Math.floor(Math.random() * pickFrom.length)];
  const vars: Record<string, string | number> = { name: ctx.name, nameV: vocative(ctx.name), ...(ctx.vars ?? {}) };
  const fill = (x: string) => x.replace(/\{(\w+)\}/g, (_, k) => (vars[k] !== undefined ? String(vars[k]) : ""));
  let text = fill(o.t);
  // 온도: 차가움/서먹이면 장난·감탄을 덜어 낸다 (서운함 이상으로 가지 않음)
  if (ctx.temperature === "cold" || ctx.temperature === "awkward") text = text.replace(/ ?헤헤\.?/g, "").replace(/!+/g, ".");
  const bubbles = text.split("|").map((b) => b.trim()).filter(Boolean).slice(0, 3);
  const voice = o.v ? fill(o.v) : bubbles.join(" [[pause 0.35]] ");
  return { emotion: gateEmotion(set.emotion, ctx.stage), bubbles, key: o.key, voice };
}

/** 타이핑 표시 시간 (ms) — 글자 수 × 35 · 최소 450 · 최대 1600 */
export function typingMs(text: string, speed: "none" | "fast" | "normal" | "slow" = "normal"): number {
  if (speed === "none") return 0;
  const base = Math.max(450, Math.min(1600, text.length * 35));
  return speed === "fast" ? base * 0.5 : speed === "slow" ? base * 1.5 : base;
}

/** 쉰 날 → 인사 상황 */
export function greetSituation(daysAway: number | null): Situation {
  if (daysAway === null) return "greet_first";
  if (daysAway <= 1) return "greet_0";
  if (daysAway <= 3) return "greet_2";
  if (daysAway <= 7) return "greet_4";
  return "greet_8";
}
