// 홈 인사 — 같은 날 같은 상황이면 같은 말, 연습을 마친 날은 다시 권하지 않는 말.
import { test } from "node:test";
import assert from "node:assert/strict";
import { homeSituation, keptLine, noteHomeLine } from "../src/lib/homeLine.ts";
import { say, type DialogueCtx } from "../src/lib/dialogue.ts";
import { CLOSE_POLITE, DIALOGUE, type Situation } from "../src/data/yongsuni.ts";

const today = "2026-12-22", tomorrow = "2026-12-23";
const VARS = { title: "말 속도", value: 300, before: 380, unit: "음절/분", fix: "숨 한 번", topic: "발표", lastIssue: "말 속도", dday: 5, meetDays: 3, mission: "결론 먼저", next: "시선 맞추기", done: "군말 줄이기", qn: 3, stage: "친구", streak: 2 };
const SITUATIONS = [...new Set(Object.values(DIALOGUE).flatMap((t) => Object.keys(t)))] as Situation[];
const open = { done: false, comeback: false, reminder: null, firstToday: false, drift: false, daysAway: 1 };

test("홈 상황: 연습을 마친 날이 먼저, 그다음 돌아옴 · 리마인더 · 첫 인사 · 미션 안내", () => {
  assert.equal(homeSituation({ ...open, done: true, comeback: true, reminder: "remind_0", firstToday: true }), "done_today");
  assert.equal(homeSituation({ ...open, comeback: true, reminder: "remind_0", firstToday: true }), "comeback_intro");
  assert.equal(homeSituation({ ...open, reminder: "remind_2", firstToday: true }), "remind_2");
  assert.equal(homeSituation({ ...open, firstToday: true, drift: true }), "greet_drift");
  assert.equal(homeSituation({ ...open, firstToday: true, daysAway: null }), "greet_first");
  assert.equal(homeSituation({ ...open, firstToday: true, daysAway: 5 }), "greet_4");
  assert.equal(homeSituation(open), "mission_intro");
});

test("같은 날 홈을 열 번 드나들어도 같은 말이고 최근 목록에는 한 번만 남는다", () => {
  for (const [stage, mode] of [[1, {}], [3, {}], [4, {}], [4, { banmal: true }], [5, {}], [5, { banmal: true, allowVocative: true }]] as [number, Partial<DialogueCtx>][]) {
    const visit = (d: any, sit: Situation, day: string) => {
      const u = say(sit, { stage, name: "지민", blendPrev: 0.5, vars: VARS, recent: d.recentLines, keep: keptLine(d.homeLines, day, sit), ...mode })!;
      return { d: noteHomeLine(d, day, u.key), u };
    };
    let d: any = { recentLines: ["old:1:0"], lastGreetDate: null };
    const greet = visit(d, "greet_0", today);
    const intro = visit(greet.d, "mission_intro", today);
    d = intro.d;
    assert.deepEqual(d.recentLines, ["old:1:0", greet.u.key, intro.u.key]);
    for (let i = 0; i < 10; i++) {
      const again = visit(d, "mission_intro", today);
      assert.deepEqual(again.u, intro.u);
      assert.equal(again.d, d, "이미 적은 말이면 저장할 것도 없다");
    }
    // 저녁 리마인더가 끼어도 낮에 한 미션 안내로 돌아온다.
    const evening = visit(d, "remind_0", today);
    assert.equal(evening.d.lastRemindDate, today);
    assert.deepEqual(visit(evening.d, "mission_intro", today).u, intro.u);
    // 다음 날에는 새로 고르고, 어제 한 말은 되도록 피한다.
    assert.equal(keptLine(evening.d.homeLines, tomorrow, "mission_intro"), undefined);
    const next = visit(evening.d, "greet_0", tomorrow);
    assert.notEqual(next.u.key, greet.u.key);
    assert.deepEqual(next.d.homeLines, { date: tomorrow, keys: [next.u.key] });
    assert.equal(next.d.lastGreetDate, tomorrow);
    assert.equal(next.d.lastRemindDate, today);
  }
});

test("모든 상황과 말투에서 골라 둔 줄을 그대로 다시 말한다", () => {
  for (const sit of SITUATIONS) for (let stage = 1; stage <= 5; stage++) for (const mode of [{}, { banmal: true }, { banmal: true, allowVocative: true }]) {
    const ctx: DialogueCtx = { stage, name: "지민", vars: VARS, blendPrev: 0.7, ...mode };
    for (let i = 0; i < 6; i++) {
      const u = say(sit, ctx)!;
      assert.deepEqual(say(sit, { ...ctx, recent: [u.key], keep: u.key }), u, `${sit} ${stage}`);
    }
  }
});

test("골라 둔 줄을 지금은 쓸 수 없으면 쓸 수 있는 줄로 새로 고른다", () => {
  const again = (sit: Situation, ctx: Partial<DialogueCtx>, keep: string) => say(sit, { stage: 5, name: "지민", vars: VARS, ...ctx, keep });
  for (let i = 0; i < 20; i++) {
    // 반말 허락을 거두면 반말 줄을 되풀이하지 않는다.
    assert.match(again("mission_intro", { banmal: false }, "mission_intro:5:0")!.key, /-p5$/);
    // 이름 부르기 허락을 거두면 '지민아' 줄이 사라진다.
    assert.notEqual(again("greet_0", { banmal: true }, "greet_0:5:0")!.key, "greet_0:5:0");
    // 가까움이 한 단계 내려가면 위 단계 말투를 쓰지 않는다.
    assert.match(again("mission_intro", { stage: 3, banmal: true }, "mission_intro:4:0")!.key, /^mission_intro:3:\d+$/);
    assert.match(again("mission_intro", { stage: 4 }, "mission_intro:3:0-p5")!.key, /-p4$/);
    // 아래 단계에서 고른 줄이 사라졌으면 지금 단계에서 다시 고른다.
    assert.match(again("mission_intro", { banmal: true }, "mission_intro:4:99")!.key, /^mission_intro:5:/);
    // 줄에 넣을 값이 사라졌거나, 다른 상황의 key 이거나, 모르는 key 여도 멈추지 않는다.
    const slot = DIALOGUE[1].done_today!.lines.findIndex((l) => l.includes("{done}"));
    assert.ok(slot >= 0);
    const u = again("done_today", { stage: 1, vars: { next: "시선 맞추기" } }, `done_today:1:${slot}`)!;
    assert.doesNotMatch(u.bubbles.join(" "), /‘’|\{/);
    for (const key of ["greet_0:1:0", "mission_intro:1:99", "엉뚱한 값"]) assert.match(again("mission_intro", { stage: 1 }, key)!.key, /^mission_intro:1:\d/);
  }
});

test("마친 날 대사: 단계마다 셋 이상, 채울 값이 없어도 할 말이 있고, 다시 권하지 않는다", () => {
  const sets = [...Object.values(DIALOGUE), ...Object.values(CLOSE_POLITE)].map((t) => t.done_today);
  assert.equal(sets.length, 7);
  for (const set of sets) {
    assert.ok(set && set.lines.length >= 3);
    assert.ok(set.lines.some((l) => !l.includes("{")), "값이 없는 날에도 쓸 줄");
    assert.ok(set.lines.some((l) => l.includes("{next}")), "내일 예고");
    for (const line of set.lines) assert.doesNotMatch(line, /한 번 더|시작해|시작하|해 볼까|아직 안/, line);
  }
});
