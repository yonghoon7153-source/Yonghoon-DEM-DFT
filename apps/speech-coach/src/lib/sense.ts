// 기기 안 측정 — 마이크(Web Audio) · 받아쓰기(Web Speech) · 얼굴(MediaPipe). 녹화는 설정에 따라 기기에만 저장.
// 못 하는 것: 시선을 '눈 맞춤'으로 재지 않는다 — 얼굴이 카메라 쪽을 향한 비율(대리 지표)만 잰다.
//             받아쓰기는 브라우저가 Google/Apple 서버로 보낼 수 있다 (설정에서 끌 수 있음 · docs/02_prd.md §6.1).

import type { MetricSummary, TimelineEvent } from "./types.ts";

export const FILLERS = ["음", "어", "아", "저", "그", "이제", "약간", "뭐", "그러니까", "막", "좀"];
const HOOK_WORDS = ["결론", "한 가지", "핵심", "보여드릴", "오늘"];

export function countSyllables(text: string): number {
  const hangul = (text.match(/[가-힣]/g) ?? []).length;
  const latinWords = (text.match(/[A-Za-z]+/g) ?? []).reduce((a, w) => a + Math.max(1, Math.round(w.length / 3)), 0);
  const digits = (text.match(/\d/g) ?? []).length;
  return hangul + latinWords + digits;
}

export function countFillers(text: string): Record<string, number> {
  const out: Record<string, number> = {};
  for (const tok of text.split(/[\s,.?!]+/)) {
    const t = tok.replace(/[~…]/g, "");
    if (FILLERS.includes(t)) out[t] = (out[t] ?? 0) + 1;
  }
  return out;
}

interface Seg {
  t: number; // 시작 기준 초
  text: string;
}

export interface Snapshot {
  t: number;
  rmsDb: number | null;
  speaking: boolean;
  level: number; // 0–1 (마스코트 입 · 끄덕임)
  pace20s: number | null;
  fillersLastMin: number | null;
  facing: boolean | null;
  facePresent: boolean | null;
  silenceSec: number;
  interim: string;
  sttOk: boolean;
}

export interface SenseOptions {
  video?: HTMLVideoElement | null;
  useCamera: boolean;
  useStt: boolean;
  keywords: string[];
  onTick: (s: Snapshot) => void;
  record?: boolean; // 연습 영상 녹화 (기기 저장용 · 낮은 비트레이트)
  onWarning?: (message: string) => void;
}

export type StartResult = {
  status: "active" | "audioOnly" | "failed" | "cancelled";
  warnings: string[];
};

type SR = {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  onresult: ((e: any) => void) | null;
  onend: (() => void) | null;
  onerror: ((e: any) => void) | null;
  start(): void;
  stop(): void;
};

export function sttSupported(): boolean {
  const w = window as any;
  return !!(w.SpeechRecognition || w.webkitSpeechRecognition);
}

export class Sensor {
  private opts: SenseOptions;
  private t0 = 0;
  private stream: MediaStream | null = null;
  private recorder: MediaRecorder | null = null;
  private chunks: Blob[] = [];
  private videoDone: Promise<Blob | null> = Promise.resolve(null);
  private ctx: AudioContext | null = null;
  private analyser: AnalyserNode | null = null;
  private buf = new Float32Array(2048);
  private sr: SR | null = null;
  private srWanted = false;
  private restart: number | null = null;
  private stopped = false; // 한 시도에 한 Sensor. 권한 대기 중 취소도 포함한다.
  private segs: Seg[] = [];
  private interim = "";
  private face: any = null;
  private faceFrames = 0;
  private faceSeen = 0;
  private faceFacing = 0;
  private smileSum = 0;
  private lastFace: { present: boolean; facing: boolean } | null = null;
  private volSum = 0;
  private volN = 0;
  private speakingSec = 0;
  private noiseFloor = -60;
  private silenceStart: number | null = null;
  private longPauses = 0;
  private pitches: number[] = [];
  private timer: number | null = null;
  private raf: number | null = null;
  private lastFaceAt = 0;
  private paused = false;
  private pausedTotal = 0;
  private pausedAt = 0;
  timeline: TimelineEvent[] = [];
  micOk = false;
  camOk = false;
  sttOk = false;

  constructor(opts: SenseOptions) {
    this.opts = opts;
  }

  now(): number {
    const p = this.paused ? performance.now() - this.pausedAt : 0;
    return (performance.now() - this.t0 - this.pausedTotal - p) / 1000;
  }

  async start(): Promise<StartResult> {
    const warnings: string[] = [];
    const cancelled: StartResult = { status: "cancelled", warnings: [] };
    const fail = (message: string): StartResult => {
      this.stop();
      return { status: "failed", warnings: [message] };
    };
    if (this.stopped) return cancelled;
    if (!navigator.mediaDevices?.getUserMedia) {
      return fail(mediaErrorMessage(null, "mic"));
    }
    let stream: MediaStream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: true, noiseSuppression: true },
        video: this.opts.useCamera ? { facingMode: "user", width: { ideal: 640 }, height: { ideal: 480 } } : false,
      });
    } catch (e1) {
      if (this.stopped) return cancelled;
      if (!this.opts.useCamera) return fail(mediaErrorMessage(e1, "mic"));
      try {
        stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        warnings.push(mediaErrorMessage(e1, "camera"));
      } catch (e2) {
        return this.stopped ? cancelled : fail(mediaErrorMessage(e2, "mic"));
      }
    }
    if (this.stopped) {
      stream.getTracks().forEach((tr) => tr.stop());
      return cancelled;
    }
    this.stream = stream;
    const hasAudio = () => stream.getAudioTracks().some((track) => track.readyState === "live" && track.enabled);
    if (!hasAudio()) return fail(mediaErrorMessage({ name: "NotFoundError" }, "mic"));
    try {
      const ctx = (this.ctx = new AudioContext());
      if (ctx.state === "suspended") await ctx.resume();
      if (this.stopped) return cancelled;
      if (ctx.state !== "running" || !hasAudio()) throw new Error("inactive audio");
      this.analyser = ctx.createAnalyser();
      this.analyser.fftSize = 2048;
      ctx.createMediaStreamSource(stream).connect(this.analyser);
    } catch {
      return this.stopped ? cancelled : fail("소리 측정을 시작하지 못했어요. 기록은 남지 않아요. 마이크 연결을 확인해 주세요.");
    }
    this.micOk = true;
    this.t0 = performance.now();
    if (this.opts.record && typeof MediaRecorder !== "undefined") {
      try {
        const mime = ["video/webm;codecs=vp9,opus", "video/webm", "video/mp4"].find((m) => MediaRecorder.isTypeSupported?.(m));
        const rec = new MediaRecorder(this.stream, { mimeType: mime, videoBitsPerSecond: 600_000, audioBitsPerSecond: 48_000 });
        const done = new Promise<Blob | null>((res) => {
          rec.ondataavailable = (e) => e.data.size && this.chunks.push(e.data);
          rec.onstop = () => res(this.chunks.length ? new Blob(this.chunks, { type: rec.mimeType || mime || "video/webm" }) : null);
          rec.onerror = () => res(null);
        });
        rec.start(5000);
        this.videoDone = done;
        this.recorder = rec;
      } catch {
        warnings.push("이 브라우저에서는 영상을 저장할 수 없어요. 측정은 그대로 해요.");
      }
    }
    if (stream.getVideoTracks().some((track) => track.readyState === "live") && this.opts.video) {
      this.camOk = true;
      this.opts.video.srcObject = stream;
      this.opts.video.muted = true;
      void this.opts.video.play().then(() => {
        if (!this.stopped) return this.loadFace();
      }).catch(() => {
        if (!this.stopped) this.opts.onWarning?.("얼굴 방향을 확인할 수 없어요. 목소리만 잴게요.");
      });
    }
    if (this.opts.useStt) {
      try {
        if (sttSupported()) this.startStt();
        else warnings.push("이 브라우저는 받아쓰기를 지원하지 않아요. 속도·군말은 '못 잼'으로 남아요.");
      } catch {
        warnings.push("받아쓰기를 시작할 수 없어요. 음량과 쉼은 계속 잴게요.");
      }
    }
    this.timer = window.setInterval(() => this.tick(), 100);
    return { status: this.camOk ? "active" : "audioOnly", warnings };
  }

  private async loadFace() {
    const vision = await import("@mediapipe/tasks-vision");
    if (this.stopped) return;
    const fileset = await vision.FilesetResolver.forVisionTasks(new URL("mediapipe/wasm", document.baseURI).href);
    if (this.stopped) return;
    const face = await vision.FaceLandmarker.createFromOptions(fileset, {
      baseOptions: { modelAssetPath: new URL("models/face_landmarker.task", document.baseURI).href, delegate: "GPU" },
      runningMode: "VIDEO",
      numFaces: 1,
      outputFaceBlendshapes: true,
      outputFacialTransformationMatrixes: true,
    });
    if (this.stopped) return face.close();
    this.face = face;
    const loop = () => {
      if (this.stopped) return;
      this.raf = requestAnimationFrame(loop);
      const v = this.opts.video;
      const t = performance.now();
      if (!v || this.paused || v.readyState < 2 || t - this.lastFaceAt < 80) return; // ≈12 fps
      this.lastFaceAt = t;
      try {
        const r = this.face.detectForVideo(v, t);
        this.faceFrames++;
        const present = r.faceLandmarks?.length > 0;
        let facing = false;
        if (present) {
          this.faceSeen++;
          const m = r.facialTransformationMatrixes?.[0]?.data as number[] | undefined;
          const bs: Record<string, number> = {};
          for (const c of r.faceBlendshapes?.[0]?.categories ?? []) bs[c.categoryName] = c.score;
          if (m) {
            const yaw = (Math.asin(Math.max(-1, Math.min(1, -m[2]))) * 180) / Math.PI;
            const pitch = (Math.atan2(m[6], m[10]) * 180) / Math.PI;
            const lookAway = Math.max(bs.eyeLookOutLeft ?? 0, bs.eyeLookOutRight ?? 0, bs.eyeLookDownLeft ?? 0);
            facing = Math.abs(yaw) < 15 && Math.abs(pitch) < 15 && lookAway < 0.5;
          }
          if (facing) this.faceFacing++;
          this.smileSum += ((bs.mouthSmileLeft ?? 0) + (bs.mouthSmileRight ?? 0)) / 2;
        }
        this.lastFace = { present, facing };
      } catch {
        /* 한 프레임 실패는 넘긴다 */
      }
    };
    loop();
  }

  private startStt() {
    const w = window as any;
    const C = w.SpeechRecognition || w.webkitSpeechRecognition;
    const sr: SR = new C();
    sr.lang = "ko-KR";
    sr.continuous = true;
    sr.interimResults = true;
    sr.onresult = (e: any) => {
      let interim = "";
      for (let i = e.resultIndex; i < e.results.length; i++) {
        const res = e.results[i];
        if (res.isFinal) this.segs.push({ t: this.now(), text: res[0].transcript.trim() });
        else interim += res[0].transcript;
      }
      this.interim = interim;
      this.sttOk = true;
    };
    sr.onerror = (e: any) => {
      if (e?.error === "not-allowed" || e?.error === "service-not-allowed") this.srWanted = false;
    };
    sr.onend = () => {
      if (this.restart !== null) clearTimeout(this.restart);
      if (this.srWanted && !this.paused) this.restart = window.setTimeout(() => {
        if (!this.srWanted || this.paused) return;
        try { sr.start(); } catch { /* 이미 재개됨 */ }
      }, 250);
    };
    this.sr = sr;
    this.srWanted = true;
    sr.start();
  }

  pause(on: boolean) {
    if (this.stopped || !this.micOk || on === this.paused) return;
    this.paused = on;
    if (on) {
      this.pausedAt = performance.now();
      this.ctx?.suspend();
      try {
        this.sr?.stop();
      } catch {
        /* */
      }
    } else {
      this.pausedTotal += performance.now() - this.pausedAt;
      this.ctx?.resume();
      if (this.srWanted)
        try {
          this.sr?.start();
        } catch {
          /* */
        }
    }
  }

  private tick() {
    if (this.stopped || this.paused) return;
    const t = this.now();
    let rmsDb: number | null = null;
    let level = 0;
    let speaking = false;
    if (this.analyser) {
      this.analyser.getFloatTimeDomainData(this.buf);
      let s = 0;
      for (const x of this.buf) s += x * x;
      const rms = Math.sqrt(s / this.buf.length);
      rmsDb = 20 * Math.log10(rms + 1e-9);
      if (t < 2) this.noiseFloor = Math.max(this.noiseFloor, rmsDb); // 처음 2초 = 배경 소음
      const th = Math.max(this.noiseFloor + 10, -50);
      speaking = rmsDb > th;
      level = Math.max(0, Math.min(1, (rmsDb - th) / 25));
      if (speaking) {
        this.speakingSec += 0.1;
        this.volSum += rmsDb;
        this.volN++;
        if (this.silenceStart !== null && t - this.silenceStart >= 2.5 && this.speakingSec > 3) {
          this.longPauses++;
          this.timeline.push({ t: Math.round(this.silenceStart), kind: "pause", text: `${(t - this.silenceStart).toFixed(1)}초 멈춤`, ref: "D-PAUSE" });
        }
        this.silenceStart = null;
        if (Math.round(t * 10) % 3 === 0) {
          const hz = pitchHz(this.buf, this.ctx!.sampleRate);
          if (hz) this.pitches.push(hz);
        }
      } else if (this.silenceStart === null) this.silenceStart = t;
    }
    const recent = this.segs.filter((x) => x.t > t - 20);
    const pace20s = this.sttOk && t > 10 ? (countSyllables(recent.map((x) => x.text).join(" ")) / Math.min(20, t)) * 60 : null;
    const lastMin = this.segs.filter((x) => x.t > t - 60).map((x) => x.text).join(" ");
    const fillersLastMin = this.sttOk ? Object.values(countFillers(lastMin)).reduce((a, b) => a + b, 0) : null;
    this.opts.onTick({
      t,
      rmsDb,
      speaking,
      level,
      pace20s,
      fillersLastMin,
      facing: this.lastFace ? this.lastFace.facing : null,
      facePresent: this.lastFace ? this.lastFace.present : null,
      silenceSec: this.silenceStart === null ? 0 : t - this.silenceStart,
      interim: this.interim,
      sttOk: this.sttOk,
    });
  }

  /** from 초 이후 받아쓰기 */
  textSince(from: number): { text: string; first5s: string } {
    const xs = this.segs.filter((s) => s.t >= from);
    return { text: xs.map((s) => s.text).join(" "), first5s: xs.filter((s) => s.t < from + 7).map((s) => s.text).join(" ") };
  }

  transcript(): string {
    return this.segs.map((s) => s.text).join(" ");
  }

  /** 대표 프레임 (심층 리뷰에 보낼 때만 · 사용자가 켰을 때만) */
  grabFrame(): string | null {
    const v = this.opts.video;
    if (!v || !this.camOk || !v.videoWidth) return null;
    const c = document.createElement("canvas");
    c.width = 320;
    c.height = Math.round((320 * v.videoHeight) / v.videoWidth);
    c.getContext("2d")!.drawImage(v, 0, 0, c.width, c.height);
    return c.toDataURL("image/jpeg", 0.7);
  }

  private result: MetricSummary | null = null;

  /** 녹화한 영상 (녹화 안 했거나 실패면 null) — stop() 뒤에 부른다 */
  video(): Promise<Blob | null> {
    return this.videoDone;
  }

  stop(excludeFrom?: { from: number; to: number }[]): MetricSummary {
    if (this.result) return this.result; // 두 번 불려도 한 번만 닫는다
    this.stopped = true;
    if (this.timer !== null) clearInterval(this.timer);
    if (this.raf !== null) cancelAnimationFrame(this.raf);
    if (this.restart !== null) clearTimeout(this.restart);
    try {
      if (this.recorder && this.recorder.state !== "inactive") this.recorder.stop();
    } catch {
      this.videoDone = Promise.resolve(null); // 녹화 오류가 트랙 해제를 막으면 안 된다.
    }
    this.srWanted = false;
    if (this.sr) this.sr.onend = this.sr.onerror = this.sr.onresult = null;
    try {
      this.sr?.stop();
    } catch {
      /* */
    }
    this.stream?.getTracks().forEach((tr) => tr.stop());
    const video = this.opts.video;
    if (video && video.srcObject === this.stream) video.srcObject = null;
    void this.ctx?.close().catch(() => undefined);
    try {
      this.face?.close();
    } catch {
      /* */
    }
    const dur = this.micOk ? this.now() : 0;
    const talkSegs = this.segs.filter((s) => !(excludeFrom ?? []).some((r) => s.t >= r.from && s.t <= r.to));
    const text = talkSegs.map((s) => s.text).join(" ");
    const speakMin = Math.max(this.speakingSec, 1) / 60;
    const fillerCounts = countFillers(text);
    const fillers = Object.values(fillerCounts).reduce((a, b) => a + b, 0);
    const lower = text.toLowerCase();
    const kws = this.opts.keywords.filter(Boolean);
    const hits = kws.filter((k) => lower.includes(k.toLowerCase()));
    const first = talkSegs.filter((s) => s.t <= 60).map((s) => s.text).join(" ");
    const semis = this.pitches.map((hz) => 12 * Math.log2(hz / 100));
    const mean = semis.reduce((a, b) => a + b, 0) / (semis.length || 1);
    const std = Math.sqrt(semis.reduce((a, b) => a + (b - mean) ** 2, 0) / (semis.length || 1));
    const stt = this.sttOk && text.length > 0;
    return (this.result = {
      durationSec: Math.round(dur),
      speakingSec: Math.round(this.speakingSec),
      sttAvailable: stt,
      micAvailable: this.micOk,
      camAvailable: this.camOk && this.faceFrames > 0,
      syllablesPerMin: stt ? Math.round(countSyllables(text) / speakMin) : null,
      fillersPerMin: stt ? +(fillers / speakMin).toFixed(1) : null,
      fillerCounts,
      longPausesPer3Min: this.micOk && dur > 20 ? +((this.longPauses / dur) * 180).toFixed(1) : null,
      meanVolumeDb: this.volN ? +(this.volSum / this.volN).toFixed(1) : null,
      pitchStdSemitones: semis.length >= 20 ? +std.toFixed(2) : null,
      cameraFacingPct: this.faceSeen ? Math.round((this.faceFacing / this.faceSeen) * 100) : null,
      facePresentPct: this.faceFrames ? Math.round((this.faceSeen / this.faceFrames) * 100) : null,
      smileMean: this.faceSeen ? +(this.smileSum / this.faceSeen).toFixed(2) : null,
      keywordHitPct: stt && kws.length ? Math.round((hits.length / kws.length) * 100) : null,
      hookInFirstMinute: stt ? (HOOK_WORDS.some((w) => first.includes(w)) ? 1 : 0) : null,
      missedKeywords: stt ? kws.filter((k) => !hits.includes(k)) : [],
    });
  }
}

/** 자기상관으로 기본 주파수 (75–400 Hz) */
export function pitchHz(buf: Float32Array, rate: number): number | null {
  const minLag = Math.floor(rate / 400);
  const maxLag = Math.floor(rate / 75);
  let best = 0;
  let bestLag = 0;
  let e0 = 0;
  for (let i = 0; i < buf.length; i++) e0 += buf[i] * buf[i];
  if (e0 < 1e-4) return null;
  for (let lag = minLag; lag <= maxLag; lag++) {
    let c = 0;
    for (let i = 0; i + lag < buf.length; i++) c += buf[i] * buf[i + lag];
    if (c > best) {
      best = c;
      bestLag = lag;
    }
  }
  return best / e0 > 0.5 && bestLag ? rate / bestLag : null;
}

/** 권한 거부 · 장치 없음 · 사용 중 · 보안 연결 아님 → 사람이 읽는 안내 (실기기에서는 아직 못 봤다) */
export function mediaErrorMessage(err: unknown, kind: "mic" | "camera"): string {
  const name = (err as { name?: string } | null)?.name ?? "";
  const what = kind === "mic" ? "마이크" : "카메라";
  const tail = kind === "camera" ? " 목소리만 잴게요." : " 기록은 남지 않아요.";
  if (!err) return `이 브라우저에서는 ${what}를 열 수 없어요. https 주소로 열었는지 확인해 주세요.${tail}`;
  if (name === "NotAllowedError" || name === "SecurityError") return `${what} 권한이 꺼져 있어요. 브라우저 주소창 옆 설정에서 허용해 주세요.${tail}`;
  if (name === "NotFoundError" || name === "OverconstrainedError") return `${what}를 찾지 못했어요. 연결된 장치를 확인해 주세요.${tail}`;
  if (name === "NotReadableError" || name === "AbortError") return `${what}를 다른 앱이 쓰고 있는 것 같아요. 통화·녹음 앱을 닫고 다시 시작해 주세요.${tail}`;
  return `${what}를 못 열었어요. 브라우저 권한을 확인해 주세요.${tail}`;
}
