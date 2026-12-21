import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { callable, endsWithHonorific, fillName, say, PLACEHOLDER_NAME, type DialogueCtx } from "../src/lib/dialogue.ts";
import { DIALOGUE, type Situation } from "../src/data/yongsuni.ts";
import type { EventScript } from "../src/lib/events.ts";
import { eventLines } from "../src/lib/eventSpeech.ts";
import { addressIn, spokenText, stripMarkup } from "../src/lib/voicePacing.ts";
import { locateAddress, renderAddress } from "../src/lib/voiceAddress.ts";

const greeting = { text: "용훈 님, 제가 첫 청중이 될게요.", emotion: "idle", address: "용훈 님" };

test("이름을 자막에는 띄어 쓰고 합성에서는 끊지 않는다. 임의의 '님'과 발화는 그대로", () => {
  const first = say("greet_first", { name: "용훈", stage: 1, recent: ["greet_first:1:1"] })!;
  assert.equal(first.bubbles[1], greeting.text);
  assert.equal(first.lines[1].address, "용훈 님");
  assert.equal(stripMarkup(spokenText(first.lines[1])), "용훈님 제가 첫 청중이 될게요.");
  assert.match(first.voice, /\[\[pause 0\.3\]\] 용훈님 제가/);
  for (const name of ["용훈님", "용훈 님"]) {
    const repeat = say("greet_first", { name, stage: 1, recent: ["greet_first:1:1"] })!;
    assert.deepEqual(repeat.bubbles, first.bubbles);
    assert.equal(repeat.voice, first.voice);
  }
  for (const sit of ["greet_4", "farewell"] as const) {
    const line = say(sit, { stage: 2, name: "용훈" })!;
    assert.match(stripMarkup(spokenText(line.lines[0])), /^용훈님 [가-힣]/);
    assert.match(line.voice, /\. \[\[pause 0\.3\]\]/);
  }
  assert.equal(addressIn("{topic}", "용훈 님, 발표", "용훈"), undefined);
  assert.equal(addressIn("{name} 님", "교수님, 먼저", "용훈"), undefined);
  assert.equal(addressIn("{nameV}", "용훈아, 다음에", "용훈"), undefined);
  assert.equal(endsWithHonorific("오늘 날씨", "용훈"), false);
  assert.equal(endsWithHonorific("교수님.", "용훈"), false);
  const [event] = eventLines([{ speaker: "yongsuni", text: "{name} 님, 반가워요." }], 0, "지민");
  assert.equal(spokenText(event), "지민님 반가워요.");
  assert.equal(spokenText({ ...greeting, address: undefined }), greeting.text);
});

function signal(rate: number, gap = 0.22, level = 0.14) {
  const samples = new Float32Array(Math.round((2.6 + gap) * rate));
  for (let i = 0; i < samples.length; i++) {
    const t = i / rate;
    if ((t >= 0.2 && t < 0.8) || (t >= 0.8 + gap && t < 2.5 + gap))
      samples[i] = level * Math.sin(2 * Math.PI * t * 220);
  }
  return samples;
}

test("호칭에만 높낮이·강세, 두 음절 사이의 조용한 여백만 접는다. 원본과 뒷말은 불변", () => {
  for (const rate of [16000, 44100, 48000]) {
    const input = signal(rate);
    const copy = input.slice();
    const plan = locateAddress(greeting, [input], rate)!;
    const output = new Float32Array(input.length - plan.skip);
    renderAddress(input, output, plan);
    assert.deepEqual(input, copy);
    assert.ok(Math.abs(0.22 - plan.skip / rate - 0.065) < 0.011);
    assert.deepEqual(output.subarray(0, plan.start), input.subarray(0, plan.start));
    assert.deepEqual(output.subarray(plan.join + plan.blend), input.subarray(plan.join + plan.blend + plan.skip));
    const note = (a: Float32Array, start: number) => {
      let up = 0, power = 0;
      for (let i = Math.round(rate * start); i < Math.round(rate * (start + 0.2)); i++) {
        if (a[i] <= 0 && a[i + 1] > 0) up++;
        power += a[i] ** 2;
      }
      return { up, power };
    };
    const a = note(output, 0.26), b = note(input, 0.26);
    const db = 10 * Math.log10(a.power / b.power);
    assert.ok(db > 1.8 && db < 2.3);
    assert.ok(a.up > b.up && note(output, 0.54).up < note(input, 0.54).up);
  }
});

test("무음이 짧거나 길 때, 다른 채널의 초성, 지정 쉼, 무음 파일을 자르지 않는다", () => {
  const rate = 16000;
  const x = signal(rate);
  const right = x.slice();
  right.fill(0.009, 0.8 * rate, 1.02 * rate);
  assert.equal(locateAddress(greeting, [x, right], rate)!.skip, 0);
  for (const gap of [0, 0.07, 0.65]) assert.equal(locateAddress(greeting, [signal(rate, gap)], rate)!.skip, 0);
  assert.equal(locateAddress({ ...greeting, text: "용훈 님 [[pause 0.2]] 제가 첫 청중이 될게요." }, [x], rate)!.skip, 0);
  assert.equal(locateAddress({ ...greeting, address: undefined }, [x], rate), null);
  assert.equal(locateAddress(greeting, [new Float32Array(rate)], rate), null);
  assert.equal(locateAddress(greeting, [signal(rate, 0, 0.99)], rate)!.gain, 1);
});

test("문장 안에서 호칭 전의 쉼은 그대로 두고 뒷말까지 억양이 침범하지 않는다", () => {
  const rate = 16000;
  const line = { ...greeting, text: "요즘 용훈 님 발표 듣는 게 좀 기다려져요." };
  const input = new Float32Array(rate * 3).fill(0.15);
  input.fill(0, 0.4 * rate, 0.64 * rate);
  const plan = locateAddress(line, [input], rate)!;
  assert.equal(plan.start, 0.64 * rate);
  assert.ok(plan.end > rate && plan.end < 1.25 * rate);
  assert.equal(plan.skip, 0);
});

const FILLED = { title: "말 속도", value: 300, before: 380, unit: "음절/분", fix: "숨 한 번", topic: "발표", lastIssue: "말 속도", dday: 5, meetDays: 3, mission: "결론 먼저", next: "시선 맞추기", done: "군말 줄이기", qn: 3, stage: "친구", streak: 2 };
const SITUATIONS = [...new Set(Object.values(DIALOGUE).flatMap(t => Object.keys(t)))] as Situation[];

/** 무작위로 고르는 say()를 '아직 안 쓴 줄 먼저' 규칙으로 돌려 그 상황의 줄을 빠짐없이 모은다. */
function everyLine(sit: Situation, ctx: DialogueCtx) {
  const seen = new Map<string, NonNullable<ReturnType<typeof say>>>();
  for (;;) {
    const line = say(sit, { ...ctx, recent: [...seen.keys()] });
    if (!line || seen.has(line.key)) return seen;
    seen.set(line.key, line);
  }
}

test("이름이 없거나 기본값이면 모든 대사에서 부르는 말을 통째로 뺀다", () => {
  for (const name of [PLACEHOLDER_NAME, "발표자 님", "발표자님", " 발표자 ", "", "  "]) {
    for (let stage = 1; stage <= 5; stage++) for (const sit of SITUATIONS)
      for (const mode of [{}, { banmal: true }, { banmal: true, allowVocative: true }]) {
        const named = everyLine(sit, { name: "지민", stage, vars: FILLED, ...mode, allowVocative: mode.banmal });
        const plain = everyLine(sit, { name, stage, vars: FILLED, ...mode });
        assert.deepEqual([...plain.keys()].sort(), [...named.keys()].sort(), `${sit} ${stage}: 이름이 없다고 줄이 사라지면 안 된다`);
        for (const [key, u] of plain) {
          for (const text of [...u.bubbles, stripMarkup(u.voice), ...u.lines.map(l => stripMarkup(l.text))]) {
            assert.doesNotMatch(text, /발표자|[{}]|(^|[\s,])(님|씨)(?=[\s,.!?]|$)|^[,\s]|\s,|\s{2}|^야,/, `${key}: ${text}`);
            assert.match(text, /[가-힣]/, `${key}: 글자 없는 말풍선`);
          }
          assert.ok(u.lines.every(l => !l.address));
          assert.equal(u.bubbles.length, named.get(key)!.bubbles.length);
        }
      }
  }
  const first = everyLine("greet_first", { name: PLACEHOLDER_NAME, stage: 1 });
  assert.deepEqual(first.get("greet_first:1:0")!.bubbles, ["안녕하세요, 발표 코치 용순이예요.", "제가 첫 청중이 될게요."]);
  assert.equal(everyLine("levelup", { name: "", stage: 3 }).get("levelup:3:0")!.bubbles[0], "요즘 발표 듣는 게 좀 기다려져요.");
  assert.equal(everyLine("greet_0", { name: "", stage: 5, banmal: true, allowVocative: true }).get("greet_0:5:0")!.bubbles[0], "오늘 하나만 같이 하자.");
  // 진짜 이름은 그대로 부른다.
  assert.match(everyLine("greet_first", { name: "지민", stage: 1 }).get("greet_first:1:0")!.bubbles[1], /^지민 님, /);
  assert.match(everyLine("greet_0", { name: "지민", stage: 5, banmal: true, allowVocative: true }).get("greet_0:5:0")!.bubbles[0], /^지민아, /);
  // 아·야를 허락하지 않은 진짜 이름이면 그 줄은 여전히 나오지 않는다.
  assert.ok(!everyLine("greet_0", { name: "지민", stage: 5, banmal: true }).has("greet_0:5:0"));
});

test("이벤트 글도 같은 규칙이고, 이름 칸을 채우는 곳은 dialogue.ts 하나다", () => {
  assert.equal(callable("오늘도 오셨네요, {name} 님.", ""), "오늘도 오셨네요.");
  assert.equal(callable("왔네, {nameV}!|{nameV}, 앉아.", PLACEHOLDER_NAME), "왔네!|앉아.");
  assert.equal(callable("{name} 님이 고른 주제", ""), "{name} 님이 고른 주제");
  assert.equal(callable("{name} 님, 반가워요.", "지민"), "{name} 님, 반가워요.");
  assert.equal(fillName("{name} 님, 반가워요.", PLACEHOLDER_NAME), "반가워요.");
  assert.equal(fillName("{name} 님, 반가워요.", "지민님"), "지민 님, 반가워요.");
  const [line] = eventLines([{ speaker: "yongsuni", text: "{name} 님, 반가워요." }], 0, PLACEHOLDER_NAME);
  assert.deepEqual([line.text, line.address], ["반가워요.", undefined]);
  const dir = new URL("../public/events/", import.meta.url);
  for (const file of JSON.parse(readFileSync(new URL("index.json", dir), "utf8")).files) {
    const ev: EventScript = JSON.parse(readFileSync(new URL(file, dir), "utf8"));
    for (let i = 0; i < ev.lines.length; i++) for (const l of eventLines(ev.lines, i, PLACEHOLDER_NAME))
      assert.doesNotMatch(l.text, /발표자 ?님|발표자야/);
  }
  const src = new URL("../src/", import.meta.url);
  for (const file of readdirSync(src, { recursive: true }) as string[]) {
    if (!/\.tsx?$/.test(file) || file.endsWith("dialogue.ts")) continue;
    assert.doesNotMatch(readFileSync(new URL(file.replaceAll("\\", "/"), src), "utf8"), /replace\([^\n]*\\\{name/, `${file}: 이름 칸은 fillName()으로`);
  }
});
