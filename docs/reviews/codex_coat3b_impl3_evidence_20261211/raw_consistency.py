"""C4 adjacent integrity probe. Synthetic evaluator only, no particle computation."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path('scripts').resolve()))
import coating_mpm_stage3b as b
import test_coating_mpm_stage3b as t
data=t._make_synthetic_3b0_results()
for r in data.values():
    r['min_am_jn_node_raw']=r['min_am_jn_node']
    r['min_am_jn_node_cleaned_diag']=max(0.,r['min_am_jn_node'])
arm=next(iter(data.values()))
def verdict():
    return {'raw':arm['min_am_jn_node_raw'],'primary':arm['min_am_jn_node'],'verdict':b.evaluate_stage3b0_suite(data)['verdict']}
cases={'baseline':verdict()}
arm['min_am_jn_node_raw']=-.0125
cases['inconsistent_alias']=verdict()
arm['min_am_jn_node']=-.0125
cases['consistent_negative']=verdict()
print(json.dumps(cases,sort_keys=True,indent=2))