// 용순이 목소리 재생 — 다리 서버(/api/voice · Typecast 기본 '하은') → 실패하면 브라우저 기본 음성 → 그것도 없으면 글만.
// 모바일 자동재생 정책: 첫 터치(unlockAudio)에서 오디오를 연다. 그 전엔 소리를 내지 않는다.
// 녹음 중 규칙: 연습(라이브) 중에는 말하지 않는다 — 마이크에 섞여 속도·군말 측정이 오염된다. 넛지는 글로만.
// 못 하는 것: 음성 길이에 맞춘 낱말 단위 싱크 (말풍선 단위로 글자 수 비례 배분만).

import { createAudioContext } from "./media.ts";
import { bridgeBase, hasBridge } from "./deployment.ts";

export interface VoiceOpts {
  on: boolean;
  volume: number; // 0–1
  browserFallback: boolean;
  bridgeUrl: string;
}

let ctx: AudioContext | null = null;
let unlocked = false;
let current: { stop: () => void } | null = null;
let pending: AbortController | null = null;
const urlCache = new Map<string, string>(); // 같은 대사 = 같은 소리 (세션 동안) · 다리 서버는 디스크 해시 캐시
let blockedReason: string | null = null; // 다리 서버 음성이 안 되는 이유 (한 번 실패하면 이번 세션은 대체로)

export function unlockAudio(): void {
  if (unlocked) return;
  try {
    ctx = ctx ?? createAudioContext();
    if (!ctx) {
      unlocked = typeof SpeechSynthesisUtterance === "function";
      return;
    }
    void ctx.resume().catch(() => {});
    const b = ctx.createBuffer(1, 1, 22050);
    const s = ctx.createBufferSource();
    s.buffer = b;
    s.connect(ctx.destination);
    s.start(0);
    if ("speechSynthesis" in window) speechSynthesis.getVoices();
    unlocked = true;
  } catch {
    /* 오디오 없음 */
  }
}
export const audioUnlocked = () => unlocked;
export const voiceBlockedReason = () => blockedReason;

export function stripMarkup(t: string): string {
  return t.replace(/\[\[[^\]]*\]\]/g, " ").replace(/\s+/g, " ").trim();
}

export function stopVoice(): void {
  pending?.abort();
  pending = null;
  current?.stop();
  current = null;
}

export interface Playback {
  durationMs: number;
  source: "typecast" | "browser";
  done: Promise<void>;
}

/** 말하기. 소리를 못 내면 null (글만). onLevel 은 0–1 (말하는 동안 입·끄덕임) */
export async function speak(text: string, emotion: string, stage: number, o: VoiceOpts, onLevel: (l: number) => void): Promise<Playback | null> {
  if (!o.on || !unlocked) return null;
  stopVoice();
  if (!blockedReason && hasBridge(o.bridgeUrl) && typeof AbortController === "function") {
    const request = (pending = new AbortController());
    try {
      return await playBridge(text, emotion, stage, o, onLevel, request.signal);
    } catch (e) {
      if (request.signal.aborted) return null; // 화면 이탈 후 브라우저 대체 음성도 금지
      blockedReason = (e as Error).message;
    } finally {
      if (pending === request) pending = null;
    }
  }
  if (!o.browserFallback || typeof SpeechSynthesisUtterance !== "function") return null;
  try { return playBrowser(stripMarkup(text), stage, o, onLevel); } catch { return null; }
}

async function playBridge(text: string, emotion: string, stage: number, o: VoiceOpts, onLevel: (l: number) => void, signal: AbortSignal): Promise<Playback> {
  const key = `${emotion}|${stage}|${text}`;
  let url = urlCache.get(key);
  if (!url) {
    const r = await fetch(`${bridgeBase(o.bridgeUrl)}/api/voice`, {
      signal,
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ text, emotion, stage }),
    });
    if (!r.ok || !(r.headers.get("content-type") ?? "").startsWith("audio/")) throw new Error(`음성 서버 ${r.status}`);
    url = URL.createObjectURL(await r.blob());
    urlCache.set(key, url);
  }
  if (signal.aborted) throw new DOMException("Cancelled", "AbortError");
  const a = new Audio(url);
  a.volume = Math.max(0, Math.min(1, o.volume));
  let raf = 0;
  let analyser: AnalyserNode | null = null;
  try {
    if (ctx) {
      const src = ctx.createMediaElementSource(a);
      analyser = ctx.createAnalyser();
      analyser.fftSize = 512;
      src.connect(analyser);
      analyser.connect(ctx.destination);
    }
  } catch {
    analyser = null;
  }
  await new Promise<void>((res, rej) => {
    signal.addEventListener("abort", () => rej(signal.reason), { once: true });
    a.onloadedmetadata = () => res();
    a.onerror = () => rej(new Error("재생 실패"));
  });
  if (signal.aborted) throw new DOMException("Cancelled", "AbortError");
  const buf = new Float32Array(512);
  const tick = () => {
    if (analyser) {
      analyser.getFloatTimeDomainData(buf);
      let s = 0;
      for (const x of buf) s += x * x;
      onLevel(Math.min(1, Math.sqrt(s / buf.length) * 6));
    } else onLevel(0.5);
    raf = requestAnimationFrame(tick);
  };
  const done = new Promise<void>((res) => {
    const end = () => {
      cancelAnimationFrame(raf);
      onLevel(0);
      res();
    };
    a.onended = end;
    current = {
      stop: () => {
        a.pause();
        end();
      },
    };
  });
  await a.play();
  if (signal.aborted) throw new DOMException("Cancelled", "AbortError");
  tick();
  return { durationMs: (a.duration || 2) * 1000, source: "typecast", done };
}

function playBrowser(text: string, stage: number, o: VoiceOpts, onLevel: (l: number) => void): Playback | null {
  if (!("speechSynthesis" in window) || !text) return null;
  const u = new SpeechSynthesisUtterance(text);
  u.lang = "ko-KR";
  const v = speechSynthesis.getVoices().find((x) => x.lang.startsWith("ko"));
  if (v) u.voice = v;
  u.rate = 0.97 + 0.03 * stage;
  u.volume = o.volume;
  let iv = 0;
  const done = new Promise<void>((res) => {
    const end = () => {
      clearInterval(iv);
      onLevel(0);
      res();
    };
    u.onend = end;
    u.onerror = end;
    current = {
      stop: () => {
        speechSynthesis.cancel();
        end();
      },
    };
  });
  speechSynthesis.speak(u);
  iv = window.setInterval(() => onLevel(0.3 + Math.random() * 0.5), 120); // 기본 음성은 소리 크기를 못 읽는다 → 흉내
  return { durationMs: Math.max(1200, text.length * 140), source: "browser", done };
}
