import { fetchFeedback, fetchPrep } from "./lib/loopSync.ts";
import { notify, reminderDue } from "./lib/reminder.ts";
import { say, contextVars } from "./lib/dialogue.ts";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { load, save, type AppData } from "./lib/store.ts";
import { applyDecay, currentStreak, practiceDays, stageFor, temperature, ymd, daysSinceLast } from "./lib/habit.ts";
import { loadEvents, pickEvents, type EventScript, type EventContext } from "./lib/events.ts";
import { BANMAL_EVENT, changeSpeech, speechMode, speechOptions } from "./lib/relationship.ts";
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
  playEvent: (e: EventScript, replay?: boolean, reportId?: string) => void;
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
  const currentRoute = useRef(route);
  const [events, setEvents] = useState<EventScript[]>([]);
  const [playing, setPlaying] = useState<{ ev: EventScript; replay: boolean } | null>(null);
  const reduced = useReducedMotion(data.settings.reduceMotion);

  useEffect(() => save(data), [data]);
  useEffect(() => {
    // 모바일 자동재생 정책 — 첫 터치에서 오디오를 연다
    const f = () => unlockAudio();
    const gesture = "PointerEvent" in window ? "pointerdown" : "touchend";
    window.addEventListener(gesture, f, { once: true });
    window.addEventListener("click", f, { once: true });
    return () => {
      window.removeEventListener(gesture, f);
      window.removeEventListener("click", f);
    };
  }, []);
  useEffect(() => {
    loadEvents("events/").then(({ events, errors }) => {
      setEvents(events);
      setData((d) => ({ ...d, eventErrors: errors }));
    });
  }, []);

  // 매일 루프: 밤 준비 · 어제 피드백을 다리 서버에서 받아 온다 (없으면 그대로 — 기기 준비로 간다)
  useEffect(() => {
    const url = data.settings.bridgeUrl;
    void Promise.all([fetchPrep(url), fetchFeedback(url)]).then(([prep, fbs]) => {
      setData((d) => ({
        ...d,
        prep: prep ?? d.prep ?? null,
        sessions: fbs.length ? d.sessions.map((x) => (fbs.find((f) => f.sessionId === x.id) && !x.deep ? { ...x, deep: fbs.find((f) => f.sessionId === x.id) } : x)) : d.sessions,
      }));
    });
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  // 리마인더: 탭이 살아 있고 화면 밖일 때만 시스템 알림 (10분마다 확인 · 하루 1회). 앱이 꺼져 있으면 못 보낸다 — 다음에 열면 무대 말풍선으로.
  useEffect(() => {
    const id = window.setInterval(() => {
      if (!document.hidden) return;
      setData((d) => {
        const t = ymd(new Date());
        const r = reminderDue({ now: new Date(), today: t, on: d.settings.remindOn, hour: d.settings.remindHour, practicedToday: practiceDays(d.sessions).has(t), lastPracticeDate: d.habit.lastPracticeDate, lastRemindDate: d.lastRemindDate ?? null });
        if (!r.due || !d.sessions.length) return d;
        const u = say(r.situation, { stage: stageFor(d.habit.affinity).level, name: d.settings.name, ...speechOptions(d), recent: d.recentLines, vars: { ...contextVars({ topic: d.settings.researchTopic.trim() ? d.prep?.topic || d.settings.researchTopic : undefined, talkDate: d.settings.talkDate, today: t }), qn: d.prep?.questions.length || "" } });
        if (!u) return d;
        void notify(u.bubbles.join(" "));
        return { ...d, lastRemindDate: t };
      });
    }, 600_000);
    return () => clearInterval(id);
  }, []);

  const update = useCallback((fn: (d: AppData) => AppData) => setData((d) => fn(d)), []);
  const go = useCallback((r: Route) => {
    currentRoute.current = r;
    setPlaying(null);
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
        canAskBanmal: speechMode(data) === "ask",
        ...extra,
      };
    },
    [data, today],
  );

  const playEvent = useCallback((ev: EventScript, replay = false, reportId?: string) => {
    const r = currentRoute.current;
    if (r.name === "live") return;
    if (replay && ev.id === BANMAL_EVENT) return;
    if (reportId && (r.name !== "report" || r.id !== reportId || !r.fresh)) return;
    setPlaying((active) => active ?? { ev, replay });
  }, []);

  // 홈 진입 이벤트 — 하루 한 번 · 라이브 중 절대 없음
  useEffect(() => {
    if (route.name !== "home" || !events.length || playing || data.flags[`homeEvent:${today}`]) return;
    const { show } = pickEvents(events, eventContext("home"));
    if (show) {
      setData((d) => ({ ...d, flags: { ...d.flags, [`homeEvent:${today}`]: true } }));
      playEvent(show);
    }
  }, [route.name, events]); // eslint-disable-line react-hooks/exhaustive-deps

  const closeEvent = (r: EventResult) => {
    const p = playing!;
    setPlaying(null);
    if (p.replay) return;
    update((d) => {
      if (p.ev.id === BANMAL_EVENT) {
        const mode = !r.skipped && r.flags.includes("banmal_ok") ? "casual" : "polite";
        return { ...changeSpeech(d, mode), seenEvents: { ...d.seenEvents, [p.ev.id]: today } };
      }
      const gain = Math.max(0, (p.ev.rewards?.affinity ?? 0) + r.choiceAffinity);
      const unlock = (p.ev.rewards?.unlock ?? []).filter((u) => !d.habit.unlocked.includes(u));
      return {
        ...d,
        seenEvents: { ...d.seenEvents, [p.ev.id]: today },
        flags: { ...d.flags, ...r.flags.reduce<Record<string, boolean>>((flags, f) => { flags[f] = true; return flags; }, {}) },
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
      {route.name !== "live" && playing && <EventPlayer ev={playing.ev} settings={data.settings} stage={stageFor(data.habit.affinity).level} name={data.settings.name} reduced={reduced} replay={playing.replay} onClose={closeEvent} />}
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
