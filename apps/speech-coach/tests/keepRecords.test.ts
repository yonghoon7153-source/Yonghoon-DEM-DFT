// 기록 지키기 — 지우지 말라는 부탁은 저장할 때만, 화면의 말은 브라우저의 답보다 앞서지 않게, 내보내기는 아이폰 앱에서도 갇히지 않게.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { askToKeep, BACKUP, dueToAsk, installGuide, isApp, isKept, keepAfterSave, keepText, saveBackup } from "../src/lib/keepRecords.ts";
import { load, type AppData } from "../src/lib/store.ts";

const IPHONE = { userAgent: "Mozilla/5.0 (iPhone; CPU iPhone OS 26_1 like Mac OS X) AppleWebKit/605.1.15 Version/26.1 Mobile/15E148 Safari/604.1", maxTouchPoints: 5 };
const GALAXY = { userAgent: "Mozilla/5.0 (Linux; Android 16; SM-S938N) AppleWebKit/537.36 Chrome/143.0.0.0 Mobile Safari/537.36", maxTouchPoints: 5 };
const WINDOWS = { userAgent: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/143.0.0.0 Safari/537.36", maxTouchPoints: 10 };
const TODAY = "2026-12-22";

/** update 를 부르면 그대로 반영되는 저장소 */
const box = (data: AppData = load()) => {
  const it = { data, changes: 0, update: (change: (d: AppData) => AppData) => { it.data = change(it.data); it.changes++; } };
  return it;
};

test("부탁은 처음 · 홈 화면 앱으로 처음 저장할 때 · 일주일 뒤에만 한다", () => {
  assert.equal(dueToAsk(undefined, TODAY, false), true);
  const no = { at: "2026-12-20", kept: false, app: false };
  assert.equal(dueToAsk(no, TODAY, false), false, "거절된 지 이틀 만에 다시 묻지 않는다");
  assert.equal(dueToAsk(no, TODAY, true), true, "홈 화면 앱은 새로 정하므로 다시 묻는다");
  assert.equal(dueToAsk({ ...no, app: true }, TODAY, true), false);
  assert.equal(dueToAsk({ ...no, at: "2026-12-16" }, TODAY, false), false, "6일째");
  assert.equal(dueToAsk({ ...no, at: "2026-12-15" }, TODAY, false), true, "7일째");
  assert.equal(dueToAsk({ at: "2026-01-01", kept: true, app: false }, TODAY, true), false, "지켜 주기로 했으면 묻지 않는다");
});

test("브라우저가 '네'라고 답했을 때만 지킨다고 본다", async () => {
  const says = (answer: unknown) => ({ persist: async () => answer as boolean, persisted: async () => answer as boolean });
  for (const read of [askToKeep, isKept]) {
    assert.equal(await read(says(true)), true);
    assert.equal(await read(says(false)), false);
    assert.equal(await read(says(undefined)), false);
    assert.equal(await read({}), false, "기능이 없는 브라우저");
    assert.equal(await read(undefined), false);
    assert.equal(await read({ persist: () => { throw TypeError("막힌 창"); }, persisted: () => { throw TypeError("막힌 창"); } }), false);
    assert.equal(await read({ persist: () => Promise.reject(TypeError()), persisted: () => Promise.reject(TypeError()) }), false);
  }
  // 저장소 객체의 메서드로 불러야 한다. 떼어 부르면 브라우저가 거절한다.
  const strict = { persist() { assert.equal(this, strict); return Promise.resolve(true); } };
  assert.equal(await askToKeep(strict), true);
});

test("저장할 때 한 번 부탁하고 그 답을 어느 기록에서 받았는지 남긴다", async () => {
  let asked = 0;
  const ask = async () => { asked++; return false; };
  const it = box();
  await keepAfterSave(it.data, TODAY, it.update, "s1", { app: false, ask });
  assert.deepEqual(it.data.keep, { at: TODAY, kept: false, app: false, record: "s1" });
  await keepAfterSave(it.data, TODAY, it.update, "s2", { app: false, ask });
  assert.equal(asked, 1, "거절된 날 다시 묻지 않는다");
  assert.equal(it.changes, 1);
  await keepAfterSave(it.data, "2026-12-29", it.update, "s3", { app: false, ask: async () => true });
  assert.deepEqual(it.data.keep, { at: "2026-12-29", kept: true, app: false, record: "s3" });
});

test("답이 늦게 와도 그 사이에 저장된 기록을 덮지 않는다", async () => {
  const it = box();
  let answer = (_: boolean) => {};
  const waiting = keepAfterSave(it.data, TODAY, it.update, undefined, { app: false, ask: () => new Promise((done) => { answer = done; }) });
  it.update((d) => ({ ...d, manualLog: [{ date: TODAY, seconds: 200, questions: 1 }] }));
  answer(true);
  await waiting;
  assert.equal(it.data.manualLog?.length, 1);
  assert.equal(it.data.keep?.kept, true);
});

test("홈 화면 앱인지 두 가지 방법으로 알아본다", () => {
  const frame = (matches: boolean, standalone?: boolean) => ({ matchMedia: () => ({ matches }), navigator: { standalone } });
  assert.equal(isApp(frame(true)), true);
  assert.equal(isApp(frame(false, true)), true, "iPhone 의 standalone");
  assert.equal(isApp(frame(false, false)), false);
  assert.equal(isApp({}), false);
  assert.equal(isApp(undefined), false);
});

test("화면의 말은 브라우저의 답보다 더 약속하지 않는다", () => {
  const phone = { app: false, ios: true }, other = { app: false, ios: false };
  const kept = keepText(true, other);
  assert.match(kept.body, /직접 지우면 사라져요/);
  for (const where of [phone, other, { app: true, ios: true }]) for (const asked of [true, false]) {
    const { title, body } = keepText(false, { ...where, asked });
    assert.doesNotMatch(title + body, /지키고 있어요/, "답이 없는데 지킨다고 하지 않는다");
    assert.match(body, /브라우저가 지울 수 있어요/);
    assert.equal(/아직 허락받지 못했어요/.test(body), asked);
    assert.equal(/다음 기록을 저장할 때/.test(body), !asked);
  }
  assert.match(keepText(false, phone).body, /일주일/, "Safari 는 일주일 안 열면 지운다");
  assert.doesNotMatch(keepText(false, other).body, /일주일/);
  assert.doesNotMatch(keepText(false, { app: true, ios: true }).body, /일주일/, "홈 화면 앱은 일주일 규칙이 없다");
});

test("홈 화면 앱 안내는 폰에만, 아이폰에서는 잃는 것도 함께 말한다", () => {
  const phone = installGuide(IPHONE)!, galaxy = installGuide(GALAXY)!;
  assert.ok(phone.steps.some((step) => step.includes("‘홈 화면에 추가’")));
  assert.match(phone.notes.join(" "), /옮겨지지 않아요/);
  assert.match(phone.notes.join(" "), /받아쓰기가 안 되거나 도중에 멈출 수 있어요/);
  assert.ok(galaxy.steps.some((step) => step.includes("‘홈 화면에 추가’")));
  assert.match(galaxy.notes.join(" "), /그대로 이어져요/);
  assert.doesNotMatch(galaxy.notes.join(" "), /옮겨지지 않아요/);
  assert.equal(installGuide(WINDOWS), null);
  assert.equal(installGuide({}), null);
});

test("내보낸 파일에는 저장된 내용이 그대로 들어 있다", async () => {
  const data = { ...load(), prepMemo: "질문 순서", manualLog: [{ date: TODAY, seconds: 185, questions: 2 }] };
  let got: File | undefined, name = "";
  const how = await saveBackup(data, { share: false, save: (blob, as) => { got = blob as File; name = as; } });
  assert.equal(how, "saved");
  assert.equal(name, BACKUP.name);
  assert.deepEqual(JSON.parse(await got!.text()), JSON.parse(JSON.stringify(data)));
});

test("아이폰 홈 화면 앱에서는 공유 창으로 건네고, 안 되면 내려받는다", async () => {
  const run = async (nav: object, share = true) => {
    let saved = 0;
    const how = await saveBackup(load(), { share, nav: nav as Navigator, save: () => { saved++; } });
    return [how, saved];
  };
  const fail = (name: string) => async () => { throw Object.assign(Error(name), { name }); };
  let handed = "";
  const good = { canShare: () => true, share: async (d: ShareData) => { handed = d.files![0].name; } };
  assert.deepEqual(await run(good), ["shared", 0]);
  assert.equal(handed, BACKUP.name);
  assert.deepEqual(await run(good, false), ["saved", 1], "다른 기기는 바로 내려받는다");
  assert.deepEqual(await run({ ...good, share: fail("AbortError") }), ["cancelled", 0], "공유 창을 닫으면 내보내지 않은 것");
  assert.deepEqual(await run({ ...good, share: fail("NotAllowedError") }), ["saved", 1]);
  assert.deepEqual(await run({ canShare: () => false, share: good.share }), ["saved", 1]);
  assert.deepEqual(await run({}), ["saved", 1]);
});

test("홈 화면에 둘 때 쓰는 그림이 적힌 크기 그대로 있다", () => {
  const read = (path: string) => readFileSync(new URL("../" + path, import.meta.url));
  const size = (path: string) => { const png = read("public/" + path); return [png.readUInt32BE(16), png.readUInt32BE(20)].join("x"); };
  const { icons } = JSON.parse(read("public/manifest.webmanifest").toString()) as { icons: { src: string; sizes: string; type: string; purpose?: string }[] };
  const pngs = icons.filter((icon) => icon.type === "image/png");
  for (const icon of pngs) assert.equal(size(icon.src), icon.sizes, icon.src);
  assert.ok(["192x192", "512x512"].every((want) => pngs.some((icon) => icon.sizes === want && !icon.purpose)));
  assert.ok(pngs.some((icon) => icon.purpose === "maskable"));
  // iPhone 은 SVG 를 홈 화면 그림으로 쓰지 않을 수 있어 PNG 를 따로 가리킨다.
  const touch = read("index.html").toString().match(/rel="apple-touch-icon" href="([^"]+)"/)?.[1];
  assert.equal(size(touch!), "180x180");
});
