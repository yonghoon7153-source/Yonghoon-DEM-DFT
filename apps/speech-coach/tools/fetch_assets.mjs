// MediaPipe wasm 을 public/ 으로 복사하고 얼굴 모델 (face_landmarker.task) 을 받는다.
// 둘 다 .gitignore — 저장소에 바이너리를 넣지 않기 위해서다.
// 로컬에서는 모델 없이도 실행할 수 있다. Pages에서는 누락된 모델 대신 SPA HTML이 내려오므로 빌드에서 검사한다.
import { createHash } from "node:crypto";
import { cpSync, existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const wasmSrc = join(root, "node_modules/@mediapipe/tasks-vision/wasm");
const wasmDst = join(root, "public/mediapipe/wasm");
const modelDst = join(root, "public/models/face_landmarker.task");
const MODEL_URL =
  "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task";

if (existsSync(wasmSrc)) {
  mkdirSync(wasmDst, { recursive: true });
  cpSync(wasmSrc, wasmDst, { recursive: true });
  console.log("wasm → public/mediapipe/wasm");
}
if (!existsSync(modelDst)) {
  try {
    const r = await fetch(MODEL_URL);
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    mkdirSync(dirname(modelDst), { recursive: true });
    writeFileSync(modelDst, Buffer.from(await r.arrayBuffer()));
    console.log("model → public/models/face_landmarker.task");
  } catch (e) {
    if (process.argv.includes("--required")) throw e;
    console.warn(`모델을 못 받았어요 (${e.message}). 시선 측정을 쓰려면 node tools/fetch_assets.mjs 를 다시 실행하세요.`);
  }
}

if (process.argv.includes("--required")) {
  // 위 float16/1 모델을 갱신할 때 함께 교체한다.
  const hash = createHash("sha256").update(readFileSync(modelDst)).digest("hex");
  if (hash !== "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff") {
    throw new Error("face_landmarker.task 체크섬 불일치");
  }
  for (const name of ["vision_wasm_internal", "vision_wasm_module_internal"]) {
    for (const ext of ["js", "wasm"]) {
      const file = join(wasmDst, `${name}.${ext}`);
      if (!statSync(file).size) throw new Error(`비어 있는 MediaPipe 파일 ${file}`);
    }
  }
}
