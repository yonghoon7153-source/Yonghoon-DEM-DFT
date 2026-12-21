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

function cleanNumStr(v) {
  if (v === null || v === undefined || v === "" || typeof v === "boolean") return null;
  const s = String(v).replace(/,/g, "").replace(/%/g, "").trim();
  if (!s) return null;
  const n = Number(s);
  return Number.isFinite(n) ? s : null;
}

/**
 * R2-P1-11: IEEE-754 이진 부동소수점 오차(4.395, -0.0145 등) 없이
 * Python Decimal(ROUND_HALF_UP)과 200/200 완전히 일치하는 10진 문자열 반올림.
 */
function roundHalfUpDecimal(rawVal, digits) {
  const s = cleanNumStr(rawVal);
  if (s === null) return null;
  // 지수표기 포함 시 정규화
  let norm = s;
  if (/[eE]/.test(norm)) {
    const n = Number(norm);
    if (!Number.isFinite(n)) return null;
    norm = n.toFixed(digits + 8);
  }
  const m = norm.match(/^([+-]?)(\d*)(?:\.(\d*))?$/);
  if (!m) return null;
  const neg = m[1] === "-";
  const intPart = m[2] || "0";
  const fracPart = m[3] || "";
  const padded = fracPart.padEnd(digits + 1, "0");
  const keepFrac = padded.slice(0, digits);
  const nextDigit = Number(padded[digits] || "0");
  let scaled = BigInt(intPart + keepFrac);
  if (nextDigit >= 5) scaled += 1n;
  const scaleStr = scaled.toString().padStart(digits + 1, "0");
  const outInt = digits > 0 ? scaleStr.slice(0, -digits) : scaleStr;
  const outFrac = digits > 0 ? "." + scaleStr.slice(-digits) : "";
  const signed = (neg && scaled > 0n ? "-" : "") + outInt + outFrac;
  return Number(signed);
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
    const rawVal = res.closePrice !== undefined && res.closePrice !== null && res.closePrice !== "" ? res.closePrice : res.calcPrice;
    const valStr = cleanNumStr(rawVal);
    if (valStr === null) return null;
    const valNum = Number(valStr);
    if (valNum < 0.5 || valNum > 15) return null;
    const chgVal = roundHalfUpDecimal(res.fluctuations, 3);
    const rawObs = String(res.localTradedAt || "").trim();
    return {
      id: item.id,
      name: item.name,
      value: roundHalfUpDecimal(valStr, 2),
      change: chgVal,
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
