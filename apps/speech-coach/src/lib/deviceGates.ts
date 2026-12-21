// iPhone · iPad 에서는 실제 기기 시험을 통과한 뒤에 여는 기능.
// 시험 번호는 2026-12-21 최종본 리뷰 문서의 실기기 시험표(T1–T10)를 따른다.
// 결과가 나오면 아래 값만 바꾼다. 화면 문구와 동작이 이 값을 함께 읽는다.

export const IOS_OPEN = {
  /** 질문을 하은 목소리로 읽기. 멈춘 뒤 다시 이어지고(T1) 목소리 뒤에도 받아쓰기가 계속되면(T4) true. */
  spokenQuestions: false,
  /** 연습 중 받아쓰기. 3분 동안 받아쓰기 · 음량 · 녹화가 함께 되고(T3) 코칭 목소리 뒤에도 이어지면(T4) 그대로 둔다.
   *  둘 중 하나라도 끊기면 false. 그러면 iPhone · iPad 는 마이크와 카메라로만 연습하고, 안내 문구도 함께 바뀐다. */
  liveSpeech: true,
};

type Device = { userAgent?: string; maxTouchPoints?: number };

/** iPhone 과 iPad 의 브라우저는 모두 WebKit 이라 함께 본다. iPad 의 Safari 는 자신을 Mac 이라고 알려서 터치로 가른다. */
export function isIOS({ userAgent = "", maxTouchPoints = 0 }: Device = globalThis.navigator ?? {}) {
  return /iP(?:hone|od|ad)/.test(userAgent) || (/Macintosh/.test(userAgent) && maxTouchPoints > 1);
}

/** 이 기기에서 그 기능을 열어 두었는가 */
export const opened = (feature: keyof typeof IOS_OPEN, device?: Device, open: Record<keyof typeof IOS_OPEN, boolean> = IOS_OPEN) =>
  open[feature] || !isIOS(device);
