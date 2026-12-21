// 핵심 규칙 시험 — 호감도 · 점수 · 용순이 대사 가드레일 · 이벤트 형식. 날짜는 주입한다.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { applyDecay, applySession, initialHabit, stageFor, floorFor, type HabitState } from "../src/lib/habit.ts";
import { itemScore } from "../src/lib/score.ts";
import { DIALOGUE, FORBIDDEN } from "../src/data/yongsuni.ts";
import { say, vocative, gateEmotion, toneFor, endsWithHonorific, josa, applyJosa } from "../src/lib/dialogue.ts";
import { CRITIQUES } from "../src/data/kb.ts";
import { DEFAULT_SETTINGS, mergeSettings } from "../src/lib/store.ts";
import { contextVars } from "../src/lib/dialogue.ts";
import { toEmotion, assetKeys, EXTERNAL_TO_V4 } from "../src/lib/mascotKeys.ts";
import { mediaErrorMessage } from "../src/lib/sense.ts";
import { EMOTIONS } from "../src/lib/types.ts";
import { liveJudge, localPrep, pickPrep, recheckDelta, videosToEvict } from "../src/lib/loop.ts";
import { reminderDue } from "../src/lib/reminder.ts";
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
  assert.equal(vocative(" "), "", "이름이 없으면 '야'만 남기지 않는다");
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
});

const ALL_VARS = { title: "말 속도", value: 300, before: 340, unit: "음절/분", fix: "한 박자 쉬기", topic: "황화물 전해질", lastIssue: "말 속도", dday: 5, mission: "결론 먼저", next: "시선 맞추기", done: "군말 줄이기" };
const SITS = [...new Set(Object.values(DIALOGUE).flatMap((t) => Object.keys(t)))] as any[];

test("호칭 뒤 쉼 금지: 대사 풀 표기 · 실제 나오는 음성 글 모두 '님/씨/이름' 바로 뒤에 [[pause]] 없음", () => {
  const AFTER = /(님|씨|\{name\}|\{nameV\}|용훈|용훈아)[.,!?…~]*\s*\[\[pause/;
  for (const t of Object.values(DIALOGUE))
    for (const set of Object.values(t)) for (const v of set!.voice ?? []) if (v) assert.ok(!AFTER.test(v), `호칭 뒤 쉼: ${v}`);
  for (let stage = 1; stage <= 5; stage++)
    for (const sit of SITS)
      for (let k = 0; k < 12; k++) {
        const u = say(sit, { stage, name: "용훈", vars: ALL_VARS, banmal: true });
        if (u) assert.ok(!AFTER.test(u.voice), `호칭 뒤 쉼 (${sit} ${stage}): ${u.voice}`);
      }
  assert.ok(endsWithHonorific("오늘도 오셨네요, 용훈 님.", "용훈") && endsWithHonorific("왔네, 용훈아!", "용훈"));
  assert.ok(!endsWithHonorific("결론 한 문장부터 해요.", "용훈"));
});

test("줄 감정: 지원 감정만 · 세기 0.5–1.5 · 인사는 1단계가 5단계보다 차분 · 지적 tonedown · 칭찬 happy · 같은 줄 = 같은 값", () => {
  const OK = ["normal", "happy", "sad", "angry", "whisper", "toneup", "tonedown"];
  for (let stage = 1; stage <= 5; stage++)
    for (const sit of SITS)
      for (const key of ["", "a:1:0", "b:3:2", "greet_0:5:1"]) {
        const t = toneFor(sit, stage, key);
        assert.ok(OK.includes(t.preset) && t.intensity >= 0.5 && t.intensity <= 1.5, `${sit} ${stage} ${JSON.stringify(t)}`);
      }
  assert.equal(toneFor("greet_0", 1).preset, "normal");
  assert.equal(toneFor("greet_0", 5).preset, "happy");
  assert.ok(toneFor("greet_0", 5).intensity > toneFor("greet_0", 1).intensity);
  assert.equal(toneFor("critique", 3).preset, "tonedown");
  assert.equal(toneFor("praise_met", 3).preset, "happy");
  assert.equal(toneFor("comeback_intro", 3).preset, "tonedown");
  assert.equal(toneFor("comeback_done", 3).preset, "happy");
  assert.deepEqual(toneFor("praise_met", 3, "x:1:0"), toneFor("praise_met", 3, "x:1:0"));
  const spread = new Set(["p:3:0", "p:3:1", "p:3:2", "p:3:3"].map((k) => toneFor("praise_met", 3, k).intensity));
  assert.ok(spread.size > 1, "줄마다 세기가 조금씩 다르다");
  const u = say("critique", { stage: 2, name: "용훈", vars: ALL_VARS })!;
  assert.ok(u.voice.startsWith(`[[tone ${u.tone.preset} ${u.tone.intensity}]]`) && u.voice.endsWith("[[/]]"));
});

test("말 풀림: 단계 전환 직후엔 이전 말투가 섞이고 · 반말 끄면 3단계에서 멈춘다 · 말 놓기 장면 템플릿 형식", async () => {
  const { speechBlend } = await import("../src/lib/habit.ts");
  assert.ok(speechBlend(260) > 0.6 && speechBlend(300) === 0 && speechBlend(10) === 0);
  let prev = 0;
  for (let i = 0; i < 60; i++) if (say("greet_0", { stage: 4, name: "용훈", banmal: true, blendPrev: 0.7 })!.key.includes(":3:")) prev++;
  assert.ok(prev > 10 && prev < 60);
  for (let i = 0; i < 20; i++) assert.ok(!/:(4|5):/.test(say("greet_0", { stage: 5, name: "용훈", banmal: false })!.key));
  // 숨은 장면: 형식 통과 · 등록됨 · 호감도 4단계 + 연습 연속 5일이 쌓였을 때 연습 끝(리포트)에서만 · 한 번만 · 홈 목록에 미리 안 뜬다
  const t = JSON.parse(readFileSync(new URL("../public/events/evt_banmal_moment.json", import.meta.url), "utf8"));
  assert.deepEqual(validateEvent(t), []);
  const idx = JSON.parse(readFileSync(new URL("../public/events/index.json", import.meta.url), "utf8"));
  assert.ok(idx.files.includes("evt_banmal_moment.json"));
  assert.ok(!JSON.stringify(t).includes("더미"));
  const base: EventContext = { now: new Date("2026-12-16T23:30:00"), stage: 4, temperature: "warm" as any, unlocked: [], seen: {}, daysAway: 0, newStageReached: null, streak: 5, affinity: 300, milestones: {}, point: "report", canAskBanmal: true };
  assert.equal(pickEvents([t], base).show?.id, t.id);
  assert.equal(pickEvents([t], { ...base, canAskBanmal: false }).show, null);
  assert.equal(pickEvents([t], { ...base, streak: 4 }).show, null);
  assert.equal(pickEvents([t], { ...base, stage: 3 }).show, null);
  assert.equal(pickEvents([t], { ...base, point: "home" }).show, null);
  assert.equal(pickEvents([t], { ...base, seen: { [t.id]: "2026-12-10" } }).show, null);
});

test("조사: 슬롯 바로 뒤 조사는 {~조사} 로만 · 받침 따라 은/는 · 이/가 · 을/를 · 이면/면 · 이었/였 · 이야/야 · 으로/로", () => {
  const RAW = /\{\w+\}(은|는|이|가|을|를|과|와|으로|로|였|이었|이에요|예요|이야|야|이면|면|이라|라)/;
  for (const t of Object.values(DIALOGUE))
    for (const set of Object.values(t)) for (const x of [...set!.lines, ...(set!.voice ?? [])]) if (x) assert.ok(!RAW.test(x), `슬롯 뒤 맨 조사: ${x}`);
  assert.equal(applyJosa("말 속도{~은}"), "말 속도는");
  assert.equal(applyJosa("긴 멈춤{~은}"), "긴 멈춤은");
  assert.equal(applyJosa("군말 (음·어·그){~은}"), "군말 (음·어·그)은");
  assert.equal(applyJosa("300{~이면}"), "300이면");
  assert.equal(applyJosa("2{~이면}"), "2면");
  assert.equal(applyJosa("60%{~이야}"), "60%야");
  assert.equal(applyJosa("300음절/분{~이었}어요"), "300음절/분이었어요");
  assert.equal(applyJosa("−40dBFS{~이야}"), "−40dBFS야");
  assert.equal(josa("서울", "으로"), "로");
  assert.equal(josa("집", "으로"), "으로");
  assert.equal(josa("나", "을"), "를");
  assert.throws(() => josa("나", "께서"));
  // 실제 항목 이름 · 단위 전부로 돌려도 {~ 가 남지 않고 '받침 없는 말 + 은' 같은 어긋남이 없다
  for (const c of CRITIQUES)
    for (let stage = 1; stage <= 5; stage++)
      for (const sit of ["critique", "praise_met", "praise_improved"] as any[])
        for (let k = 0; k < 8; k++) {
          const u = say(sit, { stage, name: "용훈", banmal: true, vars: { ...ALL_VARS, title: c.title, unit: c.threshold?.unit ?? "" } });
          if (!u) continue;
          const all = u.bubbles.join(" ") + " " + u.voice;
          assert.ok(!all.includes("{~"), all);
          const i = all.indexOf(c.title + (applyJosa(c.title + "{~은}").slice(c.title.length) === "은" ? "는" : "은"));
          assert.equal(i, -1, `조사 어긋남 ${c.title}: ${all}`);
        }
});

test("설정 기본값: {topic}·{dday} 가 채워져 맥락 줄이 켜지고 · 비우면 맥락 없는 줄로", () => {
  assert.equal(DEFAULT_SETTINGS.researchTopic, "전고체 건식 양극 DEM·DFT");
  assert.equal(DEFAULT_SETTINGS.talkDate, "2026-12-29");
  const on = contextVars({ topic: DEFAULT_SETTINGS.researchTopic, talkDate: DEFAULT_SETTINGS.talkDate, today: "2026-12-16" });
  assert.equal(on.topic, "전고체 건식 양극 DEM·DFT");
  assert.equal(on.dday, 13);
  assert.equal(on.meetDays, 4); // 12-20 모임은 따로 · dday 와 섞지 않는다
  const off = contextVars({ topic: "", talkDate: "", today: "2026-12-25" }); // 모임도 지난 날
  assert.ok(!("topic" in off) && !("dday" in off));
  assert.ok(!("meetDays" in contextVars({ today: "2026-12-21" })) && !("meetDays" in contextVars({ today: "2026-12-10" })));
  let ctxHit = 0;
  for (let i = 0; i < 200; i++) {
    const u = say("greet_0", { stage: 5, name: "용훈", banmal: true, vars: on })!;
    if (u.bubbles.join(" ").includes("13일") || u.bubbles.join(" ").includes("4일")) ctxHit++;
    const v = say("greet_0", { stage: 5, name: "용훈", banmal: true, vars: off })!;
    assert.ok(!/\d+일 남/.test(v.bubbles.join(" ")) && !v.bubbles.join(" ").includes("{"), v.bubbles.join(" "));
  }
  assert.ok(ctxHit > 0, "값이 있으면 맥락 줄이 나온다");
});

test("오늘 소재: 목소리 메타는 1줄 이하 · 긴 숫자(잡 번호·수치) 없음 · 모임 줄은 {meetDays} 로만 · 보고서 말투 없음", () => {
  const all = Object.values(DIALOGUE).flatMap((t) => Object.values(t).flatMap((x) => [...x!.lines]));
  assert.ok(all.filter((l) => /목소리/.test(l) && /골랐|고른/.test(l)).length <= 1);
  for (const l of all) assert.ok(!/\d{4,}|잡 ?번호|job/i.test(l), l);
  for (const l of all) if (/데이너스|모임/.test(l)) assert.ok(l.includes("{meetDays}"), `모임 줄은 날짜 슬롯과 함께: ${l}`);
  assert.ok(all.some((l) => l.includes("주간보고")) && all.some((l) => l.includes("검사기")) && all.some((l) => l.includes("REIL")));
});

test("마스코트 키: 외부 PNG 키 → v4 표정 · v4 키는 그대로 · 모르는 키는 idle · 그림 후보 첫째는 v4 키", () => {
  for (const e of EMOTIONS) {
    assert.equal(toEmotion(e), e);
    assert.equal(assetKeys(e)[0], e);
  }
  for (const [k, e] of Object.entries(EXTERNAL_TO_V4)) assert.equal(toEmotion(k), e);
  for (const k of ["waiting", "shy", "sulky", "affectionate", "cheering"]) assert.ok(k in EXTERNAL_TO_V4, k);
  assert.equal(toEmotion("dancing"), "idle");
  assert.equal(toEmotion(undefined), "idle");
  assert.ok(assetKeys("cheer").includes("cheering") && assetKeys("worried").includes("sulky"));
  assert.ok(assetKeys("thinking").includes("idle"), "별칭 그림도 없으면 idle 그림이라도");
  assert.deepEqual(validateEvent({ id: "evt_x", formatVersion: 1, title: "t", trigger: { type: "manual" }, lines: [{ speaker: "yongsuni", emotion: "shy", text: "a" }] }), []);
  assert.ok(validateEvent({ id: "evt_x", formatVersion: 1, title: "t", trigger: { type: "manual" }, lines: [{ speaker: "yongsuni", emotion: "dancing", text: "a" }] }).length > 0);
});

test("권한·장치: 거부 · 없음 · 사용 중 · 보안 연결 아님 → 앱이 안 멈추고 안내 문구", () => {
  assert.match(mediaErrorMessage({ name: "NotAllowedError" }, "mic"), /권한/);
  assert.match(mediaErrorMessage({ name: "NotFoundError" }, "camera"), /찾지 못했어요.*목소리만/);
  assert.match(mediaErrorMessage({ name: "NotReadableError" }, "mic"), /다른 앱/);
  assert.match(mediaErrorMessage(null, "mic"), /https/);
  assert.match(mediaErrorMessage(new Error("x"), "mic"), /권한을 확인/);
});

test("설정 마이그레이션: 빈 값으로 저장된 topic·발표일은 기본값 · 직접 넣은 값은 그대로 · 다른 설정은 보존", () => {
  const old = mergeSettings({ researchTopic: "", talkDate: "  ", name: "용훈", voiceVolume: 0.5 });
  assert.equal(old.researchTopic, "전고체 건식 양극 DEM·DFT");
  assert.equal(old.talkDate, "2026-12-29");
  assert.equal(old.name, "용훈");
  assert.equal(old.voiceVolume, 0.5);
  const mine = mergeSettings({ researchTopic: "Nd 계면 산화", talkDate: "2027-01-15" });
  assert.equal(mine.researchTopic, "Nd 계면 산화");
  assert.equal(mine.talkDate, "2027-01-15");
  assert.equal(mergeSettings(null).researchTopic, DEFAULT_SETTINGS.researchTopic);
  for (const e of Object.values(EXTERNAL_TO_V4)) assert.ok((EMOTIONS as readonly string[]).includes(e), `별칭 대상이 v4 키가 아님: ${e}`);
});

const SNAP = { t: 30, rmsDb: -30, speaking: true, level: 0.5, pace20s: 300, fillersLastMin: 2, facing: true, facePresent: true, silenceSec: 0, interim: "", sttOk: true };

test("루프 ② 발표 중 가벼운 판단: 태도·끊김·흐름 · 못 잰 건 na", () => {
  assert.deepEqual(liveJudge(SNAP, { min: 260, max: 340 }), { attitude: "ok", breaks: "ok", flow: "ok" });
  assert.deepEqual(liveJudge({ ...SNAP, facing: false, silenceSec: 8, pace20s: 420 }, { min: 260, max: 340 }), { attitude: "warn", breaks: "warn", flow: "warn" });
  assert.deepEqual(liveJudge({ ...SNAP, facing: null, pace20s: null }, { min: 260, max: 340 }), { attitude: "na", breaks: "ok", flow: "na" });
  assert.deepEqual(liveJudge(null, { min: 260, max: 340 }), { attitude: "na", breaks: "na", flow: "na" });
});

test("루프 ①④ 준비: 질문 3개 · 어제 피드백이 재점검·질문에 반영 · 주제 없으면 지어내지 않음 · 어제 밤 준비는 오늘 것으로 안 씀", () => {
  const base = { id: "s1", date: "2026-12-16", startedAt: "", talkId: "t", personaId: "advisor", summary: {} as any, findings: [{ id: "C-NOVELTY", severity: "P1", value: null, note: "" }], axes: [], timeline: [], transcript: "", qa: [] } as any;
  const p0 = localPrep({ today: "2026-12-17", topic: "", sessions: [] });
  assert.equal(p0.questions.length, 3);
  assert.equal(p0.topic, null);
  assert.equal(p0.recheck, null);
  const p1 = localPrep({ today: "2026-12-17", topic: "MPM", sessions: [base], feedback: { sessionId: "s1", engine: "mock", at: "", content: [], script: [], attitude: [], nextFocus: "C-WHY-THIS", scope: "" } });
  assert.ok(p1.recheck && p1.recheck.includes("왜") || p1.recheck!.length > 0);
  assert.ok(p1.questions[0].includes("왜 하필"), "어제 피드백의 다음 초점에 걸린 질문이 먼저");
  assert.ok(p1.summaryMission.startsWith("'MPM'을"));
  const night = { date: "2026-12-16", source: "nightly" as const, topic: "DEM", why: "x", questions: ["q"], summaryMission: "m", recheck: null };
  assert.equal(pickPrep(night, p1, "2026-12-17").source, "local");
  const used = pickPrep({ ...night, date: "2026-12-17" }, p1, "2026-12-17");
  assert.equal(used.topic, "DEM");
  assert.equal(used.questions.length, 3, "모자란 질문은 기기 질문으로 채움");
  assert.equal(used.questions[0], "q");
});

test("루프 ④ 재점검 비교 · ③ 영상 한도: 오래된 것부터 지움", () => {
  const mk = (score: number) => ({ axes: [{ axis: "delivery", score, items: [{ id: "D-PACE", value: 1, score }] }] }) as any;
  assert.deepEqual(recheckDelta([mk(60), mk(90)], "D-PACE"), { before: 60, after: 90 });
  assert.equal(recheckDelta([mk(60)], "D-PACE"), null);
  const items = [{ key: "a", bytes: 300, at: "2026-12-01" }, { key: "b", bytes: 300, at: "2026-12-02" }, { key: "c", bytes: 300, at: "2026-12-03" }];
  assert.deepEqual(videosToEvict(items, 200, 1000), ["a"]);
  assert.deepEqual(videosToEvict(items, 0, 1000), []);
});

test("리마인더: 하루 1회 · 정한 시각 이후 · 오늘 했으면 안 부름 · 끄면 안 부름 · 쉰 날 따라 말이 바뀜", () => {
  const r = { now: new Date("2026-12-17T21:00:00"), today: "2026-12-17", on: true, hour: 20, practicedToday: false, lastPracticeDate: "2026-12-16", lastRemindDate: null };
  assert.deepEqual(reminderDue(r), { due: true, situation: "remind_0" });
  assert.equal(reminderDue({ ...r, now: new Date("2026-12-17T19:00:00") }).due, false);
  assert.equal(reminderDue({ ...r, practicedToday: true }).due, false);
  assert.equal(reminderDue({ ...r, on: false }).due, false);
  assert.equal(reminderDue({ ...r, lastRemindDate: "2026-12-17" }).due, false);
  assert.equal(reminderDue({ ...r, lastPracticeDate: "2026-12-14" }).situation, "remind_2");
  assert.equal(reminderDue({ ...r, lastPracticeDate: "2026-12-01" }).situation, "remind_4");
  for (let stage = 1; stage <= 5; stage++)
    for (const sit of ["remind_0", "remind_2", "remind_4"] as any[]) {
      const with_ = say(sit, { stage, name: "용훈", banmal: true, vars: { topic: "MPM", qn: 3 } });
      const without = say(sit, { stage, name: "용훈", banmal: true });
      assert.ok(with_ && without, `${sit} ${stage}: 준비가 없어도 부를 줄이 있다`);
      assert.ok(!/\{/.test(without!.bubbles.join(" ")));
      for (const w of ["왜 안", "또 안", "벌써", "실망", "후회"]) assert.ok(!with_!.bubbles.join(" ").includes(w), w);
    }
});

test("몰입: 시스템 문장 없음 · 같은 묶음 안 중복 줄 없음 · 모든 상황이 1단계에 있음(뒤로 물러날 자리) · 최근 줄 반복 피하기", () => {
  const SYS = ["오류", "에러", "사용자님", "시스템", "데이터를", "로딩", "알림:", "처리되었", "완료되었"];
  for (const [lv, t] of Object.entries(DIALOGUE))
    for (const [sit, set] of Object.entries(t)) {
      for (const l of set!.lines) for (const w of SYS) assert.ok(!l.includes(w), `${lv} ${sit}: ${l}`);
      assert.equal(new Set(set!.lines).size, set!.lines.length, `${lv} ${sit} 중복`);
    }
  for (const sit of SITS) assert.ok(DIALOGUE[1][sit as keyof (typeof DIALOGUE)[1]], `1단계에 ${sit} 없음`);
  const recent: string[] = [];
  for (let i = 0; i < 12; i++) {
    const u = say("greet_0", { stage: 3, name: "용훈", recent: recent.slice(-5) })!;
    assert.ok(!recent.slice(-1).includes(u.key), "바로 앞 줄 반복");
    recent.push(u.key);
  }
});
