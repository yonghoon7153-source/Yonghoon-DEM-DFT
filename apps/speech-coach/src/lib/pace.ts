// 말속도의 식과 문턱은 여기 한 곳에만 둔다. 연습 화면의 칩 · 램프 · 끼어들기와 보고서가 같이 쓴다.
// 말속도 = 음절 수 ÷ 말한 시간. 쉰 시간은 빼고, 글자와 말한 시간은 같은 구간에서만 센다.
// 못 하는 것: 받아쓰기가 놓친 말은 음절 수에 없다. 말한 시간은 소리 크기로 어림해서 작은 목소리는 짧게 잡힌다.
//             그래서 말한 시간이 너무 짧거나 값이 사람 말 범위를 벗어나면 숫자 대신 '측정 부족'으로 둔다.

export interface PaceRange {
  min: number;
  max: number;
}

export const PACE = {
  min: 260, // 분당 음절 목표. 설정에서 바꾸면 화면과 점수가 모두 바꾼 값을 쓴다.
  max: 340,
  zeroBelow: 100, // 목표에서 이만큼 벗어나면 0점
  zeroAbove: 120,
  windowSec: 20, // 연습 중에는 최근 20초만 본다.
  warmupSec: 10,
  minShare: 0.1, // 말한 시간이 전체의 10% 미만이면 측정 부족
  ceiling: 600, // 분당 600음절을 넘으면 측정 부족
} as const;

export type RateCheck = "ok" | "short" | "over";

/** 같은 구간의 음절 수 · 군말 수 · 말한 시간으로 분당 값을 낸다. 셀 말이 없으면 null. */
export function speechRate(o: { syllables: number; fillers?: number; spokenSec: number; totalSec: number }) {
  if (o.syllables <= 0) return null;
  const empty = { pace: null, fillers: null };
  if (o.spokenSec < 1 || o.spokenSec < o.totalSec * PACE.minShare) return { ...empty, check: "short" as const };
  const perMin = 60 / o.spokenSec;
  if (o.syllables * perMin > PACE.ceiling) return { ...empty, check: "over" as const };
  return { pace: o.syllables * perMin, fillers: (o.fillers ?? 0) * perMin, check: "ok" as const };
}

/** 목표 범위를 점수 문턱으로 바꾼다. 팁북의 기준과 채점이 같은 표를 읽는다. */
export const paceThreshold = (goal: PaceRange) => ({
  unit: "음절/분", goodMin: goal.min, goodMax: goal.max, zeroAt: goal.max + PACE.zeroAbove, zeroAtLow: goal.min - PACE.zeroBelow,
});

export function paceState(value: number | null | undefined, goal: PaceRange): "na" | "slow" | "ok" | "fast" {
  if (value == null) return "na";
  return value > goal.max ? "fast" : value < goal.min ? "slow" : "ok";
}
