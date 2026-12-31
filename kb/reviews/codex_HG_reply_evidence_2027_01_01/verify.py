"""Check the integrity of this portable HG evidence bundle (Python 3.11+)."""
from pathlib import Path
import hashlib,json,sys
base=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check():
    man={}
    for ln in (base/'SHA256SUMS').read_text(encoding='ascii').splitlines():
        h,k=ln.split('  ',1);p=Path(k);q=(base/p).resolve()
        if base not in q.parents or p.is_absolute() or k in man or '..' in p.parts:
            raise ValueError('Invalid or duplicate relative entry')
        if not q.is_file() or sha(q)!=h:raise ValueError('Mismatch: '+k)
        man[k]=h
    pins=json.loads((base/'pins.json').read_text('utf8'))
    for name,record in pins['files'].items():
        rel='pinned/'+name
        if man.get(rel)!=record['sha256'] or (base/rel).stat().st_size!=record['bytes']:raise ValueError(rel)
    c=json.loads((base/'decision_excerpt.json').read_text('utf8'))
    if c['baseline']!=pins['commit'] or len(c['decisions'])!=2 or {i['id'] for i in c['decisions']}!={'D-2026-12-30-sib-reduction-order','D-2026-12-30-sib-reduction-order-amend1'}:raise ValueError("Decision set")
    for item in c['decisions']:
        if item['decision_state']!='active' or item['ratified']!='ratified' or man.get('pinned/'+item['card'])!=item['card_sha256']:raise ValueError('card/decision pin')
    print('OK: %d files, %d pinned source/input files, card and both decision entries.'%(len(man),len(pins['files'])))
if __name__=='__main__':check()
