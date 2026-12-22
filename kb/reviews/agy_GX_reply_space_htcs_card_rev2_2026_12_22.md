---
title: "agy GX 회신 (⚑보조) — 우주 HTCS 1호 카드 개정 2 (3b889b39f) — NO-GO · 지금 닫기 권고 · P0 4 (라벨과 실험 조건의 섞임 · 등급 기준의 한쪽만 고침 · 경쟁상 규칙 · 되풀이 시험의 최댓값) · P1 7 · P2 5 · Q1–Q9"
date: 2026-12-22
updated: 2026-12-22
tags: [review, space-battery, htcs, screening, solubility, uma, estimand-card, agy, reply, letter]
letter: GX
track: space-battery
channel: agy
kind: reply
status: "수령 2026-12-22 (사용자 붙여 넣음 · 전체 회신서 + 증거 ZIP 27 항목 반입 → kb/reviews/agy_GX_reply_evidence_2026_12_22/ · SHA256SUMS 26 일치 · 회신 원문 sha256 ec09d23d994756d3…) · ⚑보조 · 우리 재현 → kb/reviews/claude_GX_repro_2026_12_22/agy_repro.py · 대조표 claude_GX_reconcile_space_htcs_card_rev2_2026_12_22.md · 카드는 안 고침"
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GX_prompt_space_htcs_card_rev2_2026_12_22.md` (Codex 와 같은 글 · 서로의 회신은 안 붙임) · 증거 `kb/reviews/agy_GX_reply_evidence_2026_12_22/` (ZIP sha256 `f9ba259905b5c3dd…`) · 대조표 `kb/reviews/claude_GX_reconcile_space_htcs_card_rev2_2026_12_22.md`

> ⚑보조 — agy 판정은 Codex 판정과 같은 무게로 '확인됨' 처리하지 않는다 (반박 두 곳 규칙). 아래는 증거 ZIP 의 회신 마크다운 원문 그대로 · 맨 아래 부록은 사용자가 붙여 넣은 agy 창 요약 (업로드 경로만 뺌).
> 회신의 '지금 닫기' 는 리뷰어의 권고다. 결정 `D-2026-12-22-space-htcs-solubility-map` 은 그대로 proposed 다.

**NO-GO** for ratifying `db/properties/space_htcs_estimand_2026_12_22.json` at `3b889b39f` (recommend **closing now** under `§10 Q9` option 2 — *"a test cannot be built from the published labels"* — until ≥ 2–3 verified heat-treated metal-only `Li₆PS₅Cl` controls exist; and even if overridden to run Stage 2 strictly as a non-validating exploratory probe, **3 mechanical P0 defects** and **7 P1 defects** block ratification as written).

Revision 1 + Revision 2 represent a major engineering improvement over GW: **15 of our 27 GW items are cleanly closed** (0 K verdict column, disordered-host `mix_ts` as flag-only, Stage 1 record-only, `W6` removed, `Al3` verified in pure `Li₆PS₅Cl`, `Ca2` promoted, Stage-4 amendment moved before Stage 3, `Cu1` timing run, `G5` FCC `Imm2`-preserving doubled cell `14.22 Å`, deterministic stop-and-close rules, `htcs_designs.py --selftest` 185/185, and all Revision-2 counts/probabilities internally exact). However, after inspecting **24 cropped original paper pages** across every control paper and running independent code, LP, permutation, descriptor, and Monte Carlo audits, the Revision-2 `5/5` card fails both **scientifically** (complete M-only & site confounding, correlated-block nulls at `6.9–10.0%`, trivial rulers `q×Z` / `k_th` / `|q−q_site|+c·Z` passing both G4 and G6, and a false decision-theoretic symmetry in `§10 Q9`) and **mechanically** (new P0 asymmetric `cuts()` + dead-code `틀린_대조` bug directly triggered by promoting `Ca2+`, plus still-open GW P0s on `G3` `Li₆PS₅Cl` self-inclusion / 4-Cl wall / uncapped MP shell and `G1(b)` 9-cell uncapped median loophole).

---

## Verification Scope & Read-Only Integrity (`3b889b39f`)

- **Isolated read-only audit:** Detached checkout at `3b889b39f` (`3b889b39f8ee37c7c7afe1439129b54f2ae7e327`, `git status --porcelain == ""` verified before and after). Zero UMA runs, zero DFT runs, zero jobs submitted, zero new MP API calls, zero repository changes. Only our own earlier GW reply was consulted; zero other GW/GX replies or `claude_GW_reconcile*` tables were opened.
- **Primary SHA-256 verified:**
  - `db/properties/space_htcs_estimand_2026_12_22.json`: `fe0faf67e13803c6221f93cd25e0d5c512868aa2386e932a3e0b068f5f14214d` (matches `db/governance/decisions.json:18988` `D-2026-12-22-space-htcs-solubility-map`, `proposed`).
  - `db/properties/space_htcs_designs.json`: `a91445921112c0a5381015db6af6389a96db2f0e6d17ef87df2f0721b07aeb2a`.
  - `tools/space/htcs_designs.py`: `821a45c51ffc72fef5dacfe0bbffa46800d864d958a33cd95d576a894fd68087`.
  - `db/structures/comp1_V0_k444.cif`: `1ef12658d2c64346485da32038caf6503b037faa9b1355c03ed1a5b7961b3aa1`.
- **Baseline tool reproduced:** `--selftest` **185/185**, `check` **✅** (`카드 = 봉인 표 = 다시 만든 목록 = digest 인용 = 결정 원장의 해시`, `digest_대기 = []`), `shape` (`96.3%/92.8%`, `94.3%/88.8%`, `0.0000` halide spread), `geometry` (`136` holes, `28` voids, `16` ops, `ALL ≤ 4.5 Å = {Li3:44, Li4:87, P3:34, P7:21}`, `G5` `14.22 Å` preserving exact `Imm2` symmetry `n_ops=32, pg_order=4`).
- **Original pages directly visually inspected (`24` cropped PNGs under `litdb/figures/`):**
  - `adeli2021` (`fig_S1`, `fig_S3`, `txt_p3`, `txt_p4`, `txt_p5`, `fig_S6`, `fig_S7`, `tab_S7`), `choi2022` (`fig_2`, `txt_p5`), `zhang2020` (`fig_2`, `txt_p3`), `shanbhag2026` (`fig_2`), `jung2026` (`fig_1`), `liyaru_gaf3` (`fig_1`), `jang2023` (`fig_1`), `li2024` (`fig_1`), `xu2026` (`fig_2`), `wang2025` (`fig_1`), `yang2025` (`fig_1`), `ma2024` (`fig_1`), `wu2026` (`fig_2`), `muy2025` (`fig_6`), `choi2025` (`fig_1`).
  - **Not seen as original pages (digest/text or external web summary only):** `hikima2020`, `toan2024`, `kang2023`, `ko2026 (10.1002/bkcs.70185)`, `hwang2024 (10.1021/acsaem.4c02036)`, `cho2025 (10.1039/d5qm00394f)`.

---

## Findings (P0–P2 at `3b889b39f`)

### P0 — Blocking Defects (4 Items)

1. **P0-1 · Confounded `5/5` control table, correlated-block null breach (`6.9–10.0%`), trivial rulers passing G4 + G6, and false symmetry in `§10 Q9` (Scientific blocker — close now)** [`reproduced`; `saw original pages` for all 13 control papers]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§1a:L33–37`, `§2-3:L142–364`, `§4 G4:L467–473`, `§10 Q9:L576`, `솔직한_예상:L579–582`, `machine.controls:L620–773`, `machine.G4:L774–818`; `tools/space/htcs_designs.py:521–651`.
   - **Concrete failing case:**
     1. **Complete M-only & site confounding:** `0/5` hardly-soluble controls (`Y, La, Nd, Sb, Ta`) are metal-only in `Li₆PS₅Cl` (vs `3/5` solubles), and **`5/5` insolubles are P-site co-doped/mixed-halide vs `4/5` solubles Li-site** (two-sided Fisher exact **`p = 0.0476`**). In **both (`2/2 = 100%`)** elements with paired metal-only vs co-doped papers (`Zn²⁺`, `Ga³⁺`), co-doping flips the label across `0.10`, and `Cl=1.25` lowers `Ca²⁺` and `Al³⁺` too (`adeli2021` `txt_p4`, `fig_S6` — *saw original pages*).
     2. **Correlated-block null breach:** All 5 insolubles belong to just **2 chemical families** (`RE3 = {Y, La, Nd}` and `Q5 = {Sb, Ta}`), and `{Mg, Ca}` form `AE2`. Exact permutation nulls jump from IID `49/2400 = 0.0204` to **`29/420 = 0.0690`** (`RE3` tied, `3.38×`), **`3/35 = 0.0857`** (`RE3 + Q5`, `4.20×`), **`1/10 = 0.1000`** (`RE3 + Q5 + AE2`, `4.90×`), and **`1/4 = 0.2500`** (`12.2×`) under favorable charge order `{1,2,4}<3<5` + noise. In 500,000-trial Gaussian block-correlated MC, the `RE3+Q5` / `RE3+Q5+AE2` nulls cross `0.05` at modest within-family correlation `ρ ≈ 0.57–0.70` (`0.0573` / `0.0640` at `ρ = 0.70`).
     3. **Trivial wrong-reason rulers pass BOTH G4 and G6 and emit confirmed picks:** Across 87 1D descriptors (`174` tests), **3 unrelated 1D descriptors** pass G4 (`thermal_conductivity_W_mK` `U = 0.0/25`, `thermal_diffusivity` `U = 0.0/25`, `specific_bulk_B_over_rho` `U = 2.0/25`); **9/9** simple 2-feature composites pass (`q×Z` `U=0`, `q×mass` `U=0`, `q²×Z` `U=0`, `q+0.05·Z` `U=0`, `q×r6` `U=0`, `1.5·|q−q_site|+0.05·Z` `U=1`); `|q−q_site| + c·Z` passes across `c ∈ (0.0270, 0.2500)` (**`4.8×` wider** than GW's `[0.017, 0.058]`); and **`12.01%`** of random 4-feature `(q, Z, r6, χ_P)` linear combos pass G4. Run through `htcs_designs.judge()` on all 76 rows, `q×Z` passes G4 + G6 (`IQR=1.370, SD=0.605`) and outputs confirmed picks `{1:[Na1, K1], 3:[B3]}` while grading `Cs1/K1/Rb1` soluble and `Sn4` insoluble; `1.5·|q−q_site|+0.05·Z` passes G4 + G6 (`IQR=2.625, SD=1.007`) with picks `{1:[Na1], 2:[Zn2], 3:[B3], 4:[Ti4], 5:[V5]}`.
     4. **False symmetry in `§10 Q9` (`L576`):** On Stage-2 **fail**, `L582` itself admits you cannot separate UMA error from co-doped labels (30–51 GPU-h spent with no diagnostic gain). On Stage-2 **pass**, UMA is indistinguishable from `q×Z`/`k_th`/correlated nulls yet unlocks Stage 3 (60–170+ GPU-h) for a `§1a`-narrowed claim that no longer answers lattice entry or `K4` (`L28`).
   - **Smallest fix:** Close the card now under `§10 Q9` option 2 (*"시험을 만들 수 없다"*) until ≥ 2–3 verified heat-treated M-only `Li₆PS₅Cl` controls exist (specifically at least `+1` heavy `q=4` soluble such as verified `Sn⁴⁺` + `+1` `q=4` M-only insoluble such as `Zr⁴⁺`/`Ti⁴⁺`, driving exact `RE3+Q5` block null to `431/15120 = 0.0285` and killing both `q×Z` and every `|q−q_site|+c·Z`, plus `+1` low-`k_th` heavy soluble to kill `k_th`).

2. **P0-2 · [NEW] Asymmetric `cuts()` (`max(good)` vs `poor[1]`) + 100% dead-code `틀린_대조` for `GOOD` controls, directly triggered by `Ca²⁺` promotion** [`reproduced`]
   - **Location:** `tools/space/htcs_designs.py:554–559, 571, 661`; `space_htcs_estimand_2026_12_22.json` `§2-4:L422`, `솔직한_예상:L581`.
   - **Concrete failing case:** Revision 1 made `T_poor = poor[1]` (2nd-lowest poor) robust to 1 `POOR` outlier under `U ≤ 3`, **but left `T_good = max(good)` unrobust**. Card `L581` itself warns that `muy2025` DFT places newly promoted `Ca²⁺` (guarded by ZERO `must_pairs`!) in `거의 안 녹는 쪽`. When `good = [Ag:0.00, Mg:0.05, Si:0.10, Al:0.15, Ca:1.25]` and `poor = [Ta:0.80, Y:0.90, La:1.00, Nd:1.50, Sb:1.60]`:
     - `G4` **PASSES** (`U = 3.0 ≤ 3`, `어긋난_꼭_짝 = []`).
     - `cuts()` returns **`T_good = 1.25 > T_poor = 0.90`**!
     - `'녹는 쪽'` inflates to `≤ min(1.25, 0.90 − 0.10) = 0.80` (grading `Na1 = 0.75`, `Sr2 = 0.79`, and `POOR Ta5 = 0.80` as `'녹는 쪽'`), while `'안 녹는 쪽'` collapses to `≥ max(0.90, 1.25 + 0.10) = 1.35` (grading `Ba2 = 1.30` and `Y3/La3` as `'애매'`). In 100,000-trial MC with `Ca +0.40 eV`, **`T_good ≥ T_poor` occurs in `29.62%` of all passing runs!**
     - **`틀린_대조` (`L661`) falsely blames `['Ta5']` and hides `Ca2`:** because `grade()` requires `v >= max(good) + w` for `'안 녹는 쪽'`, and every `k ∈ GOOD` satisfies `v <= max(good)`, the `{GOOD: '안 녹는 쪽'}` branch at `L661` is **mathematically unreachable dead code** — even `Ca2 = +100 eV` can never appear in `틀린_대조`!
   - **Smallest fix:** Make `cuts()` symmetric (`sorted(good)[-2], sorted(poor)[1]`, requiring `len(good) >= 2`), update `§2-4:L422`, and add a `Ca2`-outlier regression test to `selftest()`.

3. **P0-3 · [STILL OPEN from GW `P0-5`] `G3` still fails to exclude `Li₆PS₅Cl`/argyrodites from `E_LP`, keeps the 4-Cl starvation wall in primary `⑧₀` (breaking Stage-2 vs G5 consistency), and leaves MP competing phases uncapped** [`reproduced`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§2:L83`, `§2-1:L118`, `§4 G3:L466`, `§8:L541, L553`; `tools/cascade/dissolution_energy.py:95–109, 201–212, 275–305`; `db/properties/lpscl_li2s_hull_layer0_2026_09_11.json:81`.
   - **Concrete failing case:**
     1. `G3:L466` specifies `"MP 의 hull 위 값이 있고 ≤ 0.10 eV/atom 이며 폐기되지 않은 상 전부"` with **zero exclusion of `Li₆PS₅Cl` or argyrodite-isostructural `Li–M–P–S–Cl` phases**. The repo's own `lpscl_li2s_hull_layer0_2026_09_11.json:81` proves **`mp-985592` (`Li₆PS₅Cl`) has `E_above_hull = 0.0829 ≤ 0.10 eV/atom`**! Thus `Li₆PS₅Cl` (and any MP doped argyrodite `≤ 0.10`) enters `E_LP` directly and corrupts both host and doped LP baselines.
     2. Keeping dilute-limit LP (`K = 1000`, `L83`) record-only (`등급에 안 쓴다`) leaves the 4-Cl starvation wall (`4 Cl < 6 Cl`) active in primary `⑧₀` for `q = 3..6` chloride formers (`Li₃MCl₆`, `Li₂MCl₆`, `MCl₅`, `MCl₆`). This makes 52-atom Stage-2 `Y3` (`4 Cl`, capped at `2/3 Li₃YCl₆`) thermodynamically inconsistent with 104-atom `G5` `Y3` (`8 Cl`, full `1.0 Li₃YCl₆`, `+3.39 eV/M` artificial shift in active-chloride probe!).
     3. Without `max_sites` / `max_per_formula` caps, the local MP 2026.09.28 3-element 27-M `li2s_stage0` shell **already contains `915` unique `E_hull ≤ 0.10` phases** (`101` `ZnS`, `21` `S`, `23` phases with `nsites ≥ 100` up to 191-site `Zr₆₄S₁₂₇` and 160-site `SCl₄`), refuting the `~1,500` phases / `2–4 h` estimate (`L118, L541`) for a 5-element 58-M query. (`dissolution_energy.py` itself is still unchanged; deferred to G0 runner commit.)
   - **Smallest fix:** Explicitly exclude `Li₆PS₅Cl` and argyrodite-isostructural `Li–M–P–S–Cl` phases in `G3:L466`; make dilute-limit LP (`K = 1000`, zero extra UMA cost) the primary `⑧₀` LP (or remove the 52-vs-104-atom Cl inconsistency); pin `max_sites = 100` (with fallback) and `max_per_formula = 3` before locking budget caps.

4. **P0-4 · [STILL OPEN from GW `P0-6`] `G1(b)` shrunk `13 → 9` cells with no `max(|d₁₂|)` cap and silently drops `Li4` to `0` cells if `Si4@Li` fails G2** [`reproduced`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§4 G1:L464`, `§2-4:L429`; `tools/space/htcs_designs.py:607–610`.
   - **Concrete failing case:** Dropping `Ga3` and `In3` from `POOR` reduced sampled controls from 13 to **9** (`4 P3 + 4 Li3 + 1 Li4`). Because `htcs_designs.py:609` checks only `median(gaps) <= 0.10 eV` (merely recording `최대`), **4 of 9 cells (`44.4%`)** — including `Si4@Li` and 3 `Li3` controls — can fail convergence by `1.50 eV` while `G1` passes (`median = 0.01`, `w₈ = 0.10`). In MC, `max(gap) > 0.25 eV` slips past `G1` in **`18.6%` (`σ_b=0.08`) to `61.9%` (`σ_b=0.12`)** of passing runs. Worse, if `Si4@Li` fails G2 (`None`), `L607` omits it silently and passes `G1` on 8 cells with **ZERO `Li4` cells tested**!
   - **Smallest fix:** Require `median(gaps) <= 0.10 eV` AND `max(gaps) <= 0.25 eV` (and forbid silent omission of the sole `Li4` cell `Si4@Li`, or include ≥ 2 `Li4` cells in `G1`).

---

### P1 — Important Defects to Fix Before Any Exploratory Run (7 Items)

1. **P1-1 · [NEW] Half-failed 2-site `GOOD` control uses mismatched sites across `평균` vs `묶음 1` vs `묶음 2` in `judge()`** [`reproduced`]
   - **Location:** `tools/space/htcs_designs.py:537–551, 603–604, 642`; `space_htcs_estimand_2026_12_22.json` `§2:L64`.
   - **Concrete failing case:** Suppose `Si4` has `Li: [-0.50, None]` (batch 2 failed G2) and `P: [0.50, 0.50]`. Because `L604` permits a `GOOD` control to drop 1 site, `judge()` continues: `평균` and `묶음 2` drop `Li` and use `P = 0.50`, **but `lowest(..., batch=0)` (`묶음 1`) sees `[-0.50]` (no `None`!) and uses `Li = -0.50`**, directly violating `§2:L64` (*"묶음 하나가 비면 그 자리는 없는 것으로 친다"*), splitting `기준` (`평균: 0.50, 묶음 1: 0.15, 묶음 2: 0.50`) and pushing 20 candidates to `'보류'`.
   - **Smallest fix:** Before `L603`, mask any control site containing `None` to `[None, None]` across all 3 columns so `평균`, `묶음 1`, and `묶음 2` evaluate the exact same surviving site set.

2. **P1-2 · [NEW] `G4` 3-column conjunction (`평균 ∧ 묶음 1 ∧ 묶음 2`) drops true-model power by `5–27 pp` with zero gain against systematic confounders, and is omitted from `machine`** [`reproduced`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§4 G4:L472`, `machine.G4:L774–818`, `machine.thresholds:L965–969`; `tools/space/htcs_designs.py:599, 613, 616`.
   - **Concrete failing case:** In 30k–100k MC, requiring `G4` on all 3 columns instead of `평균` cuts power by **`-4.8 pp` (`0.50/0.15/0.08`)**, **`-12.9 pp` (`0.30/0.15/0.08`)**, **`-18.9 pp` (`0.30/0.10/0.10`)**, up to **`-27.4 pp` (`0.25/0.10/0.12`)**, while leaving systematic confounder FPR completely unchanged (`2.19% → 2.19%`) because deterministic confounders pass batch 1 and batch 2 identically. Also, `machine.G4`/`thresholds` omit tie semantics (`0.5` in `U`, strict `<` on `must_pairs`) and the 3-column conjunction.
   - **Smallest fix:** Gate `G4` on 2-batch `평균` (using hardened `G1` `max` cap for batch repeatability), report per-batch `G4` as diagnostics, and record tie/batch rules in `machine`.

3. **P1-3 · [NEW] Revision-2 `미정` knock-on: `Zn2/Ga3/In3` pick-pool leak, missing `In3` side-by-side comparison, and Stage-2 `기록만` pre-Stage-4 leak** [`reproduced` / `read only`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§2-1:L109–110`, `§4:L483`, `§8:L548`; `tools/space/htcs_designs.py:644`.
   - **Concrete failing case:** (a) Moving `Zn2`, `Ga3`, `In3` to `미정` puts already-verified experimental dopants (`Zn2` `0.20`, `Ga3` `0.15`) back into `pool` (`27` rows), where they can displace genuinely untested candidates in `q=2` (`5` rows) and `q=3` (`11` rows); (b) `§2-1:L110` and `§4:L483` specify comparing co-doped vs metal-only cells for **`Zn · Ga`** only, **omitting `In3`**, even though `In3` (`미정`, `order_group=1`) ALSO runs in Stage 3's first 43 cells and has `In (P 자리) + 3 F` in `같이_넣은_판`; (c) running `Zn+O, Ga+3F, In+3F` in Stage-2 `기록만` (`L109`) leaks candidate-adjacent energies **before** Stage-4 DFT rules are ratified (`L548`).
   - **Smallest fix:** Explicitly exclude `OPEN` (`Zn2, Ga3, In3`) from `pool` (or state why already-known dopants may win shortlist slots); add `In3` alongside `Zn · Ga` in `L110` and `L483`; move Stage-2 `기록만` cells (`Cu, Ge, Si+2O, Zn+O, In+3F, Ga+3F`) after Stage-4 rule ratification (run with Stage 3).

4. **P1-4 · [NEW] `Si⁴⁺` label asymmetry & `Al³⁺` single point of failure** [`reproduced`; `saw original pages` `jung2026_fig_1`, `zhang2020_fig_2/txt_p3`, `choi2022_fig_2/txt_p5`, `adeli2021_fig_S6/txt_p5`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§2-3:L172–197`, `machine.controls:L639–664`, `machine.G4:L784–793`; `tools/space/htcs_designs.py:508`.
   - **Concrete failing case:** (a) `Si⁴⁺` pairs P-site **+2 O** `x_s = 0.20` (Jung 2026, XPS `Si–O` > `Si–S`) with Li-site Si-only `x_2 = 0.20` (Zhang 2020 `◆` impurities at `0.20`, while Adeli 2021 p. 5 writes `"Si4+ or Zr4+ doping was not feasible"` without `x`); solely because `0.20` is not `< 0.10`, `label_class(0.20, 0.20)` labels `Si4` `녹음` while UMA runs O-free `Li₆PS₅Cl`. (b) `Al³⁺` carries **3/3 (`100%`) of G4(b) same-`q` pairs** (`Al < Y, La, Nd`), yet Choi 2022 has a broad polyimide background (`10–30°`), zero Al-only Rietveld, and none of Choi/Adeli/Zhang proves Li vs P site; a `+0.30 / +0.50 eV` bias on `Al3` (flagged by `muy2025`, `L581`) drops G4 power to **`55.5% / 18.4%`**.
   - **Smallest fix:** Mark `Si⁴⁺` as `약함` (O-co-doped `x_s` vs failing Si-only `x_2`) alongside `Mg/Nd/Sb`, and treat `Al³⁺` fragility as an explicit reason to add verified M-only `q=3`/`q=4` controls before running G4.

5. **P1-5 · [NEW] Un-digested literature citations bypass `litdb` & `htcs_designs.py check`** [`reproduced`; `original pages NOT seen` for these 3 papers]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§1a:L36`, `§2-3:L347, L405–416`, `출처:L999`.
   - **Concrete failing case:** `Hikima 2020` (`10.1039/d0ra02545c`), `Toan 2024` (`10.1039/d4ra02621g`), and **`Kang 2023` (`Sn⁴⁺`, `10.3390/ma16072751`, `L347`)** have **zero `litdb/papers/` digests** (`L999` admits citing Hikima/Toan outside `litdb`, and `Kang 2023` has no digest or figure check despite excluding `Sn⁴⁺` — a potential `q=4` M-only control!).
   - **Smallest fix:** Add figure-verified `litdb/papers/` digests for `Kang 2023`, `Hikima 2020`, and `Toan 2024` (plus `Hwang 2024` `10.1021/acsaem.4c02036`, see Q7) before any decision.

6. **P1-6 · [PARTIALLY OPEN from GW `P1-5` & `P1-3`] Global `> 8` tie cancellation bug & open-4f / `Te⁴⁺` / `q=5` shortlist issues** [`reproduced`]
   - **Location:** `tools/space/htcs_designs.py:76–81, 660–663`; `space_htcs_estimand_2026_12_22.json` `§2-5:L441`, `§2-0:L93`.
   - **Concrete failing case:** (a) `htcs_designs.py:663` (`후보_확정: len(names) <= 8`) still cancels clean single winners in `q = 1, 2, 4, 5` whenever `q = 3` has a 5–6-way tie; (b) 4 spin-active open-4f lanthanides (`Gd3, Dy3, Ho3, Er3`) and toxic `Te4` remain in `pool`, while `q = 5` has shrunk to just **2 candidates** (`Nb5`, `V5`).
   - **Smallest fix:** Apply the tie cap per `q`-group (cancelling only the tied group, not all groups); exclude spin-active open-4f and `Te4` from `pool` (keep on map).

7. **P1-7 · [PARTIALLY OPEN from GW `P1-7`] 9 remaining `htcs_designs.py check()` silent holes & crashes** [`reproduced`]
   - **Location:** `tools/space/htcs_designs.py:111–112, 679–705, 723–774`; `space_htcs_estimand_2026_12_22.json` `machine:L585–988`.
   - **Concrete failing case:** Mutating `designs['inputs']` SHA-256s, `designs['host_cell']`, `designs['mp_database_version']`, `card['results_seen']=True`, `card['citable']=True`, or any prose section (`§2-3`, `§4`, `§8`) all pass `check()` silently; `read_json()` (`L111`) lacks `object_pairs_hook` for duplicate keys; `machine` lacks SHA-256 `pins` (`comp1_V0_k444.cif`, `designs.json`, `S6`, `OXI`, MP version, UMA checkpoint); `check_labels()` (`L694–699`) accepts `1`-char/whitespace quotes (`"0"`), duplicate quotes, formula-only quotes (`Ge4` `L764`), `..` path traversal in `digest`, and `x_single_max=True` (`True > 0.1` in Python!), and crashes with `TypeError`/`KeyError` on malformed `also` or missing `id`.
   - **Smallest fix:** Add `no_dup_pairs` hook, `machine.pins` SHA-256 checks, `designs` metadata & `§2-3` prose parity checks, strict path confinement under `DIGESTS`, `not isinstance(x, bool)` numeric checks, `len(quote.strip()) >= 6` + unique `(digest, quote)` checks, and defensive type guards.

---

### P2 — Precision, Wording & Minor Polish (5 Items)

1. **P2-1 · Residual wording overclaims contradicting `§1a`/`§5b` + factually inaccurate `G6` parenthetical** [`read only`]:
   - `솔직한_예상:L579` (`"'아는 도펀트가 실제로 들어가는 쪽인지'"`), `§2:L65` (`"낮을수록 들어가기 쉽다"`), `§1_등급_이름의_뜻:L32` (`"단상으로 많이 들어갔다고"`), `§0:L28` & `decisions.json:18983` (`"들어가는지는 ... K4 전에 해도 버려지지 않는다"`), `§3:L451` (`"잘 녹는 것처럼"`), `§2-1:L110` (`"더 많이 들어갔다"`), and `§4 G6:L476` (`"축 ① 을 떨어뜨린 잣대를 그대로"` — Bundle 2 did not drop axis ①). Rewrite to paper-reported single-phase wording and drop the inaccurate `G6` parenthetical.
2. **P2-2 · Unpinned `G5` / 1-batch RNG details & `§2` host scaling prose** [`reproduced` / `read only`]: `§4 G5:L475` does not pin which 40 of 45 1-Li-moved host starts (or seed) or how `Ag1` (2 configs) / `Si4@P` (11 configs) deduplicate starts across 80 endpoints; `§2-2:L135` does not pin the 1-batch seed (`20261222`?) or exact `셀 이름 | 자리 | 셀 배수 | 단계` string; `§2:L61` omits `$N_{\mathrm{fu}}/4$` scaling prose.
3. **P2-3 · `Cu1` timing run & Stage-4 `Ca2` note** [`read only`]: `Cu1` (`L545`) is leak-free, but a simple `q=1` Li-site cell (`2` configs) may underestimate relaxation steps for strained `q=3..5` cells when fixing the one-time budget cap; `§2-1:L124` / `§9:L562` should explicitly note why promoted `Ca2` is omitted from Stage-4 DFT controls (`Ag · Al · Si · Y`).
4. **P2-4 · Paper-reading precision notes (`Adeli 2021` `Ga`, `Wu 2026` `Ta`, `Ma 2024` `Sb`)** [`reproduced`; `saw original pages`]: Note explicitly in `§2-3` that Adeli 2021 shows no XRD pattern for `Ga y=0.15` (only `Table S7` caption + `σ` peak and `Fig. S7` for `y=0.10`), that `Ta5` (`wu2026_fig_2`) has no Ta-containing second phase identified (`LiCl + Unknown`), and that `§2-0:L93` (`39 − 12 = 27`) omits mentioning `"기록만 2 (Cu1, Ge4)"`.
5. **P2-5 · Minor GW P2 leftovers** [`reproduced`]: `차례_뜻` (`htcs_designs.py:1127`, `designs.json:21–26`) still omits `in_91` `q≥6`/noble-metal routing; `§5c` still lacks explicit bans on mixed-host `x_max` vs `⑧` and cross-`q` ranked plots; `§2-2` 1-Li-move random pads on exact controls (`Ag1, Mg2, Ca2, Sb5, Ta5, Si4@P`) differ across batches 1 & 2 without `G1` checking them.

---

## Short Answers to Q1–Q9

- **Q1 (labels — `Ca, Al, Ga, Zn, Si`):** *(Saw original cropped pages for all 5.)*
  - **`Ca²⁺` (`0.15 / 0.20` → `녹음`):** **Defensible (`0.15` reading recommended over `undecided`).** Visually confirmed on `adeli2021_fig_S1`, `fig_S3`, `txt_p3`: even pristine `x=0, y=0` carries a `Li₃PS₄` trace marker (`0.6–2.7 wt%` across series; `<1.5 wt%` `Li₃PO₄` at `y=0.15` is ampoule/precursor O trace, not a Ca phase), while `σ` peaks at `0.15` (`5.18 mS/cm`), NPD/EDX/NOESY support lattice entry (noting authors' caveat on fixed `U_iso=0.05 Å²`), and `y=0.20` precipitates prominent `CaP₄O₁₁` + `Not identified` (`σ` drops to `3.40`). Caveat: `muy2025` DFT rates `Ca` poorly soluble (`L581`), which directly exposes P0-2 (`cuts()`).
  - **`Al³⁺` (`0.15 / 0.20` → `녹음`):** **Fair.** Confirmed on `choi2022_fig_2`, `txt_p5` (Al-only `Li₆₋₃ᵧAlᵧPS₅Cl`, `Cl=1.0`, clean to `0.15`, `◆ Unknown` at `0.20` + `σ` drop) and corroborated by `adeli2021` (`y>0.15` → `Li₃PS₄`) and `zhang2020_fig_2a` (`Al=0.20` fails in Cl). Caveat: polyimide background, zero Al-only Rietveld, unproven Li vs P site — fragile as the sole `3/3` same-`q` anchor (P1-4).
  - **`Ga³⁺` (`0.15 / 0.08` → `미정`):** **Take `x_s = 0.15` (`undecided`), NOT `0.10` (`hardly soluble`).** Confirmed on `adeli2021_txt_p5`, `tab_S7`, `fig_S7`: despite the ambiguous first sentence (`y=0.1`), the next sentence explicitly states `y > 0.15` failed with `LiGaS₂`, `Table S7` caption states XRD impurities appeared for `y > 0.15` lowering `σ` vs `y=0.15` (`4.4` vs `4.0 mS/cm`; though `y=0.15` has no plotted XRD). Classifying `Ga3` as `hardly soluble` solely from a `Cl=1.5 + 3F` P-site paper (`liyaru_gaf3_fig_1`) when M-only `Li₆PS₅Cl` reaches `0.10–0.15` would mislabel Ga.
  - **`Zn²⁺` (`0.20 / 0.075` → `미정`):** **Fair under the pooled rule.** Confirmed on `shanbhag2026_fig_2` (clean Zn-only `Li₆₋₂ₓZnₓPS₅Cl` to `0.20`, linear `a` contraction `9.8573 → 9.8290 Å`) vs `jang2023_fig_1` (`ZnO` co-doped `LiCl` at `0.075`).
  - **`Si⁴⁺` (`0.20 / 0.20` → `녹음`):** **Rule-consistent on paper, but chemically asymmetric (P1-4).** Confirmed on `jung2026_fig_1` (`SiO₂` P-site + **2 O**, XPS `Si–O` > `Si–S`, clean `0.20`) vs `zhang2020_fig_2a/txt_p3` (Si-only Li-site `◆` impurities at `0.20`, and Adeli p. 5 `"not feasible"`). Recommend flagging `Si4` as `약함`.

- **Q2 (pooling vs M-only priority):** **Keep pooling all reports (`contradiction → undecided`).** All 6 rows of Letter GX §2 reproduce byte-exact. Switching to M-only priority is post-hoc and induces extreme double confounding (`5/6` vs `0/5` M-only, Fisher `p = 0.0152`; `6/6` vs `0/5` Li-site vs P-site, **`p = 0.0022`**) while STILL passing `q×Z` (`U = 0`) and **7** unrelated 1D descriptors.

- **Q3 (MAIN QUESTION — run Stage 2 or close now):** **Close now** as *"a test cannot be built from the published labels"* (`§10 Q9` option 2). Under `5/5`: `0/5` insolubles are M-only in `Li₆PS₅Cl`, `5/5` vs `1/5` P-site confounding (`p = 0.0476`), `2/2` paired flips (`Zn, Ga`), exact block nulls hit `6.9%` (`RE3`) / `8.6%` (`RE3+Q5`) / `10.0%` (`RE3+Q5+AE2`), and `k_th`, `α_th`, `q×Z`, `|q−q_site|+c·Z` (`c ∈ (0.027, 0.250)`), and `12.0%` of random `(q, Z, r6, χ_P)` linear rules pass G4 (`q×Z` and `gap+cZ` pass G6 and emit confirmed picks). Failing Stage 2 is uninterpretable (UMA vs labels); passing proves nothing while inviting 60–170+ GPU-h of Stage 3 for a question too narrow to answer `K4`.
  - **Smallest set of new verified heat-treated M-only `Li₆PS₅Cl` labels needed:** Minimum **2 new M-only `q=4` controls** — `+1` heavy `q=4` soluble (e.g., verified `Sn⁴⁺` if `x_s > 0.10`) **plus** `+1` `q=4` M-only insoluble (e.g., `Zr⁴⁺` or `Ti⁴⁺`, `x_2 < 0.10` with metal-containing second phase) → drives exact `RE3+Q5` block null to **`431/15120 = 0.0285`** (`IID = 0.00704`), adds `q=4` same-charge and 4 anti-Z pairs, and **kills both `q×Z` and every `|q−q_site|+c·Z` (`c ≥ 0`)** simultaneously. Adding **`+1` low-`k_th` heavy soluble (`Ba²⁺` or `Sr²⁺`)** (total 3 labels) kills `thermal_conductivity` too, and **`+1` M-only `q=3` insoluble (`Sc³⁺`/`Y³⁺`/`Bi³⁺`)** breaks `0/5` M-only confounding on `q=3`. *(If overridden to run exploratorily anyway, fix P0-2, P0-3, P0-4, and P1-1–P1-7 first.)*

- **Q4 (wording & short grade names):** Mostly tightened, but **8 passages still slip back into unqualified lattice-entry claims** (`솔직한_예상:L579`, `§2:L65`, `§1_등급_이름의_뜻:L32`, `§0:L28` & `decisions.json:18983`, `§3:L451`, `§2-1:L110`, plus inaccurate `G6:L476`; see P2-1). **Yes, `"녹는 쪽"` / `"안 녹는 쪽"` (and `"녹음"` / `"거의 안 녹음"`) actively mislead** — even the card's own prose slipped back into `"실제로 들어가는 쪽인지"` (`L579`), and `htcs_designs.py:568,571` emits those strings directly into tables where the footnote (`L32`) is absent, colliding with `§5b:L494`. **Replace with:** controls `"단상 보고"` / `"이차상 조기"` (`SP>0.10` / `2P<0.10`) and map grades `"단상군 쪽"` / `"애매"` / `"이차상군 쪽"` (`SP-like` / `Borderline` / `2P-like`).

- **Q5 (milling-only papers — Hikima 2020 & Toan 2024):** **Yes, right to exclude them and state why** — RT ball-milling produces metastable/amorphous mixing and the two papers contradict each other at identical `Y = 0.02`, and pooling them changes **0 labels** (`Y3` stays `거의 안 녹음`; `Ca2/Mg2/Al3` stay `녹음`; `Zn2/Ba2` stay `미정`). **However (P1-5):** neither paper (nor `Kang 2023`) has a `litdb/papers/` digest — add digests rather than citing outside `litdb` (`L999`).

- **Q6 (knock-on effects):** All arithmetic counts (`5/5`, `15` control cells, `31` batches, `9` G1 cells, `104 = 43 + 61` Stage-3 cells, `27` pool rows, `154` batch-equiv, `101–252 h`, all 6 `§2-3` probabilities, `G5` FCC `Imm2` symmetry) are **100% consistent (0 stale numbers)**. **Four real knock-on regressions broke rules/gates:** (1) `Ca2` promotion directly exposes **P0-2** (`cuts()` inversion + dead-code `틀린_대조`); (2) `Zn2/Ga3/In3` → `미정` leaks already-studied dopants into `pool`, **omits `In3`** from `L110`/`L483` side-by-side comparisons, and runs co-doped `기록만` before Stage-4 ratification (P1-3); (3) `G1(b)` shrunk `13 → 9` without a `max` cap (P0-4); (4) `G4` weakened (`same_q` `6 → 3` on `Al3`, `heavy` `3 → 1`, `p_IID` `0.009 → 0.0204`). `Cu1` timing run is leak-free (minor step-count caveat, P2-3).

- **Q7 (missing papers — heat-treated M-only `Li₆PS₅Cl`, `q = 3` or `4`):** *(Web search + abstract/metadata only; original pages NOT seen.)*
  - **Correction on `10.1002/bkcs.70185`** (Ko, An & Ryu, *Bull. Korean Chem. Soc.* 2026): this is **`ZrCl₄` co-doping** (`Li₆₋₃ₓP₁₋ₓZrₓS₅₋₄ₓCl₁₊₄ₓ`, `+4 Cl` per `Zr`, `0 ≤ x ≤ 0.06`), **NOT metal-only `Li₆PS₅Cl`** — it will not close the M-only gap.
  - **Must read & digest before any first energy (`Sn⁴⁺`, `q = 4`, M-only in `Li₆PS₅Cl`, heat-treated):**
    1. **Hwang et al. (2024), *ACS Appl. Energy Mater.*** — **`10.1021/acsaem.4c02036`**: `Li₆₊ₓP₁₋ₓSnₓS₅Cl` (`x = 0, 0.05, 0.1, 0.15, 0.2`) from `Li₂S + P₂S₅ + SnS₂ + LiCl` (heat-treated); web summary reports clean argyrodite at `x = 0.05, 0.1` and impurities at `x ≥ 0.15` — must inspect full XRD to verify whether `x_s = 0.10` (`미정`) or whether impurity appears `< 0.10` / single-phase `> 0.10`.
    2. **Kang et al. (2023), *Materials* 16, 2751** — **`10.3390/ma16072751`**: `Li₆₊ₓP₁₋ₓSnₓS₅Cl` (`SnS₂`); currently excluded in one clause at `L347` without a `litdb` digest — must digest and check exact `x_s`/`x_2` (`Li₄SnS₄` vs `Li₃PO₄`).
    3. *(Mixed-halide comparator, not pure `Li₆PS₅Cl`)* **Cho et al. (2025), *Mater. Chem. Front.*** — **`10.1039/d5qm00394f`**: `Li₆₊ₓSnₓP₁₋ₓS₅Cl₀.₅Br₀.₅`, `x_s = 0.05`, `x_2 = 0.075` (`Li₄SnS₄`).
  - **Negative result for other `q=3, 4` M-only `Li₆PS₅Cl`:** Heat-treated `Ge⁴⁺`/`Si⁴⁺` reports are overwhelmingly `Li₆PS₅I`/`Br`/mixed-halide (`10.1021/jacs.8b10282`, `10.1021/acs.chemmater.9b01857`, `10.1016/j.electacta.2021.139431`) or oxides (`10.1021/jacs.2c09863`), while `Bi³⁺` (`10.1016/j.nanoen.2024.109926`), `Zr⁴⁺` (`10.1002/bkcs.70185`), and `Y/La/Nd` are co-doped.

- **Q8 (status of OUR GW findings at `3b889b39f`):**
  - **Cleanly CLOSED (15/27):** `P0-1` (`§2`, `§2-4`), `P0-4` spec (`§2`, `§2-4`, modulo new P1-1 bug), `P0-7` (`§2-3`), `P0-8` (`§2-4`, `§2-5`), `P0-9` (`§2-1`, `§4 G0`, `§8`), `P0-10` (`§6`, `§8`), `P0-11` (`§4`, `§9`, `machine.stop_and_close`), `P1-2` (`§2-1`), `P1-4` (`§4 G2`), `P1-6` (`§2-3`), `P1-9` (`§2`, `§2-4`, `§3`), `P1-10` (`§5a`, `§5b`, `§6`, `§9`), `P2-1` (`§5a`), `P2-2` (`§2-3`).
  - **STILL OPEN / PARTIALLY OPEN (12/27):**
    - **P0 open:** `P0-2` (`§2-3`, `§4 G4`, disclosed not fixed → P0-1), `P0-5` (`§2:L83`, `§4 G3:L466`, `§8:L541` → P0-3), `P0-6` (`§4 G1:L464`, `§2-2:L135` → P0-4).
    - **P1 open/partial:** `P1-5` (`§2-4:L422` asymmetric `cuts()` → P0-2; `§2-5:L441` global `>8` tie → P1-6), `P1-7` (`machine`, `htcs_designs.py check()` → P1-7), `P1-3` (`§2-0:L93`, `§2-5` open-4f/`Te4`/`q=5` → P1-6), `P1-8` (`§2-1:L118`, `§8:L541` phase cap → P0-3), `P1-1` (`§4 G6:L476` minor parenthetical → P2-1).
    - **P2 partial:** `P0-3` minor (`§4 G5:L475` start pin → P2-2), `P2-3`, `P2-4`, `P2-5`, `P2-6` (→ P2-5).

- **Q9 (anything else at P0/P1):** Covered above — specifically **P0-2** (new `cuts()` asymmetry + dead-code `틀린_대조` triggered by `Ca2`), **P1-1** (half-failed 2-site `GOOD` control site mismatch in `judge()`), **P1-2** (3-batch G4 power loss `5–27 pp` & `machine` omission), **P1-3** (`Zn2/Ga3/In3` pick-pool + missing `In3` comparison + pre-Stage-4 `기록만` leak), **P1-5** (`Kang 2023`/`Hikima 2020`/`Toan 2024` un-digested citations), and **P1-7** (9 remaining `check()` holes/crashes).

---

## 부록 — 사용자가 붙여 넣은 agy 창 요약 (2026-12-22)

NO-GO for ratifying `db/properties/space_htcs_estimand_2026_12_22.json` at `3b889b39f` (권고: `§10 Q9` 두 번째 안 — "공개된 라벨로는 시험을 만들 수 없다"로 지금 닫기; 설령 사용자가 탐색 목적만으로 2단을 강행하더라도, 아래 기계적 P0 3건 + P1 7건을 먼저 닫지 않으면 현행 코드·카드 그대로는 비준 불가합니다).
개정 1·2에서 GW 지적 27건 중 15건이 깔끔하게 닫혔고(0 K 단일 판정, 무질서 호스트 `mix_ts` 표지 전용화, 1단 기록 전용화, `W6` 제거, `Al3` 순수 `Li₆PS₅Cl` 원문 확인, 4단 개정 순서 통일, `Cu1` 속도 시험, `Imm2` 대칭을 보존하는 `14.22 Å` 104원자 `G5` 셀, 결정적 닫힘 규칙, `--selftest` 185/185, 개수·확률 산술 일치), 13개 대조 논문 전부의 크롭 원문 페이지 24장을 직접 육안 확인했습니다. 그러나 과학적 근거(Q3)와 새로 노출된 코드 결함(P0-2)·미해소 GW P0(P0-3, P0-4)가 모두 비준을 막습니다.
산출물 (SHA-256 및 체크섬 검증 완료)

* 전체 독립 회신 전문: agy_GX_reply_space_htcs_card_2026_12_22.md (`33,194 B`, `sha256=ec09d23d994756d36df9699fcffcd0107a809df1e6d358b768932b53b077e0d4`)
* 독립 재현 증거 ZIP: agy_GX_evidence_2026_12_22.zip (`145,795 B`, `sha256=f9ba259905b5c3dd854c26366e355c3094463d94d7d472bb53908972d5866bb3`, 27개 항목 · `testzip` 통과 · `sha256sum -c --strict --quiet SHA256SUMS` 통과 · 개인경로 0건)
* 읽기 전용 무결성: 기준 커밋 `3b889b39f` (`space_htcs_estimand_2026_12_22.json` `fe0faf67e13803c6`, `space_htcs_designs.json` `a91445921112c0a5`, `htcs_designs.py` `821a45c51ffc72fe`, `comp1_V0_k444.cif` `1ef12658d2c64346`). UMA·DFT·MP 신규 조회·잡 제출·저장소 변경 0건, 타 리뷰어 GW/GX 파일 미열람.
* 원문 페이지 직접 확인 여부 (`litdb/figures/` 크롭 PNG 24장 직접 확인): `adeli2021` (`fig_S1, fig_S3, txt_p3, txt_p4, txt_p5, fig_S6, fig_S7, tab_S7`), `choi2022` (`fig_2, txt_p5`), `zhang2020` (`fig_2, txt_p3`), `shanbhag2026` (`fig_2`), `jung2026` (`fig_1`), `liyaru_gaf3` (`fig_1`), `jang2023` (`fig_1`), `li2024` (`fig_1`), `xu2026` (`fig_2`), `wang2025` (`fig_1`), `yang2025` (`fig_1`), `ma2024` (`fig_1`), `wu2026` (`fig_2`), `muy2025` (`fig_6`), `choi2025` (`fig_1`). 원문 페이지 미확인(초록/웹 요약 또는 텍스트만): `hikima2020`, `toan2024`, `kang2023`, `ko2026 (10.1002/bkcs.70185)`, `hwang2024 (10.1021/acsaem.4c02036)`, `cho2025 (10.1039/d5qm00394f)`.

주요 발견 사항 (P0–P2 · 기준 `3b889b39f`)
P0 — 비준 차단 결함 (4건)

1. P0-1 · 5/5 대조 표의 완전 교란, 계열 상관 귀무 붕괴(`6.9–10.0%`), 단순 자의 G4+G6 동시 통과, `§10 Q9`의 거짓 비대칭 (과학적 차단 — 지금 닫기 권고) [`reproduced`; 13개 대조 논문 전부 `saw original pages`]
   * 위치: `space_htcs_estimand_2026_12_22.json` `§1a:L33–37`, `§2-3:L142–364`, `§4 G4:L467–473`, `§10 Q9:L576`, `솔직한_예상:L579–582`, `machine.controls:L620–773`, `machine.G4:L774–818`; `tools/space/htcs_designs.py:521–651`.
   * 실패 사례:
      * `거의 안 녹음` 5개 중 `Li₆PS₅Cl` 금속 단독 보고는 0/5(녹음 3/5)이며, 5/5 전부가 P-자리 공동도핑/혼합할로겐인 반면 녹음은 4/5가 Li-자리입니다(Fisher 정확 검정 `p = 0.0476`). 금속 단독과 공동도핑 보고가 둘 다 존재하는 원소 2/2(Zn²⁺, Ga³⁺)가 100% 라벨이 뒤집히고, `Cl=1.25`로 올리면 `Ca²⁺·Al³⁺` 한계도 내려갑니다(`adeli2021` `txt_p4, fig_S6` 직접 확인).
      * `거의 안 녹음` 5개는 `RE3={Y,La,Nd}`와 `Q5={Sb,Ta}` 단 2개 화학 계열뿐입니다. 정확한 블록 상관 귀무 통과율은 IID `49/2400 = 0.0204`에서 `29/420 = 0.0690`(`RE3` 묶음, `3.38×`), `3/35 = 0.0857`(`RE3+Q5`, `4.20×`), `1/10 = 0.1000`(`RE3+Q5+AE2`, `4.90×`), 유리한 산화수 순서 `{1,2,4}<3<5` 조건부 `1/4 = 0.2500`(`12.2×`)까지 치솟습니다(50만 회 가우시안 MC에서 `ρ ≈ 0.57–0.70`이면 이미 `0.05` 문턱 초과: `0.0573–0.0640`).
      * 87개 1D 원소 특성 중 무관한 3개(`thermal_conductivity` `U=0/25`, `thermal_diffusivity` `U=0/25`, `B/ρ` `U=2/25`), 단순 2변수 조합 9/9(`q×Z` `U=0`, `q×mass` `U=0`, `1.5|q−q_site|+0.05·Z` `U=1`), `|q−q_site|+c·Z`의 `c ∈ (0.0270, 0.2500)`(GW보다 `4.8×` 넓어짐), 무작위 4변수 `(q, Z, r6, χ_P)` 선형결합의 `12.01%`가 G4를 통과합니다. `htcs_designs.judge()`에 통과시키면 `q×Z`와 `1.5|q−q_site|+0.05·Z`가 G6까지 통과해 확정 후보(`Na1, K1, B3, Ti4, V5`)를 내놓으며 `Cs1/K1/Rb1`을 녹는 쪽, `Sn4`를 안 녹는 쪽으로 판정합니다.
      * `§10 Q9`의 "떨어지면 멈추는 문일 뿐"은 성립하지 않습니다. 떨어지면 `L582` 스스로 인정하듯 UMA 오차인지 공동도핑 라벨 탓인지 구분할 수 없고, 넘으면 `q×Z`/`k_th`와 구별되지 않으면서도 `K4` 격자 고용 여부에 답하지 못하는 3단(60–170+ GPU-h)을 열어 버립니다.
   * 최소 수정: `§10 Q9` 두 번째 안("시험을 만들 수 없다")으로 지금 닫고, 검증된 열처리 금속 단독 `Li₆PS₅Cl` 대조를 최소 2–3개 확보한 뒤 새 카드로 재개하십시오(상세 최소 라벨 세트는 Q3 참조).
2. P0-2 · [신규] `cuts()` 비대칭(`max(good)` vs `poor[1]`) 및 `GOOD` 대조용 `틀린_대조` 사문화 버그 (`Ca²⁺` 승격으로 직접 노출) [`reproduced`]
   * 위치: `tools/space/htcs_designs.py:554–559, 571, 661`; `space_htcs_estimand_2026_12_22.json` `§2-4:L422`, `솔직한_예상:L581`.
   * 실패 사례: 개정 1에서 `T_안 = poor[1]`은 이상치 1개에 견디게 고쳤지만 `T_녹 = max(good)`은 그대로 두었습니다. 카드 `L581` 스스로 `muy2025` DFT가 이번에 `녹음`으로 승격한 `Ca²⁺`(필수 짝 0개)를 `거의 안 녹는 쪽`으로 둔다고 경고합니다. `good = [Ag:0.00, Mg:0.05, Si:0.10, Al:0.15, Ca:1.25]`, `poor = [Ta:0.80, Y:0.90, La:1.00, Nd:1.50, Sb:1.60]`일 때:
      * `G4`는 `U = 3.0 ≤ 3`으로 통과하지만, `cuts()`는 `T_녹 = 1.25 > T_안 = 0.90`을 반환합니다(`Ca +0.40 eV` 10만 회 MC에서 통과 런의 `29.62%`에서 `T_녹 ≥ T_안` 역전 발생).
      * 그 결과 `'녹는 쪽'`이 `≤ 0.80`까지 팽창(`Na1=0.75, Sr2=0.79, POOR Ta5=0.80`이 `'녹는 쪽'`), `'안 녹는 쪽'`은 `≥ 1.35`로 붕괴(`Ba2=1.30, Y3, La3`가 `'애매'`)합니다.
      * 더욱이 `grade()`가 `'안 녹는 쪽'`에 `v >= max(good) + w`를 요구하므로 모든 `k ∈ GOOD`에 대해 `v ≤ max(good)`라 `L661`의 `{GOOD: '안 녹는 쪽'}` 분기는 수학적으로 절대 도달 불가능한 사문화 코드입니다(`Ca2 = +100 eV`여도 `틀린_대조`에 절대 안 잡히고 `['Ta5']`에 누명을 씌움).
   * 최소 수정: `cuts()`를 대칭으로 수정(`sorted(good)[-2], sorted(poor)[1]`, `len(good) >= 2` 요구), `§2-4:L422` 갱신, `Ca2` 이상치 회귀시험을 `selftest()`에 추가.
3. P0-3 · [GW `P0-5` 미해소] `G3`의 `Li₆PS₅Cl`/아지로다이트 LP 미제외, 주 `⑧₀`의 4-Cl 고갈 벽(2단 vs G5 불일치), 경쟁상 크기/다형 상한 부재 [`reproduced`]
   * 위치: `space_htcs_estimand_2026_12_22.json` `§2:L83`, `§2-1:L118`, `§4 G3:L466`, `§8:L541, L553`; `tools/cascade/dissolution_energy.py:95–109, 201–212, 275–305`; `db/properties/lpscl_li2s_hull_layer0_2026_09_11.json:81`.
   * 실패 사례: (1) `G3:L466`은 여전히 `E_hull ≤ 0.10` 상 전부를 넣으며 `Li₆PS₅Cl` 및 도핑 아지로다이트 제외 규칙이 없습니다. 저장소의 `lpscl_li2s_hull_layer0_2026_09_11.json:81` 자체가 `mp-985592` (`Li₆PS₅Cl`)의 `E_above_hull = 0.0829 ≤ 0.10 eV/atom`임을 보여 주므로 `Li₆PS₅Cl`이 `E_LP`에 직접 침투합니다. (2) 희석 극한 LP(`K=1000`, `L83`)를 기록 전용으로만 두어 주 `⑧₀`에 4-Cl 고갈 벽이 남고, 52원자 2단 `Y3`(4 Cl, 최대 `2/3 Li₃YCl₆`)와 104원자 `G5` `Y3`(8 Cl, `1.0 Li₃YCl₆`)가 열역학적으로 불일치합니다(활성 염화물 시험에서 `+3.39 eV/M` 편향). (3) `max_sites`/`max_per_formula` 상한 없이 로컬 MP 2026.09.28 3원계 27-M `li2s_stage0`만 해도 이미 `E_hull ≤ 0.10` 상이 915개(`ZnS` 101개, `S` 21개, `nsites ≥ 100` 상 23개, 최대 191원자 `Zr₆₄S₁₂₇`)라 5원계 58-M의 `~1,500상 / 2–4 h`(`L118, L541`) 추정은 과소 산정입니다.
   * 최소 수정: `G3:L466`에 `Li₆PS₅Cl` 및 아지로다이트 동형 `Li–M–P–S–Cl` 상 제외를 명시하고, 추가 UMA 비용이 0인 희석 극한 LP(`K=1000`)를 주 `⑧₀`에 승격하며, `max_sites = 100`(fallback 포함)·`max_per_formula = 3` 상한을 고정.
4. P0-4 · [GW `P0-6` 미해소] `G1(b)` 9셀 축소 후에도 `max(|d₁₂|)` 상한 부재 및 `Si4@Li` 탈락 시 `Li4` 0셀 무음 통과 [`reproduced`]
   * 위치: `space_htcs_estimand_2026_12_22.json` `§4 G1:L464`, `§2-4:L429`; `tools/space/htcs_designs.py:607–610`.
   * 실패 사례: `Ga3·In3` 제외로 표본 대조 셀이 `13 → 9`개(`4 P3 + 4 Li3 + 1 Li4`)로 줄었으나 여전히 `median ≤ 0.10`만 검사합니다(`최대`는 기록만). 9개 중 4개(`44.4%`, `Si4@Li + Li3 3개`)가 `1.50 eV` 발산해도 G1이 통과하며(`σ_b=0.08–0.12` MC에서 통과 런의 `18.6%–61.9%`가 `max > 0.25 eV`), 유일한 `Li4` 셀 `Si4@Li`가 G2 탈락(`None`)하면 `L607`이 이를 조용히 빼고 8셀(`Li4` 0개)로 G1을 통과시킵니다.
   * 최소 수정: `median(gaps) ≤ 0.10 eV` AND `max(gaps) ≤ 0.25 eV`를 함께 요구하고, `Si4@Li` 누락을 차단(또는 `Li4` 셀 ≥ 2개 포함).

P1 — 탐색 강행 시 선행 수정 필수 항목 (7건)

1. P1-1 · [신규] 2-자리 `GOOD` 대조의 한 묶음 G2 탈락 시 `평균`·`묶음 2` vs `묶음 1` 자리 불일치 버그 [`reproduced`] — `htcs_designs.py:537–551, 603–604, 642`, `§2:L64`. `Si4`가 `Li:[-0.50, None]`, `P:[0.50, 0.50]`이면 `평균/묶음 2`는 `P=0.50`을 쓰는데 `lowest(..., batch=0)`(`묶음 1`)은 `Li=-0.50`을 채택해 `§2:L64`를 위반하고 후보 20개를 `'보류'`로 밀어냄. 수정: `L603` 앞에서 `None`이 포함된 대조 자리는 세 열 모두 `[None, None]`으로 마스킹.
2. P1-2 · [신규] G4 3열 동시 통과(`평균 ∧ 묶음 1 ∧ 묶음 2`)의 검정력 손실(`5–27 pp`) 및 `machine` 누락 [`reproduced`] — `§4 G4:L472`, `machine.G4/thresholds`, `htcs_designs.py:599, 613, 616`. 결정적 교란자 위양성률은 그대로(`2.19% → 2.19%`)인데 참 모형 검정력만 `4.8–27.4 pp` 깎이며, 동률(`0.5`)·3열 규칙이 `machine`에 빠져 있음. 수정: G4 판정은 `평균`으로 두고(반복성은 `G1 max`로 보장) 묶음별 G4는 진단으로 기록, `machine`에 규칙 명시.
3. P1-3 · [신규] 개정 2 `미정` 연쇄 누락 (`Zn2/Ga3/In3` 후보 풀 진입, `In3` 병렬 비교 누락, 4단 비준 전 `기록만` 누출) [`reproduced` / `read only`] — `§2-1:L109–110`, `§4:L483`, `§8:L548`, `htcs_designs.py:644`. 이미 실험된 `Zn2(0.20)/Ga3(0.15)`가 `pool(27)`로 복귀해 미탐색 후보 자리를 차지할 수 있고, `L110·L483`은 `Zn·Ga`만 금속 단독 셀과 나란히 비교하고 3단 첫 43셀에 같이 들어가는 `In3`(및 `In+3F`)을 누락했으며, `Zn+O/Ga+3F/In+3F`를 4단 DFT 규칙 비준(`L548`) 전에 2단 `기록만`으로 돌림. 수정: `OPEN`의 후보 풀 제외 여부 확정, `L110·L483`에 `In3` 추가, `기록만` 7묶음을 4단 비준 이후(3단과 함께)로 이동.
4. P1-4 · [신규] `Si⁴⁺` 라벨 비대칭 & `Al³⁺` 단일 실패 지점 [`reproduced`; `saw original pages`] — `§2-3:L172–197`, `machine.controls:L639–664`, `htcs_designs.py:508`. `Si⁴⁺`는 P-자리 `+2 O` `x_s=0.20`(Jung 2026, XPS `Si–O > Si–S`)과 Li-자리 Si 단독 실패 `x_2=0.20`(Zhang 2020 `◆`, Adeli p.5 `"not feasible"`)을 묶어 `< 0.10` 경계 때문에 `녹음` 처리됨. `Al³⁺`는 폴리이미드 배경·Al 단독 Rietveld 부재·자리 미확정 상태에서 G4(b) 3/3을 단독 부담(`+0.30/+0.50 eV` 편향 시 검정력 `55.5%/18.4%`). 수정: `Si⁴⁺`에 `약함` 표지 추가 및 M-단독 `q=3/4` 대조 보강.
5. P1-5 · [신규] `litdb` 우회 미소화 문헌 인용 [`reproduced`; 원문 페이지 미확인] — `§1a:L36`, `§2-3:L347, L405–416`, `출처:L999`. `Hikima 2020`, `Toan 2024`, `Kang 2023 (Sn⁴⁺)` 세 편 모두 `litdb/papers/` digest가 없어 `htcs_designs.py check` 검증을 우회함. 수정: 세 편(및 Q7의 `Hwang 2024`) digest·그림 확인본 추가.
6. P1-6 · [GW `P1-5`/`P1-3` 일부 미해소] 전역 `> 8` 동률 일괄 취소 및 `open-4f`/`Te⁴⁺`/`q=5` 문제 [`reproduced`] — `htcs_designs.py:76–81, 660–663`, `§2-5:L441`. `q=3` 동률이 `q=1,2,4,5` 단독 후보까지 일괄 취소하며, 스핀 활성 `Gd3/Dy3/Ho3/Er3`와 `Te4`가 `pool`에 잔존(`q=5`는 `Nb5, V5` 2개뿐). 수정: 동률 상한을 산화수 묶음별로 적용하고 스핀 활성 `4f`/`Te4`를 `pool`에서 제외.
7. P1-7 · [GW `P1-7` 일부 미해소] `htcs_designs.py check()` 잔여 구멍 9건 및 크래시 [`reproduced`] — `htcs_designs.py:111–112, 679–705, 723–774`. 중복 JSON 키 무음 덮어쓰기, `designs['inputs']/host_cell/mp_database_version` 및 `results_seen/citable`/본문(`§2-3, §4, §8`) 변조 무음 통과, `machine.pins` 부재, `check_labels()`의 1글자·중복·화학식 단독(`Ge4`)·`..` 경로 탈출·불리언 `x_single_max=True` 통과 및 잘못된 `also`/누락 `id` 크래시. 수정: `object_pairs_hook`, `machine.pins`, `designs` 메타·본문 대조, `DIGESTS` 경로 격리, `not isinstance(x, bool)`·최소 인용 길이·타입 방어 추가.

P2 — 문구·정밀도·사소 보완 (5건)

1. P2-1 · `§1a`/`§5b`와 어긋나는 잔여 과장 표현 7곳 + `G6` 부정확 괄호 [`read only`]: `솔직한_예상:L579`(`"실제로 들어가는 쪽인지"`), `§2:L65`(`"낮을수록 들어가기 쉽다"`), `§1_등급_이름의_뜻:L32`(`"많이 들어갔다고"`), `§0:L28` 및 `decisions.json:18983`(`"들어가는지는 … K4 전에"`), `§3:L451`(`"잘 녹는 것처럼"`), `§2-1:L110`(`"더 많이 들어갔다"`), `§4 G6:L476`(`"축 ① 을 떨어뜨린 잣대를 그대로"` — 묶음 2는 축 ①을 떨어뜨리지 않음).
2. P2-2 · `G5`·1묶음 시드/중복제거 및 `§2` 호스트 스케일링 문구 [`reproduced` / `read only`]: `§4 G5:L475`의 45→40 호스트 시작 선택/시드 및 `Ag1(2)/Si4@P(11)` 중복 제거 미고정; `§2-2:L135`의 1묶음 시드·정확 문자열 미고정; `§2:L61`의 `N_fu/4` 서술 누락.
3. P2-3 · `Cu1` 속도 시험 보정 여지 & 4단 `Ca2` 미포함 사유 [`read only`]: `Cu1`(`L545`, 2배치 `q=1`)은 누출은 없으나 고원자가 셀 스텝을 과소추정할 수 있음; 4단 대조(`Ag·Al·Si·Y`)에 `Ca2`를 뺀 이유 명시 권고.
4. P2-4 · 논문 서술 정밀화 [`reproduced`; `saw original pages`]: `Adeli 2021` `Ga y=0.15`의 XRD 도표 부재(`Table S7` 캡션·전도도 정점만 있음), `Wu 2026` `Ta5`의 Ta-함유 2차상 미확인(`LiCl + Unknown`), `§2-0:L93`의 `39 − 12 = 27`에서 `기록만 2 (Cu1, Ge4)` 누락 보완.
5. P2-5 · 잔여 GW P2 항목 [`reproduced`]: `차례_뜻`(`htcs_designs.py:1127`)의 `in_91` `q≥6`/귀금속 분기 누락, `§5c`의 혼합호스트 `x_max` vs `⑧` 및 이종 `q` 한 줄 그림 금지 누락, 정확 대조 1-Li 이동 패딩의 묶음 간 반복성 미검증.

Q1–Q9 짧은 답변

* Q1 (라벨 — `Ca, Al, Ga, Zn, Si` · 5편 모두 크롭 원문 페이지 직접 확인):
   * `Ca²⁺` (`0.15 / 0.20` → `녹음`): `0.15` 읽기 타당. `adeli2021_fig_S1/S3/txt_p3`에서 미도핑 `x=0, y=0`에도 이미 `Li₃PS₄` 흔적 표지가 있고(`0.6–2.7 wt%`, `y=0.15`의 `<1.5 wt% Li₃PO₄`는 앰플/원료 O 흔적), `y=0.15`에서 전도도 정점(`5.18 mS/cm`)·중성자 Rietveld(고정 `U_iso=0.05 Å²` 단서 포함)·EDX가 뒷받침되며 `y=0.20`에서 뚜렷한 `CaP₄O₁₁` + 미확인 피크가 출현합니다. 단 `muy2025` DFT와 정반대라 P0-2(`cuts()`)를 직접 노출합니다.
   * `Al³⁺` (`0.15 / 0.20` → `녹음`): 공정함. `choi2022_fig_2/txt_p5`에서 순수 `Li₆PS₅Cl`(`Cl=1.0`, `Al₂S₃`) `0.15` 단상·`0.20` `◆ Unknown` 및 전도도 급락을 직접 확인(`adeli2021`, `zhang2020` 일치). 단 폴리이미드 배경·Al 단독 Rietveld 부재·자리 미확정 상태에서 `3/3` 동일 산화수 짝을 홀로 지탱하는 취약점이 있습니다(P1-4).
   * `Ga³⁺` (`0.15 / 0.08` → `미정`): `x_s = 0.15`(`미정`)가 `0.10`(`거의 안 녹음`)보다 타당. `adeli2021_txt_p5`·`tab_S7`·`fig_S7`에서 첫 문장(`y=0.1`)은 모호하나 바로 다음 문장과 `Table S7` 캡션이 `y > 0.15`에서 XRD 불순물(`LiGaS₂`) 출현 및 `y=0.15`(`4.4 mS/cm`) 대비 전도도 감소를 명시합니다(`y=0.15` XRD 그림 부재는 주석 명시 필요). 순수 `Li₆PS₅Cl`에서 `0.10–0.15`까지 들어가는 Ga를 `Cl=1.5 + 3F` P-자리 논문(`liyaru_gaf3`)만으로 `거의 안 녹음` 분류하면 오분류입니다.
   * `Zn²⁺` (`0.20 / 0.075` → `미정`): 합산 규칙상 공정함. `shanbhag2026_fig_2`(Zn 단독 `Li₆PS₅Cl` `0.20` 깔끔한 단상, 격자상수 선형 수축 `9.8573 → 9.8290 Å`) vs `jang2023_fig_1`(`ZnO` `0.075` `LiCl`).
   * `Si⁴⁺` (`0.20 / 0.20` → `녹음`): 규칙상 일치하나 화학적으로 비대칭(P1-4). `jung2026_fig_1`(P-자리 `+2 O`, XPS `Si–O > Si–S`, `0.20` 단상)과 `zhang2020_fig_2a/txt_p3`(Li-자리 Si 단독 `0.20` `◆` 불순물)을 결합해 `x_2 < 0.10` 경계를 간신히 피했습니다. `약함` 표지를 권고합니다.
* Q2 (합산 규칙 유지 vs 금속 단독 우선): 기존 합산 규칙 유지가 맞습니다. Letter GX §2 표의 6개 시나리오 숫자가 모두 정확히 재현됐습니다. 금속 단독 우선으로 바꾸면 사후 규칙 변경일 뿐 아니라 `5/6` vs `0/5` 금속 단독(`p = 0.0152`)과 `6/6` vs `0/5` Li-자리 vs P-자리(`p = 0.0022`)로 극단적 이중 교란이 생기면서도 `q×Z`(`U=0`)와 1D 특성 7개가 여전히 통과합니다.
* Q3 (핵심 질문 — 2단 실행 vs 지금 닫기): 지금 닫기를 권고합니다(`§10 Q9` 두 번째 안: "공개된 라벨로는 시험을 만들 수 없다"). `0/5` 금속 단독 부재, P-자리/Li-자리 교란(`p=0.0476`), `2/2` 쌍 반전(`Zn, Ga`), 블록 상관 귀무 `6.9%–10.0%`, 단순 자(`k_th, α_th, q×Z, |q−q_site|+c·Z`)의 G4+G6 통과 때문에 2단 실패는 해석 불가, 통과는 비변별적이면서 3단 비용(60–170+ GPU-h)만 유발합니다.
   * 시험을 가치 있게 만드는 최소 신규 실험 라벨 세트(열처리 · 금속 단독 `Li₆PS₅Cl` · 2차상 확인): 최소 2개(`q=4` 쌍) — 무거운 `q=4` 녹음 대조 1개(예: 검증된 `Sn⁴⁺`, `x_s > 0.10`인 경우) + `q=4` 금속 단독 안 녹음 대조 1개(예: `Zr⁴⁺` 또는 `Ti⁴⁺`, `x_2 < 0.10`·금속 포함 2차상)를 더하면 `RE3+Q5` 블록 귀무가 `431/15120 = 0.0285`(`IID = 0.00704`)로 내려가고 `q×Z`와 모든 `|q−q_site|+c·Z`(`c ≥ 0`)가 동시에 탈락합니다. 여기에 저-`k_th` 무거운 녹음 대조 1개(`Ba²⁺`/`Sr²⁺`, 총 3개)를 더하면 `thermal_conductivity`까지 제거되며, 금속 단독 `q=3` 안 녹음 대조(`Sc³⁺`/`Y³⁺`/`Bi³⁺`) 1개가 `q=3`의 `0/5` 교란을 깹니다.
* Q4 (문구 일관성 & 짧은 등급 이름): 큰 틀은 잘 좁혔으나 7곳에서 여전히 격자 고용 주장으로 미끄러지고(`L579, L65, L32, L28, L451, L110`, `decisions.json:18983`), `G6:L476` 괄호도 부정확합니다(P2-1). `"녹는 쪽"` / `"안 녹는 쪽"`(`"녹음"` / `"거의 안 녹음"`)은 그 자체로 오해를 부릅니다 — 카드 작성자 본인도 `L579`에서 `"실제로 들어가는 쪽인지"`로 미끄러졌고, `htcs_designs.py:568,571`이 주석(`L32`) 없이 표에 그 문자열을 직접 출력해 `§5b:L494`와 충돌합니다. 대체 명칭 권고: 대조 라벨 `"단상 보고"` / `"이차상 조기"`(`SP>0.10` / `2P<0.10`), 지도 등급 `"단상군 쪽"` / `"애매"` / `"이차상군 쪽"`(`SP-like` / `Borderline` / `2P-like`).
* Q5 (볼밀 전용 논문 제외 — Hikima 2020 · Toan 2024): 제외하고 이유를 밝힌 판단이 옳습니다. 상온 볼밀은 준안정·비정질 혼합을 만들며 동일 조성(`Y = 0.02`)에서 두 논문이 정반대 결론을 내리고, 합산해도 라벨 변화가 0건임을 코드로 확인했습니다(`Y3` 유지, `Ca/Mg/Al` 유지, `Zn/Ba` 미정). 단 두 편(및 `Kang 2023`) 모두 `litdb/papers/` digest를 추가해 `L999`의 `litdb` 우회를 닫으십시오(P1-5).
* Q6 (개정 2 연쇄 영향): 숫자·셀 수(`5/5`, 15 대조 셀, 31묶음, 9 G1 셀, 104=43+61 3단 셀, 27 후보 풀, 154 묶음 환산, `101–252 h`, `§2-3` 6개 확률, `G5` `Imm2` 대칭)는 전부 정확(낡은 숫자 0건)합니다. 그러나 4건의 실질적 규칙·게이트 회귀가 발생했습니다: (1) `Ca2` 승격 → P0-2(`cuts()` 역전 + 사문화 `틀린_대조`) 직접 노출, (2) `Zn2/Ga3/In3` → `미정`으로 기검증 도펀트가 `pool` 재진입 + `L110/L483`에서 `In3` 누락 + 4단 비준 전 `기록만` 선행 실행(P1-3), (3) `G1(b)` `13 → 9` 축소(P0-4), (4) `G4` 약화(`same_q` `6 → 3` `Al3` 단독, `heavy` `3 → 1`, `p_IID` `0.009 → 0.0204`). `Cu1` 속도 시험은 에너지 누출은 없으나 스텝 과소추정 여지만 있습니다(P2-3).
* Q7 (첫 에너지 전 반드시 읽어야 할 논문 · 열처리 금속 단독 `Li₆PS₅Cl`, `q=3, 4` · 웹/초록 검색, 원문 페이지 미확인):
   * 카드 언급 `10.1002/bkcs.70185`(Ko, An & Ryu 2026) 정정: `ZrCl₄` 공동도핑(`Li₆₋₃ₓP₁₋ₓZrₓS₅₋₄ₓCl₁₊₄ₓ`, `Zr`당 `Cl +4`, `0 ≤ x ≤ 0.06`)이므로 금속 단독 `Li₆PS₅Cl`이 아닙니다.
   * 필독 대상 (`Sn⁴⁺`, `q = 4`, 순수 `Li₆PS₅Cl` 열처리 금속 단독):
      1. Hwang et al. (2024), ACS Appl. Energy Mater. — `10.1021/acsaem.4c02036`: `Li₆₊ₓP₁₋ₓSnₓS₅Cl` (`x = 0, 0.05, 0.1, 0.15, 0.2`, `Li₂S + P₂S₅ + SnS₂ + LiCl` 열처리). 웹 요약상 `x = 0.05, 0.1` 단상·`x ≥ 0.15` 불순물로 보이나, 본문 XRD에서 `x < 0.10` 불순물 여부 또는 `x > 0.10` 단상 여부를 반드시 확인해야 합니다.
      2. Kang et al. (2023), Materials 16(7), 2751 — `10.3390/ma16072751`: `Li₆₊ₓP₁₋ₓSnₓS₅Cl` (`SnS₂`). `L347`에서 `litdb` digest 없이 한 줄 제외했는데 원문 그림 검증이 필요합니다.
      3. (혼합할로겐 비교 참고, 순수 `Li₆PS₅Cl` 아님) Cho et al. (2025), Mater. Chem. Front. — `10.1039/d5qm00394f` (`Li₆₊ₓSnₓP₁₋ₓS₅Cl₀.₅Br₀.₅`, `x_s=0.05, x_2=0.075` `Li₄SnS₄`).
   * 그 외 `q=3, 4`(`Ge⁴⁺, Si⁴⁺, Bi³⁺, Zr⁴⁺, Y/La/Nd`) 열처리 문헌은 대부분 `Li₆PS₅I/Br`/혼합할로겐(`10.1021/jacs.8b10282`, `10.1021/acs.chemmater.9b01857`, `10.1016/j.electacta.2021.139431`), 산화물(`10.1021/jacs.2c09863`), 또는 O/F/Cl-rich 공동도핑(`10.1016/j.nanoen.2024.109926`, `10.1002/bkcs.70185`)이어서, `Sn⁴⁺` 2편 외에 공백을 메울 순수 `Li₆PS₅Cl` 열처리 논문이 부재하다는 점 자체가 Q3의 "지금 닫기" 결론을 뒷받침합니다.
* Q8 (본 리뷰어 GW 지적의 개정 2 해소 현황):
   * 완전 해소 (15/27): `P0-1`(`§2, §2-4`), `P0-4` 규격(`§2, §2-4`, 단 신규 P1-1 버그 별도), `P0-7`(`§2-3`), `P0-8`(`§2-4, §2-5`), `P0-9`(`§2-1, §4 G0, §8`), `P0-10`(`§6, §8`), `P0-11`(`§4, §9`), `P1-2`(`§2-1`), `P1-4`(`§4 G2`), `P1-6`(`§2-3`), `P1-9`(`§2, §2-4, §3`), `P1-10`(`§5a, §5b, §6, §9`), `P2-1`(`§5a`), `P2-2`(`§2-3`).
   * 미해소·부분 해소 (12/27): P0 미해소 — `P0-2`(`§2-3, §4 G4` → P0-1), `P0-5`(`§2:L83, §4 G3:L466, §8:L541` → P0-3), `P0-6`(`§4 G1:L464, §2-2:L135` → P0-4); P1 미해소/부분 — `P1-5`(`§2-4:L422` → P0-2; `§2-5:L441` → P1-6), `P1-7`(`machine`, `htcs_designs.py check()` → P1-7), `P1-3`(`§2-0:L93` → P1-6), `P1-8`(`§2-1:L118, §8:L541` → P0-3), `P1-1`(`§4 G6:L476` → P2-1); P2 부분 — `P0-3` 경미(`§4 G5:L475` → P2-2), `P2-3, P2-4, P2-5, P2-6`(→ P2-5).
* Q9 (그 외 P0/P1): 위 P0-2(`cuts()` 비대칭·`틀린_대조` 사문화), P1-1(`judge()` 반쪽 실패 자리 불일치), P1-2(3열 G4 검정력 손실·`machine` 누락), P1-3(`미정` 후보 풀·`In3` 누락·`기록만` 선행 누출), P1-5(`litdb` 우회 3편), P1-7(`check()` 잔여 구멍 9건)에 정리했습니다.
