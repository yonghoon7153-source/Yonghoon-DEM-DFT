"""Run from the isolated checkout, local standard library, no state binaries."""
import codecs,hashlib,json,re,subprocess
from pathlib import Path
root=Path.cwd()
d=root/'docs/data/suyoung_3d_wave1f_20261211'; out=d/'return_402802/out'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def j(p):return json.loads(p.read_bytes())
def checks(p):
    rows=[r.split(maxsplit=1) for r in p.read_text(encoding='utf8').splitlines() if r.strip()]
    m={Path(n).as_posix():h for h,n in rows}
    assert len(m)==len(rows) and all(re.fullmatch('[0-9a-f]{64}',h) for h in m.values())
    return m
local=checks(d/'SHA256SUMS.txt'); source=checks(out/'SHA256SUMS')
allfiles=sorted(f for f in d.rglob('*') if f.is_file())
assert set(local)=={f.relative_to(d).as_posix() for f in allfiles}-{'SHA256SUMS.txt'}
assert all(sha(d/k)==v for k,v in local.items()) and len(local)==52
here={k:v for k,v in source.items() if not k.endswith('.npz')}
assert len(here)==38 and all(sha(out/k)==v for k,v in here.items()) and len(source)==47
extra={f.relative_to(out).as_posix() for f in out.rglob('*') if f.is_file()}-set(here)
assert extra=={'SHA256SUMS'} and not list(d.rglob('*.npz'))
outside=j(d/'npz_external_manifest.json')['files']
bring={Path(row.split()[0]).name:row.split()[1] for row in (d/'return_402802/BRING_BACK.txt').read_text(encoding='utf8').splitlines() if '.npz ' in row and not row.startswith('#')}
assert len(outside)==8 and set(bring)==set(outside)
runner=j(out/'wave1f_run_status.json')
boundary_fields=set('bc_fix_generation floor_bc lid_bc lid_control floor_plane_k floor_plane_box lid_slow_trigger_frac lid_slow_factor lid_servo_kp'.split())
digests={}
for name,asset in sorted(outside.items()):
    arm=Path(name).stem; rr=j(out/(arm+'.json')); rd=runner['arms'][arm]
    assert asset['sha256']==source[name]==bring[name]==rr['state_npz_sha256']==rd['state_npz_sha256']
    assert set(asset['bc_keys_checked'])==boundary_fields and not asset['bc_mismatches'] and asset['floor_penetration_ok'] is True
    assert all(k in rr for k in boundary_fields) and asset['z_floor_box']==rr['z_floor_box']
    digests[arm]=dict(digest=asset['sha256'],size=asset['bytes'],min_se_floor_dx=asset['z_min_se_minus_z_floor_dx'],min_am_floor_dx=asset['z_min_am_minus_z_floor_dx'])
missing=set(source)-set(here)-set(outside)
assert missing=={'w1f_gpu_bitcheck_legacy_8c_s101.npz'} and all(source[k]==j(out/(Path(k).stem+'.json'))['state_npz_sha256'] for k in missing)
pins=checks(out/'code_manifest.sha256')
expected_hashes=['76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de','3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22','e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a']
assert len(pins)==3 and set(pins.values())==set(expected_hashes) and all(sha(root/p.removeprefix('code/'))==val for p,val in pins.items())
frozen=sha(root/'scripts/suyoung_3d_wave1f.py')
assert frozen=='5f69e3a26345e9e5565ef5256740de697a06e5ea7ce3c59a4754aba1105b3a82'
def git(*args):return subprocess.check_output(['git','-c','safe.directory='+root.as_posix(),*args]).decode().strip()
prev='5da02741acfa39711976a4b89d0e892b73af4f8c';tip='ecbeedd092058c56158201773ac8a466df81c25b'
changed=git('diff','--name-status',prev,tip).splitlines()
assert all(line.startswith('A\t') and (line.split('\t')[1].startswith('docs/data/suyoung_3d_wave1f_20261211/') or line.split('\t')[1].startswith('docs/collab/agy_to_claude/') or line.split('\t')[1]=='docs/reviews/codex_w1f_res_request_20261211.md') for line in changed)
assert len(changed)==55
prior_e=next(v for v in Path('docs/data').glob('suyoung_3d_wave1e_*_20261208') if v.is_dir())
keep=[*map(lambda v:v.removeprefix('code/'),pins),'scripts/suyoung_3d_wave1f.py',str(prior_e.as_posix()),'CLAUDE.md','docs/reviews/findings.json','docs/session_20260923_progress.md','docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md']
assert all(git('rev-parse',prev+':'+k)==git('rev-parse',tip+':'+k) for k in keep)
# Count, do not reproduce, any sensitive literal. Allow declared software-version fields.
alias=j(next(out.glob('env*json')))['machine_alias']
pats={
  'email':r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}','windows_drive':r'(?i)\b[A-Z]:[\\/]',
  'home':r'(?i)(?:[\\/](?:h'+'ome|us'+'ers|ro'+'ot)[\\/]|~[\\/])',
  'ipv4':r'(?<![\w.])(?:[0-9]{1,3}\.){3}[0-9]{1,3}(?![\w.])',
  'network_login':r'(?i)(?:ss'+r'h'+r'://|https?://[^/\s]+:\d{2,5}|\b[A-Za-z0-9._-]+@(?:[A-Za-z0-9.-]+):)',
  'scope_escalation':r'(?i)"(?:physics_result|stage3_go|three_dimensional_go|contact_area_gated|z_alignment_tested)"\s*:\s*true',
  'local_alias':r'(?i)(?<![a-z0-9])'+re.escape(alias)+r'(?![a-z0-9])'}
hyg={k:{'files':0,'hits':0} for k in ['CR','BOM',*pats]}
badversions=[]
for f in allfiles:
    raw=f.read_bytes(); content=raw.decode('utf8')
    hits={'CR':raw.count(b'\r'),'BOM':int(raw.startswith(codecs.BOM_UTF8)),**{k:len(re.findall(v,content)) for k,v in pats.items()}}
    for k,n in hits.items():
        hyg[k]['hits']+=n;hyg[k]['files']+=int(n>0)
    if hits['ipv4']:badversions.extend(re.findall(pats['ipv4'],content))
print(json.dumps(dict(n_files=len(allfiles),checks52=len(local),out_non_npz=len(here),out_total=len(source),outside_list=len(outside),npz_sum_bytes=sum(v['size'] for v in digests.values()),external_m3=digests,legacy_unavailable=list(missing),npz_binary_read=False,
 original_tip=tip,new_paths=len(changed),all_changes_additions=True,wave1e_coating_shared_unchanged=True,producer_hashes=pins,frozen_sha=frozen,
 hygiene=hyg,file_names_with_machine_alias=sum(alias.lower() in f.name.lower() for f in allfiles),address_like_distinct=len(set(badversions)),declared_alias_in_environment=True,
 prereg_as_cited_exists=Path('docs/reviews/suyoung_3d_wave1f_20261209/preregistration.md').exists(),prereg_used=keep[-1]),indent=2))