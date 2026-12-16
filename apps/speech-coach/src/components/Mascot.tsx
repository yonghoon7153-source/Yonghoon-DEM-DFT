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
};

/** 그림이 오기 전 자리표시 — 흰 가운 · 포니테일 · 표정만 바뀐다 */
function Placeholder({ emotion, blink, talking }: { emotion: Emotion; blink: boolean; talking: boolean }) {
  const eyes = (() => {
    if (blink || emotion === "sleepy") return <path d="M44 58 q6 4 12 0 M64 58 q6 4 12 0" stroke="#1f2937" strokeWidth="2.6" fill="none" strokeLinecap="round" />;
    if (emotion === "praise" || emotion === "cheer") return <path d="M44 60 q6 -7 12 0 M64 60 q6 -7 12 0" stroke="#1f2937" strokeWidth="2.6" fill="none" strokeLinecap="round" />;
    const r = emotion === "surprised" ? 4.6 : 3.6;
    return (
      <g fill="#1f2937">
        <circle cx="50" cy="58" r={r} />
        <circle cx="70" cy="58" r={r} />
      </g>
    );
  })();
  const mouth = (() => {
    if (talking) return <ellipse cx="60" cy="75" rx="4.5" ry="3.4" fill="#9f1239" />;
    switch (emotion) {
      case "praise":
      case "cheer":
      case "encourage":
        return <path d="M51 72 q9 9 18 0" stroke="#9f1239" strokeWidth="2.6" fill="#fda4af" strokeLinecap="round" />;
      case "worried":
        return <path d="M53 77 q7 -5 14 0" stroke="#1f2937" strokeWidth="2.4" fill="none" strokeLinecap="round" />;
      case "surprised":
        return <ellipse cx="60" cy="76" rx="3.6" ry="4.4" fill="#9f1239" />;
      case "professor":
      case "question":
        return <path d="M54 75 h12" stroke="#1f2937" strokeWidth="2.4" strokeLinecap="round" />;
      case "sleepy":
        return <path d="M55 75 q5 3 10 0" stroke="#1f2937" strokeWidth="2.2" fill="none" />;
      default:
        return <path d="M53 73 q7 5 14 0" stroke="#1f2937" strokeWidth="2.4" fill="none" strokeLinecap="round" />;
    }
  })();
  const brows =
    emotion === "worried" ? (
      <path d="M43 49 l11 -3 M77 49 l-11 -3" stroke="#3f2a1d" strokeWidth="2.2" strokeLinecap="round" />
    ) : emotion === "professor" ? (
      <path d="M43 47 l11 3 M77 47 l-11 3" stroke="#3f2a1d" strokeWidth="2.2" strokeLinecap="round" />
    ) : null;
  return (
    <svg viewBox="0 0 120 120" width="100%" height="100%" aria-hidden="true">
      <path d="M86 34 q22 10 14 46 q-6 -18 -16 -22 z" fill="#3f2a1d" />
      <path d="M22 120 q4 -26 38 -28 q34 2 38 28 z" fill="#f8fafc" stroke="#cbd5e1" />
      <path d="M52 94 l8 12 l8 -12" fill="#0d9488" />
      <circle cx="60" cy="60" r="28" fill="#fde7d6" />
      <path d="M31 58 q0 -32 29 -32 q30 0 29 32 q-6 -18 -29 -18 q-22 0 -29 18 z" fill="#3f2a1d" />
      {brows}
      {eyes}
      {(emotion === "praise" || emotion === "cheer" || emotion === "encourage") && (
        <g fill="#fda4af" opacity="0.7">
          <ellipse cx="42" cy="68" rx="5" ry="3" />
          <ellipse cx="78" cy="68" rx="5" ry="3" />
        </g>
      )}
      {mouth}
      {emotion === "question" && <text x="92" y="30" fontSize="20" fill="#7c3aed" fontWeight="700">?</text>}
      {emotion === "thinking" && <circle cx="96" cy="26" r="5" fill="#cbd5e1" />}
      {emotion === "sleepy" && <text x="88" y="32" fontSize="14" fill="#64748b">z</text>}
    </svg>
  );
}
