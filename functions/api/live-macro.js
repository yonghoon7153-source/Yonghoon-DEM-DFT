/**
 * Cloudflare Pages Function: GET /api/live-macro
 *
 * 1분 실시간(60초 Edge 캐시) 국내·글로벌 지수, 환율, KOSPI/KOSDAQ 수급 및 등락종목수 반환.
 * - 하드코딩된 읽기 전용 공개 엔드포인트만 조회 (사용자 입력 파라미터 없음 → SSRF 원천 차단)
 * - 0.0% 보합 수익률을 절대 과거 봉으로 덮어쓰지 않고, 결측(null)일 때만 일봉으로 메타 전체를 일괄 대체
 * - 업스트림 요청별 타임아웃(6초) 및 전체 실패 시 HTTP 503(no-store) 반환(가짜 200/가짜 갱신시각 차단)
 * - 성공·오류 응답 모두 공통 보안 헤더(HSTS·CSP·XFO·Permissions-Policy·COOP·CORP·nosniff) 부여
 */

const UA =
  "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";

const UPSTREAM_HEADERS = {
  "User-Agent": UA,
  "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
  Accept: "application/json",
};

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
  { id: "KOSPI", name: "코스피", kind: "kr_index", symbol: "KOSPI", unit: "pt" },
  { id: "KOSDAQ", name: "코스닥", kind: "kr_index", symbol: "KOSDAQ", unit: "pt" },
  { id: "USDKRW", name: "원/달러", kind: "fx", symbol: "FX_USDKRW", unit: "원" },
  { id: "IXIC", name: "나스닥", kind: "world_index", symbol: ".IXIC", unit: "pt" },
  { id: "INX", name: "S&P 500", kind: "world_index", symbol: ".INX", unit: "pt" },
  { id: "SOX", name: "필라델피아 반도체", kind: "world_index", symbol: ".SOX", unit: "pt" },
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

function parseNum(val) {
  if (val === null || val === undefined) return null;
  if (typeof val === "number") return Number.isFinite(val) ? val : null;
  const s = String(val).trim().replace(/[,%배원]/g, "");
  if (!s || s === "-" || s === "N/A" || s === "null" || s === "None") return null;
  const n = Number(s);
  return Number.isFinite(n) ? n : null;
}

function optInt(val) {
  const n = parseNum(val);
  return n === null ? null : Math.round(n);
}

/**
 * 거래일(trade_date)은 원천 현지 달력 날짜(ISO 앞 10자리)를 보존하고,
 * 관측시각(observed_at)은 한국 독자용 KST(MM-DD HH:MM KST)로 변환합니다.
 */
function fmtObserved(rawIso) {
  if (!rawIso) return { trade_date: "", observed_at: "" };
  const s = String(rawIso).trim();
  const localDateMatch = /^(\d{4}-\d{2}-\d{2})/.exec(s);
  const d = new Date(s);
  if (Number.isNaN(d.getTime())) {
    return { trade_date: localDateMatch ? localDateMatch[1] : s.slice(0, 10), observed_at: s.slice(0, 16) };
  }
  const kst = new Date(d.getTime() + 9 * 3600 * 1000);
  const yyyy = kst.getUTCFullYear();
  const mm = String(kst.getUTCMonth() + 1).padStart(2, "0");
  const dd = String(kst.getUTCDate()).padStart(2, "0");
  const hh = String(kst.getUTCHours()).padStart(2, "0");
  const mi = String(kst.getUTCMinutes()).padStart(2, "0");
  return {
    trade_date: localDateMatch ? localDateMatch[1] : `${yyyy}-${mm}-${dd}`,
    observed_at: `${mm}-${dd} ${hh}:${mi} KST`,
  };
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

async function fetchJsonSafe(url, timeoutMs = 6000) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const r = await fetch(url, {
      headers: UPSTREAM_HEADERS,
      signal: controller.signal,
      cf: { cacheTtl: 30 },
    });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return await r.json();
  } finally {
    clearTimeout(timer);
  }
}

async function fetchOneTarget(target) {
  const entry = {
    id: target.id,
    name: target.name,
    unit: target.unit,
    close: null,
    change: null,
    change_pct: null,
    trade_date: "",
    observed_at: "",
    session: "미집계",
    source: "",
  };
  let breadthObj = null;

  try {
    if (target.kind === "kr_index") {
      const [basic, integ] = await Promise.all([
        fetchJsonSafe(`https://m.stock.naver.com/api/index/${target.symbol}/basic`),
        fetchJsonSafe(`https://m.stock.naver.com/api/index/${target.symbol}/integration`).catch(() => null),
      ]);
      entry.close = parseNum(basic.closePrice);
      entry.change = parseNum(basic.compareToPreviousClosePrice);
      entry.change_pct = parseNum(basic.fluctuationsRatio);
      const obs = fmtObserved(basic.localTradedAt);
      entry.trade_date = obs.trade_date;
      entry.observed_at = obs.observed_at;
      const mstat = String(basic.marketStatus || "").toUpperCase();
      entry.session = mstat === "CLOSE" ? "마감" : mstat === "OPEN" ? "장중" : "확인필요";
      entry.source = "네이버금융/KRX";

      if (integ) {
        const deal = integ.dealTrendInfo || {};
        const ud = integ.upDownStockInfo || {};
        breadthObj = {
          bizdate: deal.bizdate || "",
          observed_at: obs.observed_at,
          session: entry.session,
          source: "네이버금융/KRX",
          personal_eok: optInt(deal.personalValue),
          foreign_eok: optInt(deal.foreignValue),
          institution_eok: optInt(deal.institutionalValue),
          upper: optInt(ud.upperCount),
          rise: optInt(ud.riseCount),
          steady: optInt(ud.steadyCount),
          fall: optInt(ud.fallCount),
          lower: optInt(ud.lowerCount),
        };
      }
    } else if (target.kind === "world_index") {
      const basic = await fetchJsonSafe(`https://api.stock.naver.com/index/${target.symbol}/basic`);
      entry.close = parseNum(basic.closePrice);
      entry.change = parseNum(basic.compareToPreviousClosePrice);
      entry.change_pct = parseNum(basic.fluctuationsRatio);
      const obs = fmtObserved(basic.localTradedAt);
      entry.trade_date = obs.trade_date;
      entry.observed_at = obs.observed_at;
      const mstat = String(basic.marketStatus || "").toUpperCase();
      entry.session = mstat === "CLOSE" ? "마감" : mstat === "OPEN" ? "장중" : "전일마감";
      entry.source = "네이버금융/해외지수";

      // P0-2: Preserve genuine 0.0% flat returns! Only fall back when change_pct is null,
      // and replace price + trade_date + observed_at + session + source atomically.
      if (entry.change_pct === null) {
        try {
          const cResp = await fetchJsonSafe(
            `https://api.stock.naver.com/chart/foreign/index/${target.symbol}?periodType=dayCandle`
          );
          const pis = cResp.priceInfos || [];
          if (pis.length >= 2) {
            const c1 = parseNum(pis[pis.length - 1].closePrice);
            const c0 = parseNum(pis[pis.length - 2].closePrice);
            if (c1 !== null && c0 !== null && c0 > 0) {
              entry.close = Math.round(c1 * 100) / 100;
              entry.change = Math.round((c1 - c0) * 100) / 100;
              entry.change_pct = Math.round(((c1 - c0) / c0) * 10000) / 100;
              const dLast = String(pis[pis.length - 1].localDate || "").trim();
              if (/^\d{8}$/.test(dLast)) {
                const tdC = `${dLast.slice(0, 4)}-${dLast.slice(4, 6)}-${dLast.slice(6, 8)}`;
                entry.trade_date = tdC;
                entry.observed_at = `${tdC.slice(5)} 마감`;
              } else {
                // Never mix old intraday trade_date onto a fallback daily candle!
                entry.trade_date = "";
                entry.observed_at = "전일 마감(날짜 미확인)";
              }
              entry.session = "전일마감";
              entry.source = "네이버금융/해외지수(일봉)";
            }
          }
        } catch (_e) {}
      }
    } else if (target.kind === "fx") {
      const fx = await fetchJsonSafe(`https://api.stock.naver.com/marketindex/exchange/${target.symbol}`);
      const info = fx.exchangeInfo || {};
      entry.close = parseNum(info.closePrice);
      entry.change = parseNum(info.fluctuations);
      entry.change_pct = parseNum(info.fluctuationsRatio);
      const obs = fmtObserved(info.localTradedAt);
      entry.trade_date = obs.trade_date;
      entry.observed_at = obs.observed_at;
      const mstat = String(info.marketStatus || "").toUpperCase();
      entry.session = mstat === "CLOSE" ? "마감" : "실시간/지연";
      entry.source = "네이버금융/외환";
    }
  } catch (_err) {
    // Keep null fields cleanly — never fabricate 0%
  }
  return { id: target.id, entry, breadthObj };
}

export async function onRequest(context) {
  if (context.request.method !== "GET") {
    return jsonResp(
      { ok: false, error: "Method Not Allowed" },
      405,
      { Allow: "GET", "Cache-Control": "no-store" }
    );
  }

  // Normalize cache key (strip ?t=... so Edge Cache enforces 60s upstream rate limit safely!)
  const cacheUrl = new URL(context.request.url);
  cacheUrl.search = "";
  const cacheKey = new Request(cacheUrl.toString(), { method: "GET" });
  const cache = caches.default;

  const cached = await cache.match(cacheKey);
  if (cached) {
    const hit = new Response(cached.body, cached);
    hit.headers.set("X-Live-Cache", "HIT");
    return hit;
  }

  const results = await Promise.all(TARGETS.map(fetchOneTarget));
  const indices = results.map((r) => r.entry);
  const breadth = {};
  for (const r of results) {
    if (r.breadthObj) breadth[r.id] = r.breadthObj;
  }

  const validCount = indices.filter((x) => x.close !== null).length;
  if (validCount === 0) {
    // Total upstream failure: NEVER return HTTP 200 or fake fresh timestamp or cache failure!
    return jsonResp(
      {
        ok: false,
        stale: true,
        valid_count: 0,
        updated_at: null,
        error: "upstream_unavailable",
        indices,
        breadth,
      },
      503,
      { "Cache-Control": "no-store", "X-Live-Cache": "BYPASS" }
    );
  }

  const partial = validCount < TARGETS.length;
  const payload = {
    ok: true,
    stale: false,
    partial,
    valid_count: validCount,
    updated_at: nowKstString(),
    cache_ttl_sec: partial ? 15 : 60,
    indices,
    breadth,
  };

  const cacheCtrl = partial
    ? "public, max-age=10, s-maxage=15"
    : "public, max-age=30, s-maxage=60, stale-while-revalidate=30";

  const resp = jsonResp(payload, 200, {
    "Cache-Control": cacheCtrl,
    "X-Live-Cache": "MISS",
  });

  context.waitUntil(cache.put(cacheKey, resp.clone()));
  return resp;
}
