"""Supplement to HA: algorithmic stress cases, NOT observations for any metal."""
from itertools import combinations
from math import log, hypot, exp
import json, pathlib
T=823; kT=8.617333262145e-5*T
out={}
# Same five fixed lines. G is the 2g value as written in the ledger.
def band(d,g2,w=.3,E=.25):
    if d>=w+E:return 1
    if d>=w:return 2
    if d<=-(w+4*E):return 5
    if d<=-(w+g2):return 4
    return 3
for g2 in (.12,.23):
    assert band(-.55,g2)==4 and band(-.1,g2)==band(-.15,g2)==3
    assert band(.56,g2)==1
    assert band(.60-.194,g2)==2 and band(.60,g2)==1
out['toy_q5']={'Zn_ge_weak_stop_pass_undecided':True,'Zn_line_4_is_P_formula_only':band(-.55,.23),
              'Ge_line_2_is_Li_formula_only':band(.4,.23)}
out['different_T_same_statement']={'rows':[band(.6,.12),band(.4,.23)],'common':'Li-formula only'}
out['nontransitive_rank_tie']={'D':[0.,.09,.18],'pairs_nearer_than_0p10':[[i,j] for i,j in combinations([0.,.09,.18],2) if abs(i-j)<.10]}
gaps=[0,.04,.18,.19]
out['blocks']={'terminal_minima_above_best':gaps,'max_minus_min':max(gaps)-min(gaps),'adjacent_pair_diff':gaps[1]-gaps[0],
               'best_pair_within_0p1':True,'whole_range_within_0p1':False}
# Example: even a real basin sampled with probability p may differ in degeneracy from its catchment fraction.
# Temperatures/k factors define coarsening of model-b, not an actual value for a metal.
rows=json.loads((pathlib.Path(__file__).parent/'kam_check.json').read_bytes())['rows']
out['toy_dstar_minus0p60_before']=[band(-.60,g2) for g2 in (.12,.23)]
out['toy_after_only_X_changed']=[band(-.60+r['shift_Dstar_if_only_X_changed'],g2) for r,g2 in zip(rows[1:],(.12,.23))]
assert out['toy_after_only_X_changed']==[4,3] and out['toy_dstar_minus0p60_before']==[4,4]
out['option_b_if_equal_entropy_per_Li']=[]
for r in rows[1:]:
    k=8.617333262145e-5*r['T']
    coeff=-r['C7_S7']/(k*7)
    out['option_b_if_equal_entropy_per_Li'].append({'T':r['T'],'new_coeff':coeff,'change_in_config_if_only_0p56_replaced':-5*k*(coeff-.56)})
# Grows with gap, holding all other allowances constant. Keep full precision and initial minimum.
out['width_if_gap_point_three']={'replacement_proposed':hypot(.30,.12,.10,.10,.10,.05,.05),
                               'separate_RSS_only_illustration':hypot(.30,.20,.12,.10,.10,.10,.05,.05)}
# Counterexample for a return test and ID comparison. 1D demonstration on an 8-site loop, spacing 2.
# Site index 0 is the recut region, internal coordinates measured relative to rigid host markers.
# For the remote ion, distinct predeclared site centres at 6.0 and 6.8 A. No external potential calculated.
old=[.2,2,4,6,8,10,12,14]
big=[.3,2,4,6.8,8,10,12,14]
cut_returned=.2
out['same_local_return_different_remote']={'max_d':max(abs(x-y) for x,y in zip(big,old)),
          'central_returns':cut_returned==old[0],
          'remote_occupancies':[int(x>6.4) for x in (old[3],big[3])]}
assert out['same_local_return_different_remote']['max_d']<1 and out['same_local_return_different_remote']['central_returns']
# If an internal coordinate is displaced by .8 A in a pair of degenerate environments,
# a restricted return of the central subcell says nothing about the untested neighbour.
# Also, cutting strictly by a geometric box can drop a Li that crosses a periodic image.
out['geometric_cut_toy']={'initial':9.95,'final':10.15,'edge':10.0551,'retained_by_geometric_slice':False,'displacement':.20}
# E = .25; projected uncertainties on a shared gauge. Check coefficient identities algebraically.
# Vectors in coordinates (d0, e0, deltaX, high-T h). d=d0+2deltaX+h, eps=e0-deltaX/2+h
out['coupled_coefficients']={'d_plus_4eps':[1,4,0,5],'minus_d_plus_eps':[-1,1,-2.5,0]}
print(json.dumps(out,indent=2,allow_nan=False))
