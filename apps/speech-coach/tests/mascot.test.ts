import { test } from "node:test";
import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { OUTFITS, POSES, POSE, posterPaths, toEmotion, toOutfit } from "../src/lib/mascotKeys.ts";
import { EMOTIONS } from "../src/lib/types.ts";
import { mergeSettings } from "../src/lib/store.ts";
import { gateEmotion } from "../src/lib/dialogue.ts";
import { motion, type Signal } from "../src/mascot/motion.ts";
import config from "../src/mascot/rig/presets.json" with { type: "json" };

const initial: Signal = { emotion: "idle", outfit: "labcoat", talking: false, level: 0, intensity: 1 };

test("연습 대사에서는 관계 단계에 맞는 강도로 표정이 열린다", () => {
  assert.equal(gateEmotion("affectionate", 1), "nod");
  assert.equal(gateEmotion("affectionate", 4), "affectionate");
  assert.equal(gateEmotion("shy", 4), "affectionate");
  assert.equal(gateEmotion("sulky", 4), "thinking");
  for (const face of EMOTIONS) assert.equal(gateEmotion(face, 5), face);
});

test("15개 내부 표정은 모든 의상에서 실제 파일에 도달한다", () => {
  assert.deepEqual(Object.keys(POSE).sort(), [...EMOTIONS].sort());
  assert.deepEqual([...POSES].sort(), Object.keys(config.style).sort());
  for (const outfit of OUTFITS)
    for (const emotion of EMOTIONS) {
      const paths = posterPaths(outfit, emotion);
      assert.equal(paths.length, new Set(paths).size);
      const key = emotion === "idle" ? "waiting" : emotion === "cheer" ? "cheering" : emotion;
      assert.equal(paths[0], "mascot/yongsuni_" + outfit + "_" + key + ".webp");
      assert.ok(paths.includes("mascot/yongsuni_" + outfit + "_" + POSE[emotion] + ".webp"));
      assert.equal(paths.at(-1), "mascot/yongsuni_labcoat_waiting.webp");
      for (const path of paths) {
        assert.ok(existsSync(new URL("../public/" + path, import.meta.url)), path);
      }
    }
});

test("기존 설정과 잘못된 저장 키는 경로에 넣지 않는다", () => {
  assert.equal(mergeSettings({}).mascotOutfit, "labcoat");
  assert.equal(mergeSettings(JSON.parse('{"mascotOutfit":"../../","mascotSize":"__proto__"}')).mascotSize, "m");
  assert.equal(toOutfit("other"), "labcoat");
  assert.equal(toEmotion("__proto__"), "idle");
  assert.equal(toEmotion("constructor"), "idle");
  assert.deepEqual(posterPaths("blouse", "cheer"), [
    "mascot/yongsuni_blouse_cheering.webp",
    "mascot/yongsuni_labcoat_cheering.webp",
    "mascot/yongsuni_labcoat_waiting.webp",
  ]);
});

test("빠른 전환·느린 프레임에서도 파라미터와 관성이 유한하고 옷의 총 불투명도는 1이다", () => {
  const step = motion(initial);
  let weights: number[] = OUTFITS.map((_, i) => Number(i === 0));
  for (const outfit of OUTFITS)
    for (const emotion of EMOTIONS)
      for (let i = 0; i < 12; i++) {
        const s = step(
          { ...initial, emotion, outfit, talking: i % 2 === 0, level: i % 3 ? 2 : NaN },
          i === 5 ? 10 : 1 / 30,
        );
        for (const key of Object.keys(config.ranges) as (keyof typeof config.ranges)[]) {
          const [lo, hi] = config.ranges[key];
          assert.ok(s.pose[key] >= lo && s.pose[key] <= hi, key);
        }
        assert.ok(Object.values(s.dynamics).every(Number.isFinite));
        assert.ok(s.weights.every((w, j) => w >= 0 && w <= 1 && Math.abs(w - weights[j]) < 0.3));
        assert.ok(Math.abs(s.weights.reduce((a, b) => a + b) - 1) < 1e-6);
        weights = s.weights;
      }
  assert.deepEqual(weights, OUTFITS.map((_, i) => Number(i === OUTFITS.length - 1)));
  // 첫 전환이 끝나기 전에 세 번째 옷으로 바꿔도 직전 혼합값을 유지한다.
  const a = { ...initial, outfit: "blouse" as const };
  step(a, 0.01);
  const mid = step(a, 0.08);
  assert.ok(mid.weights[1] > 0 && mid.weights[mid.weights.length - 1] > 0);
  assert.deepEqual(step(initial, 0).weights, mid.weights);
});

test("듣는 중의 음량은 고개만 움직이며, 눈 깜빡임 뒤 시선이 돌아온다", () => {
  const input: Signal = { ...initial, emotion: "listening", listenLevel: 0.9 };
  const step = motion(input);
  const still = motion(input);
  const eyes = [];
  for (let i = 0; i < 90; i++) {
    const f = step(input, 1 / 30);
    eyes.push(f.pose.eyeL);
    assert.equal(f.pose.mouth, 0);
    assert.ok(f.pose.y < still({ ...input, listenLevel: 0 }, 1 / 30).pose.y);
  }
  assert.equal(Math.min(...eyes), 0);
  assert.equal(eyes.at(-1), 1);
  assert.ok(step({ ...input, talking: true }, 1 / 30).pose.mouth > 0);
});

test("15×14 방향의 표정 전환에서 눈과 입이 한 프레임에 뛰지 않는다", () => {
  for (const outfit of OUTFITS)
    for (const from of EMOTIONS)
      for (const to of EMOTIONS) {
        if (from === to) continue;
        const start = { ...initial, outfit, emotion: from };
        const end = { ...start, emotion: to };
        const step = motion(start);
        const settled = motion(end)(end, 0).pose;
        let prev = step(start, 0).pose;
        assert.deepEqual(step(end, 0).pose, prev);
        for (let i = 1; i <= 18; i++) {
          const { pose } = step(end, 1 / 30);
          const limits = {
            mouth: 0.12,
            form: 0.26,
            eyeL: 0.2,
            eyeR: 0.2,
            eyeX: 0.27,
            eyeY: 0.18,
            browL: 0.22,
            browR: 0.22,
            x: 1.8,
            y: 1.6,
            z: 1.7,
          };
          for (const k of Object.keys(limits) as (keyof typeof limits)[]) {
            assert.ok(Math.abs(pose[k] - prev[k]) <= limits[k], from + " → " + to + " " + k);
          }
          prev = pose;
        }
        for (const k of ["mouth", "form", "eyeL", "eyeR", "smile", "blush", "browL", "browR"] as const) {
          assert.ok(Math.abs(prev[k] - settled[k]) < 1e-6, k);
        }
      }
});

test("코치가 말을 마치고 경청으로 돌아올 때도 발표자의 음량과 입 모양은 독립적이다", () => {
  const loud = motion(initial),
    silent = motion(initial);
  for (let i = 0; i < 150; i++) {
    const signal: Signal = {
      ...initial,
      talking: i < 21,
      level: i < 21 ? 0.6 : 0,
      emotion: i < 21 ? "encourage" : i < 120 ? "listening" : "nod",
    };
    const a = loud({ ...signal, listenLevel: Math.sin(i * 0.8) ** 2 }, 1 / 30).pose;
    const b = silent(signal, 1 / 30).pose;
    assert.equal(a.mouth, b.mouth);
    assert.equal(a.form, b.form);
    if (i > 60) assert.ok(a.mouth < 0.000001);
  }
});

test("시선이 먼저 움직인다. 대사 도중 다시 바뀌어도 직전 자세와 관성에서 이어진다", () => {
  const listen: Signal = { ...initial, emotion: "listening" };
  const praise: Signal = { ...initial, emotion: "praise" };
  const step = motion(listen);
  const first = step(listen, 0);
  const early = step(praise, 1 / 30);
  assert.notEqual(early.pose.eyeX, first.pose.eyeX);
  assert.notEqual(early.pose.browL, first.pose.browL);
  assert.equal(early.pose.eyeL, first.pose.eyeL);
  assert.equal(early.pose.mouth, first.pose.mouth);
  const speaking = { ...praise, talking: true, level: 0.74 };
  step(speaking, 0.05);
  const partial = step(speaking, 0.05);
  assert.ok(partial.pose.eyeL > 0 && partial.pose.eyeL < 1);
  assert.deepEqual(step({ ...initial, emotion: "worried" }, 0), partial);
  // 발화 종료 후 잔향을 뺀 경청에서 마이크 입력만으로 입이 벌어지지 않는다.
  for (let i = 0; i < 75; i++) step({ ...listen, level: i % 2 }, 1 / 30);
  assert.ok(step({ ...listen, level: 1 }, 1 / 30).pose.mouth < 1e-8);
});
