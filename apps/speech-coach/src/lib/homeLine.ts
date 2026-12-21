// 홈에서 용순이가 할 말 고르기. 화면(Home.tsx)은 여기서 정한 상황과 key 로 say()를 부른다.
import type { Situation } from "../data/yongsuni.ts";
import type { AppData } from "./store.ts";
import { greetSituation } from "./dialogue.ts";

/** 홈에 들어왔을 때의 상황. 오늘 연습을 마쳤으면 다시 권하지 않는다.
 *  저녁에 아직 안 했으면 리마인더 대사가 인사를 대신한다 (앱 안 배너 = 무대 말풍선). */
export function homeSituation(o: { done: boolean; comeback: boolean; reminder: Situation | null; firstToday: boolean; drift: boolean; daysAway: number | null }): Situation {
  if (o.done) return "done_today";
  if (o.comeback) return "comeback_intro";
  if (o.reminder) return o.reminder;
  if (o.firstToday) return o.drift ? "greet_drift" : greetSituation(o.daysAway);
  return "mission_intro";
}

const of = (sit: string) => (key: string) => key.startsWith(sit + ":");

/** 같은 날 같은 상황에서 이미 한 말. 날이 바뀌면 잊는다. */
export function keptLine(said: AppData["homeLines"], today: string, sit: Situation): string | undefined {
  return said?.date === today ? said.keys.find(of(sit)) : undefined;
}

/** 홈에서 한 말을 적어 둔다. 이미 적은 말이면 최근 목록에 다시 넣지 않는다. */
export function noteHomeLine<T extends Pick<AppData, "homeLines" | "recentLines" | "lastGreetDate" | "lastRemindDate">>(d: T, today: string, key: string): T {
  const said = d.homeLines?.date === today ? d.homeLines.keys : [];
  if (said.includes(key)) return d;
  const sit = key.split(":")[0];
  return {
    ...d,
    lastGreetDate: today,
    homeLines: { date: today, keys: [...said.filter((k) => !of(sit)(k)), key] },
    recentLines: [...d.recentLines, key].slice(-5),
    lastRemindDate: sit.startsWith("remind_") ? today : d.lastRemindDate,
  };
}
