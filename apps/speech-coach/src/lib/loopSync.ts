// 매일 루프 ↔ PC 리뷰 서버 (같은 PC) — 실패하면 조용히 기기 준비로 간다 (앱은 멈추지 않는다)
import type { DailyPrep, DeepFeedback } from "./loop.ts";
import type { SessionRecord } from "./types.ts";
import { getClips } from "./videoStore.ts";
import { bridgeBase, hasBridge } from "./deployment.ts";

export async function fetchPrep(bridgeUrl: string): Promise<DailyPrep | null> {
  if (!hasBridge(bridgeUrl)) return null;
  try {
    const r = await fetch(`${bridgeBase(bridgeUrl)}/api/prep`);
    return r.ok ? ((await r.json()) as DailyPrep) : null;
  } catch {
    return null;
  }
}

export async function fetchFeedback(bridgeUrl: string): Promise<DeepFeedback[]> {
  if (!hasBridge(bridgeUrl)) return [];
  try {
    const r = await fetch(`${bridgeBase(bridgeUrl)}/api/feedback`);
    return r.ok ? ((await r.json()) as DeepFeedback[]) : [];
  } catch {
    return [];
  }
}

/** 기록 화면의 '피드백 받기' — 받아쓰기·지표·질문답(+ 있으면 영상 파일)을 이 PC 의 PC 리뷰 서버로 보낸다. 다른 곳으로는 안 간다. */
export async function sendForFeedback(bridgeUrl: string, rec: SessionRecord, withVideo: boolean): Promise<string> {
  const meta = { summary: rec.summary, findings: rec.findings, transcript: rec.transcript, qa: rec.qa, date: rec.date, talkId: rec.talkId };
  const base = bridgeBase(bridgeUrl);
  const r = await fetch(`${base}/api/session?id=${rec.id}`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(meta) });
  if (!r.ok) throw new Error(`PC 리뷰 서버 ${r.status}`);
  if (withVideo && rec.video) {
    const files = await getClips(rec.video.key);
    if (!files.length) throw new Error("저장 파일을 찾지 못했어요.");
    for (const [index, blob] of files.entries()) {
      const part = index ? `&part=${index + 1}` : "";
      const v = await fetch(`${base}/api/video?id=${rec.id}${part}`, { method: "POST", headers: { "content-type": blob.type || "application/octet-stream" }, body: blob });
      if (!v.ok) throw new Error(`영상 ${v.status}`);
    }
  }
  return new Date().toISOString();
}
