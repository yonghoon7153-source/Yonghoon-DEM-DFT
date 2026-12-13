"""F2 marker bytes. Usage in an empty directory: python -B marker_bytes.py TREE."""
import sys,hashlib,json
from pathlib import Path
q=Path(sys.argv[1]).resolve()/'docs/reviews/codex_coat3b0_r2impl_evidence_20261213/r5.py'
assert hashlib.sha256(q.read_bytes()).hexdigest()=='5ab02bd105bb48765a03a5e8c7c92311968bebb7de711ef6add0617d0385b631'
s=q.read_text().split('    for name, q in ')[0]
assert 'mock("sbatch"' in s and 'spawn_mock' in s and 'both = [' in s
s+=r"""
    marker=run/'.dry_bench_last_status'
    start=len(rows)
    for v in (b'OK\n',b'OK',b'OK\r\n',b' OK\n',b'OK\n\n',b'OK\x00',b'OK\r',b'OK ',b'O\nK',b'OK\nOK\n'):
        marker.write_bytes(v)
        for local in (False,True):
            gate(('local_' if local else 'queued_')+v.hex(), local=local, permit=v==b'OK\n',group='marker_raw')
    cases=rows[start:]
    print('match',sum(x['passed'] for x in cases),'of',len(cases))
    print([x for x in cases if not x['passed']])
    out=dict(case_encoding='mode followed by raw bytes in hex',real_submissions=0,production_runs=0,matched=sum(x['passed'] for x in cases),total=len(cases),cases=cases)
    Path('marker_bytes.json').write_text(json.dumps(out,indent=2)+'\n')
"""
exec(compile(s,'mocked_marker_entry','exec'))
