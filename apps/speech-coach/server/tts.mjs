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
  constructor(status, code, detail = {}) {
    super(code);
    this.status = status;
    this.detail = detail;
  }
}
const fail = (status, code, detail) => {
  throw new ServiceError(status, code, detail);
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

// Content-Length가 없거나 실제 길이와 달라도 정해진 크기까지만 읽는다.
async function readBytes(response, cap) {
  if (Number(response.headers.get("content-length")) > cap) {
    await response.body?.cancel().catch(() => {});
    return null;
  }
  const reader = response.body?.getReader();
  if (!reader) return new Uint8Array();
  const chunks = [];
  let length = 0;
  try {
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      length += value.byteLength;
      if (length > cap) {
        await reader.cancel().catch(() => {});
        return null;
      }
      chunks.push(value);
    }
  } finally {
    reader.releaseLock();
  }
  if (chunks.length === 1) return chunks[0];
  const result = new Uint8Array(length);
  let offset = 0;
  for (const chunk of chunks) {
    result.set(chunk, offset);
    offset += chunk.byteLength;
  }
  return result;
}

async function input(request) {
  if (!/^application\/json(?:\s*;|$)/i.test(request.headers.get("content-type") || "")) fail(415, "json");
  const buf = await readBytes(request, 8192);
  if (!buf) fail(413, "too_long");
  let data;
  try {
    data = JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(buf));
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

function setting(value) {
  if (typeof value !== "string") return "";
  return value
    .trim()
    .replace(/^(['"])([\s\S]*)\1$/, "$2")
    .trim();
}

// Typecast ErrorResponse 중 공개 가능한 고정 코드만 통과시킨다. 원문과 헤더는 전달하지 않는다.
const typecastCodes = new Map([
  ["AUTH_TOKEN_INVALID", "auth"],
  ["CREDIT_INSUFFICIENT", "quota"],
  ["INVALID_VOICE_ID", "voice"],
  ["VOICE_NOT_FOUND", "voice"],
  ["VALIDATION_ERROR", "format"],
  ["TEXT_NOT_SYNTHESIZABLE", "text"],
  ["RATE_LIMIT_EXCEEDED", "rate"],
]);

async function upstreamFailure(r, isSpeech) {
  const detail = { upstreamStatus: r.status };
  if (r.status >= 300 && r.status < 400) {
    await r.body?.cancel().catch(() => {});
    fail(503, "redirect", detail);
  }
  let providerCode;
  try {
    const bytes = await readBytes(r, 8192);
    if (bytes?.length) providerCode = JSON.parse(new TextDecoder().decode(bytes))?.error_code;
  } catch {
    // HTML 오류 페이지나 잘린 본문이면 HTTP 상태만 쓴다.
  }
  if (typecastCodes.has(providerCode)) detail.providerCode = providerCode;
  const byStatus = {
    400: "format",
    401: "auth",
    402: "quota",
    403: "forbidden",
    404: isSpeech ? "voice" : "endpoint",
    408: "timeout",
    422: "format",
    429: "rate",
    504: "timeout",
  };
  const code = typecastCodes.get(providerCode) || byStatus[r.status] || "upstream";
  // 기본 도메인과 달리 커스텀 도메인에서 502/504는 Cloudflare HTML로 대체될 수 있다.
  const status = code === "rate" ? 429 : code === "format" || code === "text" ? 422 : 503;
  fail(status, code, detail);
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
      // fetch_redirect_error 미지원 workerd는 "error"에서 전송 전 예외가 난다.
      // manual로 받은 모든 3xx는 거절한다. 다른 주소로 키나 대사를 재전송하지 않는다.
      redirect: "manual",
      signal: c.signal,
      headers: {
        "X-API-KEY": key,
        Accept: body ? "audio/mpeg, audio/wav, application/json" : "application/json",
        ...(body ? { "Content-Type": "application/json" } : {}),
      },
      body: body ? JSON.stringify(body) : undefined,
    });
    if (!r.ok) await upstreamFailure(r, !!body);
    return await consume(r);
  } catch (e) {
    if (c.signal.aborted || e?.name === "AbortError") fail(503, "timeout");
    if (e instanceof ServiceError) throw e;
    fail(503, "unreachable");
  } finally {
    clearTimeout(timer);
    parent?.removeEventListener("abort", abort);
  }
}

let cached;
async function haeun(fetcher, key, id, signal) {
  const fingerprint = new Uint8Array(
    await crypto.subtle.digest("SHA-256", new TextEncoder().encode(key)),
  ).join(".");
  if (
    cached?.until > Date.now() &&
    cached.id === id &&
    cached.fingerprint === fingerprint &&
    fetcher === cached.fetcher
  )
    return cached.voice;
  const list = await upstream(fetcher, key, "/v3/voices", null, signal, async (r) => {
    const bytes = await readBytes(r, 4_000_000);
    if (!bytes?.length) fail(503, "catalog");
    try {
      return JSON.parse(new TextDecoder().decode(bytes));
    } catch {
      fail(503, "catalog");
    }
  });
  if (!Array.isArray(list)) fail(503, "catalog");
  const matches = list.filter(
    (v) => v?.voice_name?.kor === DEFAULT_VOICE_NAME && v.voice_id && (!id || v.voice_id === id),
  );
  // '하율'이나 임의의 첫 음성으로 대체하지 않는다. 동명이인은 서버의 고정 ID가 필요하다.
  if (matches.length !== 1) fail(503, matches.length ? "ambiguous" : "voice");
  const v = matches[0];
  if (!/^(tc|uc)_/.test(v.voice_id) || !Array.isArray(v.models)) fail(503, "catalog");
  const model = MODELS.map((name) => v.models.find((x) => x?.version === name)).find(Boolean);
  if (!model) fail(503, "model");
  if (model.emotions != null && !Array.isArray(model.emotions)) fail(503, "catalog");
  const voice = { voiceId: v.voice_id, model: model.version, emotions: model.emotions || ["normal"] };
  cached = { until: Date.now() + 10 * minute, fingerprint, id, voice, fetcher };
  return voice;
}

export async function serveSpeech(request, env, fetcher = fetch, recordings = null) {
  let phase;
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
    const key = setting(env.TYPECAST_API_KEY);
    // Only the beta adapter supplies a verified recording library. It cannot
    // mask an authentication or synthesis error on a configured service.
    if (!key && recordings) {
      if (!params) return reply(200, "recorded", { voice: DEFAULT_VOICE_NAME });
      const clip = recordings(params);
      if (!clip) return reply(404, "not_recorded");
      return new Response(clip, { headers: { ...headers, "Content-Type": "audio/mpeg",
        "X-Voice-Source": "haeun-recording" } });
    }
    if (!key) return reply(503, "unconfigured");
    if (!/^[\x21-\x7e]+$/.test(key) || /['"]/.test(key)) return reply(503, "key_format");
    limit(request);
    phase = "voices";
    const voice = await haeun(fetcher, key, setting(env.TYPECAST_VOICE_ID), request.signal);
    if (!params) return reply(200, "ready", { voice: DEFAULT_VOICE_NAME });
    phase = "synthesis";
    const plan = buildRequest(voice, params.text, params.emotion, params.stage);
    const audio = await upstream(fetcher, key, plan.path, plan.body, request.signal, async (r) => {
      const type = r.headers.get("content-type")?.split(";")[0].trim().toLowerCase();
      if (
        type &&
        !["audio/mpeg", "audio/mp3", "audio/wav", "audio/x-wav", "application/octet-stream"].includes(type)
      ) {
        await r.body?.cancel().catch(() => {});
        fail(503, "audio");
      }
      const bytes = await readBytes(r, 8_000_000);
      if (!bytes || bytes.length < 30) fail(503, "audio");
      const signature = String.fromCharCode(...bytes.slice(0, 12));
      const wav = signature.startsWith("RIFF") && signature.endsWith("WAVE");
      if (!wav && !signature.startsWith("ID3") && !(bytes[0] === 255 && (bytes[1] & 224) === 224))
        fail(503, "audio");
      return new Response(bytes, {
        headers: { ...headers, "Content-Type": wav ? "audio/wav" : "audio/mpeg" },
      });
    });
    return audio;
  } catch (e) {
    if (e instanceof ServiceError) return reply(e.status, e.message, { phase, ...e.detail });
    return reply(500, "internal", { phase });
  }
}
