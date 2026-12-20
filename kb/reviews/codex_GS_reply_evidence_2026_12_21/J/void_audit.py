"""Offline generator and on-disk guard tests. Uses temporary synthetic runs only."""
from pathlib import Path
import tempfile, json, sys, re, subprocess, hashlib, shutil
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/"tools/wad"))
import theta_v1_kgy_pins as g
d=root/'kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md'
blocks=d.read_text(encoding='utf8')
runner=(root/g.RUNNER_REL).read_text(encoding='utf8')
actual=g.build(str(root))
name,seal=actual['voids'][0]
assert name=='gbthv1_20261218_091154' and len(actual['voids'])==1
assert seal=='a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e'
assert re.findall("^VOID='([^']*)'$",blocks,re.M)==[name+' '+seal]*3
led=(root/g.DECISIONS_REL).read_text(encoding='utf8')
decs=json.loads(led,object_pairs_hook=g._nodup)['decisions']
card=json.loads((root/g.CARD_REL).read_text(encoding='utf8'),object_pairs_hook=g._nodup)
key,=[k for k in card if k.startswith('⏩_개정_') and '무효_런' in card[k]]
did=card[key]['결정']
assert did=='D-2026-12-18-dem-req03-gb-theta-uma-amend5-v1-void-run'
assert [d['id'] for d in decs if name in str(d.get('statement')) and seal in str(d.get('statement'))]==[did]
out={'baseline':{'void_count':1,'blocks_equal':True,'decision':did,'key':key,'no_duplicate_json_keys':True},'generator':{},'mockguards':{}}
with tempfile.TemporaryDirectory() as t:
 tmp=Path(t)
 # Copy only files needed by the generator.
 for f in actual['code']+[g.CARD_REL,g.LEDGER_REL,g.GK_PINS_REL,g.DECISIONS_REL]+[g.SRC_REL+'/'+k for k in actual['ins']+['SHA256SUMS','manifest.json']]:
  (tmp/f).parent.mkdir(parents=True,exist_ok=True)
  if (root/f).is_file():shutil.copyfile(root/f,tmp/f)
 for case in ['empty_both','empty_card','seal_extra_char','name_extra_digit','second_uppercase','clean','proposed','other_proposed','void_id_missing','runner_changed','hash_mismatch_together','duplicate_id','duplicate_decision_field','active_prefix','list_swapped','inactive_card']:
  c=json.loads(json.dumps(card))
  amendment=c[key]
  ll=json.loads(led)
  row=next(x for x in ll['decisions'] if x.get('id')==did)
  r=runner
  h='b'*64
  if case.startswith("empty"):
   amendment["무효_런"]=[]
   if case=="empty_both":r=r.replace(name+" "+seal,"")
  if case=="seal_extra_char":row["statement"]=row["statement"].replace(seal,seal+"0")
  if case=="name_extra_digit":row["statement"]=row["statement"].replace(name,name+"0")
  if case=="second_uppercase":row["statement"]+=" "+"B"*64
  if case=='proposed':row['decision_state']='proposed'
  if case=='other_proposed':
   row['decision_state']='proposed'
   ll['decisions'].append(dict(row,id=did+'-other',decision_state='active'))
  if case=='void_id_missing':row['statement']=row['statement'].replace(name,'')
  if case=='runner_changed':r=r.replace(seal,h)
  if case=='hash_mismatch_together':
   amendment['무효_런']['봉인_sha256']=h
   r=r.replace(seal,h)
  if case=='duplicate_id':ll['decisions'].append(row)
  if case=='active_prefix':amendment['status']='active_pending'
  if case=='inactive_card':amendment['status']='proposed'
  if case=='list_swapped':
   second='gbthv1_20261219_000000'
   row['statement']+=' '+second+' '+h
   amendment['무효_런']=[{'id':name,'봉인_sha256':h},{'id':second,'봉인_sha256':seal}]
   r=r.replace(name+' '+seal,name+' '+h+'\n'+second+' '+seal)
  j=json.dumps(ll,ensure_ascii=False)
  if case=='duplicate_decision_field':
   s=json.dumps(row,ensure_ascii=False)
   j=j.replace(s,'{"decision_state":"proposed",'+s[1:])
  for path,data in [(g.DECISIONS_REL,j),(g.CARD_REL,json.dumps(c,ensure_ascii=False)),(g.RUNNER_REL,r)]:
   (tmp/path).write_bytes(data.encode())
  try:
   v=g.build(str(tmp))['voids']
   out['generator'][case]='accepted: '+str(len(v))
  except g.Refuse:out['generator'][case]='refused'
# Isolate shell guards, replacing only the known hash by the synthetic bytes' hash.
sample=b'mock-void\n'
hash0=hashlib.sha256(sample).hexdigest()
other='gbthv1_20261219_000000'
m=blocks.splitlines()
head='pgrep(){ return 1; }; tmux(){ return 1; }; say(){ :; }; SESSION=gbthv1; RUNS="$HOME/work/runs"\n'
doc=head+"VOID='"+name+' '+hash0+"'\ntrue "+'\n'.join(m[151:156]).rstrip(' \\')
rprog=head+"VOID_RUNS='"+name+' '+hash0+"'\n"+'\n'.join(re.search('^'+fn+r'\(\) \{.*?^\}',runner,re.M|re.S).group(0) for fn in ['void_seal','dup_ok'])+'\n'
for case in ['ok','wrong_sha','same_sha_elsewhere','other_seal','broken_link','still_running','missing_void_file','absent_void_folder','rc2_dangling_sidecar','rc2_sidecar','lost_new_seal_with_sidecar']:
 with tempfile.TemporaryDirectory() as tmp:
  runs=Path(tmp)/'work/runs'
  def make(folder,done=True):
   d=runs/folder
   (d/'out').mkdir(parents=True)
   if done:(d/'done.txt').write_text('RC=0\n')
   return d/'out/v1_uma_energies.json'
  make('gbthv1_20261218_090711').parents[1].joinpath('done.txt').write_text('RC=2\n')
  if case!='absent_void_folder':
   f=make(name)
   if case=='broken_link':f.symlink_to('missing')
   elif case!='missing_void_file':f.write_bytes(b'changed' if case=='wrong_sha' else sample)
  if case=='same_sha_elsewhere':make(other).write_bytes(sample)
  if case=='other_seal':make(other).write_bytes(b'other')
  if case=='still_running':make(other,False)
  if case.startswith("rc2_"):
   x=make(other)
   (x.parents[1]/'done.txt').write_text('RC=2 WALL_S=1\n')
   y=Path(str(x)+'.sha256')
   if case=='rc2_sidecar': y.write_text("orphan")
   else:y.symlink_to("missing")
  if case=='lost_new_seal_with_sidecar':
   x=make(other)
   Path(str(x)+'.sha256').write_text(hashlib.sha256(b'other').hexdigest()+'  '+x.name+'\n')
  def code(s):
   q=subprocess.run(['bash','--noprofile','--norc','-c',s],env={'HOME':tmp,'PATH':'/usr/bin:/bin'},capture_output=True)
   assert q.returncode in [0,1],q.stderr
   return q.returncode
  out['mockguards'][case]=[code(doc),code(rprog+'dup_ok check'),code(rprog+'dup_ok run')]
print(json.dumps(out,ensure_ascii=False,indent=2))
