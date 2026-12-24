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

function parseFiniteNum(v) {
  if (v === null || v === undefined || v === "") return null;
  const n = Number(v);
  return Number.isFinite(n) ? n : null;
}

function sessionFromMarketState(state) {
  const s = String(state || "").trim().toUpperCase();
  if (!s) return "";
  if (s === "REGULAR") return "정규장";
  if (s === "PRE" || s === "PREPRE") return "프리장";
  if (s === "POST" || s === "POSTPOST") return "애프터";
  if (s === "CLOSED") return "마감";
  return "";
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
    session: "",
    source: "Yahoo Finance",
  };
  try {
    const data = await fetchJsonSafe(url, { "User-Agent": UA, Accept: "application/json" });
    const res = data && data.chart && data.chart.result && data.chart.result[0];
    if (!res) return entry;
    const meta = res.meta || {};
    const rawCloses = (res.indicators && res.indicators.quote && res.indicators.quote[0] && res.indicators.quote[0].close) || [];
    const lastRawVal = rawCloses.length ? parseFiniteNum(rawCloses[rawCloses.length - 1]) : null;
    const lastRawIsNull = rawCloses.length > 0 && (lastRawVal === null || lastRawVal <= 0);
    const prevRawVal = rawCloses.length >= 2 ? parseFiniteNum(rawCloses[rawCloses.length - 2]) : null;
    const prevSlotIsNull = !lastRawIsNull && rawCloses.length >= 2 && (prevRawVal === null || prevRawVal <= 0);
    const closes = rawCloses
      .map(parseFiniteNum)
      .filter((v) => v !== null && v > 0);
    const regPrice = parseFiniteNum(meta.regularMarketPrice);
    const price = (regPrice !== null && regPrice > 0)
      ? regPrice
      : (closes.length ? closes[closes.length - 1] : null);
    // P1-G: When the latest bar slot is null ([95, 100, null]) and regularMarketPrice is live (105),
    // closes[closes.length - 1] (100) IS yesterday's prior close — NOT closes[closes.length - 2] (95)!
    // Also when yesterday's slot is null ([..., t-2, null, t]), fetch range=1d for authoritative chartPreviousClose.
    const metaPrev = parseFiniteNum(meta.previousClose) ?? parseFiniteNum(meta.chartPreviousClose);
    let prev = null;
    if (prevSlotIsNull) {
      try {
        const d1 = await fetchJsonSafe(
          `https://query1.finance.yahoo.com/v8/finance/chart/${enc}?range=1d&interval=1d`,
          { "User-Agent": UA, Accept: "application/json" },
          4500
        );
        const m1 = (d1 && d1.chart && d1.chart.result && d1.chart.result[0] && d1.chart.result[0].meta) || {};
        const p1 = parseFiniteNum(m1.previousClose) ?? parseFiniteNum(m1.chartPreviousClose);
        if (p1 !== null && p1 > 0) prev = p1;
      } catch {
        // fallback below
      }
    }
    if (prev !== null) {
      // resolved via range=1d
    } else if (lastRawIsNull && regPrice !== null && regPrice > 0 && closes.length >= 1) {
      prev = closes[closes.length - 1];
    } else if (closes.length >= 2) {
      prev = closes[closes.length - 2];
    } else if (metaPrev !== null && metaPrev > 0) {
      prev = metaPrev;
    }
    if (price !== null) {
      entry.close = Math.round(price * 100) / 100;
      if (prev !== null && prev > 0) {
        entry.change = Math.round((price - prev) * 100) / 100;
        entry.change_pct = Math.round(((price - prev) / prev) * 10000) / 100;
      }
    }
    entry.session = sessionFromMarketState(meta.marketState);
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
    const score = fg ? parseFiniteNum(fg.score) : null;
    if (score === null) return {};
    const prevClose = parseFiniteNum(fg.previous_close);
    const prev1w = parseFiniteNum(fg.previous_1_week);
    const prev1m = parseFiniteNum(fg.previous_1_month);
    const rEn = String(fg.rating || "").toLowerCase();
    return {
      score: Math.round(score * 10) / 10,
      rating: rEn,
      rating_ko: ratingMap[rEn] || rEn || "중립",
      previous_close: prevClose !== null ? Math.round(prevClose * 10) / 10 : null,
      previous_1_week: prev1w !== null ? Math.round(prev1w * 10) / 10 : null,
      previous_1_month: prev1m !== null ? Math.round(prev1m * 10) / 10 : null,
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
