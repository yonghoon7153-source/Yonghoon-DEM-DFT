import assert from "node:assert/strict";
import test from "node:test";
import { motion, type Signal } from "../src/mascot/motion.ts";
import { eye, eyeAnchor, palpebra } from "../src/mascot/rig/features.js";
import { mapper, turnOf } from "../src/mascot/rig/deform.js";
import presets from "../src/mascot/rig/presets.json" with { type: "json" };

const rest = { mid: 0, tip: 0, lock: 0, fringe: 0, pin: 0, wind: 0 };
const base = Object.fromEntries(Object.entries(presets.ranges).map(([k, v]) => [k, v[2]]));
const idle: Signal = { emotion: "idle", outfit: "labcoat", talking: false, intensity: 1, level: 0, voiceDriven: true };
const seeded = (s: number) => () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296);
const equal = (x: number, y: number) => assert.ok(Math.abs(x - y) < 1e-7, [x, y].join(" ≠ "));

// Record the real iris transform and lid clip commands without needing a GPU.
function trace(x: number, j: number, opening = 1, gaze = 0) {
  const t = turnOf(x), p = { ...base, x, eyeL: opening, eyeR: opening, eyeX: gaze };
  const translations: number[][] = [], clip: number[][] = [];
  const noop = () => {};
  const pen = {
    save: noop, restore: noop, scale: noop, beginPath: noop, clip: noop, closePath: noop,
    transform: noop, translate: (...a: number[]) => translations.push(a),
    moveTo: (...a: number[]) => clip.push(a), bezierCurveTo: (...a: number[]) => clip.push(a),
  };
  eye(pen, p, t, j, noop, "iris");
  const [x0, y0] = eyeAnchor(t, j);
  const [dx, dy] = translations[1];
  const at = mapper(p, rest)("paint", x0 + (j ? -dx : dx), y0 + dy);
  return { at, clip, x0, y0, dx, dy };
}

test("동공 중심 간격이 원화의 중간과 측면에 접근하며, 정면의 눈은 그대로다", () => {
  const distance = (x: number) => trace(x, 1).at[0] - trace(x, 0).at[0];
  equal(distance(0), 187 * 0.954);
  for (const x of [0.001, 0.01428, 0.02605, 0.029]) {
    equal(trace(x, 1).dx, 2.5 - 5.35 * x / 10);
  }
  assert.ok(Math.abs(distance(6.4) - 174.15) < 0.12);
  assert.ok(Math.abs(distance(10) - 171.70) < 0.12);
  for (let i = 1; i <= 100; i++) {
    const d = distance(i / 10);
    const gain = distance((i - 1) / 10) - d;
    assert.ok(gain > 0 && gain < 0.12);
    if (i >= 5) equal(gain, 7 * 0.954 / 100);
  }
});

test("눈꺼풀은 시선에 따라 달라지지 않고, 홍채만 원래 속도로 움직인다", () => {
  for (const x of [0, 1.5, 5, 6.4, 9, 10]) for (const j of [0, 1]) for (const f of [0.1, 0.35, 0.5, 0.8, 1]) {
    const a = trace(x, j, f), b = trace(x, j, f, 0.52);
    assert.deepEqual(a.clip, b.clip);
    equal(a.y0, b.y0);
    equal(a.dy, b.dy);
    equal(b.at[0] - a.at[0], (12 - (j ? 3 * x / 10 : 0)) * 0.52 * 0.954);
    const lid = palpebra({ ...base, eyeL: f, eyeR: f }, x / 10, j);
    assert.deepEqual(a.clip[0], lid.upper.slice(0, 2));
    assert.deepEqual(a.clip[1], lid.upper.slice(2));
    assert.deepEqual(a.clip[2], [...lid.lower.slice(4, 6), ...lid.lower.slice(2, 4), ...lid.lower.slice(0, 2)]);
  }
});

test("웃는 도중 잠깐 뜨거나 회복할 때 다시 감기지 않는다", () => {
  for (const hz of [20, 30, 60, 120]) for (const start of [0.2, 1.4, 1.85, 1.94, 1.99, 2.05]) {
    const next = motion(idle, seeded(87));
    const first = Math.round(start * hz);
    let closed = false, high = 0;
    for (let i = 0; i < first + 2 * hz; i++) {
      const { pose: p } = next(i < first ? idle : { ...idle, emotion: "praise" }, i ? 1 / hz : 0);
      equal(p.eyeL, p.eyeR);
      const age = (i - first) / hz;
      if (age < 0) continue;
      if (age < 0.35 && p.eyeL < 0.025) closed = true;
      if (closed && age < 0.8) assert.ok(p.eyeL < 0.15);
      if (age > 0.8) {
        high = Math.max(high, p.eyeL);
        assert.ok(p.eyeL >= high - 0.025);
      }
    }
    assert.ok(closed && high > 0.8);
  }
});

test("일반 깜빡임은 유지하고 같은 신호의 두 눈은 같은 프레임에 감긴다", () => {
  const step = motion(idle, seeded(87));
  let closures = 0, shut = false;
  for (let i = 0; i < 60 * 60; i++) {
    const { pose } = step(idle, i ? 1 / 60 : 0);
    assert.equal(pose.blinkKey, undefined);
    equal(pose.eyeL, pose.eyeR);
    if (!shut && pose.eyeL < 0.025) closures++;
    shut = pose.eyeL < 0.025;
  }
  assert.ok(closures > 5 && closures < 30);
});

test("옆머리 이음새와 따로 떨어진 앞머리는 눈의 개폐와 무관하게 붙어 있다", () => {
  for (let i = 0; i <= 50; i++) {
    const p = { ...base, x: i / 5, y: 12 * Math.sin(i / 9), z: -9 * Math.cos(i / 8) };
    const a = mapper(p, rest), b = mapper({ ...p, eyeL: 0, eyeR: 0, eyeX: -1 }, rest);
    for (const [k, u, v] of [["curlL", 570, 420], ["curlR", 800, 410], ["curlR", 820, 430],
      ["curlR", 840, 400], ["curlR", 880, 520], ["curlL", 490, 510]] as const) {
      assert.deepEqual(a(k, u, v), a("crown", u, v));
    }
    for (const [k, u, v] of [["curlR", 850, 460], ["curlL", 530, 430]] as const)
      assert.deepEqual(a(k, u, v), b(k, u, v));
  }
});
