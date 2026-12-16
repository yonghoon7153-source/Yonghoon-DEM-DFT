#!/usr/bin/env python3
"""Wave 1H v0.5 evidence (SELF-244): the v0.4 README section 5 count of machine-gate boundaries, done again with the
inclusive bounds, and every JSON token around every boundary read through the v0.5 entry rule of the tool.

Run from the repository root:
    python3 -B docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v05_fix_evidence_20261216/count_boundaries.py

Reads the two sealed 12c receipts of Wave 1G Stage 1 (the s101 / s202 references) and imports scripts/
suyoung_3d_wave1h.py for its JSON entry functions only.  No 14c file, no server, no state file.  Deterministic output.

Per token (a JSON number text) three readings:
  source  the token's own decimal value (exact rational)
  float   the value the frozen gate functions see: the shortest float64 text of float(token) (w1g._dec), exact rational
  v0.5    the tool's entry rule on that token in that field (the decimal twin + raw_number_errors_w1h; for a receipt the
          gate fields' stored digits): accepted or refused
'flip' = the gate predicate differs between source and float.  The claim checked: no accepted token flips.
"""
from __future__ import annotations

from collections import Counter
from decimal import Decimal
from fractions import Fraction as F
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "scripts"))
import suyoung_3d_wave1h as w1h  # noqa: E402

RECEIPTS = REPO / "docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/out_wave1g"
TARGET = F("0.3")
SPACING = Decimal("1e-20")          # the same comb as the Codex W1H-V04 sweep: 4,089 source texts per boundary
HALF = 2044


def mech_gate(key: str, x: F, ref: F) -> bool:
    """Registration section 3-1 machine gates on one 14c value (the 12c value = ref), exact."""
    if key.startswith("ke_"):
        return F(0) <= x < F("0.01")
    if key.startswith("p_"):
        return abs(x - TARGET) / TARGET < F("0.15") and abs(x - ref) / TARGET < F("0.10")
    return abs(x - ref) < (F("0.01") if key.startswith("phi") else F("0.05"))


def mech_boundaries(a: dict) -> list[tuple[str, Decimal, str]]:
    """(field, boundary value, kind) of one seed: strict '<' bounds and the inclusive KE lower bound 0 <= KE."""
    out: list[tuple[str, Decimal, str]] = []
    for k in ("ke_am_over_wext_target", "ke_se_over_wext_target"):
        out.append((k, Decimal("0.01"), "strict"))
        out.append((k, Decimal("0"), "inclusive"))
    for k in ("p_top_at_target_gpa", "p_bot_at_target_gpa", "p_top_hold_last25_gpa", "p_bot_hold_last25_gpa"):
        for sign in (-1, 1):
            out.append((k, Decimal("0.30") + sign * Decimal("0.045"), "strict"))
            out.append((k, a[k] + sign * Decimal("0.03"), "strict"))
    for sign in (-1, 1):
        out.append(("phi_deformed_j_load", a["phi_deformed_j_load"] + sign * Decimal("0.01"), "strict"))
        out.append(("f_am_top_hold_end", a["f_am_top_hold_end"] + sign * Decimal("0.05"), "strict"))
    return out


def entry(field: str, token: str, kind: str) -> tuple[bool, F | None]:
    """v0.5 entry rule on {field: token} (kind 'receipt' = with the gate stored digits) -> (accepted, float value)."""
    text = '{"%s": %s}' % (field, token)
    obj, err = w1h._parse_json_strict_w1h(text, parse_float=w1h._json_finite_float)
    if err is not None:
        return False, None
    twin, err = w1h._parse_json_strict_w1h(text, parse_float=w1h._json_decimal_token)
    if err is not None:
        return False, F(repr(float(obj[field])))
    return not w1h.raw_number_errors_w1h(twin, kind=kind), F(repr(float(obj[field])))


def comb(b: Decimal) -> list[str]:
    return [str(b + i * SPACING) for i in range(-HALF, HALF + 1)]


SPECIAL_ZERO = ("-1e-6", "-3e-324", "-2e-324", "-1e-324", "-1e-400", "-0.0", "0", "1e-400", "2e-324", "3e-324",
                "4.9e-324", "5e-324", "1e-6")


def main() -> int:
    refs = {s: json.loads((RECEIPTS / f"w1g_m3_mu25_v0025_12c_{s}.json").read_bytes(), parse_float=Decimal)
            for s in ("s101", "s202")}
    print("tool", w1h.WAVE1H_TOOL_VERSION, "gate_storage_digits", json.dumps(w1h.WAVE1H_GATE_STORAGE_DIGITS,
                                                                            sort_keys=True))
    # --- A. machine gates -------------------------------------------------------------------------------------
    kinds: Counter = Counter()
    tot: Counter = Counter()
    for seed, a in refs.items():
        for key, b, kind in mech_boundaries(a):
            kinds[kind] += 1
            ref = F(a[key]) if not key.startswith("ke_") else F(0)
            tokens = comb(b) + (list(SPECIAL_ZERO) if kind == "inclusive" else [])
            for tok in tokens:
                acc, fval = entry(key, tok, "receipt")
                src = mech_gate(key, F(tok), ref)
                flp = fval is not None and src != mech_gate(key, fval, ref)
                tot["tokens"] += 1
                tot["accepted" if acc else "refused"] += 1
                tot["flips"] += flp
                tot["flips_accepted"] += (flp and acc)
                if flp:
                    tot[f"flips_{kind}"] += 1
                    tot[f"flips_{'source_hold_float_go' if not src else 'source_go_float_hold'}"] += 1
    n_b = sum(kinds.values())
    print("A machine boundaries", n_b, "per_seed", n_b // 2, "strict", kinds["strict"], "inclusive", kinds["inclusive"])
    print("A tokens", json.dumps(dict(sorted(tot.items())), sort_keys=True))
    # --- B. producer-format tokens at each machine boundary (round(v, stored digits), json.dumps) ------------------
    prod: Counter = Counter()
    for seed, a in refs.items():
        for key, b, kind in mech_boundaries(a):
            d = w1h.WAVE1H_GATE_STORAGE_DIGITS[key]
            ref = F(a[key]) if not key.startswith("ke_") else F(0)
            for i in range(-10, 11):
                tok = json.dumps(round(float(b + i * Decimal(1).scaleb(-d)), d))
                acc, fval = entry(key, tok, "receipt")
                prod["tokens"] += 1
                prod[f"tokens_{kind}"] += 1
                prod["accepted" if acc else "refused"] += 1
                prod["flips"] += fval is not None and mech_gate(key, F(tok), ref) != mech_gate(key, fval, ref)
    print("B producer-format tokens", json.dumps(dict(sorted(prod.items())), sort_keys=True))
    # --- C. inclusive technical bounds in the t16 (agy W1HV04-P2-01): r_gb == 0, C1R EXACT == 0, WITHIN_TOL <= tol ----
    tech_bounds = (
        ("r_gb", "== 0", Decimal("0"), lambda x: x == 0),
        ("c1r_exact_rel_or_abs", "== 0", Decimal("0"), lambda x: x == 0),
        ("c1r_within_tol_rel_or_abs", "0 <= x", Decimal("0"), lambda x: F(0) <= x <= F("1e-6")),
        ("c1r_within_tol_rel_or_abs", "x <= tol", Decimal("1e-6"), lambda x: F(0) <= x <= F("1e-6")),
        ("c1r_tol", "0 < tol", Decimal("0"), lambda x: F(0) < x <= F("1e-6")),
        ("c1r_tol", "tol <= 1e-6", Decimal("1e-6"), lambda x: F(0) < x <= F("1e-6")),
        ("origin_parity_abs_diff", "== 0", Decimal("0"), lambda x: x == 0),
    )
    tt: Counter = Counter()
    for name, bound, b, pred in tech_bounds:
        extra = list(SPECIAL_ZERO) if b == 0 else ["0.00000100000000000000005", "0.0000009999999999999999999"]
        for tok in comb(b) + extra:
            acc, fval = entry("x", tok, "t16")
            flp = fval is not None and pred(F(tok)) != pred(fval)
            tt["tokens"] += 1
            tt["accepted" if acc else "refused"] += 1
            tt["flips"] += flp
            tt["flips_accepted"] += (flp and acc)
    print("C technical inclusive bounds", len(tech_bounds), json.dumps(dict(sorted(tt.items())), sort_keys=True))
    # --- D. the named counterexamples of the two windows ----------------------------------------------------------
    named = (("ke_am_over_wext_target", "-1e-324", "receipt"), ("ke_am_over_wext_target", "-1e-400", "receipt"),
             ("ke_se_over_wext_target", "-1e-400", "receipt"), ("ke_am_over_wext_target", "0.0099999999999999999", "receipt"),
             ("phi_deformed_j_load", "0.7586099999999999999", "receipt"), ("phi_deformed_j_load", "0.75860999999999999", "receipt"),
             ("r_gb", "1e-400", "t16"), ("rel_tau2_raw", "1e-400", "t16"), ("rel_tau2_raw", "0.00000100000000000000005", "t16"))
    for field, tok, kind in named:
        acc, _f = entry(field, tok, kind)
        print("D", field, tok, "accepted" if acc else "refused")
    ok = tot["flips_accepted"] == 0 and tt["flips_accepted"] == 0 and prod["refused"] == 0 and prod["flips"] == 0
    print("COUNT_BOUNDARIES_V05_OK" if ok else "COUNT_BOUNDARIES_V05_FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
