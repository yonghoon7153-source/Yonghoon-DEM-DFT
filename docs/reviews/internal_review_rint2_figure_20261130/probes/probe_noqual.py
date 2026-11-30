import sys, os, json, subprocess, tempfile, shutil, contextlib, io, re
WT = sys.argv[1]
sys.path.insert(0, os.path.join(WT, 'scripts'))
with contextlib.redirect_stdout(io.StringIO()):
    import test_rint2_current_density_figure as T
tmp = tempfile.mkdtemp(prefix='rv_noq_', dir=os.path.dirname(os.path.abspath(__file__)))
try:
    sdir, run, out = (os.path.join(tmp, x) for x in ('scripts', 'run', 'out'))
    for d in (sdir, run, out): os.makedirs(d)
    open(os.path.join(sdir, 'mpm_webapp_payload.py'), 'w', encoding='utf-8').write(T.FAKE_PAYLOAD % {'scripts': T.SCRIPTS, 'fc': T.FC, 'fcn': T.FC_N})
    tool = os.path.join(T.SCRIPTS, 'rint2_current_density_figure.py')
    for bed, extra in (('SBE', []), ('DBE', ['--fixture', 'FC'])):
        r = subprocess.run([sys.executable, tool, 'capture', '--bed', bed, '--channel', 'electronic', '--run-dir', run, '--out-dir', out,
                            '--payload-scripts-dir', sdir, '--no-qualify', '--', '--rj', '2000'] + extra, capture_output=True, text=True)
        print(bed, 'capture rc', r.returncode, r.stdout.strip()[-160:])
    r = subprocess.run([sys.executable, tool, 'figure', '--a', os.path.join(out, 'SBE_electronic'), '--b', os.path.join(out, 'DBE_electronic'),
                        '--out', os.path.join(out, 'fig')], capture_output=True, text=True)
    print('figure rc', r.returncode)
    cap = open(os.path.join(out, 'fig_caption.txt'), encoding='utf-8').read()
    svg = open(os.path.join(out, 'fig.svg'), encoding='utf-8').read()
    pj = json.load(open(os.path.join(out, 'SBE_electronic_payload.json'), encoding='utf-8'))
    fs = pj['mpm_metrics']['step3']['field_scale_e']
    for w in ('자격', 'not_run', '개발', 'qualif', 'no-qualify'):
        print(f'  {w!r}: caption {w in cap} · svg {w in svg} · field_scale (webapp reads) {w in json.dumps(fs, ensure_ascii=False)}')
    print('  record qualification:', pj['rint2_current_density']['electronic']['qualification'])
finally:
    shutil.rmtree(tmp, ignore_errors=True)
