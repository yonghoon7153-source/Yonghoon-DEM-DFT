// 기기 안의 녹화만 담당한다. 연결이 바뀌면 각각 재생 가능한 파일을 한 기록으로 묶는다.
import { VIDEO_CAP_BYTES, videosToEvict } from "./loop.ts";

const DB = "rehearsal-lab-video";
const STORE = "videos";

export interface VideoMeta {
  key: string;
  bytes: number;
  at: string;
  mime: string;
}
type Row = { meta: VideoMeta; blob: Blob; more?: Blob[] };

function open(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    if (typeof indexedDB === "undefined") return reject(new Error("IndexedDB 없음"));
    const r = indexedDB.open(DB, 1);
    r.onupgradeneeded = () => r.result.createObjectStore(STORE);
    r.onsuccess = () => resolve(r.result);
    r.onerror = () => reject(r.error);
  });
}

// put 성공 후에도 iOS에서 용량 부족으로 트랜잭션이 취소될 수 있다. 교체와 정리를 한 번에 확정한다.
async function tx<T>(mode: IDBTransactionMode, run: (store: IDBObjectStore, done: (value: T) => void) => void): Promise<T> {
  const db = await open();
  try {
    return await new Promise<T>((resolve, reject) => {
      const tr = db.transaction(STORE, mode);
      let result: T;
      tr.oncomplete = () => resolve(result);
      tr.onabort = () => reject(tr.error ?? new Error("저장 취소"));
      run(tr.objectStore(STORE), (value) => { result = value; });
    });
  } finally { db.close(); }
}

function inspect(store: IDBObjectStore, done: (items: VideoMeta[]) => void) {
  const list: VideoMeta[] = [];
  const cursor = store.openCursor();
  cursor.onsuccess = () => {
    if (!cursor.result) return done(list);
    list.push(cursor.result.value.meta);
    cursor.result.continue();
  };
}

export const listVideos = () => tx<VideoMeta[]>("readonly", inspect);

export function getClips(key: string): Promise<Blob[]> {
  return tx("readonly", (store, done) => {
    const request = store.get(key);
    request.onsuccess = () => {
      const row = request.result as Row | undefined;
      done(row ? [row.blob, ...(row.more ?? [])] : []);
    };
  });
}
export async function getVideo(key: string): Promise<Blob | null> {
  return (await getClips(key))[0] ?? null;
}
export function deleteVideo(key: string): Promise<void> {
  return tx("readwrite", (store, done) => {
    store.delete(key);
    done();
  });
}

export async function saveVideo(key: string, blob: Blob, more: Blob[] = []): Promise<{ saved: boolean; evicted: string[] }> {
  const bytes = more.reduce((total, file) => total + file.size, blob.size);
  if (bytes > VIDEO_CAP_BYTES) return { saved: false, evicted: [] };
  const meta: VideoMeta = { key, bytes, at: new Date().toISOString(), mime: blob.type };
  return tx("readwrite", (store, done) => {
    inspect(store, (list) => {
      const evicted = videosToEvict(list.filter((entry) => entry.key !== key), bytes);
      try {
        // 데이터 복제 실패 시 기존 파일이 지워지지 않도록 put부터 예약한다.
        store.put({ meta, blob, more }, key);
        for (const id of evicted) store.delete(id);
        done({ saved: true, evicted });
      } catch { store.transaction.abort(); }
    });
  });
}
