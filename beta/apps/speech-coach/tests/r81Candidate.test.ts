import { test } from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { loadRecordings } from "../beta/speech.mjs";
import { serveSpeech } from "../server/tts.mjs";
import { motion, type Signal } from "../src/mascot/motion.ts";
import { mergeSettings } from "../src/lib/store.ts";
import { OUTFITS } from "../src/lib/mascotKeys.ts";

const origin = "https://preview.example";
const post = (data?: object, source = origin) => new Request(origin + "/api/tts", data ? {
  method: "POST", headers: { origin: source, "Content-Type": "application/json" }, body: JSON.stringify(data),
} : undefined);
const entries = JSON.parse(readFileSync(new URL("../beta/recordings.json", import.meta.url), "utf8"));
const never = () => { throw new Error("offline"); };
const sample = { text: "안녕하세요. [[pause 0.25]] 용순이예요. 같이 연습해 볼까요?", emotion: "encourage", stage: 1 };

test("R8.1 • 저장 소리는 미리보기에서만 열리고 새 문장이나 다른 감정과 섞이지 않는다", async () => {
  const clips = await loadRecordings();
  const request = async (data?: object) => serveSpeech(post(data), {}, never, clips);
  assert.equal((await serveSpeech(post(), {}, never)).status, 503);
  assert.deepEqual(await (await request()).json(), { ok: true, code: "recorded", voice: "하은" });
  assert.equal((await request(sample)).status, 200);
  for (const replacement of [{ text: sample.text + "!" }, { emotion: "nod" }, { stage: 2 }]) {
    const res = await request({ ...sample, ...replacement });
    assert.equal(res.status, 404);
    assert.equal((await res.json()).code, "not_recorded");
  }
  assert.equal((await serveSpeech(post(sample, "https://unrelated.invalid"), {}, never, clips)).status, 403);
  assert.equal((await request({ ...sample, voice_id: "tc_override" })).status, 400);
});
test("R8.1 • 녹음 전수 검증, 서버 응답 무결성 및 캐시 제어", async () => {
  const bank = await loadRecordings();
  assert.ok(entries.length > 0);
  for (const { text, emotion, stage, bytes, sha256 } of entries) {
    const r = await serveSpeech(post({ text, emotion, stage }), {}, never, bank);
    assert.equal(r.status, 200);
    assert.equal(r.headers.get("content-type"), "audio/mpeg");
    assert.equal(r.headers.get("x-voice-source"), "haeun-recording");
    assert.match(r.headers.get("cache-control")!, /no-store/);
    const raw = Buffer.from(await r.arrayBuffer());
    assert.equal(raw.length, bytes);
    assert.equal(createHash("sha256").update(raw).digest("hex"), sha256);
  }
});
test("R8.1 • 실시간 서버의 인증 실패, 동명이인, 잘못된 ID를 녹음으로 숨기지 않는다", async () => {
  const bank = await loadRecordings();
  const env = { TYPECAST_API_KEY: crypto.randomUUID(), TYPECAST_VOICE_ID: "tc_expected" };
  const voice = { voice_name: { kor: "하은" }, voice_id: "tc_expected", models: [{ version: "ssfm-v31", emotions: ["normal"] }] };
  for (const r of [new Response("", { status: 401 }), Response.json([{ ...voice, voice_name: { kor: "하율" } }]), Response.json([voice, voice]), Response.json([{ ...voice, voice_id: "tc_wrong" }])]) {
    const out = await serveSpeech(post(sample), env, async () => r, bank);
    assert.equal(out.ok, false);
    assert.equal(out.headers.get("x-voice-source"), null);
    assert.ok(["auth","ambiguous","voice"].includes((await out.json()).code));
  }
});
test("R8.1 • 기기 음성은 명시적 동의가 있어야만 활성화된다", () => {
  assert.equal(mergeSettings(null).voiceBrowserFallback, false);
  assert.equal(mergeSettings({ voiceBrowserFallback: true }).voiceBrowserFallback, false);
  assert.equal(mergeSettings({ voiceBrowserFallback: true, deviceVoiceConsent: 1 }).voiceBrowserFallback, true);
  assert.equal(mergeSettings({ voiceBrowserFallback: false, deviceVoiceConsent: 1 }).voiceBrowserFallback, false);
});

const home: Signal = { entryFront: true, outfit: "labcoat", emotion: "idle", talking: false, intensity: 1, level: 0 };
function random(seed = 87) { return () => (seed = ((Math.imul(seed,1664525) + 1013904223) >>> 0)) / 4294967296; }
test("R8.1 • 늦게 도착한 첫 신호와 관계없이 정면 원화로 등장한다", () => {
  for (const emotion of ["idle", "nod", "praise", "encourage", "listening", "shy"] as const) {
    const input = { ...home, emotion };
    const step = motion(input, random());
    const {pose:p} = step(input,0);
    assert.deepEqual([p.x,p.y,p.z,p.eyeX,p.eyeY,p.eyeL,p.eyeR,p.mouth,p.smile,p.body,p.breath], [0,0,0,0,0,1,1,0,0,0,.5]);
    assert.deepEqual(step(input,0).pose,p);
  }
  const tick = motion(home, random());
  for (let i=0;i<136;i++) assert.ok(Math.abs(tick(home, i ? 1/60 : 0).pose.x) < .001);
});
test("의상 베타 • 모든 옷은 가운과 같은 정면으로 등장하고, 경청과 미리보기의 자세도 일치한다", () => {
  for (const outfit of OUTFITS) {
    for (const entryFront of [true, false]) {
      const ref = { ...home, entryFront }, other = { ...ref, outfit };
      const base = motion(ref,random()), actual = motion(other,random());
      for (const dt of [0,.016,.033,.1,.04]) {
        const expected = base(ref,dt), got = actual(other,dt);
        assert.deepEqual(got.pose,expected.pose);
        assert.deepEqual(got.dynamics,expected.dynamics);
        assert.deepEqual(got.weights,OUTFITS.map(k => Number(k === outfit)));
        if (entryFront && dt === 0) assert.equal(got.pose.x,0);
      }
    }
    const listening: Signal = { ...home, outfit, emotion:"listening", entryFront:false, presenting:true, talking:true, level:.9 };
    const tick = motion(listening,random());
    for (let i=0;i<901;i++) {
      const {pose:p,weights} = tick(listening,i ? 1/60 : 0);
      assert.equal(p.mouth,0);
      assert.ok(Math.abs(p.eyeX)<.2);
      assert.equal(weights[OUTFITS.indexOf(outfit)],1);
    }
  }
});
test("R8.1 • 60 Hz 양방향 통과 시간과 방향, 착지 뒤의 시선 복귀", () => {
  const s = {...home, entryFront:false}, tick=motion(s,random());
  const a=Array.from({length:720}, (_,i)=>tick(s,i ? 1/60:0).pose);
  const cross = (v:number, sign:number) => {
    const j = a.findIndex((p,i)=> i>0 && sign*(p.x-v)>=0 && sign*(a[i-1].x-v)<0);
    assert.ok(j>0);
    return j-1+(v-a[j-1].x)/(a[j].x-a[j-1].x);
  };
  for (const dir of [1,-1]) {
    const begin=cross(dir>0?1:9,dir), end=cross(dir>0?9:1,dir);
    assert.ok(Math.abs((end-begin)*1000/60-(dir===1?253:221))<1);
    const peak=a.slice(Math.floor(begin)-9,Math.ceil(begin)).map(p=>p.eyeX*dir);
    assert.ok(Math.max(...peak)>.104 && Math.max(...peak)<.17);
    assert.ok(Math.abs(a[Math.ceil(end)+4].eyeX)<.026);
    for (let j=Math.ceil(begin); j<end; j++) assert.ok((a[j].x-a[j-1].x)*dir>0);
  }
});
test("R8.1 • 정면 등장 후 재생·가로 전환·반복 요청에서도 동적 입력은 유한하고 범위 안이다", () => {
  for (const hz of [15,24,30,60,120]) {
    const tick=motion(home,random(hz));
    for (let i=0;i<=hz*23;i++) {
      const t=i/hz;
      const state:Signal = { ...home, emotion:t<3?"idle":"nod", afterLine:t>3 && (t<8.6 || t>9.2), talking:t>8.6&&t<9.2, level:.7 };
      const f=tick(state,i?1/hz:0);
      for (const v of Object.values(f.dynamics)) assert.ok(Number.isFinite(v));
      assert.ok(Math.abs(f.pose.eyeX)<=1 && Math.abs(f.pose.eyeY)<=1);
      assert.ok(f.pose.eyeL>=0 && f.pose.eyeL<=1);
      if(i%27===0)assert.deepEqual(tick(state,0),f);
    }
  }
});


test("R8.1 • 시작 이미지는 승인된 정면 첫 프레임 두 해상도와 일치한다", () => {
  // Generated by the same registered WebGL renderer at t=0. Regenerate both
  // sizes if the source plate changes. Never use an atlas pose as a substitute.
  const plates = [
    ["front",1254,"fd80a3e7a6deb6a800a97dcca811cb603fddd97409e021df1552f8644a4cb2e7"],
    ["entry-384",384,"2b8df3923781e3eebb3c9b1d0e11e9a0d5e7ca2af51374668316dd3bad0aa311"],
    ["entry-576",576,"8d74da16cec8616a662da8c39de5baac64502961f24a1d5a22d62e8c14a013ad"],
  ] as const;
  for (const [name, size, hash] of plates) {
    const bytes = readFileSync(new URL("../src/mascot/rig/registered/" + name + ".png",import.meta.url));
    assert.equal(bytes.readUInt32BE(16),size);
    assert.equal(bytes.readUInt32BE(20),size);
    assert.equal(bytes[25],6);
    assert.equal(createHash("sha256").update(bytes).digest("hex"),hash);
  }
});

