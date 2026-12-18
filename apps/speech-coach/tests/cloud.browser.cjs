// node tests/cloud.browser.cjs   ·   실행 중인 Wrangler HTTPS를 사용한다.
// Google과 Typecast 요청은 전부 브라우저 안에서 가로챈다. 기기 밖으로 대사·녹음을 보내지 않는다.
const { chromium, webkit, request } = require("playwright");
const assert = require("node:assert/strict");
const { createHash, randomUUID } = require("node:crypto");
const site = process.env.SITE || "https://127.0.0.1:8797";
const key = "rehearsal-lab/v1";
const btn = (page, name) => page.getByRole("button", { name, exact: true });
const scope = "https://www.googleapis.com/auth/drive.file";

// 임의의 파일명 검사는 로컬 Pages에서만 한다. 배포 전 조회가 CDN에 남으면 안 된다.
async function testAssetCache() {
  if (!["127.0.0.1", "localhost", "[::1]"].includes(new URL(site).hostname)) return;
  const http = await request.newContext({ baseURL: site, ignoreHTTPSErrors: true });
  try {
    const missing = await http.get("/assets/index-not-in-this-release.js");
    assert.doesNotMatch(missing.headers()["cache-control"] ?? "", /immutable|(?:s-)?max-age=[1-9]/i);
    const entry = await http.get("/practice/check");
    const file = (await entry.text()).match(/src="(\/assets\/index-[\w-]+\.js)"/)?.[1];
    assert.ok(file, "Pages SPA 직접 진입 시 앱 모듈이 있어야 한다");
    const js = await http.get(file);
    assert.equal(js.status(), 200);
    assert.match(js.headers()["content-type"], /javascript/);
    assert.match(js.headers()["cache-control"], /immutable/);
    console.log("PASS Pages caches only emitted assets, not SPA fallback HTML");
  } finally {
    await http.dispose();
  }
}

async function testDrive(browser) {
  const page = await browser.newPage({
    viewport: { width: 320, height: 650 },
    isMobile: true,
    hasTouch: true,
    locale: "ko-KR",
    ignoreHTTPSErrors: site.includes("127.0.0.1"),
  });
  page.setDefaultTimeout(15000);
  const errors = [],
    uploads = new Map(),
    files = new Map(),
    client = "123-test.apps.googleusercontent.com";
  const grant = randomUUID();
  let count = 0,
    a = "first",
    failOnce = true,
    probes = 0,
    postCount = 0;
  const headers = {
    "access-control-allow-origin": site,
    "access-control-expose-headers": "Location, Range, Retry-After",
    "access-control-allow-methods": "POST,GET,OPTIONS,PUT,PATCH",
    "access-control-allow-headers":
      "content-type,authorization,content-range,x-upload-content-length,x-upload-content-type",
  };
  page.on("pageerror", (e) => errors.push(e.message));
  const prompts = [];
  page.on("dialog", (d) => {
    prompts.push(d.message());
    return d.accept();
  });
  await page.route("**/*", async (route) => {
    const req = route.request(),
      url = new URL(req.url()),
      m = req.method(),
      u = url.pathname;
    const send = (obj, status = 200, extra = {}) => {
      // Playwright WebKit의 route.fulfill은 3xx를 거부하므로 동일 응답을 fetch 경계에서 복원한다.
      const adapter = status === 308 && browser.browserType() === webkit;
      return route.fulfill({
        status: adapter ? 200 : status,
        headers: {
          ...headers,
          ...extra,
          ...(adapter ? { "x-mock-range": "308", "access-control-expose-headers": "Range, X-Mock-Range" } : {}),
        },
        json: obj,
      });
    };
    if (url.origin === site) {
      if (u === "/api/config") return send({ driveClientId: client });
      if (u === "/api/tts" && m === "GET") return send({ ok: false, code: "unconfigured" }, 503);
      if (m === "GET") return route.continue();
      errors.push(m + " " + u);
      return route.abort();
    }
    if (url.origin === "https://accounts.google.com" && u === "/gsi/client")
      return route.fulfill({
        contentType: "text/javascript",
        body: `window.google={accounts:{oauth2:{initTokenClient(opts){
        if(opts.scope!=="${scope}" || opts.include_granted_scopes!==false || opts.client_id!=="${client}")throw Error('unexpected scope');
        return {requestAccessToken:()=>opts.callback({access_token:"${grant}",scope:opts.scope,expires_in:"3600"})};
      },revoke:()=>{window.revoked=true}}}}`,
      });
    if (url.origin !== "https://www.googleapis.com") return route.abort();
    if (m === "OPTIONS") return route.fulfill({ status: 204, headers });
    if (req.headers().authorization !== "Bearer " + grant) {
      errors.push("auth");
      return send({}, 401);
    }
    if (u.endsWith("/about"))
      return send({
        storageQuota: { usage: "12", limit: "1111111111" },
        user: { permissionId: a, emailAddress: a + "@account.invalid" },
      });
    if (u.endsWith("/generateIds")) return send({ ids: ["id-" + ++count] });
    if (u === "/drive/v3/files")
      return send({ files: [...[...files.values()].map((x) => x.desc), { id: "not-ours", ownedByMe: false }] });
    if (u === "/upload/drive/v3/files") {
      if (m === "POST") {
        postCount++;
        const props = req.postDataJSON();
        if (
          Object.keys(props).sort().join() !== "appProperties,id,mimeType,name" ||
          Object.keys(props.appProperties).sort().join() !== "schema,uploadId"
        )
          errors.push("metadata");
        uploads.set(props.id, { props, body: Buffer.from([]) });
        return send({}, 200, { location: url.origin + u + "?uploadType=resumable&upload_id=" + props.id });
      }
      const id = url.searchParams.get("upload_id"),
        x = uploads.get(id);
      const range = req.headers()["content-range"];
      if (range.startsWith("bytes */")) {
        probes++;
        return send({}, 308, x.body.length ? { range: "bytes=0-" + (x.body.length - 1) } : {});
      }
      if (failOnce) {
        failOnce = false;
        return send({}, 503);
      }
      const body = req.postDataBuffer();
      if (!body || !range.startsWith("bytes " + x.body.length + "-")) {
        errors.push("range");
        return send({}, 400);
      }
      x.body = Buffer.concat([x.body, body]);
      if (Number(range.split("/")[1]) !== x.body.length)
        return send({}, 308, { range: "bytes=0-" + (x.body.length - 1) });
      const desc = {
        ...x.props,
        ownedByMe: true,
        trashed: false,
        size: String(x.body.length),
        createdTime: new Date().toISOString(),
        sha256Checksum: createHash("sha256").update(x.body).digest("hex"),
      };
      files.set(id, { desc, body: x.body });
      return send(desc);
    }
    const f = files.get(u.split("/").pop());
    if (f && m === "PATCH") {
      if (req.postDataJSON().trashed !== true) errors.push("expected trash");
      f.desc.trashed = true;
      return send(f.desc);
    }
    if (f && url.searchParams.has("alt"))
      return route.fulfill({ headers, contentType: f.desc.mimeType, body: f.body });
    if (f) return send(f.desc);
    return send({}, 404);
  });
  await page.addInitScript((k) => {
    const seed = {
      settings: { voiceOn: false, remindOn: false, reduceMotion: "on" },
      sessions: [
        {
          id: "rec1",
          date: "2026-08-18",
          talkId: "free",
          personaId: "expert",
          summary: { durationSec: 60, syllablesPerMin: 300 },
          axes: [],
          findings: [],
          timeline: [],
          transcript: "unshared",
          qa: [],
          video: { key: "rec1", mime: "audio/webm", bytes: 8388658, parts: 1 },
        },
      ],
    };
    if (!localStorage.getItem(k)) localStorage.setItem(k, JSON.stringify(seed));
    window.network = true;
    const fetchNative = window.fetch;
    window.fetch = async (...args) => {
      // WebKit 프로토콜은 Blob 본문을 노출하지 않는다. 검사할 요청의 실제 바이트를 복사한다.
      if (
        /AppleWebKit/.test(navigator.userAgent) &&
        !/Chrome/.test(navigator.userAgent) &&
        String(args[0]).startsWith("https://www.googleapis.com/") &&
        args[1]?.body instanceof Blob
      ) {
        args[1] = { ...args[1], body: await args[1].body.arrayBuffer() };
      }
      const r = await fetchNative.apply(window, args);
      if (r.headers.get("x-mock-range") === "308") return new Response(null, { status: 308, headers: r.headers });
      return r;
    };
    Object.defineProperty(navigator, "onLine", { get: () => window.network });
  }, key);
  await page.goto(site + "/");
  await btn(page, "설정").click();
  const connect = async () => {
    const prepare = btn(page, "Drive 연결 준비");
    if (await prepare.count()) await prepare.click();
    await btn(page, "Google 계정 선택").click();
    await btn(page, "로그아웃").waitFor();
  };
  await btn(page, "Drive 연결 준비").waitFor();
  await connect();
  await page.locator(".script-pad summary").click();
  const pad = page.locator(".script-pad textarea");
  await pad.fill("발표의 첫 문장");
  await page.evaluate(() => {
    window.network = false;
    window.dispatchEvent(new Event("offline"));
  });
  await btn(page, "대본을 Drive에 저장").click();
  await page.getByText("대기 취소", { exact: true }).waitFor();
  assert.equal(files.size, 0);
  assert.match(prompts[0], /first@account\.invalid.*1개 파일/);
  await btn(page, "로그아웃").click();
  await page.evaluate(() => {
    window.network = true;
  });
  a = "second";
  await connect();
  assert.equal(await btn(page, "대기 취소").count(), 0);
  await btn(page, "로그아웃").click();
  assert.equal(postCount, 0);
  a = "first";
  await connect();
  await btn(page, "불러오기").waitFor();
  assert.equal(files.size, 1);
  assert.equal(probes, 1);
  await btn(page, "대본을 Drive에 저장").click();
  await page.getByText("저장 확인됨", { exact: true }).waitFor();
  assert.equal(postCount, 1);
  await pad.fill("변경");
  assert.equal(await page.getByText("저장 확인됨", { exact: true }).count(), 0);
  await btn(page, "불러오기").click();
  await btn(page, "내 대본으로 불러오기").click();
  assert.equal(await pad.inputValue(), "발표의 첫 문장");
  await btn(page, "Drive 휴지통으로 이동").click();
  await btn(page, "불러오기").waitFor({ state: "detached" });
  assert.ok([...files.values()][0].desc.trashed);
  await page.evaluate(
    () =>
      new Promise((resolve, reject) => {
        const d = indexedDB.open("rehearsal-lab-video", 1);
        d.onupgradeneeded = () => d.result.createObjectStore("videos");
        d.onerror = () => reject(d.error);
        d.onsuccess = () => {
          const tx = d.result.transaction("videos", "readwrite");
          tx.oncomplete = () => {
            d.result.close();
            resolve();
          };
          tx.onabort = () => reject(tx.error);
          const b = new Blob([new Uint8Array(8388658)], { type: "audio/webm" });
          tx.objectStore("videos").put(
            {
              meta: { key: "rec1", bytes: b.size, mime: b.type, at: new Date().toISOString() },
              blob: { bytes: new ArrayBuffer(b.size), mime: b.type },
            },
            "rec1",
          );
        };
      }),
  );
  await page.locator(".tabbar button").nth(2).click();
  await page.getByRole("button", { name: /2026-08-18 · 1분/ }).click();
  await page.getByText("리포트 저장 · Google Drive", { exact: true }).click();
  await btn(page, "리포트를 Drive에 저장").click();
  await page.locator(".save-action").filter({ hasText: "리포트를" }).getByText("저장 확인됨").waitFor();
  await btn(page, "녹음을 Drive에 저장").click();
  await page.locator(".save-action").filter({ hasText: "녹음을" }).getByText("저장 확인됨").waitFor();
  assert.equal(postCount, 3);
  assert.equal(files.get("id-3")?.body?.length, 8388658);
  assert.ok(!files.get("id-2").body.includes("unshared"));
  await page.locator(".tabbar button").first().click();
  await btn(page, "설정").click();
  await page.locator(".cloud-items li").filter({ hasText: "리포트" }).getByText("불러오기").click();
  await page.getByText("2026-08-18 · 60초").waitFor();
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth), false);
  await btn(page, "연결 해제").click();
  assert.ok(await page.evaluate(() => window.revoked));
  assert.ok(
    await page.evaluate(
      (secret) =>
        !JSON.stringify(localStorage).includes(secret) && !JSON.stringify(sessionStorage).includes(secret),
      grant,
    ),
  );
  assert.deepEqual(errors, []);
  console.log(
    "PASS",
    browser.browserType().name(),
    "Drive adapter fixture, scope, offline enqueue, account isolation, 503/probe, script restore, trash, report and 8 MiB+50 audio",
  );
  await page.close();
}
// 한국어 음성을 흉내내지 않고, 묵음 구간이 알려진 2개 순음으로 디코딩·중단·중복만 검증한다.
function sound() {
  const rate = 16000,
    length = rate * 2;
  const bytes = Buffer.alloc(44 + length * 2);
  bytes.write("RIFF");
  bytes.writeUInt32LE(bytes.length - 8, 4);
  bytes.write("WAVEfmt ", 8);
  bytes.writeUInt32LE(16, 16);
  bytes.writeUInt16LE(1, 20);
  bytes.writeUInt16LE(1, 22);
  bytes.writeUInt32LE(rate, 24);
  bytes.writeUInt32LE(rate * 2, 28);
  bytes.writeUInt16LE(2, 32);
  bytes.writeUInt16LE(16, 34);
  bytes.write("data", 36);
  bytes.writeUInt32LE(length * 2, 40);
  for (let i = 0; i < length; i++) {
    const t = i / rate;
    if (t < 0.82 || t > 1.1) bytes.writeInt16LE(Math.round(3500 * Math.sin(2 * Math.PI * 330 * t)), 44 + 2 * i);
  }
  return bytes;
}
async function testVoice(browser) {
  const page = await browser.newPage({
    viewport: { width: 390, height: 844 },
    locale: "ko-KR",
    isMobile: true,
    hasTouch: true,
    ignoreHTTPSErrors: site.includes("127.0.0.1"),
  });
  page.setDefaultTimeout(12000);
  const errors = [],
    posted = [];
  let fail = false;
  let healthError = null;
  page.on("pageerror", (e) => errors.push(e.message));
  await page.route("**/*", (r) => {
    const req = r.request(),
      url = new URL(req.url());
    if (url.origin !== site) return r.abort();
    if (url.pathname === "/api/tts") {
      if (req.method() === "GET") return r.fulfill(healthError || { json: { ok: true, voice: "하은" } });
      posted.push(req.postDataJSON());
      return fail
        ? r.fulfill({ status: 503, json: { ok: false, code: "quota" } })
        : r.fulfill({ contentType: "audio/wav", body: sound() });
    }
    if (url.pathname === "/api/config") return r.fulfill({ json: { driveClientId: null } });
    return req.method() === "GET" ? r.continue() : r.abort();
  });
  await page.addInitScript((k) => {
    localStorage.setItem(
      k,
      JSON.stringify({
        settings: { voiceOn: true, voiceBrowserFallback: true, deviceVoiceConsent: 1, remindOn: false, reduceMotion: "on" },
      }),
    );
    const calls = (window.calls = { starts: 0, stops: 0, ended: 0, fallback: [] });
    const proto = AudioBufferSourceNode.prototype,
      start = proto.start,
      stop = proto.stop;
    proto.start = function (...a) {
      if (this.buffer?.duration > 0.1) {
        const index = ++calls.starts;
        this.addEventListener("ended", () => {
          calls.ended = index;
        });
      }
      return start.apply(this, a);
    };
    proto.stop = function (...a) {
      if (this.buffer?.duration > 0.1) calls.stops++;
      return stop.apply(this, a);
    };
    Object.defineProperty(window, "SpeechSynthesisUtterance", {
      value: class {
        constructor(t) {
          this.text = t;
        }
      },
    });
    Object.defineProperty(window, "speechSynthesis", {
      value: {
        speak(u) {
          calls.fallback.push(u.text);
          u.onstart();
          setTimeout(u.onend, 130);
        },
        cancel() {},
        getVoices() {
          return [];
        },
      },
    });
  }, key);
  await page.goto(site + "/");
  await btn(page, "설정").click();
  await page.locator('[data-voice="ready"]').waitFor();
  for (const [response, reason] of [
    [{ status: 502, contentType: "text/html", body: "<html>Bad Gateway</html>" }, /음성 서버 응답/],
    [{ status: 503, json: { ok: false, code: "auth" } }, /Typecast API 인증/],
    [{ status: 503, json: { ok: false, code: "voice" } }, /하은 음성을 찾지/],
    [{ status: 422, json: { ok: false, code: "format" } }, /Typecast 요청 형식/],
    [{ status: 503, json: { ok: false, code: "upstream" } }, /Typecast 서비스에 오류/],
  ]) {
    healthError = response;
    await btn(page, "연결 다시 확인").click();
    await page.locator('[data-voice="failed"]').filter({ hasText: reason }).waitFor();
  }
  healthError = null;
  await btn(page, "연결 다시 확인").click();
  await page.locator('[data-voice="ready"]').waitFor();
  assert.equal(posted.length, 0, "사용자 재생 전 합성 금지");
  await btn(page, "하은 목소리 듣기").click();
  await page.waitForFunction(() => window.calls.starts === 1);
  await page.getByText(/하은 재생 중/).waitFor();
  assert.deepEqual(posted, [
    { text: "안녕하세요. [[pause 0.25]] 용순이예요. 같이 연습해 볼까요?", emotion: "encourage", stage: 1 },
  ]);
  await btn(page, "멈추기").click();
  await page.waitForFunction(() => window.calls.stops === 1);
  await btn(page, "하은 목소리 듣기").click();
  await page.waitForFunction(() => window.calls.starts === 2 && window.calls.ended === 2);
  await btn(page, "하은 목소리 듣기").waitFor();
  assert.equal(posted.length, 1, "같은 문장은 이 탭에서만 재사용");
  assert.deepEqual(await page.evaluate(() => window.calls.fallback), []);
  fail = true;
  await page.reload();
  await btn(page, "설정").click();
  await page.locator('[data-voice="ready"]').waitFor();
  await btn(page, "하은 목소리 듣기").click();
  await page.getByText(/합성 이용 한도/).waitFor();
  await btn(page, "하은 목소리 듣기").waitFor();
  assert.deepEqual(await page.evaluate(() => window.calls.fallback), [], "하은 샘플은 기기 음성으로 바뀌지 않는다");
  assert.equal(await page.evaluate(() => window.calls.starts), 0);
  fail = false;
  await btn(page, "하은 목소리 듣기").click();
  await page.locator('[data-voice="ready"]').waitFor();
  await page.waitForFunction(() => window.calls.starts === 1);
  await page.locator(".tabbar button").nth(1).click();
  await page.waitForFunction(() => window.calls.stops === 1);
  assert.equal(posted.length, 3);
  assert.deepEqual(errors, []);
  console.log(
    "PASS",
    browser.browserType().name(),
    "server voice fixture, HTML 502 + Typecast errors, autostart blocked, WAV playback, cancel, cache, no substituted sample on quota failure, retry",
  );
  await page.close();
}
(async () => {
  await testAssetCache();
  for (const engine of process.env.ENGINE === "chromium"
    ? [chromium]
    : process.env.ENGINE === "webkit"
      ? [webkit]
      : [chromium, webkit]) {
    const browser = await engine.launch(
      engine === chromium ? { executablePath: process.env.TEST_CHROMIUM, args: ["--no-sandbox"] } : {},
    );
    try {
      await testVoice(browser);
      if (!process.env.VOICE_ONLY) await testDrive(browser);
    } catch (e) {
      const p = browser.contexts()[0]?.pages()[0];
      if (p) console.log((await p.locator("body").innerText()).slice(-730));
      throw e;
    } finally {
      await browser.close();
    }
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
