import { createContext, useContext, useEffect, useId, useLayoutEffect, useRef, useState } from "react";
import { observeTouch, restAttention } from "../mascot/posture.ts";
import { speechFrame } from "../mascot/speechFrame.ts";
import mouthStrip from "../mascot/speech-strip.png";
import entry384 from "../mascot/rig/registered/entry-384.png";
import entry576 from "../mascot/rig/registered/entry-576.png";
import { posterPaths, type Outfit } from "../lib/mascotKeys.ts";
import { isSmile, smileHold, smileReturn } from "../mascot/smile.ts";
import type { Emotion } from "../lib/types.ts";

// Scoped to the current app view tree. Neither storage nor other overlays
// can supply a manual override. A reload starts directly in the assigned look.
export const WardrobeHandoff = createContext<{current: Outfit | undefined} | null>(null);

export interface MascotProps {
  emotion: Emotion;
  nextEmotion?: Emotion;
  outfit: Outfit;
  talking?: boolean;
  /** 코치 재생 음량. 발표자의 마이크는 listenLevel에만 전달한다. */
  voiceLevel?: { readonly current: number; readonly round?: number; readonly aperture?: number };
  listenLevel?: number;
  presenting?: boolean;
  afterLine?: boolean;
  size?: number;
  reduced?: boolean;
  dim?: boolean;
  intensity?: number;
  entryFront?: boolean;
  immediateOutfit?: boolean;
}

// Keep the neutral front drawing during the whole cold start, including any
// subtitle changes. The canvas is only unveiled after the first complete draw.
const previews = import.meta.glob<string>("../mascot/rig/registered/*-{384,576}.png", { eager: true, import: "default" });
const cover = (outfit: Outfit, px: 384 | 576) => outfit === "labcoat"
  ? px === 384 ? entry384 : entry576
  : previews["../mascot/rig/registered/" + outfit + "-" + px + ".png"];

// A device without WebGL must use the *same* cut and registered expression.
// Vite fingerprints each URL. Only the expression that is actually shown is fetched.
const stills = import.meta.glob<string>("../mascot/rig/rests/*.webp", { eager:true, import:"default" });
function alignedStill(k:Outfit, emotion:Emotion) {
  const plate = emotion === "idle" ? cover(k,384) : stills["../mascot/rig/rests/"+k+"-"+emotion+".webp"];
  return [plate,cover(k,384), ...posterPaths(k,emotion)].filter(Boolean);
}

function OpeningPortrait({outfit, onMissing, voiceLevel, afterLine, emotion}: Pick<MascotProps,"outfit"|"voiceLevel"|"afterLine"> & {emotion?:Emotion} & {onMissing: () => void}) {
  const slot = useRef<HTMLSpanElement>(null);
  useLayoutEffect(() => {
    const img = new Image();
    img.alt = "";
    img.dataset.art = "front";
    img.draggable = false;
    // Both assets are lossless captures of the registered renderer at t=0.
    // Match its output sampling so the next visible frame keeps the same ink.
    const pixels = (slot.current?.clientWidth || 0) * Math.max(window.devicePixelRatio || 1, 2);
    const large = pixels > 449;
    img.onload = () => slot.current?.replaceChildren(img);
    let backup = 0;
    img.onerror = () => {
      if (++backup === 1) img.src = cover(outfit, large ? 384 : 576);
      else if (backup === 2) img.src = stills["../mascot/rig/rests/"+outfit+"-listening.webp"];
      else onMissing();
    };
    img.setAttribute("fetchpriority", "high");
    img.src = emotion && emotion !== "idle" ? alignedStill(outfit, emotion)[0] : cover(outfit, large ? 576 : 384);
    if (img.complete && img.naturalWidth) slot.current?.replaceChildren(img);
    return () => { img.onload = img.onerror = null; };
  }, [outfit, emotion]);
  // A cold, lost or unavailable GPU must not freeze an audible sentence.
  // Override only the registered mouth, leaving the chosen garment intact.
  const lips = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => {
    const c = lips.current;
    const g = c?.getContext("2d");
    if (!g || !c) return;
    const strip = new Image();
    let raf = 0, last = -1;
    const draw = () => {
      const tile = speechFrame(voiceLevel, afterLine);
      if (last !== tile) {
        g.drawImage(strip, tile % 10 * 36, Math.floor(tile / 10) * 30, 36, 26, 0, 0, 36, 26);
        last = tile;
      }
      if (!afterLine) raf = requestAnimationFrame(draw);
    };
    strip.onload = draw;
    strip.src = mouthStrip;
    return () => { strip.onload = null; cancelAnimationFrame(raf); };
  }, [voiceLevel, afterLine]);
  return <>
    <span ref={slot} className="mascot-poster" aria-hidden="true" />
    {(voiceLevel || afterLine) && <canvas ref={lips} width={36} height={26} aria-hidden="true"
      style={{position:"absolute",left:"46.09375%",top:"45.833333%",width:"9.375%",height:"6.770833%"}} />}
  </>;
}

function Poster({ outfit, emotion, nextEmotion, freeze }: Pick<MascotProps, "outfit" | "emotion" | "nextEmotion"> & {
  freeze: { current: HTMLDivElement | null };
}) {
  const slot = useRef<HTMLSpanElement>(null);
  const warm = useRef<{ path: string; image: HTMLImageElement } | null>(null);
  const [missing, setMissing] = useState(false);
  useLayoutEffect(() => {
    // 움직임을 끄는 순간 마지막 프레임을 멈춰 둔다. 새 컷을 받는 중에도 얼굴이 사라지지 않는다.
    const canvas = freeze.current?.querySelector("canvas");
    if (!canvas || !slot.current) return;
    const still = new Image();
    still.alt = "";
    still.dataset.renderer = canvas.dataset.renderer;
    still.src = canvas.toDataURL();
    slot.current.replaceChildren(still);
  }, [freeze]);
  useLayoutEffect(() => {
    let stale = false;
    // 화면을 먼저 비우지 않는다. 다 읽은 새 그림만 한 번에 교체하고, 늦은 이전 응답은 버린다.
    void (async () => {
      for (const path of alignedStill(outfit, emotion)) {
        if (stale) return;
        const staged = warm.current?.path === path ? warm.current.image : null;
        const img = staged ?? new Image();
        img.alt = "";
        img.draggable = false;
        if (!staged) img.src = path;
        try {
          if (!img.complete || !img.naturalWidth) {
            if (typeof img.decode === "function") await img.decode();
            else if (img.complete) continue;
            else await new Promise<void>((resolve, reject) => {
              img.onload = () => resolve();
              img.onerror = () => reject();
            });
          }
        } catch {
          continue;
        }
        if (!stale) {
          slot.current?.replaceChildren(img);
          setMissing(false);
        }
        return;
      }
      if (!stale) {
        slot.current?.replaceChildren();
        setMissing(true);
      }
    })();
    return () => { stale = true; };
  }, [outfit, emotion]);
  // 애니메이션을 끈 경우에도 다음 표정의 디코딩을 기다리느라 자막만 먼저 바뀌지 않도록 한다.
  useEffect(() => {
    warm.current = null;
    if (!nextEmotion || nextEmotion === emotion) return;
    const path = alignedStill(outfit, nextEmotion)[0];
    const image = new Image();
    image.src = path;
    warm.current = { path, image };
    if (typeof image.decode === "function") void image.decode().catch(() => {});
  }, [outfit, emotion, nextEmotion]);
  return <>
    <span ref={slot} className="mascot-poster" aria-hidden="true" />
    {missing && <Placeholder emotion={emotion} />}
  </>;
}

export default function Mascot({
  emotion: requested, nextEmotion, outfit, entryFront = false, immediateOutfit = false, talking = false, voiceLevel, listenLevel, presenting, afterLine, size = 132, reduced, dim, intensity = 1,
}: MascotProps) {
  const host = useRef<HTMLDivElement>(null);
  const attention = useRef(restAttention());
  const responsive = (immediateOutfit || presenting) && !reduced;
  useLayoutEffect(() => {
    const surface = host.current?.parentElement;
    if (!responsive || !surface) return;
    attention.current = restAttention();
    return observeTouch(surface,attention.current);
  }, [responsive]);
  const handoff = useContext(WardrobeHandoff);
  const [seed] = useState(() => immediateOutfit || reduced || presenting || typeof WebGL2RenderingContext === "undefined"
    ? undefined : handoff?.current);
  const from = useRef(seed);
  const [settled, setSettled] = useState(false);
  useLayoutEffect(() => {
    if (handoff) handoff.current = outfit;
  }, [handoff, outfit]);
  const paintStill = useRef<((look: Pick<MascotProps, "outfit" | "emotion" | "afterLine">) => void) | null>(null);
  const [ready, setReady] = useState(false);
  const [missingArt, setMissingArt] = useState<Outfit>();
  const [failed, setFailed] = useState(false);
  // A still has no motion clock. Respect reduced motion with a single
  // return to the previous image, and cancel it when a new cue arrives.
  const prior = useRef<Emotion>("idle");
  const [expired, setExpired] = useState<Emotion | null>(null);
  const cue = afterLine ? "idle" : requested;
  const staticFace = failed || (reduced && ready);
  const emotion = staticFace && expired === cue ? prior.current : cue;
  useLayoutEffect(() => {
    setExpired(null);
    if (!isSmile(cue)) prior.current = cue;
    else if (staticFace) {
      const timer = window.setTimeout(() => setExpired(cue), 1000 * (smileHold + smileReturn / 2));
      return () => window.clearTimeout(timer);
    }
  }, [cue, staticFace]);
  const state = useRef({ emotion, outfit, talking, voiceLevel, listenLevel, presenting, afterLine, intensity });

  useLayoutEffect(() => {
    state.current = { emotion, outfit, talking, voiceLevel, listenLevel, presenting, afterLine, intensity };
  }, [emotion, outfit, talking, voiceLevel, listenLevel, presenting, afterLine, intensity]);

  useLayoutEffect(() => {
    if (reduced) paintStill.current?.({ outfit, emotion, afterLine });
  }, [reduced, outfit, emotion, afterLine]);

  useEffect(() => {
    setFailed(false);
    const slot = host.current;
    setReady(false);
    if (!slot || typeof AbortController !== "function") {
      setSettled(true);
      return;
    }
    const controller = new AbortController();
    const signal = controller.signal;
    const abort = () => { paintStill.current = null; controller.abort(); };
    const read = () => {
      const { voiceLevel: track, ...pose } = state.current;
      const level = track?.current ?? 0;
      return { ...pose, attention: responsive ? attention.current : undefined, entryFront, level, round: track?.round, aperture: track?.aperture,
        voiceDriven: !!track, talking: track ? level > 0.045 : pose.talking };
    };
    const reveal = (ok: boolean) => {
      if (signal.aborted) return;
      from.current = undefined;
      setSettled(true);
      setFailed(!ok);
      setReady(ok);
    };
    const start = () => {
      if (signal.aborted) return;
      void import("../mascot/animate.ts")
        .then(async ({ mount, still }) => {
          if (signal.aborted) return;
          if (!reduced) return mount(slot, read, signal, reveal, from.current, immediateOutfit);
          const paint = await still(slot, signal);
          if (signal.aborted) return;
          if (!paint) { reveal(false); return; }
          paintStill.current = paint;
          paint(state.current);
          reveal(true);
        })
        .catch(() => reveal(false));
    };
    if (typeof IntersectionObserver === "undefined") {
      start();
      return abort;
    }
    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) {
        observer.disconnect();
        start();
      }
    });
    observer.observe(slot);
    return () => {
      observer.disconnect();
      abort();
    };
  }, [reduced, entryFront, immediateOutfit, responsive, entryFront && outfit==="labcoat"]);

  return (
    <div className={"mascot" + (dim ? " dim" : "")} style={{ width: size, pointerEvents: responsive ? "auto" : undefined, touchAction: responsive ? (presenting ? "pinch-zoom" : "pan-y pinch-zoom") : undefined, cursor: responsive ? "grab" : undefined }} data-wardrobe={outfit}
      role="img" aria-label={"용순이, " + LABEL[emotion]}>
      {!ready && (missingArt === outfit ?
        <Poster outfit={outfit} emotion={emotion} nextEmotion={nextEmotion} freeze={host} /> :
        <OpeningPortrait emotion={failed && !afterLine && (!voiceLevel || reduced) ? emotion : undefined}
          afterLine={afterLine} voiceLevel={reduced ? undefined : voiceLevel} outfit={!reduced && !settled && seed ? seed : outfit} onMissing={() => setMissingArt(outfit)} />)}
      <div className="mascot-rig" style={{ visibility: ready ? "visible" : "hidden" }} ref={host} aria-hidden="true" />
    </div>
  );
}

export const LABEL: Record<Emotion, string> = {
  idle: "기본",
  listening: "듣는 중",
  nod: "끄덕",
  proud: "뿌듯함",
  praise: "활짝 칭찬",
  cheer: "환호",
  thinking: "생각 중",
  worried: "걱정",
  surprised: "놀람",
  question: "질문",
  professor: "진지한 심사",
  encourage: "격려",
  sleepy: "졸림",
  shy: "수줍은 미소",
  affectionate: "다정한 미소",
  sulky: "장난스러운 표정",
};

/** 정적 파일도 불러오지 못했을 때만 쓰는 내장 대체 그림 */
function Placeholder({ emotion }: { emotion: Emotion }) {
  const id = useId();
  const INK = "#2a2340";
  const happy = emotion === "proud" || emotion === "praise" || emotion === "cheer" || emotion === "encourage";
  const eyes = (() => {
    if (emotion === "sleepy") return <path d="M42 63 q7 5 14 0 M64 63 q7 5 14 0" stroke={INK} strokeWidth="2.8" fill="none" strokeLinecap="round" />;
    if (happy) return <path d="M42 65 q7 -8 14 0 M64 65 q7 -8 14 0" stroke={INK} strokeWidth="2.8" fill="none" strokeLinecap="round" />;
    const ry = emotion === "surprised" ? 7 : 6;
    return (
      <g>
        {[49, 71].map((cx) => (
          <g key={cx}>
            <ellipse cx={cx} cy="63" rx="5" ry={ry} fill={"url(#" + id + "-iris)"} />
            <circle cx={cx - 1.6} cy={63 - ry / 2.4} r="1.8" fill="#fff" />
            <circle cx={cx + 1.8} cy={63 + ry / 3} r="0.9" fill="#fff" opacity="0.8" />
          </g>
        ))}
      </g>
    );
  })();
  const mouth = (() => {
    switch (emotion) {
      case "praise":
      case "cheer":
      case "encourage":
        return <path d="M52 77 q8 9 16 0 z" fill="#d6456f" stroke="#b4234f" strokeWidth="1.2" strokeLinejoin="round" />;
      case "worried":
        return <path d="M54 81 q6 -4 12 0" stroke={INK} strokeWidth="2.3" fill="none" strokeLinecap="round" />;
      case "surprised":
        return <ellipse cx="60" cy="81" rx="3.4" ry="4.2" fill="#b4234f" />;
      case "professor":
      case "question":
        return <path d="M55 80 h10" stroke={INK} strokeWidth="2.3" strokeLinecap="round" />;
      case "sleepy":
        return <path d="M56 80 q4 3 8 0" stroke={INK} strokeWidth="2" fill="none" />;
      default:
        return <path d="M54 78 q6 5 12 0" stroke={INK} strokeWidth="2.3" fill="none" strokeLinecap="round" />;
    }
  })();
  const brows =
    emotion === "worried" ? (
      <path d="M41 52 l12 -3 M79 52 l-12 -3" stroke="#4a3426" strokeWidth="2.2" strokeLinecap="round" />
    ) : emotion === "professor" ? (
      <path d="M41 50 l12 3 M79 50 l-12 3" stroke="#4a3426" strokeWidth="2.2" strokeLinecap="round" />
    ) : (
      <path d="M42 51 q6 -3 12 0 M66 51 q6 -3 12 0" stroke="#4a3426" strokeWidth="1.8" fill="none" strokeLinecap="round" opacity="0.8" />
    );
  return (
    <svg viewBox="0 0 120 120" width="100%" height="100%" aria-hidden="true">
      <defs>
        <linearGradient id={id + "-hair"} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#363446" />
          <stop offset="1" stopColor="#1f1c2c" />
        </linearGradient>
        <linearGradient id={id + "-coat"} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#ffffff" />
          <stop offset="1" stopColor="#dcebf5" />
        </linearGradient>
        <radialGradient id={id + "-skin"} cx="0.45" cy="0.4" r="0.7">
          <stop offset="0" stopColor="#fff1e6" />
          <stop offset="1" stopColor="#f6d5c0" />
        </radialGradient>
        <linearGradient id={id + "-iris"} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#a56537" />
          <stop offset="1" stopColor="#301c20" />
        </linearGradient>
      </defs>
      {/* 포니테일 */}
      <path d="M84 30 q26 6 22 40 q-2 14 -10 22 q2 -22 -8 -34 q-6 -10 -4 -28 z" fill={"url(#" + id + "-hair)"} />
      {/* 가운 */}
      <path d="M18 120 q2 -24 42 -27 q40 3 42 27 z" fill={"url(#" + id + "-coat)"} stroke="#b9cde0" strokeWidth="1" />
      <path d="M48 94 l12 16 l12 -16" fill="#2f4a8a" />
      <path d="M48 94 l-7 26 M72 94 l7 26" stroke="#b9cde0" strokeWidth="1.4" />
      <rect x="76" y="104" width="12" height="9" rx="2" fill="#ff7aa2" opacity="0.9" />
      {/* 목 · 얼굴 */}
      <rect x="54" y="84" width="12" height="10" rx="4" fill="#f0c7ae" />
      <ellipse cx="60" cy="62" rx="29" ry="28" fill={"url(#" + id + "-skin)"} />
      {/* 앞머리 */}
      <path d="M30 62 q-2 -36 30 -37 q32 1 30 37 q-4 -12 -12 -17 q-2 6 -10 9 q2 -6 0 -11 q-8 10 -22 12 q6 -5 6 -11 q-10 6 -16 18 z" fill={"url(#" + id + "-hair)"} />
      <path d="M44 32 q10 -6 22 -3" stroke="#6a607c" strokeWidth="2" fill="none" strokeLinecap="round" opacity="0.6" />
      {brows}
      {eyes}
      <g fill="#ff9fb8" opacity={happy ? 0.75 : 0.4}>
        <ellipse cx="40" cy="73" rx="5.5" ry="3" />
        <ellipse cx="80" cy="73" rx="5.5" ry="3" />
      </g>
      {mouth}
      {emotion === "question" && <text x="94" y="30" fontSize="20" fill="#ff7aa2" fontWeight="800">?</text>}
      {emotion === "thinking" && (
        <g fill="#dcebf5">
          <circle cx="96" cy="30" r="5" />
          <circle cx="104" cy="20" r="3" />
        </g>
      )}
      {emotion === "sleepy" && <text x="90" y="32" fontSize="14" fill="#dcebf5">z</text>}
      {emotion === "professor" && (
        <g fill="none" stroke={INK} strokeWidth="1.6">
          <rect x="40" y="56" width="17" height="13" rx="4" />
          <rect x="63" y="56" width="17" height="13" rx="4" />
          <path d="M57 61 h6" />
        </g>
      )}
    </svg>
  );
}
