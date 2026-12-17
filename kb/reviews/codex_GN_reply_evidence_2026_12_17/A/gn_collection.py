"""GN 95a8042ff collection. Linux: python3 -B A/gn_collection.py SOURCE.
Runs the pinned repository's own mock harness setup (temporary, local-only
Git, fake home, no network, no scheduler or GPU). Only the test cases below
are appended to that setup in memory. The tested collection fence stays intact.
"""
import json,sys,re,subprocess,hashlib,tempfile,os,shlex
from pathlib import Path
src=Path(sys.argv[1]).resolve()
doc=src/'kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md'
test=src/'tools/wad/test_stage2_fetch_block_v2.sh'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(test.read_bytes())=='c437d67cf13c45c7d2145d8cb46a15a6e82ebc46e66cfd90d27927d9d94e0b7b'
body=doc.read_text().split('\x60\x60\x60bash\n',1)[1].split('\x60\x60\x60',1)[0]
assert sha(body.encode())=='2c38bdfd6c5eb366ce94212b7dd2fcd06340ba793fea5d5ac4092683c5eb6aa0'
t=test.read_text().split('\nCASES=')[0]
t=re.sub(r'^REPO=.*$','REPO="$GN_SOURCE"',t,flags=re.M)
t=t.replace('env -i HOME=', 'env -i GIT_ALLOW_PROTOCOL=file HOME=')
t+=r'''
for name in normal tag ordinarytag forced_notags ipv6addr zone mapped filename_good address_version_extra punctuation upperhost version_plain version_qe ipv4ansi ipv4html ipv6file ipv6suffix ip6prefix ip6prefix110 ip6prefixr1 symlink_pp symlink_job symlink_upf missing_in missing_in_early tilde_pp relative_pp ppfake ppalias wrongupf changed_autocrlf changed_snapshot swap headmove hookedcommit orphan; do
    j=510111
    g=gbrlx111
    homecase=plain
    case "$name" in
      ip6prefix110) j=510110; g=gbrlx110 ;;
      ip6prefixr1) j=510113; g=gbrlx010r1 ;;
      symlink_job) homecase=rundir ;;
      ppfake) homecase=fakealias ;;
    esac
    mk_case "$name" "$g" "$j" "$homecase" || exit 5
    j0=$(JDOF)
    M=$CH/work/Yonghoon-DEM-DFT
    dst=$RAWP/$g'_'$j
    log=03_gb_relax.err
    [ "$g" = gbrlx010r1 ] && log=02_open_relax_r1.err
    e=$j0/$log
    o=$j0/03_gb_relax.out
    p=$j0/pseudo_local
    case "$name" in
      tag|ordinarytag|forced_notags)
        [ "$name" != ordinarytag ] && git -C "$M" config push.followTags true
        if [ "$name" = forced_notags ]; then XENV=(GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=push.followTags GIT_CONFIG_VALUE_0=false);fi
        git -C "$M" -c user.name=synthetic -c user.email=synthetic@example.invalid tag -a local-audit -m 'private test tag' HEAD || exit 8 ;;
      ipv6addr) echo 'tcp [2001:db8::7]:123' >>"$e";;
      zone) echo '[2001:db8::7%eth0]' >>"$e";;
      filename_good) echo note > "$j0/peer_192.0.2.8.log";;
      address_version_extra) echo 'Program PWSCF v.7.4.1 starts on 17 peer=192.0.2.8' >>"$o";fixrc "$j0/03_gb_relax.receipt";;
      mapped) echo '[::ffff:192.0.2.8]' >>"$e";;
      punctuation) echo '192.0.2.8.' >>"$e";;
      upperhost) echo IBBTESTLOGIN >>"$e";;
      version_plain) echo 'other v.192.0.2.8' >>"$e";;
      version_qe) echo 'Program PWSCF v.192.0.2.8 starts on 17' >>"$o";fixrc "$j0/03_gb_relax.receipt";;
      ipv4ansi) printf 'peer 192.0.\033[1m2.8\033[0m\n' >>"$e";;
      ipv4html) echo 'peer 192.0.<b>2.8</b>' >>"$e";;
      ipv6file) echo 'peer' >"$j0/2001:db8::7.csv";;
      ipv6suffix) echo 'see 2001:db8::7.conf' >>"$e";;
      ip6prefix*) echo 'peer=2001:db8::7.conf' >>"$e";;
      symlink_pp) chmod u+w "$p" && mv "$p" "$T/outside" && chmod u-w "$T/outside" && ln -s "$T/outside" "$p" && test -L "$p" || exit 10;;
      symlink_upf) chmod u+w "$p"; mv "$p/cl_pbe_v1.4.uspp.F.UPF" "$T/ppcopy"; ln -s "$T/ppcopy" "$p/cl_pbe_v1.4.uspp.F.UPF"; chmod u-w "$p"; test -L "$p/cl_pbe_v1.4.uspp.F.UPF" || exit 11;;
      missing_in) cp "$o" "$j0/99_extra.out";;
      missing_in_early) echo early > "$j0/99_extra.out";;
      tilde_pp) sed -i "s#$j0/#~/work/ibb_jobs/gbrlx111_510111/#g" "$o";fixrc "$j0/03_gb_relax.receipt";;
      relative_pp) sed -i "s#$j0/#./#g" "$o";fixrc "$j0/03_gb_relax.receipt";;
      ppfake) alt=$T/fa/b/home/work/ibb_jobs/gbrlx111_510111/pseudo_local; mkupf "$alt"; sed -i "s#$CHP/work/ibb_jobs/gbrlx111_510111/pseudo_local/#$alt/#" "$o";fixrc "$j0/03_gb_relax.receipt";;
      ppalias) alt=$T/pwhome2/work/ibb_jobs/gbrlx111_510111/pseudo_local; echo "$T/pwhome2" > "$CUR/mock/pwhome"; mkupf "$alt"; sed -i "s#$p/#$alt/#" "$o";fixrc "$j0/03_gb_relax.receipt";;
      wrongupf) sed -i 's/cl_pbe_v1.4.uspp.F.UPF/li_pbe_v1.4.uspp.F.UPF/' "$o";fixrc "$j0/03_gb_relax.receipt";;
      changed_autocrlf) git -C "$M" config core.autocrlf input; printf 'synthetic\r\n' >>"$e";;
      changed_snapshot) touch "$CUR/mock/swap_on_fetch";;
      swap) touch "$CUR/mock/swap_on_fetch" "$CUR/mock/swap_back";;
      headmove) touch "$CUR/mock/move_head";;
      hookedcommit) hook commit-msg 'echo altered >> "$1"';;
      orphan) sed -i '2i case " $* " in *" update-ref -d refs/gbfetch/"*) exit 1;; esac' "$CUR/bin/git";;
    esac
    run_block
    rc=$?
    push=0; tag=0; accepted=0; marker=0
    origin_unchanged || push=1
    if git --git-dir="$CUR/origin.git" show-ref --verify --quiet refs/tags/local-audit; then tag=1;fi
    if [ "$push" = 1 ]; then
      pushed_ok "$([ "$g" = gbrlx010r1 ] && echo 1 || echo 4)" >/dev/null && accepted=1
      if [ -e "$CUR/verify/$dst/2001:db8::7.csv" ] || grep -aREq '192[.]0[.]|2001:db8::7' "$CUR/verify/$dst"; then marker=1;fi
    fi
    refs=$(git -C "$M" for-each-ref --format='%(refname)' refs/gbfetch | wc -l)
    stage=$(grep -a '^== ' "$CUR/out.txt" | tail -1 | cut -c4-6)
    printf 'CASE %s %s %s %s %s %s %s %s\n' "$name" "$rc" "$push" "$tag" "$accepted" "$refs" "$stage" "$marker"
done
'''
with tempfile.TemporaryDirectory() as tmp:
 env=dict(PATH=os.environ['PATH'],HOME=tmp,TMPDIR=tmp,LANG='C.UTF-8',PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',GN_SOURCE=str(src),GIT_ALLOW_PROTOCOL='file',GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_NOSYSTEM='1',HF_HUB_OFFLINE='1',OPENBLAS_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
 run=subprocess.run(['bash','--noprofile','--norc','-s'],cwd=tmp,input=t,env=env,capture_output=True,text=True,errors="replace",timeout=240)
 if run.returncode:print(run.stderr[-800:],run.stdout[-250:],file=sys.stderr);raise SystemExit(run.returncode)
 rows={}
 for l in run.stdout.splitlines():
    if l.startswith('CASE '):
      _,n,rc,push,tag,ok,refs,phase,marker=l.split()
      rows[n]=dict(rc=int(rc),phase=phase,local_origin_changed=bool(int(push)),tag_at_local_origin=bool(int(tag)),harness_pushed_ok=bool(int(ok)),refs_left=int(refs),marker_in_name_or_content=bool(int(marker)))
 assert len(rows)==len(t.split("for name in normal ")[1].split("; do")[0].split())+1
 print(json.dumps({'block_sha256':sha(body.encode()),'harness_sha256':sha(test.read_bytes()),'cases':rows},indent=2,ensure_ascii=False))
