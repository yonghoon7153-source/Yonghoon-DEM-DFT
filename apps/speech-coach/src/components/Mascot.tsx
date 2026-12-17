// 용순이 무배경 컷아웃 오버레이 — 숨쉬기 · 흔들림 · 깜빡임 · 표정 크로스페이드 · 팝 · 말하기 · 목소리 반응.
// 규칙 = docs/06_mascot_overlay.md. 그림은 public/mascot/<표정>.png (뮤즈가 준다) · 없으면 SVG 자리표시.

import { assetKeys } from "../lib/mascotKeys.ts";
import { useEffect, useRef, useState } from "react";
import type { Emotion } from "../lib/types.ts";

const POP: Emotion[] = ["praise", "cheer", "surprised", "question"];
const missing = new Set<string>();
const present = new Set<string>();

function probe(src: string): Promise<boolean> {
  if (missing.has(src)) return Promise.resolve(false);
  if (present.has(src)) return Promise.resolve(true);
  return new Promise((res) => {
    const img = new Image();
    img.onload = () => (present.add(src), res(true));
    img.onerror = () => (missing.add(src), res(false));
    img.src = src;
  });
}

export interface MascotProps {
  emotion: Emotion;
  talking?: boolean;
  level?: number; // 0–1 목소리 크기 (듣는 중 끄덕임)
  size?: number; // px
  reduced?: boolean;
  dim?: boolean; // 겹칠 때 0.35
  intensity?: number; // 라이브 0.5
}

export default function Mascot({ emotion, talking, level = 0, size = 132, reduced, dim, intensity = 1 }: MascotProps) {
  const [shown, setShown] = useState<{ e: Emotion; png: boolean; file?: string }>({ e: emotion, png: false });
  const [prev, setPrev] = useState<{ e: Emotion; png: boolean; file?: string } | null>(null);
  const [blink, setBlink] = useState(false);
  const [hasBlink, setHasBlink] = useState(false);
  const [pop, setPop] = useState(0);
  const lv = useRef(0);
  const [nod, setNod] = useState(0);

  useEffect(() => {
    let live = true;
    // 그림 후보를 차례로 (v4 키 → 외부 별칭 → idle) · 다 없으면 SVG 자리표시
    (async () => {
      for (const k of assetKeys(emotion)) if (await probe(`mascot/${k}.png`)) return k;
      return null;
    })().then((file) => {
      if (!live) return;
      const ok = file !== null;
      setPrev(shown);
      setShown({ e: emotion, png: ok, file: file ?? undefined });
      if (POP.includes(emotion) && !reduced) setPop((p) => p + 1);
      setTimeout(() => live && setPrev(null), 200);
    });
    probe(`mascot/${emotion}_blink.png`).then((ok) => live && setHasBlink(ok));
    return () => {
      live = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [emotion]);

  useEffect(() => {
    if (reduced) return;
    let t: number;
    const loop = () => {
      t = window.setTimeout(() => {
        setBlink(true);
        setTimeout(() => setBlink(false), 110);
        loop();
      }, 2500 + Math.random() * 3500);
    };
    loop();
    return () => clearTimeout(t);
  }, [reduced]);

  useEffect(() => {
    lv.current = lv.current * 0.8 + level * 0.2;
    if (!reduced) setNod(Math.round(lv.current * 4 * intensity * 10) / 10);
  }, [level, reduced, intensity]);

  const layer = (s: { e: Emotion; png: boolean; file?: string }, fading: boolean) => (
    <div className={`mascot-layer${fading ? " fade-out" : " fade-in"}`} key={`${s.e}-${fading}`}>
      {s.png ? (
        <img
          src={blink && hasBlink && !fading ? `mascot/${s.e}_blink.png` : `mascot/${s.file ?? s.e}.png`}
          alt=""
          draggable={false}
        />
      ) : (
        <Placeholder emotion={s.e} blink={blink && !fading} talking={!!talking} />
      )}
    </div>
  );

  return (
    <div
      className={`mascot${reduced ? " reduced" : ""}${talking && !reduced ? " talking" : ""}${dim ? " dim" : ""}`}
      style={{ width: size, height: size, ["--int" as string]: String(intensity) }}
      role="img"
      aria-label={`용순이 표정: ${LABEL[emotion]}`}
    >
      <div className="mascot-body" style={{ transform: `translateY(${nod}px)` }}>
        <div className="mascot-pop" key={pop}>
          {prev && layer(prev, true)}
          {layer(shown, false)}
        </div>
      </div>
    </div>
  );
}

export const LABEL: Record<Emotion, string> = {
  idle: "기본",
  listening: "듣는 중",
  nod: "끄덕",
  praise: "칭찬",
  cheer: "응원",
  thinking: "생각 중",
  worried: "걱정",
  surprised: "놀람",
  question: "질문",
  professor: "교수님 모드",
  encourage: "격려",
  sleepy: "졸림",
  shy: "수줍은 미소",
  affectionate: "다정한 미소",
  sulky: "장난스러운 표정",
};

/** 그림이 오기 전 자리표시 — 흰 가운 · 포니테일 · 표정만 바뀐다 (그라데이션·하이라이트로 일러스트처럼 · PNG 가 오면 그게 주인공) */
function Placeholder({ emotion, blink, talking }: { emotion: Emotion; blink: boolean; talking: boolean }) {
  const INK = "#2a2340";
  const happy = emotion === "praise" || emotion === "cheer" || emotion === "encourage";
  const eyes = (() => {
    if (blink || emotion === "sleepy") return <path d="M42 63 q7 5 14 0 M64 63 q7 5 14 0" stroke={INK} strokeWidth="2.8" fill="none" strokeLinecap="round" />;
    if (happy) return <path d="M42 65 q7 -8 14 0 M64 65 q7 -8 14 0" stroke={INK} strokeWidth="2.8" fill="none" strokeLinecap="round" />;
    const ry = emotion === "surprised" ? 7 : 6;
    return (
      <g>
        {[49, 71].map((cx) => (
          <g key={cx}>
            <ellipse cx={cx} cy="63" rx="5" ry={ry} fill="url(#ys-iris)" />
            <circle cx={cx - 1.6} cy={63 - ry / 2.4} r="1.8" fill="#fff" />
            <circle cx={cx + 1.8} cy={63 + ry / 3} r="0.9" fill="#fff" opacity="0.8" />
          </g>
        ))}
      </g>
    );
  })();
  const mouth = (() => {
    if (talking) return <ellipse cx="60" cy="80" rx="4.2" ry="3.6" fill="#b4234f" />;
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
        <linearGradient id="ys-hair" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#5b4030" />
          <stop offset="1" stopColor="#36241a" />
        </linearGradient>
        <linearGradient id="ys-coat" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#ffffff" />
          <stop offset="1" stopColor="#dcebf5" />
        </linearGradient>
        <radialGradient id="ys-skin" cx="0.45" cy="0.4" r="0.7">
          <stop offset="0" stopColor="#fff1e6" />
          <stop offset="1" stopColor="#f6d5c0" />
        </radialGradient>
        <linearGradient id="ys-iris" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#2f4a8a" />
          <stop offset="1" stopColor="#1a2550" />
        </linearGradient>
      </defs>
      {/* 포니테일 */}
      <path d="M84 30 q26 6 22 40 q-2 14 -10 22 q2 -22 -8 -34 q-6 -10 -4 -28 z" fill="url(#ys-hair)" />
      {/* 가운 */}
      <path d="M18 120 q2 -24 42 -27 q40 3 42 27 z" fill="url(#ys-coat)" stroke="#b9cde0" strokeWidth="1" />
      <path d="M48 94 l12 16 l12 -16" fill="#2f4a8a" />
      <path d="M48 94 l-7 26 M72 94 l7 26" stroke="#b9cde0" strokeWidth="1.4" />
      <rect x="76" y="104" width="12" height="9" rx="2" fill="#ff7aa2" opacity="0.9" />
      {/* 목 · 얼굴 */}
      <rect x="54" y="84" width="12" height="10" rx="4" fill="#f0c7ae" />
      <ellipse cx="60" cy="62" rx="29" ry="28" fill="url(#ys-skin)" />
      {/* 앞머리 */}
      <path d="M30 62 q-2 -36 30 -37 q32 1 30 37 q-4 -12 -12 -17 q-2 6 -10 9 q2 -6 0 -11 q-8 10 -22 12 q6 -5 6 -11 q-10 6 -16 18 z" fill="url(#ys-hair)" />
      <path d="M44 32 q10 -6 22 -3" stroke="#8a6a55" strokeWidth="2" fill="none" strokeLinecap="round" opacity="0.6" />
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
