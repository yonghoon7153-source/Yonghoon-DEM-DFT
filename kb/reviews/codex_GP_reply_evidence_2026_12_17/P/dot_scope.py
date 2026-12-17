"""Check pinned input geometry and existing 010 rigid read bytes, without publishing any science values.
Usage: python3 -B P/dot_scope.py SOURCE, under both Python versions."""
import contextlib,hashlib,io,json,math,sys
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/"tools/wad"))
import gb_rigid_separation as g
sha=lambda bs:hashlib.sha256(bs).hexdigest()
assert sha(Path(g.__file__).read_bytes()).startswith("03c1f8d5ef7ef907")
inputs=root/"db/inputs"
rigid=root/"db/raw/dem_req03_gb_sep_010_398866"
expected=(rigid.with_name(rigid.name+"_read_2026_12_08")/"read_sealed_pbe.json").read_bytes()
dirs={"111":inputs/"dem_req03_gb_relax_2026_12_08/111_0.45","110":inputs/"dem_req03_gb_relax_2026_12_08/110_0.47","010r1":inputs/"dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1"}
def capture():
 out={}
 for name,r in dirs.items():
  results={}
  for f in sorted(r.glob("*.in")):
   els,xyz,cell=g._input_geom(str(f))
   geom=g.geometry(cell,[])
   area,norm_c=geom[:2]
   vol=abs(g._dot(cell[0],g._cross(cell[1],cell[2])))
   same_rmsd=g._rmsd(cell,xyz,xyz)
   assert same_rmsd==(0.,0.)
   results[f.name]=[area.hex(),norm_c.hex(),vol.hex(),g.kmesh(cell,25),same_rmsd]
  out[name]=dict(input_count=len(results),geometry_sha=sha(json.dumps(results,sort_keys=True).encode()))
 with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
  report=g.read(str(rigid),False)
 b=(json.dumps(report,ensure_ascii=False,indent=1,allow_nan=False)+"\n").encode()
 orig=json.loads(expected)
 after=json.loads(b)
 def count_diff(p,q):
  if type(p)!=type(q):return 1
  if isinstance(p,dict):return sum(count_diff(p[k],q[k]) if k in p and k in q else 1 for k in p.keys()|q.keys())
  if isinstance(p,list):return abs(len(p)-len(q))+sum(count_diff(a,b) for a,b in zip(p,q))
  return int(p!=q)
 def equal_gates(p,q):
  return {k:v.get("pass") for k,v in p.items()}=={k:v.get("pass") for k,v in q.items()}
 out['rigid010']=dict(read_byte_equal=b==expected,sha=sha(b),baseline_sha=sha(expected),
    different_sections={k:count_diff(orig[k],after[k]) for k in orig if orig[k]!=after[k]},
    different_gates=[k for k in orig["gates"] if orig["gates"][k]!=after["gates"][k]],
    gate_decisions_equal=equal_gates(orig["gates"],after["gates"]),verdict_equal=orig['verdict']==after['verdict'])
 return out
old=g._dot
actual=capture()
try:
 g._dot=lambda a,b:sum(x*y for x,y in zip(a,b))
 same_as_old=capture()==actual
finally:g._dot=old
from types import FunctionType
fit=g.uber_fit
try:
 g.uber_fit=FunctionType(fit.__code__,dict(fit.__globals__,sum=math.fsum),fit.__name__)
 fsum_fit_result=capture()['rigid010']
finally:g.uber_fit=fit
print(json.dumps(dict(python=sys.version.split()[0],records=actual,unchanged_from_builtin=same_as_old,fsum_fit_control=fsum_fit_result),indent=2))
