// 자주 나오는 말은 단계마다 셋 이상이고, 연습 중에는 짧은 한 줄만 말한다.
import { test } from "node:test";
import assert from "node:assert/strict";
import { CLOSE_POLITE, COMMON_DIALOGUE, DIALOGUE, type Situation } from "../src/data/yongsuni.ts";
import { COACHING, coachingText, liveLine, type CueKind } from "../src/data/coaching.ts";
import { dialogueTurn, speaksCasually } from "../src/lib/dialogue.ts";
import { everyLine, LINE_VARS } from "./lineVars.ts";

const KINDS = Object.keys(COACHING) as CueKind[];
const LIVE = KINDS.map((k) => `live_${k}` as const);
const OFTEN: Situation[] = ["mission_intro", "praise_improved", "praise_met", "praise_effort", "critique", "before_question", "done_today", ...LIVE];
const STAGES = [1, 2, 3, 4, 5] as const;
const tables = [...Object.values(DIALOGUE), ...Object.values(CLOSE_POLITE)];

test("자주 나오는 말은 단계마다 서로 다른 줄이 셋 이상이다. 가까운 존댓말도 마찬가지다", () => {
  for (const sit of OFTEN) {
    const seen = new Set<string>();
    for (const stage of STAGES) {
      const set = COMMON_DIALOGUE[stage][sit];
      assert.ok(set, `${sit} ${stage}단계가 아래 단계 말을 빌려 쓴다`);
      assert.ok(set.lines.length >= 3, `${sit} ${stage}: ${set.lines.length}줄`);
      assert.equal(new Set(set.lines).size, set.lines.length, `${sit} ${stage}: 같은 줄`);
      seen.add(set.lines.join());
      for (const banmal of [false, true]) {
        const keys = [...everyLine(sit, { stage, name: "지민", banmal, vars: LINE_VARS }).keys()];
        assert.ok(keys.length >= 3, `${sit} ${stage} 반말 ${banmal}: ${keys}`);
      }
    }
    assert.equal(seen.size, 5, `${sit}: 단계마다 말이 달라야 한다`);
  }
});

test("대사에 쓴 틀 변수는 모두 시험용 값이 있다", () => {
  const used = new Set(tables.flatMap((t) => Object.values(t).flatMap((s) => s!.lines.flatMap((l) => l.match(/\{\w+\}/g) ?? []))));
  for (const slot of used) assert.ok(["name", "nameV"].includes(slot.slice(1, -1)) || slot.slice(1, -1) in LINE_VARS, slot);
});

test("한 상황 안에서 높임말이 섞이지 않는다", () => {
  const casualEnd = /(?:해|어|아|(?<!박)자|야|네|지|게|래|줘|돼|다|까|안)[.?!]$/;
  const politeEnd = /(?:요|죠|니다|까요)[.?!]?$/;
  const sentences = (l: string) => l.replace(/\{fix\}|\{~이에요\}|\{~이야\}/g, (m) => (m === "{~이에요}" ? "예요" : m === "{~이야}" ? "야" : "")).split(/\||(?<=[.?!]) /).map((s) => s.trim()).filter(Boolean);
  const polite = [...([1, 2, 3] as const).map((n) => DIALOGUE[n]), ...Object.values(CLOSE_POLITE)];
  for (const t of polite) for (const [sit, set] of Object.entries(t)) for (const l of set!.lines) for (const s of sentences(l))
    assert.ok(!casualEnd.test(s) || politeEnd.test(s), `${sit} 존댓말에 반말: ${s}`);
  for (const t of [DIALOGUE[4], DIALOGUE[5]]) for (const [sit, set] of Object.entries(t)) for (const l of set!.lines) for (const s of sentences(l))
    assert.doesNotMatch(s, politeEnd, `${sit} 반말에 존댓말: ${s}`);
});

test("연습 중 말은 열두 글자 이하 한 줄이고 이름을 부르지 않는다", () => {
  for (const t of tables) for (const sit of [...LIVE, "live_mono"] as const) for (const l of t[sit]?.lines ?? []) {
    assert.ok(l.replace("{keyword}", "").length <= 12, l);
    assert.doesNotMatch(l, /\||\{name|\{(?!keyword\})/, l);
    assert.equal(l.includes("{keyword}"), sit === "live_keyword", l);
  }
});

test("한 연습에서 같은 안내가 다시 나와도 세 번까지는 다른 말이다", () => {
  for (const kind of KINDS) for (const stage of STAGES) for (const banmal of [false, true]) {
    const ctx = dialogueTurn({ stage, name: "지민", banmal });
    const recent: string[] = [];
    for (let i = 0; i < 3; i++) recent.push(liveLine(kind, { ...ctx, recent }, "운영 시간")!.key);
    assert.equal(new Set(recent).size, 3, `${kind} ${stage}`);
    assert.notEqual(liveLine(kind, { ...ctx, recent }, "운영 시간")!.key, recent[2], "바로 앞 줄은 되풀이하지 않는다");
  }
});

test("멈추고 듣는 문장은 짧은 말과 같은 높임말이고 내 핵심어를 소리로 읽지 않는다", () => {
  for (const kind of KINDS) {
    assert.match(coachingText(kind), /요[.?]$/);
    assert.doesNotMatch(coachingText(kind, true), /요[.?]/);
    for (const casual of [false, true]) assert.doesNotMatch(coachingText(kind, casual), /[{}]|운영 시간/);
  }
  assert.equal(liveLine("keyword", { stage: 1, name: "지민" }), null, "핵심어가 없으면 짧은 말도 없다");
  assert.match(liveLine("keyword", { stage: 1, name: "지민" }, "운영 시간")!.bubbles[0], /‘운영 시간’/);
  for (const [stage, banmal, blendPrev, casual] of [[4, true, 0, true], [4, true, 1, false], [5, true, 1, true], [5, false, 0, false], [3, true, 0, false]] as const) {
    const ctx = { stage, name: "지민", banmal, blendPrev };
    assert.equal(speaksCasually(ctx), casual, JSON.stringify(ctx));
    for (const u of everyLine("live_fast", ctx).values()) assert.equal(+u.key.split(":")[1] >= 4, casual, u.key);
  }
});
