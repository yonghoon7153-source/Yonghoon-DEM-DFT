"""A synthetic filesystem. No external executables. All created files live under a temporary root.
Base sealed test sets are W.World's. These use EC-like geometry even for labels na_emc / na_fec.
Real structures are counted separately by logic.py. No actual result directory is used.
"""
from hg_common import *
class Box:
    def __init__(self,tmp):
        self.t=Path(tmp).resolve()
        # The official dummy installer writes a shell wrapper; here no process will execute it.
        with patch.object(Z,'fake_install',lambda p:str(self.t/'unused.mock')):
            self.w=w=W.World(str(self.t))
        self.d0=self.t/'jobs';self.d1=self.t/'more';self.ex=self.t/'add';self.alt=self.t/'alt'
        self.parts=[(w.S1,str(self.d0)),(w.S2,str(self.d1))]
        self.extras=[str(self.ex)]
        self.sites={}
        for s,d in self.parts:
            run=R.Run(s,d)
            for m in run.sp.values():
                for _ in range(5):
                    L=run.plan(m)
                    if not L:break
                    for x,lv in L:
                        n,t=run.text(x,lv)
                        self.write(Path(d),n,t,geom=lv in R.OPTS)
                else: raise AssertionError('mock generator did not finish')
        self.add_all()
    def pool(self,extras=None,reverse=False):
        return M.Pool(self.parts[::-1] if reverse else self.parts, self.extras if extras is None else [str(x) for x in extras])
    def add_all(self):
        for _ in range(6):
            p=self.pool(); L=M.build(p,None)
            if not L:return
            for _,x,lv in L:self.give(p,x,lv)
        raise AssertionError('synthetic list did not finish')
    def give(self,p,x,lv,d=None,**kw):
        if d is None:d=self.ex
        if M.FULL.get(lv):self.write(d,*p.first(x,lv))
        return self.write(d,*p.text(x,lv),**kw)
    def write(self,folder,n,t,geom=False,edit=None,**kw):
        d=folder/n; d.mkdir(parents=True,exist_ok=True)
        self.sites.setdefault(n,d)
        inp=n+'.inp';safe_write(d/inp,t)
        cf=deepcopy(F.look(n)); cf.update(kw);buf=io.StringIO()
        with contextlib.chdir(d),redirect_stdout(buf),patch.object(sys,'argv',['FAKE',inp]),patch.object(F,'look',lambda name:cf):
            rc=F.main()
        out=d/(n+'.out'); st=buf.getvalue(); st=edit(st) if edit is not None else st
        safe_write(out,st)
        # These are newly received, self-consistent bytes, not alterations after generation.
        rec={'state':('done' if not rc else 'failed'),'rc':rc,'out_sha256':sha(out),'code':'scf' if rc==55 else None}
        R.dump(str(d/'receipt.json'),rec)
        if geom and not rc:
            q=Z.parse_out(st);a=q['geom'] or q['geom_last']
            if a:safe_write(d/(n+'_final.xyz'),R.xyz_text(a,n))
        return d
    @contextmanager
    def change(self,n,*,missing=False,edit=None,**kw):
        d=self.sites[n];before={p:p.read_bytes() for p in d.iterdir() if p.is_file()}
        try:
            if missing:(d/'receipt.json').unlink()
            else:
                self.write(d.parent,n,(d/(n+'.inp')).read_text(encoding='ascii'),geom=n.split('.')[-1] in R.OPTS,edit=edit,**kw)
            yield d
        finally:
            for p,b in before.items():
                if not p.is_file() or p.read_bytes()!=b:p.write_bytes(b)
    def x(self,p,n):
        stem=n.split('.')[0]
        return next(x for x in p.starts[stem.split('__')[0]] if x['id']==stem)
    def run(self,mode='read',extras=None,build=None):
        output=io.StringIO()
        dest=self.t/'summary.json'
        dest.unlink(missing_ok=True)
        args=['red_read.py',mode]+[s+'='+d for s,d in self.parts]+['--extra']+[str(x) for x in (self.extras if extras is None else extras)]
        if mode=='read':args+=['--json',str(dest)]
        if build is not None:args+=['--build',str(build)]
        with patch.object(sys,'argv',args),redirect_stdout(output): rc=M.main()
        return rc,output.getvalue(),readj(dest) if dest.exists() else None
def proof(A):
    return dict(gates=gates(A),relevant=labels(A),blocked=A['막는_까닭'],pending={n:v for n,v in A['남은_잡'].items() if v})
def summary(z,case,n=None,extras=None,**more):
    rc,screen,A=z.run(extras=extras)
    if not A:raise AssertionError('synthetic reader did not return valid JSON')
    arg=proof(A)
    if n:
        r=A['구조마다'][n.split('__')[0]][n.split('.')[0]]
        arg.update(row=({k:v for k,v in r.items() if k!='곁'} if isinstance(r,dict) else r))
    lines=[a for a in screen.splitlines() if a.startswith('EC ↔ FEC (Na⁺)')]
    emit(case,rc=rc,**arg,**more,cli=lines)
    return A
@contextmanager
def world():
    ledger=Z.LEDGER
    try:
        with patch.dict(os.environ,{},clear=False), tempfile.TemporaryDirectory(prefix='HG-') as d:
            yield Box(d)
    finally:
        Z.LEDGER=ledger
if __name__=='__main__':
    with world() as z:
        A=summary(z,'control',row_count=len(z.sites))
        assert gates(A)==[True]*4 and ordered(labels(A)[0]) and not any(A['남은_잡'].values())
