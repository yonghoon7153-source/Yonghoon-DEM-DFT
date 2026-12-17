import { test } from "node:test";
import assert from "node:assert/strict";
import { serveSpeech } from "../server/tts.mjs";
import { onRequest as config } from "../functions/api/config.js";
import { bubbleStarts, voiceReason } from "../src/lib/voice.ts";

const origin = "https://demo.example";
const req = (data?: unknown, from = origin, type = "application/json") =>
  new Request(
    origin + "/api/tts",
    data === undefined
      ? {}
      : {
          method: "POST",
          headers: { "Content-Type": type, Origin: from },
          body: JSON.stringify(data),
        },
  );
const env = { TYPECAST_API_KEY: crypto.randomUUID() };
const match = {
  voice_name: { kor: "하은" },
  voice_id: "tc_fixture",
  models: [{ version: "ssfm-v31", emotions: ["normal", "happy"] }],
};

test("설정에는 웹 OAuth 클라이언트 ID만 공개하고 서버 설정은 내보내지 않는다", async () => {
  for (const id of ["", "123-x.apps.googleusercontent.com", "not-an-id"]) {
    const r = config({ request: req(), env: { ...env, GOOGLE_DRIVE_CLIENT_ID: id } });
    assert.deepEqual(await r.json(), { driveClientId: id.startsWith("123-") ? id : null });
    assert.match(r.headers.get("cache-control"), /no-store/);
  }
});
test("서버 미설정, 잘못된 출처와 본문에는 합성 요청이 없다", async () => {
  let calls = 0;
  const mock = () => {
    calls++;
    throw Error("unexpected");
  };
  assert.equal((await serveSpeech(req(), {}, mock)).status, 503);
  for (const [r, code] of [
    [req({ text: "안녕" }, "https://other.example"), 403],
    [req({ text: "안녕" }, ""), 403],
    [req({ text: "a" }, origin, "text/plain"), 415],
    [req({ text: " ".repeat(8500) }), 413],
    [req({ text: "한".repeat(641) }), 413],
    [req({ text: " " }), 400],
    [req({ text: "[[pause 1]]" }), 400],
    [req({ text: "[[voice secret]]" }), 400],
    [req({ text: "본문", stage: 6 }), 400],
    [req({ text: "본문", emotion: "__proto__" }), 400],
    [req({ text: "본문", voice_id: "other" }), 400],
  ] as const) {
    const out = await serveSpeech(r, env, mock);
    assert.equal(out.status, code);
    assert.equal(out.headers.get("access-control-allow-origin"), null);
  }
  assert.equal(calls, 0);
});
test("하은 모델 조회, 감정·쉼·속도 합성과 오디오 전용 응답", async () => {
  const calls: any[] = [];
  const mock = async (url: string, init: RequestInit) => {
    assert.ok(new Headers(init.headers).get("X-API-KEY") === env.TYPECAST_API_KEY);
    calls.push([url, init.body && JSON.parse(String(init.body))]);
    if (url.endsWith("/v3/voices")) return Response.json([{ ...match, voice_name: { kor: "하율" } }, match]);
    return new Response("ID3" + ".".repeat(40));
  };
  assert.deepEqual(await (await serveSpeech(req(), env, mock)).json(), { ok: true, code: "ready", voice: "하은" });
  const r = await serveSpeech(
    req({ text: "안녕하세요. [[pause 0.25]] 잘하셨어요.", stage: 3, emotion: "praise" }),
    env,
    mock,
  );
  assert.equal(r.status, 200);
  assert.equal(r.headers.get("content-type"), "audio/mpeg");
  assert.match(r.headers.get("cache-control")!, /no-store/);
  assert.equal(calls.length, 2);
  const [url, { segments }] = calls[1];
  assert.ok(url.endsWith("/compose"));
  assert.equal(segments[0].voice_id, "tc_fixture");
  assert.equal(segments[0].prompt.emotion_preset, "happy");
  assert.equal(segments[1].duration_seconds, 0.25);
  assert.equal(segments[2].output.audio_tempo, 1.1);
});
test("동명이인, 타 음성, 제공자 오류는 안전하게 거절한다", async () => {
  for (const [mock, reason] of [
    [() => Response.json([match, match]), "ambiguous"],
    [() => Response.json([{ ...match, voice_name: { kor: "하율" } }]), "voice"],
    [() => new Response(env.TYPECAST_API_KEY, { status: 401 }), "auth"],
    [
      () => {
        throw Error(env.TYPECAST_API_KEY);
      },
      "upstream",
    ],
  ] as const) {
    const r = await serveSpeech(req(), env, mock);
    const b = await r.text();
    assert.ok(!b.includes(env.TYPECAST_API_KEY));
    assert.equal(JSON.parse(b).code, reason);
    assert.ok(voiceReason(reason).length);
  }
});
test("말풍선은 글자 수로 추정한 경계 근처의 무음 끝에서 바뀐다", () => {
  const times = bubbleStarts(
    ["안녕", "반가워"],
    2000,
    Array.from({ length: 200 }, (_, i) => (i >= 75 && i <= 93 ? 0 : 0.28)),
  );
  assert.equal(times[0], 0);
  assert.ok(times[1] >= 900 && times[1] <= 950);
});
