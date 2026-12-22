"""Attack 16: fill the required result sentence (L400) from one and the same table - what is left open?"""
# Written for the module as it was at commit 83ff3aa95: V7_TREE = a checkout of that commit (the paths of the reviewer's machine are taken out).
TREE=__import__('os').environ['V7_TREE']
import sys,csv,io
sys.path.insert(0,TREE+'/scripts')
import req04_weak_boundary as wb, test_req04_weak_boundary as T
# hand case: 3 inner faces of equal area; two without a bond, one with a 0.25 um bond (W 0.11)
f=lambda i,cls:wb.Face(i,i,i+1,"0.322",("0","0","1"),("0","0","0"),"inner",cls)
run=T.make_run()
run=run._replace(faces=(f(1,"pore_nbr"),f(2,"pore_nbr"),f(3,"bonded")),bonds=(wb.Bond(1,3,"0.25","0.25",wb.critical_force_nN("0.25","0.11")),))
t=list(csv.DictReader(io.StringIO(wb.handover_copies(run)["hold_2p5"].table_csv.decode())))
for r in t:
    if r['orient_bin']=='all' and r['population']=='inner':
        print(r['rows'],'| phi p10/p50/p90',r['phi_p10'],r['phi_p50'][:6],r['phi_p90'][:6],'| sigma median (count)',r['sigma_face_p50_MPa'][:6],'(area)',r['sigma_face_aw_p50_MPa'][:6],'MPa | unbonded',r['ub_pore_nbr_count_frac'][:5])
# median by count vs by area: one small bonded face, one big unbonded, one mid bonded
g=lambda i,A,cls:wb.Face(i,i,i+1,A,("0","0","1"),("0","0","0"),"inner",cls)
run=run._replace(faces=(g(1,"0.40","pore_nbr"),g(2,"0.10","bonded"),g(3,"0.10","bonded")),bonds=(wb.Bond(1,2,"0.1","0.1",wb.critical_force_nN("0.1","0.11")),wb.Bond(2,3,"0.15","0.15",wb.critical_force_nN("0.15","0.11"))))
t=list(csv.DictReader(io.StringIO(wb.handover_copies(run)["hold_2p5"].table_csv.decode())))
r=[r for r in t if r['orient_bin']=='all' and r['population']=='inner' and r['rows']=='all_faces'][0]
print('second case, all faces: sigma median by count',r['sigma_face_p50_MPa'][:6],'by area',r['sigma_face_aw_p50_MPa'],'MPa')
