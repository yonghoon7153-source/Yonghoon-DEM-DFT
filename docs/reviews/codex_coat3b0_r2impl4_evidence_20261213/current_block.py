"""Adapt the legacy r5 entry conditions to the now-required dry status only. Script takes isolated repository as argv[1]."""
from pathlib import Path
import sys,hashlib,io,json,contextlib
prior=Path(sys.argv[1]).resolve()/'docs/reviews/codex_coat3b0_r2impl_evidence_20261213/r5.py'
assert hashlib.sha256(prior.read_bytes()).hexdigest()=='5ab02bd105bb48765a03a5e8c7c92311968bebb7de711ef6add0617d0385b631'
src=prior.read_text()
assert 'mock("sbatch"' in src and 'spawn_mock' in src
extra=r"""
    marker=run/'.dry_bench_last_status'
    assert not marker.exists()
    for tag in ('slurm','local'):
        gate('absent_'+tag,local=tag=='local')
    for kind,b in [('empty',b''),('false',b'FAIL\n'),('duplicated',b'OK\nFAIL\n'),('interior_space',b'O K\n'),('interior_lf',b'O\nK\n')]:
        marker.write_bytes(b)
        gate('marker_'+kind,group='marker')
    marker.write_bytes(b'OK\n')
    for val in ['7\n','7\n9','7\n\n','\n7','07','7X\n',' 7','7.0','7\t','7\r']:
        gate('request_'+repr(val),SLURM_CPUS=val)
"""
src=src.replace('    for name, q in ',extra+'\n    for name, q in ',1)
buf=io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(src,'legacy_probe','exec'))
data=json.loads(buf.getvalue())
data.update(review='COAT3B0-R2IMPL4-1213',section='E3/E5',adaptation='Introduced fresh marker controls, then an OK marker before prior gate checks.')
print(data['groups'])
print([x for x in data['cases'] if x['group']=='marker'])
Path('current_block.json').write_text(json.dumps(data,indent=2)+'\n')
