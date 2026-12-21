import assert from "node:assert/strict";
import test from "node:test";
import { coach } from "../src/data/coaching.ts";
import { CRITIQUES } from "../src/data/kb.ts";
import { relatedTips, unavailable } from "../src/lib/coachingChoice.ts";
import { MISSIONS, missionHow, missionMet } from "../src/lib/habit.ts";
import { liveJudge } from "../src/lib/loop.ts";
import { PACE, paceState, speechRate } from "../src/lib/pace.ts";
import { axisScores, itemScore, missingLabel, recheckRates, ruleFindings } from "../src/lib/score.ts";
import { spokenMetric } from "../src/lib/spokenFeedback.ts";
import { DEFAULT_SETTINGS, load } from "../src/lib/store.ts";
import type { MetricSummary, SessionRecord } from "../src/lib/types.ts";

const summary = (o: Partial<MetricSummary> = {}): MetricSummary => ({
  durationSec: 105, speakingSec: 60, sttAvailable: true, micAvailable: true, camAvailable: false,
  syllablesPerMin: 300, fillersPerMin: 2, fillerCounts: {}, longPausesPer3Min: 0, meanVolumeDb: -30,
  pitchStdSemitones: 2.5, cameraFacingPct: null, facePresentPct: null, smileMean: null, keywordHitPct: null,
  hookInFirstMinute: 1, missedKeywords: [], ...o,
});
const record = (o: Partial<SessionRecord> = {}): SessionRecord => {
  const s = o.summary ?? summary();
  return { id: "a", startedAt: "", date: "2026-12-20", talkId: "free", personaId: "advisor", summary: s,
    findings: ruleFindings(s, []), axes: axisScores(s, []), timeline: [], transcript: "", qa: [], ...o };
};
const live = { t: 30, rmsDb: -30, speaking: true, level: .5, pace20s: 300, fillersLastMin: 2, facing: true, facePresent: true, silenceSec: 0, interim: "", sttOk: true };

test("빠름의 문턱은 하나다. 칩 · 램프 · 끼어들기 · 점수가 같은 값에서 바뀐다", () => {
  for (const goal of [PACE, { min: 220, max: 300 }])
    for (let v = 150; v <= 500; v++) {
      const state = paceState(v, goal);
      assert.equal(liveJudge({ ...live, pace20s: v }, goal).flow, state === "ok" ? "ok" : "warn", String(v));
      const cue = coach()({ ...live, pace20s: v }, 180, goal.min, goal.max, true)?.kind;
      assert.equal(cue, state === "fast" ? "fast" : state === "ok" ? "good" : undefined, String(v));
      assert.equal(itemScore("D-PACE", v, goal) === 100, state === "ok", String(v));
    }
  const tipBook = CRITIQUES.find(c => c.id === "D-PACE")!.threshold!;
  assert.deepEqual([tipBook.goodMin, tipBook.goodMax, DEFAULT_SETTINGS.paceMin, DEFAULT_SETTINGS.paceMax], [PACE.min, PACE.max, PACE.min, PACE.max]);
  assert.equal(paceState(null, PACE), "na");
});

test("설정에서 바꾼 말속도 목표로 점수 · 미션 · 말하는 처방까지 맞춘다", () => {
  const goal = { min: 220, max: 280 };
  const pace = MISSIONS.find(m => m.id === "m-pace")!;
  const slower = record({ summary: summary({ syllablesPerMin: 240, paceGoal: goal }) });
  assert.equal(missionMet(pace, slower), true);
  assert.equal(missionMet(pace, record({ summary: summary({ syllablesPerMin: 240 }) })), false); // 예전 기록은 기본 목표
  assert.equal(slower.findings.some(f => f.id === "D-PACE"), false);
  assert.ok(record({ summary: summary({ syllablesPerMin: 300, paceGoal: goal }) }).findings.some(f => f.id === "D-PACE"));
  assert.match(missionHow(pace, goal), /220–280음절/);
  assert.equal(missionHow(pace, PACE), pace.how);
  assert.match(spokenMetric("D-PACE", 240, false)!.fix, /이어 말해/);
  assert.match(spokenMetric("D-PACE", 240, false, goal)!.fix, /쉬어/);
});

test("발화 지표는 셀 말이 없으면 미측정, 말한 시간이 모자라거나 값이 터지면 측정 부족", () => {
  assert.equal(speechRate({ syllables: 0, spokenSec: 30, totalSec: 60 }), null);
  assert.equal(speechRate({ syllables: 300, spokenSec: 60, totalSec: 100 })!.pace, 300);
  assert.equal(speechRate({ syllables: 30, spokenSec: 5.9, totalSec: 60 })!.check, "short"); // 9.8%
  assert.equal(speechRate({ syllables: 30, spokenSec: 6, totalSec: 60 })!.check, "ok"); // 10%
  assert.equal(speechRate({ syllables: 600, spokenSec: 60, totalSec: 60 })!.check, "ok");
  assert.equal(speechRate({ syllables: 601, spokenSec: 60, totalSec: 60 })!.check, "over");
  for (const bad of [speechRate({ syllables: 350, spokenSec: 3, totalSec: 105 }), speechRate({ syllables: 601, spokenSec: 60, totalSec: 60 })])
    assert.deepEqual([bad!.pace, bad!.fillers], [null, null]);
});

test("예전 기록의 분당 6943음절은 열 때 비우고, 믿을 수 있는 기록은 건드리지 않는다", () => {
  const broken = record({ summary: summary({ speakingSec: 3, syllablesPerMin: 6943, fillersPerMin: 40 }) });
  assert.ok(broken.findings.some(f => f.id === "D-PACE") && broken.findings.some(f => f.id === "D-FILLER"));
  const fixed = recheckRates(broken);
  assert.deepEqual([fixed.summary.syllablesPerMin, fixed.summary.fillersPerMin, fixed.summary.rateCheck], [null, null, "short"]);
  assert.equal(fixed.findings.some(f => f.id === "D-PACE" || f.id === "D-FILLER"), false);
  assert.deepEqual(fixed.axes.flatMap(a => a.items).filter(i => ["D-PACE", "D-FILLER"].includes(i.id)).map(i => i.score), [null, null]);
  assert.equal(broken.summary.syllablesPerMin, 6943); // 원본은 그대로
  assert.equal(recheckRates(record({ summary: summary({ syllablesPerMin: 700 }) })).summary.rateCheck, "over");
  for (const ok of [record(), record({ summary: summary({ syllablesPerMin: null }) }), record({ summary: summary({ speakingSec: 5, rateCheck: "ok" }) })])
    assert.equal(recheckRates(ok), ok);

  const box = new Map([["rehearsal-lab/v1", JSON.stringify({ sessions: [broken, { id: "partial", summary: {} }, { id: "none" }] })]]);
  Object.defineProperty(globalThis, "localStorage", { configurable: true, value: { getItem: (k: string) => box.get(k) ?? null, setItem: (k: string, v: string) => box.set(k, v) } });
  const { sessions } = load();
  assert.deepEqual(sessions.map(x => x.id), ["a", "partial", "none"]);
  assert.equal(sessions[0].summary.syllablesPerMin, null);
});

test("말속도를 못 잰 결과에는 연습 중 말속도 안내와 숫자를 붙이지 않는다", () => {
  const nudge = (ref: string, text: string) => ({ t: 30, kind: "nudge" as const, ref, text });
  const timeline = [nudge("D-PACE", "조금 빨라졌어요."), nudge("D-PACE", "두 번째"), nudge("D-FILLER", "군말"), nudge("D-PAUSE", "쉼"), { t: 40, kind: "question" as const, ref: "C-WHY-THIS", text: "질문" }];
  assert.deepEqual(relatedTips(record({ timeline })), [{ ref: "D-PACE", text: "조금 빨라졌어요." }, { ref: "D-FILLER", text: "군말" }, { ref: "D-PAUSE", text: "쉼" }]);
  const short = record({ timeline, summary: summary({ syllablesPerMin: null, fillersPerMin: null, rateCheck: "short" }) });
  assert.deepEqual(relatedTips(short).map(x => x.ref), ["D-PAUSE"]);
  assert.match(unavailable(short).join(" "), /측정 부족.*10%/);
  assert.equal(missingLabel(short.summary, "D-PACE"), "측정 부족");
  assert.equal(missingLabel(short.summary, "N-GAZE"), "못 잼");
  const off = record({ timeline, summary: summary({ sttAvailable: false, syllablesPerMin: null, fillersPerMin: null }) });
  assert.doesNotMatch(unavailable(off).join(" "), /측정 부족/);
  assert.equal(missingLabel(off.summary, "D-PACE"), "못 잼");
});
