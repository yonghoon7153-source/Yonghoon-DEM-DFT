import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

// 실제 테마 변수를 비교한다. 그라데이션은 글자와 대비가 가장 작은 끝 색을 쓴다.
const css = readFileSync(new URL("../src/styles.css", import.meta.url), "utf8");
const theme = new Map(Array.from(css.matchAll(/--([a-z-]+):\s*#([0-9a-f]{6});/gi), m => [m[1],m[2]]));

function luminance(token: string) {
  const hex = token.startsWith("#") ? token.slice(1) : theme.get(token);
  assert.ok(hex, `색상 누락 ${token}`);
  const [r, g, b] = hex.match(/../g)!.map(channel => {
    const c = parseInt(channel, 16) / 255;
    return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

function contrast(pairs: Record<string, string[]>, minimum: number) {
  for (const [fg, surfaces] of Object.entries(pairs)) for (const bg of surfaces) {
    const a = luminance(fg), b = luminance(bg);
    const ratio = (Math.max(a,b) + 0.05) / (Math.min(a,b) + 0.05);
    assert.ok(ratio >= minimum, `${fg}/${bg} 대비 ${ratio} < ${minimum}`);
  }
}

test("본문·미션·지표·녹화 상태의 일반 글자 대비는 4.5 이상", () => {
  contrast({
    ink: ["paper", "sky", "sea", "honey", "mint", "#fff9dc", "#b7f2de", "#cff5ed"],
    mut: ["paper", "sky", "positive", "caution", "#ffffff"],
    link: ["sky", "paper", "#ffffff"],
    ok: ["positive", "#c0f4dd", "paper"],
    mid: ["caution", "#fff0bf", "paper"],
    bad: ["negative", "#ffffff", "paper", "sky"],
    "mint-dark": ["paper", "#c5f2e6"],
    paper: ["#3d6977"],
    "#ffffff": ["bad", "ink", "#1c3a4a"],
    "#556a78": ["#ffffff"],
    "#50616a": ["#e3e9ec"],
  }, 4.5);
});

test("버튼·입력 테두리, 진행 표시 및 포커스 대비는 3 이상", () => {
  contrast({
    stroke: ["paper", "honey", "mint", "sky"],
    frame: ["sky", "paper", "#ffffff"],
    accent: ["#ffffff"],
    stripe: ["#ffffff"],
    focus: ["paper", "sky", "mint", "honey"],
  }, 3);
});
