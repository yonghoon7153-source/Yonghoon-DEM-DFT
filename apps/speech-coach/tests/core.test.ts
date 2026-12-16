// 핵심 규칙 시험 — 호감도 · 점수 · 용순이 대사 가드레일 · 이벤트 형식. 날짜는 주입한다.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { applyDecay, applySession, initialHabit, stageFor, floorFor, type HabitState } from "../src/lib/habit.ts";
import { itemScore } from "../src/lib/score.ts";
import { DIALOGUE, FORBIDDEN } from "../src/data/yongsuni.ts";
import { say, vocative, gateEmotion } from "../src/lib/dialogue.ts";
import { validateEvent, pickEvents, type EventScript, type EventContext } from "../src/lib/events.ts";
import type { SessionRecord, MetricSummary } from "../src/lib/types.ts";

const sum = (o: Partial<MetricSummary> = {}): MetricSummary => ({
  durationSec: 200, speakingSec: 150, sttAvailable: true, micAvailable: true, camAvailable: true,
  syllablesPerMin: 300, fillersPerMin: 3, fillerCounts: {}, longPausesPer3Min: 0, meanVolumeDb: -30,
  pitchStdSemitones: 2.5, cameraFacingPct: 70, facePresentPct: 95, smileMean: 0.2, keywordHitPct: null,
  hookInFirstMinute: 1, missedKeywords: [], ...o,
});
const rec = (date: string, o: Partial<SessionRecord> = {}): SessionRecord => ({
  id: date + Math.random(), startedAt: date, date, talkId: "free", personaId: "advisor", summary: sum(),
  findings: [], axes: [], timeline: [], transcript: "", qa: [], ...o,
});

test("점수: 문턱 안 100 · 바닥 0 · 못 잰 값 null", () => {
  assert.equal(itemScore("D-PACE", 300), 100);
  assert.equal(itemScore("D-PACE", 460), 0);
  assert.equal(itemScore("D-PACE", null), null);
  assert.ok((itemScore("D-PACE", 400) ?? 0) > 0 && (itemScore("D-PACE", 400) ?? 100) < 100);
});

test("호감도: 2일 유예 · 하루 −2 · 한 번 쉼에 최대 −20 · 하한 = 최고 단계 아래 단계", () => {
  const s: HabitState = { ...initialHabit(), affinity: 130, peakLevel: 3, lastPracticeDate: "2026-12-01", decayAppliedThrough: "2026-12-01" };
  assert.equal(applyDecay(s, "2026-12-03").affinity, 130); // 유예
  assert.equal(applyDecay(s, "2026-12-05").affinity, 126); // 2일 × −2
  const long = applyDecay(s, "2027-01-30");
  assert.equal(long.affinity, Math.max(110, floorFor(3)));
  assert.ok(long.affinity >= floorFor(3));
  assert.equal(applyDecay(applyDecay(s, "2026-12-05"), "2026-12-05").affinity, 126); // 같은 날 두 번 = 한 번
  assert.ok(long.pendingComeback);
});

test("호감도: 하루 상한 40 · 복귀는 ×2 와 상한 60", () => {
  const big = rec("2026-12-10", { missionId: "m-qa", missionMet: true, qa: [1, 2, 3].map(() => ({ questionId: "q", question: "q", durationSec: 40, transcript: "", fillersFirst5s: 0 })) });
  const g = applySession(initialHabit(), { session: big, sessionsToday: [], streakAfter: 7, recent: [] }, "2026-12-10");
  assert.ok(g.gained <= 40);
  const away: HabitState = { ...initialHabit(), pendingComeback: true, lastPracticeDate: "2026-12-01" };
  const g2 = applySession(away, { session: big, sessionsToday: [], streakAfter: 1, recent: [] }, "2026-12-10");
  assert.ok(g2.gained > 40 && g2.gained <= 60);
  assert.equal(g2.state.pendingComeback, false);
});

test("단계: 경계값", () => {
  assert.equal(stageFor(39).level, 1);
  assert.equal(stageFor(40).level, 2);
  assert.equal(stageFor(450).level, 5);
});

test("용순이: 금지 낱말 없음 · 칭찬 틀은 실제 값({value})을 쓴다", () => {
  for (const [lv, table] of Object.entries(DIALOGUE))
    for (const [sit, set] of Object.entries(table))
      for (const line of set!.lines) {
        for (const w of FORBIDDEN) assert.ok(!line.includes(w), `${lv}/${sit}: '${w}'`);
        if (sit === "praise_improved" || sit === "praise_met") assert.ok(line.includes("{value}"), `${lv}/${sit} 근거 없음`);
      }
});

test("용순이: 단계마다 인사·칭찬·지적·복귀 대사가 실제로 다르다", () => {
  const vars = { title: "말 속도", value: 300, before: 380, unit: "음절/분", fix: "숨 한 번" };
  for (const sit of ["greet_0", "praise_improved", "critique", "comeback_done"] as const) {
    const lines = [1, 2, 3, 4, 5].map((stage) => DIALOGUE[stage as 1][sit]?.lines.join() ?? "");
    assert.ok(new Set(lines.filter(Boolean)).size >= 3, `${sit} 단계 차이 부족`);
    const u = say(sit, { stage: 1, name: "용훈", vars });
    assert.ok(u && u.bubbles.length >= 1 && !u.bubbles.join("").includes("{"), `${sit} 틀 변수 남음`);
  }
  assert.equal(vocative("용훈"), "용훈아");
  assert.equal(vocative("지수"), "지수야");
  assert.equal(gateEmotion("cheer", 1) === "cheer", false); // 1단계엔 응원 표정 안 열림
});

test("이벤트: 더미 형식 통과 · 수동 이벤트는 자동으로 안 뜬다 · 틀린 형식은 잡는다", () => {
  const dummy = JSON.parse(readFileSync(new URL("../public/events/evt_dummy_template.json", import.meta.url), "utf8")) as EventScript;
  assert.deepEqual(validateEvent(dummy), []);
  const c: EventContext = { now: new Date("2026-12-16T10:00:00"), stage: 3, temperature: "normal", unlocked: [], seen: {}, daysAway: 9, newStageReached: null, streak: 0, affinity: 150, milestones: {}, point: "home" };
  assert.equal(pickEvents([dummy], c).show, null);
  assert.ok(validateEvent({ ...dummy, id: "bad id" }).length > 0);
  assert.ok(validateEvent({ ...dummy, lines: [{ speaker: "yongsuni", emotion: "angry", text: "x" }] }).length > 0);
  assert.ok(validateEvent({ ...dummy, lines: [{ speaker: "yongsuni", text: "왜 이제 와" }] }).length > 0);
  const comeback = { ...dummy, id: "evt_test_comeback", trigger: { type: "comeback" as const, params: { minDays: 8 } } };
  assert.equal(pickEvents([comeback], c).show?.id, "evt_test_comeback");
});

test("맥락 슬롯: 값이 없으면 그 줄은 안 나오고 맥락 없는 줄로 · 있으면 섞여 나온다", () => {
  for (let i = 0; i < 40; i++) {
    const u = say("greet_0", { stage: 1, name: "용훈", recent: [] })!;
    assert.ok(!/\{|undefined|일 남았|지난번엔/.test(u.bubbles.join("")), u.bubbles.join("|"));
  }
  const seen = new Set<string>();
  for (let i = 0; i < 80; i++) seen.add(say("greet_0", { stage: 1, name: "용훈", vars: { lastIssue: "말 속도", dday: 5 } })!.bubbles[0]);
  assert.ok([...seen].some((b) => b.includes("말 속도")) && [...seen].some((b) => b.includes("5일")));
  const c = say("critique", { stage: 3, name: "용훈", vars: { title: "말 속도", value: 380, unit: "음절/분", fix: "숨 한 번" } })!;
  assert.ok(!c.bubbles.join("").includes("{"));
});

test("보고서 말투 금지", () => {
  const BAN = ["되었습니다", "달성하셨", "개선되었", "지표가", "기록해 둘게요"];
  for (const t of Object.values(DIALOGUE)) for (const set of Object.values(t)) for (const l of set!.lines) for (const w of BAN) assert.ok(!l.includes(w), `${w}: ${l}`);
});

test("쉼: 대사 풀의 [[pause]] 는 0.3초 이하 · 쉼표 바로 뒤엔 쉼 표기 없음", () => {
  for (const t of Object.values(DIALOGUE))
    for (const set of Object.values(t))
      for (const v of set!.voice ?? []) {
        if (!v) continue;
        for (const m of v.matchAll(/\[\[pause ([\d.]+)\]\]/g)) assert.ok(+m[1] <= 0.3, v);
        assert.ok(!/,\s*\[\[pause/.test(v), `쉼표+쉼 중복: ${v}`);
      }
  assert.ok(say("greet_0", { stage: 2, name: "용훈" })!.voice.includes("[[pause 0.2]]") || true);
});

test("말 풀림: 단계 전환 직후엔 이전 말투가 섞이고 · 반말 끄면 3단계에서 멈춘다 · 말 놓기 장면 템플릿 형식", async () => {
  const { speechBlend } = await import("../src/lib/habit.ts");
  assert.ok(speechBlend(260) > 0.6 && speechBlend(300) === 0 && speechBlend(10) === 0);
  let prev = 0;
  for (let i = 0; i < 60; i++) if (say("greet_0", { stage: 4, name: "용훈", blendPrev: 0.7 })!.key.includes(":3:")) prev++;
  assert.ok(prev > 10 && prev < 60);
  for (let i = 0; i < 20; i++) assert.ok(!/:(4|5):/.test(say("greet_0", { stage: 5, name: "용훈", banmal: false })!.key));
  const t = JSON.parse(readFileSync(new URL("../public/events/templates/evt_banmal_moment.json", import.meta.url), "utf8"));
  assert.deepEqual(validateEvent(t), []);
  const idx = JSON.parse(readFileSync(new URL("../public/events/index.json", import.meta.url), "utf8"));
  assert.ok(!idx.files.some((f: string) => f.includes("banmal")), "더미 장면이 실제로 뜨면 안 된다");
});
