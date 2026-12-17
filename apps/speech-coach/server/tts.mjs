// Pages와 로컬에서 같은 계약을 쓴다. 제공자 본문·요청문·키는 로그나 오류 응답에 담지 않는다.
import { EMO, MODELS, buildRequest, DEFAULT_VOICE_NAME, parseMarkup } from "./speech.mjs";

const base = "https://api.typecast.ai";
const headers = {
  "Cache-Control": "private, no-store",
  "X-Content-Type-Options": "nosniff",
  "Cross-Origin-Resource-Policy": "same-origin",
  Vary: "Origin",
};
const reply = (status, code, more = {}) =>
  Response.json({ ok: status === 200, code, ...more }, { status, headers });
class ServiceError extends Error {
  constructor(status, code) {
    super(code);
    this.status = status;
  }
}
const fail = (status, code) => {
  throw new ServiceError(status, code);
};
const bad = () => fail(400, "invalid");
const minute = 60000;
const limits = new Map();
// 한 인스턴스의 순간적인 연타만 완화한다. 분산 요청의 비용 상한은 제공자 한도에서 관리한다.
function limit(request) {
  const ip = request.headers.get("CF-Connecting-IP");
  if (!ip) return;
  const now = Date.now();
  if (limits.size >= 2048) {
    for (const [k, v] of limits) if (v.until <= now) limits.delete(k);
    if (limits.size >= 2048) limits.delete(limits.keys().next().value);
  }
  let row = limits.get(ip);
  if (!row || row.until <= now) {
    row = { count: 0, until: now + minute };
    limits.set(ip, row);
  }
  if (++row.count > 22) fail(429, "rate");
}

async function input(request) {
  if (!/^application\/json(?:\s*;|$)/i.test(request.headers.get("content-type") || "")) fail(415, "json");
  const cap = 8192;
  if (Number(request.headers.get("content-length")) > cap) fail(413, "too_long");
  const reader = request.body?.getReader();
  if (!reader) bad();
  const buf = new Uint8Array(cap);
  let length = 0;
  try {
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      if (length + value.length > cap) {
        await reader.cancel();
        fail(413, "too_long");
      }
      buf.set(value, length);
      length += value.length;
    }
  } finally {
    reader.releaseLock();
  }
  let data;
  try {
    data = JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(buf.subarray(0, length)));
  } catch {
    bad();
  }
  if (
    !data ||
    typeof data.text !== "string" ||
    !data.text.trim() ||
    Object.keys(data).some((k) => !["text", "emotion", "stage"].includes(k))
  )
    bad();
  const { text, emotion = "idle", stage = 1 } = data;
  if (text.length > 640) fail(413, "too_long");
  if (
    typeof emotion !== "string" ||
    !Object.hasOwn(EMO, emotion) ||
    !Number.isInteger(stage) ||
    stage < 1 ||
    stage > 5
  )
    bad();
  try {
    const split = parseMarkup(text);
    if (
      split.length > 28 ||
      split.reduce((n, s) => n + (s.duration_seconds || 0), 0) > 6 ||
      split.some((s) => s.text && /(?:\[\[|\]\]|<\||\|>|[\u0000-\u0008])/.test(s.text))
    )
      bad();
  } catch {
    bad();
  }
  return { text, emotion, stage };
}

async function upstream(fetcher, key, path, body, parent, consume) {
  const c = new AbortController();
  const abort = () => c.abort();
  if (parent?.aborted) abort();
  parent?.addEventListener("abort", abort, { once: true });
  const timer = setTimeout(abort, body ? 15000 : 6500);
  try {
    const r = await fetcher(base + path, {
      method: body ? "POST" : "GET",
      redirect: "error",
      signal: c.signal,
      headers: { "X-API-KEY": key, ...(body ? { "Content-Type": "application/json" } : {}) },
      body: body ? JSON.stringify(body) : undefined,
    });
    if (r.status === 401 || r.status === 403) fail(503, "auth");
    if (r.status === 429) fail(429, "rate");
    if (r.status === 402) fail(503, "quota");
    if (!r.ok) fail(502, r.status === 422 ? "format" : "upstream");
    return await consume(r);
  } catch (e) {
    if (e instanceof ServiceError) throw e;
    fail(c.signal.aborted ? 504 : 502, c.signal.aborted ? "timeout" : "upstream");
  } finally {
    clearTimeout(timer);
    parent?.removeEventListener("abort", abort);
  }
}

let cached;
async function haeun(fetcher, key, id, signal) {
  const fingerprint = new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(key))).join(
    ".",
  );
  if (
    cached?.until > Date.now() &&
    cached.id === id &&
    cached.fingerprint === fingerprint &&
    fetcher === cached.fetcher
  )
    return cached.voice;
  const list = await upstream(fetcher, key, "/v3/voices", null, signal, (r) => r.json());
  if (!Array.isArray(list)) fail(502, "format");
  const matches = list.filter(
    (v) => v?.voice_name?.kor === DEFAULT_VOICE_NAME && v.voice_id && (!id || v.voice_id === id),
  );
  // '하율'이나 임의의 첫 음성으로 대체하지 않는다. 동명이인은 서버의 고정 ID가 필요하다.
  if (matches.length !== 1) fail(503, matches.length ? "ambiguous" : "voice");
  const v = matches[0];
  if (!/^(tc|uc)_/.test(v.voice_id)) fail(502, "format");
  const model = MODELS.map((name) => v.models?.find((x) => x.version === name)).find(Boolean);
  if (!model) fail(503, "model");
  const voice = { voiceId: v.voice_id, model: model.version, emotions: model.emotions || ["normal"] };
  cached = { until: Date.now() + 10 * minute, fingerprint, id, voice, fetcher };
  return voice;
}

export async function serveSpeech(request, env, fetcher = fetch) {
  try {
    const origin = request.headers.get("Origin");
    const method = request.method;
    if (
      (origin && origin !== new URL(request.url).origin) ||
      (method === "POST" && !origin) ||
      request.headers.get("Sec-Fetch-Site") === "cross-site"
    )
      return reply(403, "origin");
    if (method !== "GET" && method !== "POST") return reply(405, "method");
    const params = method === "POST" ? await input(request) : null;
    const key = env.TYPECAST_API_KEY?.trim();
    if (!key) return reply(503, "unconfigured");
    limit(request);
    const voice = await haeun(fetcher, key, env.TYPECAST_VOICE_ID?.trim(), request.signal);
    if (!params) return reply(200, "ready", { voice: DEFAULT_VOICE_NAME });
    const plan = buildRequest(voice, params.text, params.emotion, params.stage);
    const audio = await upstream(fetcher, key, plan.path, plan.body, request.signal, async (r) => {
      if (Number(r.headers.get("content-length")) > 8000000) fail(502, "audio");
      const bytes = new Uint8Array(await r.arrayBuffer());
      if (bytes.length < 30 || bytes.length > 8000000) fail(502, "audio");
      const signature = String.fromCharCode(...bytes.slice(0, 12));
      const wav = signature.startsWith("RIFF") && signature.endsWith("WAVE");
      if (!wav && !signature.startsWith("ID3") && !(bytes[0] === 255 && (bytes[1] & 224) === 224))
        fail(502, "audio");
      return new Response(bytes, { headers: { ...headers, "Content-Type": wav ? "audio/wav" : "audio/mpeg" } });
    });
    return audio;
  } catch (e) {
    return e instanceof ServiceError ? reply(e.status, e.message) : reply(502, "upstream");
  }
}
