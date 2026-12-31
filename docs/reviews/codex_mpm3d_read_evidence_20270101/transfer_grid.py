"""A4 cross-check. Apply the physical reader pitches in the release draft
to the two DEVELOPMENT beds only. This is not a reading of any release arm.
The independent estimates are completed before invoking the official reader.
"""
from independent import BEDS, FILES, read, np
from independent_flow import field
beds=[read(file) for file in FILES]
cases=[(kind,pitch,phase) for kind,pitch in [('SE',.0625),('AM',.125)] for phase in (0.,.5)]
ind={}
for key in cases:
    kind,pitch,phase=key
    print('independent',kind,pitch,phase)
    a,b=[field(L,cell,am if kind=='SE' else ~am,surf,cell/pitch,phase,kind)
         for L,cell,am,surf in beds]
    ind[key]=np.divide(b,a,out=np.full_like(a,np.nan),where=a>0)
from resolution import setup,T
for key in cases:
    kind,pitch,phase=key
    ans=[]
    for file in FILES:
        kw=setup(BEDS/file)
        kw["points_um"][:,:2]=(kw["points_um"][:,:2]-phase*pitch)%kw["sides_um"]
        row=T.read(**kw,voxel=pitch/kw["cell_um"],axes="z",carriers=(kind,))["carriers"][kind]["answers"][0]
        ans.append(np.array([row["f_z"],row["f_z_inside"]]))
    print("pinned",key,*ans)
    r=np.divide(ans[1],ans[0],out=np.full(2,np.nan),where=ans[0]>0)
    t=ind[key]
    print("ratio open/held z,inside",key,"independent",t,"pinned",r,"difference %",
          100*(np.divide(t,r,out=np.full(2,np.nan),where=r>0)-1))
