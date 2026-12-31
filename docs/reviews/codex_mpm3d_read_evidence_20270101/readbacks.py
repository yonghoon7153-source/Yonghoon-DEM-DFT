"""Read-only controls. Units um and conductivity relative to the carrier."""
from pathlib import Path
import sys
import math
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import platform
import scipy
import hashlib
from importlib import metadata
import subprocess
import suyoung_3d_contact_area as A
import suyoung_3d_transport as T
dir0 = ROOT / "docs/data/suyoung_3d_transport_20261231"
print("DEVELOPMENT_DATA_ONLY physics_result=false")
print(platform.system(), platform.release().split("-")[0], platform.machine(),
      "Python",platform.python_version(),"NumPy",np.__version__,"SciPy",scipy.__version__,
      "Taichi",metadata.version("taichi"),subprocess.check_output(["git","--version"],text=True).strip())
for name in ("contact_area","transport","shear_dev","engine_v2"):
    for prefix in ("","test_"):
        p = ROOT / ("scripts/"+prefix+"suyoung_3d_"+name+".py")
        print(p.name,hashlib.sha256(p.read_bytes()).hexdigest())
print("areas_read.json",hashlib.sha256((ROOT / "docs/data/suyoung_3d_stage4_20261231/areas/areas_read.json").read_bytes()).hexdigest())

def evaluate(file):
    print(file.name,hashlib.sha256(file.read_bytes()).hexdigest())
    with np.load(file,allow_pickle=False) as data:
        kw = {k:data[k] for k in ('points_um','body','is_am','radius_um')}
        kw.update(sides_um=tuple(map(float,data['sides_um'])),cell_um=float(data['cell_um']),floor_um=0.0,lid_um=float(data['lid_um']))
    lengths=np.bincount(kw['body'])
    print("box",kw["sides_um"],kw["lid_um"],"cell",kw["cell_um"],
          "n(points)",len(kw["body"]),"point counts and frequencies",*[v.tolist() for v in np.unique(lengths,return_counts=True)])
    kw['made'] = np.vstack([A.directions(n) for n in lengths])
    results={}
    for gap in (.03,.05,.10):
        a=A.read(**kw,touch=gap)
        print("touch",gap,"coverage",a["coverage"],"areas",a["area_um2"],"back",a["left_behind"],"deep",a["deep_points"])
        rr={"coverage":a["coverage"],"SE-SE":a["area_um2"]["SE-SE"]}
        for kind,q in T.read(**kw,touch=gap,voxel=.5,axes="xyz" if gap==.05 else "z",contacts=a,carriers=("SE","AM") if gap==.05 else ("SE",))["carriers"].items():
            flow = {k:float(v) for k,v in q['answers'][0].items() if (k.startswith("f_") or k.startswith("steps")) and v is not None}
            flow["network"] = q["f_z_network"]
            print(kind,flow)
            rr.update({kind+"_"+k:x for k,x in flow.items() if k.startswith("f_") or k=="network"})
        results[gap]=rr
    return results

first,second=[evaluate(dir0 / n) for n in ("bed_held_300MPa.npz","bed_opened_50MPa_nothing_tied.npz")]
for gap,base in first.items():
    print("open/held",gap, {k:second[gap][k]/v for k,v in base.items() if v!=0 and k in second[gap]})
for name,rows in zip(("held","open"),(first,second)):
    print(name, "coverage pp difference with respect to touch=.05", [(q,100*(rows[q]["coverage"]-rows[.05]["coverage"])) for q in (.03,.10)])
