import type { FramePose, Physics } from "./rig/rig.js";
import { makeRig } from "./rig/registered/plates.js";
import { frontPlate } from "./front.ts";
import center from "./rig/registered/k64.png";
import side from "./rig/registered/side.png";
import arc from "./rig/registered/arc.bin?url";

import locks from "./rig/registered/locks.png";
import blouse from "./rig/registered/blouse.png";
import cardigan from "./rig/registered/cardigan.png";
import jacket from "./rig/registered/jacket.png";
import bolero from "./rig/registered/bolero.png";

async function fetchData(url: string) {
  const result = await fetch(url);
  if (!result.ok) throw new Error("Could not load registered artwork");
  return result;
}

async function load() {
  // Warm the primary plate before loading the two other angles and registration field.
  const front = await frontPlate();
  const [plates, field, materials] = await Promise.all([
    Promise.all([center, side].map(async url => (await fetchData(url)).blob())),
    fetchData(arc).then(r => r.arrayBuffer()),
    Promise.all([locks, blouse, cardigan, jacket, bolero].map(async url => (await fetchData(url)).blob())),
  ]);
  if (field.byteLength !== 419 * 419 * 4 * 2) throw new Error("Incomplete registration field");
  return { materials, plates: [front, ...plates], field: new Int16Array(field) };
}

let cached: ReturnType<typeof load> | undefined;

/** All garments use the same three reference plates and pose clock. */
export async function mountArt(signal: AbortSignal) {
  if (typeof DecompressionStream !== "function" || typeof WebGL2RenderingContext === "undefined") return;
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 384;
  canvas.dataset.renderer = "WebGL 2";
  canvas.dataset.art = "registered";
  try {
    const { plates, field, materials } = await (cached ??= load().catch(e => {
      cached = undefined;
      throw e;
    }));
    if (signal.aborted) return;
    const rig = await makeRig(canvas, plates, field, { style: 1, soft: 0.185 }, materials);
    if (signal.aborted || rig.gl.isContextLost()) {
      rig.dispose();
      return;
    }
    return {
      canvas,
      resize(size: number) {
        if (canvas.width !== size) canvas.width = canvas.height = size;
      },
      present(p: FramePose, d: ReturnType<Physics["update"]> | null, weights: number[]) {
        rig.render(p, d, undefined, weights);
        return canvas;
      },
      dispose() {
        canvas.remove();
        rig.dispose();
      },
    };
  } catch {
    // The caller keeps the matching registered still if WebGL or an asset fails.
    cached = undefined;
    return;
  }
}

