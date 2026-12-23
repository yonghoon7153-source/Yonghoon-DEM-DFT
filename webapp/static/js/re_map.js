/* re_map.js — 수도권(서울 25구 + 경기 42시·구) 인터랙티브 벡터 지도 + 동 확장 미니맵 + 주요 아파트 단지 핀
 * - P0-01: regions.json의 detail_bucket 우선 + 수정된 RFC1321 md5Bucket16 폴백 (정적 조회 67/67 100% 일치)
 * - P0-05: 예산 0원 보존 (|| 9.5 제거)
 * - P1-03: admin_dong_map 기반 서울 행정동↔카탈로그 동 100% 일치
 * - P1-04: 비지도 페이지에서도 capital_re.json 지연 로드 + 최소 span·clipPath로 0개 핀 이탈
 * - P1-05: 67구시 + 117동 + 211단지 + 253역 전체 검색 + '역' 중복 제거
 * - P1-06: 요청 순번·AbortController·타이머 취소·고정 닫기 버튼·포커스 복원
 * - P2-01..03: CTM 좌표변환, 6단계 주간색/범례 일치, 양방향 핀↔카드 선택, 라벨 충돌 회피
 */
(function () {
  "use strict";

  const NS = "http://www.w3.org/2000/svg";
  const STAGE_W = 1000;
  const STAGE_H = 740;
  const COS_LAT = Math.cos((37.5 * Math.PI) / 180);
  const RE_WATCHLIST_KEY = "re_watchlist_v1";
  const RE_WATCH_ITEM_PREFIX = "re_watchlist_item_v1:";
  const RE_RECENT_KEY = "re_recent_v1";

  function getWatchlistMemMap() {
    if (typeof window === "undefined") return new Map();
    if (!window.__RE_WATCHLIST_MEM || !(window.__RE_WATCHLIST_MEM instanceof Map)) {
      window.__RE_WATCHLIST_MEM = new Map();
    }
    return window.__RE_WATCHLIST_MEM;
  }

  function getSafeStorage() {
    try {
      return typeof localStorage !== "undefined" ? localStorage : null;
    } catch (_) {
      return null;
    }
  }

  function readPersistedReWatchlist(extraKbs) {
    const s = new Set();
    const storage = getSafeStorage();
    if (!storage) return s;
    const known = new Set();
    let scannedStorageKeys = false;
    try {
      const raw = storage.getItem(RE_WATCHLIST_KEY);
      if (raw) {
        const arr = JSON.parse(raw);
        if (Array.isArray(arr)) {
          arr.forEach((k) => {
            if (typeof k === "string" && k) {
              s.add(k);
              known.add(k);
            }
          });
        }
      }
    } catch (_) {}
    // R30-03: 지역별 독립 키(re_watchlist_item_v1:<kb>)로 동시 다중 탭 쓰기 경합 손실 0건!
    try {
      if (typeof storage.length === "number" && typeof storage.key === "function") {
        scannedStorageKeys = true;
        for (let i = 0; i < storage.length; i++) {
          const key = storage.key(i);
          if (typeof key === "string" && key.startsWith(RE_WATCH_ITEM_PREFIX)) {
            const kb = key.slice(RE_WATCH_ITEM_PREFIX.length);
            if (kb) known.add(kb);
          }
        }
      }
    } catch (_) {}
    // R31-05: 스토리지 열거 불가 시에만 지역 목록 폴백을 완전 예외 격리·자체 프로퍼티 기술자 기반으로 순회(적대적 Proxy 예외 전파 0건)!
    if (!scannedStorageKeys && state && state.regionsList) {
      try {
        const rLen = typeof readStrictArrayLen === "function" ? readStrictArrayLen(state.regionsList) : -1;
        for (let i = 0; i < rLen; i++) {
          try {
            const desc = Object.getOwnPropertyDescriptor(state.regionsList, i);
            const r = desc && "value" in desc ? desc.value : null;
            if (r && typeof r === "object") {
              const kbDesc = Object.getOwnPropertyDescriptor(r, "kb_code");
              if (kbDesc && "value" in kbDesc && typeof kbDesc.value === "string" && kbDesc.value) {
                known.add(kbDesc.value);
              }
            }
          } catch (_) {}
        }
      } catch (_) {}
    }
    if (Array.isArray(extraKbs)) {
      extraKbs.forEach((k) => { if (typeof k === "string" && k) known.add(k); });
    }
    known.forEach((kb) => {
      try {
        const v = storage.getItem(RE_WATCH_ITEM_PREFIX + kb);
        if (v === "1") s.add(kb);
        else if (v === "0") s.delete(kb);
      } catch (_) {}
    });
    return s;
  }

  function reconcileReWatchMemFromStorageEvent(ev) {
    const mem = getWatchlistMemMap();
    if (!mem.size) return;
    const k = ev ? ev.key : null;
    if (!ev || k === null) {
      mem.clear();
      return;
    }
    if (typeof k === "string" && k.startsWith(RE_WATCH_ITEM_PREFIX)) {
      mem.delete(k.slice(RE_WATCH_ITEM_PREFIX.length));
      return;
    }
    if (k === RE_WATCHLIST_KEY) {
      const storage = getSafeStorage();
      if (!storage) return;
      Array.from(mem.keys()).forEach((mk) => {
        try {
          const v = storage.getItem(RE_WATCH_ITEM_PREFIX + mk);
          if (v === "1" || v === "0") mem.delete(mk);
        } catch (_) {}
      });
    }
  }

  function readReWatchlist(extraKbs) {
    const s = readPersistedReWatchlist(extraKbs);
    // R30-05 + R31-06: 미반영 메모리 오버라이드만 보류 적용 (스토리지 복구 시 별도 flush·정합)
    const mem = getWatchlistMemMap();
    mem.forEach((saved, kb) => {
      if (saved) s.add(kb);
      else s.delete(kb);
    });
    return s;
  }

  function toggleReWatchlist(kb) {
    if (!kb) return false;
    const s = readReWatchlist([kb]);
    const next = !s.has(kb);
    let persisted = false;
    const storage = getSafeStorage();
    try {
      if (storage) {
        storage.setItem(RE_WATCH_ITEM_PREFIX + kb, next ? "1" : "0");
        persisted = true;
      }
    } catch (_) {}
    const mem = getWatchlistMemMap();
    if (persisted) {
      mem.delete(kb);
      // R31-06: 스토리지 복구 시 보류 메모리 오버라이드 개별 키 플러시 + 레거시 미러는 실제 영속 스냅샷만 기록!
      Array.from(mem.entries()).forEach(([mk, mv]) => {
        try {
          storage.setItem(RE_WATCH_ITEM_PREFIX + mk, mv ? "1" : "0");
          mem.delete(mk);
        } catch (_) {}
      });
      const persistedOnly = readPersistedReWatchlist([kb]);
      try {
        storage.setItem(RE_WATCHLIST_KEY, JSON.stringify(Array.from(persistedOnly)));
      } catch (_) {}
    } else {
      mem.set(kb, next);
    }
    try {
      if (typeof window !== "undefined" && typeof window.dispatchEvent === "function" && typeof CustomEvent === "function") {
        window.dispatchEvent(new CustomEvent("re:watchlistchange", { detail: { kb, saved: next, persisted, source: "drawer" } }));
      }
    } catch (_) {}
    return next;
  }

  function readRecentRegions() {
    try {
      if (typeof localStorage === "undefined") return [];
      const raw = localStorage.getItem(RE_RECENT_KEY);
      if (!raw) return [];
      const arr = JSON.parse(raw);
      return Array.isArray(arr) ? arr.filter((x) => x && typeof x.kb === "string" && typeof x.name === "string").slice(0, 6) : [];
    } catch (_) {
      return [];
    }
  }

  function renderRecentRegionsBar() {
    if (typeof document === "undefined") return;
    const bar = document.getElementById("re-recent-bar");
    if (!bar) return;
    // R30-06: 타 탭 storage 동기화·재렌더 시 #re-recent-bar 내부 키보드 포커스 유실 0건!
    const ae = document.activeElement;
    let focusInfo = null;
    if (ae && typeof bar.contains === "function" && bar.contains(ae)) {
      if (ae.id === "re-recent-clear") focusInfo = { isClear: true };
      else if (typeof ae.getAttribute === "function" && ae.getAttribute("data-re-recent-kb")) {
        focusInfo = { kb: ae.getAttribute("data-re-recent-kb") };
      }
    }
    const items = readRecentRegions();
    if (!items.length) {
      bar.hidden = true;
      bar.innerHTML = "";
      if (focusInfo) {
        const fb = document.getElementById("re-map-search") || document.getElementById("re-map-stage");
        if (fb && typeof fb.focus === "function") { try { fb.focus(); } catch (_) {} }
      }
      return;
    }
    bar.hidden = false;
    bar.innerHTML =
      '<span class="re-recent-lbl">🕒 최근 본 지역:</span>' +
      items.map((it) => `<button type="button" class="re-recent-chip" data-re-recent-kb="${esc(it.kb)}">${esc(it.name)}</button>`).join("") +
      '<button type="button" class="re-recent-clear" id="re-recent-clear" aria-label="최근 본 지역 비우기">지우기</button>';
    bar.querySelectorAll("[data-re-recent-kb]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const kb = btn.getAttribute("data-re-recent-kb");
        if (kb && typeof openRegionDrawer === "function") openRegionDrawer(kb, null, null, btn);
      });
    });
    const clr = document.getElementById("re-recent-clear");
    if (clr) {
      clr.addEventListener("click", () => {
        try { if (typeof localStorage !== "undefined") localStorage.removeItem(RE_RECENT_KEY); } catch (_) {}
        renderRecentRegionsBar();
      });
    }
    if (focusInfo) {
      let restoreEl = null;
      if (focusInfo.isClear) restoreEl = clr || bar.querySelector("[data-re-recent-kb]");
      else if (focusInfo.kb) restoreEl = bar.querySelector(`[data-re-recent-kb="${focusInfo.kb}"]`) || bar.querySelector("[data-re-recent-kb]") || clr;
      if (restoreEl && typeof restoreEl.focus === "function") {
        try { restoreEl.focus(); } catch (_) {}
      }
    }
  }

  function syncOpenDrawerStarUi() {
    if (typeof document === "undefined") return;
    const sb = document.getElementById("re-drawer-star");
    const curKb = state && state.activeDrawerRelease && state.activeDrawerRelease.kbCode;
    if (!sb || !curKb) return;
    const savedNow = readReWatchlist([curKb]).has(curKb);
    sb.classList.toggle("saved", savedNow);
    sb.setAttribute("aria-pressed", savedNow ? "true" : "false");
    const rName = typeof sb.getAttribute === "function" ? sb.getAttribute("data-region-name") : "";
    if (rName) sb.setAttribute("aria-label", `${rName} 관심 지역 ${savedNow ? "해제" : "저장"}`);
    sb.textContent = savedNow ? "★ 관심" : "☆ 관심";
  }

  function handleReStorageSync(ev) {
    const k = ev ? ev.key : null;
    if (!ev || k === null || k === RE_WATCHLIST_KEY || (typeof k === "string" && k.startsWith(RE_WATCH_ITEM_PREFIX))) {
      reconcileReWatchMemFromStorageEvent(ev);
      syncOpenDrawerStarUi();
    }
    if (!ev || k === null || k === RE_RECENT_KEY) {
      renderRecentRegionsBar();
    }
  }

  function ensureWatchlistSyncListeners() {
    if (state.watchlistSyncCleanup || typeof window === "undefined" || typeof window.addEventListener !== "function") return;
    window.addEventListener("re:watchlistchange", syncOpenDrawerStarUi);
    window.addEventListener("storage", handleReStorageSync);
    state.watchlistSyncCleanup = () => {
      try { window.removeEventListener("re:watchlistchange", syncOpenDrawerStarUi); } catch (_) {}
      try { window.removeEventListener("storage", handleReStorageSync); } catch (_) {}
      state.watchlistSyncCleanup = null;
    };
  }

  function teardownWatchlistSyncListeners() {
    if (typeof state.watchlistSyncCleanup === "function") {
      try { state.watchlistSyncCleanup(); } catch (_) {}
      state.watchlistSyncCleanup = null;
    }
  }

  function recordRecentRegion(kb, name, sido) {
    if (!kb || !name) return;
    try {
      if (typeof localStorage === "undefined") return;
      const cur = readRecentRegions().filter((x) => x.kb !== kb);
      cur.unshift({ kb: String(kb), name: String(name), sido: String(sido || "") });
      localStorage.setItem(RE_RECENT_KEY, JSON.stringify(cur.slice(0, 6)));
    } catch (_) {}
    renderRecentRegionsBar();
  }

  function getSiblingRegion(kbCode, sido, delta) {
    const rawList = state && state.regionsList;
    const len = typeof readStrictArrayLen === "function" ? readStrictArrayLen(rawList) : (Array.isArray(rawList) ? rawList.length : -1);
    if (len < 2) return null;
    const allValid = [];
    const sameSido = [];
    for (let i = 0; i < len; i++) {
      const r = rawList[i];
      if (!r || typeof r !== "object" || typeof r.kb_code !== "string" || !r.kb_code) continue;
      allValid.push(r);
      if (r.sido === sido) sameSido.push(r);
    }
    const pool = sameSido.length >= 2 ? sameSido : allValid;
    if (pool.length < 2) return null;
    const idx = pool.findIndex((r) => r.kb_code === kbCode);
    if (idx < 0) return null;
    return pool[(idx + delta + pool.length) % pool.length] || null;
  }

  function formatShortfallWon(won) {
    const w = Math.max(0, Math.round(Number(won || 0)));
    if (w <= 0) return "";
    if (w >= 1e8) return `약 ${(w / 1e8).toFixed(2).replace(/\.00$/, "")}억`;
    const man = Math.max(1, Math.round(w / 10000));
    return `약 ${man.toLocaleString()}만 원`;
  }

  function estimateComplexLoanHtml(saleEok, regStatus) {
    const b = typeof window !== "undefined" ? window.__RE_BUDGET_BUNDLE : null;
    if (!b || !b.valid || !b.primary) return "";
    const p = Number(saleEok);
    if (!Number.isFinite(p) || p <= 0) return "";
    let est = null;
    if (typeof window !== "undefined" && typeof window.estimateReComplexMortgage === "function") {
      est = window.estimateReComplexMortgage(p, regStatus, b);
    } else {
      const cashEok = Number.isFinite(Number(b.cashEok)) ? Number(b.cashEok) : 0;
      const closingPct = Number.isFinite(Number(b.primary.closingPct)) ? Number(b.primary.closingPct) : 3.0;
      const rate = Number.isFinite(Number(b.primary.baseRate)) ? Number(b.primary.baseRate) : 4.4;
      const years = Number.isFinite(Number(b.primary.years)) ? Number(b.primary.years) : 30;
      const houseWon = Math.round(p * 1e8);
      const cashWon = Math.round(cashEok * 1e8);
      const totalNeedWon = Math.round(houseWon * (1 + closingPct / 100));
      const loanNeededWon = Math.max(0, totalNeedWon - cashWon);
      const plan = (regStatus === "regulated" || regStatus === "partial") && b.regPlan ? b.regPlan : (b.nonRegPlan || b.primary);
      const ltvFrac = Number(plan.ltvPct || 70) / 100;
      const tierCapWon = p <= 15 ? 6e8 : p <= 25 ? 4e8 : 2e8;
      const dsrCapWon = Number.isFinite(Number(plan.maxLoanDsrWon))
        ? Math.max(0, Math.floor(Number(plan.maxLoanDsrWon)))
        : Math.max(0, Math.floor(Number(b.primary.maxLoanDsrWon || 0)));
      const maxLoanWon = Math.max(0, Math.min(Math.round(houseWon * ltvFrac), tierCapWon, dsrCapWon));
      const estLoanWon = Math.min(loanNeededWon, maxLoanWon);
      const gapCashWon = Math.max(0, loanNeededWon - estLoanWon);
      const calcMonthly = (typeof window !== "undefined" && typeof window.computeReMonthlyPayment === "function")
        ? window.computeReMonthlyPayment
        : (prinWon, rPct, yrs) => {
            const n = Math.max(12, Math.round(yrs * 12));
            const r = (rPct / 100) / 12;
            if (r <= 0) return prinWon / n;
            const f = Math.pow(1 + r, n);
            return (prinWon * r * f) / (f - 1);
          };
      est = {
        cashEok,
        closingPct,
        rate,
        years,
        estLoanWon,
        estLoanEok: estLoanWon / 1e8,
        gapCashWon,
        monthlyMan: estLoanWon > 0 ? Math.round(calcMonthly(estLoanWon, rate, years) / 10000) : 0,
        cashOnly: loanNeededWon <= 0,
      };
    }
    if (!est) return "";
    if (est.cashOnly) {
      return `<div class="re-complex-loan-est">💵 보유 현금(${est.cashEok.toFixed(1)}억) 기준 <strong>무대출 매수 가능</strong> (부대비 ${est.closingPct.toFixed(1)}% 포함)</div>`;
    }
    const extraTxt = est.gapCashWon > 0 ? ` · <span class="muted">추가 현금 ${formatShortfallWon(est.gapCashWon)} 필요</span>` : "";
    if (est.estLoanWon <= 0) {
      return `<div class="re-complex-loan-est">💳 현금 ${est.cashEok.toFixed(1)}억 기준 <strong>DSR·규제 한도상 주담대 불가</strong>${extraTxt}</div>`;
    }
    const loanLabel = est.estLoanWon >= 1e8
      ? `${(est.estLoanWon / 1e8).toFixed(2).replace(/\.00$/, "")}억`
      : `${Math.max(1, Math.round(est.estLoanWon / 10000)).toLocaleString()}만 원`;
    return `<div class="re-complex-loan-est">💳 현금 ${est.cashEok.toFixed(1)}억 기준 예상 주담대 <strong>${loanLabel}</strong> · <strong>월 약 ${est.monthlyMan.toLocaleString()}만</strong> (${est.rate.toFixed(1)}%·${est.years}년·DSR 반영)${extraTxt}</div>`;
  }

  /* 동별 확장 지도 전용 수도권 67개 구·시 대표 공원·숲·호수·산·명소 랜드마크 (서울숲·석촌호수·올림픽공원·남산타워·여의도공원·두물머리 등) */
  const MINIMAP_LOCAL_LANDMARKS = Object.freeze({
    "1111000000": [
      { name: "경복궁", kind: "spot", icon: "🏛️", lon: 126.9770, lat: 37.5796, desc: "조선 법궁 · 광화문·서촌 도심 명소" },
      { name: "창덕궁·북촌", kind: "spot", icon: "🏛️", lon: 126.9910, lat: 37.5818, desc: "유네스코 세계유산 고궁 · 한옥마을" },
      { name: "낙산공원", kind: "park", icon: "🌲", lon: 127.0075, lat: 37.5806, desc: "한양도성 성곽길 · 서울 야경 명소" },
      { name: "인왕산", kind: "park", icon: "⛰️", lon: 126.9585, lat: 37.5849, desc: "도심 조망 숲세권 등산로" },
    ],
    "1114000000": [
      { name: "덕수궁·시청", kind: "spot", icon: "🏛️", lon: 126.9752, lat: 37.5658, desc: "정동 돌담길 · 도심 중심 광장" },
      { name: "DDP", kind: "spot", icon: "🏛️", lon: 127.0095, lat: 37.5665, desc: "동대문디자인플라자 · 문화·전시 허브" },
      { name: "남산골한옥마을", kind: "park", icon: "🌲", lon: 126.9946, lat: 37.5592, desc: "충무로 남산 북측 전통 공원" },
    ],
    "1117000000": [
      { name: "남산타워", kind: "spot", icon: "🗼", lon: 126.9882, lat: 37.5512, desc: "서울 중심 남산 조망 랜드마크" },
      { name: "용산공원·박물관", kind: "park", icon: "🌲", lon: 126.9804, lat: 37.5239, desc: "용산가족공원 · 국립중앙박물관" },
      { name: "이촌한강공원", kind: "lake", icon: "🏞️", lon: 126.9708, lat: 37.5168, desc: "한강변 산책로 · 노들섬 인접" },
      { name: "효창공원", kind: "park", icon: "🌲", lon: 126.9598, lat: 37.5453, desc: "효창동 도심 녹지 공원" },
    ],
    "1120000000": [
      { name: "서울숲", kind: "park", icon: "🌲", lon: 127.0375, lat: 37.5444, desc: "성수동 한강변 대표 대형 생태숲 공원" },
      { name: "응봉산 팔각정", kind: "park", icon: "⛰️", lon: 127.0297, lat: 37.5484, desc: "한강·중랑천 합류부 조망 명소" },
      { name: "살곶이체육공원", kind: "lake", icon: "🏞️", lon: 127.0495, lat: 37.5535, desc: "중랑천·청계천 수변 공원" },
    ],
    "1121500000": [
      { name: "어린이대공원", kind: "park", icon: "🌲", lon: 127.0815, lat: 37.5482, desc: "능동 대규모 도심 숲·산책 공원" },
      { name: "아차산 생태공원", kind: "park", icon: "⛰️", lon: 127.1012, lat: 37.5525, desc: "광장동 아차산 둘레길·한강 조망" },
      { name: "뚝섬한강공원", kind: "lake", icon: "🏞️", lon: 127.0699, lat: 37.5295, desc: "자양동 한강 수변 문화공원" },
    ],
    "1123000000": [
      { name: "배봉산 근린공원", kind: "park", icon: "🌲", lon: 127.0630, lat: 37.5821, desc: "전농·휘경동 숲세권 둘레길" },
      { name: "홍릉숲", kind: "park", icon: "🌲", lon: 127.0434, lat: 37.5936, desc: "청량리·회기 연구단지 수목원" },
      { name: "답십리공원", kind: "park", icon: "🌲", lon: 127.0545, lat: 37.5715, desc: "답십리동 주거지 인접 도심 공원" },
    ],
    "1126000000": [
      { name: "용마폭포공원", kind: "park", icon: "⛰️", lon: 127.0897, lat: 37.5735, desc: "면목동 용마산 자락 암벽 폭포공원" },
      { name: "중랑캠핑숲", kind: "park", icon: "🌲", lon: 127.1095, lat: 37.6048, desc: "망우동 가족 캠핑·숲 공원" },
      { name: "봉화산", kind: "park", icon: "⛰️", lon: 127.0882, lat: 37.6085, desc: "신내·묵동 둘레길 근린공원" },
    ],
    "1129000000": [
      { name: "북한산 정릉", kind: "park", icon: "⛰️", lon: 126.9985, lat: 37.6145, desc: "정릉계곡 · 북한산국립공원 진입로" },
      { name: "개운산공원", kind: "park", icon: "🌲", lon: 127.0238, lat: 37.5956, desc: "안암·돈암동 도심 숲 공원" },
      { name: "성북천", kind: "lake", icon: "🏞️", lon: 127.0185, lat: 37.5868, desc: "성신여대·보문동 수변 산책로" },
    ],
    "1130500000": [
      { name: "북서울꿈의숲", kind: "park", icon: "🌲", lon: 127.0412, lat: 37.6205, desc: "강북 대표 대형 녹지·전망대·아트센터" },
      { name: "북한산 우이령", kind: "park", icon: "⛰️", lon: 127.0065, lat: 37.6512, desc: "우이동 북한산국립공원 둘레길" },
    ],
    "1132000000": [
      { name: "도봉산", kind: "park", icon: "⛰️", lon: 127.0195, lat: 37.6875, desc: "북한산국립공원 도봉지구 명산" },
      { name: "서울창포원", kind: "park", icon: "🌲", lon: 127.0472, lat: 37.6894, desc: "도봉산역 인근 생태 식물원" },
      { name: "초안산공원", kind: "park", icon: "🌲", lon: 127.0385, lat: 37.6488, desc: "창동·쌍문동 숲세권 근린공원" },
    ],
    "1135000000": [
      { name: "불암산 힐링타운", kind: "park", icon: "⛰️", lon: 127.0875, lat: 37.6635, desc: "중계·상계동 불암산 나비정원·숲길" },
      { name: "경춘선숲길", kind: "park", icon: "🌲", lon: 127.0845, lat: 37.6245, desc: "공릉·화랑대 철도공원 산책로" },
      { name: "수락산", kind: "park", icon: "⛰️", lon: 127.0725, lat: 37.6852, desc: "상계동 북부 등산·계곡 명소" },
    ],
    "1138000000": [
      { name: "은평한옥마을", kind: "spot", icon: "🏛️", lon: 126.9388, lat: 37.6412, desc: "진관동 북한산 자락 한옥 문화마을" },
      { name: "봉산 편백숲", kind: "park", icon: "🌲", lon: 126.9045, lat: 37.6095, desc: "구산·역촌동 편백 치유의숲" },
      { name: "불광천", kind: "lake", icon: "🏞️", lon: 126.9155, lat: 37.5912, desc: "응암·증산동 벚꽃 수변 산책로" },
    ],
    "1141000000": [
      { name: "안산 자락길", kind: "park", icon: "⛰️", lon: 126.9442, lat: 37.5762, desc: "무장애 숲길 · 연희·홍제동 숲세권" },
      { name: "독립공원", kind: "spot", icon: "🏛️", lon: 126.9562, lat: 37.5743, desc: "서대문형무소역사관 · 독립문" },
      { name: "홍제천 폭포", kind: "lake", icon: "🏞️", lon: 126.9375, lat: 37.5815, desc: "홍은·연희동 수변 카페·산책로" },
    ],
    "1144000000": [
      { name: "월드컵공원·하늘공원", kind: "park", icon: "🌲", lon: 126.8855, lat: 37.5683, desc: "상암동 대규모 생태공원·억새 명소" },
      { name: "경의선숲길", kind: "park", icon: "🌲", lon: 126.9242, lat: 37.5598, desc: "연남·대흥·염리동 선형 도심 공원" },
      { name: "망원한강공원", kind: "lake", icon: "🏞️", lon: 126.8942, lat: 37.5558, desc: "망원·합정동 한강 수변 공원" },
    ],
    "1147000000": [
      { name: "서서울호수공원", kind: "lake", icon: "🏞️", lon: 126.8305, lat: 37.5276, desc: "신월동 호수·소리분수 대형 공원" },
      { name: "파리공원", kind: "park", icon: "🌲", lon: 126.8762, lat: 37.5349, desc: "목동 신시가지 중심 테마 공원" },
      { name: "안양천 생태공원", kind: "lake", icon: "🏞️", lon: 126.8815, lat: 37.5218, desc: "목동·신정동 수변 자전거길" },
    ],
    "1150000000": [
      { name: "서울식물원", kind: "park", icon: "🌲", lon: 126.8351, lat: 37.5695, desc: "마곡지구 50만㎡ 대형 호수·식물원" },
      { name: "김포공항", kind: "spot", icon: "✈️", lon: 126.7944, lat: 37.5587, desc: "5중 환승 교통·항공 허브" },
      { name: "우장산공원", kind: "park", icon: "🌲", lon: 126.8435, lat: 37.5515, desc: "화곡·우장산동 숲세권 근린공원" },
    ],
    "1153000000": [
      { name: "푸른수목원", kind: "park", icon: "🌲", lon: 126.8240, lat: 37.4828, desc: "항동 서울 최초 시립 생태수목원" },
      { name: "고척스카이돔", kind: "spot", icon: "🏛️", lon: 126.8671, lat: 37.4982, desc: "고척동 국내 최초 돔구장·문화공연" },
      { name: "안양천·도림천", kind: "lake", icon: "🏞️", lon: 126.8845, lat: 37.5065, desc: "신도림·구로동 수변 산책로" },
    ],
    "1154500000": [
      { name: "호암산·금천폭포", kind: "park", icon: "⛰️", lon: 126.9125, lat: 37.4565, desc: "시흥동 관악산 자락 숲길·폭포공원" },
      { name: "안양천 벚꽃길", kind: "lake", icon: "🏞️", lon: 126.8855, lat: 37.4658, desc: "독산·가산동 수변 산책로" },
      { name: "가산디지털단지", kind: "spot", icon: "🏛️", lon: 126.8825, lat: 37.4795, desc: "G밸리 IT·지식산업센터 업무지구" },
    ],
    "1156000000": [
      { name: "여의도공원", kind: "park", icon: "🌲", lon: 126.9225, lat: 37.5262, desc: "여의도 중심 대형 도심 숲 공원" },
      { name: "더현대·여의도한강", kind: "lake", icon: "🏞️", lon: 126.9318, lat: 37.5272, desc: "한강 벚꽃·IFC·더현대서울 랜드마크" },
      { name: "선유도공원", kind: "park", icon: "🌲", lon: 126.9001, lat: 37.5435, desc: "양화동 한강 생태 물의공원" },
      { name: "영등포공원", kind: "park", icon: "🌲", lon: 126.9102, lat: 37.5152, desc: "영등포·문래동 도심 녹지 쉼터" },
    ],
    "1159000000": [
      { name: "보라매공원", kind: "park", icon: "🌲", lon: 126.9195, lat: 37.4933, desc: "신대방동 대규모 호수·잔디 공원" },
      { name: "국립서울현충원", kind: "park", icon: "🌲", lon: 126.9735, lat: 37.5008, desc: "동작·흑석동 수양벚꽃·대형 녹지" },
      { name: "사육신역사공원", kind: "park", icon: "🌲", lon: 126.9485, lat: 37.5132, desc: "노량진 한강 조망 언덕 공원" },
    ],
    "1162000000": [
      { name: "관악산 공원", kind: "park", icon: "⛰️", lon: 126.9555, lat: 37.4535, desc: "서울 남부 대표 명산 · 계곡·둘레길" },
      { name: "낙성대공원", kind: "park", icon: "🌲", lon: 126.9597, lat: 37.4712, desc: "봉천·낙성대동 역사·녹지 공원" },
      { name: "별빛내린천", kind: "lake", icon: "🏞️", lon: 126.9295, lat: 37.4842, desc: "신림·봉천동 도림천 수변 산책로" },
    ],
    "1165000000": [
      { name: "반포한강공원", kind: "lake", icon: "🏞️", lon: 126.9958, lat: 37.5105, desc: "세빛섬·달빛무지개분수 한강벨트" },
      { name: "예술의전당", kind: "spot", icon: "🏛️", lon: 127.0142, lat: 37.4785, desc: "서초동 대한민국 대표 공연·미술 복합단지" },
      { name: "양재시민의숲", kind: "park", icon: "🌲", lon: 127.0358, lat: 37.4712, desc: "양재동 울창한 메타세쿼이아 대형 숲" },
      { name: "서리풀공원", kind: "park", icon: "🌲", lon: 127.0012, lat: 37.4932, desc: "방배·서초동 도심 숲세권 산책로" },
    ],
    "1168000000": [
      { name: "선정릉", kind: "park", icon: "🌲", lon: 127.0489, lat: 37.5089, desc: "삼성·역삼동 유네스코 왕릉 도심 숲" },
      { name: "코엑스·봉은사", kind: "spot", icon: "🏛️", lon: 127.0588, lat: 37.5126, desc: "삼성동 국제교류복합지구 · 별마당도서관" },
      { name: "도산공원", kind: "park", icon: "🌲", lon: 127.0352, lat: 37.5244, desc: "압구정·신사동 도심 문화·산책 공원" },
      { name: "양재천·대모산", kind: "park", icon: "🌲", lon: 127.0622, lat: 37.4848, desc: "개포·도곡동 수변·숲세권 벨트" },
    ],
    "1171000000": [
      { name: "석촌호수", kind: "lake", icon: "🏞️", lon: 127.1028, lat: 37.5086, desc: "잠실 벚꽃 호수 산책로 랜드마크" },
      { name: "롯데월드타워", kind: "spot", icon: "🗼", lon: 127.1025, lat: 37.5125, desc: "국내 최고층 123층 잠실 랜드마크" },
      { name: "올림픽공원", kind: "park", icon: "🌲", lon: 127.1215, lat: 37.5207, desc: "방이동 43만평 대형 생태·조각 공원" },
      { name: "잠실한강공원", kind: "lake", icon: "🏞️", lon: 127.0825, lat: 37.5177, desc: "잠실동 한강변 수변 공원" },
    ],
    "1174000000": [
      { name: "일자산 허브천문공원", kind: "park", icon: "🌲", lon: 127.1525, lat: 37.5335, desc: "둔촌·길동 허브정원·숲길 공원" },
      { name: "광나루한강·암사유적", kind: "lake", icon: "🏞️", lon: 127.1265, lat: 37.5565, desc: "암사동 선사유적지·한강 자전거공원" },
      { name: "고덕수변생태공원", kind: "park", icon: "🌲", lon: 127.1635, lat: 37.5695, desc: "고덕동 한강변 대규모 생태숲" },
    ],
    "4111100000": [
      { name: "만석공원", kind: "lake", icon: "🏞️", lon: 126.9965, lat: 37.3025, desc: "송죽·정자동 호수 산책·미술관 공원" },
      { name: "광교산", kind: "park", icon: "⛰️", lon: 127.0185, lat: 37.3265, desc: "수원 북부 대표 숲세권 명산" },
    ],
    "4111300000": [
      { name: "서호공원", kind: "lake", icon: "🏞️", lon: 126.9868, lat: 37.2802, desc: "화서·서둔동 천년 저수지 호수공원" },
      { name: "일월수목원", kind: "park", icon: "🌲", lon: 126.9725, lat: 37.2865, desc: "천천·구운동 시립 식물원·호수" },
    ],
    "4111500000": [
      { name: "수원화성·행궁", kind: "spot", icon: "🏛️", lon: 127.0138, lat: 37.2820, desc: "유네스코 세계유산 성곽 · 행리단길" },
      { name: "팔달산", kind: "park", icon: "⛰️", lon: 127.0082, lat: 37.2785, desc: "수원 원도심 중심 성곽 숲길" },
    ],
    "4111700000": [
      { name: "광교호수공원", kind: "lake", icon: "🏞️", lon: 127.0665, lat: 37.2828, desc: "원천·신대호수 수도권 남부 대표 호수공원" },
      { name: "경기도청 신청사", kind: "spot", icon: "🏛️", lon: 127.0535, lat: 37.2892, desc: "광교중앙역 경기융합타운 행정 허브" },
      { name: "삼성디지털시티", kind: "spot", icon: "🏛️", lon: 127.0558, lat: 37.2562, desc: "매탄·원천동 대규모 IT 연구단지" },
    ],
    "4113100000": [
      { name: "남한산성 공원", kind: "park", icon: "⛰️", lon: 127.1655, lat: 37.4585, desc: "단대·산성동 유네스코 도립공원" },
      { name: "위례수변공원", kind: "park", icon: "🌲", lon: 127.1415, lat: 37.4685, desc: "창곡동 위례신도시 중심 녹지" },
    ],
    "4113300000": [
      { name: "대원공원", kind: "park", icon: "🌲", lon: 127.1465, lat: 37.4342, desc: "하대원·성남동 도심 대형 녹지 공원" },
      { name: "은행식물원", kind: "park", icon: "🌲", lon: 127.1665, lat: 37.4555, desc: "은행동 남한산성 자락 숲 체험원" },
    ],
    "4113500000": [
      { name: "율동공원", kind: "lake", icon: "🏞️", lon: 127.1512, lat: 37.3788, desc: "분당 대표 대형 저수지 호수공원" },
      { name: "분당중앙공원", kind: "park", icon: "🌲", lon: 127.1255, lat: 37.3765, desc: "수내·서현동 분당 중심 숲 공원" },
      { name: "판교테크노밸리", kind: "spot", icon: "🏛️", lon: 127.1088, lat: 37.4018, desc: "삼평동 대한민국 IT·AI 핵심 클러스터" },
      { name: "탄천 수변공원", kind: "lake", icon: "🏞️", lon: 127.1155, lat: 37.3605, desc: "정자·미금동 분당 종단 자전거·산책로" },
    ],
    "4115000000": [
      { name: "직동근린공원", kind: "park", icon: "🌲", lon: 127.0355, lat: 37.7375, desc: "의정부동 북한산 자락 도심 숲 공원" },
      { name: "민락천·부용산", kind: "park", icon: "🌲", lon: 127.0885, lat: 37.7435, desc: "민락지구 수변·숲세권 산책로" },
    ],
    "4117100000": [
      { name: "안양예술공원", kind: "park", icon: "🌲", lon: 126.9235, lat: 37.4185, desc: "삼성산 계곡 야외 공공예술 숲 공원" },
      { name: "수리산", kind: "park", icon: "⛰️", lon: 126.8985, lat: 37.3735, desc: "안양·군포 서남부 대표 도립공원" },
    ],
    "4117300000": [
      { name: "평촌중앙공원", kind: "park", icon: "🌲", lon: 126.9595, lat: 37.3905, desc: "평촌 신도시 중심 대형 잔디·분수 공원" },
      { name: "학의천", kind: "lake", icon: "🏞️", lon: 126.9685, lat: 37.3982, desc: "인덕원·관양동 수변 산책로" },
    ],
    "4119000000": [
      { name: "상동호수공원", kind: "lake", icon: "🏞️", lon: 126.7475, lat: 37.5015, desc: "상동 식물원 수피아·호수 산책 공원" },
      { name: "부천중앙공원", kind: "park", icon: "🌲", lon: 126.7662, lat: 37.4955, desc: "중동 신도시 중심 숲 공원" },
      { name: "부천자연생태공원", kind: "park", icon: "🌲", lon: 126.8115, lat: 37.5055, desc: "춘의동 식물원·무릉도원 수목원" },
    ],
    "4121000000": [
      { name: "광명동굴", kind: "spot", icon: "🏛️", lon: 126.8650, lat: 37.4258, desc: "가학산 수도권 대표 동굴 테마파크" },
      { name: "도덕산 출렁다리", kind: "park", icon: "⛰️", lon: 126.8625, lat: 37.4692, desc: "철산·광명동 숲세권 산책 명소" },
    ],
    "4122000000": [
      { name: "삼성 평택캠퍼스", kind: "spot", icon: "🏛️", lon: 127.0580, lat: 37.0410, desc: "고덕국제신도시 초대형 반도체 생산거점" },
      { name: "배다리생태공원", kind: "lake", icon: "🏞️", lon: 127.1065, lat: 37.0085, desc: "죽백·소사벌지구 호수 생태공원" },
      { name: "평택호 관광단지", kind: "lake", icon: "🏞️", lon: 126.9255, lat: 36.9355, desc: "현덕면 호수 수변 예술공원" },
    ],
    "4125000000": [
      { name: "소요산", kind: "park", icon: "⛰️", lon: 127.0795, lat: 37.9475, desc: "경기 북부 대표 단풍 명산" },
      { name: "자연휴양림", kind: "park", icon: "🌲", lon: 127.1155, lat: 37.9025, desc: "탑동동 가족 산림 치유 숲" },
    ],
    "4127100000": [
      { name: "안산갈대습지공원", kind: "park", icon: "🌲", lon: 126.8425, lat: 37.2745, desc: "사동 시화호 대규모 생태 습지공원" },
      { name: "노적봉 폭포공원", kind: "park", icon: "🌲", lon: 126.8545, lat: 37.3195, desc: "성포동 인공폭포·장미원 도심 공원" },
    ],
    "4127300000": [
      { name: "안산호수공원", kind: "lake", icon: "🏞️", lon: 126.8245, lat: 37.3025, desc: "고잔신도시 대규모 호수·갈대 공원" },
      { name: "화랑유원지", kind: "lake", icon: "🏞️", lon: 126.8115, lat: 37.3262, desc: "초지동 경기도미술관·호수 공원" },
    ],
    "4128100000": [
      { name: "북한산성", kind: "park", icon: "⛰️", lon: 126.9505, lat: 37.6565, desc: "효자동 북한산국립공원 대표 등산로" },
      { name: "행주산성", kind: "spot", icon: "🏛️", lon: 126.8255, lat: 37.5975, desc: "한강 조망 역사 공원·수변길" },
      { name: "스타필드·창릉천", kind: "spot", icon: "🏛️", lon: 126.8955, lat: 37.6468, desc: "삼송지구 대형 쇼핑·수변 생활권" },
    ],
    "4128500000": [
      { name: "일산호수공원", kind: "lake", icon: "🏞️", lon: 126.7660, lat: 37.6562, desc: "장항동 아시아 최대급 인공 호수공원" },
      { name: "정발산공원", kind: "park", icon: "🌲", lon: 126.7745, lat: 37.6602, desc: "일산 중심 아람누리 인접 숲 공원" },
    ],
    "4128700000": [
      { name: "킨텍스", kind: "spot", icon: "🏛️", lon: 126.7458, lat: 37.6688, desc: "대화동 국제전시장 · GTX-A 킨텍스역" },
      { name: "일산호수공원", kind: "lake", icon: "🏞️", lon: 126.7595, lat: 37.6615, desc: "주엽·대화동 호수공원 서측 진입로" },
    ],
    "4129000000": [
      { name: "서울대공원", kind: "park", icon: "🌲", lon: 127.0172, lat: 37.4275, desc: "막계동 청계산 자락 대형 동물원·호수·숲" },
      { name: "국립과천과학관", kind: "spot", icon: "🏛️", lon: 127.0055, lat: 37.4385, desc: "과천동 대형 과학문화 랜드마크" },
      { name: "정부과천청사", kind: "spot", icon: "🏛️", lon: 126.9896, lat: 37.4265, desc: "중앙·별양동 행정·교통 핵심 거점" },
    ],
    "4131000000": [
      { name: "구리한강시민공원", kind: "lake", icon: "🏞️", lon: 127.1395, lat: 37.5765, desc: "토평동 유채꽃·코스모스 한강 수변공원" },
      { name: "동구릉", kind: "park", icon: "🌲", lon: 127.1315, lat: 37.6195, desc: "인창동 유네스코 조선왕릉 대형 숲" },
      { name: "장자호수공원", kind: "lake", icon: "🏞️", lon: 127.1385, lat: 37.5905, desc: "교문·수택동 생태 호수 산책로" },
    ],
    "4136000000": [
      { name: "물의정원", kind: "lake", icon: "🏞️", lon: 127.3055, lat: 37.5305, desc: "조안면 북한강 수변 꽃길 생태공원" },
      { name: "다산중앙공원", kind: "park", icon: "🌲", lon: 127.1575, lat: 37.6245, desc: "다산신도시 중심 선형 녹지 공원" },
      { name: "광릉숲", kind: "park", icon: "🌲", lon: 127.1755, lat: 37.7525, desc: "유네스코 생물권보전지역 원시림" },
    ],
    "4137000000": [
      { name: "물향기수목원", kind: "park", icon: "🌲", lon: 127.0585, lat: 37.1675, desc: "수청동 경기도립 대표 생태수목원" },
      { name: "고인돌공원", kind: "park", icon: "🌲", lon: 127.0435, lat: 37.1745, desc: "세교신도시 인접 역사·숲 공원" },
    ],
    "4139000000": [
      { name: "갯골생태공원", kind: "lake", icon: "🏞️", lon: 126.7835, lat: 37.3895, desc: "장곡동 수도권 유일 내만 갯골 생태공원" },
      { name: "배곧생명공원", kind: "park", icon: "🌲", lon: 126.7275, lat: 37.3675, desc: "배곧신도시 해안 조망 대형 공원" },
      { name: "은계호수공원", kind: "lake", icon: "🏞️", lon: 126.7985, lat: 37.4425, desc: "은계지구 수변 산책·상권 중심" },
    ],
    "4141000000": [
      { name: "철쭉동산", kind: "park", icon: "🌲", lon: 126.9255, lat: 37.3525, desc: "산본신도시 대표 봄꽃·녹지 공원" },
      { name: "초막골생태공원", kind: "park", icon: "🌲", lon: 126.9155, lat: 37.3485, desc: "수리산 자락 가족 생태·캠핑 공원" },
      { name: "반월호수", kind: "lake", icon: "🏞️", lon: 126.8985, lat: 37.3265, desc: "둔대동 둘레길 수변 호수공원" },
    ],
    "4143000000": [
      { name: "백운호수", kind: "lake", icon: "🏞️", lon: 127.0015, lat: 37.3765, desc: "학의동 백운밸리 수변 산책·전망 호수" },
      { name: "왕송호수", kind: "lake", icon: "🏞️", lon: 126.9495, lat: 37.3135, desc: "초평동 레일바이크·생태습지 호수" },
      { name: "청계산", kind: "park", icon: "⛰️", lon: 127.0285, lat: 37.4025, desc: "청계동 숲세권 등산 명산" },
    ],
    "4145000000": [
      { name: "미사경정공원", kind: "lake", icon: "🏞️", lon: 127.2035, lat: 37.5585, desc: "미사강변도시 한강변 대규모 호수·겹벚꽃 공원" },
      { name: "스타필드하남", kind: "spot", icon: "🏛️", lon: 127.2238, lat: 37.5455, desc: "신장동 수도권 동부 초대형 복합쇼핑몰" },
      { name: "검단산", kind: "park", icon: "⛰️", lon: 127.2455, lat: 37.5235, desc: "팔당호·한강 조망 대표 등산 명산" },
    ],
    "4146100000": [
      { name: "에버랜드", kind: "spot", icon: "🏛️", lon: 127.2025, lat: 37.2942, desc: "포곡읍 대한민국 대표 테마파크" },
      { name: "용인자연휴양림", kind: "park", icon: "🌲", lon: 127.2655, lat: 37.3145, desc: "모현읍 정광산 산림 휴양 공원" },
      { name: "반도체 국가산단", kind: "spot", icon: "🏛️", lon: 127.2550, lat: 37.1850, desc: "남사·원삼 국가 반도체 메가 클러스터" },
    ],
    "4146300000": [
      { name: "기흥호수공원", kind: "lake", icon: "🏞️", lon: 127.1085, lat: 37.2325, desc: "공세·하갈동 10km 순환 수변 호수공원" },
      { name: "한국민속촌", kind: "spot", icon: "🏛️", lon: 127.1168, lat: 37.2588, desc: "보라동 전통 문화 테마파크" },
    ],
    "4146500000": [
      { name: "수지생태공원", kind: "park", icon: "🌲", lon: 127.0785, lat: 37.3345, desc: "신봉·성복동 광교산 자락 생태숲" },
      { name: "성복천·정평천", kind: "lake", icon: "🏞️", lon: 127.0825, lat: 37.3195, desc: "풍덕천·성복동 수변 산책로" },
    ],
    "4148000000": [
      { name: "운정호수공원", kind: "lake", icon: "🏞️", lon: 126.7625, lat: 37.7235, desc: "운정신도시 중심 대형 호수공원" },
      { name: "헤이리예술마을", kind: "spot", icon: "🏛️", lon: 126.6985, lat: 37.7895, desc: "탄현면 문화·예술 복합마을" },
      { name: "임진각평화누리", kind: "park", icon: "🌲", lon: 126.7405, lat: 37.8895, desc: "문산읍 대규모 잔디 언덕·안보관광" },
    ],
    "4150000000": [
      { name: "설봉공원·호수", kind: "lake", icon: "🏞️", lon: 127.4285, lat: 37.2775, desc: "관고동 이천 대표 호수·도자 예술공원" },
      { name: "SK하이닉스", kind: "spot", icon: "🏛️", lon: 127.4885, lat: 37.2435, desc: "부발읍 반도체 핵심 생산·연구 거점" },
    ],
    "4155000000": [
      { name: "안성팜랜드", kind: "park", icon: "🌲", lon: 127.1935, lat: 36.9925, desc: "공도읍 대규모 초원·체험 목장 공원" },
      { name: "금광호수", kind: "lake", icon: "🏞️", lon: 127.3255, lat: 37.0085, desc: "금광면 박두진 문학길 수변 호수" },
    ],
    "4157000000": [
      { name: "라베니체·중앙공원", kind: "lake", icon: "🏞️", lon: 126.6785, lat: 37.6435, desc: "장기동 한강신도시 수로·호수 공원" },
      { name: "야생조류생태공원", kind: "park", icon: "🌲", lon: 126.7015, lat: 37.6585, desc: "운양동 한강변 수도권 최대 조류 생태숲" },
      { name: "문수산성", kind: "park", icon: "⛰️", lon: 126.5485, lat: 37.7425, desc: "월곶면 강화해협 조망 산성 숲길" },
    ],
    "4159000000": [
      { name: "동탄호수공원", kind: "lake", icon: "🏞️", lon: 127.1055, lat: 37.1695, desc: "동탄2신도시 남부 루나분수 대형 호수공원" },
      { name: "동탄센트럴파크", kind: "park", icon: "🌲", lon: 127.0785, lat: 37.2045, desc: "동탄1신도시 중심 녹지 공원" },
      { name: "융건릉", kind: "park", icon: "🌲", lon: 126.9915, lat: 37.2115, desc: "안녕동 유네스코 조선왕릉 소나무숲" },
    ],
    "4161000000": [
      { name: "화담숲", kind: "park", icon: "🌲", lon: 127.2935, lat: 37.3375, desc: "도척면 단풍·모노레일 생태수목원" },
      { name: "남한산성", kind: "park", icon: "⛰️", lon: 127.1855, lat: 37.4795, desc: "남한산성면 세계유산 산성 숲" },
      { name: "팔당호·경안천습지", kind: "lake", icon: "🏞️", lon: 127.2985, lat: 37.4685, desc: "퇴촌면 철새·수변 생태공원" },
    ],
    "4163000000": [
      { name: "옥정호수공원", kind: "lake", icon: "🏞️", lon: 127.0905, lat: 37.8265, desc: "옥정신도시 중심 대형 호수공원" },
      { name: "나리농원", kind: "park", icon: "🌲", lon: 127.0685, lat: 37.7985, desc: "광사동 천일홍·핑크뮬리 꽃 공원" },
      { name: "장흥유원지", kind: "park", icon: "🌲", lon: 126.9565, lat: 37.7235, desc: "장흥면 아트파크·계곡 숲 휴양지" },
    ],
    "4165000000": [
      { name: "포천아트밸리", kind: "spot", icon: "🏛️", lon: 127.2365, lat: 37.9245, desc: "신북면 천주호 절벽 문화예술공원" },
      { name: "산정호수", kind: "lake", icon: "🏞️", lon: 127.3215, lat: 38.0675, desc: "영북면 명성산 자락 대표 호수 명소" },
      { name: "국립수목원", kind: "park", icon: "🌲", lon: 127.1685, lat: 37.7565, desc: "소흘읍 광릉숲 국가 대표 수목원" },
    ],
    "4167000000": [
      { name: "신륵사·남한강", kind: "lake", icon: "🏞️", lon: 127.6545, lat: 37.2995, desc: "천송동 남한강변 천년고찰·수변공원" },
      { name: "세종대왕릉(영릉)", kind: "park", icon: "🌲", lon: 127.6035, lat: 37.3085, desc: "세종대왕면 유네스코 왕릉 숲" },
    ],
    "4180000000": [
      { name: "재인폭포", kind: "lake", icon: "🏞️", lon: 127.0925, lat: 38.0785, desc: "한탄강 세계지질공원 주상절리 폭포" },
      { name: "전곡리유적", kind: "park", icon: "🌲", lon: 127.0655, lat: 38.0115, desc: "전곡읍 선사박물관 대규모 잔디 공원" },
    ],
    "4182000000": [
      { name: "아침고요수목원", kind: "park", icon: "🌲", lon: 127.3525, lat: 37.7445, desc: "상면 축령산 자락 사계절 정원 수목원" },
      { name: "자라섬", kind: "park", icon: "🌲", lon: 127.5155, lat: 37.8135, desc: "가평읍 북한강 재즈·꽃정원 생태섬" },
      { name: "청평호", kind: "lake", icon: "🏞️", lon: 127.4385, lat: 37.7325, desc: "청평면 북한강 수변 휴양 호수" },
    ],
    "4183000000": [
      { name: "두물머리·세미원", kind: "lake", icon: "🏞️", lon: 127.3165, lat: 37.5335, desc: "양서면 남·북한강 합류 연꽃정원 명소" },
      { name: "용문산·용문사", kind: "park", icon: "⛰️", lon: 127.5715, lat: 37.5495, desc: "용문면 천년 은행나무 산림 휴양지" },
      { name: "들꽃수목원", kind: "park", icon: "🌲", lon: 127.4695, lat: 37.4955, desc: "양평읍 남한강변 야생화 생태정원" },
    ],
  });

  function esc(v) {
    // R20-P2-01: 비정상 객체({toString:null})·심볼의 암묵적 원시 변환 TypeError 원천 차단!
    if (v == null || typeof v === "object" || typeof v === "symbol") return "";
    return String(v)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function svgEl(tag, attrs, text) {
    const el = document.createElementNS(NS, tag);
    if (attrs) {
      for (const k in attrs) {
        if (Object.prototype.hasOwnProperty.call(attrs, k) && attrs[k] !== undefined && attrs[k] !== null) {
          el.setAttribute(k, String(attrs[k]));
        }
      }
    }
    if (text !== undefined) el.textContent = String(text);
    return el;
  }

  /** P0-01 Fixed RFC1321 MD5 bucket (Python hashlib.md5(kb_code)[:4] % 16 과 67/67 바이트 일치). */
  function md5Bucket16(str) {
    function cmn(q, a, b, x, s, t) {
      a = (a + q + x + t) | 0;
      return (((a << s) | (a >>> (32 - s))) + b) | 0;
    }
    function ff(a, b, c, d, x, s, t) { return cmn((b & c) | (~b & d), a, b, x, s, t); }
    function gg(a, b, c, d, x, s, t) { return cmn((b & d) | (c & ~d), a, b, x, s, t); }
    function hh(a, b, c, d, x, s, t) { return cmn(b ^ c ^ d, a, b, x, s, t); }
    function ii(a, b, c, d, x, s, t) { return cmn(c ^ (b | ~d), a, b, x, s, t); }
    const bytes = [];
    for (let i = 0; i < str.length; i++) bytes.push(str.charCodeAt(i) & 0xff);
    const bitLen = bytes.length * 8;
    bytes.push(0x80);
    while ((bytes.length % 64) !== 56) bytes.push(0);
    // CRITICAL FIX: JS shift wraps mod 32, so upper 4 length bytes MUST be 0 for strings < 512MB!
    for (let i = 0; i < 8; i++) {
      bytes.push(i < 4 ? (bitLen >>> (8 * i)) & 0xff : 0);
    }
    let a = 0x67452301, b = 0xefcdab89, c = 0x98badcfe, d = 0x10325476;
    const x = new Int32Array(16);
    for (let off = 0; off < bytes.length; off += 64) {
      for (let i = 0; i < 16; i++) {
        x[i] = bytes[off + i * 4] | (bytes[off + i * 4 + 1] << 8) | (bytes[off + i * 4 + 2] << 16) | (bytes[off + i * 4 + 3] << 24);
      }
      const oa = a, ob = b, oc = c, od = d;
      a = ff(a, b, c, d, x[0], 7, -680876936); d = ff(d, a, b, c, x[1], 12, -389564586); c = ff(c, d, a, b, x[2], 17, 606105819); b = ff(b, c, d, a, x[3], 22, -1044525330);
      a = ff(a, b, c, d, x[4], 7, -176418897); d = ff(d, a, b, c, x[5], 12, 1200080426); c = ff(c, d, a, b, x[6], 17, -1473231341); b = ff(b, c, d, a, x[7], 22, -45705983);
      a = ff(a, b, c, d, x[8], 7, 1770035416); d = ff(d, a, b, c, x[9], 12, -1958414417); c = ff(c, d, a, b, x[10], 17, -42063); b = ff(b, c, d, a, x[11], 22, -1990404162);
      a = ff(a, b, c, d, x[12], 7, 1804603682); d = ff(d, a, b, c, x[13], 12, -40341101); c = ff(c, d, a, b, x[14], 17, -1502002290); b = ff(b, c, d, a, x[15], 22, 1236535329);
      a = gg(a, b, c, d, x[1], 5, -165796510); d = gg(d, a, b, c, x[6], 9, -1069501632); c = gg(c, d, a, b, x[11], 14, 643717713); b = gg(b, c, d, a, x[0], 20, -373897302);
      a = gg(a, b, c, d, x[5], 5, -701558691); d = gg(d, a, b, c, x[10], 9, 38016083); c = gg(c, d, a, b, x[15], 14, -660478335); b = gg(b, c, d, a, x[4], 20, -405537848);
      a = gg(a, b, c, d, x[9], 5, 568446438); d = gg(d, a, b, c, x[14], 9, -1019803690); c = gg(c, d, a, b, x[3], 14, -187363961); b = gg(b, c, d, a, x[8], 20, 1163531501);
      a = gg(a, b, c, d, x[13], 5, -1444681467); d = gg(d, a, b, c, x[2], 9, -51403784); c = gg(c, d, a, b, x[7], 14, 1735328473); b = gg(b, c, d, a, x[12], 20, -1926607734);
      a = hh(a, b, c, d, x[5], 4, -378558); d = hh(d, a, b, c, x[8], 11, -2022574463); c = hh(c, d, a, b, x[11], 16, 1839030562); b = hh(b, c, d, a, x[14], 23, -35309556);
      a = hh(a, b, c, d, x[1], 4, -1530992060); d = hh(d, a, b, c, x[4], 11, 1272893353); c = hh(c, d, a, b, x[7], 16, -155497632); b = hh(b, c, d, a, x[10], 23, -1094730640);
      a = hh(a, b, c, d, x[13], 4, 681279174); d = hh(d, a, b, c, x[0], 11, -358537222); c = hh(c, d, a, b, x[3], 16, -722521979); b = hh(b, c, d, a, x[6], 23, 76029189);
      a = hh(a, b, c, d, x[9], 4, -640364487); d = hh(d, a, b, c, x[12], 11, -421815835); c = hh(c, d, a, b, x[15], 16, 530742520); b = hh(b, c, d, a, x[2], 23, -995338651);
      a = ii(a, b, c, d, x[0], 6, -198630844); d = ii(d, a, b, c, x[7], 10, 1126891415); c = ii(c, d, a, b, x[14], 15, -1416354905); b = ii(b, c, d, a, x[5], 21, -57434055);
      a = ii(a, b, c, d, x[12], 6, 1700485571); d = ii(d, a, b, c, x[3], 10, -1894986606); c = ii(c, d, a, b, x[10], 15, -1051523); b = ii(b, c, d, a, x[1], 21, -2054922799);
      a = ii(a, b, c, d, x[8], 6, 1873313359); d = ii(d, a, b, c, x[15], 10, -30611744); c = ii(c, d, a, b, x[6], 15, -1560198380); b = ii(b, c, d, a, x[13], 21, 1309151649);
      a = ii(a, b, c, d, x[4], 6, -145523070); d = ii(d, a, b, c, x[11], 10, -1120210379); c = ii(c, d, a, b, x[2], 15, 718787259); b = ii(b, c, d, a, x[9], 21, -343485551);
      a = (a + oa) | 0; b = (b + ob) | 0; c = (c + oc) | 0; d = (d + od) | 0;
    }
    const h0 = ((a & 0xff) << 8) | ((a >>> 8) & 0xff);
    return String(h0 % 16).padStart(2, "0");
  }

  const state = {
    geo: null,
    geoSnapshot: null,
    geoSnapshotSource: null,
    geoPromise: null,
    geoReqGen: 0,
    regionsReqGen: 0,
    regionsCommittedGen: 0,
    lastPublishedCommittedGen: 0,
    retryIdxGen: 0,
    retryGeoGen: 0,
    maxConfirmedRunId: null,
    onDrawerDongCorrupt: null,
    activeDrawerRelease: null,
    activeDrawerDongRetrySeq: null,
    activeDrawerPendingRefresh: null,
    invalidateRetainedDrawerGeo: null,
    getActiveDrawerDongs: null,
    onReleaseAdvanced: null,
    onGeoInstalled: null,
    _preserveExactMmView: false,
    mmRenderGen: 0,
    mmLastFallbackFromGen: 0,
    drawerSelectGen: 0,
    seoulDongs: null,
    gyeonggiDongs: null,
    releaseTag: "",
    runId: null,
    regionsByCode: {},
    regionsList: [],
    searchEntriesFromApi: [],
    regionsReady: false,
    regionsError: false,
    controlsWired: false,
    delegatedOpenWired: false,
    mapCleanup: null,
    retryPromise: null,
    regionsPromise: null,
    regionSvgGeom: {},
    selectedStationName: null,
    mmView: null,
    shardCache: {},
    detailCache: {},
    colorMode: "wow",
    scope: "both",
    layers: {
      seoul: true,
      gg: true,
      rivers: true,
      bridges: false,
      highways: false,
      subway: false,
      landmarks: false,
      regulation: false,
    },
    activeLines: new Set(["L1", "L2", "L3", "L4", "L5", "L7", "L8", "L9", "SBD", "SIBD", "GTXA"]),
    activeHighways: new Set(),
    activeHighwaysInitialized: false,
    selectedKb: null,
    selectedDongName: null,
    selectedComplexName: null,
    tx: 0,
    ty: 0,
    k: 1,
    proj: null,
    // R2-P0-01 + R2-P1-01: 기본값은 null(미설정) — 비시뮬레이터 화면에서 임의 9.5억 적용 금지!
    budgetEok: null,
    budgetBundle: null,
    drawerReqSeq: 0,
    drawerAbort: null,
    drawerCloseTimer: null,
    lastFocusTrigger: null,
    peekDongKb: null,
    peekDongName: null,
    peekDongMsg: null,
    clearActivePeek: null,
  };

  window.__RE_STATE = state;
  window.__RE_MD5_BUCKET16 = md5Bucket16;

  function makeProjector(bounds) {
    const [minLon, minLat, maxLon, maxLat] = bounds;
    const pad = 28;
    const spanX = (maxLon - minLon) * COS_LAT;
    const spanY = maxLat - minLat;
    const scale = Math.min((STAGE_W - pad * 2) / spanX, (STAGE_H - pad * 2) / spanY);
    const ox = (STAGE_W - spanX * scale) / 2;
    const oy = (STAGE_H - spanY * scale) / 2;
    return function (lon, lat) {
      return [
        ox + (lon - minLon) * COS_LAT * scale,
        oy + (maxLat - lat) * scale,
      ];
    };
  }

  function polyToD(polys, proj) {
    const pLen = readStrictArrayLen(polys);
    if (pLen < 0) throw new Error("INVALID_POLY_ARRAY");
    let d = "";
    for (let i = 0; i < pLen; i++) {
      const ring = polys[i];
      const rLen = readStrictArrayLen(ring);
      if (rLen < 0) throw new Error("INVALID_RING_ARRAY");
      for (let j = 0; j < rLen; j++) {
        const pt = proj(ring[j][0], ring[j][1]);
        d += (j === 0 ? "M" : "L") + pt[0].toFixed(2) + "," + pt[1].toFixed(2);
      }
      d += "Z";
    }
    return d;
  }

  function svgPolysToD(svgPolys) {
    let d = "";
    for (let i = 0; i < svgPolys.length; i++) {
      const ring = svgPolys[i];
      for (let j = 0; j < ring.length; j++) {
        d += (j === 0 ? "M" : "L") + ring[j][0].toFixed(2) + "," + ring[j][1].toFixed(2);
      }
      d += "Z";
    }
    return d;
  }

  function lineToD(coords, proj) {
    let d = "";
    for (let i = 0; i < coords.length; i++) {
      const pt = proj(coords[i][0], coords[i][1]);
      d += (i === 0 ? "M" : "L") + pt[0].toFixed(2) + "," + pt[1].toFixed(2);
    }
    return d;
  }

  /** Smooth quadratic midpoint curve for rivers and highways (.toFixed(2) preserves sub-meter bridge/confluence alignment!). */
  function smoothLineToD(coords, proj) {
    if (!coords || coords.length === 0) return "";
    const pts = coords.map((c) => proj(c[0], c[1]));
    if (pts.length <= 2) {
      return pts.map((p, i) => `${i === 0 ? "M" : "L"}${p[0].toFixed(2)},${p[1].toFixed(2)}`).join("");
    }
    let d = `M${pts[0][0].toFixed(2)},${pts[0][1].toFixed(2)}`;
    for (let i = 1; i < pts.length - 1; i++) {
      const mx = (pts[i][0] + pts[i + 1][0]) / 2;
      const my = (pts[i][1] + pts[i + 1][1]) / 2;
      d += ` Q${pts[i][0].toFixed(2)},${pts[i][1].toFixed(2)} ${mx.toFixed(2)},${my.toFixed(2)}`;
    }
    const last = pts[pts.length - 1];
    d += ` L${last[0].toFixed(2)},${last[1].toFixed(2)}`;
    return d;
  }

  function pipRing(x, y, ring) {
    let inside = false;
    for (let i = 0; i < ring.length - 1; i++) {
      const x1 = ring[i][0], y1 = ring[i][1];
      const x2 = ring[i + 1][0], y2 = ring[i + 1][1];
      if (((y1 > y) !== (y2 > y)) && (x < ((x2 - x1) * (y - y1)) / (y2 - y1 + 1e-18) + x1)) {
        inside = !inside;
      }
    }
    return inside;
  }

  function pipPolys(x, y, polys) {
    if (!polys || !polys.length) return true;
    for (let i = 0; i < polys.length; i++) {
      if (pipRing(x, y, polys[i])) return true;
    }
    return false;
  }

  function polyBBox(polys) {
    let minX = 1e9, minY = 1e9, maxX = -1e9, maxY = -1e9;
    (polys || []).forEach((ring) => {
      for (let i = 0; i < ring.length; i++) {
        const pt = ring[i];
        if (pt[0] < minX) minX = pt[0];
        if (pt[0] > maxX) maxX = pt[0];
        if (pt[1] < minY) minY = pt[1];
        if (pt[1] > maxY) maxY = pt[1];
      }
    });
    return { minX, minY, maxX, maxY };
  }

  function minEdgeDistSq(px, py, polys) {
    let best = 1e18;
    for (let pi = 0; pi < polys.length; pi++) {
      const ring = polys[pi];
      for (let i = 0; i < ring.length - 1; i++) {
        const x1 = ring[i][0], y1 = ring[i][1];
        const x2 = ring[i + 1][0], y2 = ring[i + 1][1];
        const dx = x2 - x1, dy = y2 - y1;
        const lenSq = dx * dx + dy * dy;
        let t = lenSq > 1e-12 ? ((px - x1) * dx + (py - y1) * dy) / lenSq : 0;
        if (t < 0) t = 0;
        else if (t > 1) t = 1;
        const cx = x1 + t * dx, cy = y1 + t * dy;
        const dSq = (px - cx) * (px - cx) + (py - cy) * (py - cy);
        if (dSq < best) best = dSq;
      }
    }
    return best;
  }

  function findInteriorPoint(polys, fallbackX, fallbackY) {
    if (!polys || !polys.length) return [fallbackX, fallbackY];
    const bb = polyBBox(polys);
    const span = Math.max(1, Math.min(bb.maxX - bb.minX, bb.maxY - bb.minY));
    if (pipPolys(fallbackX, fallbackY, polys) && minEdgeDistSq(fallbackX, fallbackY, polys) >= (span * 0.18) * (span * 0.18)) {
      return [fallbackX, fallbackY];
    }
    let bestPt = pipPolys(fallbackX, fallbackY, polys) ? [fallbackX, fallbackY] : null;
    let bestDistSq = bestPt ? minEdgeDistSq(bestPt[0], bestPt[1], polys) : -1;
    const steps = 11;
    for (let ix = 1; ix < steps; ix++) {
      const gx = bb.minX + ((bb.maxX - bb.minX) * ix) / steps;
      for (let iy = 1; iy < steps; iy++) {
        const gy = bb.minY + ((bb.maxY - bb.minY) * iy) / steps;
        if (!pipPolys(gx, gy, polys)) continue;
        const dSq = minEdgeDistSq(gx, gy, polys);
        if (dSq > bestDistSq) {
          bestDistSq = dSq;
          bestPt = [gx, gy];
        }
      }
    }
    if (!bestPt) {
      // P2-D: Exact scanline bisection across sorted vertex Y levels — guaranteed strictly inside ANY positive-area polygon/sliver!
      const ys = [];
      for (let pi = 0; pi < polys.length; pi++) {
        const ring = polys[pi];
        for (let i = 0; i < ring.length; i++) ys.push(ring[i][1]);
      }
      ys.sort((a, b) => a - b);
      const uniqY = [];
      for (let i = 0; i < ys.length; i++) {
        if (!uniqY.length || ys[i] - uniqY[uniqY.length - 1] > 1e-9) uniqY.push(ys[i]);
      }
      let bestSpan = -1;
      for (let yi = 0; yi < uniqY.length - 1; yi++) {
        const ym = 0.5 * (uniqY[yi] + uniqY[yi + 1]);
        const xs = [];
        for (let pi = 0; pi < polys.length; pi++) {
          const ring = polys[pi];
          for (let i = 0; i < ring.length - 1; i++) {
            const y1 = ring[i][1], y2 = ring[i + 1][1];
            if ((y1 > ym) !== (y2 > ym)) {
              xs.push(ring[i][0] + ((ym - y1) * (ring[i + 1][0] - ring[i][0])) / (y2 - y1));
            }
          }
        }
        xs.sort((a, b) => a - b);
        for (let k = 0; k + 1 < xs.length; k += 2) {
          const spanW = xs[k + 1] - xs[k];
          const mx = 0.5 * (xs[k] + xs[k + 1]);
          if (spanW > bestSpan && pipPolys(mx, ym, polys)) {
            bestSpan = spanW;
            bestPt = [mx, ym];
          }
        }
      }
    }
    return bestPt || [fallbackX, fallbackY];
  }

  /** P1-03: 폴리곤 내부에서 수평 폭이 가장 넓은 안전 후보 중심점 최대 6개 산출 */
  function computeInteriorAnchors(polys, bb, primaryPt) {
    const out = [primaryPt];
    if (!polys || !polys.length) return out;
    const wSpan = bb.maxX - bb.minX;
    const hSpan = bb.maxY - bb.minY;
    if (wSpan <= 0.5 || hSpan <= 0.5) return out;
    const chords = [];
    const rows = 9;
    const cols = 24;
    for (let r = 1; r < rows; r++) {
      const y = bb.minY + (hSpan * r) / rows;
      let runStart = -1;
      for (let c = 0; c <= cols; c++) {
        const x = bb.minX + (wSpan * c) / cols;
        const inside = c < cols && pipPolys(x, y, polys);
        if (inside && runStart < 0) runStart = c;
        if (!inside && runStart >= 0) {
          const midX = bb.minX + (wSpan * (runStart + c - 1) * 0.5) / cols;
          const runW = ((c - runStart) * wSpan) / cols;
          if (pipPolys(midX, y, polys)) chords.push({ x: midX, y, w: runW });
          runStart = -1;
        }
      }
    }
    chords.sort((a, b) => b.w - a.w);
    for (let i = 0; i < chords.length && out.length < 6; i++) {
      const ch = chords[i];
      if (!out.some((p) => Math.hypot(p[0] - ch.x, p[1] - ch.y) < Math.min(wSpan, hSpan) * 0.14)) {
        out.push([ch.x, ch.y]);
      }
    }
    return out;
  }

  /** P1-03 + P2-A + P2-02: 글자 상·중·하 3단 전체에 걸쳐 개별 글리프 외곽과 경계 여백을 엄격 검증 (잉크 경계 이탈 0건!) */
  function rectInsidePolys(wx, wyBaseline, wWorld, fsWorld, polys, txt, zoomK) {
    if (!polys || !polys.length) return true;
    const minClear = Math.max(1.5 / Math.max(0.5, zoomK || 1), fsWorld * 0.14);
    const minClearSq = minClear * minClear;
    const ys = [wyBaseline - fsWorld * 0.94, wyBaseline - fsWorld * 0.44, wyBaseline + fsWorld * 0.18];
    const halfW = wWorld * 0.54;
    const xs = [
      wx - halfW,
      wx - halfW * 0.66,
      wx - halfW * 0.33,
      wx,
      wx + halfW * 0.33,
      wx + halfW * 0.66,
      wx + halfW,
    ];
    for (let yi = 0; yi < ys.length; yi++) {
      for (let xi = 0; xi < xs.length; xi++) {
        if (!pipPolys(xs[xi], ys[yi], polys)) return false;
        if (minEdgeDistSq(xs[xi], ys[yi], polys) < minClearSq) return false;
      }
    }
    if (txt) {
      const chars = Array.from(String(txt));
      const advs = chars.map((ch) => {
        const c = ch.charCodeAt(0);
        return c > 0x2e80 ? fsWorld * 1.08 : ch === " " ? fsWorld * 0.32 : fsWorld * 0.70;
      });
      let totW = 0;
      for (let i = 0; i < advs.length; i++) totW += advs[i];
      let curX = wx - totW / 2;
      for (let i = 0; i < chars.length; i++) {
        const cw = advs[i];
        const ch = chars[i];
        const leftX = curX + cw * 0.02;
        const midX = curX + cw * 0.5;
        const rightX = curX + cw * 0.98;
        curX += cw;
        if (!ch.trim()) continue;
        for (let yi = 0; yi < ys.length; yi++) {
          const y = ys[yi];
          if (!pipPolys(leftX, y, polys) || !pipPolys(midX, y, polys) || !pipPolys(rightX, y, polys)) {
            return false;
          }
          if (
            minEdgeDistSq(leftX, y, polys) < minClearSq ||
            minEdgeDistSq(midX, y, polys) < minClearSq ||
            minEdgeDistSq(rightX, y, polys) < minClearSq
          ) {
            return false;
          }
        }
      }
    }
    return true;
  }

  /** P1-09: SVG 2 preserveAspectRatio="xMidYMid meet" 기준 실제 가시 viewBox 사각형 역산 */
  function getVisibleViewBoxRect(svgNode, vbW, vbH) {
    const rect = svgNode && typeof svgNode.getBoundingClientRect === "function" ? svgNode.getBoundingClientRect() : null;
    if (rect && rect.width > 10 && rect.height > 10) {
      const s = Math.min(rect.width / vbW, rect.height / vbH);
      if (s > 0.01) {
        const visW = rect.width / s;
        const visH = rect.height / s;
        return {
          minX: (vbW - visW) / 2,
          maxX: (vbW + visW) / 2,
          minY: (vbH - visH) / 2,
          maxY: (vbH + visH) / 2,
        };
      }
    }
    return { minX: 0, maxX: vbW, minY: 0, maxY: vbH };
  }

  /** P1-A: Sutherland-Hodgman 사각형 클리핑으로 실제 채움 교차 면적 > 0 여부 정밀 판정 */
  function clipRingAgainstEdge(pts, isInside, intersect) {
    const out = [];
    const n = pts.length;
    if (!n) return out;
    let prev = pts[n - 1];
    let prevIn = isInside(prev);
    for (let i = 0; i < n; i++) {
      const cur = pts[i];
      const curIn = isInside(cur);
      if (curIn) {
        if (!prevIn) out.push(intersect(prev, cur));
        out.push(cur);
      } else if (prevIn) {
        out.push(intersect(prev, cur));
      }
      prev = cur;
      prevIn = curIn;
    }
    return out;
  }

  function clippedRingPoints(ring, r) {
    if (!ring || ring.length < 3) return [];
    let pts = ring;
    if (pts.length > 1 && pts[0][0] === pts[pts.length - 1][0] && pts[0][1] === pts[pts.length - 1][1]) {
      pts = pts.slice(0, -1);
    }
    if (pts.length < 3) return [];
    pts = clipRingAgainstEdge(pts, (p) => p[0] >= r.minX, (a, b) => {
      const t = (r.minX - a[0]) / (b[0] - a[0] || 1e-18);
      return [r.minX, a[1] + t * (b[1] - a[1])];
    });
    if (pts.length < 3) return [];
    pts = clipRingAgainstEdge(pts, (p) => p[0] <= r.maxX, (a, b) => {
      const t = (r.maxX - a[0]) / (b[0] - a[0] || 1e-18);
      return [r.maxX, a[1] + t * (b[1] - a[1])];
    });
    if (pts.length < 3) return [];
    pts = clipRingAgainstEdge(pts, (p) => p[1] >= r.minY, (a, b) => {
      const t = (r.minY - a[1]) / (b[1] - a[1] || 1e-18);
      return [a[0] + t * (b[0] - a[0]), r.minY];
    });
    if (pts.length < 3) return [];
    pts = clipRingAgainstEdge(pts, (p) => p[1] <= r.maxY, (a, b) => {
      const t = (r.maxY - a[1]) / (b[1] - a[1] || 1e-18);
      return [a[0] + t * (b[0] - a[0]), r.maxY];
    });
    return pts.length >= 3 ? pts : [];
  }

  function clippedRingArea(ring, r) {
    const pts = clippedRingPoints(ring, r);
    if (pts.length < 3) return 0;
    let area2 = 0;
    for (let i = 0; i < pts.length; i++) {
      const nxt = pts[(i + 1) % pts.length];
      area2 += pts[i][0] * nxt[1] - nxt[0] * pts[i][1];
    }
    return Math.abs(area2) * 0.5;
  }

  /** P2-03: 면적 가중 폴리곤 무게중심 + 오목 형상(파주시 등) 외부 이탈 시 내부점 폴백 보장 */
  function clippedPolysCentroid(polys, r) {
    let bestPts = null;
    let bestArea = 0;
    let bestSigned2 = 0;
    for (let pi = 0; pi < (polys || []).length; pi++) {
      const pts = clippedRingPoints(polys[pi], r);
      if (pts.length < 3) continue;
      let a2 = 0;
      for (let i = 0; i < pts.length; i++) {
        const nxt = pts[(i + 1) % pts.length];
        a2 += pts[i][0] * nxt[1] - nxt[0] * pts[i][1];
      }
      const area = Math.abs(a2) * 0.5;
      if (area > bestArea) {
        bestArea = area;
        bestSigned2 = a2;
        bestPts = pts;
      }
    }
    if (!bestPts || Math.abs(bestSigned2) < 1e-9) return null;
    let cx = 0, cy = 0;
    for (let i = 0; i < bestPts.length; i++) {
      const p1 = bestPts[i];
      const p2 = bestPts[(i + 1) % bestPts.length];
      const cross = p1[0] * p2[1] - p2[0] * p1[1];
      cx += (p1[0] + p2[0]) * cross;
      cy += (p1[1] + p2[1]) * cross;
    }
    cx /= 3 * bestSigned2;
    cy /= 3 * bestSigned2;
    const closed = bestPts.concat([bestPts[0]]);
    if (pipRing(cx, cy, closed)) return [cx, cy];
    return findInteriorPoint([closed], cx, cy);
  }

  function polysIntersectRect(polys, bbox, r) {
    if (!polys || !polys.length) return false;
    if (bbox && (bbox.maxX <= r.minX || bbox.minX >= r.maxX || bbox.maxY <= r.minY || bbox.minY >= r.maxY)) {
      return false;
    }
    let totalArea = 0;
    for (let pi = 0; pi < polys.length; pi++) {
      totalArea += clippedRingArea(polys[pi], r);
      if (totalArea > 1e-6) return true;
    }
    return false;
  }

  function getSvgRenderScale(svgNode, vbW, vbH) {
    if (svgNode && typeof svgNode.getScreenCTM === "function") {
      try {
        const ctm = svgNode.getScreenCTM();
        if (ctm && Number.isFinite(ctm.a) && ctm.a > 0.05) {
          return Math.max(0.22, Math.min(2.5, Math.min(Math.abs(ctm.a), Math.abs(ctm.d || ctm.a))));
        }
      } catch (_) {}
    }
    const rect = svgNode && typeof svgNode.getBoundingClientRect === "function" ? svgNode.getBoundingClientRect() : null;
    if (rect && rect.width > 40 && rect.height > 40) {
      return Math.max(0.22, Math.min(2.5, Math.min(rect.width / vbW, rect.height / vbH)));
    }
    return 0.88;
  }

  function getFontBoost() {
    try {
      return document.documentElement && document.documentElement.getAttribute("data-font") === "large" ? 1.14 : 1.0;
    } catch (_) {
      return 1.0;
    }
  }

  function isDark() {
    const attr = document.documentElement.getAttribute("data-theme");
    if (attr === "dark") return true;
    if (attr === "light") return false;
    return Boolean(window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches);
  }

  /** R2-P2-02: 지도 채색과 범례가 라이트/다크 모두 100% 동일한 팔레트 단일 소스 사용 */
  const PALETTES = {
    wow: {
      light: ["#EA8C7D", "#F3B399", "#F9D8BD", "#F1ECE0", "#C9E0F7", "#9EC6F0"],
      dark: ["#B91C1C", "#C2410C", "#92400E", "#334155", "#1D4ED8", "#1E3A8A"],
    },
    price: {
      light: ["#E48D75", "#F2B58F", "#F6D99A", "#C3E4C5", "#C7E7E2", "#D4E5F5"],
      dark: ["#7C2D12", "#9A3412", "#854D0E", "#166534", "#0F766E", "#1E3A5F"],
    },
    jeonse: {
      light: ["#86DFBE", "#B5EED9", "#FBE8A6", "#FBC493", "#F4A4A4"],
      dark: ["#065F46", "#047857", "#854D0E", "#9A3412", "#7F1D1D"],
    },
    dd: {
      light: ["#EF9A91", "#F7CBA9", "#F1ECE0", "#A6CCF2"],
      dark: ["#991B1B", "#9A3412", "#334155", "#1E40AF"],
    },
    budget: {
      light: ["#86DFBE", "#FBE8A6", "#EFEAE0"],
      dark: ["#059669", "#B45309", "#242F40"],
    },
  };

  function getPalette(mode) {
    const p = PALETTES[mode] || PALETTES.wow;
    return isDark() ? p.dark : p.light;
  }

  function evalBudget(priceEok, regStatus) {
    if (typeof window.evaluateReBudget === "function") {
      if (state.budgetBundle) {
        return window.evaluateReBudget(priceEok, regStatus, state.budgetBundle);
      }
      if (state.budgetEok !== null && Number.isFinite(state.budgetEok)) {
        const syntheticPlan = { maxBudgetEok: state.budgetEok, ltvPct: 70 };
        const syntheticBundle = {
          valid: true,
          ltvMode: "first",
          perRegionDiff: false,
          primary: syntheticPlan,
          nonRegPlan: syntheticPlan,
          regPlan: syntheticPlan,
        };
        return window.evaluateReBudget(priceEok, regStatus, syntheticBundle);
      }
    }
    return { tier: "unset", cls: "re-budget-over", txt: "예산 입력 필요", budgetEok: null, fits: false, uncertain: false };
  }

  function colorForRegion(reg) {
    const dark = isDark();
    if (!reg) return dark ? "#273244" : "#ECE6DA";
    const mode = state.colorMode;
    const pal = getPalette(mode);
    if (mode === "wow") {
      if (reg.wow_sale_pct == null || !Number.isFinite(Number(reg.wow_sale_pct))) return pal[3];
      const v = Number(reg.wow_sale_pct);
      if (v >= 0.15) return pal[0];
      if (v >= 0.08) return pal[1];
      if (v > 0.01) return pal[2];
      if (v >= -0.01) return pal[3];
      if (v > -0.08) return pal[4];
      return pal[5];
    }
    if (mode === "price") {
      const p = Number(reg.sale_eok || 0);
      if (p >= 22) return pal[0];
      if (p >= 15) return pal[1];
      if (p >= 11) return pal[2];
      if (p >= 8) return pal[3];
      if (p >= 5.5) return pal[4];
      return pal[5];
    }
    if (mode === "jeonse") {
      const jr = Number(reg.jeonse_ratio || 0);
      if (jr >= 62) return pal[0];
      if (jr >= 56) return pal[1];
      if (jr >= 50) return pal[2];
      if (jr >= 44) return pal[3];
      return pal[4];
    }
    if (mode === "dd") {
      const dd = reg.dd_2y_pct == null ? null : Number(reg.dd_2y_pct);
      if (dd === null) return pal[2];
      if (dd >= -0.5) return pal[0];
      if (dd >= -2.5) return pal[1];
      if (dd >= -5.0) return pal[2];
      return pal[3];
    }
    if (mode === "budget") {
      const rs = reg.reg_status || "non_regulated";
      const vAvg = evalBudget(reg.sale_eok, rs);
      const vMin = evalBudget(reg.complex_min_eok != null ? reg.complex_min_eok : reg.sale_eok, rs);
      if (vAvg.tier === "unset" || vAvg.tier === "zero") return pal[2];
      if (vAvg.tier === "verify" || vMin.tier === "verify") return pal[1];
      if (vAvg.fits && vMin.fits) return pal[0];
      if (vAvg.fits || vMin.fits || vMin.tier === "stretch") return pal[1];
      return pal[2];
    }
    return dark ? "#273244" : "#ECE6DA";
  }

  function legendHtml() {
    const mode = state.colorMode;
    const pal = getPalette(mode);
    const item = (c, t) => `<span class="re-legend-item"><span class="re-legend-box" style="background:${c}"></span>${esc(t)}</span>`;
    if (mode === "wow") {
      return `<strong>KB 주간 매매 변동률 (실측)</strong><div class="re-legend-scale">${item(pal[0], "+0.15%↑")}${item(pal[1], "+0.08~0.15%")}${item(pal[2], "+0.01~0.08%")}${item(pal[3], "보합")}${item(pal[4], "-0.01~-0.08%")}${item(pal[5], "-0.08%↓")}</div>`;
    }
    if (mode === "price") {
      return `<strong>84㎡ 지역 추정 참고가</strong><div class="re-legend-scale">${item(pal[0], "22억↑")}${item(pal[1], "15~22억")}${item(pal[2], "11~15억")}${item(pal[3], "8~11억")}${item(pal[4], "5.5~8억")}${item(pal[5], "5.5억↓")}</div>`;
    }
    if (mode === "jeonse") {
      return `<strong>지역 참고 전세가율</strong><div class="re-legend-scale">${item(pal[0], "62%↑")}${item(pal[1], "56~62%")}${item(pal[2], "50~56%")}${item(pal[3], "44~50%")}${item(pal[4], "44%↓")}</div>`;
    }
    if (mode === "dd") {
      return `<strong>2년 고점 대비 위치 (KB 지수)</strong><div class="re-legend-scale">${item(pal[0], "신고가권")}${item(pal[1], "-2.5% 이내")}${item(pal[2], "-2.5~-5%")}${item(pal[3], "-5%↓ 눌림")}</div>`;
    }
    let bTxt = "입력 필요";
    if (state.budgetBundle && state.budgetBundle.valid) {
      bTxt = state.budgetBundle.perRegionDiff
        ? `비규제 ${state.budgetBundle.nonRegPlan.maxBudgetEok.toFixed(1)}억·규제 ${state.budgetBundle.regPlan.maxBudgetEok.toFixed(1)}억`
        : `${state.budgetBundle.primary.maxBudgetEok.toFixed(1)}억`;
    } else if (state.budgetEok !== null && Number.isFinite(state.budgetEok)) {
      bTxt = `${Number(state.budgetEok).toFixed(1)}억`;
    }
    const midLbl = state.budgetBundle && state.budgetBundle.perRegionDiff ? "일부 단지·주소 확인" : "일부 단지/인접 검토";
    return `<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;"><strong>내 예산(${esc(bTxt)}) 매수 가능 지도</strong><a href="#re-sim-section" class="re-legend-cta">예산 수정 →</a></div><div class="re-legend-scale">${item(pal[0], "지역·대표단지 가능")}${item(pal[1], midLbl)}${item(pal[2], "예산 초과")}</div>`;
  }

  function labelValueText(reg) {
    if (!reg) return "";
    if (state.colorMode === "wow") {
      if (reg.wow_sale_pct == null || !Number.isFinite(Number(reg.wow_sale_pct))) return "—";
      const v = Number(reg.wow_sale_pct);
      return (v > 0 ? "+" : "") + v.toFixed(2) + "%";
    }
    if (state.colorMode === "price" || state.colorMode === "budget") {
      return Number(reg.sale_eok || 0).toFixed(1) + "억";
    }
    if (state.colorMode === "jeonse") {
      return Number(reg.jeonse_ratio || 0).toFixed(0) + "%";
    }
    return reg.dd_2y_pct == null ? "—" : Number(reg.dd_2y_pct).toFixed(1) + "%";
  }

  /** Safe-inset fitBounds so 연천/평택/범례/우측 레이어 스택과 절대 겹치거나 잘리지 않음 */
  function fitBounds(bounds, padRatio) {
    if (!state.proj) return;
    const p1 = state.proj(bounds[0], bounds[3]);
    const p2 = state.proj(bounds[2], bounds[1]);
    const bw = Math.max(10, Math.abs(p2[0] - p1[0]));
    const bh = Math.max(10, Math.abs(p2[1] - p1[1]));
    const narrow = window.innerWidth <= 640;
    const insL = narrow ? 14 : 22;
    const insR = narrow ? 14 : 22;
    const insT = narrow ? 16 : 22;
    const insB = narrow ? 16 : 22;
    const availW = STAGE_W - insL - insR;
    const availH = STAGE_H - insT - insB;
    const pad = padRatio || 0.9;
    const k = Math.max(0.75, Math.min(9.5, Math.min((availW * pad) / bw, (availH * pad) / bh)));
    const cx = (p1[0] + p2[0]) / 2;
    const cy = (p1[1] + p2[1]) / 2;
    const targetX = insL + availW / 2;
    const targetY = insT + availH / 2;
    state.k = k;
    state.tx = targetX - cx * k;
    state.ty = targetY - cy * k;
    applyTransform();
  }

  let gViewport, gWash, gRegions, gActiveRings, gFocusRings, ringSelected, ringHover, ringFocusHalo, ringFocus, seoulOuterCasing, gRegulation, gRivers, gRiverHalos, gRiverCores, gRiverLabels, gHighways, gHwCasings, gHwCores, gHwLabels, gSubway, gSubCasings, gSubCores, gSubMarks, gBridges, gLandmarks, gLabels, landClipPath;

  function rectsOverlap(a, b) {
    return a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
  }

  /** Conservative stage-space text width (Hangul/CJK ≈ 1.08em, ASCII/digits ≈ 0.66em) so labels never collide. */
  function estimateTextW(str, fsPx) {
    let w = 0;
    const s = String(str || "");
    for (let i = 0; i < s.length; i++) {
      const code = s.charCodeAt(i);
      w += code > 0x2e80 ? fsPx * 1.08 : fsPx * 0.66;
    }
    return w;
  }

  function toScreenPt(mx, my) {
    const rK = Number(state.k.toFixed(3));
    const rTx = Number(state.tx.toFixed(2));
    const rTy = Number(state.ty.toFixed(2));
    return [mx * rK + rTx, my * rK + rTy];
  }

  function announceMap(msg) {
    const live = document.getElementById("re-map-live");
    if (live) live.textContent = String(msg || "");
  }

  function applyTransform() {
    if (!gViewport) return;
    const rTx = Number(state.tx.toFixed(2));
    const rTy = Number(state.ty.toFixed(2));
    const rK = Number(state.k.toFixed(3));
    gViewport.setAttribute("transform", `translate(${rTx.toFixed(2)},${rTy.toFixed(2)}) scale(${rK.toFixed(3)})`);
    const zLbl = document.getElementById("re-zoom-level");
    if (zLbl) zLbl.textContent = `${state.k.toFixed(1)}×`;
    updateProgressiveDetails();
  }

  function rebuildLandClip() {
    const geoSrc = activeGeoForRead();
    if (!landClipPath || !geoSrc || !state.proj) return;
    landClipPath.innerHTML = "";
    const regs = copyStrictArray(geoSrc.regions, 67);
    regs.forEach((r) => {
      const show = r.sido === "서울" ? state.layers.seoul : state.layers.gg;
      if (!show) return;
      landClipPath.appendChild(svgEl("path", { d: polyToD(r.polys, state.proj) }));
    });
    // P1-04: 시·구 경계 미세 틈새(왕숙천 합류점 등)를 활성 권역 범위 안에서만 이음매 폴리곤으로 보강해 수계 단절 0건 보장!
    const seams = geoSrc.clip_seams === undefined ? [] : copyStrictArray(geoSrc.clip_seams);
    seams.forEach((cs) => {
      const req = cs && cs.sidos !== undefined ? copyStrictArray(cs.sidos) : [];
      if (!req.length || readStrictArrayLen(cs.poly) < 4) return;
      const show = req.every((s) => (s === "서울" ? state.layers.seoul : state.layers.gg));
      if (!show) return;
      landClipPath.appendChild(svgEl("path", { d: polyToD([cs.poly], state.proj) }));
    });
  }

  function updateProgressiveDetails() {
    const k = Number(state.k.toFixed(3));
    const txR = Number(state.tx.toFixed(2));
    const tyR = Number(state.ty.toFixed(2));
    // P1-02 + P1-09 + P1-A: 실제 SVG transform 반올림 좌표와 동일한 정밀도로 가시 영역(visRect/worldVisRect) 계산!
    const svgNode = document.getElementById("re-map-svg");
    const mapStageNode = document.getElementById("re-map-stage");
    const pxRatio = getSvgRenderScale(svgNode, STAGE_W, STAGE_H);
    const invPx = 1 / pxRatio;
    const visRect = getVisibleViewBoxRect(svgNode, STAGE_W, STAGE_H);
    const worldVisRect = {
      minX: (visRect.minX - txR) / k,
      maxX: (visRect.maxX - txR) / k,
      minY: (visRect.minY - tyR) / k,
      maxY: (visRect.maxY - tyR) / k,
    };
    let focusedLostToOffscreen = false;
    const fontBoost = getFontBoost();
    const isNarrow = typeof window !== "undefined" && window.innerWidth <= 640;
    const baseAt28 = Math.max(0.88, 1.0 - 0.09 * Math.log2(2.8 / 2.2));
    const denseFactor = k <= 2.2
      ? 1.0
      : k <= 2.8
        ? Math.max(0.88, 1.0 - 0.09 * Math.log2(k / 2.2))
        : Math.min(1.58, baseAt28 + 0.38 * Math.log2(k / 2.8));
    const subZoomGrow = k <= 2.8 ? 1.0 : Math.min(1.48, 1.0 + 0.28 * Math.log2(k / 2.8));
    const subCssPx = (isNarrow ? 10.2 : 10.4) * subZoomGrow * fontBoost;
    const placed = [];
    const showSeoul = Boolean(state.layers.seoul);
    const showGg = Boolean(state.layers.gg);

    if (gWash) {
      gWash.querySelectorAll("[data-wash-sido]").forEach((el) => {
        const s = el.getAttribute("data-wash-sido");
        el.style.display = (s === "서울" ? showSeoul : showGg) ? "" : "none";
      });
    }
    if (seoulOuterCasing) {
      seoulOuterCasing.style.display = showSeoul && showGg ? "" : "none";
    }
    if (gRegions) {
      gRegions.querySelectorAll("path[data-sido]").forEach((p) => {
        const s = p.getAttribute("data-sido");
        const kb = p.getAttribute("data-kb");
        const visibleBySido = s === "서울" ? showSeoul : showGg;
        p.style.display = visibleBySido ? "" : "none";
        // P1-A (WCAG 2.4.11): 실제 렌더링 경로·반올림 변환 기준 채움 영역 교차 면적 > 0 일 때만 포커스 허용!
        let inViewport = visibleBySido;
        if (visibleBySido && kb && state.regionSvgGeom && state.regionSvgGeom[kb]) {
          const geom = state.regionSvgGeom[kb];
          inViewport = polysIntersectRect(geom.polys, geom.bbox, worldVisRect);
        }
        p.setAttribute("tabindex", inViewport ? "0" : "-1");
        if (inViewport) p.removeAttribute("aria-hidden");
        else {
          p.setAttribute("aria-hidden", "true");
          if (document.activeElement === p) focusedLostToOffscreen = true;
        }
      });
    }
    // P2-01: 서울/경기 범위 전환 또는 팬·줌 직후 선택·호버·포커스 윤곽선 가시성을 즉시 동기화 (유령 윤곽선 0건!)
    syncSelectedRing();
    if (typeof state.syncActiveRingsVisibility === "function") {
      state.syncActiveRingsVisibility();
    }
    if (gRegulation) {
      gRegulation.style.display = state.layers.regulation ? "" : "none";
      if (state.layers.regulation) {
        gRegulation.querySelectorAll("path[data-sido]").forEach((p) => {
          const s = p.getAttribute("data-sido");
          p.style.display = (s === "서울" ? showSeoul : showGg) ? "" : "none";
        });
      }
    }

    // P1-04: 레이어 간 마커 충돌 0건을 위해 활성 지하철 역 점·선택 역 링·선택 역 라벨을 최우선 계산 및 예약!
    const allStationDotBoxes = [];
    const bridgeDotBoxesForSel = [];
    const placedStationNames = new Set();
    const selStName = state.selectedStationName || null;
    if (gSubway) {
      gSubway.style.display = state.layers.subway ? "" : "none";
      if (state.layers.subway) {
        gSubway.querySelectorAll("[data-line-id]").forEach((el) => {
          const lid = el.getAttribute("data-line-id");
          el.style.display = state.activeLines.has(lid) ? "" : "none";
        });
        gSubway.querySelectorAll("path.re-sub-casing").forEach((p) => {
          p.setAttribute("stroke-width", Math.min(5.4, 3.8 + k * 0.25).toFixed(2));
        });
        gSubway.querySelectorAll("path.re-sub-line").forEach((p) => {
          p.setAttribute("stroke-width", Math.min(2.8, 2.0 + k * 0.15).toFixed(2));
        });
        if (gSubMarks) {
          const stScale = (subCssPx * invPx) / 12;
          const stFsScreen = 12 * stScale;
          const dotRStage = 2.4 * invPx;
          const dotStrokeStage = 1.25 * invPx;
          let selRingEl = gSubMarks.querySelector(".re-station-ring");
          if (!selRingEl) {
            selRingEl = svgEl("circle", { class: "re-station-ring", cx: "0", cy: "0", r: "0", style: "display:none;" });
            gSubMarks.appendChild(selRingEl);
          }
          let selLeaderEl = gSubMarks.querySelector(".re-station-leader");
          if (!selLeaderEl) {
            selLeaderEl = svgEl("line", { class: "re-station-leader", stroke: "var(--re-sel-station-ink)", "pointer-events": "none", style: "display:none;" });
            gSubMarks.appendChild(selLeaderEl);
          }
          selLeaderEl.style.display = "none";
          let selRingPlaced = false;

          gSubMarks.querySelectorAll("circle.re-station-dot").forEach((c) => {
            const lid = c.parentNode && c.parentNode.getAttribute("data-line-id");
            const cSido = c.getAttribute("data-sido") || "서울";
            const stName = c.getAttribute("data-station") || "";
            const inScope = (!lid || state.activeLines.has(lid)) && ((cSido === "서울" && showSeoul) || (cSido !== "서울" && showGg));
            const isSelDot = Boolean(selStName && stName === selStName);
            const showDot = inScope && (k >= 1.25 || isSelDot);
            c.setAttribute("r", ((isSelDot ? dotRStage * 1.45 : dotRStage) / k).toFixed(2));
            c.setAttribute("stroke-width", (dotStrokeStage / k).toFixed(2));
            c.style.display = showDot ? "" : "none";
            if (showDot) {
              const cx = Number(c.getAttribute("cx") || 0);
              const cy = Number(c.getAttribute("cy") || 0);
              const [sx, sy] = toScreenPt(cx, cy);
              const dotMargin = 220 * invPx;
              if (sx >= visRect.minX - dotMargin && sx <= visRect.maxX + dotMargin && sy >= visRect.minY - dotMargin && sy <= visRect.maxY + dotMargin) {
                const padR = (isSelDot ? dotRStage * 2.9 : dotRStage) + dotStrokeStage * 0.7 + 3.2 * invPx;
                allStationDotBoxes.push({ x: sx - padR, y: sy - padR, w: padR * 2, h: padR * 2 });
              }
              if (isSelDot && !selRingPlaced) {
                selRingEl.setAttribute("cx", cx.toFixed(2));
                selRingEl.setAttribute("cy", cy.toFixed(2));
                selRingEl.setAttribute("r", ((dotRStage * 2.8) / k).toFixed(2));
                selRingEl.setAttribute("stroke-width", ((2.2 * invPx) / k).toFixed(2));
                selRingEl.style.display = "";
                selRingPlaced = true;
              }
            }
          });
          if (!selRingPlaced) selRingEl.style.display = "none";

          // 검색 선택 역을 지역명·대교·타 역보다 먼저 충돌 0건 자리에 배치 (강제 겹침 폴백 0건!)
          gSubMarks.querySelectorAll("text.re-station-label").forEach((t) => t.classList.remove("is-selected"));
          if (gBridges && state.layers.bridges) {
            const brScalePre = (subCssPx * invPx) / 12;
            const brDotR = 4.2 * brScalePre;
            const brDotMargin = 220 * invPx;
            gBridges.querySelectorAll("[data-tier]").forEach((b) => {
              const brSido = b.getAttribute("data-sido") || "서울";
              if ((brSido === "서울" && !showSeoul) || (brSido !== "서울" && !showGg)) return;
              const tier = Number(b.getAttribute("data-tier") || 2);
              if (!(tier === 1 ? k >= 1.7 : k >= 2.6)) return;
              const [bsx, bsy] = toScreenPt(Number(b.getAttribute("data-bx") || 0), Number(b.getAttribute("data-by") || 0));
              if (bsx < visRect.minX - brDotMargin || bsx > visRect.maxX + brDotMargin || bsy < visRect.minY - brDotMargin || bsy > visRect.maxY + brDotMargin) return;
              bridgeDotBoxesForSel.push({ x: bsx - brDotR, y: bsy - brDotR, w: brDotR * 2, h: brDotR * 2 });
            });
          }
          if (selStName) {
            const selNodes = Array.from(gSubMarks.querySelectorAll("text.re-station-label")).filter((t) => {
              const lid = t.parentNode && t.parentNode.getAttribute("data-line-id");
              const tSido = t.getAttribute("data-sido") || "서울";
              return (t.textContent || "").trim() === selStName &&
                (!lid || state.activeLines.has(lid)) &&
                ((tSido === "서울" && showSeoul) || (tSido !== "서울" && showGg));
            });
            const primarySel = selNodes[0];
            if (primarySel) {
              const tx = Number(primarySel.getAttribute("data-sx") || 0);
              const ty = Number(primarySel.getAttribute("data-sy") || 0);
              const [sx, sy] = toScreenPt(tx, ty);
              const sw = estimateTextW(primarySel.textContent, stFsScreen) * 1.12 + 16;
              const sh = stFsScreen * 1.28 + 8;
              const minBx = visRect.minX + 4;
              const maxBx = visRect.maxX - sw - 4;
              const minBy = visRect.minY + 4;
              const maxBy = visRect.maxY - sh - 4;
              const makeSelSlot = (ox, oy, anchor) => {
                const bx = anchor === "start" ? sx + ox * stScale - 3 : anchor === "end" ? sx + ox * stScale - sw + 3 : sx + ox * stScale - sw / 2;
                const by = sy + oy * stScale - stFsScreen * 1.0 - 3;
                return { ox, oy, anchor, box: { x: bx, y: by, w: sw, h: sh } };
              };
              const selSlots = [
                makeSelSlot(12, 4, "start"),
                makeSelSlot(-12, 4, "end"),
                makeSelSlot(0, -13, "middle"),
                makeSelSlot(0, 21, "middle"),
                makeSelSlot(14, -14, "start"),
                makeSelSlot(-14, -14, "end"),
                makeSelSlot(14, 22, "start"),
                makeSelSlot(-14, 22, "end"),
                makeSelSlot(0, -26, "middle"),
                makeSelSlot(0, 34, "middle"),
                makeSelSlot(24, 4, "start"),
                makeSelSlot(-24, 4, "end"),
                makeSelSlot(24, -22, "start"),
                makeSelSlot(-24, -22, "end"),
                makeSelSlot(24, 30, "start"),
                makeSelSlot(-24, 30, "end"),
                makeSelSlot(0, -40, "middle"),
                makeSelSlot(0, 48, "middle"),
                makeSelSlot(38, -14, "start"),
                makeSelSlot(-38, -14, "end"),
                makeSelSlot(38, 24, "start"),
                makeSelSlot(-38, 24, "end"),
                makeSelSlot(0, -56, "middle"),
                makeSelSlot(0, 64, "middle"),
              ];
              let chosenSel = null;
              for (let si = 0; si < selSlots.length; si++) {
                const b = selSlots[si].box;
                if (b.x < minBx || b.x > maxBx || b.y < minBy || b.y > maxBy) continue;
                if (!allStationDotBoxes.some((d) => rectsOverlap(d, b)) && !bridgeDotBoxesForSel.some((d) => rectsOverlap(d, b))) {
                  chosenSel = selSlots[si];
                  break;
                }
              }
              // 근거리 링 전체가 밀집 역 점에 걸린 경우 주변 격자에서 가장 가까운 100% 충돌 없는 자리 탐색
              if (!chosenSel && maxBx > minBx && maxBy > minBy) {
                let bestFree = null;
                let bestDist = 1e9;
                const radX = Math.min(180 * invPx, (visRect.maxX - visRect.minX) * 0.45);
                const radY = Math.min(140 * invPx, (visRect.maxY - visRect.minY) * 0.45);
                for (let gx = -6; gx <= 6; gx++) {
                  for (let gy = -5; gy <= 5; gy++) {
                    if (gx === 0 && gy === 0) continue;
                    const ox = (gx * radX) / (6 * stScale);
                    const oy = (gy * radY) / (5 * stScale);
                    const cand = makeSelSlot(ox, oy, "middle");
                    const b = cand.box;
                    if (b.x < minBx || b.x > maxBx || b.y < minBy || b.y > maxBy) continue;
                    if (allStationDotBoxes.some((d) => rectsOverlap(d, b)) || bridgeDotBoxesForSel.some((d) => rectsOverlap(d, b))) continue;
                    const d_ = Math.hypot(b.x + b.w / 2 - sx, b.y + b.h / 2 - sy);
                    if (d_ < bestDist) {
                      bestDist = d_;
                      bestFree = cand;
                    }
                  }
                }
                chosenSel = bestFree;
              }
              if (chosenSel) {
                placed.push(chosenSel.box);
                placedStationNames.add(selStName);
                primarySel.classList.add("is-selected");
                primarySel.style.display = "";
                primarySel.setAttribute("x", chosenSel.ox.toFixed(1));
                primarySel.setAttribute("y", chosenSel.oy.toFixed(1));
                primarySel.setAttribute("text-anchor", chosenSel.anchor);
                primarySel.setAttribute("transform", `translate(${tx.toFixed(2)},${ty.toFixed(2)}) scale(${(stScale / k).toFixed(4)})`);
                const lblCx = chosenSel.box.x + chosenSel.box.w / 2;
                const lblCy = chosenSel.box.y + chosenSel.box.h / 2;
                if (Math.hypot(lblCx - sx, lblCy - sy) > 22 * stScale) {
                  selLeaderEl.setAttribute("x1", tx.toFixed(2));
                  selLeaderEl.setAttribute("y1", ty.toFixed(2));
                  selLeaderEl.setAttribute("x2", ((lblCx - state.tx) / k).toFixed(2));
                  selLeaderEl.setAttribute("y2", ((lblCy - state.ty) / k).toFixed(2));
                  selLeaderEl.setAttribute("stroke-width", ((1.3 * invPx) / k).toFixed(2));
                  selLeaderEl.setAttribute("stroke-dasharray", `${(2.6 * invPx / k).toFixed(2)} ${(2.2 * invPx / k).toFixed(2)}`);
                  selLeaderEl.style.display = "";
                }
              }
            }
          }
        }
      }
    }

    if (gLabels) {
      const seoulOnly = showSeoul && !showGg;
      const targetNameCss = (isNarrow ? 11.4 : 12.2) * denseFactor * fontBoost;
      const regScale = (targetNameCss * invPx) / 14;
      const nameScreenFs = 14 * regScale;
      const valScreenFs = 12 * regScale;
      const valDyLocal = 15.5;
      const nudges = [
        [0, 0],
        [0, -6],
        [0, 6],
        [-8, 0],
        [8, 0],
        [-6, -6],
        [6, -6],
        [-6, 6],
        [6, 6],
        [0, -12],
        [0, 12],
        [-14, 0],
        [14, 0],
        [0, -18],
        [0, 18],
      ];

      gLabels.querySelectorAll("[data-sido]").forEach((n) => {
        const isSeoul = n.getAttribute("data-sido") === "서울";
        const visibleBySido = isSeoul ? showSeoul : showGg;
        if (!visibleBySido) {
          n.style.display = "none";
          return;
        }
        const kb = n.getAttribute("data-kb");
        const mx0 = Number(n.getAttribute("data-mx") || 0);
        const my0 = Number(n.getAttribute("data-my") || 0);
        const show = isSeoul ? (seoulOnly || k >= 1.45) : true;
        if (!show) {
          n.style.display = "none";
          return;
        }
        const geom = kb && state.regionSvgGeom ? state.regionSvgGeom[kb] : null;
        if (geom && !polysIntersectRect(geom.polys, geom.bbox, worldVisRect)) {
          n.style.display = "none";
          return;
        }
        const t1 = n.querySelector(".re-label-region");
        const t2 = n.querySelector(".re-label-val");
        const nameTxt = t1 ? t1.textContent : "";
        const valTxt = t2 ? t2.textContent : "";
        const wantVal = isSeoul ? (seoulOnly || k >= 1.95) : k >= 1.15;
        const ownPolys = geom && geom.polys ? geom.polys : null;
        const baseAnchors = geom && geom.anchors && geom.anchors.length ? geom.anchors : [[mx0, my0]];
        const regSteps = k > 2.8 ? [1.0, 0.80, 0.64] : [1.0];

        let chosenPos = null;
        let placedWithVal = false;
        let chosenRegScale = regScale;
        const attempts = wantVal ? [true, false] : [false];
        for (let si = 0; si < regSteps.length && !chosenPos; si++) {
          const curRegScale = regScale * regSteps[si];
          const curNameFs = 14 * curRegScale;
          const curValFs = 12 * curRegScale;
          const nameW = estimateTextW(nameTxt, curNameFs) * 1.08 + 8;
          const valW = wantVal ? estimateTextW(valTxt, curValFs) * 1.08 + 8 : 0;
          const nameWWorld = nameW / k;
          const valWWorld = valW / k;
          const fsNameWorld = curNameFs / k;
          const fsValWorld = curValFs / k;
          for (let ai = 0; ai < attempts.length && !chosenPos; ai++) {
            const withV = attempts[ai];
            const w = Math.max(nameW, withV ? valW : 0) + 5;
            const topOff = curNameFs * 1.02 + 3.5;
            const botOff = withV ? valDyLocal * curRegScale + curValFs * 0.42 + 3.5 : curNameFs * 0.36 + 3.5;
            const h = topOff + botOff;
            for (let bi = 0; bi < baseAnchors.length && !chosenPos; bi++) {
              const bx = baseAnchors[bi][0];
              const by = baseAnchors[bi][1];
              const [asx, asy] = toScreenPt(bx, by);
              const nList = bi === 0 ? nudges : [[0, 0], [0, -6], [0, 6], [-8, 0], [8, 0]];
              for (let ni = 0; ni < nList.length; ni++) {
                const dx = nList[ni][0];
                const dy = nList[ni][1];
                const wx = bx + dx / k;
                const wy = by + dy / k;
                // P1-03 + P2-A: 라벨 전체 글리프 폭 + 개별 글자별 경계 안전 여백이 자기 행정구역 폴리곤 안에 엄격히 들어올 때만 배치!
                if (ownPolys) {
                  if (!rectInsidePolys(wx, wy, nameWWorld, fsNameWorld, ownPolys, nameTxt, k)) continue;
                  if (withV && !rectInsidePolys(wx, wy + (valDyLocal * curRegScale) / k, valWWorld, fsValWorld, ownPolys, valTxt, k)) continue;
                }
                const sx = asx + dx;
                const sy = asy + dy;
                if (sx - w / 2 < visRect.minX - 6 || sx + w / 2 > visRect.maxX + 6 || sy - topOff < visRect.minY - 6 || sy + botOff > visRect.maxY + 6) continue;
                const box = { x: sx - w / 2, y: sy - topOff, w, h };
                if (!placed.some((p) => rectsOverlap(p, box)) && !allStationDotBoxes.some((d) => rectsOverlap(d, box))) {
                  placed.push(box);
                  chosenPos = [wx, wy];
                  placedWithVal = withV;
                  chosenRegScale = curRegScale;
                  break;
                }
              }
            }
          }
        }
        if (!chosenPos) {
          n.style.display = "none";
          return;
        }
        n.style.display = "";
        const sc = chosenRegScale / k;
        n.setAttribute(
          "transform",
          `translate(${chosenPos[0].toFixed(2)},${chosenPos[1].toFixed(2)}) scale(${sc.toFixed(4)})`
        );
        if (t2) {
          t2.setAttribute("dy", String(valDyLocal));
          t2.style.display = placedWithVal ? "" : "none";
        }
      });
    }

    if (gRivers) {
      const showRivers = Boolean(state.layers.rivers && (showSeoul || showGg));
      gRivers.style.display = showRivers ? "" : "none";
      if (gRiverLabels) gRiverLabels.style.display = showRivers ? "" : "none";
      if (showRivers) {
        gRivers.querySelectorAll("path[data-river-kind]").forEach((p) => {
          const isMain = p.getAttribute("data-river-kind") === "main";
          const isHalo = p.classList.contains("re-river-halo");
          const base = isMain ? Math.min(9.5, 4.4 + k * 0.95) : Math.min(4.0, 1.8 + k * 0.35);
          p.setAttribute("stroke-width", (isHalo ? base + 2.4 : base).toFixed(2));
        });
        if (gRiverLabels && state.proj) {
          const hanLbl = gRiverLabels.querySelector(".re-river-name");
          if (hanLbl) {
            const cands = [
              [126.970, 37.513],
              [127.080, 37.524],
              [126.912, 37.541],
              [127.022, 37.520],
              [126.865, 37.562],
            ];
            let shown = false;
            if (showSeoul && k >= 2.0) {
              const rScale = ((subCssPx + 0.4) * invPx) / 12;
              const rFsScreen = 12 * rScale;
              // P2-02 (Round 6): letter-spacing(0.16em)·stroke(3px)·y=3 베이스라인 포함 전체 잉크 박스를 visRect 내부로 엄격 제한!
              const rW = estimateTextW("한 강", rFsScreen) * 1.26 + 4.5 * rScale + 12;
              const rTop = rFsScreen * 0.98 + 2.5 * rScale + 2;
              const rBot = rFsScreen * 0.28 + 2.5 * rScale + 2;
              const rH = rTop + rBot;
              const edgePad = 4 * invPx;
              for (let ci = 0; ci < cands.length; ci++) {
                const pt = state.proj(cands[ci][0], cands[ci][1]);
                const [sx, sy] = toScreenPt(pt[0], pt[1]);
                const baseSy = sy + 3 * rScale;
                const box = { x: sx - rW / 2, y: baseSy - rTop, w: rW, h: rH };
                if (
                  box.x < visRect.minX + edgePad ||
                  box.x + box.w > visRect.maxX - edgePad ||
                  box.y < visRect.minY + edgePad ||
                  box.y + box.h > visRect.maxY - edgePad
                ) {
                  continue;
                }
                if (!placed.some((p) => rectsOverlap(p, box)) && !allStationDotBoxes.some((d) => rectsOverlap(d, box))) {
                  placed.push(box);
                  hanLbl.setAttribute(
                    "transform",
                    `translate(${pt[0].toFixed(2)},${pt[1].toFixed(2)}) scale(${(rScale / k).toFixed(4)})`
                  );
                  hanLbl.style.display = "";
                  shown = true;
                  break;
                }
              }
            }
            if (!shown) hanLbl.style.display = "none";
          }
        }
      } else if (gRiverLabels) {
        const hanLbl = gRiverLabels.querySelector(".re-river-name");
        if (hanLbl) hanLbl.style.display = "none";
      }
    }

    if (gLandmarks) {
      gLandmarks.style.display = state.layers.landmarks ? "" : "none";
      const hideLm = (lg) => {
        lg.style.display = "none";
        lg.setAttribute("tabindex", "-1");
        lg.setAttribute("aria-hidden", "true");
        if (document.activeElement === lg) focusedLostToOffscreen = true;
      };
      if (state.layers.landmarks) {
        const lmScale = ((subCssPx + 0.5) * invPx) / 12;
        const lmFs = 12 * lmScale;
        gLandmarks.querySelectorAll(".re-lm-group").forEach((lg) => {
          const lmSido = lg.getAttribute("data-sido") || "서울";
          if ((lmSido === "서울" && !showSeoul) || (lmSido !== "서울" && !showGg)) {
            hideLm(lg);
            return;
          }
          const kind = lg.getAttribute("data-kind");
          const cx = Number(lg.getAttribute("data-x"));
          const cy = Number(lg.getAttribute("data-y"));
          const show = kind === "job" ? k >= 1.1 : k >= 2.0;
          if (!show) {
            hideLm(lg);
            return;
          }
          const [sx, sy] = toScreenPt(cx, cy);
          const lbl = lg.querySelector(".re-lm-label");
          const lw = Math.max(24, estimateTextW(lbl ? lbl.textContent : "", lmFs) * 1.16 + 4.5 * lmScale + 10);
          const halfW = Math.max(lw / 2, 8.8 * lmScale + 2);
          const topY = sy - 13 * lmScale - lmFs * 0.98 - 2.6 * lmScale - 2;
          const botY = sy + 8.8 * lmScale + 2;
          const box = { x: sx - halfW, y: topY, w: halfW * 2, h: botY - topY };
          const edgePad = 4 * invPx;
          // P2-02 (Round 6): 랜드마크 마커·라벨 전체 잉크 박스가 visRect 내부에 완전히 들어올 때만 표시(가장자리 잘림 0건)!
          if (
            box.x < visRect.minX + edgePad ||
            box.x + box.w > visRect.maxX - edgePad ||
            box.y < visRect.minY + edgePad ||
            box.y + box.h > visRect.maxY - edgePad
          ) {
            hideLm(lg);
            return;
          }
          if (placed.some((p) => rectsOverlap(p, box)) || allStationDotBoxes.some((d) => rectsOverlap(d, box))) {
            hideLm(lg);
            return;
          }
          placed.push(box);
          lg.style.display = "";
          lg.setAttribute("tabindex", "0");
          lg.removeAttribute("aria-hidden");
          lg.setAttribute("transform", `translate(${cx.toFixed(2)},${cy.toFixed(2)}) scale(${(lmScale / k).toFixed(4)})`);
        });
      } else {
        gLandmarks.querySelectorAll(".re-lm-group").forEach(hideLm);
      }
    }

    if (gBridges) {
      gBridges.style.display = state.layers.bridges ? "" : "none";
      if (state.layers.bridges) {
        const brScale = (subCssPx * invPx) / 12;
        const brFs = 12 * brScale;
        const dotR = 3.9 * brScale;
        const bridgeNodes = Array.from(gBridges.querySelectorAll("[data-tier]"));
        const bridgeDots = [];
        bridgeNodes.forEach((b) => {
          const brSido = b.getAttribute("data-sido") || "서울";
          if ((brSido === "서울" && !showSeoul) || (brSido !== "서울" && !showGg)) return;
          const tier = Number(b.getAttribute("data-tier") || 2);
          if (!(tier === 1 ? k >= 1.7 : k >= 2.6)) return;
          const [sx, sy] = toScreenPt(Number(b.getAttribute("data-bx") || 0), Number(b.getAttribute("data-by") || 0));
          if (sx < visRect.minX - 20 || sx > visRect.maxX + 20 || sy < visRect.minY - 20 || sy > visRect.maxY + 20) return;
          bridgeDots.push({ el: b, box: { x: sx - dotR, y: sy - dotR, w: dotR * 2, h: dotR * 2 } });
        });
        bridgeNodes.forEach((b, brIdx) => {
          const brSido = b.getAttribute("data-sido") || "서울";
          if ((brSido === "서울" && !showSeoul) || (brSido !== "서울" && !showGg)) {
            b.style.display = "none";
            return;
          }
          const tier = Number(b.getAttribute("data-tier") || 2);
          const bx = Number(b.getAttribute("data-bx") || 0);
          const by = Number(b.getAttribute("data-by") || 0);
          const show = tier === 1 ? k >= 1.7 : k >= 2.6;
          if (!show) {
            b.style.display = "none";
            return;
          }
          const [sx, sy] = toScreenPt(bx, by);
          if (sx < visRect.minX - 20 || sx > visRect.maxX + 20 || sy < visRect.minY - 20 || sy > visRect.maxY + 20) {
            b.style.display = "none";
            return;
          }
          const txt = b.querySelector("text");
          const bw = estimateTextW(txt ? txt.textContent : "", brFs) * 1.12 + 16;
          const bh = brFs * 1.28 + 8;
          // P1-04: 대교 라벨이 자체 점·인접 대교 점·지하철 역 점(예: 미사대교↔덕소역) 모두 회피!
          const topSlot = { tx: 0, ty: -10, anchor: "middle", box: { x: sx - bw / 2, y: sy - 10 * brScale - brFs * 1.0 - 3, w: bw, h: bh } };
          const botSlot = { tx: 0, ty: 18, anchor: "middle", box: { x: sx - bw / 2, y: sy + 18 * brScale - brFs * 1.0 - 3, w: bw, h: bh } };
          const rightSlot = { tx: 10, ty: 4, anchor: "start", box: { x: sx + 8 * brScale, y: sy + 4 * brScale - brFs * 1.0 - 3, w: bw, h: bh } };
          const leftSlot = { tx: -10, ty: 4, anchor: "end", box: { x: sx - bw - 8 * brScale, y: sy + 4 * brScale - brFs * 1.0 - 3, w: bw, h: bh } };
          const slots = brIdx % 2 === 0 ? [topSlot, botSlot, rightSlot, leftSlot] : [botSlot, topSlot, leftSlot, rightSlot];
          let chosen = null;
          for (let si = 0; si < slots.length; si++) {
            const box = slots[si].box;
            if (box.x < visRect.minX || box.x + box.w > visRect.maxX || box.y < visRect.minY || box.y + box.h > visRect.maxY) continue;
            if (
              !placed.some((p) => rectsOverlap(p, box)) &&
              !bridgeDots.some((d) => rectsOverlap(d.box, box)) &&
              !allStationDotBoxes.some((d) => rectsOverlap(d, box))
            ) {
              chosen = slots[si];
              break;
            }
          }
          if (!chosen) {
            b.style.display = "none";
            return;
          }
          placed.push(chosen.box);
          placed.push({ x: sx - dotR, y: sy - dotR, w: dotR * 2, h: dotR * 2 });
          b.style.display = "";
          b.setAttribute("transform", `translate(${bx.toFixed(2)},${by.toFixed(2)}) scale(${(brScale / k).toFixed(4)})`);
          if (txt) {
            txt.setAttribute("x", String(chosen.tx));
            txt.setAttribute("y", String(chosen.ty));
            txt.setAttribute("text-anchor", chosen.anchor);
          }
        });
      }
    }

    if (gHighways) {
      gHighways.style.display = state.layers.highways ? "" : "none";
      if (gHwLabels) gHwLabels.style.display = state.layers.highways ? "" : "none";
      if (state.layers.highways) {
        gHighways.querySelectorAll("[data-hw-id]").forEach((el) => {
          const hid = el.getAttribute("data-hw-id");
          el.style.display = state.activeHighways.has(hid) ? "" : "none";
        });
        gHighways.querySelectorAll("path.re-hw-casing").forEach((p) => {
          p.setAttribute("stroke-width", Math.min(5.0, 3.5 + k * 0.22).toFixed(2));
        });
        gHighways.querySelectorAll("path.re-hw-line").forEach((p) => {
          p.setAttribute("stroke-width", Math.min(2.6, 1.7 + k * 0.14).toFixed(2));
        });
        if (gHwLabels) {
          const hwScale = ((subCssPx + 0.2) * invPx) / 12;
          const hwFsScreen = 12 * hwScale;
          gHwLabels.querySelectorAll("text[data-hw-id]").forEach((t) => {
            const hid = t.getAttribute("data-hw-id");
            const hSido = t.getAttribute("data-sido") || "서울";
            if (!state.activeHighways.has(hid) || k < 1.65 || (hSido === "서울" && !showSeoul) || (hSido !== "서울" && !showGg)) {
              t.style.display = "none";
              return;
            }
            const hx = Number(t.getAttribute("data-hx") || 0);
            const hy = Number(t.getAttribute("data-hy") || 0);
            const [sx, sy] = toScreenPt(hx, hy);
            const hwW = estimateTextW(t.textContent, hwFsScreen) * 1.08 + 14;
            if (sx - hwW / 2 < visRect.minX + 4 || sx + hwW / 2 > visRect.maxX - 4 || sy - hwFsScreen < visRect.minY + 4 || sy > visRect.maxY - 4) {
              t.style.display = "none";
              return;
            }
            const box = { x: sx - hwW / 2, y: sy - hwFsScreen * 1.0 - 3, w: hwW, h: hwFsScreen * 1.28 + 8 };
            if (placed.some((p) => rectsOverlap(p, box)) || allStationDotBoxes.some((d) => rectsOverlap(d, box))) {
              t.style.display = "none";
              return;
            }
            placed.push(box);
            t.style.display = "";
            t.setAttribute("transform", `translate(${hx.toFixed(2)},${hy.toFixed(2)}) scale(${(hwScale / k).toFixed(4)})`);
          });
        }
      }
    }

    if (gSubway && state.layers.subway && gSubMarks) {
      const stScale = (subCssPx * invPx) / 12;
      const stFsScreen = 12 * stScale;
      const allStLabels = Array.from(gSubMarks.querySelectorAll("text.re-station-label"));
      allStLabels.forEach((t) => {
        const lid = t.parentNode && t.parentNode.getAttribute("data-line-id");
        const tSido = t.getAttribute("data-sido") || "서울";
        const stKey = (t.textContent || "").trim();
        // 이미 최우선 배치된 검색 선택 역 첫 노드는 유지, 중복 노선은 숨김
        if (selStName && stKey === selStName) {
          if (t.classList.contains("is-selected") && t.style.display !== "none") return;
          t.classList.remove("is-selected");
          t.style.display = "none";
          return;
        }
        t.classList.remove("is-selected");
        if ((lid && !state.activeLines.has(lid)) || (tSido === "서울" && !showSeoul) || (tSido !== "서울" && !showGg) || placedStationNames.has(stKey)) {
          t.style.display = "none";
          return;
        }
        const isMajor = t.getAttribute("data-major") === "1";
        if (!((isMajor && k >= 1.9) || k >= 3.0)) {
          t.style.display = "none";
          return;
        }
        const tx = Number(t.getAttribute("data-sx") || 0);
        const ty = Number(t.getAttribute("data-sy") || 0);
        const [sx, sy] = toScreenPt(tx, ty);
        if (sx < visRect.minX - 24 || sx > visRect.maxX + 24 || sy < visRect.minY - 24 || sy > visRect.maxY + 24) {
          t.style.display = "none";
          return;
        }
        const sw = estimateTextW(t.textContent, stFsScreen) * 1.12 + 16;
        const sh = stFsScreen * 1.28 + 8;
        const slots = [
          { ox: 10, oy: 4, anchor: "start", box: { x: sx + 8 * stScale, y: sy + 4 * stScale - stFsScreen * 1.0 - 3, w: sw, h: sh } },
          { ox: -10, oy: 4, anchor: "end", box: { x: sx - sw - 8 * stScale, y: sy + 4 * stScale - stFsScreen * 1.0 - 3, w: sw, h: sh } },
          { ox: 0, oy: -11, anchor: "middle", box: { x: sx - sw / 2, y: sy - 11 * stScale - stFsScreen * 1.0 - 3, w: sw, h: sh } },
          { ox: 0, oy: 19, anchor: "middle", box: { x: sx - sw / 2, y: sy + 19 * stScale - stFsScreen * 1.0 - 3, w: sw, h: sh } },
        ];
        let chosen = null;
        for (let si = 0; si < slots.length; si++) {
          const box = slots[si].box;
          if (box.x < visRect.minX || box.x + box.w > visRect.maxX || box.y < visRect.minY || box.y + box.h > visRect.maxY) continue;
          if (!placed.some((p) => rectsOverlap(p, box)) && !allStationDotBoxes.some((d) => rectsOverlap(d, box)) && !bridgeDotBoxesForSel.some((d) => rectsOverlap(d, box))) {
            chosen = slots[si];
            break;
          }
        }
        if (!chosen) {
          t.style.display = "none";
          return;
        }
        placed.push(chosen.box);
        placedStationNames.add(stKey);
        t.style.display = "";
        t.setAttribute("x", String(chosen.ox));
        t.setAttribute("y", String(chosen.oy));
        t.setAttribute("text-anchor", chosen.anchor);
        t.setAttribute("transform", `translate(${tx.toFixed(2)},${ty.toFixed(2)}) scale(${(stScale / k).toFixed(4)})`);
      });
    }
    // P1-A: 현재 포커스된 지역/랜드마크가 팬·줌으로 화면 밖으로 이동하면 즉시 가시 지도 컨테이너로 포커스 이전!
    if (focusedLostToOffscreen && mapStageNode && typeof mapStageNode.focus === "function") {
      try { mapStageNode.focus({ preventScroll: true }); } catch (_) { try { mapStageNode.focus(); } catch (__) {} }
      if (typeof state.hideActiveTooltip === "function") {
        state.hideActiveTooltip();
      } else {
        const tipEl = document.getElementById("re-map-tooltip");
        if (tipEl) tipEl.hidden = true;
      }
    }
    // P1-02 (Round 6): 리사이즈·글꼴 확대·팬·줌 직후 활성 툴팁 재측정·재클램핑(스테이지 외부 이탈 0건)!
    if (typeof state.syncActiveTooltip === "function") {
      state.syncActiveTooltip();
    }
  }

  function syncScopeButtonsUi() {
    const scope = state.layers.seoul && state.layers.gg ? "both" : state.layers.seoul ? "seoul" : state.layers.gg ? "gg" : "none";
    state.scope = scope;
    document.querySelectorAll("[data-re-scope]").forEach((btn) => {
      const act = btn.getAttribute("data-re-scope") === scope;
      btn.classList.toggle("active", act);
      btn.setAttribute("aria-pressed", act ? "true" : "false");
    });
    document.querySelectorAll('[data-re-layer="seoul"], [data-re-layer="gg"]').forEach((btn) => {
      const key = btn.getAttribute("data-re-layer");
      const on = Boolean(state.layers[key]);
      btn.classList.toggle("active", on);
      btn.setAttribute("aria-pressed", on ? "true" : "false");
    });
  }

  function syncHighwayButtonsUi() {
    const hwBar = document.getElementById("re-highway-bar");
    const geoSrc = activeGeoForRead();
    if (!hwBar || !geoSrc) return;
    const allIds = (geoSrc.highways === undefined ? [] : copyStrictArray(geoSrc.highways)).map((h) => h.id);
    const allBtn = hwBar.querySelector("[data-hw-all]");
    if (allBtn) {
      const hasItems = allIds.length > 0;
      const allActive = hasItems && allIds.every((id) => state.activeHighways.has(id));
      allBtn.disabled = !hasItems;
      if (!hasItems) allBtn.setAttribute("aria-disabled", "true");
      else if (typeof allBtn.removeAttribute === "function") allBtn.removeAttribute("aria-disabled");
      allBtn.classList.toggle("active", allActive);
      allBtn.removeAttribute("aria-pressed");
      allBtn.textContent = allActive ? "전체 끄기" : "전체 켜기";
    }
    hwBar.querySelectorAll("[data-hw-chip]").forEach((b) => {
      const hid = b.getAttribute("data-hw-chip");
      const on = state.activeHighways.has(hid);
      b.classList.toggle("active", on);
      b.setAttribute("aria-pressed", on ? "true" : "false");
    });
  }

  function syncSubwayButtonsUi() {
    const subBar = document.getElementById("re-subway-bar");
    const geoSrc = activeGeoForRead();
    if (!subBar || !geoSrc) return;
    const allIds = (geoSrc.subway_lines === undefined ? [] : copyStrictArray(geoSrc.subway_lines)).map((l) => l.id);
    const allBtn = subBar.querySelector("[data-sub-all]");
    if (allBtn) {
      const hasItems = allIds.length > 0;
      const allActive = hasItems && allIds.every((id) => state.activeLines.has(id));
      allBtn.disabled = !hasItems;
      if (!hasItems) allBtn.setAttribute("aria-disabled", "true");
      else if (typeof allBtn.removeAttribute === "function") allBtn.removeAttribute("aria-disabled");
      allBtn.classList.toggle("active", allActive);
      allBtn.removeAttribute("aria-pressed");
      allBtn.textContent = allActive ? "전체 끄기" : "전체 켜기";
    }
    subBar.querySelectorAll("[data-sub-line]").forEach((b) => {
      const lid = b.getAttribute("data-sub-line");
      const on = state.activeLines.has(lid);
      b.classList.toggle("active", on);
      b.setAttribute("aria-pressed", on ? "true" : "false");
    });
  }

  function rebuildRegulationLayer() {
    const geoSrc = activeGeoForRead();
    if (!gRegulation || !geoSrc || !state.proj) return;
    gRegulation.innerHTML = "";
    if (!state.regionsReady) return;
    const regLen = readStrictArrayLen(geoSrc.regions);
    if (regLen <= 0) return;
    // R17-P2-03: 마운트된 지오가 현재 확인된 색인(67개 kb_code)과 불일치하는 대체 지도 상태에서는 규제 윤곽선 투영 원천 차단!
    for (let i = 0; i < regLen; i++) {
      const r = geoSrc.regions[i];
      if (!r || !state.regionsByCode[r.kb_code]) return;
    }
    for (let i = 0; i < regLen; i++) {
      const r = geoSrc.regions[i];
      const regData = r && state.regionsByCode[r.kb_code];
      if (regData && (regData.reg_status === "regulated" || regData.reg_status === "partial")) {
        gRegulation.appendChild(
          svgEl("path", {
            d: polyToD(r.polys, state.proj),
            class: "re-reg-outline" + (regData.reg_status === "partial" ? " re-reg-outline--partial" : ""),
            "data-sido": r.sido,
          })
        );
      }
    }
  }

  function regionSummaryDesc(r, regData) {
    const nm = (regData && regData.name) || (r && r.name) || "";
    if (!regData) return `${nm} 지역 시세 및 동·단지 요약`;
    const hasW = regData.wow_sale_pct != null && Number.isFinite(Number(regData.wow_sale_pct));
    const w = hasW ? Number(regData.wow_sale_pct) : null;
    const wTxt = hasW ? `${w > 0 ? "+" : ""}${w.toFixed(2)}%` : "변동 없음";
    const rTag = regData.reg_status === "regulated" ? "규제" : regData.reg_status === "partial" ? "일부규제" : "비규제";
    return `${regData.zone || ""} ${rTag}, 84㎡ 추정 ${Number(regData.sale_eok).toFixed(1)}억, 전세 ${Number(regData.jeonse_eok).toFixed(1)}억(${Number(regData.jeonse_ratio).toFixed(0)}%), KB 주간 ${wTxt}, 대표 동 ${regData.dong_count}곳·단지 ${regData.complex_count}곳`;
  }

  function syncSelectedRing() {
    if (!ringSelected) return;
    const kb = state.selectedKb;
    const p = kb && gRegions ? gRegions.querySelector(`path[data-kb="${kb}"]`) : null;
    if (p && p.style.display !== "none") {
      ringSelected.setAttribute("d", p.getAttribute("d") || "");
      ringSelected.style.display = "";
    } else {
      ringSelected.setAttribute("d", "");
      ringSelected.style.display = "none";
    }
  }

  function repaintChoropleth() {
    if (!gRegions) return;
    gRegions.querySelectorAll("path[data-kb]").forEach((p) => {
      const kb = p.getAttribute("data-kb");
      const reg = state.regionsByCode[kb];
      p.setAttribute("fill", colorForRegion(reg));
      p.classList.toggle("selected", kb === state.selectedKb);
      const descEl = p.querySelector(`#re-reg-desc-${kb}`) || document.getElementById(`re-reg-desc-${kb}`);
      if (descEl) {
        // R16-P2-03: 색인 실패·비어있음 시 구 규제/시세/변동률 접근성 설명을 중립 요약으로 즉시 초기화!
        const geoR = reg ? null : safeFindGeoRegion(kb);
        descEl.textContent = regionSummaryDesc(geoR, reg);
      }
    });
    syncSelectedRing();
    if (typeof state.syncActiveTooltip === "function") state.syncActiveTooltip();
    if (gLabels) {
      gLabels.querySelectorAll("[data-kb]").forEach((g) => {
        const kb = g.getAttribute("data-kb");
        const t2 = g.querySelector(".re-label-val");
        if (t2) t2.textContent = labelValueText(state.regionsByCode[kb]);
      });
    }
    const leg = document.getElementById("re-map-legend");
    if (leg) leg.innerHTML = legendHtml();
    // P2-01: 모드 전환으로 수치 문자열 폭이 달라진 직후 라벨 충돌 배치 즉시 재계산!
    if (gLabels) updateProgressiveDetails();
  }

  // R10-P1-01 + R12-P2-01 + R13-P1-01/P2-01/P2-02 + R14-P2-03: 최악 O(n log n) 보장 2-패스 직교 AVL Shamos-Hoey 평면 스위프!
  // (1) 1-기반 리프 높이 AVL 트리 h(n) ≤ ⌊1.4405 log2(n+2) - 0.328⌋(n≥1), (2) 수직 전이 클러스터 2차 비교 원천 차단,
  // (3) 수평우세(|dx|≥|dy|) X-스위프 + 수직우세(|dy|>|dx|) Y-스위프 쌍대성 + 권선 불변 상대좌표 distPtSeg로 수치 안정성 보장!
  function ringHasProperSelfCrossing(ring) {
    const rawLen = readStrictArrayLen(ring);
    const n = rawLen >= 4 ? rawLen - 1 : 0;
    if (n < 3) return true;
    const touchEps = 1e-11;
    const segs = new Array(n);
    for (let i = 0; i < n; i++) {
      const a = ring[i], b = ring[i + 1];
      const vx = b[0] - a[0], vy = b[1] - a[1];
      const len = Math.hypot(vx, vy);
      if (len <= 1e-12) return true;
      segs[i] = {
        idx: i,
        ax: a[0],
        ay: a[1],
        bx: b[0],
        by: b[1],
        vx,
        vy,
        len,
        minX: a[0] < b[0] ? a[0] : b[0],
        maxX: a[0] > b[0] ? a[0] : b[0],
        minY: a[1] < b[1] ? a[1] : b[1],
        maxY: a[1] > b[1] ? a[1] : b[1],
      };
    }
    // 1) 인접 변 180° 역방향 중첩(접힘 스파이크·왕복 중첩) 차단 (전진 일직선 분할 dot > 0 은 허용)
    for (let i = 0; i < n; i++) {
      const s1 = segs[i], s2 = segs[(i + 1) % n];
      const cross = Math.abs(s1.vx * s2.vy - s1.vy * s2.vx);
      const dot = s1.vx * s2.vx + s1.vy * s2.vy;
      if (cross <= 1e-12 * s1.len * s2.len && dot <= 0) return true;
    }
    // R14-P2-03 + R15-P2-02: 권선 불변 상대좌표 거리 + 임계(±1%) 근접 시 IEEE-754 정확 BigInt 제곱거리 적응형 판정(360,000건 오차 0건)!
    const _f64Buf = typeof Float64Array === "function" && typeof BigUint64Array === "function" && typeof BigInt === "function"
      ? new Float64Array(1)
      : null;
    const _u64Buf = _f64Buf ? new BigUint64Array(_f64Buf.buffer) : null;
    const exactF64Parts = (x) => {
      if (x === 0) return [BigInt(0), 0];
      _f64Buf[0] = x;
      const bits = _u64Buf[0];
      const sign = (bits >> BigInt(63)) ? BigInt(-1) : BigInt(1);
      const exp = Number((bits >> BigInt(52)) & BigInt(0x7ff));
      const frac = bits & ((BigInt(1) << BigInt(52)) - BigInt(1));
      const mant = exp === 0 ? frac : ((BigInt(1) << BigInt(52)) | frac);
      const e = exp === 0 ? -1074 : exp - 1075;
      return [sign * mant, e];
    };
    const exactDistPtSegLe = (px, py, ux, uy, vx, vy, eps) => {
      const p0 = exactF64Parts(px), p1 = exactF64Parts(py);
      const u0 = exactF64Parts(ux), u1 = exactF64Parts(uy);
      const v0 = exactF64Parts(vx), v1 = exactF64Parts(vy);
      const ep = exactF64Parts(eps);
      let minE = p0[1];
      if (p1[1] < minE) minE = p1[1];
      if (u0[1] < minE) minE = u0[1];
      if (u1[1] < minE) minE = u1[1];
      if (v0[1] < minE) minE = v0[1];
      if (v1[1] < minE) minE = v1[1];
      if (ep[1] < minE) minE = ep[1];
      const PX = p0[0] << BigInt(p0[1] - minE), PY = p1[0] << BigInt(p1[1] - minE);
      const UX = u0[0] << BigInt(u0[1] - minE), UY = u1[0] << BigInt(u1[1] - minE);
      const VX = v0[0] << BigInt(v0[1] - minE), VY = v1[0] << BigInt(v1[1] - minE);
      const EPS = ep[0] << BigInt(ep[1] - minE);
      const dx = VX - UX, dy = VY - UY;
      const rx = PX - UX, ry = PY - UY;
      const dd = dx * dx + dy * dy;
      const eps2 = EPS * EPS;
      if (dd === BigInt(0)) return rx * rx + ry * ry <= eps2;
      const dot = rx * dx + ry * dy;
      if (dot <= BigInt(0)) return rx * rx + ry * ry <= eps2;
      if (dot >= dd) {
        const qx = PX - VX, qy = PY - VY;
        return qx * qx + qy * qy <= eps2;
      }
      const cross = rx * dy - ry * dx;
      return cross * cross <= eps2 * dd;
    };
    const distPtSegLe = (px, py, ax, ay, bx, by, eps) => {
      const swap = ax > bx || (ax === bx && ay > by);
      const ux = swap ? bx : ax, uy = swap ? by : ay;
      const vx = swap ? ax : bx, vy = swap ? ay : by;
      const dx = vx - ux, dy = vy - uy;
      const rx = px - ux, ry = py - uy;
      const dd = dx * dx + dy * dy;
      let d;
      if (dd <= 1e-24) d = Math.hypot(rx, ry);
      else {
        const dot = rx * dx + ry * dy;
        if (dot <= 0) d = Math.hypot(rx, ry);
        else if (dot >= dd) d = Math.hypot(px - vx, py - vy);
        else d = Math.abs(rx * dy - ry * dx) / Math.sqrt(dd);
      }
      if (d < eps * 0.99) return true;
      if (d > eps * 1.01) return false;
      if (_u64Buf) return exactDistPtSegLe(px, py, ux, uy, vx, vy, eps);
      return d <= eps;
    };
    const orient = (ax, ay, bx, by, cx, cy) => (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
    const bboxPad = touchEps * 1.01;
    const segsTouchOrCross = (s1, s2) => {
      if (
        s2.minX > s1.maxX + bboxPad ||
        s1.minX > s2.maxX + bboxPad ||
        s2.minY > s1.maxY + bboxPad ||
        s1.minY > s2.maxY + bboxPad
      ) {
        return false;
      }
      const o1 = orient(s1.ax, s1.ay, s1.bx, s1.by, s2.ax, s2.ay);
      const o2 = orient(s1.ax, s1.ay, s1.bx, s1.by, s2.bx, s2.by);
      const o3 = orient(s2.ax, s2.ay, s2.bx, s2.by, s1.ax, s1.ay);
      const o4 = orient(s2.ax, s2.ay, s2.bx, s2.by, s1.bx, s1.by);
      if (((o1 > 0 && o2 < 0) || (o1 < 0 && o2 > 0)) && ((o3 > 0 && o4 < 0) || (o3 < 0 && o4 > 0))) return true;
      if (distPtSegLe(s2.ax, s2.ay, s1.ax, s1.ay, s1.bx, s1.by, touchEps)) return true;
      if (distPtSegLe(s2.bx, s2.by, s1.ax, s1.ay, s1.bx, s1.by, touchEps)) return true;
      if (distPtSegLe(s1.ax, s1.ay, s2.ax, s2.ay, s2.bx, s2.by, touchEps)) return true;
      if (distPtSegLe(s1.bx, s1.by, s2.ax, s2.ay, s2.bx, s2.by, touchEps)) return true;
      return false;
    };
    if (n <= 24) {
      for (let i = 0; i < n; i++) {
        for (let j = i + 2; j < n; j++) {
          if (i === 0 && j === n - 1) continue;
          if (segsTouchOrCross(segs[i], segs[j])) return true;
        }
      }
      return false;
    }
    const isAdj = (i, j) => {
      const diff = Math.abs(i - j);
      return diff <= 1 || diff === n - 1;
    };

    const makeAvl = (cmpFn) => {
      let root = null;
      const h = (nd) => (nd ? nd.h : 0);
      const upd = (nd) => {
        const lh = h(nd.left), rh = h(nd.right);
        nd.h = (lh > rh ? lh : rh) + 1;
      };
      const bf = (nd) => h(nd.left) - h(nd.right);
      const rotL = (x) => {
        const y = x.right;
        x.right = y.left;
        if (y.left) y.left.parent = x;
        y.parent = x.parent;
        if (!x.parent) root = y;
        else if (x === x.parent.left) x.parent.left = y;
        else x.parent.right = y;
        y.left = x;
        x.parent = y;
        upd(x);
        upd(y);
        return y;
      };
      const rotR = (y) => {
        const x = y.left;
        y.left = x.right;
        if (x.right) x.right.parent = y;
        x.parent = y.parent;
        if (!y.parent) root = x;
        else if (y === y.parent.left) y.parent.left = x;
        else y.parent.right = x;
        x.right = y;
        y.parent = x;
        upd(y);
        upd(x);
        return x;
      };
      const rebalance = (nd) => {
        let cur = nd;
        while (cur) {
          upd(cur);
          const b = bf(cur);
          if (b > 1) {
            if (bf(cur.left) < 0) rotL(cur.left);
            cur = rotR(cur);
          } else if (b < -1) {
            if (bf(cur.right) > 0) rotR(cur.right);
            cur = rotL(cur);
          }
          cur = cur.parent;
        }
      };
      const prevNode = (u) => {
        if (!u) return null;
        if (u.left) {
          let c = u.left;
          while (c.right) c = c.right;
          return c;
        }
        let c = u, p = u.parent;
        while (p && c === p.left) { c = p; p = p.parent; }
        return p;
      };
      const nextNode = (u) => {
        if (!u) return null;
        if (u.right) {
          let c = u.right;
          while (c.left) c = c.left;
          return c;
        }
        let c = u, p = u.parent;
        while (p && c === p.right) { c = p; p = p.parent; }
        return p;
      };
      const insert = (val) => {
        const nd = { val, h: 1, left: null, right: null, parent: null };
        if (!root) {
          root = nd;
          return nd;
        }
        let cur = root, par = null, goL = false;
        while (cur) {
          par = cur;
          if (cmpFn(val, cur.val) < 0) { cur = cur.left; goL = true; }
          else { cur = cur.right; goL = false; }
        }
        nd.parent = par;
        if (goL) par.left = nd;
        else par.right = nd;
        rebalance(par);
        return nd;
      };
      const remove = (nd) => {
        if (!nd) return;
        if (nd.left && nd.right) {
          let s = nd.right;
          while (s.left) s = s.left;
          const sPar = s.parent, sRight = s.right;
          const ndPar = nd.parent, ndLeft = nd.left, ndRight = nd.right;
          const sIsDirectRight = sPar === nd;
          s.parent = ndPar;
          if (!ndPar) root = s;
          else if (nd === ndPar.left) ndPar.left = s;
          else ndPar.right = s;
          s.left = ndLeft;
          ndLeft.parent = s;
          let rebStart;
          if (sIsDirectRight) {
            s.right = sRight;
            if (sRight) sRight.parent = s;
            rebStart = s;
          } else {
            s.right = ndRight;
            ndRight.parent = s;
            sPar.left = sRight;
            if (sRight) sRight.parent = sPar;
            rebStart = sPar;
          }
          nd.left = nd.right = nd.parent = null;
          rebalance(rebStart);
          return;
        }
        const child = nd.left || nd.right;
        const par = nd.parent;
        if (child) child.parent = par;
        if (!par) root = child;
        else if (nd === par.left) par.left = child;
        else par.right = child;
        nd.left = nd.right = nd.parent = null;
        if (par) rebalance(par);
      };
      const lowerBound = (predGe) => {
        let cur = root, ans = null;
        while (cur) {
          if (predGe(cur.val)) { ans = cur; cur = cur.left; }
          else cur = cur.right;
        }
        return ans;
      };
      return { insert, remove, prevNode, nextNode, lowerBound };
    };

    const runDirectionalPass = (swap) => {
      const dirSegs = new Array(n);
      const events = [];
      for (let i = 0; i < n; i++) {
        const s = segs[i];
        const ax = swap ? s.ay : s.ax;
        const ay = swap ? s.ax : s.ay;
        const bx = swap ? s.by : s.bx;
        const by = swap ? s.bx : s.by;
        const rev = ax > bx || (ax === bx && ay > by);
        const lx = rev ? bx : ax;
        const ly = rev ? by : ay;
        const rx = rev ? ax : bx;
        const ry = rev ? ay : by;
        const dx = rx - lx;
        const dy = ry - ly;
        const isMajor = swap ? dx > Math.abs(dy) : dx >= Math.abs(dy);
        const ds = {
          idx: i,
          orig: s,
          lx,
          ly,
          rx,
          ry,
          dx,
          slope: dx > 0 ? dy / dx : 0,
          minY: ly < ry ? ly : ry,
          maxY: ly > ry ? ly : ry,
          isMajor,
        };
        dirSegs[i] = ds;
        if (!swap) {
          if (dx > 0) {
            events.push({ x: lx, type: 0, y: ly, idx: i });
            events.push({ x: rx, type: 4, y: ry, idx: i });
          } else {
            events.push({ x: lx, type: 2, y: ds.minY, idx: i });
          }
        }
        if (isMajor && dx > 0) {
          events.push({ x: lx - bboxPad, type: -1, y: ly, idx: i });
          events.push({ x: rx + bboxPad, type: 5, y: ry, idx: i });
        }
        events.push({ x: ax, type: 1, y: ay, idx: i });
      }
      events.sort((a, b) => (a.x - b.x) || (a.type - b.type) || (a.y - b.y) || (a.idx - b.idx));

      let sweepX = -1e18;
      const yAt = (ds, x) => {
        const cx = x <= ds.lx ? ds.lx : (x >= ds.rx ? ds.rx : x);
        return ds.ly + (ds.ry - ds.ly) * ((cx - ds.lx) / ds.dx);
      };
      const cmpSeg = (a, b) => {
        const ya = yAt(a, sweepX);
        const yb = yAt(b, sweepX);
        if (Math.abs(ya - yb) > 1e-13) return ya < yb ? -1 : 1;
        if (a.slope !== b.slope) return a.slope < b.slope ? -1 : 1;
        return a.idx - b.idx;
      };

      const crossTree = !swap ? makeAvl(cmpSeg) : null;
      const crossNodes = !swap ? new Array(n) : null;
      const majorTree = makeAvl(cmpSeg);
      const majorNodes = new Array(n);

      const checkNeighbors = (tree, ds, pStart, nStart) => {
        let p = pStart;
        for (let st = 0; st < 3 && p; st++) {
          if (!isAdj(ds.idx, p.val.idx)) {
            if (segsTouchOrCross(ds.orig, p.val.orig)) return true;
            break;
          }
          p = tree.prevNode(p);
        }
        let nx = nStart;
        for (let st = 0; st < 3 && nx; st++) {
          if (!isAdj(ds.idx, nx.val.idx)) {
            if (segsTouchOrCross(ds.orig, nx.val.orig)) return true;
            break;
          }
          nx = tree.nextNode(nx);
        }
        return false;
      };

      for (let ei = 0; ei < events.length; ei++) {
        const ev = events[ei];
        sweepX = ev.x;
        if (ev.type === -1) {
          const ds = dirSegs[ev.idx];
          const nd = majorTree.insert(ds);
          majorNodes[ev.idx] = nd;
          if (checkNeighbors(majorTree, ds, majorTree.prevNode(nd), majorTree.nextNode(nd))) return true;
        } else if (ev.type === 0) {
          const ds = dirSegs[ev.idx];
          const nd = crossTree.insert(ds);
          crossNodes[ev.idx] = nd;
          if (checkNeighbors(crossTree, ds, crossTree.prevNode(nd), crossTree.nextNode(nd))) return true;
        } else if (ev.type === 1) {
          const py = ev.y;
          const band = 2.1 * touchEps;
          const ePrev = (ev.idx - 1 + n) % n;
          const eCurr = ev.idx;
          let cur = majorTree.lowerBound((ds) => yAt(ds, sweepX) >= py - band);
          if (cur) {
            const bef = majorTree.prevNode(cur);
            if (bef) {
              const bi = bef.val.idx;
              if (bi !== ePrev && bi !== eCurr) {
                if (!isAdj(eCurr, bi) && segsTouchOrCross(segs[eCurr], bef.val.orig)) return true;
                if (!isAdj(ePrev, bi) && segsTouchOrCross(segs[ePrev], bef.val.orig)) return true;
              }
            }
          }
          while (cur) {
            const bi = cur.val.idx;
            const yc = yAt(cur.val, sweepX);
            if (bi !== ePrev && bi !== eCurr) {
              if (!isAdj(eCurr, bi) && segsTouchOrCross(segs[eCurr], cur.val.orig)) return true;
              if (!isAdj(ePrev, bi) && segsTouchOrCross(segs[ePrev], cur.val.orig)) return true;
            }
            if (yc > py + band) break;
            cur = majorTree.nextNode(cur);
          }
        } else if (ev.type === 2) {
          const ds = dirSegs[ev.idx];
          let cur = crossTree.lowerBound((s) => yAt(s, sweepX) >= ds.minY - bboxPad);
          if (cur) {
            const bef = crossTree.prevNode(cur);
            if (bef && !isAdj(ds.idx, bef.val.idx) && segsTouchOrCross(ds.orig, bef.val.orig)) return true;
          }
          while (cur) {
            if (!isAdj(ds.idx, cur.val.idx) && segsTouchOrCross(ds.orig, cur.val.orig)) return true;
            if (yAt(cur.val, sweepX) > ds.maxY + bboxPad) break;
            cur = crossTree.nextNode(cur);
          }
        } else if (ev.type === 4) {
          const nd = crossNodes[ev.idx];
          if (!nd) continue;
          const p = crossTree.prevNode(nd);
          const nx = crossTree.nextNode(nd);
          crossTree.remove(nd);
          crossNodes[ev.idx] = null;
          if (p && nx) {
            if (checkNeighbors(crossTree, p.val, crossTree.prevNode(p), nx)) return true;
            if (checkNeighbors(crossTree, nx.val, p, crossTree.nextNode(nx))) return true;
          }
        } else {
          const nd = majorNodes[ev.idx];
          if (!nd) continue;
          const p = majorTree.prevNode(nd);
          const nx = majorTree.nextNode(nd);
          majorTree.remove(nd);
          majorNodes[ev.idx] = null;
          if (p && nx) {
            if (checkNeighbors(majorTree, p.val, majorTree.prevNode(p), nx)) return true;
            if (checkNeighbors(majorTree, nx.val, p, majorTree.nextNode(nx))) return true;
          }
        }
      }
      return false;
    };

    return runDirectionalPass(false) || runDirectionalPass(true);
  }

  // R8-P1-01 + R9-P1-01 + R10-P1-01 + R11-P2-02: 정확 경계 하우스도르프 동등성 판정 (단순 폐곡선 ∂A ↔ ∂B 쌍방향 캡슐 피복 + 면적·BBox 일치)!
  // 양자화·단순화 오차 없이 임의 밀도 일직선 분할(원시/5자리 반올림), 동시제거 함정, 회전/역권선, 반올림 경계 이동, 다중 링 순서 변조 모두 완전 차단!
  const GEOM_EQ_EPS = 1.5e-5;

  function buildBoundarySegs(ring) {
    const ringLen = readStrictArrayLen(ring);
    if (ringLen < 4) return null;
    const raw = [];
    for (let i = 0; i < ringLen - 1; i++) {
      const p = ring[i];
      if (!raw.length || Math.hypot(p[0] - raw[raw.length - 1][0], p[1] - raw[raw.length - 1][1]) > 1e-12) {
        raw.push([p[0], p[1]]);
      }
    }
    while (raw.length > 1 && Math.hypot(raw[0][0] - raw[raw.length - 1][0], raw[0][1] - raw[raw.length - 1][1]) <= 1e-12) {
      raw.pop();
    }
    const m = raw.length;
    if (m < 3) return null;
    // R11-P2-02: 순환 이중 연결 리스트 + 인접 작업큐로 엄격 O(m) 최악 선형 시간(방문 <= 3m) 정확 전진-일직선 정점 축약!
    const prevIdx = new Int32Array(m);
    const nextIdx = new Int32Array(m);
    const alive = new Int32Array(m);
    const inQ = new Int32Array(m);
    const queue = new Array(m);
    for (let i = 0; i < m; i++) {
      prevIdx[i] = (i - 1 + m) % m;
      nextIdx[i] = (i + 1) % m;
      alive[i] = 1;
      inQ[i] = 1;
      queue[i] = i;
    }
    let aliveCount = m;
    let qHead = 0;
    while (qHead < queue.length && aliveCount > 3) {
      const idx = queue[qHead++];
      inQ[idx] = 0;
      if (!alive[idx]) continue;
      const pi = prevIdx[idx];
      const ni = nextIdx[idx];
      if (pi === ni) break;
      const prev = raw[pi];
      const cur = raw[idx];
      const next = raw[ni];
      const vx = next[0] - prev[0];
      const vy = next[1] - prev[1];
      const lv = Math.hypot(vx, vy);
      const perp = lv <= 1e-12 ? 0 : Math.abs((cur[0] - prev[0]) * vy - (cur[1] - prev[1]) * vx) / lv;
      const dot = (cur[0] - prev[0]) * (next[0] - cur[0]) + (cur[1] - prev[1]) * (next[1] - cur[1]);
      if (perp <= 1e-12 && dot >= -1e-15) {
        alive[idx] = 0;
        aliveCount--;
        nextIdx[pi] = ni;
        prevIdx[ni] = pi;
        if (!inQ[pi]) {
          inQ[pi] = 1;
          queue.push(pi);
        }
        if (!inQ[ni]) {
          inQ[ni] = 1;
          queue.push(ni);
        }
      }
    }
    if (aliveCount < 3) return null;
    let start = -1;
    for (let i = 0; i < m; i++) {
      if (alive[i]) {
        start = i;
        break;
      }
    }
    if (start < 0) return null;
    const pts = [];
    let curI = start;
    do {
      pts.push(raw[curI]);
      curI = nextIdx[curI];
    } while (curI !== start && pts.length <= aliveCount);
    if (pts.length < 3) return null;
    let minX = 1e9, minY = 1e9, maxX = -1e9, maxY = -1e9, area2 = 0, perim = 0;
    const segs = [];
    for (let i = 0; i < pts.length; i++) {
      const a = pts[i];
      const b = pts[(i + 1) % pts.length];
      area2 += a[0] * b[1] - b[0] * a[1];
      if (a[0] < minX) minX = a[0];
      if (a[0] > maxX) maxX = a[0];
      if (a[1] < minY) minY = a[1];
      if (a[1] > maxY) maxY = a[1];
      const vx = b[0] - a[0];
      const vy = b[1] - a[1];
      const len = Math.hypot(vx, vy);
      if (len <= 1e-12) continue;
      perim += len;
      segs.push({
        ax: a[0],
        ay: a[1],
        bx: b[0],
        by: b[1],
        ux: vx / len,
        uy: vy / len,
        len,
        minX: Math.min(a[0], b[0]),
        maxX: Math.max(a[0], b[0]),
        minY: Math.min(a[1], b[1]),
        maxY: Math.max(a[1], b[1]),
      });
    }
    return segs.length >= 3 ? { segs, bbox: [minX, minY, maxX, maxY], area: Math.abs(area2) * 0.5, perim } : null;
  }

  function segCapsuleInterval(e, f, eps) {
    const dx = e.bx - e.ax;
    const dy = e.by - e.ay;
    const dd = dx * dx + dy * dy;
    const eps2 = eps * eps;
    let lo = 2;
    let hi = -1;
    const addInterval = (a, b) => {
      const ca = Math.max(0, a);
      const cb = Math.min(1, b);
      if (ca <= cb + 1e-12) {
        if (ca < lo) lo = ca;
        if (cb > hi) hi = cb;
      }
    };
    const addDisk = (cx, cy) => {
      const ox = e.ax - cx;
      const oy = e.ay - cy;
      const B = ox * dx + oy * dy;
      const C = ox * ox + oy * oy - eps2;
      const disc = B * B - dd * C;
      if (disc < 0) return;
      const sd = Math.sqrt(Math.max(0, disc));
      addInterval((-B - sd) / dd, (-B + sd) / dd);
    };
    addDisk(f.ax, f.ay);
    addDisk(f.bx, f.by);
    const clipLinear = (a0, a1, minV, maxV, tLo, tHi) => {
      if (Math.abs(a1) <= 1e-15) {
        return a0 >= minV - 1e-15 && a0 <= maxV + 1e-15 ? [tLo, tHi] : null;
      }
      let r0 = (minV - a0) / a1;
      let r1 = (maxV - a0) / a1;
      if (r0 > r1) {
        const tmp = r0;
        r0 = r1;
        r1 = tmp;
      }
      const nl = Math.max(tLo, r0);
      const nh = Math.min(tHi, r1);
      return nl <= nh + 1e-12 ? [nl, nh] : null;
    };
    const rx = e.ax - f.ax;
    const ry = e.ay - f.ay;
    const u0 = rx * f.ux + ry * f.uy;
    const u1 = dx * f.ux + dy * f.uy;
    const rect1 = clipLinear(u0, u1, 0, f.len, 0, 1);
    if (rect1) {
      const n0 = -rx * f.uy + ry * f.ux;
      const n1 = -dx * f.uy + dy * f.ux;
      const rect2 = clipLinear(n0, n1, -eps, eps, rect1[0], rect1[1]);
      if (rect2) addInterval(rect2[0], rect2[1]);
    }
    return lo <= hi ? [lo, hi] : null;
  }

  function boundaryCoveredBy(a, b, eps) {
    for (let i = 0; i < a.segs.length; i++) {
      const e = a.segs[i];
      const intervals = [];
      for (let j = 0; j < b.segs.length; j++) {
        const f = b.segs[j];
        if (f.maxX < e.minX - eps || f.minX > e.maxX + eps || f.maxY < e.minY - eps || f.minY > e.maxY + eps) continue;
        const iv = segCapsuleInterval(e, f, eps);
        if (iv) intervals.push(iv);
      }
      if (!intervals.length) return false;
      intervals.sort((x, y) => x[0] - y[0]);
      if (intervals[0][0] > 1e-9) return false;
      let reach = intervals[0][1];
      for (let k = 1; k < intervals.length; k++) {
        if (intervals[k][0] > reach + 1e-9) return false;
        if (intervals[k][1] > reach) reach = intervals[k][1];
        if (reach >= 1 - 1e-9) break;
      }
      if (reach < 1 - 1e-9) return false;
    }
    return true;
  }

  function ringsGeometricallyEquivalent(ra, rb, eps) {
    if (!ra || !rb) return false;
    if (
      Math.abs(ra.bbox[0] - rb.bbox[0]) > eps ||
      Math.abs(ra.bbox[1] - rb.bbox[1]) > eps ||
      Math.abs(ra.bbox[2] - rb.bbox[2]) > eps ||
      Math.abs(ra.bbox[3] - rb.bbox[3]) > eps
    ) {
      return false;
    }
    if (Math.abs(ra.area - rb.area) > Math.max(ra.perim, rb.perim) * eps + Math.PI * eps * eps) {
      return false;
    }
    return boundaryCoveredBy(ra, rb, eps) && boundaryCoveredBy(rb, ra, eps);
  }

  // R11-P1-02: 완전 이분 매칭(Kuhn 증가 경로)으로 다중 링 순서에 완전히 무관한 일대일 기하 동등성 판정!
  function regionsGeometricallyEquivalent(ra, rb) {
    const n = ra.rings.length;
    if (n !== rb.rings.length) return false;
    const eps = GEOM_EQ_EPS;
    if (
      Math.abs(ra.bbox[0] - rb.bbox[0]) > eps ||
      Math.abs(ra.bbox[1] - rb.bbox[1]) > eps ||
      Math.abs(ra.bbox[2] - rb.bbox[2]) > eps ||
      Math.abs(ra.bbox[3] - rb.bbox[3]) > eps
    ) {
      return false;
    }
    if (n === 1) return ringsGeometricallyEquivalent(ra.rings[0], rb.rings[0], eps);
    const adj = new Array(n);
    for (let i = 0; i < n; i++) {
      const row = [];
      for (let j = 0; j < n; j++) {
        if (ringsGeometricallyEquivalent(ra.rings[i], rb.rings[j], eps)) row.push(j);
      }
      if (!row.length) return false;
      adj[i] = row;
    }
    const matchR = new Int32Array(n).fill(-1);
    const tryMatch = (u, seen) => {
      const row = adj[u];
      for (let k = 0; k < row.length; k++) {
        const v = row[k];
        if (seen[v]) continue;
        seen[v] = 1;
        if (matchR[v] < 0 || tryMatch(matchR[v], seen)) {
          matchR[v] = u;
          return true;
        }
      }
      return false;
    };
    for (let u = 0; u < n; u++) {
      if (!tryMatch(u, new Int32Array(n))) return false;
    }
    return true;
  }

  function setGeoControlsDisabled(disabled) {
    const flag = Boolean(disabled);
    const sel = "#re-zoom-in, #re-zoom-out, #re-zoom-home, #re-pan-left, #re-pan-right, #re-pan-up, #re-pan-down, [data-re-scope], [data-re-layer], [data-re-preset], [data-re-mode], #re-highway-bar button, #re-subway-bar button";
    document.querySelectorAll(sel).forEach((el) => {
      if (!flag && (el.hasAttribute("data-hw-all") || el.hasAttribute("data-sub-all"))) return;
      el.disabled = flag;
      if (flag) el.setAttribute("aria-disabled", "true");
      else if (typeof el.removeAttribute === "function") el.removeAttribute("aria-disabled");
    });
    if (!flag) {
      syncHighwayButtonsUi();
      syncSubwayButtonsUi();
    }
  }

  function teardownMountedMap(clearGeo) {
    const mapSvg = document.getElementById("re-map-svg");
    const hwBar = document.getElementById("re-highway-bar");
    const subBar = document.getElementById("re-subway-bar");
    // R17-P2-07: 해제 직전 지도/교통 칩 내부 포커스 여부를 감지해 외부 컨트롤(검색창 등)은 보존하고 제거된 지도 포커스만 재시도 버튼으로 안전 이관!
    const aeBefore = typeof document !== "undefined" ? document.activeElement : null;
    const hadRemovedMapFocus = Boolean(
      aeBefore &&
      (
        (mapSvg && (aeBefore === mapSvg || (typeof mapSvg.contains === "function" && mapSvg.contains(aeBefore)))) ||
        (hwBar && (aeBefore === hwBar || (typeof hwBar.contains === "function" && hwBar.contains(aeBefore)))) ||
        (subBar && (aeBefore === subBar || (typeof subBar.contains === "function" && subBar.contains(aeBefore))))
      )
    );
    if (typeof state.mapCleanup === "function") {
      try { state.mapCleanup(); } catch (_) {}
      state.mapCleanup = null;
    }
    if (mapSvg) mapSvg.innerHTML = "";
    gViewport = gWash = gRegions = gActiveRings = gFocusRings = ringSelected = ringHover = ringFocusHalo = ringFocus = seoulOuterCasing = gRegulation = gRivers = gRiverHalos = gRiverCores = gRiverLabels = gHighways = gHwCasings = gHwCores = gHwLabels = gSubway = gSubCasings = gSubCores = gSubMarks = gBridges = gLandmarks = gLabels = landClipPath = null;
    if (hwBar) hwBar.innerHTML = "";
    if (subBar) subBar.innerHTML = "";
    if (clearGeo) {
      const hadGeoBeforeClear = Boolean(state.geo);
      state.geo = null;
      state.geoSnapshot = null;
      state.geoSnapshotSource = null;
      state.geoPromise = null;
      state.proj = null;
      state.regionSvgGeom = {};
      clearValidatedGeoEntries();
      // R20-P2-04 + R22-P2-05: 이중 폴트·삭제 불가 캐시 등 모든 지오 해제 경로에서 예외 격리 축출 및 열린 드로어 즉시 무효화를 보장!
      if (hadGeoBeforeClear) {
        try { evictInvalidDongCaches(); } catch (_) {}
        if (typeof state.onGeoInstalled === "function") {
          try { state.onGeoInstalled(); } catch (_) {}
        }
      }
    } else {
      state.geoSnapshot = null;
      state.geoSnapshotSource = null;
    }
    return hadRemovedMapFocus;
  }

  // R12-P2-01 + R13-P1-02 + R14-P1-01/P2-01 + R15-P2-01 + R16-P2-03/P2-04: 전필드·배열길이 원시정수 엄격 검증 + 이중 해시 체크섬(예외·강제변환 0건)!
  function readStrictArrayLen(arr, exactLen) {
    if (!Array.isArray(arr)) return -1;
    const len = arr.length;
    if (typeof len !== "number" || !Number.isSafeInteger(len) || len < 0) return -1;
    if (exactLen !== undefined && len !== exactLen) return -1;
    return len;
  }
  function copyStrictArray(arr, exactLen) {
    const len = readStrictArrayLen(arr, exactLen);
    if (len < 0) throw new Error("INVALID_GEO_ARRAY_LENGTH");
    const out = new Array(len);
    for (let i = 0; i < len; i++) out[i] = arr[i];
    return out;
  }
  function activeGeoForRead() {
    if (state.geoSnapshot && state.geoSnapshotSource === state.geo) return state.geoSnapshot;
    return state.geo;
  }
  // R16-P2-04 + R18-P2-02/P2-03: 단일 패스 스칼라 1회 캡처·원시정수 길이 검증·중첩 메타 무손실 순수 네이티브 스냅샷 생성!
  function snapshotGeoForRender(d) {
    if (!d || typeof d !== "object" || Array.isArray(d)) throw new Error("INVALID_GEO_SNAPSHOT");
    const copyPt = (pt) => {
      const n = readStrictArrayLen(pt);
      if (n < 2) throw new Error("INVALID_GEO_POINT");
      const x = pt[0];
      const y = pt[1];
      if (typeof x !== "number" || !Number.isFinite(x) || typeof y !== "number" || !Number.isFinite(y)) {
        throw new Error("INVALID_GEO_POINT");
      }
      return [x, y];
    };
    const copyPts = (arr, minLen) => {
      const n = readStrictArrayLen(arr);
      if (n < minLen) throw new Error("INVALID_GEO_PTS");
      const out = new Array(n);
      for (let i = 0; i < n; i++) out[i] = copyPt(arr[i]);
      return out;
    };
    const copyNumArr = (arr, exactLen) => {
      const n = readStrictArrayLen(arr, exactLen);
      if (n !== exactLen) throw new Error("INVALID_GEO_NUM_ARR");
      const out = new Array(n);
      for (let i = 0; i < n; i++) {
        const v = arr[i];
        if (typeof v !== "number" || !Number.isFinite(v)) throw new Error("INVALID_GEO_NUM");
        out[i] = v;
      }
      return out;
    };
    const cloneMetaVal = (v, depth, seen) => {
      if (v == null || typeof v === "string" || typeof v === "number" || typeof v === "boolean") return v;
      if (depth >= 32) return undefined;
      if (typeof v !== "object") return undefined;
      if (seen.has(v)) throw new Error("INVALID_GEO_META_CYCLE");
      seen.add(v);
      try {
        if (Array.isArray(v)) {
          const ln = readStrictArrayLen(v);
          if (ln < 0) throw new Error("INVALID_GEO_META_ARR");
          const arr = new Array(ln);
          for (let i = 0; i < ln; i++) arr[i] = cloneMetaVal(v[i], depth + 1, seen);
          return arr;
        }
        const obj = {};
        Object.keys(v).forEach((k) => {
          const cv = cloneMetaVal(v[k], depth + 1, seen);
          if (cv !== undefined) obj[k] = cv;
        });
        return obj;
      } finally {
        seen.delete(v);
      }
    };
    const m = d.meta;
    if (!m || typeof m !== "object" || Array.isArray(m)) throw new Error("INVALID_GEO_META");
    const metaSeen = new Set();
    const cleanMeta = {};
    Object.keys(m).forEach((mk) => {
      if (mk === "bounds_all" || mk === "bounds_seoul" || mk === "dong_manifest") return;
      const cv = cloneMetaVal(m[mk], 0, metaSeen);
      if (cv !== undefined) cleanMeta[mk] = cv;
    });
    cleanMeta.bounds_all = copyNumArr(m.bounds_all, 4);
    cleanMeta.bounds_seoul = copyNumArr(m.bounds_seoul, 4);
    const rawDm = m.dong_manifest;
    if (rawDm !== undefined) {
      if (!rawDm || typeof rawDm !== "object" || Array.isArray(rawDm)) {
        throw new Error("INVALID_GEO_DONG_MANIFEST");
      }
      const dmClean = {};
      Object.keys(rawDm).forEach((dk) => {
        const entry = rawDm[dk];
        if (entry && typeof entry === "object" && !Array.isArray(entry)) {
          dmClean[dk] = cloneMetaVal(entry, 0, metaSeen);
        }
      });
      cleanMeta.dong_manifest = dmClean;
    }
    const rawRegions = d.regions;
    const regLen = readStrictArrayLen(rawRegions, 67);
    if (regLen !== 67) throw new Error("INVALID_GEO_REGIONS");
    const cleanRegions = new Array(67);
    for (let i = 0; i < 67; i++) {
      const r = rawRegions[i];
      if (!r || typeof r !== "object" || Array.isArray(r)) throw new Error("INVALID_GEO_REGION");
      const rKb = r.kb_code;
      const rName = r.name;
      const rSido = r.sido;
      if (typeof rKb !== "string" || typeof rName !== "string" || typeof rSido !== "string") throw new Error("INVALID_GEO_REGION_STR");
      const rKostat = r.kostat_code;
      const rShort = r.short;
      const rZone = r.zone;
      const rPolys = r.polys;
      const pLen = readStrictArrayLen(rPolys);
      if (pLen <= 0) throw new Error("INVALID_GEO_POLYS");
      const cleanPolys = new Array(pLen);
      for (let pi = 0; pi < pLen; pi++) cleanPolys[pi] = copyPts(rPolys[pi], 4);
      cleanRegions[i] = {
        kb_code: rKb,
        kostat_code: rKostat,
        name: rName,
        short: rShort,
        zone: rZone,
        sido: rSido,
        bbox: copyNumArr(r.bbox, 4),
        centroid: copyNumArr(r.centroid, 2),
        polys: cleanPolys,
      };
    }
    const snap = { meta: cleanMeta, regions: cleanRegions };
    const rawRivers = d.rivers;
    if (rawRivers !== undefined) {
      const rvLen = readStrictArrayLen(rawRivers);
      if (rvLen < 0) throw new Error("INVALID_GEO_RIVERS");
      snap.rivers = new Array(rvLen);
      for (let i = 0; i < rvLen; i++) {
        const rv = rawRivers[i];
        if (!rv || typeof rv !== "object") throw new Error("INVALID_GEO_RIVER");
        snap.rivers[i] = { id: rv.id, kind: rv.kind, name: rv.name, coords: copyPts(rv.coords, 2) };
      }
    }
    const rawSeams = d.clip_seams;
    if (rawSeams !== undefined) {
      const csLen = readStrictArrayLen(rawSeams);
      if (csLen < 0) throw new Error("INVALID_GEO_SEAMS");
      snap.clip_seams = new Array(csLen);
      for (let i = 0; i < csLen; i++) {
        const cs = rawSeams[i];
        if (!cs || typeof cs !== "object" || Array.isArray(cs)) throw new Error("INVALID_GEO_SEAM");
        snap.clip_seams[i] = { river: cs.river, sidos: copyStrictArray(cs.sidos), poly: copyPts(cs.poly, 4) };
      }
    }
    const rawBridges = d.bridges;
    if (rawBridges !== undefined) {
      const brLen = readStrictArrayLen(rawBridges);
      if (brLen < 0) throw new Error("INVALID_GEO_BRIDGES");
      snap.bridges = new Array(brLen);
      for (let i = 0; i < brLen; i++) {
        const br = rawBridges[i];
        if (!br || typeof br !== "object") throw new Error("INVALID_GEO_BRIDGE");
        const bLon = br.lon;
        const bLat = br.lat;
        if (typeof bLon !== "number" || !Number.isFinite(bLon) || typeof bLat !== "number" || !Number.isFinite(bLat)) {
          throw new Error("INVALID_GEO_BRIDGE_PT");
        }
        snap.bridges[i] = { id: br.id, name: br.name, lon: bLon, lat: bLat, connect: br.connect, tier: br.tier };
      }
    }
    const rawHighways = d.highways;
    if (rawHighways !== undefined) {
      const hwLen = readStrictArrayLen(rawHighways);
      if (hwLen < 0) throw new Error("INVALID_GEO_HIGHWAYS");
      snap.highways = new Array(hwLen);
      for (let i = 0; i < hwLen; i++) {
        const hw = rawHighways[i];
        if (!hw || typeof hw !== "object") throw new Error("INVALID_GEO_HIGHWAY");
        snap.highways[i] = { id: hw.id, name: hw.name, short: hw.short, color: hw.color, coords: copyPts(hw.coords, 2) };
      }
    }
    const rawSubway = d.subway_lines;
    if (rawSubway !== undefined) {
      const slLen = readStrictArrayLen(rawSubway);
      if (slLen < 0) throw new Error("INVALID_GEO_SUBWAY");
      snap.subway_lines = new Array(slLen);
      for (let i = 0; i < slLen; i++) {
        const sl = rawSubway[i];
        if (!sl || typeof sl !== "object") throw new Error("INVALID_GEO_SUBWAY_LINE");
        const rawSts = sl.stations;
        const stLen = readStrictArrayLen(rawSts);
        if (stLen < 2) throw new Error("INVALID_GEO_STATIONS");
        const cleanSts = new Array(stLen);
        for (let si = 0; si < stLen; si++) {
          const st = rawSts[si];
          if (readStrictArrayLen(st) < 3) throw new Error("INVALID_GEO_STATION");
          const sNm = st[0];
          const sLon = st[1];
          const sLat = st[2];
          if (typeof sNm !== "string" || typeof sLon !== "number" || !Number.isFinite(sLon) || typeof sLat !== "number" || !Number.isFinite(sLat)) {
            throw new Error("INVALID_GEO_STATION_VAL");
          }
          cleanSts[si] = [sNm, sLon, sLat];
        }
        snap.subway_lines[i] = { id: sl.id, name: sl.name, color: sl.color, stations: cleanSts };
      }
    }
    const rawLandmarks = d.landmarks;
    if (rawLandmarks !== undefined) {
      const lmLen = readStrictArrayLen(rawLandmarks);
      if (lmLen < 0) throw new Error("INVALID_GEO_LANDMARKS");
      snap.landmarks = new Array(lmLen);
      for (let i = 0; i < lmLen; i++) {
        const lm = rawLandmarks[i];
        if (!lm || typeof lm !== "object" || Array.isArray(lm)) throw new Error("INVALID_GEO_LANDMARK");
        const lLon = lm.lon;
        const lLat = lm.lat;
        if (typeof lLon !== "number" || !Number.isFinite(lLon) || typeof lLat !== "number" || !Number.isFinite(lLat)) {
          throw new Error("INVALID_GEO_LANDMARK_PT");
        }
        snap.landmarks[i] = { id: lm.id, kb: lm.kb, name: lm.name, kind: lm.kind, icon: lm.icon, lon: lLon, lat: lLat, desc: lm.desc };
      }
    }
    return snap;
  }
  function safeFindGeoRegion(kbCode) {
    const geoSrc = activeGeoForRead();
    if (!kbCode || !geoSrc) return null;
    const len = readStrictArrayLen(geoSrc.regions);
    if (len <= 0) return null;
    for (let i = 0; i < len; i++) {
      const r = geoSrc.regions[i];
      if (r && r.kb_code === kbCode) return r;
    }
    return null;
  }
  function validateRegionsItems(items, knownLen) {
    const len = knownLen !== undefined ? knownLen : readStrictArrayLen(items, 67);
    if (len !== 67) return null;
    const kbSet = new Set();
    let seoulCnt = 0;
    let ggCnt = 0;
    for (let i = 0; i < len; i++) {
      const r = items[i];
      if (!r || typeof r !== "object" || Array.isArray(r)) return null;
      if (typeof r.kb_code !== "string" || !/^(11|41)\d{8}$/.test(r.kb_code)) return null;
      if (kbSet.has(r.kb_code)) return null;
      kbSet.add(r.kb_code);
      if (r.kb_code.startsWith("11")) {
        if (r.sido !== undefined && r.sido !== "서울") return null;
        seoulCnt += 1;
      } else {
        if (r.sido !== undefined && r.sido !== "경기") return null;
        ggCnt += 1;
      }
    }
    if (seoulCnt !== 25 || ggCnt !== 42) return null;
    return kbSet;
  }
  function checkRegionsListAgainstGeoKbs(geoKbSet) {
    const len = readStrictArrayLen(state.regionsList);
    if (len < 0) return false;
    if (len === 0) return !state.regionsReady;
    const idxKbSet = validateRegionsItems(state.regionsList, len);
    if (!idxKbSet) return false;
    for (const kb of idxKbSet) {
      if (!geoKbSet.has(kb)) return false;
    }
    return true;
  }
  let validatedGeoEntries = [];
  function clearValidatedGeoEntries() {
    validatedGeoEntries = [];
  }
  function computeGeoFingerprint(d) {
    try {
      if (!d || typeof d !== "object" || Array.isArray(d)) return "";
      let h1 = 0x811c9dc5;
      let h2 = 0x9e3779b9;
      const mixStr = (str) => {
        for (let i = 0; i < str.length; i++) {
          const c = str.charCodeAt(i);
          h1 = Math.imul(h1 ^ c, 0x01000193) >>> 0;
          h2 = Math.imul(h2 ^ ((c + i + 1) & 0xffff), 0x85ebca6b) >>> 0;
        }
        h1 = Math.imul(h1 ^ 0x1f, 0x01000193) >>> 0;
        h2 = Math.imul(h2 ^ 0x7f, 0x85ebca6b) >>> 0;
      };
      const mixNum = (v) => {
        if (typeof v !== "number" || !Number.isFinite(v)) return false;
        mixStr("N:" + String(v));
        return true;
      };
      const mixStrVal = (v) => {
        if (typeof v !== "string") return false;
        mixStr("S:" + v);
        return true;
      };
      const mixOptPrim = (v) => {
        if (v === undefined) { mixStr("U"); return true; }
        if (v === null) { mixStr("L"); return true; }
        if (typeof v === "string") { mixStr("S:" + v); return true; }
        if (typeof v === "number") {
          if (!Number.isFinite(v)) return false;
          mixStr("N:" + String(v));
          return true;
        }
        if (typeof v === "boolean") { mixStr(v ? "BT" : "BF"); return true; }
        return false;
      };
      const readLen = readStrictArrayLen;
      const mixPts = (arr) => {
        const n = readLen(arr);
        if (n < 0) return false;
        mixStr("PL:" + String(n));
        for (let i = 0; i < n; i++) {
          const p = arr[i];
          if (readLen(p) < 2) return false;
          if (!mixNum(p[0]) || !mixNum(p[1])) return false;
        }
        return true;
      };
      const m = d.meta;
      if (!m || typeof m !== "object" || Array.isArray(m)) return "";
      const ba = m.bounds_all;
      if (readLen(ba, 4) < 0) return "";
      if (!mixNum(ba[0]) || !mixNum(ba[1]) || !mixNum(ba[2]) || !mixNum(ba[3])) return "";
      const bs = m.bounds_seoul;
      if (readLen(bs, 4) < 0) return "";
      if (!mixNum(bs[0]) || !mixNum(bs[1]) || !mixNum(bs[2]) || !mixNum(bs[3])) return "";
      const dm = m.dong_manifest;
      if (dm === undefined) mixStr("DMU");
      else if (dm && typeof dm === "object" && !Array.isArray(dm)) {
        // R18-P2-03: dong_manifest 존재 여부뿐 아니라 모든 항목(count·names_hash·codes_hash·geom_hash) 내용까지 지문에 완전 포함!
        const dks = Object.keys(dm).sort();
        mixStr("DMO:" + String(dks.length));
        for (let di = 0; di < dks.length; di++) {
          const dk = dks[di];
          const ent = dm[dk];
          mixStr("DK:" + dk);
          if (!ent || typeof ent !== "object" || Array.isArray(ent)) return "";
          if (!mixOptPrim(ent.count) || !mixOptPrim(ent.names_hash) || !mixOptPrim(ent.codes_hash) || !mixOptPrim(ent.geom_hash)) return "";
        }
      } else return "";
      const rawRegs = d.regions;
      const regLen = readLen(rawRegs, 67);
      if (regLen < 0) return "";
      mixStr("RL:" + String(regLen));
      for (let i = 0; i < regLen; i++) {
        const r = rawRegs[i];
        if (!r || typeof r !== "object" || Array.isArray(r)) return "";
        // R18-P2-03: 렌더러가 사용하는 short·zone·kostat_code 포함 전 필드를 지문에 포함!
        if (!mixStrVal(r.kb_code) || !mixStrVal(r.name) || !mixStrVal(r.sido)) return "";
        if (!mixOptPrim(r.short) || !mixOptPrim(r.zone) || !mixOptPrim(r.kostat_code)) return "";
        const rbb = r.bbox;
        if (readLen(rbb, 4) < 0) return "";
        if (!mixNum(rbb[0]) || !mixNum(rbb[1]) || !mixNum(rbb[2]) || !mixNum(rbb[3])) return "";
        const rcn = r.centroid;
        if (readLen(rcn, 2) < 0) return "";
        if (!mixNum(rcn[0]) || !mixNum(rcn[1])) return "";
        const rps = r.polys;
        const polyLen = readLen(rps);
        if (polyLen <= 0) return "";
        mixStr("RPL:" + String(polyLen));
        for (let ri = 0; ri < polyLen; ri++) {
          if (!mixPts(rps[ri])) return "";
        }
      }
      const rawRvs = d.rivers;
      if (rawRvs !== undefined) {
        const rvLen = readLen(rawRvs);
        if (rvLen < 0) return "";
        mixStr("RVL:" + String(rvLen));
        for (let i = 0; i < rvLen; i++) {
          const rv = rawRvs[i];
          if (!rv || typeof rv !== "object") return "";
          if (!mixStrVal(rv.id) || !mixOptPrim(rv.kind) || !mixOptPrim(rv.name) || !mixPts(rv.coords)) return "";
        }
      } else mixStr("RU");
      const rawCs = d.clip_seams;
      if (rawCs !== undefined) {
        const csLen = readLen(rawCs);
        if (csLen < 0) return "";
        mixStr("CSL:" + String(csLen));
        for (let i = 0; i < csLen; i++) {
          const cs = rawCs[i];
          if (!cs || typeof cs !== "object" || Array.isArray(cs)) return "";
          if (!mixOptPrim(cs.river)) return "";
          const cSidos = cs.sidos;
          const sidosLen = readLen(cSidos);
          if (sidosLen < 0) return "";
          mixStr("CSS:" + String(sidosLen));
          for (let si = 0; si < sidosLen; si++) {
            if (!mixStrVal(cSidos[si])) return "";
          }
          if (!mixPts(cs.poly)) return "";
        }
      } else mixStr("CSU");
      const rawBrs = d.bridges;
      if (rawBrs !== undefined) {
        const brLen = readLen(rawBrs);
        if (brLen < 0) return "";
        mixStr("BRL:" + String(brLen));
        for (let i = 0; i < brLen; i++) {
          const br = rawBrs[i];
          if (!br || typeof br !== "object") return "";
          if (!mixOptPrim(br.id) || !mixStrVal(br.name) || !mixNum(br.lon) || !mixNum(br.lat) || !mixOptPrim(br.connect) || !mixOptPrim(br.tier)) return "";
        }
      } else mixStr("BU");
      const rawHws = d.highways;
      if (rawHws !== undefined) {
        const hwLen = readLen(rawHws);
        if (hwLen < 0) return "";
        mixStr("HWL:" + String(hwLen));
        for (let i = 0; i < hwLen; i++) {
          const hw = rawHws[i];
          if (!hw || typeof hw !== "object") return "";
          if (!mixStrVal(hw.id) || !mixStrVal(hw.name) || !mixStrVal(hw.short) || !mixStrVal(hw.color)) return "";
          if (!mixPts(hw.coords)) return "";
        }
      } else mixStr("HWU");
      const rawSls = d.subway_lines;
      if (rawSls !== undefined) {
        const slLen = readLen(rawSls);
        if (slLen < 0) return "";
        mixStr("SLL:" + String(slLen));
        for (let i = 0; i < slLen; i++) {
          const sl = rawSls[i];
          if (!sl || typeof sl !== "object") return "";
          if (!mixStrVal(sl.id) || !mixStrVal(sl.name) || !mixStrVal(sl.color)) return "";
          const sts = sl.stations;
          const stLen = readLen(sts);
          if (stLen < 0) return "";
          mixStr("STL:" + String(stLen));
          for (let si = 0; si < stLen; si++) {
            const st = sts[si];
            if (readLen(st) < 3) return "";
            if (!mixStrVal(st[0]) || !mixNum(st[1]) || !mixNum(st[2])) return "";
          }
        }
      } else mixStr("SU");
      const rawLms = d.landmarks;
      if (rawLms !== undefined) {
        const lmLen = readLen(rawLms);
        if (lmLen < 0) return "";
        mixStr("LML:" + String(lmLen));
        for (let i = 0; i < lmLen; i++) {
          const lm = rawLms[i];
          if (!lm || typeof lm !== "object" || Array.isArray(lm)) return "";
          if (!mixOptPrim(lm.id) || !mixStrVal(lm.kb) || !mixStrVal(lm.name) || !mixOptPrim(lm.kind) || !mixOptPrim(lm.icon) || !mixNum(lm.lon) || !mixNum(lm.lat) || !mixOptPrim(lm.desc)) return "";
        }
      } else mixStr("LU");
      return `${h1.toString(16)}:${h2.toString(16)}`;
    } catch (_) {
      return "";
    }
  }
  function rememberValidatedGeo(d, preSnap) {
    const src = preSnap || d;
    const fp = computeGeoFingerprint(src);
    const regLen = readStrictArrayLen(src && src.regions, 67);
    if (!fp || regLen < 0) return false;
    if (preSnap) {
      const rawFp = computeGeoFingerprint(d);
      if (!rawFp || rawFp !== fp) return false;
    }
    const kbSet = new Set();
    for (let i = 0; i < regLen; i++) {
      if (src.regions[i] && typeof src.regions[i].kb_code === "string") kbSet.add(src.regions[i].kb_code);
    }
    validatedGeoEntries = validatedGeoEntries.filter((e) => e.geo !== d);
    validatedGeoEntries.unshift({ geo: d, fp, kbSet });
    if (validatedGeoEntries.length > 2) validatedGeoEntries.length = 2;
    return true;
  }
  function isActiveGeoValidated(d, expectPrevGeo) {
    try {
      if (!d || typeof d !== "object" || Array.isArray(d)) return false;
      const hit = validatedGeoEntries.find((e) => e.geo === d);
      if (hit) {
        const curFp = computeGeoFingerprint(d);
        if (!curFp || curFp !== hit.fp) {
          // R19-P2-04: 검증 완료된 지오 객체의 지문이 이후 변이(getter 변조 등)되면 구조 재검증으로 폴스루하지 않고 즉시 거부!
          validatedGeoEntries = validatedGeoEntries.filter((e) => e.geo !== d);
          return false;
        }
        if (expectPrevGeo && Array.isArray(expectPrevGeo.regions)) {
          const prevLen = readStrictArrayLen(expectPrevGeo.regions);
          const curLen = readStrictArrayLen(d.regions);
          if (prevLen < 0 || curLen !== prevLen) return false;
          for (let i = 0; i < prevLen; i++) {
            const pk = expectPrevGeo.regions[i] && expectPrevGeo.regions[i].kb_code;
            if (!hit.kbSet.has(pk)) return false;
          }
        }
        if (!checkRegionsListAgainstGeoKbs(hit.kbSet)) return false;
        return true;
      }
      return isValidCapitalGeo(d, expectPrevGeo);
    } catch (_) {
      validatedGeoEntries = validatedGeoEntries.filter((e) => e.geo !== d);
      return false;
    }
  }

  function isValidCapitalGeo(d, expectPrevGeo) {
    if (!d || typeof d !== "object" || Array.isArray(d)) return false;
    const isNum = (v) => typeof v === "number" && Number.isFinite(v);
    const isPt = (pt) => readStrictArrayLen(pt) >= 2 && isNum(pt[0]) && isNum(pt[1]);
    const isKrLon = (x) => isNum(x) && x >= 124 && x <= 132;
    const isKrLat = (y) => isNum(y) && y >= 33 && y <= 40;
    const isKrPt = (pt) => isPt(pt) && isKrLon(pt[0]) && isKrLat(pt[1]);
    const isValidKrBbox = (b) =>
      readStrictArrayLen(b, 4) === 4 &&
      isKrLon(b[0]) &&
      isKrLat(b[1]) &&
      isKrLon(b[2]) &&
      isKrLat(b[3]) &&
      b[2] > b[0] &&
      b[3] > b[1];
    const meta = d.meta;
    if (!meta || typeof meta !== "object" || Array.isArray(meta)) return false;
    const ba = meta.bounds_all;
    const bs = meta.bounds_seoul;
    if (!isValidKrBbox(ba) || !isValidKrBbox(bs)) return false;
    const BBOX_TOL = 0.0005;
    const CENTROID_TOL = 1e-6;
    if (bs[0] < ba[0] - BBOX_TOL || bs[2] > ba[2] + BBOX_TOL || bs[1] < ba[1] - BBOX_TOL || bs[3] > ba[3] + BBOX_TOL) {
      return false;
    }
    if (meta.dong_manifest !== undefined && (!meta.dong_manifest || typeof meta.dong_manifest !== "object" || Array.isArray(meta.dong_manifest))) {
      return false;
    }
    const regLen = readStrictArrayLen(d.regions, 67);
    if (regLen !== 67) return false;
    const seenKb = new Set();
    const seenRegionGeoms = [];
    let seoulCnt = 0;
    let ggCnt = 0;
    for (let i = 0; i < regLen; i++) {
      const r = d.regions[i];
      if (!r || typeof r !== "object" || Array.isArray(r)) return false;
      if (typeof r.kb_code !== "string" || !/^(11|41)\d{8}$/.test(r.kb_code)) return false;
      if (seenKb.has(r.kb_code)) return false;
      seenKb.add(r.kb_code);
      if (typeof r.name !== "string" || !r.name.trim()) return false;
      if (r.kb_code.startsWith("11")) {
        if (r.sido !== "서울") return false;
        seoulCnt += 1;
      } else {
        if (r.sido !== "경기") return false;
        ggCnt += 1;
      }
      if (readStrictArrayLen(r.centroid, 2) !== 2 || !isKrPt(r.centroid)) return false;
      if (!isValidKrBbox(r.bbox)) return false;
      if (
        r.bbox[0] < ba[0] - BBOX_TOL ||
        r.bbox[2] > ba[2] + BBOX_TOL ||
        r.bbox[1] < ba[1] - BBOX_TOL ||
        r.bbox[3] > ba[3] + BBOX_TOL
      ) {
        return false;
      }
      if (
        r.sido === "서울" &&
        (r.bbox[0] < bs[0] - BBOX_TOL ||
          r.bbox[2] > bs[2] + BBOX_TOL ||
          r.bbox[1] < bs[1] - BBOX_TOL ||
          r.bbox[3] > bs[3] + BBOX_TOL)
      ) {
        return false;
      }
      if (
        r.centroid[0] < r.bbox[0] - CENTROID_TOL ||
        r.centroid[0] > r.bbox[2] + CENTROID_TOL ||
        r.centroid[1] < r.bbox[1] - CENTROID_TOL ||
        r.centroid[1] > r.bbox[3] + CENTROID_TOL
      ) {
        return false;
      }
      const polyLen = readStrictArrayLen(r.polys);
      if (polyLen <= 0) return false;
      let pMinLon = 1e9, pMinLat = 1e9, pMaxLon = -1e9, pMaxLat = -1e9;
      const normRings = [];
      for (let ri = 0; ri < polyLen; ri++) {
        const ring = r.polys[ri];
        const ringLen = readStrictArrayLen(ring);
        if (ringLen < 4) return false;
        const ringCopy = new Array(ringLen);
        for (let pi = 0; pi < ringLen; pi++) {
          const pt = ring[pi];
          if (!isKrPt(pt)) return false;
          ringCopy[pi] = [pt[0], pt[1]];
        }
        const x0 = ringCopy[0][0], y0 = ringCopy[0][1];
        if (x0 !== ringCopy[ringLen - 1][0] || y0 !== ringCopy[ringLen - 1][1]) return false;
        let area2 = 0;
        for (let pi = 0; pi < ringLen; pi++) {
          const pt = ringCopy[pi];
          if (pi < ringLen - 1) {
            const nxtEdge = ringCopy[pi + 1];
            if (Math.hypot(pt[0] - nxtEdge[0], pt[1] - nxtEdge[1]) <= 1e-9) return false;
          }
          if (pt[0] < pMinLon) pMinLon = pt[0];
          if (pt[0] > pMaxLon) pMaxLon = pt[0];
          if (pt[1] < pMinLat) pMinLat = pt[1];
          if (pt[1] > pMaxLat) pMaxLat = pt[1];
          const nxt = ringCopy[(pi + 1) % ringLen];
          area2 += (pt[0] - x0) * (nxt[1] - y0) - (nxt[0] - x0) * (pt[1] - y0);
        }
        if (Math.abs(area2) * 0.5 <= 1e-6) return false;
        if (ringHasProperSelfCrossing(ringCopy)) return false;
        const normRing = buildBoundarySegs(ringCopy);
        if (!normRing) return false;
        for (let pi = 0; pi < normRings.length; pi++) {
          if (ringsGeometricallyEquivalent(normRings[pi], normRing, GEOM_EQ_EPS)) return false;
        }
        normRings.push(normRing);
      }
      if (
        Math.abs(r.bbox[0] - pMinLon) > BBOX_TOL ||
        Math.abs(r.bbox[2] - pMaxLon) > BBOX_TOL ||
        Math.abs(r.bbox[1] - pMinLat) > BBOX_TOL ||
        Math.abs(r.bbox[3] - pMaxLat) > BBOX_TOL
      ) {
        return false;
      }
      const curGeom = { bbox: [pMinLon, pMinLat, pMaxLon, pMaxLat], rings: normRings };
      for (let gi = 0; gi < seenRegionGeoms.length; gi++) {
        if (regionsGeometricallyEquivalent(seenRegionGeoms[gi], curGeom)) return false;
      }
      seenRegionGeoms.push(curGeom);
    }
    if (seoulCnt !== 25 || ggCnt !== 42) return false;
    if (expectPrevGeo && Array.isArray(expectPrevGeo.regions)) {
      const prevRegLen = readStrictArrayLen(expectPrevGeo.regions);
      if (prevRegLen !== regLen) return false;
      for (let i = 0; i < prevRegLen; i++) {
        if (!seenKb.has(expectPrevGeo.regions[i].kb_code)) return false;
      }
    }
    if (!checkRegionsListAgainstGeoKbs(seenKb)) return false;
    if (d.rivers !== undefined) {
      const rvLen = readStrictArrayLen(d.rivers);
      if (rvLen < 0) return false;
      const seenRiverIds = new Set();
      for (let i = 0; i < rvLen; i++) {
        const rv = d.rivers[i];
        if (!rv || typeof rv !== "object" || typeof rv.id !== "string" || !rv.id.trim()) return false;
        if (seenRiverIds.has(rv.id)) return false;
        seenRiverIds.add(rv.id);
        const cLen = readStrictArrayLen(rv.coords);
        if (cLen < 2) return false;
        for (let ci = 0; ci < cLen; ci++) {
          if (!isKrPt(rv.coords[ci])) return false;
        }
      }
    }
    if (d.clip_seams !== undefined) {
      const csLen = readStrictArrayLen(d.clip_seams);
      if (csLen < 0) return false;
      for (let i = 0; i < csLen; i++) {
        const cs = d.clip_seams[i];
        if (!cs || typeof cs !== "object" || Array.isArray(cs)) return false;
        const sidosLen = readStrictArrayLen(cs.sidos);
        if (sidosLen <= 0) return false;
        for (let si = 0; si < sidosLen; si++) {
          const s = cs.sidos[si];
          if (s !== "서울" && s !== "경기") return false;
        }
        const cpLen = readStrictArrayLen(cs.poly);
        if (cpLen < 4) return false;
        const seamCopy = new Array(cpLen);
        for (let pi = 0; pi < cpLen; pi++) {
          const pt = cs.poly[pi];
          if (!isKrPt(pt)) return false;
          seamCopy[pi] = [pt[0], pt[1]];
        }
        const x0 = seamCopy[0][0], y0 = seamCopy[0][1];
        if (x0 !== seamCopy[cpLen - 1][0] || y0 !== seamCopy[cpLen - 1][1]) return false;
        let seamArea2 = 0;
        for (let pi = 0; pi < cpLen; pi++) {
          const pt = seamCopy[pi];
          if (pi < cpLen - 1) {
            const nxtEdge = seamCopy[pi + 1];
            if (Math.hypot(pt[0] - nxtEdge[0], pt[1] - nxtEdge[1]) <= 1e-9) return false;
          }
          const nxt = seamCopy[(pi + 1) % cpLen];
          seamArea2 += (pt[0] - x0) * (nxt[1] - y0) - (nxt[0] - x0) * (pt[1] - y0);
        }
        if (Math.abs(seamArea2) * 0.5 <= 1e-8) return false;
        if (ringHasProperSelfCrossing(seamCopy)) return false;
      }
    }
    if (d.bridges !== undefined) {
      const brLen = readStrictArrayLen(d.bridges);
      if (brLen < 0) return false;
      for (let i = 0; i < brLen; i++) {
        const br = d.bridges[i];
        if (!br || typeof br !== "object" || typeof br.name !== "string" || !br.name.trim() || !isKrLon(br.lon) || !isKrLat(br.lat)) return false;
      }
    }
    if (d.highways !== undefined) {
      const hwLen = readStrictArrayLen(d.highways);
      if (hwLen < 0) return false;
      const seenHwIds = new Set();
      for (let i = 0; i < hwLen; i++) {
        const hw = d.highways[i];
        if (
          !hw ||
          typeof hw !== "object" ||
          typeof hw.id !== "string" ||
          !hw.id.trim() ||
          typeof hw.name !== "string" ||
          !hw.name.trim() ||
          typeof hw.short !== "string" ||
          !hw.short.trim() ||
          typeof hw.color !== "string" ||
          !hw.color.trim()
        ) {
          return false;
        }
        if (seenHwIds.has(hw.id)) return false;
        seenHwIds.add(hw.id);
        const cLen = readStrictArrayLen(hw.coords);
        if (cLen < 2) return false;
        for (let ci = 0; ci < cLen; ci++) {
          if (!isKrPt(hw.coords[ci])) return false;
        }
      }
    }
    if (d.subway_lines !== undefined) {
      const slLen = readStrictArrayLen(d.subway_lines);
      if (slLen < 0) return false;
      const seenSubIds = new Set();
      for (let i = 0; i < slLen; i++) {
        const ln = d.subway_lines[i];
        if (
          !ln ||
          typeof ln !== "object" ||
          typeof ln.id !== "string" ||
          !ln.id.trim() ||
          typeof ln.name !== "string" ||
          !ln.name.trim() ||
          typeof ln.color !== "string" ||
          !ln.color.trim()
        ) {
          return false;
        }
        if (seenSubIds.has(ln.id)) return false;
        seenSubIds.add(ln.id);
        const stLen = readStrictArrayLen(ln.stations);
        if (stLen < 2) return false;
        for (let si = 0; si < stLen; si++) {
          const st = ln.stations[si];
          if (readStrictArrayLen(st) < 3 || typeof st[0] !== "string" || !st[0].trim() || !isKrLon(st[1]) || !isKrLat(st[2])) return false;
        }
      }
    }
    if (d.landmarks !== undefined) {
      const lmLen = readStrictArrayLen(d.landmarks);
      if (lmLen < 0) return false;
      for (let i = 0; i < lmLen; i++) {
        const lm = d.landmarks[i];
        if (
          !lm ||
          typeof lm !== "object" ||
          Array.isArray(lm) ||
          typeof lm.name !== "string" ||
          !lm.name.trim() ||
          !isKrLon(lm.lon) ||
          !isKrLat(lm.lat) ||
          typeof lm.kb !== "string" ||
          !seenKb.has(lm.kb)
        ) {
          return false;
        }
      }
    }
    return true;
  }

  function hasAll67DrawablePaths() {
    if (!gRegions) return false;
    const paths = gRegions.querySelectorAll("path.re-region-path");
    if (paths.length !== 67) return false;
    for (let i = 0; i < paths.length; i++) {
      const dAttr = paths[i].getAttribute("d") || "";
      if (!/^M-?\d/.test(dAttr) || /NaN|Infinity|undefined/.test(dAttr)) return false;
    }
    return true;
  }

  function refreshMountedMapAfterGeoUpdate(prevGeo, nextGeo) {
    const mapSvg = document.getElementById("re-map-svg");
    const targetGeo = nextGeo !== undefined ? nextGeo : state.geo;
    // R16-P2-05: 후보 지오 검증이 통과하기 전까지 state.geo를 덮어쓰지 않아 거부 시 이전 정상 지오 완전 보존!
    if (!mapSvg || !gRegions || !isActiveGeoValidated(targetGeo, prevGeo)) return false;
    const savedK = state.k;
    const savedTx = state.tx;
    const savedTy = state.ty;
    const savedHwInit = state.activeHighwaysInitialized;
    const savedHwSet = new Set(state.activeHighways);
    const savedSubSet = new Set(state.activeLines);
    const ae = typeof document !== "undefined" ? document.activeElement : null;
    const hwBarPrev = document.getElementById("re-highway-bar");
    const subBarPrev = document.getElementById("re-subway-bar");
    const savedFocusKb = ae && gRegions.contains && gRegions.contains(ae) && typeof ae.getAttribute === "function"
      ? ae.getAttribute("data-kb")
      : null;
    const savedFocusAria = savedFocusKb && typeof ae.getAttribute === "function"
      ? ae.getAttribute("aria-label")
      : null;
    const savedFocusLm = ae && gLandmarks && gLandmarks.contains && gLandmarks.contains(ae) && typeof ae.getAttribute === "function"
      ? ae.getAttribute("aria-label")
      : null;
    // R18-P2-05: 교체·렌더 예외 시 고속도로/지하철 교통 칩 포커스까지 사전 저장해 성공 시 동등 칩 복원, 실패 시 #re-map-retry-btn 이관!
    const savedFocusHwChip = ae && hwBarPrev && (ae === hwBarPrev || (typeof hwBarPrev.contains === "function" && hwBarPrev.contains(ae))) && typeof ae.getAttribute === "function"
      ? { all: ae.hasAttribute("data-hw-all"), id: ae.getAttribute("data-hw-chip") }
      : null;
    const savedFocusSubChip = ae && subBarPrev && (ae === subBarPrev || (typeof subBarPrev.contains === "function" && subBarPrev.contains(ae))) && typeof ae.getAttribute === "function"
      ? { all: ae.hasAttribute("data-sub-all"), id: ae.getAttribute("data-sub-line") }
      : null;
    const hadMapOrChipFocus = Boolean(
      savedFocusKb ||
      savedFocusLm ||
      savedFocusHwChip ||
      savedFocusSubChip ||
      (ae && mapSvg && (ae === mapSvg || (typeof mapSvg.contains === "function" && mapSvg.contains(ae))))
    );
    const savedTrig = state.lastFocusTrigger;
    const savedTriggerKb = savedTrig && gRegions.contains && gRegions.contains(savedTrig) && typeof savedTrig.getAttribute === "function"
      ? savedTrig.getAttribute("data-kb")
      : null;
    const savedTriggerAria = savedTriggerKb && typeof savedTrig.getAttribute === "function"
      ? savedTrig.getAttribute("aria-label")
      : null;
    const savedTriggerLm = savedTrig && gLandmarks && gLandmarks.contains && gLandmarks.contains(savedTrig) && typeof savedTrig.getAttribute === "function"
      ? savedTrig.getAttribute("aria-label")
      : null;
    const findRegionPathFallback = (kb, aria) => {
      if (!gRegions) return null;
      let el = kb ? gRegions.querySelector(`path[data-kb="${kb}"]`) : null;
      if (!el && aria) {
        el = Array.from(gRegions.querySelectorAll("path.re-region-path")).find((p) => p.getAttribute("aria-label") === aria) || null;
      }
      if (!el && state.selectedKb) {
        el = gRegions.querySelector(`path[data-kb="${state.selectedKb}"]`);
      }
      return el;
    };
    const findChipFallback = (barEl, saved, allAttr, idAttr) => {
      if (!barEl || !saved) return null;
      let el = null;
      if (saved.all) el = barEl.querySelector(`[${allAttr}]`);
      else if (saved.id) {
        el = Array.from(barEl.querySelectorAll(`[${idAttr}]`)).find((b) => b.getAttribute(idAttr) === saved.id) || null;
      }
      if (!el || el.disabled) {
        el = Array.from(barEl.querySelectorAll("button")).find((b) => !b.disabled) || null;
      }
      return el;
    };
    const restoreViewAndFocus = () => {
      if (Number.isFinite(savedK) && savedK > 0) {
        state.k = savedK;
        state.tx = Number.isFinite(savedTx) ? savedTx : state.tx;
        state.ty = Number.isFinite(savedTy) ? savedTy : state.ty;
        applyTransform();
      }
      if (savedTriggerKb && gRegions) {
        const np = findRegionPathFallback(savedTriggerKb, savedTriggerAria);
        if (np) state.lastFocusTrigger = np;
      } else if (savedTriggerLm && gLandmarks) {
        const nl = Array.from(gLandmarks.querySelectorAll(".re-lm-group")).find((el) => el.getAttribute("aria-label") === savedTriggerLm);
        if (nl) state.lastFocusTrigger = nl;
      }
      if (savedFocusKb && gRegions) {
        const fp = findRegionPathFallback(savedFocusKb, savedFocusAria);
        if (fp && fp.getAttribute("tabindex") === "0" && typeof fp.focus === "function") {
          try { fp.focus({ preventScroll: true }); } catch (_) { try { fp.focus(); } catch (__) {} }
        }
      } else if (savedFocusLm && gLandmarks) {
        const fl = Array.from(gLandmarks.querySelectorAll(".re-lm-group")).find((el) => el.getAttribute("aria-label") === savedFocusLm);
        if (fl && fl.getAttribute("tabindex") === "0" && fl.style.display !== "none" && typeof fl.focus === "function") {
          try { fl.focus({ preventScroll: true }); } catch (_) { try { fl.focus(); } catch (__) {} }
        }
      } else if (savedFocusHwChip) {
        const hc = findChipFallback(document.getElementById("re-highway-bar"), savedFocusHwChip, "data-hw-all", "data-hw-chip");
        const layerBtn = document.querySelector('[data-re-layer="highways"]');
        const fallbackMapEl = (layerBtn && !layerBtn.disabled ? layerBtn : null) ||
          (gRegions ? gRegions.querySelector('path.re-region-path[tabindex="0"]') : null) ||
          document.getElementById("re-map-stage");
        const target = (hc && !hc.disabled ? hc : null) || fallbackMapEl;
        if (target && typeof target.focus === "function") {
          try { target.focus({ preventScroll: true }); } catch (_) { try { target.focus(); } catch (__) {} }
        }
      } else if (savedFocusSubChip) {
        const sc = findChipFallback(document.getElementById("re-subway-bar"), savedFocusSubChip, "data-sub-all", "data-sub-line");
        const layerBtn = document.querySelector('[data-re-layer="subway"]');
        const fallbackMapEl = (layerBtn && !layerBtn.disabled ? layerBtn : null) ||
          (gRegions ? gRegions.querySelector('path.re-region-path[tabindex="0"]') : null) ||
          document.getElementById("re-map-stage");
        const target = (sc && !sc.disabled ? sc : null) || fallbackMapEl;
        if (target && typeof target.focus === "function") {
          try { target.focus({ preventScroll: true }); } catch (_) { try { target.focus(); } catch (__) {} }
        }
      }
    };
    state.geo = targetGeo;
    try {
      if (!renderMap(prevGeo) || !hasAll67DrawablePaths()) {
        throw new Error("RENDER_INCOMPLETE");
      }
      renderTransportControlBars();
      restoreViewAndFocus();
      setGeoControlsDisabled(false);
      try {
        if (typeof state.refreshOpenSearchHits === "function") state.refreshOpenSearchHits();
      } catch (_) {}
      return true;
    } catch (_) {
      // R8-P1-02 + R9-P2-02 + R16-P2-04 + R17-P2-05/P2-07: renderMap·스냅샷 무결성·67개 가시 경로·교통칩바·뷰복원 단일 트랜잭션 + 실패 시 포커스 안전 이관!
      const lostOnPrimary = teardownMountedMap(false);
      let rolledBack = false;
      state.activeHighwaysInitialized = savedHwInit;
      state.activeHighways = new Set(savedHwSet);
      state.activeLines = new Set(savedSubSet);
      let prevOk = false;
      try {
        prevOk = isActiveGeoValidated(prevGeo);
      } catch (_) {
        prevOk = false;
      }
      if (prevOk) {
        state.geo = prevGeo;
        try {
          if (!renderMap() || !hasAll67DrawablePaths()) {
            throw new Error("ROLLBACK_RENDER_INCOMPLETE");
          }
          renderTransportControlBars();
          restoreViewAndFocus();
          setGeoControlsDisabled(false);
          try {
            if (typeof state.refreshOpenSearchHits === "function") state.refreshOpenSearchHits();
          } catch (_) {}
          rolledBack = true;
        } catch (__) {
          rolledBack = false;
        }
      }
      if (!rolledBack) {
        state.activeHighwaysInitialized = savedHwInit;
        state.activeHighways = new Set(savedHwSet);
        state.activeLines = new Set(savedSubSet);
        const lostOnFail = teardownMountedMap(true);
        showMapLoadErrorUi(Boolean(hadMapOrChipFocus || lostOnPrimary || lostOnFail));
      }
      return false;
    }
  }

  function cleanupInvalidGeoIfUnsettled() {
    if (isActiveGeoValidated(state.geo) || state.geoPromise) return;
    const mapSvg = document.getElementById("re-map-svg");
    if (mapSvg) {
      const lostFocus = (gRegions || state.geo) ? teardownMountedMap(true) : false;
      showMapLoadErrorUi(lostFocus);
    } else if (state.geo) {
      state.geo = null;
      state.geoSnapshot = null;
      state.geoSnapshotSource = null;
      clearValidatedGeoEntries();
      try { evictInvalidDongCaches(); } catch (_) {}
      if (typeof state.onGeoInstalled === "function") {
        try { state.onGeoInstalled(); } catch (_) {}
      }
    }
  }

  function publishRegionsLoadedIfCurrent(expectedCommittedGen, allowWhileGeoPending) {
    if (!state.regionsCommittedGen) return false;
    if (expectedCommittedGen != null && expectedCommittedGen !== state.regionsCommittedGen) return false;
    const mapSvg = document.getElementById("re-map-svg");
    const waitingOnGeo = Boolean(state.geoPromise && (mapSvg || state.geo) && !isActiveGeoValidated(state.geo));
    if (waitingOnGeo && !allowWhileGeoPending) {
      return false;
    }
    if (state.lastPublishedCommittedGen === state.regionsCommittedGen) {
      return false;
    }
    state.lastPublishedCommittedGen = state.regionsCommittedGen;
    if (mapSvg && gRegions) {
      rebuildRegulationLayer();
      repaintChoropleth();
    }
    // R18-P2-04 + R19-P2-05: 색인 단독 복구 시 검색 제안 갱신은 예외 격리해 비정상 검색 항목이 전역 복구 알림을 중단시키지 못하게 차단!
    try {
      if (typeof state.refreshOpenSearchHits === "function") state.refreshOpenSearchHits();
    } catch (_) {}
    window.dispatchEvent(new CustomEvent("re-regions-loaded", { detail: { ok: state.regionsReady, count: state.regionsList.length } }));
    return true;
  }

  // R23-P2-01/P2-02/P2-03 + R25 (R24-P2-01/P2-02/P2-03) + R26 (R25-P2-01..P2-04 + WeakSet-owned maps + validation-time binding capture):
  // 동 경계 캐시 읽기·소유권·예외 격리 검사·2단계 원자 재구축·잔존 드로어 동기화를 단일 헬퍼로 통일!
  let _inNotifyDongCache = false;
  const _ownedDongCacheMaps = new WeakSet();

  function registerOwnedDongCache(obj) {
    if (obj && typeof obj === "object") _ownedDongCacheMaps.add(obj);
    return obj;
  }

  function isOwnedDongCacheMap(obj) {
    return Boolean(obj && typeof obj === "object" && _ownedDongCacheMaps.has(obj));
  }

  function safeGetOwnPropDesc(mapObj, kbCode) {
    if (!mapObj || typeof mapObj !== "object" || !kbCode) return null;
    try {
      return Object.getOwnPropertyDescriptor(mapObj, kbCode) || null;
    } catch (_) {
      return null;
    }
  }

  function isNonEmptyReadableArray(val) {
    if (!val) return false;
    try {
      if (!Array.isArray(val)) return false;
      const len = val.length;
      return typeof len === "number" && Number.isSafeInteger(len) && len > 0;
    } catch (_) {
      return false;
    }
  }

  function isDongEntryStillOwned(expectedCache, isGg, kbCode, preDesc, expectedVal) {
    if (!isOwnedDongCacheMap(expectedCache) || !kbCode || !preDesc) return false;
    const curCache = isGg ? state.gyeonggiDongs : state.seoulDongs;
    if (curCache !== expectedCache) return false;
    const postDesc = safeGetOwnPropDesc(curCache, kbCode);
    if (!postDesc) return false;
    if ("value" in postDesc) {
      return postDesc.value === expectedVal;
    }
    if (typeof postDesc.get === "function") {
      return typeof preDesc.get === "function" && postDesc.get === preDesc.get;
    }
    return false;
  }

  function isDongBindingStillOwned(binding) {
    if (!binding || !binding.kbCode || !binding.polys || !binding.cacheObj) return false;
    const liveCache = binding.isGg ? state.gyeonggiDongs : state.seoulDongs;
    if (!isOwnedDongCacheMap(liveCache) || liveCache !== binding.cacheObj) return false;
    const desc = safeGetOwnPropDesc(liveCache, binding.kbCode);
    if (!desc) return false;
    if ("value" in desc) return desc.value === binding.polys;
    if (typeof desc.get === "function") {
      return Boolean(binding.getter && desc.get === binding.getter);
    }
    return false;
  }

  function isPolysStillBackedByLiveCache(kbCode, polys) {
    if (!polys || !kbCode) return false;
    const isGg = kbCode.startsWith("41");
    const liveCache = isGg ? state.gyeonggiDongs : state.seoulDongs;
    if (!isOwnedDongCacheMap(liveCache)) return false;
    const desc = safeGetOwnPropDesc(liveCache, kbCode);
    if (!desc) return false;
    const binding = state.activeDrawerRelease && state.activeDrawerRelease.kbCode === kbCode
      ? state.activeDrawerRelease.dongBinding
      : null;
    if (binding) {
      if (binding.polys !== polys || binding.cacheObj !== liveCache) return false;
      if ("value" in desc) return desc.value === polys;
      if (typeof desc.get === "function") {
        return Boolean(binding.getter && desc.get === binding.getter);
      }
      return false;
    }
    if ("value" in desc) return desc.value === polys;
    return false;
  }

  // R28 (R27-P2-09): 배후 캐시 소유권 + 4필드 엄격 매니페스트 서명을 단일 검증기로 통일(매니페스트 게터 내부 삭제까지 후행 재검증)!
  let _activeDrawerSnapshot = null;
  let _activeDrawerSnapshotKb = null;

  function isActiveDrawerDongsStillValid(kbCode, polys) {
    if (!kbCode || !polys) return false;
    if (!isPolysStillBackedByLiveCache(kbCode, polys)) return false;
    if (state.activeDrawerRelease && state.activeDrawerRelease.kbCode === kbCode) {
      const boundSig = state.activeDrawerRelease.manifestSig;
      const curSig = getDongManifestSig(kbCode);
      if (!state.activeDrawerRelease || state.activeDrawerRelease.kbCode !== kbCode) return false;
      if (!curSig || !boundSig || boundSig !== curSig) return false;
      if (!isPolysStillBackedByLiveCache(kbCode, polys)) return false;
    }
    return true;
  }

  // R28 (R27-P2-01/P2-03/P2-05/P2-08/P2-09): 지연·재진입·예외·매니페스트 변조 경로에서도 열린 드로어 상태를 현재 선택 동 기준으로 일괄 정합화!
  function reconcileLiveDrawerOwnership(kb, fallbackDongName, fallbackDetail) {
    const effKb = kb || (state.activeDrawerRelease && state.activeDrawerRelease.kbCode) || null;
    if (!effKb || !state.activeDrawerRelease || state.activeDrawerRelease.kbCode !== effKb) return false;
    const drawerEl = typeof document !== "undefined" ? document.getElementById("re-drawer") : null;
    if (drawerEl && drawerEl.hidden) return false;
    const startReqSeq = state.drawerReqSeq;
    const liveActiveNow = typeof state.getActiveDrawerDongs === "function" ? state.getActiveDrawerDongs(effKb) : null;
    if (!liveActiveNow || isActiveDrawerDongsStillValid(effKb, liveActiveNow)) return false;
    // 매니페스트 게터가 드로어를 닫았거나 다른 구로 전환했으면 재렌더를 중단!
    if (
      state.drawerReqSeq !== startReqSeq ||
      (drawerEl && drawerEl.hidden) ||
      !state.activeDrawerRelease ||
      state.activeDrawerRelease.kbCode !== effKb
    ) {
      return false;
    }
    if (typeof state.onDrawerDongCorrupt === "function") {
      try { state.onDrawerDongCorrupt(effKb); } catch (_) {}
    }
    if (
      state.drawerReqSeq !== startReqSeq ||
      (drawerEl && drawerEl.hidden) ||
      !state.activeDrawerRelease ||
      state.activeDrawerRelease.kbCode !== effKb
    ) {
      return false;
    }
    const mmNow = typeof document !== "undefined" ? document.getElementById("re-drawer-minimap") : null;
    const curDong = state.selectedDongName !== undefined ? state.selectedDongName : (fallbackDongName || null);
    const detToUse = (_activeDrawerSnapshotKb === effKb && _activeDrawerSnapshot) || fallbackDetail;
    if (mmNow && detToUse) {
      safeRenderDongMinimap(mmNow, detToUse, null, curDong);
    }
    return true;
  }

  // R28: 드로어 오픈 시 detail 객체를 비노출 순수 불변 데이터 스냅샷으로 1회 심층 복사(오픈 이후 외부 detailCache/이벤트 객체 변조 완전 격리)!
  function snapshotDetailForDrawer(raw) {
    if (!raw || typeof raw !== "object" || Array.isArray(raw)) {
      throw new Error("INVALID_DETAIL_SNAPSHOT");
    }
    const cloneVal = (val, depth, seen) => {
      if (val === null || val === undefined) return val;
      const t = typeof val;
      if (t === "string" || t === "number" || t === "boolean") return val;
      if (t !== "object" || depth > 8) return undefined;
      if (seen.has(val)) throw new Error("CYCLIC_DETAIL_SNAPSHOT");
      seen.add(val);
      try {
        if (Array.isArray(val)) {
          const len = readStrictArrayLen(val);
          if (len < 0) throw new Error("INVALID_DETAIL_ARRAY");
          const out = new Array(len);
          for (let i = 0; i < len; i++) {
            out[i] = cloneVal(val[i], depth + 1, seen);
          }
          return out;
        }
        const out = {};
        const keys = Object.getOwnPropertyNames(val);
        for (let i = 0; i < keys.length; i++) {
          const k = keys[i];
          if (k === "__proto__" || k === "constructor" || k === "prototype") continue;
          const cv = cloneVal(val[k], depth + 1, seen);
          if (cv !== undefined) out[k] = cv;
        }
        return out;
      } finally {
        seen.delete(val);
      }
    };
    return cloneVal(raw, 0, new Set());
  }

  function notifyDongCacheMutated(isGg, mutatedKb) {
    if (_inNotifyDongCache) return;
    if (typeof state.invalidateRetainedDrawerGeo !== "function") return;
    const actKb = state.activeDrawerRelease && state.activeDrawerRelease.kbCode ? state.activeDrawerRelease.kbCode : null;
    if (!actKb) return;
    if (actKb.startsWith("41") !== Boolean(isGg)) return;
    if (mutatedKb && actKb !== mutatedKb) return;
    _inNotifyDongCache = true;
    try {
      state.invalidateRetainedDrawerGeo();
    } catch (_) {
    } finally {
      _inNotifyDongCache = false;
    }
  }

  function safeReadDongCacheEntry(mapObj, kbCode) {
    if (!mapObj || typeof mapObj !== "object" || !kbCode) return { present: false, ok: false, value: null };
    let hasKey = false;
    try {
      hasKey = Object.prototype.hasOwnProperty.call(mapObj, kbCode);
    } catch (_) {
      return { present: false, ok: false, value: null };
    }
    if (!hasKey) return { present: false, ok: false, value: null };
    try {
      return { present: true, ok: true, value: mapObj[kbCode] };
    } catch (_) {
      return { present: true, ok: false, value: null };
    }
  }

  function safeCloneDongCacheWithout(mapObj, omitKey, isGg, omitMap) {
    const next = registerOwnedDongCache({});
    if (!isOwnedDongCacheMap(mapObj)) {
      return { map: next, liveChanged: false, foreign: true };
    }
    let keys = [];
    try {
      keys = Object.keys(mapObj);
    } catch (_) {
      const liveChangedErr = Boolean(isGg != null && (isGg ? state.gyeonggiDongs : state.seoulDongs) !== mapObj);
      return { map: next, liveChanged: liveChangedErr, foreign: false };
    }
    const copiedMeta = [];
    for (let i = 0; i < keys.length; i++) {
      const k = keys[i];
      if (omitKey != null && k === omitKey) continue;
      if (omitMap && Object.prototype.hasOwnProperty.call(omitMap, k)) continue;
      const preD = safeGetOwnPropDesc(mapObj, k);
      if (!preD) continue;
      try {
        const v = mapObj[k];
        const postD = safeGetOwnPropDesc(mapObj, k);
        if (!postD) continue;
        const stillSame = "value" in postD
          ? postD.value === v
          : (typeof postD.get === "function" && typeof preD.get === "function" && postD.get === preD.get);
        if (stillSame) copiedMeta.push({ k, preD, v });
      } catch (_) {
        // 이웃 키의 예외 게터가 다른 정상 항목·제거·병합 경로를 중단시키지 않도록 완전 격리!
      }
    }
    // R26 (R25-P2-04 + WeakSet non-Proxy guarantee): 소유된 평범한 객체(mapObj)에 대해 모든 게터 종료 직후 라이브 캐시 동일성·디스크립터를 순수 원자 재검증!
    if (isGg != null && (isGg ? state.gyeonggiDongs : state.seoulDongs) !== mapObj) {
      return { map: next, liveChanged: true, foreign: false };
    }
    for (let i = 0; i < copiedMeta.length; i++) {
      const item = copiedMeta[i];
      const finalD = safeGetOwnPropDesc(mapObj, item.k);
      if (!finalD) continue;
      const stillValid = "value" in finalD
        ? finalD.value === item.v
        : (typeof finalD.get === "function" && typeof item.preD.get === "function" && finalD.get === item.preD.get);
      if (stillValid) next[item.k] = item.v;
    }
    return { map: next, liveChanged: false, foreign: false };
  }

  function safeDropDongCacheKey(isGg, key, skipNotify) {
    const cur = isGg ? state.gyeonggiDongs : state.seoulDongs;
    if (!cur || typeof cur !== "object" || !key) return;
    if (!isOwnedDongCacheMap(cur)) {
      const freshEmpty = registerOwnedDongCache({});
      if (isGg) state.gyeonggiDongs = freshEmpty;
      else state.seoulDongs = freshEmpty;
      if (!skipNotify) notifyDongCacheMutated(isGg, null);
      return;
    }
    let hasKey = false;
    try {
      hasKey = Object.prototype.hasOwnProperty.call(cur, key);
    } catch (_) {
      hasKey = false;
    }
    if (!hasKey) return;
    let replacedWholeMap = false;
    try {
      delete cur[key];
      if (Object.prototype.hasOwnProperty.call(cur, key)) {
        const cloned = safeCloneDongCacheWithout(cur, key, isGg, null);
        if (!cloned.liveChanged) {
          if (isGg) state.gyeonggiDongs = cloned.map;
          else state.seoulDongs = cloned.map;
        }
        replacedWholeMap = true;
      }
    } catch (_) {
      const cloned = safeCloneDongCacheWithout(cur, key, isGg, null);
      if (!cloned.liveChanged) {
        if (isGg) state.gyeonggiDongs = cloned.map;
        else state.seoulDongs = cloned.map;
      }
      replacedWholeMap = true;
    }
    if ((isGg ? state.gyeonggiDongs : state.seoulDongs) !== cur) {
      replacedWholeMap = true;
    }
    if (!skipNotify) {
      notifyDongCacheMutated(isGg, replacedWholeMap ? null : key);
    }
  }

  function safeMergeDongCache(prevMap, sanitized, isGg) {
    const omitMap = sanitized && typeof sanitized === "object" ? sanitized : null;
    const cloned = safeCloneDongCacheWithout(prevMap, null, isGg, omitMap);
    const next = cloned.liveChanged || cloned.foreign ? registerOwnedDongCache({}) : cloned.map;
    if (sanitized && typeof sanitized === "object") {
      Object.keys(sanitized).forEach((k) => {
        next[k] = sanitized[k];
      });
    }
    return next;
  }

  function resolveOwnedDongBinding(candMap, kbCode) {
    if (!kbCode) return null;
    const isGg = kbCode.startsWith("41");
    const liveCache = isGg ? state.gyeonggiDongs : state.seoulDongs;
    if (!isOwnedDongCacheMap(liveCache)) return null;
    const preDesc = safeGetOwnPropDesc(liveCache, kbCode);
    const liveEnt = safeReadDongCacheEntry(liveCache, kbCode);
    if (!liveEnt.ok || !liveEnt.value) {
      if (liveEnt.present) safeDropDongCacheKey(isGg, kbCode);
      return null;
    }
    if (!isDongEntryStillOwned(liveCache, isGg, kbCode, preDesc, liveEnt.value)) {
      notifyDongCacheMutated(isGg, kbCode);
      return null;
    }
    if (candMap && candMap !== liveCache) {
      if (!isOwnedDongCacheMap(candMap)) return null;
      const candEnt = safeReadDongCacheEntry(candMap, kbCode);
      if (!candEnt.ok || candEnt.value !== liveEnt.value) return null;
      if (!isDongEntryStillOwned(liveCache, isGg, kbCode, preDesc, liveEnt.value)) {
        notifyDongCacheMutated(isGg, kbCode);
        return null;
      }
    }
    if (!isValidSeoulDongList(liveEnt.value, kbCode)) {
      if (isDongEntryStillOwned(liveCache, isGg, kbCode, preDesc, liveEnt.value)) {
        safeDropDongCacheKey(isGg, kbCode);
      } else {
        notifyDongCacheMutated(isGg, kbCode);
      }
      return null;
    }
    if (!isDongEntryStillOwned(liveCache, isGg, kbCode, preDesc, liveEnt.value)) {
      notifyDongCacheMutated(isGg, kbCode);
      return null;
    }
    const postDesc = safeGetOwnPropDesc(liveCache, kbCode);
    if (!postDesc) {
      notifyDongCacheMutated(isGg, kbCode);
      return null;
    }
    const boundGetter = "value" in postDesc ? null : (typeof postDesc.get === "function" ? postDesc.get : null);
    return { kbCode, isGg, cacheObj: liveCache, polys: liveEnt.value, getter: boundGetter };
  }

  function resolveOwnedDongPolys(candMap, kbCode) {
    const binding = resolveOwnedDongBinding(candMap, kbCode);
    return binding ? binding.polys : null;
  }

  function evictInvalidDongCaches() {
    // R21-P2-01 + R22-P2-05 + R25 (R24-P2-03) + R26 (R25-P2-04 + WeakSet): 소유된 평범한 캐시 맵만 2단계 원자 디스크립터 재검증 후 교체, 외부/프록시 맵은 트랩 호출 없이 즉시 빈 소유 맵으로 초기화!
    const rebuildValidCache = (map, isGg) => {
      if (!map || typeof map !== "object") return map;
      if (!isOwnedDongCacheMap(map)) return registerOwnedDongCache({});
      let keys = [];
      try {
        keys = Object.keys(map);
      } catch (_) {
        return registerOwnedDongCache({});
      }
      const keptMeta = [];
      for (let i = 0; i < keys.length; i++) {
        const k = keys[i];
        const preDesc = safeGetOwnPropDesc(map, k);
        if (!preDesc) continue;
        let val = null;
        let ok = false;
        try {
          val = map[k];
          ok = Boolean(
            val &&
            isDongEntryStillOwned(map, isGg, k, preDesc, val) &&
            isValidSeoulDongList(val, k) &&
            isDongEntryStillOwned(map, isGg, k, preDesc, val)
          );
        } catch (_) {
          ok = false;
        }
        if (ok) keptMeta.push({ k, preDesc, val });
      }
      const curLive = isGg ? state.gyeonggiDongs : state.seoulDongs;
      if (curLive !== map) {
        return curLive == null ? curLive : registerOwnedDongCache({});
      }
      const next = registerOwnedDongCache({});
      for (let i = 0; i < keptMeta.length; i++) {
        const item = keptMeta[i];
        if (isDongEntryStillOwned(map, isGg, item.k, item.preDesc, item.val)) {
          next[item.k] = item.val;
        }
      }
      return next;
    };
    if (state.seoulDongs && typeof state.seoulDongs === "object") {
      state.seoulDongs = rebuildValidCache(state.seoulDongs, false);
    }
    if (state.gyeonggiDongs && typeof state.gyeonggiDongs === "object") {
      state.gyeonggiDongs = rebuildValidCache(state.gyeonggiDongs, true);
    }
  }

  let geoSupersedeResolve = null;

  async function ensureGeoLoaded(forceReload) {
    if (!forceReload && isActiveGeoValidated(state.geo)) return state.geo;
    if (forceReload) {
      state.geoPromise = null;
    }
    if (!state.geoPromise) {
      // P1-01A + P1-01B + R14-P1-02 + R16-P1-02/P1-03/P2-05 + R17-P2-02/P2-03/P2-05:
      // 대체 즉시 구 대기 해제 + 스냅샷 기반 단일 검증/렌더 + 최신 지오 정착 시 보류된 전역 색인 알림 자동 발행!
      if (typeof geoSupersedeResolve === "function") {
        const prevSupersede = geoSupersedeResolve;
        geoSupersedeResolve = null;
        prevSupersede();
      }
      const reqGen = ++state.geoReqGen;
      const hadMounted = Boolean(gRegions);
      const fetchOpts = forceReload || hadMounted ? { cache: "reload" } : undefined;
      let mySupersedeResolve = null;
      const supersededPromise = new Promise((resolve) => {
        mySupersedeResolve = () => resolve(null);
      });
      geoSupersedeResolve = mySupersedeResolve;
      const clearSupersede = () => {
        if (geoSupersedeResolve === mySupersedeResolve) geoSupersedeResolve = null;
      };
      const flushPendingSharedPublish = () => {
        if (
          reqGen === state.geoReqGen &&
          !state.geoPromise &&
          state.regionsCommittedGen &&
          state.lastPublishedCommittedGen !== state.regionsCommittedGen
        ) {
          publishRegionsLoadedIfCurrent(state.regionsCommittedGen, false);
        }
      };
      let myPromise = null;
      const settleFailure = (myP) => {
        clearSupersede();
        if (state.geoPromise === myP) state.geoPromise = null;
        if (reqGen !== state.geoReqGen) {
          return isActiveGeoValidated(state.geo) ? state.geo : null;
        }
        cleanupInvalidGeoIfUnsettled();
        flushPendingSharedPublish();
        return null;
      };
      const workPromise = fetch("/static/geo/capital_re.json", fetchOpts)
        .then((r) => {
          if (reqGen !== state.geoReqGen) return null;
          if (!r.ok) throw new Error(`HTTP ${r.status}`);
          return r.json();
        })
        .then((d) => {
          clearSupersede();
          if (reqGen !== state.geoReqGen) {
            return isActiveGeoValidated(state.geo) ? state.geo : null;
          }
          const prevGeo = isActiveGeoValidated(state.geo) ? state.geo : null;
          let candSnap = null;
          try {
            candSnap = snapshotGeoForRender(d);
          } catch (_) {
            return settleFailure(myPromise);
          }
          if (!isValidCapitalGeo(candSnap, prevGeo) || !rememberValidatedGeo(d, candSnap)) {
            return settleFailure(myPromise);
          }
          const mountedNow = Boolean(gRegions);
          if (mountedNow && (forceReload || prevGeo !== d)) {
            const ok = refreshMountedMapAfterGeoUpdate(prevGeo, d);
            if (!ok) {
              if (state.geoPromise === myPromise) state.geoPromise = null;
              if (!isActiveGeoValidated(state.geo)) cleanupInvalidGeoIfUnsettled();
              flushPendingSharedPublish();
              return null;
            }
          } else if (!mountedNow && document.getElementById("re-map-svg")) {
            if (!isActiveGeoValidated(d, prevGeo)) return settleFailure(myPromise);
            state.geo = d;
            mountOrUpdateMap();
            if (!gRegions) {
              if (state.geoPromise === myPromise) state.geoPromise = null;
              flushPendingSharedPublish();
              return null;
            }
          } else {
            if (!isActiveGeoValidated(d, prevGeo)) return settleFailure(myPromise);
            state.geo = d;
          }
          if (state.geoPromise === myPromise) state.geoPromise = null;
          try { evictInvalidDongCaches(); } catch (_) {}
          if (typeof state.onGeoInstalled === "function") {
            try { state.onGeoInstalled(); } catch (_) {}
          }
          flushPendingSharedPublish();
          return d;
        })
        .catch(() => settleFailure(myPromise));
      myPromise = Promise.race([workPromise, supersededPromise]);
      state.geoPromise = myPromise;
    }
    return state.geoPromise;
  }

  // R17-P1-02: 구 지오 요청이 최신 지오 요청에 의해 대체된 경우, 활성 소비자(드로어·행정동 로더)는 즉시 최신 state.geoPromise로 이어받아 행정동 누락 0건 보장!
  async function awaitLatestGeoForActiveConsumer(signal, forceReload) {
    const throwAbort = () => {
      const e = new Error("Aborted");
      e.name = "AbortError";
      throw e;
    };
    if (signal && signal.aborted) throwAbort();
    const waitWithAbort = (prom) => {
      if (!signal) return prom;
      if (signal.aborted) return Promise.resolve(null);
      return new Promise((resolve) => {
        let settled = false;
        const onAbort = () => {
          if (settled) return;
          settled = true;
          resolve(null);
        };
        if (typeof signal.addEventListener === "function") {
          signal.addEventListener("abort", onAbort, { once: true });
        }
        Promise.resolve(prom).then(
          (v) => {
            if (settled) return;
            settled = true;
            if (typeof signal.removeEventListener === "function") signal.removeEventListener("abort", onAbort);
            resolve(v);
          },
          () => {
            if (settled) return;
            settled = true;
            if (typeof signal.removeEventListener === "function") signal.removeEventListener("abort", onAbort);
            resolve(null);
          }
        );
      });
    };
    let p = ensureGeoLoaded(Boolean(forceReload));
    let hops = 0;
    while (p && hops < 12) {
      const seenGen = state.geoReqGen;
      const res = await waitWithAbort(p);
      if (signal && signal.aborted) throwAbort();
      if (seenGen === state.geoReqGen || !state.geoPromise) {
        return isActiveGeoValidated(state.geo) ? state.geo : res;
      }
      hops += 1;
      p = state.geoPromise;
    }
    return isActiveGeoValidated(state.geo) ? state.geo : null;
  }

  // R15-P1-01 + R16-P1-01/P1-02/P2-02: 미로드 비지도 페이지는 정상(true)으로 구분하고, 지도·로드된 비지도 활성 지오는 강제 교체 및 최신 실패 시 즉시 해제!
  async function reconcileGeoAfterIndexReload() {
    const mapSvg = document.getElementById("re-map-svg");
    if (!mapSvg && !state.geo && !state.geoPromise) return true;
    if (!isActiveGeoValidated(state.geo)) {
      await ensureGeoLoaded(true);
    }
    if (!isActiveGeoValidated(state.geo)) {
      cleanupInvalidGeoIfUnsettled();
      return false;
    }
    return true;
  }

  function parseStrictRunId(val) {
    // R2-P1-05 (R5): [8]·boolean·객체 등 비원시 타입 수용 차단 — 양의 정수 또는 순수 숫자 문자열만 허용!
    if (typeof val === "number") {
      return Number.isSafeInteger(val) && val > 0 ? val : null;
    }
    if (typeof val === "string" && /^[1-9]\d*$/.test(val.trim())) {
      const n = Number(val.trim());
      return Number.isSafeInteger(n) && n > 0 ? n : null;
    }
    return null;
  }

  async function loadRegionsIndex(cacheBust, signal) {
    // R16-P1-02 + R17-P2-06: 이미 취소된 신호는 새 세대 번호를 할당하지 않고 무조건 false 즉시 반환!
    if (signal && signal.aborted) return false;
    const reqGen = (state.regionsReqGen = (state.regionsReqGen || 0) + 1);
    const isStaleOrAborted = () => reqGen !== state.regionsReqGen || Boolean(signal && signal.aborted);
    try {
      const url = cacheBust ? `/api/re/regions.json?_r=${Date.now()}_${reqGen}` : "/api/re/regions.json";
      const fetchOpts = signal ? { signal } : undefined;
      const rIdx = await fetch(url, fetchOpts);
      if (isStaleOrAborted()) {
        return signal && signal.aborted ? false : Boolean(state.regionsReady);
      }
      if (!rIdx.ok) throw new Error(`HTTP ${rIdx.status}`);
      const payload = await rIdx.json();
      if (isStaleOrAborted()) {
        return signal && signal.aborted ? false : Boolean(state.regionsReady);
      }
      if (!payload || Array.isArray(payload) || !Array.isArray(payload.items)) {
        throw new Error("INVALID_REGIONS_PAYLOAD");
      }
      const rawItems = payload.items;
      const rawLen = rawItems.length;
      if (typeof rawLen !== "number" || !Number.isSafeInteger(rawLen) || rawLen !== 67) {
        throw new Error("INVALID_REGIONS_ITEMS");
      }
      const seenKbs = new Set();
      let sCnt = 0;
      let gCnt = 0;
      const cleanList = new Array(67);
      const nextByCode = {};
      for (let i = 0; i < 67; i++) {
        const it = rawItems[i];
        if (!it || typeof it !== "object" || Array.isArray(it)) throw new Error("INVALID_REGIONS_ITEMS");
        if (typeof it.kb_code !== "string" || !/^(11|41)\d{8}$/.test(it.kb_code) || seenKbs.has(it.kb_code)) {
          throw new Error("INVALID_REGIONS_ITEMS");
        }
        seenKbs.add(it.kb_code);
        if (it.kb_code.startsWith("11")) {
          if (it.sido !== undefined && it.sido !== "서울") throw new Error("INVALID_REGIONS_ITEMS");
          sCnt += 1;
        } else {
          if (it.sido !== undefined && it.sido !== "경기") throw new Error("INVALID_REGIONS_ITEMS");
          gCnt += 1;
        }
        cleanList[i] = it;
        nextByCode[it.kb_code] = it;
      }
      if (sCnt !== 25 || gCnt !== 42) throw new Error("INVALID_REGIONS_ITEMS");
      const nextTag = typeof payload.release_tag === "string" ? payload.release_tag.trim() : "";
      const nextRunId = parseStrictRunId(payload.run_id);
      // R2-P1-05 (R4/R5): 색인 자체의 필수 세대 정보(release_tag·run_id) 누락·비정상 타입 시 즉시 거부!
      if (!nextTag || nextRunId == null) {
        throw new Error("MISSING_INDEX_GENERATION");
      }
      // R16-P1-04: 확인된 최고 릴리스 세대(high-water mark) 미만으로 클라이언트 다운그레이드 차단!
      if (state.maxConfirmedRunId != null && nextRunId < state.maxConfirmedRunId) {
        return false;
      }
      // R2-P1-05 (R3): 재조회 시 세대 혼합 방지를 위해 샤드·상세 캐시 즉시 무효화!
      if (cacheBust || nextTag !== state.releaseTag || nextRunId !== state.runId) {
        state.shardCache = {};
        state.detailCache = {};
        state.detailCacheMeta = {};
      }
      const seRaw = payload.search_entries;
      const seLen = Array.isArray(seRaw) && typeof seRaw.length === "number" && Number.isSafeInteger(seRaw.length) && seRaw.length >= 0 ? seRaw.length : -1;
      const cleanSearch = [];
      if (seLen > 0) {
        for (let si = 0; si < seLen; si++) {
          const se = seRaw[si];
          // R19-P2-05 + R20-P2-01 + R21-P2-03 + R22-P2-03: 고유 속성(hasOwnProperty)으로만 유효 지역 코드를 판별해 toString 등 상속 속성 유입 원천 차단!
          if (se && typeof se === "object" && !Array.isArray(se) && typeof se.label === "string" && se.label.trim()) {
            const validKb = typeof se.kb === "string" && Object.prototype.hasOwnProperty.call(nextByCode, se.kb) ? se.kb : null;
            const hasCoords =
              typeof se.lon === "number" && Number.isFinite(se.lon) && se.lon >= 124 && se.lon <= 132 &&
              typeof se.lat === "number" && Number.isFinite(se.lat) && se.lat >= 33 && se.lat <= 40;
            if (!validKb && !hasCoords) continue;
            const normItem = {
              label: se.label,
              sub: typeof se.sub === "string" ? se.sub : "",
              kind: typeof se.kind === "string" ? se.kind : "",
              kb: validKb,
              dong: validKb && typeof se.dong === "string" ? se.dong : null,
              complex: validKb && typeof se.complex === "string" ? se.complex : null,
            };
            if (typeof se.rawName === "string") normItem.rawName = se.rawName;
            if (Array.isArray(se.aliases)) normItem.aliases = se.aliases.filter((a) => typeof a === "string");
            if (hasCoords) {
              normItem.lon = se.lon;
              normItem.lat = se.lat;
            }
            if (typeof se.lineId === "string") normItem.lineId = se.lineId;
            if (Array.isArray(se.lineIds)) normItem.lineIds = se.lineIds.filter((x) => typeof x === "string");
            cleanSearch.push(normItem);
          }
        }
      }
      state.releaseTag = nextTag;
      state.runId = nextRunId;
      if (state.maxConfirmedRunId == null || nextRunId > state.maxConfirmedRunId) {
        state.maxConfirmedRunId = nextRunId;
      }
      state.searchEntriesFromApi = cleanSearch;
      state.regionsList = cleanList;
      state.regionsByCode = nextByCode;
      state.regionsReady = true;
      state.regionsError = false;
      state.regionsCommittedGen = (state.regionsCommittedGen || 0) + 1;
      if (typeof state.onReleaseAdvanced === "function") {
        try { state.onReleaseAdvanced(nextTag, nextRunId); } catch (_) {}
      }
      return true;
    } catch (err) {
      const wasAborted = Boolean(signal && signal.aborted);
      if (reqGen !== state.regionsReqGen || wasAborted) {
        return wasAborted ? false : Boolean(state.regionsReady);
      }
      state.releaseTag = "";
      state.runId = null;
      state.shardCache = {};
      state.detailCache = {};
      state.detailCacheMeta = {};
      state.searchEntriesFromApi = [];
      state.regionsList = [];
      state.regionsByCode = {};
      state.regionsReady = false;
      state.regionsError = true;
      state.regionsCommittedGen = (state.regionsCommittedGen || 0) + 1;
      return false;
    }
  }

  async function loadRegionDetail(kbCode, signal, _retried, _genHops) {
    const genHops = Number(_genHops) || 0;
    const throwIfAborted = () => {
      if (signal && signal.aborted) {
        const ae = new Error("Aborted");
        ae.name = "AbortError";
        throw ae;
      }
    };
    throwIfAborted();
    // R22-P2-04: 세대 승급 재시도(genHops/_retried) 진입 시 진행 중 보존 새로고침 마커(activeDrawerPendingRefresh)의 세대도 즉시 동기화!
    if (
      state.activeDrawerPendingRefresh &&
      state.activeDrawerPendingRefresh.kbCode === kbCode &&
      state.activeDrawerPendingRefresh.seq === state.drawerReqSeq &&
      !(signal && signal.aborted) &&
      state.releaseTag &&
      state.runId != null
    ) {
      state.activeDrawerPendingRefresh.releaseTag = String(state.releaseTag);
      state.activeDrawerPendingRefresh.runId = Number(state.runId);
    }
    const isStatic = document.body.getAttribute("data-static-build") === "1";
    const regMeta = state.regionsByCode[kbCode];
    const expectedBucket = (regMeta && typeof regMeta.detail_bucket === "string" && regMeta.detail_bucket) || md5Bucket16(kbCode);
    const shardEpochs = state.shardEpoch || (state.shardEpoch = {});
    const shardBusts = state.shardBust || (state.shardBust = {});
    // R19-P2-01: 색인 커밋 시 state.detailCacheMeta 객체가 교체되므로 항상 최신 state.detailCacheMeta를 동적 조회!
    const getDetailMetaMap = () => state.detailCacheMeta || (state.detailCacheMeta = {});
    const getBucketForCode = (code) => {
      const m = state.regionsByCode && state.regionsByCode[code];
      if (m && typeof m.detail_bucket === "string" && m.detail_bucket) return m.detail_bucket;
      const dm = getDetailMetaMap()[code];
      if (dm && typeof dm.bucket === "string" && dm.bucket) return dm.bucket;
      return md5Bucket16(code);
    };
    const isValidShardEntry = (keyCode, entry, bucketCheck, tagCheck, runIdCheck) => {
      try {
        if (!entry || typeof entry !== "object" || Array.isArray(entry)) return false;
        const eKb = typeof entry.kb_code === "string" ? entry.kb_code.trim() : "";
        const eBkt = typeof entry.detail_bucket === "string" ? entry.detail_bucket.trim() : "";
        const eTag = typeof entry.release_tag === "string" ? entry.release_tag.trim() : "";
        const eRid = parseStrictRunId(entry.run_id);
        const wantTag = tagCheck != null ? tagCheck : state.releaseTag;
        const wantRid = runIdCheck != null ? runIdCheck : state.runId;
        const wantBkt = bucketCheck != null ? bucketCheck : expectedBucket;
        return (
          eKb === String(keyCode) &&
          eBkt === String(wantBkt) &&
          Boolean(wantTag) &&
          wantRid != null &&
          eTag === String(wantTag) &&
          eRid === Number(wantRid)
        );
      } catch (_) {
        return false;
      }
    };
    const invalidateBucket = (bktToClear) => {
      const targetBkt = bktToClear || expectedBucket;
      delete state.shardCache[targetBkt];
      // R8-P1-05: 버킷 오염·HTTP/JSON 오류 시 동일 버킷의 모든 detailCache 항목도 함께 무효화!
      const curMeta = getDetailMetaMap();
      if (state.detailCache && typeof state.detailCache === "object") {
        Object.keys(state.detailCache).forEach((k) => {
          if (getBucketForCode(k) === targetBkt) {
            delete state.detailCache[k];
            delete curMeta[k];
          }
        });
      }
      shardEpochs[targetBkt] = (shardEpochs[targetBkt] || 0) + 1;
      shardBusts[targetBkt] = Date.now();
    };
    const storeDetailCache = (code, entry, bkt, epochVal, tagVal, runIdVal) => {
      if (!state.detailCache || typeof state.detailCache !== "object") state.detailCache = {};
      state.detailCache[code] = entry;
      getDetailMetaMap()[code] = { bucket: bkt, epoch: epochVal, releaseTag: tagVal, runId: runIdVal };
    };

    // R8-P1-05: detailCache 히트 시 세대(releaseTag·runId)·에포크·버킷 무효화 여부 전수 검증!
    if (!_retried && genHops === 0 && state.detailCache && state.detailCache[kbCode]) {
      const cached = state.detailCache[kbCode];
      const curMeta = getDetailMetaMap();
      const cMeta = curMeta[kbCode];
      const curEpoch = shardEpochs[expectedBucket] || 0;
      const cacheOk =
        !shardBusts[expectedBucket] &&
        cMeta &&
        cMeta.bucket === expectedBucket &&
        cMeta.epoch === curEpoch &&
        cMeta.releaseTag === state.releaseTag &&
        cMeta.runId === state.runId &&
        isValidShardEntry(kbCode, cached, expectedBucket, state.releaseTag, state.runId);
      if (cacheOk) return cached;
      invalidateBucket(expectedBucket);
    }

    let detail = null;
    let fetchEpoch = shardEpochs[expectedBucket] || 0;
    let reqTag = state.releaseTag;
    let reqRunId = state.runId;
    let fromDynamic = false;
    const hasGenChangedInFlight = () => Boolean(
      state.regionsReady &&
      state.releaseTag &&
      state.runId != null &&
      ((reqTag && reqTag !== state.releaseTag) || (reqRunId != null && reqRunId !== state.runId))
    );
    if (!isStatic) {
      try {
        const dynOpts = shardBusts[expectedBucket] ? { signal, cache: "no-store" } : { signal };
        const dynUrl = shardBusts[expectedBucket]
          ? `/api/re/region/${encodeURIComponent(kbCode)}?_r=${Date.now()}_${fetchEpoch}`
          : `/api/re/region/${encodeURIComponent(kbCode)}`;
        const r = await fetch(dynUrl, dynOpts);
        throwIfAborted();
        if (r.ok) {
          detail = await r.json();
          throwIfAborted();
          fromDynamic = true;
        } else {
          if (hasGenChangedInFlight() && genHops < 4) {
            return loadRegionDetail(kbCode, signal, Boolean(_retried), genHops + 1);
          }
          invalidateBucket(expectedBucket);
        }
      } catch (err) {
        if (signal && signal.aborted) {
          throwIfAborted();
          throw err;
        }
        if (hasGenChangedInFlight() && genHops < 4) {
          return loadRegionDetail(kbCode, signal, Boolean(_retried), genHops + 1);
        }
        invalidateBucket(expectedBucket);
      }
    }
    let fetchedShard = null;
    if (!detail) {
      // P0-01 + R2-P1-05 + R8-P1-05 + R16-P1-02 + R21-P2-04/P2-05: 실제 취소 신호와 스트림 오류를 엄격 구분하고, 구세대 요청 실패 시 이미 확정된 신규 세대로 즉시 승급 재시도!
      const bkt = expectedBucket;
      let shardObj = !shardBusts[bkt] ? state.shardCache[bkt] : null;
      if (!shardObj) {
        fetchEpoch = shardEpochs[bkt] || 0;
        reqTag = state.releaseTag;
        reqRunId = state.runId;
        const params = [];
        if (state.releaseTag) params.push(`v=${encodeURIComponent(state.releaseTag)}`);
        const needBust = Boolean(_retried || genHops > 0 || shardBusts[bkt]);
        if (needBust) params.push(`_r=${Date.now()}_${fetchEpoch}`);
        const q = params.length ? `?${params.join("&")}` : "";
        const fetchOpts = needBust ? { signal, cache: "no-store" } : { signal };
        try {
          const r = await fetch(`/api/re/details/${bkt}.json${q}`, fetchOpts);
          throwIfAborted();
          if (!r.ok) throw new Error(`HTTP ${r.status}`);
          shardObj = await r.json();
          throwIfAborted();
          if (!shardObj || typeof shardObj !== "object" || Array.isArray(shardObj)) {
            throw new Error("INVALID_SHARD_JSON");
          }
          fetchedShard = shardObj;
        } catch (err) {
          if (signal && signal.aborted) {
            throwIfAborted();
            throw err;
          }
          if (hasGenChangedInFlight() && genHops < 4) {
            return loadRegionDetail(kbCode, signal, Boolean(_retried), genHops + 1);
          }
          if ((shardEpochs[bkt] || 0) === fetchEpoch) {
            invalidateBucket(bkt);
          } else {
            shardBusts[bkt] = Date.now();
          }
          throw err;
        }
      }
      detail = shardObj && typeof shardObj === "object" && !Array.isArray(shardObj) ? shardObj[kbCode] : null;
      if (!detail) {
        if (hasGenChangedInFlight() && genHops < 4) {
          return loadRegionDetail(kbCode, signal, Boolean(_retried), genHops + 1);
        }
        if ((shardEpochs[bkt] || 0) === fetchEpoch) invalidateBucket(bkt);
        throw new Error("MISSING_REGION_DETAIL");
      }
    }
    if (detail) {
      throwIfAborted();
      if (typeof detail !== "object" || Array.isArray(detail)) {
        if (hasGenChangedInFlight() && genHops < 4) {
          return loadRegionDetail(kbCode, signal, Boolean(_retried), genHops + 1);
        }
        if ((shardEpochs[expectedBucket] || 0) === fetchEpoch) invalidateBucket(expectedBucket);
        throw new Error("INVALID_DETAIL_PAYLOAD");
      }
      const detKb = typeof detail.kb_code === "string" ? detail.kb_code.trim() : "";
      const detBucket = typeof detail.detail_bucket === "string" ? detail.detail_bucket.trim() : "";
      if (detKb !== String(kbCode) || detBucket !== String(expectedBucket)) {
        if (hasGenChangedInFlight() && genHops < 4) {
          return loadRegionDetail(kbCode, signal, Boolean(_retried), genHops + 1);
        }
        if ((shardEpochs[expectedBucket] || 0) === fetchEpoch) invalidateBucket(expectedBucket);
        throw new Error("REGION_CODE_MISMATCH");
      }
      const detTag = typeof detail.release_tag === "string" ? detail.release_tag.trim() : "";
      const detRunId = parseStrictRunId(detail.run_id);
      const missingGen = !state.releaseTag || state.runId == null || !detTag || detRunId == null;
      const tagMismatch = Boolean(state.releaseTag && detTag && detTag !== String(state.releaseTag));
      const runMismatch = state.runId != null && detRunId != null && detRunId !== Number(state.runId);
      if (missingGen || tagMismatch || runMismatch) {
        throwIfAborted();
        // R18-P2-01 + R19-P2-02: 요청 진행 중 전역 색인이 새 세대로 연속 확정(예: 15→16→17)되면 별도 genHops 예산으로 최신 세대 샤드 재시도!
        if (hasGenChangedInFlight() && genHops < 4) {
          return loadRegionDetail(kbCode, signal, Boolean(_retried), genHops + 1);
        }
        invalidateBucket(expectedBucket);
        if (!_retried) {
          const pReload = loadRegionsIndex(true, signal);
          const myIdxGen = state.regionsReqGen;
          const reloaded = await pReload;
          if (myIdxGen === state.regionsReqGen) {
            if (reloaded) {
              const myCommitGen = state.regionsCommittedGen || 0;
              const pRec = typeof reconcileGeoAfterIndexReload === "function" ? reconcileGeoAfterIndexReload() : Promise.resolve(true);
              const myGeoGen = state.geoReqGen || 0;
              if (signal && signal.aborted) {
                pRec.then(() => {
                  if (myCommitGen === (state.regionsCommittedGen || 0) && (!myGeoGen || myGeoGen === (state.geoReqGen || 0))) {
                    if (typeof publishRegionsLoadedIfCurrent === "function") {
                      publishRegionsLoadedIfCurrent(myCommitGen, false);
                    }
                  }
                });
                throwIfAborted();
              }
              const geoOk = await pRec;
              if (myCommitGen === (state.regionsCommittedGen || 0) && (!myGeoGen || myGeoGen === (state.geoReqGen || 0))) {
                if (typeof publishRegionsLoadedIfCurrent === "function") {
                  publishRegionsLoadedIfCurrent(myCommitGen, false);
                } else {
                  if (geoOk) {
                    rebuildRegulationLayer();
                    repaintChoropleth();
                  }
                  window.dispatchEvent(new CustomEvent("re-regions-loaded", { detail: { ok: state.regionsReady, count: state.regionsList.length } }));
                }
              }
              throwIfAborted();
            } else if (!state.regionsReady && !(signal && signal.aborted)) {
              // R16-P2-01/P1-04: 503 실패로 색인이 비워진 경우에만 윤곽선·설명 소거 및 실패 이벤트 발송(구세대 다운그레이드 거부·단순 취소 시 보존)!
              if (typeof publishRegionsLoadedIfCurrent === "function") {
                publishRegionsLoadedIfCurrent(state.regionsCommittedGen || 0, true);
              } else {
                rebuildRegulationLayer();
                repaintChoropleth();
                window.dispatchEvent(new CustomEvent("re-regions-loaded", { detail: { ok: false, count: 0 } }));
              }
            }
          }
          throwIfAborted();
          if (!reloaded) throw new Error("RELEASE_MISMATCH");
          return loadRegionDetail(kbCode, signal, true, genHops);
        }
        throw new Error("RELEASE_MISMATCH");
      }
      const epochStale = (shardEpochs[expectedBucket] || 0) !== fetchEpoch;
      const genStale = state.releaseTag !== reqTag || state.runId !== reqRunId;
      if (fetchedShard) {
        const keys = Object.keys(fetchedShard);
        const allValid = keys.length > 0 && keys.every((k) => isValidShardEntry(k, fetchedShard[k], expectedBucket, state.releaseTag, state.runId));
        if (!allValid) {
          if (hasGenChangedInFlight() && genHops < 4) {
            return loadRegionDetail(kbCode, signal, Boolean(_retried), genHops + 1);
          }
          if (!epochStale) invalidateBucket(expectedBucket);
          if (epochStale && state.shardCache[expectedBucket] && isValidShardEntry(kbCode, state.shardCache[expectedBucket][kbCode], expectedBucket, state.releaseTag, state.runId)) {
            const cleanDet = state.shardCache[expectedBucket][kbCode];
            storeDetailCache(kbCode, cleanDet, expectedBucket, shardEpochs[expectedBucket] || 0, state.releaseTag, state.runId);
            return cleanDet;
          }
          throw new Error("CORRUPT_SHARD_PAYLOAD");
        }
        if (epochStale) {
          if (state.shardCache[expectedBucket] && isValidShardEntry(kbCode, state.shardCache[expectedBucket][kbCode], expectedBucket, state.releaseTag, state.runId)) {
            const cleanDet = state.shardCache[expectedBucket][kbCode];
            storeDetailCache(kbCode, cleanDet, expectedBucket, shardEpochs[expectedBucket] || 0, state.releaseTag, state.runId);
            return cleanDet;
          }
          if (hasGenChangedInFlight() && genHops < 4) {
            return loadRegionDetail(kbCode, signal, Boolean(_retried), genHops + 1);
          }
          throw new Error("STALE_SHARD_RESPONSE");
        }
        state.shardCache[expectedBucket] = fetchedShard;
        delete shardBusts[expectedBucket];
        storeDetailCache(kbCode, detail, expectedBucket, shardEpochs[expectedBucket] || 0, state.releaseTag, state.runId);
      } else if (fromDynamic) {
        if (epochStale) {
          if (hasGenChangedInFlight() && genHops < 4) {
            return loadRegionDetail(kbCode, signal, Boolean(_retried), genHops + 1);
          }
          throw new Error("STALE_DETAIL_RESPONSE");
        }
        delete shardBusts[expectedBucket];
        storeDetailCache(kbCode, detail, expectedBucket, shardEpochs[expectedBucket] || 0, state.releaseTag, state.runId);
      } else {
        if (epochStale || genStale) {
          if (hasGenChangedInFlight() && genHops < 4) {
            return loadRegionDetail(kbCode, signal, Boolean(_retried), genHops + 1);
          }
          throw new Error("STALE_SHARD_RESPONSE");
        }
        storeDetailCache(kbCode, detail, expectedBucket, shardEpochs[expectedBucket] || 0, state.releaseTag, state.runId);
      }
    }
    return detail;
  }

  function fnv1aHex(str) {
    // Pure UTF-8 FNV-1a 32-bit (matches Python geo_builder._fnv1a_hex byte-for-byte without TextEncoder dependency!)
    const s = String(str || "");
    let h = 0x811c9dc5;
    const feed = (b) => {
      h ^= b & 0xff;
      h = Math.imul(h, 0x01000193) >>> 0;
    };
    for (let i = 0; i < s.length; i++) {
      let cp = s.charCodeAt(i);
      if (cp >= 0xd800 && cp <= 0xdbff && i + 1 < s.length) {
        const lo = s.charCodeAt(i + 1);
        if (lo >= 0xdc00 && lo <= 0xdfff) {
          cp = ((cp - 0xd800) << 10) + (lo - 0xdc00) + 0x10000;
          i++;
        }
      }
      if (cp < 0x80) {
        feed(cp);
      } else if (cp < 0x800) {
        feed(0xc0 | (cp >> 6));
        feed(0x80 | (cp & 0x3f));
      } else if (cp < 0x10000) {
        feed(0xe0 | (cp >> 12));
        feed(0x80 | ((cp >> 6) & 0x3f));
        feed(0x80 | (cp & 0x3f));
      } else {
        feed(0xf0 | (cp >> 18));
        feed(0x80 | ((cp >> 12) & 0x3f));
        feed(0x80 | ((cp >> 6) & 0x3f));
        feed(0x80 | (cp & 0x3f));
      }
    }
    return (h >>> 0).toString(16).padStart(8, "0");
  }

  // R21-P2-02 + R22-P2-02: 4개 매니페스트 필드(count·names_hash·codes_hash·geom_hash) 모두 공백 패딩 없는 정규 문자열로 완전 구비 필수!
  function isCompleteManifestEntry(m) {
    const isStrictHash = (v) => typeof v === "string" && v.length > 0 && v === v.trim();
    return Boolean(
      m &&
      typeof m === "object" &&
      !Array.isArray(m) &&
      typeof m.count === "number" &&
      Number.isSafeInteger(m.count) &&
      m.count > 0 &&
      isStrictHash(m.names_hash) &&
      isStrictHash(m.codes_hash) &&
      isStrictHash(m.geom_hash)
    );
  }

  function snapshotAndValidateDongList(arr, kbCode) {
    try {
      const arrLen = readStrictArrayLen(arr);
      if (arrLen <= 0) return null;
      // P1-B + R17-P2-04 + R21-P2-01/P2-02: 완전한 4필드 매니페스트 필수 + dp.polys 1회 캡처 + 단일 패스 전수 검증!
      const manifestMap = state.geo && state.geo.meta && state.geo.meta.dong_manifest
        ? state.geo.meta.dong_manifest
        : null;
      const manifest = kbCode && manifestMap ? manifestMap[kbCode] : null;
      if (kbCode && !isCompleteManifestEntry(manifest)) return null;

      const seenNames = new Set();
      const seenCodes = new Set();
      const seenShapes = new Set();
      const names = [];
      const codes = [];
      const geoms = [];
      const cleanList = new Array(arrLen);
      const geoRegion = safeFindGeoRegion(kbCode);
      const regBbox = geoRegion && readStrictArrayLen(geoRegion.bbox) >= 4 ? geoRegion.bbox : null;
      const bbPad = 0.045;
      const q1e5 = (v) => Math.floor(v * 100000 + 0.5);

      for (let i = 0; i < arrLen; i++) {
        const dp = arr[i];
        if (!dp || typeof dp !== "object" || Array.isArray(dp)) return null;
        const rawName = dp.name;
        if (typeof rawName !== "string" || !rawName.trim()) return null;
        const nm = rawName.trim();
        if (seenNames.has(nm)) return null;
        seenNames.add(nm);
        names.push(nm);
        let cd = "";
        const rawCode = dp.code;
        if (rawCode !== undefined && rawCode !== null) {
          // R19-P2-03: JSON 배열(["41135520"])·객체 등의 문자열 강제변환 차단 — 원시 문자열 또는 안전 정수만 허용!
          if (typeof rawCode === "string") {
            cd = rawCode.trim();
          } else if (typeof rawCode === "number" && Number.isSafeInteger(rawCode) && rawCode >= 0) {
            cd = String(rawCode);
          } else {
            return null;
          }
          if (cd) {
            if (seenCodes.has(cd)) return null;
            seenCodes.add(cd);
            codes.push(cd);
          }
        }
        const rawPolys = dp.polys;
        const pLen = readStrictArrayLen(rawPolys);
        if (pLen <= 0) return null;
        const cleanPolys = new Array(pLen);
        const rsigs = [];
        for (let ri = 0; ri < pLen; ri++) {
          const ring = rawPolys[ri];
          const rLen = readStrictArrayLen(ring);
          if (rLen < 4) return null;
          const cleanRing = new Array(rLen);
          const rParts = new Array(rLen);
          for (let pi = 0; pi < rLen; pi++) {
            const pt = ring[pi];
            // P2-03 + P2-01 + P1-02 + P2-06 + R17-P2-04 + R18-P2-02: 원시정수 길이·스칼라 1회 캡처·순수 유한 number·바운딩박스·폐합 링·전 정점 FNV-1a·자체교차 검증!
            if (readStrictArrayLen(pt) < 2) return null;
            const px = pt[0];
            const py = pt[1];
            if (
              typeof px !== "number" ||
              typeof py !== "number" ||
              !Number.isFinite(px) ||
              !Number.isFinite(py) ||
              px < 124 ||
              px > 132 ||
              py < 33 ||
              py > 40
            ) {
              return null;
            }
            if (regBbox && (px < regBbox[0] - bbPad || px > regBbox[2] + bbPad || py < regBbox[1] - bbPad || py > regBbox[3] + bbPad)) {
              return null;
            }
            cleanRing[pi] = [px, py];
            rParts[pi] = `${q1e5(px)},${q1e5(py)}`;
          }
          const first = cleanRing[0];
          const last = cleanRing[rLen - 1];
          if (first[0] !== last[0] || first[1] !== last[1]) return null;
          const x0 = first[0];
          const y0 = first[1];
          let area2 = 0;
          for (let pi = 0; pi < rLen; pi++) {
            const pt = cleanRing[pi];
            const nxt = cleanRing[(pi + 1) % rLen];
            area2 += (pt[0] - x0) * (nxt[1] - y0) - (nxt[0] - x0) * (pt[1] - y0);
          }
          if (Math.abs(area2) * 0.5 <= 1e-6 * (1 + 1e-6)) {
            return null;
          }
          if (ringHasProperSelfCrossing(cleanRing)) {
            return null;
          }
          cleanPolys[ri] = cleanRing;
          rsigs.push(`${rLen}:${fnv1aHex(rParts.join(";"))}`);
        }
        const shapeOnly = `${pLen}:${rsigs.join(",")}`;
        if (seenShapes.has(shapeOnly)) return null;
        seenShapes.add(shapeOnly);
        geoms.push(`${cd}:${nm}:${shapeOnly}`);
        let cleanCentroid;
        const rawCen = dp.centroid;
        if (rawCen !== undefined) {
          if (readStrictArrayLen(rawCen) >= 2) {
            const cx = rawCen[0];
            const cy = rawCen[1];
            if (typeof cx === "number" && Number.isFinite(cx) && typeof cy === "number" && Number.isFinite(cy)) {
              cleanCentroid = [cx, cy];
            }
          }
        }
        cleanList[i] = {
          name: rawName,
          code: cd || undefined,
          centroid: cleanCentroid,
          polys: cleanPolys,
        };
      }
      // P1-02 + P1-B + R21-P2-02: capital_re.json meta.dong_manifest 4필드(동 개수·동명·행정코드·지오메트리 해시) 모두 필수 완전 일치 검증!
      if (manifest) {
        if (arrLen !== manifest.count) return null;
        names.sort();
        if (fnv1aHex(names.join("|")) !== manifest.names_hash) return null;
        if (codes.length !== arrLen) return null;
        codes.sort();
        if (fnv1aHex(codes.join("|")) !== manifest.codes_hash) return null;
        geoms.sort();
        if (fnv1aHex(geoms.join("|")) !== manifest.geom_hash) return null;
      }
      return cleanList;
    } catch (_) {
      return null;
    }
  }

  function isValidSeoulDongList(arr, kbCode) {
    return Boolean(snapshotAndValidateDongList(arr, kbCode));
  }

  function hasFreshDongManifest(kbCode) {
    const mm = state.geo && state.geo.meta && state.geo.meta.dong_manifest ? state.geo.meta.dong_manifest : null;
    if (!mm) return false;
    if (kbCode) return isCompleteManifestEntry(mm[kbCode]);
    const keys = Object.keys(mm);
    return keys.length >= 67 && keys.every((k) => isCompleteManifestEntry(mm[k]));
  }

  // R20-P2-03 + R21-P2-02 + R22-P2-02: 패딩 없는 정규 4필드 매니페스트 서명만 허용(검증·렌더·서명 단일 규칙 통일)!
  function getDongManifestSig(kbCode) {
    if (!kbCode) return "";
    try {
      if (!isActiveGeoValidated(state.geo)) return "";
      const mm = state.geo && state.geo.meta && state.geo.meta.dong_manifest ? state.geo.meta.dong_manifest : null;
      const m = mm ? mm[kbCode] : null;
      if (!m || typeof m !== "object" || Array.isArray(m)) return "";
      const cnt = m.count;
      const nh = m.names_hash;
      const ch = m.codes_hash;
      const gh = m.geom_hash;
      const isStrict = (v) => typeof v === "string" && v.length > 0 && v === v.trim();
      if (typeof cnt !== "number" || !Number.isSafeInteger(cnt) || cnt <= 0 || !isStrict(nh) || !isStrict(ch) || !isStrict(gh)) {
        return "";
      }
      return `${cnt}|${nh}|${ch}|${gh}`;
    } catch (_) {
      return "";
    }
  }

  async function ensureSeoulDongs(signal, expectKb, forceReload) {
    const throwIfAborted = () => {
      if (signal && signal.aborted) {
        const e = new Error("Aborted");
        e.name = "AbortError";
        throw e;
      }
    };
    throwIfAborted();
    const needSeoulKb = typeof expectKb === "string" && expectKb.startsWith("11") ? expectKb : null;
    let geoRefreshed = false;
    if (!hasFreshDongManifest(needSeoulKb)) {
      await awaitLatestGeoForActiveConsumer(signal, Boolean(state.geo || forceReload));
      geoRefreshed = true;
    }
    throwIfAborted();
    if (!hasFreshDongManifest(needSeoulKb)) return null;
    const isValidByGu = (obj) => {
      if (!isOwnedDongCacheMap(obj) || Array.isArray(obj)) return false;
      if (needSeoulKb) {
        const preDesc = safeGetOwnPropDesc(obj, needSeoulKb);
        if (!preDesc) return false;
        const ent = safeReadDongCacheEntry(obj, needSeoulKb);
        if (!ent.ok || !ent.value) return false;
        if (!isDongEntryStillOwned(obj, false, needSeoulKb, preDesc, ent.value)) return false;
        if (!isValidSeoulDongList(ent.value, needSeoulKb)) return false;
        return isDongEntryStillOwned(obj, false, needSeoulKb, preDesc, ent.value);
      }
      let keys = [];
      try { keys = Object.keys(obj); } catch (_) { return false; }
      if (!keys.length) return false;
      return keys.some((k) => {
        const preDesc = safeGetOwnPropDesc(obj, k);
        if (!preDesc) return false;
        const ent = safeReadDongCacheEntry(obj, k);
        if (!ent.ok || !ent.value) return false;
        if (!isDongEntryStillOwned(obj, false, k, preDesc, ent.value)) return false;
        if (!isValidSeoulDongList(ent.value, k)) return false;
        return isDongEntryStillOwned(obj, false, k, preDesc, ent.value);
      });
    };
    if (!forceReload && isValidByGu(state.seoulDongs)) {
      return state.seoulDongs;
    }
    if (needSeoulKb) {
      safeDropDongCacheKey(false, needSeoulKb);
      notifyDongCacheMutated(false, needSeoulKb);
    }
    const validateAndMerge = (d) => {
      if (!d || !d.by_gu || typeof d.by_gu !== "object" || Array.isArray(d.by_gu)) return null;
      const sanitized = {};
      let validCount = 0;
      Object.keys(d.by_gu).forEach((k) => {
        const clean = snapshotAndValidateDongList(d.by_gu[k], k);
        if (clean) {
          sanitized[k] = clean;
          validCount += 1;
        }
      });
      if (validCount > 0 && (!needSeoulKb || Boolean(sanitized[needSeoulKb]))) {
        const prev = !forceReload && state.seoulDongs && typeof state.seoulDongs === "object" ? state.seoulDongs : null;
        state.seoulDongs = safeMergeDongCache(prev, sanitized, false);
        notifyDongCacheMutated(false, null);
        return state.seoulDongs;
      }
      return null;
    };
    try {
      const fetchOpts = forceReload ? { signal, cache: "reload" } : { signal };
      const r = await fetch("/static/geo/seoul_dongs.json", fetchOpts);
      throwIfAborted();
      if (!r.ok) return null;
      const d = await r.json();
      throwIfAborted();
      // P2-09 + P2-B + P2-01 + P1-02 + P1-B + R17-P2-01: 취소 확인 후 캐시 병합·강제 지오 재조회 수행(취소된 재시도가 후속 지오 대체 원천 차단)!
      const merged = validateAndMerge(d);
      if (merged) return merged;
      if (forceReload && !geoRefreshed) {
        throwIfAborted();
        await awaitLatestGeoForActiveConsumer(signal, true);
        throwIfAborted();
        if (hasFreshDongManifest(needSeoulKb)) {
          const mergedAfterGeo = validateAndMerge(d);
          if (mergedAfterGeo) return mergedAfterGeo;
        }
      }
      return null;
    } catch (err) {
      if (signal && signal.aborted) {
        throwIfAborted();
        throw err;
      }
      return null;
    }
  }

  async function ensureGyeonggiDongs(signal, expectKb, forceReload) {
    const throwIfAborted = () => {
      if (signal && signal.aborted) {
        const e = new Error("Aborted");
        e.name = "AbortError";
        throw e;
      }
    };
    throwIfAborted();
    const needGgKb = typeof expectKb === "string" && expectKb.startsWith("41") ? expectKb : null;
    let geoRefreshed = false;
    if (!hasFreshDongManifest(needGgKb)) {
      await awaitLatestGeoForActiveConsumer(signal, Boolean(state.geo || forceReload));
      geoRefreshed = true;
    }
    throwIfAborted();
    if (!hasFreshDongManifest(needGgKb)) return null;
    const isValidByGu = (obj) => {
      if (!isOwnedDongCacheMap(obj) || Array.isArray(obj)) return false;
      if (needGgKb) {
        const preDesc = safeGetOwnPropDesc(obj, needGgKb);
        if (!preDesc) return false;
        const ent = safeReadDongCacheEntry(obj, needGgKb);
        if (!ent.ok || !ent.value) return false;
        if (!isDongEntryStillOwned(obj, true, needGgKb, preDesc, ent.value)) return false;
        if (!isValidSeoulDongList(ent.value, needGgKb)) return false;
        return isDongEntryStillOwned(obj, true, needGgKb, preDesc, ent.value);
      }
      let keys = [];
      try { keys = Object.keys(obj); } catch (_) { return false; }
      if (!keys.length) return false;
      return keys.some((k) => {
        const preDesc = safeGetOwnPropDesc(obj, k);
        if (!preDesc) return false;
        const ent = safeReadDongCacheEntry(obj, k);
        if (!ent.ok || !ent.value) return false;
        if (!isDongEntryStillOwned(obj, true, k, preDesc, ent.value)) return false;
        if (!isValidSeoulDongList(ent.value, k)) return false;
        return isDongEntryStillOwned(obj, true, k, preDesc, ent.value);
      });
    };
    if (!forceReload && isValidByGu(state.gyeonggiDongs)) {
      return state.gyeonggiDongs;
    }
    if (needGgKb) {
      safeDropDongCacheKey(true, needGgKb);
      notifyDongCacheMutated(true, needGgKb);
    }
    const validateAndMerge = (d) => {
      if (!d || !d.by_gu || typeof d.by_gu !== "object" || Array.isArray(d.by_gu)) return null;
      const sanitized = {};
      let validCount = 0;
      Object.keys(d.by_gu).forEach((k) => {
        const clean = snapshotAndValidateDongList(d.by_gu[k], k);
        if (clean) {
          sanitized[k] = clean;
          validCount += 1;
        }
      });
      if (validCount > 0 && (!needGgKb || Boolean(sanitized[needGgKb]))) {
        const prev = !forceReload && state.gyeonggiDongs && typeof state.gyeonggiDongs === "object" ? state.gyeonggiDongs : null;
        state.gyeonggiDongs = safeMergeDongCache(prev, sanitized, true);
        notifyDongCacheMutated(true, null);
        return state.gyeonggiDongs;
      }
      return null;
    };
    try {
      const fetchOpts = forceReload ? { signal, cache: "reload" } : { signal };
      const r = await fetch("/static/geo/gyeonggi_dongs.json", fetchOpts);
      throwIfAborted();
      if (!r.ok) return null;
      const d = await r.json();
      throwIfAborted();
      const merged = validateAndMerge(d);
      if (merged) return merged;
      if (forceReload && !geoRefreshed) {
        throwIfAborted();
        await awaitLatestGeoForActiveConsumer(signal, true);
        throwIfAborted();
        if (hasFreshDongManifest(needGgKb)) {
          const mergedAfterGeo = validateAndMerge(d);
          if (mergedAfterGeo) return mergedAfterGeo;
        }
      }
      return null;
    } catch (err) {
      if (signal && signal.aborted) {
        throwIfAborted();
        throw err;
      }
      return null;
    }
  }

  async function ensureDistrictDongs(signal, expectKb, forceReload) {
    if (typeof expectKb === "string" && expectKb.startsWith("41")) {
      return ensureGyeonggiDongs(signal, expectKb, forceReload);
    }
    return ensureSeoulDongs(signal, expectKb, forceReload);
  }

  function budgetVerdict(priceEok, regStatus) {
    return evalBudget(priceEok, regStatus);
  }

  function render52wTrendSvg(detail) {
    const dates = detail.dates_52w || [];
    const sSeries = detail.sale_series_52w || [];
    const jSeries = detail.jeonse_series_52w || [];
    const valid = sSeries.concat(jSeries).filter((v) => v != null && Number.isFinite(Number(v)));
    if (valid.length < 4) return '<div class="muted" style="font-size:12px;">주간 시계열 준비 중</div>';
    const mn = Math.min.apply(null, valid);
    const mx = Math.max.apply(null, valid);
    const span = Math.max(0.5, mx - mn);
    const W = 440, H = 126, padL = 6, padR = 6, padT = 8, padB = 8;
    const xAt = (i, len) => padL + (i / Math.max(1, len - 1)) * (W - padL - padR);
    const yAt = (v) => padT + (1 - (v - mn) / span) * (H - padT - padB);
    function pathFor(arr) {
      let d = "", penDown = false;
      for (let i = 0; i < arr.length; i++) {
        const v = arr[i];
        if (v == null || !Number.isFinite(Number(v))) {
          penDown = false;
          continue;
        }
        d += `${penDown ? "L" : "M"}${xAt(i, arr.length).toFixed(1)},${yAt(Number(v)).toFixed(1)} `;
        penDown = true;
      }
      return d.trim();
    }

    const numSeries = (arr) => arr.filter((v) => v != null && Number.isFinite(Number(v))).map(Number);
    const sNums = numSeries(sSeries);
    const jNums = numSeries(jSeries);
    const fmtDelta = (nums) => {
      if (nums.length < 2) return "";
      const a = nums[0], b = nums[nums.length - 1];
      const pct = a !== 0 ? ((b - a) / a) * 100 : 0;
      return `${a.toFixed(1)}→${b.toFixed(1)} (${pct > 0 ? "+" : ""}${pct.toFixed(1)}%)`;
    };
    const firstDate = dates[0] || "";
    const midDate = dates[Math.floor(dates.length / 2)] || "";
    const lastDate = dates[dates.length - 1] || "";
    const summaryText =
      `${detail.name} 최근 52주(${firstDate}~${lastDate}) KB 지수 추이: ` +
      `매매 ${fmtDelta(sNums) || "집계 중"}, 전세 ${fmtDelta(jNums) || "집계 중"}, ` +
      `기간 최저 ${mn.toFixed(1)}, 최고 ${mx.toFixed(1)}.`;

    // P2-11 + P1-14: HTML 12px 축 레이블로 모바일 360px에서도 축소 없는 실효 12px 유지 + 시맨틱 다크 색상!
    return `
      <div class="re-trend-wrap">
        <div class="re-trend-main">
          <div class="re-trend-y" aria-hidden="true">
            <span>${mx.toFixed(1)}</span>
            <span>${mn.toFixed(1)}</span>
          </div>
          <svg class="re-trend-svg" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="${esc(summaryText)}">
            <desc>${esc(summaryText)}</desc>
            <line x1="${padL}" y1="${padT}" x2="${W - padR}" y2="${padT}" stroke="currentColor" stroke-opacity=".14" stroke-dasharray="3 3"/>
            <line x1="${padL}" y1="${((padT + H - padB) / 2).toFixed(1)}" x2="${W - padR}" y2="${((padT + H - padB) / 2).toFixed(1)}" stroke="currentColor" stroke-opacity=".14" stroke-dasharray="3 3"/>
            <line x1="${padL}" y1="${H - padB}" x2="${W - padR}" y2="${H - padB}" stroke="currentColor" stroke-opacity=".24"/>
            <path d="${pathFor(jSeries)}" fill="none" stroke="var(--re-trend-jeonse)" stroke-width="2" vector-effect="non-scaling-stroke" stroke-dasharray="4 2"/>
            <path d="${pathFor(sSeries)}" fill="none" stroke="var(--re-trend-sale)" stroke-width="2.4" vector-effect="non-scaling-stroke"/>
          </svg>
        </div>
        <div class="re-trend-x" aria-hidden="true">
          <span>${esc(firstDate)}</span>
          <span>${esc(midDate)}</span>
          <span>${esc(lastDate)}</span>
        </div>
        <p class="re-sr-only">${esc(summaryText)}</p>
      </div>
    `;
  }

  function renderDongMinimap(container, detail, seoulDongPolys, activeDongName) {
    const myMmGen = state ? (state.mmRenderGen = (state.mmRenderGen || 0) + 1) : 1;
    const isStaleRender = () => Boolean(state && state.mmRenderGen !== myMmGen);
    let initialKb = null;
    try { initialKb = detail && detail.kb_code ? detail.kb_code : null; } catch (_) {}
    if (!initialKb && state && state.activeDrawerRelease && state.activeDrawerRelease.kbCode) {
      initialKb = state.activeDrawerRelease.kbCode;
    }
    // R28 (R27-P2-02): 초기 detail.kb_code 읽기 도중 재진입 렌더·닫힘이 발생했으면 DOM/리스너 초기화 전 즉시 중단!
    if (isStaleRender()) return;
    const initialBinding = (
      seoulDongPolys != null &&
      initialKb &&
      state &&
      state.activeDrawerRelease &&
      state.activeDrawerRelease.kbCode === initialKb
    )
      ? state.activeDrawerRelease.dongBinding
      : null;
    if (state && typeof state.mmCleanup === "function") {
      try { state.mmCleanup(); } catch (_) {}
      state.mmCleanup = null;
    }
    container.innerHTML = "";
    const mmCleanups = [];
    const addMmClean = (fn) => mmCleanups.push(fn);
    const onMmManaged = (target, type, fn, opts) => {
      if (!target || typeof target.addEventListener !== "function") return;
      addMmClean(() => {
        try { target.removeEventListener(type, fn, opts); } catch (_) {}
      });
      target.addEventListener(type, fn, opts);
    };
    if (state) {
      state.mmCleanup = () => {
        while (mmCleanups.length) {
          try { mmCleanups.pop()(); } catch (_) {}
        }
      };
    }
    try {
    const detailNameStr = detail && detail.name ? String(detail.name) : "";
    const dongs = detail.dongs || [];
    const dongByName = {};
    dongs.forEach((d) => { dongByName[d.name] = d; });
    const rawAdminMap = detail.admin_dong_map || {};
    const allComplexes = [];
    dongs.forEach((d) => {
      (d.complexes || []).forEach((cx, ci) => {
        allComplexes.push({ dongName: d.name, isFlagship: ci === 0, cx });
      });
    });

    const isExp = Boolean(state && state.minimapExpanded);
    const W = 480, H = isExp ? 380 : 256;
    const svg = svgEl("svg", { class: "re-dong-minimap-svg", viewBox: `0 0 ${W} ${H}` });
    const defs = svgEl("defs");
    const clip = svgEl("clipPath", { id: "re-mm-clip" });
    clip.appendChild(svgEl("rect", { x: "0", y: "0", width: String(W), height: String(H) }));
    defs.appendChild(clip);
    const landClip = svgEl("clipPath", { id: "re-mm-land-clip" });
    defs.appendChild(landClip);
    svg.appendChild(defs);

    function mmTextW(str, fsPx) {
      let w = 0;
      const s = String(str || "");
      for (let i = 0; i < s.length; i++) {
        w += s.charCodeAt(i) > 0x2e80 ? fsPx * 1.06 : fsPx * 0.64;
      }
      return w;
    }

    function mmSmoothLineToD(coords, projFn) {
      if (!coords || !coords.length) return "";
      const pts = coords.map((c) => projFn(c[0], c[1]));
      if (pts.length <= 2) {
        return pts.map((p, i) => `${i === 0 ? "M" : "L"}${p[0].toFixed(2)},${p[1].toFixed(2)}`).join("");
      }
      let d = `M${pts[0][0].toFixed(2)},${pts[0][1].toFixed(2)}`;
      for (let i = 1; i < pts.length - 1; i++) {
        const mx = (pts[i][0] + pts[i + 1][0]) / 2;
        const my = (pts[i][1] + pts[i + 1][1]) / 2;
        d += ` Q${pts[i][0].toFixed(2)},${pts[i][1].toFixed(2)} ${mx.toFixed(2)},${my.toFixed(2)}`;
      }
      const last = pts[pts.length - 1];
      d += ` L${last[0].toFixed(2)},${last[1].toFixed(2)}`;
      return d;
    }

    // P1-03: 3단계 행정동→대표 동 매핑 (1: catalog admin_dong_map, 2: 단지 좌표 PIP, 3: 행정 접미사 동/읍/면 엄격 구분 분동 매칭 — 고덕면≠고덕동, 별내면≠별내동!)
    function buildEffectiveAdminMap(admList) {
      const m = Object.assign({}, rawAdminMap);
      if (!admList || !admList.length) return m;
      const geoPipRing = (x, y, ring) => {
        let ins = false;
        for (let i = 0; i < ring.length - 1; i++) {
          const x1 = ring[i][0], y1 = ring[i][1], x2 = ring[i + 1][0], y2 = ring[i + 1][1];
          if (((y1 > y) !== (y2 > y)) && (x < ((x2 - x1) * (y - y1)) / (y2 - y1 + 1e-18) + x1)) ins = !ins;
        }
        return ins;
      };
      const geoPip = (x, y, polys) => {
        for (let i = 0; i < (polys || []).length; i++) {
          if (geoPipRing(x, y, polys[i])) return true;
        }
        return false;
      };
      allComplexes.forEach((item) => {
        const lon = item.cx.lon, lat = item.cx.lat;
        for (let i = 0; i < admList.length; i++) {
          const a = admList[i];
          if (!m[a.name] && geoPip(lon, lat, a.polys)) {
            m[a.name] = item.dongName;
            break;
          }
        }
      });
      const parseAdminKey = (nm) => {
        const s = String(nm || "").replace(/[·.\s]+/g, "");
        const mSuf = s.match(/^(.*?)(?:본동|([0-9]*)동|(읍)|(면))$/);
        if (!mSuf) return null;
        const kind = mSuf[3] ? "읍" : mSuf[4] ? "면" : "동";
        const stem = (mSuf[1] || "").replace(/[0-9]+/g, "");
        return stem ? `${stem}::${kind}` : null;
      };
      const tokToDongs = {};
      dongs.forEach((d) => {
        String(d.name || "").split(/[·,/()\s]+/).forEach((raw) => {
          const tok = raw.trim();
          if (!tok || /\d$/.test(tok)) return;
          const mSuf = tok.match(/^(.*?)(?:본동|([0-9]*)동|(읍)|(면))$/);
          let key = null;
          if (mSuf) {
            const kind = mSuf[3] ? "읍" : mSuf[4] ? "면" : "동";
            const stem = (mSuf[1] || "").replace(/[0-9]+/g, "");
            if (stem) key = `${stem}::${kind}`;
          } else {
            const clean = tok.replace(/(신도시|지구|택지|역세권|일대)$/, "").replace(/[0-9]+/g, "");
            if (clean.length >= 2) key = `${clean}::동`;
          }
          if (!key) return;
          if (!tokToDongs[key]) tokToDongs[key] = new Set();
          tokToDongs[key].add(d.name);
        });
      });
      admList.forEach((a) => {
        if (m[a.name]) return;
        const ak = parseAdminKey(a.name);
        if (ak && tokToDongs[ak] && tokToDongs[ak].size === 1) {
          m[a.name] = Array.from(tokToDongs[ak])[0];
        }
      });
      return m;
    }
    const _mmStrictLen = (a) => {
      if (!Array.isArray(a)) return -1;
      const ln = a.length;
      return typeof ln === "number" && Number.isSafeInteger(ln) && ln >= 0 ? ln : -1;
    };
    const _mmCopyArr = (a) => {
      const ln = _mmStrictLen(a);
      if (ln < 0) return [];
      const out = new Array(ln);
      for (let i = 0; i < ln; i++) out[i] = a[i];
      return out;
    };
    // R17-P2-04 + R18-P2-02 + R19-P2-03: 단일 패스 스칼라 1회 캡처 + 매니페스트 count·names_hash·codes_hash·geom_hash 전수 재검증(제자리 변이·배열 코드 차단, 재읽기 0회)!
    const _mmFnv1a = (str) => {
      let h = 0x811c9dc5;
      const feed = (b) => { h ^= b; h = Math.imul(h, 0x01000193) >>> 0; };
      const s = String(str || "");
      for (let i = 0; i < s.length; i++) {
        let cp = s.charCodeAt(i);
        if (cp >= 0xd800 && cp <= 0xdbff && i + 1 < s.length) {
          const lo = s.charCodeAt(i + 1);
          if (lo >= 0xdc00 && lo <= 0xdfff) { cp = ((cp - 0xd800) << 10) + (lo - 0xdc00) + 0x10000; i++; }
        }
        if (cp < 0x80) feed(cp);
        else if (cp < 0x800) { feed(0xc0 | (cp >> 6)); feed(0x80 | (cp & 0x3f)); }
        else if (cp < 0x10000) { feed(0xe0 | (cp >> 12)); feed(0x80 | ((cp >> 6) & 0x3f)); feed(0x80 | (cp & 0x3f)); }
        else { feed(0xf0 | (cp >> 18)); feed(0x80 | ((cp >> 12) & 0x3f)); feed(0x80 | ((cp >> 6) & 0x3f)); feed(0x80 | (cp & 0x3f)); }
      }
      return (h >>> 0).toString(16).padStart(8, "0");
    };
    const _mmQ1e5 = (v) => Math.floor(v * 100000 + 0.5);
    const _mmGeoSrc = state.geoSnapshot && state.geoSnapshotSource === state.geo ? state.geoSnapshot : state.geo;
    let cleanDongPolys = null;
    if (seoulDongPolys != null) {
      const dLen = _mmStrictLen(seoulDongPolys);
      if (dLen < 0) throw new Error("INVALID_DONG_POLYS");
      const mmMan = _mmGeoSrc && _mmGeoSrc.meta && _mmGeoSrc.meta.dong_manifest && detail && detail.kb_code
        ? _mmGeoSrc.meta.dong_manifest[detail.kb_code]
        : null;
      if (mmMan && typeof mmMan.count === "number" && Number.isSafeInteger(mmMan.count) && mmMan.count > 0 && dLen !== mmMan.count) {
        throw new Error("INVALID_DONG_COUNT");
      }
      if (dLen > 0) {
        cleanDongPolys = new Array(dLen);
        const seenDongNames = new Set();
        const seenDongCodes = new Set();
        const seenDongShapes = new Set();
        const mmNames = [];
        const mmCodes = [];
        const mmGeoms = [];
        for (let di = 0; di < dLen; di++) {
          const dp = seoulDongPolys[di];
          if (!dp || typeof dp !== "object" || Array.isArray(dp)) {
            throw new Error("INVALID_DONG_POLY_ITEM");
          }
          const dName = dp.name;
          if (typeof dName !== "string" || !dName.trim()) {
            throw new Error("INVALID_DONG_POLY_ITEM");
          }
          const dTrim = dName.trim();
          if (seenDongNames.has(dTrim)) throw new Error("INVALID_DONG_DUP_NAME");
          seenDongNames.add(dTrim);
          mmNames.push(dTrim);
          let dCd = "";
          const rawDCd = dp.code;
          if (rawDCd !== undefined && rawDCd !== null) {
            if (typeof rawDCd === "string") dCd = rawDCd.trim();
            else if (typeof rawDCd === "number" && Number.isSafeInteger(rawDCd) && rawDCd >= 0) dCd = String(rawDCd);
            else throw new Error("INVALID_DONG_CODE");
            if (dCd) {
              if (seenDongCodes.has(dCd)) throw new Error("INVALID_DONG_DUP_CODE");
              seenDongCodes.add(dCd);
              mmCodes.push(dCd);
            }
          }
          const rawPolys = dp.polys;
          const pLen = _mmStrictLen(rawPolys);
          if (pLen <= 0) throw new Error("INVALID_DONG_POLYS");
          const cPolys = new Array(pLen);
          const rSigs = new Array(pLen);
          for (let pi = 0; pi < pLen; pi++) {
            const rawRg = rawPolys[pi];
            const rLen = _mmStrictLen(rawRg);
            if (rLen < 4) throw new Error("INVALID_DONG_RING");
            const cRing = new Array(rLen);
            const rParts = new Array(rLen);
            for (let qi = 0; qi < rLen; qi++) {
              const pt = rawRg[qi];
              if (_mmStrictLen(pt) < 2) throw new Error("INVALID_DONG_PT");
              const lon = pt[0];
              const lat = pt[1];
              if (typeof lon !== "number" || !Number.isFinite(lon) || typeof lat !== "number" || !Number.isFinite(lat)) {
                throw new Error("INVALID_DONG_PT");
              }
              cRing[qi] = [lon, lat];
              rParts[qi] = `${_mmQ1e5(lon)},${_mmQ1e5(lat)}`;
            }
            const x0 = cRing[0][0], y0 = cRing[0][1];
            if (x0 !== cRing[rLen - 1][0] || y0 !== cRing[rLen - 1][1]) {
              throw new Error("INVALID_DONG_RING_UNCLOSED");
            }
            let a2 = 0;
            for (let qi = 0; qi < rLen - 1; qi++) {
              a2 += (cRing[qi][0] - x0) * (cRing[qi + 1][1] - y0) - (cRing[qi + 1][0] - x0) * (cRing[qi][1] - y0);
            }
            if (Math.abs(a2) * 0.5 <= 1e-6) throw new Error("INVALID_DONG_RING_AREA");
            cPolys[pi] = cRing;
            rSigs[pi] = `${rLen}:${_mmFnv1a(rParts.join(";"))}`;
          }
          const shapeKey = `${pLen}:${rSigs.join(",")}`;
          if (seenDongShapes.has(shapeKey)) throw new Error("INVALID_DONG_DUP_SHAPE");
          seenDongShapes.add(shapeKey);
          mmGeoms.push(`${dCd}:${dTrim}:${shapeKey}`);
          let cCentroid = null;
          const rawCen = dp.centroid;
          if (rawCen !== undefined && rawCen !== null) {
            const cl = _mmStrictLen(rawCen);
            if (cl >= 2) {
              const cx = rawCen[0];
              const cy = rawCen[1];
              if (typeof cx === "number" && Number.isFinite(cx) && typeof cy === "number" && Number.isFinite(cy)) {
                cCentroid = [cx, cy];
              }
            }
          }
          cleanDongPolys[di] = { name: dName, code: dCd || undefined, centroid: cCentroid, polys: cPolys };
        }
        const hasDmMap = Boolean(_mmGeoSrc && _mmGeoSrc.meta && _mmGeoSrc.meta.dong_manifest && typeof _mmGeoSrc.meta.dong_manifest === "object" && !Array.isArray(_mmGeoSrc.meta.dong_manifest));
        if (hasDmMap && (!mmMan || typeof mmMan !== "object" || Array.isArray(mmMan))) {
          throw new Error("INVALID_DONG_MANIFEST_MISSING");
        }
        if (mmMan) {
          const isStrictMmHash = (v) => typeof v === "string" && v.length > 0 && v === v.trim();
          if (
            typeof mmMan.count !== "number" || !Number.isSafeInteger(mmMan.count) || mmMan.count !== dLen ||
            !isStrictMmHash(mmMan.names_hash) ||
            !isStrictMmHash(mmMan.codes_hash) ||
            !isStrictMmHash(mmMan.geom_hash)
          ) {
            throw new Error("INVALID_DONG_MANIFEST_INCOMPLETE");
          }
          mmNames.sort();
          if (_mmFnv1a(mmNames.join("|")) !== mmMan.names_hash) {
            throw new Error("INVALID_DONG_MANIFEST_NAMES");
          }
          if (mmCodes.length !== dLen) throw new Error("INVALID_DONG_MANIFEST_CODES");
          mmCodes.sort();
          if (_mmFnv1a(mmCodes.join("|")) !== mmMan.codes_hash) {
            throw new Error("INVALID_DONG_MANIFEST_CODES");
          }
          mmGeoms.sort();
          if (_mmFnv1a(mmGeoms.join("|")) !== mmMan.geom_hash) {
            throw new Error("INVALID_DONG_MANIFEST_GEOM");
          }
        }
      }
      // R26 (R25-P2-01) + R27 (R26-P2-04) + R28 (R27-P2-01/P2-09): 원시 지오메트리 캡처 완료 직후(SVG 렌더 전) 재진입 세대·소유권·매니페스트 서명 재검증!
      if (isStaleRender()) {
        if (typeof reconcileLiveDrawerOwnership === "function") {
          reconcileLiveDrawerOwnership(initialKb, activeDongName, detail);
        }
        return;
      }
      const lostAfterRaw = Boolean(
        initialKb &&
        (
          (typeof isActiveDrawerDongsStillValid === "function"
            ? !isActiveDrawerDongsStillValid(initialKb, seoulDongPolys)
            : (typeof isPolysStillBackedByLiveCache === "function" && !isPolysStillBackedByLiveCache(initialKb, seoulDongPolys))) ||
          (initialBinding && typeof isDongBindingStillOwned === "function" && !isDongBindingStillOwned(initialBinding))
        )
      );
      if (lostAfterRaw) {
        cleanDongPolys = null;
        if (state && typeof state.onDrawerDongCorrupt === "function") {
          try { state.onDrawerDongCorrupt(initialKb); } catch (_) {}
        }
      }
    }
    const adminMap = buildEffectiveAdminMap(cleanDongPolys);

    // P1-04: 정확한 바운딩 박스 계산 (외곽선 + 단지 좌표, 최소 span 보장으로 핀 이탈 0건!)
    let minLon = 999, minLat = 999, maxLon = -999, maxLat = -999;
    const extend = (lon, lat) => {
      if (lon < minLon) minLon = lon;
      if (lon > maxLon) maxLon = lon;
      if (lat < minLat) minLat = lat;
      if (lat > maxLat) maxLat = lat;
    };
    let geoRegion = null;
    let geoRegionPolys = [];
    if (_mmGeoSrc) {
      const gRegs = _mmCopyArr(_mmGeoSrc.regions);
      for (let gi = 0; gi < gRegs.length; gi++) {
        const gr = gRegs[gi];
        if (gr && gr.kb_code === detail.kb_code) {
          geoRegion = gr;
          const rawPs = _mmCopyArr(gr.polys);
          for (let pi = 0; pi < rawPs.length; pi++) {
            const rawRg = _mmCopyArr(rawPs[pi]);
            if (rawRg.length >= 4) {
              const cleanRg = new Array(rawRg.length);
              let validRg = true;
              for (let qi = 0; qi < rawRg.length; qi++) {
                const pt = rawRg[qi];
                if (_mmStrictLen(pt) < 2) { validRg = false; break; }
                const lon = pt[0], lat = pt[1];
                if (typeof lon !== "number" || !Number.isFinite(lon) || typeof lat !== "number" || !Number.isFinite(lat)) {
                  validRg = false;
                  break;
                }
                cleanRg[qi] = [lon, lat];
              }
              if (validRg) geoRegionPolys.push(cleanRg);
            }
          }
          break;
        }
      }
    }
    if (cleanDongPolys && cleanDongPolys.length) {
      cleanDongPolys.forEach((dp) => dp.polys.forEach((ring) => ring.forEach((pt) => extend(pt[0], pt[1]))));
    } else if (geoRegionPolys.length) {
      geoRegionPolys.forEach((rg) => rg.forEach((pt) => extend(pt[0], pt[1])));
    }
    allComplexes.forEach((item) => extend(item.cx.lon, item.cx.lat));
    if (minLon >= maxLon) {
      const c = allComplexes[0] ? [allComplexes[0].cx.lon, allComplexes[0].cx.lat] : [127.0, 37.5];
      minLon = c[0] - 0.015; maxLon = c[0] + 0.015;
      minLat = c[1] - 0.012; maxLat = c[1] + 0.012;
    }
    // Enforce safe minimum span while filling the minimap frame generously!
    const lonSpan = Math.max(0.024, maxLon - minLon);
    const latSpan = Math.max(0.017, maxLat - minLat);
    const midLon = (minLon + maxLon) / 2;
    const midLat = (minLat + maxLat) / 2;
    const padLon = lonSpan * 0.08;
    const padLat = latSpan * 0.10;
    const effMinLon = midLon - lonSpan / 2 - padLon;
    const effMaxLon = midLon + lonSpan / 2 + padLon;
    const effMinLat = midLat - latSpan / 2 - padLat;
    const effMaxLat = midLat + latSpan / 2 + padLat;

    const spanX = (effMaxLon - effMinLon) * COS_LAT;
    const spanY = effMaxLat - effMinLat;
    const sc = Math.min((W - 18) / spanX, (H - 18) / spanY);
    const ox = (W - spanX * sc) / 2;
    const oy = (H - spanY * sc) / 2;
    const proj = (lon, lat) => [
      ox + (lon - effMinLon) * COS_LAT * sc,
      oy + (effMaxLat - lat) * sc,
    ];

    // gInner가 svg.children[1]을 유지하면서 확대·이동(transform)을 담당하고, <svg> viewBox가 안전하게 클리핑!
    const gInner = svgEl("g", { class: "re-mm-viewport" });

    const mmPolyToD = (polys) => {
      let d = "";
      (polys || []).forEach((ring) => {
        ring.forEach((pt, idx) => {
          const [x, y] = proj(pt[0], pt[1]);
          if (!Number.isFinite(x) || !Number.isFinite(y)) throw new Error("INVALID_DONG_PATH_D");
          d += (idx === 0 ? "M" : "L") + x.toFixed(2) + "," + y.toFixed(2);
        });
        d += "Z";
      });
      return d;
    };

    function svgPipRing(x, y, ring) {
      let inside = false;
      for (let i = 0; i < ring.length - 1; i++) {
        const x1 = ring[i][0], y1 = ring[i][1];
        const x2 = ring[i + 1][0], y2 = ring[i + 1][1];
        if (((y1 > y) !== (y2 > y)) && (x < ((x2 - x1) * (y - y1)) / (y2 - y1 + 1e-18) + x1)) {
          inside = !inside;
        }
      }
      return inside;
    }
    function svgPipPolys(x, y, polys) {
      if (!polys || !polys.length) return true;
      for (let i = 0; i < polys.length; i++) {
        if (svgPipRing(x, y, polys[i])) return true;
      }
      return false;
    }

    function mmPolyBBoxAndArea(polys) {
      let bx0 = 9999, bx1 = -9999, by0 = 9999, by1 = -9999, area = 0;
      (polys || []).forEach((ring) => {
        for (let i = 0; i < ring.length; i++) {
          const pt = ring[i];
          if (pt[0] < bx0) bx0 = pt[0];
          if (pt[0] > bx1) bx1 = pt[0];
          if (pt[1] < by0) by0 = pt[1];
          if (pt[1] > by1) by1 = pt[1];
          if (i < ring.length - 1) {
            const nxt = ring[i + 1];
            area += pt[0] * nxt[1] - nxt[0] * pt[1];
          }
        }
      });
      return { minX: bx0, maxX: bx1, minY: by0, maxY: by1, cx: (bx0 + bx1) / 2, cy: (by0 + by1) / 2, area: Math.abs(area) * 0.5, w: bx1 - bx0, h: by1 - by0 };
    }

    function mmEdgeDistSq(px, py, polys) {
      let best = 1e18;
      for (let pi = 0; pi < polys.length; pi++) {
        const ring = polys[pi];
        for (let i = 0; i < ring.length - 1; i++) {
          const x1 = ring[i][0], y1 = ring[i][1];
          const x2 = ring[i + 1][0], y2 = ring[i + 1][1];
          const dx = x2 - x1, dy = y2 - y1;
          const lenSq = dx * dx + dy * dy;
          let t = lenSq > 1e-12 ? ((px - x1) * dx + (py - y1) * dy) / lenSq : 0;
          if (t < 0) t = 0;
          else if (t > 1) t = 1;
          const cx = x1 + t * dx, cy = y1 + t * dy;
          const dSq = (px - cx) * (px - cx) + (py - cy) * (py - cy);
          if (dSq < best) best = dSq;
        }
      }
      return best;
    }

    function mmInteriorPoint(polys, bb, fx, fy) {
      if (!polys || !polys.length) return [fx, fy];
      const span = Math.max(1, Math.min(bb.w, bb.h));
      if (svgPipPolys(fx, fy, polys) && mmEdgeDistSq(fx, fy, polys) >= (span * 0.16) * (span * 0.16)) {
        return [fx, fy];
      }
      let best = svgPipPolys(fx, fy, polys) ? [fx, fy] : null;
      let bestDistSq = best ? mmEdgeDistSq(best[0], best[1], polys) : -1;
      const steps = 9;
      for (let ix = 1; ix < steps; ix++) {
        const gx = bb.minX + (bb.w * ix) / steps;
        for (let iy = 1; iy < steps; iy++) {
          const gy = bb.minY + (bb.h * iy) / steps;
          if (!svgPipPolys(gx, gy, polys)) continue;
          const dSq = mmEdgeDistSq(gx, gy, polys);
          if (dSq > bestDistSq) {
            bestDistSq = dSq;
            best = [gx, gy];
          }
        }
      }
      return best || [fx, fy];
    }

    function mmInteriorAnchors(polys, bb, primaryPt) {
      const out = [primaryPt];
      if (!polys || !polys.length || bb.w <= 0.5 || bb.h <= 0.5) return out;
      const chords = [];
      const rows = 7, cols = 20;
      for (let r = 1; r < rows; r++) {
        const y = bb.minY + (bb.h * r) / rows;
        let runStart = -1;
        for (let c = 0; c <= cols; c++) {
          const x = bb.minX + (bb.w * c) / cols;
          const inside = c < cols && svgPipPolys(x, y, polys);
          if (inside && runStart < 0) runStart = c;
          if (!inside && runStart >= 0) {
            const midX = bb.minX + (bb.w * (runStart + c - 1) * 0.5) / cols;
            const runW = ((c - runStart) * bb.w) / cols;
            if (svgPipPolys(midX, y, polys)) chords.push({ x: midX, y, w: runW });
            runStart = -1;
          }
        }
      }
      chords.sort((a, b) => b.w - a.w);
      for (let i = 0; i < chords.length && out.length < 5; i++) {
        const ch = chords[i];
        if (!out.some((p) => Math.hypot(p[0] - ch.x, p[1] - ch.y) < Math.min(bb.w, bb.h) * 0.16)) {
          out.push([ch.x, ch.y]);
        }
      }
      return out;
    }

    function mmRectInsidePolys(wx, wyBaseline, wWorld, fsWorld, polys, txt, zoomK) {
      if (!polys || !polys.length) return true;
      const minClear = Math.max(1.5 / Math.max(0.5, zoomK || 1), fsWorld * 0.14);
      const minClearSq = minClear * minClear;
      const halfW = wWorld * 0.54;
      const xs = [wx - halfW, wx - halfW * 0.66, wx - halfW * 0.33, wx, wx + halfW * 0.33, wx + halfW * 0.66, wx + halfW];
      const ys = [wyBaseline - fsWorld * 0.94, wyBaseline - fsWorld * 0.44, wyBaseline + fsWorld * 0.18];
      for (let yi = 0; yi < ys.length; yi++) {
        for (let xi = 0; xi < xs.length; xi++) {
          if (!svgPipPolys(xs[xi], ys[yi], polys)) return false;
          if (mmEdgeDistSq(xs[xi], ys[yi], polys) < minClearSq) return false;
        }
      }
      if (txt) {
        const chars = Array.from(String(txt));
        const advs = chars.map((ch) => {
          const c = ch.charCodeAt(0);
          return c > 0x2e80 ? fsWorld * 1.08 : ch === " " ? fsWorld * 0.32 : fsWorld * 0.70;
        });
        let totW = 0;
        for (let i = 0; i < advs.length; i++) totW += advs[i];
        let curX = wx - totW / 2;
        for (let i = 0; i < chars.length; i++) {
          const cw = advs[i];
          const ch = chars[i];
          const leftX = curX + cw * 0.02;
          const midX = curX + cw * 0.5;
          const rightX = curX + cw * 0.98;
          curX += cw;
          if (!ch.trim()) continue;
          for (let yi = 0; yi < ys.length; yi++) {
            const y = ys[yi];
            if (!svgPipPolys(leftX, y, polys) || !svgPipPolys(midX, y, polys) || !svgPipPolys(rightX, y, polys)) {
              return false;
            }
            if (
              mmEdgeDistSq(leftX, y, polys) < minClearSq ||
              mmEdgeDistSq(midX, y, polys) < minClearSq ||
              mmEdgeDistSq(rightX, y, polys) < minClearSq
            ) {
              return false;
            }
          }
        }
      }
      return true;
    }

    function mmClipEdge(pts, isIn, xsect) {
      const out = [];
      const n = pts.length;
      if (!n) return out;
      let prev = pts[n - 1];
      let prevIn = isIn(prev);
      for (let i = 0; i < n; i++) {
        const cur = pts[i];
        const curIn = isIn(cur);
        if (curIn) {
          if (!prevIn) out.push(xsect(prev, cur));
          out.push(cur);
        } else if (prevIn) {
          out.push(xsect(prev, cur));
        }
        prev = cur;
        prevIn = curIn;
      }
      return out;
    }

    function mmClippedArea(ring, r) {
      if (!ring || ring.length < 3) return 0;
      let pts = ring;
      if (pts.length > 1 && pts[0][0] === pts[pts.length - 1][0] && pts[0][1] === pts[pts.length - 1][1]) {
        pts = pts.slice(0, -1);
      }
      if (pts.length < 3) return 0;
      pts = mmClipEdge(pts, (p) => p[0] >= r.minX, (a, b) => {
        const t = (r.minX - a[0]) / (b[0] - a[0] || 1e-18);
        return [r.minX, a[1] + t * (b[1] - a[1])];
      });
      if (pts.length < 3) return 0;
      pts = mmClipEdge(pts, (p) => p[0] <= r.maxX, (a, b) => {
        const t = (r.maxX - a[0]) / (b[0] - a[0] || 1e-18);
        return [r.maxX, a[1] + t * (b[1] - a[1])];
      });
      if (pts.length < 3) return 0;
      pts = mmClipEdge(pts, (p) => p[1] >= r.minY, (a, b) => {
        const t = (r.minY - a[1]) / (b[1] - a[1] || 1e-18);
        return [a[0] + t * (b[0] - a[0]), r.minY];
      });
      if (pts.length < 3) return 0;
      pts = mmClipEdge(pts, (p) => p[1] <= r.maxY, (a, b) => {
        const t = (r.maxY - a[1]) / (b[1] - a[1] || 1e-18);
        return [a[0] + t * (b[0] - a[0]), r.maxY];
      });
      if (pts.length < 3) return 0;
      let area2 = 0;
      for (let i = 0; i < pts.length; i++) {
        const nxt = pts[(i + 1) % pts.length];
        area2 += pts[i][0] * nxt[1] - nxt[0] * pts[i][1];
      }
      return Math.abs(area2) * 0.5;
    }

    function mmPolysIntersectRect(polys, bbox, r) {
      if (!polys || !polys.length) return false;
      if (bbox && (bbox.maxX <= r.minX || bbox.minX >= r.maxX || bbox.maxY <= r.minY || bbox.minY >= r.maxY)) return false;
      let totalArea = 0;
      for (let pi = 0; pi < polys.length; pi++) {
        totalArea += mmClippedArea(polys[pi], r);
        if (totalArea > 1e-6) return true;
      }
      return false;
    }

    function mmVisibleViewBoxRect() {
      const rect = typeof svg.getBoundingClientRect === "function" ? svg.getBoundingClientRect() : null;
      if (rect && rect.width > 10 && rect.height > 10) {
        const s = Math.min(rect.width / W, rect.height / H);
        if (s > 0.01) {
          const visW = rect.width / s;
          const visH = rect.height / s;
          return { minX: (W - visW) / 2, maxX: (W + visW) / 2, minY: (H - visH) / 2, maxY: (H + visH) / 2 };
        }
      }
      return { minX: 0, maxX: W, minY: 0, maxY: H };
    }

    // 1. Dong polygons (Seoul 25구 + Gyeonggi 42시·구) + SVG-space polygon capture for containment-safe pin repulsion!
    const svgDongPolys = [];
    const dongPathItems = [];
    let svgRegPolys = null;
    let statusTextEl = null;
    const defaultStatusLabel = (() => {
      if (state && state.selectedComplexName) {
        const hit = allComplexes.find((x) => x.cx.name === state.selectedComplexName);
        if (hit) {
          return `${hit.cx.name} · ${hit.dongName} · 추정 ${Number(hit.cx.sale_eok).toFixed(1)}억 (전세 ${Number(hit.cx.jeonse_eok).toFixed(1)}억)`;
        }
      }
      if (activeDongName && dongByName[activeDongName]) {
        const ad = dongByName[activeDongName];
        return `${ad.name} · 추정 ${Number(ad.sale_eok).toFixed(1)}억 · 단지 ${(ad.complexes || []).length}곳`;
      }
      const dCnt = cleanDongPolys && cleanDongPolys.length ? `${cleanDongPolys.length}개 행정동 · ` : "";
      return `${detail.name} · ${dCnt}대표 단지 ${allComplexes.length}곳 — 동·핀에 올리거나 클릭`;
    })();
    const setMmStatus = (msg) => {
      if (statusTextEl) statusTextEl.textContent = msg || defaultStatusLabel;
    };
    let peekPolyEl = null;
    let peekDongMsg = (state && state.peekDongKb === detail.kb_code && state.peekDongMsg) ? state.peekDongMsg : null;
    let syncMmStationVisibility = null;
    const activeBaseStatus = () => peekDongMsg || defaultStatusLabel;
    const clearPeekState = () => {
      if (peekPolyEl) {
        if (peekPolyEl.classList) peekPolyEl.classList.remove("is-peek");
        peekPolyEl.setAttribute("aria-pressed", "false");
        peekPolyEl = null;
      }
      peekDongMsg = null;
      if (state) {
        state.peekDongKb = null;
        state.peekDongName = null;
        state.peekDongMsg = null;
        state.clearActivePeek = null;
      }
      if (typeof syncMmStationVisibility === "function") syncMmStationVisibility();
    };
    const setPeekState = (el, key, msg) => {
      clearPeekState();
      if (el && el.classList) el.classList.add("is-peek");
      if (el) el.setAttribute("aria-pressed", "true");
      peekPolyEl = el;
      peekDongMsg = msg;
      if (state) {
        state.peekDongKb = detail.kb_code;
        state.peekDongName = key;
        state.peekDongMsg = msg;
        state.clearActivePeek = () => {
          clearPeekState();
          setMmStatus(defaultStatusLabel);
        };
      }
      if (typeof syncMmStationVisibility === "function") syncMmStationVisibility();
    };

    if (cleanDongPolys && cleanDongPolys.length) {
      cleanDongPolys.forEach((dp) => {
        // P1-03 + R2-P1-07 (R4) + R17-P2-04: 순수 스냅샷(cleanDongPolys)만으로 SVG path·내부점·클립을 일괄 구성!
        const matchedName = adminMap[dp.name] || null;
        const projPolys = dp.polys.map((ring) =>
          ring.map((pt) => {
            const p_ = proj(pt[0], pt[1]);
            return [Number(p_[0].toFixed(2)), Number(p_[1].toFixed(2))];
          })
        );
        const bb = mmPolyBBoxAndArea(projPolys);
        let initX = bb.cx, initY = bb.cy;
        if (Array.isArray(dp.centroid) && dp.centroid.length >= 2) {
          const cp = proj(dp.centroid[0], dp.centroid[1]);
          if (svgPipPolys(cp[0], cp[1], projPolys)) {
            initX = cp[0];
            initY = cp[1];
          }
        }
        const [lx, ly] = mmInteriorPoint(projPolys, bb, initX, initY);
        const anchors = mmInteriorAnchors(projPolys, bb, [lx, ly]);
        svgDongPolys.push({ name: dp.name, matchedName, polys: projPolys, rawPolys: dp.polys, lx, ly, anchors, area: bb.area });
        const isAct = Boolean(activeDongName && matchedName === activeDongName);
        const cls = "re-dong-poly" + (matchedName ? " has-data" : "") + (isAct ? " active" : "");
        const dPathStr = mmPolyToD(dp.polys);
        if (!/^M-?\d/.test(dPathStr) || /NaN|Infinity|undefined/.test(dPathStr)) throw new Error("INVALID_DONG_PATH_D");
        const p = svgEl("path", {
          d: dPathStr,
          class: cls,
          "data-admin-dong": dp.name,
          tabindex: "0",
          role: "button",
          "aria-pressed": isAct ? "true" : "false",
          "aria-label": matchedName ? `${dp.name} (${matchedName} 보기)` : `${dp.name} (${detail.name} 인접 행정동 확인)`,
        });
        const dongInfo = matchedName ? dongByName[matchedName] : null;
        const hoverMsg = dongInfo
          ? `${dp.name} · ${matchedName} · 추정 ${Number(dongInfo.sale_eok).toFixed(1)}억 (전세 ${Number(dongInfo.jeonse_eok).toFixed(1)}억)`
          : `${dp.name} · ${detail.name} 인접 행정동 (대표 동 탭·핀 참고)`;
        landClip.appendChild(svgEl("path", { d: dPathStr }));
        p.appendChild(svgEl("title", null, matchedName ? `${dp.name} → ${matchedName}` : `${dp.name} (${detail.name})`));
        p.addEventListener("mouseenter", () => setMmStatus(hoverMsg));
        p.addEventListener("mouseleave", () => setMmStatus(activeBaseStatus()));
        p.addEventListener("focus", () => setMmStatus(hoverMsg));
        p.addEventListener("blur", () => setMmStatus(activeBaseStatus()));
        if (matchedName) {
          const onPick = (ev) => {
            if (svg.getAttribute("data-mm-dragging") === "1") return;
            clearPeekState();
            let targetMatched = matchedName;
            let focusDongName = dp.name;
            if (ev && ev.type === "click") {
              const nowTs = Date.now();
              const cxEv = Number(ev.clientX);
              const cyEv = Number(ev.clientY);
              const hasPt = Number.isFinite(cxEv) && Number.isFinite(cyEv);
              const prevClick = state && state._lastDongPolyClick;
              const sameShiftedPt = Boolean(
                prevClick && prevClick.viewportShifted === true &&
                hasPt &&
                Number.isFinite(prevClick.clientX) && Number.isFinite(prevClick.clientY) &&
                Math.hypot(cxEv - prevClick.clientX, cyEv - prevClick.clientY) <= 10
              );
              const isQuickSecond = Boolean(
                prevClick &&
                prevClick.kb === initialKb &&
                (nowTs - prevClick.at) <= 420 &&
                (prevClick.name === dp.name || sameShiftedPt)
              );
              if (state) {
                const preView = state.mmView && state.mmView.kb === initialKb ? state.mmView : null;
                state._lastDongPolyClick = isQuickSecond
                  ? null
                  : {
                      kb: initialKb,
                      name: dp.name,
                      matchedName,
                      wx: lx,
                      wy: ly,
                      clientX: hasPt ? cxEv : null,
                      clientY: hasPt ? cyEv : null,
                      preK: preView && Number.isFinite(preView.k) ? preView.k : 1,
                      preTx: preView && Number.isFinite(preView.tx) ? preView.tx : 0,
                      preTy: preView && Number.isFinite(preView.ty) ? preView.ty : 0,
                      viewportShifted: false,
                      at: nowTs,
                    };
                if (isQuickSecond) {
                  // R30-02 + R31-04: 실제 뷰포트 이동(자동 패닝)이 발생한 경우에만 동일 화면 좌표 다른 동을 더블클릭(1× 리셋)으로 인식!
                  const usePrev = sameShiftedPt && prevClick.name !== dp.name;
                  state._autoZoomDongDbl = { wx: usePrev ? prevClick.wx : lx, wy: usePrev ? prevClick.wy : ly };
                  if (usePrev && prevClick.matchedName) {
                    targetMatched = prevClick.matchedName;
                    focusDongName = prevClick.name;
                  }
                }
              }
            } else if (state) {
              // R30-02: 키보드 Enter/Space 활성화는 마우스 더블클릭 타이머를 오염시키지 않음
              state._lastDongPolyClick = null;
            }
            const livePolys = state && typeof state.getActiveDrawerDongs === "function" && initialKb ? state.getActiveDrawerDongs(initialKb) : seoulDongPolys;
            selectDongInDrawer(detail, livePolys, targetMatched, null, false, { type: "dongPoly", name: focusDongName }, initialKb);
          };
          p.addEventListener("click", onPick);
          p.addEventListener("keydown", (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); onPick(ev); } });
        } else {
          // P1-07 + P1-C: 미매칭 인접 행정동 키보드 포커스·Enter/Space 토글·드로어 수준 상태 영구 유지(확대 시 보존·어디서든 첫 Escape 해제)!
          const peekKey = `dong:${dp.name}`;
          if (state && state.peekDongKb === detail.kb_code && state.peekDongName === peekKey) {
            setPeekState(p, peekKey, hoverMsg);
          }
          const onTogglePeek = (ev) => {
            if (svg.getAttribute("data-mm-dragging") === "1") return;
            // R30-02 + R31-03 + R31-04: 실제 뷰포트 이동(자동 패닝) 직후 동일 커서 좌표에 미매칭 인접 동이 들어온 경우에만 더블클릭 리셋, 미매칭 키보드 활성화 시 타이머 즉시 초기화!
            if (ev && ev.type === "click") {
              const nowTs = Date.now();
              const cxEv = Number(ev.clientX);
              const cyEv = Number(ev.clientY);
              const prevClick = state && state._lastDongPolyClick;
              if (
                prevClick &&
                prevClick.kb === initialKb &&
                prevClick.matchedName &&
                prevClick.viewportShifted === true &&
                (nowTs - prevClick.at) <= 420 &&
                Number.isFinite(cxEv) && Number.isFinite(cyEv) &&
                Number.isFinite(prevClick.clientX) && Number.isFinite(prevClick.clientY) &&
                Math.hypot(cxEv - prevClick.clientX, cyEv - prevClick.clientY) <= 10
              ) {
                clearPeekState();
                state._lastDongPolyClick = null;
                state._autoZoomDongDbl = { wx: prevClick.wx, wy: prevClick.wy };
                const livePolys = state && typeof state.getActiveDrawerDongs === "function" && initialKb ? state.getActiveDrawerDongs(initialKb) : seoulDongPolys;
                selectDongInDrawer(detail, livePolys, prevClick.matchedName, null, false, { type: "dongPoly", name: prevClick.name }, initialKb);
                return;
              }
              if (state) state._lastDongPolyClick = null;
            } else if (state) {
              state._lastDongPolyClick = null;
            }
            const willPeek = !(peekPolyEl === p);
            if (willPeek) setPeekState(p, peekKey, hoverMsg);
            else clearPeekState();
            setMmStatus(activeBaseStatus());
          };
          p.addEventListener("click", onTogglePeek);
          p.addEventListener("keydown", (ev) => {
            if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); onTogglePeek(ev); }
            else if (ev.key === "Escape" && peekPolyEl === p) {
              ev.preventDefault();
              if (typeof ev.stopPropagation === "function") ev.stopPropagation();
              clearPeekState();
              setMmStatus(defaultStatusLabel);
            }
          });
        }
        dongPathItems.push({ el: p, bbox: bb, polys: projPolys });
        gInner.appendChild(p);
      });
    } else if (geoRegionPolys.length) {
      svgRegPolys = geoRegionPolys.map((ring) =>
        ring.map((pt) => {
          const p_ = proj(pt[0], pt[1]);
          return [Number(p_[0].toFixed(2)), Number(p_[1].toFixed(2))];
        })
      );
      const regD = polyToD(geoRegionPolys, proj);
      landClip.appendChild(svgEl("path", { d: regD }));
      gInner.appendChild(
        svgEl("path", {
          d: regD,
          class: "re-dong-poly active",
          opacity: "0.65",
        })
      );
    }

    const mmOverlayClipId = landClip.children.length ? "url(#re-mm-land-clip)" : "url(#re-mm-clip)";
    const mmLandClipRings = [];
    if (mmOverlayClipId === "url(#re-mm-land-clip)") {
      const landSources = svgDongPolys.length ? svgDongPolys.map((dp) => dp.polys) : (svgRegPolys ? [svgRegPolys] : []);
      for (let si = 0; si < landSources.length; si++) {
        const polys = landSources[si] || [];
        for (let pi = 0; pi < polys.length; pi++) {
          const ring = polys[pi];
          if (!ring || ring.length < 4) continue;
          let minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9;
          for (let ri = 0; ri < ring.length; ri++) {
            const rx = ring[ri][0], ry = ring[ri][1];
            if (rx < minX) minX = rx;
            if (rx > maxX) maxX = rx;
            if (ry < minY) minY = ry;
            if (ry > maxY) maxY = ry;
          }
          mmLandClipRings.push({ ring, minX, maxX, minY, maxY });
        }
      }
    }
    function mmDiskIntersectsLandInRect(cx, cy, rWorld, rect) {
      if (!(rWorld > 0) || !mmLandClipRings.length) return false;
      if (rect.maxX <= rect.minX || rect.maxY <= rect.minY) return false;
      const qx = Math.max(rect.minX, Math.min(rect.maxX, cx));
      const qy = Math.max(rect.minY, Math.min(rect.maxY, cy));
      const dToRect = Math.hypot(cx - qx, cy - qy);
      if (dToRect >= rWorld) return false;
      // U = B((cx,cy), rWorld) ∩ int(rect)는 공집합이 아닌 볼록 열린집합 → 내부 대표점 w ∈ U 확보!
      const eps = Math.min(1e-4, (rWorld - dToRect) * 0.25, (rect.maxX - rect.minX) * 0.25, (rect.maxY - rect.minY) * 0.25);
      const wx = qx <= rect.minX ? rect.minX + eps : qx >= rect.maxX ? rect.maxX - eps : qx;
      const wy = qy <= rect.minY ? rect.minY + eps : qy >= rect.maxY ? rect.maxY - eps : qy;
      const rSq = rWorld * rWorld;
      const dMinX = Math.max(rect.minX, cx - rWorld);
      const dMaxX = Math.min(rect.maxX, cx + rWorld);
      const dMinY = Math.max(rect.minY, cy - rWorld);
      const dMaxY = Math.min(rect.maxY, cy + rWorld);
      for (let ri = 0; ri < mmLandClipRings.length; ri++) {
        const item = mmLandClipRings[ri];
        if (item.maxX < dMinX || item.minX > dMaxX || item.maxY < dMinY || item.minY > dMaxY) continue;
        const ring = item.ring;
        if (svgPipRing(wx, wy, ring)) return true;
        // Liang-Barsky로 선분 ∩ int(rect) 정밀 클리핑 후 열린 원반 교차 판정(Sutherland-Hodgman 허위 브리지 0건!)
        for (let ei = 0; ei < ring.length - 1; ei++) {
          const x1 = ring[ei][0], y1 = ring[ei][1];
          const x2 = ring[ei + 1][0], y2 = ring[ei + 1][1];
          const dx = x2 - x1, dy = y2 - y1;
          let t0 = 0, t1 = 1;
          const p0 = -dx, q0 = x1 - rect.minX;
          const p1 = dx, q1 = rect.maxX - x1;
          const p2 = -dy, q2 = y1 - rect.minY;
          const p3 = dy, q3 = rect.maxY - y1;
          const ps = [p0, p1, p2, p3];
          const qs = [q0, q1, q2, q3];
          let ok = true;
          for (let ci = 0; ci < 4; ci++) {
            const pv = ps[ci], qv = qs[ci];
            if (Math.abs(pv) < 1e-12) {
              if (qv < 0) { ok = false; break; }
            } else {
              const rv = qv / pv;
              if (pv < 0) { if (rv > t1) { ok = false; break; } if (rv > t0) t0 = rv; }
              else { if (rv < t0) { ok = false; break; } if (rv < t1) t1 = rv; }
            }
          }
          if (!ok || t1 <= t0) continue;
          const tm = (t0 + t1) * 0.5;
          const mx = x1 + tm * dx, my = y1 + tm * dy;
          if (mx <= rect.minX || mx >= rect.maxX || my <= rect.minY || my >= rect.maxY) continue;
          const ax = x1 + t0 * dx, ay = y1 + t0 * dy;
          const bx = x1 + t1 * dx, by = y1 + t1 * dy;
          const sdx = bx - ax, sdy = by - ay;
          const slenSq = sdx * sdx + sdy * sdy;
          let u = slenSq > 1e-18 ? ((cx - ax) * sdx + (cy - ay) * sdy) / slenSq : 0;
          if (u < 0) u = 0;
          else if (u > 1) u = 1;
          const px = ax + u * sdx, py = ay + u * sdy;
          if ((cx - px) * (cx - px) + (cy - py) * (cy - py) < rSq) return true;
        }
      }
      return false;
    }

    // 2. Smooth 2-pass intersecting rivers & streams (한강·7개 지천 — 자치구 윤곽 내부로 깔끔 클리핑!)
    const mmGeoRivers = _mmGeoSrc ? _mmCopyArr(_mmGeoSrc.rivers) : [];
    if (mmGeoRivers.length) {
      const mLonPad = lonSpan * 0.25, mLatPad = latSpan * 0.25;
      const hitRivers = [];
      mmGeoRivers.forEach((rv) => {
        if (!rv || typeof rv !== "object") return;
        const coords = _mmCopyArr(rv.coords);
        if (coords.some((c) => c[0] >= effMinLon - mLonPad && c[0] <= effMaxLon + mLonPad && c[1] >= effMinLat - mLatPad && c[1] <= effMaxLat + mLatPad)) {
          hitRivers.push({ kind: rv.kind, coords });
        }
      });
      if (hitRivers.length) {
        const sortedRvs = hitRivers.slice().sort((a, b) => (a.kind === "main" ? 1 : 0) - (b.kind === "main" ? 1 : 0));
        const gMmRivers = svgEl("g", { class: "re-mm-rivers", "clip-path": mmOverlayClipId });
        sortedRvs.forEach((rv) => {
          const isMain = rv.kind === "main";
          gMmRivers.appendChild(
            svgEl("path", {
              d: mmSmoothLineToD(rv.coords, proj),
              class: "re-river-halo",
              "stroke-width": isMain ? "8.5" : "5.2",
              opacity: "0.86",
            })
          );
        });
        sortedRvs.forEach((rv) => {
          const isMain = rv.kind === "main";
          gMmRivers.appendChild(
            svgEl("path", {
              d: mmSmoothLineToD(rv.coords, proj),
              class: "re-river-core",
              "stroke-width": isMain ? "5.8" : "3.1",
              opacity: isMain ? "0.78" : "0.72",
            })
          );
        });
        gInner.appendChild(gMmRivers);
      }
    }

    // 2b. Intersecting subway & GTX tracks + station dots inside minimap (자치구 윤곽 내부로 깔끔 클리핑!)
    const mmStationDots = [];
    const mmGeoSubLines = _mmGeoSrc ? _mmCopyArr(_mmGeoSrc.subway_lines) : [];
    if (mmGeoSubLines.length) {
      const sLonPad = lonSpan * 0.12, sLatPad = latSpan * 0.12;
      const gMmSub = svgEl("g", { class: "re-mm-subway", "clip-path": mmOverlayClipId });
      const gMmSubCase = svgEl("g");
      const gMmSubCore = svgEl("g");
      const gMmSubDots = svgEl("g");
      let anySub = false;
      const isInsideDistrict = (px, py) => {
        if (svgDongPolys.length) return svgDongPolys.some((dp) => svgPipPolys(px, py, dp.polys));
        if (svgRegPolys) return svgPipPolys(px, py, svgRegPolys);
        return true;
      };
      const mmSegHitsBox = (x1, y1, x2, y2, bMinX, bMinY, bMaxX, bMaxY) => {
        let t0 = 0, t1 = 1;
        const dx = x2 - x1, dy = y2 - y1;
        const checks = [
          [-dx, x1 - bMinX],
          [dx, bMaxX - x1],
          [-dy, y1 - bMinY],
          [dy, bMaxY - y1],
        ];
        for (let ci = 0; ci < 4; ci++) {
          const p_ = checks[ci][0], q_ = checks[ci][1];
          if (Math.abs(p_) < 1e-12) {
            if (q_ < 0) return false;
          } else {
            const r_ = q_ / p_;
            if (p_ < 0) { if (r_ > t1) return false; if (r_ > t0) t0 = r_; }
            else { if (r_ < t0) return false; if (r_ < t1) t1 = r_; }
          }
        }
        return t0 <= t1;
      };
      const bMinLon = effMinLon - sLonPad, bMaxLon = effMaxLon + sLonPad;
      const bMinLat = effMinLat - sLatPad, bMaxLat = effMaxLat + sLatPad;
      mmGeoSubLines.forEach((line) => {
        if (!line || typeof line !== "object") return;
        const sts = _mmCopyArr(line.stations);
        // P1-05: 역 좌표 포함뿐 아니라 구역을 관통하는 선분(예: 수원 장안구 1호선 금정-수원 구간) 교차까지 정밀 판정!
        let hasHit = sts.some((st) => st[1] >= bMinLon && st[1] <= bMaxLon && st[2] >= bMinLat && st[2] <= bMaxLat);
        if (!hasHit) {
          for (let si = 0; si < sts.length - 1; si++) {
            if (mmSegHitsBox(sts[si][1], sts[si][2], sts[si + 1][1], sts[si + 1][2], bMinLon, bMinLat, bMaxLon, bMaxLat)) {
              hasHit = true;
              break;
            }
          }
        }
        if (!hasHit) return;
        anySub = true;
        const coords = sts.map((st) => [st[1], st[2]]);
        const dLine = lineToD(coords, proj);
        gMmSubCase.appendChild(svgEl("path", { d: dLine, class: "re-mm-sub-casing" }));
        gMmSubCore.appendChild(svgEl("path", { d: dLine, class: "re-mm-sub-line", stroke: line.color || "#64748B" }));
        const seenLineSt = new Set();
        sts.forEach((st) => {
          if (st[1] < effMinLon || st[1] > effMaxLon || st[2] < effMinLat || st[2] > effMaxLat) return;
          const pt = proj(st[1], st[2]);
          if (!isInsideDistrict(pt[0], pt[1])) return;
          const disp = String(st[0] || "").endsWith("역") || String(st[0] || "").includes("(") ? st[0] : `${st[0]}역`;
          const stMsg = `🚇 ${line.name} ${disp}`;
          const stKey = `st:${line.id}:${disp}`;
          // P2: 2호선 순환선 폐합 종점(시청역) 등 동일 노선 내 중복 역 버튼 생성 차단 (폐합 선로는 유지)!
          if (seenLineSt.has(stKey)) return;
          seenLineSt.add(stKey);
          const dot = svgEl("circle", {
            cx: pt[0].toFixed(2),
            cy: pt[1].toFixed(2),
            r: "1.65",
            class: "re-mm-station-dot",
            stroke: line.color || "#475569",
            tabindex: "0",
            role: "button",
            "aria-pressed": "false",
            "aria-label": `${line.name} ${disp} 위치 확인`,
            "data-mm-station": disp,
          });
          dot.appendChild(svgEl("title", null, `${line.name} ${disp}`));
          if (state && state.peekDongKb === detail.kb_code && state.peekDongName === stKey) {
            setPeekState(dot, stKey, stMsg);
          }
          const onToggleSt = (ev) => {
            if (svg.getAttribute("data-mm-dragging") === "1") return;
            if (ev && ev.stopPropagation) ev.stopPropagation();
            const willPeek = !(peekPolyEl === dot);
            if (willPeek) setPeekState(dot, stKey, stMsg);
            else clearPeekState();
            setMmStatus(activeBaseStatus());
          };
          dot.addEventListener("mouseenter", () => setMmStatus(stMsg));
          dot.addEventListener("mouseleave", () => setMmStatus(activeBaseStatus()));
          dot.addEventListener("focus", () => {
            setMmStatus(stMsg);
            if (typeof syncMmStationVisibility === "function") syncMmStationVisibility();
          });
          dot.addEventListener("blur", () => {
            setMmStatus(activeBaseStatus());
            if (typeof syncMmStationVisibility === "function") syncMmStationVisibility();
          });
          dot.addEventListener("click", onToggleSt);
          dot.addEventListener("keydown", (ev) => {
            if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); onToggleSt(ev); }
            else if (ev.key === "Escape" && peekPolyEl === dot) {
              ev.preventDefault();
              if (typeof ev.stopPropagation === "function") ev.stopPropagation();
              clearPeekState();
              setMmStatus(defaultStatusLabel);
            }
          });
          gMmSubDots.appendChild(dot);
          mmStationDots.push({ dot, x: pt[0], y: pt[1] });
        });
      });
      if (anySub) {
        gMmSub.appendChild(gMmSubCase);
        gMmSub.appendChild(gMmSubCore);
        gMmSub.appendChild(gMmSubDots);
        gInner.appendChild(gMmSub);
      }
    }

    // 3. R2-P1-07 + R2-P2-04 (R4): 개별 행정동 원경계(단일 폴리곤) 내부 엄격 제약 + 결정적 반발(동 선택 시 흔들림 0) → 130/130 개별 행정동 일치 & 0쌍 < 12!
    const pinItems = allComplexes.map((item, idx) => {
      const pt = proj(item.cx.lon, item.cx.lat);
      const origX = Math.max(14, Math.min(W - 14, pt[0]));
      const origY = Math.max(16, Math.min(H - 14, pt[1]));
      const isActiveDong = !activeDongName || item.dongName === activeDongName;
      const isSelectedCx = Boolean(state.selectedComplexName && state.selectedComplexName === item.cx.name);
      let allowed = null;
      if (svgDongPolys.length) {
        // 원좌표가 속한 정확한 단일 행정동 폴리곤 내부로 엄격 제한!
        const homeDp = svgDongPolys.find((dp) => svgPipPolys(origX, origY, dp.polys));
        if (homeDp) {
          allowed = homeDp.polys;
        } else {
          allowed = [];
          svgDongPolys.forEach((dp) => {
            if (dp.matchedName === item.dongName) {
              dp.polys.forEach((ring) => allowed.push(ring));
            }
          });
        }
      } else if (svgRegPolys) {
        allowed = svgRegPolys;
      }
      return { ...item, idx, origX, origY, px: origX, py: origY, allowed, isActiveDong, isSelectedCx };
    });

    function fitsInsideAllowed(nx, ny, allowed) {
      if (!allowed || !allowed.length) return true;
      const rx = Number(nx.toFixed(2));
      const ry = Number(ny.toFixed(2));
      return svgPipPolys(nx, ny, allowed) && svgPipPolys(rx, ry, allowed);
    }

    // 경계선 바로 위 핀(예: 이천 롯데캐슬 골드스카이)이 .toFixed(2) 반올림으로 인접 동으로 넘어가지 않도록 허용 동 내부로 미세 보정!
    pinItems.forEach((p) => {
      if (!p.allowed || !p.allowed.length || fitsInsideAllowed(p.px, p.py, p.allowed)) return;
      const radii = [0.15, 0.35, 0.7, 1.2, 2.0, 3.5];
      for (let ri = 0; ri < radii.length; ri++) {
        for (let ai = 0; ai < 16; ai++) {
          const ang = (ai * Math.PI * 2) / 16;
          const cx_ = Math.max(14, Math.min(W - 14, p.px + Math.cos(ang) * radii[ri]));
          const cy_ = Math.max(16, Math.min(H - 14, p.py + Math.sin(ang) * radii[ri]));
          if (fitsInsideAllowed(cx_, cy_, p.allowed)) {
            p.px = cx_;
            p.py = cy_;
            return;
          }
        }
      }
      const bb_ = mmPolyBBoxAndArea(p.allowed);
      const ip = mmInteriorPoint(p.allowed, bb_, bb_.cx, bb_.cy);
      if (fitsInsideAllowed(ip[0], ip[1], p.allowed)) {
        p.px = ip[0];
        p.py = ip[1];
      }
    });

    function tryMovePinInside(p, dx, dy, other) {
      const nx = Math.max(14, Math.min(W - 14, p.px + dx));
      const ny = Math.max(16, Math.min(H - 14, p.py + dy));
      if (fitsInsideAllowed(nx, ny, p.allowed)) {
        p.px = nx;
        p.py = ny;
        return true;
      }
      const step = Math.hypot(dx, dy);
      const baseAng = Math.atan2(dy, dx);
      let best = null;
      let bestDist = Math.hypot(p.px - other.px, p.py - other.py);
      const degs = [25, -25, 50, -50, 75, -75, 100, -100, 130, -130, 155, -155];
      const fracs = [1.0, 0.7, 0.4];
      for (let di = 0; di < degs.length; di++) {
        for (let fi = 0; fi < fracs.length; fi++) {
          const ang = baseAng + (degs[di] * Math.PI) / 180;
          const cx_ = Math.max(14, Math.min(W - 14, p.px + Math.cos(ang) * step * fracs[fi]));
          const cy_ = Math.max(16, Math.min(H - 14, p.py + Math.sin(ang) * step * fracs[fi]));
          if (fitsInsideAllowed(cx_, cy_, p.allowed)) {
            const d_ = Math.hypot(cx_ - other.px, cy_ - other.py);
            if (d_ > bestDist) {
              bestDist = d_;
              best = [cx_, cy_];
            }
          }
        }
      }
      if (best) {
        p.px = best[0];
        p.py = best[1];
        return true;
      }
      return false;
    }

    const MIN_PIN_DIST = 14.0;
    const MIN_ST_PIN_DIST = 12.2;
    for (let iter = 0; iter < 60; iter++) {
      let movedAny = false;
      for (let i = 0; i < pinItems.length; i++) {
        // P2-B: 선택된 핀(r=7.4+0.8) + 역 마커(r=2.4+0.9)까지 페인트 겹침 0%가 되도록 허용 행정동 내부에서 이격!
        const a = pinItems[i];
        for (let si = 0; si < mmStationDots.length; si++) {
          const st = mmStationDots[si];
          const dx = a.px - st.x;
          const dy = a.py - st.y;
          const dist = Math.hypot(dx, dy);
          if (dist < MIN_ST_PIN_DIST) {
            const ang = dist > 0.05 ? Math.atan2(dy, dx) : ((a.idx + si + 1) * 2.39996);
            const push = (MIN_ST_PIN_DIST - dist) + 0.4;
            const m1 = tryMovePinInside(a, Math.cos(ang) * push, Math.sin(ang) * push, { px: st.x, py: st.y });
            if (m1) movedAny = true;
          }
        }
        for (let j = i + 1; j < pinItems.length; j++) {
          const b = pinItems[j];
          const dx = b.px - a.px;
          const dy = b.py - a.py;
          const dist = Math.hypot(dx, dy);
          if (dist < MIN_PIN_DIST) {
            const ang = dist > 0.05 ? Math.atan2(dy, dx) : ((a.idx + 1) * 2.39996);
            const push = (MIN_PIN_DIST - dist) / 2 + 0.35;
            const ux = Math.cos(ang) * push;
            const uy = Math.sin(ang) * push;
            const m1 = tryMovePinInside(a, -ux, -uy, b);
            const m2 = tryMovePinInside(b, ux, uy, a);
            if (!m1 && m2) tryMovePinInside(b, ux, uy, a);
            else if (m1 && !m2) tryMovePinInside(a, -ux, -uy, b);
            if (m1 || m2) movedAny = true;
          }
        }
      }
      if (!movedAny) break;
    }

    // 좁은 단일 행정동 내 근접 쌍(핀-핀 >= 13.8 및 핀-지하철역 >= 11.8)은 2패스 격자 탐색으로 원경계 이탈 없이 안전 배치!
    for (let gPass = 0; gPass < 2; gPass++) {
      const needGridFix = new Set();
      for (let i = 0; i < pinItems.length; i++) {
        for (let j = i + 1; j < pinItems.length; j++) {
          if (Math.hypot(pinItems[i].px - pinItems[j].px, pinItems[i].py - pinItems[j].py) < 13.8) {
            needGridFix.add(pinItems[j]);
            needGridFix.add(pinItems[i]);
          }
        }
        for (let si = 0; si < mmStationDots.length; si++) {
          if (Math.hypot(pinItems[i].px - mmStationDots[si].x, pinItems[i].py - mmStationDots[si].y) < 11.8) {
            needGridFix.add(pinItems[i]);
          }
        }
      }
      if (!needGridFix.size) break;
      needGridFix.forEach((target) => {
        if (!target.allowed || !target.allowed.length) return;
        let curPinMin = 9999, curStMin = 9999;
        for (let k = 0; k < pinItems.length; k++) {
          if (pinItems[k] === target) continue;
          const dk = Math.hypot(target.px - pinItems[k].px, target.py - pinItems[k].py);
          if (dk < curPinMin) curPinMin = dk;
        }
        for (let si = 0; si < mmStationDots.length; si++) {
          const ds = Math.hypot(target.px - mmStationDots[si].x, target.py - mmStationDots[si].y);
          if (ds < curStMin) curStMin = ds;
        }
        if (curPinMin >= 13.8 && curStMin >= 11.8) return;
        let bx0 = 9999, bx1 = -9999, by0 = 9999, by1 = -9999;
        target.allowed.forEach((ring) => {
          ring.forEach((pt) => {
            if (pt[0] < bx0) bx0 = pt[0];
            if (pt[0] > bx1) bx1 = pt[0];
            if (pt[1] < by0) by0 = pt[1];
            if (pt[1] > by1) by1 = pt[1];
          });
        });
        let bestPt = null;
        let bestCost = 1e9;
        let fallbackPt = null;
        let fallbackScore = (curPinMin >= 13.8 ? 1000 : curPinMin * 10) + Math.min(18, curStMin);
        const steps = 28;
        for (let sx = 0; sx <= steps; sx++) {
          for (let sy = 0; sy <= steps; sy++) {
            const cx_ = Math.max(14, Math.min(W - 14, bx0 + ((bx1 - bx0) * sx) / steps));
            const cy_ = Math.max(16, Math.min(H - 14, by0 + ((by1 - by0) * sy) / steps));
            if (!fitsInsideAllowed(cx_, cy_, target.allowed)) continue;
            let md = 9999, ms = 9999;
            for (let k = 0; k < pinItems.length; k++) {
              if (pinItems[k] === target) continue;
              const dk = Math.hypot(cx_ - pinItems[k].px, cy_ - pinItems[k].py);
              if (dk < md) md = dk;
            }
            for (let si = 0; si < mmStationDots.length; si++) {
              const ds = Math.hypot(cx_ - mmStationDots[si].x, cy_ - mmStationDots[si].y);
              if (ds < ms) ms = ds;
            }
            if (md >= 13.8 && ms >= 11.8) {
              const cost = Math.hypot(cx_ - target.origX, cy_ - target.origY);
              if (cost < bestCost) {
                bestCost = cost;
                bestPt = [cx_, cy_];
              }
            } else {
              const sc = (md >= 13.8 ? 1000 : md * 10) + Math.min(18, ms);
              if (sc > fallbackScore) {
                fallbackScore = sc;
                fallbackPt = [cx_, cy_];
              }
            }
          }
        }
        const chosen = bestPt || fallbackPt;
        if (chosen) {
          target.px = chosen[0];
          target.py = chosen[1];
        }
      });
    }

    // 좁은 인접 동(예: 파주 운정2·3동)에 역과 핀이 맞물린 경우 근접 핀 쌍을 동시 탐색해 역·핀 모두 0% 겹침(>=11.8 / >=13.8) 확보!
    for (let i = 0; i < pinItems.length; i++) {
      const a = pinItems[i];
      if (!a.allowed || !a.allowed.length) continue;
      let aStMin = 9999;
      for (let si = 0; si < mmStationDots.length; si++) {
        const ds = Math.hypot(a.px - mmStationDots[si].x, a.py - mmStationDots[si].y);
        if (ds < aStMin) aStMin = ds;
      }
      if (aStMin >= 11.8) continue;
      // Find nearest neighbor pin that might constrain a
      let b = null, bDist = 9999;
      for (let j = 0; j < pinItems.length; j++) {
        if (j === i || !pinItems[j].allowed || !pinItems[j].allowed.length) continue;
        const dj = Math.hypot(a.px - pinItems[j].px, a.py - pinItems[j].py);
        if (dj < bDist) { bDist = dj; b = pinItems[j]; }
      }
      if (!b || bDist > 36) continue;
      const sampleAllowed = (pin) => {
        let bx0 = 9999, bx1 = -9999, by0 = 9999, by1 = -9999;
        pin.allowed.forEach((ring) => ring.forEach((pt) => {
          if (pt[0] < bx0) bx0 = pt[0]; if (pt[0] > bx1) bx1 = pt[0];
          if (pt[1] < by0) by0 = pt[1]; if (pt[1] > by1) by1 = pt[1];
        }));
        const pts = [];
        const stp = 32;
        for (let sx = 0; sx <= stp; sx++) {
          for (let sy = 0; sy <= stp; sy++) {
            const cx_ = Math.max(14, Math.min(W - 14, bx0 + ((bx1 - bx0) * sx) / stp));
            const cy_ = Math.max(16, Math.min(H - 14, by0 + ((by1 - by0) * sy) / stp));
            if (!fitsInsideAllowed(cx_, cy_, pin.allowed)) continue;
            let ms = 9999, mo = 9999;
            for (let si = 0; si < mmStationDots.length; si++) {
              const ds = Math.hypot(cx_ - mmStationDots[si].x, cy_ - mmStationDots[si].y);
              if (ds < ms) ms = ds;
            }
            for (let k = 0; k < pinItems.length; k++) {
              if (pinItems[k] === a || pinItems[k] === b) continue;
              const dk = Math.hypot(cx_ - pinItems[k].px, cy_ - pinItems[k].py);
              if (dk < mo) mo = dk;
            }
            if (mo >= 13.6) pts.push([cx_, cy_, ms, Math.hypot(cx_ - pin.origX, cy_ - pin.origY)]);
          }
        }
        return pts;
      };
      const isSeoulKb = String(detail.kb_code || "").startsWith("11");
      const pairMinPin = isSeoulKb ? 13.6 : 11.4;
      const ptsA = sampleAllowed(a);
      const ptsB = sampleAllowed(b);
      let bestPair = null, bestPairMinSt = aStMin, bestPairCost = 1e9;
      for (let ia = 0; ia < ptsA.length; ia++) {
        for (let ib = 0; ib < ptsB.length; ib++) {
          const pd = Math.hypot(ptsA[ia][0] - ptsB[ib][0], ptsA[ia][1] - ptsB[ib][1]);
          if (pd < pairMinPin) continue;
          const mSt = Math.min(ptsA[ia][2], ptsB[ib][2]);
          const c_ = ptsA[ia][3] + ptsB[ib][3];
          if ((mSt >= 11.8 && bestPairMinSt < 11.8) ||
              (mSt >= 11.8 && bestPairMinSt >= 11.8 && c_ < bestPairCost) ||
              (mSt < 11.8 && bestPairMinSt < 11.8 && (mSt > bestPairMinSt + 0.05 || (Math.abs(mSt - bestPairMinSt) <= 0.05 && c_ < bestPairCost)))) {
            bestPairMinSt = mSt;
            bestPairCost = c_;
            bestPair = [ptsA[ia], ptsB[ib]];
          }
        }
      }
      if (bestPair) {
        a.px = bestPair[0][0]; a.py = bestPair[0][1];
        b.px = bestPair[1][0]; b.py = bestPair[1][1];
      }
    }

    // SVG 그리기 순서만 비활성→활성 순으로 정렬 (좌표는 동 선택 여부와 무관하게 100% 고정!)
    const ordered = pinItems.slice().sort((a, b) => (a.isActiveDong ? 1 : 0) - (b.isActiveDong ? 1 : 0));

    // 동 이름 라벨 후보 목록 (서울: 전체 행정동, 경기: 대표 동·지구 중심)
    const dongLabelCands = [];
    if (svgDongPolys.length) {
      svgDongPolys.forEach((dp) => {
        const isAct = Boolean(activeDongName && dp.matchedName === activeDongName);
        const isCat = Boolean(dp.matchedName);
        dongLabelCands.push({
          text: dp.name,
          matchedName: dp.matchedName,
          polys: dp.polys,
          x: dp.lx,
          y: dp.ly,
          anchors: dp.anchors || [[dp.lx, dp.ly]],
          isAct,
          isCat,
          priority: (isAct ? 3000 : isCat ? 1500 : 0) + Math.min(1000, dp.area || 0),
        });
      });
    } else {
      dongs.forEach((d) => {
        const cxs = d.complexes || [];
        if (!cxs.length) return;
        let sx = 0, sy = 0;
        cxs.forEach((cx) => {
          const p_ = proj(cx.lon, cx.lat);
          sx += p_[0];
          sy += p_[1];
        });
        const isAct = Boolean(activeDongName && d.name === activeDongName);
        const mParen = d.name.match(/\(([^)]+)\)/);
        // P2-08: 행정 접미사 '동'만 제거해 '동패동' 같은 지명 내부 글자 훼손 원천 차단!
        const baseClean = d.name.replace(/\([^)]*\)/g, "").replace(/동(?=$|[·(\s])/g, "").trim();
        const shortDong = mParen
          ? `${mParen[1]}(${baseClean.split("·")[0]})`
          : (d.name.length > 9 ? baseClean.slice(0, 9) : d.name);
        dongLabelCands.push({
          text: shortDong,
          matchedName: d.name,
          polys: null,
          x: sx / cxs.length,
          y: sy / cxs.length,
          isAct,
          isCat: true,
          isGgCluster: true,
          priority: isAct ? 3000 : 1500,
        });
      });
    }
    dongLabelCands.sort((a, b) => b.priority - a.priority);

    const gMmLandmarks = svgEl("g", { class: "re-mm-landmarks", "clip-path": "url(#re-mm-clip)" });
    const gMmLmPins = svgEl("g", { class: "re-mm-lm-pins" });
    const gMmLmLabels = svgEl("g", { class: "re-mm-lm-labels" });
    gMmLandmarks.appendChild(gMmLmPins);
    gMmLandmarks.appendChild(gMmLmLabels);

    // 2c. 동별 확장 지도 내부 대표 랜드마크(서울숲·석촌호수·올림픽공원·남산타워·광교호수공원·두물머리 등)
    const mmLandmarkItems = [];
    const localLmList = (typeof MINIMAP_LOCAL_LANDMARKS !== "undefined" && initialKb && MINIMAP_LOCAL_LANDMARKS[initialKb]) ? MINIMAP_LOCAL_LANDMARKS[initialKb] : [];
    const fallbackGeoLms = (!localLmList.length && _mmGeoSrc)
      ? _mmCopyArr(_mmGeoSrc.landmarks).filter((lm) => lm && lm.kb === initialKb)
      : [];
    const rawLms = localLmList.length ? localLmList : fallbackGeoLms;
    if (rawLms.length) {
      const lmColorOf = (k) => (k === "lake" ? "#0284C7" : k === "spot" ? "#B45309" : "#15803D");
      const lmSeen = new Set();
      rawLms.forEach((lm) => {
        if (!lm || typeof lm.lon !== "number" || typeof lm.lat !== "number" || !lm.name) return;
        const nm = String(lm.name).trim();
        if (!nm || lmSeen.has(nm)) return;
        lmSeen.add(nm);
        if (lm.lon < effMinLon || lm.lon > effMaxLon || lm.lat < effMinLat || lm.lat > effMaxLat) return;
        const pt = proj(lm.lon, lm.lat);
        let lx = pt[0], ly = pt[1];
        if (!Number.isFinite(lx) || !Number.isFinite(ly)) return;
        // 단지 핀 또는 지하철 역과 바짝 겹치면 9px 이격 보정 (지도 영역 내부 유지)
        for (let tries = 0; tries < 2; tries++) {
          let hit = false;
          for (let pi = 0; pi < pinItems.length; pi++) {
            const dx = lx - pinItems[pi].px, dy = ly - pinItems[pi].py;
            const d = Math.hypot(dx, dy);
            if (d < 10.5) {
              const ang = d > 0.1 ? Math.atan2(dy, dx) : -Math.PI / 4;
              lx = Math.max(10, Math.min(W - 10, pinItems[pi].px + Math.cos(ang) * 11.2));
              ly = Math.max(10, Math.min(H - 10, pinItems[pi].py + Math.sin(ang) * 11.2));
              hit = true;
            }
          }
          for (let si = 0; si < mmStationDots.length; si++) {
            const dx = lx - mmStationDots[si].x, dy = ly - mmStationDots[si].y;
            const d = Math.hypot(dx, dy);
            if (d < 7.5) {
              const ang = d > 0.1 ? Math.atan2(dy, dx) : Math.PI / 4;
              lx = Math.max(10, Math.min(W - 10, mmStationDots[si].x + Math.cos(ang) * 8.2));
              ly = Math.max(10, Math.min(H - 10, mmStationDots[si].y + Math.sin(ang) * 8.2));
              hit = true;
            }
          }
          if (!hit) break;
        }
        const kind = lm.kind === "lake" ? "lake" : lm.kind === "spot" ? "spot" : "park";
        const icon = lm.icon || (kind === "lake" ? "🏞️" : kind === "spot" ? "🏛️" : "🌲");
        const desc = lm.desc ? String(lm.desc) : "지역 대표 랜드마크";
        const lmMsg = `${icon} ${nm} · ${desc}`;
        const lmKey = `lm:${nm}`;
        const gLm = svgEl("g", {
          class: `re-mm-lm-pin re-mm-lm--${kind}`,
          transform: `translate(${lx.toFixed(2)},${ly.toFixed(2)})`,
          tabindex: "0",
          role: "button",
          "aria-pressed": "false",
          "aria-label": `${nm} 랜드마크 (${desc})`,
          "data-mm-landmark": nm,
        });
        const col = lmColorOf(kind);
        // 선명한 벡터 마름모/원 배지 (이모지 폰트 편차 없이 공원·호수·명소 구분!)
        if (kind === "park") {
          gLm.appendChild(svgEl("circle", { r: "3.4", fill: col, stroke: "#fff", "stroke-width": "0.95" }));
          gLm.appendChild(svgEl("path", { d: "M0,-2.0 L1.6,0.7 L-1.6,0.7 Z M0,0.6 L0,1.9", fill: "#fff", stroke: "#fff", "stroke-width": "0.45", "stroke-linejoin": "round" }));
        } else if (kind === "lake") {
          gLm.appendChild(svgEl("circle", { r: "3.4", fill: col, stroke: "#fff", "stroke-width": "0.95" }));
          gLm.appendChild(svgEl("path", { d: "M-1.7,0.4 Q-0.85,-0.9 0,0.4 T1.7,0.4", fill: "none", stroke: "#fff", "stroke-width": "0.85", "stroke-linecap": "round" }));
        } else {
          gLm.appendChild(svgEl("polygon", { points: "0,-3.9 3.6,0 0,3.9 -3.6,0", fill: col, stroke: "#fff", "stroke-width": "0.9" }));
          gLm.appendChild(svgEl("circle", { r: "1.05", fill: "#fff" }));
        }
        gLm.appendChild(svgEl("title", null, lmMsg));
        if (state && state.peekDongKb === detail.kb_code && state.peekDongName === lmKey) {
          setPeekState(gLm, lmKey, lmMsg);
        }
        const onToggleLm = (ev) => {
          if (svg.getAttribute("data-mm-dragging") === "1") return;
          if (ev && ev.stopPropagation) ev.stopPropagation();
          const willPeek = !(peekPolyEl === gLm);
          if (willPeek) setPeekState(gLm, lmKey, lmMsg);
          else clearPeekState();
          setMmStatus(activeBaseStatus());
        };
        gLm.addEventListener("mouseenter", () => setMmStatus(lmMsg));
        gLm.addEventListener("mouseleave", () => setMmStatus(activeBaseStatus()));
        gLm.addEventListener("focus", () => setMmStatus(lmMsg));
        gLm.addEventListener("blur", () => setMmStatus(activeBaseStatus()));
        gLm.addEventListener("click", onToggleLm);
        gLm.addEventListener("keydown", (ev) => {
          if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); onToggleLm(ev); }
          else if (ev.key === "Escape" && peekPolyEl === gLm) {
            ev.preventDefault();
            if (typeof ev.stopPropagation === "function") ev.stopPropagation();
            clearPeekState();
            setMmStatus(defaultStatusLabel);
          }
        });
        gMmLmPins.appendChild(gLm);
        mmLandmarkItems.push({ g: gLm, x: lx, y: ly, name: nm, kind });
      });
    }

    const gDongLabels = svgEl("g", { class: "re-mm-dong-labels" });
    const gAnchors = svgEl("g");
    const gPins = svgEl("g");
    const gCallouts = svgEl("g");

    const anchorLines = [];
    const anchorDots = [];
    const pinGroups = [];

    const ANCHOR_R = 1.5;
    // 모바일(330px, W=480 -> invPx=1.4545) 포커스 역 마커 외곽 반경(1.65 + 0.85*1.4545 = 2.886) + 랜드마크 핀(반경 3.875 + 선폭/여유) 회피
    const ANCHOR_ST_CLEAR = 5.05;
    const LINE_ST_CLEAR = 4.05;
    const ANCHOR_LM_CLEAR = 6.2;
    const LINE_LM_CLEAR = 5.4;
    const segPtDist = (ax, ay, bx, by, px_, py_) => {
      const vx = bx - ax, vy = by - ay;
      const d2 = vx * vx + vy * vy;
      const t = d2 < 1e-12 ? 0 : Math.max(0, Math.min(1, ((px_ - ax) * vx + (py_ - ay) * vy) / d2));
      return Math.hypot(px_ - (ax + t * vx), py_ - (ay + t * vy));
    };

    ordered.forEach((item) => {
      const cx = item.cx;
      const { origX, origY, px, py, isActiveDong, isSelectedCx } = item;
      const rOx = Number(origX.toFixed(2));
      const rOy = Number(origY.toFixed(2));
      const rPx = Number(px.toFixed(2));
      const rPy = Number(py.toFixed(2));
      item.hasAnchorDot = false;
      // R2-P1-07 + R5-P2 + R31-01: 0.5 SVG 단위 초과 이동 핀에 원위치 연결선·점 표시하되 지하철 역·랜드마크 마커 위 겹침(0건) 원천 회피!
      if (Math.hypot(rPx - rOx, rPy - rOy) > 0.5 || Math.hypot(px - origX, py - origY) > 0.5) {
        const vx = px - origX, vy = py - origY;
        const segLen = Math.hypot(vx, vy);
        let tStart = 0;
        let origNearSt = false;
        const checkAnchorObstacle = (ox_, oy_, anchorClr, lineClr) => {
          const d0 = Math.hypot(origX - ox_, origY - oy_);
          if (d0 < anchorClr) origNearSt = true;
          if (d0 < lineClr && segLen > 1e-6) {
            const fx = origX - ox_, fy = origY - oy_;
            const aQ = vx * vx + vy * vy;
            const bQ = 2 * (fx * vx + fy * vy);
            const cQ = fx * fx + fy * fy - lineClr * lineClr;
            const disc = bQ * bQ - 4 * aQ * cQ;
            if (disc >= 0) {
              const tExit = (-bQ + Math.sqrt(disc)) / (2 * aQ);
              if (tExit > tStart) tStart = Math.min(1, tExit + 0.01);
            }
          }
        };
        for (let si = 0; si < mmStationDots.length; si++) {
          checkAnchorObstacle(mmStationDots[si].x, mmStationDots[si].y, ANCHOR_ST_CLEAR, LINE_ST_CLEAR);
        }
        for (let li = 0; li < mmLandmarkItems.length; li++) {
          checkAnchorObstacle(mmLandmarkItems[li].x, mmLandmarkItems[li].y, ANCHOR_LM_CLEAR, LINE_LM_CLEAR);
        }
        const lx1 = origX + vx * tStart;
        const ly1 = origY + vy * tStart;
        const remLen = Math.hypot(px - lx1, py - ly1);
        let lineHitsStation = false;
        if (remLen >= 1.5) {
          for (let si = 0; si < mmStationDots.length; si++) {
            const st = mmStationDots[si];
            if (segPtDist(lx1, ly1, px, py, st.x, st.y) < LINE_ST_CLEAR - 0.15) {
              lineHitsStation = true;
              break;
            }
          }
          if (!lineHitsStation) {
            for (let li = 0; li < mmLandmarkItems.length; li++) {
              const lm = mmLandmarkItems[li];
              if (segPtDist(lx1, ly1, px, py, lm.x, lm.y) < LINE_LM_CLEAR - 0.15) {
                lineHitsStation = true;
                break;
              }
            }
          }
        }
        if (remLen >= 1.5 && !lineHitsStation) {
          const ln = svgEl("line", {
            x1: lx1.toFixed(2),
            y1: ly1.toFixed(2),
            x2: px.toFixed(2),
            y2: py.toFixed(2),
            stroke: isActiveDong ? "rgba(22, 101, 73, .55)" : "rgba(100, 116, 139, .32)",
            "stroke-width": "1",
            "stroke-dasharray": "2 1.5",
            "pointer-events": "none",
          });
          gAnchors.appendChild(ln);
          anchorLines.push(ln);
        }
        if (!origNearSt) {
          const dt = svgEl("circle", {
            cx: origX.toFixed(2),
            cy: origY.toFixed(2),
            r: String(ANCHOR_R),
            fill: isActiveDong ? "#166549" : "#64748B",
            opacity: isActiveDong ? "0.78" : "0.35",
            "pointer-events": "none",
          });
          gAnchors.appendChild(dt);
          anchorDots.push(dt);
          item.hasAnchorDot = true;
        }
      }
      const cxNameStr = String(cx.name || "");
      const cxSaleNum = Number(cx.sale_eok);
      const cxJeonseNum = Number(cx.jeonse_eok);
      const cxStationStr = String(cx.station || "");
      item.cxName = cxNameStr;
      item.cxSaleEok = cxSaleNum;
      const g = svgEl("g", {
        style: "cursor:pointer;opacity:1",
        transform: `translate(${px.toFixed(2)},${py.toFixed(2)})`,
        "data-pin-complex": cxNameStr,
        tabindex: "0",
        role: "button",
        "aria-label": `${cxNameStr} (${item.dongName}, 참고 ${cxSaleNum}억)`,
      });
      // P1-14: 클릭 가능한 비활성 동 핀도 고대비 슬레이트(#475569 + #fff = 7.58:1) 유지!
      const fillCol = isSelectedCx ? "#B91C1C" : isActiveDong ? "#166549" : "#475569";
      g.appendChild(svgEl("circle", { r: isSelectedCx ? "5.0" : "4.5", fill: fillCol, stroke: "#fff", "stroke-width": "1.0" }));
      // Chrome 최소 글꼴(10px) 클램프 회피: font-size="12" + scale(0.66)로 핀 숫자가 원 중앙에 깔끔히 정착!
      g.appendChild(svgEl("text", { y: "4.2", "text-anchor": "middle", fill: "#fff", "font-size": "12", "font-weight": "700", transform: "scale(0.66)" }, String(item.idx + 1)));
      if (isSelectedCx) {
        g.appendChild(svgEl("circle", { class: "re-mm-pin-halo", r: "8.2", fill: "none", stroke: "#DC2626", "stroke-width": "1.35", "pointer-events": "none" }));
      }

      const pinStatusMsg = `#${item.idx + 1} ${cxNameStr} · ${item.dongName} · 추정 ${cxSaleNum.toFixed(1)}억 (전세 ${cxJeonseNum.toFixed(1)}억) · ${cxStationStr}`;
      g.appendChild(svgEl("title", null, `${cxNameStr} (${item.dongName}) · 참고 ${cxSaleNum}억 / 전세 ${cxJeonseNum}억 · ${cxStationStr}`));
      g.addEventListener("mouseenter", () => setMmStatus(pinStatusMsg));
      g.addEventListener("mouseleave", () => setMmStatus(activeBaseStatus()));
      g.addEventListener("focus", () => setMmStatus(pinStatusMsg));
      g.addEventListener("blur", () => setMmStatus(activeBaseStatus()));
      const onPickCx = (ev) => {
        if (svg.getAttribute("data-mm-dragging") === "1") return;
        if (ev && ev.stopPropagation) ev.stopPropagation();
        clearPeekState();
        const livePolys = state && typeof state.getActiveDrawerDongs === "function" && initialKb ? state.getActiveDrawerDongs(initialKb) : seoulDongPolys;
        selectDongInDrawer(detail, livePolys, item.dongName, cxNameStr, true, { type: "pin", name: cxNameStr }, initialKb);
      };
      g.addEventListener("click", onPickCx);
      g.addEventListener("keydown", (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); onPickCx(ev); } });
      gPins.appendChild(g);
      pinGroups.push({ g, item });
    });

    // gInner 자식 순서 엄수: polygons -> river -> subway -> gMmLandmarks -> gDongLabels(len-4) -> gAnchors(len-3) -> gPins(len-2) -> gCallouts(len-1)
    if (mmLandmarkItems.length) gInner.appendChild(gMmLandmarks);
    gInner.appendChild(gDongLabels);
    gInner.appendChild(gAnchors);
    gInner.appendChild(gPins);
    gInner.appendChild(gCallouts);
    svg.appendChild(gInner);
    // R27 (R26-P2-04) + R28 (R27-P2-01/P2-04/P2-09): DOM 부착 직전 재진입 세대·원 바인딩·매니페스트 서명 최종 검증!
    if (isStaleRender()) {
      if (typeof reconcileLiveDrawerOwnership === "function") {
        reconcileLiveDrawerOwnership(initialKb, activeDongName, detail);
      }
      return;
    }
    if (cleanDongPolys != null && initialKb) {
      const lostBeforeAttach = Boolean(
        (typeof isActiveDrawerDongsStillValid === "function"
          ? !isActiveDrawerDongsStillValid(initialKb, seoulDongPolys)
          : (typeof isPolysStillBackedByLiveCache === "function" && !isPolysStillBackedByLiveCache(initialKb, seoulDongPolys))) ||
        (initialBinding && typeof isDongBindingStillOwned === "function" && !isDongBindingStillOwned(initialBinding))
      );
      if (isStaleRender()) {
        if (typeof reconcileLiveDrawerOwnership === "function") {
          reconcileLiveDrawerOwnership(initialKb, activeDongName, detail);
        }
        return;
      }
      if (lostBeforeAttach) {
        if (state && typeof state.onDrawerDongCorrupt === "function") {
          try { state.onDrawerDongCorrupt(initialKb); } catch (_) {}
        }
        if (!isStaleRender()) {
          if (state) state.mmLastFallbackFromGen = myMmGen;
          renderDongMinimap(container, detail, null, activeDongName);
        }
        return;
      }
    }
    if (isStaleRender()) return;
    container.appendChild(svg);

    // P1-10 + P2-D + 카드/동 탭 클릭 시 자동 확대·포커스 편의 기능: 동일 지역 배율 유지 + 1.0× 상태에서 카드/동 클릭 시 자연스럽게 포커스!
    const wantAutoCx = Boolean(state && state._autoFocusComplex);
    const wantAutoDong = Boolean(state && state._autoFocusDong);
    const wantDblDong = state && state._autoZoomDongDbl ? state._autoZoomDongDbl : null;
    if (state) {
      state._autoFocusComplex = false;
      state._autoFocusDong = false;
      state._autoZoomDongDbl = null;
    }
    let mmK = 1;
    let mmTx = 0;
    let mmTy = 0;
    if (state && state.mmView && state.mmView.kb === initialKb && Number.isFinite(state.mmView.k)) {
      mmK = Math.max(1, Math.min(5.0, state.mmView.k));
      const prevH = state.mmView.h || H;
      mmTx = Number.isFinite(state.mmView.tx) ? state.mmView.tx : 0;
      // R21-P2-06: 뷰포트 높이 불변(prevH === H) 시 불필요한 *H/prevH 부동소수점 오차(1 ULP) 없이 원본 mmTy 비트 일치 보존!
      mmTy = Number.isFinite(state.mmView.ty) ? (prevH === H ? state.mmView.ty : (state.mmView.ty * H) / prevH) : 0;
    }
    if (!(state && state._preserveExactMmView)) {
      if (wantDblDong && Number.isFinite(wantDblDong.wx) && Number.isFinite(wantDblDong.wy)) {
        const nk = mmK >= 4.5 ? 1 : Math.min(5.0, Math.max(1.6, mmK * 1.6));
        mmK = nk;
        mmTx = nk <= 1.01 ? 0 : (W / 2 - wantDblDong.wx * nk);
        mmTy = nk <= 1.01 ? 0 : (H / 2 - wantDblDong.wy * nk);
      } else if (wantAutoCx) {
        const selPin = pinItems.find((p) => p.isSelectedCx) || null;
        if (selPin) {
          if (mmK < 2.2) mmK = 2.2;
          mmTx = W / 2 - selPin.px * mmK;
          mmTy = H / 2 - selPin.py * mmK;
        }
      } else if (wantAutoDong) {
        if (!activeDongName) {
          mmK = 1;
          mmTx = 0;
          mmTy = 0;
        } else {
          const dongPins = pinItems.filter((p) => p.isActiveDong);
          if (dongPins.length) {
            if (mmK < 1.9) {
              let sxSum = 0, sySum = 0;
              dongPins.forEach((p) => { sxSum += p.px; sySum += p.py; });
              const cxD = sxSum / dongPins.length;
              const cyD = sySum / dongPins.length;
              mmK = 1.9;
              mmTx = W / 2 - cxD * mmK;
              mmTy = H / 2 - cyD * mmK;
            } else {
              const initVisD = mmVisibleViewBoxRect();
              const padXD = Math.min(36, (initVisD.maxX - initVisD.minX) * 0.2);
              const padYD = Math.min(36, (initVisD.maxY - initVisD.minY) * 0.2);
              const anyVisD = dongPins.some((p) => {
                const sx = p.px * mmK + mmTx, sy = p.py * mmK + mmTy;
                return sx >= initVisD.minX + 12 && sx <= initVisD.maxX - 12 && sy >= initVisD.minY + 12 && sy <= initVisD.maxY - 12;
              });
              if (!anyVisD) {
                const fp = dongPins[0];
                const fx = fp.px * mmK + mmTx, fy = fp.py * mmK + mmTy;
                if (fx < initVisD.minX + padXD) mmTx += initVisD.minX + padXD - fx;
                else if (fx > initVisD.maxX - padXD) mmTx -= fx - (initVisD.maxX - padXD);
                if (fy < initVisD.minY + padYD) mmTy += initVisD.minY + padYD - fy;
                else if (fy > initVisD.maxY - padYD) mmTy -= fy - (initVisD.maxY - padYD);
              }
            }
          }
        }
      } else if (mmK > 1.01) {
        const initVis = mmVisibleViewBoxRect();
        const padX = Math.min(36, (initVis.maxX - initVis.minX) * 0.2);
        const padY = Math.min(36, (initVis.maxY - initVis.minY) * 0.2);
        let focusPin = pinItems.find((p) => p.isSelectedCx) || null;
        if (!focusPin && activeDongName) {
          const dongPins = pinItems.filter((p) => p.isActiveDong);
          const anyDongPinVis = dongPins.some((p) => {
            const sx = p.px * mmK + mmTx;
            const sy = p.py * mmK + mmTy;
            return sx >= initVis.minX + 12 && sx <= initVis.maxX - 12 && sy >= initVis.minY + 12 && sy <= initVis.maxY - 12;
          });
          if (!anyDongPinVis && dongPins.length) focusPin = dongPins[0];
        }
        if (focusPin) {
          const fx = focusPin.px * mmK + mmTx;
          const fy = focusPin.py * mmK + mmTy;
          if (fx < initVis.minX + padX) mmTx += initVis.minX + padX - fx;
          else if (fx > initVis.maxX - padX) mmTx -= fx - (initVis.maxX - padX);
          if (fy < initVis.minY + padY) mmTy += initVis.minY + padY - fy;
          else if (fy > initVis.maxY - padY) mmTy -= fy - (initVis.maxY - padY);
        }
      }
    }
    let zLblEl = null;

    function clampMmPan() {
      if (mmK <= 1.001) {
        mmK = 1;
        mmTx = 0;
        mmTy = 0;
        return;
      }
      const minTx = W - W * mmK - 24;
      const maxTx = 24;
      const minTy = H - H * mmK - 24;
      const maxTy = 24;
      mmTx = Math.max(minTx, Math.min(maxTx, mmTx));
      mmTy = Math.max(minTy, Math.min(maxTy, mmTy));
    }

    function mmRenderScale() {
      if (typeof svg.getScreenCTM === "function") {
        try {
          const ctm = svg.getScreenCTM();
          if (ctm && Number.isFinite(ctm.a) && ctm.a > 0.05) {
            return Math.max(0.35, Math.min(2.2, Math.min(Math.abs(ctm.a), Math.abs(ctm.d || ctm.a))));
          }
        } catch (_) {}
      }
      const rect = typeof svg.getBoundingClientRect === "function" ? svg.getBoundingClientRect() : null;
      if (rect && rect.width > 40 && rect.height > 40) {
        return Math.max(0.35, Math.min(2.2, Math.min(rect.width / W, rect.height / H)));
      }
      return 1.0;
    }

    function mmFontBoost() {
      try {
        return document && document.documentElement && document.documentElement.getAttribute("data-font") === "large" ? 1.14 : 1.0;
      } catch (_) {
        return 1.0;
      }
    }

    function renderDynamicLabelsAndZoom() {
      clampMmPan();
      if (state) state.mmView = { kb: initialKb, k: mmK, tx: mmTx, ty: mmTy, h: H };
      if (container && container.classList) container.classList.toggle("is-zoomed", mmK > 1.01);
      if (mmK === 1 && mmTx === 0 && mmTy === 0) {
        gInner.setAttribute("transform", "");
      } else {
        gInner.setAttribute("transform", `translate(${mmTx.toFixed(2)},${mmTy.toFixed(2)}) scale(${mmK.toFixed(3)})`);
      }
      if (zLblEl) zLblEl.textContent = `${mmK.toFixed(1)}×`;

      const pxRatio = mmRenderScale();
      const invPx = 1 / pxRatio;
      const fBoost = mmFontBoost();
      const rMmK = mmK === 1 && mmTx === 0 && mmTy === 0 ? 1 : Number(mmK.toFixed(3));
      const rMmTx = mmK === 1 && mmTx === 0 && mmTy === 0 ? 0 : Number(mmTx.toFixed(2));
      const rMmTy = mmK === 1 && mmTx === 0 && mmTy === 0 ? 0 : Number(mmTy.toFixed(2));
      const mmVis = mmVisibleViewBoxRect();
      const mmWorldVis = {
        minX: (mmVis.minX - rMmTx) / rMmK,
        maxX: (mmVis.maxX - rMmTx) / rMmK,
        minY: (mmVis.minY - rMmTy) / rMmK,
        maxY: (mmVis.maxY - rMmTy) / rMmK,
      };
      const toScr = (x, y) => [x * rMmK + rMmTx, y * rMmK + rMmTy];

      // 1) 핀 역스케일 + P1-A + P2-02: 실제 반올림 SVG 좌표·반경(5.5/5.0) 및 원형 핀-사각형 정밀 교차 + 화면 밖 이탈 시 포커스 안전 이전!
      const pinVisualScale = mmK <= 1.01 ? 1.0 : Math.min(1.18, 1.0 + 0.12 * Math.log2(mmK));
      const emitPinScaleAttr = mmK <= 1.01 ? 1.0 : Number((pinVisualScale / mmK).toFixed(4));
      const emitPinScreenScale = emitPinScaleAttr * rMmK;
      let mmFocusLost = false;
      pinGroups.forEach(({ g, item }) => {
        const rPx = Number(item.px.toFixed(2));
        const rPy = Number(item.py.toFixed(2));
        if (mmK <= 1.01) {
          g.setAttribute("transform", `translate(${item.px.toFixed(2)},${item.py.toFixed(2)})`);
        } else {
          g.setAttribute("transform", `translate(${item.px.toFixed(2)},${item.py.toFixed(2)}) scale(${(pinVisualScale / mmK).toFixed(4)})`);
        }
        const [sx, sy] = toScr(rPx, rPy);
        const pinR = (item.isSelectedCx ? 5.5 : 5.0) * emitPinScreenScale;
        const nearX = Math.max(mmVis.minX, Math.min(mmVis.maxX, sx));
        const nearY = Math.max(mmVis.minY, Math.min(mmVis.maxY, sy));
        const inView = Math.hypot(sx - nearX, sy - nearY) < pinR;
        g.setAttribute("tabindex", inView ? "0" : "-1");
        if (inView) {
          if (typeof g.removeAttribute === "function") g.removeAttribute("aria-hidden");
        } else {
          g.setAttribute("aria-hidden", "true");
          if (document && document.activeElement === g) mmFocusLost = true;
        }
      });
      dongPathItems.forEach(({ el, bbox, polys }) => {
        const inView = mmPolysIntersectRect(polys, bbox, mmWorldVis);
        el.setAttribute("tabindex", inView ? "0" : "-1");
        if (inView) {
          if (typeof el.removeAttribute === "function") el.removeAttribute("aria-hidden");
        } else {
          el.setAttribute("aria-hidden", "true");
          if (document && document.activeElement === el) mmFocusLost = true;
        }
      });
      anchorLines.forEach((ln) => ln.setAttribute("stroke-width", (1 / mmK).toFixed(2)));
      anchorDots.forEach((dt) => dt.setAttribute("r", (ANCHOR_R / mmK).toFixed(2)));
      // P2-E + R5-P2 + R6-P2-02: 실제 반올림 SVG 좌표(cx/cy)·반올림 r·실제 클립 영역·동적 포커스/피크 스트로크 기준 가시성 동기화!
      const useRectClip = mmOverlayClipId === "url(#re-mm-clip)";
      const stClipMinX = useRectClip ? Math.max(0, mmVis.minX) : mmVis.minX;
      const stClipMaxX = useRectClip ? Math.min(W, mmVis.maxX) : mmVis.maxX;
      const stClipMinY = useRectClip ? Math.max(0, mmVis.minY) : mmVis.minY;
      const stClipMaxY = useRectClip ? Math.min(H, mmVis.maxY) : mmVis.maxY;
      const emitStRAttr = (1.65 / mmK).toFixed(2);
      const emitStScreenR = Number(emitStRAttr) * rMmK;
      let syncingStVis = false;
      const runStationVisCheck = () => {
        if (syncingStVis) return false;
        syncingStVis = true;
        let stLost = false;
        try {
          mmStationDots.forEach((sd) => {
            sd.dot.setAttribute("r", emitStRAttr);
            const isStEmp = (document && document.activeElement === sd.dot) || (sd.dot.classList && sd.dot.classList.contains("is-peek"));
            const stPaintR = emitStScreenR + (isStEmp ? 0.85 : 0.45) * invPx;
            const emitX = Number(sd.x.toFixed(2));
            const emitY = Number(sd.y.toFixed(2));
            const [ssx, ssy] = toScr(emitX, emitY);
            const nearSx = Math.max(stClipMinX, Math.min(stClipMaxX, ssx));
            const nearSy = Math.max(stClipMinY, Math.min(stClipMaxY, ssy));
            let stInView = Math.hypot(ssx - nearSx, ssy - nearSy) < stPaintR;
            if (stInView && !useRectClip && mmLandClipRings.length) {
              // R7-P2-01: 실제 자치구 land-clip 폴리곤 ∩ 가시 뷰포트와 역 원반(stPaintR/rMmK)의 양의 교차 면적 정밀 판정!
              stInView = mmDiskIntersectsLandInRect(emitX, emitY, stPaintR / rMmK, mmWorldVis);
            }
            sd.dot.setAttribute("tabindex", stInView ? "0" : "-1");
            if (stInView) {
              if (typeof sd.dot.removeAttribute === "function") sd.dot.removeAttribute("aria-hidden");
            } else {
              sd.dot.setAttribute("aria-hidden", "true");
              if (document && document.activeElement === sd.dot) stLost = true;
            }
          });
        } finally {
          syncingStVis = false;
        }
        return stLost;
      };
      syncMmStationVisibility = () => {
        if (runStationVisCheck() && container && typeof container.focus === "function") {
          try { container.focus({ preventScroll: true }); } catch (_) { try { container.focus(); } catch (__) {} }
        }
      };
      if (runStationVisCheck()) mmFocusLost = true;
      if (mmFocusLost && container && typeof container.focus === "function") {
        try { container.focus({ preventScroll: true }); } catch (_) { try { container.focus(); } catch (__) {} }
      }

      const placed = [];
      // 1-b) 모든 핀 원의 실제 화면 점유 영역을 먼저 등록 → 단지명·동이름 모두 핀과 겹침 0건!
      ordered.forEach((item) => {
        const [sx, sy] = toScr(item.px, item.py);
        if (sx < mmVis.minX - 20 || sx > mmVis.maxX + 20 || sy < mmVis.minY - 20 || sy > mmVis.maxY + 20) return;
        const baseR = item.isSelectedCx ? 12.5 : item.isActiveDong ? 10.5 : 9.0;
        const r = baseR * pinVisualScale;
        placed.push({ x: sx - r, y: sy - r, w: r * 2, h: r * 2 });
      });
      // 1-c) P2-03 (Round 6): 이동된 핀의 원위치 표시점(anchorDot) 점유 영역도 placed에 선등록 → 단지명·동명 글리프 겹침 0건!
      ordered.forEach((item) => {
        if (!item.hasAnchorDot) return;
        const [ox, oy] = toScr(item.origX, item.origY);
        if (ox < mmVis.minX - 10 || ox > mmVis.maxX + 10 || oy < mmVis.minY - 10 || oy > mmVis.maxY + 10) return;
        const adr = Math.max(5.8, 2.8 + 2.6 * invPx);
        placed.push({ x: ox - adr, y: oy - adr, w: adr * 2, h: adr * 2 });
      });
      // 1-d) R6-P2-01: 모든 지하철 역 마커의 최대 포커스 반경 점유 영역 등록 + 가격 라벨 지시선(gCallouts) 역 비접촉 검사기 준비!
      const stScrDots = mmStationDots.map((sd) => {
        const emitX = Number(sd.x.toFixed(2));
        const emitY = Number(sd.y.toFixed(2));
        const [ssx, ssy] = toScr(emitX, emitY);
        const focusR = emitStScreenR + 0.85 * invPx;
        if (ssx >= mmVis.minX - 12 && ssx <= mmVis.maxX + 12 && ssy >= mmVis.minY - 12 && ssy <= mmVis.maxY + 12) {
          const padSt = focusR + 1.4;
          placed.push({ x: ssx - padSt, y: ssy - padSt, w: padSt * 2, h: padSt * 2 });
        }
        return { x: ssx, y: ssy, r: focusR };
      });
      // 1-e) P2-02 + R30-01: 랜드마크 심볼(서울숲·은행식물원·수지생태공원 등) 점유 영역 및 지시선 장애물 반경 사전 등록 → 라벨·지시선 겹침 0건!
      const lmPinScale = mmK <= 1.01 ? 1.0 : Math.min(1.65, Math.pow(mmK, 0.31));
      const lmScrDots = [];
      mmLandmarkItems.forEach((lm) => {
        const [lsx, lsy] = toScr(lm.x, lm.y);
        if (lsx < mmVis.minX - 12 || lsx > mmVis.maxX + 12 || lsy < mmVis.minY - 12 || lsy > mmVis.maxY + 12) return;
        const lmPadR = 4.8 * lmPinScale + 1.2 * invPx;
        placed.push({ x: lsx - lmPadR, y: lsy - lmPadR, w: lmPadR * 2, h: lmPadR * 2 });
        lmScrDots.push({ x: lsx, y: lsy, r: lmPadR });
      });

      const calloutLineHalfW = (Number((1 / mmK).toFixed(2)) / 2) * rMmK;
      const leaderClearsStations = (pinWorldX, pinWorldY, worldLx, worldLy) => {
        const ax = Number(pinWorldX.toFixed(2)) * rMmK + rMmTx;
        const ay = Number(pinWorldY.toFixed(2)) * rMmK + rMmTy;
        const bx = Number(worldLx.toFixed(2)) * rMmK + rMmTx;
        const by = Number((worldLy - 3 / mmK).toFixed(2)) * rMmK + rMmTy;
        for (let si = 0; si < stScrDots.length; si++) {
          const st = stScrDots[si];
          if (segPtDist(ax, ay, bx, by, st.x, st.y) <= st.r + calloutLineHalfW + 0.45) {
            return false;
          }
        }
        for (let li = 0; li < lmScrDots.length; li++) {
          const lm = lmScrDots[li];
          if (segPtDist(ax, ay, bx, by, lm.x, lm.y) <= lm.r + calloutLineHalfW + 0.45) {
            return false;
          }
        }
        return true;
      };

      // 2) P1-05 + R6-P2-01 + 줌 연동 글자 확대: 평소(1.0×)엔 작고 깔끔하게, 확대(2×~5×)할수록 글씨가 자연스럽게 커지도록 배치!
      gCallouts.innerHTML = "";
      const mmCxZoom = mmK <= 1.01 ? 1.0 : Math.min(1.90, Math.pow(mmK, 0.40));
      const cxCssPx = 10.2 * mmCxZoom * fBoost;
      const cxScale = (cxCssPx * invPx) / 12;
      const cxSteps = mmK > 1.05 ? [1.0, 0.82, 0.68] : [1.0];

      const calloutQueue = ordered.slice().sort((a, b) => {
        const pa = (a.isSelectedCx ? 4 : 0) + (a.isActiveDong ? 2 : 0) + (a.isFlagship ? 1 : 0);
        const pb = (b.isSelectedCx ? 4 : 0) + (b.isActiveDong ? 2 : 0) + (b.isFlagship ? 1 : 0);
        return pb - pa;
      });

      calloutQueue.forEach((item) => {
        const cxNm = item.cxName != null ? item.cxName : String((item.cx && item.cx.name) || "");
        const cxSale = item.cxSaleEok != null ? item.cxSaleEok : Number(item.cx && item.cx.sale_eok);
        const [sx, sy] = toScr(item.px, item.py);
        if (sx < mmVis.minX - 16 || sx > mmVis.maxX + 16 || sy < mmVis.minY - 16 || sy > mmVis.maxY + 16) return;
        const showAllAtZoom = mmK >= 1.55 && item.isActiveDong;
        const wantLabel = item.isSelectedCx || showAllAtZoom || (activeDongName ? item.isActiveDong : item.isFlagship);
        if (!wantLabel) return;

        const maxLen = mmK >= 2.0 ? 15 : 11;
        const lblVariants = [
          `${cxNm.length > maxLen ? cxNm.slice(0, maxLen) + "…" : cxNm} ${cxSale.toFixed(1)}억`,
        ];
        if (item.isSelectedCx && cxNm.length > 7) {
          lblVariants.push(`${cxNm.slice(0, 7)}… ${cxSale.toFixed(1)}억`);
        }

        let chosen = null;
        let chosenLbl = lblVariants[0];
        let chosenCxScale = cxScale;
        for (let si = 0; si < cxSteps.length && !chosen; si++) {
          const curCxScale = cxScale * cxSteps[si];
          const cxStageFs = 12 * curCxScale;
          const cxH = cxStageFs * 1.24 + 5;
          const dyLift = Math.max(17, Math.round(cxStageFs * 1.45));
          const dyDrop = Math.max(23, Math.round(cxStageFs * 1.95));
          for (let vi = 0; vi < lblVariants.length && !chosen; vi++) {
            const lbl = lblVariants[vi];
            const estW = mmTextW(lbl, cxStageFs) + 12;
            const minLx = estW / 2 + 4;
            const maxLx = W - estW / 2 - 4;
            const minLy = cxStageFs + 4;
            const maxLy = H - 5;
            const tryPos = (rawLx, rawLy, requireCleanLeader) => {
              const lx = Math.max(minLx, Math.min(maxLx, rawLx));
              const ly = Math.max(minLy, Math.min(maxLy, rawLy));
              const box = { x: lx - estW / 2, y: ly - cxStageFs * 0.96 - 2, w: estW, h: cxH };
              if (placed.some((b) => rectsOverlap(b, box))) return null;
              const dScr = Math.hypot(lx - sx, ly - 3 - sy);
              const wLx = (lx - mmTx) / mmK;
              const wLy = (ly - mmTy) / mmK;
              const cleanLead = dScr <= 18 || leaderClearsStations(item.px, item.py, wLx, wLy);
              if (requireCleanLeader && !cleanLead) return null;
              return { lx, ly, box, cleanLead };
            };
            const candidates = [
              { dx: 0, dy: -dyLift },
              { dx: 0, dy: dyDrop },
              { dx: estW / 2 + 14, dy: 3 },
              { dx: -(estW / 2 + 14), dy: 3 },
              { dx: estW / 2 + 14, dy: -dyLift },
              { dx: -(estW / 2 + 14), dy: -dyLift },
              { dx: estW / 2 + 14, dy: dyDrop - 1 },
              { dx: -(estW / 2 + 14), dy: dyDrop - 1 },
              { dx: 0, dy: -(dyLift + 17) },
              { dx: 0, dy: dyDrop + 15 },
              { dx: estW / 2 + 26, dy: -(dyLift + 14) },
              { dx: -(estW / 2 + 26), dy: -(dyLift + 14) },
              { dx: estW / 2 + 26, dy: dyDrop + 11 },
              { dx: -(estW / 2 + 26), dy: dyDrop + 11 },
              { dx: estW / 2 + 40, dy: 3 },
              { dx: -(estW / 2 + 40), dy: 3 },
              { dx: 0, dy: -(dyLift + 33) },
              { dx: 0, dy: dyDrop + 31 },
              { dx: estW / 2 + 40, dy: -(dyLift + 9) },
              { dx: -(estW / 2 + 40), dy: -(dyLift + 9) },
              { dx: estW / 2 + 40, dy: dyDrop + 5 },
              { dx: -(estW / 2 + 40), dy: dyDrop + 5 },
              { dx: estW / 2 + 22, dy: -(dyLift + 31) },
              { dx: -(estW / 2 + 22), dy: -(dyLift + 31) },
              { dx: estW / 2 + 22, dy: dyDrop + 27 },
              { dx: -(estW / 2 + 22), dy: dyDrop + 27 },
              { dx: 0, dy: -(dyLift + 49) },
              { dx: 0, dy: dyDrop + 45 },
            ];
            for (let ci = 0; ci < candidates.length; ci++) {
              const hit = tryPos(sx + candidates[ci].dx, sy + candidates[ci].dy, true);
              if (hit) {
                chosen = hit;
                chosenLbl = lbl;
                chosenCxScale = curCxScale;
                break;
              }
            }
            // R31-02: 선택 단지뿐 아니라 대표(flagship)·활성 동 단지도 근거리 슬롯이 막히면 전체 캔버스 격자 탐색으로 비충돌·청정 지시선 콜아웃 복원!
            if (!chosen && (item.isSelectedCx || item.isFlagship || item.isActiveDong) && maxLx > minLx && maxLy > minLy) {
              const leadModes = (item.isSelectedCx || item.isActiveDong) ? [true, false] : [true];
              for (const reqLead of leadModes) {
                let bestFree = null;
                let bestDist = 1e9;
                const cols = 12, rows = 9;
                for (let gx = 0; gx <= cols; gx++) {
                  const rx = minLx + ((maxLx - minLx) * gx) / cols;
                  for (let gy = 0; gy <= rows; gy++) {
                    const ry = minLy + ((maxLy - minLy) * gy) / rows;
                    const hit = tryPos(rx, ry, reqLead);
                    if (!hit) continue;
                    const d_ = Math.hypot(hit.lx - sx, hit.ly - sy);
                    if (d_ < bestDist) {
                      bestDist = d_;
                      bestFree = hit;
                    }
                  }
                }
                if (bestFree) {
                  chosen = bestFree;
                  chosenLbl = lbl;
                  chosenCxScale = curCxScale;
                  break;
                }
              }
            }
          }
        }
        if (chosen) {
          placed.push(chosen.box);
          const worldLx = (chosen.lx - mmTx) / mmK;
          const worldLy = (chosen.ly - mmTy) / mmK;
          const distScr = Math.hypot(chosen.lx - sx, chosen.ly - 3 - sy);
          if (distScr > 18 && leaderClearsStations(item.px, item.py, worldLx, worldLy)) {
            gCallouts.appendChild(
              svgEl("line", {
                x1: item.px.toFixed(2),
                y1: item.py.toFixed(2),
                x2: worldLx.toFixed(2),
                y2: (worldLy - 3 / mmK).toFixed(2),
                stroke: item.isSelectedCx ? "#DC2626" : "rgba(74, 63, 58, .42)",
                "stroke-width": (1 / mmK).toFixed(2),
                "stroke-dasharray": `${(2 / mmK).toFixed(2)} ${(2 / mmK).toFixed(2)}`,
                "pointer-events": "none",
              })
            );
          }
          gCallouts.appendChild(
            svgEl("text", {
              x: "0",
              y: "0",
              "text-anchor": "middle",
              class: "re-station-label re-mm-cx-lbl" + (item.isSelectedCx ? " is-selected" : ""),
              transform: `translate(${worldLx.toFixed(2)},${worldLy.toFixed(2)}) scale(${(chosenCxScale / mmK).toFixed(4)})`,
              "pointer-events": "none",
            }, chosenLbl)
          );
        }
      });

      // 3) P1-03 + 줌 연동 글자 확대: 평소(1.0×)엔 작게 정돈되고, 확대할수록 동 크기에 맞춰 시원하게 커짐(좁은 동은 자동 단계 맞춤)!
      gDongLabels.innerHTML = "";
      const mmDongZoom = mmK <= 1.01 ? 1.0 : Math.min(2.45, Math.pow(mmK, 0.56));
      const dongCssPx = 8.6 * mmDongZoom * fBoost;
      const dScale = (dongCssPx * invPx) / 12;
      const dongSteps = mmK > 1.05 ? [1.0, 0.80, 0.64, 0.52] : [1.0];
      const dongNudgesSeoul = [
        [0, 0],
        [0, -5],
        [0, 5],
        [-6, 0],
        [6, 0],
        [-5, -5],
        [5, -5],
        [-5, 5],
        [5, 5],
        [0, -10],
        [0, 10],
        [-10, 0],
        [10, 0],
      ];
      const dongNudgesGg = [
        [0, -18],
        [0, 22],
        [-28, 0],
        [28, 0],
        [-24, -18],
        [24, -18],
        [-24, 20],
        [24, 20],
        [0, -32],
        [0, 36],
        [-44, -14],
        [44, -14],
        [-44, 16],
        [44, 16],
        [0, 0],
      ];

      dongLabelCands.forEach((dc) => {
        const nudges = dc.isGgCluster ? dongNudgesGg : dongNudgesSeoul;
        const anchorList = !dc.isGgCluster && dc.anchors && dc.anchors.length ? dc.anchors : [[dc.x, dc.y]];
        let chosen = null;
        for (let si = 0; si < dongSteps.length && !chosen; si++) {
          const curDScale = dScale * dongSteps[si];
          const curStageFs = 12 * curDScale;
          const curDH = curStageFs * 1.24 + 5;
          const dw = mmTextW(dc.text, curStageFs) * 1.08 + 8;
          const dwWorld = dw / mmK;
          const dFsWorld = curStageFs / mmK;
          for (let ai = 0; ai < anchorList.length && !chosen; ai++) {
            const [sx0, sy0] = toScr(anchorList[ai][0], anchorList[ai][1]);
            if (sx0 < mmVis.minX + 4 || sx0 > mmVis.maxX - 4 || sy0 < mmVis.minY + 6 || sy0 > mmVis.maxY - 4) continue;
            const nList = ai === 0 ? nudges : [[0, 0], [0, -5], [0, 5], [-6, 0], [6, 0]];
            for (let ni = 0; ni < nList.length; ni++) {
              const sx = sx0 + nList[ni][0];
              const sy = sy0 + nList[ni][1];
              if (sx - dw / 2 < mmVis.minX + 3 || sx + dw / 2 > mmVis.maxX - 3 || sy - curStageFs < mmVis.minY + 3 || sy + 4 > mmVis.maxY - 3) continue;
              const wx = (sx - mmTx) / mmK;
              const wy = (sy - mmTy) / mmK;
              // P1-03 + P2-A: 서울 동 이름 개별 글자·경계 안전 여백이 자기 행정동 폴리곤 내부일 때만 배치!
              if (!dc.isGgCluster && dc.polys && dc.polys.length) {
                if (!mmRectInsidePolys(wx, wy, dwWorld, dFsWorld, dc.polys, dc.text, mmK)) continue;
              }
              const box = { x: sx - dw / 2, y: sy - curStageFs * 0.96 - 2, w: dw, h: curDH };
              if (!placed.some((b) => rectsOverlap(b, box))) {
                chosen = { sx, sy, wx, wy, box, scale: curDScale };
                break;
              }
            }
          }
        }
        if (!chosen) return;
        placed.push(chosen.box);
        const cls = "re-mm-dong-lbl" + (dc.isAct ? " is-active" : dc.isCat ? " is-cat" : "");
        gDongLabels.appendChild(
          svgEl("text", {
            x: "0",
            y: "0",
            "text-anchor": "middle",
            class: cls,
            transform: `translate(${chosen.wx.toFixed(2)},${chosen.wy.toFixed(2)}) scale(${(chosen.scale / mmK).toFixed(4)})`,
            "pointer-events": "none",
          }, dc.text)
        );
      });

      // 4) 동 확장 지도 내부 랜드마크(서울숲·석촌호수·올림픽공원·남산타워·두물머리 등) 아이콘·라벨 줌 연동 확대 + 비겹침 배치!
      if (mmLandmarkItems.length) {
        gMmLmLabels.innerHTML = "";
        const mmLmZoom = mmK <= 1.01 ? 1.0 : Math.min(2.15, Math.pow(mmK, 0.48));
        const lmCssPx = 8.8 * mmLmZoom * fBoost;
        const lmScale = (lmCssPx * invPx) / 12;
        const lmSteps = mmK > 1.05 ? [1.0, 0.80, 0.65] : [1.0];
        mmLandmarkItems.forEach((lm) => {
          if (mmK <= 1.01) {
            lm.g.setAttribute("transform", `translate(${lm.x.toFixed(2)},${lm.y.toFixed(2)})`);
          } else {
            lm.g.setAttribute("transform", `translate(${lm.x.toFixed(2)},${lm.y.toFixed(2)}) scale(${(lmPinScale / mmK).toFixed(4)})`);
          }
          const [lsx, lsy] = toScr(lm.x, lm.y);
          const lmInView = lsx >= mmVis.minX + 2 && lsx <= mmVis.maxX - 2 && lsy >= mmVis.minY + 2 && lsy <= mmVis.maxY - 2;
          lm.g.setAttribute("tabindex", lmInView ? "0" : "-1");
          if (lmInView) {
            if (typeof lm.g.removeAttribute === "function") lm.g.removeAttribute("aria-hidden");
          } else {
            lm.g.setAttribute("aria-hidden", "true");
            if (document && document.activeElement === lm.g && container && typeof container.focus === "function") {
              try { container.focus({ preventScroll: true }); } catch (_) { try { container.focus(); } catch (__) {} }
            }
            return;
          }
          let picked = null;
          for (let si = 0; si < lmSteps.length && !picked; si++) {
            const curLmScale = lmScale * lmSteps[si];
            const curLmFs = 12 * curLmScale;
            const curLmH = curLmFs * 1.24 + 4;
            const ltw = mmTextW(lm.name, curLmFs) * 1.06 + 8;
            const lmSelfR = 4.8 * lmPinScale + 1.2 * invPx;
            const upOff = Math.max(Math.ceil(lmSelfR + curLmFs * 0.28 + 2.5), Math.round(6 * lmPinScale + curLmFs * 0.35));
            const dnOff = Math.max(Math.ceil(lmSelfR + curLmFs * 0.96 + 2.5), Math.round(6 * lmPinScale + curLmFs * 0.95));
            const sidePad = Math.max(Math.ceil(lmSelfR + 2.5), Math.round(6 * lmPinScale + 3));
            const lmOffsets = [
              [0, -upOff],
              [0, dnOff],
              [1, 3],
              [-1, 3],
              [0, -(upOff + 7)],
              [0, dnOff + 7],
              [1, -upOff],
              [-1, -upOff],
              [1, dnOff - 2],
              [-1, dnOff - 2],
            ];
            for (let oi = 0; oi < lmOffsets.length; oi++) {
              const oxSign = lmOffsets[oi][0];
              const oyOff = lmOffsets[oi][1];
              const cxScr = lsx + (oxSign === 0 ? 0 : oxSign * (ltw / 2 + sidePad));
              const cyScr = lsy + oyOff;
              if (cxScr - ltw / 2 < mmVis.minX + 3 || cxScr + ltw / 2 > mmVis.maxX - 3 || cyScr - curLmFs < mmVis.minY + 3 || cyScr + 4 > mmVis.maxY - 3) continue;
              const box = { x: cxScr - ltw / 2, y: cyScr - curLmFs * 0.96 - 2, w: ltw, h: curLmH };
              if (!placed.some((b) => rectsOverlap(b, box))) {
                picked = { wx: (cxScr - mmTx) / mmK, wy: (cyScr - mmTy) / mmK, box, scale: curLmScale };
                break;
              }
            }
          }
          if (!picked) return;
          placed.push(picked.box);
          const lCls = "re-mm-lm-lbl" + (lm.kind === "lake" ? " re-mm-lm-lbl--lake" : lm.kind === "spot" ? " re-mm-lm-lbl--spot" : "");
          gMmLmLabels.appendChild(
            svgEl("text", {
              x: "0",
              y: "0",
              "text-anchor": "middle",
              class: lCls,
              transform: `translate(${picked.wx.toFixed(2)},${picked.wy.toFixed(2)}) scale(${(picked.scale / mmK).toFixed(4)})`,
              "pointer-events": "none",
            }, lm.name)
          );
        });
      }
    }

    renderDynamicLabelsAndZoom();
    // R31-04: 1회차 동 클릭 후 실제 뷰포트 이동(자동 패닝/배율 변경) 여부를 기록해 비이동 1× 인접동 클릭이 더블클릭으로 오인되지 않도록 보장!
    if (state && state._lastDongPolyClick && state._lastDongPolyClick.kb === initialKb) {
      const lc = state._lastDongPolyClick;
      lc.viewportShifted = Boolean(
        Math.hypot(mmTx - (lc.preTx || 0), mmTy - (lc.preTy || 0)) > 0.5 ||
        Math.abs(mmK - (lc.preK || 1)) > 0.001
      );
    }

    // 실제 브라우저 환경에서만 비겹침 하단 툴바(+/−/⌂/크게보기) + 드래그 패닝 + 핀치줌 + ResizeObserver 연결 (Node 샌드박스 테스트 안전!)
    if (typeof window !== "undefined" && typeof window.addEventListener === "function" && container.classList) {
      const mmClientToSvg = (clientX, clientY) => {
        try {
          const ctm = svg.getScreenCTM && svg.getScreenCTM();
          if (ctm) {
            const pt = svg.createSVGPoint();
            pt.x = clientX;
            pt.y = clientY;
            const p = pt.matrixTransform(ctm.inverse());
            return [p.x, p.y];
          }
        } catch (_) {}
        const r = svg.getBoundingClientRect();
        return [((clientX - r.left) / Math.max(1, r.width)) * W, ((clientY - r.top) / Math.max(1, r.height)) * H];
      };

      const zoomAt = (factor, cx, cy) => {
        const nk = Math.max(1, Math.min(5.0, mmK * factor));
        if (Math.abs(nk - mmK) < 0.001) return;
        mmTx = cx - ((cx - mmTx) / mmK) * nk;
        mmTy = cy - ((cy - mmTy) / mmK) * nk;
        mmK = nk;
        renderDynamicLabelsAndZoom();
      };

      // P1-D (WCAG 2.5.7 + 2.1.1): 미니맵 단일 클릭 방향 이동 및 키보드 방향키·확대·초기화 지원!
      const panMm = (dx, dy) => {
        if (mmK <= 1.01) {
          const nk = 1.45;
          mmTx = W / 2 - (W / 2) * nk;
          mmTy = H / 2 - (H / 2) * nk;
          mmK = nk;
        }
        mmTx += dx;
        mmTy += dy;
        renderDynamicLabelsAndZoom();
      };
      const resetMm = () => {
        mmK = 1;
        mmTx = 0;
        mmTy = 0;
        renderDynamicLabelsAndZoom();
      };

      if (isStaleRender()) return;
      container.classList.toggle("is-expanded", isExp);
      const splitWrapMm = typeof container.closest === "function" ? container.closest(".re-modal-split") : null;
      if (splitWrapMm && splitWrapMm.classList) splitWrapMm.classList.toggle("is-map-expanded", isExp);
      container.setAttribute("tabindex", "0");
      container.setAttribute("role", "region");
      container.setAttribute("aria-label", `${detailNameStr} 동별 확장 지도 (방향키 이동, +/− 확대, 0 초기화)`);

      // 실시간 상단 상태바 (CSS order:-1로 지도 상단 배치, DOM children[0]은 <svg> 유지!)
      const statusBar = document.createElement("div");
      statusBar.className = "re-mm-status";
      statusBar.setAttribute("aria-live", "polite");
      statusTextEl = document.createElement("span");
      statusTextEl.className = "re-mm-status-text";
      statusTextEl.textContent = activeBaseStatus();
      statusBar.appendChild(statusTextEl);
      if ((cleanDongPolys && cleanDongPolys.length) || mmLandmarkItems.length) {
        const keyWrap = document.createElement("span");
        keyWrap.className = "re-mm-key";
        if (cleanDongPolys && cleanDongPolys.length) {
          const k1 = document.createElement("span");
          k1.className = "re-mm-key-item";
          const s1 = document.createElement("span");
          s1.className = "re-mm-key-sw re-mm-key-sw--data";
          const l1 = document.createElement("span");
          l1.textContent = "대표 동";
          k1.appendChild(s1);
          k1.appendChild(l1);
          const k2 = document.createElement("span");
          k2.className = "re-mm-key-item";
          const s2 = document.createElement("span");
          s2.className = "re-mm-key-sw re-mm-key-sw--other";
          const l2 = document.createElement("span");
          l2.textContent = "인접 동";
          k2.appendChild(s2);
          k2.appendChild(l2);
          keyWrap.appendChild(k1);
          keyWrap.appendChild(k2);
        }
        if (mmLandmarkItems.length) {
          const k3 = document.createElement("span");
          k3.className = "re-mm-key-item";
          const s3 = document.createElement("span");
          s3.className = "re-mm-key-sw re-mm-key-sw--lm";
          const l3 = document.createElement("span");
          l3.textContent = "랜드마크";
          k3.appendChild(s3);
          k3.appendChild(l3);
          keyWrap.appendChild(k3);
        }
        statusBar.appendChild(keyWrap);
      }
      container.appendChild(statusBar);

      // P2-07 + P1-D: 깔끔하게 정돈된 하단 조작 바 (좌: 방향 패드, 우: 줌 + 크게 보기)
      const toolbar = document.createElement("div");
      toolbar.className = "re-mm-toolbar";

      const pStack = document.createElement("div");
      pStack.className = "re-mm-zoom-stack re-mm-pan-stack";
      pStack.setAttribute("role", "group");
      pStack.setAttribute("aria-label", "동 지도 방향 이동");
      [
        { lbl: "←", title: "왼쪽 이동", aria: "동 지도 왼쪽으로 이동", dx: 48, dy: 0 },
        { lbl: "↑", title: "위로 이동", aria: "동 지도 위로 이동", dx: 0, dy: 48 },
        { lbl: "↓", title: "아래로 이동", aria: "동 지도 아래로 이동", dx: 0, dy: -48 },
        { lbl: "→", title: "오른쪽 이동", aria: "동 지도 오른쪽으로 이동", dx: -48, dy: 0 },
      ].forEach((pd) => {
        const pb = document.createElement("button");
        pb.type = "button";
        pb.className = "re-mm-zbtn";
        pb.setAttribute("aria-label", pd.aria);
        pb.title = pd.title;
        pb.textContent = pd.lbl;
        pb.addEventListener("click", () => panMm(pd.dx, pd.dy));
        pStack.appendChild(pb);
      });
      toolbar.appendChild(pStack);

      const hintEl = document.createElement("span");
      hintEl.className = "re-mm-hint";
      hintEl.textContent = "휠·더블클릭 확대 · 드래그 이동 · 랜드마크·역 클릭";
      toolbar.appendChild(hintEl);

      const ctrlRow = document.createElement("div");
      ctrlRow.className = "re-mm-ctrl-row";

      const zStack = document.createElement("div");
      zStack.className = "re-mm-zoom-stack";
      zStack.setAttribute("role", "group");
      zStack.setAttribute("aria-label", "동 지도 확대 축소");
      const btnOut = document.createElement("button");
      btnOut.type = "button";
      btnOut.className = "re-mm-zbtn";
      btnOut.setAttribute("aria-label", "동 지도 축소");
      btnOut.title = "축소";
      btnOut.textContent = "−";
      btnOut.addEventListener("click", () => zoomAt(1 / 1.45, W / 2, H / 2));

      zLblEl = document.createElement("span");
      zLblEl.className = "re-mm-zval";
      zLblEl.textContent = `${mmK.toFixed(1)}×`;

      const btnIn = document.createElement("button");
      btnIn.type = "button";
      btnIn.className = "re-mm-zbtn";
      btnIn.setAttribute("aria-label", "동 지도 확대");
      btnIn.title = "확대";
      btnIn.textContent = "+";
      btnIn.addEventListener("click", () => zoomAt(1.45, W / 2, H / 2));

      const btnReset = document.createElement("button");
      btnReset.type = "button";
      btnReset.className = "re-mm-zbtn";
      btnReset.setAttribute("aria-label", "동 지도 기본 크기");
      btnReset.title = "기본 위치";
      btnReset.textContent = "⌂";
      btnReset.addEventListener("click", resetMm);

      zStack.appendChild(btnOut);
      zStack.appendChild(zLblEl);
      zStack.appendChild(btnIn);
      zStack.appendChild(btnReset);
      ctrlRow.appendChild(zStack);

      const onMmKeyDown = (ev) => {
        if (ev.ctrlKey || ev.metaKey || ev.altKey) return;
        const t = ev.target;
        const onCanvas = !t || t === container || t === svg || (typeof svg.contains === "function" && svg.contains(t));
        if (!onCanvas) return;
        if (ev.key === "ArrowLeft") { ev.preventDefault(); panMm(48, 0); }
        else if (ev.key === "ArrowRight") { ev.preventDefault(); panMm(-48, 0); }
        else if (ev.key === "ArrowUp") { ev.preventDefault(); panMm(0, 48); }
        else if (ev.key === "ArrowDown") { ev.preventDefault(); panMm(0, -48); }
        else if (ev.key === "+" || ev.key === "=") { ev.preventDefault(); zoomAt(1.35, W / 2, H / 2); }
        else if (ev.key === "-" || ev.key === "_") { ev.preventDefault(); zoomAt(1 / 1.35, W / 2, H / 2); }
        else if (ev.key === "0") { ev.preventDefault(); resetMm(); }
        else if (ev.key === "Escape" && peekPolyEl) {
          ev.preventDefault();
          if (typeof ev.stopPropagation === "function") ev.stopPropagation();
          clearPeekState();
          setMmStatus(defaultStatusLabel);
        }
      };

      // P1-02: 크게 보기 전환 시 viewBox 높이(248 <-> 380)와 컨테이너 크기 모두 확장해 실제 지도 영역 확대!
      const expBtn = document.createElement("button");
      expBtn.type = "button";
      expBtn.className = "re-mm-expand-btn";
      expBtn.setAttribute("aria-pressed", isExp ? "true" : "false");
      expBtn.textContent = isExp ? "✕ 작게" : "⛶ 크게";
      expBtn.title = isExp ? "동 지도 기본 크기로 축소" : "동 지도 크게 확대해 보기";
      expBtn.addEventListener("click", () => {
        // R19-P1-01 + R20-P1-01/P2-03 + R21-P1-01/P2-02 + R18-P1-02 + R27 + R28:
        // 사전 검증 전체를 try/finally로 보호하고, 매니페스트 게터 재진입(닫힘·전환·탭)·예외·소유권 변경을 일괄 차단!
        const drawerElExp = typeof document !== "undefined" ? document.getElementById("re-drawer") : null;
        const expReqSeq = state ? state.drawerReqSeq : 0;
        const expSelGen = state ? (state.drawerSelectGen || 0) : 0;
        const expEntryMmGen = state ? (state.mmRenderGen || 0) : 0;
        let kbRef = initialKb;
        if (!kbRef && state && state.activeDrawerRelease && state.activeDrawerRelease.kbCode) {
          kbRef = state.activeDrawerRelease.kbCode;
        }
        if (!kbRef && detail) {
          try { kbRef = detail.kb_code || null; } catch (_) { kbRef = null; }
        }
        const isExpDrawerDead = () => Boolean(
          (state && state.drawerReqSeq !== expReqSeq) ||
          (drawerElExp && drawerElExp.hidden) ||
          !state ||
          !state.activeDrawerRelease ||
          (kbRef && state.activeDrawerRelease.kbCode !== kbRef)
        );
        let ok = false;
        let dTag = "";
        let dRid = null;
        let postRenderGen = expEntryMmGen;
        let wasSuperseded = false;
        const reconcileExpOwnership = () => {
          if (typeof reconcileLiveDrawerOwnership === "function") {
            const didRec = reconcileLiveDrawerOwnership(kbRef, activeDongName, detail);
            if (didRec) {
              ok = true;
              postRenderGen = state ? (state.mmRenderGen || 0) : postRenderGen;
            }
            return;
          }
          if (
            kbRef &&
            typeof isPolysStillBackedByLiveCache === "function" &&
            state &&
            typeof state.getActiveDrawerDongs === "function"
          ) {
            const curActiveExp = state.getActiveDrawerDongs(kbRef);
            if (curActiveExp && !isPolysStillBackedByLiveCache(kbRef, curActiveExp)) {
              if (typeof state.onDrawerDongCorrupt === "function") {
                try { state.onDrawerDongCorrupt(kbRef); } catch (_) {}
              }
              const curDongExp = state.selectedDongName !== undefined ? state.selectedDongName : activeDongName;
              ok = safeRenderDongMinimap(container, detail, null, curDongExp);
              postRenderGen = state ? (state.mmRenderGen || 0) : postRenderGen;
            }
          }
        };
        try {
          if (isExpDrawerDead()) {
            wasSuperseded = true;
            return;
          }
          let expPolys = state && typeof state.getActiveDrawerDongs === "function" && kbRef
            ? state.getActiveDrawerDongs(kbRef)
            : seoulDongPolys;
          if (expPolys != null && kbRef && state && state.activeDrawerRelease && state.activeDrawerRelease.kbCode === kbRef) {
            const stillValid = typeof isActiveDrawerDongsStillValid === "function"
              ? isActiveDrawerDongsStillValid(kbRef, expPolys)
              : (typeof isPolysStillBackedByLiveCache === "function" && isPolysStillBackedByLiveCache(kbRef, expPolys));
            if (
              isExpDrawerDead() ||
              (state && ((state.drawerSelectGen || 0) !== expSelGen || (state.mmRenderGen || 0) !== expEntryMmGen))
            ) {
              wasSuperseded = true;
              return;
            }
            if (!stillValid) {
              expPolys = null;
              if (typeof state.onDrawerDongCorrupt === "function") {
                try { state.onDrawerDongCorrupt(kbRef); } catch (_) {}
              }
            }
          }
          if (
            isExpDrawerDead() ||
            (state && ((state.drawerSelectGen || 0) !== expSelGen || (state.mmRenderGen || 0) !== expEntryMmGen))
          ) {
            wasSuperseded = true;
            return;
          }
          const next = !isExp;
          if (state) state.minimapExpanded = next;
          const preExpGen = state ? (state.mmRenderGen || 0) : 0;
          const expectedExpGen = preExpGen + 1;
          ok = safeRenderDongMinimap(container, detail, expPolys, activeDongName);
          postRenderGen = state ? (state.mmRenderGen || 0) : expectedExpGen;
          const isOwnInternalFallback = Boolean(
            state &&
            postRenderGen === expectedExpGen + 1 &&
            state.mmLastFallbackFromGen === expectedExpGen
          );
          if (isExpDrawerDead() || (state && postRenderGen !== expectedExpGen && !isOwnInternalFallback)) {
            wasSuperseded = true;
          }
          if (!wasSuperseded && kbRef && state && state.regionsReady && state.releaseTag && state.runId != null && typeof openRegionDrawer === "function") {
            try {
              dTag = typeof detail.release_tag === "string" ? detail.release_tag.trim() : "";
              dRid = typeof parseStrictRunId === "function" ? parseStrictRunId(detail.run_id) : null;
            } catch (_) {
              dTag = "";
              dRid = null;
            }
            if (isExpDrawerDead() || (state && state.mmRenderGen !== postRenderGen)) {
              wasSuperseded = true;
            }
          }
        } finally {
          reconcileExpOwnership();
        }
        if (wasSuperseded || isExpDrawerDead()) return;
        if (kbRef && dTag && dRid != null && state && state.regionsReady && state.releaseTag && state.runId != null && typeof openRegionDrawer === "function") {
          if (dTag !== String(state.releaseTag) || dRid !== Number(state.runId)) {
            const pend = state.activeDrawerPendingRefresh;
            const alreadyRefreshing = Boolean(pend && pend.kbCode === kbRef && pend.releaseTag === String(state.releaseTag) && pend.runId === Number(state.runId));
            if (!alreadyRefreshing) {
              openRegionDrawer(kbRef, state.selectedDongName, state.selectedComplexName, state.lastFocusTrigger, { preserveInteractiveState: true });
            }
          }
        }
        const nextBtn = ok ? container.querySelector(".re-mm-expand-btn") : null;
        const fallbackFocus =
          nextBtn ||
          document.querySelector("#re-drawer-dong-tabs .re-dong-tab.active, #re-drawer-dong-tabs .re-dong-tab") ||
          document.querySelector("#re-drawer-complex-cards .re-complex-pick-btn") ||
          document.getElementById("re-drawer-close");
        if (fallbackFocus && typeof fallbackFocus.focus === "function") {
          try { fallbackFocus.focus(); } catch (_) {}
        }
      });
      ctrlRow.appendChild(expBtn);
      toolbar.appendChild(ctrlRow);
      if (isStaleRender()) return;
      container.appendChild(toolbar);

      // P2-06 + R8-P2-02 + R9-P2-06: 미니맵 전체 생성·버튼·리스너·ResizeObserver를 단일 트랜잭션으로 보호!
      const ptrs = new Map();
      let dragging = false, activePid = null, moved = false, startPt = [0, 0], stx = 0, sty = 0;
      let pDist = 0, pK = 1, pMid = [0, 0], pTx = 0, pTy = 0;
      let dragResetTimer = null;

      const onDown = (ev) => {
        if (ev.button !== 0 && ev.pointerType === "mouse") return;
        if (dragResetTimer) {
          clearTimeout(dragResetTimer);
          dragResetTimer = null;
        }
        ptrs.set(ev.pointerId, { x: ev.clientX, y: ev.clientY });
        if (ptrs.size === 2) {
          const arr = Array.from(ptrs.values());
          pDist = Math.max(10, Math.hypot(arr[1].x - arr[0].x, arr[1].y - arr[0].y));
          pK = mmK; pTx = mmTx; pTy = mmTy;
          pMid = mmClientToSvg((arr[0].x + arr[1].x) / 2, (arr[0].y + arr[1].y) / 2);
          dragging = false; activePid = null; moved = true;
          svg.setAttribute("data-mm-dragging", "1");
          return;
        }
        if (activePid !== null || mmK <= 1.01) return;
        activePid = ev.pointerId;
        dragging = true;
        moved = false;
        startPt = mmClientToSvg(ev.clientX, ev.clientY);
        stx = mmTx;
        sty = mmTy;
        svg.setAttribute("data-mm-dragging", "0");
      };
      const onMove = (ev) => {
        if (ptrs.has(ev.pointerId)) ptrs.set(ev.pointerId, { x: ev.clientX, y: ev.clientY });
        if (ptrs.size === 2 && pDist > 0) {
          const arr = Array.from(ptrs.values());
          const dist = Math.max(10, Math.hypot(arr[1].x - arr[0].x, arr[1].y - arr[0].y));
          const curMid = mmClientToSvg((arr[0].x + arr[1].x) / 2, (arr[0].y + arr[1].y) / 2);
          const nk = Math.max(1, Math.min(5.0, pK * (dist / pDist)));
          mmTx = curMid[0] - ((pMid[0] - pTx) / pK) * nk;
          mmTy = curMid[1] - ((pMid[1] - pTy) / pK) * nk;
          mmK = nk;
          renderDynamicLabelsAndZoom();
          return;
        }
        if (!dragging || ev.pointerId !== activePid) return;
        const cur = mmClientToSvg(ev.clientX, ev.clientY);
        const dx = cur[0] - startPt[0];
        const dy = cur[1] - startPt[1];
        if (Math.hypot(dx, dy) > 4) {
          moved = true;
          svg.setAttribute("data-mm-dragging", "1");
        }
        mmTx = stx + dx;
        mmTy = sty + dy;
        renderDynamicLabelsAndZoom();
      };
      const onUp = (ev) => {
        const wasPinch = pDist > 0;
        if (ev && ev.pointerId != null) ptrs.delete(ev.pointerId);
        if (ptrs.size < 2) pDist = 0;
        // 2손가락 핀치에서 1손가락만 뗀 경우 남은 손가락으로 끊김 없이 연속 패닝 전환!
        if (wasPinch && ptrs.size === 1 && mmK > 1.01) {
          const rem = Array.from(ptrs.entries())[0];
          activePid = rem[0];
          dragging = true;
          moved = true;
          startPt = mmClientToSvg(rem[1].x, rem[1].y);
          stx = mmTx;
          sty = mmTy;
          return;
        }
        if (activePid === null) {
          if (moved && ptrs.size === 0) {
            if (dragResetTimer) clearTimeout(dragResetTimer);
            dragResetTimer = setTimeout(() => { svg.setAttribute("data-mm-dragging", "0"); dragResetTimer = null; }, 40);
          }
          return;
        }
        if (ev && ev.pointerId != null && ev.pointerId !== activePid) return;
        activePid = null;
        dragging = false;
        if (moved) {
          if (dragResetTimer) clearTimeout(dragResetTimer);
          dragResetTimer = setTimeout(() => { svg.setAttribute("data-mm-dragging", "0"); dragResetTimer = null; }, 40);
        }
      };

      const onFontOrResize = () => {
        if (isStaleRender()) return;
        renderDynamicLabelsAndZoom();
      };
      const onMmDblClick = (ev) => {
        if (ev.target && ev.target.closest && ev.target.closest("[data-pin-complex], .re-mm-station-dot, .re-mm-lm-pin")) return;
        const [cx, cy] = mmClientToSvg(ev.clientX, ev.clientY);
        zoomAt(mmK >= 4.5 ? 1 / mmK : 1.6, cx, cy);
      };
      const onMmBgClick = (ev) => {
        if (svg.getAttribute("data-mm-dragging") === "1") return;
        if (ev.target && ev.target.closest && ev.target.closest("[data-admin-dong], [data-pin-complex], .re-mm-station-dot, .re-mm-lm-pin")) return;
        const prevClick = state && state._lastDongPolyClick;
        const nowTs = Date.now();
        const cxEv = Number(ev.clientX), cyEv = Number(ev.clientY);
        if (
          prevClick && prevClick.kb === initialKb && prevClick.matchedName &&
          prevClick.viewportShifted === true &&
          (nowTs - prevClick.at) <= 420 &&
          Number.isFinite(cxEv) && Number.isFinite(cyEv) &&
          Number.isFinite(prevClick.clientX) && Number.isFinite(prevClick.clientY) &&
          Math.hypot(cxEv - prevClick.clientX, cyEv - prevClick.clientY) <= 10
        ) {
          state._lastDongPolyClick = null;
          state._autoZoomDongDbl = { wx: prevClick.wx, wy: prevClick.wy };
          const livePolys = state && typeof state.getActiveDrawerDongs === "function" && initialKb ? state.getActiveDrawerDongs(initialKb) : seoulDongPolys;
          selectDongInDrawer(detail, livePolys, prevClick.matchedName, null, false, { type: "dongPoly", name: prevClick.name }, initialKb);
        }
      };
      const onMmWheel = (ev) => {
        const zoomIn = ev.deltaY < 0;
        if (!zoomIn && mmK <= 1.01 && !ev.ctrlKey && !ev.metaKey) return;
        ev.preventDefault();
        const [cx, cy] = mmClientToSvg(ev.clientX, ev.clientY);
        zoomAt(zoomIn ? 1.22 : 1 / 1.22, cx, cy);
      };

      // R28 (R27-P2-08): 닫힘·재진입으로 이미 구 세대가 된 렌더는 ResizeObserver·전역 리스너를 절대 등록하지 않음!
      if (isStaleRender()) return;
      addMmClean(() => {
        if (dragResetTimer) {
          clearTimeout(dragResetTimer);
          dragResetTimer = null;
        }
      });
      onMmManaged(container, "keydown", onMmKeyDown);
      if (typeof ResizeObserver === "function") {
        const ro = new ResizeObserver(onFontOrResize);
        addMmClean(() => {
          try { ro.disconnect(); } catch (_) {}
        });
        ro.observe(container);
      }
      onMmManaged(svg, "pointerdown", onDown);
      onMmManaged(window, "pointermove", onMove);
      onMmManaged(window, "pointerup", onUp);
      onMmManaged(window, "pointercancel", onUp);
      onMmManaged(window, "krx:fontchange", onFontOrResize);
      onMmManaged(window, "resize", onFontOrResize);
      onMmManaged(svg, "click", onMmBgClick);
      onMmManaged(svg, "dblclick", onMmDblClick);
      onMmManaged(svg, "wheel", onMmWheel, { passive: false });
    }
    } catch (mmErr) {
      if (isStaleRender()) {
        while (mmCleanups.length) {
          try { mmCleanups.pop()(); } catch (_) {}
        }
        if (typeof reconcileLiveDrawerOwnership === "function") {
          reconcileLiveDrawerOwnership(initialKb, activeDongName, detail);
        }
        return;
      }
      if (state && typeof state.mmCleanup === "function") {
        try { state.mmCleanup(); } catch (_) {}
        state.mmCleanup = null;
      }
      if (state) {
        state.mmView = null;
        state.minimapExpanded = false;
        state.peekDongKb = null;
        state.peekDongName = null;
        state.peekDongMsg = null;
        state.clearActivePeek = null;
      }
      if (container.classList) {
        container.classList.remove("is-zoomed");
        container.classList.remove("is-expanded");
      }
      const splitWrapErr = typeof container.closest === "function" ? container.closest(".re-modal-split") : null;
      if (splitWrapErr && splitWrapErr.classList) splitWrapErr.classList.remove("is-map-expanded");
      if (typeof container.removeAttribute === "function") {
        container.removeAttribute("tabindex");
        container.removeAttribute("role");
        container.removeAttribute("aria-label");
      }
      container.innerHTML = "";
      throw mmErr;
    }
  }

  function safeRenderDongMinimap(container, detail, seoulDongPolys, activeDongName) {
    if (!container) return false;
    let safeKb = null;
    try { safeKb = detail && detail.kb_code ? detail.kb_code : null; } catch (_) {}
    try {
      renderDongMinimap(container, detail, seoulDongPolys, activeDongName);
      return true;
    } catch (_) {
      if (state && typeof state.mmCleanup === "function") {
        try { state.mmCleanup(); } catch (__) {}
        state.mmCleanup = null;
      }
      if (state) {
        state.mmView = null;
        state.minimapExpanded = false;
        state.peekDongKb = null;
        state.peekDongName = null;
        state.peekDongMsg = null;
        state.clearActivePeek = null;
        if (seoulDongPolys != null && safeKb) {
          safeDropDongCacheKey(false, safeKb, true);
          safeDropDongCacheKey(true, safeKb, true);
        }
      }
      if (container.classList) {
        container.classList.remove("is-zoomed");
        container.classList.remove("is-expanded");
      }
      const splitWrapErr = typeof container.closest === "function" ? container.closest(".re-modal-split") : null;
      if (splitWrapErr && splitWrapErr.classList) splitWrapErr.classList.remove("is-map-expanded");
      if (typeof container.removeAttribute === "function") {
        container.removeAttribute("tabindex");
        container.removeAttribute("role");
        container.removeAttribute("aria-label");
      }
      container.innerHTML = '<div class="muted" style="padding:14px;font-size:12.5px;">동별 확장 지도를 초기화하지 못했습니다. 아래 대표 단지 목록은 정상 확인할 수 있습니다.</div>';
      if (seoulDongPolys != null && safeKb && state && typeof state.onDrawerDongCorrupt === "function") {
        try { state.onDrawerDongCorrupt(safeKb); } catch (__) {}
      }
      return false;
    }
  }

  function renderDongComplexCards(cardsBox, detail, seoulDongPolys, activeDongName, highlightComplexName, scrollToCard, expectedSelGen, knownKb) {
    let cardsKb = knownKb || (state && state.activeDrawerRelease && state.activeDrawerRelease.kbCode) || null;
    if (!cardsKb && detail) {
      try { cardsKb = detail.kb_code || null; } catch (_) {}
    }
    const dongs = detail.dongs || [];
    const targetDongs = activeDongName ? dongs.filter((d) => d.name === activeDongName) : dongs;
    if (!targetDongs.length) {
      if (expectedSelGen != null && state && state.drawerSelectGen !== expectedSelGen) return;
      cardsBox.innerHTML = '<div class="muted">등록된 대표 동·단지 정보가 없습니다.</div>';
      return;
    }
    let html = "";
    targetDongs.forEach((d) => {
      html += `
        <div style="border:1px solid var(--line);border-radius:12px;padding:12px 13px;background:var(--surface);">
          <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:6px;margin-bottom:6px;">
            <div>
              <strong style="font-size:1.02rem;">${esc(d.name)}</strong>
              <span class="muted" style="font-size:12px;margin-left:6px;">${esc(d.commute)}</span>
            </div>
            <div style="font-size:12.5px;font-weight:700;font-variant-numeric:tabular-nums;">
              추정 ${Number(d.sale_eok).toFixed(1)}억 <span class="muted">· 전세 ${Number(d.jeonse_eok).toFixed(1)}억 (${Number(d.jeonse_ratio).toFixed(0)}%)</span>
            </div>
          </div>
          <p class="muted" style="margin:0 0 10px;font-size:12.5px;line-height:1.45;">${esc(d.summary)}</p>
          <div class="re-complex-grid">
      `;
      (d.complexes || []).forEach((cx) => {
        const verd = budgetVerdict(cx.sale_eok, detail.reg_status);
        const isHi = highlightComplexName && cx.name === highlightComplexName;
        const naverQ = encodeURIComponent(`${detail.name} ${cx.name} 아파트 시세 실거래`);
        const yrBadge = cx.pre_completion ? `${esc(cx.year)}년 입주예정` : `${esc(cx.year)}년 준공`;
        html += `
          <article class="re-complex-card${isHi ? " highlighted" : ""}" data-complex-name="${esc(cx.name)}" data-complex-dong="${esc(d.name)}">
            <div class="re-complex-top">
              <button type="button" class="re-complex-pick-btn" data-complex-pick="1" aria-pressed="${isHi ? "true" : "false"}" aria-label="${esc(cx.name)} 지도 핀 강조">
                <span class="re-complex-name">${esc(cx.name)}</span>
                <span class="muted" style="font-size:11.5px;">${Number(cx.households).toLocaleString()}세대 · ${yrBadge}</span>
              </button>
              <span class="re-complex-tag">${esc(cx.tag)}</span>
            </div>
            <div class="re-complex-prices">
              <div><div class="muted" style="font-size:10.5px;">단지 참고가(84㎡)</div><strong>${Number(cx.sale_eok).toFixed(1)}억</strong></div>
              <div><div class="muted" style="font-size:10.5px;">전세 참고 / 비율</div><strong>${Number(cx.jeonse_eok).toFixed(1)}억 <span class="muted">(${Number(cx.jeonse_ratio).toFixed(0)}%)</span></strong></div>
              <div><div class="muted" style="font-size:10.5px;">갭(매매-전세)</div><strong>${Number(cx.gap_eok).toFixed(1)}억</strong></div>
            </div>
            <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:6px;font-size:12px;">
              <span>🚇 ${esc(cx.station)}</span>
              <span class="re-budget-pill ${verd.cls}">${esc(verd.txt)}</span>
            </div>
            ${estimateComplexLoanHtml(cx.sale_eok, detail.reg_status)}
            <div class="re-complex-foot">
              <span class="muted">${esc(cx.note)}</span>
              <a class="re-complex-naver-link" href="https://search.naver.com/search.naver?query=${naverQ}" target="_blank" rel="noopener noreferrer" data-ext-link="1">네이버 시세 ↗</a>
            </div>
          </article>
        `;
      });
      html += `</div></div>`;
    });
    if (expectedSelGen != null && state && state.drawerSelectGen !== expectedSelGen) return;
    cardsBox.innerHTML = html;

    // P2-03 + WCAG 4.1.2 + P1-10 + R21-P1-01: 잔존 카드 클릭도 항상 라이브 드로어 소유 폴리곤 참조로 해석해 무효화된 구 경계 재출현 원천 차단!
    cardsBox.querySelectorAll(".re-complex-card").forEach((card) => {
      const onSelectCard = (ev) => {
        if (ev.target && ev.target.closest("[data-ext-link]")) return;
        const cname = card.getAttribute("data-complex-name");
        const dname = card.getAttribute("data-complex-dong");
        if (cname) {
          const livePolys = typeof state.getActiveDrawerDongs === "function" && cardsKb ? state.getActiveDrawerDongs(cardsKb) : seoulDongPolys;
          state._autoFocusComplex = true;
          selectDongInDrawer(detail, livePolys, activeDongName || dname, cname, false, { type: "card", name: cname }, cardsKb);
        }
      };
      card.addEventListener("click", onSelectCard);
    });

    if (highlightComplexName && scrollToCard) {
      const escName = typeof CSS !== "undefined" && typeof CSS.escape === "function"
        ? CSS.escape(highlightComplexName)
        : String(highlightComplexName).replace(/["\\]/g, "\\$&");
      const target = cardsBox.querySelector(`[data-complex-name="${escName}"]`);
      if (target && typeof target.scrollIntoView === "function") target.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  }

  function selectDongInDrawer(detail, seoulDongPolys, dongName, complexName, scrollToCard, focusTarget, knownKb) {
    const mySelGen = state ? (state.drawerSelectGen = (state.drawerSelectGen || 0) + 1) : 1;
    const myReqSeq = state ? state.drawerReqSeq : 0;
    const drawerElSel = typeof document !== "undefined" ? document.getElementById("re-drawer") : null;
    const isStaleSelect = () => Boolean(state && state.drawerSelectGen !== mySelGen);
    let kbRef = knownKb || (state.activeDrawerRelease && state.activeDrawerRelease.kbCode) || null;
    if (!kbRef && detail) {
      try { kbRef = detail.kb_code || null; } catch (_) {}
    }
    if (!kbRef && state.selectedKb) kbRef = state.selectedKb;
    const isSelectDead = () => Boolean(
      isStaleSelect() ||
      (state && state.drawerReqSeq !== myReqSeq) ||
      (drawerElSel && drawerElSel.hidden) ||
      (state && state.activeDrawerRelease && kbRef && state.activeDrawerRelease.kbCode !== kbRef) ||
      (state && !state.activeDrawerRelease && kbRef && state.selectedKb !== kbRef)
    );
    let mmOk = false;
    let mmBox = null;
    let cardsBox = null;
    let tabsBox = null;
    let resolvedTarget = focusTarget || null;
    const reconcileSelectOwnership = () => {
      if (reconcileLiveDrawerOwnership(kbRef, dongName, detail) && !isSelectDead()) {
        mmOk = true;
      }
    };
    try {
      if (isSelectDead()) return;
      // R18-P1-01 + R20-P1-01/P2-03 + R21-P1-01 + R25 (R24-P2-01) + R28 (R27-P2-09): 빈 서명·불일치 매니페스트·축출된 캐시 배열의 재렌더를 무조건 차단!
      if (seoulDongPolys != null && kbRef && state.activeDrawerRelease && state.activeDrawerRelease.kbCode === kbRef) {
        const validInit = isActiveDrawerDongsStillValid(kbRef, seoulDongPolys);
        if (isSelectDead()) return;
        if (!validInit) {
          seoulDongPolys = null;
          if (typeof state.onDrawerDongCorrupt === "function") {
            try { state.onDrawerDongCorrupt(kbRef); } catch (_) {}
          }
          if (isSelectDead()) return;
        }
      }
      // R18-P1-02 + R20-P1-01 + R27 (R26-P2-01/P2-03): 열린 드로어 탭·핀·재시도 콜백이 구 세대 상세를 렌더하려 하면 최신 세대로 재동기화!
      if (kbRef && state.regionsReady && state.releaseTag && state.runId != null) {
        let dTag = "";
        let dRid = null;
        try {
          dTag = typeof detail.release_tag === "string" ? detail.release_tag.trim() : "";
          dRid = parseStrictRunId(detail.run_id);
        } catch (_) {
          dTag = "";
          dRid = null;
        }
        if (isSelectDead()) return;
        if (seoulDongPolys != null && !isActiveDrawerDongsStillValid(kbRef, seoulDongPolys)) {
          if (isSelectDead()) return;
          seoulDongPolys = null;
          if (typeof state.onDrawerDongCorrupt === "function") {
            try { state.onDrawerDongCorrupt(kbRef); } catch (_) {}
          }
        }
        if (isSelectDead()) return;
        if (dTag && dRid != null && (dTag !== String(state.releaseTag) || dRid !== Number(state.runId))) {
          const pend = state.activeDrawerPendingRefresh;
          const alreadyRefreshing = Boolean(pend && pend.kbCode === kbRef && pend.releaseTag === String(state.releaseTag) && pend.runId === Number(state.runId));
          if (!alreadyRefreshing) {
            openRegionDrawer(kbRef, dongName || null, complexName || null, state.lastFocusTrigger, { preserveInteractiveState: true });
            return;
          }
        }
      }
      state.selectedDongName = dongName;
      state.selectedComplexName = complexName || null;
      // P1-04 (Round 9): focusTarget 미지정 갱신(예: 동 경계 재시도 완료) 시 교체 대상(mmBox·cardsBox) 내부의 활성 포커스(핀·확대버튼·단지버튼·시세링크)를 자동 보존!
      if (!resolvedTarget && typeof document !== "undefined" && document.activeElement) {
        const aePrev = document.activeElement;
        const prevMm = document.getElementById("re-drawer-minimap");
        const prevCards = document.getElementById("re-drawer-complex-cards");
        if (prevMm && (aePrev === prevMm || (typeof prevMm.contains === "function" && prevMm.contains(aePrev)))) {
          if (aePrev === prevMm) {
            resolvedTarget = { type: "mmBox" };
          } else {
            const pinNm = typeof aePrev.getAttribute === "function" ? aePrev.getAttribute("data-pin-complex") : null;
            const dongNm = typeof aePrev.getAttribute === "function" ? aePrev.getAttribute("data-admin-dong") : null;
            const ariaNm = typeof aePrev.getAttribute === "function" ? aePrev.getAttribute("aria-label") : null;
            if (pinNm) resolvedTarget = { type: "pin", name: pinNm };
            else if (dongNm) resolvedTarget = { type: "dongPoly", name: dongNm };
            else if (ariaNm) resolvedTarget = { type: "mmBtn", ariaLabel: ariaNm };
            else if (aePrev.classList && aePrev.classList.contains("re-mm-expand-btn")) resolvedTarget = { type: "mmExpand" };
            else resolvedTarget = { type: "mmBox" };
          }
        } else if (prevCards && (aePrev === prevCards || (typeof prevCards.contains === "function" && prevCards.contains(aePrev)))) {
          const cardEl = typeof aePrev.closest === "function" ? aePrev.closest("[data-complex-name]") : null;
          const cName = cardEl ? cardEl.getAttribute("data-complex-name") : null;
          const href = typeof aePrev.getAttribute === "function" ? aePrev.getAttribute("href") : null;
          const isExt = Boolean(href || (typeof aePrev.hasAttribute === "function" && aePrev.hasAttribute("data-ext-link")));
          if (cName && isExt) {
            const links = cardEl && typeof cardEl.querySelectorAll === "function"
              ? Array.from(cardEl.querySelectorAll("a[data-ext-link], a[href]"))
              : [];
            const linkIdx = links.indexOf(aePrev);
            resolvedTarget = { type: "cardLink", name: cName, href: href || "", index: linkIdx >= 0 ? linkIdx : 0 };
          } else if (cName) {
            resolvedTarget = { type: "card", name: cName };
          }
        }
      }
      tabsBox = document.getElementById("re-drawer-dong-tabs");
      if (tabsBox) {
        tabsBox.querySelectorAll(".re-dong-tab").forEach((btn) => {
          const dn = btn.getAttribute("data-dong") || "";
          const isAct = dn === (dongName || "");
          btn.classList.toggle("active", isAct);
          btn.setAttribute("aria-pressed", isAct ? "true" : "false");
        });
      }
      mmBox = document.getElementById("re-drawer-minimap");
      mmOk = mmBox ? safeRenderDongMinimap(mmBox, detail, seoulDongPolys, dongName) : false;
      if (isSelectDead()) return;
      const postMmPolys = typeof state.getActiveDrawerDongs === "function" && kbRef
        ? state.getActiveDrawerDongs(kbRef)
        : seoulDongPolys;
      cardsBox = document.getElementById("re-drawer-complex-cards");
      if (cardsBox) {
        try {
          renderDongComplexCards(cardsBox, detail, postMmPolys, dongName, complexName, Boolean(scrollToCard), mySelGen, kbRef);
        } catch (_) {
          if (!isSelectDead()) {
            cardsBox.innerHTML = '<div class="muted" style="padding:12px;font-size:12.5px;">대표 단지 카드를 초기화하지 못했습니다.</div>';
          }
        }
      }
      if (isSelectDead()) return;
    } finally {
      reconcileSelectOwnership();
    }
    if (isSelectDead()) return;

    // P1-10 + P1-01 + P1-04 (WCAG 2.4.11): DOM 갱신 직후 가시성을 확인해 비가시 요소 복귀·body 이탈 모두 원천 차단!
    if (resolvedTarget) {
      const cssEsc = (s) => (typeof CSS !== "undefined" && typeof CSS.escape === "function"
        ? CSS.escape(String(s))
        : String(s).replace(/["\\]/g, "\\$&"));
      const isVisibleFocusable = (el) => {
        if (!el || typeof el.focus !== "function") return false;
        if (el.isConnected === false) return false;
        if (typeof el.getAttribute === "function") {
          if (el.getAttribute("aria-hidden") === "true") return false;
          if (el.getAttribute("tabindex") === "-1") return false;
          const tag = String(el.tagName || "").toLowerCase();
          if (tag !== "button" && tag !== "a" && tag !== "input" && tag !== "select" && el.getAttribute("tabindex") == null) {
            return false;
          }
        }
        return true;
      };
      let restoreEl = null;
      if (resolvedTarget.type === "pin" && mmOk && mmBox && resolvedTarget.name) {
        restoreEl = mmBox.querySelector(`[data-pin-complex="${cssEsc(resolvedTarget.name)}"]`);
      } else if (resolvedTarget.type === "card" && cardsBox && resolvedTarget.name) {
        restoreEl = cardsBox.querySelector(`[data-complex-name="${cssEsc(resolvedTarget.name)}"] .re-complex-pick-btn`);
      } else if (resolvedTarget.type === "cardLink" && cardsBox && resolvedTarget.name) {
        const cardNode = cardsBox.querySelector(`[data-complex-name="${cssEsc(resolvedTarget.name)}"]`);
        if (cardNode) {
          const links = Array.from(cardNode.querySelectorAll("a[data-ext-link], a[href]"));
          restoreEl = (resolvedTarget.href ? links.find((a) => a.getAttribute("href") === resolvedTarget.href) : null)
            || links[resolvedTarget.index || 0]
            || cardNode.querySelector(".re-complex-pick-btn");
        }
      } else if (resolvedTarget.type === "mmBtn" && mmOk && mmBox && resolvedTarget.ariaLabel) {
        restoreEl = mmBox.querySelector(`[aria-label="${cssEsc(resolvedTarget.ariaLabel)}"]`);
      } else if (resolvedTarget.type === "mmExpand" && mmOk && mmBox) {
        restoreEl = mmBox.querySelector(".re-mm-expand-btn");
      } else if (resolvedTarget.type === "mmBox" && mmOk && mmBox) {
        restoreEl = mmBox;
      } else if (resolvedTarget.type === "dongPoly" && mmOk && mmBox && resolvedTarget.name) {
        restoreEl = mmBox.querySelector(`[data-admin-dong="${cssEsc(resolvedTarget.name)}"]`);
      } else if (resolvedTarget.type === "dongTab" && tabsBox) {
        restoreEl = tabsBox.querySelector(`.re-dong-tab[data-dong="${cssEsc(resolvedTarget.name || "")}"]`);
      } else if (resolvedTarget.type === "ext") {
        restoreEl = document.querySelector("#re-drawer-head .re-drawer-ext-btn");
      } else if (resolvedTarget.type === "dongsRetry") {
        restoreEl = document.getElementById("re-dongs-retry-btn");
      } else if (resolvedTarget.type === "close") {
        restoreEl = document.getElementById("re-drawer-close");
      }
      if (!isVisibleFocusable(restoreEl) && cardsBox && complexName) {
        restoreEl = cardsBox.querySelector(`[data-complex-name="${cssEsc(complexName)}"] .re-complex-pick-btn`);
      }
      if (!isVisibleFocusable(restoreEl) && mmOk && mmBox) {
        // 자동 팬으로 동 폴리곤이 화면 밖으로 밀린 경우 가시화된 대표 단지 핀 → 동 탭 → 미니맵 컨테이너 순으로 안전 이전!
        const visPins = Array.from(mmBox.querySelectorAll('[data-pin-complex][tabindex="0"]'));
        const dongPin = dongName
          ? visPins.find((el) => (el.getAttribute("aria-label") || "").includes(`(${dongName},`))
          : null;
        restoreEl = dongPin || visPins[0] || null;
      }
      if (!isVisibleFocusable(restoreEl) && tabsBox) {
        restoreEl = (dongName ? tabsBox.querySelector(`.re-dong-tab[data-dong="${cssEsc(dongName)}"]`) : null)
          || tabsBox.querySelector(".re-dong-tab.active, .re-dong-tab");
      }
      if (!isVisibleFocusable(restoreEl) && mmOk && mmBox) {
        restoreEl = mmBox;
      }
      if (!isVisibleFocusable(restoreEl) && cardsBox) {
        restoreEl = cardsBox.querySelector(".re-complex-pick-btn");
      }
      if (!isVisibleFocusable(restoreEl)) {
        restoreEl = document.getElementById("re-drawer-close");
      }
      if (isVisibleFocusable(restoreEl)) {
        try { restoreEl.focus(); } catch (_) {}
      }
    }
  }

  function captureDrawerFocusTarget() {
    if (typeof document === "undefined" || !document.activeElement) return null;
    const aePrev = document.activeElement;
    const drawer = document.getElementById("re-drawer");
    if (!drawer || drawer.hidden || (aePrev !== drawer && typeof drawer.contains === "function" && !drawer.contains(aePrev))) {
      return null;
    }
    if (aePrev.id === "re-drawer-close") return { type: "close" };
    if (aePrev.id === "re-dongs-retry-btn") return { type: "dongsRetry" };
    if (aePrev.classList && aePrev.classList.contains("re-drawer-ext-btn")) return { type: "ext" };
    const prevTabs = document.getElementById("re-drawer-dong-tabs");
    if (prevTabs && (aePrev === prevTabs || (typeof prevTabs.contains === "function" && prevTabs.contains(aePrev)))) {
      const dn = typeof aePrev.getAttribute === "function" ? aePrev.getAttribute("data-dong") : null;
      if (dn !== null) return { type: "dongTab", name: dn };
    }
    const prevMm = document.getElementById("re-drawer-minimap");
    if (prevMm && (aePrev === prevMm || (typeof prevMm.contains === "function" && prevMm.contains(aePrev)))) {
      if (aePrev === prevMm) return { type: "mmBox" };
      const pinNm = typeof aePrev.getAttribute === "function" ? aePrev.getAttribute("data-pin-complex") : null;
      const dongNm = typeof aePrev.getAttribute === "function" ? aePrev.getAttribute("data-admin-dong") : null;
      const ariaNm = typeof aePrev.getAttribute === "function" ? aePrev.getAttribute("aria-label") : null;
      if (pinNm) return { type: "pin", name: pinNm };
      if (dongNm) return { type: "dongPoly", name: dongNm };
      if (ariaNm) return { type: "mmBtn", ariaLabel: ariaNm };
      if (aePrev.classList && aePrev.classList.contains("re-mm-expand-btn")) return { type: "mmExpand" };
      return { type: "mmBox" };
    }
    const prevCards = document.getElementById("re-drawer-complex-cards");
    if (prevCards && (aePrev === prevCards || (typeof prevCards.contains === "function" && prevCards.contains(aePrev)))) {
      const cardEl = typeof aePrev.closest === "function" ? aePrev.closest("[data-complex-name]") : null;
      const cName = cardEl ? cardEl.getAttribute("data-complex-name") : null;
      const href = typeof aePrev.getAttribute === "function" ? aePrev.getAttribute("href") : null;
      const isExt = Boolean(href || (typeof aePrev.hasAttribute === "function" && aePrev.hasAttribute("data-ext-link")));
      if (cName && isExt) {
        const links = cardEl && typeof cardEl.querySelectorAll === "function"
          ? Array.from(cardEl.querySelectorAll("a[data-ext-link], a[href]"))
          : [];
        const linkIdx = links.indexOf(aePrev);
        return { type: "cardLink", name: cName, href: href || "", index: linkIdx >= 0 ? linkIdx : 0 };
      }
      if (cName) return { type: "card", name: cName };
    }
    return null;
  }

  async function openRegionDrawer(kbCode, presetDong, presetComplex, triggerEl, refreshOpts) {
    const drawer = document.getElementById("re-drawer");
    const veil = document.getElementById("re-drawer-veil");
    const head = document.getElementById("re-drawer-head");
    const body = document.getElementById("re-drawer-body");
    if (!drawer || !body || !head) return;

    const preserveState = Boolean(refreshOpts && refreshOpts.preserveInteractiveState && !drawer.hidden && state.selectedKb === kbCode);
    const initSavedFocus = preserveState ? captureDrawerFocusTarget() : null;
    const initSavedMmView = preserveState && state.mmView ? Object.assign({}, state.mmView) : null;
    // R20-P1-01: 보존 새로고침(preserveState) 대기 중에도 기존 표시 중인 드로어의 지오 무효화 가드·매니페스트 바인딩을 유지해 새 지오 설치 즉시 구 경계를 제거!
    const retainedInvalidateFn = preserveState && typeof state.invalidateRetainedDrawerGeo === "function" ? state.invalidateRetainedDrawerGeo : null;
    state.activeDrawerDongRetrySeq = null;
    state.onReleaseAdvanced = null;
    if (!preserveState) {
      state.onDrawerDongCorrupt = null;
      state.activeDrawerRelease = null;
      state.invalidateRetainedDrawerGeo = null;
      state.getActiveDrawerDongs = null;
      state.onGeoInstalled = null;
      if (state.mmCleanup) {
        try { state.mmCleanup(); } catch (_) {}
        state.mmCleanup = null;
      }
      state.mmRenderGen = (state.mmRenderGen || 0) + 1;
      state.drawerSelectGen = (state.drawerSelectGen || 0) + 1;
      _activeDrawerSnapshot = null;
      _activeDrawerSnapshotKb = null;
      state.minimapExpanded = false;
      state.mmView = null;
    }

    // P1-06: 이전 닫힘 타이머 및 이전 진행 요청 즉시 취소 (경합·유령 배경막 원천 차단!)
    if (state.drawerCloseTimer) {
      clearTimeout(state.drawerCloseTimer);
      state.drawerCloseTimer = null;
    }
    if (state.drawerAbort) {
      try { state.drawerAbort.abort(); } catch (_) {}
    }
    const ctrl = new AbortController();
    state.drawerAbort = ctrl;
    const mySeq = ++state.drawerReqSeq;
    state.activeDrawerPendingRefresh = preserveState
      ? { kbCode, seq: mySeq, releaseTag: String(state.releaseTag || ""), runId: state.runId != null ? Number(state.runId) : null }
      : null;
    if (preserveState) {
      state.onGeoInstalled = retainedInvalidateFn
        ? () => {
            if (mySeq !== state.drawerReqSeq || drawer.hidden || ctrl.signal.aborted) return;
            retainedInvalidateFn();
          }
        : null;
      if (retainedInvalidateFn) {
        try { retainedInvalidateFn(); } catch (_) {}
      }
    }
    state.lastFocusTrigger = triggerEl || (preserveState ? state.lastFocusTrigger : document.activeElement);
    if (!preserveState) {
      const tEl = state.lastFocusTrigger;
      let tMeta = null;
      if (tEl && typeof tEl.getAttribute === "function") {
        const recentKb = tEl.getAttribute("data-re-recent-kb");
        const openKb = tEl.getAttribute("data-open-re-region") ||
          (typeof tEl.closest === "function" && tEl.closest("[data-open-re-region]") ? tEl.closest("[data-open-re-region]").getAttribute("data-open-re-region") : null);
        if (recentKb) {
          tMeta = { type: "recent", kb: recentKb };
        } else if (openKb) {
          const inCards = Boolean(typeof tEl.closest === "function" && tEl.closest("#re-screener-cards"));
          tMeta = { type: "screener", kb: openKb, view: inCards ? "card" : "table" };
        }
      }
      state.lastFocusTriggerMeta = tMeta;
    }

    state.selectedKb = kbCode;
    state.selectedDongName = presetDong || null;
    state.selectedComplexName = presetComplex || null;
    if (!preserveState) {
      state.peekDongKb = null;
      state.peekDongName = null;
      state.peekDongMsg = null;
      state.clearActivePeek = null;
      state.minimapExpanded = false;
      state.mmView = null;
    }
    repaintChoropleth();

    // P1-06 + P1-10: 로딩 중에도 고정 닫기 버튼 제공 + 즉시 포커스 이동 + Enter/Space 키 누수(opening keyup/keypress로 닫힘 오발동) 차단!
    const bindSafeCloseBtn = (btn) => {
      if (!btn) return;
      let hadKeyDown = false;
      btn.addEventListener("keydown", (ev) => {
        if (ev.key === "Enter" || ev.key === " ") hadKeyDown = true;
      });
      btn.addEventListener("keypress", (ev) => {
        if ((ev.key === "Enter" || ev.key === " ") && !hadKeyDown) ev.preventDefault();
      });
      btn.addEventListener("keyup", (ev) => {
        if ((ev.key === "Enter" || ev.key === " ") && !hadKeyDown) ev.preventDefault();
        hadKeyDown = false;
      });
      btn.addEventListener("click", closeRegionDrawer);
    };
    if (!preserveState) {
      const quickName = (state.regionsByCode[kbCode] && state.regionsByCode[kbCode].name) || "지역 상세";
      head.innerHTML = `
        <div><h2 style="margin:0;font-size:1.22rem;">${esc(quickName)}</h2></div>
        <button type="button" class="icon-btn" id="re-drawer-close" aria-label="상세 닫기" style="height:34px;width:34px;justify-content:center;padding:0;">✕</button>
      `;
      const initClose = document.getElementById("re-drawer-close");
      bindSafeCloseBtn(initClose);

      drawer.hidden = false;
      if (veil) veil.hidden = false;
      if (document.documentElement && document.documentElement.classList) document.documentElement.classList.add("re-drawer-locked");
      if (document.body && document.body.classList) document.body.classList.add("re-drawer-locked");
      setDrawerBackgroundInert(true);
      // 동기 스타일 플러시 후 즉시 .open 부여 (백그라운드 탭·rAF 지연으로 인한 화면 밖 오프스크린 고착 원천 차단!)
      void drawer.offsetWidth;
      drawer.classList.add("open");
      if (initClose && typeof initClose.focus === "function") {
        try { initClose.focus(); } catch (_) {}
      }
      body.innerHTML = '<div class="muted" style="padding:24px;text-align:center;">구·동 및 대표 아파트 단지 데이터를 불러오는 중…</div>';
    }

    // P2-14: 초기 색인 로딩 중 지역 버튼 클릭 시 진행 중인 regionsPromise를 공유 대기해 경합 오류·중복 요청 0건!
    if (!state.regionsReady && state.regionsPromise) {
      try { await state.regionsPromise; } catch (_) {}
      if (mySeq !== state.drawerReqSeq || ctrl.signal.aborted) return;
    }

    // R16-P1-01 + R16-P2-02: 초기 색인 미수신(503) 시 색인 복구 직후(지오 대기 전!) 정품 kbCode 매핑 + re-regions-loaded 즉시 발송!
    const prevGeoRegion = safeFindGeoRegion(kbCode);
    const remapStaleKbFromIndex = () => {
      if (state.regionsReady && !state.regionsByCode[kbCode] && prevGeoRegion && typeof prevGeoRegion.name === "string") {
        const pName = prevGeoRegion.name.trim();
        const pSido = typeof prevGeoRegion.sido === "string" ? prevGeoRegion.sido.trim() : "";
        const regLen = readStrictArrayLen(state.regionsList);
        const matches = [];
        for (let i = 0; i < regLen; i++) {
          const it = state.regionsList[i];
          if (it && it.name === pName && (!pSido || it.sido === pSido)) matches.push(it);
        }
        if (matches.length === 1 && matches[0].kb_code) {
          kbCode = matches[0].kb_code;
          state.selectedKb = kbCode;
          if (gRegions) {
            const freshPath = gRegions.querySelector(`path[data-kb="${kbCode}"]`);
            if (freshPath) state.lastFocusTrigger = freshPath;
          }
          repaintChoropleth();
        }
      }
    };
    let geoFailedInPrecheck = false;
    if (!state.regionsReady || !state.releaseTag || state.runId == null) {
      const pReload = loadRegionsIndex(true, ctrl.signal);
      const myIdxGen = state.regionsReqGen;
      const reloaded = await pReload;
      if (myIdxGen === state.regionsReqGen) {
        if (reloaded) {
          remapStaleKbFromIndex();
          const myCommitGen = state.regionsCommittedGen || 0;
          const pRec = reconcileGeoAfterIndexReload();
          const myGeoGen = state.geoReqGen || 0;
          if (mySeq !== state.drawerReqSeq || ctrl.signal.aborted) {
            pRec.then(() => {
              if (myCommitGen === (state.regionsCommittedGen || 0) && (!myGeoGen || myGeoGen === (state.geoReqGen || 0))) {
                publishRegionsLoadedIfCurrent(myCommitGen, false);
              }
            });
            return;
          }
          const geoOk = await pRec;
          if (mySeq !== state.drawerReqSeq || ctrl.signal.aborted) {
            if (myCommitGen === (state.regionsCommittedGen || 0) && (!myGeoGen || myGeoGen === (state.geoReqGen || 0))) {
              publishRegionsLoadedIfCurrent(myCommitGen, false);
            }
            return;
          }
          if (myCommitGen === (state.regionsCommittedGen || 0)) {
            if (geoOk) {
              remapStaleKbFromIndex();
            } else {
              geoFailedInPrecheck = true;
            }
            if (!myGeoGen || myGeoGen === (state.geoReqGen || 0)) {
              publishRegionsLoadedIfCurrent(myCommitGen, false);
            }
          }
        } else if (!state.regionsReady && !(ctrl.signal && ctrl.signal.aborted)) {
          publishRegionsLoadedIfCurrent(state.regionsCommittedGen || 0, true);
        }
      }
      if (mySeq !== state.drawerReqSeq || ctrl.signal.aborted) return;
    }
    remapStaleKbFromIndex();

    const evictDetailAndShardBucket = (targetKb) => {
      const regMetaSnap = state.regionsByCode && state.regionsByCode[targetKb];
      const snapBkt = (regMetaSnap && typeof regMetaSnap.detail_bucket === "string" && regMetaSnap.detail_bucket) || md5Bucket16(targetKb);
      if (state.shardCache && Object.prototype.hasOwnProperty.call(state.shardCache, snapBkt)) {
        try { delete state.shardCache[snapBkt]; } catch (__) {}
      }
      const snapEpochs = state.shardEpoch || (state.shardEpoch = {});
      const snapBusts = state.shardBust || (state.shardBust = {});
      snapEpochs[snapBkt] = (snapEpochs[snapBkt] || 0) + 1;
      snapBusts[snapBkt] = Date.now();
      const snapMetaMap = state.detailCacheMeta || (state.detailCacheMeta = {});
      if (state.detailCache && typeof state.detailCache === "object") {
        Object.keys(state.detailCache).forEach((k) => {
          const km = state.regionsByCode && state.regionsByCode[k];
          const kbkt = (km && typeof km.detail_bucket === "string" && km.detail_bucket) || (snapMetaMap[k] && snapMetaMap[k].bucket) || md5Bucket16(k);
          if (k === targetKb || kbkt === snapBkt) {
            try { delete state.detailCache[k]; } catch (__) {}
            try { delete snapMetaMap[k]; } catch (__) {}
          }
        });
      }
    };

    const detailMatchesConfirmedRelease = (det) => {
      if (!det || typeof det !== "object" || Array.isArray(det)) return false;
      if (!state.regionsReady || !state.releaseTag || state.runId == null) return false;
      const dTag = typeof det.release_tag === "string" ? det.release_tag.trim() : "";
      const dRid = parseStrictRunId(det.run_id);
      if (!dTag || dRid == null) return false;
      if (state.maxConfirmedRunId != null && dRid < state.maxConfirmedRunId) return false;
      return dTag === String(state.releaseTag) && dRid === Number(state.runId);
    };

    let detail = null, districtDongsMap = null;
    try {
      let dongAttemptedGeo = null;
      const runInitialDongs = async () => {
        const gStart = state.geo;
        const r = await ensureDistrictDongs(ctrl.signal, kbCode);
        const gEnd = state.geo;
        if (gEnd && (gEnd === gStart || !gStart) && isActiveGeoValidated(gEnd) && hasFreshDongManifest(kbCode)) {
          dongAttemptedGeo = gEnd;
        }
        return r;
      };
      const res = await Promise.all([
        loadRegionDetail(kbCode, ctrl.signal),
        geoFailedInPrecheck ? Promise.resolve(null) : runInitialDongs(),
        geoFailedInPrecheck ? Promise.resolve(null) : awaitLatestGeoForActiveConsumer(ctrl.signal, false),
      ]);
      detail = res[0];
      districtDongsMap = res[1];
      if (mySeq !== state.drawerReqSeq || ctrl.signal.aborted) return;
      // R17-P1-01/P1-02 + R18-P1-03 + R20-P1-03 + R23-P2-01/P2-03: 라이브 캐시 소유권·예외 격리 단일 조회로 축출된 구 배열 재바인딩 및 5회차 게터 예외 차단!
      for (let syncTry = 0; syncTry < 4; syncTry++) {
        let ownedNow = districtDongsMap ? resolveOwnedDongPolys(districtDongsMap, kbCode) : null;
        if (
          detail &&
          !ownedNow &&
          state.geoPromise &&
          (!isActiveGeoValidated(state.geo) || !hasFreshDongManifest(kbCode))
        ) {
          await awaitLatestGeoForActiveConsumer(ctrl.signal, false);
          if (mySeq !== state.drawerReqSeq || ctrl.signal.aborted) return;
          ownedNow = districtDongsMap ? resolveOwnedDongPolys(districtDongsMap, kbCode) : null;
        }
        if (
          detail &&
          !ownedNow &&
          isActiveGeoValidated(state.geo) &&
          hasFreshDongManifest(kbCode) &&
          state.geo !== dongAttemptedGeo
        ) {
          const geoForTry = state.geo;
          districtDongsMap = await ensureDistrictDongs(ctrl.signal, kbCode);
          if (mySeq !== state.drawerReqSeq || ctrl.signal.aborted) return;
          dongAttemptedGeo = (state.geo && state.geo === geoForTry && isActiveGeoValidated(state.geo)) ? state.geo : null;
          ownedNow = districtDongsMap ? resolveOwnedDongPolys(districtDongsMap, kbCode) : null;
        }
        if (detail && !detailMatchesConfirmedRelease(detail)) {
          detail = await loadRegionDetail(kbCode, ctrl.signal, false);
          if (mySeq !== state.drawerReqSeq || ctrl.signal.aborted) return;
          continue;
        }
        if (
          detail &&
          !ownedNow &&
          state.geoPromise &&
          (!isActiveGeoValidated(state.geo) || !hasFreshDongManifest(kbCode))
        ) {
          continue;
        }
        break;
      }
      if (detail && !detailMatchesConfirmedRelease(detail)) {
        throw new Error("RELEASE_MISMATCH");
      }
    } catch (err) {
      if (state.activeDrawerPendingRefresh && state.activeDrawerPendingRefresh.seq === mySeq) {
        state.activeDrawerPendingRefresh = null;
      }
      // R21-P2-05 + P2-01: 취소(ctrl.signal.aborted)·순번 대체된 구 요청은 후속 요청의 샤드 캐시를 무효화하지 않고 즉시 종료!
      if (mySeq !== state.drawerReqSeq || ctrl.signal.aborted) return;
      evictDetailAndShardBucket(kbCode);
      _activeDrawerSnapshot = null;
      _activeDrawerSnapshotKb = null;
      state.onDrawerDongCorrupt = null;
      state.activeDrawerRelease = null;
      state.activeDrawerDongRetrySeq = null;
      state.invalidateRetainedDrawerGeo = null;
      state.getActiveDrawerDongs = null;
      state.onReleaseAdvanced = null;
      state.onGeoInstalled = null;
      if (state.mmCleanup) {
        try { state.mmCleanup(); } catch (_) {}
        state.mmCleanup = null;
      }
      body.innerHTML = `
        <div style="padding:24px;text-align:center;display:grid;gap:10px;justify-items:center;">
          <div class="muted">상세 데이터를 불러오지 못했습니다.</div>
          <button type="button" class="re-pill active" id="re-drawer-retry">다시 시도</button>
        </div>
      `;
      const rb = document.getElementById("re-drawer-retry");
      if (rb) {
        rb.addEventListener("click", () => openRegionDrawer(kbCode, presetDong, presetComplex, state.lastFocusTrigger));
        if (typeof rb.focus === "function") {
          try { rb.focus(); } catch (_) {}
        }
      }
      return;
    }

    if (state.activeDrawerPendingRefresh && state.activeDrawerPendingRefresh.seq === mySeq) {
      state.activeDrawerPendingRefresh = null;
    }
    if (mySeq !== state.drawerReqSeq) return;
    if (!drawer.hidden) drawer.classList.add("open");
    if (!detail) {
      state.onDrawerDongCorrupt = null;
      state.activeDrawerRelease = null;
      state.activeDrawerDongRetrySeq = null;
      state.invalidateRetainedDrawerGeo = null;
      state.getActiveDrawerDongs = null;
      state.onReleaseAdvanced = null;
      state.onGeoInstalled = null;
      if (state.mmCleanup) {
        try { state.mmCleanup(); } catch (_) {}
        state.mmCleanup = null;
      }
      body.innerHTML = '<div class="muted" style="padding:24px;">해당 지역 상세 데이터를 찾지 못했습니다.</div>';
      const cbtn = document.getElementById("re-drawer-close");
      if (cbtn && typeof cbtn.focus === "function") { try { cbtn.focus(); } catch (_) {} }
      return;
    }

    const initDongBinding = districtDongsMap ? resolveOwnedDongBinding(districtDongsMap, kbCode) : null;
    let safeDetail = null;
    try {
      safeDetail = snapshotDetailForDrawer(detail);
      if (
        !safeDetail ||
        typeof safeDetail.kb_code !== "string" ||
        safeDetail.kb_code.trim() !== String(kbCode) ||
        !detailMatchesConfirmedRelease(safeDetail)
      ) {
        throw new Error("INVALID_DETAIL_SNAPSHOT");
      }
    } catch (_) {
      if (mySeq !== state.drawerReqSeq || ctrl.signal.aborted || drawer.hidden) return;
      evictDetailAndShardBucket(kbCode);
      _activeDrawerSnapshot = null;
      _activeDrawerSnapshotKb = null;
      state.onDrawerDongCorrupt = null;
      state.activeDrawerRelease = null;
      state.activeDrawerDongRetrySeq = null;
      state.invalidateRetainedDrawerGeo = null;
      state.getActiveDrawerDongs = null;
      state.onReleaseAdvanced = null;
      state.onGeoInstalled = null;
      if (state.mmCleanup) {
        try { state.mmCleanup(); } catch (__) {}
        state.mmCleanup = null;
      }
      body.innerHTML = `
        <div style="padding:24px;text-align:center;display:grid;gap:10px;justify-items:center;">
          <div class="muted">상세 데이터를 불러오지 못했습니다.</div>
          <button type="button" class="re-pill active" id="re-drawer-retry">다시 시도</button>
        </div>
      `;
      const rb = document.getElementById("re-drawer-retry");
      if (rb) {
        rb.addEventListener("click", () => openRegionDrawer(kbCode, presetDong, presetComplex, state.lastFocusTrigger));
        if (typeof rb.focus === "function") { try { rb.focus(); } catch (__) {} }
      }
      return;
    }
    if (mySeq !== state.drawerReqSeq || ctrl.signal.aborted || drawer.hidden) return;
    detail = safeDetail;
    const seoulPolys = initDongBinding ? initDongBinding.polys : null;
    const verd = budgetVerdict(detail.sale_eok, detail.reg_status);
    const wowVal = detail.wow_sale_pct;
    const jWowVal = detail.wow_jeonse_pct;
    const wowCls = wowVal == null ? "muted" : wowVal > 0 ? "up" : wowVal < 0 ? "down" : "muted";
    const jWowCls = jWowVal == null ? "muted" : jWowVal > 0 ? "up" : jWowVal < 0 ? "down" : "muted";
    const wowTxt = wowVal == null ? "—" : `${wowVal > 0 ? "+" : ""}${Number(wowVal).toFixed(2)}%`;
    const jWowTxt = jWowVal == null ? "—" : `${jWowVal > 0 ? "+" : ""}${Number(jWowVal).toFixed(2)}%`;
    const regBadgeCls = detail.reg_status === "non_regulated" ? "re-badge-live" : "re-badge-inbox";
    const regShort = detail.reg_status === "regulated" ? "규제지역(LTV 40%)" : detail.reg_status === "partial" ? "일부 규제(동탄구)" : "비규제(LTV 70%)";

    // R2-P0-01 + R2-P1-01: 단일 판정 함수(evalBudget)로 지역 규제 반영 단지 수 계산 (미설정·부분규제 구분!)
    const allCxs = (detail.dongs || []).flatMap((d) => d.complexes || []);
    const fitCount = allCxs.filter((c) => evalBudget(c.sale_eok, detail.reg_status).fits).length;
    const fitSummaryHtml = verd.tier === "unset"
      ? "예산 미설정 · 홈 시뮬레이터에서 조건 입력 시 판정"
      : verd.tier === "verify"
        ? "일부규제(동탄구 40% · 비동탄 70%) 주소 확인 필요"
        : `예산 내 대표 단지: <strong>${fitCount}/${allCxs.length}곳</strong>`;

    // R19-P2-06: 자동 세대 승급 재동기화 직전 현재 포커스·미니맵 확장/뷰 상태를 최신 시점으로 캡처해 키보드 작업·확장 뷰를 중단 없이 보존!
    const preSwapFocus = preserveState ? (captureDrawerFocusTarget() || initSavedFocus) : null;
    const preSwapExpanded = preserveState ? Boolean(state.minimapExpanded) : false;
    const preSwapMmView = preserveState ? (state.mmView ? Object.assign({}, state.mmView) : initSavedMmView) : null;
    const effDong = preserveState ? state.selectedDongName : (presetDong || null);
    const effComplex = preserveState ? state.selectedComplexName : (presetComplex || null);
    if (preserveState && state.mmCleanup) {
      try { state.mmCleanup(); } catch (_) {}
      state.mmCleanup = null;
    }

    recordRecentRegion(kbCode, detail.name, detail.sido);
    const prevReg = getSiblingRegion(kbCode, detail.sido, -1);
    const nextReg = getSiblingRegion(kbCode, detail.sido, 1);
    const isStarred = readReWatchlist().has(kbCode);
    const navHtml = (prevReg && nextReg)
      ? `<div class="re-drawer-nav-group" role="group" aria-label="인접 지역 바로 넘기기">
           <button type="button" class="re-drawer-nav-btn" id="re-drawer-prev" title="이전: ${esc(prevReg.name)}" aria-label="이전 지역 (${esc(prevReg.name)})">‹</button>
           <button type="button" class="re-drawer-nav-btn" id="re-drawer-next" title="다음: ${esc(nextReg.name)}" aria-label="다음 지역 (${esc(nextReg.name)})">›</button>
         </div>`
      : "";

    head.innerHTML = `
      <div style="min-width:0;">
        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:5px;margin-bottom:4px;">
          <span class="re-badge re-badge-live">${esc(detail.sido)} · ${esc(detail.zone)}</span>
          <span class="re-badge ${regBadgeCls}">${esc(regShort)}</span>
          <span class="re-badge">${esc(detail.signal_label)} (${esc(detail.signal_score)}/5)</span>
        </div>
        <h2 style="margin:0;font-size:1.26rem;">${esc(detail.name)}</h2>
        <div class="muted re-drawer-reg-note">${esc(detail.regulation)}</div>
      </div>
      <div class="re-drawer-actions">
        ${navHtml}
        <button type="button" class="icon-btn re-drawer-star-btn${isStarred ? " saved" : ""}" id="re-drawer-star" data-region-name="${esc(detail.name)}" aria-pressed="${isStarred ? "true" : "false"}" aria-label="${esc(detail.name)} 관심 지역 ${isStarred ? "해제" : "저장"}">${isStarred ? "★ 관심" : "☆ 관심"}</button>
        <a class="icon-btn re-drawer-ext-btn" href="${esc(detail.naver_land_url)}" target="_blank" rel="noopener noreferrer">네이버 지도 ↗</a>
        <button type="button" class="icon-btn re-drawer-close-btn" id="re-drawer-close" aria-label="상세 닫기">✕</button>
      </div>
    `;
    const prevBtn = document.getElementById("re-drawer-prev");
    if (prevBtn && prevReg) {
      prevBtn.addEventListener("click", () => openRegionDrawer(prevReg.kb_code, null, null, state.lastFocusTrigger));
    }
    const nextBtn = document.getElementById("re-drawer-next");
    if (nextBtn && nextReg) {
      nextBtn.addEventListener("click", () => openRegionDrawer(nextReg.kb_code, null, null, state.lastFocusTrigger));
    }
    const starBtn = document.getElementById("re-drawer-star");
    if (starBtn) {
      starBtn.addEventListener("click", () => {
        const savedNow = toggleReWatchlist(kbCode);
        starBtn.classList.toggle("saved", savedNow);
        starBtn.setAttribute("aria-pressed", savedNow ? "true" : "false");
        starBtn.setAttribute("aria-label", `${detail.name} 관심 지역 ${savedNow ? "해제" : "저장"}`);
        starBtn.textContent = savedNow ? "★ 관심" : "☆ 관심";
      });
    }
    const closeBtn = document.getElementById("re-drawer-close");
    if (closeBtn) {
      bindSafeCloseBtn(closeBtn);
      if (!preserveState || !preSwapFocus) closeBtn.focus();
    }

    const linesHtml = (detail.lines || []).map((l) => `<span class="re-badge">🚇 ${esc(l)}</span>`).join("");
    const hwHtml = (detail.highways || []).map((h) => `<span class="re-badge">🛣️ ${esc(h)}</span>`).join("");
    const brHtml = (detail.bridges || []).slice(0, 4).map((b) => `<span class="re-badge">🌉 ${esc(b)}</span>`).join("");

    const dongs = detail.dongs || [];
    const dongTabsHtml =
      `<button type="button" class="re-dong-tab${!effDong ? " active" : ""}" data-dong="" aria-pressed="${!effDong ? "true" : "false"}">전체 대표 동 (${dongs.length})</button>` +
      dongs
        .map(
          (d) =>
            `<button type="button" class="re-dong-tab${effDong === d.name ? " active" : ""}" data-dong="${esc(d.name)}" aria-pressed="${effDong === d.name ? "true" : "false"}">${esc(d.name)} · ${Number(d.sale_eok).toFixed(1)}억</button>`
        )
        .join("");

    const seoulDongsMissingNotice = (detail.sido === "서울" || detail.sido === "경기") && !seoulPolys
      ? `<div class="re-dongs-fallback-note" role="status"><span>행정동 경계를 불러오지 못해 시·구 외곽선·단지 핀만 축소 표시 중입니다.</span> <button type="button" class="re-pill" id="re-dongs-retry-btn">동 경계 다시 불러오기</button></div>`
      : "";

    const y1Txt = detail.y1_sale_pct == null ? "—" : `${detail.y1_sale_pct > 0 ? "+" : ""}${Number(detail.y1_sale_pct).toFixed(1)}%`;
    const m1Txt = detail.m1_sale_pct == null ? "—" : `${detail.m1_sale_pct > 0 ? "+" : ""}${Number(detail.m1_sale_pct).toFixed(2)}%`;
    const ddTxt = detail.dd_2y_pct == null ? "—" : `${Number(detail.dd_2y_pct).toFixed(1)}%`;

    body.innerHTML = `
      <div class="re-modal-split${preSwapExpanded ? " is-map-expanded" : ""}">
        <div class="re-modal-map-col">
          <div>
            <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:6px;">
              <strong style="font-size:.98rem;">🗺️ 동별 확장 지도 · 랜드마크 &amp; 주요 아파트 단지 (${allCxs.length}개)</strong>
              <span class="muted" style="font-size:11.5px;">동·지하철·랜드마크·단지 연동</span>
            </div>
            <div id="re-dongs-fallback-slot">${seoulDongsMissingNotice}</div>
            <div class="re-dong-minimap-box" id="re-drawer-minimap"></div>
            <div class="re-dong-tabs" id="re-drawer-dong-tabs" style="margin-top:9px;">${dongTabsHtml}</div>
          </div>

          <div style="border:1px solid var(--line);border-radius:12px;padding:12px 14px;background:var(--surface-2);">
            <div style="font-size:12px;font-weight:720;margin-bottom:4px;">💡 초보자 입지 한줄 요약</div>
            <div style="font-size:13px;line-height:1.52;color:var(--ink-2);">${esc(detail.beginner_tip)}</div>
            <div style="display:flex;flex-wrap:wrap;gap:5px;margin-top:9px;">${linesHtml}${hwHtml}${brHtml}</div>
          </div>
        </div>

        <div class="re-modal-info-col">
          <div class="re-kpi-grid">
            <div class="re-kpi">
              <div class="re-kpi-label">84㎡ 지역 추정 참고가 (${esc(detail.price_ref_date || "2026-12")})</div>
              <div class="re-kpi-val">${Number(detail.sale_eok).toFixed(2)}억</div>
              <div class="re-kpi-sub">평당 약 ${Number(detail.pyeong_man).toLocaleString()}만 · <span class="${wowCls}">KB 주간 ${esc(wowTxt)}</span></div>
            </div>
            <div class="re-kpi">
              <div class="re-kpi-label">전세 참고 · 비율 · 갭</div>
              <div class="re-kpi-val">${Number(detail.jeonse_eok).toFixed(2)}억 <span style="font-size:.88rem;font-weight:650;">(${Number(detail.jeonse_ratio).toFixed(1)}%)</span></div>
              <div class="re-kpi-sub">갭 ${Number(detail.gap_eok).toFixed(1)}억 · <span class="${jWowCls}">KB 전세 ${esc(jWowTxt)}</span></div>
            </div>
            <div class="re-kpi">
              <div class="re-kpi-label">KB 실측 1년 · 2년 고점 대비</div>
              <div class="re-kpi-val">${esc(y1Txt)}</div>
              <div class="re-kpi-sub">4주 ${esc(m1Txt)} · 2년 고점比 ${esc(ddTxt)}</div>
            </div>
            <div class="re-kpi">
              <div class="re-kpi-label">업무지구 출퇴근 · 내 예산 매칭</div>
              <div class="re-kpi-sub" style="margin-top:0;margin-bottom:5px;">강남 ${esc(detail.commute_gbd)}분 · 광화문 ${esc(detail.commute_cbd)}분 · 여의도 ${esc(detail.commute_ybd)}분</div>
              <span class="re-budget-pill ${verd.cls}">${esc(verd.txt)}</span>
              <div class="muted" style="font-size:11px;margin-top:4px;">${fitSummaryHtml}</div>
            </div>
          </div>

          <div id="re-drawer-complex-cards" style="display:grid;gap:10px;"></div>

          <div style="border:1px solid var(--line);border-radius:12px;padding:12px 14px;background:var(--surface-2);">
            <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:4px 10px;margin-bottom:6px;">
              <strong style="font-size:.92rem;">📈 KB부동산 실측 52주 매매·전세 지수</strong>
              <span style="font-size:12px;white-space:nowrap;"><span class="re-trend-leg-sale">— 매매</span> · <span class="re-trend-leg-jeonse">-- 전세</span></span>
            </div>
            ${render52wTrendSvg(detail)}
          </div>

          <div class="muted" style="font-size:11.5px;line-height:1.48;">
            ※ 주간 변동률·52주 시계열은 KB부동산 데이터허브 실측 지수이며, 구·동·단지별 84㎡ 가격은 기준일(${esc(detail.price_ref_date || "2026-12")}) 큐레이션 기준가에 KB 최근 4주 변동률(±8% 상한)을 연동한 <strong>입문 참고가</strong>입니다. 실제 매수·전세 계약 전 네이버 부동산·국토부 실거래가 공개시스템에서 동·층·향별 시세를 직접 확인하세요.
          </div>
        </div>
      </div>
    `;

    // P2-09 + P1-04 (Round 7) + R17-P2-04 + R18-P1-01/P1-02 + R19-P1-01/P1-02/P2-06 + R20-P1-01/P1-02/P2-02/P2-03 + R26 (R25-P2-01..P2-03):
    // 전체 매니페스트 서명 + 캐시·디스크립터 바인딩 앵커 결합 행정동 스냅샷 + 시퀀스 소유권 재시도 + 보존 새로고침 중 지오 무효화/뷰/포커스 유지!
    let activeSeoulPolys = null;
    let activeSeoulPolysSig = "";
    let lastAutoDongGeoRef = state.geo;
    state.activeDrawerDongRetrySeq = null;
    state.getActiveDrawerDongs = (reqKb) => (reqKb === kbCode ? activeSeoulPolys : null);
    state.activeDrawerRelease = {
      kbCode,
      releaseTag: typeof detail.release_tag === "string" ? detail.release_tag.trim() : "",
      runId: parseStrictRunId(detail.run_id),
      seq: mySeq,
      manifestSig: "",
      dongBinding: null,
    };
    _activeDrawerSnapshot = detail;
    _activeDrawerSnapshotKb = kbCode;
    const setActiveDrawerDongs = (binding, sig) => {
      const liveSig = getDongManifestSig(kbCode);
      if (drawer.hidden || !state.activeDrawerRelease || state.activeDrawerRelease.kbCode !== kbCode || state.activeDrawerRelease.seq !== mySeq) {
        activeSeoulPolys = null;
        activeSeoulPolysSig = "";
        return false;
      }
      if (!binding || !liveSig || !isDongBindingStillOwned(binding)) {
        activeSeoulPolys = null;
        activeSeoulPolysSig = "";
        if (state.activeDrawerRelease && state.activeDrawerRelease.kbCode === kbCode) {
          state.activeDrawerRelease.manifestSig = "";
          state.activeDrawerRelease.dongBinding = null;
        }
        return false;
      }
      activeSeoulPolys = binding.polys;
      activeSeoulPolysSig = sig && sig === liveSig ? sig : liveSig;
      if (state.activeDrawerRelease && state.activeDrawerRelease.kbCode === kbCode) {
        state.activeDrawerRelease.manifestSig = activeSeoulPolysSig;
        state.activeDrawerRelease.dongBinding = binding;
      }
      return true;
    };
    const preInitSelGen = state.drawerSelectGen || 0;
    setActiveDrawerDongs(initDongBinding);
    if (mySeq !== state.drawerReqSeq || ctrl.signal.aborted || drawer.hidden) return;
    state.onReleaseAdvanced = (nextTag, nextRunId) => {
      if (!state.activeDrawerRelease || state.activeDrawerRelease.seq !== mySeq || mySeq !== state.drawerReqSeq) return;
      if (drawer.hidden) return;
      if (state.activeDrawerRelease.releaseTag === nextTag && state.activeDrawerRelease.runId === nextRunId) return;
      if (state.activeDrawerDongRetrySeq !== mySeq) {
        openRegionDrawer(kbCode, state.selectedDongName, state.selectedComplexName, state.lastFocusTrigger, { preserveInteractiveState: true });
      }
    };
    const bindDongsRetryBtn = (btn) => {
      if (!btn || btn.getAttribute("data-re-retry-wired") === "1") return;
      btn.setAttribute("data-re-retry-wired", "1");
      btn.addEventListener("click", async () => {
        // R20-P1-02: 구 드로어(이미 대체·취소된 순번)의 잔존 버튼 클릭이 후속 드로어의 세대 승급을 막지 못하도록 최상단 소유권 검사!
        if (mySeq !== state.drawerReqSeq || ctrl.signal.aborted) return;
        const noteEl = btn.closest(".re-dongs-fallback-note");
        const aeStart = typeof document !== "undefined" ? document.activeElement : null;
        const triggeredFromRetry = Boolean(
          aeStart === btn ||
          (noteEl && aeStart && (aeStart === noteEl || (typeof noteEl.contains === "function" && noteEl.contains(aeStart))))
        );
        btn.disabled = true;
        state.activeDrawerDongRetrySeq = mySeq;
        let reloaded = null;
        try {
          reloaded = await ensureDistrictDongs(ctrl.signal, kbCode, true);
        } catch (err) {
          if (mySeq !== state.drawerReqSeq || ctrl.signal.aborted) return;
          reloaded = null;
        } finally {
          if (state.activeDrawerDongRetrySeq === mySeq) state.activeDrawerDongRetrySeq = null;
        }
        if (mySeq !== state.drawerReqSeq || ctrl.signal.aborted) return;
        // R18-P1-02: 동 경계 재시도 대기 도중 색인 세대가 승급(예: run 16→17)됐다면 캐시된 동 경계를 보존한 채 최신 세대 상세로 즉시 재오픈!
        if (!detailMatchesConfirmedRelease(detail)) {
          openRegionDrawer(kbCode, state.selectedDongName, state.selectedComplexName, state.lastFocusTrigger, { preserveInteractiveState: true });
          return;
        }
        const nextBinding = reloaded ? resolveOwnedDongBinding(reloaded, kbCode) : null;
        if (nextBinding && setActiveDrawerDongs(nextBinding, getDongManifestSig(kbCode))) {
          lastAutoDongGeoRef = state.geo;
          const aeNow = typeof document !== "undefined" ? document.activeElement : null;
          const shouldRestore = Boolean(
            triggeredFromRetry &&
            (!aeNow || aeNow === document.body || aeNow === btn || aeNow.isConnected === false || (noteEl && typeof noteEl.contains === "function" && noteEl.contains(aeNow)))
          );
          if (noteEl) noteEl.remove();
          else if (typeof btn.remove === "function") btn.remove();
          const slotEl = document.getElementById("re-dongs-fallback-slot");
          if (slotEl) slotEl.innerHTML = "";
          const holdRetryView = Boolean(state.mmView && state.mmView.kb === kbCode);
          if (holdRetryView) state._preserveExactMmView = true;
          try {
            selectDongInDrawer(detail, activeSeoulPolys, state.selectedDongName, state.selectedComplexName, false, null);
          } finally {
            if (holdRetryView) state._preserveExactMmView = false;
          }
          if (shouldRestore) {
            const mmBox = document.getElementById("re-drawer-minimap");
            const mmFocusable = mmBox && mmBox.getAttribute("tabindex") === "0" ? mmBox : null;
            const target =
              (mmBox && (mmBox.querySelector('path.re-dong-poly.has-data[tabindex="0"]') || mmBox.querySelector('path.re-dong-poly[tabindex="0"]') || mmBox.querySelector('[data-pin-complex][tabindex="0"]') || mmFocusable)) ||
              document.querySelector("#re-drawer-dong-tabs .re-dong-tab.active, #re-drawer-dong-tabs .re-dong-tab") ||
              document.querySelector("#re-drawer-complex-cards .re-complex-pick-btn") ||
              document.getElementById("re-drawer-close");
            if (target && typeof target.focus === "function") {
              try { target.focus({ preventScroll: true }); } catch (_) { try { target.focus(); } catch (__) {} }
            }
          }
        } else {
          btn.disabled = false;
          const aeFail = typeof document !== "undefined" ? document.activeElement : null;
          const canRefocusFail = Boolean(
            triggeredFromRetry &&
            (!aeFail || aeFail === document.body || aeFail === document.documentElement || aeFail === btn || aeFail.isConnected === false)
          );
          if (canRefocusFail && typeof btn.focus === "function") {
            try { btn.focus({ preventScroll: true }); } catch (_) { try { btn.focus(); } catch (__) {} }
          }
        }
      });
    };
    const ensureDrawerDongsRetryNote = () => {
      if (!document.getElementById("re-dongs-retry-btn")) {
        const html = '<div class="re-dongs-fallback-note" role="status"><span>행정동 경계를 불러오지 못해 시·구 외곽선·단지 핀만 축소 표시 중입니다.</span> <button type="button" class="re-pill" id="re-dongs-retry-btn">동 경계 다시 불러오기</button></div>';
        const slotEl = document.getElementById("re-dongs-fallback-slot");
        if (slotEl) {
          slotEl.innerHTML = html;
        } else {
          const mmBox = document.getElementById("re-drawer-minimap");
          if (mmBox) mmBox.innerHTML = html;
        }
      }
      bindDongsRetryBtn(document.getElementById("re-dongs-retry-btn"));
    };
    state.onDrawerDongCorrupt = (badKb) => {
      if (badKb !== kbCode) return;
      const isCurrentOrRetained = mySeq === state.drawerReqSeq || Boolean(state.activeDrawerPendingRefresh && state.activeDrawerPendingRefresh.kbCode === kbCode);
      if (!isCurrentOrRetained) return;
      setActiveDrawerDongs(null, "");
      ensureDrawerDongsRetryNote();
    };
    // R20-P1-01 + R20-P2-03 + R22-P2-01 + R25 (R24-P2-01/P2-02/P2-03) + R26 (R25-P2-02): 전체 매니페스트 변경·배후 캐시 축출·1회성 예외/읽기불가 프록시/변이 게터 시 드로어 즉시 무효화 + 결함 키 즉각 제거!
    const invalidateDisplayedDrawerPolys = () => {
      if (drawer.hidden || !state.activeDrawerRelease || state.activeDrawerRelease.kbCode !== kbCode || state.activeDrawerRelease.seq !== mySeq) return false;
      const invReqSeq = state.drawerReqSeq;
      const newSig = getDongManifestSig(kbCode);
      if (drawer.hidden || state.drawerReqSeq !== invReqSeq || !state.activeDrawerRelease || state.activeDrawerRelease.kbCode !== kbCode || state.activeDrawerRelease.seq !== mySeq) return false;
      const isGgKb = kbCode.startsWith("41");
      const cacheMapNow = isGgKb ? state.gyeonggiDongs : state.seoulDongs;
      const cacheIsOwned = isOwnedDongCacheMap(cacheMapNow);
      const curBindingNow = state.activeDrawerRelease && state.activeDrawerRelease.kbCode === kbCode
        ? state.activeDrawerRelease.dongBinding
        : null;
      const bindingMatchedBeforeRead = Boolean(!curBindingNow || isDongBindingStillOwned(curBindingNow));
      const preDescNow = activeSeoulPolys && cacheIsOwned ? safeGetOwnPropDesc(cacheMapNow, kbCode) : null;
      const liveEntNow = activeSeoulPolys && cacheIsOwned ? safeReadDongCacheEntry(cacheMapNow, kbCode) : null;
      const sameCacheNow = Boolean(cacheIsOwned && (!curBindingNow || curBindingNow.cacheObj === cacheMapNow));
      const stillOwnedNow = Boolean(
        sameCacheNow &&
        bindingMatchedBeforeRead &&
        liveEntNow &&
        liveEntNow.ok &&
        liveEntNow.value === activeSeoulPolys &&
        isDongEntryStillOwned(cacheMapNow, isGgKb, kbCode, preDescNow, activeSeoulPolys) &&
        (!curBindingNow || isDongBindingStillOwned(curBindingNow))
      );
      const backingEvicted = Boolean(activeSeoulPolys && !stillOwnedNow);
      const shouldDropBroken = Boolean(
        (!cacheIsOwned && cacheMapNow && typeof cacheMapNow === "object") ||
        (
          liveEntNow &&
          liveEntNow.present &&
          !stillOwnedNow &&
          (
            !liveEntNow.ok ||
            !isNonEmptyReadableArray(liveEntNow.value) ||
            (preDescNow && typeof preDescNow.get === "function" && liveEntNow.value !== activeSeoulPolys)
          )
        )
      );
      const needsClear = Boolean(
        activeSeoulPolys &&
        (!newSig || activeSeoulPolysSig !== newSig || backingEvicted)
      );
      if (!needsClear) return false;
      if (drawer.hidden || state.drawerReqSeq !== invReqSeq || !state.activeDrawerRelease || state.activeDrawerRelease.kbCode !== kbCode || state.activeDrawerRelease.seq !== mySeq) return false;
      setActiveDrawerDongs(null, "");
      if (shouldDropBroken) {
        safeDropDongCacheKey(isGgKb, kbCode, true);
      }
      ensureDrawerDongsRetryNote();
      const mmBoxNow = document.getElementById("re-drawer-minimap");
      if (mmBoxNow) {
        const aeBeforeInv = typeof document !== "undefined" ? document.activeElement : null;
        const focusInMm = Boolean(aeBeforeInv && (aeBeforeInv === mmBoxNow || (typeof mmBoxNow.contains === "function" && mmBoxNow.contains(aeBeforeInv))));
        const savedMmTarget = focusInMm ? captureDrawerFocusTarget() : null;
        const holdInvView = Boolean(state.mmView && state.mmView.kb === kbCode);
        if (holdInvView) state._preserveExactMmView = true;
        try {
          safeRenderDongMinimap(mmBoxNow, detail, null, state.selectedDongName);
        } finally {
          if (holdInvView) state._preserveExactMmView = false;
        }
        if (focusInMm) {
          const cssEsc = (s) => (typeof CSS !== "undefined" && typeof CSS.escape === "function" ? CSS.escape(String(s)) : String(s).replace(/["\\]/g, "\\$&"));
          let t = null;
          if (savedMmTarget && savedMmTarget.type === "pin" && savedMmTarget.name) t = mmBoxNow.querySelector(`[data-pin-complex="${cssEsc(savedMmTarget.name)}"]`);
          else if (savedMmTarget && savedMmTarget.type === "mmBtn" && savedMmTarget.ariaLabel) t = mmBoxNow.querySelector(`[aria-label="${cssEsc(savedMmTarget.ariaLabel)}"]`);
          else if (savedMmTarget && savedMmTarget.type === "mmExpand") t = mmBoxNow.querySelector(".re-mm-expand-btn");
          if (!t || (typeof t.getAttribute === "function" && t.getAttribute("tabindex") === "-1")) {
            t = mmBoxNow.querySelector('[data-pin-complex][tabindex="0"]') ||
              document.querySelector("#re-drawer-dong-tabs .re-dong-tab.active, #re-drawer-dong-tabs .re-dong-tab") ||
              document.getElementById("re-drawer-close");
          }
          if (t && typeof t.focus === "function") { try { t.focus({ preventScroll: true }); } catch (_) {} }
        }
      }
      return true;
    };
    state.invalidateRetainedDrawerGeo = invalidateDisplayedDrawerPolys;
    // R19-P1-01 + R19-P1-02 + R20-P2-03: 열린 드로어 상태에서 새 지오가 설치/해제되면 (a) 구 매니페스트 경계 즉시 제거+재시도 노출, (b) 미완성 드로어는 동일 세대여도 행정동 자동 복구!
    state.onGeoInstalled = () => {
      if (mySeq !== state.drawerReqSeq || drawer.hidden || ctrl.signal.aborted) return;
      invalidateDisplayedDrawerPolys();
      if (
        !activeSeoulPolys &&
        state.activeDrawerDongRetrySeq !== mySeq &&
        state.geo !== lastAutoDongGeoRef &&
        isActiveGeoValidated(state.geo) &&
        hasFreshDongManifest(kbCode)
      ) {
        lastAutoDongGeoRef = state.geo;
        (async () => {
          let autoLoaded = null;
          try {
            autoLoaded = await ensureDistrictDongs(ctrl.signal, kbCode, false);
          } catch (_) {
            return;
          }
          if (mySeq !== state.drawerReqSeq || drawer.hidden || ctrl.signal.aborted) return;
          if (!detailMatchesConfirmedRelease(detail)) {
            openRegionDrawer(kbCode, state.selectedDongName, state.selectedComplexName, state.lastFocusTrigger, { preserveInteractiveState: true });
            return;
          }
          const validAutoBinding = autoLoaded ? resolveOwnedDongBinding(autoLoaded, kbCode) : null;
          if (validAutoBinding && setActiveDrawerDongs(validAutoBinding, getDongManifestSig(kbCode))) {
            const oldRetryBtn = document.getElementById("re-dongs-retry-btn");
            const aeBeforeAuto = typeof document !== "undefined" ? document.activeElement : null;
            const wasOnRetry = Boolean(oldRetryBtn && aeBeforeAuto === oldRetryBtn);
            const slotEl = document.getElementById("re-dongs-fallback-slot");
            if (slotEl) slotEl.innerHTML = "";
            if (oldRetryBtn && oldRetryBtn.isConnected !== false && typeof oldRetryBtn.remove === "function") oldRetryBtn.remove();
            const holdAutoView = Boolean(state.mmView && state.mmView.kb === kbCode);
            if (holdAutoView) state._preserveExactMmView = true;
            try {
              selectDongInDrawer(detail, activeSeoulPolys, state.selectedDongName, state.selectedComplexName, false, null);
            } finally {
              if (holdAutoView) state._preserveExactMmView = false;
            }
            if (wasOnRetry) {
              const mmBox = document.getElementById("re-drawer-minimap");
              const mmFocusable = mmBox && mmBox.getAttribute("tabindex") === "0" ? mmBox : null;
              const t =
                (mmBox && (mmBox.querySelector('path.re-dong-poly.has-data[tabindex="0"]') || mmBox.querySelector('path.re-dong-poly[tabindex="0"]') || mmBox.querySelector('[data-pin-complex][tabindex="0"]') || mmFocusable)) ||
                document.querySelector("#re-drawer-dong-tabs .re-dong-tab.active, #re-drawer-dong-tabs .re-dong-tab") ||
                document.getElementById("re-drawer-close");
              if (t && typeof t.focus === "function") { try { t.focus({ preventScroll: true }); } catch (_) {} }
            }
          }
        })();
      }
    };
    bindDongsRetryBtn(document.getElementById("re-dongs-retry-btn"));
    if ((kbCode.startsWith("11") || kbCode.startsWith("41")) && !activeSeoulPolys) {
      ensureDrawerDongsRetryNote();
    }

    const tabsBox = document.getElementById("re-drawer-dong-tabs");
    if (tabsBox) {
      tabsBox.querySelectorAll(".re-dong-tab").forEach((btn) => {
        btn.addEventListener("click", () => {
          const dn = btn.getAttribute("data-dong") || null;
          const tabReqSeq = state.drawerReqSeq;
          const tabSelGen = state.drawerSelectGen || 0;
          const tabMmGen = state.mmRenderGen || 0;
          const isTabDead = () => Boolean(
            state.drawerReqSeq !== tabReqSeq ||
            drawer.hidden ||
            !state.activeDrawerRelease ||
            state.activeDrawerRelease.kbCode !== kbCode ||
            state.activeDrawerRelease.seq !== mySeq ||
            (state.drawerSelectGen || 0) !== tabSelGen ||
            (state.mmRenderGen || 0) !== tabMmGen
          );
          if (isTabDead()) return;
          state.peekDongKb = null;
          state.peekDongName = null;
          state.peekDongMsg = null;
          state.clearActivePeek = null;
          // R18-P1-01 + R19-P1-01 + R20-P2-03 + R25 (R24-P2-01/P2-03) + R26 (R25-P2-03) + R28: 재진입(닫힘·전환·중첩탭·확대) 즉시 중단 + 매니페스트/캐시 정합화!
          if (activeSeoulPolys && !isActiveDrawerDongsStillValid(kbCode, activeSeoulPolys)) {
            if (isTabDead()) {
              reconcileLiveDrawerOwnership(kbCode, state.selectedDongName, detail);
              return;
            }
            setActiveDrawerDongs(null, "");
            ensureDrawerDongsRetryNote();
          }
          if (isTabDead()) {
            reconcileLiveDrawerOwnership(kbCode, state.selectedDongName, detail);
            return;
          }
          const isGgKb = kbCode.startsWith("41");
          const cacheMap = isGgKb ? state.gyeonggiDongs : state.seoulDongs;
          let curPolys = activeSeoulPolys;
          if (!curPolys && cacheMap) {
            const ownedTabBinding = resolveOwnedDongBinding(cacheMap, kbCode);
            if (isTabDead()) {
              reconcileLiveDrawerOwnership(kbCode, state.selectedDongName, detail);
              return;
            }
            if (ownedTabBinding && setActiveDrawerDongs(ownedTabBinding)) {
              if (isTabDead()) {
                reconcileLiveDrawerOwnership(kbCode, state.selectedDongName, detail);
                return;
              }
              curPolys = activeSeoulPolys;
              const slotEl = document.getElementById("re-dongs-fallback-slot");
              if (slotEl) slotEl.innerHTML = "";
              const oldBtn = document.getElementById("re-dongs-retry-btn");
              if (oldBtn && typeof oldBtn.remove === "function") oldBtn.remove();
            }
          }
          if (isTabDead()) {
            reconcileLiveDrawerOwnership(kbCode, state.selectedDongName, detail);
            return;
          }
          state._autoFocusDong = true;
          selectDongInDrawer(detail, curPolys, dn, null, false, { type: "dongTab", name: dn || "" }, kbCode);
        });
      });
    }

    if (mySeq !== state.drawerReqSeq || ctrl.signal.aborted || drawer.hidden || (state.drawerSelectGen || 0) !== preInitSelGen) return;
    if (preserveState) {
      state.minimapExpanded = preSwapExpanded;
      state.mmView = preSwapMmView;
    }
    const holdExactView = Boolean(preserveState && preSwapMmView && preSwapMmView.kb === kbCode);
    if (holdExactView) state._preserveExactMmView = true;
    try {
      selectDongInDrawer(detail, activeSeoulPolys, effDong, effComplex, Boolean(!preserveState && effComplex), preSwapFocus, kbCode);
    } finally {
      if (holdExactView) state._preserveExactMmView = false;
    }

    if (mySeq !== state.drawerReqSeq || ctrl.signal.aborted || drawer.hidden) return;
    // P0-03: 지역 선택 시 시뮬레이터 규제지역 LTV 안내 동기화 이벤트 발송(독립 스냅샷 전달로 오픈 드로어 격리 유지!)
    window.dispatchEvent(new CustomEvent("re-region-selected", { detail: snapshotDetailForDrawer(detail) }));
  }

  function setDrawerBackgroundInert(isOpen) {
    const drawer = document.getElementById("re-drawer");
    const veil = document.getElementById("re-drawer-veil");
    if (!document.body || !document.body.children) return;
    Array.from(document.body.children).forEach((el) => {
      // R3-P2-02 (R4): 드로어·배경막 본인 및 그 조상 요소는 절대 inert/aria-hidden 대상에서 제외!
      if (
        el === drawer ||
        el === veil ||
        (drawer && typeof el.contains === "function" && el.contains(drawer)) ||
        (veil && typeof el.contains === "function" && el.contains(veil))
      ) {
        return;
      }
      if (isOpen) {
        if (!el.hasAttribute("data-re-prev-aria-hidden")) {
          el.setAttribute("data-re-prev-aria-hidden", el.getAttribute("aria-hidden") || "");
        }
        el.setAttribute("aria-hidden", "true");
        try { el.inert = true; } catch (_) {}
      } else if (el.hasAttribute("data-re-prev-aria-hidden")) {
        const prev = el.getAttribute("data-re-prev-aria-hidden");
        el.removeAttribute("data-re-prev-aria-hidden");
        if (prev) el.setAttribute("aria-hidden", prev);
        else el.removeAttribute("aria-hidden");
        try { el.inert = false; } catch (_) {}
      }
    });
  }

  function handleDrawerKeydownTrap(ev) {
    const drawer = document.getElementById("re-drawer");
    if (!drawer || drawer.hidden) return;
    if (ev.key === "Escape" || ev.key === "Esc") {
      if (state.peekDongName && typeof state.clearActivePeek === "function") {
        ev.preventDefault();
        if (typeof ev.stopPropagation === "function") ev.stopPropagation();
        state.clearActivePeek();
        return;
      }
      ev.preventDefault();
      closeRegionDrawer();
      return;
    }
    if (ev.key !== "Tab") return;
    const focusables = Array.from(
      drawer.querySelectorAll('a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])')
    ).filter((el) => el.offsetParent !== null || el === document.activeElement);
    if (!focusables.length) return;
    const first = focusables[0];
    const last = focusables[focusables.length - 1];
    if (ev.shiftKey && document.activeElement === first) {
      ev.preventDefault();
      last.focus();
    } else if (!ev.shiftKey && document.activeElement === last) {
      ev.preventDefault();
      first.focus();
    }
  }

  function closeRegionDrawer() {
    // R2-P2-05 + R28 (R27-P2-08): 닫는 즉시 요청·미니맵·선택 순번을 모두 증가시켜 진행 중·지연된 렌더 및 리스너 누수를 원천 차단!
    state.drawerReqSeq += 1;
    state.mmRenderGen = (state.mmRenderGen || 0) + 1;
    state.drawerSelectGen = (state.drawerSelectGen || 0) + 1;
    _activeDrawerSnapshot = null;
    _activeDrawerSnapshotKb = null;
    state.onDrawerDongCorrupt = null;
    state.activeDrawerRelease = null;
    state.activeDrawerDongRetrySeq = null;
    state.activeDrawerPendingRefresh = null;
    state.invalidateRetainedDrawerGeo = null;
    state.getActiveDrawerDongs = null;
    state.onReleaseAdvanced = null;
    state.onGeoInstalled = null;
    if (state.drawerAbort) {
      try { state.drawerAbort.abort(); } catch (_) {}
      state.drawerAbort = null;
    }
    if (state.mmCleanup) {
      try { state.mmCleanup(); } catch (_) {}
      state.mmCleanup = null;
    }
    state.minimapExpanded = false;
    state.mmView = null;
    state.peekDongKb = null;
    state.peekDongName = null;
    state.peekDongMsg = null;
    state.clearActivePeek = null;
    const drawer = document.getElementById("re-drawer");
    const veil = document.getElementById("re-drawer-veil");
    if (document.documentElement && document.documentElement.classList) document.documentElement.classList.remove("re-drawer-locked");
    if (document.body && document.body.classList) document.body.classList.remove("re-drawer-locked");
    setDrawerBackgroundInert(false);
    if (drawer) {
      if (state.drawerCloseTimer) {
        clearTimeout(state.drawerCloseTimer);
        state.drawerCloseTimer = null;
      }
      drawer.classList.remove("open");
      drawer.hidden = true;
    }
    if (veil) veil.hidden = true;
    let trig = state.lastFocusTrigger;
    const trigMeta = state.lastFocusTriggerMeta || null;
    state.lastFocusTrigger = null;
    state.lastFocusTriggerMeta = null;
    const isNonFocusContainer = Boolean(
      trig && trig.tagName && /^(TR|ARTICLE|DIV|SECTION|TD)$/i.test(String(trig.tagName)) &&
      !(typeof trig.getAttribute === "function" && trig.getAttribute("tabindex") != null)
    );
    if (trig && (trig.isConnected === false || isNonFocusContainer)) {
      if (trigMeta && trigMeta.type === "recent") {
        const rBar = document.getElementById("re-recent-bar");
        if (rBar && !rBar.hidden) {
          trig = rBar.querySelector(`[data-re-recent-kb="${trigMeta.kb}"]`) || rBar.querySelector("[data-re-recent-kb]") || trig;
        }
      } else if (trigMeta && trigMeta.type === "screener") {
        const cardsBox = document.getElementById("re-screener-cards");
        const tbodyBox = document.getElementById("re-screener-tbody");
        const useCards = Boolean(cardsBox && cardsBox.classList && cardsBox.classList.contains("active"));
        const targetHost = useCards ? cardsBox : tbodyBox;
        if (targetHost && typeof targetHost.querySelector === "function") {
          trig = targetHost.querySelector(`.re-scr-open-btn[data-open-re-region="${trigMeta.kb}"]`)
            || targetHost.querySelector(".re-scr-open-btn")
            || trig;
        }
      } else if (trig.isConnected === false && typeof trig.getAttribute === "function") {
        const kbAttr = trig.getAttribute("data-kb");
        if (gRegions) {
          trig = (kbAttr && gRegions.querySelector(`path[data-kb="${kbAttr}"]`))
            || (state.selectedKb && gRegions.querySelector(`path[data-kb="${state.selectedKb}"]`))
            || trig;
        }
      }
    }
    const isTrigFocusable = (el) => {
      if (!el || typeof el.focus !== "function") return false;
      if (el.isConnected === false) return false;
      if (typeof el.getAttribute === "function") {
        if (el.getAttribute("aria-hidden") === "true") return false;
        if (el.getAttribute("tabindex") === "-1") return false;
      }
      if (el.style && el.style.display === "none") return false;
      if (typeof el.closest === "function" && el.closest("[hidden]")) return false;
      return true;
    };
    if (isTrigFocusable(trig)) {
      try { trig.focus(); } catch (_) {}
    } else {
      const fallbackEl = document.getElementById("re-map-stage")
        || document.getElementById("re-map-search")
        || document.getElementById("re-f-q")
        || document.getElementById("re-f-sort");
      if (fallbackEl && typeof fallbackEl.focus === "function") {
        try { fallbackEl.focus(); } catch (_) {}
      }
    }
  }

  window.openReRegionDrawer = openRegionDrawer;
  window.closeReRegionDrawer = closeRegionDrawer;
  window.updateReMapBudget = function (budgetOrBundle, switchToBudgetMode) {
    // R2-P0-01 + R2-P1-01: 지역별 예산 번들 및 0원·null 정확 보존!
    if (budgetOrBundle && typeof budgetOrBundle === "object") {
      if (budgetOrBundle.valid && budgetOrBundle.primary) {
        state.budgetBundle = budgetOrBundle;
        state.budgetEok = Math.max(0, Number(budgetOrBundle.primary.maxBudgetEok));
      } else {
        state.budgetBundle = null;
        state.budgetEok = null;
      }
    } else if (budgetOrBundle === null || budgetOrBundle === undefined || !Number.isFinite(Number(budgetOrBundle))) {
      state.budgetBundle = null;
      state.budgetEok = null;
    } else {
      state.budgetBundle = null;
      state.budgetEok = Math.max(0, Number(budgetOrBundle));
    }
    if (switchToBudgetMode) {
      state.colorMode = "budget";
      document.querySelectorAll("[data-re-mode]").forEach((btn) => {
        const active = btn.getAttribute("data-re-mode") === "budget";
        btn.classList.toggle("active", active);
        btn.setAttribute("aria-pressed", active ? "true" : "false");
      });
    }
    repaintChoropleth();
  };

  function buildStationAliases(rawName, disp) {
    const out = new Set([rawName, disp]);
    const parenIdx = rawName.indexOf("(");
    if (parenIdx >= 0) {
      const base = rawName.slice(0, parenIdx).trim();
      if (base) {
        out.add(base);
        out.add(base.endsWith("역") ? base : `${base}역`);
      }
      const m = rawName.match(/\(([^)]+)\)/);
      if (m && m[1]) {
        const inner = m[1].replace(/^구\s*/, "").trim();
        if (inner) {
          out.add(inner);
          out.add(inner.endsWith("역") ? inner : `${inner}역`);
        }
      }
    } else if (!rawName.endsWith("역")) {
      out.add(`${rawName}역`);
    }
    return Array.from(out);
  }

  function buildSearchEntries() {
    const entries = [];
    // 1. 67개 구·시
    (state.regionsList || []).forEach((r) => {
      const wTxt = r.wow_sale_pct == null ? "—" : `${r.wow_sale_pct > 0 ? "+" : ""}${Number(r.wow_sale_pct).toFixed(2)}%`;
      entries.push({
        kind: r.sido === "서울" ? "서울 구" : "경기 시·구",
        label: r.name,
        sub: `추정 ${Number(r.sale_eok).toFixed(1)}억 · 주간 ${wTxt}`,
        kb: r.kb_code,
        dong: null,
        complex: null,
      });
    });
    // 2. P1-05 + R19-P2-05 + R20-P2-01 + R21-P2-03 + R22-P2-03: 고유 속성(hasOwnProperty)으로만 유효 지역 코드 인정!
    (state.searchEntriesFromApi || []).forEach((e) => {
      if (e && typeof e === "object" && !Array.isArray(e) && typeof e.label === "string" && e.label.trim()) {
        const validKb = typeof e.kb === "string" && state.regionsByCode && Object.prototype.hasOwnProperty.call(state.regionsByCode, e.kb) ? e.kb : null;
        const hasCoords =
          typeof e.lon === "number" && Number.isFinite(e.lon) && e.lon >= 124 && e.lon <= 132 &&
          typeof e.lat === "number" && Number.isFinite(e.lat) && e.lat >= 33 && e.lat <= 40;
        if (!validKb && !hasCoords) return;
        entries.push({
          label: e.label,
          sub: typeof e.sub === "string" ? e.sub : "",
          kind: typeof e.kind === "string" ? e.kind : "",
          kb: validKb,
          dong: validKb && typeof e.dong === "string" ? e.dong : null,
          complex: validKb && typeof e.complex === "string" ? e.complex : null,
          rawName: typeof e.rawName === "string" ? e.rawName : undefined,
          aliases: Array.isArray(e.aliases) ? e.aliases.filter((a) => typeof a === "string") : undefined,
          lon: hasCoords ? e.lon : undefined,
          lat: hasCoords ? e.lat : undefined,
          lineId: typeof e.lineId === "string" ? e.lineId : undefined,
          lineIds: Array.isArray(e.lineIds) ? e.lineIds.filter((x) => typeof x === "string") : undefined,
        });
      }
    });
    // 3. 14개 지하철·GTX 노선 역 — 환승역은 1개 항목으로 병합 (예: 잠실역 → 2호선·8호선)
    if (state.geo && state.geo.subway_lines) {
      const grouped = new Map();
      state.geo.subway_lines.forEach((line) => {
        (line.stations || []).forEach((st) => {
          const rawName = String(st[0] || "");
          if (!rawName) return;
          const disp = rawName.endsWith("역") || rawName.indexOf("(") >= 0 ? rawName : `${rawName}역`;
          const gKey = disp;
          const cur = grouped.get(gKey);
          if (!cur) {
            grouped.set(gKey, {
              disp,
              rawName,
              aliases: new Set(buildStationAliases(rawName, disp)),
              lineNames: [line.name],
              lineIds: [line.id],
              lon: st[1],
              lat: st[2],
            });
          } else {
            buildStationAliases(rawName, disp).forEach((a) => cur.aliases.add(a));
            if (!cur.lineNames.includes(line.name)) cur.lineNames.push(line.name);
            if (!cur.lineIds.includes(line.id)) cur.lineIds.push(line.id);
          }
        });
      });
      grouped.forEach((g) => {
        entries.push({
          kind: g.lineNames.slice(0, 3).join("·") + (g.lineNames.length > 3 ? ` 외 ${g.lineNames.length - 3}` : ""),
          label: g.disp,
          rawName: g.rawName,
          aliases: Array.from(g.aliases),
          sub: g.lineNames.length > 1 ? `환승역 (${g.lineNames.join("·")}) 위치로 이동` : "지하철·GTX 위치로 이동",
          lon: g.lon,
          lat: g.lat,
          lineId: g.lineIds[0],
          lineIds: g.lineIds,
        });
      });
    }
    return entries;
  }

  function svgPointFromClient(svg, clientX, clientY) {
    try {
      const ctm = svg.getScreenCTM();
      if (ctm) {
        const pt = svg.createSVGPoint();
        pt.x = clientX;
        pt.y = clientY;
        const p = pt.matrixTransform(ctm.inverse());
        return [p.x, p.y];
      }
    } catch (_) {}
    const rect = svg.getBoundingClientRect();
    return [
      ((clientX - rect.left) / Math.max(1, rect.width)) * STAGE_W,
      ((clientY - rect.top) / Math.max(1, rect.height)) * STAGE_H,
    ];
  }

  function detectPointSido(lon, lat) {
    const geoSrc = activeGeoForRead();
    if (!geoSrc) return "서울";
    const regLen = readStrictArrayLen(geoSrc.regions);
    if (regLen <= 0) return "서울";
    const pip = (x, y, ring) => {
      const rLen = readStrictArrayLen(ring);
      if (rLen < 4) return false;
      let ins = false;
      for (let i = 0; i < rLen - 1; i++) {
        const x1 = ring[i][0], y1 = ring[i][1];
        const x2 = ring[i + 1][0], y2 = ring[i + 1][1];
        if (((y1 > y) !== (y2 > y)) && (x < ((x2 - x1) * (y - y1)) / (y2 - y1 + 1e-18) + x1)) ins = !ins;
      }
      return ins;
    };
    const regs = geoSrc.regions;
    for (let i = 0; i < regLen; i++) {
      const r = regs[i];
      if (!r || r.sido !== "서울") continue;
      const pLen = readStrictArrayLen(r.polys);
      for (let j = 0; j < pLen; j++) {
        if (pip(lon, lat, r.polys[j])) return "서울";
      }
    }
    for (let i = 0; i < regLen; i++) {
      const r = regs[i];
      if (!r || r.sido === "서울") continue;
      const pLen = readStrictArrayLen(r.polys);
      for (let j = 0; j < pLen; j++) {
        if (pip(lon, lat, r.polys[j])) return "경기";
      }
    }
    let bestSido = "경기", bestD = 1e9;
    for (let i = 0; i < regLen; i++) {
      const c = regs[i] && regs[i].centroid;
      if (readStrictArrayLen(c) < 2) continue;
      const d = Math.hypot((lon - c[0]) * COS_LAT, lat - c[1]);
      if (d < bestD) { bestD = d; bestSido = regs[i].sido; }
    }
    return bestSido;
  }

  function getMapPresets() {
    const geoSrc = activeGeoForRead();
    return {
      capital: [126.68, 37.24, 127.32, 37.76],
      all: geoSrc ? geoSrc.meta.bounds_all : [126.35, 36.89, 127.85, 38.28],
      seoul: geoSrc ? geoSrc.meta.bounds_seoul : [126.76, 37.42, 127.19, 37.70],
      south: [126.90, 37.16, 127.24, 37.55],
      north: [126.72, 37.53, 127.20, 37.78],
      west: [126.68, 37.36, 126.99, 37.65],
    };
  }

  function setPresetActive(key) {
    document.querySelectorAll("[data-re-preset]").forEach((b) => {
      b.classList.toggle("active", b.getAttribute("data-re-preset") === key);
    });
  }

  function zoomBy(factor) {
    const nk = Math.max(0.75, Math.min(9.5, state.k * factor));
    const cx = STAGE_W / 2, cy = STAGE_H / 2;
    state.tx = cx - ((cx - state.tx) / state.k) * nk;
    state.ty = cy - ((cy - state.ty) / state.k) * nk;
    state.k = nk;
    applyTransform();
  }

  // P2-04: 홈 버튼과 키보드 '0'이 동일한 수도권 기본 초기화 함수 공유!
  function resetMapView() {
    state.layers.seoul = true;
    state.layers.gg = true;
    state.selectedStationName = null;
    rebuildLandClip();
    syncScopeButtonsUi();
    setPresetActive("capital");
    fitBounds(getMapPresets().capital, 0.92);
    announceMap("수도권 기본 화면으로 초기화되었습니다.");
  }

  function panMap(dx, dy) {
    state.tx += dx;
    state.ty += dy;
    applyTransform();
  }

  function renderMap(expectPrevGeo) {
    const svg = document.getElementById("re-map-svg");
    if (!svg || !isActiveGeoValidated(state.geo)) return false;
    // P1-01A: 기존 SVG·window·ResizeObserver 리스너 완전 정리 후, 새 리스너 등록 이전부터 즉시 정리 소유권(cleanups) 확보 → 예외 발생 시 누수 0건!
    if (typeof state.mapCleanup === "function") {
      try { state.mapCleanup(); } catch (_) {}
      state.mapCleanup = null;
    }
    const cleanups = [];
    const addClean = (fn) => cleanups.push(fn);
    const onManaged = (target, type, fn, opts) => {
      if (!target || typeof target.addEventListener !== "function") return;
      // R7-P1-01A: 등록 직후 예외(post-registration fault)가 발생해도 리스너가 0건 누수되도록 cleanup을 먼저 등록!
      addClean(() => {
        try { target.removeEventListener(type, fn, opts); } catch (_) {}
      });
      target.addEventListener(type, fn, opts);
    };
    state.mapCleanup = () => {
      while (cleanups.length) {
        try { cleanups.pop()(); } catch (_) {}
      }
    };
    const prevHwInit = state.activeHighwaysInitialized;
    const prevHwSet = new Set(state.activeHighways);
    const prevSubSet = new Set(state.activeLines);
    try {
    // R17-P2-05: 검증과 렌더가 동일한 순수 스냅샷(snap) 지문(snapFp)을 공유 — 원시 길이 변이 Proxy 즉시 차단 + 정상 경로 중복 평면스위프 0회!
    const snap = snapshotGeoForRender(state.geo);
    const snapFp = computeGeoFingerprint(snap);
    if (!snapFp) {
      throw new Error("SNAPSHOT_GEO_FP_INVALID");
    }
    const snapHit = validatedGeoEntries.find((e) => e.geo === state.geo);
    let snapValid = false;
    if (snapHit) {
      snapValid = snapHit.fp === snapFp && checkRegionsListAgainstGeoKbs(snapHit.kbSet);
      if (snapValid && expectPrevGeo && Array.isArray(expectPrevGeo.regions)) {
        const prevLen = readStrictArrayLen(expectPrevGeo.regions);
        if (prevLen !== 67) snapValid = false;
        else {
          for (let pi = 0; pi < prevLen; pi++) {
            const pk = expectPrevGeo.regions[pi] && expectPrevGeo.regions[pi].kb_code;
            if (!snapHit.kbSet.has(pk)) { snapValid = false; break; }
          }
        }
      }
    } else {
      snapValid = isValidCapitalGeo(snap, expectPrevGeo);
    }
    if (!snapValid) {
      throw new Error("SNAPSHOT_GEO_INVALID");
    }
    state.geoSnapshot = snap;
    state.geoSnapshotSource = state.geo;
    const boundsAll = snap.meta.bounds_all;
    const rawRegions = snap.regions;
    const hwList = snap.highways || [];
    const subList = snap.subway_lines || [];
    svg.innerHTML = "";
    state.proj = makeProjector(boundsAll);
    state.regionSvgGeom = {};
    const proj = state.proj;

    // R8-P2-01: 일시적 레이어 생략 시 사용자 선택 의도 보존, 비어있지 않은 최신 노선 ID 집합으로만 잔여 구ID 정리!
    if (hwList.length > 0) {
      if (!state.activeHighwaysInitialized) {
        state.activeHighways = new Set(hwList.map((h) => h.id));
        state.activeHighwaysInitialized = true;
      } else {
        const validHwIds = new Set(hwList.map((h) => h.id));
        state.activeHighways = new Set(Array.from(state.activeHighways).filter((id) => validHwIds.has(id)));
      }
    }
    if (subList.length > 0) {
      const validSubIds = new Set(subList.map((l) => l.id));
      state.activeLines = new Set(Array.from(state.activeLines).filter((id) => validSubIds.has(id)));
    }

    const defs = svgEl("defs");
    landClipPath = svgEl("clipPath", { id: "re-land-clip" });
    defs.appendChild(landClipPath);
    svg.appendChild(defs);

    gViewport = svgEl("g", { id: "re-viewport" });
    gWash = svgEl("g", { id: "re-g-wash" });
    gRegions = svgEl("g", { id: "re-g-regions" });
    gActiveRings = svgEl("g", { id: "re-g-active-rings", "pointer-events": "none" });
    gFocusRings = svgEl("g", { id: "re-g-focus-rings", "pointer-events": "none" });
    ringSelected = svgEl("path", { class: "re-region-ring-selected", style: "display:none;" });
    ringHover = svgEl("path", { class: "re-region-ring-hover", style: "display:none;" });
    ringFocusHalo = svgEl("path", { class: "re-region-ring-focus-halo", style: "display:none;" });
    ringFocus = svgEl("path", { class: "re-region-ring-focus", style: "display:none;" });
    gActiveRings.appendChild(ringSelected);
    gActiveRings.appendChild(ringHover);
    gFocusRings.appendChild(ringFocusHalo);
    gFocusRings.appendChild(ringFocus);
    seoulOuterCasing = null;
    gRegulation = svgEl("g", { id: "re-g-regulation" });
    gRivers = svgEl("g", { id: "re-g-rivers", "clip-path": "url(#re-land-clip)" });
    gRiverHalos = svgEl("g");
    gRiverCores = svgEl("g");
    gRiverLabels = svgEl("g");
    gHighways = svgEl("g", { id: "re-g-highways", "clip-path": "url(#re-land-clip)" });
    gHwCasings = svgEl("g");
    gHwCores = svgEl("g");
    gHwLabels = svgEl("g");
    gSubway = svgEl("g", { id: "re-g-subway" });
    const gSubTrackClip = svgEl("g", { "clip-path": "url(#re-land-clip)" });
    gSubCasings = svgEl("g");
    gSubCores = svgEl("g");
    gSubMarks = svgEl("g");
    gBridges = svgEl("g", { id: "re-g-bridges" });
    gLandmarks = svgEl("g", { id: "re-g-landmarks" });
    gLabels = svgEl("g", { id: "re-g-labels" });

    const sortedRegions = rawRegions.slice().sort((a, b) => (a.sido === "서울" ? 1 : 0) - (b.sido === "서울" ? 1 : 0));
    const tooltip = document.getElementById("re-map-tooltip");
    const stage = document.getElementById("re-map-stage");

    // nihonchizu 영감 워시(외곽 후광 + 스티커 흰 테두리 + 그림자) — 내부 경계선 오염 없이 외곽만 부드럽게 감쌈!
    ["경기", "서울"].forEach((sido) => {
      const subset = sortedRegions.filter((r) => r.sido === sido);
      const unionD = subset.map((r) => polyToD(r.polys, proj)).join(" ");
      if (!unionD) return;
      const wg = svgEl("g", { "data-wash-sido": sido });
      wg.appendChild(svgEl("path", { d: unionD, class: "re-land-aura" }));
      wg.appendChild(svgEl("path", { d: unionD, class: "re-land-shadow", transform: "translate(0, 3.2)" }));
      wg.appendChild(svgEl("path", { d: unionD, class: "re-land-sticker" }));
      gWash.appendChild(wg);
    });

    // 마우스 호버 시 커서 실시간 추적(0ms 즉시 전환 + pointer-events: none), 키보드 포커스 시 중심 고정 + aria-describedby + Escape 즉시 해제!
    if (tooltip && !tooltip.getAttribute("role")) {
      tooltip.setAttribute("role", "tooltip");
    }
    let tipHideTimer = null;
    let tipHoverRegionKb = null;
    let lastHoverClientPt = null;
    let tipFocusRegionKb = null;
    let tipFocusDismissed = false;
    let tipShownKb = null;
    let tipShownByHover = false;
    let tipDescribedKb = null;
    const setRingD = (el, dStr) => {
      if (!el) return;
      if (dStr) {
        el.setAttribute("d", dStr);
        el.style.display = "";
      } else {
        el.setAttribute("d", "");
        el.style.display = "none";
      }
    };
    const setFocusRings = (dStr) => {
      setRingD(ringFocusHalo, dStr);
      setRingD(ringFocus, dStr);
    };
    const syncActiveRingsVisibility = () => {
      if (!gRegions) return;
      if (tipHoverRegionKb) {
        const hp = gRegions.querySelector(`path[data-kb="${tipHoverRegionKb}"]`);
        if (!hp || hp.style.display === "none") {
          tipHoverRegionKb = null;
          lastHoverClientPt = null;
          setRingD(ringHover, "");
        }
      }
      if (tipFocusRegionKb) {
        const fp = gRegions.querySelector(`path[data-kb="${tipFocusRegionKb}"]`);
        if (!fp || fp.style.display === "none" || fp.getAttribute("tabindex") === "-1") {
          tipFocusRegionKb = null;
          setFocusRings("");
        }
      }
    };
    const syncTipDescribedBy = (activeKb) => {
      if (!gRegions) return;
      if (tipDescribedKb && tipDescribedKb !== activeKb) {
        const prevP = gRegions.querySelector(`path[data-kb="${tipDescribedKb}"]`);
        if (prevP) prevP.setAttribute("aria-describedby", `re-reg-desc-${tipDescribedKb}`);
      }
      if (activeKb && tooltip && !tooltip.hidden) {
        const curP = gRegions.querySelector(`path[data-kb="${activeKb}"]`);
        if (curP) curP.setAttribute("aria-describedby", "re-map-tooltip");
        tipDescribedKb = activeKb;
      } else {
        tipDescribedKb = null;
      }
    };
    const cancelTipHide = () => {
      if (tipHideTimer) {
        clearTimeout(tipHideTimer);
        tipHideTimer = null;
      }
    };
    // P1-06 + P2-C: Escape로 툴팁만 닫을 때 활성 키보드 포커스 윤곽선(ringFocus)은 유지하되, 이후 mouseleave로 툴팁이 재출현하지 않도록 명시 해제 플래그 기록!
    const dismissTooltipOnly = () => {
      cancelTipHide();
      if (tipFocusRegionKb) tipFocusDismissed = true;
      tipShownKb = null;
      tipShownByHover = false;
      if (tooltip) {
        tooltip.hidden = true;
        if (tooltip.classList) tooltip.classList.remove("is-following");
      }
      syncTipDescribedBy(null);
    };
    const hideTipImmediate = () => {
      dismissTooltipOnly();
      tipHoverRegionKb = null;
      lastHoverClientPt = null;
      tipFocusRegionKb = null;
      tipFocusDismissed = false;
      setRingD(ringHover, "");
      setFocusRings("");
    };
    const scheduleTipHide = (delayMs) => {
      cancelTipHide();
      const d = Number.isFinite(delayMs) ? delayMs : 35;
      tipHideTimer = setTimeout(() => {
        tipHideTimer = null;
        if (tipHoverRegionKb) return;
        if (tipFocusRegionKb && !tipFocusDismissed) {
          showTipForRegion(tipFocusRegionKb, null, false);
          return;
        }
        tipShownKb = null;
        tipShownByHover = false;
        if (tooltip) {
          tooltip.hidden = true;
          if (tooltip.classList) tooltip.classList.remove("is-following");
        }
        syncTipDescribedBy(null);
      }, d);
    };
    const positionTipAtClient = (clientX, clientY, gapPx) => {
      if (!tooltip || !stage) return;
      const rect = stage.getBoundingClientRect();
      const maxTipW = Math.max(120, Math.min(260, rect.width - 12));
      const maxTipH = Math.max(80, rect.height - 12);
      tooltip.style.maxWidth = maxTipW.toFixed(0) + "px";
      tooltip.style.maxHeight = maxTipH.toFixed(0) + "px";
      const measuredW = tooltip.offsetWidth || 0;
      const measuredH = tooltip.offsetHeight || 0;
      const tipW = Math.min(maxTipW, measuredW > 0 ? measuredW : 235);
      const tipH = Math.min(maxTipH, measuredH > 0 ? measuredH : 118);
      const maxLx = Math.max(6, rect.width - tipW - 6);
      const maxLy = Math.max(6, rect.height - tipH - 6);
      const gap = Number.isFinite(gapPx) ? gapPx : 16;
      let lx = clientX - rect.left + gap;
      let ly = clientY - rect.top + gap;
      if (lx > maxLx) lx = clientX - rect.left - tipW - gap;
      if (ly > maxLy) ly = clientY - rect.top - tipH - gap;
      const finalLx = Math.max(6, Math.min(maxLx, lx));
      const finalLy = Math.max(6, Math.min(maxLy, ly));
      tooltip.style.left = finalLx.toFixed(2) + "px";
      tooltip.style.top = finalLy.toFixed(2) + "px";
    };
    const showTipForRegion = (kbCode, clientPt, fromHover) => {
      const liveReg = state.regionsByCode[kbCode];
      if (!tooltip || !liveReg) return;
      cancelTipHide();
      const hasW = liveReg.wow_sale_pct != null && Number.isFinite(Number(liveReg.wow_sale_pct));
      const w = hasW ? Number(liveReg.wow_sale_pct) : null;
      const wTxt = hasW ? `${w > 0 ? "+" : ""}${w.toFixed(2)}%` : "—";
      const rTag = liveReg.reg_status === "regulated" ? "규제" : liveReg.reg_status === "partial" ? "일부규제" : "비규제";
      tooltip.innerHTML = `
        <div style="font-weight:760;margin-bottom:3px;">${esc(liveReg.name)} <span class="muted" style="font-weight:500;">(${esc(liveReg.zone)} · ${esc(rTag)})</span></div>
        <div>추정 <strong>${Number(liveReg.sale_eok).toFixed(1)}억</strong> · 전세 <strong>${Number(liveReg.jeonse_eok).toFixed(1)}억</strong> (${Number(liveReg.jeonse_ratio).toFixed(0)}%)</div>
        <div>KB 주간 <strong class="${hasW ? (w > 0 ? "up" : w < 0 ? "down" : "") : "muted"}">${esc(wTxt)}</strong> · 대표 동 ${esc(liveReg.dong_count)} · 단지 ${esc(liveReg.complex_count)}</div>
        <div class="muted" style="font-size:11px;margin-top:3px;">클릭·Enter 시 동별·대표 아파트 단지 확장 (Esc 닫기)</div>
      `;
      tooltip.hidden = false;
      tipShownKb = kbCode;
      tipShownByHover = Boolean(fromHover);
      if (tooltip.classList) tooltip.classList.toggle("is-following", Boolean(fromHover));
      syncTipDescribedBy(kbCode);
      if (clientPt) {
        positionTipAtClient(clientPt[0], clientPt[1], 16);
      } else if (stage && state.regionSvgGeom && state.regionSvgGeom[kbCode]) {
        const geom = state.regionSvgGeom[kbCode];
        const rect = stage.getBoundingClientRect();
        const rK = Number(state.k.toFixed(3));
        const rTx = Number(state.tx.toFixed(2));
        const rTy = Number(state.ty.toFixed(2));
        const visRect = getVisibleViewBoxRect(svg, STAGE_W, STAGE_H);
        const wVis = {
          minX: (visRect.minX - rTx) / rK,
          maxX: (visRect.maxX - rTx) / rK,
          minY: (visRect.minY - rTy) / rK,
          maxY: (visRect.maxY - rTy) / rK,
        };
        const visCen = clippedPolysCentroid(geom.polys, wVis);
        const anc = visCen || geom.anchor;
        const sx = anc[0] * rK + rTx;
        const sy = anc[1] * rK + rTy;
        const s = Math.min(rect.width / STAGE_W, rect.height / STAGE_H);
        const offX = (rect.width - STAGE_W * s) / 2;
        const offY = (rect.height - STAGE_H * s) / 2;
        positionTipAtClient(rect.left + offX + sx * s, rect.top + offY + sy * s, 10);
      }
    };
    const syncActiveTooltip = () => {
      if (!tooltip || tooltip.hidden || !stage) return;
      // P2-C: Escape로 명시 해제된 포커스 툴팁이 보류 중인 hide 타이머 도중 pan/resize로 부활하지 않도록 차단!
      if (tipFocusRegionKb && tipFocusDismissed && !tipHoverRegionKb) {
        dismissTooltipOnly();
        return;
      }
      const activeKb = tipHoverRegionKb || (!tipFocusDismissed ? tipFocusRegionKb : null) || tipShownKb;
      if (!activeKb) return;
      if (!state.regionsByCode[activeKb]) {
        hideTipImmediate();
        return;
      }
      const activePath = gRegions ? gRegions.querySelector(`path[data-kb="${activeKb}"]`) : null;
      if (activePath && activePath.getAttribute("tabindex") === "-1") {
        hideTipImmediate();
        return;
      }
      if (tipFocusRegionKb && !tipFocusDismissed && activeKb === tipFocusRegionKb && !tipHoverRegionKb) {
        showTipForRegion(tipFocusRegionKb, null, false);
        return;
      }
      const rect = stage.getBoundingClientRect();
      const maxTipW = Math.max(120, Math.min(260, rect.width - 12));
      const maxTipH = Math.max(80, rect.height - 12);
      tooltip.style.maxWidth = maxTipW.toFixed(0) + "px";
      tooltip.style.maxHeight = maxTipH.toFixed(0) + "px";
      const measuredW = tooltip.offsetWidth || 0;
      const measuredH = tooltip.offsetHeight || 0;
      const tipW = Math.min(maxTipW, measuredW > 0 ? measuredW : 235);
      const tipH = Math.min(maxTipH, measuredH > 0 ? measuredH : 118);
      const maxLx = Math.max(6, rect.width - tipW - 6);
      const maxLy = Math.max(6, rect.height - tipH - 6);
      const curL = parseFloat(tooltip.style.left);
      const curT = parseFloat(tooltip.style.top);
      if (Number.isFinite(curL) && Number.isFinite(curT)) {
        const nl = Math.max(6, Math.min(maxLx, curL));
        const nt = Math.max(6, Math.min(maxLy, curT));
        tooltip.style.left = nl.toFixed(2) + "px";
        tooltip.style.top = nt.toFixed(2) + "px";
      } else {
        showTipForRegion(activeKb, null, tipShownByHover);
      }
    };
    state.syncActiveTooltip = syncActiveTooltip;
    state.hideActiveTooltip = hideTipImmediate;
    state.syncActiveRingsVisibility = syncActiveRingsVisibility;
    addClean(() => {
      hideTipImmediate();
      state.syncActiveTooltip = null;
      state.hideActiveTooltip = null;
      state.syncActiveRingsVisibility = null;
    });
    const onStageMouseLeave = (ev) => {
      if (ev && ev.target && ev.target !== stage) return;
      tipHoverRegionKb = null;
      lastHoverClientPt = null;
      setRingD(ringHover, "");
      scheduleTipHide(35);
    };
    const onDocTipEsc = (ev) => {
      if (ev.key === "Escape" && tooltip && !tooltip.hidden) {
        dismissTooltipOnly();
      }
    };
    onManaged(stage, "mouseleave", onStageMouseLeave);
    onManaged(document, "keydown", onDocTipEsc);

    const regionPathCleanups = [];
    const landmarkCleanups = [];
    addClean(() => {
      while (regionPathCleanups.length) {
        try { regionPathCleanups.pop()(); } catch (_) {}
      }
      while (landmarkCleanups.length) {
        try { landmarkCleanups.pop()(); } catch (_) {}
      }
    });

    // 서울 25구 외곽 경계선: 경기 폴리곤 직후·서울 폴리곤 직전에 삽입 → 내부 구 경계는 서울 채움으로 자연히 가려지고 서울시 외곽 경계만 또렷하게 부각!
    const seoulUnionD = sortedRegions.filter((r) => r.sido === "서울").map((r) => polyToD(r.polys, proj)).join(" ");
    let seoulCasingInserted = false;

    sortedRegions.forEach((r) => {
      if (r.sido === "서울" && !seoulCasingInserted && seoulUnionD) {
        seoulOuterCasing = svgEl("path", { d: seoulUnionD, class: "re-seoul-outer-casing" });
        gRegions.appendChild(seoulOuterCasing);
        seoulCasingInserted = true;
      }
      const regData = state.regionsByCode[r.kb_code];
      // P1-A: 실제 SVG <path d> 문자열(소수점 2자리)과 100% 동일한 좌표로 regionSvgGeom 구성!
      const svgPolys = (r.polys || []).map((ring) =>
        ring.map((pt) => {
          const p_ = proj(pt[0], pt[1]);
          return [Number(p_[0].toFixed(2)), Number(p_[1].toFixed(2))];
        })
      );
      const svgBbox = polyBBox(svgPolys);
      const rawC = proj(r.centroid[0], r.centroid[1]);
      const anchor = findInteriorPoint(svgPolys, rawC[0], rawC[1]);
      const anchors = computeInteriorAnchors(svgPolys, svgBbox, anchor);
      state.regionSvgGeom[r.kb_code] = { polys: svgPolys, bbox: svgBbox, anchor, anchors };
      const dStr = svgPolysToD(svgPolys);
      const descId = `re-reg-desc-${r.kb_code}`;
      const p = svgEl("path", {
        d: dStr,
        class: "re-region-path",
        fill: colorForRegion(regData),
        "data-kb": r.kb_code,
        "data-sido": r.sido,
        tabindex: "0",
        role: "button",
        "aria-label": `${r.name} 상세 보기`,
        "aria-describedby": descId,
      });
      p.appendChild(svgEl("desc", { id: descId }, regionSummaryDesc(r, regData)));
      const onPathEnter = (ev) => {
        if (svg.getAttribute("data-panning") === "1") return;
        tipHoverRegionKb = r.kb_code;
        setRingD(ringHover, dStr);
        const pt = ev && Number.isFinite(ev.clientX) && Number.isFinite(ev.clientY) ? [ev.clientX, ev.clientY] : null;
        if (pt) lastHoverClientPt = pt;
        showTipForRegion(r.kb_code, pt, true);
      };
      const onPathMove = (ev) => {
        if (svg.getAttribute("data-panning") === "1") return;
        if (!ev || !Number.isFinite(ev.clientX) || !Number.isFinite(ev.clientY)) return;
        lastHoverClientPt = [ev.clientX, ev.clientY];
        if (!tooltip || tooltip.hidden || tipShownKb !== r.kb_code || !tipShownByHover) {
          tipHoverRegionKb = r.kb_code;
          setRingD(ringHover, dStr);
          showTipForRegion(r.kb_code, [ev.clientX, ev.clientY], true);
          return;
        }
        positionTipAtClient(ev.clientX, ev.clientY, 16);
      };
      const onPathLeave = () => {
        if (tipHoverRegionKb === r.kb_code) {
          tipHoverRegionKb = null;
          lastHoverClientPt = null;
          setRingD(ringHover, "");
        }
        scheduleTipHide(35);
      };
      const onPathFocus = () => {
        tipFocusRegionKb = r.kb_code;
        tipFocusDismissed = false;
        setFocusRings(dStr);
        showTipForRegion(r.kb_code, null, false);
      };
      const onPathBlur = () => {
        if (tipFocusRegionKb === r.kb_code) {
          tipFocusRegionKb = null;
          tipFocusDismissed = false;
          setFocusRings("");
        }
        // P2-02: 포커스 해제 시 마우스가 다른 지역 위에 머물고 있으면 해당 호버 지역 툴팁·ARIA·링 즉시 복원!
        if (tipHoverRegionKb) {
          const hp = gRegions ? gRegions.querySelector(`path[data-kb="${tipHoverRegionKb}"]`) : null;
          if (hp && hp.style.display !== "none") {
            setRingD(ringHover, hp.getAttribute("d") || "");
            showTipForRegion(tipHoverRegionKb, lastHoverClientPt, true);
            return;
          }
        }
        scheduleTipHide(35);
      };
      const onPathClick = (ev) => {
        if (svg.getAttribute("data-dragging") === "1") return;
        ev.stopPropagation();
        hideTipImmediate();
        openRegionDrawer(r.kb_code, null, null, p);
      };
      const onPathKeydown = (ev) => {
        if (ev.key === "Enter" || ev.key === " ") {
          ev.preventDefault();
          hideTipImmediate();
          openRegionDrawer(r.kb_code, null, null, p);
        } else if (ev.key === "Escape") {
          dismissTooltipOnly();
        }
      };
      regionPathCleanups.push(() => {
        p.removeEventListener("mouseenter", onPathEnter);
        p.removeEventListener("mousemove", onPathMove);
        p.removeEventListener("mouseleave", onPathLeave);
        p.removeEventListener("focus", onPathFocus);
        p.removeEventListener("blur", onPathBlur);
        p.removeEventListener("click", onPathClick);
        p.removeEventListener("keydown", onPathKeydown);
      });
      p.addEventListener("mouseenter", onPathEnter);
      p.addEventListener("mousemove", onPathMove);
      p.addEventListener("mouseleave", onPathLeave);
      p.addEventListener("focus", onPathFocus);
      p.addEventListener("blur", onPathBlur);
      p.addEventListener("click", onPathClick);
      p.addEventListener("keydown", onPathKeydown);
      gRegions.appendChild(p);

      // 규제지역 경계 오버레이 (ON 시 투기과열·조정대상 39+1곳 점선 강조)
      if (regData && (regData.reg_status === "regulated" || regData.reg_status === "partial")) {
        gRegulation.appendChild(
          svgEl("path", {
            d: dStr,
            class: "re-reg-outline" + (regData.reg_status === "partial" ? " re-reg-outline--partial" : ""),
            "data-sido": r.sido,
          })
        );
      }

      const lg = svgEl("g", {
        "data-kb": r.kb_code,
        "data-sido": r.sido,
        "data-mx": anchor[0].toFixed(1),
        "data-my": anchor[1].toFixed(1),
      });
      lg.appendChild(svgEl("text", { x: "0", y: "0", class: "re-label-region" }, r.short));
      lg.appendChild(svgEl("text", { x: "0", y: "0", dy: "14.5", class: "re-label-val" }, labelValueText(regData)));
      gLabels.appendChild(lg);
    });

    // 2패스 무이음 수계(한강·7개 지천): 지천→본류 순서로 모든 흰 둑 케이싱 먼저 → 모든 푸른 수면 위에 그려 합류점 끊김 0!
    const rawRivers = snap.rivers || [];
    const sortedMainRivers = rawRivers.slice().sort((a, b) => (a.kind === "main" ? 1 : 0) - (b.kind === "main" ? 1 : 0));
    sortedMainRivers.forEach((rv) => {
      const d = smoothLineToD(rv.coords, proj);
      const kind = rv.kind || "tributary";
      gRiverHalos.appendChild(svgEl("path", { d, class: "re-river-halo", "data-river-kind": kind }));
      gRiverCores.appendChild(svgEl("path", { d, class: "re-river-core", "data-river-kind": kind }));
    });
    gRiverLabels.appendChild(svgEl("text", { x: "0", y: "3", class: "re-river-name" }, "한 강"));
    gRivers.appendChild(gRiverHalos);
    gRivers.appendChild(gRiverCores);

    // 2패스 무이음 고속도로(노선은 권역 클리핑, P2-02: 고속도로 라벨은 클립 밖 gViewport에 독립 배치!)
    hwList.forEach((hw) => {
      const hwCoords = hw.coords;
      const d = smoothLineToD(hwCoords, proj);
      gHwCasings.appendChild(svgEl("path", { d, class: "re-hw-casing", "data-hw-id": hw.id, "stroke-width": "4.2" }));
      gHwCores.appendChild(svgEl("path", { d, class: "re-hw-line", "data-hw-id": hw.id, stroke: hw.color, "stroke-width": "2.0" }));
      const mid = hwCoords[Math.floor(hwCoords.length / 2)];
      if (mid) {
        const pt = proj(mid[0], mid[1]);
        const hSido = detectPointSido(mid[0], mid[1]);
        gHwLabels.appendChild(
          svgEl("text", {
            x: "0",
            y: "0",
            "data-hx": pt[0].toFixed(1),
            "data-hy": pt[1].toFixed(1),
            "data-hw-id": hw.id,
            "data-sido": hSido,
            class: "re-hw-label",
          }, hw.short)
        );
      }
    });
    gHighways.appendChild(gHwCasings);
    gHighways.appendChild(gHwCores);

    const MAJOR_STATIONS = new Set([
      "강남", "잠실", "여의도", "광화문", "서울역", "용산", "홍대입구", "왕십리", "신도림", "고속터미널",
      "삼성", "판교", "정자", "광교중앙", "동탄", "수원", "창동", "노원", "연신내", "킨텍스", "운정중앙",
      "미사", "구리", "다산", "별내", "철산", "부천시청", "정부과천청사", "인덕원", "평촌", "마곡나루", "김포공항",
    ]);
    // 2패스 무이음 지하철·GTX (케이싱·노선은 활성 권역 클리핑 + 역 점·라벨은 활성 시·도 엄격 필터링!)
    subList.forEach((line) => {
      const sts = line.stations;
      const coords = sts.map((s) => [s[1], s[2]]);
      const d = lineToD(coords, proj);
      gSubCasings.appendChild(svgEl("path", { d, class: "re-sub-casing", "data-line-id": line.id, "stroke-width": "4.6" }));
      gSubCores.appendChild(svgEl("path", { d, class: "re-sub-line", "data-line-id": line.id, stroke: line.color, "stroke-width": "2.4" }));
      const mg = svgEl("g", { "data-line-id": line.id });
      sts.forEach((st) => {
        const pt = proj(st[1], st[2]);
        const stSido = detectPointSido(st[1], st[2]);
        const dot = svgEl("circle", { cx: pt[0].toFixed(1), cy: pt[1].toFixed(1), r: "2.8", class: "re-station-dot", stroke: line.color, "data-sido": stSido, "data-station": st[0] });
        const disp = String(st[0]).endsWith("역") ? st[0] : `${st[0]}역`;
        dot.appendChild(svgEl("title", null, `${line.name} ${disp}`));
        mg.appendChild(dot);
        mg.appendChild(
          svgEl("text", {
            x: "7",
            y: "4",
            "data-sx": pt[0].toFixed(1),
            "data-sy": pt[1].toFixed(1),
            "data-sido": stSido,
            class: "re-station-label",
            "data-major": MAJOR_STATIONS.has(st[0]) ? "1" : "0",
          }, st[0])
        );
      });
      gSubMarks.appendChild(mg);
    });
    gSubTrackClip.appendChild(gSubCasings);
    gSubTrackClip.appendChild(gSubCores);
    gSubway.appendChild(gSubTrackClip);
    gSubway.appendChild(gSubMarks);

    const rawBridges = snap.bridges || [];
    rawBridges.forEach((br) => {
      if (!br || !br.name || !Number.isFinite(Number(br.lon)) || !Number.isFinite(Number(br.lat))) return;
      const pt = proj(br.lon, br.lat);
      const brSido = detectPointSido(br.lon, br.lat);
      const bg = svgEl("g", {
        "data-tier": String(br.tier || 2),
        "data-sido": brSido,
        "data-bx": pt[0].toFixed(2),
        "data-by": pt[1].toFixed(2),
      });
      bg.appendChild(svgEl("circle", { cx: "0", cy: "0", r: "2.8", fill: "#1D4ED8", stroke: "#FFFDF9", "stroke-width": "1.5" }));
      bg.appendChild(svgEl("text", { x: "0", y: "-8", class: "re-bridge-tag" }, br.name));
      gBridges.appendChild(bg);
    });

    const rawLandmarks = snap.landmarks || [];
    rawLandmarks.forEach((lm) => {
      const pt = proj(lm.lon, lm.lat);
      const lmSido = String(lm.kb || "").startsWith("11") ? "서울" : "경기";
      const lg = svgEl("g", {
        class: "re-lm-group",
        "data-kind": lm.kind,
        "data-sido": lmSido,
        "data-x": pt[0].toFixed(1),
        "data-y": pt[1].toFixed(1),
        tabindex: "0",
        role: "button",
        "aria-label": `${lm.name} 지역 보기`,
      });
      const col = lm.kind === "job" ? "#B45309" : "#0F766E";
      lg.appendChild(svgEl("circle", { r: "7.2", fill: col, stroke: "#FFFDF9", "stroke-width": "2" }));
      lg.appendChild(svgEl("text", { y: "4.4", "text-anchor": "middle", fill: "#fff", "font-size": "12", "font-weight": "700", transform: "scale(0.84)" }, lm.kind === "job" ? "업" : "★"));
      lg.appendChild(svgEl("text", { y: "-13", class: "re-lm-label" }, lm.name));
      lg.appendChild(svgEl("title", null, `${lm.name} — ${lm.desc}`));
      const onPickLm = (ev) => {
        if (ev && ev.stopPropagation) ev.stopPropagation();
        if (lm.kb) openRegionDrawer(lm.kb, null, null, lg);
      };
      const onLmKeydown = (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); onPickLm(ev); } };
      landmarkCleanups.push(() => {
        lg.removeEventListener("click", onPickLm);
        lg.removeEventListener("keydown", onLmKeydown);
      });
      lg.addEventListener("click", onPickLm);
      lg.addEventListener("keydown", onLmKeydown);
      gLandmarks.appendChild(lg);
    });

    gViewport.appendChild(gWash);
    gViewport.appendChild(gRegions);
    gViewport.appendChild(gRegulation);
    gViewport.appendChild(gRivers);
    gViewport.appendChild(gHighways);
    gViewport.appendChild(gHwLabels);
    gViewport.appendChild(gSubway);
    // P1-06 + P2-B: 선택·호버 링은 수계·교통 위, 전용 키보드 포커스 링(gFocusRings)은 대교·랜드마크·라벨 포함 모든 오버레이 최상단에 배치해 360° 가림 0.0% 보장!
    gViewport.appendChild(gActiveRings);
    gViewport.appendChild(gBridges);
    gViewport.appendChild(gLandmarks);
    gViewport.appendChild(gLabels);
    gViewport.appendChild(gRiverLabels);
    gViewport.appendChild(gFocusRings);
    svg.appendChild(gViewport);

    const errBox = document.getElementById("re-map-load-error");
    if (errBox) errBox.remove();
    rebuildRegulationLayer();
    rebuildLandClip();
    fitBounds([126.68, 37.24, 127.32, 37.76], 0.92);
    repaintChoropleth();

    // P1-01 + P2-06: 단일 마운트 수명주기 + 핀치 종료 후 남은 손가락 연속 패닝 + 타이머·ResizeObserver 정리!
    const activePtrs = new Map();
    let dragging = false, activePointerId = null, moved = false, startPt = [0, 0], stx = 0, sty = 0;
    let pinchStartDist = 0, pinchStartK = 1, pinchMid = [0, 0], pinchStartTx = 0, pinchStartTy = 0;
    let dragResetTimer = null;
    let wheelHintTimer = null;
    const wheelHintEl = document.getElementById("re-map-wheel-hint");

    const onSvgPointerDown = (ev) => {
      if (ev.button !== 0 && ev.pointerType === "mouse") return;
      if (dragResetTimer) {
        clearTimeout(dragResetTimer);
        dragResetTimer = null;
      }
      activePtrs.set(ev.pointerId, { x: ev.clientX, y: ev.clientY });
      if (activePtrs.size === 2) {
        const pts = Array.from(activePtrs.values());
        pinchStartDist = Math.max(10, Math.hypot(pts[1].x - pts[0].x, pts[1].y - pts[0].y));
        pinchStartK = state.k;
        pinchStartTx = state.tx;
        pinchStartTy = state.ty;
        pinchMid = svgPointFromClient(svg, (pts[0].x + pts[1].x) / 2, (pts[0].y + pts[1].y) / 2);
        dragging = false;
        activePointerId = null;
        moved = true;
        svg.setAttribute("data-dragging", "1");
        return;
      }
      if (activePointerId !== null) return;
      activePointerId = ev.pointerId;
      dragging = true;
      moved = false;
      startPt = svgPointFromClient(svg, ev.clientX, ev.clientY);
      stx = state.tx;
      sty = state.ty;
      svg.setAttribute("data-dragging", "0");
      svg.setAttribute("data-panning", "0");
    };
    const onWinPointerMove = (ev) => {
      if (activePtrs.has(ev.pointerId)) {
        activePtrs.set(ev.pointerId, { x: ev.clientX, y: ev.clientY });
      }
      if (activePtrs.size === 2 && pinchStartDist > 0) {
        const pts = Array.from(activePtrs.values());
        const dist = Math.max(10, Math.hypot(pts[1].x - pts[0].x, pts[1].y - pts[0].y));
        const curMid = svgPointFromClient(svg, (pts[0].x + pts[1].x) / 2, (pts[0].y + pts[1].y) / 2);
        const nk = Math.max(0.75, Math.min(9.5, pinchStartK * (dist / pinchStartDist)));
        state.tx = curMid[0] - ((pinchMid[0] - pinchStartTx) / pinchStartK) * nk;
        state.ty = curMid[1] - ((pinchMid[1] - pinchStartTy) / pinchStartK) * nk;
        state.k = nk;
        applyTransform();
        return;
      }
      if (!dragging || ev.pointerId !== activePointerId) return;
      const curPt = svgPointFromClient(svg, ev.clientX, ev.clientY);
      const dx = curPt[0] - startPt[0];
      const dy = curPt[1] - startPt[1];
      if (Math.hypot(dx, dy) > 3.5) {
        moved = true;
        svg.setAttribute("data-dragging", "1");
        svg.setAttribute("data-panning", "1");
        if (tipShownByHover) hideTipImmediate();
      }
      state.tx = stx + dx;
      state.ty = sty + dy;
      applyTransform();
    };
    const onWinPointerEnd = (ev) => {
      const wasPinch = pinchStartDist > 0;
      if (ev && ev.pointerId != null) activePtrs.delete(ev.pointerId);
      if (activePtrs.size < 2) pinchStartDist = 0;
      // P2-06: 핀치 중 한 손가락만 떼면 남은 손가락 기준으로 즉시 연속 패닝!
      if (wasPinch && activePtrs.size === 1) {
        const rem = Array.from(activePtrs.entries())[0];
        activePointerId = rem[0];
        dragging = true;
        moved = true;
        startPt = svgPointFromClient(svg, rem[1].x, rem[1].y);
        stx = state.tx;
        sty = state.ty;
        return;
      }
      if (activePointerId === null) {
        if (moved && activePtrs.size === 0) {
          if (dragResetTimer) clearTimeout(dragResetTimer);
          dragResetTimer = setTimeout(() => { svg.setAttribute("data-dragging", "0"); dragResetTimer = null; }, 40);
        }
        return;
      }
      if (ev && ev.pointerId != null && ev.pointerId !== activePointerId) return;
      activePointerId = null;
      dragging = false;
      svg.setAttribute("data-panning", "0");
      if (moved) {
        if (dragResetTimer) clearTimeout(dragResetTimer);
        dragResetTimer = setTimeout(() => { svg.setAttribute("data-dragging", "0"); dragResetTimer = null; }, 40);
      }
    };
    const onSvgDblClick = (ev) => {
      if (ev.target && ev.target.closest && (ev.target.closest(".re-region-path") || ev.target.closest(".re-lm-group"))) return;
      const [mx, my] = svgPointFromClient(svg, ev.clientX, ev.clientY);
      const nk = Math.max(0.75, Math.min(9.5, state.k * 1.45));
      state.tx = mx - ((mx - state.tx) / state.k) * nk;
      state.ty = my - ((my - state.ty) / state.k) * nk;
      state.k = nk;
      applyTransform();
    };
    const onSvgWheel = (ev) => {
      if (!ev.ctrlKey && !ev.metaKey) {
        if (wheelHintEl) {
          wheelHintEl.hidden = false;
          wheelHintEl.classList.add("is-show");
          if (wheelHintTimer) clearTimeout(wheelHintTimer);
          wheelHintTimer = setTimeout(() => {
            wheelHintEl.classList.remove("is-show");
            wheelHintEl.hidden = true;
            wheelHintTimer = null;
          }, 1600);
        }
        return;
      }
      ev.preventDefault();
      const [mx, my] = svgPointFromClient(svg, ev.clientX, ev.clientY);
      const factor = ev.deltaY < 0 ? 1.18 : 1 / 1.18;
      const nk = Math.max(0.75, Math.min(9.5, state.k * factor));
      state.tx = mx - ((mx - state.tx) / state.k) * nk;
      state.ty = my - ((my - state.ty) / state.k) * nk;
      state.k = nk;
      applyTransform();
    };

    // P1-09 + P2-04 + P1-D + P2 (Round 10): stage 키보드 조작 리스너를 renderMap/mapCleanup 수명주기에 완전 결합!
    const onStageKeydown = (ev) => {
      if (ev.ctrlKey || ev.metaKey || ev.altKey) return;
      const t = ev.target;
      const onCanvas = !t || t === stage || t === svg || (svg && typeof svg.contains === "function" && svg.contains(t));
      if (!onCanvas) return;
      if (ev.key === "+" || ev.key === "=") { ev.preventDefault(); zoomBy(1.28); }
      else if (ev.key === "-" || ev.key === "_") { ev.preventDefault(); zoomBy(1 / 1.28); }
      else if (ev.key === "0") { ev.preventDefault(); resetMapView(); }
      else if (ev.key === "ArrowLeft") { ev.preventDefault(); panMap(42, 0); }
      else if (ev.key === "ArrowRight") { ev.preventDefault(); panMap(-42, 0); }
      else if (ev.key === "ArrowUp") { ev.preventDefault(); panMap(0, 42); }
      else if (ev.key === "ArrowDown") { ev.preventDefault(); panMap(0, -42); }
    };
    addClean(() => {
      if (dragResetTimer) { clearTimeout(dragResetTimer); dragResetTimer = null; }
      if (wheelHintTimer) { clearTimeout(wheelHintTimer); wheelHintTimer = null; }
      if (wheelHintEl) {
        wheelHintEl.classList.remove("is-show");
        wheelHintEl.hidden = true;
      }
      svg.setAttribute("data-dragging", "0");
      svg.setAttribute("data-panning", "0");
    });

    onManaged(stage, "keydown", onStageKeydown);
    onManaged(svg, "pointerdown", onSvgPointerDown);
    onManaged(window, "pointermove", onWinPointerMove);
    onManaged(window, "pointerup", onWinPointerEnd);
    onManaged(window, "pointercancel", onWinPointerEnd);
    onManaged(svg, "dblclick", onSvgDblClick);
    onManaged(svg, "wheel", onSvgWheel, { passive: false });

    if (stage && typeof ResizeObserver === "function") {
      const mapRo = new ResizeObserver(() => updateProgressiveDetails());
      addClean(() => mapRo.disconnect());
      mapRo.observe(stage);
    }

    // P2 (Round 11): 테마·글꼴·리사이즈 window/matchMedia/MutationObserver도 즉시 관리형 cleanup에 결합!
    const onWinThemeChange = () => repaintChoropleth();
    const onWinFontChange = () => updateProgressiveDetails();
    const onWinResize = () => updateProgressiveDetails();
    const onMqDarkChange = () => repaintChoropleth();
    if (typeof MutationObserver === "function" && document && document.documentElement) {
      const attrObs = new MutationObserver((muts) => {
        const themeChg = muts.some((m) => m.attributeName === "data-theme");
        const fontChg = muts.some((m) => m.attributeName === "data-font");
        if (themeChg) repaintChoropleth();
        else if (fontChg) updateProgressiveDetails();
      });
      addClean(() => attrObs.disconnect());
      attrObs.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme", "data-font"] });
    }
    onManaged(window, "krx:themechange", onWinThemeChange);
    onManaged(window, "krx:fontchange", onWinFontChange);
    onManaged(window, "resize", onWinResize);
    // R30-04: 지도 마운트 성공 시 전역 동기화 리스너 소유권을 onManaged로 이관 → mapCleanup 시 0건 정리 보장!
    teardownWatchlistSyncListeners();
    onManaged(window, "re:watchlistchange", syncOpenDrawerStarUi);
    onManaged(window, "storage", handleReStorageSync);
    const mqDark = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
    if (mqDark && typeof mqDark.addEventListener === "function") {
      onManaged(mqDark, "change", onMqDarkChange);
    }
    // R16-P2-04 + R17-P2-05: 렌더 직후 67개 가시 경로 + 원본 state.geo와 렌더 스냅샷 지문 일치 재확인(0회 강제변환)!
    const postRawFp = computeGeoFingerprint(state.geo);
    if (!hasAll67DrawablePaths() || !postRawFp || postRawFp !== snapFp) {
      throw new Error("POST_RENDER_GEO_INVALID");
    }
    return true;
    } catch (renderErr) {
      state.activeHighwaysInitialized = prevHwInit;
      state.activeHighways = prevHwSet;
      state.activeLines = prevSubSet;
      teardownMountedMap(false);
      throw renderErr;
    }
  }

  function renderTransportControlBars() {
    const geoSrc = activeGeoForRead();
    if (!geoSrc) return;
    // R7-P2-02 + R8-P1-02 + R8-P2-01 + R9-P2-04: 교통 칩 바 구축 중 예외 시 부분 바 정리·전파 + 빈 레이어 전체 토글 무효화!
    const hwBar = document.getElementById("re-highway-bar");
    const subBar = document.getElementById("re-subway-bar");
    try {
      const hwArr = geoSrc.highways === undefined ? [] : copyStrictArray(geoSrc.highways);
      const subArr = geoSrc.subway_lines === undefined ? [] : copyStrictArray(geoSrc.subway_lines);
      if (hwBar) {
        hwBar.innerHTML =
          '<span class="muted" style="font-size:11.5px;font-weight:680;margin-right:4px;">고속도로 선택:</span>' +
          '<button type="button" class="re-line-chip active" data-hw-all="1" aria-disabled="true">전체 끄기</button>' +
          hwArr
            .map((h) => {
              const act = state.activeHighways.has(h.id);
              return `<button type="button" class="re-line-chip${act ? " active" : ""}" data-hw-chip="${esc(h.id)}"><span class="re-line-swatch" style="background:${esc(h.color)}"></span>${esc(h.short)}</button>`;
            })
            .join("");
        hwBar.querySelectorAll("[data-hw-chip]").forEach((btn) => {
          btn.addEventListener("click", () => {
            if (!state.geo || !gRegions) return;
            const hid = btn.getAttribute("data-hw-chip");
            if (state.activeHighways.has(hid)) state.activeHighways.delete(hid);
            else state.activeHighways.add(hid);
            syncHighwayButtonsUi();
            updateProgressiveDetails();
          });
        });
        const allHwBtn = hwBar.querySelector("[data-hw-all]");
        if (allHwBtn) {
          allHwBtn.addEventListener("click", () => {
            const gNow = activeGeoForRead();
            if (!gNow || !gRegions) return;
            const allIds = (gNow.highways === undefined ? [] : copyStrictArray(gNow.highways)).map((h) => h.id);
            if (!allIds.length) return;
            const allActive = allIds.every((id) => state.activeHighways.has(id));
            state.activeHighways = new Set(allActive ? [] : allIds);
            syncHighwayButtonsUi();
            updateProgressiveDetails();
          });
        }
        syncHighwayButtonsUi();
      }

      if (subBar) {
        subBar.innerHTML =
          '<span class="muted" style="font-size:11.5px;font-weight:680;margin-right:4px;">지하철·GTX 선택:</span>' +
          '<button type="button" class="re-line-chip active" data-sub-all="1" aria-disabled="true">전체 켜기</button>' +
          subArr
            .map((l) => {
              const act = state.activeLines.has(l.id);
              return `<button type="button" class="re-line-chip${act ? " active" : ""}" data-sub-line="${esc(l.id)}"><span class="re-line-swatch" style="background:${esc(l.color)}"></span>${esc(l.name)}</button>`;
            })
            .join("");
        subBar.querySelectorAll("[data-sub-line]").forEach((btn) => {
          btn.addEventListener("click", () => {
            if (!state.geo || !gRegions) return;
            const lid = btn.getAttribute("data-sub-line");
            if (state.activeLines.has(lid)) state.activeLines.delete(lid);
            else state.activeLines.add(lid);
            syncSubwayButtonsUi();
            updateProgressiveDetails();
          });
        });
        const allBtn = subBar.querySelector("[data-sub-all]");
        if (allBtn) {
          allBtn.addEventListener("click", () => {
            const gNow = activeGeoForRead();
            if (!gNow || !gRegions) return;
            const allIds = (gNow.subway_lines === undefined ? [] : copyStrictArray(gNow.subway_lines)).map((l) => l.id);
            if (!allIds.length) return;
            const allActive = allIds.every((id) => state.activeLines.has(id));
            state.activeLines = new Set(allActive ? [] : allIds);
            syncSubwayButtonsUi();
            updateProgressiveDetails();
          });
        }
        syncSubwayButtonsUi();
      }
    } catch (barErr) {
      if (hwBar) hwBar.innerHTML = "";
      if (subBar) subBar.innerHTML = "";
      throw barErr;
    }
  }

  function wireSearchBox() {
    if (state.searchWired) return;
    // R9-P2-01 + R9-P2-05: 지도 초기 마운트 실패 시에도 검색창은 독립 동작하며, 역 선택 시 최신 geo 노선 ID를 실시간 해석!
    const searchInput = document.getElementById("re-map-search");
    const searchResults = document.getElementById("re-map-search-results");
    const searchClear = document.getElementById("re-map-search-clear");
    const searchWrap = (searchInput && typeof searchInput.closest === "function" && searchInput.closest(".re-map-search-wrap")) || (searchInput && searchInput.parentNode) || null;
    if (!searchInput || !searchResults) return;
    const searchCleanups = [];
    const onSearch = (target, type, fn, opts) => {
      if (!target || typeof target.addEventListener !== "function") return;
      searchCleanups.push(() => {
        try { target.removeEventListener(type, fn, opts); } catch (_) {}
      });
      target.addEventListener(type, fn, opts);
    };
    try {
      const norm = (s) => (typeof s === "string" || typeof s === "number" ? String(s) : "").toLowerCase().replace(/\s+/g, "");
      let currentHits = [];
      let activeIdx = -1;

      const closeResults = (clearHits) => {
        searchResults.hidden = true;
        searchInput.setAttribute("aria-expanded", "false");
        searchInput.removeAttribute("aria-activedescendant");
        activeIdx = -1;
        if (clearHits) {
          currentHits = [];
          searchResults.innerHTML = "";
        }
      };

      const syncClearBtn = () => {
        if (searchClear) searchClear.hidden = !searchInput.value.trim();
      };

      const selectHit = (h) => {
        if (!h) return;
        closeResults(true);
        searchInput.value = h.label;
        syncClearBtn();
        if (h.kb && typeof h.kb === "string" && /^(11|41)\d{8}$/.test(h.kb)) {
          state.selectedStationName = null;
          const gr = state.geo && Array.isArray(state.geo.regions) ? state.geo.regions.find((x) => x.kb_code === h.kb) : null;
          if (gr && gRegions && state.proj) {
            if (gr.sido === "서울" && !state.layers.seoul) { state.layers.seoul = true; rebuildLandClip(); syncScopeButtonsUi(); }
            if (gr.sido !== "서울" && !state.layers.gg) { state.layers.gg = true; rebuildLandClip(); syncScopeButtonsUi(); }
            fitBounds(gr.bbox, 0.48);
          }
          openRegionDrawer(h.kb, h.dong, h.complex, searchInput);
        } else if (h.lon && h.lat) {
          if (!state.geo || !gRegions || !state.proj) return;
          const rawSt = h.rawName || String(h.label || "").replace(/역$/, "");
          state.selectedStationName = rawSt;
          state.layers.subway = true;
          const curLines = Array.isArray(state.geo.subway_lines) ? state.geo.subway_lines : [];
          const validSubIds = new Set(curLines.map((l) => l.id));
          const liveLids = curLines
            .filter((l) => Array.isArray(l.stations) && l.stations.some((st) => String(st[0] || "") === rawSt))
            .map((l) => l.id);
          const fallbackLids = (Array.isArray(h.lineIds) && h.lineIds.length ? h.lineIds : (h.lineId ? [h.lineId] : [])).filter((id) => validSubIds.has(id));
          const targetLids = liveLids.length ? liveLids : fallbackLids;
          targetLids.forEach((id) => state.activeLines.add(id));
          const subBtn = document.querySelector('[data-re-layer="subway"]');
          if (subBtn) { subBtn.classList.add("active"); subBtn.setAttribute("aria-pressed", "true"); }
          const sb = document.getElementById("re-subway-bar");
          if (sb) sb.hidden = false;
          syncSubwayButtonsUi();
          const ptSido = detectPointSido(h.lon, h.lat);
          if (ptSido === "서울" && !state.layers.seoul) { state.layers.seoul = true; rebuildLandClip(); syncScopeButtonsUi(); }
          if (ptSido !== "서울" && !state.layers.gg) { state.layers.gg = true; rebuildLandClip(); syncScopeButtonsUi(); }
          fitBounds([h.lon - 0.04, h.lat - 0.03, h.lon + 0.04, h.lat + 0.03], 0.85);
          announceMap(`${h.label} 위치로 이동했습니다.`);
        }
      };

      const setActiveHit = (idx) => {
        const items = searchResults.querySelectorAll('[role="option"]');
        if (!items.length) {
          activeIdx = -1;
          searchInput.removeAttribute("aria-activedescendant");
          return;
        }
        activeIdx = ((idx % items.length) + items.length) % items.length;
        items.forEach((el, i) => {
          const on = i === activeIdx;
          el.classList.toggle("is-active", on);
          el.setAttribute("aria-selected", on ? "true" : "false");
          if (on) {
            searchInput.setAttribute("aria-activedescendant", el.id);
            if (typeof el.scrollIntoView === "function") el.scrollIntoView({ block: "nearest" });
          }
        });
      };

      const rankEntry = (e, q) => {
        if (!e || typeof e !== "object" || Array.isArray(e) || typeof e.label !== "string") return null;
        const nLabel = norm(e.label);
        const nAliases = Array.isArray(e.aliases) ? e.aliases.filter((a) => typeof a === "string").map(norm) : [];
        const nDong = !e.complex && typeof e.dong === "string" ? norm(e.dong) : "";
        const nSub = typeof e.sub === "string" ? norm(e.sub) : "";
        let tier = 99;
        if (nLabel === q) tier = 0;
        else if (nAliases.includes(q) || (nDong && nDong === q)) tier = 1;
        else if (nLabel.startsWith(q)) tier = 2;
        else if (nAliases.some((a) => a.startsWith(q)) || (nDong && nDong.startsWith(q))) tier = 3;
        else if (nLabel.includes(q)) tier = 4;
        else if (nAliases.some((a) => a.includes(q)) || (nDong && nDong.includes(q))) tier = 5;
        else if (nSub.includes(q)) tier = 6;
        if (tier === 99) return null;
        const kindRank = e.kb && !e.dong && !e.complex ? 0 : (e.lon && e.lat ? 1 : (e.dong && !e.complex ? 2 : 3));
        return { e, tier, kindRank, len: nLabel.length };
      };

      const hitStableKey = (h) => {
        if (!h) return "";
        return h.kb ? `kb:${h.kb}|${h.dong || ""}|${h.complex || ""}` : `st:${h.rawName || h.label || ""}`;
      };

      const renderHits = (preserveActive) => {
        syncClearBtn();
        const prevKey = preserveActive && activeIdx >= 0 && currentHits[activeIdx] ? hitStableKey(currentHits[activeIdx]) : "";
        searchInput.removeAttribute("aria-activedescendant");
        activeIdx = -1;
        const q = norm(searchInput.value);
        if (!q) {
          closeResults(true);
          return;
        }
        const entries = buildSearchEntries();
        const scored = [];
        for (let i = 0; i < entries.length; i++) {
          const r = rankEntry(entries[i], q);
          if (r) {
            r.origIdx = i;
            scored.push(r);
          }
        }
        scored.sort((a, b) => (a.tier - b.tier) || (a.len - b.len) || (a.kindRank - b.kindRank) || (a.origIdx - b.origIdx));
        const rankedAll = scored.map((x) => x.e);
        let topHits = rankedAll.slice(0, 14);
        let preservedIdx = -1;
        if (prevKey) {
          const fullIdx = rankedAll.findIndex((h) => hitStableKey(h) === prevKey);
          if (fullIdx >= 0) {
            if (fullIdx < topHits.length) {
              preservedIdx = fullIdx;
            } else {
              // R11-P2-01: 신규 결과 유입으로 기존 강조 항목이 14건 컷오프 밖으로 밀려도 표시 목록에 유지해 선택 유실·오진입 차단!
              topHits = topHits.slice(0, 13).concat([rankedAll[fullIdx]]);
              preservedIdx = topHits.length - 1;
            }
          }
        }
        currentHits = topHits;
        searchInput.setAttribute("aria-expanded", "true");
        if (!currentHits.length) {
          searchResults.innerHTML = '<div class="muted" style="padding:10px;font-size:12px;">일치하는 구·동·대표 단지·역이 없습니다.</div>';
          searchResults.hidden = false;
          return;
        }
        searchResults.innerHTML = currentHits
          .map(
            (h, i) =>
              `<button type="button" tabindex="-1" id="re-sr-opt-${i}" role="option" aria-selected="false" class="re-search-item" data-hit="${i}"><span><strong>${esc(h.label)}</strong> <span class="muted">${esc(h.sub)}</span></span><span class="re-search-kind">${esc(h.kind)}</span></button>`
          )
          .join("");
        searchResults.hidden = false;
        searchResults.querySelectorAll("[data-hit]").forEach((btn) => {
          const hitItem = currentHits[Number(btn.getAttribute("data-hit"))];
          btn.addEventListener("mousedown", (ev) => ev.preventDefault());
          btn.addEventListener("click", () => selectHit(hitItem));
        });
        if (preservedIdx >= 0) {
          setActiveHit(preservedIdx);
        }
      };

      state.refreshOpenSearchHits = () => {
        if (!searchResults.hidden && searchInput.value.trim()) renderHits(true);
      };

      onSearch(searchInput, "input", () => renderHits(false));
      onSearch(searchInput, "keydown", (ev) => {
        // P1-07: 한글 등 IME 조합 중에는 Enter·방향키·Escape가 검색 동작을 가로채지 않도록 방어!
        if (ev.isComposing || ev.keyCode === 229) return;
        if (ev.key === "ArrowDown") {
          if (!searchInput.value.trim()) return;
          if (searchResults.hidden) renderHits(false);
          if (currentHits.length) {
            ev.preventDefault();
            setActiveHit(activeIdx < 0 ? 0 : activeIdx + 1);
          }
        } else if (ev.key === "ArrowUp") {
          if (!searchResults.hidden && currentHits.length) {
            ev.preventDefault();
            setActiveHit(activeIdx <= 0 ? currentHits.length - 1 : activeIdx - 1);
          }
        } else if (ev.key === "Enter") {
          if (!searchResults.hidden && currentHits.length) {
            ev.preventDefault();
            selectHit(currentHits[activeIdx >= 0 ? activeIdx : 0]);
          }
        } else if (ev.key === "Escape") {
          if (!searchResults.hidden) {
            ev.preventDefault();
            closeResults(true);
          } else if (searchInput.value) {
            ev.preventDefault();
            searchInput.value = "";
            closeResults(true);
            syncClearBtn();
          }
        }
      });

      if (searchWrap) {
        onSearch(searchWrap, "keydown", (ev) => {
          if (ev.isComposing || ev.keyCode === 229) return;
          if (ev.key === "Escape" && ev.target !== searchInput && !searchResults.hidden) {
            ev.preventDefault();
            closeResults(true);
            searchInput.focus();
          }
        });
        onSearch(searchWrap, "focusout", (ev) => {
          if (!ev.relatedTarget || !searchWrap.contains(ev.relatedTarget)) {
            closeResults(false);
          }
        });
      }

      if (searchClear) {
        onSearch(searchClear, "click", () => {
          searchInput.value = "";
          closeResults(true);
          syncClearBtn();
          searchInput.focus();
        });
      }

      onSearch(document, "click", (ev) => {
        if (!searchResults.contains(ev.target) && ev.target !== searchInput && ev.target !== searchClear) {
          closeResults(false);
        }
      });
      state.searchWired = true;
    } catch (searchErr) {
      while (searchCleanups.length) {
        try { searchCleanups.pop()(); } catch (_) {}
      }
      state.refreshOpenSearchHits = null;
      throw searchErr;
    }
  }

  function wireControls() {
    const ctrlCleanups = [];
    const onCtrl = (target, type, fn, opts) => {
      if (!target || typeof target.addEventListener !== "function") return;
      ctrlCleanups.push(() => {
        try { target.removeEventListener(type, fn, opts); } catch (_) {}
      });
      target.addEventListener(type, fn, opts);
    };
    try {
    document.querySelectorAll("[data-re-mode]").forEach((btn) => {
      onCtrl(btn, "click", () => {
        if (!state.geo || !gRegions) return;
        state.colorMode = btn.getAttribute("data-re-mode") || "wow";
        document.querySelectorAll("[data-re-mode]").forEach((b) => {
          const act = b === btn;
          b.classList.toggle("active", act);
          b.setAttribute("aria-pressed", act ? "true" : "false");
        });
        repaintChoropleth();
      });
    });

    // 서울·경기 영역 분리 스코프 전환 (nihonchizu 도쿄23구 분리 감성 + 프리셋 버튼 자동 동기화!)
    document.querySelectorAll("[data-re-scope]").forEach((btn) => {
      onCtrl(btn, "click", () => {
        if (!state.geo || !gRegions) return;
        const presets = getMapPresets();
        const sc = btn.getAttribute("data-re-scope") || "both";
        state.layers.seoul = sc === "both" || sc === "seoul";
        state.layers.gg = sc === "both" || sc === "gg";
        rebuildLandClip();
        syncScopeButtonsUi();
        if (sc === "seoul") { setPresetActive("seoul"); fitBounds(presets.seoul, 0.92); }
        else if (sc === "gg") { setPresetActive("all"); fitBounds(presets.all, 0.92); }
        else { setPresetActive("capital"); fitBounds(presets.capital, 0.92); }
      });
    });

    // 우측 플로팅 레이어 개별 ON/OFF (서울/경기/한강/대교/고속도로/지하철/랜드마크/규제지역)
    document.querySelectorAll("[data-re-layer]").forEach((btn) => {
      onCtrl(btn, "click", () => {
        if (!state.geo || !gRegions) return;
        const key = btn.getAttribute("data-re-layer");
        if (!key || !(key in state.layers)) return;
        // 서울·경기 둘 다 끄면 빈 지도가 되므로 최소 1개 유지 (반대편 자동 ON)
        if ((key === "seoul" || key === "gg") && state.layers[key]) {
          const other = key === "seoul" ? "gg" : "seoul";
          if (!state.layers[other]) state.layers[other] = true;
        }
        state.layers[key] = !state.layers[key];
        btn.classList.toggle("active", state.layers[key]);
        btn.setAttribute("aria-pressed", state.layers[key] ? "true" : "false");
        if (key === "seoul" || key === "gg") {
          const presets = getMapPresets();
          rebuildLandClip();
          syncScopeButtonsUi();
          if (state.layers.seoul && !state.layers.gg) { setPresetActive("seoul"); fitBounds(presets.seoul, 0.92); }
          else if (!state.layers.seoul && state.layers.gg) { setPresetActive("all"); fitBounds(presets.all, 0.92); }
        }
        if (key === "subway") {
          const sb = document.getElementById("re-subway-bar");
          if (sb) sb.hidden = !state.layers.subway;
          syncSubwayButtonsUi();
        }
        if (key === "highways") {
          const hb = document.getElementById("re-highway-bar");
          if (hb) hb.hidden = !state.layers.highways;
          syncHighwayButtonsUi();
        }
        updateProgressiveDetails();
      });
    });

    // 모바일 레이어 패널 토글
    const layerToggleBtn = document.getElementById("re-layers-toggle");
    const layerStack = document.getElementById("re-layers-stack");
    if (layerToggleBtn && layerStack) {
      onCtrl(layerToggleBtn, "click", () => {
        const open = layerStack.classList.toggle("is-open");
        layerToggleBtn.setAttribute("aria-expanded", open ? "true" : "false");
      });
    }

    document.querySelectorAll("[data-re-preset]").forEach((btn) => {
      onCtrl(btn, "click", () => {
        if (!state.geo || !gRegions) return;
        const presets = getMapPresets();
        const key = btn.getAttribute("data-re-preset");
        document.querySelectorAll("[data-re-preset]").forEach((b) => b.classList.toggle("active", b === btn));
        if (key === "seoul" && !state.layers.seoul) {
          state.layers.seoul = true;
          rebuildLandClip();
          syncScopeButtonsUi();
        } else if (key === "all" && !state.layers.gg) {
          state.layers.gg = true;
          rebuildLandClip();
          syncScopeButtonsUi();
        }
        if (presets[key]) fitBounds(presets[key], 0.92);
      });
    });

    const zIn = document.getElementById("re-zoom-in");
    const zOut = document.getElementById("re-zoom-out");
    const zHome = document.getElementById("re-zoom-home");
    const pLeft = document.getElementById("re-pan-left");
    const pRight = document.getElementById("re-pan-right");
    const pUp = document.getElementById("re-pan-up");
    const pDown = document.getElementById("re-pan-down");
    if (pLeft) onCtrl(pLeft, "click", () => { if (state.geo && gRegions) panMap(42, 0); });
    if (pRight) onCtrl(pRight, "click", () => { if (state.geo && gRegions) panMap(-42, 0); });
    if (pUp) onCtrl(pUp, "click", () => { if (state.geo && gRegions) panMap(0, 42); });
    if (pDown) onCtrl(pDown, "click", () => { if (state.geo && gRegions) panMap(0, -42); });
    if (zIn) onCtrl(zIn, "click", () => { if (state.geo && gRegions) zoomBy(1.32); });
    if (zOut) onCtrl(zOut, "click", () => { if (state.geo && gRegions) zoomBy(1 / 1.32); });
    if (zHome) onCtrl(zHome, "click", () => { if (state.geo && gRegions) resetMapView(); });

    const veil = document.getElementById("re-drawer-veil");
    if (veil && !state.drawerVeilWired) {
      onCtrl(veil, "click", closeRegionDrawer);
      state.drawerVeilWired = true;
    }

    // 키보드 단축키: '/' 검색창 즉시 포커스 + Esc 선택역 강조 해제
    onCtrl(document, "keydown", (ev) => {
      if (ev.ctrlKey || ev.metaKey || ev.altKey || ev.isComposing) return;
      const dr = document.getElementById("re-drawer");
      if (dr && !dr.hidden) return;
      const t = ev.target;
      const tag = t && t.tagName ? String(t.tagName).toUpperCase() : "";
      const typing = tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || Boolean(t && t.isContentEditable);
      if (ev.key === "/" && !typing) {
        const sIn = document.getElementById("re-map-search");
        if (sIn && typeof sIn.focus === "function") {
          ev.preventDefault();
          setTimeout(() => {
            try {
              sIn.focus();
              if (typeof sIn.select === "function") sIn.select();
            } catch (_) {}
          }, 0);
        }
      } else if (ev.key === "Escape" && !typing && state.selectedStationName) {
        state.selectedStationName = null;
        updateProgressiveDetails();
      }
    });
    renderRecentRegionsBar();
    } catch (ctrlErr) {
      while (ctrlCleanups.length) {
        try { ctrlCleanups.pop()(); } catch (_) {}
      }
      throw ctrlErr;
    }
  }

  function showMapLoadErrorUi(focusRetryBtn) {
    setGeoControlsDisabled(true);
    // R30-04: 지도 경계 로드 실패·롤백 상태에서도 열린 드로어 별표·최근 본 지역 타 탭 동기화 상시 유지!
    ensureWatchlistSyncListeners();
    const stage = document.getElementById("re-map-stage");
    if (stage && !document.getElementById("re-map-load-error")) {
      const box = document.createElement("div");
      box.id = "re-map-load-error";
      box.className = "re-map-load-error";
      box.innerHTML = '<div><div class="muted" style="margin-bottom:8px;">지도 경계 데이터를 불러오지 못했습니다.</div><button type="button" class="re-pill active" id="re-map-retry-btn">지도 다시 불러오기</button></div>';
      stage.appendChild(box);
      const btn = document.getElementById("re-map-retry-btn");
      if (btn) {
        btn.addEventListener("click", () => {
          const curAe = typeof document !== "undefined" ? document.activeElement : null;
          if (curAe === btn || !curAe || curAe === document.body) {
            state.restoreMapFocusAfterRetry = true;
          }
          retryLoadReRegions();
        });
      }
    }
    if (focusRetryBtn) {
      const drawer = document.getElementById("re-drawer");
      const drawerOpen = Boolean(drawer && !drawer.hidden);
      const retryBtn = document.getElementById("re-map-retry-btn");
      if (!drawerOpen && retryBtn && typeof retryBtn.focus === "function") {
        try { retryBtn.focus({ preventScroll: true }); } catch (_) { try { retryBtn.focus(); } catch (__) {} }
      }
    }
  }

  function mountOrUpdateMap() {
    const mapSvg = document.getElementById("re-map-svg");
    if (!mapSvg || !isActiveGeoValidated(state.geo)) return;
    const errBox = document.getElementById("re-map-load-error");
    const errBtn = document.getElementById("re-map-retry-btn");
    const ae = typeof document !== "undefined" ? document.activeElement : null;
    const mapStillOnRetry = Boolean(
      !ae ||
      (typeof document !== "undefined" && (ae === document.body || ae === document.documentElement)) ||
      (errBtn && ae === errBtn) ||
      (errBox && ae && (ae === errBox || (typeof errBox.contains === "function" && errBox.contains(ae)))) ||
      ae.isConnected === false
    );
    const hadErrFocus = Boolean(
      (state.restoreMapFocusAfterRetry && mapStillOnRetry) ||
      (errBtn && ae === errBtn) ||
      (errBox && ae && (ae === errBox || (typeof errBox.contains === "function" && errBox.contains(ae))))
    );
    // P1-04 (WCAG 3.2.2): 지도 재시도 대기 중 다른 컨트롤로 포커스를 옮겼다면 대기 플래그 해제(포커스 탈취 0건)!
    state.restoreMapFocusAfterRetry = false;
    if (errBox) errBox.remove();
    if (!gRegions) {
      const savedHwInit = state.activeHighwaysInitialized;
      const savedHwSet = new Set(state.activeHighways);
      const savedSubSet = new Set(state.activeLines);
      try {
        if (!renderMap() || !hasAll67DrawablePaths()) {
          throw new Error("MOUNT_RENDER_INCOMPLETE");
        }
        renderTransportControlBars();
        if (!state.searchWired) wireSearchBox();
        if (!state.controlsWired) {
          wireControls();
          state.controlsWired = true;
        }
        setGeoControlsDisabled(false);
        try {
          if (typeof state.refreshOpenSearchHits === "function") state.refreshOpenSearchHits();
        } catch (_) {}
      } catch (_) {
        state.activeHighwaysInitialized = savedHwInit;
        state.activeHighways = savedHwSet;
        state.activeLines = savedSubSet;
        teardownMountedMap(true);
        showMapLoadErrorUi(hadErrFocus);
        return;
      }
    } else {
      setGeoControlsDisabled(false);
      rebuildRegulationLayer();
      repaintChoropleth();
      try {
        if (typeof state.refreshOpenSearchHits === "function") state.refreshOpenSearchHits();
      } catch (_) {}
    }
    if (hadErrFocus) {
      const stageEl = document.getElementById("re-map-stage");
      const firstRegion = gRegions ? gRegions.querySelector('path.re-region-path[tabindex="0"]') : null;
      const target = firstRegion || stageEl;
      if (target && typeof target.focus === "function") {
        try { target.focus({ preventScroll: true }); } catch (_) { try { target.focus(); } catch (__) {} }
      }
    }
  }

  function retryLoadReRegions() {
    // P1-01 + P2-14 + R16-P1-03/P2-02: 세대-인지 재시도 소유권(구 재시도가 대체되면 첫 클릭 즉시 새 재시도 시작 + 지오 대기 후 세대 재확인)!
    if (
      state.retryPromise &&
      state.retryIdxGen === state.regionsReqGen &&
      (!state.retryGeoGen || state.retryGeoGen === state.geoReqGen)
    ) {
      return state.retryPromise;
    }
    const myRetryP = (async () => {
      const pIdx = loadRegionsIndex(true);
      const myIdxGen = state.regionsReqGen;
      state.retryIdxGen = myIdxGen;
      state.retryGeoGen = 0;
      state.regionsPromise = pIdx;
      let reloaded = false;
      try {
        reloaded = await pIdx;
      } finally {
        if (state.regionsPromise === pIdx) state.regionsPromise = null;
      }
      if (myIdxGen === state.regionsReqGen) {
        const myCommitGen = state.regionsCommittedGen || 0;
        const mapSvg = document.getElementById("re-map-svg");
        const pRec = reconcileGeoAfterIndexReload();
        const myGeoGen = state.geoReqGen || 0;
        state.retryGeoGen = myGeoGen;
        const geoOk = await pRec;
        // R17-P2-03: 확정 색인 세대뿐 아니라 지오 세대가 대체된 경우에도 조기 성공 알림·구 지도 위 규제 윤곽선 투영 전면 차단!
        if (myCommitGen !== (state.regionsCommittedGen || 0) || (myGeoGen && myGeoGen !== (state.geoReqGen || 0))) {
          return state.regionsReady;
        }
        if (mapSvg) {
          if (geoOk) {
            mountOrUpdateMap();
          } else {
            rebuildRegulationLayer();
            repaintChoropleth();
            if (!state.geoPromise && state.restoreMapFocusAfterRetry) {
              const errBtn = document.getElementById("re-map-retry-btn");
              const aeNow = typeof document !== "undefined" ? document.activeElement : null;
              const stillOnRetry = Boolean(!aeNow || aeNow === document.body || aeNow === document.documentElement || (errBtn && aeNow === errBtn) || aeNow.isConnected === false);
              state.restoreMapFocusAfterRetry = false;
              if (stillOnRetry && errBtn && typeof errBtn.focus === "function") {
                try { errBtn.focus({ preventScroll: true }); } catch (_) { try { errBtn.focus(); } catch (__) {} }
              }
            }
          }
        }
        if (reloaded || !state.regionsReady) {
          publishRegionsLoadedIfCurrent(myCommitGen, !reloaded && !state.regionsReady);
        }
      }
      return reloaded && state.regionsReady;
    })().finally(() => {
      if (state.retryPromise === myRetryP) {
        state.retryPromise = null;
        state.retryIdxGen = 0;
        state.retryGeoGen = 0;
      }
    });
    state.retryPromise = myRetryP;
    return myRetryP;
  }
  window.retryLoadReRegions = retryLoadReRegions;

  async function init() {
    const initDrawerSeq = state.drawerReqSeq;
    // 드로어 키보드·배경막·위임 클릭은 데이터 로드 이전에 최우선 1회 등록 (P2-14 초기 클릭 유실 0건!)
    if (!state.drawerKeydownWired) {
      document.addEventListener("keydown", handleDrawerKeydownTrap);
      state.drawerKeydownWired = true;
    }
    const initVeil = document.getElementById("re-drawer-veil");
    if (initVeil && !state.drawerVeilWired) {
      initVeil.addEventListener("click", closeRegionDrawer);
      state.drawerVeilWired = true;
    }
    if (!state.delegatedOpenWired) {
      document.addEventListener("click", (ev) => {
        const btn = ev.target && ev.target.closest ? ev.target.closest("[data-open-re-region]") : null;
        if (!btn) return;
        const kb = btn.getAttribute("data-open-re-region");
        if (!kb) return;
        if (document.getElementById("re-drawer")) {
          ev.preventDefault();
          openRegionDrawer(kb, null, null, btn);
        }
      });
      state.delegatedOpenWired = true;
    }
    // R30-04: 지도·스크리너 모든 페이지(초기 지오 로드 전·실패 포함)에서 관심 지역·최근 본 지역 동기화 즉시 활성화 (지도 마운트 성공 시 renderMap이 onManaged로 이관)
    ensureWatchlistSyncListeners();
    renderRecentRegionsBar();

    const pIdx = loadRegionsIndex(false);
    const initIdxGen = state.regionsReqGen;
    state.regionsPromise = pIdx;
    try {
      await pIdx;
    } finally {
      if (state.regionsPromise === pIdx) state.regionsPromise = null;
    }
    if (initIdxGen === state.regionsReqGen) {
      state.lastPublishedCommittedGen = state.regionsCommittedGen || 0;
      window.dispatchEvent(new CustomEvent("re-regions-loaded", { detail: { ok: state.regionsReady, count: state.regionsList.length } }));
    }

    try { wireSearchBox(); } catch (_) {}

    const mapSvg = document.getElementById("re-map-svg");
    if (mapSvg) {
      const geo = await ensureGeoLoaded();
      if (geo && isActiveGeoValidated(state.geo)) {
        if (!gRegions) mountOrUpdateMap();
      } else if (!isActiveGeoValidated(state.geo) && !state.geoPromise) {
        showMapLoadErrorUi();
      }
    }

    // R16-P2-01: 초기 로드 도중 사용자가 이미 다른 드로어를 열거나 닫았다면(drawerReqSeq 변동) URL ?region= 자동 오픈을 생략해 사용자 의도 보존!
    const params = new URLSearchParams(window.location.search);
    const reqKb = params.get("region");
    if (reqKb && /^\d{10}$/.test(reqKb) && state.drawerReqSeq === initDrawerSeq) {
      const gr = safeFindGeoRegion(reqKb);
      if (gr) fitBounds(gr.bbox, 0.48);
      openRegionDrawer(reqKb, null, null, null);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
