"""Small column only (one SE body, 3x3x8 cells and two plates). No packing or GPU.
Run the requested lid strains, reducing the hold counts for the smaller height.
DEVELOPMENT_DATA_ONLY / physics_result=false.
"""
from cuts import E,S,BED,run,PLAIN,replace,Path,tempfile,np
def stages(rows):
    old=0
    intervals=[]
    ga=gb=0.
    for r in rows:
        assert r['stage'] in 'AB'
        lid,bed=r['lid_shear'][0],r['bed_shear'][0]
        if r['phase']=='hold':
            intervals.append((r['stage'],r['steps']-old,lid-ga,bed-gb,r['p_lid_gpa']*1.e3,r['p_floor_gpa']*1.e3,
                              r['p_inside_gpa']*1.e3,r['unsolved'],r['at_limit_lid']))
        old,ga,gb=r['steps'],lid,bed
    for k in 'AB':
        a=np.array([x[1:] for x in intervals if x[0]==k],dtype=float)
        n=100. if k=='A' else 300.
        def show(title,v):
            d=v[:,0]
            x,y=v[:,1:3].sum(0)
            p=np.average(v[:,3:6],axis=0,weights=d)
            outside=d[np.abs(v[:,3]-n)>.20*n].sum()/d.sum()
            print(k,title,"n",int(d.sum()),"lid bed ratio",round(x,9),round(y,9),round(y/x,6) if x else None,
                  "wall base inside MPa",p.round(4).tolist(),"wall range",np.round([v[:,3].min(),v[:,3].max()],3).tolist(),
                  "fraction beyond 20pct",round(outside,5),"at limit mean",round(np.average(v[:,7],weights=d),5),
                  "unsolved",int(sum(v[:,6])))
        show('hold',a)
        if any(a[:,1]>0):
            show('frames_with_side_motion',a[a[:,1]>0])
def compare(d):
    plain=replace(PLAIN,a_steps=18500)
    for tag,program,stage,why in [('rough',plain,None,None),('low',replace(plain,a_shear=1.),'A',"arm 2"),
                                  ('high',replace(plain,b_shear=.1),'B',"arm 4")]:
        init=(d/('rough.part1.state_end_load_'+stage+'.npz')) if stage else None
        r=run(d,tag,side=program,hold_steps=1850,resume=init,allow_change=why,max_load_steps=15000)
        print("column",tag,"status",r["status"],"stage load/hold steps",[(u["load_steps"],u["steps"]) for u in r["parts"][-1]["schedule"]["stages"]])
        stages(E.read_frames(d/(tag+'.json')))
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:compare(Path(d))
