// npm run build 후 Playwright와 Chromium으로 실행. 로컬 dist만 읽고 외부 요청을 차단한다.
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const path = require("node:path");
const fs = require("node:fs");
const dist = path.resolve(__dirname, "../dist");
const key = "rehearsal-lab/v1";
const url = "http://localhost:18463/app/";
const errors = [];
const requests = new WeakMap();
const read = p => p.evaluate(k => JSON.parse(localStorage.getItem(k)), key);
const state = p => p.evaluate(() => ({ ...window.m, track: window.track.readyState }));
let browser;

async function open(mode, seed = {}) {
  const p = await browser.newPage({ locale: "ko-KR", timezoneId: "Asia/Seoul", viewport: { width: 390, height: 844 } });
  p.setDefaultTimeout(5500);
  const paths = [];
  requests.set(p, paths);
  if (mode === "posters") await p.emulateMedia({ reducedMotion:"reduce" });
  // 실제 실행 날짜에 따라 생일이 말투 이벤트를 가리지 않도록 고정한다.
  await p.clock.setFixedTime(new Date(mode === "birthday" ? "2028-03-14T12:00:00+09:00" : "2026-12-17T12:00:00+09:00"));
  p.on("pageerror", e => errors.push(String(e)));
  await p.route("**/*", async r => {
    const u = r.request().url();
    if (!u.startsWith(url)) return r.abort();
    const rel = u.slice(url.length).split("?")[0] || "index.html";
    paths.push(rel);
    if (mode === "missingPoster" && rel.startsWith("mascot/yongsuni_cardigan_")) return r.abort();
    if (mode === "missingAll" && (rel.startsWith("mascot/") || rel.startsWith("assets/texture-"))) return r.abort();
    if (rel.startsWith("assets/vision_bundle-")) return r.fulfill({ contentType: "text/javascript", body:
      "export const FilesetResolver={forVisionTasks: async()=>({})},FaceLandmarker={createFromOptions:()=>new Promise(resolve=>window.modelReady=()=>resolve({close(){window.m.modelsClosed++}}))};" });
    const f = path.resolve(dist, rel);
    if (!f.startsWith(dist + path.sep) || !fs.existsSync(f)) {
      if (rel !== "api/prep" && rel !== "api/feedback") errors.push("없는 경로 " + rel);
      return r.fulfill({status:404,body:"missing"});
    }
    return r.fulfill({ path: f });
  });
  await p.addInitScript(({ mode, key, seed }) => {
    if (!localStorage.getItem(key)) localStorage.setItem(key, JSON.stringify({ ...seed, settings: {
      useCamera: ["fallback","model"].includes(mode), voiceOn: mode === "lateVoice", reduceMotion: "on",
      useStt: true, remindOn: false, saveVideo: false, ...seed.settings,
    }}));
    const m = window.m = { tries:0, asr:0, stopped:0, wake:0, released:0, timers:0, modelsClosed:0, voice:0, fallback:0, shift:0 };
    if (mode === "canvas2d") {
      const get = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function(key, options) {
        return key === "webgl2" ? null : get.call(this, key, options);
      };
    }
    const ac = new AudioContext();
    const stream = ac.createMediaStreamDestination().stream;
    window.track = stream.getAudioTracks()[0];
    if (mode === "model") {
      const canvas = document.createElement("canvas");
      const ctx = canvas.getContext("2d");
      stream.addTrack(canvas.captureStream(10).getVideoTracks()[0]);
      const paint = () => {
        ctx.fillRect(0,0,100,100);
        if (window.track.readyState === "live") requestAnimationFrame(paint);
      };
      paint();
    }
    const clock = performance.now.bind(performance);
    performance.now = () => clock() + m.shift;
    const set = window.setInterval, clear = window.clearInterval, ids = new Set();
    window.setInterval = (f,ms,...args) => {
      const id=set(f,ms,...args);
      if (ms === 100) ids.add(id);
      m.timers = ids.size;
      return id;
    };
    window.clearInterval = id => { ids.delete(id); m.timers=ids.size; clear(id); };
    window.SpeechRecognition = class { start(){ m.asr++; } stop(){ m.stopped++; } };
    if (mode === "audio") window.AudioContext = class { constructor(){ throw Error("unavailable"); } };
    // 가상 장치의 권한도 동일한 시나리오를 사용한다. 호스트의 실제 권한은 무관하다.
    if (mode === "fallback") Object.defineProperty(navigator, "permissions", { value: {
      query: async ({ name }) => ({ state: name === "camera" ? "denied" : "granted" }),
    } });
    Object.defineProperty(navigator, "mediaDevices", {value: mode === "missing" ? undefined : {
      getUserMedia: async () => {
        m.tries++;
        if (mode === "deny" || (["fallback","retry"].includes(mode) && m.tries === 1)) throw new DOMException("denied","NotAllowedError");
        if (mode === "delayed") await new Promise(r => window.permit = r);
        if (window.track.readyState === "ended") {
          const next = ac.createMediaStreamDestination().stream;
          window.track = next.getAudioTracks()[0];
          return next;
        }
        return stream;
      },
    }});
    Object.defineProperty(navigator,"wakeLock",{value:{request:async()=>{
      m.wake++;
      if (mode === "lateWake") await new Promise(r => window.lockReady = r);
      return { release: async()=> m.released++ };
    }}});
    const fetch = window.fetch.bind(window);
    window.fetch = async (input, init) => {
      if (String(input).endsWith("/api/tts")) {
        m.voice++;
        await new Promise(r => window.voiceReady = r);
        return new Response("", { status: 503 });
      }
      if (mode === "lateEvents" && String(input).endsWith("events/index.json")) await new Promise(r => window.eventsReady = r);
      return fetch(input,init);
    };
    window.speechSynthesis.speak = () => { m.fallback++; };
  }, { mode, key, seed });
  await p.goto(url);
  await p.locator(".screen-home").waitFor();
  return p;
}

async function start(p) {
  await p.locator(".tabbar button").nth(1).click();
  const camera = p.getByRole("checkbox",{name:"카메라로 얼굴 방향 재기"});
  assert.equal(await camera.getAttribute("aria-describedby"),"camera-use");
  assert.match(await p.locator("#camera-use").innerText(),/MediaPipe.*사용량과 성능 통계.*Google/);
  await p.locator(".screen-live button.sticky").click();
}
async function finish(p) {
  await p.locator(".live-actions").waitFor();
  await p.evaluate(() => window.m.shift += 125000);
  await p.locator(".live-actions button.primary").click();
  await p.locator(".screen-report").waitFor();
  return (await read(p)).sessions.at(-1);
}

async function measurement(mode) {
  const p = await open(mode);
  try {
    await start(p);
    const failed = ["missing","deny","audio","delayed"].includes(mode);
    if (failed) {
      if (mode === "delayed") await p.waitForFunction(() => !!window.permit);
      else await p.locator(".warn-box[role=alert]").waitFor();
      await p.evaluate(() => window.m.shift += 125000);
      await p.getByRole("button", { name:"기록 없이 나가기" }).click();
      await p.locator(".screen-home").waitFor();
      if (mode === "delayed") await p.evaluate(() => window.permit());
      const d = await read(p);
      assert.deepEqual([d.sessions.length,d.habit.affinity,d.habit.bestStreak],[0,0,0]);
    } else {
      if (mode === "retry") await p.getByRole("button",{ name:"다시 시도" }).click();
      if (mode === "model") {
        await p.waitForFunction(() => !!window.modelReady);
        assert.equal(await p.locator("video.preview").evaluate(v => !!v.srcObject), true);
      }
      const rec = await finish(p);
      if (mode === "model") await p.evaluate(() => window.modelReady());
      if (mode === "lateWake") await p.evaluate(() => window.lockReady());
      assert.ok(rec.summary.micAvailable && rec.summary.durationSec >= 125 && rec.affinityGained > 0);
    }
    await p.waitForTimeout(110);
    const s = await state(p);
    assert.equal(s.tries,mode === "missing" ? 0 : ["fallback","retry"].includes(mode) ? 2 : 1);
    assert.deepEqual([s.asr,s.stopped,s.wake,s.released,s.timers],failed ? [0,0,0,0,0] : [1,1,1,1,0]);
    if (!["missing","deny"].includes(mode)) assert.equal(s.track,"ended");
    if (mode === "model") assert.equal(s.modelsClosed,1);
    console.log("PASS",mode);
    return (await read(p)).sessions.at(-1);
  } finally { await p.close(); }
}

function fifthSession(rec) {
  const sessions = Array.from({length:4},(_,i)=>{
    const d = new Date(rec.date+"T12:00:00Z");
    d.setUTCDate(d.getUTCDate()+i-4);
    return {...rec,id:"seed"+i,date:d.toISOString().slice(0,10)};
  });
  return {sessions,habit:{affinity:300,peakLevel:4,bestStreak:4,lastPracticeDate:sessions[3].date}};
}
async function report(mode, rec) {
  const p = await open(mode,fifthSession(rec));
  try {
    await start(p);
    await finish(p);
    assert.equal((await read(p)).habit.bestStreak,5);
    if (mode === "lateEvents") await p.evaluate(()=>window.eventsReady());
    if (mode === "lateVoice") {
      await p.waitForFunction(()=>!!window.voiceReady);
      await start(p);
      await p.locator(".live-actions").waitFor();
      await p.evaluate(()=>window.voiceReady());
      await p.waitForTimeout(1500);
      assert.equal(await p.locator(".event").count(),0);
      const m = await state(p);
      assert.deepEqual([m.voice,m.fallback],[1,0]);
    } else {
      await p.locator(".event").waitFor();
      assert.equal(await p.locator(".event").count(),1);
      await p.locator(".event").getByRole("button",{name:/건너/}).click();
      await p.waitForTimeout(1350);
      assert.equal(await p.locator(".event").count(),0);
      assert.equal((await read(p)).settings.banmal,false);
    }
    console.log("PASS",mode);
  } finally { await p.close(); }
}

async function relationship(mode,rec) {
  const seed = mode === "birthday" ? {} : fifthSession(rec);
  if (mode === "off") seed.settings = {banmal:false};
  const p = await open(mode, seed);
  try {
    await p.locator(".tabbar button").nth(1).click();
    await p.getByRole("button",{name:"질문부터"}).click();
    await p.locator(".screen-live button.sticky").click();
    const saved = await finish(p);
    const after = await read(p);
    assert.deepEqual(after.openingMemory,{kind:"question",sessionId:saved.id});
    if (mode === "off") {
      await p.waitForTimeout(1400);
      assert.equal(await p.locator(".event").count(),0);
    } else {
      const text = p.locator(".event-text");
      await text.waitFor();
      const avatar = p.locator(".event .mascot");
      assert.match(await avatar.getAttribute("aria-label"), mode === "birthday" ? /수줍/ : /다정/);
      assert.match(await avatar.locator("img").getAttribute("src"), mode === "birthday" ? /shy\.webp$/ : /affectionate\.webp$/);
      if (mode === "birthday") assert.match(await text.textContent(),/생일/);
      assert.ok(await p.locator(".event-next").evaluate(el => el === document.activeElement));
      await p.keyboard.press("Enter");
      if (mode !== "birthday") await text.click();
      await p.locator(".choices").waitFor();
      await p.keyboard.press("Enter");
      assert.ok(await p.locator(".choices").evaluate(el => el === document.activeElement));
      await p.locator(".choices button").nth(mode === "allow" ? 0 : 1).click();
      if (mode !== "birthday") {
        assert.match(await text.textContent(),mode === "allow" ? /같이 보자/ : /지금처럼 할게요/);
        await text.click();
      }
      await p.locator(".event").waitFor({state:"detached"});
      const closed = await read(p);
      assert.equal(closed.habit.affinity,after.habit.affinity);
      if (mode === "birthday") assert.equal(closed.seenEvents.evt_pi_day,"2028-03-14");
      else assert.equal(closed.flags.banmal_ok,mode === "allow");
    }
    if (mode !== "birthday") {
      await p.reload();
      await p.locator(".tabbar button").nth(1).click();
      assert.match(await p.locator(".opening-cue p").textContent(),mode === "allow" ? /질문으로 시작해 볼까\?/ : /질문으로 시작해 볼까요\?/);
      await p.getByRole("button",{name:"결론부터"}).click();
      assert.match(await p.locator(".opening-cue p").textContent(),/결론이 먼저/);
    }
    console.log("PASS",mode);
  } finally { await p.close(); }
}

async function posters() {
  const p = await open("posters",{settings:{reduceMotion:"system"}});
  try {
    await p.getByRole("img",{name:/용순이/}).waitFor();
    const srcs = fs.readdirSync(path.join(dist,"mascot")).filter(s=>s.endsWith(".webp"));
    assert.equal(srcs.length,75);
    await p.evaluate(async names=>{
      const c = document.createElement("canvas");
      c.width = c.height = 480;
      const ctx = c.getContext("2d", {willReadFrequently:true});
      for (const name of names) {
        const img = new Image();
        img.src = "mascot/"+name;
        await img.decode();
        ctx.clearRect(0,0,480,480);
        ctx.drawImage(img,0,0);
        const data = ctx.getImageData(0,0,480,480).data;
        const alpha = (x,y)=>data[(y*480+x)*4+3];
        if (img.naturalWidth !== 480 || img.naturalHeight !== 480 ||
            alpha(2,2) || alpha(478,2) || alpha(252,180) < 250 || alpha(246,389) < 250) throw Error(name);
      }
    },srcs);
    await p.getByRole("button",{name:"설정"}).click();
    await p.getByLabel("용순이 옷").selectOption("cardigan");
    await p.getByRole("button",{name:"크게",exact:true}).click();
    await p.reload();
    assert.match(await p.locator(".mascot img").getAttribute("src"),/cardigan_/);
    assert.equal(await p.locator(".mascot canvas").count(),0);
    assert.equal(requests.get(p).some(path=>/^assets\/(texture|animate)-/.test(path)),false);
    await start(p);
    const active = p.locator(".live-mascot .mascot");
    await active.waitFor();
    assert.equal((await active.boundingBox()).width,144);
    assert.match(await active.locator("img").getAttribute("src"),/cardigan_/);
    await p.locator(".live-actions button.primary").click();
    await p.locator(".screen-report").waitFor();
    assert.match(await p.locator(".screen-report .mascot img").getAttribute("src"),/cardigan_/);
    console.log("PASS posters · 75 transparent cuts, system reduce, persisted outfit/size");
  } finally { await p.close(); }
}

async function posterFailure(mode) {
  const p = await open(mode,{settings:{mascotHidden:true,mascotOutfit:"cardigan",reduceMotion:mode==="missingAll"?"off":"on"}});
  try {
    const avatar = p.getByRole("img",{name:/용순이/});
    if (mode==="missingAll") {
      await avatar.locator("svg").waitFor();
      // Chromium은 차단된 요청을 performance entries에 남긴다고 보장하지 않는다.
      const failed = r => r.url().includes("assets/texture-");
      if (!requests.get(p).some(path=>path.startsWith("assets/texture-"))) await p.waitForEvent("requestfailed", failed);
      assert.ok(requests.get(p).some(path=>path.startsWith("assets/texture-")));
      assert.equal(await avatar.locator("canvas").count(),0);
    } else {
      await avatar.locator('img[src*="labcoat_"]').waitFor();
      assert.equal(await avatar.locator("img").getAttribute("alt"),"");
    }
    await start(p);
    await p.locator(".live-actions").waitFor();
    assert.equal(await p.locator(".screen-live .mascot").count(),0);
    console.log("PASS",mode,"· fallback, hidden");
  } finally { await p.close(); }
}

async function animation(mode) {
  const p = await open(mode,{settings:{reduceMotion:"off"}});
  try {
    const canvas = p.locator(".mascot canvas");
    await canvas.waitFor();
    const renderer = await canvas.getAttribute("data-renderer");
    if (mode === "canvas2d") assert.equal(renderer,"Canvas 2D");
    // Keep the same rig through rotation. Updating only the CSS size blurs the eyes.
    const original = await canvas.elementHandle();
    for (const [width,height] of [[1024,768],[390,844]]) {
      await p.setViewportSize({width,height});
      await p.waitForFunction(c=>{
        const host = c.parentElement;
        if (!host || !host.clientWidth) return false;
        const target = Math.ceil(host.clientWidth * Math.max(2,devicePixelRatio));
        const size = c.dataset.renderer === "WebGL 2" ? Math.min(768,Math.max(384,target)) : 384;
        return c.width === size && c.height === size && c === document.querySelector(".mascot canvas");
      },original);
    }
    const changed = await canvas.evaluate(async c=>{
      const sample = () => c.toDataURL("image/png");
      const first = sample();
      await new Promise(r=>setTimeout(r,600));
      return first.length>10000 && first!==sample();
    });
    assert.ok(changed);
    await p.getByRole("button",{name:"설정"}).click();
    await p.locator(".outfit-preview").scrollIntoViewIfNeeded();
    await canvas.waitFor();
    const ref = await canvas.elementHandle();
    for (const k of ["blouse","cardigan","jacket","bolero","labcoat","blouse"]) await p.getByLabel("용순이 옷").selectOption(k);
    const preview = p.getByLabel("표정 미리보기");
    assert.equal(await preview.locator("option").count(), 15);
    for (const e of ["listening", "praise", "worried", "affectionate"]) await preview.selectOption(e);
    assert.equal(await p.locator(".outfit-preview .mascot").getAttribute("aria-label"), "용순이, 다정한 미소");
    assert.ok(await ref.evaluate(c=>c===document.querySelector(".mascot canvas")));
    if (mode === "canvas2d") {
      // 정적 컷을 늦게 받는 동안 직전 화면이 남아 있고, 다음 선택을 덮어쓰지도 않는다.
      let release;
      const slow = new Promise(resolve => { release = resolve; });
      const late = "**/mascot/yongsuni_blouse_affectionate.webp";
      await p.route(late, async r=>{ await slow; await r.fallback(); });
      const pending = p.waitForRequest(late);
      await p.getByRole("button",{name:"움직임 줄이기"}).click();
      await pending;
      const still = p.locator('.outfit-preview .mascot img[src^="data:image/"]');
      await still.waitFor();
      assert.equal(await still.evaluate(img=>img.naturalWidth),384);
      assert.equal(await canvas.count(),0);
      await preview.selectOption("listening");
      const latest = p.locator('.mascot img[src$="blouse_listening.webp"]');
      await latest.waitFor();
      const response = p.waitForResponse(late);
      release();
      await (await response).finished();
      await p.waitForTimeout(100);
      assert.equal(await latest.count(),1);
    } else {
      await canvas.evaluate(c=>c.dispatchEvent(new Event("webglcontextlost")));
    }
    await p.locator('.mascot img[src*="blouse_"]').waitFor();
    assert.equal(await canvas.count(),0);
    console.log("PASS",mode,"·",renderer,"· live frames and static recovery");
  } finally { await p.close(); }
}

(async()=>{
  browser = await chromium.launch({ executablePath:process.env.TEST_CHROMIUM || undefined, args:["--enable-unsafe-swiftshader"] });
  try {
    const [rec] = await Promise.all(["fallback","missing","deny","audio","delayed","retry","lateWake","model"].map(measurement));
    await Promise.all(["lateVoice","lateEvents","stay"].map(mode=>report(mode,rec)));
    await Promise.all(["allow","later","off","birthday"].map(mode=>relationship(mode,rec)));
    await Promise.all([posters(),posterFailure("missingPoster"),posterFailure("missingAll")]);
    await animation("rig");
    await animation("canvas2d");
    assert.deepEqual(errors,[]);
  } finally { await browser.close(); }
})().catch(e=>{console.error(e,errors);process.exitCode=1;});
