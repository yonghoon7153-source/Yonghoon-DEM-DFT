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
import { MODELS, DEFAULT_VOICE_NAME, chooseVoice, buildRequest } from "../server/speech.mjs";
export * from "../server/speech.mjs";
let voiceCache = null;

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
    throw new Error(`Typecast ${r.status}`);
  }
  const audio = Buffer.from(await r.arrayBuffer());
  await mkdir(CACHE_DIR, { recursive: true });
  await writeFile(file, audio);
  return { audio, cached: false, key, file, voice };
}

export function voiceConfigured() {
  return !!KEY();
}
