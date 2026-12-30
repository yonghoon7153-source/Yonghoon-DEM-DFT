"""Observe each B step of the tiny column without changing forces, timing or output.
Measure the same interval in the two branches. DEVELOPMENT_DATA_ONLY / physics_result=false.
"""
from unittest.mock import patch
from cuts import E, S, BED, run, PLAIN, replace, Path, tempfile, np, arrays

def check(d):
    plain=replace(PLAIN,a_steps=18500)
    high=replace(plain,b_shear=.1)
    common=dict(hold_steps=1850,max_load_steps=15000)
    direct={}
    for name,side in (('plain',plain),('high',high)):
        direct[name]=run(d,name,side=side,**common)
        assert direct[name]['status']=='OK'
    init=d/'plain.part1.state_end_load_B.npz'
    points=BED.body.size
    with np.load(init,allow_pickle=False) as f:
        old=f['x'][:points].astype(float)
        zref=old[:,2]-np.mean(old[:,2])
        first=int(f['host'][1])
        initial_rate=zref@f['v'][:points,0]/(zref@zref)
    results={}
    method=S.ShearEngine.substep
    for name,side in (('high',high),('plain',plain)):
        log=[]
        last=old[:,0].copy()
        net=np.zeros_like(last)
        def observe(engine,v):
            # The sequence of substeps is identical to the unobserved run, checked below.
            before=engine.f_lid[None]
            method(engine,v)
            assert engine.stage=='B'
            dt=engine.dt
            load=(engine.f_lid[None]-before)/(dt*engine.ly)*1.e3
            r=engine.x.to_numpy()[:points].astype(float)
            vx=engine.v.to_numpy()[:points,0].astype(float)
            dx=r[:,0]-last
            dx-=np.rint(dx)
            assert abs(dx).max()<.1
            net[:]+=dx
            last[:]=r[:,0]
            z=r[:,2]-np.mean(r[:,2])
            g=(z@vx)/(z@z)
            shift=(zref@net)/(zref@zref)
            increment=engine.side_v[0]*dt/(engine.z_lid-engine.bed.z_floor-6*engine.dx)
            log.append([load,g,shift,increment,dt])
        label=name+'_observed'
        with patch.object(S.ShearEngine,'substep',observe):
            part=run(d,label,side=side,resume=init,allow_change=('arm 4' if name=='high' else None),**common)
        rows=E.read_frames(d/(label+'.json'))
        assert rows==E.read_frames(d/(name+'.json'))
        assert arrays(d/part['go_on_from'])==arrays(d/direct[name]['go_on_from'])
        a=np.array(log)
        t=rows[-1]['steps']-first
        assert t==len(a)==2290
        assert sum(r['unsolved'] for r in rows)==0
        rates=np.r_[initial_rate,a[:,1]]
        shear=np.cumsum((rates[1:]+rates[:-1])*a[:,4]/2)
        lid=np.cumsum(a[:,3])
        rr=[r for r in rows if r['steps']>first]
        ends=np.array([r['steps']-first for r in rr])
        starts=np.r_[0,ends[:-1]]
        assert np.allclose(lid[ends-1],[r['lid_shear'][0] for r in rr],rtol=0.,atol=1.e-12)
        assert np.allclose([a[b:e,0].mean() for b,e in zip(starts,ends)],
                           [r['p_lid_gpa']*1.e3 for r in rr],rtol=0.,atol=1.e-10)
        print(name,'exact direct vs branch+observer: all frames, 11 arrays; B steps',t,'end',first+t,
              'per-step vs recorded p_lid and lid_shear OK')
        if name=='high':
            active=int(sum(a[:,3]>0))
            assert active and (a[:active,3]>0).all() and (a[active:,3]==0).all()
            denom=lid[-1]
            print('active steps',active,'lid shear',denom,'schedule',part['parts'][-1]['schedule']['stages'][-1]['shear'])
            nearest=next(i for i,e in enumerate(ends) if e>=active)
            for length in (active,int(ends[nearest]),len(a)):
                approx=next((r['bed_shear'][0]-rows[-len(rr)-1]['bed_shear'][0] for r,e in zip(rr,ends) if e==length),None)
                print('B prefix',length,'strain/lid: step-trapezoid %.8f end-position %.8f frame-trapezoid'%(
                    shear[length-1]/denom,a[length-1,2]/denom),None if approx is None else round(approx/denom,8))
        means=[]
        for title,b,e in [('matched',0,active),('hold',0,t),('tail10',t-t//10,t)]:
            mean=a[b:e,0].mean()
            means.append(mean)
            print(title,'lid MPa %.5f'%mean,'start',b+1,'stop',e)
        results[name]=np.array(means)
    print('high minus plain (matched, full, tail) MPa',np.round(results['high']-results['plain'],5).tolist())

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:check(Path(d))
