// 습관 기둥 — 데일리 미션 · 스트릭 · 용순이 호감도 (단계 · 감소 · 하한 · 회복) · 온도
// 수치 원본 = docs/04_relationship_design.md §4. 여기 숫자를 바꾸면 그 문서도 같이 고친다.
// 순수 함수만 둔다 (저장은 store.ts) — 시험(tests/habit.test.ts)이 날짜를 주입해서 돌린다.
// 못 하는 것: 알림을 보내지 않는다 (P0 는 푸시 없음 · 앱을 열었을 때만 계산).

import type { Measurement } from "./coachingChoice.ts";
import type { SessionRecord } from "./types.ts";
import { PACE, type PaceRange } from "./pace.ts";
import { itemScore, itemValues } from "./score.ts";

export interface Stage {
  level: 1 | 2 | 3 | 4 | 5;
  name: string;
  min: number;
}

export const STAGES: Stage[] = [
  { level: 1, name: "낯가림", min: 0 },
  { level: 2, name: "익숙해짐", min: 40 },
  { level: 3, name: "신뢰", min: 120 },
  { level: 4, name: "깊은 신뢰", min: 260 },
  { level: 5, name: "애정", min: 450 },
];

export const RULES = {
  dailyCap: 40,
  comebackDailyCap: 60,
  missionDone: 10, // 미션에서 시작해 2분을 채움
  missionMet: 5, // 미션 목표까지 이룸
  perAnswer: 4,
  answersPerDay: 3,
  session3min: 3,
  sessionsPerDay: 2,
  improvement: 3,
  comebackBonus: 15,
  graceDays: 2,
  decayPerDay: 2,
  maxDecayPerAbsence: 20,
  minPracticeSec: 120, // 연습한 날 = 2분 이상 세션
};

export interface HabitState {
  affinity: number;
  peakLevel: number; // 지금까지 오른 최고 단계 (하한 계산)
  lastPracticeDate: string | null; // YYYY-MM-DD
  decayAppliedThrough: string | null; // 감소를 어느 날까지 반영했나
  absenceDecay: number; // 이번 쉼에서 이미 깎인 양
  bestStreak: number;
  unlocked: string[]; // 영구 해금 (대사 묶음 · 의상 · 장면)
  pendingComeback: boolean;
  log: { date: string; delta: number; reason: string }[];
}

export function initialHabit(): HabitState {
  return {
    affinity: 0,
    peakLevel: 1,
    lastPracticeDate: null,
    decayAppliedThrough: null,
    absenceDecay: 0,
    bestStreak: 0,
    unlocked: ["outfit:labcoat"],
    pendingComeback: false,
    log: [],
  };
}

export function stageFor(affinity: number): Stage {
  let s = STAGES[0];
  for (const st of STAGES) if (affinity >= st.min) s = st;
  return s;
}

/** 하한 = 최고 단계 바로 아래 단계의 바닥 */
/** 말 풀림 전환: 새 단계에 들어선 뒤 25점 동안 이전 단계 말투가 섞일 확률 (1 → 0 으로 줄어든다) */
export function speechBlend(affinity: number): number {
  const st = stageFor(affinity);
  if (st.level === 1) return 0;
  return Math.max(0, 1 - (affinity - st.min) / 25) * 0.7;
}

export function floorFor(peakLevel: number): number {
  const idx = Math.max(0, peakLevel - 2);
  return STAGES[idx].min;
}

// ── 날짜 도우미 (로컬 날짜 문자열 YYYY-MM-DD) ──
export function ymd(d: Date): string {
  const p = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
}
export function daysBetween(a: string, b: string): number {
  const da = new Date(a + "T00:00:00");
  const db = new Date(b + "T00:00:00");
  return Math.round((db.getTime() - da.getTime()) / 86400000);
}
export function addDays(a: string, n: number): string {
  const d = new Date(a + "T00:00:00");
  d.setDate(d.getDate() + n);
  return ymd(d);
}

/** 연습일은 한 번에 채운 시간으로 판정한다. 짧은 기록도 횟수에는 포함한다. */
export const countsAsPracticeDay = (seconds: number) => seconds >= RULES.minPracticeSec;

export function manualCredit(seconds: number) {
  return countsAsPracticeDay(seconds) ? "달력과 연속 일수에 포함돼요." : `${RULES.minPracticeSec / 60}분 미만이라 횟수에만 포함돼요. 달력과 연속 일수에는 들어가지 않아요.`;
}

const clock = (sec: number) => [sec >= 60 ? `${Math.floor(sec / 60)}분` : "", sec % 60 ? `${sec % 60}초` : ""].filter(Boolean).join(" ") || "0초";
/** 2분을 못 채운 연습에 붙이는 한 줄. 그날을 다른 연습으로 이미 채웠으면 붙이지 않는다. */
export function shortNote(seconds: number, dayCounted: boolean): string | null {
  return dayCounted || countsAsPracticeDay(seconds) ? null : `${RULES.minPracticeSec / 60}분부터 달력과 연속 기록에 들어가요(이번 ${clock(seconds)}).`;
}

/** 연습한 날 집합 */
export function practiceDays(sessions: SessionRecord[], manual: {date:string;seconds:number}[] = []): Set<string> {
  const s = new Set<string>();
  for (const r of manual) if (countsAsPracticeDay(r.seconds)) s.add(r.date);
  for (const r of sessions) if (countsAsPracticeDay(r.summary.durationSec)) s.add(r.date);
  return s;
}

/** 오늘의 상태. 2분을 채우면 practiced, 보여 준 미션의 목표까지 이루면 met. '미션 완료'는 met 일 때만 쓴다. */
export type TodayState = "open" | "practiced" | "met";
export function todayState(sessions: SessionRecord[], manual: {date:string;seconds:number}[] | undefined, today: string, missionId: string): TodayState {
  if (!practiceDays(sessions, manual).has(today)) return "open";
  return sessions.some((r) => r.date === today && r.missionId === missionId && r.missionMet) ? "met" : "practiced";
}

/** 오늘 기준 스트릭 (오늘 안 했어도 어제까지 이어졌으면 유지) */
export function currentStreak(days: Set<string>, today: string): number {
  let d = days.has(today) ? today : addDays(today, -1);
  let n = 0;
  while (days.has(d)) {
    n++;
    d = addDays(d, -1);
  }
  return n;
}

export function daysSinceLast(state: HabitState, today: string): number | null {
  return state.lastPracticeDate ? daysBetween(state.lastPracticeDate, today) : null;
}

/** 온도 (단기) — 최근 7일 중 연습한 날 수 */
export type Temperature = "cold" | "awkward" | "normal" | "warm";
export function temperature(days: Set<string>, today: string): Temperature {
  let n = 0;
  for (let i = 0; i < 7; i++) if (days.has(addDays(today, -i))) n++;
  if (n <= 1) return "cold";
  if (n <= 3) return "awkward";
  if (n <= 5) return "normal";
  return "warm";
}

/** 앱을 열 때 — 쉰 날만큼 완만한 감소를 반영한다 (멱등: 같은 날 여러 번 불러도 한 번만) */
export function applyDecay(state: HabitState, today: string): HabitState {
  if (!state.lastPracticeDate) return state;
  const from = state.decayAppliedThrough && state.decayAppliedThrough > state.lastPracticeDate ? state.decayAppliedThrough : state.lastPracticeDate;
  const gap = daysBetween(from, today);
  if (gap <= 0) return state;
  const s = { ...state, log: [...state.log] };
  // 유예 이후 날만 센다
  const firstDecayDay = addDays(state.lastPracticeDate, RULES.graceDays + 1);
  let decayDays = 0;
  for (let i = 1; i <= gap; i++) {
    const d = addDays(from, i);
    if (d >= firstDecayDay) decayDays++;
  }
  const want = Math.min(decayDays * RULES.decayPerDay, RULES.maxDecayPerAbsence - s.absenceDecay);
  const floor = floorFor(s.peakLevel);
  const actual = Math.max(0, Math.min(want, s.affinity - floor));
  if (actual > 0) {
    s.affinity -= actual;
    s.absenceDecay += actual;
    s.log.push({ date: today, delta: -actual, reason: "쉬는 동안 조금 서먹해짐" });
  }
  s.decayAppliedThrough = today;
  if (daysBetween(state.lastPracticeDate, today) > RULES.graceDays) s.pendingComeback = true;
  return s;
}

export interface GainInput {
  session: SessionRecord;
  sessionsToday: SessionRecord[]; // 이 세션 전, 오늘의 세션들
  streakAfter: number;
  recent: SessionRecord[]; // 이 세션 전 최근 세션들 (개선 판정)
}

export interface GainResult {
  state: HabitState;
  gained: number;
  parts: { reason: string; points: number }[];
  leveledUp: boolean;
  newUnlocks: string[];
}

export const STAGE_UNLOCKS: Record<number, string[]> = {
  2: ["lines:stage2", "outfit:cardigan"],
  3: ["lines:stage3", "outfit:conference", "fx:sparkle"],
  4: ["lines:stage4", "pose:coffee", "fx:nightglow"],
  5: ["lines:stage5", "outfit:graduation", "fx:petals"],
};

/** 세션이 끝났을 때 — 호감도를 올린다 */
export function applySession(state: HabitState, g: GainInput, today: string): GainResult {
  const s: HabitState = { ...state, unlocked: [...state.unlocked], log: [...state.log] };
  const r = g.session;
  const parts: { reason: string; points: number }[] = [];
  const practiced = r.summary.durationSec >= RULES.minPracticeSec;
  const earnedToday = s.log.filter((l) => l.date === today && l.delta > 0).reduce((a, l) => a + l.delta, 0);
  const isComeback = s.pendingComeback && practiced;
  const cap = isComeback || r.isComebackMission ? RULES.comebackDailyCap : RULES.dailyCap;

  if (r.missionId && practiced) parts.push({ reason: "오늘 연습 완료", points: RULES.missionDone }); // 미션 목표와는 별개다
  if (r.missionId && r.missionMet) parts.push({ reason: "미션 목표 달성", points: RULES.missionMet });
  const answersToday = g.sessionsToday.reduce((a, x) => a + x.qa.length, 0);
  const answerSlots = Math.max(0, RULES.answersPerDay - answersToday);
  const answers = Math.min(answerSlots, r.qa.length);
  if (answers > 0) parts.push({ reason: `전문가 질문 답변 ${answers}개`, points: answers * RULES.perAnswer });
  const longToday = g.sessionsToday.filter((x) => x.summary.durationSec >= 180).length;
  if (r.summary.durationSec >= 180 && longToday < RULES.sessionsPerDay) parts.push({ reason: "3분 넘게 연습", points: RULES.session3min });
  if (practiced && !g.sessionsToday.some((x) => x.summary.durationSec >= RULES.minPracticeSec))
    parts.push({ reason: `연속 ${g.streakAfter}일`, points: Math.min(g.streakAfter, 7) });
  if (r.missionId && improved(r, g.recent)) parts.push({ reason: "지난번보다 나아짐", points: RULES.improvement });
  if (isComeback) parts.push({ reason: "다시 와 줘서 반가워요", points: RULES.comebackBonus });

  let raw = parts.reduce((a, p) => a + p.points, 0);
  if (isComeback) raw *= 2;
  const gained = Math.max(0, Math.min(raw, cap - earnedToday));
  const before = stageFor(s.affinity).level;
  s.affinity += gained;
  if (gained > 0) s.log.push({ date: today, delta: gained, reason: parts.map((p) => p.reason).join(" · ") });
  if (practiced) {
    s.lastPracticeDate = today;
    s.decayAppliedThrough = today;
    s.absenceDecay = 0;
    s.pendingComeback = false;
  }
  const after = stageFor(s.affinity).level;
  s.peakLevel = Math.max(s.peakLevel, after);
  s.bestStreak = Math.max(s.bestStreak, g.streakAfter);
  const newUnlocks: string[] = [];
  for (let lv = 2; lv <= s.peakLevel; lv++)
    for (const u of STAGE_UNLOCKS[lv] ?? []) if (!s.unlocked.includes(u)) {
      s.unlocked.push(u);
      newUnlocks.push(u);
    }
  return { state: s, gained, parts, leveledUp: after > before, newUnlocks };
}

/** 이 세션의 미션 항목이 최근 5세션 중앙값보다 좋아졌나 */
function improved(r: SessionRecord, recent: SessionRecord[]): boolean {
  if (!r.missionId) return false;
  const id = MISSIONS.find((m) => m.id === r.missionId)?.critique;
  if (!id) return false;
  const now = itemScore(id, itemValues(r.summary, r.qa)[id] ?? null, r.summary.paceGoal);
  const past = recent
    .slice(-5)
    .map((x) => itemScore(id, itemValues(x.summary, x.qa)[id] ?? null, x.summary.paceGoal))
    .filter((v): v is number => v !== null)
    .sort((a, b) => a - b);
  if (now === null || past.length === 0) return false;
  return now > past[Math.floor(past.length / 2)];
}

// ── 데일리 미션 ──
export interface Mission {
  id: string;
  critique: string; // 성공 조건 = 이 항목 문턱
  title: string; // "오늘은 ○○ 하나만"
  how: string;
  minutes: number;
  audience: boolean; // 청중 미션 (질문 답하기)
  needs?: "speech" | "camera"; // 목표를 재는 데 꼭 필요한 것. 없으면 마이크만으로 이룰 수 있다
}

/** 이 측정 방식으로 목표를 이뤘는지 알 수 있는 미션인가 */
export const measurable = (m: Mission, by: Measurement) => !m.needs || by[m.needs];

const paceHow = (goal: PaceRange) => `숫자 앞에서 한 박자 쉬기. 목표: 분당 ${goal.min}–${goal.max}음절.`;
/** 미션 설명. 말속도 목표는 설정에서 바꾼 값으로 보여 준다. */
export const missionHow = (m: Mission, goal: PaceRange) => m.id === "m-pace" ? paceHow(goal) : m.how;

export const MISSIONS: Mission[] = [
  { id: "m-filler", critique: "D-FILLER", title: "오늘은 군말 줄이기 하나만", how: "3분 동안 '음·어·이제' 대신 입을 닫고 쉬어 보기. 목표: 분당 4번 이하.", minutes: 3, audience: false, needs: "speech" },
  { id: "m-gaze", critique: "N-GAZE", title: "오늘은 카메라 쪽 보기 하나만", how: "문장을 시작할 때마다 카메라(맨 뒷줄 청중)를 보기. 목표: 60% 이상.", minutes: 3, audience: false, needs: "camera" },
  { id: "m-pace", critique: "D-PACE", title: "오늘은 말 속도 하나만", how: paceHow(PACE), minutes: 3, audience: false, needs: "speech" },
  { id: "m-mono", critique: "D-MONO", title: "오늘은 강조 낱말 하나만", how: "장마다 낱말 하나를 높고 느리게. 목표: 높낮이 변화 2반음 이상.", minutes: 3, audience: false },
  { id: "m-hook", critique: "C-HOOK", title: "오늘은 첫 1분 결론 하나만", how: "'오늘 보여드릴 것은 한 가지입니다'로 시작해 결론을 먼저.", minutes: 2, audience: false, needs: "speech" },
  { id: "m-pause", critique: "D-PAUSE", title: "오늘은 막힘 없이 잇기 하나만", how: "막히면 그 장의 한 줄 요약을 말하고 넘어가기. 목표: 긴 멈춤 3분에 1번 이하.", minutes: 3, audience: false },
  { id: "m-qa", critique: "Q-LEN", title: "오늘은 청중 질문 두 개", how: "질문 두 개에 결론 한 문장 → 근거 → 한계 순서로, 각 20–90초.", minutes: 4, audience: true },
  { id: "m-qa-first", critique: "Q-FILLER", title: "오늘은 답변 첫마디 하나만", how: "질문을 듣고 1초 쉬고, 군말 없이 결론부터.", minutes: 3, audience: true, needs: "speech" },
];

export const COMEBACK_MISSION: Mission = {
  id: "m-comeback",
  critique: "Q-LEN",
  title: "2분만 같이 해요",
  how: "아무 장이나 2분 말하고, 질문 하나에만 답해요. 그걸로 충분해요.",
  minutes: 2,
  audience: true,
};

/** 오늘의 미션 — 규칙: 지금 방식으로 잴 수 있는 것만 · 약한 항목 우선 · 같은 항목 3일 연속 금지 · 7일 중 2일 이상 청중 미션 */
export function pickMission(sessions: SessionRecord[], today: string, pendingComeback: boolean, by: Measurement = { camera: true, speech: true }): Mission {
  if (pendingComeback) return COMEBACK_MISSION;
  const missions = MISSIONS.filter((m) => measurable(m, by)); // 질문 미션은 늘 남아서 비지 않는다
  // 오늘 이미 한 미션은 그대로 둔다. 연습하고 측정 방식을 바꿔도 홈의 미션이 바뀌지 않는다.
  const started = sessions.filter((s) => s.date === today).map((s) => missions.find((m) => m.id === s.missionId)).filter((m) => !!m).at(-1);
  if (started) return started;
  const last7 = sessions.filter((s) => s.missionId && daysBetween(s.date, today) < 7 && daysBetween(s.date, today) >= 1);
  const recentMissionIds = [...new Set(sessions.filter((s) => s.missionId && daysBetween(s.date, today) >= 1 && daysBetween(s.date, today) <= 2).map((s) => s.missionId!))];
  const audienceDays = new Set(last7.filter((s) => MISSIONS.find((m) => m.id === s.missionId)?.audience).map((s) => s.date)).size;
  const daysLeftInWindow = 7 - new Set(last7.map((s) => s.date)).size;
  const needAudience = audienceDays < 2 && (daysLeftInWindow <= 2 || audienceDays === 0);
  const fresh = missions.filter((m) => (needAudience ? m.audience : true)).filter((m) => {
    // 같은 미션이 어제·그제 연속이면 제외
    const d1 = sessions.some((s) => s.missionId === m.id && s.date === addDays(today, -1));
    const d2 = sessions.some((s) => s.missionId === m.id && s.date === addDays(today, -2));
    return !(d1 && d2);
  });
  const pool = fresh.length ? fresh : missions;
  // 약한 항목: 최근 5세션 평균 점수가 가장 낮은 것. 오늘 기록은 빼야 연습한 뒤에도 오늘의 미션이 그대로다.
  const recent = sessions.filter((s) => s.date < today).slice(-5);
  let best: Mission | null = null;
  let bestScore = Infinity;
  for (const m of pool) {
    const scores = recent
      .map((r) => itemScore(m.critique, itemValues(r.summary, r.qa)[m.critique] ?? null, r.summary.paceGoal))
      .filter((v): v is number => v !== null);
    if (!scores.length) continue;
    const avg = scores.reduce((a, b) => a + b, 0) / scores.length;
    if (avg < 100 && avg < bestScore && !recentMissionIds.includes(m.id)) {
      bestScore = avg;
      best = m;
    }
  }
  if (best) return best;
  // 순환: 날짜로 결정 (같은 날 같은 미션)
  return pool[Math.abs(hash(today)) % pool.length];
}

function hash(s: string): number {
  let h = 0;
  for (const c of s) h = (h * 31 + c.charCodeAt(0)) | 0;
  return h;
}

/** 미션 성공 판정 = 그 항목 점수 100 (문턱 안) */
export function missionMet(m: Mission, r: SessionRecord): boolean {
  if (m.id === "m-comeback") return r.summary.durationSec >= RULES.minPracticeSec && r.qa.length >= 1;
  if (m.audience && r.qa.length < (m.id === "m-qa" ? 2 : 1)) return false;
  return itemScore(m.critique, itemValues(r.summary, r.qa)[m.critique] ?? null, r.summary.paceGoal) === 100;
}
