import { test } from "node:test";
import assert from "node:assert/strict";
// @ts-ignore
import { parseMarkup, buildRequest, voiceParams, cacheKey } from "../bridge/voice.mjs";

const voice = { voiceId: "tc_test", model: "ssfm-v30", emotions: ["normal", "happy", "sad", "tonedown", "whisper"] };

test("표기: 쉼 → pause 조각 · 톤 구간 · 모르는 표기와 범위 밖 쉼은 오류", () => {
  const s = parseMarkup("이틀 만이네요. [[pause 0.5]] [[tonedown]]짧게 하나만[[/]] 해요");
  assert.deepEqual(s.map((x: any) => x.type), ["tts", "pause", "tts", "tts"]);
  assert.equal(s[2].tone, "tonedown");
  assert.equal(s[3].tone, null);
  assert.throws(() => parseMarkup("[[breath]] 안녕"));
  assert.throws(() => parseMarkup("안녕 [[pause 11]]"));
  assert.throws(() => parseMarkup("[[pause 1]]"));
});

test("요청: 한 조각이면 /v1/text-to-speech · 여럿이면 compose · 지원 안 하는 감정은 normal", () => {
  const one = buildRequest(voice, "안녕하세요", "cheer", 3);
  assert.equal(one.path, "/v1/text-to-speech");
  assert.equal(one.body.prompt.emotion_preset, "happy");
  assert.ok(one.body.prompt.emotion_intensity <= 2 && one.body.output.audio_tempo >= 0.5 && one.body.output.audio_tempo <= 2);
  const multi = buildRequest(voice, "네. [[pause 0.3]] 좋아요", "surprised", 1);
  assert.equal(multi.path, "/v1/text-to-speech/compose");
  assert.equal(multi.body.segments[0].prompt.emotion_preset, "normal"); // toneup 미지원 → normal
  assert.equal(multi.body.segments[1].type, "pause");
});

test("단계가 오르면 감정 폭·속도가 커진다 · 같은 요청 = 같은 캐시 키", () => {
  assert.ok(voiceParams("praise", 5).intensity > voiceParams("praise", 1).intensity);
  assert.ok(voiceParams("praise", 5).tempo > voiceParams("praise", 1).tempo);
  assert.equal(cacheKey(buildRequest(voice, "a", "idle", 1)), cacheKey(buildRequest(voice, "a", "idle", 1)));
  assert.notEqual(cacheKey(buildRequest(voice, "a", "idle", 1)), cacheKey(buildRequest(voice, "a", "idle", 2)));
});

test("회귀: 빈 model·빈 환경변수는 보내기 전에 잡는다 (2026-12-16 422)", async () => {
  // @ts-ignore
  const { env, validateSegment } = await import("../bridge/voice.mjs");
  process.env.TYPECAST_MODEL = "";
  assert.equal(env("TYPECAST_MODEL"), undefined);
  assert.throws(() => buildRequest({ ...voice, model: "" }, "안녕", "idle", 1), /model/);
  assert.throws(() => buildRequest({ ...voice, model: undefined }, "네 [[pause 0.3]] 좋아요", "idle", 1), /model/);
  assert.deepEqual(validateSegment(buildRequest(voice, "안녕", "idle", 1).body && { type: "tts", ...buildRequest(voice, "안녕", "idle", 1).body }), []);
  assert.ok(validateSegment({ type: "tts", voice_id: "tc_x", model: "ssfm-v30", text: "a", output: { audio_tempo: 3 } }).length > 0);
});

test("목소리가 다르면 캐시 키가 다르다 (하율 ↔ 하은 비교)", () => {
  const a = buildRequest({ ...voice, voiceId: "tc_65fbe54e2668bc4ddbd8b2a6" }, "같은 글", "idle", 1);
  const b = buildRequest({ ...voice, voiceId: "tc_63143fa1a6f64e6dbc3f6d8a6bdc5b4c" }, "같은 글", "idle", 1);
  assert.notEqual(cacheKey(a), cacheKey(b));
});
