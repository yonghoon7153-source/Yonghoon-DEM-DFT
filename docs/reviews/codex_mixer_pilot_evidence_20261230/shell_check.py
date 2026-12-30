"""MIXPILOT-1230: regenerate input TEXT only. No solver or job. DEVELOPMENT_DATA_ONLY.
Temporary geometry placeholders are empty because the generator only copies them.
No file leaves the private input location except derived aggregate checks.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from math import pi, sqrt
import re, sys, subprocess, json, numpy as np
from scipy.optimize import brentq
from scene_check import source, frames, RDIR, CG, table, RUN
sys.path.insert(0,str(RDIR))
import gen

def parse(text):
    pairs=text.split('fix mC all',1)[1].split('fix m9 all',1)[0].split('&',1)[1]
    matrix=np.fromstring(pairs.replace('&',' ').replace('\n',' '),sep=' ').reshape(4,4)
    grain=np.array([[float(q) for q in match] for match in re.findall(
        r'fix pt[123] .*? density constant ([0-9.e+-]+) radius constant ([0-9.e+-]+)',text)])
    assert grain.shape==(3,2)
    return grain[:,1]/CG,grain[:,0]/1000,matrix

def forces(deck,gamma,bo):
    # Solve scalar adhesion-repulsion balance in each pair rather than inverting the generator.
    rad,den,A=parse(deck)
    radii=np.r_[rad*CG,np.inf]
    E=np.array([1.037e9,1.037e9,2.e8,1.48e9])
    nu=np.array([.25,.25,.30,.30])
    g=np.array([gamma,gamma,1.,.00256])
    mg=(4*pi/3)*radii[2]**3*den[2]*1000*9.81
    err=[]; f=[]
    for i in range(3):
        for j in range(i,4):
            assert A[i,j]==A[j,i]>0
            R=1./(1./radii[i]+1./radii[j])
            H=1./((1-nu[i]**2)/E[i]+(1-nu[j]**2)/E[j])
            inv=2*pi*R*A[i,j]
            root=brentq(lambda u:(4./3)*H*sqrt(R)*u-inv,0.,1.,xtol=1.e-24)
            F=inv*root**2
            Ftar=bo*mg*sqrt(g[i]*g[j])*(2*R/radii[2])
            err.append((i,j,F/Ftar-1))
            f.append((i,j,F/mg))
    worst=max(err,key=lambda v:abs(v[2]))
    print('pairs checked',len(err),'max |F/Ftarget-1|',format(abs(worst[2]),'.9g'),'pair',worst[:2],
        'AM-P/SE AM-S/SE SE/SE F0 per SE weight',*[round(v,6) for i,j,v in f if j==2])
    return f,worst[2]

def weights(r,den,n):
    return np.array(n)*den*r**3

def main(z):
    m=gen.load('.')
    d=json.loads((RDIR/'result_partial.json').read_bytes())
    nums={}
    for size in range(1,5):
        p,_,t=gen.make(m,float(size),'C')
        n=[p['n'][k] for k in ['AM_P','AM_S','SE']]
        nums[size]=n
        area=100*(d['size']['onU'][size-1]/100)*n[2]*size**2
        # Solve the published proxy for the implied AM composition (not the nominal count).
        fac=d['size']['U'][size-1]/d['size']['onU'][size-1]
        np_imp=(n[2]*size**2/(4*fac)-(n[0]+n[1])*16)/65
        assert abs(np_imp-round(np_imp))<1.e-6
        n_from=[round(np_imp),sum(n[:2])-round(np_imp),n[-1]]
        print('physical d',size,'plan counts',n,'counts implied by area using plan SE and total AM',n_from,
              'area per on-fraction %.9f'%fac,'SE vol percent implied %.6f'%(
                  100*n[-1]*size**3/np.dot(n_from,[9**3,4**3,size**3])))
        if size==1:
            ref,unused=forces(t,1.,21.244)
    p,_,deck=gen.make(m,2.,'C',bo1=21.244*4,fr=.0827)
    pU,_,du=gen.make(m,2.,'U',bo1=21.244*4,fr=.0827)
    print('small uncoated and energy-only coating')
    forces(du,.1,21.244)
    small,_=forces(deck,1.,21.244)
    assert all((i,j)==(k,l) for (i,j,_),(k,l,_) in zip(ref,small))
    print('2 vs 1 nominal force ratio: PP, PS, PE, P-wall, SS, SE, S-wall, EE, E-wall')
    print(*['%.6f'%(8*b/a) for (_,_,a),(_,_,b) in zip(ref,small)])
    # Each AM family holds 56 or 24 mass units, total SE is 18, with no additives.
    r=np.array([4.5,2.0])
    target=np.array([56.,24.])/4.85
    vol=18./1.64
    n=np.array(nums[2])
    assert tuple(n)==(143,699,12395)
    with TemporaryDirectory() as td:
        root=Path(td)
        base=root/'M83_C'
        base.mkdir()
        (base/'in.mixer').write_text(deck,encoding='utf8')
        for mesh in ['Drum.stl','Front.stl','Back.stl']:
            (base/mesh).touch()
        run=subprocess.run([sys.executable,'-B',str(RDIR/'coat.py'),str(root)],capture_output=True)
        assert run.returncode==0
        for key in ('U','C','X25','X50'):
            x={'U':0.,'C':0.,'X25':.25,'X50':.50}[key]
            text=du if key=='U' else (deck if key=='C' else (root/(key+'_C')/'in.mixer').read_text())
            rt,rho,A=parse(text)
            exp=brentq(lambda a: np.sum(target*((1+a/r)**3-1))-x*vol,0.,4.)
            den=1.64+(4.85-1.64)*(r/(r+exp))**3
            pmass=n[:2]*den*(r+exp)**3
            nfree=int(round(n[2]*(1-x)))
            if x:
                print('shell fraction',x)
                assert 'variable ntg equal '+chr(36)+'{nin}+'+str(nfree) in text
                assert 'particles_in_region '+chr(36)+'{ntg}' in text
                assert 'count(all,ins_hi)' in text
                w=float(re.search(r'pt1 ([.0-9]+) pt2 ',text).group(1))
                assert abs(w-pmass[0]/sum(pmass))<.51e-6
                print('thickness theory/rounded (um)',round(exp,8),np.round(rt[:2]-r,8),
                      'density theory/rounded',np.round(den,6),rho[:2],'first mass share',w)
                assert max(abs(rt[:2]-r-exp))<.000331
                assert max(abs(rho[:2]-den))<.000051
                assert abs(forces(text,1.,21.244)[1])<.002
            for frame in frames(z,key):
                typ,r0,_=frame
                obs=np.bincount(typ)[1:]
                assert np.array_equal(obs,[*n[:2],nfree])
                assert np.max(abs(rt[typ-1]-r0/CG))<1e-10
            v=n[:2]@(rt[:2]**3-r**3)
            m_core=n[:2]@(4.85*r**3)
            mcoated=weights(rt[:2],rho[:2],n[:2]).sum()
            print(key,'10/10 radius/count checks, nominal shell %, geometric shell %',x*100,
                  '%.6f'%(100*v/(v+nfree)),
                  'SE change vs U (geometry, mass, percent) %.6f %.6f'%(
                  100*((v+nfree)/n[2]-1),100*((mcoated-m_core+nfree*1.64)/(n[2]*1.64)-1)))
            print(key,'equal-mass whole-SE cl and on using actual radii (%)',
                  '%.4f'%(100*nfree/(v+nfree)*np.mean(table(z,key)['cl'])),
                  '%.4f'%(100*(v+nfree*np.mean(table(z,key)['on']))/(v+nfree)))
    print('No run executed. Mass checks use generated density; scenes have no density field.')
if __name__=='__main__':
    with source(sys.argv[1]) as z:
        main(z)
