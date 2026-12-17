"""Independent line mutants. Use a scratch tree containing only the paths from the request."""
import ast, re, tempfile, runpy, json, subprocess, sys
from pathlib import Path
h=runpy.run_path('docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py')
D,R,M,B=[h[k] for k in ('DRV','RUN','MK','BLK')]
cases=[
(2223,'if core','if (isinstance(ex, dict) and ex.get("timing") == "IN_STEP") or core','all'),
(2727,'>= w_start','> w_start','53'),(878,', calls)',', 2*calls)','54'),
(1158,'+= 1','+= 2','55'),(1407,'== d','in (d,d+1)','56'),
(2648,'if check_identity','if False and check_identity','57'),
(3054,'_key_complete(k2)','bool(k2)','58'),(3079,'return _as_tool','return atts[-1] if len(atts) == 1 else _as_tool','59'),
(3242,'_resolve_env_change(res)','res[-1]','59'),(3265,'_as_tool(','per_arm[aid] or _as_tool(','59'),
(4188,'is not int','not in (float,int)','60'),(4208,'float(slurm_mem_gb)','abs(float(slurm_mem_gb))','60'),
(659,'-ne 0','-gt 10','61',R),(663,'-gt 1','-gt 2','61',R),
(3939,'prev in (None','prev or prev in (None','61'),
(3997,'set(summary)','{k for k in summary if k.startswith("verdict")}','62'),
(4336,'if not back','if False and not back','62'),
(2911,'if fields and','if False and fields and','64'),
(3824,'if cause','if False and cause','65'),(3853,'None if cause','False if cause','65'),
(225,'suyoung_u6b_dev','suyoung_u6_first_dev','66'),(53,'drv.REPLAY_REFS.values()','list(drv.REPLAY_REFS.values())[:1]','67',M),
(105,'if _DRIVER','if False and _DRIVER','70',M),
(2292,'if path not','if path and False and path not','71'),(2294,'if phase not','if False and phase not','71'),
(2302,'st > calls','st > calls + 1','71'),(2306,'phase == "PINCH"','phase == "PINCH" and ps > 1','72'),
(2308,'ps >= w_start','ps > w_start','72'),(2314,'core_nulls is','site == "core_return" and core_nulls is','72'),
(2321,'path not','False and path not','72'),(1018,'obs.real_calls','obs.real_calls + 1','74'),
(1818,'- k_lost','- k_lost - 1','74'),(1834,'k >','k - 1 >','74'),
(3041,'if software_key','if a2.get("class") != CLASS_FAIL and software_key','75'),
(3313,'if software_key','if False and software_key','75'),
(114,r'\Z',r'\n?\Z','76'),(1768,'probs.append','pass # probs.append','77'),(4618,'!= len(want)','< len(want) - 1','78'),
(2192,'("nan", "+inf")','("nan",)','79'),(2203,'if obs is','if len(hits)>1 and obs is','79'),
(2206,'any(ls','all(ls','79'),(2199,'fields &','False and fields &','80'),
(2201,'fields &','False and fields &','80'),(2196,'if st','if True or st','80'),
(2153,'> 0.0','>= 0.0','81'),(2312,'if isinstance','if site == "r2_return" and isinstance','82'),
(3338,'if any','if all','83'),(3352,'RERUN_ENV_GUIDE','""','83'),
(269,r'\Z',r'\n?\Z','84'),(2570,'"max_at_step",','', '85'),
(3904,'**_env_notes(f)','**{}','86'),
(2223,'core is not None','False','89,90,91'),(2225,'if calls is not None','if calls is not None and not recs','89,90,91'),
(2228,'max(steps)','min(steps)','89,90,91'),(2332,'if not','if True or not','89,90,91'),
(2323,'elif path','elif False and path','89,90,91'),(2101,'[0-9]+','[0-9]{2,}','92'),
(2103,', "UNOBSERVED"','', '92'),(2318,'elif unseparated','elif False and unseparated','92'),
(2145,'>= 1','>= 0','94'),(2131,'>= dwell','> dwell','94')]
with tempfile.TemporaryDirectory() as tmp:
    dest=Path(tmp)
    h['_copy_tree'](dest)
    saved={p:(dest/p).read_bytes() for p in (D,R,M,B)}
    names=re.findall(r'def (test_\d+_\w+)\(',(dest/h['TEST_REL']).read_text())
    for n,a,b,tests,*rel in cases:
        p=rel[0] if rel else D
        rows=saved[p].decode().splitlines(True)
        assert a in rows[n-1],n
        rows[n-1]=rows[n-1].replace(a,b,1)
        src=''.join(rows)
        if p!=R:ast.parse(src)
        (dest/p).write_text(src)
        mk=h['_maker'](dest)
        if tests=='all':
            x=subprocess.run([sys.executable,'-B','-m','unittest','-q',h['TEST_MOD']],cwd=dest,env=h['_env'](),capture_output=True,text=True)
            rc,tail=x.returncode,x.stderr.splitlines()[-1]
        else:
            sel=tuple(s for s in names if s.split('_')[1] in tests.split(','))
            assert sel,tests
            rc,_,tail=h['_run_tests'](dest,sel,300)
        print(json.dumps(dict(file=p,line=n,tests=tests,build=mk,rc=rc,result=tail.split(' (scripts.')[0])),flush=True)
        for file,blob in saved.items():(dest/file).write_bytes(blob)
