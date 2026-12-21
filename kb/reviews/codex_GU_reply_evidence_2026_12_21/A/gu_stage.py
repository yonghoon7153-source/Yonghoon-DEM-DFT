"""GU / A. Only local, synthetic data. python3 -IB A/gu_stage.py SOURCE
SOURCE points to an LF copy of 7c8400ae7. Temporary Git remotes use files only.
Reuses only the definitions from the supplied test script. No scheduler or DFT.
"""
from pathlib import Path
import tempfile,os,hashlib,subprocess,sys,json,re
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/"tools/wad"))
import gb_relax_parent_proofs as pr
test=(root/'tools/wad/test_stage2_fetch_block_v2.sh').read_bytes()
assert hashlib.sha256(test).hexdigest().startswith('0928da86f9e7c7aa')
doc=(root/'kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md').read_bytes()
blocks=[hashlib.sha256(s).hexdigest() for s in re.findall(rb"^\x60\x60\x60bash\n(.*?)^\x60\x60\x60",doc,re.M|re.S)]
assert [s[:16] for s in blocks]==["b940f561ac8b974b","b0903319a929267e"]
prefix=test.decode().split("\nCASES=", 1)[0]
prefix=re.sub(r"^REPO=.*$", 'REPO="$GU_SOURCE"', prefix, flags=re.M)
prefix=prefix.replace("env -i HOME=","env -i GIT_ALLOW_PROTOCOL=file HOME=")
driver=r'''
for probe in normal normal110 normal_r1 ifs mixed_direct all_direct find_fail find_err0 find_dup find_zero find_short0 find_nonul count_fail before_one after_one after_one0 current_different_origin worktree_changed retry_retry retry_after_ack moved_input moved_unrelated compare_moved view_moved; do
  case "$probe" in
   normal110|mixed_direct) mk_case "$probe" gbrlx110 510110 ;;
   normal_r1) mk_case "$probe" gbrlx010r1 510113 ;;
   *) mk_case "$probe" gbrlx111 510111 ;;
  esac || exit 31
  g=$(JDOF); m=$(MAINR); dst=$RAWP/${CN}_$CJ
  b=$BLOCK
  case "$probe" in
   ifs) b="IFS=:"$'\n'"$b";;
   mixed_direct) early_crash "$g" 04_open_relax || exit 30 ;;
   all_direct) for phase in 01_rigid_d08p00 02_rigid_d10p00 03_gb_relax 04_open_relax; do early_crash "$g" "$phase" || exit 30; done ;;
   find_fail|find_err0|find_dup|find_zero) touch "$CUR/mock/$probe" ;;
   find_short0|find_nonul|count_fail)
      mv "$CUR/bin/find" "$CUR/bin/old_find"
      printf '%s\n' "$probe" > "$CUR/mock/list_op"
      cat > "$CUR/bin/find" <<'END'
#!/usr/bin/env bash
d=$(dirname "$0")
case "$(cat "$d/../mock/list_op") $*" in
  'find_short0 '*'*.receipt'*'*.postcheck'*) echo tick >> "$d/hit"; /usr/bin/find "$@" | head -z -n 1; exit 0 ;;
  'find_nonul '*'*.receipt'*'*.postcheck'*) echo tick >> "$d/hit"; /usr/bin/find "$@" | head -c -1; exit 0 ;;
  'count_fail '*'*.receipt') echo tick >> "$d/hit"; exit 1 ;;
esac
exec "$d/old_find" "$@"
END
      chmod +x "$CUR/bin/find";;
   before_one) printf '$d\n' > "$CUR/mock/bound_sed1" ;;
   after_one|after_one0)
      # Deterministic fault at the step-3 -> step-5 boundary. Nothing in
      # either pinned block has been edited. No access outside the fake run.
      mv "$CUR/bin/python3" "$CUR/bin/old_python3"
      printf '%s\n' "$probe" > "$CUR/mock/list_op"
      cat > "$CUR/bin/python3" <<'END'
#!/usr/bin/env bash
d=$(dirname "$0")
"$d/old_python3" "$@"; rc=$?
if [ "$rc" = 0 ] && [ "$3" = one ]; then
  echo tick >> "$d/hit"
  if [ "$(cat "$d/../mock/list_op")" = after_one ]; then sed -i '$d' "$7"; else : > "$7"; fi
fi
exit "$rc"
END
      chmod +x "$CUR/bin/python3";;
   view_moved) printf '<em>reference A</em>\n' > "$g/03_gb_relax.err" ;;
  esac
  run_block "$b"; rc=$?
  no_sref && untouched && no_push && remote_same || exit 32
  hit=$(cnt "$CUR/bin/hit")
  if [ "$rc" != 0 ]; then
    no_cref || exit 33
    last_stage "③" || exit 34
    if has "find · sort 끝 코드"; then why=find_rc; elif has "일대일이 아니다"; then why=membership; else exit 35; fi
    echo "STOP $probe $rc $hit $why"; continue
  fi
  collected_ok || exit 36
  before=$(origin_sha)
  c=$(cref_c)
  d=$(dgst)
  first=-1
  shown=na
  case "$probe" in
    current_different_origin)
      # New tip has no ancestor relationship but identical files.
      u=$(git --git-dir="$CUR/origin.git" rev-parse "$before^{tree}")
      tip=$(echo "new independent baseline" | git --git-dir="$CUR/origin.git" -c user.name=test -c user.email=test@example.invalid commit-tree "$u") || exit 38
      git --git-dir="$CUR/origin.git" update-ref "refs/heads/$BR" "$tip" "$before" || exit 39 ;;
    worktree_changed) printf 'new record\n' >> "$g/03_gb_relax.err" ;;
    retry_retry)
       touch "$CUR/mock/lsr_late"
       run_push; first=$?
       [ "$first" != 0 ] && no_push && remote_same && [ "$(cref_c)" = "$c" ] || exit 40
       mv "$CUR/mock/lsr_late" "$CUR/mock/off"
       origin_add kb/update.txt 'advance' || exit 41 ;;
    retry_after_ack)
       run_push; first=$?
       [ "$first" = 0 ] && no_cref || exit 42
       # Emulate an interruption between successful receive and ref cleanup.
       cref_set "$c" || exit 43 ;;
    moved_input) origin_add "$INP/111_0.45/SHA256SUMS" 'newly sealed provenance' || exit 44 ;;
    moved_unrelated) origin_add kb/update.txt 'advance' || exit 45 ;;
    compare_moved|view_moved)
       tr=$(tree_with "$c" "$dst/03_gb_relax.err" '<em>reference B</em>')
       different=$(ibbct "$tr" "$(cmsg "$c")" -p "$before") || exit 46
       cref_set "$different" || exit 47
       if [ "$probe" = view_moved ]; then
         listedx 03_gb_relax.err:1 || exit 48
         view_ok stale >/dev/null || :
         grep -q 'reference B' "$CUR/view.txt" || exit 49
         shown=B
         cref_set "$c" || exit 50
       fi ;;
  esac
  base=$(origin_sha)
  run_push; prc=$?
  last=$(origin_sha)
  if [ "$prc" != 0 ]; then
    [ "$base" = "$last" ] || exit 51
    echo "RETRY $probe $first $prc"; continue
  fi
  phas '✅ 회수 push 끝' && no_cref || exit 52
  git clone -q -b "$BR" "$CUR/origin.git" "$CUR/view" || exit 53
  git -C "$CUR/view" diff-tree --no-renames -r --name-only "$base" "$last" | awk -v d="$dst/" 'index($0,d) != 1 {exit 1}' || exit 54
  [ "$(git -C "$CUR/view" rev-parse "$last^")" = "$base" ] || exit 55
  d2=$(git -C "$CUR/view" ls-tree -r --full-tree "$last" -- "$dst" | sha256sum | cut -d' ' -f1)
  [ "$d" = "$d2" ] || exit 56
  anc=no; git -C "$CUR/view" merge-base --is-ancestor "$before" "$base" 2>/dev/null && anc=yes
  pin=no; cmp -s "$CUR/view/$INP/111_0.45/SHA256SUMS" "$REPO/$INP/111_0.45/SHA256SUMS" && pin=yes
  mkdir -p "$SAMPLES/$probe"; cp -r "$CUR/view/$dst" "$SAMPLES/$probe/" || exit 58
  echo "PUSH $probe $hit $first $anc $pin $shown"
done
'''
class Reader:
 @staticmethod
 def _sha_file(file):
  return hashlib.sha256(Path(file).read_bytes()).hexdigest()
results={}
with tempfile.TemporaryDirectory() as tmp:
 samples=Path(tmp)/'samples'
 env=dict(PATH='/usr/local/bin:/usr/bin:/bin',LANG='C.UTF-8',HOME=tmp,TMPDIR=tmp,GU_SOURCE=str(root),SAMPLES=str(samples),GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL='/dev/null',GIT_ALLOW_PROTOCOL='file',PYTHONDONTWRITEBYTECODE='1',HF_HUB_OFFLINE='1',CUDA_VISIBLE_DEVICES='',OPENBLAS_NUM_THREADS='1')
 p=subprocess.run(['bash','--noprofile','--norc','-s'],cwd=tmp,env=env,input=prefix+driver,capture_output=True,text=True,timeout=240)
 if p.returncode:
  print(p.stdout[-420:],p.stderr[-230:],file=sys.stderr)
  sys.exit(p.returncode)
 for line in p.stdout.splitlines():
  if not line.startswith(('STOP ','RETRY ','PUSH ')):continue
  op,key,*res=line.split()
  row=results[key]=dict(collection_push_attempts=0,collection_remote_unchanged=True)
  if op=='STOP':
   row.update(collection_rc=int(res[0]),injected_calls=int(res[1]),cause=res[2]);continue
  row.update(collection_rc=0)
  if op=='RETRY':
   row.update(first_push_rc=int(res[0]) if res[0]!='-1' else None,last_push_rc=int(res[1]),last_push_unchanged=True);continue
  hit,first,anc,pin,shown=res
  row.update(injected_calls=int(hit),first_push_rc=int(first) if first!='-1' else None,last_push_rc=0,folder_digest_preserved=True,last_parent_is_fetched_tip=True,last_commit_changes_outside_folder=0,parent_includes_original_base=anc=='yes',parent_retains_111_seal=pin=='yes')
  folder=next((samples/key).iterdir())
  rows=pr.check_redaction_folder(Reader,str(folder))
  pf=folder/'redaction_proof.txt'
  proofs=[x.split()[1] for x in pf.read_text().splitlines() if x.startswith('BOUND ')] if pf.exists() else []
  row.update(receipts_or_postchecks=len(rows),bound_rows=len(proofs),rejected=sum(v.startswith('거부') for k,v in rows))
  if shown!='na':
   row.update(displayed_version=shown,uploaded_version='A' if 'reference A' in (folder/'03_gb_relax.err').read_text() else 'other')
  if key=='count_fail':
   row.update(reports_zero_receipts='영수증 0 ' in next(folder.glob('collect_*.txt')).read_text())
print(json.dumps(dict(blocks=blocks,results=results),indent=2))
assert len(results)==24,len(results)
for k in ['find_fail','find_err0','find_zero','find_dup','find_short0','before_one']:assert results[k]['collection_rc']!=0,k
# GNU sort -z restores a missing delimiter at EOF, with all four names intact.
for k in ['normal','normal110','normal_r1','ifs','mixed_direct','all_direct','find_nonul']: assert not results[k]['rejected']
assert results['after_one']['rejected']==1 and results['after_one0']['rejected']==4
assert not results['current_different_origin']['parent_includes_original_base']
assert not results['moved_input']['parent_retains_111_seal']
assert results['count_fail']['reports_zero_receipts']
assert results['view_moved']['displayed_version']=='B' and results['view_moved']['uploaded_version']=='A'
