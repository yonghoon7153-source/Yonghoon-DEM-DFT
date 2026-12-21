import { test } from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { motion, type Signal } from "../src/mascot/motion.ts";
import { motion as director, transfer, progress } from "../src/mascot/director.ts";

const idle: Signal = {
  emotion: "idle", outfit: "labcoat", talking: false, intensity: 1, level: 0, voiceDriven: true,
};
function random(seed = 87) {
  return () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
}

test("R8 승인 원화와 등록 좌표가 원본 측정에 사용된 바이트 그대로다", () => {
  const digests = {
    "front.png": "fd80a3e7a6deb6a800a97dcca811cb603fddd97409e021df1552f8644a4cb2e7",
    "k64.png": "748954e262d617c3448a046d3cb2ce7bcf8de41f761e10a08683303c05935ee5",
    "side.png": "056ff8251a005194e7f74428644716b70e2baf08cdc12a7142072354ad529a57",
    "arc.bin": "9141a6875af5ee337d56973ed43aaec12c75c3ddce2320d09b24319a10b1aeb4",
  };
  for (const [name, sha] of Object.entries(digests)) {
    const data = readFileSync(new URL("../src/mascot/rig/registered/" + name, import.meta.url));
    assert.equal(createHash("sha256").update(data).digest("hex"), sha);
    if (name.endsWith(".png")) {
      assert.deepEqual([data.readUInt32BE(16), data.readUInt32BE(20), data[24], data[25]], [1254, 1254, 8, 6]);
    } else assert.equal(data.length, 419 * 419 * 8);
  }
});

test("승인 시간표로 60Hz 대기 14초를 재생하면 두 번의 중앙 통과가 253/221ms다", () => {
  const step = motion(idle, random());
  const trace = Array.from({ length: 14 * 60 + 1 }, (_, i) => step(idle, i ? 1/60 : 0).pose.x / 10);
  function crossing(x: number, dir: number) {
    const i = trace.findIndex((q, i) => i > 0 && dir * (trace[i-1] - x) < 0 && dir * (q - x) >= 0);
    assert.ok(i > 0);
    return ((i - 1) + (x - trace[i-1]) / (trace[i] - trace[i-1])) / 60;
  }
  assert.equal(Math.round((crossing(.9, 1) - crossing(.1, 1)) * 1000), 253);
  assert.equal(Math.round((crossing(.1, -1) - crossing(.9, -1)) * 1000), 221);
  assert.equal(trace[0], 1);
  assert.equal(trace[2*60], 0);
  assert.ok(trace[3*60] > .017 && trace[3*60] < .018);
  assert.equal(trace[10*60], 1);
});

test("전환 곡선은 역행하지 않고, 되돌릴 때 위치가 튀지 않는다", () => {
  const f = transfer();
  for (let i = 0; i <= 1000; i++) {
    const x = progress(i/1000);
    assert.ok(x >= progress((i-1)/1000) && x <= 1);
  }
  assert.equal(f(1, 0, .498), 0);
  const x = f(1, .2, .498);
  assert.ok(x > 0 && x < 1);
  assert.equal(f(0, .2, .444), x);
  assert.equal(f(0, .7, .444), 0);
});

test("양의 시간이 흐른 표본은 승인본과 모든 자세·의상·머리카락 값이 일치한다", () => {
  const a = director(idle, random()), b = motion(idle, random());
  for (let i = 0; i <= 1200; i++) {
    const input: Signal = i < 841 ? idle : i < 920 ? { ...idle, emotion:"praise" }
      : i < 1050 ? { ...idle, emotion:"cheer", talking:true, level:0.6 }
      : { ...idle, emotion:"listening", presenting:true, listenLevel:0.35 };
    const dt = i ? 1/60 : 0;
    assert.deepEqual(b(input, dt), a(input, dt));
  }
});

test("동일 시각 재표시가 자세·물리를 바꾸지 않으며 발표 진입은 지체 없이 입을 닫는다", () => {
  const step = motion(idle, random());
  const talk = { ...idle, level:.62, talking:true };
  const last = step(talk, 1/30);
  assert.ok(last.pose.mouth > 0);
  assert.deepEqual(step({ ...idle, emotion:"nod" }, 0), last);
  assert.equal(step({ ...talk, presenting:true }, 0).pose.mouth, 0);
});


test("느린 화면의 100ms 간격에서도 60Hz의 동일 시각과 자세·휘날림이 일치한다", () => {
  const fast = director(idle, random()), slow = motion(idle, random());
  assert.deepEqual(slow(idle, 0), fast(idle, 0));
  for (let i = 0; i < 140; i++) {
    for (let n = 0; n < 5; n++) fast(idle, 1/60);
    assert.deepEqual(slow(idle, .1), fast(idle, 1/60));
  }
});

