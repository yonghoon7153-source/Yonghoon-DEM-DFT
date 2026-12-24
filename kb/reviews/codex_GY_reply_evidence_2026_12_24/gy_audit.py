"""GY desk review. No ASE, no model, no job. Run with python -IB -X utf8 gy_audit.py.
Default: standalone using evidence excerpts. --snapshot PATH: validate raw Git bytes and
regenerate excerpts in memory. --repo PATH: use git cat-file without checkout. Add --tests
to rerun stock checks on an isolated 8-file temporary copy next to this script.
"""
import argparse, ast, hashlib, itertools as it, json, math, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parent
REV='bd1c70d1c3648ee762d0cc4f2d97edbb697118e2'
def filejson(name):
    return json.loads((BASE/name).read_text(encoding="utf-8"))
def get_input(args):
    pins=filejson("pins.json")
    data={}
    for path,p in pins.items():
        if args.repo:
            raw=subprocess.check_output(["git","-C",args.repo,"cat-file","blob",REV+":"+path])
        else:
            raw=(Path(args.snapshot)/path).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==p["sha256"], path
        assert hashlib.sha1(b"blob %d\0"%len(raw)+raw).hexdigest()==p["blob"], path
        data[path]=raw
    def pick(name):
        return next(raw.decode("utf-8") for path,raw in data.items() if path.endswith("/"+name))
    def extract(name,funcs):
        s=pick(name)
        out={n.name:ast.get_source_segment(s,n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef) and n.name in funcs}
        assert set(out)==set(funcs)
        return out
    def filt(file,ids,keys):
        return {r["id"]:{k:r[k] for k in keys if k in r} for r in json.loads(pick(file))["results"] if r["id"] in ids}
    facts={"card":json.loads(pick("agc_li_diffusion_estimand_2026_12_23.json"))["machine_checks"],
           "cells":json.loads(pick("cells_check.json")),
           "functions":{**extract("cells_check.py",["sublattices","card_lines","diff","hs_bounds","separated_factor"]),
                        **extract("adatom_diffusion.py",["pbc_xy_dist"]),**extract("match.py",["hnf2"])},
           "lic6":filt("diffusion.json",["lic6_0001_dft_scf","lic6_0001_uma"],["barrier_eV","endpoint_barrier_eV","effective_barrier_eV","rel_energies_eV"]),
           "vgcf":filt("vgcf_hbn_neb.json",["Li_on_graphene_2L","Li_in_gallery_1L1L","Li_in_gallery_2L2L"],["Ea_forward_eV"])}
    if args.tests:
        with tempfile.TemporaryDirectory(prefix="GY-replay-",dir=BASE) as td:
            for p,raw in data.items():
                dst=Path(td)/p
                dst.parent.mkdir(parents=True,exist_ok=True)
                dst.write_bytes(raw)
            script=next(Path(td).rglob("cells_check.py"))
            for flag in ["--selftest","--check"]:
                run=subprocess.run([sys.executable,"-IB","-X","utf8",str(script),flag],cwd=td,check=True,capture_output=True,encoding="utf8")
                print(flag,run.returncode,run.stdout.strip().splitlines()[-1],file=sys.stderr)
    return facts

def tests(d):
    ns={"np":np}
    for k,v in d["functions"].items():
        t=ast.parse(v)
        assert len(t.body)==1 and isinstance(t.body[0],ast.FunctionDef) and t.body[0].name==k
        exec(compile(t,"<pinned "+k+">","exec"),ns)
    card,cells=d["card"],d["cells"]
    results={}
    # Exact membership from a 2x2 basis, via numerator of row vector times inverse.
    def hkey(mat):
        (p,q),(r,s)=map(lambda row:map(int,row),mat)
        n=abs(p*s-q*r)
        h=math.gcd(q,s)
        a=n//h
        b,=[i for i in range(a) if (p-i*(q//h))%a==0 and (r-i*(s//h))%a==0]
        return a,b,h
    hnf={}
    for n in range(1,61):
        rows=ns["sublattices"](n)
        keys={hkey(m) for m in rows}
        assert len(rows)==len(keys)==sum(i for i in range(1,n+1) if n%i==0)
        assert all(a*h==n and 0<=b<a for a,b,h in keys)
        hnf[n]=keys
    # Independently cover all row lattices through index 10, no canonical basis required.
    brute={n:set() for n in range(1,11)}
    count=0
    for p,q,r,s in it.product(range(-10,11),repeat=4):
        n=abs(p*s-q*r)
        if n in brute:
            count+=1
            brute[n].add(hkey([[p,q],[r,s]]))
    assert all(brute[n]==hnf[n] for n in brute)
    old=len({hkey(m) for m in ns["hnf2"](3)})
    assert old==2 and len(hnf[3])==4
    results["01_hnf"]={"old3_unique":old,"new3":sorted(hnf[3]),"count_and_uniqueness_to":60,"brute_to":10,"bases":count}
    area=math.sqrt(3)*4.30**2/2
    corrected={}
    for name,rows in cells["contact_cells_uma"].items():
        x=rows[0]
        n=round(x["area_A2"]/area)
        assert abs(n*area-x["area_A2"])<=.051
        if name.startswith("LiC12"):
            corrected[name]=dict(nP=n,reported=x["atoms"],one_gallery_host=x["atoms"]-n)
    assert sorted(r["one_gallery_host"] for r in corrected.values())==[379,484]
    i3=cells["contact_cells_uma"]["LiC6|Li3Ag(111)"][0]
    results["02_count"]={"if_one_filled_gallery":corrected,"I3_outer_C_large":6*round(i3["area_A2"]/area),"I3_outer_C_small":24,"I3_planes":[i3["alloy_planes"],12]}
    assert results["02_count"]["I3_outer_C_large"]==78
    r=d["lic6"]
    a=r["lic6_0001_dft_scf"]
    e=a["rel_energies_eV"]
    uma=r["lic6_0001_uma"]["barrier_eV"]
    levels=[max(e)-e[0],max(e)-min(e)]
    assert [round(x,3) for x in levels]==[a["endpoint_barrier_eV"],a["effective_barrier_eV"]]
    tol=card["controls"]["lic6_surface_1_24_eV"]["tol"]
    verdicts=[abs(x-uma)<=tol for x in levels]
    assert verdicts==[True,False]
    results["03_history_not_a_new_test"]={"end_vs_min":list(map(lambda x:round(x,4),levels)),"errors": [round(abs(x-uma),4) for x in levels],"passes":verdicts,"old_vgcf":d["vgcf"]}
    A=8.6*np.array([[1.,0.],[.5,math.sqrt(3)/2]])
    f=np.array([.49,.25])
    old=ns["pbc_xy_dist"](f@A,[0,0],A)
    best,shift=min((float(np.linalg.norm((f-g)@A)),g) for g in it.product(range(-3,4),repeat=2))
    assert old>4>best
    results["04_MIC"]={"returned":round(float(old),6),"enumerated":round(best,6),"shift":shift,"cutoff":4}
    # Independent per-gram estimate of the nine mass-share cells using the stated constants.
    vc=[math.sqrt(3)*2.461**2*6.708/8,math.sqrt(3)*4.288**2*7.065/24,math.sqrt(3)*4.305**2*3.706/12]
    ag=[4.0857**3/4,3.17**3,6.404**3/4]
    for rat in (9,3,1):
        for i,st in enumerate(["start","mid","end"]):
            v1=ag[i]*.602214/107.868
            v2=rat/1.9*vc[i]/vc[0]
            F=v1/(v1+v2)
            M=(1+2*F)/(1-F)
            assert cells["silver_share"]["1:"+str(rat)][st]==dict(alloy_volume_share=round(F,3),separated_silver_factor=round(M,2))
    # Periodic, mutually disjoint crosses on a simple cubic lattice. Unit pitch.
    # Three w*w*L rods per cross. A straight test current in the x rod and its
    # matrix gap has no divergence, so Thomson's principle gives a rigorous lower bound.
    w,L,k=.24,.99,1e6
    f=3*w*w*L-2*w**3
    lower=w*w/(1-L+L/k)
    mx=ns["separated_factor"](f)
    hs=ns["hs_bounds"](1,k,f)
    assert lower>mx and hs[0]<lower<hs[1]
    nan=ns["hs_bounds"](float("nan"),1,.5)
    end=ns["hs_bounds"](1e-20,1,0)
    results["05_volume_HS"]={"verified_scenarios":9,"one_to_three":cells["silver_share"]["1:3"],"synthetic_cubic_noncontact":{"f":round(f,6),"lower_bound":round(lower,5),"Maxwell":round(mx,5),"HS_3D":list(map(lambda x:round(x,5),hs))},"nan_returned":any(math.isnan(v) for v in nan),"f0_extreme_contrast":list(end)}
    # Deliberately artificial energies, expressed as integer meV with phi in mV.
    def select(phi,plus,minus,mp,mm):
        qp,qm=plus+phi,minus-phi
        assert qp>=mp and qm>=mm
        return min(qp,qm),mp if qp<qm else mm if qm<qp else None
    samples=[]
    for phi in (0,20,40,60,72):
        qa,ma=select(phi,500,540,120,370)
        qb,mb=select(phi,750,870,240,490)
        samples.append([phi,qa-qb,None if ma is None or mb is None else ma-mb])
    assert [row[2] for row in samples]==[-120,None,130,None,-120]
    assert all(row[1]<=-100 for row in samples)
    omega={-1:120,0:0,1:100,2:-40}
    assert omega[0]<min(omega[-1],omega[1]) and omega[0]>omega[2]
    u=[300,320]
    ref=[310,140]
    assert abs(u[0]-ref[0])<50 and abs(min(u)-min(ref))>100
    results["06_synthetic_not_material_data"]={"rows_phi_mV_deltaQ_meV_deltaEm_meV":samples,"grand_energy_meV":omega,"alternative_paths_meV":{"toy_model":u,"toy_reference":ref}}
    def rank(vec):
        if any(i*l-j*k for (i,j),(k,l) in it.combinations(vec,2)): return 2
        return int(any(i or j for i,j in vec))
    assert rank([(1,1)])==1 and rank([(1,1),(1,-1)])==2
    assert max(rank(v) for v in [[(1,0)],[(0,1)]])==1
    results["07_synthetic_cycles"]={"diagonal_rank":1,"two_diagonals_rank":2,"two_diagonals_index":abs(-1-1),"unconnected_xy_max_rank":1}
    before={"machine_checks":card,"text":"500"}
    after=json.loads(json.dumps(before))
    after["text"]="777"
    after["machine_checks"]["order_min_eV"]=.55
    after["machine_checks"]["cost_cap_gpu_h"]["stage2"]=1
    assert ns["card_lines"](cells,before)==[] and ns["card_lines"](cells,after)==[]
    results["08_partial_check"]={"unchanged_check_for_mutated_synthetic_prose_order_and_stage2_cap":True}
    kT=8.617333262e-5*400
    results["09_budget_and_window"]={"if_all_four_relax_and_three_extra_scf_h":53*2.5+4*12,"stage2_cap_h":card["cost_cap_gpu_h"]["stage2"],"poisson_one_and_95_eV":[round(kT*math.log(1e3/n),5) for n in (1,-math.log(.05))]}
    return results

if __name__=="__main__":
    if not __debug__: raise SystemExit("Do not use -O")
    ap=argparse.ArgumentParser()
    g=ap.add_mutually_exclusive_group()
    g.add_argument("--snapshot")
    g.add_argument("--repo")
    ap.add_argument("--tests",action="store_true")
    ap.add_argument("--save-excerpts",action="store_true")
    opt=ap.parse_args()
    if opt.repo or opt.snapshot:
        evidence=get_input(opt)
        if opt.save_excerpts:
            with (BASE/"excerpts.json").open("x",encoding="utf8") as fd:
                json.dump(evidence,fd,ensure_ascii=False,indent=2)
        else:
            assert evidence==filejson("excerpts.json")
    else:
        if opt.tests or opt.save_excerpts: ap.error("Provide --repo or --snapshot")
        evidence=filejson("excerpts.json")
    print(json.dumps(tests(evidence),indent=2,ensure_ascii=False,allow_nan=False))
