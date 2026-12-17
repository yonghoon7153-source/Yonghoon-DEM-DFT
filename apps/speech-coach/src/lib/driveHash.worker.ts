import { sha256 } from "@noble/hashes/sha2.js";
import { bytesToHex } from "@noble/hashes/utils.js";

// 큰 녹화 파일을 한 번에 ArrayBuffer로 펼치지 않는다.
self.onmessage = async ({ data }: MessageEvent<Blob>) => {
  const hash = sha256.create();
  try {
    for (let i = 0; i < data.size; i += 1024 * 1024) {
      const chunk = await data.slice(i, i + 1024 * 1024).arrayBuffer();
      hash.update(new Uint8Array(chunk));
    }
    self.postMessage(bytesToHex(hash.digest()));
  } catch {
    self.postMessage(null);
  }
};
