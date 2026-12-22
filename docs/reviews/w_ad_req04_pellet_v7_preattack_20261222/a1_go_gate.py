"""Attack 1: inputs whose text verdict is 'not GO' but the module still writes a file (or the reverse)."""
# Written for the module as it was at commit 83ff3aa95: V7_TREE = a checkout of that commit (the paths of the reviewer's machine are taken out).
TREE=__import__('os').environ['V7_TREE']
import sys, math
W=TREE+'/scripts'
sys.path.insert(0, W)
import req04_weak_boundary as wb
import test_req04_weak_boundary as T
GO, HOLD, make_run = T.GO, T.HOLD, T.make_run

def tryit(label, run, expect):
    try:
        c = wb.handover_copies(run)
        got = 'FILES ' + ','.join(sorted(c)) if c else 'no file'
    except wb.WeakBoundaryError as e:
        got = 'REFUSED ' + str(e)[:110]
    except Exception as e:
        got = 'CRASH ' + type(e).__name__ + ' ' + str(e)[:110]
    print(f"{label:<66} text: {expect:<34} module: {got}")

q = lambda **k: {"hold_2p5": dict(GO, **k), "hold_3p0": dict(HOLD)}
tryit("base", make_run(), "2.5 only")
print('--- own-cell contradictions')
tryit("wcheck pass + components normal_na", make_run(qual=q(s4_wcheck_components="normal_na")), "N/A")
tryit("wcheck pass + components na", make_run(qual=q(s4_wcheck_components="na")), "contradiction")
tryit("wcheck_no_pair + components four", make_run(qual=q(s4_wcheck="wcheck_no_pair")), "contradiction")
tryit("main arm + wcheck_no_pair", make_run(qual=q(s4_wcheck="wcheck_no_pair", s4_wcheck_components="na")), "no_pair = comp arm only")
tryit("comp arm + wcheck pass four", make_run(arm='comp_fixed025', qual=q()), "one W -> no pair possible")
tryit("force_source N/A + sign test pass", make_run(qual=q(force_source="N/A")), "force_source_unqualified")
tryit("force_source none", make_run(qual=q(force_source="none")), "force_source_unqualified")
tryit("n_excluded_source 0 but reasons list force_source:1", make_run(qual=q(exclusion_reasons="force_source:1;boundary_bond:1")), "HOLD exclusion_source")
tryit("reasons without counts ('boundary_bond')", make_run(qual=q(exclusion_reasons="boundary_bond")), "HOLD exclusion_unreported")
tryit("reasons 'see log'", make_run(qual=q(exclusion_reasons="see log")), "HOLD exclusion_unreported")
tryit("n_excluded_geom nan", make_run(qual=q(n_excluded_geom="nan")), "not a count")
tryit("n_excluded_geom N/A", make_run(qual=q(n_excluded_geom="N/A")), "not a count")
tryit("n_excluded_geom 3 but reasons say 1", make_run(qual=q(n_excluded_geom="3")), "mismatch")
tryit("frac_excluded_geom_S3 nan", make_run(qual=q(frac_excluded_geom_S3="nan")), "not a fraction")
tryit("frac_excluded_geom_S3 = 7.5", make_run(qual=q(frac_excluded_geom_S3="7.5")), "not a fraction")
tryit("S4 increment '0.0' (canon(0.0))", make_run(qual=q(frac_excluded_geom_S4_increment=wb.canon(0.0))), "2.5 GO (value is 0)")
tryit("na_reason = S4_not_settled with GO", make_run(qual=q(na_reason="S4_not_settled")), "contradiction")
tryit("omitted_repulsion_class not_applicable_mdr_kept", make_run(qual=q(omitted_repulsion_class="not_applicable_mdr_kept")), "D3 only")
tryit("pressure_history G-O 대리", make_run(qual=q(pressure_history="G-O 대리")), "label needed")
print('--- the other hold')
tryit("2.5 not settled, 3.0 GO", make_run(qual={"hold_2p5": dict(HOLD, handover="N/A", s4_settled="S4_not_settled"), "hold_3p0": dict(GO)}), "3.0 N/A prior_hold_unsettled")
tryit("2.5 wcheck fail, 3.0 GO", make_run(qual={"hold_2p5": dict(HOLD, s4_wcheck="fail"), "hold_3p0": dict(GO)}), "all S4 cells of the bed HOLD")
tryit("2.5 tech hold, 3.0 GO", make_run(qual={"hold_2p5": dict(HOLD, s4_wcheck="wcheck_tech_hold"), "hold_3p0": dict(GO)}), "bed HOLD (bond list differs)")
tryit("2.5 cell missing, 3.0 GO", make_run(qual={"hold_3p0": dict(GO)}), "2.5 unknown")
print('--- radius / force')
lin = lambda a, R: wb.linear80_radius_bins(a)
r = make_run(a_req=("0.005","0.1","0.35","0.07","0.12"), rule=lin)
print('   a_rel_err_max', r.keys['a_rel_err_max'], 'weakest a_req, a_used', r.bonds[0][2:4], r.bonds[1][2:4])
tryit("linear-80 radii (rel err 0.43), GO", r, "area_source_invalid (>2 %)")
r0 = make_run()
bad = r0._replace(bonds=tuple(b._replace(a_used_um=wb.canon(3*float(b.a_used_um))) for b in r0.bonds))
tryit("a_used = 3 x a_req (after binning)", bad, "area_source_invalid")
bad = r0._replace(bonds=tuple(b._replace(a_req_um="0") for b in r0.bonds))
tryit("a_req = 0 in the list", bad, "ac_nonpositive -> S3 HOLD")
bad = r0._replace(bonds=tuple(b._replace(a_req_um="-1") for b in r0.bonds))
tryit("a_req = -1 in the list", bad, "ac_nonpositive -> S3 HOLD")
bad = r0._replace(bonds=tuple(b._replace(a_used_um="-0.1") for b in r0.bonds))
tryit("a_used = -0.1 in the list", bad, "refuse")
bad = r0._replace(bonds=tuple(b._replace(F_rc_nN="-5") for b in r0.bonds))
tryit("F_rc = -5 nN", bad, "refuse")
bad = r0._replace(bonds=tuple(b._replace(F_rc_nN=wb.critical_force_nN(b.a_used_um, "0.56")) for b in r0.bonds))
tryit("F_rc of W 0.56 in a W 0.11 file", bad, "refuse / inconsistent")
bad = r0._replace(bonds=tuple(b._replace(F_rc_nN=wb.canon(float(b.F_rc_nN)/1000)) for b in r0.bonds))
tryit("F_rc written in uN (x1/1000)", bad, "refuse / inconsistent")
bad = r0._replace(keys=dict(r0.keys, a_rel_err_max="0.43"))
tryit("a_rel_err_max = 0.43", bad, "area_source_invalid")
bad = r0._replace(keys=dict(r0.keys, a_bin_rule="linear80"))
tryit("a_bin_rule = linear80", bad, "log_rel2pct only")
bad = r0._replace(keys=dict(r0.keys, a_rel_err_max="nan"))
tryit("a_rel_err_max = nan", bad, "refuse")
print('--- empty')
bad = r0._replace(bonds=(), faces=tuple(f._replace(s3_class="pore_nbr") for f in r0.faces))
tryit("no S3 bond in the run", bad, "N/A (S3 effective bonds = 0)")
bad = r0._replace(bonds=(), faces=())
tryit("no face, no bond", bad, "N/A")
print('--- run keys')
for k, v in (("W_Jm2","0.43"),("W_Jm2","-1"),("W_Jm2","0"),("P_fab_MPa","9999"),("seed","x"),("a_b_rule","fixed_0.25"),("arm","comp_fixed025")):
    bad = r0._replace(keys=dict(r0.keys, **{k: v}))
    tryit(f"{k} = {v}", bad, "outside the registered set")
