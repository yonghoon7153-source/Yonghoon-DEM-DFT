import { useCallback, useEffect, useRef, useState } from "react";
import { playVoiceLines, type VoiceRun, type VoiceSource } from "../lib/voice.ts";
import type { VoiceLine } from "../lib/voicePacing.ts";
import type { Settings } from "../lib/store.ts";

type Cue = {
  index: number;
  visible: number | null; // null은 일반 텍스트 재생. 음성 중에는 화면 타이머를 쓰지 않는다.
  phase: "idle" | "pending" | "playing" | "done";
  source?: VoiceSource;
};
const idle: Cue = { index: 0, visible: null, phase: "idle" };

export function useVoiceLine({ voiceOn, voiceVolume, voiceBrowserFallback }: Settings) {
  const [cue, setCue] = useState<Cue>(idle);
  const [level, setLevel] = useState(0);
  const active = useRef<VoiceRun | null>(null);
  const reveal = useRef(0);
  const cancel = useCallback(() => {
    clearTimeout(reveal.current);
    active.current?.stop();
    active.current = null;
  }, []);
  const stop = useCallback(() => {
    cancel();
    setCue(idle);
    setLevel(0);
  }, [cancel]);
  useEffect(() => {
    const pause = () => {
      if (document.hidden) stop();
    };
    document.addEventListener("visibilitychange", pause);
    window.addEventListener("pagehide", stop);
    return () => {
      document.removeEventListener("visibilitychange", pause);
      window.removeEventListener("pagehide", stop);
      cancel();
    };
  }, [cancel, stop]);
  useEffect(() => {
    if (!voiceOn || voiceVolume <= 0) stop();
  }, [voiceOn, voiceVolume, stop]);

  const playLines = useCallback(
    (lines: readonly VoiceLine[], stage: number) => {
      stop();
      if (!voiceOn || !lines.length) return;
      const run = playVoiceLines(lines, stage, {
        volume: voiceVolume,
        browserFallback: voiceBrowserFallback,
        onStart(index, source) {
          if (active.current !== run) return;
          clearTimeout(reveal.current);
          setCue({ index, visible: index + 1, phase: "playing", source });
        },
        onLevel(value) {
          if (active.current === run) setLevel(value);
        },
      });
      if (!run) return;
      active.current = run;
      setCue({ index: 0, visible: 0, phase: "pending" });
      // 처음만 예외. 합성이 느리면 첫 말풍선을 먼저 읽게 하고 다음 줄은 반드시 실제 시작을 기다린다.
      reveal.current = window.setTimeout(() => {
        if (active.current === run) setCue((c) => (c.phase === "pending" ? { ...c, visible: 1 } : c));
      }, 320);
      void run.done.then((completed) => {
        if (active.current !== run) return;
        clearTimeout(reveal.current);
        active.current = null;
        setLevel(0);
        setCue((c) =>
          completed
            ? { ...c, phase: "done", visible: lines.length, index: lines.length - 1 }
            : c.phase === "pending"
              ? idle
              : { ...c, phase: "done", visible: lines.length },
        );
      });
    },
    [voiceOn, voiceVolume, voiceBrowserFallback, stop],
  );
  const play = useCallback(
    (text: string, emotion: string, stage: number) => {
      playLines(text.trim() ? [{ text, emotion }] : [], stage);
    },
    [playLines],
  );
  const setIndex = useCallback((index: number) => {
    setCue((c) => (c.visible === null && c.index !== index ? { ...c, index } : c));
  }, []);
  return {
    level,
    pending: cue.phase === "pending",
    speaking: cue.phase === "playing",
    talking: cue.phase === "playing" && level > 0.055,
    index: cue.index,
    visible: cue.visible,
    source: cue.source,
    setIndex,
    play,
    playLines,
    stop,
  };
}
