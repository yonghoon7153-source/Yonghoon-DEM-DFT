"""Offline reproduction of unmodified chain and ESP selftests (no PySCF) under LF and CRLF."""
import sys,io,os,builtins,re,runpy,contextlib,json,tempfile
from pathlib import Path
from unittest.mock import patch
D=Path(__file__).resolve().parents[1];T=D/'snapshot/tools/zn'
sys.path.insert(0,str(T))
sys.modules['pyscf']=None
N=sys.argv[1]; style=sys.argv[2]
assert N in ('chain','esp') and style in ('lf','crlf')
L={'lf':'\n','crlf':'\r\n'}[style]
real=builtins.open
def modeopen(file,mode='r',*args,**kw):
    if 'b' not in mode and any(k in mode for k in 'wxa') and len(args)<4 and kw.get('newline') is None:kw['newline']=L
    return real(file,mode,*args,**kw)
def run():
    with contextlib.redirect_stdout(io.StringIO()) as b,patch.object(sys,'argv',['zn_'+N+'.py','--selftest']), patch.object(builtins,'open',modeopen):
        try:
            runpy.run_path(str(T/('zn_'+N+'.py')),run_name='__main__')
        except SystemExit as x:rc=x.code
        except Exception as x:
            rc=-1
            print(type(x).__name__,str(x))
    txt=b.getvalue()
    print(N,style,rc, txt.splitlines()[-1],flush=True)
    out=D/'out'/('test_'+N+'_'+style+'.txt')
    out.write_bytes(('Implicit text output newline='+style+', PySCF disabled, exit='+str(rc)+'\n'+txt).encode('utf8'))
    if style=='lf':assert rc==0
    elif N=='chain':assert rc==1 and '모으기: 전하' in txt
    else:assert rc==-1 and 'PICK.json' in txt
if __name__=='__main__':run()
