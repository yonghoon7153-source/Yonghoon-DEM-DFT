// 용순이 음성 — Typecast API (목소리 기본 '하은'). 키는 다리 서버 환경변수로만 받는다 (브라우저 번들에 안 들어간다).
// Typecast 문서로 확인한 것만 쓴다 (2026-12-16 확인 · https://typecast.ai/docs/api-reference/text-to-speech):
//   POST /v1/text-to-speech            {voice_id, text, model, language, prompt{emotion_type:"preset", emotion_preset, emotion_intensity 0–2}, output{volume, audio_pitch −12…12, audio_tempo 0.5–2, audio_format mp3}}
//   POST /v1/text-to-speech/compose    {segments:[{type:"tts",…} | {type:"pause", duration_seconds 0<…≤10}]} · 쉼은 크레딧 없음 · tts 글자 합 ≤ 2000
//   GET  /v3/voices                    [{voice_id, voice_name{kor,eng}, models[{version, emotions[]}]}]
//   emotion_preset: normal · sad · happy · angry · whisper · toneup · tonedown (목소리마다 지원 목록이 다르다 → models[].emotions 로 거른다)
// 우리 표기 (대사 데이터 → 위 기능으로만 바뀐다):
//   [[pause 0.4]]            쉼 0.4초 → compose 의 pause 조각 (문서에 있음)
//   [[whisper]]…[[/]]        그 구간만 emotion_preset whisper (숨 섞인 작은 말 · 말끝 흐림 대용)
//   [[tonedown]]…[[/]]       그 구간만 tonedown (낮게 · 말끝 내림)
//   [[toneup]]…[[/]]         그 구간만 toneup (들뜸)
// ⛔ 못 하는 것: 숨소리(들숨) 자체를 넣는 표기는 Typecast 문서에 없다 → 만들지 않았다. 쉼 + whisper 로만 흉내 낸다.
//    SSML 도 문서에 없다. 말줄임표 '…' 같은 문장부호는 '자동 처리' 라고만 적혀 있어 효과를 보장하지 않는다.

import { createHash } from "node:crypto";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const API = "https://api.typecast.ai";
export const CACHE_DIR = process.env.VOICE_CACHE_DIR ||  join(here, ".cache", "voice");
/** 빈 값("TYPECAST_MODEL=")은 없는 것으로 본다 — `??` 는 "" 를 못 거른다 (2026-12-16 422 원인) */
export const env = (k) => {
  const v = (process.env[k] ?? "").trim();
  return v === "" ? undefined : v;
};
const KEY = () => env("TYPECAST_API_KEY") ?? "";
/** 기본 목소리 = 이름 '하은' 조회 (사용자 결정 2026-12-16). 스튜디오 actor_id 는 API voice_id 가 아니라서 박아 두지 않는다. */
export const DEFAULT_VOICE_NAME = "하은";
export const MODELS = ["ssfm-v31", "ssfm-v30", "ssfm-v21"]; // 문서 enum (text-to-speech · compose 공통)
export const PRESETS = ["normal", "sad", "happy", "angry", "whisper", "toneup", "tonedown"]; // 문서 EmotionEnum

// ── 감정 키 · 단계 → 파라미터 (docs/06의 내부 신호 15종) ──
const EMO = {
  idle: ["normal", 1.0],
  listening: ["normal", 0.9],
  nod: ["normal", 1.0],
  praise: ["happy", 1.0],
  cheer: ["happy", 1.3],
  thinking: ["tonedown", 0.8],
  worried: ["sad", 0.7],
  surprised: ["toneup", 1.2],
  question: ["normal", 1.0],
  professor: ["tonedown", 1.0],
  encourage: ["happy", 0.7],
  sleepy: ["whisper", 0.8],
  shy: ["tonedown", 0.65],
  affectionate: ["happy", 0.55],
  sulky: ["normal", 0.75],
};
/** 단계가 오를수록 감정 폭이 조금 커지고 말이 조금 빨라진다 (1단계 = 조심스러운 존댓말) */
export const INTENSITY_MAX = 1.5; // 귀여운 목소리 과장 방지
export const TEMPO_BASE = 1.05; // 12-16: 0.94 → 0.99 → 1.05 (청취 두 번)
export const TEMPO_STEP = 0.025; // 상한 1.15 를 지키려 0.03 → 0.025
export const TEMPO_MAX = 1.15;
export function voiceParams(emotion = "idle", stage = 1) {
  const lv = Math.max(1, Math.min(5, stage | 0 || 1));
  const [preset, base] = EMO[emotion] ?? EMO.idle;
  return {
    preset,
    intensity: +Math.min(1.5, base * (0.8 + 0.1 * lv)).toFixed(2), // 1단계 ×0.9 … 5단계 ×1.3 · 귀여운 목소리라 상한 1.5 (과장 방지)
    tempo: +Math.min(TEMPO_MAX, TEMPO_BASE + TEMPO_STEP * (lv - 1)).toFixed(3), // 1.05 · 1.075 · 1.10 · 1.125 · 1.15
    pitch: emotion === "sleepy" ? -1 : 0,
  };
}

/** 표기 → 조각. 모르는 [[…]] 는 오류 (조용히 읽어 버리지 않는다). 톤은 겹칠 수 있다 (스택).
 *  [[tone <preset> <세기>]]…[[/]] = 줄 단위 감정 (dialogue.ts 가 붙인다) · [[whisper|tonedown|toneup]]…[[/]] = 구간 감정 (세기는 바깥 줄 것) */
export function parseMarkup(text) {
  const out = [];
  const stack = [];
  const top = () => stack[stack.length - 1] ?? null;
  const re = /\[\[([^\]]*)\]\]/g;
  let last = 0;
  let m;
  const push = (t) => {
    const s = t.replace(/\s+/g, " ").trim();
    if (s) out.push({ type: "tts", text: s, tone: top()?.preset ?? null, intensity: [...stack].reverse().find((x) => x.intensity !== undefined)?.intensity });
  };
  while ((m = re.exec(text))) {
    push(text.slice(last, m.index));
    last = re.lastIndex;
    const tag = m[1].trim();
    const p = /^pause\s+(\d+(?:\.\d+)?)$/.exec(tag);
    const t = /^tone\s+(\w+)\s+(\d+(?:\.\d+)?)$/.exec(tag);
    if (p) {
      const d = +p[1];
      if (!(d > 0 && d <= 10)) throw new Error(`쉼은 0초 초과 10초 이하: ${tag}`);
      out.push({ type: "pause", duration_seconds: d });
    } else if (t) {
      if (!PRESETS.includes(t[1])) throw new Error(`지원 안 하는 감정: ${t[1]}`);
      stack.push({ preset: t[1], intensity: Math.min(INTENSITY_MAX, +t[2]) });
    } else if (["whisper", "tonedown", "toneup"].includes(tag)) stack.push({ preset: tag });
    else if (tag === "/") stack.pop();
    else throw new Error(`모르는 표기: [[${tag}]]`);
  }
  push(text.slice(last));
  if (!out.some((s) => s.type === "tts")) throw new Error("읽을 글이 없음");
  const total = out.reduce((a, s) => a + (s.text?.length ?? 0), 0);
  if (total > 2000) throw new Error("글자 합 2000 초과");
  return out;
}

/** 목소리가 지원하지 않는 감정 → 가장 가까운 것 (차례로 시도 · 끝은 normal) */
export const NEAREST = {
  whisper: ["tonedown", "normal"],
  toneup: ["happy", "normal"],
  happy: ["toneup", "normal"],
  tonedown: ["normal"],
  sad: ["tonedown", "normal"],
  angry: ["tonedown", "normal"],
  normal: [],
};
export function supportedPreset(want, emotions) {
  for (const e of [want, ...(NEAREST[want] ?? []), "normal"]) if (emotions.includes(e)) return e;
  return "normal";
}

export function stripMarkup(text) {
  return text.replace(/\[\[[^\]]*\]\]/g, " ").replace(/\s+/g, " ").trim();
}

let voiceCache = null;

const CATEGORY = /game|anime|animation|cartoon|게임|애니/i;
/** 목록에서 고른다 (순수 함수 · 시험 대상). id 가 있으면 id, 없으면 이름(기본 하은).
 *  동명이 여럿이면: 게임/애니 쓰임새 → ssfm-v31 지원 → 목록 순서. 없으면 후보를 보여 주고 실패. */
export function chooseVoice(list, { id, name } = {}) {
  const want = name ?? DEFAULT_VOICE_NAME;
  const matches = list.filter((x) => (id ? x.voice_id === id : x.voice_name?.kor === want || x.voice_name?.eng === want));
  if (!matches.length) {
    const near = list.filter((x) => !id && (x.voice_name?.kor ?? "").includes(want.slice(0, 1))).slice(0, 15);
    const show = (near.length ? near : list.slice(0, 15)).map((x) => `${x.voice_name?.kor ?? x.voice_name?.eng}(${x.voice_id})`).join(", ");
    throw new Error(id ? `voice_id 없음: ${id} (스튜디오 actor_id 가 아닌지 확인) · 후보: ${show}` : `'${want}' 이름이 목록에 없음 · 후보: ${show}`);
  }
  const score = (x) => (CATEGORY.test((x.use_cases ?? []).join(" ")) ? 2 : 0) + (x.models?.some((m) => m.version === "ssfm-v31") ? 1 : 0);
  const sorted = [...matches].sort((a, b) => score(b) - score(a));
  const v = sorted[0];
  const why = id ? "voice_id 지정" : `이름 '${want}' 일치 ${matches.length}개 중 ${matches.length > 1 ? "게임/애니 쓰임새 → ssfm-v31 → 목록 순서로" : "하나"}`;
  return { v, matches: sorted, why };
}

/** 목소리 = TYPECAST_VOICE_ID → TYPECAST_VOICE_NAME → 기본 이름 '하은' */
export async function resolveVoice() {
  if (voiceCache) return voiceCache;
  const r = await fetch(`${API}/v3/voices`, { headers: { "X-API-KEY": KEY() } });
  if (!r.ok) throw new Error(`목소리 목록 ${r.status}`);
  const list = await r.json();
  const id = env("TYPECAST_VOICE_ID");
  const { v, matches, why } = chooseVoice(list, { id, name: env("TYPECAST_VOICE_NAME") });
  const models = v.models ?? [];
  const forced = env("TYPECAST_MODEL");
  if (forced && !MODELS.includes(forced)) throw new Error(`TYPECAST_MODEL 값이 문서 enum 밖: ${forced}`);
  if (forced && !models.some((m) => m.version === forced)) throw new Error(`이 목소리는 ${forced} 를 지원하지 않음 (지원: ${models.map((m) => m.version).join(",")})`);
  const pick = forced ?? MODELS.find((o) => models.some((m) => m.version === o));
  if (!pick) throw new Error("이 목소리가 지원하는 모델이 없음");
  const emotions = models.find((m) => m.version === pick)?.emotions ?? ["normal"];
  voiceCache = {
    voiceId: v.voice_id,
    name: v.voice_name?.kor ?? v.voice_name?.eng ?? "?",
    model: pick,
    emotions,
    why,
    matched: matches.length,
    candidates: matches.map((x) => `${x.voice_id} ${x.gender ?? ""}/${x.age ?? ""} [${(x.models ?? []).map((m) => m.version).join(",")}] {${(x.use_cases ?? []).join(",")}}`),
    byId: !!id,
    gender: v.gender,
    age: v.age,
  };
  return voiceCache;
}

export function buildRequest(voice, text, emotion, stage, volume = 100) {
  const p = voiceParams(emotion, stage);
  const ok = (e) => supportedPreset(e, voice.emotions); // 지원 안 하면 가까운 것 (NEAREST)
  const segs = parseMarkup(text).map((s) =>
    s.type === "pause"
      ? s
      : {
          type: "tts",
          voice_id: voice.voiceId,
          text: s.text,
          model: voice.model,
          language: "kor",
          prompt: { emotion_type: "preset", emotion_preset: ok(s.tone ?? p.preset), emotion_intensity: Math.min(INTENSITY_MAX, s.intensity ?? p.intensity) },
          output: { audio_format: "mp3", audio_tempo: p.tempo, audio_pitch: p.pitch, volume },
        },
  );
  const bad = segs.flatMap(validateSegment);
  if (bad.length) throw Object.assign(new Error(`요청 검사 실패: ${bad.join(" · ")}`), { code: "BAD_REQUEST" });
  if (segs.length === 1) {
    const { type, ...one } = segs[0];
    return { path: "/v1/text-to-speech", body: one };
  }
  return { path: "/v1/text-to-speech/compose", body: { segments: segs } };
}

/** 문서 스키마 대조 (보내기 전에 잡는다): 필수 · enum · 범위 */
export function validateSegment(s) {
  if (s.type === "pause") return s.duration_seconds > 0 && s.duration_seconds <= 10 ? [] : ["pause duration_seconds 0<…≤10"];
  const e = [];
  if (!/^(tc|uc)_/.test(s.voice_id ?? "")) e.push("voice_id 는 tc_/uc_ 로 시작");
  if (!MODELS.includes(s.model)) e.push(`model 비었거나 enum 밖 (${JSON.stringify(s.model)})`);
  if (!s.text || s.text.length > 2000) e.push("text 1–2000자");
  const p = s.prompt;
  if (p && (p.emotion_type !== "preset" || !PRESETS.includes(p.emotion_preset) || !(p.emotion_intensity >= 0 && p.emotion_intensity <= 2))) e.push("prompt preset/intensity 0–2");
  const o = s.output ?? {};
  if (o.volume !== undefined && !(Number.isInteger(o.volume) && o.volume >= 0 && o.volume <= 200)) e.push("volume 정수 0–200");
  if (o.audio_pitch !== undefined && !(Number.isInteger(o.audio_pitch) && o.audio_pitch >= -12 && o.audio_pitch <= 12)) e.push("audio_pitch 정수 −12–12");
  if (o.audio_tempo !== undefined && !(o.audio_tempo >= 0.5 && o.audio_tempo <= 2)) e.push("audio_tempo 0.5–2");
  if (o.audio_format !== undefined && !["wav", "mp3"].includes(o.audio_format)) e.push("audio_format wav|mp3");
  return e;
}

export function cacheKey(req) {
  return createHash("sha256").update(JSON.stringify(req)).digest("hex").slice(0, 32);
}

/** 같은 요청은 해시로 디스크 캐시 → 다시 만들지 않는다 */
export async function synthesize(text, emotion, stage) {
  if (!KEY()) throw Object.assign(new Error("TYPECAST_API_KEY 없음"), { code: "NO_KEY" });
  const voice = await resolveVoice();
  const req = buildRequest(voice, text, emotion, stage);
  const key = cacheKey(req);
  const file = join(CACHE_DIR, `${voice.voiceId}-${key}.mp3`); // 키(해시)에 voice_id·모델·감정·속도가 다 들어가고, 파일 이름 앞에도 목소리를 둔다
  try {
    return { audio: await readFile(file), cached: true, key, file, voice };
  } catch {
    /* 없으면 만든다 */
  }
  const r = await fetch(API + req.path, {
    method: "POST",
    headers: { "X-API-KEY": KEY(), "content-type": "application/json" },
    body: JSON.stringify(req.body),
  });
  if (!r.ok) {
    // 응답 본문의 사유를 그대로 (키는 요청 헤더에만 있고 응답·로그엔 안 들어간다) + 보낸 모양 요약
    const raw = (await r.text().catch(() => "")).slice(0, 1500);
    const shape = req.body.segments
      ? req.body.segments.map((s) => (s.type === "pause" ? `pause ${s.duration_seconds}` : `tts ${s.model} ${s.prompt?.emotion_preset}`)).join(" | ")
      : `tts ${req.body.model} ${req.body.prompt?.emotion_preset}`;
    throw new Error(`Typecast ${r.status} ${req.path} [${shape}] 응답: ${raw}`);
  }
  const audio = Buffer.from(await r.arrayBuffer());
  await mkdir(CACHE_DIR, { recursive: true });
  await writeFile(file, audio);
  return { audio, cached: false, key, file, voice };
}

export function voiceConfigured() {
  return !!KEY();
}
