/**
 * Cloudflare Pages Function: /api/faq
 *
 * Interactive F&Q board on 100% free Cloudflare KV (env.FAQ_KV || env.REFRESH_KV):
 * - Independent per-note keys (`faq:v1:note:<revTs>_<rand>`) AND independent per-reply keys
 *   (`faq:v1:reply:<noteId>:<ts>_<rand>`) so simultaneous new posts AND simultaneous replies to the
 *   SAME note write completely distinct keys and NEVER overwrite each other!
 * - Full cursor pagination (`listAllKeys`) + reverse-timestamp ordering guarantees newest notes
 *   are ALWAYS returned even past 200+ items.
 * - Legacy single-key `faq:v1:board` items are merged (never hidden when new-format notes appear).
 * - Full common security headers on ALL responses + strict full-origin CSRF check + honeypot +
 *   salted SHA-256 IP rate limit (5/10min, 100/day) + constant-time `ADMIN_KEY` guard for resolve/delete.
 */

const NOTE_PREFIX = "faq:v1:note:";
const REPLY_PREFIX = "faq:v1:reply:";
const LEGACY_BOARD_KEY = "faq:v1:board";
const MAX_RETURN_NOTES = 200;
const MAX_REPLIES_PER_NOTE = 50;
const MAX_BODY = 600;
const MAX_NAME = 20;
const PER_PERSON_10_MIN = 5;
const PER_DAY = 100;
const MAX_TS = 9999999999999;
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

function randHex(bytes = 4) {
  const buf = new Uint8Array(bytes);
  crypto.getRandomValues(buf);
  return [...buf].map((b) => b.toString(16).padStart(2, "0")).join("");
}

// Reverse-timestamp note ID so lexicographical KV list() yields NEWEST notes first!
function makeNoteId(nowMs) {
  const rev = String(Math.max(0, MAX_TS - nowMs)).padStart(13, "0");
  return `r${rev}_${randHex(3)}`;
}

// Chronological reply ID so replies sort naturally oldest -> newest
function makeReplyId(nowMs) {
  return `${String(nowMs).padStart(13, "0")}_${randHex(3)}`;
}

function validId(id) {
  return typeof id === "string" && /^[0-9a-zA-Z_-]{1,48}$/.test(id);
}

function noteKey(id) {
  return `${NOTE_PREFIX}${id}`;
}

function replyKey(noteId, replyId) {
  return `${REPLY_PREFIX}${noteId}:${replyId}`;
}

async function listAllKeys(kv, prefix) {
  const all = [];
  let cursor = undefined;
  for (let guard = 0; guard < 30; guard++) {
    const opts = cursor ? { prefix, limit: 1000, cursor } : { prefix, limit: 1000 };
    const page = await kv.list(opts);
    const keys = (page && Array.isArray(page.keys)) ? page.keys : [];
    for (const k of keys) all.push(k.name);
    if (!page || page.list_complete !== false || !page.cursor) break;
    cursor = page.cursor;
  }
  return all;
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
  // 1. Follow full KV cursor pagination across notes, replies, AND legacy monolithic board!
  const [noteKeyNames, replyKeyNames, legacy] = await Promise.all([
    listAllKeys(kv, NOTE_PREFIX),
    listAllKeys(kv, REPLY_PREFIX),
    kv.get(LEGACY_BOARD_KEY, { type: "json" }),
  ]);

  const [noteDocs, replyDocs] = await Promise.all([
    Promise.all(noteKeyNames.map((k) => kv.get(k, { type: "json" }))),
    Promise.all(replyKeyNames.map((k) => kv.get(k, { type: "json" }))),
  ]);

  // Index notes by string ID (new-format notes take precedence over legacy IDs)
  const byId = new Map();
  for (const n of noteDocs) {
    if (n && typeof n === "object" && n.id) {
      const sid = String(n.id);
      byId.set(sid, { ...n, id: sid, replies: Array.isArray(n.replies) ? [...n.replies] : [] });
    }
  }

  // Merge legacy board notes so old notes NEVER disappear when new-format notes are created!
  if (legacy && Array.isArray(legacy.items)) {
    for (const ln of legacy.items) {
      if (ln && typeof ln === "object" && ln.id !== undefined && ln.id !== null) {
        const sid = String(ln.id);
        if (!byId.has(sid)) {
          byId.set(sid, {
            ...ln,
            id: sid,
            _legacy: true,
            replies: Array.isArray(ln.replies) ? [...ln.replies] : [],
          });
        }
      }
    }
  }

  // Merge independent reply keys onto their parent note (deduplicated by reply id)
  for (const rep of replyDocs) {
    if (!rep || typeof rep !== "object" || !rep.note_id || !rep.id) continue;
    const parent = byId.get(String(rep.note_id));
    if (!parent) continue;
    const rid = String(rep.id);
    if (!parent.replies.some((r) => String(r.id) === rid)) {
      parent.replies.push({
        id: rid,
        created_at: rep.created_at,
        author: rep.author || "",
        is_admin: Boolean(rep.is_admin),
        body: rep.body || "",
      });
    }
  }

  // Sort replies chronologically and compute effective updated_at (including reply timestamps)
  const merged = [];
  for (const n of byId.values()) {
    n.replies.sort((a, b) => (Number(a.created_at) || 0) - (Number(b.created_at) || 0));
    let latestUpd = Math.max(Number(n.updated_at) || 0, Number(n.created_at) || 0);
    for (const r of n.replies) {
      const rt = Number(r.created_at) || 0;
      if (rt > latestUpd) latestUpd = rt;
    }
    n.updated_at = latestUpd;
    const cleanNote = { ...n };
    delete cleanNote._legacy;
    merged.push(cleanNote);
  }

  // Return newest-first (open first, then resolved), capped cleanly at MAX_RETURN_NOTES
  return sortItems(merged).slice(0, MAX_RETURN_NOTES);
}

async function noteExists(kv, nid) {
  const direct = await kv.get(noteKey(nid), { type: "json" });
  if (direct && typeof direct === "object") return { found: true, note: direct, legacy: false };
  const legacy = await kv.get(LEGACY_BOARD_KEY, { type: "json" });
  if (legacy && Array.isArray(legacy.items)) {
    const hit = legacy.items.find((x) => String(x.id) === nid);
    if (hit) return { found: true, note: hit, legacy: true, legacyBoard: legacy };
  }
  return { found: false, note: null, legacy: false };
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
      if (!validId(nid)) return jsonResp({ error: "bad-request" }, 400);
      const found = await noteExists(kv, nid);
      if (!found.found) return jsonResp({ error: "not-found" }, 404);

      const existingReplyKeys = await listAllKeys(kv, `${REPLY_PREFIX}${nid}:`);
      const inlineCount = Array.isArray(found.note.replies) ? found.note.replies.length : 0;
      if (existingReplyKeys.length + inlineCount >= MAX_REPLIES_PER_NOTE) {
        return jsonResp({ error: "too-many-replies" }, 400);
      }

      // Independent per-reply KV key -> simultaneous replies to the SAME note NEVER clobber each other!
      const rid = makeReplyId(now);
      const reply = {
        id: rid,
        note_id: nid,
        created_at: now,
        author: author || (adminMode ? "운영자" : ""),
        is_admin: adminMode,
        body,
      };
      await kv.put(replyKey(nid, rid), JSON.stringify(reply));
      return jsonResp({ ok: true, reply }, 201);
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
  if (!validId(nid) || typeof payload.resolved !== "boolean") {
    return jsonResp({ error: "bad-request" }, 400);
  }

  try {
    const found = await noteExists(kv, nid);
    if (!found.found) return jsonResp({ error: "not-found" }, 404);
    const now = Date.now();
    const target = { ...found.note, id: nid };
    target.resolved_at = payload.resolved ? (target.resolved_at || now) : null;
    target.updated_at = now;
    // Migrate legacy note to independent note key seamlessly if patched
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
  const replyId = String(url.searchParams.get("reply_id") || "").trim();
  if (!validId(nid)) return jsonResp({ error: "bad-request" }, 400);

  try {
    const found = await noteExists(kv, nid);
    if (!found.found) return jsonResp({ error: "not-found" }, 404);

    if (replyId) {
      if (!validId(replyId)) return jsonResp({ error: "bad-request" }, 400);
      await kv.delete(replyKey(nid, replyId));
      // Also clean any legacy inline reply with matching id
      if (Array.isArray(found.note.replies) && found.note.replies.some((r) => String(r.id) === replyId)) {
        const updated = {
          ...found.note,
          id: nid,
          replies: found.note.replies.filter((r) => String(r.id) !== replyId),
          updated_at: Date.now(),
        };
        await kv.put(noteKey(nid), JSON.stringify(updated));
      }
      return jsonResp({ ok: true });
    }

    // Delete note + all its independent reply keys + clean legacy board entry if present
    const repKeys = await listAllKeys(kv, `${REPLY_PREFIX}${nid}:`);
    await Promise.all([
      kv.delete(noteKey(nid)),
      ...repKeys.map((rk) => kv.delete(rk)),
    ]);
    if (found.legacy && found.legacyBoard && Array.isArray(found.legacyBoard.items)) {
      found.legacyBoard.items = found.legacyBoard.items.filter((x) => String(x.id) !== nid);
      await kv.put(LEGACY_BOARD_KEY, JSON.stringify(found.legacyBoard));
    }
    return jsonResp({ ok: true });
  } catch {
    return jsonResp({ error: "server" }, 500);
  }
}

export async function onRequest() {
  return jsonResp({ error: "Method Not Allowed" }, 405, { Allow: "GET, POST, PATCH, DELETE" });
}
