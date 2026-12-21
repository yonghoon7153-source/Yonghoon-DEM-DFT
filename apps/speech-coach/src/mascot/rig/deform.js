import { restKeys, hairLayout } from "./restKeys.js";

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

// 세 각도의 대응점은 공통 선화를 움직인다. 농도 전환에는 쓰지 않는다.
export const keyedParts = Object.keys(hairLayout);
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
  templeBack: hairLayout.templeBack,
  earL: [418, 420, 108, 146, 12],
  earR: [782, 420, 110, 146, 12],
  face: [458, 166, 433, 522, 9],
  paint: [430, 284, 475, 373, 11],
  ...hairLayout,
};

export const isBody = (k) => k === "torso" || k === "lining" || k === "neck" || k === "tag";
export const headAngle = (p) => ((p.z * 0.63 + p.body * 0.115) * Math.PI) / 180;
export function mapper(p, d, scratch) {
  const q = turnOf(p.x),
    toward = 1 - q,
    breath = p.breath - 0.5,
    pitch = p.y / 16;
  const ax = headAngle(p),
    ca = Math.cos(ax),
    sa = Math.sin(ax);
  const lean = p.body * 2.25,
    drift = lean + sa * 34 + q * 3;
  const up = breath * 11,
    deflect = p.mouth * 4.6;
  // The realtime caller consumes each pair immediately. Offline rig tools can keep independent points.
  // The two offsets at the frontal and intermediate keys share a tangent
  // at the middle pose. The original side has zero correction at exactly 1.
  const [,influence,side] = keyWeights(q);
  const keyed = (front, mid) => toward * front + influence * (mid - (1 - INBETWEEN) * front);
  const frame = (x, y) => {
    const point = scratch ?? [0, 0];
    point[0] = 627 + (x - 644) * 0.954;
    point[1] = 1254 + (y - 1254) * 0.954;
    return point;
  };
  // A little counterturn is allowed; the angular overshoot must not stretch a temple.
  const scale = 1 - Math.max(-0.16, Math.min(q, 1));
  return function project(k, x, y, vertex) {
    // Material coordinates keep both edges of a strand on the same mesh through a turn.
    const bindX = x, bindY = y;
    const offsets = restKeys[k];
    if (offsets) {
      const offset = (j) => scale * offsets[j] + influence * (offsets[j+2] - (1-INBETWEEN)*offsets[j]);
      // Bind each vertex to the same ink landmark (not to an average face).
      // Offline tools and point probes may use coordinates between vertices.
      if (vertex !== undefined) {
        const i = 4 * vertex;
        x += offset(i);
        y += offset(i+1);
      } else {
        const [left, top, width, height, step] = layout[k];
        const nx = Math.ceil(width / step), ny = Math.ceil(height / step);
        const u = sat((x - left) / width) * nx, v = sat((y - top) / height) * ny;
        const a = Math.min(Math.floor(u), nx - 1), b = Math.min(Math.floor(v), ny - 1);
        const dx = u - a, dy = v - b;
        const i = 4 * (b * (1 + nx) + a), stride = 4 * (nx + 1);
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
      // Drape slack is zero at the neckline. The sleeve responds a little
      // later than the lift of the shoulder and settles before the hem.
      const outside = smooth(171, 359, Math.abs(x - 650));
      const slack = smooth(759, 1022, y) * smooth(1245, 1083, y) * outside;
      const shoulder = outside * smooth(728,819,y) * smooth(1120,863,y);
      const sway = (d.drape ?? 0) * slack;
      const sx = x + lean * a + (x - 650) * breath * 0.012 * a + pin + sway;
      const sy = y - up * a + (x - 650) * p.body * 0.0023 * a
        - 2.9 * breath * shoulder + 0.22 * Math.sign(x - 650) * sway;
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
      u += left ? keyed(-16, -6) : 5 - 65 * smooth(0.02, 0.71, q) + 60 * Math.min(q,0);
      v += (left ? 0 : 7*q) + toward * (24 - (y - 425) * 0.18);
    } else if (k === "tail") {
      // Scalp attachment has no free motion. Release the middle before the tip.
      let b = smooth(150, 617, y),
        tip = smooth(403, 879, y);
      const wave = d.mid * b * (1 - tip) + d.tip * tip;
      // Fine ends travel slightly further than the mass of the ponytail.
      const bend = (smooth(128,292,x)-.5)*tip;
      u += (d.tip - d.mid) * 0.085 * bend;
      v -= bend * Math.min(6, Math.abs(d.tip)*.21);
      u += toward * (11 * smooth(127, 311, y) + 33 * b) + wave + sa * 164 * b;
      v += d.wind * b + 0.087 * wave + pitch * 12 * b;
      v += (d.midY ?? 0) * b * (1 - tip) + (d.tipY ?? 0) * tip;
    } else {
      // 선을 나눈 패널의 경계와 무관하게 같은 뿌리에서 변형한다.
      const left = x < 649;
      const outer = left ? smooth(617,553,x) : smooth(783,840,x);
      const curl = smooth(428,776,y);
      const flick = smooth(300,445,y) * (1 - outer) * smooth(550,459,y);
      // 가닥 경계에 있는 정점도 같은 좌표로 움직이도록 파츠 이름 대신 위치로 보간한다.
      const sideWeight = 1 - 2 * smooth(568,744,x);
      const lock = d.lock + sa * 108 + sideWeight *
        (d.wind * 1.35 + 0.085 * (d.mid - d.lock) * smooth(505,766,y));
      u += curl * (lock + sideWeight * (d.sideX ?? 0)) + d.fringe * flick;
      const curtain = smooth(.1,1,q)*smooth(771,862,x)*smooth(955,880,x)*smooth(278,458,y)*smooth(604,481,y);
      u -= 22 * curtain;
      // Keep a tapered bang from cutting into the specular highlight on a turn.
      // Anchor the two locks to the drawing, independently of blinks and physics.
      // Zero weight on every panel seam, the separate bang and rear temple.
      if (bindY > 360 && bindY < 550) {
        if (k === "curlL" && bindX > 470 && bindX < 570) {
          const w = smooth(470, 525, bindX) * smooth(570, 533, bindX) *
            smooth(375, 426, bindY) * smooth(500, 451, bindY);
          u += w * (14.6 * (1 - smooth(0.05, 1, q)) + 1.6 * influence +
            1.8 * smooth(1, 1.044, q));
        } else if (k === "curlR" && bindX > 800 && bindX < 910) {
          // The fine tapered bang ends at (818, 440), just inside this lock.
          const inner = 850 - 10 * smooth(410, 420, bindY) -
            10 * smooth(430, 440, bindY) - 30 * smooth(440, 490, bindY);
          const w = smooth(inner, 857, bindX) * smooth(905, 854, bindX) *
            smooth(366, 458, bindY) * smooth(550, 459, bindY) *
            (1 - smooth(835, 870, bindX) * smooth(458, 510, bindY));
          u += w * (mix(-6.5, 22.4, smooth(0, 0.9, q)) - 2.5 * smooth(-0.16, -0.285, q));
        }
      }

      const tip = smooth(740,808,x) * smooth(850,819,x) * smooth(348,436,y) * smooth(492,445,y);
      u += tip * (1.5 + 3.2*q);
      v -= tip * (6 + 14*q);
      v += ((d.lockY ?? 0) + sideWeight * (d.sideY ?? 0)) * curl + (d.fringeY ?? 0) * flick;
      v += curl * (d.lock * 0.086 + pitch * 9) + flick * (0.45*d.wind + 0.19*d.fringe);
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
