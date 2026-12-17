import { test } from "node:test";
import assert from "node:assert/strict";
import { bridgeBase } from "../src/lib/deployment.ts";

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
