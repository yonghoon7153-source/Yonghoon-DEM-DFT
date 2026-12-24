/* app.js — 스크리너(4,300+ 전종목 필터·정렬·카드/표 전환), 토스식 종목 상세 드로어(레이스 방지 차트 + 전종목 샤드 상세 + 포커스 트랩), ⌘K 검색, 관심종목. */
(function () {
  "use strict";

  var IS_STATIC = Boolean(document.body && document.body.getAttribute("data-static-build") === "1");
  var MARKET_DESK = (document.body && document.body.getAttribute("data-market")) || "kr";
  var IS_US = MARKET_DESK === "us";
  var IS_RE = MARKET_DESK === "re";
  var API_PREFIX = (document.body && document.body.getAttribute("data-api-prefix")) || (IS_US ? "/api/us" : (IS_RE ? "/api/re" : "/api"));
  var WATCH_KEY = IS_US ? "us_watchlist_v1" : "krx_watchlist_v1";
  var state = {
    snapshot: null,
    releaseTag: "",
    releaseTagStrict: false,
    allStocks: null,
    allStocksTag: "",
    allStocksStatus: "idle", // "idle" | "loading" | "ready" | "error"
    featuredDetails: null,
    detailShards: {},
    palette: null,
    tab: "top30",
    viewMode: window.innerWidth <= 640 ? "card" : "table",
    onlyConfirmed: false,
    onlyEligible: false,
    hideSurge: false,
    search: "",
    market: "ALL",
    sector: "ALL",
    minRebound: 0,
    minFin: 0,
    sortKey: "rank",
    sortDir: "asc",
    page: 1,
    pageSize: 50,
  };

  function getWatchlist() {
    try {
      var raw = localStorage.getItem(WATCH_KEY);
      var arr = raw ? JSON.parse(raw) : [];
      return Array.isArray(arr) ? arr : [];
    } catch (e) {
      return [];
    }
  }

  function toggleWatch(code) {
    var list = getWatchlist();
    var idx = list.indexOf(code);
    if (idx >= 0) list.splice(idx, 1);
    else list.unshift(code);
    try { localStorage.setItem(WATCH_KEY, JSON.stringify(list)); } catch (e) {}
    return idx < 0;
  }

  function isWatched(code) {
    return getWatchlist().indexOf(code) >= 0;
  }

  function fmtInt(n) {
    if (n === null || n === undefined || isNaN(n)) return "—";
    return Math.round(Number(n)).toLocaleString("ko-KR");
  }

  function fmtPrice(n, withUnit) {
    if (n === null || n === undefined || isNaN(n)) return "—";
    var v = Number(n);
    if (IS_US) {
      var dec = (Math.abs(v) < 1 && v !== 0) ? 4 : 2;
      return "$" + v.toLocaleString("en-US", { minimumFractionDigits: dec, maximumFractionDigits: dec });
    }
    return fmtInt(v) + (withUnit ? "원" : "");
  }

  function fmtMcap(v) {
    if (v === null || v === undefined || isNaN(v) || Number(v) <= 0) return "";
    var n = Number(v);
    if (IS_US) {
      if (n >= 1e12) return "$" + (n / 1e12).toFixed(2) + "T";
      if (n >= 1e9) return "$" + (n / 1e9).toFixed(1) + "B";
      if (n >= 1e6) return "$" + Math.round(n / 1e6).toLocaleString("en-US") + "M";
      return "$" + fmtInt(n);
    }
    return fmtInt(Math.round(n / 1e8)) + "억";
  }

  function fmtTval(v) {
    if (v === null || v === undefined || isNaN(v)) return "미집계";
    var n = Number(v);
    if (IS_US) {
      if (n >= 1e9) return "$" + (n / 1e9).toFixed(2) + "B";
      if (n >= 1e6) return "$" + Math.round(n / 1e6).toLocaleString("en-US") + "M";
      return "$" + fmtInt(n);
    }
    return fmtInt(Math.round(n / 1e8)) + "억";
  }

  function fmtMacroNum(val, unit, withKrwSuffix) {
    if (val === null || val === undefined || isNaN(val)) return "—";
    var n = Number(val);
    if (unit === "%") return n.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + "%";
    if (unit === "$") return "$" + n.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    if (unit === "pt") return n.toLocaleString("ko-KR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    var base = n.toLocaleString("ko-KR", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
    return withKrwSuffix ? (base + "원") : base;
  }

  function tvSymbolFor(d) {
    if (!IS_US) return "KRX:" + encodeURIComponent(d.code);
    var m = String(d.market || "").toUpperCase();
    var rc = String(d.reuters_code || "").toUpperCase();
    var ex = "NASDAQ";
    if (m === "NYSE") ex = "NYSE";
    else if (m === "AMEX") ex = "AMEX";
    else if (m === "ETF") ex = rc.slice(-2) === ".O" ? "NASDAQ" : "AMEX";
    var sym = String(d.code || "").toUpperCase().replace(/-/g, ".");
    return ex + ":" + encodeURIComponent(sym);
  }

  function fmtPct(n, showSign, dec) {
    if (n === null || n === undefined || isNaN(n)) return "—";
    var v = Number(n);
    var d = dec || 0;
    if (d === 0) {
      var r = Math.round(v);
      if (r === 0) return "0%";
      return (showSign && r > 0 ? "+" : "") + r + "%";
    }
    return (showSign && v > 0 ? "+" : "") + v.toFixed(d) + "%";
  }

  function ddClass(v) {
    if (v === null || v === undefined) return "muted";
    if (v >= -1) return "dd-zero";
    if (v <= -40) return "dd-deep";
    return "dd-mid";
  }

  function escapeHtml(s) {
    return String(s || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function normalizeHttpUrl(u) {
    var s = String(u || "").trim();
    if (!s || /\s/.test(s)) return "";
    s = s.replace(/^(?:https?:\/\/)+/i, function (m) {
      return /https:\/\//i.test(m) ? "https://" : "http://";
    });
    if (!/^https?:\/\//i.test(s)) return "";
    try {
      var parsed = new URL(s);
      var host = String(parsed.hostname || "").toLowerCase();
      if ((parsed.protocol !== "http:" && parsed.protocol !== "https:") || !host || host.indexOf(".") < 0) return "";
      if (host === "http" || host === "https" || !/^[a-z0-9.-]+$/.test(host)) return "";
      if (host.charAt(0) === "." || host.charAt(host.length - 1) === "." || host.indexOf("..") >= 0) return "";
      return parsed.href;
    } catch (e) {
      return "";
    }
  }

  function safeHttpUrl(u) {
    return normalizeHttpUrl(u) || "#";
  }

  function detailBucket(code) {
    var s = String(code || "");
    var acc = 0;
    for (var i = 0; i < s.length; i++) {
      acc = (acc + (i + 1) * s.charCodeAt(i)) % 64;
    }
    return (acc < 10 ? "0" : "") + acc;
  }

  function badgesHtml(item) {
    var out = "";
    if (item.is_confirmed) out += '<span title="기술 조건 5/5 충족 (수익률 보장 아님)">⭐</span>';
    if (item.is_surge) out += '<span title="단기 급등 주의 — 추격 매수 주의">🔥</span>';
    if (item.is_weak) out += '<span title="하락 지속 · 약세">📉</span>';
    return out;
  }

  function deltaBadgeHtml(item) {
    var b = item.delta_badge || "—";
    if (b === "IN") return '<span class="tag-pill tag-in">IN</span>';
    if (b === "OUT") return '<span class="tag-pill tag-out">OUT</span>';
    if (b.charAt(0) === "+") return '<span class="mono up">' + escapeHtml(b) + "</span>";
    if (b.charAt(0) === "-" && b.length > 1) return '<span class="mono down">' + escapeHtml(b) + "</span>";
    return '<span class="muted">—</span>';
  }

  function finBadgeHtml(item) {
    if (item.is_etn || item.fin_status === "na_etn") return '<span class="tag-pill tag-mkt">ETN</span>';
    if (item.is_etf) return '<span class="tag-pill tag-mkt">ETF</span>';
    if (item.fin_status === "uncollected") return '<span class="score-pill sc-low" title="재무 데이터 미수집 (0점 불합격과 구분)">미수집</span>';
    var f = Number(item.fin_score || 0);
    var cls = f >= 3 ? "sc-high" : (f >= 2 ? "sc-mid" : "sc-low");
    return '<span class="score-pill ' + cls + '">' + f + "/4</span>";
  }

  function rebBadgeHtml(item) {
    if (item && item.has_price_discontinuity) {
      return '<span class="score-pill sc-low" title="기준가 급변동으로 기술 점수 산출 보류">보류</span>';
    }
    var r = Number(item.rebound_score || 0);
    var cls = r === 5 ? "sc-gold" : (r >= 4 ? "sc-high" : (r >= 3 ? "sc-mid" : "sc-low"));
    return '<span class="score-pill ' + cls + '">' + r + "/5</span>";
  }

  /* ── JSON 데이터 지연 로더 ── */
  function fetchJson(url, opts) {
    return fetch(url, opts).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    });
  }

  var refreshEpoch = 0;
  var manualRefreshInFlight = 0;
  var allStocksReqSeq = 0;
  var allStocksInFlightCount = 0;
  var allStocksPromise = null;
  var allStocksPromiseTag = "";
  var allStocksPromiseEpoch = -1;
  var snapshotPromise = null;
  var rerenderOpenCmdk = null;

  function recoverStuckAllStocksLoading() {
    // Codex 6.3 R12 P1-2: Never leave screener stuck in "loading" when a manual refresh bumps refreshEpoch and fails!
    if (
      manualRefreshInFlight === 0 &&
      allStocksInFlightCount === 0 &&
      !allStocksPromise &&
      state.allStocksStatus === "loading" &&
      (!state.allStocks || state.allStocksTag !== state.releaseTag)
    ) {
      state.allStocksStatus = "error";
      if (document.getElementById("screener-root") && screenerTabNeedsAllStocks()) {
        renderScreener();
      }
    }
  }

  function isVisibleDom(el) {
    if (!el || !document.body || !document.body.contains(el)) return false;
    var cur = el;
    while (cur && cur !== document.body) {
      if (cur.hidden) return false;
      if (cur.style && cur.style.display === "none") return false;
      if (cur.id === "sc-cards" && cur.classList && !cur.classList.contains("active")) return false;
      cur = cur.parentNode;
    }
    return true;
  }

  var STRICT_RELEASE_TAG_RE = /^run([1-9]\d*)(?:_([0-9A-Za-z]+))?$/;

  function isStrictReleaseTag(val) {
    if (typeof val !== "string" || !val || val !== val.trim()) return false;
    return STRICT_RELEASE_TAG_RE.test(val);
  }

  function extractReleaseTag(snap) {
    if (!snap || !snap.meta) return "";
    var raw = snap.meta.release_tag;
    if (!isStrictReleaseTag(raw)) return "";
    return raw;
  }

  function syncReleaseTag(snap) {
    var tag = extractReleaseTag(snap);
    state.releaseTagStrict = Boolean(tag);
    if (tag) state.releaseTag = tag;
  }

  function releaseQueryFor(tag, forceTs) {
    var parts = [];
    if (isStrictReleaseTag(tag)) parts.push("r=" + encodeURIComponent(tag));
    if (forceTs) parts.push("t=" + encodeURIComponent(String(forceTs)));
    return parts.length ? ("?" + parts.join("&")) : "";
  }

  function releaseQuery(forceTs) {
    return releaseQueryFor(state.releaseTag, forceTs);
  }

  function hasValidSnapshotTag(snap) {
    // Codex 6.3 R9/R10/R11/R17 P0-1, P1-C & P2-1: Require strict positive integer analyzed_count AND meta.run_id,
    // valid as_of_date, strict non-padded non-zero-leading run<N>_... release_tag, AND exact generation-ID equality
    if (!snap || !snap.meta) return false;
    var rawCnt = snap.meta.analyzed_count;
    if (typeof rawCnt !== "number" || !Number.isInteger(rawCnt) || rawCnt <= 0) return false;
    var asOf = String(snap.meta.as_of_date || "").trim();
    if (!asOf || asOf === "-") return false;
    var tag = extractReleaseTag(snap);
    if (!tag) return false;
    var tagMatch = STRICT_RELEASE_TAG_RE.exec(tag);
    if (!tagMatch) return false;
    var rawRid = snap.meta.run_id;
    if (typeof rawRid !== "number" || !Number.isInteger(rawRid) || rawRid <= 0) return false;
    if (Number(tagMatch[1]) !== rawRid) return false;
    return true;
  }

  function screenerTabNeedsAllStocks() {
    if (!document.getElementById("screener-root")) return false;
    return state.tab === "all" || state.tab === "watchlist" || (state.tab === "surge" && (state.market === "ETF" || state.market === "ETN"));
  }

  function isPayloadTagCompatible(payloadTag, expectedTag) {
    // Codex 6.3 R9/R17 P0-A & P2-1: Strictly require valid non-padded matching explicit generation tags!
    if (!isStrictReleaseTag(payloadTag) || !isStrictReleaseTag(expectedTag)) return false;
    return payloadTag === expectedTag;
  }

  function isValidStocksPayload(idxData, snapObj, expectedTag) {
    // Codex 6.3 R9/R10/R17 P1-A & P2-1: Verify stocks.json completeness (non-empty, strict int count, unique non-padded codes, exact tag)
    if (!idxData || !Array.isArray(idxData.items)) return false;
    if (!isPayloadTagCompatible(idxData.release_tag, expectedTag)) return false;
    var items = idxData.items;
    var n = items.length;
    if (n <= 0) return false;
    if (
      typeof idxData.count !== "number" ||
      !Number.isInteger(idxData.count) ||
      idxData.count !== n
    ) {
      return false;
    }
    var snapCnt = snapObj && snapObj.meta ? Number(snapObj.meta.analyzed_count || 0) : 0;
    if (snapCnt > 0 && n !== snapCnt) return false;
    var snapAsOf = snapObj && snapObj.meta ? String(snapObj.meta.as_of_date || "").trim() : "";
    if (idxData.as_of_date && snapAsOf && snapAsOf !== "-" && String(idxData.as_of_date).trim() !== snapAsOf) {
      return false;
    }
    var seen = Object.create(null);
    for (var i = 0; i < n; i++) {
      var rawCd = items[i] && items[i].code;
      if (typeof rawCd !== "string" || !rawCd || rawCd !== rawCd.trim() || seen[rawCd]) return false;
      seen[rawCd] = 1;
    }
    return true;
  }

  function ensureSnapshot() {
    if (state.snapshot && state.releaseTag) return Promise.resolve(state.snapshot);
    if (snapshotPromise) return snapshotPromise;
    var myEpoch = refreshEpoch;
    var p = fetchJson(API_PREFIX + "/snapshot.json").then(function (d) {
      if (snapshotPromise === p) snapshotPromise = null;
      if (myEpoch !== refreshEpoch) return state.snapshot || d;
      // Codex 6.3 R8 P0-2: Reject corrupt/placeholder snapshot (analyzed_count=0, as_of='-', missing tag) instead of allowing tagless follow-up fetches!
      if (!hasValidSnapshotTag(d)) {
        throw new Error("invalid snapshot metadata");
      }
      state.snapshot = d;
      syncReleaseTag(d);
      // Codex 6.3 R7 P0-2: Defensively purge any incompatible pre-snapshot caches
      if (state.allStocks && !isPayloadTagCompatible(state.allStocksTag, state.releaseTag)) {
        state.allStocks = null;
        state.allStocksTag = "";
        state.allStocksStatus = "idle";
        allStocksPromise = null;
      }
      if (state.featuredDetails) {
        var fks = Object.keys(state.featuredDetails);
        for (var fi0 = 0; fi0 < fks.length; fi0++) {
          var fv = state.featuredDetails[fks[fi0]];
          if (fv && typeof fv === "object" && !isPayloadTagCompatible(fv.release_tag, state.releaseTag)) {
            state.featuredDetails = null;
            break;
          }
        }
      }
      Object.keys(state.detailShards).forEach(function (bk) {
        var mp = state.detailShards[bk];
        if (!mp || typeof mp !== "object") return;
        var mks = Object.keys(mp);
        for (var mi0 = 0; mi0 < mks.length; mi0++) {
          var mv = mp[mks[mi0]];
          if (mv && typeof mv === "object" && !isPayloadTagCompatible(mv.release_tag, state.releaseTag)) {
            delete state.detailShards[bk];
            break;
          }
        }
      });
      return d;
    }).catch(function (err) {
      if (snapshotPromise === p) snapshotPromise = null;
      throw err;
    });
    snapshotPromise = p;
    return p;
  }

  function ensureAllStocks(forceRefresh) {
    // Codex 6.3 R7/R8/R10/R11 P0-2, P1-A & P1-4: Explicit 4-state lifecycle ("idle"|"loading"|"ready"|"error"),
    // coalesced in-flight request deduplication for rapid tab switches, and strict generation/completeness checks.
    if (!state.snapshot || !state.releaseTag) {
      if (!state.allStocks) state.allStocksStatus = "loading";
      return ensureSnapshot().then(function () {
        if (!state.releaseTag) {
          if (!state.allStocks) state.allStocksStatus = "error";
          return state.allStocks || [];
        }
        return ensureAllStocks(forceRefresh);
      }).catch(function () {
        if (!state.allStocks) state.allStocksStatus = "error";
        return state.allStocks || [];
      });
    }
    if (state.allStocks && !forceRefresh && state.allStocksTag === state.releaseTag) {
      state.allStocksStatus = "ready";
      return Promise.resolve(state.allStocks);
    }
    if (!forceRefresh && allStocksPromise && allStocksPromiseTag === state.releaseTag && allStocksPromiseEpoch === refreshEpoch) {
      return allStocksPromise;
    }
    // Codex 6.3 R5/R6/R7 P0-C/P0-2: Bind request sequence + generation epoch + strict expected releaseTag so delayed or tagless old-gen responses are discarded
    var mySeq = ++allStocksReqSeq;
    var myEpoch = refreshEpoch;
    var reqTag = state.releaseTag;
    if (!state.allStocks || state.allStocksTag !== state.releaseTag) {
      state.allStocksStatus = "loading";
    }
    var opts = forceRefresh ? { cache: "no-store" } : undefined;
    var url = API_PREFIX + "/stocks.json" + releaseQueryFor(reqTag, forceRefresh ? Date.now() : 0);
    allStocksInFlightCount += 1;
    var p = fetchJson(url, opts).then(function (d) {
      allStocksInFlightCount = Math.max(0, allStocksInFlightCount - 1);
      if (allStocksPromise === p) allStocksPromise = null;
      if (mySeq !== allStocksReqSeq || myEpoch !== refreshEpoch) {
        recoverStuckAllStocksLoading();
        return state.allStocks || [];
      }
      if (reqTag && state.releaseTag && reqTag !== state.releaseTag) {
        recoverStuckAllStocksLoading();
        return state.allStocks || [];
      }
      if (!isValidStocksPayload(d, state.snapshot, state.releaseTag)) {
        state.allStocksStatus = (state.allStocks && state.allStocksTag === state.releaseTag) ? "ready" : "error";
        return state.allStocks || [];
      }
      state.allStocks = d.items;
      state.allStocksTag = d.release_tag || state.releaseTag;
      state.allStocksStatus = "ready";
      if (typeof rerenderOpenCmdk === "function") rerenderOpenCmdk();
      return state.allStocks || [];
    }).catch(function () {
      allStocksInFlightCount = Math.max(0, allStocksInFlightCount - 1);
      if (allStocksPromise === p) allStocksPromise = null;
      if (mySeq === allStocksReqSeq && myEpoch === refreshEpoch) {
        state.allStocksStatus = (state.allStocks && state.allStocksTag === state.releaseTag) ? "ready" : "error";
      } else {
        recoverStuckAllStocksLoading();
      }
      // Codex 6.3 R4 P1-6: Preserve existing allStocks on 503/network failure instead of wiping to 0
      return state.allStocks || [];
    });
    allStocksPromise = p;
    allStocksPromiseTag = reqTag;
    allStocksPromiseEpoch = myEpoch;
    return p;
  }

  function ensureFeaturedDetails() {
    if (!state.snapshot || !state.releaseTag) {
      return ensureSnapshot().then(function () {
        if (!state.releaseTag) return state.featuredDetails || {};
        return ensureFeaturedDetails();
      }).catch(function () {
        return state.featuredDetails || {};
      });
    }
    if (state.featuredDetails) return Promise.resolve(state.featuredDetails);
    var reqEpoch = refreshEpoch;
    var reqTag = state.releaseTag;
    return fetchJson(API_PREFIX + "/featured_details.json" + releaseQueryFor(reqTag, 0))
      .then(function (d) {
        if (reqEpoch !== refreshEpoch || (reqTag && state.releaseTag && reqTag !== state.releaseTag)) {
          return state.featuredDetails || {};
        }
        var map = d || {};
        var keys = Object.keys(map);
        for (var ki = 0; ki < keys.length; ki++) {
          var item = map[keys[ki]];
          if (item && typeof item === "object" && !isPayloadTagCompatible(item.release_tag, state.releaseTag)) {
            return state.featuredDetails || {};
          }
        }
        state.featuredDetails = map;
        return state.featuredDetails;
      })
      .catch(function () { return state.featuredDetails || {}; });
  }

  function loadShardedDetail(code, forceRefresh) {
    if (!state.snapshot || !state.releaseTag) {
      return ensureSnapshot().then(function () {
        if (!state.releaseTag) return null;
        return loadShardedDetail(code, forceRefresh);
      }).catch(function () {
        return null;
      });
    }
    var bucket = detailBucket(code);
    if (state.detailShards[bucket] && !forceRefresh) {
      var cached = state.detailShards[bucket][code] || null;
      if (cached && isPayloadTagCompatible(cached.release_tag, state.releaseTag)) {
        return Promise.resolve(cached);
      }
    }
    var reqEpoch = refreshEpoch;
    var reqTag = state.releaseTag;
    var opts = forceRefresh ? { cache: "no-store" } : undefined;
    var url = API_PREFIX + "/details/" + bucket + ".json" + releaseQueryFor(reqTag, forceRefresh ? Date.now() : 0);
    return fetchJson(url, opts)
      .then(function (map) {
        if (reqEpoch !== refreshEpoch || (reqTag && state.releaseTag && reqTag !== state.releaseTag)) {
          return null;
        }
        var item = map && map[code];
        if (item && !isPayloadTagCompatible(item.release_tag, state.releaseTag)) {
          return null;
        }
        if (map && typeof map === "object") {
          var mKeys = Object.keys(map);
          for (var mi = 0; mi < mKeys.length; mi++) {
            var mObj = map[mKeys[mi]];
            if (mObj && typeof mObj === "object" && !isPayloadTagCompatible(mObj.release_tag, state.releaseTag)) {
              return null;
            }
          }
        }
        state.detailShards[bucket] = map || {};
        return item || null;
      })
      .catch(function () { return null; });
  }

  /* ── 종목 상세 슬라이드오버 드로어 + 레이스-프리 캔들 차트 + 포커스 트랩 ── */
  var drawerEl, veilEl;
  var lastDrawerTrigger = null;
  var lastDrawerCode = null;
  var drawerReqSeq = 0;
  var chartReqSeq = 0;
  var chartAbort = null;
  var activeDrawerCode = null;
  var activeDrawerTf = "day";

  var TF_LABELS = {
    "1m": "1분봉 (실시간/지연)",
    "5m": "5분봉 (실시간/지연)",
    "15m": "15분봉 (실시간/지연)",
    "60m": "60분봉 (실시간/지연)",
    day: "일봉",
    week: "주봉 (장기 추세)",
  };

  function getFocusable(container) {
    return Array.prototype.slice.call(
      container.querySelectorAll('a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])')
    ).filter(function (el) { return el.offsetParent !== null; });
  }

  function trapDrawerFocus(e) {
    if (document.getElementById("tv-modal")) return;
    if (!drawerEl || !drawerEl.classList.contains("open") || e.key !== "Tab") return;
    var nodes = getFocusable(drawerEl);
    if (!nodes.length) return;
    var first = nodes[0];
    var last = nodes[nodes.length - 1];
    if (e.shiftKey) {
      if (document.activeElement === first || !drawerEl.contains(document.activeElement)) {
        e.preventDefault();
        last.focus();
      }
    } else if (document.activeElement === last || !drawerEl.contains(document.activeElement)) {
      e.preventDefault();
      first.focus();
    }
  }

  function renderCandleSvg(series, tfKey) {
    if (!series || series.length < 3) {
      return '<div class="chart-state">선택한 주기의 차트 데이터가 부족합니다.</div>';
    }
    var W = 460, H = 192, volH = 34, padL = 8, padR = 56, padT = 12, padB = 20;
    var priceH = H - padT - padB - volH;
    var lo = Infinity, hi = -Infinity, maxV = 1;
    series.forEach(function (d) {
      var l = Number(d.l), h = Number(d.h), v = Number(d.v);
      if (l < lo) lo = l;
      if (h > hi) hi = h;
      if (v > maxV) maxV = v;
    });
    if (!isFinite(lo) || !isFinite(hi)) return '<div class="chart-state">유효한 시세 데이터가 없습니다.</div>';
    if (hi <= lo) hi = lo + 1;
    var plotW = W - padL - padR;
    var step = plotW / series.length;
    var bw = Math.max(2, Math.min(6, step * 0.62));

    function xOf(i) { return padL + i * step + step * 0.5; }
    function yOf(p) { return padT + ((hi - p) / (hi - lo)) * priceH; }

    var tfLabel = TF_LABELS[tfKey] || "일봉";
    var parts = [
      '<svg class="chart-svg-focus" tabindex="0" viewBox="0 0 ' + W + " " + H +
      '" style="width:100%;height:auto;display:block;" role="img" aria-label="' + escapeHtml(tfLabel) + " 차트 (" + series.length + '봉, 좌우 화살표로 봉 탐색)">'
    ];
    [0, 0.5, 1].forEach(function (t) {
      var y = padT + t * priceH;
      var price = hi - t * (hi - lo);
      parts.push('<line x1="' + padL + '" y1="' + y.toFixed(1) + '" x2="' + (W - padR) + '" y2="' + y.toFixed(1) + '" stroke="var(--line)" stroke-dasharray="2 3" stroke-width="1"/>');
      parts.push('<text x="' + (W - padR + 5) + '" y="' + (y + 3.5).toFixed(1) + '" fill="var(--ink-3)" font-family="var(--mono)" font-size="10">' + escapeHtml(fmtPrice(price, false)) + "</text>");
    });

    var m5Pts = [], m20Pts = [];
    var volTop = padT + priceH + 8;
    series.forEach(function (d, i) {
      var x = xOf(i);
      var o = Number(d.o), h = Number(d.h), l = Number(d.l), c = Number(d.c), v = Number(d.v);
      var isUp = c >= o;
      var col = isUp ? "var(--up)" : "var(--down)";
      var vh = Math.max(1, (v / maxV) * (volH - 4));
      parts.push('<rect x="' + (x - bw / 2).toFixed(1) + '" y="' + (volTop + volH - vh).toFixed(1) + '" width="' + bw.toFixed(1) + '" height="' + vh.toFixed(1) + '" fill="' + col + '" opacity="0.32"/>');
      parts.push('<line x1="' + x.toFixed(1) + '" y1="' + yOf(h).toFixed(1) + '" x2="' + x.toFixed(1) + '" y2="' + yOf(l).toFixed(1) + '" stroke="' + col + '" stroke-width="1"/>');
      var top = yOf(Math.max(o, c));
      var bot = yOf(Math.min(o, c));
      var bh = Math.max(1.5, bot - top);
      parts.push('<rect x="' + (x - bw / 2).toFixed(1) + '" y="' + top.toFixed(1) + '" width="' + bw.toFixed(1) + '" height="' + bh.toFixed(1) + '" fill="' + col + '" rx="0.6"/>');
      if (d.m5) m5Pts.push(x.toFixed(1) + "," + yOf(Number(d.m5)).toFixed(1));
      if (d.m20) m20Pts.push(x.toFixed(1) + "," + yOf(Number(d.m20)).toFixed(1));
    });

    if (m20Pts.length > 1) {
      parts.push('<polyline fill="none" stroke="var(--gold)" stroke-width="1.6" points="' + m20Pts.join(" ") + '"/>');
    }
    if (m5Pts.length > 1) {
      parts.push('<polyline fill="none" stroke="var(--accent)" stroke-width="1.35" stroke-dasharray="3 2" points="' + m5Pts.join(" ") + '"/>');
    }

    var firstRaw = String(series[0].d || "");
    var lastRaw = String(series[series.length - 1].d || "");
    var firstD = firstRaw.length > 10 ? firstRaw : firstRaw.slice(5);
    var lastD = lastRaw.length > 10 ? lastRaw : lastRaw.slice(5);
    parts.push('<text x="' + padL + '" y="' + (H - 3) + '" fill="var(--ink-3)" font-family="var(--mono)" font-size="10">' + escapeHtml(firstD) + "</text>");
    parts.push('<text x="' + (W - padR) + '" y="' + (H - 3) + '" text-anchor="end" fill="var(--ink-3)" font-family="var(--mono)" font-size="10">' + escapeHtml(lastD) + "</text>");

    // Crosshair line + full-width pointer overlay (UI 1: nearest-index touch & drag across whole plot)
    var lastX = xOf(series.length - 1);
    parts.push('<line id="chart-xhair" x1="' + lastX.toFixed(1) + '" y1="' + padT + '" x2="' + lastX.toFixed(1) + '" y2="' + (H - padB) + '" stroke="var(--ink-3)" stroke-dasharray="2 2" stroke-width="1" opacity="0.55"/>');
    parts.push('<rect class="c-overlay" x="' + padL + '" y="' + padT + '" width="' + plotW + '" height="' + (H - padT - padB) + '" fill="transparent" style="cursor:crosshair;"/>');
    parts.push("</svg>");
    return parts.join("");
  }

  function bindChartInteraction(container, series, tfKey) {
    var readout = document.getElementById("drawer-chart-readout");
    var periodTag = document.getElementById("drawer-chart-period");
    var svg = container ? container.querySelector("svg") : null;
    if (!svg || !readout || !series || !series.length) return;

    var W = 460, padL = 8, padR = 56;
    var plotW = W - padL - padR;
    var step = plotW / series.length;
    var curIdx = series.length - 1;
    var xhair = svg.querySelector("#chart-xhair");

    if (periodTag) {
      var staticSuffix = IS_STATIC ? " · 공개판 일봉 전용" : "";
      periodTag.textContent = (TF_LABELS[tfKey] || tfKey) + " · " + series.length + "봉" + staticSuffix;
    }

    function show(idx) {
      var clamped = Math.max(0, Math.min(series.length - 1, idx));
      curIdx = clamped;
      var d = series[clamped];
      if (!d) return;
      var x = padL + clamped * step + step * 0.5;
      if (xhair) {
        xhair.setAttribute("x1", x.toFixed(1));
        xhair.setAttribute("x2", x.toFixed(1));
      }
      readout.textContent = d.d + "  시 " + fmtPrice(d.o, false) + " · 고 " + fmtPrice(d.h, false) + " · 저 " + fmtPrice(d.l, false) + " · 종 " + fmtPrice(d.c, false) + " · 량 " + fmtInt(d.v);
    }

    function idxFromClientX(clientX) {
      var rect = svg.getBoundingClientRect();
      if (!rect.width) return curIdx;
      var svgX = ((clientX - rect.left) / rect.width) * W;
      return Math.floor((svgX - padL) / step);
    }

    show(series.length - 1);

    svg.addEventListener("pointermove", function (ev) { show(idxFromClientX(ev.clientX)); });
    svg.addEventListener("pointerdown", function (ev) { show(idxFromClientX(ev.clientX)); });
    svg.addEventListener("keydown", function (ev) {
      if (ev.key === "ArrowLeft") { ev.preventDefault(); show(curIdx - 1); }
      else if (ev.key === "ArrowRight") { ev.preventDefault(); show(curIdx + 1); }
      else if (ev.key === "Home") { ev.preventDefault(); show(0); }
      else if (ev.key === "End") { ev.preventDefault(); show(series.length - 1); }
    });
  }

  function renderChecklist(items) {
    if (!items || !items.length) return '<div class="muted">정보 없음</div>';
    return '<ul class="check-list">' + items.map(function (c) {
      var ok = c.passed === true;
      var cls = ok ? "chk-ok" : "chk-no";
      var mark = ok ? "✓" : (c.passed === null ? "i" : "–");
      return (
        '<li class="check-item">' +
          '<span class="chk-dot ' + cls + '">' + mark + "</span>" +
          "<div><div><b>" + escapeHtml(c.label) + "</b></div>" +
          '<div class="chk-detail">' + escapeHtml(c.detail) + "</div></div>" +
        "</li>"
      );
    }).join("") + "</ul>";
  }

  function openStockDrawer(code, triggerEl, openOpts) {
    if (!drawerEl || !veilEl) return;
    var forceNoStore = Boolean(openOpts && openOpts.forceNoStore);
    var modalEl = document.getElementById("tv-modal");
    var candidateTrigger = triggerEl || (document.activeElement && document.activeElement !== document.body ? document.activeElement : null);
    // Codex 6.3 R5 P2-3: Never clobber lastDrawerTrigger with a transient button inside the drawer or expanded modal
    if (
      candidateTrigger &&
      typeof candidateTrigger.focus === "function" &&
      !drawerEl.contains(candidateTrigger) &&
      (!modalEl || !modalEl.contains(candidateTrigger))
    ) {
      lastDrawerTrigger = candidateTrigger;
    }
    drawerReqSeq += 1;
    var thisDrawerReq = drawerReqSeq;
    var thisEpoch = refreshEpoch;
    chartReqSeq += 1;
    if (chartAbort) { try { chartAbort.abort(); } catch (e) {} chartAbort = null; }
    activeDrawerCode = code;
    lastDrawerCode = code;
    activeDrawerTf = "day";

    veilEl.hidden = false;
    drawerEl.classList.add("open");
    document.body.style.overflow = "hidden";
    var body = document.getElementById("drawer-body");
    var titleEl = document.getElementById("drawer-title");
    var subEl = document.getElementById("drawer-sub");
    var watchBtn = document.getElementById("drawer-watch");
    var refBtn = document.getElementById("drawer-refresh");
    if (watchBtn) watchBtn.style.display = "";
    if (refBtn) {
      refBtn.style.display = "";
      refBtn.disabled = false;
      refBtn.classList.remove("is-spinning");
      refBtn.onclick = null;
      var rl0 = refBtn.querySelector(".dr-ref-label");
      if (rl0) rl0.textContent = "갱신";
    }
    titleEl.textContent = "종목 불러오는 중…";
    subEl.textContent = code;
    body.innerHTML = '<div class="muted" style="padding:36px 0;text-align:center;">시세 · 재무 · 기술 조건 · 유동성 위험을 조회하고 있습니다…</div>';
    var closeBtn = document.getElementById("drawer-close");
    if (closeBtn && !document.getElementById("tv-modal")) {
      // Flush layout so visibility:visible is active synchronously before focus()
      void drawerEl.offsetWidth;
      var focusClose = function () {
        if (!document.getElementById("tv-modal") && drawerEl.classList.contains("open") && (!document.activeElement || !drawerEl.contains(document.activeElement))) {
          try { closeBtn.focus({ preventScroll: true }); } catch (e) { closeBtn.focus(); }
        }
      };
      try { closeBtn.focus({ preventScroll: true }); } catch (e) { closeBtn.focus(); }
      window.requestAnimationFrame(focusClose);
      setTimeout(focusClose, 60);
    }

    // P0-7 & Codex 6.3 R2/R5/R6/R7/R8: Always wait for a VALID snapshot generation tag before fetching ANY stock detail
    var snapReady = (state.snapshot && state.releaseTag) ? Promise.resolve(state.snapshot) : ensureSnapshot();
    var detailPromise = snapReady.then(function () {
      if (!state.releaseTag) {
        throw new Error("snapshot-generation-unavailable");
      }
      if (thisDrawerReq !== drawerReqSeq || thisEpoch !== refreshEpoch) {
        throw new Error("stale");
      }
      if (IS_STATIC) {
        if (!forceNoStore && state.featuredDetails && state.featuredDetails[code] && isPayloadTagCompatible(state.featuredDetails[code].release_tag, state.releaseTag)) {
          return state.featuredDetails[code];
        }
        return loadShardedDetail(code, forceNoStore).then(function (sh) {
          if (sh) return sh;
          return ensureFeaturedDetails().then(function (feat) {
            if (feat[code] && isPayloadTagCompatible(feat[code].release_tag, state.releaseTag)) return feat[code];
            return ensureAllStocks().then(function (all) {
              var found = all.find(function (x) { return x.code === code; });
              if (!found) throw new Error("Not found");
              return found;
            });
          });
        });
      }
      return fetchJson(
        API_PREFIX + "/stock/" + encodeURIComponent(code) + releaseQueryFor(state.releaseTag, forceNoStore ? Date.now() : 0),
        forceNoStore ? { cache: "no-store" } : undefined
      ).then(function (d) {
        if (d && !isPayloadTagCompatible(d.release_tag, state.releaseTag)) {
          throw new Error("stock detail generation mismatch");
        }
        return d;
      }).catch(function () {
        return loadShardedDetail(code, forceNoStore).then(function (sh) {
          if (sh) return sh;
          return ensureFeaturedDetails().then(function (feat) {
            if (feat[code] && isPayloadTagCompatible(feat[code].release_tag, state.releaseTag)) return feat[code];
            return ensureAllStocks().then(function (all) {
              var found = all.find(function (x) { return x.code === code; });
              if (!found) throw new Error("Not found");
              return found;
            });
          });
        });
      });
    });

    detailPromise
      .then(function (d) {
        if (thisDrawerReq !== drawerReqSeq || thisEpoch !== refreshEpoch) return; // stale drawer response guard
        var watched = isWatched(d.code);
        titleEl.innerHTML = escapeHtml(d.name) + " " + badgesHtml(d);
        subEl.innerHTML =
          '<span class="mono">' + escapeHtml(d.code) + "</span> · " +
          escapeHtml(d.market) + " · " + escapeHtml(d.sector || "기타") +
          (d.market_cap ? " · 시총 " + fmtMcap(d.market_cap) : "") +
          (IS_US && d.name_en && d.name_en !== d.name ? " · " + escapeHtml(d.name_en) : "");

        if (watchBtn) {
          watchBtn.textContent = watched ? "★ 관심" : "☆ 관심";
          watchBtn.onclick = function () {
            var nowSaved = toggleWatch(d.code);
            watchBtn.textContent = nowSaved ? "★ 관심" : "☆ 관심";
            if (document.getElementById("screener-root")) renderScreener();
          };
        }

        // Codex 6.3 R5 P0-B: Consistently render held daily change when official % is absent on >±35% jumps
        var isHeld1d = Boolean(d.change_source === "held" || d.change_1d === null || d.change_1d === undefined);
        var chg1dCls = isHeld1d ? "muted" : (d.change_1d > 0 ? "up" : (d.change_1d < 0 ? "down" : "muted"));
        var ret1wCls = d.ret_1w > 0 ? "up" : (d.ret_1w < 0 ? "down" : "muted");

        var html = "";
        html += '<div class="drawer-price-row">';
        var isHeld1w = Boolean(d.has_price_discontinuity || d.ret_1w === null || d.ret_1w === undefined);
        html += '<span class="drawer-price" id="drawer-price-val">' + fmtPrice(d.close, true) + "</span>";
        html += isHeld1d
          ? '<span class="mono muted" id="drawer-chg1d-val" style="font-weight:650;" title="공식 등락률 누락·당일 급변동 감지로 보류">1일 보류</span>'
          : '<span class="mono ' + chg1dCls + '" id="drawer-chg1d-val" style="font-weight:650;">1일 ' + fmtPct(d.change_1d, true, 2) + "</span>";
        html += isHeld1w
          ? '<span class="mono muted" style="font-weight:650;" title="기준가 급변동으로 주간 수익률 산출 보류">1주 보류</span>'
          : '<span class="mono ' + ret1wCls + '" style="font-weight:650;">1주 ' + fmtPct(d.ret_1w, true, 1) + "</span>";
        html += "</div>";
        var chgSrcTxt = isHeld1d
          ? "당일 등락 보류(급변동)"
          : (d.change_source === "official" ? (IS_US ? "미국 정규장 공식" : "당일 등락 KRX 공식") : "당일 등락 일봉 계산");
        var isIntraSnap = Boolean(state.snapshot && state.snapshot.meta && state.snapshot.meta.is_intraday_snapshot);
        var intraTxt = isIntraSnap ? "장중 잠정 일봉 · " : "";
        var feedSrcTxt = IS_US ? "일봉 차트 Naver·Yahoo 수정주가 · 교육·참고용" : "일봉 차트 네이버 통합시세(KRX+NXT) · 교육·참고용";
        html += '<div class="muted mono" id="drawer-price-meta" style="font-size:11px;margin:-10px 0 12px;">기준일 ' + escapeHtml(d.as_of || "-") + " · " + intraTxt + chgSrcTxt + " · " + feedSrcTxt + "</div>";

        // P2 보강 ①·②: 유동성·거래 위험 & 전제 체크 패널 (가격 바로 아래)
        var riskNotes = [];
        if (d.is_stale && d.as_of) {
          riskNotes.push("⚠ 최종 거래일(" + d.as_of + ")이 최신 거래일과 다릅니다. 거래정지·상장폐지 여부를 확인하세요.");
        }
        if (d.has_price_discontinuity) {
          riskNotes.push("⚠ 최근 60거래일 내 기준가 급변동(감자·병합·권리락·거래재개 등)이 감지되어 주간 수익률·보조지표·기술 점수가 보류되고 순위에서 제외됐습니다.");
        }
        if (d.is_surge) {
          if (d.surge_reason === "3d" && Number(d.ret_1w || 0) < 15) {
            riskNotes.push("🔥 단기 급변동(3일 " + fmtPct(d.ret_3d, true, 1) + "): 추격 매수·변동성 주의");
          } else {
            riskNotes.push("🔥 단기 급등(1주 " + fmtPct(d.ret_1w, true, 1) + "): 추격 매수 위험 높음");
          }
        }
        var revYoyVal = d.fin_metrics && d.fin_metrics.revenue_yoy !== null && d.fin_metrics.revenue_yoy !== undefined
          ? Number(d.fin_metrics.revenue_yoy)
          : null;
        var isRevUpOpDown = d.rev_up_op_down === true || (d.op_profit_declined && revYoyVal !== null && revYoyVal > 0);
        if (isRevUpOpDown) {
          riskNotes.push("⚠ 매출은 늘었으나 연간 영업이익 감소: 이익의 질·분기 실적 확인 필요");
        } else if (d.op_profit_declined) {
          riskNotes.push("⚠ 연간 영업이익 전년 대비 감소: 실적 추이·분기 공시 확인 필요");
        }
        if (d.is_low_liquidity) riskNotes.push("⚠ 저유동성/저가 주의: 최근 20일 추정 거래대금 중앙값 " + fmtTval(d.median_tval20 || 0) + " · 거래량 0일 " + (d.zero_vol_days_20d || 0) + "일");
        if (d.fin_status === "uncollected") riskNotes.push("ℹ 재무 데이터 미수집 종목 (0점 불합격이 아님)");
        var hasRiskWarn = riskNotes.length > 0;
        var medTv = d.median_tval20 !== undefined ? fmtTval(d.median_tval20) : "미집계";
        html += '<div class="risk-panel' + (hasRiskWarn ? " risk-warn" : "") + '">';
        html += "<div><b>유동성 · 위험 체크</b> · 20일 추정 거래대금 중앙값 <span class=\"mono\">" + medTv + "</span> · 최종 거래량 <span class=\"mono\">" + fmtInt(d.last_vol) + "</span>주</div>";
        if (hasRiskWarn) {
          html += '<div style="margin-top:4px;">' + riskNotes.map(escapeHtml).join("<br>") + "</div>";
        } else {
          html += '<div style="margin-top:3px;">기술 ' + Number(d.rebound_score || 0) + '/5 충족은 수익률 보장이 아닙니다. ' + (IS_US ? "실적 발표·유상증자·상장폐지 위험은 하단 SEC EDGAR 공시에서 직접 확인하세요." : "거래정지·관리·유상증자·권리락은 하단 DART 공시에서 직접 확인하세요.") + "</div>";
        }
        html += "</div>";

        var showSurgeDiag = Boolean(
          !d.has_price_discontinuity && (
            d.is_surge || (d.ret_1w !== null && d.ret_1w !== undefined && Number(d.ret_1w) >= 15) || ((d.is_etf || d.is_etn) && d.ret_1w !== null && d.ret_1w !== undefined && Number(d.ret_1w) >= 8)
          )
        );
        if (showSurgeDiag) {
          var ma20Num = Number(d.ma20 || 0);
          var ma20Gap = ma20Num > 0 ? (((Number(d.close || 0) / ma20Num) - 1) * 100) : null;
          var rsiNum = (d.rsi14 !== null && d.rsi14 !== undefined && !isNaN(d.rsi14)) ? Number(d.rsi14) : null;
          var rsiState = rsiNum === null ? "미집계" : (rsiNum >= 75 ? "극과열" : (rsiNum >= 70 ? "단기과열" : (rsiNum >= 55 ? "강세" : (rsiNum > 30 ? "중립" : "과매도"))));
          var rsiCls = rsiNum === null ? "muted" : (rsiNum >= 70 ? "up" : (rsiNum <= 30 ? "down" : "muted"));
          var tvEokVal = d.median_tval20_eok !== undefined
            ? Number(d.median_tval20_eok)
            : (d.median_tval20 !== undefined ? Number(d.median_tval20) / 1e8 : null);
          var volRatioTxt = (d.vol_ratio !== null && d.vol_ratio !== undefined && !isNaN(d.vol_ratio))
            ? ("거래량 " + Number(d.vol_ratio).toFixed(2) + "x")
            : "거래량 미집계";
          // Codex 6.3 R5 P2-1: Always use ETN/ETF specific surge header even when ret_1w >= 15%
          var surgeHeadTxt = d.is_etn
            ? "🔥 ETN 1주 강세 · 과열 진단"
            : (d.is_etf
                ? "🔥 ETF 1주 강세 · 과열 진단"
                : (Number(d.ret_1w || 0) >= 15
                    ? "🔥 1주 급등 · 과열 진단"
                    : ("🔥 단기 급변동(3일 " + fmtPct(d.ret_3d, true, 1) + ") · 과열 체크")));
          html += '<div class="surge-diag-box" id="drawer-surge-diag">';
          html += '<div class="surge-diag-head"><span>' + escapeHtml(surgeHeadTxt) + '</span><span class="mono muted" style="font-size:11px;font-weight:500;">이격·RSI·유동성 체크</span></div>';
          html += '<div class="surge-diag-grid">';
          html += '<div class="surge-diag-tile"><span>1주 수익률</span><b class="' + ret1wCls + '">' + fmtPct(d.ret_1w, true, 1) + '</b><em class="' + chg1dCls + '">' + (isHeld1d ? "당일 보류" : ("당일 " + fmtPct(d.change_1d, true, 1))) + "</em></div>";
          html += '<div class="surge-diag-tile"><span>20일선 이격</span><b class="' + (ma20Gap !== null && ma20Gap >= 15 ? "up" : "") + '">' + (ma20Gap !== null ? fmtPct(ma20Gap, true, 1) : "—") + '</b><em class="muted">' + (ma20Num > 0 ? ("MA20 " + fmtPrice(ma20Num, false)) : "MA20 미집계") + "</em></div>";
          html += '<div class="surge-diag-tile surge-diag-tip" tabindex="0" role="button" aria-expanded="false" aria-describedby="drawer-rsi-tip">' +
            '<span>일봉 RSI(14) <i class="rsi-q-dot" aria-hidden="true">?</i></span>' +
            '<b class="' + rsiCls + '">' + (rsiNum !== null ? rsiNum.toFixed(1) : "—") + "</b>" +
            '<em class="' + rsiCls + '">' + rsiState + "</em>" +
            '<span class="rsi-tip-pop rsi-tip-drawer" id="drawer-rsi-tip" role="tooltip">' +
              "<b>RSI (상대강도지수 · 14일)</b>" +
              "최근 14거래일간 상승폭과 하락폭의 힘 비율을 0~100 점수로 나타낸 과열·침체 지표입니다.<br>" +
              '· <b class="up">70 이상</b>: 단기 과열(추격 매수 주의)<br>' +
              '· <b class="down">30 이하</b>: 과매도 침체(반등 관찰)' +
            "</span>" +
          "</div>";
          html += '<div class="surge-diag-tile" title="최근 20거래일 (종가×거래량) 추정 거래대금 중앙값"><span>20일 추정대금</span><b>' + (d.median_tval20 !== undefined ? fmtTval(d.median_tval20) : (tvEokVal !== null ? (fmtInt(Math.round(tvEokVal)) + "억") : "—")) + '</b><em class="muted">' + volRatioTxt + "</em></div>";
          html += "</div></div>";
        }

        if (d.chart && d.chart.length) {
          html += '<div class="chart-box">';
          html += '<div class="chart-legend">';
          if (IS_STATIC) {
            html += '<span class="tag-pill tag-mkt" id="drawer-chart-period">일봉 · ' + d.chart.length + "봉 · 공개판 일봉 전용</span>";
          } else {
            html += '<div class="tf-strip" id="drawer-tf-strip" role="group" aria-label="차트 봉 단위">' +
              '<button type="button" class="tf-btn" data-tf="1m">1분</button>' +
              '<button type="button" class="tf-btn" data-tf="5m">5분</button>' +
              '<button type="button" class="tf-btn" data-tf="15m">15분</button>' +
              '<button type="button" class="tf-btn" data-tf="60m">60분</button>' +
              '<button type="button" class="tf-btn active" data-tf="day">일봉</button>' +
              '<button type="button" class="tf-btn" data-tf="week">주봉</button>' +
              "</div>";
          }
          html += '<span class="muted" style="font-size:var(--fs-3xs);">60봉 동기화 지표</span>';
          html += "</div>";
          if (!IS_STATIC) {
            html += '<div class="mono muted" id="drawer-chart-period" style="font-size:11px;margin-bottom:4px;">일봉 · ' + d.chart.length + "봉</div>";
          }
          html += '<div id="drawer-chart-svg"></div>';
          html += "</div>";
        }

        // Actual observation window labels (honest when <5Y / <1Y / <6M / <3M listed)
        var nBars = Number(d.bars_count || 0);
        var lbl5y = (d.has_5y === false || (nBars > 0 && nBars < 1250)) && nBars ? ("상장 " + nBars + "봉") : "5Y 고점";
        var lbl1y = (d.has_1y === false || (nBars > 0 && nBars < 250)) && nBars ? ("상장 " + nBars + "봉") : "1Y 고점";
        var lbl6m = (d.has_6m === false || (nBars > 0 && nBars < 125)) && nBars ? ("상장 " + nBars + "봉") : "6M 고점";
        var lbl3m = (d.has_3m === false || (nBars > 0 && nBars < 63)) && nBars ? ("상장 " + nBars + "봉") : "3M 고점";
        html += '<div class="drawer-dd-grid">';
        [
          [lbl5y, d.dd_5y],
          [lbl1y, d.dd_1y],
          [lbl6m, d.dd_6m],
          [lbl3m, d.dd_3m],
          ["1M 고점", d.dd_1m],
        ].forEach(function (pair) {
          html += '<div class="dd-tile"><span>' + escapeHtml(pair[0]) + '</span><b class="' + ddClass(pair[1]) + '">' + fmtPct(pair[1], false, 0) + "</b></div>";
        });
        html += "</div>";

        // 🏢 기업 개요 (KRX KIND 주요제품·세부분야·상장일 + WiseReport 2~3줄 사업 요약)
        var isEtp = Boolean(d.is_etf || d.is_etn);
        var prof = (!isEtp && d.profile) ? d.profile : null;
        if (prof) {
          var metaChips = [];
          if (prof.raw_industry) metaChips.push('<span class="corp-chip corp-chip-ind">' + escapeHtml(prof.raw_industry) + "</span>");
          if (prof.listing_date) metaChips.push('<span class="corp-chip mono">상장 ' + escapeHtml(prof.listing_date) + "</span>");
          if (prof.ceo) metaChips.push('<span class="corp-chip">대표 ' + escapeHtml(prof.ceo) + "</span>");
          if (prof.region) metaChips.push('<span class="corp-chip">' + escapeHtml(prof.region) + "</span>");
          var hpUrl = normalizeHttpUrl(prof.homepage);
          html += '<div class="check-sec corp-sec" id="drawer-company-sec">';
          html += '<h3><span>🏢 기업 개요</span>' +
            (hpUrl
              ? '<a class="drawer-news-more" href="' + escapeHtml(hpUrl) + '" target="_blank" rel="noopener noreferrer">공식 홈페이지 ↗</a>'
              : "") +
            "</h3>";
          html += '<div class="corp-card">';
          if (metaChips.length) html += '<div class="corp-meta-row">' + metaChips.join("") + "</div>";
          if (prof.products) {
            html += '<div class="corp-prod-row"><b>주요 제품·사업</b><span>' + escapeHtml(prof.products) + "</span></div>";
          }
          if (Array.isArray(prof.overview) && prof.overview.length) {
            html += '<ul class="corp-ov-list">' + prof.overview.map(function (line) {
              return "<li>" + escapeHtml(line) + "</li>";
            }).join("") + "</ul>";
          }
          html += "</div></div>";
        }

        // 🏦 월가 애널리스트 컨센서스 (미장 전용)
        var consObj = d.consensus || (prof && prof.consensus) || null;
        if (IS_US && consObj && (consObj.target_mean || consObj.rating)) {
          var upsideHtml = "";
          if (consObj.target_mean && d.close > 0) {
            var upP = ((Number(consObj.target_mean) - Number(d.close)) / Number(d.close)) * 100;
            upsideHtml = ' <span class="mono ' + (upP >= 0 ? "up" : "down") + '" style="font-size:11.5px;">(' + fmtPct(upP, true, 1) + ")</span>";
          }
          var rangeStr = (consObj.target_low && consObj.target_high)
            ? (fmtPrice(consObj.target_low, false) + " ~ " + fmtPrice(consObj.target_high, false))
            : "—";
          html += '<div class="consensus-box">';
          html += '<div style="display:flex;justify-content:space-between;align-items:center;"><b style="font-size:var(--fs-xs);">🏦 월가 애널리스트 컨센서스</b><span class="mono muted" style="font-size:11px;">' + escapeHtml(consObj.as_of || "") + "</span></div>";
          html += '<div class="consensus-grid">';
          html += '<div class="consensus-cell"><span>평균 목표가</span><b>' + (consObj.target_mean ? fmtPrice(consObj.target_mean, false) : "—") + upsideHtml + "</b></div>";
          html += '<div class="consensus-cell"><span>목표가 범위</span><b style="font-size:var(--fs-2xs);">' + escapeHtml(rangeStr) + "</b></div>";
          html += '<div class="consensus-cell"><span>투자의견 (5점)</span><b>' + (consObj.rating ? Number(consObj.rating).toFixed(2) + " / 5" : "—") + "</b></div>";
          html += "</div></div>";
        }

        // 📊 요약 재무제표 (현재 밸류 KPI + 항목별 설명 + 연간/분기 4기 실적 표)
        if (!isEtp) {
          var finStmt = d.fin_statement || null;
          var hasAnn = Boolean(finStmt && finStmt.annual && finStmt.annual.cols && finStmt.annual.cols.length);
          var hasQtr = Boolean(finStmt && finStmt.quarter && finStmt.quarter.cols && finStmt.quarter.cols.length);
          var lv = (prof && prof.live_val) ? prof.live_val : {};
          var hasLiveVal = Object.keys(lv).length > 0;
          var fm = d.fin_metrics || {};
          var shortPeriod = d.fin_period ? String(d.fin_period).replace(/^20/, "").replace(/\.$/, "") : "";
          var kpiItems = [];
          // Codex P0-1: NEVER fall back from missing current PER (e.g. negative live EPS) to stale positive annual PER!
          if (hasLiveVal) {
            kpiItems.push(["PER", "PER", lv.per || "미산출"]);
            kpiItems.push(["PBR", "PBR", lv.pbr || "미산출"]);
            if (lv.eps) kpiItems.push(["EPS", "EPS", lv.eps]);
            if (lv.bps) kpiItems.push(["BPS", "BPS", lv.bps]);
            if (lv.div_yield) kpiItems.push(["배당률", "배당률", lv.div_yield]);
            if (lv.foreign_rate) kpiItems.push(["외인비율", "외인비율", lv.foreign_rate]);
          } else {
            if (fm.per && fm.per > 0) kpiItems.push(["PER", shortPeriod ? ("PER (" + shortPeriod + ")") : "연간 PER", Number(fm.per).toFixed(1) + "배"]);
            if (fm.pbr && fm.pbr > 0) kpiItems.push(["PBR", shortPeriod ? ("PBR (" + shortPeriod + ")") : "연간 PBR", Number(fm.pbr).toFixed(2) + "배"]);
            if (fm.div_yield !== null && fm.div_yield !== undefined) kpiItems.push(["배당률", shortPeriod ? ("배당 (" + shortPeriod + ")") : "연간 배당", Number(fm.div_yield).toFixed(2) + "%"]);
          }
          if (fm.roe !== null && fm.roe !== undefined) kpiItems.push(["ROE", shortPeriod ? ("ROE (" + shortPeriod + ")") : "ROE", Number(fm.roe).toFixed(1) + "%"]);
          if (fm.debt_ratio !== null && fm.debt_ratio !== undefined) {
            var drNum = Number(fm.debt_ratio);
            kpiItems.push(["부채비율", shortPeriod ? ("부채 (" + shortPeriod + ")") : "부채비율", drNum < 0 ? "자본잠식" : (Math.round(drNum) + "%")]);
          }

          if (hasAnn || hasQtr || kpiItems.length) {
            html += '<div class="check-sec fin-stmt-sec" id="drawer-fin-stmt-sec">';
            html += '<h3><span>📊 요약 재무제표</span><span class="fin-head-ctrls">';
            html += '<button type="button" class="fin-gloss-toggle" id="drawer-fin-gloss-btn" aria-expanded="false">? 용어 뜻</button>';
            if (hasAnn && hasQtr) {
              html += '<span class="fin-tab-grp" role="group" aria-label="재무제표 주기">' +
                '<button type="button" class="fin-tab-btn active" data-fin-period="annual">연간</button>' +
                '<button type="button" class="fin-tab-btn" data-fin-period="quarter">분기</button>' +
                "</span>";
            } else if (hasAnn || hasQtr) {
              html += '<span class="mono muted" style="font-size:11px;font-weight:500;">' + (hasAnn ? "연간" : "분기") + "</span>";
            }
            html += "</span></h3>";
            var valNotes = [];
            if (hasLiveVal && prof && prof.val_as_of) {
              var valLbl = String(prof.val_as_of).length > 10 ? "현재 밸류 관측시각 " : "현재 밸류 관측일 ";
              valNotes.push(valLbl + prof.val_as_of);
            }
            if (d.fin_period) valNotes.push("연간 지표 기준 " + d.fin_period + " " + (d.fin_basis || ""));
            if (valNotes.length) {
              html += '<div class="fin-basis-note mono">' + escapeHtml(valNotes.join(" · ")) + "</div>";
            }
            if (kpiItems.length) {
              html += '<div class="fin-kpi-strip">' + kpiItems.map(function (kv) {
                var isEmptyVal = kv[2] === "미산출";
                var isNegVal = (kv[0] === "부채비율" && kv[2] === "자본잠식") || ((kv[0] === "부채비율" || kv[0] === "ROE" || kv[0] === "EPS") && String(kv[2]).charAt(0) === "-");
                var valCls = isEmptyVal ? " muted" : (isNegVal ? " down" : "");
                return '<button type="button" class="fin-kpi-chip" data-fin-term="' + escapeHtml(kv[0]) + '">' +
                  '<span>' + escapeHtml(kv[1]) + '</span>' +
                  '<b class="mono' + valCls + '">' + escapeHtml(kv[2]) + "</b>" +
                "</button>";
              }).join("") + "</div>";
            }
            html += '<div class="fin-term-banner" id="drawer-fin-tip" role="status" aria-live="polite">💡 아래 재무 항목(매출액·영업이익·ROE·PER·PBR 등)에 마우스를 올리거나 누르면 뜻을 바로 보여줍니다.</div>';
            html += '<div class="fin-gloss-panel" id="drawer-fin-glossary" hidden></div>';
            if (hasAnn || hasQtr) {
              html += '<div class="fin-stmt-wrap" id="drawer-fin-stmt-body"></div>';
              html += '<div class="fin-stmt-foot">' + (IS_US ? "단위: 매출·영업이익·순이익(백만 달러 $M), 이익률·ROE·부채비율(%), PER·PBR(배) · SEC EDGAR 10-K + Naver 해외주식" : "단위: 매출·영업이익·순이익(억원), 이익률·ROE·부채비율(%), PER·PBR(배) · (E)는 컨센서스 추정") + "</div>";
            }
            html += "</div>";
          }
        }

        if (d.rebound_checks) {
          html += '<div class="check-sec"><h3><span>기술 조건 근거 (일봉 기준)</span>' + rebBadgeHtml(d) + "</h3>" + renderChecklist(d.rebound_checks) + "</div>";
        }
        if (d.fin_checks) {
          var finPeriodLabel = d.fin_period
            ? (d.fin_period + " " + (d.fin_basis || ""))
            : (d.fin_status === "collected" ? "기간 미확인" : "");
          var finSub = finPeriodLabel ? ' <span class="mono muted" style="font-size:11px;font-weight:500;">(' + escapeHtml(finPeriodLabel.trim()) + ")</span>" : "";
          html += '<div class="check-sec"><h3><span>재무 건전성 근거' + finSub + "</span>" + finBadgeHtml(d) + "</h3>" + renderChecklist(d.fin_checks) + "</div>";
        }

        // 관련 시황·종목 뉴스
        var usRc = encodeURIComponent(d.reuters_code || d.code);
        var usYahooSym = encodeURIComponent(String(d.code || "").replace(".", "-"));
        var newsMoreHref = IS_US
          ? ("https://m.stock.naver.com/worldstock/stock/" + usRc + "/news")
          : ("https://finance.naver.com/item/news.naver?code=" + encodeURIComponent(d.code));
        html += '<div class="check-sec" id="drawer-briefing-sec">';
        html += '<h3><span>📰 관련 시황 · 종목 뉴스</span><a class="drawer-news-more" href="' + newsMoreHref + '" target="_blank" rel="noopener noreferrer">' + (IS_US ? "네이버 해외뉴스 ↗" : "네이버 종목 뉴스 ↗") + "</a></h3>";
        html += '<div id="drawer-briefing-match" class="muted" style="font-size:var(--fs-xs);">오늘 브리핑·이슈 연관 기사 대조 중…</div>';
        html += "</div>";

        // P0-7: Only render dynamic live news section when backed by live Flask server
        if (!IS_STATIC) {
          html += '<div class="check-sec"><h3><span>실시간 종목 최신 뉴스</span></h3><div id="drawer-news" class="muted" style="font-size:var(--fs-xs);">조회 중…</div></div>';
        }

        // P0-9: External links (KR vs US)
        html += '<div class="ext-links">';
        var tvUrl = IS_US
          ? ("https://kr.tradingview.com/chart/?symbol=" + tvSymbolFor(d))
          : ("https://kr.tradingview.com/chart/?symbol=KRX:" + encodeURIComponent(d.code));
        html += '<a href="' + tvUrl + '" target="_blank" rel="noopener noreferrer">트레이딩뷰 차트 ↗</a>';
        if (IS_US) {
          var secUrl = d.cik
            ? ("https://www.sec.gov/edgar/browse/?CIK=" + encodeURIComponent(d.cik))
            : ("https://www.sec.gov/edgar/searchedgar/companysearch");
          html += '<a href="' + secUrl + '" target="_blank" rel="noopener noreferrer">SEC 공시 ↗</a>';
          html += '<a href="https://finance.yahoo.com/quote/' + usYahooSym + '" target="_blank" rel="noopener noreferrer">Yahoo Finance ↗</a>';
          html += '<a href="https://finviz.com/quote.ashx?t=' + encodeURIComponent(d.code) + '" target="_blank" rel="noopener noreferrer">Finviz ↗</a>';
          html += '<a href="https://m.stock.naver.com/worldstock/stock/' + usRc + '/total" target="_blank" rel="noopener noreferrer">네이버 해외주식 ↗</a>';
        } else {
          html += '<a href="https://finance.naver.com/item/news.naver?code=' + encodeURIComponent(d.code) + '" target="_blank" rel="noopener noreferrer">네이버 뉴스 ↗</a>';
          html += '<a href="https://tossinvest.com/stocks/A' + encodeURIComponent(d.code) + '/overview" target="_blank" rel="noopener noreferrer">토스증권 종목정보 ↗</a>';
          html += '<a href="https://finance.naver.com/item/main.naver?code=' + encodeURIComponent(d.code) + '" target="_blank" rel="noopener noreferrer">네이버증권 ↗</a>';
          html += '<a href="https://dart.fss.or.kr/dsab007/main.do?option=corp" target="_blank" rel="noopener noreferrer">DART 공시 ↗</a>';
        }
        html += "</div>";

        html += '<p class="muted" style="margin-top:16px;font-size:var(--fs-3xs);">기준일: ' + escapeHtml(d.as_of || "-") + " · 관측 봉 수: " + fmtInt(d.bars_count) + "봉 · 본 화면은 교육·참고 정보이며 <b>투자 권유가 아닙니다.</b></p>";

        body.innerHTML = html;

        // Touch/click + keyboard toggle for drawer RSI(14) explanation tile (single delegated outside-close listener)
        var drawerRsiTile = body.querySelector(".surge-diag-tip");
        if (drawerRsiTile) {
          function toggleDrawerRsi(e) {
            e.stopPropagation();
            var isVisuallyOpen = drawerRsiTile.classList.contains("tip-open");
            if (isVisuallyOpen) {
              drawerRsiTile.classList.remove("tip-open");
              drawerRsiTile.classList.add("tip-closed");
              drawerRsiTile.setAttribute("aria-expanded", "false");
            } else {
              drawerRsiTile.classList.remove("tip-closed");
              drawerRsiTile.classList.add("tip-open");
              drawerRsiTile.setAttribute("aria-expanded", "true");
            }
          }
          drawerRsiTile.addEventListener("click", toggleDrawerRsi);
          drawerRsiTile.addEventListener("pointerenter", function () {
            drawerRsiTile.classList.remove("tip-closed");
          });
          drawerRsiTile.addEventListener("focus", function () {
            if (!drawerRsiTile.classList.contains("tip-closed")) {
              drawerRsiTile.setAttribute("aria-expanded", "true");
            }
          });
          drawerRsiTile.addEventListener("blur", function () {
            drawerRsiTile.classList.remove("tip-closed");
            drawerRsiTile.classList.remove("tip-open");
            drawerRsiTile.setAttribute("aria-expanded", "false");
          });
          drawerRsiTile.addEventListener("keydown", function (e) {
            if (e.key === "Enter" || e.key === " ") {
              e.preventDefault();
              toggleDrawerRsi(e);
            } else if (e.key === "Escape") {
              if (drawerRsiTile.classList.contains("tip-open") || !drawerRsiTile.classList.contains("tip-closed")) {
                e.preventDefault();
                e.stopPropagation();
                drawerRsiTile.classList.remove("tip-open");
                drawerRsiTile.classList.add("tip-closed");
                drawerRsiTile.setAttribute("aria-expanded", "false");
              }
            }
          });
        }
        if (!body._krxRsiOutsideBound) {
          body._krxRsiOutsideBound = true;
          body.addEventListener("click", function (e) {
            var tipEl = body.querySelector(".surge-diag-tip.tip-open");
            if (tipEl && !tipEl.contains(e.target)) {
              tipEl.classList.remove("tip-open");
              tipEl.classList.remove("tip-closed");
              tipEl.setAttribute("aria-expanded", "false");
            }
          });
        }

        // Bind interactive annual/quarter financial statement table + term explanations inside drawer
        (function initDrawerFinStatement() {
          var sec = document.getElementById("drawer-fin-stmt-sec");
          if (!sec) return;
          var FIN_TERM_GUIDE = {
            "매출액": { title: "매출액 (총매출)", desc: "기업이 본업으로 제품·서비스를 팔아 올린 전체 매출 규모입니다.", tip: "매년·분기마다 꾸준히 성장하는지 외형 추세를 확인하세요." },
            "영업이익": { title: "영업이익 (본업 이익)", desc: "매출총이익에서 인건비·임차료·마케팅비 등 판매비와관리비를 뺀 본업 영업 성과입니다.", tip: "기업의 본업 수익력을 보는 핵심 지표로, 흑자 유지·개선 여부가 중요합니다." },
            "당기순이익": { title: "당기순이익 (회계상 순이익)", desc: "영업이익에 이자·환율·법인세·영업외손익을 모두 반영한 회계상 최종 순이익입니다.", tip: "실제 현금흐름과는 다를 수 있으며, 파란색(-) 적자 지속 시 영업외 요인도 함께 보세요." },
            "영업이익률": { title: "영업이익률 (영업이익 ÷ 매출액)", desc: "매출 대비 본업에서 남는 이익 비중(%)입니다.", tip: "같은 업종 평균보다 높고 안정적으로 유지될수록 본업 마진과 경쟁력이 높습니다." },
            "ROE": { title: "ROE (자기자본이익률)", desc: "평균 자기자본 대비 당기순이익 비율(%)로 주주 자본의 수익 효율을 보여줍니다.", tip: "업종 특성과 부채 수준을 함께 비교해야 하며, 본 데스크 기본 재무 기준은 5% 이상입니다." },
            "ROA": { title: "ROA (총자산순이익률)", desc: "총자산 대비 당기순이익 비율(%)로 부채를 포함한 전체 자산의 수익 창출 효율을 나타냅니다.", tip: "자기자본 변동이 큰 기업에서 ROE의 보조 지표로 활용하며, 5% 이상을 양호한 수준으로 봅니다." },
            "부채비율": { title: "부채비율 (총부채 ÷ 자기자본)", desc: "자기자본 대비 차입금·매입채무 등 총부채의 비율(%)입니다.", tip: "업종 평균 대비 과도한지 확인하세요. 200% 초과는 부담 주의, 음수(-) 또는 '자본잠식'은 자기자본 음수 신호입니다." },
            "PER": { title: "PER (주가수익비율)", desc: "현재 주가가 주당순이익(EPS)의 몇 배인지 나타내는 대표적인 상대가치 지표입니다.", tip: "업종 평균·과거 추이와 비교해 주가 수준을 가늠하며, 최근 적자(EPS 음수) 기업은 미산출입니다." },
            "PBR": { title: "PBR (주가순자산비율)", desc: "현재 주가가 주당 장부상 순자산(BPS)의 몇 배인지 나타냅니다.", tip: "장부 가치는 실제 청산가치와 다를 수 있으므로, 1배 미만이라도 ROE·수익성과 함께 판단하세요." },
            "EPS": { title: "EPS (주당순이익)", desc: "최근 결산(또는 직전 4분기 합산) 지배주주 귀속 순이익을 가중평균주식수로 나눈 1주당 이익(" + (IS_US ? "달러 $" : "원") + ")입니다.", tip: "음수(-)면 최근 적자 상태이며, 꾸준히 증가할수록 이익 체력이 개선됨을 뜻합니다." },
            "BPS": { title: "BPS (주당순자산)", desc: "지배주주 지분 순자산을 자기주식 제외 유통주식수로 나눈 1주당 장부상 자산 가치(" + (IS_US ? "달러 $" : "원") + ")입니다.", tip: "현재 주가와 비교해 자산 대비 주가 수준(PBR = 주가 ÷ BPS)을 판단하는 기준이 됩니다." },
            "배당률": { title: "배당수익률", desc: "현재 주가 기준 예상 시가배당률(현재 밸류) 또는 결산기 말 주가 기준 배당수익률(연간 지표)입니다.", tip: "0.00%는 무배당이거나 소수점 반올림으로 0%에 가까운 경우이며, 배당 지속성을 함께 보세요." },
            "배당수익률": { title: "배당수익률", desc: "현재 주가 기준 예상 시가배당률(현재 밸류) 또는 결산기 말 주가 기준 배당수익률(연간 지표)입니다.", tip: "0.00%는 무배당이거나 소수점 반올림으로 0%에 가까운 경우이며, 배당 지속성을 함께 보세요." },
            "외인비율": { title: "외국인 지분율", desc: "전체 상장주식 중 외국인 투자자가 보유한 비중(%)입니다.", tip: "외국인 수급이 중요한 대형·주도주에서 보유 비중 추이를 참고합니다." },
          };

          var tipBox = document.getElementById("drawer-fin-tip");
          var glossBtn = document.getElementById("drawer-fin-gloss-btn");
          var glossPanel = document.getElementById("drawer-fin-glossary");

          function showFinTerm(termKey, activeEl) {
            var info = FIN_TERM_GUIDE[termKey];
            if (!info || !tipBox) return;
            tipBox.classList.add("has-term");
            tipBox.innerHTML =
              '<div class="fin-tip-title">' + escapeHtml(info.title) + "</div>" +
              '<div class="fin-tip-desc">' + escapeHtml(info.desc) + "</div>" +
              '<div class="fin-tip-point">✓ ' + escapeHtml(info.tip) + "</div>";
            sec.querySelectorAll(".is-term-active").forEach(function (el) { el.classList.remove("is-term-active"); });
            if (activeEl) activeEl.classList.add("is-term-active");
          }

          if (glossBtn && glossPanel) {
            var termOrder = IS_US
              ? ["매출액", "영업이익", "당기순이익", "영업이익률", "ROE", "ROA", "부채비율", "PER", "PBR", "배당률"]
              : ["매출액", "영업이익", "당기순이익", "영업이익률", "ROE", "ROA", "부채비율", "PER", "PBR", "EPS", "BPS", "배당률", "외인비율"];
            glossPanel.innerHTML = termOrder.map(function (k) {
              var g = FIN_TERM_GUIDE[k];
              return '<div class="fin-gloss-item"><b>' + escapeHtml(g.title) + "</b><span>" + escapeHtml(g.desc) + " " + escapeHtml(g.tip) + "</span></div>";
            }).join("");
            glossBtn.addEventListener("click", function () {
              var opening = glossPanel.hidden;
              glossPanel.hidden = !opening;
              glossBtn.classList.toggle("active", opening);
              glossBtn.setAttribute("aria-expanded", opening ? "true" : "false");
            });
          }

          function bindTermTriggers(container) {
            container.querySelectorAll("[data-fin-term]").forEach(function (el) {
              var k = el.getAttribute("data-fin-term");
              el.addEventListener("mouseenter", function () { showFinTerm(k, el); });
              el.addEventListener("focus", function () { showFinTerm(k, el); });
              el.addEventListener("click", function () { showFinTerm(k, el); });
            });
          }
          bindTermTriggers(sec);

          var host = document.getElementById("drawer-fin-stmt-body");
          var stmt = d.fin_statement;
          if (!host || !stmt) return;
          var ROW_META = [
            ["매출액", "매출액", "int", false],
            ["영업이익", "영업이익", "int", true],
            ["당기순이익", "당기순이익", "int", true],
            ["영업이익률", "영업이익률", "pct", true],
            ["ROE", "ROE", "pct", true],
            ["ROA", "ROA", "pct", true],
            ["부채비율", "부채비율", "pct", true],
            ["PER", "PER", "mul", false],
            ["PBR", "PBR", "mul", false],
            ["배당수익률", "배당률", "pct", false],
          ];
          function fmtFinCell(val, kind) {
            if (val === null || val === undefined || isNaN(val)) return '<span class="muted">—</span>';
            var n = Number(val);
            if (kind === "int") return fmtInt(n);
            if (kind === "pct") return n.toFixed(1) + "%";
            if (kind === "mul") return (n <= 0 ? "—" : (n >= 100 ? n.toFixed(0) : (n < 10 ? n.toFixed(2) : n.toFixed(1))) + "x");
            return String(val);
          }
          function renderFinPeriod(kind) {
            var block = stmt[kind];
            if (!block || !block.cols || !block.cols.length) return;
            var cols = block.cols;
            var rows = block.rows || {};
            var ths = '<th>항목</th>' + cols.map(function (c) {
              var estTag = c.est ? '<span class="fin-est-tag">(E)</span>' : "";
              return '<th class="num">' + escapeHtml(c.title) + estTag + "</th>";
            }).join("");
            var trs = [];
            ROW_META.forEach(function (rm) {
              var arr = rows[rm[0]];
              if (!Array.isArray(arr)) return;
              var tds = arr.map(function (v) {
                var negCls = (rm[3] && v !== null && v !== undefined && Number(v) < 0) ? " down" : "";
                var strongCls = (rm[0] === "매출액" || rm[0] === "영업이익") ? " fin-strong" : "";
                return '<td class="num mono' + negCls + strongCls + '">' + fmtFinCell(v, rm[2]) + "</td>";
              }).join("");
              trs.push(
                '<tr><th scope="row">' +
                  '<button type="button" class="fin-term-btn" data-fin-term="' + escapeHtml(rm[0]) + '">' +
                    escapeHtml(rm[1]) + '<span class="fin-q-mini" aria-hidden="true">?</span>' +
                  "</button>" +
                "</th>" + tds + "</tr>"
              );
            });
            host.innerHTML = '<table class="fin-stmt-tbl"><thead><tr>' + ths + "</tr></thead><tbody>" + trs.join("") + "</tbody></table>";
            bindTermTriggers(host);
          }
          var initialPeriod = (stmt.annual && stmt.annual.cols && stmt.annual.cols.length) ? "annual" : "quarter";
          renderFinPeriod(initialPeriod);
          var tabs = sec.querySelectorAll("[data-fin-period]");
          tabs.forEach(function (btn) {
            btn.addEventListener("click", function () {
              var p = btn.getAttribute("data-fin-period");
              tabs.forEach(function (b) { b.classList.toggle("active", b === btn); });
              renderFinPeriod(p);
            });
          });
        })();

        // Bind interactive TradingView-style multi-pane indicator chart & race-safe timeframe switcher
        var svgHost = document.getElementById("drawer-chart-svg");
        var tfStrip = document.getElementById("drawer-tf-strip");
        var chartCache = { day: d.chart || [] };
        var stockTitle = (d.name || "") + " (" + d.code + ")";
        var refResetTimer = null;

        function fmtNowHms() {
          var now = new Date();
          var hh = String(now.getHours()).padStart(2, "0");
          var mm = String(now.getMinutes()).padStart(2, "0");
          var ss = String(now.getSeconds()).padStart(2, "0");
          return hh + ":" + mm + ":" + ss;
        }

        function refreshDrawerLive(onBarsUpdated) {
          var btn = document.getElementById("drawer-refresh");
          var lbl = btn ? btn.querySelector(".dr-ref-label") : null;
          if (refResetTimer) { clearTimeout(refResetTimer); refResetTimer = null; }
          if (btn) {
            btn.disabled = true;
            btn.classList.add("is-spinning");
            if (lbl) lbl.textContent = "갱신 중";
          }

          var tf = activeDrawerTf || "day";
          var ts = Date.now();
          chartReqSeq += 1;
          var reqId = chartReqSeq;
          if (chartAbort) { try { chartAbort.abort(); } catch (e) {} chartAbort = null; }
          var ctrl = typeof AbortController !== "undefined" ? new AbortController() : null;
          chartAbort = ctrl;

          function finishBtn(ok) {
            if (!btn || activeDrawerCode !== d.code) return;
            btn.classList.remove("is-spinning");
            if (lbl) lbl.textContent = ok ? "✓ 갱신" : "실패";
            refResetTimer = setTimeout(function () {
              if (!btn) return;
              btn.disabled = false;
              var l2 = btn.querySelector(".dr-ref-label");
              if (l2) l2.textContent = "갱신";
            }, 1800);
          }

          if (!IS_STATIC) {
            delete chartCache[tf];
            var pChart = fetchJson(
              API_PREFIX + "/stock/" + encodeURIComponent(d.code) + "/chart?tf=" + encodeURIComponent(tf) + "&t=" + ts,
              Object.assign({ cache: "no-store" }, ctrl ? { signal: ctrl.signal } : {})
            ).then(function (cr) {
              if (reqId !== chartReqSeq || activeDrawerCode !== d.code) return null;
              var bars = cr && cr.bars ? cr.bars : [];
              if (bars.length) {
                chartCache[tf] = bars;
                // Codex 6.3 R4 P0-2 & P0-3: Sync drawer header price, daily % (holding >35% unadjusted jumps), and honest live timestamp/source
                if (tf === "day") {
                  var lb = bars[bars.length - 1];
                  var pb = bars.length >= 2 ? bars[bars.length - 2] : null;
                  var hasOff = (lb.chg !== undefined && lb.chg !== null && isFinite(Number(lb.chg)));
                  var rawFreshChg = (pb && pb.c) ? ((lb.c - pb.c) / pb.c) * 100 : null;
                  var isJumpHold = (!hasOff && rawFreshChg !== null && Math.abs(rawFreshChg) > 35);
                  var freshChg = hasOff ? Number(lb.chg) : rawFreshChg;
                  var pEl = document.getElementById("drawer-price-val");
                  var cEl = document.getElementById("drawer-chg1d-val");
                  var mEl = document.getElementById("drawer-price-meta");
                  if (pEl && lb.c) pEl.textContent = fmtPrice(lb.c, true);
                  if (cEl) {
                    if (isJumpHold) {
                      cEl.textContent = "1일 보류";
                      cEl.className = "mono muted";
                    } else if (freshChg !== null) {
                      cEl.textContent = "1일 " + fmtPct(freshChg, true, 2);
                      cEl.className = "mono " + (freshChg > 0 ? "up" : (freshChg < 0 ? "down" : "muted"));
                    }
                  }
                  if (mEl) {
                    var srcNow = isJumpHold ? "당일 등락 보류(급변동)" : (hasOff ? "당일 등락 KRX 공식" : "당일 등락 일봉 계산");
                    // Codex 6.3 R5 P1-B: Honestly label response time vs bar trade date instead of claiming live quote observation time
                    mEl.textContent = "응답 확인 " + fmtNowHms() + " · 일봉 기준일 " + escapeHtml(lb.d || d.as_of || "-") + " · " + srcNow + " · 기술 점수는 원장 기준(" + escapeHtml(d.as_of || "-") + ")";
                  }
                }
                // Codex 6.3 R5 P1-C: Re-evaluate 60-bar discontinuity dynamically on refreshed bars instead of freezing stale d.has_price_discontinuity
                var freshDisc = (window.KrxTvChart && typeof window.KrxTvChart.hasPriceDiscontinuity === "function")
                  ? (bars.length > 60
                      ? window.KrxTvChart.hasPriceDiscontinuity(bars)
                      : Boolean(window.KrxTvChart.hasPriceDiscontinuity(bars) || (tf === "day" && bars.length === (d.chart || []).length && d.has_price_discontinuity)))
                  : Boolean(d.has_price_discontinuity);
                mountDrawerChart(bars, tf, "갱신 " + fmtNowHms(), freshDisc);
                if (typeof onBarsUpdated === "function") onBarsUpdated(bars, { discontinuity: freshDisc });
                return bars;
              }
              return null;
            }).catch(function () { return null; });

            var pNews = fetchJson(API_PREFIX + "/stock/" + encodeURIComponent(d.code) + "/news?t=" + ts, { cache: "no-store" })
              .then(function (nr) {
                if (activeDrawerCode !== d.code) return;
                var box = document.getElementById("drawer-news");
                if (!box) return;
                var items = (nr && nr.items) || [];
                if (!items.length) return;
                box.innerHTML = '<ul class="news-list">' + items.map(function (n) {
                  return '<li class="news-item"><a href="' + escapeHtml(safeHttpUrl(n.url || n.link)) + '" target="_blank" rel="noopener noreferrer">' + escapeHtml(n.title) + '</a><div class="news-meta"><span>' + escapeHtml(n.press || n.source || "") + "</span><span>" + escapeHtml(n.published || "") + "</span></div></li>";
                }).join("") + "</ul>";
              })
              .catch(function () {});

            var pMacro = fetchJson(API_PREFIX + "/live-macro?t=" + ts, { cache: "no-store" })
              .then(function (m) {
                if (m && m.ok !== false && (m.valid_count === undefined || m.valid_count > 0)) {
                  applyLiveMacroDom(m);
                }
              })
              .catch(function () {});

            return Promise.all([pChart, pNews, pMacro]).then(function (res) {
              var ok = Boolean(res[0] && res[0].length);
              finishBtn(ok);
              return res[0];
            });
          } else {
            // Codex 6.3 R5/R6/R7 P0-C/P0-2/P1: Stage snapshot + detail shard + stocks (when loaded, in-flight, or cmdk open)
            // atomically BEFORE committing or reporting success, and re-render open search results in the same generation.
            var myEpoch = ++refreshEpoch;
            manualRefreshInFlight += 1;
            var bkt = detailBucket(d.code);
            if (typeof runPublicRefresh === "function") runPublicRefresh(false);
            var pFresh = fetchJson(API_PREFIX + "/snapshot.json?t=" + ts, { cache: "no-store" })
              .then(function (snap) {
                if (!hasValidSnapshotTag(snap)) throw new Error("invalid snapshot");
                var nextStrict = Boolean(snap && snap.meta && snap.meta.release_tag);
                var nextTag = extractReleaseTag(snap);
                var cmdkEl = document.getElementById("cmdk");
                var cmdkOpen0 = Boolean(cmdkEl && !cmdkEl.hidden);
                // Codex 6.3 R8 P1-1: Always include list-dependent screener tabs (all/watchlist/surge-ETF/ETN) even if an earlier initial list load was aborted mid-flight!
                var needIdx0 = Boolean(state.allStocks || allStocksInFlightCount > 0 || cmdkOpen0 || screenerTabNeedsAllStocks());
                var pShard = fetchJson(API_PREFIX + "/details/" + bkt + ".json" + releaseQueryFor(nextTag, ts), { cache: "no-store" });
                var pIdx = needIdx0
                  ? fetchJson(API_PREFIX + "/stocks.json" + releaseQueryFor(nextTag, ts), { cache: "no-store" })
                  : Promise.resolve(null);
                return Promise.all([pShard, pIdx]).then(function (pair) {
                  var map = pair[0];
                  var idxRes = pair[1];
                  if (myEpoch !== refreshEpoch || activeDrawerCode !== d.code) return null;
                  var fresh = map && map[d.code];
                  if (!fresh || !fresh.chart || !fresh.chart.length) return null;
                  if (!isPayloadTagCompatible(fresh.release_tag, nextTag, nextStrict)) return null;
                  var cmdkOpenNow = Boolean(cmdkEl && !cmdkEl.hidden);
                  var needLateIdx = !idxRes && Boolean(
                    (state.allStocks && state.allStocksTag !== nextTag) ||
                    allStocksInFlightCount > 0 ||
                    cmdkOpenNow ||
                    screenerTabNeedsAllStocks()
                  );
                  var pFinalIdx = needLateIdx
                    ? fetchJson(API_PREFIX + "/stocks.json" + releaseQueryFor(nextTag, ts), { cache: "no-store" })
                    : Promise.resolve(idxRes);
                  return pFinalIdx.then(function (finalIdx) {
                    if (myEpoch !== refreshEpoch || activeDrawerCode !== d.code) return null;
                    if (needIdx0 || needLateIdx) {
                      if (!isValidStocksPayload(finalIdx, snap, nextTag)) {
                        return null;
                      }
                    }
                    state.snapshot = snap;
                    state.releaseTagStrict = nextStrict;
                    if (nextTag) state.releaseTag = nextTag;
                    allStocksReqSeq += 1;
                    if (finalIdx && isValidStocksPayload(finalIdx, snap, nextTag)) {
                      state.allStocks = finalIdx.items;
                      state.allStocksTag = finalIdx.release_tag || state.releaseTag;
                      state.allStocksStatus = "ready";
                      allStocksPromise = null;
                    } else if (state.allStocks && state.allStocksTag !== state.releaseTag) {
                      state.allStocks = null;
                      state.allStocksTag = "";
                      state.allStocksStatus = "idle";
                      allStocksPromise = null;
                    }
                    state.detailShards = {};
                    state.detailShards[bkt] = map || {};
                    state.featuredDetails = null;
                    if (document.getElementById("screener-root")) renderScreener();
                    if (typeof rerenderOpenCmdk === "function") rerenderOpenCmdk();
                    if (typeof onBarsUpdated === "function") {
                      onBarsUpdated(fresh.chart, { discontinuity: Boolean(fresh.has_price_discontinuity) });
                    }
                    openStockDrawer(d.code, null, { forceNoStore: false });
                    return fresh.chart;
                  });
                });
              })
              .catch(function () { return null; });
            return pFresh.then(function (bars) {
              manualRefreshInFlight = Math.max(0, manualRefreshInFlight - 1);
              if (!bars && myEpoch === refreshEpoch && (!state.allStocks || state.allStocksTag !== state.releaseTag)) {
                allStocksPromise = null;
                state.allStocksStatus = "error";
                if (document.getElementById("screener-root") && screenerTabNeedsAllStocks()) {
                  renderScreener();
                }
              }
              finishBtn(Boolean(bars && bars.length));
              return bars;
            });
          }
        }

        function mountDrawerChart(bars, tfKey, timeNote, discOverride) {
          if (!svgHost) return;
          var pTag = document.getElementById("drawer-chart-period");
          if (pTag && bars && bars.length) {
            var staticSuffix = IS_STATIC ? " · 공개판 일봉 전용" : "";
            var noteSuffix = timeNote ? (" · " + timeNote) : "";
            pTag.textContent = (TF_LABELS[tfKey] || tfKey) + " · " + bars.length + "봉" + staticSuffix + noteSuffix;
          }
          var effDisc;
          if (typeof discOverride === "boolean") {
            effDisc = discOverride;
          } else if (tfKey === "day" && bars === d.chart) {
            effDisc = Boolean(d.has_price_discontinuity);
          } else if (window.KrxTvChart && typeof window.KrxTvChart.hasPriceDiscontinuity === "function") {
            effDisc = bars.length > 60
              ? window.KrxTvChart.hasPriceDiscontinuity(bars)
              : Boolean(window.KrxTvChart.hasPriceDiscontinuity(bars) || (tfKey === "day" && d.has_price_discontinuity));
          } else {
            effDisc = Boolean(d.has_price_discontinuity);
          }
          if (window.KrxTvChart && typeof window.KrxTvChart.mount === "function") {
            window.KrxTvChart.mount(svgHost, bars, {
              tfLabel: TF_LABELS[tfKey] || tfKey,
              stockTitle: stockTitle,
              discontinuity: effDisc,
              onExpand: window.KrxTvChart.openExpandModal,
              onRefresh: refreshDrawerLive,
            });
          } else {
            svgHost.innerHTML = '<div class="chart-readout" id="drawer-chart-readout"></div>' + renderCandleSvg(bars, tfKey);
            bindChartInteraction(svgHost, bars, tfKey);
          }
        }

        var drawerRefBtn = document.getElementById("drawer-refresh");
        if (drawerRefBtn) {
          drawerRefBtn.onclick = function () { refreshDrawerLive(); };
        }

        if (svgHost && d.chart && d.chart.length) {
          mountDrawerChart(d.chart, "day");
        }
        if (tfStrip && svgHost && !IS_STATIC) {
          tfStrip.addEventListener("click", function (ev) {
            var btn = ev.target.closest("[data-tf]");
            if (!btn) return;
            var tf = btn.getAttribute("data-tf");
            if (!tf) return;

            // P0-5: Increment request generation & abort in-flight request immediately
            chartReqSeq += 1;
            var reqId = chartReqSeq;
            activeDrawerTf = tf;
            if (chartAbort) { try { chartAbort.abort(); } catch (e) {} chartAbort = null; }

            tfStrip.querySelectorAll(".tf-btn").forEach(function (b) {
              b.classList.toggle("active", b === btn);
            });
            var pTag = document.getElementById("drawer-chart-period");
            if (pTag) pTag.textContent = (TF_LABELS[tf] || tf) + " · 불러오는 중…";

            if (chartCache[tf] && chartCache[tf].length) {
              mountDrawerChart(chartCache[tf], tf);
              return;
            }

            // Clear stale previous timeframe immediately so old bars NEVER remain under new button
            svgHost.innerHTML = '<div class="chart-state">' + escapeHtml(TF_LABELS[tf] || tf) + " 데이터를 불러오는 중…</div>";

            var ctrl = typeof AbortController !== "undefined" ? new AbortController() : null;
            chartAbort = ctrl;
            fetchJson(
              API_PREFIX + "/stock/" + encodeURIComponent(d.code) + "/chart?tf=" + encodeURIComponent(tf),
              ctrl ? { signal: ctrl.signal } : undefined
            )
              .then(function (cr) {
                if (reqId !== chartReqSeq || activeDrawerCode !== d.code || activeDrawerTf !== tf) return;
                var bars = cr.bars || [];
                chartCache[tf] = bars;
                if (!bars.length) {
                  svgHost.innerHTML = '<div class="chart-state">선택한 주기(' + escapeHtml(TF_LABELS[tf] || tf) + ") 데이터가 없습니다.</div>";
                  if (pTag) pTag.textContent = (TF_LABELS[tf] || tf) + " · 데이터 없음";
                  return;
                }
                mountDrawerChart(bars, tf);
              })
              .catch(function (err) {
                if (err && err.name === "AbortError") return;
                if (reqId !== chartReqSeq || activeDrawerCode !== d.code || activeDrawerTf !== tf) return;
                svgHost.innerHTML = '<div class="chart-state">선택한 주기(' + escapeHtml(TF_LABELS[tf] || tf) + ") 조회에 실패했습니다.</div>";
                if (pTag) pTag.textContent = (TF_LABELS[tf] || tf) + " · 조회 실패";
              });
          });
        }

        // Match today's briefing (hot_topics / news / youtube) against stock name or sector keywords (works on BOTH static & localhost)
        ensureBriefing()
          .then(function (br) {
            if (thisDrawerReq !== drawerReqSeq) return;
            var mBox = document.getElementById("drawer-briefing-match");
            if (!mBox) return;
            var nm = String(d.name || "").trim();
            var nmLow = nm.toLowerCase();
            var secRaw = String(d.sector || "").trim();
            var stopWords = { "기타": 1, "제조": 1, "서비스": 1, "지주": 1, "일반": 1, "관련": 1 };
            var secTokens = secRaw.split(/[·/\s,]+/).filter(function (tok) {
              return tok && tok.length >= 2 && !stopWords[tok];
            });

            function escapeRx(s) {
              return String(s).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
            }

            function matchNeedle(hay, needle, strictName) {
              if (!needle) return false;
              if (strictName) {
                // Codex P1-6 & 6.3 P1: Prevent "한화" -> "한화오션", "SK" -> "SK하이닉스", "LG" -> "LG에너지솔루션"
                var rx = new RegExp(
                  "(^|[^가-힣a-z0-9])" +
                  escapeRx(needle) +
                  "(?=$|[^가-힣a-z0-9]|(?:은|는|이|가|을|를|의|도|와|과|에|로|만|서|까지|부터)(?=$|[^가-힣]))",
                  "i"
                );
                return rx.test(hay);
              }
              if (/^[a-z0-9]+$/i.test(needle)) {
                return new RegExp("(^|[^a-z0-9])" + escapeRx(needle) + "([^a-z0-9]|$)", "i").test(hay);
              }
              return hay.indexOf(needle) >= 0;
            }

            function collectMatches(needles, headlineOnly, strictName) {
              if (!needles.length) return { topics: [], news: [] };
              var topics = [];
              (br.hot_topics || []).forEach(function (tp, idx) {
                var parts = headlineOnly
                  ? [tp.topic, tp.headline]
                  : [tp.topic, tp.headline, tp.overview].concat(tp.facts || []);
                var hay = parts.join(" ").toLowerCase();
                var hit = needles.some(function (k) { return matchNeedle(hay, k, strictName); });
                if (hit) topics.push({ idx: idx, tp: tp });
              });
              var news = [];
              var seenUrl = {};
              (br.news || []).forEach(function (n) {
                var hay = ((n.title || "") + " " + (n.topic || "")).toLowerCase();
                if (needles.some(function (k) { return matchNeedle(hay, k, strictName); })) {
                  var u = String(n.url || n.title || "");
                  if (!seenUrl[u]) {
                    seenUrl[u] = 1;
                    news.push(n);
                  }
                }
              });
              return { topics: topics.slice(0, 2), news: news.slice(0, 4) };
            }

            var direct = nmLow.length >= 2 ? collectMatches([nmLow], false, true) : { topics: [], news: [] };
            var isSectorFallback = false;
            var matched = direct;
            if (!direct.topics.length && !direct.news.length && secTokens.length) {
              var secNeedles = secTokens.map(function (t) { return t.toLowerCase(); });
              var secHit = collectMatches(secNeedles, true, false);
              if (secHit.topics.length || secHit.news.length) {
                matched = { topics: secHit.topics.slice(0, 2), news: secHit.news.slice(0, 3) };
                isSectorFallback = true;
              }
            }

            if (!matched.topics.length && !matched.news.length) {
              mBox.innerHTML =
                '<div class="drawer-match-empty">오늘 아침 전체 시황 브리핑(거시·5대 주요 이슈)에는 <b>' +
                escapeHtml(nm) +
                (IS_US
                  ? "</b> 개별 기사가 수록되지 않았습니다. 개별 실적·공시·급등 사유는 하단 <b>Yahoo Finance ↗</b> 또는 <b>SEC 공시 ↗</b>에서 바로 확인하세요.</div>"
                  : "</b> 개별 기사가 수록되지 않았습니다. 개별 공시·급등 사유는 위 <b>네이버 종목 뉴스 ↗</b> 또는 하단 DART 공시에서 바로 확인하세요.</div>");
              return;
            }

            var mHtml = "";
            if (isSectorFallback) {
              mHtml += '<div class="muted" style="font-size:11px;margin-bottom:6px;">종목 직접 기사 없음 · <b>' + escapeHtml(secRaw) + "</b> 업종 연관 오늘 시황</div>";
            }
            mHtml += '<div class="drawer-match-list">';
            matched.topics.forEach(function (row) {
              var tp = row.tp;
              var credTxt = tp.credibility ? ("신빙성 " + tp.credibility) : "미검수";
              mHtml +=
                '<button type="button" class="drawer-topic-btn" data-drawer-topic-idx="' + row.idx + '">' +
                  '<span class="topic-badge">오늘 브리핑 이슈 · ' + escapeHtml(tp.topic) + " (" + escapeHtml(credTxt) + ")</span>" +
                  '<span class="drawer-topic-hl">' + escapeHtml(tp.headline || tp.overview || "") + "</span>" +
                "</button>";
            });
            mHtml += "</div>";
            if (matched.news.length) {
              mHtml += '<ul class="news-list" style="margin-top:6px;">' + matched.news.map(function (n) {
                return '<li class="news-item"><a href="' + escapeHtml(safeHttpUrl(n.url)) + '" target="_blank" rel="noopener noreferrer">' + escapeHtml(n.title) + '</a><div class="news-meta"><span>' + escapeHtml(n.source || n.press || "뉴스") + "</span><span>" + escapeHtml(n.published || "") + "</span></div></li>";
              }).join("") + "</ul>";
            }
            mBox.innerHTML = mHtml;
            mBox.querySelectorAll("[data-drawer-topic-idx]").forEach(function (tbtn) {
              tbtn.addEventListener("click", function () {
                openTopicDrawer(Number(tbtn.getAttribute("data-drawer-topic-idx")));
              });
            });
          })
          .catch(function () {
            if (thisDrawerReq !== drawerReqSeq) return;
            var mBox = document.getElementById("drawer-briefing-match");
            if (mBox) {
              mBox.innerHTML = IS_US
                ? '<div class="drawer-match-empty">개별 종목 기사와 공시는 하단 <b>Yahoo Finance ↗</b> 또는 <b>SEC 공시 ↗</b>에서 바로 확인하세요.</div>'
                : '<div class="drawer-match-empty">개별 종목 기사와 공시는 위 <b>네이버 종목 뉴스 ↗</b> 또는 하단 DART 링크에서 바로 확인하세요.</div>';
            }
          });

        if (!IS_STATIC) {
          fetchJson(API_PREFIX + "/stock/" + encodeURIComponent(d.code) + "/news")
            .then(function (nr) {
              if (thisDrawerReq !== drawerReqSeq) return;
              var box = document.getElementById("drawer-news");
              if (!box) return;
              var items = nr.items || [];
              if (!items.length) {
                box.textContent = IS_US ? "최근 종목 뉴스가 없습니다. 위 네이버 해외뉴스·Yahoo Finance 링크에서 확인하세요." : "최근 종목 뉴스가 없습니다. 위 네이버증권·토스증권 링크에서 확인하세요.";
                return;
              }
              box.innerHTML = '<ul class="news-list">' + items.map(function (n) {
                return '<li class="news-item"><a href="' + escapeHtml(safeHttpUrl(n.url || n.link)) + '" target="_blank" rel="noopener noreferrer">' + escapeHtml(n.title) + '</a><div class="news-meta"><span>' + escapeHtml(n.press || n.source || "") + "</span><span>" + escapeHtml(n.published || "") + "</span></div></li>";
              }).join("") + "</ul>";
            })
            .catch(function () {
              if (thisDrawerReq !== drawerReqSeq) return;
              var box = document.getElementById("drawer-news");
              if (box) box.textContent = "상세 뉴스는 위 네이버증권·토스증권 링크에서 바로 확인하실 수 있습니다.";
            });
        }
      })
      .catch(function () {
        if (thisDrawerReq !== drawerReqSeq) return;
        titleEl.textContent = "종목 정보 없음";
        body.innerHTML = '<div class="muted" style="padding:28px 0;text-align:center;">해당 종목 상세 데이터를 찾지 못했습니다.</div>';
      });
  }

  function closeStockDrawer() {
    if (!drawerEl || !veilEl || !drawerEl.classList.contains("open")) return;
    chartReqSeq += 1;
    if (chartAbort) { try { chartAbort.abort(); } catch (e) {} chartAbort = null; }
    activeDrawerCode = null;
    drawerEl.classList.remove("open");
    veilEl.hidden = true;
    document.body.style.overflow = "";
    var watchBtn = document.getElementById("drawer-watch");
    if (watchBtn) watchBtn.style.display = "";
    var refBtn = document.getElementById("drawer-refresh");
    if (refBtn) {
      refBtn.style.display = "";
      refBtn.disabled = false;
      refBtn.classList.remove("is-spinning");
      refBtn.onclick = null;
    }
    // Codex 6.3 R6/R7 P2-1: Recover focus to the VISIBLE re-rendered button (#sc-cards on mobile card view, #sc-tbody on desktop table view)
    var closedCode = lastDrawerCode;
    var targetTrigger = null;
    if (
      lastDrawerTrigger &&
      typeof lastDrawerTrigger.focus === "function" &&
      !drawerEl.contains(lastDrawerTrigger) &&
      isVisibleDom(lastDrawerTrigger)
    ) {
      targetTrigger = lastDrawerTrigger;
    } else if (closedCode) {
      var safeCode = String(closedCode).replace(/[^0-9A-Za-z_-]/g, "");
      if (safeCode) {
        var prefSel = state.viewMode === "card"
          ? '#sc-cards [data-stock-btn="' + safeCode + '"]'
          : '#sc-tbody [data-stock-btn="' + safeCode + '"]';
        var prefBtn = document.querySelector(prefSel);
        if (prefBtn && !drawerEl.contains(prefBtn) && isVisibleDom(prefBtn)) {
          targetTrigger = prefBtn;
        } else {
          var candBtns = document.querySelectorAll('[data-stock-btn="' + safeCode + '"], [data-open-code="' + safeCode + '"]');
          for (var fi = 0; fi < candBtns.length; fi++) {
            if (!drawerEl.contains(candBtns[fi]) && isVisibleDom(candBtns[fi])) {
              targetTrigger = candBtns[fi];
              break;
            }
          }
        }
      }
    }
    if (!targetTrigger) {
      var fbBtn = document.getElementById("public-refresh-btn") || document.querySelector("main button, main a[href]");
      if (fbBtn && !drawerEl.contains(fbBtn) && isVisibleDom(fbBtn)) targetTrigger = fbBtn;
    }
    if (targetTrigger && typeof targetTrigger.focus === "function") {
      try { targetTrigger.focus(); } catch (e) {}
    }
    lastDrawerTrigger = null;
    lastDrawerCode = null;
  }

  /* ── 핫이슈 클릭 → 날짜·세대 일치 브리핑 + 미검수 정직 표기 드로어 (P0-6, P0-G, UI 4) ── */
  var briefingCache = {};
  function getBriefingUrl() {
    var root = document.getElementById("comic-root");
    var base = (root && root.getAttribute("data-briefing-url")) || (API_PREFIX + "/briefing.json");
    if (!IS_STATIC && base.indexOf("r=") < 0 && isStrictReleaseTag(state.releaseTag)) {
      base += (base.indexOf("?") >= 0 ? "&" : "?") + "r=" + encodeURIComponent(state.releaseTag);
    }
    return base;
  }

  function ensureBriefing() {
    var url = getBriefingUrl();
    if (briefingCache[url]) return Promise.resolve(briefingCache[url]);
    return fetchJson(url).then(function (d) {
      briefingCache[url] = d;
      return d;
    });
  }

  function openTopicDrawer(idx) {
    if (!drawerEl || !veilEl) return;
    lastDrawerTrigger = document.activeElement;
    veilEl.hidden = false;
    drawerEl.classList.add("open");
    document.body.style.overflow = "hidden";
    var titleEl = document.getElementById("drawer-title");
    var subEl = document.getElementById("drawer-sub");
    var body = document.getElementById("drawer-body");
    var watchBtn = document.getElementById("drawer-watch");
    if (watchBtn) watchBtn.style.display = "none";
    var refBtn = document.getElementById("drawer-refresh");
    if (refBtn) refBtn.style.display = "none";
    titleEl.textContent = "이슈 요약 불러오는 중…";
    subEl.textContent = "";
    body.innerHTML = '<div class="muted" style="padding:32px 0;text-align:center;">원문 기사 · 유튜브 요약과 신빙성 검수 결과를 불러오고 있습니다…</div>';
    var closeBtn = document.getElementById("drawer-close");
    if (closeBtn) closeBtn.focus();

    ensureBriefing().then(function (b) {
      var tp = (b.hot_topics || [])[idx];
      if (!tp) {
        body.innerHTML = '<div class="muted" style="padding:28px;text-align:center;">이슈 정보를 찾지 못했습니다.</div>';
        return;
      }
      // P0-6: NEVER fabricate '보통' when credibility is missing! Show honest '미검수'.
      var hasCred = Boolean(tp.credibility);
      var credLabel = hasCred ? ("신빙성 " + tp.credibility) : "미검수";
      var credCls = !hasCred ? "cred-unreviewed" : (tp.credibility === "높음" ? "cred-high" : (tp.credibility === "주의" ? "cred-warn" : "cred-mid"));
      titleEl.innerHTML = escapeHtml(tp.topic) + ' <span class="cred-pill ' + credCls + '" style="margin-left:6px;vertical-align:middle;">' + escapeHtml(credLabel) + "</span>";
      var newsByUrl = {};
      (b.news || []).forEach(function (n) {
        if (n && n.url) newsByUrl[String(n.url).trim()] = n;
      });
      var ytById = {};
      (b.youtube || []).forEach(function (v) {
        if (v && v.video_id) ytById[String(v.video_id).trim()] = v;
      });

      var relNews = [];
      if (Array.isArray(tp.news_urls)) {
        tp.news_urls.forEach(function (u) {
          var hit = newsByUrl[String(u || "").trim()];
          if (hit) relNews.push(hit);
        });
      } else {
        relNews = (b.news || []).filter(function (n) { return n.topic === tp.topic; }).slice(0, 10);
      }

      var relYt = [];
      if (Array.isArray(tp.video_ids)) {
        tp.video_ids.forEach(function (vid) {
          var hit = ytById[String(vid || "").trim()];
          if (hit) relYt.push(hit);
        });
      } else {
        relYt = (b.youtube || []).filter(function (v) { return v.topic === tp.topic; }).slice(0, 6);
      }

      subEl.textContent = "기준일 " + (b.date || "-") + " · 연결 원문 뉴스 " + relNews.length + "건 · 경제 유튜브 " + relYt.length + "편";

      var html = "";
      var credNote = tp.credibility_note || tp.credibility_reason || "";
      var leadSummary = tp.overview || tp.summary || "";
      var factList = (Array.isArray(tp.facts) && tp.facts.length) ? tp.facts : ((Array.isArray(tp.points) && tp.points.length) ? tp.points : []);
      var tipText = tp.beginner_tip || tp.fact_check || "";

      if (tp.headline) {
        html += '<div class="story-drawer-hl">' + escapeHtml(tp.headline) + "</div>";
      }

      if (hasCred && credNote) {
        html += '<div style="padding:10px 12px;margin-bottom:14px;border-radius:var(--r-sm);background:' +
          (tp.credibility === "주의" ? "var(--warn-soft);color:var(--warn)" : "var(--ok-soft);color:var(--ok)") +
          ';font-size:var(--fs-xs);font-weight:600;line-height:1.5;word-break:keep-all;">🔍 팩트·신빙성 검수 메모: ' + escapeHtml(credNote) + "</div>";
      } else if (!hasCred) {
        html += '<div class="risk-panel risk-warn">⚠ <b>미검수 원문:</b> 아직 내부·교차 팩트체크 요약이 완료되지 않은 수집 목록입니다. 아래 원문 링크를 직접 확인하세요.</div>';
      }

      if (Array.isArray(tp.story_arc) && tp.story_arc.length) {
        html += '<div class="check-sec"><h3><span>스토리 흐름</span></h3><ol class="story-arc">';
        tp.story_arc.forEach(function (st, sIdx) {
          if (!st || !st.text) return;
          var lbl = st.label || (sIdx === 0 ? "발단" : (sIdx === 1 ? "전개" : "관전 포인트"));
          html += '<li class="story-step"><span class="story-step-lbl">' + escapeHtml(lbl) + '</span><div class="story-step-txt">' + escapeHtml(st.text) + "</div></li>";
        });
        html += "</ol></div>";
      } else if (leadSummary) {
        html += '<div class="check-sec"><h3><span>전체 핵심 요약</span></h3>';
        html += '<div class="summary-box">' + escapeHtml(leadSummary) + "</div></div>";
      } else if (tp.hook) {
        html += '<div class="check-sec"><h3><span>핵심 요약</span></h3>';
        html += '<div class="summary-box">' + escapeHtml(tp.hook) + "</div></div>";
      }

      if (Array.isArray(tp.watch_tickers) && tp.watch_tickers.length) {
        html += '<div class="check-sec"><h3><span>관련 종목 차트 바로 보기</span></h3><div class="story-stock-chips">';
        tp.watch_tickers.forEach(function (tk) {
          if (!tk) return;
          var code = String(tk.code || "").trim();
          var name = String(tk.name || code).trim();
          if (code && tk.clickable !== false) {
            html += '<button type="button" class="story-stock-chip" data-story-stock="' + escapeHtml(code) + '">📈 ' + escapeHtml(name) + ' <span class="mono muted">' + escapeHtml(code) + "</span></button>";
          } else if (name) {
            html += '<span class="story-stock-chip is-static">' + escapeHtml(name) + "</span>";
          }
        });
        html += "</div></div>";
      }

      if (factList.length) {
        html += '<div class="check-sec"><h3><span>원문 대조 팩트</span></h3><ul class="check-list">';
        factList.forEach(function (f) {
          html += '<li class="check-item"><span class="chk-dot chk-ok">✓</span><div style="word-break:keep-all;">' + escapeHtml(f) + "</div></li>";
        });
        html += "</ul></div>";
      }

      if (tp.bull_vs_bear) {
        html += '<div class="check-sec"><h3><span>시장 시각 비교</span></h3><div class="bv-grid">';
        html += '<div class="bv-card bv-bull"><b class="up">긍정 · 상승 요인</b>' + escapeHtml(tp.bull_vs_bear.bull || "근거 부족 — 판단 유보") + "</div>";
        html += '<div class="bv-card bv-bear"><b class="down">신중 · 리스크 요인</b>' + escapeHtml(tp.bull_vs_bear.bear || "근거 부족 — 판단 유보") + "</div>";
        html += "</div></div>";
      }

      if (tipText) {
        html += '<div style="padding:10px 12px;margin-bottom:16px;border-radius:var(--r-sm);background:var(--surface-2);border:1px solid var(--line);font-size:var(--fs-xs);color:var(--ink-2);line-height:1.55;word-break:keep-all;">💡 <b>투자자 체크포인트:</b> ' + escapeHtml(tipText) + "</div>";
      }

      if (relNews.length) {
        html += '<div class="check-sec"><h3><span>수록 원문 뉴스</span><span class="mono muted" style="font-size:11.5px;">' + relNews.length + "건</span></h3><ul class=\"news-list\">";
        relNews.forEach(function (n) {
          html += '<li class="news-item"><a href="' + escapeHtml(safeHttpUrl(n.url)) + '" target="_blank" rel="noopener noreferrer">' + escapeHtml(n.title) + '</a><div class="news-meta"><span>' + escapeHtml(n.source) + "</span><span>" + escapeHtml(n.published) + "</span></div></li>";
        });
        html += "</ul></div>";
      }

      if (relYt.length) {
        html += '<div class="check-sec"><h3><span>수록 경제 유튜브 (방송 의견)</span><span class="mono muted" style="font-size:11.5px;">' + relYt.length + "편</span></h3>";
        relYt.forEach(function (v) {
          html += '<div class="yt-item"><div class="yt-info"><a href="' + escapeHtml(safeHttpUrl(v.url)) + '" target="_blank" rel="noopener noreferrer" class="yt-title">' + escapeHtml(v.title) + '</a><div class="news-meta"><span>' + escapeHtml(v.channel) + "</span><span>" + escapeHtml(v.published) + "</span></div></div></div>";
        });
        html += "</div>";
      }

      html += '<p class="muted" style="margin-top:14px;font-size:var(--fs-3xs);">본 요약은 수집된 공개 기사·영상 기반 참고 자료이며 <b>투자 권유가 아닙니다.</b></p>';
      body.innerHTML = html;
      body.querySelectorAll("[data-story-stock]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          var stCode = btn.getAttribute("data-story-stock");
          if (stCode) openStockDrawer(stCode, lastDrawerTrigger);
        });
      });
    });
  }

  /* ── 스크리너 렌더링 ── */
  function getActiveRows() {
    var snap = state.snapshot;
    if (!snap) return [];
    var tabs = snap.tabs || {};
    var rows = [];
    if (state.tab === "top30") rows = tabs.top30 || [];
    else if (state.tab === "surge") {
      if (state.market === "ETF") {
        rows = (state.allStocks || []).filter(function (x) {
          return x.is_etf && !x.is_etn && !x.is_stale && !x.has_price_discontinuity && !x.is_low_liquidity && x.ret_1w !== null && Number(x.ret_1w) >= 8;
        });
      } else if (state.market === "ETN") {
        rows = (state.allStocks || []).filter(function (x) {
          return x.is_etn && !x.is_stale && !x.has_price_discontinuity && !x.is_low_liquidity && x.ret_1w !== null && Number(x.ret_1w) >= 8;
        });
      } else {
        rows = tabs.weekly_surge || [];
      }
    }
    else if (state.tab === "weekly") rows = tabs.weekly_changes || [];
    else if (state.tab === "top100") rows = tabs.top100 || [];
    else if (state.tab === "watch_cand") rows = tabs.watch_candidates || [];
    else if (state.tab === "etf") rows = tabs.etf_rebound || [];
    else if (state.tab === "all") rows = state.allStocks || [];
    else if (state.tab === "watchlist") {
      var wl = getWatchlist();
      var pool = state.allStocks || (tabs.top100 || []);
      rows = pool.filter(function (x) { return wl.indexOf(x.code) >= 0; });
    }

    var q = state.search.trim().toLowerCase();
    var qCanon = q.replace(/[\s\-_/]+/g, ".");
    return rows.filter(function (x) {
      if (state.onlyEligible && state.tab === "all" && !x.is_corp_eligible) return false;
      if (state.onlyConfirmed && !x.is_confirmed) return false;
      if (state.hideSurge && state.tab !== "surge" && x.is_surge) return false;
      if (state.market !== "ALL" && x.market !== state.market) return false;
      if (state.sector !== "ALL" && x.sector !== state.sector) return false;
      if (state.minRebound > 0 && Number(x.rebound_score || 0) < state.minRebound) return false;
      if (state.minFin > 0 && Number(x.fin_score || 0) < state.minFin) return false;
      if (q) {
        var codeLow = String(x.code || "").toLowerCase();
        var rcLow = String(x.reuters_code || "").toLowerCase();
        var hay = (x.name + " " + (x.name_en || "") + " " + codeLow + " " + rcLow + " " + (x.sector || "") + " " + (x.products || "")).toLowerCase();
        if (hay.indexOf(q) < 0 && codeLow.indexOf(qCanon) < 0) return false;
      }
      return true;
    });
  }

  function sortRows(rows) {
    var k = state.sortKey;
    var dir = state.sortDir === "asc" ? 1 : -1;
    return rows.slice().sort(function (a, b) {
      // Codex 6.3 R2 P1-2: Always isolate stale (non-latest-trading-day) symbols at the bottom across ALL sorts
      if (Boolean(a.is_stale) !== Boolean(b.is_stale)) {
        return a.is_stale ? 1 : -1;
      }
      var va = a[k], vb = b[k];
      if (k === "median_tval20_eok") {
        va = IS_US
          ? ((a.median_tval20_m !== undefined && a.median_tval20_m !== null) ? Number(a.median_tval20_m) : ((Number(a.median_tval20) || 0) / 1e6))
          : ((a.median_tval20_eok !== undefined && a.median_tval20_eok !== null) ? Number(a.median_tval20_eok) : ((Number(a.median_tval20) || 0) / 1e8));
        vb = IS_US
          ? ((b.median_tval20_m !== undefined && b.median_tval20_m !== null) ? Number(b.median_tval20_m) : ((Number(b.median_tval20) || 0) / 1e6))
          : ((b.median_tval20_eok !== undefined && b.median_tval20_eok !== null) ? Number(b.median_tval20_eok) : ((Number(b.median_tval20) || 0) / 1e8));
        return (va - vb) * dir;
      }
      // Push held/missing numeric metrics (e.g. ret_1w=null on price-discontinuity stocks) cleanly to the bottom
      var aNull = (va === null || va === undefined);
      var bNull = (vb === null || vb === undefined);
      if (aNull !== bNull) return aNull ? 1 : -1;
      if (aNull && bNull) return 0;
      if (typeof va === "string" || typeof vb === "string") {
        return String(va || "").localeCompare(String(vb || ""), "ko") * dir;
      }
      return ((Number(va) || 0) - (Number(vb) || 0)) * dir;
    });
  }

  function updateFilterCountBadge() {
    var cnt = 0;
    if (state.market !== "ALL") cnt += 1;
    if (state.sector !== "ALL") cnt += 1;
    if (state.minFin > 0) cnt += 1;
    if (state.minRebound > 0) cnt += 1;
    var badge = document.getElementById("f-active-cnt");
    if (badge) {
      badge.textContent = String(cnt);
      badge.hidden = cnt === 0;
    }
  }

  function renderScreenerLoading() {
    // Codex 6.3 R11 P1-4: Explicit loading state while snapshot or stocks index is pending so user input/tab switches NEVER render false "표시 0종목"
    var tbody = document.getElementById("sc-tbody");
    var cardBox = document.getElementById("sc-cards");
    var tableWrap = document.getElementById("sc-table-wrap");
    var countEl = document.getElementById("sc-result-count");
    var pagerEl = document.getElementById("sc-pager");
    var topPagerEl = document.getElementById("sc-pager-top");
    var isCard = state.viewMode === "card";
    if (tableWrap) tableWrap.style.display = isCard ? "none" : "block";
    if (cardBox) cardBox.classList.toggle("active", isCard);
    if (countEl) {
      countEl.setAttribute("role", "status");
      countEl.setAttribute("aria-live", "polite");
      countEl.textContent = "데이터 불러오는 중…";
    }
    if (tbody) tbody.innerHTML = '<tr><td colspan="11" class="muted" style="text-align:center;padding:32px;">종목 데이터를 불러오는 중…</td></tr>';
    if (cardBox) cardBox.innerHTML = '<div class="panel muted" style="text-align:center;padding:28px;">종목 데이터를 불러오는 중…</div>';
    if (pagerEl) pagerEl.innerHTML = "";
    if (topPagerEl) topPagerEl.innerHTML = "";
  }

  function renderScreenerError(msg) {
    // Codex 6.3 R10 P1-A & P2-A: Unified accessible error state using real #sc-result-count live region + role="alert" + CSP-safe retry button
    var tbody = document.getElementById("sc-tbody");
    var cardBox = document.getElementById("sc-cards");
    var tableWrap = document.getElementById("sc-table-wrap");
    var countEl = document.getElementById("sc-result-count");
    var pagerEl = document.getElementById("sc-pager");
    var topPagerEl = document.getElementById("sc-pager-top");
    var isCard = state.viewMode === "card";
    if (tableWrap) tableWrap.style.display = isCard ? "none" : "block";
    if (cardBox) cardBox.classList.toggle("active", isCard);
    if (countEl) {
      countEl.setAttribute("role", "status");
      countEl.setAttribute("aria-live", "polite");
      countEl.textContent = "데이터 불러오기 실패";
    }
    var errHtml = '<div role="alert" style="padding:28px;text-align:center;">' +
      '<div class="muted" style="margin-bottom:12px;">' + escapeHtml(msg) + "</div>" +
      '<button type="button" class="btn-soft" data-sc-retry>다시 시도</button>' +
      "</div>";
    if (tbody) tbody.innerHTML = '<tr><td colspan="11">' + errHtml + "</td></tr>";
    if (cardBox) cardBox.innerHTML = '<div class="panel">' + errHtml + "</div>";
    if (pagerEl) pagerEl.innerHTML = "";
    if (topPagerEl) topPagerEl.innerHTML = "";
  }

  function renderScreener() {
    var root = document.getElementById("screener-root");
    if (!root) return;
    updateFilterCountBadge();
    var tbody = document.getElementById("sc-tbody");
    var cardBox = document.getElementById("sc-cards");
    var tableWrap = document.getElementById("sc-table-wrap");
    var countEl = document.getElementById("sc-result-count");
    var pagerEl = document.getElementById("sc-pager");
    var weeklyNoteEl = document.getElementById("sc-weekly-note");
    var surgeBarEl = document.getElementById("sc-surge-bar");
    var hideSurgeChip = document.getElementById("chip-hide-surge");
    if (hideSurgeChip) {
      var hsOn = Boolean(state.hideSurge && state.tab !== "surge");
      hideSurgeChip.disabled = state.tab === "surge";
      hideSurgeChip.classList.toggle("on", hsOn);
      hideSurgeChip.setAttribute("aria-pressed", hsOn ? "true" : "false");
      hideSurgeChip.title = state.tab === "surge" ? "1주 급등 탭에서는 급등 제외 필터가 자동 해제됩니다" : "";
    }
    var confChip = document.getElementById("chip-confirmed");
    if (confChip) {
      confChip.classList.toggle("on", state.onlyConfirmed);
      confChip.setAttribute("aria-pressed", state.onlyConfirmed ? "true" : "false");
    }
    var eligChip = document.getElementById("chip-eligible");
    if (eligChip) {
      var elOn = Boolean(state.onlyEligible && state.tab === "all");
      eligChip.hidden = !state.onlyEligible && state.tab !== "all";
      eligChip.classList.toggle("on", elOn);
      eligChip.setAttribute("aria-pressed", elOn ? "true" : "false");
    }

    // Honest weekly compare status note (P0-4)
    if (weeklyNoteEl && state.snapshot && state.snapshot.meta) {
      if (state.tab === "weekly") {
        weeklyNoteEl.hidden = false;
        weeklyNoteEl.textContent = "비교 기준: " + (state.snapshot.meta.weekly_compare_note || "이전 확정 명단과 비교");
      } else {
        weeklyNoteEl.hidden = true;
      }
    }

    // 1-week surge quick sort & leading sectors bar
    if (surgeBarEl && state.snapshot && state.snapshot.meta) {
      if (state.tab === "surge") {
        surgeBarEl.hidden = false;
        var sMeta = state.snapshot.meta;
        var thr = Math.round(Number(sMeta.weekly_surge_threshold || 15));
        var surgeAllRows = (state.snapshot.tabs && state.snapshot.tabs.weekly_surge) || [];
        var surgeMktRows = state.market === "ALL"
          ? surgeAllRows
          : surgeAllRows.filter(function (x) { return x.market === state.market; });
        var sCnt = fmtInt(surgeMktRows.length);
        var mktLbl = state.market === "ALL" ? (IS_US ? "NASDAQ·NYSE" : "코스피·코스닥") : state.market;
        var isEtpMkt = state.market === "ETF" || state.market === "ETN";
        var minTvLbl = IS_US ? "$5M↑" : "5억↑";
        var noteTxt = isEtpMkt
          ? ("🔥 추정 거래대금 " + minTvLbl + " " + state.market + " 중 1주 +8%↑ 강세 종목 · 클릭 시 과열 진단·차트 확인")
          : ("🔥 추정 거래대금 " + minTvLbl + " " + mktLbl + " 중 1주 +" + thr + "%↑ (전체 " + sCnt + "종목) · 급등 제외 자동 해제");
        var sortOpts = [
          ["ret_1w", "1주 수익률순"],
          ["median_tval20_eok", "거래대금순"],
          ["change_1d", "당일 등락순"],
          ["rsi14", "RSI 과열순"],
        ];
        var sbHtml = '<div class="surge-bar-top">';
        sbHtml += '<span class="surge-bar-note">' + escapeHtml(noteTxt) + "</span>";
        sbHtml += '<div class="surge-sort-grp" role="group" aria-label="급등 정렬">';
        sortOpts.forEach(function (pair) {
          var act = state.sortKey === pair[0] ? " active" : "";
          if (pair[0] === "rsi14") {
            sbHtml +=
              '<span class="rsi-tip-wrap">' +
                '<button type="button" class="surge-sort-btn' + act + '" data-surge-sort="rsi14" aria-describedby="sc-rsi-tip">' +
                  pair[1] + ' <span class="rsi-q-dot" aria-hidden="true">?</span>' +
                "</button>" +
                '<span class="rsi-tip-pop" id="sc-rsi-tip" role="tooltip">' +
                  "<b>RSI (상대강도지수 · 14일)</b>" +
                  "최근 14거래일간 상승폭과 하락폭의 힘 비율을 0~100으로 나타낸 과열·침체 지표입니다.<br>" +
                  '· <b class="up">70 이상</b>: 단기 매수 쏠림 과열 — 추격 매수 주의<br>' +
                  '· <b class="down">30 이하</b>: 단기 과매도 침체 — 반등 관찰 구간' +
                "</span>" +
              "</span>";
          } else {
            sbHtml += '<button type="button" class="surge-sort-btn' + act + '" data-surge-sort="' + pair[0] + '">' + pair[1] + "</button>";
          }
        });
        sbHtml += "</div></div>";
        if (state.sortKey === "rsi14") {
          sbHtml += '<div class="rsi-inline-hint">ℹ <b>RSI(14)</b>: 최근 14거래일 상승·하락 힘의 비율(0~100). <b class="up">70↑ 단기 과열</b>(추격 주의) · <b class="down">30↓ 과매도</b>(반등 관찰)</div>';
        }
        var sSecs = [];
        if (!isEtpMkt) {
          var secAgg = {};
          surgeMktRows.forEach(function (r) {
            var sn = r.sector || "";
            if (!sn || sn === "기타") return;
            if (!secAgg[sn]) secAgg[sn] = { sector: sn, count: 0, sum: 0 };
            secAgg[sn].count += 1;
            secAgg[sn].sum += Number(r.ret_1w || 0);
          });
          sSecs = Object.keys(secAgg).map(function (k) {
            var o = secAgg[k];
            return { sector: o.sector, count: o.count, avg_1w: o.sum / o.count };
          }).sort(function (a, b) {
            return (b.count - a.count) || (b.avg_1w - a.avg_1w);
          }).slice(0, 6);
        }
        if (sSecs.length && !isEtpMkt) {
          sbHtml += '<div class="surge-sec-strip" style="margin:8px 0 0;">';
          sbHtml += '<span class="surge-sec-lbl">주도 업종</span>';
          sbHtml += '<button type="button" class="surge-sec-chip' + (state.sector === "ALL" ? " active" : "") + '" data-surge-sec="ALL">전체</button>';
          sSecs.forEach(function (ss) {
            var isAct = state.sector === ss.sector ? " active" : "";
            sbHtml += '<button type="button" class="surge-sec-chip' + isAct + '" data-surge-sec="' + escapeHtml(ss.sector) + '"><span>' + escapeHtml(ss.sector) + '</span><b class="mono up">' + ss.count + '</b><span class="surge-sec-avg mono">+' + Math.round(ss.avg_1w) + "%</span></button>";
          });
          sbHtml += "</div>";
        }
        var activeElBefore = document.activeElement;
        var restoreFocusAttr = null;
        var restoreFocusVal = null;
        if (activeElBefore && surgeBarEl.contains(activeElBefore)) {
          if (activeElBefore.hasAttribute("data-surge-sort")) {
            restoreFocusAttr = "data-surge-sort";
            restoreFocusVal = activeElBefore.getAttribute("data-surge-sort");
          } else if (activeElBefore.hasAttribute("data-surge-sec")) {
            restoreFocusAttr = "data-surge-sec";
            restoreFocusVal = activeElBefore.getAttribute("data-surge-sec");
          }
        }
        surgeBarEl.innerHTML = sbHtml;
        surgeBarEl.querySelectorAll("[data-surge-sort]").forEach(function (btn) {
          btn.addEventListener("click", function () {
            var nextSort = btn.getAttribute("data-surge-sort");
            // Codex 6.3 UI: Re-clicking active RSI sort button cleanly toggles/dismisses the RSI tooltip
            if (nextSort === "rsi14" && state.sortKey === "rsi14") {
              var wrapEl = btn.closest(".rsi-tip-wrap");
              if (wrapEl) {
                var closed = wrapEl.classList.toggle("tip-closed");
                if (closed && typeof btn.blur === "function") btn.blur();
              }
              return;
            }
            state.sortKey = nextSort;
            state.sortDir = "desc";
            state.page = 1;
            document.querySelectorAll("table.stbl thead th").forEach(function (h) {
              h.classList.remove("sort-asc", "sort-desc");
              if (h.getAttribute("data-sort") === state.sortKey) h.classList.add("sort-desc");
            });
            renderScreener();
          });
          if (btn.getAttribute("data-surge-sort") === "rsi14") {
            btn.addEventListener("keydown", function (ev) {
              if (ev.key === "Escape") {
                var wrapEl = btn.closest(".rsi-tip-wrap");
                if (wrapEl) wrapEl.classList.add("tip-closed");
                btn.blur();
              }
            });
            btn.addEventListener("pointerenter", function () {
              var wrapEl = btn.closest(".rsi-tip-wrap");
              if (wrapEl) wrapEl.classList.remove("tip-closed");
            });
          }
        });
        surgeBarEl.querySelectorAll("[data-surge-sec]").forEach(function (btn) {
          btn.addEventListener("click", function () {
            var secVal = btn.getAttribute("data-surge-sec");
            state.sector = secVal;
            state.page = 1;
            var selSecEl = document.getElementById("f-sector");
            if (selSecEl) selSecEl.value = secVal;
            renderScreener();
          });
        });
        if (restoreFocusAttr && restoreFocusVal !== null) {
          var toFocus = surgeBarEl.querySelector('[' + restoreFocusAttr + '="' + restoreFocusVal.replace(/"/g, '\\"') + '"]');
          if (toFocus && typeof toFocus.focus === "function") {
            try { toFocus.focus({ preventScroll: true }); } catch (e) {}
          }
        }
      } else {
        surgeBarEl.hidden = true;
      }
    }

    var isCard = state.viewMode === "card";
    if (tableWrap) tableWrap.style.display = isCard ? "none" : "block";
    if (cardBox) cardBox.classList.toggle("active", isCard);

    if (!state.snapshot || !state.releaseTag) {
      if (snapshotPromise) {
        renderScreenerLoading();
      } else {
        renderScreenerError("최신 스냅샷 데이터를 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.");
      }
      return;
    }
    if (screenerTabNeedsAllStocks() && (!state.allStocks || state.allStocksTag !== state.releaseTag)) {
      if (state.allStocksStatus === "error") {
        renderScreenerError("전종목 색인 데이터를 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.");
      } else {
        renderScreenerLoading();
        if (state.allStocksStatus === "idle") {
          ensureAllStocks().then(renderScreener);
        }
      }
      return;
    }

    var filtered = sortRows(getActiveRows());
    var total = filtered.length;
    var totalPages = Math.max(1, Math.ceil(total / state.pageSize));
    if (state.page > totalPages) state.page = totalPages;
    var start = (state.page - 1) * state.pageSize;
    var slice = filtered.slice(start, start + state.pageSize);

    if (countEl) {
      countEl.setAttribute("role", "status");
      countEl.setAttribute("aria-live", "polite");
      countEl.textContent = "표시 " + fmtInt(total) + "종목";
    }

    if (!slice.length) {
      var emptyMsg = state.tab === "watchlist"
        ? "관심종목이 아직 없습니다. 종목 왼쪽의 ☆ 버튼을 눌러 담아 보세요."
        : (state.tab === "weekly" && state.snapshot && state.snapshot.meta && state.snapshot.meta.weekly_compare_status === "waiting"
            ? "첫 기준일(" + escapeHtml(state.snapshot.meta.as_of_date) + ")입니다. 과거 거래일 확정 명단이 축적되면 실제 IN/OUT 변동을 표시합니다."
            : "조건에 맞는 종목이 없습니다. 필터를 완화해 보세요.");
      if (tbody) tbody.innerHTML = '<tr><td colspan="11" class="muted" style="text-align:center;padding:32px;">' + emptyMsg + "</td></tr>";
      if (cardBox) cardBox.innerHTML = '<div class="panel muted" style="text-align:center;padding:28px;">' + emptyMsg + "</div>";
    } else {
      if (tbody) {
        tbody.innerHTML = slice.map(function (x, i) {
          var wCls = isWatched(x.code) ? " saved" : "";
          var wChar = isWatched(x.code) ? "★" : "☆";
          var isHeldRow = Boolean(x.has_price_discontinuity || x.ret_1w === null || x.ret_1w === undefined);
          var r1wCls = isHeldRow ? "muted" : (x.ret_1w > 0 ? "up" : (x.ret_1w < 0 ? "down" : "muted"));
          var r1wDisp = isHeldRow ? "보류" : fmtPct(x.ret_1w, true, 0);
          var surgeExtra = "";
          if (state.tab === "surge") {
            if (IS_US) {
              var tvM = x.median_tval20_m !== undefined ? Number(x.median_tval20_m) : ((Number(x.median_tval20) || 0) / 1e6);
              surgeExtra = " · 대금 $" + fmtInt(Math.round(tvM)) + "M";
            } else {
              var tvE = x.median_tval20_eok !== undefined ? Number(x.median_tval20_eok) : ((Number(x.median_tval20) || 0) / 1e8);
              surgeExtra = " · 대금 " + fmtInt(Math.round(tvE)) + "억";
            }
            if (x.rsi14 !== null && x.rsi14 !== undefined && Number(x.rsi14) >= 70) {
              surgeExtra += " · RSI " + Math.round(Number(x.rsi14));
            }
          }
          var isWeeklyOut = state.tab === "weekly" && x.delta_badge === "OUT";
          var dispRank = (state.tab === "weekly" || state.sortKey === "rank") ? (x.rank || (start + i + 1)) : (start + i + 1);
          var dispRankTxt = isWeeklyOut ? ("직전 #" + dispRank) : String(dispRank);
          var weeklyTag = (state.tab === "weekly" && x.delta_badge && x.delta_badge !== "—") ? (" " + deltaBadgeHtml(x)) : "";
          var staleTag = x.is_stale && x.as_of ? (' · <span class="down">최종 ' + escapeHtml(x.as_of) + "</span>") : "";
          var prodHtml = x.products ? '<div class="st-prod" title="' + escapeHtml(x.products) + '">' + escapeHtml(x.products) + "</div>" : "";
          return (
            '<tr data-code="' + escapeHtml(x.code) + '">' +
              '<td class="td-rank">' + dispRankTxt + "</td>" +
              '<td class="td-stock">' +
                '<div class="st-main">' +
                  '<button type="button" class="star-btn' + wCls + '" data-watch="' + escapeHtml(x.code) + '" aria-label="관심종목">' + wChar + "</button>" +
                  '<button type="button" class="st-open-btn st-name" data-stock-btn="' + escapeHtml(x.code) + '">' + escapeHtml(x.name) + "</button> " + badgesHtml(x) + weeklyTag +
                "</div>" +
                '<div class="st-sub">' + escapeHtml(x.code) + " · " + escapeHtml(x.market) + " · " + escapeHtml(x.sector || "기타") + surgeExtra + staleTag + "</div>" +
                prodHtml +
              "</td>" +
              '<td class="num col-score">' + finBadgeHtml(x) + "</td>" +
              '<td class="num col-score">' + rebBadgeHtml(x) + "</td>" +
              '<td class="num" style="font-weight:650;">' + fmtPrice(x.close, false) + "</td>" +
              '<td class="num ' + ddClass(x.dd_5y) + '">' + fmtPct(x.dd_5y, false, 0) + "</td>" +
              '<td class="num ' + ddClass(x.dd_1y) + '">' + fmtPct(x.dd_1y, false, 0) + "</td>" +
              '<td class="num ' + ddClass(x.dd_6m) + '">' + fmtPct(x.dd_6m, false, 0) + "</td>" +
              '<td class="num ' + ddClass(x.dd_3m) + '">' + fmtPct(x.dd_3m, false, 0) + "</td>" +
              '<td class="num ' + ddClass(x.dd_1m) + '">' + fmtPct(x.dd_1m, false, 0) + "</td>" +
              '<td class="num ' + r1wCls + '" style="font-weight:620;">' + r1wDisp + "</td>" +
            "</tr>"
          );
        }).join("");
      }

      if (cardBox) {
        cardBox.innerHTML = slice.map(function (x, i) {
          var wCls = isWatched(x.code) ? " saved" : "";
          var wChar = isWatched(x.code) ? "★" : "☆";
          var cardHeld = Boolean(x.has_price_discontinuity || x.ret_1w === null || x.ret_1w === undefined);
          var r1wCls = cardHeld ? "muted" : (x.ret_1w > 0 ? "up" : (x.ret_1w < 0 ? "down" : "muted"));
          var cardR1wDisp = cardHeld ? "보류" : fmtPct(x.ret_1w, true, 1);
          var cardSurgeExtra = "";
          if (state.tab === "surge") {
            if (IS_US) {
              var cTvM = x.median_tval20_m !== undefined ? Number(x.median_tval20_m) : ((Number(x.median_tval20) || 0) / 1e6);
              cardSurgeExtra = " · 대금 $" + fmtInt(Math.round(cTvM)) + "M";
            } else {
              var cTvE = x.median_tval20_eok !== undefined ? Number(x.median_tval20_eok) : ((Number(x.median_tval20) || 0) / 1e8);
              cardSurgeExtra = " · 대금 " + fmtInt(Math.round(cTvE)) + "억";
            }
            if (x.rsi14 !== null && x.rsi14 !== undefined && Number(x.rsi14) >= 70) {
              cardSurgeExtra += " · RSI " + Math.round(Number(x.rsi14));
            }
          }
          var cardIsOut = state.tab === "weekly" && x.delta_badge === "OUT";
          var cardDispRank = (state.tab === "weekly" || state.sortKey === "rank") ? (x.rank || (start + i + 1)) : (start + i + 1);
          var cardRankTxt = cardIsOut ? ("직전 #" + cardDispRank) : ("#" + cardDispRank);
          var cardStaleTag = x.is_stale && x.as_of ? (' · <span class="down">최종 ' + escapeHtml(x.as_of) + "</span>") : "";
          var cardProdHtml = x.products ? '<div class="st-prod st-prod-card">' + escapeHtml(x.products) + "</div>" : "";
          return (
            '<article class="stock-card" data-code="' + escapeHtml(x.code) + '">' +
              '<div class="sc-top">' +
                '<div style="min-width:0;flex:1;">' +
                  '<div class="st-main">' +
                    '<button type="button" class="star-btn' + wCls + '" data-watch="' + escapeHtml(x.code) + '" aria-label="관심종목">' + wChar + "</button>" +
                    '<span class="mono muted" style="font-size:12px;">' + cardRankTxt + "</span>" +
                    '<button type="button" class="st-open-btn st-name" data-stock-btn="' + escapeHtml(x.code) + '">' + escapeHtml(x.name) + "</button> " + badgesHtml(x) +
                  "</div>" +
                  '<div class="st-sub">' + escapeHtml(x.code) + " · " + escapeHtml(x.market) + " · " + escapeHtml(x.sector || "기타") + cardSurgeExtra + cardStaleTag + "</div>" +
                  cardProdHtml +
                "</div>" +
                '<div class="sc-price-box">' +
                  '<div class="sc-close">' + fmtPrice(x.close, true) + "</div>" +
                  '<div class="mono ' + r1wCls + '" style="font-size:12px;font-weight:650;">1주 ' + cardR1wDisp + "</div>" +
                "</div>" +
              "</div>" +
              '<div class="sc-scores">재무 ' + finBadgeHtml(x) + " · 기술 " + rebBadgeHtml(x) + ((state.tab === "weekly" && x.delta_badge && x.delta_badge !== "—") ? (" " + deltaBadgeHtml(x)) : "") + "</div>" +
              '<div class="sc-dd-row">' +
                '<div class="sc-dd-item"><span>5Y</span><b class="' + ddClass(x.dd_5y) + '">' + fmtPct(x.dd_5y, false, 0) + "</b></div>" +
                '<div class="sc-dd-item"><span>1Y</span><b class="' + ddClass(x.dd_1y) + '">' + fmtPct(x.dd_1y, false, 0) + "</b></div>" +
                '<div class="sc-dd-item"><span>6M</span><b class="' + ddClass(x.dd_6m) + '">' + fmtPct(x.dd_6m, false, 0) + "</b></div>" +
                '<div class="sc-dd-item"><span>3M</span><b class="' + ddClass(x.dd_3m) + '">' + fmtPct(x.dd_3m, false, 0) + "</b></div>" +
                '<div class="sc-dd-item"><span>1M</span><b class="' + ddClass(x.dd_1m) + '">' + fmtPct(x.dd_1m, false, 0) + "</b></div>" +
              "</div>" +
            "</article>"
          );
        }).join("");
      }
    }

    function buildPageList(curr, tot) {
      var compact = window.innerWidth <= 480;
      var maxFlat = compact ? 5 : 7;
      if (tot <= maxFlat) {
        var all = [];
        for (var p = 1; p <= tot; p++) all.push(p);
        return all;
      }
      var list = [1];
      var span = compact ? 1 : 2;
      var lo = Math.max(2, curr - span);
      var hi = Math.min(tot - 1, curr + span);
      if (curr <= span + 2) { lo = 2; hi = Math.min(tot - 1, span * 2 + 2); }
      else if (curr >= tot - span - 1) { lo = Math.max(2, tot - span * 2 - 1); hi = tot - 1; }
      if (lo > 2) list.push("...");
      for (var q = lo; q <= hi; q++) list.push(q);
      if (hi < tot - 1) list.push("...");
      list.push(tot);
      return list;
    }

    // UI 3: Always bring result list top into view + focus on ANY page transition
    function goPage(p) {
      var clamped = Math.max(1, Math.min(totalPages, p));
      if (clamped === state.page) return;
      state.page = clamped;
      renderScreener();
      var anchor = document.getElementById("sc-results-anchor");
      if (anchor) {
        anchor.scrollIntoView({ behavior: "smooth", block: "start" });
        try { anchor.focus({ preventScroll: true }); } catch (e) {}
      } else {
        window.scrollTo({ top: 0, behavior: "smooth" });
      }
    }

    // UI 3: Single-line compact sticky top bar (← 이전 · 2 / 88 · 다음 →)
    var topPagerEl = document.getElementById("sc-pager-top");
    if (topPagerEl) {
      if (totalPages <= 1) {
        topPagerEl.hidden = true;
      } else {
        topPagerEl.hidden = false;
        topPagerEl.innerHTML =
          '<button type="button" class="pg-num" data-pg-act="prev"' + (state.page <= 1 ? " disabled" : "") + ">← 이전</button>" +
          '<span class="mono"><b>' + state.page + "</b> / " + totalPages + " <span class=\"muted\">(" + fmtInt(total) + "종목)</span></span>" +
          '<button type="button" class="pg-num" data-pg-act="next"' + (state.page >= totalPages ? " disabled" : "") + ">다음 →</button>";
        topPagerEl.querySelectorAll("[data-pg-act]").forEach(function (btn) {
          btn.onclick = function () {
            var act = btn.getAttribute("data-pg-act");
            goPage(act === "prev" ? state.page - 1 : state.page + 1);
          };
        });
      }
    }

    if (pagerEl) {
      if (totalPages <= 1) {
        pagerEl.innerHTML = "<span>총 " + fmtInt(total) + "종목</span>";
      } else {
        var numsHtml = buildPageList(state.page, totalPages).map(function (tok) {
          if (tok === "...") return '<span class="pg-dots">…</span>';
          var actCls = tok === state.page ? " active" : "";
          return '<button type="button" class="pg-num' + actCls + '" data-pg="' + tok + '">' + tok + "</button>";
        }).join("");
        pagerEl.innerHTML =
          '<div class="pager-btns">' +
            '<button type="button" class="pg-num" data-pg="' + (state.page - 1) + '"' + (state.page <= 1 ? " disabled" : "") + ">이전</button>" +
            numsHtml +
            '<button type="button" class="pg-num" data-pg="' + (state.page + 1) + '"' + (state.page >= totalPages ? " disabled" : "") + ">다음</button>" +
          "</div>";
        pagerEl.querySelectorAll("[data-pg]").forEach(function (btn) {
          btn.onclick = function () {
            goPage(Number(btn.getAttribute("data-pg")));
          };
        });
      }
    }
  }

  function initScreenerPage() {
    var root = document.getElementById("screener-root");
    if (!root) return;

    var params = new URLSearchParams(window.location.search);
    if (params.get("sector")) {
      state.sector = params.get("sector");
      state.tab = "all";
    }
    if (params.get("tab")) state.tab = params.get("tab");
    if (params.get("confirmed") === "1") state.onlyConfirmed = true;
    if (params.get("eligible") === "1") state.onlyEligible = true;
    var reqSort = params.get("sort");
    if (reqSort && /^(rank|name|fin_score|rebound_score|close|dd_1y|dd_6m|dd_3m|dd_1m|ret_1w|market_cap|median_tval20_eok|change_1d|rsi14)$/.test(reqSort)) {
      state.sortKey = reqSort;
      state.sortDir = (reqSort === "rank" || reqSort === "name") ? "asc" : "desc";
    } else if (state.tab === "surge") {
      state.sortKey = "ret_1w";
      state.sortDir = "desc";
    }

    // Mobile filter drawer toggle
    var toggleBtn = document.getElementById("f-toggle-btn");
    var selectsBox = document.getElementById("f-selects");
    if (toggleBtn && selectsBox) {
      toggleBtn.addEventListener("click", function () {
        var opened = selectsBox.classList.toggle("open");
        toggleBtn.setAttribute("aria-expanded", opened ? "true" : "false");
      });
    }

    document.querySelectorAll("[data-view]").forEach(function (btn) {
      btn.classList.toggle("active", btn.getAttribute("data-view") === state.viewMode);
      btn.addEventListener("click", function () {
        state.viewMode = btn.getAttribute("data-view");
        document.querySelectorAll("[data-view]").forEach(function (b) {
          b.classList.toggle("active", b === btn);
        });
        renderScreener();
      });
    });

    document.querySelectorAll("[data-tab]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        state.tab = btn.getAttribute("data-tab");
        state.page = 1;
        if (state.tab === "surge") {
          state.sortKey = "ret_1w";
          state.sortDir = "desc";
        } else {
          state.sortKey = "rank";
          state.sortDir = "asc";
        }
        document.querySelectorAll("table.stbl thead th").forEach(function (h) {
          h.classList.remove("sort-asc", "sort-desc");
          if (h.getAttribute("data-sort") === state.sortKey && state.sortKey !== "rank") {
            h.classList.add(state.sortDir === "asc" ? "sort-asc" : "sort-desc");
          }
        });
        document.querySelectorAll("[data-tab]").forEach(function (b) {
          b.classList.toggle("active", b === btn);
        });
        if (screenerTabNeedsAllStocks()) {
          if (!state.allStocks || state.allStocksTag !== state.releaseTag) {
            renderScreenerLoading();
          }
          ensureAllStocks().then(renderScreener);
        } else {
          renderScreener();
        }
      });
    });

    // Mobile tab strip scroll affordance (left/right chevron + fade + helper hint)
    var tabWrap = document.getElementById("sc-tab-wrap");
    var tabStrip = document.getElementById("sc-tab-strip");
    var tabPrev = document.getElementById("sc-tab-prev");
    var tabNext = document.getElementById("sc-tab-next");
    var tabHint = document.getElementById("sc-tab-hint");
    function syncTabScrollCue() {
      if (!tabWrap || !tabStrip) return;
      var maxScroll = tabStrip.scrollWidth - tabStrip.clientWidth;
      var scrollable = maxScroll > 6;
      var hasLeft = scrollable && tabStrip.scrollLeft > 4;
      var hasRight = scrollable && tabStrip.scrollLeft < maxScroll - 4;
      tabWrap.classList.toggle("has-left", hasLeft);
      tabWrap.classList.toggle("has-right", hasRight);
      if (tabPrev) tabPrev.hidden = !hasLeft;
      if (tabNext) tabNext.hidden = !hasRight;
      if (tabHint) tabHint.hidden = !scrollable;
    }
    if (tabStrip) {
      tabStrip.addEventListener("scroll", syncTabScrollCue, { passive: true });
      window.addEventListener("resize", syncTabScrollCue);
      if (tabPrev) tabPrev.addEventListener("click", function () { tabStrip.scrollBy({ left: -180, behavior: "smooth" }); });
      if (tabNext) tabNext.addEventListener("click", function () { tabStrip.scrollBy({ left: 180, behavior: "smooth" }); });
      window.requestAnimationFrame(syncTabScrollCue);
    }

    var btnConf = document.getElementById("chip-confirmed");
    if (btnConf) {
      btnConf.classList.toggle("on", state.onlyConfirmed);
      btnConf.setAttribute("aria-pressed", state.onlyConfirmed ? "true" : "false");
      btnConf.addEventListener("click", function () {
        state.onlyConfirmed = !state.onlyConfirmed;
        btnConf.classList.toggle("on", state.onlyConfirmed);
        btnConf.setAttribute("aria-pressed", state.onlyConfirmed ? "true" : "false");
        state.page = 1;
        renderScreener();
      });
    }
    var btnElig = document.getElementById("chip-eligible");
    if (btnElig) {
      btnElig.hidden = !state.onlyEligible && state.tab !== "all";
      btnElig.classList.toggle("on", state.onlyEligible);
      btnElig.setAttribute("aria-pressed", state.onlyEligible ? "true" : "false");
      btnElig.addEventListener("click", function () {
        state.onlyEligible = !state.onlyEligible;
        btnElig.classList.toggle("on", state.onlyEligible);
        btnElig.setAttribute("aria-pressed", state.onlyEligible ? "true" : "false");
        state.page = 1;
        renderScreener();
      });
    }
    var btnHideSurge = document.getElementById("chip-hide-surge");
    if (btnHideSurge) {
      btnHideSurge.setAttribute("aria-pressed", state.hideSurge ? "true" : "false");
      btnHideSurge.addEventListener("click", function () {
        state.hideSurge = !state.hideSurge;
        btnHideSurge.classList.toggle("on", state.hideSurge);
        btnHideSurge.setAttribute("aria-pressed", state.hideSurge ? "true" : "false");
        state.page = 1;
        renderScreener();
      });
    }

    var inpSearch = document.getElementById("f-search");
    var selMkt = document.getElementById("f-market");
    var selSec = document.getElementById("f-sector");
    var selReb = document.getElementById("f-rebound");
    var selFin = document.getElementById("f-fin");

    function syncSectorOptions() {
      if (!selSec) return;
      var sbm = (state.snapshot && state.snapshot.meta && state.snapshot.meta.sectors_by_market) || null;
      var allowedList = (sbm && Array.isArray(sbm[state.market])) ? sbm[state.market] : null;
      if (allowedList) {
        var curVal = state.sector || "ALL";
        var htmlOpts = '<option value="ALL">전체 업종</option>';
        allowedList.forEach(function (secName) {
          htmlOpts += '<option value="' + escapeHtml(secName) + '">' + escapeHtml(secName) + "</option>";
        });
        selSec.innerHTML = htmlOpts;
        if (curVal !== "ALL" && allowedList.indexOf(curVal) < 0) {
          state.sector = "ALL";
          selSec.value = "ALL";
        } else {
          selSec.value = curVal;
        }
        return;
      }
      Array.prototype.forEach.call(selSec.options || [], function (opt) {
        var v = opt.value || "";
        if (v === "ALL") { opt.disabled = false; opt.hidden = false; return; }
        var isEtfOpt = v.indexOf("ETF") === 0;
        var invalid = (state.market === "ETF" && !isEtfOpt) || (state.market !== "ALL" && state.market !== "ETF" && isEtfOpt);
        opt.disabled = invalid;
        opt.hidden = invalid;
      });
    }
    syncSectorOptions();
    if (selSec && state.sector !== "ALL") selSec.value = state.sector;
    if (inpSearch) inpSearch.addEventListener("input", function () { state.search = inpSearch.value; state.page = 1; renderScreener(); });
    if (selMkt) selMkt.addEventListener("change", function () {
      state.market = selMkt.value;
      syncSectorOptions();
      if (selSec && selSec.value !== state.sector) {
        state.sector = selSec.value || "ALL";
      }
      state.page = 1;
      if (state.tab === "surge" && (state.market === "ETF" || state.market === "ETN")) {
        if (!state.allStocks || state.allStocksTag !== state.releaseTag) {
          renderScreenerLoading();
        }
        ensureAllStocks().then(renderScreener);
      } else {
        renderScreener();
      }
    });
    if (selSec) selSec.addEventListener("change", function () { state.sector = selSec.value; state.page = 1; renderScreener(); });
    if (selReb) selReb.addEventListener("change", function () { state.minRebound = Number(selReb.value); state.page = 1; renderScreener(); });
    if (selFin) selFin.addEventListener("change", function () { state.minFin = Number(selFin.value); state.page = 1; renderScreener(); });

    document.querySelectorAll("table.stbl thead th[data-sort]").forEach(function (th) {
      if (th.getAttribute("data-sort") === state.sortKey && state.sortKey !== "rank") {
        th.classList.add(state.sortDir === "asc" ? "sort-asc" : "sort-desc");
      }
      th.addEventListener("click", function () {
        var key = th.getAttribute("data-sort");
        if (state.sortKey === key) state.sortDir = state.sortDir === "asc" ? "desc" : "asc";
        else {
          state.sortKey = key;
          state.sortDir = (key === "rank" || key === "name") ? "asc" : "desc";
        }
        document.querySelectorAll("table.stbl thead th").forEach(function (h) {
          h.classList.remove("sort-asc", "sort-desc");
        });
        th.classList.add(state.sortDir === "asc" ? "sort-asc" : "sort-desc");
        renderScreener();
      });
    });

    root.addEventListener("click", function (e) {
      var wbtn = e.target.closest("[data-watch]");
      if (wbtn) {
        e.stopPropagation();
        toggleWatch(wbtn.getAttribute("data-watch"));
        renderScreener();
        return;
      }
      var sbtn = e.target.closest("[data-stock-btn]");
      if (sbtn) {
        openStockDrawer(sbtn.getAttribute("data-stock-btn"), sbtn);
        return;
      }
      var row = e.target.closest("[data-code]");
      if (row) {
        var trig = row.querySelector("[data-stock-btn]") || row;
        openStockDrawer(row.getAttribute("data-code"), trig);
      }
    });

    // Codex 6.3 R9/R10/R11 P1-A, P1-4 & P2-A: Handle initial ensureSnapshot() & ensureAllStocks() loading/failure cleanly with #sc-result-count aria-live, role="alert", and CSP-safe retry button
    function loadInitialScreener() {
      renderScreenerLoading();
      ensureSnapshot().then(function () {
        syncSectorOptions();
        document.querySelectorAll("[data-tab]").forEach(function (b) {
          b.classList.toggle("active", b.getAttribute("data-tab") === state.tab);
        });
        if (screenerTabNeedsAllStocks()) {
          if (!state.allStocks || state.allStocksTag !== state.releaseTag) {
            renderScreenerLoading();
          }
          ensureAllStocks().then(renderScreener);
        } else {
          renderScreener();
        }
      }).catch(function () {
        renderScreenerError("최신 스냅샷 데이터를 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.");
      });
    }

    root.addEventListener("click", function (ev) {
      if (ev.target && ev.target.closest("[data-sc-retry]")) {
        renderScreenerLoading();
        if (state.snapshot && state.releaseTag && screenerTabNeedsAllStocks()) {
          state.allStocksStatus = "loading";
          ensureAllStocks(true).then(renderScreener);
        } else {
          state.allStocksStatus = "idle";
          allStocksPromise = null;
          loadInitialScreener();
        }
      }
    });

    loadInitialScreener();
  }

  /* ── ⌘K 전종목 초고속 검색 팔레트 ── */
  function initCmdk() {
    if (IS_RE) return;
    var box = document.getElementById("cmdk");
    var qInput = document.getElementById("cmdk-q");
    var listEl = document.getElementById("cmdk-list");
    if (!box || !qInput || !listEl) return;

    var lastCmdkTrigger = null;

    function openCmdk(triggerEl) {
      lastCmdkTrigger = (triggerEl && triggerEl.nodeType === 1) ? triggerEl : document.activeElement;
      box.hidden = false;
      qInput.value = "";
      qInput.focus();
      ensureSnapshot().then(function () {
        if (!state.releaseTag) throw new Error("snapshot-generation-unavailable");
        return Promise.all([
          state.palette ? Promise.resolve(state.palette) : fetchJson(API_PREFIX + "/palette.json" + releaseQuery(0)).then(function (d) { state.palette = d.items || []; return state.palette; }).catch(function () { return state.palette || []; }),
          ensureAllStocks(),
        ]);
      }).then(function () {
        if (!box.hidden) renderCmdk(qInput.value);
      }).catch(function () {
        if (!box.hidden) {
          listEl.innerHTML = '<li class="muted" style="padding:18px;text-align:center;font-size:13px;">최신 기준 데이터를 확인하지 못했습니다. 잠시 후 다시 시도해 주세요.</li>';
        }
      });
    }

    function closeCmdk(restoreFocus) {
      var wasOpen = !box.hidden;
      var prevTrig = lastCmdkTrigger;
      box.hidden = true;
      lastCmdkTrigger = null;
      if (wasOpen && restoreFocus && prevTrig && typeof prevTrig.focus === "function" && isVisibleDom(prevTrig)) {
        try { prevTrig.focus(); } catch (e) {}
      }
    }

    rerenderOpenCmdk = function () {
      if (!box.hidden) renderCmdk(qInput.value);
    };

    function renderCmdk(query) {
      var q = query.trim().toLowerCase();
      var html = "";
      if (!q) {
        var base = (state.palette || []).slice(0, 8);
        html = base.map(function (it) {
          return '<li><button type="button" data-href="' + escapeHtml(it.href) + '"><span><b>' + escapeHtml(it.title) + '</b> <span class="muted" style="font-size:12px;">' + escapeHtml(it.sub) + '</span></span><span class="tag-pill tag-mkt">' + escapeHtml(it.kind) + "</span></button></li>";
        }).join("");
      } else {
        var qCanon = q.replace(/[\s\-_/]+/g, ".");
        var hits = [];
        (state.allStocks || []).forEach(function (st) {
          if (hits.length >= 16) return;
          var cLow = String(st.code || "").toLowerCase();
          var rLow = String(st.reuters_code || "").toLowerCase();
          if (st.name.toLowerCase().indexOf(q) >= 0 || (st.name_en || "").toLowerCase().indexOf(q) >= 0 || cLow.indexOf(q) >= 0 || cLow.indexOf(qCanon) >= 0 || rLow.indexOf(q) >= 0 || (st.sector || "").toLowerCase().indexOf(q) >= 0 || (st.products || "").toLowerCase().indexOf(q) >= 0) {
            hits.push(st);
          }
        });
        if (!hits.length) {
          html = '<li class="muted" style="padding:18px;text-align:center;font-size:13px;">일치하는 종목이 없습니다.</li>';
        } else {
          html = hits.map(function (st) {
            return (
              '<li><button type="button" data-open-code="' + escapeHtml(st.code) + '">' +
                '<span><b>' + escapeHtml(st.name) + "</b> " + badgesHtml(st) +
                ' <span class="mono muted" style="font-size:12px;">' + escapeHtml(st.code) + " · " + escapeHtml(st.market) + "</span></span>" +
                '<span class="mono" style="font-size:12.5px;">' + fmtPrice(st.close, true) + " · " + (st.has_price_discontinuity ? "기술 보류" : ("기술 " + st.rebound_score + "/5")) + "</span>" +
              "</button></li>"
            );
          }).join("");
        }
      }
      listEl.innerHTML = html;
    }

    qInput.addEventListener("input", function () { renderCmdk(qInput.value); });
    listEl.addEventListener("click", function (e) {
      var btn = e.target.closest("button");
      if (!btn) return;
      var code = btn.getAttribute("data-open-code");
      var href = btn.getAttribute("data-href");
      var trigBefore = lastCmdkTrigger;
      closeCmdk(false);
      if (code) openStockDrawer(code, trigBefore);
      else if (href) window.location.href = href;
    });

    document.querySelectorAll("[data-open-cmdk]").forEach(function (b) {
      b.addEventListener("click", function () { openCmdk(b); });
    });
    document.querySelectorAll("[data-cmdk-close]").forEach(function (b) {
      b.addEventListener("click", function () { closeCmdk(true); });
    });
    document.addEventListener("keydown", function (e) {
      var lb = document.getElementById("lightbox");
      if (lb && !lb.hidden) return;
      trapDrawerFocus(e);
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        if (box.hidden) openCmdk(document.activeElement);
        else closeCmdk(true);
      } else if (e.key === "Escape") {
        if (document.getElementById("tv-modal")) return;
        if (!box.hidden) {
          closeCmdk(true);
          return;
        }
        if (drawerEl && drawerEl.classList.contains("open")) {
          closeStockDrawer();
          return;
        }
      }
    });
  }

  /* ── 호스트 서버 수동 갱신 버튼 & 만화 라이트박스 ── */
  function initMisc() {
    drawerEl = document.getElementById("stock-drawer");
    veilEl = document.getElementById("drawer-veil");
    if (veilEl) veilEl.addEventListener("click", closeStockDrawer);
    var closeBtn = document.getElementById("drawer-close");
    if (closeBtn) closeBtn.addEventListener("click", closeStockDrawer);

    document.querySelectorAll("[data-stock-open]").forEach(function (el) {
      el.addEventListener("click", function (e) {
        var btn = e.target.closest("[data-stock-btn]") || el.querySelector("[data-stock-btn]") || el;
        openStockDrawer(el.getAttribute("data-stock-open"), btn);
      });
    });

    // P1: Keep breadth flat tooltip strictly inside viewport [8px .. innerWidth-8px] at any ratio (0%..100%)
    var tipAdjusting = false;
    window.__krxPositionBreadthTip = function positionBreadthTip(pill) {
      var tip = pill ? pill.querySelector(".breadth-flat-tip") : null;
      if (!pill || !tip || tipAdjusting) return;
      tipAdjusting = true;
      try {
        var wasHidden = window.getComputedStyle(tip).display === "none";
        if (wasHidden) tip.style.display = "block";
        pill.style.setProperty("--tip-shift", "0px");
        var track = pill.closest("[data-bar-track]");
        var midRaw = track ? parseFloat(track.style.getPropertyValue("--mid")) : 50;
        var preferred = (!isNaN(midRaw) && midRaw > 50) ? "left" : "right";
        pill.setAttribute("data-tip-side", preferred);
        var vw = window.innerWidth || document.documentElement.clientWidth || 390;
        var pad = 8;
        var r = tip.getBoundingClientRect();
        if (r.left < pad || r.right > vw - pad) {
          var alt = preferred === "left" ? "right" : "left";
          pill.setAttribute("data-tip-side", alt);
          r = tip.getBoundingClientRect();
          if (r.left < pad || r.right > vw - pad) {
            pill.setAttribute("data-tip-side", "below");
            r = tip.getBoundingClientRect();
            var shift = 0;
            if (r.left < pad) shift = pad - r.left;
            else if (r.right > vw - pad) shift = (vw - pad) - r.right;
            pill.style.setProperty("--tip-shift", Math.round(shift) + "px");
          }
        }
        if (wasHidden) tip.style.display = "";
      } finally {
        tipAdjusting = false;
      }
    };
    document.querySelectorAll("[data-bar-pill]").forEach(function (pill) {
      pill.addEventListener("mouseenter", function () { window.__krxPositionBreadthTip(pill); });
      pill.addEventListener("focusin", function () { window.__krxPositionBreadthTip(pill); });
      pill.addEventListener("click", function () { window.__krxPositionBreadthTip(pill); });
      var track = pill.closest("[data-bar-track]");
      if (track && typeof MutationObserver !== "undefined") {
        var mo = new MutationObserver(function () {
          if (document.activeElement === pill || pill.matches(":hover")) {
            window.__krxPositionBreadthTip(pill);
          }
        });
        mo.observe(track, { attributes: true, attributeFilter: ["style"] });
      }
    });
    window.addEventListener("resize", function () {
      document.querySelectorAll("[data-bar-pill]").forEach(function (pill) {
        if (document.activeElement === pill || pill.matches(":hover")) {
          window.__krxPositionBreadthTip(pill);
        }
      });
    });

    document.querySelectorAll("[data-topic-idx]").forEach(function (el) {
      el.addEventListener("click", function () {
        document.querySelectorAll(".topic-card.is-target").forEach(function (c) { c.classList.remove("is-target"); });
        openTopicDrawer(Number(el.getAttribute("data-topic-idx")));
      });
    });

    function scrollToTopicHash(smooth) {
      var hash = window.location.hash || "";
      if (!/^#topic-\d+$/.test(hash)) return;
      var el = document.getElementById(hash.slice(1));
      if (!el) return;
      document.querySelectorAll(".topic-card.is-target").forEach(function (c) { c.classList.remove("is-target"); });
      el.classList.add("is-target");
      var rect = el.getBoundingClientRect();
      var targetY = Math.max(0, window.scrollY + rect.top - (window.innerHeight - rect.height) / 2);
      window.scrollTo({ top: targetY, behavior: smooth ? "smooth" : "auto" });
    }
    if (/^#topic-\d+$/.test(window.location.hash || "")) {
      scrollToTopicHash(false);
      var comicImg = document.querySelector(".comic-sheet-full img");
      if (comicImg && !comicImg.complete) {
        comicImg.addEventListener("load", function () { scrollToTopicHash(true); }, { once: true });
      }
      window.addEventListener("load", function () {
        window.requestAnimationFrame(function () { scrollToTopicHash(false); });
      }, { once: true });
    }
    window.addEventListener("hashchange", function () { scrollToTopicHash(true); });

    var lb = document.getElementById("lightbox");
    var lbImg = document.getElementById("lightbox-img");
    var lbCloseBtn = document.getElementById("lightbox-close");
    var lbZoomBtn = document.getElementById("lightbox-zoom");
    var lbStage = document.getElementById("lightbox-stage");
    if (lb && lbImg) {
      var lbTrigger = null;
      var setLightboxInert = function (active) {
        if (!document.body || !document.body.children) return;
        Array.from(document.body.children).forEach(function (el) {
          if (el === lb || (typeof el.contains === "function" && el.contains(lb))) return;
          if (active) {
            if (!el.hasAttribute("data-lb-prev-aria-hidden")) {
              el.setAttribute("data-lb-prev-aria-hidden", el.getAttribute("aria-hidden") || "");
            }
            el.setAttribute("aria-hidden", "true");
            try { el.inert = true; } catch (e) {}
          } else if (el.hasAttribute("data-lb-prev-aria-hidden")) {
            var prev = el.getAttribute("data-lb-prev-aria-hidden");
            el.removeAttribute("data-lb-prev-aria-hidden");
            if (prev) el.setAttribute("aria-hidden", prev);
            else el.removeAttribute("aria-hidden");
            try { el.inert = false; } catch (e) {}
          }
        });
      };
      var syncLightboxZoomUi = function (full) {
        var on = Boolean(full);
        lb.classList.toggle("is-zoom-full", on);
        if (lbImg) {
          if (on) {
            var vw = (typeof window !== "undefined" && window.innerWidth) ? window.innerWidth : 1280;
            var fitW = Math.min(1040, Math.max(280, vw - 32));
            var natW = Number(lbImg.naturalWidth || 0);
            var targetW = Math.max(natW, Math.round(fitW * 1.55), vw <= 640 ? 900 : 1440);
            lbImg.style.width = targetW + "px";
          } else {
            lbImg.style.width = "";
          }
        }
        if (lbZoomBtn) {
          lbZoomBtn.setAttribute("aria-pressed", on ? "true" : "false");
          var lblSpan = lbZoomBtn.querySelector(".lb-zoom-lbl");
          if (lblSpan) lblSpan.textContent = on ? "화면 맞춤" : "확대 보기";
          else lbZoomBtn.textContent = on ? "🔍 화면 맞춤" : "🔍 확대 보기";
        }
      };
      var lbDesc = document.getElementById("lightbox-desc");
      var closeLightbox = function () {
        if (lb.hidden) return;
        lb.hidden = true;
        if (lbImg) lbImg.removeAttribute("aria-describedby");
        if (lbDesc) lbDesc.textContent = "";
        syncLightboxZoomUi(false);
        setLightboxInert(false);
        if (lbTrigger && typeof lbTrigger.focus === "function") {
          try { lbTrigger.focus(); } catch (e) {}
        }
        lbTrigger = null;
      };
      window.__krxCloseLightbox = closeLightbox;
      document.querySelectorAll(".zoomable-comic, .comic-img-wrap img, .comic-sheet-full img, [data-lightbox]").forEach(function (img) {
        if (!img.hasAttribute("tabindex")) img.setAttribute("tabindex", "0");
        if (!img.hasAttribute("role")) img.setAttribute("role", "button");
        var openLb = function () {
          lbTrigger = img;
          lbImg.src = img.src;
          lbImg.alt = img.alt || "";
          if (lbDesc) {
            var srcDescId = img.getAttribute("aria-describedby");
            var srcDescEl = srcDescId ? document.getElementById(srcDescId) : null;
            var descTxt = (srcDescEl && srcDescEl.textContent) ? srcDescEl.textContent.trim() : (img.alt || "");
            if (descTxt) {
              lbDesc.textContent = descTxt;
              lbImg.setAttribute("aria-describedby", "lightbox-desc");
            } else {
              lbDesc.textContent = "";
              lbImg.removeAttribute("aria-describedby");
            }
          }
          syncLightboxZoomUi(false);
          if (lbStage) { lbStage.scrollTop = 0; lbStage.scrollLeft = 0; }
          lb.hidden = false;
          setLightboxInert(true);
          if (lbCloseBtn) {
            try { lbCloseBtn.focus(); } catch (e) {}
          }
        };
        img.addEventListener("click", openLb);
        img.addEventListener("keydown", function (ev) {
          if (ev.key === "Enter" || ev.key === " ") {
            ev.preventDefault();
            openLb();
          }
        });
      });
      if (lbZoomBtn) {
        lbZoomBtn.addEventListener("click", function (ev) {
          ev.stopPropagation();
          syncLightboxZoomUi(!lb.classList.contains("is-zoom-full"));
        });
      }
      if (lbCloseBtn) {
        var lbCloseHadKeyDown = false;
        lbCloseBtn.addEventListener("keydown", function (ev) {
          if (ev.key === "Enter" || ev.key === " ") lbCloseHadKeyDown = true;
        });
        lbCloseBtn.addEventListener("keypress", function (ev) {
          if ((ev.key === "Enter" || ev.key === " ") && !lbCloseHadKeyDown) ev.preventDefault();
        });
        lbCloseBtn.addEventListener("keyup", function (ev) {
          if ((ev.key === "Enter" || ev.key === " ") && !lbCloseHadKeyDown) ev.preventDefault();
          lbCloseHadKeyDown = false;
        });
        lbCloseBtn.addEventListener("click", function (ev) {
          ev.stopPropagation();
          closeLightbox();
        });
      }
      if (lbImg) {
        lbImg.addEventListener("click", function (ev) {
          ev.stopPropagation();
          syncLightboxZoomUi(!lb.classList.contains("is-zoom-full"));
        });
      }
      lb.addEventListener("click", function (ev) {
        if (ev.target === lb || ev.target === lbStage) closeLightbox();
      });
      document.addEventListener("keydown", function (ev) {
        if (lb.hidden) return;
        if ((ev.metaKey || ev.ctrlKey) && ev.key.toLowerCase() === "k") {
          ev.preventDefault();
          if (typeof ev.stopImmediatePropagation === "function") ev.stopImmediatePropagation();
          return;
        }
        if (ev.key === "Escape") {
          ev.preventDefault();
          if (typeof ev.stopImmediatePropagation === "function") ev.stopImmediatePropagation();
          closeLightbox();
          return;
        }
        if (ev.key === "Tab") {
          var focusables = Array.from(
            lb.querySelectorAll('button:not([disabled]), a[href], [tabindex]:not([tabindex="-1"])')
          ).filter(function (el) { return !el.hidden; });
          if (!focusables.length) return;
          ev.preventDefault();
          if (typeof ev.stopImmediatePropagation === "function") ev.stopImmediatePropagation();
          var curIdx = focusables.indexOf(document.activeElement);
          var nextIdx;
          if (curIdx < 0) nextIdx = ev.shiftKey ? focusables.length - 1 : 0;
          else nextIdx = (curIdx + (ev.shiftKey ? -1 : 1) + focusables.length) % focusables.length;
          focusables[nextIdx].focus();
          return;
        }
        if (lbStage) {
          var scrollKeys = {
            ArrowDown: [0, 80],
            ArrowUp: [0, -80],
            ArrowRight: [80, 0],
            ArrowLeft: [-80, 0],
            PageDown: [0, 360],
            PageUp: [0, -360],
          };
          if (Object.prototype.hasOwnProperty.call(scrollKeys, ev.key)) {
            ev.preventDefault();
            if (typeof ev.stopImmediatePropagation === "function") ev.stopImmediatePropagation();
            var d = scrollKeys[ev.key];
            if (typeof lbStage.scrollBy === "function") lbStage.scrollBy(d[0], d[1]);
            else {
              lbStage.scrollLeft = Math.max(0, (lbStage.scrollLeft || 0) + d[0]);
              lbStage.scrollTop = Math.max(0, (lbStage.scrollTop || 0) + d[1]);
            }
          } else if (ev.key === "Home") {
            ev.preventDefault();
            if (typeof ev.stopImmediatePropagation === "function") ev.stopImmediatePropagation();
            lbStage.scrollTop = 0;
            lbStage.scrollLeft = 0;
          } else if (ev.key === "End") {
            ev.preventDefault();
            if (typeof ev.stopImmediatePropagation === "function") ev.stopImmediatePropagation();
            lbStage.scrollTop = lbStage.scrollHeight || 99999;
          }
        }
      });
    }

    var refBtn = document.getElementById("refresh-btn");
    if (refBtn) {
      refBtn.addEventListener("click", function () {
        refBtn.disabled = true;
        var lab = refBtn.querySelector(".refresh-label");
        if (lab) lab.textContent = "수집 중…";
        fetch(API_PREFIX + "/refresh", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ fast: false }),
        })
          .then(function (r) {
            if (!r.ok) throw new Error("HTTP " + r.status);
            return r.json();
          })
          .then(function () {
            if (lab) lab.textContent = "백그라운드 갱신 시작됨";
            setTimeout(function () {
              refBtn.disabled = false;
              if (lab) lab.textContent = "지금 갱신";
            }, 4000);
          })
          .catch(function () {
            refBtn.disabled = false;
            if (lab) lab.textContent = "권한/오류 확인";
            setTimeout(function () { if (lab) lab.textContent = "지금 갱신"; }, 2500);
          });
      });
    }
  }

  function fmtEok(v) {
    if (v === null || v === undefined || isNaN(v)) return "—";
    var n = Math.round(Number(v));
    var sign = n > 0 ? "+" : (n < 0 ? "-" : "");
    var av = Math.abs(n);
    if (av >= 10000) {
      var jo = Math.floor(av / 10000);
      var rem = av % 10000;
      return rem ? (sign + jo.toLocaleString("ko-KR") + "조 " + rem.toLocaleString("ko-KR") + "억") : (sign + jo.toLocaleString("ko-KR") + "조");
    }
    return sign + av.toLocaleString("ko-KR") + "억";
  }

  function applyDirectionClass(el, num) {
    if (!el) return;
    el.classList.remove("up", "down", "muted");
    if (num === null || num === undefined || isNaN(num) || Number(num) === 0) el.classList.add("muted");
    else if (Number(num) > 0) el.classList.add("up");
    else el.classList.add("down");
  }

  function applyLiveMacroDom(macro) {
    if (!macro || !Array.isArray(macro.indices)) return;
    var updEl = document.getElementById("macro-updated-at");
    if (updEl && macro.updated_at) updEl.textContent = macro.updated_at;

    macro.indices.forEach(function (idx) {
      // P1-02: Preserve last valid static/live readout on partial upstream null failure
      if (!idx || idx.close === null || idx.close === undefined || isNaN(Number(idx.close))) return;
      var valStr = fmtMacroNum(idx.close, idx.unit, false);
      var miniValStr = fmtMacroNum(idx.close, idx.unit, true);
      var chgStr = fmtPct(idx.change_pct, true, 2);

      // 1) Top ticker strip (all 4 pages)
      var tk = document.querySelector('[data-live-tk="' + idx.id + '"]');
      if (tk) {
        var tkv = tk.querySelector("[data-tk-val]");
        var tkc = tk.querySelector("[data-tk-chg]");
        if (tkv) tkv.textContent = valStr;
        if (tkc) { tkc.textContent = chgStr; applyDirectionClass(tkc, idx.change_pct); }
        tk.title = (idx.source || "") + " · " + (idx.observed_at || "") + " (" + (idx.session || "") + ")";
      }

      // 2) Home KOSPI/KOSDAQ main cards
      var box = document.querySelector('[data-live-box="' + idx.id + '"]');
      if (box) {
        var cEl = box.querySelector("[data-live-close]");
        var chEl = box.querySelector("[data-live-chg]");
        var sEl = box.querySelector("[data-live-sess]");
        var oEl = box.querySelector("[data-live-obs]");
        if (cEl) cEl.textContent = valStr;
        if (chEl) { chEl.textContent = chgStr; applyDirectionClass(chEl, idx.change_pct); }
        if (sEl && idx.session !== undefined && idx.session !== null) {
          sEl.textContent = idx.session;
          sEl.hidden = !String(idx.session).trim();
        }
        if (oEl && idx.observed_at !== undefined && idx.observed_at !== null) {
          oEl.textContent = idx.observed_at;
          oEl.hidden = !String(idx.observed_at).trim();
        }
      }

      // 3) Home global 4-col mini cards + US hero summary cells (VIX/US10Y/DXY)
      var mini = document.querySelector('[data-live-mini="' + idx.id + '"]');
      if (mini) {
        var mcEl = mini.querySelector("[data-live-close]");
        var mchEl = mini.querySelector("[data-live-chg]");
        var msEl = mini.querySelector("[data-live-sess]");
        var moEl = mini.querySelector("[data-live-obs]");
        if (mcEl) mcEl.textContent = miniValStr;
        if (mchEl) { mchEl.textContent = chgStr; applyDirectionClass(mchEl, idx.change_pct); }
        if (msEl && idx.session !== undefined && idx.session !== null) {
          msEl.textContent = idx.session;
          msEl.hidden = !String(idx.session).trim();
        }
        if (moEl && idx.observed_at !== undefined && idx.observed_at !== null) {
          moEl.textContent = idx.observed_at;
          moEl.hidden = !String(idx.observed_at).trim();
        }
      }
      var sumEl = document.querySelector('[data-live-summary="' + idx.id + '"]');
      if (sumEl) {
        sumEl.textContent = idx.unit === "%" ? (Number(idx.close).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + "%") : Number(idx.close).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
        if (idx.id === "VIX" && idx.change_pct !== null && idx.change_pct !== undefined) {
          sumEl.classList.remove("up", "down");
          if (Number(idx.change_pct) < 0) sumEl.classList.add("up");
          else if (Number(idx.change_pct) > 0) sumEl.classList.add("down");
        }
      }
    });

    // 4) Home breadth + investor flows (KOSPI/KOSDAQ) — P0-2: require ALL 5 counts valid & total > 0!
    function isFiniteCount(v) {
      return v !== null && v !== undefined && v !== "" && typeof Number(v) === "number" && isFinite(Number(v)) && Number(v) >= 0;
    }
    var br = macro.breadth || {};
    Object.keys(br).forEach(function (sym) {
      var b = br[sym];
      if (!b) return;
      var allPresent = isFiniteCount(b.upper) && isFiniteCount(b.rise) && isFiniteCount(b.steady) && isFiniteCount(b.fall) && isFiniteCount(b.lower);
      var upN = allPresent ? (Number(b.rise) + Number(b.upper)) : 0;
      var dnN = allPresent ? (Number(b.fall) + Number(b.lower)) : 0;
      var flN = allPresent ? Number(b.steady) : 0;
      var rawTot = allPresent ? (upN + dnN + flN) : 0;

      var bBox = document.querySelector('[data-live-breadth="' + sym + '"]');
      if (bBox) {
        var elUp = bBox.querySelector("[data-b-up]");
        var elUpP = bBox.querySelector("[data-b-uppct]");
        var elDn = bBox.querySelector("[data-b-dn]");
        var elDnP = bBox.querySelector("[data-b-dnpct]");
        var elFl = bBox.querySelector("[data-b-fl]");
        var barWrap = bBox.querySelector("[data-bar-wrap]");
        var barEmpty = bBox.querySelector("[data-bar-empty]");
        var barUp = bBox.querySelector("[data-bar-up]");
        var barFl = bBox.querySelector("[data-bar-fl]");
        var barDn = bBox.querySelector("[data-bar-dn]");
        var track = bBox.querySelector("[data-bar-track]");
        var ptr = bBox.querySelector("[data-bar-ptr]");
        var pill = bBox.querySelector("[data-bar-pill]");
        if (!allPresent || rawTot <= 0) {
          if (elUp) elUp.textContent = "—";
          if (elUpP) elUpP.textContent = "(미집계)";
          if (elDn) elDn.textContent = "—";
          if (elDnP) elDnP.textContent = "(미집계)";
          if (barWrap) {
            barWrap.hidden = true;
            barWrap.removeAttribute("title");
          }
          if (track) track.hidden = true;
          if (barEmpty) barEmpty.hidden = false;
        } else {
          var upPct = Math.round((upN * 10000) / rawTot) / 100;
          var flPct = Math.round((flN * 10000) / rawTot) / 100;
          var dnPct = Math.max(0, Math.round((100 - upPct - flPct) * 100) / 100);
          var flatMid = Math.round((upPct + flPct / 2) * 100) / 100;
          if (barWrap) {
            barWrap.hidden = false;
            barWrap.title = "상승 " + fmtInt(upN) + " / 보합(변동없음 0%) " + fmtInt(flN) + " / 하락 " + fmtInt(dnN);
          }
          if (track) track.hidden = false;
          if (barEmpty) barEmpty.hidden = true;
          if (elUp) elUp.textContent = fmtInt(upN);
          if (elUpP) elUpP.textContent = "(" + Math.round(upPct) + "%)";
          if (elDn) elDn.textContent = fmtInt(dnN);
          if (elDnP) elDnP.textContent = "(" + Math.round(dnPct) + "%)";
          if (elFl) elFl.textContent = "보합 " + fmtInt(flN);
          if (barUp) barUp.style.width = upPct + "%";
          if (barFl) barFl.style.width = flPct + "%";
          if (barDn) barDn.style.width = dnPct + "%";
          if (track) track.style.setProperty("--mid", flatMid + "%");
          if (ptr) ptr.style.left = flatMid + "%";
          if (pill) {
            pill.setAttribute("data-tip-side", flatMid > 50 ? "left" : "right");
            if (typeof window.__krxPositionBreadthTip === "function" && (document.activeElement === pill || pill.matches(":hover"))) {
              window.__krxPositionBreadthTip(pill);
            }
          }
        }
      }

      var fBox = document.querySelector('[data-live-flow="' + sym + '"]');
      if (fBox) {
        var fFor = fBox.querySelector("[data-f-for]");
        var fInst = fBox.querySelector("[data-f-inst]");
        var fPers = fBox.querySelector("[data-f-pers]");
        if (fFor) { fFor.textContent = fmtEok(b.foreign_eok); applyDirectionClass(fFor, b.foreign_eok); }
        if (fInst) { fInst.textContent = fmtEok(b.institution_eok); applyDirectionClass(fInst, b.institution_eok); }
        if (fPers) { fPers.textContent = fmtEok(b.personal_eok); applyDirectionClass(fPers, b.personal_eok); }
      }
    });

    // P1-04: Live-update CNN Fear & Greed strip on US home dashboard when valid score is present
    var fg = macro.fear_greed;
    var fgBox = document.querySelector("[data-us-fg]");
    if (fgBox && fg && fg.score !== null && fg.score !== undefined && isFinite(Number(fg.score))) {
      var sVal = Number(fg.score);
      var elSc = fgBox.querySelector("[data-fg-score]");
      var elPr = fgBox.querySelector("[data-fg-prev]");
      var elWk = fgBox.querySelector("[data-fg-week]");
      if (elSc) {
        elSc.textContent = Math.round(sVal) + (fg.rating_ko ? (" " + fg.rating_ko) : "");
        elSc.classList.remove("up", "down");
        if (sVal >= 55) elSc.classList.add("up");
        else if (sVal <= 45) elSc.classList.add("down");
      }
      if (elPr && fg.previous_close !== null && fg.previous_close !== undefined && isFinite(Number(fg.previous_close))) {
        elPr.textContent = Math.round(Number(fg.previous_close)) + "점";
      }
      if (elWk && fg.previous_1_week !== null && fg.previous_1_week !== undefined && isFinite(Number(fg.previous_1_week))) {
        elWk.textContent = Math.round(Number(fg.previous_1_week)) + "점";
      }
    }
  }

  function runPublicRefresh(manual) {
    if (IS_RE) return;
    var btn = document.getElementById("public-refresh-btn");
    var lab = btn ? btn.querySelector(".refresh-label") : null;
    if (manual && btn) {
      btn.disabled = true;
      if (lab) lab.textContent = "갱신 중…";
    }
    var ts = Date.now();
    // 1) Fetch 60s edge-cached 1-minute live macro/breadth (never overwrite UI on 503/0-valid outage!)
    var pMacro = fetchJson(API_PREFIX + "/live-macro?t=" + ts, { cache: "no-store" })
      .then(function (m) {
        if (m && m.ok !== false && (m.valid_count === undefined || m.valid_count > 0)) {
          applyLiveMacroDom(m);
          return m;
        }
        return null;
      })
      .catch(function () { return null; });

    // 2) Reload latest published snapshot/stocks/open-drawer atomically BEFORE committing so list & detail NEVER mix generations!
    var pSnap = manual
      ? (function () {
          var myEpoch = ++refreshEpoch;
          manualRefreshInFlight += 1;
          return fetchJson(API_PREFIX + "/snapshot.json?t=" + ts, { cache: "no-store" })
            .then(function (snap) {
              if (!hasValidSnapshotTag(snap)) throw new Error("invalid snapshot");
              var nextStrict = Boolean(snap && snap.meta && snap.meta.release_tag);
              var nextTag = extractReleaseTag(snap);
              var cmdkEl = document.getElementById("cmdk");
              var cmdkOpen0 = Boolean(cmdkEl && !cmdkEl.hidden);
              var needAll = Boolean(state.allStocks || allStocksInFlightCount > 0 || cmdkOpen0 || screenerTabNeedsAllStocks());
              var drawerOpen = Boolean(drawerEl && drawerEl.classList.contains("open") && activeDrawerCode);
              var openCode = drawerOpen ? activeDrawerCode : null;
              var openBkt = (openCode && IS_STATIC) ? detailBucket(openCode) : null;

              var pIdx = needAll
                ? fetchJson(API_PREFIX + "/stocks.json" + releaseQueryFor(nextTag, ts), { cache: "no-store" }).then(function (idxData) {
                    if (!isValidStocksPayload(idxData, snap, nextTag)) {
                      throw new Error("stocks generation or completeness mismatch");
                    }
                    return idxData;
                  })
                : Promise.resolve(null);

              var pDrawerShard = openBkt
                ? fetchJson(API_PREFIX + "/details/" + openBkt + ".json" + releaseQueryFor(nextTag, ts), { cache: "no-store" }).then(function (map) {
                    var item = map && map[openCode];
                    if (!item || !isPayloadTagCompatible(item.release_tag, nextTag)) {
                      throw new Error("detail generation mismatch");
                    }
                    return map || {};
                  })
                : Promise.resolve(null);

              return Promise.all([pIdx, pDrawerShard]).then(function (pair) {
                if (myEpoch !== refreshEpoch) return null;
                var idxData = pair[0];
                var shardMap = pair[1];
                var cmdkOpenNow = Boolean(cmdkEl && !cmdkEl.hidden);
                var needLateIdx = !idxData && Boolean(
                  (state.allStocks && state.allStocksTag !== nextTag) ||
                  allStocksInFlightCount > 0 ||
                  cmdkOpenNow ||
                  screenerTabNeedsAllStocks()
                );
                var pFinalIdx = needLateIdx
                  ? fetchJson(API_PREFIX + "/stocks.json" + releaseQueryFor(nextTag, ts), { cache: "no-store" }).then(function (idx2) {
                      if (!isValidStocksPayload(idx2, snap, nextTag)) {
                        throw new Error("stocks late generation or completeness mismatch");
                      }
                      return idx2;
                    })
                  : Promise.resolve(idxData);
                return pFinalIdx.then(function (finalIdx) {
                  if (myEpoch !== refreshEpoch) return null;
                  state.snapshot = snap;
                  state.releaseTagStrict = nextStrict;
                  if (nextTag) state.releaseTag = nextTag;
                  allStocksReqSeq += 1;
                  if (finalIdx) {
                    state.allStocks = finalIdx.items;
                    state.allStocksTag = finalIdx.release_tag || state.releaseTag;
                    state.allStocksStatus = "ready";
                    allStocksPromise = null;
                  } else if (state.allStocks && state.allStocksTag !== state.releaseTag) {
                    state.allStocks = null;
                    state.allStocksTag = "";
                    state.allStocksStatus = "idle";
                    allStocksPromise = null;
                  }
                  state.detailShards = {};
                  if (openBkt && shardMap) state.detailShards[openBkt] = shardMap;
                  state.featuredDetails = null;
                  if (document.getElementById("screener-root")) renderScreener();
                  if (typeof rerenderOpenCmdk === "function") rerenderOpenCmdk();
                  if (drawerEl && drawerEl.classList.contains("open") && activeDrawerCode) {
                    var hasStagedShard = Boolean(openBkt && activeDrawerCode === openCode && state.detailShards[openBkt]);
                    openStockDrawer(activeDrawerCode, null, { forceNoStore: !hasStagedShard });
                  }
                  return snap;
                });
              });
            })
            .catch(function () { return null; })
            .then(function (resSnap) {
              manualRefreshInFlight = Math.max(0, manualRefreshInFlight - 1);
              // Codex 6.3 R12 P1-2: If manual refresh bumped refreshEpoch (invalidating any pending initial stocks fetch) and failed,
              // transition allStocksStatus cleanly to "error" and render retry UI instead of staying stuck in "loading" forever!
              if (!resSnap && myEpoch === refreshEpoch && (!state.allStocks || state.allStocksTag !== state.releaseTag)) {
                allStocksPromise = null;
                state.allStocksStatus = "error";
                if (document.getElementById("screener-root") && screenerTabNeedsAllStocks()) {
                  renderScreener();
                }
              }
              return resSnap;
            });
        })()
      : Promise.resolve(null);

    // 3) Traffic-driven visitor sensor: ping /api/refresh-signal ONLY on KR pages (P1-03: US visits must not trigger KR batch)
    var pSignal = IS_US
      ? Promise.resolve(null)
      : fetch("/api/refresh-signal", { method: "POST" })
          .then(function (r) { return r.ok ? r.json() : null; })
          .catch(function () { return null; });

    Promise.all([pMacro, pSnap, pSignal]).then(function (res) {
      if (!manual || !btn) return;
      var mac = res[0];
      var snapOk = Boolean(res[1]);
      var sig = res[2];
      if (lab) {
        if (!snapOk) lab.textContent = "데이터 일시 지연 · 직전 기준 유지";
        else if (!mac) lab.textContent = "시세 일시 지연 · 직전 기준 유지";
        else if (sig && sig.queued) lab.textContent = "지수 반영 · 원장 갱신 접수";
        else lab.textContent = "최신 지수 반영됨";
      }
      setTimeout(function () {
        btn.disabled = false;
        if (lab) lab.textContent = "시세 갱신";
      }, 3000);
    });
  }

  /* ── F&Q 의견·질문·제안 게시판 + 상단 알림 점 (battery Feedback + nihonchizu comments 패턴) ── */
  var FAQ_SEEN_KEY = "krx_faq_seen_v1";
  var FAQ_API = "/api/faq";
  var FAQ_MAX = 600;
  var FAQ_KINDS = {
    issue: { label: "불편", hint: "쓰다가 막히거나 숫자가 이상한 것", ph: "예) 모바일에서 특정 종목 차트가 잘려서 보입니다" },
    question: { label: "질문", hint: "이 지표·기능은 어떻게 보나요?", ph: "예) 재무 4/4에서 영업이익 감소 경고는 어떤 기준인가요?" },
    idea: { label: "제안", hint: "이런 기능·종목 정보도 넣어 주세요", ph: "예) 스크리너에서 시가총액 1조 이상만 보는 필터도 넣어주세요!" },
  };
  var FAQ_SCREENS = {
    home: "모닝 브리핑",
    screener: "반등 스크리너",
    comic: "오늘의 국장",
    guide: "초보자 가이드",
  };
  var FAQ_ERR = {
    "not-configured": "게시판 저장소를 준비 중입니다 — 잠시 뒤 다시 시도해 주세요",
    "slow-down": "조금만 천천히요 — 10분에 5건까지 남길 수 있어요",
    busy: "오늘 글이 너무 많이 모였어요 — 내일 다시 남겨 주세요",
    empty: "내용을 먼저 적어 주세요",
    "too-long": FAQ_MAX + "자까지 적을 수 있어요",
    "too-many-replies": "답글 한도에 도달했습니다",
    forbidden: "권한이 없거나 비밀번호가 다릅니다",
    "admin-not-configured": "Cloudflare 환경변수 ADMIN_KEY가 아직 설정되지 않았습니다",
    "not-found": "이미 삭제되었거나 찾을 수 없는 항목입니다",
    "retry-later": "잠시 요청이 몰렸어요 — 2초 뒤 다시 눌러 주세요",
    network: "연결이 원활하지 않아요 — 잠시 뒤 다시 시도해 주세요",
  };

  function faqSay(code) {
    return FAQ_ERR[code] || FAQ_ERR.network;
  }

  function faqAgo(ts) {
    var ms = Number(ts) || 0;
    if (!ms) return "";
    var s = Math.max(0, (Date.now() - ms) / 1000);
    if (s < 60) return "방금";
    if (s < 3600) return Math.floor(s / 60) + "분 전";
    if (s < 86400) return Math.floor(s / 3600) + "시간 전";
    if (s < 86400 * 7) return Math.floor(s / 86400) + "일 전";
    var d = new Date(ms);
    return d.getFullYear() + "." + String(d.getMonth() + 1).padStart(2, "0") + "." + String(d.getDate()).padStart(2, "0");
  }

  function faqWrapSelection(value, start, end, mark) {
    var before = value.slice(0, start);
    var picked = value.slice(start, end);
    var after = value.slice(end);
    if (before.endsWith(mark) && after.startsWith(mark)) {
      return {
        value: before.slice(0, -mark.length) + picked + after.slice(mark.length),
        start: start - mark.length,
        end: end - mark.length,
      };
    }
    return {
      value: before + mark + picked + mark + after,
      start: start + mark.length,
      end: end + mark.length,
    };
  }

  // XSS-safe DOM-only inline markdown (**bold**, *italic*, `code`, newlines) — never uses innerHTML
  function appendRichText(parent, rawText) {
    var lines = String(rawText || "").split("\n");
    var tokenRe = /(\*\*[^*\n]+\*\*|`[^`\n]+`|\*[^*\n]+\*)/g;
    lines.forEach(function (line, li) {
      if (li > 0) parent.appendChild(document.createElement("br"));
      var last = 0;
      var m;
      tokenRe.lastIndex = 0;
      while ((m = tokenRe.exec(line)) !== null) {
        if (m.index > last) {
          parent.appendChild(document.createTextNode(line.slice(last, m.index)));
        }
        var tok = m[0];
        var node;
        if (tok.startsWith("**") && tok.endsWith("**")) {
          node = document.createElement("strong");
          node.textContent = tok.slice(2, -2);
        } else if (tok.startsWith("`") && tok.endsWith("`")) {
          node = document.createElement("code");
          node.textContent = tok.slice(1, -1);
        } else {
          node = document.createElement("em");
          node.textContent = tok.slice(1, -1);
        }
        parent.appendChild(node);
        last = m.index + tok.length;
      }
      if (last < line.length) {
        parent.appendChild(document.createTextNode(line.slice(last)));
      }
    });
  }

  function markFaqSeen(ts) {
    try {
      localStorage.setItem(FAQ_SEEN_KEY, String(ts || Date.now()));
    } catch (e) {}
    var dot = document.getElementById("faq-bell-dot");
    if (dot) dot.hidden = true;
  }

  function initFaqBell() {
    var bell = document.getElementById("faq-bell");
    var dot = document.getElementById("faq-bell-dot");
    if (!bell || !dot || document.getElementById("faq-root")) return;
    fetch(FAQ_API + "?meta=1", { cache: "no-store" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        if (!d || !d.enabled) return;
        var seen = 0;
        try { seen = Number(localStorage.getItem(FAQ_SEEN_KEY) || 0); } catch (e) {}
        var latest = Number(d.latest_updated_at || 0);
        var openN = Number(d.open_count || 0);
        if (latest > seen) {
          dot.hidden = false;
          bell.title = "새 F&Q 소식이 있습니다 (열려 있는 항목 " + openN + "건)";
        } else if (openN > 0) {
          bell.title = "F&Q · 열려 있는 항목 " + openN + "건";
        }
      })
      .catch(function () {});
  }

  function initFaqPage() {
    var root = document.getElementById("faq-root");
    if (!root) return;

    var form = document.getElementById("faq-form");
    var kindGroup = document.getElementById("faq-kind-group");
    var kindHint = document.getElementById("faq-kind-hint");
    var nameInput = document.getElementById("faq-name");
    var screenSelect = document.getElementById("faq-screen");
    var bodyInput = document.getElementById("faq-body");
    var trapInput = document.getElementById("faq-trap");
    var submitBtn = document.getElementById("faq-submit");
    var statusEl = document.getElementById("faq-status");
    var countEl = document.getElementById("faq-count");
    var openCountEl = document.getElementById("faq-open-count");
    var openListEl = document.getElementById("faq-open-list");
    var donePanelEl = document.getElementById("faq-done-panel");
    var doneCountEl = document.getElementById("faq-done-count");
    var doneListEl = document.getElementById("faq-done-list");
    var adminBarEl = document.getElementById("faq-admin-bar");
    var adminBtnEl = document.getElementById("faq-admin-btn");

    var currentKind = "issue";
    var adminKey = "";
    var isAdmin = false;
    var adminConfigured = true;
    var busy = false;
    var boardState = {
      openItems: [],
      doneItems: [],
      openCount: null,
      doneCount: null,
      totalCount: 0,
      openNextCursor: null,
      doneNextCursor: null,
    };
    var pendingNoteReqId = "";

    function makeClientReqId() {
      return "req_" + Date.now().toString(36) + "_" + Math.random().toString(36).slice(2, 10);
    }

    function setStatus(msg, cls) {
      if (!statusEl) return;
      statusEl.textContent = msg || "";
      statusEl.className = "faq-status" + (cls ? " " + cls : "");
    }

    function updateCounter() {
      var val = bodyInput ? bodyInput.value : "";
      var len = Array.from(val).length;
      if (countEl) countEl.textContent = len + "/" + FAQ_MAX;
      if (submitBtn) submitBtn.disabled = busy || !val.trim() || len > FAQ_MAX;
    }

    function apiCall(url, opts) {
      var init = Object.assign({ cache: "no-store" }, opts || {});
      init.headers = Object.assign({}, init.headers || {});
      if (adminKey) init.headers["X-Admin-Key"] = adminKey;
      return fetch(url, init)
        .then(function (r) {
          return r.json().catch(function () { return { error: "network" }; }).then(function (data) {
            return { ok: r.ok && !data.error, status: r.status, data: data };
          });
        })
        .catch(function () {
          return { ok: false, status: 0, data: { error: "network" } };
        });
    }

    if (kindGroup) {
      kindGroup.querySelectorAll("[data-faq-kind]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          currentKind = btn.getAttribute("data-faq-kind") || "issue";
          kindGroup.querySelectorAll("[data-faq-kind]").forEach(function (b) {
            b.classList.toggle("on", b === btn);
          });
          var meta = FAQ_KINDS[currentKind] || FAQ_KINDS.issue;
          if (kindHint) kindHint.textContent = meta.hint;
          if (bodyInput) bodyInput.placeholder = meta.ph;
        });
      });
    }

    if (bodyInput) {
      bodyInput.addEventListener("input", updateCounter);
      bodyInput.addEventListener("keydown", function (e) {
        if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
          e.preventDefault();
          if (form && !submitBtn.disabled) form.requestSubmit();
          return;
        }
        if (!(e.ctrlKey || e.metaKey)) return;
        var marks = { b: "**", i: "*", e: "`" };
        var mark = marks[e.key.toLowerCase()];
        if (!mark) return;
        e.preventDefault();
        var next = faqWrapSelection(bodyInput.value, bodyInput.selectionStart, bodyInput.selectionEnd, mark);
        bodyInput.value = next.value;
        updateCounter();
        window.requestAnimationFrame(function () {
          bodyInput.setSelectionRange(next.start, next.end);
          bodyInput.focus();
        });
      });
    }

    function buildNoteCard(note) {
      var resolved = Boolean(note.resolved_at);
      var card = document.createElement("article");
      card.className = "faq-card" + (resolved ? " resolved" : "");

      // Meta row
      var meta = document.createElement("div");
      meta.className = "faq-card-meta";
      var kInfo = FAQ_KINDS[note.kind] || FAQ_KINDS.question;
      var kTag = document.createElement("span");
      kTag.className = "faq-kind-tag faq-kind-" + (FAQ_KINDS[note.kind] ? note.kind : "question");
      kTag.textContent = kInfo.label;
      meta.appendChild(kTag);

      if (note.screen && FAQ_SCREENS[note.screen]) {
        var sTag = document.createElement("span");
        sTag.className = "faq-screen-tag";
        sTag.textContent = FAQ_SCREENS[note.screen];
        meta.appendChild(sTag);
      }

      var authorEl = document.createElement("span");
      authorEl.className = "faq-author";
      authorEl.textContent = note.author || "익명";
      meta.appendChild(authorEl);

      if (note.is_admin) {
        var admPill = document.createElement("span");
        admPill.className = "faq-admin-pill";
        admPill.textContent = "운영자";
        meta.appendChild(admPill);
      }

      var tm = document.createElement("time");
      if (note.created_at) {
        var dt = new Date(Number(note.created_at));
        tm.dateTime = dt.toISOString();
        tm.title = dt.toLocaleString("ko-KR");
        tm.textContent = faqAgo(note.created_at);
      }
      meta.appendChild(tm);

      if (resolved) {
        var rm = document.createElement("span");
        rm.className = "faq-resolved-meta";
        rm.textContent = "정리됨 · " + faqAgo(note.resolved_at);
        meta.appendChild(rm);
      }
      card.appendChild(meta);

      // Body
      var bodyEl = document.createElement("div");
      bodyEl.className = "faq-body";
      appendRichText(bodyEl, note.body);
      card.appendChild(bodyEl);

      // Replies
      var replies = Array.isArray(note.replies) ? note.replies : [];
      if (replies.length) {
        var ul = document.createElement("ul");
        ul.className = "faq-replies";
        replies.forEach(function (rep) {
          var li = document.createElement("li");
          li.className = "faq-reply-item";
          var rh = document.createElement("div");
          rh.className = "faq-reply-head";
          var ra = document.createElement("span");
          ra.className = "faq-author";
          ra.textContent = rep.author || "익명";
          rh.appendChild(ra);
          if (rep.is_admin) {
            var rp = document.createElement("span");
            rp.className = "faq-admin-pill";
            rp.textContent = "운영자";
            rh.appendChild(rp);
          }
          var rt = document.createElement("time");
          if (rep.created_at) {
            var rdt = new Date(Number(rep.created_at));
            rt.dateTime = rdt.toISOString();
            rt.title = rdt.toLocaleString("ko-KR");
            rt.textContent = faqAgo(rep.created_at);
          }
          rh.appendChild(rt);
          if (isAdmin) {
            var rdel = document.createElement("button");
            rdel.type = "button";
            rdel.className = "faq-link-del";
            rdel.setAttribute("aria-label", "답글 지우기");
            rdel.textContent = "지우기";
            rdel.addEventListener("click", function () {
              if (!window.confirm("이 답글을 지울까요?")) return;
              apiCall(FAQ_API + "?id=" + encodeURIComponent(note.id) + "&reply_id=" + encodeURIComponent(rep.id), {
                method: "DELETE",
              }).then(function (res) {
                if (res.ok) loadBoard();
                else setStatus(faqSay(res.data.error), "err");
              });
            });
            rh.appendChild(rdel);
          }
          li.appendChild(rh);

          var rb = document.createElement("div");
          rb.className = "faq-reply-body";
          appendRichText(rb, rep.body);
          li.appendChild(rb);
          ul.appendChild(li);
        });
        card.appendChild(ul);
      }

      // Action bar (reply + admin resolve/delete)
      var actions = document.createElement("div");
      actions.className = "faq-card-actions";
      var repInp = document.createElement("input");
      repInp.type = "text";
      repInp.className = "faq-field faq-reply-input";
      repInp.maxLength = FAQ_MAX;
      repInp.placeholder = "답글 남기기 (Enter로 바로 등록)";
      repInp.setAttribute("aria-label", note.id + "번 항목에 답글");

      var repBtn = document.createElement("button");
      repBtn.type = "button";
      repBtn.className = "faq-sm-btn";
      repBtn.textContent = "답글";
      repBtn.disabled = true;

      var pendingReplyReqId = "";
      function sendReply() {
        var txt = repInp.value.trim();
        if (!txt || repBtn.disabled) return;
        if (!pendingReplyReqId) pendingReplyReqId = makeClientReqId();
        repBtn.disabled = true;
        apiCall(FAQ_API, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            action: "reply",
            note_id: note.id,
            name: nameInput ? nameInput.value : "",
            body: txt,
            website: trapInput ? trapInput.value : "",
            request_id: pendingReplyReqId,
          }),
        }).then(function (res) {
          if (res.ok) {
            pendingReplyReqId = "";
            repInp.value = "";
            loadBoard();
          } else {
            repBtn.disabled = false;
            setStatus(faqSay(res.data.error), "err");
          }
        });
      }

      repInp.addEventListener("input", function () {
        pendingReplyReqId = "";
        repBtn.disabled = !repInp.value.trim();
      });
      repInp.addEventListener("keydown", function (e) {
        if (e.key === "Enter" && !e.isComposing && repInp.value.trim()) {
          e.preventDefault();
          sendReply();
        }
      });
      repBtn.addEventListener("click", sendReply);
      actions.appendChild(repInp);
      actions.appendChild(repBtn);

      if (isAdmin) {
        var resBtn = document.createElement("button");
        resBtn.type = "button";
        resBtn.className = "faq-sm-btn";
        resBtn.textContent = resolved ? "다시 열기" : "정리됨";
        resBtn.addEventListener("click", function () {
          resBtn.disabled = true;
          apiCall(FAQ_API, {
            method: "PATCH",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ id: note.id, resolved: !resolved }),
          }).then(function (res) {
            if (res.ok) loadBoard();
            else {
              resBtn.disabled = false;
              setStatus(faqSay(res.data.error), "err");
            }
          });
        });
        actions.appendChild(resBtn);

        var delBtn = document.createElement("button");
        delBtn.type = "button";
        delBtn.className = "faq-sm-btn danger";
        delBtn.setAttribute("aria-label", "항목 지우기");
        delBtn.textContent = "지우기";
        delBtn.addEventListener("click", function () {
          if (!window.confirm("이 항목과 답글을 모두 지울까요?")) return;
          delBtn.disabled = true;
          apiCall(FAQ_API + "?id=" + encodeURIComponent(note.id), { method: "DELETE" }).then(function (res) {
            if (res.ok) loadBoard();
            else {
              delBtn.disabled = false;
              setStatus(faqSay(res.data.error), "err");
            }
          });
        });
        actions.appendChild(delBtn);
      }

      card.appendChild(actions);
      return card;
    }

    function renderAdminBar() {
      if (!adminBarEl) return;
      if (isAdmin) {
        adminBarEl.replaceChildren();
        var msg = document.createElement("span");
        msg.className = "faq-admin-msg";
        msg.textContent = adminKey
          ? "관리 중 — 정리됨/다시 열기·지우기 가능 (새로고침하면 종료)"
          : "로컬 호스트 관리자 모드 — 정리됨/다시 열기·지우기 가능";
        adminBarEl.appendChild(msg);
      }
    }

    function mergeUniqueNotes(existing, incoming) {
      var seen = new Set(existing.map(function (x) { return String(x.id); }));
      var out = existing.slice();
      incoming.forEach(function (n) {
        if (!seen.has(String(n.id))) {
          seen.add(String(n.id));
          out.push(n);
        }
      });
      return out;
    }

    function appendMoreBtn(container, statusType, cursorVal) {
      if (!cursorVal) return;
      var wrap = document.createElement("div");
      wrap.style.marginTop = "10px";
      wrap.style.textAlign = "center";
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "faq-sm-btn";
      btn.textContent = "더 보기";
      btn.addEventListener("click", function () {
        btn.disabled = true;
        btn.textContent = "불러오는 중…";
        apiCall(FAQ_API + "?status=" + encodeURIComponent(statusType) + "&limit=50&cursor=" + encodeURIComponent(cursorVal)).then(function (res) {
          if (!res.ok || !Array.isArray(res.data.items)) {
            btn.disabled = false;
            btn.textContent = "더 보기";
            setStatus(faqSay(res.data.error), "err");
            return;
          }
          if (statusType === "open") {
            boardState.openItems = mergeUniqueNotes(boardState.openItems, res.data.items);
            boardState.openNextCursor = res.data.next_cursor || null;
          } else {
            boardState.doneItems = mergeUniqueNotes(boardState.doneItems, res.data.items);
            boardState.doneNextCursor = res.data.next_cursor || null;
          }
          if (typeof res.data.total_count === "number") boardState.totalCount = res.data.total_count;
          if (typeof res.data.open_count === "number") boardState.openCount = res.data.open_count;
          if (typeof res.data.resolved_count === "number") boardState.doneCount = res.data.resolved_count;
          renderBoard();
        });
      });
      wrap.appendChild(btn);
      container.appendChild(wrap);
    }

    function renderBoard() {
      var openItems = boardState.openItems;
      var doneItems = boardState.doneItems;

      if (openCountEl) {
        if (typeof boardState.openCount === "number" && boardState.openCount > openItems.length) {
          openCountEl.textContent = boardState.openCount + "개 중 " + openItems.length + "개 표시";
        } else {
          openCountEl.textContent = openItems.length + "개";
        }
      }
      if (openListEl) {
        openListEl.replaceChildren();
        if (!openItems.length) {
          var emp = document.createElement("div");
          emp.className = "faq-empty";
          emp.textContent = "아직 열려 있는 항목이 없습니다 — 쓰다가 걸린 점이나 원하는 기능을 위에 한 줄 남겨 주세요.";
          openListEl.appendChild(emp);
        } else {
          openItems.forEach(function (n) { openListEl.appendChild(buildNoteCard(n)); });
          appendMoreBtn(openListEl, "open", boardState.openNextCursor);
        }
      }

      if (donePanelEl && doneListEl) {
        if (!doneItems.length && !boardState.doneNextCursor) {
          donePanelEl.hidden = true;
        } else {
          donePanelEl.hidden = false;
          if (doneCountEl) {
            if (typeof boardState.doneCount === "number" && boardState.doneCount > doneItems.length) {
              doneCountEl.textContent = boardState.doneCount + "개 중 " + doneItems.length + "개 표시 · 지우지 않고 남겨 둡니다";
            } else {
              doneCountEl.textContent = doneItems.length + "개 · 지우지 않고 남겨 둡니다";
            }
          }
          doneListEl.replaceChildren();
          doneItems.forEach(function (n) { doneListEl.appendChild(buildNoteCard(n)); });
          appendMoreBtn(doneListEl, "resolved", boardState.doneNextCursor);
        }
      }
      renderAdminBar();
    }

    function loadBoard() {
      return apiCall(FAQ_API).then(function (res) {
        if (!res.ok || !Array.isArray(res.data.items)) {
          if (openCountEl) openCountEl.textContent = "연결 대기";
          if (openListEl) {
            openListEl.replaceChildren();
            var emp = document.createElement("div");
            emp.className = "faq-empty";
            emp.textContent = faqSay(res.data.error);
            openListEl.appendChild(emp);
          }
          return false;
        }
        isAdmin = Boolean(res.data.admin);
        adminConfigured = res.data.admin_configured !== false;
        boardState.openItems = Array.isArray(res.data.open_items)
          ? res.data.open_items
          : res.data.items.filter(function (n) { return !n.resolved_at; });
        boardState.doneItems = Array.isArray(res.data.resolved_items)
          ? res.data.resolved_items
          : res.data.items.filter(function (n) { return Boolean(n.resolved_at); });
        boardState.totalCount = typeof res.data.total_count === "number" ? res.data.total_count : res.data.items.length;
        boardState.openCount = typeof res.data.open_count === "number" ? res.data.open_count : boardState.openItems.length;
        boardState.doneCount = typeof res.data.resolved_count === "number" ? res.data.resolved_count : boardState.doneItems.length;
        boardState.openNextCursor = res.data.open_next_cursor || null;
        boardState.doneNextCursor = res.data.resolved_next_cursor || null;
        renderBoard();
        var maxUpd = res.data.items.reduce(function (m, n) {
          return Math.max(m, Number(n.updated_at || n.created_at || 0));
        }, 0);
        markFaqSeen(Math.max(Date.now(), maxUpd));
        return true;
      });
    }

    if (bodyInput) {
      bodyInput.addEventListener("input", function () { pendingNoteReqId = ""; });
    }

    if (form) {
      form.addEventListener("submit", function (e) {
        e.preventDefault();
        var body = bodyInput ? bodyInput.value.trim() : "";
        if (!body || busy) {
          setStatus(faqSay("empty"), "err");
          if (bodyInput) bodyInput.focus();
          return;
        }
        if (!pendingNoteReqId) pendingNoteReqId = makeClientReqId();
        busy = true;
        updateCounter();
        setStatus("올리는 중…", "");
        apiCall(FAQ_API, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            kind: currentKind,
            name: nameInput ? nameInput.value : "",
            screen: screenSelect ? screenSelect.value : "",
            body: body,
            website: trapInput ? trapInput.value : "",
            request_id: pendingNoteReqId,
          }),
        }).then(function (res) {
          busy = false;
          if (!res.ok) {
            updateCounter();
            setStatus(faqSay(res.data.error), "err");
            return;
          }
          pendingNoteReqId = "";
          if (bodyInput) bodyInput.value = "";
          updateCounter();
          setStatus("등록되었습니다. 고맙습니다!", "ok");
          loadBoard();
        });
      });
    }

    if (adminBtnEl && adminBarEl) {
      adminBtnEl.addEventListener("click", function () {
        if (!adminConfigured) {
          adminBarEl.replaceChildren();
          var info = document.createElement("span");
          info.className = "faq-admin-msg";
          info.textContent = "Cloudflare Pages 설정 → Variables and Secrets에 ADMIN_KEY를 추가하면 공개 페이지에서도 정리·삭제할 수 있습니다.";
          adminBarEl.appendChild(info);
          return;
        }
        var keyInp = document.createElement("input");
        keyInp.type = "password";
        keyInp.className = "faq-field";
        keyInp.placeholder = "관리 비밀번호";
        keyInp.autocomplete = "current-password";
        keyInp.setAttribute("aria-label", "관리 비밀번호");
        keyInp.style.width = "160px";

        var okBtn = document.createElement("button");
        okBtn.type = "button";
        okBtn.className = "faq-sm-btn";
        okBtn.textContent = "확인";

        var msg = document.createElement("span");
        msg.className = "faq-admin-msg";
        msg.setAttribute("role", "status");

        adminBarEl.replaceChildren(keyInp, okBtn, msg);
        keyInp.focus();

        function tryAdmin() {
          adminKey = keyInp.value;
          loadBoard().then(function () {
            if (!isAdmin) {
              adminKey = "";
              msg.textContent = "비밀번호가 다릅니다";
            }
          });
        }
        okBtn.addEventListener("click", tryAdmin);
        keyInp.addEventListener("keydown", function (e) {
          if (e.key === "Enter") { e.preventDefault(); tryAdmin(); }
        });
      });
    }

    updateCounter();
    loadBoard();
  }

  function initHomeIndexCharts() {
    var wraps = document.querySelectorAll("[data-idx-chart]");
    if (!wraps.length || !window.KrxTvChart || typeof window.KrxTvChart.mountIndexMini !== "function") return;
    ensureSnapshot().then(function (snap) {
      var list = (snap && snap.macro && snap.macro.indices) || [];
      var byId = {};
      list.forEach(function (it) { byId[it.id] = it; });
      wraps.forEach(function (w) {
        var id = w.getAttribute("data-idx-chart");
        var entry = byId[id];
        if (entry && entry.chart && entry.chart.length) {
          window.KrxTvChart.mountIndexMini(w, entry.chart);
        }
      });
    }).catch(function () {});
  }

  function initHomeSurgePanel() {
    var panel = document.getElementById("home-surge-panel");
    var grid = document.getElementById("home-surge-grid");
    if (!panel || !grid) return;

    grid.addEventListener("click", function (e) {
      var card = e.target.closest("[data-surge-code]");
      if (!card) return;
      var code = card.getAttribute("data-surge-code");
      var trig = card.querySelector("[data-stock-btn]") || card;
      if (code) openStockDrawer(code, trig);
    });

    var sortBtns = panel.querySelectorAll("[data-home-surge-sort]");
    sortBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var mode = btn.getAttribute("data-home-surge-sort");
        sortBtns.forEach(function (b) { b.classList.toggle("active", b === btn); });
        ensureSnapshot().then(function (snap) {
          var list = ((snap && snap.tabs && snap.tabs.weekly_surge) || []).slice();
          if (!list.length) return;
          if (mode === "tval") {
            list.sort(function (a, b) {
              var va = IS_US
                ? (a.median_tval20_m !== undefined ? Number(a.median_tval20_m) : ((Number(a.median_tval20) || 0) / 1e6))
                : (a.median_tval20_eok !== undefined ? Number(a.median_tval20_eok) : ((Number(a.median_tval20) || 0) / 1e8));
              var vb = IS_US
                ? (b.median_tval20_m !== undefined ? Number(b.median_tval20_m) : ((Number(b.median_tval20) || 0) / 1e6))
                : (b.median_tval20_eok !== undefined ? Number(b.median_tval20_eok) : ((Number(b.median_tval20) || 0) / 1e8));
              return (vb - va) || (Number(b.ret_1w || 0) - Number(a.ret_1w || 0));
            });
          } else {
            list.sort(function (a, b) {
              return (Number(a.rank || 9999) - Number(b.rank || 9999)) || (Number(b.ret_1w || 0) - Number(a.ret_1w || 0));
            });
          }
          grid.innerHTML = list.slice(0, 10).map(function (x, i) {
            var tvTxt = IS_US
              ? ("$" + fmtInt(Math.round(x.median_tval20_m !== undefined ? Number(x.median_tval20_m) : ((Number(x.median_tval20) || 0) / 1e6))) + "M")
              : (fmtInt(Math.round(x.median_tval20_eok !== undefined ? Number(x.median_tval20_eok) : ((Number(x.median_tval20) || 0) / 1e8))) + "억");
            var chgCls = x.change_1d > 0 ? "up" : (x.change_1d < 0 ? "down" : "muted");
            var tags = "";
            if (x.is_confirmed) tags += '<span title="기술 조건 5/5 충족">⭐</span>';
            if (x.rsi14 !== null && x.rsi14 !== undefined && Number(x.rsi14) >= 70) {
              tags += '<span class="surge-hot-tag" title="일봉 RSI 70 이상 단기 과열">과열</span>';
            }
            return (
              '<article class="surge-card" data-surge-code="' + escapeHtml(x.code) + '">' +
                '<div class="surge-card-left">' +
                  '<span class="surge-rank mono">' + (i + 1) + "</span>" +
                  '<div class="surge-info">' +
                    '<div class="st-main">' +
                      '<button type="button" class="st-open-btn st-name" data-stock-btn="' + escapeHtml(x.code) + '">' + escapeHtml(x.name) + "</button>" +
                      tags +
                    "</div>" +
                    '<div class="st-sub">' + (IS_US ? (escapeHtml(x.code) + " · ") : "") + escapeHtml(x.market) + " · " + escapeHtml(x.sector || "기타") + " · 대금 " + tvTxt + "</div>" +
                  "</div>" +
                "</div>" +
                '<div class="surge-card-right">' +
                  '<span class="surge-ret-pill mono up">' + fmtPct(x.ret_1w, true, 1) + "</span>" +
                  '<div class="surge-sub-num mono">' +
                    "<span>" + fmtPrice(x.close, true) + "</span>" +
                    '<span class="' + chgCls + '">' + fmtPct(x.change_1d, true, 1) + "</span>" +
                  "</div>" +
                "</div>" +
              "</article>"
            );
          }).join("");
        }).catch(function () {});
      });
    });
  }

  function initGuideDictionary() {
    var grid = document.getElementById("mkt-dict-grid");
    if (!grid) return;
    var cards = Array.prototype.slice.call(grid.querySelectorAll("[data-mkt-dict-card]"));
    var searchEl = document.getElementById("mkt-dict-search");
    var clearEl = document.getElementById("mkt-dict-clear");
    var countEl = document.getElementById("mkt-dict-count");
    var emptyEl = document.getElementById("mkt-dict-empty");
    var resetEl = document.getElementById("mkt-dict-reset");
    var catBtns = Array.prototype.slice.call(document.querySelectorAll("[data-mkt-dict-cat]"));
    var kwBtns = Array.prototype.slice.call(document.querySelectorAll("[data-mkt-dict-kw]"));
    var total = cards.length;
    var activeCat = "all";

    function norm(s) {
      return String(s || "").toLowerCase().replace(/\s+/g, "");
    }
    var searchHay = cards.map(function (card) {
      var raw = card.getAttribute("data-dict-search") || card.textContent || "";
      return { raw: raw.toLowerCase(), compact: norm(raw) };
    });

    function setCat(cat) {
      activeCat = cat || "all";
      catBtns.forEach(function (b) {
        var on = b.getAttribute("data-mkt-dict-cat") === activeCat;
        b.classList.toggle("active", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
    }

    function applyFilter() {
      var qRaw = searchEl ? String(searchEl.value || "").trim().toLowerCase() : "";
      var qCompact = norm(qRaw);
      var tokens = qRaw ? qRaw.split(/\s+/).filter(Boolean) : [];
      if (clearEl) clearEl.hidden = !qRaw;

      var shown = 0;
      cards.forEach(function (card, idx) {
        var cat = card.getAttribute("data-dict-cat") || "";
        var catOk = activeCat === "all" || cat === activeCat;
        var qOk = true;
        if (qRaw) {
          var hay = searchHay[idx];
          qOk = hay.compact.indexOf(qCompact) >= 0 || tokens.every(function (tk) {
            return hay.raw.indexOf(tk) >= 0 || hay.compact.indexOf(norm(tk)) >= 0;
          });
        }
        var vis = catOk && qOk;
        card.hidden = !vis;
        if (vis) shown++;
      });

      if (countEl) {
        countEl.textContent = (activeCat === "all" && !qRaw)
          ? ("전체 " + total + "개")
          : ("표시 " + shown + "/" + total + "개");
      }
      if (emptyEl) emptyEl.hidden = shown > 0;
      grid.hidden = shown === 0;
    }

    catBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        setCat(btn.getAttribute("data-mkt-dict-cat") || "all");
        applyFilter();
      });
    });

    kwBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var kw = btn.getAttribute("data-mkt-dict-kw") || "";
        setCat("all");
        if (searchEl) {
          searchEl.value = kw;
          try { searchEl.focus(); } catch (_) {}
        }
        applyFilter();
      });
    });

    if (searchEl) {
      searchEl.addEventListener("input", applyFilter);
      searchEl.addEventListener("keydown", function (e) {
        if (e.key === "Escape" && searchEl.value) {
          e.preventDefault();
          searchEl.value = "";
          applyFilter();
        }
      });
    }
    if (clearEl) {
      clearEl.addEventListener("click", function () {
        if (searchEl) {
          searchEl.value = "";
          try { searchEl.focus(); } catch (_) {}
        }
        applyFilter();
      });
    }
    if (resetEl) {
      resetEl.addEventListener("click", function () {
        setCat("all");
        if (searchEl) {
          searchEl.value = "";
          try { searchEl.focus(); } catch (_) {}
        }
        applyFilter();
      });
    }
    applyFilter();
  }

  document.addEventListener("DOMContentLoaded", function () {
    initMisc();
    initHomeIndexCharts();
    initHomeSurgePanel();
    initCmdk();
    initScreenerPage();
    initGuideDictionary();
    initFaqBell();
    initFaqPage();

    // Public share site (todaykospi.bmlwork.kr):
    // - Traffic-driven auto-refresh ONCE on first arrival (60s edge-cached live macro + 30m-throttled sensor)
    // - Explicit manual "시세 갱신" button for on-demand refresh on any page
    var pubBtn = document.getElementById("public-refresh-btn");
    if (pubBtn) {
      pubBtn.addEventListener("click", function () { runPublicRefresh(true); });
    }
    if (IS_STATIC) {
      // Refresh live 1-min macro once on initial visit (lightweight, zero wasted idle polling!)
      runPublicRefresh(false);
    } else if (document.getElementById("macro-updated-at")) {
      // Local Flask server (127.0.0.1:5380) also serves 60s-cached /api/live-macro: refresh once on load
      fetchJson(API_PREFIX + "/live-macro?t=" + Date.now(), { cache: "no-store" })
        .then(function (m) {
          if (m && m.ok !== false && (m.valid_count === undefined || m.valid_count > 0)) {
            applyLiveMacroDom(m);
          }
        })
        .catch(function () {});
    }
  });
})();
