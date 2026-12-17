"""Synthetic growth control, one child at a time. Lower the child's own soft limit only."""
import os,sys,resource
from pathlib import Path
sys.path.insert(0,"scripts")
import suyoung_3d_wave1h as h
import test_suyoung_3d_wave1h as t

def child(args,kw,levels):
    x=[]
    x.append(x)
    for _ in range(levels):x=[x,x]
    args[1]["synthetic"]=x
    soft,hard=resource.getrlimit(resource.RLIMIT_AS)
    now=int(Path("/proc/self/statm").read_text().split()[0])*os.sysconf("SC_PAGE_SIZE")
    limit=now+8*1024**2
    assert soft<0 or limit<=soft
    resource.setrlimit(resource.RLIMIT_AS,(limit,hard))
    try:
        y=h.evaluate_w1h_refine_12c_14c(*args,**kw)
    except MemoryError:
        y=None
    finally:
        resource.setrlimit(resource.RLIMIT_AS,(soft,hard))
    if y is None:print(levels,"MemoryError outside",flush=True)
    else:print(levels,y["mechanical_verdict"],y["tech_reasons"][:1],y["numbers_withheld"],flush=True)

if __name__=="__main__":
    with t.TestV08ApiEntryCopy()._cli_call(h) as (args,kw):
        print(h.WAVE1H_TOOL_VERSION,"extra AS 8 MiB",flush=True)
        for depth in (6,17):
            pid=os.fork()
            if not pid:
                child(args,kw,depth)
                os._exit(0)
            assert os.waitpid(pid,0)[1]==0
