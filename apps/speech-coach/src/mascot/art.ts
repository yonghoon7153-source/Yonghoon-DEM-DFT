import type { FramePose, Physics } from "./rig/rig.js";
import { makeRig } from "./rig/registered/plates.js";
import { frontPlate } from "./front.ts";
import center from "./rig/registered/k64.webp";
import side from "./rig/registered/side.webp";
import arc from "./rig/registered/offsets.bin?url";

import locks from "./rig/registered/locks.webp";
import blouse from "./rig/registered/blouse.webp";
import cardigan from "./rig/registered/cardigan.webp";
import jacket from "./rig/registered/jacket.webp";
import bolero from "./rig/registered/bolero.webp";

async function fetchData(url: string) {
  const result = await fetch(url);
  if (!result.ok) throw new Error("Could not load registered artwork");
  return result;
}

async function load() {
  const [front, plates, field] = await Promise.all([
    frontPlate(),
    Promise.all([center, side].map(async url => (await fetchData(url)).blob())),
    fetchData(arc).then(r => new Response(r.body!.pipeThrough(new DecompressionStream("gzip"))).arrayBuffer()),
  ]);
  if (field.byteLength !== 419 * 419 * 4 * 2) throw new Error("Incomplete registration field");
  const offsets = new Int16Array(field);
  for(let i=4;i<offsets.length;i++) offsets[i]+=offsets[i-4];
  return { plates: [front, ...plates], field: offsets };
}

let wardrobe:Promise<Blob[]>|undefined;
function garments(){
  return wardrobe ??= Promise.all([locks, blouse, cardigan, jacket, bolero].map(async url => (await fetchData(url)).blob()))
    .catch(e=>{wardrobe=undefined;throw e});
}
let cached: ReturnType<typeof load> | undefined;

/** All garments use the same three reference plates and pose clock. */
export async function mountArt(signal: AbortSignal, coatOnly=false) {
  if (typeof DecompressionStream !== "function" || typeof WebGL2RenderingContext === "undefined") return;
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 384;
  canvas.dataset.renderer = "WebGL 2";
  canvas.dataset.art = "registered";
  try {
    const [{plates,field},materials]=await Promise.all([cached ??= load().catch(e => {
      cached = undefined;
      throw e;
    }),coatOnly?undefined:garments()]);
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

