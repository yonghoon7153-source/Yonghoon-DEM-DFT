// WebGL을 사용할 수 없는 웹뷰에서도 같은 삼각형과 UV를 사용한다.
// 매 삼각형에 Canvas.clip()을 적용하면 반투명 경계가 중첩되므로 픽셀 중심이 한 번만 속하도록 채운다.
const DESIGN = 1254;

function premultiplied(im) {
  const c = im.getContext("2d", { willReadFrequently: true });
  const data = c.getImageData(0, 0, im.width, im.height).data;
  for (let i = 0; i < data.length; i += 4) {
    const alpha = data[i + 3];
    if (alpha === 255) continue;
    data[i] = (data[i] * alpha) / 255;
    data[i + 1] = (data[i + 1] * alpha) / 255;
    data[i + 2] = (data[i + 2] * alpha) / 255;
  }
  return data;
}

function composite(out, i, data, j, row, fx, fy) {
  const a00 = (1 - fx) * (1 - fy),
    a01 = fx * (1 - fy),
    a10 = (1 - fx) * fy,
    a11 = fx * fy;
  const k = j + row;
  const opacity = data[j + 3] * a00 + data[j + 7] * a01 + data[k + 3] * a10 + data[k + 7] * a11;
  if (opacity < 0.5) return;
  const behind = 1 - opacity / 255;
  for (let n = 0; n < 3; n++) {
    out[i + n] =
      data[j + n] * a00 +
      data[j + 4 + n] * a01 +
      data[k + n] * a10 +
      data[k + 4 + n] * a11 +
      out[i + n] * behind;
  }
  out[i + 3] = opacity + out[i + 3] * behind;
}

function lineX(y, ax, ay, bx, by) {
  // Within a half-open scan line, horizontal edges have no intersection.
  if (ay > y === by > y) return NaN;
  return ax + (bx - ax) * ((y - ay) / (by - ay));
}

function raster(mesh, tex, frame) {
  const { xy, idx, base, w, h, x, y } = mesh,
    { data, width, height } = frame;
  const r = width / DESIGN;
  for (let t = 0; t < idx.length; t += 3) {
    const a = idx[t] * 2,
      b = idx[t + 1] * 2,
      c = idx[t + 2] * 2;
    const ax = xy[a] * r,
      ay = xy[a + 1] * r,
      bx = xy[b] * r,
      by = xy[b + 1] * r,
      cx = xy[c] * r,
      cy = xy[c + 1] * r;
    const det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay);
    if (det <= 1e-7) continue;
    const u = base[a] - x - 0.5,
      v = base[a + 1] - y - 0.5;
    const bu = base[b] - base[a],
      bv = base[b + 1] - base[a + 1],
      cu = base[c] - base[a],
      cv = base[c + 1] - base[a + 1];
    const ux = (bu * (cy - ay) - cu * (by - ay)) / det,
      uy = (cu * (bx - ax) - bu * (cx - ax)) / det;
    const vx = (bv * (cy - ay) - cv * (by - ay)) / det,
      vy = (cv * (bx - ax) - bv * (cx - ax)) / det;
    const lo = Math.max(0, Math.ceil(Math.min(ay, by, cy) - 0.5)),
      hi = Math.min(height, Math.ceil(Math.max(ay, by, cy) - 0.5));
    for (let py = lo; py < hi; py++) {
      const scan = py + 0.5;
      let left = lineX(scan, ax, ay, bx, by),
        right = lineX(scan, bx, by, cx, cy);
      if (Number.isNaN(left)) left = lineX(scan, cx, cy, ax, ay);
      else if (Number.isNaN(right)) right = lineX(scan, cx, cy, ax, ay);
      const first = Math.max(0, Math.ceil(Math.min(left, right) - 0.5)),
        last = Math.min(width, Math.ceil(Math.max(left, right) - 0.5));
      let ix = u + (first + 0.5 - ax) * ux + (scan - ay) * uy,
        iy = v + (first + 0.5 - ax) * vx + (scan - ay) * vy;
      for (let px = first; px < last; px++, ix += ux, iy += vx) {
        const sx = Math.max(0, Math.min(w - 1.001, ix)),
          sy = Math.max(0, Math.min(h - 1.001, iy));
        const iu = sx | 0,
          iv = sy | 0;
        composite(data, (py * width + px) * 4, tex, (iv * w + iu) * 4, 4 * w, sx - iu, sy - iv);
      }
    }
  }
}
export function software(canvas) {
  const c = canvas.getContext("2d");
  const textures = new Map(),
    frame = c.createImageData(canvas.width, canvas.height);
  return {
    mode: "Canvas 2D",
    begin() {
      frame.data.fill(0);
    },
    draw(g, im, dirty, next, amount) {
      if (dirty || !textures.has(im)) textures.set(im, premultiplied(im));
      const a = textures.get(im);
      if (!next) return raster(g, a, frame);
      if (!textures.has(next)) textures.set(next, premultiplied(next));
      const b = textures.get(next);
      // Reuse a single premultiplied surface per active plane for the mobile fallback.
      const mix = (g.interpolated ??= new Uint8ClampedArray(a.length));
      const weight = Math.round(amount * 256);
      if (g.source !== im || g.weight !== weight) {
        for (let i = 0; i < a.length; i++) mix[i] = (a[i] * (256 - weight) + b[i] * weight + 128) >> 8;
        g.source = im;
        g.weight = weight;
      }
      raster(g, mix, frame);
    },
    end() {
      const b = frame.data;
      for (let i = 0; i < b.length; i += 4) {
        const alpha = b[i + 3];
        if (!alpha || alpha === 255) continue;
        b[i] = (b[i] * 255) / alpha;
        b[i + 1] = (b[i + 1] * 255) / alpha;
        b[i + 2] = (b[i + 2] * 255) / alpha;
      }
      c.putImageData(frame, 0, 0);
    },
    dispose() {
      textures.clear();
    },
  };
}
