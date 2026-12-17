import { serveSpeech } from "../../server/tts.mjs";

export function onRequest({ request, env }) {
  return serveSpeech(request, env);
}
