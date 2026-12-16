import sys,types,pathlib
def start(f,d):
    d["__file__"]=f
    exec(compile(pathlib.Path(f).read_bytes(),f,"exec"),d)
sys.path.insert(0,"scripts")
n="suyoung_3d_wave1h"
m=sys.modules[n]=types.ModuleType(n)
start("scripts/"+n+".py",vars(m))
start("scripts/test_suyoung_3d_wave1h.py",globals())
