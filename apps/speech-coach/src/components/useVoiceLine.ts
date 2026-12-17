// 대사 한 묶음을 말하게 한다 — 음성 길이가 정해지면 말풍선을 그 길이에 맞춰 연다 (Bubbles audioMs).
import { useCallback, useEffect, useRef, useState } from "react";
import { speak, stopVoice, audioUnlocked } from "../lib/voice.ts";
import type { Settings } from "../lib/store.ts";

export function useVoiceLine(settings: Settings) {
  const [level, setLevel] = useState(0);
  const [audioMs, setAudioMs] = useState<number | null | undefined>(null); // undefined = 받는 중 · null = 소리 없음(글만)
  const [speaking, setSpeaking] = useState(false);
  const alive = useRef(true);
  useEffect(() => {
    alive.current = true;
    return () => {
      alive.current = false;
      stopVoice();
    };
  }, []);
  const play = useCallback(
    async (text: string, emotion: string, stage: number) => {
      if (!settings.voiceOn || !audioUnlocked()) return setAudioMs(null);
      setAudioMs(undefined);
      const p = await speak(text, emotion, stage, { on: settings.voiceOn, volume: settings.voiceVolume, browserFallback: settings.voiceBrowserFallback, bridgeUrl: settings.bridgeUrl }, (l) => alive.current && setLevel(l));
      if (!alive.current) return;
      if (!p) return setAudioMs(null);
      setAudioMs(p.durationMs);
      setSpeaking(true);
      await p.done;
      if (alive.current) setSpeaking(false);
    },
    [settings.voiceOn, settings.voiceVolume, settings.voiceBrowserFallback, settings.bridgeUrl],
  );
  return { level, audioMs, speaking, play };
}
