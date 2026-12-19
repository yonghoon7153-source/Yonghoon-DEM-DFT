/** 기본 목소리 = 이름 '하은' 조회 (사용자 결정 2026-12-16). 스튜디오 actor_id 는 API voice_id 가 아니라서 박아 두지 않는다. */
export const DEFAULT_VOICE_NAME = "하은";
export const MODELS = ["ssfm-v31", "ssfm-v30", "ssfm-v21"]; // 문서 enum (text-to-speech · compose 공통)
export const PRESETS = ["normal", "sad", "happy", "angry", "whisper", "toneup", "tonedown"]; // 문서 EmotionEnum

// ── 감정 키 · 단계 → 파라미터 (docs/06의 내부 신호 16종) ──
export const EMO = {
  idle: ["normal", 1.0],
  listening: ["normal", 0.9],
  nod: ["normal", 1.0],
  proud: ["happy", 0.82],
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
    if (s)
      out.push({
        type: "tts",
        text: s,
        tone: top()?.preset ?? null,
        intensity: [...stack].reverse().find((x) => x.intensity !== undefined)?.intensity,
      });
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
    else if (tag === "/" && stack.length) stack.pop();
    else throw new Error(`모르는 표기: [[${tag}]]`);
  }
  if (stack.length || out.length > 128) throw Error("감정 표기 확인");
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
  return text
    .replace(/\[\[[^\]]*\]\]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

const CATEGORY = /game|anime|animation|cartoon|게임|애니/i;
/** 목록에서 고른다 (순수 함수 · 시험 대상). id 가 있으면 id, 없으면 이름(기본 하은).
 *  동명이 여럿이면: 게임/애니 쓰임새 → ssfm-v31 지원 → 목록 순서. 없으면 후보를 보여 주고 실패. */
export function chooseVoice(list, { id, name } = {}) {
  const want = name ?? DEFAULT_VOICE_NAME;
  const matches = list.filter((x) =>
    id ? x.voice_id === id : x.voice_name?.kor === want || x.voice_name?.eng === want,
  );
  if (!matches.length) {
    const near = list.filter((x) => !id && (x.voice_name?.kor ?? "").includes(want.slice(0, 1))).slice(0, 15);
    const show = (near.length ? near : list.slice(0, 15))
      .map((x) => `${x.voice_name?.kor ?? x.voice_name?.eng}(${x.voice_id})`)
      .join(", ");
    throw new Error(
      id
        ? `voice_id 없음: ${id} (스튜디오 actor_id 가 아닌지 확인) · 후보: ${show}`
        : `'${want}' 이름이 목록에 없음 · 후보: ${show}`,
    );
  }
  const score = (x) =>
    (CATEGORY.test((x.use_cases ?? []).join(" ")) ? 2 : 0) +
    (x.models?.some((m) => m.version === "ssfm-v31") ? 1 : 0);
  const sorted = [...matches].sort((a, b) => score(b) - score(a));
  const v = sorted[0];
  const why = id
    ? "voice_id 지정"
    : `이름 '${want}' 일치 ${matches.length}개 중 ${matches.length > 1 ? "게임/애니 쓰임새 → ssfm-v31 → 목록 순서로" : "하나"}`;
  return { v, matches: sorted, why };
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
          prompt: {
            emotion_type: "preset",
            emotion_preset: ok(s.tone ?? p.preset),
            emotion_intensity: Math.min(INTENSITY_MAX, s.intensity ?? p.intensity),
          },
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
  if (s.type === "pause")
    return s.duration_seconds > 0 && s.duration_seconds <= 10 ? [] : ["pause duration_seconds 0<…≤10"];
  const e = [];
  if (!/^(tc|uc)_/.test(s.voice_id ?? "")) e.push("voice_id 는 tc_/uc_ 로 시작");
  if (!MODELS.includes(s.model)) e.push(`model 비었거나 enum 밖 (${JSON.stringify(s.model)})`);
  if (!s.text || s.text.length > 2000) e.push("text 1–2000자");
  const p = s.prompt;
  if (
    p &&
    (p.emotion_type !== "preset" ||
      !PRESETS.includes(p.emotion_preset) ||
      !(p.emotion_intensity >= 0 && p.emotion_intensity <= 2))
  )
    e.push("prompt preset/intensity 0–2");
  const o = s.output ?? {};
  if (o.volume !== undefined && !(Number.isInteger(o.volume) && o.volume >= 0 && o.volume <= 200))
    e.push("volume 정수 0–200");
  if (
    o.audio_pitch !== undefined &&
    !(Number.isInteger(o.audio_pitch) && o.audio_pitch >= -12 && o.audio_pitch <= 12)
  )
    e.push("audio_pitch 정수 −12–12");
  if (o.audio_tempo !== undefined && !(o.audio_tempo >= 0.5 && o.audio_tempo <= 2)) e.push("audio_tempo 0.5–2");
  if (o.audio_format !== undefined && !["wav", "mp3"].includes(o.audio_format)) e.push("audio_format wav|mp3");
  return e;
}
