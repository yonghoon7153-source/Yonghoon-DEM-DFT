// Pages는 정적 호스팅이다. 개발용 Vite 프록시가 없으므로 빈 주소로 녹화나 대본을 보내지 않는다.
export const onPages = import.meta.env?.MODE === "pages";

export const hasBridge = (address: string) => !onPages || !!address;

export function bridgeBase(address: string, pages = onPages): string {
  if (!pages) return address || "";
  const url = /^https:\/\//i.test(address) ? new URL(address) : null;
  if (!url || url.protocol !== "https:" || url.username || url.password || url.search || url.hash) {
    throw new Error("설정에서 본인 다리 서버의 HTTPS 주소를 입력해 주세요.");
  }
  return url.href.replace(/\/+$/, "");
}
