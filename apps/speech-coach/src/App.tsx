import { useCallback, useEffect, useMemo, useState } from "react";
import { load, save, type AppData } from "./lib/store.ts";
import { applyDecay, currentStreak, practiceDays, stageFor, temperature, ymd, daysSinceLast } from "./lib/habit.ts";
import { loadEvents, pickEvents, type EventScript, type EventContext } from "./lib/events.ts";
import EventPlayer, { type EventResult } from "./components/EventPlayer.tsx";
import Home from "./screens/Home.tsx";
import Live from "./screens/Live.tsx";
import Report from "./screens/Report.tsx";
import History from "./screens/History.tsx";
import Tips from "./screens/Tips.tsx";
import Settings from "./screens/Settings.tsx";
import { unlockAudio } from "./lib/voice.ts";

export type Route =
  | { name: "home" }
  | { name: "live"; missionId?: string }
  | { name: "report"; id: string; fresh?: boolean }
  | { name: "history" }
  | { name: "tips"; focus?: string }
  | { name: "settings" };

export interface AppApi {
  data: AppData;
  update: (fn: (d: AppData) => AppData) => void;
  go: (r: Route) => void;
  today: string;
  reduced: boolean;
  events: EventScript[];
  playEvent: (e: EventScript, replay?: boolean) => void;
  eventContext: (point: "home" | "report", extra?: Partial<EventContext>) => EventContext;
}

function useReducedMotion(pref: "system" | "on" | "off"): boolean {
  const [sys, setSys] = useState(() => window.matchMedia?.("(prefers-reduced-motion: reduce)").matches ?? false);
  useEffect(() => {
    const m = window.matchMedia?.("(prefers-reduced-motion: reduce)");
    const f = () => setSys(m.matches);
    m?.addEventListener?.("change", f);
    return () => m?.removeEventListener?.("change", f);
  }, []);
  return pref === "on" ? true : pref === "off" ? false : sys;
}

export default function App() {
  const today = ymd(new Date());
  const [data, setData] = useState<AppData>(() => {
    const d = load();
    return { ...d, habit: applyDecay(d.habit, today) };
  });
  const [route, setRoute] = useState<Route>({ name: "home" });
  const [events, setEvents] = useState<EventScript[]>([]);
  const [playing, setPlaying] = useState<{ ev: EventScript; replay: boolean } | null>(null);
  const reduced = useReducedMotion(data.settings.reduceMotion);

  useEffect(() => save(data), [data]);
  useEffect(() => {
    // 모바일 자동재생 정책 — 첫 터치에서 오디오를 연다
    const f = () => unlockAudio();
    window.addEventListener("pointerdown", f, { once: true });
    return () => window.removeEventListener("pointerdown", f);
  }, []);
  useEffect(() => {
    loadEvents("events/").then(({ events, errors }) => {
      setEvents(events);
      setData((d) => ({ ...d, eventErrors: errors }));
    });
  }, []);

  const update = useCallback((fn: (d: AppData) => AppData) => setData((d) => fn(d)), []);
  const go = useCallback((r: Route) => {
    setRoute(r);
    window.scrollTo(0, 0);
  }, []);

  const eventContext = useCallback(
    (point: "home" | "report", extra?: Partial<EventContext>): EventContext => {
      const days = practiceDays(data.sessions);
      return {
        now: new Date(),
        stage: stageFor(data.habit.affinity).level,
        temperature: temperature(days, today),
        unlocked: data.habit.unlocked,
        seen: data.seenEvents,
        daysAway: daysSinceLast(data.habit, today),
        newStageReached: null,
        streak: currentStreak(days, today),
        affinity: data.habit.affinity,
        milestones: {},
        point,
        ...extra,
      };
    },
    [data, today],
  );

  const playEvent = useCallback((ev: EventScript, replay = false) => setPlaying({ ev, replay }), []);

  // 홈 진입 이벤트 — 하루 한 번 · 라이브 중 절대 없음
  useEffect(() => {
    if (route.name !== "home" || !events.length || playing || data.flags[`homeEvent:${today}`]) return;
    const { show } = pickEvents(events, eventContext("home"));
    if (show) {
      setData((d) => ({ ...d, flags: { ...d.flags, [`homeEvent:${today}`]: true } }));
      setPlaying({ ev: show, replay: false });
    }
  }, [route.name, events]); // eslint-disable-line react-hooks/exhaustive-deps

  const closeEvent = (r: EventResult) => {
    const p = playing!;
    setPlaying(null);
    if (p.replay) return;
    update((d) => {
      const gain = Math.max(0, (p.ev.rewards?.affinity ?? 0) + r.choiceAffinity);
      const unlock = (p.ev.rewards?.unlock ?? []).filter((u) => !d.habit.unlocked.includes(u));
      return {
        ...d,
        seenEvents: { ...d.seenEvents, [p.ev.id]: today },
        flags: { ...d.flags, ...Object.fromEntries(r.flags.map((f) => [f, true])) },
        memoryFacts: p.ev.rewards?.memoryFact ? [...d.memoryFacts, { text: p.ev.rewards.memoryFact, uses: 0, at: today }] : d.memoryFacts,
        habit: {
          ...d.habit,
          affinity: d.habit.affinity + gain,
          unlocked: [...d.habit.unlocked, ...unlock],
          log: gain ? [...d.habit.log, { date: today, delta: gain, reason: `이벤트 ${p.ev.title}` }] : d.habit.log,
        },
      };
    });
  };

  const api: AppApi = useMemo(
    () => ({ data, update, go, today, reduced, events, playEvent, eventContext }),
    [data, update, go, today, reduced, events, playEvent, eventContext],
  );

  const tab = route.name === "report" || route.name === "settings" ? (route.name === "settings" ? "home" : "history") : route.name;

  return (
    <div className={`app${reduced ? " reduce-motion" : ""}`}>
      <main className={`screen screen-${route.name}`}>
        {route.name === "home" && <Home app={api} />}
        {route.name === "live" && <Live app={api} missionId={route.missionId} />}
        {route.name === "report" && <Report app={api} id={route.id} fresh={!!route.fresh} />}
        {route.name === "history" && <History app={api} />}
        {route.name === "tips" && <Tips focus={route.focus} />}
        {route.name === "settings" && <Settings app={api} />}
      </main>
      {route.name !== "live" && (
        <nav className="tabbar" aria-label="화면 바꾸기">
          {(
            [
              ["home", "홈"],
              ["live", "연습"],
              ["history", "기록"],
              ["tips", "팁북"],
            ] as const
          ).map(([k, label]) => (
            <button key={k} className={tab === k ? "on" : ""} aria-current={tab === k ? "page" : undefined} onClick={() => go({ name: k } as Route)}>
              <Icon name={k} />
              <span>{label}</span>
            </button>
          ))}
        </nav>
      )}
      {playing && <EventPlayer ev={playing.ev} settings={data.settings} stage={stageFor(data.habit.affinity).level} name={data.settings.name} reduced={reduced} replay={playing.replay} onClose={closeEvent} />}
    </div>
  );
}

function Icon({ name }: { name: string }) {
  const d: Record<string, string> = {
    home: "M4 11 12 4l8 7v9h-5v-6H9v6H4z",
    live: "M12 3a3 3 0 0 1 3 3v6a3 3 0 0 1-6 0V6a3 3 0 0 1 3-3zm-7 9h2a5 5 0 0 0 10 0h2a7 7 0 0 1-6 6.9V21h-2v-2.1A7 7 0 0 1 5 12z",
    history: "M5 4h14v16H5zM8 8h8M8 12h8M8 16h5",
    tips: "M6 4h9l3 3v13H6zM9 10h6M9 14h6",
  };
  return (
    <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
      <path d={d[name]} fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinejoin="round" />
    </svg>
  );
}
