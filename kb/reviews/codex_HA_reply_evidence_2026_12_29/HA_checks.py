"""HA verification. Standard library. No atomistic calculator or job launcher.
All energies are algebraic toy tests, published plot readings or card assumptions.
Usage: python -IB -X utf8 HA_checks.py [optional path to a git repo with the pinned commit].
"""
import hashlib, json, math, itertools, subprocess, sys
from collections import Counter
from pathlib import Path
from fractions import Fraction as F
root=Path(__file__).resolve().parent
metadata=json.loads((root/'inputs.json').read_bytes())
if len(sys.argv)>1:
    def read(path):
        b=subprocess.check_output(['git','-C',sys.argv[1],'show',metadata['commit']+':'+path])
        assert hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()==metadata['blobs'][path]
        return b.decode('utf8')
    card=json.loads(read(metadata['files'][0]))
    for p in metadata['files'][1:]:
        s=read(p)
        if p.endswith('xyz'):
            assert s.splitlines()[2:]==(root/'host_geometry.xyz').read_text().splitlines()[2:]
    notes={row['slug']:read('litdb/papers/'+row['slug']+'.md').splitlines() for row in metadata['litdb']}
    refs=[q for row in card['근거_논문']['표'] for q in row.get('인용',[])]
    assert len(refs)==30 and all(q['글'] in notes[q['slug']][q['줄']-1] for q in refs)
out={}
assert len(metadata['quoted_line_matches'])==30 and all(r['exact'] for r in metadata['quoted_line_matches'])
assert len(set(r['slug'] for r in metadata['litdb']))==37
s=(root/'host_geometry.xyz').read_text().splitlines()
cell=float(s[1].split('"')[1].split()[0])
atoms=[(w[0],tuple(map(float,w[1:]))) for w in (line.split() for line in s[2:])]
assert len(atoms)==int(s[0])==52
assert Counter(a for a,r in atoms)==dict(Li=24,P=4,S=20,Cl=4)
def dist(x,y):
    return sum(((u-v+cell/2)%cell-cell/2)**2 for u,v in zip(x,y))**0.5
links=[(i,j,dist(x,y)) for i,(a,x) in enumerate(atoms) if a=='P' for j,(b,y) in enumerate(atoms) if b=='S' and dist(x,y)<2.4]
assert sorted(Counter(i for i,j,d in links).values())==[4]*4 and len(set(j for i,j,d in links))==16
out['host_geometry']={'atom_counts':Counter(a for a,r in atoms),'a_A':cell,'V_A3':cell**3,
                      'P_S_pairs_under_2p4A':len(links),'P_S_range_A':[min(d for _,_,d in links),max(d for _,_,d in links)]}
# Counts in order Li, P, S, Cl, M
A=(2,0,1,0,0);B=(3,1,4,0,0);C=(1,0,0,1,0);U=(7,1,6,0,0);H=(6,1,5,1,0);X=(6.5,1,5.5,.5,0)
def combine(*pairs):return tuple(sum(c*v[i] for c,v in pairs) for i in range(5))
def check(*pairs):assert combine(*pairs)==(0,)*5
out['stoichiometry']={}
for q in (2,3,4):
    p=(29-q,3,20,4,1);l=(24-q,4,20,4,1)
    for v in (p,l):
        assert sum(x*y for x,y in zip(v,(1,5,-2,-1,q)))==0
    check((1,l),(4,A),(-1,p),(-1,B))
    check((1,l),(2,U),(-1,p),(-3,B))
    check((1,l),(4,H),(-1,p),(-5,B),(-4,C))
    check((1,p),(1,H),(-1,l),(-5,A),(-1,C))
    check((1,p),(6,H),(-1,l),(-5,U),(-6,C))
    check((1,p),(11,H),(-1,l),(-10,X),(-6,C))
    out['stoichiometry'][q]={'nat_P_Li_by_host_fu':{4*k:[sum(p)+52*(k-1),sum(l)+52*(k-1)] for k in (1,2,8)},
                            'full_reaction_balances':6,'M_over_MplusP_P_Li':[1/4,1/5]}
# LP on (a,b), with c=e-a-b. Enumerate vertices over rationals: A*a+B*b <= C.
def extrema(e,g,lower=None):
    constraints=[(-1,0,0),(0,-1,0),(1,1,e),(-2,-1,-g)]
    if lower is not None:constraints.append((-2,-1,-lower-e)) # a-c >= lower
    vals=[]
    for (p,q,r),(i,j,k) in itertools.combinations(constraints,2):
        det=p*j-q*i
        if not det:continue
        a,b=F(r*j-q*k,det),F(p*k-i*r,det)
        if all(x*a+y*b<=z for x,y,z in constraints):vals.append(4*a-b)
    return (min(vals),max(vals)) if vals else None
W,E=F(30,100),F(25,100)
cnt=0
for G in (60,110,115,140):
    g=F(G,1000)
    for i in range(0,251):
        e=F(i,1000)
        pair=extrema(e,g)
        if e<g/2:assert pair is None;continue
        lo,hi=pair;cnt+=1
        assert (lo,hi)==(max(-e,5*g-6*e),4*e)
        assert lo>=-E and hi<=4*E
        assert hi>=2*g and lo<=2*g
        # Weak inequalities only at the outer, adverse error endpoints
        assert W+E-W+lo>=0 and -W-4*E+W+hi<=0 and W-W+hi>=0 and -W-2*g+W+lo<=0
        assert extrema(g/2,g)==(2*g,2*g)
out['LP']={'feasible_cases':cnt,'total_cases':1004,'conditional_formula_boundaries_passed':True,'ties_possible':True}
out['toy_Cl_poor']={}
for g in [F(6,100),F(115,1000)]:
    e,ex,d=F(20,100),F(285,1000),-F(55,100)
    assert -W-4*E<d<=-W-2*g
    lo,hi=extrema(e,g,2*(ex-e))
    assert lo+d==F(1,10) and -d+11*e-10*ex==-F(1,10)
    out['toy_Cl_poor'][str(float(g))]={'Dstar':float(d),'extra_phase_epsilon':float(ex),'epsilon':float(e),
        'min_P_minus_Li':float(lo+d),'direct_P_to_Li':float(-d+11*e-10*ex)}
# No undoped host is left for one full four-f.u. model at x=.25.
out['reservoir']={'host_per_M_left_at_x_025':1/.25-4,'full_conversion_x_max_with_extra_H':[1/(4+j) for j in [4,1,6,11]]}
# Thermodynamic closure and gauge covariance. Let X = G7-Gbeta-2GA on a static+vibrational basis.
Q=lambda p,l,b,a,u,k,h,f: (p-l+b-4*a+h+f)+2*(k-(u-b-2*a))
assert Q(2,1,3,4,5,6,7,8)==Q(2,1,3,99,5,6,7,8)
for dx in [-.2,.12,.34]:
    d0,e0=.06,.15
    assert abs((d0+2*dx)+4*(e0-dx/2)-(d0+4*e0))<1.e-12
out['gauge']={'Dstar_coefficients_P_Li_beta_Li2S_U_XKam_h_cfg':[1,-1,3,0,-2,2,1,1],
              'Dstar_plus_4eps_invariant_under_deltaX':True,'823_card_literals_g':-(.07-.28+.07),
              '823_card_g_doubled':.11*2,'823_ledger_G':.23}
# Explicit thought experiments / card arithmetic, not any model predictions
shares=[.20,.12,.10,.10,.10,.05,.05]
out['uncertainty']={'rss':math.hypot(*shares),'aligned_sum':sum(shares),'card_max_offset_Zn_3plus_Ge':[.21,.22,.23],
 'host_rehearsal_effect_on_epsilon_if_same_method':.68/4,'effect_on_4eps':.68,
 'upper_eps_all_extremes_from_card_if_independent':-.25+.13+.24+.09-.04+.06,
 'x_over_4_fu':.25,'event_gap_if_ABC':[0.,.09,.18]}
# E is an assumption, not a worst-case bound. D*=.56, W=.30, E=.25, d=.27, true epsilon=.30.
assert .56>.30+.25 and abs(.27-.56)<.30 and .27-.30<0
out['toy_E']={'dstar':.56,'assumed_E':.25,'possible_d':.27,'possible_epsilon':.30,'min_delta':.27-.30}
out['pressure']={'common_B_shift':0.,'opposite_B_shift_magnitude_eV':2**2*cell**3/(2*160.2176634)*(1/21.7-1/32.5)}
# Different local energy basins can return to the same state under small-cell re-relaxation.
# Equal search budgets do not detect a missed family. Conditional probability if success/block = 0.1.
kb=8.617333262145e-5
out['toy_search']={'p_miss_all_if_iid_p_hit_01':[.9**n for n in [2,4]],'moves_per_block':6*60*4,
  'min_moves_for_2blocks_7metals_both_sites_2references_4swaps_both_sites':2*6*60*4*(2*7+2+4*2),
  'F_degeneracy_factor_24_eV_at_823K':kb*823*math.log(24)}
def mode(f,T):
    x=4.135667696e-3*f/(kb*T)
    return kb*T*(x/2+math.log(-math.expm1(-x)))
out['mode_sensitivity']={T:{'two_modes_05_to_1_eV':2*(mode(1,T)-mode(.5,T)),
 'one_mode_05_to_01_eV':mode(.1,T)-mode(.5,T)} for T in [723,823]}
assert out['mode_sensitivity'][823]['one_mode_05_to_01_eV']<-.1
# Counterexample for E. Two unrelated atoms in a local bistability share anchor atoms.
# Single scalar displacement x is an internal coordinate, distance measured after drift removal.
# Large minimum .6 A. The cut-out, when re-optimised as a small cell, returns to x=0.
# A remote atom outside the centre subcell can independently shift .8 A and cross a site boundary.
out['toy_return']={'small_min_A':0,'large_local_min_A':.6,'reoptimised_cut_min_A':0,
 'large_outside_shift_A':.8,'returned_energy_difference':0,'passes_E':True,'outside_checked_by_return':False}
out['controls']={'Zn_Dstar':-.10,'Ge_Dstar':-.15,'both_undecided_but_pass_10':True}
out['scope']='Geometry, balanced stoichiometry, bounded LP and synthetic algebra only. No new materials energies.'
print(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False))
