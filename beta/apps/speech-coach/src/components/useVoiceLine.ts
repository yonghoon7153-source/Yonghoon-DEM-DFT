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
  const [unavailable, setUnavailable] = useState(false);
  // 음량은 리그가 그릴 때 읽는다. 파형 한 칸마다 리포트 전체를 렌더링하지 않는다.
  const lips = useRef({ current: 0, round: 0, aperture: 1 });
  const level = lips.current;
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
    setUnavailable(false);
    level.current = 0;
  }, [cancel]);
  // 숨김·읽기 중단은 이미 읽은 줄에 머문다. 이벤트를 처음으로 돌리거나 입을 다시 움직이지 않는다.
  const halt = useCallback(() => {
    cancel();
    level.current = 0;
    setCue((c) => (c.visible == null ? c : { ...c, phase: "done", visible: Math.max(1, c.visible) }));
  }, [cancel]);
  useEffect(() => {
    const pause = () => {
      if (document.hidden) halt();
    };
    document.addEventListener("visibilitychange", pause);
    window.addEventListener("pagehide", halt);
    return () => {
      document.removeEventListener("visibilitychange", pause);
      window.removeEventListener("pagehide", halt);
      cancel();
    };
  }, [cancel, halt]);
  useEffect(() => {
    // 음소거 상태로 기록을 열면 말풍선이 이미 마지막 줄을 가리킨다.
    // 취소할 재생이 없을 때 stop()으로 그 표정을 첫 줄로 되돌리지 않는다.
    if ((!voiceOn || voiceVolume <= 0) && active.current) stop();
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
        onLevel(value, round = 0, aperture = 1) {
          if (active.current !== run) return;
          level.current = value;
          level.round = round;
          level.aperture = aperture;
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
        level.current = 0;
        setUnavailable(!completed);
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
    voiceLevel: cue.visible === null ? undefined : level,
    pending: cue.phase === "pending",
    speaking: cue.phase === "playing",
    index: cue.index,
    visible: cue.visible,
    source: cue.source,
    unavailable,
    setIndex,
    play,
    playLines,
    stop,
    halt,
  };
}
