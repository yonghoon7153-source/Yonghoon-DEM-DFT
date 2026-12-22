"""Text verdict (own reading of sec 7-4, G-S4-1..6) for a run x hold, against what the module does with a hand-written GO."""
# Written for the module as it was at commit 83ff3aa95: V7_TREE = a checkout of that commit (the paths of the reviewer's machine are taken out).
TREE=__import__('os').environ['V7_TREE']
import sys,itertools
sys.path.insert(0,TREE+'/scripts')
import req04_weak_boundary as wb, test_req04_weak_boundary as T
GO,HOLD,mk=T.GO,T.HOLD,T.make_run
print("eligible cell typed HOLD, no reason ->",wb.handover_copies(mk(qual={"hold_2p5":dict(GO,handover="HOLD",na_reason=""),"hold_3p0":{}})), "| blockers other than the word:",[x for x in wb.go_blockers(mk(qual={"hold_2p5":dict(GO,handover="HOLD")}),"hold_2p5")])
S=dict(s4_settled=("yes","S4_not_settled","prior_hold_unsettled"),force_sign_test=("pass","fail","na"),s4_wcheck=("pass","fail","wcheck_tech_hold","wcheck_na_breaks","wcheck_no_pair","wcheck_normal_na"),
       s4_wcheck_components=("four","normal_only","normal_na","na"),src=("0","1"),reason=("boundary_bond:1","force_source:1;boundary_bond:1",""),inc=("0","0.0","0.01"))
def text(q,other,hold,arm):
    bad=[]
    if q['s4_settled']!='yes': bad.append('N/A settle')
    if hold=='hold_3p0' and other['s4_settled']!='yes': bad.append('N/A prior hold')
    if q['force_sign_test']!='pass': bad.append('N/A force')
    if 'fail' in (q['s4_wcheck'],other['s4_wcheck']): bad.append('HOLD bed W fail')
    if q['s4_wcheck']=='wcheck_tech_hold': bad.append('HOLD tech')
    if q['s4_wcheck']=='wcheck_normal_na' or q['s4_wcheck_components']=='normal_na': bad.append('N/A normal')
    if arm=='main' and q['s4_wcheck']=='wcheck_no_pair': bad.append('word not for this arm')
    if q['s4_wcheck']=='pass' and q['s4_wcheck_components'] not in('four','normal_only'): bad.append('contradiction')
    if q['s4_wcheck'] in('wcheck_no_pair','wcheck_na_breaks') and q['s4_wcheck_components'] in('four','normal_only'): bad.append('contradiction')
    if q['src']!='0' or 'force_source' in q['reason']: bad.append('HOLD source')
    if not q['reason']: bad.append('HOLD unreported')
    if float(q['inc'])!=0: bad.append('defect')
    return bad
def qual(q): 
    d=dict(GO,**{k:v for k,v in q.items() if k in GO}); d.update(n_excluded_source=q['src'],exclusion_reasons=q['reason'],frac_excluded_geom_S4_increment=q['inc']); return d
keys=list(S); n=lo=fo=0; seen={}
base=dict(zip(keys,(v[0] for v in S.values())))
base['s4_wcheck_components']='four'
for combo in itertools.product(*S.values()):
    q=dict(zip(keys,combo)); n+=1
    bad=text(q,base,'hold_2p5','main')
    run=mk(qual={"hold_2p5":qual(q),"hold_3p0":{}})
    ok=not wb.go_blockers(run,"hold_2p5")
    if ok and bad:
        lo+=1
        for b in bad: seen[b]=seen.get(b,0)+1
    if not ok and not bad: fo+=1
print(n,"own-cell combinations typed GO: files made although the text says no:",lo,"| refused although the text says GO:",fo,'|',seen)
lo=0;n=0
for combo in itertools.product(S['s4_settled'],S['s4_wcheck']):
    other=dict(base,s4_settled=combo[0],s4_wcheck=combo[1]); n+=1
    bad=text(base,other,'hold_3p0','main')
    run=mk(qual={"hold_2p5":dict(qual(other),handover="N/A"),"hold_3p0":qual(base)})
    if not wb.go_blockers(run,"hold_3p0") and bad: lo+=1
print(n,"states of the 2.5 hold with a clean 3.0 typed GO: 3.0 files made although the text says no:",lo)
