"""Linux python3 -IB F/format_check.py SRC (markdown-it-py 3).
Use local temporary commit only. No remote, real-run data or driver.
"""
import hashlib,json,os,re,subprocess,sys,tempfile
from pathlib import Path
import markdown_it
md=markdown_it.MarkdownIt("commonmark")
def get(stub,i,h):
 s=next((Path(sys.argv[1])/"kb/projects").glob("dem_req03_"+stub+"*")).read_text()
 b=re.findall(r"^\x60\x60\x60bash\n(.*?)^\x60\x60\x60",s,re.S|re.M)[i]
 assert hashlib.sha256(b.encode()).hexdigest()[:16]==h
 return b
A=get("stage2_fetch_block",0,"b940f561ac8b974b").split('cat > "$TMP/rd.py" <<\'PY\' &&\n',1)[1].split('\nPY\n',1)[0]
T=get("theta_v1_kgy_block",1,"2f4e2bc8dea73e93").split("\nRX='",1)[1].split("'\nSJ=",1)[0]
peer="peer 192.0.\x60 2.8 \x60"
cases={
 "mail_autolink":"peer 192.0.2.<8@example.invalid>",
 "mail_autolink_user":"user synthetic<7@example.invalid>",
 "mail_plain":"peer 192.0.2.8@example.invalid",
 "mail_plain_user":"user synthetic7@example.invalid",
 "plain_control":"peer 192.0.2.8",
 "control_clean":"peer clean",
 "code_span":peer,
 "markup_201":"**Info**\n"*200+peer,
 "ref_base":"peer 192.0.[2].8\n\n> [2]: /x",
 "escaped_title":'peer 192.0.[2].8\n\n> [2]: /x "say \\"Hi\\""',
 "nested_title":'peer 192.0.[2].8\n\n> [2]: /x (say (Hi))',
 "escaped_title_user":'user synthetic[ac]ct\n\n> [ac]: /x "say \\"Hi\\""',
 "cr_definition":"peer 192.0.[2].8\n\n> [2]: /x\rend",
 "cr_view":peer+"\rreviewed                         ",
 "esc_view":peer+"\x1b[0m",
 "literal_ctrl":"echo \\x1b[0m",
}
out={"engine":markdown_it.__version__,"cases":{}}
def cmd(*args,ok=True):
 q=subprocess.run(args,capture_output=True)
 if ok and q.returncode:raise RuntimeError(q.stderr.decode()[-300:])
 return q.returncode,q.stdout.decode()
with tempfile.TemporaryDirectory() as t:
 os.environ.update(HOME=t,GIT_ALLOW_PROTOCOL="file",GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL="/dev/null",GIT_TERMINAL_PROMPT="0")
 os.chdir(t)
 g=Path(t)/"work"/"wt_gbth"
 g.mkdir(parents=True)
 (g.parent/"Yonghoon-DEM-DFT").symlink_to(g)
 def git(*args):return cmd("git","-C",str(g),*args)[1].strip()
 git("init","-q")
 for k,txt in cases.items():
  (g/k).mkdir()
  (g/k/"run.log").write_text(txt+"\n")
 git("add",".")
 git("-c","user.name=Test","-c","user.email=test@example.invalid","commit","-qm","Synthetic lines")
 rev=git("rev-parse","HEAD")
 for k,txt in cases.items():
  py=sys.executable,"-IB","-c"
  user="synthetic7" if k.startswith("mail_") else "syntheticacct"
  ar,_=cmd(*py,A,"check","gbrlx111_123",str(g/k),user,t,"syntheticnode",ok=False)
  ta=t,t,t,user,"syntheticnode","2001:db8::77",str(g/k)
  tr,_=cmd(*py,T,"scan",*ta,ok=False)
  assert ar in (0,1) and tr in (0,1)
  cmd(*py,A,"fmt",str(g/k),"gbrlx111_123",str(g/"fx"),str(Path(t)/"out"),rev,k)
  af=Path("out").read_text()
  count=int(Path("fmtn").read_text().split()[0])
  tf=cmd(*py,T,"fmt",*ta,rev,k)[1]
  acmd="\n".join(l.strip() for l in af.splitlines() if l.strip().startswith("gbv"))
  tcmd="\n".join(l.split("): ",1)[1] for l in tf.splitlines() if l.startswith("  보기 ("))
  def view(s):return cmd("bash","--noprofile","--norc","-c",s)[1] if s else ""
  av,tv=view(acmd),view(tcmd)
  def nums(x):
   ns=[int(p) for p in re.findall(r"run\.log:(\d+)",x)]
   return ns if len(ns)<10 else [ns[0],"...",ns[-1]]
  html=md.render(txt)
  seen=re.sub("<[^>]+>","",html).strip()
  if k=="markup_201":
   s=dict(input_recipe="**Info** + LF repeated 200 times then code_span + LF",rendered_last_line=seen.splitlines()[-1],stage2_view_lines=len(av.splitlines()),stage2_view_has_marker="peer" in av,theta_view_has_marker="peer" in tv)
  else:
   s=dict(source=txt,commonmark_html=html.strip(),display_inline=seen,stage2_view=av,theta_view=tv)
  if k=="cr_view":
   a,b=tv.rstrip("\n").split("\n")[-1].split("\r")
   s.update(theta_view_CR_overprint_model=(b+a[len(b):]).strip())
  s.update(test_account=user,stage2_rc=ar,stage2_count=count,stage2_printed=nums(af),theta_rc=tr,theta_printed=nums(tf))
  out["cases"][k]=s
print(json.dumps(out,ensure_ascii=True,indent=2))
