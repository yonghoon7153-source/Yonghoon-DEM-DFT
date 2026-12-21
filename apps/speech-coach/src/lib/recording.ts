// 녹화 형식은 제조사 이름이 아닌 실제 인코더와 재생기 지원 여부로 고른다.
const FORMATS = {
  video: ["video/webm;codecs=vp8,opus", "video/mp4;codecs=avc1.42E01E,mp4a.40.2", "video/webm", "video/mp4", "video/webm;codecs=vp9,opus"],
  silent: ["video/webm;codecs=vp8", "video/mp4;codecs=avc1.42E01E", "video/webm", "video/mp4"],
  audio: ["audio/webm;codecs=opus", "audio/mp4;codecs=mp4a.40.2", "audio/webm", "audio/mp4", "audio/ogg;codecs=opus"],
};

export const RECORD_UNSUPPORTED = "이 브라우저는 녹화를 지원하지 않아요. 측정은 계속돼요. 녹화하려면 최신 Safari나 Chrome에서 열어 주세요.";
export const RECORD_FAILED = "녹화 파일을 만들지 못했어요. 기기 여유 공간을 확인하거나 기본 카메라 앱을 이용해 주세요.";
export const STORAGE_FAILED = "파일을 저장하지 못했어요. 기기 여유 공간과 사이트 데이터 허용 여부를 확인해 주세요. 다음에는 녹화를 끄고 연습할 수도 있어요.";
export const PLAYBACK_FAILED = "이 브라우저에서 파일을 재생할 수 없어요. 내려받아 기기 동영상 앱이나 다른 브라우저에서 열어 보세요.";

export function fileExtension(type: string) {
  if (type.includes("mp4")) return type.startsWith("audio/") ? "m4a" : "mp4";
  if (type.includes("ogg")) return "ogg";
  return type.includes("webm") ? "webm" : "bin";
}

function supportedFormats(video: boolean, audio: boolean) {
  const formats = FORMATS[video ? audio ? "video" : "silent" : "audio"];
  if (typeof MediaRecorder.isTypeSupported !== "function") return [];
  const playable: string[] = [], other: string[] = [];
  for (const mime of formats) {
    try {
      if (!MediaRecorder.isTypeSupported(mime)) continue;
      const player = typeof document === "undefined" ? undefined : document.createElement(video ? "video" : "audio");
      (player?.canPlayType?.(mime) === "" ? other : playable).push(mime);
    } catch { /* 다음 형식 또는 브라우저 기본값 */ }
  }
  return playable.concat(other);
}

export type Recorder = { done: Promise<Blob | null>; stop(): void };

export function beginRecording(stream: MediaStream, warn: (message: string) => void): Recorder | null {
  if (typeof MediaRecorder !== "function") {
    warn(RECORD_UNSUPPORTED);
    return null;
  }
  const video = stream.getVideoTracks().length > 0;
  const audio = stream.getAudioTracks().length > 0;
  // 일부 iOS 버전은 isTypeSupported가 없거나 true를 돌려준 형식도 start에서 거절한다.
  for (const mime of [...supportedFormats(video, audio), undefined]) {
    let rec: MediaRecorder;
    try {
      rec = mime ? new MediaRecorder(stream, {
        mimeType: mime,
        ...(video ? { videoBitsPerSecond: 600_000 } : {}),
        ...(audio ? { audioBitsPerSecond: 48_000 } : {}),
      }) : new MediaRecorder(stream);
    } catch { continue; }

    const chunks: Blob[] = [];
    let resolve!: (file: Blob | null) => void;
    const done = new Promise<Blob | null>((accept) => { resolve = accept; });
    let ended = false;
    let timeout: ReturnType<typeof setTimeout> | undefined;
    const complete = (ok: boolean) => {
      if (ended) return;
      ended = true;
      clearTimeout(timeout);
      rec.onstop = rec.onerror = rec.ondataavailable = null;
      let blob: Blob | null = null;
      if (ok && chunks.length) {
        const type = chunks[0].type || rec.mimeType || mime || "application/octet-stream";
        try { blob = new Blob(chunks, { type }); } catch { /* 메모리 부족 */ }
      }
      chunks.length = 0;
      resolve(blob);
      if (!blob) warn(RECORD_FAILED);
    };
    rec.ondataavailable = (event) => { if (event.data?.size) chunks.push(event.data); };
    rec.onstop = () => complete(true);
    rec.onerror = () => complete(false);
    try {
      if (mime) rec.start(5000);
      else rec.start();
    } catch {
      rec.onstop = rec.onerror = rec.ondataavailable = null;
      if (rec.state === "recording") try { rec.stop(); } catch { /* 다음 형식 */ }
      continue;
    }
    return {
      done,
      stop() {
        if (ended || timeout !== undefined) return;
        // 트랙이 먼저 끊겼으면 이미 inactive여도 마지막 dataavailable과 stop을 기다린다.
        timeout = setTimeout(() => complete(false), 6000);
        try { if (rec.state !== "inactive") rec.stop(); } catch { complete(false); }
      },
    };
  }
  warn("이 기기와 맞는 녹화 형식을 찾지 못했어요. 측정은 계속돼요. Safari 또는 Chrome에서 다시 시도해 주세요.");
  return null;
}
