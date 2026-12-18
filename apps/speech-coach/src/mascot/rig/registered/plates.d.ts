import type { FramePose, Physics } from "../rig.js";

export function makeRig(
  canvas: HTMLCanvasElement,
  plates: Blob[],
  field: Int16Array,
  mode: { style: 1; soft: 0.185 },
  materials?: Blob[],
): Promise<{
  canvas: HTMLCanvasElement;
  gl: WebGL2RenderingContext;
  render(p: FramePose, d: ReturnType<Physics["update"]> | null, mode?: undefined, weights?: number[]): HTMLCanvasElement;
  dispose(): void;
}>;

