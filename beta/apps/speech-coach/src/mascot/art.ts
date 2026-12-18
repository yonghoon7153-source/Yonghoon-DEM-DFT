import type { FramePose, Physics } from "./rig/rig.js";
import { makeRig } from "./rig/registered/plates.js";
import { frontPlate } from "./front.ts";
import center from "./rig/registered/k64.png";
import side from "./rig/registered/side.png";
import arc from "./rig/registered/arc.bin?url";

async function fetchData(url: string) {
  const result = await fetch(url);
  if (!result.ok) throw new Error("Could not load registered artwork");
  return result;
}

async function load() {
  // Warm the primary plate before loading the two other angles and registration field.
  const front = await frontPlate();
  const [plates, field] = await Promise.all([
    Promise.all([center, side].map(async url => (await fetchData(url)).blob())),
    fetchData(arc).then(r => r.arrayBuffer()),
  ]);
  if (field.byteLength !== 419 * 419 * 4 * 2) throw new Error("Incomplete registration field");
  return { plates: [front, ...plates], field: new Int16Array(field) };
}

let cached: ReturnType<typeof load> | undefined;

/** Only the lab coat has approved full-frame originals. Other outfits retain their atlas. */
export async function mountArt(signal: AbortSignal) {
  if (typeof DecompressionStream !== "function" || typeof WebGL2RenderingContext === "undefined") return;
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 384;
  canvas.dataset.renderer = "WebGL 2";
  canvas.dataset.art = "registered";
  try {
    const { plates, field } = await (cached ??= load().catch(e => {
      cached = undefined;
      throw e;
    }));
    if (signal.aborted) return;
    const rig = await makeRig(canvas, plates, field, { style: 1, soft: 0.185 });
    if (signal.aborted || rig.gl.isContextLost()) {
      rig.dispose();
      return;
    }
    let mix: CanvasRenderingContext2D | null = null;
    return {
      canvas,
      resize(size: number) {
        if (canvas.width !== size) canvas.width = canvas.height = size;
      },
      present(p: FramePose, d: ReturnType<Physics["update"]> | null, coat: number, old: HTMLCanvasElement) {
        rig.render(p, d);
        // Only an explicit wardrobe change has two different drawings. During
        // a turn or expression the WebGL output goes directly to the screen.
        if (coat === 1) return canvas;
        if (!mix) {
          mix = document.createElement("canvas").getContext("2d");
          if (!mix) return coat > 0.5 ? canvas : old;
          mix.canvas.dataset.art = "wardrobe";
          mix.canvas.dataset.renderer = "WebGL 2";
        }
        const n = canvas.width;
        if (mix.canvas.width !== n) mix.canvas.width = mix.canvas.height = n;
        mix.globalCompositeOperation = "copy";
        mix.globalAlpha = 1 - coat;
        mix.drawImage(old, 0, 0, n, n);
        mix.globalCompositeOperation = "lighter";
        mix.globalAlpha = coat;
        mix.drawImage(canvas, 0, 0);
        return mix.canvas;
      },
      dispose() {
        mix?.canvas.remove();
        canvas.remove();
        rig.dispose();
      },
    };
  } catch {
    // Keep the existing WebGL/Canvas avatar when this browser cannot load the originals.
    cached = undefined;
    return;
  }
}

