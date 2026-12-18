import { OUTFITS } from "../lib/mascotKeys.ts";
import { motion, type Signal } from "./motion.ts";
import { engine } from "./rig/rig.js";
import { mountArt } from "./art.ts";
import { frontPlate } from "./front.ts";
import atlas from "./rig/atlas.json";
import texture from "./rig/texture.webp";
import angles from "./rig/angles.webp";

function loadTexture(src: string): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = reject;
    img.src = src;
  });
}

let sheets: Promise<[HTMLImageElement, HTMLImageElement]> | undefined;
function loadSheet() {
  if (!sheets) {
    sheets = Promise.all([loadTexture(texture), loadTexture(angles)]).catch((e) => {
      sheets = undefined;
      throw e;
    });
  }
  return sheets;
}

/** 하나의 화면에 캔버스 하나를 유지한다. 언마운트 후 늦게 도착한 그림은 그리지 않는다. */
export async function mount(
  host: HTMLDivElement,
  current: () => Signal,
  signal: AbortSignal,
  showRig: (ready: boolean) => void,
) {
  const frontEntry = !!current().entryFront && current().outfit === OUTFITS[0];
  if (frontEntry) await frontPlate().catch(() => undefined);
  if (signal.aborted) return;
  const [art, sheets] = await Promise.all([mountArt(signal), loadSheet().catch(() => undefined)]);
  if (signal.aborted) { art?.dispose(); return; }
  // Never display a different face at launch if the GPU or its artwork failed.
  if (frontEntry && !art && current().outfit === OUTFITS[0]) return;
  if (!sheets && (!art || current().outfit !== OUTFITS[0])) {
    art?.dispose();
    showRig(false);
    return;
  }
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 384;
  canvas.dataset.art = "atlas";
  let rig: ReturnType<typeof engine> | undefined;
  let size = 384;
  function wardrobe() {
    if (!rig) {
      if (!sheets) throw Error("Wardrobe unavailable");
      rig = engine(canvas, sheets[0], atlas, OUTFITS, sheets[1]);
      canvas.dataset.renderer = rig.mode;
      rig.resize?.(size);
    }
    return rig;
  }
  if (!art || (current().outfit !== OUTFITS[0] && sheets)) wardrobe();
  // 화면 회전과 오버레이 크기 변경 후에도 같은 구도에서 눈과 잔머리를 선명하게 유지한다.
  // 실시간 소프트웨어 렌더링은 384px로 유지한다.
  function fit() {
    const scale = Math.max(2, window.devicePixelRatio || 1);
    size = Math.min(768, Math.max(384, Math.ceil(host.clientWidth * scale)));
    rig?.resize?.(size);
    art?.resize(size);
  }
  const sizeObserver =
    (art || rig?.resize) && typeof ResizeObserver !== "undefined" ? new ResizeObserver(fit) : null;
  const step = motion(current());
  let visible = true;
  let raf = 0;
  let last = 0;
  let interval = 1000 / 30;
  let stopped = false;
  let ready = false;
  let entryAge = 0;
  function render(at: number) {
    if (stopped || document.hidden || !visible) return;
    if (!last || at - last >= interval - 1) {
      // The very first GPU frame may block while the shader compiles. Do not
      // count this invisible time as a nod or as a piece of the first turn.
      const elapsed = last ? (at - last) / 1000 : 0;
      const state = current();
      const dt = frontEntry && entryAge < .28 && !state.talking
        ? Math.min(elapsed, 1 / 30) : elapsed;
      entryAge += dt;
      const frame = step(state, dt);
      // 짧은 깜빡임의 중간 눈매도 보인다. 비활성 탭과 화면 밖에서는 그리지 않는다.
      const hz = art || rig?.mode === "WebGL 2" ? (frame.active ? 60 : 30) : (frame.active ? 30 : 20);
      interval = 1000 / hz;
      last = at;
      try {
        const { pose, dynamics, weights } = frame;
        const coat = art ? weights[0] : 0;
        if (coat < 1) wardrobe().render(pose, dynamics, weights);
        const shown = art && coat > 0 ? art.present(pose, frontEntry && !ready ? null : dynamics, coat, canvas) : canvas;
        if (host.firstChild !== shown) host.replaceChildren(shown);
      } catch {
        fail();
        return;
      }
      if (!ready) {
        if (frontEntry) last = 0;
        ready = true;
        showRig(true);
      }
    }
    raf = requestAnimationFrame(render);
  }
  function refresh() {
    cancelAnimationFrame(raf);
    last = 0;
    if (!document.hidden && visible && !stopped) raf = requestAnimationFrame(render);
  }
  const observer =
    typeof IntersectionObserver === "undefined"
      ? null
      : new IntersectionObserver(([entry]) => {
          visible = entry.isIntersecting;
          refresh();
        });
  function dispose() {
    if (stopped) return;
    stopped = true;
    cancelAnimationFrame(raf);
    observer?.disconnect();
    sizeObserver?.disconnect();
    window.removeEventListener("resize", fit);
    document.removeEventListener("visibilitychange", refresh);
    canvas.removeEventListener("webglcontextlost", fail);
    art?.canvas.removeEventListener("webglcontextlost", fail);
    art?.dispose();
    canvas.remove();
    rig?.dispose();
  }
  function fail() {
    dispose();
    if (!signal.aborted) showRig(false);
  }
  signal.addEventListener("abort", dispose, { once: true });
  canvas.addEventListener("webglcontextlost", fail);
  art?.canvas.addEventListener("webglcontextlost", fail);
  document.addEventListener("visibilitychange", refresh);
  if (art || rig?.resize) {
    fit();
    sizeObserver?.observe(host);
    window.addEventListener("resize", fit);
  }
  observer?.observe(host);
  refresh();
}

// Same program and clock for the app's mounted avatar and single-frame rendering.
export { mountArt, motion };
