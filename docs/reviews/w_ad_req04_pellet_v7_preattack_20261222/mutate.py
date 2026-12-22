"""Own mutation run (AST).  Each mutant = one change of scripts/req04_weak_boundary.py; tests without / with the document tests."""
# Written for the module as it was at commit 83ff3aa95: V7_TREE = a checkout of that commit (the paths of the reviewer's machine are taken out).
TREE=__import__('os').environ['V7_TREE']
import ast, copy, os, sys, subprocess, json, shutil, time
from concurrent.futures import ThreadPoolExecutor
SRC=TREE
OUT=__import__('tempfile').mkdtemp()
src=open(f'{SRC}/scripts/req04_weak_boundary.py',encoding='utf-8').read()
tree=ast.parse(src)
docstrings=set()
for n in ast.walk(tree):
    if isinstance(n,(ast.Module,ast.FunctionDef,ast.ClassDef)) and n.body and isinstance(n.body[0],ast.Expr) and isinstance(n.body[0].value,ast.Constant) and isinstance(n.body[0].value.value,str):
        docstrings.add(id(n.body[0].value))
nodes=list(ast.walk(tree))
idx={id(n):k for k,n in enumerate(nodes)}
muts=[]   # (node index, description, fn(newtree_nodes[k]) -> None)
def add(n,desc,fn): muts.append((idx[id(n)],f"L{getattr(n,'lineno','?')}: {desc}",fn))
CMP={ast.Lt:[ast.LtE,ast.GtE],ast.LtE:[ast.Lt,ast.Gt],ast.Gt:[ast.GtE,ast.LtE],ast.GtE:[ast.Gt,ast.Lt],ast.Eq:[ast.NotEq],ast.NotEq:[ast.Eq],ast.In:[ast.NotIn],ast.NotIn:[ast.In],ast.Is:[ast.IsNot],ast.IsNot:[ast.Is]}
BIN={ast.Add:[ast.Sub],ast.Sub:[ast.Add],ast.Mult:[ast.Div,ast.Add],ast.Div:[ast.Mult],ast.FloorDiv:[ast.Div],ast.Pow:[ast.Mult],ast.Mod:[]}
for n in nodes:
    if isinstance(n,ast.Compare):
        for j,op in enumerate(n.ops):
            for new in CMP.get(type(op),[]):
                add(n,f"{type(op).__name__}->{new.__name__} in `{ast.unparse(n)[:80]}`",(lambda j,new:(lambda m:m.ops.__setitem__(j,new())))(j,new))
    if isinstance(n,ast.BinOp):
        for new in BIN.get(type(n.op),[]):
            if isinstance(n.op,ast.Mod): continue
            add(n,f"{type(n.op).__name__}->{new.__name__} in `{ast.unparse(n)[:80]}`",(lambda new:(lambda m:setattr(m,'op',new())))(new))
    if isinstance(n,ast.BoolOp):
        new=ast.Or if isinstance(n.op,ast.And) else ast.And
        add(n,f"{type(n.op).__name__}->{new.__name__} in `{ast.unparse(n)[:80]}`",(lambda new:(lambda m:setattr(m,'op',new())))(new))
        for j in range(len(n.values)):
            add(n,f"drop operand {j} `{ast.unparse(n.values[j])[:60]}` of `{ast.unparse(n)[:60]}`",(lambda j:(lambda m:m.values.pop(j) if len(m.values)>2 else m.values.__setitem__(j,ast.Constant(isinstance(m.op,ast.And)))))(j))
    if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.Not):
        add(n,f"remove not in `{ast.unparse(n)[:80]}`",lambda m:setattr(m,'operand',ast.UnaryOp(ast.Not(),m.operand)))
    if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.USub):
        add(n,f"remove minus in `{ast.unparse(n)[:80]}`",lambda m:setattr(m,'op',ast.UAdd()))
    if isinstance(n,ast.Constant) and id(n) not in docstrings:
        v=n.value
        if isinstance(v,bool): add(n,f"{v}->{not v}",lambda m,v=v:setattr(m,'value',not v))
        elif isinstance(v,int):
            for d in (1,-1): add(n,f"const {v}->{v+d}",lambda m,v=v,d=d:setattr(m,'value',v+d))
        elif isinstance(v,float): add(n,f"const {v}->{v*1.01}",lambda m,v=v:setattr(m,'value',v*1.01))
        elif isinstance(v,str) and v: add(n,f"str {v[:40]!r}->X",lambda m,v=v:setattr(m,'value',v+'X'))
        elif v is None: add(n,"None->0",lambda m:setattr(m,'value',0))
    if isinstance(n,(ast.If,ast.While)):
        add(n,f"if->False `{ast.unparse(n.test)[:80]}`",lambda m:setattr(m,'test',ast.Constant(False)))
        if isinstance(n,ast.If): add(n,f"if->True `{ast.unparse(n.test)[:80]}`",lambda m:setattr(m,'test',ast.Constant(True)))
    if isinstance(n,ast.IfExp):
        def sw(m): m.body,m.orelse=m.orelse,m.body
        add(n,f"swap ifexp `{ast.unparse(n)[:80]}`",sw)
    if isinstance(n,ast.comprehension) and n.ifs:
        nn=n
        muts.append((idx[id(n)],f"L?: drop filter `{ast.unparse(n)[:80]}`",lambda m:setattr(m,'ifs',[])))
    if isinstance(n,ast.Call) and n.args:
        f=ast.unparse(n.func)
        if f in ('sorted','canon','abs','set','tuple','list','max','min','sum') and len(n.args)==1 and not n.keywords:
            repl={'sorted':'list','canon':'str','abs':'(lambda q: q)','max':'min','min':'max','sum':None,'set':'list','tuple':'list','list':'tuple'}[f]
            if repl: add(n,f"{f}->{repl} in `{ast.unparse(n)[:70]}`",lambda m,repl=repl:setattr(m,'func',ast.parse(repl,mode='eval').body))
        if f in ('max','min') and len(n.args)==2:
            add(n,f"{f}->{'min' if f=='max' else 'max'} in `{ast.unparse(n)[:70]}`",lambda m,f=f:setattr(m,'func',ast.Name('min' if f=='max' else 'max',ast.Load())))
    for field in ('body','orelse'):
        body=getattr(n,field,None)
        if isinstance(body,list) and not isinstance(n,(ast.Module,ast.ClassDef)):
            for j,s in enumerate(body):
                if isinstance(s,(ast.Raise,ast.Continue,ast.Break)) or (isinstance(s,ast.Expr) and not (isinstance(s.value,ast.Constant))) or isinstance(s,(ast.AugAssign,ast.Assign)):
                    add(n,f"delete L{s.lineno} `{ast.unparse(s)[:90]}`",(lambda field,j:(lambda m:getattr(m,field).__setitem__(j,ast.Pass())))(field,j))
print(len(muts),'mutants')
def one(k):
    i,desc,fn=muts[k]
    t=copy.deepcopy(tree); nl=list(ast.walk(t))
    try:
        fn(nl[i]); code=ast.unparse(ast.fix_missing_locations(t)); compile(code,'m','exec')
    except Exception as e: return k,desc,'INVALID '+repr(e)[:60]
    d=f'{OUT}/w/{k}'; os.makedirs(d+'/scripts',exist_ok=True)
    open(d+'/scripts/req04_weak_boundary.py','w',encoding='utf-8').write(code)
    for f in ('test_req04_weak_boundary.py','req03_trackb_bpm_mapping.py','req03_trackb_pellet_runner.py','req04_area_ratio.py'):
        os.symlink(f'{SRC}/scripts/{f}',f'{d}/scripts/{f}')
    os.makedirs(d+'/docs'); os.symlink(f'{SRC}/docs/reviews',d+'/docs/reviews')
    # tests import by path of the test file (symlink resolved) -> force our copy first
    drv=("import sys,unittest,pathlib;sys.dont_write_bytecode=True;sys.path.insert(0,%r);import req04_weak_boundary as w;assert w.__file__.startswith(%r),w.__file__;"
         "import importlib.util as u;s=u.spec_from_file_location('t',%r);t=u.module_from_spec(s);sys.modules['t']=t;s.loader.exec_module(t);assert t.wb is w;"
         "L=unittest.TestLoader();nodoc=len(sys.argv)<2;S=unittest.TestSuite(L.loadTestsFromTestCase(c) for n,c in vars(t).items() if isinstance(c,type) and issubclass(c,unittest.TestCase) and not(nodoc and n=='TestRegistrationText'));"
         "r=unittest.TextTestRunner(verbosity=0,failfast=True,stream=open('/dev/null','w')).run(S);sys.exit(0 if r.wasSuccessful() else 1)")%(d+'/scripts',d,f'{SRC}/scripts/test_req04_weak_boundary.py')
    try:
        r=subprocess.run([sys.executable,'-B','-c',drv],capture_output=True,timeout=60)
        res='SURVIVED' if r.returncode==0 else 'killed'
        if res=='SURVIVED':
            r2=subprocess.run([sys.executable,'-B','-c',drv,'doc'],capture_output=True,timeout=60)
            res='SURVIVED(all)' if r2.returncode==0 else 'SURVIVED(killed only by doc tests)'
    except subprocess.TimeoutExpired: res='killed(timeout)'
    shutil.rmtree(d,ignore_errors=True)
    return k,desc,res
if __name__=='__main__':
    shutil.rmtree(OUT+'/w',ignore_errors=True)
    t0=time.time()
    with ThreadPoolExecutor(int(sys.argv[1])) as ex: rs=list(ex.map(one,range(len(muts))))
    json.dump(rs,open(OUT+'/results.json','w'),ensure_ascii=False,indent=0)
    from collections import Counter
    print(Counter(r[2].split(' ')[0] if r[2].startswith('INVALID') else r[2] for r in rs), round(time.time()-t0),'s')
    for r in rs:
        if r[2].startswith('SURV'): print(r[2],'|',r[1])
