// 의존성 없이 배포 경로·파일 크기·알파 헤더·좌표를 점검한다. 실제 디코딩은 브라우저 테스트에서 한다.
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";
import { join } from "node:path";
import { layout } from "../src/mascot/rig/deform.js";

const dir = process.argv[2] ?? "public/mascot";
const rig = "src/mascot/rig";
const read = (file) => JSON.parse(readFileSync(file, "utf8"));
const { layers, group, N } = read(join(rig, "atlas.json"));
const { style } = read(join(rig, "presets.json"));
const outfits = ["labcoat", "blouse", "cardigan"];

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
const plane = { pony: "tail", occiput: "rear", badge: "tag", jaw_shadow: "neck" };
for (const k of outfits) {
  plane[k + "_lining"] = "lining";
  for (const part of group["04 " + k]) plane[part] = "torso";
}
assert.equal(entries.length, 35);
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
assert.equal(Object.keys(style).length, 8);
const posters = [...Object.keys(style), "nod", "thinking", "surprised", "question", "professor", "encourage", "sleepy"];
for (const outfit of outfits) {
  assert.ok(group["04 " + outfit]?.length && layers[outfit + "_lining"], outfit);
  for (const pose of posters) {
    const src = join(dir, "yongsuni_" + outfit + "_" + pose + ".webp");
    assert.deepEqual(transparentWebP(src), [480, 480], src);
  }
}
const index = read("public/events/index.json");
for (const file of index.files) {
  const { stage } = read(join("public/events", file));
  for (const bg of stage?.scenes ?? []) assert.ok(existsSync(join("public/scenes", bg)), bg);
}
console.log("A2 파츠 35개, 투명 컷 45개, 이벤트 경로 " + index.files.length + "개 정상");
