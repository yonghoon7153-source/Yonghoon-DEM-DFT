// 점수 = 지식베이스(kb.ts) 항목의 문턱만으로 계산한다.
// 문턱 안 = 100 · 문턱에서 바닥(zeroAt)까지 선형 감점 · 못 잰 값은 null (축 평균에서 뺀다).
// 못 하는 것: 사람이 듣는 '좋은 발표' 를 재지 않는다 — 문턱이 정한 대리 지표만 잰다.

import { CRITIQUES, critiqueById, type Axis } from "../data/kb.ts";
import type { AxisScore, Finding, Measured, MetricSummary, QAAnswer } from "./types.ts";

export function itemScore(id: string, value: Measured): Measured {
  if (value === null || value === undefined || Number.isNaN(value)) return null;
  const c = critiqueById(id);
  const t = c?.threshold;
  if (!t) return null;
  // 위쪽 한계
  if (t.goodMax !== undefined && value > t.goodMax) {
    const zero = t.zeroAt ?? t.goodMax * 2;
    if (zero <= t.goodMax) return 0;
    return clamp(100 * (1 - (value - t.goodMax) / (zero - t.goodMax)));
  }
  // 아래쪽 한계
  if (t.goodMin !== undefined && value < t.goodMin) {
    const zero = t.zeroAtLow ?? 0;
    if (zero >= t.goodMin) return 0;
    return clamp(100 * (1 - (t.goodMin - value) / (t.goodMin - zero)));
  }
  return 100;
}

function clamp(x: number): number {
  return Math.max(0, Math.min(100, Math.round(x)));
}

/** 요약 지표 → 항목 값 (critique id → 값) */
export function itemValues(s: MetricSummary, qa: QAAnswer[]): Record<string, Measured> {
  const qaLen = qa.length ? qa.reduce((a, q) => a + q.durationSec, 0) / qa.length : null;
  const measured = qa.map((q) => q.fillersFirst5s).filter((n): n is number => n != null);
  const qaFill = measured.length ? measured.reduce((a, n) => a + n, 0) / measured.length : null;
  return {
    "D-PACE": s.syllablesPerMin,
    "D-FILLER": s.fillersPerMin,
    "D-PAUSE": s.longPausesPer3Min,
    "D-VOLUME": s.meanVolumeDb,
    "D-MONO": s.pitchStdSemitones,
    "N-GAZE": s.cameraFacingPct,
    "N-FRAME": s.facePresentPct,
    "C-KEYWORD": s.keywordHitPct,
    "C-HOOK": s.hookInFirstMinute,
    "Q-LEN": qaLen,
    "Q-FILLER": qaFill,
  };
}

export function axisScores(s: MetricSummary, qa: QAAnswer[]): AxisScore[] {
  const vals = itemValues(s, qa);
  const axes: Axis[] = ["delivery", "nonverbal", "content", "qa"];
  return axes.map((axis) => {
    const items = CRITIQUES.filter((c) => c.axis === axis && c.auto && c.threshold).map((c) => {
      const value = vals[c.id] ?? null;
      return { id: c.id, value, score: itemScore(c.id, value) };
    });
    const measured = items.filter((i) => i.score !== null) as { score: number }[];
    const score = measured.length ? Math.round(measured.reduce((a, i) => a + i.score, 0) / measured.length) : null;
    return { axis, score, items };
  });
}

/** 규칙 기반 지적 — 점수가 낮은 자동 항목을 심각도와 함께 */
export function ruleFindings(s: MetricSummary, qa: QAAnswer[]): Finding[] {
  const vals = itemValues(s, qa);
  const out: Finding[] = [];
  for (const [id, value] of Object.entries(vals)) {
    const sc = itemScore(id, value);
    if (sc === null || sc >= 100) continue;
    const severity = sc < 40 ? "P1" : sc < 75 ? "P2" : "P3";
    const c = critiqueById(id)!;
    out.push({ id, severity, value, note: `${c.title}: ${fmt(value)} ${c.threshold?.unit ?? ""}`.trim() });
  }
  if (s.missedKeywords.length) {
    out.push({ id: "C-KEYWORD", severity: "P3", value: s.keywordHitPct, note: `빠뜨린 핵심어: ${s.missedKeywords.slice(0, 6).join(", ")}` });
  }
  const order = { P1: 0, P2: 1, P3: 2 };
  return out.sort((a, b) => order[a.severity] - order[b.severity]);
}

export function fmt(v: Measured, digits = 1): string {
  if (v === null || v === undefined) return "못 잼";
  return Number.isInteger(v) ? String(v) : v.toFixed(digits);
}
