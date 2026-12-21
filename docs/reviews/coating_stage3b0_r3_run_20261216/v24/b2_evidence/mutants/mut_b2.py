"""Targeted mutants for tool v2.4 bundle 2 (scratch harness; the repository is never modified).

Uses the repository mutation harness helpers (copy tree, block maker) on a scratch copy; each mutant replaces exact
text (each old string must occur exactly once in the tool), the copy's block maker refreshes the pins, then:
  tier 1 = the bundle-2 test set (the new tests 106-115 and the old tests whose expectations bundle 2 changed);
  tier 2 = the whole light suite (S3R3_SKIP_HEAVY=1), for a tier-1 survivor and for every mutant marked FULL
           (Codex L1407 / L2306 / L2223 and the recheck's M55 / M56 / M57 run the whole suite as Codex and the recheck did).
Files are restored byte for byte after each mutant.  Usage: mut_b2.py <worktree> <empty dest> [ids,...|DRY]"""
import ast, json, re, runpy, subprocess, sys, time
from pathlib import Path

WT = Path(sys.argv[1]).resolve()
dest = Path(sys.argv[2]).resolve()
arg = sys.argv[3] if len(sys.argv) > 3 else ""
DRY = arg == "DRY"
only = set(arg.split(",")) if (arg and not DRY) else set()
h = runpy.run_path(str(WT / "docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py"))
D, R, MK, BLK, MOD, TREL = h["DRV"], h["RUN"], h["MK"], h["BLK"], h["TEST_MOD"], h["TEST_REL"]

T_B2 = ("37", "79", "81", "87", "89", "90", "91", "94") + tuple(str(i) for i in range(106, 116))
FULL = "FULL"

SIG_HEAD = ('    if core is not None or not isinstance(ex, dict) or ex.get("type") not in SIGNAL_EXCEPTION_TYPES:\n'
            '        return None\n')
SIG_TIMING = '    if ex.get("timing") != "IN_STEP" or type(ex.get("steps_done")) is not int or ex.get("steps_done") != calls:\n'
CUT_LEAVES = ('    cut_leaves = ({f"per_phase.{cut_loc[0]}.ulp_ratio_at_max"}\n'
              '                  if (isinstance(cut_st, dict) and _counter(cut_st.get("max_at_step")) == sig_step\n'
              '                      and _counter(cut_st.get("max_at_phase_step")) == cut_loc[1]\n'
              '                      and _obs_count(cut_st, "n_w_blade_positive") >= 2) else set())\n')
CUT_LEAVES_V23 = ('    cut_leaves = {f"per_phase.{name}.ulp_ratio_at_max" for name, st in per_obs.items()\n'
                  '                  if sig_step is not None and isinstance(st, dict) and _counter(st.get("max_at_step")) == sig_step}\n')

# (id, [(old, new), ...], tier-1 tests or FULL, what is removed or weakened)
M = [
 # ---- B · R3V23-P103 (sign propagation, observer kinds)
 ("B01", [('        if j_nan and kinds.get("W_b", set()) - {"nan"}:\n            probs.append("STEP_CHAIN_KIND")\n', '')],
  T_B2, "step kinds: a NaN j next to a non-NaN W_b accepted"),
 ("B02", [('        if any("nan" in kinds.get(f, ()) for f in ("j_bn", "j_bt", "K_before", "K_after", "W_b")) \\\n'
           '                and kinds.get("w_blade", set()) - {"nan"}:\n            probs.append("STEP_CHAIN_KIND")\n', '')],
  T_B2, "step kinds: a NaN operand next to a +-inf w_blade accepted (Codex K_before=nan w=-inf)"),
 ("B03", [('    probs.extend(step_kind_problems(placed))   # v2.4 bundle 2 (R3V23-P103): before any waiver\n', ''),
          ('        placed = [x for x in placed if x[0] != sig_step]\n',
           '        placed = [x for x in placed if x[0] != sig_step]\n    probs.extend(step_kind_problems(placed))\n')],
  T_B2, "step kinds read after the signal waiver (the cut call's kinds unread)"),
 ("B04", [('        probs.append("W_BLADE_NEG_INF_BUT_CUM_D_C_FINITE")', '        pass')],
  T_B2, "w_blade -inf next to a finite cum_D_c accepted (Codex records / sums explicit finite)"),
 ("B05", [('            elif not observer_kind_possible(path, r.get("kind")):   # v2.4 bundle 2 (R3V23-P103)\n'
           '                probs.append("OBSERVER_RECORD_KIND_IMPOSSIBLE")\n', '')],
  T_B2, "observer record kind not checked"),
 ("B06", [('_OBS_KIND_PHASE = {"max_jbn": ("+inf",),', '_OBS_KIND_PHASE = {"max_jbn": ("+inf", "nan"),')],
  T_B2, "observer kinds: a NaN max_jbn accepted (recheck M15)"),
 ("B07", [('_OBS_KIND_TOP = {"sum_pos_blade_observed": ("nan", "+inf"),',
           '_OBS_KIND_TOP = {"sum_pos_blade_observed": ("nan", "+inf", "-inf"),')],
  T_B2, "observer kinds: a -inf observed positive sum accepted"),
 ("B08", [('"ulp_ratio_at_max": ("+inf",), "k_before_at_max": ("-inf",)', '"ulp_ratio_at_max": ("+inf", "nan"), "k_before_at_max": ("-inf",)')],
  T_B2, "observer kinds: a NaN ULP ratio accepted (v2.3 test_81 kind)"),
 # ---- B · R3V23-P104 (record identity, key form)
 ("B09", [('    return env_key_wellformed(k) and not env_key_problems(k)\n',
           '    return isinstance(k, dict) and all(k.get(f) not in (None, "", []) for f in\n'
           '                                       ("python_version", "numpy_version", "blas_name", "blas_version", "blas_core", "cpu_model"))\n')],
  T_B2, "_key_complete back to v2.3 (cpu_model=False / any non-empty value is a complete key)"),
 ("B10", [('        if not _SITE_RE.match(site):\n            return False\n', '')],
  T_B2, "identity: a site outside the pattern accepted"),
 ("B11", [('            if not (nf.get("reason") == "NONFINITE_STEP_VALUE" and isinstance(nf.get("phase"), str) and nf.get("phase")\n',
           '            if not (isinstance(nf.get("phase"), str) and nf.get("phase")\n')],
  T_B2, "identity: a step record with another reason accepted"),
 ("B12", [('                    and _counter(nf.get("phase_step")) not in (None, 0) and _counter(nf.get("step")) not in (None, 0)):\n'
           '                return False\n',
           '                    and _int(nf.get("phase_step")) is not None and _int(nf.get("step")) is not None):\n'
           '                return False\n')],
  T_B2, "identity: step place 0 / bool / integral float accepted (v2.3 _int)"),
 ("B13", [('                  and nf.get("reason") == _source_reason(site)):', '                  ):')],
  T_B2, "identity: a return record with the observer's reason accepted"),
 ("B14", [('    return bool(r.get("reason") == _source_reason(site) and r.get("phase") == "AT_RETURN"',
           '    return bool(r.get("reason") in ("NONFINITE_AT_RETURN", "NONFINITE_OBSERVER") and r.get("phase") == "AT_RETURN"')],
  T_B2, "record form: either return reason at either source (v2.3; Codex reason)"),
 ("B15", [('        if ex.get("timing") not in EXCEPTION_TIMINGS:\n            return False\n', '')],
  T_B2, "identity: an exception timing outside the three accepted"),
 ("B16", [('        if _counter(ex.get("first_repo_line")) in (None, 0):', '        if _int(ex.get("first_repo_line")) is None:')],
  T_B2, "identity: repo line 0 / bool / float accepted (v2.3 _int)"),
 ("B17", [('                                                  and _counter(ex.get("phase_step")) not in (None, 0)\n',
           '                                                  and _int(ex.get("phase_step")) is not None\n')],
  T_B2, "identity: IN_STEP phase step 0 / bool / float accepted"),
 ("B18", [('                                                  and _counter(ex.get("steps_done")) is not None):\n',
           '                                                  and _int(ex.get("steps_done")) is not None):\n')],
  T_B2, "identity: IN_STEP steps_done -1 accepted (Codex in step -1)"),
 ("B19", [('                probs.append("STEP_RECORD_DUPLICATE")', '                pass')], T_B2, "identity: a repeated step record accepted"),
 ("B20", [('                probs.append("STEP_RECORD_ORDER")', '                pass')], T_B2, "identity: step records out of order accepted"),
 ("B21", [('                probs.append("STEP_RECORD_AFTER_STEPS_DONE")', '                pass')], T_B2,
  "identity: a step record after steps_done accepted"),
 ("B22", [('                probs.append("OBSERVER_RECORD_DUPLICATE")', '                pass')], T_B2, "identity: an observer leaf twice accepted"),
 ("B23", [('                probs.append("RETURN_RECORD_DUPLICATE")', '                pass')], T_B2,
  "identity: a return path twice accepted (Codex conflict)"),
 ("B24", [('                probs.append("RETURN_RECORD_ORDER")', '                pass')], T_B2, "identity: an r2 record before a core record accepted"),
 ("B25", [('                probs.append("CORE_RETURN_RECORD_AT_R2_KEY")', '                pass')], T_B2, "identity: a core record at an r2 key accepted"),
 ("B26", [('                probs.append("R2_RETURN_RECORD_AT_CORE_KEY")', '                pass')], T_B2,
  "identity: an r2 record at a core key accepted (Codex wrong_site)"),
 ("B27", [('                probs.append("RETURN_RECORD_BEFORE_RETURN")', '                pass')], T_B2,
  "identity: a return record next to an IN_STEP exception accepted (Codex in step core_return)"),
 ("B28", [('        probs.append("EXCEPTION_STEPS_DONE_BELOW_OBSERVER_CALLS")', '        pass')], T_B2,
  "identity: more observer calls than steps_done accepted"),
 ("B29", [('    for code in record_identity_problems(rec, ok_recs):\n        tool.append(f"NONFINITE_RECORD_IDENTITY:{code}")\n', '')],
  T_B2, "classifier: record identity not read"),
 ("B30", [('"blade_projection_diag", ', '')], T_B2, "R2_OWN_TOP_KEYS without blade_projection_diag (the AST-derived set differs)"),
 # ---- B · R3V23-P105 (twin fields, positive-row maximum)
 ("B31", [('        tool.extend(observer_twin_problems(obs, ok_recs, rec))   # v2.4 bundle 2 (R3V23-P105)\n', '')],
  T_B2, "classifier: twin window fields not read"),
 ("B32", [('        elif not (_is_num(a) and _is_num(b) and _bit_eq(a, b)):',
           '        elif not (_is_num(a) and _is_num(b) and abs(a - b) <= abs(b) * 1e-12):')], T_B2, "twins: one ulp apart accepted"),
 ("B33", [('        elif not (_is_num(a) and _is_num(b) and _bit_eq(a, b)):',
           '        elif a is not None and b is not None and not _bit_eq(a, b):')], T_B2,
  "twins: one null copy next to a number accepted (Codex finite load but NaN W)"),
 ("B34", [('            if whole and (ka or kb) and ka != kb:', '            if False:')], T_B2, "twins: two null copies of different kinds accepted"),
 ("B35", [('        out.append("ROW_MAX_POSITION_MISMATCH")', '        pass')], T_B2,
  "row maximum: max_at_step != phase start + max_at_phase_step - 1 accepted"),
 ("B36", [('    return bool(_bit_eq(st.get("max_w_blade_positive"), w) and _int(st.get("max_at_phase_step")) == sp',
           '    return bool(_int(st.get("max_at_phase_step")) == sp')], T_B2,
  "row maximum: the maximum value not compared with its row (Codex max -1.0 / 1.0)"),
 ("B37", [('        if best is None or x[3][5] > best[3][5]:', '        if best is None or x[3][5] >= best[3][5]:')], T_B2,
  "row maximum: the last largest row instead of the first"),
 ("B38", [('                and _bit_eq(st.get("ulp_ratio_at_max"), ulp))', '                and True)')], T_B2,
  "row maximum: the ULP ratio not compared"),
 ("B39", [('_bit_eq(st.get("k_before_at_max"), kb)', 'True')], T_B2, "row maximum: K_before at the maximum not compared"),
 ("B40", [('        if st.get("max_w_blade_positive") is not None and not (mx is not None and all(mx >= x[3][5] for x in mine)):',
           '        if False:')], T_B2, "row maximum: a lost phase's maximum below a kept row accepted"),
 ("B41", [('    elif not (mx is not None and all(mx > x[3][5] for x in mine)):   # a dropped later row replaced every kept one\n'
           '        out.append("ROW_MAX_ROW_MISMATCH")\n', '')], T_B2,
  "row maximum: rows cut at the cap - a later maximum not above the kept rows accepted"),
 ("B42", [('        probs.extend(_row_max_problems(st, k, bounds[name][0], prow.get(name, []), last_kept, dropped,\n'
           '                                       lost=name in lost_ph, unread=name in skp or name in unread_ph))\n', '')],
  T_B2, "row maximum: not compared at all"),
 # ---- C · R3R3-P201 / R3RC-P301 / R3FX-P301 (signal waiver, lost call, PINCH pairs)
 ("M55", [(SIG_HEAD, SIG_HEAD + '    if ex.get("timing") == "IN_STEP":\n        return None\n')], FULL,
  "recheck M55: the waiver off for an IN_STEP signal"),
 ("M56", [(SIG_HEAD, SIG_HEAD + '    if ex.get("timing") == "PRE_STEP":\n        return None\n')], FULL,
  "recheck M56: the waiver off for a PRE_STEP signal (equivalent in v2.4: PRE_STEP has no waiver)"),
 ("M57", [(SIG_HEAD, SIG_HEAD + '    # neutral mutant (comment only)\n')], FULL, "recheck M57: neutral control (comment only)"),
 ("C01", [(SIG_TIMING, '    if type(ex.get("steps_done")) is not int or ex.get("steps_done") != calls:\n')], T_B2,
  "waiver: timing not required to be IN_STEP"),
 ("C02", [(SIG_TIMING, '    if ex.get("timing") != "IN_STEP" or _int(ex.get("steps_done")) != calls:\n')], T_B2,
  "waiver: steps_done 3.0 / True accepted"),
 ("C03", [(SIG_TIMING, '    if ex.get("timing") != "IN_STEP" or type(ex.get("steps_done")) is not int:\n')], T_B2,
  "waiver: steps_done != observer calls accepted (Codex bad step)"),
 ("C04", [('    if loc is None or type(ex.get("phase_step")) is not int or (ex.get("phase"), ex.get("phase_step")) != loc:',
           '    if loc is None:')], T_B2, "waiver: the exception place not compared with the schedule (Codex bad phase)"),
 ("C05", [('    if loc is None or type(ex.get("phase_step")) is not int or (ex.get("phase"), ex.get("phase_step")) != loc:',
           '    if loc is None or (ex.get("phase"), ex.get("phase_step")) != loc:')], T_B2, "waiver: phase step 3.0 accepted"),
 ("C06", [('    if obs.get("extra_observation_calls") != 2 * calls:\n        return None\n', '')], T_B2,
  "waiver: extra KE reads not compared"),
 ("C07", [('    if obs.get("extra_observation_calls") != 2 * calls:', '    if obs.get("extra_observation_calls") not in (2 * calls - 1, 2 * calls):')],
  T_B2, "waiver: 2n-1 KE reads accepted"),
 ("C08", [('        if v is None or not want - lost.get(nm, 0) <= v <= want:\n            return None\n', '        pass\n')], T_B2,
  "waiver: calls per phase not compared"),
 ("C09", [('        if v is None or not want - lost.get(nm, 0) <= v <= want:', '        if v is None or not want <= v <= want:')], T_B2,
  "waiver: a located on_step failure no longer explains its own phase's short count"),
 ("C10", [('        if v is None or not want - lost.get(nm, 0) <= v <= want:', '        if v is None or not want - lost.get(nm, 0) <= v:')],
  T_B2, "waiver: more calls than the schedule up to step n accepted"),
 ("C11", [('    if not isinstance(cbp, dict) or not set(cbp) <= set(names) or any(n is None for _nm, n in table):',
           '    if not isinstance(cbp, dict) or any(n is None for _nm, n in table):')], T_B2, "waiver: an unknown phase key accepted"),
 ("C12", [('    if at & _STEP_J_FIELDS and "w_blade" in at and "W_b" not in at:\n        return None\n    return calls\n',
           '    return calls\n')], T_B2, "waiver: the prefix rule dropped (j with w_blade and no W_b waived)"),
 ("C13", [('    sig_step = signal_cut_step(receipt, receipt.get("core_result_raw"), calls, recs, phases)',
           '    sig_step = signal_cut_step(receipt, core, calls, recs, phases)')], T_B2,
  "waiver: the normalised core (a malformed [] reads as missing - Codex malformed core)"),
 ("C14", [(SIG_TIMING, '    if calls is None:\n'
                       '        steps = [s for s in (_counter(r.get("step")) for r in recs if r.get("site") == "step") if s is not None]\n'
                       '        return max(steps) if steps else None\n' + SIG_TIMING)], T_B2,
  "waiver: v2.3's last-record fallback back (a report without calls picks the cut step)"),
 ("C15", [('                      and _obs_count(cut_st, "n_w_blade_positive") >= 2) else set())',
           '                      and _obs_count(cut_st, "n_w_blade_positive") >= 1) else set())')], T_B2,
  "cut maximum: a first maximum of the phase (no earlier ULP) waived"),
 ("C16", [('                      and _counter(cut_st.get("max_at_phase_step")) == cut_loc[1]\n', '')], T_B2,
  "cut maximum: phase step not compared"),
 ("C17", [(CUT_LEAVES, CUT_LEAVES_V23)], T_B2, "cut maximum: v2.3 form (any phase with max_at_step = cut step)"),
 ("C18", [('    if k <= 0:\n        return g == w\n    return g is not None', '    if True:\n        return g == w\n    return g is not None')],
  T_B2, "lost call: counts compared exactly (located on_step failure explains nothing - v2.3)"),
 ("C19", [('    return g is not None and w is not None and w - k <= g <= w', '    return g is not None and w is not None and g <= w')],
  T_B2, "lost call: more than k short accepted"),
 ("C20", [('            if not (k > 0 and mo is not None and mk is not None and mo <= mk):', '            if True:')], T_B2,
  "lost call: maximum j differences never explained"),
 ("C21", [('            if not (k > 0 and mo is not None and mk is not None and mo <= mk):',
           '            if not (k > 0 and mo is not None and mk is not None and mo >= mk):')], T_B2,
  "lost call: observer maximum j above the kernel's accepted"),
 ("C22", [('            if not _int(ent.get("steps")) <= lost.get(name, 0):', '            if False:')], T_B2,
  "lost call: a phase the observer never entered accepted with any step count"),
 ("C23", [('        if e.get("which") == "on_step" and isinstance(e.get("phase"), str):', '        if isinstance(e.get("phase"), str):')],
  T_B2, "lost call: KE-read failures (before / after) also counted as lost calls"),
 ("C24", [('    for e in xf if ok else []:', '    for e in []:')], T_B2, "lost call: on_step_lost always empty"),
 ("C25", [('        and all(_count_short_by(cbp.get(n, 0), v, lost.get(n, 0)) for n, v in exp["per_phase"].items())',
           '        and all(_count_short_by(cbp.get(n, 0), v, 0) for n, v in exp["per_phase"].items())')], T_B2,
  "crosscheck: calls_by_phase without the lost calls"),
 ("C26", [('    cc["blade_steps_match_r2_diag"] = _blade_diag_match(obs.get("per_phase"), core.get("blade_projection_diag"), lost)',
           '    cc["blade_steps_match_r2_diag"] = _blade_diag_match(obs.get("per_phase"), core.get("blade_projection_diag"))')],
  T_B2, "crosscheck: blade diagnostics without the lost calls"),
 ("C27", [('    if pinch_load_nf or pinch_lost:', '    if pinch_load_nf:')], T_B2, "lost call: PINCH loads not derived"),
 ("C28", [('    if dwell_load_nf or dwell_lost:', '    if dwell_load_nf:')], T_B2, "lost call: P_dwell not derived"),
 ("C29", [('    dwell_lost = any(e.get("phase") == "DWELL" and w_start is not None and (_int(e.get("phase_step")) or 0) >= w_start\n',
           '    dwell_lost = any(e.get("phase") == "DWELL"\n')], T_B2,
  "lost call: a DWELL failure before the second-half window also derives P_dwell"),
 ("C30", [('            if pinch_load_nf and not _load_value_ok(core, lo, q, nf_top, obs_nf, early):',
           '            if not _load_value_ok(core, lo, q, nf_top, obs_nf, early):')], T_B2,
  "lost call: the non-finite value rule applied to a lost sample (null window load = LOAD_FIELD_INVALID)"),
 ("C31", [('        pinch_dts = [d for d, _p in self.pinch_pairs]\n        pinch_ps = [q for _d, q in self.pinch_pairs]\n',
           '        pinch_dts = list(self.pinch_dts)\n        pinch_ps = list(self.pinch_ps)\n')], T_B2,
  "PINCH samples: report back to the two lists (Codex cut2 / cut3)"),
 ("C32", [('    if type(k) is not int or k < 1:\n        return None\n    lo = 1\n', '    if _int(k) is None or k < 1:\n        return None\n    lo = 1\n')],
  T_B2, "locate_step: an integral float / bool step located"),
 # ---- E · R3R2-P203 subcase (stored sums, per-source drops)
 ("E01", [('        tool.extend(stored_sum_problems(rec, ok_recs, xf_ok, xf))   # v2.4 bundle 2 (R3R2-P203 subcase)\n', '')],
  T_B2, "classifier: stored blade sums not compared"),
 ("E02", [('        return ["STORED_VALUES_CONTRADICT:SUM_POS_BLADE_NULL_MISMATCH"]', '        return []')], T_B2,
  "stored sums: one null of the pair accepted (Codex F3 / F4 / F5 with row)"),
 ("E03", [('            return ["STORED_VALUES_CONTRADICT:SUM_POS_BLADE_KIND_MISMATCH"]', '            return []')], T_B2,
  "stored sums: both null with different record kinds accepted"),
 ("E04", [('    if not (_counter(obs.get("memory_errors")) == 0 and _counter(obs.get("internal_errors")) == 0 and xf_ok and not xf):\n'
           '        return []\n', '')], T_B2, "stored sums: compared also with an observer error (may skip an addition)"),
 ("E05", [('                tool.append(f"LA_A_PARTIAL_NONFINITE_BUT_SUM_FINITE:{k}")', '                pass')], T_B2,
  "L-A: a non-finite partial next to a finite total accepted (Codex F5)"),
 ("E06", [('                         lock_check=lock_rec, dropped_by_source=by_src)', '                         lock_check=lock_rec)')],
  T_B2, "receipt: per-source drop record not passed"),
 ("E07", [('            if self.nonfinite_first_dropped is None:   # v2.4 bundle 2 (R3R2-P203): where the step source\'s cap began\n',
           '            if True:\n')], T_B2, "observer: the last dropped record instead of the first"),
 ("E08", [('                        if rec.first_dropped is None:\n', '                        if True:\n')], T_B2,
  "sanitizer: the last dropped record instead of the first"),
 ("E09", [('    cut = recs[NONFINITE_CAP] if len(recs) > NONFINITE_CAP else None', '    cut = recs[-1] if len(recs) > NONFINITE_CAP else None')],
  T_B2, "receipt cap: the last record instead of the first dropped"),
 # ---- G · Codex line mutants (whole suite, as Codex ran them)
 ("G1407", [('            return any(x.get("field") in _PINCH_PER_DISK_ARGS and _int(x.get("index")) == d for x in nfl)',
             '            return any(x.get("field") in _PINCH_PER_DISK_ARGS and _int(x.get("index")) in (d,d+1) for x in nfl)')], FULL,
  "Codex L1407: a neighbour disk's non-finite argument accepted as derived"),
 ("G2306", [('            if path == "j_bn" and phase == "PINCH" and lo_obs.get("I_pinch") is not None:',
             '            if path == "j_bn" and phase == "PINCH" and ps > 1 and lo_obs.get("I_pinch") is not None:')], FULL,
  "Codex L2306: the first PINCH step left out of the I_pinch comparison"),
 ("G2223a", [(SIG_HEAD, SIG_HEAD.replace('    if core is not None', '    if (isinstance(ex, dict) and ex.get("timing") == "IN_STEP") or core is not None'))],
  FULL, "Codex L2223: the waiver off for IN_STEP (= M55 written on the same line)"),
 ("G2223b", [(SIG_HEAD, SIG_HEAD.replace('    if core is not None or', '    if False or'))], FULL,
  "Codex L2223: the core-present check removed"),
 ("G2223c", [(SIG_HEAD, SIG_HEAD.replace('    if core is not None', '    if (ex and ex.get("type") == "KeyboardInterrupt") or core is not None'))],
  FULL, "Codex L2223 extra: the waiver off for KeyboardInterrupt"),
]


def run_tests(names, timeout=3600):
    """names = tuple of test numbers, or FULL (the whole light suite). Returns rc, secs, failing test functions, last lines."""
    t0 = time.perf_counter()
    if names == FULL:
        ids = [MOD]
    else:
        tree = ast.parse((dest / TREL).read_text(encoding="utf-8"))
        ids = [f"{MOD}.{c.name}.{f.name}" for c in tree.body if isinstance(c, ast.ClassDef)
               for f in c.body if isinstance(f, ast.FunctionDef) and f.name.startswith("test_") and f.name.split("_")[1] in names]
        assert len(ids) == len(names), (len(ids), names)
    try:
        p = subprocess.run([sys.executable, "-m", "unittest", "-q", *ids], cwd=str(dest), env=h["_env"](),
                           capture_output=True, text=True, timeout=timeout)
        rc, out = p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        rc, out = 124, "TIMEOUT"
    fails = sorted({m.group(1) for m in re.finditer(r"^(?:FAIL|ERROR): (test_\w+)", out, re.M)})
    tail = [ln for ln in out.splitlines() if ln.startswith(("Ran ", "OK", "FAILED"))]
    return rc, time.perf_counter() - t0, fails, " | ".join(tail)


if not DRY:
    assert not dest.exists() or not any(dest.iterdir()), "dest must be empty"
    dest.mkdir(parents=True, exist_ok=True)
    h["_copy_tree"](dest)
src_root = WT if DRY else dest
saved = {p: (src_root / p).read_bytes() for p in (D, R, MK, BLK)}
bad = []
for mid, pairs, _t, _w in M:
    text = saved[D].decode("utf-8")
    for old, new in pairs:
        if text.count(old) != 1:
            bad.append((mid, old[:70], text.count(old)))
            break
        text = text.replace(old, new, 1)
    else:
        try:
            ast.parse(text)
        except SyntaxError as e:
            bad.append((mid, "SyntaxError", str(e)))
print(json.dumps({"id": "ANCHORS", "mutants": len(M), "bad": bad}, ensure_ascii=False), flush=True)
if DRY or bad:
    sys.exit(0 if not bad else 1)
if not only or "BASE" in only:
    rc, secs, fails, tail = run_tests(T_B2)
    print(json.dumps({"id": "BASE", "rc": rc, "secs": round(secs, 1), "tests": len(T_B2), "fails": fails, "tail": tail}), flush=True)
for mid, pairs, tests, what in M:
    if only and mid not in only:
        continue
    text = saved[D].decode("utf-8")
    for old, new in pairs:
        text = text.replace(old, new, 1)
    (dest / D).write_bytes(text.encode("utf-8"))
    mk = h["_maker"](dest)
    rc, secs, fails, tail = run_tests(tests)
    rec = {"id": mid, "what": what, "maker_rc": mk, "tier": "full" if tests == FULL else "b2_set", "rc": rc,
           "killed": rc != 0, "secs": round(secs, 1), "fails": fails, "tail": tail}
    if tests != FULL and rc == 0:   # a tier-1 survivor: the whole light suite
        rc2, secs2, fails2, tail2 = run_tests(FULL)
        rec.update(full_rc=rc2, full_killed=rc2 != 0, full_secs=round(secs2, 1), full_fails=fails2, full_tail=tail2)
    print(json.dumps(rec, ensure_ascii=False), flush=True)
    for p, blob in saved.items():
        (dest / p).write_bytes(blob)
