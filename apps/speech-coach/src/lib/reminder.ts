// 용순이 리마인더 — 하루 1회 이하 · 사용자가 정한 시각 이후 · 끌 수 있다 · 문구는 대사 풀(remind_*)에서 용순이 말투로
// 전달: ① 앱이 열려 있으면 홈 배너 ② 앱이 백그라운드(탭 살아 있음) + 알림 허용이면 시스템 알림
// 못 하는 것: 앱이 완전히 꺼져 있을 때의 푸시 — 푸시 서버(Web Push)가 없다. 화면에 그 사실을 적는다.
import type { Situation } from "../data/yongsuni.ts";

export interface RemindInput {
  now: Date;
  today: string; // YYYY-MM-DD
  on: boolean;
  hour: number; // 이 시각 이후 (0–23)
  practicedToday: boolean;
  lastPracticeDate: string | null;
  lastRemindDate: string | null;
}

export function remindSituation(daysAway: number | null): Situation {
  if (daysAway === null || daysAway <= 1) return "remind_0";
  if (daysAway <= 3) return "remind_2";
  return "remind_4";
}

/** 지금 불러도 되나 — 하루 1회 · 정한 시각 이후 · 오늘 연습 전 · 켜져 있을 때 */
export function reminderDue(r: RemindInput): { due: boolean; situation: Situation } {
  const away = r.lastPracticeDate ? Math.round((new Date(r.today + "T00:00:00").getTime() - new Date(r.lastPracticeDate + "T00:00:00").getTime()) / 864e5) : null;
  const due = r.on && !r.practicedToday && r.lastRemindDate !== r.today && r.now.getHours() >= r.hour;
  return { due, situation: remindSituation(away) };
}

export type PushSupport = "notification" | "banner-only";
export function notificationPermission(): NotificationPermission | null {
  try { return typeof Notification === "undefined" ? null : Notification.permission ?? null; }
  catch { return null; }
}

export function pushSupport(): PushSupport {
  return notificationPermission() === "granted" ? "notification" : "banner-only";
}

/** 백그라운드일 때 시스템 알림 (용순이 말 그대로) · 실패하면 false → 다음에 앱을 열면 배너로 */
export async function notify(text: string): Promise<boolean> {
  if (pushSupport() !== "notification") return false;
  try {
    const reg = await navigator.serviceWorker?.getRegistration?.();
    if (reg) await reg.showNotification("용순이", { body: text, tag: "yongsuni-remind" });
    else new Notification("용순이", { body: text, tag: "yongsuni-remind" });
    return true;
  } catch {
    return false;
  }
}
