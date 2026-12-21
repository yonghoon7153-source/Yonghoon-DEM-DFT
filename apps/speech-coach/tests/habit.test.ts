// 습관 점수와 오늘의 상태 — 날짜는 주입한다.
import { test } from "node:test";
import assert from "node:assert/strict";
import { applySession, initialHabit, missionMet, MISSIONS, pickMission, shortNote, todayState } from "../src/lib/habit.ts";
import type { MetricSummary, QAAnswer, SessionRecord } from "../src/lib/types.ts";

const today = "2026-12-22";
const summary = (o: Partial<MetricSummary> = {}): MetricSummary => ({
  durationSec: 152, speakingSec: 120, sttAvailable: true, micAvailable: true, camAvailable: true,
  syllablesPerMin: 300, fillersPerMin: 2, fillerCounts: {}, longPausesPer3Min: 0, meanVolumeDb: -30,
  pitchStdSemitones: 3, cameraFacingPct: 80, facePresentPct: 95, smileMean: 0.2, keywordHitPct: null,
  hookInFirstMinute: 1, missedKeywords: [], ...o,
});
const session = (o: Partial<SessionRecord> = {}): SessionRecord => ({
  id: "s", startedAt: today, date: today, talkId: "free", personaId: "advisor", summary: summary(),
  findings: [], axes: [], timeline: [], transcript: "", qa: [], ...o,
});
const answer = (durationSec: number, fillersFirst5s = 0): QAAnswer => ({ questionId: "q", question: "q", durationSec, transcript: "네", fillersFirst5s });
const mission = (id: string) => MISSIONS.find((m) => m.id === id)!;
const reasons = (r: SessionRecord) => applySession(initialHabit(), { session: r, sessionsToday: [], streakAfter: 1, recent: [] }, today).parts.map((p) => p.reason);

test("질문에 답하지 않은 2분 32초 연습은 '연습 완료'이고 미션을 이뤘다고 하지 않는다", () => {
  const r = session({ missionId: "m-qa" });
  r.missionMet = missionMet(mission("m-qa"), r);
  assert.equal(r.missionMet, false);
  assert.deepEqual(reasons(r), ["오늘 연습 완료", "연속 1일"]);
  assert.equal(todayState([r], [], today, "m-qa"), "practiced");
});

test("미션 목표까지 이뤄야 '미션 완료'다", () => {
  const r = session({ missionId: "m-qa", qa: [answer(40), answer(45)] });
  r.missionMet = missionMet(mission("m-qa"), r);
  assert.equal(r.missionMet, true);
  assert.ok(reasons(r).includes("미션 목표 달성"));
  assert.equal(todayState([r], [], today, "m-qa"), "met");
});

test("화면에 보이는 미션을 오늘 이뤘을 때만 '미션 완료'다", () => {
  const met = session({ missionId: "m-pace", missionMet: true });
  assert.equal(todayState([met], [], today, "m-qa"), "practiced"); // 다른 미션
  assert.equal(todayState([{ ...met, date: "2026-12-21" }], [], today, "m-pace"), "open"); // 어제
  assert.equal(todayState([{ ...met, date: "2026-12-21" }, session()], [], today, "m-pace"), "practiced"); // 어제 이룬 미션, 오늘은 연습만
  assert.equal(todayState([{ ...met, summary: summary({ durationSec: 119 }) }], [], today, "m-pace"), "open"); // 2분 미만
  assert.equal(todayState([], [{ date: today, seconds: 120 }], today, "m-qa"), "practiced"); // 수동 연습
  assert.equal(todayState([], [{ date: today, seconds: 119 }], today, "m-qa"), "open");
  assert.equal(todayState([], undefined, today, "m-qa"), "open");
});

test("오늘의 미션은 연습한 뒤에도 바뀌지 않는다", () => {
  const weak = [
    session({ missionId: "m-qa", qa: [answer(200), answer(200)] }),
    session({ missionId: "m-qa-first", qa: [answer(40, 9)] }),
  ];
  for (let day = 1; day <= 28; day++) {
    const date = `2026-12-${String(day).padStart(2, "0")}`;
    const before = pickMission([], date, false).id;
    for (const r of weak) assert.equal(pickMission([{ ...r, date }], date, false).id, before, date);
  }
  // 어제까지의 약한 항목은 계속 본다.
  const past = ["2026-12-20", "2026-12-21"].map((date) => session({ date, missionId: "m-qa", qa: [answer(40), answer(40)], summary: summary({ pitchStdSemitones: 0.4 }) }));
  assert.equal(pickMission(past, today, false).id, "m-mono");
});

test("2분을 못 채운 연습에는 이유를 한 줄로 알려 준다", () => {
  assert.equal(shortNote(105, false), "2분부터 달력과 연속 기록에 들어가요(이번 1분 45초).");
  assert.equal(shortNote(60, false), "2분부터 달력과 연속 기록에 들어가요(이번 1분).");
  assert.equal(shortNote(45, false), "2분부터 달력과 연속 기록에 들어가요(이번 45초).");
  assert.equal(shortNote(0, false), "2분부터 달력과 연속 기록에 들어가요(이번 0초).");
  assert.ok(shortNote(119, false));
  assert.equal(shortNote(120, false), null); // 들어간 연습
  assert.equal(shortNote(105, true), null); // 그날 다른 연습으로 이미 채움
});
