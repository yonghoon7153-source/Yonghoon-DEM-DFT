"""Do the pressure readings of stage 3 jump when the lid passes a half cell?  For every pass at more than 60 MPa while loading: P(z) and P_inside(z) in a window of +-0.42 cell, one straight line and one step.
Argument: folder with the curves of the return of stage 3 (out/curves/*.csv; the return itself is not in the repository)."""
import csv,glob,os,sys,numpy as np
D=sys.argv[1]; cells=lambda n:16 if 'cells16' in n else 8 if any(q in n for q in ('height20','side10','side20')) else 12
print('%-12s %5s %6s | %-34s | %s'%('런','칸','지난 수','판 힘의 계단 (%)  중앙 · 최대','같은 자리 안쪽 압력의 계단 (%)  중앙')); allj=[]
for f in sorted(glob.glob(D+'/*.csv')):
    r=list(csv.DictReader(open(f))); n=os.path.basename(f)[:-4]; c=cells(n); g=lambda k:np.array([float(q[k]) for q in r]); ph=np.array([q['phase'] for q in r]); z=g('lid_height_um')*c; P=g('p_lid_gpa')*1e3; Q=g('p_inside_gpa')*1e3 if 'p_inside_gpa' in r[0] else P*np.nan
    L=ph=='load'; z,P,Q=z[L],P[L],Q[L]; J=[]
    for k in range(int(np.ceil(z.min())),int(z.max())+1):
        e=k+.5; w=np.abs(z-e)<.42
        if w.sum()<14 or P[w].mean()<60: continue
        x=z[w]-e; A=np.column_stack([np.ones(w.sum()),x,(x>0)*1.])
        jp=np.linalg.lstsq(A,P[w],rcond=None)[0]; jq=np.linalg.lstsq(A,Q[w],rcond=None)[0] if np.isfinite(Q[w]).all() else [np.nan]*3
        J.append((100*jp[2]/P[w].mean(),100*jq[2]/P[w].mean(),jp[2]/abs(jp[1]) if jp[1] else np.nan,P[w].mean(),jp[1]))
    if J:
        J=np.array(J); allj.append((n,c,J)); print('%-12s %5d %6d | %+6.2f · %+6.2f                    | %+6.2f'%(n,c,len(J),np.median(J[:,0]),J[np.argmax(np.abs(J[:,0])),0],np.nanmedian(J[:,1])))
