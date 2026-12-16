// 말풍선 — 타이핑 표시 뒤 한 개씩. 탭하면 바로 다 보인다.

import { useEffect, useState } from "react";
import { typingMs } from "../lib/dialogue.ts";

export interface BubblesProps {
  bubbles: string[];
  speed?: "none" | "fast" | "normal";
  onTalking?: (on: boolean) => void;
  onDone?: () => void;
  /** 음성 싱크: undefined = 소리 받는 중(타이핑 표시만) · 숫자 = 소리 길이(ms)에 글자 수 비례로 연다 · null/생략 = 평소 타이핑 */
  audioMs?: number | null;
}

export default function Bubbles({ bubbles, speed = "normal", onTalking, onDone, audioMs = null }: BubblesProps) {
  const [n, setN] = useState(speed === "none" ? bubbles.length : 0);
  const [typing, setTyping] = useState(false);
  const key = bubbles.join("|");

  useEffect(() => {
    setN(speed === "none" ? bubbles.length : 0);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);

  useEffect(() => {
    if (n >= bubbles.length) {
      setTyping(false);
      onTalking?.(false);
      onDone?.();
      return;
    }
    setTyping(true);
    if (audioMs === undefined) return; // 소리를 받는 중 — 타이핑 표시로 기다린다
    onTalking?.(audioMs === null);
    const total = bubbles.reduce((a, b) => a + b.length, 0) || 1;
    const wait = audioMs === null ? typingMs(bubbles[n], speed) : n === 0 ? 150 : (audioMs * bubbles[n - 1].length) / total;
    const t = setTimeout(() => setN(n + 1), wait);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [n, key, audioMs]);

  return (
    <div className="bubbles" aria-live="polite" onClick={() => setN(bubbles.length)}>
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
