// 용순이 대화 엔진 — 단계 · 온도 · 상황 · 지표로 대사를 고르고 말풍선으로 나눈다.
// 규칙 = docs/04_relationship_design.md `3–`6. 대사 원본 = src/data/yongsuni.ts
// 못 하는 것: 자유 대화 (P1 · 다리 서버 경유 LLM) — 여기는 템플릿만.

import { CLOSE_POLITE, DIALOGUE, EMOTION_FALLBACK, MISSION_CUES, OPEN_EMOTIONS, type Situation } from "../data/yongsuni.ts";
import { MEETUP_DATE } from "../data/personal.ts";
import { onPages } from "./deployment.ts";
import type { Emotion } from "./types.ts";
import type { Temperature } from "./habit.ts";
import { addressIn, pauseMarkup, spokenText, type VoiceLine } from "./voicePacing.ts";

export interface Utterance {
  emotion: Emotion;
  bubbles: string[];
  lines: VoiceLine[]; // 말풍선 순서와 일대일. 전체 voice는 기존 내보내기용.
  faces?: Emotion[]; // 말풍선 경계별 표정
  key: string; // 반복 피하기용
  voice: string; // 음성용 글 (표기 포함 · 맨 바깥에 [[tone preset 세기]]…[[/]])
  tone: Tone;
}

/** Typecast 가 받는 감정만 (server/speech.mjs PRESETS) — 목소리가 지원 안 하면 서버가 NEAREST 로 가까운 것을 쓴다 */
export type Preset = "normal" | "happy" | "sad" | "angry" | "whisper" | "toneup" | "tonedown";
export interface Tone { preset: Preset; intensity: number }
export const INTENSITY = { min: 0.5, max: 1.5 };

/** 상황 × 단계 → 감정·세기 (12-16 지시)
 *  인사 = 1단계 차분한 존댓말 → 단계가 오를수록 happy 로 따뜻하게 · 지적 = tonedown (단호, 화내지 않음) ·
 *  칭찬 = happy (밝게) · 돌아옴 = 서운함(tonedown 약하게) → 끝나면 반가움(happy) · 줄마다 key 해시로 ±0.08 흔들어 기계적 반복을 피한다 (같은 줄은 늘 같은 값 → 캐시 유지) */
export function toneFor(sit: Situation, stage: number, key = ""): Tone {
  const s = Math.max(1, Math.min(5, stage));
  const base = ((): Tone => {
    switch (sit) {
      case "greet_first": return { preset: "normal", intensity: 0.8 };
      case "greet_0": case "greet_2": case "mission_intro":
        return s <= 2 ? { preset: "normal", intensity: 0.8 + 0.15 * (s - 1) } : { preset: "happy", intensity: 0.7 + 0.15 * (s - 3) };
      case "remind_0": return { preset: s <= 2 ? "normal" : "happy", intensity: 0.8 + 0.05 * s };
      case "remind_2": case "remind_4": return { preset: "tonedown", intensity: 0.75 + 0.03 * s }; // 서운함은 약하게
      case "greet_4": case "greet_8": case "greet_drift": case "comeback_intro":
        return { preset: "tonedown", intensity: 0.7 + 0.05 * s }; // 서운함 — 세지 않게
      case "comeback_done": return { preset: "happy", intensity: 0.8 + 0.1 * s }; // 반가움
      case "praise_improved": case "praise_met": case "levelup": case "live_good":
        return { preset: "happy", intensity: 0.9 + 0.1 * (s - 1) };
      case "praise_effort": case "done_today": return { preset: "happy", intensity: 0.7 + 0.1 * (s - 1) };
      case "critique": return { preset: "tonedown", intensity: 1.0 + 0.05 * (s - 1) };
      case "before_question": return { preset: s >= 4 ? "tonedown" : "normal", intensity: 1.0 };
      case "farewell": return s === 1 ? { preset: "normal", intensity: 0.8 } : { preset: "happy", intensity: 0.6 + 0.1 * s };
      default: return { preset: "normal", intensity: 1.0 }; // live_* 는 녹음 중이라 소리를 안 낸다
    }
  })();
  let h = 0;
  for (const c of key) h = (h * 31 + c.charCodeAt(0)) >>> 0;
  const jitter = key ? ((h % 17) - 8) / 100 : 0; // −0.08 … +0.08
  const intensity = +Math.min(INTENSITY.max, Math.max(INTENSITY.min, base.intensity + jitter)).toFixed(2);
  return { preset: base.preset, intensity };
}

/** 호칭(이름·님·씨·이름+아/야)으로 끝나는 말풍선 — 뒤에 쉼을 넣지 않고 이어 읽는다 (12-16 청취: '용훈 님' 뒤 끊김) */
export function endsWithHonorific(bubble: string, name: string): boolean {
  if (!name.trim()) return / (님|씨)[.,!?…~]*$/.test(bubble);
  const n = name.trim().replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const v = vocative(name.trim()).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  return new RegExp(`(?:^|\\s)(?:${n}(?: ?(?:님|씨))?|${v})[.,!?…~]*$`).test(bubble.trim());
}

export interface DialogueCtx {
  stage: number; // 1–5
  temperature?: Temperature;
  name: string;
  banmal?: boolean; // 실제 동의가 있을 때만 true
  allowVocative?: boolean;
  vars?: Record<string, string | number>;
  hasAdvice?: boolean;
  missionId?: string;
  metricAlreadySpoken?: boolean;
  after?: "first" | "greeting" | "feedback"; // 실제 앞 대사가 있을 때만 연결어를 쓴다.
  recent?: string[]; // 최근에 쓴 key (최근 5개 제외)
  keep?: string; // 이 key 의 줄을 다시 말한다 (같은 날 같은 상황). 지금 쓸 수 없는 줄이면 새로 고른다.
  blendPrev?: number; // 0–1: 이 확률로 한 단계 아래 말투 (단계가 막 오른 직후 — 말이 한 번에 안 풀린다)
}

/** 끝 글자 받침 — 한글은 글자로, 숫자·기호·로마자는 읽는 소리로 · 끝의 괄호 설명은 건너뛴다 ('군말 (음·어)' → 말).
 *  못 하는 것: 영어 단어 전체 발음 (끝 글자만 본다) · 'ㄹ 받침' 은 으로/로 에서만 따로 본다. */
export function finalConsonant(text: string): "none" | "rieul" | "other" {
  const t = text.replace(/\s*\([^()]*\)\s*$/, "").replace(/[\s.,!?…~'"]+$/, "");
  const c = t.slice(-1);
  if (!c) return "none";
  const code = c.charCodeAt(0) - 0xac00;
  if (code >= 0 && code <= 11171) { const f = code % 28; return f === 0 ? "none" : f === 8 ? "rieul" : "other"; }
  const DIGIT: Record<string, "none" | "rieul" | "other"> = { "0": "other", "1": "rieul", "2": "none", "3": "other", "4": "none", "5": "none", "6": "other", "7": "rieul", "8": "rieul", "9": "none" };
  if (c in DIGIT) return DIGIT[c];
  if (/[lr]/i.test(c)) return "rieul"; // 엘 · 알
  if (/[mn]/i.test(c)) return "other"; // 엠 · 엔
  return "none"; // % (퍼센트) · 그 밖의 로마자 · 기호
}

/** 받침 따라 조사 고르기 — key 는 받침 있을 때 꼴 (은 · 이 · 을 · 과 · 으로 · 이면 · 이었 · 이야 · 이에요 · 이라) */
export const JOSA: Record<string, [string, string]> = {
  은: ["은", "는"], 이: ["이", "가"], 을: ["을", "를"], 과: ["과", "와"], 으로: ["으로", "로"],
  이면: ["이면", "면"], 이었: ["이었", "였"], 이야: ["이야", "야"], 이에요: ["이에요", "예요"], 이라: ["이라", "라"],
};
export function josa(before: string, j: string): string {
  const pair = JOSA[j];
  if (!pair) throw new Error(`모르는 조사 표기: {~${j}}`);
  const f = finalConsonant(before);
  if (j === "으로") return f === "other" ? "으로" : "로";
  return f === "none" ? pair[1] : pair[0];
}

/** 채워진 글의 {~조사} 를 바로 앞 글자에 맞춘다 */
export function applyJosa(text: string): string {
  let out = "";
  let last = 0;
  const particles = /\{~([^}]+)\}/g;
  let m: RegExpExecArray | null;
  while ((m = particles.exec(text))) {
    out += text.slice(last, m.index);
    out += josa(out, m[1]);
    last = m.index! + m[0].length;
  }
  return out + text.slice(last);
}

/** 받침 있으면 '아', 없으면 '야' */
export function vocative(name: string): string {
  const last = name.trim().slice(-1);
  if (!last) return "";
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

export function joinLines(parts: Utterance[]): Utterance {
  const first = parts[0];
  return {
    ...first, key: parts.map(p=>p.key).join("+"),
    bubbles: parts.flatMap(p=>p.bubbles),
    lines: parts.flatMap((p, i) => p.lines.map((line, j) =>
      i > 0 && j === 0 ? { ...line, newTopic: true } : line)),
    faces: parts.flatMap(p=>p.faces ?? p.bubbles.map(()=>p.emotion)),
    voice: parts.map((p, i) => {
      if (!i) return p.voice;
      const previous = parts[i - 1].lines;
      return pauseMarkup(previous[previous.length - 1], { ...p.lines[0], newTopic: true }) + p.voice;
    }).join(""),
  };
}

// 슬롯에 입력한 기호는 연기 지시·말풍선 경계로 해석하지 않는다.
export const plainSlot = (s: string) => s.replace(/[\[\]{}|\u0000-\u001f]/g," ").replace(/\s+/g," ").trim();

/** 공개판이 이름 칸에 미리 넣어 두는 말. 사용자가 정한 이름이 아니라서 부르지 않는다. */
export const PLACEHOLDER_NAME = "발표자";

/** 부를 수 있는 이름. 비어 있거나 기본값이면 "" */
export function callName(name: string) {
  const clean = plainSlot(name);
  return clean.replace(/ ?님$/, "") === PLACEHOLDER_NAME ? "" : clean;
}

// 설정에 '용훈님'으로 적어 둔 경우도 자막과 발화에서 '님'을 한 번만 붙인다.
export function nameForLine(template: string, name: string) {
  const clean = callName(name);
  return template.includes("{name} 님") ? clean.replace(/^([가-힣]{2,4}) ?님$/, "$1") : clean;
}

/** 부를 이름이 없으면 부르는 말을 통째로 뺀다.
 *  '{name} 님, 제가' → '제가' · '요즘 {name} 님 발표' → '요즘 발표' · '왔네, {nameV}!' → '왔네!'
 *  조사가 붙은 '{name} 님이'는 문장의 일부라 남긴다. say()는 이름 칸이 빈 줄을 후보에서 뺀다. */
export function callable(template: string, name: string) {
  if (callName(name)) return template;
  return template
    .replace(/[,，]?\s*\{name(?:V\}|\} ?[님씨])(?=[.!?…~|]|$)/g, "")
    .replace(/\{name(?:V\}|\} ?[님씨])(?:[,，]\s*|\s+)/g, "");
}

/** 이벤트 글의 이름 칸. 대사와 같은 규칙으로 채운다. */
export function fillName(template: string, name: string) {
  const text = callable(template, name);
  return applyJosa(text.replace(/\{name\}/g, () => nameForLine(text, name)));
}

/** 한 대화 안에서 칭찬과 조언이 서로 다른 높임말을 쓰지 않도록 한 번만 뽑는다. */
export function dialogueTurn(ctx: DialogueCtx): DialogueCtx {
  return { ...ctx, blendPrev: (ctx.blendPrev ?? 0) > Math.random() ? 1 : 0 };
}

/** 이번 대화의 말투가 반말인가. 말풍선 밖 문장(지적 뒤 조언, 멈추고 듣는 코칭)도 같은 높임말로 맞춘다. */
export const speaksCasually = (ctx: DialogueCtx) => !!ctx.banmal && ctx.stage - (ctx.blendPrev ?? 0) >= 4;

export function say(sit: Situation, ctx: DialogueCtx): Utterance | null {
  let lv = Math.max(1, Math.min(5, ctx.stage)) as 1 | 2 | 3 | 4 | 5;
  const kept = ctx.keep?.match(/^\w+:([1-5]):\d+(?:-p([45]))?$/);
  const keptLv = kept ? +(kept[2] ?? kept[1]) : Infinity;
  if (keptLv <= lv) lv = keptLv as typeof lv; // 다시 할 말은 그때 고른 말투에서 찾는다
  else if (lv > 1 && (ctx.blendPrev ?? 0) > Math.random()) lv = (lv - 1) as 1 | 2 | 3 | 4; // 전환 구간: 이전 단계와 섞인다
  const polite = lv >= 4 && ctx.banmal !== true ? lv as 4|5 : null;
  if (polite) lv=3;
  const recent = new Set((ctx.recent ?? []).flatMap(k=>k.split("+")));
  const name = callName(ctx.name);
  const vars: Record<string, string | number> = { ...ctx.vars, name,
    nameV: lv === 5 && ctx.banmal && ctx.allowVocative ? vocative(name) : "" };
  const has = (k: string) => vars[k] !== undefined && vars[k] !== null && String(vars[k]).trim() !== "";
  // 맥락 슬롯이 비어 있는 줄은 후보에서 뺀다 (없는 기억을 지어내지 않는다) · 다 빠지면 아래 단계 줄로
  let set: (typeof DIALOGUE)[1][Situation] | null = null;
  let options: { t: string; v: string | null; key: string }[] = [];
  for (let l = lv; l >= 1 && !options.length; l--) {
    const variant = polite && l===3 ? CLOSE_POLITE[polite][sit] : undefined;
    const cand = variant ?? DIALOGUE[l as 1 | 2 | 3 | 4 | 5][sit];
    if (!cand) continue;
    options = cand.lines
      .map((t, i) => ({ t: callable(t, name), v: cand.voice?.[i] ? callable(cand.voice[i]!, name) : null, key: `${sit}:${l}:${i}${variant ? "-p"+polite : ""}` }))
      .filter((o) => (o.t.match(/\{\w+\}/g) ?? []).every((m) => has(m.slice(1, -1)))); // {~조사} 는 \w 가 아니라 안 걸린다
    if (options.length) set = cand;
  }
  const same = ctx.keep ? options.find((o) => o.key === ctx.keep) : undefined;
  if (ctx.keep && !same) return say(sit, { ...ctx, keep: undefined });
  if (!set) return null;
  const fresh = options.filter((o) => !recent.has(o.key));
  const lastKeys = ctx.recent?.[ctx.recent.length - 1]?.split("+") ?? [];
  const notLast = options.filter((o) => !lastKeys.includes(o.key));
  const pickFrom = fresh.length ? fresh : notLast.length ? notLast : options; // 다 썼어도 바로 앞 줄은 다시 안 고른다
  const o = same ?? pickFrom[Math.floor(Math.random() * pickFrom.length)];
  const fill = (x: string) => applyJosa(x.replace(/\{(\w+)\}/g, (_, k) => {
    if (k === "name") return nameForLine(x, name);
    return vars[k] !== undefined ? plainSlot(String(vars[k])) : "";
  }));
  let text = fill(o.t);
  if (sit === "praise_effort" && ctx.hasAdvice) text = text.split("|")[0];
  if (sit === "critique" && has("observation")) text = fill("{observation}|{fix}");
  const onlyTip = sit === "critique" && ctx.metricAlreadySpoken && has("fix");
  if (onlyTip) text = fill("{fix}");
  // 인사 뒤에는 미션을 한 호흡으로 잇는다. 군말을 연습하는 날에는 망설임을 덧붙이지 않는다.
  if (sit === "mission_intro" && ctx.after && has("mission")) {
    const mission = plainSlot(String(vars.mission));
    const focus = lv >= 4 ? "같이 연습해 보자." : "같이 연습해 봐요.";
    const lead = ctx.after === "first" ? "그럼, " : lv === 3 && /강조 낱말|카메라 쪽 보기/.test(mission) ? "음… " : "";
    const cue = ctx.missionId && MISSION_CUES[ctx.missionId];
    text = lead + (cue ? cue + (lv >= 4 ? " 볼까?" : " 볼까요?") : "오늘은 ‘" + mission + "’만 " + focus);
  }
  if (sit === "levelup" && ctx.after === "feedback" && !/^아[, …]/.test(text)) text = "아, 그리고 " + text;
  // 온도: 차가움/서먹이면 장난·감탄을 덜어 낸다 (서운함 이상으로 가지 않음)
  if (ctx.temperature === "cold" || ctx.temperature === "awkward") text = text.replace(/ ?헤헤\.?/g, "").replace(/!+/g, ".");
  const bubbles = text.split("|").map((b) => b.trim()).filter(Boolean).slice(0, 3);
  const tone: Tone = onlyTip ? { preset: "normal", intensity: 0.85 } : toneFor(sit, ctx.stage, o.key);
  if (set.emotion === "shy" || set.emotion === "affectionate") tone.intensity=Math.min(tone.intensity,.85);
  const emotion = gateEmotion(onlyTip ? "encourage" : set.emotion, ctx.stage);
  const wrap = (s: string) => `[[tone ${tone.preset} ${tone.intensity}]]${s}[[/]]`;
  // 별도 낭독문을 쓰려면 말풍선과 같은 개수의 | 경계를 둔다. 문장 안의 쉼 표기는 보존한다.
  const custom = o.v && !ctx.after ? fill(o.v).split("|") : [];
  // 측정값을 짚을 때와 다시 시도할 방법을 건넬 때의 표정·어조를 나눈다.
  const phrases = bubbles.map((bubble, i) => (custom.length === bubbles.length && custom[i].trim()) || bubble);
  const templates = (o.v && custom.length === bubbles.length ? o.v : o.t).split("|");
  const lines = phrases.map((phrase, i) => {
    const advice = sit === "critique" && i === 1;
    const template = templates[i] ?? "";
    return {
      text: advice ? `[[tone normal 0.85]]${phrase}[[/]]` : wrap(phrase),
      emotion: advice ? gateEmotion("encourage", ctx.stage)
        : i>0 && (sit==="praise_met"||sit==="praise_improved") && ctx.stage>=3 ? "proud"
        : i>0 && sit==="before_question" ? "question" : emotion,
      linked: i > 0 && endsWithHonorific(bubbles[i - 1], name),
      address: addressIn(template, phrase, nameForLine(template, name)),
    };
  });
  const body = lines.map((line, i) => {
    const phrase = spokenText({ ...line, text: phrases[i] });
    return (i ? pauseMarkup(lines[i - 1], line) : "") + phrase;
  }).join("");
  return { emotion, bubbles, lines, faces: lines.map(line => line.emotion), key: o.key, voice: wrap(body), tone };
}

/** 맥락 슬롯 값 — 기록·설정에 있는 것만. 없으면 키를 넣지 않는다 (그 줄은 후보에서 빠진다). */
export function contextVars(o: { topic?: string; talkDate?: string; today: string; lastIssue?: string | null }): Record<string, string | number> {
  const v: Record<string, string | number> = {};
  if (o.topic?.trim()) v.topic = o.topic.trim();
  if (o.lastIssue) v.lastIssue = o.lastIssue;
  if (o.talkDate) {
    const d = Math.round((new Date(o.talkDate + "T00:00:00").getTime() - new Date(o.today + "T00:00:00").getTime()) / 86400000);
    if (d >= 1 && d <= 60) v.dday = d;
  }
  if (!onPages) {
    const m = Math.round((new Date(MEETUP_DATE + "T00:00:00").getTime() - new Date(o.today + "T00:00:00").getTime()) / 86400000);
    if (m >= 1 && m <= 7) v.meetDays = m;
  }
  return v;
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
