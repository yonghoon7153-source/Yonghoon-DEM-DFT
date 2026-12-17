import {
  DRIVE_FILE_SCOPE,
  nextDriveByte,
  type DriveVideoPort,
  type DriveJobV1,
  type ProbeResult,
} from "./driveVideo.ts";
import { DriveError, Hold, metadata, parseItem, validFileId, type DriveItem, uid } from "./driveFiles.ts";
import { stopped } from "./driveHash.ts";

const HOST = "https://www.googleapis.com";
const api = HOST + "/drive/v3/";
const fields = "id,name,mimeType,size,sha256Checksum,appProperties,ownedByMe,trashed,createdTime";
export function trustedSession(value: string | null) {
  if (!value) throw new Hold("policy");
  const url = new URL(value, HOST);
  if (
    !value.startsWith(HOST + "/") ||
    url.origin !== HOST ||
    url.username ||
    url.password ||
    url.pathname !== "/upload/drive/v3/files" ||
    !url.searchParams.get("upload_id")
  )
    throw new Hold("policy");
  return url.href;
}
function fileUrl(id: string) {
  if (!validFileId(id)) throw new Hold("policy");
  return api + "files/" + id;
}
type About = {
  user?: { permissionId?: string; emailAddress?: string };
  storageQuota?: { usage?: string; limit?: string };
};
export function quota(about: About): bigint | null {
  const { usage, limit } = about.storageQuota || {};
  if (!limit || !usage || !/^\d+$/.test(limit) || !/^\d+$/.test(usage) || typeof BigInt !== "function") return null;
  return BigInt(limit) < BigInt(usage) ? BigInt(0) : BigInt(limit) - BigInt(usage);
}
async function alias(id?: string) {
  if (!id) throw new Hold("permission");
  const key = "rehearsal-lab/drive-salt";
  let salt = localStorage.getItem(key);
  if (!salt) {
    salt = uid();
    localStorage.setItem(key, salt);
  }
  const bytes = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(salt + "/" + id));
  return Array.from(new Uint8Array(bytes), (x) => x.toString(16).padStart(2, "0")).join("");
}

export class GoogleDrive implements DriveVideoPort {
  #token: string;
  #ref = "";
  #sessions = new Map<string, string>();
  #lifetime = new AbortController();
  get accountRef() {
    return this.#ref;
  }
  get signal() {
    return this.#lifetime.signal;
  }
  constructor(token: string) {
    this.#token = token;
  }
  async open() {
    const a = await this.about(this.signal);
    this.#ref = await alias(a.user?.permissionId);
    return a.user?.emailAddress || "선택한 Google 계정";
  }
  close(revoke = false) {
    this.#lifetime.abort();
    this.#sessions.clear();
    const token = this.#token;
    this.#token = "";
    if (revoke && token) {
      try {
        oauth()?.revoke(token, () => {});
      } catch {
        /* 사용자는 Google 계정에서도 접근 권한을 제거할 수 있다. */
      }
    }
  }

  // Body까지 읽을 때 취소와 시간 제한이 살아 있도록 응답 소비를 같은 범위에 둔다.
  private async call<T>(
    url: string,
    signal: AbortSignal,
    read: (r: Response) => Promise<T>,
    options: RequestInit = {},
    accepted: number[] = [],
  ) {
    if (!this.#token || this.signal.aborted || signal.aborted) throw stopped();
    const c = new AbortController();
    const abort = () => c.abort();
    this.signal.addEventListener("abort", abort, { once: true });
    signal.addEventListener("abort", abort, { once: true });
    const timer = setTimeout(abort, url.endsWith("?alt=media") ? 300000 : 60000);
    try {
      const r = await fetch(url, {
        ...options,
        signal: c.signal,
        credentials: "omit",
        redirect: "error",
        cache: "no-store",
        referrerPolicy: "no-referrer",
        headers: { ...options.headers, Authorization: "Bearer " + this.#token },
      });
      if (!r.ok && !accepted.includes(r.status)) {
        const value = r.headers.get("Retry-After");
        const after = value ? (/^\d+$/.test(value) ? Number(value) * 1000 : Date.parse(value) - Date.now()) : 0;
        const reason = (await r.json().catch(() => null))?.error?.errors?.[0]?.reason;
        throw new DriveError(r.status, reason, Number.isFinite(after) ? Math.max(0, after) : undefined);
      }
      return await read(r);
    } catch (error) {
      if (signal.aborted || this.signal.aborted) throw stopped();
      if (error instanceof Hold || error instanceof DriveError) throw error;
      throw new DriveError(0);
    } finally {
      clearTimeout(timer);
      signal.removeEventListener("abort", abort);
      this.signal.removeEventListener("abort", abort);
    }
  }
  private async about(signal: AbortSignal): Promise<About> {
    return this.call(api + "about?fields=user(permissionId,emailAddress),storageQuota(limit,usage)", signal, (r) =>
      r.json(),
    );
  }
  async availableBytes(signal: AbortSignal) {
    const a = await this.about(signal);
    if ((await alias(a.user?.permissionId)) !== this.accountRef) throw new Hold("signIn");
    return quota(a);
  }
  async reserveId(signal: AbortSignal) {
    const id = await this.call(
      api + "files/generateIds?count=1&space=drive",
      signal,
      async (r) => (await r.json()).ids?.[0],
    );
    if (!validFileId(id)) throw new Hold("policy");
    return id;
  }
  async inspect(id: string, signal: AbortSignal) {
    return this.call(
      fileUrl(id) + "?fields=" + fields,
      signal,
      async (r) => {
        if (r.status === 404) return null;
        const item = parseItem(await r.json());
        if (!item || item.fileId !== id) throw new Hold("integrity");
        return item;
      },
      {},
      [404],
    );
  }
  async begin(job: DriveJobV1, fileId: string, signal: AbortSignal) {
    if (!validFileId(fileId) || job.accountRef !== this.accountRef) throw new Hold("permission");
    const props = metadata(job);
    const location = await this.call(
      HOST + "/upload/drive/v3/files?uploadType=resumable&fields=" + fields,
      signal,
      async (r) => trustedSession(r.headers.get("Location")),
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json; charset=UTF-8",
          "X-Upload-Content-Type": props.mimeType,
          "X-Upload-Content-Length": String(job.source.bytes),
        },
        body: JSON.stringify({ id: fileId, ...props }),
      },
    );
    this.#sessions.set(job.id, location);
  }
  private async transfer(
    jobId: string,
    total: number,
    range: string,
    signal: AbortSignal,
    body?: Blob,
  ): Promise<ProbeResult> {
    const location = this.#sessions.get(jobId);
    if (!location) return { status: "expired" };
    return this.call<ProbeResult>(
      location,
      signal,
      async (r) => {
        if (r.status === 308) {
          let nextByte: number;
          try {
            nextByte = nextDriveByte(r.headers.get("Range"), total);
          } catch {
            throw new Hold("integrity");
          }
          return { status: "incomplete", nextByte };
        }
        if (r.status === 404 || r.status === 410) return { status: "expired" };
        const file = parseItem(await r.json());
        if (!file) throw new Hold("integrity");
        return { status: "complete", file };
      },
      { method: "PUT", headers: { "Content-Range": range }, body: body || new Blob([]) },
      [308, 404, 410],
    );
  }
  probe(jobId: string, total: number, signal: AbortSignal) {
    return this.transfer(jobId, total, `bytes */${total}`, signal);
  }
  put(jobId: string, start: number, total: number, chunk: Blob, signal: AbortSignal) {
    return this.transfer(jobId, total, `bytes ${start}-${start + chunk.size - 1}/${total}`, signal, chunk);
  }
  async forgetSession(id: string) {
    this.#sessions.delete(id);
  }

  async list() {
    const items: DriveItem[] = [];
    const seen = new Set<string>();
    const params = new URLSearchParams({
      q: "trashed = false and 'me' in owners and appProperties has { key='schema' and value='1' }",
      spaces: "drive",
      fields: `nextPageToken,files(${fields})`,
      orderBy: "createdTime desc",
      pageSize: "100",
    });
    while (true) {
      const page = await this.call(api + "files?" + params, this.signal, (r) => r.json());
      for (const raw of page.files || []) {
        const item = parseItem(raw);
        if (item && !item.trashed) items.push(item);
      }
      if (!page.nextPageToken) return items;
      if (seen.has(page.nextPageToken)) throw new Hold("policy");
      seen.add(page.nextPageToken);
      params.set("pageToken", page.nextPageToken);
    }
  }
  async content(item: DriveItem) {
    const check = await this.inspect(item.fileId, this.signal);
    if (
      !check ||
      check.trashed ||
      check.uploadId !== item.uploadId ||
      check.sha256 !== item.sha256 ||
      check.bytes !== item.bytes ||
      check.mime !== item.mime ||
      !check.sha256
    )
      throw new Hold("integrity");
    return this.call(fileUrl(item.fileId) + "?alt=media", this.signal, async (r) => {
      const b = await r.blob();
      if (b.size !== item.bytes) throw new Hold("integrity");
      return b.slice(0, b.size, item.mime);
    });
  }
  async trash(id: string, signal: AbortSignal, expected: string) {
    // 확인 뒤에도 소유·계정·업로드 ID를 재조회한다. 영구 삭제 API는 쓰지 않는다.
    await this.availableBytes(signal);
    const check = await this.inspect(id, signal);
    if (!check || check.trashed || check.uploadId !== expected) throw new Hold("permission");
    const result = await this.call(fileUrl(id) + "?fields=id,trashed", signal, (r) => r.json(), {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ trashed: true }),
    });
    if (!result.trashed || result.id !== id) throw new Hold("integrity");
  }
}

type OAuthReply = { access_token: string; expires_in: string; scope: string; error?: string };
interface OAuth {
  initTokenClient(opts: {
    client_id: string;
    scope: string;
    include_granted_scopes: false;
    prompt: "select_account";
    callback: (r: OAuthReply) => void;
    error_callback: () => void;
  }): { requestAccessToken: () => void };
  revoke(token: string, callback: () => void): void;
}
const oauth = (): OAuth | undefined =>
  (window as Window & { google?: { accounts?: { oauth2?: OAuth } } }).google?.accounts?.oauth2;
let loading: Promise<void> | null = null;
// 외부 스크립트 로드는 사용자가 연결 준비를 선택한 후에만. 실제 팝업은 다음 탭에서 바로 연다.
export function loadOAuth(): Promise<void> {
  if (oauth()) return Promise.resolve();
  if (!loading)
    loading = new Promise<void>((resolve, reject) => {
      const script = document.createElement("script");
      const timer = setTimeout(fail, 15000);
      function fail() {
        clearTimeout(timer);
        script.remove();
        reject(new Hold("permission"));
      }
      script.async = true;
      script.src = "https://accounts.google.com/gsi/client";
      script.onerror = fail;
      script.onload = () => {
        clearTimeout(timer);
        if (oauth()) resolve();
        else fail();
      };
      document.head.appendChild(script);
    }).finally(() => {
      loading = null;
    });
  return loading;
}
export async function authorize(clientId: string) {
  const auth = oauth();
  if (!auth) throw new Hold("permission");
  return new Promise<{ port: GoogleDrive; expiresAt: number }>((resolve, reject) => {
    const timer = setTimeout(cancel, 120000);
    let done = false;
    function cancel() {
      done = true;
      clearTimeout(timer);
      reject(new Hold("permission"));
    }
    const client = auth.initTokenClient({
      client_id: clientId,
      scope: DRIVE_FILE_SCOPE,
      include_granted_scopes: false,
      prompt: "select_account",
      callback: (r) => {
        if (done) return;
        if (
          r.error ||
          !r.access_token ||
          !r.scope?.split(" ").includes(DRIVE_FILE_SCOPE) ||
          !(Number(r.expires_in) > 30)
        )
          return cancel();
        clearTimeout(timer);
        done = true;
        resolve({
          port: new GoogleDrive(r.access_token),
          expiresAt: Date.now() + (Number(r.expires_in) - 30) * 1000,
        });
      },
      error_callback: cancel,
    });
    try {
      client.requestAccessToken();
    } catch {
      cancel();
    }
  });
}
