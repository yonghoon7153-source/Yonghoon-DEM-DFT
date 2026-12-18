import assert from "node:assert/strict";
import test from "node:test";
import { Physics, type Parameters } from "../src/mascot/rig/rig.js";
import { mapper } from "../src/mascot/rig/deform.js";
import config from "../src/mascot/rig/presets.json" with { type: "json" };

const neutral = Object.fromEntries(Object.entries(config.ranges).map(([k, v]) => [k, v[2]])) as Parameters;
const points = [
  ["fringe", 693, 426], ["curlL", 532, 761], ["curlR", 807, 768],
  ["tail", 275, 510], ["tail", 225, 810],
] as const;
const ease = (t: number) => t * t * (3 - 2 * t);
const positions = (p: Parameters, d: ReturnType<Physics["update"]>) => {
  const project = mapper(p, d);
  return points.map(([part, x, y]) => project(part, x, y)[0]);
};

test("실제 원화 기준 앞머리, 양쪽 옆머리, 포니테일 중간과 끝의 순서로 뒤따른다", () => {
  // 바람의 위상만 고정한다. d.tip의 부호와 화면에 보이는 끝의 진행 방향은 서로 다르다.
  const dt = 1 / 120;
  function rest(x: number) {
    const physics = new Physics(), p = { ...neutral, x };
    for (let i = 0; i < 360; i++) physics.update(p, 0, dt);
    return positions(p, physics.update(p, 0, dt));
  }
  const front = rest(0), side = rest(10), half = rest(5);
  for (const reverse of [false, true]) {
    const physics = new Physics(), finish = reverse ? front : side;
    const lag = half.map(() => Infinity);
    let overshoot = 0;
    for (let i = -360; i <= 180; i++) {
      const q = ease(Math.min(1, Math.max(0, i / 60)));
      const pose = { ...neutral, x: 10 * (reverse ? 1 - q : q) };
      const xs = positions(pose, physics.update(pose, 0, dt));
      if (i < 0) continue;
      xs.forEach((x, j) => {
        const direction = Math.sign(finish[j] - half[j]);
        if ((x - half[j]) * direction >= 0) lag[j] = Math.min(lag[j], (i - 30) * dt);
        overshoot = Math.max(overshoot, (x - finish[j]) * direction);
      });
    }
    assert.ok(lag[0] >= 0 && lag[0] < Math.min(lag[1], lag[2]));
    assert.ok(Math.max(lag[1], lag[2]) < lag[3] && lag[3] < lag[4]);
    assert.ok(lag[4] >= 0.045 && lag[4] < 0.10);
    assert.ok(overshoot < 0.25);
  }
});

test("상하 기울임과 대기 바람이 겹쳐도 회전하는 도중에 머리끝이 역주행하지 않는다", () => {
  for (const fps of [24, 60]) for (const seconds of [0.48, 1.45, 2.56, 3.2]) {
    for (const sign of [-1, 1]) for (const phase of [0.32, 2.1, 3.23, 6.7]) {
      const physics = new Physics();
      let previous: number[] = [];
      for (let i = -fps * 3; i < seconds * fps; i++) {
        const f = ease(Math.max(0, i / (seconds * fps)));
        const q = sign > 0 ? f : 1 - f;
        const p = { ...neutral, x: 10 * q, y: sign * 12 * q, z: -sign * 2 * q };
        const d = physics.update(p, phase + i / fps, 1 / fps);
        if (i < 0) continue;
        const xs = positions(p, d);
        if (f >= 0.10 && f <= 0.90) xs.forEach((x, j) => {
          const change = sign * (j < 3 ? 1 : -1) * (x - previous[j]);
          assert.ok(change >= -0.01, [fps, seconds, phase, i, j, change].join(" "));
        });
        previous = xs;
      }
    }
  }
});

test("반복 반전과 누락 프레임 뒤에도 뿌리와 얼굴은 고정되고 마지막 정지 자세로 복귀한다", () => {
  const physics = new Physics(), still = new Physics();
  const finish = { ...neutral, x: 10, y: 7, z: -2 };
  let time = 0;
  for (let i = 0; i < 240; i++) {
    const dt = [0.05, 0.016, 0.012, 0.027, 0.033][i % 5];
    time += dt;
    const q = 0.5 - 0.5 * Math.cos(time * 8.5);
    const pose = i > 90 ? finish : { ...neutral, x: q * 10, y: 14 * q - 7, z: 5 * q - 2 };
    const d = physics.update(pose, time, dt);
    const equilibrium = still.update(finish, time, dt);
    assert.ok(Object.values(d).every(Number.isFinite));
    const a = mapper(pose, d), b = mapper(pose, equilibrium);
    for (const [part, x, y] of [["tail", 548, 90], ["face", 640, 518], ["paint", 789, 467]] as const)
      assert.deepEqual(a(part, x, y), b(part, x, y));
    if (i > 210) for (const [part, x, y] of points) {
      const [u,v] = a(part, x, y), [r,s] = b(part, x, y);
      assert.ok(Math.hypot(u - r, v - s) < 0.001);
    }
  }
});

test("정지 후 바람이 돌아올 때 같은 시각을 다시 그려도 감쇠가 중복되지 않는다", () => {
  const physics = new Physics();
  for (let i = 0; i < 200; i++) {
    const pose = { ...neutral, x: 10 * ease(Math.min(1, i / 90)) };
    const current = physics.update(pose, i / 60, 1 / 60);
    assert.deepEqual(physics.update(pose, i / 60, 0), current);
  }
});

test("첫 회전의 감쇠가 남은 상태에서 재회전할 때 포니테일 끝이 되감기지 않는다", () => {
  const physics = new Physics();
  const ramp = (t: number) => ease(Math.max(0, Math.min(1, t / 0.48)));
  // 비교본의 마지막 왕복. 바람 위상까지 고정해 복귀 첫 두 프레임의 튐을 잡는다.
  let previous = 0;
  for (let frame = 720; frame <= 1000; frame++) {
    const t = frame / 60;
    const x = 10 * ramp(t - 15.04) * (1 - ramp(t - 16.2));
    const pose = { ...neutral, x, hair: 0.94 };
    const tip = positions(pose, physics.update(pose, t, 1 / 60))[4];
    if (frame >= 973) assert.ok(tip >= previous - 0.01, [frame, tip - previous].join(" "));
    previous = tip;
  }
});
