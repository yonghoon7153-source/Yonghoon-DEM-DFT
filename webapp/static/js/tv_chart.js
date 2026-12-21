/* tv_chart.js — 공식 TradingView Lightweight Charts v5 기반 동기화 멀티패널 기술적 차트 엔진
 * (Apache 2.0 자체 호스팅 · 외부 CDN 없음 · strict CSP 준수 · SVG 자동 폴백 포함).
 *
 * 기능:
 *   - 60fps 캔버스 마우스 휠 확대/축소 · 클릭 드래그 이동 · 모바일 핀치 줌/터치 탐색 · Y축 드래그
 *   - 가격 오버레이(Pane 0): 캔들스틱 · 이평선(MA5/20/60) · 볼린저밴드(20, 2σ) · 지지·저항 가격선
 *   - 동기화 보조지표 패널(Pane 1~4): 거래량+MA20 · RSI(14, 70/30) · MACD(12,26,9 + 히스토그램 H) · 스토캐스틱(14,3,3)
 *   - 홈 국내 지수(KOSPI/KOSDAQ) 60거래일 인터랙티브 캔들+MA20 추이 차트(mountIndexMini)
 *   - 라이트/다크 자동 동기화(krx:themechange) · 큰글자 모드 자동 동기화(krx:fontchange) · 확대 모달(⛶ 크게)
 */
(function (global) {
  "use strict";

  var PREF_KEY = "krx_tv_indicators_v1";
  var DEFAULT_OPTS = {
    ma: true,
    bb: false,
    sr: false,
    vol: true,
    rsi: true,
    macd: false,
    stoch: false,
    range: "all", // "20" | "40" | "all"
  };

  var _activeModalCleanup = null;

  function loadPrefs() {
    var out = Object.assign({}, DEFAULT_OPTS);
    try {
      var raw = localStorage.getItem(PREF_KEY);
      if (raw) {
        var parsed = JSON.parse(raw);
        if (parsed && typeof parsed === "object") {
          Object.keys(DEFAULT_OPTS).forEach(function (k) {
            if (typeof DEFAULT_OPTS[k] === "boolean" && typeof parsed[k] === "boolean") {
              out[k] = parsed[k];
            } else if (k === "range" && (parsed[k] === "20" || parsed[k] === "40" || parsed[k] === "all")) {
              out[k] = parsed[k];
            }
          });
        }
      }
    } catch (e) {}
    return out;
  }

  function savePrefs(opts) {
    try { localStorage.setItem(PREF_KEY, JSON.stringify(opts)); } catch (e) {}
  }

  function isLargeFont() {
    return document.documentElement && document.documentElement.getAttribute("data-font") === "large";
  }

  function readTheme(useSurfaceBg) {
    var cs = getComputedStyle(document.documentElement);
    function gv(name, fb) {
      var v = (cs.getPropertyValue(name) || "").trim();
      return v || fb;
    }
    return {
      bg: useSurfaceBg ? gv("--surface", "#ffffff") : gv("--surface-2", "#f9f8f4"),
      ink: gv("--ink", "#14161a"),
      ink3: gv("--ink-3", "#545b66"),
      line: gv("--line", "#dfddd5"),
      grid: gv("--line-2", "#eceae4"),
      up: gv("--up", "#c8372d"),
      down: gv("--down", "#175d8d"),
      accent: gv("--accent", "#175d8d"),
      gold: gv("--gold", "#b0631a"),
      purple: gv("--chart-purple", "#7b3fa0"),
      onAccent: gv("--on-accent", "#ffffff"),
    };
  }

  function esc(s) {
    if (s === null || s === undefined) return "";
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function fmtInt(n) {
    if (n === null || n === undefined || !isFinite(n)) return "—";
    var r = Math.round(Number(n));
    if (r === 0) r = 0;
    return r.toLocaleString("ko-KR");
  }

  function isUsdCurrency() {
    return Boolean(document.body && document.body.getAttribute("data-currency") === "USD");
  }

  function fmtStockPx(n) {
    if (n === null || n === undefined || !isFinite(n)) return "—";
    var v = Number(n);
    if (isUsdCurrency()) {
      var dec = (Math.abs(v) < 1 && v !== 0) ? 4 : 2;
      return "$" + v.toLocaleString("en-US", { minimumFractionDigits: dec, maximumFractionDigits: dec });
    }
    return fmtInt(v);
  }

  function fmtPrice(n, isIndex) {
    if (n === null || n === undefined || !isFinite(n)) return "—";
    var v = Number(n);
    if (isIndex) return v.toLocaleString("ko-KR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    return fmtStockPx(v);
  }

  function fmtDec(n, dec) {
    if (n === null || n === undefined || !isFinite(n)) return "—";
    var d = dec === undefined ? 1 : dec;
    var v = Number(n);
    if (Math.abs(v) < Math.pow(10, -d) * 0.5) v = 0;
    return v.toFixed(d);
  }

  function fmtMacd(n) {
    if (n === null || n === undefined || !isFinite(n)) return "—";
    var v = Number(n);
    return fmtDec(v, Math.abs(v) < 10 ? 1 : 0);
  }

  function fmtVol(n) {
    if (n === null || n === undefined || !isFinite(n)) return "—";
    var v = Number(n);
    if (v <= 0) return "0";
    if (v >= 1e8) return (v / 1e8).toFixed(1) + "억";
    if (v >= 1e4) return (v / 1e4).toFixed(1) + "만";
    return Math.round(v).toLocaleString("ko-KR");
  }

  function rgba(hexOrRgb, alpha) {
    var s = String(hexOrRgb || "").trim();
    if (s.charAt(0) === "#" && (s.length === 7 || s.length === 4)) {
      var r, g, b;
      if (s.length === 7) {
        r = parseInt(s.slice(1, 3), 16);
        g = parseInt(s.slice(3, 5), 16);
        b = parseInt(s.slice(5, 7), 16);
      } else {
        r = parseInt(s[1] + s[1], 16);
        g = parseInt(s[2] + s[2], 16);
        b = parseInt(s[3] + s[3], 16);
      }
      return "rgba(" + r + "," + g + "," + b + "," + alpha + ")";
    }
    return s;
  }

  // ── 기술적 지표 계산기 (Wilder RSI · SMA/EMA · BB 20,2σ · MACD 12,26,9 · Stoch 14,3,3) ──
  function calcSMA(arr, period) {
    var out = new Array(arr.length).fill(null);
    var sum = 0;
    for (var i = 0; i < arr.length; i++) {
      sum += arr[i];
      if (i >= period) sum -= arr[i - period];
      if (i >= period - 1) out[i] = sum / period;
    }
    return out;
  }

  function calcEMA(arr, period) {
    var out = new Array(arr.length).fill(null);
    if (arr.length < period) return out;
    var k = 2 / (period + 1);
    var sum = 0;
    for (var i = 0; i < period; i++) sum += arr[i];
    var ema = sum / period;
    out[period - 1] = ema;
    for (var j = period; j < arr.length; j++) {
      ema = arr[j] * k + ema * (1 - k);
      out[j] = ema;
    }
    return out;
  }

  function calcBB(closes, period, mult) {
    var mid = calcSMA(closes, period);
    var upper = new Array(closes.length).fill(null);
    var lower = new Array(closes.length).fill(null);
    for (var i = period - 1; i < closes.length; i++) {
      var m = mid[i];
      var sq = 0;
      for (var j = i - period + 1; j <= i; j++) {
        var diff = closes[j] - m;
        sq += diff * diff;
      }
      var sd = Math.sqrt(sq / period);
      upper[i] = m + mult * sd;
      lower[i] = Math.max(0, m - mult * sd);
    }
    return { mid: mid, upper: upper, lower: lower };
  }

  function calcRSI(closes, period) {
    var out = new Array(closes.length).fill(null);
    if (closes.length <= period) return out;
    var gainSum = 0, lossSum = 0;
    for (var i = 1; i <= period; i++) {
      var chg = closes[i] - closes[i - 1];
      if (chg >= 0) gainSum += chg;
      else lossSum += -chg;
    }
    var avgGain = gainSum / period;
    var avgLoss = lossSum / period;
    out[period] = avgLoss === 0 ? (avgGain === 0 ? 50 : 100) : 100 - 100 / (1 + avgGain / avgLoss);
    for (var j = period + 1; j < closes.length; j++) {
      var d = closes[j] - closes[j - 1];
      var g = d > 0 ? d : 0;
      var l = d < 0 ? -d : 0;
      avgGain = (avgGain * (period - 1) + g) / period;
      avgLoss = (avgLoss * (period - 1) + l) / period;
      out[j] = avgLoss === 0 ? (avgGain === 0 ? 50 : 100) : 100 - 100 / (1 + avgGain / avgLoss);
    }
    return out;
  }

  function calcMACD(closes) {
    var ema12 = calcEMA(closes, 12);
    var ema26 = calcEMA(closes, 26);
    var macd = new Array(closes.length).fill(null);
    var validMacd = [];
    var validIdx = [];
    for (var i = 0; i < closes.length; i++) {
      if (ema12[i] !== null && ema26[i] !== null) {
        macd[i] = ema12[i] - ema26[i];
        validMacd.push(macd[i]);
        validIdx.push(i);
      }
    }
    var sig = new Array(closes.length).fill(null);
    var hist = new Array(closes.length).fill(null);
    var sigCompact = calcEMA(validMacd, 9);
    for (var k = 0; k < validIdx.length; k++) {
      if (sigCompact[k] !== null) {
        var idx = validIdx[k];
        sig[idx] = sigCompact[k];
        hist[idx] = macd[idx] - sigCompact[k];
      }
    }
    return { macd: macd, signal: sig, hist: hist };
  }

  function calcStoch(highs, lows, closes, kPeriod, smoothK, smoothD) {
    var n = closes.length;
    var rawK = new Array(n).fill(null);
    for (var i = kPeriod - 1; i < n; i++) {
      var hi = -Infinity, lo = Infinity;
      for (var j = i - kPeriod + 1; j <= i; j++) {
        if (highs[j] > hi) hi = highs[j];
        if (lows[j] < lo) lo = lows[j];
      }
      rawK[i] = hi > lo ? ((closes[i] - lo) / (hi - lo)) * 100 : 50;
    }
    function smaNull(arr, p) {
      var res = new Array(arr.length).fill(null);
      for (var a = 0; a < arr.length; a++) {
        if (a < p - 1) continue;
        var s = 0, ok = true;
        for (var b = a - p + 1; b <= a; b++) {
          if (arr[b] === null) { ok = false; break; }
          s += arr[b];
        }
        if (ok) res[a] = s / p;
      }
      return res;
    }
    var slowK = smaNull(rawK, smoothK);
    var slowD = smaNull(slowK, smoothD);
    return { k: slowK, d: slowD };
  }

  function findLastDiscontinuityIdx(series) {
    var n = (series || []).length;
    var lastIdx = -1;
    for (var i = 1; i < n; i++) {
      var pc = Number(series[i - 1].c), cc = Number(series[i].c);
      if (pc > 0 && cc > 0) {
        var r = ((cc - pc) / pc) * 100;
        if (r > 35 || r < -35) lastIdx = i;
      }
    }
    return lastIdx;
  }

  function hasPriceDiscontinuity(series) {
    var n = (series || []).length;
    var lastIdx = findLastDiscontinuityIdx(series);
    return lastIdx >= Math.max(1, n - 60);
  }

  function padLeadingNulls(arr, pad) {
    if (!pad || pad <= 0) return arr;
    return new Array(pad).fill(null).concat(arr);
  }

  function computeAllIndicators(series, forceDiscontinuity) {
    var closes = series.map(function (b) { return Number(b.c); });
    var highs = series.map(function (b) { return Number(b.h); });
    var lows = series.map(function (b) { return Number(b.l); });
    var vols = series.map(function (b) { return Number(b.v || 0); });
    var n = series.length;
    var lastDiscIdx = findLastDiscontinuityIdx(series);
    var disc = Boolean(forceDiscontinuity || lastDiscIdx >= Math.max(1, n - 60));
    if (disc) {
      var nulls = new Array(n).fill(null);
      return {
        discontinuity: true,
        ma5: nulls,
        ma20: nulls,
        ma60: nulls,
        bb: { mid: nulls, upper: nulls, lower: nulls },
        volMa20: calcSMA(vols, 20),
        rsi: nulls,
        macd: { macd: nulls, signal: nulls, hist: nulls },
        stoch: { k: nulls, d: nulls },
      };
    }

    // Codex 6.3 R5 P1-C: Re-seed MACD/RSI/BB/Stoch/SMA cleanly after any historical discontinuity > 60 bars ago
    // so 75-bar local charts match Python analyzer's post-jump re-seeded MACD (0.0) and RSI (50.0) exactly.
    var seedIdx = (lastDiscIdx > 0 && lastDiscIdx < n - 60) ? lastDiscIdx : 0;
    var cClean = seedIdx > 0 ? closes.slice(seedIdx) : closes;
    var hClean = seedIdx > 0 ? highs.slice(seedIdx) : highs;
    var lClean = seedIdx > 0 ? lows.slice(seedIdx) : lows;

    var sma5 = padLeadingNulls(calcSMA(cClean, 5), seedIdx);
    var sma20 = padLeadingNulls(calcSMA(cClean, 20), seedIdx);
    var sma60 = padLeadingNulls(calcSMA(cClean, 60), seedIdx);
    // Codex 6.3 R6 P1-2: Never pull embedded MA/RSI values whose rolling window crosses a historical discontinuity!
    var ma5 = series.map(function (b, i) {
      if (seedIdx > 0 && i < seedIdx + 4) return null;
      return (b.m5 !== undefined && b.m5 !== null) ? Number(b.m5) : sma5[i];
    });
    var ma20 = series.map(function (b, i) {
      if (seedIdx > 0 && i < seedIdx + 19) return null;
      return (b.m20 !== undefined && b.m20 !== null) ? Number(b.m20) : sma20[i];
    });
    var ma60 = series.map(function (b, i) {
      if (seedIdx > 0 && i < seedIdx + 59) return null;
      return (b.m60 !== undefined && b.m60 !== null) ? Number(b.m60) : sma60[i];
    });
    var rsiRaw = padLeadingNulls(calcRSI(cClean, 14), seedIdx);
    // Codex 6.3 UI: Prefer full-history Wilder RSI(14) embedded on daily bars so chart RSI matches diagnosis tile exactly
    var rsi = series.map(function (b, i) {
      if (seedIdx > 0 && i < seedIdx + 14) return null;
      return (b.r !== undefined && b.r !== null && isFinite(Number(b.r))) ? Number(b.r) : rsiRaw[i];
    });
    var bbClean = calcBB(cClean, 20, 2);
    var macdClean = calcMACD(cClean);
    var stochClean = calcStoch(hClean, lClean, cClean, 14, 3, 3);

    return {
      discontinuity: false,
      ma5: ma5,
      ma20: ma20,
      ma60: ma60,
      bb: {
        mid: padLeadingNulls(bbClean.mid, seedIdx),
        upper: padLeadingNulls(bbClean.upper, seedIdx),
        lower: padLeadingNulls(bbClean.lower, seedIdx),
      },
      volMa20: calcSMA(vols, 20),
      rsi: rsi,
      macd: {
        macd: padLeadingNulls(macdClean.macd, seedIdx),
        signal: padLeadingNulls(macdClean.signal, seedIdx),
        hist: padLeadingNulls(macdClean.hist, seedIdx),
      },
      stoch: {
        k: padLeadingNulls(stochClean.k, seedIdx),
        d: padLeadingNulls(stochClean.d, seedIdx),
      },
    };
  }

  // ── 시계열 타임스탬프 정규화 (strictly ascending unique time for TradingView) ──
  function normalizeSeries(rawSeries) {
    var clean = [];
    var isIntraday = false;
    var nowYear = new Date().getFullYear();

    for (var i = 0; i < (rawSeries || []).length; i++) {
      var b = rawSeries[i];
      if (!b) continue;
      var ds = String(b.d || "").trim();
      var tvTime = null;
      var mDay = /^(\d{4})-(\d{2})-(\d{2})$/.exec(ds);
      if (mDay) {
        tvTime = ds;
      } else {
        isIntraday = true;
        var mFull = /^(\d{4})-(\d{2})-(\d{2})\s+(\d{2}):(\d{2})/.exec(ds);
        var mShort = /^(\d{2})-(\d{2})\s+(\d{2}):(\d{2})/.exec(ds);
        if (mFull) {
          tvTime = Math.floor(Date.UTC(+mFull[1], +mFull[2] - 1, +mFull[3], +mFull[4], +mFull[5]) / 1000);
        } else if (mShort) {
          tvTime = Math.floor(Date.UTC(nowYear, +mShort[1] - 1, +mShort[2], +mShort[3], +mShort[4]) / 1000);
        } else {
          tvTime = Math.floor(Date.UTC(nowYear, 0, 1, 9, 0) / 1000) + i * 300;
        }
      }
      var o = Number(b.o), h = Number(b.h), l = Number(b.l), c = Number(b.c), v = Number(b.v || 0);
      if (!isFinite(o) || !isFinite(h) || !isFinite(l) || !isFinite(c)) continue;
      clean.push({
        d: ds,
        tvTime: tvTime,
        o: o,
        h: Math.max(h, o, c),
        l: Math.min(l, o, c),
        c: c,
        v: Math.max(0, isFinite(v) ? v : 0),
        m5: b.m5,
        m20: b.m20,
        m60: b.m60,
        r: b.r,
        chg: b.chg,
      });
    }

    // Deduplicate & guarantee strictly ascending order
    if (!isIntraday) {
      clean.sort(function (a, b) { return a.tvTime < b.tvTime ? -1 : (a.tvTime > b.tvTime ? 1 : 0); });
      var dedupD = [];
      for (var j = 0; j < clean.length; j++) {
        if (dedupD.length && dedupD[dedupD.length - 1].tvTime === clean[j].tvTime) {
          dedupD[dedupD.length - 1] = clean[j];
        } else {
          dedupD.push(clean[j]);
        }
      }
      clean = dedupD;
    } else {
      clean.sort(function (a, b) { return a.tvTime - b.tvTime; });
      var dedupT = [];
      for (var k = 0; k < clean.length; k++) {
        if (dedupT.length && clean[k].tvTime <= dedupT[dedupT.length - 1].tvTime) {
          clean[k].tvTime = dedupT[dedupT.length - 1].tvTime + 60;
        }
        dedupT.push(clean[k]);
      }
      clean = dedupT;
    }

    return { series: clean, isIntraday: isIntraday };
  }

  function timeKey(t) {
    if (t === null || t === undefined) return "";
    if (typeof t === "object" && t.year !== undefined) {
      var mm = t.month < 10 ? "0" + t.month : String(t.month);
      var dd = t.day < 10 ? "0" + t.day : String(t.day);
      return t.year + "-" + mm + "-" + dd;
    }
    return String(t);
  }

  function formatReadout(series, ind, absIdx, opts, hasMa60) {
    var d = series[absIdx];
    if (!d) return { ohlc: "", ind: "" };
    var prev = absIdx > 0 ? series[absIdx - 1].c : d.o;
    // Codex 6.3 R4 P0-2: Use official KRX daily % when present; hold unadjusted >±35% jumps instead of printing +683.81%
    var hasOfficialChg = (d.chg !== undefined && d.chg !== null && isFinite(Number(d.chg)));
    var rawPct = prev ? ((d.c - prev) / prev) * 100 : 0;
    var isUnadjJump = (!hasOfficialChg && prev > 0 && Math.abs(rawPct) > 35);
    var chgStr;
    if (isUnadjJump) {
      chgStr = "(기준가 급변동 · 보류)";
    } else {
      var chgPct = hasOfficialChg ? Number(d.chg) : rawPct;
      var sign = chgPct > 0 ? "+" : "";
      chgStr = "(" + sign + chgPct.toFixed(2) + "%)";
    }
    var ohlc =
      d.d + "  시 " + fmtStockPx(d.o) + " · 고 " + fmtStockPx(d.h) + " · 저 " + fmtStockPx(d.l) +
      " · 종 " + fmtStockPx(d.c) + " " + chgStr + " · 량 " + fmtVol(d.v);

    if (ind && ind.discontinuity) {
      return { ohlc: ohlc, ind: "기준가 급변동 감지 — 이평선·보조지표 보류" };
    }

    var parts = [];
    if (opts.ma) {
      if (ind.ma5[absIdx] !== null) parts.push("MA5 " + fmtStockPx(ind.ma5[absIdx]));
      if (ind.ma20[absIdx] !== null) parts.push("MA20 " + fmtStockPx(ind.ma20[absIdx]));
      if (hasMa60 && ind.ma60[absIdx] !== null) parts.push("MA60 " + fmtStockPx(ind.ma60[absIdx]));
    }
    if (opts.bb && ind.bb.upper[absIdx] !== null) {
      parts.push("BB " + fmtStockPx(ind.bb.upper[absIdx]) + "/" + fmtStockPx(ind.bb.lower[absIdx]));
    }
    if (opts.rsi && ind.rsi[absIdx] !== null) {
      parts.push("RSI " + fmtDec(ind.rsi[absIdx], 1));
    }
    if (opts.macd && ind.macd.macd[absIdx] !== null) {
      parts.push("MACD " + fmtMacd(ind.macd.macd[absIdx]) + "/" + fmtMacd(ind.macd.signal[absIdx]) + " (H " + fmtMacd(ind.macd.hist[absIdx]) + ")");
    }
    if (opts.stoch && ind.stoch.k[absIdx] !== null) {
      parts.push("Stoch " + fmtDec(ind.stoch.k[absIdx], 1) + "/" + fmtDec(ind.stoch.d[absIdx], 1));
    }
    return { ohlc: ohlc, ind: parts.join(" · ") };
  }

  function countValid(arr) {
    var c = 0;
    for (var i = 0; i < arr.length; i++) {
      if (arr[i] !== null && arr[i] !== undefined && isFinite(arr[i])) c += 1;
    }
    return c;
  }

  function isTouchPrimary() {
    try {
      return !!(window.matchMedia && window.matchMedia("(pointer: coarse)").matches);
    } catch (e) {
      return false;
    }
  }

  // 마우스/터치 드래그 블록 구간 확대(Box-Zoom) + 기간 수익률 뱃지 + 더블클릭/원래대로 리셋
  function attachBoxZoom(canvasEl, chart, series, cfg) {
    cfg = cfg || {};
    var boxEl = document.createElement("div");
    boxEl.className = "tv-zoom-box";
    boxEl.hidden = true;
    var badgeEl = document.createElement("div");
    badgeEl.className = "tv-zoom-badge mono";
    badgeEl.hidden = true;
    var resetBtn = document.createElement("button");
    resetBtn.type = "button";
    resetBtn.className = "tv-zoom-reset";
    resetBtn.textContent = "↺ 전체";
    resetBtn.title = "전체 구간으로 되돌리기 (더블클릭)";
    resetBtn.setAttribute("aria-label", "차트 확대 초기화");
    resetBtn.hidden = true;

    canvasEl.appendChild(boxEl);
    canvasEl.appendChild(badgeEl);
    canvasEl.appendChild(resetBtn);

    var isBoxMode = typeof cfg.isBoxMode === "function" ? cfg.isBoxMode : function () { return true; };
    var allowTouchBox = !!cfg.allowTouchBox;
    var dragging = false;
    var activePointerId = null;
    var startX = 0;
    var curX = 0;
    var bounds = null;

    function getPlotBounds() {
      var rect = canvasEl.getBoundingClientRect();
      var rightW = 56;
      var timeH = 26;
      try {
        var ps = chart.priceScale("right");
        if (ps && typeof ps.width === "function") {
          var pw = ps.width();
          if (pw > 8 && pw < rect.width * 0.5) rightW = pw;
        }
      } catch (e) {}
      try {
        var ts = chart.timeScale();
        if (ts && typeof ts.height === "function") {
          var th = ts.height();
          if (th > 8 && th < rect.height * 0.5) timeH = th;
        }
      } catch (e) {}
      return {
        rect: rect,
        plotW: Math.max(40, rect.width - rightW),
        plotH: Math.max(40, rect.height - timeH),
      };
    }

    function xToLogical(x, plotW) {
      var ts = chart.timeScale();
      var val = null;
      try { val = ts.coordinateToLogical(x); } catch (e) {}
      if (val !== null && val !== undefined && isFinite(val)) return val;
      var vr = null;
      try { vr = ts.getVisibleLogicalRange(); } catch (e) {}
      if (vr && isFinite(vr.from) && isFinite(vr.to) && plotW > 0) {
        return vr.from + (Math.max(0, Math.min(plotW, x)) / plotW) * (vr.to - vr.from);
      }
      return (Math.max(0, Math.min(plotW, x)) / Math.max(1, plotW)) * Math.max(1, series.length - 1);
    }

    function syncResetVisibility() {
      var vr = null;
      try { vr = chart.timeScale().getVisibleLogicalRange(); } catch (e) {}
      if (!vr || !isFinite(vr.from) || !isFinite(vr.to)) {
        resetBtn.hidden = true;
        return;
      }
      var span = vr.to - vr.from;
      resetBtn.hidden = !(span < series.length - 1.5);
    }

    function resetZoom() {
      try { chart.timeScale().fitContent(); } catch (e) {}
      resetBtn.hidden = true;
      if (typeof cfg.onReset === "function") cfg.onReset();
    }

    function hideSelection() {
      dragging = false;
      activePointerId = null;
      bounds = null;
      boxEl.hidden = true;
      badgeEl.hidden = true;
      canvasEl.classList.remove("is-dragging-zoom");
    }

    function updateVisual() {
      if (!dragging || !bounds) return;
      var x1 = Math.max(0, Math.min(startX, curX));
      var x2 = Math.min(bounds.plotW, Math.max(startX, curX));
      var w = x2 - x1;
      if (w < 6) {
        boxEl.hidden = true;
        badgeEl.hidden = true;
        return;
      }
      boxEl.hidden = false;
      boxEl.style.left = x1 + "px";
      boxEl.style.top = "0px";
      boxEl.style.width = w + "px";
      boxEl.style.height = bounds.plotH + "px";

      var l1 = xToLogical(x1, bounds.plotW);
      var l2 = xToLogical(x2, bounds.plotW);
      var lo = Math.max(0, Math.min(series.length - 1, Math.round(Math.min(l1, l2))));
      var hi = Math.max(0, Math.min(series.length - 1, Math.round(Math.max(l1, l2))));
      var cnt = hi - lo + 1;
      var d1 = series[lo] ? (series[lo].d.length >= 10 ? series[lo].d.slice(5) : series[lo].d) : "";
      var d2 = series[hi] ? (series[hi].d.length >= 10 ? series[hi].d.slice(5) : series[hi].d) : "";
      var p0 = series[lo] ? series[lo].c : 0;
      var p1 = series[hi] ? series[hi].c : 0;
      var pctText = "";
      badgeEl.classList.remove("is-up", "is-down");
      // Codex 6.3 R4 P0-2: Suppress distorted span % when drag selection crosses an unadjusted >±35% discontinuity
      var crossesDisc = false;
      for (var dk = lo + 1; dk <= hi; dk++) {
        var dp0 = series[dk - 1] ? Number(series[dk - 1].c) : 0;
        var dp1 = series[dk] ? Number(series[dk].c) : 0;
        if (dp0 > 0 && dp1 > 0 && Math.abs(((dp1 - dp0) / dp0) * 100) > 35) {
          crossesDisc = true;
          break;
        }
      }
      if (crossesDisc) {
        pctText = " (급변동 구간 · 수익률 보류)";
      } else if (p0 > 0 && isFinite(p0) && isFinite(p1)) {
        var pct = ((p1 - p0) / p0) * 100;
        pctText = " (" + (pct > 0 ? "+" : "") + pct.toFixed(2) + "%)";
        if (pct > 0.005) badgeEl.classList.add("is-up");
        else if (pct < -0.005) badgeEl.classList.add("is-down");
      }
      badgeEl.textContent = d1 + " ~ " + d2 + " · " + cnt + "봉" + pctText;
      badgeEl.hidden = false;
      var bw = badgeEl.offsetWidth || 160;
      var bx = Math.max(4, Math.min(bounds.plotW - bw - 4, (x1 + x2) / 2 - bw / 2));
      badgeEl.style.left = bx + "px";
      badgeEl.style.top = "6px";
    }

    function commitZoom() {
      if (!dragging || !bounds) return;
      var x1 = Math.max(0, Math.min(startX, curX));
      var x2 = Math.min(bounds.plotW, Math.max(startX, curX));
      var b = bounds;
      hideSelection();
      if (x2 - x1 < 10) return;
      var l1 = xToLogical(x1, b.plotW);
      var l2 = xToLogical(x2, b.plotW);
      var lo = Math.max(0, Math.min(series.length - 1, Math.floor(Math.min(l1, l2))));
      var hi = Math.max(0, Math.min(series.length - 1, Math.ceil(Math.max(l1, l2))));
      if (hi - lo < 2) {
        var mid = Math.round((lo + hi) / 2);
        lo = Math.max(0, mid - 1);
        hi = Math.min(series.length - 1, lo + 2);
        lo = Math.max(0, hi - 2);
      }
      try {
        chart.timeScale().setVisibleLogicalRange({ from: lo - 0.5, to: hi + 0.5 });
      } catch (e) {}
      resetBtn.hidden = false;
      if (typeof cfg.onZoom === "function") cfg.onZoom(lo, hi);
    }

    function onMouseDownCapture(ev) {
      if (ev.button !== 0) return;
      if (ev.target && ev.target.closest && ev.target.closest(".tv-zoom-reset")) return;
      if (isBoxMode() || ev.shiftKey) {
        var b = getPlotBounds();
        var x = ev.clientX - b.rect.left;
        var y = ev.clientY - b.rect.top;
        if (x >= 0 && x <= b.plotW && y >= 0 && y <= b.plotH) {
          ev.stopPropagation();
        }
      }
    }

    function onPointerDown(ev) {
      if (ev.button !== undefined && ev.button !== 0) return;
      if (ev.target && ev.target.closest && ev.target.closest(".tv-zoom-reset")) return;
      var isTouch = ev.pointerType === "touch";
      var boxWanted = isBoxMode() || (!isTouch && ev.shiftKey);
      if (!boxWanted) return;
      if (isTouch && !allowTouchBox) return;

      var b = getPlotBounds();
      var x = ev.clientX - b.rect.left;
      var y = ev.clientY - b.rect.top;
      if (x < 0 || x > b.plotW || y < 0 || y > b.plotH) return;

      dragging = true;
      activePointerId = ev.pointerId;
      bounds = b;
      startX = x;
      curX = x;
      canvasEl.classList.add("is-dragging-zoom");
      ev.preventDefault();
    }

    function onPointerMove(ev) {
      if (!dragging || !bounds) return;
      if (activePointerId !== null && ev.pointerId !== undefined && ev.pointerId !== activePointerId) return;
      curX = Math.max(0, Math.min(bounds.plotW, ev.clientX - bounds.rect.left));
      updateVisual();
    }

    function onPointerUp(ev) {
      if (!dragging) return;
      if (activePointerId !== null && ev.pointerId !== undefined && ev.pointerId !== activePointerId) return;
      if (bounds) curX = Math.max(0, Math.min(bounds.plotW, ev.clientX - bounds.rect.left));
      commitZoom();
    }

    function onPointerCancel() {
      if (dragging) hideSelection();
    }

    function onKeyDown(ev) {
      if (dragging && ev.key === "Escape") {
        ev.preventDefault();
        ev.stopPropagation();
        hideSelection();
      }
    }

    function onDblClick(ev) {
      if (ev.target && ev.target.closest && ev.target.closest(".tv-zoom-reset")) return;
      var b = getPlotBounds();
      var x = ev.clientX - b.rect.left;
      var y = ev.clientY - b.rect.top;
      if (x < 0 || x > b.plotW || y < 0 || y > b.plotH) return;
      resetZoom();
    }

    function onResetClick(ev) {
      ev.stopPropagation();
      resetZoom();
    }

    var onRangeChange = function () { syncResetVisibility(); };
    try { chart.timeScale().subscribeVisibleLogicalRangeChange(onRangeChange); } catch (e) {}

    canvasEl.addEventListener("mousedown", onMouseDownCapture, true);
    canvasEl.addEventListener("pointerdown", onPointerDown, true);
    canvasEl.addEventListener("dblclick", onDblClick);
    resetBtn.addEventListener("click", onResetClick);
    window.addEventListener("pointermove", onPointerMove);
    window.addEventListener("pointerup", onPointerUp);
    window.addEventListener("pointercancel", onPointerCancel);
    window.addEventListener("keydown", onKeyDown, true);

    syncResetVisibility();

    return function cleanup() {
      hideSelection();
      try { chart.timeScale().unsubscribeVisibleLogicalRangeChange(onRangeChange); } catch (e) {}
      canvasEl.removeEventListener("mousedown", onMouseDownCapture, true);
      canvasEl.removeEventListener("pointerdown", onPointerDown, true);
      canvasEl.removeEventListener("dblclick", onDblClick);
      resetBtn.removeEventListener("click", onResetClick);
      window.removeEventListener("pointermove", onPointerMove);
      window.removeEventListener("pointerup", onPointerUp);
      window.removeEventListener("pointercancel", onPointerCancel);
      window.removeEventListener("keydown", onKeyDown, true);
      if (boxEl.parentNode) boxEl.parentNode.removeChild(boxEl);
      if (badgeEl.parentNode) badgeEl.parentNode.removeChild(badgeEl);
      if (resetBtn.parentNode) resetBtn.parentNode.removeChild(resetBtn);
    };
  }

  // 보조지표 초보자용 쉬운 설명 사전 (호버 툴팁 + 토글 가이드 + 현재 종목 실시간 해석)
  var INDICATOR_GUIDE = {
    ma: {
      name: "이평선 (MA 5·20·60)",
      tip: "최근 5·20·60봉 평균 가격선 — 주가가 선 위에 있으면 상승 흐름",
      desc: "최근 일정 기간의 평균 주가를 이은 추세선입니다. 파란선(5봉)이 노란선(20봉) 위로 올라오면 단기 상승 전환(골든크로스), 아래로 내려가면 조정 신호로 봅니다.",
    },
    bb: {
      name: "볼린저 밴드 (BB 20, 2σ)",
      tip: "주가가 주로 움직이는 정상 가격 통로 — 하단 근접 과매도 · 상단 돌파 과열",
      desc: "20봉 평균을 중심으로 주가 변동폭(±2표준편차)을 그린 가격 통로입니다. 하단선 부근은 단기 과매도(반등 주시), 상단선 돌파는 단기 과열을 뜻합니다. 통로가 좁아지면 큰 변동이 임박한 경우가 많습니다.",
    },
    sr: {
      name: "지지·저항 (고점·중심·저점)",
      tip: "구간 내 주가가 막혔던 고점(저항)과 받쳐줬던 저점(지지) 가격대",
      desc: "보고 있는 구간에서 가장 높았던 가격(저항선)과 가장 낮았던 가격(지지선), 그리고 중간값입니다. 지지선 부근에서 거래량이 붙으며 반등하거나 저항선을 돌파할 때 주목합니다.",
    },
    vol: {
      name: "거래량 + 20봉 평균선",
      tip: "거래된 주식 수 — 주가 상승과 함께 노란 평균선 1.8배 이상 터지면 강한 매수세",
      desc: "봉마다 거래된 주식 수와 20봉 평균선(노란선)입니다. 주가가 오를 때 거래량이 평균의 1.8배 이상 진하게 터지면 신뢰도 높은 매수세로 해석합니다.",
    },
    rsi: {
      name: "RSI (14, 상대강도지수)",
      tip: "매수·매도 힘의 균형(0~100) — 30 이하 과매도 · 70 이상 과매수",
      desc: "최근 14봉 동안 상승 압력과 하락 압력의 비율을 0~100으로 나타냅니다. 보통 30 이하는 과매도(단기 반등 후보), 70 이상은 과매수(단기 과열 주의) 구간으로 봅니다.",
    },
    macd: {
      name: "MACD (12·26·9 + 히스토그램)",
      tip: "단기·장기 추세 힘 차이 — 파란선이 노란선 위로 돌파하고 막대가 빨간색(+)이면 상승 탄력",
      desc: "12봉과 26봉 이동평균의 차이(파란선)와 시그널선(노란선), 그리고 둘의 간격(막대 H)을 보여줍니다. 파란선이 노란선을 위로 뚫거나 막대가 파란색(-)에서 빨간색(+)으로 바뀌면 상승 탄력이 붙는 신호입니다.",
    },
    stoch: {
      name: "스토캐스틱 (14·3·3)",
      tip: "최근 14봉 고점~저점 중 현재 주가 위치(0~100) — 20 이하 바닥권 · 80 이상 고점권",
      desc: "최근 14봉의 최고가~최저가 사이에서 현재 주가가 어느 높이에 있는지 %로 보여줍니다. 20 이하에서 파란선(%K)이 빨간 점선(%D)을 위로 뚫으면 단기 반등 신호, 80 이상은 단기 과열 구간으로 봅니다.",
    },
  };

  function describeIndicatorNow(key, series, ind, opts) {
    if (!series || !series.length) return "";
    // Codex 6.3 R3 P0-C: Suppress distorted MA/BB/RSI/MACD/Stoch auto-interpretation on price-discontinuity stocks
    if (key !== "vol" && key !== "sr" && ((ind && ind.discontinuity) || (opts && opts.discontinuity))) {
      return "기준가 급변동(감자·병합·거래재개 등)으로 보조지표 해석이 보류되었습니다.";
    }
    var i = series.length - 1;
    var b = series[i];
    if (key === "ma") {
      var m5 = ind.ma5[i], m20 = ind.ma20[i];
      if (m20 !== null && m20 > 0) {
        var diffPct = ((b.c - m20) / m20) * 100;
        var sign = diffPct > 0 ? "+" : "";
        var pos = b.c >= m20 ? "MA20 위(단기 우세)" : "MA20 아래(조정 구간)";
        var cross = (m5 !== null && m5 >= m20) ? "정배열(MA5 ≥ MA20)" : (m5 !== null ? "역배열(MA5 < MA20)" : "");
        return "현재 종가 " + pos + " (" + sign + diffPct.toFixed(1) + "%)" + (cross ? " · " + cross : "");
      }
      return "20봉 이상 데이터가 쌓이면 추세 배열이 표시됩니다";
    }
    if (key === "bb") {
      var up = ind.bb.upper[i], lo = ind.bb.lower[i];
      if (up !== null && lo !== null && up > lo) {
        var pctB = Math.round(((b.c - lo) / (up - lo)) * 100);
        var state = pctB >= 85 ? "상단선 근접(단기 과열 주의)" : (pctB <= 15 ? "하단선 근접(단기 과매도 구간)" : "통로 중앙 부근(안정)");
        return "현재 밴드 내 위치 " + pctB + "% → " + state;
      }
      return "구간 변동폭이 없거나 20봉 미만입니다";
    }
    if (key === "sr") {
      var visStart = opts.range === "20" ? Math.max(0, series.length - 20) : (opts.range === "40" ? Math.max(0, series.length - 40) : 0);
      var hi = -Infinity, lo2 = Infinity;
      for (var k = visStart; k < series.length; k++) {
        if (series[k].h > hi) hi = series[k].h;
        if (series[k].l < lo2) lo2 = series[k].l;
      }
      if (isFinite(hi) && isFinite(lo2)) {
        var isUsd = document.body && document.body.getAttribute("data-currency") === "USD";
        var fmtSr = function (v) {
          if (isUsd) return "$" + Number(v).toLocaleString("en-US", { minimumFractionDigits: Math.abs(v) < 1 ? 4 : 2, maximumFractionDigits: Math.abs(v) < 1 ? 4 : 2 });
          return fmtInt(v) + "원";
        };
        if (Math.abs(hi - lo2) < 1e-6) return "구간 전 봉 동일 가격 (보합 " + fmtSr(hi) + ")";
        return "구간 고점 " + fmtSr(hi) + " · 저점 " + fmtSr(lo2);
      }
      return "";
    }
    if (key === "vol") {
      var avgV = ind.volMa20[i];
      if (avgV && avgV > 0) {
        var ratio = b.v / avgV;
        var vState = ratio >= 1.8 ? "평균 대비 거래 급증!" : (ratio <= 0.5 ? "거래 한산" : "보통 수준");
        return "최근 거래량 " + fmtVol(b.v) + " (20봉 평균의 " + ratio.toFixed(1) + "배 · " + vState + ")";
      }
      return "최근 거래량 " + fmtVol(b.v);
    }
    if (key === "rsi") {
      var r = ind.rsi[i];
      if (r !== null && isFinite(r)) {
        var rState = r >= 70 ? "70 이상 과매수(과열 주의)" : (r <= 30 ? "30 이하 과매도(반등 주시)" : "중립 구간");
        return "현재 RSI " + fmtDec(r, 1) + " → " + rState;
      }
      return "14봉 이상 데이터 필요";
    }
    if (key === "macd") {
      var m = ind.macd.macd[i], sg = ind.macd.signal[i], h = ind.macd.hist[i];
      if (m !== null && sg !== null && h !== null) {
        var mState = h > 0 ? "히스토그램 양수(상승 탄력)" : (h < 0 ? "히스토그램 음수(하락 압력)" : "중립(0)");
        return "현재 MACD " + fmtMacd(m) + " / 시그널 " + fmtMacd(sg) + " → " + mState;
      }
      return "26봉 이상 데이터 필요";
    }
    if (key === "stoch") {
      var sk = ind.stoch.k[i], sd = ind.stoch.d[i];
      if (sk !== null && isFinite(sk)) {
        var sState = sk >= 80 ? "80 이상 단기 고점권" : (sk <= 20 ? "20 이하 단기 바닥권" : "중립 구간");
        return "현재 %K " + fmtDec(sk, 1) + (sd !== null ? " / %D " + fmtDec(sd, 1) : "") + " → " + sState;
      }
      return "14봉 이상 데이터 필요";
    }
    return "";
  }

  // ── 메인 트레이딩뷰 멀티패널 차트 마운트 (종목 드로어 & 크게보기 모달) ──
  function mount(hostEl, rawSeries, cfg) {
    if (!hostEl) return;
    if (typeof hostEl._tvCleanup === "function") {
      hostEl._tvCleanup();
      hostEl._tvCleanup = null;
    }
    cfg = cfg || {};
    var opts = cfg.opts ? Object.assign({}, cfg.opts) : loadPrefs();
    var tfLabel = cfg.tfLabel || "일봉";
    var isWide = Boolean(cfg.isWide);
    var stockTitle = cfg.stockTitle || "";
    var onExpand = cfg.onExpand || null;
    var onOptsChange = cfg.onOptsChange || null;
    var onRefresh = cfg.onRefresh || null;

    var norm = normalizeSeries(rawSeries);
    var series = norm.series;
    var isIntraday = norm.isIntraday;
    if (!series || series.length < 3) {
      hostEl.innerHTML = '<div class="chart-state">선택한 주기의 차트 데이터가 부족합니다.</div>';
      return;
    }

    var isDiscontinuity = Boolean(cfg.discontinuity || hasPriceDiscontinuity(series));
    var ind = computeAllIndicators(series, isDiscontinuity);
    var hasMa60 = countValid(ind.ma60) > 1;
    var timeToIdx = {};
    for (var ti = 0; ti < series.length; ti++) {
      timeToIdx[timeKey(series[ti].tvTime)] = ti;
    }

    var chipDefs = [
      { key: "ma", label: "이평선" },
      { key: "bb", label: "볼린저" },
      { key: "sr", label: "지지·저항" },
      { key: "vol", label: "거래량" },
      { key: "rsi", label: "RSI" },
      { key: "macd", label: "MACD" },
      { key: "stoch", label: "스토캐스틱" },
    ];
    var rangeDefs = [
      { key: "20", label: "20봉" },
      { key: "40", label: "40봉" },
      { key: "all", label: "전체" },
    ];

    var dragMode = isTouchPrimary() ? "pan" : "zoom";
    var guideOpen = false;

    function renderGuideHtml() {
      var rows = chipDefs.map(function (c) {
        var g = INDICATOR_GUIDE[c.key];
        var on = Boolean(opts[c.key]);
        var live = describeIndicatorNow(c.key, series, ind, Object.assign({ discontinuity: isDiscontinuity }, opts));
        return (
          '<button type="button" class="tv-guide-item' + (on ? " is-on" : "") + '" data-tv-guide-toggle="' + c.key + '" aria-pressed="' + (on ? "true" : "false") + '">' +
            '<div class="tv-guide-top">' +
              '<span class="tv-guide-name">' + esc(g.name) + '</span>' +
              '<span class="tv-guide-state">' + (on ? "켜짐" : "꺼짐") + '</span>' +
            '</div>' +
            '<p class="tv-guide-desc">' + esc(g.desc) + '</p>' +
            (live ? '<div class="tv-guide-live mono">' + esc(live) + '</div>' : '') +
          '</button>'
        );
      }).join("");
      return (
        '<div class="tv-guide-head">' +
          '<div><b>보조지표 쉬운 설명</b> <span class="muted">· 항목을 누르면 차트에 바로 켜고 끌 수 있어요</span></div>' +
          '<button type="button" class="tv-guide-close" data-tv-guide aria-label="지표 설명 닫기">닫기 ✕</button>' +
        '</div>' +
        '<div class="tv-guide-grid">' + rows + '</div>' +
        '<div class="tv-guide-foot muted">※ 보조지표는 과거 주가·거래량 기반 참고 신호이며 단독 매매 근거가 될 수 없습니다.</div>'
      );
    }

    function updateGuidePanel() {
      var panel = hostEl.querySelector("[data-tv-guide-panel]");
      var btn = hostEl.querySelector("[data-tv-guide]");
      if (btn) {
        btn.classList.toggle("active", guideOpen);
        btn.setAttribute("aria-expanded", guideOpen ? "true" : "false");
        btn.textContent = guideOpen ? "지표 뜻 ▴" : "? 지표 뜻";
      }
      if (!panel) return;
      panel.hidden = !guideOpen;
      if (guideOpen) {
        panel.innerHTML = renderGuideHtml();
      }
    }

    function buildShell() {
      var h = '<div class="tv-toolbar">';
      h += '<div class="tv-chips" role="group" aria-label="차트 보조지표 선택">';
      chipDefs.forEach(function (c) {
        var g = INDICATOR_GUIDE[c.key];
        var tip = g ? g.tip : c.label;
        h += '<button type="button" class="tv-chip' + (opts[c.key] ? " active" : "") + '" data-tv-ind="' + c.key + '" aria-pressed="' + (opts[c.key] ? "true" : "false") + '" title="' + esc(tip) + '">' + c.label + "</button>";
      });
      h += '<button type="button" class="tv-help-btn' + (guideOpen ? " active" : "") + '" data-tv-guide aria-expanded="' + (guideOpen ? "true" : "false") + '" title="각 보조지표의 쉬운 뜻과 현재 종목 해석 보기">' + (guideOpen ? "지표 뜻 ▴" : "? 지표 뜻") + "</button>";
      h += "</div>";
      h += '<div class="tv-tools-right">';
      h += '<button type="button" class="tv-drag-btn' + (dragMode === "zoom" ? " active" : "") + '" data-tv-dragmode aria-pressed="' + (dragMode === "zoom" ? "true" : "false") + '" title="마우스 드래그 모드 전환 (블록확대 / 차트이동)">' + (dragMode === "zoom" ? "🔍 블록확대" : "✋ 이동") + "</button>";
      h += '<div class="tv-range-grp" role="group" aria-label="표시 봉 수">';
      rangeDefs.forEach(function (r) {
        var on = opts.range === r.key;
        h += '<button type="button" class="tv-rng' + (on ? " active" : "") + '" data-tv-rng="' + r.key + '" aria-pressed="' + (on ? "true" : "false") + '">' + r.label + "</button>";
      });
      h += "</div>";
      if (!isWide && onExpand) {
        h += '<button type="button" class="tv-expand-btn" data-tv-expand title="차트 크게 보기" aria-label="차트 크게 보기">⛶ 크게</button>';
      }
      h += "</div>";
      h += "</div>";
      h += '<div class="tv-guide-panel" data-tv-guide-panel' + (guideOpen ? "" : " hidden") + ">" + (guideOpen ? renderGuideHtml() : "") + "</div>";
      h += '<div class="tv-legend-inline" data-tv-legend></div>';
      h += '<div class="tv-readout-box">';
      h += '<div class="chart-readout tv-ro-main" data-tv-ro-main></div>';
      h += '<div class="tv-ro-ind mono" data-tv-ro-ind></div>';
      h += "</div>";
      h += '<div class="tv-lwc-wrap' + (dragMode === "zoom" ? " is-box-zoom" : "") + '" data-tv-canvas></div>';
      h += '<div class="tv-hint-bar muted"><span>마우스 드래그로 블록 확대 · 더블클릭 초기화 · 휠 줌</span><span data-tv-pane-tags></span></div>';
      hostEl.innerHTML = h;
    }

    function updateLegend() {
      var leg = hostEl.querySelector("[data-tv-legend]");
      if (!leg) return;
      var items = [];
      if (opts.ma) {
        items.push('<span class="tv-leg-m5">— MA5</span>');
        items.push('<span class="tv-leg-m20">— MA20</span>');
        if (hasMa60) items.push('<span class="tv-leg-m60">— MA60</span>');
      }
      if (opts.bb) items.push('<span class="tv-leg-bb">▒ BB(20,2)</span>');
      if (opts.rsi) items.push('<span class="tv-leg-rsi">— RSI(14)</span>');
      if (opts.macd) items.push('<span class="tv-leg-macd">— MACD</span>');
      if (opts.stoch) items.push('<span class="tv-leg-m5">— Stoch</span>');
      leg.innerHTML = items.join('<span class="tv-leg-sep">·</span>');
      leg.hidden = items.length === 0;

      var pt = hostEl.querySelector("[data-tv-pane-tags]");
      if (pt) {
        var subLabels = [];
        if (opts.vol) subLabels.push("거래량");
        if (opts.rsi) subLabels.push("RSI");
        if (opts.macd) subLabels.push("MACD");
        if (opts.stoch) subLabels.push("Stoch");
        pt.textContent = subLabels.length ? "하단: " + subLabels.join(" · ") : "";
      }
    }

    var activeChart = null;
    var activeRO = null;
    var activeZoomCleanup = null;

    function destroyChart() {
      if (activeZoomCleanup) {
        try { activeZoomCleanup(); } catch (e) {}
        activeZoomCleanup = null;
      }
      if (activeRO) {
        try { activeRO.disconnect(); } catch (e) {}
        activeRO = null;
      }
      if (activeChart) {
        try { activeChart.remove(); } catch (e) {}
        activeChart = null;
      }
    }

    function buildLineData(arr) {
      var out = [];
      for (var i = 0; i < series.length; i++) {
        var v = arr[i];
        if (v !== null && v !== undefined && isFinite(v)) {
          out.push({ time: series[i].tvTime, value: Number(v) });
        }
      }
      return out;
    }

    function drawLwc() {
      destroyChart();
      updateLegend();
      var canvasEl = hostEl.querySelector("[data-tv-canvas]");
      var roMain = hostEl.querySelector("[data-tv-ro-main]");
      var roInd = hostEl.querySelector("[data-tv-ro-ind]");
      if (!canvasEl) return;

      var LWC = global.LightweightCharts;
      if (!LWC || typeof LWC.createChart !== "function") {
        canvasEl.innerHTML = '<div class="chart-state">차트 라이브러리를 불러오지 못했습니다.</div>';
        return;
      }

      var theme = readTheme(isWide);
      var large = isLargeFont();
      var width = Math.max(280, Math.round(canvasEl.clientWidth || hostEl.clientWidth || (isWide ? 820 : 440)));
      var compact = width < 400;
      var subCount = (opts.vol ? 1 : 0) + (opts.rsi ? 1 : 0) + (opts.macd ? 1 : 0) + (opts.stoch ? 1 : 0);
      var mainH = isWide ? (compact ? 220 : 280) : (compact ? 185 : 210);
      var subH = isWide ? (compact ? 72 : 84) : (compact ? 66 : 72);
      var totalH = mainH + subCount * subH;

      canvasEl.innerHTML = "";
      canvasEl.style.height = totalH + "px";

      var chart = LWC.createChart(canvasEl, {
        width: width,
        height: totalH,
        layout: {
          background: { type: LWC.ColorType.Solid, color: theme.bg },
          textColor: theme.ink3,
          fontFamily: '"Pretendard", system-ui, -apple-system, sans-serif',
          fontSize: large ? (compact ? 12 : 13) : (compact ? 11 : 11.5),
          attributionLogo: true,
        },
        localization: {
          locale: isUsdCurrency() ? "en-US" : "ko-KR",
          priceFormatter: function (p) { return fmtStockPx(p); },
        },
        grid: {
          vertLines: { color: theme.grid },
          horzLines: { color: theme.grid },
        },
        crosshair: {
          mode: LWC.CrosshairMode.Normal,
          vertLine: { color: theme.ink3, width: 1, style: LWC.LineStyle.Dashed, labelBackgroundColor: theme.ink },
          horzLine: { color: theme.ink3, width: 1, style: LWC.LineStyle.Dashed, labelBackgroundColor: theme.accent },
        },
        rightPriceScale: {
          borderColor: theme.line,
          scaleMargins: { top: 0.08, bottom: 0.06 },
        },
        timeScale: {
          borderColor: theme.line,
          timeVisible: isIntraday,
          secondsVisible: false,
          rightOffset: 2,
          fixLeftEdge: true,
          fixRightEdge: true,
        },
        handleScroll: {
          mouseWheel: true,
          pressedMouseMove: dragMode === "pan",
          horzTouchDrag: dragMode === "pan",
          vertTouchDrag: false,
        },
        handleScale: {
          axisPressedMouseMove: true,
          mouseWheel: true,
          pinch: true,
        },
      });
      activeChart = chart;

      // ── Pane 0: Candlesticks + Overlays ──
      var lastPxVal = series.length ? Math.abs(Number(series[series.length - 1].c || 0)) : 0;
      var usdMinMove = (lastPxVal > 0 && lastPxVal < 1) ? 0.0001 : 0.01;
      var candleSeries = chart.addSeries(LWC.CandlestickSeries, {
        upColor: theme.up,
        downColor: theme.down,
        borderUpColor: theme.up,
        borderDownColor: theme.down,
        wickUpColor: theme.up,
        wickDownColor: theme.down,
        priceLineColor: theme.accent,
        priceFormat: { type: "custom", minMove: isUsdCurrency() ? usdMinMove : 1, formatter: function (p) { return fmtStockPx(p); } },
      }, 0);
      candleSeries.setData(series.map(function (b) {
        return { time: b.tvTime, open: b.o, high: b.h, low: b.l, close: b.c };
      }));

      if (opts.ma) {
        var d5 = buildLineData(ind.ma5);
        var d20 = buildLineData(ind.ma20);
        if (d5.length > 1) {
          var s5 = chart.addSeries(LWC.LineSeries, { color: theme.accent, lineWidth: 1.5, priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false }, 0);
          s5.setData(d5);
        }
        if (d20.length > 1) {
          var s20 = chart.addSeries(LWC.LineSeries, { color: theme.gold, lineWidth: 1.8, priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false }, 0);
          s20.setData(d20);
        }
        if (hasMa60) {
          var d60 = buildLineData(ind.ma60);
          if (d60.length > 1) {
            var s60 = chart.addSeries(LWC.LineSeries, { color: theme.purple, lineWidth: 1.5, priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false }, 0);
            s60.setData(d60);
          }
        }
      }

      if (opts.bb) {
        var bUp = buildLineData(ind.bb.upper);
        var bMid = buildLineData(ind.bb.mid);
        var bLo = buildLineData(ind.bb.lower);
        if (bUp.length > 1) {
          var bbCol = rgba(theme.accent, 0.72);
          chart.addSeries(LWC.LineSeries, { color: bbCol, lineWidth: 1.2, priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false }, 0).setData(bUp);
          chart.addSeries(LWC.LineSeries, { color: rgba(theme.accent, 0.45), lineWidth: 1, lineStyle: LWC.LineStyle.Dashed, priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false }, 0).setData(bMid);
          chart.addSeries(LWC.LineSeries, { color: bbCol, lineWidth: 1.2, priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false }, 0).setData(bLo);
        }
      }

      if (opts.sr) {
        var visStart = opts.range === "20" ? Math.max(0, series.length - 20) : (opts.range === "40" ? Math.max(0, series.length - 40) : 0);
        var srHi = -Infinity, srLo = Infinity;
        for (var si = visStart; si < series.length; si++) {
          if (series[si].h > srHi) srHi = series[si].h;
          if (series[si].l < srLo) srLo = series[si].l;
        }
        if (isFinite(srHi) && isFinite(srLo)) {
          if (Math.abs(srHi - srLo) < 1e-6) {
            candleSeries.createPriceLine({ price: srHi, color: theme.ink3, lineWidth: 1, lineStyle: LWC.LineStyle.Dashed, axisLabelVisible: true, title: "보합" });
          } else {
            candleSeries.createPriceLine({ price: srHi, color: theme.up, lineWidth: 1, lineStyle: LWC.LineStyle.Dashed, axisLabelVisible: true, title: "고점" });
            candleSeries.createPriceLine({ price: (srHi + srLo) / 2, color: theme.ink3, lineWidth: 1, lineStyle: LWC.LineStyle.Dotted, axisLabelVisible: false, title: "중심" });
            candleSeries.createPriceLine({ price: srLo, color: theme.down, lineWidth: 1, lineStyle: LWC.LineStyle.Dashed, axisLabelVisible: true, title: "저점" });
          }
        }
      }

      // ── Sub-Panes (Native TradingView v5 Multi-Pane!) ──
      var paneIdx = 0;

      if (opts.vol) {
        paneIdx += 1;
        var volSeries = chart.addSeries(LWC.HistogramSeries, {
          priceFormat: { type: "custom", formatter: function (v) { return fmtVol(v); } },
          priceLineVisible: false,
          lastValueVisible: false,
        }, paneIdx);
        volSeries.setData(series.map(function (b, i) {
          var avgV = ind.volMa20[i];
          var strong = avgV && b.v >= avgV * 1.8;
          return {
            time: b.tvTime,
            value: b.v,
            color: rgba(b.c >= b.o ? theme.up : theme.down, strong ? 0.85 : 0.45),
          };
        }));
        var vMaData = buildLineData(ind.volMa20);
        if (vMaData.length > 1) {
          chart.addSeries(LWC.LineSeries, {
            color: theme.gold,
            lineWidth: 1.5,
            priceLineVisible: false,
            lastValueVisible: false,
            crosshairMarkerVisible: false,
            priceFormat: { type: "custom", formatter: function (v) { return fmtVol(v); } },
          }, paneIdx).setData(vMaData);
        }
      }

      if (opts.rsi) {
        paneIdx += 1;
        var rsiSeries = chart.addSeries(LWC.LineSeries, {
          color: theme.purple,
          lineWidth: 2,
          priceLineVisible: false,
          lastValueVisible: true,
          priceFormat: { type: "custom", minMove: 0.1, formatter: function (v) { return fmtDec(v, 1); } },
          autoscaleInfoProvider: function () { return { priceRange: { minValue: 15, maxValue: 85 } }; },
        }, paneIdx);
        var rData = buildLineData(ind.rsi);
        if (rData.length) rsiSeries.setData(rData);
        rsiSeries.createPriceLine({ price: 70, color: rgba(theme.up, 0.7), lineWidth: 1, lineStyle: LWC.LineStyle.Dashed, axisLabelVisible: true, title: "" });
        rsiSeries.createPriceLine({ price: 50, color: theme.line, lineWidth: 1, lineStyle: LWC.LineStyle.Dotted, axisLabelVisible: false, title: "" });
        rsiSeries.createPriceLine({ price: 30, color: rgba(theme.down, 0.7), lineWidth: 1, lineStyle: LWC.LineStyle.Dashed, axisLabelVisible: true, title: "" });
      }

      if (opts.macd) {
        paneIdx += 1;
        var histSeries = chart.addSeries(LWC.HistogramSeries, {
          priceLineVisible: false,
          lastValueVisible: false,
          priceFormat: { type: "custom", formatter: function (v) { return fmtMacd(v); } },
        }, paneIdx);
        var hData = [];
        for (var hi = 0; hi < series.length; hi++) {
          var hv = ind.macd.hist[hi];
          if (hv !== null && isFinite(hv)) {
            hData.push({ time: series[hi].tvTime, value: hv, color: rgba(hv >= 0 ? theme.up : theme.down, 0.55) });
          }
        }
        if (hData.length) histSeries.setData(hData);
        var mSeries = chart.addSeries(LWC.LineSeries, {
          color: theme.accent,
          lineWidth: 1.8,
          priceLineVisible: false,
          lastValueVisible: true,
          priceFormat: { type: "custom", formatter: function (v) { return fmtMacd(v); } },
        }, paneIdx);
        var mData = buildLineData(ind.macd.macd);
        if (mData.length) mSeries.setData(mData);
        var sData = buildLineData(ind.macd.signal);
        if (sData.length) {
          chart.addSeries(LWC.LineSeries, {
            color: theme.gold,
            lineWidth: 1.5,
            priceLineVisible: false,
            lastValueVisible: false,
            crosshairMarkerVisible: false,
            priceFormat: { type: "custom", formatter: function (v) { return fmtMacd(v); } },
          }, paneIdx).setData(sData);
        }
        mSeries.createPriceLine({ price: 0, color: theme.line, lineWidth: 1, lineStyle: LWC.LineStyle.Dashed, axisLabelVisible: false, title: "" });
      }

      if (opts.stoch) {
        paneIdx += 1;
        var kSeries = chart.addSeries(LWC.LineSeries, {
          color: theme.accent,
          lineWidth: 1.8,
          priceLineVisible: false,
          lastValueVisible: true,
          priceFormat: { type: "custom", minMove: 0.1, formatter: function (v) { return fmtDec(v, 1); } },
          autoscaleInfoProvider: function () { return { priceRange: { minValue: 0, maxValue: 100 } }; },
        }, paneIdx);
        var kData = buildLineData(ind.stoch.k);
        var dData = buildLineData(ind.stoch.d);
        if (kData.length) kSeries.setData(kData);
        if (dData.length) {
          chart.addSeries(LWC.LineSeries, {
            color: theme.up,
            lineWidth: 1.5,
            lineStyle: LWC.LineStyle.Dashed,
            priceLineVisible: false,
            lastValueVisible: false,
            crosshairMarkerVisible: false,
            priceFormat: { type: "custom", minMove: 0.1, formatter: function (v) { return fmtDec(v, 1); } },
          }, paneIdx).setData(dData);
        }
        kSeries.createPriceLine({ price: 80, color: rgba(theme.up, 0.65), lineWidth: 1, lineStyle: LWC.LineStyle.Dashed, axisLabelVisible: true, title: "" });
        kSeries.createPriceLine({ price: 20, color: rgba(theme.down, 0.65), lineWidth: 1, lineStyle: LWC.LineStyle.Dashed, axisLabelVisible: true, title: "" });
      }

      // Pane height ratios (Candlesticks dominate cleanly!)
      try {
        var panes = chart.panes();
        if (panes && panes.length > 1) {
          panes[0].setStretchFactor(isWide ? 3.2 : 2.8);
          for (var pi = 1; pi < panes.length; pi++) {
            panes[pi].setStretchFactor(1.0);
          }
        }
      } catch (e) {}

      // Visible bar range (20봉 / 40봉 / 전체)
      if (opts.range === "20" && series.length > 20) {
        chart.timeScale().setVisibleLogicalRange({ from: series.length - 20.5, to: series.length - 0.5 });
      } else if (opts.range === "40" && series.length > 40) {
        chart.timeScale().setVisibleLogicalRange({ from: series.length - 40.5, to: series.length - 0.5 });
      } else {
        chart.timeScale().fitContent();
      }

      // Live synchronized crosshair readout
      function showBar(idx) {
        var ro = formatReadout(series, ind, idx, opts, hasMa60);
        if (roMain) roMain.textContent = ro.ohlc;
        if (roInd) roInd.textContent = ro.ind;
      }
      showBar(series.length - 1);

      chart.subscribeCrosshairMove(function (param) {
        if (!param || !param.time) {
          showBar(series.length - 1);
          return;
        }
        var key = timeKey(param.time);
        var idx = timeToIdx[key];
        if (idx !== undefined) showBar(idx);
      });

      // Responsive container resize
      if (typeof ResizeObserver === "function") {
        activeRO = new ResizeObserver(function (entries) {
          if (!activeChart || !entries || !entries.length) return;
          var nw = Math.round(entries[0].contentRect.width);
          if (nw >= 240) {
            try { activeChart.applyOptions({ width: nw }); } catch (e) {}
          }
        });
        activeRO.observe(canvasEl);
      }

      // 드래그 블록 구간 확대 연결
      canvasEl.classList.toggle("is-box-zoom", dragMode === "zoom");
      activeZoomCleanup = attachBoxZoom(canvasEl, chart, series, {
        isBoxMode: function () { return dragMode === "zoom"; },
        allowTouchBox: true,
        onZoom: function () {
          hostEl.querySelectorAll("[data-tv-rng]").forEach(function (b) {
            b.classList.remove("active");
            b.setAttribute("aria-pressed", "false");
          });
        },
        onReset: function () {
          opts.range = "all";
          hostEl.querySelectorAll("[data-tv-rng]").forEach(function (b) {
            var on = b.getAttribute("data-tv-rng") === "all";
            b.classList.toggle("active", on);
            b.setAttribute("aria-pressed", on ? "true" : "false");
          });
          savePrefs(opts);
          if (onOptsChange) onOptsChange(Object.assign({}, opts));
        },
      });
    }

    buildShell();
    drawLwc();

    function onEnvChange() {
      if (!document.body.contains(hostEl)) {
        if (typeof hostEl._tvCleanup === "function") hostEl._tvCleanup();
        return;
      }
      drawLwc();
    }
    window.addEventListener("krx:fontchange", onEnvChange);
    window.addEventListener("krx:themechange", onEnvChange);
    hostEl._tvCleanup = function () {
      destroyChart();
      window.removeEventListener("krx:fontchange", onEnvChange);
      window.removeEventListener("krx:themechange", onEnvChange);
    };

    hostEl.onclick = function (ev) {
      var guideBtn = ev.target.closest("[data-tv-guide]");
      if (guideBtn) {
        guideOpen = !guideOpen;
        updateGuidePanel();
        return;
      }
      var guideToggle = ev.target.closest("[data-tv-guide-toggle]");
      if (guideToggle) {
        var gkey = guideToggle.getAttribute("data-tv-guide-toggle");
        if (gkey && opts.hasOwnProperty(gkey)) {
          opts[gkey] = !opts[gkey];
          var chipMatch = hostEl.querySelector('[data-tv-ind="' + gkey + '"]');
          if (chipMatch) {
            chipMatch.classList.toggle("active", opts[gkey]);
            chipMatch.setAttribute("aria-pressed", opts[gkey] ? "true" : "false");
          }
          savePrefs(opts);
          drawLwc();
          updateGuidePanel();
          if (onOptsChange) onOptsChange(Object.assign({}, opts));
        }
        return;
      }
      var indBtn = ev.target.closest("[data-tv-ind]");
      if (indBtn) {
        var key = indBtn.getAttribute("data-tv-ind");
        opts[key] = !opts[key];
        indBtn.classList.toggle("active", opts[key]);
        indBtn.setAttribute("aria-pressed", opts[key] ? "true" : "false");
        savePrefs(opts);
        drawLwc();
        if (guideOpen) updateGuidePanel();
        if (onOptsChange) onOptsChange(Object.assign({}, opts));
        return;
      }
      var modeBtn = ev.target.closest("[data-tv-dragmode]");
      if (modeBtn) {
        dragMode = dragMode === "zoom" ? "pan" : "zoom";
        var isZoom = dragMode === "zoom";
        modeBtn.classList.toggle("active", isZoom);
        modeBtn.setAttribute("aria-pressed", isZoom ? "true" : "false");
        modeBtn.textContent = isZoom ? "🔍 블록확대" : "✋ 이동";
        var cEl = hostEl.querySelector("[data-tv-canvas]");
        if (cEl) cEl.classList.toggle("is-box-zoom", isZoom);
        if (activeChart) {
          try {
            activeChart.applyOptions({
              handleScroll: {
                mouseWheel: true,
                pressedMouseMove: !isZoom,
                horzTouchDrag: !isZoom,
                vertTouchDrag: false,
              },
            });
          } catch (e) {}
        }
        return;
      }
      var rngBtn = ev.target.closest("[data-tv-rng]");
      if (rngBtn) {
        var rkey = rngBtn.getAttribute("data-tv-rng");
        opts.range = rkey;
        hostEl.querySelectorAll("[data-tv-rng]").forEach(function (b) {
          var on = b === rngBtn;
          b.classList.toggle("active", on);
          b.setAttribute("aria-pressed", on ? "true" : "false");
        });
        savePrefs(opts);
        drawLwc();
        if (guideOpen) updateGuidePanel();
        if (onOptsChange) onOptsChange(Object.assign({}, opts));
        return;
      }
      var expBtn = ev.target.closest("[data-tv-expand]");
      if (expBtn && onExpand) {
        onExpand(rawSeries, Object.assign({}, opts), tfLabel, stockTitle, function (syncedOpts, freshSeries, freshDisc) {
          opts = Object.assign({}, syncedOpts);
          if (freshSeries && freshSeries.length >= 3) {
            rawSeries = freshSeries;
            norm = normalizeSeries(rawSeries);
            series = norm.series;
            isIntraday = norm.isIntraday;
            var nextForceDisc = (typeof freshDisc === "boolean") ? freshDisc : hasPriceDiscontinuity(series);
            ind = computeAllIndicators(series, nextForceDisc);
            isDiscontinuity = Boolean(ind.discontinuity);
            hasMa60 = countValid(ind.ma60) > 1;
            timeToIdx = {};
            for (var ti2 = 0; ti2 < series.length; ti2++) timeToIdx[timeKey(series[ti2].tvTime)] = ti2;
          }
          buildShell();
          drawLwc();
        }, expBtn, onRefresh, isDiscontinuity);
      }
    };
  }

  // ── 홈 국내 지수(KOSPI/KOSDAQ) 60거래일 인터랙티브 트레이딩뷰 미니 차트 ──
  function mountIndexMini(wrapEl, rawBars) {
    if (!wrapEl || !rawBars || rawBars.length < 3) return;
    if (typeof wrapEl._tvMiniCleanup === "function") {
      wrapEl._tvMiniCleanup();
      wrapEl._tvMiniCleanup = null;
    }
    var canvasEl = wrapEl.querySelector("[data-idx-canvas]");
    var roEl = wrapEl.querySelector("[data-idx-ro]");
    var LWC = global.LightweightCharts;
    if (!canvasEl || !LWC || typeof LWC.createChart !== "function") return;

    var norm = normalizeSeries(rawBars);
    var series = norm.series;
    if (series.length < 3) return;
    var closes = series.map(function (b) { return b.c; });
    var ma20 = calcSMA(closes, 20);
    var timeToIdx = {};
    for (var i = 0; i < series.length; i++) timeToIdx[timeKey(series[i].tvTime)] = i;

    var chart = null;
    var ro = null;
    var zoomCleanup = null;

    function destroy() {
      if (zoomCleanup) { try { zoomCleanup(); } catch (e) {} zoomCleanup = null; }
      if (ro) { try { ro.disconnect(); } catch (e) {} ro = null; }
      if (chart) { try { chart.remove(); } catch (e) {} chart = null; }
    }

    function draw() {
      destroy();
      var theme = readTheme(false);
      var large = isLargeFont();
      var w = Math.max(240, Math.round(canvasEl.clientWidth || wrapEl.clientWidth || 320));
      var h = large ? 150 : 132;
      canvasEl.innerHTML = "";
      canvasEl.style.height = h + "px";

      chart = LWC.createChart(canvasEl, {
        width: w,
        height: h,
        layout: {
          background: { type: LWC.ColorType.Solid, color: theme.bg },
          textColor: theme.ink3,
          fontFamily: '"Pretendard", system-ui, -apple-system, sans-serif',
          fontSize: large ? 11.5 : 10.5,
          attributionLogo: false,
        },
        localization: {
          locale: "ko-KR",
          priceFormatter: function (p) { return fmtPrice(p, true); },
        },
        grid: {
          vertLines: { visible: false },
          horzLines: { color: theme.grid },
        },
        crosshair: {
          mode: LWC.CrosshairMode.Normal,
          vertLine: { color: theme.ink3, width: 1, style: LWC.LineStyle.Dashed, labelVisible: false },
          horzLine: { color: theme.ink3, width: 1, style: LWC.LineStyle.Dashed, labelBackgroundColor: theme.accent },
        },
        rightPriceScale: {
          borderColor: theme.line,
          scaleMargins: { top: 0.1, bottom: 0.08 },
        },
        timeScale: {
          borderColor: theme.line,
          rightOffset: 1,
          fixLeftEdge: true,
          fixRightEdge: true,
        },
        handleScroll: { mouseWheel: false, pressedMouseMove: false, horzTouchDrag: true, vertTouchDrag: false },
        handleScale: { mouseWheel: false, pinch: true, axisPressedMouseMove: false },
      });

      var cs = chart.addSeries(LWC.CandlestickSeries, {
        upColor: theme.up,
        downColor: theme.down,
        borderUpColor: theme.up,
        borderDownColor: theme.down,
        wickUpColor: theme.up,
        wickDownColor: theme.down,
        priceFormat: { type: "custom", minMove: 0.01, formatter: function (p) { return fmtPrice(p, true); } },
      });
      cs.setData(series.map(function (b) {
        return { time: b.tvTime, open: b.o, high: b.h, low: b.l, close: b.c };
      }));

      var m20Data = [];
      for (var j = 0; j < series.length; j++) {
        if (ma20[j] !== null) m20Data.push({ time: series[j].tvTime, value: ma20[j] });
      }
      if (m20Data.length > 1) {
        chart.addSeries(LWC.LineSeries, {
          color: theme.gold,
          lineWidth: 1.5,
          priceLineVisible: false,
          lastValueVisible: false,
          crosshairMarkerVisible: false,
        }).setData(m20Data);
      }

      chart.timeScale().fitContent();

      function showIdx(idx) {
        if (!roEl) return;
        var b = series[idx];
        if (!b) return;
        var prev = idx > 0 ? series[idx - 1].c : b.o;
        var pct = prev ? ((b.c - prev) / prev) * 100 : 0;
        var sign = pct > 0 ? "+" : "";
        roEl.textContent = b.d.slice(5) + " · " + fmtPrice(b.c, true) + " (" + sign + pct.toFixed(2) + "%)";
      }
      showIdx(series.length - 1);

      chart.subscribeCrosshairMove(function (param) {
        if (!param || !param.time) { showIdx(series.length - 1); return; }
        var ix = timeToIdx[timeKey(param.time)];
        if (ix !== undefined) showIdx(ix);
      });

      if (typeof ResizeObserver === "function") {
        ro = new ResizeObserver(function (entries) {
          if (!chart || !entries || !entries.length) return;
          var nw = Math.round(entries[0].contentRect.width);
          if (nw >= 220) { try { chart.applyOptions({ width: nw }); } catch (e) {} }
        });
        ro.observe(canvasEl);
      }

      canvasEl.classList.add("is-box-zoom");
      zoomCleanup = attachBoxZoom(canvasEl, chart, series, {
        isBoxMode: function () { return true; },
        allowTouchBox: false,
      });
    }

    draw();
    function onEnv() {
      if (!document.body.contains(wrapEl)) {
        if (typeof wrapEl._tvMiniCleanup === "function") wrapEl._tvMiniCleanup();
        return;
      }
      draw();
    }
    window.addEventListener("krx:themechange", onEnv);
    window.addEventListener("krx:fontchange", onEnv);
    wrapEl._tvMiniCleanup = function () {
      destroy();
      window.removeEventListener("krx:themechange", onEnv);
      window.removeEventListener("krx:fontchange", onEnv);
    };
  }

  // ── 크게 보기 모달 (Escape 격리 · 포커스 트랩 · 옵션 역동기화 · 실시간 갱신) ──
  function openExpandModal(rawSeries, opts, tfLabel, stockTitle, onSyncBack, triggerEl, onRefresh, initialDiscontinuity) {
    if (typeof _activeModalCleanup === "function") {
      _activeModalCleanup();
      _activeModalCleanup = null;
    }
    var prevFocus = triggerEl || document.activeElement;
    var modal = document.createElement("div");
    modal.id = "tv-modal";
    modal.className = "tv-modal";
    modal.setAttribute("role", "dialog");
    modal.setAttribute("aria-modal", "true");
    modal.setAttribute("aria-label", (stockTitle || "종목") + " 기술적 차트 크게 보기");
    var refreshBtnHtml = typeof onRefresh === "function"
      ? '<button type="button" class="icon-btn drawer-refresh-btn" data-tv-refresh title="최신 시세·차트 갱신" aria-label="차트 갱신">' +
          '<svg class="ic" aria-hidden="true"><use href="#i-refresh"></use></svg>' +
          '<span class="dr-ref-label">갱신</span>' +
        '</button>'
      : "";
    modal.innerHTML =
      '<div class="tv-modal-veil" data-tv-close></div>' +
      '<div class="tv-modal-box">' +
        '<div class="tv-modal-head">' +
          '<div class="tv-modal-title"><strong>' + esc(stockTitle || "기술적 분석 차트") + '</strong> <span class="muted mono tv-modal-sub">' + esc(tfLabel) + ' · TradingView 멀티패널</span></div>' +
          '<div class="tv-modal-actions">' +
            refreshBtnHtml +
            '<button type="button" class="icon-btn" data-tv-close aria-label="닫기">✕ 닫기</button>' +
          '</div>' +
        '</div>' +
        '<div class="tv-modal-body" id="tv-modal-mount"></div>' +
      '</div>';
    document.body.appendChild(modal);

    var latestOpts = Object.assign({}, opts);
    var latestSeries = rawSeries;
    var latestDiscontinuity = Boolean(initialDiscontinuity || hasPriceDiscontinuity(rawSeries));
    var mountEl = document.getElementById("tv-modal-mount");

    function getFocusables() {
      return Array.prototype.slice.call(
        modal.querySelectorAll('a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])')
      ).filter(function (el) { return el.offsetParent !== null; });
    }

    function close() {
      if (mountEl && typeof mountEl._tvCleanup === "function") mountEl._tvCleanup();
      modal.remove();
      document.removeEventListener("keydown", onKeydown, true);
      _activeModalCleanup = null;
      if (typeof onSyncBack === "function") onSyncBack(latestOpts, latestSeries, latestDiscontinuity);
      // Codex 6.3 R5 P2-3: Recover focus to the re-rendered drawer expand button if parent drawer refreshed while modal was open
      var targetFocus = (prevFocus && typeof prevFocus.focus === "function" && document.body.contains(prevFocus))
        ? prevFocus
        : (document.querySelector("#drawer-chart-svg [data-tv-expand]") || document.getElementById("drawer-close"));
      if (targetFocus && typeof targetFocus.focus === "function") {
        try { targetFocus.focus(); } catch (e) {}
      }
    }

    function onKeydown(e) {
      if (e.key === "Escape") {
        e.preventDefault();
        e.stopPropagation();
        close();
        return;
      }
      if (e.key === "Tab") {
        var nodes = getFocusables();
        if (!nodes.length) return;
        var first = nodes[0];
        var last = nodes[nodes.length - 1];
        if (e.shiftKey) {
          if (document.activeElement === first || !modal.contains(document.activeElement)) {
            e.preventDefault();
            last.focus();
          }
        } else if (document.activeElement === last || !modal.contains(document.activeElement)) {
          e.preventDefault();
          first.focus();
        }
      }
    }

    _activeModalCleanup = function () {
      if (mountEl && typeof mountEl._tvCleanup === "function") mountEl._tvCleanup();
      modal.remove();
      document.removeEventListener("keydown", onKeydown, true);
    };

    document.addEventListener("keydown", onKeydown, true);
    modal.addEventListener("click", function (e) {
      if (e.target.closest("[data-tv-close]")) {
        close();
        return;
      }
      var mRef = e.target.closest("[data-tv-refresh]");
      if (mRef && typeof onRefresh === "function") {
        var mLbl = mRef.querySelector(".dr-ref-label");
        mRef.disabled = true;
        mRef.classList.add("is-spinning");
        if (mLbl) mLbl.textContent = "갱신 중";
        var updatedOk = false;
        Promise.resolve(onRefresh(function (freshBars, freshMeta) {
          if (!document.body.contains(modal) || !freshBars || freshBars.length < 3) return;
          updatedOk = true;
          latestSeries = freshBars;
          latestDiscontinuity = (freshMeta && typeof freshMeta.discontinuity === "boolean")
            ? freshMeta.discontinuity
            : hasPriceDiscontinuity(freshBars);
          mount(mountEl, latestSeries, {
            opts: latestOpts,
            tfLabel: tfLabel,
            isWide: true,
            discontinuity: latestDiscontinuity,
            onOptsChange: function (next) { latestOpts = next; },
          });
        })).then(function (retBars) {
          if (!updatedOk && Array.isArray(retBars) && retBars.length >= 3) {
            updatedOk = true;
          }
        }).catch(function () {
          updatedOk = false;
        }).finally(function () {
          if (!document.body.contains(modal)) return;
          mRef.classList.remove("is-spinning");
          // Codex 6.3 R5 P1-D: Show honest failure status on 503/network error instead of fake "✓ 갱신"
          if (mLbl) mLbl.textContent = updatedOk ? "✓ 갱신" : "실패";
          setTimeout(function () {
            if (!document.body.contains(modal)) return;
            mRef.disabled = false;
            var l2 = mRef.querySelector(".dr-ref-label");
            if (l2) l2.textContent = "갱신";
          }, 1800);
        });
      }
    });

    mount(mountEl, rawSeries, {
      opts: latestOpts,
      tfLabel: tfLabel,
      isWide: true,
      discontinuity: latestDiscontinuity,
      onOptsChange: function (next) { latestOpts = next; },
    });

    var closeBtn = modal.querySelector('[data-tv-close][aria-label="닫기"]');
    if (closeBtn) {
      try { closeBtn.focus(); } catch (e) {}
    }
  }

  global.KrxTvChart = {
    mount: mount,
    mountIndexMini: mountIndexMini,
    openExpandModal: openExpandModal,
    loadPrefs: loadPrefs,
    computeAllIndicators: computeAllIndicators,
    describeIndicatorNow: describeIndicatorNow,
    hasPriceDiscontinuity: hasPriceDiscontinuity,
  };
})(window);
