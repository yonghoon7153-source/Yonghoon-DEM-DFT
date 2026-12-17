import type { EventScript } from "./events.ts";
import { applyJosa, nameForLine } from "./dialogue.ts";
import { toEmotion } from "./mascotKeys.ts";
import { addressIn, type VoiceLine } from "./voicePacing.ts";

/** 선택도 하지 않은 답이나 옆 분기, 다른 장면의 대사를 미리 합성하지 않는다. */
export function eventLines(lines: EventScript["lines"], start: number, name: string): VoiceLine[] {
  const first = lines[start];
  if (!first || first.type === "choice" || first.speaker !== "yongsuni") return [];
  const queue: VoiceLine[] = [];
  for (let i = start; i < lines.length; i++) {
    const line = lines[i];
    if (line.type === "choice" || line.speaker !== "yongsuni") break;
    if (i > start && (line.label || (line.scene ?? 0) !== (first.scene ?? 0))) break;
    const template = line.voice ?? line.text;
    const slot = nameForLine(template, name);
    const text = applyJosa(template.replace(/\{name\}/g, () => slot));
    queue.push({ text, emotion: toEmotion(line.emotion), address: addressIn(template, text, slot) });
    if (line.goto) break;
  }
  return queue;
}
