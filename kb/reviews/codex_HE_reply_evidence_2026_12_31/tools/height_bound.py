"""One-sided sufficient bounds for the wording of section 3d. No structures are computed."""
from he_common import *
from dual import Chem,atoms
def main(outdir):
    t=Path(outdir)
    d=read(t/'dual.json')['threshold_eV_per_O_conditional_on_noO_height_eV_per_atom']
    c=Chem();summ={}
    for s in NEW:
        x,m,*_=case(s)
        n=atoms(x);k=OX[s]['k']
        assert n==atoms(m)
        u={l:d[l][s]['0.0']*k/n for l in SIDES}
        sanity={}
        for l in SIDES:
            b=CLOSED[l];z0=c.rx(m,b)
            lo,hi=u[l]*.99,u[l]*1.01
            a=c.rx(x,b,height=lo)-z0;z=c.rx(x,b,height=hi)-z0
            assert a>0 and z<0
            for higher in [.025,.05,.1,.2]:
                assert c.rx(x,b,height=lo)-c.rx(m,b,height=higher)>=a-1.e-8
            sanity[l]={'below_gives_positive':a>0,'above_gives_negative_if_noO_is_on_hull':z<0}
        summ[s]={'n_atoms':n,'k':k,'test':sanity,'sufficient_if_X_height_less_than_meV_per_electrolyte_atom':{l:round(v*1000,6) for l,v in u.items()}}
    out={'math':'g_X(h_X)-g_M(h_M) >= g_X(h_X)-g_M(0), assuming h_M >= 0, fixed electrode and fixed candidate phases. Sufficient for this model only. Do not treat as a threshold on h_X - h_M.','Al2O3':summ['Al2O3'],'n_pairs_checked':len(summ)}
    print(out);save(out,t/'height_bound.json')
if __name__=='__main__':main(sys.argv[1])
