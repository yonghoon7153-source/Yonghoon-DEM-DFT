// 음성은 항상 같은 출처의 /api/tts. 재생기는 하나, 화면이 바뀌면 예약·합성·재생을 함께 취소한다.
import { createAudioContext } from "./media.ts";

const errors: Record<string, string> = {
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
type Status = { phase: "checking" | "ready" | "failed"; message: string };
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
    code === "ready"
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
  if (r.ok) return b?.ok === true && b?.voice === "하은" ? "ready" : "catalog";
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
        const r = await fetch("/api/tts", {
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
let serial = 0;
let current: { stop: () => void } | null = null;
let pending: AbortController | undefined;
const cache = new Map<string, ArrayBuffer>(); // 현재 탭에만, 12개 / 6 MiB 제한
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
export function stopVoice() {
  serial++;
  pending?.abort();
  pending = undefined;
  const before = current;
  current = null;
  before?.stop();
}
export function forgetVoice() {
  stopVoice();
  cache.clear();
}
export function stripMarkup(t: string) {
  return t
    .replace(/\[\[[^\]]*\]\]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}
export interface Playback {
  durationMs: number;
  source: "typecast" | "browser";
  done: Promise<void>;
  offsets: number[];
}
type VoiceOpts = { on: boolean; volume: number; browserFallback: boolean; bubbles?: string[] };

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
      .filter((t) => t > prev + 80 && t < (ideal + next) / 2 && Math.abs(t - ideal) < Math.min(680, ms * 0.16))
      .sort((a, b) => Math.abs(a - ideal) - Math.abs(b - ideal))[0];
    result.push(i === 0 ? 0 : Math.max(prev + 1, near ?? ideal));
    chars += sizes[i];
  }
  return result;
}
async function getAudio(body: string, c?: AbortController) {
  const r = await fetch("/api/tts", {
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
  return bytes;
}

function remember(key: string, bytes: ArrayBuffer) {
  cache.set(key, bytes);
  let n = 0;
  cache.forEach((b) => {
    n += b.byteLength;
  });
  for (const [id, b] of cache) {
    if (n <= 6 * 1024 * 1024 && cache.size <= 12) break;
    cache.delete(id);
    n -= b.byteLength;
  }
}
function decodedPlay(ac: AudioContext, buf: AudioBuffer, o: VoiceOpts, level: (v: number) => void): Playback {
  const source = ac.createBufferSource(),
    gain = ac.createGain();
  const data = buf.getChannelData(0),
    step = Math.max(1, Math.round(buf.sampleRate / 100));
  const rms: number[] = [];
  for (let i = 0; i < data.length; i += step) {
    let s = 0;
    const end = Math.min(data.length, i + step);
    for (let j = i; j < end; j++) s += data[j] ** 2;
    rms.push(Math.sqrt(s / (end - i)));
  }
  const durationMs = buf.duration * 1000;
  const offsets = bubbleStarts(o.bubbles || [], durationMs, rms);
  source.buffer = buf;
  gain.gain.value = Math.max(0, Math.min(1, o.volume));
  source.connect(gain);
  gain.connect(ac.destination);
  let frame = 0,
    ended = false,
    finish!: () => void;
  const done = new Promise<void>((r) => {
    finish = r;
  });
  const end = () => {
    if (ended) return;
    ended = true;
    cancelAnimationFrame(frame);
    source.disconnect();
    gain.disconnect();
    level(0);
    finish();
    if (current?.stop === stop) current = null;
  };
  const stop = () => {
    try {
      source.stop();
    } catch {
      /* 이미 종료 */
    }
    end();
  };
  const t = ac.currentTime;
  const tick = () => {
    if (ended) return;
    const i = Math.floor((ac.currentTime - t) * 100);
    level(Math.min(1, (rms[i] || 0) * 7));
    frame = requestAnimationFrame(tick);
  };
  source.onended = end;
  source.start();
  current = { stop };
  tick();
  return { source: "typecast", durationMs, offsets, done };
}

async function nativePlay(
  bytes: ArrayBuffer,
  o: VoiceOpts,
  level: (v: number) => void,
  ticket: number,
): Promise<Playback> {
  const url = URL.createObjectURL(
    new Blob([bytes], { type: new Uint8Array(bytes)[0] === 82 ? "audio/wav" : "audio/mpeg" }),
  );
  const audio = new Audio(url);
  audio.volume = o.volume;
  let finished = false,
    resolve!: () => void;
  const done = new Promise<void>((r) => {
    resolve = r;
  });
  const stop = () => {
    if (finished) return;
    finished = true;
    audio.pause();
    URL.revokeObjectURL(url);
    if (current?.stop === stop) current = null;
    level(0);
    resolve();
  };
  current = { stop };
  audio.onended = stop;
  audio.onerror = stop;
  try {
    await timed(Promise.resolve(audio.play()), 5000);
    if (ticket !== serial || finished) throw new Error("audio");
    level(0.35);
    const durationMs = (Number.isFinite(audio.duration) ? audio.duration : 2) * 1000;
    return { source: "typecast", durationMs, offsets: bubbleStarts(o.bubbles || [], durationMs), done };
  } catch (e) {
    stop();
    throw e;
  }
}

export async function speak(
  text: string,
  emotion: string,
  stage: number,
  o: VoiceOpts,
  onLevel: (v: number) => void,
): Promise<Playback | null> {
  if (!o.on || !unlocked || document.hidden || o.volume <= 0) return null;
  stopVoice();
  ++probeId;
  const ticket = serial,
    c = controller();
  pending = c;
  try {
    // StrictMode의 첫 효과가 즉시 정리되는 경우 유료 요청을 전송하지 않는다.
    await Promise.resolve();
    if (ticket !== serial) return null;
    const body = JSON.stringify({ text, emotion, stage });
    const hit = cache.get(body);
    const bytes = hit || (await timed(getAudio(body, c), 24500, c));
    if (ticket !== serial || document.hidden) return null;
    let result: Playback;
    const ac = ctx;
    if (ac && ac.state === "running" && ac.decodeAudioData) {
      const buf = await timed(
        new Promise<AudioBuffer>((res, rej) => ac.decodeAudioData(bytes.slice(0), res, rej)),
        5500,
      );
      if (ticket !== serial || document.hidden) return null;
      result = decodedPlay(ac, buf, o, onLevel);
    } else result = await nativePlay(bytes, o, onLevel, ticket);
    if (!hit) {
      remember(body, bytes);
      publish("ready");
    }
    return result;
  } catch (e) {
    if (ticket !== serial || document.hidden) return null;
    const err = e as Error;
    publish(err.name === "NotAllowedError" ? "gesture" : err.name === "EncodingError" ? "audio" : err.message);
  } finally {
    if (ticket === serial) pending = undefined;
  }
  if (!o.browserFallback || typeof SpeechSynthesisUtterance !== "function" || !("speechSynthesis" in window))
    return null;
  try {
    const plain = stripMarkup(text);
    const u = new SpeechSynthesisUtterance(plain);
    u.lang = "ko-KR";
    u.voice = speechSynthesis.getVoices().find((v) => v.lang.startsWith("ko")) || null;
    u.volume = o.volume;
    u.rate = 0.97 + 0.03 * stage;
    const durationMs = Math.max(1200, plain.length * 150);
    let settled = false,
      resolve!: () => void;
    const done = new Promise<void>((r) => {
      resolve = r;
    });
    const end = () => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      onLevel(0);
      resolve();
      if (current?.stop === stop) current = null;
    };
    const stop = () => {
      end();
      speechSynthesis.cancel();
    };
    const timer = window.setTimeout(stop, durationMs * 2 + 3000);
    current = { stop };
    u.onstart = () => {
      if (!settled) onLevel(0.35);
    };
    u.onboundary = () => {
      if (!settled) onLevel(0.5);
    };
    u.onend = u.onerror = end;
    speechSynthesis.speak(u);
    return { source: "browser", durationMs, offsets: bubbleStarts(o.bubbles || [], durationMs), done };
  } catch {
    stopVoice();
    return null;
  }
}
