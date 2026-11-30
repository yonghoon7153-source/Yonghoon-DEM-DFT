"""Own static evidence audit. Does not import or execute any received code."""
from pathlib import Path
import ast,hashlib,json,re,difflib,shutil
R=Path(__file__).resolve().parents[1]
S=R/'source/bms-balancing'; E=S/'evidence/reil_c4_env_reseal_v2_selftest_20261124'
OLD=Path('C:/Users/Administrator/Documents/Codex/2026-08-24/claude-14-gate-code-review-9qkx05-2/outputs/reil_c4_env_reseal_prereview_20261124')
def sha(b):return hashlib.sha256(b).hexdigest()
def ident(p):
    b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
out={'mode':'STATIC_READ_ONLY_OF_RECEIVED_PROGRAMS','provided_program_execution':0,'provided_program_import':0,'precheck':0,'tests':0,'installs':0,'COMSOL':0}
mapping={'checker_sha256':S/'scripts/reil_c4_env_reseal_check.py','runner_sha256':S/'scripts/reil_c4_env_reseal_run.py','harness_sha256':S/'scripts/reil_c4_env_reseal_harness.py','selftest_sha256':E/'selftest.py','mutation_proof_sha256':E/'mutation_proof.py','selftest_runner_sha256':E/'selftest_runner.py','mutation_proof_runner_sha256':E/'mutation_proof_runner.py'}
meta=[]
for name in ['selftest.meta.txt','mutation_proof.meta.txt','selftest_runner.meta.txt','mutation_proof_runner.meta.txt']:
    text=(E/name).read_text(encoding='utf-8');matches={}
    selected_mapping=dict(mapping)
    if name in ['selftest.meta.txt','mutation_proof.meta.txt']:
        # These checker runs predate the later runner-only T15 correction.
        # Compare their incidental runner hashes to the preserved run1 snapshots.
        for key,file in [('runner_sha256','run1_reil_c4_env_reseal_run.py'),('selftest_runner_sha256','run1_selftest_runner.py'),('mutation_proof_runner_sha256','run1_mutation_proof_runner.py')]:
            selected_mapping[key]=E/file
    for key,p in selected_mapping.items():
        m=re.search(r'^'+key+r': ([a-f0-9]{64})$',text,re.M)
        if m: matches[key]=(m[1]==sha(p.read_bytes()))
    assert all(matches.values()),(name,matches)
    meta.append({'file':name,'hash_matches':matches,'matched_files':{k:str(p.relative_to(R)) for k,p in selected_mapping.items() if k in matches},'submitted_rc':re.findall(r'^rc: (.+)$',text,re.M)})
out['final_metadata_links']=meta
logs=[]
for name in ['selftest','mutation_proof','selftest_runner','mutation_proof_runner','red','red_runner','dev1_mutation_proof_runner','run1_selftest_runner','run1_mutation_proof_runner']:
    lines=(E/(name+'.stdout.log')).read_text(encoding='utf-8').splitlines()
    err=E/(name+'.stderr.log')
    logs.append({'name':name,'pass_lines':sum(x.startswith('PASS ') for x in lines),'failure_lines':[x for x in lines if x.startswith('FAIL ')],'last_line':lines[-1] if lines else '', 'stderr_bytes':err.stat().st_size if err.exists() else None})
out['submitted_logs']=logs
out['parsed_without_execution']={}
for p in list((S/'scripts').glob('*.py'))+list(E.glob('*.py')):
    a=ast.parse(p.read_text(encoding='utf-8'))
    out['parsed_without_execution'][str(p.relative_to(R))]={'top_level_nodes':len(a.body)}
for oldrel,newrel,label in [('source/bms-balancing/scripts/reil_c4_env_reseal_check.py','scripts/reil_c4_env_reseal_check.py','CHECKER_V1_TO_V2.diff'),('source/bms-balancing/docs/REIL_C4_ENV_RESEAL_REQUEST_20261124.md','docs/REIL_C4_ENV_RESEAL_REQUEST_v2_20261124.md','REQUEST_V1_TO_V2.diff')]:
    op=OLD/oldrel;np=S/newrel
    diff=''.join(difflib.unified_diff(op.read_text(encoding='utf-8').splitlines(True),np.read_text(encoding='utf-8').splitlines(True),fromfile=oldrel,tofile=newrel))
    (R/label).write_text(diff,encoding='utf-8')
oct=OLD/'source/bms-balancing/evidence/reil_c4_env_20261013/00_runner.py'
diff=''.join(difflib.unified_diff(oct.read_text(encoding='utf-8').splitlines(True),mapping['runner_sha256'].read_text(encoding='utf-8').splitlines(True),'bms-balancing/evidence/reil_c4_env_20261013/00_runner.py','bms-balancing/scripts/reil_c4_env_reseal_run.py'))
submitted=(E/'runner_vs_oct.diff').read_text(encoding='utf-8')
# Some diff producers include timestamps/header conventions. Compare body explicitly.
out['runner_diff']={'submitted_bytes':(E/'runner_vs_oct.diff').stat().st_size,'submitted_sha256':sha((E/'runner_vs_oct.diff').read_bytes()),'body_equal':diff.splitlines()[2:]==submitted.splitlines()[2:]}
assert out['runner_diff']['body_equal']
copies=[('REVIEW_KO.txt','V1_REVIEW_KO.txt'),('REVIEW_DECISION.json','V1_REVIEW_DECISION.json'),('source/bms-balancing/scripts/reil_c4_env_reseal_check.py','V1_CHECKER.py.txt'),('source/bms-balancing/docs/REIL_C4_ENV_RESEAL_REQUEST_20261124.md','V1_REQUEST.md'),('source/bms-balancing/evidence/reil_c4_env_20261013/00_runner.py','OCTOBER_RUNNER.py.txt')]
b=R/'basis';b.mkdir(exist_ok=True);selected=[]
for rel,name in copies:
    p=OLD/rel;data=p.read_bytes();(b/name).write_bytes(data);selected.append(ident(p))
out['local_basis']=selected
out['scope']='Received logs and source bytes only; no independent historical runtime, remote OS, CA or installation audit.'
(R/'STATIC_AUDIT.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'final_metadata_links':'matched','logs':logs,'runner_diff':out['runner_diff'],'source_AST_parse_only':len(out['parsed_without_execution']),'prior_basis_copies':len(selected)},ensure_ascii=False,indent=2))
