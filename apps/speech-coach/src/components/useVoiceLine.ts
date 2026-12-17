import { useCallback, useEffect, useRef, useState } from "react";
import { speak, stopVoice, audioUnlocked, type Playback } from "../lib/voice.ts";
import type { Settings } from "../lib/store.ts";

// 화면 소유권과 문장 번호를 함께 검사한다. 늦게 도착한 응답이 다음 문장의 표정이나 자막을 바꾸면 안 된다.
export function useVoiceLine({ voiceOn, voiceVolume, voiceBrowserFallback }: Settings) {
  const [index, setIndex] = useState(0);
  const [level, setLevel] = useState(0);
  const [pending, setPending] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [clip, setClip] = useState<Playback | null>(null);
  const generation = useRef(0);

  const stop = useCallback(() => {
    ++generation.current;
    stopVoice();
    setPending(false);
    setSpeaking(false);
    setLevel(0);
    setClip(null);
    setIndex(0);
  }, []);
  useEffect(() => {
    const pause = () => {
      if (document.hidden) stop();
    };
    document.addEventListener("visibilitychange", pause);
    window.addEventListener("pagehide", stop);
    return () => {
      document.removeEventListener("visibilitychange", pause);
      window.removeEventListener("pagehide", stop);
      ++generation.current;
      stopVoice();
    };
  }, [stop]);
  useEffect(() => {
    if (!voiceOn || voiceVolume === 0) stop();
  }, [voiceOn, voiceVolume, stop]);

  const play = useCallback(
    async (text: string, emotion: string, stage: number, bubbles?: string[]) => {
      stop();
      if (!voiceOn || !audioUnlocked() || voiceVolume <= 0 || !text.trim()) return;
      const id = generation.current;
      setPending(true);
      const p = await speak(
        text,
        emotion,
        stage,
        {
          on: voiceOn,
          volume: voiceVolume,
          browserFallback: voiceBrowserFallback,
          bubbles,
        },
        (value) => {
          if (id === generation.current) setLevel(value);
        },
      );
      if (id !== generation.current) return;
      setPending(false);
      if (!p) return;
      setClip(p);
      setSpeaking(true);
      const timers = p.offsets.slice(1).map((when, i) =>
        window.setTimeout(() => {
          if (id === generation.current) setIndex(i + 1);
        }, when),
      );
      await p.done;
      timers.forEach(clearTimeout);
      if (id === generation.current) {
        setLevel(0);
        setSpeaking(false);
      }
    },
    [voiceOn, voiceVolume, voiceBrowserFallback, stop],
  );
  const talking = speaking && (clip?.source !== "typecast" || level > 0.055);
  return {
    level,
    pending,
    speaking,
    play,
    stop,
    talking,
    index,
    setIndex,
    source: clip?.source,
    audioMs: clip?.durationMs ?? null,
    offsets: clip?.offsets,
  };
}
