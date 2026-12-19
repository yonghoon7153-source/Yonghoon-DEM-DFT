// 패키지의 정적 컷과 모션이 공유하는 키. 이전 단일 PNG 키도 하단의 변환 함수로 읽는다.
import { EMOTIONS, type Emotion } from "./types.ts";

/** 외부 그림 키 → 앱 표정 (알 수 없으면 idle) */
export const EXTERNAL_TO_V4: Record<string, Emotion> = {
  waiting: "idle",
  shy: "shy",
  sulky: "sulky",
  affectionate: "affectionate",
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
  const alias = k.toLowerCase();
  return Object.prototype.hasOwnProperty.call(EXTERNAL_TO_V4, alias) ? EXTERNAL_TO_V4[alias] : "idle";
}

/** 그림 파일 후보 키 (중복 없음) */
export function assetKeys(key: string | null | undefined): string[] {
  const e = toEmotion(key);
  return [...new Set([e, ...(V4_ASSET_ALIASES[e] ?? []), ...(e === "idle" ? [] : ["idle", "waiting"])])];
}

export const OUTFITS = ["labcoat", "blouse", "cardigan", "jacket", "bolero"] as const;
export type Outfit = (typeof OUTFITS)[number];
export const OUTFIT_LABELS = { labcoat: "연구 가운", blouse: "크림 블라우스", cardigan: "라벤더 가디건", jacket: "아이보리 재킷", bolero: "검은 볼레로" };
export const LIVE_SIZES = { s: 96, m: 120, l: 144 };
export const POSES = ["waiting", "listening", "praise", "shy", "sulky", "worried", "affectionate", "cheering"] as const;
export type Pose = (typeof POSES)[number];

export const POSE: Record<Emotion, Pose> = {
  idle: "waiting",
  listening: "listening",
  nod: "listening",
  proud: "listening",
  praise: "praise",
  cheer: "cheering",
  thinking: "listening",
  worried: "worried",
  surprised: "waiting",
  question: "listening",
  professor: "listening",
  encourage: "affectionate",
  sleepy: "waiting",
  shy: "shy",
  affectionate: "affectionate",
  sulky: "sulky",
};

export function toOutfit(name: unknown): Outfit {
  return OUTFITS.find((k) => k === name) ?? "labcoat";
}

/** 상대 경로를 유지한다. 하위 디렉터리에 배포해도 앱의 public 폴더 안에서 읽는다. */
export function posterPaths(outfit: Outfit, emotion: Emotion): string[] {
  const e = toEmotion(emotion);
  const exact = e === "idle" || e === "cheer" ? POSE[e] : e;
  const suit = toOutfit(outfit);
  const file = (name: Outfit, key: Emotion | Pose) => "mascot/yongsuni_" + name + "_" + key + ".webp";
  return [...new Set([
    file(suit, exact), file(suit, POSE[e]), file("labcoat", exact),
    file("labcoat", POSE[e]), file("labcoat", "waiting"),
  ])];
}
