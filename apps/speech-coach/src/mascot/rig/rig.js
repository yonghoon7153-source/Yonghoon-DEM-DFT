// A2 원화의 등록 좌표를 보존한다. 물리는 초 단위이며 캔버스 픽셀 수에 의존하지 않는다.
import { paintFace, eye } from "./features.js";
import { geometry, mapper, layout, turnOf, keyedParts } from "./deform.js";
import { TurnHair, trim } from "./turnHair.js";
import { software } from "./software.js";
const clamp = (x, lo = 0, hi = 1) => Math.min(Math.max(lo, x), hi),
  mix = (a, b, t) => a + (b - a) * t;
function smooth(a, b, v) {
  let s = clamp((v - a) / (b - a));
  return s * s * (3 - 2 * s);
}
const el = (w, h) => Object.assign(document.createElement("canvas"), { width: w, height: h });
class Spring {
  constructor(freq, drag) {
    this.k = freq * freq;
    this.c = 2 * drag * freq;
    this.p = 0;
    this.v = 0;
  }
  step(t, h) {
    this.v += ((t - this.p) * this.k - this.v * this.c) * h;
    this.p += this.v * h;
  }
}
// 바람만 따로 적분해 회전 중 감쇠해도 자세에서 오는 탄성과 초기 정렬은 유지한다.
class HairSpring extends Spring {
  constructor(freq, drag) {
    super(freq, drag);
    this.air = new Spring(freq, drag);
  }
}

class Physics {
  constructor() {
    this.a = new HairSpring(11.8, 0.61);
    this.b = new HairSpring(8.95, 0.58);
    this.c = new HairSpring(14.7, 0.6);
    this.d = new HairSpring(20, 0.62);
    this.e = new Spring(9.3, 0.66);
    this.drape = new Spring(12.6, 0.79);
    this.prev = null;
    this.turn = new TurnHair();
  }
  update(p, t, dt) {
    const gain = p.hair,
      drive = 3.8 * p.z + 2.5 * p.x + 2.65 * p.body;
    const velocity = this.prev === null ? 0 : clamp((drive - this.prev) / Math.max(0.002, dt), -660, 660);
    const turn = this.turn;
    const delta = turn.update(p, dt);
    // 회전분만 평형점으로 옮긴 뒤 원화 좌표에서 관성을 한 번만 적용한다.
    // 명찰과 옷자락은 원래 속도를 사용한다.
    const hairVelocity = this.prev === null ? 0
      : clamp((drive - this.prev - delta) / Math.max(0.002, dt), -660, 660);
    this.a.p += trim.mid * delta;
    this.b.p += trim.tip * delta;
    this.c.p += trim.lock * delta;
    this.d.p += trim.fringe * delta;
    this.prev = drive;
    let n = Math.max(1, Math.ceil(dt * 120)),
      h = dt / n,
      air = 3.2 * Math.sin(t * 2.13) + 2.25 * Math.cos(t * 3.51 + 0.4);
    for (let j = 0; j < n; j++) {
      this.a.step(-0.012 * hairVelocity + trim.mid * drive + air, h);
      this.b.step(this.a.p * 1.36 + 0.108 * drive + air * 1.32, h);
      this.c.step(-0.004 * hairVelocity + trim.lock * drive + air * 0.65, h);
      this.d.step(-0.0004 * hairVelocity + trim.fringe * drive + air * 0.15, h);
      this.a.air.step(air, h);
      this.b.air.step(this.a.air.p * 1.36 + air * 1.32, h);
      this.c.air.step(air * 0.65, h);
      this.d.air.step(air * 0.15, h);
      this.e.step(-p.body * 0.65 - 0.013 * velocity, h);
      this.drape.step(-p.body * 0.28 + this.e.p * 0.25 - 0.003 * velocity, h);
    }
    turn.release(
      this.a.p + turn.drift("mid", this.a.air.p),
      this.b.p + turn.drift("tip", this.b.air.p),
      dt,
    );
    return {
      mid: clamp(turn.lastMid * gain, -35, 41),
      tip: clamp(turn.lastTip * gain, -54, 71),
      lock: clamp((this.c.p + turn.lockX + turn.drift("lock", this.c.air.p)) * gain, -24, 24),
      fringe: clamp((this.d.p + turn.fringeX + turn.drift("fringe", this.d.air.p)) * gain, -4.7, 4.7),
      pin: clamp(this.e.p, -8, 8),
      drape: clamp(this.drape.p, -5.5, 5.5),
      wind: (air + turn.drift("wind", air)) * gain * 0.3,
      sideX: turn.sideX * gain,
      sideY: turn.sideY * gain,
      midY: turn.midY * gain,
      tipY: turn.tipY * gain,
      lockY: turn.lockY * gain,
      fringeY: turn.fringeY * gain,
    };
  }
}

function gpu(cv) {
  const gl = cv.getContext("webgl2", {
    alpha: true,
    premultipliedAlpha: true,
    antialias: false,
    preserveDrawingBuffer: true,
  });
  if (!gl) return null;
  let side = cv.width;
  const prog = gl.createProgram();
  function shader(type, src) {
    let s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s));
    gl.attachShader(prog, s);
  }
  shader(
    gl.VERTEX_SHADER,
    "#version 300 es\nlayout(location=0) in vec2 pt;layout(location=1) in vec2 uv;out vec2 tc;void main(){tc=uv;gl_Position=vec4(pt.x/627.-1.,1.-pt.y/627.,0.,1.);}",
  );
  shader(
    gl.FRAGMENT_SHADER,
    "#version 300 es\nprecision highp float;in vec2 tc;uniform sampler2D art;out vec4 color;void main(){color=texture(art,tc);}",
  );
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(prog));
  gl.useProgram(prog);
  gl.enable(gl.BLEND);
  gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
  const tex = new Map();
  function select(im, dynamic) {
    let unit = tex.get(im);
    if (!unit) {
      unit = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, unit);
      for (const axis of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T])
        gl.texParameteri(gl.TEXTURE_2D, axis, gl.CLAMP_TO_EDGE);
      // Small screens need the same antialiasing on moving lids and collars as on the hair.
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
      gl.generateMipmap(gl.TEXTURE_2D);
      tex.set(im, unit);
    } else {
      gl.bindTexture(gl.TEXTURE_2D, unit);
      if (dynamic) {
        gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, im);
        gl.generateMipmap(gl.TEXTURE_2D);
      }
    }
  }
  return {
    resize(next) {
      side = next;
    },
    begin() {
      // Resizing clears the drawing buffer. Do it in the same frame as the next
      // draw, leaving the current expression visible until then.
      if (side !== cv.width) {
        cv.width = cv.height = side;
        gl.viewport(0, 0, side, side);
      }
      gl.clear(gl.COLOR_BUFFER_BIT);
    },
    draw(g, im, changed) {
      if (!g.va) {
        g.va = gl.createVertexArray();
        gl.bindVertexArray(g.va);
        for (let i of [0, 1]) {
          let b = gl.createBuffer();
          gl.bindBuffer(gl.ARRAY_BUFFER, b);
          if (!i) g.buf = b;
          gl.bufferData(gl.ARRAY_BUFFER, i ? g.uv : g.xy, i ? gl.STATIC_DRAW : gl.DYNAMIC_DRAW);
          gl.enableVertexAttribArray(i);
          gl.vertexAttribPointer(i, 2, gl.FLOAT, false, 0, 0);
        }
        gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
        gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, g.idx, gl.STATIC_DRAW);
      } else gl.bindVertexArray(g.va);
      gl.bindBuffer(gl.ARRAY_BUFFER, g.buf);
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, g.xy);
      select(im, changed);
      gl.drawElements(gl.TRIANGLES, g.idx.length, gl.UNSIGNED_SHORT, 0);
    },
    mode: "WebGL 2",
    dispose() {
      gl.getExtension("WEBGL_lose_context")?.loseContext();
    },
  };
}

function meshesFor() {
  const meshes = {};
  for (const [name, spec] of Object.entries(layout)) meshes[name] = geometry(...spec);
  // 앞머리, 옆머리와 정수리가 공유하는 격자. UV 경계에선 한 삼각형만 그려진다.
  const { x, y, w, h } = meshes.crown;
  for (const k of ["crown", "fringe", "curlL", "curlR"]) {
    const g = meshes[k];
    const indices = [];
    for (let j = 0; j < g.idx.length; j += 6) {
      const i = 2 * g.idx[j], u = g.base[i], v = g.base[i + 1];
      const owner =
        v >= 330 && u >= 400 && u < 570 ? "curlL" :
        v >= 300 && u >= 800 ? "curlR" :
        v >= 260 && u >= 570 && u < 800 && v < 480 ? "fringe" : "crown";
      if (owner === k) indices.push(...g.idx.subarray(j, j + 6));
    }
    for (let i = 0; i < g.base.length; i += 2) {
      g.uv[i] = (g.base[i] - x) / w;
      g.uv[i + 1] = (g.base[i + 1] - y) / h;
    }
    Object.assign(g, { x, y, w, h, idx: new Uint16Array(indices) });
  }
  return meshes;
}
function wardrobeMix(time, before, target, start, duration = 0.42) {
  let q = smooth(0, duration, time - start);
  return before.map((a, i) => mix(a, i === target ? 1 : 0, q));
}

// Every garment uses the exact same gradient stops. If a second change
// interrupts the first, interpolation still partitions opacity at every
// radius. Independently sampled ramps can leave a pale line at the collar.
export function fabricBands(weights) {
  const active = weights.flatMap((w, i) => (Number.isFinite(w) && w > 0 ? [i] : []));
  if (active.length < 2) return [{ index: active[0] ?? 0, stops: [] }];
  const total = active.reduce((n, i) => n + weights[i], 0);
  const radius = 0.242;
  let end = 0;
  const edges = [-radius];
  const knots = new Set([0, 1]);
  for (const i of active.slice(0, -1)) {
    end += weights[i] / total;
    const center = end * (1 + radius * 2) - radius;
    edges.push(center);
    for (let j = -6; j <= 6; j++) {
      const u = center + radius * j / 6;
      if (u > 0 && u < 1) knots.add(u);
    }
  }
  edges.push(1 + radius);
  const xs = [...knots].sort((a, b) => a - b);
  return active.map((index, j) => ({
    index,
    stops: xs.map(u => [u, smooth(u-radius, u+radius, edges[j+1]) - smooth(u-radius, u+radius, edges[j])]),
  }));
}

function engine(canvas, sheet, atlas, names, directions) {
  const backend = gpu(canvas) || software(canvas);
  const parts = atlas.layers;
  function tile(c, k, x = 0, y = 0) {
    const a = parts[k];
    c.drawImage(sheet, a.sx, a.sy, a.w, a.h, a.x - x, a.y - y, a.w, a.h);
  }
  function make(k, keys = []) {
    const [x, y, w, h] = layout[k],
      factor = k === "paint" && backend.mode !== "Canvas 2D" ? 2 : 1,
      c = el(w * factor, h * factor),
      g = c.getContext("2d", { willReadFrequently: backend.mode === "Canvas 2D" });
    for (const t of keys) tile(g, t, x, y);
    return c;
  }
  const meshes = meshesFor(),
    mat = {};
  for (const k of Object.keys(meshes)) {
    if (keyedParts.includes(k) && k !== "templeBack" && k !== "crown") {
      mat[k] = mat.crown;
      continue;
    }
    mat[k] = make(
      k,
      {
        tail: ["pony"],
        rear: [],
        neck: [],
        paint: [],
        lining: [],
        torso: [],
        tag: [],
      }[k] ?? (atlas.ink?.[k] ? [] : [k]),
    );
  }
  // The directional plate is optically registered once. A strand always
  // has one source edge; depth and perspective come from the moving mesh.
  for (const k of Object.keys(atlas.ink ?? {})) {
    const a = atlas.ink[k];
    const c = mat[k].getContext("2d");
    c.clearRect(0,0,c.canvas.width,c.canvas.height);
    c.drawImage(directions,a.sx,a.sy,a.w,a.h,a.x,a.y,a.w,a.h);
  }
  // Reuse only the outermost ink, never a duplicate iris or a cut-out in
  // the lock. The two swatches share the original face sample and grid.
  const tips = [[430, 417, 134, 78], [765, 417, 122, 78]].map(([x, y, w, h]) => {
    const scale = mat.paint.width / layout.paint[2];
    const art = el(w * scale, h * scale);
    const pen = art.getContext("2d", { willReadFrequently: backend.mode === "Canvas 2D" });
    pen.setTransform(scale, 0, 0, scale, -x * scale, -y * scale);
    return { art, pen, mesh: geometry(x, y, w, h, 10) };
  });
  function redrawTips(p) {
    const t = turnOf(p.x);
    for (const [j, { mesh, pen }] of tips.entries()) {
      pen.save();
      pen.clearRect(mesh.x, mesh.y, mesh.w, mesh.h);
      const [x, y] = eye(pen, p, t, j, tile, "lash");
      const mask = pen.createRadialGradient(x, y, 2, x, y, 9);
      mask.addColorStop(0, "rgba(0,0,0,0.48)");
      mask.addColorStop(1, "rgba(0,0,0,0)");
      pen.globalCompositeOperation = "destination-in";
      pen.fillStyle = mask;
      pen.fillRect(mesh.x, mesh.y, mesh.w, mesh.h);
      pen.restore();
    }
  }

  const badge = make("tag", ["badge"]);
  const neck = make("neck", ["neck", "jaw_shadow"]);
  const clothes = names.map((k) => ({
    neck: k === "bolero" ? make("neck", ["bolero_neck", "jaw_shadow"]) : neck,
    lining: make("lining", [k + "_lining"]),
    torso: make("torso", atlas.group["04 " + k]),
    tag: k === "labcoat" ? badge : null,
  }));
  const fields = Object.entries({
    mouth: 0.004,
    form: 0.012,
    smile: 0.012,
    blush: 0.013,
    pout: 0.012,
    sad: 0.012,
    eyeX: 0.012,
    eyeY: 0.016,
    eyeL: 0.004,
    eyeR: 0.004,
    browL: 0.014,
    browR: 0.014,
    round: 0.016,
    x: 0.029,
  });
  const planes = Object.entries(meshes);
  const point = [0, 0];
  let lastFace, lastOverride,
    lastWear = "";
  // A soft material wipe in the same rest coordinates on the lining, collar,
  // skin and ID badge. A fast second choice resumes the visible bands rather
  // than dissolving several necklines or restarting from the previous outfit.
  const band = el(layout.torso[2], layout.torso[3]).getContext("2d");
  function wardrobe(weights) {
    const bands = fabricBands(weights.slice(0, clothes.length));
    for (const k of ["lining", "neck", "torso", "tag"]) {
      const [x,y,w,h] = layout[k];
      const c = mat[k].getContext("2d");
      c.clearRect(0, 0, w, h);
      if (bands.length === 1) {
        const src = clothes[bands[0].index][k];
        if (src) c.drawImage(src, 0, 0);
        continue;
      }
      // Follow the arc from collar to sleeves in shared garment coordinates.
      // A straight wipe cut through the shoulders and a diagonal sweep
      // left a detached corner when switching to a wide sleeve.
      c.globalCompositeOperation = "lighter";
      for (const { index, stops } of bands) {
        const src = clothes[index][k];
        if (src) {
          band.clearRect(0,0,w,h);
          band.drawImage(src,0,0);
          const g = band.createRadialGradient(650-x, 282-y, 437, 650-x, 282-y, 1140);
          for (const [u, alpha] of stops) g.addColorStop(u, "rgba(0,0,0," + alpha + ")");
          band.globalCompositeOperation = "destination-in";
          band.fillStyle = g;
          band.fillRect(0,0,w,h);
          band.globalCompositeOperation = "source-over";
          c.drawImage(band.canvas,0,0,w,h,0,0,w,h);
        }
      }
      c.globalCompositeOperation = "source-over";
    }
  }
  return {
    mode: backend.mode,
    resize: backend.resize,
    dispose() {
      backend.dispose?.();
    },
    render(p, d, weights) {
      // Mouth, brows and eyes share one texture. Drive its clock with the original
      // sample. An eyelid override only repaints the eyes at that same sampled pose.
      const keyPose = p.blinkKey ? { ...p, eyeL: p.blinkKey[0], eyeR: p.blinkKey[1] } : p;
      const refresh = !lastFace || fields.some(([key, threshold]) => Math.abs(keyPose[key] - lastFace[key]) >= threshold);
      if (refresh) lastFace = { ...keyPose };
      const face = refresh || !!p.blinkKey || lastOverride;
      lastOverride = !!p.blinkKey;
      if (face) {
        const [x, y, w, h] = layout.paint,
          c = mat.paint.getContext("2d");
        const density = c.canvas.width / w;
        c.setTransform(density, 0, 0, density, -x*density, -y*density);
        c.clearRect(x, y, w, h);
        const sample = p.blinkKey ? { ...lastFace, eyeL: p.eyeL, eyeR: p.eyeR } : lastFace;
        paintFace(c, sample, turnOf(sample.x), tile);
        redrawTips(sample);
      }
      const key = weights.map((w) => Math.round(w * 1024)).join(),
        changed = key !== lastWear;
      if (changed) {
        wardrobe(weights);
        lastWear = key;
      }
      const fn = mapper(p, d, point);
      backend.begin();
      for (const [k, g] of planes) {
        if (k === "tag" && weights[0] < 0.0001) continue;
        const dynamic =
          (k === "paint" && face) || ((k === "torso" || k === "lining" || k === "tag" || k === "neck") && changed);
        const { xy, base } = g;
        for (let i = 0; i < base.length; i += 2) {
          const at = fn(k, base[i], base[i + 1], i / 2);
          xy[i] = at[0];
          xy[i + 1] = at[1];
        }
        backend.draw(g, mat[k], dynamic);
      }
      for (const { mesh, art } of tips) {
        for (let i = 0; i < mesh.base.length; i += 2) {
          const at = fn("paint", mesh.base[i], mesh.base[i + 1]);
          mesh.xy[i] = at[0];
          mesh.xy[i + 1] = at[1];
        }
        backend.draw(mesh, art, face);
      }
      backend.end?.();
    },
  };
}
export { engine, Physics, wardrobeMix };
