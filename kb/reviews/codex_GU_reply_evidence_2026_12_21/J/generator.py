"""GU generator probes. Uses temporary synthetic runs only."""
from pathlib import Path
import tempfile, json, sys, re, subprocess, hashlib, shutil
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/"tools/wad"))
import theta_v1_kgy_pins as g
d=root/'kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md'
blocks=d.read_text(encoding='utf8')
runner=(root/g.RUNNER_REL).read_text(encoding="utf8") # only copied locally to test list consistency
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
out={'baseline':{'void_count':1,'blocks_equal':True,'decision':did,'key':key,'no_duplicate_json_keys':True},'generator':{}}
with tempfile.TemporaryDirectory() as t:
 tmp=Path(t)
 # Copy only files needed by the generator.
 for f in actual['code']+[g.CARD_REL,g.LEDGER_REL,g.GK_PINS_REL,g.DECISIONS_REL]+[g.SRC_REL+'/'+k for k in actual['ins']+['SHA256SUMS','manifest.json']]:
  (tmp/f).parent.mkdir(parents=True,exist_ok=True)
  if (root/f).is_file():shutil.copyfile(root/f,tmp/f)
 for case in ['adjacent_hash_char','comment_after_space','extra_bare','export_after','suffix_under','prefix_under','card_top_list','ledger_top_list','non_string','second_lowercase','dupe_hash','dupe_name','second_name','second_name_upper','name_attached','sha_attached','same_rows','uppercase_primary','empty_both','empty_card','seal_extra_char','name_extra_digit','second_uppercase','clean','proposed','other_proposed','void_id_missing','runner_changed','hash_mismatch_together','duplicate_id','duplicate_decision_field','active_prefix','list_swapped','inactive_card']:
  c=json.loads(json.dumps(card))
  amendment=c[key]
  ll=json.loads(led)
  row=next(x for x in ll['decisions'] if x.get('id')==did)
  r=runner
  h='b'*64
  if case=='non_string':row['statement']=['A']
  if case=='second_lowercase':row['statement']+=' '+h
  if case=='dupe_hash':row['statement']+=' '+seal
  if case=='dupe_name':row['statement']+=' '+name
  if case=='second_name':row['statement']+=' gbthv1_20261219_000000'
  if case=='second_name_upper':row['statement']+=' GBTHV1_20261219_000000'
  if case=='name_attached':row['statement']=row['statement'].replace(name,name+'a')
  if case=='sha_attached':row['statement']=row['statement'].replace(seal,seal+'Z')
  if case=='uppercase_primary':row['statement']=row['statement'].replace(seal,seal.upper())
  if case=='same_rows':amendment["무효_런"]=[amendment["무효_런"]]*2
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
  m0="VOID_RUNS='"+name+" "+seal+"'"
  if case=='suffix_under':row['statement']=row['statement'].replace(seal,seal+'_tail')
  if case=='prefix_under':row['statement']=row['statement'].replace(seal,'tag_'+seal)
  if case=='card_top_list':c=[]
  if case=='ledger_top_list':ll=[]
  if case in ['adjacent_hash_char','comment_after_space','extra_bare','export_after']:
   suffix=dict(adjacent_hash_char='#note',comment_after_space=' #note',extra_bare="\nVOID_RUNS='other'",export_after="\nexport VOID_RUNS='other'")[case]
   assert r.count(m0)==1
   r=r.replace(m0,m0+suffix)
   cmd=m0+suffix+'\nprintf %s "$VOID_RUNS"'
   out.setdefault("bash_assignment_matches",{})[case]=(subprocess.check_output(["bash","--noprofile","--norc","-c",cmd]).decode()==name+' '+seal)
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
  except Exception as e:out['generator'][case]='error: '+type(e).__name__
print(json.dumps(out,ensure_ascii=False,indent=2))
