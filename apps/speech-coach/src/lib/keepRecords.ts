// 기록 지키기 — 연습 기록은 이 브라우저 안에만 있고, 공간이 모자라거나 오래 안 열면 브라우저가 지울 수 있다.
// 기록을 저장할 때 지우지 말라고 부탁하고(persist), 그 답과 내보내기 · 홈 화면 앱 안내 문구를 여기서 정한다.
// Safari 와 Chrome 은 묻지 않고 스스로 정하고 Firefox 는 창을 띄운다. 그래서 화면을 열 때가 아니라 저장 버튼을 누른 순간에만 부탁한다.
// 못 하는 것: 사이트 데이터를 직접 지우거나 기기를 바꾸면 사라지는 것은 막지 못한다. 내보낸 파일을 다시 불러오는 기능도 아직 없다.
import { isIOS } from "./deviceGates.ts";
import { download } from "./driveFiles.ts";
import { addDays } from "./habit.ts";
import { exportJson, type AppData, type KeepAnswer } from "./store.ts";

type Keeper = { persist?: () => Promise<boolean>; persisted?: () => Promise<boolean> };
type Device = { userAgent?: string; maxTouchPoints?: number };
type Frame = { matchMedia?: (query: string) => { matches: boolean }; navigator?: { standalone?: boolean } };

const RETRY_DAYS = 7;

/** 홈 화면에 둔 앱으로 열었는가. iPhone 은 navigator.standalone 으로도 알린다. */
export const isApp = (frame: Frame | undefined = globalThis.window as Frame | undefined): boolean =>
  !!frame?.matchMedia?.("(display-mode: standalone)").matches || frame?.navigator?.standalone === true;

/** 처음이거나, 홈 화면 앱으로 처음 저장했거나, 지난 부탁에서 일주일이 지났을 때만 부탁한다. 이미 지켜 주기로 했으면 묻지 않는다. */
export function dueToAsk(last: KeepAnswer | undefined, today: string, app: boolean): boolean {
  if (!last) return true;
  if (last.kept) return false;
  return (app && !last.app) || addDays(last.at, RETRY_DAYS) <= today;
}

/** 브라우저가 지켜 준다고 답했을 때만 true. 기능이 없거나 오류가 나면 약속이 없는 것으로 본다. */
async function promised(ask: (() => Promise<boolean>) | undefined): Promise<boolean> {
  try { return (await ask?.()) === true; } catch { return false; }
}
export const askToKeep = (storage: Keeper | undefined = globalThis.navigator?.storage) => promised(storage?.persist?.bind(storage));
export const isKept = (storage: Keeper | undefined = globalThis.navigator?.storage) => promised(storage?.persisted?.bind(storage));

/** 기록을 저장한 버튼에서 부른다. 답을 기다리느라 저장이나 화면 이동을 늦추지 않는다. */
export function keepAfterSave(data: AppData, today: string, update: (change: (d: AppData) => AppData) => void, record?: string,
  { app = isApp(), ask = askToKeep }: { app?: boolean; ask?: () => Promise<boolean> } = {}): Promise<void> {
  if (!dueToAsk(data.keep, today, app)) return Promise.resolve();
  return ask().then((kept) => update((d) => ({ ...d, keep: { at: today, kept, app, record } })));
}

/** 지금 상태를 설명하는 글. 브라우저의 답보다 더 약속하지 않는다. */
export function keepText(kept: boolean, { asked = false, app = isApp(), ios = isIOS() } = {}): { title: string; body: string } {
  if (kept) return {
    title: "브라우저가 기록을 지키고 있어요",
    body: "저장 공간이 모자라도 먼저 지우지 않아요. 사이트 데이터를 직접 지우면 사라져요.",
  };
  return {
    title: "기록은 이 기기에만 있어요",
    body: (ios && !app ? "일주일 넘게 안 열면 브라우저가 지울 수 있어요. " : "저장 공간이 모자라면 브라우저가 지울 수 있어요. ")
      + (asked ? "지우지 말라고 부탁했지만 아직 허락받지 못했어요." : "다음 기록을 저장할 때 지우지 말라고 부탁할게요."),
  };
}

export interface InstallGuide { why: string; steps: string[]; notes: string[] }

/** 폰과 태블릿에서만 보여 주는 홈 화면 앱 안내. 컴퓨터에서는 null. */
export function installGuide(device: Device = globalThis.navigator ?? {}): InstallGuide | null {
  if (isIOS(device)) return {
    why: "홈 화면 앱은 오래 안 열어도 기록이 지워질 가능성이 낮아요.",
    steps: [
      "Safari에서 공유 버튼을 눌러요. 안 보이면 주소창 옆 ⋯ 안에 있어요.",
      "‘홈 화면에 추가’를 눌러요.",
      "‘웹 앱으로 열기’가 켜져 있는지 보고 ‘추가’를 눌러요.",
    ],
    notes: [
      "홈 화면 앱은 기록을 따로 저장해요. 지금 브라우저에 있는 기록은 옮겨지지 않아요.",
      "홈 화면 앱에서는 받아쓰기가 안 되거나 도중에 멈출 수 있어요.",
    ],
  };
  if (/Android/.test(device.userAgent ?? "")) return {
    why: "앱으로 두면 브라우저가 기록을 지켜 줄 가능성이 커져요.",
    steps: [
      "Chrome에서 오른쪽 위 메뉴(⋮)를 눌러요.",
      "‘홈 화면에 추가’나 ‘설치’를 눌러요.",
    ],
    notes: ["지금 있는 기록이 그대로 이어져요."],
  };
  return null;
}

/** 내보내기 확인 창. 설정과 기록 화면이 같은 글을 쓴다. */
export const BACKUP = {
  name: "rehearsal-lab-backup.json",
  button: "기록과 설정 내보내기",
  title: "백업을 내려받을까요?",
  detail: "기록·대본·설정이 파일로 저장돼요. 녹음·녹화는 들어 있지 않고, 앱으로 다시 불러오는 기능은 아직 없어요. 원본은 남고 사본은 직접 삭제해야 해요.",
  action: "내려받기",
};

/** 백업 파일을 건넨다. iPhone 홈 화면 앱은 내려받기 화면에서 돌아올 단추가 없어(WebKit 290847) 공유 창을 먼저 쓴다. */
export async function saveBackup(data: AppData, { share = isApp() && isIOS(), nav = globalThis.navigator, save = download }: {
  share?: boolean; nav?: Pick<Navigator, "share" | "canShare">; save?: typeof download } = {}): Promise<"saved" | "shared" | "cancelled"> {
  const file = new File([exportJson(data)], BACKUP.name, { type: "application/json" });
  if (share && nav.canShare?.({ files: [file] })) {
    try { await nav.share({ files: [file] }); return "shared"; }
    catch (e) { if ((e as Error).name === "AbortError") return "cancelled"; }
  }
  save(file, file.name);
  return "saved";
}
