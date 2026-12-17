// A2 원화의 등록 좌표를 보존한다. 물리는 초 단위이며 캔버스 픽셀 수에 의존하지 않는다.
import { paintFace } from "./features.js";
import { geometry, mapper, layout, turnOf, keyedParts, keyWeights } from "./deform.js";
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
class Physics {
  constructor() {
    this.a = new Spring(11.8, 0.61);
    this.b = new Spring(8.95, 0.58);
    this.c = new Spring(14.7, 0.6);
    this.d = new Spring(20, 0.62);
    this.e = new Spring(9.3, 0.66);
    this.prev = null;
  }
  update(p, t, dt) {
    const gain = p.hair,
      drive = 3.8 * p.z + 2.5 * p.x + 2.65 * p.body;
    const velocity = this.prev === null ? 0 : clamp((drive - this.prev) / Math.max(0.002, dt), -660, 660);
    this.prev = drive;
    let n = Math.max(1, Math.ceil(dt * 120)),
      h = dt / n,
      air = 3.2 * Math.sin(t * 2.13) + 2.25 * Math.cos(t * 3.51 + 0.4);
    for (let j = 0; j < n; j++) {
      this.a.step(-0.012 * velocity + 0.296 * drive + air, h);
      this.b.step(this.a.p * 1.36 + 0.108 * drive + air * 1.32, h);
      this.c.step(-0.004 * velocity + 0.237 * drive + air * 0.65, h);
      this.d.step(-0.0004 * velocity + 0.035 * drive + air * 0.15, h);
      this.e.step(-p.body * 0.65 - 0.013 * velocity, h);
    }
    return {
      mid: clamp(this.a.p * gain, -35, 41),
      tip: clamp(this.b.p * gain, -54, 71),
      lock: clamp(this.c.p * gain, -24, 24),
      fringe: clamp(this.d.p * gain, -4.7, 4.7),
      pin: clamp(this.e.p, -8, 8),
      wind: air * gain * 0.3,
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
    "#version 300 es\nprecision highp float;in vec2 tc;uniform sampler2D art, adjacent;uniform float weight;out vec4 color;void main(){color=texture(art,tc);if(weight>0.0)color=mix(color,texture(adjacent,tc),weight);}",
  );
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(prog));
  gl.useProgram(prog);
  const weight = gl.getUniformLocation(prog, "weight");
  gl.uniform1i(gl.getUniformLocation(prog, "adjacent"), 1);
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
    draw(g, im, changed, next, amount = 0) {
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
      // Both samples are in the same UV space. Blend premultiplied ink,
      // then composite the plane once, including at opaque overlaps.
      if (next || !tex.size) {
        gl.activeTexture(gl.TEXTURE1);
        select(next || im, false);
        gl.activeTexture(gl.TEXTURE0);
      }
      gl.uniform1f(weight, amount);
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
  return meshes;
}
function wardrobeMix(time, before, target, start, duration = 0.42) {
  let q = smooth(0, duration, time - start);
  return before.map((a, i) => mix(a, i === target ? 1 : 0, q));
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
      c = el(w, h),
      g = c.getContext("2d", { willReadFrequently: backend.mode === "Canvas 2D" });
    for (const t of keys) tile(g, t, x, y);
    return c;
  }
  const meshes = meshesFor(),
    mat = {};
  for (const k of Object.keys(meshes))
    mat[k] = make(
      k,
      {
        tail: ["pony"],
        rear: ["occiput"],
        neck: ["neck", "jaw_shadow"],
        paint: [],
        lining: [],
        torso: [],
        tag: [],
      }[k] ?? [k],
    );
  // Directional ink is packed separately so every original side texel stays intact.
  const angles = {};
  if (directions) {
    for (const k of keyedParts) {
      angles[k] = ["front", "mid"].map((name) => {
        const src = atlas.directions[name][k] || atlas.directions.front[k];
        const view = make(k);
        if (src) {
          const { sx, sy, w, h, x, y } = src;
          view.getContext("2d").drawImage(directions, sx, sy, w, h, x, y, w, h);
        }
        return view;
      });
      angles[k].push(mat[k]);
    }
  }
  const badge = make("tag", ["badge"]);
  const clothes = names.map((k) => ({
    lining: make("lining", [k + "_lining"]),
    torso: make("torso", atlas.group["04 " + k]),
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
  let lastFace,
    lastWear = "";
  function wardrobe(weights) {
    for (let k of ["lining", "torso", "tag"]) {
      const c = mat[k].getContext("2d");
      c.clearRect(0, 0, c.canvas.width, c.canvas.height);
      // Premultiplied weighted sum. An interrupted change does not expose the background.
      c.globalCompositeOperation = "lighter";
      for (let i = 0; i < (k === "tag" ? 1 : names.length); i++)
        if (weights[i] > 0.0001) {
          c.globalAlpha = weights[i];
          c.drawImage(k === "tag" ? badge : clothes[i][k], 0, 0);
        }
      c.globalAlpha = 1;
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
      const face =
        !lastFace || fields.some(([key, threshold]) => Math.abs(p[key] - lastFace[key]) >= threshold);
      if (face) {
        const [x, y, w, h] = layout.paint,
          c = mat.paint.getContext("2d");
        c.setTransform(1, 0, 0, 1, -x, -y);
        c.clearRect(x, y, w, h);
        paintFace(c, p, turnOf(p.x), tile);
        lastFace = { ...p };
      }
      const key = weights.map((w) => Math.round(w * 1024)).join(),
        changed = key !== lastWear;
      if (changed) {
        wardrobe(weights);
        lastWear = key;
      }
      const fn = mapper(p, d, point);
      const [front, , side] = keyWeights(turnOf(p.x));
      const source = side ? 1 : 0;
      const amount = side || 1 - front;
      backend.begin();
      for (const [k, g] of planes) {
        if (k === "tag" && weights[0] < 0.0001) continue;
        const dynamic =
          (k === "paint" && face) || ((k === "torso" || k === "lining" || k === "tag") && changed);
        const { xy, base } = g;
        for (let i = 0; i < base.length; i += 2) {
          const at = fn(k, base[i], base[i + 1], i / 2);
          xy[i] = at[0];
          xy[i + 1] = at[1];
        }
        const inks = angles[k];
        if (!inks) backend.draw(g, mat[k], dynamic);
        else if (amount === 1) backend.draw(g, inks[source + 1], false);
        else if (amount === 0) backend.draw(g, inks[source], false);
        else backend.draw(g, inks[source], false, inks[source + 1], amount);
      }
      backend.end?.();
    },
  };
}
export { engine, Physics, wardrobeMix };
