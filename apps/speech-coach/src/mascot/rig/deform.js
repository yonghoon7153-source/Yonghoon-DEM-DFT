import { restKeys } from "./restKeys.js";

// 1254px 원화 좌표. 시선과 고개를 따로 움직이고, 목 밑과 후드는 몸 좌표에서 맞물린다.
const mix = (a, b, t) => a + (b - a) * t;
const sat = (x) => Math.min(1, Math.max(0, x));
function smooth(a, b, x) {
  const q = sat((x - a) / (b - a));
  return q * q * (3 - 2 * q);
}

// 입력 각도를 원화의 관측 범위로 완만하게 제한한다. 0은 정면, 1은 승인된 A2 각도다.
export function turnOf(degrees) {
  const u = degrees / 10;
  if (u < 0) return -0.29 * Math.tanh(-u / 0.29);
  if (u >= 1) return 1 + 0.044 * Math.tanh((u - 1) / 0.044);
  return u;
}

// 가운데 원화에서 가까운 눈과 먼 눈의 이동량이 각각 전 회전 거리의 약 64%다.
export const INBETWEEN = 0.64;

// 같은 뼈대를 공유하되 가림 순서가 바뀌는 부분만 각도별 원화를 쓴다.
// 어깨·목·피부·눈·입과 포니테일은 이 재질 전환에 포함하지 않는다.
export const keyedParts = ["rear", "earL", "earR", "crown", "fringe", "curlL", "curlR"];
export function keyWeights(turn) {
  const t = smooth(0, INBETWEEN, turn);
  const end = smooth(INBETWEEN, 1, turn);
  return [1 - t, t - end, end];
}

export const layout = {
  tail: [106, 0, 510, 889, 19],
  lining: [320, 593, 667, 225, 19],
  neck: [449, 550, 423, 370, 11],
  torso: [140, 600, 1010, 654, 22],
  tag: [598, 1040, 178, 199, 12],
  rear: [338, 48, 564, 550, 16],
  earL: [418, 420, 108, 146, 12],
  earR: [782, 420, 110, 146, 12],
  face: [458, 166, 433, 522, 9],
  paint: [430, 284, 475, 373, 11],
  crown: [414, 56, 584, 508, 14],
  fringe: [550, 223, 281, 268, 10],
  curlL: [422, 330, 210, 480, 10],
  curlR: [752, 300, 254, 515, 11],
};

export const isBody = (k) => k === "torso" || k === "lining" || k === "neck" || k === "tag";
export function mapper(p, d, scratch) {
  const q = turnOf(p.x),
    toward = 1 - q,
    breath = p.breath - 0.5,
    pitch = p.y / 16;
  const ax = ((p.z * 0.63 + p.body * 0.115) * Math.PI) / 180,
    ca = Math.cos(ax),
    sa = Math.sin(ax);
  const lean = p.body * 2.25,
    drift = lean + sa * 34 + q * 3;
  const up = breath * 11,
    deflect = p.mouth * 4.6;
  // The realtime caller consumes each pair immediately. Offline rig tools can keep independent points.
  // The two offsets at the frontal and intermediate keys share a tangent
  // at the middle pose. The original side has zero correction at exactly 1.
  const influence = smooth(0, INBETWEEN, q) - smooth(INBETWEEN, 1, q);
  const keyed = (front, mid) => toward * front + influence * (mid - (1 - INBETWEEN) * front);
  const frame = (x, y) => {
    const point = scratch ?? [0, 0];
    point[0] = 627 + (x - 644) * 0.954;
    point[1] = 1254 + (y - 1254) * 0.954;
    return point;
  };
  const [near, through, side] = keyWeights(q);
  return function project(k, x, y, vertex) {
    const offsets = restKeys[k];
    if (offsets && q < 1) {
      // Bind each vertex to the same ink landmark (not to an average face).
      // Offline tools and point probes may use coordinates between vertices.
      if (vertex !== undefined) {
        const i = 4 * vertex;
        x += 0.25 * (near * offsets[i] + through * offsets[i + 2]);
        y += 0.25 * (near * offsets[i + 1] + through * offsets[i + 3]);
      } else {
        const [left, top, width, height, step] = layout[k];
        const nx = Math.ceil(width / step), ny = Math.ceil(height / step);
        const u = sat((x - left) / width) * nx, v = sat((y - top) / height) * ny;
        const a = Math.min(Math.floor(u), nx - 1), b = Math.min(Math.floor(v), ny - 1);
        const dx = u - a, dy = v - b;
        const i = 4 * (b * (1 + nx) + a), stride = 4 * (nx + 1);
        const offset = (j) => 0.25 * (near * offsets[j] + through * offsets[j + 2]);
        const onMesh = (j) => {
          const l = offset(j + 4), r = offset(j + stride);
          return dx + dy <= 1
            ? offset(j) * (1 - dx - dy) + dx * l + dy * r
            : offset(j + 4 + stride) * (dx + dy - 1) + (1 - dy) * l + (1 - dx) * r;
        };
        x += onMesh(i);
        y += onMesh(i + 1);
      }
    }
    if (isBody(k)) {
      const a = smooth(1254, 753, y),
        top = smooth(739, 582, y);
      const pin = k === "tag" ? d.pin * smooth(1060, 1208, y) : 0;
      const sx = x + lean * a + (x - 650) * breath * 0.012 * a + pin;
      const sy = y - up * a + (x - 650) * p.body * 0.0023 * a;
      if (k === "lining") {
        // 고개가 왼쪽으로 기울면 목 뒤에 숨은 후드 안쪽 선도 목을 따라간다.
        // 옷깃 여밈과 승인된 측면에서는 원래 위치를 유지한다.
        const tuck = Math.min(0, sa * 43 + q * 2 + 0.5);
        const inset = smooth(665, 708, x) * smooth(781, 736, x) * smooth(694, 652, y);
        return frame(sx + tuck * inset, sy);
      }
      if (k === "neck") {
        const follow = top * smooth(494, 577, x) * smooth(803, 723, x);
        const shadow = smooth(582, 670, x) * smooth(722, 673, x) * smooth(723, 686, y);
        return frame(
          sx + (sa * 43 + q * 2) * follow - (toward * 21 + sa * 46) * shadow,
          sy + ((x - 644) * sa * 0.8 - pitch * 10 + deflect) * follow + deflect * shadow * 0.63,
        );
      }
      return frame(sx, sy);
    }
    let u = x,
      v = y;
    // 눈·귀·옆머리는 서로 다른 깊이에서 같은 회전축을 따른다.
    if (k === "face") {
      // Anchor the frontal key to the two ink contours of the A2 skin, not the nose.
      // In the source the horizontal midpoint is 675 at the brow, 662 at the
      // blush, 673 at the jaw and 687 at the chin. Each row turns about its own axis.
      const centre = 675 - 13 * smooth(392, 504, y) + 11 * smooth(504, 604, y)
        + 14 * smooth(597, 675, y) ** 2;
      // Carry the cheek into the jaw with a single soft arc. Keep the chin round.
      const width = 1 - 0.056 * smooth(390, 510, y) + 0.047 * smooth(565, 656, y);
      u += toward * (650 - centre + (x - centre) * (width - 1));
      if (p.pout) {
        // 볼을 부풀릴 때도 승인된 측면의 높이별 축을 보존한다.
        const sideAxis = 666 + 8 * smooth(421, 605, y) + 12 * smooth(511, 665, y);
        const poutAxis = mix(centre, sideAxis, side);
        u += p.pout * (x - poutAxis) * 0.032 * smooth(427, 530, y) * smooth(602, 550, y);
      }
      v += deflect * smooth(560, 664, y) + toward * 3.9 * smooth(542, 668, y);
    } else if (k === "paint") {
      v += deflect * 0.25 * smooth(548, 600, y);
    } else if (k === "rear") {
      // Keep the hidden corner of the back hair tucked behind the far jaw.
      u += toward * (9 * smooth(128, 314, y) - 40 * smooth(669, 809, x) * smooth(410, 554, y));
    } else if (k === "earL" || k === "earR") {
      const left = k === "earL";
      // Both ears show between the rear hair and the temple locks in the front key.
      // The far ear slides back under the hair before it leaves the drawing.
      u += left ? keyed(-14, -13) : -27 + keyed(32, -22) + 88 * Math.min(q, 0);
      v += (left ? 0 : 7 * q) + toward * (25 - (y - 425) * 0.19);
    } else if (k === "tail") {
      // Scalp attachment has no free motion. Release the middle before the tip.
      let b = smooth(150, 617, y),
        tip = smooth(403, 879, y);
      const wave = d.mid * b * (1 - tip) + d.tip * tip;
      u += toward * (11 * smooth(127, 311, y) + 33 * b) + wave + sa * 164 * b;
      v += d.wind * b + 0.087 * wave + pitch * 12 * b;
    } else {
      // Follow the new parting, the points over the eyes and the two
      // temples separately. The ponytail root stays fixed in skull space.
      const lower = smooth(116, 402, y);
      const root = smooth(552, 726, x);
      const part = smooth(557, 667, x) * smooth(781, 682, x);
      const temple = smooth(765, 863, x);
      const first = 49 + 17 * smooth(528, 601, x) + 15 * part - 23 * temple;
      const middle = 21 + 7 * smooth(525, 620, x) + 12 * part - 7 * temple;
      const toForehead = keyed(-first, -middle);
      u += mix(keyed(-62, -32) * root, toForehead, lower);
      v += keyed(18 - (x - 558) * 0.03, 11 - (x - 558) * 0.013) * lower;
      if (k === "curlL" || k === "curlR") {
        const left = k === "curlL";
        // Follow the ink of each cheek and the independent tips at the collar.
        const slide = smooth(437, 538, y);
        if (left) {
          const tip = smooth(662, 731, y);
          const bend = smooth(529, 613, y);
          u += slide * (keyed(-39 - 11 * bend + 34 * tip, -15 - 10 * bend + 22 * tip) - toForehead);
          v += slide * keyed(-15 + 6 * bend, -8 + 8 * bend);
        } else {
          const tip = smooth(642, 727, y);
          u += slide * (keyed(-45 + 16 * tip, -23 + 11 * tip) - toForehead);
          v += slide * keyed(-7 + 17 * tip, -8 + 18 * tip);
        }
        const f = smooth(406, 776, y);
        u += f * (d.lock + sa * 108 + (left ? 1 : -1) * d.wind * 1.35);
        v += f * (d.lock * 0.086 + pitch * 9);
      } else if (k === "fringe") {
        const f = smooth(307, 449, y);
        u += d.fringe * f;
        v += f * (0.45 * d.wind + 0.19 * d.fringe);
      }
    }
    const facial = k === "face" || k === "paint";
    const z = facial ? 1 : k === "tail" ? 0.07 : k === "rear" ? 0.14 : k.startsWith("ear") ? 0.39 : 0.73;
    const head = smooth(130, 447, y);
    v -= pitch * (3 + z * head * (17 - 7 * smooth(519, 671, y)));
    // Root compensation prevents the tip of the ponytail from being clipped when she nods.
    const lift = smooth(0.06, 0.22, Math.abs(sa)) * 15;
    return frame(
      650 + drift + (u - 650) * ca - (v - 560) * sa,
      560 - up * 0.91 + lift + (u - 650) * sa + (v - 560) * ca,
    );
  };
}

export function geometry(x, y, w, h, dx) {
  let base = [],
    uv = [],
    idx = [],
    nx = Math.ceil(w / dx),
    ny = Math.ceil(h / dx);
  for (let j = 0; j <= ny; j++)
    for (let i = 0; i <= nx; i++) {
      base.push(x + (i * w) / nx, y + (j * h) / ny);
      uv.push(i / nx, j / ny);
      if (j < ny && i < nx) {
        let a = i + j * (nx + 1),
          b = a + nx + 1;
        idx.push(a, a + 1, b, b, a + 1, b + 1);
      }
    }
  return {
    base,
    uv: new Float32Array(uv),
    idx: new Uint16Array(idx),
    xy: new Float32Array(base.length),
    x,
    y,
    w,
    h,
    nx,
    ny,
  };
}
