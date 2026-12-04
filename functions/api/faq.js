/**
 * Cloudflare Pages Function: /api/faq
 *
 * Interactive F&Q board on 100% free Cloudflare KV (env.FAQ_KV || env.REFRESH_KV):
 * - ZERO shared hot-key writes on POST & SINGLE-KEY request idempotency:
 *   - Independent per-note keys (`faq:v1:note:<id>`) — deterministic `q_<sha>` when `request_id` is supplied
 *   - Independent per-reply keys (`faq:v1:reply:<noteId>:<rid>`) — deterministic `req_<sha>` when `request_id` is supplied
 *   - Independent per-event rate-limit keys (`faq:v1:ev:<date>:<personHash>:<id>`, TTL 25h)
 *   - NO separate receipt write after body persistence -> overlapping retries and partial failures
 *     NEVER create duplicate notes or replies!
 * - Tombstone-first deletions (`faq:v1:del:note:<id>`, `faq:v1:del:reply:<nid>:<rid>`) take precedence
 *   over BOTH new-format keys AND legacy `faq:v1:board` so resolved+deleted legacy notes NEVER resurrect.
 * - Status-separated bounded pagination (`status=all|open|resolved`, `limit`, `cursor`, `id=<single>`)
 *   + KV metadata & `faq:v1:resolved:<id>` markers keep EVERY request well under Cloudflare Workers'
 *   1,000 KV operations/invocation limit even at 1,000+ notes, while separating `total_count` from
 *   `displayed_count` and ensuring the newest resolved note is never crowded out by 200+ open notes.
 */

const NOTE_PREFIX = "faq:v1:note:";
const REPLY_PREFIX = "faq:v1:reply:";
const DEL_NOTE_PREFIX = "faq:v1:del:note:";
const DEL_REPLY_PREFIX = "faq:v1:del:reply:";
const RESOLVED_PREFIX = "faq:v1:resolved:";
const EVENT_PREFIX = "faq:v1:ev:";
const LEGACY_BOARD_KEY = "faq:v1:board";

const DEFAULT_PAGE_LIMIT = 50;
const MAX_PAGE_LIMIT = 100;
const MAX_SCAN_GETS = 250;
const MAX_REPLY_GETS = 300;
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

async function sha256Hex(text, bytes = 16) {
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return [...new Uint8Array(digest).slice(0, bytes)]
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

async function stableRequestTag(hash, action, targetId, reqId) {
  return sha256Hex(`${hash}|${action}|${targetId}|${reqId}`, 8);
}

function parseRevTsFromId(id) {
  const m = /^r(\d{13})_/.exec(String(id || ""));
  if (!m) return 0;
  return Math.max(0, MAX_TS - Number(m[1]));
}

async function personHash(request, env) {
  const ip = request.headers.get("cf-connecting-ip") || "unknown";
  const salt = String((env && env.ADMIN_KEY) || "todaykospi-faq");
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(`${ip}|${salt}`));
  return [...new Uint8Array(digest).slice(0, 12)]
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

function kstDateKey(offsetDays = 0) {
  const kst = new Date(Date.now() + 9 * 3600 * 1000 + offsetDays * 86400 * 1000);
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

function validRequestId(id) {
  return typeof id === "string" && /^[0-9a-zA-Z_-]{6,64}$/.test(id);
}

function noteKey(id) {
  return `${NOTE_PREFIX}${id}`;
}

function replyKey(noteId, replyId) {
  return `${REPLY_PREFIX}${noteId}:${replyId}`;
}

function delNoteKey(id) {
  return `${DEL_NOTE_PREFIX}${id}`;
}

function delReplyKey(noteId, replyId) {
  return `${DEL_REPLY_PREFIX}${noteId}:${replyId}`;
}

function resolvedMarkerKey(id) {
  return `${RESOLVED_PREFIX}${id}`;
}

function isRetryableKvError(err) {
  const status = Number((err && (err.status || err.statusCode)) || 0);
  if (status === 429 || status === 503 || status === 409) return true;
  const msg = String((err && err.message) || err || "").toLowerCase();
  return (
    msg.includes("429") ||
    msg.includes("rate") ||
    msg.includes("limit") ||
    msg.includes("too many") ||
    msg.includes("throttle") ||
    msg.includes("conflict")
  );
}

async function listAllEntries(kv, prefix, maxPages = 20) {
  const all = [];
  let cursor = undefined;
  for (let guard = 0; guard < maxPages; guard++) {
    const opts = cursor ? { prefix, limit: 1000, cursor } : { prefix, limit: 1000 };
    const page = await kv.list(opts);
    const keys = (page && Array.isArray(page.keys)) ? page.keys : [];
    for (const k of keys) {
      all.push({ name: k.name, metadata: k.metadata || null });
    }
    if (!page || page.list_complete !== false || !page.cursor) break;
    cursor = page.cursor;
  }
  return all;
}

async function listAllKeys(kv, prefix, maxPages = 20) {
  const entries = await listAllEntries(kv, prefix, maxPages);
  return entries.map((e) => e.name);
}

function normalizeNote(raw, sid, extraReplies, deletedReplyPairs) {
  const baseReplies = Array.isArray(raw.replies) ? raw.replies : [];
  const mergedMap = new Map();

  for (const r of baseReplies) {
    if (!r || typeof r !== "object") continue;
    const rid = String(r.id || "");
    if (!rid || deletedReplyPairs.has(`${sid}:${rid}`)) continue;
    mergedMap.set(rid, {
      id: rid,
      created_at: r.created_at,
      author: r.author || "",
      is_admin: Boolean(r.is_admin),
      body: r.body || "",
    });
  }
  for (const r of extraReplies || []) {
    if (!r || typeof r !== "object" || !r.id) continue;
    const rid = String(r.id);
    if (deletedReplyPairs.has(`${sid}:${rid}`)) continue;
    if (!mergedMap.has(rid)) {
      mergedMap.set(rid, {
        id: rid,
        created_at: r.created_at,
        author: r.author || "",
        is_admin: Boolean(r.is_admin),
        body: r.body || "",
      });
    }
  }

  const replies = [...mergedMap.values()].sort(
    (a, b) => (Number(a.created_at) || 0) - (Number(b.created_at) || 0)
  );
  let latestUpd = Math.max(Number(raw.updated_at) || 0, Number(raw.created_at) || 0);
  for (const r of replies) {
    const rt = Number(r.created_at) || 0;
    if (rt > latestUpd) latestUpd = rt;
  }

  const clean = {
    ...raw,
    id: sid,
    replies,
    updated_at: latestUpd,
  };
  delete clean._legacy;
  return clean;
}

/**
 * Lightweight index discovery (~6-7 KV ops even with 1,001+ notes!).
 * Does NOT fetch individual note or reply bodies.
 */
async function buildCatalog(kv) {
  const [noteEntries, replyEntries, delNoteEntries, delReplyEntries, resolvedEntries, legacy] =
    await Promise.all([
      listAllEntries(kv, NOTE_PREFIX),
      listAllEntries(kv, REPLY_PREFIX),
      listAllEntries(kv, DEL_NOTE_PREFIX),
      listAllEntries(kv, DEL_REPLY_PREFIX),
      listAllEntries(kv, RESOLVED_PREFIX),
      kv.get(LEGACY_BOARD_KEY, { type: "json" }),
    ]);

  const deletedNoteIds = new Set(delNoteEntries.map((e) => e.name.slice(DEL_NOTE_PREFIX.length)));
  const deletedReplyPairs = new Set(delReplyEntries.map((e) => e.name.slice(DEL_REPLY_PREFIX.length)));
  const resolvedMarkerIds = new Set(resolvedEntries.map((e) => e.name.slice(RESOLVED_PREFIX.length)));

  // Group live independent reply keys by parent note id
  const replyKeysByNote = new Map();
  let latestReplyMetaTs = 0;
  for (const re of replyEntries) {
    const tail = re.name.slice(REPLY_PREFIX.length);
    const sep = tail.indexOf(":");
    if (sep <= 0) continue;
    const nid = tail.slice(0, sep);
    const rid = tail.slice(sep + 1);
    if (deletedNoteIds.has(nid) || deletedReplyPairs.has(`${nid}:${rid}`)) continue;
    let arr = replyKeysByNote.get(nid);
    if (!arr) {
      arr = [];
      replyKeysByNote.set(nid, arr);
    }
    arr.push(re.name);
    const ts = Number((re.metadata && re.metadata.created_at) || 0);
    if (ts > latestReplyMetaTs) latestReplyMetaTs = ts;
  }

  // Build ordered catalog (newest-first via reverse-timestamp note keys, plus live legacy notes)
  const seenIds = new Set();
  const catalog = [];

  for (const ne of noteEntries) {
    const sid = ne.name.slice(NOTE_PREFIX.length);
    if (!sid || deletedNoteIds.has(sid) || seenIds.has(sid)) continue;
    seenIds.add(sid);
    let knownResolved = null;
    if (ne.metadata && typeof ne.metadata.resolved === "boolean") {
      knownResolved = ne.metadata.resolved;
    } else if (resolvedMarkerIds.has(sid)) {
      knownResolved = true;
    }
    const metaCreated = Number((ne.metadata && ne.metadata.created_at) || 0);
    const metaUpd = Number((ne.metadata && (ne.metadata.updated_at || ne.metadata.created_at)) || 0);
    const sortTs = metaCreated || parseRevTsFromId(sid) || MAX_TS;
    catalog.push({
      id: sid,
      key: ne.name,
      source: "kv",
      knownResolved,
      metaUpdatedAt: metaUpd,
      sortTs,
    });
  }

  if (legacy && Array.isArray(legacy.items)) {
    const legacySorted = [...legacy.items].sort(
      (a, b) => (Number(b && b.created_at) || 0) - (Number(a && a.created_at) || 0)
    );
    for (const ln of legacySorted) {
      if (!ln || typeof ln !== "object" || ln.id === undefined || ln.id === null) continue;
      const sid = String(ln.id);
      if (deletedNoteIds.has(sid) || seenIds.has(sid)) continue;
      seenIds.add(sid);
      const cTs = Number(ln.created_at) || 0;
      catalog.push({
        id: sid,
        source: "legacy",
        doc: ln,
        knownResolved: Boolean(ln.resolved_at),
        metaUpdatedAt: Math.max(Number(ln.updated_at) || 0, cTs),
        sortTs: cTs,
      });
    }
  }

  // Keep catalog strictly newest-first across reverse-ts keys, deterministic q_ keys, and legacy items
  catalog.sort((a, b) => (b.sortTs - a.sortTs) || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0));

  return {
    catalog,
    replyKeysByNote,
    deletedNoteIds,
    deletedReplyPairs,
    resolvedMarkerIds,
    latestReplyMetaTs,
  };
}

async function hydrateRepliesForNotes(kv, notes, replyKeysByNote, deletedReplyPairs) {
  const keysToFetch = [];
  const keyToNoteIdx = new Map();
  let budget = MAX_REPLY_GETS;

  for (let i = 0; i < notes.length; i++) {
    const rkeys = replyKeysByNote.get(notes[i].id) || [];
    for (const rk of rkeys) {
      if (budget <= 0) break;
      budget -= 1;
      keysToFetch.push(rk);
      keyToNoteIdx.set(rk, i);
    }
  }

  const fetched = keysToFetch.length
    ? await Promise.all(keysToFetch.map((k) => kv.get(k, { type: "json" })))
    : [];

  const extraByIdx = new Map();
  for (let j = 0; j < keysToFetch.length; j++) {
    const doc = fetched[j];
    if (!doc || typeof doc !== "object") continue;
    const idx = keyToNoteIdx.get(keysToFetch[j]);
    let arr = extraByIdx.get(idx);
    if (!arr) {
      arr = [];
      extraByIdx.set(idx, arr);
    }
    arr.push(doc);
  }

  return notes.map((n, idx) => normalizeNote(n, n.id, extraByIdx.get(idx) || [], deletedReplyPairs));
}

async function fetchEntryDoc(kv, entry, cache) {
  if (entry.source === "legacy") return entry.doc;
  if (cache.has(entry.id)) return cache.get(entry.id);
  const doc = await kv.get(entry.key, { type: "json" });
  cache.set(entry.id, doc);
  return doc;
}

/**
 * Bounded paginated note fetcher:
 * - Supports status = "open" | "resolved" | "all"
 * - Strictly bounds KV gets per invocation (<= MAX_SCAN_GETS + MAX_REPLY_GETS) so 1,001+ notes NEVER hit KV's 1,000-op cap!
 * - Separates total_count (actual non-deleted count across storage) from displayed_count!
 * - In status="all" mode, reserves separate slots for open AND resolved so 200 open notes NEVER crowd out the newest resolved note!
 */
async function queryBoard(kv, { status = "all", limit = DEFAULT_PAGE_LIMIT, cursor = 0 }) {
  const cat = await buildCatalog(kv);
  const { catalog, replyKeysByNote, deletedReplyPairs } = cat;
  const totalCount = catalog.length;
  const docCache = new Map();
  let readsUsed = 0;

  // Determine exact status counts if all entries already have knownResolved (metadata / markers / legacy)
  let knownOpen = 0;
  let knownResolved = 0;
  let unknownEntries = [];
  for (const e of catalog) {
    if (e.knownResolved === true) knownResolved += 1;
    else if (e.knownResolved === false) knownOpen += 1;
    else unknownEntries.push(e);
  }

  const readBounded = async (entry) => {
    if (entry.source === "legacy") return entry.doc;
    if (docCache.has(entry.id)) return docCache.get(entry.id);
    if (readsUsed >= MAX_SCAN_GETS) return undefined;
    readsUsed += 1;
    const doc = await fetchEntryDoc(kv, entry, docCache);
    if (doc && typeof doc === "object") {
      entry.knownResolved = Boolean(doc.resolved_at);
    }
    return doc;
  };

  if (status === "open" || status === "resolved") {
    const wantRes = status === "resolved";
    const collected = [];
    let scanIdx = Math.max(0, Math.min(cursor, totalCount));

    while (scanIdx < totalCount && collected.length < limit) {
      const e = catalog[scanIdx];
      if (e.knownResolved !== null && e.knownResolved !== wantRes) {
        scanIdx += 1;
        continue;
      }
      const doc = await readBounded(e);
      if (doc === undefined) break; // KV read budget reached -> caller continues with next_cursor!
      scanIdx += 1;
      if (!doc || typeof doc !== "object") continue;
      const isRes = Boolean(doc.resolved_at);
      if (isRes === wantRes) {
        collected.push({ ...doc, id: e.id });
      }
    }

    // Check if any more matching items could still exist after scanIdx
    let hasMore = false;
    for (let i = scanIdx; i < totalCount; i++) {
      const e = catalog[i];
      if (e.knownResolved === null || e.knownResolved === wantRes) {
        hasMore = true;
        break;
      }
    }

    const hydrated = await hydrateRepliesForNotes(kv, collected, replyKeysByNote, deletedReplyPairs);
    hydrated.sort((a, b) => (Number(b.created_at) || 0) - (Number(a.created_at) || 0));

    // Recompute counts with any newly discovered docs
    let exactOpen = 0;
    let exactRes = 0;
    let remainingUnknown = 0;
    for (const e of catalog) {
      if (e.knownResolved === true) exactRes += 1;
      else if (e.knownResolved === false) exactOpen += 1;
      else remainingUnknown += 1;
    }

    return {
      status,
      total_count: totalCount,
      displayed_count: hydrated.length,
      open_count: remainingUnknown === 0 ? exactOpen : null,
      resolved_count: remainingUnknown === 0 ? exactRes : null,
      counts_exact: remainingUnknown === 0,
      has_more: hasMore,
      next_cursor: hasMore ? String(scanIdx) : null,
      items: hydrated,
    };
  }

  // status === "all": reserve SEPARATE page budgets for open (up to limit) AND resolved (up to limit)!
  const openRaw = [];
  const resRaw = [];
  const openSeen = new Set();
  const resSeen = new Set();

  // Pass 1: Immediately fetch up to `limit` newest KNOWN-resolved entries (e.g. marked via metadata or faq:v1:resolved:)
  let resScanEnd = 0;
  for (let i = 0; i < totalCount && resRaw.length < limit; i++) {
    const e = catalog[i];
    resScanEnd = i + 1;
    if (e.knownResolved === true) {
      const doc = await readBounded(e);
      if (doc === undefined) break;
      if (doc && typeof doc === "object" && doc.resolved_at) {
        resRaw.push({ ...doc, id: e.id });
        resSeen.add(e.id);
      }
    }
  }

  // Pass 2: Scan from newest to fill up to `limit` open entries AND also discover any unindexed resolved entries
  // (e.g. raw KV-seeded notes without metadata/resolved marker!)
  let openScanEnd = 0;
  for (let i = 0; i < totalCount && openRaw.length < limit; i++) {
    const e = catalog[i];
    openScanEnd = i + 1;
    if (e.knownResolved === true) continue;
    const doc = await readBounded(e);
    if (doc === undefined) break;
    if (!doc || typeof doc !== "object") continue;
    if (doc.resolved_at) {
      if (!resSeen.has(e.id) && resRaw.length < limit) {
        resRaw.push({ ...doc, id: e.id });
        resSeen.add(e.id);
      }
    } else if (!openSeen.has(e.id)) {
      openRaw.push({ ...doc, id: e.id });
      openSeen.add(e.id);
    }
  }

  // Pass 3: If we still have budget and haven't found resolved items among unindexed raw notes yet,
  // continue bounded scan up to MAX_SCAN_GETS so a resolved note at position <= 250 is discovered cleanly!
  let tailScanEnd = openScanEnd;
  if (resRaw.length === 0 && unknownEntries.length > 0 && readsUsed < MAX_SCAN_GETS) {
    for (let i = openScanEnd; i < totalCount && resRaw.length < limit && readsUsed < MAX_SCAN_GETS; i++) {
      const e = catalog[i];
      tailScanEnd = i + 1;
      if (e.knownResolved !== null) continue;
      const doc = await readBounded(e);
      if (doc === undefined) break;
      if (doc && typeof doc === "object" && doc.resolved_at && !resSeen.has(e.id)) {
        resRaw.push({ ...doc, id: e.id });
        resSeen.add(e.id);
      }
    }
  }

  // Exact next unread index for open & resolved pagination (never skips or loops!)
  let openNextIdx = -1;
  let resNextIdx = -1;
  for (let i = 0; i < totalCount; i++) {
    const e = catalog[i];
    if (openNextIdx === -1 && !openSeen.has(e.id)) {
      if (e.knownResolved === false || (e.knownResolved === null && !docCache.has(e.id))) {
        openNextIdx = i;
      }
    }
    if (resNextIdx === -1 && !resSeen.has(e.id)) {
      if (e.knownResolved === true || (e.knownResolved === null && !docCache.has(e.id))) {
        resNextIdx = i;
      }
    }
    if (openNextIdx !== -1 && resNextIdx !== -1) break;
  }
  const openHasMore = openNextIdx !== -1;
  const resHasMore = resNextIdx !== -1;

  // Hydrate replies ONLY for displayed page items
  const combinedRaw = [...openRaw, ...resRaw];
  const combinedHydrated = await hydrateRepliesForNotes(
    kv,
    combinedRaw,
    replyKeysByNote,
    deletedReplyPairs
  );

  const openItems = combinedHydrated
    .filter((n) => !n.resolved_at)
    .sort((a, b) => (Number(b.created_at) || 0) - (Number(a.created_at) || 0));
  const resolvedItems = combinedHydrated
    .filter((n) => Boolean(n.resolved_at))
    .sort((a, b) => (Number(b.created_at) || 0) - (Number(a.created_at) || 0));
  const items = [...openItems, ...resolvedItems];

  let exactOpen = 0;
  let exactRes = 0;
  let remainingUnknown = 0;
  for (const e of catalog) {
    if (e.knownResolved === true) exactRes += 1;
    else if (e.knownResolved === false) exactOpen += 1;
    else remainingUnknown += 1;
  }

  const openNextCursor = openHasMore ? String(openNextIdx) : null;
  const resolvedNextCursor = resHasMore ? String(resNextIdx) : null;

  return {
    status: "all",
    total_count: totalCount,
    displayed_count: items.length,
    open_count: remainingUnknown === 0 ? exactOpen : openItems.length,
    resolved_count: remainingUnknown === 0 ? exactRes : resolvedItems.length,
    counts_exact: remainingUnknown === 0,
    has_more: openHasMore || resHasMore,
    open_has_more: openHasMore,
    open_next_cursor: openNextCursor,
    resolved_has_more: resHasMore,
    resolved_next_cursor: resolvedNextCursor,
    next_cursor: openNextCursor || resolvedNextCursor || null,
    open_items: openItems,
    resolved_items: resolvedItems,
    items,
  };
}

async function queryMeta(kv) {
  const cat = await buildCatalog(kv);
  const { catalog, latestReplyMetaTs } = cat;
  let openCount = 0;
  let resolvedCount = 0;
  let latest = latestReplyMetaTs;
  const unknowns = [];

  for (const e of catalog) {
    if (e.metaUpdatedAt > latest) latest = e.metaUpdatedAt;
    if (e.knownResolved === true) resolvedCount += 1;
    else if (e.knownResolved === false) openCount += 1;
    else unknowns.push(e);
  }

  let countsExact = unknowns.length === 0;
  if (unknowns.length > 0 && unknowns.length <= MAX_SCAN_GETS) {
    const docs = await Promise.all(unknowns.map((e) => kv.get(e.key, { type: "json" })));
    for (const d of docs) {
      if (!d || typeof d !== "object") continue;
      if (d.resolved_at) resolvedCount += 1;
      else openCount += 1;
      const u = Math.max(Number(d.updated_at) || 0, Number(d.created_at) || 0);
      if (u > latest) latest = u;
    }
    countsExact = true;
  } else if (unknowns.length > MAX_SCAN_GETS) {
    // Bounded probe of newest notes for latest_updated_at without exceeding KV limits
    const probe = unknowns.slice(0, 20);
    const docs = await Promise.all(probe.map((e) => kv.get(e.key, { type: "json" })));
    for (const d of docs) {
      if (!d || typeof d !== "object") continue;
      const u = Math.max(Number(d.updated_at) || 0, Number(d.created_at) || 0);
      if (u > latest) latest = u;
    }
  }

  return {
    enabled: true,
    open_count: countsExact ? openCount : null,
    resolved_count: countsExact ? resolvedCount : null,
    total_count: catalog.length,
    counts_exact: countsExact,
    latest_updated_at: latest,
  };
}

async function noteExists(kv, nid) {
  // Tombstone ALWAYS takes highest precedence over both new keys and legacy board!
  const tombstone = await kv.get(delNoteKey(nid));
  if (tombstone !== null && tombstone !== undefined) {
    return { found: false, deleted: true, note: null, legacy: false };
  }
  const direct = await kv.get(noteKey(nid), { type: "json" });
  if (direct && typeof direct === "object") {
    return { found: true, deleted: false, note: direct, legacy: false };
  }
  const legacy = await kv.get(LEGACY_BOARD_KEY, { type: "json" });
  if (legacy && Array.isArray(legacy.items)) {
    const hit = legacy.items.find((x) => String(x.id) === nid);
    if (hit) return { found: true, deleted: false, note: hit, legacy: true, legacyBoard: legacy };
  }
  return { found: false, deleted: false, note: null, legacy: false };
}

async function getSingleNote(kv, nid) {
  const found = await noteExists(kv, nid);
  if (!found.found) return null;
  const [replyKeys, delReplyEntries] = await Promise.all([
    listAllKeys(kv, `${REPLY_PREFIX}${nid}:`),
    listAllEntries(kv, `${DEL_REPLY_PREFIX}${nid}:`),
  ]);
  const delPairs = new Set(delReplyEntries.map((e) => e.name.slice(DEL_REPLY_PREFIX.length)));
  const liveReplyKeys = replyKeys.filter((rk) => {
    const rid = rk.slice(`${REPLY_PREFIX}${nid}:`.length);
    return !delPairs.has(`${nid}:${rid}`);
  });
  const extraReplies = liveReplyKeys.length
    ? (await Promise.all(liveReplyKeys.map((k) => kv.get(k, { type: "json" })))).filter(Boolean)
    : [];
  return normalizeNote(found.note, nid, extraReplies, delPairs);
}

/**
 * Contention-free rate limit:
 * Reads per-user & per-day event keys via kv.list(), then writes ONE unique immutable event key
 * (`faq:v1:ev:<today>:<hash>:<nowMs>_<rand>`) with TTL 25h.
 * NEVER writes to any shared counter key -> ZERO 1-write/sec Cloudflare KV contention!
 */
async function checkAndRecordEvent(kv, hash, stableTag) {
  const now = Date.now();
  const cutoff = now - 10 * 60 * 1000;
  const today = kstDateKey(0);
  const yesterday = kstDateKey(-1);

  const userTodayPrefix = `${EVENT_PREFIX}${today}:${hash}:`;
  const dayPrefix = `${EVENT_PREFIX}${today}:`;

  // Also check yesterday's user prefix near KST midnight (first 11 minutes of the day)
  const kstNow = new Date(now + 9 * 3600 * 1000);
  const nearMidnight = kstNow.getUTCHours() === 0 && kstNow.getUTCMinutes() < 11;

  const listPromises = [
    kv.list({ prefix: userTodayPrefix, limit: 100 }),
    kv.list({ prefix: dayPrefix, limit: PER_DAY + 1 }),
  ];
  if (nearMidnight) {
    listPromises.push(kv.list({ prefix: `${EVENT_PREFIX}${yesterday}:${hash}:`, limit: 100 }));
  }

  const results = await Promise.all(listPromises);
  const userTodayKeys = (results[0] && results[0].keys) || [];
  const dayKeys = (results[1] && results[1].keys) || [];
  const userYestKeys = (results[2] && results[2].keys) || [];

  const evKey = stableTag
    ? `${userTodayPrefix}req_${stableTag}`
    : `${userTodayPrefix}${String(now).padStart(13, "0")}_${randHex(6)}`;

  let recentCount = 0;
  let alreadyRecorded = false;
  for (const k of [...userTodayKeys, ...userYestKeys]) {
    if (stableTag && k.name === evKey) {
      alreadyRecorded = true;
      continue;
    }
    const metaTs = Number((k.metadata && k.metadata.ts) || 0);
    const tail = k.name.split(":").pop() || "";
    const keyTs = Number(tail.split("_")[0] || 0);
    const ts = metaTs || keyTs;
    if (ts > cutoff || (ts === 0 && tail.startsWith("req_"))) {
      recentCount += 1;
    }
  }
  if (!alreadyRecorded) {
    if (recentCount >= PER_PERSON_10_MIN) {
      return { ok: false, error: "slow-down", status: 429 };
    }
    if (dayKeys.length >= PER_DAY) {
      return { ok: false, error: "busy", status: 429 };
    }
    await kv.put(evKey, "1", { expirationTtl: 90000, metadata: { ts: now } });
  }
  return { ok: true };
}

async function removeFromLegacyBoard(kv, nid, replyId = null) {
  const legacy = await kv.get(LEGACY_BOARD_KEY, { type: "json" });
  if (!legacy || !Array.isArray(legacy.items)) return;
  let changed = false;
  if (replyId) {
    for (const item of legacy.items) {
      if (String(item.id) === nid && Array.isArray(item.replies)) {
        const before = item.replies.length;
        item.replies = item.replies.filter((r) => String(r.id) !== replyId);
        if (item.replies.length !== before) changed = true;
      }
    }
  } else {
    const before = legacy.items.length;
    legacy.items = legacy.items.filter((x) => String(x.id) !== nid);
    if (legacy.items.length !== before) changed = true;
  }
  if (changed) {
    await kv.put(LEGACY_BOARD_KEY, JSON.stringify(legacy));
  }
}

export async function onRequestGet({ request, env }) {
  const kv = getKv(env);
  if (!kv) return jsonResp({ enabled: false, error: "not-configured", items: [] }, 503);
  try {
    const url = new URL(request.url);

    // Single-note lookup (respects tombstones -> 404 after delete!)
    const singleId = String(url.searchParams.get("id") || "").trim();
    if (singleId) {
      if (!validId(singleId)) return jsonResp({ error: "bad-request" }, 400);
      const note = await getSingleNote(kv, singleId);
      if (!note) return jsonResp({ error: "not-found" }, 404);
      return jsonResp({
        enabled: true,
        admin: isAdmin(request, env),
        admin_configured: Boolean(env && env.ADMIN_KEY),
        note,
      });
    }

    if (url.searchParams.get("meta") === "1") {
      const meta = await queryMeta(kv);
      return jsonResp(meta);
    }

    const statusParam = String(url.searchParams.get("status") || "all").trim().toLowerCase();
    const status = (statusParam === "open" || statusParam === "resolved") ? statusParam : "all";
    const rawLimit = Number(url.searchParams.get("limit") || DEFAULT_PAGE_LIMIT);
    const limit = Number.isFinite(rawLimit)
      ? Math.max(1, Math.min(MAX_PAGE_LIMIT, Math.floor(rawLimit)))
      : DEFAULT_PAGE_LIMIT;
    const rawCursor = parseInt(String(url.searchParams.get("cursor") || "0"), 10);
    const cursor = Number.isFinite(rawCursor) && rawCursor > 0 ? rawCursor : 0;

    const board = await queryBoard(kv, { status, limit, cursor });
    return jsonResp({
      enabled: true,
      admin: isAdmin(request, env),
      admin_configured: Boolean(env && env.ADMIN_KEY),
      ...board,
    });
  } catch (err) {
    if (isRetryableKvError(err)) {
      return jsonResp({ enabled: false, error: "retry-later", retryable: true }, 429, { "Retry-After": "2" });
    }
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

  const rawReqId = String(payload.request_id || request.headers.get("x-request-id") || "").trim();
  const reqId = validRequestId(rawReqId) ? rawReqId : "";
  const isReplyAction = payload.action === "reply";
  let targetKey = "";
  let entityField = isReplyAction ? "reply" : "note";

  try {
    const hash = await personHash(request, env);
    const now = Date.now();
    const adminMode = isAdmin(request, env);

    if (isReplyAction) {
      const nid = String(payload.note_id || "").trim();
      if (!validId(nid)) return jsonResp({ error: "bad-request" }, 400);

      const stableTag = reqId ? await stableRequestTag(hash, "reply", nid, reqId) : "";
      const rid = stableTag ? `req_${stableTag}` : makeReplyId(now);
      targetKey = replyKey(nid, rid);

      // Single-key idempotency check BEFORE any write (eliminates separate receipt key completely!)
      if (stableTag) {
        const existingReply = await kv.get(targetKey, { type: "json" });
        if (existingReply && typeof existingReply === "object") {
          return jsonResp({ ok: true, idempotent: true, reply: existingReply }, 200);
        }
      }

      const found = await noteExists(kv, nid);
      if (!found.found) return jsonResp({ error: "not-found" }, 404);

      const existingReplyKeys = await listAllKeys(kv, `${REPLY_PREFIX}${nid}:`);
      const inlineCount = Array.isArray(found.note.replies) ? found.note.replies.length : 0;
      if (existingReplyKeys.length + inlineCount >= MAX_REPLIES_PER_NOTE) {
        return jsonResp({ error: "too-many-replies" }, 400);
      }

      const rl = await checkAndRecordEvent(kv, hash, stableTag);
      if (!rl.ok) {
        return jsonResp({ error: rl.error, retryable: true }, rl.status, { "Retry-After": "10" });
      }

      // Single authoritative entity write (NO subsequent receipt write that can partially fail!)
      const reply = {
        id: rid,
        note_id: nid,
        created_at: now,
        author: author || (adminMode ? "운영자" : ""),
        is_admin: adminMode,
        body,
      };
      await kv.put(targetKey, JSON.stringify(reply), {
        metadata: { id: rid, note_id: nid, created_at: now },
      });
      return jsonResp({ ok: true, reply }, 201);
    }

    const kind = VALID_KINDS.has(payload.kind) ? payload.kind : "question";
    const screen = typeof payload.screen === "string" && VALID_SCREENS.has(payload.screen) ? payload.screen : "";
    const stableTag = reqId ? await stableRequestTag(hash, "note", "", reqId) : "";
    const nid = stableTag ? `q_${stableTag}` : makeNoteId(now);
    targetKey = noteKey(nid);

    // Single-key idempotency check BEFORE any write!
    if (stableTag) {
      const existingNote = await kv.get(targetKey, { type: "json" });
      if (existingNote && typeof existingNote === "object") {
        return jsonResp({ ok: true, idempotent: true, note: existingNote }, 200);
      }
    }

    const rl = await checkAndRecordEvent(kv, hash, stableTag);
    if (!rl.ok) {
      return jsonResp({ error: rl.error, retryable: true }, rl.status, { "Retry-After": "10" });
    }

    // Single authoritative entity write (NO subsequent receipt write!)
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
    await kv.put(targetKey, JSON.stringify(note), {
      metadata: { id: nid, resolved: false, created_at: now, updated_at: now },
    });
    return jsonResp({ ok: true, note }, 201);
  } catch (err) {
    if (isRetryableKvError(err)) {
      // Overlapping retry with the exact same request_id may collide on targetKey/evKey after the winner wrote targetKey!
      if (reqId && targetKey) {
        try {
          const already = await kv.get(targetKey, { type: "json" });
          if (already && typeof already === "object") {
            return jsonResp({ ok: true, idempotent: true, [entityField]: already }, 200);
          }
        } catch {}
      }
      return jsonResp({ error: "retry-later", retryable: true }, 429, { "Retry-After": "2" });
    }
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
    const isRes = Boolean(target.resolved_at);

    // Migrate legacy note to independent note key AND sync resolved status marker!
    const ops = [
      kv.put(noteKey(nid), JSON.stringify(target), {
        metadata: {
          id: nid,
          resolved: isRes,
          created_at: Number(target.created_at) || now,
          updated_at: now,
        },
      }),
      isRes
        ? kv.put(resolvedMarkerKey(nid), "1", { metadata: { id: nid, updated_at: now } })
        : kv.delete(resolvedMarkerKey(nid)),
    ];
    await Promise.all(ops);

    if (found.legacy) {
      await removeFromLegacyBoard(kv, nid);
    }
    return jsonResp({ ok: true, note: target });
  } catch (err) {
    if (isRetryableKvError(err)) {
      return jsonResp({ error: "retry-later", retryable: true }, 429, { "Retry-After": "2" });
    }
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
    const now = Date.now();

    if (replyId) {
      if (!validId(replyId)) return jsonResp({ error: "bad-request" }, 400);
      // Write reply tombstone FIRST so it can never reappear from either new key or legacy inline array
      await Promise.all([
        kv.put(delReplyKey(nid, replyId), JSON.stringify({ deleted_at: now })),
        kv.delete(replyKey(nid, replyId)),
      ]);
      if (Array.isArray(found.note.replies) && found.note.replies.some((r) => String(r.id) === replyId)) {
        const updated = {
          ...found.note,
          id: nid,
          replies: found.note.replies.filter((r) => String(r.id) !== replyId),
          updated_at: now,
        };
        await kv.put(noteKey(nid), JSON.stringify(updated), {
          metadata: {
            id: nid,
            resolved: Boolean(updated.resolved_at),
            created_at: Number(updated.created_at) || now,
            updated_at: now,
          },
        });
      }
      await removeFromLegacyBoard(kv, nid, replyId);
      return jsonResp({ ok: true });
    }

    // Write note tombstone FIRST (highest precedence across BOTH new keys & legacy board!)
    const repKeys = await listAllKeys(kv, `${REPLY_PREFIX}${nid}:`);
    await Promise.all([
      kv.put(delNoteKey(nid), JSON.stringify({ deleted_at: now })),
      kv.delete(noteKey(nid)),
      kv.delete(resolvedMarkerKey(nid)),
      ...repKeys.map((rk) => kv.delete(rk)),
    ]);
    // Unconditionally clean legacy board entry even if note was previously migrated by PATCH!
    await removeFromLegacyBoard(kv, nid);
    return jsonResp({ ok: true });
  } catch (err) {
    if (isRetryableKvError(err)) {
      return jsonResp({ error: "retry-later", retryable: true }, 429, { "Retry-After": "2" });
    }
    return jsonResp({ error: "server" }, 500);
  }
}

export async function onRequest() {
  return jsonResp({ error: "Method Not Allowed" }, 405, { Allow: "GET, POST, PATCH, DELETE" });
}
