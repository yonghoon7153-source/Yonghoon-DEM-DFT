import { OUTFITS, type Outfit } from "../lib/mascotKeys.ts";
import { motion, type Signal } from "./motion.ts";
import { mountArt } from "./art.ts";

import { stillExpression } from "./director.ts";

/** No animation loop is created when reduced motion is active. */
export async function still(host: HTMLDivElement, signal: AbortSignal) {
  const art = await mountArt(signal);
  if (!art) return;
  if (signal.aborted) { art.dispose(); return; }
  signal.addEventListener("abort", () => art.dispose(), { once: true });
  art.resize(384);
  return ({ outfit, emotion, afterLine }: Pick<Signal, "outfit" | "emotion" | "afterLine">) => {
    if (signal.aborted) return;
    const weights = OUTFITS.map(k => Number(k === outfit));
    const pose = stillExpression(emotion);
    if (afterLine) { pose.form=.2; pose.smile=pose.mouth=0; }
    const canvas = art.present(pose, null, weights);
    if (host.firstChild !== canvas) host.replaceChildren(canvas);
  };
}

/** 하나의 화면에 캔버스 하나를 유지한다. 언마운트 후 늦게 도착한 그림은 그리지 않는다. */
export async function mount(
  host: HTMLDivElement,
  current: () => Signal,
  signal: AbortSignal,
  showRig: (ready: boolean) => void,
  from?: Outfit,
  immediateOutfit = false,
) {
  const frontEntry = !!current().entryFront || (!!from && from !== current().outfit);

  if (signal.aborted) return;
  const art = await mountArt(signal, !!current().entryFront && immediateOutfit && current().outfit==="labcoat");
  if (signal.aborted) { art?.dispose(); return; }
  if (!art) { showRig(false); return; }
  const renderer = art;
  let compact=false;
  function fit() {
    const scale = compact ? Math.min(2,Math.max(1.2,devicePixelRatio*.82)) : Math.max(1.5,devicePixelRatio);
    renderer.resize(Math.min(768, Math.max(compact?192:256, Math.ceil(host.clientWidth * scale))));
  }
  const sizeObserver = typeof ResizeObserver !== "undefined" ? new ResizeObserver(fit) : null;
  const first = current();
  const step = motion({ ...first, entryFront: frontEntry, outfit: from ?? first.outfit });
  let visible = true;
  let raf = 0;
  let last = 0;
  let interval = 1000 / 30;
  let stopped = false;
  let ready = false;
  let entryAge = 0;
  let slowFrames = 0;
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
      const hz = frame.active ? 60 : 30;
      interval = 1000 / hz;
      last = at;
      try {
        const { pose, dynamics, weights } = frame;
        // Ignore startup and isolated stalls. Once sustained under 24 fps,
        // reduce mesh work for this mount, never the audio or simulation clock.
        if (slowFrames < 2)
          slowFrames = entryAge > .06 && elapsed > .041 ? slowFrames+1 : 0;
        if (slowFrames >= 2) {
          if(!compact){compact=true;fit()}
          pose.sparse=true;
        }
        if(renderer.canvas.width<=384)pose.sparse=true;
        const shown = renderer.present(pose, frontEntry && !ready ? null : dynamics,
          immediateOutfit ? OUTFITS.map(k => Number(k === state.outfit)) : weights);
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
    renderer.canvas.removeEventListener("webglcontextlost", fail);
    renderer.dispose();
  }
  function fail() {
    dispose();
    if (!signal.aborted) showRig(false);
  }
  signal.addEventListener("abort", dispose, { once: true });
  renderer.canvas.addEventListener("webglcontextlost", fail);
  document.addEventListener("visibilitychange", refresh);
  fit();
  sizeObserver?.observe(host);
  window.addEventListener("resize", fit);
  observer?.observe(host);
  refresh();
}

// Same program and clock for the app's mounted avatar and single-frame rendering.
export { mountArt, motion };
