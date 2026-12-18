import test from "node:test";
import assert from "node:assert/strict";
import { motion, type Signal } from "../src/mascot/motion.ts";
import type { Parameters } from "../src/mascot/rig/rig.js";
import { EMOTIONS } from "../src/lib/types.ts";

const idle: Signal = { emotion: "idle", outfit: "labcoat", talking: false, level: 0, intensity: 1 };
function seeded(start = 87) {
  let seed = start;
  return () => (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296;
}
function sample(signal: Signal, seconds: number) {
  const step = motion(signal, seeded());
  const frames: { t: number; p: Parameters; active: boolean }[] = [];
  let dt = 0,
    t = 0;
  while (t < seconds) {
    const { pose: p, active } = step(signal, dt);
    frames.push({ t, p, active });
    dt = 1 / (active ? 30 : 20);
    t += dt;
  }
  return frames;
}

test("90초 대기 중 호흡의 깊이·주기와 깜빡임 간격이 달라지고 잠깐 옆을 본 뒤 눈을 맞춘다", () => {
  const frames = sample(idle, 90);
  const inhales: number[] = [],
    peaks: number[] = [],
    blinks: number[] = [],
    glances: number[] = [];
  for (let i = 1; i < frames.length - 1; i++) {
    const { p, t, active } = frames[i],
      prev = frames[i - 1].p;
    if (p.breath > prev.breath && p.breath >= frames[i + 1].p.breath) {
      inhales.push(t);
      peaks.push(p.breath);
    }
    if (prev.eyeL > 0.05 && p.eyeL <= 0.05) blinks.push(t);
    if (Math.abs(p.eyeX) >= 0.17 && Math.abs(prev.eyeX) < 0.17) glances.push(t);
    assert.equal(p.mouth, 0);
    assert.equal(p.eyeL, p.eyeR);
    assert.ok(Math.abs(p.breath - prev.breath) < 0.055);
    assert.ok(Math.abs(p.eyeX - prev.eyeX) < 0.15);
    if (p.eyeL < 0.99) assert.ok(active);
  }
  const gaps = (arr: number[]) => arr.slice(1).map((v, i) => v - arr[i]);
  const range = (arr: number[]) => Math.max(...arr) - Math.min(...arr);
  assert.ok(inhales.length > 18 && inhales.length < 30);
  assert.ok(range(gaps(inhales)) > 0.5 && range(peaks) > 0.06);
  assert.ok(blinks.length > 13 && blinks.length < 35);
  assert.ok(range(gaps(blinks)) > 1.7);
  assert.ok(glances.length > 6 && glances.length < 20);
  for (const start of glances.filter((t) => t < 88.5)) {
    const later = frames.find((f) => f.t > start + 1.3)!;
    assert.ok(Math.abs(later.p.eyeX) < 0.04);
  }
  for (const key of ["form", "browL", "smile"] as const) {
    const delta = range(frames.map((f) => f.p[key]));
    assert.ok(delta > 0.025 && delta < 0.1, key);
  }
  // 활성 프레임은 초당 30개, 대기는 20개다. 프레임 수가 아닌 실제 대기 시간으로 확인한다.
  const restSeconds = frames.slice(1).reduce((t, f, i) =>
    t + (frames[i].active ? 0 : f.t - frames[i].t), 0);
  assert.ok(restSeconds > 90 * 0.7);
});

test("한 번의 긴 발화 중에도 양쪽 눈이 함께 감겼다가 다시 열린다", () => {
  const rows = sample({ ...idle, voiceDriven: true, level: 0.5, talking: true }, 30);
  let closed = 0,
    events = 0;
  for (const { p } of rows) {
    assert.equal(p.eyeL, p.eyeR);
    if (p.eyeL < 0.2) closed++;
    else if (closed > 0) {
      assert.ok(closed <= 6);
      events++;
      closed = 0;
    }
    assert.ok(Math.abs(p.eyeX) < 0.04);
  }
  assert.ok(events >= 5);
});

test("작은 소리와 큰 소리, 쉼을 분리하고 고개는 강세에만 작게 반응한다", () => {
  const loud = motion(idle, seeded()),
    soft = motion(idle, seeded()),
    silent = motion(idle, seeded());
  let nod = 0;
  for (let i = 0; i < 60; i++) {
    const speaking = i < 12 || (i >= 30 && i < 42);
    const input = { ...idle, voiceDriven: true, talking: speaking };
    const a = loud({ ...input, level: speaking ? 0.85 : 0 }, 1 / 30).pose;
    const b = soft({ ...input, level: speaking ? 0.12 : 0 }, 1 / 30).pose;
    const c = silent({ ...input, talking: false }, 1 / 30).pose;
    if (speaking) {
      assert.ok(a.mouth > b.mouth && b.mouth > 0);
      nod = Math.max(nod, c.y - a.y);
    }
    if ((i >= 16 && i < 30) || i >= 46) {
      assert.equal(a.mouth, 0);
      assert.equal(a.y, c.y);
    }
  }
  assert.ok(nod > 0.75 && nod < 1.6, nod.toFixed(2));
});

test("표정의 기본 입 벌림이 쉼에서 남지 않고, 표정이 차분해질 때도 점프하지 않는다", () => {
  for (const emotion of EMOTIONS) {
    const input = { ...idle, emotion, voiceDriven: true };
    const step = motion(input, seeded());
    for (let i = 0; i < 27; i++) step({ ...input, level: 0.62, talking: true }, 1 / 30);
    for (let i = 0; i < 7; i++) step(input, 1 / 30);
    const p = step(input, 1 / 30);
    assert.equal(p.pose.mouth, 0, emotion);
    const switched = step({ ...input, emotion: emotion === "idle" ? "worried" : "idle" }, 0);
    assert.deepEqual(switched.pose, p.pose);
  }
});

test("홈에서 마지막 끄덕임이 끝나면 목소리 설정과 관계없이 잠시 옆을 본다", () => {
  for (const voiceDriven of [false, true]) {
    const rows = sample({ ...idle, voiceDriven, emotion: "nod" }, 12);
    const look = rows.findIndex(({ t, p }) => t > 1 && Math.abs(p.eyeX) > 0.17);
    assert.ok(look > 0);
    assert.ok(rows.slice(look + 1).some(({ p }) => Math.abs(p.eyeX) < 0.05));
  }
});

test("홈 마지막 줄이 끝난 뒤 정면에서 승인 방향까지 가속·감속하고, 다시 듣기와 발표에는 개입하지 않는다", () => {
  for (const emotion of ["nod", "encourage", "affectionate", "praise"] as const) {
    const start = { ...idle, emotion, afterLine: true };
    const rows = sample(start, 60);
    const away = rows.findIndex(r => r.p.x >= 9);
    assert.ok(away > 0 && rows[away].t > 4, emotion);
    assert.ok(rows.filter(({ t, p }) => t > 20 && p.x >= 9).length > 3);
    assert.ok(rows.slice(away).some(({ p }) => p.x < 3), emotion);
    // R8의 0.444초 복귀는 중앙에서 최대 약 44단위/초다. 가변 샘플 간격을 반영한다.
    const speeds = rows.slice(1).map(({ p, t }, i) => (p.x - rows[i].p.x) / (t - rows[i].t));
    assert.ok(Math.max(...speeds) > 25 && Math.max(...speeds) < 41);
    assert.ok(Math.min(...speeds) < -28 && Math.min(...speeds) > -46);
    assert.ok(speeds.every((v, i) => !i || Math.abs(v - speeds[i-1]) < 18));
    for (const block of [{ afterLine: false }, { talking: true }, { presenting: true }]) {
      assert.ok(sample({ ...start, ...block }, 20).every(({ p }) => p.x < 5));
    }
  }
  const input: Signal = { ...idle, emotion: "nod", afterLine: true };
  const step = motion(input, seeded());
  let x = 0;
  for (let i = 0; i < 360 && x < 9; i++) x = step(input, 1 / 30).pose.x;
  assert.ok(x >= 9);
  const replay = { ...input, afterLine: false, talking: true, voiceDriven: true };
  assert.equal(step(replay, 0).pose.x, x);
  for (let i = 0; i < 45; i++) {
    const next = step(replay, 1 / 30).pose.x;
    assert.ok(Math.abs(next - x) < 1.6);
    x = next;
  }
  assert.ok(Math.abs(x) < 1.2);
});

test("발표 중 1분 동안 시선을 고정하고 발표자 마이크로는 입을 움직이지 않는다", () => {
  for (const emotion of ["listening", "nod"] as const) {
    const signal = { ...idle, emotion, presenting: true, listenLevel: 0.8, intensity: 0.5 };
    const frames = sample(signal, 60);
    for (const { t, p } of frames) {
      if (t > 0.4) {
        assert.ok(Math.abs(p.eyeX) < 0.05);
        assert.ok(Math.abs(p.eyeY) < 0.05);
      }
      assert.equal(p.mouth, 0);
    }
  }
});
