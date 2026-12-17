import test from "node:test";
import assert from "node:assert/strict";
import {
  absent,
  faceReading,
  minFrames,
  posture,
  sampleTimes,
  VisionStats,
  type Point,
} from "../src/lib/visual.ts";

function face(override: Record<string, number> = {}, yaw = 0) {
  const data = [1, 0, Math.sin(yaw), 0, 0, 1, 0, 0, 0, 0, Math.cos(yaw)];
  const signals: Record<string, number> = { mouthSmileLeft: 0.2, mouthSmileRight: 0.6 };
  for (const d of ["LookOut", "LookIn", "LookDown", "LookUp", "Blink"])
    for (const s of ["Left", "Right"]) signals["eye" + d + s] = 0;
  const categories = Object.entries({ ...signals, ...override }).map(([categoryName, score]) => ({
    categoryName,
    score,
  }));
  return faceReading({
    faceLandmarks: [[{ x: 0, y: 0 }]],
    facialTransformationMatrixes: [{ data }],
    faceBlendshapes: [{ categories }],
  });
}
function body(shift = 0, hand = 0) {
  const points: Point[] = [];
  for (const [i, x, y] of [
    [11, 0.3, 0.25],
    [12, 0.6, 0.25],
    [15, 0.3 + hand, 0.5],
    [23, 0.35, 0.7],
    [24, 0.55, 0.7],
  ])
    points[i] = { x: x + shift, y, visibility: 0.99 };
  return points;
}
test("정면과 눈을 구분하고, 눈 감음·정보 누락은 오답으로 세지 않는다", () => {
  assert.deepEqual(faceReading({ faceLandmarks: [] }), absent);
  assert.deepEqual(face(), { present: true, facing: true, smile: 0.4, gaze: true });
  assert.equal(face({}, 0.42).facing, false);
  assert.equal(face({ eyeLookOutLeft: 0.68 }).gaze, false);
  assert.equal(face({ eyeBlinkRight: 0.98 }).gaze, null);
  assert.equal(face({ eyeLookDownLeft: NaN }).gaze, null);
  assert.equal(face({ mouthSmileLeft: 2 }).smile, null);
  assert.equal(faceReading({ faceLandmarks: [[{ x: 0.3, y: 0.5 }]] }).facing, null);
});
test("적은 관측과 빈 장면을 구분한다", () => {
  const v = new VisionStats();
  for (let i = 0; i < minFrames - 1; i++) v.observe(i * 250, face(), null);
  assert.equal(v.finish("live").gaze, null);
  v.observe(1250, face({ eyeBlinkRight: 0.88 }), null);
  for (let i = 0; i < minFrames; i++) v.observe(1500 + i * 250, absent, null);
  const s = v.finish("file");
  assert.equal(s.gaze, null);
  assert.equal(s.facing, 100);
  assert.equal(s.facePresence, 50);
  assert.equal(s.smile, 0.4);
  for (const k of ["shoulderTilt", "torsoLean", "gestures"] as const) assert.equal(s[k], null);
});
test("어깨·골반 각각의 가시성과 화면 종횡비를 반영한다", () => {
  const p = body();
  p[12].y = 0.35;
  assert.ok(Math.abs(posture(p, 600, 900)!.shoulderTilt - 26.565) < 0.01);
  p[24].visibility = 0.2;
  assert.equal(posture(p, 600, 900)!.torsoLean, null);
  p[11].x = -0.1;
  assert.equal(posture(p, 600, 900), null);
});
test("몸 전체 이동과 손동작을 구분하고 긴 시간 차이는 제외한다", () => {
  const v = new VisionStats();
  const add = (i: number, x = 0) => v.observe(i * 250, null, posture(body(0.02 * i, x), 500, 500));
  for (let i = 0; i < 6; i++) add(i);
  assert.equal(v.finish("live").gestures, 0);
  for (let i = 6; i < 11; i++) add(i, i % 2 ? 0 : 0.1);
  add(15);
  const s = v.finish("live");
  assert.equal(s.gestures, 50);
  assert.equal(s.wristSamples, 10);
  assert.equal(s.facePresence, null);
  assert.equal(s.shoulderTilt, 0);
  assert.equal(s.torsoLean, 0);
});
test("긴 영상을 고르게 나누고 구간 안의 연속 표본 간격을 유지한다", () => {
  assert.deepEqual(sampleTimes(Infinity), []);
  assert.deepEqual(sampleTimes(0), []);
  assert.equal(sampleTimes(30).length, 120);
  const t = sampleTimes(3600);
  assert.equal(t.length, 180);
  assert.ok(t[0] > 0 && t.at(-1)! > 3500 && t.at(-1)! < 3600);
  assert.ok(t.every((x, i) => i === 0 || (x > t[i - 1] && (i % 4 === 0 || Math.abs(x - t[i - 1] - 0.25) < 0.001))));
});
