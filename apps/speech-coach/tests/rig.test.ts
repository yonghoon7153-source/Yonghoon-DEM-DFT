import assert from "node:assert/strict";
import test from "node:test";
import { motion, type Signal } from "../src/mascot/motion.ts";
import { lipTrack } from "../src/lib/lipTrack.ts";
import { speechWindow } from "../src/lib/voicePacing.ts";
import { geometry, layout, mapper, turnOf } from "../src/mascot/rig/deform.js";
import { eyeAnchor } from "../src/mascot/rig/features.js";
import { Physics } from "../src/mascot/rig/rig.js";
import config from "../src/mascot/rig/presets.json" with { type: "json" };

const neutral = Object.fromEntries(Object.entries(config.ranges).map(([k, v]) => [k, v[2]]));
const rest = { mid: 0, tip: 0, lock: 0, fringe: 0, pin: 0, wind: 0 };
const speaker: Signal = {
  outfit: "labcoat",
  emotion: "idle",
  talking: true,
  level: 0.6,
  voiceDriven: true,
  intensity: 1,
};

test("발표 중 경청과 끄덕임이 자주 바뀌어도 깜빡임이 계속된다", () => {
  const live: Signal = { ...speaker, presenting: true, talking: false, emotion: "listening", level: 0 };
  const step = motion(live, () => 0.5);
  let closed = 0,
    open = true;
  for (let i = 0; i < 360; i++) {
    const loud = Math.floor(i / 6) % 2;
    const { pose } = step({ ...live, emotion: loud ? "nod" : "listening", listenLevel: loud }, 1 / 30);
    if (open && pose.eyeL < 0.04) closed++;
    open = pose.eyeL >= 0.04;
    assert.equal(pose.mouth, 0);
  }
  assert.equal(closed, 3);
});

test("정면의 두 눈과 턱은 목 중심에 맞고, 승인된 방향까지 모든 중간 각도가 이어진다", () => {
  const middle = mapper(neutral, rest);
  // 턱 그림자가 이동하는 피부 내부 UV가 아니라 실제 양쪽 외곽선의 중점을 잰다.
  const chin = middle("face", 687, 665);
  const center = (middle("neck", 576, 680)[0] + middle("neck", 724, 680)[0]) / 2;
  assert.ok(Math.abs(chin[0] - center) < 2);
  assert.ok(Math.abs(middle("neck", 670, 691)[0] - center) < 3);
  assert.equal(eyeAnchor(0, 0)[1], eyeAnchor(0, 1)[1]);
  assert.equal(eyeAnchor(0, 0)[0] + eyeAnchor(0, 1)[0], 1300);
  assert.deepEqual(eyeAnchor(turnOf(10), 0), [606, 450]);
  assert.deepEqual(eyeAnchor(turnOf(10), 1), [789, 467]);
  let last = turnOf(-24);
  for (let i = -239; i <= 240; i++) {
    const q = turnOf(i / 10);
    assert.ok(q >= last && q - last <= 0.01001);
    for (const j of [0, 1]) assert.ok(Math.abs(eyeAnchor(q, j)[0] - eyeAnchor(last, j)[0]) < 0.53);
    last = q;
  }
});

test("시선·발화·옷깃·포니테일의 극단 조합에도 모든 메시 삼각형의 방향을 보존한다", () => {
  const meshes = Object.entries(layout).map(([k, v]) => [k, geometry(...v)] as const);
  for (const x of [-24, 0, 5, 10, 24])
    for (const y of [-16, 16])
      for (const z of [-18, 18])
        for (const body of [-10, 10])
          for (const s of [-1, 1]) {
            const high = Number(s > 0);
            const project = mapper(
              { ...neutral, x, y, z, body, breath: high, mouth: high, pout: high },
              {
                mid: high ? 41 : -35,
                tip: high ? -54 : 71,
                lock: s * 24,
                fringe: s * 4.7,
                pin: s * 8,
                wind: 2.5 * s,
              },
            );
            for (const [k, { base, xy, idx, w, h, nx, ny }] of meshes) {
              for (let i = 0; i < base.length; i += 2) {
                const [u, v] = project(k, base[i], base[i + 1]);
                xy[i] = u;
                xy[i + 1] = v;
              }
              const minArea = (0.12 * w * h) / (nx * ny);
              for (let i = 0; i < idx.length; i += 3) {
                const a = 2 * idx[i],
                  b = 2 * idx[i + 1],
                  c = 2 * idx[i + 2];
                const twiceArea =
                  (xy[b] - xy[a]) * (xy[c + 1] - xy[a + 1]) - (xy[b + 1] - xy[a + 1]) * (xy[c] - xy[a]);
                if (!(twiceArea > minArea))
                  assert.fail(JSON.stringify({ k, x, y, z, body, s, i, twiceArea, minArea }));
              }
            }
          }
});

test("머리를 돌릴 때 묶은 곳은 고정되고 포니테일 끝은 중간보다 늦게 따라온다", () => {
  const p = { ...neutral, x: 10, z: 8 };
  const physics = new Physics();
  physics.update(neutral, 0, 0);
  const first = physics.update(p, 0.02, 0.02);
  assert.ok(Math.abs(first.mid) > Math.abs(first.tip));
  const before = mapper(p, rest);
  let peak = 0;
  for (let j = 2; j < 120; j++) {
    const state = physics.update(p, j / 50, 0.02);
    const move = mapper(p, state);
    assert.deepEqual(move("tail", 510, 87), before("tail", 510, 87));
    peak = Math.max(peak, Math.abs(move("tail", 282, 804)[0] - before("tail", 282, 804)[0]));
  }
  assert.ok(peak > 10 && peak < 80);
});

test("하은 발화에서 아·우·이의 입꼴이 나뉘고, 쉼이나 발표자 마이크로 입이 열리지 않는다", () => {
  const track = new Float32Array(12000);
  track.fill(0.075, 0, 3000);
  track.fill(0.075, 4500, 7500);
  track.fill(0.075, 9000, 12000);
  const env = speechWindow(track, 10000);
  const { round, aperture } = lipTrack("아 [[pause 0.15]] 우, 이.", env);
  assert.ok(aperture[10] > aperture[60] && round[60] > 0.8 && round[110] < -0.7);
  assert.equal(round[36], 0);
  const step = motion(speaker, () => 0.5);
  const frames = env.rms.map(
    (r, i) => step({ ...speaker, level: r * 7, aperture: aperture[i], round: round[i] }, 0.01).pose,
  );
  assert.ok(frames[20].mouth > frames[70].mouth);
  assert.ok(frames[43].mouth < 0.01 && frames[89].mouth < 0.01);
  assert.ok(frames[69].round > 0.7 && frames[117].round < -0.6);
  for (let n = 0; n < 200; n++) {
    const frame = step(
      {
        ...speaker,
        presenting: true,
        listenLevel: 0.95,
        emotion: n % 2 ? "nod" : "listening",
        level: 0.99,
        round: 1,
      },
      0.033,
    );
    assert.equal(frame.pose.mouth, 0);
    assert.equal(frame.pose.round, 0);
  }
});
