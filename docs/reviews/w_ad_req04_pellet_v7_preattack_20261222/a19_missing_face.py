# Written for the module as it was at commit 83ff3aa95: V7_TREE = a checkout of that commit (the paths of the reviewer's machine are taken out).
TREE=__import__('os').environ['V7_TREE']
import sys,csv,io,numpy as np
sys.path.insert(0,TREE+'/scripts')
import req04_weak_boundary as wb, test_req04_weak_boundary as T, req04_area_ratio as ar
f=lambda i,cls:wb.Face(i,i,i+1,"0.322",("0","0","1"),("0","0","0"),"inner",cls)
b=(wb.Bond(1,2,"0.2","0.2",wb.critical_force_nN("0.2","0.11")),)
base=T.make_run()
for name,faces in (("both faces",(f(1,"pore_nbr"),f(2,"bonded"))),("the unbonded face never got into the list",(f(2,"bonded"),))):
    r=base._replace(faces=faces,bonds=b); c=wb.handover_copies(r)["hold_2p5"]
    t=[x for x in csv.DictReader(io.StringIO(c.table_csv.decode())) if x['orient_bin']=='all' and x['population']=='inner' and x['rows']=='all_faces'][0]
    print(name,'-> files made | phi p10',t['phi_p10'][:6],'| unbonded share',t['ub_pore_nbr_count_frac'],'| n_face',t['n_face'])
# is there a check that needs only the copy?  closed cell: sum over the faces of one particle of A*n = 0
rng=np.random.default_rng(1); L=6.0; zhi=8.0; n=300
pos=np.column_stack([rng.uniform(0,L,n),rng.uniform(0,L,n),rng.uniform(.3,zhi-.3,n)])
t=ar.tessellate(pos,L,L,0.0,zhi,margin=3.0); S=np.zeros((n,3)); tot=np.zeros(n)
for (i,j),fc in t['faces'].items():
    d=pos[j]-pos[i]; best=None
    for sx in(-1,0,1):
        for sy in(-1,0,1):
            v=d+np.array([sx*L,sy*L,0]); 
            if abs(np.linalg.norm(v)-fc['dist'])<1e-9: best=v/fc['dist']
    S[i]+=fc['area']*best; S[j]-=fc['area']*best; tot[i]+=fc['area']; tot[j]+=fc['area']
inn=~t['boundary_cell']; rel=np.linalg.norm(S,axis=1)[inn]/tot[inn]
print('inner cells',inn.sum(),'max |sum A n| / sum A =','%.1e'%rel.max(),'(all faces present)')
k=[kk for kk in t['faces'] if inn[kk[0]] and inn[kk[1]]]; amin=min(t['faces'][x]['area']/tot[x[0]] for x in k); med=np.median([t['faces'][x]['area']/tot[x[0]] for x in k])
print('one face missing changes it by its own share: median %.1e, smallest %.1e'%(med,amin))
