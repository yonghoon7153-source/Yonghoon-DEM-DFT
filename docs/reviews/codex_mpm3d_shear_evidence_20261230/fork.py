"""Same requested shear, two documented ways of starting. A one-frame boundary probe.
DEVELOPMENT_DATA_ONLY / physics_result=false. Tiny column from cuts.py, not a registered packing.
"""
from cuts import E, S, run, PLAIN, replace, arrays, np, Path, tempfile

def summaries(rows):
    ret=[]
    for st in 'AB':
        n=0
        w=0.
        ds=0.
        old=0
        prev=0.
        for r in rows:
            now=r['steps']
            if r.get("stage")==st and r.get("phase")=="hold":
                w+=r["p_inside_gpa"]*(now-old)
                n+=now-old
                ds+=r["lid_shear"][0]-prev
            prev=r["lid_shear"][0]
            old=now
        ret.append((n,1000*w/n if n else None,ds))
    return ret

def compare(d):
    ref=run(d,"moving")
    fired=next(r["steps"] for r in ref["frames"] if r["stage"]=="A" and r["phase"]=="hold")
    for c in [fired-1,fired,fired+1]:
        a="stop"+str(c)
        cut=run(d,a,cut=c)
        final=run(d,a,resume=d/cut["go_on_from"])
        series=E.read_frames(d/(a+".json"))
        print("position",c,"A/B (steps, weighted sample MPa, shear of named frames)",summaries(series),
              "final arrays equal",arrays(d/ref['go_on_from'])==arrays(d/final['go_on_from']))
        i=next(i for i,r in enumerate(series) if r['steps']==fired)
        r=series[i]
        print("step",fired,"stage",r.get("stage"),"vx",r["side_v"][0],"delta_lid_shear",r["lid_shear"][0]-series[i-1]["lid_shear"][0])
    s=run(d,"still",side=PLAIN)
    for st in ['A','B']:
        base=d/("still.part1.state_end_load_"+st+".npz")
        with np.load(base) as x:
            h=x['host'][0]-(4+2*3)/3.
        step=s['parts'][0]['v_wall']*PLAIN.speed*s['parts'][0]['settings']['dt']/h
        for i,frac in enumerate([.25,1.25]):
            ask=replace(PLAIN,**{st.lower()+'_shear':step*frac})
            fresh=run(d,'f'+st+str(i),side=ask)
            fork=run(d,'r'+st+str(i),side=ask,resume=base,allow_change="designated branch")
            def tell(a):
                return a['parts'][-1]['schedule']['stages'][int(st=='B')]['shear']
            ar,br=arrays(d/fresh['go_on_from']),arrays(d/fork['go_on_from'])
            with np.load(d/fresh['go_on_from']) as a,np.load(d/fork['go_on_from']) as b:
                print("fork",st,"ask/step",frac,"ask",frac*step,"fresh",tell(fresh),"branched",tell(fork),
                      "bed shear x",a['host'][7],b['host'][7],
                      "max_dx_box",abs(a['x']-b['x']).max(),"max_dv",abs(a['v']-b['v']).max(),
                      "changed",[k for k in ar if ar[k]!=br[k]])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        compare(Path(d))
