"""Object-only comparison of the pinned test changes and the authorized paths."""
import subprocess, ast, hashlib, difflib, sys
sys.stdout.reconfigure(newline='\n')
def git(*a):
    return subprocess.check_output(["git",*a])
p="edc1aa0b21956c4629e62f7bcd8ebb11a7c2a586"
old="ce67ef778"
T="scripts/coating_mpm_stage3b0_r3.py"
U="scripts/test_coating_mpm_stage3b0_r3.py"
D="docs/reviews/coating_stage3b0_r3_run_20261216/"
R="docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md"
def blob(rev,path):
    return git("show",rev+":"+path)
locked="scripts/coating_mpm_stage3a.py scripts/coating_mpm_stage3b.py scripts/coating_mpm_impact_pilot.py scripts/coating_mpm_stage3b_r2.py scripts/coating_mpm_stage3b0_c0_diag.py docs/data/coating_stage3b0_r2_20261214 docs/data/coating_stage3b0_c0_diag_20261215 docs/reviews/coating_stage3b0_c0_diag_20261215 docs/reviews/coating_stage3b0_r2_run_20261213".split()+[R]
assert git("diff","--name-only",old,p,"--",*locked)==b""
print("locked diff 0",*locked,sep="\n")
for f in [T,U,"scripts/make_coating_stage3b0_r3_block.py",D+"r3_run.sh",D+"r3_block.txt",R]:
    print(f,hashlib.sha256(blob(p,f)).hexdigest())
print(git("diff","--numstat",old,p,"--",T,U,"scripts/make_coating_stage3b0_r3_block.py",D+"r3_run.sh",D+"r3_block.txt").decode())
def suite(r):
    src=blob(r,U).decode()
    return {x.name.split("_")[1]:(ast.dump(x),ast.get_source_segment(src,x) if x.name.startswith("test_86_") else "")
            for x in ast.walk(ast.parse(src)) if isinstance(x,ast.FunctionDef) and x.name.startswith("test_")}
prev=suite(old)
for tests,change,end in [("8c52c88a8","5e49b91a4","dc7c6889d"),("69ab47d69","1a4ef53de","a51bc0884"),("d1e7727d8","baaaf1084","aa6842c98"),("b610834ef","c473c8820","117be3532")]:
    git("merge-base","--is-ancestor",tests,change)
    git("merge-base","--is-ancestor",change,end)
    first,new=suite(tests),suite(end)
    def diff(a,b):return sorted(k for k in a.keys()&b.keys() if a[k][0]!=b[k][0])
    print(tests,change,end,"count",len(new),"added",sorted(new.keys()-prev.keys()),"lost",sorted(prev.keys()-new.keys()),"old changed",diff(prev,new),"since first",diff(first,new))
    if "86" in diff(first,new):
        print("\n".join(difflib.unified_diff(first["86"][1].splitlines(),new["86"][1].splitlines(),fromfile=tests,tofile=end,n=0,lineterm="")))
    prev=new
assert blob("117be3532",U)==blob(p,U)
