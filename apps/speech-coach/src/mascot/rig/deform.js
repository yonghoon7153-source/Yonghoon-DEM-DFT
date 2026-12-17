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
  const frame = (x, y) => {
    const point = scratch ?? [0, 0];
    point[0] = 627 + (x - 644) * 0.954;
    point[1] = 1254 + (y - 1254) * 0.954;
    return point;
  };
  return function project(k, x, y) {
    if (isBody(k)) {
      const a = smooth(1254, 753, y),
        top = smooth(739, 582, y);
      const pin = k === "tag" ? d.pin * smooth(1060, 1208, y) : 0;
      const sx = x + lean * a + (x - 650) * breath * 0.012 * a + pin;
      const sy = y - up * a + (x - 650) * p.body * 0.0023 * a;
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
    // The scalp, temples and fringe follow their own depth planes. No mirrored texture swaps.
    if (k === "face") {
      const cheek = smooth(421, 605, y),
        chin = smooth(511, 665, y);
      const centre = 666 + 8 * cheek + 12 * chin;
      u += toward * (650 - centre + (x - centre) * (0.072 + 0.063 * cheek + 0.09 * chin));
      u += p.pout * (x - centre) * 0.032 * smooth(427, 530, y) * smooth(602, 550, y);
      // The near cheek rounds very slightly as the jaw returns to centre.
      v += deflect * smooth(560, 664, y) + toward * (4 * smooth(535, 607, y) - 7 * smooth(589, 665, y));
    } else if (k === "paint") {
      v += deflect * 0.25 * smooth(548, 600, y);
    } else if (k === "rear") {
      u += toward * 9;
    } else if (k === "earL" || k === "earR") {
      const left = k === "earL";
      u += left ? -15 * toward : -27 * q;
      v += left ? -2 * toward : 7 * q;
    } else if (k === "tail") {
      // Scalp attachment has no free motion. Release the middle before the tip.
      let b = smooth(150, 617, y),
        tip = smooth(403, 879, y);
      const wave = d.mid * b * (1 - tip) + d.tip * tip;
      u += toward * (11 + 33 * b) + wave + sa * 164 * b;
      v += d.wind * b + 0.087 * wave + pitch * 12 * b;
    } else {
      const lower = smooth(113, 431, y);
      const depth = smooth(384, 581, x) * smooth(931, 728, x);
      const front = mix(12, 49, depth) + smooth(444, 579, x) * smooth(702, 607, x) * 11;
      u -= toward * mix(23 * depth, front, lower);
      v += toward * (6 - (x - 589) * 0.052) * lower;
      if (k === "curlL" || k === "curlR") {
        const f = smooth(406, 776, y);
        u += f * (d.lock + sa * 108 + (k === "curlL" ? 1 : -1) * d.wind * 1.35);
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
