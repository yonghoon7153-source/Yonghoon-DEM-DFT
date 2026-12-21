// 의존성 없이 배포 경로·파일 크기·알파 헤더·좌표를 점검한다. 실제 디코딩은 브라우저 테스트에서 한다.
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";
import { join } from "node:path";
import { layout } from "../src/mascot/rig/deform.js";

const dir = process.argv[2] ?? "public/mascot";
const rig = "src/mascot/rig";
const read = (file) => JSON.parse(readFileSync(file, "utf8"));
const { layers, group, N, ink } = read(join(rig, "atlas.json"));
const { style } = read(join(rig, "presets.json"));
const outfits = ["labcoat", "blouse", "cardigan", "jacket", "bolero"];

function transparentWebP(path) {
  const buf = readFileSync(path);
  assert.equal(buf.toString("ascii", 0, 4), "RIFF", path);
  assert.equal(buf.readUInt32LE(4) + 8, buf.length, path);
  assert.equal(buf.toString("ascii", 8, 12), "WEBP", path);
  if (buf.toString("ascii", 12, 16) === "VP8L") {
    assert.equal(buf[20], 0x2f, path);
    const bits = buf.readUInt32LE(21);
    assert.ok(bits & (1 << 28), path);
    return [(bits & 16383) + 1, ((bits >>> 14) & 16383) + 1];
  }
  assert.equal(buf.toString("ascii", 12, 16), "VP8X", path);
  assert.ok(buf[20] & 0x10, path);
  return [buf.readUIntLE(24, 3) + 1, buf.readUIntLE(27, 3) + 1];
}

const [width, height] = transparentWebP(join(rig, "texture.webp"));
const entries = Object.entries(layers);
const plane = { pony: "tail", occiput: "rear", badge: "tag", jaw_shadow: "neck", bolero_neck: "neck" };
for (const k of outfits) {
  plane[k + "_lining"] = "lining";
  for (const part of group["04 " + k]) plane[part] = "torso";
}
assert.equal(entries.length, 22);
assert.equal(N, 1254);
assert.deepEqual(Object.values(group).flat().sort(), Object.keys(layers).sort());
for (const [i, [key, a]] of entries.entries()) {
  assert.ok(a.w > 0 && a.h > 0 && Math.min(a.x, a.y, a.sx, a.sy) >= 0, key);
  assert.ok(a.sx + a.w <= width && a.sy + a.h <= height && a.x + a.w <= N && a.y + a.h <= N, key);
  const [x,y,w,h] = layout[plane[key] ?? key] ?? layout.paint;
  assert.ok(a.x >= x && a.y >= y && a.x+a.w <= x+w && a.y+a.h <= y+h, key + " 메시 경계");
  for (const [other, b] of entries.slice(i + 1)) {
    assert.ok(a.sx + a.w <= b.sx || b.sx + b.w <= a.sx || a.sy + a.h <= b.sy || b.sy + b.h <= a.sy, key + "/" + other);
  }
}
// A single connected drawing is registered against each rest pose.
const [aw, ah] = transparentWebP(join(rig, "angles.webp"));
assert.deepEqual(Object.keys(ink).sort(), ["crown","rear","earL","earR","templeBack"].sort());
const occupied = [];
for (const [part, cell] of Object.entries(ink)) {
  const { x, y, w, h, sx, sy } = cell;
  const [, , meshW, meshH] = layout[part];
  assert.deepEqual([x,y,w,h], [0,0,meshW,meshH], part);
  assert.ok(sx >= 0 && sy >= 0 && sx + w <= aw && sy + h <= ah, part);
  for (const b of occupied) {
    assert.ok(sx + w <= b.sx || b.sx + b.w <= sx || sy + h <= b.sy || b.sy + b.h <= sy, part);
  }
  occupied.push(cell);
}
assert.equal(Object.keys(style).length, 8);
const posters = [...Object.keys(style), "proud", "nod", "thinking", "surprised", "question", "professor", "encourage", "sleepy"];
for (const outfit of outfits) {
  assert.ok(group["04 " + outfit]?.length && layers[outfit + "_lining"], outfit);
  for (const pose of posters) {
    const src = join(dir, "yongsuni_" + outfit + "_" + pose + ".webp");
    assert.deepEqual(transparentWebP(src), [480, 480], src);
  }
}
const index = read("public/events/index.json");
const items = [...index.files.map(file => read(join("public/events", file))), ...read(join("public/events",index.collection))];
const media = new Set();
for (const {stage, film} of items) {
  for (const bg of stage?.scenes ?? []) assert.ok(existsSync(join("public/scenes", bg)));
  assert.match(film.cover, /^m[a-f0-9]{14}\.webp$/);
  assert.equal(film.clip,film.cover.slice(0,-5)+".mp4");
  const bytes = readFileSync(join("public/scenes",film.clip));
  // Match memoryMedia.ts. Catch a regular MP4 renamed as a streaming clip.
  let offset = 0;
  const boxes = [];
  while (offset < bytes.length) {
    const size = bytes.readUInt32BE(offset);
    assert.ok(size >= 8 && offset + size <= bytes.length, "truncated or invalid MP4 box");
    boxes.push(bytes.toString("ascii", offset+4, offset+8));
    offset += size;
  }
  assert.equal(boxes[0], "ftyp");
  assert.ok(boxes.indexOf("moov") > 0 && boxes.indexOf("moov") < boxes.indexOf("moof"));
  assert.equal(boxes.filter(t => t === "moof").length, boxes.filter(t => t === "mdat").length);
  const config = bytes.indexOf("avcC");
  assert.ok(config > 0);
  assert.equal(bytes.toString("hex",config+5,config+8), "42c01f");
  assert.ok(!bytes.subarray(0,bytes.indexOf("moof")-4).includes("soun"), "silent by design");
  assert.equal(readFileSync(join("public/scenes",film.cover)).toString("ascii",8,12), "WEBP");
  media.add(film.clip);
}
assert.equal(media.size,items.length);
console.log("리그 시트 " + (entries.length+occupied.length) + "개, 투명 컷 " +
  outfits.length * posters.length + "개, 영상과 표지 " + items.length + "쌍 정상");
