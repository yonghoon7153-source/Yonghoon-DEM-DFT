import { WardrobeHandoff } from "./components/Mascot.tsx";
import type { Outfit } from "./lib/mascotKeys.ts";
import { fetchFeedback, fetchPrep } from "./lib/loopSync.ts";
import { notify, reminderDue } from "./lib/reminder.ts";
import { say, contextVars } from "./lib/dialogue.ts";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { load, save, type AppData } from "./lib/store.ts";
import { applyDecay, currentStreak, practiceDays, stageFor, temperature, ymd, daysSinceLast } from "./lib/habit.ts";
import { loadEvents, pickEvents, type EventScript, type EventContext } from "./lib/events.ts";
import { BANMAL_EVENT, changeSpeech, speechMode, speechOptions } from "./lib/relationship.ts";
import { archive, collectionContext, scriptTone } from "./lib/collection.ts";
import EventPlayer, { type EventResult } from "./components/EventPlayer.tsx";
import LabIcon from "./components/LabIcon.tsx";
import Home from "./screens/Home.tsx";
import Live from "./screens/Live.tsx";
import Report from "./screens/Report.tsx";
import History from "./screens/History.tsx";
import Tips from "./screens/Tips.tsx";
import {TouchSafety} from "./components/TouchSafety.tsx";
import Settings from "./screens/Settings.tsx";
import type { Group } from "./lib/preferenceIndex.ts";
import { unlockAudio } from "./lib/voice.ts";

import { Notices } from "./components/FirstSteps.tsx";
import { CRITIQUES } from "./data/kb.ts";

function linkedRoute(): Route {
  const [name,id,...extra] = location.hash.slice(1).split("/");
  if(extra.length || (name!=="tips" && id!==undefined))return {name:"home"};
  if(name==="tips") return {name,focus:CRITIQUES.find(c=>c.id===id)?.id};
  if(name==="settings" || name==="history" || name==="live") return {name};
  return {name:"home"};
}

export type Route =
  | { name: "home" }
  | { name: "live"; missionId?: string; reprise?: { personaId: string; talkId: string; topic?: string; difficulty?: string }; script?: boolean; devices?: boolean }
  | { name: "report"; id: string; fresh?: boolean }
  | { name: "history"; keep?: boolean }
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
  openMemory: (e: EventScript) => void;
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
  const [offline,setOffline]=useState(!navigator.onLine);
  useEffect(()=>{
    const sync=()=>setOffline(!navigator.onLine);
    window.addEventListener("online",sync);window.addEventListener("offline",sync);
    return ()=>{window.removeEventListener("online",sync);window.removeEventListener("offline",sync)};
  },[]);
  const [route, setRoute] = useState<Route>(linkedRoute);
  const currentRoute = useRef(route);
  // Remember only the open section for this tab. Never retain searches, drafts or expanded actions.
  const prefGroup = useRef<Group>("sound");
  const lastOutfit = useRef<Outfit | undefined>(undefined);
  const [events, setEvents] = useState<EventScript[]>([]);
  const [playing, setPlaying] = useState<{ ev: EventScript; replay: boolean } | null>(null);
  const reduced = useReducedMotion(data.settings.reduceMotion);

  const [saveFailed, setSaveFailed] = useState(false);
  useEffect(()=>{
    const name=route.name==="report"?"history":route.name;
    const hash=route.name==="tips"&&route.focus?"tips/"+route.focus:name;
    if(location.hash && location.hash!=="#"+hash)history.replaceState(null,"","#"+hash);
    if(route.name==="tips" && route.focus || route.name==="history" && route.keep)return;
    const main=document.querySelector("main");
    main?.scrollTo(0,0);
    const heading=main?.querySelector("h1");
    if(heading)heading.tabIndex=-1;
    // No focus jump on the initial, unhashed home page. Deep links and
    // in-app navigation still announce their destination heading.
    if (location.hash && !document.querySelector("dialog[open]")) (heading??main)?.focus({preventScroll:true});
  },[route]);
  useEffect(() => { setSaveFailed(!save(data)); }, [data]);
  useEffect(() => {
    // 모바일 자동재생 정책 — 첫 터치에서 오디오를 연다
    const f = () => unlockAudio();
    const gesture = "PointerEvent" in window ? "pointerdown" : "touchend";
    window.addEventListener(gesture, f);
    window.addEventListener("click", f);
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
        const r = reminderDue({ now: new Date(), today: t, on: d.settings.remindOn, hour: d.settings.remindHour, practicedToday: practiceDays(d.sessions,d.manualLog).has(t), lastPracticeDate: d.habit.lastPracticeDate, lastRemindDate: d.lastRemindDate ?? null });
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
    const hash = r.name==="tips" && r.focus ? "tips/"+r.focus : r.name==="report" ? "history" : r.name;
    if(r.name==="live" && currentRoute.current.name!=="live" && location.hash!=="#live")
      history.pushState(null,"","#live");
    else history.replaceState(null,"","#"+hash);
    currentRoute.current = r;
    setPlaying(null);
    setRoute(r);
    document.querySelector("main")?.scrollTo(0,0);
    window.scrollTo(0, 0);
  }, []);

  useEffect(()=>{
    const navigate=()=>{
      if(currentRoute.current.name==="live" && history.state?.practiceGuard){
        history.replaceState({practiceGuard:true},"","#live");
        return;
      }
      go(linkedRoute());
    };
    window.addEventListener("hashchange",navigate);
    return ()=>window.removeEventListener("hashchange",navigate);
  },[go]);

  const eventContext = useCallback(
    (point: "home" | "report", extra?: Partial<EventContext>): EventContext => {
      const days = practiceDays(data.sessions,data.manualLog);
      const now = new Date();
      return {
        now,
        stage: stageFor(data.habit.affinity).level,
        temperature: temperature(days, today),
        unlocked: data.habit.unlocked,
        seen: data.seenEvents,
        daysAway: daysSinceLast(data.habit, today),
        newStageReached: null,
        streak: currentStreak(days, today),
        affinity: data.habit.affinity,
        ...collectionContext(data, now, days),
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
    // A new collection entry never starts a film or takes focus while the user is practising.
    if (ev.keepsake && !replay) {
      const date = ymd(new Date());
      setData(d => archive(d, ev, date));
      return;
    }
    setPlaying((active) => active ?? { ev, replay });
  }, []);

  const openMemory = useCallback((ev: EventScript) => {
    if (currentRoute.current.name === "live" || !ev.keepsake) return;
    if (!data.eventQueue.some(q => q.id === ev.id)) return;
    setPlaying(active => active ?? { ev, replay: false });
  }, [data.eventQueue]);

  const currentStory = useMemo(() => {
    if (!playing) return null;
    const { ev } = playing;
    return ev.keepsake ? {
      ...ev, lines: scriptTone(ev.lines, speechMode(data) === "casual", stageFor(data.habit.affinity).level),
    } : ev;
  }, [playing, data.habit.affinity, data.settings.banmal, data.flags, data.seenEvents]);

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
      // 응답·거절·건너뛰기의 점수와 해금은 동일하다.
      const gain = Math.max(0, p.ev.rewards?.affinity ?? 0);
      const unlock = (p.ev.rewards?.unlock ?? []).filter((u) => !d.habit.unlocked.includes(u));
      return {
        ...d,
        seenEvents: { ...d.seenEvents, [p.ev.id]: d.eventQueue.find(q => q.id === p.ev.id)?.queuedAt ?? today },
        eventQueue: d.eventQueue.filter(q => q.id !== p.ev.id),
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
    () => ({ data, update, go, today, reduced, events, playEvent, openMemory, eventContext }),
    [data, update, go, today, reduced, events, playEvent, openMemory, eventContext],
  );

  const tab = route.name === "report" ? "history" : route.name;

  return (
    <div className={`app${reduced ? " reduce-motion" : ""}`}>
      <WardrobeHandoff.Provider value={lastOutfit}>
      <main aria-label={({home:"오늘의 연습",live:"발표 연습",report:"연습 결과",history:"기록",tips:"팁북",settings:"설정"})[route.name]} tabIndex={-1} className={`screen screen-${route.name}`}>
        {offline && <p role="status" className="card">네트워크가 끊겼어요. 수동 연습은 계속할 수 있어요. 연결 후 음성을 다시 눌러 주세요.</p>}
        {saveFailed && route.name !== "live" && <p className="warn-box" role="alert">기기에 새 내용을 저장할 수 없어요. 탭을 닫기 전에 설정에서 데이터를 내보내 주세요.</p>}
        {route.name === "home" && <Home app={api} />}
        {route.name === "live" && <Live app={api} missionId={route.missionId} reprise={route.reprise} script={route.script} devices={route.devices} />}
        {route.name === "report" && <Report app={api} id={route.id} fresh={!!route.fresh} />}
        {route.name === "history" && <History app={api} keep={route.keep} />}
        {route.name === "tips" && <Tips key={route.focus} focus={route.focus} />}
        {route.name === "settings" && <TouchSafety><Settings app={api} initialGroup={prefGroup.current} onGroup={group=>{prefGroup.current=group}} /></TouchSafety>}
        {route.name!=="live" && route.name!=="home" && route.name!=="settings" && <Notices/>}
      </main>
      </WardrobeHandoff.Provider>
      {route.name !== "live" && (
        <nav className="tabbar" aria-label="화면 바꾸기">
          {(
            [
              ["home", "홈"],
              ["live", "연습"],
              ["history", "기록"],
              ["tips", "팁북"],
              ["settings", "설정"],
            ] as const
          ).map(([k, label]) => (
            <button key={k} className={tab === k ? "on" : ""} aria-current={tab === k ? "page" : undefined} onClick={() => go({ name: k } as Route)}>
              <LabIcon name={k} size={26} />
              <span>{label}</span>
            </button>
          ))}
        </nav>
      )}
      {route.name !== "live" && playing && currentStory && <EventPlayer ev={currentStory} settings={data.settings} stage={stageFor(data.habit.affinity).level} name={data.settings.name} reduced={reduced} replay={playing.replay} onClose={closeEvent} />}
    </div>
  );
}
