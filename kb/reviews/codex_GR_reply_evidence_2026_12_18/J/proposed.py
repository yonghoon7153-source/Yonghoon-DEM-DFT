"""Counterfactual controls for the narrow regressions only; no changes to the source tree.
Only modifies a temporary copy and strings held in memory. Not a production patch."""
import json,sys,re,hashlib,tempfile,shutil,subprocess
from pathlib import Path
base_dir=Path(__file__).resolve().parents[1]
root=Path(sys.argv[1]).resolve()
A=base_dir/'A'
pre=json.loads((A/'extra.json').read_text())
def stats(z):
 return dict(rc=z['rc'],pushed=z['local_origin_changed'],marker=z['marker_in_name_or_content'])
with tempfile.TemporaryDirectory() as work:
 # Copy only staged review data. Never copy the user's repository.
 tmp=Path(work)/'scratch'
 for k in json.loads((base_dir/'target_pins.json').read_text()):
  (tmp/k).parent.mkdir(exist_ok=True,parents=True)
  shutil.copyfile(root/k,tmp/k)
 for name in ['db/inputs/dem_req03_gb_relax_2026_12_08','tools/lib','tools/wad']:
  shutil.copytree(root/name,tmp/name,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
 doc=tmp/'kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md'
 a=doc.read_text()
 p=a.split('\x60\x60\x60bash\n',1)[1].split('\x60\x60\x60',1)[0]
 h=hashlib.sha256(p.encode()).hexdigest()
 assert h==pre['block_sha256']
 x=a.replace('def inner(x, m):','EMS.append((1,2,1,1))\ndef inner(x, m):')
 x=x.replace('for z in (t, c, o):',r'''sview = TAG.sub(lambda m: " " if re.match(r"</?(?:br|td|th|tr)\b",m.group(),re.I) else "", CMT.sub("", a))
    for z in (t, c, o, sview):''')
 hh=hashlib.sha256(x.split('\x60\x60\x60bash\n',1)[1].split('\x60\x60\x60',1)[0].encode()).hexdigest()
 assert hh!=h
 doc.write_bytes(x.encode())
 for f in ('gr_collection.py','gr_extra.py'):
  (Path(work)/f).write_text((A/f).read_text().replace(h,hh))
 q=subprocess.run([sys.executable,'-IB',str(Path(work)/'gr_extra.py'),str(tmp)],capture_output=True)
 if q.returncode:raise RuntimeError(q.stderr[-700:],q.stdout[-300:])
 post=json.loads(q.stdout)
 res={'stage2':{k:{'baseline':stats(v),'extra_views':stats(post['cases'][k])} for k,v in pre['cases'].items()}}
body=(base_dir/'C/gr_c.py').read_text()
scope={}
exec(compile(body.split("report['collection']=")[0],"fixture","exec"),scope)
old=scope['collect']
# Narrow test, single-level balanced link address. For arbitrary depth prefer a parser.
proposed=old.replace('def views(t):',r'''STEPS += (
    lambda t: TAG.sub(lambda m: " " if re.match(r"</?(?:br|td|th|tr)\b",m.group(),re.I) else "",t),
    lambda t: re.sub(r"!?\[([^\[\]]*)\]\((?:[^()]|\([^()]*\))*\)",r"\1",t),
    lambda t: t.replace("~",""))
def views(t):''')
assert old!=proposed
res['theta']={}
for k,s in dict(line='111<br><b>192.0.</b>2.8',link='peer [192.0.](https://example.invalid/v(1))2.8',tilde='peer 192.0.~2.8~',normal='peer [ready](https://example.invalid/v(1))',clean='111<br><b>done</b>',home='~/run ~label~').items():
 res['theta'][k]={}
 for v,doc in [('baseline',old),('extra_views',proposed)]:
  scope['collect']=doc
  z=scope['collection'](k,s)
  res['theta'][k][v]=dict(rc=z['rc'],pushed=z['mock_push'],marker=z.get('extra_in_blob',False))
print(json.dumps(res,indent=2))
