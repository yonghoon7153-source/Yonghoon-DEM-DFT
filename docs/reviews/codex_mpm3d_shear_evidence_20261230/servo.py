"""Same load-B state. Change only the controller gain in the shear branch as an explicit sensitivity test.
Use final grain coordinates as an independent observer of retained shear.
DEVELOPMENT_DATA_ONLY / physics_result=false. Tiny 3 x 3 x 8 column, plates 3, one CPU thread.
"""
from cuts import E,S,BED,run,PLAIN,replace,Path,tempfile,np
from sample import stages

def paired(d):
    plain=replace(PLAIN,a_steps=18500)
    kw=dict(hold_steps=1850,max_load_steps=15000)
    run(d,'base',side=plain,**kw)
    init=d/'base.part1.state_end_load_B.npz'
    full=S.with_plates(BED,3,1.)
    keep=full.body==0
    with np.load(init) as f:
        x0=f['x'][keep].copy()
        start_step=int(f['host'][1])
    z=x0[:,2]-x0[:,2].mean()
    print("common B start",start_step,"points",len(x0),"initial span in cells",(x0[:,2].max()-x0[:,2].min())/full.dx)
    for i,k in enumerate((10.,2.,.5)):
        name="test"+str(i)
        rec=run(d,name,side=replace(plain,b_shear=.1),resume=init,allow_change="B shear plus stated sensitivity",servo_kp=k,**kw)
        rows=E.read_frames(d/(name+'.json'))
        first=next(j for j,r in enumerate(rows) if r['steps']>start_step)
        stop=rows[-1]
        with np.load(d/rec["go_on_from"]) as f:
            dx=f['x'][keep,0]-x0[:,0]
        assert np.max(abs(dx-np.rint(dx)))<.45
        dx-=np.rint(dx)
        slope=(z@dx)/(z@z)
        lid=stop['lid_shear'][0]-rows[first-1]['lid_shear'][0]
        g=stop['bed_shear'][0]-rows[first-1]['bed_shear'][0]
        band=[r for r in rows[first:] if r['lid_shear'][0]>rows[first-1]['lid_shear'][0]]
        print("kp",k,"settings",sorted(rec['parts'][-1]['changed']),"post-B bed/lid",g/lid,
              "by x displacement/lid",slope/lid,"delta",abs(slope-g)/lid,"min-max dx in periods",dx.min(),dx.max(),
              "zero lid frames",sum(r['p_lid_gpa']==0 for r in band),"of",len(band))
        stages(rows)
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:paired(Path(d))
