"""Local POSIX mock controls. Pass the isolated input tree as the only argument."""
from pathlib import Path
import sys, hashlib
prior=Path(sys.argv[1]).resolve()/'docs/reviews/codex_coat3b0_r2impl_evidence_20261213/r5.py'
assert hashlib.sha256(prior.read_bytes()).hexdigest()=='5ab02bd105bb48765a03a5e8c7c92311968bebb7de711ef6add0617d0385b631'
src=prior.read_text()
setup=src[:src.index('    for name, q in ')] + src[src.index('    suite = synthetic()'):src.index('    changed_gates = ')]
assert 'mock("sbatch"' in setup and 'spawn_mock' in setup
tests=r"""
    rows=[]
    marker=run/'.dry_bench_last_status'
    assert not marker.exists()
    for local in (False,True):
        gate('never_measured_'+('local' if local else 'queue'),local=local,group='observation')
    marker.write_text('FAIL\n')
    gate('blocked_queue',SKIP_DRY_BENCH_MARKER='1')
    gate('blocked_local',local=True,SKIP_DRY_BENCH_MARKER='1')
    marker.write_text('OK\n')
    gate('queue_leading_zero',QUOTA='cpu-60 053')
    gate('request_leading_zero',SLURM_CPUS='010',QUOTA='cpu-60 51')
    gate('cap_leading_zero',SLURM_CPU_CAP='060')
    gate('limit_leading_zero',LIMIT_S='010')
    gate('request_lf',SLURM_CPUS='7\n',group='observation')
    gate('ready',permit=True)
    mock("sha256sum",r'''
case "$1" in
  */.stage3b0_r2*receipt.tmp.tgz)
    echo temp_hash >> "$EVENTS"
    if [ "$FAULT" = early ]; then /usr/bin/sha256sum "$@"; exit 23; fi ;;
  */stage3b0_r2*receipt.tgz)
    echo final_hash >> "$EVENTS"
    case "$FAULT" in
        late) /usr/bin/sha256sum "$@"; exit 23 ;;
        mismatch) printf "%064d  file\n" 0; exit 0 ;;
        duplicate_hash) /usr/bin/sha256sum "$@" "$@"; exit 0 ;;
    esac ;;
esac
exec /usr/bin/sha256sum "$@"
''')
    mock("tar",r'''
if [ "$1" = "--owner=0" ]; then
    /usr/bin/tar "$@" || exit 97
    case "$FAULT" in
        owner|extra|duplicate|payload)
            "$REAL_PY" "$HOME/header.py" "$5" "$FAULT" || exit 98
            echo archive_hook >> "$EVENTS" ;;
    esac
    exit 0
elif [ "$1" = -xzf ]; then
    echo extraction >> "$EVENTS"
fi
exec /usr/bin/tar "$@"
''')
    (temp/'header.py').write_text('''
import copy,io,sys,tarfile
from pathlib import Path
p=Path(sys.argv[1])
mode=sys.argv[2]
with tarfile.open(fileobj=io.BytesIO(p.read_bytes()),mode="r:gz") as src,tarfile.open(p,"w:gz") as dst:
    for member in src:
        f=src.extractfile(member) if member.isfile() else None
        if member.name.endswith("stage3b0_r2_summary.json"):
            if mode=="owner":
                member.uid=100
            if mode in ("duplicate","extra","payload"):
                item=copy.copy(member)
                payload=b'{"verdict":"3B0_R2_HOLD"}\\n'
                item.size=len(payload)
                if mode=="extra": item.name="./appendix.txt"
                dst.addfile(item,io.BytesIO(payload))
                if mode=="payload": continue
        dst.addfile(member,f)
''')
    for cmd,target in [('bundle',archive),('bundle-partial',partial)]:
        if target == partial: arm.unlink()
        rc,out,events=invoke(cmd,FAULT='ok')
        report,_=archive_report(target)
        assert rc==0 and report['neutral'] and report['manifest_exact'] and report['sha256sum_rc']==0
        rows.append(dict(case=cmd+'_baseline',rc=rc,**report))
        saved=sha(target)
        for fault in ['early','late','mismatch','duplicate_hash','owner','extra','duplicate','payload']:
            start=snapshot(results)
            rc,out,events=invoke(cmd,FAULT=fault)
            unchanged=target.is_file() and sha(target)==saved
            row=dict(case=cmd+'_'+fault,rc=rc,events=events,saved_unchanged=unchanged,
                     source_unchanged=start==snapshot(results),success_label='BUNDLED' in out,
                     leftover=[p.name for p in run.glob('.*.tgz')])
            if not unchanged:
                data,_=archive_report(target)
                row.update(data)
            print(row,flush=True)
            rows.append(row)
    Path('rollback.json').write_text(json.dumps(dict(production=0,real_scheduler=0,cases=rows),indent=2)+'\n')
"""
exec(compile(setup+tests,'local_mock','exec'))
