/* re_desk.js — 2026-12 수도권 3.0%p 스트레스 DSR · LTV · 시가별 6·4·2억 한도 시뮬레이터, 스크리너, 실시간 채권 갱신 (strict CSP) */
(function () {
  "use strict";

  function esc(v) {
    return String(v == null ? "" : v)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function monthlyPayment(principalWon, annualRatePct, years) {
    if (principalWon <= 0) return 0;
    const n = Math.max(12, Math.round(years * 12));
    const r = (annualRatePct / 100) / 12;
    if (r <= 0) return principalWon / n;
    const f = Math.pow(1 + r, n);
    return (principalWon * r * f) / (f - 1);
  }

  function maxPrincipalForAnnualPayment(annualLimitWon, stressRatePct, years) {
    if (annualLimitWon <= 0) return 0;
    const mLimit = annualLimitWon / 12;
    const n = Math.max(12, Math.round(years * 12));
    const r = (stressRatePct / 100) / 12;
    if (r <= 0) return mLimit * n;
    const f = Math.pow(1 + r, n);
    return (mLimit * (f - 1)) / (r * f);
  }

  /**
   * P0-02 + P0-05: 2026-12 금융위 10·15 대책 및 가계부채 관리방안(수도권·규제지역 구입 목적 일반 은행 주담대)
   * - 수도권 스트레스 금리 하한 3.00%p (30년 만기 기준: 5년 주기형 40% +1.20%p / 5년 혼합형 80% +2.40%p / 변동형 100% +3.00%p)
   * - 일반 은행 주담대 만기 30년 이내 (20년/30년)
   * - LTV: 생애최초(수도권) 70% / 비규제 무주택 70% / 규제지역 무주택 40%
   * - 시가 구간별 주담대 총액 한도: ≤15억 6억 / 15억 초과~25억 이하 4억 / 25억 초과 2억
   * - 부대비용: 현금이 아닌 '매매가 × closingCostPct%' 연동 (기본 3.0%, 사용자 조정 가능)
   * - 15억·25억 경계 구간을 각각 정확히 풀이해 모든 제약을 동시에 만족하는 최대 매수가 선택
   */
  function computeReMortgagePlan(opts) {
    const cashEok = Number(opts.cashEok);
    const incomeMan = Number(opts.incomeMan);
    const baseRate = Number(opts.baseRate);
    const years = Math.min(30, Math.max(10, Number(opts.years || 30)));
    const loanType = String(opts.loanType || "periodic");
    const ltvMode = String(opts.ltvMode || "first");
    const otherAnnualMan = Number(opts.otherAnnualMan || 0);
    const closingPct = Number(opts.closingPct == null ? 3.0 : opts.closingPct);

    if (
      !Number.isFinite(cashEok) || cashEok < 0 || cashEok > 500 ||
      !Number.isFinite(incomeMan) || incomeMan <= 0 || incomeMan > 500000 ||
      !Number.isFinite(baseRate) || baseRate < 1.0 || baseRate > 15.0 ||
      !Number.isFinite(otherAnnualMan) || otherAnnualMan < 0 ||
      !Number.isFinite(closingPct) || closingPct < 0 || closingPct > 15.0
    ) {
      return { valid: false, error: "보유 현금(0 이상)·연소득(1만 원 이상)·금리(1~15%)·부대비용(0~15%)을 올바르게 입력해 주세요." };
    }

    const stressBasePp = 3.00;
    const stressFactor = loanType === "periodic" ? 0.40 : loanType === "mixed" ? 0.80 : 1.00;
    const stressAddon = Math.round(stressBasePp * stressFactor * 100) / 100;
    const stressRate = baseRate + stressAddon;

    const dsrAnnualCapWon = Math.max(0, incomeMan * 10000 * 0.40 - otherAnnualMan * 10000);
    const maxLoanDsrWon = maxPrincipalForAnnualPayment(dsrAnnualCapWon, stressRate, years);

    const ltvRatio = ltvMode === "regulated" ? 0.40 : 0.70; // 생애최초(수도권) 70%, 비규제 무주택 70%, 규제 무주택 40%
    const cashWon = cashEok * 1e8;
    const cFrac = closingPct / 100.0; // 집값 연동 부대비용 비율

    // 시가 구간별 총액 상한 (구간별 정확한 해를 구해 최댓값 채택)
    const tiers = [
      { minH: 0, maxH: 15e8, capWon: 6e8, label: "15억 이하(최대 6억)" },
      { minH: 15e8, maxH: 25e8, capWon: 4e8, label: "15~25억(최대 4억)" },
      { minH: 25e8, maxH: Infinity, capWon: 2e8, label: "25억 초과(최대 2억)" },
    ];

    let bestHouseWon = 0;
    let bestLoanWon = 0;
    let bestTierLabel = tiers[0].label;

    for (let i = 0; i < tiers.length; i++) {
      const t = tiers[i];
      // 구간 내 대출 상한 = min(maxLoanDsrWon, t.capWon, H * ltvRatio)
      // 제약: H * (1 + cFrac) - L <= cashWon
      // Case A: L = H * ltvRatio (LTV가 바인딩) -> H <= cashWon / (1 + cFrac - ltvRatio)
      const hLtvBound = cashWon / Math.max(0.05, 1 + cFrac - ltvRatio);
      // Case B: L = min(maxLoanDsrWon, t.capWon) (정액 상한이 바인딩) -> H <= (cashWon + L_fixed) / (1 + cFrac)
      const fixedLoanCap = Math.min(maxLoanDsrWon, t.capWon);
      const hFixedBound = (cashWon + fixedLoanCap) / (1 + cFrac);
      let hCand = Math.min(hLtvBound, hFixedBound, t.maxH);
      if (i > 0 && hCand <= t.minH) continue;
      if (hCand < 0) hCand = 0;

      const loanNeeded = Math.max(0, hCand * (1 + cFrac) - cashWon);
      const loanAllowed = Math.min(hCand * ltvRatio, fixedLoanCap);
      const actualLoan = Math.min(loanNeeded, loanAllowed);
      // Verify exact affordability
      const maxHouseWithLoan = (cashWon + actualLoan) / (1 + cFrac);
      const finalH = Math.min(hCand, maxHouseWithLoan);
      if (finalH > bestHouseWon && (i === 0 || finalH > t.minH)) {
        bestHouseWon = finalH;
        bestLoanWon = Math.min(finalH * ltvRatio, fixedLoanCap, Math.max(0, finalH * (1 + cFrac) - cashWon));
        bestTierLabel = t.label;
      }
    }

    const closingWon = bestHouseWon * cFrac;
    const newMonthlyMan = Math.round(monthlyPayment(bestLoanWon, baseRate, years) / 10000);
    const otherMonthlyMan = Math.round(otherAnnualMan / 12);
    const totalMonthlyMan = newMonthlyMan + otherMonthlyMan;
    const monthlyIncomeMan = incomeMan / 12;
    const newBurdenPct = monthlyIncomeMan > 0 ? Math.round((newMonthlyMan / monthlyIncomeMan) * 100) : 0;
    const totalBurdenPct = monthlyIncomeMan > 0 ? Math.round((totalMonthlyMan / monthlyIncomeMan) * 100) : 0;

    return {
      valid: true,
      maxBudgetEok: bestHouseWon / 1e8,
      actualLoanEok: bestLoanWon / 1e8,
      closingEok: closingWon / 1e8,
      closingPct,
      stressRate,
      stressAddon,
      baseRate,
      ltvPct: Math.round(ltvRatio * 100),
      tierLabel: bestTierLabel,
      newMonthlyMan,
      otherMonthlyMan,
      totalMonthlyMan,
      newBurdenPct,
      totalBurdenPct,
      years,
    };
  }

  window.computeReMortgagePlan = computeReMortgagePlan;

  function initLoanSimulator() {
    const cashEl = document.getElementById("sim-cash");
    const incEl = document.getElementById("sim-income");
    const rateEl = document.getElementById("sim-rate");
    const termEl = document.getElementById("sim-term");
    const typeEl = document.getElementById("sim-loan-type");
    const ltvEl = document.getElementById("sim-ltv-mode");
    const otherEl = document.getElementById("sim-other-debt");
    const closingEl = document.getElementById("sim-closing-pct");
    if (!cashEl || !incEl || !rateEl) return;

    function recalc(applyToMapMode) {
      const rawCash = cashEl.value.trim();
      const rawInc = incEl.value.trim();
      const rawRate = rateEl.value.trim();
      const rawOther = otherEl ? otherEl.value.trim() : "0";
      const rawClosing = closingEl ? closingEl.value.trim() : "3.0";

      const setTxt = (id, t) => {
        const el = document.getElementById(id);
        if (el) el.textContent = t;
      };

      if (rawCash === "" || rawInc === "" || rawRate === "") {
        setTxt("sim-out-budget", "입력 확인 필요");
        setTxt("sim-out-loan", "—");
        setTxt("sim-out-monthly", "—");
        setTxt("sim-out-stress", "보유 현금(0 이상), 연소득, 예상 금리를 모두 입력해 주세요.");
        if (typeof window.updateReMapBudget === "function") window.updateReMapBudget(null, Boolean(applyToMapMode));
        return;
      }

      const plan = computeReMortgagePlan({
        cashEok: Number(rawCash),
        incomeMan: Number(rawInc),
        baseRate: Number(rawRate),
        years: termEl ? Number(termEl.value) : 30,
        loanType: typeEl ? typeEl.value : "periodic",
        ltvMode: ltvEl ? ltvEl.value : "first",
        otherAnnualMan: rawOther === "" ? 0 : Number(rawOther),
        closingPct: rawClosing === "" ? 3.0 : Number(rawClosing),
      });

      if (!plan.valid) {
        setTxt("sim-out-budget", "입력 범위 초과");
        setTxt("sim-out-loan", "—");
        setTxt("sim-out-monthly", "—");
        setTxt("sim-out-stress", plan.error);
        if (typeof window.updateReMapBudget === "function") window.updateReMapBudget(null, Boolean(applyToMapMode));
        return;
      }

      setTxt("sim-out-budget", `${plan.maxBudgetEok.toFixed(2)}억 원`);
      setTxt("sim-out-loan", `${plan.actualLoanEok.toFixed(2)}억 원`);
      setTxt("sim-out-monthly", `신규 월 ${plan.newMonthlyMan.toLocaleString()}만 원`);
      setTxt(
        "sim-out-stress",
        `심사금리 ${plan.stressRate.toFixed(2)}% (기본 ${plan.baseRate.toFixed(2)}% + 수도권 스트레스 ${plan.stressAddon.toFixed(2)}%p) · LTV ${plan.ltvPct}% · ${plan.tierLabel} · 부대비(${plan.closingPct.toFixed(1)}%) 약 ${plan.closingEok.toFixed(2)}억 반영 · 총 월부담률(기존부채 포함) ${plan.totalBurdenPct}% (신규 ${plan.newBurdenPct}%)`
      );

      if (typeof window.updateReMapBudget === "function") {
        window.updateReMapBudget(plan.maxBudgetEok, Boolean(applyToMapMode));
      }

      // P1-09: 지역 평균뿐 아니라 실제 등록 대표 단지 중 예산 내 단지가 있는 지역을 구분해 추천!
      const matchBox = document.getElementById("sim-match-list");
      const list = (window.__RE_STATE && window.__RE_STATE.regionsList) || [];
      if (matchBox) {
        if (!list.length) {
          matchBox.innerHTML = '<span class="muted" style="font-size:12px;">지역 데이터를 불러오는 중…</span>';
          return;
        }
        if (plan.maxBudgetEok <= 0) {
          matchBox.innerHTML = '<span class="muted" style="font-size:12px;">보유 현금이 0억 원일 때는 매수 가능 지역이 없습니다. 현금 또는 전세 옵션을 확인해 보세요.</span>';
          return;
        }
        const fits = list
          .filter((r) => {
            const cPrices = Array.isArray(r.complex_prices_eok) ? r.complex_prices_eok : [r.complex_min_eok || r.sale_eok];
            return cPrices.some((p) => Number(p) <= plan.maxBudgetEok);
          })
          .sort((a, b) => b.sale_eok - a.sale_eok)
          .slice(0, 6);

        if (!fits.length) {
          matchBox.innerHTML = '<span class="muted" style="font-size:12px;">현재 예산 내 등록된 대표 아파트 단지가 없습니다. 현금·소득 또는 경기 외곽/전세 대안을 검토해 보세요.</span>';
        } else {
          matchBox.innerHTML = fits
            .map((r) => {
              const cPrices = Array.isArray(r.complex_prices_eok) ? r.complex_prices_eok : [];
              const cnt = cPrices.filter((p) => Number(p) <= plan.maxBudgetEok).length;
              return `<button type="button" class="re-pill" data-open-re-region="${esc(r.kb_code)}">${esc(r.name)} <strong>${Number(r.sale_eok).toFixed(1)}억</strong> <span style="opacity:.8;">(단지 ${cnt}곳)</span></button>`;
            })
            .join("");
        }
      }
    }

    [cashEl, incEl, rateEl, termEl, typeEl, ltvEl, otherEl, closingEl].forEach((el) => {
      if (el) {
        el.addEventListener("input", () => recalc(false));
        el.addEventListener("change", () => recalc(false));
      }
    });

    const mapBtn = document.getElementById("sim-apply-map");
    if (mapBtn) {
      mapBtn.addEventListener("click", () => {
        recalc(true);
        const mapEl = document.getElementById("re-map-shell");
        if (mapEl) mapEl.scrollIntoView({ behavior: "smooth", block: "start" });
      });
    }

    // P2-04: 타이머(350ms) 대신 regions.json 로드 완료 이벤트에 즉시 연동!
    window.addEventListener("re-regions-loaded", () => recalc(false));
    if (window.__RE_STATE && window.__RE_STATE.regionsReady) {
      recalc(false);
    }

    // P0-03: 지도에서 특정 지역을 선택했을 때 규제지역 여부 자동 알림(선택적 안내)
    window.addEventListener("re-region-selected", (ev) => {
      const d = ev.detail;
      const hint = document.getElementById("sim-reg-hint");
      if (!hint || !d) return;
      if (d.reg_status === "regulated") {
        hint.textContent = `선택한 ${d.name}은(는) 2026-12 기준 규제지역(일반 무주택 LTV 40% · 생애최초 70%)입니다.`;
      } else if (d.reg_status === "partial") {
        hint.textContent = `선택한 ${d.name}은(는) 동탄구만 규제지역입니다(상세 주소 기준 LTV 확인 필요).`;
      } else {
        hint.textContent = `선택한 ${d.name}은(는) 2026-12 기준 비규제지역(무주택 LTV 70% · 수도권 DSR 3.0%p 적용)입니다.`;
      }
    });
  }

  function initScreener() {
    const tbody = document.getElementById("re-screener-tbody");
    if (!tbody) return;
    let rows = [];
    let loadError = false;
    const sidoEl = document.getElementById("re-f-sido");
    const zoneEl = document.getElementById("re-f-zone");
    const regEl = document.getElementById("re-f-reg");
    const maxPriceEl = document.getElementById("re-f-max-price");
    const minJrEl = document.getElementById("re-f-min-jr");
    const qEl = document.getElementById("re-f-q");
    const sortEl = document.getElementById("re-f-sort");
    const countEl = document.getElementById("re-screener-count");

    function render() {
      if (loadError) {
        tbody.innerHTML = '<tr><td colspan="9" style="text-align:center;padding:24px;"><span class="muted">지역 목록을 불러오지 못했습니다.</span> <button type="button" class="re-pill active" id="re-scr-retry" style="margin-left:8px;">다시 시도</button></td></tr>';
        const rb = document.getElementById("re-scr-retry");
        if (rb) rb.addEventListener("click", loadRows);
        return;
      }
      const sido = sidoEl ? sidoEl.value : "";
      const zone = zoneEl ? zoneEl.value : "";
      const regF = regEl ? regEl.value : "";
      const maxP = maxPriceEl && maxPriceEl.value ? Number(maxPriceEl.value) : 999;
      const minJr = minJrEl && minJrEl.value ? Number(minJrEl.value) : 0;
      const q = (qEl ? qEl.value : "").trim().toLowerCase().replace(/\s+/g, "");
      const sortKey = sortEl ? sortEl.value : "wow_desc";

      let filtered = rows.filter((r) => {
        if (sido && r.sido !== sido) return false;
        if (zone && r.zone !== zone) return false;
        if (regF && r.reg_status !== regF) return false;
        if (Number(r.sale_eok) > maxP) return false;
        if (Number(r.jeonse_ratio) < minJr) return false;
        if (q) {
          const hay = `${r.name} ${r.zone} ${r.top_dong} ${r.top_complex} ${(r.lines || []).join(" ")}`.toLowerCase().replace(/\s+/g, "");
          if (!hay.includes(q)) return false;
        }
        return true;
      });

      const sorters = {
        wow_desc: (a, b) => (b.wow_sale_pct || 0) - (a.wow_sale_pct || 0),
        price_desc: (a, b) => (b.sale_eok || 0) - (a.sale_eok || 0),
        price_asc: (a, b) => (a.sale_eok || 0) - (b.sale_eok || 0),
        jr_desc: (a, b) => (b.jeonse_ratio || 0) - (a.jeonse_ratio || 0),
        gap_asc: (a, b) => (a.gap_eok || 0) - (b.gap_eok || 0),
        y1_desc: (a, b) => (b.y1_sale_pct || -999) - (a.y1_sale_pct || -999),
        gbd_asc: (a, b) => (a.commute_gbd || 999) - (b.commute_gbd || 999),
      };
      filtered.sort(sorters[sortKey] || sorters.wow_desc);
      if (countEl) countEl.textContent = `${filtered.length}개 지역`;

      if (!filtered.length) {
        tbody.innerHTML = '<tr><td colspan="9" class="muted" style="text-align:center;padding:24px;">조건에 맞는 지역이 없습니다. 필터를 넓혀 보세요.</td></tr>';
        return;
      }

      tbody.innerHTML = filtered
        .map((r, i) => {
          const wCls = r.wow_sale_pct > 0 ? "up" : r.wow_sale_pct < 0 ? "down" : "muted";
          const y1v = r.y1_sale_pct;
          const yCls = y1v > 0 ? "up" : y1v < 0 ? "down" : "muted";
          const yTxt = y1v == null ? "—" : `${y1v > 0 ? "+" : ""}${Number(y1v).toFixed(1)}%`;
          const regMark = r.reg_status === "regulated" ? "규제" : r.reg_status === "partial" ? "일부규제" : "비규제";
          return `
            <tr data-open-re-region="${esc(r.kb_code)}" tabindex="0" style="cursor:pointer;">
              <td class="mono muted">${i + 1}</td>
              <td>
                <div style="font-weight:720;">${esc(r.name)} <span class="muted" style="font-size:11px;font-weight:600;">[${esc(regMark)}]</span></div>
                <div class="muted" style="font-size:11.5px;">${esc(r.zone)} · 대표: ${esc(r.top_dong)} (${esc(r.top_complex)})</div>
              </td>
              <td class="num"><strong>${Number(r.sale_eok).toFixed(1)}억</strong><div class="muted" style="font-size:11px;">추정 평당 ${Number(r.pyeong_man).toLocaleString()}만</div></td>
              <td class="num">${Number(r.jeonse_eok).toFixed(1)}억</td>
              <td class="num"><strong>${Number(r.jeonse_ratio).toFixed(1)}%</strong></td>
              <td class="num">${Number(r.gap_eok).toFixed(1)}억</td>
              <td class="num ${wCls}"><strong>${r.wow_sale_pct > 0 ? "+" : ""}${Number(r.wow_sale_pct).toFixed(2)}%</strong></td>
              <td class="num ${yCls}">${esc(yTxt)}</td>
              <td class="num muted">${esc(r.commute_gbd)}분</td>
            </tr>
          `;
        })
        .join("");

      tbody.querySelectorAll("tr[data-open-re-region]").forEach((tr) => {
        tr.addEventListener("keydown", (ev) => {
          if (ev.key === "Enter" || ev.key === " ") {
            ev.preventDefault();
            const kb = tr.getAttribute("data-open-re-region");
            if (kb && typeof window.openReRegionDrawer === "function") window.openReRegionDrawer(kb, null, null, tr);
          }
        });
      });
    }

    function loadRows() {
      loadError = false;
      fetch("/api/re/regions.json")
        .then((r) => {
          if (!r.ok) throw new Error(`HTTP ${r.status}`);
          return r.json();
        })
        .then((d) => {
          rows = Array.isArray(d) ? d : (d.items || []);
          render();
        })
        .catch(() => {
          loadError = true;
          render();
        });
    }

    loadRows();

    [sidoEl, zoneEl, regEl, maxPriceEl, minJrEl, qEl, sortEl].forEach((el) => {
      if (el) {
        el.addEventListener("input", render);
        el.addEventListener("change", render);
      }
    });
  }

  async function refreshLiveRates() {
    if (document.body.getAttribute("data-market") !== "re") return;
    try {
      const r = await fetch("/api/re/live-rates");
      if (!r.ok) return;
      const d = await r.json();
      if (!d || !d.ok || !d.bonds) return;
      const kr5 = d.bonds.KR5Y;
      if (kr5) {
        document.querySelectorAll('[data-live-tk="KR5Y"]').forEach((pill) => {
          const v = pill.querySelector("[data-tk-val]");
          const c = pill.querySelector("[data-tk-chg]");
          if (v) v.textContent = Number(kr5.value).toFixed(2) + "%";
          if (c && kr5.change != null) {
            const ch = Number(kr5.change);
            c.textContent = (ch > 0 ? "+" : "") + ch.toFixed(2) + "%p";
            c.className = "tk-chg " + (ch > 0 ? "up" : ch < 0 ? "down" : "muted");
          }
        });
      }
      // P1-10: querySelectorAll로 페이지 내 모든 국고채 표시 요소를 빠짐없이 동시 갱신!
      ["KR1Y", "KR3Y", "KR5Y", "KR10Y"].forEach((id) => {
        const b = d.bonds[id];
        if (!b) return;
        document.querySelectorAll(`[data-live-bond="${id}"]`).forEach((el) => {
          el.textContent = Number(b.value).toFixed(2) + "%";
        });
      });
    } catch (_) {}
  }

  function init() {
    initLoanSimulator();
    initScreener();
    refreshLiveRates();
    const pubBtn = document.getElementById("public-refresh-btn");
    if (pubBtn && document.body.getAttribute("data-market") === "re") {
      pubBtn.addEventListener("click", () => {
        refreshLiveRates();
      });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
