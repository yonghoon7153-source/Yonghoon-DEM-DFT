// npm run build 후 Playwright와 Chromium으로 실행. 로컬 dist만 읽고 외부 요청을 차단한다.
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const path = require("node:path");
const fs = require("node:fs");
const dist = path.resolve(__dirname, "../dist");
const key = "rehearsal-lab/v1";
const url = "http://localhost:18463/app/";
const errors = [];
const read = p => p.evaluate(k => JSON.parse(localStorage.getItem(k)), key);
const state = p => p.evaluate(() => ({ ...window.m, track: window.track.readyState }));
let browser;

async function open(mode, seed = {}) {
  const p = await browser.newPage({ locale: "ko-KR", timezoneId: "Asia/Seoul", viewport: { width: 390, height: 844 } });
  p.setDefaultTimeout(5500);
  // 실제 실행 날짜에 따라 생일이 말투 이벤트를 가리지 않도록 고정한다.
  await p.clock.setFixedTime(new Date(mode === "birthday" ? "2028-03-14T12:00:00+09:00" : "2026-12-17T12:00:00+09:00"));
  p.on("pageerror", e => errors.push(String(e)));
  await p.route("**/*", async r => {
    const u = r.request().url();
    if (!u.startsWith(url)) return r.abort();
    const rel = u.slice(url.length).split("?")[0] || "index.html";
    if (rel.startsWith("assets/vision_bundle-")) return r.fulfill({ contentType: "text/javascript", body:
      "export const FilesetResolver={forVisionTasks: async()=>({})},FaceLandmarker={createFromOptions:()=>new Promise(resolve=>window.modelReady=()=>resolve({close(){window.m.modelsClosed++}}))};" });
    const f = path.resolve(dist, rel);
    if (!f.startsWith(dist + path.sep) || !fs.existsSync(f)) return r.fulfill({status:404,body:"missing"});
    return r.fulfill({ path: f });
  });
  await p.addInitScript(({ mode, key, seed }) => {
    if (!localStorage.getItem(key)) localStorage.setItem(key, JSON.stringify({ ...seed, settings: {
      useCamera: ["fallback","model"].includes(mode), voiceOn: mode === "lateVoice", reduceMotion: "on",
      useStt: true, remindOn: false, saveVideo: false, ...seed.settings,
    }}));
    const m = window.m = { tries:0, asr:0, stopped:0, wake:0, released:0, timers:0, modelsClosed:0, voice:0, fallback:0, shift:0 };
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
      if (String(input).endsWith("/api/voice")) {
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
      if (mode === "birthday") assert.match(await text.textContent(),/생일/);
      await text.click();
      if (mode !== "birthday") await text.click();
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

(async()=>{
  browser = await chromium.launch({ executablePath:process.env.TEST_CHROMIUM || undefined });
  try {
    const [rec] = await Promise.all(["fallback","missing","deny","audio","delayed","retry","lateWake","model"].map(measurement));
    await Promise.all(["lateVoice","lateEvents","stay"].map(mode=>report(mode,rec)));
    await Promise.all(["allow","later","off","birthday"].map(mode=>relationship(mode,rec)));
    assert.deepEqual(errors,[]);
  } finally { await browser.close(); }
})().catch(e=>{console.error(e,errors);process.exitCode=1;});
