// 마스코트 그림 키 맞추기 — 앱 v4 표정 키 ↔ 외부 투명 PNG 키 (waiting · shy · sulky · affectionate · cheering …)
// 앱 안의 표정 이름은 그대로(v4) 쓰고, 그림 파일만 별칭으로 찾는다. 자산이 실제로 있는지는 여기서 모른다 —
// Mascot 이 후보를 차례로 열어 보고 다 없으면 SVG 자리표시로 그린다.
// 못 하는 것: 외부 16종 전체 목록 확인 (자산 ZIP 미확인) — 아래 표에 없는 외부 키는 idle 로 읽는다.

import { EMOTIONS, type Emotion } from "./types.ts";

/** 외부 그림 키 → 앱 표정 (알 수 없으면 idle) */
export const EXTERNAL_TO_V4: Record<string, Emotion> = {
  waiting: "idle",
  shy: "surprised",
  sulky: "worried",
  affectionate: "praise",
  cheering: "cheer",
};

/** 앱 표정 → 그림 파일 후보 (앞에서부터 · 첫째는 늘 v4 키 그대로라 기존 그림은 그대로 뜬다) */
export const V4_ASSET_ALIASES: Partial<Record<Emotion, string[]>> = {
  idle: ["waiting"],
  listening: ["waiting"],
  praise: ["affectionate", "cheering"],
  cheer: ["cheering"],
  encourage: ["cheering", "affectionate"],
  worried: ["sulky"],
  surprised: ["shy"],
};

/** 어떤 키든 앱 표정으로 (v4 키는 그대로 · 외부 키는 표대로 · 모르면 idle) */
export function toEmotion(key: string | null | undefined): Emotion {
  const k = String(key ?? "").trim();
  if ((EMOTIONS as readonly string[]).includes(k)) return k as Emotion;
  return EXTERNAL_TO_V4[k.toLowerCase()] ?? "idle";
}

/** 그림 파일 후보 키 (중복 없음) */
export function assetKeys(key: string | null | undefined): string[] {
  const e = toEmotion(key);
  return [...new Set([e, ...(V4_ASSET_ALIASES[e] ?? []), ...(e === "idle" ? [] : ["idle", "waiting"])])];
}
