import { OUTFITS } from "../lib/mascotKeys.ts";
import { motion, type Signal } from "./motion.ts";
import { engine } from "./rig/rig.js";
import atlas from "./rig/atlas.json";
import texture from "./rig/texture.webp";

let sheet: Promise<HTMLImageElement> | undefined;
function loadSheet() {
  if (!sheet) {
    const img = new Image();
    const loading = new Promise<HTMLImageElement>((resolve, reject) => {
      img.onload = () => resolve(img);
      img.onerror = reject;
      img.src = texture;
    });
    sheet = loading.catch((e) => {
      sheet = undefined;
      throw e;
    });
  }
  return sheet;
}

/** 하나의 화면에 캔버스 하나를 유지한다. 언마운트 후 늦게 도착한 그림은 그리지 않는다. */
export async function mount(
  host: HTMLDivElement,
  current: () => Signal,
  signal: AbortSignal,
  showRig: (ready: boolean) => void,
) {
  const image = await loadSheet();
  if (signal.aborted) return;
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 384;
  const rig = engine(canvas, image, atlas, OUTFITS);
  const step = motion(current());
  canvas.dataset.renderer = rig.mode;
  let visible = true;
  let raf = 0;
  let last = 0;
  let interval = 1000 / 30;
  let stopped = false;
  let ready = false;
  function render(at: number) {
    if (stopped || document.hidden || !visible) return;
    if (!last || at - last >= interval - 1) {
      const frame = step(current(), last ? (at - last) / 1000 : 0);
      // 조용한 호흡에서는 20fps, 깜빡임·발성·시선과 표정 전환은 30fps.
      interval = 1000 / (frame.active ? 30 : 20);
      last = at;
      try {
        rig.render(frame.pose, frame.dynamics, frame.weights);
      } catch {
        fail();
        return;
      }
      if (!ready) {
        ready = true;
        host.replaceChildren(canvas);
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
    document.removeEventListener("visibilitychange", refresh);
    canvas.removeEventListener("webglcontextlost", fail);
    canvas.remove();
    rig.dispose();
  }
  function fail() {
    dispose();
    if (!signal.aborted) showRig(false);
  }
  signal.addEventListener("abort", dispose, { once: true });
  canvas.addEventListener("webglcontextlost", fail);
  document.addEventListener("visibilitychange", refresh);
  observer?.observe(host);
  refresh();
}
