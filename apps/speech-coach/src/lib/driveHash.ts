import { Hold } from "./driveFiles.ts";

export const stopped = () => new DOMException("취소", "AbortError");

export function hashFile(blob: Blob, signal: AbortSignal): Promise<string> {
  if (signal.aborted) return Promise.reject(stopped());
  return new Promise((resolve, reject) => {
    const worker = new Worker(new URL("./driveHash.worker.ts", import.meta.url), { type: "module" });
    const finish = () => {
      clearTimeout(timer);
      signal.removeEventListener("abort", cancel);
      worker.terminate();
    };
    const cancel = () => {
      finish();
      reject(stopped());
    };
    const failure = () => {
      finish();
      reject(new Hold("integrity"));
    };
    const timer = setTimeout(failure, 120000);
    signal.addEventListener("abort", cancel, { once: true });
    worker.onerror = failure;
    worker.onmessage = ({ data }) => {
      if (typeof data !== "string" || !/^[a-f0-9]{64}$/.test(data)) return failure();
      finish();
      resolve(data);
    };
    worker.postMessage(blob);
  });
}
