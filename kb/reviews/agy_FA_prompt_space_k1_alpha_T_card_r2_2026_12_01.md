---
title: "FA 프롬프트 — 우주 K1 LPSCl 열팽창 α(T) 카드 2 차 반박 (EY 반영 개정 1 + 사용자 결정 ①–⑧) — 보낼 곳 = agy"
date: 2026-12-01
updated: 2026-12-01
tags: [review, space-battery, thermal-expansion, md, npt, agy, prompt, letter]
letter: FA
track: space-battery
channel: agy
kind: prompt
status: 보냄 · 회신 받음 2026-12-01 (agy · GO 조건부 — `agy_FA_reply_space_k1_alpha_T_card_r2_2026_12_01.md` · 처분 `claude_FA_reconcile_space_k1_alpha_T_card_r2_2026_12_01.md`) · Codex 는 토큰이 열리면 같은 글
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = 우주배터리 · K1 α(T) (1저자 = 사용자). 대상 = 카드 `db/properties/space_k1_lpscl_alpha_T_estimand_2026_12_01.json` (결정 `D-2026-12-01-space-k1-lpscl-alpha-t` · **proposed** · 계산 0 건) · 1 차 = EY (agy · GO 조건부) → 카드 `⏩_개정_1_EY_반영_2026_12_01` · 사용자 결정 = 카드 `⏩_사용자_결정_2026_12_01` (④ = gabia 하나 · 나머지 권고대로).
> 회신은 `agy_FA_reply_space_k1_alpha_T_card_r2_2026_12_xx.md` (kb/reviews) 로 원문 보존 (`요청:` 역링크) · agy 판정은 ⚑보조 · 처분 뒤 비준.
> ⛔ 이 글에는 값을 싣지 않는다 (문헌 α · 우리 판독 값 없음 — 설계 · 문턱 · 규칙만) · 기계 이름 · 주소는 뺐다. ⬇ 아래 **보내는 글** (영어) 만 발송한다.

---

**[Space battery · K1 · thermal expansion · second round] The amended card after your conditional GO, plus the owner's decisions — please check that the changes close your first-round findings and that nothing can still be tuned after results**

## 0. What we are asking

In the first round you reviewed our report-quantity card for the volumetric thermal expansion of an argyrodite solid electrolyte (Li₆PS₅Cl) from classical machine-learned-potential NPT MD over −20 … 60 °C, and returned **GO (conditional)** with six P1 items and one additional P1 (equilibration). We folded every item into a card amendment and the owner of the work has now made the open design decisions. **Nothing has been computed for this quantity** — no pilot, no production, no validation run.
Please check (a) that each change closes the finding it answers without opening a new hole, and (b) that no remaining rule can be tuned after results are seen. For each question give a verdict (OK / change / ill-posed), a severity (P0 = the quantity or a comparison is undefined, or the design measures something else · P1 = a result would mislead without the change · P2 = wording or minor) and a concrete change. End with **GO / NO-GO for ratification**. Do not run calculations.

## 1. Context (unchanged from round one, condensed)

- **System and model.** Our DFT-relaxed 52-atom ordered cell of Li₆PS₅Cl (cubic metric, a ≈ 10.06 Å, Cl and free S²⁻ on distinct sites), tiled 2×2×2 (416 atoms). Potential: UMA uma-s-1p1, omat task.
- **Reported quantity.** α̅_V = average over n_c = 3 quenched Li configurations of α_c, the weighted least-squares slope of ln⟨V⟩_{c,T} against T over five in-window temperatures 253.15–333.15 K (20 K steps), from **isotropic (shape-fixed)** NPT at P_ext = 0 (pressure includes the kinetic term). Uncertainty = max(σ_within, σ_between); σ_within from block-averaged per-run errors; σ_between = sd(α_c)/√n_c. Two monitor temperatures (233.15 and 353.15 K) are run but do not enter the headline. α_L = α̅_V/3 is recorded as an isotropic assumption only. It is a **model value**, stored internally; outside, only same-method relative statements and method statements are made.
- **Ensemble.** Isotropic MTK NPT with Nosé–Hoover chains (thermostat damping 100 steps, barostat damping 1000 steps), dt 2 fs, 20 ps equilibration discarded. The same three configurations at every temperature (paired design), fresh velocity seeds per run.
- **Gates.** G0 tool with negative selftests committed before results · G1 static UMA EOS vs our DFT EOS on the same structure and protocol (V₀ within 1 %, B₀ within 20 %, B′ within 1.5) · G-mode fast-inference gate · G2 per-run validity · G3 fluctuation vs response bulk modulus at 293 K within 20 % · G4 resolution target · G5 configuration agreement (χ², p ≥ 0.01, else configurations 4–5, else label) · G6 NVT thermal-pressure route within 2σ of the NPT slope · G7 finite size 3×3×3 at the window ends · G8 DFT–UMA potential-pressure temperature slope on 52-atom thermal snapshots (|δα| ≤ 1×10⁻⁵ K⁻¹) · G9 quasi-harmonic quantum ratio R(T), recorded only.

## 2. What changed since your review (card amendment 1 — written before any result)

- **Your Q1 (curvature, end values).** The quadratic term is judged from all seven points (including the two monitor points) with the coefficient c's block-averaged standard error; the end values α_V(253) and α_V(333) = b + 2c(T − T̄) are reported next to the headline only if |c| ≥ 2σ_c. The window strain Δε_V = α̅_V ΔT is a derived record.
- **Your Q2 (G6 volume, equipartition, dt).** The fixed-volume NVT runs of G6 and the ±1 % volumes for B_T are centred on ⟨V⟩_NPT(293 K), not on the 0 K volume. G2 adds per-element kinetic temperatures (Li, P, S, Cl each within ±3 % of the target). The 1 fs dt control records the extended-Hamiltonian drift.
- **Your Q3 (flexible-cell control thresholds).** One 293 K flexible-cell run. If any angle deviates from 90° by more than 1.5°, the axis-length anisotropy exceeds 1.5 %, or |V_flex − V_iso|/V_iso exceeds 1.0 % (or the run falls into another basin), the reported quantity is renamed "shape-constrained ordered-model α̅_V,iso (cubic metric unstable)". Δ⟨σ_dev⟩(T) is recorded against B_T α̅_V ΔT.
- **Your Q4 (pilot, table).** The run-length pilot is at 333 K (largest fluctuations). The result table always lists each configuration's α_c ± σ(α_c), so the two degrees of freedom behind σ_between are visible.
- **Your Q5 (hop monitor).** Only inter-cage Li hops are counted; intra-cage 48h ↔ 48h hops are not. Cages are assigned on the ideal anion framework (the same geometry as our site-occupancy tool). Numeric upper limits for 333 and 353 K are to be written into the card before the pilot; a temperature point above its limit is kept in the slope with a "configuration changed" flag (not dropped).
- **Your Q6 (R(T)).** Mode Grüneisen parameters from the dynamical-matrix perturbation, γ_i = −(V / 2ω_i²) e_iᵀ [(D(1.01 V₀) − D(0.99 V₀)) / 0.02 V₀] e_i (no mode matching by order). R(T) is undefined if more than 1 % of the non-translational modes are imaginary beyond 0.3 THz, or if any framework (P, S, Cl) mode is imaginary.
- **Your Q7 (G8 reweighting).** First-order perturbation with the covariance term: δ⟨P⟩ = ⟨ΔP⟩_UMA − β Cov_UMA(P_UMA,pot, ΔU); both terms are reported separately and summed, per temperature, from the same DFT single points. The overlap diagnostic σ(βΔU) is recorded. If σ(βΔU) > 2, or |δα| with the covariance term exceeds 1×10⁻⁵ K⁻¹, G8 reads "non-perturbative mismatch (first-order check not possible)".
- **Your Q8 (G7, dt, cap).** The 3×3×3 control uses its own configuration made by the same 600 K anneal and is compared with the 2×2×2 α̅_V including σ_between, at 2σ. The 1 fs dt control passes if ⟨V⟩ at 353 K differs by less than 2σ_comb. If the cost cap stops the work before G6 and G8 are complete, the result is "incomplete · provisional" — not ratifiable and not a headline.
- **Your extra P1 (equilibration).** The 333 K pilot checks that the initial volume transient has died out within the 20 ps discard. If not, the discard is lengthened to one common value for all runs (never per temperature).

## 3. The owner's decisions (made after your first round, before any result)

1. α in absolute terms stays an internal model value; outside, only same-method relative differences and method statements.
2. Comparisons only with same-method partners, in later cards; literature α partners carry a "mixed-method difference" label.
3. One composition first (the host electrolyte); a second composition only by a later amendment after G1, G6 and G8 pass.
4. All runs that enter α on **one machine and one software build** (a 48 GB GPU workstation); the queue means the earliest start is late December, so the whole set may run over several weeks.
5. Cost cap 450 GPU-hours; a minimum set (≈ 200 GPU-hours) ends at a pre-declared stopping point, where the owner decides whether to continue.
6. The single flexible-cell control is allowed (not a reported quantity).
7. Target σ(α̅_V) ≤ 5×10⁻⁶ K⁻¹ (absolute; one tenth of a planning α of 5×10⁻⁵ K⁻¹).
8. This card does not change any downstream screening rule; a downstream card can reopen only under its own pre-declared conditions.

## 4. Questions

- **Q1 (closure).** Does each change in §2 close the first-round finding it answers? Name any finding that is only partly closed, and any new ambiguity a change introduces.
- **Q2 (curvature rule).** Using the two monitor points to judge curvature while the headline uses only the five window points — is that consistent and free of tuning? Is |c| ≥ 2σ_c the right trigger for reporting end values?
- **Q3 (G8 thresholds).** Are σ(βΔU) > 2 as the overlap-loss criterion and the 1×10⁻⁵ K⁻¹ limit (now with the covariance term) sensible for 52-atom snapshots used to judge 416-atom production? What snapshot number per temperature would you require at minimum?
- **Q4 (hop limits).** We must fix numeric inter-cage hop limits for 333 and 353 K before the pilot. Please propose a rule (for example a fraction of Li atoms that leave their cage and stay away longer than a set time) and say whether "flag, do not drop" is the right handling.
- **Q5 (rename rule).** If the flexible-cell control triggers the rename, should the headline still be reported under the new name, or withheld? Should the thresholds scale with the run's own fluctuation size instead of being fixed?
- **Q6 (provisional label).** Is "incomplete · provisional, not ratifiable" enough to prevent a cap-stopped result from being quoted, or should such a result not be written to the internal registry at all?
- **Q7 (one machine over weeks).** With all runs on one machine over several weeks, should the software environment (potential checkpoint, library versions, driver) be hashed and checked before every run, and should the run order across temperatures and configurations be randomized to decorrelate any slow drift from T?
- **Q8 (anything else).** Any way the quantity or a comparison remains undefined, or a rule could still be tuned after results.

## 5. Reply format

One block per question: `Qn — verdict · severity · reason (one paragraph) · concrete change`. Then anything outside Q1–Q8 you consider P0/P1. Final line: `GO` or `NO-GO` for ratification (if GO is conditional, say on which changes).
