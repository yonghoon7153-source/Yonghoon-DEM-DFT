// npm run build:pages 후 실행. 로컬 dist만 읽고 외부 요청을 막는다. 마이크 소리 · 받아쓰기 · 음성 합성은 모두 모의다.
// 못 하는 것: 실제 권한 창, 기기별 받아쓰기, 하은 목소리, 홈 화면 앱의 저장 공간. 실기기 시험(T1–T10)으로만 확인된다.
// 일부만 실행: node tests/practice.browser.cjs ask,keep · 다른 빌드: TEST_DIST=폴더 · 화면 저장: TEST_SHOTS=폴더
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const dist = path.resolve(process.env.TEST_DIST || path.join(__dirname, "../dist"));
const site = "http://localhost:18464/";
const key = "rehearsal-lab/v1";
const today = "2026-12-22";
const IPHONE =
  "Mozilla/5.0 (iPhone; CPU iPhone OS 26_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.1 Mobile/15E148 Safari/604.1";
const errors = [];
let browser;

/** 앞뒤가 조용한 짧은 소리. 합성 응답을 대신한다. */
function tone(seconds) {
  const rate = 16000,
    frames = Math.round(rate * seconds),
    audio = Buffer.alloc(44 + 2 * frames);
  audio.write("RIFF");
  audio.writeUInt32LE(audio.length - 8, 4);
  audio.write("WAVEfmt ", 8);
  audio.writeUInt32LE(16, 16);
  audio.writeUInt16LE(1, 20);
  audio.writeUInt16LE(1, 22);
  audio.writeUInt32LE(rate, 24);
  audio.writeUInt32LE(rate * 2, 28);
  audio.writeUInt16LE(2, 32);
  audio.writeUInt16LE(16, 34);
  audio.write("data", 36);
  audio.writeUInt32LE(frames * 2, 40);
  for (let i = Math.round(rate * 0.1); i < frames - rate * 0.1; i++)
    audio.writeInt16LE(Math.round(Math.sin((2 * Math.PI * 400 * i) / rate) * 7200), 44 + i * 2);
  return audio;
}

/** 페이지보다 먼저 들어간다. 연습 시계는 lab.run(초)과 lab.jump(초)로만 가서 느린 기계에서도 결과가 같다. */
function instrument({ key, seed, persist }) {
  if (seed && !localStorage.getItem(key)) localStorage.setItem(key, JSON.stringify(seed));
  const zero = performance.now();
  let shift = 0;
  performance.now = () => zero + shift;
  // 100ms 마다 도는 것은 측정기뿐이다. run 은 기다리지 않고 0.4초마다 한 번씩 직접 부른다.
  const sensors = new Map(),
    every = window.setInterval.bind(window),
    cancel = window.clearInterval.bind(window);
  window.setInterval = (fn, ms, ...rest) => {
    const id = every(fn, ms, ...rest);
    if (ms === 100) sensors.set(id, fn);
    return id;
  };
  window.clearInterval = (id) => {
    sensors.delete(id);
    cancel(id);
  };
  const lab = (window.lab = {
    level: 0.12, // 말하는 크기. 0.0005 면 조용하다
    asks: [],
    recognitions: [],
    jump: (sec) => (shift += sec * 1000),
    async run(sec, stop) {
      for (let left = sec; left > 1e-6; left -= 0.4) {
        shift += Math.min(left, 0.4) * 1000;
        for (const tick of [...sensors.values()]) tick();
        await new Promise((resolve) => setTimeout(resolve, 5));
        if (stop && document.querySelector(stop)) return true;
      }
      return !stop;
    },
    hear(transcript) {
      const result = [{ transcript, confidence: 0.95 }];
      result.isFinal = true;
      lab.recognitions.at(-1).onresult({ results: [result], resultIndex: 0 });
    },
  });
  AnalyserNode.prototype.getFloatTimeDomainData = (a) => a.fill(lab.level);
  window.SpeechRecognition = window.webkitSpeechRecognition = class {
    start() {
      lab.recognitions.push(this);
      this.onstart?.();
    }
    stop() {
      this.onend?.();
    }
    abort() {
      this.onend?.();
    }
  };
  if (persist === "none") Object.defineProperty(navigator, "storage", { value: undefined, configurable: true });
  else {
    let kept = false;
    navigator.storage.persist = async () => {
      lab.asks.push(navigator.userActivation.isActive);
      return (kept = persist === true);
    };
    navigator.storage.persisted = async () => kept;
  }
}

/** seed 가 없으면 처음 온 사람. voice: "ok" | "down", closed: iPhone 받아쓰기를 닫은 빌드처럼 연다. */
async function open({ seed = null, size = [390, 844], ua, hash = "", persist = false, voice = "down", closed = false } = {}) {
  const context = await browser.newContext({
    locale: "ko-KR",
    timezoneId: "Asia/Seoul",
    viewport: { width: size[0], height: size[1] },
    reducedMotion: "reduce",
    permissions: ["microphone", "camera"],
    ...(ua && { userAgent: ua }),
  });
  const p = await context.newPage();
  p.setDefaultTimeout(9000);
  p.spoken = [];
  p.closedIn = 0;
  p.on("pageerror", (e) => errors.push(String(e)));
  await p.clock.setFixedTime(new Date(`${today}T09:00:00+09:00`));
  await p.route("**/*", async (route) => {
    const request = route.request(),
      url = request.url();
    if (url.startsWith("blob:") || url.startsWith("data:")) return route.fallback();
    if (!url.startsWith(site)) return route.abort();
    const rel = decodeURIComponent(url.slice(site.length).split(/[?#]/)[0]) || "index.html";
    if (rel === "api/tts" && voice === "ok") {
      if (request.method() === "GET") return route.fulfill({ json: { ok: true, voice: "하은", code: "ready" } });
      p.spoken.push(JSON.parse(request.postData()));
      return route.fulfill({ contentType: "audio/wav", body: tone(1) });
    }
    if (rel.startsWith("api/")) return route.fulfill({ status: 503, json: { ok: false, code: "unconfigured" } });
    const file = path.resolve(dist, rel);
    if (!file.startsWith(dist + path.sep) || !fs.existsSync(file)) {
      errors.push("없는 경로 " + rel);
      return route.fulfill({ status: 404, body: "missing" });
    }
    if (closed && rel.endsWith(".js")) {
      const body = fs.readFileSync(file, "utf8").replace(/\bliveSpeech:!0/g, () => (p.closedIn++, "liveSpeech:!1"));
      return route.fulfill({ contentType: "text/javascript", body });
    }
    return route.fulfill({ path: file });
  });
  await p.addInitScript(instrument, { key, seed, persist });
  await p.goto(site + hash);
  await p.locator(".app").waitFor();
  if (closed) assert.equal(p.closedIn, 1, "빌드에서 liveSpeech 값을 찾지 못했어요");
  return p;
}

const summary = { durationSec: 152, speakingSec: 120, sttAvailable: true, micAvailable: true, volumeAvailable: true, camAvailable: true, syllablesPerMin: 300, fillersPerMin: 2, fillerCounts: {}, longPausesPer3Min: 0, meanVolumeDb: -30, pitchStdSemitones: 3, cameraFacingPct: 80, facePresentPct: 95, smileMean: 0.2, keywordHitPct: null, hookInFirstMinute: 1, missedKeywords: [] };
const session = (o) => ({ id: "s1", startedAt: today + "T00:00:00Z", date: today, talkId: "free", personaId: "advisor", topic: "도서관 좌석 개선", difficulty: "normal", measurement: { camera: true, speech: true, localOnly: false }, summary, findings: [], axes: [], timeline: [], transcript: "", qa: [], ...o });
const saved = ({ settings, flags, habit, ...o } = {}) => ({
  settings: { useCamera: false, useStt: false, saveVideo: false, voiceOn: false, remindOn: false, ...settings },
  flags: { "welcome:v2": true, "measurement:v1": true, ...flags },
  habit: { affinity: 0, peakLevel: 1, lastPracticeDate: null, decayAppliedThrough: null, absenceDecay: 0, bestStreak: 0, unlocked: ["outfit:labcoat"], pendingComeback: false, log: [], ...habit },
  lastGreetDate: null, sessions: [], manualLog: [], recentLines: [], ...o,
});

const btn = (p, name) => p.getByRole("button", { name, exact: true });
const dialog = (p, name) => p.getByRole("dialog").getByRole("button", { name, exact: true });
const text = async (p, selector) => (await p.locator(selector).first().innerText()).replace(/\s+/g, " ").trim();
const all = async (p, selector) => (await p.locator(selector).allInnerTexts()).map((x) => x.replace(/\s+/g, " ").trim());
const read = (p) => p.evaluate((k) => JSON.parse(localStorage.getItem(k)), key);
const tab = (p, name) => p.locator(".tabbar").getByRole("button", { name }).click();
const run = (p, sec, stop) => p.evaluate(([a, b]) => lab.run(a, b), [sec, stop]);
const quiet = (p, on = true) => p.evaluate((x) => (lab.level = x ? 0.0005 : 0.12), on);
const metrics = (p) => all(p, ".lamps li, .chips li");
/** 말한 시간이 중요하지 않을 때 시계만 건너뛰고, 화면의 시간이 따라올 때까지 기다린다. */
async function jump(p, sec) {
  await p.evaluate(async (sec) => {
    const shown = () => document.querySelector(".live-top .rec").textContent.match(/\d+/g).reduce((m, s) => m * 60 + +s, 0);
    const goal = shown() + sec - 1;
    lab.jump(sec);
    for (let i = 0; i < 300 && shown() < goal; i++) await new Promise((resolve) => setTimeout(resolve, 20));
    if (shown() < goal) throw Error("연습 시계가 따라오지 않아요");
  }, sec);
}
async function begin(p) {
  await tab(p, "연습");
  await btn(p, "측정 시작").click();
  await p.locator(".live").waitFor();
}
async function finish(p) {
  await btn(p, "끝내기").click();
  await p.locator(".screen-report").waitFor();
}
async function shot(p, name) {
  if (process.env.TEST_SHOTS) await p.screenshot({ path: path.join(process.env.TEST_SHOTS, `${name}-${p.viewportSize().width}.png`) });
}
/** 가로로 넘치거나 창 자체가 움직이면 하단 탭이 밀린다. */
async function settled(p) {
  const state = await p.evaluate(() => [document.documentElement.scrollWidth - innerWidth, scrollY]);
  assert.deepEqual(state, [0, 0], "화면이 가로로 넘치거나 창이 밀렸어요");
}

const tests = {
  /** 고른 주제와 청중으로 바로 측정 방식 창까지. ‘마이크만’으로 잴 수 있는 미션과 지표만. 2분 전에는 기준을 알린다. */
  async first(size) {
    const p = await open({ size });
    await p.locator(".begin-today").click();
    await p.locator(".quick input").fill("동네 도서관 좌석");
    await btn(p, "다음 · 청중 고르기").click();
    await btn(p, "학회 리뷰어").click();
    await p.getByRole("dialog").getByRole("heading", { name: "어떻게 연습할까요?" }).waitFor();
    assert.equal(await p.locator('[aria-label="청중 선택"] button').count(), 0, "이미 고른 청중을 다시 묻지 않는다");
    assert.equal(await p.locator('[aria-label="발표 주제"]').count(), 0, "이미 적은 주제를 다시 묻지 않는다");
    assert.equal(await text(p, ".picked"), "학회 리뷰어 동네 도서관 좌석");
    await shot(p, "first-sheet");
    await dialog(p, "마이크만으로 시작").click();
    await p.locator(".live").waitFor();
    await run(p, 1);
    const shown = await metrics(p);
    assert.ok(shown.length > 0 && !shown.some((x) => /속도|군말|흐름|카메라|태도/.test(x)), "잴 수 없는 지표: " + shown);
    await jump(p, 62);
    assert.equal(await text(p, ".live-credit > span"), "2:00부터 연속 기록");
    await shot(p, "first-live");
    await finish(p);
    assert.match((await all(p, ".gain")).join(), /2분부터 달력과 연속 기록에 들어가요\(이번 1분 \d+초\)/);
    await shot(p, "first-report");
    const d = await read(p),
      [rec] = d.sessions;
    assert.deepEqual([rec.topic, rec.personaId, rec.measurement], ["동네 도서관 좌석", "reviewer", { camera: false, speech: false, localOnly: true }]);
    assert.ok(!["m-pace", "m-filler", "m-eye"].includes(rec.missionId), "마이크로 이룰 수 없는 미션 " + rec.missionId);
    assert.equal(d.habit.lastPracticeDate, null, "2분 전에는 연습한 날이 아니다");
    await settled(p);
  },

  /** 고른 뒤에도 바꿀 수 있고, 측정 방식 창에서 수동 연습으로 갈 수 있다. */
  async change() {
    const p = await open();
    await p.locator(".begin-today").click();
    await p.locator(".quick input").fill("도서관");
    await btn(p, "다음 · 청중 고르기").click();
    await btn(p, "동료").click();
    await dialog(p, "취소").click();
    await btn(p, "주제와 청중 바꾸기").click();
    assert.equal(await text(p, '[aria-label="청중 선택"] .on'), "동료");
    assert.equal(await p.getByLabel("발표 주제 (선택)").inputValue(), "도서관");
    await btn(p, "측정 방식 선택").click();
    await dialog(p, "수동 연습 · 기기 없이 시간과 질문만").click();
    await p.locator(".live").waitFor();
    assert.match(await text(p, ".live-top"), /수동 연습/);
    assert.equal((await metrics(p)).length, 0);
    await jump(p, 130);
    await btn(p, "끝내기").click();
    await btn(p, "수동 기록 저장").click();
    await p.locator(".screen-history").waitFor();
    assert.equal((await read(p)).manualLog.length, 1);
    await tab(p, "홈");
    assert.equal((await all(p, ".home-habit dd"))[2], "연습 완료");
    await settled(p);
  },

  /** 2분을 넘기면 연습한 날로 세고, 미션 목표를 못 이루면 ‘미션 완료’라고 하지 않는다. */
  async credit(size) {
    const p = await open({ size, seed: saved() });
    await p.locator(".begin-today").click();
    await btn(p, "측정 시작").click();
    await p.locator(".live").waitFor();
    await jump(p, 128);
    assert.equal(await text(p, ".live-credit > span"), "2분 채웠어요");
    await finish(p);
    assert.doesNotMatch((await all(p, ".gain")).join(), /2분부터/);
    const d = await read(p);
    assert.equal(d.habit.lastPracticeDate, today);
    await tab(p, "홈");
    const met = d.sessions[0].missionMet;
    assert.equal((await all(p, ".home-habit dd"))[2], met ? "미션 완료" : "연습 완료");
    assert.match(await text(p, ".practice-length"), met ? /^오늘 미션 완료$/ : /^오늘 연습 완료 · 더 해 볼 미션$/);
    // 이미 채운 날의 짧은 연습에는 2분 안내를 붙이지 않는다
    await p.clock.setFixedTime(new Date(`${today}T09:20:00+09:00`));
    await begin(p);
    assert.equal(await p.locator(".live-credit").count(), 0);
    await jump(p, 30);
    await finish(p);
    assert.doesNotMatch((await all(p, ".gain")).join(), /2분부터/);
    await settled(p);
  },

  /** 2분 안내 줄이 생겨도, 작은 폰에서 글자를 200%로 키웠을 때 카메라 칸이 남고 아래 버튼이 화면 안에 있다. */
  async large() {
    const p = await open({ size: [320, 568], seed: saved({ settings: { useCamera: true, useStt: true } }) });
    await begin(p);
    await p.locator(".live-credit").waitFor();
    await p.evaluate(() => (document.documentElement.style.fontSize = "200%"));
    await shot(p, "large");
    const [panel, buttons] = await p.evaluate(() => [
      document.querySelector(".camera-panel").offsetHeight,
      document.querySelector(".live-actions").getBoundingClientRect().bottom,
    ]);
    assert.ok(panel >= 58, `카메라 칸이 ${panel}px`);
    assert.ok(buttons <= 568, `아래 버튼이 ${buttons}px 까지 내려갔다`);
    await settled(p);
  },

  /** 이름을 안 바꾼 사람을 ‘발표자님’으로 부르지 않고, 같은 날에는 같은 말로 맞는다. */
  async home() {
    for (const [name, o, dd, label] of [
      ["오늘 전", {}, /^\d+분$/, "오늘의 미션"],
      ["닷새 쉼", { sessions: [session({ date: "2026-12-17" })], habit: { lastPracticeDate: "2026-12-17" } }, /^\d+분$/, "다시 만난 날"],
      ["연습만", { sessions: [session({ missionId: "m-qa", missionMet: false })], habit: { lastPracticeDate: today } }, /^연습 완료$/, "오늘 연습 완료 · 더 해 볼 미션"],
    ]) {
      const p = await open({ seed: saved(o) });
      await p.locator(".bubble:not(.typing)").first().waitFor();
      assert.match((await all(p, ".home-habit dd"))[2], dd, name);
      assert.equal(await text(p, ".practice-length"), label);
      const lines = [];
      for (let i = 0; i < 4; i++) {
        lines.push((await all(p, ".home-scene .bubble")).join(" / "));
        await tab(p, "기록");
        await tab(p, "홈");
        await p.locator(".home-scene .bubble").first().waitFor();
      }
      assert.doesNotMatch(lines.join(), /발표자|님/, name);
      assert.equal(new Set(lines.slice(1)).size, 1, `${name}: 다시 들어올 때마다 말이 바뀐다`);
      await settled(p);
      await p.context().close();
    }
  },

  /** 연습 중에는 짧은 한 줄, 멈추고 들을 때는 긴 문장. 반말은 허락한 사이에만. */
  async cue() {
    for (const casual of [false, true]) {
      const p = await open({
        voice: "ok",
        seed: saved({
          settings: { useStt: true, voiceOn: true, voiceVolume: 0.6, banmal: casual, name: "지민" },
          flags: casual ? { banmal_ok: true } : {},
          habit: { affinity: 520, peakLevel: 5, lastPracticeDate: "2026-12-21", decayAppliedThrough: "2026-12-21", bestStreak: 6 },
        }),
      });
      await begin(p);
      await run(p, 18);
      await p.evaluate(() => lab.hear("가".repeat(140))); // 최근 20초에 140음절이면 목표보다 빠르다
      assert.ok(await run(p, 5, ".nudge"), "빠르다는 안내가 떠야 한다");
      const line = await p.locator(".nudge").evaluate((e) => e.firstChild.textContent.trim());
      assert.ok(line.length <= 14, "연습 중에 읽기에는 길다: " + line);
      await shot(p, casual ? "cue-casual" : "cue-polite");
      await btn(p, "멈추고 듣기").click();
      assert.equal(await text(p, ".cue-copy p"), casual ? "조금 빨라졌어. 다음 문장 끝에서 한 박자 쉬어 봐." : "조금 빨라졌어요. 다음 문장 끝에서 한 박자 쉬어 봐요.");
      await btn(p, "여기까지 끝내기").click();
      await p.locator(".screen-report").waitFor();
      const [{ timeline }] = (await read(p)).sessions;
      assert.deepEqual(timeline.filter((e) => e.kind === "nudge").map((e) => e.ref), ["D-PACE"]);
      await settled(p);
      await p.context().close();
    }
  },

  /** 자동 듣기를 켜면 질문을 읽는 동안 측정이 멈추고, 답변 시간은 ‘답변 시작’부터 잰다. */
  async ask(size) {
    const p = await open({ size, voice: "ok", seed: saved({ settings: { voiceOn: true, voiceVolume: 0.6 } }) });
    await tab(p, "연습");
    await btn(p, "학회 리뷰어").click();
    await p.getByLabel("이번 연습에서 코칭과 질문 자동으로 듣기").check();
    await btn(p, "측정 시작").click();
    await p.locator(".live").waitFor();
    assert.equal(await text(p, ".off-note"), "용순이 · 학회 리뷰어 역할");
    await run(p, 62);
    await quiet(p);
    assert.ok(await run(p, 6, ".asking"), "질문을 읽는 화면이 떠야 한다");
    assert.equal(await text(p, ".session-status h1"), "질문이 들어왔어요");
    await shot(p, "ask");
    await btn(p, "다시 듣기").waitFor({ timeout: 15000 });
    const question = await text(p, ".asking h2");
    assert.equal(p.spoken.at(-1).text, question);
    await p.evaluate(() => lab.jump(30)); // 멈춘 동안 생각한 30초
    await btn(p, "답변 시작").click();
    await p.locator(".live .qcard").waitFor();
    assert.equal(await text(p, ".qcard h2"), question);
    await quiet(p, false);
    await run(p, 12);
    await btn(p, "답변 끝").click();
    await finish(p);
    const { qa, summary } = (await read(p)).sessions[0];
    assert.equal(qa.length, 1);
    assert.ok(Math.abs(qa[0].durationSec - 12) <= 1, "답변 시간 " + qa[0].durationSec);
    assert.ok(summary.durationSec < 90, "멈춘 시간이 연습 시간에 들어갔다: " + summary.durationSec);
    await settled(p);
  },

  /** 목소리가 안 나오면 글자로 보여 주고 다시 멈추지 않는다. iPhone 은 실기기 시험 전이라 글자만 쓴다. */
  async quietAsk() {
    for (const ua of [undefined, IPHONE]) {
      const p = await open({ ua, voice: ua ? "ok" : "down", seed: saved({ settings: { voiceOn: true, voiceVolume: 0.6 } }) });
      await tab(p, "연습");
      await p.getByLabel(ua ? "이번 연습에서 코칭 자동으로 듣기" : "이번 연습에서 코칭과 질문 자동으로 듣기").check();
      await btn(p, "측정 시작").click();
      await p.locator(".live").waitFor();
      await run(p, 62);
      await quiet(p);
      if (ua) {
        assert.ok(await run(p, 6, ".qcard"));
        assert.equal(p.spoken.length, 0, "iPhone 에서는 질문을 합성하지 않는다");
      } else {
        assert.ok(await run(p, 6, ".asking"));
        await p.getByText("목소리를 불러오지 못했어요. 다음 질문부터는 멈추지 않고 글자로 보여 드릴게요.").waitFor();
        await btn(p, "답변 시작").click();
        await btn(p, "답변 끝").click();
        await btn(p, "질문 받기").click();
        await p.locator(".live .qcard").waitFor();
      }
      assert.equal(await p.locator(".asking").count(), 0);
      await settled(p);
      await p.context().close();
    }
  },

  /** 첫 기록을 저장하는 탭 안에서 한 번만 부탁하고, 답을 그대로 보여 준다. 저장은 답과 상관없이 된다. */
  async keep(size) {
    for (const [persist, line, asks] of [
      [false, "기록은 이 기기에만 있어요. 기록 지키기", [true]],
      [true, "브라우저가 기록을 지키고 있어요. 기록 지키기", [true]],
      ["none", "", []],
    ]) {
      const p = await open({ size, persist, seed: saved() });
      await begin(p);
      await jump(p, 40);
      assert.deepEqual(await p.evaluate(() => lab.asks), [], "기록을 저장하기 전에는 묻지 않는다");
      await finish(p);
      assert.deepEqual(await p.evaluate(() => lab.asks), asks);
      assert.equal((await read(p)).sessions.length, 1);
      const said = p.locator(".report-actions [role=status]", { hasText: "기록 지키기" });
      if (line) assert.equal((await said.innerText()).trim(), line);
      if (persist === false) {
        await btn(said, "기록 지키기").click();
        await p.locator("#keep-title").waitFor();
        assert.match(await text(p, ".keep-records"), /아직 허락받지 못했어요/);
        await shot(p, "keep");
        await settled(p);
        await p.clock.setFixedTime(new Date(`${today}T09:20:00+09:00`));
        await begin(p);
        await finish(p);
        assert.equal((await p.evaluate(() => lab.asks)).length, 1, "같은 날 다시 묻지 않는다");
      }
      await p.context().close();
    }
  },

  /** 기록 탭에서 바로 내보내고, 파일에는 저장된 기록이 그대로 들어 있다. */
  async backup() {
    const p = await open({ ua: IPHONE, hash: "#history", seed: saved({ sessions: [session()], prepMemo: "질문 순서" }) });
    await p.locator(".keep-records summary").click();
    assert.match(await text(p, ".keep-records"), /기록은 옮겨지지 않아요/);
    await btn(p, "기록과 설정 내보내기").click();
    await p.waitForTimeout(400); // 창이 열린 직후의 두 번째 탭은 앱이 무시한다
    const [file] = await Promise.all([p.waitForEvent("download"), dialog(p, "내려받기").click()]);
    const data = JSON.parse(fs.readFileSync(await file.path(), "utf8"));
    assert.deepEqual(data.sessions, (await read(p)).sessions);
    assert.equal(data.prepMemo, "질문 순서");
    await settled(p);
  },

  /** 실기기 시험 T3 · T4 가 실패해 iPhone 받아쓰기를 닫을 때의 화면. 같은 빌드의 값만 바꿔 미리 확인한다. */
  async closed() {
    const first = await open({ ua: IPHONE, closed: true });
    assert.equal(await text(first, ".practice-line"), "시작할 때 고르면 시선도 재요.");
    await first.context().close();
    const seed = saved({ settings: { useStt: true, useCamera: true } });
    delete seed.flags["measurement:v1"];
    for (const [ua, closed, starts] of [
      [IPHONE, true, 0],
      [IPHONE, false, 1],
      [undefined, true, 1],
    ]) {
      const p = await open({ ua, closed, seed });
      await tab(p, "연습");
      assert.equal(await p.getByLabel("이번 연습에서 받아쓰기 사용").count(), starts);
      await btn(p, "측정 방식 선택").click();
      await dialog(p, starts ? "전체 코칭으로 시작 · 외부 전송 동의" : "카메라까지 켜고 시작 · 외부 전송 동의").click();
      await p.locator(".live").waitFor();
      await run(p, 1);
      assert.equal(await p.evaluate(() => lab.recognitions.length), starts, "받아쓰기를 시작한 횟수");
      assert.equal((await metrics(p)).some((x) => /속도|군말/.test(x)), !!starts);
      await jump(p, 130);
      await finish(p);
      const why = await text(p, ".missing-metrics");
      if (!starts) assert.match(why, /iPhone과 iPad에서는 연습 중 받아쓰기를 쓰지 않아 말속도·군말을 재지 않아요/);
      else assert.doesNotMatch(why, /iPhone과 iPad에서는/);
      await settled(p);
      await p.context().close();
    }
  },
};

const PHONES = { first: [[390, 844], [320, 568], [1280, 800]], credit: [[390, 844], [740, 360]], ask: [[390, 844], [320, 568]], keep: [[390, 844], [320, 568]] };

(async () => {
  assert.ok(fs.existsSync(path.join(dist, "_headers")), "npm run build:pages 를 먼저 실행해 주세요: " + dist);
  const only = process.argv[2]?.split(",");
  for (const name of only ?? []) assert.ok(tests[name], "없는 시험 " + name);
  const jobs = Object.keys(tests)
    .filter((name) => !only || only.includes(name))
    .flatMap((name) => (PHONES[name] ?? [undefined]).map((size) => [name, size]));
  const count = jobs.length,
    failed = [];
  browser = await chromium.launch({
    executablePath: process.env.TEST_CHROMIUM || undefined,
    args: [
      "--use-fake-device-for-media-stream",
      "--use-fake-ui-for-media-stream",
      "--autoplay-policy=no-user-gesture-required",
      ...(process.env.TEST_SHOTS ? [] : ["--disable-3d-apis"]), // 캐릭터 그림은 보지 않는다. 소프트웨어 WebGL 은 느리다
    ],
  });
  const work = async () => {
    for (let job; (job = jobs.shift()); ) {
      const [name, size] = job,
        label = size ? `${name} ${size.join("x")}` : name;
      try {
        await tests[name](size);
        console.log("ok  ", label);
      } catch (e) {
        failed.push(label);
        console.log("FAIL", label, "\n    " + String(e.stack ?? e).split("\n").slice(0, 6).join("\n    "));
      }
    }
  };
  await Promise.all([work(), work()]);
  await browser.close();
  console.log(`${count - failed.length}/${count} 통과 · 페이지 오류 ${errors.length}`);
  if (errors.length) console.log([...new Set(errors)].slice(0, 5).join("\n"));
  process.exitCode = failed.length || errors.length ? 1 : 0;
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
