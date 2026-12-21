// 빌드 후 로컬 Pages에서 실행. 합성 요청은 모두 차단하고 앞뒤 무음이 있는 WAV만 반환한다.
const { chromium, webkit } = require("playwright");
const assert = require("node:assert/strict");
const site = process.env.SITE || "https://127.0.0.1:8797";
const btn = (p, name) => p.getByRole("button", { name, exact: true });
const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

function padded() {
  const rate = 16000,
    frames = rate * 1.25,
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
  for (let i = rate * 0.2; i < rate * 0.95; i++)
    audio.writeInt16LE(Math.round(Math.sin((2 * Math.PI * 400 * i) / rate) * 7200), 44 + i * 2);
  return audio;
}

function instrument() {
  const t = (window.flow = { clips: [], posts: [], abort: 0, stops: 0, fallback: [], ui: [] });
  let ac;
  const fetch = window.fetch.bind(window);
  window.fetch = (url, opts) => {
    if (String(url).endsWith("/api/tts") && opts?.method === "POST") {
      t.posts.push(ac?.currentTime ?? 0);
      opts.signal?.addEventListener("abort", () => t.abort++);
    }
    return fetch(url, opts);
  };
  const proto = AudioBufferSourceNode.prototype,
    start = proto.start,
    stop = proto.stop;
  proto.start = function (when = 0, offset = 0, duration) {
    if (this.buffer?.duration > 0.1) {
      ac = this.context;
      const clip = {
        queueAt: ac.currentTime,
        from: when + 0.2 - offset,
        to: when + 0.95 - offset,
        offset,
        duration,
      };
      t.clips.push(clip);
      this.addEventListener("ended", () => {
        clip.ended = true;
      });
    }
    return start.apply(this, arguments);
  };
  proto.stop = function () {
    if (this.buffer?.duration > 0.1) t.stops++;
    return stop.apply(this, arguments);
  };
  const observe = () => {
    const count = document.querySelectorAll(".stage-talk .bubble:not(.typing)").length;
    const mascot = document.querySelector(".stage-cast .mascot");
    const face = mascot?.getAttribute("aria-label");
    const last = t.ui[t.ui.length - 1];
    if (last?.count !== count || last?.face !== face) {
      const at = ac?.currentTime ?? 0;
      const y = mascot?.getBoundingClientRect().top;
      const shown = document.querySelector(".stage-talk .bubbles")?.textContent;
      t.ui.push({ at, count, face, y, shown });
    }
  };
  new MutationObserver(observe).observe(document, {
    attributes: true,
    attributeFilter: ["aria-label"],
    childList: true,
    subtree: true,
  });
  Object.defineProperty(window, "SpeechSynthesisUtterance", {
    value: class {
      constructor(text) {
        this.text = text;
      }
    },
  });
  Object.defineProperty(window, "speechSynthesis", {
    value: {
      speak(u) {
        t.fallback.push(u.text);
        setTimeout(() => u.onstart(), 60);
        setTimeout(() => u.onend(), 260);
      },
      cancel() {},
      getVoices() {
        return [];
      },
    },
  });
}

// 숨겨 둔 다음 문장은 접근성 트리와 텍스트에 나타나지 않고, 발성 시 그림의 위치가 바뀌지 않는다.
function checkCast(flow, transcript) {
  const seen = transcript.map((_, i) => flow.ui.findLast((u) => u.count === i + 1));
  for (const [i, frame] of seen.entries()) {
    assert.ok(Number.isFinite(frame?.y), JSON.stringify(flow.ui));
    assert.equal(frame.shown, transcript.slice(0, i + 1).join(""));
    assert.ok(Math.abs(frame.y - seen[0].y) <= 1, `대사 중 용순이 위치 변경 ${JSON.stringify(seen)}`);
  }
}

async function check(browser, mode) {
  const p = await browser.newPage({
    viewport: { width: 390, height: 844 },
    hasTouch: true,
    isMobile: true,
    locale: "ko-KR",
    ignoreHTTPSErrors: site.startsWith("https://127."),
  });
  p.setDefaultTimeout(11000);
  const errors = [],
    posts = [];
  p.on("pageerror", (e) => errors.push(e.message));
  let release;
  const hold = new Promise((r) => (release = r));
  const file = padded();
  await p.route("**/*", async (route) => {
    const r = route.request(),
      url = new URL(r.url());
    if (url.origin !== site) return route.abort();
    if (url.pathname === "/api/tts") {
      if (r.method() === "GET") return route.fulfill({ json: { ok: true, voice: "하은" } });
      const n = posts.push(r.postDataJSON());
      if ((mode === "normal" && n === 1) || (["abort", "event"].includes(mode) && n === 2)) await hold;
      if ((mode === "fallback" && n > 1) || mode === "optin" || mode === "migrate")
        return route.fulfill({ status: 503, json: { ok: false, code: "quota" } });
      await delay(65);
      return route.fulfill({ contentType: "audio/wav", body: file }).catch(() => {});
    }
    if (mode === "event" && url.pathname.endsWith("/evt_pi_day.json"))
      return route.fulfill({
        json: {
          id: "evt_pi_day",
          formatVersion: 1,
          title: "선택 검사",
          trigger: { type: "manual" },
          lines: [
            { speaker: "yongsuni", emotion: "nod", text: "잠깐만요." },
            { speaker: "yongsuni", emotion: "question", text: "어느 쪽으로 해 볼까요?" },
            {
              type: "choice",
              options: [
                { label: "앞부분", goto: "a" },
                { label: "뒷부분", goto: "b" },
              ],
            },
            { speaker: "yongsuni", label: "a", text: "처음부터 들어 볼게요.", goto: "end" },
            { speaker: "yongsuni", label: "b", text: "마지막 문장부터 들어 볼게요.", goto: "end" },
          ],
        },
      });
    if (url.pathname === "/api/config") return route.fulfill({ json: { driveClientId: null } });
    return r.method() === "GET" ? route.continue() : route.abort();
  });
  await p.addInitScript(instrument);
  await p.addInitScript((mode) => {
    if (mode === "native") {
      window.AudioContext = window.webkitAudioContext = undefined;
      window.mediaLog = [];
      const play = HTMLMediaElement.prototype.play;
      HTMLMediaElement.prototype.play = function () {
        for (const k of ["playing", "ended"]) this.addEventListener(k, () => window.mediaLog.push(k));
        return play.call(this);
      };
    }
    localStorage.setItem(
      "rehearsal-lab/v1",
      JSON.stringify({
        settings: {
          voiceOn: mode !== "silent-report",
          voiceBrowserFallback: true,
          deviceVoiceConsent: mode === "migrate" ? undefined : 1,
          reduceMotion: "on",
          remindOn: false,
          name: "지민",
        },
        habit: mode === "silent-report" ? { affinity: 325, peakLevel: 4 } : undefined,
        seenEvents: mode === "event" ? { evt_pi_day: "2026-03-14" } : {},
        sessions:
          mode === "report" || mode === "silent-report"
            ? [
                {
                  id: "flow",
                  date: "2026-12-17",
                  startedAt: "2026-12-17T02:00:00.000Z",
                  talkId: "flow",
                  personaId: "",
                  summary: {
                    durationSec: 180,
                    speakingSec: 120,
                    syllablesPerMin: 386,
                    micAvailable: true,
                    sttAvailable: true,
                  },
                  axes: [],
                  qa: [],
                  transcript: "",
                  timeline: [],
                  findings: [{ id: "D-PACE", severity: "P1", value: 386, note: "" }],
                },
              ]
            : [],
      }),
    );
  }, mode);
  try {
    await p.goto(site + "/");
    if (mode === "silent-report") {
      // 음성이 꺼진 저장 리포트는 세 줄이 한꺼번에 보인다. 첫 줄(다정함)로 돌아가면 안 된다.
      await btn(p, "기록").tap();
      await p.getByRole("button", { name: /속도 386/ }).tap();
      const stage = p.locator(".stage.compact");
      await stage.locator(".bubble").nth(2).waitFor();
      assert.equal(await stage.locator(".bubble").count(), 3);
      await stage.locator('.mascot-poster img[src$="_encourage.webp"]').waitFor();
      assert.equal(await stage.locator(".mascot").getAttribute("aria-label"), "용순이, 격려");
      assert.equal(posts.length, 0);
      assert.deepEqual(errors, []);
      console.log("PASS", browser.browserType().name(), "muted history keeps final expression");
      return;
    }
    await btn(p, "목소리 듣기").waitFor();
    assert.equal(posts.length, 0);
    const text = p.locator(".stage-talk .bubble:not(.typing)");
    if (mode === "report" || mode === "event") {
      await btn(p, "기록").tap();
      if (mode === "event") {
        await p.getByRole("button", { name: /선택 검사/ }).tap();
        await p.waitForFunction(() => window.flow.posts.length === 2);
        await p.locator(".event-text").tap();
        await p.waitForTimeout(120);
        release();
        await p.getByText("어느 쪽으로 해 볼까요?", { exact: true }).waitFor();
        await p.waitForFunction(() => window.flow.clips.length >= 2);
        assert.equal(posts.length, 2, "수동 다음 줄이 진행 중인 프리페치를 재사용");
        await p.locator(".event-text").tap();
        await btn(p, "뒷부분").waitFor();
        assert.equal(posts.length, 2, "선택 전 분기 합성 금지");
        await btn(p, "뒷부분").tap();
        await p.waitForFunction(() => window.flow.clips.length === 3);
        assert.equal(posts[2].text, "마지막 문장부터 들어 볼게요.");
        await btn(p, "닫기").tap();
        console.log("PASS", browser.browserType().name(), "event prefetch handoff and choice gate");
      } else {
        await p.getByRole("button", { name: /속도 386/ }).tap();
        await btn(p, "피드백 듣기").tap();
        await p.waitForFunction(() => window.flow.clips.length === 3);
        await btn(p, "피드백 듣기").waitFor();
        assert.deepEqual(
          posts.map((p) => p.emotion),
          ["nod", "professor", "nod"],
        );
        const transcript = await text.allTextContents();
        assert.deepEqual(
          transcript,
          posts.map((b) => b.text.replace(/\[\[[^\]]*\]\]/g, "").trim()),
        );
        checkCast(await p.evaluate(() => window.flow), transcript);
        assert.match(transcript[1], /분당 386음절/);
        assert.match(transcript[2], /쉬어 볼까요/);
        console.log("PASS", browser.browserType().name(), "report, number, tip, expressions");
      }
      assert.deepEqual(errors, []);
      return;
    }
    await btn(p, "목소리 듣기").tap();
    if (mode === "native") {
      await p.waitForFunction(() => window.flow.posts.length === 2);
      assert.deepEqual(await p.evaluate(() => window.mediaLog), ["playing"]);
      await btn(p, "다시 듣기").waitFor();
      assert.deepEqual(await p.evaluate(() => window.mediaLog), [
        "playing",
        "ended",
        "playing",
        "ended",
        "playing",
        "ended",
      ]);
      console.log("PASS", browser.browserType().name(), "HTML audio prefetch without Web Audio");
    } else if (mode === "normal") {
      await p.waitForFunction(
        () => document.querySelectorAll(".stage-talk .bubble:not(.typing)").length === 1,
      );
      assert.equal((await p.evaluate(() => window.flow)).clips.length, 0);
      assert.equal(posts.length, 1);
      const speech = p.locator(".stage-talk .bubbles");
      assert.equal(await speech.innerText(), await text.first().innerText());
      const firstSpoken = await speech.ariaSnapshot();
      assert.ok(firstSpoken.includes(await text.first().innerText()));
      release();
      await btn(p, "다시 듣기").waitFor();
      const t = await p.evaluate(() => window.flow);
      assert.equal(t.clips.length, 3);
      assert.equal(new Set(posts.map((b) => b.text)).size, 3);
      assert.equal(t.fallback.length, 0);
      assert.ok(t.posts[1] < t.clips[0].to && t.posts[2] < t.clips[1].to);
      assert.deepEqual(
        (await text.allTextContents()).map((s) => s.replace("지민 님, ", "지민님 ")),
        posts.map((b) => b.text.replace(/\[\[[^\]]*\]\]/g, "").trim()),
      );
      const transcript = await text.allTextContents();
      for (const line of transcript.slice(1)) assert.ok(!firstSpoken.includes(line));
      checkCast(t, transcript);
      const gaps = [1, 2].map((i) => Math.round((t.clips[i].from - t.clips[i - 1].to) * 1000));
      const sync = [1, 2].map((i) => {
        const shown = t.ui.find((u) => u.count === i + 1 && u.at > 0);
        return Math.round((shown.at - t.clips[i].from) * 1000);
      });
      assert.ok(Math.abs(gaps[0] - 300) <= 20 && Math.abs(gaps[1] - 360) <= 20, JSON.stringify(t));
      assert.ok(
        sync.every((ms) => ms >= -20 && ms < 110),
        JSON.stringify(t),
      );
      assert.ok(!t.ui.some((u) => u.at > 0 && u.count < 3 && /끄덕/.test(u.face)));
      assert.match(t.ui[t.ui.length - 1].face, /끄덕/);
      await btn(p, "다시 듣기").tap();
      await p.waitForFunction(() => window.flow.clips.length === 6);
      await btn(p, "읽기 멈추기").tap();
      await p.waitForFunction(() => window.flow.stops >= 3);
      await p.waitForTimeout(400);
      assert.equal(await text.count(), 1, "중단한 뒤에는 다음 말풍선이 나오지 않는다");
      assert.equal(posts.length, 3);
      console.log(
        "PASS",
        browser.browserType().name(),
        "prefetch, gap ms",
        gaps,
        "bubble/face ms",
        sync,
        "cache, scheduled stop",
      );
    } else if (mode === "abort") {
      await p.waitForFunction(() => window.flow.posts.length === 2 && window.flow.clips.length === 1);
      await btn(p, "설정").tap();
      await p.waitForFunction(() => window.flow.abort === 1 && window.flow.stops === 1);
      release();
      await p.waitForTimeout(430);
      const t = await p.evaluate(() => window.flow);
      assert.deepEqual([t.posts.length, t.clips.length, t.fallback.length], [2, 1, 0]);
      console.log("PASS", browser.browserType().name(), "route change abort, no stale speech");
    } else {
      await btn(p, "다시 듣기").waitFor();
      const t = await p.evaluate(() => window.flow);
      if (mode === "optin") {
        assert.deepEqual([t.posts.length, t.clips.length, t.fallback.length], [1, 0, 3]);
        assert.deepEqual((await text.allTextContents()).map((s) => s.replace("지민 님, ", "지민님 ")), t.fallback);
        assert.equal(await p.locator('[data-voice-source="browser"]').count(), 1);
      } else {
        const expected = mode === "migrate" ? [1, 0, 0] : [2, 1, 0];
        assert.deepEqual([t.posts.length, t.clips.length, t.fallback.length], expected);
        assert.equal(await p.locator('[data-voice-source="text"]').count(), 1);
        assert.equal(await text.count(), 3);
      }
      console.log("PASS", browser.browserType().name(), mode, "single voice per run, explicit consent");
    }
    assert.deepEqual(errors, []);
  } finally {
    release();
    await p.close();
  }
}
(async () => {
  for (const engine of [chromium, webkit]) {
    const b = await engine.launch(
      engine === chromium ? { executablePath: process.env.TEST_CHROMIUM, args: ["--no-sandbox"] } : {},
    );
    try {
      for (const mode of process.env.VOICE_SCENARIOS?.split(",") || [
        "normal",
        "abort",
        "fallback",
        "optin",
        "migrate",
        "report",
        "silent-report",
        "event",
        "native",
      ])
        await check(b, mode);
    } finally {
      await b.close();
    }
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
