// The bundled silent scenes are fragmented AVC Baseline, 720p, level 3.1.
// A single append avoids unreliable random seeks into a blob on some WebKit
// decoders. Only the selected clip is retained, never an entire collection.
const AVC = 'video/mp4; codecs="avc1.42C01F"';

export function attachFilm(v: HTMLVideoElement, bytes: ArrayBuffer, failed: () => void) {
  let disposed = false;
  let url = "";
  let mse: MediaSource | undefined;
  let pending = 0;
  let guard = 0;
  let clock = 0;

  function clearTimers() {
    window.clearTimeout(guard);
    window.clearTimeout(pending);
  }
  function release() {
    clearTimers();
    mse = undefined;
    v.pause();
    v.removeAttribute("src");
    v.load();
    if (url) URL.revokeObjectURL(url);
    url = "";
  }
  function play() {
    if (disposed || document.hidden) return;
    // An autoplay restriction should simply leave the Play button available.
    // Decoder failures are handled once, via the media error event below.
    void v.play()?.catch(() => {});
  }
  function mount(src: Blob | MediaSource) {
    url = URL.createObjectURL(src);
    v.muted = true;
    v.preload = "auto";
    v.src = url;
    // A resource may never dispatch an error or start its clock.
    pending = window.setTimeout(recover, 8000);
    play();
  }
  function direct() {
    try { mount(new Blob([bytes], { type: "video/mp4" })); }
    catch { failed(); }
  }
  function recover() {
    if (disposed) return;
    // Reuse the same local bytes on older Safari or unsupported MSE devices.
    // Never restart a working scene from zero if the failure occurred mid-shot.
    if (mse && v.currentTime < 0.15) {
      release();
      direct();
    } else {
      clearTimers();
      failed();
    }
  }
  const onError = () => { if (v.error) recover(); };
  const onReady = () => window.clearTimeout(pending);
  const disarm = () => window.clearTimeout(guard);
  const monitor = () => {
    disarm();
    clock = v.currentTime;
    guard = window.setTimeout(() => {
      if (disposed || v.paused || v.ended || document.hidden) return;
      if (v.currentTime <= clock + 0.02) recover();
      else monitor();
    }, 6000);
  };
  const onVisibility = () => { if (document.hidden) v.pause(); };
  document.addEventListener("visibilitychange", onVisibility);
  v.addEventListener("error", onError);
  v.addEventListener("loadeddata", onReady);
  v.addEventListener("play", monitor);
  v.addEventListener("pause", disarm);

  try {
    if (typeof MediaSource !== "undefined" && MediaSource.isTypeSupported?.(AVC)) {
      const source = mse = new MediaSource();
      source.addEventListener("sourceopen", () => {
        if (disposed || source !== mse) return;
        try {
          const buffer = source.addSourceBuffer(AVC);
          buffer.addEventListener("error", () => {
            if (mse === source) recover();
          }, { once: true });
          buffer.addEventListener("updateend", () => {
            if (mse !== source || source.readyState !== "open") return;
            try { source.endOfStream(); } catch { recover(); }
          }, { once: true });
          buffer.appendBuffer(bytes);
        } catch { recover(); }
      }, { once: true });
      mount(source);
    } else direct();
  } catch {
    release();
    direct();
  }
  return {
    toggle() {
      if (!v.paused && !v.ended) { v.pause(); return; }
      if (v.ended) {
        // MSE retains its buffered range. Reopen a regular blob to avoid
        // a permanent seek to zero on legacy decoders after end-of-stream.
        if (mse) v.currentTime = 0;
        else v.load();
      }
      play();
    },
    dispose() {
      disposed = true;
      v.removeEventListener("error", onError);
      v.removeEventListener("loadeddata", onReady);
      v.removeEventListener("play", monitor);
      v.removeEventListener("pause", disarm);
      document.removeEventListener("visibilitychange", onVisibility);
      release();
    }
  };
}
