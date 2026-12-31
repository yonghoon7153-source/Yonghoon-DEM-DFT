"""Independent companion control, replacing the carrier mask with AM.
All inputs and operators as in independent_flow.py.
"""
from independent_flow import field, FILES, read
import numpy as np
beds=[read(name) for name in FILES]
for n,phase in [(2,0.),(2,.5),(3,0.),(3,.5),(4,0.),(4,.5)]:
    print("AM only, scale and phase",n,phase)
    a,b=[field(L,cell,~am,surf,n,phase,"AM") for L,cell,am,surf in beds]
    print("f_z, inside",a,b,"AM open/held",np.divide(b,a,out=np.full_like(a,np.nan),where=a>0))
