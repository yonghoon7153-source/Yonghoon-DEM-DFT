// iPhone · iPad 에서는 실기기 시험을 통과한 뒤에 여는 기능. 닫힌 상태와 연 상태를 모두 확인한다.
import { test } from "node:test";
import assert from "node:assert/strict";
import { IOS_OPEN, isIOS, opened } from "../src/lib/deviceGates.ts";
import { missingNotice, NO_SPEECH, speechCopy, unavailable, usable } from "../src/lib/coachingChoice.ts";
import type { SessionRecord } from "../src/lib/types.ts";

const MAC = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.1 Safari/605.1.15";
const apple = {
  "iPhone Safari": { userAgent: "Mozilla/5.0 (iPhone; CPU iPhone OS 26_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.1 Mobile/15E148 Safari/604.1", maxTouchPoints: 5 },
  "iPhone Chrome": { userAgent: "Mozilla/5.0 (iPhone; CPU iPhone OS 26_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/143.0.0.0 Mobile/15E148 Safari/604.1", maxTouchPoints: 5 },
  "iPad 모바일 화면": { userAgent: "Mozilla/5.0 (iPad; CPU OS 26_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.1 Mobile/15E148 Safari/604.1", maxTouchPoints: 5 },
  "iPad 데스크톱 화면": { userAgent: MAC, maxTouchPoints: 5 },
};
const others = {
  "Mac Safari": { userAgent: MAC, maxTouchPoints: 0 },
  "Android Chrome": { userAgent: "Mozilla/5.0 (Linux; Android 16; SM-S938N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36", maxTouchPoints: 5 },
  "터치 되는 Windows": { userAgent: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36", maxTouchPoints: 10 },
  "정보 없음": {},
};

test("iPhone 과 iPad 만 골라낸다. Mac 이라고 알려 오는 iPad 는 터치로 가른다", () => {
  for (const [name, device] of Object.entries(apple)) assert.equal(isIOS(device), true, name);
  for (const [name, device] of Object.entries(others)) assert.equal(isIOS(device), false, name);
});

test("닫아 둔 기능은 iPhone · iPad 에서만 닫힌다", () => {
  const closed = { ...IOS_OPEN, spokenQuestions: false };
  for (const [name, device] of Object.entries(apple)) assert.equal(opened("spokenQuestions", device, closed), false, name);
  for (const [name, device] of Object.entries(others)) assert.equal(opened("spokenQuestions", device, closed), true, name);
});

test("시험을 통과해 값을 바꾸면 모든 기기에서 열린다", () => {
  const passed = { ...IOS_OPEN, spokenQuestions: true };
  for (const [name, device] of Object.entries({ ...apple, ...others })) assert.equal(opened("spokenQuestions", device, passed), true, name);
});

test("질문 읽기는 실기기 시험 T1 · T4 결과가 나올 때까지 iPhone 에서 닫혀 있다", () => {
  assert.equal(IOS_OPEN.spokenQuestions, false);
});

test("연습 중 받아쓰기는 T3 · T4 결과가 나올 때까지 지금처럼 열려 있고, 닫으면 iPhone · iPad 만 닫힌다", () => {
  assert.equal(IOS_OPEN.liveSpeech, true);
  const closed = { ...IOS_OPEN, liveSpeech: false };
  for (const [name, device] of Object.entries(apple)) {
    assert.equal(opened("liveSpeech", device), true, name);
    assert.equal(opened("liveSpeech", device, closed), false, name);
  }
  for (const [name, device] of Object.entries(others)) assert.equal(opened("liveSpeech", device, closed), true, name);
});

test("받아쓰기를 닫은 기기는 켜 두었던 설정이 있어도 마이크와 카메라로만 잰다", () => {
  const before = Object.getOwnPropertyDescriptor(globalThis, "window");
  Object.defineProperty(globalThis, "window", { value: { SpeechRecognition: class {} }, configurable: true });
  try {
    assert.deepEqual(usable({ camera: true, speech: true }, false), { camera: true, speech: false });
    assert.deepEqual(usable({ camera: true, speech: true }, true), { camera: true, speech: true });
  } finally {
    if (before) Object.defineProperty(globalThis, "window", before); else delete (globalThis as { window?: unknown }).window;
  }
});

test("받아쓰기를 닫은 기기의 안내는 켤 수 없는 것을 권하거나 보내지 않는 음성을 보낸다고 하지 않는다", () => {
  const open = speechCopy(true), closed = speechCopy(false);
  assert.deepEqual(Object.keys(closed), Object.keys(open));
  const rec = { measurement: { camera: true, speech: false }, summary: { micAvailable: true, camAvailable: true, cameraFacingPct: 80 } as SessionRecord["summary"] };
  const said = [...Object.values(closed), unavailable(rec, false).join(" "),
    ...[true, false].flatMap((camera) => [true, false].map((speech) => missingNotice({ camera, speech }, false)))];
  for (const text of said) assert.doesNotMatch(text, /받아쓰기를 (켜|사용)|받아쓰기와|받아쓰기로|받아쓰기 음성|꺼져|Apple/, text);
  assert.doesNotMatch(closed.first + closed.full, /말속도|군말/);
  assert.equal(missingNotice({ camera: true, speech: true }, false), NO_SPEECH);
  assert.match(unavailable(rec, false).join(" "), new RegExp(NO_SPEECH));
  // 연 기기에서는 예전 안내 그대로
  assert.match(unavailable(rec, true).join(" "), /받아쓰기가 꺼져 있었어요/);
  assert.match(open.fullNote, /받아쓰기 음성은 브라우저에 따라 Google·Apple 등으로 전송될 수 있어요/);
  assert.match(missingNotice({ camera: true, speech: true }, true), /카메라와 받아쓰기를 사용해요/);
});
