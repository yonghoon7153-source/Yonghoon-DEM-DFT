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
      maxLoanDsrWon: Math.max(0, Math.floor(maxLoanDsrWon)),
      maxLoanDsrEok: Math.max(0, Math.floor(maxLoanDsrWon)) / 1e8,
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

  /**
   * P1-01: 시뮬레이터와 100% 동일한 원(KRW) 단위·스트레스 DSR·LTV·시가별 6·4·2억 한도로 개별 단지 예상 주담대·월 원리금·부족현금 계산.
   */
  function estimateReComplexMortgage(saleEok, regStatus, bundle) {
    if (!bundle || !bundle.valid || !bundle.primary) return null;
    const p = Number(saleEok);
    if (!Number.isFinite(p) || p <= 0) return null;
    const cashEok = Number.isFinite(Number(bundle.cashEok)) ? Number(bundle.cashEok) : 0;
    const closingPct = Number.isFinite(Number(bundle.primary.closingPct)) ? Number(bundle.primary.closingPct) : 3.0;
    const rate = Number.isFinite(Number(bundle.primary.baseRate)) ? Number(bundle.primary.baseRate) : 4.4;
    const years = Number.isFinite(Number(bundle.primary.years)) ? Number(bundle.primary.years) : 30;
    const houseWon = Math.round(p * 1e8);
    const cashWon = Math.round(cashEok * 1e8);
    const totalNeedWon = Math.round(houseWon * (1 + closingPct / 100));
    const loanNeededWon = Math.max(0, totalNeedWon - cashWon);
    const plan = (regStatus === "regulated" || regStatus === "partial") && bundle.regPlan
      ? bundle.regPlan
      : (bundle.nonRegPlan || bundle.primary);
    const ltvFrac = Number(plan.ltvPct || 70) / 100;
    const tierCapWon = p <= 15 ? 6e8 : p <= 25 ? 4e8 : 2e8;
    const dsrCapWon = Number.isFinite(Number(plan.maxLoanDsrWon))
      ? Math.max(0, Math.floor(Number(plan.maxLoanDsrWon)))
      : Math.max(0, Math.floor(Number(bundle.primary.maxLoanDsrWon || 0)));
    const maxLoanWon = Math.max(0, Math.min(Math.round(houseWon * ltvFrac), tierCapWon, dsrCapWon));
    const estLoanWon = Math.min(loanNeededWon, maxLoanWon);
    const gapCashWon = Math.max(0, loanNeededWon - estLoanWon);
    const monthlyMan = estLoanWon > 0 ? Math.round(monthlyPayment(estLoanWon, rate, years) / 10000) : 0;
    return {
      cashEok,
      cashWon,
      closingPct,
      rate,
      years,
      houseWon,
      totalNeedWon,
      loanNeededWon,
      maxLoanWon,
      dsrCapWon,
      estLoanWon,
      estLoanEok: estLoanWon / 1e8,
      gapCashWon,
      gapCashEok: gapCashWon / 1e8,
      monthlyMan,
      cashOnly: loanNeededWon <= 0,
      ltvPct: Math.round(ltvFrac * 100),
    };
  }

  window.computeReMortgagePlan = computeReMortgagePlan;
  window.computeReMonthlyPayment = monthlyPayment;
  window.estimateReComplexMortgage = estimateReComplexMortgage;

  /**
   * R2-P0-01: 지역 규제 상태(regulated / partial / non_regulated)별 예산 번들 계산
   * - first(생애최초): 전 지역 LTV 70%
   * - general(일반 무주택): 비규제 LTV 70%, 규제지역 LTV 40% 자동 분리!
   * - regulated(보수 계산): 전 지역 LTV 40%
   */
  function computeRegionBudgetBundle(baseOpts) {
    const ltvMode = String((baseOpts && baseOpts.ltvMode) || "first");
    const cashEokVal = Number(baseOpts && baseOpts.cashEok);
    const primary = computeReMortgagePlan(baseOpts || {});
    if (!primary.valid) {
      return { valid: false, error: primary.error, ltvMode };
    }
    if (ltvMode === "general") {
      const regPlan = computeReMortgagePlan(Object.assign({}, baseOpts, { ltvMode: "regulated" }));
      return {
        valid: true,
        ltvMode,
        cashEok: Number.isFinite(cashEokVal) ? cashEokVal : 0,
        perRegionDiff: true,
        primary,
        nonRegPlan: primary,
        regPlan: regPlan.valid ? regPlan : primary,
      };
    }
    return {
      valid: true,
      ltvMode,
      cashEok: Number.isFinite(cashEokVal) ? cashEokVal : 0,
      perRegionDiff: false,
      primary,
      nonRegPlan: primary,
      regPlan: primary,
    };
  }

  function getReRegionBudget(regStatus, bundle) {
    if (!bundle || !bundle.valid) {
      return { budgetEok: null, nonRegBudgetEok: null, ltvPct: null, uncertain: false, regStatus: regStatus || "non_regulated" };
    }
    const rs = String(regStatus || "non_regulated");
    if (rs === "regulated") {
      return {
        budgetEok: bundle.regPlan.maxBudgetEok,
        nonRegBudgetEok: bundle.regPlan.maxBudgetEok,
        ltvPct: bundle.regPlan.ltvPct,
        uncertain: false,
        regStatus: rs,
      };
    }
    if (rs === "partial") {
      return {
        budgetEok: bundle.regPlan.maxBudgetEok,
        nonRegBudgetEok: bundle.nonRegPlan.maxBudgetEok,
        ltvPct: bundle.regPlan.ltvPct,
        nonRegLtvPct: bundle.nonRegPlan.ltvPct,
        uncertain: Boolean(bundle.perRegionDiff),
        regStatus: rs,
      };
    }
    return {
      budgetEok: bundle.nonRegPlan.maxBudgetEok,
      nonRegBudgetEok: bundle.nonRegPlan.maxBudgetEok,
      ltvPct: bundle.nonRegPlan.ltvPct,
      uncertain: false,
      regStatus: rs,
    };
  }

  /**
   * 지도·추천·드로어·단지 카드가 모두 공유하는 단일 예산 판정 함수 (R2-P0-01)
   */
  function evaluateReBudget(priceEok, regStatus, bundle) {
    const p = Number(priceEok || 0);
    const info = getReRegionBudget(regStatus, bundle);
    if (info.budgetEok === null || !Number.isFinite(info.budgetEok)) {
      return { tier: "unset", cls: "re-budget-over", txt: "예산 입력 필요", budgetEok: null, fits: false, uncertain: false };
    }
    if (info.budgetEok <= 0 && (!info.uncertain || !info.nonRegBudgetEok || info.nonRegBudgetEok <= 0)) {
      return { tier: "zero", cls: "re-budget-over", txt: "예산 0억 (추가 자금 필요)", budgetEok: 0, fits: false, uncertain: false };
    }
    // 부분규제지역(화성시: 동탄구 40% · 비동탄 70%): 일반 무주택 조건에서는 주소 확인 전 확정 판정 보류!
    if (info.uncertain) {
      const hi = Number(info.nonRegBudgetEok || info.budgetEok);
      if (p > hi * 1.12) {
        return {
          tier: "over",
          cls: "re-budget-over",
          txt: `📌 예산 초과 (비규제 ${hi.toFixed(1)}억 기준 +${(p - hi).toFixed(1)}억)`,
          budgetEok: info.budgetEok,
          nonRegBudgetEok: hi,
          fits: false,
          uncertain: true,
        };
      }
      return {
        tier: "verify",
        cls: "re-budget-stretch",
        txt: `⚠️ 일부규제(동탄 40% ${info.budgetEok.toFixed(1)}억·외 70% ${hi.toFixed(1)}억) 주소 확인`,
        budgetEok: info.budgetEok,
        nonRegBudgetEok: hi,
        fits: false,
        uncertain: true,
      };
    }
    const bud = info.budgetEok;
    const tag = bundle && bundle.perRegionDiff
      ? (info.regStatus === "regulated" ? "규제 40% " : "비규제 70% ")
      : "";
    if (p <= bud) {
      return { tier: "ok", cls: "re-budget-ok", txt: `✅ ${tag}예산(${bud.toFixed(1)}억) 내 참고가`, budgetEok: bud, fits: true, uncertain: false };
    }
    if (p <= bud * 1.12) {
      return { tier: "stretch", cls: "re-budget-stretch", txt: `⚠️ ${tag}예산 +${(p - bud).toFixed(1)}억 검토`, budgetEok: bud, fits: false, uncertain: false };
    }
    return { tier: "over", cls: "re-budget-over", txt: `📌 ${tag}예산 초과 (+${(p - bud).toFixed(1)}억)`, budgetEok: bud, fits: false, uncertain: false };
  }

  window.computeRegionBudgetBundle = computeRegionBudgetBundle;
  window.getReRegionBudget = getReRegionBudget;
  window.evaluateReBudget = evaluateReBudget;
  window.__RE_BUDGET_BUNDLE = null;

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

    let lastSelectedRegionDetail = null;
    let restoreSimFocusAfterRetry = false;
    const canRestoreSimFocus = (ae, retryBtn) => {
      if (!ae) return true;
      if (typeof document !== "undefined" && (ae === document.body || ae === document.documentElement)) return true;
      if (retryBtn && ae === retryBtn) return true;
      if (ae.isConnected === false) return true;
      return false;
    };
    const focusSimSafely = (el) => {
      if (!el || typeof el.focus !== "function") return false;
      try { el.focus({ preventScroll: true }); } catch (_) { try { el.focus(); } catch (__) { return false; } }
      return true;
    };

    function updateSelectedRegionHint() {
      const hint = document.getElementById("sim-reg-hint");
      const d = lastSelectedRegionDetail;
      if (!hint || !d) return;
      const bnd = window.__RE_BUDGET_BUNDLE;
      const info = bnd && bnd.valid ? getReRegionBudget(d.reg_status, bnd) : null;
      if (d.reg_status === "regulated") {
        const budTxt = info && info.budgetEok != null
          ? ` (현재 조건 적용 LTV ${info.ltvPct}% · 최대 ${info.budgetEok.toFixed(2)}억)`
          : " (예산 입력 확인 필요)";
        hint.textContent = `선택한 ${d.name}은(는) 2026-12 기준 규제지역(일반 무주택 LTV 40% · 생애최초 70%)입니다${budTxt}.`;
      } else if (d.reg_status === "partial") {
        const budTxt = info && info.uncertain
          ? ` (일반 무주택: 동탄구 40% ${info.budgetEok.toFixed(2)}억 · 비동탄 70% ${info.nonRegBudgetEok.toFixed(2)}억 — 주소 확인 필요)`
          : info && info.budgetEok != null
            ? ` (현재 조건 적용 LTV ${info.ltvPct}% · 최대 ${info.budgetEok.toFixed(2)}억)`
            : " (예산 입력 확인 필요)";
        hint.textContent = `선택한 ${d.name}은(는) 동탄구만 규제지역입니다${budTxt}.`;
      } else {
        const budTxt = info && info.budgetEok != null
          ? ` (현재 조건 적용 LTV ${info.ltvPct}% · 최대 ${info.budgetEok.toFixed(2)}억)`
          : " (예산 입력 확인 필요)";
        hint.textContent = `선택한 ${d.name}은(는) 2026-12 기준 비규제지역(무주택 LTV 70% · 수도권 DSR 3.0%p 적용)입니다${budTxt}.`;
      }
    }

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

      const incVal = Number(rawInc);
      const incEokEl = document.getElementById("sim-income-eok");
      if (incEokEl) {
        incEokEl.textContent = Number.isFinite(incVal) && incVal > 0 ? `= 연 ${(incVal / 10000).toFixed(2)}억` : "";
      }

      const matchBox = document.getElementById("sim-match-list");
      const clearInvalid = (budgetLabel, stressMsg) => {
        setTxt("sim-out-budget", budgetLabel);
        setTxt("sim-out-loan", "—");
        setTxt("sim-out-monthly", "—");
        setTxt("sim-out-stress", stressMsg);
        const sb = document.getElementById("sim-split-bar");
        if (sb) sb.innerHTML = "";
        if (matchBox) {
          matchBox.innerHTML = '<span class="muted" style="font-size:12px;">올바른 조건을 입력하면 지역별 LTV를 반영한 예산 내 추천 지역이 표시됩니다.</span>';
        }
        window.__RE_BUDGET_BUNDLE = null;
        updateSelectedRegionHint();
        if (typeof window.updateReMapBudget === "function") window.updateReMapBudget(null, Boolean(applyToMapMode));
      };

      // R2-P1-01 (R3): 기존 부채·부대비용 공란도 0/3으로 묵시 대체하지 않고 입력 확인 필요로 처리!
      if (rawCash === "" || rawInc === "" || rawRate === "" || (otherEl && rawOther === "") || (closingEl && rawClosing === "")) {
        clearInvalid("입력 확인 필요", "보유 현금(0 이상)·연소득·금리·기존 부채(0 이상)·부대비용(%)을 모두 입력해 주세요.");
        return;
      }

      const bundle = computeRegionBudgetBundle({
        cashEok: Number(rawCash),
        incomeMan: Number(rawInc),
        baseRate: Number(rawRate),
        years: termEl ? Number(termEl.value) : 30,
        loanType: typeEl ? typeEl.value : "periodic",
        ltvMode: ltvEl ? ltvEl.value : "first",
        otherAnnualMan: Number(rawOther),
        closingPct: Number(rawClosing),
      });

      if (!bundle.valid) {
        clearInvalid("입력 범위 초과", bundle.error);
        return;
      }

      const plan = bundle.primary;
      const regPlan = bundle.regPlan;
      window.__RE_BUDGET_BUNDLE = bundle;
      updateSelectedRegionHint();

      if (bundle.perRegionDiff) {
        setTxt("sim-out-budget", `비규제 ${plan.maxBudgetEok.toFixed(2)}억 / 규제 ${regPlan.maxBudgetEok.toFixed(2)}억`);
        setTxt("sim-out-loan", `비규제 ${plan.actualLoanEok.toFixed(2)}억 / 규제 ${regPlan.actualLoanEok.toFixed(2)}억`);
        setTxt("sim-out-monthly", `월 ${plan.newMonthlyMan.toLocaleString()}만 (규제 ${regPlan.newMonthlyMan.toLocaleString()}만)`);
        setTxt(
          "sim-out-stress",
          `심사금리 ${plan.stressRate.toFixed(2)}% (기본 ${plan.baseRate.toFixed(2)}% + 수도권 스트레스 ${plan.stressAddon.toFixed(2)}%p) · 일반 무주택 지역별 자동 적용: 비규제 LTV 70% 최대 ${plan.maxBudgetEok.toFixed(2)}억 / 규제지역 LTV 40% 최대 ${regPlan.maxBudgetEok.toFixed(2)}억 · 부분규제(화성시)는 동탄구 주소 확인 필요 · 부대비(${plan.closingPct.toFixed(1)}%) 약 ${plan.closingEok.toFixed(2)}억 반영 · 총 월부담률 ${plan.totalBurdenPct}% (규제 ${regPlan.totalBurdenPct}%)`
        );
      } else {
        setTxt("sim-out-budget", `${plan.maxBudgetEok.toFixed(2)}억 원`);
        setTxt("sim-out-loan", `${plan.actualLoanEok.toFixed(2)}억 원`);
        setTxt("sim-out-monthly", `신규 월 ${plan.newMonthlyMan.toLocaleString()}만 원`);
        setTxt(
          "sim-out-stress",
          `심사금리 ${plan.stressRate.toFixed(2)}% (기본 ${plan.baseRate.toFixed(2)}% + 수도권 스트레스 ${plan.stressAddon.toFixed(2)}%p) · LTV ${plan.ltvPct}% · ${plan.tierLabel} · 부대비(${plan.closingPct.toFixed(1)}%) 약 ${plan.closingEok.toFixed(2)}억 반영 · 총 월부담률(기존부채 포함) ${plan.totalBurdenPct}% (신규 ${plan.newBurdenPct}%)`
        );
      }

      // 초보자용 자금 조달 구성 시각화 바 (자기자본 vs 주담대 vs 부대비용)
      const splitBox = document.getElementById("sim-split-bar");
      if (splitBox) {
        const cashUsed = Math.max(0, Number(rawCash) - plan.closingEok);
        const totalNeed = Math.max(0.01, cashUsed + plan.actualLoanEok + plan.closingEok);
        if (plan.maxBudgetEok > 0) {
          const pCash = Math.max(0, (cashUsed / totalNeed) * 100);
          const pLoan = Math.max(0, (plan.actualLoanEok / totalNeed) * 100);
          const pCost = Math.max(0, 100 - pCash - pLoan);
          splitBox.innerHTML = `
            <div class="re-split-track" aria-hidden="true">
              <div class="re-split-seg-cash" style="width:${pCash.toFixed(1)}%"></div>
              <div class="re-split-seg-loan" style="width:${pLoan.toFixed(1)}%"></div>
              <div class="re-split-seg-cost" style="width:${pCost.toFixed(1)}%"></div>
            </div>
            <div class="re-split-legend">
              <span><span class="re-split-dot re-split-seg-cash"></span>집값 투입 현금 ${cashUsed.toFixed(2)}억</span>
              <span><span class="re-split-dot re-split-seg-loan"></span>주담대 ${plan.actualLoanEok.toFixed(2)}억${bundle.perRegionDiff ? ` (규제 ${regPlan.actualLoanEok.toFixed(2)}억)` : ""}</span>
              <span><span class="re-split-dot re-split-seg-cost"></span>취득·중개 부대비 ${plan.closingEok.toFixed(2)}억</span>
            </div>
          `;
        } else {
          splitBox.innerHTML = "";
        }
      }

      if (typeof window.updateReMapBudget === "function") {
        window.updateReMapBudget(bundle, Boolean(applyToMapMode));
      }

      // R2-P0-01 + R2-P2-06 + P1-04 (Round 7): 지역별 실제 LTV 판정 + 재시도 성공 후 활성 포커스 안전 이전!
      const st = window.__RE_STATE || {};
      const list = st.regionsList || [];
      if (matchBox) {
        const curRetryBtn = document.getElementById("sim-match-retry");
        const aeSim = typeof document !== "undefined" ? document.activeElement : null;
        const simStillOnRetry = canRestoreSimFocus(aeSim, curRetryBtn);
        const hadSimRetryFocus = Boolean(
          (restoreSimFocusAfterRetry && simStillOnRetry) ||
          (curRetryBtn && aeSim === curRetryBtn)
        );
        // P1-04 (WCAG 3.2.2): 비동기 응답 대기 중 사용자가 다른 입력란으로 이동했다면 대기 플래그 즉시 해제(포커스 탈취 0건)!
        if (!simStillOnRetry) restoreSimFocusAfterRetry = false;
        if (st.regionsError) {
          matchBox.innerHTML = '<span class="muted" style="font-size:12px;">지역 목록을 불러오지 못했습니다.</span> <button type="button" class="re-pill active" id="sim-match-retry" style="min-height:26px;padding:2px 10px;font-size:11.5px;">다시 시도</button>';
          const rb = document.getElementById("sim-match-retry");
          if (rb) {
            rb.addEventListener("click", () => {
              const curAe = typeof document !== "undefined" ? document.activeElement : null;
              if (curAe === rb || !curAe || curAe === document.body) {
                restoreSimFocusAfterRetry = true;
              }
              if (typeof window.retryLoadReRegions === "function") window.retryLoadReRegions();
            });
            if (hadSimRetryFocus) {
              restoreSimFocusAfterRetry = false;
              focusSimSafely(rb);
            }
          }
          return;
        }
        if (!list.length) {
          matchBox.innerHTML = '<span class="muted" style="font-size:12px;">지역 데이터를 불러오는 중…</span>';
          return;
        }
        if (plan.maxBudgetEok <= 0 && regPlan.maxBudgetEok <= 0) {
          matchBox.innerHTML = '<span class="muted" style="font-size:12px;">보유 현금이 0억 원일 때는 매수 가능 지역이 없습니다. 현금 또는 전세 옵션을 확인해 보세요.</span>';
          if (hadSimRetryFocus) {
            restoreSimFocusAfterRetry = false;
            focusSimSafely(document.getElementById("sim-apply-map") || cashEl);
          }
          return;
        }
        const fits = list
          .map((r) => {
            const cPrices = Array.isArray(r.complex_prices_eok) && r.complex_prices_eok.length
              ? r.complex_prices_eok
              : [r.complex_min_eok || r.sale_eok];
            const cnt = cPrices.filter((p) => evaluateReBudget(p, r.reg_status, bundle).fits).length;
            return { r, cnt };
          })
          .filter((x) => x.cnt > 0)
          .sort((a, b) => b.r.sale_eok - a.r.sale_eok)
          .slice(0, 6);

        if (!fits.length) {
          matchBox.innerHTML = '<span class="muted" style="font-size:12px;">현재 조건(지역별 LTV 반영)에서 예산 내 등록 대표 단지가 없습니다. 현금·소득 또는 경기 외곽/전세 대안을 검토해 보세요.</span>';
        } else {
          matchBox.innerHTML = fits
            .map(({ r, cnt }) => {
              const regTag = r.reg_status === "regulated" ? "규제" : r.reg_status === "partial" ? "일부규제" : "비규제";
              return `<button type="button" class="re-pill" data-open-re-region="${esc(r.kb_code)}">${esc(r.name)} <strong>${Number(r.sale_eok).toFixed(1)}억</strong> <span style="opacity:.8;">(${regTag}·단지 ${cnt}곳)</span></button>`;
            })
            .join("");
        }
        if (hadSimRetryFocus) {
          restoreSimFocusAfterRetry = false;
          const firstMatchBtn = typeof matchBox.querySelector === "function" ? matchBox.querySelector("button[data-open-re-region]") : null;
          focusSimSafely(firstMatchBtn || document.getElementById("sim-apply-map") || cashEl);
        }
      }
    }

    [cashEl, incEl, rateEl, termEl, typeEl, ltvEl, otherEl, closingEl].forEach((el) => {
      if (el) {
        el.addEventListener("input", () => {
          document.querySelectorAll("[data-sim-preset]").forEach((b) => b.classList.remove("active"));
          recalc(false);
        });
        el.addEventListener("change", () => recalc(false));
      }
    });

    // 초보자 1클릭 예시 프로필 버튼 연동
    document.querySelectorAll("[data-sim-preset]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const c = btn.getAttribute("data-cash");
        const inc = btn.getAttribute("data-income");
        const ltv = btn.getAttribute("data-ltv");
        if (c != null) cashEl.value = c;
        if (inc != null) incEl.value = inc;
        if (ltv && ltvEl) ltvEl.value = ltv;
        document.querySelectorAll("[data-sim-preset]").forEach((b) => b.classList.toggle("active", b === btn));
        recalc(false);
      });
    });

    const mapBtn = document.getElementById("sim-apply-map");
    if (mapBtn) {
      mapBtn.addEventListener("click", () => {
        recalc(true);
        const mapEl = document.getElementById("re-map-shell");
        if (mapEl) mapEl.scrollIntoView({ behavior: "smooth", block: "start" });
      });
    }

    // P2-04 + R2-P2-06: 타이머(350ms) 대신 regions.json 로드/오류 완료 이벤트에 즉시 연동 + 초기 예산 번들 즉시 설정!
    window.addEventListener("re-regions-loaded", () => recalc(false));
    recalc(false);

    // P0-03 + R2-P0-01 + R2-P1-01 (R3): 지역 선택 및 조건 변경 시 선택 지역 LTV·예산 안내 실시간 동기화
    window.addEventListener("re-region-selected", (ev) => {
      if (!ev.detail) return;
      lastSelectedRegionDetail = ev.detail;
      updateSelectedRegionHint();
    });
  }

  function initScreener() {
    const tbody = document.getElementById("re-screener-tbody");
    if (!tbody) return;
    let rows = [];
    let extraSearchByKb = {};
    let loadError = false;
    let restoreFocusAfterRetry = false;
    const sidoEl = document.getElementById("re-f-sido");
    const zoneEl = document.getElementById("re-f-zone");
    const regEl = document.getElementById("re-f-reg");
    const maxPriceEl = document.getElementById("re-f-max-price");
    const minJrEl = document.getElementById("re-f-min-jr");
    const maxGbdEl = document.getElementById("re-f-max-gbd");
    const trendEl = document.getElementById("re-f-trend");
    const qEl = document.getElementById("re-f-q");
    const sortEl = document.getElementById("re-f-sort");
    const countEl = document.getElementById("re-screener-count");

    const resetBtn = document.getElementById("re-scr-reset");
    const moreBtn = document.getElementById("re-scr-more-toggle");
    const advBox = document.getElementById("re-scr-adv-filters");
    const advCntEl = document.getElementById("re-scr-adv-cnt");
    const tableEl = document.getElementById("re-screener-table");
    const tableWrapEl = document.getElementById("re-scr-table-wrap");
    const cardsEl = document.getElementById("re-screener-cards");
    const viewSwitchEl = document.getElementById("re-scr-view-switch");
    const helpBtn = document.getElementById("re-scr-help-btn");
    const helpBox = document.getElementById("re-scr-help-box");
    const tabBtns = Array.from(document.querySelectorAll("[data-re-tab]"));

    const WATCH_KEY = "re_watchlist_v1";
    const WATCH_ITEM_PREFIX = "re_watchlist_item_v1:";
    const getSafeStorage = () => {
      try {
        return typeof localStorage !== "undefined" ? localStorage : null;
      } catch (_) {
        return null;
      }
    };
    const getWatchMem = () => {
      if (!window.__RE_WATCHLIST_MEM || !(window.__RE_WATCHLIST_MEM instanceof Map)) {
        window.__RE_WATCHLIST_MEM = new Map();
      }
      return window.__RE_WATCHLIST_MEM;
    };
    let activeTab = "all";
    let viewMode = "table";
    const watchlist = new Set();
    function readPersistedWatchlistSet(extraKbs) {
      const out = new Set();
      const storage = getSafeStorage();
      if (!storage) return out;
      const known = new Set();
      let scannedKeys = false;
      try {
        const rawW = storage.getItem(WATCH_KEY);
        if (rawW) {
          const arrW = JSON.parse(rawW);
          if (Array.isArray(arrW)) {
            arrW.forEach((k) => {
              if (typeof k === "string" && k) {
                out.add(k);
                known.add(k);
              }
            });
          }
        }
      } catch (_) {}
      // R30-03: 지역별 독립 키(re_watchlist_item_v1:<kb>)로 동시 다중 탭 쓰기 경합 손실 0건!
      try {
        if (typeof storage.length === "number" && typeof storage.key === "function") {
          scannedKeys = true;
          for (let i = 0; i < storage.length; i++) {
            const key = storage.key(i);
            if (typeof key === "string" && key.startsWith(WATCH_ITEM_PREFIX)) {
              const kb = key.slice(WATCH_ITEM_PREFIX.length);
              if (kb) known.add(kb);
            }
          }
        }
      } catch (_) {}
      if (!scannedKeys) {
        try {
          if (Array.isArray(rows)) rows.forEach((r) => { if (r && r.kb_code) known.add(String(r.kb_code)); });
        } catch (_) {}
      }
      if (Array.isArray(extraKbs)) extraKbs.forEach((k) => { if (typeof k === "string" && k) known.add(k); });
      known.forEach((kb) => {
        try {
          const v = storage.getItem(WATCH_ITEM_PREFIX + kb);
          if (v === "1") out.add(kb);
          else if (v === "0") out.delete(kb);
        } catch (_) {}
      });
      return out;
    }
    function reconcileWatchMemFromStorageEvent(ev) {
      const mem = getWatchMem();
      if (!mem.size) return;
      const k = ev ? ev.key : null;
      if (!ev || k === null) {
        mem.clear();
        return;
      }
      if (typeof k === "string" && k.startsWith(WATCH_ITEM_PREFIX)) {
        mem.delete(k.slice(WATCH_ITEM_PREFIX.length));
        return;
      }
      if (k === WATCH_KEY) {
        const storage = getSafeStorage();
        if (!storage) return;
        Array.from(mem.keys()).forEach((mk) => {
          try {
            const v = storage.getItem(WATCH_ITEM_PREFIX + mk);
            if (v === "1" || v === "0") mem.delete(mk);
          } catch (_) {}
        });
      }
    }
    function reloadWatchlistFromStorage(extraKbs) {
      watchlist.clear();
      const persistedSet = readPersistedWatchlistSet(extraKbs);
      persistedSet.forEach((k) => watchlist.add(k));
      // R30-05 + R31-06: 미반영 메모리 오버라이드만 보류 적용 (스토리지 복구 시 별도 flush·정합)
      const mem = getWatchMem();
      mem.forEach((saved, kb) => {
        if (saved) watchlist.add(kb);
        else watchlist.delete(kb);
      });
    }
    reloadWatchlistFromStorage();
    function persistWatchlistItem(kb, nextSaved) {
      let persisted = false;
      const storage = getSafeStorage();
      try {
        if (storage) {
          storage.setItem(WATCH_ITEM_PREFIX + kb, nextSaved ? "1" : "0");
          persisted = true;
        }
      } catch (_) {}
      const mem = getWatchMem();
      if (persisted) {
        mem.delete(kb);
        // R31-06: 스토리지 복구 시 보류 중이던 메모리 오버라이드도 개별 키로 안전 플러시하고, 레거시 미러는 실제 영속 스냅샷만 기록!
        Array.from(mem.entries()).forEach(([mk, mv]) => {
          try {
            storage.setItem(WATCH_ITEM_PREFIX + mk, mv ? "1" : "0");
            mem.delete(mk);
          } catch (_) {}
        });
        const persistedOnly = readPersistedWatchlistSet([kb]);
        try { storage.setItem(WATCH_KEY, JSON.stringify(Array.from(persistedOnly))); } catch (_) {}
        reloadWatchlistFromStorage([kb]);
      } else {
        mem.set(kb, Boolean(nextSaved));
        if (nextSaved) watchlist.add(kb);
        else watchlist.delete(kb);
      }
      return persisted;
    }

    const SORT_META = {
      wow_desc: { col: "wow", dir: "descending" },
      wow_asc: { col: "wow", dir: "ascending" },
      signal_desc: { col: "signal", dir: "descending" },
      signal_asc: { col: "signal", dir: "ascending" },
      y1_desc: { col: "y1", dir: "descending" },
      y1_asc: { col: "y1", dir: "ascending" },
      dd2y_asc: { col: "dd2y", dir: "ascending" },
      dd2y_desc: { col: "dd2y", dir: "descending" },
      price_asc: { col: "price", dir: "ascending" },
      price_desc: { col: "price", dir: "descending" },
      jr_desc: { col: "jr", dir: "descending" },
      jr_asc: { col: "jr", dir: "ascending" },
      gap_asc: { col: "gap", dir: "ascending" },
      gap_desc: { col: "gap", dir: "descending" },
      gbd_asc: { col: "gbd", dir: "ascending" },
      gbd_desc: { col: "gbd", dir: "descending" },
    };
    const COL_TOGGLE = {
      signal: ["signal_desc", "signal_asc"],
      price: ["price_asc", "price_desc"],
      jr: ["jr_desc", "jr_asc"],
      gap: ["gap_asc", "gap_desc"],
      wow: ["wow_desc", "wow_asc"],
      y1: ["y1_desc", "y1_asc"],
      dd2y: ["dd2y_asc", "dd2y_desc"],
      gbd: ["gbd_asc", "gbd_desc"],
    };

    function deriveActiveChip(f) {
      if (activeTab !== "all") return "";
      const noQ = !f.q;
      const noBase = !f.sido && !f.zone && noQ;
      if (noBase && !f.regF && !f.maxPStr && !f.minJrStr && !f.maxGbdStr && !f.trend) return "all";
      if (noBase && f.regF === "non_regulated" && !f.maxPStr && !f.minJrStr && !f.maxGbdStr && !f.trend) return "non_reg";
      if (noBase && !f.regF && f.maxPStr === "10" && !f.minJrStr && !f.maxGbdStr && !f.trend) return "under10";
      if (noBase && !f.regF && !f.maxPStr && !f.minJrStr && f.maxGbdStr === "30" && !f.trend) return "gbd30";
      if (noBase && !f.regF && !f.maxPStr && f.minJrStr === "60" && !f.maxGbdStr && !f.trend) return "jr60";
      if (noBase && !f.regF && !f.maxPStr && !f.minJrStr && !f.maxGbdStr && f.trend === "rising") return "rising";
      return "";
    }

    const syncQuickChipUi = (activeChip) => {
      document.querySelectorAll("[data-scr-chip]").forEach((btn) => {
        const on = btn.getAttribute("data-scr-chip") === activeChip;
        btn.classList.toggle("active", on);
        btn.classList.toggle("on", on);
        btn.setAttribute("aria-pressed", on ? "true" : "false");
      });
    };

    const syncTabCounts = () => {
      if (!tabBtns.length) return;
      const counts = {
        all: rows.length,
        rising: rows.filter((r) => r.wow_sale_pct != null && Number(r.wow_sale_pct) > 0).length,
        seoul: rows.filter((r) => r.sido === "서울").length,
        gg: rows.filter((r) => r.sido === "경기").length,
        solid: rows.filter((r) => Number(r.signal_score || 0) >= 3 || Number(r.jeonse_ratio || 0) >= 55).length,
        pullback: rows.filter((r) => r.dd_2y_pct != null && Number(r.dd_2y_pct) <= -4.0).length,
        watchlist: rows.filter((r) => watchlist.has(r.kb_code)).length,
      };
      tabBtns.forEach((btn) => {
        const tk = btn.getAttribute("data-re-tab");
        const on = tk === activeTab;
        btn.classList.toggle("active", on);
        btn.setAttribute("aria-selected", on ? "true" : "false");
        const cntNode = btn.querySelector(`[data-re-tab-cnt="${tk}"]`);
        if (cntNode && tk in counts) cntNode.textContent = String(counts[tk]);
      });
    };

    const syncSortHeaders = (sortKey) => {
      if (!tableEl) return;
      const cur = SORT_META[sortKey] || SORT_META.wow_desc;
      tableEl.querySelectorAll("th").forEach((th) => {
        const btn = th.querySelector("[data-sort-col]");
        if (!btn) return;
        const col = btn.getAttribute("data-sort-col");
        const isAct = col === cur.col;
        th.setAttribute("aria-sort", isAct ? cur.dir : "none");
        btn.classList.toggle("active", isAct);
        const ic = btn.querySelector(".re-sort-ic");
        if (ic) ic.textContent = isAct ? (cur.dir === "ascending" ? "▲" : "▼") : "↕";
      });
    };

    const focusSafely = (el) => {
      if (!el || typeof el.focus !== "function") return false;
      try { el.focus({ preventScroll: true }); } catch (_) { try { el.focus(); } catch (__) { return false; } }
      return true;
    };
    const advFilterEls = [sidoEl, zoneEl, regEl, maxPriceEl, minJrEl, maxGbdEl, trendEl].filter(Boolean);
    const isAdvOpen = () => Boolean(advBox && advBox.classList && typeof advBox.classList.contains === "function" && advBox.classList.contains("is-open"));
    const isInAdvBox = (el) => {
      if (!el) return false;
      if (advFilterEls.includes(el)) return true;
      if (advBox && typeof advBox.contains === "function") {
        try { return advBox.contains(el); } catch (_) {}
      }
      return false;
    };

    // N-01 + P1-03 (WCAG 2.4.7): <=640px↔>640px 리사이즈 시 숨겨지는 정렬 버튼·세부 필터(7)·모바일 토글 버튼(1)의 활성 포커스를 가시 컨트롤로 안전 이전!
    const syncMobileSortTabOrder = () => {
      const isMob = (typeof window !== "undefined" && Number(window.innerWidth || 1280) <= 640);
      const ae = typeof document !== "undefined" ? document.activeElement : null;
      let focusedHiddenSort = false;
      if (tableEl) {
        tableEl.querySelectorAll("thead [data-sort-col]").forEach((btn) => {
          if (isMob) {
            if (ae === btn) focusedHiddenSort = true;
            btn.setAttribute("tabindex", "-1");
          } else {
            btn.removeAttribute("tabindex");
          }
        });
      }
      const focusedHiddenAdv = Boolean(isMob && !isAdvOpen() && isInAdvBox(ae));
      const focusedHiddenMore = Boolean(!isMob && moreBtn && ae === moreBtn);
      const pickVisible = (cands) => {
        for (let i = 0; i < cands.length; i++) {
          const c = cands[i];
          if (!c || typeof c.focus !== "function") continue;
          if (c.hidden) continue;
          if (isMob && !isAdvOpen() && isInAdvBox(c)) continue;
          if (!isMob && moreBtn && c === moreBtn) continue;
          return c;
        }
        return null;
      };
      if (focusedHiddenSort) {
        const safeTarget = pickVisible([sortEl, qEl, moreBtn, sidoEl, resetBtn]) || sortEl || qEl || sidoEl || resetBtn;
        focusSafely(safeTarget);
      } else if (focusedHiddenAdv) {
        const safeTarget = pickVisible([moreBtn, qEl, sortEl]) || moreBtn || qEl || sortEl;
        focusSafely(safeTarget);
      } else if (focusedHiddenMore) {
        const safeTarget = pickVisible([sidoEl, qEl, sortEl]) || sidoEl || qEl || sortEl;
        focusSafely(safeTarget);
      }
    };
    syncMobileSortTabOrder();
    window.addEventListener("resize", syncMobileSortTabOrder);
    if (typeof window !== "undefined" && typeof window.matchMedia === "function") {
      const mqMob = window.matchMedia("(max-width: 640px)");
      if (mqMob && typeof mqMob.addEventListener === "function") {
        mqMob.addEventListener("change", syncMobileSortTabOrder);
      }
    }

    function readFilters() {
      return {
        sido: sidoEl ? sidoEl.value : "",
        zone: zoneEl ? zoneEl.value : "",
        regF: regEl ? regEl.value : "",
        maxPStr: maxPriceEl ? maxPriceEl.value : "",
        minJrStr: minJrEl ? minJrEl.value : "",
        maxGbdStr: maxGbdEl ? maxGbdEl.value : "",
        trend: trendEl ? trendEl.value : "",
        q: (qEl ? qEl.value : "").trim().toLowerCase().replace(/\s+/g, ""),
        sortKey: sortEl ? sortEl.value : "wow_desc",
      };
    }

    const syncViewModeUi = () => {
      const showCard = viewMode === "card" && Boolean(cardsEl);
      if (tableWrapEl) tableWrapEl.hidden = showCard;
      if (cardsEl) cardsEl.classList.toggle("active", showCard);
      if (viewSwitchEl) {
        viewSwitchEl.querySelectorAll("[data-re-view]").forEach((b) => {
          const on = b.getAttribute("data-re-view") === viewMode;
          b.classList.toggle("active", on);
          b.setAttribute("aria-pressed", on ? "true" : "false");
        });
      }
    };

    function scorePillClass(sc) {
      const n = Number(sc || 0);
      if (n >= 4) return "sc-high";
      if (n === 3) return "sc-gold";
      if (n === 2) return "sc-mid";
      return "sc-low";
    }

    function ddClass(v) {
      if (v == null || !Number.isFinite(Number(v))) return "muted";
      const n = Number(v);
      if (n >= -1.0) return "dd-zero";
      if (n <= -6.0) return "dd-deep";
      return "dd-mid";
    }

    function render() {
      const f = readFilters();
      const activeChip = deriveActiveChip(f);
      syncQuickChipUi(activeChip);
      syncTabCounts();
      syncSortHeaders(f.sortKey);
      syncViewModeUi();
      const advActiveCnt = [f.sido, f.zone, f.regF, f.maxPStr, f.minJrStr, f.maxGbdStr, f.trend].filter(Boolean).length;
      if (advCntEl) {
        advCntEl.hidden = advActiveCnt === 0;
        advCntEl.textContent = advActiveCnt ? String(advActiveCnt) : "";
      }
      const hasAnyFilter = activeChip !== "all" || activeTab !== "all" || f.sortKey !== "wow_desc";
      if (resetBtn) {
        const wasResetFocused = !hasAnyFilter && typeof document !== "undefined" && document.activeElement === resetBtn;
        resetBtn.hidden = !hasAnyFilter;
        if (wasResetFocused) {
          focusSafely(qEl || sortEl || moreBtn || sidoEl);
        }
      }

      const prevRetryTbl = document.getElementById("re-scr-retry");
      const prevRetryCard = document.getElementById("re-scr-retry-card");
      const curAe = typeof document !== "undefined" ? document.activeElement : null;
      const onPrevRetry = Boolean(curAe && ((prevRetryTbl && curAe === prevRetryTbl) || (prevRetryCard && curAe === prevRetryCard)));
      const scrStillOnRetry = Boolean(
        !curAe ||
        (typeof document !== "undefined" && (curAe === document.body || curAe === document.documentElement)) ||
        onPrevRetry ||
        curAe.isConnected === false
      );
      const hadScrRetryFocus = Boolean(
        (restoreFocusAfterRetry && scrStillOnRetry) ||
        onPrevRetry
      );
      // P1-04 (WCAG 3.2.2): 재시도 대기 중 다른 입력란(예: 검색창 '서' 입력) 이동 시 즉시 플래그 해제 — 입력 중 포커스 탈취 0건!
      if (!scrStillOnRetry) restoreFocusAfterRetry = false;

      if (loadError) {
        if (countEl) countEl.textContent = "불러오기 실패";
        tbody.innerHTML = '<tr><td colspan="10" class="re-scr-span-cell" style="text-align:center;padding:24px;"><span class="muted">지역 목록을 불러오지 못했습니다.</span> <button type="button" class="re-pill active" id="re-scr-retry" style="margin-left:8px;">다시 시도</button></td></tr>';
        if (cardsEl) cardsEl.innerHTML = '<div class="re-panel" style="grid-column:1/-1;text-align:center;padding:24px;"><span class="muted">지역 목록을 불러오지 못했습니다.</span> <button type="button" class="re-pill active" id="re-scr-retry-card" style="margin-left:8px;">다시 시도</button></div>';
        const rbTbl = document.getElementById("re-scr-retry");
        const rbCard = document.getElementById("re-scr-retry-card");
        [rbTbl, rbCard].forEach((rb) => {
          if (!rb) return;
          rb.addEventListener("click", () => {
            const aeClick = typeof document !== "undefined" ? document.activeElement : null;
            if (aeClick === rb || !aeClick || aeClick === document.body) {
              restoreFocusAfterRetry = true;
            }
            retryRows();
          });
        });
        const activeRb = (viewMode === "card" && rbCard) ? rbCard : (rbTbl || rbCard);
        if (activeRb && hadScrRetryFocus) {
          restoreFocusAfterRetry = false;
          focusSafely(activeRb);
        }
        return;
      }

      const maxP = f.maxPStr ? Number(f.maxPStr) : 999;
      const minJr = f.minJrStr ? Number(f.minJrStr) : 0;
      const maxGbd = f.maxGbdStr ? Number(f.maxGbdStr) : 999;

      let filtered = rows.filter((r) => {
        if (activeTab === "rising" && !(r.wow_sale_pct != null && Number(r.wow_sale_pct) > 0)) return false;
        if (activeTab === "seoul" && r.sido !== "서울") return false;
        if (activeTab === "gg" && r.sido !== "경기") return false;
        if (activeTab === "solid" && !(Number(r.signal_score || 0) >= 3 || Number(r.jeonse_ratio || 0) >= 55)) return false;
        if (activeTab === "pullback" && !(r.dd_2y_pct != null && Number(r.dd_2y_pct) <= -4.0)) return false;
        if (activeTab === "watchlist" && !watchlist.has(r.kb_code)) return false;
        if (f.sido && r.sido !== f.sido) return false;
        if (f.zone && r.zone !== f.zone) return false;
        if (f.regF && r.reg_status !== f.regF) return false;
        if (Number(r.sale_eok) > maxP) return false;
        if (Number(r.jeonse_ratio) < minJr) return false;
        if (Number(r.commute_gbd == null ? 999 : r.commute_gbd) > maxGbd) return false;
        if (f.trend === "rising" && !(r.wow_sale_pct != null && Number(r.wow_sale_pct) > 0)) return false;
        if (f.trend === "falling" && !(r.wow_sale_pct != null && Number(r.wow_sale_pct) < 0)) return false;
        if (f.q) {
          // R2-P1-08: 67개 구·시뿐 아니라 regions.json search_entries의 117개 전체 동 + 212개 전체 단지명까지 329/329 검색!
          const extra = extraSearchByKb[r.kb_code] || "";
          const hay = `${r.name} ${r.zone} ${r.top_dong} ${r.top_complex} ${(r.lines || []).join(" ")} ${extra}`.toLowerCase().replace(/\s+/g, "");
          if (!hay.includes(f.q)) return false;
        }
        return true;
      });

      const numOr = (v, fallback) => (v == null || !Number.isFinite(Number(v)) ? fallback : Number(v));
      const sorters = {
        wow_desc: (a, b) => numOr(b.wow_sale_pct, -999) - numOr(a.wow_sale_pct, -999),
        wow_asc: (a, b) => numOr(a.wow_sale_pct, 999) - numOr(b.wow_sale_pct, 999),
        signal_desc: (a, b) => (numOr(b.signal_score, -1) - numOr(a.signal_score, -1)) || (numOr(b.wow_sale_pct, -999) - numOr(a.wow_sale_pct, -999)),
        signal_asc: (a, b) => (numOr(a.signal_score, 99) - numOr(b.signal_score, 99)) || (numOr(a.wow_sale_pct, 999) - numOr(b.wow_sale_pct, 999)),
        price_desc: (a, b) => numOr(b.sale_eok, -999) - numOr(a.sale_eok, -999),
        price_asc: (a, b) => numOr(a.sale_eok, 999) - numOr(b.sale_eok, 999),
        jr_desc: (a, b) => numOr(b.jeonse_ratio, -999) - numOr(a.jeonse_ratio, -999),
        jr_asc: (a, b) => numOr(a.jeonse_ratio, 999) - numOr(b.jeonse_ratio, 999),
        gap_asc: (a, b) => numOr(a.gap_eok, 999) - numOr(b.gap_eok, 999),
        gap_desc: (a, b) => numOr(b.gap_eok, -999) - numOr(a.gap_eok, -999),
        y1_desc: (a, b) => numOr(b.y1_sale_pct, -999) - numOr(a.y1_sale_pct, -999),
        y1_asc: (a, b) => numOr(a.y1_sale_pct, 999) - numOr(b.y1_sale_pct, 999),
        dd2y_asc: (a, b) => numOr(a.dd_2y_pct, 999) - numOr(b.dd_2y_pct, 999),
        dd2y_desc: (a, b) => numOr(b.dd_2y_pct, -999) - numOr(a.dd_2y_pct, -999),
        gbd_asc: (a, b) => numOr(a.commute_gbd, 999) - numOr(b.commute_gbd, 999),
        gbd_desc: (a, b) => numOr(b.commute_gbd, -999) - numOr(a.commute_gbd, -999),
      };
      filtered.sort(sorters[f.sortKey] || sorters.wow_desc);
      if (countEl) countEl.textContent = `${filtered.length}개 지역`;

      if (!filtered.length) {
        const emptyMsg = activeTab === "watchlist"
          ? "관심 지역이 아직 없습니다. 지역 옆 ★ 별표를 눌러 저장해 보세요."
          : "조건에 맞는 지역이 없습니다. 필터를 넓히거나 초기화해 보세요.";
        tbody.innerHTML = `<tr><td colspan="10" class="re-scr-span-cell muted" style="text-align:center;padding:28px;">${esc(emptyMsg)}</td></tr>`;
        if (cardsEl) cardsEl.innerHTML = `<div class="re-panel muted" style="grid-column:1/-1;text-align:center;padding:28px;">${esc(emptyMsg)}</div>`;
        if (hadScrRetryFocus) {
          restoreFocusAfterRetry = false;
          focusSafely(qEl || sortEl || moreBtn || sidoEl);
        }
        return;
      }

      tbody.innerHTML = filtered
        .map((r, i) => {
          const wv = r.wow_sale_pct;
          const wCls = wv == null ? "muted" : wv > 0 ? "up" : wv < 0 ? "down" : "muted";
          const wTxt = wv == null ? "—" : `${wv > 0 ? "+" : ""}${Number(wv).toFixed(2)}%`;
          const y1v = r.y1_sale_pct;
          const yCls = y1v == null ? "muted" : y1v > 0 ? "up" : y1v < 0 ? "down" : "muted";
          const yTxt = y1v == null ? "—" : `${y1v > 0 ? "+" : ""}${Number(y1v).toFixed(1)}%`;
          const ddv = r.dd_2y_pct;
          const ddTxt = ddv == null ? "—" : `${Number(ddv) > 0 ? "+" : ""}${Number(ddv).toFixed(1)}%`;
          const ddCls = ddClass(ddv);
          const sc = Number(r.signal_score == null ? 0 : r.signal_score);
          const scCls = scorePillClass(sc);
          const scLbl = r.signal_label || "";
          const regMark = r.reg_status === "regulated" ? "규제" : r.reg_status === "partial" ? "일부규제" : "비규제";
          const regCls = r.reg_status === "non_regulated" ? "re-badge-live" : "re-badge-inbox";
          const starred = watchlist.has(r.kb_code);
          return `
            <tr data-open-re-region="${esc(r.kb_code)}" style="cursor:pointer;">
              <td class="td-rank re-scr-rank" data-label="순위">
                <span class="re-scr-rank-num">${i + 1}</span>
              </td>
              <td class="td-stock re-scr-name" data-label="지역">
                <div class="st-main">
                  <button type="button" class="star-btn${starred ? " saved" : ""}" data-re-star="${esc(r.kb_code)}" aria-pressed="${starred ? "true" : "false"}" aria-label="${esc(r.name)} 관심 지역 ${starred ? "해제" : "추가"}">${starred ? "★" : "☆"}</button>
                  <button type="button" class="re-scr-open-btn" data-open-re-region="${esc(r.kb_code)}" aria-label="${esc(r.name)} ${esc(regMark)} — 동·단지 상세 열기">
                    <span class="st-name">${esc(r.name)}</span>
                    <span class="re-badge ${regCls}" style="padding:1px 6px;font-size:10.5px;">${esc(regMark)}</span>
                  </button>
                </div>
                <div class="st-sub">${esc(r.zone)} · ${esc(r.top_dong)} (${esc(r.top_complex)})</div>
              </td>
              <td class="col-score" data-label="흐름">
                <span class="re-mob-lbl">흐름</span>
                <span class="score-pill ${scCls}" title="${esc(scLbl || "입지·흐름 점수")}">${sc}/5</span>
              </td>
              <td class="num mono" data-label="84㎡ 추정가">
                <span class="re-mob-lbl">84㎡ 추정가</span>
                <strong>${Number(r.sale_eok).toFixed(1)}억</strong>
                <div class="st-sub">평당 ${Number(r.pyeong_man).toLocaleString()}만</div>
              </td>
              <td class="num mono" data-label="전세가율">
                <span class="re-mob-lbl">전세가율</span>
                <strong>${Number(r.jeonse_ratio).toFixed(1)}%</strong>
                <div class="st-sub">전세 ${Number(r.jeonse_eok).toFixed(1)}억</div>
              </td>
              <td class="num mono" data-label="갭"><span class="re-mob-lbl">갭</span><span>${Number(r.gap_eok).toFixed(1)}억</span></td>
              <td class="num mono ${wCls}" data-label="KB 주간"><span class="re-mob-lbl">KB 주간</span><strong>${esc(wTxt)}</strong></td>
              <td class="num mono ${yCls}" data-label="1년 변동"><span class="re-mob-lbl">1년 변동</span><span>${esc(yTxt)}</span></td>
              <td class="num mono ${ddCls}" data-label="2년 고점"><span class="re-mob-lbl">2년 고점</span><span>${esc(ddTxt)}</span></td>
              <td class="num mono muted" data-label="강남역"><span class="re-mob-lbl">강남역</span><span>${esc(r.commute_gbd)}분</span></td>
            </tr>
          `;
        })
        .join("");

      if (cardsEl) {
        cardsEl.innerHTML = filtered
          .map((r) => {
            const wv = r.wow_sale_pct;
            const wCls = wv == null ? "muted" : wv > 0 ? "up" : wv < 0 ? "down" : "muted";
            const wTxt = wv == null ? "—" : `${wv > 0 ? "+" : ""}${Number(wv).toFixed(2)}%`;
            const y1v = r.y1_sale_pct;
            const yCls = y1v == null ? "muted" : y1v > 0 ? "up" : y1v < 0 ? "down" : "muted";
            const yTxt = y1v == null ? "—" : `${y1v > 0 ? "+" : ""}${Number(y1v).toFixed(1)}%`;
            const ddv = r.dd_2y_pct;
            const ddTxt = ddv == null ? "—" : `${Number(ddv) > 0 ? "+" : ""}${Number(ddv).toFixed(1)}%`;
            const sc = Number(r.signal_score == null ? 0 : r.signal_score);
            const scCls = scorePillClass(sc);
            const regMark = r.reg_status === "regulated" ? "규제" : r.reg_status === "partial" ? "일부규제" : "비규제";
            const regCls = r.reg_status === "non_regulated" ? "re-badge-live" : "re-badge-inbox";
            const starred = watchlist.has(r.kb_code);
            return `
              <article class="stock-card re-scr-card" data-open-re-region="${esc(r.kb_code)}">
                <div class="sc-top">
                  <div style="min-width:0;">
                    <div class="st-main">
                      <button type="button" class="star-btn${starred ? " saved" : ""}" data-re-star="${esc(r.kb_code)}" aria-pressed="${starred ? "true" : "false"}" aria-label="${esc(r.name)} 관심 지역 ${starred ? "해제" : "추가"}">${starred ? "★" : "☆"}</button>
                      <button type="button" class="re-scr-open-btn" data-open-re-region="${esc(r.kb_code)}" aria-label="${esc(r.name)} ${esc(regMark)} — 동·단지 상세 열기">
                        <span class="st-name">${esc(r.name)}</span>
                        <span class="re-badge ${regCls}" style="padding:1px 6px;font-size:10.5px;">${esc(regMark)}</span>
                      </button>
                    </div>
                    <div class="st-sub" style="margin-top:3px;">${esc(r.zone)} · ${esc(r.top_dong)} (${esc(r.top_complex)})</div>
                  </div>
                  <div class="sc-price-box">
                    <div class="sc-close">${Number(r.sale_eok).toFixed(1)}억</div>
                    <div class="st-sub">평당 ${Number(r.pyeong_man).toLocaleString()}만</div>
                  </div>
                </div>
                <div class="sc-scores">
                  <span class="score-pill ${scCls}">흐름 ${sc}/5 · ${esc(r.signal_label || "참고")}</span>
                  <span class="tag-pill tag-mkt">전세 ${Number(r.jeonse_eok).toFixed(1)}억</span>
                  <span class="tag-pill tag-mkt">강남 ${esc(r.commute_gbd)}분</span>
                </div>
                <div class="sc-dd-row">
                  <div class="sc-dd-item"><span>KB 주간</span><b class="${wCls}">${esc(wTxt)}</b></div>
                  <div class="sc-dd-item"><span>1년 변동</span><b class="${yCls}">${esc(yTxt)}</b></div>
                  <div class="sc-dd-item"><span>2년 고점</span><b class="${ddClass(ddv)}">${esc(ddTxt)}</b></div>
                  <div class="sc-dd-item"><span>전세가율</span><b>${Number(r.jeonse_ratio).toFixed(1)}%</b></div>
                  <div class="sc-dd-item"><span>갭</span><b>${Number(r.gap_eok).toFixed(1)}억</b></div>
                </div>
              </article>
            `;
          })
          .join("");
      }

      if (hadScrRetryFocus) {
        restoreFocusAfterRetry = false;
        const activeHost = (viewMode === "card" && cardsEl) ? cardsEl : tbody;
        const firstOpenBtn = activeHost && typeof activeHost.querySelector === "function" ? activeHost.querySelector(".re-scr-open-btn") : null;
        focusSafely(firstOpenBtn || qEl || sortEl || moreBtn || sidoEl);
      }
    }

    function clearFilterControls() {
      if (sidoEl) sidoEl.value = "";
      if (zoneEl) zoneEl.value = "";
      if (regEl) regEl.value = "";
      if (maxPriceEl) maxPriceEl.value = "";
      if (minJrEl) minJrEl.value = "";
      if (maxGbdEl) maxGbdEl.value = "";
      if (trendEl) trendEl.value = "";
      if (qEl) qEl.value = "";
    }

    function resetAllFilters() {
      activeTab = "all";
      clearFilterControls();
      if (sortEl) sortEl.value = "wow_desc";
      render();
    }

    document.querySelectorAll("[data-scr-chip]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const key = btn.getAttribute("data-scr-chip") || "all";
        if (key === "all") {
          resetAllFilters();
          return;
        }
        activeTab = "all";
        clearFilterControls();
        if (key === "non_reg" && regEl) regEl.value = "non_regulated";
        else if (key === "under10" && maxPriceEl) maxPriceEl.value = "10";
        else if (key === "gbd30") {
          if (maxGbdEl) maxGbdEl.value = "30";
          if (sortEl) sortEl.value = "gbd_asc";
        } else if (key === "jr60") {
          if (minJrEl) minJrEl.value = "60";
          if (sortEl) sortEl.value = "jr_desc";
        } else if (key === "rising") {
          if (trendEl) trendEl.value = "rising";
          if (sortEl) sortEl.value = "wow_desc";
        }
        render();
      });
    });

    tabBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        activeTab = btn.getAttribute("data-re-tab") || "all";
        if (activeTab === "pullback" && sortEl) sortEl.value = "dd2y_asc";
        else if (activeTab === "solid" && sortEl) sortEl.value = "signal_desc";
        else if (activeTab === "rising" && sortEl) sortEl.value = "wow_desc";
        render();
      });
    });

    if (viewSwitchEl) {
      viewSwitchEl.querySelectorAll("[data-re-view]").forEach((btn) => {
        btn.addEventListener("click", () => {
          viewMode = btn.getAttribute("data-re-view") === "card" ? "card" : "table";
          syncViewModeUi();
        });
      });
    }

    if (helpBtn && helpBox) {
      helpBtn.addEventListener("click", () => {
        const next = helpBox.hidden;
        helpBox.hidden = !next;
        helpBtn.setAttribute("aria-expanded", next ? "true" : "false");
        helpBtn.classList.toggle("on", next);
      });
    }

    const updateStarButtonsInPlace = (targetKb) => {
      const hosts = [tbody, cardsEl].filter(Boolean);
      hosts.forEach((host) => {
        if (typeof host.querySelectorAll !== "function") return;
        const sel = targetKb ? `[data-re-star="${targetKb}"]` : "[data-re-star]";
        host.querySelectorAll(sel).forEach((btn) => {
          const k = btn.getAttribute("data-re-star");
          if (!k) return;
          const on = watchlist.has(k);
          btn.classList.toggle("saved", on);
          btn.setAttribute("aria-pressed", on ? "true" : "false");
          btn.textContent = on ? "★" : "☆";
          const rowObj = rows.find((r) => r && r.kb_code === k);
          if (rowObj && rowObj.name) {
            btn.setAttribute("aria-label", `${rowObj.name} 관심 지역 ${on ? "해제" : "추가"}`);
          }
        });
      });
      syncTabCounts();
    };

    const renderPreservingFocus = () => {
      const ae = typeof document !== "undefined" ? document.activeElement : null;
      let fMeta = null;
      const inTbody = Boolean(ae && tbody && typeof tbody.contains === "function" && tbody.contains(ae));
      const inCards = Boolean(ae && cardsEl && typeof cardsEl.contains === "function" && cardsEl.contains(ae));
      if (ae && (inTbody || inCards) && typeof ae.getAttribute === "function") {
        const sk = ae.getAttribute("data-re-star");
        const ok = ae.getAttribute("data-open-re-region");
        if (sk) fMeta = { kind: "star", kb: sk };
        else if (ok) fMeta = { kind: "open", kb: ok };
      }
      render();
      if (fMeta && ae && ae.isConnected === false) {
        const activeHost = (viewMode === "card" && cardsEl) ? cardsEl : tbody;
        let nextEl = null;
        if (activeHost && typeof activeHost.querySelector === "function") {
          nextEl = fMeta.kind === "star"
            ? (activeHost.querySelector(`[data-re-star="${fMeta.kb}"]`) || activeHost.querySelector("[data-re-star]") || activeHost.querySelector(".re-scr-open-btn"))
            : (activeHost.querySelector(`.re-scr-open-btn[data-open-re-region="${fMeta.kb}"]`) || activeHost.querySelector(".re-scr-open-btn"));
        }
        focusSafely(nextEl || qEl || sortEl || moreBtn || sidoEl);
      }
    };

    const handleStarClick = (ev) => {
      const star = ev.target && typeof ev.target.closest === "function" ? ev.target.closest("[data-re-star]") : null;
      if (!star) return false;
      ev.preventDefault();
      ev.stopPropagation();
      const kb = star.getAttribute("data-re-star");
      if (kb) {
        // R30-03/05/06: 지역별 키 원자적 토글 + 스토리지 차단 시 메모리 보존 + 제자리 갱신(이중 리빌드·포커스 유실 0건)!
        reloadWatchlistFromStorage();
        const nextSaved = !watchlist.has(kb);
        const persisted = persistWatchlistItem(kb, nextSaved);
        try {
          if (typeof window.dispatchEvent === "function" && typeof CustomEvent === "function") {
            window.dispatchEvent(new CustomEvent("re:watchlistchange", { detail: { kb, saved: nextSaved, persisted, source: "screener" } }));
          }
        } catch (_) {}
        if (activeTab === "watchlist") {
          renderPreservingFocus();
        } else {
          updateStarButtonsInPlace(kb);
        }
      }
      return true;
    };
    if (tbody) tbody.addEventListener("click", handleStarClick, true);
    if (cardsEl) cardsEl.addEventListener("click", handleStarClick, true);
    window.addEventListener("re:watchlistchange", (ev) => {
      const det = ev && ev.detail ? ev.detail : null;
      if (det && det.source === "screener") return;
      reloadWatchlistFromStorage();
      if (activeTab === "watchlist") {
        renderPreservingFocus();
      } else {
        updateStarButtonsInPlace(det && det.kb ? det.kb : null);
      }
    });
    window.addEventListener("storage", (ev) => {
      const k = ev ? ev.key : null;
      if (!ev || k === null || k === WATCH_KEY || (typeof k === "string" && k.startsWith(WATCH_ITEM_PREFIX))) {
        reconcileWatchMemFromStorageEvent(ev);
        const singleKb = typeof k === "string" && k.startsWith(WATCH_ITEM_PREFIX) ? k.slice(WATCH_ITEM_PREFIX.length) : null;
        reloadWatchlistFromStorage(singleKb ? [singleKb] : null);
        if (activeTab === "watchlist") {
          renderPreservingFocus();
        } else {
          updateStarButtonsInPlace(singleKb);
        }
      }
    });

    if (resetBtn) resetBtn.addEventListener("click", resetAllFilters);

    if (moreBtn && advBox) {
      moreBtn.addEventListener("click", () => {
        const open = advBox.classList.toggle("is-open");
        moreBtn.setAttribute("aria-expanded", open ? "true" : "false");
        moreBtn.classList.toggle("active", open);
        if (!open && typeof document !== "undefined" && isInAdvBox(document.activeElement)) {
          focusSafely(moreBtn);
        }
      });
    }

    if (tableEl && sortEl) {
      tableEl.querySelectorAll("[data-sort-col]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const col = btn.getAttribute("data-sort-col");
          const pair = COL_TOGGLE[col];
          if (!pair) return;
          sortEl.value = sortEl.value === pair[0] ? pair[1] : pair[0];
          render();
        });
      });
    }

    function applyRegionsPayload(items, entries) {
      rows = Array.isArray(items) ? items : [];
      reloadWatchlistFromStorage();
      extraSearchByKb = {};
      (Array.isArray(entries) ? entries : []).forEach((e) => {
        if (!e || !e.kb) return;
        const parts = [e.label || "", e.dong || "", e.complex || ""].filter(Boolean).join(" ");
        extraSearchByKb[e.kb] = (extraSearchByKb[e.kb] ? extraSearchByKb[e.kb] + " " : "") + parts;
      });
      loadError = false;
      render();
    }

    function syncFromSharedState() {
      const st = window.__RE_STATE;
      if (!st) return false;
      if (st.regionsReady && Array.isArray(st.regionsList)) {
        applyRegionsPayload(st.regionsList, st.searchEntriesFromApi);
        return true;
      }
      if (st.regionsError) {
        loadError = true;
        render();
        return true;
      }
      return false;
    }

    function fetchStandalone() {
      loadError = false;
      fetch("/api/re/regions.json")
        .then((r) => {
          if (!r.ok) throw new Error(`HTTP ${r.status}`);
          return r.json();
        })
        .then((d) => {
          const items = Array.isArray(d) ? d : (d.items || []);
          const entries = (!Array.isArray(d) && Array.isArray(d.search_entries)) ? d.search_entries : [];
          applyRegionsPayload(items, entries);
        })
        .catch(() => {
          loadError = true;
          render();
        });
    }

    function retryRows() {
      if (typeof window.retryLoadReRegions === "function") {
        window.retryLoadReRegions();
      } else {
        fetchStandalone();
      }
    }

    // re_map.js의 단일 regions.json 요청 결과를 공유해 중복 요청 및 초기 클릭 유실 0건!
    window.addEventListener("re-regions-loaded", () => { syncFromSharedState(); });
    if (!syncFromSharedState() && !window.__RE_STATE) {
      fetchStandalone();
    }

    [sidoEl, zoneEl, regEl, maxPriceEl, minJrEl, maxGbdEl, trendEl, qEl, sortEl].forEach((el) => {
      if (el) {
        el.addEventListener("input", render);
        el.addEventListener("change", render);
      }
    });
  }

  function initGuideChecklist() {
    const list = document.getElementById("re-guide-check-list");
    if (!list) return;
    const boxes = Array.from(list.querySelectorAll("[data-re-guide-check]"));
    const progEl = document.getElementById("re-guide-progress");
    const resetEl = document.getElementById("re-guide-check-reset");
    const saveNoteEl = document.getElementById("re-guide-save-note");
    const STORAGE_KEY = "re_guide_checks_v1";

    let saved = {};
    let storageBlocked = false;
    let raw = null;
    try {
      raw = localStorage.getItem(STORAGE_KEY);
    } catch (_) {
      storageBlocked = true;
    }
    if (raw) {
      try {
        const parsed = JSON.parse(raw);
        if (parsed && typeof parsed === "object" && !Array.isArray(parsed)) saved = parsed;
      } catch (_) {
        saved = {};
      }
    }

    const syncUi = (persist) => {
      let done = 0;
      const stateMap = {};
      boxes.forEach((cb) => {
        const key = cb.getAttribute("data-re-guide-check");
        const on = Boolean(cb.checked);
        stateMap[key] = on;
        if (on) done++;
        const card = cb.closest(".re-check-card");
        if (card) card.classList.toggle("is-done", on);
      });
      if (progEl) {
        progEl.textContent = done === boxes.length && boxes.length > 0
          ? `완료 ${done}/${boxes.length} 🎉`
          : `완료 ${done}/${boxes.length}`;
      }
      if (resetEl) resetEl.hidden = done === 0;
      if (persist) {
        try {
          localStorage.setItem(STORAGE_KEY, JSON.stringify(stateMap));
          storageBlocked = false;
        } catch (_) {
          storageBlocked = true;
        }
      }
      if (saveNoteEl) {
        saveNoteEl.textContent = storageBlocked
          ? "임장·계약 직전 하나씩 체크해 보세요. (브라우저 저장 공간 제한으로 체크 상태가 임시로만 유지됩니다.)"
          : "임장·계약 직전 하나씩 체크해 보세요. 체크 상태는 이 기기에 자동 저장됩니다.";
      }
    };

    boxes.forEach((cb) => {
      const key = cb.getAttribute("data-re-guide-check");
      if (saved[key] === true) cb.checked = true;
      cb.addEventListener("change", () => syncUi(true));
    });
    if (resetEl) {
      resetEl.addEventListener("click", () => {
        boxes.forEach((cb) => { cb.checked = false; });
        syncUi(true);
        if (boxes[0] && typeof boxes[0].focus === "function") {
          try { boxes[0].focus(); } catch (_) {}
        }
      });
    }
    syncUi(false);
  }

  function initGuideDictionary() {
    const grid = document.getElementById("re-dict-grid");
    if (!grid) return;
    const cards = Array.from(grid.querySelectorAll("[data-re-dict-card]"));
    const searchEl = document.getElementById("re-dict-search");
    const clearEl = document.getElementById("re-dict-clear");
    const countEl = document.getElementById("re-dict-count");
    const emptyEl = document.getElementById("re-dict-empty");
    const resetEl = document.getElementById("re-dict-reset");
    const catBtns = Array.from(document.querySelectorAll("[data-re-dict-cat]"));
    const kwBtns = Array.from(document.querySelectorAll("[data-re-dict-kw]"));
    const total = cards.length;
    let activeCat = "all";

    const norm = (s) => String(s || "").toLowerCase().replace(/\s+/g, "");
    const searchHay = cards.map((card) => {
      const raw = card.getAttribute("data-dict-search") || card.textContent || "";
      return {
        raw: raw.toLowerCase(),
        compact: norm(raw),
      };
    });

    const applyFilter = () => {
      const qRaw = searchEl ? String(searchEl.value || "").trim().toLowerCase() : "";
      const qCompact = norm(qRaw);
      const tokens = qRaw ? qRaw.split(/\s+/).filter(Boolean) : [];
      if (clearEl) clearEl.hidden = !qRaw;

      let shown = 0;
      cards.forEach((card, idx) => {
        const cat = card.getAttribute("data-dict-cat") || "";
        const catOk = activeCat === "all" || cat === activeCat;
        let qOk = true;
        if (qRaw) {
          const hay = searchHay[idx];
          qOk = hay.compact.includes(qCompact) || tokens.every((tk) => hay.raw.includes(tk) || hay.compact.includes(norm(tk)));
        }
        const vis = catOk && qOk;
        card.hidden = !vis;
        if (vis) shown++;
      });

      if (countEl) {
        countEl.textContent = (activeCat === "all" && !qRaw)
          ? `전체 ${total}개`
          : `표시 ${shown}/${total}개`;
      }
      if (emptyEl) emptyEl.hidden = shown > 0;
      grid.hidden = shown === 0;
    };

    catBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        activeCat = btn.getAttribute("data-re-dict-cat") || "all";
        catBtns.forEach((b) => {
          const on = b === btn;
          b.classList.toggle("active", on);
          b.setAttribute("aria-pressed", on ? "true" : "false");
        });
        applyFilter();
      });
    });

    kwBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const kw = btn.getAttribute("data-re-dict-kw") || "";
        activeCat = "all";
        catBtns.forEach((b) => {
          const on = b.getAttribute("data-re-dict-cat") === "all";
          b.classList.toggle("active", on);
          b.setAttribute("aria-pressed", on ? "true" : "false");
        });
        if (searchEl) {
          searchEl.value = kw;
          try { searchEl.focus(); } catch (_) {}
        }
        applyFilter();
      });
    });

    if (searchEl) {
      searchEl.addEventListener("input", applyFilter);
      searchEl.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && searchEl.value) {
          e.preventDefault();
          searchEl.value = "";
          applyFilter();
        }
      });
    }
    if (clearEl) {
      clearEl.addEventListener("click", () => {
        if (searchEl) {
          searchEl.value = "";
          try { searchEl.focus(); } catch (_) {}
        }
        applyFilter();
      });
    }
    if (resetEl) {
      resetEl.addEventListener("click", () => {
        activeCat = "all";
        catBtns.forEach((b) => {
          const on = b.getAttribute("data-re-dict-cat") === "all";
          b.classList.toggle("active", on);
          b.setAttribute("aria-pressed", on ? "true" : "false");
        });
        if (searchEl) {
          searchEl.value = "";
          try { searchEl.focus(); } catch (_) {}
        }
        applyFilter();
      });
    }
    applyFilter();
  }

  async function refreshLiveRates() {
    if (document.body.getAttribute("data-market") !== "re") return;
    const statusEl = document.getElementById("re-rates-status");
    const cofixTail = (() => {
      if (!statusEl) return "";
      const txt = statusEl.getAttribute("data-orig-text") || statusEl.textContent || "";
      if (!statusEl.getAttribute("data-orig-text")) statusEl.setAttribute("data-orig-text", txt);
      const m = txt.match(/·\s*(COFIX.*)$/);
      return m ? ` · ${m[1].trim()}` : "";
    })();

    // R2-P1-11 (R3): 최초 SSR 스냅샷 수치를 보존해, 추후 실시간 요청 실패 시 스냅샷 수치로 정확히 복원!
    document.querySelectorAll("[data-live-bond]").forEach((el) => {
      if (!el.hasAttribute("data-snap-val")) el.setAttribute("data-snap-val", el.textContent || "");
    });
    document.querySelectorAll('[data-live-tk="KR5Y"]').forEach((pill) => {
      const v = pill.querySelector("[data-tk-val]");
      const c = pill.querySelector("[data-tk-chg]");
      if (v && !v.hasAttribute("data-snap-val")) v.setAttribute("data-snap-val", v.textContent || "");
      if (c && !c.hasAttribute("data-snap-chg")) {
        c.setAttribute("data-snap-chg", c.textContent || "");
        c.setAttribute("data-snap-cls", c.className || "tk-chg muted");
      }
    });

    const restoreBondSnap = (id) => {
      document.querySelectorAll(`[data-live-bond="${id}"]`).forEach((el) => {
        if (el.hasAttribute("data-snap-val")) el.textContent = el.getAttribute("data-snap-val");
      });
      if (id === "KR5Y") {
        document.querySelectorAll('[data-live-tk="KR5Y"]').forEach((pill) => {
          const v = pill.querySelector("[data-tk-val]");
          const c = pill.querySelector("[data-tk-chg]");
          if (v && v.hasAttribute("data-snap-val")) v.textContent = v.getAttribute("data-snap-val");
          if (c && c.hasAttribute("data-snap-chg")) {
            c.textContent = c.getAttribute("data-snap-chg");
            c.className = c.getAttribute("data-snap-cls") || "tk-chg muted";
          }
        });
      }
    };

    const markFallback = () => {
      ["KR1Y", "KR3Y", "KR5Y", "KR10Y"].forEach(restoreBondSnap);
      if (statusEl) {
        statusEl.textContent = `스냅샷 참고 (실시간 지연)${cofixTail}`;
        statusEl.setAttribute("data-live-state", "fallback");
      }
    };
    try {
      const r = await fetch("/api/re/live-rates");
      if (!r.ok) {
        markFallback();
        return;
      }
      const d = await r.json();
      if (!d || !d.ok || !d.bonds) {
        markFallback();
        return;
      }
      const kr5 = d.bonds.KR5Y;
      if (kr5 && kr5.value != null && Number.isFinite(Number(kr5.value))) {
        document.querySelectorAll('[data-live-tk="KR5Y"]').forEach((pill) => {
          const v = pill.querySelector("[data-tk-val]");
          const c = pill.querySelector("[data-tk-chg]");
          if (v) v.textContent = Number(kr5.value).toFixed(2) + "%";
          if (c) {
            if (kr5.change != null && Number.isFinite(Number(kr5.change))) {
              const ch = Number(kr5.change);
              c.textContent = (ch > 0 ? "+" : "") + ch.toFixed(2) + "%p";
              c.className = "tk-chg " + (ch > 0 ? "up" : ch < 0 ? "down" : "muted");
            } else {
              c.textContent = "";
              c.className = "tk-chg muted";
            }
          }
        });
      } else {
        restoreBondSnap("KR5Y");
      }
      // P1-10 + R2-P1-11 (R4): 모든 국고채 만기별 갱신, 미수신 만기는 즉시 스냅샷 수치로 개별 복원 + 관측일 지연 구분 표기!
      const labels = { KR1Y: "1년", KR3Y: "3년", KR5Y: "5년", KR10Y: "10년" };
      const bondDates = [];
      ["KR1Y", "KR3Y", "KR5Y", "KR10Y"].forEach((id) => {
        const b = d.bonds[id];
        if (!b || b.value == null || !Number.isFinite(Number(b.value))) {
          restoreBondSnap(id);
          return;
        }
        document.querySelectorAll(`[data-live-bond="${id}"]`).forEach((el) => {
          el.textContent = Number(b.value).toFixed(2) + "%";
        });
        if (b.observed_at) bondDates.push(String(b.observed_at).slice(0, 10));
      });
      if (statusEl) {
        const obs = d.observed_at ? String(d.observed_at) : "";
        const maxDate = bondDates.length ? bondDates.slice().sort()[bondDates.length - 1] : "";
        const lagNotes = [];
        ["KR1Y", "KR3Y", "KR5Y", "KR10Y"].forEach((id) => {
          const b = d.bonds[id];
          if (!b || b.value == null || !Number.isFinite(Number(b.value))) {
            lagNotes.push(`${labels[id]} 미수신·스냅샷`);
          } else if (maxDate && b.observed_at && String(b.observed_at).slice(0, 10) < maxDate) {
            lagNotes.push(`${labels[id]} ${String(b.observed_at).slice(5, 10)} 기준`);
          } else if (!b.observed_at) {
            lagNotes.push(`${labels[id]} 시각미상`);
          }
        });
        const lagTail = lagNotes.length ? ` (${lagNotes.join("·")})` : "";
        statusEl.textContent = (obs ? `국고채 실시간 (${obs})` : "국고채 실시간 갱신") + lagTail + cofixTail;
        statusEl.setAttribute("data-live-state", lagNotes.length ? "partial" : "live");
      }
    } catch (_) {
      markFallback();
    }
  }

  function init() {
    initLoanSimulator();
    initScreener();
    initGuideChecklist();
    initGuideDictionary();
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
