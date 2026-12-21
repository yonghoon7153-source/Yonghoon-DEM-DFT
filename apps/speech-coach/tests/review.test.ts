import test from "node:test";
import assert from "node:assert/strict";
import { DEFAULT_SETTINGS, mergeSettings } from "../src/lib/store.ts";
import { practiceDays, currentStreak } from "../src/lib/habit.ts";
test("new profiles start with external analysis and voice disabled",()=>{
  for(const k of ["useStt","voiceOn","useCamera","sendFrames"] as const) assert.equal(DEFAULT_SETTINGS[k],false);
});
test("explicit previous preferences survive",()=>{
  const s=mergeSettings({useStt:true,voiceOn:true,useCamera:true});
  assert.ok(s.useStt&&s.voiceOn&&s.useCamera);
});
test("short manual practice cannot extend a streak",()=>{
  assert.equal(practiceDays([],[{date:"2026-01-01",seconds:119}]).size,0);
});
test("manual practice qualifies at two minutes and multiple attempts count once",()=>{
  const days=practiceDays([],["01","02","02"].map(d=>({date:"2026-01-"+d,seconds:120})));
  assert.equal(days.size,2);
  assert.equal(currentStreak(days,"2026-01-02"),2);
});
