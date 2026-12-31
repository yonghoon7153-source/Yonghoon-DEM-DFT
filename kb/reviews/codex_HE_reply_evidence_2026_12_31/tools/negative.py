"""Offline controls with generated copies, no in-place modification. 
probe_read is an invocation of the real reader in a minimal throwaway directory without G2 logs.
A positive rc on a malformed input is expected in a future hardened version.
"""
from he_common import *
import subprocess,tempfile,os,copy,shutil
def probe_read(d):
    with tempfile.TemporaryDirectory(prefix='he-probe-',dir=d) as k:
        temp=Path(k); cmd='tools/cascade/neutral_recalc.py'
        for nm in [cmd,ROSTER.relative_to(ROOT),'db/raw/cascade_axis_li_2026_11_04/designs_li.jsonl','db/raw/cascade_axis_ncm_v2_2026_11_04/designs_lno.jsonl']:
            (temp/nm).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/nm,temp/nm)
        out={}
        for name in ['no_g2_logs','declared_draws_199','arrays_one_only','foreign_mp','wrong_tool_sha256','G1_mismatch','one_lane_bad_cross_check']:
            j=copy.deepcopy(V)
            if name=='declared_draws_199': j['draws']=199
            if name=='arrays_one_only':
                for key in ['bands','bands_2x']:
                    for lanes in j[key].values():
                        for l in lanes:lanes[l]=lanes[l][:1]
            if name=='foreign_mp': j['mp']='practice_unrelated'
            if name=='wrong_tool_sha256':j['tool_sha256']='1'*64
            if name=='G1_mismatch':
                assert not DGN['BaO']['changed']
                j['values'][FORM['BaO']]['full'][0]+=.1
            if name=='one_lane_bad_cross_check':
                # This entry is not one of the unchanged G1 controls.
                x=FORM['Al2O3/Li-site/metal'] if 'Al2O3/Li-site/metal' in FORM else FORM['Al2O3/P-site/metal']
                j['values'][x]['half'][0]-=.1
            save(j,temp/'input.json')
            p=temp/'output.json'
            if p.exists():p.unlink()
            z=subprocess.run([sys.executable,'-B',cmd,'read','--values','input.json','--json','output.json'],cwd=temp,capture_output=True,env={**os.environ,'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1'})
            out[name]={'returncode':z.returncode,'has_output':p.exists()}
            if p.exists():
                resp=read(p)
                out[name].update({'counts':[res['count'] for x,res in sorted(resp.items()) if x.startswith(('V1_','V2_','V3_','V4_','V5_'))],'control':resp['control']})
            else:out[name]['message']=z.stdout.decode('utf8','replace').strip()
        assert out['declared_draws_199']['returncode']!=0
        assert all(out[k]['returncode']==0 and out[k]['has_output'] for k in out if k!='declared_draws_199')
        assert out['G1_mismatch']['control']['worst_eV']>.0999
        return out
if __name__=='__main__':
    data=probe_read(Path(sys.argv[1]).resolve().parent)
    save(data,sys.argv[1]);print(data)
