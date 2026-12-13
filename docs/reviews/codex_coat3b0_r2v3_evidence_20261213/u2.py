"""U2, adapted from previous V3. Scope: sealed receipts, prior diagnostic and current printed cells only."""
from decimal import Decimal as D
from pathlib import Path
import json, math, sys
base=Path(sys.argv[1])/"docs"
draft=(base/"reviews/coating_stage3b0_r2_prereg_draft_20261213.md").read_text(encoding="utf-8")
ev=base/"reviews/codex_coat3b0_res_r2_evidence_20261213"
def load(f): return json.loads(f.read_bytes())
def need(text,*tokens): assert all(t in text for t in tokens),[t for t in tokens if t not in text]
s0=draft.split("## 0.")[1].split("## 1.")[0]
s1=draft.split("### 1-2.")[1].split("## 2.")[0]
arms=[load(p) for p in sorted((base/"data/coating_stage3b0_20261213").glob("S3B0_*/arm_receipt.json"))]
assert len(arms)==7 and all(r["P_dwell"]==0 for r in arms)
assert all(r["per_disk_categories"]==["SEPARATED"]*7 for r in arms)
assert all((r["L_c_jn_total"]==0)==(r["theta_react_dwell_end_deg"]["eps"]==0) for r in arms)
r,=[r for r in arms if r["L_c_jn_total"]>0]
assert (r["cells"],r["seed"])==(24,202)
assert [i for i,x in enumerate(r["L_c_jn_per_disk"]) if x>0]==[3]
velocity=0.03*math.sqrt(1/(2*(1+.45)))
step=sum(math.ceil(t/r["dt_eff"]) for t in [(.585-.530)/velocity,1.])
sep=r["per_disk_separation"][3]
assert (step,sep["disk_id"],sep["separation_phase"],sep["separation_step"])==(9176,3,"RELEASE",10531)
lc=r["L_c_jn_per_disk"][3]
ang=r["theta_react_dwell_end_deg"]["eps"]
need(s0,"P_dwell = 0.000000","7/7 팔","6/7 팔","49/49",r["arm_id"],"#3",f"{step:,}",f"{sep['separation_step']:,}",f"{lc:.8f}",f"{ang:.5f}°","[추론]","한정한다")
d=load(ev/"diag12.json")
ids=d["pinched_ids"]
assert ids==[3,6] and [d["disk_support"][str(i)]["n_nodes"] for i in ids]==[11,14]
u=sum(d["u_el_release_start_per_disk"][i] for i in ids)
assert u==d["u_el_pinched"]
kin=d["ke_pinched"]
pct=100*kin/(kin+u)
cluster=100*d["ke_over_e_tot_release_start"]
h=d["blade_projection"]["HOLD_FREE"]
assert (h["steps"],h["n_jbn_positive"],h["max_jbn"])==(2226,0,0)
need(s1,"U_el > 1e-6","S_pinched","별개",f"{pct:.5f}%",f"{cluster:.2f}%",f"{100*d['dwell_second_half']['cv']:.4f}%","0 / 2,226","입증되지 않았다","문턱을 추가하지 않는다","창 최댓값","후반 평균","최종 걸음","정식 수렴 입증(또는 실패 판정)에 사용하지 않는다")
def row(c):
    line=next(t for t in s1.splitlines() if t.startswith("|") and f"Y044_{c}c_DT18_s202" in t)
    return [D(k.strip(' *'+chr(96))) for k in line.strip("|").split("|")[3:6]]
def rel(x,y):return 100*abs(x-y)/abs(y)
pairs={}
for name,x,y in zip(["P_bar_W","P_dwell","L_c_jn"],row(12),row(18)):
    value=rel(x,y)
    delta=D(".000005")
    possible=[rel(a,b) for a in (x-delta,x+delta) for b in (y-delta,y+delta)]
    ends=[min(possible),max(possible)]
    claimed={"P_bar_W":"2.26","P_dwell":"5.44","L_c_jn":"0.45"}[name]
    need(s1,claimed+"%",f"{x} → {y}")
    assert ends[0].quantize(D(".01"))<=D(claimed)<=ends[1].quantize(D(".01"))
    pairs[name]=dict(displayed_pair=[str(x),str(y)],recomputed_pct=float(value),
        rounded_two_places=str(value.quantize(D(".01"))),draft_pct=claimed,
        implied_pct_range=list(map(float,ends)))
tests=draft.split("## 4.")[1].split("## 5.")[0]
def test(k):return tests.split(f"{k}. **")[1].split(f"{k+1}. **")[0]
need(test(2),"단일","비축 대각 동일 반직선","실제 2방향","혼합","불일치","3창","비유한","ZERO_DENOMINATOR","rel_diff = None")
need(draft.split("### 3-1.")[1].split("### 3-2.")[0],"분모","ZERO_DENOMINATOR")
need(test(3),"y_b_end_snap = 0.4400","n_hold_free_jbn_pos","max_hold_free_jbn","HOLD_FREE","AM 분리로 날 무재접촉을 대체 판정하지 않음")
need(test(4),"_verify_finite_gl","m ± 8e-16","1 + 1e-13","1 + 2e-12","T_TOTAL_STAGE3B_R2","상호 오입력")
result=dict(scope="sealed JSON and text; no new integration",A01=dict(zero_load=7,zero_arc_and_angle=6,tail_separated=49,
    exception=dict(cells=24,seed=202,disk=3,dwell_end=step,arc=lc,angle_deg=ang,release_step=sep["separation_step"])),
    B03=dict(selected_KE_pct=pct,cluster_KE_pct=cluster,selected_ids=ids,hold_free=h,same_dt18=pairs,
    note="P_bar_W from printed cells rounds to 2.26%. Prior +/-0.000005 bounds also allow 2.25%. Full precision unknown."),
    R6_plan_only=[2,3,4])

import runpy, contextlib, io, hashlib
from unittest.mock import patch
q=pairs["P_bar_W"]
lo,hi=q["implied_pct_range"]
printed=q["recomputed_pct"]
assert q["rounded_two_places"]==q["draft_pct"]=="2.26"
need(s1, "약 2.26%",f"{lo:.3f}%–{hi:.3f}%",f"{printed:.3f}% → 2.26%","원정밀도 미확인")
prev=base/"reviews/codex_coat3b0_r2v2_evidence_20261213"
def replay(stem):
    old_script=prev/(stem+".py")
    buf=io.StringIO()
    captured={}
    def sink(path,data):
        assert str(path)=="v2.json" and not captured
        captured[str(path)]=data
        return len(data)
    with patch.object(Path,"write_bytes",sink),contextlib.redirect_stdout(buf):
        runpy.run_path(str(old_script),run_name="__main__")
    raw=(captured["v2.json"] if stem=="v2" else buf.getvalue().encode())
    expect=(prev/(stem+".json")).read_bytes()
    assert json.loads(raw)==json.loads(expect)
    return dict(semantic_equal=True,bytes_equal=raw==expect,script_sha256=hashlib.sha256(old_script.read_bytes()).hexdigest(),replayed_output_sha256=hashlib.sha256(raw).hexdigest()),json.loads(raw)
result["B02"],v=replay("v2")
result["B02"].update(baselines=len(v["ledger_checks"]),mutations=v["mutations"],schedules=len(v["r2_table"]))
result["R4"],r=replay("r4")
result["R4"].update(fp_max=r["fp_max"],step_totals=sorted(set(a["steps"] for a in r["arm_table"])),n_arms=len(r["arm_table"]),production_steps=0)
Path("u2.json").write_bytes((json.dumps(result,indent=2,allow_nan=False)+"\n").encode())
