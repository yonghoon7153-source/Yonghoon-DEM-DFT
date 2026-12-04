import assert from "node:assert/strict";
import * as faq from "../functions/api/faq.js";

/**
 * Strict Cloudflare Workers KV simulator:
 * - Enforces 1 write/sec per individual key (throws HTTP 429 error on same-key collision within 1000ms)
 * - Enforces hard 1,000 KV operations per invocation ceiling (throws fatal error if exceeded)
 * - Supports optional `dropMetadata` mode to verify resilience even when raw keys lack KV metadata
 */
class StrictMockKV {
  constructor({ enforcePerKeyRateLimit = true, maxOpsPerInvocation = 1000, dropMetadata = false } = {}) {
    this.store = new Map(); // key -> { value: string, metadata: any }
    this.lastWriteMs = new Map(); // key -> epoch ms
    this.enforcePerKeyRateLimit = enforcePerKeyRateLimit;
    this.maxOpsPerInvocation = maxOpsPerInvocation;
    this.dropMetadata = dropMetadata;
    this.ops = 0;
    this.nowMs = 1796400000000;
  }

  resetOps() {
    this.ops = 0;
  }

  _bumpOp() {
    this.ops += 1;
    if (this.ops > this.maxOpsPerInvocation) {
      throw new Error(`KV invocation limit exceeded (${this.ops} > ${this.maxOpsPerInvocation})`);
    }
  }

  seedRaw(key, value, metadata = null) {
    this.store.set(key, { value: String(value), metadata: this.dropMetadata ? null : metadata });
  }

  async get(key, opts = {}) {
    this._bumpOp();
    const rec = this.store.get(key);
    if (!rec) return null;
    if (opts && opts.type === "json") {
      return JSON.parse(rec.value);
    }
    return rec.value;
  }

  async put(key, value, opts = {}) {
    this._bumpOp();
    if (this.enforcePerKeyRateLimit) {
      const prev = this.lastWriteMs.get(key);
      if (prev !== undefined && (this.nowMs - prev) < 1000) {
        const err = new Error(`429 Too Many Requests: write limit exceeded for key ${key}`);
        err.status = 429;
        throw err;
      }
      this.lastWriteMs.set(key, this.nowMs);
    }
    const meta = this.dropMetadata ? null : (opts && opts.metadata ? opts.metadata : null);
    this.store.set(key, { value: String(value), metadata: meta });
  }

  async delete(key) {
    this._bumpOp();
    this.store.delete(key);
  }

  async list({ prefix = "", limit = 1000, cursor = undefined } = {}) {
    this._bumpOp();
    const matched = [...this.store.entries()]
      .filter(([k]) => k.startsWith(prefix))
      .sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0));
    const start = cursor ? Number(cursor) : 0;
    const slice = matched.slice(start, start + limit);
    const nextIdx = start + slice.length;
    const list_complete = nextIdx >= matched.length;
    return {
      keys: slice.map(([name, rec]) => ({ name, metadata: rec.metadata })),
      list_complete,
      cursor: list_complete ? undefined : String(nextIdx),
    };
  }
}

const ORIGIN = "https://todaykospi.bmlwork.kr";
const ADMIN_KEY = "test-admin-secret-key";

function makeReq(method, path, { body = null, admin = false, ip = "203.0.113.10" } = {}) {
  const headers = {
    Origin: ORIGIN,
    "cf-connecting-ip": ip,
  };
  if (admin) headers["x-admin-key"] = ADMIN_KEY;
  if (body !== null) headers["content-type"] = "application/json";
  return new Request(`${ORIGIN}${path}`, {
    method,
    headers,
    body: body !== null ? JSON.stringify(body) : undefined,
  });
}

async function testConcurrentRepliesUnderPerKeyWriteLimit() {
  const kv = new StrictMockKV({ enforcePerKeyRateLimit: true, maxOpsPerInvocation: 1000 });
  const env = { FAQ_KV: kv, ADMIN_KEY };

  // Create initial note
  const rNote = await faq.onRequestPost({
    request: makeReq("POST", "/api/faq", { body: { kind: "question", body: "동시 답글 테스트 원글" } }),
    env,
  });
  assert.equal(rNote.status, 201);
  const { note } = await rNote.json();

  // Fire TWO simultaneous replies from the EXACT SAME IP at the EXACT SAME timestamp (strict 1 write/sec per key!)
  kv.resetOps();
  const [r1, r2] = await Promise.all([
    faq.onRequestPost({
      request: makeReq("POST", "/api/faq", {
        body: { action: "reply", note_id: note.id, name: "유저A", body: "첫 번째 동시 답글", request_id: "req_conc_0001" },
      }),
      env,
    }),
    faq.onRequestPost({
      request: makeReq("POST", "/api/faq", {
        body: { action: "reply", note_id: note.id, name: "유저B", body: "두 번째 동시 답글", request_id: "req_conc_0002" },
      }),
      env,
    }),
  ]);
  assert.equal(r1.status, 201, `Reply 1 failed: ${r1.status}`);
  assert.equal(r2.status, 201, `Reply 2 failed: ${r2.status}`);

  // Idempotent retry of req_conc_0001 must NOT create a 3rd reply
  const rRetry = await faq.onRequestPost({
    request: makeReq("POST", "/api/faq", {
      body: { action: "reply", note_id: note.id, name: "유저A", body: "첫 번째 동시 답글", request_id: "req_conc_0001" },
    }),
    env,
  });
  assert.equal(rRetry.status, 200);
  const retryData = await rRetry.json();
  assert.equal(retryData.idempotent, true);

  // Verify BOTH replies persisted and NO duplicate was created
  kv.resetOps();
  const rList = await faq.onRequestGet({ request: makeReq("GET", "/api/faq"), env });
  assert.equal(rList.status, 200);
  const data = await rList.json();
  assert.equal(data.items.length, 1);
  assert.equal(data.items[0].replies.length, 2);
  const bodies = data.items[0].replies.map((x) => x.body).sort();
  assert.deepEqual(bodies, ["두 번째 동시 답글", "첫 번째 동시 답글"]);

  // Overlapping simultaneous retries with the EXACT SAME request_id -> STRICTLY ONE reply stored, ZERO receipt keys!
  for (const enforceLimit of [true, false]) {
    const kvDup = new StrictMockKV({ enforcePerKeyRateLimit: enforceLimit, maxOpsPerInvocation: 1000 });
    const envDup = { FAQ_KV: kvDup, ADMIN_KEY };
    const rN = await faq.onRequestPost({
      request: makeReq("POST", "/api/faq", { body: { kind: "question", body: "중첩 재시도 원글", request_id: "note_overlap_01" } }),
      env: envDup,
    });
    assert.equal(rN.status, 201);
    const { note: overlapNote } = await rN.json();

    // Overlapping same request_id note retry must stay 1 note total
    const [rn1, rn2] = await Promise.all([
      faq.onRequestPost({
        request: makeReq("POST", "/api/faq", { body: { kind: "question", body: "중첩 원글2", request_id: "note_overlap_02" } }),
        env: envDup,
      }),
      faq.onRequestPost({
        request: makeReq("POST", "/api/faq", { body: { kind: "question", body: "중첩 원글2", request_id: "note_overlap_02" } }),
        env: envDup,
      }),
    ]);
    assert.ok([200, 201, 429].includes(rn1.status));
    assert.ok([200, 201, 429].includes(rn2.status));
    const rn3 = await faq.onRequestPost({
      request: makeReq("POST", "/api/faq", { body: { kind: "question", body: "중첩 원글2", request_id: "note_overlap_02" } }),
      env: envDup,
    });
    assert.equal(rn3.status, 200);
    assert.equal((await rn3.json()).idempotent, true);

    // Overlapping same request_id replies -> STRICTLY ONE reply stored!
    const [rr1, rr2] = await Promise.all([
      faq.onRequestPost({
        request: makeReq("POST", "/api/faq", {
          body: { action: "reply", note_id: overlapNote.id, body: "중첩 답글", request_id: "rep_overlap_99" },
        }),
        env: envDup,
      }),
      faq.onRequestPost({
        request: makeReq("POST", "/api/faq", {
          body: { action: "reply", note_id: overlapNote.id, body: "중첩 답글", request_id: "rep_overlap_99" },
        }),
        env: envDup,
      }),
    ]);
    assert.ok([200, 201, 429].includes(rr1.status));
    assert.ok([200, 201, 429].includes(rr2.status));
    // Follow-up retry must return 200 idempotent and NEVER create a 2nd reply
    const rr3 = await faq.onRequestPost({
      request: makeReq("POST", "/api/faq", {
        body: { action: "reply", note_id: overlapNote.id, body: "중첩 답글", request_id: "rep_overlap_99" },
      }),
      env: envDup,
    });
    assert.equal(rr3.status, 200);
    assert.equal((await rr3.json()).idempotent, true);

    // Confirm ZERO separate receipt keys exist in KV and strictly 1 reply & 2 notes exist
    for (const k of kvDup.store.keys()) {
      assert.ok(!k.startsWith("faq:v1:req:"), `Unexpected separate receipt key: ${k}`);
    }
    const gDup = await faq.onRequestGet({ request: makeReq("GET", `/api/faq?id=${encodeURIComponent(overlapNote.id)}`), env: envDup });
    assert.equal(gDup.status, 200);
    const gNote = (await gDup.json()).note;
    assert.equal(gNote.replies.length, 1, `enforceLimit=${enforceLimit}: expected 1 reply, got ${gNote.replies.length}`);

    const gAll = await faq.onRequestGet({ request: makeReq("GET", "/api/faq"), env: envDup });
    assert.equal((await gAll.json()).total_count, 2);
  }
}

async function testLegacyReplyResolveDeleteNoResurrection() {
  const kv = new StrictMockKV({ enforcePerKeyRateLimit: false });
  const env = { FAQ_KV: kv, ADMIN_KEY };

  // Seed a legacy monolithic board note with an existing inline reply
  kv.seedRaw("faq:v1:board", JSON.stringify({
    items: [
      {
        id: "legacy_42",
        kind: "issue",
        screen: "home",
        author: "구유저",
        is_admin: false,
        body: "구형 포맷 원글",
        created_at: 1796300000000,
        updated_at: 1796300000000,
        resolved_at: null,
        replies: [{ id: "lrep_1", created_at: 1796300010000, author: "구답글러", is_admin: false, body: "기존 구형 답글" }],
      },
    ],
  }));

  // 1) Add new reply to legacy note
  const rRep = await faq.onRequestPost({
    request: makeReq("POST", "/api/faq", {
      body: { action: "reply", note_id: "legacy_42", body: "신규 답글" },
    }),
    env,
  });
  assert.equal(rRep.status, 201);

  // 2) Resolve legacy note (migrates to independent note key + resolved marker)
  const rPatch = await faq.onRequestPatch({
    request: makeReq("PATCH", "/api/faq", { body: { id: "legacy_42", resolved: true }, admin: true }),
    env,
  });
  assert.equal(rPatch.status, 200);

  // Even if legacy board still somehow retained a stale copy (e.g. KV eventual consistency!),
  // re-inject stale legacy board right before DELETE to prove tombstone precedence!
  kv.seedRaw("faq:v1:board", JSON.stringify({
    items: [
      {
        id: "legacy_42",
        kind: "issue",
        body: "구형 포맷 원글",
        created_at: 1796300000000,
        updated_at: 1796300000000,
        resolved_at: null,
        replies: [{ id: "lrep_1", created_at: 1796300010000, body: "기존 구형 답글" }],
      },
    ],
  }));

  // 3) Delete legacy note as admin
  const rDel = await faq.onRequestDelete({
    request: makeReq("DELETE", "/api/faq?id=legacy_42", { admin: true }),
    env,
  });
  assert.equal(rDel.status, 200);

  // 4) Re-query BOTH list and single-item GET -> MUST be completely gone!
  const rList = await faq.onRequestGet({ request: makeReq("GET", "/api/faq"), env });
  assert.equal(rList.status, 200);
  const listData = await rList.json();
  assert.equal(listData.total_count, 0);
  assert.equal(listData.items.length, 0);

  const rSingle = await faq.onRequestGet({ request: makeReq("GET", "/api/faq?id=legacy_42"), env });
  assert.equal(rSingle.status, 404);
}

async function test201NotesNewestResolvedNeverCrowdedOut() {
  for (const dropMetadata of [false, true]) {
    const kv = new StrictMockKV({ enforcePerKeyRateLimit: false, maxOpsPerInvocation: 1000, dropMetadata });
    const env = { FAQ_KV: kv, ADMIN_KEY };
    const MAX_TS = 9999999999999;

    // Seed 200 open notes
    for (let i = 1; i <= 200; i++) {
      const ts = 1796300000000 + i * 1000;
      const rev = String(MAX_TS - ts).padStart(13, "0");
      const id = `r${rev}_o${String(i).padStart(3, "0")}`;
      kv.seedRaw(
        `faq:v1:note:${id}`,
        JSON.stringify({ id, kind: "question", body: `open ${i}`, created_at: ts, updated_at: ts, resolved_at: null, replies: [] }),
        { id, resolved: false, created_at: ts, updated_at: ts }
      );
    }

    // Add 201st (newest!) note and resolve it via PATCH
    const rNew = await faq.onRequestPost({
      request: makeReq("POST", "/api/faq", { body: { kind: "idea", body: "201번째 최신 해결 글" } }),
      env,
    });
    assert.equal(rNew.status, 201);
    const { note: n201 } = await rNew.json();
    const rRes = await faq.onRequestPatch({
      request: makeReq("PATCH", "/api/faq", { body: { id: n201.id, resolved: true }, admin: true }),
      env,
    });
    assert.equal(rRes.status, 200);

    // Default GET must report total_count=201 AND include the newest resolved note!
    kv.resetOps();
    const rGet = await faq.onRequestGet({ request: makeReq("GET", "/api/faq"), env });
    assert.equal(rGet.status, 200);
    const data = await rGet.json();
    assert.equal(data.total_count, 201, `dropMetadata=${dropMetadata}: total_count must be 201`);
    assert.equal(data.displayed_count, data.items.length);
    assert.ok(data.items.some((x) => x.id === n201.id), `dropMetadata=${dropMetadata}: newest resolved missing from items`);
    assert.ok(data.resolved_items.some((x) => x.id === n201.id));
    assert.equal(data.open_has_more, true);
    assert.ok(data.open_next_cursor, "open_next_cursor must be present");
    assert.ok(kv.ops < 400, `Expected <400 KV ops, got ${kv.ops}`);

    // Status-specific resolved query must also return it with total_count=201
    kv.resetOps();
    const rResOnly = await faq.onRequestGet({ request: makeReq("GET", "/api/faq?status=resolved"), env });
    assert.equal(rResOnly.status, 200);
    const resOnlyData = await rResOnly.json();
    assert.equal(resOnlyData.total_count, 201);
    assert.equal(resOnlyData.items.length, 1);
    assert.equal(resOnlyData.items[0].id, n201.id);

    // Meta endpoint must report exact total_count=201, open_count=200, resolved_count=1
    kv.resetOps();
    const rMeta = await faq.onRequestGet({ request: makeReq("GET", "/api/faq?meta=1"), env });
    assert.equal(rMeta.status, 200);
    const meta = await rMeta.json();
    assert.equal(meta.total_count, 201);
    assert.equal(meta.open_count, 200);
    assert.equal(meta.resolved_count, 1);
  }
}

async function test1001NotesUnder1000KvOpLimit() {
  for (const mode of ["indexed", "no_meta", "raw_no_meta_no_marker"]) {
    const dropMetadata = mode !== "indexed";
    const writeMarker = mode !== "raw_no_meta_no_marker";
    const kv = new StrictMockKV({ enforcePerKeyRateLimit: false, maxOpsPerInvocation: 1000, dropMetadata });
    const env = { FAQ_KV: kv, ADMIN_KEY };
    const MAX_TS = 9999999999999;

    for (let i = 1; i <= 1001; i++) {
      const ts = 1796200000000 + i * 1000;
      const rev = String(MAX_TS - ts).padStart(13, "0");
      const id = `r${rev}_n${String(i).padStart(4, "0")}`;
      const isRes = i === 1001;
      kv.seedRaw(
        `faq:v1:note:${id}`,
        JSON.stringify({ id, kind: "question", body: `note ${i}`, created_at: ts, updated_at: ts, resolved_at: isRes ? ts : null, replies: [] }),
        { id, resolved: isRes, created_at: ts, updated_at: ts }
      );
      if (isRes && writeMarker) {
        kv.seedRaw(`faq:v1:resolved:${id}`, "1");
      }
    }

    // Default GET on 1,001 notes MUST succeed (HTTP 200, well below 1,000 KV ops!)
    kv.resetOps();
    const r1 = await faq.onRequestGet({ request: makeReq("GET", "/api/faq"), env });
    assert.equal(r1.status, 200, `1001 notes GET failed (mode=${mode})`);
    const d1 = await r1.json();
    assert.equal(d1.total_count, 1001);
    assert.equal(d1.open_items.length, 50);
    assert.equal(d1.resolved_items.length, 1);
    assert.equal(d1.has_more, true);
    assert.ok(kv.ops < 400, `1001 notes GET used too many KV ops (${mode}): ${kv.ops}`);

    // Paginate next page of open items using cursor
    kv.resetOps();
    const r2 = await faq.onRequestGet({
      request: makeReq("GET", `/api/faq?status=open&limit=50&cursor=${encodeURIComponent(d1.open_next_cursor)}`),
      env,
    });
    assert.equal(r2.status, 200);
    const d2 = await r2.json();
    assert.equal(d2.items.length, 50);
    assert.equal(d2.total_count, 1001);
    assert.ok(kv.ops < 400, `1001 notes page 2 used too many KV ops (${mode}): ${kv.ops}`);

    // Meta endpoint on 1,001 notes MUST succeed well under 1,000 KV ops
    kv.resetOps();
    const rMeta = await faq.onRequestGet({ request: makeReq("GET", "/api/faq?meta=1"), env });
    assert.equal(rMeta.status, 200);
    const m = await rMeta.json();
    assert.equal(m.total_count, 1001);
    assert.ok(kv.ops < 100, `1001 notes meta used too many KV ops (${mode}): ${kv.ops}`);
  }
}

await testConcurrentRepliesUnderPerKeyWriteLimit();
await testLegacyReplyResolveDeleteNoResurrection();
await test201NotesNewestResolvedNeverCrowdedOut();
await test1001NotesUnder1000KvOpLimit();
console.log("ALL_FAQ_KV_HARNESS_TESTS_PASSED");
