/* Registered animation drawings. Same paths generate the PSD keyforms and the web rig.
 * The aperture clips the moving iris, sclera and top shadow. Mouth edges move continuously.
 */
const clamp = (n, a = 0, b = 1) => Math.max(a, Math.min(b, n)),
  mix = (x, y, k) => x + (y - x) * k,
  smooth = (a, b, v) => {
    const k = clamp((v - a) / (b - a));
    return k * k * (3 - 2 * k);
  };
function fill(c, col) {
  c.fillStyle = col;
  c.fill();
}
function line(c, col, w = 1) {
  c.lineWidth = w;
  c.strokeStyle = col;
  c.stroke();
}
function grad(c, x, y, u, v, ...s) {
  let p = c.createLinearGradient(x, y, u, v);
  s.forEach((q, i) => p.addColorStop(i / (s.length - 1), q));
  return p;
}
function oval(c, x, y, w, h, col, a = 0) {
  c.beginPath();
  c.ellipse(x, y, w, h, a, 0, 2 * Math.PI);
  fill(c, col);
}
function glow(c, x, y, rx, ry, col, a) {
  c.save();
  c.globalAlpha *= a;
  c.translate(x, y);
  c.scale(rx, ry);
  let r = c.createRadialGradient(0, 0, 0.08, 0, 0, 1);
  r.addColorStop(0, col);
  r.addColorStop(1, col + "00");
  c.fillStyle = r;
  c.fillRect(-1, -1, 2, 2);
  c.restore();
}
function eye(c, p, tex, r, part = "all") {
  c.save();
  c.lineCap = c.lineJoin = "round";
  if (r) {
    c.translate(1114, -0.55);
    c.scale(-1, 1);
  }
  const open = r ? p.eyeR : p.eyeL,
    op = clamp(open),
    happy = smooth(0.12, 0.96, p.smile),
    closed = 1 - op;
  const u = (x, out = false) => {
    let s = (x - 450) / 71;
    let neutral = 418.2 + 5.4 * Math.sin(s * Math.PI) - 2.4 * (s - 0.45);
    let joy = 401.7 - 1.5 * Math.cos(s * Math.PI) - 5.7 * Math.sin(s * Math.PI) + 9 * s * s;
    return mix(neutral, joy, happy) + (out ? 2 : 0);
  };
  const y = (x, o) => mix(u(x), o, op);
  const ap = () => {
    c.beginPath();
    c.moveTo(450, y(450, 410));
    c.bezierCurveTo(460, y(460, 389), 479, y(479, 383), 493, y(493, 385.5));
    c.bezierCurveTo(507, y(507, 386), 517, y(517, 397), 521, y(521, 405));
    c.bezierCurveTo(521, y(521, 428), 512, y(512, 435.7), 493, y(493, 436));
    c.bezierCurveTo(469, y(469, 437), 454, y(454, 430), 450, y(450, 410));
    c.closePath();
  };
  // A small warm shadow travels with, but is optically separate from, each eyelid.
  if (part === "all" || part === "fold") {
    c.save();
    c.globalAlpha *= 0.38 + 0.62 * op;
    const h = y(480, 379) - 4;
    c.beginPath();
    c.moveTo(454, y(454, 387));
    c.bezierCurveTo(468, h - 7, 506, h - 15, 524, y(524, 386));
    c.bezierCurveTo(512, h - 17, 475, h - 8, 454, y(454, 387));
    fill(c, grad(c, 466, h, 523, h, "#ce756772", "#924231", "#cf705d7d"));
    c.beginPath();
    c.moveTo(466, y(466, 380));
    c.bezierCurveTo(486, h - 14, 510, h - 12, 525, y(525, 384));
    c.bezierCurveTo(512, h - 7, 495, h - 15, 466, y(466, 380));
    fill(c, "#d8918068");
    c.restore();
  }
  if (op > 0.008) {
    c.save();
    ap();
    c.clip();
    if (part === "all" || part === "white") {
      c.fillStyle = grad(c, 453, 420, 516, 405, "#ebdfe3", "#f4f1f5", "#fffafb");
      c.fillRect(442, 360, 84, 94);
    }
    if (part === "all" || part === "iris") {
      const n = r ? "irisR" : "irisL",
        im = tex[n],
        item = tex.data[n];
      let h = (r ? -1 : 1) * (9.45 * p.eyeX - (1.5 * p.x) / 24),
        v = -p.eyeY * 5.5 + (p.y / 16) * 1.05;
      if (r) {
        c.save();
        c.scale(-1, 1);
        c.drawImage(im, -1114 + item.x - h, item.y + v + 0.55);
        c.restore();
      } else c.drawImage(im, item.x + h, item.y + v);
    }
    if (part === "all" || part === "occlusion") {
      let s = grad(c, 480, 383, 480, 423, "#3e182e5d", "#48233d18", "#57344c07");
      c.beginPath();
      c.moveTo(440, 365);
      c.lineTo(445, y(445, 429));
      c.bezierCurveTo(469, y(469, 393), 492, y(492, 379), 526, y(526, 415));
      c.lineTo(525, 359);
      fill(c, s);
    }
    c.restore();
  }
  if (part === "all" || part === "lash") {
    // Shared endpoints for the apex and wing. Closed states use a new arc, never a scaled raster.
    const wingY = y(435, 405),
      S = 4.05 + op * 5.9;
    let gradInk = grad(c, 439, 410, 524, 409, "#5f1913", "#200b0c", "#070609", "#140607", "#773027");
    c.beginPath();
    c.moveTo(428.4, wingY - 1.3);
    c.bezierCurveTo(443, wingY + 4.3, 443, y(443, 394) - closed * 2, 459, y(459, 383.8) - S * 0.12 - closed * 2.4);
    c.bezierCurveTo(
      475,
      y(475, 381) - S * 0.58 - closed,
      493,
      y(493, 381) - S * 0.79 - closed,
      504,
      y(504, 383.5) - S * 0.35 - closed,
    );
    c.bezierCurveTo(513, y(513, 389) - S * 0.24, 520, y(520, 396) - S * 0.07, 523, y(523, 407) + 0.8);
    c.bezierCurveTo(515, y(515, 396) + 0.35, 504, y(504, 386.5) + 1, 493, y(493, 385.5) + 0.65);
    c.bezierCurveTo(478, y(478, 383) + 1.1, 459, y(459, 390) + 1, 450.7, y(451, 410) + 1);
    c.quadraticCurveTo(451, y(451, 418) + 1, 456, y(456, 427) + 0.9);
    c.bezierCurveTo(447, y(447, 421) + 1, 444, y(444, 411) + 1.4, 438, wingY + 3.7);
    c.quadraticCurveTo(432, wingY + 2, 428.4, wingY - 1.3);
    c.save();
    c.clip();
    fill(c, gradInk);
    // Bronze bounce in the wing, violet occlusion and a rim in the ink.
    glow(c, 445, wingY + 3, 15, 16, "#873b31", 0.6);
    glow(c, 511, y(511, 392), 14, 11, "#803b33", 0.48);
    c.beginPath();
    c.moveTo(451, y(451, 398));
    c.quadraticCurveTo(477, y(477, 367), 505, y(505, 386));
    line(c, "#94534075", 0.97);
    c.beginPath();
    c.moveTo(439, wingY + 1);
    c.quadraticCurveTo(447, wingY + 2, 452, y(452, 423));
    line(c, "#480f12", 1.04);
    c.restore();
    const lash = (x, z, l, t) => {
      let k = y(x, z) - 2 + closed * 1.3;
      c.beginPath();
      c.moveTo(x + 4, k + 1);
      c.quadraticCurveTo(x - 3, k + 1.1, x - l, k - t);
      c.quadraticCurveTo(x - 3, k + 2.8, x + 1, k + 3.9);
      fill(c, gradInk);
    };
    lash(452, 392, 12, 1.6 + 1.2 * closed);
    lash(465, 384, 9, 5);
    lash(445, 399, 7, 1.9);
    if (op > 0.1) {
      c.save();
      c.globalAlpha *= op;
      c.beginPath();
      c.moveTo(455, 386);
      c.bezierCurveTo(477, 372, 499, 367.7, 521, 394);
      c.bezierCurveTo(499, 374, 481, 372, 455, 386);
      c.translate(0, 0);
      c.globalAlpha *= smooth(0.67, 1, op);
      fill(c, "#773c33a0");
      c.restore();
    }
  }
  if ((part === "all" || part === "lower") && op > 0.02) {
    c.save();
    c.globalAlpha *= smooth(0.1, 0.72, op);
    const bot = y(487, 436);
    c.beginPath();
    c.moveTo(473, bot - 0.2);
    c.quadraticCurveTo(493, bot + 2.6, 510, bot - 1.45);
    c.quadraticCurveTo(489, bot + 0.8, 473, bot - 0.2);
    fill(c, "#6f342d9c");
    for (let j = 0; j < 3; j++) {
      let x = 463 + j * 6.6,
        h = bot - 3 + j * 1.52;
      c.beginPath();
      c.moveTo(x, h);
      c.lineTo(x - 2.4, h + 2.9);
      c.lineTo(x + 2.3, h + 1.1);
      fill(c, "#8d463a9a");
    }
    c.restore();
  }
  c.restore();
}
function brow(c, p, r) {
  c.save();
  if (r) {
    c.translate(1114, 0);
    c.scale(-1, 1);
  }
  const a = r ? p.browR : p.browL,
    s = p.sad,
    ang = Math.max(0, -a),
    n = p.pout;
  const L = r ? 516.5 : 524;
  const y = (x, normal) => {
    let u = clamp((x - 430) / 95);
    return (
      mix(normal, 362.5 - 23.2 * u * u + 1.7 * Math.sin(u * Math.PI), s * 0.93) -
      7 * a +
      (ang * 10 + n * 2.5) * (u - 0.64) * 2.1
    );
  };
  c.beginPath();
  c.moveTo(429, y(429, 359));
  c.bezierCurveTo(449, y(449, 339) - s * 2.9, 505, y(505, 319.3) - s * 2, L, y(L, 339.7));
  c.bezierCurveTo(502, y(502, 327.8) + s * 3.7, 454, y(454, 340.1) + s * 1.5, 429, y(429, 359.6));
  fill(c, grad(c, 431, 328, 523, 326, "#351a20a8", "#1a0e16", "#312027", "#38242b"));
  c.restore();
}
function mouth(c, p, part = "all") {
  c.save();
  c.lineCap = "round";
  const a = clamp(p.mouth),
    f = p.form,
    s = p.sad,
    pt = p.pout * (1 - smooth(0.08, 0.45, a)),
    joy = clamp(f, 0, 1),
    round = clamp(-f),
    wide = clamp((f + 0.15) * 1.1);
  let x = 558,
    top = 501.7 - 9.3 * a - 4 * wide * a - 6.9 * pt - 1.15 * s,
    height = a * (32 + 17 * joy + 4 * round) * (1 - 0.18 * s),
    w = mix(24.5 + 6 * joy - 11 * round, 25.2 + 12.8 * joy - 12.6 * round, a);
  w = mix(w, 8.7, pt);
  const lift = (3.5 + 10.9 * joy - 7 * round - 7.5 * s) * (1 - 0.88 * a) * (1 - pt) - 4.5 * pt;
  const edge = top - lift + height * (0.15 + 0.29 * round + 0.23 * s),
    base = top + height;
  const low = (height + lift) * 0.36,
    depth = height * 0.13;
  const outline = () => {
    c.beginPath();
    c.moveTo(x - w, edge);
    c.bezierCurveTo(x - w * 0.68, top + 0.03 * height, x - w * 0.3, top, x, top);
    c.bezierCurveTo(x + w * 0.31, top, x + w * 0.69, top + 0.03 * height, x + w, edge - pt * 2);
    c.bezierCurveTo(x + w * (0.66 + 0.27 * a), base - low * 0.22, x + w * 0.39, base, x, base);
    c.bezierCurveTo(x - w * 0.39, base, x - w * (0.66 + 0.27 * a), base - low * 0.22, x - w, edge);
    c.closePath();
  };
  if (part === "all" || part === "lipLight") {
    glow(c, x, base + 2, 21 + joy * 8, 5.9, "#dd826e", 0.26);
    oval(c, x + 1, base + 4.5, 2.6, 0.86, "#fff9f3");
    if (pt > 0.01) {
      c.save();
      c.globalAlpha *= pt;
      for (let j of [-1, 1]) {
        const t = x + j * 11.9;
        glow(c, t, 499, 4.2, 12, "#c4695a", 0.32);
        c.beginPath();
        c.moveTo(t + 2.4 * j, 488 - 2 * j);
        c.quadraticCurveTo(t - 3.3 * j, 498, t + 2.1 * j, 505);
        line(c, "#9d553e9d", 1.1);
      }
      c.restore();
    }
  }
  if (a > 0.001) {
    c.save();
    outline();
    c.clip();
    if (part === "all" || part === "cavity") {
      c.fillStyle = grad(c, x, top, x, base, "#4a1d22", "#9e4349", "#e77974");
      c.fillRect(x - w - 2, top - 10, w * 2 + 4, height + 18);
    }
    if (part === "all" || part === "tongue") {
      oval(c, x + 1, base + height * 0.03, w * 0.87, height * 0.67, "#d87171");
      oval(c, x, base + height * 0.17, w * 0.95, height * 0.7, "#ed9188");
      glow(c, x + 5, base - height * 0.29, 13, 4, "#ffa591", 0.48);
    }
    if (part === "all" || part === "teeth") {
      let h = height * (0.05 + 0.16 * wide) * (1 - round * 0.9);
      c.save();
      c.globalAlpha *= smooth(0.06, 0.27, a);
      c.beginPath();
      c.moveTo(x - w * 1.1, top - 6);
      c.quadraticCurveTo(x - w, top + h * 0.16, x - w * 0.82, top + h * 0.62);
      c.bezierCurveTo(x - w * 0.5, top + h * 1.1, x + w * 0.56, top + h * 1.13, x + w * 0.83, top + h * 0.52);
      c.lineTo(x + w + 1, top - 9);
      fill(c, grad(c, x, top, x, top + h, "#d7c5ca", "#fff8f6", "#f9f1ef"));
      c.restore();
    }
    c.restore();
  }
  if (part === "all" || part === "mouthline") {
    let ink = grad(c, x - w, 0, x + w, 0, "#391419", "#8e473c", "#c57c6c", "#945446", "#301118");
    c.beginPath();
    c.moveTo(x - w, edge);
    c.bezierCurveTo(x - w * 0.68, top + 0.03 * height, x - w * 0.3, top, x, top);
    c.bezierCurveTo(x + w * 0.31, top, x + w * 0.69, top + 0.03 * height, x + w, edge - pt * 2);
    line(c, ink, 1.23 + 0.35 * a);
    for (let j of [-1, 1])
      oval(c, x + j * (w - 0.88), edge - (j > 0 ? 2 * pt : 0) + 0.15, 1.85, 0.89, "#35141b", -j * 0.34);
    if (a > 0.001) {
      c.save();
      c.globalAlpha *= smooth(0, 0.1, a);
      c.beginPath();
      c.moveTo(x + w, edge - 2 * pt);
      c.bezierCurveTo(x + w * (0.66 + 0.27 * a), base - low * 0.22, x + w * 0.39, base, x, base);
      c.bezierCurveTo(x - w * 0.39, base, x - w * (0.66 + 0.27 * a), base - low * 0.22, x - w, edge);
      line(c, grad(c, x, top, x, base, "#321117", "#662e31", "#ab6359"), 1.24);
      c.restore();
    }
  }
  c.restore();
}
function blush(c, p, j) {
  glow(c, j ? 640 : 476, 453, 56, 27, "#ff5758", 0.31 * p.blush);
}
function draw(c, p, tex, pass = "face") {
  if (pass === "brows") {
    brow(c, p, 0);
    brow(c, p, 1);
    return;
  }
  for (let j of [0, 1]) {
    blush(c, p, j);
    eye(c, p, tex, j);
  }
  mouth(c, p);
}
export { draw };
