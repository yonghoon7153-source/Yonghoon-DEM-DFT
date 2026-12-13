"""Local, synthetic follow-up. Requires the original r5 mock harness, with hash checked."""
import hashlib,sys
from pathlib import Path
old=Path(sys.argv[1]).resolve()/'docs/reviews/codex_coat3b0_r2impl_evidence_20261213/r5.py'
assert hashlib.sha256(old.read_bytes()).hexdigest()=='5ab02bd105bb48765a03a5e8c7c92311968bebb7de711ef6add0617d0385b631'
src=old.read_text()
# Reuse only safe mock setup and the current suite factory from the prior review.
setup=src[:src.index('    for name, q in ')] + src[src.index('    suite = synthetic()'):src.index('    changed_gates = ')]
assert 'mock("sbatch"' in setup and 'spawn_mock' in setup and '    base["ARM_REL"]' in setup
extra=r"""
    rows=[]
    status=run/'.dry_bench_last_status'
    def measure(k, **opts):
        rc,out,calls=invoke('dry-bench', **opts)
        rows.append(dict(case=k,rc=rc,marker=status.read_text().strip() if status.is_file() else 'absent'))
    pm=Path(python)
    pm.write_text(pm.read_text().replace('echo DRY_BENCH_FAIL; exit 2', '''if [ "$DB" = ok ]; then
echo '{"status":"DRY_BENCH_OK","fits_36h_budget":true}'; exit 0
fi
echo DRY_BENCH_FAIL; exit 2'''))
    base['DB']='fail'
    measure('normal_dry', DB='ok')
    gate('quota_limit',permit=True)
    gate('54+7_guard',QUOTA='cpu-60 54')
    gate('quota_workers',QUOTA='cpu-60 59',SLURM_CPUS='1')
    gate('quota_uint',SLURM_CPUS=str(2**63-1))
    gate('decimal_limit', QUOTA='cpu-60 51',SLURM_CPUS='10')
    gate('padded_decimal_limit', QUOTA='cpu-60 51',SLURM_CPUS='010', group='adversarial')
    gate('valid_quota_after',QUOTA='cpu-60 50',SLURM_CPUS='10', permit=True)
    measure('recheck_failure', RAM='1')
    gate('start_after_precheck_failure',local=True,group='observation')
    measure('timing_failure')
    gate('start_after_explicit_fail')
    gate('start_exposed_skip_switch', SKIP_DRY_BENCH_MARKER='1',group='adversarial')
    status.unlink()
    gate('start_missing_marker',group='observation')
    measure('dry_recovery', DB='ok')
    gate('recovered',permit=True)
    mock("sha256sum",r'''
case "$1" in
  */stage3b0_r2*receipt.tgz)
    echo hash_hook >> "$EVENTS"
    case "$FAULT" in
      hash_fail) exit 23 ;;
      hash_fail_with_output) /usr/bin/sha256sum "$@"; exit 23 ;;
      hash_short) echo deadbeef; exit 0 ;;
    esac ;;
esac
exec /usr/bin/sha256sum "$@"
''')
    mock("tar",r'''
case "$FAULT" in
  unpack)
    if [ "$1" = -xzf ]; then echo unpack_failure >> "$EVENTS"; exit 23; fi ;;
  duplicate)
    if [ "$1" = --owner=0 ]; then
        /usr/bin/tar "$@" || exit 24
        "$REAL_PY" "$HOME/mutate.py" "$5" || exit 25
        echo duplicate_hook >> "$EVENTS"
        exit 0
    fi ;;
esac
exec /usr/bin/tar "$@"
''')
    # Only relative regular members in this synthetic archive. Place an earlier
    # conflicting summary before the genuine copy, so local tar sees the latter.
    (temp/'mutate.py').write_text('''
import copy,io,sys,tarfile
from pathlib import Path
p=Path(sys.argv[1])
with tarfile.open(fileobj=io.BytesIO(p.read_bytes()),mode="r:gz") as src, tarfile.open(p, "w:gz") as dst:
    for member in src:
        if member.name.endswith("stage3b0_r2_summary.json"):
            bad=copy.copy(member)
            payload=b'{"verdict":"3B0_R2_HOLD"}'
            bad.size=len(payload)
            dst.addfile(bad,io.BytesIO(payload))
        dst.addfile(member,src.extractfile(member) if member.isfile() else None)
''')
    base["FAULT"]='none'
    def export(name, fault='none', partial=False):
        target=run/('stage3b0_r2_partial_receipt.tgz' if partial else 'stage3b0_r2_receipt.tgz')
        if target.exists(): target.unlink()
        pre=snapshot(results)
        rc,out,calls=invoke('bundle-partial' if partial else 'bundle',FAULT=fault)
        issued=re.search(r'^BUNDLED(?:_PARTIAL)?.*?sha256=(\S+)',out,re.M)
        row=dict(case=name,rc=rc,success_label=bool(issued),artifact=target.exists(),
                 temp=tmp_archive.exists(),hooks=calls,source_unchanged=pre==snapshot(results))
        if issued: row.update(printed_sha_length=len(issued[1]),matches_hash=issued[1]==sha(target))
        if target.is_file():
            report, files=archive_report(target)
            row.update(report)
            with tarfile.open(target) as tf:
                regular=[m for m in tf if m.isfile()]
                row.update(regular_members=len(regular),summary_order=[
                    json.loads(tf.extractfile(m).read())['verdict'] for m in regular if m.name.endswith(summary.name)])
            if name=='summary_wrong_pressure':
                row['summary_half']=json.loads(files[summary.name])['details']['G3B0-R2-C']['nonzero_pinch_per_arm'][arm_id]['P_bar_W_half']
                row['receipt_half']=json.loads(files[arm_id+'/arm_receipt.json'])['P_bar_W_half']
        rows.append(row)
        print(name,rc,bool(issued),row.get('regular_members'),flush=True)
    export('normal_pass')
    revised={**suite[arm_id],'P_dwell':.8}
    hold=r2.evaluate_stage3b0_r2_suite({**suite,arm_id:revised})
    assert hold['verdict']=='3B0_R2_HOLD'
    arm.write_text(dump(revised));summary.write_text(dump(hold))
    export('normal_hold')
    arm.write_text(dump(suite[arm_id]))
    disagreement=json.loads(dump(pass_summary))
    disagreement['details']['G3B0-R2-C']['nonzero_pinch_per_arm'][arm_id]['P_bar_W_half']=0.
    summary.write_text(dump(disagreement))
    export('summary_wrong_pressure')
    summary.write_text(dump(pass_summary))
    arm.write_text(dump({**suite[arm_id],'per_disk_tail_active_coh_max':[1]+[0]*6}))
    export('nonzero_cohesion')
    arm.write_text(dump(suite[arm_id]))
    for fault in ('unpack','hash_fail','hash_fail_with_output','hash_short','duplicate'):
        export(fault,fault)
    export('partial_hash_error','hash_fail_with_output',True)
    impl=code/'scripts/coating_mpm_stage3b_r2.py'
    impl.write_bytes(impl.read_bytes()+b'\n')
    export('drift_partial',partial=True)
    export('drift_strict')
    gate('drift_start')
    Path("block_plus.json").write_text(json.dumps(dict(source='synthetic',production=0,real_scheduler_calls=0,cases=rows),indent=2)+'\n')
"""
exec(compile(setup+extra,'mock_probe','exec'))
