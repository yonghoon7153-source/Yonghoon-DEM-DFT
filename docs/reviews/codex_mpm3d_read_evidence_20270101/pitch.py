"""A5. A strip at each of the 14 observed z pitches. Synthetic geometry.
The only state field used is height_um. Test whether pitch alone explains
the missing solves. Also apply an explicit gauge to the same x equation.
"""
from floating import T, np, ROOT, diags
import json
raw=json.loads((ROOT/'docs/data/suyoung_3d_stage4_20261231/areas/areas_read.json').read_text())
def run(h,n=7,ny=69,nz=78):
    grid=T.Grid(((n+1)/16,ny/16),0.,nz*h,1/16)
    grid.h[2]=h
    grid.face[:2]=grid.h[0]*h
    lab=np.zeros(grid.n,dtype=int)
    lab[4:-1]=1
    lab[-1]=-1
    at=np.arange(lab.size).reshape(lab.shape)
    f=[]
    for dim in range(3):
        i=at[:,:,:-1] if dim==2 else at
        j=np.roll(at,-1,dim)
        if dim==2: j=j[:,:,:-1]
        mask=(lab.flat[i]>=0)&(lab.flat[j]>=0)
        i,j=i[mask],j[mask]
        f.append(T.Faces(i,j,lab.flat[i]!=lab.flat[j],np.ones(len(i)),np.ones(len(i),bool)))
    net=T.joined(T.with_rims(f,grid.n),lab,i[:0],i[:0])
    w=T.weights(net.faces,grid,0.)
    m=len(net.layer)
    mat=T.laplace(net.faces,w,m)
    z=mat.tocoo()
    q=net.grain
    small=T.coo_matrix((z.data,(q[z.row],q[z.col]))).tocsr()
    drift=float(np.asarray(small.sum(1)).sum())/(1.e-9*mat.diagonal().max())
    i,j=net.faces[0].below,net.faces[0].above
    ell=grid.h[0]
    b=np.bincount(j,w[0]*ell,m)-np.bincount(i,w[0]*ell,m)
    linear=np.repeat(np.arange(n)*ell,ny*nz)
    assert np.max(abs(b-mat@linear))<1.e-14
    try:
        a=T.along(0,net,grid)
        status=("accepted",a["steps"],float(a["f"]))
    except Exception as error: status=(type(error).__name__,str(error))
    anchored=mat+diags(np.r_[mat[0,0],np.zeros(m-1)])
    y,steps,left=T.solved(anchored,b,np.zeros(m),T.RESIDUAL,q)
    flux=float(w[0]@(y[i]-y[j]+ell)*ell/grid.size.prod())
    true=np.linalg.norm(b-mat@y)/np.linalg.norm(b)
    assert abs(flux)<1.e-7 and true<1.e-7 and steps<20000
    print(h,"coarse ratio",round(drift,6),"tied?",bool(drift>1),*status,"anchor steps, f, residual",steps,flux,true)
print("height-derived pitch only. All strips have exact f_x=0. No large-bed solve here.")
for name,row in raw.items():
    h=row['height_um']
    print(name,"reported_missing",row['flow'] is None)
    run(h/round(h*16))
