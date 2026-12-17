// 공개 웹 클라이언트 ID만 노출한다. Pages의 다른 설정은 응답에 병합하지 않는다.
export function onRequest({ request, env }) {
  const headers = {
    "Cache-Control": "private, no-store",
    "Cross-Origin-Resource-Policy": "same-origin",
    "X-Content-Type-Options": "nosniff",
  };
  if (request.method !== "GET") return new Response(null, { status: 405, headers });
  const id = env.GOOGLE_DRIVE_CLIENT_ID?.trim();
  return Response.json(
    { driveClientId: id && /^[0-9]+-[a-z0-9-]+\.apps\.googleusercontent\.com$/i.test(id) ? id : null },
    { headers },
  );
}
