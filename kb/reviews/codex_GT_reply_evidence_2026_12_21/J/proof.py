"""GT-A. Listing failure during the third step in a synthetic positive case.
python3 -IB J/proof.py SOURCE. No real job records or external Git remotes."""
from pathlib import Path
import tempfile,os,hashlib,subprocess,sys,json,re
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/"tools/wad"))
import gb_relax_parent_proofs as pr
test=(root/'tools/wad/test_stage2_fetch_block_v2.sh').read_bytes()
assert hashlib.sha256(test).hexdigest().startswith('8f98a0ee3f02c47b')
doc=(root/'kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md').read_bytes()
assert hashlib.sha256(doc).hexdigest().startswith('f8a3aa188c375cd7')
prefix=test.decode().split("\nCASES=", 1)[0]
prefix=re.sub(r"^REPO=.*$", 'REPO="$GT_SOURCE"', prefix, flags=re.M)
prefix=prefix.replace("env -i HOME=","env -i GIT_ALLOW_PROTOCOL=file HOME=")
driver=r'''
for probe in clean ifs error partial zero fix_clean fix_ifs fix_error fix_partial fix_zero; do
 mk_case "$probe" gbrlx111 510111 || exit 31
 if [ "$probe" != clean ] && [ "$probe" != ifs ]; then
   cat > "$CUR/bin/find" <<'END'
#!/usr/bin/env bash
case "$*" in
 *'*.receipt'*'*.postcheck'*)
    echo fixture >> "$(dirname "$0")/hit"
    case "$(cat "$(dirname "$0")/op")" in
     partial) /usr/bin/find "$@" | head -n 1; exit 1 ;;
     error) exit 1 ;;
     zero) exit 0 ;;
    esac ;;
esac
exec /usr/bin/find "$@"
END
   chmod +x "$CUR/bin/find"
   echo "${probe#fix_}" > "$CUR/bin/op"
 fi
 b=$BLOCK
 case "$probe" in
  fix_*) a='    if not rows:'; z='    if sorted(w[0] for w in rows) != sorted(n for n in os.listdir(g) if n.endswith((".receipt", ".postcheck"))): die("binding_set_mismatch")'
         b=${BLOCK/"$a"/"$z"$'\n'"$a"}
         [ "$b" != "$BLOCK" ] || exit 50;;
 esac
 case "$probe" in ifs|fix_ifs) b="IFS=:"$'\n'"$b";; esac
 run_block "$b"
 rc=$?
 no_sref && untouched || exit 32
 hit=0; [ ! -f "$CUR/bin/hit" ] || hit=$(wc -l < "$CUR/bin/hit")
 if origin_unchanged; then has binding_set_mismatch || exit 51; echo "PROBE $probe $rc $hit stopped"; continue; fi
 git clone -q -b "$BR" "$CUR/origin.git" "$CUR/view" || exit 33
 mkdir -p "$SAMPLES/$probe"
 cp -r "$CUR/view/$RAWP/gbrlx111_510111" "$SAMPLES/$probe/" || exit 34
 echo "PROBE $probe $rc $hit pushed"
done
'''
class Reader:
 @staticmethod
 def _sha_file(file):
  return hashlib.sha256(Path(file).read_bytes()).hexdigest()
results={}
with tempfile.TemporaryDirectory() as tmp:
 samples=Path(tmp)/'samples'
 env=dict(PATH='/usr/local/bin:/usr/bin:/bin',LANG='C.UTF-8',HOME=tmp,TMPDIR=tmp,GT_SOURCE=str(root),SAMPLES=str(samples),GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL='/dev/null',GIT_ALLOW_PROTOCOL='file',PYTHONDONTWRITEBYTECODE='1',HF_HUB_OFFLINE='1',CUDA_VISIBLE_DEVICES='')
 p=subprocess.run(['bash','--noprofile','--norc','-s'],cwd=tmp,env=env,input=prefix+driver,capture_output=True,text=True,timeout=100)
 assert p.returncode==0,p.returncode
 for line in p.stdout.splitlines():
  if not line.startswith('PROBE '): continue
  _,key,rc,count,state=line.split()
  entry=results[key]={'rc':int(rc),'enumeration_stub_calls':int(count),'pushed':state=='pushed'}
  if state=='pushed':
   folder=samples/key/'gbrlx111_510111'
   rows=pr.check_redaction_folder(Reader,str(folder))
   pf=folder/'redaction_proof.txt'
   proofs=[x.split()[1] for x in pf.read_text().splitlines() if x.startswith('BOUND ')] if pf.exists() else []
   entry.update(receipts_or_postchecks=len(rows),bound_rows=len(proofs),rejected=sum(v.startswith('거부') for k,v in rows),proposed_exact_list_matches=sorted(proofs)==sorted(k for k,v in rows))
assert len(results)==10
for k in ['error','partial','zero']:
 assert results[k]['pushed'] and results[k]['rejected']>0 and not results['fix_'+k]['pushed']
for k in ['clean','ifs','fix_clean','fix_ifs']:
 assert results[k]['pushed'] and not results[k]['rejected']
print(json.dumps(results,indent=2))
