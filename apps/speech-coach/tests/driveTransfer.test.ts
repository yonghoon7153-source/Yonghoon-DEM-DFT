import test from "node:test";
import assert from "node:assert/strict";
import { transfer, retryProgress } from "../src/lib/driveTransfer.ts";
import { quota, trustedSession } from "../src/lib/googleDrive.ts";
import {
  describe,
  DriveError,
  Hold,
  parseItem,
  reportBlob,
  readReport,
  uid,
  type Task,
} from "../src/lib/driveFiles.ts";
import { DRIVE_CHUNK_BYTES as chunk, type DriveVideoPort, type UploadReceipt } from "../src/lib/driveVideo.ts";
import { eligible } from "../src/lib/driveJobs.ts";

const file = new Blob([new Uint8Array(chunk + 77)], { type: "audio/webm" });
function fixture() {
  const job: Task = {
    version: 1,
    id: uid(),
    accountRef: "a",
    unique: "a/b",
    kind: "audio",
    approvedAt: new Date(0).toISOString(),
    sha256: "c".repeat(64),
    progress: { state: "queued" },
    retries: 0,
    source: { key: "k", at: "", bytes: file.size, mime: file.type },
  };
  const receipt: UploadReceipt = {
    bytes: file.size,
    uploadId: job.id,
    fileId: "reservation",
    sha256: job.sha256,
    trashed: false,
  };
  const requests: string[] = [];
  const box: { remote: UploadReceipt | null } = { remote: null };
  const port: DriveVideoPort = {
    accountRef: "a",
    availableBytes: async () => BigInt(file.size),
    reserveId: async () => {
      requests.push("reserve");
      return receipt.fileId;
    },
    inspect: async () => box.remote,
    forgetSession: async () => {},
    begin: async () => {
      requests.push("begin");
    },
    probe: async () => {
      requests.push("probe");
      return { status: "incomplete", nextByte: chunk };
    },
    put: async (_, start, _total, b) => {
      requests.push(start + "+" + b.size);
      if (start === 0) return { status: "incomplete", nextByte: chunk };
      box.remote = receipt;
      return { status: "complete", file: receipt };
    },
    trash: async () => {},
  };
  const run = (sig = new AbortController().signal) =>
    transfer(port, job, file, sig, async (x) => {
      if (!requests.includes("begin")) assert.equal(x.fileId, "reservation");
    });
  return { job, port, receipt, run, box, requests };
}
test("예약 ID 고정, 8MiB 청크와 마지막 77바이트 확인 후에만 완료", async () => {
  const { job, run, requests } = fixture();
  await run();
  assert.deepEqual(requests, ["reserve", "begin", "0+" + chunk, chunk + "+77"]);
  assert.equal(job.progress.state, "saved");
});
test("중간 연결 끊김 후 상태를 조회하고 승인 바이트부터 보낸다", async () => {
  const { job, port, run, requests } = fixture();
  const put = port.put;
  port.put = async () => {
    throw new DriveError(503);
  };
  await run().catch((e) => retryProgress(job, e));
  assert.equal(job.retries, 1);
  port.put = put;
  await run();
  assert.deepEqual(requests, ["reserve", "begin", "probe", chunk + "+77"]);
});
test("마지막 응답이 유실되면 이미 저장된 ID를 복구하며 새 파일을 만들지 않는다", async () => {
  const { job, port, run, box, receipt, requests } = fixture();
  port.put = async () => {
    box.remote = receipt;
    throw new DriveError(0);
  };
  await run().catch((e) => retryProgress(job, e));
  await run();
  assert.equal(job.progress.state, "saved");
  assert.deepEqual(requests, ["reserve", "begin"]);
});
test("유실된 세션은 기존 ID 재사용, 계정 변경·용량 부족·체크섬 불일치는 중단", async () => {
  const { job, port, run, receipt, requests } = fixture();
  job.fileId = receipt.fileId;
  port.probe = async () => ({ status: "expired" });
  await run();
  assert.equal(requests[0], "begin");
  for (const reason of ["signIn", "quota", "integrity"]) {
    const x = fixture();
    if (reason === "signIn") x.job.accountRef = "other";
    if (reason === "quota") x.port.availableBytes = async () => BigInt(1);
    if (reason === "integrity") x.receipt.sha256 = undefined;
    await assert.rejects(x.run(), (e) => e instanceof Hold && e.reason === reason);
    assert.notEqual(x.job.progress.state, "saved");
  }
});
test("오류가 반복돼도 한 번만 Range를 다시 확인하고, 취소 후 다음 PUT 금지", async () => {
  const { port, run } = fixture();
  port.put = port.probe = async () => ({ status: "incomplete", nextByte: 0 });
  await assert.rejects(run(), Hold);
  const x = fixture(),
    ctrl = new AbortController();
  x.port.begin = async () => ctrl.abort();
  await assert.rejects(x.run(ctrl.signal), { name: "AbortError" });
  assert.deepEqual(x.requests, ["reserve"]);
});
test("오프라인은 횟수를 쓰지 않으며 Retry-After, 임대, 재시도 상한 준수", () => {
  const { job } = fixture();
  retryProgress(job, new DriveError(0), 20, true);
  assert.equal(job.retries, 0);
  job.leaseUntil = 21;
  assert.equal(eligible(job, 20), false);
  retryProgress(job, new DriveError(429, "", 125000), 20);
  assert.equal(eligible(job, 125019), false);
  assert.equal(eligible(job, 125020), true);
  for (let i = 0; i < 6; i++) retryProgress(job, new DriveError(500));
  assert.equal(job.retries, 6);
  assert.equal(job.progress.state, "paused");
});
test("Google 전송 URL, 파일 범위, 소유와 quota int64 검사", () => {
  const uri = "https://www.googleapis.com/upload/drive/v3/files?upload_id=sample";
  assert.equal(trustedSession(uri), uri);
  for (const u of [
    null,
    uri.replace("https", "http"),
    uri.replace(".com", ".com.example"),
    uri.replace("files", "other"),
  ])
    assert.throws(() => trustedSession(u));
  assert.equal(quota({ storageQuota: { limit: "9223372036854775807", usage: "9223372036854775806" } }), BigInt(1));
  const props = describe("text/plain", uid());
  const item = { ...props, id: "x", size: "123", ownedByMe: true, trashed: false };
  assert.equal(parseItem(item)?.kind, "script");
  for (const changes of [{ ownedByMe: false }, { appProperties: {} }, { name: "other" }, { id: "../f" }])
    assert.equal(parseItem({ ...item, ...changes }), null);
});
test("리포트에는 원문·개인 설정·영상 경로가 없다", async () => {
  const saved = reportBlob({
    date: "2026-12-17",
    summary: { durationSec: 45 },
    axes: [],
    findings: [{ severity: "P2", note: "천천히" }],
    transcript: "기밀",
    video: { key: "기밀" },
    settings: { name: "기밀" },
  } as any);
  assert.ok(!(await saved.text()).includes("기밀"));
  assert.deepEqual(await readReport(saved), ["2026-12-17 · 45초", "천천히"]);
});
