import test from "node:test";
import assert from "node:assert/strict";
import { MISSIONS, COMEBACK_MISSION } from "../src/lib/habit.ts";
import { critiqueById } from "../src/data/kb.ts";
import { practiceCopy } from "../src/data/homePractice.ts";

test("home has a concise goal and a matching tip for every daily mission, including comeback", () => {
  const all = [...MISSIONS, COMEBACK_MISSION];
  assert.equal(new Set(all.map(m=>practiceCopy(m).title)).size, all.length);
  for (const m of all) {
    const {title, hint} = practiceCopy(m);
    assert.ok(title.length && title.length <= 13, title);
    assert.ok(hint.length && hint.length <= 30, hint);
    assert.ok(critiqueById(m.critique)?.fix.length, m.id);
  }
});

test("a future mission keeps its own wording until short home copy is added", () => {
  const next = {...MISSIONS[0], id:"future", title:"새 미션", how:"첫 문장 읽기"};
  assert.deepEqual(practiceCopy(next), {title:next.title, hint:next.how});
});
