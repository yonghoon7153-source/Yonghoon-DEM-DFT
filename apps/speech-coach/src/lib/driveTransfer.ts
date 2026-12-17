import {
  DRIVE_CHUNK_BYTES,
  MAX_DRIVE_RETRIES,
  driveRecovery,
  type DriveVideoPort,
  type ProbeResult,
} from "./driveVideo.ts";
import { DriveError, Hold, verified, type Task } from "./driveFiles.ts";
import { stopped } from "./driveHash.ts";

export function retryProgress(job: Task, error: unknown, now = Date.now(), offline = false) {
  const fileId = job.fileId;
  if (error instanceof Hold) {
    job.progress = { state: "paused", fileId, reason: error.reason };
    return;
  }
  if (offline) {
    job.progress = { state: "retry", fileId, nextAt: new Date(now).toISOString(), resume: "probe" };
    return;
  }
  const fail = error instanceof DriveError ? error : new DriveError(0);
  const action = driveRecovery(fail);
  if (action !== "restart" && action !== "probe" && action !== "verify") {
    job.progress = { state: "paused", fileId, reason: action };
  } else if (job.retries >= MAX_DRIVE_RETRIES) {
    job.progress = { state: "paused", fileId, reason: "retryLimit" };
  } else {
    const delay = Math.max(fail.retryAfterMs || 0, 2 ** job.retries * 1000 + Math.random() * 1000);
    job.retries++;
    job.progress = {
      state: "retry",
      fileId,
      nextAt: new Date(now + Math.min(delay, 86400000)).toISOString(),
      resume: action === "restart" ? "restart" : "probe",
    };
  }
}

type Checkpoint = (job: Task) => Promise<void>;
/** 인증, 원본과 해시가 확인된 작업 하나를 실행한다. 네트워크에 쓰기 전마다 취소·임대 유효성을 재확인한다. */
export async function transfer(port: DriveVideoPort, job: Task, file: Blob, signal: AbortSignal, save: Checkpoint) {
  const total = job.source.bytes;
  if (!job.accountRef || port.accountRef !== job.accountRef) throw new Hold("signIn");
  if (!total || file.size !== total) throw new Hold("missingLocal");
  const checkpoint = async () => {
    if (signal.aborted) throw stopped();
    await save(job);
    if (signal.aborted) throw stopped();
  };
  const checkRemote = async (id: string, required: boolean) => {
    const got = await port.inspect(id, signal);
    if (!got) {
      if (required) throw new DriveError(503);
      return false;
    }
    if (!verified(job, id, got)) throw new Hold("integrity");
    job.progress = { state: "saved", fileId: id, verifiedAt: new Date().toISOString() };
    delete job.snapshot;
    await checkpoint();
    return true;
  };
  const hadId = !!job.fileId;
  if (job.fileId && (await checkRemote(job.fileId, false))) return;
  const remaining = await port.availableBytes(signal);
  if (remaining !== null && remaining < BigInt(total)) throw new Hold("quota");
  const id = job.fileId || (await port.reserveId(signal));
  job.fileId = id;
  const canProbe = hadId && (job.progress.state !== "retry" || job.progress.resume === "probe");
  const before = job.progress.state === "uploading" ? job.progress.confirmedBytes : 0;
  job.progress = { state: "uploading", fileId: id, confirmedBytes: before };
  await checkpoint();
  const finish = async (result: ProbeResult) => {
    if (result.status !== "complete") return false;
    if (!verified(job, id, result.file)) throw new Hold("integrity");
    return checkRemote(id, true);
  };
  let next = 0;
  let resume = false;
  if (canProbe) {
    const probe = await port.probe(job.id, total, signal);
    if (await finish(probe)) return;
    if (probe.status === "incomplete") {
      if (probe.nextByte < before || probe.nextByte >= total) throw new Hold("integrity");
      next = probe.nextByte;
      resume = true;
    }
  }
  if (!resume) {
    await port.forgetSession(job.id);
    await checkpoint();
    try {
      await port.begin(job, id, signal);
    } catch (e) {
      if (e instanceof DriveError && e.status === 409 && (await checkRemote(id, false))) return;
      throw e;
    }
  }
  while (next < total) {
    job.progress = { state: "uploading", fileId: id, confirmedBytes: next };
    await checkpoint();
    const end = Math.min(total, next + DRIVE_CHUNK_BYTES);
    let r: ProbeResult;
    try {
      r = await port.put(job.id, next, total, file.slice(next, end, job.source.mime.split(";")[0]), signal);
    } catch (e) {
      if (!(e instanceof Hold) || e.reason !== "integrity") throw e;
      r = await port.probe(job.id, total, signal);
    }
    if (r.status === "incomplete" && (r.nextByte <= next || r.nextByte > end || r.nextByte >= total))
      r = await port.probe(job.id, total, signal);
    if (await finish(r)) return;
    if (r.status === "expired") throw new DriveError(410);
    if (r.status !== "incomplete" || r.nextByte <= next || r.nextByte > end || r.nextByte >= total)
      throw new Hold("integrity");
    next = r.nextByte;
  }
}
