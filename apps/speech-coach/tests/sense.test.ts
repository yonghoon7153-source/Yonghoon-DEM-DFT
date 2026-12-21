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
