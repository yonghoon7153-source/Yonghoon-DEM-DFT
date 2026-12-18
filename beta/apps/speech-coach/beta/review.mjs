// Local-only comparison server. No preview publication or production proxy.
import { createServer } from "node:http";
import { createReadStream, statSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { previewSpeech } from "./speech.mjs";

const host = "127.0.0.1", port = 3181;
const root = fileURLToPath(new URL("../dist/", import.meta.url));
const voice = previewSpeech({ TYPECAST_API_KEY: process.env.TYPECAST_API_KEY, TYPECAST_VOICE_ID: process.env.TYPECAST_VOICE_ID });
const types = {html:"text/html; charset=utf-8",js:"text/javascript",css:"text/css",svg:"image/svg+xml",webp:"image/webp",png:"image/png",woff2:"font/woff2",webmanifest:"application/manifest+json",json:"application/json",wasm:"application/wasm",mp4:"video/mp4"};
createServer((req,res)=>{
  res.setHeader("Cache-Control","private, no-store, no-transform");
  res.setHeader("X-Rehearsal-Build","R8.1-local");
  res.setHeader("X-Content-Type-Options","nosniff");
  res.setHeader("Content-Security-Policy","default-src 'self'; base-uri 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'wasm-unsafe-eval' blob:; img-src 'self' blob: data:; font-src 'self' data:; media-src 'self' blob: data:; connect-src 'self' blob: data:; worker-src 'self' blob:; frame-ancestors 'self'; object-src 'none'");
  const local = "http://" + host + ":" + port;
  let k;
  try { k = decodeURIComponent(new URL(req.url, local).pathname); }
  catch { res.writeHead(400).end(); return; }
  if (req.headers.host !== host+":"+port) return res.writeHead(403).end();
  if (k === "/api/tts") return voice(req,res,local);
  if (!["GET","HEAD"].includes(req.method)) return res.writeHead(405).end();
  if (k === "/api/config") return res.writeHead(200,{"content-type":"application/json"}).end('{"driveClientId":null}');
  const file=path.resolve(root,"."+(k==="/" ? "/index.html":k));
  if (!file.startsWith(root) || file.includes("\0") || !statSync(file,{throwIfNoEntry:false})?.isFile()) return res.writeHead(404).end();
  res.writeHead(200, {"content-type":types[path.extname(file).slice(1)]||"application/octet-stream","content-length":statSync(file).size});
  if (req.method === "HEAD") return res.end();
  createReadStream(file).on("error",()=>res.destroy()).pipe(res);
}).listen(port, host, ()=>console.log("Local candidate ready"));
