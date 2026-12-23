import json,glob,sys
S=''   # folder of the runs
def fr(n):
    out=[]
    for f in sorted(glob.glob(S+n+'/*.frames.jsonl')):
        for l in open(f):
            try: out.append(json.loads(l))
            except Exception: pass
    return out
one=lambda q: q[0] if isinstance(q,list) else q
if __name__=='__main__':
    f=[x for x in fr('S6_hold') if x['phase']=='hold']
    print('long hold of S6 (6 cells, friction 0, yield 0.30): step  height  porosity%  1-solid%  lid  floor  inside MPa  lid speed  beyond walls %')
    for x in f[::55]+[f[-1]]: print(x['steps'],round(x['lid_height_um'],4),round(100*x['porosity'],2),round(100*(1-x['solid_fraction']),2),round(1e3*x['p_lid_gpa'],1),round(1e3*x['p_floor_gpa'],1),round(1e3*(x['p_inside_gpa'] or 0),1),'%.2e'%x['lid_v'],round(one(x['beyond_floor_pct']),2),round(one(x['beyond_lid_pct']),2))
    # loading curves by lid speed: mean pressure (floor, lid, inside) in porosity bins
    bins=[(.30,.25),(.25,.20),(.20,.17),(.17,.15),(.15,.13),(.13,.115),(.115,.10),(.10,.08),(.08,.06),(.06,.04),(.04,.02)]
    names=sys.argv[1:] or ['S6','S6_m010','S6_m005','S6_m0025']
    print('porosity bin %   '+'   '.join(f'{n:>22s}' for n in names)+'   (mean of floor and lid MPa, n)')
    for a,b in bins:
        row=[]
        for n in names:
            q=[x for x in fr(n) if x['phase']=='load' and b<=x['porosity']<a]
            row.append(f"{1e3*sum(0.5*(x['p_lid_gpa']+x['p_floor_gpa']) for x in q)/len(q):7.0f} ({1e3*sum(x['p_floor_gpa'] for x in q)/len(q):4.0f} fl) {len(q):4d}" if q else ' '*22)
        print(f'{100*a:5.1f}-{100*b:4.1f}       '+'   '.join(f'{r:>22s}' for r in row))
