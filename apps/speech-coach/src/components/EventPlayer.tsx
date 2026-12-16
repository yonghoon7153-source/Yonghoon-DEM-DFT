// 이벤트 재생 — 배경 모드(장면 그림) / 무배경 모드(컷아웃 + 어둡게 + 효과). 규칙 = docs/05_event_system.md §3·§5.
// 장면 그림이 없으면: 장면 → 컷아웃+어둡게 → SVG 자리표시+그라데이션 (조용히 멈추지 않는다).

import { useEffect, useMemo, useState } from "react";
import type { EventScript, EventLineSay } from "../lib/events.ts";
import { clampChoiceAffinity } from "../lib/events.ts";
import Mascot from "./Mascot.tsx";
import { toEmotion } from "../lib/mascotKeys.ts";
import { typingMs, applyJosa } from "../lib/dialogue.ts";
import { useVoiceLine } from "./useVoiceLine.ts";
import type { Settings } from "../lib/store.ts";

export interface EventResult {
  choiceAffinity: number;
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
  const [i, setI] = useState(0);
  const [typing, setTyping] = useState(false);
  const [aff, setAff] = useState(0);
  const [flags, setFlags] = useState<string[]>([]);
  const [sceneOk, setSceneOk] = useState<Record<string, boolean>>({});
  const labels = useMemo(() => Object.fromEntries(ev.lines.map((l, k) => [l.label, k]).filter(([l]) => l)), [ev]);
  const line = ev.lines[i];
  const scenes = ev.stage?.scenes ?? [];
  const lastSay = [...ev.lines.slice(0, i + 1)].reverse().find((l) => (l as EventLineSay).speaker) as EventLineSay | undefined;
  const sceneFile = ev.stage?.mode === "scene" && scenes.length ? scenes[Math.min(lastSay?.scene ?? 0, scenes.length - 1)] : null;

  useEffect(() => {
    for (const f of scenes) {
      const img = new Image();
      img.onload = () => setSceneOk((s) => ({ ...s, [f]: true }));
      img.onerror = () => setSceneOk((s) => ({ ...s, [f]: false }));
      img.src = `scenes/${f}`;
    }
  }, [ev.id]); // eslint-disable-line react-hooks/exhaustive-deps

  const fill = (t: string) => applyJosa(t.replace(/\{name\}/g, name));
  const v = useVoiceLine(settings);
  useEffect(() => {
    if (!line || (line as any).type === "choice") return;
    const say = line as EventLineSay;
    if (say.speaker === "yongsuni") void v.play(fill(say.voice ?? say.text), toEmotion(say.emotion), stage);
    const ms = typingMs(say.text, say.typing ?? "normal");
    if (!ms || reduced) return setTyping(false);
    setTyping(true);
    const t = setTimeout(() => setTyping(false), ms);
    return () => clearTimeout(t);
  }, [i]); // eslint-disable-line react-hooks/exhaustive-deps

  const finish = (skipped: boolean) => onClose({ choiceAffinity: replay ? 0 : aff, flags: replay ? [] : flags, skipped });
  const go = (target?: string) => {
    if (target === "end") return finish(false);
    const n = target && labels[target] !== undefined ? (labels[target] as number) : i + 1;
    if (n >= ev.lines.length) finish(false);
    else setI(n);
  };

  const hasScene = sceneFile && sceneOk[sceneFile];

  return (
    <div className={`event${hasScene ? " scene-mode" : " overlay-mode"}${reduced ? " reduced" : ""}`} role="dialog" aria-label={ev.title}>
      {hasScene ? (
        <img className="event-bg" src={`scenes/${sceneFile}`} alt="" style={{ transform: reduced ? undefined : `scale(${Math.min(ev.stage?.zoom ?? 1.05, 1.1)})` }} />
      ) : (
        <div className="event-bg gradient" />
      )}
      {!hasScene && (
        <div className="event-cutout">
          <Mascot emotion={toEmotion(lastSay?.emotion)} size={220} talking={typing || v.speaking} level={v.level} reduced={reduced} />
        </div>
      )}
      {ev.stage?.fx && ev.stage.fx !== "none" && !reduced && <div className={`fx fx-${ev.stage.fx}`} aria-hidden="true" />}
      <button className="event-skip" onClick={() => finish(true)}>
        {replay ? "닫기" : "건너뛰기"}
      </button>
      <div className="event-box" onClick={() => line && (line as any).type !== "choice" && (typing ? setTyping(false) : go((line as EventLineSay).goto))}>
        {line && (line as any).type === "choice" ? (
          <div className="choices">
            {(line as any).prompt && <p className="event-prompt">{fill((line as any).prompt)}</p>}
            {(line as any).options.map((o: any, k: number) => (
              <button
                key={k}
                className="btn"
                onClick={(e) => {
                  e.stopPropagation();
                  setAff((a) => a + clampChoiceAffinity(o.affinity));
                  if (o.setFlag) setFlags((f) => [...f, o.setFlag]);
                  go(o.goto);
                }}
              >
                {fill(o.label)}
              </button>
            ))}
          </div>
        ) : line ? (
          <>
            {(line as EventLineSay).speaker === "yongsuni" && <p className="event-speaker">용순이</p>}
            {typing ? (
              <p className="bubble typing" aria-label="입력 중">
                <span />
                <span />
                <span />
              </p>
            ) : (
              <p className={(line as EventLineSay).speaker === "narration" ? "event-narr" : "event-text"}>{fill((line as EventLineSay).text)}</p>
            )}
            <p className="event-hint">탭해서 넘기기</p>
          </>
        ) : null}
      </div>
    </div>
  );
}
