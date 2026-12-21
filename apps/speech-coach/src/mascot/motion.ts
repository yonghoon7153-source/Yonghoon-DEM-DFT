import { motion as approvedMotion, type Signal } from "./director.ts";
export type { Signal };

// A resize or visibility refresh can deliver a different UI signal at exactly
// the previous render time. Keep that frame until the clock actually advances.
// Entering presentation mode must still silence the mouth immediately.
export function motion(initial: Signal, random = Math.random) {
  const advance = approvedMotion(initial, random);
  let displayed: ReturnType<typeof advance> | undefined;
  return (signal: Signal, elapsed: number) => {
    if (displayed && elapsed === 0 && !signal.presenting) return displayed;
    // The director bounds a single solver step at 55 ms. Keep elapsed time
    // on slow frames by advancing the same clock in 60 Hz slices. Hidden
    // tabs restart at dt=0; never replay an extended suspension.
    if (elapsed > .055 && elapsed <= 1) {
      const span = elapsed;
      const slices = Math.ceil(span * 60 - 1e-9);
      for (let i = 1; i < slices; i++) advance(signal, span / slices);
      elapsed = span / slices;
    }
    displayed = advance(signal, elapsed);
    return displayed;
  };
}

