import { OUTFITS } from "../lib/mascotKeys.ts";
import { motion, type Signal } from "./motion.ts";
import { engine } from "./rig/rig.js";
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
  const [image, views] = await loadSheet();
  if (signal.aborted) return;
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 384;
  const rig = engine(canvas, image, atlas, OUTFITS, views);
  // 화면 회전과 오버레이 크기 변경 후에도 같은 구도에서 눈과 잔머리를 선명하게 유지한다.
  // 실시간 소프트웨어 렌더링은 384px로 유지한다.
  function fit() {
    const scale = Math.max(2, window.devicePixelRatio || 1);
    rig.resize?.(Math.min(768, Math.max(384, Math.ceil(host.clientWidth * scale))));
  }
  const sizeObserver =
    rig.resize && typeof ResizeObserver !== "undefined" ? new ResizeObserver(fit) : null;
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
      // 짧은 깜빡임의 중간 눈매도 보인다. 비활성 탭과 화면 밖에서는 그리지 않는다.
      const hz = rig.mode === "WebGL 2" ? (frame.active ? 60 : 30) : (frame.active ? 30 : 20);
      interval = 1000 / hz;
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
    sizeObserver?.disconnect();
    window.removeEventListener("resize", fit);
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
  if (rig.resize) {
    fit();
    sizeObserver?.observe(host);
    window.addEventListener("resize", fit);
  }
  observer?.observe(host);
  refresh();
}
