import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { bridgeBase } from "../src/lib/deployment.ts";
import { CLOSE_POLITE, COMMON_DIALOGUE, DIALOGUE, MISSION_CUES } from "../src/data/yongsuni.ts";
import { PERSONAL_LINES } from "../src/data/personal.ts";
import * as kb from "../src/data/kb.ts";
import * as coaching from "../src/data/coaching.ts";
import * as personas from "../src/data/personas.ts";
import * as talks from "../src/data/talks.ts";
import { MISSIONS } from "../src/lib/habit.ts";
// @ts-ignore — .mjs
import { privateWords } from "../tools/check_pages.mjs";

test("Pages에서는 빈 주소나 상대 경로로 녹화·리뷰를 보내지 않는다", () => {
  for (const address of ["", "/", "api", "//example.org", "http://example.org", "https://example.org/?id=1"]) {
    assert.throws(() => bridgeBase(address, true), /HTTPS/);
  }
  assert.equal(bridgeBase("https://example.org/bridge/", true), "https://example.org/bridge");
});

test("로컬 Vite 모드에서 같은 출처 프록시와 PC 주소를 유지한다", () => {
  assert.equal(bridgeBase("", false), "");
  assert.equal(bridgeBase("http://127.0.0.1:8787", false), "http://127.0.0.1:8787");
});

test("공개 빌드가 쓰는 글에는 개인 이야기와 내부 출처가 없고, 개인 줄은 개인 판에만 더해진다", () => {
  for (const [name, data] of Object.entries({ COMMON_DIALOGUE, CLOSE_POLITE, MISSION_CUES, MISSIONS, kb, coaching, personas, talks }))
    assert.deepEqual(privateWords(JSON.stringify(data)), [], name);
  const extra = Object.values(PERSONAL_LINES).flatMap(table => Object.values(table!).flat());
  assert.ok(extra.length > 0);
  for (const line of extra) {
    assert.ok(privateWords(line!).length, `공개 빌드 검사가 이 개인 줄을 못 잡는다: ${line}`);
    assert.ok(JSON.stringify(DIALOGUE).includes(line!), `개인 판에 빠진 줄: ${line}`);
    assert.ok(!JSON.stringify(COMMON_DIALOGUE).includes(line!));
  }
  // 개인 줄을 빼도 모든 단계와 상황에 말이 남는다.
  for (const [level, table] of Object.entries(DIALOGUE)) for (const sit of Object.keys(table))
    assert.ok(COMMON_DIALOGUE[+level as 1][sit as "greet_0"]!.lines.length > 0, `${level} ${sit}`);
});

test("공개 묶음 검사는 틀린 묶음을 실제로 멈춘다", () => {
  const out = execFileSync(process.execPath, [fileURLToPath(new URL("../tools/check_pages.mjs", import.meta.url)), "--selftest"], { encoding: "utf8" });
  assert.match(out, /selftest: 정상 1 · 틀린 묶음 \d+개 모두 확인/);
});
