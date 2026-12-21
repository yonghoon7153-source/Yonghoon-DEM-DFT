// 최초 요청과 재연결은 모두 시작 버튼에서 바로 호출한다. 권한 조회는 실패 후 불필요한 재요청을 줄이는 용도다.
type Input = "mic" | "camera";
const errorName = (e: unknown) => (e as { name?: string } | null)?.name ?? "";
const denied = (e: unknown) => ["NotAllowedError", "PermissionDeniedError", "SecurityError"].includes(errorName(e));
const constraintsRejected = (e: unknown) =>
  ["OverconstrainedError", "ConstraintNotSatisfiedError", "TypeError", "NotSupportedError"].includes(errorName(e));

const unsupportedInputs = (inputs: string) =>
  `이 브라우저는 ${inputs}를 열 수 없어요. 앱 안의 창을 닫고 Safari나 Chrome에서 https:// 주소를 열어 주세요.`;

export function mediaErrorMessage(e: unknown, kind: Input, partial = kind === "camera"): string {
  const name = errorName(e);
  const what = kind === "mic" ? "마이크" : "카메라";
  const rest = partial ? (kind === "camera" ? " 목소리만으로 연습할 수 있어요." : " 카메라만으로 연습할 수 있어요.") : "";
  if (name === "InsecureContext") return "보안 연결이 아니에요. https://로 시작하는 주소를 Safari나 Chrome에서 직접 열어 주세요.";
  if (!e) return unsupportedInputs(what);
  if (denied(e)) return `${what} 권한이 꺼져 있어요. 사이트 설정에서 허용한 뒤 다시 시도해 주세요.` + rest;
  if (name === "NotFoundError" || name === "DevicesNotFoundError")
    return `${what}를 찾지 못했어요. 장치 연결을 확인하고 다시 시도해 주세요.` + rest;
  if (name === "NotReadableError" || name === "TrackStartError" || name === "AbortError")
    return `${what}를 다른 앱이 쓰고 있을 수 있어요. 통화나 촬영을 끝내고 다시 시도해 주세요.` + rest;
  if (constraintsRejected(e)) return `기본 설정으로도 ${what}를 열 수 없어요. 다른 브라우저에서 다시 시도해 주세요.` + rest;
  return `${what}를 열지 못했어요. 연결과 권한을 확인하고 다시 시도해 주세요.` + rest;
}

export function stopTracks(stream: MediaStream | null) {
  for (const track of stream?.getTracks() ?? []) {
    try { track.stop(); } catch { /* 이미 종료된 트랙이 다른 장치의 해제를 막지 않도록 한다. */ }
  }
}

export const live = (track: MediaStreamTrack) => track.readyState !== "ended" && track.enabled !== false;

async function permissionDenied(name: "microphone" | "camera"): Promise<boolean> {
  let timeout: ReturnType<typeof setTimeout> | undefined;
  try {
    if (!navigator.permissions?.query) return false;
    const state = await Promise.race([
      navigator.permissions.query({ name: name as PermissionName }),
      new Promise<null>((resolve) => { timeout = setTimeout(() => resolve(null), 300); }),
    ]);
    return state?.state === "denied";
  } catch {
    return false; // 일부 Safari는 camera/microphone 이름을 받지 않는다.
  } finally {
    if (timeout !== undefined) clearTimeout(timeout);
  }
}

export type Acquisition = { stream: MediaStream | null; warnings: string[] };
export async function acquireMedia(useCamera: boolean, current: () => boolean): Promise<Acquisition> {
  const failed = (...warnings: string[]): Acquisition => ({ stream: null, warnings });
  if (window.isSecureContext === false) return failed(mediaErrorMessage({ name: "InsecureContext" }, "mic"));
  let devices: MediaDevices;
  try {
    devices = navigator.mediaDevices;
    if (typeof devices?.getUserMedia !== "function")
      return failed(unsupportedInputs(useCamera ? "카메라와 마이크" : "마이크"));
  } catch (e) {
    return failed(mediaErrorMessage(e, "mic"));
  }

  const camera = { facingMode: { ideal: "user" }, width: { ideal: 640 }, height: { ideal: 480 } };
  const audio = { echoCancellation: { ideal: true }, noiseSuppression: { ideal: true } };
  const absent = { name: "NotFoundError" };
  async function request(options: MediaStreamConstraints[]) {
    for (const option of options) {
      if (!current()) return null;
      try {
        const stream = await devices.getUserMedia(option);
        if (current()) return stream;
        stopTracks(stream);
        return null;
      } catch (e) {
        if (!current()) return null;
        if (!constraintsRejected(e) || option === options[options.length - 1]) throw e;
      }
    }
    return null;
  }
  function accept(stream: MediaStream | null, micError: unknown = absent, camError: unknown = absent): Acquisition {
    if (!stream) return failed();
    const mic = stream.getAudioTracks().some(live);
    const cam = useCamera && stream.getVideoTracks().some(live);
    if (!mic && !cam) {
      stopTracks(stream);
      return failed(mediaErrorMessage(micError, "mic"));
    }
    return { stream, warnings: !mic ? [mediaErrorMessage(micError, "mic", true)]
      : useCamera && !cam ? [mediaErrorMessage(camError, "camera", true)] : [] };
  }
  const video = useCamera ? camera : false;
  try {
    return accept(await request([
      { audio, video },
      { audio: { echoCancellation: { ideal: true } }, video },
      { audio: true, video: useCamera },
    ]));
  } catch (both) {
    if (!useCamera) return failed(mediaErrorMessage(both, "mic"));
    const [micBlocked, camBlocked] = denied(both)
      ? await Promise.all([permissionDenied("microphone"), permissionDenied("camera")])
      : [false, false];
    let micError = both;
    if (!micBlocked) {
      try { return accept(await request([{ audio: true, video: false }]), absent, both); }
      catch (e) { micError = e; }
    }
    let camError = both;
    if (!camBlocked) {
      try { return accept(await request([{ audio: false, video: camera }, { audio: false, video: true }]), micError); }
      catch (e) { camError = e; }
    }
    return failed(mediaErrorMessage(micError, "mic"), mediaErrorMessage(camError, "camera", false));
  }
}

export async function requestScreenLock(): Promise<WakeLockSentinel | null> {
  try {
    if (typeof navigator.wakeLock?.request === "function") return await navigator.wakeLock.request("screen");
  } catch { /* 배터리 절약이나 권한 정책으로 거부되어도 측정은 계속한다. */ }
  return null;
}

export async function releaseScreenLock(lock: WakeLockSentinel | null) {
  try { await lock?.release?.(); } catch { /* 운영체제가 먼저 잠금을 해제할 수 있다. */ }
}

export function createAudioContext(): AudioContext | null {
  try {
    const Ctor = typeof AudioContext !== "undefined" ? AudioContext :
      (window as Window & { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
    return Ctor ? new Ctor() : null;
  } catch { return null; }
}
