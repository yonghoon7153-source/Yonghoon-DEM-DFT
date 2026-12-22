"""Hand-made wrong implementations: does the whole test file (57 tests, document tests included) still pass?"""
# Written for the module as it was at commit 83ff3aa95: V7_TREE = a checkout of that commit (the paths of the reviewer's machine are taken out).
TREE=__import__('os').environ['V7_TREE']
import subprocess,sys,os,shutil
S=TREE; O=__import__('tempfile').mkdtemp()+'/mm'
src=open(S+'/scripts/req04_weak_boundary.py',encoding='utf-8').read()
M=[
("identity (control)",[]),
("P_op of the two holds swapped (2.5 <-> 3.0)",[('"hold_2p5": "2.5", "hold_3p0": "3.0"','"hold_2p5": "3.0", "hold_3p0": "2.5"')]),
("face copy: seed and P_fab swapped",[('        row = {c: run.keys.get(c, "") for c in COPY_COLUMNS[:6]}','        row = {c: run.keys.get(c, "") for c in COPY_COLUMNS[:6]}; row["seed"], row["P_fab_MPa"] = row["P_fab_MPa"], row["seed"]')]),
("table: seed and P_fab swapped",[('row = {c: run.keys.get(c, "") for c in RUN_KEYS}','row = {c: run.keys.get(c, "") for c in RUN_KEYS}; row["seed"], row["P_fab_MPa"] = row["P_fab_MPa"], row["seed"]')]),
("table: W_Jm2 always 0.56",[('row = {c: run.keys.get(c, "") for c in RUN_KEYS}','row = {c: run.keys.get(c, "") for c in RUN_KEYS}; row["W_Jm2"] = "0.56"')]),
("n_face_phi_gt1 counts phi <= 1",[('if r.phi > 1.0)','if r.phi <= 1.0)')]),
("n_face_multi_bond counts <= 1 bond",[('for r in use if len(r.bonds) > 1)','for r in use if len(r.bonds) <= 1)')]),
("n_face_bonded always 0",[('n_face_bonded=str(sum(1 for r in sel if r.bonds))','n_face_bonded="0"')]),
("q_flags always empty",[('out["q_flags"], out["qa_flags"] = ";".join(qf), ";".join(qaf)','out["q_flags"], out["qa_flags"] = "", ";".join(qaf)')]),
("comparison arm is never handed over",[('not in ("main", "comp_fixed025")','not in ("main",)')]),
("a clean run with nothing excluded is refused",[('if q.get("n_excluded_geom") != "0" and not q.get("exclusion_reasons"):','if not q.get("exclusion_reasons"):')]),
("bond list digest depends on bond order",[('for b in sorted(run.bonds)]\n    return hashlib','for b in run.bonds]\n    return hashlib')]),
("orientation edge 0.8652 instead of 0.866",[('Fraction(866, 1000)','Fraction(8652, 10000)')]),
("orientation edge 0.4995 instead of 0.5",[('z >= Fraction(1, 2)','z >= Fraction(4995, 10000)')]),
("same bond id on two faces accepted",[(' or len({b.bond_id for b in run.bonds}) != len(run.bonds)','')]),
("tie at a bin edge goes down",[('from bisect import bisect_right','from bisect import bisect_right, bisect_left'),('bisect_right(edges2, a * a)','bisect_left(edges2, a * a)')]),
("2 % limit strict (<)",[('if all(abs(x - a) <= eps * a','if all(abs(x - a) < eps * a')]),
("na_reason dropped from the table",[('na_reason=q.get("na_reason", "")','na_reason=""')]),
("reader does not check the header",[('if lines[0] != ",".join(COPY_COLUMNS) or lines[-1] != "":','if False:')]),
("boundary faces counted as inner in ub (row says boundary_row)",[('elif population == "boundary":','elif population == "XX":')]),
("phi_area_total from req radius",[('disks = [r.key * r.area for r in use]','disks = [sum((exact(b.a_req_um) ** 2 for b in r.bonds), Fraction(0)) for r in use]')]),
("sigma quantiles named wrongly (phi values under sigma)",[('("sigma_face", "_MPa", [r.sigma for r in use])','("sigma_face", "_MPa", [r.phi for r in use])')]),
("P_fab blank allowed",[('if not v and c not in _MAY_BE_BLANK:','if not v and c not in _MAY_BE_BLANK + ("P_fab_MPa",):')]),
("GO accepted when settled = prior_hold_unsettled",[('if q.get("s4_settled") != "yes":','if q.get("s4_settled") == "S4_not_settled":')]),
("GO accepted when force sign test = fail",[('if q.get("force_sign_test") != "pass":','if q.get("force_sign_test") == "na":')]),
("GO accepted for D2 and aux_zeta0",[('not in ("main", "comp_fixed025")','in ("D3",)')]),
("unknown W-check word accepted",[('if q.get("s4_wcheck") not in ("pass", "wcheck_na_breaks", "wcheck_no_pair"):','if q.get("s4_wcheck") in ("fail", "wcheck_normal_na", "wcheck_tech_hold"):')]),
("n_excluded_source blank/other accepted",[('if q.get("n_excluded_source") != "0":','if q.get("n_excluded_source") == "1":')]),
]
res=[]
for name,ed in M:
    c=src
    for a,b in ed:
        assert c.count(a)==1,(name,a,c.count(a)); c=c.replace(a,b)
    shutil.rmtree(O,ignore_errors=True); os.makedirs(O+'/scripts'); os.makedirs(O+'/docs')
    open(O+'/scripts/req04_weak_boundary.py','w',encoding='utf-8').write(c)
    for f in ('test_req04_weak_boundary.py','req03_trackb_bpm_mapping.py','req03_trackb_pellet_runner.py','req04_area_ratio.py'): shutil.copy(f'{S}/scripts/{f}',f'{O}/scripts/{f}')
    os.symlink(S+'/docs/reviews',O+'/docs/reviews')
    r=subprocess.run([sys.executable,'-B',O+'/scripts/test_req04_weak_boundary.py'],capture_output=True,text=True)
    print(('PASS all 57' if r.returncode==0 else 'caught     '),'|',name,'' if r.returncode==0 else '| '+' '.join(x.split()[1] for x in r.stderr.split('\n') if x.startswith(('FAIL:','ERROR:')))[:110],flush=True)
shutil.rmtree(O,ignore_errors=True)
