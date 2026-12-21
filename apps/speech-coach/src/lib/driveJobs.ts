import { Hold, uid, type Source, type Task } from "./driveFiles.ts";
import { hashFile, stopped } from "./driveHash.ts";
import { getClips } from "./videoStore.ts";

const dbName = "rehearsal-lab-drive-v1";
const storeName = "tasks";
function open() {
  return new Promise<IDBDatabase>((resolve, reject) => {
    const request = indexedDB.open(dbName, 1);
    request.onupgradeneeded = () => {
      const store = request.result.createObjectStore(storeName, { keyPath: "id" });
      store.createIndex("unique", "unique", { unique: true });
    };
    request.onerror = () => reject(request.error);
    request.onsuccess = () => resolve(request.result);
  });
}

// 콜백 안에서 IDB 외의 비동기 동작을 하지 않는다. 각 쓰기에서 최신 소유자를 다시 읽는다.
async function jobs<T>(mode: IDBTransactionMode, action: (tasks: Task[], s: IDBObjectStore) => T) {
  const db = await open();
  try {
    return await new Promise<T>((resolve, reject) => {
      const tx = db.transaction(storeName, mode);
      const s = tx.objectStore(storeName);
      let result: T;
      let fail: unknown;
      const request = s.getAll();
      request.onsuccess = () => {
        try {
          result = action(request.result, s);
        } catch (e) {
          fail = e;
          tx.abort();
        }
      };
      tx.onabort = () => reject(fail || tx.error || stopped());
      tx.oncomplete = () => resolve(result);
    });
  } finally {
    db.close();
  }
}
export const jobsFor = (account: string) =>
  jobs("readonly", (tasks) => tasks.filter((t) => t.accountRef === account));

export async function enqueue(accountRef: string, origin: Source, file: Blob, signal: AbortSignal) {
  if (!accountRef || !file.size) throw new Hold("missingLocal");
  const { kind, sessionId, part } = origin;
  const media = kind === "video" || kind === "audio";
  const sha256 = await hashFile(file, signal);
  const approvedAt = new Date().toISOString();
  const key = JSON.stringify([sessionId || "", kind, part || 0, sha256]);
  const job: Task = {
    id: uid(),
    version: 1,
    kind,
    sessionId,
    part,
    accountRef,
    unique: accountRef + "/" + key,
    source: { key: media ? sessionId! : key, bytes: file.size, at: approvedAt, mime: file.type },
    approvedAt,
    sha256,
    progress: { state: "queued" },
    retries: 0,
    // WebKit 비공개 탭은 Blob 자체를 IDB에 넣지 못할 수 있다. 문서는 1 MiB 이하로 제한한다.
    ...(!media ? { snapshot: await file.arrayBuffer() } : {}),
  };
  return jobs("readwrite", (tasks, s) => {
    if (signal.aborted) throw stopped();
    const old = tasks.find((t) => t.unique === job.unique);
    if (old?.progress.state === "saved") {
      // 다른 기기에서 지우거나 수정한 사본일 수 있어 예전 영수증만 보고 저장됨을 표시하지 않는다.
      // 같은 ID로 먼저 검사한다. 승인한 문서만 다시 쓰고 영상 소스는 기존 로컬 파일을 참조한다.
      const checked = { ...job, id: old.id, fileId: old.progress.fileId };
      s.put(checked);
      return checked;
    }
    if (old && old.progress.state !== "cancelled") return old;
    if (old) s.delete(old.id);
    s.put(job);
    return job;
  });
}
export async function sourceOf(job: Task, signal: AbortSignal) {
  const file = job.snapshot
    ? new Blob([job.snapshot], { type: job.source.mime })
    : job.sessionId
      ? (await getClips(job.sessionId))[job.part || 0]
      : undefined;
  if (
    !file ||
    file.size !== job.source.bytes ||
    file.type !== job.source.mime ||
    (await hashFile(file, signal)) !== job.sha256
  )
    throw new Hold("missingLocal");
  return file;
}
const leaseTime = 50000;
export const eligible = (job: Task, now: number) => {
  const p = job.progress;
  return (
    (job.leaseUntil || 0) <= now &&
    (p.state === "queued" || p.state === "uploading" || (p.state === "retry" && Date.parse(p.nextAt) <= now))
  );
};
export function claim(account: string, owner: string) {
  return jobs("readwrite", (tasks, s) => {
    const now = Date.now();
    const job = tasks
      .filter((t) => t.accountRef === account && eligible(t, now))
      .sort((a, b) => a.approvedAt.localeCompare(b.approvedAt))[0];
    if (job) {
      job.owner = owner;
      job.leaseUntil = now + leaseTime;
      s.put(job);
    }
    return job;
  });
}
export function checkpoint(job: Task, owner: string, mode: "write" | "renew" | "release" = "write") {
  return jobs("readwrite", (tasks, s) => {
    const latest = tasks.find((t) => t.id === job.id);
    if (!latest || latest.owner !== owner || latest.accountRef !== job.accountRef) throw stopped();
    const row = mode === "renew" ? latest : job;
    if (mode === "release") {
      delete row.owner;
      delete row.leaseUntil;
    } else row.leaseUntil = Date.now() + leaseTime;
    s.put(row);
  });
}
export const clearJobs = () =>
  jobs("readwrite", (_, s) => {
    s.clear();
  });
export function dropJob(id: string, account: string, retry = false) {
  return jobs("readwrite", (tasks, s) => {
    const t = tasks.find((x) => x.id === id && x.accountRef === account);
    if (!t) return;
    if (retry) {
      if (t.progress.state !== "paused" && t.progress.state !== "retry") return;
      t.progress = { state: "queued" };
      delete t.leaseUntil;
      delete t.owner;
      t.retries = 0;
      s.put(t);
    } else s.delete(id);
  });
}
export function removedSource(ids: string[], wholeSession = false) {
  return jobs("readwrite", (tasks, s) => {
    for (const t of tasks)
      if (t.sessionId && ids.includes(t.sessionId)) {
        if (wholeSession) s.delete(t.id);
        else if ((t.kind === "audio" || t.kind === "video") && t.progress.state !== "saved") {
          delete t.owner;
          delete t.leaseUntil;
          t.progress = { state: "paused", fileId: t.fileId, reason: "missingLocal" };
          s.put(t);
        }
      }
  });
}
