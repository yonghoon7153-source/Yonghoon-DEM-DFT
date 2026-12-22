"""Smallest inputs for the findings (one line each).  usage: python3 -B min_cases.py <repo root with scripts/>"""
# Written for the module as it was at commit 83ff3aa95: V7_TREE = a checkout of that commit (the paths of the reviewer's machine are taken out).
TREE=__import__('os').environ['V7_TREE']
import sys,csv,io
ROOT=sys.argv[1] if len(sys.argv)>1 else TREE
sys.path.insert(0,ROOT+'/scripts')
import req04_weak_boundary as wb, test_req04_weak_boundary as T
GO,HOLD,mk=T.GO,T.HOLD,T.make_run
def out(label,run):
    try: r=sorted(wb.handover_copies(run)) or 'no file'
    except wb.WeakBoundaryError as e: r='refused: '+str(e)[:90]
    print(f"{label:<88} {r}")
q=lambda **k:{"hold_2p5":dict(GO,**k),"hold_3p0":dict(HOLD)}
r0=mk()
print('[1] text = no handover, module:')
out("1a 2.5 hold S4_not_settled (N/A), 3.0 typed GO",mk(qual={"hold_2p5":dict(HOLD,handover="N/A",s4_settled="S4_not_settled"),"hold_3p0":dict(GO)}))
out("1b 2.5 W check fail (whole bed HOLD), 3.0 typed GO",mk(qual={"hold_2p5":dict(HOLD,s4_wcheck="fail"),"hold_3p0":dict(GO)}))
out("1c linear-80 radii, relative error 0.431, typed GO",mk(a_req=("0.005","0.1","0.35","0.07","0.12"),rule=lambda a,R:wb.linear80_radius_bins(a)))
out("1d F_rc of W 0.56 in a file that says W 0.11 (sigma x2.256)",r0._replace(bonds=tuple(b._replace(F_rc_nN=wb.critical_force_nN(b.a_used_um,"0.56")) for b in r0.bonds)))
out("1e a_req = 0 on every bond",r0._replace(bonds=tuple(b._replace(a_req_um="0") for b in r0.bonds)))
out("1f no bond in S3 at all",r0._replace(bonds=(),faces=tuple(f._replace(s3_class="pore_nbr") for f in r0.faces)))
out("1g W check 'pass' with components normal_na",mk(qual=q(s4_wcheck_components="normal_na")))
out("1h n_excluded_source 0 but reasons 'force_source:1'",mk(qual=q(exclusion_reasons="force_source:1")))
out("1i n_excluded_geom = nan / force_source = N/A",mk(qual=q(n_excluded_geom="nan",force_source="N/A")))
print('    text = GO, module:')
out("1j S4 increment written as the module's own zero '0.0'",mk(qual=q(frac_excluded_geom_S4_increment=wb.canon(0.0))))
print('    eligible cell typed HOLD without a reason:'); out("1k",mk(qual={"hold_2p5":dict(GO,handover="HOLD"),"hold_3p0":{}}))
print('[2] required sentence, same table, two readings')
f=lambda i,c:wb.Face(i,i,i+1,"0.322",("0","0","1"),("0","0","0"),"inner",c)
run=r0._replace(faces=(f(1,"pore_nbr"),f(2,"pore_nbr"),f(3,"bonded")),bonds=(wb.Bond(1,3,"0.25","0.25",wb.critical_force_nN("0.25","0.11")),))
for r in csv.DictReader(io.StringIO(wb.handover_copies(run)["hold_2p5"].table_csv.decode())):
    if (r['orient_bin'],r['population'])==('all','inner'): print('   ',r['rows'],'phi p10',r['phi_p10'][:5],'| sigma_face median',r['sigma_face_p50_MPa'][:5],'MPa')
