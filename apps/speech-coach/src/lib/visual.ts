import type { VisualSummary } from "./types.ts";

export interface Point {
  x: number;
  y: number;
  visibility?: number;
}
export interface FaceInput {
  faceLandmarks: Point[][];
  facialTransformationMatrixes?: { data: ArrayLike<number> }[];
  faceBlendshapes?: { categories: { categoryName: string; score: number }[] }[];
}
type Reading = { present: boolean; facing: boolean | null; gaze: boolean | null; smile: number | null };
const finite = (n: number) => Number.isFinite(n);
const deg = 180 / Math.PI;
export const minFrames = 5;
export const absent: Reading = { present: false, facing: null, gaze: null, smile: null };

export function faceReading(r: FaceInput): Reading {
  if (r.faceLandmarks.length !== 1 || !r.faceLandmarks[0]?.length) return absent;
  const m = r.facialTransformationMatrixes?.[0]?.data;
  const b: Record<string, number> = {};
  for (const c of r.faceBlendshapes?.[0]?.categories || []) {
    if (finite(c.score) && c.score >= 0 && c.score <= 1) b[c.categoryName] = c.score;
  }
  let facing = null;
  if (m && [m[2], m[6], m[10]].every(finite) && Math.hypot(m[2], m[6], m[10]) > 0.2) {
    const yaw = Math.asin(Math.max(-1, Math.min(1, -m[2]))) * deg;
    const pitch = Math.atan2(m[6], m[10]) * deg;
    facing = Math.abs(yaw) < 15 && Math.abs(pitch) < 15;
  }
  const smile =
    finite(b.mouthSmileLeft) && finite(b.mouthSmileRight) ? (b.mouthSmileLeft + b.mouthSmileRight) / 2 : null;
  const look = ["Out", "In", "Down", "Up"].flatMap((dir) =>
    ["Left", "Right"].map((side) => b["eyeLook" + dir + side]),
  );
  // 눈을 감은 표본과 눈 정보가 부족한 프레임은 분모에서 제외한다.
  const open = b.eyeBlinkLeft < 0.45 && b.eyeBlinkRight < 0.45;
  const gaze = facing === null || !open || !look.every(finite) ? null : facing && Math.max(...look) < 0.5;
  return { present: true, facing, gaze, smile };
}

type XY = { x: number; y: number };
const mid = (a: XY, b: XY) => ({ x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 });
const distance = (a: XY, b: XY) => Math.hypot(a.x - b.x, a.y - b.y);
export function posture(points: Point[], width: number, height: number) {
  const pt = (i: number) => {
    const p = points[i];
    return p && (p.visibility ?? 0) >= 0.65 && p.x >= 0 && p.y >= 0 && p.x <= 1 && p.y <= 1
      ? { x: p.x * width, y: p.y * height }
      : null;
  };
  const l = pt(11),
    r = pt(12);
  if (!l || !r || width <= 0 || height <= 0) return null;
  const span = distance(l, r);
  if (span < Math.max(28, 0.055 * width) || Math.abs(l.x - r.x) < 0.5 * span) return null;
  const shoulderTilt = Math.atan2(Math.abs(l.y - r.y), Math.abs(l.x - r.x)) * deg;
  const center = mid(l, r);
  const a = pt(23),
    b = pt(24);
  const hip = a && b ? mid(a, b) : null;
  const torsoLean =
    hip && hip.y - center.y > 0.4 * span ? Math.atan2(Math.abs(hip.x - center.x), hip.y - center.y) * deg : null;
  const wrists = [pt(15), pt(16)].map((p) => p && { x: (p.x - center.x) / span, y: (p.y - center.y) / span });
  return { shoulderTilt, torsoLean, wrists };
}

// 원본 프레임과 좌표 이력은 보관하지 않는다. 항목별로 관측한 프레임 수를 따로 센다.
class Mean {
  sum = 0;
  n = 0;
  add(v: number | boolean | null) {
    if (v !== null && finite(Number(v))) {
      this.sum += Number(v);
      this.n++;
    }
  }
  value(mult = 1, digits = 1) {
    return this.n >= minFrames ? +((mult * this.sum) / this.n).toFixed(digits) : null;
  }
}
export class VisionStats {
  private frames = 0;
  private presence = new Mean();
  private facing = new Mean();
  private gaze = new Mean();
  private smile = new Mean();
  private shoulders = new Mean();
  private torso = new Mean();
  private gestures = new Mean();
  private last?: { ms: number; wrists: (XY | null)[] };
  private seen = 0;
  resetMovement() {
    this.last = undefined;
  }
  observe(ms: number, face: Reading | null, body: ReturnType<typeof posture> | undefined) {
    if (face || body !== undefined) this.frames++;
    if (face) {
      this.presence.add(face.present);
      if (face.present) {
        this.seen++;
        this.facing.add(face.facing);
        this.gaze.add(face.gaze);
        this.smile.add(face.smile);
      }
    }
    if (body === undefined) return;
    if (!body) {
      this.resetMovement();
      return;
    }
    this.shoulders.add(body.shoulderTilt);
    this.torso.add(body.torsoLean);
    const prev = this.last;
    const seconds = prev && (ms - prev.ms) / 1000;
    if (prev && seconds && seconds >= 0.08 && seconds <= 0.8) {
      const speeds = body.wrists.flatMap((p, i) => {
        const old = prev.wrists[i];
        return p && old ? [distance(old, p) / seconds] : [];
      });
      if (speeds.length && Math.max(...speeds) < 8) this.gestures.add(Math.max(...speeds) > 0.55);
    }
    this.last = { ms, wrists: body.wrists };
  }
  finish(source: VisualSummary["source"]): VisualSummary {
    return {
      source,
      samples: this.frames,
      faceSamples: this.seen,
      bodySamples: this.shoulders.n,
      eyeSamples: this.gaze.n,
      wristSamples: this.gestures.n,
      facePresence: this.presence.value(100, 0),
      facing: this.facing.value(100, 0),
      gaze: this.gaze.value(100, 0),
      smile: this.smile.value(1, 2),
      shoulderTilt: this.shoulders.value(),
      torsoLean: this.torso.value(),
      gestures: this.gestures.value(100, 0),
    };
  }
}

// 긴 영상에서도 0.25초 간격의 연속 구간을 고르게 뽑아 손의 이동을 보존한다.
export function sampleTimes(duration: number, max = 180) {
  if (!Number.isFinite(duration) || duration <= 0 || max < 4) return [];
  const count = Math.min(Math.ceil(duration * 4), max);
  if (duration <= max / 4)
    return Array.from({ length: count }, (_, i) =>
      Math.min(duration - 0.001, ((i + 0.5) * duration) / count),
    ).filter((t) => t >= 0);
  const windows = Math.floor(count / 4);
  return Array.from({ length: windows }, (_, i) => {
    const start = ((i + 0.5) * duration) / windows - 0.5;
    return [0.125, 0.375, 0.625, 0.875].map((t) => start + t);
  }).flat();
}
