import assert from "node:assert/strict";
import test from "node:test";
import {
  acquireMedia, createAudioContext, mediaErrorMessage, releaseScreenLock, requestScreenLock,
} from "../src/lib/media.ts";
import { beginRecording, fileExtension, RECORD_FAILED, RECORD_UNSUPPORTED } from "../src/lib/recording.ts";
import { sttSupported } from "../src/lib/sense.ts";
import { notificationPermission } from "../src/lib/reminder.ts";

// node:test 파일 별 독립 프로세스. OS 장치, 권한, 네트워크를 사용하지 않는다.
const env = globalThis as any;
const current = () => true;
const error = (name: string) => new DOMException("테스트", name);
const stream = (audio: boolean, video: boolean) => {
  const a = audio ? [{ readyState: "live", kind: "audio" }] : [];
  const v = video ? [{ readyState: "live", kind: "video" }] : [];
  return { getAudioTracks: () => a, getVideoTracks: () => v, getTracks: () => [...a, ...v] } as unknown as MediaStream;
};
function device(getUserMedia: (c: MediaStreamConstraints) => unknown, permissions?: unknown) {
  env.window = { isSecureContext: true };
  Object.defineProperties(navigator, {
    mediaDevices: { configurable: true, value: { getUserMedia } },
    permissions: { configurable: true, value: permissions },
  });
}

test("마이크만 고르면 거부해도 카메라를 요청하거나 도와달라고 하지 않는다", async () => {
  const requests: MediaStreamConstraints[]=[];
  device(async opts=>{requests.push(opts);throw error("NotAllowedError")});
  const {stream, warnings}=await acquireMedia(false, current);
  assert.equal(stream,null);
  assert.equal(requests.length,1);
  assert.equal(requests[0].video,false);
  assert.match(warnings.join(" "),/마이크.*허용/);
  assert.doesNotMatch(warnings.join(" "),/카메라/);
});
test("미지원 브라우저 안내는 실제 선택한 장치만 명시한다", async ()=>{
  device(()=>{ throw Error("unreachable") });
  Object.defineProperty(navigator,"mediaDevices",{configurable:true,value:undefined});
  const mic=(await acquireMedia(false,current)).warnings.join(" ");
  assert.match(mic,/마이크/);
  assert.doesNotMatch(mic,/카메라/);
  assert.match((await acquireMedia(true,current)).warnings.join(" "),/카메라와 마이크/);
});
test("보안 연결이 아니면 장치를 열지 않고 HTTPS로 안내한다", async () => {
  let count = 0;
  device(() => { count++; });
  env.window.isSecureContext = false;
  const result = await acquireMedia(true, current);
  assert.equal(count, 0);
  assert.equal(result.stream, null);
  assert.match(result.warnings.join(""), /보안.*https/);
});

test("권한, 미연결, 사용 중, 제약 오류는 원인별로 다음 행동을 안내한다", () => {
  for (const [name, message] of [
    ["NotAllowedError", /권한.*허용/], ["NotFoundError", /찾지.*연결/],
    ["NotReadableError", /다른 앱.*통화/], ["OverconstrainedError", /다른 브라우저/],
    ["PermissionDeniedError", /설정/], ["TrackStartError", /촬영/],
  ] as const) assert.match(mediaErrorMessage(error(name), "mic"), message);
});

test("표준 권장값 → 잡음 억제 해제 → 장치 기본값. exact는 요청하지 않는다", async () => {
  const attempts: MediaStreamConstraints[] = [];
  const av = stream(true, true);
  device((c) => {
    attempts.push(c);
    if (attempts.length === 1) throw error("OverconstrainedError");
    if (attempts.length === 2) throw new TypeError();
    return av;
  });
  assert.equal((await acquireMedia(true, current)).stream, av);
  assert.deepEqual(attempts, [
    { audio: { echoCancellation: { ideal: true }, noiseSuppression: { ideal: true } },
      video: { facingMode: { ideal: "user" }, width: { ideal: 640 }, height: { ideal: 480 } } },
    { audio: { echoCancellation: { ideal: true } }, video: attempts[0].video },
    { audio: true, video: true },
  ]);
  device((c) => {
    assert.equal(c.video, false);
    if (c.audio !== true) throw error("ConstraintNotSatisfiedError");
    return stream(true, false);
  });
  assert.equal((await acquireMedia(false, current)).stream?.getVideoTracks().length, 0);
});

test("마이크 차단 상태를 확인하면 카메라만 켠다. 둘 다 차단된 경우 재요청하지 않는다", async () => {
  for (const blocked of [false, true]) {
    const calls: MediaStreamConstraints[] = [];
    const video = stream(false, true);
    device((c) => {
      calls.push(c);
      if (c.audio) throw error("NotAllowedError");
      return video;
    }, { query: async ({ name }: { name: string }) => ({ state: blocked || name === "microphone" ? "denied" : "granted" }) });
    const result = await acquireMedia(true, current);
    assert.equal(result.stream, blocked ? null : video);
    assert.equal(calls.length, blocked ? 1 : 2);
    assert.match(result.warnings[0], /마이크.*권한/);
    if (blocked) assert.match(result.warnings[1], /카메라.*권한/);
    else assert.equal(calls[1].audio, false);
  }
});

test("권한 조회가 없거나 거절돼도 마이크만, 또는 카메라만 쓸 수 있다", async () => {
  for (const permissions of [undefined, { query() { throw new TypeError("unsupported"); } }]) {
    for (const audio of [true, false]) {
      const only = stream(audio, !audio);
      device((c) => {
        if (c.audio && c.video) throw error("NotAllowedError");
        if (c.audio && !audio) throw error("NotFoundError");
        return only;
      }, permissions);
      const result = await acquireMedia(true, current);
      assert.equal(result.stream, only);
      assert.match(result.warnings[0], audio ? /카메라.*목소리만/ : /마이크.*카메라만/);
    }
  }
});

test("권한 확인 도중 종료되면 장치를 다시 요청하지 않는다", async () => {
  let count = 0, active = true;
  device(() => { count++; throw error("NotAllowedError"); },
    { query() { active = false; return Promise.resolve({ state: "prompt" }); } });
  assert.equal((await acquireMedia(true, () => active)).stream, null);
  assert.equal(count, 1);
});

test("구형 WebKit 접두사와 받아쓰기·기기 잠금·알림 API 미지원, 거부, 해제 오류", async () => {
  env.window = {};
  assert.equal(sttSupported(), false);
  env.window.webkitSpeechRecognition = class {};
  assert.equal(sttSupported(), true);
  env.window.webkitAudioContext = class {};
  assert.ok(createAudioContext() instanceof env.window.webkitAudioContext);
  Object.defineProperty(env.window, "SpeechRecognition", { get() { throw error("SecurityError"); } });
  assert.equal(sttSupported(), false);
  Object.defineProperty(env, "Notification", { get() { throw error("SecurityError"); } });
  assert.equal(notificationPermission(), null);
  assert.equal(await requestScreenLock(), null);
  Object.defineProperty(navigator, "wakeLock", { value: { request() { throw error("NotAllowedError"); } } });
  assert.equal(await requestScreenLock(), null);
  await releaseScreenLock({ async release() { throw new Error("released"); } } as unknown as WakeLockSentinel);
});

function mockRecorder() {
  const started: string[] = [];
  class Recorder {
    mimeType: string;
    static isTypeSupported: ((type: string) => boolean) | undefined;
    ondataavailable?: (e: { data: Blob }) => void;
    onstop?: () => void;
    constructor(_stream: unknown, options?: MediaRecorderOptions) {
      this.mimeType = options?.mimeType ?? "";
    }
    start() { started.push(this.mimeType); }
    stop() {
      this.ondataavailable?.({ data: new Blob(["payload"], { type: this.mimeType || "video/mp4" }) });
      this.onstop?.();
    }
  }
  env.MediaRecorder = Recorder;
  return { Recorder, started };
}

test("MP4 전용 기기, WebM 전용 기기, 소리 없는 영상과 녹음의 MIME/확장자", async () => {
  for (const [audio, video, allowed, ext] of [
    [true, true, "video/mp4", "mp4"], [true, true, "video/webm;codecs=vp8,opus", "webm"],
    [false, true, "video/webm;codecs=vp8", "webm"], [true, false, "audio/mp4", "m4a"],
    [true, false, "audio/ogg;codecs=opus", "ogg"],
  ] as const) {
    const { Recorder, started } = mockRecorder();
    Recorder.isTypeSupported = (type) => type === allowed;
    const r = beginRecording(stream(audio, video), assert.fail);
    assert.ok(r);
    r.stop();
    r.stop();
    const blob = await r.done;
    assert.deepEqual(started, [allowed]);
    assert.equal(blob?.type, allowed);
    assert.equal(fileExtension(blob.type), ext);
  }
});

test("지원 검사 부재/예외는 기기 기본 형식과 실제 청크 타입으로 대체한다", async () => {
  for (const method of [undefined, () => false, () => { throw new Error("unsupported"); }]) {
    const { Recorder, started } = mockRecorder();
    Recorder.isTypeSupported = method;
    const r = beginRecording(stream(true, true), assert.fail)!;
    r.stop();
    assert.deepEqual(started, [""]);
    assert.equal((await r.done)?.type, "video/mp4");
  }
});

test("인코더가 지원을 표시해도 시작 실패하면 다음 형식으로 바꾼다", async () => {
  const { Recorder, started } = mockRecorder();
  Recorder.isTypeSupported = () => true;
  env.MediaRecorder = class extends Recorder {
    start() {
      super.start();
      if (this.mimeType.startsWith("video/webm")) throw error("NotSupportedError");
    }
  };
  const r = beginRecording(stream(true, true), assert.fail)!;
  r.stop();
  assert.equal(started.length, 2);
  assert.match((await r.done)!.type, /^video\/mp4/);
});

test("기기에서 재생할 수 있는 컨테이너를 먼저 선택한다", async () => {
  const { Recorder, started } = mockRecorder();
  Recorder.isTypeSupported = () => true;
  env.document = { createElement: () => ({ canPlayType: (s: string) => s.includes("mp4") ? "maybe" : "" }) };
  const r = beginRecording(stream(true, true), assert.fail)!;
  r.stop();
  assert.match(started[0], /^video\/mp4/);
  delete env.document;
});

test("녹화 미지원·생성 차단·빈 파일을 성공으로 처리하지 않는다", async () => {
  const warnings: string[] = [];
  const warn = (s: string) => warnings.push(s);
  env.MediaRecorder = undefined;
  assert.equal(beginRecording(stream(true, true), warn), null);
  assert.equal(warnings.pop(), RECORD_UNSUPPORTED);
  env.MediaRecorder = class { constructor() { throw error("NotSupportedError"); } };
  assert.equal(beginRecording(stream(true, true), warn), null);
  assert.match(warnings.pop()!, /형식.*Safari/);
  const { Recorder } = mockRecorder();
  env.MediaRecorder = class extends Recorder { stop() { this.onstop?.(); } };
  const r = beginRecording(stream(true, true), warn)!;
  r.stop();
  assert.equal(await r.done, null);
  assert.deepEqual(warnings, [RECORD_FAILED]);
});