/**
 * Cloudflare Pages Function: GET /api/re/live-rates
 *
 * 한국 국고채(1년·3년·5년·10년) 실시간 금리(60초 Edge 캐시) — Flask /api/re/live-rates와 동일 스키마.
 * - 하드코딩된 네이버금융 채권 공개 API만 조회 (SSRF 원천 차단)
 * - 전 종목 실패 시 HTTP 502 + ok:false + is_fallback:true 반환 (가짜 참고값 혼입 차단)
 */

const UA =
  "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";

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

const BONDS = [
  { id: "KR1Y", name: "국고채 1년", reuters: "KR1YT=RR" },
  { id: "KR3Y", name: "국고채 3년", reuters: "KR3YT=RR" },
  { id: "KR5Y", name: "국고채 5년", reuters: "KR5YT=RR" },
  { id: "KR10Y", name: "국고채 10년", reuters: "KR10YT=RR" },
];

function nowKst() {
  const k = new Date(Date.now() + 9 * 3600 * 1000);
  const p = (n) => String(n).padStart(2, "0");
  return `${k.getUTCFullYear()}-${p(k.getUTCMonth() + 1)}-${p(k.getUTCDate())} ${p(k.getUTCHours())}:${p(k.getUTCMinutes())} KST`;
}

function parseNum(v) {
  if (v === null || v === undefined || v === "") return null;
  const n = Number(String(v).replace(/,/g, "").replace(/%/g, "").trim());
  return Number.isFinite(n) ? n : null;
}

function roundHalfUp(val, digits) {
  const factor = Math.pow(10, digits);
  return Math.round((val + Number.EPSILON) * factor) / factor;
}

async function fetchBond(item) {
  const url = `https://m.stock.naver.com/front-api/marketIndex/productDetail?category=bond&reutersCode=${encodeURIComponent(item.reuters)}`;
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), 5000);
  try {
    const r = await fetch(url, {
      headers: { "User-Agent": UA, Referer: "https://m.stock.naver.com/", Accept: "application/json" },
      signal: ctrl.signal,
      cf: { cacheTtl: 60 },
    });
    if (!r.ok) return null;
    const d = await r.json();
    const res = d && d.result;
    if (!res) return null;
    const val = parseNum(res.closePrice || res.calcPrice);
    const chg = parseNum(res.fluctuations);
    if (val === null || val < 0.5 || val > 15) return null;
    const rawObs = String(res.localTradedAt || "").trim();
    return {
      id: item.id,
      name: item.name,
      value: roundHalfUp(val, 2),
      change: chg === null ? null : roundHalfUp(chg, 3),
      observed_at: rawObs ? rawObs.slice(0, 16).replace("T", " ") : "",
      source: "네이버금융 채권",
      is_fallback: false,
    };
  } catch (_) {
    return null;
  } finally {
    clearTimeout(timer);
  }
}

export async function onRequestGet() {
  const settled = await Promise.all(BONDS.map(fetchBond));
  const bonds = {};
  const obsList = [];
  for (const b of settled) {
    if (b) {
      bonds[b.id] = b;
      if (b.observed_at) obsList.push(b.observed_at);
    }
  }
  const validCount = Object.keys(bonds).length;
  const ok = validCount > 0;
  obsList.sort();
  const latestObs = obsList.length ? obsList[obsList.length - 1] : "";
  return new Response(
    JSON.stringify({
      ok,
      valid_count: validCount,
      is_fallback: !ok,
      observed_at: latestObs,
      updated_at: nowKst(),
      source: ok ? "네이버금융 채권" : "수집 실패",
      bonds,
    }),
    {
      status: ok ? 200 : 502,
      headers: {
        "Content-Type": "application/json; charset=utf-8",
        "Cache-Control": ok ? "public, max-age=60" : "no-store",
        ...SEC_HEADERS,
      },
    }
  );
}
