import assert from "node:assert/strict";
import test from "node:test";
import { Sensor } from "../src/lib/sense.ts";

// 합성 장치만 사용한다. 파일마다 독립된 node:test 프로세스.
const env = globalThis as any;
const tickers = new Set<() => void>();
let calls = 0, stops = 0, recognitions = 0, closed = 0, recordings = 0;
let audio: "ok" | "bad" | "suspended" = "ok";
let resume: () => void;
const track = { readyState: "live", enabled: true, stop() { stops++; } };
const stream = { getTracks: () => [track], getAudioTracks: () => [track], getVideoTracks: () => [] };
const deny = () => { throw new DOMException("denied", "NotAllowedError"); };

function sensor(get?: (constraints: any) => unknown, camera = false) {
  calls = stops = recognitions = closed = recordings = 0;
  audio = "ok";
  tickers.clear();
  Object.defineProperty(navigator, "mediaDevices", {
    configurable: true, value: get ? { getUserMedia: (c: any) => { calls++; return get(c); } } : undefined,
  });
  env.window = {
    setInterval(fn: () => void) { tickers.add(fn); return fn; },
    SpeechRecognition: class { start() { recognitions++; } stop() {} },
  };
  env.clearInterval = (fn: () => void) => tickers.delete(fn);
  env.AudioContext = class {
    state = audio === "suspended" ? "suspended" : "running";
    resume() { return new Promise<void>((resolve) => { resume = resolve; }); }
    createAnalyser() { return {}; }
    createMediaStreamSource() { return { connect() { if (audio === "bad") throw Error("connect"); } }; }
    async close() { closed++; }
  };
  env.MediaRecorder = class {
    start() { recordings++; }
    stop() { throw Error("recorder already stopped"); }
  };
  return new Sensor({ useCamera: camera, useStt: true, record: true, keywords: [], onTick() {} });
}

test("사용 가능한 입력도 녹화기도 없으면 받아쓰기·녹화·타이머를 열지 않는다", async () => {
  for (const [get, camera, requests, resources] of [
    [undefined, false, 0, 0], [deny, false, 1, 0], [deny, true, 3, 0], [() => stream, false, 1, 1],
    [() => ({ ...stream, getAudioTracks: () => [] }), true, 1, 1],
  ] as const) {
    const sn = sensor(get, camera);
    audio = "bad";
    if (get && get !== deny && !camera) env.MediaRecorder = undefined;
    assert.equal((await sn.start()).status, "failed");
    assert.deepEqual([calls, stops, recognitions, recordings, tickers.size], [requests, resources, 0, 0, 0]);
    assert.equal(sn.stop().micAvailable, false);
    assert.equal(sn.stop().durationSec, 0);
    assert.equal(await sn.video(), null);
  }
});

test("카메라 실패 후 오디오 성공과 중복 종료, 녹화 정지 오류", async () => {
  const sn = sensor((c) => c.video ? deny() : stream, true);
  assert.equal((await sn.start()).status, "audioOnly");
  assert.deepEqual([calls, recognitions, recordings, tickers.size], [2, 1, 1, 1]);
  const summary = sn.stop();
  assert.equal(summary.micAvailable, true);
  assert.equal(sn.stop(), summary);
  assert.equal(await sn.video(), null);
  assert.deepEqual([stops, closed, tickers.size], [1, 1, 0]);
});

test("종료 뒤 도착한 미디어는 즉시 닫고 실패해도 재요청하지 않는다", async () => {
  for (const where of ["first", "fallback", "reject"]) {
    const deferred = Promise.withResolvers<typeof stream>();
    const requested = Promise.withResolvers<void>();
    const sn = sensor((c) => {
      if (where === "fallback" && c.video) return deny();
      requested.resolve();
      return deferred.promise;
    }, true);
    const job = sn.start();
    if (where === "fallback") await requested.promise;
    sn.stop();
    if (where === "reject") deferred.reject(new Error("late"));
    else deferred.resolve(stream);
    assert.equal((await job).status, "cancelled");
    assert.deepEqual([calls, stops, recognitions, recordings, tickers.size], [where === "fallback" ? 2 : 1, where === "reject" ? 0 : 1, 0, 0, 0]);
  }
});

test("AudioContext 재개 대기 중 취소한 세션에서 측정이 부활하지 않는다", async () => {
  const sn = sensor(() => stream);
  audio = "suspended";
  const job = sn.start();
  await Promise.resolve();
  sn.stop();
  resume();
  assert.equal((await job).status, "cancelled");
  assert.deepEqual([closed, stops, recognitions, recordings, tickers.size], [1, 1, 0, 0, 0]);
});

test("Web Audio 분석이 안 돼도 녹음과 질문은 유지하고 측정값은 비운다", async () => {
  const sn = sensor(() => stream);
  audio = "bad";
  assert.equal((await sn.start()).status, "audioOnly");
  assert.deepEqual([recordings, tickers.size], [1, 1]);
  const summary = sn.stop();
  assert.equal(summary.micAvailable, true);
  assert.equal(summary.volumeAvailable, false);
  assert.equal(summary.longPausesPer3Min, null);
  assert.equal(summary.syllablesPerMin, null);
});

test("접두사 받아쓰기가 거부되면 자동 재시작 없이 연습을 이어간다", async () => {
  const sn = sensor(() => stream);
  let instance: any;
  env.window.SpeechRecognition = undefined;
  env.window.webkitSpeechRecognition = class {
    start() { instance = this; recognitions++; }
    stop() {}
  };
  assert.equal((await sn.start()).status, "audioOnly");
  instance.onerror({ error: "not-allowed" });
  instance.onend();
  assert.deepEqual([recognitions, recordings, tickers.size], [1, 1, 1]);
  assert.equal(sn.stop().sttAvailable, false);
});

test("시선 점수에 얼굴 정면 비율을 대신 쓰지 않는다", () => {
  for (const gaze of [null, 0, 65]) {
    const s = sensor();
    const base = s.visualSummary();
    s.visualSummary = () => ({ ...base, samples: 10, facing: 100, gaze });
    assert.equal(s.stop().cameraFacingPct, gaze);
  }
});

// 장치나 실제 파일 없이 100ms 간격의 Web Audio 입력을 전달한다.
async function measureLevels(t: import("node:test").TestContext, levels: number[]) {
  const sn = sensor(() => stream);
  let ms = 0, db = -90;
  t.mock.method(performance, "now", () => ms);
  env.AudioContext.prototype.createAnalyser = () => ({
    getFloatTimeDomainData(buf: Float32Array) { buf.fill(10 ** (db / 20)); },
  });
  assert.equal((await sn.start()).status, "audioOnly");
  for (const sample of levels) {
    db = sample;
    ms += 100;
    for (const tick of tickers) tick();
  }
  return sn.stop();
}

test("시작 직후 첫마디가 커도 나머지 말과 중간의 긴 멈춤을 잰다", async (t) => {
  const levels = Array.from({ length: 240 }, (_, i) => {
    if (i === 8) return -9;
    if (i < 8 || (i >= 100 && i < 134) || i % 5 === 0) return -61;
    return -34;
  });
  const rec = await measureLevels(t, levels);
  assert.ok(rec.speakingSec >= 14 && rec.speakingSec <= 17);
  assert.ok(rec.meanVolumeDb !== null && rec.meanVolumeDb < -30);
  assert.equal(rec.longPausesPer3Min, 7.5);
});

test("20초 넘게 배경 소리만 있으면 긴 멈춤을 0회로 채점하지 않는다", async (t) => {
  const rec = await measureLevels(t, Array(240).fill(-43));
  assert.equal(rec.speakingSec, 0);
  assert.equal(rec.longPausesPer3Min, null);
  assert.equal(rec.meanVolumeDb, null);
});

// 말하는 구간마다 소리와 받아쓴 글자를 넣는다. 글자는 말이 끝나고 lag초 뒤에 온다.
type Said = { from: number; to: number; text: string; lag?: number };
async function rehearse(t: import("node:test").TestContext, seconds: number, said: Said[], o: { step?: number; noise?: number[]; quiet?: boolean; pauseAt?: number } = {}) {
  const step = o.step ?? 0.1;
  const sn = sensor(() => stream);
  const ticks: import("../src/lib/sense.ts").Snapshot[] = [];
  (sn as any).opts.onTick = (s: typeof ticks[number]) => ticks.push(s);
  let ms = 0, db = -70, heard: any;
  t.mock.method(performance, "now", () => ms);
  env.window.SpeechRecognition = class { start() { heard = this; } stop() {} };
  env.AudioContext.prototype.createAnalyser = () => ({
    getFloatTimeDomainData(buf: Float32Array) { buf.fill(10 ** (db / 20)); },
  });
  assert.equal((await sn.start()).status, "audioOnly");
  const late = said.map(x => ({ at: x.to + (x.lag ?? 0.8), text: x.text })).sort((a, b) => a.at - b.at);
  for (let i = 1; i * step <= seconds + 1e-9; i++) {
    const now = i * step;
    ms = now * 1000;
    if (o.pauseAt !== undefined && Math.abs(now - o.pauseAt) < step / 2) {
      sn.disconnect(); // 멈춘 뒤에는 그 말의 글자가 오지 않는다.
      late.splice(0, late.findIndex(x => x.at > now + 5));
      assert.equal((await sn.start()).status, "audioOnly");
    }
    // 말하는 중에도 음절 사이에는 소리가 잠깐 끊긴다. 배경 소리 추정이 이 틈을 쓴다.
    const talking = said.some(x => now > x.from + 1e-9 && now <= x.to + 1e-9) && i % 8 !== 0;
    const bump = (o.noise ?? []).some(n => Math.abs(now - n) < step / 2);
    db = !o.quiet && (talking || bump) ? -30 : -70;
    for (const tick of tickers) tick();
    while (late.length && late[0].at <= now) {
      const r: any = [{ transcript: late.shift()!.text, confidence: 0.9 }];
      r.isFinal = true;
      heard.onresult({ resultIndex: 0, results: [r] });
    }
  }
  return { sn, ticks };
}
const words = (n: number) => "가".repeat(n);
// 4초 말하고 1초 쉬기를 되풀이한다.
const talk = (from: number, to: number, perSentence: number) =>
  Array.from({ length: Math.floor((to - from) / 5) }, (_, i) => ({ from: from + i * 5, to: from + i * 5 + 4, text: words(perSentence) }));

test("질문에 답한 구간은 글자와 말한 시간을 같이 빼서 발표 빠르기가 그대로다", async t => {
  const speech = talk(0, 120, 18);
  const alone = (await rehearse(t, 120, speech)).sn.stop();
  assert.equal(alone.rateCheck, "ok");
  assert.ok(alone.syllablesPerMin! > 260 && alone.syllablesPerMin! < 340, String(alone.syllablesPerMin));
  // 답은 느리게, 군말을 섞어 말한다.
  const answer = talk(121, 181, 8).map(x => ({ ...x, text: "음 " + x.text }));
  const both = (await rehearse(t, 181, [...speech, ...answer])).sn.stop([{ from: 120.4, to: 181 }]);
  assert.ok(Math.abs(both.syllablesPerMin! - alone.syllablesPerMin!) <= 6, both.syllablesPerMin + " / " + alone.syllablesPerMin);
  assert.equal(both.fillersPerMin, 0);
  assert.ok(both.speakingSec > alone.speakingSec + 40); // 말한 시간 표시는 답변까지 포함한다.
});

test("말보다 늦게 온 글자와 질문 직전의 잡음도 제 구간에 들어간다", async t => {
  const speech = talk(0, 60, 18); // 마지막 발표 문장은 55–59초, 글자는 59.8초에 온다.
  for (const [asked, noise] of [[59.5, []], [61.5, [60.6]]] as const) {
    const { sn } = await rehearse(t, 90, [...speech, { from: 66, to: 76, text: "음 답변입니다", lag: 3 }], { noise: [...noise] });
    assert.equal(sn.textSince(asked).text, "음 답변입니다");
    const rec = sn.stop([{ from: asked, to: 77 }]); // 답의 글자는 답변 끝(77초)보다 늦은 79초에 온다.
    assert.equal(rec.fillersPerMin, 0);
    assert.ok(rec.syllablesPerMin! > 260 && rec.syllablesPerMin! < 340, String(rec.syllablesPerMin));
  }
});

test("답변이 길거나 말하다 멈춰도 발표 빠르기는 남은 글자와 그 말한 시간으로만 잰다", async t => {
  // 발표 40초 중 8초를 말하고 100초 동안 답을 생각한다. 10%는 답변을 뺀 발표 시간으로 본다.
  const pondering = (await rehearse(t, 140, talk(0, 10, 18))).sn.stop([{ from: 40, to: 140 }]);
  assert.equal(pondering.rateCheck, "ok");
  // 10–14초에 말한 문장은 글자가 오기 전에 멈춰서 사라진다. 그 시간도 같이 빠져야 느려지지 않는다.
  const steady = (await rehearse(t, 60, talk(0, 60, 18))).sn.stop();
  const cut = (await rehearse(t, 60, talk(0, 60, 18), { pauseAt: 14.2 })).sn.stop();
  assert.ok(Math.abs(cut.syllablesPerMin! - steady.syllablesPerMin!) <= 4, cut.syllablesPerMin + " / " + steady.syllablesPerMin);
});

test("말한 시간이 10%보다 짧거나 분당 600음절을 넘으면 숫자 대신 측정 부족으로 둔다", async t => {
  // 1분 45초 중 3초만 말소리로 잡히고 글자는 다 온 경우. 예전에는 분당 약 7천 음절로 남았다.
  const short = (await rehearse(t, 105, [{ from: 1, to: 4, text: words(350) }])).sn.stop();
  assert.deepEqual([short.rateCheck, short.syllablesPerMin, short.fillersPerMin], ["short", null, null]);
  const over = (await rehearse(t, 60, [{ from: 1, to: 21, text: words(300) }])).sn.stop();
  assert.deepEqual([over.rateCheck, over.syllablesPerMin, over.fillersPerMin], ["over", null, null]);
  const quiet = (await rehearse(t, 60, talk(0, 60, 18), { quiet: true })).sn.stop();
  assert.deepEqual([quiet.rateCheck, quiet.syllablesPerMin], ["short", null]);
  const none = (await rehearse(t, 60, [])).sn.stop();
  assert.equal("rateCheck" in none, false); // 받아쓴 말이 없으면 부족이 아니라 미측정이다.
});

test("연습 중 값과 결과가 같은 식을 쓰고, 타이머가 밀려도 빠르기가 부풀지 않는다", async t => {
  for (const step of [0.1, 0.25]) {
    const { sn, ticks } = await rehearse(t, 100, talk(0, 100, 18), { step });
    const live = ticks.filter(s => s.t > 30 && s.pace20s !== null).map(s => s.pace20s!);
    const rec = sn.stop();
    assert.ok(live.length > 200);
    assert.ok(live.every(v => Math.abs(v - rec.syllablesPerMin!) < 25), step + ": " + Math.min(...live) + "–" + Math.max(...live) + " / " + rec.syllablesPerMin);
    assert.ok(rec.speakingSec > 60 && rec.speakingSec < 82, String(rec.speakingSec));
  }
});
