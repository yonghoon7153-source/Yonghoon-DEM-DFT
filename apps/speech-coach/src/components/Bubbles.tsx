// 말풍선 — 타이핑 표시 뒤 한 개씩. 탭하면 바로 다 보인다.

import { useEffect, useState } from "react";
import { typingMs } from "../lib/dialogue.ts";

export interface BubblesProps {
  bubbles: string[];
  speed?: "none" | "fast" | "normal";
  onTalking?: (on: boolean) => void;
  onDone?: () => void;
  pending?: boolean;
  offsets?: number[];
  onIndex?: (index: number) => void;
  audioMs?: number | null;
}

export default function Bubbles({
  bubbles,
  speed = "normal",
  onTalking,
  onDone,
  audioMs = null,
  pending = false,
  offsets,
  onIndex,
}: BubblesProps) {
  const [n, setN] = useState(speed === "none" ? bubbles.length : 0);
  const [typing, setTyping] = useState(false);
  const key = bubbles.join("|");

  useEffect(() => {
    setN(speed === "none" ? bubbles.length : 0);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, pending, speed]);

  useEffect(() => {
    if (audioMs === null && !pending && n > 0) onIndex?.(n - 1);
    if (n >= bubbles.length) {
      setTyping(false);
      onTalking?.(false);
      onDone?.();
      return;
    }
    setTyping(true);
    if (pending) {
      onTalking?.(false);
      return;
    }
    onTalking?.(audioMs === null);
    const total = bubbles.reduce((a, b) => a + b.length, 0) || 1;
    const wait =
      audioMs === null
        ? typingMs(bubbles[n], speed)
        : n === 0
          ? 0
          : offsets?.[n] != null
            ? Math.max(0, offsets[n] - offsets[n - 1])
            : (audioMs * bubbles[n - 1].length) / total;
    const t = setTimeout(() => setN(n + 1), wait);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [n, key, audioMs, pending, offsets, speed]);

  return (
    <div
      className="bubbles"
      aria-live="polite"
      role="button"
      tabIndex={0}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          setN(bubbles.length);
        }
      }}
      onClick={() => setN(bubbles.length)}
    >
      {bubbles.slice(0, n).map((b, i) => (
        <p className="bubble" key={i}>
          {b}
        </p>
      ))}
      {typing && (
        <p className="bubble typing" aria-label="용순이가 입력 중">
          <span />
          <span />
          <span />
        </p>
      )}
    </div>
  );
}
