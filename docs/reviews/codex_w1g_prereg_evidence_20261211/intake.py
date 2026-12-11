from pathlib import Path
import zipfile,hashlib,json,subprocess,sys
base='afd05b6315a028ad68cbb7a9ecd34b26ff18227c'
tip='6c6c31245f3b8418aa6e5e4d5b4e321a74c7c9df'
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
assert outer=='22e8bb92b6c75c03fcd6557ee6a3bd1b2e513a2e40fd3fc21c4300ae400af4f4'
assert len(z.namelist())==len(set(z.namelist()))
def listing(n):return [r.split(maxsplit=1) for r in z.read(n).decode().splitlines() if r.strip()]
checks=listing('SHA256SUMS.txt')
assert all(sha(z.read(n))==v for v,n in checks)
patches=listing('PATCH_IDS.txt')
assert len(patches)==113 and [n for v,n in patches]==sorted(n for n in z.namelist() if n.startswith('patches/'))
assert all(pid(z.read(n))==v for v,n in patches)
assert src.stat().st_size==5518962 and len(checks)==797 and {n for v,n in checks}==set(z.namelist())-{"SHA256SUMS.txt"}
print("verified",outer,len(checks),len(patches),flush=True)
if not iso.exists():
    subprocess.run(['git','-c','safe.directory='+Path(sys.argv[2]).as_posix(),'clone','--quiet','--local','--shared','--no-checkout','--config','core.autocrlf=false',sys.argv[2],str(iso)],check=True)
    git('config','core.longpaths','true')
    git('checkout','--quiet','--detach',base)
if git('rev-parse','HEAD').strip().decode()==base:
    git('am','--3way','--quiet',data=b''.join(z.read(n).rstrip(b'\n')+b'\n\n' for v,n in patches))
stack=git('rev-list','--reverse',base+'..HEAD').decode().splitlines()
original=git('rev-list','--reverse',base+'..'+tip).decode().splitlines()
assert len(stack)==len(original)==113
summ=[]
for c,orig,(h,n) in zip(stack,original,patches):
    assert git('rev-parse',c+'^{tree}')==git('rev-parse',orig+'^{tree}'), c
    assert pid(git('show','--format=', '--binary',c))==h
    summ.append([c,orig,h])
files=[n for n in z.namelist() if n.startswith('files/')]
assert len(files)==682
assert all((iso/n[6:]).read_bytes()==z.read(n) for n in files)
record=dict(base=base,original=tip,applied=stack[-1],tree=git('rev-parse','HEAD^{tree}').decode().strip(),size=src.stat().st_size,sha256=outer,listed_checks=len(checks),zip_entries=len(z.namelist()),patch_ids=len(patches),matching_trees=len(stack),matching_files=len(files))
print(record)
Path('intake.json').write_text(json.dumps(dict(**record,stack_to_source_and_patch_id=summ),indent=2)+'\n',encoding='utf8')



