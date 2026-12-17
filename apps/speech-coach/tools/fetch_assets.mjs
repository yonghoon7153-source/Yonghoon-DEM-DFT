// MediaPipe wasm 을 public/ 으로 복사하고 얼굴·자세 모델 을 받는다.
// 둘 다 .gitignore — 저장소에 바이너리를 넣지 않기 위해서다.
// 로컬에서는 모델 없이도 실행할 수 있다. Pages에서는 누락된 모델 대신 SPA HTML이 내려오므로 빌드에서 검사한다.
import { createHash } from "node:crypto";
import { cpSync, existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const wasmSrc = join(root, "node_modules/@mediapipe/tasks-vision/wasm");
const wasmDst = join(root, "public/mediapipe/wasm");
const models = [
  ["face_landmarker", "face_landmarker", "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff"],
  ["pose_landmarker", "pose_landmarker_lite", "59929e1d1ee95287735ddd833b19cf4ac46d29bc7afddbbf6753c459690d574a"],
];

if (existsSync(wasmSrc)) {
  mkdirSync(wasmDst, { recursive: true });
  cpSync(wasmSrc, wasmDst, { recursive: true });
  console.log("wasm → public/mediapipe/wasm");
}
for (const [family,model,expected] of models) {
  const modelDst = join(root, "public/models", model + ".task");
  const valid = (data) => createHash("sha256").update(data).digest("hex") === expected;
  if (existsSync(modelDst) && valid(readFileSync(modelDst))) continue;
  try {
    const url = `https://storage.googleapis.com/mediapipe-models/${family}/${model}/float16/1/${model}.task`;
    const r = await fetch(url,{signal:AbortSignal.timeout(60000)});
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    const data=Buffer.from(await r.arrayBuffer());
    if (!valid(data)) throw new Error(`${model}.task 체크섬 불일치`);
    mkdirSync(dirname(modelDst), { recursive: true });
    writeFileSync(modelDst, data);
    console.log(`model → public/models/${model}.task`);
  } catch (e) {
    if (process.argv.includes("--required")) throw e;
    console.warn(`${model} 다운로드 실패. 영상 측정 전에 node tools/fetch_assets.mjs 를 다시 실행하세요.`);
  }
}

if (process.argv.includes("--required")) {
  for (const name of ["vision_wasm_internal", "vision_wasm_module_internal"]) {
    for (const ext of ["js", "wasm"]) {
      const file = join(wasmDst, `${name}.${ext}`);
      if (!statSync(file).size) throw new Error(`비어 있는 MediaPipe 파일 ${file}`);
    }
  }
}
