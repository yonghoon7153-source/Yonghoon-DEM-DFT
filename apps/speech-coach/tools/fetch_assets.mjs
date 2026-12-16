// MediaPipe wasm 을 public/ 으로 복사하고 얼굴 모델 (face_landmarker.task) 을 받는다.
// 둘 다 .gitignore — 저장소에 바이너리를 넣지 않기 위해서다.
// 못 하는 것: 오프라인에서 모델 받기 (실패하면 앱은 런타임에 Google 저장소 주소로 다시 시도한다).
import { cpSync, existsSync, mkdirSync, writeFileSync } from "node:fs";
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
    console.warn(`모델을 못 받았어요 (${e.message}) — 앱이 실행 중에 원격 주소로 다시 시도합니다.`);
  }
}
