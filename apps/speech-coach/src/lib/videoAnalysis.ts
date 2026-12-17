import type { FaceLandmarker, PoseLandmarker } from "@mediapipe/tasks-vision";
import { faceReading, posture, sampleTimes, VisionStats } from "./visual.ts";

// 라이브와 파일 경로에서 같은 모델·측정식을 사용한다. 프레임은 서버로 전송하지 않는다.
export class LocalVision {
  private face?: FaceLandmarker;
  private pose?: PoseLandmarker;
  private loading = false;
  private closed = false;
  private faceFaults = 0;
  private poseFaults = 0;
  private lastPose = -Infinity;
  private report: (message: string) => void;
  constructor(report: (message: string) => void) {
    this.report = report;
  }
  async open() {
    if (this.loading || this.closed) return;
    this.loading = true;
    const { FilesetResolver, FaceLandmarker, PoseLandmarker } = await import("@mediapipe/tasks-vision");
    if (this.closed) return;
    const fileset = await FilesetResolver.forVisionTasks(new URL("mediapipe/wasm", document.baseURI).href);
    if (this.closed) return;
    const path = (name: string) => new URL("models/" + name + ".task", document.baseURI).href;
    try {
      const face = await FaceLandmarker.createFromOptions(fileset, {
        baseOptions: { modelAssetPath: path("face_landmarker"), delegate: "CPU" },
        runningMode: "VIDEO",
        numFaces: 2,
        outputFaceBlendshapes: true,
        outputFacialTransformationMatrixes: true,
      });
      if (this.closed) return face.close();
      this.face = face;
    } catch {
      if (!this.closed) this.report("얼굴 모델을 열지 못해 얼굴·시선·미소를 측정할 수 없어요.");
    }
    if (this.closed) return;
    try {
      const pose = await PoseLandmarker.createFromOptions(fileset, {
        baseOptions: { modelAssetPath: path("pose_landmarker_lite"), delegate: "CPU" },
        runningMode: "VIDEO",
        numPoses: 2,
        outputSegmentationMasks: false,
      });
      if (this.closed) return pose.close();
      this.pose = pose;
    } catch {
      if (!this.closed) this.report("자세 모델을 열지 못해 자세와 손동작을 측정할 수 없어요.");
    }
    if (!this.closed && !this.pose && !this.face) throw Error("models");
  }
  sample(v: HTMLVideoElement, ms: number, stats: VisionStats) {
    if (this.closed || !v.videoWidth || !v.videoHeight || v.readyState < 2) return null;
    let face = null;
    let body: ReturnType<typeof posture> | undefined;
    let multiple = false;
    if (this.face)
      try {
        const r = this.face.detectForVideo(v, ms);
        this.faceFaults = 0;
        multiple = r.faceLandmarks.length > 1;
        face = faceReading(r);
      } catch {
        if (++this.faceFaults === 3) {
          this.report("얼굴 분석이 중단됐어요. 다른 측정은 계속해요.");
          this.release("face");
        }
      }
    if (this.pose && ms - this.lastPose >= 225)
      try {
        this.lastPose = ms;
        const poses = this.pose.detectForVideo(v, ms).landmarks;
        this.poseFaults = 0;
        multiple = multiple || poses.length > 1;
        body = !multiple && poses.length === 1 ? posture(poses[0], v.videoWidth, v.videoHeight) : null;
      } catch {
        if (++this.poseFaults === 3) {
          this.report("자세 분석이 중단됐어요. 다른 측정은 계속해요.");
          this.release("pose");
        }
      }
    if (multiple) {
      stats.resetMovement();
      return null;
    }
    stats.observe(ms, face, body);
    return face;
  }
  private release(which: "pose" | "face") {
    try {
      this[which]?.close();
    } catch {
      /* 이미 해제된 미디어 */
    }
    this[which] = undefined;
  }
  close() {
    this.closed = true;
    this.release("face");
    this.release("pose");
  }
}

function event(video: HTMLVideoElement, name: string, signal: AbortSignal, start: () => void) {
  return new Promise<void>((resolve, reject) => {
    function clear() {
      clearTimeout(timer);
      video.removeEventListener(name, ok);
      video.removeEventListener("error", fail);
      signal.removeEventListener("abort", fail);
    }
    function ok() {
      clear();
      resolve();
    }
    function fail() {
      clear();
      reject(new Error("video"));
    }
    const timer = setTimeout(fail, 12000);
    video.addEventListener(name, ok);
    video.addEventListener("error", fail);
    signal.addEventListener("abort", fail, { once: true });
    if (signal.aborted) return fail();
    try {
      start();
    } catch {
      fail();
    }
  });
}
export async function analyzeVideos(
  files: Blob[],
  signal: AbortSignal,
  onProgress: (percent: number) => void,
  warn: (s: string) => void,
) {
  const stats = new VisionStats();
  const vision = new LocalVision(warn);
  const stop = () => vision.close();
  const keep = files.filter((f) => f.size > 0 && (!f.type || f.type.startsWith("video/")));
  if (!keep.length) throw new Error("video");
  signal.addEventListener("abort", stop, { once: true });
  let offset = 0;
  try {
    if (signal.aborted) throw new Error("cancel");
    await vision.open();
    for (const [part, file] of keep.entries()) {
      if (signal.aborted) throw new Error("cancel");
      const url = URL.createObjectURL(file);
      const v = document.createElement("video");
      v.muted = true;
      v.playsInline = true;
      v.preload = "auto";
      v.defaultMuted = true;
      try {
        await event(v, "loadedmetadata", signal, () => {
          v.src = url;
          v.load();
        });
        // 브라우저 MediaRecorder의 WebM은 컨테이너에 길이를 기록하지 않을 수 있다.
        if (!Number.isFinite(v.duration))
          await event(v, "seeked", signal, () => {
            v.currentTime = 1e9;
          });
        const times = sampleTimes(v.duration, Math.max(16, Math.floor(180 / keep.length)));
        if (!times.length || !v.videoWidth) throw new Error("video");
        stats.resetMovement();
        for (const [i, t] of times.entries()) {
          await event(v, "seeked", signal, () => {
            v.currentTime = t;
          });
          if (signal.aborted) throw new Error("cancel");
          vision.sample(v, offset + Math.round(t * 1000), stats);
          onProgress(Math.round((100 * (part + (i + 1) / times.length)) / keep.length));
          if (i % 4 === 3) await new Promise((r) => setTimeout(r, 0));
        }
        offset += Math.ceil(v.duration * 1000) + 1000;
      } finally {
        v.pause();
        v.removeAttribute("src");
        v.load();
        URL.revokeObjectURL(url);
      }
    }
    if (signal.aborted) throw new Error("cancel");
    return { ...stats.finish("file"), durationSec: Math.max(0, Math.round((offset - keep.length * 1000) / 1000)) };
  } finally {
    signal.removeEventListener("abort", stop);
    stop();
  }
}
