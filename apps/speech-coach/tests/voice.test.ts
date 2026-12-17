import { test } from "node:test";
import assert from "node:assert/strict";
// @ts-ignore
import { parseMarkup, buildRequest, voiceParams, cacheKey, supportedPreset, PRESETS } from "../bridge/voice.mjs";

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

test("요청: 한 조각이면 /v1/text-to-speech · 여럿이면 compose · 지원 안 하는 감정은 가까운 것", () => {
  const one = buildRequest(voice, "안녕하세요", "cheer", 3);
  assert.equal(one.path, "/v1/text-to-speech");
  assert.equal(one.body.prompt.emotion_preset, "happy");
  assert.ok(one.body.prompt.emotion_intensity <= 2 && one.body.output.audio_tempo >= 0.5 && one.body.output.audio_tempo <= 2);
  const multi = buildRequest(voice, "네. [[pause 0.3]] 좋아요", "surprised", 1);
  assert.equal(multi.path, "/v1/text-to-speech/compose");
  assert.equal(multi.body.segments[0].prompt.emotion_preset, "happy"); // toneup 미지원 → 가장 가까운 happy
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

test("회귀: 기본 목소리는 이름 '하은' 조회 · 스튜디오 actor_id 를 박아 두지 않는다 · 없으면 후보와 함께 실패", async () => {
  // @ts-ignore
  const { chooseVoice, DEFAULT_VOICE_NAME } = await import("../bridge/voice.mjs");
  const { readFileSync } = await import("node:fs");
  assert.equal(DEFAULT_VOICE_NAME, "하은");
  assert.ok(!readFileSync(new URL("../bridge/voice.mjs", import.meta.url), "utf8").includes("tc_63143fa1"), "스튜디오 ID 하드코딩");
  const list = [
    { voice_id: "tc_a", voice_name: { kor: "하은" }, use_cases: ["Audiobook"], models: [{ version: "ssfm-v30" }] },
    { voice_id: "tc_b", voice_name: { kor: "하은" }, use_cases: ["Game", "Anime"], models: [{ version: "ssfm-v30" }] },
    { voice_id: "tc_c", voice_name: { kor: "하율" }, models: [{ version: "ssfm-v31" }] },
  ];
  assert.equal(chooseVoice(list).v.voice_id, "tc_b"); // 이름 기본 + 게임/애니 우선
  assert.equal(chooseVoice(list, { id: "tc_c" }).v.voice_id, "tc_c");
  assert.throws(() => chooseVoice(list, { name: "없는이름" }), /후보/);
  assert.throws(() => chooseVoice(list, { id: "tc_63143fa1a6f64e6dbc3f6d8a6bdc5b4c" }), /actor_id/);
});

test("템포: 1단계 1.05 · 5단계 1.15(상한) · 템포가 바뀌면 캐시 키가 갈린다", () => {
  assert.equal(voiceParams("idle", 1).tempo, 1.05);
  assert.equal(voiceParams("idle", 5).tempo, 1.15);
  const req = buildRequest(voice, "같은 글", "idle", 1);
  const old = JSON.parse(JSON.stringify(req));
  old.body.output.audio_tempo = 0.97; // 12-16 전 1단계 값
  assert.notEqual(cacheKey(req), cacheKey(old));
});

test("줄 감정 [[tone p x]]: 세기 상한 1.5 · 구간 톤은 줄 세기를 물려받음 · 가까운 감정 대체 · 모르는 감정은 오류", () => {
  const r = buildRequest(voice, "[[tone happy 1.9]]좋아요. [[pause 0.2]] [[tonedown]]근데요[[/]][[/]]", "idle", 1);
  const segs = r.body.segments.filter((x: any) => x.type === "tts");
  assert.equal(segs[0].prompt.emotion_preset, "happy");
  assert.equal(segs[0].prompt.emotion_intensity, 1.5);
  assert.equal(segs[1].prompt.emotion_preset, "tonedown");
  assert.equal(segs[1].prompt.emotion_intensity, 1.5);
  assert.equal(supportedPreset("toneup", ["normal", "happy"]), "happy");
  assert.equal(supportedPreset("whisper", ["normal", "tonedown"]), "tonedown");
  assert.equal(supportedPreset("angry", ["normal"]), "normal");
  for (const p of PRESETS) assert.ok(["normal", "happy", "sad", "angry", "whisper", "toneup", "tonedown"].includes(p));
  assert.throws(() => parseMarkup("[[tone excited 1]]안녕[[/]]"));
  assert.notEqual(cacheKey(buildRequest(voice, "[[tone happy 1]]a[[/]]", "idle", 1)), cacheKey(buildRequest(voice, "[[tone happy 1.1]]a[[/]]", "idle", 1)));
});

test("수줍음·다정함·삐짐은 부드럽게, 지원 감정이 없으면 normal", () => {
  for (const [emotion, expected] of [["shy","tonedown"], ["affectionate","happy"], ["sulky","normal"]]) {
    const req = buildRequest(voice, "지금처럼 할게요.", emotion, 5);
    assert.equal(req.body.prompt.emotion_preset, expected);
    assert.ok(req.body.prompt.emotion_intensity < 1);
    const basic = buildRequest({ ...voice, emotions:["normal"] }, "처음부터요.", emotion, 5);
    assert.equal(basic.body.prompt.emotion_preset, "normal");
  }
});
