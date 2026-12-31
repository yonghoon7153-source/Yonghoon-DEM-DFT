"""One electron, 298.15 K. All numbers other than constants are MODEL EXAMPLES.
No physical species is assigned. No quantum chemistry.
"""
import sys,math,json,itertools
from pathlib import Path
if not __debug__:raise RuntimeError("run without -O")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'snapshot/tools/sib'))
import red_orca as r
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
kt=8.617333262e-5*298.15
nu=1.380649e-23*298.15/6.62607015e-34
def delta(k):
    x=kt*math.log(nu/k)
    assert math.isclose(x,r.delta(k))
    return x
def kbreak(B):return nu*math.exp(-B/kt)
def score(E,L,B,k=1.0):
    d=delta(k)
    u1=E+(2*math.sqrt(L*d)-L if L>d else d)
    u2=E+d-max(B,0.)
    assert math.isclose(u1,r.u_electron(E,L,d))
    return {'U1':u1,'U2':u2,'S':min(u1,u2)}
def calc(u,L,B):
    # u = U - E1; exact MFPT of p --a--> b, b --c--> p, b --k--> o.
    # Detailed balance c/a = exp(u/kT); same prefactor as the card.
    # Use the Marcus expression only on the normal branch for these examples.
    assert abs(u)<L
    a=nu*math.exp(-(L+u)**2/(4*L*kt)); c=nu*math.exp(-(L-u)**2/(4*L*kt))
    assert math.isclose(c/a,math.exp(u/kt),rel_tol=1e-9)
    k=kbreak(B)
    T=1/a+(1+math.exp(u/kt))/k
    # Backward equations for MFPT: Tp=1/a+Tb, Tb=1/(c+k)+c*Tp/(c+k)
    assert math.isclose(T,1/a+1/(c+k)+c*T/(c+k))
    return {'forward_ET_per_s':a,'reverse_ET_per_s':c,'break_per_s':k,
            'sum_times_s':T,'inverse_MFPT_per_s':1/T,'effective_steady_reset_rate':a*k/(a+c+k)}
def crossing(L,B,k):
    if kbreak(B)<=k:return None
    lo,hi=-L+1e-7,L-1e-7
    assert calc(lo,L,B)['inverse_MFPT_per_s']>=k>=calc(hi,L,B)['inverse_MFPT_per_s']
    for i in range(90):
        mid=(lo+hi)/2
        if calc(mid,L,B)['inverse_MFPT_per_s']>k:lo=mid
        else:hi=mid
    return mid
d=delta(1.)
def example(L,B,k):
    h=score(0,L,B,k)
    return {'L_eV':L,'B_eV':B,'target_per_s':k,**h,**calc(h['S'],L,B),'U_minus_E1_at_threshold':crossing(L,B,k)}
cases={'barrier_above_delta':example(2.,.8,1.),'same_barrier_lower_target':example(2.,.8,.01),
       'equal_scores':example(2.,d-score(0,2.,0)['U1'],1.),'well_separated_steps':example(2.,.05,1.)}
assert cases['barrier_above_delta']['U_minus_E1_at_threshold'] is None and cases['same_barrier_lower_target']['U_minus_E1_at_threshold'] is not None
assert abs(cases['equal_scores']['inverse_MFPT_per_s']-.5)<1e-5
# Numerical demonstrations for Q6. Both clusters have equal E1, equal chemical barrier.
def diff(LX,LY,x,y,k=1,E=0):
    return score(E,LX+x,.05,k)['S']-score(0,LY+y,.05,k)['S']
common=[{'lambda_out':x,'DeltaS_X_minus_Y':diff(.20,1.,x,x)} for x in (.5,1.)]
mean=sum(c['DeltaS_X_minus_Y'] for c in common)/2
assert common[0]['DeltaS_X_minus_Y'] < .15 < mean < common[1]['DeltaS_X_minus_Y']
corners=[dict(x=x,y=y,diff=diff(1,1,x,y)) for x,y in itertools.product((.5,1.),repeat=2)]
assert all((c['diff']==0.0 if c['x']==c['y'] else abs(c['diff'])>.15) for c in corners)
# A screened sign remains the same at the two diagonal choices but not at all four corners.
flips=[dict(x=x,y=y,diff=diff(1,1,x,y,E=.16)) for x,y in itertools.product((.5,1.),repeat=2)]
assert min(c['diff'] for c in flips if c['x']==c['y'])>.15 and min(c['diff'] for c in flips)<0
# Stronger counterexample: the actual pair function returns "first" for all tested settings,
# even though only the second hypothetical channel has a 1/s crossing.
# X: E1=0.6 vs an arbitrary zero, B=.80; Y: E1=0, B=.50; equal lambda_in=1.
def fake_table(e1,b):
    # Electron energy is represented in Hartree. Use the same cation scale for both.
    gb=-(e1+r.RULE['Eabs']['Na'])/r.EV
    def rec(e):return dict({q:e for q in ('v','m','v10','v65')},dG=0.)
    return {'p':[rec(0.)],'b':[dict(rec(gb),lam=1./r.EV)],'t:test':[rec(gb+b/r.EV)]}
def whole(e1,b):
    t=fake_table(e1,b)
    p={c:r.potentials(dict(cation='Na',carbonyl=True),t,*c) for c in r.COMBO}
    for (_,lo,k),x in p.items():assert math.isclose(x['U_on'],score(e1,1.+lo,b,k)['S'])
    return p
px,py=whole(.60,.80),whole(.0,.50)
rule=r.pair(px,py)
assert rule['판정']=='앞이 먼저' and min(rule['폭'])>.29
cor=[{'lambda_out':lo,'k':k,'card_diff':px['v',lo,k]['U_on']-py['v',lo,k]['U_on'],
      'X_meets_rate_anywhere':crossing(1+lo,.8,k) is not None,'Y_meets_rate_anywhere':crossing(1+lo,.5,k) is not None}
     for lo,k in itertools.product((.5,1.),(1.,.01))]
assert all(t['Y_meets_rate_anywhere'] and not t['X_meets_rate_anywhere'] for t in cor if t['k']==1.)
D=dict(scope='Toy rates, not predicted or measured chemistry. Voltages relative to E1; one electron. No material ranking.',
       k_BT_eV=kt,nu_per_s=nu,delta_eV={str(k):delta(k) for k in (1.,.01)},
       relative_shift_10fold_eV=kt*math.log(10),relative_shift_2_to_98_eV=kt*math.log(98/2),
       small_lambda={'lambda_eV':.5,'implementation':r.u_electron(0,.5,d),'unclipped_Marcus_root':2*math.sqrt(.5*d)-.5,'difference':(math.sqrt(d)-math.sqrt(.5))**2},
       one_channel_examples=cases,
       all_scenarios_but_impossible=dict(X=[.60,.80],Y=[0.,.50],units='[E1 relative to an arbitrary zero, B in eV], inner=1 both',reported=rule,tests=cor),
       lambda_examples={'fixed_B_eV':.05,'main_k_per_s':1.0,'common_diagonal_inner_0p2_1p0_equal_E1':common,'mean':mean,
       'independent_corners_inner_both_1_equal_E1':corners,'independent_corners_inner_both_1_E1diff_0p16':flips})
(out/'kinetics.json').write_text(json.dumps(D,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding="utf-8",newline='\n')
print(json.dumps(D,ensure_ascii=False,indent=2,allow_nan=False))
