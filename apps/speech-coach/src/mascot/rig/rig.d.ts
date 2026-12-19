import type { OUTFITS } from "../../lib/mascotKeys.ts";
import type atlas from "./atlas.json";
import type presets from "./presets.json";

export type Parameters = Record<keyof typeof presets.ranges, number>;
/** Original blink sample for the shared face texture clock, only during a handoff. */
export type FramePose = Parameters & { cheekPuff?: number; sparse?: boolean; torso?: readonly [number,number]; blinkKey?: readonly [number, number] };
type Dynamics = Record<"mid" | "tip" | "lock" | "fringe" | "pin" | "wind", number> & {
  drape?: number;
  midY?: number;
  tipY?: number;
  lockY?: number;
  fringeY?: number;
  sideX?: number;
  sideY?: number;
};

export class Physics {
  update(p: Parameters, time: number, dt: number): Dynamics;
}
export function fabricBands(weights: number[]): {index:number; stops:[number,number][]}[];
export function wardrobeMix(time: number, before: number[], target: number, start: number): number[];
export function engine(
  canvas: HTMLCanvasElement,
  sheet: HTMLImageElement,
  data: typeof atlas,
  outfits: typeof OUTFITS,
  directions: HTMLImageElement,
): {
  mode: "WebGL 2" | "Canvas 2D";
  resize?(side: number): void;
  render(p: FramePose, d: Dynamics, weights: number[]): void;
  dispose(): void;
};
