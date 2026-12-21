/**
 * Cloudflare Pages Function: GET /api/us/live-macro
 *
 * 1분 실시간(60초 Edge 캐시) 미국 10대 거시 지표(S&P500·나스닥·다우·SOX·러셀2000·VIX·미10년물·DXY·WTI·원/달러)
 * 및 CNN Fear & Greed 지수를 반환합니다.
 * - 하드코딩된 읽기 전용 공개 엔드포인트만 조회 (사용자 입력 없음 → SSRF 원천 차단)
 * - 공통 보안 헤더(HSTS·CSP·XFO·Permissions-Policy·COOP·CORP·nosniff) 적용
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

const TARGETS = [
  { id: "SPX", name: "S&P 500", symbol: "^GSPC", unit: "pt" },
  { id: "IXIC", name: "나스닥", symbol: "^IXIC", unit: "pt" },
  { id: "DJI", name: "다우존스", symbol: "^DJI", unit: "pt" },
  { id: "SOX", name: "반도체 SOX", symbol: "^SOX", unit: "pt" },
  { id: "RUT", name: "러셀 2000", symbol: "^RUT", unit: "pt" },
  { id: "VIX", name: "VIX 공포", symbol: "^VIX", unit: "pt" },
  { id: "US10Y", name: "미 10년 국채", symbol: "^TNX", unit: "%" },
  { id: "DXY", name: "달러 인덱스", symbol: "DX-Y.NYB", unit: "pt" },
  { id: "WTI", name: "WTI 유가", symbol: "CL=F", unit: "$" },
  { id: "USDKRW", name: "원/달러", symbol: "KRW=X", unit: "원" },
];

function jsonResp(payload, status = 200, extraHeaders = {}) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      ...SEC_HEADERS,
      ...extraHeaders,
    },
  });
}

function nowKstString() {
  const kst = new Date(Date.now() + 9 * 3600 * 1000);
  const yyyy = kst.getUTCFullYear();
  const mm = String(kst.getUTCMonth() + 1).padStart(2, "0");
  const dd = String(kst.getUTCDate()).padStart(2, "0");
  const hh = String(kst.getUTCHours()).padStart(2, "0");
  const mi = String(kst.getUTCMinutes()).padStart(2, "0");
  return `${yyyy}-${mm}-${dd} ${hh}:${mi} KST`;
}

function fmtKstEpoch(sec) {
  if (!sec || !Number.isFinite(Number(sec))) return "";
  const kst = new Date(Number(sec) * 1000 + 9 * 3600 * 1000);
  const mm = String(kst.getUTCMonth() + 1).padStart(2, "0");
  const dd = String(kst.getUTCDate()).padStart(2, "0");
  const hh = String(kst.getUTCHours()).padStart(2, "0");
  const mi = String(kst.getUTCMinutes()).padStart(2, "0");
  return `${mm}-${dd} ${hh}:${mi} KST`;
}

async function fetchJsonSafe(url, headers, timeoutMs = 6000) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const r = await fetch(url, { headers, signal: controller.signal, cf: { cacheTtl: 30 } });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return await r.json();
  } finally {
    clearTimeout(timer);
  }
}

async function fetchYahooOne(target) {
  const enc = encodeURIComponent(target.symbol);
  const url = `https://query1.finance.yahoo.com/v8/finance/chart/${enc}?range=10d&interval=1d`;
  const entry = {
    id: target.id,
    name: target.name,
    unit: target.unit,
    close: null,
    change: null,
    change_pct: null,
    observed_at: "",
    session: "마감",
    source: "Yahoo Finance",
  };
  try {
    const data = await fetchJsonSafe(url, { "User-Agent": UA, Accept: "application/json" });
    const res = data && data.chart && data.chart.result && data.chart.result[0];
    if (!res) return entry;
    const meta = res.meta || {};
    const closes = ((res.indicators && res.indicators.quote && res.indicators.quote[0] && res.indicators.quote[0].close) || [])
      .filter((v) => v !== null && v !== undefined && Number.isFinite(Number(v)) && Number(v) > 0)
      .map(Number);
    const price = Number.isFinite(Number(meta.regularMarketPrice))
      ? Number(meta.regularMarketPrice)
      : (closes.length ? closes[closes.length - 1] : null);
    const prev = closes.length >= 2
      ? closes[closes.length - 2]
      : (Number.isFinite(Number(meta.chartPreviousClose)) ? Number(meta.chartPreviousClose) : null);
    if (price !== null) {
      entry.close = Math.round(price * 100) / 100;
      if (prev && prev > 0) {
        entry.change = Math.round((price - prev) * 100) / 100;
        entry.change_pct = Math.round(((price - prev) / prev) * 10000) / 100;
      }
    }
    entry.observed_at = fmtKstEpoch(meta.regularMarketTime);
  } catch {
    // keep null entry
  }
  return entry;
}

async function fetchFearGreed() {
  const ratingMap = {
    "extreme fear": "극도 공포",
    fear: "공포",
    neutral: "중립",
    greed: "탐욕",
    "extreme greed": "극도 탐욕",
  };
  try {
    const data = await fetchJsonSafe("https://production.dataviz.cnn.io/index/fearandgreed/graphdata", {
      "User-Agent": UA,
      Accept: "application/json",
      Origin: "https://edition.cnn.com",
      Referer: "https://edition.cnn.com/markets/fear-and-greed",
    });
    const fg = data && data.fear_and_greed;
    if (!fg || !Number.isFinite(Number(fg.score))) return {};
    const rEn = String(fg.rating || "").toLowerCase();
    return {
      score: Math.round(Number(fg.score) * 10) / 10,
      rating: rEn,
      rating_ko: ratingMap[rEn] || rEn || "중립",
      previous_close: Math.round(Number(fg.previous_close || fg.score) * 10) / 10,
      previous_1_week: Math.round(Number(fg.previous_1_week || fg.score) * 10) / 10,
      previous_1_month: Math.round(Number(fg.previous_1_month || fg.score) * 10) / 10,
      source: "CNN Fear & Greed",
    };
  } catch {
    return {};
  }
}

export async function onRequestGet() {
  const [indices, fearGreed] = await Promise.all([
    Promise.all(TARGETS.map(fetchYahooOne)),
    fetchFearGreed(),
  ]);
  const validCount = indices.filter((i) => i.close !== null).length;
  if (validCount === 0) {
    return jsonResp({ ok: false, error: "upstream-unavailable", valid_count: 0, indices: [], breadth: {}, fear_greed: {} }, 503, {
      "Cache-Control": "no-store",
    });
  }
  return jsonResp(
    {
      ok: true,
      valid_count: validCount,
      updated_at: nowKstString(),
      cache_ttl_sec: 60,
      indices,
      breadth: {},
      fear_greed: fearGreed,
    },
    200,
    { "Cache-Control": "public, max-age=60, s-maxage=60" }
  );
}
