/**
 * Cloudflare Pages Function: GET / POST /api/refresh-signal
 *
 * 방문자 온디맨드 갱신 센서:
 * - 무료 KV(REFRESH_KV)를 통해 30분(COOLDOWN_SEC=1800) 간격으로 방문자 갱신 신호를 기록합니다.
 * - 실제 빌드 예산(월 300회·일 8회·평일 장중 한정)과 단일 실행 락은 로컬 PC 워처(watch_refresh_sensor.ps1)가
 *   로컬에서 결정적으로 강제하므로 Cloudflare Pages 무료 월 500빌드 한도를 초과할 수 없습니다.
 * - 성공·오류 응답 모두 공통 보안 헤더 적용 + POST 요청은 전체 Origin(scheme+host+port) 일치 필수.
 */

const KV_KEY = "todaykospi_refresh_sensor_v1";
const COOLDOWN_SEC = 1800;

const SEC_HEADERS = {
  "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
  "X-Content-Type-Options": "nosniff",
  "Referrer-Policy": "same-origin",
  "X-Frame-Options": "DENY",
  "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=(), usb=()",
  "Cross-Origin-Opener-Policy": "same-origin",
  "Cross-Origin-Resource-Policy": "same-origin",
  "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
};

function jsonResp(body, status = 200, extraHeaders = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
      ...SEC_HEADERS,
      ...extraHeaders,
    },
  });
}

function isStrictSameOrigin(request) {
  try {
    const reqUrl = new URL(request.url);
    const origin = (request.headers.get("Origin") || "").trim();
    if (origin) {
      return new URL(origin).origin === reqUrl.origin;
    }
    const referer = (request.headers.get("Referer") || "").trim();
    if (referer) {
      return new URL(referer).origin === reqUrl.origin;
    }
    return false;
  } catch (_e) {
    return false;
  }
}

export async function onRequest(context) {
  const { request, env } = context;
  const kv = env && env.REFRESH_KV ? env.REFRESH_KV : null;

  if (request.method === "GET") {
    if (!kv) {
      return jsonResp({
        enabled: false,
        requested_at: 0,
        requested_iso: null,
        cooldown_sec: COOLDOWN_SEC,
        cooldown_remaining_sec: 0,
      });
    }
    const raw = await kv.get(KV_KEY, "json");
    const reqAt = raw && typeof raw.requested_at === "number" ? raw.requested_at : 0;
    const nowSec = Math.floor(Date.now() / 1000);
    const rem = Math.max(0, reqAt + COOLDOWN_SEC - nowSec);
    return jsonResp({
      enabled: true,
      requested_at: reqAt,
      requested_iso: raw ? raw.requested_iso : null,
      cooldown_sec: COOLDOWN_SEC,
      cooldown_remaining_sec: rem,
    });
  }

  if (request.method === "POST") {
    if (!isStrictSameOrigin(request)) {
      return jsonResp({ error: "Cross-origin or missing-origin request forbidden" }, 403);
    }
    if (!kv) {
      return jsonResp({
        enabled: false,
        queued: false,
        mode: "live_macro_only",
        message: "지수·수급 실시간 갱신 완료 (방문자 원장 갱신 센서는 KV 연결 시 활성화)",
      });
    }

    const nowSec = Math.floor(Date.now() / 1000);
    const raw = await kv.get(KV_KEY, "json");
    const lastReq = raw && typeof raw.requested_at === "number" ? raw.requested_at : 0;
    const rem = Math.max(0, lastReq + COOLDOWN_SEC - nowSec);

    if (rem > 0) {
      return jsonResp({
        enabled: true,
        queued: false,
        requested_at: lastReq,
        requested_iso: raw ? raw.requested_iso : null,
        cooldown_remaining_sec: rem,
        message: `최근 갱신 신호가 접수되어 ${Math.ceil(rem / 60)}분 후 다시 요청할 수 있습니다.`,
      });
    }

    const kstIso = new Date(Date.now() + 9 * 3600 * 1000).toISOString().replace("Z", "+09:00");
    const rec = { requested_at: nowSec, requested_iso: kstIso };
    await kv.put(KV_KEY, JSON.stringify(rec), { expirationTtl: 86400 * 7 });
    return jsonResp({
      enabled: true,
      queued: true,
      requested_at: nowSec,
      requested_iso: kstIso,
      cooldown_remaining_sec: COOLDOWN_SEC,
      message: "갱신 신호가 접수되었습니다. 지수·수급은 즉시 반영되며, 전종목 원장은 장중 PC 워처(월 예산 내) 및 09:00 정기 발행으로 업데이트됩니다.",
    });
  }

  return jsonResp({ error: "Method Not Allowed" }, 405, { Allow: "GET, POST" });
}
