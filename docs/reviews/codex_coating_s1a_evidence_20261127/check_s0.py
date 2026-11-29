"""Reconcile printed S0 tables with the three supplied JSON reports."""
import csv,hashlib,json,math,re,statistics,sys,zipfile
from pathlib import Path
z=zipfile.ZipFile(sys.argv[1]); out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
base='docs/data/coating_s0_20261127/'
def read(name): return json.loads(z.read(base+name+'.json'))
p,d,m=map(read,['s0_prod_report','s0_0_dry_report','s0_manifest'])
doc=z.read('docs/reviews/coating_dem_s0_results_20261127.md').decode().splitlines()
rows=[]
def compare(line,arm,key,printed,value):
    s=str(printed).replace(',','')
    if value is None: status='match' if s=='None' else 'absent'; tol=''
    else:
        exp=int(s.split('e')[1]) if 'e' in s else 0
        mant=s.split('e')[0]
        tol=.5*10**(exp-len(mant.split('.')[1])) if '.' in mant else (0 if exp==0 else .5*10**exp)
        if key.startswith('nu zone '):
            tol=.5  # printed integer rate, not an integer count
        status='match' if abs(float(s)-value)<=tol+abs(value)*1e-14 else 'difference'
    rows.append([line,arm,key,printed,value,tol,status])
def unknown(line,arm,key,printed):rows.append([line,arm,key,printed,None,None,'not in supplied JSON'])
def num(cell):
    cell=cell.translate(str.maketrans('⁻¹²³⁴⁵⁶⁷⁸⁹⁰','-1234567890')).replace('×10','e').replace(',','')
    return re.findall(r'[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?|None',cell)
def cells(line):return [c.strip() for c in doc[line-1].strip().strip('|').split('|')]
def textcomp(line,key,st,v):
 rows.append([line,'',key,st,v,None,'match' if st==v else 'difference'])
for x,i in [(16,'s0_manifest'),(17,'s0_0_dry_report'),(18,'s0_prod_report')]:
    byt=z.read(base+i+'.json'); args=cells(x)
    compare(x,'',i+' bytes',num(args[1])[0],len(byt));textcomp(x,i+' SHA',args[2].strip('`'),hashlib.sha256(byt).hexdigest())
for j,(key,val) in enumerate(m['common_files'].items(),21):
 textcomp(j,'manifest '+key,re.findall(r'[0-9a-f]{64}',doc[j-1])[0],val)
arms=list(p['arms'].values())
for ix,a in enumerate(arms):
    k=a['arm_id']; h=a['log_health']; ma=a['macro']; ss=a['snapshots']; b=a['burst']; ws=b['windows']
    line=33+ix; c=cells(line)
    unknown(line,k,'arm end-to-end wall seconds',num(c[2])[0]); unknown(line,k,'arm hours',num(c[2])[1])
    means=[('last_step',h['last_step']),('last_atoms',h['last_atoms']),('Fn sym %',ma['F_n_rel_sym']*100),('Fn cons %',ma['F_n_rel_cons']*100),('I sym %',ss['I_rel_sym']*100),('I cons %',ss['I_rel_cons']*100),('I arrival',ss['I_arrival_0p6_s']),('p99 δ/d',b['delta_d_active_all_pct']['p99']),('p99 δ/r',b['delta_r_active_all_pct']['p99']),('duration frames',b['duration_frames_median']),('pp delta err max',max(w['pp_delta_max_diff_m'] for w in ws)),('pw delta err max',max(w['pw_delta_max_diff_m'] for w in ws))]
    printed=[v for cell in c[3:] for v in num(cell)]
    assert len(means)==len(printed)
    for (name,v),st in zip(means,printed): compare(line,k,name,st,v)
    line=50+ix; c=cells(line); macro=[ma[s] for s in ('F_n_net_mean','F_t_net_mean','F_n_over_F_t','P_m_W_per_kg')]+[ss['I_free_mean'],ss['Er_ring7_free_mean']]
    for name,st,v in zip(('Fn','Ft','Fn/Ft','Pm','I','Er7'),c[1:],macro):compare(line,k,name,num(st)[0],v)
    line=60+ix; c=cells(line)
    bm=[(s,b[s]['mean']) for s in ('vn_birth_all','vn_birth_pp','vn_birth_pw')]
    bm.append(('vn SD from windows',statistics.stdev(w['vn_birth_all']['mean'] for w in ws)))
    for cat,quant in [('active_all',['p50','p99','p99_9','max']),('active_pp',['p99','max']),('active_pw',['p99','max']),('birth_all',['p99','max'])]:
        bm.extend((cat+' '+q,b['delta_d_'+cat+'_pct'][q]) for q in quant)
    zone=[statistics.mean(w['nu_pp_zone'][str(j)] for w in ws) for j in range(1,5)]
    bm.extend((f'nu zone {j}',v) for j,v in enumerate(zone,1)); bm+= [('zone1/4',zone[0]/zone[3]),('pp/pw',sum(w['nu_pp_sys'] for w in ws)/sum(w['nu_pw_sys'] for w in ws))]
    printed=[v for c_ in c[1:] for v in num(c_)]; assert len(bm)==len(printed)
    for (name,v),st in zip(bm,printed): compare(line,k,name,st,v)
    for st,v in zip(['100','100'],[ss['eval_frames_h1'],ss['eval_frames_h2']]): compare(39,k,'eval frames',st,v)
    textcomp(39,k+' mesh label counts',True, all(all({0:'Chamber',1:'InnerPiece',2:'Scraper'}[int(t)]==label for t,counts in w['mesh_id_wall_counts'].items() for label in counts) for w in ws))
    unknown(39,k,'dangerous builds (no such key)',0)
    textcomp(39,k+' particles preserved',True,h['atoms_preserved'])
    textcomp(66,k+' nonempty bins',True,all(not w['empty_bins'] for w in ws))
    textcomp(79,k+' deck matching flag',True,a['gates']['deck_sha_match'])
    textcomp(29,k+' T1..4 recorded',True,all(a['gates'][f'T{j}'] for j in range(1,5)))
for name,run in d['runs'].items():
    textcomp(25,name+' dry gates and rc',True,run['rc']==0 and all(run['gates'].values()))
    compare(25,name,'pp delta max','5.00e-13',run['burst_summary']['pp_delta_max_diff_m'])
for name,rate in [('np4',1683),('np10',1809)]:unknown(25,name,'30k wall probe throughput',rate)
for i,line in [(0,87),(4,88),(1,89)]:
    w=arms[i]['burst']['windows'][0]
    compare(line,arms[i]['arm_id'],'w1 InnerPiece frame-contacts',num(cells(line)[1])[0],w['mesh_id_wall_counts']['1']['InnerPiece'])
    for key,idx in [('phi_mean',2),('phi_median',2),('right sector percent',3),('normal-only projection',4)]:
        tokens=num(cells(line)[idx].replace('−','-'))
        unknown(line,arms[i]['arm_id'],key,tokens[1 if key=='phi_median' else 0])
    compare(line,arms[i]['arm_id'],'whole-run ratio repeated',num(cells(line)[5])[0],arms[i]['macro']['F_n_over_F_t'])
a,b,c,e,f=arms
I=lambda a:a['snapshots']['I_free_mean']
v=lambda a:a['burst']['vn_birth_all']['mean']
er=lambda a:a['snapshots']['Er_ring7_free_mean']
fn=lambda a:a['macro']['F_n_net_mean']
ft=lambda a:a['macro']['F_t_net_mean']
q=[I(a)/I(b),v(a)/v(b),er(a)/er(b)]
for name,st,x in zip(['I','vn','Er7'],['8.793','1.557','6.332'],q):compare(74,'1/2',name,st,x)
xs=list(map(math.log,[1000,2000,3000]));ys=list(map(math.log,[fn(c),fn(a),fn(e)]))
alpha=sum((x-statistics.mean(xs))*(y-statistics.mean(ys)) for x,y in zip(xs,ys))/sum((x-statistics.mean(xs))**2 for x in xs)
compare(75,'3,1,4','OLS alpha','2.0966',alpha)
for arm,st,pline,rz,rpp in [(a,'0.7499',77,'1.929','35.76'),(f,'0.9268',78,'3.616','19.76')]:
    compare(76,arm['arm_id'],'projected Fn/Ft',st,fn(arm)/ft(arm))
    burst=arm['burst'];nu=burst['nu_pp_zone']
    compare(pline,arm['arm_id'],'max(1,3)/4',rz,max(nu['1'],nu['3'])/nu['4'])
    compare(pline,arm['arm_id'],'pp/pw system',rpp,burst['nu_pp_sys']/burst['nu_pw_sys'])
assert all(x>=y for x,y in zip(q,[1.5,1.3,2])) and 1.6<=alpha<=2.3
assert fn(c)<fn(a)<fn(e) and fn(a)/ft(a)<1 and fn(f)/ft(f)<2
textcomp(7,'registered result','S0_HOLD',p['disposition'])
with (out/'s0_tables.tsv').open('w',encoding='utf-8',newline='') as fp:
 wr=csv.writer(fp,delimiter='\t',lineterminator='\n'); wr.writerow(['S0_report_line','arm','field','printed','JSON_or_recomputed','tolerance','status']);wr.writerows(rows)
print('S0 comparisons', {status:sum(r[-1]==status for r in rows) for status in sorted(set(r[-1] for r in rows))})
print('dry recommended NP',d['recommended_np_D7'],[(n,r['steps_per_s_1000step_ref']) for n,r in d['runs'].items()])
print('production loop_time_s (last LIGGGHTS segment)',[a['log_health']['loop_time_s'] for a in arms])
