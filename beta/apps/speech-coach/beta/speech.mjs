// Local preview adapter only. The Pages entry does not import this module or the clips.
import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import { Readable } from "node:stream";
import { serveSpeech } from "../server/tts.mjs";
import records from "./recordings.json" with { type: "json" };

export async function loadRecordings() {
  const files = new Map();
  for (const spec of records) {
    const bytes = await readFile(new URL("./audio/" + spec.id + ".mp3", import.meta.url));
    if (bytes.length !== spec.bytes || createHash("sha256").update(bytes).digest("hex") !== spec.sha256)
      throw Error("The preview recording does not match its approved digest");
    files.set(spec.id, bytes);
  }
  return ({ text, emotion, stage }) => {
    // Match the whole utterance. Never interpolate a name or substitute similar sentences.
    const plain = text.replace(/\[\[[^\]]+\]\]/g, " ").replace(/\s+/g, " ").trim();
    const spec = records.find(r => r.stage === stage && r.emotion === emotion && r.text === plain);
    return spec && files.get(spec.id);
  };
}

export function previewSpeech(env = {}, fetcher = fetch) {
  const bank = loadRecordings();
  return async (req, res, origin) => {
    const abort = new AbortController();
    res.once("close", () => { if (!res.writableEnded) abort.abort(); });
    try {
      // The listening origin is configured by the caller. Never trust forwarded Host for origin checks.
      const request = new Request(new URL("/api/tts", origin), {
        method: req.method, headers: req.headers, signal: abort.signal,
        ...(req.method === "POST" && { body: Readable.toWeb(req), duplex: "half" }),
      });
      const answer = await serveSpeech(request, env, fetcher, await bank);
      if (res.destroyed) return;
      res.writeHead(answer.status, Object.fromEntries(answer.headers));
      res.end(new Uint8Array(await answer.arrayBuffer()));
    } catch {
      if (!res.headersSent) res.writeHead(503, { "Content-Type": "application/json", "Cache-Control":"no-store" });
      res.end('{"ok":false,"code":"audio"}');
    } finally {
      if (!req.readableEnded) req.resume();
    }
  };
}
