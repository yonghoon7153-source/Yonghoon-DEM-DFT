import { useSyncExternalStore } from "react";
import { claim, checkpoint, clearJobs, dropJob, enqueue, jobsFor, removedSource, sourceOf } from "./driveJobs.ts";
import { retryProgress, transfer } from "./driveTransfer.ts";
import { authorize, loadOAuth, type GoogleDrive } from "./googleDrive.ts";
import { hashFile, stopped } from "./driveHash.ts";
import {
  describe,
  DriveError,
  Hold,
  kindLabel,
  MAX_DOCUMENT,
  messageFor,
  uid,
  type DriveItem,
  type Task,
} from "./driveFiles.ts";
import { VIDEO_CAP_BYTES } from "./loop.ts";

interface Status {
  config: "unknown" | "loading" | "missing" | "failed" | "available" | "ready";
  busy: boolean;
  connected: boolean;
  account?: { label: string; generation: number };
  items: DriveItem[];
  tasks: Task[];
  space: string;
  note: string;
}
let state: Status = { config: "unknown", busy: false, connected: false, items: [], tasks: [], space: "", note: "" };
const subs = new Set<() => void>();
const watch = (fn: () => void) => {
  subs.add(fn);
  return () => {
    subs.delete(fn);
  };
};
const snapshot = () => state;
export const useDrive = () => useSyncExternalStore(watch, snapshot);
function update(patch: Partial<Status>) {
  state = { ...state, ...patch };
  subs.forEach((fn) => fn());
}
let clientId = "";
let port: GoogleDrive | undefined;
let runId = 0;
let expiry = 0;
let wake = 0;
let active: { task: Task; ctrl: AbortController } | undefined;
let channel: BroadcastChannel | undefined;

export function driveSupported() {
  return (
    window.isSecureContext &&
    typeof AbortController === "function" &&
    typeof indexedDB !== "undefined" &&
    typeof Worker === "function" &&
    !!crypto.subtle &&
    !!Blob.prototype.arrayBuffer
  );
}
export async function readConfig() {
  if (state.config === "loading" || port) return;
  if (!driveSupported())
    return update({ config: "failed", note: "최신 HTTPS 브라우저에서 Drive를 연결해 주세요." });
  update({ config: "loading", note: "" });
  const c = new AbortController();
  const t = setTimeout(() => c.abort(), 8000);
  try {
    const r = await fetch("/api/config", { cache: "no-store", redirect: "error", signal: c.signal });
    const id = (await r.json()).driveClientId;
    if (!r.ok) throw Error();
    clientId = typeof id === "string" && /^[0-9]+-[a-z0-9-]+\.apps\.googleusercontent\.com$/i.test(id) ? id : "";
    update({ config: clientId ? "available" : "missing" });
  } catch {
    update({ config: "failed", note: "서버 설정을 불러올 수 없어요. 연결을 확인해 주세요." });
  } finally {
    clearTimeout(t);
  }
}
export async function prepareGoogle() {
  update({ busy: true, note: "" });
  try {
    await loadOAuth();
    update({ config: "ready" });
  } catch {
    update({ note: "Google 연결 창을 준비하지 못했어요. 네트워크와 콘텐츠 차단 설정을 확인해 주세요." });
  } finally {
    update({ busy: false });
  }
}
export function logout(revoke = false, note = "") {
  ++runId;
  window.removeEventListener("online", resume);
  window.removeEventListener("pageshow", resume);
  window.clearTimeout(wake);
  window.clearTimeout(expiry);
  active?.ctrl.abort();
  active = undefined;
  channel?.close();
  channel = undefined;
  port?.close(revoke);
  port = undefined;
  update({ connected: false, account: undefined, busy: false, tasks: [], items: [], space: "", note });
}
const resume = () => {
  if (port) kick(port);
};
type PeerNotice = "jobs" | "reset" | { cancel: string } | { sources: string[]; all: boolean };
const signalPeers = (message: PeerNotice = "jobs") => {
  try {
    if (channel) channel.postMessage(message);
    else if (message !== "jobs") {
      // 로그인하지 않은 탭에서도 기기 데이터 삭제를 다른 탭에 알린다.
      const once = new BroadcastChannel("speech-coach-drive");
      once.postMessage(message);
      once.close();
    }
  } catch {
    /* 다음 체크포인트에서 작업의 소유권을 재확인한다. */
  }
};
function stopSources(ids: string[], all: boolean) {
  if (
    active?.task.sessionId &&
    ids.includes(active.task.sessionId) &&
    (all || ["video", "audio"].includes(active.task.kind))
  )
    active.ctrl.abort();
}
export async function login() {
  if (!clientId || state.busy || port) return;
  update({ busy: true, note: "" });
  const generation = ++runId;
  let candidate: GoogleDrive | undefined;
  try {
    const auth = await authorize(clientId);
    candidate = auth.port;
    const label = await candidate.open();
    const tasks = await jobsFor(candidate.accountRef);
    if (generation !== runId) {
      candidate.close();
      return;
    }
    port = candidate;
    expiry = window.setTimeout(
      () => logout(false, "연결 시간이 끝났어요. 같은 계정으로 다시 연결해 주세요."),
      Math.max(0, auth.expiresAt - Date.now()),
    );
    window.addEventListener("online", resume);
    window.addEventListener("pageshow", resume);
    try {
      channel = new BroadcastChannel("speech-coach-drive");
      channel.onmessage = (event) => {
        const message = event.data;
        if (message === "reset") {
          logout();
          return;
        }
        if (active && message?.cancel === active.task.id) active.ctrl.abort();
        if (Array.isArray(message?.sources)) stopSources(message.sources, !!message.all);
        if (port) {
          void sync(port);
          resume();
        }
      };
    } catch {
      /* IndexedDB 임대로 중복 전송을 막는다. */
    }
    update({
      connected: true,
      account: { label, generation },
      busy: false,
      tasks,
      note: "Google Drive에 연결됐어요.",
    });
    await refresh();
    resume();
  } catch (e) {
    candidate?.close();
    if (generation === runId)
      update({
        busy: false,
        note:
          e instanceof Hold
            ? "Google 승인이 취소됐거나 차단됐어요. 팝업 허용 후 다시 시도해 주세요."
            : messageFor(e),
      });
  }
}
function handle(p: GoogleDrive, e: unknown) {
  if (port !== p || (e as Error)?.name === "AbortError") return;
  if ((e instanceof DriveError && e.status === 401) || (e instanceof Hold && e.reason === "signIn"))
    logout(false, messageFor(e));
  else update({ note: messageFor(e) });
}
async function sync(p: GoogleDrive) {
  try {
    const tasks = await jobsFor(p.accountRef);
    if (p === port) update({ tasks });
  } catch (e) {
    handle(p, e);
  }
}
let listId = 0;
export async function refresh() {
  const p = port;
  if (!p) return;
  const id = ++listId;
  try {
    const [items, available] = await Promise.all([p.list(), p.availableBytes(p.signal)]);
    if (port === p && id === listId)
      update({
        items,
        space:
          available === null
            ? "잔여 용량 확인 불가"
            : "남은 용량 " +
              (Number(available) / 1048576).toLocaleString("ko-KR", { maximumFractionDigits: 1 }) +
              " MiB",
      });
    await sync(p);
  } catch (e) {
    handle(p, e);
  }
}

export async function queueFiles(blobs: Blob[], generation: number, sessionId?: string) {
  const p = port;
  if (!p || generation !== runId) throw new Hold("signIn");
  if (!blobs.length) throw new Hold("missingLocal");
  const ids: string[] = [];
  try {
    for (const [part, file] of blobs.entries()) {
      const { kind } = describe(file.type, uid());
      if (file.size > (kind === "audio" || kind === "video" ? VIDEO_CAP_BYTES : MAX_DOCUMENT))
        throw new Hold("policy");
      const job = await enqueue(p.accountRef, { kind, sessionId, part }, file, p.signal);
      ids.push(job.id);
    }
    if (p !== port) throw stopped();
    return ids;
  } finally {
    if (p === port) {
      await sync(p);
      signalPeers();
      kick(p);
    }
  }
}
export async function getItem(item: DriveItem) {
  const p = port;
  if (!p) throw new Hold("signIn");
  if (item.bytes > (item.kind === "audio" || item.kind === "video" ? VIDEO_CAP_BYTES : MAX_DOCUMENT))
    throw new Hold("policy");
  const b = await p.content(item);
  if ((await hashFile(b, p.signal)) !== item.sha256 || p !== port) throw new Hold("integrity");
  return b;
}
export async function trashItem(item: DriveItem) {
  const p = port;
  if (!p) return;
  try {
    await p.trash(item.fileId, p.signal, item.uploadId);
    await dropJob(item.uploadId, p.accountRef);
    if (port === p) {
      update({
        items: state.items.filter((x) => x.fileId !== item.fileId),
        note: "Drive 휴지통으로 옮겼어요. 기기 파일은 유지돼요.",
      });
      await refresh();
      signalPeers();
    }
  } catch (e) {
    handle(p, e);
  }
}
export async function controlJob(t: Task, retry = false) {
  const p = port;
  if (!p || p.accountRef !== t.accountRef) return;
  if (active?.task.id === t.id) active.ctrl.abort();
  try {
    await dropJob(t.id, t.accountRef, retry);
    if (!retry) await p.forgetSession(t.id);
    signalPeers(retry ? "jobs" : { cancel: t.id });
    await sync(p);
    kick(p);
    if (!retry && p === port) await refresh();
  } catch (e) {
    handle(p, e);
  }
}

let runner: GoogleDrive | undefined;
function kick(p: GoogleDrive) {
  if (port !== p || runner === p || navigator.onLine === false) return;
  clearTimeout(wake);
  runner = p;
  void drain(p)
    .catch((e) => handle(p, e))
    .finally(() => {
      if (runner === p) runner = undefined;
      if (port !== p || navigator.onLine === false) return;
      const pending = state.tasks.filter((t) => ["retry", "queued", "uploading"].includes(t.progress.state));
      if (pending.length) {
        const at = Math.min(
          ...pending.map((t) =>
            Math.max(t.leaseUntil || 0, t.progress.state === "retry" ? Date.parse(t.progress.nextAt) : 0),
          ),
        );
        wake = window.setTimeout(resume, Math.max(500, at - Date.now() + 20));
      }
    });
}
async function drain(p: GoogleDrive) {
  const owner = uid();
  while (port === p && navigator.onLine !== false) {
    const task = await claim(p.accountRef, owner);
    if (!task || port !== p) break;
    const ctrl = new AbortController();
    active = { task, ctrl };
    const heartbeat = setInterval(() => void checkpoint(task, owner, "renew").catch(() => ctrl.abort()), 12000);
    const save = async (t: Task) => {
      await checkpoint(t, owner);
      await sync(p);
    };
    try {
      const file = await sourceOf(task, ctrl.signal);
      await transfer(p, task, file, ctrl.signal, save);
      if (p === port) update({ note: kindLabel[task.kind] + " 저장을 확인했어요." });
    } catch (e) {
      if (!ctrl.signal.aborted && p === port) retryProgress(task, e, Date.now(), !navigator.onLine);
    } finally {
      clearInterval(heartbeat);
      if (active?.ctrl === ctrl) active = undefined;
      const st = task.progress;
      if (st.state !== "retry" || st.resume !== "probe") await p.forgetSession(task.id);
      try {
        await checkpoint(task, owner, "release");
      } catch (e) {
        if ((e as Error)?.name !== "AbortError") throw e;
      }
      signalPeers();
      if (st.state === "paused" && st.reason === "signIn" && p === port)
        logout(false, "같은 Google 계정으로 다시 연결해 주세요.");
      if (p === port && st.state === "saved") await refresh();
    }
  }
  if (p === port) await sync(p);
}

export async function cancelSources(ids: string[], all = false) {
  if (!ids.length) return;
  stopSources(ids, all);
  if (typeof indexedDB === "undefined") return;
  await removedSource(ids, all);
  signalPeers({ sources: ids, all });
  if (port) await sync(port);
}
export async function resetDrive() {
  signalPeers("reset");
  logout();
  try {
    if (typeof indexedDB !== "undefined") await clearJobs();
  } finally {
    localStorage.removeItem("rehearsal-lab/drive-salt");
  }
}
