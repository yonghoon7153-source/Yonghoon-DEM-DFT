// 기기 안 측정 — 마이크(Web Audio) · 받아쓰기(Web Speech) · 얼굴(MediaPipe). 녹화는 설정에 따라 기기에만 저장.
// 시선은 얼굴 방향과 눈 움직임으로 추정한다. 실제 눈 맞춤·감정은 판정하지 않는다.
//             받아쓰기는 브라우저가 Google/Apple 서버로 보낼 수 있다 (설정에서 끌 수 있음 · docs/02_prd.md `6.1).

import { LocalVision } from "./videoAnalysis.ts";
import { VisionStats } from "./visual.ts";
import type { MetricSummary, TimelineEvent } from "./types.ts";

import { acquireMedia, createAudioContext, live, stopTracks } from "./media.ts";
import { beginRecording, type Recorder } from "./recording.ts";
import { PACE, speechRate } from "./pace.ts";
export { mediaErrorMessage } from "./media.ts";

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

export function reliable(value:unknown){
  return typeof value==="number" && Number.isFinite(value) && value>=.5 && value<=1;
}

interface Seg {
  trusted:boolean;
  t: number; // 받아쓴 글자가 도착한 때 (시작 기준 초)
  at: number; // 이 토막을 말한 가운데 때. 글자는 말보다 늦게 와서 답변 구간은 이 값으로 가른다.
  spokenSec: number; // 이 토막을 말한 시간. 글자와 같이 넣고 같이 뺀다.
  text: string;
}
const spokenOf = (segs: { spokenSec: number }[]) => segs.reduce((sum, s) => sum + s.spokenSec, 0);
/** 말한 시간의 절반이 지난 때. 말소리로 잡힌 게 없으면 글자가 도착한 때를 쓴다. */
function middleOf(ticks: { t: number; spokenSec: number }[], arrived: number) {
  let left = spokenOf(ticks) / 2;
  for (const tick of ticks) if ((left -= tick.spokenSec) <= 0) return tick.t;
  return arrived;
}
const total = (counts: Record<string, number>) => Object.values(counts).reduce((a, b) => a + b, 0);

export interface Snapshot {
  uncertain?:boolean;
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
  manual?: boolean;
  onInterrupted?: (message: string) => void;
  onWarning?: (message: string) => void;
}

export type StartResult = {
  status: "active" | "audioOnly" | "videoOnly" | "manual" | "failed" | "cancelled";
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

function recognitionAPI() {
  try {
    const w = window as any;
    return typeof w.SpeechRecognition === "function" ? w.SpeechRecognition : w.webkitSpeechRecognition;
  } catch { return undefined; }
}

export const sttSupported = () => typeof recognitionAPI() === "function";

export class Sensor {
  private opts: SenseOptions;
  private stream: MediaStream | null = null;
  private ctx: AudioContext | null = null;
  private analyser: AnalyserNode | null = null;
  private buf = new Float32Array(2048);
  private sr: SR | null = null;
  private srWanted = false;
  private restart: number | null = null;
  private stopped = false; // 한 시도에 한 Sensor. 권한 대기 중 취소도 포함한다.
  private segs: Seg[] = [];
  private interim = "";
  private vision: LocalVision | null = null;
  private visuals = new VisionStats();
  private lastFace: { present: boolean; gaze: boolean | null } | null = null;
  private volSum = 0;
  private volN = 0;
  private speakingSec = 0;
  private lastTick = 0;
  private unheard: { t: number; spokenSec: number }[] = []; // 말했지만 아직 글자로 오지 않은 구간
  private recentLevels: number[] = [];
  private silenceStart: number | null = null;
  private longPauses = 0;
  private pitches: number[] = [];
  private timer: number | null = null;
  private raf: number | null = null;
  private lastFaceAt = 0;
  timeline: TimelineEvent[] = [];
  micOk = false;
  camOk = false;
  sttOk = false;

  constructor(opts: SenseOptions) {
    this.opts = opts;
  }

  // 측정 통계는 세션 단위, 장치와 파일은 연결 한 번 단위로 관리한다.
  private epoch = 0;
  private activeSince: number | null = null;
  private elapsed = 0;
  private micElapsed = 0;
  private analyserWorked = false;
  private hadAudio = false;
  private byteBuf = new Uint8Array(2048);
  private clips: Promise<Blob | null>[] = [];
  private recorder: Recorder | null = null;
  private preview: MediaStream | null = null;
  private detach: (() => void)[] = [];
  get recording() { return this.recorder !== null; }
  get running() { return this.activeSince !== null; }
  private everStarted = false;
  get started() { return this.everStarted; }

  private seconds() {
    return this.activeSince === null ? 0 : (performance.now() - this.activeSince) / 1000;
  }

  now(): number {
    return this.elapsed + this.seconds();
  }

  async start(): Promise<StartResult> {
    const warnings: string[] = [];
    const cancelled: StartResult = { status: "cancelled", warnings: [] };
    if (this.stopped || this.running) return cancelled;
    const id = ++this.epoch;
    const current = () => !this.stopped && this.epoch === id;
    const fail = (messages: string[]): StartResult => {
      this.disconnect();
      return { status: "failed", warnings: messages };
    };
    if (!this.opts.manual) {
      // getUserMedia와 AudioContext 재개를 같은 사용자 탭에서 시작한다.
      const input = acquireMedia(this.opts.useCamera, current);
      const ctx = this.ctx = createAudioContext();
      const ready = this.resumeAudio(ctx);
      const result = await input;
      if (!current()) {
        stopTracks(result.stream);
        return cancelled;
      }
      if (!result.stream) return fail(result.warnings);
      warnings.push(...result.warnings);
      const stream = this.stream = result.stream;
      const hasAudio = () => stream.getAudioTracks().some(live);
      const hasVideo = () => stream.getVideoTracks().some(live);
      if (ctx && hasAudio() && await ready) {
        if (!current()) return cancelled;
        try {
          const analyser = ctx.createAnalyser();
          analyser.fftSize = 2048;
          ctx.createMediaStreamSource(stream).connect(analyser);
          this.analyser = analyser;
        } catch { /* 녹화기와 카메라는 Web Audio 없이도 쓸 수 있다. */ }
      }
      if (!current()) return cancelled;
      this.micOk = hasAudio();
      this.camOk = hasVideo();
      if (!this.camOk && !this.micOk) return fail(["장치 연결이 끊어졌어요. 다시 시도해 주세요."]);
      if (!this.analyser) {
        this.closeAudio();
        if (this.micOk) warnings.push("음량과 쉼을 측정할 수 없어요. 다른 앱에서 사용 중인 오디오를 닫고 다시 시도해 주세요.");
      }
      if (this.opts.record) {
        const recorder = beginRecording(stream, (message) => {
          if (!current()) return;
          if (!this.running) warnings.push(message);
          else {
            this.recorder = null;
            this.opts.onWarning?.(message);
          }
        });
        this.recorder = recorder;
        this.clips.push(recorder?.done ?? Promise.resolve(null));
      }
      if (!this.camOk && !this.analyser && !this.recorder) return fail(warnings);
      this.hadAudio ||= this.micOk;
      for (const track of stream.getTracks()) {
        if (typeof track.addEventListener !== "function" || !live(track)) continue;
        const lost = () => {
          if (!current()) return;
          this.disconnect();
          this.opts.onInterrupted?.(`${track.kind === "audio" ? "마이크" : "카메라"} 연결이 끊어졌어요. 장치를 확인하고 다시 연결해 주세요.`);
        };
        track.addEventListener("ended", lost);
        this.detach.push(() => track.removeEventListener("ended", lost));
      }
    }
    this.everStarted = true;
    this.recentLevels.length = 0; // 재연결하면 다른 마이크일 수 있다.
    this.activeSince = performance.now();
    this.lastTick = this.elapsed;
    this.interim = "";
    this.sttOk = false;
    if (this.camOk && this.opts.video) this.attachPreview(this.opts.video);
    if (this.micOk && this.opts.useStt) {
      try {
        if (sttSupported()) this.startStt();
        else warnings.push("받아쓰기를 지원하지 않아요. 속도·군말은 제외하고 질문과 연습은 계속할 수 있어요.");
      } catch {
        this.stopStt();
        warnings.push("받아쓰기를 시작할 수 없어요. 질문과 연습은 계속할 수 있어요.");
      }
    }
    this.timer = window.setInterval(() => this.tick(), 100);
    return { status: this.opts.manual ? "manual" : this.camOk ? (this.micOk ? "active" : "videoOnly") : "audioOnly", warnings };
  }

  private async resumeAudio(ctx: AudioContext | null): Promise<boolean> {
    if (!ctx) return false;
    if (ctx.state === "running") return true;
    let timeout: ReturnType<typeof setTimeout> | undefined;
    try {
      await Promise.race([
        ctx.resume(),
        new Promise<void>((resolve) => { timeout = setTimeout(resolve, 2000); }),
      ]);
      return String(ctx.state) === "running";
    } catch { return false; }
    finally { clearTimeout(timeout); }
  }

  // iOS는 화면에 붙은 음소거 인라인 비디오에서 재생을 시작해야 한다.
  attachPreview(video: HTMLVideoElement) {
    if (!this.stream || !this.camOk || !this.running || (this.preview && video.srcObject === this.preview)) return;
    const id = this.epoch;
    this.opts.video = video;
    const warn = () => {
      if (id === this.epoch) this.opts.onWarning?.("카메라 미리보기를 열 수 없어요. 멈춤을 누른 뒤 다시 연결하거나 카메라를 끄고 연습해 주세요.");
    };
    try {
      video.muted = true;
      video.defaultMuted = true;
      video.playsInline = true;
      video.setAttribute("webkit-playsinline", "");
      // WebKit은 오디오 첫 패킷이 오지 않으면 영상 디코딩까지 기다릴 수 있다.
      // 미리보기만 같은 비디오 트랙을 공유한다. 녹화는 원래 오디오+비디오 스트림으로 한다.
      this.preview = this.stream;
      if (this.micOk && typeof MediaStream === "function") {
        try { this.preview = new MediaStream(this.stream.getVideoTracks()); }
        catch { /* 구형 기기는 원본 스트림으로 재생 */ }
      }
      video.srcObject = this.preview;
      void Promise.resolve(video.play()).then(() => {
        if (id !== this.epoch) return;
        void this.loadFace(id).catch(() => {
          if (id === this.epoch) this.opts.onWarning?.("얼굴 방향 분석을 사용할 수 없어요. 미리보기와 연습은 계속할 수 있어요.");
        });
      }, warn);
    } catch { warn(); }
  }

  private async loadFace(id: number) {
    const vision = new LocalVision(message => { if (id === this.epoch) this.opts.onWarning?.(message); });
    this.vision = vision;
    await vision.open();
    if (id !== this.epoch) return vision.close();
    let lastVideoTime = -1;
    let interval = 175;
    const loop = () => {
      if (id !== this.epoch) return;
      this.raf = requestAnimationFrame(loop);
      const v = this.opts.video;
      const t = performance.now();
      if (!v || v.readyState < 2 || t - this.lastFaceAt < interval || v.currentTime === lastVideoTime) return;
      lastVideoTime = v.currentTime;
      this.lastFaceAt = t;
      this.lastFace = vision.sample(v, Math.round(t), this.visuals);
      // 느린 기기는 분석 주기를 늘려 녹음·미리보기와 기본 조작에 시간을 남긴다.
      interval = Math.min(750, Math.max(175, (performance.now()-t)*4));
    };
    loop();
  }

  visualSummary() { return this.visuals.finish("live"); }

  private startStt() {
    const C = recognitionAPI();
    const sr: SR = new C();
    sr.lang = "ko-KR";
    sr.continuous = true;
    sr.interimResults = true;
    sr.onresult = (e: any) => {
      let interim = "";
      for (let i = e.resultIndex; i < e.results.length; i++) {
        const res = e.results[i];
        if (res.isFinal) {
          const t = this.now();
          const spoken = this.unheard.splice(0);
          this.segs.push({ t, at: middleOf(spoken, t), spokenSec: spokenOf(spoken), text: res[0].transcript.trim(), trusted:reliable(res[0].confidence) });
        } else interim += res[0].transcript;
      }
      this.interim = interim;
      this.sttOk = true;
    };
    const unavailable = () => {
      if (!this.srWanted) return;
      this.srWanted = false;
      this.interim = "";
      this.sttOk = false;
      this.opts.onWarning?.("받아쓰기가 중단됐어요. 음성 인식 권한과 네트워크를 확인해 주세요. 질문과 연습은 계속할 수 있어요.");
    };
    sr.onerror = (e: any) => {
      if (e?.error !== "no-speech") unavailable();
    };
    sr.onend = () => {
      if (this.restart !== null) clearTimeout(this.restart);
      if (this.srWanted) this.restart = window.setTimeout(() => {
        if (!this.srWanted || this.sr !== sr) return;
        try { sr.start(); } catch { unavailable(); }
      }, 250);
    };
    this.sr = sr;
    this.srWanted = true;
    sr.start();
  }

  private stopStt() {
    this.srWanted = false;
    if (this.restart !== null) clearTimeout(this.restart);
    this.restart = null;
    const sr = this.sr;
    this.sr = null;
    if (!sr) return;
    sr.onend = sr.onerror = sr.onresult = null;
    try { sr.stop(); } catch { /* 이미 닫힌 인식기 */ }
  }

  private closeAudio() {
    const ctx = this.ctx;
    this.analyser = null;
    this.ctx = null;
    try { void ctx?.close?.()?.catch(() => undefined); } catch { /* 종료된 Web Audio */ }
  }

  // 숨김, 화면 잠금, 장치 분리, 일시정지 모두 동일하게 해제한다. 재획득은 다음 사용자 탭에서만 한다.
  disconnect() {
    this.epoch++;
    if (this.analyser && this.analyserWorked) this.micElapsed += this.seconds();
    this.elapsed = this.now();
    this.activeSince = null;
    if (this.timer !== null) clearInterval(this.timer);
    if (this.raf !== null) cancelAnimationFrame(this.raf);
    this.timer = this.raf = null;
    for (const off of this.detach.splice(0)) off();
    this.stopStt();
    this.recorder?.stop();
    this.recorder = null;
    const video = this.opts.video;
    try {
      if (video && video.srcObject === this.preview) video.srcObject = null;
    } catch { /* 아래에서 트랙을 직접 종료한다. */ }
    this.preview = null;
    this.opts.video = null;
    stopTracks(this.stream);
    this.stream = null;
    this.closeAudio();
    this.vision?.close();
    this.vision = this.lastFace = null;
    this.visuals.resetMovement();
    this.silenceStart = null;
    this.unheard.length = 0; // 멈추면 이 말의 글자는 오지 않는다.
    this.micOk = this.camOk = false;
  }

  private tick() {
    if (!this.running) return;
    const t = this.now();
    // 느린 기기는 타이머가 밀린다. 횟수 대신 실제로 지난 시간을 더한다.
    const dt = Math.min(0.5, Math.max(0, t - this.lastTick));
    this.lastTick = t;
    let rmsDb: number | null = null;
    let level = 0;
    let speaking = false;
    if (this.analyser) {
      try {
        if (typeof this.analyser.getFloatTimeDomainData === "function") this.analyser.getFloatTimeDomainData(this.buf);
        else {
          this.analyser.getByteTimeDomainData(this.byteBuf);
          for (let i = 0; i < this.buf.length; i++) this.buf[i] = (this.byteBuf[i] - 128) / 128;
        }
        this.analyserWorked = true;
      } catch {
        this.closeAudio();
        this.silenceStart = null;
        this.opts.onWarning?.("이 브라우저에서는 음량과 쉼을 측정할 수 없어요.");
        return;
      }
      let s = 0;
      for (const x of this.buf) s += x * x;
      const rms = Math.sqrt(s / this.buf.length);
      rmsDb = 20 * Math.log10(rms + 1e-9);
      // 첫마디나 탭 소리가 커도 나머지 세션이 무음이 되지 않도록
      // 최근 약 4초에서 가장 조용한 10% 지점을 배경으로 추정한다.
      this.recentLevels.push(rmsDb);
      if (this.recentLevels.length > 40) this.recentLevels.shift();
      const sorted = this.recentLevels.slice().sort((a, b) => a - b);
      const background = sorted[Math.floor((sorted.length - 1) / 10)];
      const th = Math.max(-50, Math.min(-32, background + 10));
      speaking = rmsDb > th;
      level = Math.max(0, Math.min(1, (rmsDb - th) / 25));
      if (speaking) {
        this.speakingSec += dt;
        this.unheard.push({ t, spokenSec: dt });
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
    const recent = this.segs.filter((x) => x.t > t - PACE.windowSec);
    const uncertain=this.segs.some(x=>!x.trusted && x.t>t-60);
    const rate = !uncertain && this.sttOk && t > PACE.warmupSec ? speechRate({
      syllables: countSyllables(recent.map((x) => x.text).join(" ")),
      spokenSec: spokenOf(recent), totalSec: Math.min(PACE.windowSec, t),
    }) : null;
    const pace20s = rate?.pace ?? null;
    const lastMin = this.segs.filter((x) => x.t > t - 60).map((x) => x.text).join(" ");
    const fillersLastMin = this.sttOk && !uncertain && lastMin ? total(countFillers(lastMin)) : null;
    this.opts.onTick({
      t,
      rmsDb,
      speaking,
      level,
      pace20s,
      fillersLastMin,
      facing: this.lastFace?.gaze ?? null,
      facePresent: this.lastFace ? this.lastFace.present : null,
      silenceSec: this.silenceStart === null ? 0 : t - this.silenceStart,
      interim: this.interim,
      sttOk: this.sttOk, uncertain,
    });
  }

  /** from 초 이후 받아쓰기 */
  textSince(from: number): { text: string; first5s: string; trusted:boolean } {
    const xs = this.segs.filter((s) => s.at >= from);
    return { text: xs.map((s) => s.text).join(" "), trusted: xs.every(x=>x.trusted), first5s: xs.filter((s) => s.t < from + 7).map((s) => s.text).join(" ") };
  }

  reliableTranscript(){
    return this.segs.every(s=>s.trusted)?this.transcript():"";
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
    try {
      c.getContext("2d")!.drawImage(v, 0, 0, c.width, c.height);
      return c.toDataURL("image/jpeg", 0.7);
    } catch { return null; }
  }

  private result: MetricSummary | null = null;

  recordings() {
    return Promise.all(this.clips);
  }

  video(): Promise<Blob | null> {
    return this.clips[0] ?? Promise.resolve(null);
  }

  /** answers = 질문에 답한 구간. 발표 지표에서는 그 구간의 글자와 말한 시간을 같이 뺀다. */
  stop(answers: { from: number; to: number }[] = []): MetricSummary {
    if (this.result) return this.result;
    this.stopped = true;
    this.disconnect();
    const dur = this.elapsed;
    const visual = this.visualSummary();
    const talkSegs = this.segs.filter((s) => !answers.some((r) => s.at >= r.from && s.at <= r.to));
    const text = talkSegs.map((s) => s.text).join(" ");
    const fillerCounts = countFillers(text);
    const lower = text.toLowerCase();
    const kws = this.opts.keywords.filter(Boolean);
    const hits = kws.filter((k) => lower.includes(k.toLowerCase()));
    const first = talkSegs.filter((s) => s.t <= 60).map((s) => s.text).join(" ");
    const semis = this.pitches.map((hz) => 12 * Math.log2(hz / 100));
    const mean = semis.reduce((a, b) => a + b, 0) / (semis.length || 1);
    const std = Math.sqrt(semis.reduce((a, b) => a + (b - mean) ** 2, 0) / (semis.length || 1));
    const uncertain=talkSegs.some(s=>!s.trusted);
    const stt = text.length > 0 && !uncertain;
    const rate = stt && this.analyserWorked ? speechRate({
      syllables: countSyllables(text), fillers: total(fillerCounts), spokenSec: spokenOf(talkSegs),
      totalSec: dur - answers.reduce((sum, r) => sum + Math.max(0, r.to - r.from), 0),
    }) : null;
    return (this.result = {
      durationSec: Math.round(dur),
      speakingSec: Math.round(this.speakingSec),
      sttAvailable: stt, uncertain,
      micAvailable: this.hadAudio,
      volumeAvailable: this.analyserWorked,
      camAvailable: visual.samples > 0,
      syllablesPerMin: rate?.pace == null ? null : Math.round(rate.pace),
      fillersPerMin: rate?.fillers == null ? null : +rate.fillers.toFixed(1),
      ...(rate ? { rateCheck: rate.check } : {}),
      fillerCounts,
      longPausesPer3Min: this.micElapsed > 20 && this.speakingSec > 3 ? +((this.longPauses / this.micElapsed) * 180).toFixed(1) : null,
      meanVolumeDb: this.volN ? +(this.volSum / this.volN).toFixed(1) : null,
      pitchStdSemitones: semis.length >= 20 ? +std.toFixed(2) : null,
      // N-GAZE는 눈을 관찰한 표본만 채점한다. 얼굴 각도만 있으면 별도 관찰치로 보여 준다.
      cameraFacingPct: visual.gaze,
      facePresentPct: visual.facePresence,
      smileMean: visual.smile,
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
