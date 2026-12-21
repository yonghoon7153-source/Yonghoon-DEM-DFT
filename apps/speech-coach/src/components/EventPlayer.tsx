import { wardrobeFor } from "../lib/wardrobe.ts";
// 이벤트 재생 — 배경 모드(장면 그림) / 무배경 모드(컷아웃 + 어둡게 + 효과). 규칙 = docs/05_event_system.md `3·`5.
// 장면 그림이 없으면: 장면 → 컷아웃+어둡게 → SVG 자리표시+그라데이션 (조용히 멈추지 않는다).

import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import type { EventScript, EventLineSay } from "../lib/events.ts";
import { MemoryClip } from "./MemoryAlbum.tsx";
import Mascot from "./Mascot.tsx";
import { eventLines } from "../lib/eventSpeech.ts";
import { toEmotion } from "../lib/mascotKeys.ts";
import { typingMs, applyJosa, nameForLine } from "../lib/dialogue.ts";
import { useVoiceLine } from "./useVoiceLine.ts";
import type { Settings } from "../lib/store.ts";

export interface EventResult {
  flags: string[];
  skipped: boolean;
}

export default function EventPlayer({
  ev,
  name,
  reduced,
  replay,
  onClose,
  settings,
  stage = 1,
}: {
  settings: Settings;
  stage?: number;
  ev: EventScript;
  name: string;
  reduced: boolean;
  replay?: boolean;
  onClose: (r: EventResult) => void;
}) {
  const [start, setI] = useState(0);
  const v = useVoiceLine(settings);
  const i = start + v.index;
  const script = useMemo(() => eventLines(ev.lines, start, name), [ev, start, name]);
  const [typing, setTyping] = useState(false);
  const [flags, setFlags] = useState<string[]>([]);
  const [sceneOk, setSceneOk] = useState<Record<string, boolean>>({});
  const labels = useMemo(() => {
    const index = new Map<string, number>();
    ev.lines.forEach((line, i) => { if (line.label) index.set(line.label, i); });
    return index;
  }, [ev]);
  const line = ev.lines[i];
  const scenes = ev.stage?.scenes ?? [];
  const lastSay = [...ev.lines.slice(0, i + 1)].reverse().find((l): l is EventLineSay => l.type !== "choice");
  const dialog = useRef<HTMLDialogElement>(null);
  const sceneFile = ev.stage?.mode === "scene" && scenes.length ? scenes[Math.min(lastSay?.scene ?? 0, scenes.length - 1)] : null;

  useLayoutEffect(() => {
    const el = dialog.current!;
    if (typeof el.showModal === "function") {
      try {
        el.showModal();
        return () => el.close();
      } catch { /* 오래된 브라우저는 화면을 덮는 대화창으로 대체 */ }
    }
    el.setAttribute("open", "");
    return () => el.removeAttribute("open");
  }, []);
  useLayoutEffect(() => {
    // 선택지 직전에는 묶음에만 초점을 둔다. 연속 Enter로 동의가 선택되지 않는다.
    dialog.current?.querySelector<HTMLElement>(".event-box")?.focus({ preventScroll: true });
  }, [i]);

  useEffect(() => {
    for (const f of scenes) {
      const img = new Image();
      img.onload = () => setSceneOk((s) => ({ ...s, [f]: true }));
      img.onerror = () => setSceneOk((s) => ({ ...s, [f]: false }));
      img.src = `scenes/${f}`;
    }
  }, [ev.id]); // eslint-disable-line react-hooks/exhaustive-deps

  const fill = (t: string) => applyJosa(t.replace(/\{name\}/g, () => nameForLine(t, name)));
  const showingTyping = v.visible === null ? typing : v.visible === 0 && typing;
  useLayoutEffect(() => {
    const say = ev.lines[start];
    if (!say || say.type === "choice") return setTyping(false);
    if (say.speaker === "yongsuni") v.playLines(script, stage);
    const ms = typingMs(say.text, say.typing ?? "normal");
    if (!ms || reduced) return setTyping(false);
    setTyping(true);
    const t = setTimeout(() => setTyping(false), ms);
    return () => clearTimeout(t);
  }, [start]); // eslint-disable-line react-hooks/exhaustive-deps

  const finish = (skipped: boolean, chosen = flags) => {
    v.stop();
    onClose({ flags: replay || skipped ? [] : chosen, skipped });
  };
  const go = (target?: string, chosen = flags) => {
    v.stop();
    if (target === "end") return finish(false, chosen);
    const n = target ? labels.get(target) ?? i + 1 : i + 1;
    if (n >= ev.lines.length) finish(false, chosen);
    else setI(n);
  };

  const film = lastSay?.speaker === "narration" && ev.film;
  const hasScene = sceneFile && sceneOk[sceneFile];

  return (
    <dialog role="dialog" aria-modal="true" ref={dialog} onCancel={e => { e.preventDefault(); finish(true); }} className={`event${hasScene ? " scene-mode" : " overlay-mode"}${reduced ? " reduced" : ""}${film ? " with-memory" : ""}`} aria-label={ev.title}>
      {hasScene ? (
        <img className="event-bg" src={`scenes/${sceneFile}`} alt="" style={{ transform: reduced ? undefined : `scale(${Math.min(ev.stage?.zoom ?? 1.05, 1.1)})` }} />
      ) : (
        <div className="event-bg gradient" />
      )}
      {film && <div className="memory-screen"><MemoryClip title={ev.title} film={film} auto={!reduced}/></div>}
      {!hasScene && !film && (
        <div className="event-cutout">
          <Mascot outfit={wardrobeFor(stage, "home")} emotion={v.pending ? "idle" : toEmotion(lastSay?.emotion)} size={220}
            afterLine={v.visible !== null && !v.pending && !v.speaking}
            nextEmotion={v.pending ? toEmotion(lastSay?.emotion) : v.speaking && script[v.index+1] ? toEmotion(script[v.index+1].emotion) : undefined}
            talking={typing && v.visible === null && lastSay?.speaker === "yongsuni"} voiceLevel={v.voiceLevel} reduced={reduced} />
        </div>
      )}
      {ev.stage?.fx && ev.stage.fx !== "none" && !reduced && <div className={`fx fx-${ev.stage.fx}`} aria-hidden="true" />}
      <button className="event-skip" onClick={() => finish(true)}>
        {replay ? "닫기" : "건너뛰기"}
      </button>
      {line?.type === "choice" ? (
        <div className="event-box choices" role="group" tabIndex={-1} aria-label={line.prompt ? fill(line.prompt) : "답 고르기"}>
          {line.prompt && <p className="event-prompt">{fill(line.prompt)}</p>}
          {line.options.map((o, k) => (
            <button
              key={k}
              className="btn"
              onClick={() => {
                const chosen = o.setFlag ? [...flags,o.setFlag] : flags;
                setFlags(chosen);
                go(o.goto,chosen);
              }}
            >
              {fill(o.label)}
            </button>
          ))}
        </div>
      ) : line ? (
        <button type="button" className="event-box event-next" aria-live="polite"
          onClick={() => { if (showingTyping) setTyping(false); else go(line.goto); }}>
          {line.speaker === "yongsuni" && <span className="event-speaker">용순이</span>}
          {showingTyping ? (
            <span className="bubble typing" aria-label="입력 중">
              <span /><span /><span />
            </span>
          ) : (
            <span className={line.speaker === "narration" ? "event-narr" : "event-text"}>{fill(line.text)}</span>
          )}
          <span className="event-hint">{showingTyping ? "문장 보기" : "다음"}</span>
        </button>
      ) : null}
    </dialog>
  );
}
