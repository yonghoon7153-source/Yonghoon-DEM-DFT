/* tv_chart.js — 트레이딩뷰 레퍼런스 동기화 멀티패널 기술적 차트 엔진 (외부 CDN 없음 · strict CSP 준수).
 *
 * 지원 오버레이(가격 차트 위):
 *   - 이평선 (MA5 / MA20 / MA60 — MA60은 2봉 이상 유효할 때만 표시·범례 노출)
 *   - 볼린저밴드 (BB 20, 2σ + 반투명 채널, 0원 하한·클립패스 보호)
 *   - 지지·저항 (구간 고점 / 중심 / 저점, 보합 종목 라벨 겹침 방지)
 * 지원 동기화 보조지표 패널(같은 십자선·X축 공유):
 *   - 거래량 (Volume + 20일 평균선, 0거래량·급증 스파이크 클립 보호)
 *   - RSI (14, Wilder 평활 · 보합 시 50.0, 70/30 밴드)
 *   - MACD (12, 26, 9 — MACD선 · 시그널선 · 히스토그램 H, 소형주 소수점·-0 보정)
 *   - 스토캐스틱 Slow (14, 3, 3 — %K · %D · 80/20 밴드)
 * 반응형 & 접근성:
 *   - 컨테이너 실제 폭(clientWidth) 기준 반응형 viewBox + 큰글자 모드(krx:fontchange) 자동 재렌더
 *   - 다크/라이트 WCAG AA+ 대비(var(--on-accent), var(--chart-purple))
 *   - 마우스 이탈 시 최신 봉 자동 복귀 · 터치 포인터 캡처 · 모달 포커스 트랩/Escape/옵션 동기화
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

  var _clipSeq = 0;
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
    if (r === 0) r = 0; // normalize -0
    return r.toLocaleString("ko-KR");
  }

  function fmtDec(n, dec) {
    if (n === null || n === undefined || !isFinite(n)) return "—";
    var d = dec === undefined ? 1 : dec;
    var v = Number(n);
    if (Math.abs(v) < Math.pow(10, -d) * 0.5) v = 0; // normalize -0.0
    return v.toFixed(d);
  }

  function fmtMacd(n) {
    if (n === null || n === undefined || !isFinite(n)) return "—";
    var v = Number(n);
    var dec = Math.abs(v) < 10 ? 1 : 0;
    return fmtDec(v, dec);
  }

  function fmtVol(n) {
    if (n === null || n === undefined || !isFinite(n)) return "—";
    var v = Number(n);
    if (v <= 0) return "0";
    if (v >= 1e8) return (v / 1e8).toFixed(1) + "억";
    if (v >= 1e4) return (v / 1e4).toFixed(1) + "만";
    return Math.round(v).toLocaleString("ko-KR");
  }

  // ── 기술적 지표 계산기 (전체 봉 기준 계산 후 표시 범위만 슬라이스) ──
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
      lower[i] = Math.max(0, m - mult * sd); // 주가 하한 0원 보정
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

  function computeAllIndicators(series) {
    var closes = series.map(function (b) { return Number(b.c); });
    var highs = series.map(function (b) { return Number(b.h); });
    var lows = series.map(function (b) { return Number(b.l); });
    var vols = series.map(function (b) { return Number(b.v || 0); });

    var sma5 = calcSMA(closes, 5);
    var sma20 = calcSMA(closes, 20);
    var sma60 = calcSMA(closes, 60);
    var ma5 = series.map(function (b, i) { return (b.m5 !== undefined && b.m5 !== null) ? Number(b.m5) : sma5[i]; });
    var ma20 = series.map(function (b, i) { return (b.m20 !== undefined && b.m20 !== null) ? Number(b.m20) : sma20[i]; });
    var ma60 = series.map(function (b, i) { return (b.m60 !== undefined && b.m60 !== null) ? Number(b.m60) : sma60[i]; });

    return {
      ma5: ma5,
      ma20: ma20,
      ma60: ma60,
      bb: calcBB(closes, 20, 2),
      volMa20: calcSMA(vols, 20),
      rsi: calcRSI(closes, 14),
      macd: calcMACD(closes),
      stoch: calcStoch(highs, lows, closes, 14, 3, 3),
    };
  }

  function polyPoints(arr, startIdx, endIdx, xOf, yOf) {
    var pts = [];
    for (var i = startIdx; i <= endIdx; i++) {
      var v = arr[i];
      if (v !== null && v !== undefined && isFinite(v)) {
        pts.push(xOf(i - startIdx).toFixed(1) + "," + yOf(v).toFixed(1));
      }
    }
    return pts;
  }

  function countValid(arr, startIdx, endIdx) {
    var c = 0;
    for (var i = startIdx; i <= endIdx; i++) {
      if (arr[i] !== null && arr[i] !== undefined && isFinite(arr[i])) c += 1;
    }
    return c;
  }

  function renderMultiPaneSvg(fullSeries, ind, opts, tfLabel, containerW, isWide) {
    if (!fullSeries || fullSeries.length < 3) {
      return { html: '<div class="chart-state">선택한 주기의 차트 데이터가 부족합니다.</div>', meta: null, hasMa60: false };
    }

    var total = fullSeries.length;
    var visCount = total;
    if (opts.range === "20" && total > 20) visCount = 20;
    else if (opts.range === "40" && total > 40) visCount = 40;
    var startIdx = total - visCount;
    var endIdx = total - 1;
    var vis = fullSeries.slice(startIdx);

    // 컨테이너 실제 CSS 폭 기반 반응형 viewBox (모바일 크게보기 축소 버그 완전 해결!)
    var large = isLargeFont();
    var rawW = (containerW && containerW >= 240) ? containerW : (isWide ? 780 : 460);
    var W = Math.max(310, Math.min(isWide ? 860 : 540, Math.round(rawW)));
    var compact = W < 400;
    var fsAxis = large ? (compact ? 11.5 : 12) : (compact ? 10 : 10.5);
    var fsLbl = large ? (compact ? 11 : 11.5) : (compact ? 9.5 : 10);
    var padL = 6;
    var padR = large ? (compact ? 72 : 82) : (compact ? 64 : 74);
    var padT = 12;
    var padB = large ? 25 : 22;

    var priceH = isWide ? (compact ? 210 : 250) : (compact ? 164 : 178);
    var gapH = large ? 14 : 12;
    var volH = opts.vol ? (isWide ? 64 : (compact ? 52 : 50)) : 0;
    var rsiH = opts.rsi ? (isWide ? 78 : (compact ? 68 : 66)) : 0;
    var macdH = opts.macd ? (isWide ? 78 : (compact ? 68 : 66)) : 0;
    var stochH = opts.stoch ? (isWide ? 78 : (compact ? 68 : 66)) : 0;

    var curY = padT;
    var priceY0 = curY;
    var priceY1 = priceY0 + priceH;
    curY = priceY1;

    var panes = {};
    if (opts.vol) { curY += gapH; panes.vol = { y0: curY, y1: curY + volH, h: volH }; curY += volH; }
    if (opts.rsi) { curY += gapH; panes.rsi = { y0: curY, y1: curY + rsiH, h: rsiH }; curY += rsiH; }
    if (opts.macd) { curY += gapH; panes.macd = { y0: curY, y1: curY + macdH, h: macdH }; curY += macdH; }
    if (opts.stoch) { curY += gapH; panes.stoch = { y0: curY, y1: curY + stochH, h: stochH }; curY += stochH; }
    var H = curY + padB;

    var hasMa60 = countValid(ind.ma60, startIdx, endIdx) > 1;

    // Price & Volume domains (include BB, MA5/20/60, and volMa20 so lines NEVER escape their pane!)
    var lo = Infinity, hi = -Infinity;
    var maxBarV = 0, maxV = 0;
    var hiBarPrice = -Infinity, loBarPrice = Infinity;
    for (var i = startIdx; i <= endIdx; i++) {
      var b = fullSeries[i];
      var bl = Number(b.l), bh = Number(b.h), bv = Number(b.v || 0);
      if (bl < lo) lo = bl;
      if (bh > hi) hi = bh;
      if (bh > hiBarPrice) hiBarPrice = bh;
      if (bl < loBarPrice) loBarPrice = bl;
      if (bv > maxBarV) maxBarV = bv;
      if (bv > maxV) maxV = bv;
      if (opts.vol && ind.volMa20[i] !== null && ind.volMa20[i] > maxV) {
        maxV = ind.volMa20[i];
      }
      if (opts.bb) {
        if (ind.bb.upper[i] !== null && ind.bb.upper[i] > hi) hi = ind.bb.upper[i];
        if (ind.bb.lower[i] !== null && ind.bb.lower[i] < lo) lo = ind.bb.lower[i];
      }
      if (opts.ma) {
        if (ind.ma5[i] !== null) { hi = Math.max(hi, ind.ma5[i]); lo = Math.min(lo, ind.ma5[i]); }
        if (ind.ma20[i] !== null) { hi = Math.max(hi, ind.ma20[i]); lo = Math.min(lo, ind.ma20[i]); }
        if (hasMa60 && ind.ma60[i] !== null) { hi = Math.max(hi, ind.ma60[i]); lo = Math.min(lo, ind.ma60[i]); }
      }
    }
    if (!isFinite(lo) || !isFinite(hi)) {
      return { html: '<div class="chart-state">유효한 시세 데이터가 없습니다.</div>', meta: null, hasMa60: false };
    }
    var isFlatPrice = Math.abs(hiBarPrice - loBarPrice) < 1e-6;
    if (hi <= lo) {
      var padFlat = Math.max(1, Math.round(hi * 0.02));
      hi += padFlat;
      lo = Math.max(0, lo - padFlat);
    } else {
      var spanP = hi - lo;
      hi += spanP * 0.05;
      lo = Math.max(0, lo - spanP * 0.05);
    }

    var plotW = W - padL - padR;
    var step = plotW / vis.length;
    var bw = Math.max(2, Math.min(isWide ? 11 : 7.5, step * 0.64));

    function xOf(relIdx) { return padL + relIdx * step + step * 0.5; }
    function yPrice(p) {
      var raw = priceY0 + ((hi - p) / (hi - lo)) * priceH;
      return Math.max(priceY0, Math.min(priceY1, raw));
    }

    _clipSeq += 1;
    var cidPrice = "tv-cp-p-" + _clipSeq;
    var cidVol = "tv-cp-v-" + _clipSeq;

    var parts = [
      '<svg class="chart-svg-focus tv-svg" tabindex="0" viewBox="0 0 ' + W + " " + H +
      '" role="img" aria-label="' +
      esc(tfLabel) + " 트레이딩뷰형 기술적 차트 (" + vis.length + '봉, 좌우 화살표·터치 드래그로 탐색)">',
      "<defs>",
      '<clipPath id="' + cidPrice + '"><rect x="' + padL + '" y="' + priceY0 + '" width="' + plotW + '" height="' + priceH + '"/></clipPath>',
      opts.vol && panes.vol
        ? '<clipPath id="' + cidVol + '"><rect x="' + padL + '" y="' + panes.vol.y0 + '" width="' + plotW + '" height="' + panes.vol.h + '"/></clipPath>'
        : "",
      "</defs>",
    ];

    // ── 1. PRICE PANE GRID & Y-AXIS ──
    var yTicks = isFlatPrice ? [0.5] : (isWide ? [0, 0.25, 0.5, 0.75, 1] : [0, 0.5, 1]);
    yTicks.forEach(function (t) {
      var y = priceY0 + t * priceH;
      var price = hi - t * (hi - lo);
      parts.push('<line x1="' + padL + '" y1="' + y.toFixed(1) + '" x2="' + (W - padR) + '" y2="' + y.toFixed(1) + '" stroke="var(--line-2)" stroke-dasharray="2 3" stroke-width="1"/>');
      parts.push('<text x="' + (W - padR + 5) + '" y="' + (y + fsAxis * 0.35).toFixed(1) + '" fill="var(--ink-3)" font-family="var(--mono)" font-size="' + fsAxis + '">' + esc(fmtInt(price)) + "</text>");
    });

    parts.push('<g clip-path="url(#' + cidPrice + ')">');

    // Support / Resistance lines (보합 종목은 단일 중앙선만 표시)
    if (opts.sr && isFinite(hiBarPrice) && isFinite(loBarPrice)) {
      var srList = isFlatPrice
        ? [{ p: hiBarPrice, lbl: "보합 " + fmtInt(hiBarPrice), col: "var(--ink-3)" }]
        : [
            { p: hiBarPrice, lbl: "고점 " + fmtInt(hiBarPrice), col: "var(--up)" },
            { p: (hiBarPrice + loBarPrice) / 2, lbl: "중심 " + fmtInt((hiBarPrice + loBarPrice) / 2), col: "var(--ink-3)" },
            { p: loBarPrice, lbl: "저점 " + fmtInt(loBarPrice), col: "var(--down)" },
          ];
      srList.forEach(function (sr) {
        var ys = yPrice(sr.p);
        var txtY = ys < priceY0 + fsLbl + 4 ? ys + fsLbl + 2 : ys - 3;
        parts.push('<line x1="' + padL + '" y1="' + ys.toFixed(1) + '" x2="' + (W - padR) + '" y2="' + ys.toFixed(1) + '" stroke="' + sr.col + '" stroke-dasharray="4 3" stroke-width="1" opacity="0.65"/>');
        parts.push('<text x="' + (padL + 4) + '" y="' + txtY.toFixed(1) + '" fill="' + sr.col + '" font-family="var(--mono)" font-size="' + fsLbl + '" font-weight="600" opacity="0.92">' + esc(sr.lbl) + "</text>");
      });
    }

    // Bollinger Bands shaded area + lines
    if (opts.bb) {
      var upPts = [], loPts = [];
      for (var bi = startIdx; bi <= endIdx; bi++) {
        if (ind.bb.upper[bi] !== null && ind.bb.lower[bi] !== null) {
          var bx = xOf(bi - startIdx).toFixed(1);
          upPts.push(bx + "," + yPrice(ind.bb.upper[bi]).toFixed(1));
          loPts.unshift(bx + "," + yPrice(ind.bb.lower[bi]).toFixed(1));
        }
      }
      if (upPts.length > 1) {
        parts.push('<polygon fill="var(--accent)" fill-opacity="0.09" points="' + upPts.concat(loPts).join(" ") + '"/>');
        parts.push('<polyline fill="none" stroke="var(--accent)" stroke-width="1.15" opacity="0.72" points="' + upPts.join(" ") + '"/>');
        parts.push('<polyline fill="none" stroke="var(--accent)" stroke-width="1.15" opacity="0.72" points="' + loPts.slice().reverse().join(" ") + '"/>');
        var midPts = polyPoints(ind.bb.mid, startIdx, endIdx, xOf, yPrice);
        if (midPts.length > 1) {
          parts.push('<polyline fill="none" stroke="var(--accent)" stroke-width="1" stroke-dasharray="2 2" opacity="0.55" points="' + midPts.join(" ") + '"/>');
        }
      }
    }

    // Candlesticks
    for (var ci = 0; ci < vis.length; ci++) {
      var d = vis[ci];
      var x = xOf(ci);
      var o = Number(d.o), h = Number(d.h), l = Number(d.l), c = Number(d.c);
      var isUp = c >= o;
      var col = isUp ? "var(--up)" : "var(--down)";
      parts.push('<line x1="' + x.toFixed(1) + '" y1="' + yPrice(h).toFixed(1) + '" x2="' + x.toFixed(1) + '" y2="' + yPrice(l).toFixed(1) + '" stroke="' + col + '" stroke-width="1.1"/>');
      var top = yPrice(Math.max(o, c));
      var bot = yPrice(Math.min(o, c));
      var bh = Math.max(1.5, bot - top);
      parts.push('<rect x="' + (x - bw / 2).toFixed(1) + '" y="' + top.toFixed(1) + '" width="' + bw.toFixed(1) + '" height="' + bh.toFixed(1) + '" fill="' + col + '" rx="0.7"/>');
    }

    // Moving Averages (MA5 / MA20 / MA60)
    if (opts.ma) {
      var p60 = hasMa60 ? polyPoints(ind.ma60, startIdx, endIdx, xOf, yPrice) : [];
      var p20 = polyPoints(ind.ma20, startIdx, endIdx, xOf, yPrice);
      var p5 = polyPoints(ind.ma5, startIdx, endIdx, xOf, yPrice);
      if (p60.length > 1) parts.push('<polyline fill="none" stroke="var(--chart-purple)" stroke-width="1.35" opacity="0.9" points="' + p60.join(" ") + '"/>');
      if (p20.length > 1) parts.push('<polyline fill="none" stroke="var(--gold)" stroke-width="1.55" points="' + p20.join(" ") + '"/>');
      if (p5.length > 1) parts.push('<polyline fill="none" stroke="var(--accent)" stroke-width="1.35" points="' + p5.join(" ") + '"/>');
    }
    parts.push("</g>");

    // Horizontal dashed price guide + right-axis active price badge (WCAG AA+ on-accent text!)
    var lastBar = vis[vis.length - 1];
    var lastClose = Number(lastBar.c);
    var lastY = yPrice(lastClose);
    var lastUp = lastClose >= Number(lastBar.o);
    var badgeCol = lastUp ? "var(--up)" : "var(--down)";
    var tagH = large ? 19 : 17;
    parts.push('<line data-tv-el="yhair" x1="' + padL + '" y1="' + lastY.toFixed(1) + '" x2="' + (W - padR) + '" y2="' + lastY.toFixed(1) + '" stroke="' + badgeCol + '" stroke-dasharray="2 2" stroke-width="1" opacity="0.55"/>');
    parts.push('<g data-tv-el="price-tag" transform="translate(' + (W - padR + 2) + "," + (lastY - tagH / 2).toFixed(1) + ')">');
    parts.push('<rect data-tv-el="price-tag-bg" width="' + (padR - 4) + '" height="' + tagH + '" rx="3.5" fill="' + badgeCol + '"/>');
    parts.push('<text data-tv-el="price-tag-txt" x="' + ((padR - 4) / 2).toFixed(1) + '" y="' + (tagH * 0.72).toFixed(1) + '" text-anchor="middle" fill="var(--on-accent)" font-family="var(--mono)" font-size="' + (fsAxis - 0.5) + '" font-weight="700">' + esc(fmtInt(lastClose)) + "</text>");
    parts.push("</g>");

    // ── 2. VOLUME SUB-PANE (Volume + Vol MA20, clamped & clipped) ──
    if (opts.vol && panes.vol) {
      var vp = panes.vol;
      var vHead = fsLbl + 4;
      var vPlotH = Math.max(8, vp.h - vHead);
      parts.push('<line x1="' + padL + '" y1="' + vp.y0 + '" x2="' + (W - padR) + '" y2="' + vp.y0 + '" stroke="var(--line)" stroke-width="1"/>');
      parts.push('<text x="' + (padL + 3) + '" y="' + (vp.y0 + fsLbl + 1).toFixed(1) + '" fill="var(--ink-3)" font-family="var(--sans)" font-size="' + fsLbl + '" font-weight="600">거래량 · MA20</text>');
      parts.push('<text x="' + (W - padR + 5) + '" y="' + (vp.y0 + fsLbl + 1).toFixed(1) + '" fill="var(--ink-3)" font-family="var(--mono)" font-size="' + fsLbl + '">' + esc(fmtVol(maxV)) + "</text>");
      if (maxBarV > 0 || maxV > 0) {
        var vScaleMax = Math.max(1, maxV);
        function yVol(v) {
          var clampedV = Math.max(0, Math.min(vScaleMax, v));
          return vp.y1 - (clampedV / vScaleMax) * vPlotH;
        }
        parts.push('<g clip-path="url(#' + cidVol + ')">');
        for (var vi = 0; vi < vis.length; vi++) {
          var vb = vis[vi];
          var vval = Number(vb.v || 0);
          if (vval <= 0) continue;
          var vCol = Number(vb.c) >= Number(vb.o) ? "var(--up)" : "var(--down)";
          var vh = Math.max(1.2, (Math.min(vScaleMax, vval) / vScaleMax) * vPlotH);
          var avgV = ind.volMa20[startIdx + vi];
          var op = (avgV && vval >= avgV * 1.8) ? "0.82" : "0.42";
          parts.push('<rect x="' + (xOf(vi) - bw / 2).toFixed(1) + '" y="' + (vp.y1 - vh).toFixed(1) + '" width="' + bw.toFixed(1) + '" height="' + vh.toFixed(1) + '" fill="' + vCol + '" opacity="' + op + '"/>');
        }
        var vMaPts = polyPoints(ind.volMa20, startIdx, endIdx, xOf, yVol);
        if (vMaPts.length > 1) {
          parts.push('<polyline fill="none" stroke="var(--gold)" stroke-width="1.25" points="' + vMaPts.join(" ") + '"/>');
        }
        parts.push("</g>");
      } else {
        parts.push('<text x="' + (padL + plotW / 2).toFixed(1) + '" y="' + (vp.y0 + vp.h * 0.68).toFixed(1) + '" text-anchor="middle" fill="var(--ink-3)" font-family="var(--sans)" font-size="' + fsLbl + '">표시 구간 거래량 없음</text>');
      }
    }

    // ── 3. RSI(14) SUB-PANE (70/30 과매수·과매도 밴드 · 다크 고대비 var(--chart-purple)) ──
    if (opts.rsi && panes.rsi) {
      var rp = panes.rsi;
      var rTop = rp.y0 + fsLbl + 4, rBot = rp.y1 - 3, rH = Math.max(10, rBot - rTop);
      function yRsi(v) { return rTop + ((100 - Math.max(0, Math.min(100, v))) / 100) * rH; }
      parts.push('<line x1="' + padL + '" y1="' + rp.y0 + '" x2="' + (W - padR) + '" y2="' + rp.y0 + '" stroke="var(--line)" stroke-width="1"/>');
      parts.push('<rect x="' + padL + '" y="' + yRsi(70).toFixed(1) + '" width="' + plotW + '" height="' + (yRsi(30) - yRsi(70)).toFixed(1) + '" fill="var(--accent)" fill-opacity="0.06"/>');
      [70, 50, 30].forEach(function (lv) {
        var yl = yRsi(lv);
        var lcol = lv === 70 ? "var(--up)" : (lv === 30 ? "var(--down)" : "var(--line)");
        parts.push('<line x1="' + padL + '" y1="' + yl.toFixed(1) + '" x2="' + (W - padR) + '" y2="' + yl.toFixed(1) + '" stroke="' + lcol + '" stroke-dasharray="2 3" stroke-width="0.9" opacity="0.65"/>');
        if (lv !== 50) {
          parts.push('<text x="' + (W - padR + 5) + '" y="' + (yl + fsLbl * 0.35).toFixed(1) + '" fill="var(--ink-3)" font-family="var(--mono)" font-size="' + fsLbl + '">' + lv + "</text>");
        }
      });
      var lastRsi = ind.rsi[endIdx];
      parts.push('<text x="' + (padL + 3) + '" y="' + (rp.y0 + fsLbl + 1).toFixed(1) + '" fill="var(--ink-3)" font-family="var(--sans)" font-size="' + fsLbl + '" font-weight="600">RSI(14) <tspan data-tv-el="rsi-live" font-family="var(--mono)" fill="var(--ink)">' + esc(fmtDec(lastRsi, 1)) + "</tspan></text>");
      var rsiPts = polyPoints(ind.rsi, startIdx, endIdx, xOf, yRsi);
      if (rsiPts.length > 1) {
        parts.push('<polyline fill="none" stroke="var(--chart-purple)" stroke-width="1.6" points="' + rsiPts.join(" ") + '"/>');
      } else {
        parts.push('<text x="' + (padL + plotW / 2).toFixed(1) + '" y="' + (rTop + rH * 0.58).toFixed(1) + '" text-anchor="middle" fill="var(--ink-3)" font-family="var(--sans)" font-size="' + fsLbl + '">데이터 부족 (15봉 이상 필요)</text>');
      }
    }

    // ── 4. MACD(12,26,9) SUB-PANE (MACD · Signal · Histogram H) ──
    if (opts.macd && panes.macd) {
      var mp = panes.macd;
      var mTop = mp.y0 + fsLbl + 5, mBot = mp.y1 - 3, mH = Math.max(10, mBot - mTop);
      var mMax = 0;
      for (var mi = startIdx; mi <= endIdx; mi++) {
        [ind.macd.macd[mi], ind.macd.signal[mi], ind.macd.hist[mi]].forEach(function (val) {
          if (val !== null && Math.abs(val) > mMax) mMax = Math.abs(val);
        });
      }
      parts.push('<line x1="' + padL + '" y1="' + mp.y0 + '" x2="' + (W - padR) + '" y2="' + mp.y0 + '" stroke="var(--line)" stroke-width="1"/>');
      var mLine = [], sLine = [];
      if (mMax > 0) {
        function yMacd(v) { return mTop + ((mMax - v) / (2 * mMax)) * mH; }
        var yZero = yMacd(0);
        parts.push('<line x1="' + padL + '" y1="' + yZero.toFixed(1) + '" x2="' + (W - padR) + '" y2="' + yZero.toFixed(1) + '" stroke="var(--line)" stroke-dasharray="2 2" stroke-width="1"/>');
        parts.push('<text x="' + (W - padR + 5) + '" y="' + (yZero + fsLbl * 0.35).toFixed(1) + '" fill="var(--ink-3)" font-family="var(--mono)" font-size="' + fsLbl + '">0</text>');
        for (var mhi = startIdx; mhi <= endIdx; mhi++) {
          var hv = ind.macd.hist[mhi];
          if (hv === null) continue;
          var yh = yMacd(hv);
          var hCol = hv >= 0 ? "var(--up)" : "var(--down)";
          parts.push('<rect x="' + (xOf(mhi - startIdx) - bw / 2).toFixed(1) + '" y="' + Math.min(yZero, yh).toFixed(1) + '" width="' + bw.toFixed(1) + '" height="' + Math.max(1, Math.abs(yh - yZero)).toFixed(1) + '" fill="' + hCol + '" opacity="0.48"/>');
        }
        mLine = polyPoints(ind.macd.macd, startIdx, endIdx, xOf, yMacd);
        sLine = polyPoints(ind.macd.signal, startIdx, endIdx, xOf, yMacd);
        if (mLine.length > 1) parts.push('<polyline fill="none" stroke="var(--accent)" stroke-width="1.45" points="' + mLine.join(" ") + '"/>');
        if (sLine.length > 1) parts.push('<polyline fill="none" stroke="var(--gold)" stroke-width="1.35" points="' + sLine.join(" ") + '"/>');
      } else {
        parts.push('<text x="' + (padL + plotW / 2).toFixed(1) + '" y="' + (mTop + mH * 0.58).toFixed(1) + '" text-anchor="middle" fill="var(--ink-3)" font-family="var(--sans)" font-size="' + fsLbl + '">데이터 부족 (26봉 이상 필요)</text>');
      }
      var macdTxt = fmtMacd(ind.macd.macd[endIdx]) + " · H " + fmtMacd(ind.macd.hist[endIdx]);
      parts.push('<text x="' + (padL + 3) + '" y="' + (mp.y0 + fsLbl + 1).toFixed(1) + '" fill="var(--ink-3)" font-family="var(--sans)" font-size="' + fsLbl + '" font-weight="600">MACD(12,26,9) <tspan data-tv-el="macd-live" font-family="var(--mono)" fill="var(--ink)">' + esc(macdTxt) + "</tspan></text>");
    }

    // ── 5. STOCHASTIC SLOW(14,3,3) SUB-PANE ──
    if (opts.stoch && panes.stoch) {
      var sp = panes.stoch;
      var sTop = sp.y0 + fsLbl + 5, sBot = sp.y1 - 3, sH = Math.max(10, sBot - sTop);
      function yStoch(v) { return sTop + ((100 - Math.max(0, Math.min(100, v))) / 100) * sH; }
      parts.push('<line x1="' + padL + '" y1="' + sp.y0 + '" x2="' + (W - padR) + '" y2="' + sp.y0 + '" stroke="var(--line)" stroke-width="1"/>');
      parts.push('<rect x="' + padL + '" y="' + yStoch(80).toFixed(1) + '" width="' + plotW + '" height="' + (yStoch(20) - yStoch(80)).toFixed(1) + '" fill="var(--gold)" fill-opacity="0.06"/>');
      [80, 20].forEach(function (lv) {
        var yl = yStoch(lv);
        parts.push('<line x1="' + padL + '" y1="' + yl.toFixed(1) + '" x2="' + (W - padR) + '" y2="' + yl.toFixed(1) + '" stroke="var(--line)" stroke-dasharray="2 3" stroke-width="0.9"/>');
        parts.push('<text x="' + (W - padR + 5) + '" y="' + (yl + fsLbl * 0.35).toFixed(1) + '" fill="var(--ink-3)" font-family="var(--mono)" font-size="' + fsLbl + '">' + lv + "</text>");
      });
      var kLine = polyPoints(ind.stoch.k, startIdx, endIdx, xOf, yStoch);
      var dLine = polyPoints(ind.stoch.d, startIdx, endIdx, xOf, yStoch);
      if (kLine.length > 1) parts.push('<polyline fill="none" stroke="var(--accent)" stroke-width="1.45" points="' + kLine.join(" ") + '"/>');
      if (dLine.length > 1) parts.push('<polyline fill="none" stroke="var(--up)" stroke-width="1.3" stroke-dasharray="3 2" points="' + dLine.join(" ") + '"/>');
      if (kLine.length <= 1) {
        parts.push('<text x="' + (padL + plotW / 2).toFixed(1) + '" y="' + (sTop + sH * 0.58).toFixed(1) + '" text-anchor="middle" fill="var(--ink-3)" font-family="var(--sans)" font-size="' + fsLbl + '">데이터 부족 (18봉 이상 필요)</text>');
      }
      parts.push('<text x="' + (padL + 3) + '" y="' + (sp.y0 + fsLbl + 1).toFixed(1) + '" fill="var(--ink-3)" font-family="var(--sans)" font-size="' + fsLbl + '" font-weight="600">Stoch(14,3,3) <tspan data-tv-el="stoch-live" font-family="var(--mono)" fill="var(--ink)">%K ' + esc(fmtDec(ind.stoch.k[endIdx], 1)) + " / %D " + esc(fmtDec(ind.stoch.d[endIdx], 1)) + "</tspan></text>");
    }

    // ── 6. X-AXIS DATES & SYNCHRONIZED CROSSHAIR OVERLAY ──
    var firstRaw = String(vis[0].d || "");
    var midRaw = String(vis[Math.floor(vis.length / 2)].d || "");
    var lastRaw = String(vis[vis.length - 1].d || "");
    var fmtD = function (s) { return s.length > 10 ? s : s.slice(5); };
    parts.push('<text x="' + padL + '" y="' + (H - 5) + '" fill="var(--ink-3)" font-family="var(--mono)" font-size="' + fsAxis + '">' + esc(fmtD(firstRaw)) + "</text>");
    parts.push('<text x="' + (padL + plotW / 2).toFixed(1) + '" y="' + (H - 5) + '" text-anchor="middle" fill="var(--ink-3)" font-family="var(--mono)" font-size="' + fsAxis + '">' + esc(fmtD(midRaw)) + "</text>");
    parts.push('<text x="' + (W - padR) + '" y="' + (H - 5) + '" text-anchor="end" fill="var(--ink-3)" font-family="var(--mono)" font-size="' + fsAxis + '">' + esc(fmtD(lastRaw)) + "</text>");

    var lastX = xOf(vis.length - 1);
    parts.push('<line data-tv-el="xhair" x1="' + lastX.toFixed(1) + '" y1="' + padT + '" x2="' + lastX.toFixed(1) + '" y2="' + (H - padB) + '" stroke="var(--ink-3)" stroke-dasharray="2 2" stroke-width="1" opacity="0.65"/>');
    parts.push('<rect class="c-overlay" x="' + padL + '" y="' + padT + '" width="' + plotW + '" height="' + (H - padT - padB) + '" fill="transparent"/>');
    parts.push("</svg>");

    return {
      html: parts.join(""),
      hasMa60: hasMa60,
      meta: { W: W, padL: padL, padR: padR, plotW: plotW, step: step, startIdx: startIdx, visLen: vis.length, hi: hi, lo: lo, priceY0: priceY0, priceH: priceH, tagH: tagH },
    };
  }

  function formatReadout(fullSeries, ind, absIdx, opts, hasMa60) {
    var d = fullSeries[absIdx];
    if (!d) return { ohlc: "", ind: "" };
    var prev = absIdx > 0 ? Number(fullSeries[absIdx - 1].c) : Number(d.o);
    var chgPct = prev ? ((Number(d.c) - prev) / prev) * 100 : 0;
    var sign = chgPct > 0 ? "+" : "";
    var ohlc =
      d.d + "  시 " + fmtInt(d.o) + " · 고 " + fmtInt(d.h) + " · 저 " + fmtInt(d.l) +
      " · 종 " + fmtInt(d.c) + " (" + sign + chgPct.toFixed(2) + "%) · 량 " + fmtVol(d.v);

    var parts = [];
    if (opts.ma) {
      if (ind.ma5[absIdx] !== null) parts.push("MA5 " + fmtInt(ind.ma5[absIdx]));
      if (ind.ma20[absIdx] !== null) parts.push("MA20 " + fmtInt(ind.ma20[absIdx]));
      if (hasMa60 && ind.ma60[absIdx] !== null) parts.push("MA60 " + fmtInt(ind.ma60[absIdx]));
    }
    if (opts.bb && ind.bb.upper[absIdx] !== null) {
      parts.push("BB " + fmtInt(ind.bb.upper[absIdx]) + "/" + fmtInt(ind.bb.lower[absIdx]));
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

  function mount(hostEl, series, cfg) {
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
    var ind = computeAllIndicators(series || []);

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

    function buildShell() {
      var h = '<div class="tv-toolbar">';
      h += '<div class="tv-chips" role="group" aria-label="차트 보조지표 선택">';
      chipDefs.forEach(function (c) {
        h += '<button type="button" class="tv-chip' + (opts[c.key] ? " active" : "") + '" data-tv-ind="' + c.key + '" aria-pressed="' + (opts[c.key] ? "true" : "false") + '">' + c.label + "</button>";
      });
      h += "</div>";
      h += '<div class="tv-tools-right">';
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
      h += '<div class="tv-legend-inline" data-tv-legend></div>';
      h += '<div class="tv-readout-box">';
      h += '<div class="chart-readout tv-ro-main" data-tv-ro-main></div>';
      h += '<div class="tv-ro-ind mono" data-tv-ro-ind></div>';
      h += "</div>";
      h += '<div class="tv-canvas" data-tv-canvas></div>';
      hostEl.innerHTML = h;
    }

    function updateLegend(hasMa60) {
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
      leg.innerHTML = items.join('<span class="tv-leg-sep">·</span>');
      leg.hidden = items.length === 0;
    }

    function drawAndBind() {
      var canvas = hostEl.querySelector("[data-tv-canvas]");
      var roMain = hostEl.querySelector("[data-tv-ro-main]");
      var roInd = hostEl.querySelector("[data-tv-ro-ind]");
      if (!canvas) return;
      var cw = canvas.clientWidth || hostEl.clientWidth || 0;
      var res = renderMultiPaneSvg(series, ind, opts, tfLabel, cw, isWide);
      updateLegend(res.hasMa60);
      canvas.innerHTML = res.html;
      if (!res.meta) {
        if (roMain) roMain.textContent = "";
        if (roInd) roInd.textContent = "";
        return;
      }

      var m = res.meta;
      var svg = canvas.querySelector("svg");
      var xhair = svg.querySelector('[data-tv-el="xhair"]');
      var yhair = svg.querySelector('[data-tv-el="yhair"]');
      var pTag = svg.querySelector('[data-tv-el="price-tag"]');
      var pTagBg = svg.querySelector('[data-tv-el="price-tag-bg"]');
      var pTagTxt = svg.querySelector('[data-tv-el="price-tag-txt"]');
      var rsiLive = svg.querySelector('[data-tv-el="rsi-live"]');
      var macdLive = svg.querySelector('[data-tv-el="macd-live"]');
      var stochLive = svg.querySelector('[data-tv-el="stoch-live"]');
      var curRel = m.visLen - 1;

      function show(relIdx) {
        var clamped = Math.max(0, Math.min(m.visLen - 1, relIdx));
        curRel = clamped;
        var absIdx = m.startIdx + clamped;
        var bar = series[absIdx];
        if (!bar) return;
        var x = m.padL + clamped * m.step + m.step * 0.5;
        var y = m.priceY0 + ((m.hi - Number(bar.c)) / (m.hi - m.lo)) * m.priceH;
        y = Math.max(m.priceY0, Math.min(m.priceY0 + m.priceH, y));
        var col = Number(bar.c) >= Number(bar.o) ? "var(--up)" : "var(--down)";
        if (xhair) { xhair.setAttribute("x1", x.toFixed(1)); xhair.setAttribute("x2", x.toFixed(1)); }
        if (yhair) {
          yhair.setAttribute("y1", y.toFixed(1));
          yhair.setAttribute("y2", y.toFixed(1));
          yhair.setAttribute("stroke", col);
        }
        if (pTag) pTag.setAttribute("transform", "translate(" + (m.W - m.padR + 2) + "," + (y - m.tagH / 2).toFixed(1) + ")");
        if (pTagBg) pTagBg.setAttribute("fill", col);
        if (pTagTxt) pTagTxt.textContent = fmtInt(bar.c);
        if (rsiLive) rsiLive.textContent = fmtDec(ind.rsi[absIdx], 1);
        if (macdLive) macdLive.textContent = fmtMacd(ind.macd.macd[absIdx]) + " · H " + fmtMacd(ind.macd.hist[absIdx]);
        if (stochLive) stochLive.textContent = "%K " + fmtDec(ind.stoch.k[absIdx], 1) + " / %D " + fmtDec(ind.stoch.d[absIdx], 1);
        var ro = formatReadout(series, ind, absIdx, opts, res.hasMa60);
        if (roMain) roMain.textContent = ro.ohlc;
        if (roInd) roInd.textContent = ro.ind;
      }

      function relFromClientX(clientX) {
        var rect = svg.getBoundingClientRect();
        if (!rect.width) return curRel;
        var svgX = ((clientX - rect.left) / rect.width) * m.W;
        return Math.floor((svgX - m.padL) / m.step);
      }

      show(m.visLen - 1);

      var touchStart = null;
      svg.addEventListener("pointerdown", function (ev) {
        if (ev.pointerType === "touch") {
          touchStart = { x: ev.clientX, y: ev.clientY, locked: false, id: ev.pointerId };
        }
        show(relFromClientX(ev.clientX));
      });
      svg.addEventListener("pointermove", function (ev) {
        if (ev.pointerType === "touch" && touchStart && touchStart.id === ev.pointerId) {
          var dx = Math.abs(ev.clientX - touchStart.x);
          var dy = Math.abs(ev.clientY - touchStart.y);
          if (!touchStart.locked && dx > 6 && dx > dy) {
            touchStart.locked = true;
            try { svg.setPointerCapture(ev.pointerId); } catch (e) {}
          }
        }
        show(relFromClientX(ev.clientX));
      });
      svg.addEventListener("pointerup", function () { touchStart = null; });
      svg.addEventListener("pointercancel", function () { touchStart = null; });
      svg.addEventListener("pointerleave", function (ev) {
        if (ev.pointerType === "mouse") show(m.visLen - 1);
      });
      svg.addEventListener("keydown", function (ev) {
        if (ev.key === "ArrowLeft") { ev.preventDefault(); show(curRel - 1); }
        else if (ev.key === "ArrowRight") { ev.preventDefault(); show(curRel + 1); }
        else if (ev.key === "Home") { ev.preventDefault(); show(0); }
        else if (ev.key === "End") { ev.preventDefault(); show(m.visLen - 1); }
      });
    }

    buildShell();
    drawAndBind();

    function onFontOrResize() {
      if (!document.body.contains(hostEl)) {
        if (typeof hostEl._tvCleanup === "function") hostEl._tvCleanup();
        return;
      }
      drawAndBind();
    }
    var resizeTimer = null;
    function onResizeDebounced() {
      if (resizeTimer) clearTimeout(resizeTimer);
      resizeTimer = setTimeout(onFontOrResize, 120);
    }
    window.addEventListener("krx:fontchange", onFontOrResize);
    window.addEventListener("resize", onResizeDebounced);
    hostEl._tvCleanup = function () {
      window.removeEventListener("krx:fontchange", onFontOrResize);
      window.removeEventListener("resize", onResizeDebounced);
      if (resizeTimer) clearTimeout(resizeTimer);
    };

    hostEl.onclick = function (ev) {
      var indBtn = ev.target.closest("[data-tv-ind]");
      if (indBtn) {
        var key = indBtn.getAttribute("data-tv-ind");
        opts[key] = !opts[key];
        indBtn.classList.toggle("active", opts[key]);
        indBtn.setAttribute("aria-pressed", opts[key] ? "true" : "false");
        savePrefs(opts);
        drawAndBind();
        if (onOptsChange) onOptsChange(Object.assign({}, opts));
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
        drawAndBind();
        if (onOptsChange) onOptsChange(Object.assign({}, opts));
        return;
      }
      var expBtn = ev.target.closest("[data-tv-expand]");
      if (expBtn && onExpand) {
        onExpand(series, Object.assign({}, opts), tfLabel, stockTitle, function (syncedOpts) {
          opts = Object.assign({}, syncedOpts);
          buildShell();
          drawAndBind();
        }, expBtn);
      }
    };
  }

  function openExpandModal(series, opts, tfLabel, stockTitle, onSyncBack, triggerEl) {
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
    modal.innerHTML =
      '<div class="tv-modal-veil" data-tv-close></div>' +
      '<div class="tv-modal-box">' +
        '<div class="tv-modal-head">' +
          '<div class="tv-modal-title"><strong>' + esc(stockTitle || "기술적 분석 차트") + '</strong> <span class="muted mono tv-modal-sub">' + esc(tfLabel) + ' · 트레이딩뷰형 동기화 지표</span></div>' +
          '<button type="button" class="icon-btn" data-tv-close aria-label="닫기">✕ 닫기</button>' +
        '</div>' +
        '<div class="tv-modal-body" id="tv-modal-mount"></div>' +
      '</div>';
    document.body.appendChild(modal);

    var latestOpts = Object.assign({}, opts);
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
      if (typeof onSyncBack === "function") onSyncBack(latestOpts);
      if (prevFocus && typeof prevFocus.focus === "function" && document.body.contains(prevFocus)) {
        try { prevFocus.focus(); } catch (e) {}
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
      if (e.target.closest("[data-tv-close]")) close();
    });

    mount(mountEl, series, {
      opts: latestOpts,
      tfLabel: tfLabel,
      isWide: true,
      onOptsChange: function (next) { latestOpts = next; },
    });

    var closeBtn = modal.querySelector('[data-tv-close][aria-label="닫기"]');
    if (closeBtn) {
      try { closeBtn.focus(); } catch (e) {}
    }
  }

  global.KrxTvChart = {
    mount: mount,
    openExpandModal: openExpandModal,
    loadPrefs: loadPrefs,
    computeAllIndicators: computeAllIndicators,
  };
})(window);
