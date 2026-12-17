"""Use the identical synthetic collection for the other two inputs. No file in the source tree is edited."""
from pathlib import Path
import json
template=Path(__file__).with_name('gm_collect.py').read_text().split('modes=')[0]
r={}
for label in ('110','010r1_empty','010r1_filled'):
 a=template
 if label=='110':
  a=a.replace('111_0.45','110_0.47').replace('gbrlx111','gbrlx110').replace('42f4aa1e56ef222b345bfd722c134055554ad23b773718bbd98621d7d7f1f4c2','8a90c7170420e9c811849c350144acf2e34e7b9fbc27b61069a05cb27f867ac5')
 else:
  a=a.replace('gb_relax_2026_12_08/111_0.45','gb_relax_rerun_2026_12_15/010_0.25_r1').replace('gbrlx111','gbrlx010r1').replace('01_rigid_d08p00','02_open_relax_r1').replace('42f4aa1e56ef222b345bfd722c134055554ad23b773718bbd98621d7d7f1f4c2','035ad11242b22c899ec6e319ca334e3b6ede6a2359d1aa3ff492663605aa0835')
 if label.endswith('_empty'):
  a=a.replace("if mode=='normal' and not rec['mock_push']:raise RuntimeError(e.stdout[-320:]+e.stderr[-320:])","rec['placeholder_diagnostic']='FILL_AFTER_PREPARE_RERUN' in e.stdout")
 ns={}
 exec(a,ns)
 if label.endswith('_filled'):
  ns['body']=ns['body'].replace('FILL_AFTER_PREPARE_RERUN',ns['sha'](ns['inputs']/'SHA256SUMS'))
 r[label]={k:ns['c'](k) for k in ['normal','live_change','ip6','transient']}
print(json.dumps(r,indent=2))
