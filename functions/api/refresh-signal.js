/**
 * Cloudflare Pages Function: GET / POST /api/refresh-signal
 *
 * 방문자 온디맨드 갱신 센서 (Cloudflare Pages 무료 500빌드/월 한도 완벽 보호):
 * - 무료 KV 네임스페이스(변수명: REFRESH_KV)를 Pages Settings -> Bindings에 연결하면 활성화됩니다.
 * - 방문자가 '시세 갱신' 버튼을 누르면 서버 측 30분 쿨다운(COOLDOWN_SEC=1800)을 확인해
 *   쿨다운이 지났을 때만 { requested_at } 신호를 기록합니다. (봇이 만 번 눌러도 월 한도 안전!)
 * - 로컬 PC의 scripts/watch_refresh_sensor.ps1 이 60초마다 GET으로 신호만 확인(아웃바운드 폴링,
 *   포트포워딩·IP노출 없음)하다가 새 요청이 감지될 때만 run_daily -Fast + publish_todaykospi를 자동 실행합니다.
 * - KV가 아직 연결되지 않았어도 500 오류 없이 graceful하게 { enabled: false }를 반환합니다.
 */

const KV_KEY = "todaykospi_refresh_sensor_v1";
const COOLDOWN_SEC = 1800; // 30분 서버측 쿨다운 (하루 최대 ~16회, 월 500회 한도 안전)

function jsonResp(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
      "X-Content-Type-Options": "nosniff",
      "Referrer-Policy": "same-origin",
    },
  });
}

function isSameOrigin(request) {
  const origin = request.headers.get("Origin");
  if (!origin) return true;
  try {
    const reqUrl = new URL(request.url);
    const orgUrl = new URL(origin);
    return reqUrl.host === orgUrl.host;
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
    if (!isSameOrigin(request)) {
      return jsonResp({ error: "Cross-origin request forbidden" }, 403);
    }
    if (!kv) {
      return jsonResp({
        enabled: false,
        queued: false,
        mode: "live_macro_only",
        message: "지수·수급 1분 실시간 갱신 완료 (PC 온디맨드 전종목 센서는 KV 연결 시 활성화)",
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
        message: `최근 전종목 갱신이 요청되어 ${Math.ceil(rem / 60)}분 후 다시 요청할 수 있습니다.`,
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
      message: "PC 자동화 센서로 전종목 갱신 신호를 보냈습니다. 약 1분 뒤 최신 데이터로 자동 반영됩니다.",
    });
  }

  return jsonResp({ error: "Method Not Allowed" }, 405);
}
