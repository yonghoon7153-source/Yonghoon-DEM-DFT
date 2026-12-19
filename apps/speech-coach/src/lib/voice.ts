// 음성은 항상 같은 출처의 /api/tts. 재생기는 하나, 화면이 바뀌면 예약·합성·재생을 함께 취소한다.
import { createAudioContext } from "./media.ts";
import { lipTrack } from "./lipTrack.ts";
import { pauseMs, planClip, speechWindow, spokenText, stripMarkup, type VoiceLine } from "./voicePacing.ts";
import { voiceWithAddress } from "./voiceAddress.ts";
export { stripMarkup } from "./voicePacing.ts";

const errors: Record<string, string> = {
  not_recorded: "하은 녹음이 없는 대사예요.",
  unconfigured: "서버에 음성 키가 등록되지 않았어요.",
  origin: "같은 사이트에서 다시 열어 주세요.",
  key_format: "등록한 음성 키의 공백과 따옴표를 확인해 주세요.",
  auth: "Typecast API 인증에 실패했어요. 서버의 음성 키를 확인해 주세요.",
  forbidden: "Typecast API 접근이 거부됐어요. 계정 권한을 확인해 주세요.",
  voice: "하은 음성을 찾지 못했어요.",
  ambiguous: "하은 음성 ID를 지정해야 해요.",
  model: "하은 음성 모델을 확인해 주세요.",
  quota: "합성 이용 한도와 Typecast 계정 상태를 확인해 주세요.",
  rate: "요청이 많아요. 잠시 후 다시 시도해 주세요.",
  audio: "오디오를 재생할 수 없어요.",
  invalid: "대사 형식을 확인해 주세요.",
  too_long: "대사가 너무 길어요.",
  timeout: "음성 응답이 늦어졌어요.",
  format: "Typecast 요청 형식을 확인해 주세요.",
  text: "읽을 수 없는 문자가 있어요. 대사의 기호를 확인해 주세요.",
  catalog: "Typecast 음성 목록을 읽지 못했어요.",
  endpoint: "Typecast 음성 목록 주소를 확인해 주세요.",
  redirect: "음성 서비스가 다른 주소로 연결을 요청해 중단했어요.",
  unreachable: "서버에서 Typecast에 접속하지 못했어요. 잠시 후 다시 시도해 주세요.",
  upstream: "Typecast 서비스에 오류가 생겼어요. 잠시 후 다시 시도해 주세요.",
  gateway: "음성 서버 응답을 받지 못했어요. 잠시 후 다시 연결해 주세요.",
  internal: "앱의 음성 서버에서 오류가 생겼어요.",
  offline: "네트워크 또는 서버 경로를 확인해 주세요.",
  gesture: "화면을 눌러 오디오 재생을 허용해 주세요.",
};
export function voiceReason(code: string): string {
  return Object.prototype.hasOwnProperty.call(errors, code) ? errors[code] : errors.offline;
}
type Status = { phase: "checking" | "ready" | "recorded" | "failed"; message: string };
let status: Status = { phase: "checking", message: "서버 음성 확인 중" };
const watchers = new Set<() => void>();
export const voiceStatus = () => status;
export function observeVoice(fn: () => void) {
  watchers.add(fn);
  return () => {
    watchers.delete(fn);
  };
}
function publish(code: string) {
  status =
    code === "recorded" || code === "not_recorded"
      ? { phase: "recorded", message: "베타 · 하은 녹음 재생 가능 · 실시간 합성 꺼짐" }
      : code === "ready"
      ? { phase: "ready", message: "서버 음성 연결됨 · Typecast 하은" }
      : code === "checking"
        ? { phase: "checking", message: "서버 음성 확인 중" }
        : { phase: "failed", message: "서버 음성 연결 실패 · " + voiceReason(code) };
  watchers.forEach((f) => f());
}
let probeId = 0;
const controller = () => (typeof AbortController === "function" ? new AbortController() : undefined);
async function timed<T>(task: Promise<T>, ms: number, abort?: AbortController): Promise<T> {
  let timer = 0;
  const timeout = new Promise<never>((_, reject) => {
    timer = window.setTimeout(() => {
      reject(new Error("timeout"));
      abort?.abort();
    }, ms);
  });
  try {
    return await Promise.race([task, timeout]);
  } finally {
    clearTimeout(timer);
  }
}
// Pages나 프록시가 JSON 대신 오류 페이지를 보내도 연결 오류와 인증 실패를 구별한다.
async function serverCode(r: Response): Promise<string> {
  const b = await r.json().catch(() => null);
  if (r.ok) {
    if (b?.ok !== true || b?.voice !== "하은") return "catalog";
    return b.code === "recorded" ? "recorded" : "ready";
  }
  if (typeof b?.code === "string" && Object.prototype.hasOwnProperty.call(errors, b.code)) return b.code;
  if (r.status === 429) return "rate";
  if (r.status === 504) return "timeout";
  if (r.status >= 500) return "gateway";
  return "offline";
}

export async function checkVoice() {
  const id = ++probeId,
    c = controller();
  publish("checking");
  try {
    const result = await timed(
      (async () => {
        const r = await fetch("/api/tts", { priority:"high",
          signal: c?.signal,
          headers: { Accept: "application/json" },
          cache: "no-store",
          redirect: "error",
        });
        return serverCode(r);
      })(),
      8500,
      c,
    );
    if (id === probeId) publish(result || "offline");
  } catch (e) {
    if (id === probeId) publish((e as Error).message);
  }
}
let ctx: AudioContext | null = null;
let unlocked = false;
const cache = new Map<string, AudioData>(); // 현재 탭에만, 12개 / 6 MiB 제한
export const audioUnlocked = () => unlocked;

export function unlockAudio(): void {
  try {
    if (!ctx || ctx.state === "closed") ctx = createAudioContext();
    if (ctx && (!unlocked || ctx.state !== "running")) {
      void ctx.resume().catch(() => {});
      const source = ctx.createBufferSource();
      source.buffer = ctx.createBuffer(1, 1, 22050);
      source.connect(ctx.destination);
      source.onended = () => source.disconnect();
      source.start();
    }
    unlocked = true;
  } catch {
    unlocked = typeof Audio === "function" || typeof SpeechSynthesisUtterance === "function";
  }
}
// 말풍선 경계를 예상 글자 위치 근처의 실제 무음 끝에 맞춘다. 프레임은 10ms 단위.
export function bubbleStarts(bubbles: string[], ms: number, rms: number[] = []): number[] {
  const sizes = bubbles.map((x) => Math.max(1, x.replace(/\s/g, "").length));
  const count = sizes.reduce((a, b) => a + b, 0);
  let chars = 0;
  const result: number[] = [];
  const ends: number[] = [];
  for (let i = 0; i < rms.length;) {
    if (rms[i] > 0.009) {
      i++;
      continue;
    }
    const first = i;
    while (i < rms.length && rms[i] <= 0.009) i++;
    if (i - first >= 11 && i < rms.length && first > 0) ends.push(i * 10);
  }
  for (let i = 0; i < sizes.length; i++) {
    const ideal = (chars * ms) / count;
    const prev = result[i - 1] || 0;
    const next = ((chars + sizes[i]) * ms) / count;
    const near = ends
      .filter(
        (t) => t > prev + 80 && t < (ideal + next) / 2 && Math.abs(t - ideal) < Math.min(680, ms * 0.16),
      )
      .sort((a, b) => Math.abs(a - ideal) - Math.abs(b - ideal))[0];
    result.push(i === 0 ? 0 : Math.max(prev + 1, near ?? ideal));
    chars += sizes[i];
  }
  return result;
}
async function getAudio(body: string, c?: AbortController) {
  const r = await fetch("/api/tts", { priority:"high",
    method: "POST",
    headers: { "Content-Type": "application/json", Accept: "audio/mpeg, audio/wav, application/json" },
    cache: "no-store",
    body,
    signal: c?.signal,
    redirect: "error",
  });
  if (!r.ok) throw new Error(await serverCode(r));
  if (!r.headers.get("content-type")?.startsWith("audio/")) throw new Error("format");
  const bytes = await r.arrayBuffer();
  if (!bytes.byteLength || bytes.byteLength > 8000000) throw new Error("audio");
  return { bytes, recorded: r.headers.get("x-voice-source") === "haeun-recording" };
}

function footprint(file:AudioData){
  return file.bytes.byteLength+(file.buffer ? file.buffer.length*file.buffer.numberOfChannels*4 : 0);
}
function remember(key: string, file: AudioData) {
  // Keep long clips encoded so one replay cannot evict every short cue.
  if(footprint(file)>2*1024*1024)file={bytes:file.bytes,recorded:file.recorded};
  cache.set(key, file);
  let n = 0;
  cache.forEach((b) => {
    n += footprint(b);
  });
  for (const [id, b] of cache) {
    if (n <= 6 * 1024 * 1024 && cache.size <= 12) break;
    cache.delete(id);
    n -= footprint(b);
  }
}

export type VoiceSource = "typecast" | "recorded" | "browser" | "text";
type Options = {
  volume: number;
  browserFallback: boolean;
  onStart: (index: number, source: VoiceSource) => void;
  onLevel: (value: number, round?: number, aperture?: number) => void;
};
type Clip = { done: Promise<void>; stop: () => void; endAt?: number };
type AudioFile = { bytes: ArrayBuffer; recorded: boolean };
type AudioData = AudioFile & { buffer?: AudioBuffer };
export type VoiceRun = { stop: () => void; done: Promise<boolean> };
let current: VoiceRun | undefined;
export function stopVoice() {
  current?.stop();
}
export function forgetVoice() {
  stopVoice();
  cache.clear();
}

function decodedPlay(
  ac: AudioContext,
  raw: AudioBuffer,
  o: Options,
  index: number,
  prevEnd: number | undefined,
  gap: number,
  line: VoiceLine,
): Clip {
  const buf = voiceWithAddress(ac, raw, line);
  const source = ac.createBufferSource(),
    gain = ac.createGain();
  const waveform = speechWindow(buf.getChannelData(0), buf.sampleRate);
  const lips = lipTrack(spokenText(line), waveform);
  const { when, offset, duration, audibleAt, endAt } = planClip(waveform, ac.currentTime, prevEnd, gap);
  source.buffer = buf;
  const volume = Math.max(0, Math.min(1, o.volume));
  gain.gain.value = volume;
  // 여백 안쪽의 짧은 페이드로 자른 경계에서만 클릭음을 없앤다.
  if (offset > 0) {
    gain.gain.setValueAtTime(0, when);
    gain.gain.linearRampToValueAtTime(volume, when + 0.004);
  }
  if (offset + duration < buf.duration) {
    gain.gain.setValueAtTime(volume, when + duration - 0.006);
    gain.gain.linearRampToValueAtTime(0, when + duration);
  }
  source.connect(gain);
  gain.connect(ac.destination);
  let frame = 0,
    wake = 0,
    started = false,
    ended = false,
    finish!: () => void;
  const done = new Promise<void>((resolve) => {
    finish = resolve;
  });
  const end = () => {
    if (ended) return;
    ended = true;
    cancelAnimationFrame(frame);
    clearTimeout(wake);
    source.disconnect();
    gain.disconnect();
    if (started) o.onLevel(0);
    finish();
  };
  const stop = () => {
    if (ended) return;
    try {
      source.stop();
    } catch {
      /* 이미 종료 */
    }
    end();
  };
  // 예약 시점에는 화면을 바꾸지 않는다. 발성과 같은 시계로 자막·표정·입을 구동한다.
  const tick = () => {
    if (ended) return;
    const now = ac.currentTime;
    // 대기 줄은 매 프레임 돌리지 않는다. 오디오 시계가 멈추면 화면도 기다린다.
    if (now < audibleAt) {
      wake = window.setTimeout(tick, Math.max(4, (audibleAt - now) * 1000));
      return;
    }
    if (!started) {
      started = true;
      o.onStart(index, "typecast");
    }
    const i = Math.floor((now - when + offset) * 100);
    o.onLevel(Math.min(1, (waveform.rms[i] || 0) * 7), lips.round[i], lips.aperture[i]);
    frame = requestAnimationFrame(tick);
  };
  source.onended = end;
  try {
    source.start(when, offset, duration);
    tick();
  } catch (e) {
    end();
    throw e;
  }
  return { stop, done, endAt };
}

// Web Audio가 없는 기기와 기기 음성은 시작/종료 이벤트로 같은 큐에 참여한다.
function nativePlay(bytes: ArrayBuffer, o: Options, index: number): Clip & { ready: Promise<void> } {
  const audio = new Audio();
  const url = URL.createObjectURL(
    new Blob([bytes], { type: new Uint8Array(bytes)[0] === 82 ? "audio/wav" : "audio/mpeg" }),
  );
  let resolve!: () => void,
    startedOK!: () => void,
    reject!: (e: unknown) => void,
    ended = false,
    started = false;
  const done = new Promise<void>((res) => {
    resolve = res;
  });
  const ready = new Promise<void>((res, rej) => {
    startedOK = res;
    reject = rej;
  });
  const finish = (error?: unknown) => {
    if (ended) return;
    ended = true;
    clearTimeout(timer);
    audio.onplaying = audio.onerror = audio.onended = null;
    audio.pause();
    URL.revokeObjectURL(url);
    o.onLevel(0);
    if (error && !started) reject(error);
    else startedOK();
    resolve();
  };
  const timer = window.setTimeout(() => finish(new Error("audio")), 5000);
  audio.onplaying = () => {
    if (started || ended) return;
    started = true;
    clearTimeout(timer);
    o.onStart(index, "typecast");
    o.onLevel(0.35);
    startedOK();
  };
  audio.onended = () => finish();
  audio.onerror = () => finish(new Error("audio"));
  try {
    audio.src = url;
    audio.volume = o.volume;
    void Promise.resolve(audio.play()).catch(finish);
  } catch (e) {
    finish(e);
  }
  return { done, ready, stop: () => finish() };
}

function browserPlay(line: VoiceLine, o: Options, stage: number, index: number): Clip {
  const plain = stripMarkup(spokenText(line));
  const u = new SpeechSynthesisUtterance(plain);
  u.lang = "ko-KR";
  u.voice = speechSynthesis.getVoices().find((v) => v.lang.startsWith("ko")) || null;
  u.volume = o.volume;
  u.rate = 0.97 + 0.03 * stage;
  let ended = false,
    started = false,
    resolve!: () => void;
  const done = new Promise<void>((res) => {
    resolve = res;
  });
  const end = () => {
    if (ended) return;
    ended = true;
    clearTimeout(timer);
    o.onLevel(0);
    resolve();
  };
  const stop = () => {
    if (!ended) {
      end();
      speechSynthesis.cancel();
    }
  };
  const timer = window.setTimeout(stop, Math.max(1200, plain.length * 150) * 2 + 3000);
  const start = () => {
    if (ended || started) return;
    started = true;
    o.onStart(index, "browser");
    o.onLevel(0.35);
  };
  u.onstart = start;
  u.onboundary = () => {
    if (!ended) {
      start();
      o.onLevel(0.5);
    }
  };
  u.onend = u.onerror = end;
  try {
    speechSynthesis.speak(u);
  } catch (e) {
    end();
    throw e;
  }
  return { done, stop };
}

// 이벤트의 '다음'을 탭해 소유권이 넘어가도 이미 합성 중인 같은 줄은 공유한다.
// 한 번의 화면 갱신 사이에 새 소유자가 없으면 실제 HTTP 요청도 취소한다.
type Job = { bytes: Promise<AudioFile>; release: () => void; abortTimer: number };
const loading = new Map<string, Job>();
function acquire(key: string): Job {
  const existing = loading.get(key);
  if (existing) {
    clearTimeout(existing.abortTimer);
    return existing;
  }
  const c = controller();
  const job: Job = {
    abortTimer: 0,
    bytes: timed(getAudio(key, c), 24500, c).finally(() => {
      clearTimeout(job.abortTimer);
      if (loading.get(key) === job) loading.delete(key);
    }),
    release() {
      job.abortTimer = window.setTimeout(() => {
        if (loading.get(key) !== job) return;
        loading.delete(key);
        c?.abort();
      }, 0);
    },
  };
  loading.set(key, job);
  return job;
}

// 한 탭에 소유자는 하나뿐이다. 완료한 오디오만 탭 캐시에 남기고, 예약한 노드·요청은 소유자와 함께 닫는다.
export function playVoiceLines(
  lines: readonly VoiceLine[],
  stage: number,
  options: Options,
): VoiceRun | null {
  if (!unlocked || document.hidden || options.volume <= 0 || !lines.length) return null;
  stopVoice();
  ++probeId;
  const clips = new Set<Clip>();
  let stopped = false,
    pending: (() => void) | undefined,
    wake: (() => void) | undefined;
  const live = () => !stopped && !document.hidden;
  const stop = () => {
    if (stopped) return;
    stopped = true;
    pending?.();
    wake?.();
    for (const clip of clips) clip.stop();
    clips.clear();
    if (current === run) current = undefined;
  };
  const wait = (ms: number) =>
    new Promise<void>((resolve) => {
      const done = () => {
        clearTimeout(timer);
        wake = undefined;
        resolve();
      };
      const timer = window.setTimeout(done, ms);
      wake = done;
    });
  const ac = ctx;
  const bodyOf = (line: VoiceLine) => JSON.stringify({ text: spokenText(line), emotion: line.emotion, stage });
  // 첫 응답이 오자마자 다음 줄을 준비한다. 합성 요청은 동시에 하나만 보내 쿼터가 막혀도 연쇄 요청하지 않는다.
  async function prepare(line: VoiceLine): Promise<AudioData> {
    const key = bodyOf(line);
    const cached = cache.get(key);
    const job = cached ? null : acquire(key);
    pending = job?.release;
    try {
      const file = cached || (await job!.bytes);
      const { bytes } = file;
      if (!live()) throw new Error("cancelled");
      let buffer=cached?.buffer;
      if (!buffer && ac?.state === "running" && ac.decodeAudioData) {
        buffer = await timed(
          new Promise<AudioBuffer>((res, rej) => ac.decodeAudioData(bytes.slice(0), res, rej)),
          5500,
        );
      }
      if (!live()) throw new Error("cancelled");
      if (!cached) {
        remember(key, {...file,buffer});
        publish(file.recorded ? "recorded" : "ready");
      }
      return { ...file, buffer };
    } finally {
      pending = undefined;
    }
  }
  function failed(e: unknown) {
    const err = e as Error;
    publish(
      err?.name === "NotAllowedError" ? "gesture" : err?.name === "EncodingError" ? "audio" : err?.message,
    );
  }
  async function play() {
    let last: Clip | undefined;
    let fallback = false, deviceSequence = false;
    let activeIndex = -1;
    let lastEnd = 0;
    const track = (clip: Clip) => {
      clips.add(clip);
      const release = () => {
        clips.delete(clip);
        lastEnd = performance.now();
      };
      void clip.done.then(release, release);
      last = clip;
    };
    // StrictMode가 바로 정리하는 마운트에는 과금 요청을 보내지 않는다.
    await Promise.resolve();
    for (let i = 0; i < lines.length; i++) {
      if (!live()) return false;
      const line = lines[i];
      const o: Options = {
        ...options,
        onStart: (n, s) => {
          if (live() && n > activeIndex) {
            activeIndex = n;
            options.onStart(n, s);
          }
        },
        onLevel: (v, round, aperture) => {
          if (live() && i === activeIndex) options.onLevel(v, round, aperture);
        },
      };
      const gap = i ? pauseMs(lines[i - 1], line) : 0;
      // 긴 대본이라도 디코딩 버퍼는 재생 중인 것과 그 뒤 두 개까지만 유지한다.
      if (clips.size >= 3) await Promise.race([...clips].map((c) => c.done));
      if (!live()) return false;
      let bytes: ArrayBuffer | undefined;
      if (!fallback) {
        try {
          const prepared = await prepare(line);
          if (!live()) return false;
          if (prepared.recorded) {
            const signal = o.onStart;
            o.onStart = (n, s) => signal(n, s === "typecast" ? "recorded" : s);
          }
          if (ac && prepared.buffer && ac.state === "running" && (!last || last.endAt != null)) {
            track(decodedPlay(ac, prepared.buffer, o, i, last?.endAt, gap, line));
            continue;
          }
          bytes = prepared.bytes;
        } catch (e) {
          if (!live()) return false;
          failed(e);
          if ((e as Error).message === "not_recorded") {
            // Let the previous recording end before revealing the missing caption.
            // A hole in the local library is per-line, not a failed session.
            if (last) await last.done;
            if (!live()) return false;
            const rest = gap - (performance.now() - lastEnd);
            if (rest > 0) await wait(rest);
            if (!live()) return false;
            o.onStart(i, "text");
            o.onLevel(0);
            last = undefined;
            lastEnd = 0;
            if (i + 1 < lines.length) await wait(Math.min(3200, Math.max(1100, stripMarkup(line.text).length * 90)));
            continue;
          }
          fallback = true;
        }
      }
      if (last) {
        await last.done;
        if (!live()) return false;
        const remaining = gap - (performance.now() - lastEnd);
        if (remaining > 0) await wait(remaining);
      }
      if (!live()) return false;
      if (bytes && !fallback) {
        try {
          const native = nativePlay(bytes, o, i);
          track(native);
          await native.ready; // 재생 종료 전에 다음 요청을 시작한다.
          continue;
        } catch (e) {
          if (!live()) return false;
          cache.delete(bodyOf(line));
          failed(e);
          fallback = true;
        }
      }
      if (
        !live() ||
        // Never switch narrators halfway through a sentence sequence.
        (activeIndex >= 0 && !deviceSequence) ||
        !o.browserFallback ||
        typeof SpeechSynthesisUtterance !== "function" ||
        !("speechSynthesis" in window)
      )
        return false;
      deviceSequence = true;
      track(browserPlay(line, o, stage, i));
    }
    await last?.done;
    return live();
  }
  const run: VoiceRun = {
    stop,
    done: play()
      .catch((e) => {
        if (live()) failed(e);
        return false;
      })
      .finally(stop),
  };
  current = run;
  return run;
}
