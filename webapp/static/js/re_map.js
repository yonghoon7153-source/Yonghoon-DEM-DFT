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

  function esc(v) {
    return String(v == null ? "" : v)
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
    geoPromise: null,
    seoulDongs: null,
    releaseTag: "",
    regionsByCode: {},
    regionsList: [],
    searchEntriesFromApi: [],
    regionsReady: false,
    regionsError: false,
    shardCache: {},
    detailCache: {},
    colorMode: "wow",
    layers: {
      rivers: true,
      bridges: true,
      highways: true,
      subway: false,
      landmarks: true,
    },
    activeLines: new Set(["L1", "L2", "L3", "L4", "L5", "L7", "L8", "L9", "SBD", "SIBD", "GTXA"]),
    selectedKb: null,
    selectedDongName: null,
    selectedComplexName: null,
    tx: 0,
    ty: 0,
    k: 1,
    proj: null,
    // P0-05: null = 계산 불가/미확정, 0 = 유효한 0억 원! (|| 9.5 금지)
    budgetEok: 9.5,
    drawerReqSeq: 0,
    drawerAbort: null,
    drawerCloseTimer: null,
    lastFocusTrigger: null,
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
    let d = "";
    for (let i = 0; i < polys.length; i++) {
      const ring = polys[i];
      for (let j = 0; j < ring.length; j++) {
        const pt = proj(ring[j][0], ring[j][1]);
        d += (j === 0 ? "M" : "L") + pt[0].toFixed(1) + "," + pt[1].toFixed(1);
      }
      d += "Z";
    }
    return d;
  }

  function lineToD(coords, proj) {
    let d = "";
    for (let i = 0; i < coords.length; i++) {
      const pt = proj(coords[i][0], coords[i][1]);
      d += (i === 0 ? "M" : "L") + pt[0].toFixed(1) + "," + pt[1].toFixed(1);
    }
    return d;
  }

  function isDark() {
    return document.documentElement.getAttribute("data-theme") === "dark";
  }

  function colorForRegion(reg) {
    const dark = isDark();
    if (!reg) return dark ? "#273244" : "#E9E3D7";
    const mode = state.colorMode;
    if (mode === "wow") {
      const v = Number(reg.wow_sale_pct || 0);
      if (v >= 0.15) return dark ? "#B91C1C" : "#EF7A6C";
      if (v >= 0.08) return dark ? "#C2410C" : "#F5A58A";
      if (v > 0.01) return dark ? "#92400E" : "#FBD4B4";
      if (v >= -0.01) return dark ? "#334155" : "#EFE9DC";
      if (v > -0.08) return dark ? "#1D4ED8" : "#BFDBFE";
      return dark ? "#1E3A8A" : "#93C5FD";
    }
    if (mode === "price") {
      const p = Number(reg.sale_eok || 0);
      if (p >= 22) return dark ? "#7C2D12" : "#E07A5F";
      if (p >= 15) return dark ? "#9A3412" : "#F2A679";
      if (p >= 11) return dark ? "#854D0E" : "#F6D186";
      if (p >= 8) return dark ? "#166534" : "#B8DFB9";
      if (p >= 5.5) return dark ? "#0F766E" : "#BFE4E0";
      return dark ? "#1E3A5F" : "#CFE2F3";
    }
    if (mode === "jeonse") {
      const jr = Number(reg.jeonse_ratio || 0);
      if (jr >= 62) return dark ? "#065F46" : "#6EE7B7";
      if (jr >= 56) return dark ? "#047857" : "#A7F3D0";
      if (jr >= 50) return dark ? "#854D0E" : "#FDE68A";
      if (jr >= 44) return dark ? "#9A3412" : "#FDBA74";
      return dark ? "#7F1D1D" : "#FCA5A5";
    }
    if (mode === "dd") {
      const dd = reg.dd_2y_pct == null ? 0 : Number(reg.dd_2y_pct);
      if (dd >= -0.5) return dark ? "#991B1B" : "#F28B82";
      if (dd >= -2.5) return dark ? "#9A3412" : "#F8C4A0";
      if (dd >= -5.0) return dark ? "#334155" : "#EFE9DC";
      return dark ? "#1E40AF" : "#93C5FD";
    }
    if (mode === "budget") {
      const bud = state.budgetEok;
      if (bud === null || !Number.isFinite(bud) || bud <= 0) {
        return dark ? "#242F40" : "#EAE4D9";
      }
      const p = Number(reg.sale_eok || 0);
      const minCx = Number(reg.complex_min_eok || p);
      if (p <= bud && minCx <= bud) return dark ? "#059669" : "#6EE7B7";
      if (p <= bud || minCx <= bud * 1.12) return dark ? "#B45309" : "#FDE68A";
      return dark ? "#242F40" : "#EAE4D9";
    }
    return dark ? "#273244" : "#E9E3D7";
  }

  function legendHtml() {
    const mode = state.colorMode;
    const item = (c, t) => `<span class="re-legend-item"><span class="re-legend-box" style="background:${c}"></span>${esc(t)}</span>`;
    if (mode === "wow") {
      // P2-01: 6단계 색상과 6단계 범례 완전 일치
      return `<strong>KB 주간 매매 변동률 (실측)</strong><div class="re-legend-scale">${item("#EF7A6C", "+0.15%↑")}${item("#F5A58A", "+0.08~0.15%")}${item("#FBD4B4", "+0.01~0.08%")}${item("#EFE9DC", "보합")}${item("#BFDBFE", "-0.01~-0.08%")}${item("#93C5FD", "-0.08%↓")}</div>`;
    }
    if (mode === "price") {
      return `<strong>84㎡ 지역 추정 참고가</strong><div class="re-legend-scale">${item("#E07A5F", "22억↑")}${item("#F2A679", "15~22억")}${item("#F6D186", "11~15억")}${item("#B8DFB9", "8~11억")}${item("#BFE4E0", "5.5~8억")}${item("#CFE2F3", "5.5억↓")}</div>`;
    }
    if (mode === "jeonse") {
      return `<strong>지역 참고 전세가율</strong><div class="re-legend-scale">${item("#6EE7B7", "62%↑")}${item("#A7F3D0", "56~62%")}${item("#FDE68A", "50~56%")}${item("#FDBA74", "44~50%")}${item("#FCA5A5", "44%↓")}</div>`;
    }
    if (mode === "dd") {
      return `<strong>2년 고점 대비 위치 (KB 지수)</strong><div class="re-legend-scale">${item("#F28B82", "신고가권")}${item("#F8C4A0", "-2.5% 이내")}${item("#EFE9DC", "-2.5~-5%")}${item("#93C5FD", "-5%↓ 눌림")}</div>`;
    }
    const bTxt = state.budgetEok !== null && Number.isFinite(state.budgetEok) ? `${Number(state.budgetEok).toFixed(1)}억` : "입력 필요";
    return `<strong>내 예산(${esc(bTxt)}) 매수 가능 지도</strong><div class="re-legend-scale">${item("#6EE7B7", "지역·대표단지 가능")}${item("#FDE68A", "일부 단지/인접 검토")}${item("#EAE4D9", "예산 초과")}</div>`;
  }

  function labelValueText(reg) {
    if (!reg) return "";
    if (state.colorMode === "wow") {
      const v = Number(reg.wow_sale_pct || 0);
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

  function fitBounds(bounds, padRatio) {
    if (!state.proj) return;
    const p1 = state.proj(bounds[0], bounds[3]);
    const p2 = state.proj(bounds[2], bounds[1]);
    const bw = Math.max(10, Math.abs(p2[0] - p1[0]));
    const bh = Math.max(10, Math.abs(p2[1] - p1[1]));
    const pad = padRatio || 0.88;
    const k = Math.max(0.85, Math.min(9.0, Math.min((STAGE_W * pad) / bw, (STAGE_H * pad) / bh)));
    const cx = (p1[0] + p2[0]) / 2;
    const cy = (p1[1] + p2[1]) / 2;
    state.k = k;
    state.tx = STAGE_W / 2 - cx * k;
    state.ty = STAGE_H / 2 - cy * k;
    applyTransform();
  }

  let gViewport, gRegions, gRivers, gHighways, gSubway, gBridges, gLandmarks, gLabels;

  function rectsOverlap(a, b) {
    return a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
  }

  function toScreenPt(mx, my) {
    return [mx * state.k + state.tx, my * state.k + state.ty];
  }

  function applyTransform() {
    if (!gViewport) return;
    gViewport.setAttribute("transform", `translate(${state.tx.toFixed(1)},${state.ty.toFixed(1)}) scale(${state.k.toFixed(3)})`);
    updateProgressiveDetails();
  }

  function updateProgressiveDetails() {
    const k = state.k;
    const placed = []; // nihonchizu 영감 screen-space 충돌 회피 박스!

    if (gLabels) {
      gLabels.querySelectorAll("[data-sido]").forEach((n) => {
        const isSeoul = n.getAttribute("data-sido") === "서울";
        const mx = Number(n.getAttribute("data-mx") || 0);
        const my = Number(n.getAttribute("data-my") || 0);
        const show = isSeoul ? k >= 1.55 : true;
        if (!show) {
          n.style.display = "none";
          return;
        }
        const [sx, sy] = toScreenPt(mx, my);
        const box = { x: sx - 26, y: sy - 11, w: 52, h: 24 };
        if (placed.some((p) => rectsOverlap(p, box)) && k < 2.8) {
          n.style.display = "none";
          return;
        }
        placed.push(box);
        n.style.display = "";
        const fs = isSeoul ? Math.max(5.5, 11.2 / Math.pow(k, 0.72)) : Math.max(6.4, 12.0 / Math.pow(k, 0.72));
        const t1 = n.querySelector(".re-label-region");
        const t2 = n.querySelector(".re-label-val");
        if (t1) t1.style.fontSize = fs.toFixed(1) + "px";
        if (t2) {
          t2.style.fontSize = (fs * 0.85).toFixed(1) + "px";
          t2.setAttribute("dy", (fs * 1.12).toFixed(1));
          t2.style.display = (isSeoul ? k >= 2.2 : k >= 1.2) ? "" : "none";
        }
      });
    }

    if (gLandmarks) {
      gLandmarks.style.display = state.layers.landmarks ? "" : "none";
      if (state.layers.landmarks) {
        gLandmarks.querySelectorAll(".re-lm-group").forEach((lg) => {
          const kind = lg.getAttribute("data-kind");
          const cx = Number(lg.getAttribute("data-x"));
          const cy = Number(lg.getAttribute("data-y"));
          const show = kind === "job" ? k >= 1.25 : k >= 2.5;
          if (!show) {
            lg.style.display = "none";
            return;
          }
          const [sx, sy] = toScreenPt(cx, cy);
          const box = { x: sx - 32, y: sy - 18, w: 64, h: 24 };
          if (placed.some((p) => rectsOverlap(p, box)) && k < 3.6) {
            lg.style.display = "none";
            return;
          }
          placed.push(box);
          lg.style.display = "";
          const sc = 1 / Math.pow(k, 0.72);
          lg.setAttribute("transform", `translate(${cx.toFixed(1)},${cy.toFixed(1)}) scale(${sc.toFixed(3)})`);
        });
      }
    }

    if (gBridges) {
      gBridges.style.display = state.layers.bridges ? "" : "none";
      if (state.layers.bridges) {
        gBridges.querySelectorAll("[data-tier]").forEach((b) => {
          const tier = Number(b.getAttribute("data-tier") || 2);
          const bx = Number(b.getAttribute("data-bx") || 0);
          const by = Number(b.getAttribute("data-by") || 0);
          const show = tier === 1 ? k >= 2.5 : k >= 3.8;
          if (!show) {
            b.style.display = "none";
            return;
          }
          const [sx, sy] = toScreenPt(bx, by);
          const box = { x: sx - 24, y: sy - 12, w: 48, h: 15 };
          if (placed.some((p) => rectsOverlap(p, box))) {
            b.style.display = "none";
            return;
          }
          placed.push(box);
          b.style.display = "";
          const txt = b.querySelector("text");
          if (txt) txt.style.fontSize = Math.max(4.5, 9.8 / Math.pow(k, 0.78)).toFixed(1) + "px";
        });
      }
    }

    if (gRivers) gRivers.style.display = state.layers.rivers ? "" : "none";

    if (gHighways) {
      gHighways.style.display = state.layers.highways ? "" : "none";
      gHighways.querySelectorAll("path").forEach((p) => {
        p.setAttribute("stroke-width", (Math.max(1.1, 2.2 / Math.pow(k, 0.65))).toFixed(2));
      });
      gHighways.querySelectorAll("text").forEach((t) => {
        t.style.display = k >= 1.85 ? "" : "none";
        t.style.fontSize = Math.max(5.0, 10.2 / Math.pow(k, 0.76)).toFixed(1) + "px";
      });
    }

    if (gSubway) {
      gSubway.style.display = state.layers.subway ? "" : "none";
      gSubway.querySelectorAll("[data-line-id]").forEach((lg) => {
        const lid = lg.getAttribute("data-line-id");
        lg.style.display = state.activeLines.has(lid) ? "" : "none";
      });
      gSubway.querySelectorAll("path.re-sub-line").forEach((p) => {
        p.setAttribute("stroke-width", (Math.max(1.1, 2.5 / Math.pow(k, 0.62))).toFixed(2));
      });
      gSubway.querySelectorAll("circle.re-station-dot").forEach((c) => {
        c.setAttribute("r", (Math.max(1.4, 3.3 / Math.pow(k, 0.68))).toFixed(2));
        c.setAttribute("stroke-width", (Math.max(0.7, 1.6 / Math.pow(k, 0.68))).toFixed(2));
        c.style.display = k >= 1.2 ? "" : "none";
      });
      gSubway.querySelectorAll("text.re-station-label").forEach((t) => {
        const isMajor = t.getAttribute("data-major") === "1";
        t.style.display = (isMajor && k >= 2.2) || k >= 3.6 ? "" : "none";
        t.style.fontSize = Math.max(4.5, 9.6 / Math.pow(k, 0.78)).toFixed(1) + "px";
      });
    }
  }

  function syncSubwayButtonsUi() {
    const subBar = document.getElementById("re-subway-bar");
    if (!subBar || !state.geo) return;
    const allIds = (state.geo.subway_lines || []).map((l) => l.id);
    const allBtn = subBar.querySelector("[data-sub-all]");
    if (allBtn) {
      const anyActive = state.activeLines.size > 0;
      const allActive = state.activeLines.size >= allIds.length;
      allBtn.classList.toggle("active", anyActive);
      allBtn.textContent = allActive ? "전체 끄기" : "전체 켜기";
    }
    subBar.querySelectorAll("[data-sub-line]").forEach((b) => {
      const lid = b.getAttribute("data-sub-line");
      b.classList.toggle("active", state.activeLines.has(lid));
    });
  }

  function repaintChoropleth() {
    if (!gRegions) return;
    gRegions.querySelectorAll("path[data-kb]").forEach((p) => {
      const kb = p.getAttribute("data-kb");
      const reg = state.regionsByCode[kb];
      p.setAttribute("fill", colorForRegion(reg));
      p.classList.toggle("selected", kb === state.selectedKb);
    });
    if (gLabels) {
      gLabels.querySelectorAll("[data-kb]").forEach((g) => {
        const kb = g.getAttribute("data-kb");
        const t2 = g.querySelector(".re-label-val");
        if (t2) t2.textContent = labelValueText(state.regionsByCode[kb]);
      });
    }
    const leg = document.getElementById("re-map-legend");
    if (leg) leg.innerHTML = legendHtml();
  }

  async function ensureGeoLoaded() {
    if (state.geo) return state.geo;
    if (!state.geoPromise) {
      state.geoPromise = fetch("/static/geo/capital_re.json")
        .then((r) => (r.ok ? r.json() : null))
        .then((d) => {
          state.geo = d;
          return d;
        })
        .catch(() => null);
    }
    return state.geoPromise;
  }

  async function loadRegionDetail(kbCode, signal) {
    if (state.detailCache[kbCode]) return state.detailCache[kbCode];
    const isStatic = document.body.getAttribute("data-static-build") === "1";
    const regMeta = state.regionsByCode[kbCode];
    let detail = null;
    if (!isStatic) {
      try {
        const r = await fetch(`/api/re/region/${encodeURIComponent(kbCode)}`, { signal });
        if (r.ok) detail = await r.json();
      } catch (err) {
        if (err && err.name === "AbortError") throw err;
      }
    }
    if (!detail) {
      // P0-01: regions.json의 detail_bucket 우선 + 수정된 md5Bucket16 폴백 (67/67 100% 일치!)
      const bkt = (regMeta && regMeta.detail_bucket) || md5Bucket16(kbCode);
      if (!state.shardCache[bkt]) {
        const q = state.releaseTag ? `?v=${encodeURIComponent(state.releaseTag)}` : "";
        const r = await fetch(`/api/re/details/${bkt}.json${q}`, { signal });
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        state.shardCache[bkt] = await r.json();
      }
      detail = state.shardCache[bkt] ? state.shardCache[bkt][kbCode] : null;
    }
    if (detail) state.detailCache[kbCode] = detail;
    return detail;
  }

  async function ensureSeoulDongs(signal) {
    if (state.seoulDongs) return state.seoulDongs;
    try {
      const r = await fetch("/static/geo/seoul_dongs.json", { signal });
      if (r.ok) {
        const d = await r.json();
        state.seoulDongs = d.by_gu || {};
      }
    } catch (err) {
      if (err && err.name === "AbortError") throw err;
      state.seoulDongs = {};
    }
    return state.seoulDongs;
  }

  function budgetVerdict(priceEok) {
    const bud = state.budgetEok;
    const p = Number(priceEok || 0);
    if (bud === null || !Number.isFinite(bud)) {
      return { cls: "re-budget-over", txt: "예산 입력 필요" };
    }
    if (bud <= 0) {
      return { cls: "re-budget-over", txt: "예산 0억 (추가 자금 필요)" };
    }
    if (p <= bud) return { cls: "re-budget-ok", txt: `✅ 예산(${bud.toFixed(1)}억) 내 참고가` };
    if (p <= bud * 1.12) return { cls: "re-budget-stretch", txt: `⚠️ 예산 +${(p - bud).toFixed(1)}억 검토` };
    return { cls: "re-budget-over", txt: `📌 예산 초과 (+${(p - bud).toFixed(1)}억)` };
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
    const W = 480, H = 148, padL = 38, padR = 14, padT = 14, padB = 24;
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

    const firstDate = dates[0] || "";
    const midDate = dates[Math.floor(dates.length / 2)] || "";
    const lastDate = dates[dates.length - 1] || "";

    return `
      <svg class="re-trend-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(detail.name)} 최근 52주 KB 매매·전세 지수 추이">
        <line x1="${padL}" y1="${padT}" x2="${W - padR}" y2="${padT}" stroke="currentColor" stroke-opacity=".12" stroke-dasharray="3 3"/>
        <line x1="${padL}" y1="${((padT + H - padB) / 2).toFixed(1)}" x2="${W - padR}" y2="${((padT + H - padB) / 2).toFixed(1)}" stroke="currentColor" stroke-opacity=".12" stroke-dasharray="3 3"/>
        <line x1="${padL}" y1="${H - padB}" x2="${W - padR}" y2="${H - padB}" stroke="currentColor" stroke-opacity=".2"/>
        <text x="${padL - 4}" y="${padT + 4}" text-anchor="end" font-size="10" fill="currentColor" opacity=".6">${mx.toFixed(1)}</text>
        <text x="${padL - 4}" y="${H - padB}" text-anchor="end" font-size="10" fill="currentColor" opacity=".6">${mn.toFixed(1)}</text>
        <text x="${padL}" y="${H - 6}" font-size="10" fill="currentColor" opacity=".6">${esc(firstDate)}</text>
        <text x="${(W / 2).toFixed(0)}" y="${H - 6}" text-anchor="middle" font-size="10" fill="currentColor" opacity=".6">${esc(midDate)}</text>
        <text x="${W - padR}" y="${H - 6}" text-anchor="end" font-size="10" fill="currentColor" opacity=".6">${esc(lastDate)}</text>
        <path d="${pathFor(jSeries)}" fill="none" stroke="#2563EB" stroke-width="2" stroke-dasharray="4 2"/>
        <path d="${pathFor(sSeries)}" fill="none" stroke="#DC2626" stroke-width="2.4"/>
      </svg>
    `;
  }

  function renderDongMinimap(container, detail, seoulDongPolys, activeDongName) {
    container.innerHTML = "";
    const dongs = detail.dongs || [];
    const adminMap = detail.admin_dong_map || {};
    const allComplexes = [];
    dongs.forEach((d) => {
      (d.complexes || []).forEach((cx, ci) => {
        allComplexes.push({ dongName: d.name, isFlagship: ci === 0, cx });
      });
    });

    const W = 480, H = 225;
    const svg = svgEl("svg", { class: "re-dong-minimap-svg", viewBox: `0 0 ${W} ${H}` });
    const defs = svgEl("defs");
    const clip = svgEl("clipPath", { id: "re-mm-clip" });
    clip.appendChild(svgEl("rect", { x: "0", y: "0", width: String(W), height: String(H) }));
    defs.appendChild(clip);
    svg.appendChild(defs);

    // P1-04: 정확한 바운딩 박스 계산 (외곽선 + 단지 좌표, 최소 span 보장으로 핀 이탈 0건!)
    let minLon = 999, minLat = 999, maxLon = -999, maxLat = -999;
    const extend = (lon, lat) => {
      if (lon < minLon) minLon = lon;
      if (lon > maxLon) maxLon = lon;
      if (lat < minLat) minLat = lat;
      if (lat > maxLat) maxLat = lat;
    };
    const geoRegion = state.geo ? (state.geo.regions || []).find((r) => r.kb_code === detail.kb_code) : null;
    if (seoulDongPolys && seoulDongPolys.length) {
      // 특정 동 선택 시 해당 동 폴리곤 + 그 동 단지 위주로 확대(단, 구 전체 윤곽 맥락 보존을 위해 전체 구 기준 또는 반쯤 확대)
      seoulDongPolys.forEach((dp) => dp.polys.forEach((ring) => ring.forEach((pt) => extend(pt[0], pt[1]))));
    } else if (geoRegion) {
      geoRegion.polys.forEach((ring) => ring.forEach((pt) => extend(pt[0], pt[1])));
    }
    allComplexes.forEach((item) => extend(item.cx.lon, item.cx.lat));
    if (minLon >= maxLon) {
      const c = allComplexes[0] ? [allComplexes[0].cx.lon, allComplexes[0].cx.lat] : [127.0, 37.5];
      minLon = c[0] - 0.015; maxLon = c[0] + 0.015;
      minLat = c[1] - 0.012; maxLat = c[1] + 0.012;
    }
    // Enforce safe minimum span so single-complex regions never blow up scale!
    const lonSpan = Math.max(0.025, maxLon - minLon);
    const latSpan = Math.max(0.018, maxLat - minLat);
    const midLon = (minLon + maxLon) / 2;
    const midLat = (minLat + maxLat) / 2;
    const padLon = lonSpan * 0.14;
    const padLat = latSpan * 0.16;
    const effMinLon = midLon - lonSpan / 2 - padLon;
    const effMaxLon = midLon + lonSpan / 2 + padLon;
    const effMinLat = midLat - latSpan / 2 - padLat;
    const effMaxLat = midLat + latSpan / 2 + padLat;

    const spanX = (effMaxLon - effMinLon) * COS_LAT;
    const spanY = effMaxLat - effMinLat;
    const sc = Math.min((W - 28) / spanX, (H - 28) / spanY);
    const ox = (W - spanX * sc) / 2;
    const oy = (H - spanY * sc) / 2;
    const proj = (lon, lat) => [
      ox + (lon - effMinLon) * COS_LAT * sc,
      oy + (effMaxLat - lat) * sc,
    ];

    const gInner = svgEl("g", { "clip-path": "url(#re-mm-clip)" });

    // 1. Dong polygons (Seoul) or Region polygon (Gyeonggi)
    if (seoulDongPolys && seoulDongPolys.length) {
      seoulDongPolys.forEach((dp) => {
        // P1-03: 사전 계산된 admin_dong_map 우선 (100% 일치!)
        const matchedName = adminMap[dp.name] || null;
        const isAct = Boolean(activeDongName && matchedName === activeDongName);
        const p = svgEl("path", {
          d: polyToD(dp.polys, proj),
          class: "re-dong-poly" + (isAct ? " active" : ""),
          tabindex: matchedName ? "0" : null,
          role: matchedName ? "button" : null,
          "aria-label": matchedName ? `${dp.name} (${matchedName} 보기)` : dp.name,
        });
        p.appendChild(svgEl("title", null, matchedName ? `${dp.name} → ${matchedName}` : dp.name));
        if (matchedName) {
          const onPick = () => selectDongInDrawer(detail, seoulDongPolys, matchedName, null);
          p.addEventListener("click", onPick);
          p.addEventListener("keydown", (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); onPick(); } });
        }
        gInner.appendChild(p);
      });
    } else if (geoRegion) {
      gInner.appendChild(
        svgEl("path", {
          d: polyToD(geoRegion.polys, proj),
          class: "re-dong-poly active",
          opacity: "0.65",
        })
      );
    }

    // 2. Clipped Han River (never distorts bounding box!)
    if (state.geo && state.geo.rivers && state.geo.rivers[0]) {
      gInner.appendChild(
        svgEl("path", {
          d: lineToD(state.geo.rivers[0].coords, proj),
          class: "re-river-core",
          "stroke-width": "5",
          opacity: "0.48",
        })
      );
    }

    // 3. Apartment Complex Pins with Collision-Free Label Placement (Browser QA #1 + P2-03!)
    const placedLbls = [];
    // Draw inactive pins first, active pins on top
    const ordered = allComplexes
      .map((item, idx) => ({ ...item, idx }))
      .sort((a, b) => {
        const aAct = !activeDongName || a.dongName === activeDongName ? 1 : 0;
        const bAct = !activeDongName || b.dongName === activeDongName ? 1 : 0;
        return aAct - bAct;
      });

    ordered.forEach((item) => {
      const cx = item.cx;
      const pt = proj(cx.lon, cx.lat);
      const px = Math.max(14, Math.min(W - 14, pt[0]));
      const py = Math.max(16, Math.min(H - 14, pt[1]));
      const isActiveDong = !activeDongName || item.dongName === activeDongName;
      const isSelectedCx = state.selectedComplexName && state.selectedComplexName === cx.name;
      const g = svgEl("g", {
        style: `cursor:pointer;opacity:${isActiveDong ? 1 : 0.28}`,
        transform: `translate(${px.toFixed(1)},${py.toFixed(1)})`,
        tabindex: "0",
        role: "button",
        "aria-label": `${cx.name} (${item.dongName}, 참고 ${cx.sale_eok}억)`,
      });
      const fillCol = isSelectedCx ? "#DC2626" : isActiveDong ? "#166549" : "#64748B";
      g.appendChild(svgEl("circle", { r: isSelectedCx ? "8" : "6", fill: fillCol, stroke: "#fff", "stroke-width": "2" }));
      g.appendChild(svgEl("text", { y: "3", "text-anchor": "middle", fill: "#fff", "font-size": "8", "font-weight": "700" }, String(item.idx + 1)));

      // Show text label ONLY when active AND (specific dong selected OR flagship complex OR selected) with collision check!
      const wantLabel = isSelectedCx || (activeDongName ? isActiveDong : item.isFlagship);
      if (wantLabel) {
        const shortName = cx.name.length > 9 ? cx.name.slice(0, 9) + "…" : cx.name;
        const lbl = `${shortName} ${Number(cx.sale_eok).toFixed(1)}억`;
        const estW = lbl.length * 6.5 + 8;
        const candidates = [
          { dx: 0, dy: -13 },
          { dx: 0, dy: 19 },
          { dx: 44, dy: -4 },
          { dx: -44, dy: -4 },
          { dx: 0, dy: -26 },
          { dx: 0, dy: 31 },
        ];
        let chosen = null;
        for (let ci = 0; ci < candidates.length; ci++) {
          const cand = candidates[ci];
          const lx = Math.max(estW / 2 + 4, Math.min(W - estW / 2 - 4, px + cand.dx));
          const ly = Math.max(12, Math.min(H - 6, py + cand.dy));
          const box = { x: lx - estW / 2, y: ly - 10, w: estW, h: 13 };
          if (!placedLbls.some((b) => rectsOverlap(b, box))) {
            chosen = { dx: lx - px, dy: ly - py, box };
            break;
          }
        }
        if (chosen || isSelectedCx) {
          const cPos = chosen || { dx: 0, dy: -13, box: { x: px - 30, y: py - 23, w: 60, h: 13 } };
          placedLbls.push(cPos.box);
          g.appendChild(
            svgEl("text", {
              x: cPos.dx.toFixed(1),
              y: cPos.dy.toFixed(1),
              "text-anchor": "middle",
              class: "re-station-label",
              "font-size": "9.5",
            }, lbl)
          );
        }
      }

      g.appendChild(svgEl("title", null, `${cx.name} (${item.dongName}) · 참고 ${cx.sale_eok}억 / 전세 ${cx.jeonse_eok}억 · ${cx.station}`));
      const onPickCx = (ev) => {
        if (ev && ev.stopPropagation) ev.stopPropagation();
        selectDongInDrawer(detail, seoulDongPolys, item.dongName, cx.name, true);
      };
      g.addEventListener("click", onPickCx);
      g.addEventListener("keydown", (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); onPickCx(ev); } });
      gInner.appendChild(g);
    });

    svg.appendChild(gInner);
    container.appendChild(svg);
  }

  function renderDongComplexCards(cardsBox, detail, seoulDongPolys, activeDongName, highlightComplexName, scrollToCard) {
    const dongs = detail.dongs || [];
    const targetDongs = activeDongName ? dongs.filter((d) => d.name === activeDongName) : dongs;
    if (!targetDongs.length) {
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
        const verd = budgetVerdict(cx.sale_eok);
        const isHi = highlightComplexName && cx.name === highlightComplexName;
        const naverQ = encodeURIComponent(`${detail.name} ${cx.name} 아파트 시세 실거래`);
        const yrBadge = cx.pre_completion ? `${esc(cx.year)}년 입주예정` : `${esc(cx.year)}년 준공`;
        html += `
          <div class="re-complex-card${isHi ? " highlighted" : ""}" data-complex-name="${esc(cx.name)}" data-complex-dong="${esc(d.name)}" tabindex="0" role="button" aria-label="${esc(cx.name)} 지도 핀 강조">
            <div class="re-complex-top">
              <div>
                <span class="re-complex-name">${esc(cx.name)}</span>
                <span class="muted" style="font-size:11.5px;margin-left:6px;">${Number(cx.households).toLocaleString()}세대 · ${yrBadge}</span>
              </div>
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
            <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:6px;font-size:12px;">
              <span class="muted">${esc(cx.note)}</span>
              <a href="https://search.naver.com/search.naver?query=${naverQ}" target="_blank" rel="noopener noreferrer" style="font-weight:660;white-space:nowrap;" data-ext-link="1">네이버 검색 ↗</a>
            </div>
          </div>
        `;
      });
      html += `</div></div>`;
    });
    cardsBox.innerHTML = html;

    // P2-03: 양방향 선택 — 단지 카드를 클릭하면 미니맵의 해당 단지 핀도 강조!
    cardsBox.querySelectorAll(".re-complex-card").forEach((card) => {
      const onSelectCard = (ev) => {
        if (ev.target && ev.target.closest("[data-ext-link]")) return;
        const cname = card.getAttribute("data-complex-name");
        const dname = card.getAttribute("data-complex-dong");
        if (cname) selectDongInDrawer(detail, seoulDongPolys, activeDongName || dname, cname, false);
      };
      card.addEventListener("click", onSelectCard);
      card.addEventListener("keydown", (ev) => {
        if (ev.key === "Enter" || ev.key === " ") {
          ev.preventDefault();
          onSelectCard(ev);
        }
      });
    });

    if (highlightComplexName && scrollToCard) {
      const target = cardsBox.querySelector(`[data-complex-name="${CSS.escape(highlightComplexName)}"]`);
      if (target) target.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  }

  function selectDongInDrawer(detail, seoulDongPolys, dongName, complexName, scrollToCard) {
    state.selectedDongName = dongName;
    state.selectedComplexName = complexName || null;
    const tabsBox = document.getElementById("re-drawer-dong-tabs");
    if (tabsBox) {
      tabsBox.querySelectorAll(".re-dong-tab").forEach((btn) => {
        const dn = btn.getAttribute("data-dong") || "";
        btn.classList.toggle("active", dn === (dongName || ""));
      });
    }
    const mmBox = document.getElementById("re-drawer-minimap");
    if (mmBox) renderDongMinimap(mmBox, detail, seoulDongPolys, dongName);
    const cardsBox = document.getElementById("re-drawer-complex-cards");
    if (cardsBox) renderDongComplexCards(cardsBox, detail, seoulDongPolys, dongName, complexName, Boolean(scrollToCard));
  }

  async function openRegionDrawer(kbCode, presetDong, presetComplex, triggerEl) {
    const drawer = document.getElementById("re-drawer");
    const veil = document.getElementById("re-drawer-veil");
    const head = document.getElementById("re-drawer-head");
    const body = document.getElementById("re-drawer-body");
    if (!drawer || !body || !head) return;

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
    state.lastFocusTrigger = triggerEl || document.activeElement;

    state.selectedKb = kbCode;
    state.selectedDongName = presetDong || null;
    state.selectedComplexName = presetComplex || null;
    repaintChoropleth();

    // 로딩 중에도 고정 닫기 버튼 제공 (P1-06)
    const quickName = (state.regionsByCode[kbCode] && state.regionsByCode[kbCode].name) || "지역 상세";
    head.innerHTML = `
      <div><h2 style="margin:0;font-size:1.22rem;">${esc(quickName)}</h2></div>
      <button type="button" class="icon-btn" id="re-drawer-close" aria-label="상세 닫기" style="height:34px;width:34px;justify-content:center;padding:0;">✕</button>
    `;
    const initClose = document.getElementById("re-drawer-close");
    if (initClose) initClose.addEventListener("click", closeRegionDrawer);

    drawer.hidden = false;
    if (veil) veil.hidden = false;
    requestAnimationFrame(() => drawer.classList.add("open"));
    body.innerHTML = '<div class="muted" style="padding:24px;text-align:center;">구·동 및 대표 아파트 단지 데이터를 불러오는 중…</div>';

    let detail = null, seoulDongsMap = null;
    try {
      const res = await Promise.all([
        loadRegionDetail(kbCode, ctrl.signal),
        ensureSeoulDongs(ctrl.signal),
        ensureGeoLoaded(),
      ]);
      detail = res[0];
      seoulDongsMap = res[1];
    } catch (err) {
      if (err && err.name === "AbortError") return;
      if (mySeq !== state.drawerReqSeq) return;
      body.innerHTML = `
        <div style="padding:24px;text-align:center;display:grid;gap:10px;justify-items:center;">
          <div class="muted">상세 데이터를 불러오지 못했습니다.</div>
          <button type="button" class="re-pill active" id="re-drawer-retry">다시 시도</button>
        </div>
      `;
      const rb = document.getElementById("re-drawer-retry");
      if (rb) rb.addEventListener("click", () => openRegionDrawer(kbCode, presetDong, presetComplex, state.lastFocusTrigger));
      return;
    }

    if (mySeq !== state.drawerReqSeq) return;
    if (!detail) {
      body.innerHTML = '<div class="muted" style="padding:24px;">해당 지역 상세 데이터를 찾지 못했습니다.</div>';
      return;
    }

    const seoulPolys = seoulDongsMap ? seoulDongsMap[kbCode] || null : null;
    const verd = budgetVerdict(detail.sale_eok);
    const wowCls = detail.wow_sale_pct > 0 ? "up" : detail.wow_sale_pct < 0 ? "down" : "muted";
    const jWowCls = detail.wow_jeonse_pct > 0 ? "up" : detail.wow_jeonse_pct < 0 ? "down" : "muted";
    const regBadgeCls = detail.reg_status === "non_regulated" ? "re-badge-live" : "re-badge-inbox";
    const regShort = detail.reg_status === "regulated" ? "규제지역(LTV 40%)" : detail.reg_status === "partial" ? "일부 규제(동탄구)" : "비규제(LTV 70%)";

    // P1-09: 예산 내 등록 단지 개수 계산
    const allCxs = (detail.dongs || []).flatMap((d) => d.complexes || []);
    const fitCount = (state.budgetEok !== null && state.budgetEok > 0)
      ? allCxs.filter((c) => Number(c.sale_eok) <= state.budgetEok).length
      : 0;

    head.innerHTML = `
      <div>
        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:5px;margin-bottom:4px;">
          <span class="re-badge re-badge-live">${esc(detail.sido)} · ${esc(detail.zone)}</span>
          <span class="re-badge ${regBadgeCls}">${esc(regShort)}</span>
          <span class="re-badge">${esc(detail.signal_label)} (${esc(detail.signal_score)}/5)</span>
        </div>
        <h2 style="margin:0;font-size:1.3rem;">${esc(detail.name)}</h2>
        <div class="muted" style="font-size:11.5px;margin-top:2px;line-height:1.4;">${esc(detail.regulation)}</div>
      </div>
      <div style="display:flex;align-items:center;gap:5px;flex-shrink:0;">
        <a class="icon-btn" href="${esc(detail.naver_land_url)}" target="_blank" rel="noopener noreferrer" style="height:34px;font-size:12px;">네이버 지도 ↗</a>
        <button type="button" class="icon-btn" id="re-drawer-close" aria-label="상세 닫기" style="height:34px;width:34px;justify-content:center;padding:0;">✕</button>
      </div>
    `;
    const closeBtn = document.getElementById("re-drawer-close");
    if (closeBtn) {
      closeBtn.addEventListener("click", closeRegionDrawer);
      closeBtn.focus();
    }

    const linesHtml = (detail.lines || []).map((l) => `<span class="re-badge">🚇 ${esc(l)}</span>`).join("");
    const hwHtml = (detail.highways || []).map((h) => `<span class="re-badge">🛣️ ${esc(h)}</span>`).join("");
    const brHtml = (detail.bridges || []).slice(0, 4).map((b) => `<span class="re-badge">🌉 ${esc(b)}</span>`).join("");

    const dongs = detail.dongs || [];
    const dongTabsHtml =
      `<button type="button" class="re-dong-tab${!presetDong ? " active" : ""}" data-dong="">전체 대표 동 (${dongs.length})</button>` +
      dongs
        .map(
          (d) =>
            `<button type="button" class="re-dong-tab${presetDong === d.name ? " active" : ""}" data-dong="${esc(d.name)}">${esc(d.name)} · ${Number(d.sale_eok).toFixed(1)}억</button>`
        )
        .join("");

    const y1Txt = detail.y1_sale_pct == null ? "—" : `${detail.y1_sale_pct > 0 ? "+" : ""}${Number(detail.y1_sale_pct).toFixed(1)}%`;
    const m1Txt = detail.m1_sale_pct == null ? "—" : `${detail.m1_sale_pct > 0 ? "+" : ""}${Number(detail.m1_sale_pct).toFixed(2)}%`;
    const ddTxt = detail.dd_2y_pct == null ? "—" : `${Number(detail.dd_2y_pct).toFixed(1)}%`;

    body.innerHTML = `
      <div class="re-kpi-grid">
        <div class="re-kpi">
          <div class="re-kpi-label">84㎡ 지역 추정 참고가 (${esc(detail.price_ref_date || "2026-12")})</div>
          <div class="re-kpi-val">${Number(detail.sale_eok).toFixed(2)}억</div>
          <div class="re-kpi-sub">평당 약 ${Number(detail.pyeong_man).toLocaleString()}만 · <span class="${wowCls}">KB 주간 ${detail.wow_sale_pct > 0 ? "+" : ""}${Number(detail.wow_sale_pct).toFixed(2)}%</span></div>
        </div>
        <div class="re-kpi">
          <div class="re-kpi-label">전세 참고 · 비율 · 갭</div>
          <div class="re-kpi-val">${Number(detail.jeonse_eok).toFixed(2)}억 <span style="font-size:.88rem;font-weight:650;">(${Number(detail.jeonse_ratio).toFixed(1)}%)</span></div>
          <div class="re-kpi-sub">갭 ${Number(detail.gap_eok).toFixed(1)}억 · <span class="${jWowCls}">KB 전세 ${detail.wow_jeonse_pct > 0 ? "+" : ""}${Number(detail.wow_jeonse_pct).toFixed(2)}%</span></div>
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
          <div class="muted" style="font-size:11px;margin-top:4px;">예산 내 대표 단지: <strong>${fitCount}/${allCxs.length}곳</strong></div>
        </div>
      </div>

      <div style="border:1px solid var(--line);border-radius:12px;padding:12px 14px;background:var(--surface-2);">
        <div style="font-size:12px;font-weight:720;margin-bottom:4px;">💡 초보자 입지 한줄 요약</div>
        <div style="font-size:13px;line-height:1.52;color:var(--ink-2);">${esc(detail.beginner_tip)}</div>
        <div style="display:flex;flex-wrap:wrap;gap:5px;margin-top:9px;">${linesHtml}${hwHtml}${brHtml}</div>
      </div>

      <div>
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:6px;">
          <strong style="font-size:.96rem;">🗺️ 대표 동·생활권 지도 &amp; 큐레이션 단지 (${allCxs.length}개)</strong>
          <span class="muted" style="font-size:11.5px;">동·핀·카드 상호 연동</span>
        </div>
        <div class="re-dong-minimap-box" id="re-drawer-minimap"></div>
        <div class="re-dong-tabs" id="re-drawer-dong-tabs" style="margin-top:9px;">${dongTabsHtml}</div>
      </div>

      <div id="re-drawer-complex-cards" style="display:grid;gap:10px;"></div>

      <div style="border:1px solid var(--line);border-radius:12px;padding:12px 14px;background:var(--surface-2);">
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:6px;">
          <strong style="font-size:.92rem;">📈 KB부동산 실측 52주 매매·전세 지수</strong>
          <span style="font-size:11.5px;"><span style="color:#DC2626;font-weight:700;">— 매매</span> · <span style="color:#2563EB;font-weight:700;">-- 전세</span></span>
        </div>
        ${render52wTrendSvg(detail)}
      </div>

      <div class="muted" style="font-size:11.5px;line-height:1.48;">
        ※ 주간 변동률·52주 시계열은 KB부동산 데이터허브 실측 지수이며, 구·동·단지별 84㎡ 가격은 기준일(${esc(detail.price_ref_date || "2026-12")}) 큐레이션 기준가에 KB 최근 4주 변동률(±8% 상한)을 연동한 <strong>입문 참고가</strong>입니다. 실제 매수·전세 계약 전 네이버 부동산·국토부 실거래가 공개시스템에서 동·층·향별 시세를 직접 확인하세요.
      </div>
    `;

    const tabsBox = document.getElementById("re-drawer-dong-tabs");
    if (tabsBox) {
      tabsBox.querySelectorAll(".re-dong-tab").forEach((btn) => {
        btn.addEventListener("click", () => {
          const dn = btn.getAttribute("data-dong") || null;
          selectDongInDrawer(detail, seoulPolys, dn, null, false);
        });
      });
    }

    selectDongInDrawer(detail, seoulPolys, presetDong || null, presetComplex || null, Boolean(presetComplex));

    // P0-03: 지역 선택 시 시뮬레이터 규제지역 LTV 안내 동기화 이벤트 발송
    window.dispatchEvent(new CustomEvent("re-region-selected", { detail }));
  }

  function closeRegionDrawer() {
    if (state.drawerAbort) {
      try { state.drawerAbort.abort(); } catch (_) {}
      state.drawerAbort = null;
    }
    const drawer = document.getElementById("re-drawer");
    const veil = document.getElementById("re-drawer-veil");
    if (drawer) {
      drawer.classList.remove("open");
      if (state.drawerCloseTimer) clearTimeout(state.drawerCloseTimer);
      state.drawerCloseTimer = setTimeout(() => {
        drawer.hidden = true;
        state.drawerCloseTimer = null;
      }, 190);
    }
    if (veil) veil.hidden = true;
    if (state.lastFocusTrigger && typeof state.lastFocusTrigger.focus === "function") {
      try { state.lastFocusTrigger.focus(); } catch (_) {}
    }
    state.lastFocusTrigger = null;
  }

  window.openReRegionDrawer = openRegionDrawer;
  window.closeReRegionDrawer = closeRegionDrawer;
  window.updateReMapBudget = function (budgetEok, switchToBudgetMode) {
    // P0-05: 0원 및 null 정확 보존!
    if (budgetEok === null || budgetEok === undefined || !Number.isFinite(Number(budgetEok))) {
      state.budgetEok = null;
    } else {
      state.budgetEok = Math.max(0, Number(budgetEok));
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

  function buildSearchEntries() {
    const entries = [];
    // 1. 67개 구·시
    (state.regionsList || []).forEach((r) => {
      entries.push({
        kind: r.sido === "서울" ? "서울 구" : "경기 시·구",
        label: r.name,
        sub: `추정 ${Number(r.sale_eok).toFixed(1)}억 · 주간 ${r.wow_sale_pct > 0 ? "+" : ""}${Number(r.wow_sale_pct).toFixed(2)}%`,
        kb: r.kb_code,
        dong: null,
        complex: null,
      });
    });
    // 2. P1-05: 117개 전체 동 + 211개 전체 아파트 단지 (regions.json search_entries 사용!)
    (state.searchEntriesFromApi || []).forEach((e) => {
      entries.push(e);
    });
    // 3. 14개 지하철·GTX 노선 역 ('서울역역' 중복 제거!)
    if (state.geo && state.geo.subway_lines) {
      const seenSt = new Set();
      state.geo.subway_lines.forEach((line) => {
        (line.stations || []).forEach((st) => {
          const rawName = String(st[0] || "");
          const key = `${rawName}_${line.name}`;
          if (seenSt.has(key)) return;
          seenSt.add(key);
          const disp = rawName.endsWith("역") || rawName.indexOf("(") >= 0 ? rawName : `${rawName}역`;
          entries.push({
            kind: line.name,
            label: disp,
            sub: "지하철·GTX 위치로 이동",
            lon: st[1],
            lat: st[2],
            lineId: line.id,
          });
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

  function renderMap() {
    const svg = document.getElementById("re-map-svg");
    if (!svg || !state.geo) return;
    svg.innerHTML = "";
    state.proj = makeProjector(state.geo.meta.bounds_all);
    const proj = state.proj;

    gViewport = svgEl("g", { id: "re-viewport" });
    gRegions = svgEl("g", { id: "re-g-regions" });
    gRivers = svgEl("g", { id: "re-g-rivers" });
    gHighways = svgEl("g", { id: "re-g-highways" });
    gSubway = svgEl("g", { id: "re-g-subway" });
    gBridges = svgEl("g", { id: "re-g-bridges" });
    gLandmarks = svgEl("g", { id: "re-g-landmarks" });
    gLabels = svgEl("g", { id: "re-g-labels" });

    const sortedRegions = state.geo.regions.slice().sort((a, b) => (a.sido === "서울" ? 1 : 0) - (b.sido === "서울" ? 1 : 0));
    const tooltip = document.getElementById("re-map-tooltip");
    const stage = document.getElementById("re-map-stage");

    sortedRegions.forEach((r) => {
      const regData = state.regionsByCode[r.kb_code];
      const p = svgEl("path", {
        d: polyToD(r.polys, proj),
        class: "re-region-path",
        fill: colorForRegion(regData),
        "data-kb": r.kb_code,
        tabindex: "0",
        role: "button",
        "aria-label": `${r.name} 상세 보기`,
      });
      p.addEventListener("mouseenter", () => {
        if (!tooltip || !regData) return;
        const w = Number(regData.wow_sale_pct || 0);
        const rTag = regData.reg_status === "regulated" ? "규제" : regData.reg_status === "partial" ? "일부규제" : "비규제";
        tooltip.innerHTML = `
          <div style="font-weight:760;margin-bottom:3px;">${esc(regData.name)} <span class="muted" style="font-weight:500;">(${esc(regData.zone)} · ${esc(rTag)})</span></div>
          <div>추정 <strong>${Number(regData.sale_eok).toFixed(1)}억</strong> · 전세 <strong>${Number(regData.jeonse_eok).toFixed(1)}억</strong> (${Number(regData.jeonse_ratio).toFixed(0)}%)</div>
          <div>KB 주간 <strong class="${w > 0 ? "up" : w < 0 ? "down" : ""}">${w > 0 ? "+" : ""}${w.toFixed(2)}%</strong> · 대표 동 ${esc(regData.dong_count)} · 단지 ${esc(regData.complex_count)}</div>
          <div class="muted" style="font-size:11px;margin-top:3px;">클릭 시 동별·대표 아파트 단지 확장 ↗</div>
        `;
        tooltip.hidden = false;
      });
      p.addEventListener("mousemove", (ev) => {
        if (!tooltip || !stage || tooltip.hidden) return;
        const rect = stage.getBoundingClientRect();
        let lx = ev.clientX - rect.left + 14;
        let ly = ev.clientY - rect.top + 14;
        if (lx + 225 > rect.width) lx = Math.max(8, ev.clientX - rect.left - 230);
        if (ly + 105 > rect.height) ly = Math.max(8, ev.clientY - rect.top - 110);
        tooltip.style.left = lx + "px";
        tooltip.style.top = ly + "px";
      });
      p.addEventListener("mouseleave", () => { if (tooltip) tooltip.hidden = true; });
      p.addEventListener("click", (ev) => {
        if (svg.getAttribute("data-dragging") === "1") return;
        ev.stopPropagation();
        openRegionDrawer(r.kb_code, null, null, p);
      });
      p.addEventListener("keydown", (ev) => {
        if (ev.key === "Enter" || ev.key === " ") {
          ev.preventDefault();
          openRegionDrawer(r.kb_code, null, null, p);
        }
      });
      gRegions.appendChild(p);

      const cPt = proj(r.centroid[0], r.centroid[1]);
      const lg = svgEl("g", {
        "data-kb": r.kb_code,
        "data-sido": r.sido,
        "data-mx": cPt[0].toFixed(1),
        "data-my": cPt[1].toFixed(1),
      });
      lg.appendChild(svgEl("text", { x: cPt[0].toFixed(1), y: cPt[1].toFixed(1), class: "re-label-region" }, r.short));
      lg.appendChild(svgEl("text", { x: cPt[0].toFixed(1), y: cPt[1].toFixed(1), dy: "11", class: "re-label-val" }, labelValueText(regData)));
      gLabels.appendChild(lg);
    });

    (state.geo.rivers || []).forEach((rv) => {
      const d = lineToD(rv.coords, proj);
      gRivers.appendChild(svgEl("path", { d, class: "re-river-halo", "stroke-width": String(rv.width * 1.9) }));
      gRivers.appendChild(svgEl("path", { d, class: "re-river-core", "stroke-width": String(rv.width) }));
    });

    (state.geo.highways || []).forEach((hw) => {
      const d = lineToD(hw.coords, proj);
      gHighways.appendChild(svgEl("path", { d, class: "re-hw-line", stroke: hw.color, "stroke-width": "2" }));
      const mid = hw.coords[Math.floor(hw.coords.length / 2)];
      if (mid) {
        const pt = proj(mid[0], mid[1]);
        gHighways.appendChild(
          svgEl("text", {
            x: pt[0].toFixed(1),
            y: (pt[1] - 3).toFixed(1),
            fill: hw.color,
            "font-weight": "700",
            "text-anchor": "middle",
            "paint-order": "stroke",
            stroke: "#fff",
            "stroke-width": "2.5",
            "pointer-events": "none",
          }, hw.short)
        );
      }
    });

    const MAJOR_STATIONS = new Set([
      "강남", "잠실", "여의도", "광화문", "서울역", "용산", "홍대입구", "왕십리", "신도림", "고속터미널",
      "삼성", "판교", "정자", "광교중앙", "동탄", "수원", "창동", "노원", "연신내", "킨텍스", "운정중앙",
      "미사", "구리", "다산", "별내", "철산", "부천시청", "정부과천청사", "인덕원", "평촌", "마곡나루", "김포공항",
    ]);
    (state.geo.subway_lines || []).forEach((line) => {
      const lg = svgEl("g", { "data-line-id": line.id });
      const coords = (line.stations || []).map((s) => [s[1], s[2]]);
      lg.appendChild(svgEl("path", { d: lineToD(coords, proj), class: "re-sub-line", stroke: line.color, "stroke-width": "2.2" }));
      (line.stations || []).forEach((st) => {
        const pt = proj(st[1], st[2]);
        const dot = svgEl("circle", { cx: pt[0].toFixed(1), cy: pt[1].toFixed(1), r: "2.8", class: "re-station-dot", stroke: line.color });
        const disp = String(st[0]).endsWith("역") ? st[0] : `${st[0]}역`;
        dot.appendChild(svgEl("title", null, `${line.name} ${disp}`));
        lg.appendChild(dot);
        lg.appendChild(
          svgEl("text", {
            x: (pt[0] + 3.5).toFixed(1),
            y: (pt[1] - 2.5).toFixed(1),
            class: "re-station-label",
            "data-major": MAJOR_STATIONS.has(st[0]) ? "1" : "0",
          }, st[0])
        );
      });
      gSubway.appendChild(lg);
    });

    (state.geo.bridges || []).forEach((br) => {
      const pt = proj(br.lon, br.lat);
      const bg = svgEl("g", { "data-tier": String(br.tier || 2), "data-bx": pt[0].toFixed(1), "data-by": pt[1].toFixed(1) });
      bg.appendChild(svgEl("circle", { cx: pt[0].toFixed(1), cy: pt[1].toFixed(1), r: "1.8", fill: "#1D4ED8", stroke: "#fff", "stroke-width": "0.8" }));
      bg.appendChild(svgEl("text", { x: pt[0].toFixed(1), y: (pt[1] - 3.5).toFixed(1), class: "re-bridge-tag" }, br.name));
      gBridges.appendChild(bg);
    });

    (state.geo.landmarks || []).forEach((lm) => {
      const pt = proj(lm.lon, lm.lat);
      const lg = svgEl("g", {
        class: "re-lm-group",
        "data-kind": lm.kind,
        "data-x": pt[0].toFixed(1),
        "data-y": pt[1].toFixed(1),
        tabindex: "0",
        role: "button",
        "aria-label": `${lm.name} 지역 보기`,
      });
      const col = lm.kind === "job" ? "#B45309" : "#0F766E";
      lg.appendChild(svgEl("circle", { r: "5.5", fill: col, stroke: "#FFFBEB", "stroke-width": "1.8" }));
      lg.appendChild(svgEl("text", { y: "2.5", "text-anchor": "middle", fill: "#fff", "font-size": "6.5", "font-weight": "700" }, lm.kind === "job" ? "업" : "★"));
      lg.appendChild(svgEl("text", { y: "-8", class: "re-lm-label" }, lm.name));
      lg.appendChild(svgEl("title", null, `${lm.name} — ${lm.desc}`));
      const onPickLm = (ev) => {
        if (ev && ev.stopPropagation) ev.stopPropagation();
        if (lm.kb) openRegionDrawer(lm.kb, null, null, lg);
      };
      lg.addEventListener("click", onPickLm);
      lg.addEventListener("keydown", (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); onPickLm(ev); } });
      gLandmarks.appendChild(lg);
    });

    gViewport.appendChild(gRegions);
    gViewport.appendChild(gRivers);
    gViewport.appendChild(gHighways);
    gViewport.appendChild(gSubway);
    gViewport.appendChild(gBridges);
    gViewport.appendChild(gLandmarks);
    gViewport.appendChild(gLabels);
    svg.appendChild(gViewport);

    fitBounds([126.68, 37.24, 127.32, 37.76], 0.94);
    repaintChoropleth();

    // P2-02: getScreenCTM().inverse() 기반 정밀 패닝/줌 + pointercancel 지원
    let dragging = false, moved = false, startPt = [0, 0], stx = 0, sty = 0;
    svg.addEventListener("pointerdown", (ev) => {
      if (ev.button !== 0 && ev.pointerType === "mouse") return;
      dragging = true;
      moved = false;
      startPt = svgPointFromClient(svg, ev.clientX, ev.clientY);
      stx = state.tx;
      sty = state.ty;
      svg.setAttribute("data-dragging", "0");
    });
    window.addEventListener("pointermove", (ev) => {
      if (!dragging) return;
      const curPt = svgPointFromClient(svg, ev.clientX, ev.clientY);
      const dx = curPt[0] - startPt[0];
      const dy = curPt[1] - startPt[1];
      if (Math.hypot(dx, dy) > 3.5) {
        moved = true;
        svg.setAttribute("data-dragging", "1");
      }
      state.tx = stx + dx;
      state.ty = sty + dy;
      applyTransform();
    });
    const endDrag = () => {
      dragging = false;
      if (moved) setTimeout(() => svg.setAttribute("data-dragging", "0"), 40);
    };
    window.addEventListener("pointerup", endDrag);
    window.addEventListener("pointercancel", endDrag);

    svg.addEventListener("wheel", (ev) => {
      ev.preventDefault();
      const [mx, my] = svgPointFromClient(svg, ev.clientX, ev.clientY);
      const factor = ev.deltaY < 0 ? 1.18 : 1 / 1.18;
      const nk = Math.max(0.8, Math.min(9.5, state.k * factor));
      state.tx = mx - ((mx - state.tx) / state.k) * nk;
      state.ty = my - ((my - state.ty) / state.k) * nk;
      state.k = nk;
      applyTransform();
    }, { passive: false });
  }

  function wireControls() {
    document.querySelectorAll("[data-re-mode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.colorMode = btn.getAttribute("data-re-mode") || "wow";
        document.querySelectorAll("[data-re-mode]").forEach((b) => {
          const act = b === btn;
          b.classList.toggle("active", act);
          b.setAttribute("aria-pressed", act ? "true" : "false");
        });
        repaintChoropleth();
      });
    });

    document.querySelectorAll("[data-re-layer]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const key = btn.getAttribute("data-re-layer");
        if (!key || !(key in state.layers)) return;
        state.layers[key] = !state.layers[key];
        btn.classList.toggle("active", state.layers[key]);
        btn.setAttribute("aria-pressed", state.layers[key] ? "true" : "false");
        if (key === "subway") {
          const sb = document.getElementById("re-subway-bar");
          if (sb) sb.hidden = !state.layers.subway;
          syncSubwayButtonsUi();
        }
        updateProgressiveDetails();
      });
    });

    const subBar = document.getElementById("re-subway-bar");
    if (subBar && state.geo) {
      subBar.innerHTML =
        '<span class="muted" style="font-size:11.5px;font-weight:680;margin-right:4px;">노선 선택:</span>' +
        '<button type="button" class="re-line-chip active" data-sub-all="1">전체 켜기</button>' +
        (state.geo.subway_lines || [])
          .map((l) => {
            const act = state.activeLines.has(l.id);
            return `<button type="button" class="re-line-chip${act ? " active" : ""}" data-sub-line="${esc(l.id)}"><span class="re-line-swatch" style="background:${esc(l.color)}"></span>${esc(l.name)}</button>`;
          })
          .join("");
      subBar.querySelectorAll("[data-sub-line]").forEach((btn) => {
        btn.addEventListener("click", () => {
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
          const allIds = (state.geo.subway_lines || []).map((l) => l.id);
          const turnOn = state.activeLines.size < allIds.length;
          state.activeLines = new Set(turnOn ? allIds : []);
          syncSubwayButtonsUi();
          updateProgressiveDetails();
        });
      }
      syncSubwayButtonsUi();
    }

    const PRESETS = {
      capital: [126.68, 37.24, 127.32, 37.76],
      all: state.geo ? state.geo.meta.bounds_all : [126.35, 36.89, 127.85, 38.28],
      seoul: state.geo ? state.geo.meta.bounds_seoul : [126.76, 37.42, 127.19, 37.70],
      south: [126.90, 37.16, 127.24, 37.55],
      north: [126.72, 37.53, 127.20, 37.78],
      west: [126.68, 37.36, 126.99, 37.65],
    };
    document.querySelectorAll("[data-re-preset]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const key = btn.getAttribute("data-re-preset");
        if (PRESETS[key]) fitBounds(PRESETS[key], 0.92);
      });
    });

    const zIn = document.getElementById("re-zoom-in");
    const zOut = document.getElementById("re-zoom-out");
    const zHome = document.getElementById("re-zoom-home");
    function zoomBy(factor) {
      const nk = Math.max(0.8, Math.min(9.5, state.k * factor));
      const cx = STAGE_W / 2, cy = STAGE_H / 2;
      state.tx = cx - ((cx - state.tx) / state.k) * nk;
      state.ty = cy - ((cy - state.ty) / state.k) * nk;
      state.k = nk;
      applyTransform();
    }
    if (zIn) zIn.addEventListener("click", () => zoomBy(1.32));
    if (zOut) zOut.addEventListener("click", () => zoomBy(1 / 1.32));
    if (zHome) zHome.addEventListener("click", () => fitBounds(PRESETS.capital, 0.94));

    const searchInput = document.getElementById("re-map-search");
    const searchResults = document.getElementById("re-map-search-results");
    if (searchInput && searchResults) {
      const entries = buildSearchEntries();
      const norm = (s) => String(s || "").toLowerCase().replace(/\s+/g, "");
      searchInput.addEventListener("input", () => {
        const q = norm(searchInput.value);
        if (!q) {
          searchResults.hidden = true;
          return;
        }
        const hits = entries
          .filter((e) => norm(e.label).includes(q) || norm(e.sub).includes(q))
          .slice(0, 14);
        if (!hits.length) {
          searchResults.innerHTML = '<div class="muted" style="padding:10px;font-size:12px;">일치하는 구·동·대표 단지·역이 없습니다.</div>';
          searchResults.hidden = false;
          return;
        }
        searchResults.innerHTML = hits
          .map(
            (h, i) =>
              `<button type="button" class="re-search-item" data-hit="${i}"><span><strong>${esc(h.label)}</strong> <span class="muted">${esc(h.sub)}</span></span><span class="re-search-kind">${esc(h.kind)}</span></button>`
          )
          .join("");
        searchResults.hidden = false;
        searchResults.querySelectorAll("[data-hit]").forEach((btn) => {
          btn.addEventListener("click", () => {
            const h = hits[Number(btn.getAttribute("data-hit"))];
            searchResults.hidden = true;
            searchInput.value = h.label;
            if (h.kb) {
              const gr = state.geo.regions.find((x) => x.kb_code === h.kb);
              if (gr) fitBounds(gr.bbox, 0.48);
              openRegionDrawer(h.kb, h.dong, h.complex, searchInput);
            } else if (h.lon && h.lat) {
              state.layers.subway = true;
              if (h.lineId) state.activeLines.add(h.lineId);
              const subBtn = document.querySelector('[data-re-layer="subway"]');
              if (subBtn) { subBtn.classList.add("active"); subBtn.setAttribute("aria-pressed", "true"); }
              const sb = document.getElementById("re-subway-bar");
              if (sb) sb.hidden = false;
              syncSubwayButtonsUi();
              fitBounds([h.lon - 0.04, h.lat - 0.03, h.lon + 0.04, h.lat + 0.03], 0.85);
            }
          });
        });
      });
      document.addEventListener("click", (ev) => {
        if (!searchResults.contains(ev.target) && ev.target !== searchInput) {
          searchResults.hidden = true;
        }
      });
    }

    const veil = document.getElementById("re-drawer-veil");
    if (veil) veil.addEventListener("click", closeRegionDrawer);
    document.addEventListener("keydown", (ev) => {
      if (ev.key === "Escape") closeRegionDrawer();
    });

    const obs = new MutationObserver(() => repaintChoropleth());
    obs.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  }

  async function init() {
    try {
      const rIdx = await fetch("/api/re/regions.json");
      if (!rIdx.ok) throw new Error(`HTTP ${rIdx.status}`);
      const payload = await rIdx.json();
      const list = Array.isArray(payload) ? payload : (payload.items || []);
      state.releaseTag = (!Array.isArray(payload) && payload.release_tag) || "";
      state.searchEntriesFromApi = (!Array.isArray(payload) && payload.search_entries) || [];
      state.regionsList = list;
      state.regionsByCode = {};
      list.forEach((r) => { state.regionsByCode[r.kb_code] = r; });
      state.regionsReady = true;
      state.regionsError = false;
    } catch (_) {
      state.regionsReady = false;
      state.regionsError = true;
    }
    window.dispatchEvent(new CustomEvent("re-regions-loaded", { detail: { ok: state.regionsReady, count: state.regionsList.length } }));

    const mapSvg = document.getElementById("re-map-svg");
    if (mapSvg) {
      const geo = await ensureGeoLoaded();
      if (geo) {
        renderMap();
        wireControls();
      }
    } else {
      const veil = document.getElementById("re-drawer-veil");
      if (veil) veil.addEventListener("click", closeRegionDrawer);
      document.addEventListener("keydown", (ev) => {
        if (ev.key === "Escape") closeRegionDrawer();
      });
    }

    const params = new URLSearchParams(window.location.search);
    const reqKb = params.get("region");
    if (reqKb && /^\d{10}$/.test(reqKb)) {
      if (state.geo) {
        const gr = state.geo.regions.find((x) => x.kb_code === reqKb);
        if (gr) fitBounds(gr.bbox, 0.48);
      }
      openRegionDrawer(reqKb, null, null, null);
    }

    document.addEventListener("click", (ev) => {
      const btn = ev.target.closest("[data-open-re-region]");
      if (!btn) return;
      const kb = btn.getAttribute("data-open-re-region");
      if (!kb) return;
      if (document.getElementById("re-drawer")) {
        ev.preventDefault();
        openRegionDrawer(kb, null, null, btn);
      }
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
