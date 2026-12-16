// 연습 영상 보관 — 기기 안 IndexedDB 만 (서버에 자동으로 올리지 않는다).
// 한도 VIDEO_CAP_BYTES 를 넘으면 오래된 영상부터 지운다. 기록 화면에서 하나씩 지울 수 있다.
// 못 하는 것: 사파리 사설 모드 등 IndexedDB 가 막힌 브라우저 — 그때는 저장을 건너뛰고 안내만 한다.

import { VIDEO_CAP_BYTES, videosToEvict } from "./loop.ts";

const DB = "rehearsal-lab-video";
const STORE = "videos";

function open(): Promise<IDBDatabase> {
  return new Promise((res, rej) => {
    if (typeof indexedDB === "undefined") return rej(new Error("IndexedDB 없음"));
    const r = indexedDB.open(DB, 1);
    r.onupgradeneeded = () => r.result.createObjectStore(STORE);
    r.onsuccess = () => res(r.result);
    r.onerror = () => rej(r.error);
  });
}
function tx<T>(mode: IDBTransactionMode, fn: (s: IDBObjectStore) => IDBRequest<T>): Promise<T> {
  return open().then(
    (db) =>
      new Promise<T>((res, rej) => {
        const req = fn(db.transaction(STORE, mode).objectStore(STORE));
        req.onsuccess = () => res(req.result);
        req.onerror = () => rej(req.error);
      }),
  );
}

export interface VideoMeta {
  key: string;
  bytes: number;
  at: string;
  mime: string;
}

export async function listVideos(): Promise<VideoMeta[]> {
  const all = (await tx("readonly", (s) => s.getAll())) as { meta: VideoMeta }[];
  return all.map((x) => x.meta);
}
export async function getVideo(key: string): Promise<Blob | null> {
  const r = (await tx("readonly", (s) => s.get(key))) as { blob: Blob } | undefined;
  return r?.blob ?? null;
}
export async function deleteVideo(key: string): Promise<void> {
  await tx("readwrite", (s) => s.delete(key));
}
/** 저장 (한도 넘으면 오래된 것부터 지우고) · 지운 키를 돌려준다 */
export async function saveVideo(key: string, blob: Blob): Promise<{ saved: boolean; evicted: string[] }> {
  if (blob.size > VIDEO_CAP_BYTES) return { saved: false, evicted: [] };
  const evicted = videosToEvict(await listVideos(), blob.size);
  for (const k of evicted) await deleteVideo(k);
  const meta: VideoMeta = { key, bytes: blob.size, at: new Date().toISOString(), mime: blob.type };
  await tx("readwrite", (s) => s.put({ meta, blob }, key));
  return { saved: true, evicted };
}
