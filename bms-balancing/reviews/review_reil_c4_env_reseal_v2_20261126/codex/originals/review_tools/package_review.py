"""Package review artifacts only; never execute/import received code."""
from pathlib import Path,PurePosixPath
import json,hashlib,zipfile,zlib,stat,datetime
R=Path(__file__).resolve().parents[1]
def sha(b): return hashlib.sha256(b).hexdigest()
def identity(p):
    b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
def write(name,data):
    p=R/name
    assert not p.exists(),str(p)
    p.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
    return p
intake=json.loads((R/'INTAKE_IDENTITIES.json').read_text(encoding='utf-8'))
ev=json.loads((R/'EVIDENCE_IDENTITIES.json').read_text(encoding='utf-8'))
verified=[]
for row in intake['source']+ev:
    p=R/'source'/row['path']; b=p.read_bytes()
    assert len(b)==row['bytes'] and sha(b)==row['sha256'],row['path']
    assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob']
    verified.append(row)
treebuf=b''
for row in sorted(ev,key=lambda x:PurePosixPath(x['path']).name.encode()):
    name=PurePosixPath(row['path']).name
    treebuf+=b'100644 '+name.encode()+b'\0'+bytes.fromhex(row['git_blob'])
tree=hashlib.sha1(b'tree '+str(len(treebuf)).encode()+b'\0'+treebuf).hexdigest()
assert tree=='6b29febe0afa950ec6ddd9d53a24dfdffc63fdda',tree
ap=Path(intake['attachment']['path'])
ab=ap.read_bytes()
assert len(ab)==intake['attachment']['bytes'] and sha(ab)==intake['attachment']['sha256']
assert ab==(R/'REQUEST_SEND_RECEIVED.txt').read_bytes()
audit=json.loads((R/'STATIC_AUDIT.json').read_text(encoding='utf-8'))
for row in audit['local_basis']:
    p=Path(row['path']); ident=identity(p)
    assert ident['bytes']==row['bytes'] and ident['sha256']==row['sha256']
rules=Path('C:/Users/Administrator/Downloads/REVIEW_RULES_CODEX_window.txt')
rulesb=rules.read_bytes()
(R/'REVIEW_RULES_RECEIVED.txt').write_bytes(rulesb)
v=json.loads((R/'VERDICT.json').read_text(encoding='utf-8'))
assert set(v)=={'request_id','reviewer','target_commit','verdict','independence_note','answers','findings','not_verified'}
assert [a['qid'] for a in v['answers']]==['Q6','Q7','Q8']
assert all(set(a)=={'qid','answer'} for a in v['answers'])
fkeys={'id','ref','blocking','severity','evidence','claim','min_fix','close_condition'}
assert all(set(f)==fkeys for f in v['findings'])
assert sum(f['blocking'] for f in v['findings'])==3
assert len(v['findings'])==5
assert v['verdict']=='REVISION_REQUIRED'
report=(R/'REVIEW_KO.txt').read_text(encoding='utf-8')
assert all(f['id'] in report for f in v['findings'])
write('SOURCE_PRESERVATION_AT_PACKAGE.json',{
 'kind':'REVIEW_RECEIVED_SOURCE_RECHECK','fixed_commit':v['target_commit'],
 'source_files_rehashed':len(verified),'evidence_tree':tree,'attachment':identity(ap),
 'prior_local_basis_rehashed':audit['local_basis'],'rules':identity(rules),
 'provided_program_execution':0,'provided_program_import':0,'tests':0,'precheck':0,
 'install_venv_pip_emit_check':0,'COMSOL':0,'repository_mutations':0,
 'scope':'44 received fixed-commit files and 5 selected existing local basis sources rehashed. Not a remote filesystem preservation or runtime audit.',
 'boundary':'After source/read-only metadata checks, before archive construction.'})
rootnames=['REVIEW_KO.txt','VERDICT.json','CODEX_REPLY_KO.txt','REQUEST_SEND_RECEIVED.txt','REVIEW_RULES_RECEIVED.txt',
 'INTAKE_IDENTITIES.json','EVIDENCE_IDENTITIES.json','STATIC_AUDIT.json','STATIC_AUDIT_TOOL_RETURN.json',
 'REVIEWER_PROCESS_NOTES.json','OFFICIAL_REFERENCES.json','CHECKER_V1_TO_V2.diff','REQUEST_V1_TO_V2.diff',
 'SOURCE_PRESERVATION_AT_PACKAGE.json']
paths=[R/n for n in rootnames]
for directory in ('source','basis','review_tools'):
    paths+=list((R/directory).rglob('*'))
paths=sorted([p for p in paths if p.is_file()],key=lambda p:p.relative_to(R).as_posix())
rows=[]
seen=set()
for p in paths:
    assert not p.is_symlink()
    n=p.relative_to(R).as_posix(); parts=PurePosixPath(n).parts
    assert not PurePosixPath(n).is_absolute() and '..' not in parts and '\\' not in n and ':' not in n
    assert n.casefold() not in seen
    seen.add(n.casefold())
    b=p.read_bytes();rows.append({'path':n,'bytes':len(b),'sha256':sha(b)})
manifest={'kind':'CODEX_STATIC_REVIEW_MANIFEST','request_id':v['request_id'],'reviewer':'CODEX',
 'target_commit':v['target_commit'],'payload_count':len(rows),'files':rows,
 'excluded':'Main ZIP, DELIVERY_RECEIPT.json and later PACKAGE_TOOL_RETURN.json are outside this manifest. Connector base64 capture is redundant with preserved raw files and is not included.',
 'execution_note':'Supplied Python files are evidence only; none were executed/imported. review_tools contains reviewer-authored metadata/packaging code only.'}
mp=write('PACKAGE_MANIFEST.json',manifest)
zp=R/'CODEX_REIL-C4ENV-RESEAL-v2_review.zip'
assert not zp.exists()
with zipfile.ZipFile(zp,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for p in paths+[mp]:z.write(p,p.relative_to(R).as_posix())
with zipfile.ZipFile(zp) as z:
    infos=z.infolist()
    assert len(infos)==len(rows)+1
    assert set(z.namelist())=={r['path'] for r in rows}|{'PACKAGE_MANIFEST.json'}
    assert len({n.casefold() for n in z.namelist()})==len(infos)
    byname={i.filename:i for i in infos}
    for row in rows+[{'path':'PACKAGE_MANIFEST.json','bytes':mp.stat().st_size,'sha256':sha(mp.read_bytes())}]:
        b=z.read(row['path']);i=byname[row['path']]
        assert len(b)==row['bytes'] and sha(b)==row['sha256'],row
        assert zlib.crc32(b)&0xffffffff==i.CRC
        assert not stat.S_ISLNK(i.external_attr>>16)
    assert z.testzip() is None
assert sha(ap.read_bytes())==intake['attachment']['sha256']
receipt={'kind':'CODEX_REIL_C4ENV_V2_STATIC_REVIEW_RECEIPT','recipient':None,
 'archive':identity(zp),'manifest':identity(mp),'payload_count':len(rows),'entries':len(rows)+1,
 'verification':'Exact member set, safe case-unique relative paths, decompressed size/SHA256, non-link metadata, independent CRC32 matched.',
 'fixed_source_files_matched':len(verified),'evidence_tree':tree,
 'decision':v['verdict'],'blocking_findings':3,'nonblocking_findings':2,
 'provided_program_execution':0,'provided_program_import':0,'tests':0,'precheck':0,
 'install_venv_pip_emit_check':0,'COMSOL':0,'repository_mutations':0,'external_send':0,
 'AGY_current_verdict_read':False,'actual_execution_authorized':False,
 'numeric_review_budget_seconds':None,'whole_review_elapsed_claim':None,
 'boundary':'After ZIP readback and attachment rehash; before this receipt write/readback and tool return.'}
rp=write('DELIVERY_RECEIPT.json',receipt)
assert json.loads(rp.read_text(encoding='utf-8'))==receipt
print(json.dumps({'kind':'CODEX_REIL_C4ENV_V2_REVIEW_PACKAGE_RETURN',
 'archive':identity(zp),'receipt':identity(rp),'payload_count':len(rows),'entries':len(rows)+1,
 'verdict':v['verdict'],'blocking_findings':3,'nonblocking_findings':2,
 'provided_program_execution':0,'precheck':0,'COMSOL':0,
 'boundary':'After review archive and receipt readback; before tool return and later serialization of this result.'},ensure_ascii=False,indent=2))

