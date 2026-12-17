// 승인 원화의 눈꺼풀·눈꼬리 곡선을 각 홍채 중심 기준으로 기록한다. 양쪽 모두 바깥에서 안쪽으로 읽는다.
const keys = [
  {
    cornea: [-51, -2, -32, -41, 30, -48, 54, -8],
    bottom: [-51, -2, -55, 44, 37, 51, 46, 14, 52, 4, 54, -8],
    shut: [-60, 12, -30, 28, 25, 37, 51, 11],
    joyous: [-59, 16, -28, -18, 27, -14, 51, 12],
    upper: [-77, -9, -51, -9, -39, -46, 1, -46, 29, -47, 46, -34, 54, -8],
    upperEnd: [-75, 4, -42, 14, -27, 20, 1, 20, 23, 21, 40, 18, 51, 11],
    corner: [-77, -9, -63, -4, -56, 13, -41, 23, -48, 14, -54, 6, -51, -2],
    cornerEnd: [-75, 4, -69, 8, -57, 23, -43, 20, -52, 17, -58, 15, -60, 12],
    crease: [-43, -36, -12, -60, 38, -62, 53, -39],
    creaseEnd: [-47, 7, -44, -3, 22, 16, 46, 3],
    flares: [
      [-59, -33, -49, -26, -39, -36, -27, -39, -37, -24, -47, -25, -59, -33],
      [-41, -43, -31, -39, -26, -43, -17, -45, -24, -35, -34, -37, -41, -43],
      [-20, -49, -16, -45, -11, -44, -6, -46, -10, -40, -18, -42, -20, -49],
    ],
    minor: [
      [-39, 25, -36, 28],
      [-33, 30, -29, 32],
      [-24, 33, -20, 36],
    ],
  },
  {
    cornea: [-48, 0, -46, -39, 9, -51, 28, -13],
    bottom: [-48, 0, -48, 38, 7, 48, 21, 30, 33, 19, 28, -13],
    shut: [-52, 12, -27, 33, 10, 30, 27, 6],
    joyous: [-52, 16, -27, -17, 8, -19, 27, 8],
    upper: [-71, -2, -45, -17, -60, -42, -21, -45, 5, -47, 19, -34, 28, -13],
    upperEnd: [-71, 2, -53, 2, -39, 17, -11, 16, 4, 16, 21, 13, 27, 6],
    corner: [-71, -2, -57, 3, -52, 20, -39, 25, -44, 19, -51, 9, -48, 0],
    cornerEnd: [-71, 2, -60, 7, -57, 20, -35, 23, -48, 18, -52, 14, -52, 12],
    crease: [-52, -38, -30, -56, 10, -59, 23, -36],
    creaseEnd: [-52, 7, -42, 0, 2, 11, 23, -2],
    flares: [
      [-72, -18, -58, -15, -50, -28, -43, -32, -46, -19, -63, -10, -72, -18],
      [-64, -34, -54, -29, -47, -36, -38, -39, -48, -26, -57, -28, -64, -34],
      [-31, -48, -32, -45, -27, -43, -22, -43, -29, -37, -34, -42, -31, -48],
    ],
    minor: [
      [-33, 25, -36, 29],
      [-28, 31, -31, 34],
      [-19, 35, -22, 38],
    ],
  },
];

// The frontal drawing has a lower, finer wing. Key the actual lid and
// canthus together; their endpoint also anchors the blink and the waterline.
const frontal = {
  cornea: [-55, -2, -33, -43, 20, -44, 45, -7],
  bottom: [-55, -2, -45, 40, 23, 52, 39, 19, 45, 6, 45, -7],
  upper: [-81, -6, -58, -4, -51, -43, -11, -45, 13, -47, 34, -34, 45, -7],
  corner: [-81, -6, -65, -3, -61, 9, -42, 24, -52, 12, -56, 5, -55, -2],
  crease: [-44, -37, -19, -59, 24, -62, 43, -35],
};

const clamp = (n, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, n));
const mix = (a, b, t) => a + (b - a) * t;
const lerp = (a, b, t) => a.map((v, i) => mix(v, b[i], t));
function ramp(a, b, t) {
  const x = clamp((t - a) / (b - a));
  return x * x * (3 - 2 * x);
}
function gradient(c, x, y, u, v, colors) {
  const fill = c.createLinearGradient(x, y, u, v);
  colors.forEach((color, i) => fill.addColorStop(i / (colors.length - 1), color));
  return fill;
}
function curve(c, p) {
  c.bezierCurveTo(...p.slice(2, 8));
}
function fill(c, color) {
  c.fillStyle = color;
  c.fill();
}
function stroke(c, color, w) {
  c.strokeStyle = color;
  c.lineWidth = w;
  c.stroke();
}
function dot(c, x, y, w, h, color) {
  c.beginPath();
  c.ellipse(x, y, w, h, 0, 0, Math.PI * 2);
  fill(c, color);
}
function start(c, pts) {
  c.beginPath();
  c.moveTo(pts[0], pts[1]);
  curve(c, pts);
}
function fan(c, pts) {
  start(c, pts);
  c.bezierCurveTo(...pts.slice(8));
  c.closePath();
}

// 깜빡일 때 속눈썹 뿌리를 윗눈꺼풀의 실제 곡선에 붙인다.
function lashTip(upper, index, close) {
  const t = [0.44, 0.65, 0.84][index] - close * 0.19;
  const u = 1 - t;
  const at = (i) => u ** 3 * upper[i] + 3 * t * u * u * upper[i + 2]
    + 3 * t * t * u * upper[i + 4] + t ** 3 * upper[i + 6];
  const x = at(0), y = at(1);
  const size = (1 - index * 0.22) * (1 - close * 0.31);
  const tipX = x - 15 * size, tipY = y - 7.6 * size;
  return [tipX, tipY, x - 8 * size, y - 1, x - 4 * size, y - 3, x + 7 * size, y - 3,
    x + 3 * size, y + 4, x - 6 * size, y + 4, tipX, tipY];
}

// 정면은 좌우가 같은 깊이에 있다. 돌아보면서 먼 눈의 흰자·눈꼬리·홍채가 각각 다른 폭으로 줄어든다.
export function eyeAnchor(turn, j) {
  return [mix(j ? 746 : 554, j ? 789 : 606, turn), mix(463, j ? 467 : 450, turn)];
}
export function eye(c, p, turn, j, tile, part = "all") {
  const [x, y] = eyeAnchor(turn, j),
    side = j ? -1 : 1;
  const far = clamp(-turn * side, 0, 1);
  const blink = 1 - (j ? p.eyeR : p.eyeL),
    close = ramp(0.02, 1, blink);
  const happy = ramp(0.3, 0.8, p.smile);
  const paint = (key) => part === "all" || part === key;
  const front = 1 - ramp(0, 1, Math.abs(turn));
  const at = (key) => {
    const sideView = lerp(keys[0][key], keys[1][key], far);
    return front && frontal[key] ? lerp(sideView, frontal[key], front) : sideView;
  };
  const shut = lerp(at("shut"), at("joyous"), happy);
  const lid = lerp(at("cornea"), shut, close);
  const bottom = lerp(at("bottom"), [...shut, ...shut.slice(6), ...shut.slice(6)], close ** 3);
  const xScale = 1 - 0.045 * (1 - Math.abs(turn)) + front * 0.045,
    yScale = 1 - 0.02 * (1 - Math.abs(turn)) + front * 0.022;
  const [x1, y1, x2, y2, x3, y3, x4, y4] = lid;
  c.save();
  c.translate(x, y);
  c.scale(side * xScale, yScale);
  c.lineCap = c.lineJoin = "round";
  if (close < 0.996) {
    c.save();
    start(c, lid);
    c.quadraticCurveTo(bottom[8], bottom[9], bottom[6], bottom[7]);
    c.bezierCurveTo(bottom[4], bottom[5], bottom[2], bottom[3], x1, y1);
    c.closePath();
    if (paint("white")) fill(c, gradient(c, -2, -36, 3, 36, ["#c9bcc8", "#fffbfb", "#fffdfc"]));
    c.clip();
    const dx = side * p.eyeX * 15 * (1 - 0.19 * far) + 2.3 * front,
      dy = -p.eyeY * 10;
    if (paint("iris")) {
      c.save();
      c.translate(dx, dy);
      c.scale(side * (j ? 1.155 - 0.155 * far + 0.040 * front : 1 - 0.135 * far + 0.008 * front), 1);
      // Keep the specular highlights on the same side of the light in both eyes.
      c.transform(1, 0, j ? 0.235 * (1 - far) : -0.14 * far, 1, 0, 0);
      tile(c, j ? "irisR" : "irisL", j ? 789 : 606, j ? 467 : 450);
      c.restore();
    }
    if (paint("glint")) {
      // Each iris already contains the two painted reflections. Only carry
      // the extra grazing light at the approved three-quarter angle.
      if (front < 1) {
        c.save();
        c.globalAlpha = ramp(0.45, 1, turn);
        dot(c, dx - side * 3, dy - 19, 7.6, 6.3, "#fffdf8a8");
        c.restore();
      }
      dot(c, dx - side * 1.5, dy + 29, 2.2, 1.8, "#fff7cec4");
    }
    if (paint("shade")) {
      c.globalAlpha = 0.14 - front * 0.017 + 0.15 * close;
      c.beginPath();
      c.moveTo(x1 - 8, y1 + 15);
      c.bezierCurveTo(x2, y2 + 14, x3, y3 + 17, x4 + 7, y4 + 16);
      c.lineTo(x4 + 7, -64);
      c.lineTo(x1 - 8, -64);
      fill(c, "#644b6b");
    }
    c.restore();
  }
  if (paint("lash")) {
    const ink = gradient(c, -67, -7, 41, -45, ["#4b1a16", "#200f14", "#120709", "#210f0f", "#59241a"]);
    const upper = lerp(at("upper"), at("upperEnd"), close);
    const corner = lerp(at("corner"), at("cornerEnd"), close);
    const outer = front * (1 - close);
    const f = happy * close;
    upper[5] -= 32 * f;
    upper[7] -= 29 * f;
    upper[9] -= 27 * f;
    upper[11] -= 11 * f;
    corner[7] -= 13 * f;
    corner[9] -= 8 * f;
    // The closing outer wing contracts along the lid, instead of leaving a second
    // translucent arc above the new lash line.
    const fold = front * ramp(0.04, 0.64, close);
    if (fold) {
      const a = x1 - 16, b = y1 - 6, d = y2 - 9, e = y3 - 5;
      // Same cubic as the closed eye, split at t=.5 so both contours can interpolate.
      const closed = [a, b, (a+x2)/2, (b+d)/2, (a+2*x2+x3)/4, (b+2*d+e)/4,
        (a+3*x2+3*x3+x4)/8, (b+3*d+3*e+y4)/8, (x2+2*x3+x4)/4, (d+2*e+y4)/4, (x3+x4)/2, (e+y4)/2];
      const end = [a,b, x1-11,y1, x1-5,y1+2, x1,y1, x1,y1, x1,y1];
      for (let k = 0; k < 12; k++) {
        upper[k] = mix(upper[k], closed[k], fold);
        corner[k] = mix(corner[k], end[k], fold);
      }
    }
    // Taper the short top line into the inner corner as the eyelid closes.
    const flick = outer * (1 - ramp(0, 0.5, close));
    if (flick > 0) {
      c.save();
      c.globalAlpha = flick;
      c.beginPath();
      c.moveTo(upper[6], upper[7]);
      c.quadraticCurveTo(x3, upper[7] - 3, x4 + 1, y4 - 13);
      c.quadraticCurveTo(x3, upper[7] + 7, upper[6], upper[7] + 5);
      fill(c, gradient(c, upper[6], upper[7], x4, y4, ["#241012", "#55221a", "#8d482200"]));
      c.restore();
    }
    const thin = ramp(0.21 + 0.26 * front, 0.75 + 0.08 * front, close);
    if (thin < 1) {
      c.save();
      c.globalAlpha = 1 - thin;
      start(c, upper);
      c.bezierCurveTo(...upper.slice(8, 12), x4, y4);
      c.bezierCurveTo(x3, y3, x2, y2, x1, y1);
      c.bezierCurveTo(corner[10], corner[11], corner[8], corner[9], corner[6], corner[7]);
      c.bezierCurveTo(corner[4], corner[5], corner[2], corner[3], corner[0], corner[1]);
      c.closePath();
      fill(c, ink);
      if (outer) {
        // Faint amber bounce on the inside of the outer lash and wet line.
        c.clip();
        c.globalAlpha = outer * (1 - thin);
        c.fillStyle = gradient(c, x1, y1 - 28, x1 + 16, y1 + 19,
          ["#100607", "#381210", "#873d2f", "#ad4a32"]);
        c.fillRect(x1 - 38, y1 - 60, 170, 99);
        start(c, lid);
        stroke(c, gradient(c, x1, y1, x4, y4,
          ["#310d0a", "#100305", "#160609", "#371209", "#974c32"]), 6.1);
        start(c, corner);
        stroke(c, "#2a0f0d", 2.25);
        c.globalAlpha *= 0.85;
        start(c, upper);
        c.bezierCurveTo(...upper.slice(8, 12), x4, y4);
        stroke(c, gradient(c, x1, y1, x4, y4, ["#170a0a", "#080608", "#6e2d19"]), 4.0);
        stroke(c, "#110908", 1.7);
      }
      c.restore();
    }
    if (thin > 0) {
      c.save();
      c.globalAlpha = thin;
      start(c, lid);
      c.bezierCurveTo(x3, y3 - 5, x2, y2 - 9, x1 - 16, y1 - 6);
      c.quadraticCurveTo(x1 - 8, y1 + 3, x1, y1);
      fill(c, ink);
      c.translate(x1, y1);
      c.rotate(-happy * 0.62);
      for (const [dx, dy] of [
        [-20, -9],
        [-14, -12],
      ]) {
        c.beginPath();
        c.moveTo(4, 1);
        c.quadraticCurveTo(dx + 3, -4, dx, dy);
        c.quadraticCurveTo(dx * 0.7, 0, 0, 1);
        fill(c, "#271012");
      }
      c.restore();
    }
    start(c, lid);
    stroke(c, "#241216", 1.4 - 0.57 * outer + 1.65 * close);
    if (close < 0.94) {
      c.save();
      c.globalAlpha = 1 - ramp(0.12, 0.96, close);
      keys[0].flares.forEach((points, i) => {
        let pts = lerp(points, keys[1].flares[i], far).map(
          (v, k) => v + (k % 2 ? close * ([41, 54, 62][i] - 7 * happy * (i + 1)) : -1.6 * close),
        );
        if (front) pts = lerp(pts, lashTip(upper, i, close), front);
        fan(c, pts);
        fill(c, "#271014");
      });
      c.restore();
    }
  }
  if (paint("fold")) {
    const fold = lerp(at("crease"), at("creaseEnd"), close * 0.65);
    fold[3] -= 12 * happy * close;
    fold[5] -= 15 * happy * close;
    c.save();
    c.globalAlpha = 1 - 0.82 * close;
    start(c, fold);
    stroke(c, "#e18a772e", 4.1);
    stroke(
      c,
      gradient(c, fold[0], fold[1], fold[6], fold[7], ["#99483400", "#ae6758", "#9a564c", "#ba766300"]),
      1.55,
    );
    c.restore();
  }
  if (paint("lower") && close < 0.94) {
    c.save();
    c.globalAlpha = 1 - ramp(0.09, 0.93, close);
    c.beginPath();
    c.moveTo(-17 - 3 * front, 34 + 0.6 * front);
    c.quadraticCurveTo(0, 39, 15 + 5 * front, 34);
    stroke(c, "#79392399", 1.4 + front * 0.28);
    keys[0].minor.forEach((a, i) => {
      let r = lerp(a, keys[1].minor[i], far);
      c.beginPath();
      c.moveTo(r[0], r[1]);
      c.lineTo(r[2], r[3]);
      stroke(c, "#772f2070", 1.3 + front * 0.41);
    });
    c.restore();
  }
  c.restore();
}

// 입꼬리, 구강, 혀, 윗니, 아랫입술 반사를 따로 그린다. 발성 중에도 감정의 곡률을 유지한다.
export function mouth(c, p, turn, part = "all") {
  const paint = (key) => part === "all" || part === key;
  c.save();
  c.translate(650 + 44 * turn, 587 - 4 * turn);
  c.rotate(turn * 0.081);
  c.lineCap = c.lineJoin = "round";
  const a = p.mouth,
    say = ramp(0.012, 0.29, a),
    pout = p.pout,
    joy = p.form;
  const round = clamp(0.15 - joy * 0.55 + pout * 0.38 + (p.round ?? 0), 0, 1);
  const width = 34 + 1.3 * (1 - turn) + 6 * joy - 16 * pout - 7 * p.sad;
  const w = mix(width, 32 + 10 * joy + 5 * p.smile - 14 * round, say);
  const arch = clamp(6.3 + 18 * joy - 8 * p.sad - 9 * pout, -10, 16);
  const y = mix(-arch, -arch * 0.45 + round * 3.5, say);
  const h = a * (44 + 3 * round - 3 * joy),
    top = 1 - h * (0.33 + 0.07 * round);
  const bottom = top + h,
    edge = y + 0.24 * h * pout;
  // Matching, monotone X handles prevent the lip contours from crossing as they close.
  const handle = w * (0.58 + 0.42 * round);
  const upper = () => {
    c.beginPath();
    c.moveTo(-w, edge);
    c.bezierCurveTo(-handle, edge + ((top - edge) * 4) / 3, handle, edge + ((top - edge) * 4) / 3, w, edge);
  };
  if (paint("shine")) {
    c.beginPath();
    c.moveTo(-24, bottom - 4);
    c.quadraticCurveTo(-9, bottom + 16, 23, bottom - 3);
    c.quadraticCurveTo(0, bottom + 3, -24, bottom - 4);
    fill(c, gradient(c, 0, bottom - 2, 0, bottom + 9, ["#ee938067", "#f78e8050", "#f7a59000"]));
    dot(c, -6, bottom + 4, 2.7, 1.13, "#fff8ddbc");
    if (turn < 1) {
      c.save();
      c.globalAlpha = 1 - ramp(0.58, 1, turn);
      dot(c, 3, bottom + 4, 1.8, 0.95, "#fff8ddc9");
      c.restore();
    }
  }
  if (a > 0.016) {
    c.save();
    upper();
    c.bezierCurveTo(
      handle,
      edge + ((bottom - edge) * 4) / 3,
      -handle,
      edge + ((bottom - edge) * 4) / 3,
      -w,
      edge,
    );
    c.closePath();
    if (paint("cavity")) {
      fill(c, gradient(c, 0, top, 0, bottom, ["#581d2c", "#923039", "#d66160"]));
      stroke(c, "#712327", 1.44 * say);
    }
    c.clip();
    if (paint("tongue"))
      dot(
        c,
        0,
        bottom * 0.94,
        Math.max(11, w * 0.93),
        Math.max(2.2, h * 0.47),
        gradient(c, 0, bottom - h * 0.55, 0, bottom, ["#faa28d", "#ed7d75"]),
      );
    if (h > 3.7 && round < 0.91 && paint("teeth")) {
      c.translate(0, Math.min(6.4, h * (0.24 + 0.1 * joy)) * (1 - round * 0.85));
      upper();
      c.lineTo(w, -52);
      c.lineTo(-w, -52);
      fill(c, "#fff5ed");
    }
    c.restore();
  }
  if (paint("line")) {
    upper();
    const soft = (1 - ramp(0.57, 1, turn)) * (1 - say);
    const color = soft ? ["#401310", "#823724", "#df816a", "#ffa897", "#d48676", "#7f3021", "#4b1011"] : [];
    const base = ["#44140c", "#763121", "#b95347", "#e78778", "#b34a46", "#73221b", "#4b1011"];
    const line = 1.97 - 0.42 * (1 - turn) + 0.41 * say;
    stroke(c, gradient(c, -w, 0, w, 0, base), line);
    if (soft) {
      c.globalAlpha = 0.8 * soft;
      stroke(c, gradient(c, -w, 0, w, 0, color), line);
    }
    c.globalAlpha = (1 - say * 0.61) * (1 - round * 0.87);
    for (let dir of [-1, 1]) {
      c.beginPath();
      c.moveTo(w * dir, edge);
      c.quadraticCurveTo(w * 0.94 * dir, edge - 2, w * 0.62 * dir, edge + (top - edge) * 0.67);
      c.quadraticCurveTo(w * 0.92 * dir, edge + (top - edge) * 0.27 + 2, w * dir, edge + 1.35);
      fill(c, "#5b2419");
      dot(c, w * dir, edge, 1.7, 1.4, "#50160e");
    }
  }
  c.restore();
}

export function brow(c, p, turn, j, tile) {
  const [x, y] = eyeAnchor(turn, j),
    side = j ? -1 : 1;
  const lift = j ? p.browR : p.browL;
  c.save();
  c.translate(x + side * mix(-1, j ? -27 : 1, turn), y - 100 - 14 * lift + 4 * p.pout);
  c.rotate(0.075 * turn + side * (0.32 * p.pout - 0.38 * p.sad - 0.12 * lift));
  if (j) {
    c.scale(1.46 - 0.46 * turn, 1);
    c.rotate(-0.19 * (1 - turn));
    tile(c, "browR", 816, 377);
  } else {
    c.scale(0.975 + 0.025 * turn, 1);
    c.rotate(0.035 * (1 - turn));
    tile(c, "browL", 607, 353);
  }
  c.restore();
}
export function cheek(c, p, turn, j, tile) {
  const [x, y] = eyeAnchor(turn, j);
  c.save();
  // The blush follows the eye, but its outer edge follows the jaw. Keep
  // both passes inside the skin even in the gap between the cheek and hair.
  const front = 1 - turn;
  c.beginPath();
  if (j) {
    c.moveTo(615, 422);
    c.lineTo(866 - 39 * front, 422);
    c.bezierCurveTo(856 - 33 * front, 461, 834 - 26 * front, 490, 820 - 33 * front, 540);
    c.bezierCurveTo(805 - 43 * front, 606, 753 - 45 * front, 630, 697 - 47 * front, 661);
    c.lineTo(615, 661);
  } else {
    c.moveTo(718, 420);
    c.lineTo(478 - 3 * front, 420);
    c.bezierCurveTo(480 + 12 * front, 489, 498 + 7 * front, 531, 529 - 3 * front, 563);
    c.quadraticCurveTo(560 + 8 * front, 621, 650 - 11 * front, 650);
    c.lineTo(718, 650);
  }
  c.closePath();
  c.clip();
  c.translate(x + (j ? 10 : -12), y + 65 - front * 2);
  c.globalAlpha = clamp(0.78 - 0.033 * front + 0.42 * p.blush);
  tile(c, j ? "blushR" : "blushL", j ? 794 : 588, j ? 532 : 514);
  if (turn < 1) {
    const dir = j ? -1 : 1;
    c.save();
    c.globalAlpha = clamp(front * 0.86);
    c.lineCap = "round";
    for (let i = -2; i <= 2; i++) {
      c.beginPath();
      c.moveTo(9.25 * i - 4, -7);
      c.lineTo(9.25 * i + 5, 13);
      stroke(c, "#e973655e", 0.86);
    }
    dot(c, -dir * 25, -12, 2.3, 1.45, "#fffefde3");
    c.restore();
  }
  if (p.blush > 0.01) {
    c.globalAlpha = p.blush * 0.55;
    tile(c, j ? "blushR" : "blushL", j ? 794 : 588, j ? 532 : 514);
  }
  c.restore();
}
export function nose(c, turn, tile) {
  c.save();
  const q = clamp(turn);
  // Carry a single tip / highlight pair through the frontal and middle drawings.
  // At the end both marks line up with the original angled brush strokes.
  const side = ramp(0.64, 1, q);
  const tilt = q * q;
  c.translate(650 + 71 * turn + 6 * Math.sin(Math.PI * q), 526 - 5 * turn + 2.8 * Math.sin(Math.PI * q));
  if (side < 1) {
    c.save();
    c.globalAlpha = 1 - side;
    c.beginPath();
    c.moveTo(-1.3 - 1.6 * tilt, -14.6 - 3.4 * tilt);
    c.bezierCurveTo(-8 + 7 * tilt, -14, -8.2 + 9 * tilt, 1, 4.6 * tilt, 3.1 - 1.6 * tilt);
    c.bezierCurveTo(12.8 - 2 * tilt, -1.8 - tilt, 7.6 + 1.4 * tilt, -8.9, -1.3 - 1.6 * tilt, -14.6 - 3.4 * tilt);
    fill(c, "#fffefaee");
    c.beginPath();
    c.moveTo(0.2 - 2.1 * tilt, 5.7 - 2.8 * tilt);
    c.quadraticCurveTo(0.2 + 2.3 * tilt, 7, 0.2 - 2.1 * q, 11);
    c.lineCap = "round";
    stroke(c, "#4c3530", 1.66);
    c.restore();
  }
  if (side > 0) {
    c.globalAlpha = side;
    tile(c, "nose", 721, 521);
  }
  c.restore();
}
export function fringeShadow(c, turn) {
  const t = 1 - turn;
  c.save();
  c.translate(-61 * t, 14 * t);
  c.beginPath();
  c.moveTo(555, 285);
  c.lineTo(662, 285);
  c.quadraticCurveTo(617, 373, 532, 436);
  c.lineTo(523, 406);
  c.closePath();
  c.moveTo(660, 288);
  c.quadraticCurveTo(682, 379, 662, 441);
  c.quadraticCurveTo(687, 403, 687, 290);
  c.moveTo(694, 294);
  c.quadraticCurveTo(701, 414, 668, 452);
  c.quadraticCurveTo(757, 428, 770, 295);
  c.moveTo(776, 294);
  c.quadraticCurveTo(778, 386, 745, 450);
  c.quadraticCurveTo(796, 396, 797, 295);
  c.moveTo(792, 292);
  c.quadraticCurveTo(841, 397, 828, 437);
  c.quadraticCurveTo(873, 390, 847, 292);
  fill(c, gradient(c, 677, 295, 677, 458, ["#ba594a00", "#cb664648", "#e5886a3b", "#f3956d03"]));
  c.restore();
}
export function paintFace(c, p, turn, tile) {
  fringeShadow(c, turn);
  for (let side = 0; side < 2; side++) {
    cheek(c, p, turn, side, tile);
    brow(c, p, turn, side, tile);
    eye(c, p, turn, side, tile);
  }
  nose(c, turn, tile);
  mouth(c, p, turn);
}
