"""Independent exact order count. Pure standard library. No real scores.
A single, uniformly random strict order is the only null here. This is not
the probability for the full operational pipeline or for a wrong model.
Run with no argument to use the transcribed GX panel. Optionally provide a
path containing db/properties to verify the card and design counts too.
"""
from fractions import Fraction
from itertools import combinations, permutations
from math import prod, factorial
from pathlib import Path
import json,sys
G=('Ag1','Mg2','Si4','Al3','Ca2')
B=('Y3','La3','Nd3','Sb5','Ta5')
Z={'Ag1':47,'Mg2':12,'Si4':14,'Al3':13,'Ca2':20,'Y3':39,'La3':57,
   'Nd3':60,'Sb5':51,'Ta5':73,'Ga3':31,'Zn2':30,'In3':49}
Q={i:int(i[-1]) for i in Z}
def solve(g,b):
    n=len(g)+len(b)
    pairs=[(x,y) for x in g for y in b]
    u_max=len(pairs)//8
    same=[(x,y) for x,y in pairs if Q[x]==Q[y]]
    heavy=[(x,y) for x,y in pairs if Z[x]>Z[y]]
    poset={y:[x for x,j in same+heavy if j==y] for y in b}
    # For each placement of positives, the inversion count is already fixed.
    # Place negative identities with the tightest lower rank bounds first.
    # Their allowed slot sets are nested, hence the product is exact.
    count=0
    count_u=0
    for spots in combinations(range(n),len(g)):
        inv=sum(spots)-len(g)*(len(g)-1)//2
        if inv>u_max:continue
        count_u+=factorial(len(g))*factorial(len(b))
        for labels in permutations(g):
            # number of negative slots earlier than each positive
            lower={k:j-i for i,(j,k) in enumerate(zip(spots,labels))}
            forbidden=sorted((max([lower[x] for x in poset[y]]+[0]) for y in b),reverse=True)
            count+=prod(max(0,len(b)-taken-lo) for taken,lo in enumerate(forbidden))
    prob=Fraction(count,factorial(n))
    def ruler(f):
        i=sum(2*(f(x)>f(y))+(f(x)==f(y)) for x,y in pairs)
        v=all(f(x)<f(y) for x,y in same+heavy)
        return [i/2,i<=2*u_max and v]
    # multiply site-charge+Z score by 20 to avoid binary rounding
    qz=ruler(lambda i:Q[i]*Z[i])
    sitez=ruler(lambda i:30*min(abs(1-Q[i]),abs(5-Q[i]))+Z[i])
    site_float=ruler(lambda i:1.5*min(abs(1-Q[i]),abs(5-Q[i]))+.05*Z[i])
    judgments=len(g)+len(b)+sum(Q[i] in (3,4) for i in g+b)
    return {'good':len(g),'poor':len(b),'pairs':len(pairs),'U_cap':u_max,'same_q':len(same),'Z_opposed':len(heavy),
            'n_pass':count,'n_orders':factorial(n),'p_U':str(Fraction(count_u,factorial(n))),
            'p_joint':str(prob),'p_float':round(float(prob),8),
            'open':len(g)>=3 and len(b)>=4 and len(same)>=3 and prob<=Fraction(1,20),
            'qZ_U_pass':qz,'siteZ_U_pass':sitez,'siteZ_float_U_pass':site_float,'controls':judgments,
            'G1_sampled':sum({3:2,4:1}.get(Q[i],0) for i in g+b)}
def remove(xs,*items):return tuple(i for i in xs if i not in items)
gn=remove(G,'Ca2')
bn=B+('Ga3',)
sets={
    'R2':(G,B),
    'Ga_as_0.10':(G,bn),
    'Ca_undecided':(gn,B),
    'host_priority_as_prompted':(remove(G,'Si4')+('Zn2','Ga3'),B),
    'M_in_secondary_as_prompted':(G,('Y3','Sb5')),
    'without_three_weak':(remove(G,'Mg2'),remove(B,'Nd3','Sb5')),
    'Ca_undecided_Ga_as_0.10':(gn,bn),
    'Ca_undecided_Ga_as_0.10_Zn_poor':(gn,bn+('Zn2',)),
    'Ca_undecided_Ga_as_0.10_Si_undecided':(remove(gn,'Si4'),bn),
    'Ca_undecided_Ga_as_0.10_Al_undecided':(remove(gn,'Al3'),bn),
    'Ca_undecided_Ga_as_0.10_Nd_undecided':(gn,remove(bn,'Nd3')),
    'R2_Al_undecided':(remove(G,'Al3'),B),
    'R2_Nd_undecided':(G,remove(B,'Nd3')),
    'R2_Si_undecided':(remove(G,'Si4'),B),
    'R2_Zn_poor':(G,B+('Zn2',)),
    'R2_Ga_as_0.10_Al_undecided_Zn_poor':(remove(G,'Al3'),bn+('Zn2',)),
    'R2_Ca_poor':(gn,B+('Ca2',)),
    'R2_Ca_poor_Ga_as_0.10':(gn,bn+('Ca2',)),
    'Ca_undecided_Ga_as_0.10_no_weak':(remove(gn,'Mg2'),remove(bn,'Nd3','Sb5')),
}
out={name:solve(*panel) for name,panel in sets.items()}
assert out['R2']['p_joint']=='49/2400'
if len(sys.argv)>1:
    db=Path(sys.argv[1])/'db'/'properties'
    m=json.loads((db/'space_htcs_estimand_2026_12_22.json').read_text(encoding='utf8'))['machine (도구가 읽는 칸)']
    d={x['id']:x for x in json.loads((db/'space_htcs_designs.json').read_text(encoding='utf8'))['designs']}
    for t,ids in [('녹음',G),('거의 안 녹음',B),('미정',('Ga3','Zn2','In3'))]:
        assert tuple(k['id'] for k in m['controls'] if k['class']==t)==ids
    for k,x in Z.items():assert d[k]['q']==Q[k]
    assert [m['thresholds']['G4_'+k] for k in ('min_good','min_poor','min_same_q','p_max','pairs_per_inversion')]==[3,4,3,.05,8]
    assert Fraction(*m['G4']['p_joint'])==Fraction(out['R2']['p_joint'])
    assert Fraction(*m['G4']['p_pairs_only'])==Fraction(out['R2']['p_U'])
    assert list(m['G4']['simple_rulers'].values())==[out['R2'][k] for k in ('qZ_U_pass','siteZ_float_U_pass')]
    for name,(g,b) in sets.items():
        assert out[name]['controls']==sum(len(d[k]['cells']) for k in g+b)
print("Sensitivity scenarios only; labels are transcribed/counterfactual, not recommendations.")
print("One uniform strict order; qZ and siteZ columns are U followed by pass. Controls and G1 counts assume complete sites.")
keys=list(out['R2'])
print('\t'.join(['scenario']+keys))
for k,res in out.items():
    print('\t'.join([k]+[str(res[j]) for j in keys]))
print("Al vs Ta siteZ in floats",1.5*2+.05*13,.05*73,"; exact integer rescaling",30*2+13,73)
print("Under the qZ scores shuffled within q, all mandatory same-q comparisons use Al.")
print("If Al is lowest within q=3, then all other q=3 slots are above all positives and U=0. Otherwise a strict same-q comparison fails.")
for name in ('R2','Ca_undecided','Ca_undecided_Ga_as_0.10'):
    g,b=sets[name]
    sameq=[k for k in g+b if Q[k]==3]
    assert [k for k in g if Q[k]==3]==['Al3']
    assert all(Q[k]==3 for k in sameq) and max(Q[i]*Z[i] for i in g if Q[i]!=3)<min(Q[j]*Z[j] for j in b)
    assert max(Q[i]*Z[i] for i in sameq)<min(Q[j]*Z[j] for j in b if Q[j]!=3)
    assert max(Q[i]*Z[i] for i in g)<sorted(Q[i]*Z[i] for i in sameq)[1]
    assert max(Z[i] for i in g if i!='Ag1')<min(Z[j] for j in b)
    print(name, "conditional on qZ score sets within q, independent within-q exchanges:", Fraction(1,len(sameq)))
