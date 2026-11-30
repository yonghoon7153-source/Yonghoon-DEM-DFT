import json, sys, os
WT = sys.argv[1]
sys.path.insert(0, os.path.join(WT, 'webapp'))
import test_field_joint_ref_source as T
from test_closed_param_labels import run_node
src = open(os.path.join(WT, 'webapp/static/js/viewer3d.js'), encoding='utf-8').read()
h = T.joint_harness(src)
S = T.scale
cases = {
 # mixed: A new (j_top), B old field_scale without j_top (focus only)
 'mixA_new_B_noJtop_ion': dict(refSel='p998', jointOn=True, sgA=5.534e-4, sgB=5.580e-4, fA=S(0.886,120.0,2.0), fB=S(None,110.0,2.0)),
 'mixA_new_B_noJtop_e':   dict(refSel='p998', jointOn=True, sgA=0.05, sgB=0.06, fA=S(0.01,120.0,2.0), fB=S(None,110.0,2.0)),
 # B has no field_scale at all
 'mixB_nofs':   dict(refSel='p998', jointOn=True, sgA=1e-4, sgB=1e-3, fA=S(1e-4,120.0,2.0), fB=None),
 # tie of rounded j_top
 'tie': dict(refSel='p998', jointOn=True, sgA=1e-3, sgB=2e-3, fA=S(0.886,120.0,2.0), fB=S(0.886,90.0,2.0)),
 # 1C with one side missing j_1C
 '1C_mix': dict(refSel='1C', jointOn=True, sgA=1e-3, sgB=2e-3, fA=S(0.5,400.0,2.0), fB=S(0.9,100.0,None)),
 # A mode with sgA missing (0)
 'A_noSig': dict(refSel='A', jointOn=True, sgA=None, sgB=2e-3, fA=S(0.5,40.0,2.0), fB=S(0.9,100.0,2.0)),
 # jointOff
 'off': dict(refSel='p998', jointOn=False, sgA=1e-3, sgB=2e-3, fA=S(0.886,120.0,2.0), fB=S(0.873,110.0,2.0)),
}
script = h + 'const C = %s;\nconst out = {}; for (const k of Object.keys(C)) out[k] = run(C[k]);\nconsole.log(JSON.stringify(out));\n' % json.dumps(cases)
r = run_node(script)
for k, v in (r or {}).items():
    kr = v.get('kA2') if v.get('ref') == 'A' else v.get('kB2') if v.get('ref') == 'B' else None
    print(k, 'ref', v.get('ref'), 'kA2', v.get('kA2'), 'kB2', v.get('kB2'), 'k(ref)=', kr, '| subT:', (v.get('subT') or '')[:110])
