"""POSIX child with ordinary, broken, closed, and full nonblocking streams."""
import os,sys,subprocess as sp,json
env=dict(os.environ)
env.pop("PYTHONUNBUFFERED",None)
def invoke(args,mode,u,which):
    cmd=[sys.executable,"-B"]+(["-u"] if u else [])+["scripts/suyoung_3d_wave1h.py"]+args
    opts={"stdout":sp.PIPE,"stderr":sp.PIPE}
    fill=0
    if mode=="closed":
        mask={"out":"1>&-","err":"2>&-","both":"1>&- 2>&-"}[which]
        cmd=["bash","-c",'exec "$@" '+mask,"_",*cmd]
    if mode in ("full","broken"):
        r,w=os.pipe()
        if mode=="full":
            os.set_blocking(w,False)
            try:
                while True:fill+=os.write(w,b"X"*4096)
            except BlockingIOError:pass
        else:os.close(r)
        opts["std"+which]=w
    res=sp.run(cmd,env=env,timeout=20,**opts)
    if mode in ("full","broken"):os.close(w)
    if mode=="full":
        with os.fdopen(r,"rb") as pipe:count=len(pipe.read())-fill
    else:count=None
    raw=(res.stdout or b"")+(res.stderr or b"")
    if not raw:body="empty"
    elif raw.startswith(b"usage:"):body="usage"
    else:
        msg=json.loads(raw)
        body=(msg.get("step"),msg["status"],msg.get("rc"),msg.get("reason_codes"))
        assert b"CANARY" not in raw
    return res.returncode,body,count
for args,fd in [(["-h"],"out"),([],"out"),(["VERIFY_REUSE","-h"],"out"),
                (["--CANARY"],"err"),(["RUN_TAU2_16"],"err")]:
    for u in (False,True):
        for mode,which in [("normal",fd),("closed",fd),("broken",fd),("closed","both")]:
            rc,body,count=invoke(args,mode,u,which)
            if mode=="normal":assert body=="usage" and rc==(2 if fd=="err" else (0 if args else 1))
            elif which=="both":assert body=="empty" and rc==2
            else:assert rc==2 and body[:3]==("CLI","OUTPUT_WRITE_FAILED",2)
            print(args,mode,which,"-u" if u else "buf",rc,body)
for args,fd in [(["--help"],"out"),(["--bad"],"err"),(["--check-w1h"],"out")]:
    for u in (False,True):
        print(args,"nonblocking-full",fd,"-u" if u else "buf",invoke(args,"full",u,fd))
