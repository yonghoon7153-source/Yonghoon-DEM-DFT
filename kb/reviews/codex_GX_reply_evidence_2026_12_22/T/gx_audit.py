"""GX. No material calculations. Only logic tests of 3b889b39f with synthetic scores."""
from pathlib import Path
import json, sys, hashlib, copy
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'source'
sys.path.insert(0,str(root/'tools/space'))
import htcs_designs as h
assert Path(h.__file__).resolve()==root/'tools/space/htcs_designs.py'
def emit(kind, **kw):print(json.dumps(dict(test=kind,**kw),ensure_ascii=False,sort_keys=True,allow_nan=False))
cardpath=root/'db/properties/space_htcs_estimand_2026_12_22.json'
c=json.loads(cardpath.read_bytes())
designs=h.read_json('db/properties/space_htcs_designs.json')
rows=designs['designs']
cls={d["id"]:d["class"] for d in c[h.MACHINE]["controls"]}
def make(use=cls,candidate="Ga3"):
    v={}
    for i,d in enumerate(rows):
        k=d['id']
        lab=use.get(k)
        z=1 if lab==h.GOOD else 20 if lab==h.POOR else 0 if k==candidate else 50+i
        v[k]={x['site']:[z]*(2 if lab in (h.GOOD,h.POOR) else 1) for x in d['cells']}
    return v
def trial(name,v,use=cls,candidate="Ga3"):
    try:
        j=h.judge(v,use,rows,28)
    except Exception as e:
        emit(name,exc=type(e).__name__)
        return
    picks=j.get('후보',{}).get(3)
    out=j.get('등급',{}).get(candidate,{})
    emit(name,stop=j.get('멈춤'),G1_n=j.get('G1',{}).get('셀'),G4=[g['통과'] for g in j.get('G4',{}).values()],G6=j.get('G6',{}).get('통과'),q3_picks=picks,tag=candidate,grade=out.get('등급'),flags=out.get('표지'),final=j.get('후보_확정'))
for candidate,lab in [('Ga3',cls),('In3',{**cls,'Ca2':h.OPEN,'Ga3':h.POOR})]:
    for test in ['complete','whole_row_unrun','site_unrun','site_attempt_failed','two_map_batches','NaN_control','infinite_control','misspelled_site']:
        v=make(lab,candidate)
        if test=='whole_row_unrun':del v[candidate]
        if test=='site_unrun':del v[candidate]['Li']
        if test=='site_attempt_failed':v[candidate]['Li']=[None]
        if test=='two_map_batches':v[candidate]['Li']=[0,10]; v[candidate]['P']=[10]
        if test=='NaN_control':v['Mg2']['Li']=[float('nan')]*2
        if test=='infinite_control':v['Ta5']['P']=[float('inf')]*2
        if test=='misspelled_site':v[candidate]['li']=v[candidate].pop('Li')
        trial(test,v,lab,candidate)
if '--full' in sys.argv:
    b=h.build(h.read_json(h.S6),h.read_json(h.OXI))
    dec=h.read_json(h.DECISIONS)['decisions']
    for case in ('original','remove_secondary_citation','unsupported_point_same_label','typo_in_citation','wrong_class','prose_only','Ag_uses_Zn','Ag_count_999','drop_budget'):
        cc=copy.deepcopy(c)
        zz=copy.deepcopy(designs)
        controls={r['id']:r for r in cc[h.MACHINE]['controls']}
        if case=='Ag_uses_Zn':
            for key in ('digest','quote'):controls['Ag1'][key]=controls['Zn2'][key]
        if case=='Ag_count_999':next(k for k in zz['designs'] if k['id']=='Ag1')['cells'][0]['counts']['Li']=999
        if case=='drop_budget':del cc[h.MACHINE]['caps_gpu_h']
        d=next(v for v in cc[h.MACHINE]['controls'] if v['id']=='Ga3')
        if case=='remove_secondary_citation':del d['also']
        if case=='unsupported_point_same_label':d['x_single_max']=0.99
        if case=='typo_in_citation':d['also'][0]['quote']='NOT_A_CITATION_GX'
        if case=='wrong_class':d['class']=h.GOOD
        if case=='prose_only':cc['1_무엇을_원하는가']='GX shifted'
        chk=h.check(cc,zz,b)
        sha=hashlib.sha256(cardpath.read_bytes() if case in ('original','Ag_count_999') else json.dumps(cc,ensure_ascii=False).encode()).hexdigest()
        seal=h.check_decision(cc,sha,dec)
        emit(case,check_pass=not chk,existing_ledger_hash_matches=not seal)
        assert (not chk)==(case not in ('typo_in_citation','wrong_class','Ag_count_999','drop_budget'))
        assert (not seal)==(case in ('original','Ag_count_999'))
    for d in c[h.MACHINE]['controls']:
        for e in ([d] if d.get('digest') else [])+d.get('also',[]):
            t=(root/h.DIGESTS/e['digest']).read_text(encoding='utf8')
            q=e['quote']
            assert q in t
            emit('quote',row=d['id'],digest=e['digest'],line=t[:t.index(q)].count('\n')+1,occurrences=t.count(q),quote_sha256=hashlib.sha256(q.encode()).hexdigest())
