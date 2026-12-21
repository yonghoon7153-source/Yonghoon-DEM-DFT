// 습관 점수와 오늘의 상태 — 날짜는 주입한다.
import { test } from "node:test";
import assert from "node:assert/strict";
import { addDays, applySession, COMEBACK_MISSION, initialHabit, measurable, missionMet, MISSIONS, pickMission, shortNote, todayState } from "../src/lib/habit.ts";
import { savedMeasurement, usable, type Measurement } from "../src/lib/coachingChoice.ts";
import { liveJudge, liveMetrics } from "../src/lib/loop.ts";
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
const answer = (durationSec: number, fillersFirst5s: number | null = 0): QAAnswer => ({ questionId: "q", question: "q", durationSec, transcript: "네", fillersFirst5s });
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
    for (const r of weak) for (const missionId of [before, undefined]) // 오늘의 미션으로 했거나 자유 연습
      assert.equal(pickMission([{ ...r, date, missionId }], date, false).id, before, date);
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

// ── 측정 방식 ──
const MODES: Record<string, Measurement> = {
  mic: { camera: false, speech: false }, camera: { camera: true, speech: false },
  speech: { camera: false, speech: true }, all: { camera: true, speech: true },
};
/** 그 방식으로 가장 잘한 연습. 켜지 않은 것은 센서가 값을 비워 둔다. */
const best = (by: Measurement, o: Partial<SessionRecord> = {}): SessionRecord => session({
  summary: summary({
    ...(by.speech ? {} : { sttAvailable: false, syllablesPerMin: null, fillersPerMin: null, hookInFirstMinute: null }),
    ...(by.camera ? {} : { camAvailable: false, cameraFacingPct: null, facePresentPct: null }),
  }),
  qa: [answer(40, by.speech ? 0 : null), answer(45, by.speech ? 0 : null)], ...o,
});

test("미션마다 적어 둔 필요한 기기가 실제 채점과 같다", () => {
  for (const [mode, by] of Object.entries(MODES)) for (const m of [...MISSIONS, COMEBACK_MISSION])
    assert.equal(missionMet(m, best(by)), measurable(m, by), `${mode} ${m.id}`);
});

test("오늘의 미션은 어떤 방식을 골라도 그 방식으로 이룰 수 있다", () => {
  for (const [name, by] of Object.entries(MODES)) for (const weak of [false, true]) {
    const mode = `${name}${weak ? " 약한 항목 있음" : ""}`;
    const days: string[] = [];
    let log: SessionRecord[] = [];
    for (let i = 0, date = "2026-09-01"; i < 120; i++, date = addDays(date, 1)) {
      const m = pickMission(log, date, false, by);
      const r = best(by, { date, missionId: m.id });
      assert.equal(missionMet(m, r), true, `${mode} ${date} ${m.id}`);
      if (weak && i % 2) r.summary = { ...r.summary, pitchStdSemitones: 0.5, longPausesPer3Min: 6, fillersPerMin: by.speech ? 12 : null, cameraFacingPct: by.camera ? 10 : null };
      log = [...log, r];
      days.push(m.id);
    }
    const same = days.some((id, i) => i > 1 && id === days[i - 1] && id === days[i - 2]);
    assert.equal(same, false, `${mode}: 같은 미션 3일 연속`);
    const audience = days.map((id) => MISSIONS.find((m) => m.id === id)!.audience);
    for (let i = 6; i < days.length; i++) assert.ok(audience.slice(i - 6, i + 1).filter(Boolean).length >= 2, `${mode} ${i}: 7일 중 청중 미션`);
    if (!weak) assert.equal(new Set(days).size, MISSIONS.filter((m) => measurable(m, by)).length, `${mode}: 돌아가며 나온다`);
  }
});

test("이틀 내리 여러 미션을 해서 남는 게 없어도 잴 수 있는 미션을 준다", () => {
  for (const by of Object.values(MODES)) {
    const all = MISSIONS.filter((m) => measurable(m, by));
    const log = [-2, -1].flatMap((n) => all.map((m) => best(by, { date: addDays(today, n), missionId: m.id })));
    const got = pickMission(log, today, false, by);
    assert.ok(got && measurable(got, by), JSON.stringify(by));
  }
});

test("처음 본 미션은 측정 방식을 무엇으로 골라도, 연습한 뒤에도 그대로다", () => {
  const none = savedMeasurement({ flags: {}, settings: { useCamera: true, useStt: true } as never });
  for (let i = 0; i < 40; i++) {
    const date = addDays("2026-12-01", i), seen = pickMission([], date, false, none);
    for (const [mode, by] of Object.entries(MODES)) {
      assert.ok(measurable(seen, by), `${date} ${mode}`);
      const after = pickMission([best(by, { date, missionId: seen.id, missionMet: true })], date, false, by);
      assert.equal(after.id, seen.id, `${date} ${mode}`);
    }
  }
});

test("연습한 미션을 새 방식으로 잴 수 없으면 잴 수 있는 미션으로 바꾼다", () => {
  const filler = session({ missionId: "m-filler" });
  assert.equal(pickMission([filler], today, false, MODES.all).id, "m-filler");
  assert.ok(measurable(pickMission([filler], today, false, MODES.mic), MODES.mic));
  // 오늘 두 가지를 했으면 나중 것을 따른다.
  assert.equal(pickMission([filler, session({ missionId: "m-mono" })], today, false, MODES.all).id, "m-mono");
  assert.equal(pickMission([session({ missionId: "m-mono" }), filler], today, false, MODES.mic).id, "m-mono");
  assert.equal(pickMission([filler], today, true, MODES.mic).id, "m-comeback");
});

test("저장한 측정 방식은 고른 뒤에만 쓰고, 받아쓰기가 없는 브라우저는 말속도를 잴 수 없다고 본다", () => {
  const env = globalThis as unknown as { window?: unknown };
  const old = Object.getOwnPropertyDescriptor(globalThis, "window");
  const settings = { useCamera: true, useStt: true } as never;
  try {
    env.window = { webkitSpeechRecognition: class {} };
    assert.deepEqual(savedMeasurement({ flags: {}, settings }), MODES.mic);
    assert.deepEqual(savedMeasurement({ flags: { "measurement:v1": true }, settings }), MODES.all);
    assert.deepEqual(savedMeasurement({ flags: { "measurement:v1": true }, settings: { useCamera: false, useStt: true } as never }), MODES.speech);
    assert.deepEqual(usable(MODES.camera), MODES.camera);
    env.window = {};
    assert.deepEqual(savedMeasurement({ flags: { "measurement:v1": true }, settings }), MODES.camera);
    assert.deepEqual(usable(MODES.speech), MODES.mic);
  } finally {
    if (old) Object.defineProperty(globalThis, "window", old); else delete env.window;
  }
});

test("연습 화면에는 그 방식으로 값이 나올 지표만 남긴다", () => {
  const goal = { min: 260, max: 340 };
  for (const mic of [true, false]) for (const [mode, by] of Object.entries(MODES)) {
    const speech = by.speech && mic;
    const snap = { t: 60, rmsDb: mic ? -30 : null, speaking: mic, level: 0.1, pace20s: speech ? 300 : null, fillersLastMin: speech ? 1 : null, facing: by.camera ? true : null, facePresent: by.camera ? true : null, silenceSec: 0, interim: "", sttOk: speech };
    const shown = liveMetrics({ mic, ...by });
    const filled = Object.entries(liveJudge(snap, goal)).filter(([, v]) => v !== "na").map(([k]) => k);
    assert.deepEqual(shown.lamps, filled, `${mode} ${mic}`);
    const values = { pace: snap.pace20s, fillers: snap.fillersLastMin, facing: snap.facing, volume: snap.rmsDb };
    assert.deepEqual(shown.chips, Object.entries(values).filter(([, v]) => v !== null).map(([k]) => k), `${mode} ${mic}`);
  }
  assert.deepEqual(liveMetrics({ mic: true, ...MODES.mic }), { lamps: ["breaks"], chips: ["volume"] });
  assert.equal(liveMetrics({ mic: true, ...MODES.all }).chips.length, 4);
});
