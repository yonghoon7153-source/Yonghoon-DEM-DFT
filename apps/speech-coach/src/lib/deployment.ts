// Pages의 /api/tts와 /api/config 외에 개인 PC용 심층 리뷰 등은 명시된 주소에서만 동작한다.
export const onPages = import.meta.env?.MODE === "pages";

export const hasBridge = (address: string) => !onPages || !!address;

export function bridgeBase(address: string, pages = onPages): string {
  if (!pages) return address || "";
  const url = /^https:\/\//i.test(address) ? new URL(address) : null;
  if (!url || url.protocol !== "https:" || url.username || url.password || url.search || url.hash) {
    throw new Error("설정에서 본인 PC 리뷰 서버의 HTTPS 주소를 입력해 주세요.");
  }
  return url.href.replace(/\/+$/, "");
}
