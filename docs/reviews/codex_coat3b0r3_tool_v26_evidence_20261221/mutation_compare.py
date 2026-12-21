"""Compare two disjoint mutation runs with the checked-in result, ignoring durations."""
from pathlib import Path
import json,sys
def read(path):
    rows=[json.loads(x) for x in Path(path).read_text(encoding='utf-8').splitlines()]
    assert rows[0]['baseline']['rc']==0
    return {x['id']:(x['result'],x['tests_failed'],x['n_fail'],x['maker_rc']) for x in rows if 'id' in x}
ref,a,b=map(read,sys.argv[1:])
assert not set(a).intersection(b)
both={**a,**b}
print('expected',len(ref),'actual',len(both),'batches',len(a),len(b))
print('id result failed_tests failure_count maker_rc equal_to_reference')
for k,(res,failed,n,rc) in sorted(both.items()):
    print(k,res,','.join(failed) or '-',n,rc,both[k]==ref.get(k))
print('survivors',[k for k,x in both.items() if x[0]=='SURVIVED'])
print('differences',sorted(k for k in set(both)|set(ref) if both.get(k)!=ref.get(k)))
