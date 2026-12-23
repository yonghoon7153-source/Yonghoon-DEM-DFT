# main session, 12-24: recount of trial.md 4-4 and 4-6 from the frames alone.  python3 recount_pilots.py servo_and_lost_points.csv
import csv, sys, collections
rows=[r for r in csv.DictReader(l for l in open(sys.argv[1]) if not l.startswith('#'))]
g=collections.OrderedDict()
for r in rows: g.setdefault((r['bed'],r['cells_per_um'],r['servo'],r['what']),[]).append(r)
def at(x,step,k):
    a=[r for r in x if int(r['hold_step'])<=step]; b=[r for r in x if int(r['hold_step'])>=step]
    if not a or not b: return float('nan')
    a,b=a[-1],b[0]; sa,sb=int(a['hold_step']),int(b['hold_step'])
    return float(a[k]) if sa==sb else float(a[k])+(float(b[k])-float(a[k]))*(step-sa)/(sb-sa)
for k,x in g.items():
    last=x[-1]
    print(k,'frames',len(x),'steps',x[0]['hold_step'],'..',last['hold_step'],'| last porosity',last['porosity_pct'],'lid',last['lid_mpa'],'| highest step after 600',max(float(r['lid_highest_step_mpa']) for r in x if int(r['hold_step'])>600) if int(last['hold_step'])>600 else '-','| lost',last['surface_points_lost'],'| without points first/last',x[0]['pairs_without_surface_points'],last['pairs_without_surface_points'])
print()
for (bed,servo,rule) in (('B','x1/10',8920),('B','x2/20',7540),('C','x1/10',11000),('C','x2/20',8700),('R','x1/10',7860),('R','x2/20',5180)):
    x=[r for k,v in g.items() if k[0]==bed and k[2]==servo for r in v]
    x=sorted({int(r['hold_step']):r for r in x}.values(),key=lambda r:int(r['hold_step']))
    if x: print(bed,servo,'porosity at the rule %.3f'%at(x,rule,'porosity_pct'),'after as long again %.3f'%at(x,2*rule,'porosity_pct'),'further fall %.3f'%(at(x,rule,'porosity_pct')-at(x,2*rule,'porosity_pct')),'lid at rule %.1f'%at(x,rule,'lid_mpa'))
