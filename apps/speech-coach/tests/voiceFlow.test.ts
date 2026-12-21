import test from "node:test";
import assert from "node:assert/strict";
import { pauseMs, planClip, speechWindow, spokenText, stripMarkup } from "../src/lib/voicePacing.ts";
import { dialogueTurn, joinLines, say } from "../src/lib/dialogue.ts";
import { eventLines } from "../src/lib/eventSpeech.ts";
import { spokenMetric } from "../src/lib/spokenFeedback.ts";
import { MISSIONS, COMEBACK_MISSION } from "../src/lib/habit.ts";
import { CRITIQUES } from "../src/data/kb.ts";
import type { EventScript } from "../src/lib/events.ts";
import { readFileSync } from "node:fs";
// @ts-ignore shared Pages request builder
import { buildRequest } from "../server/speech.mjs";

test("문장 끝과 화제 전환은 쉬고, 맞장구·이어지는 구절·호칭은 가볍게 잇는다", () => {
  const a = { emotion: "nod", text: "목소리가 잘 들렸어요." },
    b = { ...a, text: "딱 한 군데만 볼까요?" };
  assert.equal(pauseMs(a, b), 300);
  assert.equal(pauseMs({ ...a, text: "이 부분은" }, b), 200);
  assert.equal(pauseMs({ ...a, text: "3.5" }, { ...b, emotion: "shy" }), 240);
  assert.equal(pauseMs({ ...a, text: "[[tone happy 0.9]]맞아요![[/]]" }, b), 160);
  assert.equal(pauseMs(b, { ...a, text: "응." }), 330);
  assert.equal(pauseMs({ ...a, text: "“괜찮아요?”" }, b), 330);
  assert.equal(pauseMs(a, { ...b, newTopic: true }), 360);
  assert.equal(pauseMs(a, { ...b, text: "…발표가요." }), 360);
  assert.equal(pauseMs(a, { ...b, emotion: "shy" }), 340);
  assert.equal(pauseMs(a, { ...b, linked: true }), 0);
});

test("합성 앞뒤 여백이 달라도 첫소리 간격은 일정하고 중간 쉼과 약한 받침은 남는다", () => {
  for (const rate of [16000, 44100, 48000]) {
    const audio = new Float32Array(rate * 2);
    audio.fill(0.28, rate * 0.2, rate * 0.6);
    audio.fill(0.2, rate * 0.9, rate * 1.4);
    audio.fill(0.002, rate * 1.4, rate * 1.47);
    const w = speechWindow(audio, rate);
    assert.equal(w.start, 0.2);
    assert.equal(w.end, 1.4);
    const clip = planClip(w, 1);
    assert.ok(clip.offset < w.start && clip.offset + clip.duration > 1.47);
    assert.ok(Math.abs(clip.endAt - clip.audibleAt - 1.2) < 1e-6);
    for (const gap of [160, 200, 240, 300, 330, 340, 360]) {
      const next = planClip(w, 1.2, clip.endAt, gap);
      assert.ok(Math.abs((next.audibleAt - clip.endAt) * 1000 - gap) < 0.001);
      assert.ok(next.when >= clip.when + clip.duration);
    }
    const slow = planClip(w, 4, clip.endAt, 200);
    assert.ok(slow.when >= 4);
    assert.equal(slow.offset, clip.offset);
    const unpadded = speechWindow(new Float32Array(rate).fill(0.03), rate);
    assert.equal(planClip(unpadded, 1).duration, 1);
    const quiet = planClip(speechWindow(new Float32Array(rate), rate), 1);
    assert.equal(quiet.offset, 0);
    assert.equal(quiet.duration, 1);
  }
});

test("처음 인사에서 오늘 연습까지 세 말풍선, 표정과 합성문은 항상 같은 순서", () => {
  const ctx = dialogueTurn({ stage: 1, name: "지민", vars: { mission: "카메라 쪽 보기" } });
  const joined = joinLines([say("greet_first", ctx)!, say("mission_intro", { ...ctx, after: "first" })!]);
  assert.equal(joined.bubbles.length, 3);
  assert.match(joined.bubbles[2], /^그럼, .*카메라 쪽 보기/);
  assert.deepEqual(
    joined.lines.map((l) => stripMarkup(l.text)),
    joined.bubbles,
  );
  assert.deepEqual(
    joined.lines.map((l) => l.emotion),
    joined.faces,
  );
  assert.deepEqual(
    joined.lines.slice(1).map((l, i) => pauseMs(joined.lines[i], l)),
    [300, 360],
  );
  for (const line of joined.lines) {
    const r = buildRequest(
      { voiceId: "tc_fixture", model: "ssfm-v31", emotions: ["normal", "happy"] },
      spokenText(line),
      line.emotion,
      1,
    );
    assert.equal(r.path, "/v1/text-to-speech");
    assert.equal(r.body.text, stripMarkup(line.text).replace("지민 님, ", "지민님 "));
    assert.ok(!r.body.text.includes("[["));
  }
});

test("대사를 다 쓴 뒤에도 묶어서 들은 직전 인사는 되풀이하지 않는다", () => {
  const ctx = dialogueTurn({
    stage: 1,
    name: "지민",
    recent: ["greet_first:1:0+mission_intro:1:0", "greet_first:1:1+mission_intro:1:0"],
  });
  assert.equal(say("greet_first", ctx)!.key, "greet_first:1:0");
});

test("동의하지 않으면 가까운 사이도 존댓말. 연습 중에는 추임새 금지, 피드백 연결어 한 번만", () => {
  for (const banmal of [true, false]) {
    for (let stage = 1; stage <= 5; stage++) {
      const ctx = dialogueTurn({ name: "지민", stage, banmal, vars: { mission: "군말 줄이기" } });
      const mission = say("mission_intro", { ...ctx, after: "greeting" })!;
      assert.doesNotMatch(mission.bubbles[0], /음…/);
      assert.equal(mission.bubbles[0].endsWith("보자."), stage >= 4 && banmal);
      const up = say("levelup", { ...ctx, after: "feedback" })!;
      assert.equal(up.bubbles.join("").match(/아, 그리고/g)?.length, 1);
      assert.ok(!say("levelup", ctx)!.bubbles[0].startsWith("아, 그리고"));
      for (const sit of ["live_pause", "live_good", "live_fast", "live_filler", "live_mono"] as const) {
        const live = say(sit, ctx)!;
        assert.equal(live.lines.length, 1);
        assert.doesNotMatch(live.voice, /음…|그럼,|아, 그리고/);
      }
    }
  }
  const ctx = dialogueTurn({ stage: 3, name: "지민", vars: { mission: "강조 낱말" } });
  assert.match(say("mission_intro", { ...ctx, after: "greeting" })!.bubbles[0], /^음…/);
});

test("미션마다 행동 한 가지만 제안하고, 칭찬에서 읽은 숫자는 조언에서 반복하지 않는다", () => {
  for (const mission of [...MISSIONS, COMEBACK_MISSION]) {
    for (const banmal of [false, true]) {
      const intro = say("mission_intro", {
        name: "지민",
        stage: 5,
        banmal,
        missionId: mission.id,
        after: "first",
        vars: { mission: mission.title },
      })!;
      assert.equal(intro.bubbles.length, 1);
      assert.ok(intro.bubbles[0].startsWith("그럼, "));
      assert.ok(intro.bubbles[0].endsWith(banmal ? "볼까?" : "볼까요?"));
      assert.equal(stripMarkup(intro.lines[0].text), intro.bubbles[0]);
    }
  }
  const metric = spokenMetric("D-PACE", 380, false)!;
  const tip = say("critique", { stage: 2, name: "지민", vars: metric, metricAlreadySpoken: true })!;
  assert.deepEqual(tip.bubbles, [metric.fix]);
  assert.equal(stripMarkup(tip.lines[0].text), metric.fix);
  assert.doesNotMatch(tip.voice, /380/);
});

test("숫자와 단위를 말로 풀어 읽고 분석표의 문어체를 그대로 말하지 않는다", () => {
  for (const c of CRITIQUES.filter((c) => c.threshold)) {
    for (const casual of [true, false]) {
      const m = spokenMetric(c.id, 1, casual)!;
      assert.ok(m, c.id);
      assert.doesNotMatch(m.title + m.value + m.unit, /[/()→]/);
      assert.ok(m.fix.endsWith(casual ? "볼까?" : "볼까요?"));
    }
  }
  assert.equal(spokenMetric("D-PACE", 360, false)!.value, "분당 360");
  assert.match(spokenMetric("D-PACE", 180, true)!.fix, /이어/);
  assert.match(spokenMetric("D-PACE", 390, true)!.fix, /쉬어/);
});

test("이벤트는 연속한 용순이 대사까지만. 선택·나레이션·다른 장면 및 분기는 사전에 합성하지 않는다", () => {
  const ev: EventScript = JSON.parse(
    readFileSync(new URL("../public/events/evt_banmal_moment.json", import.meta.url), "utf8"),
  );
  const lines = eventLines(ev.lines, 0, "민지");
  assert.equal(lines.length, 2);
  assert.match(lines[1].text, /될까요/);
  assert.deepEqual(eventLines(ev.lines, 2, "민지"), []);
  assert.equal(eventLines(ev.lines, 3, "민지").length, 1);
  const first = { speaker: "yongsuni" as const, text: "{name} 님." };
  for (const next of [
    { ...first, label: "other" },
    { ...first, scene: 1 },
    { ...first, speaker: "narration" as const },
    { ...first, speaker: "user" as const },
  ]) {
    const only = eventLines([first, next], 0, "[[pause 1]]민지");
    assert.equal(only.length, 1);
    assert.doesNotMatch(only[0].text, /\[\[/);
  }
});
