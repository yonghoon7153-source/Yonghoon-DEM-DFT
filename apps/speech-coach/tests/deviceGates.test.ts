// iPhone · iPad 에서는 실기기 시험을 통과한 뒤에 여는 기능. 닫힌 상태와 연 상태를 모두 확인한다.
import { test } from "node:test";
import assert from "node:assert/strict";
import { IOS_OPEN, isIOS, opened } from "../src/lib/deviceGates.ts";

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
