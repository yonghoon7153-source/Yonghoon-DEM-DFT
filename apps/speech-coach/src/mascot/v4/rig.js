// 용순이 V4 리그에서 앱 재생에 필요한 변형·관성·렌더링만 가져왔다.
// 원화 좌표는 1024 사각형이다. 화면 크기가 달라도 물리와 표정은 같은 좌표계를 쓴다.
import { draw as paintFace } from "./features.js";
const clamp = (x, lo = 0, hi = 1) => Math.min(Math.max(lo, x), hi),
  mix = (a, b, t) => a + (b - a) * t;
function smooth(a, b, v) {
  let s = clamp((v - a) / (b - a));
  return s * s * (3 - 2 * s);
}
const deg = Math.PI / 180,
  el = (n, w, h) => Object.assign(document.createElement(n), { width: w, height: h });
const zero = { mid: 0, tip: 0, lock: 0, fringe: 0, pin: 0, wind: 0 };
function mapper(p, d = zero) {
  const b = p.breath - 0.5,
    a = (p.z * 0.815 + p.body * 0.235) * deg,
    co = Math.cos(a),
    si = Math.sin(a),
    yaw = p.x / 24,
    pitch = p.y / 16,
    lean = p.body * 0.45 * deg,
    sway = lean * 430,
    lift = -b * 10,
    center = 557,
    pivot = 490,
    mx = yaw * 8 + sway,
    my = lift - pitch * 8,
    jaw = p.mouth * 3.6;
  return (name, x, y) => {
    const u = x - center,
      v = y - pivot,
      U = Math.abs(u);
    let dx = 0,
      dy = 0;
    if (
      name === "torso" ||
      name === "trunk" ||
      name === "neck" ||
      name === "lining" ||
      name === "tag" ||
      name === "shadow"
    ) {
      const collar = smooth(660, 508, y),
        shoulder = smooth(1006, 709, y),
        rib = smooth(1024, 785, y) * smooth(526, 719, y);
      let l = lean * (1024 - y) + u * b * 0.025 * rib;
      let h = shoulder * (lift + lean * u * 0.87) - pitch * collar * 7;
      if (name === "neck" || name === "shadow") {
        l += collar * (yaw * 17 - 40 * si) + smooth(617, 526, y) * (-2.8 * si + 5.5 * yaw);
        h += collar * 5 * si;
        if (name === "shadow") h += collar * (jaw - 6 * pitch);
      } else {
        l += collar * (yaw * 10 - 28 * si);
        let follow = 1 - smooth(49, 122, U);
        let swing = d.pin * follow;
        l += swing * smooth(735, 915, y);
        l += smooth(780, 1024, y) * smooth(181, 296, U) * (0.27 * p.body + 3 * b);
        if (name === "tag") {
          let k = smooth(915, 1011, y);
          l += k * d.pin * 0.34;
          h += 0.004 * d.pin * u * k;
        }
      }
      return [x + l, y + h];
    }
    if (name === "tail") {
      // A tied root, then two progressively slower segments. The release at the tip follows gravity.
      const mid = smooth(255, 673, y),
        fall = smooth(535, 948, y),
        v0 = smooth(280, 831, y);
      let turn = a * (1 - 0.945 * v0);
      let ct = Math.cos(turn),
        st = Math.sin(turn);
      const move = d.mid * mid * (1 - 0.81 * fall) + d.tip * fall;
      const up = move * (0.08 + 0.065 * Math.sin(y * 0.0081)) + fall * (4 * b - Math.abs(move) * 0.105);
      let X = center + mx + u * ct - v * st + move + 2.4 * Math.sin(y * 0.0127) * fall * d.wind - yaw * 5 * mid,
        Y = pivot + my + u * st + v * ct + up;
      // Soft edge limit only affects far strands at combined maximum lean and wind.
      if (X < 89) X = 89 + 0.46 * (X - 89) + 22.68 * Math.tanh((X - 89) / 42);
      if (Y > 947) Y = 947 + 0.46 * (Y - 947) + 21.6 * Math.tanh((Y - 947) / 40);
      return [X, Y];
    }
    // Cylindrical facial plane. Nose, cheeks and far eyelid have individual depth.
    const side = clamp(u / 177, -1, 1),
      oval = Math.max(0, 1 - side * side);
    const mid = smooth(166, 344, y),
      edge = smooth(292, 465, y),
      tip = smooth(425, 562, y);
    const plane = mid * (9 + 21 * oval) + tip * (6 + 4 * oval);
    const squeeze = -u * yaw * yaw * (0.043 * mid);
    let off = yaw * plane + squeeze;
    let ry = -pitch * mid * (10 + 8 * oval) + tip * (jaw - pitch * 3);

    if (name === "face" || name === "paint" || name === "brows" || name === "nose") {
      dx = off + (name === "nose" ? 5 * yaw : 0);
      dy = ry + (name === "nose" ? -pitch * 1.8 : 0);
      const puff = smooth(390, 452, y) * smooth(519, 469, y) * smooth(70, 117, U) * p.pout;
      dx += puff * side * 6;
      dy += puff * 1.3;
    } else if (name === "ears") {
      dx = mid * (-yaw * 2.2 - u * 0.017 * yaw * yaw);
      dy = pitch * 4.2 * edge;
    } else if (name === "rear") {
      dx = mid * (yaw * 2.6 - u * 0.017 * yaw * yaw);
      dy = pitch * edge;
    } else if (name === "curlL" || name === "curlR") {
      const sign = name === "curlR" ? 1 : -1,
        k = smooth(454, 649, y);
      dx =
        mix(yaw * (6.9 + 3.35 * oval) - u * 0.013 * yaw * yaw, yaw * 2, k) +
        k * (d.lock * (1 + 0.09 * sign) + d.tip * sign * 0.095 + 11.3 * si);
      dy = -5.4 * pitch * edge + k * (d.lock * sign * 0.18 + 0.6 * d.wind * sign);
    } else {
      // Overlapping roots, more depth and air movement toward the ends.
      const k = smooth(244, 409, y),
        c = smooth(161, 52, U);
      let inertia = d.fringe * k * (0.4 + c * 0.63);
      dx = yaw * (2.6 * mid + k * (5.8 + 17 * c)) - u * 0.019 * yaw * yaw * mid + inertia;
      let hold = smooth(157, 112, U);
      dx = mix(mid * (yaw * 2.6 - u * 0.017 * yaw * yaw), dx, hold);
      dy = mix(pitch * edge, -pitch * k * (5 + 9 * c) + 0.084 * inertia * side, hold);
      if (name === "fringeL" || name === "fringeR") {
        let sign = name === "fringeR" ? 1 : -1;
        dx += smooth(396, 473, y) * (d.lock * 0.072 + sign * d.fringe * 0.055);
      }
    }
    return [center + mx + (u + dx) * co - (v + dy) * si, pivot + my + (u + dx) * si + (v + dy) * co];
  };
}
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
      drive = 3.8 * p.z + 0.97 * p.x + 2.65 * p.body;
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

function geometry(x, y, w, h, dx) {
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
function gpu(cv) {
  const gl = cv.getContext("webgl2", {
    alpha: true,
    premultipliedAlpha: true,
    antialias: false,
    preserveDrawingBuffer: true,
  });
  if (!gl) return null;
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
    // styles.css의 정적 컷과 동일한 표시 비율. 원화·표정·물리 좌표는 그대로 둔다.
    `#version 300 es
    layout(location=0) in vec2 pt;
    layout(location=1) in vec2 uv;
    out vec2 tc;
    void main(){
      tc=uv;
      vec2 anchor=vec2(.54,1.);
      vec2 p=pt/1024.-anchor;
      float angle=radians(11.);
      float w=1.+p.y*.81*sin(angle);
      vec2 xy=anchor*w+p*vec2(.90,.81*cos(angle));
      gl_Position=vec4(2.*xy.x-w,w-2.*xy.y,0.,w);
    }`,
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
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
      tex.set(im, unit);
    } else {
      gl.bindTexture(gl.TEXTURE_2D, unit);
      if (dynamic) gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, im);
    }
  }
  return {
    begin() {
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
// WebGL can be unavailable in a slide-host webview. A constrained articulated fallback
// preserves contours. It drops the grid curvature, never stretches the portrait in strips.
function flat(cv) {
  const c = cv.getContext("2d"),
    res = cv.width / 1024;
  return {
    mode: "Canvas 2D",
    begin() {
      c.setTransform(res, 0, 0, res, 0, 0);
      c.clearRect(0, 0, 1024, 1024);
    },
    draw(g, im, dirty, fn, key) {
      const cloth = ["torso", "lining", "neck", "shadow", "tag"].includes(key),
        id = cloth ? "torso" : key === "tail" ? "tail" : key.startsWith("curl") ? key : "face";
      const center = key === "curlL" ? 422 : key === "curlR" ? 688 : 557;
      let y = cloth ? 715 : id === "tail" ? 150 : id.startsWith("curl") ? 455 : 367;
      let [x0, y0] = fn(id, center, y),
        [x1, y1] = fn(id, center - 110, y),
        [x2, y2] = fn(id, center + 110, y);
      let a = (x2 - x1) / 220,
        b = (y2 - y1) / 220,
        r = -b,
        d = a;
      if (cloth) {
        a = 1;
        b = 0;
        r = (557 - x0) / (1024 - y);
        d = 1;
      }
      if (id === "tail" || id.startsWith("curl")) {
        let bottom = id === "tail" ? 865 : 626,
          xt = id === "tail" ? 212 : center,
          ref = fn(key, xt, bottom);
        r = clamp((ref[0] - x0 - (xt - center) * a) / (bottom - y), -0.39, 0.39);
        d = clamp((ref[1] - y0 - (xt - center) * b) / (bottom - y), 0.93, 1.06);
      }
      c.setTransform(
        a * res,
        b * res,
        r * res,
        d * res,
        (x0 - center * a - y * r) * res,
        (y0 - center * b - y * d) * res,
      );
      c.drawImage(im, g.x, g.y, g.w, g.h);
    },
  };
}

const layout = {
  tail: [80, 40, 564, 936, 18],
  lining: [432, 544, 256, 120, 14],
  trunk: [364, 604, 406, 420, 16],
  neck: [432, 472, 264, 310, 13],
  shadow: [482, 480, 154, 142, 13],
  torso: [176, 552, 744, 472, 17],
  tag: [496, 898, 128, 120, 12],
  rear: [334, 112, 430, 388, 14],
  ears: [378, 392, 352, 104, 10],
  face: [400, 176, 312, 400, 9],
  rim: [400, 176, 316, 314, 10],
  nose: [526, 424, 64, 64, 8],
  paint: [406, 282, 304, 274, 8],
  curlL: [376, 400, 110, 264, 10],
  curlR: [624, 396, 116, 270, 10],
  fringeL: [356, 136, 210, 354, 11],
  fringeR: [534, 136, 236, 354, 11],
  fringeC: [414, 136, 286, 318, 10],
  brows: [408, 282, 308, 110, 9],
};
function meshesFor() {
  const meshes = {};
  for (const [name, spec] of Object.entries(layout)) meshes[name] = geometry(...spec);
  return meshes;
}
function wardrobeMix(time, before, target, start, duration = 0.42) {
  let q = smooth(0, duration, time - start);
  return before.map((a, i) => mix(a, i === target ? 1 : 0, q));
}
function engine(canvas, sheet, atlas, names) {
  const img = { data: atlas.layers };
  function tile(key) {
    const a = img.data[key],
      c = el("canvas", a.w, a.h);
    c.getContext("2d").drawImage(sheet, a.sx, a.sy, a.w, a.h, 0, 0, a.w, a.h);
    return c;
  }
  img.irisL = tile("irisL");
  img.irisR = tile("irisR");
  const backend = gpu(canvas) || flat(canvas);
  function make(name, keys = []) {
    let [x, y, w, h] = layout[name],
      a = el("canvas", w, h),
      g = a.getContext("2d");
    for (let k of keys) {
      let r = img.data[k];
      g.drawImage(sheet, r.sx, r.sy, r.w, r.h, r.x - x, r.y - y, r.w, r.h);
    }
    return a;
  }
  const mat = {
    tail: make("tail", ["pony"]),
    trunk: make("trunk", ["trunk"]),
    neck: make("neck", ["neck"]),
    shadow: make("shadow", ["jaw_shadow"]),
    lining: make("lining"),
    torso: make("torso"),
    tag: make("tag"),
    rear: make("rear", ["occiput"]),
    ears: make("ears", ["earL", "earR"]),
    face: make("face", ["face", "cheeks"]),
    rim: make("rim", ["bangs_shadow"]),
    nose: make("nose", ["nose"]),
    paint: make("paint"),
    brows: make("brows"),
  };
  for (let k of ["fringeL", "fringeR", "fringeC", "curlL", "curlR"]) mat[k] = make(k, [k]);
  const clothes = names.map((k) => ({
    lining: make("lining", [k + "_lining"]),
    torso: make("torso", [...atlas.group["04 " + k].filter((a) => a !== "badge")]),
  }));
  // The chest is placed behind the common neck plate, never in front of a collar cut.
  const badge = make("tag", ["badge"]);
  const meshes = meshesFor();
  // 얼굴과 눈썹을 따로 갱신한다. 직전 업로드와 비교해 소수점 아래의 흔들림이
  // 누적되면 다시 그리되 미세한 호흡만으로 매 프레임 텍스처를 전송하지 않는다.
  const faceFields = Object.entries({
    mouth: .005, form: .016, smile: .015, blush: .01, pout: .01, sad: .01,
    eyeX: .015, eyeY: .02, eyeL: .005, eyeR: .005, x: 1.4, y: 1.4,
  });
  const browFields = Object.entries({ browL: .018, browR: .018, sad: .01, pout: .016 });
  function dirty(fields, last, p) {
    if (!last) return true;
    for (const [key, tolerance] of fields) {
      if (Math.abs(last[key] - p[key]) >= tolerance) return true;
    }
    return false;
  }
  let lastFace, lastBrows, lastWear = "";
  function redraw(key, p) {
    let c = mat[key].getContext("2d"),
      [x, y, w, h] = layout[key];
    c.setTransform(1, 0, 0, 1, -x, -y);
    c.clearRect(x, y, w, h);
    paintFace(c, p, img, key);
  }
  function wardrobe(weights) {
    for (let k of ["lining", "torso", "tag"]) {
      let c = mat[k].getContext("2d");
      c.clearRect(0, 0, c.canvas.width, c.canvas.height);
      // Complementary premultiplied weights, including coverage. No "see through" opaque cloth.
      c.globalCompositeOperation = "lighter";
      for (let i = 0; i < (k === "tag" ? 1 : 3); i++)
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
    dispose() {
      backend.dispose?.();
    },
    render(p, d, weights) {
      const face = dirty(faceFields, lastFace, p);
      const brows = dirty(browFields, lastBrows, p);
      if (face) {
        redraw("paint", p);
        lastFace = p;
      }
      if (brows) {
        redraw("brows", p);
        lastBrows = p;
      }
      const key = weights.map((w) => Math.round(w * 1024)).join(","),
        different = key !== lastWear;
      if (different) {
        wardrobe(weights);
        lastWear = key;
      }
      const fn = mapper(p, d);
      backend.begin();
      for (const [k, g] of Object.entries(meshes)) {
        let im = mat[k],
          dynamic = (k === "paint" && face) || (k === "brows" && brows);
        if (k === "torso" || k === "lining" || k === "tag") {
          dynamic = different;
        }
        const { xy, base } = g;
        if (backend.mode === "WebGL 2")
          for (let i = 0; i < base.length; i += 2) {
            let pt = fn(k, base[i], base[i + 1]);
            xy[i] = pt[0];
            xy[i + 1] = pt[1];
          }
        if (k === "tag" && weights[0] < 0.0001) continue;
        backend.draw(g, im, dynamic, fn, k);
      }
    },
  };
}
export { engine, Physics, wardrobeMix };
