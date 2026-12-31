"""HG. Offline, synthetic-only tests. First argument = root of pinned source snapshot."""
import sys, os, io, re, math, hashlib, tempfile, json, contextlib, shutil, time
from pathlib import Path
from contextlib import contextmanager, redirect_stdout
from unittest.mock import patch
from copy import deepcopy
from collections import Counter
root=Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root/'tools'/'sib'))
import red_read as M
import red_orca as R
import red_list as L
import test_red_read as W
import fake_red as F
Z=M.Z
EV=M.EV
E='전자를_받는_전위'
B='끊기는_장벽'
U='점수'
H='보류'
OK='판정'
def emit(case, **kw):
    print(json.dumps(dict(case=case,**kw),ensure_ascii=False,allow_nan=False,sort_keys=True),flush=True)
def gates(A):
    C=A['대조']
    return [C['기준 분자']['ok'],*(C['기준 계산']['방법'][f]['ok'] for f in M.FUN),C['Li⁺ 의 FEC ↔ EC']['ok']]
def na_counts(A):
    return {k:dict(Counter(x[k][OK] for n,x in A['짝'].items() if n.startswith('na_'))) for k in (E,B,U)}
def labels(A,n='na_ec',q='na_fec'):
    j=A['짝'][n+' ↔ '+q]
    return [j[k][OK] for k in (E,B,U)]
def current(V):
    return [V[q][OK] for q in (E,B,U)]
def ordered(v):
    return v.startswith(('앞','뒤'))
def pair(a,b):
    return M.pair('a','b',{'a':a,'b':b},[])
def safe_write(path,s):
    path.write_text(s,encoding='utf-8',newline='\n')
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def readj(p):
    return json.loads(p.read_text(encoding='utf-8'))
def synthZ():
    return {m:{0:0.,-1:-(R.RULE["g0"][m]+R.RULE["g0_ref"])/EV} for m in M.G0}
def input_only(d):
    return [(W.BASE0, str(Path(d)/'MAIN_NONE')), (W.MORE0,str(Path(d)/'EXTRA_NONE'))]
