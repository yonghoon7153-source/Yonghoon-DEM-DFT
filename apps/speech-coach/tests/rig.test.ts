import assert from "node:assert/strict";
import test from "node:test";
import { fabricBands, wardrobeMix } from "../src/mascot/rig/rig.js";
import { motion, type Signal } from "../src/mascot/motion.ts";
import { lipTrack } from "../src/lib/lipTrack.ts";
import { speechWindow } from "../src/lib/voicePacing.ts";
import { restKeys } from "../src/mascot/rig/restKeys.js";
import { geometry, layout, mapper, turnOf, INBETWEEN, keyedParts, keyWeights } from "../src/mascot/rig/deform.js";
import { eyeAnchor, palpebra } from "../src/mascot/rig/features.js";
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

test("삐진 표정도 기준 측면의 양쪽 볼을 원래 위치에 둔다", () => {
  // 승인된 측면에서 양 볼 메시의 기준점 두 개를 네 높이에서 측정한 값.
  const marks = [
    [480, 504.359559, 795.338765],
    [531, 502.011849, 797.370249],
    [560, 502.365483, 796.838057],
    [580, 504.869768, 794.600567],
  ];
  const side = mapper({ ...neutral, x: 10, pout: 1 }, rest);
  for (const [y, left, right] of marks) {
    assert.ok(Math.abs(side("face", 515, y)[0] - left) < 0.0001);
    assert.ok(Math.abs(side("face", 815, y)[0] - right) < 0.0001);
  }
});

test("정면에서 턱끝만 맞고 볼 아래가 가로로 퍼지는 회귀를 잡는다", () => {
  // A2 피부 원화의 각 높이에서 알파 50%를 넘는 양끝. 머리카락으로 가린 선도 포함한다.
  const marks = [
    [420, 473, 870],
    [480, 481, 847],
    [510, 490, 834],
    [540, 506, 824],
    [580, 534, 808],
    [600, 553, 792],
    [620, 578, 770],
    [640, 615, 739],
    [660, 665, 703],
  ];
  const face = (x: number) => mapper({ ...neutral, x }, rest);
  const front = face(0), approved = face(10);
  const axis = front("paint", 650, 455)[0];
  for (const [y, left, right] of marks) {
    const span = (key: typeof front) => key("face", right, y)[0] - key("face", left, y)[0];
    const midpoint = (front("face", left, y)[0] + front("face", right, y)[0]) / 2;
    assert.ok(Math.abs(midpoint - axis) < 2, "얼굴 중심 " + y);
    const a = span(approved), b = span(front);
    assert.ok(Math.abs(a - (right - left) * 0.954) < 0.01, "승인 각도 " + y);
    assert.ok(b / a > 0.91 && b / a < (y >= 580 ? 1.01 : 1.06), "윤곽 폭 " + y);
    for (let i = 1; i < 40; i++) {
      const w = span(face(i / 4));
      assert.ok(w >= Math.min(a, b) - 0.01 && w <= Math.max(a, b) + 0.01, "회전 중 폭 " + y);
    }
  }
});

test("정면으로 돌아올 때 정수리 절단면과 뒷머리 모서리가 드러나지 않는다", () => {
  for (const x of [-24, 0, 2.5, 5, 7.5, 10, 24]) {
    const project = mapper({ ...neutral, x }, rest);
    const knot = project("tail", 548, 90);
    for (const k of ["crown", "rear"]) {
      const cap = project(k, 548, 90);
      assert.ok(Math.hypot(cap[0] - knot[0], cap[1] - knot[1]) < 0.5);
    }
    const cheek = project("face", 816, 563);
    const rear = project("rear", 794, 563);
    assert.ok(rear[0] < cheek[0] - 12, "뺨 아래로 뒷머리가 노출됨 " + x);
    for (const [u, v] of [[584, 781], [650, 831], [716, 794]]) {
      assert.deepEqual(project("neck", u, v), project("torso", u, v));
    }
  }
});

test("관자놀이 잔머리가 회전 중 정수리와 옆머리로 갈라지지 않는다", () => {
  const seam = [[962, 365], [969, 384], [974, 412], [975, 431]];
  for (let i = 0; i <= 100; i++) {
    const project = mapper({ ...neutral, x: i / 10 }, rest);
    for (const [x, y] of seam) {
      const a = project("crown", x, y);
      const b = project("curlR", x, y);
      assert.ok(Math.hypot(a[0] - b[0], a[1] - b[1]) < 0.3, "겹친 선 " + [i, x, y]);
    }
  }
});

test("정면·중간·측면에서 원화의 각도 제어점에 도달하고 가중치 합을 보존한다", () => {
  assert.deepEqual(keyWeights(0), [1, 0, 0]);
  assert.deepEqual(keyWeights(turnOf(6.4)), [0, 1, 0]);
  assert.deepEqual(keyWeights(turnOf(10)), [0, 0, 1]);
  for (let i = -240; i <= 240; i++) {
    const [front, mid, side] = keyWeights(turnOf(i / 10));
    assert.ok(Math.abs(front + mid + side - 1) < 1e-10);
    assert.ok(Math.min(front, mid, side) >= 0 && front * side === 0);
  }
  for (const key of [0, INBETWEEN, 1]) {
    const peak = keyWeights(key).indexOf(1);
    for (const delta of [-1e-5, 1e-5]) {
      assert.ok(1 - keyWeights(key + delta)[peak] < 3e-9, "원화 경계에서 농도가 튑니다");
    }
  }
});

test("각도별 머리와 귀의 대응점이 오프라인 레이어와 렌더러에서 같은 좌표를 쓴다", () => {
  for (const [k, deltas] of Object.entries(restKeys)) {
    assert.ok(keyedParts.includes(k));
    const { base } = geometry(...layout[k]);
    assert.equal(deltas.length, base.length * 2, k);
    for (const x of [0, 3.2, 6.4, 8.2, 10]) {
      const project = mapper({ ...neutral, x }, rest);
      for (let i = 0; i < base.length; i += 2) {
        const [px, py] = project(k, base[i], base[i + 1]);
        const [tx, ty] = project(k, base[i], base[i + 1], i / 2);
        assert.ok(Math.abs(px - tx) + Math.abs(py - ty) < 1e-7, k);
      }
    }
  }
});

test("시선·발화·옷깃·포니테일의 극단 조합에도 모든 메시 삼각형의 방향을 보존한다", () => {
  const meshes = Object.entries(layout).map(([k, v]) => [k, geometry(...v)] as const);
  for (const x of [-24, -1, 0, 1.6, 3.2, 4.8, 5, 6.4, 7.3, 8.2, 9.1, 10, 24])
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

test("눈꺼풀은 같은 양 끝점을 공유하고 닫힐 때까지 교차하지 않는다", () => {
  // Compare at the same on-screen x, not at equal Bezier parameters.
  function height(curve: number[], at: number) {
    const f = (t: number, k: number) => {
      const a = 1-t;
      return a*a*a*curve[k] + 3*a*a*t*curve[k+2] + 3*a*t*t*curve[k+4] + t*t*t*curve[k+6];
    };
    let lo = 0, hi = 1;
    for (let j = 0; j < 20; j++) {
      const t = (lo+hi)*.5;
      if (f(t,0)<at) lo = t;
      else hi = t;
    }
    return f((lo+hi)*.5,1);
  }
  for (const x of [-24,0,2.7,5,6.4,8.35,10,24]) for (const side of [0,1]) {
    for (const smile of [0,.5,1]) for (const pout of [0,1]) {
      for (let f = 0; f<=50; f++) {
        const p = {...neutral,smile,pout,eyeL:f/50,eyeR:f/50};
        const {upper,lower} = palpebra(p,turnOf(x),side);
        if (f === 0) assert.deepEqual(upper,lower);
        for (const i of [0,1,6,7]) assert.equal(upper[i],lower[i]);
        for (const edge of [upper,lower])
          assert.ok(edge[0] < edge[2] && edge[2] < edge[4] && edge[4] < edge[6]);
        for (let i=1;i<24;i++) {
          const at=upper[0]+i/24*(upper[6]-upper[0]);
          assert.ok(height(lower,at)+.0001 >= height(upper,at), "눈꺼풀 교차 "+[x,side,smile,pout,f,i].join("/"));
        }
      }
    }
  }
});
test("빠른 의상 선택도 목과 어깨에서 같은 경계와 불투명도를 유지한다", () => {
  let weights = [1, 0, 0, 0, 0];
  for (const next of [4, 1, 2, 3, 4, 0, 2, 1]) {
    weights = wardrobeMix(0.131, weights, next, 0);
    const bands = fabricBands(weights);
    assert.ok(bands.length > 1);
    const stops = bands[0].stops.map(([u]) => u);
    assert.deepEqual([stops[0],stops.at(-1)], [0,1]);
    for (const band of bands) assert.deepEqual(band.stops.map(([u]) => u), stops);
    for (let i = 0; i < stops.length; i++) {
      const alpha = bands.map(b => b.stops[i][1]);
      assert.ok(alpha.every(n => n >= 0 && n <= 1));
      assert.ok(Math.abs(alpha.reduce((n,a)=>n+a,0)-1) < 1e-9);
    }
    assert.deepEqual(fabricBands(wardrobeMix(1, weights, next, 0)), [{index:next,stops:[]}]);
  }
});
