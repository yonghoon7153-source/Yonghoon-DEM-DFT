// 매일 발전 루프 (2026-12-17 사용자 확정) — 전날 밤 준비 → 발표 중 가벼운 판단 → 영상 저장 → 다음날 깊은 피드백 → 오늘 미션에 반영
// 이 파일은 순수 함수만 둔다 (시험 대상). 실제 연결: 다리 서버 /api/prep · /api/video · /api/feedback · tools/nightly.mjs
// 못 하는 것: 앱이 꺼져 있을 때 스스로 깨어나 돌기 (PWA 는 백그라운드 예약이 없다) — 밤 준비는 PC 의 다리 서버 + nightly 스크립트가 한다.
//             영상 '내용'을 보는 분석 (화면·몸짓) — 지금 Codex 에 넘기는 것은 받아쓰기·지표·질문답이고, 영상 파일은 기기/PC 에만 둔다.

import type { SessionRecord } from "./types.ts";
import type { Snapshot } from "./sense.ts";
import { paceState, type PaceRange } from "./pace.ts";
import { generalQuestions } from "../data/talks.ts";
import { PERSONAS } from "../data/personas.ts";
import { critiqueById } from "../data/kb.ts";
import { applyJosa } from "./dialogue.ts";

/** 다음날 Codex 가 준 깊은 피드백 (내용 · 대본 · 태도) */
export interface DeepFeedback {
  sessionId: string;
  engine: string; // codex · claude · mock
  at: string; // ISO
  content: string[];
  script: string[];
  attitude: string[];
  nextFocus?: string; // 다음 연습에서 볼 한 가지 (critique id 또는 문장)
  scope: string; // 무엇을 보고 낸 피드백인지 (예: "받아쓰기·지표·질문답 — 영상 화면은 안 봄")
}

/** 전날 밤 준비물 — 아침 홈에 뜬다 */
export interface DailyPrep {
  date: string; // 이 준비가 쓰일 날
  source: "nightly" | "local"; // nightly = PC 의 밤 스크립트가 만듦 · local = 앱이 연 순간 기기에서 만듦
  topic: string | null; // 권고 주제 (없으면 null — 지어내지 않는다)
  why: string | null; // 권고 이유 (작업 맥락 · 어제 피드백)
  questions: string[]; // 예상 질문 3개
  summaryMission: string; // 1분 요약 미션
  recheck: string | null; // 어제 지적 다시 보기
}

/** 발표 중 가벼운 판단 — 태도(시선) · 끊김(침묵·군말) · 흐름(속도). 깊은 분석은 하지 않는다. */
export type Lamp = "ok" | "warn" | "na";
export function liveJudge(s: Snapshot | null, goal: PaceRange): { attitude: Lamp; breaks: Lamp; flow: Lamp } {
  if (!s) return { attitude: "na", breaks: "na", flow: "na" };
  const attitude: Lamp = s.facing === null ? "na" : s.facing && s.facePresent !== false ? "ok" : "warn";
  const breaks: Lamp = s.rmsDb === null && s.fillersLastMin === null ? "na" : s.silenceSec > 6 || (s.fillersLastMin !== null && s.fillersLastMin >= 8) ? "warn" : "ok";
  const pace = paceState(s.pace20s, goal);
  return { attitude, breaks, flow: pace === "na" || pace === "ok" ? pace : "warn" };
}

/** 이번 연습에서 값이 나올 자리만 화면에 둔다. ‘—’는 곧 값이 들어온다는 뜻으로만 쓴다. */
export type LampKey = "attitude" | "breaks" | "flow";
export type ChipKey = "pace" | "fillers" | "facing" | "volume";
export function liveMetrics(by: { mic: boolean; camera: boolean; speech: boolean }): { lamps: LampKey[]; chips: ChipKey[] } {
  const only = <K extends string>(all: [K, boolean][]) => all.filter(([, on]) => on).map(([key]) => key);
  const speech = by.speech && by.mic; // 받아쓰기는 마이크 없이 돌지 않는다
  return {
    lamps: only([["attitude", by.camera], ["breaks", by.mic], ["flow", speech]]),
    chips: only([["pace", speech], ["fillers", speech], ["facing", by.camera], ["volume", by.mic]]),
  };
}

/** 기기에서 만드는 준비 (밤 준비가 없거나 다리 서버가 없을 때) — 기록·설정에 있는 것만 쓴다 */
export function localPrep(o: { today: string; topic?: string; sessions: SessionRecord[]; feedback?: DeepFeedback | null }): DailyPrep {
  const last = o.sessions[o.sessions.length - 1];
  const lastIssueId = o.feedback?.nextFocus && critiqueById(o.feedback.nextFocus) ? o.feedback.nextFocus : last?.findings[0]?.id;
  const issue = lastIssueId ? critiqueById(lastIssueId) : undefined;
  const topic = o.topic?.trim() || null;
  // 예상 질문: 지난 지적에 걸린 질문 먼저 → 아직 안 받은 질문 → 나머지 (3개)
  const asked = new Set(o.sessions.flatMap((x) => x.qa.map((q) => q.questionId)));
  const all = PERSONAS.flatMap((p) => topic?p.questions:generalQuestions(p.id));
  const linked = issue ? all.filter((q) => q.links.includes(issue.id)) : [];
  const fresh = all.filter((q) => !asked.has(q.id));
  const questions = [...new Set([...linked, ...fresh, ...all].map((q) => q.text))].slice(0, 3);
  return {
    date: o.today,
    source: "local",
    topic,
    why: o.feedback ? "지난 피드백을 반영했어요." : topic ? "설정의 연구 주제예요." : null,
    questions,
    summaryMission: topic ? applyJosa(`'${topic}'{~을}`) + ` 1분 안에: 결론 한 문장 → 근거 하나 → 한계 하나.` : "내 발표를 1분 안에: 결론 한 문장 → 근거 하나 → 한계 하나.",
    recheck: issue ? `지난번에 짚은 '${issue.title}', 오늘 다시 볼게요.` : null,
  };
}

/** 밤 준비가 오늘 것이면 그것을, 아니면 기기 준비를 (어제 것을 오늘 것처럼 쓰지 않는다) */
export function pickPrep(nightly: DailyPrep | null, local: DailyPrep, today: string): DailyPrep {
  if (!nightly || nightly.date !== today) return local;
  const questions = [...new Set([...nightly.questions, ...local.questions])].slice(0, 3); // 모자라면 기기 질문으로 채운다
  return { ...local, ...nightly, topic: nightly.topic ?? local.topic, why: nightly.why ?? local.why, questions, recheck: local.recheck ?? nightly.recheck };
}

/** 지난 지적을 다시 쟀을 때 나아졌나 — 같은 항목 점수 두 번 비교 (없으면 null) */
export function recheckDelta(sessions: SessionRecord[], critiqueId: string): { before: number; after: number } | null {
  const scores = sessions
    .map((s) => s.axes.flatMap((a) => a.items).find((i) => i.id === critiqueId)?.score)
    .filter((x): x is number => typeof x === "number");
  if (scores.length < 2) return null;
  return { before: scores[scores.length - 2], after: scores[scores.length - 1] };
}

/** 영상 보관 한도 — 넘으면 오래된 것부터 지운다 */
export const VIDEO_CAP_BYTES = 600 * 1024 * 1024;
export function videosToEvict(items: { key: string; bytes: number; at: string }[], incoming: number, cap = VIDEO_CAP_BYTES): string[] {
  const sorted = [...items].sort((a, b) => a.at.localeCompare(b.at));
  let total = sorted.reduce((s, x) => s + x.bytes, 0) + incoming;
  const out: string[] = [];
  for (const x of sorted) {
    if (total <= cap) break;
    out.push(x.key);
    total -= x.bytes;
  }
  return out;
}
