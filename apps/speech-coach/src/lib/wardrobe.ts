import type { Stage } from "./habit.ts";
import type { Outfit } from "./mascotKeys.ts";

// Columns follow habit.STAGES. Do not use speech consent, a clock tick, a
// streak or the old saved manual selection as a second source of wardrobe state.
type Row = readonly [Outfit, Outfit, Outfit, Outfit, Outfit];
export const WARDROBE = {
  home:     ["labcoat", "labcoat",  "blouse",   "blouse",   "cardigan"],
  homeDone: ["labcoat", "cardigan", "cardigan", "cardigan", "bolero"],
  advisor:  ["labcoat", "labcoat",  "labcoat",  "jacket",   "jacket"],
  reviewer: ["jacket",  "jacket",   "jacket",   "jacket",   "jacket"],
  outsider: ["labcoat", "blouse",   "blouse",   "blouse",   "blouse"],
  junior:   ["labcoat", "cardigan", "cardigan", "cardigan", "cardigan"],
  report:   ["labcoat", "blouse",   "blouse",   "cardigan", "cardigan"],
} as const satisfies Record<string, Row>;

export type Occasion = keyof typeof WARDROBE;
export function forAudience(id: string): Occasion {
  switch (id) {
    case "reviewer": case "junior": case "outsider": return id;
    default: return "advisor";
  }
}
export function wardrobeFor(level: number, occasion: Occasion): Outfit {
  const valid = Number.isInteger(level) && level >= 1 && level <= 5;
  const index: Stage["level"] = valid ? level as Stage["level"] : 1;
  return WARDROBE[occasion][index - 1];
}
export function forHome(level: number, practiced: boolean): Outfit {
  return wardrobeFor(level, practiced ? "homeDone" : "home");
}

