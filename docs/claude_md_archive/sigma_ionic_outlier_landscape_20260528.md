# σ_ionic outlier landscape — 이력 (DEPRECATED 두 절)

원래 자리 = `CLAUDE.md` 2165–2195 · 2206–2268 줄 (12-16 판) · 원문 그대로 · "⊗ DO NOT try to add more form terms" 문단은 CLAUDE.md 에 남김.

### σ_ionic outlier landscape (DEPRECATED — see CLOSE-OUT 2026-05-28 for current 5-outlier list)
### (after C4 adoption, n=90, LOOCV 0.9687, 2026-05-28)
With the C4 augmented form, 3 cases remain >30% (down from 4) and 10 cases
remain >20% (down from 12).  4 particulate-corner cases (particulate_7,
_10, _5, _12_S2) which all previously sat 22-37% out are now ALL within
±20%.  The remaining 10 outliers split into three diagnostic classes:

  CLASS A — PER-SEED NOISE (6 cases, unfixable by any form term):
    input_8mAh_real_10 (-41%): isolated 10:0 r_SE=0.5, 4-edge sensitivity
    input_1mAh_9_S5    (+32%): sibling tail (within sibling spread)
    input_1mAh_9_S2    (-29%): sibling tail
    input_1mAh_8       (+22%): isolated 5:5
    input_1mAh_8_AMP   (+24%): isolated 10:0
    input_8mAh_8_AMP   (-20%): isolated 10:0
  CLASS B — r_SE = 0.5 OVER-PREDICTION (3 cases, P2=0 at r_SE=0.5):
    input_S_2          (+25%): 0:10 SE-rich
    input_1mAh_5_AMP   (+30%): 10:0 SE-rich
    input_6mAh_real_10 (+23%): 10:0 D1+
  CLASS C — MARGINAL-PERCOLATION EDGE (1 case):
    input_6mAh_real_6  (+32%): 0:10 r_SE=1.5 BUT CN=2.7 (below typical
       percolation threshold); form being asked to extrapolate near φc·CN
       boundary.

Bidirectional 0:10·SE-rich corner now PARTIALLY resolved:
  • r_SE ≥ 1µm UNDER-prediction side: FIXED (particulate_7 -24→±20%,
    particulate_10 -37→±20%) by gated P2 term
  • r_SE = 0.5  OVER-prediction side: PARTIALLY (particulate_5 +22→<20%
    via Δcov; input_S_2 stays +25% — Δcov insufficient)
  P2 is mathematically zero at r_SE=0.5 — cannot help the over-prediction
  side; would need a separate r_SE=0.5-active term but corpus has only
  3 such corner cases → cannot validate (leave-corner-out would FAIL).
### σ_ionic outlier landscape (DEPRECATED, kept for history)
Corpus n=90, LOOCV 0.9634, |err|>30% in 4 cases.  All 4 individually
analyzed; NONE are form-of-equation failures, all are data limitations:

  1. input_1mAh_9 (base, +45%) — REMOVED as per-seed anomaly (σ_act=0.020
     vs 5 _Sn siblings 0.029-0.035, sibling median 0.033, base = 61%).
     Same pattern as input_particulate_12_S3.  Now in _EXCLUDED_NAMES.

  REMAINING 4 (|err|>30%):

  2. input_8mAh_real_10 (-44%) — 4 form-sensitivity edges simultaneously:
       (i) φ−φc = 0.016 (near-threshold, amplified variance);
       (ii) τ_Laplace=3.53 vs τ_Dijkstra=1.29 (constriction overhead 2.73×,
            form uses Laplace which over-penalizes);
       (iii) Hertz→physics amplification +133% (unusual; form uses physics
             cov which inflates σ_base, then C_blend over-corrects);
       (iv) 10:0 → g_phys≈0 → no δ rounding to soften the threshold edge.
     Cumulative effect: form predicts ~half of σ_act.  Isolated case
     (no siblings) → cannot distinguish data anomaly from form-region
     limitation.  Keep as outlier; do NOT tune form to fit it.

  3. input_particulate_10 (-37%) — 62:38 D1.5 corner UNDER-prediction.
     Paired with #4 input_S_2 below (same regime, opposite r_SE end).

  4. input_S_2 (+32%) — 0:10 SE-rich r_SE=0.5µm OVER-prediction.  Same
     0:10·SE-rich regime as particulate_10, but at small r_SE.  These
     two reveal a BIDIRECTIONAL r_SE-dependent error in the 0:10·φ>0.30
     corner that the form cannot capture with a single multiplicative
     factor:
        r_SE = 0.5µm   form OVER-predicts:  input_S_2 +32%, particulate_5 +22%
        r_SE ≥ 1.0µm   form UNDER-predicts: particulate_7 -24%, particulate_10 -37%
     Actual σ varies 0.20 (r_SE=0.5) → 0.67 (r_SE=1.5) at the same
     composition (φ≈0.40, 0:10), a 3× span; form is approximately flat
     because Cronau(r_SE) saturates to 1.0 for all r_SE ≥ 0.5.
     P2 = (φ−φc)²·(r_SE−0.5)+ catches the under-prediction side (Δ
     LOOCV +0.0072) but is mathematically zero at r_SE=0.5 — so it
     CANNOT fix the over-prediction side.  This is why P2 failed the
     leave-corner-out test: bulk-only fit found β<0 to compensate the
     over-prediction at r_SE=0.5, but full-fit needs β>0 for the
     under-prediction at r_SE≥1.0.  Bidirectional bias = single
     multiplicative correction insufficient.  Must add MORE DATA on
     BOTH ends (multi-seed at particulate_5/S_2 AND particulate_7/_10).

  5. input_1mAh_9_S5 (+33%) — sibling spread tail (σ_act=0.029, 88% of
     family median 0.033).  Within sibling spread → NOT removed; logged
     as form-prediction outlier rather than data anomaly.

(Note: input_6mAh_real_6 (CN=2.7 marginal-percolation) is at +28%,
just under the 30% cutoff after the 1mAh_9 base exclusion shifted the
overall fit slightly.  Still a form-region edge case; included in the
"|err|>20%" outlier table.)

Path forward = data, not form:
  • multi-seed at 1mAh_9 design IS available (5 siblings) → if we average
    σ_act across siblings = 0.033 (med), form predicts 0.028 (-15% err)
    → averaging clears the family from the outlier list
  • multi-seed at BOTH ends of the 0:10·φ>0.30 r_SE-sweep (particulate_5
    + S_2 at r_SE=0.5, AND particulate_7/_10 at r_SE≥1.0) would tell us
    whether the 3× σ_act swing at fixed composition is a clean function
    of r_SE or per-seed noise.  ONLY then can we decide if a (φ−φc)·r_SE
    family of corrections is real physics or noise.
  • multi-seed at 8mAh_real_10 design would tell us if -44% is anomaly
    or genuine form limitation in the φ≈φc·10:0 regime
