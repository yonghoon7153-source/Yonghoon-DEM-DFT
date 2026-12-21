// 전송·보존 정책. Google 어댑터와 영속 큐는 이 계약만 공유한다.
import type { VideoMeta } from "./videoStore.ts";

export const DRIVE_FILE_SCOPE = "https://www.googleapis.com/auth/drive.file";
export const DRIVE_CHUNK_BYTES = 8 * 1024 * 1024; // 마지막 외 256 KiB 배수
export const MAX_DRIVE_RETRIES = 6;

export type DrivePause = "signIn" | "quota" | "permission" | "missingLocal" | "integrity" | "retryLimit" | "policy";
export type DriveProgress =
  | { state: "queued" }
  | { state: "uploading"; fileId: string; confirmedBytes: number }
  | { state: "retry"; fileId?: string; nextAt: string; resume: "probe" | "restart" }
  | { state: "paused"; fileId?: string; reason: DrivePause }
  | { state: "saved"; fileId: string; verifiedAt: string }
  | { state: "cancelled" };

// 로컬 전용. 계정 별칭·원본 키를 Drive 속성으로 복사하지 않는다.
export interface DriveJobV1 {
  version: 1;
  id: string;           // 무작위 UUID. 재전송해도 유지
  accountRef: string;   // 로컬 계정 구분자
  source: VideoMeta;    // IndexedDB 키와 메타데이터만. Blob을 복사하지 않는다.
  sha256: string;
  approvedAt: string;  // 이 동영상에 대한 사용자 선택
  retries: number;
  progress: DriveProgress;
}

export type UploadReceipt = { fileId: string; bytes: number; sha256?: string; trashed: boolean; uploadId: string };
export type ProbeResult =
  | { status: "incomplete"; nextByte: number }
  | { status: "complete"; file: UploadReceipt }
  | { status: "expired" };

export type DriveFailure = {
  status: number; // 0 = 연결 단절·시간 초과. 사용자 취소는 별도로 처리
  reason?: string;
  retryAfterMs?: number;
};

// 구현체가 인증·Location을 격리한다. 호출자에게 토큰·세션 URL을 반환하지 않는다.
export interface DriveVideoPort {
  readonly accountRef: string;
  availableBytes(signal: AbortSignal): Promise<bigint | null>;
  reserveId(signal: AbortSignal): Promise<string>;
  inspect(fileId: string, signal: AbortSignal): Promise<UploadReceipt | null>;
  begin(job: DriveJobV1, fileId: string, signal: AbortSignal): Promise<void>;
  probe(jobId: string, total: number, signal: AbortSignal): Promise<ProbeResult>;
  put(jobId: string, start: number, total: number, chunk: Blob, signal: AbortSignal): Promise<ProbeResult>;
  forgetSession(jobId: string): Promise<void>; // 로컬 세션 정보만 폐기
  trash(fileId: string, signal: AbortSignal, expectedUploadId: string): Promise<void>; // 별도 삭제 확인 후
}

export type VideoDestination = { kind: "local" } | { kind: "drive"; port: DriveVideoPort };
export const DEFAULT_VIDEO_DESTINATION: VideoDestination = { kind: "local" };

// 공개 파일명·속성의 허용 목록. 가져온 ID나 날짜를 임의로 파일명에 넣지 않는다.
export function driveMetadata(job: DriveJobV1) {
  if (!/^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$/i.test(job.id)) throw Error("Invalid upload ID");
  const mimeType = job.source.mime.split(";")[0].trim().toLowerCase();
  if (mimeType !== "video/webm" && mimeType !== "video/mp4") throw Error("Unsupported recording");
  return {
    name: `practice-${job.id}.${mimeType.slice(6)}`,
    mimeType,
    appProperties: { schema: "1", uploadId: job.id },
  };
}

// 308 전용. 0부터의 연속 범위이며 마지막 바이트를 포함한다. 308만으로 성공을 확정하지 않는다.
export function nextDriveByte(range: string | null, total: number): number {
  if (!Number.isSafeInteger(total) || total <= 0) throw Error("Invalid total");
  if (range === null) return 0;
  const m = /^bytes=0-(\d+)$/i.exec(range.trim());
  const next = m ? Number(m[1]) + 1 : NaN;
  if (!Number.isSafeInteger(next) || next > total) throw Error("Invalid Drive Range");
  return next;
}

export function driveRecovery({ status, reason }: DriveFailure): "probe" | "restart" | "verify" | DrivePause {
  if (status === 401) return "signIn";
  if (status === 409) return "verify";
  if (status === 403 && reason === "storageQuotaExceeded") return "quota";
  if (status === 403 && (reason === "rateLimitExceeded" || reason === "userRateLimitExceeded")) return "restart";
  if (status === 403) return "permission";
  if (status === 404 || status === 410 || status === 429) return "restart";
  if (status === 0 || status === 408 || (status >= 500 && status < 600)) return "probe";
  return "policy";
}
