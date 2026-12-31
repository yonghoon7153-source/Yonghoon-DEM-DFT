"""Audit reference links. No copyrighted page images or private full notes are redistributed."""
from pathlib import Path
import json,hashlib,sys
D=Path(__file__).resolve().parents[1];S=D/'snapshot'
read=lambda f:json.loads(f.read_text(encoding='utf-8'))
sha=lambda b:hashlib.sha256(b).hexdigest()
pins=read(D/'data/source_pins.json')['files']
tags=['3a','3b','4','5','6']; refs=[];records=[];papers=set()
for t in tags:
    doc=read(next((S/'db/properties').glob('zn_step'+t+'_*_prereg_*.json')))
    for i,r in enumerate(doc['근거_논문']['표'],1):
        key=t+'.'+str(i)
        records.append({'id':key,'item':r['고른_것'],'linked_excerpts':len(r.get('인용',[]))})
        papers.update(r['논문'])
        for cite in r.get('인용',[]):
            p='litdb/papers/'+cite['slug']+'.md'
            if len(sys.argv)>1:
                original=(Path(sys.argv[1])/p).read_bytes()
                assert sha(original)==pins[p]['sha256']
                line=original.decode().splitlines()[cite['줄']-1].strip()
                assert cite['글'].strip() in line,(p,key)
            refs.append({'id':key,'note':p,'line':cite['줄'],'excerpt_sha256':sha(cite['글'].strip().encode()),'note_sha256':pins[p]['sha256']})
assert len(records)==41 and len(refs)==41 and sum(bool(r['linked_excerpts']) for r in records)==28
for p in papers:assert 'litdb/papers/'+p+'.md' in pins
x={'scope':'Audits of references are not primary-page verification. To repeat against full notes pass path to pinned repository. Offline mode verifies the index derived from snapshot preregistrations.','n_table_rows':len(records),'n_rows_with_inline_cites':sum(bool(r['linked_excerpts']) for r in records),'n_distinct_slugs_in_table':len(papers),'records':records,'citations':refs}
(D/'out/citation_index.json').write_bytes((json.dumps(x,indent=1,ensure_ascii=False)+'\n').encode())
print('rows',len(records),'lines',len(refs),'distinct slugs',len(papers),'original SHA and excerpt matches' if len(sys.argv)>1 else 'index only')
