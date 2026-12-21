// 음성 모드에서는 재생기의 인덱스만 사용한다. 타이핑 속도·모션 설정은 대사 시계를 앞지르지 않는다.
import { useEffect, useState } from "react";
import { typingMs } from "../lib/dialogue.ts";

export interface BubblesProps {
  bubbles: string[];
  speed?: "none" | "fast" | "normal";
  onTalking?: (on: boolean) => void;
  onDone?: () => void;
  visible?: number | null;
  onIndex?: (index: number) => void;
}

export default function Bubbles({
  bubbles,
  speed = "normal",
  onTalking,
  onDone,
  visible = null,
  onIndex,
}: BubblesProps) {
  const [n, setN] = useState(speed === "none" ? bubbles.length : 0);
  const key = bubbles.join("|");
  const synced = visible !== null;
  const count = visible ?? n;
  useEffect(() => {
    if (!synced) setN(speed === "none" ? bubbles.length : 0);
  }, [key, synced, speed, bubbles.length]);
  useEffect(() => {
    if (!synced && n > 0) onIndex?.(n - 1);
    onTalking?.(!synced && count < bubbles.length);
    if (count >= bubbles.length) {
      onDone?.();
      return;
    }
    if (synced) return;
    const t = setTimeout(() => setN(n + 1), typingMs(bubbles[n], speed));
    return () => clearTimeout(t);
  }, [n, bubbles, count, synced, speed, onTalking, onIndex, onDone]);

  const canReveal = !synced && count < bubbles.length;
  return (
    <div
      className={synced ? "bubbles voiced" : "bubbles"}
      aria-live="polite"
      role={canReveal ? "button" : undefined}
      aria-label={canReveal ? "용순이 대사 모두 보기" : undefined}
      tabIndex={canReveal ? 0 : undefined}
      onKeyDown={(e) => {
        if (canReveal && (e.key === "Enter" || e.key === " ")) {
          e.preventDefault();
          setN(bubbles.length);
        }
      }}
      onClick={() => {
        if (canReveal) setN(bubbles.length);
      }}
    >
      {/* 나중 줄도 같은 글꼴·폭으로 자리만 잡아 둔다. 본문과 접근성 트리에는 발성 시점에 추가한다. */}
      {bubbles.map((b, i) =>
        i < count ? (
          <p className="bubble" key={i}>
            {b}
          </p>
        ) : (
          <div className="bubble-slot" key={i}>
            <span className="bubble-measure" aria-hidden="true" data-line={b} />
            {i === count && (!synced || count === 0) && (
              <p className="bubble typing" aria-label="용순이가 입력 중">
                <span />
                <span />
                <span />
              </p>
            )}
          </div>
        ),
      )}
    </div>
  );
}
