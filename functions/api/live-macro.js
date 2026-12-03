/**
 * Cloudflare Pages Function: GET /api/live-macro
 *
 * 1분 실시간(60초 Edge 캐시) 국내·글로벌 지수, 환율, KOSPI/KOSDAQ 수급 및 등락종목수 반환.
 * - 하드코딩된 읽기 전용 공개 엔드포인트만 조회 (사용자 입력 파라미터 없음 → SSRF 원천 차단)
 * - Cloudflare Edge Cache(s-maxage=60)로 1분당 PoP별 최대 1회만 업스트림 조회 (무료 10만회/일)
 * - Git 커밋/Pages 재빌드 없이 공유 페이지(todaykospi.bmlwork.kr)에서 즉시 최신 시세 갱신
 */

const UA =
  "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";

const HEADERS = {
  "User-Agent": UA,
  "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
  Accept: "application/json",
};

const TARGETS = [
  { id: "KOSPI", name: "코스피", kind: "kr_index", symbol: "KOSPI", unit: "pt" },
  { id: "KOSDAQ", name: "코스닥", kind: "kr_index", symbol: "KOSDAQ", unit: "pt" },
  { id: "USDKRW", name: "원/달러", kind: "fx", symbol: "FX_USDKRW", unit: "원" },
  { id: "IXIC", name: "나스닥", kind: "world_index", symbol: ".IXIC", unit: "pt" },
  { id: "INX", name: "S&P 500", kind: "world_index", symbol: ".INX", unit: "pt" },
  { id: "SOX", name: "필라델피아 반도체", kind: "world_index", symbol: ".SOX", unit: "pt" },
];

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

function fmtKstObserved(rawIso) {
  if (!rawIso) return { trade_date: "", observed_at: "" };
  const d = new Date(rawIso);
  if (Number.isNaN(d.getTime())) {
    const s = String(rawIso);
    return { trade_date: s.slice(0, 10), observed_at: s.slice(0, 16) };
  }
  const kst = new Date(d.getTime() + 9 * 3600 * 1000);
  const yyyy = kst.getUTCFullYear();
  const mm = String(kst.getUTCMonth() + 1).padStart(2, "0");
  const dd = String(kst.getUTCDate()).padStart(2, "0");
  const hh = String(kst.getUTCHours()).padStart(2, "0");
  const mi = String(kst.getUTCMinutes()).padStart(2, "0");
  return {
    trade_date: `${yyyy}-${mm}-${dd}`,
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

async function fetchJsonSafe(url) {
  const r = await fetch(url, { headers: HEADERS, cf: { cacheTtl: 30 } });
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  return r.json();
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
        fetchJsonSafe(`https://m.stock.naver.com/api/index/${target.symbol}/integration`),
      ]);
      entry.close = parseNum(basic.closePrice);
      entry.change = parseNum(basic.compareToPreviousClosePrice);
      entry.change_pct = parseNum(basic.fluctuationsRatio);
      const obs = fmtKstObserved(basic.localTradedAt);
      entry.trade_date = obs.trade_date;
      entry.observed_at = obs.observed_at;
      const mstat = String(basic.marketStatus || "").toUpperCase();
      entry.session = mstat === "CLOSE" ? "마감" : mstat === "OPEN" ? "장중" : "확인필요";
      entry.source = "네이버금융/KRX";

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
        upper: optInt(ud.upperCount) || 0,
        rise: optInt(ud.riseCount) || 0,
        steady: optInt(ud.steadyCount) || 0,
        fall: optInt(ud.fallCount) || 0,
        lower: optInt(ud.lowerCount) || 0,
      };
    } else if (target.kind === "world_index") {
      const basic = await fetchJsonSafe(`https://api.stock.naver.com/index/${target.symbol}/basic`);
      entry.close = parseNum(basic.closePrice);
      entry.change = parseNum(basic.compareToPreviousClosePrice);
      entry.change_pct = parseNum(basic.fluctuationsRatio);
      const obs = fmtKstObserved(basic.localTradedAt);
      entry.trade_date = obs.trade_date;
      entry.observed_at = obs.observed_at;
      const mstat = String(basic.marketStatus || "").toUpperCase();
      entry.session = mstat === "CLOSE" ? "마감" : mstat === "OPEN" ? "장중" : "전일마감";
      entry.source = "네이버금융/해외지수";

      if (entry.change_pct === null || entry.change_pct === 0) {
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
      const obs = fmtKstObserved(info.localTradedAt);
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
    return new Response(JSON.stringify({ error: "Method Not Allowed" }), {
      status: 405,
      headers: { "Content-Type": "application/json; charset=utf-8", Allow: "GET" },
    });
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

  const payload = {
    updated_at: nowKstString(),
    cache_ttl_sec: 60,
    indices,
    breadth,
  };

  const resp = new Response(JSON.stringify(payload), {
    status: 200,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "public, max-age=30, s-maxage=60, stale-while-revalidate=30",
      "X-Content-Type-Options": "nosniff",
      "Referrer-Policy": "same-origin",
      "X-Live-Cache": "MISS",
    },
  });

  context.waitUntil(cache.put(cacheKey, resp.clone()));
  return resp;
}
