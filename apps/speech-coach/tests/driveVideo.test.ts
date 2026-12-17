import test from "node:test";
import assert from "node:assert/strict";
import { DEFAULT_VIDEO_DESTINATION, DRIVE_CHUNK_BYTES, DRIVE_FILE_SCOPE, MAX_DRIVE_RETRIES,
  driveMetadata, driveRecovery, nextDriveByte, type DriveJobV1 } from "../src/lib/driveVideo.ts";

const job: DriveJobV1 = {
  version: 1, id:"3445fb72-25a1-495c-9824-67f566546654", accountRef:"local-account",
  source:{ key:"my-session", mime:"video/webm;codecs=vp9,opus", bytes:137, at:"2026-12-17T12:34:56Z" },
  sha256:"a".repeat(64), retries:0, approvedAt:"2026-12-17T13:00:00Z", progress:{ state:"queued" },
};

test("Drive는 기본 비활성, 원격 메타데이터는 허용 목록만", () => {
  assert.deepEqual(DEFAULT_VIDEO_DESTINATION,{kind:"local"});
  assert.equal(DRIVE_FILE_SCOPE,"https://www.googleapis.com/auth/drive.file");
  assert.equal(DRIVE_CHUNK_BYTES%(256*1024),0);
  assert.equal(MAX_DRIVE_RETRIES,6);
  const unexpected = {...job,transcript:"발표 원문",name:"이름",settings:{},accountRef:"hidden"};
  assert.deepEqual(driveMetadata(unexpected),{
    name:"practice-"+job.id+".webm", mimeType:"video/webm", appProperties:{schema:"1",uploadId:job.id},
  });
  assert.equal(driveMetadata({...job,source:{...job.source,mime:"video/mp4"}}).name,"practice-"+job.id+".mp4");
  assert.throws(()=>driveMetadata({...job,id:"session-민감한파일명"}));
  assert.throws(()=>driveMetadata({...job,source:{...job.source,mime:"audio/wav"}}));
});

test("308 Range는 마지막 바이트를 포함한다. 누락, 부분 수신, 잘못된 응답", () => {
  assert.equal(nextDriveByte(null,137),0);
  assert.equal(nextDriveByte("bytes=0-0",137),1);
  assert.equal(nextDriveByte("bytes=0-42",137),43);
  assert.equal(nextDriveByte("bytes=0-136",137),137);
  for(const bad of ["bytes=1-4","bytes=0-137","bytes=0--1","0-10","bytes=0-9999999999999999999"])
    assert.throws(()=>nextDriveByte(bad,137));
  assert.throws(()=>nextDriveByte(null,0));
});

test("세션 확인·재시작·중복 확인과 용량·권한 보류를 구분한다", () => {
  for (const status of [0,408,500,503]) assert.equal(driveRecovery({status}),"probe");
  for (const status of [404,410,429]) assert.equal(driveRecovery({status}),"restart");
  assert.equal(driveRecovery({status:409}),"verify");
  assert.equal(driveRecovery({status:401}),"signIn");
  assert.equal(driveRecovery({status:403,reason:"storageQuotaExceeded"}),"quota");
  assert.equal(driveRecovery({status:403,reason:"userRateLimitExceeded"}),"restart");
  assert.equal(driveRecovery({status:403,reason:"rateLimitExceeded"}),"restart");
  assert.equal(driveRecovery({status:403}),"permission");
  assert.equal(driveRecovery({status:400}),"policy");
});
