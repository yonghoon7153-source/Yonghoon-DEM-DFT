/**
 * Cloudflare Pages Function: /api/faq
 *
 * Interactive F&Q board (nihonchizu comments.ts security + battery Feedback.tsx UX):
 * - Per-note KV keys (`faq:v1:note:<id>`) so simultaneous new posts write independent keys and NEVER overwrite each other!
 * - Uses existing `env.FAQ_KV || env.REFRESH_KV` (zero extra Cloudflare setup required).
 * - Full common security headers on ALL responses + strict full-origin CSRF check + honeypot trap +
 *   salted SHA-256 IP rate limit (5/10min, 100/day) + constant-time `ADMIN_KEY` guard for resolve/delete.
 */

const NOTE_PREFIX = "faq:v1:note:";
const LEGACY_BOARD_KEY = "faq:v1:board";
const MAX_NOTES = 200;
const MAX_REPLIES_PER_NOTE = 50;
const MAX_BODY = 600;
const MAX_NAME = 20;
const PER_PERSON_10_MIN = 5;
const PER_DAY = 100;
const VALID_KINDS = new Set(["issue", "question", "idea"]);
const VALID_SCREENS = new Set(["", "home", "screener", "comic", "guide"]);

const HIDDEN_RE = /[\u0000-\u0008\u000B-\u001F\u007F-\u009F\u200B-\u200F\u202A-\u202E\u2060-\u2064\u2066-\u2069\uFEFF]/g;

const SEC_HEADERS = {
  "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
  "X-Content-Type-Options": "nosniff",
  "Referrer-Policy": "same-origin",
  "X-Frame-Options": "DENY",
  "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=(), usb=()",
  "Cross-Origin-Opener-Policy": "same-origin",
  "Cross-Origin-Resource-Policy": "same-origin",
  "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
};

function jsonResp(data, status = 200, extraHeaders = {}) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
      ...SEC_HEADERS,
      ...extraHeaders,
    },
  });
}

function getKv(env) {
  return (env && (env.FAQ_KV || env.REFRESH_KV)) || null;
}

function isStrictSameOrigin(request) {
  try {
    const reqUrl = new URL(request.url);
    const origin = (request.headers.get("Origin") || "").trim();
    if (origin) return new URL(origin).origin === reqUrl.origin;
    const referer = (request.headers.get("Referer") || "").trim();
    if (referer) return new URL(referer).origin === reqUrl.origin;
    return false;
  } catch {
    return false;
  }
}

function isAdmin(request, env) {
  const want = String((env && env.ADMIN_KEY) || "");
  const got = String(request.headers.get("x-admin-key") || "");
  if (!want || got.length !== want.length) return false;
  let diff = 0;
  for (let i = 0; i < want.length; i++) {
    diff |= want.charCodeAt(i) ^ got.charCodeAt(i);
  }
  return diff === 0;
}

function cleanText(val, maxLen, multiline) {
  let t = typeof val === "string" ? val : "";
  t = t.replace(/\r\n?/g, "\n").replace(/\t/g, " ").replace(HIDDEN_RE, "");
  t = multiline ? t.replace(/\n{3,}/g, "\n\n") : t.replace(/\n/g, " ");
  t = t.trim();
  return [...t].length > maxLen ? null : t;
}

async function personHash(request, env) {
  const ip = request.headers.get("cf-connecting-ip") || "unknown";
  const salt = String((env && env.ADMIN_KEY) || "todaykospi-faq");
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(`${ip}|${salt}`));
  return [...new Uint8Array(digest).slice(0, 12)]
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

function todayKeyKst() {
  const kst = new Date(Date.now() + 9 * 3600 * 1000);
  return kst.toISOString().slice(0, 10);
}

function makeNoteId(nowMs) {
  const randBytes = new Uint8Array(3);
  crypto.getRandomValues(randBytes);
  const randHex = [...randBytes].map((b) => b.toString(16).padStart(2, "0")).join("");
  return `${String(nowMs).padStart(13, "0")}_${randHex}`;
}

function validNoteId(id) {
  return typeof id === "string" && /^[0-9a-zA-Z_-]{1,40}$/.test(id);
}

function noteKey(id) {
  return `${NOTE_PREFIX}${id}`;
}

function sortItems(items) {
  return [...items].sort((a, b) => {
    const aRes = a.resolved_at ? 1 : 0;
    const bRes = b.resolved_at ? 1 : 0;
    if (aRes !== bRes) return aRes - bRes;
    return (Number(b.created_at) || 0) - (Number(a.created_at) || 0);
  });
}

async function listAllNotes(kv) {
  const listed = await kv.list({ prefix: NOTE_PREFIX, limit: MAX_NOTES });
  const keys = (listed && Array.isArray(listed.keys)) ? listed.keys : [];
  const fetched = await Promise.all(keys.map((k) => kv.get(k.name, { type: "json" })));
  const items = fetched.filter((x) => x && typeof x === "object" && x.id);

  // Backwards-compatible read of any legacy monolithic board entries
  if (items.length === 0) {
    const legacy = await kv.get(LEGACY_BOARD_KEY, { type: "json" });
    if (legacy && Array.isArray(legacy.items) && legacy.items.length > 0) {
      return sortItems(legacy.items.map((x) => ({ ...x, id: String(x.id) })));
    }
  }
  return sortItems(items);
}

async function checkAndBumpRateLimit(kv, request, env) {
  const now = Date.now();
  const cutoff = now - 10 * 60 * 1000;
  const hash = await personHash(request, env);
  const rlKey = `faq:v1:rl:${hash}`;
  const dayKey = `faq:v1:day:${todayKeyKst()}`;

  const [rlRaw, dayRaw] = await Promise.all([
    kv.get(rlKey, { type: "json" }),
    kv.get(dayKey),
  ]);

  const recent = Array.isArray(rlRaw && rlRaw.ts) ? rlRaw.ts.filter((t) => Number(t) > cutoff) : [];
  if (recent.length >= PER_PERSON_10_MIN) {
    return { ok: false, error: "slow-down", status: 429 };
  }

  const dayCount = Number(dayRaw) || 0;
  if (dayCount >= PER_DAY) {
    return { ok: false, error: "busy", status: 429 };
  }

  recent.push(now);
  await Promise.all([
    kv.put(rlKey, JSON.stringify({ ts: recent }), { expirationTtl: 600 }),
    kv.put(dayKey, String(dayCount + 1), { expirationTtl: 90000 }),
  ]);
  return { ok: true };
}

export async function onRequestGet({ request, env }) {
  const kv = getKv(env);
  if (!kv) return jsonResp({ enabled: false, error: "not-configured", items: [] }, 503);
  try {
    const items = await listAllNotes(kv);
    const url = new URL(request.url);
    if (url.searchParams.get("meta") === "1") {
      let latest = 0;
      let openCount = 0;
      for (const n of items) {
        if (!n.resolved_at) openCount += 1;
        const u = Number(n.updated_at || n.created_at || 0);
        if (u > latest) latest = u;
      }
      return jsonResp({
        enabled: true,
        open_count: openCount,
        total_count: items.length,
        latest_updated_at: latest,
      });
    }
    return jsonResp({
      enabled: true,
      admin: isAdmin(request, env),
      admin_configured: Boolean(env && env.ADMIN_KEY),
      items,
    });
  } catch {
    return jsonResp({ enabled: false, error: "server" }, 500);
  }
}

export async function onRequestPost({ request, env }) {
  if (!isStrictSameOrigin(request)) return jsonResp({ error: "forbidden" }, 403);
  const kv = getKv(env);
  if (!kv) return jsonResp({ error: "not-configured" }, 503);

  const len = Number(request.headers.get("content-length") || 0);
  if (len > 8192) return jsonResp({ error: "too-long" }, 413);

  let payload;
  try {
    payload = await request.json();
  } catch {
    return jsonResp({ error: "bad-request" }, 400);
  }
  if (!payload || typeof payload !== "object") {
    return jsonResp({ error: "bad-request" }, 400);
  }

  // Invisible honeypot trap
  if (typeof payload.website === "string" && payload.website.trim()) {
    return jsonResp({ ok: true }, 201);
  }

  const body = cleanText(payload.body, MAX_BODY, true);
  const author = cleanText(payload.name, MAX_NAME, false);
  if (body === null || author === null) return jsonResp({ error: "too-long" }, 400);
  if (!body) return jsonResp({ error: "empty" }, 400);

  try {
    const rl = await checkAndBumpRateLimit(kv, request, env);
    if (!rl.ok) return jsonResp({ error: rl.error }, rl.status);

    const now = Date.now();
    const adminMode = isAdmin(request, env);

    if (payload.action === "reply") {
      const nid = String(payload.note_id || "").trim();
      if (!validNoteId(nid)) return jsonResp({ error: "bad-request" }, 400);
      const target = await kv.get(noteKey(nid), { type: "json" });
      if (!target) return jsonResp({ error: "not-found" }, 404);
      if (!Array.isArray(target.replies)) target.replies = [];
      if (target.replies.length >= MAX_REPLIES_PER_NOTE) {
        return jsonResp({ error: "too-many-replies" }, 400);
      }
      const nextReplyId = target.replies.reduce((m, r) => Math.max(m, Number(r.id) || 0), 0) + 1;
      const reply = {
        id: nextReplyId,
        created_at: now,
        author: author || (adminMode ? "운영자" : ""),
        is_admin: adminMode,
        body,
      };
      target.replies.push(reply);
      target.updated_at = now;
      await kv.put(noteKey(nid), JSON.stringify(target));
      return jsonResp({ ok: true, note: target, reply }, 201);
    }

    const kind = VALID_KINDS.has(payload.kind) ? payload.kind : "question";
    const screen = typeof payload.screen === "string" && VALID_SCREENS.has(payload.screen) ? payload.screen : "";
    const nid = makeNoteId(now);
    const note = {
      id: nid,
      kind,
      screen,
      author: author || (adminMode ? "운영자" : ""),
      is_admin: adminMode,
      body,
      created_at: now,
      updated_at: now,
      resolved_at: null,
      replies: [],
    };
    // Write to an independent per-note KV key -> concurrent posts NEVER clobber each other!
    await kv.put(noteKey(nid), JSON.stringify(note));
    return jsonResp({ ok: true, note }, 201);
  } catch {
    return jsonResp({ error: "server" }, 500);
  }
}

export async function onRequestPatch({ request, env }) {
  if (!isStrictSameOrigin(request)) return jsonResp({ error: "forbidden" }, 403);
  const kv = getKv(env);
  if (!kv) return jsonResp({ error: "not-configured" }, 503);
  if (!(env && env.ADMIN_KEY)) return jsonResp({ error: "admin-not-configured" }, 403);
  if (!isAdmin(request, env)) return jsonResp({ error: "forbidden" }, 403);

  let payload;
  try {
    payload = await request.json();
  } catch {
    return jsonResp({ error: "bad-request" }, 400);
  }
  const nid = String((payload && payload.id) || "").trim();
  if (!validNoteId(nid) || typeof payload.resolved !== "boolean") {
    return jsonResp({ error: "bad-request" }, 400);
  }

  try {
    const target = await kv.get(noteKey(nid), { type: "json" });
    if (!target) return jsonResp({ error: "not-found" }, 404);
    const now = Date.now();
    target.resolved_at = payload.resolved ? (target.resolved_at || now) : null;
    target.updated_at = now;
    await kv.put(noteKey(nid), JSON.stringify(target));
    return jsonResp({ ok: true, note: target });
  } catch {
    return jsonResp({ error: "server" }, 500);
  }
}

export async function onRequestDelete({ request, env }) {
  if (!isStrictSameOrigin(request)) return jsonResp({ error: "forbidden" }, 403);
  const kv = getKv(env);
  if (!kv) return jsonResp({ error: "not-configured" }, 503);
  if (!(env && env.ADMIN_KEY)) return jsonResp({ error: "admin-not-configured" }, 403);
  if (!isAdmin(request, env)) return jsonResp({ error: "forbidden" }, 403);

  const url = new URL(request.url);
  const nid = String(url.searchParams.get("id") || "").trim();
  const replyId = url.searchParams.get("reply_id") ? Number(url.searchParams.get("reply_id")) : 0;
  if (!validNoteId(nid)) return jsonResp({ error: "bad-request" }, 400);

  try {
    const target = await kv.get(noteKey(nid), { type: "json" });
    if (!target) return jsonResp({ error: "not-found" }, 404);
    if (replyId > 0) {
      target.replies = (target.replies || []).filter((r) => Number(r.id) !== replyId);
      target.updated_at = Date.now();
      await kv.put(noteKey(nid), JSON.stringify(target));
      return jsonResp({ ok: true });
    }
    await kv.delete(noteKey(nid));
    return jsonResp({ ok: true });
  } catch {
    return jsonResp({ error: "server" }, 500);
  }
}

export async function onRequest() {
  return jsonResp({ error: "Method Not Allowed" }, 405, { Allow: "GET, POST, PATCH, DELETE" });
}
