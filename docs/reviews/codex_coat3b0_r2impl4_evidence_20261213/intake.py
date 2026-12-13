from pathlib import Path
import zipfile,hashlib,json,subprocess,sys
base='afd05b6315a028ad68cbb7a9ecd34b26ff18227c'
tip='2ffe6fd1f67ac37b0df6d5d4a6bb6ba2ae553736'
iso=Path('iso').resolve()
def git(*args,data=None):
    result=subprocess.run(['git','-c','safe.directory='+iso.as_posix(),'-c','user.name=CODEX','-c','user.email=<>','-c','commit.gpgsign=false','-C',str(iso if iso.exists() else Path.cwd()),*args],input=data,capture_output=True)
    if result.returncode:
        print(result.stderr.decode(errors='ignore')[-600:])
        raise RuntimeError(args[0])
    return result.stdout
def pid(b):return git('patch-id','--stable',data=b).split()[0].decode()
def sha(b):return hashlib.sha256(b).hexdigest()
src=Path(sys.argv[1])
z=zipfile.ZipFile(src)
outer=sha(src.read_bytes())
assert outer=='9c8e049686fa693b9c14915e987f0bf673361bd185b5b9d3929b40f8cbba86cb'
assert len(z.namelist())==len(set(z.namelist()))
def listing(n):return [r.split(maxsplit=1) for r in z.read(n).decode().splitlines() if r.strip()]
checks=listing('SHA256SUMS.txt')
assert all(sha(z.read(n))==v for v,n in checks)
patches=listing('PATCH_IDS.txt')
assert len(patches)==163 and [n for v,n in patches]==sorted(n for n in z.namelist() if n.startswith('patches/'))
assert [x.split()[0] for x in git('patch-id','--stable',data=b''.join(z.read(n).rstrip(b'\n')+b'\n\n' for _,n in patches)).decode().splitlines()]==[v for v,n in patches]
assert src.stat().st_size==7452470 and len(checks)==1192 and {n for v,n in checks}==set(z.namelist())-{"SHA256SUMS.txt"}
print("verified",outer,len(checks),len(patches),flush=True)
if not iso.exists():
    subprocess.run(['git','-c','safe.directory='+Path(sys.argv[2]).as_posix(),'clone','--quiet','--local','--shared','--no-checkout','--config','core.autocrlf=false',sys.argv[2],str(iso)],check=True)
    git('config','core.longpaths','true')
    git('checkout','--quiet','--detach',base)
if git('rev-parse','HEAD').strip().decode()==base:
    git('am','--3way','--quiet',data=b''.join(z.read(n).rstrip(b'\n')+b'\n\n' for v,n in patches))
stack=git('rev-list','--reverse',base+'..HEAD').decode().splitlines()
original=git('rev-list','--reverse',base+'..'+tip).decode().splitlines()
assert len(stack)==len(original)==163
def trees(ref):
    return git('log','--reverse','--format=%T',base+'..'+ref).splitlines()
assert trees('HEAD')==trees(tip)
ids=git('patch-id','--stable',data=git('log','--reverse','--binary','-p','--format=commit %H',base+'..HEAD')).decode().splitlines()
assert [v.split()[0] for v in ids]==[h for h,n in patches]
summ=[[c,orig,h] for c,orig,(h,n) in zip(stack,original,patches)]
files=[n for n in z.namelist() if n.startswith('files/')]
assert len(files)==1027
assert all((iso/n[6:]).read_bytes()==z.read(n) for n in files)
record=dict(base=base,original=tip,applied=stack[-1],tree=git('rev-parse','HEAD^{tree}').decode().strip(),size=src.stat().st_size,sha256=outer,listed_checks=len(checks),zip_entries=len(z.namelist()),patch_ids=len(patches),matching_trees=len(stack),matching_files=len(files))
print(record)
Path('intake.json').write_text(json.dumps(dict(**record,stack_to_source_and_patch_id=summ),indent=2)+'\n',encoding='utf8')
