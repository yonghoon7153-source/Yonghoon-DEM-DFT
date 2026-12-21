import { daysBetween, practiceDays, RULES, ymd } from "./habit.ts";
import type { AppData } from "./store.ts";
import type { EventContext, EventLine, EventScript, Sky } from "./events.ts";
import type { SessionRecord } from "./types.ts";

export const skies: Record<Sky, string> = {clear: "맑음", clouds: "흐림", rain: "비", snow: "눈"};

export function milestones(records: SessionRecord[]) {
  const valid = records.filter(r => r.summary.durationSec >= RULES.minPracticeSec);
  return {
    first_session: +!!valid.length,
    first_full_talk: +valid.some(r => r.summary.durationSec >= 600),
    mission_met_count: valid.filter(r => r.missionMet === true).length,
    qa_answers: valid.reduce((n,r)=>n+(r.qa ?? []).filter(a => a.durationSec > 0).length,0),
  };
}

// Remember only the date and an opaque story id. Never import GPS or fetch a weather service.
export function collectionContext(d: AppData, now: Date, days = practiceDays(d.sessions,d.manualLog)):
  Pick<EventContext,"practiceDays"|"sinceFirstPractice"|"reserved"|"sky"|"collectionOpen"|"milestones"> {
  const today = ymd(now);
  const sky = d.settings.skyToday;
  const first = [...days].filter(day => day <= today).sort()[0];
  return {
    practiceDays: days.size,
    milestones: milestones(d.sessions),
    sinceFirstPractice: first ? daysBetween(first,today) : undefined,
    sky: sky?.date === today ? sky.value : undefined,
    reserved: d.eventQueue.map(v=>v.id),
    collectionOpen: d.settings.collectMoments !== false && !!first &&
      !d.eventQueue.some(v=>v.queuedAt===today) && !Object.values(d.seenEvents).includes(today),
  };
}

/** 잠금 해제와 재생을 분리한다. 같은 날 늦게 도착한 응답은 중복 저장하지 않는다. */
export function archive(d: AppData, ev: EventScript, day: string): AppData {
  if (!ev.keepsake || d.settings.collectMoments === false || d.seenEvents[ev.id] ||
      Object.values(d.seenEvents).includes(day) || d.eventQueue.some(v=> v.id===ev.id || v.queuedAt===day)) return d;
  return {...d,eventQueue:[...d.eventQueue,{id:ev.id,queuedAt:day}]};
}

export function collected(d: AppData, events: EventScript[]) {
  const dates = new Map(d.eventQueue.map(r=>[r.id,r.queuedAt]));
  return events.flatMap(ev=>{
    const date = dates.get(ev.id) || d.seenEvents[ev.id];
    return date ? [{ev, date, sealed: !d.seenEvents[ev.id]}] : [];
  }).sort((a,b)=>Number(b.sealed)-Number(a.sealed) || b.date.localeCompare(a.date));
}

export function scriptTone(lines: EventLine[], allow: boolean, stage: number) {
  return lines.map(line=>line.type !== "choice" && line.speaker==="yongsuni" &&
      allow && stage >= 4 && line.casual ?
    {...line, text:line.casual, voice:undefined} : line);
}
