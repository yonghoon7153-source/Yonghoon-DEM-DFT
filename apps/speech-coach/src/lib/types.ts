// 공용 타입 — 앱 전체가 같이 쓴다.

/** 연습과 피드백에 쓰는 표정 16종 */
export const EMOTIONS = [
  "idle",
  "listening",
  "nod",
  "proud",
  "praise",
  "cheer",
  "thinking",
  "worried",
  "surprised",
  "question",
  "professor",
  "encourage",
  "sleepy",
  "shy",
  "affectionate",
  "sulky",
] as const;
export type Emotion = (typeof EMOTIONS)[number];

/** 측정값 하나 — 못 잰 값은 null (0 으로 그리지 않는다) */
export type Measured = number | null;

export interface MetricSummary {
  durationSec: number;
  speakingSec: number;
  sttAvailable: boolean;
  uncertain?:boolean;
  micAvailable: boolean;
  volumeAvailable?: boolean; // Web Audio가 없더라도 원음은 저장할 수 있다.
  camAvailable: boolean;
  syllablesPerMin: Measured;
  fillersPerMin: Measured;
  rateCheck?: import("./pace.ts").RateCheck; // 'ok' 가 아니면 측정 부족. 예전 기록에는 없다.
  paceGoal?: import("./pace.ts").PaceRange; // 이 연습을 채점한 말속도 목표
  fillerCounts: Record<string, number>;
  longPausesPer3Min: Measured;
  meanVolumeDb: Measured;
  pitchStdSemitones: Measured;
  cameraFacingPct: Measured;
  facePresentPct: Measured;
  smileMean: Measured;
  keywordHitPct: Measured;
  hookInFirstMinute: Measured; // 1 | 0 | null
  missedKeywords: string[];
}

/** 기기 내 표본의 비율과 관찰치. 보이지 않은 신체 부위에는 수치를 매기지 않는다. */
export interface VisualSummary {
  source: "live" | "file";
  durationSec?: number;
  samples: number;
  faceSamples: number;
  bodySamples: number;
  eyeSamples: number;
  wristSamples: number;
  facePresence: Measured;
  facing: Measured;
  gaze: Measured;
  smile: Measured;
  shoulderTilt: Measured;
  torsoLean: Measured;
  gestures: Measured;
}

export interface TimelineEvent {
  t: number; // 초
  kind: "nudge" | "question" | "pause" | "filler";
  text: string;
  ref?: string; // critique id
}

export interface Finding {
  id: string; // critique id
  severity: "P1" | "P2" | "P3";
  value: Measured;
  note: string;
  atSec?: number;
}

export interface QAAnswer {
  questionId: string;
  question: string;
  durationSec: number;
  transcript: string;
  fillersFirst5s: Measured;
}

export interface AxisScore {
  axis: "delivery" | "nonverbal" | "content" | "qa";
  score: Measured;
  items: { id: string; score: Measured; value: Measured }[];
}

export interface ExpertReview {
  engine: string;
  summary: string;
  strengths: string[];
  issues: { severity: "P1" | "P2" | "P3"; title: string; evidence: string; fix: string; critique_id?: string }[];
  expected_questions: string[];
  next_goal: string;
  could_not_check: string[];
}

export interface SessionRecord {
  measurement?: import("./coachingChoice.ts").Measurement;
  id: string;
  startedAt: string; // ISO
  date: string; // YYYY-MM-DD (로컬)
  talkId: string; topic?: string; difficulty?: string;
  personaId: string;
  missionId?: string;
  missionMet?: boolean;
  isComebackMission?: boolean;
  summary: MetricSummary;
  findings: Finding[];
  axes: AxisScore[];
  timeline: TimelineEvent[];
  transcript: string;
  qa: QAAnswer[];
  review?: ExpertReview;
  selfRating?: number; // "질문이 그 분야 사람이 할 법했다" 0-10
  affinityGained?: number;
  recordingNotice?: string;
  video?: { key: string; bytes: number; mime: string; parts?: number }; // 기기(IndexedDB)에만 · 다리 서버로 보내면 sentAt
  videoSentAt?: string;
  visual?: VisualSummary;
  deep?: import("./loop.ts").DeepFeedback; // 다음날 Codex 피드백
}
