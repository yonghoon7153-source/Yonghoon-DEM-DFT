"""A resolved one-step control and a one-quarter-step request at an actual contact.
Compare the final stage transition with and without the documented branch at load end.
DEVELOPMENT_DATA_ONLY / physics_result=false.
"""
from cuts import E,S,PLAIN,run,replace,Path,tempfile,np,arrays
def contact(d):
    width=.375
    b=E.bed_from_bodies([E.Box((0.,0.,0.),(width,width,1.))],materials=(E.material_se(sigma_y_gpa=.426),),
            friction=[[.5]],box_um=(width,width,1.6),cells_per_um=8,lid_um=1.08)
    b.info.update(cells_per_d_se=8,d_se_um=1.)
    plain=replace(PLAIN,a_steps=900)
    kwargs=dict(hold_steps=540,servo_kp=1.,platen_mach=.0015,slow_at=.2,max_load_steps=15000,bed=b)
    base=run(d,'plain',side=plain,**kwargs)
    for st in ('A','B'):
        init=d/('plain.part1.state_end_load_'+st+'.npz')
        with np.load(init) as f:
            h=f['host'][0]-b.z_floor-6*b.dx
            print("begin",st,"H cells",h/b.dx,"step",f['host'][1])
        p=base["parts"][-1]
        unit=p['settings']['dt']*p['v_wall']*plain.speed/h
        for i,fraction in enumerate([.25,1.25]):
            side=replace(plain,**{st.lower()+'_shear':unit*fraction})
            q=st+str(i)
            a=run(d,'fresh'+q,side=side,**kwargs)
            r=run(d,'branch'+q,side=side,resume=init,allow_change='only future shear',**kwargs)
            ra=E.read_frames(d/('fresh'+q+'.json'))
            rr=E.read_frames(d/('branch'+q+'.json'))
            first=next(i for i,t in enumerate(ra) if t['stage']==st and t['phase']=='hold')
            def obs(fr):
                return [fr['lid_shear'][0],fr['bed_shear'][0],fr['w_side'],fr['p_lid_gpa']]
            print("fraction",fraction,"ask",fraction*unit,"first frame (lid shear,bed shear,Wside,p_lid)",obs(ra[first]),obs(rr[first]))
            assert ra[:first]==rr[:first]
            with np.load(d/a['go_on_from']) as x,np.load(d/r['go_on_from']) as y:
                print("  final max abs diff",{k:float(np.max(abs(x[k]-y[k]))) for k in ('x','v','F','C')},
                      "final bed",ra[-1]['bed_shear'][0],rr[-1]['bed_shear'][0],
                      "unsolved",sum(k['unsolved'] for k in ra),sum(k['unsolved'] for k in rr))
            if fraction>1:
                assert ra==rr and arrays(d/a['go_on_from'])==arrays(d/r['go_on_from'])
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:contact(Path(d))
