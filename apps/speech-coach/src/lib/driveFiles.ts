import { driveMetadata, type DriveJobV1, type DrivePause, type UploadReceipt } from "./driveVideo.ts";
import type { SessionRecord, VisualSummary } from "./types.ts";

export type ItemKind = "script" | "report" | "video" | "audio";
export const kindLabel: Record<ItemKind, string> = {
  script: "대본",
  report: "리포트",
  video: "녹화",
  audio: "녹음",
};
export const MAX_SCRIPT = 30000;
export const MAX_DOCUMENT = 1024 * 1024;
export type Source = { kind: ItemKind; sessionId?: string; part?: number; snapshot?: ArrayBuffer };
export type Task = DriveJobV1 &
  Source & {
    unique: string;
    fileId?: string;
    owner?: string;
    leaseUntil?: number;
  };
export type DriveItem = UploadReceipt & { kind: ItemKind; mime: string; filename: string; created: string };

export const pauseMessage: Record<DrivePause, string> = {
  signIn: "인증이 만료됐어요. 같은 계정으로 다시 연결해 주세요.",
  quota: "Drive 공간이 부족해요. 공간을 확보한 뒤 다시 시도해 주세요.",
  permission: "Drive 권한을 확인해 주세요. 기기 파일은 그대로예요.",
  missingLocal: "기기 원본이 삭제되었거나 변경됐어요.",
  integrity: "전송한 파일과 원본이 같은지 확인할 수 없어 멈췄어요.",
  retryLimit: "여러 번 연결이 끊겼어요. 연결을 확인한 뒤 다시 시도해 주세요.",
  policy: "처리할 수 없는 파일이거나 브라우저에서 전송을 허용하지 않아요.",
};
export class Hold extends Error {
  reason: DrivePause;
  constructor(reason: DrivePause) {
    super(pauseMessage[reason]);
    this.reason = reason;
  }
}
export class DriveError extends Error {
  status: number;
  reason?: string;
  retryAfterMs?: number;
  constructor(status: number, reason?: string, retryAfterMs?: number) {
    super("Drive 요청 실패");
    this.status = status;
    this.reason = reason;
    this.retryAfterMs = retryAfterMs;
  }
}
export function messageFor(error: unknown): string {
  if (error instanceof Hold) return error.message;
  if (error instanceof DriveError) {
    if (error.status === 401) return pauseMessage.signIn;
    if (error.reason === "storageQuotaExceeded") return pauseMessage.quota;
    if (error.status === 403) return pauseMessage.permission;
    if (error.status === 404) return "파일이 없어요. 목록을 새로고침해 주세요.";
    return "Drive에 연결하지 못했어요. 네트워크를 확인해 주세요.";
  }
  return "저장 공간과 브라우저 설정을 확인해 주세요. 기기 파일을 내려받을 수 있어요.";
}

export const uid = () => {
  const bytes = crypto.getRandomValues(new Uint8Array(16));
  bytes[6] = (bytes[6] & 15) | 64;
  bytes[8] = (bytes[8] & 63) | 128;
  return Array.from(bytes, (x, i) => ([4, 6, 8, 10].includes(i) ? "-" : "") + x.toString(16).padStart(2, "0")).join(
    "",
  );
};
export const validFileId = (id: unknown): id is string =>
  typeof id === "string" && /^[a-zA-Z0-9_-]{1,200}$/.test(id);
const uploadId = /^[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}$/i;
const formats: Record<string, [ItemKind, string]> = {
  "video/mp4": ["video", "mp4"],
  "video/webm": ["video", "webm"],
  "audio/webm": ["audio", "webm"],
  "audio/mp4": ["audio", "m4a"],
  "audio/ogg": ["audio", "ogg"],
  "text/plain": ["script", "txt"],
  "application/json": ["report", "json"],
};
export function describe(mime: string, id: string) {
  const mimeType = mime.split(";")[0].trim().toLowerCase();
  if (!uploadId.test(id) || !Object.prototype.hasOwnProperty.call(formats, mimeType)) throw new Hold("policy");
  const [kind, ext] = formats[mimeType];
  const name = `${kind === "video" ? "practice" : kind}-${id}.${ext}`;
  return { kind, mimeType, name, appProperties: { schema: "1", uploadId: id } };
}
export function metadata(job: DriveJobV1) {
  const { kind, ...props } = describe(job.source.mime, job.id);
  return kind === "video" ? driveMetadata(job) : props;
}

export function parseItem(raw: any): DriveItem | null {
  const id = raw?.appProperties?.uploadId;
  if (
    !validFileId(raw?.id) ||
    raw?.ownedByMe !== true ||
    typeof raw.trashed !== "boolean" ||
    raw.appProperties?.schema !== "1" ||
    typeof id !== "string" ||
    typeof raw.mimeType !== "string" ||
    !Number.isSafeInteger(Number(raw.size)) ||
    !(Number(raw.size) > 0)
  )
    return null;
  try {
    const { kind, name, mimeType } = describe(raw.mimeType, id);
    if (name !== raw.name) return null;
    return {
      fileId: raw.id,
      uploadId: id,
      bytes: Number(raw.size),
      sha256: raw.sha256Checksum,
      trashed: raw.trashed,
      kind,
      mime: mimeType,
      filename: name,
      created: String(raw.createdTime || ""),
    };
  } catch {
    return null;
  }
}
export function verified(job: DriveJobV1, fileId: string, got: UploadReceipt) {
  return (
    !got.trashed &&
    got.uploadId === job.id &&
    got.fileId === fileId &&
    got.bytes === job.source.bytes &&
    /^[a-f\d]{64}$/i.test(job.sha256) &&
    got.sha256 === job.sha256
  );
}

export const scriptBlob = (text: string) => new Blob([text], { type: "text/plain" });
// 내보낸 리포트에 원문·질의응답·개인 설정·원본 경로·음성 키는 포함하지 않는다.
export function reportBlob(rec: SessionRecord) {
  const { durationSec, syllablesPerMin, meanVolumeDb, fillersPerMin, cameraFacingPct, smileMean } = rec.summary;
  const report = {
    format: "rehearsal-report/1",
    date: rec.date,
    durationSec,
    metrics: { syllablesPerMin, meanVolumeDb, fillersPerMin, cameraFacingPct, smileMean },
    scores: rec.axes.map(({ axis, score }) => ({ axis, score })),
    feedback: rec.findings.map(({ severity, note }) => ({ severity, note })),
    visual: rec.visual,
  };
  return new Blob([JSON.stringify(report, null, 2)], { type: "application/json" });
}
export function visualReportBlob(date: string, visual: VisualSummary) {
  return new Blob(
    [
      JSON.stringify(
        {
          format: "rehearsal-report/1",
          date,
          durationSec: visual.durationSec || 0,
          visual,
          scores: [],
          feedback: [],
        },
        null,
        2,
      ),
    ],
    { type: "application/json" },
  );
}
export async function readReport(blob: Blob): Promise<string[]> {
  if (blob.size > MAX_DOCUMENT) throw new Hold("policy");
  const r = JSON.parse(await blob.text());
  const labels: Record<string, string> = {
    delivery: "전달",
    nonverbal: "비언어",
    content: "내용",
    qa: "질문과 답변",
  };
  if (
    r?.format !== "rehearsal-report/1" ||
    !/^\d{4}-\d\d-\d\d$/.test(r.date) ||
    !Number.isFinite(r.durationSec) ||
    !Array.isArray(r.scores) ||
    !Array.isArray(r.feedback)
  )
    throw new Hold("policy");
  return [
    `${r.date} · ${Math.round(r.durationSec)}초`,
    ...(!r.metrics
      ? []
      : [
          ["syllablesPerMin", "말 속도", "음절/분"],
          ["meanVolumeDb", "평균 음량", "dB"],
          ["fillersPerMin", "간투사", "회/분"],
          ...(!r.visual
            ? [
                ["cameraFacingPct", "얼굴 정면", "%"],
                ["smileMean", "미소 신호", ""],
              ]
            : []),
        ]
          .filter(([key]) => Object.prototype.hasOwnProperty.call(r.metrics, key))
          .map(([key, title, unit]) => {
            const value = r.metrics[key];
            return title + " · " + (Number.isFinite(value) ? String(+value.toFixed(2)) + unit : "측정 불가");
          })),
    ...r.scores
      .slice(0, 4)
      .map(
        (x: any) =>
          `${labels[x.axis] || "지표"} · ${Number.isFinite(x.score) ? Math.round(x.score) + "점" : "측정 불가"}`,
      ),
    ...(!r.visual
      ? []
      : [
          ["얼굴 정면", r.visual.facing, "%"],
          ["정면 시선 추정", r.visual.gaze, "%"],
          ["미소 신호", r.visual.smile, ""],
          ["어깨 기울기", r.visual.shoulderTilt, "°"],
          ["몸통 기울기", r.visual.torsoLean, "°"],
          ["손동작", r.visual.gestures, "%"],
        ].map(([k, v, u]) => k + " · " + (Number.isFinite(v) ? String(v) + u : "측정 불가"))),
    ...r.feedback.slice(0, 30).map((x: any) => String(x.note || "").slice(0, 500)),
  ];
}

export function download(blob: Blob, name: string) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = name;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 60000);
}
