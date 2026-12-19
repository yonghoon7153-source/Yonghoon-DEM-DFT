import type { Emotion } from "../lib/types.ts";

// Keep a single smile cue from repeating while the same line stays on screen.
export const smileHold = 1.15;
export const smileReturn = 0.8;
export const isSmile = (e: Emotion) =>
  e === "praise" || e === "cheer" || e === "affectionate" ||
  e === "encourage" || e === "proud" || e === "shy";

// A halted voice run keeps the currently visible caption, even mid-script.
// Text-only captions finish on the last reveal (including tap-to-skip).
export function dialogueEnded(
  cue: { visible: number | null; index: number; pending: boolean; speaking: boolean },
  typing: boolean, lines: number,
) {
  if (!lines || cue.pending || cue.speaking) return false;
  return cue.visible !== null || (!typing && cue.index === lines - 1);
}
