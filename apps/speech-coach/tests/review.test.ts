import test from "node:test";
import assert from "node:assert/strict";
import { DEFAULT_SETTINGS, mergeSettings } from "../src/lib/store.ts";
import { practiceDays, currentStreak, countsAsPracticeDay, manualCredit } from "../src/lib/habit.ts";
test("new profiles start with external analysis and voice disabled",()=>{
  for(const k of ["useStt","voiceOn","useCamera","sendFrames"] as const) assert.equal(DEFAULT_SETTINGS[k],false);
});
test("explicit previous preferences survive",()=>{
  const s=mergeSettings({useStt:true,voiceOn:true,useCamera:true});
  assert.ok(s.useStt&&s.voiceOn&&s.useCamera);
});
test("manual explanations and the calendar use the same elapsed time",()=>{
  for (const seconds of [0, 60, 119, 119.99, 120, 121, 3600]) {
    const day = "2026-01-03";
    const earned = practiceDays([], [{date:day, seconds}]).has(day);
    assert.equal(earned, seconds >= 120);
    assert.equal(countsAsPracticeDay(seconds),earned);
    assert.match(manualCredit(seconds), earned ? /달력과 연속 일수에 포함/ : /2분 미만.*횟수.*연속 일수에는 들어가지 않아요/);
  }
});
test("separate short practices never combine into a qualified day",()=>{
  const logs=[75,75].map(seconds=>({date:"2026-01-01",seconds}));
  assert.equal(practiceDays([],logs).size,0);
});
test("short manual practice cannot extend a streak",()=>{
  assert.equal(practiceDays([],[{date:"2026-01-01",seconds:119}]).size,0);
});
test("manual practice qualifies at two minutes and multiple attempts count once",()=>{
  const days=practiceDays([],["01","02","02"].map(d=>({date:"2026-01-"+d,seconds:120})));
  assert.equal(days.size,2);
  assert.equal(currentStreak(days,"2026-01-02"),2);
});
