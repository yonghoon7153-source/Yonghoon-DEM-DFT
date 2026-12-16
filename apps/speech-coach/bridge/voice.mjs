// 용순이 음성 — Typecast API (목소리 '하율'). 키는 다리 서버 환경변수로만 받는다 (브라우저 번들에 안 들어간다).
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
export const CACHE_DIR = process.env.VOICE_CACHE_DIR ?? join(here, ".cache", "voice");
const KEY = () => process.env.TYPECAST_API_KEY ?? "";

// ── 감정 키 · 단계 → 파라미터 (docs/04 · 06 의 12 표정과 같은 이름) ──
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
};
/** 단계가 오를수록 감정 폭이 조금 커지고 말이 조금 빨라진다 (1단계 = 조심스러운 존댓말) */
export function voiceParams(emotion = "idle", stage = 1) {
  const lv = Math.max(1, Math.min(5, stage | 0 || 1));
  const [preset, base] = EMO[emotion] ?? EMO.idle;
  return {
    preset,
    intensity: +Math.min(2, base * (0.8 + 0.1 * lv)).toFixed(2), // 1단계 ×0.9 … 5단계 ×1.3
    tempo: +(0.94 + 0.03 * lv).toFixed(2), // 0.97 … 1.09
    pitch: emotion === "sleepy" ? -1 : 0,
  };
}

/** 표기 → 조각. 모르는 [[…]] 는 오류 (조용히 읽어 버리지 않는다) */
export function parseMarkup(text) {
  const out = [];
  let tone = null;
  const re = /\[\[([^\]]*)\]\]/g;
  let last = 0;
  let m;
  const push = (t) => {
    const s = t.replace(/\s+/g, " ").trim();
    if (s) out.push({ type: "tts", text: s, tone });
  };
  while ((m = re.exec(text))) {
    push(text.slice(last, m.index));
    last = re.lastIndex;
    const tag = m[1].trim();
    const p = /^pause\s+(\d+(?:\.\d+)?)$/.exec(tag);
    if (p) {
      const d = +p[1];
      if (!(d > 0 && d <= 10)) throw new Error(`쉼은 0초 초과 10초 이하: ${tag}`);
      out.push({ type: "pause", duration_seconds: d });
    } else if (["whisper", "tonedown", "toneup"].includes(tag)) tone = tag;
    else if (tag === "/") tone = null;
    else throw new Error(`모르는 표기: [[${tag}]]`);
  }
  push(text.slice(last));
  if (!out.some((s) => s.type === "tts")) throw new Error("읽을 글이 없음");
  const total = out.reduce((a, s) => a + (s.text?.length ?? 0), 0);
  if (total > 2000) throw new Error("글자 합 2000 초과");
  return out;
}

export function stripMarkup(text) {
  return text.replace(/\[\[[^\]]*\]\]/g, " ").replace(/\s+/g, " ").trim();
}

let voiceCache = null;
/** TYPECAST_VOICE_ID 가 없으면 이름(기본 '하율')으로 찾는다 · 쓸 모델과 그 목소리가 지원하는 감정을 같이 */
export async function resolveVoice() {
  if (voiceCache) return voiceCache;
  const want = process.env.TYPECAST_VOICE_NAME ?? "하율";
  const r = await fetch(`${API}/v3/voices`, { headers: { "X-API-KEY": KEY() } });
  if (!r.ok) throw new Error(`목소리 목록 ${r.status}`);
  const list = await r.json();
  const id = process.env.TYPECAST_VOICE_ID;
  const matches = list.filter((x) => (id ? x.voice_id === id : x.voice_name?.kor === want || x.voice_name?.eng === want));
  // 동명이 여럿이면: 최신 모델(ssfm-v31)을 지원하는 것 → 그다음 목록 순서. 고른 근거를 같이 돌려준다.
  matches.sort((a, b) => +!!b.models?.some((m) => m.version === "ssfm-v31") - +!!a.models?.some((m) => m.version === "ssfm-v31"));
  const v = matches[0];
  if (!v) throw new Error(id ? `TYPECAST_VOICE_ID 없음: ${id}` : `'${want}' 목소리를 못 찾음 — TYPECAST_VOICE_ID 를 직접 주세요`);
  const order = ["ssfm-v31", "ssfm-v30", "ssfm-v21"];
  const models = v.models ?? [];
  const pick = process.env.TYPECAST_MODEL ?? order.find((o) => models.some((m) => m.version === o)) ?? "ssfm-v30";
  const emotions = models.find((m) => m.version === pick)?.emotions ?? ["normal"];
  voiceCache = {
    voiceId: v.voice_id,
    name: v.voice_name?.kor ?? want,
    model: pick,
    emotions,
    matched: matches.length,
    candidates: matches.map((x) => `${x.voice_id} ${x.gender ?? ""}/${x.age ?? ""} [${(x.models ?? []).map((m) => m.version).join(",")}]`),
    byId: !!id,
  };
  return voiceCache;
}

export function buildRequest(voice, text, emotion, stage, volume = 100) {
  const p = voiceParams(emotion, stage);
  const ok = (e) => (voice.emotions.includes(e) ? e : "normal"); // 목소리가 지원 안 하면 normal
  const segs = parseMarkup(text).map((s) =>
    s.type === "pause"
      ? s
      : {
          type: "tts",
          voice_id: voice.voiceId,
          text: s.text,
          model: voice.model,
          language: "kor",
          prompt: { emotion_type: "preset", emotion_preset: ok(s.tone ?? p.preset), emotion_intensity: s.tone === "whisper" ? 1 : p.intensity },
          output: { audio_format: "mp3", audio_tempo: p.tempo, audio_pitch: p.pitch, volume },
        },
  );
  if (segs.length === 1) {
    const { type, ...one } = segs[0];
    return { path: "/v1/text-to-speech", body: one };
  }
  return { path: "/v1/text-to-speech/compose", body: { segments: segs } };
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
  const file = join(CACHE_DIR, `${key}.mp3`);
  try {
    return { audio: await readFile(file), cached: true, key };
  } catch {
    /* 없으면 만든다 */
  }
  const r = await fetch(API + req.path, {
    method: "POST",
    headers: { "X-API-KEY": KEY(), "content-type": "application/json" },
    body: JSON.stringify(req.body),
  });
  if (!r.ok) {
    const e = await r.json().catch(() => ({}));
    throw new Error(`Typecast ${r.status} ${e.error_code ?? ""}`.trim());
  }
  const audio = Buffer.from(await r.arrayBuffer());
  await mkdir(CACHE_DIR, { recursive: true });
  await writeFile(file, audio);
  return { audio, cached: false, key };
}

export function voiceConfigured() {
  return !!KEY();
}
